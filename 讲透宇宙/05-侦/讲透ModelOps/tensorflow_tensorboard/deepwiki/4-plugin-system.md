<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorboard · page 4 Plugin System · fetched 2026-11-28 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/backend/event_processing/plugin_asset_util.py](tensorboard/backend/event_processing/plugin_asset_util.py)
- [tensorboard/plugin_util.py](tensorboard/plugin_util.py)
- [tensorboard/plugin_util_test.py](tensorboard/plugin_util_test.py)
- [tensorboard/plugins/audio/BUILD](tensorboard/plugins/audio/BUILD)
- [tensorboard/plugins/audio/audio_plugin.py](tensorboard/plugins/audio/audio_plugin.py)
- [tensorboard/plugins/audio/audio_plugin_test.py](tensorboard/plugins/audio/audio_plugin_test.py)
- [tensorboard/plugins/distribution/BUILD](tensorboard/plugins/distribution/BUILD)
- [tensorboard/plugins/distribution/compressor.py](tensorboard/plugins/distribution/compressor.py)
- [tensorboard/plugins/distribution/compressor_test.py](tensorboard/plugins/distribution/compressor_test.py)
- [tensorboard/plugins/distribution/distributions_plugin.py](tensorboard/plugins/distribution/distributions_plugin.py)
- [tensorboard/plugins/distribution/distributions_plugin_test.py](tensorboard/plugins/distribution/distributions_plugin_test.py)
- [tensorboard/plugins/distribution/metadata.py](tensorboard/plugins/distribution/metadata.py)
- [tensorboard/plugins/histogram/BUILD](tensorboard/plugins/histogram/BUILD)
- [tensorboard/plugins/histogram/histograms_plugin.py](tensorboard/plugins/histogram/histograms_plugin.py)
- [tensorboard/plugins/histogram/histograms_plugin_test.py](tensorboard/plugins/histogram/histograms_plugin_test.py)
- [tensorboard/plugins/image/BUILD](tensorboard/plugins/image/BUILD)
- [tensorboard/plugins/image/images_plugin.py](tensorboard/plugins/image/images_plugin.py)
- [tensorboard/plugins/image/images_plugin_test.py](tensorboard/plugins/image/images_plugin_test.py)
- [tensorboard/plugins/metrics/BUILD](tensorboard/plugins/metrics/BUILD)
- [tensorboard/plugins/metrics/metrics_plugin.py](tensorboard/plugins/metrics/metrics_plugin.py)
- [tensorboard/plugins/projector/BUILD](tensorboard/plugins/projector/BUILD)
- [tensorboard/plugins/projector/__init__.py](tensorboard/plugins/projector/__init__.py)
- [tensorboard/plugins/projector/metadata.py](tensorboard/plugins/projector/metadata.py)
- [tensorboard/plugins/projector/projector_api_test.py](tensorboard/plugins/projector/projector_api_test.py)
- [tensorboard/plugins/projector/projector_plugin.py](tensorboard/plugins/projector/projector_plugin.py)
- [tensorboard/plugins/projector/projector_plugin_test.py](tensorboard/plugins/projector/projector_plugin_test.py)
- [tensorboard/plugins/scalar/BUILD](tensorboard/plugins/scalar/BUILD)
- [tensorboard/plugins/scalar/scalars_plugin.py](tensorboard/plugins/scalar/scalars_plugin.py)
- [tensorboard/plugins/scalar/scalars_plugin_test.py](tensorboard/plugins/scalar/scalars_plugin_test.py)
- [tensorboard/plugins/text/BUILD](tensorboard/plugins/text/BUILD)
- [tensorboard/plugins/text/text_plugin.py](tensorboard/plugins/text/text_plugin.py)
- [tensorboard/plugins/text/text_plugin_test.py](tensorboard/plugins/text/text_plugin_test.py)
- [tensorboard/util/BUILD](tensorboard/util/BUILD)
- [tensorboard/util/img_mime_type_detector.py](tensorboard/util/img_mime_type_detector.py)

</details>



This page documents TensorBoard's plugin system architecture, which enables extensibility through a standardized interface for adding new visualizations and functionality. The plugin system allows TensorBoard to be modular, with each plugin responsible for a specific type of data visualization or analysis capability.

## Overview

TensorBoard's plugin system provides a framework for extending TensorBoard with custom visualizations and data processing capabilities. Each plugin is responsible for:

1. Processing specific types of TensorFlow summary data
2. Providing backend HTTP endpoints to serve that data
3. Delivering frontend code to visualize the data

The plugin architecture follows a clear separation between backend (Python) and frontend (JavaScript/TypeScript) components, with a well-defined interface between them.

```mermaid
graph TD
    subgraph "TensorBoard Plugin Architecture"
        TBWSGIApp["TensorBoardWSGI"]
        BasePlugin["base_plugin.TBPlugin"]
        PluginLoader["Plugin Loading"]
        DataProvider["DataProvider"]
        
        TBWSGIApp --> PluginLoader
        PluginLoader --> BasePlugin
        DataProvider --> BasePlugin
        
        subgraph "Core Plugin Implementations"
            BasePlugin --> ScalarsPlugin["scalars_plugin.ScalarsPlugin"]
            BasePlugin --> ProjectorPlugin["projector_plugin.ProjectorPlugin"]
            BasePlugin --> HistogramsPlugin["histograms_plugin.HistogramsPlugin"]
            BasePlugin --> ImagesPlugin["images_plugin.ImagesPlugin"]
            BasePlugin --> TextPlugin["text_plugin.TextPlugin"]
            BasePlugin --> AudioPlugin["audio_plugin.AudioPlugin"]
        end
        
        subgraph "Plugin Routes"
            ScalarsPlugin --> ScalarsRoutes["/scalars, /tags"]
            ProjectorPlugin --> ProjectorRoutes["/runs, /tensor, /metadata"]
            HistogramsPlugin --> HistRoutes["/histograms, /tags"]
            ImagesPlugin --> ImagesRoutes["/images, /individualImage"]
            TextPlugin --> TextRoutes["/text, /tags"]
            AudioPlugin --> AudioRoutes["/audio, /individualAudio"]
        end
    end
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-76](tensorboard/plugins/scalar/scalars_plugin.py:45-76)
- [tensorboard/plugins/projector/projector_plugin.py:224-273](tensorboard/plugins/projector/projector_plugin.py:224-273)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-72](tensorboard/plugins/histogram/histograms_plugin.py:35-72)
- [tensorboard/plugins/image/images_plugin.py:33-65](tensorboard/plugins/image/images_plugin.py:33-65)
- [tensorboard/plugins/text/text_plugin.py:210-290](tensorboard/plugins/text/text_plugin.py:210-290)
- [tensorboard/plugins/audio/audio_plugin.py:40-68](tensorboard/plugins/audio/audio_plugin.py:40-68)

## Plugin Architecture

### Core Components

The plugin system has several key components:

1. **TBPlugin**: Abstract base class that all plugins must extend
2. **TBLoader**: Interface for loading plugins and handling command-line flags
3. **BasicLoader**: Simple loader implementation for most plugins
4. **TBContext**: Object that provides plugins with access to data and configuration

```mermaid
classDiagram
    class TBPlugin {
        <<abstract>>
        +plugin_name: string
        +__init__(context)
        +get_plugin_apps()
        +is_active()
        +frontend_metadata()
        +data_plugin_names()
    }
    
    class ScalarsPlugin {
        +plugin_name = "scalars"
        +scalars_route()
        +tags_route()
        +scalars_impl()
        +index_impl()
    }
    
    class ProjectorPlugin {
        +plugin_name = "projector"
        +_serve_runs()
        +_serve_config()
        +_serve_tensor()
        +_serve_metadata()
        +is_active()
    }
    
    class HistogramsPlugin {
        +plugin_name = "histograms"
        +histograms_route()
        +tags_route()
        +histograms_impl()
        +index_impl()
    }
    
    class TBContext {
        +logdir
        +data_provider
        +sampling_hints
        +window_title
    }
    
    TBPlugin <|-- ScalarsPlugin
    TBPlugin <|-- ProjectorPlugin
    TBPlugin <|-- HistogramsPlugin
    TBPlugin --> TBContext: uses
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-76](tensorboard/plugins/scalar/scalars_plugin.py:45-76)
- [tensorboard/plugins/projector/projector_plugin.py:224-273](tensorboard/plugins/projector/projector_plugin.py:224-273)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-69](tensorboard/plugins/histogram/histograms_plugin.py:35-69)
- [tensorboard/plugins/base_plugin.py:26-102](tensorboard/plugins/base_plugin.py:26-102)

### Frontend Integration

Plugins expose their frontend components through metadata that specifies how they should be loaded:

```mermaid
classDiagram
    class FrontendMetadata {
        +disable_reload: boolean
        +element_name: string
        +es_module_path: string
        +remove_dom: boolean
        +tab_name: string
        +is_ng_component: boolean
    }
    
    class TBPlugin {
        +frontend_metadata()
    }
    
    TBPlugin --> FrontendMetadata: returns
```

Sources:
- [tensorboard/plugins/base_plugin.py:104-131](tensorboard/plugins/base_plugin.py:104-131)
- [tensorboard/backend/application.py:449-513](tensorboard/backend/application.py:449-513)

## Plugin Data Processing Pipeline

Plugins process data through a standardized pipeline that integrates with TensorBoard's data providers:

```mermaid
graph LR
    subgraph "Data Sources"
        EventFiles["Event Files (.tfevents)"]
        DataProvider["data_provider.DataProvider"]
    end
    
    subgraph "Plugin Processing"
        ScalarsPlugin["scalars_plugin.ScalarsPlugin"]
        ProjectorPlugin["projector_plugin.ProjectorPlugin"]
        HistogramsPlugin["histograms_plugin.HistogramsPlugin"]
        
        ScalarsPlugin --> ScalarsImpl["scalars_impl()"]
        ProjectorPlugin --> TensorCache["LRUCache"]
        HistogramsPlugin --> HistImpl["histograms_impl()"]
    end
    
    subgraph "HTTP Routes"
        ScalarsRoute["/data/plugin/scalars/*"]
        ProjectorRoute["/data/plugin/projector/*"]
        HistRoute["/data/plugin/histograms/*"]
    end
    
    EventFiles --> DataProvider
    DataProvider --> ScalarsPlugin
    DataProvider --> ProjectorPlugin
    DataProvider --> HistogramsPlugin
    
    ScalarsImpl --> ScalarsRoute
    TensorCache --> ProjectorRoute
    HistImpl --> HistRoute
```

### Plugin Utility Functions

The `plugin_util` module provides common functionality used across plugins:

| Function | Purpose |
|----------|---------|
| `markdown_to_safe_html()` | Converts markdown to sanitized HTML |
| `safe_html()` | Sanitizes HTML content |
| `context()` | Extracts TensorBoard context from WSGI environ |
| `experiment_id()` | Gets experiment ID from request |
| `_MetadataVersionChecker` | Validates plugin metadata versions |

### Plugin Frontend Integration

Plugins specify their frontend integration through `frontend_metadata()`:

```mermaid
graph TD
    subgraph "Frontend Metadata Types"
        ESModule["es_module_path"]
        ElementName["element_name"]
        NgComponent["is_ng_component"]
    end
    
    subgraph "Plugin Examples"
        ProjectorFrontend["projector: es_module_path='/index.js'"]
        ScalarsFrontend["scalars: element_name='tf-scalar-dashboard'"]
        HParamsFrontend["hparams: is_ng_component=true"]
    end
    
    ESModule --> ProjectorFrontend
    ElementName --> ScalarsFrontend
    NgComponent --> HParamsFrontend
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:101-124](tensorboard/plugins/scalar/scalars_plugin.py:101-124)
- [tensorboard/plugins/projector/projector_plugin.py:369-384](tensorboard/plugins/projector/projector_plugin.py:369-384)
- [tensorboard/plugins/histogram/histograms_plugin.py:102-128](tensorboard/plugins/histogram/histograms_plugin.py:102-128)
- [tensorboard/plugin_util.py:109-170](tensorboard/plugin_util.py:109-170)
- [tensorboard/plugin_util.py:223-268](tensorboard/plugin_util.py:223-268)

## Plugin Lifecycle

The lifecycle of a plugin in TensorBoard includes these key stages:

### 1. Plugin Discovery

During startup, TensorBoard discovers plugins either through the default set in `tensorboard/default.py` or custom plugins specified by the user.

### 2. Plugin Loading

Plugins are loaded via their loaders, which handle any initialization and error handling.

### 3. Plugin Registration

Once loaded, the plugin's HTTP routes are registered in the TensorBoard WSGI application.

### 4. Plugin Activity Determination

The frontend queries `/data/plugins_listing` to get the list of available plugins and their active status, determined by calling each plugin's `is_active()` method.

### 5. Plugin Frontend Loading

Based on the metadata returned by the plugin's `frontend_metadata()` method, the frontend loads the appropriate UI components.

### 6. Request Handling

As the user interacts with the UI, requests are routed to the appropriate plugin handler functions.

```mermaid
flowchart TB
    subgraph "Backend"
        Startup["TensorBoard Startup"]
        LoadPlugin["Load Plugin"]
        RegisterRoutes["Register Routes"]
        CheckActive["Check is_active()"]
        RequestHandler["Handle Requests"]
    end
    
    subgraph "Frontend"
        PluginList["Query Plugins Listing"]
        LoadUI["Load Plugin UI"]
        DisplayUI["Display UI"]
        UserAction["User Interaction"]
    end
    
    Startup --> LoadPlugin
    LoadPlugin --> RegisterRoutes
    RegisterRoutes --> CheckActive
    
    PluginList --> LoadUI
    LoadUI --> DisplayUI
    DisplayUI --> UserAction
    UserAction --> RequestHandler
    CheckActive --> PluginList
```

Sources:
- [tensorboard/backend/application.py:398-516](tensorboard/backend/application.py:398-516)
- [tensorboard/backend/application.py:230-308](tensorboard/backend/application.py:230-308)
- [tensorboard/components/tf_backend/router.ts:74-84](tensorboard/components/tf_backend/router.ts:74-84)

## Plugin Implementation Patterns

TensorBoard plugins follow consistent implementation patterns that can be observed across the codebase:

### Standard Plugin Structure

Most plugins implement a similar structure with these common elements:

```mermaid
graph TD
    subgraph "Plugin Implementation Pattern"
        PluginClass["YourPlugin(base_plugin.TBPlugin)"]
        PluginName["plugin_name = 'your_plugin'"]
        Constructor["__init__(self, context)"]
        GetApps["get_plugin_apps()"]
        IsActive["is_active()"]
        FrontendMeta["frontend_metadata()"]
        
        PluginClass --> PluginName
        PluginClass --> Constructor
        PluginClass --> GetApps
        PluginClass --> IsActive
        PluginClass --> FrontendMeta
        
        Constructor --> DataProvider["self._data_provider = context.data_provider"]
        Constructor --> VersionChecker["self._version_checker = _MetadataVersionChecker()"]
        Constructor --> DownsampleTo["self._downsample_to = context.sampling_hints"]
        
        GetApps --> Routes["return {'/route': self.handler}"]
        IsActive --> CheckData["return False  # Let list_plugins handle it"]
        FrontendMeta --> ElementName["return FrontendMetadata(element_name='...')"]
    end
```

### Example: Implementing a Custom Plugin

Based on the patterns observed in existing plugins, here's how to implement a custom plugin:

```python
# Custom plugin following ScalarsPlugin pattern
class CustomPlugin(base_plugin.TBPlugin):
    plugin_name = "custom"
    
    def __init__(self, context):
        self._data_provider = context.data_provider
        self._version_checker = plugin_util._MetadataVersionChecker(
            data_kind="custom",
            latest_known_version=0,
        )
    
    def get_plugin_apps(self):
        return {
            "/data": self.data_route,
            "/tags": self.tags_route,
        }
    
    def is_active(self):
        return False  # Let list_plugins handle activation
    
    def frontend_metadata(self):
        return base_plugin.FrontendMetadata(
            element_name="tf-custom-dashboard"
        )
```

### Plugin Testing Patterns

Plugins typically include comprehensive tests following these patterns:

| Test Type | Example | Purpose |
|-----------|---------|---------|
| Route Tests | `test_routes_provided()` | Verify HTTP routes are registered |
| Data Tests | `test_scalars_with_scalars()` | Test data processing logic |
| Integration Tests | `test_index()` | Test full plugin functionality |
| Error Handling | `test_scalars_unspecified_run()` | Test error conditions |

### Build Configuration

Plugins are configured in BUILD files with dependencies:

```python
# Example BUILD file pattern
py_library(
    name = "custom_plugin",
    srcs = ["custom_plugin.py"],
    deps = [
        ":metadata",
        "//tensorboard:plugin_util",
        "//tensorboard/backend:http_util",
        "//tensorboard/plugins:base_plugin",
    ],
)
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-76](tensorboard/plugins/scalar/scalars_plugin.py:45-76)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-64](tensorboard/plugins/histogram/histograms_plugin.py:35-64)
- [tensorboard/plugins/text/text_plugin.py:210-235](tensorboard/plugins/text/text_plugin.py:210-235)
- [tensorboard/plugins/scalar/scalars_plugin_test.py:61-85](tensorboard/plugins/scalar/scalars_plugin_test.py:61-85)
- [tensorboard/plugins/scalar/BUILD:13-27](tensorboard/plugins/scalar/BUILD:13-27)

## Major Plugin Implementations

TensorBoard includes several core plugins that handle different types of machine learning data visualization:

### Scalar Metrics Plugin

The `ScalarsPlugin` handles time series scalar data visualization, providing endpoints for scalar metrics over training steps.

| Method | Route | Purpose |
|--------|-------|---------|
| `scalars_route()` | `/scalars` | Returns scalar data for a specific run and tag |
| `scalars_multirun_route()` | `/scalars_multirun` | Returns scalar data for multiple runs |
| `tags_route()` | `/tags` | Lists available scalar tags per run |

Key features:
- Supports CSV and JSON output formats via `OutputFormat` enum
- Implements downsampling with `_DEFAULT_DOWNSAMPLING = 1000`
- Uses `_MetadataVersionChecker` for backward compatibility

### Projector Plugin

The `ProjectorPlugin` enables visualization of high-dimensional embeddings through dimensionality reduction.

| Method | Route | Purpose |
|--------|-------|---------|
| `_serve_runs()` | `/runs` | Lists runs with embedding data |
| `_serve_config()` | `/info` | Returns projector configuration |
| `_serve_tensor()` | `/tensor` | Serves tensor data |
| `_serve_metadata()` | `/metadata` | Serves metadata files |

Key features:
- Uses `LRUCache` for tensor caching with `_TENSOR_CACHE_CAPACITY = 1`
- Supports both TSV and binary tensor formats
- Implements lazy loading with threading for `is_active()` checks

### Histogram Plugin

The `HistogramsPlugin` displays distribution data as histograms over time.

| Method | Route | Purpose |
|--------|-------|---------|
| `histograms_route()` | `/histograms` | Returns histogram data |
| `tags_route()` | `/tags` | Lists available histogram tags |

Key features:
- Uses `SAMPLE_SIZE = 51` for histogram sampling
- Supports both legacy and new-style histogram summaries
- Implements `_DEFAULT_DOWNSAMPLING = 500`

### Additional Plugins

The plugin ecosystem includes specialized plugins for different data types:

- **`ImagesPlugin`**: Handles image data with `/images` and `/individualImage` routes
- **`AudioPlugin`**: Processes audio data with `/audio` and `/individualAudio` routes  
- **`TextPlugin`**: Displays text summaries with markdown support
- **`DistributionsPlugin`**: Shows compressed histogram distributions

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-185](tensorboard/plugins/scalar/scalars_plugin.py:45-185)
- [tensorboard/plugins/projector/projector_plugin.py:224-782](tensorboard/plugins/projector/projector_plugin.py:224-782)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-147](tensorboard/plugins/histogram/histograms_plugin.py:35-147)
- [tensorboard/plugins/image/images_plugin.py:33-234](tensorboard/plugins/image/images_plugin.py:33-234)
- [tensorboard/plugins/audio/audio_plugin.py:40-223](tensorboard/plugins/audio/audio_plugin.py:40-223)
- [tensorboard/plugins/text/text_plugin.py:210-290](tensorboard/plugins/text/text_plugin.py:210-290)

## Plugin Frontend Integration

TensorBoard plugins can integrate with the frontend in three different ways:

### 1. ES Module-based Plugins

These plugins provide JavaScript modules loaded into iframes:

```javascript
// Example ES module path specification in frontend_metadata()
{
  es_module_path: "/esmodule"
}
```

### 2. Custom Element-based Plugins

Legacy plugins use custom elements registered with the frontend:

```javascript
// Example custom element specification in frontend_metadata()
{
  element_name: "tf-scalar-dashboard"
}
```

### 3. Angular-based Plugins

Some plugins use Angular components built into TensorBoard:

```javascript
// Example Angular component specification in frontend_metadata()
{
  is_ng_component: true
}
```

The `/data/plugins_listing` endpoint provides information about available plugins and their loading mechanisms, which the frontend uses to dynamically load the appropriate UI components.

Sources:
- [tensorboard/backend/application.py:398-516](tensorboard/backend/application.py:398-516)
- [tensorboard/components/tf_backend/router.ts:19-117](tensorboard/components/tf_backend/router.ts:19-117)
- [tensorboard/backend/application.py:340-396](tensorboard/backend/application.py:340-396)

## Advanced Topics

### Experimental Plugins

TensorBoard supports experimental plugins that are only enabled when explicitly requested:

```mermaid
flowchart TD
    subgraph "Experimental Plugin System"
        ExperimentalFlag["--experimentalPlugin flag"]
        PluginRegistry["Plugin Registry"]
        UIDisplay["UI Display"]
        
        ExperimentalFlag -->|enables| PluginRegistry
        PluginRegistry -->|controls| UIDisplay
    end
```

When a plugin is marked as experimental, it's only included in the plugins listing if the user explicitly enables it via the URL parameter `experimentalPlugin=plugin_name`.

Sources:
- [tensorboard/backend/application.py:417-429](tensorboard/backend/application.py:417-429)
- [tensorboard/components/tf_backend/router.ts:74-84](tensorboard/components/tf_backend/router.ts:74-84)

### Plugin Metadata and Versioning

Plugins use metadata for version compatibility and frontend integration. The `plugin_util._MetadataVersionChecker` class provides version validation:

```mermaid
graph TD
    subgraph "Plugin Metadata System"
        PluginContent["plugin_content"]
        MetadataParser["metadata.parse_plugin_metadata()"]
        VersionChecker["_MetadataVersionChecker"]
        
        PluginContent --> MetadataParser
        MetadataParser --> VersionChecker
        
        VersionChecker --> VersionOK["ok(version, run, tag)"]
        VersionChecker --> MaybeWarn["_maybe_warn()"]
        
        VersionOK --> ProcessData["Process plugin data"]
        VersionOK --> SkipData["Skip incompatible data"]
        
        MaybeWarn --> LogWarning["Log compatibility warning"]
    end
```

### Plugin Error Handling

Plugins implement consistent error handling patterns:

| Error Type | HTTP Status | Example Usage |
|------------|-------------|---------------|
| `NotFoundError` | 404 | Data not found for run/tag |
| `InvalidArgumentError` | 400 | Missing required parameters |
| `PublicError` | Various | General plugin errors |

```python
# Example error handling from ScalarsPlugin
if scalars is None:
    raise errors.NotFoundError(
        "No scalar data for run=%r, tag=%r" % (run, tag)
    )
```

### Plugin Data Access Patterns

Plugins access data through standardized methods:

```python
# Common data access pattern
all_data = self._data_provider.read_scalars(
    ctx,
    experiment_id=experiment,
    plugin_name=metadata.PLUGIN_NAME,
    downsample=self._downsample_to,
    run_tag_filter=provider.RunTagFilter(runs=[run], tags=[tag]),
)
```

Sources:
- [tensorboard/plugin_util.py:223-268](tensorboard/plugin_util.py:223-268)
- [tensorboard/plugins/scalar/scalars_plugin.py:101-124](tensorboard/plugins/scalar/scalars_plugin.py:101-124)
- [tensorboard/plugins/histogram/histograms_plugin.py:102-128](tensorboard/plugins/histogram/histograms_plugin.py:102-128)
- [tensorboard/plugins/text/text_plugin.py:258-273](tensorboard/plugins/text/text_plugin.py:258-273)

### Plugin Dependencies

Plugins can declare dependencies on data from other plugins using the `data_plugin_names()` method:

```python
def data_plugin_names(self):
    return ["scalar", "histogram"]  # Example: plugin depends on scalar and histogram data
```

This helps TensorBoard determine whether a plugin should be active based on the availability of data it depends on.

Sources:
- [tensorboard/plugins/base_plugin.py:93-101](tensorboard/plugins/base_plugin.py:93-101)
- [tensorboard/backend/application.py:429-449](tensorboard/backend/application.py:429-449)

## Conclusion

TensorBoard's plugin system provides a flexible and extensible architecture for adding new visualizations and functionality. By implementing the `TBPlugin` interface and providing appropriate frontend components, developers can create custom visualizations for their TensorFlow data.

The plugin system has a clean separation between frontend and backend components, with well-defined interfaces that make it easy to add new capabilities to TensorBoard while maintaining compatibility with the core application.

---

