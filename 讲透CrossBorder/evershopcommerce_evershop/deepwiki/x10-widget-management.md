<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Widget Management · fetched 2026-11-17 -->

# Widget Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



This document covers the widget registration system, widget lifecycle, and widget instance management in EverShop. Widgets are reusable content blocks that can be placed in designated areas across pages. The widget system provides a registry-based architecture where widget types are registered during application bootstrap and widget instances are stored in the database.

For information about CMS pages and content editing, see [CMS Pages and Content](#4.4.2). For details on the Area component system that renders widgets, see [Component System and Areas](#7.2).

---

## Widget Architecture Overview

The widget system consists of three main layers: widget type registration, widget instance storage, and widget rendering.

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        BOOTSTRAP["Module Bootstrap Files"]
        REG_FUNC["registerWidget()"]
        MANAGER["WidgetManager Class"]
    end
    
    subgraph "Widget Type Registry"
        TYPE_MAP["Widget Type Map<br/>(type -> Widget)"]
        TEXT["text_block"]
        MENU["basic_menu"]
        BANNER["banner"]
        SLIDER["simple_slider"]
        COLLECTION["collection_products"]
    end
    
    subgraph "Database Storage"
        WIDGET_TABLE[("widget table")]
        INSTANCE_DATA["Widget Instances<br/>- uuid<br/>- type<br/>- area<br/>- route<br/>- settings<br/>- sort_order<br/>- status"]
    end
    
    subgraph "Runtime Loading"
        LOAD_FUNC["loadWidgetInstances()"]
        QUERY_FILTER["Filter by:<br/>- route<br/>- enabled types<br/>- status"]
        INSTANCES["Widget Instance Array"]
    end
    
    subgraph "Rendering"
        GRAPHQL_API["GraphQL Widget Resolvers"]
        SETTINGS_COMP["SettingComponent.js"]
        DISPLAY_COMP["Component.js"]
    end
    
    BOOTSTRAP --> REG_FUNC
    REG_FUNC --> MANAGER
    MANAGER --> TYPE_MAP
    TYPE_MAP --> TEXT
    TYPE_MAP --> MENU
    TYPE_MAP --> BANNER
    TYPE_MAP --> SLIDER
    TYPE_MAP --> COLLECTION
    
    WIDGET_TABLE --> LOAD_FUNC
    LOAD_FUNC --> QUERY_FILTER
    QUERY_FILTER --> INSTANCES
    
    TYPE_MAP --> LOAD_FUNC
    INSTANCES --> GRAPHQL_API
    TYPE_MAP --> SETTINGS_COMP
    TYPE_MAP --> DISPLAY_COMP
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:66-293](), [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-50]()

---

## Widget Type Structure

A widget type definition specifies the widget's metadata, component paths, and default settings. All widget types must conform to the `Widget` interface.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `type` | `string` | Yes | Unique identifier for the widget type (alphanumeric and underscores only) |
| `name` | `string` | Yes | Human-readable display name |
| `description` | `string` | No | Brief description of the widget's purpose |
| `settingComponent` | `string` | Yes | Absolute path to the settings component (.js file, uppercase filename) |
| `component` | `string` | Yes | Absolute path to the display component (.js file, uppercase filename) |
| `defaultSettings` | `object` | No | Default configuration values for new widget instances |
| `enabled` | `boolean` | Yes | Whether the widget type is available for use |

**Validation Rules:**

The WidgetManager enforces strict validation on widget registration:

- **Type validation:** Must match pattern `/^[a-zA-Z_][a-zA-Z0-9_]*$/` (no spaces or special characters)
- **Component path validation:** Must be a valid, resolvable path to an existing `.js` file
- **Component naming:** Filename must start with an uppercase letter (React component convention)
- **Uniqueness:** Widget type must not already be registered

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:54-64](), [packages/evershop/src/lib/widget/widgetManager.ts:108-154]()

---

## WidgetManager Class

The `WidgetManager` class maintains the registry of all widget types and provides methods for registration, updates, and retrieval. It implements a freeze mechanism to prevent mutations after the registry is first accessed for rendering.

```mermaid
graph LR
    subgraph "WidgetManager State Machine"
        MUTABLE["Mutable State<br/>_isFrozen = false"]
        FROZEN["Frozen State<br/>_isFrozen = true"]
    end
    
    subgraph "Allowed Operations"
        REG["registerWidget()"]
        UPDATE["updateWidget()"]
        REMOVE["removeWidget()"]
        GET["getWidget()"]
        HAS["hasWidget()"]
        GET_ALL["getAllWidgets()"]
        GET_ENABLED["getEnabledWidgets()"]
    end
    
    MUTABLE -->|"First call to<br/>getAllWidgets() or<br/>getEnabledWidgets()"| FROZEN
    
    REG -.->|"Allowed"| MUTABLE
    UPDATE -.->|"Allowed"| MUTABLE
    REMOVE -.->|"Allowed"| MUTABLE
    
    REG -.->|"Throws Error"| FROZEN
    UPDATE -.->|"Throws Error"| FROZEN
    REMOVE -.->|"Throws Error"| FROZEN
    
    GET -.->|"Allowed"| MUTABLE
    GET -.->|"Allowed"| FROZEN
    HAS -.->|"Allowed"| MUTABLE
    HAS -.->|"Allowed"| FROZEN
    GET_ALL -.->|"Triggers freeze"| MUTABLE
    GET_ENABLED -.->|"Triggers freeze"| MUTABLE
```

### Core Methods

#### `registerWidget(widget: Widget): boolean`

Registers a new widget type with the manager. Called during module bootstrap phase.

```typescript
// Example registration from cms/bootstrap.js
registerWidget({
  type: 'text_block',
  settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlockSetting.js'),
  component: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlock.js'),
  name: 'Text block',
  description: 'Add rich text content',
  defaultSettings: { className: 'page-width' },
  enabled: true
});
```

**Throws:**
- Error if called after manager is frozen
- Error if widget type is invalid or already registered
- Error if component paths are invalid or non-existent

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:108-154](), [packages/evershop/src/modules/cms/bootstrap.js:157-173]()

#### `updateWidget(widgetType: string, updates: Partial<Widget>): boolean`

Updates properties of an existing widget. Useful for extensions to override core widget components.

**Example Use Case:** An extension wants to replace the default banner component with a custom implementation:

```typescript
updateWidget('banner', {
  component: path.resolve(__dirname, 'components/CustomBanner.js')
});
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:165-229]()

#### `removeWidget(widgetType: string): boolean`

Removes a widget type from the registry. Used when an extension wants to disable a core widget.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:238-250]()

#### `getWidget(widgetType: string): Widget | undefined`

Retrieves a specific widget by type. Does not trigger freeze.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:258-265]()

#### `getAllWidgets(): Widget[]`

Returns all registered widgets with frozen copies. **First call freezes the manager**, preventing further mutations. Each widget includes computed properties `settingComponentKey` and `componentKey` generated by webpack's component key generator.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:275-313]()

#### `getEnabledWidgets(): Widget[]`

Returns only widgets with `enabled: true`. Also freezes the manager on first call. Used by GraphQL resolvers and widget instance loaders.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:321-332](), [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:12]()

---

## Widget Registration in Bootstrap Files

Widgets are registered during the module bootstrap phase, before the application starts handling requests. Each module can register its own widget types.

```mermaid
graph TB
    subgraph "Application Startup"
        START["Application Start"]
        LOAD_MODULES["Load Core Modules"]
        LOAD_EXT["Load Extensions"]
    end
    
    subgraph "CMS Module Bootstrap"
        CMS_BOOT["cms/bootstrap.js"]
        TEXT_REG["registerWidget<br/>(text_block)"]
        MENU_REG["registerWidget<br/>(basic_menu)"]
        BANNER_REG["registerWidget<br/>(banner)"]
        SLIDER_REG["registerWidget<br/>(simple_slider)"]
    end
    
    subgraph "Catalog Module Bootstrap"
        CAT_BOOT["catalog/bootstrap.js"]
        COLL_REG["registerWidget<br/>(collection_products)"]
    end
    
    subgraph "Extension Bootstrap"
        EXT_BOOT["extension/bootstrap.js"]
        CUSTOM_REG["registerWidget<br/>(custom_widget)"]
    end
    
    subgraph "Widget Manager"
        MANAGER["WidgetManager"]
        REGISTRY["Widget Registry<br/>(Mutable)"]
    end
    
    START --> LOAD_MODULES
    LOAD_MODULES --> CMS_BOOT
    LOAD_MODULES --> CAT_BOOT
    LOAD_MODULES --> LOAD_EXT
    LOAD_EXT --> EXT_BOOT
    
    CMS_BOOT --> TEXT_REG
    CMS_BOOT --> MENU_REG
    CMS_BOOT --> BANNER_REG
    CMS_BOOT --> SLIDER_REG
    
    CAT_BOOT --> COLL_REG
    EXT_BOOT --> CUSTOM_REG
    
    TEXT_REG --> MANAGER
    MENU_REG --> MANAGER
    BANNER_REG --> MANAGER
    SLIDER_REG --> MANAGER
    COLL_REG --> MANAGER
    CUSTOM_REG --> MANAGER
    
    MANAGER --> REGISTRY
```

### Core Widget Types

EverShop registers five core widget types by default:

| Widget Type | Module | Purpose | Settings Component | Display Component |
|-------------|--------|---------|-------------------|-------------------|
| `text_block` | cms | Rich text content | `cms/components/TextBlockSetting.js` | `cms/components/TextBlock.js` |
| `basic_menu` | cms | Navigation links | `cms/components/BasicMenuSetting.js` | `cms/components/BasicMenu.js` |
| `banner` | cms | Image with CTA | `cms/components/BannerSetting.js` | `cms/components/Banner.js` |
| `simple_slider` | cms | Image carousel | `cms/components/SlideshowSetting.js` | `cms/components/Slideshow.js` |
| `collection_products` | catalog | Product listing | `catalog/components/CollectionProductsSetting.js` | `catalog/components/CollectionProducts.js` |

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-215](), [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

---

## Widget Instances and Database Storage

Widget instances are stored in the `widget` database table. Each instance represents a specific placement of a widget type with custom settings.

### Widget Instance Schema

```mermaid
erDiagram
    widget {
        uuid uuid PK
        varchar type
        varchar area
        jsonb route
        jsonb settings
        int sort_order
        boolean status
    }
```

| Column | Type | Description |
|--------|------|-------------|
| `uuid` | `uuid` | Unique identifier for the widget instance |
| `type` | `varchar` | Widget type identifier (must match a registered type) |
| `area` | `varchar` | Area ID where widget should render (e.g., `content`, `sidebar`) |
| `route` | `jsonb` | Array of route IDs where widget appears (e.g., `["all"]`, `["homepage"]`) |
| `settings` | `jsonb` | Custom settings object for this instance |
| `sort_order` | `int` | Display order within the area |
| `status` | `boolean` | Whether the instance is active |

### Loading Widget Instances

The `loadWidgetInstances` function queries the database and filters widget instances based on the current route and enabled widget types.

```mermaid
graph TB
    subgraph "Request Context"
        REQUEST["Request Object"]
        ROUTE["currentRoute<br/>- id<br/>- isAdmin"]
    end
    
    subgraph "Load Process"
        LOAD["loadWidgetInstances()"]
        CHECK_ROUTE{"Admin<br/>Route?"}
        CHECK_EDIT{"Route ID =<br/>widgetEdit?"}
        CHECK_NEW{"Route ID =<br/>widgetNew?"}
    end
    
    subgraph "Query Construction"
        BASE_QUERY["SELECT * FROM widget"]
        FILTER_TYPE["WHERE type IN<br/>(enabled types)"]
        FILTER_STATUS["AND status = true"]
        FILTER_ROUTE["AND (route @> '[\"all\"]'<br/>OR route @> '[\"route_id\"]')"]
        FILTER_UUID["WHERE uuid = :id"]
        CREATE_NEW["Return default<br/>instance for type"]
    end
    
    subgraph "Result"
        INSTANCES["Array of Widget Instances"]
    end
    
    REQUEST --> LOAD
    ROUTE --> LOAD
    LOAD --> CHECK_ROUTE
    
    CHECK_ROUTE -->|"Yes"| CHECK_EDIT
    CHECK_ROUTE -->|"No"| BASE_QUERY
    
    CHECK_EDIT -->|"Yes"| FILTER_UUID
    CHECK_EDIT -->|"No"| CHECK_NEW
    CHECK_NEW -->|"Yes"| CREATE_NEW
    CHECK_NEW -->|"No"| BASE_QUERY
    
    BASE_QUERY --> FILTER_TYPE
    FILTER_TYPE --> FILTER_STATUS
    FILTER_STATUS --> FILTER_ROUTE
    
    FILTER_ROUTE --> INSTANCES
    FILTER_UUID --> INSTANCES
    CREATE_NEW --> INSTANCES
```

### Special Cases

**Admin Routes:** Widget instances are not loaded on admin routes except for `widgetEdit` and `widgetNew`.

**Widget Edit:** When editing a widget (`route.id === 'widgetEdit'`), only the specific widget instance matching the UUID parameter is loaded.

**Widget Creation:** When creating a new widget (`route.id === 'widgetNew'`), a temporary instance is created with the widget type's default settings, placed in the `widget_setting_form` area.

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:7-50]()

---

## Widget Components

Each widget type has two React components: a settings component for admin configuration and a display component for rendering on the storefront.

### Settings Component

The settings component renders the configuration UI in the admin panel. It receives the current settings and provides callbacks to update them.

**Example:** Text Block Settings Component Structure
```
cms/components/TextBlockSetting.js
├── Receives props: { settings, updateSettings }
├── Renders form fields for widget configuration
└── Calls updateSettings() on field changes
```

### Display Component

The display component renders the widget on the storefront using the configured settings.

**Example:** Text Block Display Component Structure
```
cms/components/TextBlock.js
├── Receives props from GraphQL query
├── Uses widget settings to render content
└── Applies className and styling
```

### Component Path Resolution

Both component paths must be:
- Absolute file system paths (typically resolved using `path.resolve()` and `CONSTANTS.MODULESPATH`)
- Point to existing `.js` files
- Have uppercase first letter in filename (React component convention)

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:126-150](), [packages/evershop/src/modules/cms/bootstrap.js:159-165]()

---

## GraphQL Integration

Widgets are exposed through GraphQL queries and resolvers, enabling dynamic data loading for widget rendering.

### Widget Type Queries

```mermaid
graph LR
    subgraph "GraphQL Queries"
        TYPES["widgetTypes"]
        TYPE["widgetType(code)"]
        WIDGET["widget(id)"]
        WIDGETS["widgets(filters)"]
    end
    
    subgraph "Resolvers"
        TYPES_RESOLVER["getEnabledWidgets()"]
        TYPE_RESOLVER["Find by type"]
        WIDGET_RESOLVER["Load from DB<br/>by uuid"]
        WIDGETS_RESOLVER["WidgetCollection"]
    end
    
    subgraph "Response"
        TYPE_LIST["Array of Widget Types"]
        SINGLE_TYPE["Widget Type"]
        WIDGET_INSTANCE["Widget Instance"]
        WIDGET_COLLECTION["Paginated Widgets"]
    end
    
    TYPES --> TYPES_RESOLVER
    TYPE --> TYPE_RESOLVER
    WIDGET --> WIDGET_RESOLVER
    WIDGETS --> WIDGETS_RESOLVER
    
    TYPES_RESOLVER --> TYPE_LIST
    TYPE_RESOLVER --> SINGLE_TYPE
    WIDGET_RESOLVER --> WIDGET_INSTANCE
    WIDGETS_RESOLVER --> WIDGET_COLLECTION
```

### Widget Type Response Structure

The GraphQL resolver transforms widget types for API responses:

```typescript
{
  code: widget.type,
  name: widget.name,
  description: widget.description,
  settingComponent: widget.settingComponent,
  component: widget.component,
  defaultSettings: widget.defaultSettings,
  createWidgetUrl: buildUrl('widgetNew', { type: widget.type })
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-34]()

### Widget-Specific Queries

The GraphQL API provides specialized queries for different widget types:

| Query | Purpose | Parameters |
|-------|---------|------------|
| `textWidget` | Decode text block content | `text`, `className` |
| `bannerWidget` | Resolve banner settings | `src`, `alignment`, `width`, `height`, `alt` |
| `slideshowWidget` | Resolve slideshow settings | `slides`, `autoplay`, `autoplaySpeed`, `arrows`, `dots`, etc. |
| `basicMenuWidget` | Resolve menu with URLs | `settings` (fetches category/page URLs from DB) |

**Basic Menu Widget Resolution:** The `basicMenuWidget` resolver performs complex URL resolution by:
1. Extracting category and page UUIDs from menu settings
2. Querying `url_rewrite` table for category URLs
3. Querying `cms_page` table for page URLs
4. Building full URLs using `buildUrl()` helper
5. Returning menu structure with resolved URLs

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:51-158]()

---

## getWidgetSetting() Function in GraphQL Queries

Widget components can use the `getWidgetSetting()` function in their GraphQL queries to access widget settings dynamically. This function is processed during webpack compilation.

### Compilation Process

```mermaid
graph TB
    subgraph "Component Source"
        COMPONENT["Widget Component.js"]
        QUERY["export const query =<br/>collection: getWidgetSetting('collection')"]
    end
    
    subgraph "Webpack Processing"
        PARSER["parseGraphqlByFile()"]
        REGEX["Match getWidgetSetting() calls"]
        BASE64["Encode to base64"]
        REPLACE["Replace with placeholder"]
    end
    
    subgraph "Compiled Output"
        ENCODED["collection: \"getWidgetSetting_base64...\""]
        VARIABLE["Variable definition stored"]
    end
    
    subgraph "Runtime Resolution"
        DECODE["Decode base64"]
        RESOLVE["Extract from widget.settings"]
        VALUE["Actual setting value"]
    end
    
    COMPONENT --> PARSER
    QUERY --> PARSER
    PARSER --> REGEX
    REGEX --> BASE64
    BASE64 --> REPLACE
    REPLACE --> ENCODED
    ENCODED --> VARIABLE
    
    VARIABLE --> DECODE
    DECODE --> RESOLVE
    RESOLVE --> VALUE
```

**Example Usage:**

```javascript
// Collection products widget GraphQL query
export const query = `
  query Query {
    collection(code: getWidgetSetting("collection")) {
      products(filters: [{key: "limit", operation: eq, value: getWidgetSetting("count")}]) {
        items {
          name
          price
        }
      }
    }
  }
`;
```

During webpack compilation, `getWidgetSetting("collection")` is replaced with a base64-encoded placeholder. At runtime, the placeholder is decoded and the actual value is retrieved from the widget instance's settings object.

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:36-42](), [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:196-201]()

---

## Admin Widget Management Interface

The admin interface provides UI for creating, editing, and managing widget instances.

### Widget Grid

The widget grid displays all widget instances with filtering and pagination capabilities. The `NewWidgetButton` component queries available widget types and displays them in a modal for selection.

```mermaid
graph TB
    subgraph "Widget Grid Page"
        GRID["widgetGrid route"]
        BUTTON["NewWidgetButton Component"]
        TABLE["Widget List Table"]
    end
    
    subgraph "Widget Type Selection"
        QUERY["GraphQL: widgetTypes"]
        TYPES["Array of Widget Types"]
        MODAL["Alert Modal"]
        TYPE_GRID["Grid of Widget Types"]
    end
    
    subgraph "Widget Creation Flow"
        CLICK["Click Widget Type"]
        NAVIGATE["Navigate to widgetNew"]
        TYPE_PARAM["URL param: type=..."]
        VALIDATE["typeValidate middleware"]
        FORM["Widget Settings Form"]
    end
    
    GRID --> BUTTON
    GRID --> TABLE
    
    BUTTON --> QUERY
    QUERY --> TYPES
    TYPES --> MODAL
    MODAL --> TYPE_GRID
    
    TYPE_GRID --> CLICK
    CLICK --> NAVIGATE
    NAVIGATE --> TYPE_PARAM
    TYPE_PARAM --> VALIDATE
    VALIDATE --> FORM
```

**Widget Type Validation:** The `typeValidate` middleware verifies that the requested widget type exists in the registry. If not found, it redirects to the widget grid.

**Sources:** [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:1-76](), [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:5-16]()

---

## Widget Lifecycle Summary

```mermaid
stateDiagram-v2
    [*] --> Bootstrap
    Bootstrap --> Registered: registerWidget()
    Registered --> Modified: updateWidget()
    Modified --> Registered
    Registered --> Removed: removeWidget()
    Removed --> [*]
    
    Registered --> Frozen: getAllWidgets()<br/>or getEnabledWidgets()
    Modified --> Frozen: getAllWidgets()<br/>or getEnabledWidgets()
    Frozen --> [*]
    
    note right of Bootstrap
        Module bootstrap phase
        Widgets registered during
        application startup
    end note
    
    note right of Frozen
        Read-only state
        No mutations allowed
        Used for rendering
    end note
```

### Lifecycle Phases

1. **Bootstrap Phase:** Modules register widget types via `registerWidget()` in their bootstrap files
2. **Mutable Phase:** Widget types can be updated or removed by extensions
3. **Freeze Trigger:** First call to `getAllWidgets()` or `getEnabledWidgets()` freezes the manager
4. **Runtime Phase:** Widget instances loaded from database, filtered by route and enabled types
5. **Rendering Phase:** Widget components rendered with settings from database

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:80-94](), [packages/evershop/src/lib/widget/widgetManager.ts:275-282]()

---

