<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 4 Signal Processing Modules · fetched 2026-11-19 -->

# Signal Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindMPLIB.cmake](cmake/Modules/FindMPLIB.cmake)
- [cmake/Modules/GrMiscUtils.cmake](cmake/Modules/GrMiscUtils.cmake)
- [cmake/Modules/GrVersion.cmake](cmake/Modules/GrVersion.cmake)
- [config.h.in](config.h.in)
- [gnuradio-runtime/CMakeLists.txt](gnuradio-runtime/CMakeLists.txt)
- [gnuradio-runtime/gnuradio-runtime.pc.in](gnuradio-runtime/gnuradio-runtime.pc.in)
- [gnuradio-runtime/include/gnuradio/CMakeLists.txt](gnuradio-runtime/include/gnuradio/CMakeLists.txt)
- [gnuradio-runtime/include/gnuradio/version.h.in](gnuradio-runtime/include/gnuradio/version.h.in)
- [gnuradio-runtime/lib/CMakeLists.txt](gnuradio-runtime/lib/CMakeLists.txt)
- [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt](gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt)
- [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc](gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc)
- [gr-blocks/lib/CMakeLists.txt](gr-blocks/lib/CMakeLists.txt)
- [gr-blocks/lib/uchar_array_to_float.cc](gr-blocks/lib/uchar_array_to_float.cc)
- [gr-blocks/lib/uchar_array_to_float.h](gr-blocks/lib/uchar_array_to_float.h)
- [gr-blocks/lib/uchar_to_float_impl.cc](gr-blocks/lib/uchar_to_float_impl.cc)
- [gr-blocks/lib/uchar_to_float_impl.h](gr-blocks/lib/uchar_to_float_impl.h)
- [gr-blocks/lib/vector_to_stream_impl.cc](gr-blocks/lib/vector_to_stream_impl.cc)
- [gr-blocks/lib/vector_to_stream_impl.h](gr-blocks/lib/vector_to_stream_impl.h)
- [gr-blocks/lib/vector_to_streams_impl.cc](gr-blocks/lib/vector_to_streams_impl.cc)
- [gr-blocks/lib/vector_to_streams_impl.h](gr-blocks/lib/vector_to_streams_impl.h)
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)

</details>



This document provides an overview of GNU Radio's signal processing library modules and their role in the system architecture. Signal processing modules are collections of blocks that implement domain-specific functionality, built on top of the [GNU Radio Runtime](#2) layer. Each module is a separate shared library with C++ implementations, Python bindings, and [GRC](#3) block definitions.

## Module Architecture Overview

Signal processing modules in GNU Radio follow a consistent architectural pattern. Each module is compiled as a separate shared library (e.g., `libgnuradio-blocks.so`, `libgnuradio-filter.so`) that links against the core `gnuradio-runtime` library and provides signal processing blocks for specific domains.

**Module Architecture Diagram**
```mermaid
graph TB
    subgraph "Application Layer"
        PythonApp["Python Flowgraph<br/>from gnuradio import blocks, filter, digital"]
        GRCApp["GRC Flowgraph<br/>YAML Block Definitions"]
    end
    
    subgraph "Signal Processing Modules"
        GRBlocks["gr-blocks<br/>libgnuradio-blocks.so"]
        GRFilter["gr-filter<br/>libgnuradio-filter.so"]
        GRDigital["gr-digital<br/>libgnuradio-digital.so"]
        GRAnalog["gr-analog<br/>libgnuradio-analog.so"]
        GRFFT["gr-fft<br/>libgnuradio-fft.so"]
        GROther["50+ Other Modules<br/>gr-uhd, gr-qtgui, etc."]
    end
    
    subgraph "Core Runtime"
        Runtime["gnuradio-runtime<br/>libgnuradio-runtime.so<br/>block, buffer, scheduler"]
        PMT["gnuradio-pmt<br/>libgnuradio-pmt.so"]
    end
    
    subgraph "External Dependencies"
        Volk["Volk<br/>SIMD Kernels"]
        Boost["Boost<br/>Threading, etc."]
        Spdlog["spdlog<br/>Logging"]
    end
    
    PythonApp --> GRBlocks
    PythonApp --> GRFilter
    GRCApp --> GRBlocks
    GRCApp --> GRFilter
    
    GRBlocks --> Runtime
    GRFilter --> Runtime
    GRDigital --> Runtime
    GRAnalog --> Runtime
    GRFFT --> Runtime
    GROther --> Runtime
    
    Runtime --> PMT
    Runtime --> Volk
    Runtime --> Boost
    Runtime --> Spdlog
```

Sources: [CMakeLists.txt:422-452](), [gnuradio-runtime/lib/CMakeLists.txt:52-140]()

Each module provides:
- **C++ Library**: Block implementations inheriting from runtime base classes
- **Header Files**: Public API installed to `${GR_INCLUDE_DIR}/gnuradio/<module>`
- **Python Bindings**: Generated via pybind11, installed to `gnuradio.<module>`
- **GRC Blocks**: YAML definitions installed to `${GRC_BLOCKS_DIR}`
- **CMake Config**: Package configuration for downstream projects

Sources: [gr-blocks/lib/CMakeLists.txt:174-209](), [cmake/Modules/GrMiscUtils.cmake:57-89]()

## Complete Module Inventory

GNU Radio includes the following signal processing modules, each built as a separate library. The modules are added to the build system in [CMakeLists.txt:422-452]().

**Core Signal Processing Modules**

| Module | Library Name | Purpose | Key Components |
|--------|-------------|---------|----------------|
| **gr-blocks** | libgnuradio-blocks.so | Fundamental operations | File I/O, math operations, type conversions, stream manipulation (150+ blocks) |
| **gr-filter** | libgnuradio-filter.so | Filtering and resampling | FIR/IIR filters, rational/arbitrary resamplers, filter design |
| **gr-fft** | libgnuradio-fft.so | FFT operations | Forward/inverse FFT, window functions |
| **gr-analog** | libgnuradio-analog.so | Analog modulation | AM/FM/PM modulators, PLLs, AGC, noise sources, VCOs |
| **gr-digital** | libgnuradio-digital.so | Digital communications | PSK/QAM/FSK modulators, timing/carrier recovery, equalizers, OFDM |

**Forward Error Correction and Channel Models**

| Module | Library Name | Purpose | Key Components |
|--------|-------------|---------|----------------|
| **gr-fec** | libgnuradio-fec.so | Error correction codes | LDPC, convolutional codes, Viterbi, turbo codes |
| **gr-trellis** | libgnuradio-trellis.so | Trellis-coded modulation | Viterbi, BCJR algorithms, FSM-based coding |
| **gr-channels** | libgnuradio-channels.so | Channel simulation | Fading models, AWGN, selective fading, impairments |

**Hardware and I/O Modules**

| Module | Library Name | Purpose | Key Components |
|--------|-------------|---------|----------------|
| **gr-uhd** | libgnuradio-uhd.so | USRP hardware interface | USRP source/sink blocks, multi-channel support |
| **gr-audio** | libgnuradio-audio.so | Audio device I/O | Platform-specific audio sources/sinks |
| **gr-iio** | libgnuradio-iio.so | Industrial I/O devices | Linux IIO device support |
| **gr-soapy** | libgnuradio-soapy.so | SoapySDR devices | Generic SDR hardware abstraction |
| **gr-network** | libgnuradio-network.so | Network I/O | TCP/UDP sources and sinks |
| **gr-zeromq** | libgnuradio-zeromq.so | ZeroMQ messaging | Pub/sub, push/pull, req/rep patterns |

**Visualization and User Interface**

| Module | Library Name | Purpose | Key Components |
|--------|-------------|---------|----------------|
| **gr-qtgui** | libgnuradio-qtgui.so | Qt-based visualization | Time/frequency/waterfall/constellation plots |
| **gr-video-sdl** | libgnuradio-video-sdl.so | SDL video output | Video sink blocks |

**Specialized Protocols and Standards**

| Module | Library Name | Purpose | Key Components |
|--------|-------------|---------|----------------|
| **gr-dtv** | libgnuradio-dtv.so | Digital television | ATSC, DVB-T/T2, DVB-S/S2 standards |
| **gr-pdu** | libgnuradio-pdu.so | Protocol Data Units | PDU manipulation and routing |
| **gr-vocoder** | libgnuradio-vocoder.so | Voice codecs | GSM, CVSD, codec2, freedv |
| **gr-wavelet** | libgnuradio-wavelet.so | Wavelet transforms | Wavelet processing blocks |

**Development Utilities**

| Module | Library Name | Purpose | Key Components |
|--------|-------------|---------|----------------|
| **grc** | N/A (Python-only) | GNU Radio Companion | Flowgraph editor, code generation |
| **gr-utils** | N/A (Python scripts) | Utility scripts | `grcc`, `gr_modtool`, `gr_plot_*` |

Sources: [CMakeLists.txt:429-451](), [gr-blocks/lib/CMakeLists.txt:23-168]()

## Module Build System Integration

Each signal processing module follows a standardized CMake build structure that integrates with the GNU Radio build system. Understanding this structure is essential for both using and developing GNU Radio modules.

**Module CMake Structure Diagram**
```mermaid
graph TB
    subgraph "Root CMakeLists.txt"
        RootCMake["CMakeLists.txt<br/>Project Configuration"]
        AddModules["add_subdirectory calls<br/>Lines 429-451"]
    end
    
    subgraph "Module: gr-blocks"
        ModCMake["gr-blocks/CMakeLists.txt<br/>Module Configuration"]
        LibCMake["gr-blocks/lib/CMakeLists.txt<br/>Library Build"]
        PyCMake["gr-blocks/python/CMakeLists.txt<br/>Python Bindings"]
        GRCCMake["gr-blocks/grc/CMakeLists.txt<br/>Block Definitions"]
        
        LibSources["150+ C++ Source Files<br/>Block Implementations"]
        LibTarget["add_library(gnuradio-blocks)"]
        LibInstall["gr_library_foo()"]
        
        PyBindings["pybind11 Bindings<br/>Python Interface"]
        
        GRCBlocks["YAML Block Definitions<br/>GRC Interface"]
    end
    
    subgraph "Installed Artifacts"
        SharedLib["${GR_LIBRARY_DIR}/<br/>libgnuradio-blocks.so"]
        Headers["${GR_INCLUDE_DIR}/<br/>gnuradio/blocks/"]
        PyModule["${GR_PYTHON_DIR}/<br/>gnuradio/blocks/"]
        GRCDefs["${GRC_BLOCKS_DIR}/"]
        PkgConfig["${GR_LIBRARY_DIR}/pkgconfig/<br/>gnuradio-blocks.pc"]
        CMakeConfig["${GR_CMAKE_DIR}/<br/>gnuradio-blocksConfig.cmake"]
    end
    
    RootCMake --> AddModules
    AddModules --> ModCMake
    ModCMake --> LibCMake
    ModCMake --> PyCMake
    ModCMake --> GRCCMake
    
    LibCMake --> LibSources
    LibSources --> LibTarget
    LibTarget --> LibInstall
    
    LibInstall --> SharedLib
    LibInstall --> Headers
    LibInstall --> PkgConfig
    LibInstall --> CMakeConfig
    
    PyCMake --> PyBindings
    PyBindings --> PyModule
    
    GRCCMake --> GRCBlocks
    GRCBlocks --> GRCDefs
```

Sources: [CMakeLists.txt:429-451](), [gr-blocks/lib/CMakeLists.txt:1-239](), [cmake/Modules/GrMiscUtils.cmake:57-89]()

### Module Dependencies

All signal processing modules depend on `gnuradio-runtime`, which provides the core block framework. Modules may also depend on each other. For example:

```cmake
target_link_libraries(gnuradio-blocks PUBLIC gnuradio-runtime Volk::volk)
```

Sources: [gr-blocks/lib/CMakeLists.txt:176]()

The runtime library itself depends on:
- **gnuradio-pmt**: Polymorphic Message Type system
- **Volk**: Vector-optimized kernels for SIMD operations
- **Boost**: Threading and program options
- **spdlog**: Structured logging

Sources: [gnuradio-runtime/lib/CMakeLists.txt:130-140]()

### Package Configuration Files

Each module generates two types of package configuration:

1. **pkg-config (.pc files)**: For traditional Unix-style discovery
   ```
   ${GR_LIBRARY_DIR}/pkgconfig/gnuradio-blocks.pc
   ```

2. **CMake Config files**: For CMake-based projects
   ```
   ${GR_CMAKE_DIR}/gnuradio-blocksConfig.cmake
   ${GR_CMAKE_DIR}/gnuradio-blocksTargets.cmake
   ```

These allow downstream projects to find and link against GNU Radio modules using:
```cmake
find_package(Gnuradio COMPONENTS blocks filter digital)
```

Sources: [cmake/Modules/GrMiscUtils.cmake:78-88](), [gnuradio-runtime/gnuradio-runtime.pc.in:1-12]()

## Module Implementation Patterns

Signal processing modules follow consistent implementation patterns. This section illustrates the typical structure using examples from the gr-blocks module.

**Typical Block Implementation Structure**
```mermaid
graph TB
    subgraph "Public Header (include/gnuradio/blocks/)"
        PubHeader["uchar_to_float.h<br/>Public Interface<br/>make() factory method"]
    end
    
    subgraph "Implementation Header (lib/)"
        ImplHeader["uchar_to_float_impl.h<br/>Private Implementation<br/>class uchar_to_float_impl"]
    end
    
    subgraph "Implementation Source (lib/)"
        ImplSource["uchar_to_float_impl.cc<br/>Block Logic<br/>work() method"]
        Helper["uchar_array_to_float.cc<br/>Helper Functions<br/>VOLK-optimized"]
    end
    
    subgraph "Python Bindings (python/bindings/)"
        PyBind["uchar_to_float_python.cc<br/>pybind11 Wrapper"]
    end
    
    subgraph "GRC Definition (grc/)"
        GRCBlock["blocks_uchar_to_float.block.yml<br/>GRC Parameters<br/>Port Definitions"]
    end
    
    PubHeader --> ImplHeader
    ImplHeader --> ImplSource
    ImplSource --> Helper
    PubHeader --> PyBind
    PubHeader --> GRCBlock
```

Sources: [gr-blocks/lib/uchar_to_float_impl.h:1-34](), [gr-blocks/lib/uchar_to_float_impl.cc:1-48](), [gr-blocks/lib/uchar_array_to_float.h:1-23](), [gr-blocks/lib/uchar_array_to_float.cc:1-28]()

### Example: Type Conversion Block

The `uchar_to_float` block demonstrates a typical `sync_block` implementation:

**Block Class Definition** [gr-blocks/lib/uchar_to_float_impl.h:19-28]():
```cpp
class uchar_to_float_impl : public uchar_to_float
{
public:
    uchar_to_float_impl();
    
    int work(int noutput_items,
             gr_vector_const_void_star& input_items,
             gr_vector_void_star& output_items) override;
};
```

**Block Implementation** [gr-blocks/lib/uchar_to_float_impl.cc:27-44]():
- Inherits from `sync_block` (1:1 input/output ratio)
- Defines I/O signatures in constructor
- Implements `work()` method to process samples
- May use VOLK-optimized helper functions

Sources: [gr-blocks/lib/uchar_to_float_impl.h:1-34](), [gr-blocks/lib/uchar_to_float_impl.cc:1-48]()

### Example: Stream Manipulation Block

The `vector_to_streams` block shows a more complex pattern with multiple output streams:

**Block Implementation** [gr-blocks/lib/vector_to_streams_impl.cc:26-32]():
- Input signature: 1 input with `nstreams * itemsize` 
- Output signature: `nstreams` outputs with `itemsize`
- Work function deinterleaves vector into separate streams

Sources: [gr-blocks/lib/vector_to_streams_impl.h:1-33](), [gr-blocks/lib/vector_to_streams_impl.cc:1-56]()

The counterpart `vector_to_stream` block uses `sync_interpolator` to convert a vector input into a stream [gr-blocks/lib/vector_to_stream_impl.cc:26-32]().

Sources: [gr-blocks/lib/vector_to_stream_impl.h:1-33](), [gr-blocks/lib/vector_to_stream_impl.cc:1-50]()

## Module Interaction Patterns

Signal processing modules are designed to work together in flowgraphs. The following patterns illustrate common module interactions.

**Multi-Module Signal Processing Chain**
```mermaid
graph LR
    subgraph "Source Modules"
        UHDSrc["gr-uhd<br/>usrp_source<br/>Hardware RF Input"]
        FileSrc["gr-blocks<br/>file_source<br/>Recorded Data"]
    end
    
    subgraph "Signal Conditioning"
        FIR["gr-filter<br/>fir_filter_ccf<br/>Channel Selection"]
        Resamp["gr-filter<br/>rational_resampler<br/>Rate Conversion"]
        AGC["gr-analog<br/>agc_cc<br/>Gain Control"]
    end
    
    subgraph "Demodulation"
        Sync["gr-digital<br/>pfb_clock_sync<br/>Timing Recovery"]
        Demod["gr-digital<br/>psk_demod<br/>Symbol Decisions"]
    end
    
    subgraph "Decoding"
        FEC["gr-fec<br/>decoder<br/>Error Correction"]
    end
    
    subgraph "Output"
        QtGUI["gr-qtgui<br/>time_sink_c<br/>Visualization"]
        FileSink["gr-blocks<br/>file_sink<br/>Save Results"]
    end
    
    UHDSrc --> FIR
    FileSrc --> FIR
    FIR --> Resamp
    Resamp --> AGC
    AGC --> Sync
    AGC --> QtGUI
    Sync --> Demod
    Demod --> FEC
    FEC --> FileSink
```

Sources: [CMakeLists.txt:429-451]()

### Example: Digital Receiver Chain

A typical digital communications receiver uses modules in sequence:

1. **gr-uhd**: Hardware interface (`usrp_source`)
2. **gr-filter**: Channel selection and decimation (`fir_filter`, `rational_resampler`)
3. **gr-analog**: AGC for amplitude normalization (`agc_cc`)
4. **gr-digital**: Timing and carrier recovery (`clock_sync`, `costas_loop`)
5. **gr-digital**: Demodulation (`constellation_decoder`)
6. **gr-fec**: Error correction decoding (`cc_decoder`, `ldpc_decoder`)
7. **gr-blocks**: Output to file or further processing (`file_sink`)
8. **gr-qtgui**: Real-time visualization (`constellation_sink`, `time_sink`)

Sources: [CMakeLists.txt:429-451]()

## Python Bindings and GRC Integration

Signal processing modules expose their blocks to Python and GRC through a multi-step process involving pybind11 bindings and YAML block definitions.

**Python Bindings Architecture**
```mermaid
graph TB
    subgraph "C++ Implementation"
        CppBlock["Block C++ Class<br/>gr-blocks/lib/"]
        CppHeader["Public Header<br/>gr-blocks/include/"]
    end
    
    subgraph "Python Bindings Generation"
        BindFile["*_python.cc<br/>pybind11 Wrapper"]
        BindCMake["bindings/CMakeLists.txt<br/>gr_pybind_make_check_hash"]
        MainBind["python_bindings.cc<br/>PYBIND11_MODULE"]
    end
    
    subgraph "Python Module"
        SoLib["blocks_python.so<br/>Compiled Extension"]
        PyInit["__init__.py<br/>Python Package"]
    end
    
    subgraph "GRC Integration"
        YAMLDef["*.block.yml<br/>Block Definition"]
        GRCTree["blocks.tree.yml<br/>Block Organization"]
    end
    
    subgraph "User Access"
        PyCode["from gnuradio import blocks<br/>b = blocks.uchar_to_float()"]
        GRCCanvas["GRC Block Canvas<br/>Drag-and-Drop Blocks"]
    end
    
    CppHeader --> BindFile
    CppBlock --> SoLib
    BindFile --> MainBind
    BindCMake --> MainBind
    MainBind --> SoLib
    SoLib --> PyInit
    PyInit --> PyCode
    
    CppHeader --> YAMLDef
    YAMLDef --> GRCTree
    GRCTree --> GRCCanvas
```

Sources: [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-101](), [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:1-213]()

### Pybind11 Binding Generation

Each module's Python bindings are generated using pybind11. The process is managed by the `gr_pybind_make_check_hash` CMake macro [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:91]():

1. Individual binding files are created for each class (e.g., `uchar_to_float_python.cc`)
2. A main binding file includes all individual bindings [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:106-212]()
3. The compiled module is installed as `<module>_python.so`
4. Python package `__init__.py` imports the compiled extension

Sources: [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-101](), [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:1-213]()

### GRC Block Definitions

GRC discovers blocks through YAML definition files that specify:
- Block parameters and their types/defaults
- Input/output port configurations
- Documentation and examples
- Code generation templates

These YAML files are installed to `${GRC_BLOCKS_DIR}` and loaded by GRC at startup.

Sources: [CMakeLists.txt:155]()

## Module Development with gr_modtool

New signal processing modules can be created using `gr_modtool`, which generates the standard module structure. The generated module follows the same patterns as core GNU Radio modules.

**gr_modtool Generated Module Structure**
```mermaid
graph TB
    subgraph "Module Root"
        ModCMake["CMakeLists.txt<br/>Project Configuration"]
        Manifest["MANIFEST.yml<br/>Module Metadata"]
    end
    
    subgraph "Source Directories"
        Include["include/gnuradio/howto/<br/>Public Headers"]
        Lib["lib/<br/>C++ Implementation"]
        Python["python/howto/<br/>Python Code"]
        GRC["grc/<br/>YAML Block Definitions"]
        Apps["apps/<br/>Applications"]
        Examples["examples/<br/>Example Flowgraphs"]
    end
    
    subgraph "Build Configuration"
        CMakeModules["cmake/Modules/<br/>Find Scripts"]
        PkgConfig["gnuradio-howtoConfig.cmake"]
    end
    
    ModCMake --> Include
    ModCMake --> Lib
    ModCMake --> Python
    ModCMake --> GRC
    ModCMake --> Apps
    ModCMake --> Examples
    
    Lib --> PkgConfig
    Include --> PkgConfig
```

Sources: [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:1-157](), [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt:1-2]()

The generated module structure [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:1-157]() includes:

- CMake configuration with version management
- Standard directory layout matching core modules
- Dependency detection for GNU Radio components
- Installation rules for all artifacts
- CMake package configuration generation

Sources: [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:1-157]()

For detailed information on creating blocks within modules, see [gr-blocks Library](#4.1) and [Development and Contributing](#7).

## Conclusion

Signal processing blocks are the fundamental building blocks of GNU Radio applications. They provide a wide range of signal processing capabilities, from basic operations to complex algorithms for specific domains like digital communications, filtering, and more. By combining these blocks in flowgraphs, users can create sophisticated signal processing applications without having to implement low-level algorithms.

For more detailed information on specific block libraries, refer to [Basic Blocks (gr-blocks)](#4.1), [Filter Blocks (gr-filter)](#4.2), and [Digital Communications Blocks (gr-digital)](#4.3).

---

