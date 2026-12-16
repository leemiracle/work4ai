<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 3 GSAP Core Skills · fetched 2026-11-19 -->

# GSAP Core Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-core/SKILL.md](skills/gsap-core/SKILL.md)
- [skills/llms.txt](skills/llms.txt)

</details>



This page provides a high-level overview of the foundational GSAP (GreenSock Animation Platform) skills. GSAP is a framework-agnostic JavaScript animation library designed for high-performance UI animations, complex sequencing, and scroll-driven interactions [skills/gsap-core/SKILL.md:3-30]().

The repository organizes these capabilities into modular "skills," each defined by a `SKILL.md` file containing structured metadata (frontmatter) and technical implementation rules [skills/llms.txt:3-4]().

## Skill Architecture

The GSAP skills ecosystem is divided into five primary domains. Each domain addresses a specific aspect of the animation lifecycle, from basic property manipulation to complex scroll orchestration and framework integration.

### Natural Language to Code Mapping
The following diagram maps common developer intents (Natural Language Space) to the specific GSAP modules and code entities (Code Entity Space) that fulfill them.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Animate this button'"]
        B["'Wait for A, then do B'"]
        C["'Animate on scroll'"]
        D["'Clean up in React'"]
        E["'Map 0-1 to 0-500'"]
    end

    subgraph "Code Entity Space (GSAP Modules)"
        A --> Core["gsap-core"]
        B --> Timeline["gsap-timeline"]
        C --> ST["gsap-scrolltrigger"]
        D --> React["gsap-react"]
        E --> Utils["gsap-utils"]

        Core -.-> f1["gsap.to()"]
        Timeline -.-> f2["gsap.timeline()"]
        ST -.-> f3["ScrollTrigger.create()"]
        React -.-> f4["useGSAP()"]
        Utils -.-> f5["gsap.utils.mapRange()"]
    end
```
Sources: [skills/llms.txt:7-29](), [skills/gsap-core/SKILL.md:48-51]()

---

## 3.1 gsap-core: Tweens, Easing & Transforms
The core engine handles individual animations (Tweens). It includes the `CSSPlugin` for DOM manipulation and provides the four primary methods for state transition: `to()`, `from()`, `fromTo()`, and `set()` [skills/gsap-core/SKILL.md:46-51](). It also manages high-performance transform aliases like `x`, `y`, `scale`, and `rotation` which bypass slow layout properties [skills/gsap-core/SKILL.md:71-81]().

For details, see [gsap-core: Tweens, Easing & Transforms](#3.1).

## 3.2 gsap-timeline: Sequencing & Playback
Timelines are containers for tweens and other timelines. They allow for precise choreographing of complex sequences using the **Position Parameter** (e.g., `"<"` to start with previous, or `"+=1"` for relative offsets) [skills/llms.txt:11-13](). Timelines provide a single point of control for pausing, reversing, or seeking an entire sequence of animations.

For details, see [gsap-timeline: Sequencing & Playback](#3.2).

## 3.3 gsap-scrolltrigger: Scroll-Driven Animations
`ScrollTrigger` allows animations to be triggered by or scrubbed via the scrollbar position [skills/llms.txt:15-17](). Key features include "pinning" elements in place during scroll, "scrubbing" (linking playhead to scroll distance), and managing the refresh lifecycle for dynamic layouts [skills/gsap-scrolltrigger/SKILL.md:15-17]().

For details, see [gsap-scrolltrigger: Scroll-Driven Animations](#3.3).

## 3.4 gsap-plugins: Extended Plugin Suite
GSAP’s functionality is extended via a robust plugin architecture. Users must use `gsap.registerPlugin()` to activate these features [skills/gsap-plugins/SKILL.md:21](). This suite includes specialized tools like `Flip` for layout transitions, `Draggable` for interaction, and `MorphSVGPlugin` for complex vector shape morphing [skills/llms.txt:19-21]().

For details, see [gsap-plugins: Extended Plugin Suite](#3.4).

## 3.5 gsap-utils: Math & Functional Helpers
The `gsap.utils` namespace provides a collection of mathematical and functional tools that solve common animation challenges, such as `clamp()`, `random()`, and `mapRange()` [skills/gsap-utils/SKILL.md:23-25](). These utilities are often "curried," returning functions that can be used directly within tween `vars` objects for dynamic value generation.

For details, see [gsap-utils: Math & Functional Helpers](#3.5).

---

## Core System Relationship
The following diagram illustrates how the core engine (`gsap-core`) acts as the foundation for all other specialized modules.

**GSAP Module Hierarchy**
```mermaid
graph BT
    subgraph "Specialized Layers"
        ST["gsap-scrolltrigger"]
        PL["gsap-plugins"]
        RCT["gsap-react"]
    end

    subgraph "Orchestration Layer"
        TL["gsap-timeline"]
    end

    subgraph "Foundation"
        Core["gsap-core"]
        Utils["gsap-utils"]
    end

    ST --> TL
    TL --> Core
    PL --> Core
    RCT --> Core
    Utils -.-> Core
```
Sources: [skills/gsap-core/SKILL.md:13-15](), [skills/llms.txt:1-38]()

---

