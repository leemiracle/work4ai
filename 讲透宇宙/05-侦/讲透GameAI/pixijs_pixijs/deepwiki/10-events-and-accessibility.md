<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 10 Events and Accessibility · fetched 2026-11-12 -->

# Events and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-events/SKILL.md
- src/accessibility/AccessibilityMixins.d.ts
- src/accessibility/AccessibilitySystem.ts
- src/accessibility/__tests__/AccessibilitySystem.test.ts
- src/accessibility/__tests__/accessibleTarget.test.ts
- src/accessibility/accessibilityTarget.ts
- src/events/EventBoundary.ts
- src/events/EventBoundaryTypes.ts
- src/events/EventSystem.ts
- src/events/EventsMixins.d.ts
- src/events/FederatedEvent.ts
- src/events/FederatedEventMap.ts
- src/events/FederatedEventTarget.ts
- src/events/FederatedMouseEvent.ts
- src/events/FederatedPointerEvent.ts
- src/events/FederatedWheelEvent.ts
- src/events/__docs__/events.md
- src/events/__tests__/EventBoundary.test.ts
- src/events/__tests__/EventSystem.test.ts
- src/events/deprecatedTypes.ts

</details>



The Events and Accessibility systems in PixiJS provide a robust infrastructure for handling user interactions and ensuring content is available to assistive technologies. These systems work in tandem to map low-level browser inputs (mouse, touch, pointer) to high-level scene graph interactions and accessible DOM representations.

## Federated Event System

PixiJS utilizes a **Federated Event System** that implements the [W3C Pointer Events](https://www.w3.org/TR/pointerevents/) standard. This system normalizes various input types into a single consistent API, allowing developers to write interaction logic once for both desktop and mobile platforms.

### Core Components

*   **`EventSystem`**: The main manager for input normalization. It listens to native browser events on the canvas and converts them into `FederatedEvent` objects [src/events/EventSystem.ts:202-210](). It also manages the `EventBoundary` and `EventsTicker` [src/events/EventSystem.ts:2-4]().
*   **`EventBoundary`**: Acts as a "barrier" for hit-testing and event dispatch. It determines which `Container` in the scene graph is the target of an event by performing recursive hit tests [src/events/EventBoundary.ts:80-86](). It also manages event propagation and pooling of `FederatedEvent` instances [src/events/EventBoundary.ts:139-140]().
*   **`FederatedEvent`**: A synthetic event class that mirrors the DOM `UIEvent` interface, providing standard properties like `target`, `currentTarget`, and `path`, as well as propagation control via `stopPropagation()` [src/events/FederatedEvent.ts:130-198](). Specific event types like `FederatedPointerEvent`, `FederatedMouseEvent`, and `FederatedWheelEvent` extend this base class [src/events/FederatedPointerEvent.ts:49-50]().
*   **`EventsTicker`**: A utility class that provides a mechanism for dispatching events on every frame, particularly useful for `dynamic` event modes [src/events/EventTicker.ts:4-4]().

### Interaction Flow

The following diagram illustrates how a native browser event is processed and dispatched through the PixiJS hierarchy.

**Event Propagation Architecture**

```mermaid
graph TD
    subgraph "Browser Layer"
        Native["Native Event (Pointer/Mouse/Touch)"]
    end

    subgraph "Event System Space"
        ES["EventSystem"]
        ET["EventsTicker"]
        EB["EventBoundary"]
        FE["FederatedEvent"]
        FPE["FederatedPointerEvent"]
        FME["FederatedMouseEvent"]
        FWE["FederatedWheelEvent"]
    end

    subgraph "Scene Graph Space"
        Root["rootTarget (Container)"]
        Target["Hit Target (Container)"]
    end

    Native -- "Dispatches" --> ES
    ES -- "Normalizes & Maps" --> EB
    EB -- "Hit Tests" --> Root
    Root -- "Propagates to" --> Target
    Target -- "Dispatches" --> FE
    FE -- "Subclasses" --> FPE
    FE -- "Subclasses" --> FME
    FE -- "Subclasses" --> FWE
    ES -- "Uses for dynamic events" --> ET
```

Sources: [src/events/EventSystem.ts:202-210](), [src/events/EventBoundary.ts:80-86](), [src/events/FederatedEvent.ts:130-198](), [src/events/EventTicker.ts:4-4](), [src/events/FederatedPointerEvent.ts:49-50]()

For details, see [Event System](#10.1).

---

## Accessibility System

The **Accessibility System** provides screen reader and keyboard navigation support by creating an accessible DOM layer that sits directly over the PixiJS canvas. This layer mirrors the interactive elements of the scene graph, allowing assistive technologies to interact with WebGL/WebGPU content as if it were standard HTML.

### Key Features

*   **`AccessibilitySystem`**: Manages the creation and positioning of a "shadow DOM" of `div` elements that overlay interactive containers [src/accessibility/AccessibilitySystem.ts:90-100](). It handles the mapping of PixiJS `Container` properties to HTML attributes for accessibility [src/accessibility/AccessibilitySystem.ts:181-193]().
*   **`accessibleTarget` Mixin**: Automatically mixed into the `Container` class, providing properties like `accessible`, `accessibleTitle`, and `tabIndex` to any display object [src/accessibility/accessibilityTarget.ts:175-187](). These properties control how the `AccessibilitySystem` generates the corresponding DOM elements.
*   **Automatic Activation**: By default, the system remains dormant until the user presses the `Tab` key, at which point the accessible overlay is generated [src/accessibility/AccessibilitySystem.ts:114-135](). This behavior can be configured via `AccessibilitySystemOptions` [src/accessibility/AccessibilitySystem.ts:33-54]().

### System Relationship

This diagram shows how the `AccessibilitySystem` bridges the internal `Container` state to external DOM elements used by screen readers.

**Accessibility Mapping Architecture**

```mermaid
graph LR
    subgraph "PixiJS Internal"
        C["Container"]
        AT["AccessibleTarget (Mixin)"]
    end

    subgraph "AccessibilitySystem"
        AS["AccessibilitySystem"]
        Pool["_pools (Div Recycling)"]
        AHTMLE["AccessibleHTMLElement"]
    end

    subgraph "DOM Layer"
        Div["HTML Div Element"]
        Canvas["HTMLCanvasElement"]
    end

    C -- "Applies properties" --> AT
    AT -- "Registers with" --> AS
    AS -- "Creates/Manages" --> AHTMLE
    AHTMLE -- "Is a" --> Div
    Div -- "Positioned over" --> Canvas
    AS -- "Uses for performance" --> Pool
```

Sources: [src/accessibility/AccessibilitySystem.ts:90-100](), [src/accessibility/accessibilityTarget.ts:148-163](), [src/accessibility/AccessibilityMixins.d.ts:7-7](), [src/accessibility/AccessibilitySystem.ts:164-165]()

### Interaction Modes

The system supports various `eventMode` settings on `Container` objects to optimize performance and define interaction behavior:

| Mode | Description |
| :--- | :--- |
| `none` | Ignores all interaction events, including children [src/events/FederatedEventTarget.ts:161](). |
| `passive` | **Default.** Does not emit events and ignores hit testing on itself and non-interactive children. Interactive children will still emit events [src/events/FederatedEventTarget.ts:161](). |
| `auto` | Does not emit events but is hit tested if parent is interactive [src/events/FederatedEventTarget.ts:161](). |
| `static` | Emits events and is hit tested. Use for stationary interactive elements like buttons [src/events/FederatedEventTarget.ts:161](). |
| `dynamic` | Emits events and is hit tested but will also receive mock interaction events fired from a ticker to allow for interaction when the mouse isn't moving [src/events/FederatedEventTarget.ts:161](). |

For details, see [Accessibility](#10.2).

---

