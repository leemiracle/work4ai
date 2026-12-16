<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/xrefer · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/usage.md](docs/usage.md)
- [plugins/xrefer/core/view.py](plugins/xrefer/core/view.py)

</details>



This guide provides detailed instructions for using XRefer, an IDA Pro plugin designed to enhance binary analysis through advanced navigation, clustering of related functions, and visualization of execution paths and artifacts. The document covers the core features and workflows of XRefer, explaining how to effectively navigate and analyze binaries using the plugin's interface and capabilities.

For installation instructions, see [Installation](#1.1). For an overview of XRefer's architecture and technical details, see [Architecture](#4).

## Basic Navigation

XRefer provides a context-aware interface that updates based on the function you're currently viewing in IDA Pro. The navigation system is designed to help you quickly understand function relationships and behavior.

### Base View

The base view is the primary interface, showing artifacts (strings, APIs, libraries, and CAPA results) related to the current function. This view updates automatically as you navigate through functions in IDA's disassembly or pseudocode views.

```mermaid
flowchart TD
    subgraph "Base View Components"
        BV["Base View"] --> DXR["Direct XRefs"]
        BV --> IXR["Indirect XRefs"]
        IXR --> IL["Indirect Libraries"]
        IXR --> II["Indirect Imports/APIs"]
        IXR --> IS["Indirect Strings"]
        IXR --> IC["Indirect CAPA Results"]
    end

    subgraph "Navigation Flow"
        BV -- "Press G" --> PG["Path Graphs"]
        BV -- "Press T" --> TV["Trace View"]
        BV -- "Press C" --> CV["Cluster View"]
        BV -- "Press S" --> SV["Search"]
        BV -- "Press X" --> XR["XRef Listing"]
    end
```

Sources: [docs/usage.md:17-37](). [plugins/xrefer/core/view.py:3582-3605]()

### Keyboard Navigation

XRefer uses keyboard shortcuts for efficient navigation between different views and features:

| Key | Function |
|-----|----------|
| G | Toggle path graph view |
| T | Toggle trace view (function/path/full) |
| C | Toggle cluster view (graphs/tables) |
| S | Start search |
| X | Show cross-references for selected item |
| ESC | Go back to previous view |
| ENTER | Return to base view |
| E | Expand/collapse all table items |
| D | Add selected artifacts to exclusions |
| U | Toggle exclusions on/off |
| H | Show help |

For dynamic help during use, enable the help banner in the configuration dialog to see context-sensitive keyboard shortcuts as you navigate.

Sources: [docs/usage.md:25-29](). [plugins/xrefer/core/view.py:783-828]()

### Context-Sensitive Navigation

XRefer's interface changes based on context. Various views offer different insights into the binary:

```mermaid
stateDiagram-v2
    [*] --> BaseView
    
    BaseView --> PathGraph: Press G
    BaseView --> TraceView: Press T
    BaseView --> ClusterView: Press C
    BaseView --> Search: Press S
    BaseView --> XRefListing: Press X
    
    PathGraph --> PinnedPathGraph: Press G again
    PathGraph --> SimplifiedGraph: Press S
    
    TraceView --> TracePathScope: Press T again
    TracePathScope --> TraceFullScope: Press T again
    
    ClusterView --> ClusterGraph: Press C again
    
    state --> BaseView: Press Enter/ESC
```

The base view serves as your "home" to which you can always return by pressing `ENTER`. Use `ESC` to navigate back through your view history.

Sources: [docs/usage.md:38-45](). [plugins/xrefer/core/view.py:3524-3538]()

## Analyzing Binaries

### Starting an Analysis

To begin analyzing a binary:

1. Open your binary in IDA Pro
2. Go to `Edit -> XRefer -> Configure` to set up analysis options
3. Go to `Edit -> XRefer -> Run Analysis` and choose:
   - **Default Entrypoint**: Best for standard executables
   - **Custom Entrypoint**: Better for DLLs/libraries where you want to analyze specific exports

After analysis completes, XRefer will navigate to the analyzed entry point and display the base view.

```mermaid
flowchart LR
    Start[Open Binary in IDA] --> Config["Configure XRefer\n(Edit → XRefer → Configure)"]
    Config --> SelectAnalysis["Run Analysis\n(Edit → XRefer → Run Analysis)"]
    SelectAnalysis --> DefaultEP["Default Entrypoint\n(For EXEs)"]
    SelectAnalysis --> CustomEP["Custom Entrypoint\n(For DLLs)"]
    DefaultEP --> Analysis["Analysis Process"]
    CustomEP --> Analysis
    Analysis --> Results["Base View with\nAnalysis Results"]
```

Sources: [docs/usage.md:3-15](). [README.md:34-46]()

### Configuring External Data

XRefer can incorporate external data to enhance analysis:

- **CAPA Results**: Capability analysis results in JSON format
- **Sandbox Traces**: API call traces from VMRay or CAPE sandbox
- **LLM Integration**: Google Gemini model for enhanced cluster analysis (requires API key)

These data sources are optional but can significantly improve analysis results. Configure them in the settings dialog before running analysis.

Sources: [docs/usage.md:5-9](). [README.md:34-46]()

## Working with Function Context and Artifacts

### Direct and Indirect References

XRefer displays both direct and indirect references for the current function:

- **Direct References**: Artifacts directly used by the current function
- **Indirect References**: Artifacts used by any function called from the current function (downstream functionality)

Double-click on addresses to jump to reference locations. For indirect references, this jumps to function calls that eventually lead to the artifact.

Sources: [docs/usage.md:32-37](). [plugins/xrefer/core/view.py:3540-3605]()

### Expanding and Collapsing Tables

Tables in the base view can be expanded or collapsed to focus on relevant information:

- Click on `[+]` or `[-]` symbols to expand/collapse tables
- Click on arrows (`→`) before API artifacts to expand their corresponding API calls
- Press `E` to expand or collapse all items in the current table

```mermaid
flowchart TD
    BaseView[Base View Tables] --> DirectXrefs["DIRECT XREFS\n(always visible)"]
    BaseView --> IndirectXrefs["INDIRECT XREFS\n(collapsible sections)"]
    
    IndirectXrefs --> LibXrefs["INDIRECT LIBRARY XREFS"]
    IndirectXrefs --> APIXrefs["INDIRECT API XREFS"]
    IndirectXrefs --> StringXrefs["INDIRECT STRING XREFS"]
    IndirectXrefs --> CapaXrefs["INDIRECT CAPA XREFS"]
    
    APIXrefs --> |"Click →"| APIDetails["API call details\n(arguments, return values)"]
```

Sources: [docs/usage.md:32-37](). [plugins/xrefer/core/view.py:3605-3624]()

### Global Search

To quickly find specific artifacts across all categories:

1. From the base view, press `S` to enter search mode
2. Type your search term
3. Press `ESC` to exit search mode and return to base view

The search results will highlight matching artifacts across all categories in real-time as you type.

Sources: [docs/usage.md:38-45](). [plugins/xrefer/core/view.py:775-796]()

## Path Graphs

Path graphs visualize execution paths between entry points and artifacts, helping you understand how functions relate to each other.

### Generating Path Graphs

To generate a path graph:

1. In base view, select an artifact (API, string, etc.)
2. Press `G` to generate a path graph
3. The graph will show all simple execution paths to that particular artifact

```mermaid
flowchart TD
    EP["EntryPoint\n0xAddress"] --> F1["Function_1\n0xAddress"]
    EP --> F2["Function_2\n0xAddress"]
    F1 --> F3["Function_3\n0xAddress"]
    F2 --> F4["Function_4\n0xAddress"]
    F3 --> TargetArtifact["Target Artifact\n(API, String, etc.)"]
    F4 --> TargetArtifact
```

Sources: [docs/usage.md:47-50](). [plugins/xrefer/core/view.py:3956-4086]()

### Navigating in Graph View

Path graphs offer several navigation options:

- **Hover** over function addresses to see tooltips with function information
- **Double-click** on a function to navigate to it
- Press `G` again to pin the graph (keeps it visible during navigation)
- Press `S` to toggle between normal and simplified views (simplified removes intermediate nodes)
- The current function is highlighted in the graph if it's part of the displayed paths

Sources: [docs/usage.md:47-50](). [plugins/xrefer/core/view.py:3956-4086]()

## API Tracing

XRefer provides API trace visualization to help understand the system interactions made by the binary.

### Trace View Modes

Access trace views by pressing `T` from the base view. Press `T` repeatedly to cycle through three scope modes:

1. **Function Scope**: Shows API calls made directly by the current function
2. **Path Scope**: Shows all API calls that occur downstream from the current function
3. **Full Scope**: Shows the complete trace for the entire binary

```mermaid
flowchart LR
    FunctionScope["Function Scope\n(Direct calls only)"] --> |"Press T"| PathScope["Path Scope\n(All downstream calls)"]
    PathScope --> |"Press T"| FullScope["Full Scope\n(All binary calls)"]
    FullScope --> |"Press T"| FunctionScope
```

Sources: [docs/usage.md:78-80](). [plugins/xrefer/core/view.py:1205-1226]()

### Reading API Call Information

API calls in trace view are displayed with:
- API name and module
- Call count (showing frequency of usage)
- For expanded API details: arguments, return values, and call addresses

API calls can be filtered using the exclusions system (toggle with `U`) to focus on relevant APIs.

Sources: [docs/usage.md:78-80](). [plugins/xrefer/core/view.py:3445-3513]()

## Cluster Analysis

Cluster analysis groups related functions to help identify functional components within the binary.

### Running Cluster Analysis

Cluster analysis runs automatically during initial analysis if an LLM API key is configured. You can re-run it via:
- `Edit -> XRefer -> (Re-)run Cluster Analysis on all Functions` (default)
- `Right-click -> XRefer -> (Re-)run Cluster Analysis on all Functions` (context menu)

### Understanding Cluster Views

Access cluster views by pressing `C` from the base view. Press `C` repeatedly to toggle between:

1. **Cluster Relationship Graph**: Shows how clusters relate to each other
2. **Linear Clusters View**: Lists all clusters with their functions in a table format

```mermaid
flowchart TD
    subgraph "Cluster System"
        ClusterRelationship["Cluster Relationship Graph"] --- Cluster1["Cluster 1\nFile Operations"]
        ClusterRelationship --- Cluster2["Cluster 2\nNetwork Operations"]
        ClusterRelationship --- Cluster3["Cluster 3\nCryptography"]
        
        Cluster1 --- Function1_1["sub_10001000"]
        Cluster1 --- Function1_2["sub_10001100"]
        Cluster2 --- Function2_1["sub_10002000"]
        Cluster2 --- Function2_2["sub_10002100"]
        Cluster3 --- Function3_1["sub_10003000"]
        Cluster3 --- Function3_2["sub_10003100"]
    end
```

Sources: [docs/usage.md:82-103](). [plugins/xrefer/core/view.py:2169-2307]()

### Navigating Clusters

When viewing clusters:
- Click on any cluster ID to browse into that cluster
- Double-click on any function to navigate to it
- Press `G` to pin the cluster graph view
- Press `J` to toggle cluster sync (automatically shows the cluster for the current function)
- Press `R` to toggle between brief and detailed descriptions
- Press `ESC` to go back to the cluster relationship graph

Sources: [docs/usage.md:95-102](). [plugins/xrefer/core/view.py:2583-2988]()

### Function Labeling

After cluster analysis, you can apply prefix labels to functions based on their cluster membership:

- Go to `Edit -> XRefer -> Rename Functions -> Apply cluster analysis prefixes`

This uses the following labeling convention:

| Prefix | Description |
|--------|-------------|
| \<cluster\>_ | Functions belonging to a single cluster (uses cluster-specific prefixes) |
| xutil_ | Utility functions serving multiple clusters |
| xint_ | Intermediate nodes connecting functions within or between clusters |
| xunc_ | Functions not belonging to any cluster |

Sources: [docs/usage.md:112-121](). [plugins/xrefer/core/view.py:4087-4128]()

## Managing Exclusions

Exclusions help reduce noise by filtering out common or uninteresting artifacts.

### Adding Exclusions

Add exclusions in several ways:
1. In base view, select artifacts and press `D` to exclude them
2. Manage exclusions via `Edit -> XRefer -> Configure -> Exclusions`
3. Use wildcards in the exclusions configuration to add bulk exclusions

```mermaid
flowchart TD
    Exclusions["Exclusions System"] --> APIs["API Exclusions\n(e.g., memory functions)"]
    Exclusions --> Strings["String Exclusions\n(e.g., common strings)"]
    Exclusions --> Libraries["Library Exclusions\n(e.g., standard libraries)"]
    Exclusions --> CAPA["CAPA Exclusions\n(e.g., common capabilities)"]
    
    APIs --> Filtering["Filtering\n(applied to all views)"]
    Strings --> Filtering
    Libraries --> Filtering
    CAPA --> Filtering
    
    Filtering --> |"Toggle with U key"| Views["• Base View\n• Path Graphs\n• Trace View\n• Clusters"]
```

Source: [docs/usage.md:64-74](). [plugins/xrefer/core/view.py:1228-1257]()

### Managing Exclusion Rules

The exclusions dialog allows you to:
- Enable/disable exclusions globally
- Add/remove specific exclusion patterns
- Use wildcards for pattern matching (e.g., `std*` to exclude all standard library functions)

You can quickly toggle exclusions on/off by pressing `U` in the base view.

Source: [docs/usage.md:64-74](). [plugins/xrefer/core/view.py:1370-1423]()

## Advanced Features

### Peek View

Peek View allows you to quickly preview downstream artifacts for functions without navigating to them:

1. Enable Peek View from the right-click context menu (`Right-click -> XRefer -> Enable Peek View`)
2. Click on any function name in disassembly or pseudocode
3. The base view will filter to show only artifacts related to that function's execution path

This feature helps you quickly identify interesting functions without having to navigate through each one individually.

Source: [docs/usage.md:58-62](). [plugins/xrefer/core/view.py:345-347]()

### Cross-Reference Navigation

Press `X` on any artifact to view all its cross-references. This works for all artifact types, including:
- APIs and library functions
- Strings and constants
- CAPA results
- Dynamically resolved functions from trace files

This provides similar functionality to IDA's native `X` key but works with additional artifact types that IDA doesn't track natively.

Source: [docs/usage.md:52-56](). [plugins/xrefer/core/view.py:1260-1282]()

### Function Renaming

XRefer supports function renaming directly from its interface:
1. Select a function address in any view
2. Press `N` to rename the function
3. Enter the new name in the dialog

For Rust binaries, XRefer also provides limited automatic function renaming via `Edit -> XRefer -> Rename Functions -> Rename based on Rust compiler strings`.

Source: [docs/usage.md:131-138](). [plugins/xrefer/core/view.py:1086-1143]()

## Integration with External Tools

XRefer can integrate with several external tools to enhance analysis:

### CAPA Integration

[CAPA](https://github.com/mandiant/capa) identifies capabilities in binaries, which XRefer incorporates into its analysis:
1. Run CAPA on your binary to generate a JSON results file
2. Configure the path to the CAPA results in XRefer settings
3. CAPA results will appear as artifacts in the base view and can be used in cluster analysis

### Dynamic Analysis Integration

XRefer can import API traces from sandboxes:
1. Run the binary in VMRay or CAPE sandbox
2. Configure the path to the trace file in XRefer settings
3. API calls will be available in trace view and incorporated into artifacts

### LLM Integration (Google Gemini)

XRefer uses Google's Gemini model to enhance cluster analysis:
1. Configure your Gemini API key in XRefer settings
2. When running cluster analysis, XRefer will use the LLM to:
   - Generate cluster descriptions
   - Create meaningful function labels
   - Provide relationships between clusters

```mermaid
flowchart TD
    subgraph "XRefer Integrations"
        XRefer["XReferPlugin"] --> CAPA["CAPA Results\n(Capabilities)"]
        XRefer --> Sandbox["Sandbox Traces\n(VMRay/CAPE)"]
        XRefer --> Gemini["Google Gemini API\n(Cluster Analysis)"]
        
        CAPA --> Analysis["Integrated Analysis"]
        Sandbox --> Analysis
        Gemini --> Analysis
        
        Analysis --> BaseView["Base View"]
        Analysis --> ClusterView["Cluster View"]
        Analysis --> TraceView["Trace View"]
    end
```

Source: [docs/usage.md:5-15](). [README.md:34-46]()

## Troubleshooting and Tips

### Performance Considerations

- **Analysis Speed**: Initial analysis may be slow, especially with LLM features enabled. IDA will appear to hang during LLM lookups due to Python's single-threaded nature.
- **Cache**: XRefer caches artifact categories at `/ida_user_dir/xrefer/xrefer_categories.json`. First runs are slower, but subsequent analyses become faster as the cache builds up.
- **Memory Usage**: For large binaries, consider using exclusions to reduce the amount of data processed.

### Common Issues

- **Path Analysis Performance**: For DLLs, if you choose a function that has few execution paths, the path analysis may be slower as XRefer attempts to find nonexistent paths.
- **LLM Reliability**: Results from Gemini may vary in quality. If cluster analysis results seem inaccurate, you can re-run the analysis via the right-click menu.

Source: [docs/usage.md:11-15](). [README.md:55-57]()

### Optimizing Cluster Analysis

For more focused cluster analysis:
- Add common library functions to exclusions (e.g., memory management, string handling)
- Use exclusions to filter out noise before running cluster analysis
- For overview analysis, use more exclusions; for in-depth analysis, use fewer exclusions

Source: [docs/usage.md:123-127]()

---

This user guide covers the essential features and workflows of XRefer. For more advanced functionality and technical details, refer to the [Advanced Features](#3) and [Architecture](#4) sections.

---

