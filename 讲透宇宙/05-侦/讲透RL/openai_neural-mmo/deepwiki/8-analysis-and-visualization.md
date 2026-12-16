<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 8 Analysis and Visualization · fetched 2026-11-13 -->

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures.py](figures.py)

</details>



This document covers the analysis and visualization tools provided by Neural MMO for processing experiment results and generating insights about agent behavior. The system provides automated data processing pipelines that transform raw simulation logs into statistical summaries and visual plots.

For information about configuring experiments that generate the data analyzed here, see [Experiment Configuration](#2.2). For details about the logging infrastructure that captures the raw data, see [AI and Research Framework](#7).

## Overview

The analysis system processes pickled experiment logs to generate statistical summaries and visualizations of agent behavior across multiple dimensions. The primary entry point is `figures.py`, which provides a complete pipeline from raw log files to publication-ready plots.

```mermaid
graph TD
    subgraph "Data Sources"
        LogFiles["Pickled Log Files<br/>(logs.p)"]
        ExpConfigs["Experiment Configs<br/>(experiments.py)"]
    end
    
    subgraph "Processing Pipeline"
        DataLoader["Data Loading<br/>pickle.load()"]
        BlobProcessor["Blob Processing<br/>mergePops()"]
        StatCalculator["Statistics Calculation<br/>InkWell methods"]
        DataTransformer["Data Transformation<br/>flip(), compress()"]
    end
    
    subgraph "Visualization Generation"
        PlotGenerator["Plot Generation<br/>plot(), plots()"]
        PopAnalysis["Population Analysis<br/>popPlots()"]
        IndividualAnalysis["Individual Analysis<br/>individual()"]
    end
    
    subgraph "Output"
        PNGFiles["PNG Plot Files"]
        SavedPlots["Organized Directory<br/>Structure"]
    end
    
    LogFiles --> DataLoader
    ExpConfigs --> DataLoader
    DataLoader --> BlobProcessor
    BlobProcessor --> StatCalculator
    StatCalculator --> DataTransformer
    DataTransformer --> PlotGenerator
    PlotGenerator --> PopAnalysis
    PopAnalysis --> IndividualAnalysis
    IndividualAnalysis --> PNGFiles
    PNGFiles --> SavedPlots
```

**Data Flow Architecture**

Sources: [figures.py:129-157]()

## Data Processing Components

### Log Data Loading and Organization

The system loads experiment data from pickled log files stored in the `resource/exps/` directory structure. Each experiment produces a `logs.p` file containing serialized agent behavior data.

```mermaid
graph LR
    subgraph "File Structure"
        ResourceDir["resource/exps/"]
        ExpDir["experiment_name/"]
        ModelDir["model/"]
        LogFile["logs.p"]
    end
    
    subgraph "Loading Process"
        FileReader["Pickle File Reader"]
        BlobAccumulator["Blob Accumulator"]
        ErrorHandler["EOFError Handler"]
    end
    
    subgraph "Data Organization"
        BlobList["List of Agent Blobs"]
        GroupMapping["Group ID Mapping"]
        PopulationData["Population Data"]
    end
    
    ResourceDir --> ExpDir
    ExpDir --> ModelDir
    ModelDir --> LogFile
    LogFile --> FileReader
    FileReader --> BlobAccumulator
    BlobAccumulator --> ErrorHandler
    ErrorHandler --> BlobList
    BlobList --> GroupMapping
    GroupMapping --> PopulationData
```

**Log File Processing Pipeline**

The `individual()` function coordinates the processing of experiment data by merging agent logs according to population groupings defined by the `makeAccum()` function.

Sources: [figures.py:98-116](), [figures.py:141-153]()

### Population Aggregation Strategies

The system supports three aggregation strategies for organizing agent data:

| Strategy | Function | Description |
|----------|----------|-------------|
| `pops` | Each agent as separate population | `dict((idx, idx) for idx in range(config.NPOP))` |
| `single` | All agents in one population | `dict((idx, 0) for idx in range(config.NPOP))` |
| `split` | Two-population split | Separate mappings for `NPOP1` and `NPOP2` |

```mermaid
graph TD
    subgraph "Aggregation Strategies"
        makeAccum["makeAccum(config, form)"]
        
        subgraph "Strategy Types"
            Pops["'pops'<br/>Individual Tracking"]
            Single["'single'<br/>Combined Analysis"]
            Split["'split'<br/>Two-Group Comparison"]
        end
        
        subgraph "Output Mappings"
            PopsMap["agent_id -> agent_id"]
            SingleMap["agent_id -> 0"]
            SplitMap["agent_id -> group_id"]
        end
    end
    
    makeAccum --> Pops
    makeAccum --> Single
    makeAccum --> Split
    
    Pops --> PopsMap
    Single --> SingleMap
    Split --> SplitMap
    
    subgraph "Processing Functions"
        mergePops["mergePops(blobs, idMap)"]
        group["group(blobs, idmaps)"]
    end
    
    PopsMap --> mergePops
    SingleMap --> mergePops
    SplitMap --> mergePops
    mergePops --> group
```

**Population Aggregation System**

Sources: [figures.py:118-128](), [figures.py:77-96]()

## Statistics Calculation

### InkWell Integration

The system leverages the `InkWell` logging class to calculate various agent behavior statistics. These methods process lists of agent behavior "blobs" to extract meaningful metrics.

```mermaid
graph LR
    subgraph "InkWell Statistics"
        BlobList["Agent Blob List"]
        
        subgraph "Statistic Categories"
            Counts["InkWell.counts()<br/>Event Frequencies"]
            Unique["InkWell.unique()<br/>Unique Behaviors"]
            Explore["InkWell.explore()<br/>Exploration Metrics"]
            Lifetime["InkWell.lifetime()<br/>Survival Statistics"]
            Reward["InkWell.reward()<br/>Reward Accumulation"]
            Value["InkWell.value()<br/>Value Functions"]
        end
        
        subgraph "Output Structure"
            LogsDict["Aggregated Logs Dictionary"]
        end
    end
    
    BlobList --> Counts
    BlobList --> Unique
    BlobList --> Explore
    BlobList --> Lifetime
    BlobList --> Reward
    BlobList --> Value
    
    Counts --> LogsDict
    Unique --> LogsDict
    Explore --> LogsDict
    Lifetime --> LogsDict
    Reward --> LogsDict
    Value --> LogsDict
```

**Statistics Extraction Pipeline**

The `individual()` function merges these statistics using dictionary unpacking to create comprehensive agent behavior profiles.

Sources: [figures.py:105-113]()

### Data Transformation Functions

#### Data Compression and Filtering

The system provides functions for compressing time-series data and applying smoothing filters:

- `compress(x, split)`: Reduces data density by averaging over windows
- `meanfilter(x, n=1)`: Applies moving average smoothing
- `flip(popLogs)`: Reorganizes data from agent-centric to metric-centric view

```mermaid
graph TD
    subgraph "Data Transformation"
        RawData["Raw Time Series Data"]
        
        subgraph "Compression"
            compress["compress(x, split)"]
            WindowSize["Window Size Calculation<br/>1 + len(x) // 20"]
            MeanAggregation["Mean Aggregation<br/>np.mean(x[idx:(idx+n)])"]
        end
        
        subgraph "Filtering"
            meanfilter["meanfilter(x, n=1)"]
            MovingAverage["Moving Average<br/>Window-based Smoothing"]
        end
        
        subgraph "Reorganization"
            flip["flip(popLogs)"]
            DataRestructure["Agent->Metric to<br/>Metric->Agent"]
        end
        
        subgraph "Output"
            ProcessedData["Processed Data Arrays"]
            ReorganizedData["Reorganized Data Structure"]
        end
    end
    
    RawData --> compress
    RawData --> meanfilter
    
    compress --> WindowSize
    WindowSize --> MeanAggregation
    MeanAggregation --> ProcessedData
    
    meanfilter --> MovingAverage
    MovingAverage --> ProcessedData
    
    RawData --> flip
    flip --> DataRestructure
    DataRestructure --> ReorganizedData
```

**Data Processing Functions**

Sources: [figures.py:37-54](), [figures.py:65-75]()

## Visualization Generation

### Plot Creation Functions

The system provides two main plotting functions for different visualization needs:

#### Single Series Plotting

The `plot()` function creates visualizations for individual data series with color-coded representations.

```mermaid
graph LR
    subgraph "Single Plot Function"
        PlotInput["plot(x, idxs, label, idx, path)"]
        
        subgraph "Styling"
            ColorSelection["Neon.color12()[idx % 12]"]
            DarkTheme["loglib.dark()"]
            ColorNorm["c.norm"]
        end
        
        subgraph "Plotting"
            DataPlot["loglib.plot(x, inds=idxs)"]
            Styling["loglib.godsword()"]
            FileSave["loglib.save(path + label + '.png')"]
        end
        
        subgraph "Cleanup"
            PlotClose["plt.close()"]
        end
    end
    
    PlotInput --> ColorSelection
    ColorSelection --> DarkTheme
    DarkTheme --> ColorNorm
    ColorNorm --> DataPlot
    DataPlot --> Styling
    Styling --> FileSave
    FileSave --> PlotClose
```

**Single Series Plot Generation**

#### Multi-Series Plotting

The `plots()` function handles multiple data series on the same plot, with automatic color cycling and data compression.

Sources: [figures.py:16-35]()

### Population Analysis Workflow

The `popPlots()` function orchestrates the generation of all visualizations for a given experiment:

```mermaid
graph TD
    subgraph "Population Plot Generation"
        popPlots["popPlots(popLogs, path, split)"]
        
        subgraph "Data Processing"
            KeyIteration["Iterate over popLogs.items()"]
            DataCompression["Apply compression/filtering"]
            PlotGeneration["Call plots() for each metric"]
        end
        
        subgraph "File Organization"
            PathConstruction["Construct file paths"]
            DirectoryCreation["Create output directories"]
            FileNaming["Generate descriptive filenames"]
        end
        
        subgraph "Output Management"
            IndexTracking["Track plot indices"]
            ProgressReporting["Print progress messages"]
            FileOutput["Save PNG files"]
        end
    end
    
    popPlots --> KeyIteration
    KeyIteration --> DataCompression
    DataCompression --> PlotGeneration
    
    popPlots --> PathConstruction
    PathConstruction --> DirectoryCreation
    DirectoryCreation --> FileNaming
    
    PlotGeneration --> IndexTracking
    IndexTracking --> ProgressReporting
    ProgressReporting --> FileOutput
```

**Population Analysis Orchestration**

Sources: [figures.py:55-63]()

## Experiment Analysis Workflow

### Main Execution Pipeline

The main execution block processes all configured experiments automatically:

```mermaid
graph TD
    subgraph "Main Execution Flow"
        MainBlock["if __name__ == '__main__'"]
        
        subgraph "Configuration"
            ArgParsing["Command Line Arguments<br/>sys.argv[1]"]
            DirectorySetup["Log Directory Setup<br/>resource/exps/"]
            FilePatterns["File Pattern Definition<br/>/model/logs.p"]
        end
        
        subgraph "Experiment Processing"
            ExpIteration["for name, config in experiments.exps.items()"]
            FileLoading["Load Pickled Data<br/>pickle.load(f)"]
            ErrorHandling["Handle EOFError<br/>for file continuation"]
        end
        
        subgraph "Analysis Generation"
            SplitDetermination["Determine train/test split<br/>config.TEST"]
            AccumGeneration["Generate accumulation map<br/>makeAccum(config)"]
            IndividualAnalysis["Run individual() analysis"]
        end
        
        subgraph "Output and Logging"
            ProgressTracking["Print blob lengths"]
            SuccessLogging["Print success messages"]
            ErrorReporting["Print error messages"]
        end
    end
    
    MainBlock --> ArgParsing
    ArgParsing --> DirectorySetup
    DirectorySetup --> FilePatterns
    
    FilePatterns --> ExpIteration
    ExpIteration --> FileLoading
    FileLoading --> ErrorHandling
    
    ErrorHandling --> SplitDetermination
    SplitDetermination --> AccumGeneration
    AccumGeneration --> IndividualAnalysis
    
    IndividualAnalysis --> ProgressTracking
    ProgressTracking --> SuccessLogging
    SuccessLogging --> ErrorReporting
```

**Complete Analysis Pipeline Execution**

### Directory Structure and Output Organization

The system creates organized directory structures for experiment outputs:

| Directory Level | Purpose | Example |
|----------------|---------|---------|
| `resource/exps/` | Root experiment directory | Base path |
| `experiment_name/` | Individual experiment folder | `law_vs_chaos/` |
| `train/` or `test/` | Training vs testing data | Based on `config.TEST` |
| `*.png` | Generated plot files | `population_0.png` |

Sources: [figures.py:129-157]()

## Integration Points

### Experiment Configuration Integration

The analysis system integrates with the experiment configuration system through the `experiments.exps` dictionary, which provides access to all configured experiments and their parameters.

### Logging System Integration

The system depends on the `InkWell` logging infrastructure from `forge.blade.lib.log` to extract meaningful statistics from raw agent behavior data.

### Color and Styling Integration

The system uses the `Neon` color system from `forge.blade.lib.enums` to provide consistent, readable visualizations across all generated plots.

Sources: [figures.py:1-14]()

---

