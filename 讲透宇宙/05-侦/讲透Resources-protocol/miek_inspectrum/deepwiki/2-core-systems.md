<!-- source: DeepWiki mcp.deepwiki.com · repo miek/inspectrum · page 2 Core Systems · fetched 2026-11-16 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshot.jpg](screenshot.jpg)
- [src/inputsource.cpp](src/inputsource.cpp)
- [src/inputsource.h](src/inputsource.h)
- [src/samplesource.h](src/samplesource.h)
- [src/spectrogramplot.cpp](src/spectrogramplot.cpp)

</details>



This document covers the main functional systems that comprise inspectrum's signal processing and visualization capabilities. These systems form the foundation for loading, processing, and displaying SDR signal data.

For information about the user interface components and controls, see [User Interface](#2.3). For details about the build system and development workflow, see [Development and Build](#3).

## System Architecture Overview

Inspectrum's core architecture is organized into distinct layers that handle data input, processing, and visualization. The following diagram shows the relationships between the primary systems:

**Core System Architecture**

```mermaid
graph TD
    subgraph "Data Input Layer"
        IS["InputSource"] 
        SA["SampleAdapter[]"]
        SF["SigMF Parser"]
    end
    
    subgraph "Processing Layer" 
        ASS["AbstractSampleSource"]
        SS["SampleSource<T>"]
        SB["SampleBuffer"]
    end
    
    subgraph "Visualization Layer"
        SP["SpectrogramPlot"]
        TP["TracePlot"] 
        FFT["FFT Processing"]
        TC["TileCache"]
    end
    
    IS --> SA
    SA --> SS
    SF --> IS
    SS --> ASS
    ASS --> SP
    ASS --> TP
    SP --> FFT
    FFT --> TC
    TC --> SP
    
    classDef primary fill:#e1f5fe
    classDef secondary fill:#f3e5f5
    classDef processing fill:#e8f5e8
    
    class IS,SP primary
    class SA,SF,ASS secondary
    class SS,SB,FFT,TC processing
```

Sources: [src/inputsource.h:34-65](), [src/samplesource.h:44-62](), [src/spectrogramplot.cpp:36-53]()

## Data Input and File Handling

The `InputSource` class serves as the primary entry point for all signal data, handling file format detection, memory mapping, and sample conversion. This system supports over 15 different file formats commonly used in SDR applications.

**InputSource System Components**

```mermaid
graph TD
    subgraph "File Format Detection"
        FD["openFile()"]
        ED["Extension Detection"]
        SF["SigMF Detection"]
    end
    
    subgraph "Sample Adapters"
        CF32["ComplexF32SampleAdapter"]
        CS16["ComplexS16SampleAdapter"] 
        CU8["ComplexU8SampleAdapter"]
        RF32["RealF32SampleAdapter"]
        OTHER["... 8 other adapters"]
    end
    
    subgraph "Memory Management"
        MM["Memory Mapping"]
        FILE["QFile"]
        MMAP["mmapData"]
    end
    
    subgraph "Metadata Processing"
        SIGMF["readMetaData()"]
        JSON["QJsonDocument"]
        ANN["Annotation Parsing"]
    end
    
    FD --> ED
    FD --> SF
    ED --> CF32
    ED --> CS16
    ED --> CU8
    ED --> RF32
    ED --> OTHER
    SF --> SIGMF
    SIGMF --> JSON
    JSON --> ANN
    FD --> MM
    MM --> FILE
    MM --> MMAP
```

Sources: [src/inputsource.cpp:356-451](), [src/inputsource.cpp:244-354](), [src/inputsource.h:27-32]()

### File Format Support

The system uses a polymorphic `SampleAdapter` pattern to handle different data formats. Each adapter converts its specific format to the internal `std::complex<float>` representation:

| Format | Adapter Class | Sample Size | Conversion |
|--------|---------------|-------------|------------|
| `*.cf32`, `*.fc32` | `ComplexF32SampleAdapter` | 8 bytes | Direct copy |
| `*.cs16`, `*.sc16` | `ComplexS16SampleAdapter` | 4 bytes | Scale by 1/32768 |
| `*.cu8`, `*.uc8` | `ComplexU8SampleAdapter` | 2 bytes | Unsigned to signed, scale by 1/128 |
| `*.f32` | `RealF32SampleAdapter` | 4 bytes | Real → Complex(real, 0) |
| SigMF | Variable | Variable | Based on metadata `core:datatype` |

Sources: [src/inputsource.cpp:43-220](), [README.md:42-59]()

### Memory Mapping Strategy

The `InputSource` uses memory mapping to efficiently handle large files (100GB+) without loading entire datasets into RAM:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant IS as "InputSource" 
    participant QF as "QFile"
    participant OS as "OS Memory Manager"
    
    App->>IS: openFile(filename)
    IS->>QF: open(ReadOnly)
    QF->>OS: open system call
    IS->>QF: map(0, fileSize)
    QF->>OS: mmap system call
    OS-->>IS: mmapData pointer
    IS->>IS: sampleCount = fileSize / sampleSize
    App->>IS: getSamples(start, length)
    IS->>IS: sampleAdapter.copyRange(mmapData, ...)
```

Sources: [src/inputsource.cpp:433-451](), [src/inputsource.cpp:464-482]()

## Signal Visualization System

The `SpectrogramPlot` class implements the primary visualization engine, providing real-time spectrogram rendering with FFT processing and interactive features.

**SpectrogramPlot Architecture**

```mermaid
graph TD
    subgraph "FFT Processing Pipeline"
        GL["getLine()"]
        FFT_PROC["fft->process()"]
        WIN["Window Function"]
        POW["Power Calculation"]
    end
    
    subgraph "Caching System"
        FTC["fftCache"]
        PXC["pixmapCache"] 
        TCK["TileCacheKey"]
        TILE["getFFTTile()"]
    end
    
    subgraph "Rendering Pipeline"
        CM["colormap[256]"]
        IMG["QImage"]
        PXM["QPixmap"]
        PAINT["paintMid()"]
    end
    
    subgraph "Interactive Features"
        TUN["Tuner"]
        SCALE["Frequency Scale"]
        ANN["Annotations"]
    end
    
    GL --> WIN
    WIN --> FFT_PROC
    FFT_PROC --> POW
    POW --> FTC
    FTC --> TILE
    TILE --> PXC
    PXC --> CM
    CM --> IMG
    IMG --> PXM
    PXM --> PAINT
    
    PAINT --> TUN
    PAINT --> SCALE
    PAINT --> ANN
```

Sources: [src/spectrogramplot.cpp:287-323](), [src/spectrogramplot.cpp:245-268](), [src/spectrogramplot.cpp:223-243]()

### Tile-Based Caching System

The spectrogram uses a sophisticated tile-based caching approach for performance optimization:

```mermaid
graph LR
    subgraph "Cache Hierarchy"
        L1["FFT Cache<br/>float[tileSize]"]
        L2["Pixmap Cache<br/>QPixmap tiles"]
    end
    
    subgraph "Cache Keys"
        TCK["TileCacheKey<br/>fftSize + zoomLevel + sample"]
    end
    
    subgraph "Tile Generation"
        FFTILE["getFFTTile()"]
        PXTILE["getPixmapTile()"]
    end
    
    TCK --> L1
    TCK --> L2
    L1 --> FFTILE
    L2 --> PXTILE
    FFTILE --> L1
    PXTILE --> L2
```

Key parameters:
- `tileSize = 65536` (constant)
- `linesPerTile() = tileSize / fftSize`
- Cache keys combine FFT size, zoom level, and sample position

Sources: [src/spectrogramplot.cpp:270-286](), [src/spectrogramplot.cpp:245-268](), [src/spectrogramplot.cpp:445-448]()

### FFT Processing Pipeline

Each spectrogram line undergoes the following processing steps:

1. **Sample Windowing**: Apply Hann window function [src/spectrogramplot.cpp:305-307]()
2. **FFT Transform**: Process with `liquid-dsp` FFT [src/spectrogramplot.cpp:309]()
3. **Power Calculation**: Convert to power spectrum [src/spectrogramplot.cpp:317]()
4. **Log Scaling**: Apply logarithmic scaling [src/spectrogramplot.cpp:318]()
5. **Color Mapping**: Map power to RGB values [src/spectrogramplot.cpp:262]()

Sources: [src/spectrogramplot.cpp:288-323]()

## Sample Processing Pipeline

The sample processing system provides a flexible abstraction layer between data sources and visualization components.

**Sample Source Hierarchy**

```mermaid
graph TD
    subgraph "Base Abstractions"
        ASS["AbstractSampleSource"]
        SS["SampleSource<T>"]
    end
    
    subgraph "Concrete Sources"
        IS["InputSource"]
        TT["TunerTransform"]
        SB["SampleBuffer"]
    end
    
    subgraph "Sample Types"
        CF["complex<float>"]
        CD["complex<double>"]
        F["float"]
    end
    
    ASS --> SS
    SS --> IS
    SS --> TT  
    SS --> SB
    SS --> CF
    SS --> CD
    SS --> F
    
    IS -.-> ASS
    TT -.-> ASS
    SB -.-> ASS
```

Sources: [src/samplesource.h:44-62](), [src/inputsource.h:34-65]()

### Core Sample Source Interface

The `SampleSource<T>` template provides the fundamental interface for all sample providers:

```cpp
template<typename T>
class SampleSource : public AbstractSampleSource
{
public:
    virtual std::unique_ptr<T[]> getSamples(size_t start, size_t length) = 0;
    virtual size_t count() = 0;
    virtual double rate() = 0;
    virtual float relativeBandwidth() = 0;
    virtual bool realSignal() { return false; };
};
```

Key methods:
- `getSamples()`: Retrieve sample data for specified range
- `count()`: Total number of available samples  
- `rate()`: Sample rate in Hz
- `relativeBandwidth()`: Bandwidth relative to sample rate
- `realSignal()`: Whether data is real-valued (vs complex)

Sources: [src/samplesource.h:53-62]()

### Annotation System

The sample source system includes support for SigMF annotations that provide metadata about signal characteristics:

```mermaid
graph LR
    subgraph "Annotation Data"
        SR["sampleRange<br/>range_t<size_t>"]
        FR["frequencyRange<br/>range_t<double>"]  
        LBL["label<br/>QString"]
        CMT["comment<br/>QString"]
    end
    
    subgraph "SigMF Metadata"
        SIGMF["*.sigmf-meta"]
        JSON["JSON Parser"]
        GLOBAL["global object"]
        CAPTURES["captures array"]
        ANNOTATIONS["annotations array"]
    end
    
    SIGMF --> JSON
    JSON --> GLOBAL
    JSON --> CAPTURES  
    JSON --> ANNOTATIONS
    ANNOTATIONS --> SR
    ANNOTATIONS --> FR
    ANNOTATIONS --> LBL
    ANNOTATIONS --> CMT
```

Sources: [src/samplesource.h:30-42](), [src/inputsource.cpp:313-351]()

This core system architecture provides the foundation for inspectrum's signal analysis capabilities, with clear separation of concerns between data input, processing, and visualization layers.

---

