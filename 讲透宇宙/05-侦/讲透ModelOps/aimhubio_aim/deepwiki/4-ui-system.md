<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 4 UI System · fetched 2026-11-28 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/web/ui/src/components/CustomTable/Table.scss](aim/web/ui/src/components/CustomTable/Table.scss)
- [aim/web/ui/src/components/CustomTable/Table.tsx](aim/web/ui/src/components/CustomTable/Table.tsx)
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx](aim/web/ui/src/components/CustomTable/TableColumn.tsx)
- [aim/web/ui/src/components/Table/Table.tsx](aim/web/ui/src/components/Table/Table.tsx)
- [aim/web/ui/src/config/table/tableConfigs.ts](aim/web/ui/src/config/table/tableConfigs.ts)
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx](aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx)
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx](aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx)
- [aim/web/ui/src/pages/Metrics/Metrics.tsx](aim/web/ui/src/pages/Metrics/Metrics.tsx)
- [aim/web/ui/src/pages/Metrics/MetricsContainer.tsx](aim/web/ui/src/pages/Metrics/MetricsContainer.tsx)
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx](aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx)
- [aim/web/ui/src/pages/Params/Params.tsx](aim/web/ui/src/pages/Params/Params.tsx)
- [aim/web/ui/src/pages/Params/ParamsContainer.tsx](aim/web/ui/src/pages/Params/ParamsContainer.tsx)
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx](aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx)
- [aim/web/ui/src/pages/Runs/Runs.tsx](aim/web/ui/src/pages/Runs/Runs.tsx)
- [aim/web/ui/src/pages/Runs/RunsContainer.tsx](aim/web/ui/src/pages/Runs/RunsContainer.tsx)
- [aim/web/ui/src/pages/Runs/RunsTable.tsx](aim/web/ui/src/pages/Runs/RunsTable.tsx)
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx](aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx)
- [aim/web/ui/src/pages/Scatters/Scatters.tsx](aim/web/ui/src/pages/Scatters/Scatters.tsx)
- [aim/web/ui/src/pages/Scatters/ScattersContainer.tsx](aim/web/ui/src/pages/Scatters/ScattersContainer.tsx)
- [aim/web/ui/src/services/models/explorer/createAppModel.ts](aim/web/ui/src/services/models/explorer/createAppModel.ts)
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts](aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts)
- [aim/web/ui/src/types/components/Table/Table.d.ts](aim/web/ui/src/types/components/Table/Table.d.ts)
- [aim/web/ui/src/types/pages/metrics/Metrics.d.ts](aim/web/ui/src/types/pages/metrics/Metrics.d.ts)
- [aim/web/ui/src/types/pages/params/Params.d.ts](aim/web/ui/src/types/pages/params/Params.d.ts)
- [aim/web/ui/src/types/pages/runs/Runs.d.ts](aim/web/ui/src/types/pages/runs/Runs.d.ts)
- [aim/web/ui/src/types/pages/scatters/Scatters.d.ts](aim/web/ui/src/types/pages/scatters/Scatters.d.ts)

</details>



The UI System in Aim is the web-based interface that allows users to visualize, explore, and analyze machine learning experiments. Built with React, it provides specialized explorers for different data types, visualization components, and detailed run views.

This page covers the architecture, components, and data flow of the UI system. For information about the SDK used to track experiments, see [SDK](#3).

## Architecture Overview

The UI system follows a component-based architecture with clear separation between data models and visual components. It uses React for rendering, D3.js for visualizations, and custom app models for state management.

```mermaid
graph TB
    subgraph "UI Components"
        UI["Aim UI"]
        BaseExplorer["BaseExplorer"]
        RunDetail["Run Detail Page"]
        
        UI --> BaseExplorer
        UI --> RunDetail
        
        BaseExplorer --> MetricsExplorer["Metrics Explorer"]
        BaseExplorer --> ImagesExplorer["Images Explorer"]
        BaseExplorer --> ParamsExplorer["Params Explorer"]
        BaseExplorer --> ScattersExplorer["Scatters Explorer"]
        BaseExplorer --> RunsExplorer["Runs Explorer"]
    end
    
    subgraph "Visualization Components"
        MetricsExplorer --> LineChart["LineChart"]
        ScattersExplorer --> ScatterPlot["ScatterPlot"]
        ParamsExplorer --> HighPlot["HighPlot"]
        ImagesExplorer --> MediaPanel["MediaPanel"]
        
        LineChart & ScatterPlot & HighPlot --> D3["D3.js Utils"]
    end
    
    subgraph "Data Models"
        AppModelFactory["createAppModel"]
        
        MetricModel["metricAppModel"]
        ParamsModel["paramsAppModel"]
        RunDetailModel["runDetailAppModel"]
        ImagesModel["imagesExploreAppModel"]
        RunsModel["runsAppModel"]
        
        AppModelFactory --> MetricModel & ParamsModel & ImagesModel & RunsModel
        
        MetricsExplorer --> MetricModel
        ParamsExplorer --> ParamsModel
        RunDetail --> RunDetailModel
        ImagesExplorer --> ImagesModel
        RunsExplorer --> RunsModel
    end
    
    subgraph "API & Backend Services"
        API["Web API Services"]
        Backend["Aim Backend"]
        
        MetricModel & ParamsModel & ImagesModel & RunsModel & RunDetailModel --> API
        API --> Backend
    end
```

Sources:
- [aim/web/ui/src/services/models/explorer/createAppModel.ts]()
- [aim/web/ui/package.json]()

## App Model Factory Pattern

At the core of the UI architecture is the app model factory pattern, which creates specialized data models for each explorer type. This is implemented through the `createAppModel` function:

```mermaid
flowchart TD
    subgraph "App Model Factory"
        createAppModel["createAppModel(appConfig)"]
        getConfig["getConfig()"]
        getMethods["getAppModelMethods()"]
        
        createAppModel --> getConfig
        createAppModel --> getMethods
        
        getMethods --> RunsMethods["getRunsAppModelMethods()"]
        getMethods --> MetricsMethods["getMetricsAppModelMethods()"]
        
        RunsMethods --> ParamsMethods["getParamsModelMethods()"]
        RunsMethods --> RunsMeth["getRunsModelMethods()"]
        RunsMethods --> ScattersMethods["getScattersModelMethods()"]
    end
    
    createAppModel --> AppModels["App Model Instance"]
```

The `createAppModel` function (defined in [aim/web/ui/src/services/models/explorer/createAppModel.ts:18-54]()) takes an app configuration object and returns a model with methods specific to the app type. It consists of two key parts:

1. Initializing the model with a base configuration
2. Adding specialized methods based on app type and data type

This pattern allows for code reuse across different explorers while providing specialized functionality for each.

Sources:
- [aim/web/ui/src/services/models/explorer/createAppModel.ts]()

## Explorer Components

Explorer components are specialized interfaces for exploring different types of data. Each explorer page follows a similar structure:

```mermaid
flowchart TD
    subgraph "Explorer Page Structure"
        ExplorerPage["Explorer Page"]
        AppBar["App Bar"]
        SelectForm["Select Form"]
        Controls["Controls"]
        Grouping["Grouping"]
        Table["Table Component"]
        VisualizationPanel["Visualization Panel"]
        
        ExplorerPage --> AppBar
        ExplorerPage --> SelectForm
        ExplorerPage --> Controls
        ExplorerPage --> Grouping
        ExplorerPage --> Table
        ExplorerPage --> VisualizationPanel
        
        Table --> TableColumns["Table Columns"]
        Table --> TableRows["Table Rows"]
        
        VisualizationPanel --> SpecificVis["Specific Visualization"]
    end
```

### Metrics Explorer

The Metrics Explorer ([aim/web/ui/src/pages/Metrics/Metrics.tsx]()) visualizes metric values over time using line charts. It allows users to:

- Filter metrics using a query language
- Group metrics by various attributes
- Customize chart appearance
- Export data to various formats

### Images Explorer

The Images Explorer ([aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()) displays images tracked during experiments. It provides:

- Media panel for viewing images
- Controls for adjusting image size and rendering
- Range selection for filtering by step or index

### Params Explorer

The Params Explorer ([aim/web/ui/src/pages/Params/Params.tsx]()) visualizes hyperparameters and their relationships, allowing users to understand how parameter choices affect results.

### Scatters Explorer

The Scatters Explorer visualizes correlations between metrics or parameters using scatter plots.

### Runs Explorer

The Runs Explorer ([aim/web/ui/src/pages/Runs/Runs.tsx]()) provides a high-level view of all experiments, with filtering and sorting capabilities.

Sources:
- [aim/web/ui/src/pages/Metrics/Metrics.tsx]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()
- [aim/web/ui/src/pages/Params/Params.tsx]()
- [aim/web/ui/src/pages/Runs/Runs.tsx]()

## Table System

The table system is a core component used across all explorers for displaying tabular data. It's implemented through several key components:

```mermaid
flowchart TD
    subgraph "Table System"
        Table["Table Component"]
        CustomTable["CustomTable"]
        TableColumn["TableColumn"]
        
        Table --> CustomTable
        CustomTable --> TableColumn
        
        Table --> AutoResizer["AutoResizer"]
        Table --> BaseTable["BaseTable"]
        Table --> ArchiveModal["ArchiveModal"]
        Table --> DeleteModal["DeleteModal"]
    end
```

The table system supports:
- Column customization (hide/show, resize, reorder)
- Row selection and highlighting
- Row grouping
- Sorting and filtering
- Pagination through virtualization

Table configurations for different explorers are defined in [aim/web/ui/src/config/table/tableConfigs.ts:40-107](), which specifies default settings like:
- Column visibility
- Row height
- Resize mode
- Sort fields
- Non-hidable columns

Sources:
- [aim/web/ui/src/components/Table/Table.tsx]()
- [aim/web/ui/src/components/CustomTable/Table.tsx]()
- [aim/web/ui/src/components/CustomTable/TableColumn.tsx]()
- [aim/web/ui/src/config/table/tableConfigs.ts]()

## Visualization Components

The UI includes specialized visualization components for different types of data:

1. **LineChart**: For visualizing metrics over time
2. **ScatterPlot**: For visualizing correlations between metrics
3. **HighPlot**: For visualizing parameter distributions 
4. **MediaPanel**: For displaying images, audio, and text

These components are built on top of D3.js and provide interactive features like zooming, panning, and tooltips.

## Data Flow

Data flows through the UI system through a series of steps:

```mermaid
sequenceDiagram
    participant User
    participant ExplorerPage as Explorer Page
    participant AppModel as App Model
    participant APIService as API Service
    participant Backend as Aim Backend
    
    User->>ExplorerPage: Interacts with UI
    ExplorerPage->>AppModel: Calls model method
    AppModel->>APIService: Makes API request
    APIService->>Backend: Sends request
    Backend->>APIService: Returns data
    APIService->>AppModel: Processes response
    AppModel->>ExplorerPage: Updates state
    ExplorerPage->>User: Renders UI
```

Let's examine the data flow in the Images Explorer as an example:

1. When a user inputs a query and clicks "Apply", the `handleSearch` function is called
2. This function calls `imagesExploreAppModel.getImagesData(true)`
3. The model makes an API request through `imagesExploreService.getImagesExploreData()`
4. The response is processed by `setModelData()` which:
   - Processes the raw data into a usable format
   - Updates the model state with the processed data
   - Updates the UI with the new state

A key pattern in the data flow is the use of request references that allow for request cancellation, as seen in [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts:290-295]().

Sources:
- [aim/web/ui/src/services/models/imagesExplore/imagesExploreAppModel.ts]()
- [aim/web/ui/src/pages/ImagesExplore/ImagesExplore.tsx]()

## Table Column Definitions

Each explorer defines its own table columns based on the data it displays. For example, the Metrics Explorer table columns are defined in [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx:39-383]().

The column definitions include:
- Key identifier
- Content render function
- Header text
- Pinning behavior
- Sorting behavior
- Grouping options

These column definitions control how data is displayed and interacted with in the table component.

Sources:
- [aim/web/ui/src/pages/Metrics/components/MetricsTableGrid/MetricsTableGrid.tsx]()
- [aim/web/ui/src/pages/Params/components/ParamsTableGrid/ParamsTableGrid.tsx]()
- [aim/web/ui/src/pages/ImagesExplore/components/ImagesExploreTableGrid/ImagesExploreTableGrid.tsx]()
- [aim/web/ui/src/pages/Runs/components/RunsTableGrid/RunsTableGrid.tsx]()

## Run Types and Interfaces

The UI components interact with structured run data defined through TypeScript interfaces. The core run interface is defined in [aim/web/ui/src/types/services/models/metrics/runModel.d.ts:3-18]() and includes:

- Parameters
- Properties (experiment, name, creation time, etc.)
- Traces (metrics data)
- Hash identifier

These interfaces ensure type safety across the UI components and provide a consistent data structure.

## Integration with Backend

The UI communicates with the Aim backend through API services defined for each explorer:
- `metricsExploreService`: For Metrics Explorer
- `imagesExploreService`: For Images Explorer
- `paramsExploreService`: For Params Explorer
- `runsService`: For Runs Explorer

These services make HTTP requests to the backend and process the responses.

## Conclusion

The Aim UI System provides a comprehensive set of visual tools for exploring and analyzing machine learning experiments. Its component-based architecture, with clear separation between data models and visual components, enables a flexible and powerful user experience.

The use of the app model factory pattern allows for specialized functionality for each explorer while reusing common code, and the table system provides consistent data visualization across all parts of the application.

---

