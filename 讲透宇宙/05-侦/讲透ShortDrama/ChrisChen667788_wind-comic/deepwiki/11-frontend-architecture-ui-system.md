<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 11 Frontend Architecture & UI System · fetched 2026-11-12 -->

# Frontend Architecture & UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/short-video/plan/route.ts
- app/auth/page.tsx
- app/cases/page.tsx
- app/cinema-theme.css
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/globals.css
- app/layout.tsx
- app/page.tsx
- app/pricing/page.tsx
- components/AgentWorkspace.tsx
- components/cinema/effects.tsx
- components/cinema/primitives.tsx
- components/create/language-picker.tsx
- components/creation/ResolutionSelector.tsx
- components/motion-provider.tsx
- components/skip-link.tsx
- components/ui/dialog.tsx
- components/ui/image-lightbox.tsx
- e2e/keyboard.spec.ts
- e2e/reduced-motion.spec.ts
- e2e/smoke.spec.ts
- lib/short-video.ts
- lib/system-language.ts
- playwright.config.ts
- tests/cinema-effects.test.tsx

</details>



The Wind Comic frontend is built on **Next.js 14** using the **App Router** architecture. It features a high-density, cinematic design system characterized by the "Warm Ink Black & Gold" aesthetic. The system is designed to handle complex, multi-track video editing and real-time collaborative workflows while maintaining accessibility standards.

## Core UI Philosophy & Design System

The visual identity, referred to in the codebase as the **Cinema Theme**, is defined by a "Warm Ink Black" base (`#0A0A0B`) contrasted with "Deep Amber" (`#C9A35E`) and "Gold" (`#E8C547`) accents [app/globals.css:4-25](). The architecture utilizes a CSS variable stack to manage theme switching, particularly for the specialized `cinema-page` layout used in the timeline editor [app/cinema-theme.css:16-35]().

### Visual Primitives
*   **Double-Bezel (Doppelrand):** Surfaces like `GlassCard` and `BezelCard` use layered shadows and gradients to simulate machined metal edges [app/globals.css:148-165]().
*   **Film Grain Overlay:** A global, fixed-position SVG noise filter is applied to the body to create a printed, tactile texture [app/layout.tsx:43-44](), [app/globals.css:94-103]().
*   **Cinematic Primitives:** Custom components like `TimecodeChip` (frame-accurate time display) and `SlateCard` (movie clapperboard style headers) reinforce the production studio metaphor [components/cinema/primitives.tsx:26-47](), [components/cinema/primitives.tsx:116-137]().

For details, see [Design System & Global Styles](#11.1).

**Sources:** [app/globals.css:4-67](), [app/cinema-theme.css:1-42](), [components/cinema/primitives.tsx:3-187]()

---

## Layout & Navigation Structure

The application follows a tiered navigation structure, separating public-facing landing pages from the authenticated "Studio" dashboard.

### Dashboard Architecture
The main dashboard utilizes an **Asymmetric Bento Layout** [app/dashboard/page.tsx:45-47](). Instead of uniform grids, it prioritizes the `Create Hero` card (occupying a 7x2 span) to drive the primary user action: project initiation [app/dashboard/page.tsx:49-73]().

| Route | Component | Purpose |
| :--- | :--- | :--- |
| `/` | `Home` | Cinematic full-bleed hero with video fallback [app/page.tsx:16-58]() |
| `/dashboard` | `DashboardPage` | System metrics, recent generations, and "Continue" prompts [app/dashboard/page.tsx:14-43]() |
| `/dashboard/create` | `CreateFlow` | Multi-step project initiation wizard |
| `/dashboard/short-video`| `ShortVideoStudio` | 15s CineSpark "Cockpit" for rapid storyboard generation [app/dashboard/short-video/page.tsx:4-14]() |

For details, see [Dashboard, Navigation & Key Pages](#11.2).

**Sources:** [app/page.tsx:58-142](), [app/dashboard/page.tsx:45-102](), [app/dashboard/short-video/page.tsx:33-146]()

---

## Technical Architecture & Real-Time Collaboration

The frontend bridges local state management with a real-time synchronization layer for multi-user editing.

### Component Relationship Diagram
This diagram illustrates how global providers wrap the application and how specialized UI primitives interact with the theme layer.

```mermaid
graph TD
    subgraph "Global Context [app/layout.tsx]"
        Root["RootLayout"] --> AP["AuthProvider"]
        Root --> MP["MotionProvider"]
        Root --> TP["ToastProvider"]
    end

    subgraph "Theme Layer"
        GSS["globals.css (Warm Ink Black)"]
        CT["cinema-theme.css (Studio Amber)"]
    end

    subgraph "UI Primitives [components/cinema/]"
        BC["BezelCard"]
        SC["SlateCard"]
        EB["BorderBeam"]
        TC["TimecodeChip"]
    end

    subgraph "Specialized Views"
        DV["Dashboard (Bento)"]
        SV["Short Video Studio"]
        CTM["Cinema Timeline (Yjs)"]
    end

    AP -.-> DV
    MP --> EB
    GSS --> DV
    CT --> SV
    CT --> CTM
    BC --> DV
    SC --> SV
    TC --> CTM
```
**Sources:** [app/layout.tsx:33-59](), [app/globals.css:4-14](), [app/cinema-theme.css:2-14](), [components/cinema/primitives.tsx:3-12]()

### Real-Time Synchronization
For concurrent timeline editing, the system integrates **Yjs**. The `useYjs` hook manages the connection to the `ws-server.mjs`, enabling segment-level locking and live cursor presence. This prevents state collisions when multiple "Directors" edit the same project script or shot sequence.

For details, see [Real-Time Collaboration (Yjs)](#11.3).

---

## Accessibility & Motion Performance

The UI implements a strict accessibility (a11y) policy, particularly regarding motion. The system uses the `useReducedMotion` hook from `framer-motion` to disable non-essential animations, auto-playing videos, and "shimmer" effects if the user has system-level reduced motion preferences enabled [app/page.tsx:18-20](), [app/globals.css:108-122]().

### UI Entity Mapping
Mapping of visual concepts to their specific code implementations:

```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Machined Metal Surface"]
        B["Frame-level Time"]
        C["Project Header"]
        D["Infinite Scroll"]
        E["Pulsing Glow"]
    end

    subgraph "Code Entity Space"
        A1["BezelCard [app/dashboard/page.tsx:7]()"]
        B1["TimecodeChip [components/cinema/primitives.tsx:26]()"]
        C1["SlateCard [components/cinema/primitives.tsx:116]()"]
        D1["Marquee [components/cinema/effects.tsx:153]()"]
        E1["BorderBeam [components/cinema/effects.tsx:74]()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
**Sources:** [app/dashboard/page.tsx:7](), [components/cinema/primitives.tsx:26-116](), [components/cinema/effects.tsx:74-153]()

---

## Child Pages
*   **[11.1 Design System & Global Styles](#)**: Deep dive into the CSS variable stack, `Doppelrand` surfaces, and the cinema theme primitives.
*   **[11.2 Dashboard, Navigation & Key Pages](#)**: Details on the Bento layout, project management UI, and the 15s CineSpark studio.
*   **[11.3 Real-Time Collaboration (Yjs)](#)**: Implementation details of the Yjs WebSocket bridge, persistence, and concurrent editing locks.

---

