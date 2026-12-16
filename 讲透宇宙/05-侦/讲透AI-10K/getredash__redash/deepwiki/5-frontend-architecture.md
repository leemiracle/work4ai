<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 5 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [client/.babelrc](client/.babelrc)
- [client/.eslintrc.js](client/.eslintrc.js)
- [client/app/assets/less/inc/edit-in-place.less](client/app/assets/less/inc/edit-in-place.less)
- [client/app/assets/less/inc/schema-browser.less](client/app/assets/less/inc/schema-browser.less)
- [client/app/assets/less/main.less](client/app/assets/less/main.less)
- [client/app/assets/less/redash/query.less](client/app/assets/less/redash/query.less)
- [client/app/config/index.js](client/app/config/index.js)
- [client/app/services/query.js](client/app/services/query.js)
- [client/cypress/integration/dashboard/dashboard_spec.js](client/cypress/integration/dashboard/dashboard_spec.js)
- [cypress.config.js](cypress.config.js)
- [package.json](package.json)
- [redash/__init__.py](redash/__init__.py)
- [tests/models/test_dashboards.py](tests/models/test_dashboards.py)
- [viz-lib/package.json](viz-lib/package.json)
- [viz-lib/src/lib/value-format.tsx](viz-lib/src/lib/value-format.tsx)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/updateData.ts](viz-lib/src/visualizations/chart/plotly/updateData.ts)
- [viz-lib/src/visualizations/cohort/Cornelius.tsx](viz-lib/src/visualizations/cohort/Cornelius.tsx)
- [viz-lib/src/visualizations/counter/utils.ts](viz-lib/src/visualizations/counter/utils.ts)
- [viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx](viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx)
- [viz-lib/src/visualizations/funnel/Renderer/index.tsx](viz-lib/src/visualizations/funnel/Renderer/index.tsx)
- [viz-lib/webpack.config.js](viz-lib/webpack.config.js)
- [viz-lib/yarn.lock](viz-lib/yarn.lock)
- [webpack.config.js](webpack.config.js)
- [yarn.lock](yarn.lock)

</details>



This document provides an overview of the Redash frontend architecture, including its structure, key components, build process, and how different parts work together. It covers the client-side application design and implementation details for developers who want to understand or contribute to the frontend codebase.

For specific information about the visualization library, see [Visualization System](#5.3).

## Overview

Redash's frontend is a React-based single-page application that communicates with the backend through HTTP APIs. It's built with modern web technologies and follows a modular architecture for maintainability and extensibility.

```mermaid
flowchart TD
    subgraph "Frontend" 
        Client["Browser Client"]
        App["Main Application (client/app)"]
        VizLib["@redash/viz Library (viz-lib)"]
        
        Client --> App
        App --> VizLib
        
        subgraph "Application Structure"
            Pages["Pages"]
            Components["Components"]
            Services["Services"]
            Assets["Assets (CSS, Images)"]
            Config["Configuration"]
        end
        
        App --> Pages
        App --> Components
        App --> Services
        App --> Assets
        App --> Config
        
        Services --> APIClient["API Client (axios)"]
        APIClient --> Backend["Backend API"]
    end
```

### Key Technologies

- **React**: UI component library
- **TypeScript/JavaScript**: Programming languages
- **Webpack**: Module bundler
- **Babel**: JavaScript compiler
- **LESS**: CSS preprocessor
- **Ant Design**: UI component framework
- **Axios**: HTTP client
- **Plotly.js**: Visualization library

Sources: [package.json:46-75](), [webpack.config.js:1-15](), [client/app/config/index.js:1-9]()

## Build System

The application uses Webpack for bundling and Babel for transpilation. The build configuration is defined in `webpack.config.js` and `.babelrc` files.

```mermaid
flowchart TD
    Source["Source Code"]
    Webpack["Webpack"]
    Babel["Babel"]
    Loaders["Loaders"]
    Plugins["Plugins"]
    Bundles["Bundled Output"]
    
    Source --> Webpack
    Webpack --> Babel
    Webpack --> Loaders
    Webpack --> Plugins
    
    Babel --> JSBundle["JavaScript Bundle"]
    Loaders --> CSSBundle["CSS Bundle"]
    Loaders --> Assets["Assets"]
    
    JSBundle --> Bundles
    CSSBundle --> Bundles
    Assets --> Bundles
```

### Key Configuration Items

| Component | Purpose |
|-----------|---------|
| Entry Points | `client/app/index.js` and `client/app/assets/less/main.less` |
| Output | `client/dist` directory |
| Loaders | Process JavaScript, TypeScript, CSS, LESS, and assets |
| Plugins | Bundle analysis, HTML generation, CSS extraction |
| Development Server | Hot reloading, proxy to backend API |

The build system supports different environments:
- **Development**: Source maps, hot reloading, and dev server
- **Production**: Optimized and minified output

Sources: [webpack.config.js:63-283](), [package.json:5-30](), [.babelrc:1-29]()

## Code Organization

The frontend codebase is organized into several key directories:

```mermaid
flowchart TD
    Root["Repository Root"]
    Client["client/"]
    VizLib["viz-lib/"]
    
    Root --> Client
    Root --> VizLib
    
    Client --> App["app/"]
    App --> Assets["assets/"]
    App --> Components["components/"]
    App --> Config["config/"]
    App --> Extensions["extensions/"]
    App --> Pages["pages/"]
    App --> Services["services/"]
    
    VizLib --> Src["src/"]
    Src --> Lib["lib/"]
    Src --> Visualizations["visualizations/"]
```

### Important Directories

| Directory | Purpose |
|-----------|---------|
| `client/app/` | Main application code |
| `client/app/components/` | Reusable UI components |
| `client/app/pages/` | Page components and routing |
| `client/app/services/` | Data fetching and business logic |
| `client/app/assets/` | Static assets (CSS, images) |
| `client/app/config/` | Application configuration |
| `client/app/extensions/` | Extension system for plugins |
| `viz-lib/` | Visualization library (published as `@redash/viz`) |

Sources: [client/app/config/index.js:1-54](), [package.json:2-5](), [viz-lib/package.json:1-10]()

## Core Services

The application uses a services layer to manage data fetching, state, and business logic. This separation helps maintain a clean architecture and improves testability.

```mermaid
flowchart LR
    App["Application"]
    
    subgraph "Services"
        QueryService["Query Service"]
        AuthService["Auth Service"]
        DashboardService["Dashboard Service"]
        ParameterService["Parameter Service"]
        LocationService["Location Service"]
    end
    
    subgraph "API Layer"
        Axios["Axios Client"]
    end
    
    App --> QueryService
    App --> AuthService
    App --> DashboardService
    
    QueryService --> Axios
    AuthService --> Axios
    DashboardService --> Axios
    
    Axios --> Backend["Backend API"]
```

### Query Service

The Query Service is one of the most critical services, responsible for:
- Executing queries and retrieving results
- Managing query parameters
- Caching query results
- Handling query operations (save, fork, etc.)

Sources: [client/app/services/query.js:1-412]()

## Query Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant QS as "Query Service"
    participant API as "API Client"
    participant Backend

    User->>UI: Execute query
    UI->>QS: getQueryResult()
    
    alt Parameters Missing
        QS-->>UI: Return error
    else Parameters Valid
        QS->>API: POST /api/query_results
        API->>Backend: Execute query
        
        alt Cached Result Available
            Backend-->>API: Return cached result
            API-->>QS: Return result
        else No Cache
            Backend-->>API: Return job ID
            API-->>QS: Return job ID
            loop Until complete
                QS->>API: Poll job status
                API->>Backend: Check status
            end
            Backend-->>API: Return results
            API-->>QS: Return results
        end
        
        QS-->>UI: Update with results
        UI-->>User: Display results
    end
```

Sources: [client/app/services/query.js:91-150]()

## UI Framework

The UI is built with React components and uses Ant Design (Antd) as the component library. The application follows a component-based architecture with a focus on reusability.

### Page Structure

The application uses a layout system with fixed and responsive components to adapt to different screen sizes.

```mermaid
flowchart TD
    App["App"]
    Routes["Routes"]
    Layout["Layout"]
    
    App --> Routes
    Routes --> Layout
    
    Layout --> Header["Header"]
    Layout --> Sidebar["Sidebar"]
    Layout --> Content["Content"]
    Layout --> Footer["Footer"]
    
    Content --> Page["Page Component"]
    Page --> Components["UI Components"]
```

The frontend includes special layouts for different views:

| Layout Type | Purpose |
|-------------|---------|
| Standard Layout | General pages with header, sidebar, and content |
| Fixed Layout | Query and dashboard pages with optimized space |
| Embedded Layout | For embedding visualizations externally |

Sources: [client/app/assets/less/redash/query.less:1-16](), [client/app/assets/less/main.less:1-57]()

## Visualization System

Redash's visualization system is implemented as a separate library (`@redash/viz`) that's integrated into the main application. This modular approach allows for better maintainability and the ability to use the visualization components independently.

```mermaid
flowchart TD
    subgraph "Visualization Library (@redash/viz)"
        VizRegistry["Visualization Registry"]
        
        subgraph "Visualization Types"
            Chart["Chart"]
            Table["Table"]
            Cohort["Cohort"]
            Map["Map"]
            Funnel["Funnel"]
            Counter["Counter"]
            BoxPlot["Box Plot"]
            Custom["Custom"]
        end
        
        subgraph "Utilities"
            DataProcessing["Data Processing"]
            Formatting["Value Formatting"]
            ColorPalette["Color Palette"]
        end
        
        VizRegistry --> Chart
        VizRegistry --> Table
        VizRegistry --> Cohort
        VizRegistry --> Map
        VizRegistry --> Funnel
        VizRegistry --> Counter
        VizRegistry --> BoxPlot
        VizRegistry --> Custom
        
        Chart --> Plotly["Plotly.js"]
        Chart --> DataProcessing
        Chart --> Formatting
    end
    
    QueryResult["Query Result"] --> VizRegistry
    VizRegistry --> RenderedViz["Rendered Visualization"]
```

### Visualization Components Structure

Each visualization type follows a similar pattern:
1. A renderer component that handles the visualization logic
2. Data preparation functions to transform query results
3. Options editor for customization
4. Default configuration

Sources: [viz-lib/package.json:1-119](), [viz-lib/src/visualizations/funnel/Renderer/index.tsx:1-107](), [viz-lib/src/visualizations/counter/utils.ts:1-200](), [viz-lib/src/visualizations/chart/plotly/updateData.ts:1-200](), [viz-lib/src/lib/value-format.tsx:1-97]()

## Extension System

Redash supports extensions through a plugin system that allows for customization without modifying the core codebase. Extensions are loaded dynamically at runtime.

```mermaid
flowchart TD
    App["Application"]
    ExtLoader["Extension Loader"]
    Registry["Extension Registry"]
    
    App --> ExtLoader
    ExtLoader --> Registry
    
    Registry --> Ext1["Extension 1"]
    Registry --> Ext2["Extension 2"]
    Registry --> ExtN["Extension N"]
```

Extensions are discovered and registered in the application's initialization process:

```javascript
// From client/app/config/index.js
function registerExtensions() {
  const context = require.context("extensions", true, /^((?![\\/.]test[\\./]).)*\.jsx?$/);
  const modules = context
    .keys()
    .map(context)
    .map(module => module.default);

  return modules
    .filter(isFunction)
    .filter(f => f.init)
    .map(f => f());
}
```

Sources: [client/app/config/index.js:39-50]()

## Testing

The frontend uses a combination of testing tools:

| Tool | Purpose |
|------|---------|
| Jest | Unit and integration testing |
| Cypress | End-to-end testing |
| ESLint | Code quality and style checking |
| TypeScript | Static type checking |

Testing is configured in package.json and specific configuration files like cypress.config.js.

Sources: [package.json:159-175](), [cypress.config.js:1-23](), [client/.eslintrc.js:1-71]()

## Responsive Design

Redash's UI adapts to different screen sizes using media queries and responsive layouts. The application includes specific styles for mobile and tablet views.

```mermaid
flowchart TD
    UI["UI Components"]
    
    UI --> Desktop["Desktop View (> 880px)"]
    UI --> Tablet["Tablet View (768-880px)"]
    UI --> Mobile["Mobile View (< 768px)"]
    
    Desktop --> FullLayout["Full Layout"]
    Tablet --> AdaptedLayout["Adapted Layout"]
    Mobile --> CompactLayout["Compact Layout"]
```

The responsive behavior is implemented primarily through LESS styles with media queries:

```less
// Example from client/app/assets/less/redash/query.less
@media (max-width: 880px) {
  .query-fullscreen {
    flex-direction: column;
    overflow: hidden;
    
    nav {
      display: none;
    }
    
    /* ... more styles ... */
  }
}
```

Sources: [client/app/assets/less/redash/query.less:448-516](), [client/cypress/integration/dashboard/dashboard_spec.js:74-144]()

## Conclusion

Redash's frontend architecture is designed to be modular, maintainable, and extensible. Key aspects include:

1. React-based UI with Ant Design components
2. Modular service layer for data handling and business logic
3. Separate visualization library with multiple visualization types
4. Webpack-based build system with optimizations for development and production
5. Extension system for customization
6. Responsive design for different device sizes

This architecture allows for efficient development, testing, and customization while maintaining a clean separation of concerns.

Sources: [package.json:1-201](), [redash/__init__.py:1-56](), [webpack.config.js:1-294]()

---

