<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 6 Signal Processing · fetched 2026-11-16 -->

# Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/signal_processing/peaks_detection.py](scared/signal_processing/peaks_detection.py)
- [scared/synchronization.py](scared/synchronization.py)
- [tests/signal_processing/test_peaks_detection.py](tests/signal_processing/test_peaks_detection.py)
- [tests/test_synchronization.py](tests/test_synchronization.py)

</details>



## Purpose and Scope

The Signal Processing module provides utilities for analyzing, manipulating, and synchronizing side-channel attack trace data. This module includes functions for peak detection, interval recognition, data extraction around specific points of interest, and trace synchronization. These capabilities are essential for preparing raw signal data for further analysis in side-channel attacks.

## Overview

The Signal Processing functionality in scared is organized into two main components:

```mermaid
graph TD
    subgraph "Signal Processing"
        PeaksDetection["Peaks Detection"]
        Synchronization["Synchronization"]
    end
    
    subgraph "Peaks Detection Functions"
        FindPeaks["find_peaks()"]
        FindWidth["find_width()"]
        Extract["extract_around_indexes()"]
    end
    
    subgraph "Synchronization"
        SynchronizerClass["Synchronizer Class"]
        ErrorHandling["Error Handling"]
    end
    
    PeaksDetection --> FindPeaks
    PeaksDetection --> FindWidth
    PeaksDetection --> Extract
    
    Synchronization --> SynchronizerClass
    Synchronization --> ErrorHandling
```

Sources: [scared/signal_processing/peaks_detection.py:1-184](), [scared/synchronization.py:1-199]()

## Peaks Detection

The Peaks Detection module provides functions for identifying important features in signal data, which is critical for analyzing side-channel attack traces.

### Finding Peaks

The `find_peaks` function detects local maxima in one-dimensional signal data:

```mermaid
graph LR
    SignalData["1D Signal Data"] --> FindPeaks["find_peaks()"]
    FindPeaks --> Parameters["Parameters:
    - min_peak_distance
    - min_peak_height"]
    FindPeaks --> PeaksArray["Array of peak indices"]
```

**Usage Example:**
```python
import numpy as np
from scared.signal_processing import find_peaks

# Sample signal data
data = np.zeros(100)
data[[20, 40, 60]] = 20  # Create peaks at specific positions

# Find peaks with minimum distance of 10 samples and minimum height of 15
peaks = find_peaks(data, min_peak_distance=10, min_peak_height=15)
# Result: array([20, 40, 60])
```

The function first identifies all potential peaks (local maxima) in the data, filters those that meet the minimum height threshold, and then applies a minimum distance constraint to select representative peaks.

Sources: [scared/signal_processing/peaks_detection.py:10-47]()

### Finding Windows/Intervals

The `find_width` function detects intervals (windows) in signal data where values exceed a specified threshold for a minimum width:

```mermaid
graph LR
    SignalData["1D Signal Data"] --> FindWidth["find_width()"]
    
    FindWidth --> Direction["Direction:
    - POSITIVE (humps)
    - NEGATIVE (hollows)"]
    
    FindWidth --> Parameters["Parameters:
    - threshold
    - min_width
    - max_width (optional)
    - delta (optional)"]
    
    FindWidth --> Intervals["Array of intervals [start, end]"]
```

The `Direction` enum provides two options:
- `POSITIVE`: Detects "humps" in the signal (pattern ___|--|___)
- `NEGATIVE`: Detects "hollows" in the signal (pattern ---|__|---)

**Usage Example:**
```python
import numpy as np
from scared.signal_processing import find_width, Direction

# Sample signal data with positive intervals
data = np.zeros(100)
data[15:25] = 1    # First interval
data[50:70] = 1    # Second interval

# Find positive intervals with minimum width of 5
intervals = find_width(data, Direction.POSITIVE, threshold=0.5, min_width=5)
# Result: array([[15, 25], [50, 70]])
```

Sources: [scared/signal_processing/peaks_detection.py:50-117]()

### Extracting Signal Segments

The `extract_around_indexes` function allows extracting segments of signal data around specific points of interest:

```mermaid
graph LR
    SignalData["1D Signal Data"] --> Extract["extract_around_indexes()"]
    
    Extract --> Indexes["Array of indexes"]
    Extract --> Window["Window size:
    - before
    - after"]
    
    Extract --> Mode["ExtractMode:
    - STACK
    - CONCATENATE
    - AVERAGE"]
    
    Extract --> ExtractedData["Extracted data segments"]
```

The `ExtractMode` enum provides three options for handling the extracted segments:
- `STACK`: Returns a 2D array where each row is an extracted segment
- `CONCATENATE`: Returns all segments concatenated into a 1D array
- `AVERAGE`: Returns the average of all extracted segments

**Usage Example:**
```python
import numpy as np
from scared.signal_processing import extract_around_indexes, ExtractMode

# Sample signal data
data = np.random.rand(100)
indexes = np.array([20, 40, 60])  # Points of interest

# Extract 5 samples before and 3 after each index, and stack them
extracted = extract_around_indexes(data, indexes, before=5, after=3, 
                                  mode=ExtractMode.STACK)
# Result: array with shape (3, 9) - 3 segments, each 9 samples long
```

Sources: [scared/signal_processing/peaks_detection.py:120-183]()

## Synchronization

The Synchronization module provides a high-level interface for aligning traces, which is crucial for accurate side-channel analysis.

### Synchronizer Class

The `Synchronizer` class applies a user-defined synchronization function to each trace in a trace set:

```mermaid
graph TD
    subgraph "Synchronizer Class"
        Init["Initialize:
        - input_ths
        - output
        - function"]
        
        Methods["Methods:
        - check()
        - run()
        - report()"]
    end
    
    Input["TraceHeaderSet (Input)"] --> Init
    Init --> Function["Synchronization Function"]
    Init --> Output["Output: File or TraceHeaderSet"]
    
    Function --> TraceObject["trace_object"]
    Function --> Parameters["Additional parameters"]
    
    Methods --> Check["Test on random traces"]
    Methods --> Run["Process all traces"]
    Methods --> Report["Display statistics"]
```

**Synchronization Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant Sync as Synchronizer
    participant Func as Sync Function
    participant Input as Input TraceHeaderSet
    participant Output as Output TraceHeaderSet
    
    User->>Sync: Initialize(input_ths, output, function)
    User->>Sync: check(nb_traces=5)
    Sync->>Input: Get random traces
    
    loop For each test trace
        Sync->>Func: Apply(trace_object)
        Func-->>Sync: Return synchronized data
    end
    
    Sync-->>User: Return test results
    
    User->>Sync: run()
    
    loop For each trace in input_ths
        Sync->>Input: Get next trace
        Sync->>Func: Apply(trace_object)
        Func-->>Sync: Return synchronized data
        Sync->>Output: Write synchronized trace
    end
    
    Sync-->>User: Return output TraceHeaderSet
    User->>Sync: report()
    Sync-->>User: Display statistics
```

**Usage Example:**
```python
import estraces
from scared import Synchronizer

# Load trace set
input_ths = estraces.read_ths_from_ets_file("traces.ets")

# Define synchronization function
def sync_function(trace_object, reference_trace=None):
    # Apply synchronization algorithm
    # ...
    return synchronized_data

# Create and run synchronizer
synchronizer = Synchronizer(
    input_ths=input_ths,
    output="synchronized_traces.ets",
    function=sync_function,
    reference_trace=reference_trace  # Additional parameter passed to sync_function
)

# Test on a few traces first
test_results = synchronizer.check(nb_traces=5)

# Run synchronization on all traces
out_ths = synchronizer.run()

# Display statistics
synchronizer.report()
```

Sources: [scared/synchronization.py:69-199]()

### Error Handling

The Synchronization module provides specific error classes and handling mechanisms:

- `ResynchroError`: Raised within a synchronization function to reject a trace
- `SynchronizerError`: General synchronization error class
- `_ErrorCounter`: Internal class to track consecutive errors and warn when too many occur

```mermaid
graph LR
    SyncFunction["Synchronization Function"] --> Success["Return synchronized data"]
    SyncFunction --> Reject["Raise ResynchroError"]
    
    Reject --> ErrorTracking["_ErrorCounter"]
    ErrorTracking --> Warning["Warn if too many consecutive errors"]
    
    Success --> WriteTrace["Write to output"]
```

The synchronization process maintains counters for both processed traces and successfully synchronized traces, allowing for calculation of the success rate.

Sources: [scared/synchronization.py:31-67]()

## Integration with the Analysis Framework

Signal processing functions are typically used in the early stages of the side-channel analysis workflow:

```mermaid
graph LR
    subgraph "Signal Processing"
        PeaksDetect["Peak Detection"]
        Synchronize["Trace Synchronization"]
    end
    
    subgraph "Analysis Framework"
        Container["Container"]
        Preprocess["Preprocessing"]
        Attack["Attack Class"]
    end
    
    RawTraces["Raw Traces"] --> PeaksDetect
    RawTraces --> Synchronize
    
    PeaksDetect --> SyncFunc["Synchronization Function"]
    SyncFunc --> Synchronize
    
    Synchronize --> Container
    Container --> Preprocess
    Preprocess --> Attack
```

The signal processing capabilities in scared provide powerful tools for preparing raw signal data for side-channel analysis. The peaks detection functions help identify important features in signals, while the synchronization framework enables alignment of traces to improve attack effectiveness.

Sources: [scared/signal_processing/peaks_detection.py:1-184](), [scared/synchronization.py:1-199]()

---

