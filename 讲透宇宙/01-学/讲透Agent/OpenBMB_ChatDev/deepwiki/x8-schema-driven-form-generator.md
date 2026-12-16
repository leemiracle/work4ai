<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Schema-Driven Form Generator · fetched 2026-11-13 -->

# Schema-Driven Form Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/CollapsibleMessage.vue](frontend/src/components/CollapsibleMessage.vue)
- [frontend/src/components/DynamicFormField.vue](frontend/src/components/DynamicFormField.vue)
- [frontend/src/components/FormGenerator.vue](frontend/src/components/FormGenerator.vue)
- [frontend/src/components/InlineConfigRenderer.vue](frontend/src/components/InlineConfigRenderer.vue)
- [frontend/src/components/RichTooltip.vue](frontend/src/components/RichTooltip.vue)
- [frontend/src/pages/HomeView.vue](frontend/src/pages/HomeView.vue)

</details>



This page details the implementation of the schema-driven form generation system within the ChatDev Web Console. This system is crucial for dynamically rendering configuration forms for various entities like nodes, edges, and agents based on their defined schemas. It covers the `FormGenerator` modal stack, the `DynamicFormField` component and its various input types, the `RichTooltip` for providing help content, the `InlineConfigRenderer` for nested configurations, and the mechanism for fetching configuration schemas using breadcrumbs.

## FormGenerator Modal Stack

The `FormGenerator.vue` component [frontend/src/components/FormGenerator.vue:1-2808]() manages a stack of modals, allowing for nested configuration forms. When a user interacts with a field that requires further configuration (e.g., defining a sub-configuration or a list of items), a new modal is pushed onto the `modalStack`. This creates a hierarchical editing experience, where each modal represents a deeper level of configuration.

The `modalStack` is a reactive array of modal objects, each containing its own `formData`, `fieldSpecs`, `formError`, and other state variables [frontend/src/components/FormGenerator.vue:280-280](). The `FormGenerator` iterates through this stack, rendering each modal with an increasing `z-index` to ensure proper layering [frontend/src/components/FormGenerator.vue:2-8]().

Key functions for managing the modal stack include:
*   `openModal(config)`: Pushes a new modal onto the stack, initializing it with the provided configuration [frontend/src/components/FormGenerator.vue:300-300]().
*   `closeModal(modalId)`: Removes a specific modal from the stack [frontend/src/components/FormGenerator.vue:319-319]().
*   `openChildModal(parentModalId, field, childIndex)`: Opens a new modal for configuring a child entity, often used for list items or complex nested objects [frontend/src/components/FormGenerator.vue:1000-1000]().
*   `openConditionalChildModal(parentModalId, field)`: Opens a modal for a child configuration whose schema depends on a parent field's value (e.g., a `type` field determining the subsequent schema) [frontend/src/components/FormGenerator.vue:1090-1090]().

### Diagram: FormGenerator Modal Stack Interaction

```mermaid
graph TD
    subgraph "Web Console"
        A[User Interaction] --> B{Open Config Form};
        B -- "Calls openModal()" --> C(FormGenerator.vue);
        C -- "Pushes Modal 1 onto stack" --> D[Modal 1 (Root Config)];
        D -- "User interacts with nested field" --> E{Open Child Config};
        E -- "Calls openChildModal()" --> C;
        C -- "Pushes Modal 2 onto stack" --> F[Modal 2 (Child Config)];
        F -- "User interacts with another nested field" --> G{Open Grandchild Config};
        G -- "Calls openConditionalChildModal()" --> C;
        C -- "Pushes Modal 3 onto stack" --> H[Modal 3 (Grandchild Config)];
        H -- "User closes Modal 3" --> C;
        C -- "Removes Modal 3" --> F;
        F -- "User closes Modal 2" --> C;
        C -- "Removes Modal 2" --> D;
        D -- "User submits Modal 1" --> C;
        C -- "Submits form data" --> I(Backend API);
    end
```
Sources:
*   [frontend/src/components/FormGenerator.vue:1-2808]()

## DynamicFormField Types

The `DynamicFormField.vue` component [frontend/src/components/DynamicFormField.vue:1-1646]() is responsible for rendering individual form fields based on their schema definition. It supports a wide range of input types and complex structures.

Each `field` object passed to `DynamicFormField` contains properties like `name`, `type`, `displayName`, `description`, `required`, `enum`, `default`, `childNode`, `childRoutes`, `advance`, and `hidden` [frontend/src/components/FormGenerator.vue:280-280]().

Common field types and their rendering logic:

*   **Basic Inputs**: `string`, `number`, `boolean` (rendered as text inputs, number inputs, or checkboxes/toggles).
*   **Enums**: Rendered as dropdowns (`<select>`) with options derived from the `enum` array in the schema [frontend/src/components/DynamicFormField.vue:1000-1000]().
*   **Arrays**:
    *   **Simple arrays**: Rendered as text areas or multiple input fields.
    *   **Arrays of objects/child nodes**: Managed with "Add Item" buttons, where each item can be configured in a separate modal [frontend/src/components/DynamicFormField.vue:71-103]().
*   **Child Nodes (`field.childNode`)**: Represents a nested object that can be configured by opening a new modal. The button label dynamically changes between "Configure" and "Edit" [frontend/src/components/DynamicFormField.vue:18-59]().
*   **Conditional Child Routes (`field.childRoutes`)**: Used when the schema of a nested object depends on the value of another field (typically a `type` field). The `FormGenerator` determines the correct sub-schema to fetch based on the selected type [frontend/src/components/DynamicFormField.vue:114-171]().
*   **Variables (`field.isVar`)**: Allows users to define key-value pairs, often used for dynamic parameters. These are managed through a dedicated variable editing modal [frontend/src/components/FormGenerator.vue:125-159]().

### Diagram: DynamicFormField Rendering Logic

```mermaid
graph TD
    A[Field Object] --> B{Check field.childNode?};
    B -- "Yes" --> C{Is field a list?};
    C -- "Yes" --> D[Render "Add Item" button & list of items];
    C -- "No" --> E[Render "Configure/Edit" button];
    B -- "No" --> F{Check field.childRoutes?};
    F -- "Yes" --> G[Render "Configure/Edit" button for conditional child];
    F -- "No" --> H{Check field.type};
    H -- "string, number, boolean" --> I[Render basic input (text, number, checkbox)];
    H -- "enum" --> J[Render dropdown select];
    H -- "array" --> K[Render array input (text area or list of inputs)];
    H -- "object" --> L[Render object as nested fields or trigger child modal];
    H -- "isVar" --> M[Render variable input with add/edit buttons];

    D --> N(Open Child Modal for item);
    E --> N;
    G --> O(Open Conditional Child Modal);
    M --> P(Open Var Edit Modal);
```
Sources:
*   [frontend/src/components/DynamicFormField.vue:1-1646]()
*   [frontend/src/components/FormGenerator.vue:280-280]()
*   [frontend/src/components/FormGenerator.vue:71-103]()
*   [frontend/src/components/FormGenerator.vue:18-59]()
*   [frontend/src/components/FormGenerator.vue:114-171]()
*   [frontend/src/components/FormGenerator.vue:125-159]()

## RichTooltip Help Content

The `RichTooltip.vue` component [frontend/src/components/RichTooltip.vue:1-358]() provides detailed help information for form fields. It is integrated into `DynamicFormField` to display descriptions and examples when a user hovers over or focuses on the help icon next to a field label [frontend/src/components/DynamicFormField.vue:8-14]().

The tooltip content is passed via the `content` prop, which can include a `title`, `description`, `descriptions` (for multiple paragraphs), `examples`, and a `learnMoreUrl` [frontend/src/components/RichTooltip.vue:59-65](). The component handles positioning, ensuring the tooltip stays within the viewport, and supports keyboard accessibility [frontend/src/components/RichTooltip.vue:149-207]().

Sources:
*   [frontend/src/components/RichTooltip.vue:1-358]()
*   [frontend/src/components/DynamicFormField.vue:8-14]()
*   [frontend/src/components/RichTooltip.vue:59-65]()
*   [frontend/src/components/RichTooltip.vue:149-207]()

## InlineConfigRenderer

The `InlineConfigRenderer.vue` component [frontend/src/components/InlineConfigRenderer.vue:1-180]() is a specialized component used within `FormGenerator` to render nested configurations directly within the parent modal, rather than opening a new modal. This is particularly useful for configurations that are logically part of the parent but have their own sub-schema.

It recursively renders `DynamicFormField` instances for its `modal` prop, effectively embedding a sub-form. It also manages an "Advanced Settings" toggle to show/hide less frequently used fields [frontend/src/components/InlineConfigRenderer.vue:35-47](). The `FormGenerator` determines which fields should be rendered inline using the `isInlineConfigField` utility function [frontend/src/components/FormGenerator.vue:30-31]().

Sources:
*   [frontend/src/components/InlineConfigRenderer.vue:1-180]()
*   [frontend/src/components/InlineConfigRenderer.vue:35-47]()
*   [frontend/src/components/FormGenerator.vue:30-31]()

## Breadcrumbs-Driven Config Schema Fetching

The form generator relies on a "breadcrumbs" mechanism to fetch the correct configuration schema from the backend. When a user opens a form, the frontend sends a request to the backend API endpoint `/api/config_schema` [frontend/src/utils/apiFunctions.js:100-100]() with a `path` parameter. This `path` acts as a breadcrumb, specifying the exact location of the desired schema within the overall system configuration.

For example:
*   To get the schema for a node, the path might be `nodes.<node_type>`.
*   To get the schema for an agent's provider configuration, the path might be `nodes.agent.config.provider.<provider_type>`.

The backend's `schema_registry` (part of the entity system) uses this path to locate and return the corresponding JSON schema. This dynamic fetching allows the frontend to render highly specific and context-aware forms without needing to hardcode all possible configurations.

### Diagram: Schema Fetching Workflow

```mermaid
graph TD
    A[User Clicks "Configure Node"] --> B(FormGenerator.vue);
    B -- "Determines schema path: e.g., 'nodes.agent'" --> C(apiFunctions.js);
    C -- "GET /api/config_schema?path=nodes.agent" --> D(Backend API);
    D -- "Backend uses path to query schema_registry" --> E(schema_registry);
    E -- "Returns JSON Schema for 'nodes.agent'" --> D;
    D -- "Sends JSON Schema to frontend" --> C;
    C -- "Provides schema to FormGenerator" --> B;
    B -- "Renders form using DynamicFormField" --> F(DynamicFormField.vue);
```
Sources:
*   [frontend/src/utils/apiFunctions.js:100-100]()

---

