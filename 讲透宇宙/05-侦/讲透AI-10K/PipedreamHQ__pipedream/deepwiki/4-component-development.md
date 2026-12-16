<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 4 Component Development · fetched 2026-11-19 -->

# Component Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/csvbox/common/constants.mjs](components/csvbox/common/constants.mjs)
- [components/csvbox/csvbox.app.mjs](components/csvbox/csvbox.app.mjs)
- [components/csvbox/package.json](components/csvbox/package.json)
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs](components/csvbox/sources/new-row-instant/new-row-instant.mjs)
- [components/csvbox/sources/new-row-instant/test-event.mjs](components/csvbox/sources/new-row-instant/test-event.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/jest.config.js](packages/sdk/jest.config.js)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/sdk/scripts/updateVersion.js](packages/sdk/scripts/updateVersion.js)
- [packages/sdk/src/browser/index.ts](packages/sdk/src/browser/index.ts)
- [packages/sdk/src/server/__tests__/server.test.ts](packages/sdk/src/server/__tests__/server.test.ts)
- [packages/sdk/src/server/cli.ts](packages/sdk/src/server/cli.ts)
- [packages/sdk/src/server/index.ts](packages/sdk/src/server/index.ts)
- [packages/sdk/src/shared/component.ts](packages/sdk/src/shared/component.ts)
- [packages/sdk/src/shared/index.ts](packages/sdk/src/shared/index.ts)
- [packages/sdk/tsconfig.browser.json](packages/sdk/tsconfig.browser.json)
- [packages/sdk/tsconfig.node.json](packages/sdk/tsconfig.node.json)
- [packages/sdk/tsup.browser.config.js](packages/sdk/tsup.browser.config.js)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides an overview of building Pipedream components, which are reusable integrations that enable users to connect apps and automate workflows. Components consist of **actions** (one-time operations like "Send Email") and **sources** (event triggers like "New Email Received"). This guide covers the fundamental architecture, file structure, and patterns used across the 1000+ integrations in the Pipedream registry.

For details on specific aspects of component development:
- Component file structure and app definitions: see [Component Architecture](#4.1)
- Creating event sources: see [Building Event Sources](#4.2)
- Creating actions: see [Building Actions](#4.3)
- Property system and dynamic props: see [Property Definitions and Dynamic Props](#4.4)
- Reusable patterns and utilities: see [Common Patterns](#4.5)

For information about the SDK used to interact with components programmatically, see [Pipedream Connect SDK](#2).

## Component Types and Lifecycle

Pipedream components fall into two primary categories:

| Component Type | Purpose | Execution Model | Example |
|----------------|---------|-----------------|---------|
| **Action** | Performs a one-time operation | Synchronous, triggered manually or by workflow | "Create Page in Notion" |
| **Source** | Emits events when something happens | Runs on schedule or webhook, emits events via `$emit()` | "New Page in Data Source" |

**Component Lifecycle Overview**

```mermaid
graph TB
    DEV["Developer writes component files"]
    PUBLISH["Component published to registry"]
    USER["User configures component"]
    DEPLOY["Component deployed/instantiated"]
    
    subgraph "Action Lifecycle"
        RUN_ACTION["User triggers action"]
        EXEC_ACTION["run() method executes"]
        RETURN["Returns result"]
    end
    
    subgraph "Source Lifecycle"
        ACTIVATE["activate() hook runs"]
        POLL["run() method executes on schedule"]
        EMIT["$emit() sends events"]
        DEACTIVATE["deactivate() hook runs"]
    end
    
    DEV --> PUBLISH
    PUBLISH --> USER
    USER --> DEPLOY
    
    DEPLOY --> RUN_ACTION
    RUN_ACTION --> EXEC_ACTION
    EXEC_ACTION --> RETURN
    
    DEPLOY --> ACTIVATE
    ACTIVATE --> POLL
    POLL --> EMIT
    EMIT --> POLL
    DEPLOY --> DEACTIVATE
```

Sources: [components/notion/sources/new-page/new-page.mjs:1-79](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-199]()

## Directory Structure and File Organization

Components follow a standardized directory structure within the `components/` directory:

**Standard Component Directory Structure**

```mermaid
graph TB
    COMP["components/{app-name}/"]
    
    APP["app.mjs<br/>(app definition)"]
    PKG["package.json"]
    ACTIONS_DIR["actions/"]
    SOURCES_DIR["sources/"]
    COMMON_DIR["common/"]
    
    ACTION1["action-name.mjs"]
    ACTION2["another-action.mjs"]
    
    SOURCE1["source-name.mjs"]
    SOURCE2["another-source.mjs"]
    
    UTILS["utils.mjs"]
    CONSTANTS["constants.mjs"]
    BASE["base.mjs"]
    
    COMP --> APP
    COMP --> PKG
    COMP --> ACTIONS_DIR
    COMP --> SOURCES_DIR
    COMP --> COMMON_DIR
    
    ACTIONS_DIR --> ACTION1
    ACTIONS_DIR --> ACTION2
    
    SOURCES_DIR --> SOURCE1
    SOURCES_DIR --> SOURCE2
    
    COMMON_DIR --> UTILS
    COMMON_DIR --> CONSTANTS
    COMMON_DIR --> BASE
```

| File/Directory | Purpose | Required |
|----------------|---------|----------|
| `app.mjs` | Defines authentication, API client methods, and shared `propDefinitions` | Yes |
| `package.json` | Declares dependencies (typically `@pipedream/platform`) | Yes |
| `actions/` | Contains action component files (`.mjs` files) | No |
| `sources/` | Contains source component files (`.mjs` files) | No |
| `common/` | Shared utilities, constants, and base classes | No |

Sources: [components/notion/notion.app.mjs:1-232](), [components/csvbox/csvbox.app.mjs:1-86](), [components/notion/package.json:1-24]()

## Component File Anatomy

Every component file exports a default object with specific properties that define its behavior:

**Core Component Properties**

```mermaid
graph LR
    COMPONENT["Component Object"]
    
    METADATA["Metadata<br/>key, name, version, type"]
    PROPS["Props<br/>User-configurable inputs"]
    METHODS["Methods<br/>Helper functions"]
    LIFECYCLE["Lifecycle<br/>run(), hooks"]
    
    COMPONENT --> METADATA
    COMPONENT --> PROPS
    COMPONENT --> METHODS
    COMPONENT --> LIFECYCLE
    
    PROPS --> APP_PROP["app: notion"]
    PROPS --> CUSTOM_PROP["pageId, dataSourceId, etc."]
    
    LIFECYCLE --> RUN["run($)"]
    LIFECYCLE --> HOOKS_OBJ["hooks: { activate(), deactivate() }"]
```

**Essential Properties**

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `key` | `string` | Unique identifier for the component | `"notion-create-page"` |
| `name` | `string` | Human-readable name | `"Create Page from Data Source"` |
| `description` | `string` | Explains what the component does | `"Create a page from a data source"` |
| `version` | `string` | Semantic version number | `"2.0.0"` |
| `type` | `string` | `"action"` or `"source"` | `"action"` |
| `props` | `object` | Defines user-configurable properties | See Property Definitions |
| `methods` | `object` | Helper functions available to component | API calls, formatting, etc. |
| `run` | `function` | Main execution function (actions) | `async run({ $ }) { ... }` |
| `hooks` | `object` | Lifecycle hooks (sources) | `{ activate(), deactivate() }` |

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:9-22](), [components/notion/sources/new-page/new-page.mjs:7-14]()

## The App Definition File

The `app.mjs` file serves as the central integration point between your component and the external API. It defines:

1. **Authentication configuration** (via `type: "app"`)
2. **Reusable `propDefinitions`** for dynamic options
3. **API client methods** for making authenticated requests
4. **Shared utility functions**

**App Definition Structure**

```mermaid
graph TB
    APP_MJS["app.mjs<br/>Default Export"]
    
    TYPE["type: 'app'"]
    APP_NAME["app: 'notion'"]
    PROP_DEFS["propDefinitions"]
    METHODS["methods"]
    
    APP_MJS --> TYPE
    APP_MJS --> APP_NAME
    APP_MJS --> PROP_DEFS
    APP_MJS --> METHODS
    
    PROP_DEFS --> DS_ID["dataSourceId"]
    PROP_DEFS --> PAGE_ID["pageId"]
    PROP_DEFS --> PROP_TYPES["propertyTypes"]
    
    METHODS --> API["_makeRequest()"]
    METHODS --> LIST["listDataSources()"]
    METHODS --> QUERY["queryDataSource()"]
    METHODS --> RETRIEVE["retrievePage()"]
```

**Example: Minimal App Definition**

[components/csvbox/csvbox.app.mjs:4-86]() demonstrates a simple app with:
- `type: "app"` and `app: "csvbox"`
- `propDefinitions` for `sheetId` with dynamic `options()` function
- Methods like `_makeRequest()`, `createHook()`, and `listSheets()`

**Example: Complex App Definition**

[components/notion/notion.app.mjs:6-232]() shows a more sophisticated app with:
- Multiple `propDefinitions` (`dataSourceId`, `pageId`, `propertyTypes`, etc.)
- Complex options functions with search and pagination support
- Extensive API methods for pages, data sources, blocks, and users
- Reusable utility functions like `_extractPageTitleOptions()`

Sources: [components/csvbox/csvbox.app.mjs:4-86](), [components/notion/notion.app.mjs:6-232]()

## Authentication and API Integration

Components access authenticated credentials through `this.$auth` and typically use the `axios` helper from `@pipedream/platform` for HTTP requests:

**Authentication Flow**

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant App
    participant API as External API
    
    User->>Component: Configures component with app prop
    Component->>App: References app definition
    App->>App: Uses this.$auth to access credentials
    Component->>App: Calls app method (e.g., retrievePage())
    App->>API: Makes authenticated HTTP request
    API-->>App: Returns response
    App-->>Component: Returns data
    Component-->>User: Completes execution
```

**Example: Making Authenticated Requests**

[components/csvbox/csvbox.app.mjs:23-52]() shows a typical pattern:
- `_getAuthKeys()` and `_getSecretAuthKeys()` methods access `this.$auth`
- `_getHeaders()` builds headers with API keys
- `_makeRequest()` uses the `axios` helper with authentication

The `axios` helper automatically handles retries, error formatting, and response parsing.

Sources: [components/csvbox/csvbox.app.mjs:23-52](), [components/notion/notion.app.mjs:152-232]()

## Props System and User Configuration

Props define the user-configurable inputs for a component. They can be simple static types or dynamic options that load from an API.

**Prop Types and Patterns**

```mermaid
graph TB
    PROPS["Component Props"]
    
    APP["app: notion<br/>(Authentication)"]
    STATIC["Static Props<br/>string, integer, boolean, etc."]
    PROP_DEF["propDefinition Props<br/>Dynamic options from app"]
    RELOAD["reloadProps: true<br/>Dynamic prop loading"]
    
    PROPS --> APP
    PROPS --> STATIC
    PROPS --> PROP_DEF
    PROPS --> RELOAD
    
    PROP_DEF --> ASYNC_OPTIONS["async options()"]
    PROP_DEF --> USE_QUERY["useQuery: true"]
    PROP_DEF --> PAGINATION["prevContext pagination"]
    
    RELOAD --> ADDITIONAL["additionalProps()"]
```

**Static Prop Example**

[components/notion/actions/create-page/create-page.mjs:27-31]():
```javascript
title: {
  propDefinition: [notion, "title"],
}
```

**Dynamic Prop with Options**

[components/notion/notion.app.mjs:10-21]() shows `dataSourceId` with async options:
- Uses `async options({ prevContext })` to load data sources
- Supports pagination via `prevContext.nextPageParameters`
- Returns formatted options with `_buildPaginatedOptions()`

**Dynamic Prop with Search**

[components/notion/notion.app.mjs:22-40]() shows `pageId` with search:
- Uses `useQuery: true` to enable search
- Passes `query` parameter to `search()` method
- Filters results by object type

Sources: [components/notion/notion.app.mjs:10-40](), [components/notion/actions/create-page/create-page.mjs:27-31]()

## Component Execution Model

**Action Execution**

Actions execute synchronously when triggered:

```mermaid
sequenceDiagram
    participant User
    participant Platform as Pipedream Platform
    participant Action as Action Component
    participant API as External API
    
    User->>Platform: Triggers action with configured props
    Platform->>Action: Calls run({ $ })
    Action->>Action: Validates props
    Action->>API: Makes API request(s)
    API-->>Action: Returns response
    Action->>Platform: Returns result
    Action->>Platform: $.export("$summary", "...")
    Platform-->>User: Displays result and summary
```

The `run({ $ })` function receives a context object `$` that provides:
- `$.export(key, value)`: Export data to workflow steps
- Summary string for UI feedback

[components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-198]() demonstrates action execution:
- Builds page object from props
- Calls `this.notion.createPage()` with constructed data
- Appends additional blocks if needed
- Exports summary with `$.export("$summary", "Created page successfully")`

**Source Execution**

Sources have a more complex lifecycle with hooks:

```mermaid
sequenceDiagram
    participant Platform as Pipedream Platform
    participant Source as Source Component
    participant DB as $.service.db
    participant API as External API
    
    Note over Platform,API: Activation Phase
    Platform->>Source: Calls activate() hook
    Source->>API: Fetches initial state
    Source->>DB: Stores state (e.g., timestamps)
    
    Note over Platform,API: Polling Phase (repeated)
    Platform->>Source: Calls run() on schedule
    Source->>DB: Reads last state
    Source->>API: Fetches new data since last state
    API-->>Source: Returns results
    Source->>Source: Processes and emits events
    Source->>Platform: $emit(event, meta)
    Source->>DB: Updates state
    
    Note over Platform,API: Deactivation Phase
    Platform->>Source: Calls deactivate() hook
    Source->>DB: Cleans up state
```

[components/notion/sources/new-page/new-page.mjs:1-79]() demonstrates source patterns:
- `hooks.deploy()`: Emits sample events on first deployment
- `activate()`: Initializes state tracking
- `run()`: Polls for new pages and emits events
- `$emit(page, meta)`: Emits events with metadata (id, summary, timestamp)
- Uses `this.db.get()` and `this.db.set()` for state persistence

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-198](), [components/notion/sources/new-page/new-page.mjs:1-79]()

## Integration with @pipedream/platform

All components depend on `@pipedream/platform`, which provides:

1. **HTTP client**: `axios` helper with automatic retries and error handling
2. **Configuration errors**: `ConfigurationError` for prop validation
3. **Type definitions**: TypeScript types for props and components

**Common Imports**

```javascript
import { axios } from "@pipedream/platform";
import { ConfigurationError } from "@pipedream/platform";
```

[components/notion/actions/common/base-page-builder.mjs:11]() shows importing `ConfigurationError` for validation.

[components/csvbox/csvbox.app.mjs:1]() imports `axios` for HTTP requests.

**Platform-Provided Context Objects**

- `this.$auth`: Authenticated app credentials
- `this.db`: Persistent key-value store (sources only)
- `$`: Step execution context passed to `run()`

Sources: [components/notion/actions/common/base-page-builder.mjs:1-11](), [components/csvbox/csvbox.app.mjs:1-2]()

## Building Blocks: Methods and Utilities

Components typically define helper methods in the `methods` object for code reusability:

**Method Organization Patterns**

```mermaid
graph TB
    METHODS["methods: { }"]
    
    API_HELPERS["API Helper Methods<br/>_makeRequest(), _getHeaders()"]
    DATA_TRANSFORM["Data Transformation<br/>_buildPropertyProps(), _filterProps()"]
    VALIDATION["Validation<br/>_checkOptionsContext()"]
    FORMATTING["Formatting<br/>_extractPageTitleOptions()"]
    
    METHODS --> API_HELPERS
    METHODS --> DATA_TRANSFORM
    METHODS --> VALIDATION
    METHODS --> FORMATTING
```

[components/notion/actions/common/base-page-builder.mjs:14-203]() demonstrates a shared base with methods:
- `buildAdditionalProps()`: Dynamically generates props based on data source properties
- `_buildPropertyProps()`: Creates prop definitions from Notion properties
- `_filterProps()`: Extracts user-configured values
- `buildPageProperties()`: Converts props to Notion API format

[components/notion/sources/common/base.mjs]() (referenced but not shown) likely contains shared source methods like:
- `generateMeta()`: Creates event metadata
- `isResultNew()`: Checks if data is new since last run
- State management helpers

Sources: [components/notion/actions/common/base-page-builder.mjs:14-203]()

## Publishing and Registry Integration

Components are published to the Pipedream Registry through CI/CD workflows. The publishing process:

1. Validates version numbers in component files
2. For TypeScript components, maps source files to compiled `dist/*.mjs` output
3. Publishes to registry via `pd publish` CLI command
4. Updates registry with component metadata and `configurable_props`

For details on the publishing pipeline, see [Component Publishing](#6.2).

Components become available in the Pipedream UI and through the Connect SDK once published.

Sources: [.github/workflows/publish-components.yaml]() (not provided but referenced in diagrams)

---

This overview establishes the foundation for component development. Subsequent sections provide detailed guidance on specific aspects:
- [Component Architecture](#4.1): Deep dive into app definitions and prop systems
- [Building Event Sources](#4.2): Polling and webhook patterns
- [Building Actions](#4.3): Action-specific patterns and best practices
- [Property Definitions and Dynamic Props](#4.4): Advanced prop features
- [Common Patterns](#4.5): Reusable solutions for common scenarios

---

