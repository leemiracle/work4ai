<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 5 Visualization Components · fetched 2026-11-19 -->

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/vis/entity_graph_tools.py](msticpy/vis/entity_graph_tools.py)
- [msticpy/vis/matrix_plot.py](msticpy/vis/matrix_plot.py)
- [msticpy/vis/network_plot.py](msticpy/vis/network_plot.py)
- [msticpy/vis/process_tree.py](msticpy/vis/process_tree.py)
- [msticpy/vis/timeline.py](msticpy/vis/timeline.py)
- [msticpy/vis/timeline_common.py](msticpy/vis/timeline_common.py)
- [msticpy/vis/timeline_duration.py](msticpy/vis/timeline_duration.py)
- [msticpy/vis/timeline_values.py](msticpy/vis/timeline_values.py)
- [msticpy/vis/timeseries.py](msticpy/vis/timeseries.py)

</details>



## Purpose and Scope
This document details the visualization capabilities within MSTICPy that enable security analysts to represent and interact with security data visually. MSTICPy's visualization components provide tools for displaying entity relationships, process trees, timelines, network graphs, and other security-relevant data visualizations. These components are built on top of the Bokeh visualization library and are designed to work seamlessly with other MSTICPy components.

## Visualization Component Architecture

The visualization components in MSTICPy represent an important part of the core framework, providing various specialized visualizations for security analysis. The following diagram shows how these components fit into the broader MSTICPy architecture:

```mermaid
graph TD
    subgraph "MSTICPy Core Framework"
        DataAcq["Data Acquisition"]
        TI["Threat Intelligence"]
        VizTools["Visualization Tools"]
        PivotFuncs["Pivot Functions"]
        Entities["Entity System"]
    end
    
    subgraph "Visualization Components"
        EntityViz["Entity Visualizations"]
        TimeViz["Timeline Visualizations"]
        OtherViz["Other Visualizations"]
    end
    
    subgraph "Entity Visualizations"
        EntityGraph["EntityGraph"]
        ProcessTree["ProcessTree"]
        NetworkPlot["Network Plot"]
    end
    
    subgraph "Timeline Visualizations"
        BaseTimeline["Timeline"]
        TimeValues["Timeline Values"]
        TimeDuration["Timeline Duration"]
        TimeSeries["Time Series"]
    end
    
    subgraph "Other Visualizations"
        MatrixPlot["Matrix Plot"]
    end
    
    DataAcq --> Entities
    TI --> Entities
    Entities --> VizTools
    VizTools --> PivotFuncs
    
    VizTools --- EntityViz
    VizTools --- TimeViz
    VizTools --- OtherViz
    
    EntityViz --- EntityGraph
    EntityViz --- ProcessTree
    EntityViz --- NetworkPlot
    
    TimeViz --- BaseTimeline
    TimeViz --- TimeValues
    TimeViz --- TimeDuration
    TimeViz --- TimeSeries
    
    OtherViz --- MatrixPlot
```

Sources: [msticpy/vis/entity_graph_tools.py](), [msticpy/vis/process_tree.py](), [msticpy/vis/network_plot.py](), [msticpy/vis/timeline.py](), [msticpy/vis/timeline_values.py](), [msticpy/vis/timeline_duration.py](), [msticpy/vis/timeseries.py](), [msticpy/vis/matrix_plot.py]()

## Entity Visualizations

### Entity Graph Tools

The `EntityGraph` class provides functionality to create, manipulate, and visualize graphs representing relationships between security entities such as incidents, alerts, hosts, accounts, and processes.

```mermaid
classDiagram
    class EntityGraph {
        +alertentity_graph: nx.Graph
        +__init__(entity)
        +plot(hide, timeline)
        +add_entity(ent, attached_to)
        +add_incident(incident)
        +add_note(name, description, attached_to)
        +add_link(source, target)
        +remove_link(source, target)
        +remove_node(name)
        +to_df()
    }
    
    class plot_entitygraph {
        <<function>>
        +plot_entitygraph(entity_graph, node_size, font_size, height, width, scale, hide)
    }
    
    EntityGraph ..> plot_entitygraph : "uses for plotting"
```

Key features:
- Create a graph from incidents, alerts, or entities
- Add entities, notes, and links between nodes
- Remove nodes or links
- Plot the graph with customizable options
- Option to display a timeline alongside the graph
- Export graph data to a DataFrame

Example usage:
```python
# Create an entity graph from an incident
entity_graph = EntityGraph(incident)

# Add a note and link it to an entity
entity_graph.add_note(
    name="Suspicious behavior",
    description="Host showing unusual network activity",
    attached_to="host123"
)

# Plot the graph with timeline
entity_graph.plot(timeline=True)
```

Sources: [msticpy/vis/entity_graph_tools.py:48-398]()

### Process Tree Visualization

The Process Tree visualization tools display hierarchical relationships between processes, which is essential for analyzing process creation events in security investigations.

```mermaid
classDiagram
    class build_and_show_process_tree {
        <<function>>
        +build_and_show_process_tree(data, schema, output_var, legend_col)
    }
    
    class plot_process_tree {
        <<function>>
        +plot_process_tree(data, schema, output_var, legend_col, show_table)
    }
    
    class build_process_tree {
        <<function>>
        +build_process_tree(procs, schema, plot_args)
    }
    
    build_and_show_process_tree ..> plot_process_tree : "calls"
    build_and_show_process_tree ..> build_process_tree : "calls if needed"
```

Key features:
- Build and visualize process trees from process creation events
- Interactive tree with hover tooltips showing process details
- Support for filtering and highlighting processes by attributes
- Option to display a data table with detailed process information
- User selection capability with results stored in a variable

Example usage:
```python
# Build and show a process tree
plt_obj, layout = build_and_show_process_tree(
    data=process_events,
    output_var="selected_processes",  # Store selected processes here
    legend_col="EventID"  # Color nodes by EventID
)
```

Sources: [msticpy/vis/process_tree.py:92-346]()

### Network Plot

The Network Plot provides visualization of graph data with an emphasis on network and entity relationships.

```mermaid
classDiagram
    class plot_nx_graph {
        <<function>>
        +plot_nx_graph(nx_graph, title, node_size, font_size, height, width, scale, hide, source_attrs, target_attrs, edge_attrs, layout)
    }
    
    class plot_entity_graph {
        <<function>>
        +plot_entity_graph(entity_graph, node_size, font_size, height, width, scale, hide)
    }
    
    plot_entity_graph ..> plot_nx_graph : "simplified version of"
```

Key features:
- Plot NetworkX graphs with customizable appearance
- Interactive hover and selection functionality
- Support for different layout algorithms (spring, circular, spectral, etc.)
- Custom tooltips for nodes and edges
- Node and edge styling options

Example usage:
```python
# Plot a network graph
figure = plot_nx_graph(
    nx_graph=graph,
    title="Network Connections",
    source_attrs=["hostname", "ip_address"],
    target_attrs=["hostname", "ip_address"],
    edge_attrs=["protocol", "count"],
    layout="spring"
)
```

Sources: [msticpy/vis/network_plot.py:64-214](), [msticpy/vis/network_plot.py:282-374]()

## Timeline Visualizations

Timeline visualizations are crucial for security analysis as they help understand the sequence and timing of events. MSTICPy provides several timeline visualization types.

```mermaid
classDiagram
    class BaseTimeline {
        <<display_timeline>>
        +display_timeline(data, time_column, source_columns)
    }
    
    class TimelineValues {
        <<display_timeline_values>>
        +display_timeline_values(data, value_column, time_column, source_columns)
    }
    
    class TimelineDuration {
        <<display_timeline_duration>>
        +display_timeline_duration(data, group_by, time_column, end_time_column)
    }
    
    class TimeSeriesAnomalies {
        <<display_timeseries_anomalies>>
        +display_timeseries_anomalies(data, y, time_column, anomalies_column, period)
    }
    
    class TimelineCommon {
        <<utilities>>
        +create_range_tool()
        +plot_ref_line()
        +plot_ref_events()
        +get_tick_formatter()
    }
    
    BaseTimeline ..> TimelineCommon : "uses"
    TimelineValues ..> TimelineCommon : "uses"
    TimelineDuration ..> TimelineCommon : "uses"
    TimeSeriesAnomalies ..> TimelineCommon : "uses"
```

Sources: [msticpy/vis/timeline.py](), [msticpy/vis/timeline_values.py](), [msticpy/vis/timeline_duration.py](), [msticpy/vis/timeseries.py](), [msticpy/vis/timeline_common.py]()

### Base Timeline Visualization

The base timeline visualization displays events over time with customizable grouping and appearance.

Key features:
- Display events on a timeline with customizable attributes
- Group events by specified columns
- Add reference lines/events to mark important times
- Interactive zoom and pan with a range selection tool
- Customizable colors and appearance
- Support for multiple data series

Example usage:
```python
# Display a timeline of security events
timeline = display_timeline(
    data=security_events,
    time_column="TimeGenerated",
    source_columns=["EventID", "Computer", "Account"],
    group_by="EventID",
    title="Security Events Timeline"
)
```

Sources: [msticpy/vis/timeline.py:96-239]()

### Timeline Values Visualization

The Timeline Values visualization extends the base timeline by adding value representation for each event.

Key features:
- Visualize values (e.g., counts, metrics) over time
- Support for different plot types (vbar, circle, line)
- Customizable value representation
- All features of the base timeline

Example usage:
```python
# Display a timeline of event values
timeline = display_timeline_values(
    data=event_counts,
    value_column="Count",  # Y-axis values
    time_column="TimeGenerated",  # X-axis time
    group_by="EventID",
    kind=["vbar", "line"]  # Show both bars and line
)
```

Sources: [msticpy/vis/timeline_values.py:82-299]()

### Timeline Duration Visualization

The Timeline Duration visualization is designed to show events with start and end times, displaying them as duration bars.

Key features:
- Visualize events with durations
- Group events by one or more columns
- Show individual events as points within duration bars
- Interactive zoom and pan
- All features of the base timeline

Example usage:
```python
# Display a timeline of session durations
timeline = display_timeline_duration(
    data=sessions,
    group_by="Username",
    time_column="LoginTime",
    end_time_column="LogoffTime",
    title="User Session Durations"
)
```

Sources: [msticpy/vis/timeline_duration.py:84-256]()

### Time Series Anomalies Visualization

The Time Series Anomalies visualization is specifically designed to display time series data with anomalies highlighted.

Key features:
- Display time series data with observed values and baseline
- Highlight anomalous points with customizable markers
- Interactive legend to toggle series visibility
- Range selection tool for time window adjustment
- Reference line support

Example usage:
```python
# Display a time series with anomalies
timeseries = display_timeseries_anomalies(
    data=kql_anomaly_results,
    y="Count",
    time_column="TimeGenerated",
    anomalies_column="IsAnomaly",
    period=30,
    kind="circle_x"  # Use circle_x markers for anomalies
)
```

Sources: [msticpy/vis/timeseries.py:67-281]()

## Matrix Plot Visualization

The Matrix Plot visualization displays relationships between two dimensions as an intersection matrix, useful for analyzing relationships between entities like IPs, users, and resources.

```mermaid
classDiagram
    class plot_matrix {
        <<function>>
        +plot_matrix(data)
    }
    
    class PlotParams {
        +title: str
        +x: str
        +y: str
        +value_col: str
        +height: int
        +width: int
        +color: str
        +sort: Union[str, bool]
        +log_size: bool
        +invert: bool
    }
    
    plot_matrix ..> PlotParams : "uses for configuration"
```

Key features:
- Display relationships between two dimensions
- Size intersection points based on values or counts
- Apply transformations to values (log, inverse) to highlight patterns
- Sort and filter data
- Interactive hover tooltips
- Adjustable font sizing for readability

Example usage:
```python
# Create a matrix showing communication patterns
matrix = plot_matrix(
    data=network_flows,
    x="SourceIP",
    y="DestinationIP", 
    value_col="BytesTransferred",
    log_size=True,  # Use log scale for point sizes
    sort_x="asc",   # Sort source IPs ascending
    sort_y="desc"   # Sort destination IPs descending
)
```

Sources: [msticpy/vis/matrix_plot.py:71-318]()

## Common Utilities for Visualizations

MSTICPy provides several common utilities that support the visualization components, primarily in the `timeline_common.py` module.

Key components:
- Tools for data validation and formatting
- Functions for creating data groupings
- Color palette selection
- Range tool creation
- Tooltip generation
- Plotting reference lines and events
- Date/time formatting utilities

These utilities ensure consistent behavior across different visualizations and reduce code duplication.

Sources: [msticpy/vis/timeline_common.py:58-427]()

## Bokeh Version Compatibility

All visualization components use a wrapper function `bokeh_figure` to handle differences between Bokeh versions 2 and 3, ensuring compatibility across different environments.

```python
# wrap figure function to handle v2/v3 parameter renaming
figure = bokeh_figure(figure)
```

This wrapper is used throughout the visualization components to maintain compatibility with different Bokeh versions.

Sources: [msticpy/vis/entity_graph_tools.py:45](), [msticpy/vis/process_tree.py:88](), [msticpy/vis/network_plot.py:42](), [msticpy/vis/timeline.py:50](), [msticpy/vis/timeline_values.py:46](), [msticpy/vis/timeline_duration.py:53](), [msticpy/vis/timeseries.py:61](), [msticpy/vis/matrix_plot.py:28]()

## Integration with Other MSTICPy Components

The visualization tools integrate with other MSTICPy components to provide a seamless analysis experience:

```mermaid
graph TD
    subgraph "Data Sources"
        Sentinel["Azure Sentinel"]
        MDE["Microsoft Defender"]
        AzureData["Azure Data Explorer"]
        Splunk["Splunk"]
        LocalData["Local Data"]
    end
    
    subgraph "MSTICPy Core"
        DataProv["Data Acquisition"]
        TI["Threat Intelligence"]
        Entities["Entity System"]
        VizTools["Visualization Tools"]
        PivotFuncs["Pivot Functions"]
    end
    
    DataProv --> VizTools : "provides data for visualization"
    DataProv --> Entities : "creates entities"
    TI --> Entities : "enriches entities"
    Entities --> VizTools : "displayed in visualizations"
    VizTools --> PivotFuncs : "provides interactive selection"
    PivotFuncs --> VizTools : "generates additional visualizations"
    
    Sentinel --> DataProv
    MDE --> DataProv
    AzureData --> DataProv
    Splunk --> DataProv
    LocalData --> DataProv
```

Key integration points:
- Data from various sources can be directly visualized
- Entity information can be displayed in entity graphs and network plots
- Process data can be visualized as process trees
- Timeline visualizations can display events from any data source
- Interactive selection in visualizations can trigger pivot functions
- Visualization components can be used within notebooks or exported

Sources: [msticpy/vis/entity_graph_tools.py](), [msticpy/vis/process_tree.py](), [msticpy/vis/timeline.py]()

---

