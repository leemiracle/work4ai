<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 10 UI Component Library (@calcom/ui) · fetched 2026-11-19 -->

# UI Component Library (@calcom/ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/refer/page.tsx](apps/web/app/(use-page-wrapper)/refer/page.tsx)
- [apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx](apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx)
- [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx](apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx)
- [apps/web/components/ui/UsernameAvailability/index.tsx](apps/web/components/ui/UsernameAvailability/index.tsx)
- [packages/app-store/stripepayment/lib/getCustomerAndCheckoutSession.ts](packages/app-store/stripepayment/lib/getCustomerAndCheckoutSession.ts)
- [packages/lib/hooks/useUserAgentData.test.ts](packages/lib/hooks/useUserAgentData.test.ts)
- [packages/lib/hooks/useUserAgentData.ts](packages/lib/hooks/useUserAgentData.ts)
- [packages/prisma/migrations/20241031084229_add_reassign_by_column_to_booking/migration.sql](packages/prisma/migrations/20241031084229_add_reassign_by_column_to_booking/migration.sql)
- [packages/trpc/server/routers/loggedInViewer/stripeCustomer.handler.ts](packages/trpc/server/routers/loggedInViewer/stripeCustomer.handler.ts)
- [packages/ui/components/address/index.ts](packages/ui/components/address/index.ts)
- [packages/ui/components/badge/index.ts](packages/ui/components/badge/index.ts)
- [packages/ui/components/card/FormCard.tsx](packages/ui/components/card/FormCard.tsx)
- [packages/ui/components/dialog/ConfirmationDialogContent.tsx](packages/ui/components/dialog/ConfirmationDialogContent.tsx)
- [packages/ui/components/dialog/Dialog.tsx](packages/ui/components/dialog/Dialog.tsx)
- [packages/ui/components/dialog/dialog.test.tsx](packages/ui/components/dialog/dialog.test.tsx)
- [packages/ui/components/dropdown/Dropdown.tsx](packages/ui/components/dropdown/Dropdown.tsx)
- [packages/ui/components/dropdown/index.ts](packages/ui/components/dropdown/index.ts)
- [packages/ui/components/editor/Editor.test.tsx](packages/ui/components/editor/Editor.test.tsx)
- [packages/ui/components/editor/Editor.tsx](packages/ui/components/editor/Editor.tsx)
- [packages/ui/components/editor/ExampleTheme.ts](packages/ui/components/editor/ExampleTheme.ts)
- [packages/ui/components/editor/index.ts](packages/ui/components/editor/index.ts)
- [packages/ui/components/editor/nodes/VariableNode.test.ts](packages/ui/components/editor/nodes/VariableNode.test.ts)
- [packages/ui/components/editor/plugins/AddVariablesDropdown.test.tsx](packages/ui/components/editor/plugins/AddVariablesDropdown.test.tsx)
- [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx](packages/ui/components/editor/plugins/AddVariablesDropdown.tsx)
- [packages/ui/components/editor/plugins/AutoLinkPlugin.test.tsx](packages/ui/components/editor/plugins/AutoLinkPlugin.test.tsx)
- [packages/ui/components/editor/plugins/CustomEnterKeyPlugin.test.tsx](packages/ui/components/editor/plugins/CustomEnterKeyPlugin.test.tsx)
- [packages/ui/components/editor/plugins/EditablePlugin.test.tsx](packages/ui/components/editor/plugins/EditablePlugin.test.tsx)
- [packages/ui/components/editor/plugins/EditablePlugin.tsx](packages/ui/components/editor/plugins/EditablePlugin.tsx)
- [packages/ui/components/editor/plugins/ToolbarPlugin.test.tsx](packages/ui/components/editor/plugins/ToolbarPlugin.test.tsx)
- [packages/ui/components/editor/plugins/ToolbarPlugin.tsx](packages/ui/components/editor/plugins/ToolbarPlugin.tsx)
- [packages/ui/components/editor/plugins/customEnterKeyPlugin.tsx](packages/ui/components/editor/plugins/customEnterKeyPlugin.tsx)
- [packages/ui/components/editor/stylesEditor.css](packages/ui/components/editor/stylesEditor.css)
- [packages/ui/components/editor/types.ts](packages/ui/components/editor/types.ts)
- [packages/ui/components/form/index.ts](packages/ui/components/form/index.ts)
- [packages/ui/components/form/inputs/Input.tsx](packages/ui/components/form/inputs/Input.tsx)
- [packages/ui/components/form/inputs/TextField.tsx](packages/ui/components/form/inputs/TextField.tsx)
- [packages/ui/components/form/inputs/input.test.tsx](packages/ui/components/form/inputs/input.test.tsx)
- [packages/ui/components/form/inputs/types.d.ts](packages/ui/components/form/inputs/types.d.ts)
- [packages/ui/components/form/select/Select.tsx](packages/ui/components/form/select/Select.tsx)
- [packages/ui/components/form/select/components.tsx](packages/ui/components/form/select/components.tsx)
- [packages/ui/components/form/select/types.ts](packages/ui/components/form/select/types.ts)
- [packages/ui/components/form/switch/Switch.tsx](packages/ui/components/form/switch/Switch.tsx)
- [packages/ui/components/form/toggleGroup/BooleanToggleGroup.tsx](packages/ui/components/form/toggleGroup/BooleanToggleGroup.tsx)
- [packages/ui/components/navigation/index.ts](packages/ui/components/navigation/index.ts)

</details>



The `@calcom/ui` package is a shared collection of reusable React components designed to provide a consistent visual language across the Cal.diy monorepo. It is utilized by both the main web application (`apps/web`) and the platform atoms (`packages/atoms`).

The library leverages **Tailwind CSS** for styling, **Radix UI** for accessible primitives, and **class-variance-authority (CVA)** for managing component variants and states.

## Component Architecture

The library is organized into functional categories, ranging from basic input primitives to complex compound components like the rich text editor and dialog systems.

### Visual Identity & Code Association
The following diagram maps the conceptual UI elements to their corresponding implementations within the `@calcom/ui` workspace.

**UI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Clickable Action"]
        B["User Input Field"]
        C["Modal Overlay"]
        D["Selection List"]
        E["Rich Formatting"]
    end

    subgraph "Code Entity Space (@calcom/ui)"
        A --> B1["Button"]
        B --> T1["TextField"]
        B --> T2["PasswordField"]
        C --> D1["Dialog"]
        C --> D2["DialogContent"]
        D --> S1["Select"]
        E --> ED["Editor (Lexical)"]
    end

    style B1 stroke-width:2px
    style T1 stroke-width:2px
    style D1 stroke-width:2px
    style ED stroke-width:2px
```
**Sources:** [packages/ui/components/dialog/Dialog.tsx:16-31](), [packages/ui/components/form/inputs/TextField.tsx:14-54](), [packages/ui/components/editor/Editor.tsx:37-57](), [packages/ui/components/form/inputs/Input.tsx:16-55]()

## Core Component Groups

### Form Components & Input Primitives
Cal.diy uses a robust set of form primitives that integrate with `react-hook-form`. These include basic `Input` and `TextField` components, as well as specialized pickers.

*   **TextField & Input**: Base input styles are defined using CVA in `inputStyles` to ensure consistent borders, rings, and focus states [packages/ui/components/form/inputs/TextField.tsx:14-54]().
*   **Specialized Inputs**: Includes `PasswordField` with visibility toggles [packages/ui/components/form/inputs/Input.tsx:16-55](), `EmailField` [packages/ui/components/form/inputs/Input.tsx:71-83](), and `TextAreaField` [packages/ui/components/form/inputs/Input.tsx:105-138]().
*   **Select**: A wrapper around `react-select` that uses custom `OptionComponent` and `ControlComponent` to match the design system [packages/ui/components/form/select/Select.tsx:49-125](), [packages/ui/components/form/select/components.tsx:39-89]().
*   **Switch**: Accessible toggle component built on `@radix-ui/react-switch` [packages/ui/components/form/switch/Switch.tsx:53-87]().

For detailed documentation on properties and usage, see **[Form Components & Input Primitives (#10.1)]**.

### Dialogs & Navigation
Modal interactions and layout navigation are handled by standardized components to maintain user context.

*   **Dialog System**: Built on `@radix-ui/react-dialog`, providing `DialogContent` with two primary modes: `creation` (standard) and `confirmation` (icon + message layout) [packages/ui/components/dialog/Dialog.tsx:92-112]().
*   **Dialog Footer**: Standardized sticky footer for action buttons [packages/ui/components/dialog/Dialog.tsx:151-165]().

For details on modal flows and tabbed navigation, see **[Dialogs, Navigation & Rich Text Editor (#10.2)]**.

### Rich Text Editor
The `Editor` component is a sophisticated implementation based on **Lexical**. It supports:
*   **Markdown**: Integration via `MarkdownShortcutPlugin` with configurable transformers [packages/ui/components/editor/Editor.tsx:113-122]().
*   **Variable Injection**: Allows users to insert dynamic placeholders (e.g., `{EVENT_NAME}`) via `AddVariablesDropdown` and `AddVariablesPlugin` [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx:19-100](), [packages/ui/components/editor/Editor.tsx:111-111]().
*   **Toolbar**: A comprehensive formatting bar including block types (Headings, Lists) and link editing [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:42-49](), [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:85-225]().

For implementation details, see **[Dialogs, Navigation & Rich Text Editor (#10.2)]**.

## Design System Integration

The library relies on a central theme and utility functions to manage styles.

### Theming & Styling
Styling is utility-first via Tailwind. Components use the `classNames` utility to resolve conflicting classes. CVA (Class Variance Authority) is used to define component variants like size and state [packages/ui/components/form/inputs/TextField.tsx:14-54]().

**Component Style Generation**
```mermaid
graph LR
    subgraph "Style Definition"
        CVA["cva() definition"]
    end
    
    subgraph "Runtime Application"
        Props["Component Props (size, variant)"] --> Fn["inputStyles(props)"]
        Fn --> Final["Tailwind String"]
    end
    
    CVA -.-> Fn
```
**Sources:** [packages/ui/components/form/inputs/TextField.tsx:14-54](), [packages/ui/components/dialog/Dialog.tsx:16-31]()

### Shared Logic & Feature Components
Some UI components bridge the gap between pure UI and features. For example, `UsernameAvailability` dynamically switches between `UsernameTextfield` and `PremiumTextfield` based on user status and self-hosting configuration [apps/web/components/ui/UsernameAvailability/index.tsx:36-42]().

**Sources:**
- [packages/ui/components/dialog/Dialog.tsx]()
- [packages/ui/components/form/inputs/TextField.tsx]()
- [packages/ui/components/form/inputs/Input.tsx]()
- [packages/ui/components/form/select/Select.tsx]()
- [packages/ui/components/form/select/components.tsx]()
- [packages/ui/components/form/switch/Switch.tsx]()
- [packages/ui/components/editor/Editor.tsx]()
- [packages/ui/components/editor/plugins/ToolbarPlugin.tsx]()
- [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx]()
- [apps/web/components/ui/UsernameAvailability/index.tsx]()

---

