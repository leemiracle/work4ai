<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Dashboard Extension API · fetched 2026-11-17 -->

# Dashboard Extension API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/extending-the-dashboard/theming/show-colour-value-inspection.gif](docs/docs/guides/extending-the-dashboard/theming/show-colour-value-inspection.gif)
- [docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx](docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx)
- [docs/docs/reference/dashboard/extensions-api/toolbar.mdx](docs/docs/reference/dashboard/extensions-api/toolbar.mdx)
- [docs/docs/reference/index.mdx](docs/docs/reference/index.mdx)
- [packages/admin-ui-plugin/src/api/api-extensions.ts](packages/admin-ui-plugin/src/api/api-extensions.ts)
- [packages/dashboard/src/lib/components/data-input/money-input.tsx](packages/dashboard/src/lib/components/data-input/money-input.tsx)
- [packages/dashboard/src/lib/components/data-table/data-table-pagination.tsx](packages/dashboard/src/lib/components/data-table/data-table-pagination.tsx)
- [packages/dashboard/src/lib/components/shared/copyable-text.tsx](packages/dashboard/src/lib/components/shared/copyable-text.tsx)
- [packages/dashboard/src/lib/components/shared/form-field-wrapper.tsx](packages/dashboard/src/lib/components/shared/form-field-wrapper.tsx)
- [packages/dashboard/src/lib/components/shared/translatable-form-field.tsx](packages/dashboard/src/lib/components/shared/translatable-form-field.tsx)
- [packages/dashboard/src/lib/components/ui/input-group.tsx](packages/dashboard/src/lib/components/ui/input-group.tsx)
- [packages/dashboard/src/lib/framework/component-registry/component-registry.tsx](packages/dashboard/src/lib/framework/component-registry/component-registry.tsx)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts)
- [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts](packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/data-table.ts](packages/dashboard/src/lib/framework/extension-api/logic/data-table.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/form-components.ts](packages/dashboard/src/lib/framework/extension-api/logic/form-components.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts](packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/data-table.ts](packages/dashboard/src/lib/framework/extension-api/types/data-table.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/detail-forms.ts](packages/dashboard/src/lib/framework/extension-api/types/detail-forms.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/form-components.ts](packages/dashboard/src/lib/framework/extension-api/types/form-components.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/layout.ts](packages/dashboard/src/lib/framework/extension-api/types/layout.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/login.ts](packages/dashboard/src/lib/framework/extension-api/types/login.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/navigation.ts](packages/dashboard/src/lib/framework/extension-api/types/navigation.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/widgets.ts](packages/dashboard/src/lib/framework/extension-api/types/widgets.ts)
- [packages/dashboard/src/lib/framework/form-engine/overridden-form-component.tsx](packages/dashboard/src/lib/framework/form-engine/overridden-form-component.tsx)
- [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx](packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx)
- [packages/dashboard/src/lib/framework/page/detail-page.tsx](packages/dashboard/src/lib/framework/page/detail-page.tsx)
- [packages/dashboard/src/lib/framework/registry/registry-types.ts](packages/dashboard/src/lib/framework/registry/registry-types.ts)
- [packages/dashboard/src/lib/graphql/graphql-env.d.ts](packages/dashboard/src/lib/graphql/graphql-env.d.ts)
- [packages/dashboard/src/lib/hooks/use-page-block.tsx](packages/dashboard/src/lib/hooks/use-page-block.tsx)
- [packages/dev-server/graphql/graphql-env.d.ts](packages/dev-server/graphql/graphql-env.d.ts)
- [packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx](packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx)
- [packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts](packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts)
- [packages/dev-server/test-plugins/reviews/api/api-extensions.ts](packages/dev-server/test-plugins/reviews/api/api-extensions.ts)
- [packages/dev-server/test-plugins/reviews/dashboard/index.tsx](packages/dev-server/test-plugins/reviews/dashboard/index.tsx)

</details>



## Purpose and Scope

This document describes the extension API for the Modern React-based Dashboard (`@vendure/dashboard`). It covers how to create custom functionality through routes, navigation sections, page blocks, detail forms, and bulk actions.

The Dashboard extension system allows developers to integrate custom UI components directly into the administrative interface. These extensions are defined using the `defineDashboardExtension` function, which registers various UI elements into a `globalRegistry` for runtime consumption.

---

## Extension System Overview

The Dashboard provides a unified registration point for all extensions. Every type of customization is defined through the `DashboardExtension` interface.

### Extension Types

The Dashboard supports the following primary extension types:

| Extension Type | Purpose | Key Interface/Class |
|---------------|---------|--------------|
| **Custom Routes** | Add new pages or views | `DashboardRouteDefinition` |
| **Nav Sections** | Add or modify navigation menu items | `DashboardNavSectionDefinition` |
| **Page Blocks** | Inject content into existing pages | `DashboardPageBlockDefinition` |
| **Detail Forms** | Extend entity detail pages with custom inputs | `DashboardDetailFormExtensionDefinition` |
| **Bulk Actions** | Add actions to data tables for multiple items | `BulkAction` |
| **Custom Form Components** | Define reusable inputs for custom fields | `DashboardCustomFormComponents` |
| **Widgets** | Add dashboard cards to the Insights page | `DashboardWidgetDefinition` |

**Sources:** [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:37-131](), [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:89-133]()

### Extension Registration Flow

The following diagram illustrates how an extension is registered and stored within the Dashboard's internal registries.

```mermaid
graph TB
    subgraph "Extension Definition Space"
        UserDef["defineDashboardExtension"]
        ExtObj["DashboardExtension Object"]
    end
    
    subgraph "Logic Layer (packages/dashboard/src/lib/framework/extension-api/logic/)"
        NavLogic["registerNavigationExtensions"]
        LayoutLogic["registerLayoutExtensions"]
        FormLogic["registerFormComponentExtensions"]
        TableLogic["registerDataTableExtensions"]
    end
    
    subgraph "Code Entity Space (globalRegistry)"
        NavReg["navMenuConfig / navMenuModifiers"]
        ActionBarReg["dashboardActionBarItemRegistry"]
        BlockReg["dashboardPageBlockRegistry"]
        FormReg["inputComponents / displayComponents"]
        BulkReg["bulkActionsRegistry"]
    end
    
    UserDef --> ExtObj
    ExtObj --> NavLogic
    ExtObj --> LayoutLogic
    ExtObj --> FormLogic
    ExtObj --> TableLogic
    
    NavLogic --> NavReg
    LayoutLogic --> ActionBarReg
    LayoutLogic --> BlockReg
    FormLogic --> FormReg
    TableLogic --> BulkReg
```

**Sources:** [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:90-131](), [packages/dashboard/src/lib/framework/registry/registry-types.ts:18-35]()

---

## Navigation and Routes

### Custom Routes
Custom routes allow developers to add new URLs to the dashboard. These are registered using `registerRoute` which integrates with the TanStack Router.

**Sources:** [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts:38-59](), [packages/dashboard/src/lib/framework/extension-api/types/navigation.ts:34-60]()

### Navigation Sections
The `navSections` property allows adding new sections to the sidebar. It can be an array of definitions or a modifier function for full control.

*   **Array Form**: Declaratively adds new sections via `addNavMenuSection`.
*   **Function Form**: Receives `NavMenuConfig` and returns a modified version. This runs after all array-form registrations.

**Sources:** [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:43-74](), [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts:19-36]()

---

## Page Layout Extensions

The `Page` component acts as the root for dashboard views, providing context for `PageBlock` and `PageActionBar` extensions.

### Page Blocks
Page blocks allow injecting React components into specific slots (e.g., "main" or "side") on a page. They are rendered based on a `pageId` and a `column` identifier.

```mermaid
graph LR
    subgraph "Natural Language: Layout Slots"
        SlotMain["Main Content Area"]
        SlotSide["Sidebar/Context Panel"]
    end
    
    subgraph "Code Entities: Layout Engine"
        PageLayout["PageLayout component"]
        PageBlock["PageBlock component"]
        GetBlocks["getDashboardPageBlocks(pageId)"]
        BlockDef["DashboardPageBlockDefinition"]
    end
    
    SlotMain --> PageBlock
    SlotSide --> PageBlock
    PageLayout --> GetBlocks
    GetBlocks --> BlockDef
    BlockDef --> PageBlock
```

**Sources:** [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx:95-123](), [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx:215-223](), [packages/dashboard/src/lib/framework/extension-api/types/layout.ts:45-79]()

### Action Bar Items
Action bar items are injected into the top-right area of a page. They can be positioned relative to existing items using `order: 'before' | 'after'` and an `itemId`.

**Sources:** [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx:16-17](), [packages/dashboard/src/lib/framework/extension-api/types/layout.ts:11-43]()

---

## Detail Forms and Inputs

The `DetailPage` component provides a standard way to render entity forms. It automatically maps GraphQL types to input components.

### Form Field Wrappers
For manual form construction, `FormFieldWrapper` and `TranslatableFormFieldWrapper` provide consistent styling, labels, descriptions, and error handling.

*   `FormFieldWrapper`: Standard wrapper for `react-hook-form` controllers.
*   `TranslatableFormFieldWrapper`: Specifically handles Vendure's translation array structure, automatically selecting the correct index based on the user's active content language.

**Sources:** [packages/dashboard/src/lib/components/shared/form-field-wrapper.tsx:75-112](), [packages/dashboard/src/lib/components/shared/translatable-form-field.tsx:152-191]()

### Custom Form Components
Extensions can register custom input components for specific custom field types or to override default behavior.

| Component | Purpose |
|-----------|---------|
| `MoneyInput` | Handles currency formatting and minor units (e.g., cents) |
| `AffixedInput` | Input with prefix/suffix (e.g., currency symbols) |
| `DefaultInputForType` | Factory that selects the input based on GraphQL type |

**Sources:** [packages/dashboard/src/lib/components/data-input/money-input.tsx:22-129](), [packages/dashboard/src/lib/framework/page/detail-page.tsx:110-121]()

---

## Data Table Bulk Actions

Bulk actions allow users to select multiple rows in a data table and perform an operation.

### Implementation
A bulk action is defined as a component that receives the current selection. It is registered via the `dataTables` extension point.

```tsx
// Example Bulk Action
{
    pageId: 'product-list',
    bulkActions: [{
        component: (props) => (
            <DataTableBulkActionItem
                onClick={() => console.log(props.selection)}
                label="My Action"
                icon={InfoIcon}
            />
        ),
    }]
}
```

**Sources:** [packages/dev-server/test-plugins/reviews/dashboard/index.tsx:150-166](), [packages/dashboard/src/lib/framework/extension-api/types/data-table.ts:34-44]()

---

## Example: Comprehensive Extension

The following code snippet demonstrates how multiple extension points are combined in a single plugin.

```tsx
import { defineDashboardExtension } from '@vendure/dashboard';

defineDashboardExtension({
    routes: [
        { path: '/reviews', component: ReviewList, navMenuItem: { sectionId: 'catalog', title: 'Reviews' } }
    ],
    pageBlocks: [{
        id: 'review-summary',
        component: ReviewSummaryBlock,
        location: { pageId: 'product-detail', column: 'side', position: { blockId: 'main-form', order: 'after' } }
    }],
    dataTables: [{
        pageId: 'product-list',
        bulkActions: [{ component: MyBulkActionComponent }]
    }]
});
```

**Sources:** [packages/dev-server/test-plugins/reviews/dashboard/index.tsx:19-186]()

---

