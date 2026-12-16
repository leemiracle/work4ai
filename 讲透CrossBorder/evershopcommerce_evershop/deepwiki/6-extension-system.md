<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 6 Extension System · fetched 2026-11-17 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



## Purpose and Scope

This document describes the extension architecture in Evershop, including how extensions integrate with the core platform, the bootstrap pattern for registering extension capabilities, and the registry systems that enable extensibility. For information about creating custom extensions, see [Creating Extensions](#6.1). For details on hooks and processors, see [Hooks and Processors](#6.3). For the bootstrap pattern implementation details, see [Bootstrap Pattern](#6.2).

## Extension Architecture Overview

Evershop implements a modular extension system where extensions are independent packages that register capabilities during application bootstrap. Extensions can add functionality without modifying core code by utilizing various registry systems.

```mermaid
graph TB
    subgraph "Extension Package Structure"
        EXT_DIR["extensions/my-extension/"]
        EXT_PKG["package.json"]
        EXT_BOOT["bootstrap.js"]
        EXT_SERVICES["services/"]
        EXT_COMPONENTS["components/"]
    end
    
    subgraph "Core Application"
        APP_BOOT["Application Bootstrap"]
        REGISTRY["Registry Systems"]
        MODULES["Core Modules"]
    end
    
    subgraph "Registries"
        PROC_REG["Processor Registry<br/>addProcessor()"]
        HOOK_REG["Hook Registry<br/>hookBefore/hookAfter()"]
        WIDGET_REG["Widget Registry<br/>registerWidget()"]
        CONFIG_REG["Configuration Schema"]
    end
    
    EXT_DIR --> EXT_PKG
    EXT_DIR --> EXT_BOOT
    EXT_DIR --> EXT_SERVICES
    EXT_DIR --> EXT_COMPONENTS
    
    APP_BOOT --> EXT_BOOT
    EXT_BOOT --> PROC_REG
    EXT_BOOT --> HOOK_REG
    EXT_BOOT --> WIDGET_REG
    EXT_BOOT --> CONFIG_REG
    
    PROC_REG --> REGISTRY
    HOOK_REG --> REGISTRY
    WIDGET_REG --> REGISTRY
    CONFIG_REG --> REGISTRY
    
    REGISTRY --> MODULES
```

**Sources:** [packages/evershop/package.json:1-247](), [package.json:1-61](), High-level Diagram 6

## Extension Loading and Configuration

Extensions are enabled through the application configuration file. The `system.extensions` array declares which extensions to load and their file paths.

**Configuration Structure:**

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | Unique identifier for the extension |
| `resolve` | string | Path to extension directory relative to project root |
| `enabled` | boolean | Whether the extension is active |

**Example configuration:**

```json
{
  "system": {
    "extensions": [
      {
        "name": "sample",
        "resolve": "extensions/sample",
        "enabled": true
      }
    ]
  }
}
```

Extensions are loaded during application bootstrap, after core modules but before the application starts processing requests. Each enabled extension's `bootstrap.js` file is executed to register capabilities.

**Sources:** [packages/create-evershop-app/createEverShopApp.js:616-631](), High-level Diagram 6

## Bootstrap Pattern

Extensions register their capabilities through a default export function in their `bootstrap.js` file. This function is executed once during application startup and provides access to all core services and registries.

```mermaid
graph LR
    subgraph "Bootstrap Execution Flow"
        START["Application Start"]
        LOAD_CORE["Load Core Modules"]
        LOAD_EXT["Load Extensions"]
        EXEC_BOOT["Execute bootstrap.js"]
        REGISTER["Register Capabilities"]
        APP_READY["Application Ready"]
    end
    
    START --> LOAD_CORE
    LOAD_CORE --> LOAD_EXT
    LOAD_EXT --> EXEC_BOOT
    EXEC_BOOT --> REGISTER
    REGISTER --> APP_READY
```

**Bootstrap file structure:**

```javascript
export default () => {
  // Register processors
  addProcessor('processorName', handlerFunction, priority);
  
  // Extend configuration schema
  addProcessor('configurationSchema', (schema) => {
    merge(schema, {...});
    return schema;
  });
  
  // Register widgets
  registerWidget({
    type: 'widget_type',
    name: 'Widget Name',
    // ...
  });
  
  // Set configuration defaults
  config.util.setModuleDefaults('moduleName', {...});
};
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-241](), [packages/evershop/src/modules/catalog/bootstrap.js:1-159](), High-level Diagram 6

## Processor Registry

The processor registry implements a chain-of-responsibility pattern where multiple handlers can process data sequentially. Processors are registered with a name (identifier), handler function, and priority value.

### Processor Registration

```javascript
addProcessor(name, handler, priority)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Unique identifier for the processor chain |
| `handler` | function | Function that processes and returns data |
| `priority` | number | Execution order (lower numbers execute first) |

**Common processor chains:**

| Processor Name | Purpose | Example Usage |
|----------------|---------|---------------|
| `configurationSchema` | Extend application configuration validation schema | Add new config sections |
| `cartItemFields` | Define cart item data fields and resolvers | Add custom pricing fields |
| `productCollectionFilters` | Register filters for product queries | Add search filters |
| `categoryCollectionFilters` | Register filters for category queries | Add sorting options |
| `attributeCollectionFilters` | Register filters for attribute queries | Add filtering criteria |
| `cmsPageCollectionFilters` | Register filters for CMS page queries | Add status filters |
| `widgetCollectionFilters` | Register filters for widget queries | Add type filters |

### Configuration Schema Extension

Extensions can extend the configuration schema by adding a processor to the `configurationSchema` chain. This enables validation and IntelliSense for extension-specific configuration.

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      myExtension: {
        type: 'object',
        properties: {
          apiKey: {
            type: 'string'
          },
          enabled: {
            type: 'boolean'
          }
        }
      }
    }
  });
  return schema;
});
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-133](), [packages/evershop/src/modules/catalog/bootstrap.js:18-64](), [packages/evershop/src/lib/util/registry.js]()

## Widget Registry System

The widget registry manages CMS content blocks that can be placed in different areas of the storefront and admin panel. Widgets consist of two React components: a settings component (for configuration) and a display component (for rendering).

### Widget Registration API

```mermaid
graph TB
    subgraph "Widget Lifecycle"
        REGISTER["registerWidget(widget)"]
        VALIDATE["Validate Widget Properties"]
        STORE["Store in WidgetManager"]
        FREEZE["Freeze on First Read"]
        RENDER["Render in Areas"]
    end
    
    subgraph "Widget Properties"
        TYPE["type: string"]
        NAME["name: string"]
        DESC["description: string"]
        SETTING["settingComponent: path"]
        COMP["component: path"]
        ENABLED["enabled: boolean"]
        DEFAULTS["defaultSettings: object"]
    end
    
    REGISTER --> VALIDATE
    VALIDATE --> STORE
    STORE --> FREEZE
    FREEZE --> RENDER
    
    TYPE --> VALIDATE
    NAME --> VALIDATE
    DESC --> VALIDATE
    SETTING --> VALIDATE
    COMP --> VALIDATE
    ENABLED --> VALIDATE
    DEFAULTS --> VALIDATE
```

### Widget Interface

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `type` | string | Yes | Unique identifier (alphanumeric and underscores only) |
| `name` | string | Yes | Display name for admin UI |
| `description` | string | No | Brief description of widget purpose |
| `settingComponent` | string | Yes | Absolute path to settings React component (must start with uppercase) |
| `component` | string | Yes | Absolute path to display React component (must start with uppercase) |
| `enabled` | boolean | No | Whether widget is available (default: true) |
| `defaultSettings` | object | No | Default configuration values |

### Widget Manager Functions

```javascript
// Register new widget
registerWidget(widget: Widget): boolean

// Update existing widget properties
updateWidget(widgetType: string, updates: Partial<Widget>): boolean

// Remove widget
removeWidget(widgetType: string): boolean

// Retrieve widget by type
getWidget(widgetType: string): Widget | undefined

// Check if widget exists
hasWidget(widgetType: string): boolean

// Get all widgets (freezes manager)
getAllWidgets(): Widget[]

// Get enabled widgets only (freezes manager)
getEnabledWidgets(): Widget[]
```

### Widget Manager Immutability

The widget manager enforces immutability after the first read operation (`getAllWidgets()` or `getEnabledWidgets()`). Once frozen, attempting to call `registerWidget()`, `updateWidget()`, or `removeWidget()` throws an error. This ensures all widget registration happens during the bootstrap phase.

**Example widget registration:**

```javascript
import path from 'path';
import { CONSTANTS } from '../../lib/helpers.js';
import { registerWidget } from '../../lib/widget/widgetManager.js';

export default () => {
  registerWidget({
    type: 'text_block',
    settingComponent: path.resolve(
      CONSTANTS.MODULESPATH,
      'cms/components/TextBlockSetting.js'
    ),
    component: path.resolve(
      CONSTANTS.MODULESPATH,
      'cms/components/TextBlock.js'
    ),
    name: 'Text block',
    description: 'Add rich text content',
    defaultSettings: {
      className: 'page-width'
    },
    enabled: true
  });
};
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:1-385](), [packages/evershop/src/modules/cms/bootstrap.js:157-215](), [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js:1-168]()

## Extension Points

Extensions can hook into various points in the application to extend functionality. These extension points are implemented through processor chains, hooks, and field registries.

### Collection Filters

Collection filters enable extensions to add query filters for data collections. Filters are registered via processor chains specific to each entity type.

**Available collection filter processors:**

- `productCollectionFilters` - Filters for product queries
- `categoryCollectionFilters` - Filters for category queries  
- `collectionCollectionFilters` - Filters for collection queries
- `attributeCollectionFilters` - Filters for attribute queries
- `attributeGroupCollectionFilters` - Filters for attribute group queries
- `cmsPageCollectionFilters` - Filters for CMS page queries
- `widgetCollectionFilters` - Filters for widget queries

**Example: Adding custom product filter:**

```javascript
addProcessor('productCollectionFilters', (filters) => {
  filters.push({
    key: 'onSale',
    operation: ['eq'],
    callback: (query, operation, value) => {
      if (value === true) {
        query.andWhere('sale_price', 'IS NOT', null);
      }
    }
  });
  return filters;
}, 10);
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:84-138](), [packages/evershop/src/modules/cms/bootstrap.js:217-239]()

### Cart Field Registration

Extensions can add custom fields to cart items through the `cartItemFields` processor. This enables custom pricing calculations, discounts, or metadata.

**Example: Adding cart item field:**

```javascript
import { addProcessor } from '../../lib/util/registry.js';

export default () => {
  addProcessor('cartItemFields', (fields) => {
    fields.push({
      key: 'customField',
      resolver: async (item) => {
        // Calculate custom field value
        return computedValue;
      },
      dependencies: ['qty', 'finalPrice']
    });
    return fields;
  }, 0);
};
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:16-17](), High-level Diagram 7

### GraphQL Type Extensions

Extensions can add GraphQL type extensions, queries, mutations, and resolvers by placing `.graphql` schema files and corresponding resolvers in their directory structure following the same conventions as core modules.

**Sources:** High-level Diagram 6

## Widget Instance Loading

Widget instances are loaded dynamically based on the current route and widget configuration. The loading logic determines which widgets to display and where.

```mermaid
graph TB
    subgraph "Widget Loading Flow"
        REQ["Request with currentRoute"]
        CHECK_ADMIN{"Is Admin Route?"}
        CHECK_EDIT{"Is widgetEdit or widgetNew?"}
        QUERY_DB["Query widget table"]
        FILTER_ENABLED["Filter by status=true"]
        FILTER_ROUTE["Filter by route match"]
        FILTER_TYPE["Filter by enabled types"]
        RETURN["Return widget instances"]
    end
    
    REQ --> CHECK_ADMIN
    CHECK_ADMIN -->|Yes| CHECK_EDIT
    CHECK_ADMIN -->|No| QUERY_DB
    CHECK_EDIT -->|widgetEdit| QUERY_DB
    CHECK_EDIT -->|widgetNew| FILTER_TYPE
    CHECK_EDIT -->|Other| RETURN
    QUERY_DB --> FILTER_ENABLED
    FILTER_ENABLED --> FILTER_ROUTE
    FILTER_ROUTE --> FILTER_TYPE
    FILTER_TYPE --> RETURN
```

Widget instances are stored in the `widget` database table with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `uuid` | string | Unique identifier |
| `type` | string | Widget type (must be registered) |
| `area` | string | Area ID where widget appears |
| `sort_order` | integer | Display order within area |
| `status` | boolean | Whether widget is active |
| `route` | jsonb | Array of route IDs where widget displays |
| `settings` | jsonb | Widget-specific configuration |

**Route matching:** The `route` field supports wildcard matching - widgets with `["all"]` display on all routes, while specific route IDs target individual pages.

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-51](), [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:1-166]()

## GraphQL Integration

Extensions integrate with the GraphQL API through widget type resolvers and queries. The `widgetTypes` query retrieves all registered widget metadata for the admin UI.

**Available queries:**

- `widgetTypes` - Returns all registered widget types with metadata
- `widgetType(code: String!)` - Returns specific widget type by code
- `textWidget(...)` - Renders text widget with provided settings
- `bannerWidget(...)` - Renders banner widget with provided settings
- `slideshowWidget(...)` - Renders slideshow widget with provided settings
- `basicMenuWidget(...)` - Renders menu widget with provided settings

**Example GraphQL query:**

```graphql
query {
  widgetTypes {
    code
    name
    description
    settingComponent
    component
    defaultSettings
    createWidgetUrl
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-50](), [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:66-75]()

## Extension Package Structure

Extensions follow a standard directory structure within the `extensions/` folder. Each extension is a separate npm package with its own `package.json`.

**Standard structure:**

```
extensions/
└── my-extension/
    ├── package.json
    ├── bootstrap.js
    ├── services/
    │   └── customService.js
    ├── components/
    │   ├── admin/
    │   └── storefront/
    ├── graphql/
    │   ├── types/
    │   └── resolvers/
    └── migration/
        └── Version-1.0.0.js
```

**Package.json requirements:**

```json
{
  "name": "@evershop/my-extension",
  "version": "1.0.0",
  "dependencies": {
    "@evershop/evershop": "^2.0.0"
  }
}
```

Extensions are managed as workspace packages in the root `package.json`:

```json
{
  "workspaces": [
    "packages/*",
    "extensions/*"
  ]
}
```

**Sources:** [package.json:6-8](), [packages/create-evershop-app/createEverShopApp.js:639-647](), High-level Diagram 1

## Built-in Extensions

Evershop includes several built-in extensions in the monorepo:

| Extension | Purpose | Dependencies |
|-----------|---------|--------------|
| `s3_file_storage` | AWS S3 file storage integration | `@aws-sdk/client-s3` |
| `azure_file_storage` | Azure Blob storage integration | `@azure/storage-blob` |
| `sendgrid` | Email service via SendGrid | `@sendgrid/mail` |
| `resend` | Email service via Resend | `resend`, `handlebars` |
| `google_login` | Google OAuth authentication | - |
| `product_review` | Product reviews and ratings | - |
| `agegate` | Age verification gate | - |

These extensions demonstrate the extension patterns and serve as reference implementations.

**Sources:** [package-lock.json:47-128]()

## Widget Component Requirements

Widget components must follow specific naming and structure conventions to be registered successfully.

### File Naming Rules

1. Component filenames must start with an uppercase letter
2. Only `.js` file extension is supported  
3. Files must exist and be resolvable at registration time

### Component Structure

**Setting Component:** Receives widget settings as props and renders the configuration UI:

```javascript
export default function MyWidgetSetting({ setting, saveSettings }) {
  return (
    <div>
      {/* Configuration form */}
    </div>
  );
}
```

**Display Component:** Receives settings and renders the widget:

```javascript
export default function MyWidget({ settings }) {
  return (
    <div>
      {/* Widget content */}
    </div>
  );
}
```

### Component Validation

The widget manager validates components during registration:

- Checks if path resolves to an existing file
- Verifies file has `.js` extension
- Ensures filename starts with uppercase letter
- Throws descriptive errors if validation fails

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:15-32](), [packages/evershop/src/lib/widget/widgetManager.ts:41-51](), [packages/evershop/src/lib/widget/widgetManager.ts:108-154]()

## GraphQL Query Parsing for Widgets

Extensions can use special helper functions in GraphQL queries within React components that are automatically processed during build time.

### Special Query Functions

**`getContextValue(path)`** - Retrieves values from the request context:

```javascript
export const query = `
  query {
    product(id: getContextValue("productId")) {
      name
    }
  }
`;
```

**`getWidgetSetting(key)`** - Retrieves widget settings:

```javascript
export const query = `
  query {
    collection(id: getWidgetSetting("collectionId")) {
      products {
        name
      }
    }
  }
`;
```

These functions are transformed during webpack compilation into base64-encoded placeholders that are resolved at runtime with actual values.

**Processing steps:**

1. Extract query string from component file
2. Replace `getContextValue(...)` with `"getContextValue_<base64>"`
3. Replace `getWidgetSetting(...)` with `"getWidgetSetting_<base64>"`
4. Parse and validate GraphQL syntax
5. Rename query fields with unique aliases to avoid conflicts
6. Extract and rename variables

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:1-225]()

---

