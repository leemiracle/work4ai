<!-- source: DeepWiki mcp.deepwiki.com · repo miek/inspectrum · page 1 Overview · fetched 2026-11-16 -->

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

