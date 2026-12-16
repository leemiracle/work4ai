<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 4 Framework Integration Skills · fetched 2026-11-19 -->

# Framework Integration Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-frameworks/SKILL.md](skills/gsap-frameworks/SKILL.md)
- [skills/gsap-react/SKILL.md](skills/gsap-react/SKILL.md)

</details>



This page provides a high-level overview of integrating GSAP within modern component-based frameworks. While GSAP is framework-agnostic, specific lifecycle patterns and scoping mechanisms are required to ensure animations are memory-safe, performant, and correctly scoped to component instances.

The primary mechanism for framework integration is `gsap.context()`, which allows for easy cleanup and selector scoping. In React, this is further simplified by the official `@gsap/react` package.

## Core Integration Concepts

Regardless of the framework, successful GSAP integration follows three main principles:
1.  **Wait for Mount:** Initialize animations only after the DOM is available.
2.  **Scope Selectors:** Use component roots to ensure selectors like `.box` do not leak to other components.
3.  **Clean Up:** Always revert animations and ScrollTriggers when a component unmounts to prevent memory leaks and "ghost" animations on detached nodes.

### Framework Lifecycle Mapping

The following diagram maps framework-specific lifecycle hooks to the corresponding GSAP initialization and cleanup phases.

**Diagram: Lifecycle to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language: Initialization"
        A["Component Mounts"] --> B["Create Animations"]
    end

    subgraph "Code Entity Space: Hooks & Methods"
        B --> B1["React: useGSAP()"]
        B --> B2["Vue: onMounted()"]
        B --> B3["Svelte: onMount()"]
    end

    subgraph "Natural Language: Cleanup"
        C["Component Unmounts"] --> D["Revert GSAP"]
    end

    subgraph "Code Entity Space: Cleanup Methods"
        D --> D1["ctx.revert()"]
        D --> D2["useGSAP (Auto-cleanup)"]
    end

    B1 -.-> D2
    B2 -.-> D1
    B3 -.-> D1
```
**Sources:** [skills/gsap-react/SKILL.md:24-43](), [skills/gsap-frameworks/SKILL.md:15-20](), [skills/gsap-frameworks/SKILL.md:135-142]()

---

## 4.1 GSAP with React

React integration centers around the official `@gsap/react` package and its primary hook, `useGSAP()`. This hook is a drop-in replacement for `useEffect` or `useLayoutEffect` that handles the complexities of `gsap.context()` automatically.

*   **`useGSAP()` Hook:** Automatically handles the creation and reversion of a `gsap.context()`. It accepts a `scope` property (usually a `useRef`) to ensure all selectors are local to the component [skills/gsap-react/SKILL.md:24-39]().
*   **Context-Safe Callbacks:** For animations triggered by events (like clicks) that occur after the initial mount, the hook provides a `contextSafe` function to ensure those animations are also tracked and cleaned up [skills/gsap-react/SKILL.md:82-111]().
*   **SSR Safety:** GSAP code must only run on the client. `useGSAP` ensures code executes in a browser-safe environment [skills/gsap-react/SKILL.md:113-118]().

For a deep dive into React patterns, including dependency arrays and manual `gsap.context()` usage, see **[gsap-react: useGSAP Hook & React Lifecycle](#4.1)**.

**Sources:** [skills/gsap-react/SKILL.md:2-4]()

---

## 4.2 Vue, Svelte, and Other Frameworks

For frameworks without a dedicated hook like `useGSAP()`, the standard pattern involves manually managing a `gsap.context()` instance within the framework's native lifecycle hooks.

### Implementation Patterns

| Framework | Initialization Hook | Cleanup Hook | Scoping Mechanism |
| :--- | :--- | :--- | :--- |
| **Vue 3** | `onMounted()` | `onUnmounted()` | `ref` passed to `gsap.context(fn, scope)` |
| **Svelte** | `onMount()` | `return` function | `bind:this` passed to `gsap.context(fn, scope)` |

*   **Scoping:** It is a prohibited pattern to use global selectors. Always pass the component's root element as the second argument to `gsap.context()` [skills/gsap-frameworks/SKILL.md:121-126]().
*   **ScrollTrigger Management:** ScrollTriggers created inside a `gsap.context()` are automatically killed when `ctx.revert()` is called, simplifying state management in SPAs [skills/gsap-frameworks/SKILL.md:128-134]().

For detailed implementation examples for Vue (Composition API & Script Setup) and Svelte, see **[gsap-frameworks: Vue, Svelte & Other Frameworks](#4.2)**.

**Sources:** [skills/gsap-frameworks/SKILL.md:21-55](), [skills/gsap-frameworks/SKILL.md:90-116]()

---

## Scoping and Context Safety

The relationship between the framework component and GSAP's internal tracking is critical for preventing "zombie" animations.

**Diagram: Scoping & Cleanup Flow**
```mermaid
flowchart LR
    subgraph "Component Root"
        Root["DOM Node (ref/bind:this)"]
        Child1[".box"]
        Child2[".item"]
    end

    subgraph "gsap.context(scope)"
        direction TB
        CTX["Context Instance"]
        Tween1["gsap.to('.box')"]
        Tween2["gsap.from('.item')"]
    end

    Root -- "passed as scope" --> CTX
    CTX -- "limits selectors to" --> Root
    CTX -- "tracks" --> Tween1
    CTX -- "tracks" --> Tween2

    Unmount["Lifecycle: Unmount"] -- "calls" --> Revert["ctx.revert()"]
    Revert -- "kills & resets" --> Tween1
    Revert -- "kills & resets" --> Tween2
```
**Sources:** [skills/gsap-react/SKILL.md:45-48](), [skills/gsap-frameworks/SKILL.md:53-55](), [skills/gsap-frameworks/SKILL.md:121-126]()

---

