# AGENTS.md — Frontend

Frontend-specific rules. Inherits everything in the root `/AGENTS.md` (SOLID, TDD, naming, security, review checklist, commit expectations) — this file only adds what's specific to this stack and does not repeat those principles.

**Stack:** React, TypeScript, Tailwind CSS, React Query, React Flow, Dagre.

**What this frontend does:** onboards a repo URL, polls indexing job status, and renders the resulting wiki — architecture overview, per-module pages, and a folder-drill-down dependency graph (React Flow + Dagre layout).

---

## Architecture

- **Separate UI from business logic.** Presentation components render props and call callbacks; they don't fetch data, transform data, or hold business rules. Data-fetching and derived state live in hooks.
- **No API calls inside presentation components.** All network access goes through React Query hooks (e.g. `useRepoStatus`, `useModuleSummary`, `useDependencyGraph`), never a raw `fetch`/`axios` call inside a component body.
- **Custom hooks for reusable logic.** If two components need the same stateful behavior (polling job status, managing graph selection state, debouncing input), extract a hook — don't copy the logic.
- **Keep state local unless it truly needs to be shared.** Default to `useState` inside the component that owns the concern. Lift state or reach for context/query cache only when multiple, non-nested components genuinely need it.
- **Avoid prop drilling where possible.** If a prop passes through more than 2–3 layers untouched, that's a signal to use composition (children/slots), context, or colocate the state closer to where it's used — not a reason to reach for a global store by default.

## Component Rules

- **Functional components only.** No class components.
- **Keep components small.** A component renders one coherent piece of UI. If it's doing layout *and* data-shaping *and* business rules, split it.
- **Prefer composition over deeply nested components.** Build complex UI from small, composed pieces (children, render props, slots) rather than one component with many conditional branches and prop flags.
- **Write reusable UI components.** Generic, presentational pieces (buttons, cards, badges, the module-summary panel) go in a shared UI layer, parameterized by props — not duplicated per feature.
- **Loading, empty, and error states are required** for every component that depends on async data (repo indexing progress, wiki pages, graph data). No component ships with only the "happy path" rendered — a bare blank screen or unhandled `undefined` is a bug.

## TypeScript

- **Strict mode.** No `any` without a comment justifying it. Prefer `unknown` + narrowing over `any` when a type is genuinely not known yet.
- Types for API responses (wiki pages, module summaries, graph nodes/edges, job status) are defined once and imported — not redeclared per component.
- Prefer discriminated unions for state that has distinct shapes (e.g. job status: `queued | indexing | ready | failed`) over optional-field soup.

## Styling

- **Prefer Tailwind utilities.** Compose utility classes directly in JSX for one-off styling.
- **No inline styles** (`style={{ ... }}`), except for genuinely dynamic, computed values that can't be expressed as a class (e.g. a computed graph-node x/y position from Dagre).
- Extract a component (not a CSS class) when a utility combination repeats more than twice — reuse through components, not through custom CSS.

## Accessibility & Responsive Design

- Semantic HTML first (`button`, `nav`, `main`, headings in order) — don't reach for a styled `div` where a native element does the job.
- Interactive elements are keyboard-operable and have visible focus states. Icon-only controls have an accessible label (`aria-label`).
- Color is never the only signal (e.g. graph node status, blast-radius highlight) — pair it with shape, icon, or text.
- Layouts are responsive by default (the wiki and graph view should degrade sensibly on a narrow viewport) — don't design only for a fixed desktop width.

## React Query

- Query keys are structured and consistent (e.g. `['repo', repoId, 'status']`, `['module', moduleId, 'summary']`) so cache invalidation is precise, not a blunt `invalidateQueries()` of everything.
- Mutations that change server state (e.g. triggering onboarding) invalidate exactly the queries they affect.
- Polling (job status, "is the wiki updated yet") uses React Query's built-in `refetchInterval`, not a hand-rolled `setInterval`.

## React Flow / Dagre

- Layout computation (Dagre) is a pure function of graph data — isolate it from rendering so it's independently testable.
- Keep node/edge data transformation (API shape → React Flow shape) in a hook or utility function, not inline in the component that renders the graph.
- Folder drill-down state (current folder, breadcrumb) is explicit, typed state — not inferred from ad hoc string parsing scattered across the component.

## File Organization

- **Organize by feature**, not by file type: e.g. `features/repo-onboarding/`, `features/wiki-viewer/`, `features/dependency-graph/`, each containing its own components, hooks, and types.
- A shared `components/` (generic UI primitives) and `lib/`/`hooks/` (cross-feature utilities) directory sits alongside the feature folders.
- Consistent, predictable naming within each feature folder (e.g. `ComponentName.tsx`, `useComponentName.ts`, `ComponentName.test.tsx`) so structure is guessable without a map.

---

## Do / Don't

**Do**
- Fetch data in hooks, render it in components.
- Handle loading/empty/error explicitly for every async-dependent view.
- Type API boundaries precisely and share those types across the feature.
- Compose small components into larger ones.

**Don't**
- Never call `fetch`/`axios` directly inside a presentational component.
- Never use `any` to silence a type error you don't understand yet.
- Never write inline styles for anything Tailwind can express.
- Never let a single component grow to handle data-fetching, business rules, and rendering all at once — split it.
- Never lift state to a global/shared location "just in case" — start local.

---

## Testing Standards

- Unit test hooks and utility functions (graph transforms, layout helpers, formatting) in isolation.
- Component tests render with realistic props/mocked query data and assert on behavior a user would notice (visible text, roles, interactions) — not implementation details like internal state.
- Cover loading, empty, error, and success states for any component wired to async data.
- Mock the network boundary (MSW or equivalent) rather than mocking React Query internals.

## Review Checklist

- [ ] Component has no direct network calls.
- [ ] Loading / empty / error states are all handled.
- [ ] No `any`, no unjustified type assertions.
- [ ] No inline styles where a Tailwind utility would do.
- [ ] No prop drilled more than 2–3 levels without a reason.
- [ ] File lives in the correct feature folder; naming is consistent.
- [ ] New reusable UI was added to the shared component layer, not duplicated.
- [ ] Interactive elements are keyboard-accessible and labeled.
