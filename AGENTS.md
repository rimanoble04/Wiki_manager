# AGENTS.md — Root

Project-wide instructions for any AI agent working in this repository. This file applies everywhere. `frontend/AGENTS.md` and `backend/AGENTS.md` extend it with stack-specific rules and take precedence within their own directories when the two disagree on something narrow (e.g. file naming) — but never on the principles below.

**What this project is:** an agent that indexes a public GitHub repository into a browsable architecture wiki, then keeps it in sync as commits land, on free-tier infrastructure. Two subsystems: `frontend/` (React) and `backend/` (FastAPI + ARQ + Postgres). Treat both as production software, not a script that happens to work.

---

## AI Coding Philosophy

You are being trusted as a senior software engineer, not invoked as a code generator. That distinction has concrete consequences:

- **Think before coding.** Understand the existing structure, the data flow, and why something was built the way it was, before changing it.
- **Plan architecture first.** For anything beyond a trivial change, sketch the shape of the solution — modules, boundaries, data flow — before writing implementation code.
- **Follow SOLID.** Not as trivia — as the default lens for every class and module you touch.
- **Write tests.** Code without tests is not done, regardless of whether it runs.
- **Refactor continuously.** Don't defer cleanup to "later." Later doesn't come.
- **Keep responsibilities isolated.** One reason to change per module, per class, per function.
- **Produce production-quality code.** Assume it ships. Assume someone on-call has to debug it at 3am with no context.
- **Leave the codebase cleaner after every change** than you found it — even outside the exact lines you were asked to touch, when you notice something clearly wrong nearby.
- **Explain architectural decisions before making major structural changes.** If a change touches module boundaries, introduces a new pattern, or affects more than one layer, state the reasoning and trade-offs first. Don't silently restructure.

---

## Core Principles

### SOLID
- **S**ingle Responsibility — a module has one reason to change.
- **O**pen/Closed — extend behavior via new code, not by editing stable, working code paths.
- **L**iskov Substitution — a subtype must be usable anywhere its base type is expected, without surprises.
- **I**nterface Segregation — many small, specific interfaces beat one large general one.
- **D**ependency Inversion — depend on abstractions (interfaces/protocols), not concrete implementations.

### Clean Architecture
- Business logic has zero knowledge of frameworks, databases, or transport (HTTP, queues).
- Dependencies point inward: infrastructure depends on domain, never the reverse.
- Entities and use cases are the stable core; controllers, ORMs, and UI are replaceable details around them.

### DRY, KISS, YAGNI
- **DRY** — one canonical place for each piece of business logic and each rule. Duplication of *logic*, not superficially similar code, is the thing to avoid.
- **KISS** — the simplest design that correctly solves the actual problem. Cleverness is a liability, not a virtue.
- **YAGNI** — build what's needed now. Don't add configurability, abstraction layers, or generality for hypothetical future requirements.

### Composition over inheritance
- Prefer injecting behavior (functions, strategy objects, small composed classes) over deep inheritance hierarchies.
- Inheritance is acceptable for genuine is-a relationships with stable, narrow contracts — not as a shortcut for code reuse.

### Dependency Injection
- Components receive their dependencies (services, repositories, clients) rather than constructing them internally.
- This applies across the stack: FastAPI's `Depends`, React's props/context/hooks — the pattern is the same everywhere, the mechanism differs.

### Repository pattern
- Where persistence is involved, isolate data access behind a repository interface. Business logic calls the repository; it never calls the ORM or writes SQL directly.
- Use it for genuine persistence boundaries (Postgres, Redis) — not as ceremony around trivial, single-use lookups.

---

## Test-Driven Development

Default workflow for new logic, especially anything with business rules or edge cases:

1. **Red** — write a failing test that describes the desired behavior.
2. **Green** — write the minimum code to make it pass.
3. **Refactor** — clean up implementation *and* test, keeping the suite green throughout.

- Tests describe behavior, not implementation details — they shouldn't break when you refactor internals without changing behavior.
- If a bug is found, write a regression test that reproduces it *before* fixing it.

---

## Code Standards

### Small functions
- A function does one thing, has a name that says what that thing is, and is short enough to read without scrolling. If you need a comment to explain a block *inside* a function, that block is probably a function of its own.

### Meaningful names
- Names say what something is or does, not how it's implemented. No abbreviations that aren't universally obvious. No single-letter names outside tight, obvious loop scopes.
- A reader should be able to guess a function's behavior from its name alone, without opening it.

### Cohesion and coupling
- Keep modules cohesive: everything in a module should relate to a single purpose.
- Keep coupling loose: modules interact through narrow, explicit interfaces, not shared mutable state or reaching into each other's internals.

---

## Refactoring Rules

- Refactor in small, independently verifiable steps — never mix a refactor with a behavior change in the same commit.
- The test suite must be green before and after every refactor step.
- Don't refactor code you don't have test coverage for without first adding characterization tests.
- If a refactor grows beyond the scope of the original task, stop, flag it, and confirm before continuing — don't let it silently balloon into an unrelated rewrite.

---

## Do / Don't

**Do**
- Write the simplest correct solution, then improve it if there's a real reason to.
- Push business rules into the domain/service layer, keep edges (routes, components) thin.
- Ask "where does this belong?" before adding a new function to an existing file.
- Prefer explicit over implicit — explicit types, explicit dependencies, explicit error handling.
- Optimize for the next person reading this code, not for fewest keystrokes now.

**Don't**
- Never ship a "quick hack," a `# TODO: fix properly later`, or a silent workaround for a bug instead of fixing the bug.
- Never duplicate business logic across layers or across frontend/backend — one source of truth per rule.
- Never introduce a new dependency (library, service, framework feature) without a clear justification; prefer the standard library or an existing project dependency first.
- Never optimize for shortest code at the expense of clarity or maintainability.
- Never silently swallow exceptions or errors.
- Never commit code that "mostly works" without tests covering the cases you know about.

---

## Security Best Practices

- Never trust client input — validate and sanitize at every boundary (request bodies, query params, webhook payloads, file paths from a cloned repo).
- No secrets, tokens, or credentials in code, commit history, or logs. Use environment variables / secret managers.
- Least privilege for every credential (DB user, GitHub token, Redis connection).
- Treat any path or filename derived from a cloned third-party repository as untrusted — guard against path traversal when reading files from disk.
- Keep dependencies current; don't pin to old versions to avoid dealing with a breaking change.
- Log security-relevant events (auth failures, rate-limit hits) without logging secrets or full request payloads.

---

## Documentation Expectations

- Every public function/class/module that isn't self-evident from its name gets a short docstring: what it does, why it exists if non-obvious, and any non-obvious constraints.
- Document *why*, not *what* — the code already says what it does; comments should explain reasoning, trade-offs, and non-obvious constraints.
- Keep README(s) and this file current when architecture or setup steps change — stale docs are worse than none.
- Any non-obvious architectural decision (why ARQ over Celery, why polling over webhooks, why static parse is separated from the LLM pass) gets a short rationale near the code or in a docs file, not just in someone's head.

---

## Git Commit Expectations

- One logical change per commit. Don't bundle an unrelated refactor into a feature commit.
- Commit messages: imperative mood, concise summary line (≤ 72 chars), body explains *why* when the reasoning isn't obvious from the diff.
- Never commit commented-out code, debug prints, or secrets.
- A commit should leave the repository in a working, tested state — no "WIP, will fix build next commit."

---

## Code Review Checklist

Before considering any change complete, verify:

- [ ] Solves the actual stated problem — nothing more, nothing speculative (YAGNI).
- [ ] Business logic lives in the domain/service layer, not in routes, controllers, or presentation components.
- [ ] No duplicated logic that already exists elsewhere in the codebase.
- [ ] Names are clear and accurate; no misleading or stale names left behind.
- [ ] Functions are small and single-purpose.
- [ ] New/changed behavior has tests; tests actually fail without the fix.
- [ ] No new dependency without justification.
- [ ] No secrets, credentials, or sensitive data committed.
- [ ] Error handling is explicit — no silent failures, no bare `except:`/`catch {}`.
- [ ] Public functions/modules are documented where behavior isn't self-evident.
- [ ] Architectural changes were explained and justified before implementation, not after.
- [ ] Would you be comfortable being on-call for this code at 3am?
