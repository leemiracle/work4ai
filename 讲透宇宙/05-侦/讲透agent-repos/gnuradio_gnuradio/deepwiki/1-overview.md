<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 1 Overview · fetched 2026-11-19 -->

# Overview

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
- [gnuradio-runtime/include/gnuradio/block.h](gnuradio-runtime/include/gnuradio/block.h)
- [gnuradio-runtime/include/gnuradio/block_detail.h](gnuradio-runtime/include/gnuradio/block_detail.h)
- [gnuradio-runtime/include/gnuradio/buffer.h](gnuradio-runtime/include/gnuradio/buffer.h)
- [gnuradio-runtime/include/gnuradio/buffer_reader.h](gnuradio-runtime/include/gnuradio/buffer_reader.h)
- [gnuradio-runtime/include/gnuradio/flowgraph.h](gnuradio-runtime/include/gnuradio/flowgraph.h)
- [gnuradio-runtime/include/gnuradio/version.h.in](gnuradio-runtime/include/gnuradio/version.h.in)
- [gnuradio-runtime/lib/CMakeLists.txt](gnuradio-runtime/lib/CMakeLists.txt)
- [gnuradio-runtime/lib/block.cc](gnuradio-runtime/lib/block.cc)
- [gnuradio-runtime/lib/block_detail.cc](gnuradio-runtime/lib/block_detail.cc)
- [gnuradio-runtime/lib/block_executor.cc](gnuradio-runtime/lib/block_executor.cc)
- [gnuradio-runtime/lib/buffer.cc](gnuradio-runtime/lib/buffer.cc)
- [gnuradio-runtime/lib/buffer_reader.cc](gnuradio-runtime/lib/buffer_reader.cc)
- [gnuradio-runtime/lib/flat_flowgraph.cc](gnuradio-runtime/lib/flat_flowgraph.cc)
- [gnuradio-runtime/lib/flat_flowgraph.h](gnuradio-runtime/lib/flat_flowgraph.h)
- [gnuradio-runtime/lib/flowgraph.cc](gnuradio-runtime/lib/flowgraph.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt](gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc](gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc)
- [gr-blocks/lib/check_lfsr_32k_s_impl.cc](gr-blocks/lib/check_lfsr_32k_s_impl.cc)
- [gr-blocks/lib/qa_block_tags.cc](gr-blocks/lib/qa_block_tags.cc)
- [gr-iio/lib/pluto_utils.cc](gr-iio/lib/pluto_utils.cc)
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)
- [grc/core/Connection.py](grc/core/Connection.py)
- [grc/core/Constants.py](grc/core/Constants.py)
- [grc/core/FlowGraph.py](grc/core/FlowGraph.py)
- [grc/core/Messages.py](grc/core/Messages.py)
- [grc/core/generator/Generator.py](grc/core/generator/Generator.py)
- [grc/core/platform.py](grc/core/platform.py)
- [grc/core/utils/__init__.py](grc/core/utils/__init__.py)
- [grc/core/utils/expr_utils.py](grc/core/utils/expr_utils.py)
- [grc/gui/Actions.py](grc/gui/Actions.py)
- [grc/gui/Application.py](grc/gui/Application.py)
- [grc/gui/Bars.py](grc/gui/Bars.py)
- [grc/gui/BlockTreeWindow.py](grc/gui/BlockTreeWindow.py)
- [grc/gui/Constants.py](grc/gui/Constants.py)
- [grc/gui/Dialogs.py](grc/gui/Dialogs.py)
- [grc/gui/DrawingArea.py](grc/gui/DrawingArea.py)
- [grc/gui/Executor.py](grc/gui/Executor.py)
- [grc/gui/FileDialogs.py](grc/gui/FileDialogs.py)
- [grc/gui/MainWindow.py](grc/gui/MainWindow.py)
- [grc/gui/ParamWidgets.py](grc/gui/ParamWidgets.py)
- [grc/gui/Platform.py](grc/gui/Platform.py)
- [grc/gui/PropsDialog.py](grc/gui/PropsDialog.py)
- [grc/gui/Utils.py](grc/gui/Utils.py)
- [grc/gui/VariableEditor.py](grc/gui/VariableEditor.py)
- [grc/gui/canvas/__init__.py](grc/gui/canvas/__init__.py)
- [grc/gui/canvas/block.py](grc/gui/canvas/block.py)
- [grc/gui/canvas/colors.py](grc/gui/canvas/colors.py)
- [grc/gui/canvas/connection.py](grc/gui/canvas/connection.py)
- [grc/gui/canvas/drawable.py](grc/gui/canvas/drawable.py)
- [grc/gui/canvas/flowgraph.py](grc/gui/canvas/flowgraph.py)
- [grc/gui/canvas/param.py](grc/gui/canvas/param.py)
- [grc/gui/canvas/port.py](grc/gui/canvas/port.py)

</details>



GNU Radio is a free and open-source software development toolkit that provides signal processing blocks to implement software-defined radios and signal processing systems. It enables users to design, simulate, and deploy signal processing applications without requiring specialized hardware.

This overview introduces the core concepts, architecture, and components of the GNU Radio framework. For more detailed information about specific subsystems, please refer to their respective sections in this documentation.

## What is GNU Radio?

GNU Radio is a signal processing runtime and development toolkit that allows users to create software-defined radios (SDRs) and general signal processing applications. It was originally developed for wireless communications but has expanded to serve a wider range of domains including:

- Software-defined radio implementations
- Digital communications research
- Signal processing education
- Radio astronomy
- High-energy particle physics
- Astrophysics

The framework follows a block-based processing model where signal processing components can be connected into flowgraphs to create complex applications.

Sources: [README.md:28-33]()

## System Architecture

GNU Radio is organized into distinct architectural layers that separate concerns and enable modular development:

### Layered Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        GRC_GTK["grc/gui/<br/>ActionHandler.py<br/>Application.py"]
        GRC_QT["grc/gui_qt/<br/>MainWindow<br/>FlowgraphScene"]
        Apps["gr-uhd/apps/<br/>uhd_fft<br/>uhd_siggen"]
    end
    
    subgraph "Design & Generation Layer"
        Platform["grc/core/platform.py<br/>Platform class"]
        FlowGraph["grc/core/FlowGraph.py"]
        Generator["grc/core/generator/<br/>Generator.py"]
        BlockDefs["*.block.yml files<br/>Block Definitions"]
    end
    
    subgraph "Runtime Layer"
        GR_Runtime["gnuradio-runtime/lib/<br/>block.cc, buffer.cc<br/>scheduler_tpb.cc"]
        TopBlock["gr::top_block<br/>gr::hier_block2"]
    end
    
    subgraph "Signal Processing Libraries"
        GR_Blocks["gr-blocks/<br/>basic operations"]
        GR_UHD["gr-uhd/<br/>usrp_source_impl<br/>usrp_sink_impl"]
        GR_QtGUI["gr-qtgui/<br/>time_sink_c_impl<br/>freq_sink_c_impl"]
        Other["gr-fft, gr-filter<br/>gr-digital, gr-analog"]
    end
    
    subgraph "External Dependencies"
        UHD["UHD Library<br/>multi_usrp"]
        Qt["Qt5 Framework"]
        Volk["Volk Library"]
        Boost["Boost Libraries"]
    end
    
    GRC_GTK --> Platform
    GRC_QT --> Platform
    Apps --> TopBlock
    
    Platform --> Generator
    Platform --> BlockDefs
    Generator --> TopBlock
    
    TopBlock --> GR_Runtime
    
    GR_Runtime --> GR_Blocks
    GR_Runtime --> GR_UHD
    GR_Runtime --> GR_QtGUI
    GR_Runtime --> Other
    
    GR_UHD --> UHD
    GR_QtGUI --> Qt
    GR_Runtime --> Volk
    GR_Runtime --> Boost
```

**User Interface Layer**: Provides multiple entry points for users. The GRC GUI implementations ([grc/gui/Application.py]()) and [grc/gui_qt/components/window.py]() offer visual flowgraph design. Command-line applications like [gr-uhd/apps/uhd_fft]() provide direct Python script interfaces.

**Design & Generation Layer**: The [grc/core/platform.py]() `Platform` class loads block definitions from YAML files and manages the block library. The `FlowGraph` class ([grc/core/FlowGraph.py]()) represents the data model, and the `Generator` ([grc/core/generator/Generator.py]()) transforms flowgraphs into executable Python code via Mako templates.

**Runtime Layer**: The C++ runtime core ([gnuradio-runtime/lib/]()) implements the block execution framework. Classes like `gr::block` ([gnuradio-runtime/lib/block.cc]()), `gr::buffer` ([gnuradio-runtime/lib/buffer.cc]()), and `scheduler_tpb` ([gnuradio-runtime/lib/scheduler_tpb.cc]()) manage signal flow and execution.

**Signal Processing Libraries**: Domain-specific modules ([CMakeLists.txt:429-451]()) provide blocks for various applications. Each module (gr-blocks, gr-uhd, gr-qtgui, etc.) contains C++ implementations with Python bindings.

**External Dependencies**: GNU Radio relies on libraries like UHD for hardware support, Qt for visualization, Volk for SIMD optimization, and Boost for system abstractions.

Sources: [CMakeLists.txt:424-451](), [grc/gui/Application.py:1-95](), [grc/core/platform.py:34-62](), [grc/core/FlowGraph.py:25-53](), [gnuradio-runtime/lib/CMakeLists.txt:52-105]()

## Core Components

### gnuradio-runtime

The `gnuradio-runtime` module ([gnuradio-runtime/lib/CMakeLists.txt:52-105]()) provides the C++ core that executes flowgraphs:

**Block Framework**: The `gr::block` class ([gnuradio-runtime/lib/block.cc:34-64]()) defines the interface for signal processing blocks. Key methods include:
- `forecast()`: Estimates input requirements given output requests
- `general_work()`: Performs actual signal processing
- `consume()` and `produce()`: Manage data flow between blocks

Specialized block types inherit from `gr::block`:
- `gr::sync_block`: 1:1 input/output relationship
- `gr::sync_decimator`: N:1 decimation
- `gr::sync_interpolator`: 1:N interpolation
- `gr::tagged_stream_block`: Processes tagged packet streams

**Buffer System**: The `gr::buffer` class ([gnuradio-runtime/lib/buffer.cc:1-250]()) manages memory and data transfer. Each output port has a buffer, and each input port has a `gr::buffer_reader` ([gnuradio-runtime/lib/buffer_reader.cc]()) for reading. Buffers can be circular ([gnuradio-runtime/lib/buffer_double_mapped.cc]()) or single-mapped ([gnuradio-runtime/lib/buffer_single_mapped.cc]()) depending on platform support.

**Scheduler**: The runtime includes two scheduler implementations:
- **Thread-Per-Block (TPB)**: `scheduler_tpb` ([gnuradio-runtime/lib/scheduler_tpb.cc]()) creates one thread per block via `block_executor` ([gnuradio-runtime/lib/block_executor.cc]())
- **Single-Threaded Scheduler (STS)**: Executes all blocks in a single thread

The `flat_flowgraph` class ([gnuradio-runtime/lib/flat_flowgraph.cc]()) flattens hierarchical flowgraphs into an executable form.

**Block Hierarchy and Execution**

```mermaid
graph TB
    BasicBlock["gr::basic_block<br/>(gnuradio-runtime/include/<br/>gnuradio/basic_block.h)"]
    Block["gr::block<br/>(block.h, block.cc)<br/>forecast(), general_work()"]
    SyncBlock["gr::sync_block<br/>(sync_block.cc)"]
    DecimBlock["gr::sync_decimator<br/>(sync_decimator.cc)"]
    InterpBlock["gr::sync_interpolator<br/>(sync_interpolator.cc)"]
    TSBlock["gr::tagged_stream_block<br/>(tagged_stream_block.cc)"]
    
    Buffer["gr::buffer<br/>(buffer.cc)<br/>Circular memory"]
    BufReader["gr::buffer_reader<br/>(buffer_reader.cc)<br/>Per-input reader"]
    BlockDetail["gr::block_detail<br/>(block_detail.cc)<br/>Runtime state"]
    
    Scheduler["scheduler_tpb<br/>(scheduler_tpb.cc)"]
    BlockExec["block_executor<br/>(block_executor.cc)<br/>Per-thread executor"]
    FlatFG["flat_flowgraph<br/>(flat_flowgraph.cc)<br/>Flattened topology"]
    
    BasicBlock --> Block
    Block --> SyncBlock
    Block --> DecimBlock
    Block --> InterpBlock
    SyncBlock --> TSBlock
    
    Block -.associated with.-> BlockDetail
    BlockDetail --> Buffer
    Buffer --> BufReader
    
    FlatFG --> Scheduler
    Scheduler --> BlockExec
    BlockExec -.executes.-> Block
```

Sources: [gnuradio-runtime/lib/CMakeLists.txt:52-105](), [gnuradio-runtime/lib/block.cc:34-64](), [gnuradio-runtime/lib/buffer.cc:26-80](), [gnuradio-runtime/lib/scheduler_tpb.cc](), [gnuradio-runtime/lib/block_executor.cc](), [gnuradio-runtime/lib/flat_flowgraph.cc]()

### VOLK (Vector-Optimized Library of Kernels)

VOLK is a library that implements optimized versions of mathematical operations on vectors (one-dimensional arrays). It detects the available SIMD (Single Instruction, Multiple Data) capabilities of the CPU and uses the fastest implementation available. This significantly accelerates signal processing operations.

Sources: [CMakeLists.txt:345-363]()

### Signal Processing Modules

GNU Radio provides signal processing blocks organized into modules, each with its own CMake build configuration ([CMakeLists.txt:429-451]()):

| Module | Path | Key Components | Description |
|--------|------|----------------|-------------|
| gr-blocks | gr-blocks/lib/ | file_source, vector_source, throttle | Basic operations, type conversions, I/O |
| gr-fft | gr-fft/lib/ | fft_vcc, fft_vfc, window | FFT transforms and window functions |
| gr-filter | gr-filter/lib/ | fir_filter, iir_filter, freq_xlating_fir | Filtering and resampling |
| gr-analog | gr-analog/lib/ | sig_source, agc, pll, quadrature_demod | Analog modulation/demodulation |
| gr-digital | gr-digital/lib/ | constellation_decoder, clock_recovery | Digital modulation, synchronization |
| gr-uhd | gr-uhd/lib/ | usrp_source_impl, usrp_sink_impl | USRP hardware interface |
| gr-qtgui | gr-qtgui/lib/ | time_sink_c_impl, freq_sink_c_impl | Qt-based visualization |
| gr-audio | gr-audio/lib/ | audio_source, audio_sink | Audio device interfaces |

Each module follows a common structure:
- `lib/` directory contains C++ implementations (`*_impl.cc` files)
- `include/<module>/` contains public header files
- `python/<module>/` contains Python bindings and pure-Python blocks
- `grc/` contains block definition YAML files

**Module Build Structure**

```mermaid
graph TB
    RootCMake["CMakeLists.txt<br/>(Root)"]
    
    ModuleCMake["gr-blocks/CMakeLists.txt<br/>(Module Configuration)"]
    LibCMake["gr-blocks/lib/CMakeLists.txt<br/>(Library Build)"]
    PythonCMake["gr-blocks/python/CMakeLists.txt<br/>(Python Bindings)"]
    
    LibSources["lib/*.cc<br/>(C++ Implementations)"]
    Headers["include/gnuradio/blocks/*.h<br/>(Public API)"]
    Bindings["python/blocks/bindings/*.cc<br/>(pybind11 Wrappers)"]
    YAMLs["grc/*.block.yml<br/>(Block Definitions)"]
    
    SharedLib["libgnuradio-blocks.so<br/>(Shared Library)"]
    PythonModule["gnuradio.blocks<br/>(Python Module)"]
    
    RootCMake -->|add_subdirectory| ModuleCMake
    ModuleCMake --> LibCMake
    ModuleCMake --> PythonCMake
    
    LibCMake --> LibSources
    LibCMake --> Headers
    LibSources --> SharedLib
    
    PythonCMake --> Bindings
    Bindings --> PythonModule
    SharedLib --> PythonModule
    
    YAMLs -.referenced by.-> PythonModule
```

Sources: [CMakeLists.txt:429-451](), [gnuradio-runtime/lib/CMakeLists.txt:52-105](), [grc/core/platform.py:80-130]()

## User Interfaces

### GNU Radio Companion (GRC)

GNU Radio Companion is the visual flowgraph design tool. It has two GUI implementations (GTK and Qt) that share a common core.

**GRC Workflow: Design to Execution**

```mermaid
sequenceDiagram
    participant User
    participant GUI as "MainWindow<br/>(Application.py)"
    participant Platform as "Platform<br/>(platform.py)"
    participant FlowGraph as "FlowGraph<br/>(FlowGraph.py)"
    participant Generator as "Generator<br/>(Generator.py)"
    participant Python as "Python Subprocess"
    participant Runtime as "gr::top_block<br/>(C++ Runtime)"
    
    User->>GUI: Open/Create .grc file
    GUI->>Platform: Load block definitions (YAML)
    Platform-->>GUI: Block library
    User->>GUI: Drag blocks, connect ports
    GUI->>FlowGraph: validate()
    FlowGraph-->>GUI: Validation results
    
    User->>GUI: Generate (F5)
    GUI->>Generator: generate()
    Generator->>Generator: Render Mako templates
    Generator->>Generator: Write .py file
    
    User->>GUI: Execute (F6)
    GUI->>Python: subprocess.Popen()
    Python->>Runtime: Instantiate top_block
    Runtime->>Runtime: Create blocks, buffers
    Runtime->>Runtime: Start scheduler
    
    loop "Signal Processing"
        Runtime->>Runtime: Execute block work()
    end
    
    User->>GUI: Kill (F7)
    GUI->>Python: Terminate
    Python->>Runtime: stop()
```

The `Application` class ([grc/gui/Application.py:31-106]()) handles user actions through the action dispatch system ([grc/gui/Actions.py:132-230]()). The `MainWindow` ([grc/gui/MainWindow.py:33-149]()) contains the block tree ([grc/gui/BlockTreeWindow.py:49-126]()), flowgraph canvas, variable editor ([grc/gui/VariableEditor.py]()), and console.

The `Platform` class ([grc/core/platform.py:34-89]()) loads block definitions from YAML files and provides factory methods for creating blocks. The `FlowGraph` class ([grc/core/FlowGraph.py:25-53]()) manages blocks and connections, performing validation and namespace management.

Code generation uses the `Generator` class ([grc/core/generator/Generator.py:11-46]()) which applies Mako templates to produce Python scripts. The generated code imports GNU Radio modules and instantiates `gr::top_block` to execute the flowgraph.

Sources: [grc/gui/Application.py:31-106](), [grc/gui/MainWindow.py:33-149](), [grc/core/platform.py:34-89](), [grc/core/FlowGraph.py:25-363](), [grc/core/generator/Generator.py:11-46]()

### Python API

The Python API is the most commonly used interface for developing GNU Radio applications programmatically. It provides Python bindings to the C++ implementation, allowing users to create flowgraphs in Python code.

Sources: [CMakeLists.txt:290-331](), [gnuradio-runtime/CMakeLists.txt:80-85]()

### C++ API

The C++ API provides direct access to the GNU Radio framework for performance-critical applications. It offers the highest performance but requires more development effort compared to Python.

## Build System and Installation

GNU Radio uses CMake ([CMakeLists.txt:25-27]()) with custom modules in [cmake/Modules/]() for dependency management and configuration.

**Build Configuration**

The root [CMakeLists.txt]() orchestrates the build:
- **Version Management** ([CMakeLists.txt:45-52]()): Defines `VERSION_MAJOR`, `VERSION_API`, `VERSION_ABI`, `VERSION_PATCH`
- **Dependency Detection** ([CMakeLists.txt:58-63]()): Locates Boost, Python, VOLK using custom CMake modules
- **Component Registration** ([CMakeLists.txt:321-323]()): Uses `gr_register_component()` to track enabled features
- **Module Building** ([CMakeLists.txt:424-451]()): Adds subdirectories for each module (gnuradio-runtime, gr-blocks, gr-uhd, etc.)

Key CMake modules:
- `GrBoost.cmake`: Finds required Boost components (thread, program_options)
- `GrPython.cmake` ([CMakeLists.txt:283-323]()): Detects Python interpreter, checks for numpy and packaging modules
- `GrComponent.cmake`: Provides `gr_register_component()` for feature tracking
- `GrMiscUtils.cmake` ([cmake/Modules/GrMiscUtils.cmake:1-184]()): Utility functions like `GR_LIBRARY_FOO()` for library installation

**Build Artifacts and Installation**

```mermaid
graph TB
    SourceTree["Source Tree"]
    
    BuildTree["Build Tree<br/>(CMake Binary Dir)"]
    
    CppLibs["C++ Libraries<br/>libgnuradio-*.so"]
    Headers["Public Headers<br/>include/gnuradio/"]
    PyBindings["Python Bindings<br/>pybind11 modules"]
    PyModules["Python Modules<br/>gnuradio/*"]
    CMakeConfigs["CMake Configs<br/>*Config.cmake"]
    PkgConfigs["Pkg-config<br/>*.pc"]
    
    InstallPrefix["Install Prefix<br/>(/usr/local or CMAKE_INSTALL_PREFIX)"]
    LibDir["lib/<br/>Shared libraries"]
    IncludeDir["include/<br/>Header files"]
    PythonSiteDir["lib/python3.x/site-packages/<br/>Python modules"]
    CMakeDir["lib/cmake/gnuradio/<br/>CMake configs"]
    
    SourceTree --> BuildTree
    
    BuildTree --> CppLibs
    BuildTree --> Headers
    BuildTree --> PyBindings
    BuildTree --> PyModules
    BuildTree --> CMakeConfigs
    BuildTree --> PkgConfigs
    
    CppLibs --> LibDir
    Headers --> IncludeDir
    PyBindings --> PythonSiteDir
    PyModules --> PythonSiteDir
    CMakeConfigs --> CMakeDir
    PkgConfigs --> LibDir
    
    LibDir --> InstallPrefix
    IncludeDir --> InstallPrefix
    PythonSiteDir --> InstallPrefix
    CMakeDir --> InstallPrefix
```

**Installation Paths** ([CMakeLists.txt:138-160]()): Configurable via CMake cache variables:
- `GR_RUNTIME_DIR`: Binary executables (default: `bin/`)
- `GR_LIBRARY_DIR`: Shared libraries (default: `lib/`)
- `GR_INCLUDE_DIR`: Header files (default: `include/`)
- `GR_CMAKE_DIR`: CMake config files (default: `lib/cmake/gnuradio/`)
- `GR_PKG_DATA_DIR`: Package data files (default: `share/gnuradio/`)
- `GRC_BLOCKS_DIR`: GRC block definitions (default: `share/gnuradio/grc/blocks/`)

**Build Options**:
- `ENABLE_PYTHON`: Enable Python support (requires Python, numpy, pybind11) ([CMakeLists.txt:321-323]())
- `ENABLE_TESTING`: Build unit tests (requires Boost unit_test_framework) ([CMakeLists.txt:63]())
- `ENABLE_PERFORMANCE_COUNTERS`: Enable block performance profiling ([CMakeLists.txt:171-178]())
- `ENABLE_NATIVE`: Build with native CPU optimizations (`-march=native`) ([CMakeLists.txt:360-373]())

Sources: [CMakeLists.txt:25-52](), [CMakeLists.txt:138-160](), [CMakeLists.txt:283-323](), [CMakeLists.txt:424-451](), [cmake/Modules/GrMiscUtils.cmake:56-89]()

## Data Flow and Execution Model

Understanding how data flows through a GNU Radio flowgraph is essential:

**From Python to C++ Execution**

When a Python flowgraph executes:
1. The Python script instantiates a `gr.top_block` (Python wrapper around `gr::top_block`)
2. Blocks are created using factory functions (e.g., `blocks.vector_source_c()`)
3. Connections are made by calling `tb.connect(src, dst)`
4. `tb.start()` triggers the C++ runtime

**Stream Tags**: Metadata attached to specific samples, propagated through the flowgraph:
- Tags have a key (PMT symbol), value (PMT object), and offset (sample number)
- Methods: `add_item_tag()`, `get_tags_in_window()`, `get_tags_in_range()`
- Tag propagation policies: `TPP_DONT`, `TPP_ALL_TO_ALL`, `TPP_ONE_TO_ONE`, `TPP_CUSTOM`

**Message Passing**: Asynchronous communication between blocks:
- Message ports declared with `message_port_register_in()` and `message_port_register_out()`
- Messages sent via `message_port_pub()`, received in handler functions
- Messages are PMT objects (Polymorphic Types for GNU Radio Messages)

Sources: [gnuradio-runtime/lib/block.cc:174-287](), [gnuradio-runtime/include/gnuradio/block.h:243-287]()

## Conclusion

GNU Radio provides a comprehensive framework for signal processing and software-defined radio development. Its modular architecture allows for flexibility and extensibility, while its various interfaces cater to different user preferences and requirements.

For more detailed information about specific components, please refer to the respective sections in this documentation.

---

