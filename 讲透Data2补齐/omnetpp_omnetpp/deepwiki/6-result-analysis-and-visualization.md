<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 6 Result Analysis and Visualization · fetched 2026-11-22 -->

# Result Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/src/manual/appendix-chart-api.tex](doc/src/manual/appendix-chart-api.tex)
- [doc/src/manual/tools/extract_chart_api.py](doc/src/manual/tools/extract_chart_api.py)
- [python/omnetpp/scave/_version.py](python/omnetpp/scave/_version.py)
- [python/omnetpp/scave/analysis.py](python/omnetpp/scave/analysis.py)
- [python/omnetpp/scave/chart.py](python/omnetpp/scave/chart.py)
- [python/omnetpp/scave/charttemplate.py](python/omnetpp/scave/charttemplate.py)
- [python/omnetpp/scave/ideplot.py](python/omnetpp/scave/ideplot.py)
- [python/omnetpp/scave/impl/chart_charttool.py](python/omnetpp/scave/impl/chart_charttool.py)
- [python/omnetpp/scave/impl/ideplot_matplotlib.py](python/omnetpp/scave/impl/ideplot_matplotlib.py)
- [python/omnetpp/scave/plot.py](python/omnetpp/scave/plot.py)
- [python/omnetpp/scave/results.py](python/omnetpp/scave/results.py)
- [python/omnetpp/scave/utils.py](python/omnetpp/scave/utils.py)
- [python/omnetpp/scave/vectorops.py](python/omnetpp/scave/vectorops.py)
- [python/requirements.txt](python/requirements.txt)
- [src/scave/omnetppresultfileloader.cc](src/scave/omnetppresultfileloader.cc)
- [src/scave/omnetppresultfileloader.h](src/scave/omnetppresultfileloader.h)
- [src/scave/opp_scavetool.cc](src/scave/opp_scavetool.cc)
- [src/scave/resultfilemanager.cc](src/scave/resultfilemanager.cc)
- [src/scave/resultfilemanager.h](src/scave/resultfilemanager.h)
- [src/scave/sqliteresultfileloader.cc](src/scave/sqliteresultfileloader.cc)
- [src/scave/sqliteresultfileloader.h](src/scave/sqliteresultfileloader.h)
- [src/utils/opp_charttool](src/utils/opp_charttool)
- [test/scave/analysis/anf_from_templates.py](test/scave/analysis/anf_from_templates.py)
- [test/scave/analysis/runtest](test/scave/analysis/runtest)
- [test/scave/charttemplates/generate_test.py](test/scave/charttemplates/generate_test.py)
- [test/scave/charttemplates/runtest](test/scave/charttemplates/runtest)
- [test/scave/charttemplates/testlib.py](test/scave/charttemplates/testlib.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/chart.py)
- [ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py](ui/org.omnetpp.scave.pychart/python/omnetpp/scave/impl_ide/results.py)
- [ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java](ui/org.omnetpp.scave.pychart/src/org/omnetpp/scave/pychart/IChartProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/assist/LegendFormatStringContentProposalProvider.java)
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java](ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/ChartProvider.java)

</details>



This page documents the multi-layered system for collecting, storing, querying, and visualizing simulation results in OMNeT++. The system spans result file formats, C++ libraries for file management, Eclipse-based IDE tools, Python APIs for scripting, and command-line utilities for batch processing.

For information about how simulation results are recorded during execution, see [Core Simulation Framework](#2). For details on the Eclipse IDE environment, see [User Interfaces](#4). For development workflows including result analysis, see [Development and API Guide](#7).

## System Overview

The result analysis system processes output files produced by simulations (.vec for time series data, .sca for summary statistics, or SQLite databases) and makes them available for browsing, querying, filtering, and visualization. The architecture consists of several integrated layers:

### Analysis Subsystem Architecture
```mermaid
graph TB
    subgraph "Result Files"
        VEC[".vec files"]
        SCA[".sca files"]
SQLITE[".sqlite files"]
        VCI[".vci Index"]
    end

    subgraph "C++ Scave Library"
        RFM["ResultFileManager"]
        IDLIST["IDList"]
        BINDINGS["scave_bindings"]
    end

    subgraph "Java/IDE Layer [ui/org.omnetpp.scave]"
        SCAVEEDITOR["ScaveEditor"]
        DATATABLE["DataTable"]
        PICKLER["ResultsPickler"]
    end

    subgraph "Python Analysis [python/omnetpp/scave]"
        RESULTSAPI["results.py"]
        UTILS["utils.py"]
        VECTOROPS["vectorops.py"]
        ANALYSIS["analysis.py"]
    end

    subgraph "Batch Tools"
        SCAVETOOL["opp_scavetool"]
        CHARTTOOL["opp_charttool"]
    end

    VEC --> RFM
    SCA --> RFM
    SQLITE --> RFM

    RFM -.->|SWIG| BINDINGS
    BINDINGS --> RESULTSAPI

    SCAVEEDITOR --> DATATABLE
    SCAVEEDITOR --> PICKLER
    PICKLER -.->|Shared Memory| RESULTSAPI

    RESULTSAPI --> UTILS
    RESULTSAPI --> VECTOROPS

    CHARTTOOL --> ANALYSIS
    ANALYSIS --> RESULTSAPI
    SCAVETOOL --> RFM
```

**Sources:**
- [python/omnetpp/scave/utils.py:1-30]()
- [python/omnetpp/scave/analysis.py:1-20]()
- [src/utils/opp_charttool:1-24]()
- [src/scave/resultfilemanager.h:102-126]()

## Result File Management (C++ Backend)

The core result processing functionality is implemented in the C++ Scave library. The `ResultFileManager` [src/scave/resultfilemanager.h:102]() is the central class for loading and managing result files. It maintains a pool of `ResultFile`, `Run`, and `FileRun` objects to represent the simulation metadata and data pointers.

### IDList and Result Identification
The system uses a 64-bit `ID` to uniquely identify result items within a `ResultFileManager`. The `IDList` class [src/scave/idlist.cc:42]() provides efficient container operations (union, intersect, filter) for these IDs. The ID bitmasking allows quick access to the item type (Scalar, Vector, etc.) and its position within the internal data structures [src/scave/resultfilemanager.h:165-181]().

### Result Data Entities
```mermaid
graph TB
    subgraph "ResultFileManager Entities"
        RFM["ResultFileManager"]
        IDL["IDList"]
        RI["ResultItem"]
    end

    subgraph "Specific Results [src/scave/resultitems.h]"
        SR["ScalarResult"]
        VR["VectorResult"]
        HR["HistogramResult"]
        PR["ParameterResult"]
    end

    subgraph "Data Loading [src/scave/]"
        ORFL["OmnetppResultFileLoader"]
        SRFL["SqliteResultFileLoader"]
        VFI["VectorFileIndexer"]
    end

    RFM --> RI
    RI --> SR
    RI --> VR
    RI --> HR
    RI --> PR
    IDL --> RI
    ORFL --> RFM
    SRFL --> RFM
    VFI --> RFM
```

For details, see [Result File Management (C++ Backend)](#6.1).

**Sources:**
- [src/scave/resultfilemanager.cc:76-108]()
- [src/scave/idlist.cc:42-100]()
- [src/scave/resultfilemanager.h:161-186]()

## ScaveEditor: Eclipse-based Analysis IDE

The Eclipse-based Analysis Tool provides interactive result browsing and visual chart management.

### Data Browsing
The `DataTable` class [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:84]() is a high-performance virtual table capable of displaying millions of result items. It supports various `ColumnRole` types such as Module, Name, Value, and statistical fields (Mean, StdDev, etc.) [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:102-130]().

### IDE-Python Integration
To enable Python-based analysis within the IDE, the system uses:
- **ResultsPickler**: Serializes C++ result metadata for consumption by Python [ui/org.omnetpp.ide.nativelibs/resultspickler.h:20]().
- **ShmManager**: Manages shared memory buffers for efficient transfer of large vector data [ui/org.omnetpp.ide.nativelibs/shmmanager.h:25]().

For details, see [ScaveEditor: Eclipse-based Analysis IDE](#6.2).

**Sources:**
- [ui/org.omnetpp.scave/src/org/omnetpp/scave/editors/datatable/DataTable.java:84-150]()
- [ui/org.omnetpp.ide.nativelibs/scave.i:36-37]()

## Python Analysis Tools (opp_charttool)

The system provides a bridge between the simulation results and the Python data science ecosystem (Pandas, Matplotlib, NumPy).

### Python API (omnetpp.scave)
The `omnetpp.scave` package provides several key modules:
- `results.py`: Provides access to simulation results as Pandas DataFrames [python/omnetpp/scave/results.py:1-4](). It supports both stateful (IDE-managed) and stateless (manual `read_result_files`) modes [python/omnetpp/scave/results.py:9-36]().
- `vectorops.py`: Implements transformations for output vectors, such as `aggregate()`, `merge()`, and `mean()` [python/omnetpp/scave/vectorops.py:1-30]().
- `analysis.py`: Handles the `.anf` file XML structure and chart execution lifecycle [python/omnetpp/scave/analysis.py:1-6]().

### Command-line Tool: opp_charttool
`opp_charttool` [src/utils/opp_charttool:1-5]() is a CLI utility to process `.anf` files. It supports:
- `info`: Lists inputs and charts in an analysis file [src/utils/opp_charttool:47]().
- `run`: Executes chart scripts and displays them using Matplotlib [src/utils/opp_charttool:55]().
- `imageexport` / `dataexport`: Batch exports charts to various formats (SVG, PNG, CSV) [src/utils/opp_charttool:58-67]().

For details, see [Python Analysis Tools (opp_charttool)](#6.3).

**Sources:**
- [python/omnetpp/scave/results.py:1-50]()
- [python/omnetpp/scave/vectorops.py:149-160]()
- [src/utils/opp_charttool:26-75]()

## Chart Types and Export Workflow

Charts in OMNeT++ are primarily Python scripts that generate plots.

### Workflow and Visualization
The system supports two plotting paths:
1. **Native Plots**: Rendered using Eclipse/SWT widgets (Line, Bar, Histogram) for high performance.
2. **Matplotlib Plots**: Flexible plotting using the standard Matplotlib library.

The `omnetpp.scave.utils` module provides mandatory lifecycle functions for chart scripts:
- `preconfigure_plot()` / `postconfigure_plot()`: Applies IDE visual settings [python/omnetpp/scave/utils.py:10-12]().
- `export_image_if_needed()` / `export_data_if_needed()`: Hooks for the automated export workflow [python/omnetpp/scave/utils.py:14-16]().

### Analysis Pipeline
| Component | Responsibility |
| :--- | :--- |
| **Filter Expressions** | Selecting data using patterns like `module =~ "**.host*" AND name =~ "pkSent*"` [python/omnetpp/scave/results.py:50-85](). |
| **Raw DataFrame** | Intermediate Pandas format containing `runID`, `type`, `module`, `name`, and data arrays [python/omnetpp/scave/results.py:88-123](). |
| **Vector Operations** | Decorator-based registry (`@vector_operation`) for custom data processing [python/omnetpp/scave/vectorops.py:103-123](). |

For details, see [Chart Types and Export Workflow](#6.4).

**Sources:**
- [python/omnetpp/scave/utils.py:1-17]()
- [python/omnetpp/scave/results.py:50-123]()
- [python/omnetpp/scave/vectorops.py:103-134]()

---

