<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Opal Component Library · fetched 2026-11-19 -->

# Opal Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/lib/opal/src/components/badge/Badge.test.tsx](web/lib/opal/src/components/badge/Badge.test.tsx)
- [web/lib/opal/src/components/badge/README.md](web/lib/opal/src/components/badge/README.md)
- [web/lib/opal/src/components/badge/components.tsx](web/lib/opal/src/components/badge/components.tsx)
- [web/lib/opal/src/components/badge/styles.css](web/lib/opal/src/components/badge/styles.css)
- [web/lib/opal/src/components/buttons/button/README.md](web/lib/opal/src/components/buttons/button/README.md)
- [web/lib/opal/src/components/buttons/button/components.tsx](web/lib/opal/src/components/buttons/button/components.tsx)
- [web/lib/opal/src/components/buttons/button/label.tsx](web/lib/opal/src/components/buttons/button/label.tsx)
- [web/lib/opal/src/components/buttons/line-item-button/README.md](web/lib/opal/src/components/buttons/line-item-button/README.md)
- [web/lib/opal/src/components/buttons/line-item-button/components.tsx](web/lib/opal/src/components/buttons/line-item-button/components.tsx)
- [web/lib/opal/src/components/buttons/select-button/components.tsx](web/lib/opal/src/components/buttons/select-button/components.tsx)
- [web/lib/opal/src/components/cards/card/Card.test.tsx](web/lib/opal/src/components/cards/card/Card.test.tsx)
- [web/lib/opal/src/components/cards/card/README.md](web/lib/opal/src/components/cards/card/README.md)
- [web/lib/opal/src/components/cards/card/components.tsx](web/lib/opal/src/components/cards/card/components.tsx)
- [web/lib/opal/src/components/cards/card/styles.css](web/lib/opal/src/components/cards/card/styles.css)
- [web/lib/opal/src/components/cards/empty-message-card/README.md](web/lib/opal/src/components/cards/empty-message-card/README.md)
- [web/lib/opal/src/components/cards/empty-message-card/components.tsx](web/lib/opal/src/components/cards/empty-message-card/components.tsx)
- [web/lib/opal/src/components/cards/fold/README.md](web/lib/opal/src/components/cards/fold/README.md)
- [web/lib/opal/src/components/cards/fold/components.tsx](web/lib/opal/src/components/cards/fold/components.tsx)
- [web/lib/opal/src/components/cards/fold/styles.css](web/lib/opal/src/components/cards/fold/styles.css)
- [web/lib/opal/src/components/cards/select-card/README.md](web/lib/opal/src/components/cards/select-card/README.md)
- [web/lib/opal/src/components/cards/select-card/components.tsx](web/lib/opal/src/components/cards/select-card/components.tsx)
- [web/lib/opal/src/components/cards/select-card/styles.css](web/lib/opal/src/components/cards/select-card/styles.css)
- [web/lib/opal/src/components/fold/README.md](web/lib/opal/src/components/fold/README.md)
- [web/lib/opal/src/components/fold/components.tsx](web/lib/opal/src/components/fold/components.tsx)
- [web/lib/opal/src/components/fold/styles.css](web/lib/opal/src/components/fold/styles.css)
- [web/lib/opal/src/components/index.ts](web/lib/opal/src/components/index.ts)
- [web/lib/opal/src/components/inputs/shared.css](web/lib/opal/src/components/inputs/shared.css)
- [web/lib/opal/src/core/animations/components.tsx](web/lib/opal/src/core/animations/components.tsx)
- [web/lib/opal/src/core/animations/styles.css](web/lib/opal/src/core/animations/styles.css)
- [web/lib/opal/src/core/interactive/container/README.md](web/lib/opal/src/core/interactive/container/README.md)
- [web/lib/opal/src/core/interactive/container/components.tsx](web/lib/opal/src/core/interactive/container/components.tsx)
- [web/lib/opal/src/core/interactive/stateful/styles.css](web/lib/opal/src/core/interactive/stateful/styles.css)
- [web/lib/opal/src/icons/PanelRight.test.tsx](web/lib/opal/src/icons/PanelRight.test.tsx)
- [web/lib/opal/src/icons/folder-open.tsx](web/lib/opal/src/icons/folder-open.tsx)
- [web/lib/opal/src/icons/folder-partial-open.tsx](web/lib/opal/src/icons/folder-partial-open.tsx)
- [web/lib/opal/src/icons/index.ts](web/lib/opal/src/icons/index.ts)
- [web/lib/opal/src/icons/panel-right.tsx](web/lib/opal/src/icons/panel-right.tsx)
- [web/lib/opal/src/layouts/README.md](web/lib/opal/src/layouts/README.md)
- [web/lib/opal/src/layouts/content/README.md](web/lib/opal/src/layouts/content/README.md)
- [web/lib/opal/src/layouts/content/components.tsx](web/lib/opal/src/layouts/content/components.tsx)
- [web/lib/opal/src/layouts/content/styles.css](web/lib/opal/src/layouts/content/styles.css)
- [web/lib/opal/src/layouts/index.ts](web/lib/opal/src/layouts/index.ts)
- [web/lib/opal/src/logos/Logos.test.tsx](web/lib/opal/src/logos/Logos.test.tsx)
- [web/lib/opal/src/logos/gmail.tsx](web/lib/opal/src/logos/gmail.tsx)
- [web/lib/opal/src/logos/google-drive.tsx](web/lib/opal/src/logos/google-drive.tsx)
- [web/lib/opal/src/shared.ts](web/lib/opal/src/shared.ts)
- [web/lib/opal/src/types.ts](web/lib/opal/src/types.ts)
- [web/src/hooks/useChatSessions.ts](web/src/hooks/useChatSessions.ts)
- [web/src/sections/Suggestions.tsx](web/src/sections/Suggestions.tsx)

</details>



## Purpose and Scope

The Opal Component Library (`@opal`) is the design system and comprehensive component architecture powering the Onyx Next.js frontend application (`web/lib/opal/`) [web/lib/opal/src/components/index.ts:1-317](). It provides a type-safe collection of core UI primitives, interactive buttons, cards, input fields, layout components, and an extensive icon set [web/lib/opal/src/components/index.ts:1-317](), [web/lib/opal/src/icons/index.ts:1-110](), [web/lib/opal/src/layouts/index.ts:1-152](). The library enforces consistent styling and interaction states via CSS custom properties managed by Tailwind CSS and CSS `@property` declarations, ensuring a unified visual and behavioral experience across Onyx admin consoles, chat views, and configuration panels [web/lib/opal/src/core/interactive/stateful/styles.css:1-38](), [web/lib/opal/src/layouts/content/styles.css:1-35]().

---

## 1. Package Structure and Architecture

The Opal package is organized into distinct modular subsystems that separate concerns and enable maintainability across core, layouts, components, icons, and types:

Title: Opal Package Namespace Architecture
```mermaid
graph TD
    subgraph "Opal Package Namespace [@opal]"
        OpalCore["Core Primitives<br/>web/lib/opal/src/core/"]
        OpalLayouts["Layout Primitives<br/>web/lib/opal/src/layouts/"]
        OpalComponents["UI Components<br/>web/lib/opal/src/components/index.ts"]
        OpalIcons["Iconography Registry<br/>web/lib/opal/src/icons/index.ts"]
        OpalTypes["Type Definitions<br/>web/lib/opal/src/types.ts"]
        OpalShared["Shared Constants & Tokens<br/>web/lib/opal/src/shared.ts"]
    end

    OpalComponents --> OpalCore
    OpalComponents --> OpalLayouts
    OpalComponents --> OpalTypes
    OpalComponents --> OpalShared
    OpalLayouts --> OpalCore
    OpalLayouts --> OpalTypes
    OpalLayouts --> OpalShared

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class OpalCore,OpalLayouts,OpalComponents,OpalIcons,OpalTypes,OpalShared default;
```

Sources: `[web/lib/opal/src/components/index.ts:1-317]`, `[web/lib/opal/src/icons/index.ts:1-110]`, `[web/lib/opal/src/layouts/index.ts:1-153]`, `[web/lib/opal/src/types.ts:1-193]`, `[web/lib/opal/src/shared.ts:1-178]`

---

## 2. Core Primitives and Interactive State Machine

Opal's interactive components utilize a state machine implemented through CSS attribute selectors and custom properties (`@property` declarations) [web/lib/opal/src/core/interactive/stateful/styles.css:1-38](). This machinery decouples background painting from foreground text and icon coloring, enabling smooth color transitions without JavaScript overhead [web/lib/opal/src/core/interactive/stateful/styles.css:1-13]().

Title: Interactive Component State Resolution Flow
```mermaid
graph TD
    subgraph "Interactive Component State Resolution"
        StatefulComponent["Interactive.Stateful<br/>(variant, state, interaction, disabled)"] --> ContainerComponent["Interactive.Container<br/>(width, rounding, size)"]
        ContainerComponent --> CSSMatrix["CSS Attribute Selector Matrix<br/>web/lib/opal/src/core/interactive/stateful/styles.css"]
        CSSMatrix --> BackgroundColor["Background Color (via Tailwind @apply bg-*)"]
        CSSMatrix --> ForegroundProperties["CSS Custom Properties Published<br/>--interactive-foreground & --interactive-foreground-icon"]
        ForegroundProperties --> ChildElements["Linked Text and Icons Render<br/>(inherits currentColor)"]
    end
    
    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class StatefulComponent,ContainerComponent,CSSMatrix,BackgroundColor,ForegroundProperties,ChildElements default;
```

### State Matrix Dimensions and Roles

- **States (`data-interactive-state`)**:
  - `"empty"`: Default unselected state [web/lib/opal/src/core/interactive/stateful/styles.css:15-15]()
  - `"filled"`: Non-selected but filled state [web/lib/opal/src/core/interactive/stateful/styles.css:15-15]()
  - `"selected"`: Actively selected state [web/lib/opal/src/core/interactive/stateful/styles.css:15-15]()
- **Variants (`data-interactive-variant`)**:
  - `"select-light"`, `"select-heavy"`, `"select-card"`, `"select-input"`, `"select-filter"`, `"sidebar-heavy"`, and `"sidebar-light"` [web/lib/opal/src/core/interactive/stateful/styles.css:16-16]().
- **Prominence (`data-interactive-prominence`)**:
  - `"primary"`, `"secondary"`, `"tertiary"` — used primarily within the `"select-heavy"` variant to adjust background tinting [web/lib/opal/src/core/interactive/stateful/styles.css:17-21]().

Sources: `[web/lib/opal/src/core/interactive/stateful/styles.css:1-38]`

---

## 3. Component Catalog

Opal offers a rich suite of atomic and composite components built on top of core primitives and layout containers.

### Buttons and Interactive Row Components
- **`Button`**: Standard button control supporting size variants, tooltips, responsive text hiding, and leading/trailing icons [web/lib/opal/src/components/buttons/button/components.tsx:32-50]().
- **`LineItemButton`**: A composite row component wrapping `Interactive.Stateful` -> `Interactive.Container` -> `ContentAction` -> `Content` [web/lib/opal/src/components/buttons/line-item-button/README.md:5-15](). It renders a focusable `<div role="button">` or an `<a>` anchor, preventing invalid button-in-button nesting while supporting `rightChildren` action elements [web/lib/opal/src/components/buttons/line-item-button/README.md:17-21]().
- **`SelectButton`, `RowAction`, `SidebarTab`, `LinkButton`, `TextButton`**: Specialized interactive button variants exported via `@opal/components` [web/lib/opal/src/components/index.ts:15-56]().

### Layouts and Content Blocks
- **`Content`**: Versatile layout component supporting inline or stacked orientations, titles, descriptions, status badges, suffixes, and inline editing hooks (`ContentEditHandle`) [web/lib/opal/src/layouts/content/components.tsx:38-146](). Driven by CSS custom properties like `--content-foreground` and `--content-foreground-icon` [web/lib/opal/src/layouts/content/styles.css:18-28]().
- **`RootLayout`, `SidebarLayouts`, `AuthLayouts`, `ConfirmationModalLayout`, `PageCenter`**: High-level layout structures providing structural scaffolding for the application [web/lib/opal/src/layouts/index.ts:83-152]().

### Inputs and Cards
- **Inputs**: `InputDateRangePicker`, `InputAvatar`, `InputKeyValue`, `InputImage`, `InputCurrency`, `InputNumber`, `InputSingleUpload`, `InputMultiUpload`, and `InputList` providing form controls built on shared input wrappers (`web/lib/opal/src/components/inputs/shared.css`) [web/lib/opal/src/components/index.ts:57-116](), [web/lib/opal/src/components/inputs/shared.css:19-27]().
- **Cards**: `Card`, `SelectCard`, `EmptyMessageCard`, and `MessageCard` components supporting status colors, borders, and spacing tokens [web/lib/opal/src/components/index.ts:210-238](), [web/lib/opal/src/types.ts:150-191]().

Sources: `[web/lib/opal/src/components/index.ts:1-276]`, `[web/lib/opal/src/components/buttons/button/components.tsx:32-50]`, `[web/lib/opal/src/components/buttons/line-item-button/README.md:1-27]`, `[web/lib/opal/src/layouts/content/components.tsx:38-146]`, `[web/lib/opal/src/layouts/content/styles.css:1-35]`, `[web/lib/opal/src/components/inputs/shared.css:1-27]`

---

## 4. Iconography System

The Opal icon system provides SVG icon components exported as React functional components complying with `IconFunctionComponent` typings (`web/lib/opal/src/icons/index.ts`) [web/lib/opal/src/icons/index.ts:1-110](). Icons inherit color from parent container styles via `currentColor`, enabling consistent theming across interactive states.

| Icon Symbol | File Export / Path | Category |
| :--- | :--- | :--- |
| `SvgActions` | `@opal/icons/actions` [web/lib/opal/src/icons/index.ts:1]() | Actions & Menus |
| `SvgCpu` | `@opal/icons/cpu` [web/lib/opal/src/icons/index.ts:63]() | AI & Processing |
| `SvgAlertCircle` | `@opal/icons/alert-circle` [web/lib/opal/src/icons/index.ts:20]() | Status & Feedback |
| `SvgEdit` | `@opal/icons/edit` [web/lib/opal/src/icons/index.ts:72]() | Editing Affordances |
| `SvgChevronDown` | `@opal/icons/chevron-down` [web/lib/opal/src/icons/index.ts:50]() | Navigation & Collapse |

Sources: `[web/lib/opal/src/icons/index.ts:1-110]`

---

## 5. Tailwind Integration, Shared Tokens, and Theme System

Opal relies on a structured token system defined in `web/lib/opal/src/types.ts` and `web/lib/opal/src/shared.ts`:

- **`SizeVariants` & `ContainerSizeVariants`**: Scales (`fit`, `full`, `xl`, `lg`, `md`, `sm`, `xs`, `2xs`) mapping to container heights, minimum widths, and padding tokens [web/lib/opal/src/types.ts:23-45](), [web/lib/opal/src/shared.ts:39-74]().
- **`Rounding`**: Corner radius steps (`0.5`, `1`, `2`, `3`, `4`, `5`, and `"full"`) converted via `roundingToRem()` [web/lib/opal/src/types.ts:68-68](), [web/lib/opal/src/shared.ts:160-162]().
- **`Spacing`**: Numeric spacing scale where step `N` corresponds to `N / 4` rem via `spacingToRem()` [web/lib/opal/src/types.ts:101-113](), [web/lib/opal/src/shared.ts:131-133]().

Sources: `[web/lib/opal/src/types.ts:1-193]`, `[web/lib/opal/src/shared.ts:1-178]`

---

## 6. Natural Language Space to Code Entity Space: Architecture Mapping

The following diagram bridges natural language concepts to their precise code entities within the Opal codebase:

Title: Natural Language to Code Entity Mapping for Opal
```mermaid
graph TD
    NLS_Core["Core Primitives & State"] --> CodeCore["web/lib/opal/src/core/"]
    NLS_Layouts["Layout Primitives & Content"] --> CodeLayouts["web/lib/opal/src/layouts/content/components.tsx"]
    NLS_Buttons["Interactive Buttons & Rows"] --> CodeButton["web/lib/opal/src/components/buttons/button/components.tsx"]
    NLS_Buttons --> CodeLineItem["web/lib/opal/src/components/buttons/line-item-button/components.tsx"]
    NLS_Inputs["Form Inputs & Uploads"] --> CodeInputs["web/lib/opal/src/components/inputs/shared.css"]
    NLS_Icons["Iconography Registry"] --> CodeIcons["web/lib/opal/src/icons/index.ts"]
    NLS_Tokens["Design Tokens & Types"] --> CodeTypes["web/lib/opal/src/types.ts"]
    NLS_Tokens --> CodeShared["web/lib/opal/src/shared.ts"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class NLS_Core,NLS_Layouts,NLS_Buttons,NLS_Inputs,NLS_Icons,NLS_Tokens,CodeCore,CodeLayouts,CodeButton,CodeLineItem,CodeInputs,CodeIcons,CodeTypes,CodeShared default;
```

Sources: `[web/lib/opal/src/components/index.ts:1-317]`, `[web/lib/opal/src/icons/index.ts:1-110]`, `[web/lib/opal/src/layouts/content/components.tsx:1-146]`, `[web/lib/opal/src/types.ts:1-193]`, `[web/lib/opal/src/shared.ts:1-178]`

---

## 7. Component Composition Flow

This diagram illustrates how composite components like `LineItemButton` assemble underlying core primitives, layout actions, and styling tokens:

Title: Component Composition Hierarchy Flow
```mermaid
graph TD
    LineItemBtn["LineItemButton<br/>web/lib/opal/src/components/buttons/line-item-button/components.tsx"] --> StatePrim["Interactive.Stateful"]
    StatePrim --> ContainerPrim["Interactive.Container"]
    ContainerPrim --> ContentAct["ContentAction<br/>web/lib/opal/src/layouts/content-action/components.tsx"]
    ContentAct --> ContentComp["Content<br/>web/lib/opal/src/layouts/content/components.tsx"]
    ContentComp --> TextComp["Text<br/>web/lib/opal/src/components/text/components.tsx"]
    ContentComp --> IconComp["IconFunctionComponent<br/>web/lib/opal/src/icons/index.ts"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class LineItemBtn,StatePrim,ContainerPrim,ContentAct,ContentComp,TextComp,IconComp default;
```

Sources: `[web/lib/opal/src/components/buttons/line-item-button/components.tsx:1-150]`, `[web/lib/opal/src/layouts/index.ts:1-25]`, `[web/lib/opal/src/layouts/content/components.tsx:1-146]`, `[web/lib/opal/src/icons/index.ts:1-110]`

---

