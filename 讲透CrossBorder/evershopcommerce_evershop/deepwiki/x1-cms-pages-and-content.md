<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page CMS Pages and Content · fetched 2026-11-17 -->

# CMS Pages and Content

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



## Purpose and Scope

This page describes CMS page creation, content management, URL routing, and theme configuration within the Evershop platform. CMS pages provide static content areas for informational pages like About Us, Privacy Policy, and custom landing pages. For information about widget types, registration, and the widget lifecycle, see [Widget Management](#4.4.1).

---

## CMS Page Architecture

### Page Data Model and Storage

CMS pages are stored in the `cms_page` database table and managed through GraphQL queries. Each page includes:

- **UUID**: Unique identifier
- **URL Key**: Used for routing (e.g., `about-us`)
- **Status**: Enabled/disabled flag
- **Layout**: Page layout configuration
- **Content**: Page content (typically managed through widgets)
- **Metadata**: SEO fields (title, description, keywords)

Pages are retrieved using `getCmsPagesBaseQuery()`, which constructs the base query for filtering and loading CMS pages [packages/evershop/src/modules/cms/services/getCmsPagesBaseQuery.js]().

### URL Routing for CMS Pages

CMS pages use a URL key-based routing system. The route is built using:

```
buildUrl('cmsPageView', { url_key: 'page-slug' })
```

This generates URLs like `/page/about-us`. The routing system integrates with the URL rewrite mechanism to support custom paths.

**CMS Page Routing Flow**

```mermaid
graph TB
    Request["HTTP Request<br/>/page/about-us"]
    Router["Router<br/>cmsPageView route"]
    Query["getCmsPagesBaseQuery()"]
    DB[("cms_page table")]
    Widgets["loadWidgetInstances()"]
    Render["Render Page<br/>with Widgets"]
    
    Request --> Router
    Router --> Query
    Query --> DB
    DB --> Widgets
    Widgets --> Render
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:129-137]()

---

## Content Management System

### Collection Filters

CMS pages support filtering through a processor-based collection system. Default filters are registered during bootstrap:

```javascript
addProcessor('cmsPageCollectionFilters', registerDefaultPageCollectionFilters, 1);
addProcessor('cmsPageCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);
```

This enables filtering by status, search queries, and pagination [packages/evershop/src/modules/cms/bootstrap.js:218-227]().

### Widget Placement on Pages

Widgets are dynamically loaded and placed on CMS pages based on area assignments. The `loadWidgetInstances()` function determines which widgets appear on a given route:

```mermaid
graph LR
    Route["Current Route<br/>route.id"]
    Query["SELECT from widget table"]
    FilterType["Filter by<br/>enabled widget types"]
    FilterRoute["Filter by route<br/>route @> '[all]' OR<br/>route @> '[route.id]']"]
    Instances["Widget Instances<br/>{ type, uuid, areaId,<br/>settings, sortOrder }"]
    
    Route --> Query
    Query --> FilterType
    FilterType --> FilterRoute
    FilterRoute --> Instances
```

The loading logic:
- Filters widgets by enabled status for frontend routes
- Matches widgets assigned to 'all' routes or specific route IDs
- Orders by `sort_order` ascending
- Returns instances with type, UUID, area, settings, and sort order

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:7-50]()

---

## Built-in Widget Types

The CMS module registers four core widget types during bootstrap:

| Widget Type | Name | Description | Settings Component | Render Component |
|-------------|------|-------------|-------------------|------------------|
| `text_block` | Text block | Rich text content | `TextBlockSetting.js` | `TextBlock.js` |
| `basic_menu` | Menu | Navigation links | `BasicMenuSetting.js` | `BasicMenu.js` |
| `banner` | Banner | Image with call-to-action | `BannerSetting.js` | `Banner.js` |
| `simple_slider` | Simple Slideshow | Rotating image carousel | `SlideshowSetting.js` | `Slideshow.js` |

Each widget is registered with:
- **type**: Unique identifier
- **name**: Display name
- **description**: Purpose description
- **settingComponent**: Admin configuration component path
- **component**: Frontend render component path
- **defaultSettings**: Default configuration values
- **enabled**: Activation flag

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-215]()

---

## Theme Configuration

### Configuration Schema

The CMS module extends the global configuration schema to support theme settings. The configuration object structure:

```
themeConfig: {
  logo: {
    alt: string
    src: string (uri-reference)
    width: integer
    height: integer
  }
  headTags: {
    links: Array<{ rel: string, href: string }>
    metas: Array<{ name: string, content: string }>
    scripts: Array<{ src: string, type?: string, async?: boolean, ... }>
    bases: Array<{ href: string }>
  }
  copyRight: string
}
```

**Default Theme Configuration**

```javascript
{
  logo: { alt: undefined, src: undefined, width: undefined, height: undefined },
  headTags: { links: [], metas: [], scripts: [], bases: [] },
  copyRight: "© 2022 Evershop. All Rights Reserved."
}
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-150]()

### File Storage Configuration

The CMS module sets the default file storage system:

```javascript
system: {
  file_storage: 'local' // enum: ['local']
}
```

Extensions can override this to support alternative storage backends like S3 or Azure [packages/evershop/src/modules/cms/bootstrap.js:153-155]().

---

## GraphQL API for CMS

### Page Queries

**Query: `widget(id: ID!)`**

Retrieves a single widget by UUID:

```javascript
query {
  widget(id: "uuid-here") {
    uuid
    type
    status
    area
    settings
    sortOrder
  }
}
```

**Query: `widgets(filters: [FilterInput])`**

Retrieves a collection of widgets with filtering support:

```javascript
query {
  widgets(filters: [{ key: "status", operation: "eq", value: "1" }]) {
    items {
      uuid
      type
      editUrl
      updateApi
      deleteApi
    }
    total
    currentFilters
  }
}
```

The query uses `WidgetCollection` to process filters and pagination [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:18-23]().

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:10-23]()

### Widget Type Queries

**Query: `widgetTypes`**

Returns all available widget types with metadata:

```javascript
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

This calls `getEnabledWidgets()` from the widget manager and transforms the results [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-34]().

**Query: `widgetType(code: String!)`**

Retrieves a specific widget type by code:

```javascript
query {
  widgetType(code: "text_block") {
    code
    name
    description
    createWidgetUrl
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:36-50]()

---

## Widget-Specific Resolvers

### Text Block Widget

**Query: `textWidget(text: String, className: String)`**

Processes rich text content with HTML entity decoding:

```javascript
query {
  textWidget(text: "[{\"type\":\"paragraph\",\"children\":[{\"text\":\"Hello\"}]}]", className: "page-width") {
    text
    className
  }
}
```

The resolver decodes `&lt;` and `&gt;` entities before parsing as JSON [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:51-60]().

### Banner Widget

**Query: `bannerWidget(src, alignment, width, height, alt)`**

Returns banner configuration:

```javascript
query {
  bannerWidget(src: "/media/banner.jpg", alignment: "center", width: 1920, height: 600, alt: "Hero Banner") {
    src
    alignment
    width
    height
    alt
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:61-63]()

### Slideshow Widget

**Query: `slideshowWidget(slides, autoplay, autoplaySpeed, arrows, dots, fullWidth, widthValue, heightValue, heightType)`**

Configures slideshow behavior with defaults:

```javascript
query {
  slideshowWidget(slides: [], autoplay: true, autoplaySpeed: 3000) {
    slides
    autoplay
    autoplaySpeed
    arrows
    dots
    fullWidth
    widthValue
    heightValue
    heightType
  }
}
```

Default values:
- `autoplay`: true
- `autoplaySpeed`: 3000ms
- `arrows`: true
- `dots`: true
- `fullWidth`: true
- `widthValue`: 1920
- `heightValue`: 800
- `heightType`: 'auto'

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:64-89]()

### Basic Menu Widget

**Query: `basicMenuWidget(settings: JSON)`**

Generates navigation menus with URL resolution for categories and CMS pages:

```mermaid
graph TB
    Settings["Menu Settings<br/>{ menus: [...], isMain: bool }"]
    Extract["Extract UUIDs<br/>categories[], pages[]"]
    QueryCat["Query url_rewrite<br/>for category UUIDs"]
    QueryPages["getCmsPagesBaseQuery()<br/>for page UUIDs"]
    BuildURLs["Build URL Map<br/>{ uuid: uuid, url: path }"]
    Transform["Transform Menu Items<br/>with resolved URLs"]
    
    Settings --> Extract
    Extract --> QueryCat
    Extract --> QueryPages
    QueryCat --> BuildURLs
    QueryPages --> BuildURLs
    BuildURLs --> Transform
```

The resolver:
1. Extracts category and page UUIDs from menu settings
2. Queries `url_rewrite` table for category URLs
3. Queries CMS pages for page URLs using `getCmsPagesBaseQuery()`
4. Builds URL map associating UUIDs with paths
5. Transforms menu items with resolved URLs
6. Supports nested children menus
7. Handles custom menu items with direct URL values

Menu item types:
- **category**: References a catalog category (resolved via `url_rewrite`)
- **page**: References a CMS page (resolved via `buildUrl('cmsPageView', { url_key })`)
- **custom**: Direct URL input

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:90-158]()

---

## Widget Administration

### Widget Mutation APIs

Each widget instance exposes mutation endpoints through computed fields:

```javascript
Widget: {
  editUrl: ({ uuid }) => buildUrl('widgetEdit', { id: uuid }),
  updateApi: (widget) => buildUrl('updateWidget', { id: widget.uuid }),
  deleteApi: (widget) => buildUrl('deleteWidget', { id: widget.uuid })
}
```

These URLs enable:
- **editUrl**: Navigate to widget edit page
- **updateApi**: POST endpoint for updating widget settings
- **deleteApi**: DELETE endpoint for removing widget

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:160-164]()

### Creating New Widgets

The admin interface displays available widget types in a modal:

**New Widget Button Component Flow**

```mermaid
graph LR
    Button["New Widget Button"]
    Modal["Alert Modal"]
    Grid["WidgetTypes Grid<br/>2-column layout"]
    Type1["text_block<br/>Text block"]
    Type2["basic_menu<br/>Menu"]
    Type3["banner<br/>Banner"]
    Type4["simple_slider<br/>Simple Slideshow"]
    NavEdit["Navigate to<br/>widgetNew route"]
    
    Button --> Modal
    Modal --> Grid
    Grid --> Type1
    Grid --> Type2
    Grid --> Type3
    Grid --> Type4
    Type1 --> NavEdit
    Type2 --> NavEdit
    Type3 --> NavEdit
    Type4 --> NavEdit
```

The component queries `widgetTypes` to fetch available types and their metadata, displaying them in a 2-column grid with hover effects [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:1-76]().

### Widget Type Validation

When creating a new widget, the route validates the widget type exists:

```javascript
const { type } = request.params;
const enabledWidgets = getEnabledWidgets();

if (!enabledWidgets.find((widget) => widget.type === type)) {
  response.redirect(buildUrl('widgetGrid'));
} else {
  setContextValue(request, 'type', type);
  next();
}
```

Invalid types redirect to the widget grid [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:5-16]().

**Sources:** [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:66-75](), [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:1-17]()

---

## GraphQL Query Processing

### parseGraphqlByFile Utility

CMS components use GraphQL queries defined in component files. The build system parses these using `parseGraphqlByFile()`:

**Processing Steps:**

1. **Query Extraction**: Regex matches `export const query = \`...\``
2. **Context Value Substitution**: Converts `getContextValue(...)` calls to base64 placeholders
3. **Widget Setting Substitution**: Converts `getWidgetSetting(...)` calls to base64 placeholders
4. **AST Parsing**: Uses GraphQL parser to generate AST
5. **Alias Generation**: Creates unique aliases for query fields using `uniqid()`
6. **Variable Extraction**: Identifies GraphQL variables with regex `$([a-zA-Z0-9]+)\s*:\s*([a-zA-Z0-9\[\]!]+)`
7. **Variable Aliasing**: Generates unique variable aliases
8. **Fragment Processing**: Extracts and aliases fragment definitions
9. **Variable JSON Parsing**: Parses `export const variables` as JSON5

The result includes:
- `query.source`: Query body with aliased fields
- `query.props`: Original to alias mapping
- `fragments.source`: Fragment definitions
- `fragments.pairs`: Fragment name to alias mapping
- `variables.source`: Variable values
- `variables.definitions`: Variable type definitions

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:1-224]()

---

## Summary

The CMS Pages and Content system provides:

1. **Page Management**: Database-backed CMS pages with URL routing
2. **Widget Integration**: Dynamic widget placement on pages by area and route
3. **Built-in Widgets**: Four core widget types (text, menu, banner, slideshow)
4. **Theme Configuration**: Logo, head tags, and global settings
5. **GraphQL API**: Comprehensive queries for pages, widgets, and widget types
6. **Admin Interface**: Type selection, validation, and mutation endpoints
7. **Content Flexibility**: Menu widgets with automatic URL resolution for categories and pages

The system follows Evershop's processor-based extensibility pattern, allowing extensions to register custom widget types and modify CMS behavior through bootstrap files.

---

