<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 6 Reference Examples · fetched 2026-11-19 -->

# Reference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/react/App.jsx](examples/react/App.jsx)
- [examples/vanilla/main.js](examples/vanilla/main.js)

</details>



The `examples/` directory provides minimal, canonical implementations of the GSAP skills defined in this repository. These examples serve as a "Ground Truth" for both human developers and AI agents to verify correct syntax, plugin registration, and framework-specific lifecycle management [examples/README.md:1-17]().

## Directory Structure

The reference examples are split into two primary paradigms: Vanilla JavaScript (for standard DOM manipulation) and React (for modern component-based architectures).

| Environment | Path | Key Technologies | Primary Patterns |
| :--- | :--- | :--- | :--- |
| **Vanilla** | `examples/vanilla/` | HTML5, ESM, GSAP CDN | `gsap.to`, `gsap.timeline`, `ScrollTrigger` |
| **React** | `examples/react/` | Vite, `@gsap/react`, `useGSAP` | `scope`, `containerRef`, automatic cleanup |

Sources: [examples/README.md:5-15]()

## System-to-Code Mapping

The following diagrams illustrate how the conceptual "Skills" map to specific implementations within the reference codebase.

### Vanilla Implementation Mapping
This diagram shows how core GSAP concepts are instantiated in a standard browser environment.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tweening"]
        B["Sequencing"]
        C["Scroll Interaction"]
    end

    subgraph "Code Entity Space (vanilla/main.js)"
        A --> D["gsap.to('#single', ...)"]
        B --> E["gsap.timeline({ defaults })"]
        C --> F["gsap.registerPlugin(ScrollTrigger)"]
        F --> G["scrollTrigger: { trigger, scrub }"]
    end
```
Sources: [examples/vanilla/main.js:8-32]()

### React Implementation Mapping
This diagram shows the relationship between React's lifecycle and GSAP's execution context.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Scoped Selectors"]
        I["Lifecycle Cleanup"]
        J["Direct Ref Access"]
    end

    subgraph "Code Entity Space (react/App.jsx)"
        H --> K["useGSAP(..., { scope: containerRef })"]
        I --> L["useGSAP() automatic revert"]
        J --> M["gsap.to(boxRef.current, ...)"]
    end
```
Sources: [examples/react/App.jsx:12-23]()

---

## [Vanilla JavaScript Example](#6.1)

The vanilla implementation demonstrates how to use GSAP without a build step, utilizing ESM imports directly from a CDN [examples/vanilla/main.js:5-6](). It covers the foundational "Big Three" patterns:
1.  **Basic Tweens**: Using `x` (transform alias) and `autoAlpha` (combined opacity/visibility) [examples/vanilla/main.js:10-16]().
2.  **Timelines**: Implementing `defaults` to reduce code repetition and using the `position parameter` (e.g., `+=0.2`, `-=0.1`) for precise sequencing [examples/vanilla/main.js:18-22]().
3.  **ScrollTrigger**: Attaching scroll logic directly to a timeline rather than individual tweens to ensure synchronized scrubbing [examples/vanilla/main.js:24-32]().

For details, see [Vanilla JavaScript Example](#6.1).

## [React Example (Vite + @gsap/react)](#6.2)

The React implementation focuses on the modern `useGSAP()` hook, which is the industry standard for handling GSAP in a React environment [examples/react/App.jsx:6](). Key patterns include:
1.  **Scoping**: Using `containerRef` to ensure GSAP selectors (like `.item`) only target elements within the specific component, preventing global selector leaks [examples/react/App.jsx:16-23]().
2.  **Refs**: Combining `useRef` for direct element access with GSAP tweens [examples/react/App.jsx:19]().
3.  **Automatic Cleanup**: Leveraging the hook's ability to automatically revert animations and kill ScrollTriggers when the component unmounts [examples/react/App.jsx:2-4]().

For details, see [React Example (Vite + @gsap/react)](#6.2).

---
Sources:
- [examples/README.md:1-17]()
- [examples/vanilla/main.js:1-37]()
- [examples/react/App.jsx:1-47]()

---

