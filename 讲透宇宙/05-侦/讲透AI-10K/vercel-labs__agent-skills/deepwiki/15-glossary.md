<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/composition-patterns/AGENTS.md](skills/composition-patterns/AGENTS.md)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)
- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)
- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/vercel-optimize/SKILL.md](skills/vercel-optimize/SKILL.md)
- [skills/vercel-optimize/lib/vercel.mjs](skills/vercel-optimize/lib/vercel.mjs)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This glossary provides definitions for codebase-specific terms, architectural patterns, and domain concepts used across the `agent-skills` repository. It serves as a technical reference for engineers to understand the implementation details and data flow of various skills.

## Core Framework Terms

### Skill
A packaged set of instructions and executable scripts designed to extend an AI agent's capabilities. A skill is defined by a `SKILL.md` file containing frontmatter metadata and instructional content [README.md:1-5]().

### Active vs. Instructional Skills
*   **Instructional Skills:** Provide rules and guidelines that the agent must follow during code generation or review (e.g., `react-best-practices`, `composition-patterns`).
*   **Active Skills:** Contain executable scripts that the agent invokes to perform tasks like deployment or auditing (e.g., `vercel-deploy-claimable`, `vercel-optimize`) [README.md:11-22]().

### AGENTS.md
A generated document optimized for LLM consumption. It is compiled from individual rule files and serves as the primary context source for the agent when a skill is activated [skills/react-best-practices/AGENTS.md:1-11]().

---

## React & Next.js Performance

### Waterfall
A performance anti-pattern where asynchronous operations are executed sequentially instead of in parallel, causing unnecessary delays.
*   **Implementation:** Skills advocate for `Promise.all()` or dependency-based parallelization to eliminate these [packages/react-best-practices-build/test-cases.json:68-81]().

### RSC (React Server Components) Boundary
The point where data is serialized to be passed from a Server Component to a Client Component.
*   **Optimization:** Minimizing serialization at this boundary reduces the payload size and improves performance [skills/react-best-practices/AGENTS.md:43-43]().

### View Transition
A native browser API (`document.startViewTransition`) used to animate between DOM states.
*   **React Implementation:** The `<ViewTransition>` component wraps content to be animated. Triggers include `enter`, `exit`, `update`, and `share` [skills/react-view-transitions/SKILL.md:59-79]().

### Shared Element Transition
A specific type of view transition where an element appears to persist and transform across different UI states or routes.
*   **Code Pointer:** Uses the `name` prop on `<ViewTransition>` to identify the "same" element across transitions [skills/react-view-transitions/SKILL.md:22-22]().

---

## Vercel Optimization & Deployment

### Claimable Deployment
A deployment created without initial authentication that provides a "Claim URL." This allows a user to transfer the deployment to their own Vercel account after the agent has successfully deployed it [README.md:160-162]().

### Observability Plus (O+)
A Vercel feature providing route-level metrics. `vercel-optimize` requires this for metric-backed recommendations.
*   **Blocker Logic:** The script `collect-signals.mjs` checks for `no_oplus_probe` or `payment_required` before proceeding with an audit [skills/vercel-optimize/SKILL.md:91-105]().

### Signals
Data points collected from Vercel (metrics, usage) and the codebase (static analysis) used to identify optimization candidates.
*   **Data Flow:** `collect-signals.mjs` (Vercel data) + `scan-codebase.mjs` (Code data) -> `merge-signals.mjs` -> `signals.json` [skills/vercel-optimize/SKILL.md:63-73]().

---

## React Native Specifics

### Shared Values
Variables in `react-native-reanimated` that can be read and written to on the UI thread.
*   **Rule:** Use `.get()` and `.set()` instead of direct `.value` access to ensure compatibility with the React Compiler [skills/react-native-skills/AGENTS.md:51-51]().

### List Virtualizer
A component (like `FlashList`) that only renders items currently visible on the screen to maintain high performance in long lists [skills/react-native-skills/AGENTS.md:32-32]().

---

## Architectural Diagrams

### Mapping Natural Language to Code Entities: Optimization Pipeline
This diagram illustrates how user requests for "optimization" are routed through specific scripts and data structures.

```mermaid
graph TD
    User["User: 'Reduce my Vercel costs'"] -- Triggers --> Skill["vercel-optimize"]
    Skill -- Executes --> Collect["scripts/collect-signals.mjs"]
    Skill -- Executes --> Scan["scripts/scan-codebase.mjs"]
    Collect -- Produces --> VSignals["vercel-signals.json"]
    Scan -- Produces --> CSignals["codebase.json"]
    VSignals & CSignals -- Merged by --> Merge["scripts/merge-signals.mjs"]
    Merge -- Output --> FinalSignals["signals.json"]
    FinalSignals -- Evaluated by --> Gate["scripts/gate-investigations.mjs"]
    Gate -- Deterministic Decision --> DeepDive["scripts/deep-dive.mjs"]
```
**Sources:** [skills/vercel-optimize/SKILL.md:61-75](), [skills/vercel-optimize/SKILL.md:8-10]()

### Mapping Natural Language to Code Entities: View Transitions
This diagram shows how React component props and API calls translate to native browser behavior.

```mermaid
graph LR
    User["'Animate this list change'"] -- Agent suggests --> VTComp["ViewTransition Component"]
    VTComp -- Prop: name --> Shared["Shared Element Morph"]
    VTComp -- Prop: enter/exit --> StateChange["State Change Animation"]
    VTComp -- Internal Call --> NativeAPI["document.startViewTransition"]
    Trigger["startTransition / useDeferredValue"] -- Activates --> VTComp
    CSS["::view-transition-old / ::view-transition-new"] -- Styles --> VTComp
```
**Sources:** [skills/react-view-transitions/SKILL.md:59-80](), [skills/react-view-transitions/SKILL.md:114-121]()

---

## Glossary Table

| Term | Skill Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **Compound Component** | `composition-patterns` | A pattern where a parent component provides context to children to avoid prop drilling. | [skills/composition-patterns/AGENTS.md:144-152]() |
| **Barrel File** | `react-best-practices` | An `index.ts` file that re-exports multiple modules; often targeted for removal to reduce bundle size. | [skills/react-best-practices/AGENTS.md:31-31]() |
| **Static I/O Hoisting** | `react-best-practices` | Moving file/network reads to the module level so they run once at initialization. | [skills/react-best-practices/rules/server-hoist-static-io.md:8-12]() |
| **Fluid Compute** | `vercel-optimize` | A Vercel execution model where concurrent requests share instances, making module-level caching highly effective. | [skills/react-best-practices/rules/server-hoist-static-io.md:147-147]() |
| **Statically Analyzable** | `react-best-practices` | Code paths that can be determined by a bundler without executing the code. | [skills/react-best-practices/rules/bundle-analyzable-paths.md:8-12]() |
| **Native Navigator** | `react-native-skills` | Navigation components that use native platform APIs (iOS/Android) rather than JavaScript-only implementations. | [skills/react-native-skills/rules/navigation-native-navigators.md:1-5]() |

**Sources:** [skills/composition-patterns/AGENTS.md:144-235](), [skills/react-best-practices/AGENTS.md:31-31](), [skills/react-best-practices/rules/server-hoist-static-io.md:8-147](), [skills/react-best-practices/rules/bundle-analyzable-paths.md:8-12](), [skills/react-native-skills/rules/navigation-native-navigators.md:1-5]()