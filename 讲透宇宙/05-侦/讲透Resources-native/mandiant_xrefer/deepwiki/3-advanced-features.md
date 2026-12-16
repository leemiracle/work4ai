<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/xrefer · page 3 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/usage.md](docs/usage.md)
- [plugins/xrefer/core/action_handlers.py](plugins/xrefer/core/action_handlers.py)

</details>



This page documents XRefer's advanced capabilities for binary analysis and navigation beyond the core features. These advanced features enhance the analytical power of the plugin through deeper integration with external tools, customized configuration, automated function labeling, and AI assistance via large language models.

For basic navigation and usage information, see [Basic Navigation](#2.1). For details on analyzing binaries with the plugin, see [Analyzing Binaries](#2.2).

## Advanced Features Overview

XRefer offers several advanced capabilities that extend its basic functionality:

```mermaid
flowchart TD
    subgraph "Advanced Capabilities"
        Config["Configuration Options"]
        FuncLabels["Function Labeling"]
        ExtIntegration["External Tool Integration"]
        LLMIntegration["LLM Integration"]
        PeekView["Peek View"]
        ImgSync["Image Base Synchronization"]
    end

    Config --> Settings["Settings Dialog"]
    Config --> Exclusions["Exclusion Management"]
    
    FuncLabels --> ClusterLabels["Cluster-based Labels"]
    FuncLabels --> RustRename["Rust Function Renaming"]
    
    ExtIntegration --> CAPA["CAPA Analysis"]
    ExtIntegration --> Sandboxes["VMRay/CAPE Sandboxes"]
    ExtIntegration --> CustomTrace["Custom Trace Parsers"]
    
    LLMIntegration --> GeminiAPI["Google Gemini API"]
    LLMIntegration --> ArtifactCat["Artifact Categorization"]
    LLMIntegration --> ClusterAnalysis["Cluster Analysis"]
    
    PeekView --> ContextFiltering["Context-Aware Filtering"]
    ImgSync --> Rebasing["Address Rebase Handling"]
```

Sources: [docs/usage.md:9-15](), [plugins/xrefer/core/action_handlers.py:24-32](), [plugins/xrefer/core/action_handlers.py:617-638]()

## Configuration Options

XRefer offers extensive configuration options to customize its behavior to suit different analysis workflows and environments. Access the settings dialog through `Edit -> XRefer -> Configure`.

Key configuration categories include:

1. **External Data Sources** - Configure paths to CAPA results and sandbox trace files
2. **LLM API Settings** - Configure Google Gemini API keys and model selection
3. **Exclusion Management** - Configure pattern-based filtering to reduce noise
4. **UI Preferences** - Toggle the dynamic help banner and other UI elements

The configuration dialog allows you to customize these settings and more to optimize XRefer for your specific analysis needs.

```mermaid
classDiagram
    class "XReferSettingsDialog" {
        +tab_widget
        +initialize_ui()
        +save_settings()
    }
    
    class "SettingsTab" {
        +api_key_input
        +model_selection
        +toggle_llm_lookups()
        +save()
    }
    
    class "PathsTab" {
        +capa_path
        +vmray_path
        +cape_path
        +save()
    }
    
    class "ExclusionsTab" {
        +exclusion_list
        +add_exclusion()
        +remove_exclusion()
        +save()
    }
    
    "XReferSettingsDialog" --> "SettingsTab"
    "XReferSettingsDialog" --> "PathsTab"
    "XReferSettingsDialog" --> "ExclusionsTab"
```

Sources: [plugins/xrefer/core/action_handlers.py:757-792](), [docs/usage.md:65-72]()

### Exclusion Management

Exclusions allow you to filter out noise from common artifacts or libraries, helping you focus on more relevant data. XRefer provides several ways to manage exclusions:

- Select and highlight an artifact in the base view, then press `D` to exclude it
- Manage exclusions through `Edit -> Configure -> Exclusions`
- Use wildcards for bulk exclusions (e.g., `std*`, `core*`, `alloc*`)
- Toggle exclusions globally using the `U` shortcut

Exclusions can significantly improve the accuracy of cluster analysis by removing common utility functions and noise.

| Exclusion Type | Example Pattern | Effect |
|----------------|----------------|--------|
| API Calls | `NtAllocate*` | Excludes all NT allocation APIs |
| Library References | `std::*` | Excludes standard library references |
| Strings | `%s %d` | Excludes format string patterns |
| Function Names | `sub_*` | Excludes functions with default naming patterns |

Sources: [docs/usage.md:64-74]()

## Function Labeling

XRefer provides advanced function labeling capabilities that help organize and understand binary code by applying meaningful prefixes to function names based on their cluster membership and role.

### Cluster-Based Function Labeling

After performing cluster analysis, you can apply standardized prefixes to function names using `Edit -> XRefer -> Rename Functions -> Apply cluster analysis prefixes`. This labeling scheme uses the following conventions:

| Prefix | Description |
|--------|-------------|
| \<cluster\>_ | Single-cluster functions using Gemini-suggested prefixes specific to their cluster's role |
| xutil_ | Utility functions that serve multiple clusters (e.g., memory operations, string handling) |
| xint_ | Intermediate nodes that connect functions within or between clusters |
| xunc_ | Functions that don't belong to any cluster |

This labeling scheme makes navigation more intuitive by providing semantic context about each function's role in the overall program.

```mermaid
flowchart TD
    Analysis["Cluster Analysis"] --> ClusterDetection["Identify Function Clusters"]
    ClusterDetection --> LLMProcessing["LLM Cluster Role Analysis"]
    LLMProcessing --> CategoryDetection["Detect Function Categories"]
    
    CategoryDetection --> SingleClusterFuncs["Single-cluster Functions"]
    CategoryDetection --> UtilityFuncs["Utility Functions"]
    CategoryDetection --> IntermediateFuncs["Intermediate Functions"]
    CategoryDetection --> UncategorizedFuncs["Uncategorized Functions"]
    
    SingleClusterFuncs --> ClusterPrefix["Apply <cluster>_ prefix"]
    UtilityFuncs --> UtilPrefix["Apply xutil_ prefix"]
    IntermediateFuncs --> IntPrefix["Apply xint_ prefix"]
    UncategorizedFuncs --> UncPrefix["Apply xunc_ prefix"]
    
    ClusterPrefix --> RenamedFunctions["Renamed Functions"]
    UtilPrefix --> RenamedFunctions
    IntPrefix --> RenamedFunctions
    UncPrefix --> RenamedFunctions
```

Sources: [docs/usage.md:112-121](), [plugins/xrefer/core/action_handlers.py:617-638]()

### Rust Function Renaming

XRefer includes specialized support for renaming Rust functions based on compiler-generated strings present in the binary. This feature is particularly useful for analyzing Rust binaries, which often have complex mangled function names.

To use this feature:
1. Go to `Edit -> XRefer -> Rename Functions -> Rename based on Rust compiler strings`
2. XRefer will identify and rename functions that match Rust compiler patterns

Important notes:
- This functionality is non-destructive, only renaming functions with default `sub_xxxxxxx` names
- It should be run before applying cluster prefixes
- The implementation is toolchain/version independent but covers only a subset of Rust functions

Sources: [docs/usage.md:131-134](), [plugins/xrefer/core/action_handlers.py:575-615]()

## External Tool Integration

XRefer enhances its analysis capabilities by integrating with external tools and data sources, providing richer context for binary analysis.

```mermaid
flowchart LR
    XRefer["XRefer Core"] --> CAPA["CAPA Integration"]
    XRefer --> VMRay["VMRay Sandbox"]
    XRefer --> CAPE["CAPE Sandbox"]
    XRefer --> CustomParsers["Custom Trace Parsers"]
    
    CAPA --> CapaResults["Capability Detection"]
    VMRay --> APITraces["Dynamic API Traces"]
    CAPE --> APITraces
    CustomParsers --> CustomData["Custom Analysis Data"]
    
    CapaResults --> EnhancedAnalysis["Enhanced Binary Analysis"]
    APITraces --> EnhancedAnalysis
    CustomData --> EnhancedAnalysis
    
    EnhancedAnalysis --> ClusterQuality["Improved Cluster Quality"]
    EnhancedAnalysis --> PathAccuracy["More Accurate Path Detection"]
    EnhancedAnalysis --> BehaviorInsights["Better Behavior Understanding"]
```

Sources: [docs/usage.md:9-15](), [README.md:44-46]()

### CAPA Integration

[CAPA](https://github.com/mandiant/capa) is a tool that identifies capabilities in executable files based on patterns. XRefer can import CAPA analysis results to enhance its understanding of binary behaviors:

1. Run CAPA on the target binary and save the JSON output
2. Configure the path to the CAPA results file in XRefer settings
3. XRefer will integrate CAPA capabilities into its analysis

Benefits of CAPA integration:
- Identifies high-level capabilities that might be missed by static analysis
- Improves cluster labeling by providing semantic context about function purposes
- Enhances artifact analysis with capability-based insights

Sources: [docs/usage.md:9-10]()

### Sandbox Integration (VMRay/CAPE)

XRefer can import API traces from dynamic analysis sandboxes to enhance its understanding of runtime behavior:

1. Run the binary in VMRay or CAPE sandbox
2. Export the trace results in JSON format
3. Configure the path to the trace file in XRefer settings
4. XRefer will incorporate API call traces into its analysis

Sandbox integration provides several benefits:
- Resolves indirect call targets that can't be determined through static analysis
- Identifies actual API call sequences during execution
- Reveals dynamically loaded libraries and resources

The trace mode (`T` key) allows you to examine these API calls at different scopes: function-level, full execution path, or complete binary execution.

Sources: [docs/usage.md:9-10](), [docs/usage.md:76-81]()

### Custom Trace Parsers

XRefer supports adding custom trace parsers for integrating specialized dynamic analysis data:

> "You can also write and add your own custom trace parser (for example for TTD traces) to XRefer."

This extensibility allows XRefer to work with various tracing technologies beyond the built-in VMRay and CAPE support.

Sources: [docs/usage.md:9-10]()

## LLM Integration

One of XRefer's most powerful advanced features is its integration with Google's Gemini large language model, which provides natural language descriptions and insights about binary components.

### Configuring Google Gemini API

To use XRefer's LLM features:

1. Obtain a Google Gemini API key
2. Configure the key in XRefer settings (`Edit -> XRefer -> Configure`)
3. Enable LLM lookups
4. Select the LLM model (currently `gemini-1.5-pro` is recommended)

Important notes:
- LLM lookups will make IDA appear to hang temporarily due to the single-threaded nature of IDA Python
- The first few runs will be slower as the local category cache builds up

```mermaid
sequenceDiagram
    participant User as "User"
    participant XRefer as "XRefer Plugin"
    participant GeminiAPI as "Google Gemini API"
    participant LocalCache as "Local Cache"
    
    User->>XRefer: Configure API key
    User->>XRefer: Enable LLM lookups
    User->>XRefer: Run analysis
    
    XRefer->>LocalCache: Check for cached categories
    
    alt Cache hit
        LocalCache->>XRefer: Return cached categories
    else Cache miss
        XRefer->>GeminiAPI: Send artifact data
        GeminiAPI->>XRefer: Return categorization
        XRefer->>LocalCache: Store in cache
    end
    
    XRefer->>User: Display enhanced analysis
```

Sources: [docs/usage.md:9-15](), [README.md:55-57]()

### Artifact Categorization

When LLM lookups are enabled, XRefer uses the Gemini API to categorize artifacts extracted from the binary:

- Strings
- Libraries
- APIs and API calls
- CAPA results

These artifacts are organized into semantic categories such as `File and Path I/O`, `Network I/O`, etc., making it easier to understand program behavior at a glance.

The categorization results are cached locally at `/ida_user_dir/xrefer/xrefer_categories.json` to improve performance for future analyses.

Sources: [docs/usage.md:15](), [plugins/xrefer/core/action_handlers.py:66-104]()

### Cluster Analysis with LLM

XRefer leverages the Gemini API to analyze function clusters and generate natural language descriptions of their purpose and relationships:

1. Functions are grouped into clusters based on shared artifacts and relationships
2. Cluster data is sent to the Gemini API for analysis
3. The LLM provides descriptions of each cluster's purpose and relationships
4. This information is used to label functions and generate the cluster graph

You can initiate or re-run cluster analysis through:
- The plugin menu: `Edit -> XRefer -> (Re-)run Cluster Analysis on all Functions (default)`
- The right-click context menu with the same option

When viewing cluster graphs, pressing `R` toggles between a brief description of the binary and a more detailed report generated by the LLM.

Sources: [docs/usage.md:82-96](), [plugins/xrefer/core/action_handlers.py:122-226]()

## Other Advanced Features

### Peek View

Peek View is an advanced navigation feature that allows you to quickly preview downstream functionality without navigating away from the current function:

1. Enable Peek View from the right-click context menu or via `XRefer -> Enable Peek View`
2. Click on any function name within the disassembly or pseudocode view
3. XRefer will filter its base view to show only artifacts referenced by that function and its children

This feature dramatically speeds up exploration by allowing you to see potential behaviors within nested function calls without having to navigate through each one individually.

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA View"
    participant XRefer as "XRefer View"
    participant Analysis as "Analysis Engine"
    
    User->>XRefer: Enable Peek View
    User->>IDA: Click on function
    IDA->>XRefer: Function clicked event
    XRefer->>Analysis: Request downstream artifacts
    Analysis->>XRefer: Return filtered artifacts
    XRefer->>User: Display filtered view
```

Sources: [docs/usage.md:58-62](), [plugins/xrefer/core/action_handlers.py:24-63]()

### Image Base Synchronization

When a binary is rebased in IDA (changing its load address), XRefer provides functionality to synchronize its internal addresses with IDA's updated image base:

1. Go to `Edit -> XRefer -> Sync Image Base`
2. XRefer will update all stored addresses to match IDA's current image base

This feature ensures that XRefer's analysis remains accurate after rebasing operations.

Sources: [plugins/xrefer/core/action_handlers.py:640-676]()

### Indirect Calls Management

XRefer offers the ability to export information about indirect call sites for further analysis:

1. Go to `Edit -> XRefer -> Dump Indirect Calls`
2. XRefer creates a file named `<idb_path>_indirect_calls.txt` containing all identified indirect call sites

This feature is particularly useful for identifying potential virtual function calls and dynamic dispatch mechanisms that might be missed by static analysis.

Sources: [plugins/xrefer/core/action_handlers.py:679-714]()

## Privacy Considerations

It's important to note that XRefer's LLM-based features send portions of analyzed data to external servers:

> "XRefer's LLM-based features, when enabled, send portions of analyzed data (e.g., APIs, strings, library references, and function relationships) to external servers, such as Google's Gemini API or other configured LLM endpoints."

If you're analyzing sensitive binaries or prefer to avoid sharing data outside your local environment, you can disable all LLM features in the settings to prevent any external communication.

Sources: [README.md:55-57]()

---

