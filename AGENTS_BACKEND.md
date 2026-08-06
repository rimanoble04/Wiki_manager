# AGENTS.md — Backend

Backend-specific rules. Inherits everything in the root `/AGENTS.md` (SOLID, TDD, naming, security, review checklist, commit expectations) — this file only adds what's specific to this stack and does not repeat those principles.

**Stack:** FastAPI, ARQ, Redis, PostgreSQL, SQLAlchemy, Pydantic.

**What this backend does:** exposes an API to onboard a repo and browse its wiki; runs `clone_and_index` and `diff_reindex` as ARQ background jobs; runs `poll_for_updates` as an ARQ cron job; persists everything to Postgres (`repos`, `modules`, `dependency_edges`, `change_log`).

---

## Architecture — layering is non-negotiable

```
routers/     → thin HTTP layer: parse request, call a service, return response
services/    → business logic: orchestration, rules, decisions
repositories/→ persistence: all SQL/ORM access lives here
jobs/        → ARQ job functions: thin wrappers that call services
schemas/     → Pydantic models: request/response validation and serialization
models/      → SQLAlchemy models: table definitions
```

- **Thin routers.** A route function parses/validates the request (via Pydantic), calls exactly one service method, and returns the response. No business logic, no direct DB/ORM access, no direct `httpx` calls to GitHub inside a router.
- **Services contain business logic.** Deciding what counts as "affected modules," what a valid repo URL looks like, what happens on a sha mismatch — that's service-layer code, framework-agnostic and independently testable.
- **Repository layer handles persistence.** Every SQL query and every ORM session interaction lives behind a repository interface (`ModuleRepository`, `DependencyEdgeRepository`, etc.). Services call repositories; **no SQL inside the service layer.**
- **No business logic inside routes.** If you're writing an `if` that encodes a business rule inside a route handler, it belongs in a service.
- **Keep modules independent, avoid circular dependencies.** `routers` depends on `services`, `services` depends on `repositories` and domain types — never the reverse, and never `repositories` importing from `services`.

## Dependency Injection

- Use FastAPI's `Depends` to inject services and repositories into routes — routes receive already-constructed dependencies, they don't build them.
- Services receive their repositories (and other collaborators, e.g. an LLM client, a GitHub client) through their constructor — never instantiate a repository or external client inline inside a service method.
- This is what makes services and repositories independently unit-testable with fakes/mocks, without a running DB or Redis.

## Async-first

- All I/O-bound code (DB queries, HTTP calls to GitHub/LLM providers, Redis access) is `async`/`await` throughout the call chain — no blocking calls inside an async route or job.
- Use SQLAlchemy's async engine/session consistently; don't mix sync and async sessions in the same code path.
- CPU-bound work (AST parsing, large synchronous string processing) inside an ARQ job is fine as sync code within the job function — ARQ jobs already run outside the request/response cycle. Don't run heavy CPU-bound parsing inside a FastAPI route.

## Typing & Validation

- Every function has full type annotations — parameters and return type. No untyped `def` in application code.
- **Pydantic validates every boundary**: request bodies, query params, job payloads, and (where relevant) config. Don't trust a dict past the edge of the system.
- Response models are explicit Pydantic schemas — never return raw ORM objects or ad hoc dicts from a route.
- Keep `schemas/` (API contracts) and `models/` (DB tables) as separate types, even when they look similar today — they represent different concerns and will diverge.

## Transactions & Persistence

- **Proper transaction handling**: a unit of work (e.g. "write all modules for this index run") commits atomically, or rolls back atomically. Don't leave the DB in a half-written state on failure.
- Repository methods that write related rows (e.g. modules + dependency_edges for one index run) operate inside a single transaction/session managed by the caller, not by opening and committing separately per row.
- Writes during re-indexing are **upserts**, not appends — a worker crash mid-run and a subsequent retry must not create duplicate `modules` or `dependency_edges` rows. Uniqueness constraints (e.g. `(repo_id, file_path)`) enforce this at the DB level, not just in application logic.

## Background Jobs (ARQ)

- **Idempotent, retry-safe jobs.** Any job (`clone_and_index`, `diff_reindex`, `poll_for_updates`) must be safe to run twice with the same input — rely on upserts and stored state (`last_indexed_sha`), not on the assumption a job runs exactly once.
- Job functions are thin: parse the payload, call a service, log the outcome. Business logic lives in the service the job calls — this keeps it testable without ARQ/Redis running.
- Use job IDs keyed per-repo so an overlapping enqueue (a slow first index still running when the next cron poll fires) gets skipped or coalesced, not raced.
- Let ARQ's retry/backoff handle transient failures (`git fetch` flakes, LLM 429s) — catch and classify errors so retry-worthy failures actually retry, and non-retryable failures fail fast with a clear status instead of retrying forever.
- Job progress (e.g. "14/38 modules indexed") is written to a place the API can read directly (ARQ's job status in Redis) — don't build a second, parallel progress-tracking table that can drift out of sync.

## Error Handling & Logging

- **Centralized error handling**: domain/service exceptions are translated to HTTP responses in one place (FastAPI exception handlers), not with scattered `try/except → HTTPException` blocks copy-pasted across routers.
- No bare `except:`. Catch specific exceptions; re-raise or wrap with context if you can't fully handle them.
- **Structured logging** (not string-concatenated log lines): include repo id, job id, and stage (parse / summarize / synthesize) as structured fields so a failed run is traceable without grepping raw text.
- Never log secrets (GitHub tokens, LLM API keys, DB credentials) or full file contents at scale — log identifiers and outcomes.

## Scalability & Design

- Design services and repositories so a repo's indexing work doesn't assume it's the only one running — respect ARQ's concurrency caps rather than fighting them with unbounded parallel calls to the LLM provider or GitHub.
- Keep the static-parse stage (Phase 01) fully separate from the LLM stages (Phase 02/03) at the code level, matching the pipeline design — deterministic graph-building code has no LLM dependency, and shouldn't import LLM client code.
- New repo-onboarding volume should degrade gracefully (queued, not dropped) rather than requiring code changes to handle more load — that's what the queue and job-id-per-repo scheme are for.

---

## Do / Don't

**Do**
- Keep routers to: validate → call service → return schema.
- Put every SQL/ORM call behind a repository method.
- Make every job idempotent and safe to retry.
- Type everything; validate every external input with Pydantic.
- Use structured logging with repo/job/stage context.

**Don't**
- Never write SQL or use the ORM session directly inside a service — go through a repository.
- Never put a business rule inside a router.
- Never assume an ARQ job runs exactly once — design for at-least-once.
- Never return a raw SQLAlchemy model from an API route.
- Never let `repositories` import from `services` (no circular dependencies).
- Never swallow an LLM or GitHub API error silently — classify it, log it, and either retry or surface a clear failure state.

---

## Testing Standards

- **Unit tests for services**: test business logic (blast-radius resolution rules, sha-comparison logic, what counts as "affected") against fake/mocked repositories — no real DB or Redis required.
- **Integration tests for APIs**: exercise routers end-to-end against a real (test) Postgres instance to verify the full request → service → repository → DB path, including transaction behavior.
- Test job functions by calling the underlying service directly with a fake ARQ context, plus at least one integration test that runs a job through a real (test) ARQ/Redis setup.
- Test the recursive blast-radius query directly against a seeded test graph with a known expected result (this is exactly the kind of logic that's easy to get subtly wrong).
- Idempotency is a first-class test case: running the same job twice against the same DB state should produce the same end state, not duplicated rows.

## Review Checklist

- [ ] Router contains no business logic and no direct DB/ORM/HTTP calls.
- [ ] All persistence goes through a repository; no SQL in the service layer.
- [ ] Dependencies (repositories, clients) are injected, not constructed inline.
- [ ] All I/O is async; no blocking calls in the async path.
- [ ] Every external input is validated with a Pydantic model.
- [ ] Writes are upserts where re-runs are possible; DB constraints back this up.
- [ ] The job is safe to retry / run twice.
- [ ] Errors are caught specifically, logged with structured context, and handled centrally — not swallowed.
- [ ] No circular imports between `routers` / `services` / `repositories`.
- [ ] New/changed logic has a unit test (service) or integration test (API/job) covering it.
