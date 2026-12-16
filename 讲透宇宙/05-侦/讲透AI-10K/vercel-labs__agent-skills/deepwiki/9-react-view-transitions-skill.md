<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 9 react-view-transitions Skill · fetched 2026-11-19 -->

# react-view-transitions Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions.zip](skills/react-view-transitions.zip)
- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/README.md](skills/react-view-transitions/README.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/react-view-transitions/metadata.json](skills/react-view-transitions/metadata.json)
- [skills/react-view-transitions/references/implementation.md](skills/react-view-transitions/references/implementation.md)

</details>



The `react-view-transitions` skill provides a comprehensive guide for implementing smooth, native-feeling animations using React's View Transition API and the browser's native `document.startViewTransition`. It focuses on declarative animation orchestration using the `<ViewTransition>` component, `addTransitionType`, and CSS pseudo-elements, ensuring graceful degradation for unsupported browsers [skills/react-view-transitions/SKILL.md:1-12]().

### Core Animation Logic
The skill bridges the gap between React's state transitions and the browser's View Transition API. Instead of manual DOM manipulation, it utilizes React's internal handling to auto-assign `view-transition-name` and manage the transition lifecycle [skills/react-view-transitions/SKILL.md:61-70]().

#### Natural Language to Code Entity Mapping: Core API

| Concept | Code Entity | Role |
|:---|:---|:---|
| **Declaration** | `<ViewTransition>` | Component that marks a DOM subtree for transition [skills/react-view-transitions/SKILL.md:61-67](). |
| **Contextual Tagging** | `addTransitionType` | Function to label a transition (e.g., 'nav-forward') for CSS targeting [skills/react-view-transitions/SKILL.md:125-135](). |
| **Trigger (Imperative)** | `startTransition` | Wraps state changes to signal an animatable transition [skills/react-view-transitions/SKILL.md:80-81](). |
| **Trigger (Declarative)** | `Suspense` | Automatically triggers transitions when content resolves [skills/react-view-transitions/SKILL.md:103-111](). |
| **Animation Style** | `::view-transition-old` | CSS pseudo-element targeting the outgoing snapshot [skills/react-view-transitions/SKILL.md:114-121](). |

Sources: [skills/react-view-transitions/SKILL.md:61-121](), [skills/react-view-transitions/AGENTS.md:88-111]()

### System Architecture Overview

The following diagram illustrates how the React View Transition system connects user-defined components to the browser's rendering engine.

**View Transition Data Flow**
```mermaid
graph TD
  subgraph "React Space"
    A["User Action"] --> B["startTransition()"]
    B --> C["addTransitionType('nav-forward')"]
    D["<ViewTransition>"] -- "reads types" --> E["Component Props"]
    E -- "enter/exit/share" --> F["CSS Class Assignment"]
  end

  subgraph "Browser Space"
    F -- "React Internal" --> G["document.startViewTransition()"]
    G --> H["::view-transition-group"]
    H --> I["::view-transition-old"]
    H --> J["::view-transition-new"]
  end
```
Sources: [skills/react-view-transitions/SKILL.md:61-158](), [skills/react-view-transitions/AGENTS.md:88-175]()

---

### Sub-Pages

#### [9.1 Skill Overview and Core API](#)
Details the activation triggers for the skill and the technical specification of the `<ViewTransition>` component. It covers the four primary triggers: `enter`, `exit`, `update`, and `share`, and explains why standard `setState` does not trigger animations [skills/react-view-transitions/SKILL.md:57-81]().
*For details, see [Skill Overview and Core API](#9.1)*

#### [9.2 Transition Patterns](#)
Documents the five prioritized patterns for spatial communication: Shared element morphs, Suspense reveals, List identity, State changes, and Route-level transitions. It emphasizes the `default="none"` paradigm to prevent accidental animations [skills/react-view-transitions/SKILL.md:14-40]().
*For details, see [Transition Patterns](#9.2)*

#### [9.3 CSS Recipes and Animation System](#)
Provides the standardized CSS architecture for transitions, including timing variables like `--duration-enter` and specific pseudo-element selectors. It includes ready-to-use recipes for slides, fades, and morphs [skills/react-view-transitions/SKILL.md:102-121]().
*For details, see [CSS Recipes and Animation System](#9.3)*

#### [9.4 Next.js Integration](#)
Explains how to use view transitions within the Next.js App Router, including the `experimental.viewTransition` flag and the `transitionTypes` prop on `next/link` for directional navigation [skills/react-view-transitions/SKILL.md:43-47](), [skills/react-view-transitions/README.md:12-12]().
*For details, see [Next.js Integration](#9.4)*

#### [9.5 Constraints and Known Limitations](#)
Covers critical implementation rules, such as the placement of `<ViewTransition>` before DOM nodes to avoid animation suppression and handling browser compatibility [skills/react-view-transitions/SKILL.md:82-98]().
*For details, see [Constraints and Known Limitations](#9.5)*

---

### Implementation Workflow Summary

The skill mandates a specific sequence for adding transitions to an application:
1.  **Audit:** Identify triggers, Suspense boundaries, and shared elements [skills/react-view-transitions/references/implementation.md:5-29]().
2.  **Global CSS:** Inject standardized recipes and timing variables [skills/react-view-transitions/references/implementation.md:30-35]().
3.  **Isolation:** Use `viewTransitionName` to prevent persistent UI (like headers) from flashing during transitions [skills/react-view-transitions/references/implementation.md:36-47]().
4.  **Directional Logic:** Apply `addTransitionType` for spatial depth [skills/react-view-transitions/references/implementation.md:48-98]().
5.  **Reveal & Morph:** Layer Suspense and shared element transitions [skills/react-view-transitions/references/implementation.md:105-152]().

Sources: [skills/react-view-transitions/references/implementation.md:1-152](), [skills/react-view-transitions/SKILL.md:51-55]()

---

