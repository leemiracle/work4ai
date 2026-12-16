# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshot.jpg](screenshot.jpg)
- [src/inputsource.cpp](src/inputsource.cpp)
- [src/inputsource.h](src/inputsource.h)

</details>



This document provides a high-level introduction to inspectrum, a signal analysis application designed for software-defined radio (SDR) data processing and visualization. It covers the application's core purpose, key features, and system architecture.

For detailed information about specific subsystems, see [Data Input and File Handling](#2.1), [Signal Visualization](#2.2), and [User Interface](#2.3). For build and development processes, see [Build Configuration](#3.1) and [Continuous Integration](#3.2).

## Purpose and Scope

inspectrum is a tool for analyzing captured signals, primarily from software-defined radio receivers. The application enables users to visualize and analyze large signal capture files through interactive spectrograms, time-domain plots, and measurement tools. It supports files exceeding 100GB in size through efficient memory mapping and tile-based rendering systems.

The application serves as a bridge between raw signal data and meaningful analysis, providing both visualization capabilities and data extraction tools for signal processing workflows.

## Key Features

inspectrum provides the following core capabilities:

| Feature Category | Capabilities |
|-----------------|-------------|
| **File Support** | Large file handling (100GB+), Multiple sample formats, SigMF metadata support |
| **Visualization** | Spectrogram with zoom/pan, Amplitude/frequency/phase/IQ plots, Interactive cursors |
| **Analysis Tools** | Period and symbol rate measurement, Sample extraction and filtering, Data export functionality |
| **Performance** | Memory-mapped file access, Tile-based rendering cache, Multi-threaded processing |

Sources: [README.md:1-60]()

## Supported File Formats

The `InputSource` class handles format detection and sample adaptation for the following file types:

```
Complex Formats:
- *.sigmf-meta, *.sigmf-data (SigMF recordings)
- *.cf32, *.fc32, *.cfile (Complex 32-bit float)
- *.cf64, *.fc64 (Complex 64-bit float)
- *.cs32, *.sc32, *.c32 (Complex 32-bit signed integer)
- *.cs16, *.sc16, *.c16 (Complex 16-bit signed integer)
- *.cs8, *.sc8, *.c8 (Complex 8-bit signed integer)
- *.cu8, *.uc8 (Complex 8-bit unsigned integer)

Real Formats:
- *.f32 (Real 32-bit float)
- *.f64 (Real 64-bit float)
- *.s16 (Real 16-bit signed integer)
- *.s8 (Real 8-bit signed integer)
- *.u8 (Real 8-bit unsigned integer)
```

All samples are internally converted to `std::complex<float>` through format-specific `SampleAdapter` implementations. Unknown file extensions default to Complex 32-bit float format.

Sources: [README.md:42-60](), [src/inputsource.cpp:43-220]()

## High-Level System Architecture

### Core Component Relationships

```mermaid
graph TB
    InputSource["InputSource<br/>File I/O & Format Detection"]
    SampleBuffer["SampleBuffer<br/>Data Buffering"]
    SpectrogramPlot["SpectrogramPlot<br/>FFT & Spectrogram Rendering"]
    TracePlot["TracePlot<br/>Time-Domain Visualization"]
    MainWindow["MainWindow<br/>Application Coordinator"]
    PlotView["PlotView<br/>Graphics Container"]
    SpectrogramControls["SpectrogramControls<br/>Parameter UI"]

    InputSource --> SampleBuffer
    SampleBuffer --> SpectrogramPlot
    SampleBuffer --> TracePlot
    MainWindow --> PlotView
    MainWindow --> SpectrogramControls
    PlotView --> SpectrogramPlot
    PlotView --> TracePlot
    SpectrogramControls --> SpectrogramPlot
```

**Core Data Flow Architecture**

```mermaid
flowchart TD
    FileInput["Signal Files<br/>(*.cf32, *.sigmf-data, etc.)"]
    SigMFMeta["SigMF Metadata<br/>(*.sigmf-meta)"]
    
    subgraph "InputSource System"
        OpenFile["openFile()"]
        ReadMeta["readMetaData()"]
        SampleAdapters["SampleAdapter Classes<br/>ComplexF32SampleAdapter<br/>ComplexS16SampleAdapter<br/>RealF32SampleAdapter"]
        MemoryMap["Memory Mapping<br/>mmapData"]
        GetSamples["getSamples()"]
    end
    
    subgraph "Visualization Pipeline"
        FFTProcess["FFT Processing"]
        TileCache["Tile-Based Cache"]
        Rendering["Plot Rendering"]
    end
    
    subgraph "User Interface"
        MainWindowUI["MainWindow"]
        PlotViewUI["PlotView"]
        ControlsUI["SpectrogramControls"]
    end

    FileInput --> OpenFile
    SigMFMeta --> ReadMeta
    OpenFile --> SampleAdapters
    ReadMeta --> SampleAdapters
    SampleAdapters --> MemoryMap
    MemoryMap --> GetSamples
    GetSamples --> FFTProcess
    FFTProcess --> TileCache
    TileCache --> Rendering
    Rendering --> PlotViewUI
    MainWindowUI --> PlotViewUI
    ControlsUI --> PlotViewUI
```

Sources: [src/inputsource.h:34-65](), [src/inputsource.cpp:356-451]()

### Sample Format Adaptation System

The application uses a polymorphic `SampleAdapter` system to handle different input formats:

```mermaid
classDiagram
    class SampleAdapter {
        <<abstract>>
        +sampleSize() size_t
        +copyRange(src, start, length, dest) void
    }
    
    class ComplexF32SampleAdapter {
        +sampleSize() size_t
        +copyRange() void
    }
    
    class ComplexS16SampleAdapter {
        +sampleSize() size_t
        +copyRange() void
    }
    
    class ComplexU8SampleAdapter {
        +sampleSize() size_t
        +copyRange() void
    }
    
    class RealF32SampleAdapter {
        +sampleSize() size_t
        +copyRange() void
    }
    
    class InputSource {
        -sampleAdapter unique_ptr~SampleAdapter~
        -mmapData uchar*
        -inputFile QFile*
        -sampleCount size_t
        +openFile(filename) void
        +getSamples(start, length) unique_ptr
        +setSampleRate(rate) void
    }

    SampleAdapter <|-- ComplexF32SampleAdapter
    SampleAdapter <|-- ComplexS16SampleAdapter
    SampleAdapter <|-- ComplexU8SampleAdapter
    SampleAdapter <|-- RealF32SampleAdapter
    InputSource --> SampleAdapter
```

Sources: [src/inputsource.h:27-32](), [src/inputsource.cpp:43-220]()

## Performance Architecture

inspectrum is designed to handle extremely large signal files through several key performance optimizations:

- **Memory Mapping**: Files are accessed via `QFile::map()` to enable efficient handling of 100GB+ files without loading into RAM
- **Sample Format Adaptation**: Direct conversion from file formats to `std::complex<float>` without intermediate copies
- **Tile-Based Caching**: Spectrogram rendering uses cached tiles to avoid redundant FFT calculations
- **Multi-threaded Processing**: QtConcurrent enables parallel tile generation for responsive UI

The `InputSource::getSamples()` method provides the foundation for all data access, using memory-mapped file access combined with format-specific sample adapters.

Sources: [src/inputsource.cpp:441-482](), [README.md:7]()

## SigMF Metadata Support

inspectrum includes comprehensive support for the Signal Metadata Format (SigMF) standard through the `readMetaData()` function. This includes:

- **Global Metadata**: Sample rate, data type, and dataset references
- **Capture Metadata**: Center frequency and timing information  
- **Annotations**: Frequency ranges, labels, descriptions, and comments for signal regions

The metadata system automatically determines the appropriate `SampleAdapter` based on the `core:datatype` field and populates the `annotationList` for visualization overlay.

Sources: [src/inputsource.cpp:244-354]()

---

# Page: Core Systems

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

# Page: Data Input and File Handling

# Data Input and File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshot.jpg](screenshot.jpg)
- [src/inputsource.cpp](src/inputsource.cpp)
- [src/inputsource.h](src/inputsource.h)

</details>



## Purpose and Scope

This document covers the InputSource system, which serves as the foundation for all data processing in inspectrum. The InputSource class handles file format detection, memory mapping of large signal files (up to 100GB+), sample format adaptation, and SigMF metadata parsing. This system transforms raw signal data files into a unified interface that can be consumed by the visualization layers.

For information about how this processed data flows to the visualization components, see [Signal Visualization](#2.2). For details about the user interface that controls file selection and parameters, see [User Interface](#2.3).

## System Architecture

The data input system is built around the `InputSource` class and a collection of `SampleAdapter` implementations that handle format-specific data conversion. The system uses Qt's memory mapping capabilities to efficiently handle very large files without loading them entirely into memory.

### Core Components Diagram

```mermaid
classDiagram
    class InputSource {
        -QFile* inputFile
        -uchar* mmapData
        -unique_ptr~SampleAdapter~ sampleAdapter
        -size_t sampleCount
        -double sampleRate
        +openFile(filename)
        +getSamples(start, length)
        +readMetaData(filename)
        +setSampleRate(rate)
    }
    
    class SampleAdapter {
        <<interface>>
        +sampleSize() size_t
        +copyRange(src, start, length, dest)
    }
    
    class ComplexF32SampleAdapter {
        +sampleSize() size_t
        +copyRange(src, start, length, dest)
    }
    
    class ComplexS16SampleAdapter {
        +sampleSize() size_t
        +copyRange(src, start, length, dest)
    }
    
    class RealF32SampleAdapter {
        +sampleSize() size_t
        +copyRange(src, start, length, dest)
    }
    
    class QFile {
        +map(offset, size) uchar*
        +unmap(data)
        +size() qint64
    }
    
    InputSource --> SampleAdapter : uses
    InputSource --> QFile : manages
    SampleAdapter <|-- ComplexF32SampleAdapter
    SampleAdapter <|-- ComplexS16SampleAdapter
    SampleAdapter <|-- RealF32SampleAdapter
    
    note for InputSource : "Inherits from SampleSource<complex<float>>"
    note for SampleAdapter : "Converts raw samples to complex<float>"
```

Sources: [src/inputsource.h:34-65](), [src/inputsource.h:27-32](), [src/inputsource.cpp:43-220]()

## File Format Detection and Support

The `InputSource` system automatically detects file formats based on file extensions and selects the appropriate `SampleAdapter` for data conversion. All sample formats are normalized to `std::complex<float>` for internal processing.

### Supported File Formats

| Format Category | Extensions | Sample Adapter | Description |
|----------------|------------|----------------|-------------|
| Complex Float | `*.cf32`, `*.fc32`, `*.cfile` | `ComplexF32SampleAdapter` | 32-bit complex floating point |
| Complex Float 64 | `*.cf64`, `*.fc64` | `ComplexF64SampleAdapter` | 64-bit complex floating point |
| Complex Integer 32 | `*.cs32`, `*.sc32`, `*.c32` | `ComplexS32SampleAdapter` | 32-bit complex signed integer |
| Complex Integer 16 | `*.cs16`, `*.sc16`, `*.c16` | `ComplexS16SampleAdapter` | 16-bit complex signed integer |
| Complex Integer 8 | `*.cs8`, `*.sc8`, `*.c8` | `ComplexS8SampleAdapter` | 8-bit complex signed integer |
| Complex Unsigned 8 | `*.cu8`, `*.uc8` | `ComplexU8SampleAdapter` | 8-bit complex unsigned integer |
| Real Float | `*.f32`, `*.f64` | `RealF32SampleAdapter`, `RealF64SampleAdapter` | Real floating point samples |
| Real Integer | `*.s16`, `*.s8`, `*.u8` | `RealS16SampleAdapter`, `RealS8SampleAdapter`, `RealU8SampleAdapter` | Real integer samples |
| SigMF | `*.sigmf-meta`, `*.sigmf-data` | Determined by metadata | Signal Metadata Format |

Sources: [README.md:43-59](), [src/inputsource.cpp:361-401]()

### Format Detection Flow

```mermaid
flowchart TD
    Start["openFile(filename)"] --> GetExt["Extract file extension"]
    GetExt --> CheckOverride{"Format override\nset?"}
    CheckOverride -->|Yes| UseOverride["Use _fmt override"]
    CheckOverride -->|No| CheckExt["Check extension"]
    
    UseOverride --> SelectAdapter["Select SampleAdapter"]
    CheckExt --> SelectAdapter
    
    SelectAdapter --> CheckSigMF{"Extension is\nsigmf-*?"}
    CheckSigMF -->|Yes| ParseMeta["readMetaData()"]
    CheckSigMF -->|No| OpenData["Open data file"]
    
    ParseMeta --> ExtractDatatype["Extract core:datatype"]
    ExtractDatatype --> CreateAdapter["Create adapter from\nSigMF datatype"]
    CreateAdapter --> OpenData
    
    OpenData --> MapFile["Memory map file"]
    MapFile --> CalcSamples["Calculate sample count"]
    CalcSamples --> End["Ready for getSamples()"]
```

Sources: [src/inputsource.cpp:356-451](), [src/inputsource.cpp:244-354]()

## Sample Format Adaptation

Each `SampleAdapter` implementation converts its specific data format to the unified `std::complex<float>` format used throughout inspectrum. The adapters handle endianness, scaling, and type conversion automatically.

### Sample Conversion Details

| Adapter | Input Type | Scaling Factor | Conversion Logic |
|---------|------------|----------------|------------------|
| `ComplexF32SampleAdapter` | `std::complex<float>` | 1.0 | Direct copy |
| `ComplexF64SampleAdapter` | `std::complex<double>` | - | Cast to float |
| `ComplexS32SampleAdapter` | `std::complex<int32_t>` | 1/2147483648.0f | Normalize to [-1,1] |
| `ComplexS16SampleAdapter` | `std::complex<int16_t>` | 1/32768.0f | Normalize to [-1,1] |
| `ComplexS8SampleAdapter` | `std::complex<int8_t>` | 1/128.0f | Normalize to [-1,1] |
| `ComplexU8SampleAdapter` | `std::complex<uint8_t>` | 1/128.0f | Offset by 127.4, normalize |

Sources: [src/inputsource.cpp:43-137](), [src/inputsource.cpp:139-220]()

### Sample Retrieval Process

```mermaid
sequenceDiagram
    participant Client
    participant InputSource
    participant SampleAdapter
    participant mmapData as "Memory Mapped Data"
    
    Client->>InputSource: "getSamples(start, length)"
    InputSource->>InputSource: "Validate parameters"
    InputSource->>InputSource: "Allocate output buffer"
    InputSource->>SampleAdapter: "copyRange(mmapData, start, length, dest)"
    SampleAdapter->>mmapData: "Read raw samples"
    mmapData-->>SampleAdapter: "Raw sample data"
    SampleAdapter->>SampleAdapter: "Convert & scale samples"
    SampleAdapter-->>InputSource: "Converted samples"
    InputSource-->>Client: "unique_ptr<complex<float>[]>"
```

Sources: [src/inputsource.cpp:464-482](), [src/inputsource.h:29-30]()

## SigMF Metadata Handling

The Signal Metadata Format (SigMF) provides rich metadata alongside signal data files. The `InputSource::readMetaData()` method parses SigMF metadata files to extract critical information about the signal.

### SigMF Processing Workflow

```mermaid
flowchart TD
    MetaFile["*.sigmf-meta file"] --> OpenJSON["Open as JSON"]
    OpenJSON --> ValidateRoot["Validate root structure"]
    ValidateRoot --> ExtractGlobal["Extract 'global' object"]
    
    ExtractGlobal --> GetDatatype["Get 'core:datatype'"]
    GetDatatype --> CreateAdapter["Create appropriate\nSampleAdapter"]
    
    ExtractGlobal --> GetSampleRate["Get 'core:sample_rate'"]
    GetSampleRate --> SetRate["setSampleRate()"]
    
    ExtractGlobal --> ProcessCaptures["Process 'captures' array"]
    ProcessCaptures --> ExtractFreq["Extract 'core:frequency'"]
    
    ExtractGlobal --> ProcessAnnotations["Process 'annotations' array"]
    ProcessAnnotations --> CreateAnnotation["Create annotation objects"]
    CreateAnnotation --> StoreAnnotations["Store in annotationList"]
    
    CreateAdapter --> FindDataFile["Locate .sigmf-data file"]
    FindDataFile --> Complete["Metadata parsing complete"]
```

Sources: [src/inputsource.cpp:244-354](), [src/inputsource.cpp:408-425]()

### SigMF Datatype Mapping

The system maps SigMF datatype strings to internal `SampleAdapter` implementations:

| SigMF Datatype | Sample Adapter | Real Signal Flag |
|----------------|----------------|------------------|
| `cf32_le` | `ComplexF32SampleAdapter` | false |
| `ci32_le` | `ComplexS32SampleAdapter` | false |
| `ci16_le` | `ComplexS16SampleAdapter` | false |
| `ci8` | `ComplexS8SampleAdapter` | false |
| `cu8` | `ComplexU8SampleAdapter` | false |
| `rf32_le` | `RealF32SampleAdapter` | true |
| `ri16_le` | `RealS16SampleAdapter` | true |
| `ri8` | `RealS8SampleAdapter` | true |
| `ru8` | `RealU8SampleAdapter` | true |

Sources: [src/inputsource.cpp:267-291]()

## Memory Mapping for Large Files

One of inspectrum's key capabilities is handling very large signal files (100GB+) efficiently through memory mapping. This approach avoids loading entire files into RAM while providing random access to sample data.

### Memory Management Flow

```mermaid
stateDiagram-v2
    [*] --> Closed : "Initial state"
    Closed --> Opening : "openFile()"
    Opening --> ValidateFile : "Check file exists"
    ValidateFile --> CalculateSize : "Get file size"
    CalculateSize --> CreateMapping : "QFile::map()"
    CreateMapping --> Ready : "Memory mapped successfully"
    
    Ready --> Accessing : "getSamples()"
    Accessing --> Ready : "Return samples"
    
    Ready --> Cleanup : "cleanup() or destructor"
    Cleanup --> Closed : "Unmap and close file"
    
    CreateMapping --> Error : "Mapping failed"
    Error --> [*] : "Throw exception"
```

Sources: [src/inputsource.cpp:441-443](), [src/inputsource.cpp:231-242](), [src/inputsource.cpp:226-229]()

### Memory Mapping Implementation

The memory mapping is implemented using Qt's `QFile::map()` method, which provides cross-platform memory-mapped file access:

```cpp
// From openFile() method
auto data = file->map(0, size);
if (data == nullptr)
    throw std::runtime_error("Error mmapping file");
```

The mapped data is stored in `mmapData` and accessed directly by `SampleAdapter` implementations during sample conversion. This allows efficient random access to any portion of the file without intermediate buffering.

Sources: [src/inputsource.cpp:441-443](), [src/inputsource.h:40](), [src/inputsource.cpp:479]()

## Data Flow Integration

The `InputSource` system integrates with the broader inspectrum architecture by implementing the `SampleSource<std::complex<float>>` interface, providing a consistent API for downstream components.

### Integration Points

```mermaid
graph LR
    Files["Signal Files"] --> InputSource["InputSource"]
    InputSource --> SampleBuffer["SampleBuffer"] 
    SampleBuffer --> AbstractSampleSource["AbstractSampleSource"]
    AbstractSampleSource --> SpectrogramPlot["SpectrogramPlot"]
    AbstractSampleSource --> TracePlot["TracePlot"]
    
    InputSource --> MainWindow["MainWindow"]
    MainWindow --> PlotView["PlotView"]
    
    subgraph "Data Processing Chain"
        InputSource
        SampleBuffer
        AbstractSampleSource
    end
    
    subgraph "Visualization Layer"
        SpectrogramPlot
        TracePlot
    end
```

The `InputSource` provides the foundational data access layer that enables all subsequent signal processing and visualization operations in inspectrum.

Sources: [src/inputsource.h:34](), [src/inputsource.cpp:464-482]()

---

# Page: Signal Visualization

# Signal Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/abstractsamplesource.cpp](src/abstractsamplesource.cpp)
- [src/plot.cpp](src/plot.cpp)
- [src/samplebuffer.cpp](src/samplebuffer.cpp)
- [src/samplesource.h](src/samplesource.h)
- [src/spectrogramplot.cpp](src/spectrogramplot.cpp)
- [src/traceplot.cpp](src/traceplot.cpp)
- [src/traceplot.h](src/traceplot.h)

</details>



This document covers the visualization systems in inspectrum that transform raw signal data into interactive frequency-domain spectrograms and time-domain traces. The visualization layer handles FFT processing, tile-based caching for performance, colormap application, and rendering of both primary spectrograms and derived trace plots. For information about data input and file handling, see [Data Input and File Handling](#2.1). For user interface components that contain these plots, see [User Interface](#2.3).

## Core Visualization Classes

The visualization system is built on a hierarchy of plot classes that provide different views of signal data:

```mermaid
classDiagram
    class AbstractSampleSource {
        +subscribe(Subscriber)
        +unsubscribe(Subscriber)
        +invalidate()
        +subscriberCount()
    }
    
    class Plot {
        #sampleSource: shared_ptr~AbstractSampleSource~
        +paintBack(QPainter, QRect, range_t~size_t~)
        +paintMid(QPainter, QRect, range_t~size_t~)
        +paintFront(QPainter, QRect, range_t~size_t~)
        +mouseEvent(QEvent::Type, QMouseEvent)
        +output()
    }
    
    class SpectrogramPlot {
        -fftSize: int
        -zoomLevel: int
        -powerMax: float
        -powerMin: float
        -colormap: QRgb[256]
        -pixmapCache: QCache~TileCacheKey, QPixmap~
        -fftCache: QCache~TileCacheKey, array~float~~
        +setFFTSize(int)
        +setPowerMax(int)
        +setPowerMin(int)
        +setZoomLevel(int)
        +getPixmapTile(size_t)
        +getFFTTile(size_t)
        +getLine(float*, size_t)
    }
    
    class TracePlot {
        -tasks: QSet~QString~
        -tileWidth: int
        +getTile(size_t, size_t)
        +drawTile(QString, QRect, range_t~size_t~)
        +plotTrace(QPainter, QRect, float*, size_t, int)
    }
    
    AbstractSampleSource --> Plot : subscribes
    Plot <|-- SpectrogramPlot
    Plot <|-- TracePlot
```

Sources: [src/plot.cpp:22-45](), [src/spectrogramplot.cpp:36-53](), [src/traceplot.cpp:27-29](), [src/abstractsamplesource.cpp:22-42]()

### SpectrogramPlot Class

The `SpectrogramPlot` class provides the primary frequency-domain visualization through FFT processing and spectrogram rendering:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| FFT Processing | Converts time-domain samples to frequency spectrum | `fft->process()` with Hanning window |
| Power Calculation | Computes power spectral density | `power = s.real() * s.real() + s.imag() * s.imag()` |
| Colormap | Maps power values to colors | HSV-based colormap with 256 entries |
| Tile Caching | Performance optimization | Dual-level cache: FFT tiles and rendered pixmap tiles |

Sources: [src/spectrogramplot.cpp:36-53](), [src/spectrogramplot.cpp:288-323](), [src/spectrogramplot.cpp:46-49]()

### TracePlot Class  

The `TracePlot` class renders time-domain traces with support for both complex and real signals:

| Feature | Complex Signals | Real Signals |
|---------|----------------|--------------|
| Channels | I (red) and Q (blue) components | Single channel (green) |
| Rendering | Separate traces for real/imaginary | Single amplitude trace |
| Threading | QtConcurrent tile generation | Same threading model |

Sources: [src/traceplot.cpp:86-106](), [src/traceplot.cpp:119-139]()

## FFT Processing Pipeline

The FFT processing pipeline transforms time-domain samples into frequency-domain tiles for spectrogram display:

### FFT Processing Flow

```mermaid
flowchart TD
    A["getSamples(first_sample, fftSize)"] --> B["Apply Hanning Window"]
    B --> C["fft->process(buffer, buffer)"]
    C --> D["Rearrange FFT Output"]
    D --> E["Calculate Power Spectrum"]
    E --> F["Convert to Log Scale"]
    F --> G["Store in FFT Cache"]
    
    G --> H["Map Power to Color Index"]
    H --> I["Apply Colormap"]
    I --> J["Generate Pixmap Tile"]
    J --> K["Store in Pixmap Cache"]
    
    style A fill:#f9f9f9
    style G fill:#e1f5fe
    style K fill:#e8f5e8
```

Sources: [src/spectrogramplot.cpp:288-323](), [src/spectrogramplot.cpp:245-268]()

### Window Function Application

The FFT processing applies a Hanning window to reduce spectral leakage:

```cpp
// Hanning window coefficient calculation
window[i] = 0.5f * (1.0f - cos(Tau * i / (fftSize - 1)));
```

The window is applied before FFT processing: [src/spectrogramplot.cpp:374-376](), [src/spectrogramplot.cpp:305-307]()

Sources: [src/spectrogramplot.cpp:373-377](), [src/spectrogramplot.cpp:305-307]()

## Tile-Based Caching System

The visualization system uses a sophisticated two-level caching strategy to handle large signal files efficiently:

### Cache Architecture

```mermaid
graph TD
    subgraph "Sample Data"
        SS["SampleSource"] --> |"getSamples()"| SD["Sample Data"]
    end
    
    subgraph "FFT Processing Layer"
        SD --> FFT["FFT Processing"]
        FFT --> FC["fftCache<br/>QCache<TileCacheKey, array<float>>"]
    end
    
    subgraph "Rendering Layer"  
        FC --> CM["Colormap<br/>Application"]
        CM --> PC["pixmapCache<br/>QCache<TileCacheKey, QPixmap>"]
    end
    
    subgraph "Display"
        PC --> |"paintMid()"| DP["Display Pixmaps"]
    end
```

Sources: [src/spectrogramplot.cpp:270-286](), [src/spectrogramplot.cpp:245-268]()

### Cache Key Structure

The `TileCacheKey` uniquely identifies cached tiles based on visualization parameters:

| Field | Purpose | Impact |
|-------|---------|--------|
| `fftSize` | FFT resolution | Changes frequency resolution |
| `zoomLevel` | Time resolution | Affects sample stride |
| `sample` | Tile position | Identifies tile location |

Sources: [src/spectrogramplot.cpp:445-448]()

### Tile Size Calculations

The system calculates optimal tile dimensions for memory and performance:

```cpp
int getStride() { return fftSize / zoomLevel; }
int linesPerTile() { return tileSize / fftSize; }
static const int tileSize = 65536;  // Fixed tile size in float elements
```

Sources: [src/spectrogramplot.cpp:325-328](), [src/spectrogramplot.cpp:349-352]()

## Rendering and Display Pipeline

### Spectrogram Rendering Process

The spectrogram rendering combines multiple tile operations for smooth scrolling and zooming:

```mermaid
sequenceDiagram
    participant PM as "paintMid()"
    participant TC as "Tile Calculator"
    participant PC as "Pixmap Cache"
    participant FC as "FFT Cache"
    participant FFT as "FFT Processor"
    
    PM->>TC: "Calculate tile requirements"
    TC->>PM: "tileID, offset, count"
    
    loop "For each required tile"
        PM->>PC: "getPixmapTile(tileID)"
        alt "Pixmap cache miss"
            PC->>FC: "getFFTTile(tileID)"
            alt "FFT cache miss"
                FC->>FFT: "Process samples"
                FFT->>FC: "FFT data"
            end
            FC->>PC: "FFT tile data"
            PC->>PC: "Apply colormap"
            PC->>PM: "Rendered pixmap"
        else "Pixmap cache hit"
            PC->>PM: "Cached pixmap"
        end
    end
```

Sources: [src/spectrogramplot.cpp:223-243](), [src/spectrogramplot.cpp:245-268](), [src/spectrogramplot.cpp:270-286]()

### Trace Plot Rendering

TracePlot uses threaded tile generation for smooth real-time rendering:

```cpp
// Threaded tile generation
QtConcurrent::run(this, &TracePlot::drawTile, key, rect, sampleRange);
```

The rendering handles both complex (I/Q) and real signals with appropriate color coding. Sources: [src/traceplot.cpp:67-68](), [src/traceplot.cpp:86-106]()

## Power Scale and Colormap

### Power Calculation and Scaling

The system converts FFT output to logarithmic power scale for visualization:

```cpp
float power = s.real() * s.real() + s.imag() * s.imag();
float logPower = log2f(power) * logMultiplier;
float normPower = (logPower - powerMax) * powerRange;
```

The normalized power is then mapped to colormap indices. Sources: [src/spectrogramplot.cpp:317-319](), [src/spectrogramplot.cpp:254-260]()

### HSV-Based Colormap

The default colormap uses HSV color space for intuitive power representation:

```cpp
// Generate HSV colormap with 256 colors
for (int i = 0; i < 256; i++) {
    float p = (float)i / 256;
    colormap[i] = QColor::fromHsvF(p * 0.83f, 1.0, 1.0 - p).rgba();
}
```

This creates a spectrum from blue (low power) through green and yellow to red (high power). Sources: [src/spectrogramplot.cpp:46-49]()

## Frequency Scale and Annotations

### Frequency Scale Rendering

The frequency scale provides accurate frequency measurements based on sample rate:

| Scale Component | Calculation | Display |
|----------------|-------------|---------|
| Bandwidth per pixel | `sampleRate / plotHeight` | Determines tick spacing |
| Major ticks | Powers of 10 spacing | Labeled frequency values |
| Minor ticks | 1/10 major tick spacing | Unlabeled reference marks |

Sources: [src/spectrogramplot.cpp:77-162]()

### SigMF Annotation Support

The system renders SigMF annotations directly on the spectrogram:

```cpp
struct Annotation {
    range_t<size_t> sampleRange;     // Time bounds
    range_t<double> frequencyRange;  // Frequency bounds  
    QString label;                   // Display text
    QString comment;                 // Tooltip text
};
```

Annotations are rendered as labeled rectangles with mouse-over tooltips. Sources: [src/samplesource.h:30-42](), [src/spectrogramplot.cpp:164-208](), [src/spectrogramplot.cpp:210-221]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mainwindow.cpp](src/mainwindow.cpp)
- [src/plotview.cpp](src/plotview.cpp)
- [src/spectrogramcontrols.cpp](src/spectrogramcontrols.cpp)

</details>



This document covers the Qt-based graphical user interface system in inspectrum, including the main window layout, user interactions, control panels, and event handling mechanisms. The UI system provides the primary means for users to load signal files, adjust visualization parameters, and interact with signal data through mouse operations and context menus.

For information about the underlying signal visualization rendering, see [Signal Visualization](#2.2). For details about data input handling, see [Data Input and File Handling](#2.1).

## Main UI Architecture

The inspectrum user interface follows a traditional Qt application architecture with a main window containing a central widget and dockable control panels. The system is designed around three primary components that work together to provide a cohesive signal analysis experience.

### UI Component Relationships

```mermaid
graph TD
    MW["MainWindow"] --> SC["SpectrogramControls (QDockWidget)"]
    MW --> PV["PlotView (QGraphicsView)"]
    MW --> IS["InputSource"]
    
    PV --> SP["SpectrogramPlot"]
    PV --> TP["TracePlot (derived plots)"]
    PV --> CU["Cursors"]
    
    SC --> |"Parameter changes"| PV
    PV --> |"Time selection events"| SC
    MW --> |"File operations"| IS
    IS --> |"Data updates"| PV
    
    subgraph "User Interactions"
        MI["Mouse Events"]
        CM["Context Menus"]
        KB["Keyboard Events"]
    end
    
    MI --> PV
    CM --> PV
    KB --> PV
```

Sources: [src/mainwindow.cpp:29-66](), [src/plotview.cpp:40-60](), [src/spectrogramcontrols.cpp:29-114]()

### Core UI Classes

The interface is built around three main classes that handle different aspects of user interaction:

| Class | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `MainWindow` | Application coordinator | File operations, sample rate management, UI component coordination |
| `PlotView` | Visualization container | Mouse interaction, plot rendering, context menus, cursor management |
| `SpectrogramControls` | Parameter controls | FFT size, zoom, power range, cursor controls, settings persistence |

Sources: [src/mainwindow.cpp:29-136](), [src/plotview.cpp:40-671](), [src/spectrogramcontrols.cpp:29-246]()

## Main Window System

The `MainWindow` class serves as the central coordinator for the entire application, managing the relationship between UI components and data sources.

### Window Initialization and Layout

```mermaid
sequenceDiagram
    participant U as "User"
    participant MW as "MainWindow"
    participant SC as "SpectrogramControls"
    participant PV as "PlotView"
    participant IS as "InputSource"
    
    U->>MW: "Application startup"
    MW->>SC: "Create dock widget"
    MW->>IS: "Create InputSource"
    MW->>PV: "Create PlotView(input)"
    MW->>MW: "Connect signals/slots"
    MW->>SC: "setDefaults()"
    MW->>MW: "Set window title"
```

The main window sets up a standard Qt application layout with a central widget and docked control panel:

- Creates a `SpectrogramControls` dock widget on the left side
- Initializes an `InputSource` for data handling
- Sets up a `PlotView` as the central widget
- Establishes signal/slot connections between components
- Configures default settings and parameters

Sources: [src/mainwindow.cpp:29-66]()

### File Operations

The main window handles file opening operations, including automatic parameter detection from filenames:

```cpp
// Automatic sample rate detection from osmocom_fft filenames
QRegExp rx("(.*)-f(.*)-s(.*)-.*\\.cfile");
```

Sources: [src/mainwindow.cpp:68-101]()

## PlotView: Central Interaction Handler

The `PlotView` class extends `QGraphicsView` and serves as the primary interface for user interaction with signal data. It manages multiple plot objects, handles mouse events, and provides context menu functionality.

### Plot Management Architecture

```mermaid
graph LR
    PV["PlotView"] --> SP["SpectrogramPlot (primary)"]
    PV --> TP1["TracePlot 1"]
    PV --> TP2["TracePlot 2"]
    PV --> TPn["TracePlot n"]
    
    PV --> CU["Cursors"]
    PV --> AS["AnnotationSystem"]
    PV --> TS["TimeScale"]
    
    SP --> |"tuner output"| TP1
    TP1 --> |"derived output"| TP2
    
    subgraph "Mouse Events"
        ME["mouseMoveEvent()"]
        MR["mouseReleaseEvent()"]
        CM["contextMenuEvent()"]
        VE["viewportEvent()"]
    end
    
    ME --> PV
    MR --> PV  
    CM --> PV
    VE --> PV
```

Sources: [src/plotview.cpp:62-66](), [src/plotview.cpp:101-191]()

### User Interaction Model

The `PlotView` handles several categories of user interaction:

#### Mouse Event Processing

The viewport event system processes mouse interactions hierarchically:

1. **Wheel Events**: Zoom control with Ctrl+scroll
2. **Plot-specific Events**: Forwarded to individual plot objects
3. **Cursor Events**: Selection and manipulation when enabled
4. **Drag Events**: Pan and scroll operations

Sources: [src/plotview.cpp:222-285]()

#### Context Menu System

Right-click context menus provide access to advanced functionality:

```mermaid
graph TD
    CM["Context Menu"] --> AP["Add derived plot"]
    CM --> ES["Extract symbols"]
    CM --> EF["Export samples to file"]
    CM --> RP["Remove plot"]
    
    AP --> |"Compatible plots"| PC["Plot creators"]
    ES --> SO["To stdout"]
    ES --> CB["Copy to clipboard"] 
    EF --> FD["File dialog"]
    
    PC --> |"plotCreator(src)"| NP["New plot instance"]
```

The context menu system dynamically generates options based on:
- Selected plot type and output format
- Cursor state (enabled/disabled)
- Plot compatibility for derived operations

Sources: [src/plotview.cpp:101-191]()

## SpectrogramControls: Parameter Management

The `SpectrogramControls` class provides a dockable panel for adjusting visualization parameters and managing application settings.

### Control Panel Layout

```mermaid
graph TD
    SC["SpectrogramControls (QDockWidget)"] --> FL["QFormLayout"]
    
    FL --> FO["File Open Button"]
    FL --> SR["Sample Rate LineEdit"]
    FL --> FS["FFT Size Slider"]
    FL --> ZL["Zoom Level Slider"]  
    FL --> PM["Power Max Slider"]
    FL --> PMn["Power Min Slider"]
    FL --> SC_CB["Scales CheckBox"]
    FL --> CU_CB["Cursors CheckBox"]
    FL --> CS["Cursor Symbols SpinBox"]
    FL --> Labels["Rate/Period Labels"]
    FL --> AN["Annotations Controls"]
    
    Labels --> RL["Rate Label"]
    Labels --> PL["Period Label"] 
    Labels --> SRL["Symbol Rate Label"]
    Labels --> SPL["Symbol Period Label"]
    
    AN --> AC["Annotations CheckBox"]
    AN --> CC["Comments CheckBox"]
```

Sources: [src/spectrogramcontrols.cpp:29-114]()

### Settings Persistence

The control panel automatically saves and restores user preferences using Qt's `QSettings` system:

```cpp
QSettings settings;
settings.setValue("FFTSize", value);
settings.setValue("ZoomLevel", value);
settings.setValue("PowerMin", value);
settings.setValue("PowerMax", value);
```

Sources: [src/spectrogramcontrols.cpp:160-182]()

## Cursor and Selection System

The cursor system enables precise time-domain selection and analysis of signal data.

### Cursor Interaction Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant PV as "PlotView"
    participant CU as "Cursors"
    participant SC as "SpectrogramControls"
    
    U->>SC: "Enable cursors checkbox"
    SC->>PV: "enableCursors(true)"
    PV->>CU: "setSelection(margin-based)"
    PV->>PV: "cursorsMoved()"
    PV->>PV: "Calculate selectedSamples range"
    PV->>SC: "timeSelectionChanged(selectionTime)"
    SC->>SC: "Update rate/period labels"
    
    U->>CU: "Drag cursor boundary"
    CU->>PV: "cursorsMoved() signal"
    PV->>SC: "timeSelectionChanged()"
    SC->>SC: "Calculate symbol rates"
```

Sources: [src/plotview.cpp:193-209](), [src/plotview.cpp:211-220](), [src/spectrogramcontrols.cpp:220-230]()

### Symbol Extraction

When cursors are enabled, the system can extract symbols from the selected region:

- **Symbol Count**: Configurable via `cursorSymbolsSpinBox`
- **Extraction Method**: Samples at regular intervals within selection
- **Output Options**: stdout or clipboard
- **Sample Calculation**: `samplesPerSegment = selectionLength / segments`

Sources: [src/plotview.cpp:287-314](), [src/plotview.cpp:424-435]()

## Event Processing and Coordination

The UI system uses Qt's signal/slot mechanism for coordinating between components.

### Signal/Slot Connection Map

```mermaid
graph LR
    subgraph "SpectrogramControls Signals"
        SC_OF["openFile"]
        SC_FFT["fftOrZoomChanged"]
        SC_PM["powerMinChanged"]
        SC_PMx["powerMaxChanged"]
    end
    
    subgraph "PlotView Signals"  
        PV_TS["timeSelectionChanged"]
        PV_ZI["zoomIn"]
        PV_ZO["zoomOut"]
    end
    
    subgraph "MainWindow Slots"
        MW_OF["openFile()"]
        MW_SR["setSampleRate()"]
    end
    
    subgraph "PlotView Slots"
        PV_FFT["setFFTAndZoom()"]
        PV_PM["setPowerMin()"]
        PV_EC["enableCursors()"]
    end
    
    SC_OF --> MW_OF
    SC_FFT --> PV_FFT
    SC_PM --> PV_PM
    PV_TS --> SC_OF
    PV_ZI --> SC_OF
```

Sources: [src/mainwindow.cpp:45-62]()

### Zoom and View Management

The view system maintains consistent zoom behavior across user interactions:

- **Scroll-based Zoom**: Ctrl+wheel events trigger zoom in/out
- **Center Sample Tracking**: Maintains focus point during zoom operations
- **View Range Updates**: Coordinates between horizontal scrollbar and sample range
- **Cursor Synchronization**: Updates cursor positions relative to new view range

Sources: [src/plotview.cpp:224-251](), [src/plotview.cpp:589-625]()

## Export and File Operations

The UI provides multiple export capabilities through context menus and file dialogs.

### Sample Export System

```mermaid
graph TD
    EU["Export User Action"] --> ST["Select Export Type"]
    ST --> CS["Cursor Selection"]
    ST --> CV["Current View"] 
    ST --> CF["Complete File"]
    
    CS --> ER["Extract Range"]
    CV --> ER
    CF --> ER
    
    ER --> DC["Decimation Control"]
    DC --> PD["Progress Dialog"]
    PD --> WF["Write File"]
    
    subgraph "Export Options"
        CS
        CV  
        CF
    end
    
    subgraph "File Formats"
        FF1["complex<float>"]
        FF2["float"] 
    end
```

The export system supports:
- **Selection Types**: Cursor selection, current view, or complete file
- **Decimation**: Configurable sample rate reduction
- **Progress Tracking**: Qt progress dialog for large exports
- **Format Detection**: Automatic template specialization based on sample type

Sources: [src/plotview.cpp:316-411]()

---

# Page: Development and Build

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document provides an overview of the development workflow and build infrastructure for inspectrum. It covers the build system architecture, continuous integration pipeline, and cross-platform support mechanisms that enable reliable development and distribution of the signal analysis application.

For detailed information about the CMake build configuration and project structure, see [Build Configuration](#3.1). For specifics about the automated testing and CI/CD pipeline, see [Continuous Integration](#3.2).

## Build System Architecture

Inspectrum uses a CMake-based build system designed for cross-platform compatibility across macOS and Ubuntu Linux distributions. The build architecture follows a modular approach with the main project configuration delegating to source-specific build rules.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Project Configuration"
        CMakeMain["CMakeLists.txt"]
        SrcCMake["src/CMakeLists.txt"]
    end
    
    subgraph "Dependencies"
        FFTW["libfftw3-dev"]
        Liquid["libliquid-dev"] 
        Qt["qtbase5-dev / qt@5"]
    end
    
    subgraph "Build Targets"
        Inspectrum["inspectrum executable"]
        Tests["test targets"]
    end
    
    subgraph "Platform-Specific"
        Ubuntu["Ubuntu 20.04/22.04"]
        macOS["macOS (Homebrew)"]
    end
    
    CMakeMain --> SrcCMake
    CMakeMain --> Tests
    
    FFTW --> Inspectrum
    Liquid --> Inspectrum
    Qt --> Inspectrum
    
    SrcCMake --> Inspectrum
    
    Ubuntu --> FFTW
    Ubuntu --> Liquid  
    Ubuntu --> Qt
    
    macOS --> FFTW
    macOS --> Liquid
    macOS --> Qt
```

Sources: [CMakeLists.txt:1-6](), [.github/workflows/build.yml:26-34]()

The main build configuration requires CMake 3.1 minimum and enables testing support through the `enable_testing()` directive. The project structure separates the main configuration from source-specific build rules by delegating to `src/CMakeLists.txt`.

## Continuous Integration Pipeline

The CI/CD pipeline uses GitHub Actions to provide automated building and testing across multiple operating system platforms. The workflow is configured to run on pushes, pull requests, and weekly scheduled builds.

### CI/CD Workflow Architecture

```mermaid
flowchart LR
    subgraph "Trigger Events"
        Push["git push"]
        PR["pull_request"] 
        Schedule["weekly cron"]
    end
    
    subgraph "Build Matrix"
        macOS["macos-latest"]
        Ubuntu22["ubuntu-22.04"]
        Ubuntu20["ubuntu-20.04"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v2"]
        InstallDeps["Install Dependencies"]
        CreateBuild["Create Build Environment"] 
        Configure["Configure CMake"]
        Build["cmake --build"]
        Test["ctest -C Release"]
    end
    
    Push --> macOS
    PR --> macOS
    Schedule --> macOS
    
    Push --> Ubuntu22
    PR --> Ubuntu22
    Schedule --> Ubuntu22
    
    Push --> Ubuntu20
    PR --> Ubuntu20
    Schedule --> Ubuntu20
    
    macOS --> Checkout
    Ubuntu22 --> Checkout
    Ubuntu20 --> Checkout
    
    Checkout --> InstallDeps
    InstallDeps --> CreateBuild
    CreateBuild --> Configure
    Configure --> Build
    Build --> Test
```

Sources: [.github/workflows/build.yml:1-53]()

The build matrix strategy ensures compatibility across different platforms by testing on the latest macOS and two Ubuntu LTS versions. Each platform uses its native package manager for dependency installation.

## Environment Configuration

The build system relies on several key environment variables and configuration parameters:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `BUILD_TYPE` | CMake build configuration | `Release` |
| `CMAKE_PREFIX_PATH` | Qt5 location (macOS only) | `/opt/homebrew/opt/qt@5` |

Sources: [.github/workflows/build.yml:11-14]()

The `CMAKE_PREFIX_PATH` is specifically configured for macOS to handle Qt5 as a keg-only Homebrew package, ensuring the build system can locate Qt libraries correctly.

## Platform-Specific Dependencies

### macOS Dependencies
The macOS build uses Homebrew to install required libraries:
- `fftw` - Fast Fourier Transform library
- `liquid-dsp` - Digital signal processing library  
- `qt@5` - Qt5 framework (keg-only package)

### Ubuntu Dependencies  
Ubuntu builds use APT package manager for system libraries:
- `libfftw3-dev` - FFTW development headers
- `libliquid-dev` - Liquid-DSP development headers
- `qtbase5-dev` - Qt5 base development package

Sources: [.github/workflows/build.yml:26-34]()

## Build Process Flow

The standardized build process follows these phases across all platforms:

1. **Environment Setup**: Create isolated build directory using `cmake -E make_directory`
2. **Configuration**: Run `cmake` with build type specification from the workspace
3. **Compilation**: Execute `cmake --build` with release configuration  
4. **Testing**: Run `ctest -C $BUILD_TYPE` to execute test suite

Sources: [.github/workflows/build.yml:36-52]()

This consistent build approach ensures reproducible builds across development and CI environments, with the build type controlled by the `BUILD_TYPE` environment variable for flexibility between debug and release configurations.

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



This document covers the CMake build system configuration for inspectrum, detailing the project structure, build process, and compilation setup. The build system provides cross-platform compilation support and integrates with the continuous integration pipeline.

For information about the automated testing and deployment process, see [Continuous Integration](#3.2).

## Overview

The inspectrum project uses CMake as its build system, providing a standardized way to compile the application across different platforms. The build configuration is designed to handle the Qt-based GUI application with its associated dependencies and testing framework.

### Project Structure

The root CMake configuration establishes the basic project parameters and delegates specific build tasks to subdirectories:

```mermaid
graph TD
    subgraph "Root Build Configuration"
        Root["CMakeLists.txt<br/>Project: inspectrum<br/>Language: CXX<br/>CMake >= 3.1"]
    end
    
    subgraph "Source Directory"
        Src["src/CMakeLists.txt<br/>(Build logic delegation)"]
    end
    
    subgraph "Testing Framework"
        Test["enable_testing()<br/>CTest integration"]
    end
    
    Root --> Src
    Root --> Test
    
    Root -.-> Platform["Cross-platform<br/>compilation support"]
```

**CMake Project Structure**
Sources: [CMakeLists.txt:1-6]()

The build system follows a hierarchical structure where the root `CMakeLists.txt` file defines project-wide settings and delegates specific compilation tasks to subdirectories.

### Core Build Configuration

The primary build configuration is established through several key CMake directives:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `cmake_minimum_required` | VERSION 3.1 | Ensures compatibility with required CMake features |
| `project` | inspectrum CXX | Defines project name and C++ language requirement |
| `enable_testing` | - | Activates CTest framework integration |
| `add_subdirectory` | src | Delegates source compilation to subdirectory |

**Build Process Flow**

```mermaid
flowchart TD
    Start["cmake_minimum_required(VERSION 3.1)"]
    Project["project(inspectrum CXX)"]
    Testing["enable_testing()"]
    SubDir["add_subdirectory(src)"]
    
    Start --> Project
    Project --> Testing
    Testing --> SubDir
    
    SubDir --> SrcBuild["src/CMakeLists.txt<br/>compilation logic"]
    Testing --> CTest["CTest framework<br/>test execution"]
    
    SrcBuild --> Targets["Build targets<br/>executable generation"]
    CTest --> TestRun["Test execution<br/>validation"]
```

**CMake Configuration Flow**
Sources: [CMakeLists.txt:1-6]()

### Build System Architecture

The CMake configuration implements a modular approach where the root configuration file handles project-wide settings while delegating specific build logic to appropriate subdirectories:

```mermaid
graph LR
    subgraph "Project Configuration"
        MinVer["cmake_minimum_required<br/>Version: 3.1"]
        ProjDef["project(inspectrum CXX)<br/>Language specification"]
    end
    
    subgraph "Feature Enablement"
        TestEn["enable_testing()<br/>CTest integration"]
    end
    
    subgraph "Build Delegation"
        SrcAdd["add_subdirectory(src)<br/>Source compilation"]
    end
    
    MinVer --> ProjDef
    ProjDef --> TestEn
    TestEn --> SrcAdd
```

**CMake Command Execution Sequence**
Sources: [CMakeLists.txt:1-6]()

## Configuration Details

### Project Definition

The project is configured as a C++ application with the identifier `inspectrum`. The `CXX` language specification ensures that CMake configures appropriate C++ compiler settings and toolchain detection.

### Version Requirements

The minimum CMake version requirement of 3.1 ensures compatibility with modern CMake features while maintaining reasonable backward compatibility. This version provides support for:

- Modern target-based dependency management
- Improved Qt integration capabilities
- Enhanced cross-platform compilation features

### Testing Integration

The `enable_testing()` directive activates CMake's built-in testing framework (CTest), allowing the build system to discover and execute test cases. This integration supports the continuous integration pipeline by providing standardized test execution.

### Modular Build Structure

The delegation to the `src` subdirectory through `add_subdirectory(src)` implements a modular build approach where:

- Root configuration handles project-wide settings
- Source-specific build logic resides in appropriate subdirectories
- Clear separation of concerns between configuration levels

Sources: [CMakeLists.txt:1-6]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



## Purpose and Scope

This document covers the automated continuous integration (CI) system for inspectrum, implemented using GitHub Actions. The CI pipeline ensures code quality and cross-platform compatibility through automated building and testing on multiple operating systems. For information about the build configuration itself, see [Build Configuration](#3.1).

## CI Pipeline Overview

The inspectrum project uses GitHub Actions to provide automated continuous integration through a single workflow defined in [.github/workflows/build.yml:1-54](). This pipeline focuses on cross-platform build verification and automated testing to ensure the application compiles and runs correctly across different environments.

### Build Triggers

The CI system is configured with multiple trigger conditions to provide comprehensive coverage:

| Trigger Type | Configuration | Purpose |
|-------------|---------------|---------|
| Push events | All branches | Validates every code change |
| Pull requests | All target branches | Ensures PR quality before merge |
| Scheduled runs | Every Friday at 12:01 UTC | Weekly dependency/platform regression checks |

The scheduled builds help catch issues with external dependencies or platform changes that might affect the build process over time.

### Multi-Platform Build Strategy

The CI Pipeline Overview diagram shows the overall workflow structure:

```mermaid
flowchart TD
    trigger["Trigger Events<br/>push, pull_request, schedule"]
    
    subgraph matrix["Build Matrix Strategy"]
        macos["macOS-latest<br/>Homebrew dependencies"]
        ubuntu22["ubuntu-22.04<br/>APT dependencies"]
        ubuntu20["ubuntu-20.04<br/>APT dependencies"]
    end
    
    subgraph steps["Build Steps (per OS)"]
        checkout["actions/checkout@v2"]
        deps["Install Dependencies<br/>fftw, liquid-dsp, qt@5"]
        cmake_config["Configure CMake<br/>Release build"]
        build["cmake --build"]
        test["ctest execution"]
    end
    
    trigger --> matrix
    macos --> steps
    ubuntu22 --> steps
    ubuntu20 --> steps
    
    steps --> success["Build Success"]
    steps --> failure["Build Failure"]
```

Sources: [.github/workflows/build.yml:1-54]()

## Build Matrix Configuration

The CI system uses a matrix strategy to test across multiple operating systems simultaneously. The build matrix is defined in [.github/workflows/build.yml:18-21]() and includes:

- `macos-latest`: Tests compatibility with macOS using Homebrew package management
- `ubuntu-22.04`: Validates on current Ubuntu LTS with newer package versions  
- `ubuntu-20.04`: Ensures backward compatibility with previous Ubuntu LTS

Each matrix job runs independently, allowing parallel execution and faster feedback on cross-platform issues.

### Platform-Specific Dependencies

The dependency installation process varies by platform:

**macOS Dependencies** [.github/workflows/build.yml:26-28]():
```bash
brew install fftw liquid-dsp qt@5
```

**Ubuntu Dependencies** [.github/workflows/build.yml:30-34]():
```bash
sudo apt update
sudo apt install libfftw3-dev libliquid-dev qtbase5-dev
```

The Qt5 framework is handled specially on macOS through the `CMAKE_PREFIX_PATH` environment variable [.github/workflows/build.yml:14]() to locate the keg-only Qt@5 installation.

Sources: [.github/workflows/build.yml:26-34]()

## Build Process Flow

The Build Process Sequence diagram illustrates the step-by-step execution:

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Runner as "CI Runner"
    participant CMake as "CMake Build System"
    participant CTest as "Test Framework"
    
    GHA->>Runner: "Start matrix job"
    GHA->>Runner: "actions/checkout@v2"
    
    alt macOS platform
        Runner->>Runner: "brew install dependencies"
    else Ubuntu platform
        Runner->>Runner: "apt install dependencies"
    end
    
    Runner->>Runner: "cmake -E make_directory build"
    Runner->>CMake: "cmake configure (Release)"
    CMake-->>Runner: "Build configuration ready"
    
    Runner->>CMake: "cmake --build . --config Release"
    CMake-->>Runner: "Build complete"
    
    Runner->>CTest: "ctest -C Release"
    CTest-->>Runner: "Test results"
    
    Runner->>GHA: "Job completion status"
```

Sources: [.github/workflows/build.yml:36-52]()

## Configuration Environment

The CI environment is configured with specific build settings:

| Variable | Value | Purpose |
|----------|-------|---------|
| `BUILD_TYPE` | `Release` | Optimized production builds |
| `CMAKE_PREFIX_PATH` | `/opt/homebrew/opt/qt@5` | macOS Qt5 location |

The Release build type ensures that CI builds match production deployment configurations, providing more realistic testing conditions than debug builds.

## Test Execution

The CI pipeline includes automated test execution through CMake's CTest framework [.github/workflows/build.yml:49-52](). Tests run after successful compilation to verify:

- Core functionality across platforms
- Library integration correctness  
- Basic application startup and initialization

Test failures cause the entire CI job to fail, preventing integration of broken code.

## CI Integration Points

The continuous integration system integrates with several other project systems:

- **Build System**: Leverages CMake configuration from [Build Configuration](#3.1)
- **Dependencies**: Validates external library integration (FFTW, liquid-dsp, Qt5)
- **Cross-Platform Support**: Ensures consistent behavior across Unix-like systems
- **Quality Gates**: Prevents merging of code that fails to build or test on any supported platform

The CI system serves as the primary quality gate for the inspectrum project, ensuring that all code changes maintain cross-platform compatibility and basic functionality before integration.

Sources: [.github/workflows/build.yml:1-54]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document covers miscellaneous project configuration files and development setup for the inspectrum signal analysis application. This includes version control configuration, development environment setup, and general project conventions that support the development workflow.

For information about the CMake build system and compilation configuration, see [Build Configuration](#3.1). For details about automated testing and continuous integration, see [Continuous Integration](#3.2).

## Purpose and Scope

The project configuration encompasses the foundational settings and conventions that enable consistent development across different environments and contributors. This includes version control exclusions, development environment considerations, and project organization principles that complement the core build and deployment systems.

## Version Control Configuration

The project uses Git for version control with specific exclusions defined to maintain a clean repository and avoid committing build artifacts or temporary files.

### Git Ignore Rules

The [.gitignore:1-3]() file defines the exclusion patterns for the repository:

```
# Build outputs
build/
```

**Configuration Analysis:**

| Pattern | Purpose | Impact |
|---------|---------|--------|
| `build/` | Excludes build directory | Prevents CMake build artifacts from being committed |

The minimal `.gitignore` configuration reflects the project's clean structure, where most configuration is handled through the CMake build system rather than requiring extensive version control exclusions.

Sources: [.gitignore:1-3]()

## Development Environment Setup

The inspectrum project is designed to work across multiple platforms with minimal configuration requirements beyond the build system dependencies.

### Project Structure Overview

```mermaid
graph TD
    subgraph "Repository Root"
        GI[".gitignore"]
        CM["CMakeLists.txt<br/>(Build Configuration)"]
        SRC["src/<br/>(Source Code)"]
        GHA[".github/<br/>(CI/CD Configuration)"]
    end
    
    subgraph "Generated Artifacts"
        BUILD["build/<br/>(Excluded from VCS)"]
        BIN["Compiled Binaries"]
        OBJ["Object Files"]
        CACHE["CMake Cache"]
    end
    
    subgraph "Development Tools"
        IDE["IDE Project Files<br/>(Platform-specific)"]
        DBG["Debug Symbols"]
        TMP["Temporary Files"]
    end

    GI -.->|"Excludes"| BUILD
    GI -.->|"Prevents tracking"| IDE
    GI -.->|"Ignores"| TMP
    
    CM -->|"Generates"| BUILD
    SRC -->|"Compiled to"| BUILD
    BUILD --> BIN
    BUILD --> OBJ
    BUILD --> CACHE
```

Sources: [.gitignore:1-3]()

## Development Workflow Considerations

The project configuration supports a streamlined development workflow that separates source code from build artifacts and maintains platform independence.

### Clean Build Strategy

The configuration promotes a clean separation between source and build environments:

```mermaid
flowchart LR
    subgraph "Source Control"
        SC["Source Files<br/>Headers, CMake, Configs"]
    end
    
    subgraph "Build Environment"
        BD["build/ Directory<br/>(Git-ignored)"]
        CMAKE["CMake Generated Files"]
        COMPILE["Compiled Objects"]
        BINARY["Final Executables"]
    end
    
    subgraph "Development Tools"
        IDE["IDE Project Files<br/>(Platform-dependent)"]
        DEBUG["Debug Information"]
    end

    SC -->|"Configure & Build"| BD
    BD --> CMAKE
    BD --> COMPILE
    BD --> BINARY
    
    SC -.->|"Auto-generated"| IDE
    BD -.->|"Contains"| DEBUG
    
    subgraph "Git Tracking"
        TRACKED["Tracked:<br/>Source code<br/>CMake configs<br/>Documentation"]
        IGNORED["Ignored:<br/>build/<br/>Binaries<br/>Platform files"]
    end
    
    SC --> TRACKED
    BD --> IGNORED
    IDE --> IGNORED
```

**Key Benefits:**
- Clean repository without build artifacts
- Platform-independent source tree  
- Simplified CI/CD pipeline
- Easy build directory cleanup and regeneration

Sources: [.gitignore:1-3]()

## Configuration Integration

The project configuration works in conjunction with the broader build and deployment systems to provide a cohesive development experience.

### Configuration Dependencies

```mermaid
graph TD
    subgraph "Project Configuration Layer"
        PC["Project Config<br/>(This Document)"]
        GIT[".gitignore<br/>Version Control"]
    end
    
    subgraph "Build Configuration Layer"
        BC["Build Configuration<br/>(Section 3.1)"]
        CMAKE["CMakeLists.txt<br/>Build System"]
    end
    
    subgraph "CI Configuration Layer" 
        CI["CI Configuration<br/>(Section 3.2)"]
        GHA["GitHub Actions<br/>Automated Builds"]
    end
    
    subgraph "Runtime Environment"
        RT["Application Runtime<br/>Core Systems (Section 2)"]
    end

    PC --> BC
    PC --> CI
    GIT -.->|"Excludes"| CMAKE
    GIT -.->|"Enables clean"| GHA
    
    BC --> RT
    CI --> RT
    
    PC -.->|"Supports"| RT
```

**Integration Points:**
- Version control exclusions support clean CMake builds
- Configuration simplicity enables automated CI/CD
- Platform independence aligns with cross-platform build targets
- Clean separation facilitates debugging and development tools

Sources: [.gitignore:1-3]()

## Developer Setup Guidelines

For new developers setting up the inspectrum development environment, the minimal configuration requirements reflect the project's focus on simplicity and cross-platform compatibility.

### Essential Setup Steps

1. **Repository Clone**: Standard Git clone operation with automatic `.gitignore` application
2. **Build Directory Creation**: The `build/` directory is automatically excluded from version control
3. **IDE Integration**: Platform-specific IDE files are kept out of the repository, allowing developers to use their preferred development environment
4. **Dependency Management**: Handled through the CMake system (documented in [Build Configuration](#3.1))

The streamlined configuration approach ensures that developers can focus on the core signal processing and visualization functionality without complex project setup overhead.

Sources: [.gitignore:1-3]()