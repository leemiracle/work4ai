<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 5 Performance Best Practices · fetched 2026-11-19 -->

# Performance Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-performance/SKILL.md](skills/gsap-performance/SKILL.md)

</details>



Performance in GSAP is primarily about minimizing the browser's workload during the rendering pipeline. By leveraging GPU-accelerated properties and optimizing how updates are dispatched to the DOM, developers can achieve smooth 60fps (or higher) animations even on lower-end devices.

This section provides a high-level overview of the strategies used to reduce layout thrashing, paint costs, and CPU overhead.

## The Rendering Pipeline & Property Selection

The most significant performance gains come from choosing properties that avoid the "Layout" and "Paint" stages of the browser rendering pipeline.

*   **Compositor-Thread Properties**: Properties like `x`, `y`, `scale`, and `rotation` are handled by the compositor thread. They do not force the browser to recalculate the geometry of the page [skills/gsap-performance/SKILL.md:15-17]().
*   **Layout-Triggering Properties**: Animating `width`, `height`, `top`, or `left` forces a "Reflow," where the browser must recalculate the positions of all elements on the page. This is computationally expensive and often leads to "jank" [skills/gsap-performance/SKILL.md:20-22]().

### Recommended vs. Discouraged Properties

| Performance Level | Properties | Impact |
| :--- | :--- | :--- |
| **High (Optimized)** | `x`, `y`, `scale`, `rotation`, `opacity` | Handled by GPU/Compositor [skills/gsap-performance/SKILL.md:19]() |
| **Low (Expensive)** | `width`, `height`, `top`, `left`, `margin` | Triggers Layout/Reflow [skills/gsap-performance/SKILL.md:20]() |

For a deep dive into the browser rendering pipeline and how GSAP's `CSSPlugin` maps these aliases, see **[Compositor-Thread Animations & Property Selection](#5.1)**.

## High-Frequency Updates and Batching

When animations depend on rapidly changing inputs—such as mouse movement or scroll position—creating new tween objects every frame can lead to memory pressure and overhead.

*   **`gsap.quickTo()`**: For mouse followers or similar patterns, `gsap.quickTo()` reuses a single tween instance to pipe values to a specific property, significantly improving performance over standard `gsap.to()` calls [skills/gsap-performance/SKILL.md:44-54]().
*   **Staggers**: Using the `stagger` property is more efficient than manual loops (e.g., `.forEach()`) for animating many elements simultaneously [skills/gsap-performance/SKILL.md:38-39]().
*   **Read/Write Separation**: Interleaving DOM reads (e.g., `offsetHeight`) and writes (GSAP updates) causes layout thrashing. GSAP batches writes internally, but developers must ensure manual DOM reads are performed before or after animation blocks [skills/gsap-performance/SKILL.md:32-34]().

For implementation details on `quickTo` and batching strategies, see **[High-Frequency Updates & Resource Management](#5.2)**.

## Resource Management and Lifecycle

Animations that continue to run while off-screen or after a component has unmounted consume unnecessary CPU and memory.

*   **Cleanup**: Active tweens and `ScrollTrigger` instances should be killed or reverted when they are no longer needed, especially in Single Page Applications (SPAs) [skills/gsap-performance/SKILL.md:64-65, 79]().
*   **ScrollTrigger Refresh**: `ScrollTrigger.refresh()` is an expensive operation that recalculates all scroll positions. It should be debounced and only called when the page layout actually changes [skills/gsap-performance/SKILL.md:60-61]().
*   **Layer Promotion**: Using `will-change: transform` in CSS hints to the browser that an element should be promoted to its own GPU layer, though this should be used judiciously to avoid memory bloat [skills/gsap-performance/SKILL.md:24-30, 77]().

### Performance Logic Flow

The following diagram illustrates the decision-making process for optimizing an animation.

```mermaid
graph TD
    "Start Animation Design" --> "Identify Property"
    "Identify Property" --> "Is it Transform/Opacity?"
    "Is it Transform/Opacity?" -- "Yes" --> "Use gsap.to() / gsap.from()"
    "Is it Transform/Opacity?" -- "No" --> "Can x/y/scale replace it?"
    "Can x/y/scale replace it?" -- "Yes" --> "Use Transform Alias"
    "Can x/y/scale replace it?" -- "No" --> "Accept Layout Cost"
    
    "Use Transform Alias" --> "High Frequency Update?"
    "High Frequency Update?" -- "Yes" --> "gsap.quickTo()"
    "High Frequency Update?" -- "No" --> "Standard Tween"
    
    "Standard Tween" --> "Multiple Elements?"
    "Multiple Elements?" -- "Yes" --> "Use stagger"
    "Multiple Elements?" -- "No" --> "Single Tween"
    
    "Single Tween" --> "Add will-change: transform"
```
**Sources:** [skills/gsap-performance/SKILL.md:15-54]()

### Performance Entity Mapping

This diagram maps performance concepts to specific GSAP methods and CSS properties.

```mermaid
graph LR
    subgraph "Browser Concepts"
        "Layout_Reflow"["Layout / Reflow"]
        "Compositor_Thread"["Compositor Thread"]
        "GPU_Acceleration"["GPU Acceleration"]
    end

    subgraph "GSAP / CSS Entities"
        "quickTo"["gsap.quickTo()"]
        "stagger"["stagger: 0.1"]
        "transform_props"["x, y, scale, rotation"]
        "will_change"["will-change: transform"]
        "refresh"["ScrollTrigger.refresh()"]
    end

    "transform_props" --> "Compositor_Thread"
    "will_change" --> "GPU_Acceleration"
    "quickTo" --> "Compositor_Thread"
    "refresh" -- "Triggers" --> "Layout_Reflow"
    "stagger" -- "Optimizes" --> "Compositor_Thread"
```
**Sources:** [skills/gsap-performance/SKILL.md:15-61]()

---

### Child Pages
*   **[Compositor-Thread Animations & Property Selection](#5.1)**: Detailed rules for choosing properties and understanding the rendering pipeline.
*   **[High-Frequency Updates & Resource Management](#5.2)**: Advanced techniques for `quickTo`, batching, and lifecycle cleanup.

---

