<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/gsap-core/SKILL.md](skills/gsap-core/SKILL.md)
- [skills/gsap-frameworks/SKILL.md](skills/gsap-frameworks/SKILL.md)
- [skills/gsap-performance/SKILL.md](skills/gsap-performance/SKILL.md)
- [skills/gsap-plugins/SKILL.md](skills/gsap-plugins/SKILL.md)
- [skills/gsap-react/SKILL.md](skills/gsap-react/SKILL.md)
- [skills/gsap-scrolltrigger/SKILL.md](skills/gsap-scrolltrigger/SKILL.md)
- [skills/gsap-timeline/SKILL.md](skills/gsap-timeline/SKILL.md)
- [skills/gsap-utils/SKILL.md](skills/gsap-utils/SKILL.md)
- [skills/llms.txt](skills/llms.txt)

</details>



This glossary defines codebase-specific terms, GSAP API names, and technical jargon used within the `gsap-skills` repository. It serves as a reference for onboarding engineers and AI agents to ensure consistent terminology and correct implementation of GSAP patterns across various frameworks.

## Core Concepts & API Terms

| Term | Definition | Reference |
|:---|:---|:---|
| **Tween** | The basic unit of animation. A "Between" that changes properties from a start to an end state over time. | [skills/gsap-core/SKILL.md:46-51]() |
| **Timeline** | A powerful sequencing tool that acts as a container for Tweens and other Timelines, allowing for complex choreography. | [skills/gsap-timeline/SKILL.md:15-22]() |
| **Vars Object** | The configuration object passed to GSAP methods (e.g., `{ x: 100, duration: 1 }`) containing target properties and special properties like `ease` or `onComplete`. | [skills/gsap-core/SKILL.md:53-65]() |
| **Position Parameter** | A flexible argument in timeline methods that controls exactly where an animation is placed in the sequence (absolute, relative, labels, or alignment symbols). | [skills/gsap-timeline/SKILL.md:26-42]() |
| **Stagger** | A property that offsets the start times of multiple targets in a single tween, creating a "following" effect. | [skills/gsap-core/SKILL.md:60-60]() |
| **Control Methods** | Functions used to manipulate playback at runtime, such as `.play()`, `.pause()`, `.reverse()`, `.restart()`, and `.seek()`. | [skills/gsap-timeline/SKILL.md:85-92]() |
| **RegisterPlugin** | A mandatory step for using GSAP plugins (ScrollTrigger, Flip, etc.) to ensure they are recognized by the core engine and not tree-shaken by bundlers. | [skills/gsap-plugins/SKILL.md:15-26]() |

**Sources:** [skills/gsap-core/SKILL.md:46-65](), [skills/gsap-timeline/SKILL.md:15-42](), [skills/gsap-plugins/SKILL.md:15-26]()

---

## Technical Jargon & Abbreviations

### autoAlpha
A GSAP-specific property that combines `opacity` and `visibility`. When `autoAlpha` hits `0`, it sets `visibility: hidden` to prevent pointer events and improve rendering performance.
**Reference:** [skills/gsap-core/SKILL.md:85-85]()

### Context (`gsap.context()`)
A wrapper that records all GSAP animations and ScrollTriggers created within its scope. It is essential for framework integration because it allows for "one-call" cleanup via `ctx.revert()`.
**Reference:** [skills/gsap-react/SKILL.md:63-79](), [skills/gsap-frameworks/SKILL.md:53-54]()

### FLIP
An acronym for **First, Last, Invert, Play**. A technique used by the `Flip` plugin to animate layout changes (like reordering a list) by calculating the delta between two states and animating the transform.
**Reference:** [skills/gsap-plugins/SKILL.md:70-80]()

### Layout Thrashing
A performance bottleneck caused by interleaving DOM "reads" (e.g., `offsetHeight`) and "writes" (e.g., `style.top`), forcing the browser to recalculate the layout multiple times per frame.
**Reference:** [skills/gsap-performance/SKILL.md:32-34]()

### Scrub
A `ScrollTrigger` feature that links the progress of an animation directly to the scrollbar position. It can be a boolean (direct link) or a number (smooth "catch-up" time).
**Reference:** [skills/gsap-scrolltrigger/SKILL.md:52-52]()

**Sources:** [skills/gsap-core/SKILL.md:85-85](), [skills/gsap-react/SKILL.md:63-79](), [skills/gsap-plugins/SKILL.md:70-80](), [skills/gsap-performance/SKILL.md:32-34](), [skills/gsap-scrolltrigger/SKILL.md:52-52]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge high-level animation requirements to specific GSAP code entities and utility functions.

### Animation Strategy Mapping
This diagram maps common UI requirements to the specific GSAP Skill modules and classes.

```mermaid
graph TD
    "Natural Language Requirement" -->|"I need to sequence steps"| TL["gsap.timeline()"]
    "Natural Language Requirement" -->|"I need scroll effects"| ST["ScrollTrigger plugin"]
    "Natural Language Requirement" -->|"I need to math/map values"| UT["gsap.utils"]
    "Natural Language Requirement" -->|"I need to animate React"| RE["useGSAP() hook"]

    subgraph "Code Entity Space"
        TL --- TFile["skills/gsap-timeline/SKILL.md"]
        ST --- SFile["skills/gsap-scrolltrigger/SKILL.md"]
        UT --- UFile["skills/gsap-utils/SKILL.md"]
        RE --- RFile["skills/gsap-react/SKILL.md"]
    end
```
**Sources:** [skills/llms.txt:1-38](), [README.md:64-76]()

### Utility and Performance Mapping
This diagram maps performance optimization terms to the specific GSAP implementation functions.

```mermaid
graph LR
    "User Goal: Optimize Performance" -->|"Avoid Layout Thrashing"| T1["gsap.quickTo()"]
    "User Goal: Optimize Performance" -->|"GPU Acceleration"| T2["force3D: true"]
    "User Goal: Optimize Performance" -->|"Batch DOM updates"| T3["ScrollTrigger.batch()"]
    "User Goal: Optimize Performance" -->|"Cleanup/Memory"| T4["ctx.revert()"]

    subgraph "Implementation Entities"
        T1 --- PFile["skills/gsap-performance/SKILL.md"]
        T2 --- CFile["skills/gsap-core/SKILL.md"]
        T3 --- STFile["skills/gsap-scrolltrigger/SKILL.md"]
        T4 --- FFile["skills/gsap-frameworks/SKILL.md"]
    end
```
**Sources:** [skills/gsap-performance/SKILL.md:42-54](), [skills/gsap-scrolltrigger/SKILL.md:79-92](), [skills/gsap-frameworks/SKILL.md:135-143]()

---

## Utility Function Reference (`gsap.utils`)

GSAP provides a suite of pure mathematical and array helpers. Most follow the **function-form** pattern: if the final value is omitted, the utility returns a reusable function.

| Function | Purpose | Example |
|:---|:---|:---|
| `clamp()` | Restrict a value between min/max. | `gsap.utils.clamp(0, 100, 150) // 100` |
| `mapRange()` | Convert a value from one range to another. | `gsap.utils.mapRange(0, 1, 0, 360, 0.5) // 180` |
| `normalize()` | Map a value to a 0-1 progress. | `gsap.utils.normalize(100, 200, 150) // 0.5` |
| `interpolate()` | Blend between two values (numbers, colors, objects). | `gsap.utils.interpolate("red", "blue", 0.5)` |
| `random()` | Generate random values or pick from arrays. | `gsap.utils.random(-10, 10, true) // Returns function` |
| `snap()` | Snap a value to a grid or an array of values. | `gsap.utils.snap(10, 23) // 20` |
| `distribute()` | Create a function to spread values across a group. | `gsap.utils.distribute({ amount: 1, from: "center" })` |
| `toArray()` | Convert selectors, NodeLists, or JQuery objects to Arrays. | `gsap.utils.toArray(".box")` |

**Sources:** [skills/gsap-utils/SKILL.md:15-155]()

---

## Framework Integration Terminology

### `useGSAP()`
The official React hook for GSAP. It replaces `useEffect` and handles the creation of a `gsap.context()` automatically, ensuring that all animations are reverted when the component unmounts.
**Reference:** [skills/gsap-react/SKILL.md:24-44]()

### `contextSafe()`
A utility provided by `useGSAP()` to wrap functions that create animations *after* the initial render (e.g., click handlers). This ensures those animations are added to the context and cleaned up properly.
**Reference:** [skills/gsap-react/SKILL.md:80-111]()

### `revertOnUpdate`
A configuration option for `useGSAP()` that, when `true`, forces the context to revert and re-run every time the dependency array changes.
**Reference:** [skills/gsap-react/SKILL.md:49-61]()

### `scope`
The second argument in `gsap.context()` or a property in `useGSAP()`. It limits selector queries (like `".box"`) to a specific DOM subtree, preventing "leaky" selectors from affecting elements in other components.
**Reference:** [skills/gsap-frameworks/SKILL.md:121-127]()

**Sources:** [skills/gsap-react/SKILL.md:24-111](), [skills/gsap-frameworks/SKILL.md:121-127]()