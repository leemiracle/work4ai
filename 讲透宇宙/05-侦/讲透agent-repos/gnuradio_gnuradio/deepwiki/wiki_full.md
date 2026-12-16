# Page: Overview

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

# Page: System Architecture

# System Architecture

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
- [gr-blocks/examples/py_snippets_demo.grc](gr-blocks/examples/py_snippets_demo.grc)
- [gr-blocks/grc/blocks_wavfile_source.block.yml](gr-blocks/grc/blocks_wavfile_source.block.yml)
- [gr-blocks/lib/check_lfsr_32k_s_impl.cc](gr-blocks/lib/check_lfsr_32k_s_impl.cc)
- [gr-blocks/lib/qa_block_tags.cc](gr-blocks/lib/qa_block_tags.cc)
- [gr-iio/lib/pluto_utils.cc](gr-iio/lib/pluto_utils.cc)
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)
- [grc/blocks/grc.tree.yml](grc/blocks/grc.tree.yml)
- [grc/blocks/json_config.block.yml](grc/blocks/json_config.block.yml)
- [grc/blocks/message.domain.yml](grc/blocks/message.domain.yml)
- [grc/blocks/options.block.yml](grc/blocks/options.block.yml)
- [grc/blocks/parameter.block.yml](grc/blocks/parameter.block.yml)
- [grc/blocks/snippet.block.yml](grc/blocks/snippet.block.yml)
- [grc/blocks/stream.domain.yml](grc/blocks/stream.domain.yml)
- [grc/blocks/variable.block.yml](grc/blocks/variable.block.yml)
- [grc/blocks/variable_function_probe.block.yml](grc/blocks/variable_function_probe.block.yml)
- [grc/blocks/yaml_config.block.yml](grc/blocks/yaml_config.block.yml)
- [grc/converter/block.py](grc/converter/block.py)
- [grc/core/base.py](grc/core/base.py)
- [grc/core/blocks/_build.py](grc/core/blocks/_build.py)
- [grc/core/blocks/_flags.py](grc/core/blocks/_flags.py)
- [grc/core/blocks/block.py](grc/core/blocks/block.py)
- [grc/core/blocks/dummy.py](grc/core/blocks/dummy.py)
- [grc/core/blocks/embedded_python.py](grc/core/blocks/embedded_python.py)
- [grc/core/blocks/virtual.py](grc/core/blocks/virtual.py)
- [grc/core/generator/FlowGraphProxy.py](grc/core/generator/FlowGraphProxy.py)
- [grc/core/io/yaml.py](grc/core/io/yaml.py)
- [grc/core/params/dtypes.py](grc/core/params/dtypes.py)
- [grc/core/params/param.py](grc/core/params/param.py)
- [grc/core/ports/port.py](grc/core/ports/port.py)
- [grc/core/schema_checker/block.py](grc/core/schema_checker/block.py)
- [grc/core/utils/flow_graph_complexity.py](grc/core/utils/flow_graph_complexity.py)
- [grc/gui/external_editor.py](grc/gui/external_editor.py)
- [grc/tests/test_block_flags.py](grc/tests/test_block_flags.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of GNU Radio's layered architecture, describing how the user interface layer, design/generation layer, runtime execution layer, and signal processing libraries interact. It covers the organization of modules, dependency relationships between components, and the flow of data from visual flowgraph design to signal processing execution.

For information about building GNU Radio from source, see [Installation and Building](#1.2). For detailed runtime execution mechanics, see [GNU Radio Runtime](#2).

---

## Architectural Layers Overview

GNU Radio is organized into four primary architectural layers that provide clear separation of concerns:

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        GRC_GUI["GRC GUI Applications<br/>grc/gui (GTK)<br/>grc/gui_qt (Qt)"]
        CLI_Apps["Command-Line Tools<br/>gr-uhd/apps<br/>gr-utils"]
        Python_API["Python API<br/>Direct block instantiation"]
    end
    
    subgraph Design["Design & Generation Layer"]
        Platform["Platform Core<br/>grc/core/blocks/block.py<br/>grc/core/params/param.py<br/>grc/core/ports/port.py"]
        Generator["Code Generator<br/>grc/core/generator/<br/>FlowGraphProxy"]
        BlockDefs["Block Definitions<br/>*.block.yml files<br/>grc/blocks/"]
    end
    
    subgraph Runtime["Runtime Execution Layer"]
        FlowGraph["flowgraph<br/>gnuradio-runtime/lib/flowgraph.cc"]
        FlatFG["flat_flowgraph<br/>gnuradio-runtime/lib/flat_flowgraph.cc"]
        Scheduler["scheduler_tpb/scheduler_sts<br/>gnuradio-runtime/lib/scheduler*.cc"]
        BlockExec["block_executor<br/>gnuradio-runtime/lib/block_executor.cc"]
    end
    
    subgraph Processing["Signal Processing Layer"]
        BlockClass["block base class<br/>gnuradio-runtime/lib/block.cc"]
        BlockDetail["block_detail<br/>gnuradio-runtime/lib/block_detail.cc"]
        Buffer["buffer/buffer_reader<br/>gnuradio-runtime/lib/buffer.cc"]
        Modules["Processing Modules<br/>gr-blocks/lib/<br/>gr-uhd/lib/<br/>gr-qtgui/lib/"]
    end
    
    GRC_GUI --> Platform
    CLI_Apps --> Runtime
    Python_API --> Runtime
    
    Platform --> Generator
    Platform --> BlockDefs
    Generator --> Runtime
    
    FlowGraph --> FlatFG
    FlatFG --> Scheduler
    Scheduler --> BlockExec
    
    BlockExec --> BlockClass
    BlockClass --> BlockDetail
    BlockDetail --> Buffer
    Modules --> BlockClass
```

**Sources:** [CMakeLists.txt:424-452](), [gnuradio-runtime/lib/block.cc:34-64](), [grc/core/blocks/block.py:33-90](), [gnuradio-runtime/lib/flat_flowgraph.cc:38-66]()

---

## Layer 1: User Interface Layer

The user interface layer provides multiple entry points for creating and executing signal processing flowgraphs.

### GRC Visual Designer

GNU Radio Companion (GRC) offers two GUI implementations:

| Component | Implementation | Key Classes |
|-----------|----------------|-------------|
| **GTK GUI** | `grc/gui/` | `Application`, `ActionHandler`, `MainWindow` |
| **Qt GUI** | `grc/gui_qt/` | `MainWindow`, `FlowgraphScene`, Canvas components |

Both implementations interact with the same core platform logic for flowgraph management and validation.

### Command-Line Applications

Pre-built applications in `gr-uhd/apps/` and `gr-utils/` provide immediate functionality:
- `uhd_fft`: Spectrum analyzer
- `uhd_siggen`: Signal generator  
- `uhd_rx_cfile`: File receiver

### Python API

Direct Python instantiation allows programmatic flowgraph construction without GRC, using classes from `gnuradio.gr` module exposed via pybind11 bindings.

**Sources:** [CMakeLists.txt:426-428](), [grc/core/blocks/block.py:1-90]()

---

## Layer 2: Design and Generation Layer

### Core Platform Classes

The GRC core maintains an object model representing flowgraphs independently of any GUI:

```mermaid
graph TB
    FlowGraph["FlowGraph<br/>grc/core/FlowGraph.py<br/>Container for blocks and connections"]
    Block["Block<br/>grc/core/blocks/block.py<br/>params, sources, sinks"]
    Param["Param<br/>grc/core/params/param.py<br/>dtype, value, evaluate()"]
    Port["Port<br/>grc/core/ports/port.py<br/>dtype, vlen, domain"]
    Connection["Connection<br/>Links source port to sink port"]
    
    FlowGraph -->|"contains"| Block
    Block -->|"has params"| Param
    Block -->|"has sources"| Port
    Block -->|"has sinks"| Port
    FlowGraph -->|"contains"| Connection
    Connection -->|"references"| Port
```

**Key Classes and Responsibilities:**

**`Block` class** ([grc/core/blocks/block.py:33-90]())
- Maintains ordered dictionary of `params` via `collections.OrderedDict`
- Contains lists of `sources` and `sinks` (Port objects)
- Implements `rewrite()` method to adjust port multiplicity
- Implements `validate()` method to check parameter constraints

**`Param` class** ([grc/core/params/param.py:24-107]())
- Stores parameter metadata: `id`, `label`, `dtype`, `default`, `value`
- Implements `evaluate()` method returning typed values ([grc/core/params/param.py:187-289]())
- Validates against `dtype` constraints using validators in [grc/core/params/dtypes.py]()

**`Port` class** ([grc/core/ports/port.py:19-24]())
- Properties: `dtype`, `vlen`, `domain`, `direction`
- Implements port multiplicity for variable number of connections
- Tracks connections via `Connection` objects

### Block Definition System

Block definitions are stored as YAML files throughout the codebase:

```mermaid
graph LR
    YAML["Block YAML Definition<br/>*.block.yml<br/>id, parameters, inputs, outputs"]
    Builder["Block Builder<br/>grc/core/blocks/_build.py<br/>build() function"]
    BlockClass["Block Class<br/>Dynamically created type"]
    
    YAML -->|"parsed by"| Builder
    Builder -->|"creates"| BlockClass
    BlockClass -->|"instances added to"| FlowGraph
```

The `build()` function ([grc/core/blocks/_build.py:21-82]()) dynamically creates block classes:
- Creates new Python type using `type(str(block_id), (Block,), {})`
- Populates `parameters_data`, `inputs_data`, `outputs_data` from YAML
- Configures `templates` (Mako) for code generation
- Sets `flags` for block behavior control

**Example Block Definition Structure:**
```yaml
id: blocks_multiply_xx
label: Multiply
parameters:
  - id: type
    dtype: enum
    options: [complex, float, int, short]
inputs:
  - id: in0
    dtype: ${ type }
    vlen: ${ vlen }
outputs:
  - id: out
    dtype: ${ type }
    vlen: ${ vlen }
templates:
  make: blocks.multiply_vcc(${ vlen })
```

**Sources:** [grc/core/blocks/_build.py:21-140](), [grc/core/blocks/block.py:58-90](), [grc/blocks/options.block.yml:1-40]()

### Code Generation

The code generator transforms the flowgraph object model into executable Python code:

```mermaid
graph TB
    FlowGraph["FlowGraph Object<br/>In-memory representation"]
    Proxy["FlowGraphProxy<br/>grc/core/generator/FlowGraphProxy.py<br/>Adds generation-specific methods"]
    Templates["Mako Templates<br/>Python/C++ code templates<br/>Block-specific"]
    Generator["Generator<br/>Renders templates with context"]
    PythonFile["Generated .py File<br/>Executable flowgraph"]
    
    FlowGraph -->|"wrapped by"| Proxy
    Proxy -->|"provides context to"| Generator
    Templates -->|"used by"| Generator
    Generator -->|"produces"| PythonFile
```

The `FlowGraphProxy` class ([grc/core/generator/FlowGraphProxy.py:12-28]()) wraps the flowgraph to provide generation-specific methods like `get_hier_block_stream_io()`.

**Sources:** [grc/core/generator/FlowGraphProxy.py:12-28](), [grc/core/blocks/_templates.py](), [grc/core/blocks/_build.py:57-82]()

---

## Layer 3: Runtime Execution Layer

The runtime layer executes generated flowgraphs through a sophisticated scheduling and buffer management system.

### Flowgraph Hierarchy

```mermaid
graph TB
    TopBlock["top_block<br/>Python: gnuradio.gr.top_block<br/>C++: gnuradio-runtime/lib/top_block.cc"]
    HierBlock["hier_block2<br/>Hierarchical composition<br/>Flattened before execution"]
    Flowgraph["flowgraph<br/>gnuradio-runtime/lib/flowgraph.cc<br/>Connection graph structure"]
    FlatFG["flat_flowgraph<br/>gnuradio-runtime/lib/flat_flowgraph.cc<br/>Flattened topology<br/>setup_connections()"]
    Scheduler["scheduler<br/>TPB or STS mode<br/>Manages block execution"]
    
    TopBlock -->|"contains"| Flowgraph
    HierBlock -->|"contains"| Flowgraph
    TopBlock -->|"creates"| FlatFG
    FlatFG -->|"used by"| Scheduler
```

**Key Methods:**

**`flowgraph::connect()`** ([gnuradio-runtime/lib/flowgraph.cc]())
- Validates port compatibility
- Creates `edge` objects linking blocks
- Maintains `d_edges` vector

**`flat_flowgraph::setup_connections()`** ([gnuradio-runtime/lib/flat_flowgraph.cc:38-66]())
- Allocates `block_detail` for each block
- Creates buffers between connected blocks
- Establishes buffer readers for inputs

**Sources:** [gnuradio-runtime/lib/flat_flowgraph.cc:38-158](), [gnuradio-runtime/lib/flowgraph.cc:27-34](), [CMakeLists.txt:424-452]()

### Block Infrastructure

The block class hierarchy provides different synchronization patterns:

```mermaid
graph TB
    BasicBlock["basic_block<br/>Base class with ports<br/>message passing support"]
    Block["block<br/>gnuradio-runtime/lib/block.cc<br/>General N:M processing<br/>forecast(), general_work()"]
    SyncBlock["sync_block<br/>1:1 processing<br/>work() method"]
    DecimBlock["sync_decimator<br/>N:1 processing<br/>decimation factor"]
    InterpBlock["sync_interpolator<br/>1:N processing<br/>interpolation factor"]
    
    BasicBlock -->|"inherits"| Block
    Block -->|"specialized by"| SyncBlock
    Block -->|"specialized by"| DecimBlock
    Block -->|"specialized by"| InterpBlock
```

**`block` Class Key Members** ([gnuradio-runtime/lib/block.cc:34-64](), [gnuradio-runtime/include/gnuradio/block.h:64-88]())

| Member | Type | Purpose |
|--------|------|---------|
| `d_output_multiple` | `int` | Output alignment constraint |
| `d_relative_rate` | `double` | Approx. output/input rate |
| `d_mp_relative_rate` | `mpq_class` | Exact rational rate |
| `d_history` | `unsigned` | Input history requirement |
| `d_detail` | `block_detail_sptr` | Execution state |
| `d_max_noutput_items` | `int` | Max items per work() call |

**Key Virtual Methods:**
- `forecast(int noutput_items, gr_vector_int& ninput_items_required)` - Estimate input needs ([gnuradio-runtime/lib/block.cc:93-98]())
- `general_work(...)` - Perform signal processing ([gnuradio-runtime/include/gnuradio/block.h:184-187]())
- `start()` / `stop()` - Lifecycle hooks ([gnuradio-runtime/lib/block.cc:102-104]())

**Sources:** [gnuradio-runtime/lib/block.cc:34-98](), [gnuradio-runtime/include/gnuradio/block.h:32-88]()

### Buffer Management

The buffer system provides efficient data transfer between blocks:

```mermaid
graph TB
    Buffer["buffer<br/>gnuradio-runtime/lib/buffer.cc<br/>Write-side buffer management"]
    BufferReader["buffer_reader<br/>gnuradio-runtime/lib/buffer_reader.cc<br/>Read-side with read pointer"]
    DoubleMapped["buffer_double_mapped<br/>Circular buffer via mmap<br/>Contiguous view of wraparound"]
    SingleMapped["buffer_single_mapped<br/>Linear buffer<br/>Copy on wraparound"]
    
    Buffer -->|"subclassed by"| DoubleMapped
    Buffer -->|"subclassed by"| SingleMapped
    Buffer -->|"creates"| BufferReader
    BufferReader -->|"references"| Buffer
```

**`buffer` Base Class** ([gnuradio-runtime/lib/buffer.cc:57-86](), [gnuradio-runtime/include/gnuradio/buffer.h:66-77]())

Key members:
- `d_base`: Base address of buffer memory
- `d_bufsize`: Size in items
- `d_write_index`: Current write position
- `d_abs_write_offset`: Absolute items written
- `d_readers`: Vector of `buffer_reader*`
- `d_item_tags`: Multimap of stream tags
- `d_buf_map_type`: Double or single mapped

**Buffer Allocation** ([gnuradio-runtime/lib/block.cc:462-552]())
- Default size: 32KB via `GR_FIXED_BUFFER_SIZE`
- Adjusted for `output_multiple`, `max_output_buffer`, `min_output_buffer`
- Considers downstream block requirements (decimation, history)
- Formula: `nitems = s_fixed_buffer_size * 2 / item_size`

**Sources:** [gnuradio-runtime/lib/buffer.cc:57-262](), [gnuradio-runtime/lib/block.cc:462-552](), [gnuradio-runtime/include/gnuradio/buffer.h:66-140]()

### Block Execution and Scheduling

```mermaid
graph TB
    Scheduler["scheduler<br/>Creates per-block threads or<br/>single-threaded execution"]
    BlockExec["block_executor<br/>gnuradio-runtime/lib/block_executor.cc<br/>Per-block execution manager"]
    WorkFunc["Work Function<br/>block::general_work()<br/>or sync_block::work()"]
    Forecast["forecast()<br/>Determine input requirements"]
    Produce["produce()/consume()<br/>Update buffer pointers"]
    
    Scheduler -->|"creates"| BlockExec
    BlockExec -->|"calls"| Forecast
    BlockExec -->|"calls"| WorkFunc
    WorkFunc -->|"calls"| Produce
    BlockExec -->|"manages"| Buffer
    Buffer -->|"provides data to"| WorkFunc
```

**`block_executor` Execution Loop** ([gnuradio-runtime/lib/block_executor.cc:261-400]())

1. **Check space**: `min_available_space()` determines output buffer space ([gnuradio-runtime/lib/block_executor.cc:56-109]())
2. **Forecast**: Call `block::forecast()` to determine input requirements
3. **Execute**: Call `block::general_work()` or specialized work method
4. **Tag propagation**: Based on `tag_propagation_policy_t` ([gnuradio-runtime/lib/block_executor.cc:111-241]())
5. **Update pointers**: Process consume/produce calls

**Scheduler Modes:**
- **TPB (Thread-Per-Block)**: Each block runs in separate thread ([gnuradio-runtime/lib/scheduler_tpb.cc]())
- **STS (Single-Threaded-Scheduler)**: All blocks in one thread

**Sources:** [gnuradio-runtime/lib/block_executor.cc:243-260](), [gnuradio-runtime/lib/block_executor.cc:56-109](), [gnuradio-runtime/lib/block_executor.cc:111-241]()

---

## Layer 4: Signal Processing Libraries

### Module Organization

GNU Radio is organized into functional modules, each providing specialized signal processing blocks:

```mermaid
graph TB
    Runtime["gnuradio-runtime<br/>Core infrastructure<br/>CMakeLists.txt: add_subdirectory"]
    
    Blocks["gr-blocks<br/>Basic operations<br/>Type conversions, math<br/>File I/O, stream ops"]
    
    UHD["gr-uhd<br/>USRP hardware interface<br/>usrp_source_impl<br/>usrp_sink_impl"]
    
    QtGUI["gr-qtgui<br/>Visualization sinks<br/>time_sink_c_impl<br/>freq_sink_c_impl"]
    
    FFT["gr-fft<br/>FFT operations<br/>fft_vcc_impl"]
    
    Filter["gr-filter<br/>FIR/IIR filters<br/>fir_filter_XXX"]
    
    Digital["gr-digital<br/>Digital modulation<br/>PSK, QAM, FSK"]
    
    Analog["gr-analog<br/>Analog modulation<br/>AM, FM, PM"]
    
    Other["50+ Other Modules<br/>gr-audio, gr-channels<br/>gr-trellis, gr-wavelet"]
    
    Runtime -.->|"depends on"| Blocks
    Runtime -.->|"depends on"| UHD
    Runtime -.->|"depends on"| QtGUI
    Blocks -.->|"uses"| Runtime
    UHD -.->|"uses"| Runtime
    QtGUI -.->|"uses"| Runtime
```

**Module Structure (Example: gr-blocks)**

Each module follows a consistent structure:
- `lib/` - C++ implementations
- `include/gnuradio/blocks/` - Public headers  
- `python/blocks/` - Python bindings (pybind11)
- `grc/` - Block YAML definitions
- `examples/` - Example flowgraphs

**Sources:** [CMakeLists.txt:424-452](), [gnuradio-runtime/CMakeLists.txt:1-97]()

### Block Implementation Pattern

Typical block implementation structure:

```mermaid
graph TB
    Header["Public Header<br/>include/gnuradio/blocks/multiply_cc.h<br/>make() factory function<br/>Pure virtual interface"]
    
    ImplHeader["Implementation Header<br/>lib/multiply_cc_impl.h<br/>Inherits sync_block<br/>Private members"]
    
    ImplCC["Implementation<br/>lib/multiply_cc_impl.cc<br/>Constructor<br/>work() method<br/>Private logic"]
    
    Binding["Python Binding<br/>python/blocks/bindings/<br/>multiply_cc_python.cc<br/>pybind11 wrapper"]
    
    YAML["GRC Definition<br/>grc/blocks_multiply_xx.block.yml<br/>Parameters, ports<br/>Templates"]
    
    Header -->|"implemented by"| ImplHeader
    ImplHeader -->|"implemented by"| ImplCC
    ImplCC -->|"exposed via"| Binding
    YAML -->|"references"| Header
```

**Example: `multiply_cc` block structure**
1. Public interface: `include/gnuradio/blocks/multiply_cc.h` with `make()` factory
2. Implementation: `lib/multiply_cc_impl.h` and `lib/multiply_cc_impl.cc`
3. Inherits from `sync_block` for 1:1 processing
4. Implements `work(int noutput_items, ...)` method
5. Python binding: `python/blocks/bindings/multiply_cc_python.cc`
6. GRC definition: `grc/blocks_multiply_xx.block.yml`

**Sources:** [gnuradio-runtime/lib/block.cc:34-64](), [gnuradio-runtime/include/gnuradio/block.h:32-88](), [grc/core/blocks/_build.py:21-82]()

---

## Build System and Dependencies

### CMake Module Structure

The GNU Radio build system uses CMake with a modular architecture:

```mermaid
graph TB
    Root["Root CMakeLists.txt<br/>Project setup<br/>Version management<br/>Global configuration"]
    
    Runtime["gnuradio-runtime/CMakeLists.txt<br/>Core runtime library<br/>Dependencies: Volk, Boost, spdlog"]
    
    RuntimeLib["gnuradio-runtime/lib/CMakeLists.txt<br/>Source files<br/>Link libraries<br/>Install targets"]
    
    Modules["Module CMakeLists.txt<br/>gr-blocks/CMakeLists.txt<br/>gr-uhd/CMakeLists.txt<br/>etc."]
    
    ModuleLib["Module lib/CMakeLists.txt<br/>Block implementations<br/>Tests"]
    
    Python["Python Bindings<br/>python/*/bindings/CMakeLists.txt<br/>pybind11 configuration"]
    
    Root -->|"add_subdirectory"| Runtime
    Root -->|"add_subdirectory"| Modules
    Runtime -->|"add_subdirectory"| RuntimeLib
    Runtime -->|"add_subdirectory"| Python
    Modules -->|"add_subdirectory"| ModuleLib
```

**Root CMakeLists.txt Key Sections** ([CMakeLists.txt:1-506]())

| Lines | Purpose |
|-------|---------|
| 23-52 | Version setup: `VERSION_MAJOR`, `VERSION_API`, `VERSION_ABI` |
| 62-63 | Boost setup and testing support |
| 100 | Compiler settings via `GrCompilerSettings.cmake` |
| 134-168 | Install directories (GR_LIBRARY_DIR, GR_INCLUDE_DIR, etc.) |
| 283-323 | Python support detection |
| 336-355 | VOLK detection and version check |
| 424-452 | Add subdirectories for all modules |
| 466-482 | Install CMake config files |

**Runtime Library Dependencies** ([gnuradio-runtime/lib/CMakeLists.txt:130-140]())
```cmake
target_link_libraries(
    gnuradio-runtime
    PUBLIC
        gnuradio-pmt
        Volk::volk
        Boost::thread
        spdlog::spdlog
        MPLib::mplib
    PRIVATE
        Boost::program_options
        libunwind::libunwind)
```

**Sources:** [CMakeLists.txt:1-506](), [gnuradio-runtime/CMakeLists.txt:1-97](), [gnuradio-runtime/lib/CMakeLists.txt:52-162]()

### Core Dependencies

**Essential External Libraries:**

| Dependency | Purpose | Detection |
|------------|---------|-----------|
| **Volk** | SIMD-optimized kernels | `find_package(Volk)` minimum version check |
| **Boost** | Threading, program options | `GrBoost.cmake`, thread + program_options |
| **spdlog** | Logging infrastructure | `find_package(spdlog CONFIG)` |
| **pybind11** | Python bindings | `find_package(pybind11)` minimum version |
| **MPLIB** | Multi-precision arithmetic (GMP/MPIR) | `find_package(MPLIB)` |
| **UHD** | USRP hardware driver (optional) | gr-uhd module only |
| **Qt5/Qwt** | GUI visualization (optional) | gr-qtgui module only |

**Python Dependencies:**
- `numpy`: Required, version check via `gr_python_check_module()`
- `packaging`: Required for version parsing
- `pygccxml`: Optional, for advanced binding generation

**Sources:** [CMakeLists.txt:58-323](), [gnuradio-runtime/CMakeLists.txt:10-38](), [gnuradio-runtime/lib/CMakeLists.txt:130-160]()

### Python Binding Generation

GNU Radio uses pybind11 to expose C++ classes to Python:

```mermaid
graph LR
    CppClass["C++ Class<br/>gnuradio-runtime/lib/block.cc<br/>gnuradio::block"]
    
    BindingFile["Binding File<br/>python/gnuradio/gr/bindings/block_python.cc<br/>bind_block() function"]
    
    Module["Python Module<br/>gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc<br/>PYBIND11_MODULE"]
    
    PythonClass["Python Class<br/>gnuradio.gr.block<br/>Accessible from Python"]
    
    CppClass -->|"exposed via"| BindingFile
    BindingFile -->|"registered in"| Module
    Module -->|"creates"| PythonClass
```

**Binding File Structure** ([gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc:31-260]())
```cpp
void bind_block(py::module& m)
{
    using block = ::gr::block;
    
    py::class_<block, gr::basic_block, std::shared_ptr<block>>(m, "block", D(block))
        .def("history", &block::history, D(block, history))
        .def("set_history", &block::set_history, py::arg("history"), D(block, set_history))
        // ... more method bindings
}
```

**Module Registration** ([gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:122-135]())
- `PYBIND11_MODULE(gr_python, m)` creates the Python module
- Calls individual `bind_*()` functions for each class
- Imports numpy: `_import_array();`

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc:1-260](), [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:1-150](), [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-100]()

---

## Installation Structure

Upon installation, GNU Radio creates the following directory structure:

**Installed Components:**

| Directory | Contents | CMake Variable |
|-----------|----------|----------------|
| `${prefix}/lib/` | Shared libraries (`libgnuradio-*.so`) | `GR_LIBRARY_DIR` |
| `${prefix}/include/gnuradio/` | C++ header files | `GR_INCLUDE_DIR` |
| `${prefix}/lib/python*/site-packages/` | Python modules | Detected by `GrPython.cmake` |
| `${prefix}/share/gnuradio/grc/blocks/` | GRC block definitions (YAML) | `GRC_BLOCKS_DIR` |
| `${prefix}/lib/cmake/gnuradio/` | CMake config files | `GR_CMAKE_DIR` |
| `${prefix}/lib/pkgconfig/` | pkg-config files | Via `GR_LIBRARY_DIR` |
| `${prefix}/share/gnuradio/examples/` | Example flowgraphs | `GRC_EXAMPLES_DIR` |

**Configuration Files:**
- `${prefix}/etc/gnuradio/conf.d/*.conf` - Runtime preferences
- `gnuradio-runtime.conf` - Core runtime settings
- Module-specific configuration files

**Sources:** [CMakeLists.txt:134-168](), [cmake/Modules/GrMiscUtils.cmake:57-89]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/make-test.yml](.github/workflows/make-test.yml)
- [.github/workflows/pkg-debian.yml](.github/workflows/pkg-debian.yml)
- [.github/workflows/pkg-fedora.yml](.github/workflows/pkg-fedora.yml)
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
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)
- [tools/check_installation_duplicates.bash](tools/check_installation_duplicates.bash)
- [tools/clang_format.py](tools/clang_format.py)
- [tools/collect_coredumps.bash](tools/collect_coredumps.bash)
- [tools/collect_installation.bash](tools/collect_installation.bash)
- [tools/setup_cmake_cache_flags.bash](tools/setup_cmake_cache_flags.bash)
- [tools/template_convert.py](tools/template_convert.py)
- [tox.ini](tox.ini)

</details>



This document describes the various methods for installing GNU Radio on different operating systems, as well as the process of building the software from source code. It covers both binary installation methods for rapid deployment and source build approaches for development or custom configurations.

For information about the overall architecture and design of GNU Radio, see [Architecture](#1.1).

## Installation Methods Overview

GNU Radio can be installed in several ways, depending on your requirements and platform. The following diagram outlines the main installation approaches:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Choose Installation Method"]
        
        B["Pre-built Binary Packages"]
        C["Building from Source"]
        
        A -->|"Quick & Easy"| B
        A -->|"Custom Build/Development"| C
        
        B1["Distribution Package Manager<br/>(apt, yum, pacman, etc.)"]
        B2["Ubuntu PPA<br/>(Personal Package Archive)"]
        B3["Conda Packages"]
        
        B --> B1
        B --> B2
        B --> B3
        
        C1["Direct Source Build<br/>(CMake-based)"]
        C --> C1
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:63-91](), [CMakeLists.txt:8-27]()

## Installing Pre-built Packages

### Linux Distribution Packages

Most Linux distributions include GNU Radio in their package repositories. This is typically the easiest installation method.

```bash
# Debian/Ubuntu
sudo apt install gnuradio

# Fedora
sudo dnf install gnuradio

# Arch Linux
sudo pacman -S gnuradio
```

Sources: [README.md:63-74]()

### Ubuntu PPA

For Ubuntu users who need the latest builds, Personal Package Archives (PPAs) are available:

```bash
# First, uninstall any previous GNU Radio versions
sudo apt remove gnuradio

# Add the PPA for either stable or development version
sudo add-apt-repository ppa:gnuradio/gnuradio-releases  # For stable releases
# OR
sudo add-apt-repository ppa:gnuradio/gnuradio-main  # For latest development code

# Update and install
sudo apt update
sudo apt install gnuradio
```

Sources: [README.md:76-78]()

## Building from Source

Building from source provides complete control over the build configuration and allows for modifying the code. This approach is necessary for developers or users with specific requirements.

### Build Process Overview

The following diagram illustrates the GNU Radio build process:

```mermaid
flowchart TD
    A["Get Source Code<br/>(git clone)"] --> B["Install Dependencies"]
    B --> C["Configure with CMake"]
    C --> D["Compile (make)"]
    D --> E["Install (make install)"]
    
    subgraph "Configuration Options"
        F1["Component Selection<br/>(ENABLE_*)"]
        F2["Build Type<br/>(Release/Debug)"]
        F3["Install Paths"]
    end
    
    C --- F1
    C --- F2
    C --- F3
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [CMakeLists.txt:8-27](), [CMakeLists.txt:129-183](), [README.md:86-88]()

### Dependencies

Before building, you need to ensure all dependencies are installed. The core dependencies are detected and validated during CMake configuration through specialized Find modules.

#### Core Runtime Dependencies

| Dependency | Detection Module | Purpose |
|------------|------------------|---------|
| CMake      | cmake_minimum_required | Build system (version 3.16+) |
| Boost      | GrBoost.cmake | C++ utilities (thread, program_options) |
| VOLK       | find_package(Volk) | Vector-optimized kernels (SIMD) |
| Python     | GrPython.cmake | Python bindings and GRC |
| spdlog     | find_package(spdlog CONFIG) | Structured logging framework |
| pybind11   | find_package(pybind11) | Python/C++ bindings |
| MPLIB      | FindMPLIB.cmake | Multiple precision arithmetic (GMP or MPIR) |

The dependency detection process is handled by [CMakeLists.txt:25](), [CMakeLists.txt:62](), [CMakeLists.txt:283](), [CMakeLists.txt:313-323](), [CMakeLists.txt:340-355](), and [CMakeLists.txt:413-414](). Each module uses `find_package()` or custom Find scripts located in [cmake/Modules/]().

#### Optional Component Dependencies

Additional dependencies are required for specific GNU Radio modules:

| Component | Dependencies | Detection |
|-----------|-------------|-----------|
| gr-uhd | UHD library | ENABLE_GR_UHD |
| gr-qtgui | Qt5, Qwt | ENABLE_GR_QTGUI |
| gr-audio | PortAudio, ALSA, Jack | ENABLE_GR_AUDIO |
| gr-zeromq | ZeroMQ, cppzmq | ENABLE_GR_ZEROMQ |
| ControlPort | Thrift | ENABLE_CTRLPORT_THRIFT |

Sources: [CMakeLists.txt:25](), [CMakeLists.txt:62](), [CMakeLists.txt:283-323](), [CMakeLists.txt:340-355](), [CMakeLists.txt:413-414](), [gnuradio-runtime/CMakeLists.txt:11-14](), [gnuradio-runtime/CMakeLists.txt:25](), [gnuradio-runtime/CMakeLists.txt:50-56]()

### Getting the Source Code

```bash
git clone https://github.com/gnuradio/gnuradio.git
cd gnuradio
```

### Configuring the Build

GNU Radio uses CMake for its build system. The configuration step invokes various CMake modules to detect dependencies, validate compiler settings, and define build targets.

```bash
# Create and move to a build directory (in-tree builds are prevented)
mkdir build
cd build

# Basic configuration
cmake ..

# OR with custom options
cmake -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DENABLE_PYTHON=ON \
      -DENABLE_DOXYGEN=OFF \
      ..
```

#### CMake Configuration Process

The root [CMakeLists.txt:1-506]() orchestrates the configuration through several phases:

1. **Build type validation** ([CMakeLists.txt:16-18](), [CMakeLists.txt:34-36]()) - Defaults to "Release" and validates against allowed types via `GrBuildTypes.cmake`
2. **Version extraction** ([CMakeLists.txt:45-52]()) - Uses `GrVersion.cmake` to extract version from git tags
3. **Compiler configuration** ([CMakeLists.txt:100]()) - Loads `GrCompilerSettings.cmake` to set C++17 standard and warnings
4. **Python detection** ([CMakeLists.txt:283]()) - Invokes `GrPython.cmake` to find Python interpreter and libraries
5. **Component registration** ([CMakeLists.txt:322-323](), [CMakeLists.txt:427-451]()) - Uses `GrComponent.cmake` to enable/disable modules

#### Key Configuration Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| CMAKE_BUILD_TYPE | STRING | Release | Build type: Release, Debug, RelWithDebInfo, Coverage |
| CMAKE_INSTALL_PREFIX | PATH | /usr/local | Installation root directory |
| BUILD_SHARED_LIBS | BOOL | ON | Build shared (.so/.dll) vs static libraries |
| ENABLE_PYTHON | BOOL | auto | Enable Python support (requires pybind11, numpy) |
| ENABLE_TESTING | BOOL | auto | Build test suite (requires Boost unit_test_framework) |
| ENABLE_GNURADIO_RUNTIME | BOOL | ON | Core runtime component (required) |
| ENABLE_GR_* | BOOL | varies | Individual module toggles (gr-blocks, gr-uhd, etc.) |
| ENABLE_DOXYGEN | BOOL | OFF | Generate API documentation |
| ENABLE_PERFORMANCE_COUNTERS | BOOL | ON | Block performance instrumentation |
| ENABLE_NATIVE | BOOL | OFF | Optimize for native CPU (-march=native) |

The complete list of install directories is configured in [CMakeLists.txt:144-168]():

| Directory Variable | Default | Purpose |
|-------------------|---------|---------|
| GR_RUNTIME_DIR | bin | Executables |
| GR_LIBRARY_DIR | lib | Shared libraries |
| GR_INCLUDE_DIR | include | C++ headers |
| GR_DATA_DIR | share | Data files |
| GRC_BLOCKS_DIR | share/gnuradio/grc/blocks | GRC block definitions (YAML) |
| GR_PKG_CONF_DIR | etc/gnuradio/conf.d | Runtime configuration |

Sources: [CMakeLists.txt:9-11](), [CMakeLists.txt:16-18](), [CMakeLists.txt:28](), [CMakeLists.txt:34-36](), [CMakeLists.txt:45-52](), [CMakeLists.txt:100](), [CMakeLists.txt:144-168](), [CMakeLists.txt:171-178](), [CMakeLists.txt:283](), [CMakeLists.txt:322-323](), [CMakeLists.txt:360-373](), [CMakeLists.txt:427-451]()

### Build System Architecture

The GNU Radio build system follows a modular structure with hierarchical CMakeLists.txt files. The root configuration delegates to module-specific configurations through `add_subdirectory()` calls.

#### Build System Hierarchy

```mermaid
flowchart TD
    Root["CMakeLists.txt<br/>(root)"]
    Root --> VersionMgmt["GrVersion.cmake<br/>git describe extraction"]
    Root --> CompSettings["GrCompilerSettings.cmake<br/>C++17, warnings"]
    Root --> BoostSetup["GrBoost.cmake<br/>Boost detection"]
    Root --> PythonSetup["GrPython.cmake<br/>Python + pybind11"]
    Root --> VolkFind["find_package(Volk)"]
    
    Root --> CompReg["GrComponent.cmake<br/>gr_register_component()"]
    
    CompReg --> Runtime["gnuradio-runtime/<br/>CMakeLists.txt"]
    CompReg --> Blocks["gr-blocks/<br/>CMakeLists.txt"]
    CompReg --> UHD["gr-uhd/<br/>CMakeLists.txt"]
    CompReg --> QtGUI["gr-qtgui/<br/>CMakeLists.txt"]
    CompReg --> OtherMods["gr-fft, gr-filter<br/>gr-digital, etc."]
    
    Runtime --> RTLib["lib/CMakeLists.txt<br/>gnuradio-runtime library"]
    Runtime --> RTHeaders["include/CMakeLists.txt<br/>public headers"]
    Runtime --> RTBindings["python/bindings/<br/>pybind11 wrappers"]
    
    RTLib --> LibTargets["add_library(gnuradio-runtime)<br/>block.cc, buffer.cc, etc."]
    RTLib --> LinkLibs["target_link_libraries()<br/>Volk, Boost, spdlog"]
    
    LibTargets --> Install["install(TARGETS)<br/>gr_library_foo()"]
```

**Component Registration Flow:**

The `gr_register_component()` macro from [cmake/Modules/GrComponent.cmake]() is called for each module at [CMakeLists.txt:322-323]() and module-specific locations like [gnuradio-runtime/CMakeLists.txt:31-38](). It checks dependencies and sets `ENABLE_<component>` variables, which are then used in conditional `add_subdirectory()` calls at [CMakeLists.txt:424-451]().

**Module Build Structure:**

Each module follows a standard pattern visible in [gnuradio-runtime/CMakeLists.txt:1-96]():
1. Detect module-specific dependencies
2. Register component with `gr_register_component()`
3. Conditionally include subdirectories (lib, include, python, apps)
4. Generate pkg-config files ([gnuradio-runtime/CMakeLists.txt:90-94]())

**Library Target Creation:**

The [gnuradio-runtime/lib/CMakeLists.txt:52-105]() demonstrates the standard library creation pattern:
- Define sources with `add_library()` or `target_sources()`
- Link dependencies with `target_link_libraries()` ([gnuradio-runtime/lib/CMakeLists.txt:130-140]())
- Set properties (SOVERSION, VERSION) via `gr_library_foo()` ([cmake/Modules/GrMiscUtils.cmake:57-89]())
- Install targets and generate CMake package config files

Sources: [CMakeLists.txt:31](), [CMakeLists.txt:43](), [CMakeLists.txt:51](), [CMakeLists.txt:62](), [CMakeLists.txt:100](), [CMakeLists.txt:283](), [CMakeLists.txt:340](), [CMakeLists.txt:322-323](), [CMakeLists.txt:424-451](), [gnuradio-runtime/CMakeLists.txt:1-96](), [gnuradio-runtime/lib/CMakeLists.txt:52-140](), [cmake/Modules/GrMiscUtils.cmake:57-89]()

### Compiling and Installing

Once configured, you can build and install GNU Radio using CMake's build and install targets:

```bash
# Compile using all available CPU cores
cmake --build . --parallel $(nproc)

# Run tests (if ENABLE_TESTING=ON)
ctest --output-on-failure --parallel 2

# Install (may require sudo depending on install location)
cmake --install .

# Update shared library cache (Linux)
sudo ldconfig
```

The build process compiles each module according to its CMakeLists.txt, creating:
- Shared libraries (`.so`/`.dylib`/`.dll`) from C++ sources
- Python bindings (pybind11-generated modules)
- Executables (command-line tools in `apps/` subdirectories)
- Generated files (version headers, constants)

#### CI/CD Build Example

The GitHub Actions workflow in [.github/workflows/make-test.yml:125-163]() demonstrates the complete build process:

```yaml
- name: CMake
  run: |
    cmake -DENABLE_DEFAULT=On \
          -DENABLE_DOXYGEN=Off \
          -DENABLE_PYTHON=On \
          -DCMAKE_BUILD_TYPE=RelWithDebInfo \
          ${GITHUB_WORKSPACE}

- name: Make
  run: cmake --build /build --parallel $(nproc)

- name: Make Test
  env:
    QT_QPA_PLATFORM: offscreen
  run: ctest --output-on-failure -j2

- name: Make Install
  run: cmake --install /build
```

#### Build Artifacts

The build produces several types of artifacts organized by [CMakeLists.txt:144-168]():

| Artifact Type | Install Location | Created By |
|--------------|------------------|------------|
| Shared libraries | `${GR_LIBRARY_DIR}` | `add_library()` + `install(TARGETS)` |
| Headers | `${GR_INCLUDE_DIR}/gnuradio/` | `install(FILES)` in include/ dirs |
| Python modules | Python site-packages | pybind11 + `install(TARGETS)` |
| Executables | `${GR_RUNTIME_DIR}` | `add_executable()` + `install(TARGETS)` |
| GRC block definitions | `${GRC_BLOCKS_DIR}` | YAML files from grc/ dirs |
| CMake config files | `${GR_CMAKE_DIR}` | `configure_package_config_file()` |
| pkg-config files | `${GR_LIBRARY_DIR}/pkgconfig/` | `.pc.in` templates |

The installation is handled by various `install()` commands throughout the build tree, with common library installation patterns encapsulated in `gr_library_foo()` ([cmake/Modules/GrMiscUtils.cmake:57-89]()).

Sources: [.github/workflows/make-test.yml:125-163](), [CMakeLists.txt:144-168](), [gnuradio-runtime/lib/CMakeLists.txt:314](), [cmake/Modules/GrMiscUtils.cmake:57-89]()

## Platform-Specific Considerations

### Linux

Linux is the primary development platform for GNU Radio. The build system uses `GNUInstallDirs` to automatically detect library suffix (lib vs. lib64) based on the system architecture ([CMakeLists.txt:134]()).

**Dependency Installation:**

```bash
# Debian/Ubuntu 22.04/24.04
sudo apt install \
    cmake \
    libboost-all-dev \
    libvolk2-dev \
    python3-dev \
    python3-numpy \
    python3-pybind11 \
    libspdlog-dev \
    pkg-config

# Fedora 41/42
sudo dnf install \
    cmake \
    boost-devel \
    volk-devel \
    python3-devel \
    python3-numpy \
    pybind11-devel \
    spdlog-devel
```

**Linux-specific Build Features:**

- **Shared memory circular buffers**: Enabled by `TRY_SHM_VMCIRCBUF` option ([gnuradio-runtime/lib/CMakeLists.txt:302-312]()), defaults to ON on Linux
- **Real-time scheduling**: Detected via `GR_CHECK_LINUX_SCHED_AVAIL()` ([cmake/Modules/GrMiscUtils.cmake:190-214]())
- **Library linking**: Requires linking with `librt` for `shm_*` functions ([gnuradio-runtime/lib/CMakeLists.txt:273-275]())

The CI system validates builds on multiple Linux distributions ([.github/workflows/make-test.yml:76-107]()):
- Ubuntu 22.04 and 24.04
- Fedora 41 and 42
- Debian 12 (including 32-bit i386)

Sources: [CMakeLists.txt:134](), [.github/workflows/make-test.yml:76-107](), [gnuradio-runtime/lib/CMakeLists.txt:273-275](), [gnuradio-runtime/lib/CMakeLists.txt:302-312](), [cmake/Modules/GrMiscUtils.cmake:190-214]()

### macOS

On macOS, special handling for library install names and rpaths ensures correct dynamic library linking. This is configured automatically in [CMakeLists.txt:253-269]():

```cmake
if(APPLE)
    if(NOT CMAKE_INSTALL_NAME_DIR)
        set(CMAKE_INSTALL_NAME_DIR
            ${CMAKE_INSTALL_PREFIX}/${GR_LIBRARY_DIR}
            CACHE PATH "Library Install Name Destination Directory" FORCE)
    endif()
    if(NOT CMAKE_INSTALL_RPATH)
        set(CMAKE_INSTALL_RPATH
            ${CMAKE_INSTALL_PREFIX}/${GR_LIBRARY_DIR}
            CACHE PATH "Library Install RPath" FORCE)
    endif()
    set(CMAKE_BUILD_WITH_INSTALL_RPATH ON)
endif()
```

**Dependency Installation:**

```bash
# Install dependencies with Homebrew
brew install boost cmake python3 volk spdlog pybind11 \
             qt@5 qwt-qt5 fftw gsl libsndfile portaudio
```

Sources: [CMakeLists.txt:253-269]()

### Windows (MinGW)

Windows builds are supported via MSYS2/MinGW64. The build system sets Windows-specific compiler definitions in [gnuradio-runtime/lib/CMakeLists.txt:247-270]():

**Required Definitions:**
- `_WIN32_WINNT=0x0502` - Windows Server 2003 SP1 / XP SP2 minimum
- `NOMINMAX` - Disable min/max macros to allow `std::min`/`std::max`
- `_USE_MATH_DEFINES` - Enable `M_PI` and other math constants
- `MS_WIN64` - Set on 64-bit builds
- Various `_CRT_SECURE_NO_*` to disable security warnings

**MSYS2 Build Process:**

The CI workflow [.github/workflows/make-test.yml:196-277]() demonstrates the complete MinGW build:

```bash
# Install MSYS2 packages
pacboy: toolchain:p cmake:p ninja:p boost:p volk:p \
        python:p pybind11:p python-numpy:p spdlog:p \
        qt5-base:p qwt-qt5:p fftw:p

# Configure
cmake -S . -B build \
      -DCMAKE_INSTALL_PREFIX=${RUNNER_TEMP}/msys64/mingw64 \
      -DENABLE_DOXYGEN=OFF

# Build and install
cmake --build build
cmake --install build
ctest --output-on-failure
```

**Windows-specific Considerations:**
- Path separators and shared library suffixes (.dll vs .so)
- DLL resource files ([gnuradio-runtime/lib/CMakeLists.txt:281-289]())
- Shared memory vmcircbuf disabled by default ([gnuradio-runtime/lib/CMakeLists.txt:302-306]())

Sources: [gnuradio-runtime/lib/CMakeLists.txt:247-270](), [gnuradio-runtime/lib/CMakeLists.txt:281-289](), [gnuradio-runtime/lib/CMakeLists.txt:302-306](), [.github/workflows/make-test.yml:196-277]()

## Advanced Build Configuration

### Component Selection

GNU Radio's modular architecture allows selective component building through `ENABLE_*` CMake variables. The `ENABLE_DEFAULT` variable provides a convenient way to disable all components and then selectively enable only what's needed.

```bash
# Enable only specific components (minimal build)
cmake -DENABLE_DEFAULT=OFF \
      -DENABLE_GNURADIO_RUNTIME=ON \
      -DENABLE_GR_BLOCKS=ON \
      -DENABLE_GR_FFT=ON \
      -DENABLE_PYTHON=ON \
      ..

# Disable only Python and GRC (C++ only build)
cmake -DENABLE_PYTHON=OFF ..
```

**Component Dependencies:**

The `gr_register_component()` macro handles dependency checking. For example, [gnuradio-runtime/CMakeLists.txt:31-38]() registers the runtime component:

```cmake
gr_register_component(
    "gnuradio-runtime"
    ENABLE_GNURADIO_RUNTIME
    Boost_FOUND
    PYTHONINTERP_FOUND
    MPLIB_FOUND
    spdlog_FOUND
    Volk_FOUND)
```

If any dependency is missing, the component is automatically disabled. The component list is printed at the end of configuration via `gr_print_component_summary()` ([CMakeLists.txt:490]()).

**Available Modules:**

The root CMakeLists.txt adds subdirectories for modules at [CMakeLists.txt:424-451]():
- `gnuradio-runtime` - Core runtime (required)
- `grc` - GNU Radio Companion (requires Python)
- `gr-blocks` - Basic signal processing blocks
- `gr-fec`, `gr-fft`, `gr-filter` - DSP modules
- `gr-analog`, `gr-digital` - Modulation/demodulation
- `gr-audio` - Audio I/O
- `gr-qtgui` - Qt-based visualization
- `gr-uhd` - USRP hardware interface
- `gr-zeromq`, `gr-network`, `gr-soapy` - Network/SDR interfaces
- `gr-dtv`, `gr-trellis`, `gr-vocoder`, `gr-wavelet` - Specialized

Sources: [CMakeLists.txt:424-451](), [gnuradio-runtime/CMakeLists.txt:31-38](), [CMakeLists.txt:490]()

### Custom Installation Paths

Installation directories follow GNU standards via `GNUInstallDirs` but can be overridden. The paths are defined in [CMakeLists.txt:144-168]():

```bash
# Install to custom prefix with non-standard paths
cmake -DCMAKE_INSTALL_PREFIX=/opt/gnuradio \
      -DGR_LIBRARY_DIR=lib64 \
      -DGR_INCLUDE_DIR=include/gnuradio-3.10 \
      -DGR_CONF_DIR=/etc/gnuradio \
      ..
```

**Path Variables:**

| Variable | Default (Linux) | Description |
|----------|----------------|-------------|
| GR_RUNTIME_DIR | bin | Binaries (gnuradio-companion, etc.) |
| GR_LIBRARY_DIR | lib or lib64 | Shared libraries |
| GR_INCLUDE_DIR | include | C++ headers |
| GR_DATA_DIR | share | Data files |
| GR_PKG_DATA_DIR | share/gnuradio | Package-specific data |
| GRC_BLOCKS_DIR | share/gnuradio/grc/blocks | GRC YAML block definitions |
| GR_CONF_DIR | etc | System configuration |
| GR_PKG_CONF_DIR | etc/gnuradio/conf.d | Runtime preferences |

The actual install paths are computed relative to `CMAKE_INSTALL_PREFIX` and exported for pkg-config ([CMakeLists.txt:230-248]()).

**PyBOMBS Integration:**

For PyBOMBS prefix installation, the template in [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:23-32]() shows automatic prefix detection:

```cmake
if(DEFINED ENV{PYBOMBS_PREFIX})
    set(CMAKE_INSTALL_PREFIX $ENV{PYBOMBS_PREFIX} CACHE PATH "")
    message(STATUS "PyBOMBS installed GNU Radio. Defaulting CMAKE_INSTALL_PREFIX to $ENV{PYBOMBS_PREFIX}")
endif()
```

Sources: [CMakeLists.txt:134](), [CMakeLists.txt:144-168](), [CMakeLists.txt:230-248](), [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:23-32]()

### Performance Optimizations

Several build-time options control performance-related features:

```bash
# Enable native CPU optimizations (march=native)
cmake -DENABLE_NATIVE=ON ..

# Enable block performance counters
cmake -DENABLE_PERFORMANCE_COUNTERS=ON ..

# Use faster complex math (no NaN/Inf checking)
# Automatically enabled if compiler supports it
```

**Native Optimization:**

When `ENABLE_NATIVE=ON` ([CMakeLists.txt:360-373]()), the build system adds CPU-specific flags:

```cmake
if(ENABLE_NATIVE)
    message(STATUS "Setting native CPU optimization flags.")
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -march=native -ftree-vectorize")
    set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -march=native -ftree-vectorize")
endif()
```

**Performance Counters:**

The `ENABLE_PERFORMANCE_COUNTERS` option ([CMakeLists.txt:171-178]()) adds instrumentation to blocks for profiling. When enabled, it defines `GR_PERFORMANCE_COUNTERS` which enables counter code in [gnuradio-runtime/lib/block.cc]().

**Fast Complex Math:**

The build system automatically enables fast complex math if the compiler supports `-fcx-limited-range` ([CMakeLists.txt:378-386]()):

```cmake
check_cxx_compiler_flag(-fcx-limited-range HAVE_CX_LIMITED_RANGE)
if(HAVE_CX_LIMITED_RANGE)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fcx-limited-range")
endif()
```

This disables NaN/Inf range checking in complex arithmetic for better performance.

**Compiler Cache (sccache):**

The CI system uses sccache for build acceleration ([.github/workflows/make-test.yml:117-124](), [tools/setup_cmake_cache_flags.bash:1-36]()):

```bash
# Configure with sccache
cmake -DCMAKE_CXX_COMPILER_LAUNCHER=sccache \
      -DCMAKE_C_COMPILER_LAUNCHER=sccache \
      ..
```

Sources: [CMakeLists.txt:171-178](), [CMakeLists.txt:360-373](), [CMakeLists.txt:378-386](), [.github/workflows/make-test.yml:117-124](), [tools/setup_cmake_cache_flags.bash:1-36]()

## Troubleshooting Common Build Issues

### In-tree Builds Not Allowed

GNU Radio explicitly prevents building in the source directory ([CMakeLists.txt:9-11]()):

```
FATAL_ERROR: Prevented in-tree build. This is bad practice.
```

**Solution:** Always create a separate build directory:
```bash
mkdir build && cd build
cmake ..
```

### Missing Dependencies

#### VOLK Not Found

VOLK is detected at [CMakeLists.txt:340-355](). If not found or version too old:

```
WARNING: VOLK not found.
FATAL_ERROR: VOLK version X.Y.Z < minimum version
```

**Solution:**
```bash
# Install from package manager
sudo apt install libvolk2-dev  # Debian/Ubuntu
sudo dnf install volk-devel    # Fedora

# Or build from source
git clone https://github.com/gnuradio/volk.git
cd volk && mkdir build && cd build
cmake .. && make && sudo make install
```

#### Python Dependencies Missing

Python support requires multiple components checked at [CMakeLists.txt:283-323]():

```
WARNING: The python package packaging is missing
WARNING: pygccxml is highly recommended for using gr_modtool
```

**Solution:**
```bash
# Required for Python support
pip3 install packaging numpy

# Recommended for gr_modtool bind
pip3 install pygccxml
```

#### pybind11 Version Too Old

Checked at [CMakeLists.txt:313-319]():

```
WARNING: pybind11 version X.Y < minimum version
```

**Solution:** Install newer pybind11 from pip or build from source.

### Compiler Errors

#### Missing C++17 Support

GNU Radio requires C++17 ([gnuradio-runtime/lib/CMakeLists.txt:156]()). Old compilers may fail.

**Solution:** Update to GCC 7+, Clang 5+, or MSVC 2017+.

#### Hash Mismatch in Binding Files

The CI checks binding file hashes ([.github/workflows/make-test.yml:11-33]()). If modified manually:

```
::error file=gr-blocks/python/blocks/bindings/add_ff_python.cc::Hash mismatch
```

**Solution:** Run the hash fixer script:
```bash
gr-utils/bindtool/scripts/binding-hash-hotfixer.zsh gr-*/python/*/bindings/*.cc
```

### Platform-Specific Issues

#### Linux: librt Not Found

On some Linux systems, linking to `librt` may fail. This is handled automatically in [gnuradio-runtime/lib/CMakeLists.txt:273-275]():

```cmake
if(CMAKE_SYSTEM_NAME MATCHES "^(Linux|kFreeBSD|GNU)$")
    target_link_libraries(gnuradio-runtime PUBLIC rt)
endif()
```

#### Windows: Shared Memory Disabled

On Windows, `TRY_SHM_VMCIRCBUF` defaults to OFF ([gnuradio-runtime/lib/CMakeLists.txt:302-306]()). This disables shared memory circular buffers but is necessary as they don't work reliably on Windows.

#### macOS: Library Not Found at Runtime

If libraries aren't found after installation, verify the rpath is set correctly. The build system configures this automatically ([CMakeLists.txt:253-269]()), but you may need to add the install path to `DYLD_LIBRARY_PATH`:

```bash
export DYLD_LIBRARY_PATH=/usr/local/lib:$DYLD_LIBRARY_PATH
```

### Build System Issues

#### CMake Version Too Old

GNU Radio requires CMake 3.16+ ([CMakeLists.txt:25]()).

**Solution:** Install a newer CMake from cmake.org or your package manager's backports.

#### Out of Memory During Build

Large C++ template instantiations can consume significant memory. Reduce parallel jobs:

```bash
# Instead of -j$(nproc), use fewer jobs
cmake --build . --parallel 2
```

#### Tests Fail

If tests hang or fail, check the CTest output:

```bash
cd build
ctest --output-on-failure --verbose
```

Common test failures:
- Qt GUI tests fail without X display: Set `QT_QPA_PLATFORM=offscreen` ([.github/workflows/make-test.yml:155]())
- Polar encoder tests fail on some platforms: Use `-E` to exclude ([.github/workflows/make-test.yml:87](), [.github/workflows/make-test.yml:105]())

Sources: [CMakeLists.txt:9-11](), [CMakeLists.txt:25](), [CMakeLists.txt:253-269](), [CMakeLists.txt:283-323](), [CMakeLists.txt:313-319](), [CMakeLists.txt:340-355](), [gnuradio-runtime/lib/CMakeLists.txt:156](), [gnuradio-runtime/lib/CMakeLists.txt:273-275](), [gnuradio-runtime/lib/CMakeLists.txt:302-306](), [.github/workflows/make-test.yml:11-33](), [.github/workflows/make-test.yml:87](), [.github/workflows/make-test.yml:105](), [.github/workflows/make-test.yml:155]()

## Testing Your Installation

After installation, verify that GNU Radio is properly installed and functional.

### Import Test

Test that Python can import GNU Radio modules ([.github/workflows/make-test.yml:165-166]()):

```bash
# Test basic import
python3 -c "import gnuradio.blocks; print(gnuradio.blocks.complex_to_float())"

# Check version
python3 -c "from gnuradio import gr; print(gr.version())"
```

### Run Test Suite

If built with `ENABLE_TESTING=ON`, run the test suite:

```bash
cd build
ctest --output-on-failure --parallel 2

# Or run specific test categories
ctest -R "runtime_" --output-on-failure
ctest -R "math_" --output-on-failure
```

The test structure is defined in module CMakeLists.txt files, such as [gnuradio-runtime/lib/CMakeLists.txt:319-364]() which defines runtime, math, and PMT tests.

### Launch GNU Radio Companion

If Python and GRC are enabled:

```bash
gnuradio-companion
```

This should launch the graphical flowgraph editor.

### Check Installed Files

Verify installation completeness ([tools/check_installation_duplicates.bash:1-16]()):

```bash
# List all installed files
cat build/install_manifest.txt

# Check for duplicate installations
sort build/install_manifest.txt | uniq -d
```

The build system tracks all installed files in `install_manifest.txt`, which can be used for verification or uninstallation.

### Verify Library Linking

Check that shared libraries are found:

```bash
# Linux
ldd $(which gnuradio-companion) | grep gnuradio

# macOS
otool -L $(which gnuradio-companion) | grep gnuradio

# List all GNU Radio libraries
ldconfig -p | grep gnuradio  # Linux
```

Sources: [.github/workflows/make-test.yml:156](), [.github/workflows/make-test.yml:165-166](), [gnuradio-runtime/lib/CMakeLists.txt:319-364](), [tools/check_installation_duplicates.bash:1-16]()

## Conclusion

This document covered the installation and building process for GNU Radio, from simple package installations to customized source builds. Choose the method that best fits your requirements and platform.

For more information on using GNU Radio after installation, refer to the other sections of this documentation.

---

# Page: GNU Radio Runtime

# GNU Radio Runtime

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

</details>



The GNU Radio Runtime is the core foundation of the GNU Radio signal processing framework. It provides the fundamental infrastructure that enables blocks to process data, connect with each other, and create complex signal processing systems. This page explains the key components of the runtime system, how data flows between blocks, and the underlying mechanisms that make GNU Radio work.

For information on specific signal processing blocks, see [Signal Processing Blocks](#4). For information on GNU Radio Companion, see [GNU Radio Companion (GRC)](#3).

## Runtime Architecture

```mermaid
graph TD
    subgraph "GNU Radio Runtime Core"
        Block["gr::block<br/>(Base Signal Processing Block)"]
        Buffer["gr::buffer<br/>(Data Exchange)"]
        BufferReader["gr::buffer_reader<br/>(Buffer Access)"]
        BlockDetail["gr::block_detail<br/>(Block Implementation)"]
        BlockExecutor["block_executor<br/>(Work Function Execution)"]
        Scheduler["gr::scheduler<br/>(Block Execution Scheduling)"]
    end

    Block --- BlockDetail
    Block --> Buffer
    Buffer --> BufferReader
    BlockDetail --> BufferReader
    BlockExecutor --> Block
    Scheduler --> BlockExecutor

    classDef nocolor stroke:#333,stroke-width:1px;
    class Block,Buffer,BlockDetail,Scheduler nocolor;
```

The GNU Radio Runtime consists of several key components that work together to create a signal processing system:

- **Block**: The fundamental signal processing unit
- **Buffer**: Memory management for data exchange between blocks
- **Buffer Reader**: Interface for blocks to read data from buffers
- **Block Detail**: Implementation details of a block
- **Block Executor**: Executes the processing function of a block
- **Scheduler**: Controls when blocks execute

Sources: [gnuradio-runtime/include/gnuradio/block.h](), [gnuradio-runtime/lib/block.cc](), [gnuradio-runtime/include/gnuradio/buffer.h](), [gnuradio-runtime/lib/buffer.cc](), [gnuradio-runtime/lib/block_executor.cc]()

## Block Framework

```mermaid
classDiagram
    class basic_block {
        <<abstract>>
        +unique_id(): long
        +name(): string
        +symbol_name(): string
        +input_signature(): io_signature
        +output_signature(): io_signature
        +message_port_register_in()
        +message_port_register_out()
    }
    
    class block {
        <<abstract>>
        +forecast(noutput_items, ninput_items_required)
        +general_work(noutput_items, ninput_items, input_items, output_items): int
        +start(): bool
        +stop(): bool
        +history(): unsigned
        +set_history(history): void
        +consume(which_input, how_many_items): void
        +consume_each(how_many_items): void
        +produce(which_output, how_many_items): void
    }
    
    class sync_block {
        +work(noutput_items, input_items, output_items): int
    }
    
    class sync_decimator {
        -d_decimation: int
        +work(noutput_items, input_items, output_items): int
    }
    
    class sync_interpolator {
        -d_interpolation: int
        +work(noutput_items, input_items, output_items): int
    }

    class tagged_stream_block {
        +work(noutput_items, input_items, output_items): int
    }
    
    basic_block <|-- block
    block <|-- sync_block
    block <|-- tagged_stream_block
    sync_block <|-- sync_decimator
    sync_block <|-- sync_interpolator
```

The block framework is a hierarchical class structure that defines how signal processing components are built in GNU Radio:

- **basic_block**: The abstract base class for all signal processing blocks, handling message passing, port registration, and I/O signatures
- **block**: The primary abstract class for signal flow graphs, handling data consumption and production, tag propagation, and buffer management
- **sync_block**: A block with synchronous input and output (1:1 ratio)
- **sync_decimator**: A block with decimation (N:1 ratio)
- **sync_interpolator**: A block with interpolation (1:N ratio)
- **tagged_stream_block**: A block that processes data in chunks delineated by stream tags

### Block Life Cycle

1. **Creation**: Blocks are created with input and output signatures defining the number and types of data streams
2. **Connection**: Blocks are connected to form a flowgraph
3. **Execution**: When the flowgraph runs:
   - The scheduler calls `forecast()` to determine input requirements
   - Then calls `general_work()` to process data
   - The block calls `consume()` and `produce()` to manage data flow
4. **Shutdown**: The `stop()` method is called when execution ends

Sources: [gnuradio-runtime/include/gnuradio/block.h:32-749](), [gnuradio-runtime/lib/block.cc:34-822]()

## Buffer System

```mermaid
graph LR
    subgraph "Block A (Producer)"
        A_Work["work()"]
        A_Produce["produce()"]
    end
    
    subgraph "Buffer"
        Write_Index["d_write_index"]
        Base["d_base (memory)"]
        Tags["d_item_tags<br/>(metadata)"]
    end
    
    subgraph "Block B (Consumer)"
        B_Forecast["forecast()"]
        B_Work["work()"]
        B_Consume["consume()"]
    end
    
    subgraph "Buffer Reader"
        Read_Index["d_read_index"]
    end
    
    A_Work --> A_Produce
    A_Produce --> Write_Index
    Write_Index --> Base
    Base --> Read_Index
    Read_Index --> B_Work
    B_Forecast --> B_Work
    B_Work --> B_Consume
    B_Consume --> Read_Index
    
    classDef nocolor stroke:#333,stroke-width:1px;
    class A_Work,Buffer,B_Work nocolor;
```

The buffer system is the foundation for data exchange between blocks. It manages how data moves from one block to another, handling memory allocation and access control.

### Key Components

- **Buffer**: Main memory container that holds data items
  - `d_base`: Base memory address
  - `d_bufsize`: Size in items
  - `d_write_index`: Current write position
  - `d_item_tags`: Tags associated with items

- **Buffer Reader**: Interface for blocks to read from a buffer
  - `d_read_index`: Current read position
  - Connected to a specific block

### Buffer Types

GNU Radio supports two buffer mapping types:

1. **Double-Mapped Buffer**: Maps the same physical memory twice in virtual memory, creating the appearance of a continuous buffer even when wrapping around
2. **Single-Mapped Buffer**: Uses a single memory mapping and handles the wrap-around explicitly

### Data Flow

1. Producer block calls `produce()` to indicate items were added
2. The buffer updates `d_write_index`
3. Consumer block's buffer reader tracks `d_read_index` 
4. Consumer calls `consume()` after processing, advancing `d_read_index`

This circular buffer design efficiently handles continuous data streams without frequent memory allocations.

Sources: [gnuradio-runtime/include/gnuradio/buffer.h:66-362](), [gnuradio-runtime/lib/buffer.cc:58-263](), [gnuradio-runtime/include/gnuradio/buffer_reader.h:52-389](), [gnuradio-runtime/lib/buffer_reader.cc:27-176]()

## Scheduler and Execution

```mermaid
graph TD
    subgraph "Scheduler Execution Flow"
        Start["Scheduler Starts"] --> CheckInput["Check Input Availability"]
        CheckInput -->|"Sufficient Input"| Forecast["Call block.forecast()"]
        CheckInput -->|"Insufficient Input"| BlockedIn["Blocked on Input"]
        Forecast --> CheckOutput["Check Output Space"]
        CheckOutput -->|"Sufficient Space"| ExecuteWork["Call block.general_work()"]
        CheckOutput -->|"Insufficient Space"| BlockedOut["Blocked on Output"]
        ExecuteWork --> ConsumeData["Block consumes input<br/>with consume()/consume_each()"]
        ExecuteWork --> ProduceData["Block produces output<br/>with produce()"]
        PropagateTags["Propagate Tags"]
        ExecuteWork --> PropagateTags
        PropagateTags --> ReadyForNext["Ready for Next Execution"]
    end
    
    classDef nocolor stroke:#333,stroke-width:1px;
    class Start,ExecuteWork,BlockedIn,BlockedOut nocolor;
```

The scheduler is responsible for executing blocks in a flowgraph, ensuring that each block processes data efficiently.

### Block Executor

The `block_executor` class manages the execution of a block:

1. **Input Check**: Determines if sufficient input data is available
2. **Forecast**: Calls the block's `forecast()` method to determine input requirements
3. **Output Check**: Ensures sufficient output buffer space is available
4. **Work Execution**: Calls the block's `general_work()` method
5. **Tag Propagation**: Handles tag propagation between connected blocks

### Execution States

- **READY**: Block is ready to execute
- **BLKD_IN**: Block is waiting for sufficient input data
- **BLKD_OUT**: Block is waiting for output buffer space
- **DONE**: Block has completed processing (e.g., source exhausted)

### Buffer Interaction During Execution

- Before work: Calculate available input items and output space
- During work: Process items, possibly adjust rates (for decimators/interpolators)
- After work: Update read/write pointers, propagate tags

### Thread Management

- Thread Priority: Can be set for each block
- Processor Affinity: Blocks can be assigned to specific CPU cores
- Performance Counters: Track work time, buffer fullness, throughput

Sources: [gnuradio-runtime/lib/block_executor.cc:242-789](), [gnuradio-runtime/include/gnuradio/block_detail.h:35-431](), [gnuradio-runtime/lib/block_detail.cc:26-436]()

## Tag System

The tag system provides a mechanism for associating metadata with stream items.

### Tag Structure

```mermaid
classDiagram
    class tag_t {
        +uint64_t offset
        +pmt::pmt_t key
        +pmt::pmt_t value
        +pmt::pmt_t srcid
    }
```

- **offset**: Sample index position in the stream
- **key**: Identifier for the type of tag (PMT symbol)
- **value**: The data/metadata value (PMT data type)
- **srcid**: Source block identifier (PMT symbol)

### Tag Propagation Policies

| Policy | Description |
|--------|-------------|
| TPP_DONT | Don't propagate tags |
| TPP_ALL_TO_ALL | Propagate tags from all inputs to all outputs |
| TPP_ONE_TO_ONE | Propagate tags from input N to output N (requires equal inputs/outputs) |
| TPP_CUSTOM | Block handles tag propagation in its own implementation |
| TPP_TSB | Special policy for tagged stream blocks |

### Adding and Retrieving Tags

```cpp
// Adding a tag to an output stream
add_item_tag(which_output, tag);

// Retrieving tags from an input stream
std::vector<tag_t> tags;
get_tags_in_range(tags, which_input, start_offset, end_offset);
```

The tag system allows blocks to associate metadata (e.g., timestamps, frequency markers, packet boundaries) with specific samples in a stream, enabling advanced processing scenarios.

Sources: [gnuradio-runtime/lib/block.cc:216-277](), [gnuradio-runtime/lib/block_executor.cc:111-241]()

## Performance Monitoring

GNU Radio includes a comprehensive performance monitoring system to help optimize flowgraphs.

### Performance Counters

- **noutput_items**: Number of items output in the last work call
- **nproduced**: Actual number of items produced
- **input_buffers_full**: How full the input buffers are (0.0-1.0)
- **output_buffers_full**: How full the output buffers are (0.0-1.0)
- **work_time**: Time spent in the work function
- **throughput**: Items per second processed

Each counter has instantaneous, average, and variance values.

### Counter Access

```python
# Python access example
block.pc_work_time()       # Instantaneous work time
block.pc_work_time_avg()   # Average work time
block.pc_throughput_avg()  # Average throughput
```

### Performance Analysis

The performance counters can help identify:
- Blocks that are computationally expensive
- Buffer bottlenecks
- Imbalanced processing rates
- Overall flowgraph throughput

Performance monitoring is conditionally compiled with the `GR_PERFORMANCE_COUNTERS` flag.

Sources: [gnuradio-runtime/include/gnuradio/block.h:578-706](), [gnuradio-runtime/lib/block.cc:554-759](), [gnuradio-runtime/lib/block_detail.cc:250-436]()

## Building Blocks with the Runtime

To create a signal processing block that integrates with the GNU Radio Runtime:

1. **Choose a base class**:
   - `sync_block`: For blocks with 1:1 input/output ratio
   - `sync_decimator`: For blocks that decimate (N:1)
   - `sync_interpolator`: For blocks that interpolate (1:N)
   - `block`: For blocks with variable or complex ratios

2. **Define I/O signatures**:
   - Specify number of input/output ports
   - Specify data types for each port

3. **Implement required methods**:
   - `forecast()`: Predicts input requirements
   - `general_work()` or `work()`: Performs the signal processing
   - Optionally `start()` and `stop()` for initialization/cleanup

4. **Handle data and tags**:
   - Call `consume()` to indicate processed inputs
   - Call `produce()` to indicate created outputs
   - Use tag methods to handle metadata

### Example Flow

```mermaid
sequenceDiagram
    participant Runtime
    participant Block as "Your Block"
    participant Input as "Input Buffer"
    participant Output as "Output Buffer"
    
    Runtime->>Block: start()
    activate Block
    Block->>Runtime: Return success
    deactivate Block
    
    loop For each work call
        Runtime->>Block: forecast(noutput_items, ninput_items_required)
        activate Block
        Block->>Runtime: Return ninput_items_required
        deactivate Block
        
        Runtime->>Block: general_work(noutput, ninput, input_items, output_items)
        activate Block
        Block->>Input: Process input data
        Block->>Output: Write output data
        Block->>Runtime: consume(n_consumed)
        Block->>Runtime: produce(n_produced)
        Block->>Runtime: Return WORK_CALLED_PRODUCE
        deactivate Block
    end
    
    Runtime->>Block: stop()
    activate Block
    Block->>Runtime: Return success
    deactivate Block
```

Sources: [gnuradio-runtime/include/gnuradio/block.h:148-203](), [gnuradio-runtime/lib/block.cc:93-102](), [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc:69-75]()

## Runtime Configuration

The GNU Radio Runtime has several configuration options that affect performance and behavior:

### Buffer Size

The default buffer size between blocks is 32KB (defined as `GR_FIXED_BUFFER_SIZE`), but can be modified:

```python
# In Python
block.set_max_output_buffer(8192)  # Set max buffer size to 8192 items
block.set_min_output_buffer(1024)  # Set min buffer size to 1024 items
```

### Thread Priority

```python
# In Python
block.set_thread_priority(60)  # Set thread priority
```

### Performance Counter Options

Performance counters can be enabled/disabled at compile time:

```cmake
# In CMake
option(ENABLE_PERFORMANCE_COUNTERS "Enable block performance counters" ON)
```

### Memory Mapping Options

The buffer memory mapping type can be configured based on platform requirements:

```cmake
# In CMake
option(TRY_SHM_VMCIRCBUF "Try SHM VMCIRCBUF" ON)
```

Sources: [gnuradio-runtime/lib/block.cc:28-31](), [CMakeLists.txt:184-191](), [gnuradio-runtime/lib/CMakeLists.txt:295-305]()

## Integration with VOLK

The GNU Radio Runtime integrates with the Vector-Optimized Library of Kernels (VOLK) to accelerate signal processing operations.

```mermaid
graph LR
    subgraph "GNU Radio Runtime"
        Block["gr::block"]
        BufferSystem["Buffer System"]
    end
    
    subgraph "VOLK Library"
        Kernels["Optimized Vector Kernels"]
        Dispatcher["Architecture Dispatcher"]
    end
    
    Block -->|"Uses"| Kernels
    BufferSystem -->|"Memory alignment"| Kernels
    Kernels -->|"Selects optimal implementation"| Dispatcher
```

VOLK integration allows GNU Radio blocks to:
- Use SIMD-optimized implementations for vector operations
- Automatically select the best implementation for the current CPU
- Align memory buffers for optimal SIMD performance

The runtime checks for VOLK availability during configuration and links against it when found.

Sources: [CMakeLists.txt:346-363]()

## GNU Radio Runtime in Python

The GNU Radio Runtime provides Python bindings allowing blocks to be created and used in Python.

```mermaid
graph TD
    subgraph "C++ Runtime"
        BlockImpl["gr::block Implementation"]
        Buffer["gr::buffer"]
        Scheduler["Scheduler"]
    end
    
    subgraph "Python Bindings"
        PyBind11["PyBind11 Bindings"]
        BlockGateway["block_gateway"]
    end
    
    subgraph "Python API"
        PyBlock["gr.block Python Class"]
        PyTopBlock["gr.top_block"]
    end
    
    BlockImpl --> PyBind11
    Buffer --> PyBind11
    Scheduler --> PyBind11
    PyBind11 --> PyBlock
    BlockGateway --> PyBlock
    PyBlock --> PyTopBlock
```

### Python Block Gateway

The `block_gateway` class bridges C++ and Python, allowing Python classes to implement the block interface:

1. Python code inherits from a block class
2. The gateway forwards calls from the C++ scheduler to Python methods
3. Python implements `forecast()`, `general_work()`, etc.
4. Python can access buffer data, tags, and all block functionality

This approach provides full access to the runtime features while allowing blocks to be written in Python.

Sources: [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](), [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](), [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h]()

## Summary

The GNU Radio Runtime is the foundation that enables the modular, efficient signal processing framework that GNU Radio provides. It handles:

- Signal processing block creation and interfacing
- Memory management and data exchange between blocks
- Efficient scheduling of block execution
- Metadata propagation through tag systems
- Performance monitoring and optimization
- Integration with VOLK for acceleration
- Python bindings for language flexibility

Understanding the runtime components is essential for building efficient signal processing systems with GNU Radio, whether using existing blocks or creating custom ones.

---

# Page: Block Framework

# Block Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnuradio-runtime/include/gnuradio/block.h](gnuradio-runtime/include/gnuradio/block.h)
- [gnuradio-runtime/include/gnuradio/block_detail.h](gnuradio-runtime/include/gnuradio/block_detail.h)
- [gnuradio-runtime/include/gnuradio/buffer.h](gnuradio-runtime/include/gnuradio/buffer.h)
- [gnuradio-runtime/include/gnuradio/buffer_reader.h](gnuradio-runtime/include/gnuradio/buffer_reader.h)
- [gnuradio-runtime/include/gnuradio/flowgraph.h](gnuradio-runtime/include/gnuradio/flowgraph.h)
- [gnuradio-runtime/lib/block.cc](gnuradio-runtime/lib/block.cc)
- [gnuradio-runtime/lib/block_detail.cc](gnuradio-runtime/lib/block_detail.cc)
- [gnuradio-runtime/lib/block_executor.cc](gnuradio-runtime/lib/block_executor.cc)
- [gnuradio-runtime/lib/buffer.cc](gnuradio-runtime/lib/buffer.cc)
- [gnuradio-runtime/lib/buffer_reader.cc](gnuradio-runtime/lib/buffer_reader.cc)
- [gnuradio-runtime/lib/flat_flowgraph.cc](gnuradio-runtime/lib/flat_flowgraph.cc)
- [gnuradio-runtime/lib/flat_flowgraph.h](gnuradio-runtime/lib/flat_flowgraph.h)
- [gnuradio-runtime/lib/flowgraph.cc](gnuradio-runtime/lib/flowgraph.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc)
- [gr-blocks/lib/check_lfsr_32k_s_impl.cc](gr-blocks/lib/check_lfsr_32k_s_impl.cc)
- [gr-blocks/lib/qa_block_tags.cc](gr-blocks/lib/qa_block_tags.cc)
- [gr-iio/lib/pluto_utils.cc](gr-iio/lib/pluto_utils.cc)

</details>



The Block Framework is the fundamental building block of all signal processing in GNU Radio. It provides the infrastructure for creating processing elements (blocks), connecting them together, and managing the flow of data between them. This page explains the core architecture of the block system, its components, and how they interact to enable efficient signal processing.

For information about the Buffer System that manages memory and data flow between blocks, see [Buffer System](#2.2).

## Core Architecture

The Block Framework is centered around the `gr::block` class defined in [gnuradio-runtime/include/gnuradio/block.h](), which is the base class for all signal processing blocks. The class hierarchy provides different processing patterns with specific input/output rate relationships.

**Block Class Hierarchy with Key Methods**

```mermaid
classDiagram
    class basic_block {
        +io_signature::sptr d_input_signature
        +io_signature::sptr d_output_signature
        +std::string d_name
        +unsigned long d_unique_id
        +message_port_register_in()
        +message_port_register_out()
    }
    
    class block {
        +unsigned d_history
        +double d_relative_rate
        +mpq_class d_mp_relative_rate
        +int d_output_multiple
        +block_detail_sptr d_detail
        +virtual forecast()
        +virtual general_work()
        +virtual start()
        +virtual stop()
        +consume()
        +consume_each()
        +produce()
        +set_history()
        +set_output_multiple()
        +set_relative_rate()
        +nitems_read()
        +nitems_written()
        +add_item_tag()
        +get_tags_in_range()
    }
    
    class sync_block {
        +int work()
        +d_fixed_rate = true
        +forecast() overridden
        +general_work() final
    }
    
    class sync_decimator {
        +unsigned decimation()
        +d_fixed_rate = true
        +relative_rate set automatically
    }
    
    class sync_interpolator {
        +unsigned interpolation()
        +d_fixed_rate = true
        +relative_rate set automatically
    }
    
    class tagged_stream_block {
        +pmt::pmt_t d_length_tag_key
        +virtual work()
        +calculate_output_stream_length()
        +tag_propagation_policy = TPP_TSB
    }
    
    basic_block <|-- block
    block <|-- sync_block
    block <|-- sync_decimator
    block <|-- sync_interpolator
    block <|-- tagged_stream_block
```

Sources: [gnuradio-runtime/include/gnuradio/block.h:64-815](), [gnuradio-runtime/lib/block.cc:34-62]()

## Block Class Hierarchy

### basic_block

The `basic_block` class provides fundamental block infrastructure:
- `io_signature::sptr` members `d_input_signature` and `d_output_signature` define port types and counts
- Message port registration via `message_port_register_in()` and `message_port_register_out()`
- Unique identification through `d_unique_id` and `d_name`
- Global block registry integration via `global_block_registry.register_primitive()`

### block

The `gr::block` class ([gnuradio-runtime/include/gnuradio/block.h:64-815]()) extends `basic_block` with stream processing:

**Key Member Variables:**
- `unsigned d_history` - number of past input items required (default 1)
- `double d_relative_rate` - approximate output/input rate
- `mpq_class d_mp_relative_rate` - precise rational rate representation
- `int d_output_multiple` - output must be multiple of this value
- `block_detail_sptr d_detail` - manages buffers and execution state
- `tag_propagation_policy_t d_tag_propagation_policy` - controls tag movement

**Virtual Methods to Override:**
- `forecast(int noutput_items, gr_vector_int& ninput_items_required)` - estimate input requirements
- `general_work(int noutput_items, gr_vector_int& ninput_items, ...)` - perform signal processing
- `start()` and `stop()` - initialization and cleanup

### Block Specializations

**sync_block** - Fixed 1:1 input/output ratio
- Implements `work(int noutput_items, ...)` instead of `general_work()`
- Sets `d_fixed_rate = true` automatically
- Overrides `forecast()` to request noutput_items + history() - 1 inputs
- Automatically calls `consume_each(noutput_items)` after `work()` returns

**sync_decimator** - Fixed N:1 ratio (decimation)
- Constructor parameter `unsigned decimation` sets `d_relative_rate = 1.0/decimation`
- Sets `d_fixed_rate = true`
- Implements `fixed_rate_ninput_to_noutput()` and `fixed_rate_noutput_to_ninput()`

**sync_interpolator** - Fixed 1:M ratio (interpolation)
- Constructor parameter `unsigned interpolation` sets `d_relative_rate = interpolation`
- Sets `d_fixed_rate = true`
- Implements rate conversion methods

**tagged_stream_block** - Processes length-tagged packet streams
- Member `pmt::pmt_t d_length_tag_key` identifies length tags
- Implements `calculate_output_stream_length()` for output length computation
- Sets `tag_propagation_policy = TPP_TSB` for special tag handling
- Overrides `general_work()` to parse length tags and call per-packet `work()`

Sources: [gnuradio-runtime/include/gnuradio/block.h:64-815](), [gnuradio-runtime/lib/block.cc:34-62](), [gnuradio-runtime/include/gnuradio/sync_block.h](), [gnuradio-runtime/include/gnuradio/sync_decimator.h](), [gnuradio-runtime/include/gnuradio/sync_interpolator.h]()

## Block Detail and Execution Infrastructure

**Runtime Components Relationship**

```mermaid
graph TB
    Block["block<br/>d_detail: block_detail_sptr<br/>d_history: unsigned<br/>d_output_multiple: int<br/>d_relative_rate: double"]
    
    BlockDetail["block_detail<br/>d_input: vector&lt;buffer_reader_sptr&gt;<br/>d_output: vector&lt;buffer_sptr&gt;<br/>d_ninputs/d_noutputs: unsigned"]
    
    BlockExecutor["block_executor<br/>d_block: block_sptr<br/>d_max_noutput_items: int<br/>run_one_iteration()"]
    
    Buffer["buffer<br/>d_write_index: unsigned<br/>d_abs_write_offset: uint64_t<br/>d_bufsize: unsigned<br/>write_pointer()<br/>update_write_pointer()"]
    
    BufferReader["buffer_reader<br/>d_read_index: unsigned<br/>d_abs_read_offset: uint64_t<br/>d_buffer: buffer_sptr<br/>read_pointer()<br/>update_read_pointer()"]
    
    Block -->|"contains"| BlockDetail
    BlockExecutor -->|"executes"| Block
    BlockDetail -->|"d_output[i]"| Buffer
    BlockDetail -->|"d_input[i]"| BufferReader
    BufferReader -->|"d_buffer"| Buffer
    
    Block -.->|"consume() delegates to"| BlockDetail
    Block -.->|"produce() delegates to"| BlockDetail
    BlockDetail -.->|"calls"| BufferReader
    BlockDetail -.->|"calls"| Buffer
```

**Key Methods and Delegation**

The `block` class delegates buffer operations to `block_detail`:
- `block::nitems_read(which_input)` → `d_detail->nitems_read(which_input)` ([gnuradio-runtime/lib/block.cc:196-204]())
- `block::nitems_written(which_output)` → `d_detail->nitems_written(which_output)` ([gnuradio-runtime/lib/block.cc:206-214]())
- `block::add_item_tag(which_output, tag)` → `d_detail->add_item_tag(which_output, tag)` ([gnuradio-runtime/lib/block.cc:216-219]())

The `block_detail` class manages:
- Input/output buffer assignment via `set_input()` and `set_output()` ([gnuradio-runtime/lib/block_detail.cc:63-77]())
- Item consumption via `consume()` which calls `buffer_reader::update_read_pointer()` ([gnuradio-runtime/lib/block_detail.cc:94-100]())
- Item production via `produce()` which calls `buffer::update_write_pointer()` ([gnuradio-runtime/lib/block_detail.cc:114-121]())

The `block_executor` class coordinates execution:
- Determines available input/output space
- Calls `forecast()` to estimate input needs
- Calls `general_work()` to process data
- Manages alignment and output multiple constraints

Sources: [gnuradio-runtime/include/gnuradio/block.h:64-815](), [gnuradio-runtime/include/gnuradio/block_detail.h:35-318](), [gnuradio-runtime/lib/block_executor.cc:243-600]()

## Work Functions and Processing Flow

The core signal processing occurs in the `work()` or `general_work()` methods. The scheduler's `block_executor` class manages the execution cycle.

**Execution Flow**

```mermaid
sequenceDiagram
    participant be as block_executor
    participant b as block
    participant bd as block_detail
    participant buf as buffer
    
    be->>b: forecast(noutput_items, ninput_items_required)
    Note over b: Calculate input needs:<br/>ninput_items_required[i] = <br/>noutput_items + history() - 1
    
    be->>b: general_work(noutput_items, ninput_items, input_items, output_items)
    Note over b: Process data<br/>input_items[i][j] to<br/>output_items[i][j]
    
    b->>bd: consume(which_input, how_many_items)
    bd->>buf: update_read_pointer(how_many_items)
    
    b->>bd: produce(which_output, how_many_items)
    bd->>buf: update_write_pointer(how_many_items)
    
    b-->>be: return noutput_items or WORK_CALLED_PRODUCE
```

**Method Signatures**

The `general_work()` signature ([gnuradio-runtime/include/gnuradio/block.h:184-187]()):
```cpp
virtual int general_work(int noutput_items,
                        gr_vector_int& ninput_items,
                        gr_vector_const_void_star& input_items,
                        gr_vector_void_star& output_items);
```

Where:
- `noutput_items` - maximum output items to produce
- `ninput_items` - vector of available items per input
- `input_items` - vector of void* pointers to input buffers
- `output_items` - vector of void* pointers to output buffers
- Return value: number of items produced, or `WORK_CALLED_PRODUCE` if `produce()` called explicitly

The `forecast()` method ([gnuradio-runtime/include/gnuradio/block.h:159]()):
```cpp
virtual void forecast(int noutput_items, 
                     gr_vector_int& ninput_items_required);
```

Default implementation ([gnuradio-runtime/lib/block.cc:93-98]()):
```cpp
void block::forecast(int noutput_items, gr_vector_int& ninput_items_required)
{
    unsigned ninputs = ninput_items_required.size();
    for (unsigned i = 0; i < ninputs; i++)
        ninput_items_required[i] = noutput_items + history() - 1;
}
```

Sources: [gnuradio-runtime/include/gnuradio/block.h:149-187](), [gnuradio-runtime/lib/block.cc:93-98](), [gnuradio-runtime/lib/block_executor.cc:261-600]()

## Consume and Produce Semantics

Blocks use `consume()` and `produce()` to inform the scheduler about buffer usage. These methods are implemented in the `block` class but delegate to `block_detail`.

**Consume Methods**

`consume(int which_input, int how_many_items)` ([gnuradio-runtime/lib/block.cc:174-177]()):
```cpp
void block::consume(int which_input, int how_many_items)
{
    d_detail->consume(which_input, how_many_items);
}
```

`consume_each(int how_many_items)` ([gnuradio-runtime/lib/block.cc:179]()):
```cpp
void block::consume_each(int how_many_items) 
{ 
    d_detail->consume_each(how_many_items); 
}
```

The `block_detail::consume()` implementation ([gnuradio-runtime/lib/block_detail.cc:94-100]()):
```cpp
void block_detail::consume(int which_input, int how_many_items)
{
    d_consumed = how_many_items;
    if (how_many_items > 0) {
        input(which_input)->update_read_pointer(how_many_items);
    }
}
```

**Produce Methods**

`produce(int which_output, int how_many_items)` ([gnuradio-runtime/lib/block.cc:181-184]()):
```cpp
void block::produce(int which_output, int how_many_items)
{
    d_detail->produce(which_output, how_many_items);
}
```

The `block_detail::produce()` implementation ([gnuradio-runtime/lib/block_detail.cc:114-121]()):
```cpp
void block_detail::produce(int which_output, int how_many_items)
{
    if (how_many_items > 0) {
        d_output[which_output]->post_work(how_many_items);
        d_output[which_output]->update_write_pointer(how_many_items);
        d_produce_or |= how_many_items;
    }
}
```

**Usage Pattern**

In `general_work()`, blocks must explicitly consume inputs and produce outputs:
```cpp
int my_block::general_work(int noutput_items,
                           gr_vector_int& ninput_items,
                           gr_vector_const_void_star& input_items,
                           gr_vector_void_star& output_items)
{
    // Process data...
    
    consume_each(items_consumed);  // Tell scheduler input consumed
    return items_produced;          // Return output produced
    
    // OR use produce() explicitly and return WORK_CALLED_PRODUCE
}
```

Sources: [gnuradio-runtime/lib/block.cc:174-184](), [gnuradio-runtime/lib/block_detail.cc:94-100](), [gnuradio-runtime/lib/block_detail.cc:114-121]()

## Relative Rate and History

### Relative Rate

The `d_relative_rate` member approximates the output/input item ratio. The scheduler uses this for buffer allocation and tag offset calculation.

**Setting Relative Rate**

Method 1: Double precision ([gnuradio-runtime/lib/block.cc:135-143]()):
```cpp
void block::set_relative_rate(double relative_rate)
{
    if (relative_rate <= 0.0)
        throw std::invalid_argument("relative rate must be > 0.0");
    
    d_relative_rate = relative_rate;
    d_mp_relative_rate = mpq_class(relative_rate);
}
```

Method 2: Exact rational ([gnuradio-runtime/lib/block.cc:156-172]()):
```cpp
void block::set_relative_rate(uint64_t interpolation, uint64_t decimation)
{
    mpz_class interp, decim;
    // ... validation ...
    mpz_import(interp.get_mpz_t(), 1, 1, sizeof(interpolation), 0, 0, &interpolation);
    mpz_import(decim.get_mpz_t(), 1, 1, sizeof(decimation), 0, 0, &decimation);
    d_mp_relative_rate = mpq_class(interp, decim);
    d_mp_relative_rate.canonicalize();
    d_relative_rate = d_mp_relative_rate.get_d();
}
```

The `mpq_class d_mp_relative_rate` member stores precise rational representation for exact tag offset calculation.

### History

The `d_history` member specifies how many past input items are required. For a FIR filter with N taps, set `d_history = N`.

Setting history ([gnuradio-runtime/lib/block.cc:68]()):
```cpp
void block::set_history(unsigned history) { d_history = history; }
```

The scheduler ensures `history() - 1` past items are available at the start of each `work()` call. The default `forecast()` implementation adds `history() - 1` to input requirements.

### Output Multiple

The `d_output_multiple` member constrains `noutput_items` to be a multiple of a specified value, useful for SIMD operations.

Setting output multiple ([gnuradio-runtime/lib/block.cc:106-113]()):
```cpp
void block::set_output_multiple(int multiple)
{
    if (multiple < 1)
        throw std::invalid_argument("block::set_output_multiple");
    
    d_output_multiple_set = true;
    d_output_multiple = multiple;
}
```

The scheduler in `block_executor::run_one_iteration()` rounds `noutput_items` down to a multiple of `d_output_multiple` before calling `work()`.

Sources: [gnuradio-runtime/lib/block.cc:66-143](), [gnuradio-runtime/include/gnuradio/block.h:98-99](), [gnuradio-runtime/include/gnuradio/block.h:206-216]()

## Tag Propagation

Stream tags attach metadata to specific sample offsets. The `tag_propagation_policy_t` enum ([gnuradio-runtime/include/gnuradio/block.h:73-85]()) controls automatic tag forwarding.

### Tag Propagation Policies

| Policy | Enum Value | Behavior |
|--------|------------|----------|
| `TPP_DONT` | 0 | No automatic propagation; block handles tags manually |
| `TPP_ALL_TO_ALL` | 1 | Tags from all inputs propagate to all outputs |
| `TPP_ONE_TO_ONE` | 2 | Input N tags → Output N (requires `ninputs == noutputs`) |
| `TPP_CUSTOM` | 3 | Block implements application-specific forwarding |
| `TPP_TSB` | 4 | Tagged stream block automatic handling |

Setting policy ([gnuradio-runtime/lib/block.cc:284-287]()):
```cpp
void block::set_tag_propagation_policy(tag_propagation_policy_t p)
{
    d_tag_propagation_policy = p;
}
```

### Tag Methods

**Adding Tags**

`add_item_tag(unsigned which_output, const tag_t& tag)` ([gnuradio-runtime/lib/block.cc:216-219]()):
```cpp
void block::add_item_tag(unsigned int which_output, const tag_t& tag)
{
    d_detail->add_item_tag(which_output, tag);
}
```

Convenience overload ([gnuradio-runtime/include/gnuradio/block.h:828-840]()):
```cpp
inline void add_item_tag(unsigned int which_output,
                        uint64_t abs_offset,
                        const pmt::pmt_t& key,
                        const pmt::pmt_t& value,
                        const pmt::pmt_t& srcid = pmt::PMT_F)
```

**Retrieving Tags**

`get_tags_in_range(vector<tag_t>& v, unsigned which_input, uint64_t abs_start, uint64_t abs_end)` ([gnuradio-runtime/lib/block.cc:221-227]()) retrieves tags in absolute offset range.

`get_tags_in_window(vector<tag_t>& v, unsigned which_input, uint64_t rel_start, uint64_t rel_end)` ([gnuradio-runtime/lib/block.cc:238-245]()) retrieves tags in relative window: converts to absolute offsets using `nitems_read(which_input) + rel_start/end`.

### Automatic Propagation

The `propagate_tags()` function in `block_executor.cc` ([gnuradio-runtime/lib/block_executor.cc:111-241]()) automatically forwards tags based on policy:

**TPP_ALL_TO_ALL:** All input tags propagate to all outputs with offset adjusted by `d_relative_rate` or `d_mp_relative_rate`.

**TPP_ONE_TO_ONE:** Input i tags propagate only to output i with offset adjustment.

Tag offset transformation uses either floating-point `d_relative_rate` or exact rational `d_mp_relative_rate` depending on `use_fp_rrate` flag.

Sources: [gnuradio-runtime/include/gnuradio/block.h:73-85](), [gnuradio-runtime/lib/block.cc:216-287](), [gnuradio-runtime/lib/block_executor.cc:111-241]()

## Performance Monitoring

The Block Framework includes built-in performance monitoring capabilities. Blocks can track:

- Number of items processed
- Buffer fullness
- Processing time
- Throughput

These metrics are accessible through methods like:
- `pc_noutput_items()`
- `pc_input_buffers_full()`
- `pc_output_buffers_full()`
- `pc_work_time()`
- `pc_throughput_avg()`

When Control Port is enabled, these metrics can be remotely monitored.

Sources:
[gnuradio-runtime/include/gnuradio/block.h:578-690](gnuradio-runtime/include/gnuradio/block.h:578-690)
[gnuradio-runtime/lib/block.cc:554-759](gnuradio-runtime/lib/block.cc:554-759)

## Block Creation and Python Integration

GNU Radio provides Python bindings for the Block Framework, allowing blocks to be created and used in Python:

```mermaid
graph TD
    CPP["C++ Block Implementation"]
    SyncB["C++ sync_block"]
    SWIG["SWIG Interface"]
    PyM["Python Module"]
    
    CPP -->|"generates"| SWIG
    SyncB -->|"generates"| SWIG
    SWIG -->|"creates"| PyM
    
    PyGW["Python Gateway Block"]
    PyHier["Python Hierarchical Block"]
    PyB["Python gr.basic_block"]
    
    PyM -->|"used by"| PyGW
    PyM -->|"used by"| PyHier
    PyM -->|"inherits"| PyB
```

The most common approach to creating Python blocks is through the block gateway, which allows Python code to be written for the processing while the C++ infrastructure handles the buffer management and scheduling.

Sources:
[gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc)
[gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h)
[gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc)

## Block Lifecycle Methods

### Initialization and Cleanup

**Constructor** - Derived classes call the `block` constructor ([gnuradio-runtime/lib/block.cc:34-62]()):
```cpp
block::block(const std::string& name,
            io_signature::sptr input_signature,
            io_signature::sptr output_signature)
    : basic_block(name, input_signature, output_signature),
      d_output_multiple(1),
      d_history(1),
      d_relative_rate(1.0),
      // ... initialize other members ...
{
    global_block_registry.register_primitive(d_symbol_name, this);
    message_port_register_in(d_system_port);
    set_msg_handler(d_system_port, [this](pmt::pmt_t msg) { 
        this->system_handler(msg); 
    });
}
```

**start()** - Called when flowgraph starts ([gnuradio-runtime/lib/block.cc:102]()):
```cpp
virtual bool start() { return true; }
```
Override to initialize hardware, open files, allocate resources.

**stop()** - Called when flowgraph stops ([gnuradio-runtime/lib/block.cc:104]()):
```cpp
virtual bool stop() { return true; }
```
Override to cleanup resources, close hardware connections.

### Buffer Allocation

The `allocate_detail()` method ([gnuradio-runtime/lib/block.cc:401-435]()) is called by the scheduler to:
1. Create `block_detail` with specified input/output counts
2. Allocate output buffers via `allocate_buffer()` 
3. Set buffer sizes based on `d_max_output_buffer` and `d_min_output_buffer`

The `allocate_buffer()` implementation ([gnuradio-runtime/lib/block.cc:462-552]()) calculates buffer size considering:
- Fixed buffer size (default 32KB, configurable via preferences)
- `output_multiple()` constraints
- `max_output_buffer()` and `min_output_buffer()` hints
- Downstream block decimation factors and history requirements

### Alignment and SIMD

The `set_alignment(int multiple)` method ([gnuradio-runtime/lib/block.cc:115-121]()) sets buffer alignment for SIMD operations. The scheduler tracks alignment with:
- `d_unaligned` - current misalignment count
- `d_is_unaligned` - whether block is currently unaligned
- Automatic realignment by adjusting `noutput_items` in subsequent calls

Sources: [gnuradio-runtime/lib/block.cc:34-62](), [gnuradio-runtime/lib/block.cc:102-104](), [gnuradio-runtime/lib/block.cc:401-552](), [gnuradio-runtime/lib/block.cc:115-133]()

## Conclusion

The Block Framework is the core of GNU Radio's signal processing capabilities. It provides:

1. A flexible architecture for creating and connecting signal processing blocks
2. Efficient buffer management for data flow between blocks
3. Mechanisms for rate management and conversion
4. Support for metadata through tags
5. Built-in performance monitoring
6. Python integration

Understanding the Block Framework is essential for both using GNU Radio effectively and developing custom signal processing blocks.

---

# Page: Buffer and Data Flow

# Buffer and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnuradio-runtime/include/gnuradio/block.h](gnuradio-runtime/include/gnuradio/block.h)
- [gnuradio-runtime/include/gnuradio/block_detail.h](gnuradio-runtime/include/gnuradio/block_detail.h)
- [gnuradio-runtime/include/gnuradio/buffer.h](gnuradio-runtime/include/gnuradio/buffer.h)
- [gnuradio-runtime/include/gnuradio/buffer_reader.h](gnuradio-runtime/include/gnuradio/buffer_reader.h)
- [gnuradio-runtime/include/gnuradio/flowgraph.h](gnuradio-runtime/include/gnuradio/flowgraph.h)
- [gnuradio-runtime/lib/block.cc](gnuradio-runtime/lib/block.cc)
- [gnuradio-runtime/lib/block_detail.cc](gnuradio-runtime/lib/block_detail.cc)
- [gnuradio-runtime/lib/block_executor.cc](gnuradio-runtime/lib/block_executor.cc)
- [gnuradio-runtime/lib/buffer.cc](gnuradio-runtime/lib/buffer.cc)
- [gnuradio-runtime/lib/buffer_reader.cc](gnuradio-runtime/lib/buffer_reader.cc)
- [gnuradio-runtime/lib/flat_flowgraph.cc](gnuradio-runtime/lib/flat_flowgraph.cc)
- [gnuradio-runtime/lib/flat_flowgraph.h](gnuradio-runtime/lib/flat_flowgraph.h)
- [gnuradio-runtime/lib/flowgraph.cc](gnuradio-runtime/lib/flowgraph.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc)
- [gr-blocks/lib/check_lfsr_32k_s_impl.cc](gr-blocks/lib/check_lfsr_32k_s_impl.cc)
- [gr-blocks/lib/qa_block_tags.cc](gr-blocks/lib/qa_block_tags.cc)
- [gr-iio/lib/pluto_utils.cc](gr-iio/lib/pluto_utils.cc)

</details>



## Purpose and Scope

This page describes the buffer system and data flow mechanisms in the GNU Radio runtime. It explains how sample data flows between blocks through buffers, how memory is managed for different buffer types, and how the scheduler coordinates data movement. This page focuses on the low-level buffer implementation and read/write pointer management.

For information about block execution and scheduling, see [Scheduling and Execution](#2.3). For stream tag propagation details, see [Stream Tags and Metadata](#2.4). For the overall block framework, see [Block Framework](#2.1).

---

## Buffer System Architecture

GNU Radio implements a single-writer, multiple-reader buffer system where each block output port has one buffer that can be read by multiple downstream blocks.

### Core Buffer Components

```mermaid
graph TB
    subgraph "Block Output"
        Block["block<br/>(Writer)"]
        Buffer["buffer<br/>d_base (memory)<br/>d_write_index<br/>d_abs_write_offset"]
    end
    
    subgraph "Block Inputs"
        Reader1["buffer_reader<br/>d_read_index<br/>d_abs_read_offset"]
        Reader2["buffer_reader<br/>d_read_index<br/>d_abs_read_offset"]
        Block1["block<br/>(Reader 1)"]
        Block2["block<br/>(Reader 2)"]
    end
    
    subgraph "Memory Management"
        VMCircBuf["Virtual Memory<br/>Circular Buffer"]
        ItemTags["d_item_tags<br/>multimap&lt;uint64_t, tag_t&gt;"]
    end
    
    Block -->|"writes to"| Buffer
    Buffer -->|"contains"| VMCircBuf
    Buffer -->|"tracks"| ItemTags
    Buffer -->|"d_readers[]"| Reader1
    Buffer -->|"d_readers[]"| Reader2
    Reader1 -->|"reads for"| Block1
    Reader2 -->|"reads for"| Block2
    
    Reader1 -.->|"d_buffer"| Buffer
    Reader2 -.->|"d_buffer"| Buffer
```

**Sources:** [gnuradio-runtime/include/gnuradio/buffer.h:66-361](), [gnuradio-runtime/include/gnuradio/buffer_reader.h:52-147](), [gnuradio-runtime/lib/buffer.cc:57-261]()

---

## Buffer Types and Memory Mapping

GNU Radio supports two buffer mapping strategies, defined by `buffer_mapping_type` enumeration:

| Mapping Type | Implementation | Memory Layout | Use Case |
|-------------|---------------|---------------|----------|
| `double_mapped` | `buffer_double_mapped` | Circular buffer using virtual memory aliasing | Default, efficient for continuous streaming |
| `single_mapped` | `buffer_single_mapped` | Linear buffer with wrap-around | Custom buffer implementations, device memory |

### Double-Mapped Buffers

Double-mapped buffers use virtual memory to create a circular buffer where the same physical memory appears twice in the address space. This allows readers to access data across the wrap-around point without special handling.

### Buffer Mapping Type Determination

The buffer type is determined by the block's `io_signature::stream_buffer_type()` for each port. The connection logic in `flat_flowgraph::connect_block_inputs()` examines both source and destination buffer types to determine the `transfer_type`:

- `HOST_TO_HOST`: Both use `buffer_double_mapped`
- `DEVICE_TO_HOST`: Source uses custom buffer, destination uses `buffer_double_mapped`
- `HOST_TO_DEVICE`: Source uses `buffer_double_mapped`, destination uses custom buffer
- `DEVICE_TO_DEVICE`: Both use custom buffers

**Sources:** [gnuradio-runtime/include/gnuradio/buffer.h:34-36](), [gnuradio-runtime/lib/flat_flowgraph.cc:182-235](), [gnuradio-runtime/lib/buffer.cc:243-260]()

---

## Buffer Allocation and Sizing

Buffers are allocated when a flowgraph is constructed, before execution begins. The allocation process determines buffer size based on multiple factors.

### Allocation Process

```mermaid
sequenceDiagram
    participant FFG as flat_flowgraph
    participant Block as block
    participant AllocBuf as allocate_buffer()
    participant BufType as buffer_type
    participant Buf as buffer instance
    
    FFG->>FFG: setup_connections()
    FFG->>FFG: allocate_block_detail(block)
    FFG->>FFG: Calculate downstream requirements
    Note over FFG: downstream_max_nitems<br/>downstream_lcm_nitems<br/>downstream_max_out_mult
    FFG->>Block: allocate_detail(ninputs, noutputs, ...)
    Block->>AllocBuf: allocate_buffer(port, ...)
    
    Note over AllocBuf: Calculate nitems:<br/>s_fixed_buffer_size * 2 / item_size
    Note over AllocBuf: Adjust for output_multiple
    Note over AllocBuf: Apply max/min constraints
    Note over AllocBuf: Ensure >= downstream_max_nitems
    
    AllocBuf->>BufType: make_buffer(nitems, ...)
    BufType->>Buf: construct
    Buf-->>Block: buffer_sptr
    Block->>Block: set_max_noutput_items(nitems)
```

### Buffer Size Calculation

The default buffer size calculation in `block::allocate_buffer()` follows these steps:

1. **Base size**: `s_fixed_buffer_size * 2 / item_size` where `s_fixed_buffer_size = 32KB` (configurable via preferences)
2. **Output multiple constraint**: Ensure `nitems >= 2 * output_multiple()`
3. **Max/min constraints**: Apply `max_output_buffer()` and `min_output_buffer()` if set
4. **Downstream requirements**: Ensure `nitems >= downstream_max_nitems`, which accounts for:
   - Downstream decimation factors
   - Downstream `output_multiple()` values  
   - Downstream history requirements

The formula for downstream requirements is:

```
downstream_max_nitems = max(2 * (decimation * output_multiple + history))
```

for all downstream blocks.

**Sources:** [gnuradio-runtime/lib/block.cc:462-552](), [gnuradio-runtime/lib/block.cc:26-31](), [gnuradio-runtime/lib/flat_flowgraph.cc:68-157]()

---

## Data Flow Between Blocks

Data flows through the GNU Radio runtime in a coordinated manner between the scheduler, blocks, and buffers.

### Write-Consume-Produce Cycle

```mermaid
sequenceDiagram
    participant Sched as block_executor
    participant SrcBlk as Source Block
    participant Buf as buffer
    participant Reader as buffer_reader
    participant DstBlk as Destination Block
    
    Note over Sched: run_one_iteration()
    
    Sched->>Buf: space_available()
    Buf-->>Sched: noutput_items
    
    Sched->>SrcBlk: general_work(noutput_items, ...)
    SrcBlk->>Buf: write_pointer()
    Buf-->>SrcBlk: void* ptr
    Note over SrcBlk: Write data to ptr
    SrcBlk->>Buf: update_write_pointer(nitems)
    Note over Buf: d_write_index += nitems<br/>d_abs_write_offset += nitems
    SrcBlk-->>Sched: return nitems
    
    Note over Sched: Switch to destination block
    
    Sched->>Reader: items_available()
    Reader-->>Sched: ninput_items
    
    Sched->>DstBlk: general_work(..., ninput_items, ...)
    DstBlk->>Reader: read_pointer()
    Reader-->>DstBlk: const void* ptr
    Note over DstBlk: Read data from ptr
    DstBlk->>DstBlk: consume(which_input, nitems)
    DstBlk->>Reader: update_read_pointer(nitems)
    Note over Reader: d_read_index += nitems<br/>d_abs_read_offset += nitems
    DstBlk-->>Sched: return nproduced
```

### Buffer Space Calculation

The scheduler uses `min_available_space()` to determine how many items a block can produce:

```
space_available = bufsize - (write_index - min(all_reader_read_indices))
```

The available space is then:
- Rounded down to `output_multiple` boundary
- Limited to `bufsize / 2` (to enable double buffering)
- Capped at `max_noutput_items` if set

**Sources:** [gnuradio-runtime/lib/block_executor.cc:56-109](), [gnuradio-runtime/lib/buffer.cc:119-143](), [gnuradio-runtime/lib/buffer_reader.cc:93-108]()

---

## Buffer Reader Architecture

Each input port of a block has a `buffer_reader` that tracks that block's read position in the upstream buffer. Multiple readers can read from the same buffer at different rates.

### Buffer Reader Creation

Buffer readers are created by `buffer_add_reader()` and attached to the buffer's reader list:

```cpp
buffer_reader_sptr buffer_add_reader(buffer_sptr buf, 
                                      int nzero_preload,
                                      block_sptr link,
                                      int delay);
```

Parameters:
- `buf`: The buffer to read from
- `nzero_preload`: Number of zero items to preload (typically `history - 1`)
- `link`: The block that owns this reader
- `delay`: Sample delay for this input (affects tag offsets)

The reader's initial `d_read_index` is set to `write_index - nzero_preload`, ensuring the reader can access history samples.

### Reader Management in Buffer

The buffer maintains a vector of raw pointers to its readers in `d_readers`:

```cpp
std::vector<buffer_reader*> d_readers;
```

When a `buffer_reader` is destroyed, it calls `buffer::drop_reader()` to remove itself from this vector, preventing dangling pointers.

**Sources:** [gnuradio-runtime/lib/buffer_reader.cc:26-63](), [gnuradio-runtime/lib/buffer.cc:151-160](), [gnuradio-runtime/include/gnuradio/buffer.h:295-296]()

---

## Write and Read Pointer Management

Blocks access buffer memory through pointer-based APIs that coordinate with the scheduler.

### Write Pointer Interface

Writers (source blocks or intermediate blocks) use:

```cpp
void* write_pointer();                  // Get current write location
void update_write_pointer(int nitems);  // Advance after writing
```

The `buffer::write_pointer()` returns:

```cpp
return &d_base[d_write_index * d_sizeof_item];
```

After writing `nitems`, `update_write_pointer()` atomically updates:

```cpp
d_write_index = index_add(d_write_index, nitems);  // Circular increment
d_abs_write_offset += nitems;                      // Total items written
```

### Read Pointer Interface

Readers (destination blocks) use:

```cpp
const void* read_pointer();             // Get current read location
void update_read_pointer(int nitems);   // Advance after reading
```

The `buffer_reader::read_pointer()` delegates to the buffer:

```cpp
return d_buffer->_read_pointer(d_read_index);
```

Which returns:

```cpp
return &d_base[read_index * d_sizeof_item];
```

### Index Arithmetic

Buffer subclasses implement `index_add()` and `index_sub()` for circular index arithmetic:

**Double-mapped buffers**: Simple modulo arithmetic since memory is circular
```cpp
virtual unsigned index_add(unsigned a, unsigned b) {
    return (a + b) % d_bufsize;
}
```

**Single-mapped buffers**: Explicit wrap handling for linear memory

**Sources:** [gnuradio-runtime/lib/buffer.cc:119-143](), [gnuradio-runtime/lib/buffer_reader.cc:110-134](), [gnuradio-runtime/include/gnuradio/buffer.h:100-112](), [gnuradio-runtime/include/gnuradio/buffer.h:321-328]()

---

## Stream Tags in Buffers

Stream tags are stored in the buffer and provide metadata associated with specific sample positions.

### Tag Storage

Tags are stored in a multimap keyed by absolute offset:

```cpp
std::multimap<uint64_t, tag_t> d_item_tags;
```

The `tag_t` structure contains:
- `offset`: Absolute sample number (relative to start of flowgraph)
- `key`: PMT symbol identifying the tag
- `value`: PMT value (arbitrary data)
- `srcid`: PMT identifier of the source block

### Tag Addition and Pruning

Blocks add tags via `buffer::add_item_tag()`:

```cpp
void buffer::add_item_tag(const tag_t& tag) {
    gr::thread::scoped_lock guard(*mutex());
    d_item_tags.insert(std::pair<uint64_t, tag_t>(tag.offset, tag));
}
```

Tags are pruned when they are past all readers plus the maximum reader delay:

```cpp
void buffer::prune_tags(uint64_t max_time) {
    // Remove tags where:
    // item_time + d_max_reader_delay + bufsize < max_time
}
```

### Tag Retrieval with Delay Adjustment

When a reader retrieves tags, offsets are adjusted for the reader's declared sample delay:

```cpp
void buffer_reader::get_tags_in_range(std::vector<tag_t>& v,
                                       uint64_t abs_start,
                                       uint64_t abs_end) {
    // Adjust for this reader's delay
    uint64_t lower_bound = abs_start - d_attr_delay;
    uint64_t upper_bound = abs_end - d_attr_delay;
    
    // Retrieve from buffer's tag map
    for (tag in buffer tags between bounds) {
        tag_t adjusted_tag = tag;
        adjusted_tag.offset += d_attr_delay;  // Re-adjust for output
        v.push_back(adjusted_tag);
    }
}
```

**Sources:** [gnuradio-runtime/lib/buffer.cc:162-205](), [gnuradio-runtime/lib/buffer_reader.cc:136-158](), [gnuradio-runtime/include/gnuradio/buffer.h:152-173]()

---

## Scheduler Interaction with Buffers

The scheduler (`block_executor`) queries buffers to determine how much work each block can perform.

### Block Execution Constraints

For each iteration, the scheduler determines:

1. **For source blocks**: Output space available
   ```cpp
   noutput_items = min_available_space(block, detail, 
                                        output_multiple, 
                                        min_noutput_items);
   ```

2. **For sink blocks**: Input items available
   ```cpp
   ninput_items[i] = input(i)->items_available();
   noutput_items = (int)(max_items_avail * relative_rate());
   ```

3. **For general blocks**: Both input and output constraints
   - First check input availability
   - Then check output space
   - Call `forecast()` to determine input requirements for desired output

### Forecast Mechanism

Blocks implement `forecast()` to tell the scheduler how many input items are needed to produce a given number of output items:

```cpp
void block::forecast(int noutput_items, 
                     gr_vector_int& ninput_items_required) {
    unsigned ninputs = ninput_items_required.size();
    for (unsigned i = 0; i < ninputs; i++)
        ninput_items_required[i] = noutput_items + history() - 1;
}
```

The default implementation assumes 1:1 rate plus history. Blocks with different rates override this method.

### Buffer Full/Empty Callbacks

Buffers can implement optional callbacks for custom handling when blocked:

- `input_blkd_cb_ready()` / `input_blocked_callback()`: Called when insufficient input is available
- `output_blkd_cb_ready()` / `output_blocked_callback()`: Called when insufficient output space is available

These callbacks allow custom buffer implementations to perform actions like flushing to hardware or requesting more data.

**Sources:** [gnuradio-runtime/lib/block_executor.cc:261-548](), [gnuradio-runtime/lib/block.cc:93-98](), [gnuradio-runtime/include/gnuradio/buffer.h:186-222]()

---

## Block Detail and Buffer Connection

The `block_detail` class manages the connection between blocks and their buffers.

### Block Detail Structure

```mermaid
graph LR
    subgraph "block_detail"
        Inputs["d_input[]<br/>vector&lt;buffer_reader_sptr&gt;"]
        Outputs["d_output[]<br/>vector&lt;buffer_sptr&gt;"]
    end
    
    subgraph "Input Buffers"
        InBuf0["buffer (from upstream)"]
        Reader0["buffer_reader"]
    end
    
    subgraph "Output Buffers"
        OutBuf0["buffer (owned)"]
        OutBuf1["buffer (owned)"]
    end
    
    Inputs -->|"[0]"| Reader0
    Reader0 -.->|"d_buffer"| InBuf0
    
    Outputs -->|"[0]"| OutBuf0
    Outputs -->|"[1]"| OutBuf1
```

### Connection Setup

The `flat_flowgraph::connect_block_inputs()` method establishes buffer connections:

1. For each input port of a block:
   - Find the upstream edge
   - Get the source block's output buffer
   - Check buffer type compatibility
   - Create a `buffer_reader` for this input
   - Call `block_detail::set_input(port, reader)`

2. The `buffer_reader` is created with:
   - `nzero_preload = history - 1` (to access past samples)
   - `delay = sample_delay(port)` (for tag offset adjustment)

### Consume and Produce Methods

The `block_detail` provides methods for blocks to update buffer pointers:

```cpp
void consume(int which_input, int how_many_items);
void produce(int which_output, int how_many_items);
```

These methods delegate to the appropriate buffer or buffer_reader:

```cpp
void block_detail::consume(int which_input, int how_many_items) {
    d_consumed = how_many_items;
    if (how_many_items > 0) {
        input(which_input)->update_read_pointer(how_many_items);
    }
}

void block_detail::produce(int which_output, int how_many_items) {
    if (how_many_items > 0) {
        d_output[which_output]->post_work(how_many_items);
        d_output[which_output]->update_write_pointer(how_many_items);
        d_produce_or |= how_many_items;
    }
}
```

**Sources:** [gnuradio-runtime/include/gnuradio/block_detail.h:35-318](), [gnuradio-runtime/lib/block_detail.cc:63-132](), [gnuradio-runtime/lib/flat_flowgraph.cc:159-248]()

---

# Page: Scheduling and Execution

# Scheduling and Execution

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

</details>



This page describes how GNU Radio's runtime scheduler manages the execution of signal processing blocks in a flowgraph. It covers the scheduler architecture, the block execution engine, thread management, and the detailed flow of invoking a block's `work()` function.

**Scope**: This page focuses on the scheduling and execution mechanisms. For information about block types and the `work()` interface, see [Block Framework](#2.1). For buffer implementation details, see [Buffer and Data Flow](#2.2). For stream tag handling, see [Stream Tags and Metadata](#2.4).

## Scheduler Architecture

GNU Radio uses a scheduler to manage the execution of blocks in a flowgraph. The scheduler is responsible for determining when blocks can execute, managing execution threads, and coordinating data flow between blocks through buffers.

### Scheduler Initialization

```mermaid
graph TB
    TopBlock["top_block"]
    TopBlockImpl["top_block_impl"]
    FlatFlowgraph["flat_flowgraph"]
    Scheduler["scheduler<br/>(abstract base)"]
    
    subgraph "Scheduler Implementations"
        TPB["scheduler_tpb<br/>Thread-Per-Block"]
        STS["scheduler_sts<br/>Single-Threaded"]
    end
    
    BlockDetail["block_detail<br/>Per-Block State"]
    BlockExecutor["block_executor<br/>Execution Engine"]
    
    TopBlock --> TopBlockImpl
    TopBlockImpl --> FlatFlowgraph
    TopBlockImpl --> Scheduler
    
    Scheduler <--> TPB
    Scheduler <--> STS
    
    FlatFlowgraph -->|"allocate_block_detail()"| BlockDetail
    TPB -->|creates| BlockExecutor
    STS -->|creates| BlockExecutor
    
    BlockExecutor -->|"run_one_iteration()"| BlockDetail
```

**Sources**: [gnuradio-runtime/lib/flat_flowgraph.cc:38-66](), [gnuradio-runtime/lib/CMakeLists.txt:85-86]()

The flowgraph initialization process:
1. **flat_flowgraph** creates and validates the block topology
2. **allocate_block_detail()** creates block_detail objects for each block with input/output buffer information
3. **setup_connections()** establishes buffer connections between blocks
4. **scheduler** is instantiated (TPB or STS variant) and creates block executors

## Scheduler Types

### Thread-Per-Block (TPB) Scheduler

The TPB scheduler creates a dedicated thread for each block in the flowgraph. Each thread runs independently and communicates with other blocks through shared buffers with mutex protection.

| Characteristic | TPB Scheduler |
|---------------|--------------|
| Implementation | `scheduler_tpb` |
| Thread Model | One thread per block |
| Synchronization | Mutexes on shared buffers |
| Best For | Multi-core systems, I/O-bound blocks |
| Overhead | Higher thread management overhead |

The TPB implementation uses `tpb_thread_body` to wrap each block's execution loop and `tpb_detail` to manage thread-specific state.

**Sources**: [gnuradio-runtime/lib/CMakeLists.txt:85-98]()

### Single-Threaded Scheduler (STS)

The STS scheduler executes all blocks sequentially in a single thread using a round-robin approach.

| Characteristic | STS Scheduler |
|---------------|--------------|
| Implementation | `scheduler_sts` |
| Thread Model | Single thread for all blocks |
| Synchronization | No inter-block locking needed |
| Best For | Simple flowgraphs, embedded systems |
| Overhead | Lower thread overhead |

**Sources**: [gnuradio-runtime/lib/CMakeLists.txt:85-86]()

## Block Executor

The `block_executor` class is the core execution engine that manages the lifecycle of invoking a block's `work()` function. Each block has an associated block_executor instance.

### Block Executor State Machine

```mermaid
stateDiagram-v2
    [*] --> READY
    READY --> CheckBuffers
    
    CheckBuffers --> READY: Buffers available
    CheckBuffers --> BLKD_IN: Input blocked
    CheckBuffers --> BLKD_OUT: Output blocked
    CheckBuffers --> DONE: Upstream done
    
    READY --> CallWork
    CallWork --> ProcessData: work() returns items
    ProcessData --> PropagateT...
    
    BLKD_IN --> WaitInput
    WaitInput --> CheckBuffers: Input available
    BLKD_IN --> CallInputCallback: Callback ready
    CallInputCallback --> CheckBuffers: Try again
    
    BLKD_OUT --> WaitOutput
    WaitOutput --> CheckBuffers: Space available
    BLKD_OUT --> CallOutputCallback: Callback ready
    CallOutputCallback --> CheckBuffers: Try again
    
    PropagateTags --> READY
    PropagateTags --> READY_NO_OUTPUT: No output produced
    
    DONE --> [*]
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:261-680]()

### Execution States

The `block_executor::run_one_iteration()` method returns one of these states:

| State | Meaning | Next Action |
|-------|---------|-------------|
| `READY` | Block executed and produced output | Continue scheduling |
| `READY_NO_OUTPUT` | Block executed but produced no output | Continue scheduling |
| `BLKD_IN` | Blocked waiting for input data | Wait or call callback |
| `BLKD_OUT` | Blocked waiting for output space | Wait or call callback |
| `DONE` | Block processing complete | Remove from schedule |

**Sources**: [gnuradio-runtime/lib/block_executor.cc:243-260]()

## Execution Flow

### run_one_iteration() Sequence

```mermaid
sequenceDiagram
    participant Sched as Scheduler
    participant Exec as block_executor
    participant Detail as block_detail
    participant Block as block
    participant BufIn as Input Buffers
    participant BufOut as Output Buffers
    
    Sched->>Exec: run_one_iteration()
    
    alt Source Block
        Exec->>BufOut: min_available_space()
        BufOut-->>Exec: noutput_items
        
        alt Output blocked
            Exec->>BufOut: output_blocked_callback()
            Exec-->>Sched: BLKD_OUT
        else Space available
            Exec->>Block: general_work(noutput_items)
            Block-->>Exec: items_produced
            Exec->>BufOut: update_write_pointer()
            Exec-->>Sched: READY
        end
        
    else Sink Block
        Exec->>BufIn: items_available()
        BufIn-->>Exec: ninput_items
        
        alt Input blocked
            Exec->>BufIn: input_blocked_callback()
            Exec-->>Sched: BLKD_IN
        else Data available
            Exec->>Block: general_work(ninput_items)
            Block-->>Exec: items_consumed
            Exec->>BufIn: update_read_pointer()
            Exec-->>Sched: READY
        end
        
    else General Block
        Exec->>BufIn: items_available()
        Exec->>BufOut: min_available_space()
        Exec->>Block: forecast(noutput_items)
        Block-->>Exec: ninput_items_required
        
        alt Buffers ready
            Exec->>Block: general_work()
            Block->>Block: consume(), produce()
            Block-->>Exec: return_code
            Exec->>Exec: propagate_tags()
            Exec->>BufIn: update_read_pointer()
            Exec->>BufOut: update_write_pointer()
            Exec-->>Sched: READY
        else Blocked
            Exec-->>Sched: BLKD_IN/BLKD_OUT
        end
    end
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:261-680]()

### Buffer Availability Checking

The `min_available_space()` function determines how much output space is available:

```mermaid
graph LR
    Check["min_available_space()"]
    
    subgraph "For each output port"
        GetSpace["space_available()"]
        RoundDown["round_down(space,<br/>output_multiple)"]
        BestN["best_n =<br/>bufsize/2"]
        MinCalc["n = min(avail_n,<br/>best_n)"]
    end
    
    CompareMin["min_space =<br/>min across all ports"]
    
    Check --> GetSpace
    GetSpace --> RoundDown
    RoundDown --> BestN
    BestN --> MinCalc
    MinCalc --> CompareMin
    
    CompareMin -->|"n < min_noutput_items"| Blocked["Return 0<br/>(BLOCKED)"]
    CompareMin -->|"downstream done"| Done["Return -1<br/>(DONE)"]
    CompareMin -->|"space available"| Ready["Return min_space<br/>(READY)"]
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:56-109]()

The function enforces:
- **output_multiple**: Output must be a multiple of this value
- **min_noutput_items**: Minimum items before work() is called
- **max_noutput_items**: Maximum items passed to work() (configurable via `set_max_noutput_items()`)

## Work Function Invocation

### Source Block Execution

For blocks with no inputs (sources):

```mermaid
graph TB
    Start["run_one_iteration()"]
    CheckOut["min_available_space()<br/>output_multiple,<br/>min_noutput_items"]
    
    CheckOut -->|"space == 0"| CheckCB{"output_blkd_cb_ready()"}
    CheckCB -->|Yes| CallCB["output_blocked_callback()"]
    CallCB -->|true| CheckOut
    CallCB -->|false| RetBlkd["Return BLKD_OUT"]
    CheckCB -->|No| RetBlkd
    
    CheckOut -->|"space == -1"| RetDone["Return DONE"]
    CheckOut -->|"space > 0"| SetupWork["Setup work vectors:<br/>d_output_items"]
    
    SetupWork --> CallWork["m->general_work(<br/>noutput_items,<br/>ninput_items,<br/>input_items,<br/>output_items)"]
    
    CallWork --> CheckRet{Return value?}
    CheckRet -->|"WORK_DONE"| SetDone["d->set_done(true)"]
    CheckRet -->|"WORK_CALLED_PRODUCE"| UseProduce["Use produce() values"]
    CheckRet -->|"n items"| UpdateBuf["d->produce_each(n)"]
    
    SetDone --> RetDone
    UseProduce --> PostWork["out_buf->post_work()"]
    UpdateBuf --> PostWork
    PostWork --> RetReady["Return READY"]
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:282-326]()

### Sink Block Execution

For blocks with no outputs (sinks):

```mermaid
graph TB
    Start["run_one_iteration()"]
    
    CheckIn["For each input:<br/>items_available()"]
    CheckIn --> CheckDone{"items < output_multiple<br/>&& input done?"}
    CheckDone -->|Yes| RetDone["Return DONE"]
    
    CheckDone -->|No| EstOut["Estimate noutput_items:<br/>items * relative_rate"]
    EstOut -->|"== 0"| CheckCB{"input_blkd_cb_ready()"}
    
    CheckCB -->|Yes| CallCB["input_blocked_callback()"]
    CallCB -->|true| CheckIn
    CallCB -->|false| RetBlkd["Return BLKD_IN"]
    CheckCB -->|No| RetBlkd
    
    EstOut -->|"> 0"| SetupWork["Setup work vectors:<br/>d_input_items,<br/>d_ninput_items"]
    
    SetupWork --> CallWork["m->general_work(<br/>noutput_items,<br/>ninput_items,<br/>input_items,<br/>output_items)"]
    
    CallWork --> CheckRet{Return value?}
    CheckRet -->|"WORK_DONE"| SetDone["d->set_done(true)"]
    CheckRet -->|"items"| CheckCons{"consume() called?"}
    
    CheckCons -->|No| UseRet["d->consume_each(items)"]
    CheckCons -->|Yes| UseCons["Use consume() values"]
    
    SetDone --> RetDone
    UseRet --> PostWork["in_buf->post_work()"]
    UseCons --> PostWork
    PostWork --> RetReady["Return READY"]
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:329-442]()

### General Block Execution

For blocks with both inputs and outputs:

```mermaid
graph TB
    Start["run_one_iteration()"]
    
    CheckIn["Check all input buffers:<br/>items_available()"]
    CheckOut["Check all output buffers:<br/>min_available_space()"]
    
    CheckIn --> CheckOut
    
    CheckOut --> Forecast["m->forecast(<br/>noutput_items,<br/>ninput_items_required)"]
    
    Forecast --> CheckAvail{"Enough input<br/>items?"}
    CheckAvail -->|No| CheckInCB{"input_blkd_cb_ready()"}
    CheckInCB -->|Yes| CallInCB["input_blocked_callback()"]
    CallInCB -->|true| CheckIn
    CallInCB -->|false| RetBlkdIn["Return BLKD_IN"]
    CheckInCB -->|No| RetBlkdIn
    
    CheckAvail -->|Yes| SetupWork["Setup work vectors:<br/>input_items,<br/>output_items,<br/>ninput_items"]
    
    SetupWork --> StartPC["start_perf_counters()"]
    StartPC --> CallWork["m->general_work()"]
    
    CallWork --> StopPC["stop_perf_counters()"]
    StopPC --> CheckRet{Return value?}
    
    CheckRet -->|"WORK_DONE"| SetDone["d->set_done(true)"]
    CheckRet -->|"WORK_CALLED_PRODUCE"| CheckProd["Use produce() values"]
    CheckRet -->|"n items"| SetProd["d->produce_each(n)"]
    
    CheckProd --> PropTags["propagate_tags()"]
    SetProd --> PropTags
    
    PropTags --> CheckCons{"consume() called?"}
    CheckCons -->|No| Err["ERROR: must call consume"]
    CheckCons -->|Yes| PostWork["Buffer post_work()"]
    
    SetDone --> RetDone["Return DONE"]
    PostWork --> RetReady["Return READY"]
    Err --> RetErr["Return error"]
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:444-680]()

## Tag Propagation

Tags are propagated after `work()` completes based on the block's tag propagation policy:

### Tag Propagation Policies

```mermaid
graph TB
    Start["propagate_tags()"]
    
    Policy{Tag Policy?}
    
    Policy -->|TPP_DONT| SkipDont["Skip propagation"]
    Policy -->|TPP_CUSTOM| SkipCustom["Skip propagation<br/>(block handles)"]
    Policy -->|TPP_TSB| SkipTSB["Skip propagation<br/>(tagged_stream_block)"]
    
    Policy -->|TPP_ALL_TO_ALL| AllToAll["For each input"]
    Policy -->|TPP_ONE_TO_ONE| OneToOne["For each input i"]
    
    AllToAll --> GetTags1["get_tags_in_range(<br/>start, end)"]
    GetTags1 --> CalcOff1["Adjust offset:<br/>offset * relative_rate"]
    CalcOff1 --> AddAll["Add to all<br/>output buffers"]
    
    OneToOne --> GetTags2["get_tags_in_range(<br/>start, end)"]
    GetTags2 --> CalcOff2["Adjust offset:<br/>offset * relative_rate"]
    CalcOff2 --> AddOne["Add to output i"]
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:111-241]()

The propagation uses either:
- **Floating point arithmetic**: For approximate relative rates (`d_relative_rate`)
- **Multiple precision arithmetic**: For exact rational rates (`d_mp_relative_rate`) to avoid accumulating errors

## Thread Management

### Thread Creation and Affinity

The `block_detail` class manages thread-related properties:

| Property | Function | Description |
|----------|----------|-------------|
| Processor Affinity | `set_processor_affinity()` | Pin thread to specific CPU cores |
| Thread Priority | `set_thread_priority()` | Set scheduling priority |
| Thread Handle | `thread` | Native thread handle for the block |

**Sources**: [gnuradio-runtime/lib/block_detail.cc:216-248]()

Thread management operations:
```mermaid
graph LR
    Block["block"]
    Detail["block_detail"]
    Thread["gr::thread"]
    
    Block -->|"set_processor_affinity(mask)"| Detail
    Block -->|"set_thread_priority(p)"| Detail
    
    Detail -->|"thread_bind_to_processor()"| Thread
    Detail -->|"set_thread_priority()"| Thread
    
    Thread -->|Platform-specific| OS["Operating System<br/>Scheduler"]
```

**Sources**: [gnuradio-runtime/include/gnuradio/block_detail.h:216-248]()

## Performance Counters

When enabled (`ENABLE_PERFORMANCE_COUNTERS`), the block_detail tracks execution metrics:

```mermaid
graph TB
    subgraph "Performance Metrics"
        WorkTime["d_avg_work_time<br/>d_var_work_time<br/>d_total_work_time"]
        Items["d_avg_noutput_items<br/>d_var_noutput_items<br/>d_total_noutput_items"]
        Produced["d_avg_nproduced<br/>d_var_nproduced"]
        BufferFull["d_avg_input_buffers_full<br/>d_avg_output_buffers_full"]
        Throughput["d_avg_throughput"]
    end
    
    Start["start_perf_counters()"]
    Work["work()"]
    Stop["stop_perf_counters()"]
    
    Start --> Work
    Work --> Stop
    
    Stop --> WorkTime
    Stop --> Items
    Stop --> Produced
    Stop --> BufferFull
    Stop --> Throughput
```

**Sources**: [gnuradio-runtime/lib/block_detail.cc:251-364]()

Metrics are updated using running average and variance calculations on each call to `stop_perf_counters()`. These can be queried via the block's performance counter API (e.g., `pc_work_time_avg()`, `pc_throughput_avg()`).

## Block Callbacks

Blocks can register callbacks for blocked conditions to implement custom behavior:

### Input Blocked Callback

When a block cannot proceed due to insufficient input:

```mermaid
sequenceDiagram
    participant Executor
    participant Buffer as buffer_reader
    participant Block
    
    Executor->>Buffer: input_blkd_cb_ready(items_required)
    Buffer-->>Executor: true/false
    
    alt Callback ready
        Executor->>Buffer: input_blocked_callback(items_required)
        Buffer->>Block: Custom callback logic
        Block-->>Buffer: true (retry) / false (stay blocked)
        Buffer-->>Executor: result
        
        alt Callback returns true
            Executor->>Executor: Retry work() invocation
        else Callback returns false
            Executor-->>Scheduler: BLKD_IN
        end
    else Callback not ready
        Executor-->>Scheduler: BLKD_IN
    end
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:371-391](), [gnuradio-runtime/include/gnuradio/buffer.h:186-201]()

### Output Blocked Callback

When a block cannot proceed due to insufficient output space:

```mermaid
sequenceDiagram
    participant Executor
    participant Buffer as buffer
    participant Block
    
    Executor->>Buffer: output_blkd_cb_ready(output_multiple)
    Buffer-->>Executor: true/false
    
    alt Callback ready
        Executor->>Buffer: output_blocked_callback(output_multiple)
        Buffer->>Block: Custom callback logic
        Block-->>Buffer: true (retry) / false (stay blocked)
        Buffer-->>Executor: result
        
        alt Callback returns true
            Executor->>Executor: Retry work() invocation
        else Callback returns false
            Executor-->>Scheduler: BLKD_OUT
        end
    else Callback not ready
        Executor-->>Scheduler: BLKD_OUT
    end
```

**Sources**: [gnuradio-runtime/lib/block_executor.cc:306-324](), [gnuradio-runtime/include/gnuradio/buffer.h:209-222]()

These callbacks enable advanced flow control mechanisms like custom buffer management and backpressure handling.

**Sources**: [gnuradio-runtime/lib/block_executor.cc](), [gnuradio-runtime/lib/block_detail.cc](), [gnuradio-runtime/lib/flat_flowgraph.cc](), [gnuradio-runtime/lib/scheduler.cc](), [gnuradio-runtime/lib/CMakeLists.txt:85-98](), [gnuradio-runtime/include/gnuradio/block_detail.h](), [gnuradio-runtime/include/gnuradio/buffer.h]()

---

# Page: Stream Tags and Metadata

# Stream Tags and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnuradio-runtime/include/gnuradio/block.h](gnuradio-runtime/include/gnuradio/block.h)
- [gnuradio-runtime/include/gnuradio/block_detail.h](gnuradio-runtime/include/gnuradio/block_detail.h)
- [gnuradio-runtime/include/gnuradio/buffer.h](gnuradio-runtime/include/gnuradio/buffer.h)
- [gnuradio-runtime/include/gnuradio/buffer_reader.h](gnuradio-runtime/include/gnuradio/buffer_reader.h)
- [gnuradio-runtime/include/gnuradio/flowgraph.h](gnuradio-runtime/include/gnuradio/flowgraph.h)
- [gnuradio-runtime/lib/block.cc](gnuradio-runtime/lib/block.cc)
- [gnuradio-runtime/lib/block_detail.cc](gnuradio-runtime/lib/block_detail.cc)
- [gnuradio-runtime/lib/block_executor.cc](gnuradio-runtime/lib/block_executor.cc)
- [gnuradio-runtime/lib/buffer.cc](gnuradio-runtime/lib/buffer.cc)
- [gnuradio-runtime/lib/buffer_reader.cc](gnuradio-runtime/lib/buffer_reader.cc)
- [gnuradio-runtime/lib/flat_flowgraph.cc](gnuradio-runtime/lib/flat_flowgraph.cc)
- [gnuradio-runtime/lib/flat_flowgraph.h](gnuradio-runtime/lib/flat_flowgraph.h)
- [gnuradio-runtime/lib/flowgraph.cc](gnuradio-runtime/lib/flowgraph.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway.h)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_gateway_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/block_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/buffer_reader_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/tagged_stream_block_python.cc)
- [gr-blocks/lib/check_lfsr_32k_s_impl.cc](gr-blocks/lib/check_lfsr_32k_s_impl.cc)
- [gr-blocks/lib/qa_block_tags.cc](gr-blocks/lib/qa_block_tags.cc)
- [gr-iio/lib/pluto_utils.cc](gr-iio/lib/pluto_utils.cc)

</details>



## Purpose and Scope

This document describes the stream tag system in GNU Radio, which provides a mechanism for attaching metadata to specific sample positions in data streams. Tags are key-value pairs associated with absolute sample offsets, allowing blocks to communicate control information, timing data, and other metadata alongside the sample stream. This system is fundamental to GNU Radio's signal processing architecture, enabling features like burst detection, timing synchronization, and protocol handling.

For information about the overall block framework and data flow, see [Block Framework](#2.1). For buffer management details, see [Buffer and Data Flow](#2.2).

## Tag Structure

Tags in GNU Radio are represented by the `tag_t` structure defined in [gnuradio-runtime/include/gnuradio/tags.h](). Each tag contains four fields:

| Field | Type | Description |
|-------|------|-------------|
| `offset` | `uint64_t` | Absolute item number where the tag is located |
| `key` | `pmt::pmt_t` | PMT symbol identifying the tag type |
| `value` | `pmt::pmt_t` | PMT value associated with the tag |
| `srcid` | `pmt::pmt_t` | Optional PMT identifying the source block |

The `offset` field represents the absolute item count in the stream (as returned by `nitems_written()`), not a relative position. The `key` field must be a PMT symbol, while `value` and `srcid` can be any PMT type.

**Sources:** [gnuradio-runtime/include/gnuradio/tags.h]()

## Tag Storage Architecture

```mermaid
graph TB
    subgraph "Block Output"
        Block["block<br/>d_detail"]
    end
    
    subgraph "Buffer Layer"
        Buffer["buffer<br/>d_item_tags:<br/>multimap&lt;uint64_t, tag_t&gt;"]
        WriterPtr["d_write_index<br/>d_abs_write_offset"]
    end
    
    subgraph "Buffer Readers"
        Reader1["buffer_reader<br/>d_read_index<br/>d_abs_read_offset<br/>d_attr_delay"]
        Reader2["buffer_reader<br/>d_read_index<br/>d_abs_read_offset<br/>d_attr_delay"]
    end
    
    subgraph "Tag Operations"
        AddTag["add_item_tag()<br/>Inserts tag at offset"]
        GetTags["get_tags_in_range()<br/>Retrieves tags"]
        PruneTags["prune_tags()<br/>Removes old tags"]
    end
    
    Block --> Buffer
    Buffer --> Reader1
    Buffer --> Reader2
    
    Block -.calls.-> AddTag
    Reader1 -.calls.-> GetTags
    Buffer -.calls.-> PruneTags
    
    AddTag --> Buffer
    GetTags --> Buffer
```

Tags are stored in the `buffer` object in a `std::multimap<uint64_t, tag_t>` called `d_item_tags` [gnuradio-runtime/include/gnuradio/buffer.h:307](). The multimap is indexed by the tag's offset, allowing efficient range queries. Multiple tags can exist at the same offset.

When blocks write to a buffer, they can attach tags at specific absolute offsets. These tags persist in the buffer until they are pruned, typically when all downstream readers have moved past them.

**Sources:** [gnuradio-runtime/include/gnuradio/buffer.h:66-361](), [gnuradio-runtime/lib/buffer.cc:162-205]()

## Adding Tags to Output Streams

Blocks add tags to their output streams using the `add_item_tag()` method. There are two variants:

**Variant 1: Tag Object**
```cpp
void add_item_tag(unsigned int which_output, const tag_t& tag);
```

**Variant 2: Individual Components**
```cpp
void add_item_tag(unsigned int which_output, 
                  uint64_t abs_offset,
                  const pmt::pmt_t& key,
                  const pmt::pmt_t& value,
                  const pmt::pmt_t& srcid = pmt::PMT_F);
```

The `abs_offset` parameter must be the absolute item number, typically obtained from `nitems_written(which_output) + relative_position`.

### Tag Addition Flow

```mermaid
sequenceDiagram
    participant Block as "block::add_item_tag()"
    participant Detail as "block_detail"
    participant Buffer as "buffer"
    participant Multimap as "d_item_tags"
    
    Block->>Detail: add_item_tag(which_output, tag)
    Note over Block,Detail: gnuradio-runtime/lib/block.cc:216-218
    
    Detail->>Detail: Validate key is PMT symbol
    Note over Detail: gnuradio-runtime/lib/block_detail.cc:166-173
    
    Detail->>Buffer: add_item_tag(tag)
    
    Buffer->>Buffer: Lock mutex
    Buffer->>Multimap: insert(tag.offset, tag)
    Note over Buffer,Multimap: gnuradio-runtime/lib/buffer.cc:162-166
    Buffer->>Buffer: Unlock mutex
```

The tag is immediately added to the buffer's multimap under mutex protection. Tags can be added at any offset that has been or will be written.

**Sources:** [gnuradio-runtime/include/gnuradio/block.h:818-848](), [gnuradio-runtime/lib/block.cc:216-218](), [gnuradio-runtime/lib/block_detail.cc:166-174](), [gnuradio-runtime/lib/buffer.cc:162-166]()

## Retrieving Tags from Input Streams

Blocks retrieve tags from input streams using several methods:

### Method Comparison

| Method | Use Case | Offset Type |
|--------|----------|-------------|
| `get_tags_in_range()` | Query specific absolute range | Absolute offsets |
| `get_tags_in_window()` | Query relative to current read position | Relative offsets |
| `get_first_tag_in_range()` | Find first matching tag efficiently | Absolute offsets |

### get_tags_in_range()

```cpp
void get_tags_in_range(std::vector<tag_t>& v,
                       unsigned int which_input,
                       uint64_t abs_start,
                       uint64_t abs_end);

void get_tags_in_range(std::vector<tag_t>& v,
                       unsigned int which_input,
                       uint64_t abs_start,
                       uint64_t abs_end,
                       const pmt::pmt_t& key);
```

Returns all tags (or tags with specific key) in the range `[abs_start, abs_end)`. The range uses absolute item numbers.

### get_tags_in_window()

```cpp
void get_tags_in_window(std::vector<tag_t>& v,
                        unsigned int which_input,
                        uint64_t rel_start,
                        uint64_t rel_end);

void get_tags_in_window(std::vector<tag_t>& v,
                        unsigned int which_input,
                        uint64_t rel_start,
                        uint64_t rel_end,
                        const pmt::pmt_t& key);
```

Returns tags in a window relative to the current read position. Internally converts to absolute offsets: `abs_start = nitems_read(which_input) + rel_start`.

### get_first_tag_in_range()

```cpp
std::optional<gr::tag_t> get_first_tag_in_range(
    unsigned which_input,
    uint64_t start,
    uint64_t end,
    std::function<bool(const gr::tag_t&)> predicate);

std::optional<gr::tag_t> get_first_tag_in_range(
    unsigned which_input,
    uint64_t start,
    uint64_t end,
    const pmt::pmt_t& key);
```

Returns the first tag matching a predicate or key. Returns `std::nullopt` if no match found. More efficient than retrieving all tags when only the first is needed.

### Tag Retrieval with Sample Delay

When retrieving tags, the `buffer_reader` automatically adjusts tag offsets based on the reader's declared sample delay (`d_attr_delay`). Tags are shifted forward by the delay amount [gnuradio-runtime/lib/buffer_reader.cc:136-158]().

**Sources:** [gnuradio-runtime/include/gnuradio/block.h:850-927](), [gnuradio-runtime/lib/block.cc:221-277](), [gnuradio-runtime/include/gnuradio/buffer_reader.h:82-143](), [gnuradio-runtime/lib/buffer_reader.cc:136-173]()

## Tag Propagation Policies

GNU Radio provides five tag propagation policies that control how tags automatically flow from input streams to output streams:

```mermaid
graph LR
    subgraph "Tag Propagation Policies"
        direction TB
        TPP_DONT["TPP_DONT (0)<br/>No automatic propagation"]
        TPP_ALL["TPP_ALL_TO_ALL (1)<br/>All inputs → All outputs"]
        TPP_ONE["TPP_ONE_TO_ONE (2)<br/>Input N → Output N"]
        TPP_CUSTOM["TPP_CUSTOM (3)<br/>Block implements custom logic"]
        TPP_TSB["TPP_TSB (4)<br/>Tagged stream block handling"]
    end
```

### Policy Descriptions

| Policy | Value | Behavior |
|--------|-------|----------|
| `TPP_DONT` | 0 | Scheduler does not propagate tags; block controls all tagging |
| `TPP_ALL_TO_ALL` | 1 | Tags from all inputs propagate to all outputs with offset adjustment |
| `TPP_ONE_TO_ONE` | 2 | Tag from input N goes to output N only (requires equal input/output counts) |
| `TPP_CUSTOM` | 3 | Block implements application-specific forwarding |
| `TPP_TSB` | 4 | Special handling for tagged stream blocks |

The policy is set using:
```cpp
void set_tag_propagation_policy(tag_propagation_policy_t p);
```

The default policy is `TPP_ALL_TO_ALL` [gnuradio-runtime/lib/block.cc:50]().

**Sources:** [gnuradio-runtime/include/gnuradio/block.h:73-85](), [gnuradio-runtime/lib/block.cc:279-287]()

## Tag Propagation Mechanism

The scheduler automatically propagates tags based on the configured policy during block execution:

```mermaid
sequenceDiagram
    participant BE as "block_executor"
    participant PropFunc as "propagate_tags()"
    participant InBuf as "Input buffer_reader"
    participant OutBuf as "Output buffer"
    
    BE->>BE: run_one_iteration()
    Note over BE: Before calling work()
    
    BE->>BE: Record start_nitems_read[]
    
    BE->>BE: Call block->general_work()
    Note over BE: Block processes data
    
    BE->>PropFunc: propagate_tags()
    Note over PropFunc: gnuradio-runtime/lib/block_executor.cc:111-241
    
    PropFunc->>PropFunc: Check policy
    
    alt TPP_DONT or TPP_CUSTOM or TPP_TSB
        PropFunc->>PropFunc: Return (no propagation)
    end
    
    alt TPP_ALL_TO_ALL
        loop For each input
            PropFunc->>InBuf: get_tags_in_range(start, end)
            InBuf-->>PropFunc: tags
            loop For each output
                PropFunc->>PropFunc: Adjust offset by relative_rate
                PropFunc->>OutBuf: add_item_tag(adjusted_tag)
            end
        end
    end
    
    alt TPP_ONE_TO_ONE
        loop For each input i
            PropFunc->>InBuf: get_tags_in_range(start, end)
            InBuf-->>PropFunc: tags
            PropFunc->>PropFunc: Adjust offset by relative_rate
            PropFunc->>OutBuf: add_item_tag to output i
        end
    end
```

### Offset Adjustment During Propagation

When tags propagate through blocks with non-unity relative rates (decimators/interpolators), their offsets are adjusted:

**For floating-point rates:**
```cpp
new_offset = std::llround((double)old_offset * relative_rate);
```

**For rational rates (more accurate):**
```cpp
mpz_class offset = old_offset;
offset = offset * mp_relative_rate + 0.5;
new_offset = offset.get_ui();
```

The rational computation uses arbitrary-precision integers to avoid accumulating rounding errors [gnuradio-runtime/lib/block_executor.cc:166-182]().

**Sources:** [gnuradio-runtime/lib/block_executor.cc:111-241]()

## Sample Delay and Tag Offsets

Blocks can declare a sample delay to accurately track where samples are in processing pipelines, particularly for blocks with internal buffering (e.g., FIR filters):

```mermaid
graph LR
    subgraph "Block with Delay"
        Input["Input<br/>nitems_read = 1000"]
        Filter["FIR Filter<br/>delay = 5 taps"]
        Output["Output<br/>nitems_written = 995"]
    end
    
    Input -->|"Tag at 1000"| Filter
    Filter -->|"Tag at 1000+5 = 1005"| Output
    
    style Filter fill:#f9f9f9
```

### Declaring Sample Delay

```cpp
// For all ports
void declare_sample_delay(unsigned delay);

// For specific port
void declare_sample_delay(int which, unsigned delay);
```

When a delay is declared:
1. The `buffer_reader` stores the delay in `d_attr_delay` [gnuradio-runtime/lib/buffer_reader.cc:86-89]()
2. Tag offsets are automatically adjusted when retrieved [gnuradio-runtime/lib/buffer_reader.cc:150-154]()
3. The buffer tracks maximum delay across all readers for tag pruning [gnuradio-runtime/lib/buffer.cc:194]()

### Impact on Tag Retrieval

When a block retrieves tags, the offsets are automatically adjusted:
```cpp
tag_t retrieved_tag = original_tag;
retrieved_tag.offset += d_attr_delay;
```

This ensures downstream blocks see tags at the correct logical position accounting for processing delay.

**Sources:** [gnuradio-runtime/include/gnuradio/block.h:101-136](), [gnuradio-runtime/lib/block.cc:70-89](), [gnuradio-runtime/lib/buffer_reader.cc:86-91, 150-154]()

## Tag Pruning and Memory Management

As the flowgraph runs, tags accumulate in buffers. To prevent unbounded memory growth, old tags are pruned when they are no longer accessible to any reader:

```mermaid
graph TB
    subgraph "Buffer State"
        Tags["d_item_tags<br/>multimap"]
        WriteIdx["d_write_index<br/>= 10000"]
        MaxDelay["d_max_reader_delay<br/>= 100"]
    end
    
    subgraph "Readers"
        R1["Reader 1<br/>read_index = 9500"]
        R2["Reader 2<br/>read_index = 9800"]
    end
    
    subgraph "Pruning Logic"
        MinRead["min_items_read = 9500"]
        Threshold["prune_threshold =<br/>min_read + max_delay + bufsize"]
        Prune["prune_tags(threshold)"]
    end
    
    R1 --> MinRead
    R2 --> MinRead
    MinRead --> Threshold
    MaxDelay --> Threshold
    Threshold --> Prune
    Prune --> Tags
```

### Pruning Process

Tags are pruned by the `prune_tags()` method [gnuradio-runtime/lib/buffer.cc:168-205]():

1. Calculate the pruning threshold: `max_time = min_items_read + max_reader_delay + bufsize`
2. Iterate through the multimap from oldest to newest
3. Remove tags where `tag.offset + max_reader_delay + bufsize < max_time`
4. Stop when a tag is found that should be kept (sorted map optimization)

Pruning is called from `block_executor::min_available_space()` during each scheduling iteration, using the buffer's mutex to ensure thread safety.

**Sources:** [gnuradio-runtime/include/gnuradio/buffer.h:154-159](), [gnuradio-runtime/lib/buffer.cc:168-205](), [gnuradio-runtime/lib/block_executor.cc:56-109]()

## Tag Propagation Example

The test file demonstrates a practical tag propagation scenario:

```mermaid
graph LR
    Src["null_source"] --> Head["head<br/>(N=40000)"]
    Head --> Ann0["annotator_alltoall<br/>Adds tags every 10000"]
    
    Ann0 -->|Output 0| Ann1["annotator_alltoall"]
    Ann0 -->|Output 1| Ann2["annotator_alltoall"]
    
    Ann1 --> Ann3["annotator_alltoall"]
    Ann2 --> Ann4["annotator_alltoall"]
    
    Ann3 --> Snk0["null_sink"]
    Ann4 --> Snk1["null_sink"]
    
    style Ann0 fill:#f9f9f9
    style Ann1 fill:#f9f9f9
    style Ann2 fill:#f9f9f9
    style Ann3 fill:#f9f9f9
    style Ann4 fill:#f9f9f9
```

In this test topology:
- `Ann0` adds tags at offsets 0, 10000, 20000, 30000 with alternating output ports
- `Ann1` and `Ann2` receive tags from `Ann0` and add their own tags
- `Ann3` receives tags from both `Ann0` (propagated) and `Ann1` (direct)
- `Ann4` receives tags from both `Ann0` (propagated) and `Ann2` (direct)
- Final tag counts: Ann3 has 8 tags (4 from Ann0 + 4 from Ann1), Ann4 has 8 tags (4 from Ann0 + 4 from Ann2)

This demonstrates `TPP_ALL_TO_ALL` policy where tags from upstream blocks automatically propagate through the graph.

**Sources:** [gr-blocks/lib/qa_block_tags.cc:75-157]()

---

# Page: GNU Radio Companion (GRC)

# GNU Radio Companion (GRC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-blocks/examples/py_snippets_demo.grc](gr-blocks/examples/py_snippets_demo.grc)
- [gr-blocks/grc/blocks_wavfile_source.block.yml](gr-blocks/grc/blocks_wavfile_source.block.yml)
- [grc/blocks/grc.tree.yml](grc/blocks/grc.tree.yml)
- [grc/blocks/json_config.block.yml](grc/blocks/json_config.block.yml)
- [grc/blocks/message.domain.yml](grc/blocks/message.domain.yml)
- [grc/blocks/options.block.yml](grc/blocks/options.block.yml)
- [grc/blocks/parameter.block.yml](grc/blocks/parameter.block.yml)
- [grc/blocks/snippet.block.yml](grc/blocks/snippet.block.yml)
- [grc/blocks/stream.domain.yml](grc/blocks/stream.domain.yml)
- [grc/blocks/variable.block.yml](grc/blocks/variable.block.yml)
- [grc/blocks/variable_function_probe.block.yml](grc/blocks/variable_function_probe.block.yml)
- [grc/blocks/variable_struct.block.yml.py](grc/blocks/variable_struct.block.yml.py)
- [grc/blocks/yaml_config.block.yml](grc/blocks/yaml_config.block.yml)
- [grc/converter/block.py](grc/converter/block.py)
- [grc/converter/main.py](grc/converter/main.py)
- [grc/core/Connection.py](grc/core/Connection.py)
- [grc/core/Constants.py](grc/core/Constants.py)
- [grc/core/FlowGraph.py](grc/core/FlowGraph.py)
- [grc/core/Messages.py](grc/core/Messages.py)
- [grc/core/base.py](grc/core/base.py)
- [grc/core/blocks/__init__.py](grc/core/blocks/__init__.py)
- [grc/core/blocks/_build.py](grc/core/blocks/_build.py)
- [grc/core/blocks/_flags.py](grc/core/blocks/_flags.py)
- [grc/core/blocks/block.py](grc/core/blocks/block.py)
- [grc/core/blocks/dummy.py](grc/core/blocks/dummy.py)
- [grc/core/blocks/embedded_python.py](grc/core/blocks/embedded_python.py)
- [grc/core/blocks/virtual.py](grc/core/blocks/virtual.py)
- [grc/core/cache.py](grc/core/cache.py)
- [grc/core/default_flow_graph.grc](grc/core/default_flow_graph.grc)
- [grc/core/generator/FlowGraphProxy.py](grc/core/generator/FlowGraphProxy.py)
- [grc/core/generator/Generator.py](grc/core/generator/Generator.py)
- [grc/core/io/yaml.py](grc/core/io/yaml.py)
- [grc/core/params/dtypes.py](grc/core/params/dtypes.py)
- [grc/core/params/param.py](grc/core/params/param.py)
- [grc/core/platform.py](grc/core/platform.py)
- [grc/core/ports/port.py](grc/core/ports/port.py)
- [grc/core/schema_checker/block.py](grc/core/schema_checker/block.py)
- [grc/core/utils/__init__.py](grc/core/utils/__init__.py)
- [grc/core/utils/descriptors/evaluated.py](grc/core/utils/descriptors/evaluated.py)
- [grc/core/utils/expr_utils.py](grc/core/utils/expr_utils.py)
- [grc/core/utils/flow_graph_complexity.py](grc/core/utils/flow_graph_complexity.py)
- [grc/core/utils/system.py](grc/core/utils/system.py)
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
- [grc/gui/external_editor.py](grc/gui/external_editor.py)
- [grc/gui_qt/Constants.py](grc/gui_qt/Constants.py)
- [grc/gui_qt/Platform.py](grc/gui_qt/Platform.py)
- [grc/gui_qt/Utils.py](grc/gui_qt/Utils.py)
- [grc/gui_qt/base.py](grc/gui_qt/base.py)
- [grc/gui_qt/components/block_library.py](grc/gui_qt/components/block_library.py)
- [grc/gui_qt/components/canvas/block.py](grc/gui_qt/components/canvas/block.py)
- [grc/gui_qt/components/canvas/colors.py](grc/gui_qt/components/canvas/colors.py)
- [grc/gui_qt/components/canvas/connection.py](grc/gui_qt/components/canvas/connection.py)
- [grc/gui_qt/components/canvas/flowgraph.py](grc/gui_qt/components/canvas/flowgraph.py)
- [grc/gui_qt/components/canvas/port.py](grc/gui_qt/components/canvas/port.py)
- [grc/gui_qt/components/console.py](grc/gui_qt/components/console.py)
- [grc/gui_qt/components/executor.py](grc/gui_qt/components/executor.py)
- [grc/gui_qt/components/flowgraph_view.py](grc/gui_qt/components/flowgraph_view.py)
- [grc/gui_qt/components/variable_editor.py](grc/gui_qt/components/variable_editor.py)
- [grc/gui_qt/components/wiki_tab.py](grc/gui_qt/components/wiki_tab.py)
- [grc/gui_qt/components/window.py](grc/gui_qt/components/window.py)
- [grc/gui_qt/grc.py](grc/gui_qt/grc.py)
- [grc/gui_qt/resources/available_preferences.yml](grc/gui_qt/resources/available_preferences.yml)
- [grc/main.py](grc/main.py)
- [grc/tests/test_block_flags.py](grc/tests/test_block_flags.py)
- [grc/tests/test_evaled_property.py](grc/tests/test_evaled_property.py)
- [grc/tests/test_qtbot.py](grc/tests/test_qtbot.py)

</details>



GNU Radio Companion (GRC) is the visual flowgraph design tool for GNU Radio. It provides a graphical interface for constructing signal processing flowgraphs by connecting blocks, and generates executable Python or C++ code from these visual designs. This document covers GRC's architecture, including the core data model, GUI implementations, code generation system, and block definition framework.

For information about the GNU Radio runtime that executes the generated code, see [GNU Radio Runtime](#2). For details on signal processing modules and blocks, see [Signal Processing Modules](#4).

## Architecture Overview

GRC follows a layered architecture that separates the core data model from GUI presentation and code generation:

**GRC Architecture Layers**

```mermaid
graph TB
    subgraph "GUI Layer"
        GTK["GTK GUI<br/>grc/gui/Application.py<br/>grc/gui/MainWindow.py"]
        Qt["Qt GUI<br/>grc/gui_qt/grc.py<br/>grc/gui_qt/components/window.py"]
    end
    
    subgraph "Core Platform Layer"
        Platform["Platform<br/>grc/core/platform.py<br/>Block library management"]
        FlowGraph["FlowGraph<br/>grc/core/FlowGraph.py<br/>Data model"]
        Elements["Elements<br/>Block, Param, Port, Connection"]
    end
    
    subgraph "Definition Layer"
        BlockYAML["Block YAML Definitions<br/>*.block.yml"]
        DomainYAML["Domain Definitions<br/>*.domain.yml"]
        Templates["Mako Templates<br/>*.mako files"]
    end
    
    subgraph "Generation Layer"
        Generator["Generator<br/>grc/core/generator/Generator.py"]
        Workflows["Workflow Modules<br/>python_nogui, qt_gui, etc."]
    end
    
    GTK --> Platform
    Qt --> Platform
    Platform --> FlowGraph
    FlowGraph --> Elements
    Platform --> BlockYAML
    Platform --> DomainYAML
    Generator --> Templates
    Generator --> Workflows
    FlowGraph --> Generator
    BlockYAML --> Elements
```

Sources: [grc/gui/Application.py:31-48](), [grc/gui_qt/components/window.py:69-148](), [grc/core/platform.py:34-62](), [grc/core/FlowGraph.py:25-52]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `Application` | [grc/gui/Application.py]() | GTK application entry point, action handler |
| `MainWindow` (GTK) | [grc/gui/MainWindow.py]() | GTK main window with notebook, panels |
| `MainWindow` (Qt) | [grc/gui_qt/components/window.py]() | Qt main window with tab widget, docks |
| `Platform` | [grc/core/platform.py]() | Manages block library, configuration, workflows |
| `FlowGraph` | [grc/core/FlowGraph.py]() | Core data model for flowgraph |
| `Generator` | [grc/core/generator/Generator.py]() | Transforms flowgraph to executable code |
| `Block` | [grc/core/blocks/block.py]() | Block definition and behavior |
| `Param` | [grc/core/params/param.py]() | Parameter definitions and validation |

Sources: [grc/gui/Application.py:31-48](), [grc/main.py:73-99](), [grc/core/platform.py:34-62]()

## Core Data Model

The GRC core data model represents flowgraphs as a hierarchy of elements that can be serialized, validated, and transformed into executable code.

**Core Element Hierarchy**

```mermaid
graph TB
    Element["Element<br/>grc/core/base.py<br/>Base class with validate()"]
    
    FlowGraph["FlowGraph<br/>grc/core/FlowGraph.py<br/>Contains blocks + connections"]
    Block["Block<br/>grc/core/blocks/block.py<br/>Processing element"]
    Connection["Connection<br/>grc/core/Connection.py<br/>Links ports"]
    
    Param["Param<br/>grc/core/params/param.py<br/>Block parameter"]
    Port["Port<br/>grc/core/ports/base.py<br/>Input/output port"]
    
    Element --> FlowGraph
    Element --> Block
    Element --> Connection
    Element --> Param
    Element --> Port
    
    FlowGraph -- "contains" --> Block
    FlowGraph -- "contains" --> Connection
    Block -- "has" --> Param
    Block -- "has" --> Port
    Connection -- "connects" --> Port
```

Sources: [grc/core/FlowGraph.py:25-52](), [grc/core/blocks/block.py:33-90](), [grc/core/Connection.py:16-68](), [grc/core/params/param.py:23-83]()

### FlowGraph Class

The `FlowGraph` class is the top-level container for a complete flowgraph design:

```python
# Key attributes from grc/core/FlowGraph.py
class FlowGraph(Element):
    options_block: Block          # Special block with flowgraph options
    blocks: List[Block]            # All blocks in flowgraph
    connections: Set[Connection]   # All connections
    namespace: dict                # Evaluated namespace for variables
    _eval_cache: dict              # Cache for expression evaluation
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `new_block(block_id, **kwargs)` | Create and add a new block |
| `connect(porta, portb, params)` | Create connection between ports |
| `remove_element(element)` | Remove block/connection |
| `get_variables()` | Get all variable blocks sorted by dependency |
| `evaluate(expr, namespace)` | Evaluate expression in flowgraph namespace |
| `export_data()` | Serialize to nested dict for .grc file |
| `import_data(data)` | Deserialize from .grc file data |

Sources: [grc/core/FlowGraph.py:25-194](), [grc/core/FlowGraph.py:325-548]()

### Block Class

The `Block` class represents a signal processing block with parameters and ports:

```python
# Key attributes from grc/core/blocks/block.py
class Block(Element):
    key: str                       # Block type identifier
    label: str                     # Display label
    params: OrderedDict[str, Param]  # Block parameters
    sinks: List[Port]              # Input ports
    sources: List[Port]            # Output ports
    templates: MakoTemplates       # Code generation templates
    states: dict                   # enabled/disabled/bypassed state
```

**Block Lifecycle:**

1. **Instantiation**: Created from YAML definition via `Platform.make_block()`
2. **Rewrite**: Parameters evaluated, ports adjusted for `nports` - [grc/core/blocks/block.py:108-151]()
3. **Validation**: Constraints checked, errors collected - [grc/core/blocks/block.py:234-295]()
4. **Code Generation**: Templates rendered with block state - Used by `Generator`

Sources: [grc/core/blocks/block.py:33-90](), [grc/core/blocks/block.py:108-295]()

### Parameter Types

Parameters are defined with specific data types that determine validation and GUI widgets:

| `dtype` | Purpose | Validator |
|---------|---------|-----------|
| `id` | Block identifier | Must be valid Python identifier - [grc/core/params/dtypes.py:34-66]() |
| `raw` | Python expression | Evaluated as-is |
| `enum` | Enumerated options | One of predefined values |
| `int`, `float`, `complex` | Numeric types | Type-checked |
| `int_vector`, `float_vector` | Numeric lists | Type-checked lists |
| `string` | String value | Quoted automatically |
| `file_open`, `file_save` | File paths | File selection widget |
| `bool` | Boolean | True/False |

Sources: [grc/core/Constants.py:56-65](), [grc/core/params/dtypes.py:31-162]()

### Connection Validation

Connections between ports are validated based on domain and data type compatibility:

```python
# From grc/core/Connection.py
class Connection(Element):
    source_port: Port  # Output port
    sink_port: Port    # Input port
    
    def validate(self):
        # Domain must match
        # Type must be compatible (exact or alias)
        # Sink can only have one connection
```

Type compatibility uses the `ALIASES_OF` mapping defined in [grc/core/Constants.py:128-144]() to allow connections between aliased types (e.g., `complex` and `fc32`).

Sources: [grc/core/Connection.py:16-68](), [grc/core/Connection.py:70-135]()

## Block Definition System

Blocks are defined using YAML files with the `.block.yml` extension. The `Platform` class loads these definitions and constructs `Block` instances.

**Block Definition Loading Flow**

```mermaid
sequenceDiagram
    participant Platform
    participant Cache
    participant BlockLoader
    participant Block
    participant YAML
    
    Platform->>Cache: Check cache_v2.json
    Cache-->>Platform: Cached data or None
    
    alt Cache miss
        Platform->>BlockLoader: Load *.block.yml files
        BlockLoader->>YAML: Parse YAML
        YAML-->>BlockLoader: Block definition dict
        BlockLoader->>Platform: Block data
        Platform->>Cache: Update cache
    end
    
    Platform->>Block: Create Block instance
    Block->>Block: Initialize params, ports
    Block-->>Platform: Block ready
```

Sources: [grc/core/platform.py:124-186]()

### YAML Block Structure

A typical block definition includes:

```yaml
# From block YAML structure
id: block_identifier          # Unique block ID
label: Block Name             # Display name
category: [Category, Subcategory]
flags: [python, cpp]          # Supported languages

parameters:                   # Block parameters
- id: param_id
  label: Parameter Label
  dtype: int
  default: '0'
  hide: ${ 'part' if condition else 'none' }

inputs:                       # Input ports
- label: in
  domain: stream
  dtype: complex
  
outputs:                      # Output ports
- label: out
  domain: stream
  dtype: complex

templates:                    # Code generation
  imports: from gnuradio import blocks
  make: blocks.block_name(${param1}, ${param2})

file_format: 1
```

Sources: [grc/blocks/options.block.yml](), [grc/core/platform.py:196-237]()

### Block Categories

Blocks are organized into categories for display in the block tree. Categories are hierarchical tuples stored in `Block.category`:

```python
# Examples from block definitions
('Core', 'Type Converters')       # In-tree GNU Radio blocks
('Custom', 'My Blocks')           # Custom/OOT blocks
('(no module specified)',)        # Uncategorized blocks
```

The `BlockTreeWindow` (GTK) or `BlockLibraryDock` (Qt) display these as a tree structure.

Sources: [grc/gui/BlockTreeWindow.py:127-177](), [grc/core/blocks/block.py:39-41]()

### Dynamic Block Generation

Some blocks are generated programmatically rather than from static YAML. For example, UHD blocks support multiple channels and motherboards, requiring hundreds of parameters:

```python
# From gr-uhd/grc/gen_uhd_usrp_blocks.py
# Generates uhd_usrp_source.block.yml and uhd_usrp_sink.block.yml
# with parameters for 32 channels, 8 motherboards
```

This script creates comprehensive block definitions with all UHD tuning parameters dynamically.

Sources: Referenced in architecture diagrams, implemented in `gr-uhd` module

## GUI Implementations

GRC provides two complete GUI implementations that share the same core data model:

### GTK GUI Architecture

The GTK implementation uses GTK+ 3 with GObject signals for communication:

**GTK Component Structure**

```mermaid
graph TB
    App["Application<br/>grc/gui/Application.py<br/>Gtk.Application subclass"]
    MainWin["MainWindow<br/>grc/gui/MainWindow.py<br/>Main window container"]
    Notebook["Notebook<br/>grc/gui/Notebook.py<br/>Tab container for flowgraphs"]
    Page["Page<br/>Each flowgraph tab"]
    
    BlockTree["BlockTreeWindow<br/>grc/gui/BlockTreeWindow.py<br/>Block selection panel"]
    Console["Console<br/>grc/gui/Console.py<br/>Output display"]
    VarEditor["VariableEditor<br/>grc/gui/VariableEditor.py<br/>Variable management"]
    
    DrawArea["DrawingArea<br/>grc/gui/DrawingArea.py<br/>Cairo canvas"]
    FlowGraphCanvas["FlowGraph<br/>grc/gui/canvas/flowgraph.py<br/>Drawable flowgraph"]
    
    Actions["Actions<br/>grc/gui/Actions.py<br/>Gio.SimpleAction registry"]
    
    App --> MainWin
    MainWin --> Notebook
    MainWin --> BlockTree
    MainWin --> Console
    MainWin --> VarEditor
    
    Notebook --> Page
    Page --> DrawArea
    DrawArea --> FlowGraphCanvas
    
    App --> Actions
    MainWin --> Actions
```

Sources: [grc/gui/Application.py:31-76](), [grc/gui/MainWindow.py:33-149](), [grc/gui/DrawingArea.py:17-84]()

### Action System

The GTK GUI uses a centralized action system for all user interactions:

```python
# From grc/gui/Actions.py
class Action(Gio.SimpleAction):
    name: str           # Action identifier
    label: str          # Menu label
    tooltip: str        # Tooltip text
    icon_name: str      # Icon identifier
    keypresses: List[str]  # Keyboard shortcuts
    
# Actions are registered globally
FLOW_GRAPH_NEW = actions.register("app.flowgraph.new", 
                                   label='_New',
                                   keypresses=["<Ctrl>n"])
```

All actions are connected to `Application._handle_action()` which dispatches to appropriate handlers. This includes file operations, editing, block manipulation, and code generation.

Sources: [grc/gui/Actions.py:132-230](), [grc/gui/Actions.py:246-742](), [grc/gui/Application.py:107-656]()

### Qt GUI Architecture

The Qt implementation provides equivalent functionality with Qt widgets:

**Qt Component Structure**

```mermaid
graph TB
    QApp["Application<br/>grc/gui_qt/grc.py<br/>QApplication"]
    MainWin["MainWindow<br/>grc/gui_qt/components/window.py<br/>QMainWindow"]
    TabWidget["QTabWidget<br/>Flowgraph tabs"]
    FlowView["FlowgraphView<br/>QGraphicsView"]
    
    BlockLib["BlockLibraryDock<br/>grc/gui_qt/components/block_library.py<br/>Block tree"]
    ConsoleDock["Console dock<br/>Output display"]
    VarDock["VariableEditorDock<br/>grc/gui_qt/components/variable_editor.py<br/>Variable table"]
    
    Scene["FlowgraphScene<br/>grc/gui_qt/components/canvas/flowgraph.py<br/>QGraphicsScene"]
    BlockItem["BlockGraphicsItem<br/>grc/gui_qt/components/canvas/block.py<br/>Visual block"]
    
    QActions["QAction objects<br/>createActions()"]
    
    QApp --> MainWin
    MainWin --> TabWidget
    MainWin --> BlockLib
    MainWin --> ConsoleDock
    MainWin --> VarDock
    
    TabWidget --> FlowView
    FlowView --> Scene
    Scene --> BlockItem
    
    MainWin --> QActions
```

Sources: [grc/gui_qt/components/window.py:69-236](), [grc/gui_qt/components/canvas/flowgraph.py:1-150](), [grc/gui_qt/components/block_library.py:1-50]()

### Canvas Rendering

Both implementations provide a visual canvas for flowgraph design:

**GTK**: Uses Cairo for 2D drawing - [grc/gui/DrawingArea.py:234-251]()
- `DrawingArea` handles mouse/keyboard events
- `FlowGraph` (canvas subclass) renders blocks, connections
- Drawing occurs in `draw()` callback

**Qt**: Uses QGraphicsScene/QGraphicsView framework - [grc/gui_qt/components/canvas/flowgraph.py]()
- `FlowgraphScene` manages graphics items
- `BlockGraphicsItem`, `ConnectionGraphicsItem` render elements
- Uses Qt's automatic scene management

Sources: [grc/gui/DrawingArea.py:17-262](), [grc/gui/canvas/flowgraph.py:45-105](), [grc/gui_qt/components/canvas/flowgraph.py:1-150]()

## Code Generation System

GRC transforms visual flowgraphs into executable Python or C++ code using Mako templates.

**Code Generation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant FlowGraph
    participant Generator
    participant Templates
    participant File
    participant Executor
    
    User->>GUI: Click Generate (F5)
    GUI->>FlowGraph: validate()
    FlowGraph-->>GUI: is_valid()
    
    alt Valid flowgraph
        GUI->>Generator: Generator(flow_graph, output_dir)
        Generator->>FlowGraph: get_option('generator_module')
        Generator->>Generator: Load workflow module
        
        Generator->>Templates: Render 'imports'
        Templates-->>Generator: Import statements
        
        Generator->>Templates: Render 'variables'
        Templates-->>Generator: Variable definitions
        
        Generator->>Templates: Render 'blocks'
        Templates-->>Generator: Block instantiation
        
        Generator->>Templates: Render 'connections'
        Templates-->>Generator: connect() calls
        
        Generator->>File: Write .py file
        
        alt Execute (F6)
            User->>GUI: Click Execute
            GUI->>Executor: ExecFlowGraphThread()
            Executor->>File: subprocess.Popen(python file)
        end
    end
```

Sources: [grc/core/generator/Generator.py:11-45](), [grc/gui/Application.py:636-665](), [grc/gui/Executor.py:18-66]()

### Generator Class

The `Generator` class is an adapter that loads the appropriate workflow-specific generator:

```python
# From grc/core/generator/Generator.py
class Generator:
    def __init__(self, flow_graph, output_dir):
        self.generator_class_name = flow_graph.get_option('generator_class_name')
        self.generator_module = flow_graph.get_option('generator_module')
        
        generator_module = importlib.import_module(self.generator_module)
        generator_cls = getattr(generator_module, self.generator_class_name)
        self._generator = generator_cls(flow_graph, output_dir)
```

The actual generator implementation is in workflow modules like:
- `gnuradio.grc.core.workflows.python_nogui` - Python without GUI
- `gnuradio.grc.core.workflows.qt_gui` - Python with Qt GUI
- `gnuradio.grc.core.workflows.cpp_nogui` - C++ code generation

Sources: [grc/core/generator/Generator.py:11-45]()

### Template System

Blocks define Mako templates for code generation in their YAML files:

```yaml
templates:
  imports: |
    from gnuradio import blocks
  
  make: |
    blocks.multiply_const_cc(${constant})
  
  callbacks:
  - set_k(${constant})
```

Templates have access to:
- `${}` expressions for parameter substitution
- Block attributes (`${id}`, `${label}`)
- Helper functions for formatting

The `MakoTemplates` class manages template rendering for each block - [grc/core/blocks/_templates.py]().

Sources: [grc/core/blocks/_templates.py](), Referenced in block YAML structure

### Workflow Types

Different workflow types generate different code structures:

| Workflow | Output | GUI | Entry Point |
|----------|--------|-----|-------------|
| `python_nogui` | Python script | None | `if __name__ == '__main__'` |
| `qt_gui` | Python with Qt | Qt GUI | `QApplication.exec_()` |
| `bokeh_gui` | Python with Bokeh | Web UI | Bokeh server |
| `no_gui` | Python module | None | Hier block class |
| `cpp_nogui` | C++ program | None | `main()` function |

The workflow is selected via the "Generate Options" parameter in the Options block.

Sources: Workflow modules in `grc/core/workflows/` directory

## Properties Dialog System

Both GUI implementations provide properties dialogs for editing block parameters:

**Properties Dialog Structure (GTK)**

```mermaid
graph TB
    PropsDialog["PropsDialog<br/>grc/gui/PropsDialog.py<br/>Gtk.Dialog"]
    Notebook["Gtk.Notebook<br/>Parameter tabs"]
    ParamBox["Parameter boxes<br/>Per category"]
    InputWidget["InputParam subclasses<br/>grc/gui/ParamWidgets.py"]
    
    DocsView["Documentation view<br/>SimpleTextDisplay"]
    CodeView["Code preview<br/>Optional"]
    ErrorView["Error messages<br/>SimpleTextDisplay"]
    
    PropsDialog --> Notebook
    PropsDialog --> DocsView
    PropsDialog --> CodeView
    PropsDialog --> ErrorView
    
    Notebook --> ParamBox
    ParamBox --> InputWidget
    
    EntryParam["EntryParam<br/>Single-line entry"]
    MultiLine["MultiLineEntryParam<br/>Multi-line text"]
    EnumParam["EnumParam<br/>Dropdown"]
    FileParam["FileParam<br/>File chooser"]
    
    InputWidget --> EntryParam
    InputWidget --> MultiLine
    InputWidget --> EnumParam
    InputWidget --> FileParam
```

Sources: [grc/gui/PropsDialog.py:17-110](), [grc/gui/ParamWidgets.py:65-230]()

### Parameter Widgets

Different parameter types get different input widgets:

```python
# From grc/gui/ParamWidgets.py
class InputParam(Gtk.HBox):
    """Base class for parameter input"""
    def _mark_changed(self):
        """Mark parameter as modified"""
    def _apply_change(self):
        """Validate and apply new value"""

class EntryParam(InputParam):
    """Single-line text entry"""
    
class EnumParam(InputParam):
    """Dropdown for enumerated options"""
    
class FileParam(InputParam):
    """File chooser button + entry"""
```

Parameter changes trigger:
1. `_mark_changed()` - Immediate visual feedback
2. `_apply_change()` on focus-out - Validation and update
3. `Block.rewrite()` - Re-evaluate block
4. `Block.validate()` - Check constraints

Sources: [grc/gui/ParamWidgets.py:65-444](), [grc/gui/PropsDialog.py:152-211]()

## Flowgraph File Format

Flowgraphs are saved as YAML files with `.grc` extension:

```yaml
options:
  parameters:
    id: my_flowgraph
    title: My Flowgraph
    generate_options: qt_gui
    # ... other options

blocks:
- id: samp_rate
  label: Sample Rate
  parameters:
    value: '32000'
- id: blocks_multiply_const_0
  label: Multiply Const
  parameters:
    const: '2.0'

connections:
- src_blk_id: source_block
  src_port_id: '0'
  snk_blk_id: sink_block
  snk_port_id: '0'
  params: {}

metadata:
  file_format: 2
  grc_version: 3.10.0.0
```

File format versions track compatibility:
- Version 1: Numeric port keys
- Version 2: Dictionary-based connections with parameters

Sources: [grc/core/FlowGraph.py:395-428](), [grc/core/FlowGraph.py:444-548](), [grc/core/Constants.py:33-39]()

### Import/Export Process

```python
# From grc/core/FlowGraph.py
class FlowGraph:
    def export_data(self) -> OrderedDict:
        """Serialize flowgraph to nested dict"""
        return {
            'options': self.options_block.export_data(),
            'blocks': [b.export_data() for b in self.blocks],
            'connections': [c.export_data() for c in self.connections],
            'metadata': {'file_format': 2, 'grc_version': version}
        }
    
    def import_data(self, data) -> bool:
        """Deserialize from dict, returns True if connection errors"""
        # Create blocks
        # Create connections with error handling
        # Validate flowgraph
```

Sources: [grc/core/FlowGraph.py:395-548]()

## Configuration System

GRC configuration is managed through `Config` class and stored in `gnuradio.conf`:

```python
# From grc/core/Config.py
class Config:
    name = 'GNU Radio Companion'
    version: str                    # GNU Radio version
    block_paths: List[str]          # Paths to search for blocks
    hier_block_lib_dir: str         # Hierarchical block output
    xterm_executable: str           # Terminal for execution
    editor: str                     # External editor command
    canvas_default_size: Tuple      # Default canvas size
    
    # Preference methods
    def main_window_size(self, size=None)
    def blocks_window_position(self, pos=None)
    def console_window_position(self, pos=None)
```

Configuration is loaded from:
1. System config: `/etc/gnuradio/conf.d/`
2. User config: `~/.gnuradio/config.conf`
3. Environment variables

Sources: Referenced in [grc/core/platform.py:36-53]()

## Platform and Block Loading

The `Platform` class orchestrates block loading and library management:

**Block Library Loading Process**

```mermaid
graph TB
    Platform["Platform.build_library()"]
    Cache["Cache<br/>cache_v2.json"]
    Scanner["_iter_files_in_block_path()"]
    Loader["load_block_description()"]
    Validator["schema_checker.validate()"]
    BlockClass["Block class creation"]
    Registry["blocks dict"]
    
    Platform --> Cache
    Cache --> Scanner
    Scanner --> Loader
    Loader --> Validator
    Validator --> BlockClass
    BlockClass --> Registry
    
    YAMLFiles["*.block.yml files<br/>From block_paths"]
    DomainFiles["*.domain.yml files"]
    
    Scanner --> YAMLFiles
    Scanner --> DomainFiles
```

Sources: [grc/core/platform.py:124-186]()

### Block Path Resolution

Block definitions are searched in multiple paths:

```python
# Default block paths
[
    '/usr/share/gnuradio/grc/blocks',           # System blocks
    '~/.grc_gnuradio',                          # User blocks
    '<PREFIX>/share/gnuradio/grc/blocks',       # Install prefix
]
```

The platform also supports:
- Hierarchical block libraries
- Out-of-tree (OOT) module blocks
- Dynamic block generation

Sources: [grc/core/platform.py:152-186]()

## Variable and Namespace Management

GRC maintains a namespace for evaluating expressions in parameters:

```python
# From grc/core/FlowGraph.py
class FlowGraph:
    namespace: dict                # Global namespace
    _eval_cache: dict              # Expression cache
    
    def _renew_namespace(self):
        """Rebuild namespace from imports, modules, parameters, variables"""
        namespace = self._reload_imports({})
        namespace = self._reload_modules(namespace)
        namespace = self._reload_parameters(namespace)
        namespace = self._reload_variables(namespace)
```

**Variable Evaluation Order:**
1. **Imports** - Python modules imported by blocks
2. **Modules** - Custom epy_module blocks
3. **Parameters** - Flowgraph parameters (for hier blocks)
4. **Variables** - Variable blocks sorted by dependency

Variables are automatically sorted to resolve dependencies using `expr_utils.sort_objects()`.

Sources: [grc/core/FlowGraph.py:229-308](), [grc/core/FlowGraph.py:63-84]()

This completes the documentation of GNU Radio Companion's architecture, covering the core data model, GUI implementations, code generation, and supporting systems.

---

# Page: GRC Core Architecture

# GRC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-blocks/examples/py_snippets_demo.grc](gr-blocks/examples/py_snippets_demo.grc)
- [gr-blocks/grc/blocks_wavfile_source.block.yml](gr-blocks/grc/blocks_wavfile_source.block.yml)
- [grc/blocks/grc.tree.yml](grc/blocks/grc.tree.yml)
- [grc/blocks/json_config.block.yml](grc/blocks/json_config.block.yml)
- [grc/blocks/message.domain.yml](grc/blocks/message.domain.yml)
- [grc/blocks/options.block.yml](grc/blocks/options.block.yml)
- [grc/blocks/parameter.block.yml](grc/blocks/parameter.block.yml)
- [grc/blocks/snippet.block.yml](grc/blocks/snippet.block.yml)
- [grc/blocks/stream.domain.yml](grc/blocks/stream.domain.yml)
- [grc/blocks/variable.block.yml](grc/blocks/variable.block.yml)
- [grc/blocks/variable_function_probe.block.yml](grc/blocks/variable_function_probe.block.yml)
- [grc/blocks/yaml_config.block.yml](grc/blocks/yaml_config.block.yml)
- [grc/converter/block.py](grc/converter/block.py)
- [grc/core/base.py](grc/core/base.py)
- [grc/core/blocks/_build.py](grc/core/blocks/_build.py)
- [grc/core/blocks/_flags.py](grc/core/blocks/_flags.py)
- [grc/core/blocks/block.py](grc/core/blocks/block.py)
- [grc/core/blocks/dummy.py](grc/core/blocks/dummy.py)
- [grc/core/blocks/embedded_python.py](grc/core/blocks/embedded_python.py)
- [grc/core/blocks/virtual.py](grc/core/blocks/virtual.py)
- [grc/core/generator/FlowGraphProxy.py](grc/core/generator/FlowGraphProxy.py)
- [grc/core/io/yaml.py](grc/core/io/yaml.py)
- [grc/core/params/dtypes.py](grc/core/params/dtypes.py)
- [grc/core/params/param.py](grc/core/params/param.py)
- [grc/core/ports/port.py](grc/core/ports/port.py)
- [grc/core/schema_checker/block.py](grc/core/schema_checker/block.py)
- [grc/core/utils/flow_graph_complexity.py](grc/core/utils/flow_graph_complexity.py)
- [grc/gui/external_editor.py](grc/gui/external_editor.py)
- [grc/tests/test_block_flags.py](grc/tests/test_block_flags.py)

</details>



GNU Radio Companion (GRC) is the graphical tool for creating and manipulating GNU Radio flowgraphs. This document details the internal architecture of GRC, explaining how the various components work together to provide a graphical interface for flowgraph creation, code generation, and execution.

For information about using GRC, see [HELP_WINDOW_DISPLAY](#6.0).

## Overview of GRC Architecture

GRC follows a modular design with clear separation between the user interface, data model, and code generation. The architecture consists of the following major components:

```mermaid
graph TD
    subgraph "User Interface"
        MainWindow["MainWindow"]
        Notebook["Notebook"]
        Page["Page"]
        BlockTree["BlockTreeWindow"]
        Console["Console"]
        VarEditor["VariableEditor"]
        Canvas["DrawingArea"]
        PropsDialog["PropsDialog"]
    end
    
    subgraph "Actions System"
        Actions["Actions"]
        ActionHandler["Action Handler"]
    end
    
    subgraph "Core Model"
        Platform["Platform"]
        CoreFG["FlowGraph (Core)"]
        Block["Block"]
        Connection["Connection"]
        Param["Param"]
        Port["Port"]
    end
    
    subgraph "Code Generation & Execution"
        Generator["Generator"]
        Executor["Executor"]
    end
    
    MainWindow --> Notebook
    MainWindow --> BlockTree
    MainWindow --> Console
    MainWindow --> VarEditor
    Notebook --> Page
    Page --> Canvas
    Canvas --> CoreFG
    
    Actions --> ActionHandler
    ActionHandler --> MainWindow
    
    Platform --> CoreFG
    CoreFG --> Block
    CoreFG --> Connection
    Block --> Param
    Block --> Port
    Connection --> Port
    
    CoreFG --> Generator
    Generator --> Executor
```

Sources: [grc/gui/MainWindow.py](), [grc/gui/Application.py](), [grc/core/FlowGraph.py](), [grc/core/blocks/block.py](), [grc/core/Connection.py](), [grc/gui/canvas/flowgraph.py]()

## Application and UI Architecture

### Main Application Components

The GRC user interface is built using GTK and consists of the following main components:

```mermaid
graph TD
    App["Application Class"] --> MainWin["MainWindow"]
    MainWin --> LPan["Left Panel"]
    MainWin --> RPan["Right Panel"]
    
    LPan --> NB["Notebook"]
    LPan --> Cons["Console"]
    LPan --> VarEd["Variable Editor"]
    
    NB --> Pages["Flowgraph Pages"]
    Pages --> DA["DrawingArea"]
    
    RPan --> BTree["Block Tree Window"]
    
    DA --> Context["Context Menu"]
    DA --> Props["Properties Dialog"]
    
    style: fill:#fff
```

The `Application` class initializes the main application window and handles action dispatching:

- **MainWindow**: Contains the notebook, console, block tree, and variable editor panels
- **Notebook**: Contains one or more flowgraph pages
- **Drawing Area**: Canvas where the flowgraph is displayed and edited
- **Block Tree Window**: Shows available blocks organized by category
- **Console**: Displays messages and output from running flowgraphs
- **Variable Editor**: Allows editing of global variables and imports

Sources: [grc/gui/Application.py:84-116](), [grc/gui/MainWindow.py:41-147](), [grc/gui/DrawingArea.py:17-84](), [grc/gui/BlockTreeWindow.py:49-92]()

### Actions System

GRC uses an action system to handle user interactions through menus, toolbars, shortcuts, and context menus:

```python
# From Actions.py: Actions are registered with metadata
FLOW_GRAPH_NEW = actions.register(
    "app.flowgraph.new",
    label='_New',
    tooltip='Create a new flow graph',
    icon_name='document-new',
    keypresses=["<Ctrl>n"],
)

# The action handler in Application.py handles the actions
def _handle_action(self, action, *args):
    # ...
    if action == Actions.FLOW_GRAPH_NEW:
        main.new_page()
```

The actions system connects UI elements to functionality, creating a centralized way to handle user interactions.

Sources: [grc/gui/Actions.py:233-243](), [grc/gui/Actions.py:246-312](), [grc/gui/Application.py:107-116]()

### UI Interaction Workflow

The typical UI workflow starts from the main window and propagates through components:

```mermaid
sequenceDiagram
    participant User
    participant ActionSys as Actions System
    participant AppClass as Application
    participant MainWindow
    participant Canvas as DrawingArea
    participant FlowGraph
    
    User->>ActionSys: Trigger action (menu, keyboard, etc.)
    ActionSys->>AppClass: Dispatch action
    AppClass->>MainWindow: Forward to current page
    MainWindow->>Canvas: Update visual representation
    Canvas->>FlowGraph: Modify flow graph model
    FlowGraph->>Canvas: Send change notifications
    Canvas->>User: Update display
    
    style: fill:#fff
```

Sources: [grc/gui/Application.py:107-260](), [grc/gui/canvas/flowgraph.py:45-92]()

## Core Data Model

### FlowGraph Class

The `FlowGraph` class is the central model object that contains blocks and connections:

```mermaid
classDiagram
    class FlowGraph {
        +blocks: List[Block]
        +connections: Set[Connection]
        +options_block: Block
        +namespace: Dict
        +new_block(block_id): Block
        +connect(porta, portb): Connection
        +disconnect(*ports): void
        +rewrite(): void
        +validate(): void
        +export_data(): OrderedDict
        +import_data(data): bool
    }
    
    FlowGraph --* Block : contains
    FlowGraph --* Connection : contains
    
    style: fill:#fff
```

The FlowGraph model handles:
- Block creation and management
- Connections between blocks
- Validation of the flowgraph structure
- Import/export of flowgraph data
- Generation of code via the Generator system

Sources: [grc/core/FlowGraph.py:25-67](), [grc/core/FlowGraph.py:324-363]()

### Block and Connection Classes

Blocks and connections form the building blocks of the flowgraph:

```mermaid
classDiagram
    class Block {
        +name: str
        +key: str
        +params: OrderedDict[Param]
        +sources: List[Port]
        +sinks: List[Port]
        +category: List[str]
        +enabled: bool
        +rewrite(): void
        +validate(): void
    }
    
    class Connection {
        +source_port: Port
        +sink_port: Port
        +params: OrderedDict[Param]
        +validate(): void
    }
    
    class Param {
        +key: str
        +name: str
        +dtype: str
        +value: str
        +default: str
        +options: Dict
        +hide: str
        +get_evaluated(): Any
        +set_value(value): void
    }
    
    class Port {
        +name: str
        +dtype: str
        +domain: str
        +is_sink: bool
        +is_source: bool
    }
    
    Block --* Param : has parameters
    Block --* Port : has ports
    Connection --> Port : connects
    
    style: fill:#fff
```

- **Block**: Represents a processing block with parameters and ports
- **Connection**: Links a source port to a sink port
- **Param**: Represents a configurable parameter of a block
- **Port**: Input or output point of a block

Sources: [grc/core/blocks/block.py:33-389](), [grc/core/Connection.py:16-117](), [grc/core/params/param.py:24-138]()

## Canvas and Visualization

The canvas system provides the visual representation of the flowgraph model:

```mermaid
graph TD
    subgraph "Canvas Components"
        CanvasFlowGraph["Canvas FlowGraph"]
        CanvasBlock["Canvas Block"]
        CanvasConnection["Canvas Connection"]
        Drawable["Drawable"]
    end
    
    subgraph "Core Model"
        CoreFlowGraph["Core FlowGraph"]
        CoreBlock["Core Block"]
        CoreConnection["Core Connection"]
    end
    
    CanvasFlowGraph --> CoreFlowGraph
    CanvasFlowGraph --> Drawable
    CanvasBlock --> CoreBlock
    CanvasBlock --> Drawable
    CanvasConnection --> CoreConnection
    CanvasConnection --> Drawable
    
    style: fill:#fff
```

The canvas FlowGraph extends the core FlowGraph with drawing capabilities:

```python
# From grc/gui/canvas/flowgraph.py
class FlowGraph(CoreFlowgraph, Drawable):
    def __init__(self, parent, **kwargs):
        super(self.__class__, self).__init__(parent, **kwargs)
        Drawable.__init__(self)
        # UI-specific functionality...
```

Sources: [grc/gui/canvas/flowgraph.py:45-92](), [grc/gui/DrawingArea.py:17-84]()

## Code Generation and Execution

### Generator System

The Generator class creates executable code from the flowgraph:

```mermaid
sequenceDiagram
    participant FlowGraph
    participant Generator
    participant GeneratorClass
    participant OutputFile
    
    FlowGraph->>Generator: generate(output_dir)
    Generator->>Generator: get_generator_class_name()
    Generator->>Generator: get_generator_module()
    Generator->>GeneratorClass: load generator module & class
    GeneratorClass->>GeneratorClass: process flowgraph
    GeneratorClass->>OutputFile: write generated code
    
    style: fill:#fff
```

The generator system is flexible, supporting different code generation templates based on the flowgraph options:

```python
# From grc/core/generator/Generator.py
def __init__(self, flow_graph, output_dir):
    self.generator_class_name = flow_graph.get_option('generator_class_name')
    self.generator_module = flow_graph.get_option('generator_module')
    
    generator_module = importlib.import_module(self.generator_module)
    generator_cls = getattr(generator_module, self.generator_class_name)
    
    self._generator = generator_cls(flow_graph, output_dir)
```

Sources: [grc/core/generator/Generator.py:11-45](), [grc/gui/Application.py:636-657]()

### Execution System

The Executor runs the generated code:

```mermaid
sequenceDiagram
    participant User
    participant App as Application
    participant ExecThread as ExecFlowGraphThread
    participant Process as Generated Process
    
    User->>App: Execute Flowgraph
    App->>ExecThread: Create thread
    ExecThread->>ExecThread: Get exec args from generator
    ExecThread->>Process: Create process with subprocess.Popen
    ExecThread->>ExecThread: Start thread
    ExecThread->>Process: Monitor output
    Process-->>ExecThread: Send output
    ExecThread-->>App: Update UI with output
    Process-->>ExecThread: Process terminates
    ExecThread-->>App: Signal completion
    
    style: fill:#fff
```

The execution is handled by a separate thread to keep the UI responsive:

```python
# From grc/gui/Executor.py
class ExecFlowGraphThread(threading.Thread):
    def __init__(self, flow_graph_page, xterm_executable, update_gui_callback):
        threading.Thread.__init__(self)
        self.page = flow_graph_page
        self.flow_graph = self.page.flow_graph
        self.generator = self.page.get_generator()
        
        self.process = self._popen(self.generator.get_exec_args())
        self.update_callback()
        self.start()
```

Sources: [grc/gui/Executor.py:18-104](), [grc/gui/Application.py:649-656]()

## Parameter System

The parameter system handles different types of configuration values for blocks:

```mermaid
graph TD
    subgraph "Parameter Types"
        Enum["Enum Parameters"]
        Numeric["Numeric Parameters"]
        String["String Parameters"]
        File["File Parameters"]
        Complex["Complex Parameters"]
        Vector["Vector Parameters"]
    end
    
    subgraph "Parameter Widgets"
        EnumWidget["EnumParam"]
        EntryWidget["EntryParam"]
        FileWidget["FileParam"]
        MultilineWidget["MultiLineEntryParam"]
        PythonEditorWidget["PythonEditorParam"]
    end
    
    Param["Param Base Class"] --> Enum
    Param --> Numeric
    Param --> String
    Param --> File
    Param --> Complex
    Param --> Vector
    
    Enum --> EnumWidget
    Numeric --> EntryWidget
    String --> EntryWidget
    File --> FileWidget
    Complex --> EntryWidget
    Vector --> MultilineWidget
    
    PropsDialog["PropsDialog"] --> Param
    
    style: fill:#fff
```

Each parameter has a specific widget in the UI, and validation methods for checking value correctness:

```python
# From grc/gui/ParamWidgets.py
class EntryParam(InputParam):
    def __init__(self, *args, **kwargs):
        InputParam.__init__(self, *args, **kwargs)
        self._input = Gtk.Entry()
        self._input.set_text(self.param.get_value())
        self._input.connect('changed', self._mark_changed)
        self._input.connect('focus-out-event', self._apply_change)
        self._input.connect('key-press-event', self._handle_key_press)
        self.pack_start(self._input, True, True, 0)
```

Sources: [grc/core/params/param.py:24-138](), [grc/gui/ParamWidgets.py:168-188](), [grc/gui/PropsDialog.py:17-143]()

## Block Loading and Platform

The Platform class serves as a factory for creating blocks and loading block definitions:

```mermaid
sequenceDiagram
    participant App as Application
    participant Platform
    participant Cache
    participant BlockFile as Block YAML files
    
    App->>Platform: Initialize
    Platform->>Platform: Create block factories
    Platform->>Platform: build_library()
    Platform->>Cache: Open cache file
    Platform->>BlockFile: Iterate through block files
    BlockFile-->>Platform: Load block definitions
    Platform->>Platform: load_block_description()
    Platform->>Platform: Register blocks
    Platform-->>App: Return loaded platform
    
    style: fill:#fff
```

Block definitions are loaded from YAML files:

```python
# From grc/core/platform.py
def load_block_description(self, data, file_path):
    # ...
    block_id = data['id'] = data['id'].rstrip('_')
    # ...
    block_cls = self.blocks[block_id] = self.new_block_class(**data)
    block_cls.loaded_from = file_path
```

Sources: [grc/core/platform.py:34-123](), [grc/core/platform.py:236-268]()

## Variable Management

The Variable Editor provides a way to manage global variables and imports:

```mermaid
graph LR
    VarEditor["VariableEditor"]
    TreeStore["Gtk.TreeStore"]
    TreeView["Gtk.TreeView"]
    ContextMenu["ContextMenu"]
    
    VarEditor --> TreeStore
    VarEditor --> TreeView
    VarEditor --> ContextMenu
    
    TreeView -- "displays" --> TreeStore
    TreeView -- "interacts with" --> ContextMenu
    
    style: fill:#fff
```

Variables are special blocks that define values used by other blocks:

```python
# From grc/gui/VariableEditor.py
def _create_var_type_menu(self, types_to_add=None):
    menu = Gtk.Menu()
    var_types = types_to_add or [
        ('variable', 'Variable'),
        ('variable_config', 'Config Variable'),
        ('variable_slider', 'GUI Slider'),
        ('variable_text_box', 'GUI Text Box'),
        ('variable_static_text', 'Static Text'),
        ('variable_chooser', 'GUI Chooser'),
        ('variable_check_box', 'GUI Check Box'),
    ]
    for key, name in var_types:
        item = Gtk.MenuItem(label=name)
        item.connect('activate', self._handle_create_variable, key)
        menu.append(item)
    menu.show_all()
    return menu
```

Sources: [grc/gui/VariableEditor.py:64-169](), [grc/gui/Application.py:519-544]()

## Conclusion

The GRC architecture provides a flexible and modular system for creating, editing, and executing GNU Radio flowgraphs through a graphical interface. The separation between the core model and the UI allows for clean interaction between components while maintaining a robust model of the signal processing graph.

Key design aspects include:
- Separation of UI from data model
- Action-based command handling
- Modular block system with YAML-based definitions
- Flexible code generation and execution
- GTK-based UI with component-oriented design

This architecture allows GRC to serve as an effective visual programming environment for GNU Radio, providing accessibility to signal processing application development without requiring extensive programming knowledge.

Sources: [grc/gui/Application.py](), [grc/core/FlowGraph.py](), [grc/core/blocks/block.py](), [grc/gui/canvas/flowgraph.py](), [grc/core/generator/Generator.py]()

---

# Page: Block Definition System

# Block Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-blocks/examples/py_snippets_demo.grc](gr-blocks/examples/py_snippets_demo.grc)
- [gr-blocks/grc/blocks_wavfile_source.block.yml](gr-blocks/grc/blocks_wavfile_source.block.yml)
- [grc/blocks/grc.tree.yml](grc/blocks/grc.tree.yml)
- [grc/blocks/json_config.block.yml](grc/blocks/json_config.block.yml)
- [grc/blocks/message.domain.yml](grc/blocks/message.domain.yml)
- [grc/blocks/options.block.yml](grc/blocks/options.block.yml)
- [grc/blocks/parameter.block.yml](grc/blocks/parameter.block.yml)
- [grc/blocks/snippet.block.yml](grc/blocks/snippet.block.yml)
- [grc/blocks/stream.domain.yml](grc/blocks/stream.domain.yml)
- [grc/blocks/variable.block.yml](grc/blocks/variable.block.yml)
- [grc/blocks/variable_function_probe.block.yml](grc/blocks/variable_function_probe.block.yml)
- [grc/blocks/yaml_config.block.yml](grc/blocks/yaml_config.block.yml)
- [grc/converter/block.py](grc/converter/block.py)
- [grc/core/base.py](grc/core/base.py)
- [grc/core/blocks/_build.py](grc/core/blocks/_build.py)
- [grc/core/blocks/_flags.py](grc/core/blocks/_flags.py)
- [grc/core/blocks/block.py](grc/core/blocks/block.py)
- [grc/core/blocks/dummy.py](grc/core/blocks/dummy.py)
- [grc/core/blocks/embedded_python.py](grc/core/blocks/embedded_python.py)
- [grc/core/blocks/virtual.py](grc/core/blocks/virtual.py)
- [grc/core/generator/FlowGraphProxy.py](grc/core/generator/FlowGraphProxy.py)
- [grc/core/io/yaml.py](grc/core/io/yaml.py)
- [grc/core/params/dtypes.py](grc/core/params/dtypes.py)
- [grc/core/params/param.py](grc/core/params/param.py)
- [grc/core/ports/port.py](grc/core/ports/port.py)
- [grc/core/schema_checker/block.py](grc/core/schema_checker/block.py)
- [grc/core/utils/flow_graph_complexity.py](grc/core/utils/flow_graph_complexity.py)
- [grc/gui/external_editor.py](grc/gui/external_editor.py)
- [grc/tests/test_block_flags.py](grc/tests/test_block_flags.py)

</details>



## Purpose and Scope

The Block Definition System is the mechanism by which GNU Radio blocks are declared and configured for use in GNU Radio Companion (GRC). This system uses YAML files to define block metadata, parameters, ports, and code generation templates. The definitions are parsed at GRC startup and converted into Block classes that populate the block library.

This document covers:
- YAML file structure and schema
- Parameter and port definition syntax
- Template system for code generation
- Block flags and assertions
- The build process that transforms YAML into Block classes

For information about how blocks are instantiated and used in flowgraphs, see [GRC Core Architecture](#3.1). For code generation from block templates, see [Code Generation System](#3.6). For runtime block execution, see [Block Framework](#2.1).

## YAML Block Definition Structure

Block definitions are stored in `.block.yml` files throughout the GNU Radio module directories. Each file defines a single block using a standardized YAML schema.

### Top-Level Block Schema

```mermaid
graph TD
    YAMLFile["Block YAML File<br/>.block.yml"]
    
    YAMLFile --> BlockID["id: string<br/>Unique block identifier"]
    YAMLFile --> Label["label: string<br/>Display name"]
    YAMLFile --> Category["category: string<br/>Menu path"]
    YAMLFile --> Flags["flags: list<br/>Block capabilities"]
    YAMLFile --> Params["parameters: list<br/>Parameter definitions"]
    YAMLFile --> Inputs["inputs: list<br/>Input port definitions"]
    YAMLFile --> Outputs["outputs: list<br/>Output port definitions"]
    YAMLFile --> Templates["templates: dict<br/>Python code templates"]
    YAMLFile --> CppTemplates["cpp_templates: dict<br/>C++ code templates"]
    YAMLFile --> Value["value: string<br/>Variable expression"]
    YAMLFile --> Asserts["asserts: list<br/>Validation expressions"]
    YAMLFile --> Documentation["documentation: string<br/>Block help text"]
    YAMLFile --> FileFormat["file_format: int<br/>Version number"]
```

**Sources:** [grc/core/schema_checker/block.py:49-73](), [grc/core/blocks/_build.py:21-82]()

### Example Block Definition

```yaml
id: blocks_wavfile_source
label: Wav File Source
flags: [python, cpp]

parameters:
-   id: file
    label: File
    dtype: file_open
-   id: repeat
    label: Repeat
    dtype: enum
    default: 'True'
    options: ['True', 'False']
    option_labels: ['Yes', 'No']

outputs:
-   domain: stream
    dtype: float
    multiplicity: ${ nchan }

templates:
    imports: from gnuradio import blocks
    make: blocks.wavfile_source(${file}, ${repeat})

file_format: 1
```

**Sources:** [gr-blocks/grc/blocks_wavfile_source.block.yml:1-40]()

## Parameter Definition System

Parameters define user-configurable inputs for blocks. Each parameter has a data type, default value, and optional validation constraints.

### Parameter Schema

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | Unique parameter identifier (Python variable name) |
| `label` | string | Display label in GUI |
| `dtype` | string | Data type (see Parameter Types table) |
| `default` | object | Default value |
| `category` | string | Tab grouping in properties panel |
| `hide` | string | Visibility control: `none`, `part`, `all` |
| `options` | list | Enum option values |
| `option_labels` | list | Enum option display names |
| `option_attributes` | dict | Additional attributes per option |

**Sources:** [grc/core/schema_checker/block.py:3-19](), [grc/core/params/param.py:35-106]()

### Parameter Types

The `dtype` field determines how parameter values are parsed and validated:

| dtype | Python Type | Description |
|-------|------------|-------------|
| `id` | string | Block identifier (validated against blacklist) |
| `name` | string | Function/variable name |
| `stream_id` | string | Virtual stream identifier |
| `raw` | any | Evaluated Python expression |
| `enum` | string | Selection from predefined options |
| `string` | string | String literal |
| `int` | int | Integer value |
| `float` | float | Floating-point value |
| `complex` | complex | Complex number |
| `bool` | bool | Boolean value |
| `int_vector` | list[int] | List of integers |
| `float_vector` | list[float] | List of floats |
| `complex_vector` | list[complex] | List of complex numbers |
| `file_open` | string | File path for reading |
| `file_save` | string | File path for writing |
| `gui_hint` | string | Qt layout positioning |
| `_multiline` | string | Multi-line text (not evaluated) |
| `_multiline_python_external` | string | Python code (syntax-checked) |

**Sources:** [grc/core/params/param.py:187-289](), [grc/core/params/dtypes.py:50-118]()

### Parameter Evaluation Flow

```mermaid
sequenceDiagram
    participant YAML as "YAML Definition"
    participant Param as "Param Instance"
    participant FlowGraph as "FlowGraph Namespace"
    participant Validator as "dtype Validator"
    
    Note over YAML,Param: Parameter Creation
    YAML->>Param: __init__(id, dtype, default, ...)
    Param->>Param: Store raw value as string
    
    Note over Param,FlowGraph: Rewrite Phase
    Param->>Param: rewrite()
    Param->>Param: evaluate()
    alt dtype in (raw, complex, float, int)
        Param->>FlowGraph: evaluate(expression)
        FlowGraph-->>Param: Return evaluated result
    else dtype in (string, file_open, file_save)
        Param->>FlowGraph: evaluate(expression)
        alt Success
            FlowGraph-->>Param: Return string
        else Failed
            Param->>Param: Use literal string (_stringify_flag)
        end
    else dtype == enum
        Param-->>Param: Return option key (no evaluation)
    end
    
    Note over Param,Validator: Validation Phase
    Param->>Validator: validate(param, namespace)
    Validator->>Validator: Check type constraints
    alt Invalid
        Validator-->>Param: Raise ValidateError
        Param->>Param: add_error_message()
    end
```

**Sources:** [grc/core/params/param.py:138-152](), [grc/core/params/param.py:187-289](), [grc/core/params/dtypes.py:34-118]()

### Mako Expression Substitution

Parameters support Mako template expressions that reference other parameters:

```yaml
parameters:
-   id: nchan
    label: N Channels
    dtype: int
    default: '1'
-   id: sample_rate
    label: Sample Rate
    dtype: float
    default: '48000'
-   id: buffer_size
    label: Buffer Size
    dtype: int
    default: '${ int(sample_rate * 0.1) }'
    hide: ${ 'part' if buffer_size > 0 else 'none' }
```

The `${ }` syntax allows:
- References to other parameter IDs: `${ nchan }`
- Python expressions: `${ int(sample_rate * 0.1) }`
- Conditional logic: `${ 'yes' if enabled else 'no' }`

**Sources:** [grc/core/blocks/_build.py:150-158](), [grc/blocks/variable_function_probe.block.yml:17]()

## Port Definition System

Ports define the inputs (sinks) and outputs (sources) through which blocks exchange data.

### Port Schema

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | Port identifier (usually numeric for stream ports) |
| `label` | string | Display label |
| `domain` | string | Connection domain: `stream` or `message` |
| `dtype` | string | Data type (e.g., `float`, `complex`, `int`) |
| `vlen` | int/string | Vector length (1 for scalar) |
| `multiplicity` | int/string | Number of ports to generate |
| `optional` | bool/string | Whether connection is required |
| `hide` | bool/string | Port visibility control |

**Sources:** [grc/core/schema_checker/block.py:20-31](), [grc/core/ports/port.py:29-68]()

### Stream vs Message Ports

```mermaid
graph LR
    subgraph "Stream Domain"
        StreamPort["domain: stream<br/>dtype: float/complex/int/etc.<br/>Fixed sample rate<br/>Ordered samples"]
        StreamConn["Stream Connection<br/>Buffer-based<br/>Scheduled by runtime"]
    end
    
    subgraph "Message Domain"
        MsgPort["domain: message<br/>dtype: message<br/>Asynchronous<br/>PMT messages"]
        MsgConn["Message Connection<br/>Queue-based<br/>Event-driven"]
    end
    
    StreamPort --> StreamConn
    MsgPort --> MsgConn
```

**Sources:** [grc/core/ports/port.py:59-61](), [grc/blocks/stream.domain.yml:1-12](), [grc/blocks/message.domain.yml:1-12]()

### Dynamic Port Multiplicity

The `multiplicity` field can reference parameters to create dynamic port counts:

```yaml
parameters:
-   id: num_inputs
    label: Num Inputs
    dtype: int
    default: '2'

inputs:
-   domain: stream
    dtype: complex
    multiplicity: ${ num_inputs }
```

This generates multiple ports based on the parameter value. Port keys are automatically numbered (0, 1, 2, ...).

**Sources:** [grc/core/blocks/block.py:217-233](), [gr-blocks/grc/blocks_wavfile_source.block.yml:21-24]()

## Template System

Templates define how blocks are instantiated in generated Python and C++ code. Templates use Mako syntax for expression substitution.

### Python Template Structure

```yaml
templates:
    imports: |-
        from gnuradio import blocks
        import numpy as np
    var_make: self.${id} = ${id} = ${value}
    make: blocks.multiply_const_ff(${k})
    callbacks:
    - set_k(${k})
```

| Template Field | Purpose | Generated Location |
|---------------|---------|-------------------|
| `imports` | Import statements | Top of generated file |
| `var_make` | Variable initialization | `__init__()` method (for variable blocks) |
| `make` | Block instantiation | `__init__()` method |
| `callbacks` | Parameter update calls | `set_<param>()` methods |

**Sources:** [grc/core/schema_checker/block.py:32-38](), [grc/blocks/variable.block.yml:12-15]()

### C++ Template Structure

```yaml
cpp_templates:
    includes:
    - '#include <gnuradio/blocks/multiply_const.h>'
    declarations: 'blocks::multiply_const_ff::sptr ${id};'
    make: |-
        this->${id} = blocks::multiply_const_ff::make(${k});
    var_make: ${id} = ${value};
    callbacks:
    - this->set_${id}(${value})
    link:
    - gnuradio-blocks
    packages:
    - gnuradio-runtime
```

| Template Field | Purpose | Generated Location |
|---------------|---------|-------------------|
| `includes` | Header includes | Top of C++ file |
| `declarations` | Member variable declarations | Class definition |
| `make` | Block instantiation | Constructor |
| `var_make` | Variable initialization | Constructor (for variables) |
| `callbacks` | Parameter update calls | Setter methods |
| `link` | Libraries to link | CMakeLists.txt |
| `packages` | CMake packages to find | CMakeLists.txt |

**Sources:** [grc/core/schema_checker/block.py:39-48](), [gr-blocks/grc/blocks_wavfile_source.block.yml:34-37]()

### Template Variable Substitution

Templates can reference:
- **Block ID**: `${id}` - The block's unique identifier
- **Parameter values**: `${param_id}` - Any parameter by its ID
- **Parameter code form**: Parameters are automatically converted using `to_code()`

Example showing parameter substitution:
```yaml
parameters:
-   id: file
    dtype: file_open
    default: '/tmp/data.bin'
-   id: repeat
    dtype: bool
    default: 'True'

templates:
    make: blocks.file_source(${file}, ${repeat})
    # Generates: blocks.file_source('/tmp/data.bin', True)
```

**Sources:** [grc/core/params/param.py:291-317](), [grc/blocks/variable_function_probe.block.yml:29-52]()

## Block Flags

Flags indicate block capabilities and modify GRC behavior:

| Flag | Constant | Purpose |
|------|----------|---------|
| `python` | `HAS_PYTHON` | Block supports Python output |
| `cpp` | `HAS_CPP` | Block supports C++ output |
| `show_id` | `SHOW_ID` | Display block ID in GUI by default |
| `throttle` | `THROTTLE` | Block is a throttle (flow control) |
| `disable_bypass` | `DISABLE_BYPASS` | Block cannot be bypassed |
| `need_qt_gui` | `NEED_QT_GUI` | Requires Qt GUI generate option |
| `deprecated` | `DEPRECATED` | Block is deprecated |
| `not_dsp` | `NOT_DSP` | Block is not a DSP processing block |

Example usage:
```yaml
id: variable
label: Variable
flags: [show_id, python, cpp]
```

**Sources:** [grc/core/blocks/_flags.py:8-37](), [grc/core/blocks/_build.py:43-45]()

### Automatic Flag Assignment

Certain block types receive flags automatically:
- Blocks matching `variable` pattern → `NOT_DSP`, `DISABLE_BYPASS`
- Blocks matching `virtual` pattern → `NOT_DSP`, `DISABLE_BYPASS`
- `options` block → `NOT_DSP`, `DISABLE_BYPASS`

**Sources:** [grc/core/blocks/_build.py:44-45]()

## Block Build Process

The build process converts YAML definitions into executable Block classes at GRC startup.

```mermaid
graph TD
    YAMLFiles["YAML Block Definitions<br/>*.block.yml"]
    SchemaCheck["Schema Validation<br/>BLOCK_SCHEME"]
    BuildFunc["build() Function<br/>grc/core/blocks/_build.py"]
    BlockClass["Dynamic Block Class<br/>Subclass of Block"]
    ParamData["parameters_data<br/>List of param dicts"]
    PortData["inputs_data/outputs_data<br/>List of port dicts"]
    TemplateData["MakoTemplates<br/>Code generation templates"]
    Platform["Platform.blocks<br/>Block registry"]
    
    YAMLFiles --> SchemaCheck
    SchemaCheck --> BuildFunc
    
    BuildFunc --> BlockClass
    BuildFunc --> ParamData
    BuildFunc --> PortData
    BuildFunc --> TemplateData
    
    ParamData --> BlockClass
    PortData --> BlockClass
    TemplateData --> BlockClass
    
    BlockClass --> Platform
    
    style BuildFunc fill:#f9f
    style BlockClass fill:#bbf
```

**Sources:** [grc/core/blocks/_build.py:21-82]()

### Build Function Flow

The `build()` function performs these steps:

1. **Create Dynamic Class**: Generate a new class inheriting from `Block`
   ```python
   cls = type(str(block_id), (Block,), {})
   ```

2. **Set Block Metadata**: Assign ID, label, category, flags
   ```python
   cls.key = block_id
   cls.label = label or block_id.title()
   cls.category = [cat.strip() for cat in category.split('/')]
   cls.flags = Flags(flags)
   ```

3. **Process Parameters**: Call `build_params()` to create parameter definitions
   - Add standard parameters (`id`, `alias`, `affinity`, etc.)
   - Validate option attributes for enum parameters
   - Store in `cls.parameters_data`

4. **Process Ports**: Call `build_ports()` for inputs and outputs
   - Assign port IDs and directions
   - Validate uniqueness
   - Store in `cls.inputs_data` and `cls.outputs_data`

5. **Create Templates**: Wrap template strings in `MakoTemplates` objects
   ```python
   cls.templates = MakoTemplates(
       imports=templates.get('imports', ''),
       make=templates.get('make', ''),
       callbacks=templates.get('callbacks', []),
       var_make=templates.get('var_make', ''),
   )
   ```

6. **Set Assertions and Documentation**: Store validation expressions and help text

**Sources:** [grc/core/blocks/_build.py:21-82](), [grc/core/blocks/_build.py:104-147]()

### Standard Parameters

All blocks receive these standard parameters automatically:

```mermaid
graph TD
    AllBlocks["All Blocks"]
    DSPBlocks["DSP Blocks<br/>not_dsp flag absent"]
    BlocksWithOutputs["Blocks with Outputs"]
    BlocksWithIO["Blocks with Inputs or Outputs"]
    
    AllBlocks --> IDParam["id: Block identifier<br/>hide based on SHOW_ID flag"]
    
    DSPBlocks --> AliasParam["alias: Block alias<br/>hide=part"]
    
    BlocksWithIO --> AffinityParam["affinity: Core affinity<br/>hide=part"]
    
    BlocksWithOutputs --> MinOutBuf["minoutbuf: Min output buffer<br/>default=0, hide=part"]
    BlocksWithOutputs --> MaxOutBuf["maxoutbuf: Max output buffer<br/>default=0, hide=part"]
    
    AllBlocks --> CommentParam["comment: Comment text<br/>hide=part"]
```

**Sources:** [grc/core/blocks/_build.py:104-147]()

## Validation System

Block definitions undergo multiple validation stages to ensure correctness.

### Schema Validation

The `BLOCK_SCHEME` dictionary defines required fields and types:

```python
BLOCK_SCHEME = expand(
    id=Spec(types=str, required=True, item_scheme=None),
    label=str,
    category=str,
    flags=(list, str),
    parameters=Spec(types=list, required=False, item_scheme=PARAM_SCHEME),
    inputs=Spec(types=list, required=False, item_scheme=PORT_SCHEME),
    outputs=Spec(types=list, required=False, item_scheme=PORT_SCHEME),
    templates=Spec(types=dict, required=False, item_scheme=TEMPLATES_SCHEME),
    cpp_templates=Spec(types=dict, required=False, item_scheme=CPP_TEMPLATES_SCHEME),
    file_format=Spec(types=int, required=True, item_scheme=None),
)
```

**Sources:** [grc/core/schema_checker/block.py:49-73]()

### Runtime Validation

During block instantiation and rewriting, additional validation occurs:

1. **Assertion Evaluation**: Expressions in the `asserts` list must evaluate to `True`
   ```yaml
   asserts:
   - ${ len(short_id) in (0, 1) }
   - ${ short_id == '' or short_id.isalpha() }
   ```

2. **Parameter Validation**: Each parameter type has a validator function
   ```python
   @validates('id')
   def validate_block_id(param, black_listed_ids):
       value = param.value
       if not re.match(r'^[a-z|A-Z]\w*$', value):
           raise ValidateError('ID must begin with letter...')
   ```

3. **Port Validation**: Check port connections and type compatibility
   ```python
   if need_connection and num_connections == 0:
       self.add_error_message('Port is not connected.')
   ```

**Sources:** [grc/core/blocks/block.py:234-295](), [grc/core/params/dtypes.py:50-129](), [grc/core/ports/port.py:98-123]()

### Validation Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User Edit"
    participant FlowGraph as "FlowGraph"
    participant Block as "Block"
    participant Param as "Param"
    participant Port as "Port"
    
    Note over User,FlowGraph: Parameter Change
    User->>FlowGraph: Modify parameter value
    FlowGraph->>Block: rewrite()
    
    Note over Block,Param: Rewrite Phase
    Block->>Block: _rewrite_nports()
    Block->>Block: update_bus_logic()
    Block->>Param: rewrite()
    Param->>Param: evaluate()
    Param->>Param: apply dtype rewriter
    
    Note over FlowGraph,Port: Validation Phase
    FlowGraph->>Block: validate()
    Block->>Block: _run_asserts()
    Block->>Block: _validate_generate_mode_compat()
    Block->>Block: _validate_output_language_compat()
    Block->>Param: validate()
    Param->>Param: Check dtype validator
    alt Invalid
        Param->>Param: add_error_message()
    end
    Block->>Port: validate()
    Port->>Port: Check connections
    alt Invalid
        Port->>Port: add_error_message()
    end
```

**Sources:** [grc/core/blocks/block.py:108-151](), [grc/core/blocks/block.py:234-295]()

## Special Block Types

### Variable Blocks

Variable blocks have a `value` field that evaluates to a Python expression:

```yaml
id: variable
label: Variable
flags: [show_id, python, cpp]

parameters:
-   id: value
    label: Value
    dtype: raw
    default: '0'

value: ${ value }

templates:
    var_make: self.${id} = ${id} = ${value}
    callbacks:
    - self.set_${id}(${value})
```

The `value` field at the top level indicates this is a variable block. During code generation, variables are sorted by dependency order.

**Sources:** [grc/blocks/variable.block.yml:1-25](), [grc/core/blocks/_build.py:80]()

### Embedded Python Blocks

Embedded Python Blocks (`epy_block`) are dynamically introspected from user code rather than YAML definitions. See [Embedded Python Blocks](#3.3) for details.

**Sources:** [grc/core/blocks/embedded_python.py:68-201]()

### Hierarchical Block Pads

Pad blocks (`pad_source`, `pad_sink`) define the interface for hierarchical blocks:

```yaml
inputs:
-   domain: stream
    dtype: ''
    # Empty dtype indicates type inheritance from connection
```

The empty `dtype` allows the pad to inherit its type from connected blocks.

**Sources:** [grc/core/generator/FlowGraphProxy.py:77-96]()

## Block Tree Organization

Blocks are organized into categories for the GRC block tree menu:

```yaml
'[Core]':
- Misc:
  - options
  - pad_source
  - pad_sink
  - virtual_source
  - virtual_sink
- Variables:
  - variable
  - variable_struct
  - parameter
```

The category path is specified in each block's YAML:

```yaml
category: '[Core]/Variables'
```

**Sources:** [grc/blocks/grc.tree.yml:1-25]()

## Summary of YAML to Code Mapping

```mermaid
graph LR
    subgraph "YAML Space"
        YAMLBlock["Block Definition<br/>*.block.yml"]
        YAMLParams["parameters: list"]
        YAMLPorts["inputs/outputs: list"]
        YAMLTemplates["templates: dict"]
    end
    
    subgraph "Python Class Space"
        BlockClass["Block subclass<br/>Dynamic type()"]
        ParamsDict["self.params<br/>OrderedDict"]
        PortsList["self.sinks<br/>self.sources<br/>lists"]
        TemplatesObj["self.templates<br/>MakoTemplates"]
    end
    
    subgraph "Runtime Space"
        ParamInstances["Param instances"]
        PortInstances["Port instances"]
        Namespace["Block namespace<br/>for evaluation"]
    end
    
    YAMLBlock -->|"build()"| BlockClass
    YAMLParams -->|"build_params()"| ParamsDict
    YAMLPorts -->|"build_ports()"| PortsList
    YAMLTemplates --> TemplatesObj
    
    ParamsDict -->|"__init__()"| ParamInstances
    PortsList -->|"__init__()"| PortInstances
    ParamInstances --> Namespace
```

**Sources:** [grc/core/blocks/_build.py:21-82](), [grc/core/blocks/block.py:58-73]()

---

# Page: Embedded Python Blocks

# Embedded Python Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grc/core/utils/epy_block_io.py](grc/core/utils/epy_block_io.py)

</details>



## Purpose and Scope

This document describes the **Embedded Python Block** system (commonly called "epy_block"), which allows users to define custom GNU Radio blocks directly in Python code without creating separate module files. This system enables rapid prototyping and block development within the GNU Radio Companion interface by providing automatic introspection and metadata extraction from Python classes.

For information about the general block framework and C++ block implementation, see [Block Framework](#2.1). For details on how blocks are defined using YAML files for GRC, see [Block Definition System](#3.2).

## Overview

The embedded Python block system provides a bridge between inline Python code and GRC's block definition system. When a user writes a Python block class inline, the system:

1. Executes the Python source code to instantiate the class
2. Introspects the class structure to extract metadata
3. Automatically generates block parameters, ports, and callbacks
4. Integrates the block into the GRC flowgraph generation pipeline

This allows users to create custom signal processing blocks without the overhead of creating a formal out-of-tree module or writing YAML block definitions.

**Sources**: [grc/core/utils/epy_block_io.py:1-130]()

## Block Metadata Extraction Process

The core extraction logic is implemented in the `extract()` function, which takes either a Python class or source code string and returns a `BlockIO` named tuple containing all necessary block metadata.

```mermaid
graph TB
    SourceCode["Python Source Code<br/>(inline or file)"]
    ExtractFunc["extract() function<br/>grc/core/utils/epy_block_io.py"]
    FindClass["_find_block_class()<br/>Executes code, finds gr.gateway.gateway_block subclass"]
    InspectInit["inspect.getfullargspec()<br/>Extract __init__ parameters"]
    CreateInstance["Instantiate block<br/>cls()"]
    ExtractPorts["_ports()<br/>Call in_sig(), out_sig()<br/>message_ports_in/out()"]
    DetectCallbacks["Check for settable properties<br/>callable(getattr(cls, attr).fset)"]
    BlockIO["BlockIO named tuple<br/>(name, cls, params, sinks,<br/>sources, doc, callbacks)"]
    
    SourceCode --> ExtractFunc
    ExtractFunc --> FindClass
    FindClass --> InspectInit
    InspectInit --> CreateInstance
    CreateInstance --> ExtractPorts
    CreateInstance --> DetectCallbacks
    ExtractPorts --> BlockIO
    DetectCallbacks --> BlockIO
    InspectInit --> BlockIO
```

**Extraction Workflow**

| Step | Function | Purpose | Output |
|------|----------|---------|--------|
| 1. Class Discovery | `_find_block_class()` | Execute source code, find subclass of `gr.gateway.gateway_block` | Python class object |
| 2. Signature Analysis | `inspect.getfullargspec()` | Extract `__init__` parameters and defaults | Parameter list with defaults |
| 3. Instantiation | `cls()` | Create instance with default arguments | Block instance |
| 4. Port Detection | `_ports()` | Query `in_sig()`, `out_sig()`, message ports | List of (name, type, vlen) tuples |
| 5. Callback Detection | Property inspection | Check for settable properties matching parameters | List of callback names |
| 6. Documentation | Class/init docstrings | Extract documentation | Doc string |

**Sources**: [grc/core/utils/epy_block_io.py:34-89]()

## Type Mapping System

The system maps NumPy data types to GRC port types using the `TYPE_MAP` dictionary. This mapping is essential for generating proper port definitions in the block YAML.

```mermaid
graph LR
    subgraph "NumPy Types"
        NPComplex["np.complex64<br/>np.complex"]
        NPFloat["np.float32<br/>np.float"]
        NPInt["np.int32<br/>np.uint32"]
        NPShort["np.int16<br/>np.uint16"]
        NPByte["np.int8<br/>np.uint8"]
    end
    
    subgraph "GRC Port Types"
        GRCComplex["'complex'"]
        GRCFloat["'float'"]
        GRCInt["'int'"]
        GRCShort["'short'"]
        GRCByte["'byte'"]
    end
    
    NPComplex --> GRCComplex
    NPFloat --> GRCFloat
    NPInt --> GRCInt
    NPShort --> GRCShort
    NPByte --> GRCByte
```

The `_ports()` function processes signal signatures and message ports to generate port specifications:

| Input | Processing | Output |
|-------|------------|--------|
| `in_sig()` / `out_sig()` array | Extract `dtype.base.name`, map via `TYPE_MAP` | `(index, type, vlen)` tuple |
| `dtype.shape` | Determine vector length | `vlen = shape[0]` or `1` |
| `message_ports_in()` / `out()` | Convert PMT to Python, filter 'system' | `(msg_key, 'message', 1)` tuple |

**Sources**: [grc/core/utils/epy_block_io.py:7-31]()

## Parameter Extraction

The system extracts block parameters by analyzing the `__init__` method signature. All constructor arguments (except `self`) must have default values.

```mermaid
graph TB
    InitSignature["__init__(self, param1=default1,<br/>param2=default2, ...)"]
    GetFullArgSpec["inspect.getfullargspec(cls.__init__)"]
    ValidateDefaults["Check: len(defaults) + 1 == len(args)"]
    ExtractParams["params = list(zip(init_args, defaults))"]
    
    InitSignature --> GetFullArgSpec
    GetFullArgSpec --> ValidateDefaults
    ValidateDefaults -->|"Pass"| ExtractParams
    ValidateDefaults -->|"Fail"| Error["ValueError: Need all __init__<br/>arguments to have default values"]
    
    ExtractParams --> ParamList["[(param1, 'default1'),<br/>(param2, 'default2'), ...]"]
```

**Parameter Requirements**:

- All `__init__` parameters (except `self`) must have default values
- Defaults are converted to their string representation using `repr()`
- Parameter names become GRC parameter IDs

**Example**:
```python
def __init__(self, frequency=1000, sample_rate=32000, amplitude=1.0):
```
Yields parameters:
```python
[('frequency', '1000'), ('sample_rate', '32000'), ('amplitude', '1.0')]
```

**Sources**: [grc/core/utils/epy_block_io.py:56-72]()

## Port Detection and Vector Length

The system queries the instantiated block for its signal signatures and message ports to determine input and output port configurations.

```mermaid
graph TB
    BlockInstance["Block Instance<br/>(instantiated with defaults)"]
    QuerySigs["Call in_sig() and out_sig()<br/>Returns numpy dtype arrays"]
    QueryMsgs["Call message_ports_in()<br/>and message_ports_out()<br/>Returns PMT list"]
    
    ProcessSig["For each dtype:<br/>1. Map dtype.base.name via TYPE_MAP<br/>2. Extract vlen from dtype.shape<br/>3. Generate (index, type, vlen)"]
    
    ProcessMsg["For each message key:<br/>1. Convert PMT to Python<br/>2. Filter out 'system'<br/>3. Generate (key, 'message', 1)"]
    
    BlockInstance --> QuerySigs
    BlockInstance --> QueryMsgs
    QuerySigs --> ProcessSig
    QueryMsgs --> ProcessMsg
    
    ProcessSig --> SinksList["sinks = [(0, 'float', 1),<br/>(1, 'complex', 2), ...]"]
    ProcessMsg --> SinksList
    
    ProcessSig --> SourcesList["sources = [(0, 'complex', 1), ...]"]
    ProcessMsg --> SourcesList
```

**Vector Length Determination**:

The vector length for stream ports is extracted from the NumPy dtype shape:
```python
vlen = dtype.shape[0] if len(dtype.shape) > 0 else 1
```

| Signal Signature | dtype.shape | vlen |
|------------------|-------------|------|
| `np.float32` | `()` | 1 |
| `(np.float32,)` | `()` | 1 |
| `(np.complex64, 4)` | `(4,)` | 4 |

**Sources**: [grc/core/utils/epy_block_io.py:19-31](), [grc/core/utils/epy_block_io.py:84-87]()

## Callback Detection

The system identifies which parameters can be dynamically updated during runtime by detecting settable properties that match parameter names.

```mermaid
graph TB
    InitArgs["__init__ parameter names<br/>(param1, param2, param3)"]
    InstanceAttrs["instance.__dict__<br/>(instance attributes)"]
    ClassProps["Check for properties:<br/>getattr(cls, attr).fset"]
    
    SettableCheck["settable(attr) function:<br/>1. Try to get property.fset<br/>2. Check if callable<br/>3. Fallback to instance.__dict__"]
    
    InitArgs --> FilterAttrs["Filter: attr in init_args<br/>and settable(attr)"]
    InstanceAttrs --> SettableCheck
    ClassProps --> SettableCheck
    SettableCheck --> FilterAttrs
    
    FilterAttrs --> CallbackList["callbacks = ['param1', 'param3']<br/>(settable parameters)"]
```

**Settable Criteria**:

A parameter is considered settable if:
1. It has a corresponding property with a setter (`@property` with `@<name>.setter`)
2. OR it exists in `instance.__dict__` (direct instance attribute)

**Example**:
```python
def __init__(self, param1=1, param2=2, param3=3):
    self.param1 = param1       # Direct attribute (settable)
    self._param2 = param2      # Private, no property (not settable)
    self._param3 = param3      # Private with property setter (settable)

@property
def param3(self):
    return self._param3

@param3.setter
def param3(self, value):
    self._param3 = value
```

Results in: `callbacks = ['param1', 'param3']`

**Sources**: [grc/core/utils/epy_block_io.py:74-82]()

## BlockIO Data Structure

The extraction process returns a `BlockIO` named tuple containing all extracted metadata:

```mermaid
classDiagram
    class BlockIO {
        +string name
        +string cls
        +list~tuple~ params
        +list~tuple~ sinks
        +list~tuple~ sources
        +string doc
        +list~string~ callbacks
    }
    
    class ParamTuple {
        name: string
        default: string
    }
    
    class PortTuple {
        name: string
        type: string
        vlen: int
    }
    
    BlockIO --> "*" ParamTuple : params
    BlockIO --> "*" PortTuple : sinks
    BlockIO --> "*" PortTuple : sources
```

**BlockIO Fields**:

| Field | Type | Source | Description |
|-------|------|--------|-------------|
| `name` | string | `instance.name()` | Block name displayed in GRC |
| `cls` | string | `cls.__name__` | Python class name |
| `params` | list[tuple] | `__init__` signature | List of (param_name, default_value) |
| `sinks` | list[tuple] | `in_sig()` + message ports | List of (name, type, vlen) for inputs |
| `sources` | list[tuple] | `out_sig()` + message ports | List of (name, type, vlen) for outputs |
| `doc` | string | `cls.__doc__` or `__init__.__doc__` | Block documentation |
| `callbacks` | list[string] | Property inspection | List of settable parameter names |

**Sources**: [grc/core/utils/epy_block_io.py:15-16](), [grc/core/utils/epy_block_io.py:89]()

## Example Extraction

The following example demonstrates the complete extraction process:

```mermaid
sequenceDiagram
    participant Code as "Python Source"
    participant Extract as "extract()"
    participant Exec as "exec()"
    participant Inspect as "inspect module"
    participant Instance as "Block Instance"
    participant Result as "BlockIO"
    
    Code->>Extract: Pass source code string
    Extract->>Exec: Execute in namespace
    Exec-->>Extract: Populated namespace
    Extract->>Extract: Find gr.gateway.gateway_block subclass
    Extract->>Inspect: getfullargspec(cls.__init__)
    Inspect-->>Extract: args, defaults
    Extract->>Extract: Validate all args have defaults
    Extract->>Instance: cls() with defaults
    Instance-->>Extract: Instantiated block
    Extract->>Instance: instance.name()
    Extract->>Instance: instance.in_sig()
    Extract->>Instance: instance.out_sig()
    Extract->>Instance: message_ports_in/out()
    Extract->>Extract: Check settable properties
    Extract->>Result: Create BlockIO tuple
    Result-->>Extract: Complete metadata
```

**Input Code** (from test example):
```python
class blk(gr.sync_block):
    def __init__(self, param1=None, param2=None, param3=None):
        "Test Docu"
        gr.sync_block.__init__(
            self,
            name='Embedded Python Block',
            in_sig = (np.float32,),
            out_sig = (np.float32, np.complex64,),
        )
        self.message_port_register_in(pmt.intern('msg_in'))
        self.message_port_register_out(pmt.intern('msg_out'))
        self.param1 = param1
        self._param2 = param2
        self._param3 = param3

    @property
    def param3(self):
        return self._param3

    @param3.setter
    def param3(self, value):
        self._param3 = value
```

**Extracted BlockIO**:
```python
{
    'name': 'Embedded Python Block',
    'cls_name': 'blk',
    'params': [('param1', 'None'), ('param2', 'None'), ('param3', 'None')],
    'sinks': [('0', 'float', 1), ('msg_in', 'message', 1)],
    'sources': [('0', 'float', 1), ('1', 'complex', 1), ('msg_out', 'message', 1)],
    'doc': 'Test Docu',
    'callbacks': ['param1', 'param3']
}
```

**Sources**: [grc/core/utils/epy_block_io.py:92-129]()

## Error Handling

The extraction process includes validation and error handling at multiple stages:

```mermaid
graph TB
    Start["extract(cls)"]
    CheckGR["Import gnuradio, pmt"]
    FindClass["Find block class"]
    CheckDefaults["Validate all args<br/>have defaults"]
    CreateInst["Instantiate cls()"]
    MapTypes["Map dtypes to GRC types"]
    
    Start --> CheckGR
    CheckGR -->|"ImportError"| Err1["EnvironmentError:<br/>Can't import GNU Radio"]
    CheckGR --> FindClass
    FindClass -->|"No subclass found"| Err2["ValueError:<br/>No python block class found"]
    FindClass --> CheckDefaults
    CheckDefaults -->|"Missing defaults"| Err3["ValueError:<br/>Need all __init__ arguments<br/>to have default values"]
    CheckDefaults --> CreateInst
    CreateInst -->|"Exception"| Err4["RuntimeError:<br/>Can't create instance"]
    CreateInst --> MapTypes
    MapTypes -->|"Unknown dtype"| Err5["ValueError:<br/>Can't map dtype to GRC"]
    MapTypes --> Success["Return BlockIO"]
```

**Error Types**:

| Error | Condition | Message |
|-------|-----------|---------|
| `EnvironmentError` | GNU Radio not importable | "Can't import GNU Radio" |
| `ValueError` (source) | `exec()` fails on source code | "Can't interpret source code: {exception}" |
| `ValueError` (class) | No `gr.gateway.gateway_block` subclass found | "No python block class found in code" |
| `ValueError` (defaults) | Missing default values for parameters | "Need all __init__ arguments to have default values" |
| `RuntimeError` | Instance creation fails | "Can't create an instance of your block: {exception}" |
| `ValueError` (type) | Unknown dtype in signature | "Can't map {dtype} to GRC port type" |

**Sources**: [grc/core/utils/epy_block_io.py:36-43](), [grc/core/utils/epy_block_io.py:48-51](), [grc/core/utils/epy_block_io.py:62-68](), [grc/core/utils/epy_block_io.py:22-24]()

## Integration with GRC

The embedded Python block system integrates with GRC's block definition system by providing runtime introspection that replaces static YAML definitions:

```mermaid
graph TB
    subgraph "Standard Block"
        YAML["Block YAML Definition<br/>parameters, ports defined"]
        Parser["GRC YAML Parser"]
        BlockDef["Block Definition Object"]
    end
    
    subgraph "Embedded Python Block"
        PyCode["Python Source Code<br/>in .grc file"]
        Extract["epy_block_io.extract()"]
        BlockIO["BlockIO metadata"]
        Dynamic["Dynamic Block Definition"]
    end
    
    subgraph "GRC Core"
        Generator["Code Generator"]
        FlowGraph["FlowGraph Model"]
    end
    
    YAML --> Parser
    Parser --> BlockDef
    
    PyCode --> Extract
    Extract --> BlockIO
    BlockIO --> Dynamic
    
    BlockDef --> FlowGraph
    Dynamic --> FlowGraph
    FlowGraph --> Generator
    
    Generator --> ExecutablePy["Generated .py file<br/>(includes embedded code)"]
```

This system allows users to:
1. Write Python block code directly in GRC
2. Have ports and parameters automatically detected
3. See immediate updates when code is modified
4. Generate executable flowgraphs without creating separate modules

**Sources**: [grc/core/utils/epy_block_io.py:1-130]()

---

# Page: GRC GTK GUI Implementation

# GRC GTK GUI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

This document describes the GTK-based graphical user interface implementation of GNU Radio Companion (GRC). It covers the Application class, MainWindow structure, action dispatch system, canvas rendering, and user interaction components. This is the legacy GUI implementation using GTK 3 via PyGObject (gi.repository).

For the alternative Qt-based GUI implementation, see [GRC Qt GUI Implementation](#3.5). For the underlying core data model that both GUIs operate on, see [GRC Core Architecture](#3.1).

**Sources:** [grc/gui/Application.py:1-848](), [grc/gui/MainWindow.py:1-464]()

---

## Architecture Overview

The GTK GUI is structured in layers, with the Application at the top coordinating between the MainWindow, the action system, and the core platform.

**GTK GUI Layer Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application<br/>(Gtk.Application)"]
        Actions["Actions Namespace<br/>Action Registry"]
    end
    
    subgraph "Window Layer"
        MainWindow["MainWindow<br/>(Gtk.ApplicationWindow)"]
        Notebook["Notebook<br/>Page Management"]
        MenuBar["Menu<br/>(Gio.Menu)"]
        Toolbar["Toolbar<br/>(Gtk.Toolbar)"]
    end
    
    subgraph "Panel Components"
        BlockTree["BlockTreeWindow<br/>Block Selection"]
        VarEditor["VariableEditor<br/>Variable Management"]
        Console["Console<br/>Output Display"]
    end
    
    subgraph "Page Components"
        Page["Page<br/>FlowGraph Container"]
        DrawArea["DrawingArea<br/>(Gtk.DrawingArea)"]
        Canvas["FlowGraph Canvas<br/>Drawable Elements"]
    end
    
    subgraph "Dialogs"
        PropsDialog["PropsDialog<br/>Block Properties"]
        FileDialogs["File Dialogs<br/>Open/Save"]
        OtherDialogs["Message Dialogs<br/>Errors/Help"]
    end
    
    App --> MainWindow
    App --> Actions
    Actions --> MenuBar
    Actions --> Toolbar
    
    MainWindow --> Notebook
    MainWindow --> BlockTree
    MainWindow --> VarEditor
    MainWindow --> Console
    MainWindow --> MenuBar
    MainWindow --> Toolbar
    
    Notebook --> Page
    Page --> DrawArea
    DrawArea --> Canvas
    
    App --> PropsDialog
    App --> FileDialogs
    App --> OtherDialogs
    
    style App fill:#e1f5ff
    style MainWindow fill:#ffe1e1
    style Canvas fill:#e1ffe1
    style Actions fill:#fff4e1
```

**Sources:** [grc/gui/Application.py:31-106](), [grc/gui/MainWindow.py:33-149](), [grc/gui/Actions.py:23-130]()

---

## Application and Action System

### Application Class

The `Application` class extends `Gtk.Application` and serves as the entry point and coordinator for the GTK GUI. It initializes the platform, connects all actions, creates the main window, and dispatches action events to appropriate handlers.

**Key Responsibilities:**
- Initialize the GRC platform and configuration
- Register and connect all actions from the `Actions` namespace
- Create and manage the `MainWindow` instance
- Route action events to the `_handle_action` method
- Maintain application-level state (clipboard, current dialog)

**Application Initialization Flow**

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as Application
    participant Actions as Actions Module
    participant MW as MainWindow
    participant Platform as Platform
    
    Main->>App: __init__(file_paths, platform)
    App->>Actions: Connect all actions to _handle_action
    App->>Actions: Set keyboard accelerators
    
    Main->>App: do_startup()
    Note over App: GTK application startup
    
    Main->>App: do_activate()
    App->>MW: Create MainWindow
    App->>Platform: Register messenger
    App->>Actions: APPLICATION_INITIALIZE()
    
    MW->>MW: Load initial pages
    MW->>MW: Setup panels and UI
```

**Sources:** [grc/gui/Application.py:37-93](), [grc/gui/Application.py:107-848]()

### Actions Namespace and Dispatch

The action system uses `Gio.SimpleAction` to define all user-triggered operations. The `Actions` module provides a `Namespace` class that acts as a registry for all actions, with each action having properties like label, tooltip, icon, and keyboard shortcuts.

**Action Structure:**

| Component | Purpose | Example |
|-----------|---------|---------|
| `Namespace` | Action registry and dispatcher | `actions = Namespace()` |
| `Action` | Individual action (extends `Gio.SimpleAction`) | `FLOW_GRAPH_SAVE` |
| `register()` | Define new action with metadata | `name`, `label`, `tooltip`, `keypresses` |
| `connect()` | Attach handler to action | `handler=self._handle_action` |
| Prefix | Scope (`app.` or `win.`) | `app.flowgraph.save` |

**Action Registration Example:**
```python
FLOW_GRAPH_SAVE = actions.register(
    "app.flowgraph.save",
    label='_Save',
    tooltip='Save the current flow graph',
    icon_name='document-save',
    keypresses=["<Ctrl>s"],
)
```

**Action Dispatch Mechanism:**

The `Application._handle_action` method is a large dispatch function that handles all actions based on the action object. It accesses the current page, flow graph, and other state to perform the requested operation.

**Sources:** [grc/gui/Actions.py:23-232](), [grc/gui/Actions.py:246-743](), [grc/gui/Application.py:107-848]()

---

## Main Window Structure

The `MainWindow` class provides the top-level window containing the menu bar, toolbar, notebook of flowgraph pages, and side panels.

**MainWindow Component Layout**

```mermaid
graph TB
    subgraph "MainWindow (Gtk.ApplicationWindow)"
        VBox["VBox<br/>Main Container"]
        MenuBar["MenuBar<br/>(Gtk.MenuBar)"]
        ToolBar["Toolbar<br/>(Gtk.Toolbar)"]
        Main["HPaned<br/>Main Split"]
    end
    
    subgraph "Left Side (VPaned)"
        Left["left<br/>(VPaned)"]
        NB["notebook<br/>FlowGraph Pages"]
        LeftSub["left_subpanel<br/>(HPaned)"]
        Console["console<br/>Console Output"]
        VarEditor["vars<br/>Variable Editor"]
    end
    
    subgraph "Right Side (VPaned)"
        Right["right<br/>(VPaned)"]
        BlockTree["btwin<br/>Block Tree"]
    end
    
    VBox --> MenuBar
    VBox --> ToolBar
    VBox --> Main
    
    Main --> Left
    Main --> Right
    
    Left --> NB
    Left --> LeftSub
    LeftSub --> Console
    LeftSub --> VarEditor
    
    Right --> BlockTree
    
    style MainWindow fill:#e1f5ff
    style Left fill:#ffe1e1
    style Right fill:#e1ffe1
```

**Panel Configuration:**

The layout is configurable through preferences. By default, the variable editor is positioned in a sub-panel with the console on the left side, but it can be moved to the right sidebar via the `variable_editor_sidebar` preference.

**Key Panels:**

| Panel | Class | Purpose |
|-------|-------|---------|
| Block Tree | `BlockTreeWindow` | Block selection and search |
| Variable Editor | `VariableEditor` | Edit variables and imports |
| Console | `Console` | Display output and messages |
| Notebook | `Notebook` | Tabbed flowgraph pages |

**Sources:** [grc/gui/MainWindow.py:41-149](), [grc/gui/MainWindow.py:113-146]()

### Block Tree Window

The `BlockTreeWindow` displays available blocks in a hierarchical tree structure organized by category. Users can drag blocks onto the canvas or double-click to add them.

**Features:**
- **Search functionality:** Filter blocks by name or key [grc/gui/BlockTreeWindow.py:69-84]()
- **Drag and drop:** Implements GTK drag source [grc/gui/BlockTreeWindow.py:110-112]()
- **Documentation tooltips:** Shows block documentation on hover [grc/gui/BlockTreeWindow.py:105]()
- **Dynamic population:** Blocks loaded from platform [grc/gui/BlockTreeWindow.py:131-136]()

**Sources:** [grc/gui/BlockTreeWindow.py:49-301]()

### Variable Editor

The `VariableEditor` provides a table-based interface for editing variables, imports, and parameters in the flowgraph.

**Key Features:**
- Tree view with columns for ID and Value [grc/gui/VariableEditor.py:87-136]()
- In-place editing of variable names and values [grc/gui/VariableEditor.py:110-127]()
- Context menu for adding/removing/enabling/disabling blocks [grc/gui/VariableEditor.py:18-62]()
- Automatic sorting and grouping by category [grc/gui/VariableEditor.py:121]()

**Sources:** [grc/gui/VariableEditor.py:64-483]()

### Console

The `Console` displays messages, execution output, and error information. It uses a `TextDisplay` widget that supports auto-scrolling and scroll-lock functionality.

**Sources:** [grc/gui/MainWindow.py:99-100](), [grc/gui/Dialogs.py:39-147]()

---

## Canvas and Drawing System

The drawing system renders flowgraphs using Cairo graphics on a GTK `DrawingArea` widget. The canvas components extend core classes with drawable functionality.

### DrawingArea Widget

The `DrawingArea` class manages the GTK drawing surface and handles mouse/keyboard events for user interaction with the flowgraph.

**Key Responsibilities:**
- **Rendering:** Draw flowgraph elements via Cairo context [grc/gui/DrawingArea.py:234-251]()
- **Zooming:** Support zoom in/out/reset operations [grc/gui/DrawingArea.py:96-113]()
- **Mouse handling:** Button press, release, motion, scroll events [grc/gui/DrawingArea.py:145-197]()
- **Auto-scrolling:** Scroll when dragging near edges [grc/gui/DrawingArea.py:206-224]()
- **Drag and drop:** Accept block drops from BlockTreeWindow [grc/gui/DrawingArea.py:66-94]()

**Event Flow:**

```mermaid
sequenceDiagram
    participant User
    participant DA as DrawingArea
    participant FG as FlowGraph
    participant Blocks as Block Elements
    
    User->>DA: Mouse Click
    DA->>DA: _handle_mouse_button_press
    DA->>FG: handle_mouse_selector_press(coord)
    FG->>FG: Determine element at coordinate
    FG->>Blocks: Select/deselect elements
    
    User->>DA: Mouse Drag
    DA->>DA: _handle_mouse_motion
    DA->>FG: handle_mouse_motion(coord)
    FG->>Blocks: Move selected blocks
    DA->>DA: Auto-scroll if near edge
    
    User->>DA: Mouse Release
    DA->>DA: _handle_mouse_button_release
    DA->>FG: handle_mouse_selector_release(coord)
    FG->>FG: Complete connection or move
```

**Sources:** [grc/gui/DrawingArea.py:17-263]()

### Canvas FlowGraph

The `FlowGraph` class in the canvas module extends the core `FlowGraph` with drawable functionality, managing graphical elements and their interactions.

**Canvas FlowGraph Responsibilities:**

```mermaid
graph TB
    CanvasFG["FlowGraph<br/>(canvas.flowgraph)"]
    CoreFG["CoreFlowgraph<br/>(core.FlowGraph)"]
    Drawable["Drawable<br/>(Mixin)"]
    
    CanvasFG -->|extends| CoreFG
    CanvasFG -->|extends| Drawable
    
    subgraph "Drawing Operations"
        CreateLabels["create_labels()<br/>Generate text layouts"]
        CreateShapes["create_shapes()<br/>Calculate geometries"]
        Draw["draw(cr)<br/>Render with Cairo"]
    end
    
    subgraph "Mouse Operations"
        MousePress["handle_mouse_selector_press()"]
        MouseMotion["handle_mouse_motion()"]
        MouseRelease["handle_mouse_selector_release()"]
        MouseContext["handle_mouse_context_press()"]
    end
    
    subgraph "Selection Management"
        Selected["selected_elements<br/>Set of selected elements"]
        Select["select_element()"]
        Unselect["unselect()"]
    end
    
    CanvasFG --> CreateLabels
    CanvasFG --> CreateShapes
    CanvasFG --> Draw
    
    CanvasFG --> MousePress
    CanvasFG --> MouseMotion
    CanvasFG --> MouseRelease
    CanvasFG --> MouseContext
    
    CanvasFG --> Selected
    CanvasFG --> Select
    CanvasFG --> Unselect
```

**Sources:** [grc/gui/canvas/flowgraph.py:45-758]()

### Drawable Elements

Each flowgraph element (blocks, ports, connections) extends its core counterpart with drawable functionality through the `Drawable` mixin class.

**Drawable Class Hierarchy:**

| Canvas Class | Core Base | Drawing Method | Key Features |
|-------------|-----------|----------------|--------------|
| `Block` | `CoreBlock` | `draw(cr)` | Renders block shape, labels, ports [grc/gui/canvas/block.py:157-323]() |
| `Port` | `CorePort` | `draw(cr)` | Renders port shape, connector [grc/gui/canvas/port.py:116-175]() |
| `Connection` | `CoreConnection` | `draw(cr)` | Renders connection lines, arrows [grc/gui/canvas/connection.py:110-244]() |

**Block Drawing Process:**

```mermaid
sequenceDiagram
    participant FG as FlowGraph
    participant Block
    participant Cairo as Cairo Context
    
    FG->>Block: create_labels(cr)
    Note over Block: Create Pango layouts for text
    Block->>Block: Calculate text extents
    
    FG->>Block: create_shapes()
    Note over Block: Calculate block dimensions
    Block->>Block: Position ports
    Block->>Block: Update bounding boxes
    
    FG->>Block: draw(cr)
    Block->>Cairo: Draw background rectangle
    Block->>Cairo: Draw block border
    Block->>Cairo: Render labels
    Block->>Block: Draw each port
    Block->>Cairo: Draw comment if visible
```

**Sources:** [grc/gui/canvas/drawable.py:12-165](), [grc/gui/canvas/block.py:22-506](), [grc/gui/canvas/port.py:22-281](), [grc/gui/canvas/connection.py:28-364]()

---

## Dialogs and Widgets

### Properties Dialog

The `PropsDialog` class provides a modal dialog for editing block parameters, viewing documentation, and checking for errors.

**PropsDialog Structure:**

```mermaid
graph TB
    Dialog["PropsDialog<br/>(Gtk.Dialog)"]
    
    subgraph "Top Section (VPaned)"
        Notebook["Notebook<br/>Tabbed Interface"]
        ParamTabs["Parameter Tabs<br/>Categorized params"]
        DocsTab["Documentation Tab<br/>Block documentation"]
        CodeTab["Generated Code Tab<br/>Code preview (optional)"]
    end
    
    subgraph "Bottom Section"
        ErrorBox["Error Box<br/>ScrolledWindow"]
        ErrorText["Error Messages<br/>Validation errors"]
    end
    
    Dialog --> Notebook
    Dialog --> ErrorBox
    
    Notebook --> ParamTabs
    Notebook --> DocsTab
    Notebook --> CodeTab
    
    ErrorBox --> ErrorText
    
    style Dialog fill:#e1f5ff
    style Notebook fill:#ffe1e1
    style ErrorBox fill:#ffcccc
```

**Parameter Tabs:** Parameters are grouped into tabs by category. The default tab is "General", with additional tabs for "Advanced" and custom categories defined in block YAML files.

**Update Mechanism:**
- Parameters are updated on change via `_handle_changed` callback [grc/gui/PropsDialog.py:152-159]()
- Block is rewritten and validated after each change [grc/gui/PropsDialog.py:157-158]()
- GUI updates to show validation state [grc/gui/PropsDialog.py:164-211]()

**Sources:** [grc/gui/PropsDialog.py:17-329]()

### Parameter Input Widgets

The `ParamWidgets` module provides GTK input widgets for different parameter types. Each widget class extends `InputParam` and provides type-specific input controls.

**Parameter Widget Types:**

| Widget Class | Parameter Types | Input Control |
|-------------|-----------------|---------------|
| `EntryParam` | `string`, `int`, `float`, `complex` | Single-line text entry [grc/gui/ParamWidgets.py:169-189]() |
| `MultiLineEntryParam` | `_multiline` | Multi-line text view [grc/gui/ParamWidgets.py:191-225]() |
| `EnumParam` | `enum` | ComboBox dropdown [grc/gui/ParamWidgets.py:255-275]() |
| `EnumEntryParam` | `raw` with options | Editable ComboBox [grc/gui/ParamWidgets.py:277-320]() |
| `FileParam` | `file_open`, `file_save` | Entry with browse button [grc/gui/ParamWidgets.py:322-435]() |
| `DirectoryParam` | `dir_select` | Entry with folder browser [grc/gui/ParamWidgets.py:437-473]() |
| `PythonEditorParam` | `_multiline_python_external` | External editor launcher [grc/gui/ParamWidgets.py:227-253]() |

**Widget Update Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Widget as InputParam Widget
    participant Param as Core Param
    participant Block
    participant Dialog as PropsDialog
    
    User->>Widget: Edit value
    Widget->>Widget: _mark_changed()
    Note over Widget: Set pending changes flag
    Widget->>Dialog: _editing_callback()
    Note over Dialog: Trigger Apply button
    
    User->>Widget: Focus out or Ctrl+Enter
    Widget->>Widget: _apply_change()
    Widget->>Param: set_value(text)
    Widget->>Dialog: _changed_callback()
    Dialog->>Block: rewrite()
    Dialog->>Block: validate()
    Dialog->>Widget: update_gui()
    Note over Widget: Update colors and tooltips
```

**Sources:** [grc/gui/ParamWidgets.py:65-473]()

---

## Event Handling and Action Routing

### Mouse Event Processing

Mouse events are captured by the `DrawingArea` and forwarded to the `FlowGraph` canvas, which determines the element under the mouse and updates selection or initiates actions.

**Mouse Event Types:**

| Event Type | Handler Method | Actions |
|------------|---------------|---------|
| Button Press | `_handle_mouse_button_press` | Selection, context menu [grc/gui/DrawingArea.py:145-169]() |
| Button Release | `_handle_mouse_button_release` | Complete connection/move [grc/gui/DrawingArea.py:171-181]() |
| Motion | `_handle_mouse_motion` | Drag blocks, auto-scroll [grc/gui/DrawingArea.py:183-197]() |
| Scroll | `_handle_mouse_scroll` | Zoom with Ctrl+Scroll [grc/gui/DrawingArea.py:136-143]() |

**Sources:** [grc/gui/DrawingArea.py:145-224](), [grc/gui/canvas/flowgraph.py:403-643]()

### Keyboard Shortcuts

Keyboard shortcuts are defined in the `Actions` module and registered with the GTK application. When a key combination is pressed, GTK invokes the associated action.

**Shortcut Registration Process:**

1. Action is registered with `keypresses` parameter [grc/gui/Actions.py:250-314]()
2. Application calls `set_accels_for_action()` during initialization [grc/gui/Application.py:63-66]()
3. GTK invokes action when shortcut is pressed
4. Action triggers `_handle_action` callback
5. Handler dispatches to appropriate operation

**Common Shortcuts:**

| Shortcut | Action | Handler Location |
|----------|--------|-----------------|
| Ctrl+N | New flowgraph | [grc/gui/Application.py:640-641]() |
| Ctrl+O | Open flowgraph | [grc/gui/Application.py:642-663]() |
| Ctrl+S | Save flowgraph | [grc/gui/Application.py:664-692]() |
| F5 | Generate code | [grc/gui/Application.py:739-760]() |
| F6 | Execute flowgraph | [grc/gui/Application.py:761-783]() |
| F7 | Kill execution | [grc/gui/Application.py:784-787]() |
| Ctrl+Z | Undo | [grc/gui/Application.py:623-629]() |
| Ctrl+Y | Redo | [grc/gui/Application.py:630-636]() |

**Sources:** [grc/gui/Actions.py:246-743](), [grc/gui/Application.py:63-66](), [grc/gui/Application.py:107-848]()

### Action Handler Dispatch

The `Application._handle_action` method is a large switch-style function that routes actions to their implementations. It accesses the current page and flowgraph to perform operations.

**Action Handler Structure:**

```mermaid
graph TB
    ActionTrigger["Action Triggered<br/>(Menu, Toolbar, Keyboard)"]
    
    Handler["Application._handle_action<br/>(action, *args)"]
    
    subgraph "Action Categories"
        AppMgmt["Application Management<br/>INITIALIZE, QUIT"]
        FileMgmt["File Operations<br/>NEW, OPEN, SAVE, CLOSE"]
        EditOps["Edit Operations<br/>CUT, COPY, PASTE, DELETE"]
        FlowOps["FlowGraph Operations<br/>GENERATE, EXECUTE, KILL"]
        Selection["Selection Operations<br/>SELECT_ALL, NOTHING_SELECT"]
        BlockOps["Block Operations<br/>ROTATE, ENABLE, DISABLE"]
        ViewOps["View Operations<br/>ZOOM, TOGGLE_PANELS"]
    end
    
    UpdateGUI["Update GUI<br/>flow_graph_update()"]
    StateCache["Save State<br/>state_cache.save_new_state()"]
    
    ActionTrigger --> Handler
    
    Handler --> AppMgmt
    Handler --> FileMgmt
    Handler --> EditOps
    Handler --> FlowOps
    Handler --> Selection
    Handler --> BlockOps
    Handler --> ViewOps
    
    FileMgmt --> UpdateGUI
    EditOps --> UpdateGUI
    BlockOps --> UpdateGUI
    
    EditOps --> StateCache
    BlockOps --> StateCache
```

**Sources:** [grc/gui/Application.py:107-848]()

---

## Flow Graph Execution

The `Executor` module handles running the generated Python flowgraph as a subprocess. The `ExecFlowGraphThread` class manages the process lifecycle and captures output.

**Execution Flow:**

```mermaid
sequenceDiagram
    participant User
    participant App as Application
    participant Page
    participant Executor as ExecFlowGraphThread
    participant Process as subprocess.Popen
    participant Console
    
    User->>App: Press F6 (Execute)
    App->>App: _handle_action(FLOW_GRAPH_EXEC)
    App->>Page: get_generator()
    App->>Executor: __init__(page, xterm, callback)
    Executor->>Process: Popen(exec_args)
    Note over Process: Start flowgraph process
    Executor->>Console: send_start_exec(cmd)
    Executor->>Executor: start() thread
    
    loop Read Output
        Process->>Executor: stdout.read(1)
        Executor->>Console: send_verbose_exec(output)
    end
    
    Process->>Executor: Process exits
    Executor->>Console: send_end_exec(returncode)
    Executor->>Page: Clear process reference
    Executor->>App: Update GUI callback
```

**Process Management:**
- Process stored in `page.process` [grc/gui/Executor.py:103]()
- Output captured via stdout pipe [grc/gui/Executor.py:73-79]()
- Runs in separate thread to avoid blocking GUI [grc/gui/Executor.py:81-104]()
- Kill action terminates process if running [grc/gui/Application.py:784-787]()

**Sources:** [grc/gui/Executor.py:18-105](), [grc/gui/Application.py:761-787]()

---

## Menu and Toolbar Construction

The `Bars` module constructs menus and toolbars from action lists using GTK's Gio.Menu system.

**Menu Construction:**

The `MenuHelper` class recursively builds a `Gio.Menu` from a nested list structure. Each list represents a section, tuples create submenus, and actions create menu items.

**Menu List Format:**

```python
MENU_BAR_LIST = [
    ('_File', [
        [FLOW_GRAPH_NEW, FLOW_GRAPH_OPEN],  # Section 1
        [FLOW_GRAPH_SAVE, FLOW_GRAPH_SAVE_AS],  # Section 2
        [FLOW_GRAPH_CLOSE, APPLICATION_QUIT]  # Section 3
    ]),
    ('_Edit', [
        [FLOW_GRAPH_UNDO, FLOW_GRAPH_REDO],
        # ...
    ]),
    # ...
]
```

**Dynamic Submenus:**

Some submenus are generated dynamically by helper functions:
- `create_flow_graph_new_type()` - Lists available flowgraph types [grc/gui/Bars.py:133-141]()
- `create_flow_graph_recent()` - Lists recently opened files [grc/gui/Bars.py:143-162]()

**Toolbar Construction:**

The `ToolbarHelper` class builds a `Gtk.Toolbar` from a similar list structure, creating tool buttons with icons.

**Sources:** [grc/gui/Bars.py:20-331]()

---

## State Management and Undo/Redo

Each page maintains a `StateCache` that stores flowgraph states for undo/redo functionality.

**State Cache Mechanism:**

1. After each modification, the flowgraph is exported to a data structure [grc/gui/Application.py:257-258]()
2. This data is saved to the state cache [grc/gui/Application.py:257]()
3. Undo retrieves the previous state [grc/gui/Application.py:623-629]()
4. Redo retrieves the next state [grc/gui/Application.py:630-636]()
5. The flowgraph is reimported from the cached data [grc/gui/Application.py:627-628]()

The state cache has a fixed size limit (42 entries by default) to prevent excessive memory usage.

**Sources:** [grc/gui/Application.py:392-439](), [grc/gui/Application.py:623-636](), [grc/gui/Constants.py:38]()

---

# Page: GRC Qt GUI Implementation

# GRC Qt GUI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grc/blocks/variable_struct.block.yml.py](grc/blocks/variable_struct.block.yml.py)
- [grc/converter/main.py](grc/converter/main.py)
- [grc/core/blocks/__init__.py](grc/core/blocks/__init__.py)
- [grc/core/cache.py](grc/core/cache.py)
- [grc/core/default_flow_graph.grc](grc/core/default_flow_graph.grc)
- [grc/core/utils/descriptors/evaluated.py](grc/core/utils/descriptors/evaluated.py)
- [grc/core/utils/system.py](grc/core/utils/system.py)
- [grc/gui_qt/Constants.py](grc/gui_qt/Constants.py)
- [grc/gui_qt/Platform.py](grc/gui_qt/Platform.py)
- [grc/gui_qt/Utils.py](grc/gui_qt/Utils.py)
- [grc/gui_qt/base.py](grc/gui_qt/base.py)
- [grc/gui_qt/components/block_library.py](grc/gui_qt/components/block_library.py)
- [grc/gui_qt/components/canvas/block.py](grc/gui_qt/components/canvas/block.py)
- [grc/gui_qt/components/canvas/colors.py](grc/gui_qt/components/canvas/colors.py)
- [grc/gui_qt/components/canvas/connection.py](grc/gui_qt/components/canvas/connection.py)
- [grc/gui_qt/components/canvas/flowgraph.py](grc/gui_qt/components/canvas/flowgraph.py)
- [grc/gui_qt/components/canvas/port.py](grc/gui_qt/components/canvas/port.py)
- [grc/gui_qt/components/console.py](grc/gui_qt/components/console.py)
- [grc/gui_qt/components/executor.py](grc/gui_qt/components/executor.py)
- [grc/gui_qt/components/flowgraph_view.py](grc/gui_qt/components/flowgraph_view.py)
- [grc/gui_qt/components/variable_editor.py](grc/gui_qt/components/variable_editor.py)
- [grc/gui_qt/components/wiki_tab.py](grc/gui_qt/components/wiki_tab.py)
- [grc/gui_qt/components/window.py](grc/gui_qt/components/window.py)
- [grc/gui_qt/grc.py](grc/gui_qt/grc.py)
- [grc/gui_qt/resources/available_preferences.yml](grc/gui_qt/resources/available_preferences.yml)
- [grc/main.py](grc/main.py)
- [grc/tests/test_evaled_property.py](grc/tests/test_evaled_property.py)
- [grc/tests/test_qtbot.py](grc/tests/test_qtbot.py)

</details>



## Purpose and Scope

This document describes the Qt-based graphical user interface implementation of GNU Radio Companion (GRC). The Qt GUI is one of two GUI frontends available for GRC, the other being GTK (see [GRC GTK GUI Implementation](#3.4)). Both GUIs build upon the same GRC core architecture described in [GRC Core Architecture](#3.1).

The Qt implementation uses PyQt/PySide through the `qtpy` abstraction layer and provides the visual flowgraph editor, block library browser, variable editor, and execution controls. This document focuses on the Qt-specific GUI layer, not the underlying GRC core logic or code generation (see [Code Generation System](#3.6)).

---

## Architecture Overview

The Qt GUI is organized into several key subsystems: the application framework, main window with menus/toolbars, a canvas system using QGraphicsScene/QGraphicsView for rendering flowgraphs, and various dock widgets for auxiliary functionality.

**Qt GUI Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        main["main.py::run_qt()"]
        app_class["grc.py::Application"]
    end
    
    subgraph "Main Window"
        mainwindow["window.py::MainWindow"]
        actions["QAction objects"]
        menus["QMenu objects"]
        toolbars["QToolBar objects"]
        tabwidget["QTabWidget<br/>(multiple flowgraphs)"]
    end
    
    subgraph "Canvas System"
        fgview["flowgraph_view.py::FlowgraphView<br/>(QGraphicsView)"]
        fgscene["flowgraph.py::FlowgraphScene<br/>(QGraphicsScene)"]
        fgcore["flowgraph.py::Flowgraph<br/>(CoreFlowgraph)"]
    end
    
    subgraph "Visual Elements"
        guiblock["block.py::GUIBlock<br/>(QGraphicsItem)"]
        guiport["port.py::GUIPort<br/>(QGraphicsItem)"]
        guiconn["connection.py::GUIConnection<br/>(QGraphicsPathItem)"]
    end
    
    subgraph "Dock Widgets"
        blocklibrary["block_library.py::BlockLibrary<br/>(QDockWidget)"]
        vareditor["variable_editor.py::VariableEditor<br/>(QDockWidget)"]
        console["console.py::Console<br/>(QDockWidget)"]
        wikitab["wiki_tab.py::WikiTab<br/>(QDockWidget)"]
    end
    
    subgraph "Undo System"
        undostack["QUndoStack"]
        undoactions["undoable_actions.py<br/>MoveAction, RotateAction, etc."]
    end
    
    main --> app_class
    app_class --> mainwindow
    app_class --> blocklibrary
    app_class --> vareditor
    app_class --> console
    app_class --> wikitab
    
    mainwindow --> actions
    mainwindow --> menus
    mainwindow --> toolbars
    mainwindow --> tabwidget
    
    tabwidget --> fgview
    fgview --> fgscene
    fgscene --> fgcore
    fgscene --> undostack
    
    fgscene --> guiblock
    fgscene --> guiport
    fgscene --> guiconn
    
    undostack --> undoactions
    
    guiblock --> guiport
    guiport --> guiconn
```

**Sources:** [grc/gui_qt/grc.py:1-168](), [grc/gui_qt/components/window.py:69-213](), [grc/gui_qt/components/canvas/flowgraph.py:55-91]()

---

## Application Entry Point

The Qt GUI is launched through the `run_qt()` function in `grc/main.py`. This function:

1. Loads translation support using `gettext`
2. Detects the operating system (Linux/macOS/Windows) and configures platform-specific settings
3. Creates the `Platform` object from the GRC core
4. Instantiates the `Application` class (inherits from `QApplication`)
5. Enters the Qt event loop via `app.run()`

**Application Initialization Flow**

```mermaid
sequenceDiagram
    participant main as main.py
    participant run_qt as run_qt()
    participant Platform as Platform
    participant App as Application
    participant MainWin as MainWindow
    participant Components as Dock Widgets
    
    main->>run_qt: Entry point
    run_qt->>run_qt: Setup translations
    run_qt->>run_qt: Detect OS platform
    run_qt->>Platform: Platform(version, prefs, ...)
    Platform-->>run_qt: platform instance
    run_qt->>App: Application(settings, platform, files)
    App->>App: __init__()
    App->>App: Load QSettings
    App->>App: Apply theme (dark/light)
    App->>MainWin: MainWindow(file_path)
    MainWin-->>App: mainwindow instance
    App->>Components: Create dock widgets
    Components-->>App: widgets created
    App->>MainWin: show()
    App->>App: exec_()
    Note over App: Qt event loop
```

The `Application` class [grc/gui_qt/grc.py:36-168]() is the main Qt application that:
- Loads user preferences from `QSettings` (stored in INI format)
- Applies the selected theme (dark mode via `qdarkstyle` or light mode)
- Creates the `MainWindow` and all dock widgets (`BlockLibrary`, `VariableEditor`, `Console`, `WikiTab`)
- Connects signals between components
- Provides registration methods for dock widgets and menus

**Sources:** [grc/main.py:102-188](), [grc/gui_qt/grc.py:36-168]()

---

## Main Window

The `MainWindow` class [grc/gui_qt/components/window.py:69-1593]() is the primary application window. It inherits from `QMainWindow` and provides:

| Component | Description |
|-----------|-------------|
| Menu bar | File, Edit, View, Build, Tools, Help menus |
| Toolbars | File operations, edit operations, run operations, misc |
| Status bar | Progress bar for long operations |
| Tab widget | Multiple open flowgraphs, each in its own tab |
| Action handlers | Methods like `new_triggered()`, `open_triggered()`, `save_triggered()`, etc. |

### Actions and Menus

The main window defines all available actions in `createActions()` [grc/gui_qt/components/window.py:284-618](). Each action is a `QAction` with:
- Icon (from theme or custom)
- Text label
- Keyboard shortcut (e.g., Ctrl+S for save)
- Status tip (displayed in status bar)

Actions are organized into menus in `createMenus()` [grc/gui_qt/components/window.py:707-847]():

```mermaid
graph LR
    File["File Menu"]
    Edit["Edit Menu"]
    View["View Menu"]
    Build["Build Menu"]
    Tools["Tools Menu"]
    Help["Help Menu"]
    
    File --> new["New (Ctrl+N)"]
    File --> open["Open (Ctrl+O)"]
    File --> save["Save (Ctrl+S)"]
    File --> close["Close (Ctrl+W)"]
    File --> exit["Exit (Ctrl+Q)"]
    
    Edit --> undo["Undo (Ctrl+Z)"]
    Edit --> redo["Redo (Ctrl+Shift+Z)"]
    Edit --> cut["Cut (Ctrl+X)"]
    Edit --> copy["Copy (Ctrl+C)"]
    Edit --> paste["Paste (Ctrl+V)"]
    Edit --> delete["Delete (Del)"]
    Edit --> rotate["Rotate (Left/Right)"]
    Edit --> enable["Enable (E)"]
    Edit --> disable["Disable (D)"]
    Edit --> bypass["Bypass (B)"]
    
    Build --> generate["Generate (F5)"]
    Build --> execute["Execute (F6)"]
    Build --> kill["Kill (F7)"]
    Build --> errors["Show Errors"]
```

### Action Handlers

Action handlers are methods that respond to user interactions. Key handlers include:

| Handler Method | Purpose | Location |
|---------------|---------|----------|
| `new_triggered()` | Create new flowgraph tab | [grc/gui_qt/components/window.py:972-984]() |
| `open_triggered()` | Open .grc file | [grc/gui_qt/components/window.py:985-1014]() |
| `save_triggered()` | Save current flowgraph | [grc/gui_qt/components/window.py:1020-1047]() |
| `generate_triggered()` | Generate Python code | [grc/gui_qt/components/window.py:1095-1122]() |
| `execute_triggered()` | Run generated code | [grc/gui_qt/components/window.py:1124-1134]() |
| `delete_triggered()` | Delete selected elements | [grc/gui_qt/components/window.py:1235-1236]() |
| `rotate_triggered()` | Rotate selected blocks | [grc/gui_qt/components/window.py:1264-1277]() |

The main window also maintains state for:
- Currently active flowgraph tab (accessed via `currentFlowgraphScene` property [grc/gui_qt/components/window.py:242-247]())
- Recent files list (stored in QSettings)
- Clipboard for copy/paste operations
- Enabled/disabled state of actions based on selection

### Tab Management

The main window uses a `QTabWidget` [grc/gui_qt/components/window.py:165-173]() to support multiple open flowgraphs. Each tab contains a `FlowgraphView` instance. Tab operations:

- **New tab:** Creates `FlowgraphView`, imports empty data, adds to tab widget
- **Close tab:** Prompts to save if modified, removes from tab widget
- **Switch tab:** Updates `currentFlowgraphScene`, updates actions, updates variable editor
- **Tab text color:** Red indicates unsaved changes

**Sources:** [grc/gui_qt/components/window.py:69-1593]()

---

## Canvas System

The canvas system renders and manages the visual flowgraph using Qt's Graphics View Framework. It consists of two main classes:

### FlowgraphView

`FlowgraphView` [grc/gui_qt/components/flowgraph_view.py:28-200]() inherits from `QGraphicsView` and provides:
- Viewport for displaying the scene
- Zoom functionality (Ctrl+Mouse Wheel)
- Pan functionality (Middle Mouse Button)
- Rubber band selection (drag with left mouse)
- Context menu on right-click
- Background color (dark or light based on theme)

Key methods:
- `zoom(factor)` [grc/gui_qt/components/flowgraph_view.py:125-132]() - Zoom in/out with bounds checking
- `wheelEvent()` [grc/gui_qt/components/flowgraph_view.py:138-161]() - Handles Ctrl+wheel for zoom, Shift+wheel for horizontal scroll
- `mousePressEvent()` [grc/gui_qt/components/flowgraph_view.py:163-186]() - Initiates panning or selection

### FlowgraphScene

`FlowgraphScene` [grc/gui_qt/components/canvas/flowgraph.py:55-497]() inherits from `QGraphicsScene` and manages:
- Core `Flowgraph` object (the data model)
- All `QGraphicsItem` instances (blocks, ports, connections)
- Mouse events for creating connections
- Selection state
- Undo/redo stack
- Drag-and-drop from block library

**Canvas Architecture**

```mermaid
graph TB
    subgraph "View Layer (QGraphicsView)"
        view["FlowgraphView"]
        viewport["viewport()"]
    end
    
    subgraph "Scene Layer (QGraphicsScene)"
        scene["FlowgraphScene"]
        items["Graphics Items"]
        undoStack["QUndoStack"]
    end
    
    subgraph "Data Layer"
        core["Flowgraph (core)"]
        blocks_data["blocks[]"]
        conns_data["connections[]"]
    end
    
    subgraph "Graphics Items"
        guiblock["GUIBlock"]
        guiport["GUIPort"]
        guiconn["GUIConnection"]
        dummy["DummyConnection"]
    end
    
    view --> viewport
    viewport --> scene
    scene --> items
    scene --> undoStack
    scene --> core
    
    items --> guiblock
    items --> guiport
    items --> guiconn
    items --> dummy
    
    core --> blocks_data
    core --> conns_data
    
    guiblock --> blocks_data
    guiconn --> conns_data
```

### Connection Creation

Users create connections by:
1. **Drag method:** Click and drag from a port to another port
2. **Click method:** Click source port, then click sink port

The scene tracks connection creation state with:
- `start_port` - The port where dragging started
- `end_port` - The port where dragging ended
- `dummy_arrow` - A `DummyConnection` displayed while dragging

**Connection Creation Flow**

```mermaid
sequenceDiagram
    participant User
    participant Scene as FlowgraphScene
    participant Dummy as DummyConnection
    participant Core as Flowgraph (core)
    
    User->>Scene: mousePressEvent (on source port)
    Scene->>Scene: start_port = port
    
    User->>Scene: mouseMoveEvent (drag)
    Scene->>Dummy: Create DummyConnection
    Dummy-->>Scene: Display arrow
    Scene->>Scene: addItem(dummy_arrow)
    
    User->>Scene: mouseMoveEvent (continue)
    Scene->>Dummy: update(mouse_pos)
    
    User->>Scene: mouseReleaseEvent (on sink port)
    Scene->>Scene: removeItem(dummy_arrow)
    Scene->>Core: connect(start_port, end_port)
    Core-->>Scene: new Connection object
    Scene->>Scene: addItem(connection.gui)
    Scene->>Scene: emit newElement
```

**Sources:** [grc/gui_qt/components/flowgraph_view.py:28-200](), [grc/gui_qt/components/canvas/flowgraph.py:55-497]()

---

## Visual Components

Each core GRC element (Block, Port, Connection) has a corresponding Qt GUI element that handles rendering and user interaction.

### GUIBlock

The `GUIBlock` class [grc/gui_qt/components/canvas/block.py:69-470]() inherits from `QGraphicsItem` and visualizes a block. It:

**Block Structure:**
- Rectangle with rounded corners
- Block label at top (centered)
- Parameter names and values below label
- Color-coded border and background based on state
- Optional complexity/comment markups below block

**Block States and Colors:**

| State | Background Color | Border Color |
|-------|-----------------|--------------|
| Enabled | Light purple (`#F1ECFF`) | Gray (`#616161`) |
| Disabled | Light gray (`#CCCCCC`) | Light gray (`#888888`) |
| Bypassed | Yellow (`#F4FF81`) | Gray |
| Deprecated | Warm yellow (`#FED86B`) | Orange (`#FF540B`) |
| Dummy (missing) | Light red (`#FFF2F2`) | Red (`#FF0000`) |
| Selected | Any | Cyan highlight (`#00FFFF`) |

**Block Rendering Pipeline:**

```mermaid
graph LR
    create["create_shapes_and_labels()"]
    load["Load settings from QSettings"]
    calc["Calculate dimensions"]
    ports["Update port positions"]
    colors["Update colors"]
    paint["paint() method"]
    
    create --> load
    load --> calc
    calc --> ports
    ports --> colors
    colors --> paint
```

Key methods:
- `create_shapes_and_labels()` [grc/gui_qt/components/canvas/block.py:123-239]() - Calculates dimensions and updates port positions
- `paint()` [grc/gui_qt/components/canvas/block.py:269-404]() - Renders the block using QPainter
- `boundingRect()` [grc/gui_qt/components/canvas/block.py:406-410]() - Returns the bounding rectangle for collision detection
- `rotate()` [grc/gui_qt/components/canvas/block.py:450-458]() - Rotates the block in 90-degree increments
- `open_properties()` [grc/gui_qt/components/canvas/block.py:467-469]() - Opens the properties dialog

Each `Block` (core) has a reference to its `GUIBlock` via `block.gui`, and each `GUIBlock` has a reference to its core block via `self.core`.

**Sources:** [grc/gui_qt/components/canvas/block.py:24-470]()

### GUIPort

The `GUIPort` class [grc/gui_qt/components/canvas/port.py:32-199]() inherits from `QGraphicsItem` and visualizes a port. Features:

- Small rectangle (15px wide, 15px or 45px tall for bus ports)
- Color-coded by data type (complex, float, int, etc.)
- Optional label (shown on hover or always, based on settings)
- Connection point for drawing connection arrows
- Control point for cubic Bezier curves (curved connection style)

**Port Type Colors:**

The port colors are defined in [grc/gui_qt/components/canvas/colors.py:53-54]() based on the `CORE_TYPES` and `ALIAS_TYPES` constants.

Key methods:
- `create_shapes_and_labels()` [grc/gui_qt/components/canvas/port.py:113-125]() - Calculates width based on label
- `paint()` [grc/gui_qt/components/canvas/port.py:145-181]() - Renders the port rectangle and optional label
- `update_connections()` [grc/gui_qt/components/canvas/port.py:77-87]() - Updates all connected connection paths
- `itemChange()` [grc/gui_qt/components/canvas/port.py:89-111]() - Called when port position changes, triggers connection updates

Ports are positioned relative to their parent block by `GUIBlock.create_shapes_and_labels()` [grc/gui_qt/components/canvas/block.py:221-235]().

**Sources:** [grc/gui_qt/components/canvas/port.py:15-199](), [grc/gui_qt/components/canvas/colors.py:1-55]()

### GUIConnection

The `GUIConnection` class [grc/gui_qt/components/canvas/connection.py:109-205]() inherits from `QGraphicsPathItem` and visualizes a connection between two ports. It supports two styles:

**Connection Styles:**

| Style | Description | Defined at |
|-------|-------------|-----------|
| CURVED | Cubic Bezier spline with control points offset from ports | [grc/gui_qt/components/canvas/connection.py:140-143]() |
| ANGLED | Rectangular connection with a horizontal step in the middle | [grc/gui_qt/components/canvas/connection.py:144-153]() |

The style is selected via user preferences in `QSettings` at key `appearance/connection_style`.

**Connection Components:**
- `_line` - QPainterPath for the connection curve/polyline
- `_arrowhead` - QPainterPath for the arrow at the sink end
- `_path` - Combined path of line + arrowhead

**Connection Colors:**

| State | Color |
|-------|-------|
| Enabled | Dark gray (`#616161`) |
| Disabled | Light gray (`#BBBBBB`) |
| Invalid | Red (`#FF0000`) |
| Selected | Cyan (`#00FFFF`) |

The `update()` method [grc/gui_qt/components/canvas/connection.py:133-159]() recalculates the path when ports move. Double-clicking a connection deletes it [grc/gui_qt/components/canvas/connection.py:200-204]().

**Sources:** [grc/gui_qt/components/canvas/connection.py:109-205]()

---

## Dock Widgets

The Qt GUI provides several dock widgets that can be repositioned or hidden by the user.

### BlockLibrary

The `BlockLibrary` [grc/gui_qt/components/block_library.py:120-359]() dock widget provides:
- Hierarchical tree view of available blocks organized by category
- Search bar with auto-complete for finding blocks
- Drag-and-drop blocks onto the canvas
- Double-click to add block at canvas center
- Context menu for viewing block examples

**Block Library Architecture:**

```mermaid
graph TB
    library["BlockLibrary (QDockWidget)"]
    search["BlockSearchBar (QLineEdit)"]
    tree["LibraryView (QTreeView)"]
    model["QStandardItemModel"]
    platform["Platform.blocks"]
    
    library --> search
    library --> tree
    tree --> model
    
    search --> completer["QCompleter"]
    completer --> model
    
    model --> categories["Categories (QStandardItem)"]
    categories --> blocks["Blocks (QStandardItem)"]
    
    blocks --> platform
    
    tree --> drag["Drag & Drop"]
    drag --> scene["FlowgraphScene.dropEvent()"]
```

The library is populated by `load_blocks()` [grc/gui_qt/components/block_library.py:244-276]() which iterates through `Platform.blocks` and builds a nested dictionary tree structure. This is then rendered into the `QStandardItemModel` by `populate_tree()` [grc/gui_qt/components/block_library.py:293-340]().

When a block is dragged to the canvas, the scene's `dropEvent()` [grc/gui_qt/components/canvas/flowgraph.py:173-197]() decodes the MIME data to get the block key and calls `add_block()`.

**Sources:** [grc/gui_qt/components/block_library.py:120-359]()

### VariableEditor

The `VariableEditor` [grc/gui_qt/components/variable_editor.py:32-303]() dock widget provides a spreadsheet-like interface for managing variables and imports. It displays:

- **Imports section:** Lists all `import` blocks with their import statements
- **Variables section:** Lists all `variable` and related blocks with their IDs and evaluated values

**Variable Editor Features:**

| Feature | Description |
|---------|-------------|
| Inline editing | Click a cell to edit the ID or value |
| Add buttons | Click '+' icon to add new import or variable |
| Remove buttons | Click '-' icon to delete a block |
| Context menu | Right-click for enable/disable/delete/properties actions |
| Auto-update | Syncs with flowgraph changes |

The editor uses a `QTreeWidget` [grc/gui_qt/components/variable_editor.py:47-69]() with two top-level items (Imports and Variables). Each variable/import is a child item with columns:
- Column 0: Block ID
- Column 1: Value (editable for `variable` blocks, read-only evaluated value for others)
- Column 2: Action icon (add/remove)

Changes are propagated via the `blockPropsChange` signal [grc/gui_qt/components/variable_editor.py:144]() which triggers an undo action in the main window.

**Sources:** [grc/gui_qt/components/variable_editor.py:32-303]()

### Console

The `Console` [grc/gui_qt/components/console.py:81-166]() dock widget is a read-only text display that shows:
- Application log messages (info, warning, error)
- Flowgraph execution output (stdout/stderr from generated Python scripts)
- Build messages from the code generator

The console installs a custom logging handler [grc/gui_qt/components/console.py:154-208]() that formats log records as HTML and appends them to a `QTextEdit` widget. Different log levels are color-coded.

**Sources:** [grc/gui_qt/components/console.py:81-166]()

### WikiTab

The `WikiTab` [grc/gui_qt/components/wiki_tab.py:32-95]() dock widget embeds a `QWebEngineView` to display GNU Radio wiki documentation for blocks. When a block is selected, the wiki page for that block is loaded automatically.

**Sources:** [grc/gui_qt/components/wiki_tab.py:32-95]()

---

## Undo/Redo System

The Qt GUI implements comprehensive undo/redo functionality using Qt's `QUndoStack` framework. Each `FlowgraphScene` has its own undo stack [grc/gui_qt/components/canvas/flowgraph.py:79-83]().

**Undoable Actions:**

| Action Class | Operation | Location |
|--------------|-----------|----------|
| `MoveAction` | Move blocks | [grc/gui_qt/components/undoable_actions.py]() |
| `RotateAction` | Rotate blocks | [grc/gui_qt/components/undoable_actions.py]() |
| `EnableAction` | Enable blocks | [grc/gui_qt/components/undoable_actions.py]() |
| `DisableAction` | Disable blocks | [grc/gui_qt/components/undoable_actions.py]() |
| `BypassAction` | Bypass blocks | [grc/gui_qt/components/undoable_actions.py]() |
| `NewElementAction` | Add block/connection | [grc/gui_qt/components/undoable_actions.py]() |
| `DeleteElementAction` | Delete block/connection | [grc/gui_qt/components/undoable_actions.py]() |
| `BlockPropsChangeAction` | Change block properties | [grc/gui_qt/components/undoable_actions.py]() |
| `BussifyAction` | Toggle bus port | [grc/gui_qt/components/undoable_actions.py]() |

Each action class implements:
- `redo()` - Apply the action
- `undo()` - Reverse the action
- Optional `id()` and `mergeWith()` for action compression

**Undo/Redo Flow:**

```mermaid
sequenceDiagram
    participant User
    participant MainWin as MainWindow
    participant Scene as FlowgraphScene
    participant Stack as QUndoStack
    participant Action as UndoAction
    
    User->>Scene: Perform operation (e.g., move block)
    Scene->>Action: Create action instance
    Scene->>Stack: push(action)
    Stack->>Action: redo()
    Action->>Scene: Apply changes
    Scene->>Scene: set_saved(False)
    Scene->>MainWin: Update tab color to red
    
    User->>MainWin: Press Ctrl+Z (undo)
    MainWin->>Stack: undo()
    Stack->>Action: undo()
    Action->>Scene: Revert changes
    
    User->>MainWin: Press Ctrl+Shift+Z (redo)
    MainWin->>Stack: redo()
    Stack->>Action: redo()
    Action->>Scene: Re-apply changes
```

The main window's `updateActions()` method [grc/gui_qt/components/window.py:630-705]() queries the undo stack to enable/disable the undo/redo menu items.

**Sources:** [grc/gui_qt/components/canvas/flowgraph.py:79-83](), [grc/gui_qt/components/window.py:630-705]()

---

## Flowgraph Execution

When the user clicks "Execute" (F6), GRC generates Python code and runs it in a separate process. The execution system consists of:

### Generator

The `Generator` class (from GRC core) is created when the flowgraph is generated [grc/gui_qt/components/window.py:1095-1122](). It:
- Renders Mako templates to generate Python code
- Saves the `.py` file next to the `.grc` file
- Provides execution arguments (command, working directory, etc.)

### ExecFlowGraphThread

The `ExecFlowGraphThread` [grc/gui_qt/components/executor.py:18-99]() class runs the generated Python script in a subprocess. It:

1. Constructs the command line via `generator.get_exec_args()`
2. Spawns subprocess with `subprocess.Popen()` [grc/gui_qt/components/executor.py:68-74]()
3. Runs in a separate thread to avoid blocking the GUI
4. Reads stdout/stderr and sends to console
5. Monitors process completion
6. Cleans up and updates GUI when done

**Execution Flow:**

```mermaid
sequenceDiagram
    participant User
    participant MainWin as MainWindow
    participant View as FlowgraphView
    participant Thread as ExecFlowGraphThread
    participant Subprocess as subprocess.Popen
    participant Console as Console
    
    User->>MainWin: Click Execute (F6)
    MainWin->>MainWin: generate_triggered()
    MainWin->>MainWin: Generate Python code
    MainWin->>MainWin: execute_triggered()
    MainWin->>Thread: ExecFlowGraphThread(view, ...)
    Thread->>Subprocess: Popen(python script.py)
    Subprocess-->>Thread: process object
    Thread->>Thread: start() thread
    Thread->>MainWin: update_callback()
    MainWin->>MainWin: Update kill button state
    
    loop While running
        Subprocess->>Thread: stdout data
        Thread->>Console: send_verbose_exec(data)
        Console->>Console: Append to text widget
    end
    
    Subprocess->>Thread: Process exits
    Thread->>Console: send_end_exec(returncode)
    Thread->>MainWin: update_callback()
    MainWin->>MainWin: Update button states
```

The main window stores a reference to the `ExecFlowGraphThread` in `view.process`. The "Kill" (F7) action terminates the subprocess.

**Sources:** [grc/gui_qt/components/executor.py:18-99](), [grc/gui_qt/components/window.py:1095-1134]()

---

## Settings and Preferences

User preferences are stored using Qt's `QSettings` system [grc/gui_qt/grc.py:49-51]() in INI format. The preferences file location:
- Linux: `~/.config/gnuradio/grc_qt.conf`
- macOS: `~/Library/Preferences/gnuradio/grc_qt.conf`
- Windows: Registry or `%APPDATA%\gnuradio\grc_qt.conf`

**Preference Categories:**

Available preferences are defined in [grc/gui_qt/resources/available_preferences.yml:1-193]():

| Category | Key Examples | Description |
|----------|--------------|-------------|
| `grc` | `editor`, `xterm_executable`, `hide_variables`, `snap_to_grid`, `show_block_ids` | GRC behavior settings |
| `appearance` | `theme`, `connection_style`, `line_width_factor`, `max_recent_files` | Visual appearance |
| Runtime | `log/debug_level`, `perfcounters/enabled` | Runtime configuration |
| Window | `current_file`, `recent_files`, `geometry`, `windowState` | Window state |

Preferences are accessed throughout the codebase via:
```python
qsettings = QApplication.instance().qsettings
value = qsettings.value('category/key', default_value, type=bool)
```

The preferences dialog allows users to modify settings, which are immediately saved to the INI file.

**Sources:** [grc/gui_qt/grc.py:49-51](), [grc/gui_qt/resources/available_preferences.yml:1-193]()

---

## Component Base Class

All dock widgets and controllers inherit from the `Component` base class [grc/gui_qt/base.py:33-106](). This provides:

- Weak reference to the `Application` instance via `self.app`
- Access to `self.platform` (GRC core Platform object)
- Access to `self.settings` (Properties object with paths and constants)
- Abstract methods for `createActions()`, `createMenus()`, `createToolbars()`, `connectSlots()`

This standardizes the initialization pattern for all GUI components.

**Sources:** [grc/gui_qt/base.py:33-106]()

---

## Qt Integration with Core

The Qt GUI integrates with the GRC core through inheritance and composition:

**Integration Pattern:**

```mermaid
graph TB
    subgraph "Core (grc/core/)"
        CoreBlock["Block"]
        CorePort["Port"]
        CoreConn["Connection"]
        CoreFG["FlowGraph"]
        CorePlatform["Platform"]
    end
    
    subgraph "Qt GUI (grc/gui_qt/)"
        QtBlock["Block (canvas/block.py)"]
        QtPort["Port (canvas/port.py)"]
        QtConn["Connection (canvas/connection.py)"]
        QtFG["Flowgraph (canvas/flowgraph.py)"]
        QtPlatform["Platform (Platform.py)"]
        
        GUIBlock["GUIBlock (QGraphicsItem)"]
        GUIPort["GUIPort (QGraphicsItem)"]
        GUIConn["GUIConnection (QGraphicsPathItem)"]
    end
    
    CoreBlock --> QtBlock
    CorePort --> QtPort
    CoreConn --> QtConn
    CoreFG --> QtFG
    CorePlatform --> QtPlatform
    
    QtBlock --> GUIBlock
    QtPort --> GUIPort
    QtConn --> GUIConn
    
    QtBlock -."`self.gui`".-> GUIBlock
    GUIBlock -."`self.core`".-> QtBlock
    
    QtPort -."`self.gui`".-> GUIPort
    GUIPort -."`self.core`".-> QtPort
    
    QtConn -."`self.gui`".-> GUIConn
    GUIConn -."`self.core`".-> QtConn
```

Each Qt block class (e.g., `Block` in `canvas/block.py`) inherits from the corresponding core class and adds a `gui` attribute that references its GUI representation (`GUIBlock`). The GUI classes inherit from Qt graphics item classes and have a `core` attribute referencing back to the core object.

This bidirectional relationship allows:
- Core logic to trigger GUI updates (e.g., `block.gui.update()`)
- GUI events to modify core data (e.g., `self.core.states["coordinate"] = (x, y)`)

The `Platform` class [grc/gui_qt/Platform.py:23-70]() provides factory methods that create Qt-specific block/port/connection classes instead of the core versions.

**Sources:** [grc/gui_qt/Platform.py:23-70](), [grc/gui_qt/components/canvas/block.py:24-67](), [grc/gui_qt/components/canvas/port.py:15-30](), [grc/gui_qt/components/canvas/connection.py:103-107]()

---

# Page: Code Generation System

# Code Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-blocks/examples/py_snippets_demo.grc](gr-blocks/examples/py_snippets_demo.grc)
- [gr-blocks/grc/blocks_wavfile_source.block.yml](gr-blocks/grc/blocks_wavfile_source.block.yml)
- [grc/blocks/grc.tree.yml](grc/blocks/grc.tree.yml)
- [grc/blocks/json_config.block.yml](grc/blocks/json_config.block.yml)
- [grc/blocks/message.domain.yml](grc/blocks/message.domain.yml)
- [grc/blocks/options.block.yml](grc/blocks/options.block.yml)
- [grc/blocks/parameter.block.yml](grc/blocks/parameter.block.yml)
- [grc/blocks/snippet.block.yml](grc/blocks/snippet.block.yml)
- [grc/blocks/stream.domain.yml](grc/blocks/stream.domain.yml)
- [grc/blocks/variable.block.yml](grc/blocks/variable.block.yml)
- [grc/blocks/variable_function_probe.block.yml](grc/blocks/variable_function_probe.block.yml)
- [grc/blocks/yaml_config.block.yml](grc/blocks/yaml_config.block.yml)
- [grc/converter/block.py](grc/converter/block.py)
- [grc/core/base.py](grc/core/base.py)
- [grc/core/blocks/_build.py](grc/core/blocks/_build.py)
- [grc/core/blocks/_flags.py](grc/core/blocks/_flags.py)
- [grc/core/blocks/block.py](grc/core/blocks/block.py)
- [grc/core/blocks/dummy.py](grc/core/blocks/dummy.py)
- [grc/core/blocks/embedded_python.py](grc/core/blocks/embedded_python.py)
- [grc/core/blocks/virtual.py](grc/core/blocks/virtual.py)
- [grc/core/generator/FlowGraphProxy.py](grc/core/generator/FlowGraphProxy.py)
- [grc/core/io/yaml.py](grc/core/io/yaml.py)
- [grc/core/params/dtypes.py](grc/core/params/dtypes.py)
- [grc/core/params/param.py](grc/core/params/param.py)
- [grc/core/ports/port.py](grc/core/ports/port.py)
- [grc/core/schema_checker/block.py](grc/core/schema_checker/block.py)
- [grc/core/utils/flow_graph_complexity.py](grc/core/utils/flow_graph_complexity.py)
- [grc/gui/external_editor.py](grc/gui/external_editor.py)
- [grc/tests/test_block_flags.py](grc/tests/test_block_flags.py)

</details>



The Code Generation System transforms GRC flowgraph data models into executable Python or C++ code. This system uses Mako templates embedded in block definitions to generate program source code from the visual flowgraph representation. The generated code instantiates GNU Radio blocks, configures their parameters, and establishes connections between them.

For information about the block definition system and YAML structure, see [Block Definition System](#3.2). For details about embedded Python blocks with dynamic code, see [Embedded Python Blocks](#3.3).

## Template System Architecture

The code generation system is built on Mako templates that are defined in block YAML files and stored in the `MakoTemplates` class. Each block contains template strings that specify how to generate code for various aspects of block instantiation.

### Template Types

```mermaid
graph TB
    subgraph "Python Templates"
        PyImports["imports<br/>Import statements"]
        PyMake["make<br/>Block instantiation"]
        PyVarMake["var_make<br/>Variable initialization"]
        PyCallbacks["callbacks<br/>Parameter setters"]
    end
    
    subgraph "C++ Templates"
        CppIncludes["includes<br/>Header includes"]
        CppDeclarations["declarations<br/>Member declarations"]
        CppMake["make<br/>Block instantiation"]
        CppVarMake["var_make<br/>Variable initialization"]
        CppCallbacks["callbacks<br/>Parameter setters"]
        CppLink["link<br/>Libraries to link"]
        CppPackages["packages<br/>CMake packages"]
    end
    
    subgraph "Block Definition"
        YAMLTemplate["templates:<br/>- imports<br/>- make<br/>- var_make<br/>- callbacks"]
        YAMLCppTemplate["cpp_templates:<br/>- includes<br/>- declarations<br/>- make<br/>- var_make<br/>- callbacks<br/>- link<br/>- packages"]
    end
    
    YAMLTemplate --> PyImports
    YAMLTemplate --> PyMake
    YAMLTemplate --> PyVarMake
    YAMLTemplate --> PyCallbacks
    
    YAMLCppTemplate --> CppIncludes
    YAMLCppTemplate --> CppDeclarations
    YAMLCppTemplate --> CppMake
    YAMLCppTemplate --> CppVarMake
    YAMLCppTemplate --> CppCallbacks
    YAMLCppTemplate --> CppLink
    YAMLCppTemplate --> CppPackages
```

**Sources:** [grc/core/blocks/_build.py:57-75](), [grc/core/blocks/_templates.py](), [grc/core/schema_checker/block.py:32-48]()

### MakoTemplates Class

The `MakoTemplates` class stores and renders template strings for both Python and C++ code generation.

| Template Field | Purpose | Example |
|----------------|---------|---------|
| `imports` | Python import statements | `from gnuradio import blocks` |
| `make` | Block instantiation code | `blocks.wavfile_source(${file}, ${repeat})` |
| `var_make` | Variable initialization | `self.${id} = ${id} = ${value}` |
| `callbacks` | Parameter update callbacks | `self.set_${id}(${value})` |
| `includes` (C++) | Header file includes | `#include <gnuradio/blocks/wavfile_source.h>` |
| `declarations` (C++) | Class member declarations | `blocks::wavfile_source::sptr ${id};` |
| `link` (C++) | Libraries to link | `gnuradio-blocks` |
| `packages` (C++) | CMake find_package calls | `Gnuradio-runtime` |

**Sources:** [grc/core/blocks/_build.py:57-75](), [grc/blocks/variable.block.yml:12-20](), [gr-blocks/grc/blocks_wavfile_source.block.yml:29-38]()

## Block Template Definition

Block templates are defined in YAML files using Mako syntax. Template variables reference block parameters using `${}` syntax, which is replaced during code generation.

### Variable Block Example

```yaml
templates:
    var_make: self.${id} = ${id} = ${value}
    callbacks:
    - self.set_${id}(${value})

cpp_templates:
    var_make: ${id} = ${value};
    callbacks:
    - this->set_${id}(${value})
```

When a variable block has `id='samp_rate'` and `value='32000'`, the rendered output becomes:

**Python:**
```python
self.samp_rate = samp_rate = 32000
```

**C++:**
```cpp
samp_rate = 32000;
```

**Sources:** [grc/blocks/variable.block.yml:12-20]()

### Block with Multiple Templates

Complex blocks define templates for imports, instantiation, and callbacks:

```yaml
templates:
    imports: from gnuradio import blocks
    make: blocks.wavfile_source(${file}, ${repeat})
    
cpp_templates:
    includes: ['#include <gnuradio/blocks/wavfile_source.h>']
    declarations: 'blocks::wavfile_source::sptr ${id};'
    make: |-
      this->${id} = blocks::wavfile_source::make(${file}, ${repeat});
```

**Sources:** [gr-blocks/grc/blocks_wavfile_source.block.yml:29-38](), [grc/blocks/variable_function_probe.block.yml:29-52]()

## Code Generation Process

```mermaid
sequenceDiagram
    participant User
    participant GRC_GUI as "GRC GUI"
    participant FlowGraph as "FlowGraph"
    participant Generator as "Generator"
    participant Block as "Block"
    participant Param as "Param"
    participant Mako as "Mako Engine"
    participant FileSystem as "File System"
    
    User->>GRC_GUI: Generate (F5)
    GRC_GUI->>FlowGraph: validate()
    FlowGraph->>Block: rewrite() all blocks
    Block->>Param: evaluate() all params
    
    GRC_GUI->>Generator: generate_code()
    Generator->>FlowGraph: get_enabled_blocks()
    
    loop For each block
        Generator->>Block: templates.render('imports')
        Block->>Param: get_value() for substitution
        Block->>Mako: render template with params
        Mako-->>Block: rendered code string
        Block-->>Generator: imports string
        
        Generator->>Block: templates.render('make')
        Block->>Mako: render with namespace
        Mako-->>Block: instantiation code
        Block-->>Generator: make string
        
        Generator->>Block: templates.render('callbacks')
        Block->>Mako: render callback list
        Mako-->>Block: callback strings
        Block-->>Generator: callbacks list
    end
    
    Generator->>Generator: assemble_complete_file()
    Generator->>FileSystem: write .py or .cpp file
    FileSystem-->>User: Generated code
```

**Sources:** [grc/core/blocks/block.py:108-150](), [grc/core/params/param.py:187-289](), [grc/core/generator/FlowGraphProxy.py]()

### Generation Workflow

The code generation process follows these steps:

1. **Validation Phase**: All blocks and parameters are validated through the `rewrite()` and `validate()` methods
2. **Evaluation Phase**: Parameter expressions are evaluated to concrete values
3. **Template Rendering Phase**: Each block's templates are rendered with parameter values
4. **Assembly Phase**: Rendered code sections are assembled into a complete file
5. **Output Phase**: The complete file is written to disk

**Sources:** [grc/core/blocks/block.py:108-150]()

## Parameter Substitution

Template rendering uses the block's namespace to substitute parameter values into template strings. The namespace is built from evaluated parameters.

### Namespace Construction

```mermaid
graph LR
    Block["Block Instance"] --> Params["params dict"]
    Params --> Evaluate["evaluate() each param"]
    Evaluate --> Namespace["block_namespace dict"]
    Namespace --> Templates["template rendering"]
    Templates --> Code["Generated Code"]
    
    style Block fill:#f9f9f9
    style Namespace fill:#f9f9f9
    style Code fill:#f9f9f9
```

The `Block` class builds its namespace by evaluating all parameters and storing them in `block_namespace`:

```python
# From block.py
@property
def namespace(self):
    # update block namespace
    self.block_namespace.update({key: param.get_evaluated() for key, param in self.params.items()})
    return self.block_namespace
```

**Sources:** [grc/core/blocks/block.py:633-637]()

### Template Rendering Methods

The `Block` class provides methods to render specific template sections:

| Method | Template | Return Type |
|--------|----------|-------------|
| `get_var_make()` | `templates.var_make` | String |
| `get_cpp_var_make()` | `cpp_templates.var_make` | String |
| `get_var_value()` | `templates.var_value` | String |
| `get_callbacks()` | `templates.callbacks` | List[String] |
| `get_cpp_callbacks()` | `cpp_templates.callbacks` | List[String] |

**Sources:** [grc/core/blocks/block.py:393-430]()

## Python Code Generation

Python code generation produces a top-level script that imports GNU Radio modules, defines a top_block class, instantiates blocks, and connects them.

### Python Template Structure

```mermaid
graph TB
    subgraph "Generated Python File"
        Imports["Import Statements<br/>from templates.imports"]
        ClassDef["class top_block(gr.top_block):<br/>FlowGraph class definition"]
        Init["__init__ method"]
        Variables["Variable Initialization<br/>templates.var_make"]
        Blocks["Block Instantiation<br/>templates.make"]
        Connections["Block Connections<br/>self.connect()"]
        Callbacks["Callback Methods<br/>set_* methods"]
        Main["if __name__ == '__main__':<br/>main() function"]
    end
    
    Imports --> ClassDef
    ClassDef --> Init
    Init --> Variables
    Variables --> Blocks
    Blocks --> Connections
    ClassDef --> Callbacks
    Main --> ClassDef
```

**Sources:** [grc/core/generator/FlowGraphProxy.py]()

### Variable Block Generation

Variable blocks use `var_make` to initialize values and `callbacks` to define setter methods:

```yaml
# From variable.block.yml
templates:
    var_make: self.${id} = ${id} = ${value}
    callbacks:
    - self.set_${id}(${value})
```

Generates:
```python
# In __init__:
self.samp_rate = samp_rate = 32000

# Callback method:
def set_samp_rate(self, samp_rate):
    self.samp_rate = samp_rate
    # Update dependent blocks
```

**Sources:** [grc/blocks/variable.block.yml:12-15]()

### Connection Generation

Connections between blocks are generated based on domain templates. Stream connections use `self.connect()` while message connections use `self.msg_connect()`:

**Stream Domain:**
```yaml
templates:
-   type: [stream, stream]
    connect: self.connect(${ make_port_sig(source) }, ${ make_port_sig(sink) })
```

**Message Domain:**
```yaml
templates:
-   type: [message, message]
    connect: self.msg_connect(${ make_port_sig(source) }, ${ make_port_sig(sink) })
```

**Sources:** [grc/blocks/stream.domain.yml:8-11](), [grc/blocks/message.domain.yml:8-11]()

## C++ Code Generation

C++ code generation produces header and implementation files for a hierarchical block that can be compiled and linked against GNU Radio libraries.

### C++ Template Components

```mermaid
graph TB
    subgraph "Generated C++ Files"
        Header["Header File .h"]
        Impl["Implementation File .cpp"]
    end
    
    subgraph "Header Contents"
        HeaderIncludes["#include directives<br/>cpp_templates.includes"]
        ClassDecl["class declaration<br/>inherits gr::hier_block2"]
        MemberDecl["Member declarations<br/>cpp_templates.declarations"]
        Methods["Method declarations"]
    end
    
    subgraph "Implementation Contents"
        ImplIncludes["#include directives"]
        Constructor["Constructor<br/>cpp_templates.make"]
        VarInit["Variable initialization<br/>cpp_templates.var_make"]
        Connections["Block connections<br/>cpp_connect"]
        Setters["Setter methods<br/>cpp_templates.callbacks"]
    end
    
    Header --> HeaderIncludes
    Header --> ClassDecl
    ClassDecl --> MemberDecl
    ClassDecl --> Methods
    
    Impl --> ImplIncludes
    Impl --> Constructor
    Constructor --> VarInit
    Constructor --> Connections
    Impl --> Setters
```

**Sources:** [grc/core/blocks/_build.py:65-75](), [gr-blocks/grc/blocks_wavfile_source.block.yml:34-38]()

### C++ Variable Type Determination

For C++ generation, the system must determine the type of variable expressions. The `format_expr()` method analyzes Python values and determines equivalent C++ types:

```python
# From block.py
def format_expr(self, py_type):
    value = self.params['value'].value
    
    # Determine the lvalue type
    def get_type(element: str, vtype: typing.Optional[type] = None) -> str:
        evaluated = ast.literal_eval(element)
        simple_types = {
            int: "long", 
            float: "double", 
            bool: "bool", 
            complex: "gr_complex", 
            str: "std::string"
        }
        if vtype in simple_types:
            return simple_types[vtype]
        elif vtype == list:
            return f"std::vector<{get_type(str(evaluated[0]), type(evaluated[0]))}>"
        # ...
```

| Python Type | C++ Type |
|-------------|----------|
| `int` | `long` |
| `float` | `double` |
| `bool` | `bool` |
| `complex` | `gr_complex` |
| `str` | `std::string` |
| `list` | `std::vector<T>` |
| `dict` | `std::map<K,V>` |

**Sources:** [grc/core/blocks/block.py:432-543]()

### C++ Connection Generation

C++ connections use the hier_block2 API:

```yaml
# From stream.domain.yml
templates:
-   type: [stream, stream]
    cpp_connect: hier_block2::connect(${ make_port_sig(source) }, ${ make_port_sig(sink) })
```

Generates:
```cpp
hier_block2::connect(self(), 0, vsrc, 0);
hier_block2::connect(vsrc, 0, throttle, 0);
```

**Sources:** [grc/blocks/stream.domain.yml:11]()

## Hierarchical Block Generation

Hierarchical blocks are flowgraphs that can be used as blocks in other flowgraphs. The generation system handles pad sources and pad sinks specially to create input and output ports.

### Pad Port Handling

```mermaid
graph TB
    subgraph "Hierarchical Flowgraph"
        PadSource["Pad Source Blocks<br/>Define inputs"]
        InternalBlocks["Internal Blocks"]
        PadSink["Pad Sink Blocks<br/>Define outputs"]
    end
    
    subgraph "FlowGraphProxy Methods"
        GetPadSources["get_pad_sources()<br/>Returns sorted pad_source blocks"]
        GetPadSinks["get_pad_sinks()<br/>Returns sorted pad_sink blocks"]
        GetHierIO["get_hier_block_io(direction)<br/>Builds port signatures"]
    end
    
    subgraph "Generated Hier Block"
        InputPorts["Input Ports<br/>Stream/Message"]
        HierBlock["gr.hier_block2<br/>Container"]
        OutputPorts["Output Ports<br/>Stream/Message"]
    end
    
    PadSource --> GetPadSources
    PadSink --> GetPadSinks
    GetPadSources --> GetHierIO
    GetPadSinks --> GetHierIO
    GetHierIO --> InputPorts
    GetHierIO --> OutputPorts
    InputPorts --> HierBlock
    OutputPorts --> HierBlock
```

The `FlowGraphProxy` class provides methods to extract port information from pad blocks:

```python
# From FlowGraphProxy.py
def get_hier_block_io(self, direction):
    pads = self.get_pad_sources() if direction in ('sink', 'in') else \
        self.get_pad_sinks() if direction in ('source', 'out') else []
    ports = []
    for pad in pads:
        type_param = pad.params['type']
        master = {
            'label': str(pad.params['label'].get_evaluated()),
            'type': str(pad.params['type'].get_evaluated()),
            'vlen': str(pad.params['vlen'].get_value()),
            'size': type_param.options.attributes[type_param.get_value()]['size'],
            'optional': bool(pad.params['optional'].get_evaluated()),
        }
        # Handle num_streams for multiple ports
```

**Sources:** [grc/core/generator/FlowGraphProxy.py:44-75]()

## Embedded Python Blocks

Embedded Python blocks (epy_block) use a special code generation pattern where the block's Python source code is written to a separate module file and imported.

### EPyBlock Template Generation

The `EPyBlock.rewrite()` method dynamically generates templates based on the introspected Python class:

```python
# From embedded_python.py
def rewrite(self):
    src = param_src.get_value()
    blk_io = utils.epy_block_io.extract(src)
    
    self.module_name = "{}_{}".format(
        self.parent_flowgraph.get_option("id"), self.name)
    
    self.templates['imports'] = 'import {} as {}  # embedded python block'.format(
        self.module_name, self.name)
    
    self.templates['make'] = '{mod}.{cls}({args})'.format(
        mod=self.name,
        cls=blk_io.cls,
        args=', '.join('{0}=${{ {0} }}'.format(key) for key, _ in blk_io.params))
    
    self.templates['callbacks'] = [
        '{0} = ${{ {0} }}'.format(attr) for attr in blk_io.callbacks
    ]
```

This generates:
1. A separate `.py` file with the block's source code
2. An import statement: `import flowgraph_id_blockname as blockname`
3. An instantiation: `blockname.blk(param1=value1, param2=value2)`
4. Callbacks for parameters with matching attributes

**Sources:** [grc/core/blocks/embedded_python.py:93-140]()

## Advanced Template Features

### Conditional Template Sections

Templates can include Python code for conditional generation:

```yaml
templates:
    make: |+
        def _${id}_probe():
          <% obj = 'self' + ('.' + block_id if block_id else '') %>
          val = ${obj}.${function_name}(${function_args})
```

The `<% %>` syntax executes Python code during template rendering, while `${ }` substitutes values.

**Sources:** [grc/blocks/variable_function_probe.block.yml:34-50]()

### Multi-line Templates

YAML multi-line strings with `|` or `|-` syntax preserve formatting:

```yaml
cpp_templates:
    make: |-
      this->${id} = blocks::wavfile_source::make(
        ${file}${'.c_str()' if str(file)[0] != "'" else ''}, 
        ${repeat});
```

**Sources:** [gr-blocks/grc/blocks_wavfile_source.block.yml:36-37]()

### Code Snippets

The snippet block allows direct code insertion into specific sections of the generated flowgraph:

```yaml
parameters:
-   id: section
    options: ['main_after_init', 'main_after_start', 'main_after_stop', 'init_before_blocks']
-   id: code
    dtype: _multiline

templates:
    var_make: ${code}
```

Snippets are organized by section and priority, allowing precise control over code placement.

**Sources:** [grc/blocks/snippet.block.yml:6-21](), [gr-blocks/examples/py_snippets_demo.grc:101-249]()

## Summary

The Code Generation System translates GRC's visual flowgraph representation into executable source code through a template-based approach:

1. **Templates** are defined in block YAML files using Mako syntax
2. **Parameters** are evaluated and stored in a namespace dictionary
3. **Mako rendering** substitutes parameter values into template strings
4. **Assembly** combines rendered sections (imports, variables, blocks, connections) into complete files
5. **Output** produces Python or C++ files ready for execution or compilation

This system enables GRC to generate both high-level Python scripts and compiled C++ hierarchical blocks from the same visual flowgraph representation, providing flexibility for different deployment scenarios.

**Sources:** [grc/core/blocks/block.py](), [grc/core/blocks/_build.py](), [grc/core/generator/FlowGraphProxy.py](), [grc/core/params/param.py](), [grc/blocks/variable.block.yml](), [grc/blocks/stream.domain.yml](), [grc/blocks/message.domain.yml]()

---

# Page: Signal Processing Modules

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

# Page: gr-blocks Library

# gr-blocks Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-blocks/lib/CMakeLists.txt](gr-blocks/lib/CMakeLists.txt)
- [gr-blocks/lib/uchar_array_to_float.cc](gr-blocks/lib/uchar_array_to_float.cc)
- [gr-blocks/lib/uchar_array_to_float.h](gr-blocks/lib/uchar_array_to_float.h)
- [gr-blocks/lib/uchar_to_float_impl.cc](gr-blocks/lib/uchar_to_float_impl.cc)
- [gr-blocks/lib/uchar_to_float_impl.h](gr-blocks/lib/uchar_to_float_impl.h)
- [gr-blocks/lib/vector_to_stream_impl.cc](gr-blocks/lib/vector_to_stream_impl.cc)
- [gr-blocks/lib/vector_to_stream_impl.h](gr-blocks/lib/vector_to_stream_impl.h)
- [gr-blocks/lib/vector_to_streams_impl.cc](gr-blocks/lib/vector_to_streams_impl.cc)
- [gr-blocks/lib/vector_to_streams_impl.h](gr-blocks/lib/vector_to_streams_impl.h)

</details>



The `gr-blocks` library is GNU Radio's fundamental signal processing library, providing over 150 basic building blocks for constructing flowgraphs. It contains essential operations including type conversions, mathematical operations, stream manipulations, file I/O, and debugging utilities. This library serves as the foundation upon which more specialized signal processing modules (such as gr-filter, gr-digital, and gr-analog) are built.

For runtime execution details and block base classes, see [GNU Radio Runtime](#2). For hardware-specific blocks, see [Hardware Integration](#5). For visualization blocks, see [Visualization Components](#6).

## Library Structure and Build System

The gr-blocks library is organized as a CMake-based C++ library with Python bindings. The build process produces a shared library `libgnuradio-blocks.so` that links against the GNU Radio runtime and Volk for SIMD optimizations.

### Build Configuration

The library's CMake configuration is defined in [gr-blocks/lib/CMakeLists.txt:1-239](), which manages approximately 168 source files organized into functional categories:

```mermaid
graph TB
    CMakeRoot["CMakeLists.txt<br/>gr-blocks/lib/"]
    
    subgraph "Source Organization"
        MathOps["Mathematical Operations<br/>add_blk_impl.cc<br/>multiply_impl.cc<br/>divide_impl.cc<br/>sub_impl.cc"]
        TypeConv["Type Conversions<br/>char_to_float_impl.cc<br/>float_to_complex_impl.cc<br/>complex_to_real_impl.cc<br/>uchar_to_float_impl.cc"]
        StreamOps["Stream Operations<br/>vector_to_stream_impl.cc<br/>stream_to_vector_impl.cc<br/>interleave_impl.cc<br/>deinterleave_impl.cc"]
        FileIO["File I/O<br/>file_source_impl.cc<br/>file_sink_impl.cc<br/>wavfile_source_impl.cc<br/>wavfile_sink_impl.cc"]
        Debug["Debug & Test<br/>message_debug_impl.cc<br/>tag_debug_impl.cc<br/>probe_signal_impl.cc<br/>annotator_1to1_impl.cc"]
    end
    
    subgraph "Build Artifacts"
        Library["libgnuradio-blocks.so<br/>Shared Library"]
        Headers["include/gnuradio/blocks/<br/>Public Headers"]
        PythonBindings["Python Bindings<br/>pybind11 Wrappers"]
    end
    
    subgraph "Dependencies"
        Runtime["gnuradio-runtime<br/>Block Base Classes"]
        Volk["Volk<br/>SIMD Kernels"]
        Sndfile["sndfile (optional)<br/>Audio File Support"]
    end
    
    CMakeRoot --> MathOps
    CMakeRoot --> TypeConv
    CMakeRoot --> StreamOps
    CMakeRoot --> FileIO
    CMakeRoot --> Debug
    
    MathOps --> Library
    TypeConv --> Library
    StreamOps --> Library
    FileIO --> Library
    Debug --> Library
    
    Library --> Runtime
    Library --> Volk
    Library --> Sndfile
    
    Library --> Headers
    Library --> PythonBindings
```

**Sources**: [gr-blocks/lib/CMakeLists.txt:23-168](), [gr-blocks/lib/CMakeLists.txt:174-180]()

### Build Dependencies

The library requires the following dependencies as configured in [gr-blocks/lib/CMakeLists.txt:176-180]():

| Dependency | Purpose | Linking |
|------------|---------|---------|
| `gnuradio-runtime` | Block base classes, buffer system, scheduler | Public |
| `Volk::volk` | SIMD-optimized kernels for performance | Public |
| `sndfile::sndfile` | WAV file reading/writing support | Private (optional) |

The library also checks for platform-specific headers like `io.h` for compatibility [gr-blocks/lib/CMakeLists.txt:11-12]() and enables Opus format support when libsndfile ≥1.0.29 is detected [gr-blocks/lib/CMakeLists.txt:14-18]().

**Sources**: [gr-blocks/lib/CMakeLists.txt:11-18](), [gr-blocks/lib/CMakeLists.txt:174-180]()

## Block Categories

The gr-blocks library contains blocks organized into functional categories. Each block follows the implementation pattern of having a public interface class and a private `_impl` class that contains the actual processing logic.

### Block Category Taxonomy

```mermaid
graph TB
    GRBlocks["gr-blocks Library<br/>~150 Blocks"]
    
    subgraph "Type Conversion Blocks"
        ComplexConv["Complex Type Conversions<br/>complex_to_float<br/>complex_to_real<br/>complex_to_imag<br/>complex_to_mag<br/>complex_to_arg"]
        SimpleConv["Simple Type Conversions<br/>char_to_float<br/>float_to_char<br/>float_to_int<br/>int_to_float<br/>uchar_to_float"]
        InterleavedConv["Interleaved Conversions<br/>complex_to_interleaved_short<br/>interleaved_short_to_complex<br/>interleaved_char_to_complex"]
    end
    
    subgraph "Mathematical Operations"
        Arithmetic["Arithmetic Blocks<br/>add_blk<br/>multiply<br/>divide<br/>sub"]
        Const["Constant Operations<br/>add_const_bb/ss/ii/ff/cc<br/>multiply_const<br/>multiply_const_v"]
        Advanced["Advanced Math<br/>conjugate_cc<br/>nlog10_ff<br/>transcendental<br/>exponentiate_const_cci"]
    end
    
    subgraph "Stream Manipulation"
        VectorStream["Vector/Stream Conversion<br/>vector_to_stream<br/>stream_to_vector<br/>vector_to_streams<br/>streams_to_vector"]
        StreamRouting["Stream Routing<br/>stream_mux<br/>stream_demux<br/>interleave<br/>deinterleave"]
        StreamControl["Stream Control<br/>throttle<br/>delay<br/>head<br/>skiphead<br/>keep_one_in_n"]
    end
    
    subgraph "File I/O"
        BasicIO["Basic File I/O<br/>file_source<br/>file_sink<br/>file_descriptor_source<br/>file_descriptor_sink"]
        AudioIO["Audio File I/O<br/>wavfile_source<br/>wavfile_sink"]
        MetaIO["Metadata File I/O<br/>file_meta_source<br/>file_meta_sink"]
        TaggedIO["Tagged Stream I/O<br/>tagged_file_sink"]
    end
    
    subgraph "Signal Processing"
        Filters["Basic Filters<br/>moving_average<br/>integrate<br/>rms_cf/ff"]
        Detection["Detection<br/>peak_detector<br/>peak_detector2_fb<br/>plateau_detector_fb<br/>threshold_ff"]
        Generation["Signal Generation<br/>vco_f<br/>vco_c<br/>lfsr_32k_source_s"]
    end
    
    subgraph "Stream Tags & Metadata"
        TagManip["Tag Manipulation<br/>tag_gate<br/>tag_share<br/>burst_tagger<br/>tags_strobe"]
        TaggedStream["Tagged Stream Ops<br/>stream_to_tagged_stream<br/>tagged_stream_mux<br/>tagged_stream_align"]
        TagDebug["Tag Debugging<br/>tag_debug<br/>annotator_1to1<br/>annotator_alltoall"]
    end
    
    subgraph "Testing & Debug"
        Debug["Debug Blocks<br/>message_debug<br/>null_source<br/>null_sink<br/>nop"]
        Probes["Probe Blocks<br/>probe_signal<br/>probe_rate<br/>vector_sink<br/>vector_source"]
    end
    
    subgraph "Bit Operations"
        Bitwise["Bitwise Logic<br/>and_blk<br/>or_blk<br/>xor_blk<br/>not_blk"]
        Packing["Bit Packing<br/>pack_k_bits_bb<br/>unpack_k_bits_bb<br/>packed_to_unpacked<br/>unpacked_to_packed"]
    end
    
    GRBlocks --> ComplexConv
    GRBlocks --> SimpleConv
    GRBlocks --> InterleavedConv
    GRBlocks --> Arithmetic
    GRBlocks --> Const
    GRBlocks --> Advanced
    GRBlocks --> VectorStream
    GRBlocks --> StreamRouting
    GRBlocks --> StreamControl
    GRBlocks --> BasicIO
    GRBlocks --> AudioIO
    GRBlocks --> MetaIO
    GRBlocks --> TaggedIO
    GRBlocks --> Filters
    GRBlocks --> Detection
    GRBlocks --> Generation
    GRBlocks --> TagManip
    GRBlocks --> TaggedStream
    GRBlocks --> TagDebug
    GRBlocks --> Debug
    GRBlocks --> Probes
    GRBlocks --> Bitwise
    GRBlocks --> Packing
```

**Sources**: [gr-blocks/lib/CMakeLists.txt:23-168]()

## Block Implementation Pattern

All blocks in gr-blocks follow a consistent implementation pattern that separates the public interface from the private implementation. This pattern is demonstrated by examining representative blocks.

### Implementation Class Structure

```mermaid
graph TB
    subgraph "Public Interface"
        PublicHeader["Public Header<br/>include/gnuradio/blocks/block.h<br/>Abstract base class"]
        Factory["Factory Function<br/>block::make()"]
    end
    
    subgraph "Private Implementation"
        ImplHeader["Implementation Header<br/>lib/block_impl.h<br/>Concrete class"]
        ImplSource["Implementation Source<br/>lib/block_impl.cc<br/>work() function"]
    end
    
    subgraph "Block Base Classes"
        SyncBlock["sync_block<br/>1:1 ratio"]
        SyncInterp["sync_interpolator<br/>1:N ratio"]
        SyncDecim["sync_decimation<br/>N:1 ratio"]
        GeneralBlock["block<br/>general N:M ratio"]
    end
    
    subgraph "Key Methods"
        Work["work()<br/>Process data"]
        IOSig["io_signature<br/>Define ports"]
        Constructor["Constructor<br/>Initialize state"]
    end
    
    PublicHeader --> Factory
    Factory --> ImplHeader
    ImplHeader --> ImplSource
    
    ImplHeader --> SyncBlock
    ImplHeader --> SyncInterp
    ImplHeader --> SyncDecim
    ImplHeader --> GeneralBlock
    
    ImplSource --> Work
    ImplSource --> IOSig
    ImplSource --> Constructor
```

**Sources**: [gr-blocks/lib/uchar_to_float_impl.h:1-34](), [gr-blocks/lib/uchar_to_float_impl.cc:1-48](), [gr-blocks/lib/vector_to_stream_impl.h:1-33](), [gr-blocks/lib/vector_to_stream_impl.cc:1-50]()

### Example: Type Conversion Block

The `uchar_to_float` block demonstrates the basic implementation pattern for a type conversion block:

**Header File Structure** [gr-blocks/lib/uchar_to_float_impl.h:12-34]():
```cpp
class BLOCKS_API uchar_to_float_impl : public uchar_to_float
{
public:
    uchar_to_float_impl();
    
    int work(int noutput_items,
             gr_vector_const_void_star& input_items,
             gr_vector_void_star& output_items) override;
};
```

**Implementation Details**:

1. **Factory Function** [gr-blocks/lib/uchar_to_float_impl.cc:22-25]():
   - Uses `gnuradio::make_block_sptr<>` to create shared pointers
   - Returns the public interface type (`uchar_to_float::sptr`)

2. **Constructor** [gr-blocks/lib/uchar_to_float_impl.cc:27-32]():
   - Inherits from `sync_block` for 1:1 input/output ratio
   - Defines I/O signatures: 1 input of `unsigned char`, 1 output of `float`

3. **Work Function** [gr-blocks/lib/uchar_to_float_impl.cc:34-44]():
   - Casts input/output buffers to appropriate types
   - Calls helper function `uchar_array_to_float()` for conversion
   - Returns number of items processed

**Sources**: [gr-blocks/lib/uchar_to_float_impl.h:1-34](), [gr-blocks/lib/uchar_to_float_impl.cc:1-48](), [gr-blocks/lib/uchar_array_to_float.cc:1-28]()

### Example: Stream Manipulation Block

The `vector_to_stream` block demonstrates a more complex pattern using `sync_interpolator`:

```mermaid
graph LR
    Input["Input Port<br/>Vector of N items<br/>itemsize × N"]
    VectorToStream["vector_to_stream_impl<br/>sync_interpolator<br/>interpolation=N"]
    Output["Output Port<br/>Stream of items<br/>itemsize"]
    
    Input --> VectorToStream
    VectorToStream --> Output
    
    subgraph "Work Function"
        GetSize["Get block_size<br/>from output signature"]
        Memcpy["memcpy(out, in,<br/>noutput_items × block_size)"]
        Return["return noutput_items"]
        
        GetSize --> Memcpy
        Memcpy --> Return
    end
```

**Key Implementation Details** [gr-blocks/lib/vector_to_stream_impl.cc:26-32]():

- Inherits from `sync_interpolator` with interpolation factor = `nitems_per_block`
- Input signature: 1 port with `itemsize * nitems_per_block` bytes per item
- Output signature: 1 port with `itemsize` bytes per item
- The `work()` function [gr-blocks/lib/vector_to_stream_impl.cc:34-46]() performs a single `memcpy()` since the interpolator automatically handles the rate change

**Sources**: [gr-blocks/lib/vector_to_stream_impl.h:1-33](), [gr-blocks/lib/vector_to_stream_impl.cc:1-50]()

### Example: Multi-Stream Block

The `vector_to_streams` block shows a different pattern for splitting data to multiple output streams:

```mermaid
graph LR
    Input["Input Port<br/>Vector of N items<br/>itemsize × nstreams"]
    VectorToStreams["vector_to_streams_impl<br/>sync_block<br/>1 input → N outputs"]
    Output1["Output Port 0<br/>itemsize"]
    Output2["Output Port 1<br/>itemsize"]
    OutputN["Output Port N-1<br/>itemsize"]
    
    Input --> VectorToStreams
    VectorToStreams --> Output1
    VectorToStreams --> Output2
    VectorToStreams --> OutputN
    
    subgraph "Work Function Loop"
        OuterLoop["for i in noutput_items"]
        InnerLoop["for j in nstreams"]
        CopyItem["memcpy(outv[j], in,<br/>itemsize)"]
        Advance["advance pointers"]
        
        OuterLoop --> InnerLoop
        InnerLoop --> CopyItem
        CopyItem --> Advance
    end
```

**Implementation** [gr-blocks/lib/vector_to_streams_impl.cc:34-53]():

- Uses `sync_block` for 1:1 rate (each vector input produces one item per output)
- Input signature: 1 port with `nstreams * itemsize`
- Output signature: `nstreams` ports with `itemsize` each
- Work function uses nested loops to deinterleave data from input to outputs

**Sources**: [gr-blocks/lib/vector_to_streams_impl.h:1-33](), [gr-blocks/lib/vector_to_streams_impl.cc:1-56]()

## Type Conversion Optimization

Many type conversion blocks use optimized helper functions for performance. The `uchar_array_to_float()` function demonstrates this pattern:

**Optimization Strategy** [gr-blocks/lib/uchar_array_to_float.cc:13-27]():

```cpp
void uchar_array_to_float(const unsigned char* in, float* out, int nsamples)
{
    // Process 4 samples at a time for better instruction pipelining
    while (nsamples >= 4) {
        out[0] = in[0];
        out[1] = in[1];
        out[2] = in[2];
        out[3] = in[3];
        out += 4;
        in += 4;
        nsamples -= 4;
    }
    
    // Handle remaining samples
    while (nsamples-- > 0)
        *out++ = *in++;
}
```

This pattern:
- Unrolls the loop by processing 4 samples at a time
- Allows compiler to optimize with instruction-level parallelism
- Handles remainder samples separately
- Is used by blocks like `uchar_to_float_impl`, `float_array_to_int`, `float_array_to_uchar`

**Sources**: [gr-blocks/lib/uchar_array_to_float.h:1-23](), [gr-blocks/lib/uchar_array_to_float.cc:1-28]()

## Testing Infrastructure

The library includes comprehensive C++ unit tests configured in [gr-blocks/lib/CMakeLists.txt:215-238]():

```mermaid
graph TB
    TestConfig["Test Configuration<br/>ENABLE_TESTING"]
    
    subgraph "Test Files"
        BlockTags["qa_block_tags.cc<br/>Tag system tests"]
        GRBlock["qa_gr_block.cc<br/>Basic block tests"]
        Flowgraph["qa_gr_flowgraph.cc<br/>Flowgraph tests"]
        HierBlock["qa_gr_hier_block2.cc<br/>qa_gr_hier_block2_derived.cc<br/>Hierarchical block tests"]
        TopBlock["qa_gr_top_block.cc<br/>Top block tests"]
        Rotator["qa_rotator.cc<br/>Rotator tests"]
        MsgHandler["qa_set_msg_handler.cc<br/>Message handler tests"]
    end
    
    subgraph "Test Execution"
        CTest["CTest Framework<br/>gr_add_cpp_test()"]
        Timeout["30 second timeout<br/>per test"]
    end
    
    TestConfig --> BlockTags
    TestConfig --> GRBlock
    TestConfig --> Flowgraph
    TestConfig --> HierBlock
    TestConfig --> TopBlock
    TestConfig --> Rotator
    TestConfig --> MsgHandler
    
    BlockTags --> CTest
    GRBlock --> CTest
    Flowgraph --> CTest
    HierBlock --> CTest
    TopBlock --> CTest
    Rotator --> CTest
    MsgHandler --> CTest
    
    CTest --> Timeout
```

Each test is compiled and linked against `gnuradio-blocks` [gr-blocks/lib/CMakeLists.txt:229]() and executed with a 30-second timeout [gr-blocks/lib/CMakeLists.txt:234]() on native builds.

**Sources**: [gr-blocks/lib/CMakeLists.txt:215-238]()

## Block Source Code Organization

The complete list of block implementation files is defined in [gr-blocks/lib/CMakeLists.txt:23-168]() as the `BLOCKS_SOURCES` variable. This table categorizes the blocks by functionality:

| Category | Block Count | Example Files |
|----------|-------------|---------------|
| Mathematical Operations | ~20 | `add_blk_impl.cc`, `multiply_impl.cc`, `divide_impl.cc`, `abs_blk_impl.cc` |
| Type Conversions | ~25 | `complex_to_float_impl.cc`, `float_to_int_impl.cc`, `char_to_float_impl.cc` |
| Stream Manipulation | ~30 | `interleave_impl.cc`, `deinterleave_impl.cc`, `stream_mux_impl.cc`, `delay_impl.cc` |
| File I/O | ~10 | `file_source_impl.cc`, `file_sink_impl.cc`, `file_meta_source_impl.cc` |
| Signal Processing | ~20 | `moving_average_impl.cc`, `integrate_impl.cc`, `peak_detector_impl.cc` |
| Bitwise & Packing | ~15 | `pack_k_bits_bb_impl.cc`, `and_blk_impl.cc`, `xor_blk_impl.cc` |
| Tagged Streams | ~15 | `tagged_stream_mux_impl.cc`, `stream_to_tagged_stream_impl.cc`, `burst_tagger_impl.cc` |
| Debug & Test | ~15 | `message_debug_impl.cc`, `tag_debug_impl.cc`, `probe_signal_impl.cc` |
| Vector Operations | ~10 | `vector_source_impl.cc`, `vector_sink_impl.cc`, `vector_map_impl.cc` |
| Other | ~20 | `throttle_impl.cc`, `copy_impl.cc`, `selector_impl.cc`, `rotator_cc_impl.cc` |

**Sources**: [gr-blocks/lib/CMakeLists.txt:23-168]()

## Platform-Specific Configuration

The build system includes several platform-specific configurations:

**File Offset Support** [gr-blocks/lib/CMakeLists.txt:186-188]():
- `file_source_impl.cc` is compiled with `-D_FILE_OFFSET_BITS=64` for large file support
- Skips precompiled headers for this file

**Windows Support** [gr-blocks/lib/CMakeLists.txt:199-206]():
- MSVC builds include a resource file `gnuradio-blocks.rc`
- Version information is extracted via `GrVersion.cmake`

**Optional Features** [gr-blocks/lib/CMakeLists.txt:190-196]():
- ControlPort probe blocks are conditionally compiled when `ENABLE_GR_CTRLPORT` is set
- Adds ctrlport probe implementations for various data types (complex, float, short, int, byte)

**Sources**: [gr-blocks/lib/CMakeLists.txt:186-206]()

## Integration with GNU Radio Runtime

The gr-blocks library depends fundamentally on the GNU Radio runtime for its block infrastructure. Each block implementation:

1. Inherits from runtime base classes (`sync_block`, `sync_interpolator`, `sync_decimation`, or `block`)
2. Uses runtime types like `io_signature`, `gr_vector_const_void_star`, `gr_vector_void_star`
3. Implements the `work()` method called by the runtime scheduler
4. Links against `gnuradio-runtime` [gr-blocks/lib/CMakeLists.txt:176]()

For detailed information about these base classes and the runtime execution model, see [Block Framework](#2.1) and [Scheduling and Execution](#2.3).

**Sources**: [gr-blocks/lib/CMakeLists.txt:176]()

---

# Page: Hardware Integration

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnuradio-runtime/python/gnuradio/CMakeLists.txt](gnuradio-runtime/python/gnuradio/CMakeLists.txt)
- [gr-digital/docs/packet_comms.dox](gr-digital/docs/packet_comms.dox)
- [gr-fec/docs/fec.dox](gr-fec/docs/fec.dox)
- [gr-filter/docs/filter.dox](gr-filter/docs/filter.dox)
- [gr-trellis/docs/test_viterbi_equalization1.py.xml](gr-trellis/docs/test_viterbi_equalization1.py.xml)
- [gr-uhd/apps/CMakeLists.txt](gr-uhd/apps/CMakeLists.txt)
- [gr-uhd/apps/msgq_runner.py](gr-uhd/apps/msgq_runner.py)
- [gr-uhd/apps/uhd_app.py](gr-uhd/apps/uhd_app.py)
- [gr-uhd/apps/uhd_fft](gr-uhd/apps/uhd_fft)
- [gr-uhd/apps/uhd_rx_cfile](gr-uhd/apps/uhd_rx_cfile)
- [gr-uhd/apps/uhd_rx_nogui](gr-uhd/apps/uhd_rx_nogui)
- [gr-uhd/apps/uhd_siggen](gr-uhd/apps/uhd_siggen)
- [gr-uhd/apps/uhd_siggen_base.py](gr-uhd/apps/uhd_siggen_base.py)
- [gr-uhd/apps/uhd_siggen_gui](gr-uhd/apps/uhd_siggen_gui)
- [gr-uhd/docs/uhd.dox](gr-uhd/docs/uhd.dox)
- [gr-uhd/examples/python/CMakeLists.txt](gr-uhd/examples/python/CMakeLists.txt)
- [gr-uhd/examples/python/freq_hopping.py](gr-uhd/examples/python/freq_hopping.py)
- [gr-uhd/gnuradio-uhd.pc.in](gr-uhd/gnuradio-uhd.pc.in)
- [gr-uhd/grc/gen_uhd_usrp_blocks.py](gr-uhd/grc/gen_uhd_usrp_blocks.py)
- [gr-uhd/include/gnuradio/uhd/usrp_block.h](gr-uhd/include/gnuradio/uhd/usrp_block.h)
- [gr-uhd/include/gnuradio/uhd/usrp_sink.h](gr-uhd/include/gnuradio/uhd/usrp_sink.h)
- [gr-uhd/include/gnuradio/uhd/usrp_source.h](gr-uhd/include/gnuradio/uhd/usrp_source.h)
- [gr-uhd/lib/usrp_block_impl.cc](gr-uhd/lib/usrp_block_impl.cc)
- [gr-uhd/lib/usrp_block_impl.h](gr-uhd/lib/usrp_block_impl.h)
- [gr-uhd/lib/usrp_sink_impl.cc](gr-uhd/lib/usrp_sink_impl.cc)
- [gr-uhd/lib/usrp_sink_impl.h](gr-uhd/lib/usrp_sink_impl.h)
- [gr-uhd/lib/usrp_source_impl.cc](gr-uhd/lib/usrp_source_impl.cc)
- [gr-uhd/lib/usrp_source_impl.h](gr-uhd/lib/usrp_source_impl.h)

</details>



This page provides a comprehensive overview of how GNU Radio interfaces with external radio hardware devices. The primary focus is on the Universal Hardware Driver (UHD) and USRP (Universal Software Radio Peripheral) integration, but the concepts apply to other hardware interfaces as well. For information about specific signal processing blocks, see [Signal Processing Blocks](#4).

## Architecture Overview

GNU Radio's hardware integration architecture provides a clean, consistent interface to various radio hardware devices while allowing for hardware-specific customization. This architecture enables flowgraphs to interact with RF hardware in a standardized way, regardless of the specific hardware being used.

### Hardware Integration Architecture

```mermaid
graph TD
    subgraph "GNU Radio Application"
        GRCFlowgraph["Flowgraph (GRC or Python)"]
        GRCFlowgraph -->|"configures"| USRPSource["usrp_source Block"]
        GRCFlowgraph -->|"configures"| USRPSink["usrp_sink Block"]
    end

    subgraph "GNU Radio Hardware Interface"
        USRPSource -->|"inherits from"| USRPBlock["usrp_block Base Class"]
        USRPSink -->|"inherits from"| USRPBlock
        USRPSource -->|"implemented by"| USRPSourceImpl["usrp_source_impl"]
        USRPSink -->|"implemented by"| USRPSinkImpl["usrp_sink_impl"]
        USRPBlock -->|"implemented by"| USRPBlockImpl["usrp_block_impl"]
        USRPSourceImpl -->|"inherits from"| USRPBlockImpl
        USRPSinkImpl -->|"inherits from"| USRPBlockImpl
    end

    subgraph "Hardware Driver"
        USRPSourceImpl -->|"uses"| UHD["UHD (USRP Hardware Driver)"]
        USRPSinkImpl -->|"uses"| UHD
        UHD -->|"communicates with"| Hardware["USRP Hardware"]
    end

    %% Command flow
    GRCFlowgraph -->|"sends commands"| USRPSource
    GRCFlowgraph -->|"sends commands"| USRPSink
    
    %% Data flow
    Hardware -->|"RF data"| UHD
    UHD -->|"digital samples"| USRPSourceImpl
    USRPSourceImpl -->|"signal data"| GRCFlowgraph
    GRCFlowgraph -->|"signal data"| USRPSinkImpl
    USRPSinkImpl -->|"digital samples"| UHD
    UHD -->|"RF data"| Hardware
```

Sources: [gr-uhd/include/gnuradio/uhd/usrp_block.h](), [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_block_impl.h](), [gr-uhd/lib/usrp_source_impl.h](), [gr-uhd/lib/usrp_sink_impl.h]()

### Class Hierarchy

GNU Radio's hardware interface is built around a well-defined class hierarchy that separates interface from implementation:

```mermaid
classDiagram
    class sync_block {
        +work()
        +forecast()
    }
    
    class usrp_block {
        +set_subdev_spec()
        +get_subdev_spec()
        +set_samp_rate()
        +get_samp_rate()
        +set_center_freq()
        +get_center_freq()
        +set_gain()
        +get_gain()
        +set_antenna()
        +get_antenna()
        +set_bandwidth()
        +get_bandwidth()
    }
    
    class usrp_source {
        +make()
        +set_start_time()
        +issue_stream_cmd()
        +set_recv_timeout()
    }
    
    class usrp_sink {
        +make()
        +set_start_time()
    }
    
    class usrp_block_impl {
        -_dev: uhd::usrp::multi_usrp::sptr
        -_stream_args: uhd::stream_args_t
        -_nchan: size_t
        +msg_handler_command()
        #_update_stream_args()
        #_set_center_freq_from_internals()
    }
    
    class usrp_source_impl {
        -_rx_stream: uhd::rx_streamer::sptr
        +work()
        +try_work()
        +start()
        +stop()
    }
    
    class usrp_sink_impl {
        -_tx_stream: uhd::tx_streamer::sptr
        +work()
        +tag_work()
        +start()
        +stop()
    }
    
    sync_block <|-- usrp_block
    usrp_block <|-- usrp_source
    usrp_block <|-- usrp_sink
    usrp_block_impl ..|> usrp_block : implements
    usrp_source_impl ..|> usrp_source : implements
    usrp_sink_impl ..|> usrp_sink : implements
    usrp_block_impl <|-- usrp_source_impl
    usrp_block_impl <|-- usrp_sink_impl
```

Sources: [gr-uhd/include/gnuradio/uhd/usrp_block.h](), [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_block_impl.h](), [gr-uhd/lib/usrp_source_impl.h](), [gr-uhd/lib/usrp_sink_impl.h]()

## UHD Integration

The UHD (USRP Hardware Driver) integration is the primary method for interfacing with USRP hardware devices in GNU Radio through the gr-uhd module.

### Data Flow

This diagram illustrates the signal path from RF to GNU Radio and back:

```mermaid
graph LR
    subgraph "RX Path"
        Antenna1["RF Antenna"] -->|"RF signal"| USRPRF1["USRP RF Frontend"]
        USRPRF1 -->|"Analog (I/Q)"| USRPADC["USRP ADC"]
        USRPADC -->|"Digital Samples"| USRPFPGA1["USRP FPGA"]
        USRPFPGA1 -->|"Samples"| UHDDriver1["UHD Driver"]
        UHDDriver1 -->|"rx_stream->recv()"| USRPSourceImpl1["usrp_source_impl"]
        USRPSourceImpl1 -->|"work()"| GNURadioRX["GNU Radio Flowgraph"]
    end
    
    subgraph "TX Path"
        GNURadioTX["GNU Radio Flowgraph"] -->|"work()"| USRPSinkImpl1["usrp_sink_impl"]
        USRPSinkImpl1 -->|"tx_stream->send()"| UHDDriver2["UHD Driver"]
        UHDDriver2 -->|"Samples"| USRPFPGA2["USRP FPGA"]
        USRPFPGA2 -->|"Digital Samples"| USRPDAC["USRP DAC"]
        USRPDAC -->|"Analog (I/Q)"| USRPRF2["USRP RF Frontend"]
        USRPRF2 -->|"RF signal"| Antenna2["RF Antenna"]
    end
```

Sources: [gr-uhd/lib/usrp_source_impl.cc](), [gr-uhd/lib/usrp_sink_impl.cc]()

## USRP Source and Sink Blocks

The USRP Source and Sink blocks are the primary interfaces between GNU Radio flowgraphs and USRP hardware.

### Common Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| device_addr | Address of the USRP device | "addr=192.168.10.2" |
| stream_args | Arguments for the stream format | "cpu_format=fc32, otw_format=sc16" |
| subdev_spec | Subdevice specification | "A:0" |
| clock_source | Clock source for the device | "internal", "external", "gpsdo" |
| time_source | Time source for the device | "internal", "external", "gpsdo" |
| samp_rate | Sample rate in samples per second | 2e6 |
| center_freq | Center frequency in Hz | 915e6 |
| gain | Gain in dB | 20.0 |
| antenna | Antenna selection | "TX/RX", "RX2" |
| bandwidth | Analog frontend bandwidth in Hz | 20e6 |

Sources: [gr-uhd/grc/gen_uhd_usrp_blocks.py](), [gr-uhd/include/gnuradio/uhd/usrp_block.h]()

### USRP Source Block

The USRP Source block (`usrp_source`) receives data from USRP hardware. Key features include:

- Setting receive parameters (frequency, gain, bandwidth, etc.)
- Managing receive streams and buffers
- Handling hardware timing and synchronization
- Processing tags and metadata
- Handling overflow conditions

Key methods:

- `set_start_time(const ::uhd::time_spec_t& time)`: Sets the time for when the USRP should start streaming
- `issue_stream_cmd(const ::uhd::stream_cmd_t& cmd)`: Issues a stream command to control streaming behavior
- `set_recv_timeout(double timeout, bool one_packet)`: Sets the timeout value for receiving samples

Sources: [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/lib/usrp_source_impl.cc](), [gr-uhd/lib/usrp_source_impl.h]()

### USRP Sink Block

The USRP Sink block (`usrp_sink`) transmits data to USRP hardware. Key features include:

- Setting transmit parameters (frequency, gain, bandwidth, etc.)
- Managing transmit streams and buffers
- Handling hardware timing and synchronization
- Processing tags for timed commands
- Supporting burst transmissions

Key methods:

- `set_start_time(const ::uhd::time_spec_t& time)`: Sets the time for when the USRP should start transmitting
- `tag_work(int& ninput_items)`: Processes stream tags for controlling transmission

Sources: [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_sink_impl.cc](), [gr-uhd/lib/usrp_sink_impl.h]()

## Command Interface

Both USRP Source and Sink blocks provide a command interface through PMT (Polymorphic Type) messages that allows runtime reconfiguration of the hardware. Commands can be sent to the 'command' input port of the blocks.

### Command Message Format

Commands can be sent as PMT dictionaries with the following structure:

```
{
  "key1": value1,
  "key2": value2,
  ...
}
```

### Common Commands

| Command | Description | Example |
|---------|-------------|---------|
| freq | Set center frequency | {"freq": 915e6} |
| gain | Set gain | {"gain": 20.0} |
| antenna | Set antenna | {"antenna": "RX2"} |
| bandwidth | Set bandwidth | {"bandwidth": 20e6} |
| rate | Set sample rate | {"rate": 2e6} |
| time | Set command time | {"time": [seconds, frac_seconds]} |
| chan | Specify channel | {"chan": 0} |
| lo_offset | Set LO offset | {"lo_offset": 1e6} |
| tune | Set tune request | {"tune": [freq, lo_offset]} |

Sources: [gr-uhd/lib/usrp_block_impl.cc:437-527]()

## Configuration and Usage

### Creating USRP Blocks

USRP blocks can be created in Python as follows:

```python
from gnuradio import uhd
import uhd

# Create a USRP Source block
usrp_source = uhd.usrp_source(
    device_addr="addr=192.168.10.2",
    stream_args=uhd.stream_args(
        cpu_format="fc32",
        otw_format="sc16",
        channels=[0],
    )
)

# Create a USRP Sink block
usrp_sink = uhd.usrp_sink(
    device_addr="addr=192.168.10.2",
    stream_args=uhd.stream_args(
        cpu_format="fc32",
        otw_format="sc16",
        channels=[0],
    )
)
```

### Setting Hardware Parameters

Hardware parameters can be set after creation:

```python
# Configure the USRP Source
usrp_source.set_samp_rate(2e6)
usrp_source.set_center_freq(915e6)
usrp_source.set_gain(20.0)
usrp_source.set_antenna("RX2")
usrp_source.set_bandwidth(20e6)

# Configure the USRP Sink
usrp_sink.set_samp_rate(2e6)
usrp_sink.set_center_freq(915e6)
usrp_sink.set_gain(20.0)
usrp_sink.set_antenna("TX/RX")
usrp_sink.set_bandwidth(20e6)
```

### Runtime Control with Message Commands

USRP blocks can be controlled at runtime by sending command messages:

```python
import pmt

# Create a command dictionary
cmd = pmt.make_dict()
cmd = pmt.dict_add(cmd, pmt.mp("freq"), pmt.mp(920e6))
cmd = pmt.dict_add(cmd, pmt.mp("gain"), pmt.mp(25.0))

# Send the command to the USRP block
message_port = some_pmt_source.message_port("out")
message_port.post(cmd)
```

Sources: [gr-uhd/lib/usrp_block_impl.cc:437-527]()

## Extending GNU Radio with New Hardware Support

GNU Radio can be extended to support new hardware devices by creating a new hardware interface module similar to gr-uhd. The key steps are:

1. Create a new hardware interface module with a structure similar to gr-uhd
2. Define the block hierarchy (base block, source, and sink classes)
3. Implement the hardware interface that communicates with the hardware driver
4. Provide GNU Radio Companion integration with GRC block definitions

### Architecture for New Hardware Module

```mermaid
graph TD
    subgraph "New Hardware Module (gr-newhw)"
        NewHWBlock["newhw_block Base Class"]
        NewHWSource["newhw_source Block"]
        NewHWSink["newhw_sink Block"]
        NewHWBlockImpl["newhw_block_impl"]
        NewHWSourceImpl["newhw_source_impl"]
        NewHWSinkImpl["newhw_sink_impl"]
        
        NewHWSource -->|"inherits from"| NewHWBlock
        NewHWSink -->|"inherits from"| NewHWBlock
        NewHWSource -->|"implemented by"| NewHWSourceImpl
        NewHWSink -->|"implemented by"| NewHWSinkImpl
        NewHWBlock -->|"implemented by"| NewHWBlockImpl
        NewHWSourceImpl -->|"inherits from"| NewHWBlockImpl
        NewHWSinkImpl -->|"inherits from"| NewHWBlockImpl
    end
    
    subgraph "Hardware Driver"
        NewHWSourceImpl -->|"uses"| NewHWDriver["New Hardware Driver"]
        NewHWSinkImpl -->|"uses"| NewHWDriver
        NewHWDriver -->|"communicates with"| NewHardware["New Hardware Device"]
    end
```

A template for creating a new out-of-tree module can be found in the GNU Radio codebase and leveraged using the `gr_modtool` utility to create a proper skeleton.

Sources: [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](), [gr-utils/modtool/templates/gr-newmod/lib/CMakeLists.txt](), [gr-utils/modtool/templates/gr-newmod/include/gnuradio/howto/CMakeLists.txt]()

## Build System Integration for Hardware Support

Hardware support modules in GNU Radio leverage the CMake build system for proper integration. Key aspects include:

1. **CMake Configuration**: Each hardware module is configured through CMake
2. **Library Dependencies**: Hardware-specific libraries are detected and linked
3. **Python Bindings**: Python interfaces are generated for hardware blocks
4. **Installation Rules**: Proper installation paths are defined for components

The main CMakeLists.txt file for GNU Radio contains the hardware module subdirectory includes:

```cmake
add_subdirectory(gr-audio)  # Audio hardware support
add_subdirectory(gr-uhd)    # UHD hardware support
add_subdirectory(gr-soapy)  # SoapySDR hardware support
# Other hardware-related modules
add_subdirectory(gr-video-sdl)
add_subdirectory(gr-iio)
```

Sources: [CMakeLists.txt:439-459](), [gnuradio-runtime/CMakeLists.txt](), [gnuradio-runtime/lib/CMakeLists.txt]()

## Hardware-Specific Runtime Configuration

GNU Radio provides hardware-specific runtime configuration through several mechanisms:

1. **Configuration Files**: Located in `/etc/gnuradio/conf.d/` for system-wide settings
2. **Environment Variables**: Can override default settings
3. **Programmatic Configuration**: API calls to set hardware parameters

UHD-specific configurations include:

```
# Example UHD configuration settings
clock_source=internal
time_source=gpsdo
samp_rate=2000000
recv_frame_size=8192
recv_buff_size=32768
```

Sources: [gnuradio-runtime/gnuradio-runtime.pc.in](), [config.h.in]()

---

# Page: UHD USRP Block Implementation

# UHD USRP Block Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-digital/docs/packet_comms.dox](gr-digital/docs/packet_comms.dox)
- [gr-fec/docs/fec.dox](gr-fec/docs/fec.dox)
- [gr-filter/docs/filter.dox](gr-filter/docs/filter.dox)
- [gr-trellis/docs/test_viterbi_equalization1.py.xml](gr-trellis/docs/test_viterbi_equalization1.py.xml)
- [gr-uhd/docs/uhd.dox](gr-uhd/docs/uhd.dox)
- [gr-uhd/gnuradio-uhd.pc.in](gr-uhd/gnuradio-uhd.pc.in)
- [gr-uhd/grc/gen_uhd_usrp_blocks.py](gr-uhd/grc/gen_uhd_usrp_blocks.py)
- [gr-uhd/include/gnuradio/uhd/usrp_block.h](gr-uhd/include/gnuradio/uhd/usrp_block.h)
- [gr-uhd/include/gnuradio/uhd/usrp_sink.h](gr-uhd/include/gnuradio/uhd/usrp_sink.h)
- [gr-uhd/include/gnuradio/uhd/usrp_source.h](gr-uhd/include/gnuradio/uhd/usrp_source.h)
- [gr-uhd/lib/usrp_block_impl.cc](gr-uhd/lib/usrp_block_impl.cc)
- [gr-uhd/lib/usrp_block_impl.h](gr-uhd/lib/usrp_block_impl.h)
- [gr-uhd/lib/usrp_sink_impl.cc](gr-uhd/lib/usrp_sink_impl.cc)
- [gr-uhd/lib/usrp_sink_impl.h](gr-uhd/lib/usrp_sink_impl.h)
- [gr-uhd/lib/usrp_source_impl.cc](gr-uhd/lib/usrp_source_impl.cc)
- [gr-uhd/lib/usrp_source_impl.h](gr-uhd/lib/usrp_source_impl.h)

</details>



## Purpose and Scope

This page documents the C++ implementation of GNU Radio's USRP source and sink blocks, which provide the interface between GNU Radio flowgraphs and Ettus Research USRP hardware via the UHD driver library. This covers the internal architecture, streaming mechanisms, command processing, and event handling of `gr::uhd::usrp_source` and `gr::uhd::usrp_sink`.

For information about the automatic generation of GRC block definitions for these blocks, see [UHD Block Generation](#5.2). For example applications using these blocks, see [UHD Applications](#5.3). For general UHD integration concepts, see the [Hardware Integration](#5) overview.

## Class Hierarchy

The UHD USRP blocks follow a three-level inheritance structure that separates public interfaces, common functionality, and direction-specific implementation.

```mermaid
classDiagram
    class sync_block {
        <<GNU Radio Core>>
        +work()
    }
    
    class usrp_block {
        <<Public Interface>>
        +set_samp_rate()
        +set_center_freq()
        +set_gain()
        +get_samp_rate()
        +get_center_freq()
    }
    
    class usrp_block_impl {
        <<Common Implementation>>
        #_dev: multi_usrp::sptr
        #_stream_args: stream_args_t
        #_nchan: size_t
        #msg_handler_command()
        #_cmd_handler_freq()
        #_cmd_handler_gain()
    }
    
    class usrp_source {
        <<Public Source Interface>>
        +issue_stream_cmd()
        +set_recv_timeout()
        +finite_acquisition()
    }
    
    class usrp_source_impl {
        <<Source Implementation>>
        -_rx_stream: rx_streamer::sptr
        -_metadata: rx_metadata_t
        -_tag_now: bool
        +work()
        +start()
        +stop()
    }
    
    class usrp_sink {
        <<Public Sink Interface>>
        +set_start_time()
    }
    
    class usrp_sink_impl {
        <<Sink Implementation>>
        -_tx_stream: tx_streamer::sptr
        -_metadata: tx_metadata_t
        -_async_event_thread: thread
        +work()
        +tag_work()
        +async_event_loop()
    }
    
    sync_block <|-- usrp_block
    usrp_block <|-- usrp_block_impl
    usrp_block <|-- usrp_source
    usrp_block <|-- usrp_sink
    usrp_block_impl <|-- usrp_source_impl
    usrp_block_impl <|-- usrp_sink_impl
    usrp_source <|-- usrp_source_impl
    usrp_sink <|-- usrp_sink_impl
```

**Sources:** [gr-uhd/include/gnuradio/uhd/usrp_block.h](), [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_block_impl.h](), [gr-uhd/lib/usrp_source_impl.h](), [gr-uhd/lib/usrp_sink_impl.h]()

## Base Class: usrp_block_impl

The `usrp_block_impl` class provides common functionality for both source and sink implementations, managing the UHD device, command interface, and shared configuration state.

### Device Management

```mermaid
graph TB
    subgraph "Constructor Initialization"
        DevAddr["device_addr_t<br/>Device Address String"]
        StreamArgs["stream_args_t<br/>CPU/OTW Formats, Channels"]
    end
    
    subgraph "usrp_block_impl"
        MakeUSRP["multi_usrp::make()"]
        DevPtr["_dev<br/>multi_usrp::sptr"]
        CheckSensors["_check_mboard_sensors_locked()"]
        SetupMsg["Register 'command'<br/>Message Port"]
    end
    
    subgraph "Device State"
        TuneReqs["_curr_tx_tune_req[]<br/>_curr_rx_tune_req[]<br/>Tune Request Shadows"]
        ChanFlags["_tx_chans_to_tune[]<br/>_rx_chans_to_tune[]<br/>Pending Tune Flags"]
        StreamState["_stream_args<br/>_nchan<br/>_stream_now"]
    end
    
    DevAddr --> MakeUSRP
    StreamArgs --> MakeUSRP
    MakeUSRP --> DevPtr
    DevPtr --> CheckSensors
    CheckSensors --> SetupMsg
    SetupMsg --> TuneReqs
    SetupMsg --> ChanFlags
    SetupMsg --> StreamState
```

**Sources:** [gr-uhd/lib/usrp_block_impl.cc:154-196]()

The constructor performs the following initialization:
- Creates a `uhd::usrp::multi_usrp` device instance from the device address
- Checks motherboard reference lock sensors with timeout
- Registers the `"command"` message port for runtime control
- Initializes tune request shadows for deferred tuning
- Registers default command handlers for common operations

### Command Message Interface

The command interface allows dynamic control of the USRP via PMT messages sent to the `"command"` message port. Commands are processed by `msg_handler_command()` which dispatches to registered handlers.

```mermaid
graph LR
    subgraph "Command Flow"
        MsgPort["Message Port<br/>'command'"]
        Handler["msg_handler_command()"]
        Dispatcher["dispatch_msg_cmd_handler()"]
    end
    
    subgraph "Command Handlers"
        FreqH["_cmd_handler_freq()"]
        GainH["_cmd_handler_gain()"]
        PowerH["_cmd_handler_power()"]
        AntennaH["_cmd_handler_antenna()"]
        TuneH["_cmd_handler_tune()"]
        RateH["_cmd_handler_rate()"]
    end
    
    subgraph "Device API"
        DevFreq["_dev->set_rx_freq()<br/>_dev->set_tx_freq()"]
        DevGain["_dev->set_rx_gain()<br/>_dev->set_tx_gain()"]
        DevAnt["_dev->set_rx_antenna()<br/>_dev->set_tx_antenna()"]
    end
    
    MsgPort --> Handler
    Handler --> Dispatcher
    Dispatcher --> FreqH
    Dispatcher --> GainH
    Dispatcher --> PowerH
    Dispatcher --> AntennaH
    Dispatcher --> TuneH
    Dispatcher --> RateH
    
    FreqH --> DevFreq
    GainH --> DevGain
    AntennaH --> DevAnt
```

**Sources:** [gr-uhd/lib/usrp_block_impl.cc:446-537](), [gr-uhd/lib/usrp_block_impl.cc:590-661]()

### Command Handler Registration

Command handlers are registered in the constructor using the `REGISTER_CMD_HANDLER` macro pattern:

| Command Key | Handler Function | Operation |
|-------------|-----------------|-----------|
| `cmd_freq_key()` | `_cmd_handler_freq()` | Set center frequency with optional LO offset |
| `cmd_gain_key()` | `_cmd_handler_gain()` | Set gain in dB or normalized |
| `cmd_power_key()` | `_cmd_handler_power()` | Set power reference level in dBm |
| `cmd_lo_offset_key()` | `_cmd_handler_looffset()` | Set LO offset frequency |
| `cmd_tune_key()` | `_cmd_handler_tune()` | Full tune request (automatic policy) |
| `cmd_mtune_key()` | `_cmd_handler_mtune()` | Manual tune request with policies |
| `cmd_rate_key()` | `_cmd_handler_rate()` | Set sample rate |
| `cmd_bandwidth_key()` | `_cmd_handler_bw()` | Set analog bandwidth |
| `cmd_antenna_key()` | `_cmd_handler_antenna()` | Set antenna selection |

**Sources:** [gr-uhd/lib/usrp_block_impl.cc:176-196]()

### Deferred Tuning Mechanism

To handle multiple tune requests efficiently, `usrp_block_impl` implements a deferred tuning system where tune requests are validated and stored, then applied atomically at the end of command processing:

1. Command handler calls `_update_curr_tune_req()` with new tune parameters
2. If parameters differ from current state, tune request is stored and channel marked for tuning
3. After all commands in message are processed, `_set_center_freq_from_internals_allchans()` applies pending tunes
4. Subclass implements `_set_center_freq_from_internals()` for actual device tuning

**Sources:** [gr-uhd/lib/usrp_block_impl.cc:556-588](), [gr-uhd/lib/usrp_block_impl.cc:275-290]()

## Source Implementation: usrp_source_impl

The `usrp_source_impl` class implements the receive path, creating a GNU Radio stream from USRP hardware samples.

### RX Stream Creation and Management

```mermaid
sequenceDiagram
    participant TB as top_block
    participant Src as usrp_source_impl
    participant Dev as multi_usrp
    participant Stream as rx_streamer
    participant FPGA as USRP FPGA
    
    TB->>Src: start()
    activate Src
    Src->>Dev: get_rx_stream(_stream_args)
    Dev-->>Src: _rx_stream
    Src->>Src: _samps_per_packet = get_max_num_samps()
    
    alt issue_stream_cmd_on_start
        Src->>Src: Create stream_cmd_t
        Note over Src: STREAM_MODE_START_CONTINUOUS<br/>time_spec = now + 0.1s
        Src->>Stream: issue_stream_cmd(cmd)
        Stream->>FPGA: Configure RX Streaming
    end
    
    Src->>Src: _tag_now = true
    deactivate Src
    
    loop work() calls
        TB->>Src: work(noutput_items)
        activate Src
        Src->>Stream: recv(buffers, nitems, metadata, timeout)
        Stream-->>Src: num_samps received
        
        alt _tag_now
            Src->>Src: add_item_tag(TIME_KEY, time_spec)
            Src->>Src: add_item_tag(RATE_KEY, samp_rate)
            Src->>Src: add_item_tag(FREQ_KEY, center_freq)
            Src->>Src: _tag_now = false
        end
        
        Src-->>TB: num_samps
        deactivate Src
    end
```

**Sources:** [gr-uhd/lib/usrp_source_impl.cc:497-519](), [gr-uhd/lib/usrp_source_impl.cc:601-682]()

### Stream Tag Generation

The source generates stream tags on the first sample after:
- Block start
- Sample rate change
- Frequency retune
- Overflow recovery

Tags attached to the first output sample:

| Tag Key | PMT Value Type | Description |
|---------|---------------|-------------|
| `rx_time` | `tuple(uint64, double)` | Absolute time: (full_secs, frac_secs) |
| `rx_rate` | `double` | Sample rate in samples/second |
| `rx_freq` | `double` | Center frequency in Hz |

**Sources:** [gr-uhd/lib/usrp_source_impl.h:21-23](), [gr-uhd/lib/usrp_source_impl.cc:629-646]()

### Overflow Handling

The source implements sophisticated overflow detection and reporting with rate-limited logging:

```mermaid
stateDiagram-v2
    [*] --> Receiving
    Receiving --> CheckMetadata: recv() returns
    
    CheckMetadata --> NoError: ERROR_CODE_NONE
    CheckMetadata --> Timeout: ERROR_CODE_TIMEOUT
    CheckMetadata --> Overflow: ERROR_CODE_OVERFLOW
    
    NoError --> TagCheck: Process samples
    TagCheck --> AddTags: _tag_now == true
    TagCheck --> Return: _tag_now == false
    AddTags --> Return
    
    Timeout --> Return: Return 0
    
    Overflow --> IncrCounter: ++_overflow_count
    IncrCounter --> CheckInterval: Check time since last log
    CheckInterval --> LogError: Interval exceeded
    CheckInterval --> Retry: Interval not exceeded
    
    LogError --> PublishMsg: Publish async_msgs
    PublishMsg --> ResetCount: _overflow_count = 0
    ResetCount --> Retry
    
    Retry --> SetFlag: _tag_now = true
    SetFlag --> RetryWork: return -1 (retry)
    RetryWork --> CheckMetadata
    
    Return --> [*]
```

**Sources:** [gr-uhd/lib/usrp_source_impl.cc:606-612](), [gr-uhd/lib/usrp_source_impl.cc:653-674]()

The overflow handling mechanism:
- Retries up to `_num_overflow_retries` times (default 10)
- Rate-limits logging to `_overflow_log_interval` milliseconds (default 750ms from preferences)
- Publishes overflow count to `async_msgs` message port
- Sets `_tag_now` flag to regenerate timestamp tags after overflow

### Receive Timeout Configuration

The `set_recv_timeout()` method allows tuning latency vs. CPU usage:

```cpp
_recv_timeout = timeout;      // Timeout in seconds for UHD recv() call
_recv_one_packet = one_packet; // If true, only receive one packet per work()
```

Lower timeout and `one_packet=true` provide lower latency but higher CPU overhead. Higher timeout and `one_packet=false` provide better throughput but higher latency.

**Sources:** [gr-uhd/lib/usrp_source_impl.cc:491-495](), [gr-uhd/lib/usrp_source_impl.cc:622-623]()

## Sink Implementation: usrp_sink_impl

The `usrp_sink_impl` class implements the transmit path, converting GNU Radio streams to USRP hardware samples with sophisticated tag-based burst control.

### TX Stream and Metadata Management

```mermaid
graph TB
    subgraph "Initialization"
        Ctor["Constructor"]
        LenTag["_length_tag_key<br/>PMT or NIL"]
        AsyncThread["Start async_event_loop()<br/>in separate thread"]
    end
    
    subgraph "work() Processing"
        GetTags["get_tags_in_range()<br/>Collect all tags"]
        TagWork["tag_work()<br/>Process tags"]
        SetMetadata["Set _metadata fields:<br/>start_of_burst<br/>end_of_burst<br/>has_time_spec<br/>time_spec"]
        Send["_tx_stream->send()"]
        UpdateTime["time_spec += num_sent"]
    end
    
    subgraph "Tag Processing"
        SOB["tx_sob<br/>Start of Burst"]
        EOB["tx_eob<br/>End of Burst"]
        Time["tx_time<br/>Timestamp"]
        Freq["tx_freq<br/>Retune"]
        Cmd["tx_command<br/>PMT Command"]
        LenTagProc["Length Tag<br/>Burst Size"]
    end
    
    Ctor --> LenTag
    Ctor --> AsyncThread
    GetTags --> TagWork
    TagWork --> SOB
    TagWork --> EOB
    TagWork --> Time
    TagWork --> Freq
    TagWork --> Cmd
    TagWork --> LenTagProc
    SOB --> SetMetadata
    EOB --> SetMetadata
    Time --> SetMetadata
    SetMetadata --> Send
    Send --> UpdateTime
```

**Sources:** [gr-uhd/lib/usrp_sink_impl.cc:35-48](), [gr-uhd/lib/usrp_sink_impl.cc:445-506]()

### Tag Processing for Burst Transmission

The `tag_work()` method processes stream tags to control burst structure and timing. Tags are processed in order by offset, with special handling for position within burst:

**Tags that must be on first sample of burst:**
- `tx_sob`: Start of burst flag
- `tx_time`: Absolute transmission time
- `tx_command`: PMT command to execute
- Length tag (if using tagged stream mode)

**Tags that can be on first OR last sample:**
- `tx_freq`: Frequency retune command
  - On first sample: Applied immediately before burst
  - Mid-burst: Queued to end-of-burst, truncates burst at tag

**Tags that must be on last sample:**
- `tx_eob`: End of burst flag

```mermaid
graph TD
    subgraph "Tag Processing States"
        Start[/"Tag at samp0_count"/]
        Mid[/"Tag in middle"/]
        End[/"Tag at burst end"/]
    end
    
    subgraph "tx_sob / tx_time / tx_command"
        FirstOnly["Must be at samp0_count"]
        TruncBurst["Set max_count = tag_offset<br/>Process next work()"]
    end
    
    subgraph "tx_freq"
        FirstFreq["Apply immediately:<br/>msg_handler_command()"]
        MidFreq["Queue to _pending_cmds<br/>Set max_count = offset + 1"]
    end
    
    subgraph "tx_eob"
        LastOnly["Set max_count = offset + 1<br/>metadata.end_of_burst = true"]
    end
    
    Start --> FirstOnly
    Mid --> TruncBurst
    
    Start --> FirstFreq
    Mid --> MidFreq
    End --> MidFreq
    
    End --> LastOnly
```

**Sources:** [gr-uhd/lib/usrp_sink_impl.cc:511-665]()

### Length Tag Mode (Tagged Stream)

When `length_tag_name` is specified in constructor, the sink operates in tagged stream mode:

```mermaid
sequenceDiagram
    participant FG as Flowgraph
    participant Sink as usrp_sink_impl
    participant Tags as Tag System
    participant USRP as TX Stream
    
    FG->>Sink: work() with samples
    Sink->>Tags: get_tags_in_range()
    Tags-->>Sink: Tags including length_tag
    
    alt Length tag found at samp0_count
        Sink->>Sink: _nitems_to_send = tag_value
        Sink->>Sink: metadata.start_of_burst = true
        Sink->>Sink: ninput_items = min(_nitems_to_send, noutput_items)
        
        alt _nitems_to_send - ninput_items == 0
            Sink->>Sink: metadata.end_of_burst = true
        end
        
        Sink->>USRP: send(samples, ninput_items, metadata)
        Sink->>Sink: _nitems_to_send -= num_sent
    else No length tag and _nitems_to_send == 0
        Sink->>Sink: Drop samples (tag gap)
        Note over Sink: Log error about tag gap
        Sink->>Sink: Update time_spec for dropped samples
    end
```

**Sources:** [gr-uhd/lib/usrp_sink_impl.cc:461-481]()

### Asynchronous Event Loop

The sink runs a separate thread to monitor TX events from the hardware:

```mermaid
graph TB
    subgraph "Main Thread"
        Work["work()<br/>Send samples"]
        Stop["stop()<br/>Set flag false"]
    end
    
    subgraph "Async Thread (async_event_loop)"
        Running{"_async_event_loop_running"}
        WaitStream{"_tx_stream exists?"}
        RecvAsync["recv_async_msg(metadata, 0.1s)"]
        
        CheckEvents["Check metadata.event_code"]
        
        BurstAck["EVENT_CODE_BURST_ACK"]
        Underflow["EVENT_CODE_UNDERFLOW"]
        UnderflowPkt["UNDERFLOW_IN_PACKET"]
        SeqError["EVENT_CODE_SEQ_ERROR"]
        SeqErrorBurst["SEQ_ERROR_IN_BURST"]
        TimeError["EVENT_CODE_TIME_ERROR"]
        
        RateLimit["Check log interval"]
        LogEvent["Log error with counter"]
        PublishMsg["Publish to async_msgs port"]
        ResetCounter["Reset event counter"]
    end
    
    Running -->|false| Exit[Thread exits]
    Running -->|true| WaitStream
    WaitStream -->|no| Sleep["sleep 100ms"]
    Sleep --> Running
    WaitStream -->|yes| RecvAsync
    RecvAsync -->|timeout| Running
    RecvAsync -->|event| CheckEvents
    
    CheckEvents --> BurstAck
    CheckEvents --> Underflow
    CheckEvents --> UnderflowPkt
    CheckEvents --> SeqError
    CheckEvents --> SeqErrorBurst
    CheckEvents --> TimeError
    
    Underflow --> RateLimit
    UnderflowPkt --> RateLimit
    SeqError --> RateLimit
    SeqErrorBurst --> RateLimit
    TimeError --> RateLimit
    
    RateLimit -->|exceeded| LogEvent
    LogEvent --> PublishMsg
    PublishMsg --> ResetCounter
    ResetCounter --> Running
    RateLimit -->|not exceeded| Running
    
    BurstAck --> PublishMsg
```

**Sources:** [gr-uhd/lib/usrp_sink_impl.cc:731-823]()

The async event loop monitors for:

| Event Code | Counter | Description |
|------------|---------|-------------|
| `BURST_ACK` | - | Burst transmission acknowledged |
| `UNDERFLOW` | `underflow_counter` | Late samples, USRP ran out of data |
| `UNDERFLOW_IN_PACKET` | `underflow_counter` | Underflow within packet |
| `SEQ_ERROR` | `sequence_error_counter` | Packet sequence error |
| `SEQ_ERROR_IN_BURST` | `sequence_error_counter` | Sequence error in burst |
| `TIME_ERROR` | `time_error_counter` | Timestamp in past |

Error events are rate-limited (default 750ms interval) and published as PMT dictionaries to the `async_msgs` message port.

**Sources:** [gr-uhd/lib/usrp_sink_impl.h:22-34](), [gr-uhd/lib/usrp_sink_impl.cc:759-794]()

## Streaming Architecture Details

### Stream Arguments and I/O Signatures

Both source and sink use `uhd::stream_args_t` to configure streaming and determine GNU Radio I/O signatures:

```mermaid
graph LR
    subgraph "stream_args_t"
        CPU["cpu_format<br/>'fc32', 'sc16', 's32'"]
        OTW["otw_format<br/>'sc16', 'sc12', 'sc8'"]
        Args["args<br/>Additional parameters"]
        Channels["channels<br/>Vector of channel indices"]
    end
    
    subgraph "I/O Signature Calculation"
        GetBytes["convert::get_bytes_per_item()"]
        NumChan["channels.size() or 1"]
        MakeSig["io_signature::make(nchan, nchan, size)"]
    end
    
    CPU --> GetBytes
    Channels --> NumChan
    GetBytes --> MakeSig
    NumChan --> MakeSig
    
    subgraph "Format Sizes"
        FC32["fc32 = 8 bytes<br/>(complex float)"]
        SC16["sc16 = 4 bytes<br/>(complex int16)"]
        S32["s32 = 4 bytes<br/>(VITA word32)"]
    end
```

**Sources:** [gr-uhd/lib/usrp_source_impl.h:31-36](), [gr-uhd/lib/usrp_sink_impl.h:40-45]()

### Start/Stop Behavior

**Source start() sequence:**
1. Create `_rx_stream` from device if not exists
2. Query `_samps_per_packet` from stream
3. If `_issue_stream_cmd_on_start`:
   - Create `STREAM_MODE_START_CONTINUOUS` command
   - Set `time_spec` based on `_start_time_set` or current time + 0.1s
   - Issue stream command to begin continuous reception
4. Set `_tag_now = true` for initial tags

**Sink start() sequence:**
1. Create `_tx_stream` from device if not exists
2. If not using length tags:
   - Send empty burst with SOB flag to prime pipeline
   - Set time spec if not `_stream_now` mode
3. Reset `_nitems_to_send` counter

**Stop behavior:**
- Source: Issue `STREAM_MODE_STOP_CONTINUOUS` command, flush remaining samples
- Sink: Send empty burst with EOB flag to cleanly end transmission

**Sources:** [gr-uhd/lib/usrp_source_impl.cc:497-550](), [gr-uhd/lib/usrp_sink_impl.cc:676-720]()

### Channel Mapping

The `_stream_args.channels` vector maps GNU Radio stream indices to USRP device channels. Throughout the implementation, this mapping is applied:

```cpp
// User specifies channel as GNU Radio index
size_t chan = _stream_args.channels[user_chan];
// Use 'chan' for UHD API calls
_dev->set_rx_freq(freq, chan);
```

This allows flexible channel configurations like multi-USRP setups or non-contiguous channel selections.

**Sources:** [gr-uhd/lib/usrp_source_impl.cc:64-65](), [gr-uhd/lib/usrp_sink_impl.cc:58-59]()

## Command Message System

### PMT Command Structure

Commands sent to the `"command"` message port must be PMT dictionaries with key/value pairs:

```mermaid
graph TB
    subgraph "Legacy Format (Deprecated)"
        Tuple["pmt::tuple<br/>(key, value, [chan])"]
        ConvertTuple["Convert to dict<br/>in msg_handler_command()"]
    end
    
    subgraph "Standard Format"
        Dict["pmt::dict"]
        Keys["Command Keys:<br/>freq, gain, antenna, etc."]
        ChanKey["chan: int<br/>-1 for all channels"]
        TimeKey["time: tuple<br/>(secs, frac_secs)"]
        MboardKey["mboard: int<br/>for mboard-specific"]
    end
    
    subgraph "Processing"
        CheckTime["Check for 'time' key"]
        SetCmdTime["set_command_time()"]
        ExtractChan["Extract 'chan' value<br/>default -1 (all)"]
        Iterate["Iterate dict items"]
        Dispatch["dispatch_msg_cmd_handler()"]
        ApplyTunes["_set_center_freq_from_internals_allchans()"]
    end
    
    Tuple --> ConvertTuple
    ConvertTuple --> Dict
    
    Dict --> CheckTime
    CheckTime --> SetCmdTime
    SetCmdTime --> ExtractChan
    ExtractChan --> Iterate
    Iterate --> Dispatch
    Dispatch --> ApplyTunes
    
    Keys --> Dict
    ChanKey --> Dict
    TimeKey --> Dict
    MboardKey --> Dict
```

**Sources:** [gr-uhd/lib/usrp_block_impl.cc:446-537]()

### Example Command Construction

Set frequency to 915 MHz on channel 1 with timestamp:

```python
cmd = pmt.make_dict()
cmd = pmt.dict_add(cmd, pmt.mp("freq"), pmt.mp(915e6))
cmd = pmt.dict_add(cmd, pmt.mp("chan"), pmt.mp(1))
cmd = pmt.dict_add(cmd, pmt.mp("time"), 
                   pmt.make_tuple(pmt.from_uint64(100), 
                                  pmt.from_double(0.5)))
# Send to "command" port
```

Set gain to 20 dB on all channels immediately:

```python
cmd = pmt.make_dict()
cmd = pmt.dict_add(cmd, pmt.mp("gain"), pmt.mp(20.0))
# chan defaults to -1 (all channels)
# Send to "command" port
```

### Command Handler API

Custom command handlers can be registered for application-specific commands:

```cpp
// In derived class or user code
register_msg_cmd_handler(
    pmt::mp("my_command"),
    [this](const pmt::pmt_t& val, int chan, const pmt::pmt_t& msg) {
        // Handle custom command
        double my_param = pmt::to_double(val);
        // ... implementation
    }
);
```

**Sources:** [gr-uhd/lib/usrp_block_impl.h:107-108](), [gr-uhd/lib/usrp_block_impl.cc:550-554]()

### Direction Tagging for Transceiver Applications

When both TX and RX blocks share the same USRP, the `direction` key specifies which path to control:

```python
# Tune RX to 915 MHz
rx_cmd = pmt.make_dict()
rx_cmd = pmt.dict_add(rx_cmd, pmt.mp("freq"), pmt.mp(915e6))
rx_cmd = pmt.dict_add(rx_cmd, pmt.mp("direction"), pmt.mp("RX"))

# Tune TX to 920 MHz
tx_cmd = pmt.make_dict()
tx_cmd = pmt.dict_add(tx_cmd, pmt.mp("freq"), pmt.mp(920e6))
tx_cmd = pmt.dict_add(tx_cmd, pmt.mp("direction"), pmt.mp("TX"))
```

The `_force_tune` flag is set when a direction key is present, ensuring the tune occurs even if the target frequency matches the cached value.

**Sources:** [gr-uhd/lib/usrp_block_impl.cc:514-515](), [gr-uhd/lib/usrp_block_impl.h:35]()

---

**Page Sources:** [gr-uhd/lib/usrp_source_impl.cc](), [gr-uhd/lib/usrp_source_impl.h](), [gr-uhd/lib/usrp_sink_impl.cc](), [gr-uhd/lib/usrp_sink_impl.h](), [gr-uhd/lib/usrp_block_impl.cc](), [gr-uhd/lib/usrp_block_impl.h](), [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/include/gnuradio/uhd/usrp_block.h]()

---

# Page: UHD Block Generation

# UHD Block Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-digital/docs/packet_comms.dox](gr-digital/docs/packet_comms.dox)
- [gr-fec/docs/fec.dox](gr-fec/docs/fec.dox)
- [gr-filter/docs/filter.dox](gr-filter/docs/filter.dox)
- [gr-trellis/docs/test_viterbi_equalization1.py.xml](gr-trellis/docs/test_viterbi_equalization1.py.xml)
- [gr-uhd/docs/uhd.dox](gr-uhd/docs/uhd.dox)
- [gr-uhd/gnuradio-uhd.pc.in](gr-uhd/gnuradio-uhd.pc.in)
- [gr-uhd/grc/gen_uhd_usrp_blocks.py](gr-uhd/grc/gen_uhd_usrp_blocks.py)
- [gr-uhd/include/gnuradio/uhd/usrp_block.h](gr-uhd/include/gnuradio/uhd/usrp_block.h)
- [gr-uhd/include/gnuradio/uhd/usrp_sink.h](gr-uhd/include/gnuradio/uhd/usrp_sink.h)
- [gr-uhd/include/gnuradio/uhd/usrp_source.h](gr-uhd/include/gnuradio/uhd/usrp_source.h)
- [gr-uhd/lib/usrp_block_impl.cc](gr-uhd/lib/usrp_block_impl.cc)
- [gr-uhd/lib/usrp_block_impl.h](gr-uhd/lib/usrp_block_impl.h)
- [gr-uhd/lib/usrp_sink_impl.cc](gr-uhd/lib/usrp_sink_impl.cc)
- [gr-uhd/lib/usrp_sink_impl.h](gr-uhd/lib/usrp_sink_impl.h)
- [gr-uhd/lib/usrp_source_impl.cc](gr-uhd/lib/usrp_source_impl.cc)
- [gr-uhd/lib/usrp_source_impl.h](gr-uhd/lib/usrp_source_impl.h)

</details>



## Purpose and Scope

This document describes the dynamic block generation system used to create GNU Radio Companion (GRC) block definitions for USRP source and sink blocks. The [gr-uhd/grc/gen_uhd_usrp_blocks.py:1-639]() script generates comprehensive YAML block definition files that support up to 8 motherboards with 32 total channels, creating hundreds of parameters programmatically rather than through manual maintenance.

For information about the C++ implementation of USRP blocks that these definitions instantiate, see page 5.1 (UHD USRP Block Implementation). For information about command-line UHD applications, see page 5.3 (UHD Applications).

## Overview

The UHD block generation system addresses the complexity of supporting multi-channel, multi-motherboard USRP configurations in GRC. Rather than manually maintaining large YAML files with repetitive parameter definitions, the system uses Python templates to programmatically generate block definitions with consistent structure and behavior.

**System Workflow**

```mermaid
graph LR
    Script["gen_uhd_usrp_blocks.py"]
    Templates["Mako Templates<br/>MAIN_TMPL<br/>PARAMS_TMPL"]
    SourceYAML["uhd_usrp_source.block.yml"]
    SinkYAML["uhd_usrp_sink.block.yml"]
    GRC["GRC Block Library"]
    PythonCode["Generated Python<br/>top_block"]
    CppImpl["C++ Implementation<br/>usrp_source_impl<br/>usrp_sink_impl"]
    
    Script --> Templates
    Templates --> SourceYAML
    Templates --> SinkYAML
    SourceYAML --> GRC
    SinkYAML --> GRC
    GRC --> PythonCode
    PythonCode --> CppImpl
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:608-638]()

## Script Architecture

The generation script consists of three main components: template definitions, a template rendering function, and orchestration logic.

```mermaid
graph TB
    subgraph "Template Definitions"
        MAIN["MAIN_TMPL<br/>Lines 12-471<br/>Block structure"]
        PARAMS["PARAMS_TMPL<br/>Lines 473-572<br/>Per-channel parameters"]
        LO["SHOW_LO_CONTROLS_PARAM<br/>Lines 574-581"]
        TSB["TSBTAG_PARAM<br/>Lines 583-589<br/>Sink only"]
    end
    
    subgraph "Rendering"
        ParseTmpl["parse_tmpl()<br/>Lines 598-602<br/>Mako rendering"]
    end
    
    subgraph "Orchestration"
        Main["main()<br/>Lines 608-638"]
        Args["Command line args<br/>source.block.yml or sink.block.yml"]
        Constants["MAX_NUM_MBOARDS = 8<br/>MAX_NUM_CHANNELS = 32"]
    end
    
    Args --> Main
    Constants --> Main
    Main --> ParseTmpl
    PARAMS --> ParseTmpl
    MAIN --> ParseTmpl
    LO --> ParseTmpl
    TSB --> ParseTmpl
    ParseTmpl --> Output["Output YAML file"]
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:1-639]()

### Key Script Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_NUM_MBOARDS` | 8 | Maximum number of motherboards |
| `MAX_NUM_CHANNELS` | 32 | Maximum total channels (8 boards × 4 channels) |

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:605-606]()

### Main Function Logic

The `main()` function at [gr-uhd/grc/gen_uhd_usrp_blocks.py:608-638]() performs the following steps:

1. **Parse Arguments**: Determines whether to generate source or sink block based on filename
2. **Direction Assignment**: Sets `sourk='source'` or `sourk='sink'` and corresponding `direction='out'` or `direction='in'`
3. **Generate Per-Channel Parameters**: Renders `PARAMS_TMPL` for channels 0 through 31
4. **Append Common Parameters**: Adds `SHOW_LO_CONTROLS_PARAM` for all blocks
5. **Append Sink-Specific Parameters**: Adds `TSBTAG_PARAM` for sink blocks only
6. **Render Main Template**: Combines all parameters into the `MAIN_TMPL` template
7. **Write Output**: Writes the rendered YAML to the specified file

## Template System

The script uses Mako templates with specialized syntax to generate both the YAML structure and embedded Python/C++ code generation templates.

### Template Hierarchy

```mermaid
graph TB
    MAIN_TMPL["MAIN_TMPL<br/>Complete block definition"]
    
    subgraph "Block Metadata"
        ID["id: uhd_usrp_${sourk}"]
        Label["label: UHD USRP Source/Sink"]
        Flags["flags: python, cpp, throttle"]
    end
    
    subgraph "Common Parameters"
        Type["type: Stream data type"]
        OTW["otw: Wire format"]
        StreamArgs["stream_args, stream_chans"]
        DevAddr["dev_addr, dev_args"]
        Sync["sync: Timing sync mode"]
        ClockRate["clock_rate"]
    end
    
    subgraph "Per-Motherboard Loop"
        MboardLoop["for m in range(max_mboards)"]
        ClockSource["clock_source${m}"]
        TimeSource["time_source${m}"]
        SdSpec["sd_spec${m}"]
    end
    
    subgraph "Channel Configuration"
        NumChan["nchan: Number of channels"]
        SampRate["samp_rate"]
        ParamsPlaceholder["${params}<br/>Injected per-channel params"]
    end
    
    subgraph "Code Templates"
        PythonMake["Python make template"]
        PythonCallbacks["Python callbacks"]
        CppMake["C++ make template"]
        CppCallbacks["C++ callbacks"]
    end
    
    subgraph "Ports"
        CmdPort["command message port"]
        AsyncPort["async_msgs message port"]
        StreamPorts["Stream I/O ports"]
    end
    
    MAIN_TMPL --> ID
    MAIN_TMPL --> Label
    MAIN_TMPL --> Flags
    MAIN_TMPL --> Type
    MAIN_TMPL --> OTW
    MAIN_TMPL --> StreamArgs
    MAIN_TMPL --> DevAddr
    MAIN_TMPL --> Sync
    MAIN_TMPL --> ClockRate
    MAIN_TMPL --> MboardLoop
    MAIN_TMPL --> NumChan
    MAIN_TMPL --> SampRate
    MAIN_TMPL --> ParamsPlaceholder
    MAIN_TMPL --> CmdPort
    MAIN_TMPL --> AsyncPort
    MAIN_TMPL --> StreamPorts
    MAIN_TMPL --> PythonMake
    MAIN_TMPL --> PythonCallbacks
    MAIN_TMPL --> CppMake
    MAIN_TMPL --> CppCallbacks
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:12-471]()

### Mako Template Syntax

The templates use specialized Mako syntax to generate nested templates:

| Syntax | Purpose | Example |
|--------|---------|---------|
| `${variable}` | Variable substitution in YAML | `${sourk}` → "source" or "sink" |
| `${'$'}` | Emit literal `$` for nested templates | `${'$'}{id}` → `${id}` in generated YAML |
| `${'%'}` | Emit literal `%` for nested templates | `${'%'} if condition:` → `% if condition:` in generated code |
| `% for m in range(N):` | Mako iteration | Generates multiple motherboard parameters |
| `% if sourk == 'source':` | Mako conditional | Source-specific vs sink-specific parameters |

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:12-471]()

## Parameter Generation

Parameters are generated at three hierarchical levels: device-wide, per-motherboard, and per-channel.

### Parameter Hierarchy

```mermaid
graph TB
    subgraph "Device Level"
        DevAddr["dev_addr<br/>Device address string"]
        DevArgs["dev_args<br/>Device arguments"]
        Sync["sync<br/>Timing synchronization"]
        ClockRate["clock_rate<br/>Master clock rate"]
        NumMboards["num_mboards<br/>1-8 motherboards"]
    end
    
    subgraph "Per-Motherboard Level (0-7)"
        ClockSrc["clock_source${m}<br/>internal/external/mimo/gpsdo"]
        TimeSrc["time_source${m}<br/>external/mimo/gpsdo"]
        SubdevSpec["sd_spec${m}<br/>Subdevice specification"]
    end
    
    subgraph "Channel Configuration"
        NumChan["nchan<br/>1-32 channels"]
        SampRate["samp_rate<br/>Sample rate"]
    end
    
    subgraph "Per-Channel Level (0-31)"
        Freq["center_freq${n}<br/>RF frequency"]
        Gain["gain${n}<br/>Gain value"]
        GainType["gain_type${n}<br/>default/normalized/power"]
        Ant["ant${n}<br/>Antenna selection"]
        BW["bw${n}<br/>Bandwidth"]
        LOSource["lo_source${n}<br/>LO source"]
        LOExport["lo_export${n}<br/>LO export enable"]
    end
    
    subgraph "Source-Specific Per-Channel"
        RxAGC["rx_agc${n}<br/>AGC enable/disable"]
        DCOffset["dc_offs_enb${n}<br/>dc_offs${n}"]
        IQImbal["iq_imbal_enb${n}<br/>iq_imbal${n}"]
    end
    
    subgraph "Sink-Specific"
        LenTag["len_tag_name<br/>TSB tag for bursts"]
    end
    
    DevAddr --> NumMboards
    NumMboards --> ClockSrc
    NumMboards --> TimeSrc
    NumMboards --> SubdevSpec
    NumChan --> Freq
    NumChan --> Gain
    NumChan --> GainType
    NumChan --> Ant
    NumChan --> BW
    NumChan --> LOSource
    NumChan --> LOExport
    NumChan --> RxAGC
    NumChan --> DCOffset
    NumChan --> IQImbal
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:17-106]() (device level), [gr-uhd/grc/gen_uhd_usrp_blocks.py:78-95]() (motherboard level), [gr-uhd/grc/gen_uhd_usrp_blocks.py:473-572]() (channel level)

### Per-Channel Parameter Template

The `PARAMS_TMPL` at [gr-uhd/grc/gen_uhd_usrp_blocks.py:473-572]() generates the following parameters for each channel `n` from 0 to 31:

```mermaid
graph LR
    subgraph "RF Parameters"
        CenterFreq["center_freq${n}<br/>dtype: raw<br/>default: 0"]
        Gain["gain${n}<br/>dtype: float<br/>default: 0"]
        GainType["gain_type${n}<br/>enum: default/normalized/power"]
        Ant["ant${n}<br/>dtype: string<br/>TX/RX, RX2, RX1"]
        BW["bw${n}<br/>dtype: real<br/>default: 0"]
    end
    
    subgraph "LO Control"
        LOSrc["lo_source${n}<br/>internal/external/companion"]
        LOExp["lo_export${n}<br/>bool: True/False"]
    end
    
    subgraph "Source Only"
        AGC["rx_agc${n}<br/>Default/Disabled/Enabled"]
        DCOffsEn["dc_offs_enb${n}<br/>default/auto/disabled/manual"]
        DCOffs["dc_offs${n}<br/>complex value"]
        IQImbalEn["iq_imbal_enb${n}<br/>default/auto/disabled/manual"]
        IQImbal["iq_imbal${n}<br/>complex value"]
    end
    
    CenterFreq --> Gain
    Gain --> GainType
    GainType --> Ant
    Ant --> BW
    BW --> LOSrc
    LOSrc --> LOExp
    LOExp --> AGC
    AGC --> DCOffsEn
    DCOffsEn --> DCOffs
    DCOffs --> IQImbalEn
    IQImbalEn --> IQImbal
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:473-572]()

### Parameter Visibility Control

Parameters use dynamic visibility expressions to hide irrelevant parameters based on configuration:

| Parameter | Visibility Rule | Expression |
|-----------|-----------------|------------|
| `clock_source${m}` | Hide if motherboard not in use | `'all' if not (num_mboards > m) else ('none' if clock_source else 'part')` |
| `gain${n}` (source) | Hide if AGC enabled | `'none' if nchan > n and rx_agc != 'Enabled' else 'all'` |
| `dc_offs${n}` | Hide unless manual mode | `'all' if not dc_offs_enb == 'manual' else 'part'` |
| `lo_source${n}` | Hide unless LO controls shown | `'all' if not nchan > n else ('none' if show_lo_controls else 'all')` |

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:84-90](), [gr-uhd/grc/gen_uhd_usrp_blocks.py:496-497](), [gr-uhd/grc/gen_uhd_usrp_blocks.py:557](), [gr-uhd/grc/gen_uhd_usrp_blocks.py:536]()

## Code Generation Templates

The YAML file includes embedded Mako templates that generate Python and C++ instantiation code when GRC creates a flowgraph.

### Python Code Generation Structure

```mermaid
graph TB
    subgraph "Python Make Template"
        Constructor["uhd.usrp_${sourk}()"]
        DeviceAddr["Device address + args"]
        StreamArgs["uhd.stream_args()"]
        LenTag["Length tag (sink only)"]
        
        Constructor --> DeviceAddr
        Constructor --> StreamArgs
        StreamArgs --> LenTag
    end
    
    subgraph "Motherboard Configuration Loop"
        MboardIter["% if context.get('num_mboards')() > m:"]
        SetClockSrc["set_clock_source()"]
        SetTimeSrc["set_time_source()"]
        SetSubdev["set_subdev_spec()"]
        
        MboardIter --> SetClockSrc
        MboardIter --> SetTimeSrc
        MboardIter --> SetSubdev
    end
    
    subgraph "Global Settings"
        SetRate["set_samp_rate()"]
        SyncLogic["Sync mode logic<br/>pc_clock/pc_clock_next_pps/gps_time"]
    end
    
    subgraph "Channel Configuration Loop"
        ChanIter["% if context.get('nchan')() > n:"]
        SetFreq["set_center_freq()"]
        SetGain["set_gain() or<br/>set_normalized_gain() or<br/>set_power_reference()"]
        SetAnt["set_antenna()"]
        SetBW["set_bandwidth()"]
        SetAGC["set_rx_agc() (source only)"]
        SetDC["set_auto_dc_offset() or<br/>set_dc_offset() (source only)"]
        SetIQ["set_auto_iq_balance() or<br/>set_iq_balance() (source only)"]
        SetLO["set_lo_source()<br/>set_lo_export_enabled()"]
        
        ChanIter --> SetFreq
        ChanIter --> SetGain
        ChanIter --> SetAnt
        ChanIter --> SetBW
        ChanIter --> SetAGC
        ChanIter --> SetDC
        ChanIter --> SetIQ
        ChanIter --> SetLO
    end
    
    subgraph "Callbacks"
        CBRate["set_samp_rate()"]
        CBFreq["set_center_freq() for each channel"]
        CBGain["set_gain()/normalized/power for each channel"]
        CBLOSrc["set_lo_source() for each channel"]
        CBLOExp["set_lo_export_enabled() for each channel"]
        CBAnt["set_antenna() for each channel"]
        CBBW["set_bandwidth() for each channel"]
    end
    
    Constructor --> MboardIter
    MboardIter --> SetRate
    SetRate --> SyncLogic
    SyncLogic --> ChanIter
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:127-252]() (make template), [gr-uhd/grc/gen_uhd_usrp_blocks.py:253-284]() (callbacks)

### C++ Code Generation Structure

The C++ templates at [gr-uhd/grc/gen_uhd_usrp_blocks.py:286-392]() generate similar code but use C++ syntax and UHD library calls directly:

| Section | Python Call | C++ Call |
|---------|-------------|----------|
| Constructor | `uhd.usrp_source()` | `gr::uhd::usrp_source::make()` |
| Device address | String concatenation | `::uhd::device_addr_t()` |
| Stream args | `uhd.stream_args()` | `::uhd::stream_args_t()` |
| Clock source | `set_clock_source(str, m)` | `set_clock_source(str, m)` |
| Sample rate | `set_samp_rate(rate)` | `set_samp_rate(rate)` |
| Center freq | `set_center_freq(freq, n)` | `set_center_freq(freq, n)` |
| Gain | `set_gain(gain, n)` | `set_gain(gain, n)` |

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:286-392]()

### Source vs Sink Differences

The templates conditionally generate different parameters and code based on the `sourk` variable:

```mermaid
graph TB
    subgraph "Common to Both"
        DevAddr["Device address/args"]
        ClockSync["Clock/time source"]
        SampRate["Sample rate"]
        Freq["Center frequency"]
        Gain["Gain settings"]
        Ant["Antenna"]
        BW["Bandwidth"]
        LO["LO controls"]
    end
    
    subgraph "Source Only"
        RxAGC["RX AGC control"]
        DCOff["DC offset correction<br/>auto/manual"]
        IQBal["IQ balance correction<br/>auto/manual"]
        InPort["Input: none"]
        OutPort["Output: stream"]
    end
    
    subgraph "Sink Only"
        LenTag["len_tag_name<br/>for burst transmission"]
        InPort2["Input: stream"]
        OutPort2["Output: none"]
    end
    
    DevAddr --> Freq
    ClockSync --> Freq
    SampRate --> Freq
    
    Freq --> RxAGC
    Freq --> LenTag
    RxAGC --> DCOff
    DCOff --> IQBal
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:108-125]() (ports), [gr-uhd/grc/gen_uhd_usrp_blocks.py:209-233]() (source-specific parameters), [gr-uhd/grc/gen_uhd_usrp_blocks.py:152-156]() (sink-specific parameters)

## Synchronization and Timing Configuration

The templates generate code for multiple synchronization modes based on the `sync` parameter:

| Sync Mode | Generated Code | Purpose |
|-----------|----------------|---------|
| `sync` | `set_time_unknown_pps(uhd.time_spec(0))` | Set time on next PPS |
| `pc_clock` | `set_time_now(uhd.time_spec(time.time()), ALL_MBOARDS)` | Set time to PC clock immediately |
| `pc_clock_next_pps` | Poll for PPS change, then set time on next PPS | Synchronize to PC clock on PPS edge |
| `gps_time` | Read GPS sensor, set time on next PPS | Synchronize to GPS time |
| `none` | No synchronization code | Manual time management |

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:176-198]() (Python), [gr-uhd/grc/gen_uhd_usrp_blocks.py:307-313]() (C++)

## Connection to C++ Implementation

The generated YAML blocks instantiate the C++ implementation classes described in page 5.1:

```mermaid
graph TB
    YAML["Generated YAML<br/>uhd_usrp_source.block.yml<br/>uhd_usrp_sink.block.yml"]
    GRC["GRC generates Python code"]
    PyCall["Python: uhd.usrp_source()<br/>or uhd.usrp_sink()"]
    PyBind["pybind11 bindings"]
    Factory["C++ factory functions<br/>usrp_source::make()<br/>usrp_sink::make()"]
    Impl["Implementation classes<br/>usrp_source_impl<br/>usrp_sink_impl"]
    Base["Base class<br/>usrp_block_impl"]
    UHD["UHD Library<br/>multi_usrp"]
    
    YAML --> GRC
    GRC --> PyCall
    PyCall --> PyBind
    PyBind --> Factory
    Factory --> Impl
    Impl --> Base
    Base --> UHD
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:127-157]() (Python make), [gr-uhd/lib/usrp_source_impl.cc:23-30](), [gr-uhd/lib/usrp_sink_impl.cc:26-33](), [gr-uhd/lib/usrp_block_impl.cc:154-196]()

### Generated Code to C++ Method Mapping

| Generated Setter Call | C++ Implementation Method | Class |
|----------------------|---------------------------|-------|
| `set_samp_rate(rate)` | `usrp_source_impl::set_samp_rate()` | [gr-uhd/lib/usrp_source_impl.cc:78-91]() |
| `set_center_freq(freq, chan)` | `usrp_source_impl::set_center_freq()` | [gr-uhd/lib/usrp_source_impl.cc:103-110]() |
| `set_gain(gain, chan)` | `usrp_source_impl::set_gain()` | [gr-uhd/lib/usrp_source_impl.cc:137-145]() |
| `set_rx_agc(enable, chan)` | `usrp_source_impl::set_rx_agc()` | [gr-uhd/lib/usrp_source_impl.cc:153-157]() |
| `set_antenna(ant, chan)` | `usrp_source_impl::set_antenna()` | [gr-uhd/lib/usrp_source_impl.cc:255-259]() |
| `set_bandwidth(bw, chan)` | `usrp_source_impl::set_bandwidth()` | [gr-uhd/lib/usrp_source_impl.cc:273-277]() |
| `set_clock_source(src, mboard)` | `usrp_block_impl::set_clock_source()` | [gr-uhd/lib/usrp_block_impl.cc:322-325]() |
| `set_time_source(src, mboard)` | `usrp_block_impl::set_time_source()` | [gr-uhd/lib/usrp_block_impl.cc:307-310]() |

**Sources:** [gr-uhd/lib/usrp_source_impl.cc:1-694](), [gr-uhd/lib/usrp_sink_impl.cc:1-824](), [gr-uhd/lib/usrp_block_impl.cc:1-196]()

## Build System Integration

The generation script is invoked during the CMake build process to create the YAML files before GRC processes them.

**Build Workflow**

```mermaid
graph LR
    CMake["CMake configuration"]
    GenScript["Execute<br/>gen_uhd_usrp_blocks.py"]
    SrcYAML["uhd_usrp_source.block.yml"]
    SnkYAML["uhd_usrp_sink.block.yml"]
    Install["Install to<br/>share/gnuradio/grc/blocks/"]
    GRC["GRC reads YAML files"]
    
    CMake --> GenScript
    GenScript --> SrcYAML
    GenScript --> SnkYAML
    SrcYAML --> Install
    SnkYAML --> Install
    Install --> GRC
```

The script is invoked with the output filename as an argument, which determines whether it generates a source or sink block:

```bash
# Generate source block
python gen_uhd_usrp_blocks.py uhd_usrp_source.block.yml

# Generate sink block
python gen_uhd_usrp_blocks.py uhd_usrp_sink.block.yml
```

**Sources:** [gr-uhd/grc/gen_uhd_usrp_blocks.py:608-638]()

---

# Page: UHD Applications

# UHD Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnuradio-runtime/python/gnuradio/CMakeLists.txt](gnuradio-runtime/python/gnuradio/CMakeLists.txt)
- [gr-uhd/apps/CMakeLists.txt](gr-uhd/apps/CMakeLists.txt)
- [gr-uhd/apps/msgq_runner.py](gr-uhd/apps/msgq_runner.py)
- [gr-uhd/apps/uhd_app.py](gr-uhd/apps/uhd_app.py)
- [gr-uhd/apps/uhd_fft](gr-uhd/apps/uhd_fft)
- [gr-uhd/apps/uhd_rx_cfile](gr-uhd/apps/uhd_rx_cfile)
- [gr-uhd/apps/uhd_rx_nogui](gr-uhd/apps/uhd_rx_nogui)
- [gr-uhd/apps/uhd_siggen](gr-uhd/apps/uhd_siggen)
- [gr-uhd/apps/uhd_siggen_base.py](gr-uhd/apps/uhd_siggen_base.py)
- [gr-uhd/apps/uhd_siggen_gui](gr-uhd/apps/uhd_siggen_gui)
- [gr-uhd/examples/python/CMakeLists.txt](gr-uhd/examples/python/CMakeLists.txt)
- [gr-uhd/examples/python/freq_hopping.py](gr-uhd/examples/python/freq_hopping.py)

</details>



## Overview

UHD Applications are command-line and GUI programs built on GNU Radio's UHD integration that provide ready-to-use functionality for interacting with USRP hardware. These applications demonstrate practical use of the UHD blocks described in [UHD USRP Block Implementation](#5.1) and [UHD Block Generation](#5.2), offering tools for spectrum analysis, signal generation, and data capture without requiring users to build custom flowgraphs.

The applications share a common base class (`UHDApp`) that handles USRP device initialization, configuration, and control, making it easier to develop consistent USRP-based tools.

**Sources:** [gr-uhd/apps/uhd_app.py:1-448](), [gr-uhd/apps/CMakeLists.txt:1-18]()

## Application Architecture

The UHD applications are organized into a hierarchy where `UHDApp` provides common USRP configuration functionality, and individual applications extend this with specific signal processing and user interface components.

```mermaid
graph TB
    subgraph "Base Infrastructure"
        UHDApp["UHDApp<br/>(uhd_app.py)"]
        msgq_runner["msgq_runner<br/>(msgq_runner.py)"]
    end
    
    subgraph "Application Layer"
        uhd_fft["uhd_fft<br/>Spectrum Analyzer<br/>Qt GUI"]
        siggen_base["USRPSiggen<br/>(uhd_siggen_base.py)<br/>Signal Generator Flowgraph"]
        uhd_siggen["uhd_siggen<br/>CLI Signal Generator"]
        uhd_siggen_gui["uhd_siggen_gui<br/>Qt Signal Generator"]
        uhd_rx_cfile["uhd_rx_cfile<br/>File Receiver"]
        uhd_rx_nogui["uhd_rx_nogui<br/>Demodulator"]
    end
    
    subgraph "GNU Radio Runtime"
        top_block["gr.top_block"]
        hier_block["gr.hier_block2"]
        Qt_QWidget["Qt.QWidget"]
    end
    
    subgraph "UHD Library"
        usrp_source["uhd.usrp_source"]
        usrp_sink["uhd.usrp_sink"]
    end
    
    UHDApp --> msgq_runner
    uhd_fft --> UHDApp
    uhd_fft --> top_block
    uhd_fft --> Qt_QWidget
    siggen_base --> UHDApp
    siggen_base --> top_block
    uhd_siggen --> siggen_base
    uhd_siggen_gui --> siggen_base
    uhd_siggen_gui --> Qt_QWidget
    uhd_rx_cfile --> top_block
    uhd_rx_nogui --> top_block
    
    uhd_fft --> usrp_source
    siggen_base --> usrp_sink
    uhd_rx_cfile --> usrp_source
    uhd_rx_nogui --> usrp_source
    
    style UHDApp fill:#e8e8e8
    style siggen_base fill:#e8e8e8
    style uhd_fft fill:#d4d4d4
    style uhd_siggen_gui fill:#d4d4d4
```

**Installed Applications**

| Application | Type | Purpose |
|------------|------|---------|
| `uhd_fft` | GUI | Real-time spectrum analyzer with waterfall and scope displays |
| `uhd_siggen` | CLI | Command-line signal generator for testing |
| `uhd_siggen_gui` | GUI | Interactive signal generator with waveform controls |
| `uhd_rx_cfile` | CLI | Capture IQ samples to file (fc32 or sc16 format) |
| `uhd_rx_nogui` | CLI | Demodulate AM/FM/WFM signals to audio output |

**Sources:** [gr-uhd/apps/uhd_fft:64-75](), [gr-uhd/apps/uhd_siggen_gui:58-68](), [gr-uhd/apps/uhd_siggen_base.py:53-78](), [gr-uhd/apps/uhd_rx_cfile:31-36](), [gr-uhd/apps/CMakeLists.txt:10-17]()

## UHDApp Base Class

The `UHDApp` class provides common functionality for USRP device configuration and management. Applications inherit from this class to automatically gain standardized command-line argument parsing, device initialization, and control methods.

### Core Functionality

```mermaid
graph LR
    subgraph "UHDApp Methods"
        setup_usrp["setup_usrp()<br/>Device initialization"]
        set_gain["set_gain()<br/>Configure gain"]
        set_power_reference["set_power_reference()<br/>Configure power"]
        set_freq["set_freq()<br/>Tune frequency"]
        setup_argparser["setup_argparser()<br/>CLI argument parser"]
        normalize_sel["normalize_sel()<br/>Multi-channel config"]
        get_usrp_info_string["get_usrp_info_string()<br/>Device info formatter"]
    end
    
    subgraph "USRP Configuration"
        device_addr["Device address"]
        stream_args["Stream arguments"]
        subdev_spec["Subdevice spec"]
        antenna["Antenna selection"]
        clock_source["Clock source"]
        time_source["Time source"]
        lo_config["LO source/export"]
    end
    
    subgraph "Channel Synchronization"
        command_time["set_command_time()"]
        pps_sync["PPS synchronization"]
        multi_channel["Multi-channel tuning"]
    end
    
    setup_usrp --> device_addr
    setup_usrp --> stream_args
    setup_usrp --> subdev_spec
    setup_usrp --> antenna
    setup_usrp --> clock_source
    setup_usrp --> time_source
    setup_usrp --> lo_config
    
    set_freq --> command_time
    set_freq --> pps_sync
    set_freq --> multi_channel
```

**Key Attributes**

| Attribute | Type | Description |
|-----------|------|-------------|
| `usrp` | `uhd.usrp_source` or `uhd.usrp_sink` | UHD device object |
| `channels` | `list[int]` | Active channel indices |
| `gain_range` | `uhd.meta_range` | Valid gain values |
| `gain_type` | `str` | Either `GAIN_TYPE_GAIN` or `GAIN_TYPE_POWER` |
| `samp_rate` | `float` | Actual sampling rate |
| `freq` | `float` | Current center frequency |
| `has_lo_sensor` | `bool` | Whether LO lock sensor available |

**Sources:** [gr-uhd/apps/uhd_app.py:34-66](), [gr-uhd/apps/uhd_app.py:141-281]()

### Device Setup Process

The `setup_usrp()` method performs comprehensive device initialization:

```mermaid
sequenceDiagram
    participant App as Application
    participant UHDApp
    participant USRP as UHD Device
    
    App->>UHDApp: setup_usrp(ctor, args)
    UHDApp->>USRP: Create usrp_source/sink
    UHDApp->>USRP: set_subdev_spec()
    UHDApp->>USRP: set_clock_source()
    UHDApp->>USRP: set_time_source()
    UHDApp->>USRP: set_samp_rate()
    UHDApp->>USRP: set_antenna()
    
    alt Power mode
        UHDApp->>USRP: set_power_reference()
    else Gain mode
        UHDApp->>USRP: set_gain() or set_normalized_gain()
    end
    
    alt Multi-channel with sync
        UHDApp->>USRP: set_time_unknown_pps()
        UHDApp->>USRP: set_command_time()
    end
    
    loop For each channel
        UHDApp->>USRP: set_center_freq(tune_request)
    end
    
    alt Command time set
        UHDApp->>USRP: clear_command_time()
        Note over UHDApp: Sleep COMMAND_DELAY
    end
    
    alt Async messages enabled
        UHDApp->>UHDApp: Create amsg_source
        UHDApp->>UHDApp: Create msgq_runner
    end
```

**Sources:** [gr-uhd/apps/uhd_app.py:141-281]()

### Argument Parser

The `setup_argparser()` static method creates a standardized argument parser used by all UHD applications:

**Common Arguments**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-a, --args` | `str` | `""` | UHD device address |
| `--spec` | `str` | `None` | Subdevice specification |
| `-A, --antenna` | `str` | `None` | Antenna selection |
| `-s, --samp-rate` | `float` | `1e6` | Sample rate (Hz) |
| `-g, --gain` | `float` | `None` | Gain in dB (defaults to midpoint) |
| `-p, --power` | `float` | `None` | Reference power level (dBm) |
| `-f, --freq` | `float` | `None` | Center frequency (Hz) |
| `--lo-offset` | `float` | `0.0` | LO offset for image rejection |
| `-c, --channels` | `list[int]` | `[0]` | Channel list (MIMO) |
| `--sync` | `choice` | `'auto'` | Synchronization mode (default/pps/auto) |
| `--clock-source` | `str` | `None` | Clock source (internal/external/gpsdo) |
| `-v, --verbose` | `count` | `0` | Verbosity level |

**Sources:** [gr-uhd/apps/uhd_app.py:373-447]()

## uhd_fft: Spectrum Analyzer

`uhd_fft` is a Qt-based spectrum analyzer that provides real-time visualization of received signals using frequency, waterfall, time-domain, and optional phase relationship displays.

### Architecture

```mermaid
graph TB
    subgraph "uhd_fft Class"
        uhd_fft_class["uhd_fft<br/>UHDApp + gr.top_block + Qt.QWidget"]
        setup_usrp_call["setup_usrp(uhd.usrp_source)"]
        gui_widgets["Qt Widgets<br/>samp_rate, gain, freq, ant"]
        plot_widgets["Qt Plot Widgets<br/>freq_sink, waterfall, time_sink"]
    end
    
    subgraph "Signal Flow"
        usrp["uhd.usrp_source<br/>Multi-channel RX"]
        power_scalers["blocks.multiply_const_cc<br/>Power mode scaling"]
        freq_sink["qtgui.freq_sink_c<br/>Spectrum display"]
        waterfall_sink["qtgui.waterfall_sink_c<br/>Spectrogram display"]
        time_sink["qtgui.time_sink_c<br/>Waveform display"]
        phase_plot["qtgui.time_sink_f<br/>Relative phase"]
    end
    
    subgraph "Message Connections"
        freq_msg["freq message port<br/>Click-to-tune"]
        usrp_cmd["usrp command port"]
    end
    
    uhd_fft_class --> setup_usrp_call
    uhd_fft_class --> gui_widgets
    uhd_fft_class --> plot_widgets
    
    setup_usrp_call --> usrp
    
    usrp --> power_scalers
    power_scalers --> freq_sink
    usrp --> time_sink
    usrp --> waterfall_sink
    usrp --> phase_plot
    
    freq_sink --> freq_msg
    waterfall_sink --> freq_msg
    freq_msg --> usrp_cmd
    usrp_cmd --> usrp
```

**Sources:** [gr-uhd/apps/uhd_fft:64-475]()

### Key Features

**Display Modes**

1. **Spectrum Tab**: FFT plot with configurable averaging
   - Window type: Blackman-Harris
   - Configurable FFT size (default 1024)
   - Averaging modes: off, low (α=0.2), medium (α=0.1), high (α=0.05)
   - Y-axis in dB (relative gain or received power)

2. **Waterfall Tab**: Spectrogram display
   - Time history of spectrum
   - Configurable intensity range

3. **Scope Tab**: Time-domain waveform
   - Complex samples (I/Q traces)
   - Trigger modes: free-running

4. **Relative Phase Tab** (optional, multi-channel only)
   - Phase differences between consecutive channels
   - Useful for phased array applications

**Sources:** [gr-uhd/apps/uhd_fft:223-387]()

### GUI Controls

```mermaid
graph TB
    subgraph "Control Widgets"
        samp_rate_edit["QLineEdit<br/>Sampling Rate<br/>eng_notation format"]
        gain_slider["RangeWidget<br/>RX Gain/Power<br/>counter_slider"]
        freq_edit["QLineEdit<br/>Center Frequency<br/>eng_notation format"]
        ant_combo["QComboBox<br/>Antenna Selection"]
        lo_locked["QLabel<br/>LO Lock Status<br/>Updated in thread"]
    end
    
    subgraph "Update Methods"
        set_samp_rate["set_samp_rate()"]
        set_gain_or_power["set_gain_or_power()"]
        set_freq_qt["set_freq_qt()"]
        set_ant["set_ant()"]
    end
    
    subgraph "Background Threads"
        lo_locked_thread["_chan0_lo_locked_probe<br/>Monitor lock every 100ms"]
        freq_probe_thread["_current_freq_probe<br/>Monitor freq changes"]
        freeze_threads["_freeze_scaling threads<br/>Disable autoscale after init"]
    end
    
    samp_rate_edit --> set_samp_rate
    gain_slider --> set_gain_or_power
    freq_edit --> set_freq_qt
    ant_combo --> set_ant
    
    lo_locked_thread --> lo_locked
    freq_probe_thread --> set_freq_qt
```

**Power vs. Gain Mode**

When `--power` is specified instead of `--gain`, the application operates in power reference mode:
- The USRP attempts to maintain a specified output power level
- A `multiply_const_cc` block scales the signal before FFT: `scale = 10^(gain/20)`
- The FFT display shows received power in dBm instead of relative gain

**Sources:** [gr-uhd/apps/uhd_fft:146-173](), [gr-uhd/apps/uhd_fft:456-467](), [gr-uhd/apps/uhd_fft:570-575]()

### Click-to-Tune Feature

The frequency and waterfall sinks support interactive tuning by double-clicking on the display:

```mermaid
sequenceDiagram
    participant User
    participant FreqSink as qtgui.freq_sink_c
    participant WaterfallSink as qtgui.waterfall_sink_c
    participant USRP as uhd.usrp_source
    participant ProbeThread as _current_freq_probe
    
    User->>FreqSink: Double-click at frequency
    FreqSink->>FreqSink: Emit freq message
    FreqSink->>WaterfallSink: Forward freq message
    FreqSink->>USRP: Forward to command port
    USRP->>USRP: Retune to new frequency
    ProbeThread->>USRP: Poll get_center_freq()
    ProbeThread->>FreqSink: Update GUI frequency display
```

**Sources:** [gr-uhd/apps/uhd_fft:435-454](), [gr-uhd/apps/uhd_fft:419-430]()

### Phase Relationship Display

For multi-channel configurations, the optional phase plot shows relative phase between adjacent channels:

```python
# Phase calculation flowgraph fragment
def connect_phase_plot(self, src_port1, src_port2, dst_port):
    multiplier = blocks.multiply_cc()
    # Multiply channel N by conjugate of channel N+1
    self.connect(src_port1, (multiplier, 0), 
                 blocks.complex_to_arg(), dst_port)
    self.connect(src_port2, blocks.conjugate_cc(), (multiplier, 1))
```

**Sources:** [gr-uhd/apps/uhd_fft:352-387](), [gr-uhd/apps/uhd_fft:476-481]()

### Command-Line Arguments

In addition to standard UHDApp arguments, `uhd_fft` adds:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--fft-size` | `int` | `1024` | Number of FFT bins |
| `--fft-average` | `choice` | `'medium'` | FFT averaging (off/low/medium/high) |
| `--avg-alpha` | `float` | `None` | Custom alpha value (overrides --fft-average) |
| `--update-rate` | `float` | `0.1` | GUI update period in seconds |
| `--phase-relations` | `flag` | `False` | Enable relative phase plotting |

**Sources:** [gr-uhd/apps/uhd_fft:578-599]()

## uhd_siggen: Signal Generators

The signal generator applications (`uhd_siggen` and `uhd_siggen_gui`) provide transmit functionality with multiple waveform types. Both share the `USRPSiggen` flowgraph defined in `uhd_siggen_base.py`.

### USRPSiggen Flowgraph

The base flowgraph class uses a publisher-subscriber pattern for parameter updates:

```mermaid
graph TB
    subgraph "USRPSiggen Class"
        flowgraph["gr.top_block"]
        pubsub["pubsub<br/>Parameter management"]
        uhdapp["UHDApp<br/>USRP configuration"]
    end
    
    subgraph "Published Keys"
        SAMP_RATE_KEY["SAMP_RATE_KEY"]
        GAIN_KEY["GAIN_KEY"]
        TX_FREQ_KEY["TX_FREQ_KEY"]
        AMPLITUDE_KEY["AMPLITUDE_KEY"]
        WAVEFORM_FREQ_KEY["WAVEFORM_FREQ_KEY"]
        WAVEFORM2_FREQ_KEY["WAVEFORM2_FREQ_KEY"]
        TYPE_KEY["TYPE_KEY"]
    end
    
    subgraph "Signal Sources"
        sig_source_c["analog.sig_source_c<br/>Sine/Constant"]
        noise_source_c["analog.noise_source_c<br/>Gaussian/Uniform"]
        two_tone["Two-Tone<br/>add_cc + 2x sig_source_c"]
        sweep["Sweep<br/>sig_source_f + frequency_modulator_fc"]
    end
    
    subgraph "Output"
        usrp_sink["uhd.usrp_sink<br/>Multi-channel TX"]
    end
    
    flowgraph --> pubsub
    flowgraph --> uhdapp
    
    pubsub --> SAMP_RATE_KEY
    pubsub --> GAIN_KEY
    pubsub --> TYPE_KEY
    
    TYPE_KEY --> sig_source_c
    TYPE_KEY --> noise_source_c
    TYPE_KEY --> two_tone
    TYPE_KEY --> sweep
    
    sig_source_c --> usrp_sink
    noise_source_c --> usrp_sink
    two_tone --> usrp_sink
    sweep --> usrp_sink
```

**Sources:** [gr-uhd/apps/uhd_siggen_base.py:53-129]()

### Waveform Types

**Available Waveforms**

| Type | Implementation | Parameters |
|------|---------------|------------|
| `GR_SIN_WAVE` | `analog.sig_source_c` | `waveform_freq`, `amplitude`, `offset` |
| `GR_CONST_WAVE` | `analog.sig_source_c` | `amplitude`, `offset` |
| `GR_GAUSSIAN` | `analog.noise_source_c` | `amplitude` |
| `GR_UNIFORM` | `analog.noise_source_c` | `amplitude` |
| `"2tone"` | Two `sig_source_c` + `add_cc` | `waveform_freq`, `waveform2_freq`, `amplitude/2` |
| `"sweep"` | `sig_source_f` + `frequency_modulator_fc` | `waveform_freq` (width), `waveform2_freq` (rate) |

**Sources:** [gr-uhd/apps/uhd_siggen_base.py:43-50](), [gr-uhd/apps/uhd_siggen_base.py:178-248]()

### Dynamic Waveform Switching

The `set_waveform()` method dynamically rebuilds the flowgraph when the waveform type changes:

```mermaid
sequenceDiagram
    participant User
    participant Siggen as USRPSiggen
    participant Runtime as GNU Radio
    
    User->>Siggen: set_waveform(new_type)
    Siggen->>Runtime: lock()
    Siggen->>Runtime: disconnect_all()
    Siggen->>Siggen: Create new source blocks
    
    alt Single-tone sine
        Siggen->>Siggen: Create sig_source_c
    else Two-tone
        Siggen->>Siggen: Create sig_source_c x2
        Siggen->>Siggen: Create add_cc
    else Sweep
        Siggen->>Siggen: Create sig_source_f
        Siggen->>Siggen: Create frequency_modulator_fc
    else Noise
        Siggen->>Siggen: Create noise_source_c
    end
    
    loop For each channel
        Siggen->>Runtime: connect(source, (usrp, chan))
    end
    
    opt Extra sink enabled
        Siggen->>Runtime: connect(source, extra_sink)
    end
    
    Siggen->>Runtime: unlock()
```

**Sources:** [gr-uhd/apps/uhd_siggen_base.py:178-248]()

### Power Mode Handling

When operating in power reference mode (`--power` specified):

1. The `--power` argument is converted to a reference level by subtracting the amplitude offset:
   ```python
   if args.power:
       args.power -= 20 * math.log10(args.amplitude)
   ```

2. The gain range is dynamically updated when amplitude or frequency changes:
   ```python
   def update_gain_range(self):
       ampl_offset = 20 * math.log10(self[AMPLITUDE_KEY])
       self.gain_range = uhd.meta_range(
           math.floor(power_range.start() + ampl_offset),
           math.ceil(power_range.stop() + ampl_offset),
           power_range.step()
       )
   ```

3. Minimum amplitude is enforced (`MIN_AMP_POWER_MODE = 0.001`) to avoid log(0) errors

**Sources:** [gr-uhd/apps/uhd_siggen_base.py:58-76](), [gr-uhd/apps/uhd_siggen_base.py:293-310]()

### uhd_siggen_gui Qt Interface

The GUI version adds interactive controls for all signal parameters:

```mermaid
graph TB
    subgraph "Qt Control Widgets"
        waveform_buttons["QButtonGroup<br/>Waveform selector<br/>Radio buttons"]
        freq_coarse_slider["RangeWidget<br/>Center Frequency<br/>Full range"]
        freq_fine_slider["RangeWidget<br/>Fine Tuning<br/>±1 MHz"]
        lo_offset_slider["RangeWidget<br/>LO Offset<br/>±samp_rate/2"]
        freq1_slider["RangeWidget<br/>Signal 1 Frequency<br/>Enabled for sine/2tone/sweep"]
        freq2_slider["RangeWidget<br/>Signal 2 Frequency<br/>Enabled for 2tone/sweep"]
        amplitude_slider["RangeWidget<br/>Signal Amplitude<br/>0.0 to 1.0"]
        gain_slider["RangeWidget<br/>TX Gain or Power"]
        samp_rate_edit["QLineEdit<br/>Sampling Rate"]
        sync_button["QPushButton<br/>Sync LOs<br/>Multi-channel only"]
        ant_combo["QComboBox<br/>Antenna Selection"]
    end
    
    subgraph "Optional Display"
        freq_sink["qtgui.freq_sink_c<br/>Spectrum preview<br/>--show-freq-sink flag"]
    end
    
    subgraph "Status Labels"
        lo_locked_label["LO Locked status"]
        rf_freq_label["Actual RF frequency"]
        dsp_freq_label["Actual DSP frequency"]
    end
    
    waveform_buttons --> set_waveform
    freq_coarse_slider --> set_freq_coarse
    freq_fine_slider --> set_freq_fine
    amplitude_slider --> set_amplitude
    gain_slider --> set_gain_or_power
    
    set_waveform["set_waveform()<br/>Updates USRPSiggen TYPE_KEY"]
    set_freq_coarse["set_freq_coarse()<br/>Calls tune()"]
    set_freq_fine["set_freq_fine()<br/>Calls tune()"]
    set_amplitude["set_amplitude()<br/>Updates AMPLITUDE_KEY"]
    set_gain_or_power["set_gain_or_power()<br/>Updates GAIN_KEY"]
    
    subgraph "Background Thread"
        lo_monitor["_chan0_lo_locked_probe<br/>Monitor all channels<br/>Update every 100ms"]
    end
    
    lo_monitor --> lo_locked_label
```

**Sources:** [gr-uhd/apps/uhd_siggen_gui:64-353]()

### Command-Line uhd_siggen

The command-line version (`uhd_siggen`) is a minimal wrapper that runs the flowgraph without GUI:

```python
def main():
    if gr.enable_realtime_scheduling() != gr.RT_OK:
        print("Note: failed to enable realtime scheduling, continuing")
    parser = setup_argparser()
    args = parser.parse_args()
    tb = USRPSiggen(args)
    tb.start()
    input('[UHD-SIGGEN] Press Enter to quit:\n')
    tb.stop()
    tb.wait()
```

**Sources:** [gr-uhd/apps/uhd_siggen:1-20](), [gr-uhd/apps/uhd_siggen_base.py:349-365]()

### Signal Generator Arguments

Beyond standard UHDApp arguments, signal generators add:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-m, --amplitude` | `float` | `0.15` | Output amplitude (0.0-1.0) |
| `-x, --waveform-freq` | `float` | `0.0` | Baseband waveform frequency |
| `-y, --waveform2-freq` | `float` | `0.0` | Second waveform frequency (2tone/sweep) |
| `--sine` | `flag` | Default | Generate complex sinusoid |
| `--const` | `flag` | - | Generate constant carrier |
| `--gaussian` | `flag` | - | Generate Gaussian noise |
| `--uniform` | `flag` | - | Generate uniform noise |
| `--2tone` | `flag` | - | Generate two-tone signal |
| `--sweep` | `flag` | - | Generate swept sine wave |
| `--offset` | `float` | `0` | Waveform phase offset |
| `-q, --show-freq-sink` | `flag` | `False` | Show spectrum widget (GUI only) |

**Sources:** [gr-uhd/apps/uhd_siggen_base.py:313-346](), [gr-uhd/apps/uhd_siggen_gui:504-514]()

## uhd_rx_cfile: File Receiver

`uhd_rx_cfile` is a simple application that streams samples from a USRP to a file in either complex float32 (`fc32`) or complex int16 (`sc16`) format.

### Architecture

```mermaid
graph LR
    subgraph "rx_cfile_block"
        usrp["uhd.usrp_source<br/>Multi-channel RX"]
        file_sinks["blocks.file_sink<br/>or<br/>blocks.file_meta_sink"]
        head["blocks.head<br/>Optional sample limit"]
    end
    
    usrp --> head
    head --> file_sinks
    usrp -.No limit.-> file_sinks
    
    subgraph "Output Files"
        single_file["filename"]
        multi_files["filename.0.ext<br/>filename.1.ext<br/>..."]
    end
    
    file_sinks --> single_file
    file_sinks --> multi_files
```

**Sources:** [gr-uhd/apps/uhd_rx_cfile:31-221]()

### File Formats

**CPU Format Selection**

| Format | Item Size | Datatype | Command-Line Flag |
|--------|-----------|----------|-------------------|
| `fc32` | `gr.sizeof_gr_complex` | Complex float | Default |
| `sc16` | `gr.sizeof_short * 2` | Complex int16 | `--output-shorts` |

**Metadata Files**

When `--metafile` is specified, `blocks.file_meta_sink` is used instead of `file_sink`, which adds:
- Sample rate metadata
- Gain metadata
- PMT-based extensible metadata format
- `.hdr` header file alongside data file

**Sources:** [gr-uhd/apps/uhd_rx_cfile:56-62](), [gr-uhd/apps/uhd_rx_cfile:143-157]()

### Multi-Channel File Handling

For multi-channel reception, separate files are created for each channel:

```python
if len(self.channels) == 1:
    self.filenames = [filename, ]
else:
    base, ext = os.path.splitext(filename)
    for i in range(len(self.channels)):
        self.filenames.append(
            "{base}.{num}{ext}".format(base=base, num=i, ext=ext))
```

Example: `capture.dat` with 3 channels becomes:
- `capture.0.dat`
- `capture.1.dat`
- `capture.2.dat`

**Sources:** [gr-uhd/apps/uhd_rx_cfile:47-54]()

### Device Configuration

The application performs comprehensive USRP setup similar to `UHDApp.setup_usrp()` but implemented inline:

1. **Device Creation**: [gr-uhd/apps/uhd_rx_cfile:64-72]()
2. **Subdevice Spec**: [gr-uhd/apps/uhd_rx_cfile:74-76]()
3. **Antenna Selection**: [gr-uhd/apps/uhd_rx_cfile:78-92]()
4. **Sampling Rate**: [gr-uhd/apps/uhd_rx_cfile:94-95]()
5. **Gain Configuration**: [gr-uhd/apps/uhd_rx_cfile:97-109]() (normalized or absolute)
6. **Frequency Tuning**: [gr-uhd/apps/uhd_rx_cfile:111-139]() (with optional sync)
7. **Async Messages**: [gr-uhd/apps/uhd_rx_cfile:211-220]()

**Sources:** [gr-uhd/apps/uhd_rx_cfile:36-163]()

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-a, --args` | `str` | `""` | UHD device address |
| `--spec` | `str` | `None` | Subdevice specification |
| `-c, --channels` | `str` | `"0"` | Comma-separated channel list |
| `-A, --antenna` | `str` | `None` | Antenna selection (per channel) |
| `-r, --samp-rate` | `float` | `1e6` | Sample rate |
| `-f, --freq` | `float` | Required | Center frequency |
| `--lo-offset` | `float` | `None` | LO offset |
| `-g, --gain` | `float` | `None` | Gain in dB (default: midpoint) |
| `--normalized-gain` | `flag` | `False` | Interpret gain as normalized |
| `-N, --nsamples` | `float` | `None` | Number of samples (infinite if unset) |
| `-m, --metafile` | `flag` | `False` | Output metadata file |
| `-s, --output-shorts` | `flag` | `False` | Use sc16 instead of fc32 |
| `--wire-format` | `choice` | `'sc16'` | Over-the-wire format |
| `--stream-args` | `str` | `""` | Additional stream arguments |
| `--sync` | `choice` | `'default'` | Sync mode (default/pps) |
| `-v, --verbose` | `flag` | `False` | Verbose output |
| `--show-async-msg` | `flag` | `False` | Show async event messages |

**Sources:** [gr-uhd/apps/uhd_rx_cfile:223-268]()

## uhd_rx_nogui: Demodulation Receiver

`uhd_rx_nogui` demonstrates a complete receiver chain with demodulation for AM, FM, and WFM signals, outputting audio to a sound card.

### Signal Processing Chain

```mermaid
graph LR
    subgraph "RF Frontend"
        uhd_src["uhd_src hier_block<br/>usrp_source<br/>+ resampler"]
    end
    
    subgraph "Channel Filter"
        chan["freq_xlating_fir_filter_ccf<br/>Select channel<br/>Decimate to channel_rate"]
    end
    
    subgraph "Signal Conditioning"
        rfsql["analog.pwr_squelch_cc<br/>RF squelch"]
        agc["analog.agc_cc<br/>Automatic gain"]
    end
    
    subgraph "Demodulation"
        demod_am["analog.demod_10k0a3e_cf<br/>AM demod"]
        demod_fm["analog.demod_20k0f3e_cf<br/>FM demod"]
        demod_wfm["analog.demod_200kf3e_cf<br/>WFM demod"]
    end
    
    subgraph "Audio Processing"
        ctcss["analog.ctcss_squelch_ff<br/>Optional tone squelch"]
        rsamp["rational_resampler_fff<br/>Resample to audio_rate"]
        audio_sink["audio.sink<br/>Sound card output"]
    end
    
    uhd_src --> chan
    chan --> rfsql
    rfsql --> agc
    agc --> demod_am
    agc --> demod_fm
    agc --> demod_wfm
    demod_am --> ctcss
    demod_fm --> ctcss
    demod_wfm --> ctcss
    ctcss --> rsamp
    rsamp --> audio_sink
```

**Sources:** [gr-uhd/apps/uhd_rx_nogui:124-192]()

### Demodulation Parameters

The application uses predefined parameter sets for each modulation type:

```python
DEMOD_PARAMS = {
    'AM': (256000, 16000, 16000, 5000, 8000, analog.demod_10k0a3e_cf),
    'FM': (256000, 32000, 8000, 8000, 9000, analog.demod_20k0f3e_cf),
    'WFM': (320000, 320000, 32000, 80000, 115000, analog.demod_200kf3e_cf)
}
# Format: (device_rate, channel_rate, audio_rate, 
#          channel_pass, channel_stop, demod_class)
```

| Modulation | Device Rate | Channel Rate | Audio Rate | Channel BW | Demodulator |
|------------|-------------|--------------|------------|------------|-------------|
| AM | 256 kHz | 16 kHz | 16 kHz | ±5 kHz | `demod_10k0a3e_cf` |
| FM | 256 kHz | 32 kHz | 8 kHz | ±8 kHz | `demod_20k0f3e_cf` |
| WFM | 320 kHz | 320 kHz | 32 kHz | ±80 kHz | `demod_200kf3e_cf` |

**Sources:** [gr-uhd/apps/uhd_rx_nogui:62-66]()

### uhd_src Hierarchical Block

A custom `uhd_src` hier_block encapsulates USRP source with automatic resampling:

```mermaid
graph LR
    usrp["uhd.usrp_source<br/>Actual device rate"]
    resamp["pfb.arb_resampler_ccf<br/>Resample to exact rate"]
    output["Output port"]
    
    usrp --> resamp
    resamp --> output
```

This ensures the output rate exactly matches the requested `samp_rate`, compensating for hardware quantization:

```python
dev_rate = self._src.get_samp_rate()
self._rrate = samp_rate / dev_rate
self._resamp = filter.pfb.arb_resampler_ccf(self._rrate)
```

**Sources:** [gr-uhd/apps/uhd_rx_nogui:69-122]()

### Optional Features

**CTCSS Squelch**

When `--ctcss FREQ` is specified with a tone frequency above 60 Hz:
```python
if options.ctcss != None and options.ctcss > 60.0:
    ctcss = analog.ctcss_squelch_ff(audio_rate, options.ctcss)
    self.connect(demod, ctcss)
```

**Output Resampling**

If the sound card requires a different rate than the demodulator output:
```python
if options.output_rate != audio_rate:
    out_gcd = math.gcd(audio_rate, options.output_rate)
    out_interp = options.output_rate // out_gcd
    out_decim = audio_rate // out_gcd
    rsamp = filter.rational_resampler_fff(out_interp, out_decim)
```

**Sources:** [gr-uhd/apps/uhd_rx_nogui:175-187]()

### Command-Line Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `-a, --args` | `str` | No | UHD device address |
| `--spec` | `str` | No | Subdevice specification |
| `-A, --antenna` | `str` | No | Antenna selection |
| `-f, --frequency` | `float` | Yes | Receive frequency |
| `-c, --calibration` | `float` | No | Frequency calibration offset |
| `-g, --gain` | `float` | No | RF gain (default: midpoint) |
| `-m, --modulation` | `choice` | Yes | Modulation type (AM/FM/WFM) |
| `-o, --output-rate` | `float` | No | Audio output rate (default: 32000) |
| `-r, --rf-squelch` | `float` | No | RF squelch threshold in dB (default: -50) |
| `-p, --ctcss` | `float` | No | CTCSS tone frequency |
| `-O, --audio-output` | `str` | No | Audio device name (default: "default") |
| `--show-async-msg` | `flag` | No | Show UHD async messages |

**Sources:** [gr-uhd/apps/uhd_rx_nogui:210-244]()

## Example Applications

### freq_hopping.py: Frequency Hopping Transmitter

This example demonstrates advanced UHD features including timed commands and frequency hopping using stream tags.

**Architecture**

```mermaid
graph TB
    subgraph "FrequencyHopperSrc hier_block"
        input["Input signal"]
        tag_source["blocks.vector_source_c<br/>Tag generator<br/>tx_time, tx_command, packet_len"]
        mult["blocks.multiply_cc<br/>Apply tags to signal"]
    end
    
    subgraph "Tag Types"
        gain_tag["tx_command tag<br/>Set gain at start"]
        tune_tags["tx_command tags<br/>freq or lo_freq+dsp_freq<br/>Per-burst frequency"]
        time_tags["tx_time tags<br/>Timed TX commands"]
        length_tags["packet_len tags<br/>Burst boundaries"]
    end
    
    subgraph "Output"
        usrp_sink["uhd.usrp_sink<br/>Processes tags for<br/>timed frequency hops"]
    end
    
    input --> mult
    tag_source --> mult
    mult --> usrp_sink
    
    gain_tag -.Embedded in.-> tag_source
    tune_tags -.Embedded in.-> tag_source
    time_tags -.Embedded in.-> tag_source
    length_tags -.Embedded in.-> tag_source
```

**Sources:** [gr-uhd/examples/python/freq_hopping.py:79-160]()

### Frequency Hopping Mechanism

The application generates a hop sequence and attaches tags at burst boundaries:

```python
# Generate random hop sequence
self.hop_sequence = [lowest_frequency + n * freq_delta 
                     for n in range(n_channels)]
numpy.random.shuffle(self.hop_sequence)
self.hop_sequence = [self.hop_sequence[x % n_channels] 
                     for x in range(n_bursts)]

# Create tune tag for each burst
for i in range(len(self.hop_sequence)):
    tune_tag = gr.tag_t()
    tune_tag.offset = i * burst_length
    tune_tag.key = pmt.string_to_symbol('tx_command')
    tune_tag.value = pmt.to_pmt({'freq': self.hop_sequence[i]})
```

**Tuning Modes**

1. **RF Tuning** (default): Changes actual LO frequency
   ```python
   tune_tag.value = pmt.to_pmt({'freq': freq})
   ```

2. **DSP Tuning** (`--dsp` flag): Changes only digital frequency
   ```python
   tune_tag.value = pmt.to_pmt({
       'lo_freq': base_freq, 
       'dsp_freq': base_freq - target_freq
   })
   ```

3. **Post-Tuning** (`--post-tuning` flag): Places tune tag at end of previous burst for faster settling

**Sources:** [gr-uhd/examples/python/freq_hopping.py:98-142]()

### Timed Commands

Each burst includes a `tx_time` tag to ensure precise transmission timing:

```python
time = pmt.cons(
    pmt.from_uint64(int(base_time + i * hop_time + 0.01)),
    pmt.from_double((base_time + i * hop_time + 0.01) % 1),
)
time_tag = gr.tag_t()
time_tag.offset = i * burst_length
time_tag.key = pmt.string_to_symbol('tx_time')
time_tag.value = pmt.make_tuple(pmt.car(time), pmt.cdr(time))
```

The USRP hardware executes these commands at the specified absolute time, ensuring synchronized frequency hops across multiple devices.

**Sources:** [gr-uhd/examples/python/freq_hopping.py:122-155]()

### Application Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-i, --input-file` | `str` | `None` | File with samples (else uses sinusoid) |
| `-a, --args` | `str` | `""` | UHD device address |
| `--spec` | `str` | `""` | Subdevice spec |
| `--antenna` | `str` | `""` | Antenna selection |
| `--gain` | `float` | `None` | USRP gain (default: midpoint) |
| `-r, --rate` | `float` | `1e6` | Sampling rate |
| `-N, --samp-per-burst` | `int` | `10000` | Samples per burst |
| `-t, --hop-time` | `float` | `1000` | Time between hops (ms) |
| `-f, --freq` | `float` | `2.45e9` | Base (middle) frequency |
| `--dsp` | `flag` | `False` | DSP tuning only |
| `-d, --freq-delta` | `float` | `1e6` | Channel spacing |
| `-c, --num-channels` | `int` | `5` | Number of hop channels |
| `-B, --num-bursts` | `int` | `30` | Total number of bursts |
| `-p, --post-tuning` | `flag` | `False` | Tune after TX (faster) |
| `-v, --verbose` | `count` | `0` | Verbosity level |

**Sources:** [gr-uhd/examples/python/freq_hopping.py:23-76]()

## Utility Modules

### msgq_runner: Message Queue Handler

The `msgq_runner` class provides a threaded wrapper for processing GNU Radio message queues asynchronously:

```python
class msgq_runner(threading.Thread):
    def __init__(self, msgq, callback, exit_on_error=False):
        # ...
        self.start()
    
    def run(self):
        while not self._done:
            msg = self._msgq.delete_head()  # Blocking read
            if msg.type() != 0:
                self.stop()
            else:
                try:
                    self._callback(msg)
                except Exception as e:
                    if self._exit_on_error:
                        self._exit_error = e
                        self.stop()
```

**Usage Pattern** (from UHDApp):

```python
if options.show_async_msg:
    self.async_msgq = gr.msg_queue(0)
    self.async_src = uhd.amsg_source("", self.async_msgq)
    self.async_rcv = uhd.msgq_runner(self.async_msgq, self.async_callback)

def async_callback(self, msg):
    metadata = self.async_src.msg_to_async_metadata_t(msg)
    print("Channel: {} Time: {} Event: {}".format(
        metadata.channel, metadata.time_spec.get_real_secs(), 
        metadata.event_code))
```

**Sources:** [gr-uhd/apps/msgq_runner.py:1-72](), [gr-uhd/apps/uhd_app.py:129-139](), [gr-uhd/apps/uhd_app.py:277-281]()

## Application Deployment

All UHD applications are installed as executable scripts to the GNU Radio runtime directory:

```cmake
gr_python_install(
    FILES uhd_siggen_base.py uhd_app.py msgq_runner.py
    DESTINATION ${GR_PYTHON_DIR}/gnuradio/uhd
)

gr_python_install(
    PROGRAMS uhd_fft uhd_rx_cfile uhd_siggen uhd_siggen_gui uhd_rx_nogui
    DESTINATION ${GR_RUNTIME_DIR}
)
```

The applications are marked as executable and include shebang lines (`#!/usr/bin/env python3`), allowing them to be run directly from the command line after installation.

**Sources:** [gr-uhd/apps/CMakeLists.txt:1-18]()

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h](gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h)
- [gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/form_menus.h](gr-qtgui/include/gnuradio/qtgui/form_menus.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h](gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_c.h](gr-qtgui/include/gnuradio/qtgui/sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_f.h](gr-qtgui/include/gnuradio/qtgui/sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h](gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_c.h](gr-qtgui/include/gnuradio/qtgui/time_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_f.h](gr-qtgui/include/gnuradio/qtgui/time_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/timedisplayform.h](gr-qtgui/include/gnuradio/qtgui/timedisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/utils.h](gr-qtgui/include/gnuradio/qtgui/utils.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h](gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc](gr-qtgui/lib/ConstellationDisplayPlot.cc)
- [gr-qtgui/lib/FrequencyDisplayPlot.cc](gr-qtgui/lib/FrequencyDisplayPlot.cc)
- [gr-qtgui/lib/SpectrumGUIClass.cc](gr-qtgui/lib/SpectrumGUIClass.cc)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc](gr-qtgui/lib/TimeDomainDisplayPlot.cc)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc](gr-qtgui/lib/WaterfallDisplayPlot.cc)
- [gr-qtgui/lib/const_sink_c_impl.cc](gr-qtgui/lib/const_sink_c_impl.cc)
- [gr-qtgui/lib/constellationdisplayform.cc](gr-qtgui/lib/constellationdisplayform.cc)
- [gr-qtgui/lib/freq_sink_c_impl.cc](gr-qtgui/lib/freq_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_c_impl.h](gr-qtgui/lib/freq_sink_c_impl.h)
- [gr-qtgui/lib/freq_sink_f_impl.cc](gr-qtgui/lib/freq_sink_f_impl.cc)
- [gr-qtgui/lib/freq_sink_f_impl.h](gr-qtgui/lib/freq_sink_f_impl.h)
- [gr-qtgui/lib/freqdisplayform.cc](gr-qtgui/lib/freqdisplayform.cc)
- [gr-qtgui/lib/histogram_sink_f_impl.cc](gr-qtgui/lib/histogram_sink_f_impl.cc)
- [gr-qtgui/lib/qtgui_util.cc](gr-qtgui/lib/qtgui_util.cc)
- [gr-qtgui/lib/sink_c_impl.cc](gr-qtgui/lib/sink_c_impl.cc)
- [gr-qtgui/lib/sink_c_impl.h](gr-qtgui/lib/sink_c_impl.h)
- [gr-qtgui/lib/sink_f_impl.cc](gr-qtgui/lib/sink_f_impl.cc)
- [gr-qtgui/lib/sink_f_impl.h](gr-qtgui/lib/sink_f_impl.h)
- [gr-qtgui/lib/spectrumUpdateEvents.cc](gr-qtgui/lib/spectrumUpdateEvents.cc)
- [gr-qtgui/lib/spectrumdisplayform.cc](gr-qtgui/lib/spectrumdisplayform.cc)
- [gr-qtgui/lib/time_raster_sink_b_impl.cc](gr-qtgui/lib/time_raster_sink_b_impl.cc)
- [gr-qtgui/lib/time_raster_sink_f_impl.cc](gr-qtgui/lib/time_raster_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.cc](gr-qtgui/lib/time_sink_c_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.h](gr-qtgui/lib/time_sink_c_impl.h)
- [gr-qtgui/lib/time_sink_f_impl.cc](gr-qtgui/lib/time_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_f_impl.h](gr-qtgui/lib/time_sink_f_impl.h)
- [gr-qtgui/lib/timedisplayform.cc](gr-qtgui/lib/timedisplayform.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc](gr-qtgui/lib/waterfall_sink_c_impl.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.h](gr-qtgui/lib/waterfall_sink_c_impl.h)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc](gr-qtgui/lib/waterfall_sink_f_impl.cc)
- [gr-qtgui/lib/waterfall_sink_f_impl.h](gr-qtgui/lib/waterfall_sink_f_impl.h)
- [gr-qtgui/lib/waterfalldisplayform.cc](gr-qtgui/lib/waterfalldisplayform.cc)
- [gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h](gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h)
- [gr-qtgui/python/qtgui/bindings/sink_c_python.cc](gr-qtgui/python/qtgui/bindings/sink_c_python.cc)

</details>



GNU Radio provides a suite of visualization components that allow real-time monitoring and analysis of signals. These components are built using the Qt GUI framework and provide interactive displays for different signal representations. This page documents the architecture, features, and implementation details of the visualization components available in GNU Radio.

## Overview

The GNU Radio visualization components consist of several types of displays that can be used to visualize signals in different domains:

1. **Frequency Domain** - Display spectral content of signals (FFT plots)
2. **Time Domain** - Display signal amplitude over time
3. **Waterfall** - Display spectral content over time using a color-mapped 2D plot
4. **Constellation** - Display complex signals as points in the complex plane

Each visualization type is implemented as a GNU Radio block (sink) that can be connected to a flowgraph. The visualization blocks are designed to be high-performance, with optimized FFT calculations and efficient display updates.

## Architecture

The visualization components follow a layered architecture to separate signal processing, data preparation, and display rendering.

```mermaid
graph TD
    subgraph "GNU Radio Blocks (Top Level)"
        FreqSinkC["freq_sink_c"]
        FreqSinkF["freq_sink_f"]
        TimeSinkC["time_sink_c"]
        TimeSinkF["time_sink_f"]
        WaterSinkC["waterfall_sink_c"]
        WaterSinkF["waterfall_sink_f"]
        ConstSinkC["const_sink_c"]
    end
    
    subgraph "Display Forms (Middle Layer)"
        FreqForm["FreqDisplayForm"]
        TimeForm["TimeDisplayForm"]
        WaterForm["WaterfallDisplayForm"]
        ConstForm["ConstellationDisplayForm"]
    end
    
    subgraph "Display Plots (Rendering Layer)"
        FreqPlot["FrequencyDisplayPlot"]
        TimePlot["TimeDomainDisplayPlot"]
        WaterPlot["WaterfallDisplayPlot"]
        ConstPlot["ConstellationDisplayPlot"]
    end
    
    FreqSinkC --> FreqForm
    FreqSinkF --> FreqForm
    TimeSinkC --> TimeForm
    TimeSinkF --> TimeForm
    WaterSinkC --> WaterForm
    WaterSinkF --> WaterForm
    ConstSinkC --> ConstForm
    
    FreqForm --> FreqPlot
    TimeForm --> TimePlot
    WaterForm --> WaterPlot
    ConstForm --> ConstPlot
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_f_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc)
- [gr-qtgui/lib/time_sink_f_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_f_impl.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_f_impl.cc)
- [gr-qtgui/lib/const_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc)

### Common Design Pattern

Each visualization component follows a common pattern:

1. **Sink Block**: A GNU Radio block that takes input samples, processes them, and sends them to the display. These are implemented as classes that inherit from `gr::sync_block`.

2. **Display Form**: A Qt widget that provides the UI frame, menus, and control panel for the display. It serves as a container for the display plot.

3. **Display Plot**: A Qt widget based on Qwt that renders the actual data visualization.

```mermaid
graph TD
    subgraph "Component Implementation Pattern"
        SinkBlock["Sink Block<br/>(gr::sync_block)"]
        DisplayForm["Display Form<br/>(QWidget)"]
        DisplayPlot["Display Plot<br/>(QwtPlot)"]
        Data["Input Data"]
        User["User Interaction"]
        
        Data -->|"Processed via FFT,<br/>averaging, etc."| SinkBlock
        SinkBlock -->|"Updates via<br/>Events"| DisplayForm
        DisplayForm -->|"Contains and<br/>configures"| DisplayPlot
        User -->|"Adjusts parameters<br/>via menus/controls"| DisplayForm
        DisplayForm -->|"Updates settings"| SinkBlock
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/FrequencyDisplayPlot.cc:61-191](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/FrequencyDisplayPlot.cc#L61-L191)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc:72-147](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/TimeDomainDisplayPlot.cc#L72-L147)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc:98-180](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/WaterfallDisplayPlot.cc#L98-L180)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc:43-96](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/ConstellationDisplayPlot.cc#L43-L96)

## Frequency Domain Display

The frequency domain display shows the power spectrum of a signal, allowing users to visualize the frequency components present in the signal.

### Features
- FFT-based spectrum analysis with configurable FFT size
- Adjustable averaging to smooth the display
- Multiple FFT window types (Hamming, Hann, Blackman, etc.)
- Max-hold and min-hold traces
- Configurable axis scales and units
- Trigger modes (free-running, level-based, tag-based)
- Support for PDU message input

### Implementation

The implementation is split between the sink block (`freq_sink_c`/`freq_sink_f`), the display form (`FreqDisplayForm`), and the display plot (`FrequencyDisplayPlot`).

The sink block performs the following operations:
1. Collect input samples
2. Apply a window function
3. Perform FFT using FFTW library
4. Calculate power spectral density
5. Apply averaging if enabled
6. Send data to the display form for visualization

```mermaid
graph TD
    subgraph "Frequency Display Data Flow"
        Input["Input Samples"]
        Window["Apply Window<br/>(buildwindow())"]
        FFT["Perform FFT<br/>(d_fft->execute())"]
        PSD["Calculate PSD<br/>(volk_32fc_s32f_x2_power_spectral_density_32f)"]
        Shift["FFT Shift<br/>(d_fft_shift.shift())"]
        Average["Apply Averaging<br/>(d_fftavg)"]
        Event["Create Update Event"]
        Display["Update Display Plot"]
        
        Input --> Window
        Window --> FFT
        FFT --> PSD
        PSD --> Shift
        Shift --> Average
        Average --> Event
        Event --> Display
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:335-349](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L335-L349)
- [gr-qtgui/lib/freq_sink_f_impl.cc:336-352](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_f_impl.cc#L336-L352)
- [gr-qtgui/lib/FrequencyDisplayPlot.cc:184-355](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/FrequencyDisplayPlot.cc#L184-L355)

## Time Domain Display

The time domain display shows signal amplitude over time, similar to an oscilloscope display.

### Features
- Configurable time axis span
- Multiple trace support for visualizing multiple signals
- Trigger modes (free-running, level-based, tag-based)
- Support for complex and real-valued signals
- Tag markers to visualize metadata tags
- Stem plot mode for discrete-time signals
- Semi-log plotting options

### Implementation

The time domain display consists of the sink block (`time_sink_c`/`time_sink_f`), the display form (`TimeDisplayForm`), and the display plot (`TimeDomainDisplayPlot`).

For complex signals, the plot shows both real and imaginary components. For real signals, it directly plots the signal amplitude.

```mermaid
graph TD
    subgraph "Time Display Implementation"
        CollectSamples["Collect Input Samples"]
        Trigger["Check Trigger Conditions"]
        PrepareData["Prepare Data for Display"]
        UpdateGUI["Update GUI<br/>(TimeUpdateEvent)"]
        HandleTags["Process & Display Tags"]
        
        CollectSamples --> Trigger
        Trigger -->|"Triggered"| PrepareData
        PrepareData --> UpdateGUI
        PrepareData --> HandleTags
        HandleTags --> UpdateGUI
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/time_sink_c_impl.cc:495-564](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L495-L564)
- [gr-qtgui/lib/time_sink_f_impl.cc:482-550](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_f_impl.cc#L482-L550)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc:158-220](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/TimeDomainDisplayPlot.cc#L158-L220)

## Waterfall Display

The waterfall display shows the frequency spectrum over time using a color-mapped 2D plot. The x-axis represents frequency, the y-axis represents time, and the color represents signal intensity.

### Features
- Adjustable color map types
- Configurable intensity range
- Customizable update rate
- Frequency and time axis scaling
- Multiple input support for comparing different signals
- FFT-based spectral analysis with configurable parameters

### Implementation

The waterfall display consists of the sink block (`waterfall_sink_c`/`waterfall_sink_f`), the display form (`WaterfallDisplayForm`), and the display plot (`WaterfallDisplayPlot`).

The implementation uses QwtPlotSpectrogram for efficient rendering of the waterfall display. New data is added to the top of the display, and older data scrolls down over time.

```mermaid
graph TD
    subgraph "Waterfall Display Implementation"
        FFTProcess["Process FFT<br/>(as in Frequency Display)"]
        AddNewRow["Add New Row to Waterfall Data"]
        ShiftRows["Shift Existing Rows Down"]
        UpdateColorMap["Apply Color Mapping"]
        RenderDisplay["Render Display"]
        
        FFTProcess --> AddNewRow
        AddNewRow --> ShiftRows
        ShiftRows --> UpdateColorMap
        UpdateColorMap --> RenderDisplay
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:248-262](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L248-L262)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc:247-261](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_f_impl.cc#L247-L261)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc:226-312](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/WaterfallDisplayPlot.cc#L226-L312)

## Constellation Display

The constellation display shows complex-valued signals as points in the complex plane, with the real part on the x-axis and the imaginary part on the y-axis. This is particularly useful for visualizing digitally modulated signals.

### Features
- Real-time plotting of complex signal points
- Configurable axis scales
- Customizable markers and colors
- Trigger modes for synchronization
- Zooming and panning capabilities

### Implementation

The constellation display consists of the sink block (`const_sink_c`), the display form (`ConstellationDisplayForm`), and the display plot (`ConstellationDisplayPlot`).

```mermaid
graph TD
    subgraph "Constellation Display Implementation"
        CollectSamples["Collect Complex Samples"]
        SeparateComponents["Separate Real & Imaginary Parts"]
        ApplyTrigger["Apply Trigger (if enabled)"]
        PlotPoints["Plot Points on Complex Plane"]
        
        CollectSamples --> SeparateComponents
        SeparateComponents --> ApplyTrigger
        ApplyTrigger --> PlotPoints
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/const_sink_c_impl.cc:66-91](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc#L66-L91)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc:43-96](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/ConstellationDisplayPlot.cc#L43-L96)

## Common Feature Set

All visualization components share a common set of features and interfaces:

### Common Properties

| Feature | Description | Implemented In |
|---------|-------------|----------------|
| Update Rate | Controls how often the display is updated | All components |
| Title | Custom title for the display | All components |
| Line Colors | Customizable colors for plot lines | All components |
| Line Styles | Customizable styles for plot lines | All components |
| Axis Labels | Customizable axis labels | All components |
| Grid | Toggleable grid display | All components |
| Control Panel | Optional panel for adjusting display parameters | All components |
| Menu System | Context menu for configuration | All components |
| Triggers | Various trigger modes (free, level, tag) | Frequency, Time, Constellation |
| PDU Handling | Support for processing PDU messages | All components |

### Common Methods

These methods are available in all visualization sink blocks:

```
set_update_time(double t)       - Set update rate in seconds
set_title(const std::string&)   - Set the plot title
set_line_label(unsigned int, const std::string&) - Set label for a specific line
set_line_color(unsigned int, const std::string&) - Set color for a specific line
set_line_width(unsigned int, int) - Set line width
set_line_style(unsigned int, int) - Set line style (solid, dashed, etc.)
set_size(int width, int height) - Set widget size
enable_menu(bool)               - Enable/disable context menu
enable_grid(bool)               - Enable/disable grid
enable_axis_labels(bool)        - Enable/disable axis labels
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:187-199](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L187-L199)
- [gr-qtgui/lib/time_sink_c_impl.cc:132-144](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L132-L144)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:172-184](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L172-L184)
- [gr-qtgui/lib/const_sink_c_impl.cc:113-125](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc#L113-L125)

## Data Flow and Event Handling

The Qt GUI visualization components use an event-based system to update the displays without blocking the signal processing flow.

```mermaid
sequenceDiagram
    participant Flowgraph as "GNU Radio Flowgraph"
    participant SinkBlock as "Sink Block"
    participant EventQueue as "Event Queue"
    participant QApp as "QApplication"
    participant DisplayForm as "Display Form"
    participant DisplayPlot as "Display Plot"
    
    Flowgraph->>SinkBlock: Process Samples
    SinkBlock->>SinkBlock: Process Data (FFT, etc.)
    SinkBlock->>EventQueue: Post Update Event
    QApp->>EventQueue: Poll for Events
    EventQueue->>DisplayForm: Deliver Update Event
    DisplayForm->>DisplayPlot: Update Plot Data
    DisplayPlot->>DisplayPlot: Render
    
    DisplayForm-->>SinkBlock: User Settings Changes
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:508-566](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L508-L566)
- [gr-qtgui/lib/freqdisplayform.cc:136-149](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freqdisplayform.cc#L136-L149)
- [gr-qtgui/lib/timedisplayform.cc:232-246](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/timedisplayform.cc#L232-L246)

## Optimization Techniques

The visualization components use several optimization techniques to maintain high performance while processing and displaying high-bandwidth signals:

1. **VOLK Library**: Uses optimized vector operations through the VOLK (Vector-Optimized Library of Kernels) library for efficient FFT and signal processing.

2. **Update Rate Control**: Displays are updated at a controlled rate, regardless of the sample rate, to avoid excessive GUI updates.

3. **Memory Management**: Pre-allocated buffers are used to avoid dynamic memory allocations during signal processing.

4. **Efficient FFT**: Uses FFTW library for high-performance FFT calculations.

5. **Thread Safety**: Uses mutex locks to ensure thread safety when updating from the worker thread to the GUI thread.

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:73-89](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L73-L89)
- [gr-qtgui/lib/time_sink_c_impl.cc:73-85](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L73-L85)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:62-72](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L62-L72)

## Using Visualization Components

To use a visualization component in a GNU Radio flowgraph, simply instantiate the appropriate sink block and connect it to your signal source. The sink blocks can be created using their `make` static methods, which return a shared pointer to the block.

The sink blocks are designed to be used in either a Python or C++ flowgraph. In GNU Radio Companion (GRC), these blocks are available in the Qt GUI category.

Example block parameters for the frequency sink:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| FFT Size | Number of points in the FFT | 1024 |
| Window Type | FFT window function | Blackman-Harris |
| Center Frequency | Center frequency in Hz | 0 |
| Bandwidth | Span of the x-axis in Hz | Samp Rate |
| Update Rate | Display update period in seconds | 0.1 |
| Number of Inputs | Number of input connections | 1 |

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:30-95](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L30-L95)
- [gr-qtgui/lib/time_sink_c_impl.cc:30-86](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L30-L86)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:29-86](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L29-L86)
- [gr-qtgui/lib/const_sink_c_impl.cc:27-64](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc#L27-L64)

## Extension and Customization

The visualization components are designed to be extensible and customizable. Developers can create new visualization types by following the existing pattern:

1. Create a new display plot class that inherits from `DisplayPlot`
2. Create a new display form class that inherits from `DisplayForm`
3. Create a new sink block class that inherits from `sync_block`
4. Implement the necessary signal processing and data handling logic

The separation of concerns between the sink block, display form, and display plot makes it easy to extend and modify the visualization capabilities.

Sources:
- [gr-qtgui/lib/FrequencyDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/FrequencyDisplayPlot.cc)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/TimeDomainDisplayPlot.cc)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/WaterfallDisplayPlot.cc)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/ConstellationDisplayPlot.cc)

---

# Page: Qt GUI Display Architecture

# Qt GUI Display Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h](gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h)
- [gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/form_menus.h](gr-qtgui/include/gnuradio/qtgui/form_menus.h)
- [gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h](gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h](gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/timedisplayform.h](gr-qtgui/include/gnuradio/qtgui/timedisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/utils.h](gr-qtgui/include/gnuradio/qtgui/utils.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h](gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc](gr-qtgui/lib/ConstellationDisplayPlot.cc)
- [gr-qtgui/lib/FrequencyDisplayPlot.cc](gr-qtgui/lib/FrequencyDisplayPlot.cc)
- [gr-qtgui/lib/SpectrumGUIClass.cc](gr-qtgui/lib/SpectrumGUIClass.cc)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc](gr-qtgui/lib/TimeDomainDisplayPlot.cc)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc](gr-qtgui/lib/WaterfallDisplayPlot.cc)
- [gr-qtgui/lib/constellationdisplayform.cc](gr-qtgui/lib/constellationdisplayform.cc)
- [gr-qtgui/lib/freqdisplayform.cc](gr-qtgui/lib/freqdisplayform.cc)
- [gr-qtgui/lib/qtgui_util.cc](gr-qtgui/lib/qtgui_util.cc)
- [gr-qtgui/lib/spectrumUpdateEvents.cc](gr-qtgui/lib/spectrumUpdateEvents.cc)
- [gr-qtgui/lib/spectrumdisplayform.cc](gr-qtgui/lib/spectrumdisplayform.cc)
- [gr-qtgui/lib/timedisplayform.cc](gr-qtgui/lib/timedisplayform.cc)
- [gr-qtgui/lib/waterfalldisplayform.cc](gr-qtgui/lib/waterfalldisplayform.cc)

</details>



## Purpose and Scope

This page documents the Qt-based visualization architecture in GNU Radio's `gr-qtgui` module. It covers the multi-layer display system that provides real-time plotting capabilities for signal processing data, including frequency domain (PSD), time domain, waterfall, and constellation displays. For information about the sink blocks that feed data into these displays, see [Qt GUI Sink Blocks](#6.2). For details on user interaction features like triggers and click-to-tune, see [GUI Interaction and Triggers](#6.3).

## Architecture Overview

The Qt GUI display system consists of four primary layers that separate data presentation concerns from rendering and user interaction:

```mermaid
graph TB
    subgraph "Display Form Layer"
        SpectrumDisplayForm["SpectrumDisplayForm<br/>(Multiple plot types)"]
        TimeDisplayForm["TimeDisplayForm<br/>(Time domain UI)"]
        FreqDisplayForm["FreqDisplayForm<br/>(Frequency domain UI)"]
        WaterfallDisplayForm["WaterfallDisplayForm<br/>(Waterfall UI)"]
        ConstellationDisplayForm["ConstellationDisplayForm<br/>(Constellation UI)"]
    end
    
    subgraph "Display Plot Layer"
        FrequencyDisplayPlot["FrequencyDisplayPlot<br/>(PSD rendering)"]
        WaterfallDisplayPlot["WaterfallDisplayPlot<br/>(Spectrogram rendering)"]
        TimeDomainDisplayPlot["TimeDomainDisplayPlot<br/>(Waveform rendering)"]
        ConstellationDisplayPlot["ConstellationDisplayPlot<br/>(I/Q rendering)"]
    end
    
    subgraph "Qwt Plotting Library"
        QwtPlot["QwtPlot<br/>(Base plotting)"]
        QwtPlotCurve["QwtPlotCurve<br/>(Line plots)"]
        QwtPlotSpectrogram["QwtPlotSpectrogram<br/>(2D intensity plots)"]
        QwtPlotMarker["QwtPlotMarker<br/>(Markers/annotations)"]
    end
    
    subgraph "Interaction Layer"
        QwtPlotZoomer["Custom Zoomer Classes<br/>(Mouse tracking)"]
        QwtPlotPicker["QwtDblClickPlotPicker<br/>(Click-to-tune)"]
    end
    
    subgraph "Event System"
        SpectrumUpdateEvent["SpectrumUpdateEvent"]
        TimeUpdateEvent["TimeUpdateEvent"]
        FreqUpdateEvent["FreqUpdateEvent"]
        WaterfallUpdateEvent["WaterfallUpdateEvent"]
    end
    
    SpectrumDisplayForm --> FrequencyDisplayPlot
    SpectrumDisplayForm --> WaterfallDisplayPlot
    SpectrumDisplayForm --> TimeDomainDisplayPlot
    SpectrumDisplayForm --> ConstellationDisplayPlot
    
    TimeDisplayForm --> TimeDomainDisplayPlot
    FreqDisplayForm --> FrequencyDisplayPlot
    WaterfallDisplayForm --> WaterfallDisplayPlot
    ConstellationDisplayForm --> ConstellationDisplayPlot
    
    FrequencyDisplayPlot --> QwtPlot
    WaterfallDisplayPlot --> QwtPlot
    TimeDomainDisplayPlot --> QwtPlot
    ConstellationDisplayPlot --> QwtPlot
    
    QwtPlot --> QwtPlotCurve
    QwtPlot --> QwtPlotSpectrogram
    QwtPlot --> QwtPlotMarker
    
    FrequencyDisplayPlot --> QwtPlotZoomer
    WaterfallDisplayPlot --> QwtPlotZoomer
    TimeDomainDisplayPlot --> QwtPlotZoomer
    ConstellationDisplayPlot --> QwtPlotZoomer
    
    QwtPlot --> QwtPlotPicker
    
    SpectrumUpdateEvent -.posted to.-> SpectrumDisplayForm
    TimeUpdateEvent -.posted to.-> TimeDisplayForm
    FreqUpdateEvent -.posted to.-> FreqDisplayForm
    WaterfallUpdateEvent -.posted to.-> WaterfallDisplayForm
```

**Sources:** [gr-qtgui/lib/FrequencyDisplayPlot.cc:61-191](), [gr-qtgui/lib/WaterfallDisplayPlot.cc:98-161](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:72-148](), [gr-qtgui/lib/ConstellationDisplayPlot.cc:78-136](), [gr-qtgui/lib/spectrumdisplayform.cc:23-106]()

## Display Plot Classes

Display plot classes inherit from `DisplayPlot` (which extends `QwtPlot`) and implement the actual rendering of signal data. Each plot type handles domain-specific data visualization.

### Class Hierarchy

| Plot Class | Purpose | Key Qwt Components | Data Type |
|------------|---------|-------------------|-----------|
| `FrequencyDisplayPlot` | Power spectral density visualization | `QwtPlotCurve`, `QwtPlotMarker` | Double array (magnitude) |
| `WaterfallDisplayPlot` | Spectrogram with time history | `QwtPlotSpectrogram`, `WaterfallData` | Double array (magnitude) |
| `TimeDomainDisplayPlot` | Time-domain waveforms | `QwtPlotCurve`, `QwtPlotMarker` (tags) | Double arrays (real/imag) |
| `ConstellationDisplayPlot` | I/Q constellation diagram | `QwtPlotCurve` (scatter) | Double arrays (I and Q) |

### FrequencyDisplayPlot Architecture

```mermaid
graph TB
    subgraph "FrequencyDisplayPlot Components"
        FDP["FrequencyDisplayPlot"]
        
        subgraph "Plot Curves"
            MainCurves["d_plot_curve[]<br/>(Main data curves)"]
            MaxCurve["d_max_fft_plot_curve<br/>(Max hold)"]
            MinCurve["d_min_fft_plot_curve<br/>(Min hold)"]
        end
        
        subgraph "Markers"
            PeakMarker["d_marker_peak_amplitude<br/>(Peak indicator)"]
            NoiseMarker["d_marker_noise_floor_amplitude<br/>(Noise floor)"]
            IntensityMarkers["d_upper/lower_intensity_marker<br/>(Intensity bounds)"]
            CFMarker["d_marker_cf<br/>(Center frequency)"]
            TriggerMarker["d_trigger_line<br/>(Trigger level)"]
        end
        
        subgraph "Data Buffers"
            XData["d_xdata<br/>(Frequency bins)"]
            YData["d_ydata[]<br/>(Magnitude per plot)"]
            MaxData["d_max_fft_data<br/>(Max hold buffer)"]
            MinData["d_min_fft_data<br/>(Min hold buffer)"]
        end
        
        subgraph "Zoomer"
            FreqZoomer["FreqDisplayZoomer<br/>(Custom tracker text)"]
        end
    end
    
    FDP --> MainCurves
    FDP --> MaxCurve
    FDP --> MinCurve
    FDP --> PeakMarker
    FDP --> NoiseMarker
    FDP --> IntensityMarkers
    FDP --> CFMarker
    FDP --> TriggerMarker
    FDP --> FreqZoomer
    
    MainCurves -.uses.-> XData
    MainCurves -.uses.-> YData
    MaxCurve -.uses.-> MaxData
    MinCurve -.uses.-> MinData
```

The `FrequencyDisplayPlot` maintains multiple plot curves for simultaneous display of different data streams and features:

- **Main data curves** (`d_plot_curve[]`): Array of `QwtPlotCurve` objects for plotting magnitude data from multiple inputs [gr-qtgui/lib/FrequencyDisplayPlot.cc:82-96]()
- **Min/Max hold curves**: Separate curves tracking minimum and maximum values across updates [gr-qtgui/lib/FrequencyDisplayPlot.cc:98-115]()
- **Markers**: `QwtPlotMarker` instances for annotating peak amplitude, noise floor, intensity levels, and trigger position [gr-qtgui/lib/FrequencyDisplayPlot.cc:117-153]()
- **Zoomer**: `FreqDisplayZoomer` extends `QwtPlotZoomer` to provide custom tracker text with frequency and magnitude units [gr-qtgui/lib/FrequencyDisplayPlot.cc:24-55]()

**Key Methods:**

- `plotNewData()`: Updates plot with new FFT magnitude data, calculates peak/noise floor, manages min/max hold [gr-qtgui/lib/FrequencyDisplayPlot.cc:278-355]()
- `setFrequencyRange()`: Configures frequency axis with center frequency, bandwidth, and display units [gr-qtgui/lib/FrequencyDisplayPlot.cc:214-253]()
- `_resetXAxisPoints()`: Recalculates frequency bin positions when FFT size or frequency range changes [gr-qtgui/lib/FrequencyDisplayPlot.cc:424-443]()

**Sources:** [gr-qtgui/lib/FrequencyDisplayPlot.cc:61-191](), [gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h:23-149]()

### WaterfallDisplayPlot Architecture

The `WaterfallDisplayPlot` uses `QwtPlotSpectrogram` to render time-frequency intensity data as a 2D color-coded image:

```mermaid
graph TB
    subgraph "WaterfallDisplayPlot Components"
        WDP["WaterfallDisplayPlot"]
        
        subgraph "Spectrogram Elements"
            Spectrograms["d_spectrogram[]<br/>(QwtPlotSpectrogram per input)"]
            DataObjects["d_data[]<br/>(WaterfallData instances)"]
        end
        
        subgraph "Color Mapping"
            ColorMaps["Color Map Types:<br/>MultiColor, WhiteHot,<br/>BlackHot, Incandescent,<br/>Sunset, Cool, UserDefined"]
        end
        
        subgraph "Axes"
            TimeScale["QwtTimeScaleDraw<br/>(Y-axis: time)"]
            FreqScale["FreqDisplayScaleDraw<br/>(X-axis: frequency)"]
        end
        
        subgraph "Zoomer"
            WaterfallZoomer["WaterfallZoomer<br/>(Time + Freq tracking)"]
        end
    end
    
    WDP --> Spectrograms
    WDP --> DataObjects
    WDP --> TimeScale
    WDP --> FreqScale
    WDP --> WaterfallZoomer
    
    Spectrograms --> ColorMaps
    Spectrograms -.uses.-> DataObjects
```

Key components:

- **Spectrogram objects** (`d_spectrogram[]`): One `QwtPlotSpectrogram` per input, each with independent alpha blending [gr-qtgui/lib/WaterfallDisplayPlot.cc:118-139]()
- **Data storage** (`d_data[]`): `WaterfallData` objects maintain circular buffers of FFT results across time [gr-qtgui/lib/WaterfallDisplayPlot.cc:119-120]()
- **Color maps**: Seven built-in intensity color maps plus user-defined RGB interpolation [gr-qtgui/lib/WaterfallDisplayPlot.cc:402-455]()
- **Dual scale draws**: `QwtTimeScaleDraw` for time axis, `FreqDisplayScaleDraw` for frequency axis [gr-qtgui/lib/WaterfallDisplayPlot.cc:112-116]()

**Key Methods:**

- `plotNewData()`: Adds new FFT data row to waterfall, handles both initial bulk load and incremental updates [gr-qtgui/lib/WaterfallDisplayPlot.cc:226-313]()
- `setIntensityColorMapType()`: Changes color mapping scheme and triggers replot [gr-qtgui/lib/WaterfallDisplayPlot.cc:402-455]()
- `setIntensityRange()`: Sets dB range for color mapping [gr-qtgui/lib/WaterfallDisplayPlot.cc:326-337]()

**Sources:** [gr-qtgui/lib/WaterfallDisplayPlot.cc:98-161](), [gr-qtgui/lib/WaterfallDisplayPlot.cc:226-313]()

### TimeDomainDisplayPlot Architecture

The `TimeDomainDisplayPlot` renders waveforms and stream tags:

- **Plot curves** (`d_plot_curve[]`): Array of curves for multiple channels (e.g., real/imaginary) [gr-qtgui/lib/TimeDomainDisplayPlot.cc:114-127]()
- **Tag markers** (`d_tag_markers[][]`): 2D vector of `QwtPlotMarker` for displaying GNU Radio stream tags as triangular symbols with labels [gr-qtgui/lib/TimeDomainDisplayPlot.cc:190-316]()
- **Trigger lines** (`d_trigger_lines[2]`): Horizontal and vertical markers for trigger level/position visualization [gr-qtgui/lib/TimeDomainDisplayPlot.cc:135-147]()

The tag rendering logic handles:
- Placement of triangular markers at tag positions
- Label text generation from tag key-value pairs
- Automatic positioning above/below waveform based on signal polarity
- Merging multiple tags at the same sample offset [gr-qtgui/lib/TimeDomainDisplayPlot.cc:246-312]()

**Sources:** [gr-qtgui/lib/TimeDomainDisplayPlot.cc:72-148](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:190-316]()

### ConstellationDisplayPlot Architecture

The `ConstellationDisplayPlot` uses a square canvas layout and scatter plot rendering:

- **Square canvas layout**: `SquareCanvasLayout` overrides `QwtPlotLayout` to maintain 1:1 aspect ratio [gr-qtgui/lib/ConstellationDisplayPlot.cc:23-54]()
- **Scatter curves**: `QwtPlotCurve` objects configured with `NoSymbol` line style and `Ellipse` markers for I/Q point rendering [gr-qtgui/lib/ConstellationDisplayPlot.cc:122-135]()
- **Equal axes**: X (in-phase) and Y (quadrature) axes automatically maintain equal scaling [gr-qtgui/lib/ConstellationDisplayPlot.cc:101-108]()

**Sources:** [gr-qtgui/lib/ConstellationDisplayPlot.cc:78-136](), [gr-qtgui/lib/ConstellationDisplayPlot.cc:171-222]()

## Display Form Classes

Display forms are `QWidget` subclasses that contain display plots, control panels, menus, and handle Qt custom events. They manage the interaction between user controls and plot updates.

### Form Hierarchy

```mermaid
graph LR
    DisplayForm["DisplayForm<br/>(Base class)"]
    
    SpectrumDisplayForm["SpectrumDisplayForm<br/>(Multi-tab UI)"]
    TimeDisplayForm["TimeDisplayForm<br/>(Time plots + controls)"]
    FreqDisplayForm["FreqDisplayForm<br/>(Freq plots + controls)"]
    WaterfallDisplayForm["WaterfallDisplayForm<br/>(Waterfall + controls)"]
    ConstellationDisplayForm["ConstellationDisplayForm<br/>(Constellation + controls)"]
    
    DisplayForm --> TimeDisplayForm
    DisplayForm --> FreqDisplayForm
    DisplayForm --> WaterfallDisplayForm
    DisplayForm --> ConstellationDisplayForm
    
    SpectrumDisplayForm -.contains.-> FrequencyDisplayPlot
    SpectrumDisplayForm -.contains.-> WaterfallDisplayPlot
    SpectrumDisplayForm -.contains.-> TimeDomainDisplayPlot
    SpectrumDisplayForm -.contains.-> ConstellationDisplayPlot
```

### SpectrumDisplayForm

The `SpectrumDisplayForm` is a composite form that provides a tabbed interface containing all four plot types. It's used by the legacy spectrum sink blocks:

**Layout structure:**
- Tabbed widget with frequency, waterfall, time, and constellation pages [gr-qtgui/lib/spectrumdisplayform.cc:33-37]()
- Each tab contains a corresponding display plot
- Control panel with FFT size selector, window type, averaging controls [gr-qtgui/lib/spectrumdisplayform.cc:70-76]()
- Intensity sliders for waterfall display [gr-qtgui/lib/spectrumdisplayform.cc:46-51]()

**Event handling:**
- `customEvent()` receives `SpectrumUpdateEvent` and routes data to active tab [gr-qtgui/lib/spectrumdisplayform.cc:323-353]()
- `newFrequencyData()` performs FFT shift, calculates peak/noise floor, updates averaging history [gr-qtgui/lib/spectrumdisplayform.cc:184-292]()
- Tab switching controls which plot receives updates to improve performance [gr-qtgui/lib/spectrumdisplayform.cc:254-284]()

**Sources:** [gr-qtgui/lib/spectrumdisplayform.cc:23-106](), [gr-qtgui/lib/spectrumdisplayform.cc:184-292]()

### TimeDisplayForm

Specialized form for time-domain visualization with trigger controls:

**Components:**
- Layout with `TimeDomainDisplayPlot` and optional control panel [gr-qtgui/lib/timedisplayform.cc:39-48]()
- Trigger menu with mode (Free/Auto/Normal/Tag), slope, level, delay, channel selection [gr-qtgui/lib/timedisplayform.cc:80-93]()
- N-points menu for adjusting display buffer size [gr-qtgui/lib/timedisplayform.cc:50-54]()
- Options for stem plot, semilog axes, tag marker visibility [gr-qtgui/lib/timedisplayform.cc:56-77]()

**Trigger logic:**
- Free mode: continuous display
- Auto mode: triggers on level crossing, auto-updates if no trigger
- Normal mode: waits for trigger before updating display
- Tag mode: triggers on specific stream tag key [gr-qtgui/lib/timedisplayform.cc:341-374]()

**Control panel integration:**
- Optional `TimeControlPanel` for interactive adjustment of view parameters [gr-qtgui/lib/timedisplayform.cc:173-215]()
- Buttons for axis zoom, range adjustment, trigger level control [gr-qtgui/lib/timedisplayform.cc:182-202]()

**Sources:** [gr-qtgui/lib/timedisplayform.cc:21-151](), [gr-qtgui/lib/timedisplayform.cc:341-374]()

### FreqDisplayForm

Form optimized for frequency-domain visualization:

**Features:**
- FFT averaging menu with presets (Off, High, Medium, Low, or custom values) [gr-qtgui/lib/freqdisplayform.cc:44-53]()
- FFT window type selection (Hamming, Hann, Blackman, etc.) [gr-qtgui/lib/freqdisplayform.cc:45-53]()
- Min/max hold toggle actions [gr-qtgui/lib/freqdisplayform.cc:63-70]()
- Y-axis range popup menus [gr-qtgui/lib/freqdisplayform.cc:55-61]()
- Trigger controls similar to time display [gr-qtgui/lib/freqdisplayform.cc:72-116]()

**Click-to-tune:**
- Emits `plotPointSelected` signal when user double-clicks on frequency plot [gr-qtgui/lib/freqdisplayform.cc:359-363]()
- Stores clicked frequency for retrieval by parent sink block [gr-qtgui/lib/freqdisplayform.cc:361-362]()

**Sources:** [gr-qtgui/lib/freqdisplayform.cc:18-137](), [gr-qtgui/lib/freqdisplayform.cc:359-363]()

## Data Flow and Event System

The display architecture uses Qt's custom event mechanism to pass data from signal processing threads to the GUI thread in a thread-safe manner.

### Event Class Hierarchy

```mermaid
graph TB
    QEvent["QEvent"]
    
    SpectrumUpdateEvent["SpectrumUpdateEvent<br/>(FFT + Time domain data)"]
    TimeUpdateEvent["TimeUpdateEvent<br/>(Time domain with tags)"]
    FreqUpdateEvent["FreqUpdateEvent<br/>(Frequency domain only)"]
    WaterfallUpdateEvent["WaterfallUpdateEvent<br/>(Waterfall data)"]
    ConstUpdateEvent["ConstUpdateEvent<br/>(I/Q constellation data)"]
    
    SpectrumWindowCaptionEvent["SpectrumWindowCaptionEvent<br/>(Title update)"]
    SpectrumFrequencyRangeEvent["SpectrumFrequencyRangeEvent<br/>(Freq range update)"]
    SpectrumWindowResetEvent["SpectrumWindowResetEvent<br/>(Display reset)"]
    
    QEvent --> SpectrumUpdateEvent
    QEvent --> TimeUpdateEvent
    QEvent --> FreqUpdateEvent
    QEvent --> WaterfallUpdateEvent
    QEvent --> ConstUpdateEvent
    QEvent --> SpectrumWindowCaptionEvent
    QEvent --> SpectrumFrequencyRangeEvent
    QEvent --> SpectrumWindowResetEvent
```

### Event Flow Pattern

The typical data flow from sink block to display:

```mermaid
sequenceDiagram
    participant SinkBlock as Sink Block<br/>(work thread)
    participant EventQueue as Qt Event Queue
    participant Form as Display Form<br/>(GUI thread)
    participant Plot as Display Plot
    participant Qwt as Qwt Rendering
    
    SinkBlock->>EventQueue: qApp->postEvent()<br/>(TimeUpdateEvent, etc.)
    Note over SinkBlock,EventQueue: Thread-safe posting
    
    EventQueue->>Form: customEvent()<br/>(Event delivery)
    Form->>Form: newData()<br/>(Extract data from event)
    Form->>Plot: plotNewData()<br/>(Pass arrays)
    
    Plot->>Plot: Update internal buffers<br/>(d_xdata, d_ydata, etc.)
    Plot->>Plot: Update curves/spectrograms<br/>(setRawSamples, etc.)
    Plot->>Qwt: replot()<br/>(Trigger redraw)
    
    Qwt->>Qwt: Render to canvas
```

### Event Data Structure

Each event type carries domain-specific data:

**TimeUpdateEvent** [gr-qtgui/lib/spectrumUpdateEvents.cc:131-177]():
- `_dataTimeDomainPoints`: Vector of double arrays (one per channel)
- `_tags`: Vector of tag vectors for annotation
- `_numTimeDomainDataPoints`: Buffer size

**FreqUpdateEvent** [gr-qtgui/lib/spectrumUpdateEvents.cc:182-215]():
- `_dataPoints`: Vector of double arrays containing magnitude values
- `_numDataPoints`: FFT bin count

**WaterfallUpdateEvent** [gr-qtgui/lib/spectrumUpdateEvents.cc:288-329]():
- `_dataPoints`: Vector of double arrays for waterfall row
- `_dataTimestamp`: High-resolution timestamp for time axis
- `_numDataPoints`: Number of frequency bins

**ConstUpdateEvent** [gr-qtgui/lib/spectrumUpdateEvents.cc:235-283]():
- `_realDataPoints`: Vector of I (in-phase) arrays
- `_imagDataPoints`: Vector of Q (quadrature) arrays
- `_numDataPoints`: Number of constellation points

**Sources:** [gr-qtgui/lib/spectrumUpdateEvents.cc:131-177](), [gr-qtgui/lib/spectrumUpdateEvents.cc:182-215](), [gr-qtgui/lib/spectrumUpdateEvents.cc:288-329]()

## User Interaction Layer

The interaction layer provides zooming, panning, and click-to-tune capabilities through custom `QwtPlotZoomer` and `QwtPlotPicker` subclasses.

### Zoomer Classes

Each display plot type has a custom zoomer that provides context-appropriate tracker text:

| Zoomer Class | Parent Plot | Tracker Format | Key Features |
|--------------|-------------|----------------|--------------|
| `FreqDisplayZoomer` | `FrequencyDisplayPlot` | "freq Hz, mag dB" | Frequency precision, unit scaling [gr-qtgui/lib/FrequencyDisplayPlot.cc:24-55]() |
| `WaterfallZoomer` | `WaterfallDisplayPlot` | "freq Hz, time s" | Time and frequency tracking [gr-qtgui/lib/WaterfallDisplayPlot.cc:59-93]() |
| `TimeDomainDisplayZoomer` | `TimeDomainDisplayPlot` | "time s, amplitude" | Time precision, Y-unit display [gr-qtgui/lib/TimeDomainDisplayPlot.cc:22-67]() |
| `ConstellationDisplayZoomer` | `ConstellationDisplayPlot` | "(I, Q)" | Coordinate display [gr-qtgui/lib/ConstellationDisplayPlot.cc:56-76]() |

**Zoomer functionality:**
- Mouse wheel zoom in/out
- Left-drag to zoom to rectangle
- Right-click to zoom out one level
- Ctrl+Right-click to zoom out fully
- Persistent tracker text showing coordinates [gr-qtgui/lib/FrequencyDisplayPlot.cc:162-164]()

**Sources:** [gr-qtgui/lib/FrequencyDisplayPlot.cc:24-55](), [gr-qtgui/lib/WaterfallDisplayPlot.cc:59-93](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:22-67]()

### Click-to-Tune Mechanism

The `QwtDblClickPlotPicker` and `QwtPickerDblClickPointMachine` implement double-click selection:

**Implementation:**

```mermaid
graph LR
    QwtPlotPicker["QwtPlotPicker"]
    QwtPickerMachine["QwtPickerMachine"]
    
    QwtDblClickPlotPicker["QwtDblClickPlotPicker"]
    QwtPickerDblClickPointMachine["QwtPickerDblClickPointMachine"]
    
    QwtPlotPicker --> QwtDblClickPlotPicker
    QwtPickerMachine --> QwtPickerDblClickPointMachine
    
    QwtDblClickPlotPicker -.uses.-> QwtPickerDblClickPointMachine
    
    QwtDblClickPlotPicker -.emits.-> Signal["plotPointSelected(QPointF)"]
    Signal -.handled by.-> DisplayForm["Display Form"]
    DisplayForm -.stores.-> ClickedFreq["d_clicked_freq"]
```

The state machine detects `QEvent::MouseButtonDblClick` events and issues Begin-Append-End commands to capture the click position [gr-qtgui/lib/qtgui_util.cc:44-62]().

**Usage pattern in forms:**
1. Form connects plot's `plotPointSelected` signal to slot [gr-qtgui/lib/freqdisplayform.cc:131-134]()
2. Slot stores clicked frequency with unit conversion [gr-qtgui/lib/freqdisplayform.cc:359-363]()
3. Sink block periodically calls `checkClicked()` to check for events [gr-qtgui/lib/freqdisplayform.cc:365-373]()
4. If clicked, sink block retrieves frequency via `getClickedFreq()` [gr-qtgui/lib/freqdisplayform.cc:375]()

**Sources:** [gr-qtgui/lib/qtgui_util.cc:37-71](), [gr-qtgui/lib/freqdisplayform.cc:359-375]()

## Qwt Library Integration

GNU Radio's display architecture builds on the Qwt (Qt Widgets for Technical Applications) plotting library, which provides the low-level rendering infrastructure.

### Key Qwt Components Used

**QwtPlot** - Base canvas and axis management:
- All display plot classes inherit from `QwtPlot` (via `DisplayPlot`)
- Provides axis configuration, scale engines, canvas widget [gr-qtgui/lib/FrequencyDisplayPlot.cc:66-71]()

**QwtPlotCurve** - Line and scatter plot rendering:
- Used for frequency magnitude plots, time waveforms, constellation points
- Supports `setRawSamples()` for efficient data updates without copying [gr-qtgui/lib/FrequencyDisplayPlot.cc:93]()
- Configurable with pen styles, markers, symbols [gr-qtgui/lib/TimeDomainDisplayPlot.cc:117-126]()

**QwtPlotSpectrogram** - 2D intensity plots:
- Core rendering engine for waterfall displays
- Supports color map customization and alpha blending [gr-qtgui/lib/WaterfallDisplayPlot.cc:122-125]()
- Uses `WaterfallData` subclass of `QwtRasterData` for data access [gr-qtgui/lib/WaterfallDisplayPlot.cc:119-120]()

**QwtPlotMarker** - Annotations and indicators:
- Horizontal/vertical lines for triggers, intensity levels [gr-qtgui/lib/FrequencyDisplayPlot.cc:117-153]()
- Symbol markers for peaks and tags [gr-qtgui/lib/TimeDomainDisplayPlot.cc:261-287]()
- Label attachments for displaying text [gr-qtgui/lib/TimeDomainDisplayPlot.cc:284-286]()

**QwtScaleDraw** - Custom axis labeling:
- `FreqDisplayScaleDraw`: Formats frequency values with unit scaling (Hz/kHz/MHz/GHz)
- `QwtTimeScaleDraw`: Formats time values with exponential notation [gr-qtgui/lib/WaterfallDisplayPlot.cc:32-54]()

**Sources:** [gr-qtgui/lib/FrequencyDisplayPlot.cc:66-71](), [gr-qtgui/lib/WaterfallDisplayPlot.cc:119-125](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:117-126]()

## Display Update Performance

The display system includes several mechanisms to maintain responsiveness under high data rates:

**Pending event tracking:** The `SpectrumGUIClass` tracks pending GUI update events and drops data if the queue grows too large [gr-qtgui/lib/SpectrumGUIClass.cc:239-244]():
```
if (currentTime - lastUpdateGUITime > (4 * _updateTime) * tps() &&
    getPendingGUIUpdateEvents() > 0) {
    _droppedEntriesCount++;
}
```

**Update rate limiting:** Forms use `QTimer` to control canvas refresh rate independently of data arrival rate [gr-qtgui/lib/spectrumdisplayform.cc:84-85](), [gr-qtgui/lib/spectrumdisplayform.cc:355-363]()

**Conditional plotting:** Tab-based displays only update the currently visible plot [gr-qtgui/lib/spectrumdisplayform.cc:254-284]()

**Raw sample pointers:** Qwt curves use `setRawSamples()` to reference internal buffers without copying, reducing memory allocations [gr-qtgui/lib/FrequencyDisplayPlot.cc:93]()

**Sources:** [gr-qtgui/lib/SpectrumGUIClass.cc:239-264](), [gr-qtgui/lib/spectrumdisplayform.cc:355-363]()

---

# Page: Qt GUI Sink Blocks

# Qt GUI Sinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_c.h](gr-qtgui/include/gnuradio/qtgui/sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_f.h](gr-qtgui/include/gnuradio/qtgui/sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_c.h](gr-qtgui/include/gnuradio/qtgui/time_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_f.h](gr-qtgui/include/gnuradio/qtgui/time_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h)
- [gr-qtgui/lib/const_sink_c_impl.cc](gr-qtgui/lib/const_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_c_impl.cc](gr-qtgui/lib/freq_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_c_impl.h](gr-qtgui/lib/freq_sink_c_impl.h)
- [gr-qtgui/lib/freq_sink_f_impl.cc](gr-qtgui/lib/freq_sink_f_impl.cc)
- [gr-qtgui/lib/freq_sink_f_impl.h](gr-qtgui/lib/freq_sink_f_impl.h)
- [gr-qtgui/lib/histogram_sink_f_impl.cc](gr-qtgui/lib/histogram_sink_f_impl.cc)
- [gr-qtgui/lib/sink_c_impl.cc](gr-qtgui/lib/sink_c_impl.cc)
- [gr-qtgui/lib/sink_c_impl.h](gr-qtgui/lib/sink_c_impl.h)
- [gr-qtgui/lib/sink_f_impl.cc](gr-qtgui/lib/sink_f_impl.cc)
- [gr-qtgui/lib/sink_f_impl.h](gr-qtgui/lib/sink_f_impl.h)
- [gr-qtgui/lib/time_raster_sink_b_impl.cc](gr-qtgui/lib/time_raster_sink_b_impl.cc)
- [gr-qtgui/lib/time_raster_sink_f_impl.cc](gr-qtgui/lib/time_raster_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.cc](gr-qtgui/lib/time_sink_c_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.h](gr-qtgui/lib/time_sink_c_impl.h)
- [gr-qtgui/lib/time_sink_f_impl.cc](gr-qtgui/lib/time_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_f_impl.h](gr-qtgui/lib/time_sink_f_impl.h)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc](gr-qtgui/lib/waterfall_sink_c_impl.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.h](gr-qtgui/lib/waterfall_sink_c_impl.h)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc](gr-qtgui/lib/waterfall_sink_f_impl.cc)
- [gr-qtgui/lib/waterfall_sink_f_impl.h](gr-qtgui/lib/waterfall_sink_f_impl.h)
- [gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h](gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h)
- [gr-qtgui/python/qtgui/bindings/sink_c_python.cc](gr-qtgui/python/qtgui/bindings/sink_c_python.cc)

</details>



Qt GUI Sinks provide real-time visualization capabilities in GNU Radio using the Qt framework. These components allow users to monitor and analyze signals as they flow through a GNU Radio flowgraph. This page documents the various types of Qt GUI Sinks available, their architecture, common features, and how they can be integrated into GNU Radio applications.

For information about other GUI components in GNU Radio, see the Visualization Components overview page (#6). For hardware integration details, see the Hardware Integration page (#5).

## Overview of Qt GUI Sinks

Qt GUI Sinks transform signal data into visual representations for analysis and debugging. They act as terminal blocks in GNU Radio flowgraphs, taking input data and displaying it without producing any output.

```mermaid
graph LR
    subgraph "Signal Source"
        src["Signal Source"]
    end
    
    subgraph "Processing Blocks"
        filt["Filters"] --> freq["Frequency Domain\nTransformation"]
        time["Time Domain\nProcessing"]
    end
    
    subgraph "Qt GUI Sinks"
        freqSink["Frequency Sink"]
        timeSink["Time Sink"]
        waterfallSink["Waterfall Sink"] 
        constSink["Constellation Sink"]
    end
    
    src --> filt
    src --> time
    freq --> freqSink
    time --> timeSink
    freq --> waterfallSink
    time --> constSink
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:1-97](), [gr-qtgui/lib/time_sink_f_impl.cc:1-97](), [gr-qtgui/lib/waterfall_sink_c_impl.cc:1-89](), [gr-qtgui/lib/const_sink_c_impl.cc:1-70]()

## Architecture of Qt GUI Sinks

The Qt GUI Sinks follow a consistent architecture pattern that separates functionality between several classes:

```mermaid
classDiagram
    class qt_sink {
        +make()
        +qwidget()
        +set_frequency_range()
        +set_update_time()
    }
    
    class qt_sink_impl {
        -initialize()
        -_reset()
        -fft()
        -handle_pdus()
        -buildwindow()
        -process_samples()
    }
    
    class DisplayForm {
        -QGridLayout* d_layout
        -DisplayPlot* d_display_plot
        -QMenu* d_menu
        +newData()
        +customEvent()
        +setYaxis()
        +setXaxis()
    }
    
    class DisplayPlot {
        -QwtPlot
        -QwtPlotZoomer* d_zoomer
        -std::vector<QwtPlotCurve*> d_plot_curve
        +plotNewData()
        +setAxisScale()
        +replot()
    }
    
    qt_sink <|-- qt_sink_impl
    qt_sink_impl *-- DisplayForm
    DisplayForm *-- DisplayPlot
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:30-97](), [gr-qtgui/lib/FrequencyDisplayPlot.cc:60-193](), [gr-qtgui/lib/freqdisplayform.cc:18-148]()

Each sink implementation follows this pattern:

1. A public interface class (e.g., `freq_sink_c`) that defines the API
2. An implementation class (e.g., `freq_sink_c_impl`) that inherits from `sync_block`
3. A display form class (e.g., `FreqDisplayForm`) that manages the Qt UI components
4. A display plot class (e.g., `FrequencyDisplayPlot`) that handles the actual plotting

## Types of Qt GUI Sinks

GNU Radio provides several types of Qt GUI Sinks for different visualization purposes:

### Frequency Domain Sinks

Frequency domain sinks (`freq_sink_c` and `freq_sink_f`) display the spectral content of signals. They perform FFT operations to convert time domain signals to the frequency domain.

Key features:
- FFT size selection (32 to 32768 points)
- FFT windowing options
- Max/Min hold
- Variable averaging
- Multiple trigger modes

```mermaid
graph TD
    subgraph "Frequency Sink Structure"
        input["Signal Input"] --> fft["FFT Processing"]
        fft --> avg["Averaging"]
        avg --> trig["Trigger Processing"]
        trig --> disp["Display Rendering"]
    end
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:42-175](), [gr-qtgui/lib/freq_sink_f_impl.cc:42-175](), [gr-qtgui/lib/freqdisplayform.cc:18-137]()

### Time Domain Sinks

Time domain sinks (`time_sink_c` and `time_sink_f`) display signal amplitude over time. They allow for direct observation of signal waveforms.

Key features:
- Adjustable sample rate and buffer size
- Multiple trigger modes (free-running, normal, tag-based)
- Trigger slope and level selection
- Support for signal tags
- Stem plot mode for digital signals

```mermaid
graph TD
    subgraph "Time Sink Structure"
        input["Signal Input"] --> buff["Buffer Management"]
        buff --> trig["Trigger Processing"]
        trig --> disp["Time Domain Display"]
    end
```

Sources: [gr-qtgui/lib/time_sink_c_impl.cc:40-88](), [gr-qtgui/lib/time_sink_f_impl.cc:40-88](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:72-152]()

### Waterfall Sinks

Waterfall sinks (`waterfall_sink_c` and `waterfall_sink_f`) display signal intensity over time and frequency, creating a spectrogram or "waterfall" view.

Key features:
- Adjustable intensity range
- Color map selection
- Time scale configuration
- FFT averaging

```mermaid
graph TD
    subgraph "Waterfall Sink Structure"
        input["Signal Input"] --> fft["FFT Processing"]
        fft --> buff["Time Buffer Management"]
        buff --> cm["Color Mapping"]
        cm --> disp["Waterfall Display"]
    end
```

Sources: [gr-qtgui/lib/waterfall_sink_c_impl.cc:41-93](), [gr-qtgui/lib/waterfall_sink_f_impl.cc:39-89](), [gr-qtgui/lib/WaterfallDisplayPlot.cc:98-163]()

### Constellation Sinks

Constellation sinks (`const_sink_c`) display complex signals as points on an I/Q plot, useful for visualizing digital modulation schemes.

Key features:
- Adjustable X/Y axis ranges
- Marker size and style customization
- Multiple trigger modes
- Support for multiple input streams

```mermaid
graph TD
    subgraph "Constellation Sink Structure"
        input["Complex Signal Input"] --> buff["Buffer Management"]
        buff --> trig["Trigger Processing"]
        trig --> disp["I/Q Constellation Display"]
    end
```

Sources: [gr-qtgui/lib/const_sink_c_impl.cc:33-69](), [gr-qtgui/lib/ConstellationDisplayPlot.cc:43-84]()

## Common Features

All Qt GUI Sinks share a set of common features and customization options:

### Display Customization

```mermaid
graph LR
    subgraph "Display Customization"
        title["Title Setting"]
        axis["Axis Labels and Scaling"]
        grid["Grid Display"]
        legend["Legend Control"]
        line["Line Properties"]
    end
    
    line --- color["Color"]
    line --- width["Width"]
    line --- style["Style"]
    line --- marker["Marker Type"]
    
    axis --- autoscale["Auto Scaling"]
    axis --- manual["Manual Range"]
```

Sources: [gr-qtgui/lib/FrequencyDisplayPlot.cc:195-272](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:384-406](), [gr-qtgui/lib/ConstellationDisplayPlot.cc:87-107]()

### Triggering System

Qt GUI Sinks implement a flexible triggering system with multiple modes:

1. **Free Running** - Continuous updates without triggering
2. **Normal** - Updates when signal crosses a trigger level
3. **Auto** - Like normal, but updates periodically even without a trigger
4. **Tag** - Triggers on GNU Radio stream tags

```mermaid
graph TD
    subgraph "Trigger System"
        mode["Trigger Mode"] --> free["Free Running"]
        mode --> norm["Normal"]
        mode --> auto["Auto"]
        mode --> tag["Tag-Based"]
        
        config["Trigger Configuration"] --> level["Level"]
        config --> slope["Slope"]
        config --> delay["Delay"]
        config --> channel["Channel"]
    end
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:239-256](), [gr-qtgui/lib/time_sink_c_impl.cc:176-210](), [gr-qtgui/lib/timedisplayform.cc:339-409]()

### PDU Support

All Qt GUI Sinks support PDU (Protocol Data Unit) message handling:

```mermaid
graph LR
    subgraph "PDU Handling"
        pdu["PDU Message"] --> parse["Parse PDU"]
        parse --> extract["Extract Sample Data"]
        extract --> process["Process for Display"]
        process --> show["Update Display"]
    end
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:566-650](), [gr-qtgui/lib/time_sink_c_impl.cc:566-631](), [gr-qtgui/lib/waterfall_sink_c_impl.cc:705-779]()

### Control Panels

Qt GUI Sinks provide optional control panels for interactive parameter adjustment:

```mermaid
graph TD
    subgraph "Control Panel Features"
        panel["Control Panel"] --> fft["FFT Size/Window"]
        panel --> trig["Trigger Settings"]
        panel --> disp["Display Options"]
        panel --> save["Save/Pause"]
    end
```

Sources: [gr-qtgui/lib/freqdisplayform.cc:159-215](), [gr-qtgui/lib/timedisplayform.cc:173-225]()

## Implementation Details

### Data Flow

The data flow through a Qt GUI Sink follows this general pattern:

```mermaid
graph TD
    subgraph "GNU Radio Flowgraph"
        in["Input Samples"]
    end
    
    subgraph "Qt GUI Sink Implementation"
        process["Process Samples"]
        buffer["Buffer Management"]
        trigger["Trigger Logic"]
        event["Generate Qt Event"]
    end
    
    subgraph "Qt GUI Thread"
        event_handler["Event Handler"]
        update_plot["Update Plot"]
        render["Render Display"]
    end
    
    in --> process
    process --> buffer
    buffer --> trigger
    trigger --> event
    event --> event_handler
    event_handler --> update_plot
    update_plot --> render
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:508-572](), [gr-qtgui/lib/time_sink_c_impl.cc:482-554]()

### FFT Processing (for Spectral Displays)

The frequency and waterfall sinks use FFT processing with these steps:

1. Apply a window function to the input data
2. Perform FFT transformation
3. Calculate power spectral density
4. Apply FFT shift to center DC at the middle of the display
5. Apply averaging (if enabled)

```mermaid
graph LR
    subgraph "FFT Processing Pipeline"
        input["Input Buffer"] --> window["Apply Window"]
        window --> fft["Compute FFT"]
        fft --> psd["Calculate PSD"]
        psd --> shift["FFT Shift"]
        shift --> avg["Apply Averaging"]
        avg --> output["Output to Display"]
    end
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:334-349](), [gr-qtgui/lib/waterfall_sink_c_impl.cc:248-262](), [gr-qtgui/lib/freq_sink_f_impl.cc:336-352]()

### Display Update Mechanism

Qt GUI Sinks use a timer-based update mechanism to limit GUI updates to a reasonable rate (default is 10 updates per second):

```mermaid
graph TD
    subgraph "Display Update Logic"
        work["work() call"] --> check{{"Time to update?"}}
        check -- Yes --> update["Generate Update Event"]
        check -- No --> skip["Skip Update"]
        update --> post["Post Event to Qt Thread"]
        post --> replot["Replot Display"]
    end
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:526-565](), [gr-qtgui/lib/time_sink_c_impl.cc:535-553]()

## Using Qt GUI Sinks in GNU Radio

Qt GUI Sinks can be used both in GRC (GNU Radio Companion) flowgraphs and in Python scripts:

### Configuration Options

Common configuration parameters for Qt GUI Sinks include:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| FFT Size | Number of points in FFT (for spectral displays) | 1024, 2048, 4096 |
| Update Time | Time between display updates in seconds | 0.1, 0.05, 0.01 |
| Sample Rate | Input sample rate in samples per second | 32000, 1000000 |
| Center Frequency | Center frequency for spectral displays | 915000000 |
| Bandwidth | Signal bandwidth for spectral displays | 20000000 |
| Number of Inputs | Number of signals to display | 1, 2, 4 |
| Window Type | FFT window function | Hamming, Blackman, Hann |

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:134-175](), [gr-qtgui/lib/time_sink_c_impl.cc:118-175](), [gr-qtgui/lib/waterfall_sink_c_impl.cc:135-167]()

## Customizing Qt GUI Sinks

All Qt GUI Sinks provide methods for customizing the display appearance:

```python
# Example of customizing a Frequency Sink
freq_sink = qtgui.freq_sink_c(
    1024,               # FFT size
    window.WIN_BLACKMAN_hARRIS,  # Window type
    915e6,              # Center frequency
    20e6,               # Bandwidth
    "Spectrum Analyzer", # Title
    1                   # Number of inputs
)
freq_sink.set_update_time(0.1)
freq_sink.set_y_axis(-140, 10)
freq_sink.set_y_label('Relative Power', 'dB')
freq_sink.set_line_label(0, "Signal")
freq_sink.set_line_color(0, "blue")
freq_sink.set_line_width(0, 3)
freq_sink.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
freq_sink.enable_grid(True)
freq_sink.enable_autoscale(False)
```

Sources: [gr-qtgui/lib/freq_sink_c_impl.cc:176-238](), [gr-qtgui/lib/freqdisplayform.cc:227-357]()

## Conclusion

Qt GUI Sinks provide powerful visualization capabilities for GNU Radio applications. By understanding the various sink types, their architecture, and customization options, GNU Radio users can effectively monitor and analyze signals in their flowgraphs.

For information about other visualization options, see the Visualization Components overview page (#6).

---

# Page: GUI Interaction and Triggers

# GUI Interaction and Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h](gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h)
- [gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/form_menus.h](gr-qtgui/include/gnuradio/qtgui/form_menus.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h](gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_c.h](gr-qtgui/include/gnuradio/qtgui/sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_f.h](gr-qtgui/include/gnuradio/qtgui/sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h](gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_c.h](gr-qtgui/include/gnuradio/qtgui/time_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_f.h](gr-qtgui/include/gnuradio/qtgui/time_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/timedisplayform.h](gr-qtgui/include/gnuradio/qtgui/timedisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/utils.h](gr-qtgui/include/gnuradio/qtgui/utils.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h](gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc](gr-qtgui/lib/ConstellationDisplayPlot.cc)
- [gr-qtgui/lib/FrequencyDisplayPlot.cc](gr-qtgui/lib/FrequencyDisplayPlot.cc)
- [gr-qtgui/lib/SpectrumGUIClass.cc](gr-qtgui/lib/SpectrumGUIClass.cc)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc](gr-qtgui/lib/TimeDomainDisplayPlot.cc)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc](gr-qtgui/lib/WaterfallDisplayPlot.cc)
- [gr-qtgui/lib/const_sink_c_impl.cc](gr-qtgui/lib/const_sink_c_impl.cc)
- [gr-qtgui/lib/constellationdisplayform.cc](gr-qtgui/lib/constellationdisplayform.cc)
- [gr-qtgui/lib/freq_sink_c_impl.cc](gr-qtgui/lib/freq_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_c_impl.h](gr-qtgui/lib/freq_sink_c_impl.h)
- [gr-qtgui/lib/freq_sink_f_impl.cc](gr-qtgui/lib/freq_sink_f_impl.cc)
- [gr-qtgui/lib/freq_sink_f_impl.h](gr-qtgui/lib/freq_sink_f_impl.h)
- [gr-qtgui/lib/freqdisplayform.cc](gr-qtgui/lib/freqdisplayform.cc)
- [gr-qtgui/lib/histogram_sink_f_impl.cc](gr-qtgui/lib/histogram_sink_f_impl.cc)
- [gr-qtgui/lib/qtgui_util.cc](gr-qtgui/lib/qtgui_util.cc)
- [gr-qtgui/lib/sink_c_impl.cc](gr-qtgui/lib/sink_c_impl.cc)
- [gr-qtgui/lib/sink_c_impl.h](gr-qtgui/lib/sink_c_impl.h)
- [gr-qtgui/lib/sink_f_impl.cc](gr-qtgui/lib/sink_f_impl.cc)
- [gr-qtgui/lib/sink_f_impl.h](gr-qtgui/lib/sink_f_impl.h)
- [gr-qtgui/lib/spectrumUpdateEvents.cc](gr-qtgui/lib/spectrumUpdateEvents.cc)
- [gr-qtgui/lib/spectrumdisplayform.cc](gr-qtgui/lib/spectrumdisplayform.cc)
- [gr-qtgui/lib/time_raster_sink_b_impl.cc](gr-qtgui/lib/time_raster_sink_b_impl.cc)
- [gr-qtgui/lib/time_raster_sink_f_impl.cc](gr-qtgui/lib/time_raster_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.cc](gr-qtgui/lib/time_sink_c_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.h](gr-qtgui/lib/time_sink_c_impl.h)
- [gr-qtgui/lib/time_sink_f_impl.cc](gr-qtgui/lib/time_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_f_impl.h](gr-qtgui/lib/time_sink_f_impl.h)
- [gr-qtgui/lib/timedisplayform.cc](gr-qtgui/lib/timedisplayform.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc](gr-qtgui/lib/waterfall_sink_c_impl.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.h](gr-qtgui/lib/waterfall_sink_c_impl.h)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc](gr-qtgui/lib/waterfall_sink_f_impl.cc)
- [gr-qtgui/lib/waterfall_sink_f_impl.h](gr-qtgui/lib/waterfall_sink_f_impl.h)
- [gr-qtgui/lib/waterfalldisplayform.cc](gr-qtgui/lib/waterfalldisplayform.cc)
- [gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h](gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h)
- [gr-qtgui/python/qtgui/bindings/sink_c_python.cc](gr-qtgui/python/qtgui/bindings/sink_c_python.cc)

</details>



This page describes the user interaction features in GNU Radio's Qt visualization system, including the trigger system that controls data capture and display, click-to-tune functionality for frequency tuning, and interactive control panels. For information about the underlying display architecture and plot classes, see [Qt GUI Display Architecture](#6.1). For details on how sink blocks process data and update displays, see [Qt GUI Sink Blocks](#6.2).

## Trigger System Overview

The trigger system controls when data is captured and displayed in time-domain and frequency-domain visualizations. It allows users to stabilize waveforms, capture specific events, and synchronize displays with signal conditions or stream metadata.

### Trigger Modes

GNU Radio Qt GUI sinks support four trigger modes:

| Mode | Enum Value | Behavior |
|------|------------|----------|
| Free Running | `TRIG_MODE_FREE` | Always triggered, displays continuous data stream |
| Auto | `TRIG_MODE_AUTO` | Triggers on condition, auto-triggers after timeout |
| Normal | `TRIG_MODE_NORMAL` | Only triggers when condition is met |
| Tag | `TRIG_MODE_TAG` | Triggers on stream tag with specific key |

**Trigger Mode State Machine**

```mermaid
stateDiagram-v2
    [*] --> Free: Default
    Free --> Auto: User selection
    Free --> Normal: User selection
    Free --> Tag: User selection
    
    Auto --> Waiting: No trigger event
    Auto --> Triggered: Level/tag match
    Waiting --> Triggered: Timeout expires
    
    Normal --> WaitingNorm: No trigger event
    WaitingNorm --> Triggered: Level/tag match
    
    Tag --> WaitingTag: No tag seen
    WaitingTag --> Triggered: Tag found
    
    Triggered --> Free: Mode change
    Triggered --> Auto: Mode change
    Triggered --> Normal: Mode change
    Triggered --> Tag: Mode change
```

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:176-210](), [gr-qtgui/lib/freq_sink_f_impl.cc:238-258]()

### Trigger Parameters

Each trigger mode uses the following configurable parameters:

**Trigger Parameter Structure**

```mermaid
graph TB
    TriggerConfig["Trigger Configuration"]
    
    TriggerConfig --> Mode["d_trigger_mode<br/>trigger_mode enum"]
    TriggerConfig --> Slope["d_trigger_slope<br/>TRIG_SLOPE_POS/NEG"]
    TriggerConfig --> Level["d_trigger_level<br/>float threshold"]
    TriggerConfig --> Delay["d_trigger_delay<br/>samples offset"]
    TriggerConfig --> Channel["d_trigger_channel<br/>input index"]
    TriggerConfig --> TagKey["d_trigger_tag_key<br/>pmt::pmt_t"]
    
    Mode -.used in.-> AllModes["All modes"]
    Slope -.used in.-> NormAuto["Normal/Auto modes"]
    Level -.used in.-> NormAuto
    Delay -.used in.-> AllModes
    Channel -.used in.-> NormAuto
    TagKey -.used in.-> TagMode["Tag mode"]
```

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:176-210](), [gr-qtgui/lib/time_sink_f_impl.cc:172-206]()

### Trigger Implementation in Time Sinks

Time sink blocks implement level-based triggering by monitoring signal crossings.

**Time Sink Trigger Flow**

```mermaid
sequenceDiagram
    participant Work as work()<br/>time_sink_c_impl
    participant Update as _gui_update_trigger()
    participant TestNorm as _test_trigger_norm()
    participant TestTag as _test_trigger_tags()
    participant TestSlope as _test_trigger_slope()
    participant Reset as _reset()
    
    Work->>Update: Read GUI settings
    Update->>Update: Update d_trigger_mode,<br/>d_trigger_level, etc.
    
    alt Trigger Mode: TAG
        Work->>TestTag: _test_trigger_tags(nitems)
        TestTag->>TestTag: get_tags_in_range()
        TestTag->>TestTag: Set d_triggered=true<br/>if tag found
    else Trigger Mode: NORMAL or AUTO
        Work->>TestNorm: _test_trigger_norm(nitems, inputs)
        loop For each sample
            TestNorm->>TestSlope: _test_trigger_slope(&in[i])
            TestSlope->>TestSlope: Check x0 vs x1<br/>against d_trigger_level
            TestSlope-->>TestNorm: true if crossing detected
        end
        alt d_trigger_mode == AUTO
            TestNorm->>TestNorm: d_trigger_count++
            alt d_trigger_count > d_size
                TestNorm->>TestNorm: Set d_triggered=true<br/>(auto trigger)
            end
        end
    end
    
    alt d_triggered == true
        Work->>Work: Copy buffer data
        Work->>Work: Post GUI update event
        Work->>Reset: _reset()
    end
```

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:430-493](), [gr-qtgui/lib/time_sink_f_impl.cc:423-480]()

### Trigger Slope Detection

The trigger slope determines whether to trigger on a rising edge (positive slope) or falling edge (negative slope).

**Trigger Slope Logic**

```mermaid
graph LR
    Input["Input samples<br/>x0, x1 (history=2)"]
    
    Input --> CheckMode{Trigger Slope?}
    
    CheckMode -->|TRIG_SLOPE_POS| PosCheck["x0 <= level &&<br/>x1 > level"]
    CheckMode -->|TRIG_SLOPE_NEG| NegCheck["x0 >= level &&<br/>x1 < level"]
    
    PosCheck --> PosResult{Condition met?}
    NegCheck --> NegResult{Condition met?}
    
    PosResult -->|Yes| Trigger["Return true<br/>(trigger!)"]
    PosResult -->|No| NoTrigger["Return false"]
    NegResult -->|Yes| Trigger
    NegResult -->|No| NoTrigger
```

The implementation uses a history of 2 to look ahead and detect edge transitions:

```
bool _test_trigger_slope(const gr_complex* in) const
{
    float x0, x1;
    if (d_trigger_channel % 2 == 0) {
        x0 = in[0].real();
        x1 = in[1].real();
    } else {
        x0 = in[0].imag();
        x1 = in[1].imag();
    }

    if (d_trigger_slope == TRIG_SLOPE_POS)
        return ((x0 <= d_trigger_level) && (x1 > d_trigger_level));
    else
        return ((x0 >= d_trigger_level) && (x1 < d_trigger_level));
}
```

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:478-493](), [gr-qtgui/lib/time_sink_f_impl.cc:470-480]()

### Trigger Delay

The trigger delay parameter offsets the trigger point within the display window. This allows users to see pre-trigger data.

**Trigger Delay Buffer Management**

```mermaid
graph TB
    subgraph "Buffer Structure"
        Buffer["d_cbuffers[d_buffer_size]<br/>(2 * d_size)"]
        Start["d_start<br/>(trigger point - delay)"]
        TrigPoint["Trigger Point"]
        End["d_end<br/>(d_start + d_size)"]
        Delay["d_trigger_delay<br/>(in samples)"]
    end
    
    subgraph "Trigger Event"
        TrigIdx["trigger_index<br/>(location in buffer)"]
        CalcStart["d_start = d_index + trigger_index - d_trigger_delay"]
    end
    
    subgraph "Reset Operation"
        CopyTail["Copy tail data<br/>to buffer start"]
        MoveRange["[d_end - d_trigger_delay, d_end)"]
        DestRange["[0, d_trigger_delay)"]
    end
    
    Buffer --> Start
    Start --> TrigPoint
    TrigPoint --> End
    TrigPoint -.offset by.-> Delay
    
    TrigIdx --> CalcStart
    CalcStart --> Start
    
    MoveRange --> CopyTail
    CopyTail --> DestRange
```

When a trigger delay is set and a reset occurs, the tail section of the buffer (representing data that might need to be re-plotted) is moved to the front:

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:336-382](), [gr-qtgui/lib/time_sink_f_impl.cc:329-375]()

### Trigger Implementation in Frequency Sinks

Frequency sinks implement triggering based on FFT magnitude exceeding a threshold.

**Frequency Sink Trigger Flow**

```mermaid
sequenceDiagram
    participant Work as work()<br/>freq_sink_f_impl
    participant FFT as fft()
    participant TestTag as _test_trigger_tags()
    participant TestNorm as _test_trigger_norm()
    participant Reset as _reset()
    
    Work->>Work: fftresize()<br/>windowreset()
    Work->>Work: _gui_update_trigger()
    
    loop For each FFT window
        Work->>FFT: fft(fbuf, residbuf, fftsize)
        FFT->>FFT: Apply window
        FFT->>FFT: Execute FFT
        FFT->>FFT: Compute PSD
        Work->>Work: Average into d_magbufs
        
        alt Trigger Mode: TAG
            Work->>TestTag: _test_trigger_tags(start, nitems)
            TestTag->>TestTag: get_tags_in_range()
            TestTag->>TestTag: Set d_triggered if tag found
        else Trigger Mode: NORM or AUTO
            Work->>TestNorm: _test_trigger_norm(fftsize, magbufs)
            loop For each FFT bin
                TestNorm->>TestNorm: if magbuf[i] > d_trigger_level
                TestNorm->>TestNorm: Set d_triggered=true
            end
            alt Auto mode && count > fftsize
                TestNorm->>TestNorm: Set d_triggered=true
            end
        end
        
        alt d_triggered == true
            Work->>Work: Post FreqUpdateEvent
            Work->>Reset: _reset()
        end
    end
```

**Sources:** [gr-qtgui/lib/freq_sink_f_impl.cc:511-572](), [gr-qtgui/lib/freq_sink_c_impl.cc:511-574]()

### Trigger Tag Mode

Tag-based triggering searches for stream tags with a specific key.

**Tag Trigger Implementation**

```mermaid
graph TB
    TrigCheck["_test_trigger_tags(nitems)"]
    
    TrigCheck --> GetNR["nr = nitems_read(d_trigger_channel)"]
    GetNR --> GetTags["get_tags_in_range(tags, channel,<br/>nr, nr+nitems, d_trigger_tag_key)"]
    
    GetTags --> CheckEmpty{tags.empty()?}
    
    CheckEmpty -->|No| CalcIndex["trigger_index = tags[0].offset - nr"]
    CalcIndex --> CalcStart["start = d_index + trigger_index -<br/>d_trigger_delay - 1"]
    CalcStart --> CheckStart{start >= 0?}
    
    CheckStart -->|Yes| SetTrigger["d_triggered = true<br/>d_start = start<br/>d_end = d_start + d_size"]
    CheckStart -->|No| NoAction["Continue waiting"]
    
    CheckEmpty -->|Yes| NoAction
```

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:430-449](), [gr-qtgui/lib/freq_sink_f_impl.cc:468-479]()

### Trigger Line Display

The trigger level is visualized on plots as a horizontal line.

**Trigger Line Rendering**

```mermaid
graph LR
    TriggerMarker["d_trigger_line<br/>QwtPlotMarker"]
    
    TriggerMarker --> LineStyle["setLineStyle<br/>(QwtPlotMarker::HLine)"]
    TriggerMarker --> LinePen["setLinePen<br/>(Qt::red, 0.6, Qt::DashLine)"]
    TriggerMarker --> YValue["setYValue<br/>(d_trigger_level)"]
    
    Attach["attachTriggerLine(bool en)"]
    SetLevel["setTriggerLine(double level)"]
    
    Attach -->|true| AttachOp["d_trigger_line->attach(this)"]
    Attach -->|false| DetachOp["d_trigger_line->detach()"]
    
    SetLevel --> YValue
```

For time domain plots, both horizontal and vertical trigger lines can be displayed:

**Sources:** [gr-qtgui/lib/FrequencyDisplayPlot.cc:183-189](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:135-148](), [gr-qtgui/lib/TimeDomainDisplayPlot.cc:525-542]()

## Click-to-Tune Functionality

Click-to-tune allows users to click on frequency plots to emit tuning commands via message ports.

**Click-to-Tune Architecture**

```mermaid
graph TB
    subgraph "User Interaction"
        UserClick["User clicks on<br/>frequency plot"]
    end
    
    subgraph "FrequencyDisplayPlot"
        Picker["QwtPicker<br/>(mouse event)"]
        PickerSlot["onPickerPointSelected<br/>(QPointF p)"]
        Transform["Transform screen coords<br/>to frequency"]
        Signal["emit plotPointSelected<br/>(QPointF)"]
    end
    
    subgraph "Display Form"
        FormSlot["onFFTPlotPointSelected<br/>(QPointF)"]
        SetClicked["d_clicked = true<br/>d_clicked_freq = freq"]
    end
    
    subgraph "Sink Block"
        CheckClicked["check_clicked()"]
        GetFreq["freq = d_main_gui->getClickedFreq()"]
        PubMsg["message_port_pub<br/>(d_port, pmt::cons(port, freq))"]
    end
    
    subgraph "Message Port"
        FreqPort["'freq' output port"]
        Consumer["Connected block<br/>(e.g. USRP sink)"]
    end
    
    UserClick --> Picker
    Picker --> PickerSlot
    PickerSlot --> Transform
    Transform --> Signal
    Signal --> FormSlot
    FormSlot --> SetClicked
    
    CheckClicked --> GetFreq
    GetFreq --> PubMsg
    PubMsg --> FreqPort
    FreqPort --> Consumer
```

The implementation transforms screen coordinates to frequency values:

```
void FrequencyDisplayPlot::onPickerPointSelected(const QPointF& p)
{
    QPointF point = p;
    point.setX(point.x() * d_xaxis_multiplier);
    emit plotPointSelected(point);
}
```

The sink block checks for clicks in its work function:

```
void check_clicked()
{
    if (d_main_gui->checkClicked()) {
        double freq = d_main_gui->getClickedFreq();
        message_port_pub(d_port, pmt::cons(d_port, pmt::from_double(freq)));
    }
}
```

**Sources:** [gr-qtgui/lib/FrequencyDisplayPlot.cc:472-479](), [gr-qtgui/lib/freq_sink_f_impl.cc:421-427](), [gr-qtgui/lib/spectrumdisplayform.cc:86-106]()

## Control Panels

Control panels provide interactive widgets for real-time adjustment of display parameters.

**Control Panel Architecture**

```mermaid
graph TB
    subgraph "TimeDisplayForm / FreqDisplayForm"
        MenuAction["d_controlpanelmenu<br/>QAction (checkable)"]
        SetupFunc["setupControlPanel(bool en)"]
        TeardownFunc["teardownControlPanel()"]
    end
    
    subgraph "TimeControlPanel / FreqControlPanel"
        GridLayout["QGridLayout"]
        
        AutoscaleBtn["Auto Scale Button"]
        GridBtn["Grid Button"]
        StopBtn["Stop Button"]
        
        TrigModeCombo["Trigger Mode Combo"]
        TrigSlopeCombo["Trigger Slope Combo"]
        TrigLevelEdit["Trigger Level Edit"]
        TrigDelayEdit["Trigger Delay Edit"]
        TrigChanSpin["Trigger Channel Spin"]
        
        FFTSizeCombo["FFT Size Combo"]
        FFTAvgSlider["FFT Average Slider"]
    end
    
    subgraph "Signal/Slot Connections"
        AutoscaleConn["autoscale_act.triggered<br/>-> toggleAutoScale"]
        GridConn["grid_act.triggered<br/>-> toggleGrid"]
        TrigModeConn["tr_mode_menu.whichTrigger<br/>-> toggleTriggerMode"]
        StopConn["stop_act.triggered<br/>-> toggleStopButton"]
    end
    
    MenuAction --> SetupFunc
    SetupFunc --> GridLayout
    
    GridLayout --> AutoscaleBtn
    GridLayout --> GridBtn
    GridLayout --> StopBtn
    GridLayout --> TrigModeCombo
    GridLayout --> TrigSlopeCombo
    GridLayout --> TrigLevelEdit
    GridLayout --> TrigDelayEdit
    GridLayout --> TrigChanSpin
    GridLayout --> FFTSizeCombo
    GridLayout --> FFTAvgSlider
    
    AutoscaleBtn -.-> AutoscaleConn
    GridBtn -.-> GridConn
    TrigModeCombo -.-> TrigModeConn
    StopBtn -.-> StopConn
```

**Control Panel Creation Flow**

```mermaid
sequenceDiagram
    participant User
    participant Menu as d_controlpanelmenu
    participant Form as TimeDisplayForm
    participant Panel as TimeControlPanel
    participant Plot as TimeDomainDisplayPlot
    
    User->>Menu: Click "Control Panel"
    Menu->>Form: triggered(true)
    Form->>Form: setupControlPanel()
    Form->>Panel: new TimeControlPanel(this)
    
    Form->>Panel: Connect signals/slots
    Note over Form,Panel: autoscale_act -> toggleAutoScale<br/>grid_act -> toggleGrid<br/>tr_mode_menu -> toggleTriggerMode
    
    Form->>Form: d_layout->addLayout(d_controlpanel, 0, 1)
    
    Form->>Panel: Set initial states
    Panel->>Panel: toggleAutoScale(current)<br/>toggleGrid(current)<br/>toggleTriggerMode(current)
    
    loop User adjusts controls
        User->>Panel: Change setting
        Panel->>Form: Signal emitted
        Form->>Plot: Update plot parameter
    end
    
    User->>Menu: Click "Control Panel" again
    Menu->>Form: triggered(false)
    Form->>Form: teardownControlPanel()
    Form->>Panel: delete d_controlpanel
```

**Sources:** [gr-qtgui/lib/timedisplayform.cc:164-225](), [gr-qtgui/lib/freqdisplayform.cc:150-209]()

## Context Menus and Interactive Options

Context menus provide access to various display configuration options through right-click or menu bar interactions.

**Menu System Architecture**

```mermaid
graph TB
    subgraph "DisplayForm Base"
        MainMenu["d_menu<br/>QMenu"]
        LinesMenus["d_lines_menu[i]<br/>Per-trace menus"]
    end
    
    subgraph "Common Menu Items"
        StopAct["d_stop_act<br/>Stop/Start"]
        GridAct["d_grid_act<br/>Grid On/Off"]
        AxisLabelsAct["d_axislabelsmenu<br/>Axis Labels"]
        AutoscaleAct["d_autoscale_act<br/>Auto Scale"]
    end
    
    subgraph "Time Sink Menus"
        NPointsMenu["NPointsMenu<br/>Adjust buffer size"]
        StemMenu["Stem Plot"]
        SemilogxMenu["Semilog X"]
        SemilogyMenu["Semilog Y"]
        TagsMenu["Show Tag Markers"]
        TriggerMenuTime["Trigger Menu"]
    end
    
    subgraph "Frequency Sink Menus"
        FFTAvgMenu["FFTAverageMenu"]
        FFTWindowMenu["FFTWindowMenu"]
        YMinMaxMenu["Y Min/Max"]
        MaxHoldAct["Max Hold"]
        MinHoldAct["Min Hold"]
        TriggerMenuFreq["Trigger Menu"]
    end
    
    subgraph "Trigger Submenu"
        TrigModeMenu["TriggerModeMenu<br/>Free/Auto/Normal/Tag"]
        TrigSlopeMenu["TriggerSlopeMenu<br/>Positive/Negative"]
        TrigLevelPopup["PopupMenu (Level)"]
        TrigDelayPopup["PopupMenu (Delay)"]
        TrigChannelMenu["TriggerChannelMenu"]
        TrigTagKeyPopup["PopupMenu (Tag Key)"]
    end
    
    MainMenu --> StopAct
    MainMenu --> GridAct
    MainMenu --> AxisLabelsAct
    MainMenu --> AutoscaleAct
    
    MainMenu -.time sinks.-> NPointsMenu
    MainMenu -.time sinks.-> StemMenu
    MainMenu -.time sinks.-> TriggerMenuTime
    
    MainMenu -.freq sinks.-> FFTAvgMenu
    MainMenu -.freq sinks.-> FFTWindowMenu
    MainMenu -.freq sinks.-> MaxHoldAct
    MainMenu -.freq sinks.-> TriggerMenuFreq
    
    TriggerMenuTime --> TrigModeMenu
    TriggerMenuTime --> TrigSlopeMenu
    TriggerMenuTime --> TrigLevelPopup
    TriggerMenuTime --> TrigDelayPopup
    TriggerMenuTime --> TrigChannelMenu
    TriggerMenuTime --> TrigTagKeyPopup
```

**Menu Signal/Slot Flow**

```mermaid
sequenceDiagram
    participant User
    participant Menu as TriggerModeMenu
    participant Form as TimeDisplayForm
    participant SinkImpl as time_sink_c_impl
    participant GUIUpdate as _gui_update_trigger()
    
    User->>Menu: Select "Normal" mode
    Menu->>Menu: whichTrigger(TRIG_MODE_NORMAL)
    Menu->>Form: Signal emitted
    Form->>Form: setTriggerMode(TRIG_MODE_NORMAL)
    
    Note over Form: Store in GUI state:<br/>d_trig_mode = TRIG_MODE_NORMAL
    
    Form->>Form: emit signalTriggerMode(mode)
    
    Note over SinkImpl: Next work() call
    SinkImpl->>GUIUpdate: _gui_update_trigger()
    GUIUpdate->>Form: getTriggerMode()
    Form-->>GUIUpdate: TRIG_MODE_NORMAL
    GUIUpdate->>SinkImpl: d_trigger_mode = mode
    
    Note over SinkImpl: Trigger logic uses<br/>new mode for capture
```

**Sources:** [gr-qtgui/lib/timedisplayform.cc:79-142](), [gr-qtgui/lib/freqdisplayform.cc:44-116](), [gr-qtgui/include/gnuradio/qtgui/form_menus.h:1-600]()

### Popup Menu for Value Entry

Popup menus allow users to enter numeric values for parameters like trigger level and delay.

**PopupMenu Implementation**

```mermaid
graph TB
    PopupMenu["PopupMenu<br/>(QAction subclass)"]
    
    PopupMenu --> Dialog["QDialog"]
    Dialog --> Layout["QGridLayout"]
    Layout --> Label["QLabel (parameter name)"]
    Layout --> LineEdit["QLineEdit (value entry)"]
    Layout --> Validator["QDoubleValidator"]
    Layout --> Buttons["OK/Cancel buttons"]
    
    Signal["whichTrigger(QString)<br/>signal"]
    
    Buttons -->|OK clicked| GetText["text = d_diag->text()"]
    GetText --> EmitSig["emit whichTrigger(text)"]
    EmitSig --> Signal
    
    LineEdit --> Validator
```

When the user enters a value and clicks OK, the form's slot receives the string and converts it:

```
void TimeDisplayForm::setTriggerLevel(QString s)
{
    d_trig_level = s.toFloat();
    // ... update display form state
}
```

**Sources:** [gr-qtgui/include/gnuradio/qtgui/form_menus.h:100-180]()

## GUI Parameter Synchronization

The GUI and sink block maintain separate state that must be synchronized.

**Parameter Synchronization Flow**

```mermaid
sequenceDiagram
    participant User
    participant Menu as Menu System
    participant Form as DisplayForm
    participant Work as work() function
    participant GUIUpdate as _gui_update_trigger()
    participant Block as Sink State
    
    Note over Form,Block: Initial State Set
    Block->>Form: setTriggerMode(initial)
    Block->>Form: setTriggerLevel(initial)
    Block->>Form: setTriggerDelay(initial)
    
    Note over User,Work: User Changes Setting
    User->>Menu: Select new mode
    Menu->>Form: Signal emitted
    Form->>Form: Store in d_trig_mode
    
    Note over Work: Next work() call
    Work->>GUIUpdate: Call at start of work()
    GUIUpdate->>Form: getTriggerMode()
    Form-->>GUIUpdate: Current GUI value
    GUIUpdate->>Block: d_trigger_mode = gui_value
    
    alt Trigger delay changed
        GUIUpdate->>GUIUpdate: Validate delay range
        alt Delay out of range
            GUIUpdate->>GUIUpdate: Clamp to valid range
            GUIUpdate->>Form: setTriggerDelay(clamped)
        end
        GUIUpdate->>Block: _reset()
    end
    
    Note over Work,Block: Use updated state<br/>for trigger detection
```

The `_gui_update_trigger()` function is called at the start of each `work()` call to pull GUI settings into the block's processing state:

```
void _gui_update_trigger()
{
    d_trigger_mode = d_main_gui->getTriggerMode();
    d_trigger_slope = d_main_gui->getTriggerSlope();
    d_trigger_level = d_main_gui->getTriggerLevel();
    d_trigger_channel = d_main_gui->getTriggerChannel();
    // ...
    if (delay changed and out of range) {
        // clamp and reset
    }
}
```

**Sources:** [gr-qtgui/lib/time_sink_c_impl.cc:399-428](), [gr-qtgui/lib/time_sink_f_impl.cc:392-421](), [gr-qtgui/lib/freq_sink_f_impl.cc:453-466]()

## Complete User Interaction Flow

**End-to-End Interaction Example: Setting Trigger Level**

```mermaid
graph TB
    Start["User wants to set<br/>trigger level to 0.5"]
    
    Start --> RightClick["Right-click on plot"]
    RightClick --> OpenMenu["Context menu opens"]
    OpenMenu --> SelectTrigger["Select 'Trigger' submenu"]
    SelectTrigger --> SelectLevel["Select 'Level' item"]
    
    SelectLevel --> PopupOpen["Popup dialog opens"]
    PopupOpen --> EnterValue["Enter '0.5'"]
    EnterValue --> ClickOK["Click OK"]
    
    ClickOK --> Signal["whichTrigger(QString) emitted"]
    Signal --> FormSlot["TimeDisplayForm::setTriggerLevel(QString)"]
    FormSlot --> Convert["Convert to float:<br/>d_trig_level = 0.5"]
    Convert --> UpdateMarker["Update trigger line marker"]
    UpdateMarker --> Replot["Replot display"]
    
    Replot --> NextWork["Next work() call"]
    NextWork --> GUIUpdate["_gui_update_trigger()"]
    GUIUpdate --> ReadGUI["level = d_main_gui->getTriggerLevel()"]
    ReadGUI --> UpdateBlock["d_trigger_level = level"]
    
    UpdateBlock --> TriggerCheck["Trigger detection uses<br/>new level"]
    TriggerCheck --> CheckSlope["_test_trigger_slope(in)"]
    CheckSlope --> Compare["x0 <= 0.5 && x1 > 0.5?"]
    Compare -->|Yes| Trigger["d_triggered = true"]
    Compare -->|No| Continue["Keep accumulating"]
```

**Sources:** Multiple files implementing the complete flow from menu to trigger detection.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/make-test.yml](.github/workflows/make-test.yml)
- [.github/workflows/pkg-debian.yml](.github/workflows/pkg-debian.yml)
- [.github/workflows/pkg-fedora.yml](.github/workflows/pkg-fedora.yml)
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
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)
- [tools/check_installation_duplicates.bash](tools/check_installation_duplicates.bash)
- [tools/clang_format.py](tools/clang_format.py)
- [tools/collect_coredumps.bash](tools/collect_coredumps.bash)
- [tools/collect_installation.bash](tools/collect_installation.bash)
- [tools/setup_cmake_cache_flags.bash](tools/setup_cmake_cache_flags.bash)
- [tools/template_convert.py](tools/template_convert.py)
- [tox.ini](tox.ini)

</details>



This page describes how to set up a development environment for GNU Radio, understand the project's build system, and contribute code to the project. For information about the general architecture of GNU Radio, refer to [Architecture](#1.1).

## Development Environment Setup

Before you can contribute to GNU Radio, you'll need to set up a development environment.

### Prerequisites

The following dependencies are required to build GNU Radio from source:

- **C/C++ compiler** (GCC or Clang)
- **CMake** (version 3.8 or later)
- **Python** (version 3.6 or later)
- **SWIG**
- **Boost** libraries
- **Various libraries** depending on which components you want to build

For a complete list of dependencies, see the [Installation and Building](#1.2) page.

### Getting the Source Code

Clone the GNU Radio repository:

```bash
git clone https://github.com/gnuradio/gnuradio.git
cd gnuradio
```

Sources: [README.md:63-88]()

### Building GNU Radio

GNU Radio uses CMake as its build system. To build GNU Radio:

```bash
mkdir build
cd build
cmake ..
make -j$(nproc)
```

For development, you may want to install GNU Radio to a custom prefix:

```bash
cmake -DCMAKE_INSTALL_PREFIX=<your-install-location> ..
make install
```

Sources: [.github/workflows/make-test.yml:126-129](), [README.md:79-87]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to GNU Radio:

```mermaid
graph TD
    subgraph "Preparation"
        Fork["Fork GitHub Repository"]
        Clone["Clone Forked Repository"]
        Setup["Setup Development Environment"]
        Branch["Create Feature Branch"]
    end
    
    subgraph "Development"
        Code["Write Code"]
        Format["Format Code"]
        Test["Write and Run Tests"]
        Document["Update Documentation"]
    end
    
    subgraph "Submission"
        Commit["Commit Changes with DCO Sign-off"]
        Push["Push to GitHub"]
        PR["Create Pull Request"]
        Review["Address Review Comments"]
        Merge["Maintainer Merges PR"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Format
    Format --> Test
    Test --> Document
    Document --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --Approved--> Merge
```

Sources: [CONTRIBUTING.md:1-94](), [.github/pull_request_template.md:1-40]()

## Coding Guidelines

GNU Radio follows specific coding guidelines to maintain code consistency.

### C++ Coding Style

C++ code should follow the style defined in [GREP1](https://github.com/gnuradio/greps/blob/main/grep-0001-coding-guidelines.md). The repository uses clang-format (version 14.0) to enforce code style.

To check if your code adheres to the style guidelines:

```bash
tools/clang_format.py lint
```

To automatically format your code:

```bash
tools/clang_format.py format
```

Sources: [tools/clang_format.py:1-826](), [CONTRIBUTING.md:44-48]()

### Python Coding Style

Python code should follow PEP8 with some exceptions defined in `tox.ini`:

```
max-line-length = 120
extend-ignore = E265,E266,E275,E402,E501,E704,E712,E713,E714,E711,E721,E722,E741,W504,W605
```

Sources: [tox.ini:1-9](), [.github/workflows/make-test.yml:45-59]()

### Git Commit Messages

Commit messages should follow this format:
- Subject line begins with the component followed by a colon (e.g., `runtime:`)
- Keep subject lines under 50 characters
- Separate the subject from the body with a blank line
- Wrap the body at 72 characters
- Use the body to explain what and why, not how

Sources: [CONTRIBUTING.md:56-65]()

## DCO Sign-off Process

GNU Radio requires all contributions to be signed using the Developer's Certificate of Origin (DCO). This certifies that you have the right to submit your code to the project.

To sign your commits, use the `-s` flag:

```bash
git commit -s -m "Your commit message"
```

This will add a "Signed-off-by" line to your commit message.

Sources: [CONTRIBUTING.md:26-41](), [DCO.txt:1-40]()

## Pull Request Process

```mermaid
graph TD
    subgraph "Pull Request Creation"
        Create["Create Pull Request"]
        Template["Fill PR Template<br/>- Description<br/>- Related Issue<br/>- Affected Areas<br/>- Testing Done<br/>- Checklist"]
        Submit["Submit PR"]
    end
    
    subgraph "Automated Checks"
        Formatting["Code Formatting Check"]
        HashCheck["Binding Hash Check"]
        Tests["CI Tests on Multiple Platforms"]
    end
    
    subgraph "Review Process"
        PeerReview["Peer Review"]
        Feedback["Address Feedback"]
        Approval["Get Approval"]
    end
    
    subgraph "Merge Process"
        Merge["Maintainer Merges PR"]
        Squash["Squash Commits if Needed"]
    end
    
    Create --> Template
    Template --> Submit
    Submit --> Formatting
    Submit --> HashCheck
    Submit --> Tests
    
    Formatting --> PeerReview
    HashCheck --> PeerReview
    Tests --> PeerReview
    
    PeerReview --> Feedback
    Feedback --Changes Made--> PeerReview
    PeerReview --Approved--> Approval
    Approval --> Merge
    Merge --> Squash
```

When creating a pull request:

1. Use the provided PR template
2. Reference any related issues
3. Explain what areas of the code are affected
4. Describe how you tested your changes
5. Complete the checklist

GNU Radio follows the "buddy principle": for every PR you submit, you should review another PR.

Sources: [.github/pull_request_template.md:1-40](), [CONTRIBUTING.md:77-84]()

## Continuous Integration and Delivery

GNU Radio uses GitHub Actions for continuous integration and delivery.

### CI/CD Pipeline

```mermaid
graph TD
    subgraph "CI Triggers"
        PR["Pull Request"]
        Push["Push to main"]
    end
    
    subgraph "Initial Checks"
        Hashes["Check Binding Hashes"]
        CppFormat["Check C++ Formatting"]
        PyFormat["Check Python Formatting"]
    end
    
    subgraph "Build Matrix"
        Ubuntu2004["Ubuntu 20.04"]
        Ubuntu2204["Ubuntu 22.04"]
        Ubuntu2404["Ubuntu 24.04"]
        Fedora40["Fedora 40"]
        Fedora41["Fedora 41 (clang)"]
        Debian12["Debian 12"]
        Debian11["Debian 11 (32-bit)"]
        MinGW["Windows (MinGW-w64)"]
    end
    
    subgraph "Build Steps"
        CMake["CMake Configuration"]
        Make["Build"]
        Test["Run Tests"]
        Install["Test Installation"]
        PythonTest["Test Python Imports"]
    end
    
    PR --> Hashes
    Push --> Hashes
    
    Hashes --> CppFormat
    CppFormat --> PyFormat
    
    PyFormat --> Ubuntu2004
    PyFormat --> Ubuntu2204
    PyFormat --> Ubuntu2404
    PyFormat --> Fedora40
    PyFormat --> Fedora41
    PyFormat --> Debian12
    PyFormat --> Debian11
    PyFormat --> MinGW
    
    Ubuntu2004 --> CMake
    Ubuntu2204 --> CMake
    Ubuntu2404 --> CMake
    Fedora40 --> CMake
    Fedora41 --> CMake
    Debian12 --> CMake
    Debian11 --> CMake
    MinGW --> CMake
    
    CMake --> Make
    Make --> Test
    Test --> Install
    Install --> PythonTest
```

The CI system runs several steps:
1. **Check binding hashes** - Verifies that C++ binding files are up-to-date
2. **Check formatting** - Ensures code follows style guidelines
3. **Build matrix** - Builds GNU Radio on multiple platforms/configurations
4. **Test** - Runs the test suite
5. **Install** - Tests installation
6. **Python test** - Verifies Python bindings work

Sources: [.github/workflows/make-test.yml:1-238]()

### Packaging

GNU Radio also has workflows for packaging:
- Debian/Ubuntu packages via Launchpad
- Fedora packages via COPR
- Conda packages

Sources: [.github/workflows/pkg-debian.yml:1-77](), [.github/workflows/pkg-fedora.yml:1-77](), [.conda-forge.yml:1-55]()

## Build System Architecture

GNU Radio uses CMake as its build system. The following diagram shows the components of the build system:

```mermaid
graph TD
    subgraph "CMake Build Configuration"
        CMake["CMake"]
        GrBoost["GrBoost.cmake<br/>(Boost Integration)"]
        GrPython["GrPython.cmake<br/>(Python Integration)"]
        GrTest["GrTest.cmake<br/>(Testing Framework)"]
        GrSWIG["GrSwig.cmake<br/>(SWIG Integration)"]
    end
    
    subgraph "Source Organization"
        Runtime["gnuradio-runtime"]
        GrBlocks["gr-blocks"]
        GrModules["Other gr-* Modules"]
        GRC["GNU Radio Companion"]
        Docs["Documentation"]
    end
    
    subgraph "Build Outputs"
        Libraries["C++ Libraries"]
        Bindings["Python Bindings"]
        Executables["Executables"]
        Tests["Test Programs"]
        DocsOut["Documentation Files"]
    end
    
    CMake --> GrBoost
    CMake --> GrPython
    CMake --> GrTest
    CMake --> GrSWIG
    
    GrBoost --> Runtime
    GrPython --> Runtime
    GrSWIG --> Runtime
    GrTest --> Runtime
    
    Runtime --> GrBlocks
    Runtime --> GrModules
    Runtime --> GRC
    
    Runtime --> Libraries
    GrBlocks --> Libraries
    GrModules --> Libraries
    GRC --> Libraries
    
    Libraries --> Bindings
    Libraries --> Executables
    Libraries --> Tests
    
    Docs --> DocsOut
```

Sources: [.github/workflows/make-test.yml:119-164](), [.conda/recipe/meta.yaml:33-46]()

## Testing Framework

GNU Radio uses CTest for testing. Tests are located in each module, typically in directories named `qa` (Quality Assurance).

### Writing Tests

Test files usually follow these naming conventions:
- C++ tests: `qa_*.cc`
- Python tests: `qa_*.py`

Python tests typically use `gr_unittest`, which extends Python's unittest framework.

Example of a Python test:

```python
# Example test structure
from gnuradio import gr, gr_unittest, blocks

class qa_example(gr_unittest.TestCase):
    def setUp(self):
        self.tb = gr.top_block()
        
    def tearDown(self):
        self.tb = None
        
    def test_001_t(self):
        # Test implementation
        self.assertEqual(expected, actual)
```

Sources: [gr-blocks/python/blocks/qa_message_debug.py:1-70](), [gr-blocks/python/blocks/qa_message_strobe.py:1-70]()

### Running Tests

Tests are run using CTest:

```bash
cd build
ctest
```

To run a specific test:

```bash
ctest -R test_name
```

Sources: [.github/workflows/make-test.yml:139-142]()

## Documentation System

GNU Radio uses Doxygen for code documentation. Documentation is generated from:

1. Doxygen comments in the source code
2. Standalone documentation files in the `docs/doxygen` directory

### Writing Documentation

For C++ code, use Doxygen-style comments:

```cpp
/**
 * \brief Brief description
 *
 * Detailed description
 *
 * \param param1 Description of first parameter
 * \param param2 Description of second parameter
 * \return Description of return value
 */
```

For Python code, use docstrings:

```python
def function(param1, param2):
    """
    Brief description
    
    Detailed description
    
    Parameters
    ----------
    param1 : type
        Description of param1
    param2 : type
        Description of param2
        
    Returns
    -------
    type
        Description of return value
    """
```

Sources: [docs/doxygen/doxypy.py:1-447](), [docs/doxygen/doxyxml/doxyindex.py:1-295]()

### Generating Documentation

To build the documentation:

```bash
cd build
cmake -DENABLE_DOXYGEN=ON ..
make docs
```

The generated documentation will be in `build/docs/doxygen/html`.

Sources: [.github/workflows/make-test.yml:77-81]()

## Summary

Contributing to GNU Radio involves understanding the build system, following coding guidelines, writing good tests, and documenting your code. The CI/CD pipeline helps ensure that contributions meet quality standards across multiple platforms.

To summarize the contribution process:
1. Set up your development environment
2. Make your changes following the coding guidelines
3. Write tests for your changes
4. Sign your commits with DCO
5. Create a pull request
6. Address review feedback
7. After approval, your changes will be merged

Sources: [CONTRIBUTING.md:1-94](), [.github/pull_request_template.md:1-40]()

---

# Page: Build System Architecture

# Build System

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
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)

</details>



This document describes the CMake-based build system that GNU Radio uses for compilation, installation, and development. It explains the structure, configuration options, and conventions that govern how GNU Radio is built from source. For information about installing GNU Radio from pre-built packages, see [Installation and Building](#1.2).

## Overview

GNU Radio uses CMake as its build system. CMake provides a cross-platform way to generate native build system files (like Makefiles on Unix-like systems or Visual Studio projects on Windows) from a unified configuration.

```mermaid
graph TD
    subgraph "Build System Architecture"
        CMakeMain["Main CMakeLists.txt"]
        GrModules["CMAKE_MODULE_PATH<br>cmake/Modules/*.cmake"]
        GrConfig["GnuradioConfig.cmake"]
        CompOpts["Compiler Options<br>GrCompilerSettings.cmake"]
        PlatformConf["Platform Configuration<br>GrPlatform.cmake"]
        
        CompReg["Component Registration<br>GrComponent.cmake"]
        PythonInt["Python Integration<br>GrPython.cmake"]
        TestFrame["Testing Framework<br>GrTest.cmake"]
        
        ComponentBuild["Component Build<br>Runtime, Blocks, etc."]
        
        OutOfTree["Out-of-Tree Modules<br>FindGnuradio.cmake"]
    end
    
    CMakeMain --> GrModules
    GrModules --> CompOpts
    GrModules --> PlatformConf
    GrModules --> CompReg
    GrModules --> PythonInt
    GrModules --> TestFrame
    
    CMakeMain --> ComponentBuild
    
    GrConfig --> OutOfTree
    CMakeMain --> GrConfig
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: GNU Radio Build System Architecture**

Sources: [CMakeLists.txt](), [cmake/Modules/GrPlatform.cmake](), [cmake/Modules/GrPython.cmake]()

## Key CMake Modules

GNU Radio's build system is organized into several CMake modules that handle specific parts of the build process:

| Module | Purpose |
|--------|---------|
| GrComponent.cmake | Manages component registration and dependency tracking |
| GrPython.cmake | Handles Python integration, module building, and installation |
| GrBoost.cmake | Configures Boost libraries and headers |
| GrPlatform.cmake | Detects and configures platform-specific settings |
| GrCompilerSettings.cmake | Sets up compiler flags and options |
| GrTest.cmake | Configures the testing framework |
| GrVersion.cmake | Manages version numbering |
| GrMiscUtils.cmake | Contains utility functions for the build system |

Sources: [CMakeLists.txt:30-32](), [cmake/Modules/GrPython.cmake](), [cmake/Modules/GrMiscUtils.cmake]()

## Build Configuration

### Basic Configuration

The main CMakeLists.txt file defines the project and sets up the basic build environment. GNU Radio sets "Release" as the default build type to enable optimization, but users can override this with `-DCMAKE_BUILD_TYPE`.

```mermaid
flowchart TD
    subgraph "Build Configuration Flow"
        Start["cmake /path/to/source"]
        CheckInTree["Check for in-tree build<br>(prohibited)"]
        SetBuildType["Set default build type<br>(Release)"]
        ProjectSetup["Set up project<br>cmake_minimum_required<br>project(gnuradio)"]
        ModulePath["Set CMAKE_MODULE_PATH<br>to include custom modules"]
        CompilerSettings["Configure compiler settings"]
        Dependencies["Find dependencies<br>(Boost, Python, VOLK, etc.)"]
        ComponentReg["Register components"]
        ConfigTargets["Configure build targets"]
        GenBuildFiles["Generate build files"]
    end
    
    Start --> CheckInTree
    CheckInTree --> SetBuildType
    SetBuildType --> ProjectSetup
    ProjectSetup --> ModulePath
    ModulePath --> CompilerSettings
    CompilerSettings --> Dependencies
    Dependencies --> ComponentReg
    ComponentReg --> ConfigTargets
    ConfigTargets --> GenBuildFiles
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: GNU Radio Build Configuration Flow**

Sources: [CMakeLists.txt:9-25]()

### Version Information

GNU Radio uses a versioning scheme with major, API, ABI, and patch version components:

```
VERSION_MAJOR.VERSION_API.VERSION_ABI.VERSION_PATCH
```

The version is set in the main CMakeLists.txt file:

```
SET(VERSION_MAJOR 3)
SET(VERSION_API   11)
SET(VERSION_ABI   0)
SET(VERSION_PATCH git)
```

Sources: [CMakeLists.txt:46-51]()

### Installation Directories

GNU Radio defines several installation directories that control where different components are installed:

| Variable | Default | Description |
|----------|---------|-------------|
| GR_RUNTIME_DIR | bin | Path for executables |
| GR_LIBRARY_DIR | lib${LIB_SUFFIX} | Path for libraries |
| GR_INCLUDE_DIR | include | Path for header files |
| GR_DATA_DIR | share | Base path for data files |
| GR_PKG_DATA_DIR | ${GR_DATA_DIR}/${CMAKE_PROJECT_NAME} | Path for package data |
| GR_DOC_DIR | ${GR_DATA_DIR}/doc | Path for documentation |
| GR_CONF_DIR | etc | Path for configuration files |

Sources: [CMakeLists.txt:145-159](), [CMakeLists.txt:163-175]()

## Component System

GNU Radio uses a component system to manage the build process of different parts of the project. Each component can be enabled or disabled independently based on its dependencies.

```mermaid
flowchart TB
    subgraph "Component Registration System"
        CompReg["gr_register_component()"]
        EnableVar["ENABLE_X variable"]
        DepCheck["Dependency checking"]
        EnableComp["Enable component if<br>deps satisfied"]
        DisableComp["Disable component"]
        
        CompList["List of enabled components"]
    end
    
    CompReg --> EnableVar
    EnableVar --> DepCheck
    DepCheck --> |"Dependencies met"| EnableComp
    DepCheck --> |"Dependencies not met"| DisableComp
    EnableComp --> CompList
    
    subgraph "Example Components"
        Runtime["gnuradio-runtime"]
        Python["python-support"]
        GRC["GRC"]
        Blocks["gr-blocks"]
        CtrlPort["gr-ctrlport"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: GNU Radio Component Registration System**

Sources: [CMakeLists.txt:62-63](), [gnuradio-runtime/CMakeLists.txt:30-38](), [CMakeLists.txt:329-331]()

Components are registered using the `gr_register_component()` function, which sets up a variable to control whether the component is enabled and checks its dependencies.

Examples of key component registrations:

```
gr_register_component("testing-support" ENABLE_TESTING Boost_UNIT_TEST_FRAMEWORK_FOUND)
gr_register_component("python-support" ENABLE_PYTHON PYTHONLIBS_FOUND PACKAGING_FOUND
                      pybind11_FOUND NUMPY_FOUND)
gr_register_component("gnuradio-runtime" ENABLE_GNURADIO_RUNTIME
                     Boost_FOUND PYTHONINTERP_FOUND MPLIB_FOUND spdlog_FOUND Volk_FOUND)
```

Sources: [CMakeLists.txt:63](), [CMakeLists.txt:329-331](), [gnuradio-runtime/CMakeLists.txt:30-38]()

## Python Integration

GNU Radio has extensive Python integration, which is handled by the GrPython.cmake module. This module provides functions for finding Python interpreters and libraries, checking for required Python modules, and installing Python code.

```mermaid
flowchart TD
    subgraph "Python Integration"
        FindInterp["Find Python interpreter"]
        FindLibs["Find Python libraries"]
        ConfigModPath["Configure Python module paths"]
        FindNumPy["Find NumPy"]
        PyBindGen["Configure PyBind11"]
        
        PythonCheck["Check for required<br>Python modules"]
        PyInstall["Install Python files<br>(GR_PYTHON_INSTALL)"]
        
        BuildBindings["Build Python bindings"]
    end
    
    FindInterp --> FindLibs
    FindLibs --> ConfigModPath
    ConfigModPath --> FindNumPy
    FindNumPy --> PyBindGen
    
    PyBindGen --> PythonCheck
    PythonCheck --> PyInstall
    PythonCheck --> BuildBindings
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: Python Integration in GNU Radio Build System**

Sources: [cmake/Modules/GrPython.cmake:14-42](), [cmake/Modules/GrPython.cmake:91-111](), [cmake/Modules/GrPython.cmake:203-380]()

Key Python-related functions:

- `GR_PYTHON_CHECK_MODULE`: Checks if a Python module is available
- `GR_PYTHON_INSTALL`: Installs Python files and generates compiled Python files for testing
- `gr_python_check_module_raw`: Low-level function to check Python modules

The build system also handles Python bindings for C++ code, allowing GNU Radio components to be used from Python.

Sources: [cmake/Modules/GrPython.cmake:119-146](), [cmake/Modules/GrPython.cmake:203-380]()

## Library Building and Installation

The GNU Radio build system has utilities for building and installing libraries with consistent naming conventions and proper version information.

```mermaid
flowchart TD
    subgraph "Library Build and Installation"
        AddLib["add_library()"]
        SetProps["set_target_properties()<br>SOVERSION, VERSION"]
        InstallTargets["install(TARGETS)"]
        ExportTargets["install(EXPORT)"]
        ConfigFiles["Configure and install<br>CMake config files"]
    end
    
    AddLib --> SetProps
    SetProps --> InstallTargets
    InstallTargets --> ExportTargets
    ExportTargets --> ConfigFiles
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: Library Build and Installation Process**

Sources: [cmake/Modules/GrMiscUtils.cmake:57-89](), [gnuradio-runtime/lib/CMakeLists.txt:45-97]()

The `GR_LIBRARY_FOO` function encapsulates the common operations needed for library targets:

1. Setting library version properties
2. Installing library files to appropriate locations
3. Installing CMake export files for downstream projects
4. Generating and installing CMake package configuration files

Sources: [cmake/Modules/GrMiscUtils.cmake:57-89]()

## Platform-Specific Configuration

The build system includes handling for platform-specific settings through the GrPlatform.cmake module:

1. Detecting Linux distributions (Debian, RedHat, Slackware)
2. Setting appropriate library suffixes (lib vs. lib64)
3. Configuring Apple-specific settings (install_name, rpath)
4. Windows-specific compiler flags and definitions

```mermaid
flowchart LR
    subgraph "Platform Detection"
        DetectOS["Detect OS"]
        Linux["Linux"]
        MacOS["MacOS"]
        Windows["Windows"]
        
        Linux --> Debian["Debian"]
        Linux --> RedHat["RedHat"]
        Linux --> Slackware["Slackware"]
    end
    
    subgraph "Platform Configuration"
        LibSuffix["Library suffix<br>(64 for 64-bit RedHat)"]
        MacSettings["Apple-specific settings<br>(install_name, rpath)"]
        WinSettings["Windows-specific<br>compiler flags"]
        CrossCompile["Cross-compilation<br>settings"]
    end
    
    DetectOS --> Linux
    DetectOS --> MacOS
    DetectOS --> Windows
    
    Linux --> LibSuffix
    MacOS --> MacSettings
    Windows --> WinSettings
    DetectOS --> CrossCompile
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: Platform-Specific Configuration**

Sources: [cmake/Modules/GrPlatform.cmake:14-36](), [cmake/Modules/GrPlatform.cmake:41-60](), [CMakeLists.txt:261-277]()

## Dependencies Management

GNU Radio has many dependencies, handled through CMake's find_package system and custom Find modules:

```mermaid
flowchart TD
    subgraph "Dependencies Management"
        BoostFind["find_package(Boost)"]
        PythonFind["find_package(PythonInterp)<br>find_package(PythonLibs)"]
        VolkFind["find_package(Volk)"]
        
        DepVersionCheck["Version checking"]
        OptionalDeps["Optional dependencies<br>(Thrift, libunwind, etc.)"]
        MissingWarn["Warning for missing<br>optional dependencies"]
        
        BoostFind --> DepVersionCheck
        PythonFind --> DepVersionCheck
        VolkFind --> DepVersionCheck
        
        DepVersionCheck --> |"Version OK"| CompRegistration["Component registration"]
        DepVersionCheck --> |"Version too old"| MissingWarn
        
        OptionalDeps --> CompRegistration
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: Dependencies Management**

Sources: [CMakeLists.txt:62](), [CMakeLists.txt:347-363](), [CMakeLists.txt:291-325]()

Key dependencies include:

- Boost: Required for many C++ utilities and threading
- Python: For Python bindings and GRC
- VOLK: Vector-Optimized Library of Kernels
- CMake: Minimum version 3.16
- Various optional dependencies: SWIG, Thrift, NumPy, etc.

Dependencies are checked before components are registered, ensuring that components are only enabled if their dependencies are satisfied.

Sources: [CMakeLists.txt:25](), [CMakeLists.txt:347-363]()

## Out-of-Tree Module Development

GNU Radio's build system provides support for "out-of-tree" modules, which are modules developed independently from the main GNU Radio codebase but using the same build infrastructure.

```mermaid
flowchart TB
    subgraph "Out-of-Tree Module Build System"
        FindGNURadio["find_package(Gnuradio)"]
        ImportModules["Include GNU Radio CMake modules"]
        SetVersion["Set version information"]
        DirSetup["Setup installation directories"]
        RegisterComps["Register components"]
        AddSubdirs["Add subdirectories"]
        
        LibBuild["Build libraries"]
        PyBuild["Build Python bindings"]
        GRCInstall["Install GRC blocks"]
        HeaderInstall["Install headers"]
        DocBuild["Build documentation"]
    end
    
    FindGNURadio --> ImportModules
    ImportModules --> SetVersion
    SetVersion --> DirSetup
    DirSetup --> RegisterComps
    RegisterComps --> AddSubdirs
    
    AddSubdirs --> LibBuild
    AddSubdirs --> PyBuild
    AddSubdirs --> GRCInstall
    AddSubdirs --> HeaderInstall
    AddSubdirs --> DocBuild
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: Out-of-Tree Module Build System**

Sources: [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:9-36](), [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt:65-80]()

The modtool utility provides templates for creating new out-of-tree modules with the correct directory structure and CMake files. The template CMakeLists.txt includes:

1. Finding GNU Radio packages
2. Setting up version information
3. Configuring installation directories
4. Adding subdirectories for libraries, includes, Python bindings, GRC blocks, etc.

Sources: [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](), [gr-utils/modtool/templates/gr-newmod/lib/CMakeLists.txt]()

## Testing Framework

GNU Radio's build system includes a testing framework based on CMake's ctest with additional utilities for C++ and Python tests:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        EnableTest["enable_testing()"]
        GrTest["include(GrTest)"]
        
        CppTest["gr_add_cpp_test()"]
        PythonTest["gr_add_test()"]
        
        TestGen["Test generation"]
        CTest["ctest execution"]
    end
    
    EnableTest --> GrTest
    GrTest --> CppTest
    GrTest --> PythonTest
    
    CppTest --> TestGen
    PythonTest --> TestGen
    TestGen --> CTest
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: Testing Framework**

Sources: [CMakeLists.txt:27](), [gnuradio-runtime/lib/CMakeLists.txt:312-342]()

The testing framework provides functions for adding C++ and Python tests and ensures that the tests can find the necessary libraries and Python modules.

Sources: [gnuradio-runtime/lib/CMakeLists.txt:312-357]()

## Configuration Options

GNU Radio's build system provides several configuration options that can be set using CMake's `-D` flag:

| Option | Default | Description |
|--------|---------|-------------|
| CMAKE_BUILD_TYPE | Release | Build type (Release, Debug, RelWithDebInfo, MinSizeRel) |
| ENABLE_PYTHON | ON (if deps found) | Enable Python bindings |
| ENABLE_GR_CTRLPORT | OFF | Enable ControlPort |
| ENABLE_DOXYGEN | ON (if found) | Build documentation using Doxygen |
| ENABLE_TESTING | ON | Enable unit tests |
| ENABLE_EXAMPLES | ON | Build and install examples |
| ENABLE_NATIVE | OFF | Enable native CPU optimizations |
| CMAKE_INSTALL_PREFIX | /usr/local | Installation prefix |

Sources: [CMakeLists.txt:16-18](), [CMakeLists.txt:342](), [CMakeLists.txt:368-381](), [gnuradio-runtime/CMakeLists.txt:47]()

## Build Process Flow

The complete build process follows this general flow:

```mermaid
flowchart TD
    subgraph "GNU Radio Build Process Flow"
        Configure["cmake -B build -S source"]
        Build["cmake --build build"]
        Test["cd build && ctest"]
        Install["cmake --install build"]
    end
    
    subgraph "Configuration Phase"
        CheckDeps["Check dependencies"]
        SetupOpts["Setup build options"]
        RegisterComps["Register components"]
        GenBuildFiles["Generate build files"]
    end
    
    subgraph "Build Phase"
        BuildRuntime["Build gnuradio-runtime"]
        BuildBlocks["Build gr-blocks etc."]
        BuildPython["Build Python bindings"]
        BuildGRC["Build GRC (if enabled)"]
    end
    
    subgraph "Install Phase"
        InstLibs["Install libraries"]
        InstHeaders["Install headers"]
        InstPython["Install Python modules"]
        InstGRC["Install GRC blocks"]
        InstConf["Install configuration files"]
        InstDocs["Install documentation"]
    end
    
    Configure --> CheckDeps
    CheckDeps --> SetupOpts
    SetupOpts --> RegisterComps
    RegisterComps --> GenBuildFiles
    
    Build --> BuildRuntime
    BuildRuntime --> BuildBlocks
    BuildBlocks --> BuildPython
    BuildPython --> BuildGRC
    
    Test
    
    Install --> InstLibs
    InstLibs --> InstHeaders
    InstHeaders --> InstPython
    InstPython --> InstGRC
    InstGRC --> InstConf
    InstConf --> InstDocs
    
    GenBuildFiles --> Build
    BuildGRC --> Test
    Test --> Install
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Diagram: GNU Radio Build Process Flow**

Sources: [CMakeLists.txt](), [gnuradio-runtime/lib/CMakeLists.txt]()

## Conclusion

GNU Radio's build system is a comprehensive CMake-based framework that handles the complexities of building a large, multi-language signal processing toolkit. It manages dependencies, platform-specific configurations, component registration, and provides utilities for developers creating both in-tree and out-of-tree modules.

The build system is modular and extensible, allowing developers to add new components while maintaining compatibility with the existing infrastructure. By understanding the build system, developers can more effectively contribute to GNU Radio or create their own signal processing modules that integrate with GNU Radio.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/make-test.yml](.github/workflows/make-test.yml)
- [.github/workflows/pkg-debian.yml](.github/workflows/pkg-debian.yml)
- [.github/workflows/pkg-fedora.yml](.github/workflows/pkg-fedora.yml)
- [tools/check_installation_duplicates.bash](tools/check_installation_duplicates.bash)
- [tools/clang_format.py](tools/clang_format.py)
- [tools/collect_coredumps.bash](tools/collect_coredumps.bash)
- [tools/collect_installation.bash](tools/collect_installation.bash)
- [tools/setup_cmake_cache_flags.bash](tools/setup_cmake_cache_flags.bash)
- [tools/template_convert.py](tools/template_convert.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for GNU Radio. The pipeline automates code quality validation, multi-platform builds, testing, and package generation using GitHub Actions workflows. For information about the CMake build system that the CI/CD pipeline invokes, see [Build System Architecture](#7.1). For information about Python bindings validation, see [Python Bindings System](#7.3).

## Overview

The GNU Radio CI/CD pipeline consists of three primary workflows implemented as GitHub Actions:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| Make Test | `.github/workflows/make-test.yml` | Push/PR to `main` | Code quality, build, test across platforms |
| Package Fedora | `.github/workflows/pkg-fedora.yml` | Manual dispatch | Generate Fedora RPM packages |
| Package Debian | `.github/workflows/pkg-debian.yml` | Manual dispatch | Generate Debian/Ubuntu packages |

The main `make-test.yml` workflow validates every commit through a multi-stage pipeline: code quality checks, hash verification, matrix builds across multiple Linux distributions and Windows MinGW, comprehensive testing, and artifact generation.

**Sources:** [.github/workflows/make-test.yml:1-278](), [.github/workflows/pkg-fedora.yml:1-77](), [.github/workflows/pkg-debian.yml:1-77]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request to main"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Pre-Build Validation"
        CheckHashes["check-hashes Job<br/>Validate pybind11 hashes"]
        CheckCpp["check-formatting Job<br/>clang-format validation"]
        CheckPython["check-python-formatting Job<br/>PEP8 validation"]
    end
    
    subgraph "Build Jobs"
        LinuxDocker["linux-docker Job<br/>Matrix: 8+ distributions"]
        MinGW["mingw64 Job<br/>Windows build"]
    end
    
    subgraph "Build Steps"
        CMakeConfig["CMake Configuration"]
        Compile["Build (cmake --build)"]
        Test["CTest Execution"]
        Install["Installation"]
    end
    
    subgraph "Artifacts"
        CompileCommands["compile_commands.json"]
        InstallArchive["Installation Archive<br/>(squashfs)"]
        Packages["RPM/DEB Packages"]
    end
    
    Push --> CheckHashes
    PR --> CheckHashes
    Push --> CheckCpp
    PR --> CheckCpp
    Push --> CheckPython
    PR --> CheckPython
    Manual --> LinuxDocker
    Manual --> MinGW
    
    CheckHashes --> LinuxDocker
    CheckCpp --> LinuxDocker
    CheckPython --> LinuxDocker
    CheckHashes --> MinGW
    CheckCpp --> MinGW
    CheckPython --> MinGW
    
    LinuxDocker --> CMakeConfig
    MinGW --> CMakeConfig
    CMakeConfig --> Compile
    Compile --> Test
    Test --> Install
    
    Install --> CompileCommands
    Install --> InstallArchive
    Install --> Packages
```

**Sources:** [.github/workflows/make-test.yml:2-63]()

## Pre-Build Validation Jobs

### Hash Verification (`check-hashes`)

The `check-hashes` job validates that all pybind11 binding files have correct hash values embedded in their comments. This prevents issues where auto-generated bindings fall out of sync with their definitions.

**Key Steps:**
1. Checkout repository with depth 1 (shallow clone)
2. Configure git safe directory: `git config --global --add safe.directory ${GITHUB_WORKSPACE}`
3. Run hash fixer script: `gr-utils/bindtool/scripts/binding-hash-hotfixer.zsh`
4. Check for differences with `git diff`
5. Fail if any hashes are incorrect

The hash fixer scans binding files matching the pattern:
- `gr-*/python/*/bindings/*.cc`
- `gnuradio-runtime/python/gnuradio/gr/bindings/*.cc`

**Sources:** [.github/workflows/make-test.yml:11-33]()

### C++ Code Formatting (`check-formatting`)

The `check-formatting` job uses `clang-format` version 14 to validate C++ code style consistency across the repository.

**Validated Extensions:** `.h`, `.hpp`, `.cpp`, `.cc`, `.cc.in`

The job uses the `DoozyX/clang-format-lint-action@v0.14` GitHub Action, which internally invokes `clang-format` in check mode and reports formatting violations as GitHub annotations.

**Sources:** [.github/workflows/make-test.yml:37-47](), [tools/clang_format.py:52-56]()

### Python Code Formatting (`check-python-formatting`)

The `check-python-formatting` job validates Python code against PEP8 style guidelines using `pycodestyle` (via `quentinguidee/pep8-action@v1`).

**Configuration:**
- Maximum line length: 120 characters
- Ignored error codes: `E265,E266,E275,E402,E501,E704,E712,E713,E714,E711,E721,E722,E741,W504,W605`
- Excluded files: `*.yml.py`

This configuration is synchronized with `tox.ini` to ensure consistency between CI and local development.

**Sources:** [.github/workflows/make-test.yml:48-59](), [tox.ini:1-9]()

## Matrix Build Strategy

### Linux Docker Builds

The `linux-docker` job executes a matrix build across multiple Linux distributions using pre-built Docker containers. Each container includes all necessary dependencies.

**Build Matrix:**

| Distribution | Container ID | Special Flags | Purpose |
|--------------|--------------|---------------|---------|
| Ubuntu 22.04 | `gnuradio/ci:ubuntu-22.04-3.9` | Skip polar tests | Standard build |
| Ubuntu 24.04 | `gnuradio/ci:ubuntu-24.04-3.10` | None | Latest Ubuntu LTS |
| No-Python Ubuntu 24.04 | `gnuradio/ci:ubuntu-24.04-3.10` | `ENABLE_PYTHON=Off` | C++-only build |
| Fedora 41 | `gnuradio/ci:fedora-41-3.10` | Memory init patterns | Debug build |
| Fedora 42 clang | `gnuradio/ci:fedora-42-3.10` | Clang compiler, Ninja | Clang compatibility |
| Debian 12 | `gnuradio/ci:debian-12-3.10` | None | Debian stable |
| Debian 12 32-bit | `gnuradio/ci:debian-i386-12-3.10` | `--platform linux/i386` | 32-bit architecture |
| Doxygen | `gnuradio/ci:fedora-41-3.10` | `ENABLE_DOXYGEN=On` | Documentation build |

**Container Resources:**
- CPUs: 4 cores (configurable per distribution)
- Timeout: 120 minutes
- Volumes: `/build` mounted for build artifacts

**Sources:** [.github/workflows/make-test.yml:60-108]()

### Windows MinGW Build

The `mingw64` job builds GNU Radio on Windows using the MSYS2/MinGW-w64 toolchain.

**Key Dependencies Installed via `pacboy`:**
- Toolchain: `gcc`, `cmake`, `ninja`
- Libraries: `boost`, `fftw`, `volk`, `spdlog`, `pybind11`
- GUI: `qt5-base`, `qwt-qt5`, `gtk3`
- Hardware: `soapysdr`, `portaudio`, `jack2`
- Python: `python`, `python-numpy`, `python-pyqt5`, `python-mako`

**Sources:** [.github/workflows/make-test.yml:190-277]()

## Build Caching with sccache

GNU Radio uses `sccache` (Shared Compilation Cache) to accelerate builds by caching compiled objects in S3-compatible storage.

### sccache Configuration Flow

```mermaid
sequenceDiagram
    participant Workflow as "GitHub Workflow"
    participant Setup as "setup_cmake_cache_flags.bash"
    participant Sccache as "sccache Binary"
    participant S3 as "S3 Storage"
    participant CMake as "CMake Build"
    
    Workflow->>Setup: Check SCCACHE_S3_BUCKET env
    alt sccache available and S3 configured
        Setup->>Setup: Create ~/.config/sccache/config
        Setup->>Setup: Write S3 endpoint, bucket, region
        Setup->>Workflow: Output CXX_LAUNCHER flag
        Setup->>Workflow: Output C_LAUNCHER flag
        Workflow->>CMake: cmake -DCMAKE_CXX_COMPILER_LAUNCHER=sccache
        CMake->>Sccache: Compilation requests
        Sccache->>S3: Check cache for object hash
        alt Cache hit
            S3-->>Sccache: Return cached object
        else Cache miss
            Sccache->>Sccache: Compile locally
            Sccache->>S3: Store compiled object
        end
        Sccache-->>CMake: Return object file
    else sccache unavailable
        Setup->>Workflow: Skip sccache (notice)
        Workflow->>CMake: Normal build without caching
    end
```

**Configuration Script:** `tools/setup_cmake_cache_flags.bash`

The script performs the following checks:
1. Verify `sccache` binary is in PATH
2. Check for `SCCACHE_S3_BUCKET` environment variable
3. Generate `~/.config/sccache/config` with S3 credentials
4. Output CMake launcher flags to `GITHUB_OUTPUT`

**Environment Variables Required:**
- `SCCACHE_S3_ENDPOINT`: S3 API endpoint URL
- `SCCACHE_S3_BUCKET`: Bucket name for cache storage
- `SCCACHE_S3_REGION`: AWS region (optional)
- `AWS_ACCESS_KEY_ID`: S3 access key (from GitHub secrets)
- `AWS_SECRET_ACCESS_KEY`: S3 secret key (from GitHub secrets)

**CMake Integration:**
```bash
cmake -DCMAKE_CXX_COMPILER_LAUNCHER=/usr/bin/sccache \
      -DCMAKE_C_COMPILER_LAUNCHER=/usr/bin/sccache
```

After build completion, the workflow displays cache statistics:
```bash
sccache -s  # Shows cache hits/misses
```

**Sources:** [tools/setup_cmake_cache_flags.bash:1-37](), [.github/workflows/make-test.yml:117-124](), [.github/workflows/make-test.yml:188-189]()

## Build and Test Execution

### CMake Configuration Step

The workflow configures CMake with distribution-specific flags:

```yaml
cmake
  -DENABLE_DEFAULT=${{ matrix.enable_default || 'On' }}
  -DENABLE_DOXYGEN=${{ matrix.enable_doxygen || 'Off' }}
  -DENABLE_PYTHON=${{ matrix.enable_python || 'On' }}
  -DCMAKE_CXX_COMPILER_LAUNCHER=sccache
  -DCMAKE_C_COMPILER_LAUNCHER=sccache
  -DCMAKE_BUILD_TYPE=RelWithDebInfo
  ${GITHUB_WORKSPACE}
```

**Build Flags:**
- `CXXFLAGS`: Set to `-Werror` for most distributions (treat warnings as errors)
- Additional flags per distribution (e.g., `-ftrivial-auto-var-init=pattern` for Fedora 41)

**Sources:** [.github/workflows/make-test.yml:125-140]()

### Compilation Step

The build step uses either Make or Ninja depending on the distribution:

```bash
cmake --build /build --parallel $(nproc)
```

For Ninja-based builds (Fedora 42 clang):
```bash
cmake --build /build --
```

The `compile_commands.json` file is uploaded as an artifact for code analysis tools.

**Sources:** [.github/workflows/make-test.yml:141-152]()

### Test Execution

Tests run via CTest with parallel execution:

```bash
cd /build && ctest --output-on-failure -j2
```

**Test Configuration:**
- Parallel jobs: 2 (to avoid resource contention)
- `QT_QPA_PLATFORM=offscreen`: Prevents GUI tests from requiring X11
- Distribution-specific exclusions (e.g., `-E "qa_polar_..coder_(sc_)?systematic"` for Ubuntu 22.04)

**Sources:** [.github/workflows/make-test.yml:153-156]()

### Installation and Validation

After successful tests, the workflow performs installation and validation:

1. **System Installation:**
   ```bash
   cmake --install /build
   ```

2. **Dynamic Linker Configuration:**
   ```bash
   echo "/usr/local/lib64" >> /etc/ld.so.conf
   ldconfig
   ```

3. **Python Import Test:**
   ```bash
   python3 -c "import gnuradio.blocks; print(gnuradio.blocks.complex_to_float())"
   ```

4. **Bundle Installation:**
   ```bash
   cmake --install /build --prefix /target
   ```

5. **Archive Creation:**
   The `tools/collect_installation.bash` script creates a compressed squashfs archive of installed files.

6. **Duplicate Check:**
   The `tools/check_installation_duplicates.bash` script verifies no files were installed twice.

**Sources:** [.github/workflows/make-test.yml:157-186]()

## Artifact Generation

### Installation Archives

The workflow generates squashfs-compressed archives of the complete installation for each distribution.

**Script:** `tools/collect_installation.bash`

**Process:**
1. Validate installation directory exists and contains files
2. Create compressed archive using `mksquashfs` with zstd compression
3. Upload to GitHub Actions artifacts with 7-day retention

**Artifact Naming:** `{distribution} installation archive`

**Sources:** [tools/collect_installation.bash:1-27](), [.github/workflows/make-test.yml:168-183]()

### Compilation Database

The `compile_commands.json` file generated by CMake is uploaded for each distribution, enabling:
- Static analysis tools (clang-tidy, cppcheck)
- IDE integration
- Code navigation and refactoring tools

**Sources:** [.github/workflows/make-test.yml:141-147]()

## Packaging Workflows

### Fedora RPM Packaging

The `pkg-fedora.yml` workflow generates RPM packages and submits them to COPR (Cool Other Package Repo).

**Workflow Steps:**
1. Checkout specified branch
2. Install packaging tools: `fedora-packager`, `copr-cli`
3. Import GPG signing key from secrets
4. Run packaging script: `.packaging/scripts/pkg-fedora.sh`
5. Upload SRPM to GitHub artifacts
6. Submit to COPR using `copr-cli`

**Environment Variables:**
- `DISTRIBUTION=fedora`
- `GITBRANCH=main`
- `REV`: Package revision number (user input)

**Sources:** [.github/workflows/pkg-fedora.yml:1-77]()

### Debian/Ubuntu Packaging

The `pkg-debian.yml` workflow generates Debian packages and pushes them to Launchpad PPA.

**Workflow Steps:**
1. Checkout specified branch
2. Install packaging tools: `devscripts`, `debhelper`, `dh-python`
3. Import GPG signing key
4. Run packaging script: `.packaging/scripts/pkg-debian.sh`
5. Upload to Launchpad using `dput`

**Environment Variables:**
- `DISTRIBUTION`: Target distribution (e.g., `focal`, `jammy`)
- `GITBRANCH=main`
- `REV`: Package revision number
- `NAME`, `EMAIL`, `DEBFULLNAME`, `DEBEMAIL`: Package maintainer info

**Sources:** [.github/workflows/pkg-debian.yml:1-77]()

## Code Quality Tools

### clang-format Integration

The `tools/clang_format.py` script provides comprehensive C++ formatting validation and correction.

**Key Components:**

```mermaid
graph TB
    Script["clang_format.py"]
    
    subgraph "ClangFormat Class"
        Find["_validate_version()<br/>Find clang-format-14"]
        Lint["lint(file)<br/>Check formatting"]
        Format["format(file)<br/>Fix formatting"]
    end
    
    subgraph "Repo Class"
        GetCandidates["get_candidates()<br/>Query git for files"]
        FilterFiles["Filter .h/.cc/.cpp files<br/>Exclude volk/"]
    end
    
    subgraph "Parallel Processing"
        Workers["Worker Threads<br/>cpu_count() threads"]
        Queue["Task Queue"]
    end
    
    Script --> Find
    Script --> GetCandidates
    GetCandidates --> FilterFiles
    FilterFiles --> Queue
    Queue --> Workers
    Workers --> Lint
    Workers --> Format
```

**Validation Process:**
1. Find `clang-format` version 14.0 in PATH
2. Query git for tracked files matching `\.(h|cc|c)$`
3. Exclude files containing "volk" in path
4. Process files in parallel using worker threads (count = CPU cores)
5. For each file, run `clang-format --style=file` and compare output
6. Report differences as errors with file/line information

**Usage Modes:**
- `lint`: Check formatting without modifying files
- `format`: Apply formatting fixes in-place
- `reformat-branch`: Reformat entire branch commits

**Sources:** [tools/clang_format.py:1-827]()

### Hash Verification System

The binding hash system ensures pybind11 binding files remain synchronized with their source definitions.

**Hash Fixer Script:** `gr-utils/bindtool/scripts/binding-hash-hotfixer.zsh`

**Verified File Patterns:**
- `gr-*/python/*/bindings/*.cc`
- `gnuradio-runtime/python/gnuradio/gr/bindings/*.cc`

The CI job fails if any binding file has an incorrect hash, forcing developers to regenerate bindings when definitions change.

**Sources:** [.github/workflows/make-test.yml:24-33]()

## Pull Request Integration

### PR Template

The repository includes a pull request template at `.github/pull_request_template.md` that guides contributors through the submission process.

**Required Checklist Items:**
- Read CONTRIBUTING document
- Squash commits (one significant change per commit)
- Sign commits with DCO
- Follow code style (GREP1 guidelines)
- Update documentation
- Add tests with passing coverage

**PR Title Format:** `module: summary of change`

**Sources:** [.github/pull_request_template.md:1-40]()

### CI Status Requirements

All three pre-build validation jobs must pass before matrix builds execute:
1. `check-hashes`
2. `check-formatting`
3. `check-python-formatting`

The `linux-docker` and `mingw64` jobs depend on these checks:
```yaml
needs: [check-hashes, check-formatting, check-python-formatting]
```

This dependency ensures no build resources are consumed for PRs with formatting issues or incorrect hashes.

**Sources:** [.github/workflows/make-test.yml:62](), [.github/workflows/make-test.yml:193]()

## Utility Scripts

### Installation Duplicate Checker

The `tools/check_installation_duplicates.bash` script validates that no file is installed to multiple locations.

**Algorithm:**
1. Sort `install_manifest.txt`
2. Create unique sorted version
3. Compare using `comm -3`
4. Report any duplicates as errors

**Sources:** [tools/check_installation_duplicates.bash:1-16]()

### Coredump Collection

The `tools/collect_coredumps.bash` script archives coredump files if tests crash.

**Process:**
1. Check for `mksquashfs` tool availability
2. Verify coredump directory exists and contains files
3. Create compressed archive with zstd compression

**Sources:** [tools/collect_coredumps.bash:1-22]()

## Configuration Files

### Container Images

Pre-built Docker images are hosted at `ghcr.io/gnuradio/ci` and `gnuradio/ci` with distribution-specific tags:
- `ubuntu-22.04-3.9`: Ubuntu 22.04 with Python 3.9
- `ubuntu-24.04-3.10`: Ubuntu 24.04 with Python 3.10
- `fedora-41-3.10`: Fedora 41 with Python 3.10
- `fedora-42-3.10`: Fedora 42 with Python 3.10
- `debian-12-3.10`: Debian 12 with Python 3.10
- `debian-i386-12-3.10`: Debian 12 32-bit with Python 3.10

Each container includes all build dependencies pre-installed.

**Sources:** [.github/workflows/make-test.yml:76-104]()

### Environment Variables

| Variable | Purpose | Source |
|----------|---------|--------|
| `SCCACHE_S3_ENDPOINT` | S3 API endpoint | Repository variables |
| `SCCACHE_S3_BUCKET` | Cache bucket name | Repository variables |
| `SCCACHE_S3_REGION` | AWS region | Repository variables |
| `AWS_ACCESS_KEY_ID` | S3 access key | Repository secrets |
| `AWS_SECRET_ACCESS_KEY` | S3 secret key | Repository secrets |
| `GPG_PRIVATE_KEY` | Package signing key | Repository secrets |
| `PASSPHRASE` | GPG key passphrase | Repository secrets |
| `COPR_TOKEN` | Fedora COPR token | Repository secrets |

**Sources:** [.github/workflows/make-test.yml:118-129](), [.github/workflows/pkg-fedora.yml:47-76]()

---

# Page: Python Bindings System

# Python Bindings System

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
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the Python bindings system that exposes GNU Radio's C++ runtime and block implementations to Python. The bindings enable Python code to instantiate C++ blocks, construct flowgraphs, and execute signal processing operations implemented in C++. This system uses pybind11 to generate Python extension modules from C++ code.

For information about the C++ runtime architecture that these bindings expose, see [GNU Radio Runtime](#2). For details on the build system that compiles these bindings, see [Build System Architecture](#7.1).

## Architecture Overview

The Python bindings system translates C++ classes, functions, and types into Python-accessible interfaces. Each major C++ component (e.g., `block`, `buffer`, `flowgraph`) has a corresponding `*_python.cc` binding file that uses pybind11 macros to define the Python interface.

```mermaid
graph TB
    subgraph "C++ Runtime Layer"
        BlockCpp["block.cc<br/>Block Implementation"]
        BufferCpp["buffer.cc<br/>Buffer Implementation"]
        FlowgraphCpp["flowgraph.cc<br/>Flowgraph Implementation"]
        OtherCpp["Other C++ Classes<br/>sync_block, hier_block2, etc."]
    end
    
    subgraph "Binding Layer"
        BlockPy["block_python.cc<br/>bind_block()"]
        BufferPy["buffer_python.cc<br/>bind_buffer()"]
        FlowgraphPy["flowgraph_python.cc<br/>bind_flowgraph()"]
        OtherPy["Other Binding Files<br/>*_python.cc"]
        MainModule["python_bindings.cc<br/>PYBIND11_MODULE(gr_python)"]
    end
    
    subgraph "Python Extension Module"
        GrPython["gr_python.so<br/>Compiled Extension"]
    end
    
    subgraph "Python Runtime"
        PythonCode["User Python Code<br/>import gnuradio.gr"]
        TopBlock["top_block Instance"]
        BlockInstances["Block Instances"]
    end
    
    BlockCpp --> BlockPy
    BufferCpp --> BufferPy
    FlowgraphCpp --> FlowgraphPy
    OtherCpp --> OtherPy
    
    BlockPy --> MainModule
    BufferPy --> MainModule
    FlowgraphPy --> MainModule
    OtherPy --> MainModule
    
    MainModule --> GrPython
    
    GrPython --> PythonCode
    PythonCode --> TopBlock
    PythonCode --> BlockInstances
```

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:1-213](), [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-101]()

## Pybind11 Integration

GNU Radio uses pybind11 as the binding generator. The root CMake configuration detects pybind11 and enables Python support only when pybind11, Python libraries, and numpy are available.

| Dependency | Purpose | Version Check Location |
|------------|---------|----------------------|
| pybind11 | Binding generation framework | [CMakeLists.txt:313-319]() |
| Python libraries | Python interpreter and headers | [CMakeLists.txt:283]() |
| numpy | Array operations | [CMakeLists.txt:294-297]() |
| packaging | Version comparison | [CMakeLists.txt:284]() |

The `ENABLE_PYTHON` component is registered when all dependencies are satisfied:

[CMakeLists.txt:322-323]()

**Sources:** [CMakeLists.txt:313-323]()

## Binding File Structure

Each binding file follows a standard pattern using pybind11 macros. The file declares a `bind_*` function that is called from the main module initialization.

### Individual Binding File Pattern

```mermaid
graph LR
    HeaderFile["C++ Header<br/>gnuradio/block.h"]
    BindingFile["Binding File<br/>block_python.cc"]
    BindFunction["bind_block(py::module&)"]
    PyClass["py::class_<block>"]
    Methods["Method Bindings<br/>.def(), .def_property()"]
    
    HeaderFile --> BindingFile
    BindingFile --> BindFunction
    BindFunction --> PyClass
    PyClass --> Methods
```

Binding files contain:
- Include directives for pybind11 headers and the target C++ header
- A `bind_*` function that takes a `py::module&` parameter
- `py::class_<>` declarations for C++ classes
- Method bindings using `.def()` for functions and `.def_property()` for properties
- Enum bindings using `py::enum_<>`

Example structure from [gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc:1-71]():

The file defines `bind_rpccallbackregister_base(py::module& m)` which binds the `priv_lvl_t` and `KnobType` enums using `py::enum_<>`.

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc:1-71](), [gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc:1-35]()

## Main Module Organization

The `python_bindings.cc` file serves as the entry point for the Python extension module. It:

1. Initializes numpy's C API with `init_numpy()`
2. Imports the `pmt` module as a dependency
3. Calls all individual `bind_*` functions to register bindings
4. Defines module-level constants for data type sizes

### Module Initialization Flow

```mermaid
sequenceDiagram
    participant Python as Python Interpreter
    participant Module as PYBIND11_MODULE(gr_python)
    participant NumPy as init_numpy()
    participant PMT as pmt module
    participant Binders as bind_*() functions
    participant GrPython as gr_python module
    
    Python->>Module: import gnuradio.gr
    Module->>NumPy: Initialize numpy C API
    NumPy-->>Module: API initialized
    Module->>PMT: py::module::import("pmt")
    PMT-->>Module: pmt available
    Module->>Binders: Call bind_basic_block(m)
    Module->>Binders: Call bind_block(m)
    Module->>Binders: Call bind_buffer(m)
    Module->>Binders: Call bind_flowgraph(m)
    Module->>Binders: Call 50+ other bind_*()
    Binders-->>Module: All bindings registered
    Module->>Module: Set module constants
    Module-->>GrPython: Module ready
    GrPython-->>Python: gnuradio.gr available
```

The binding order in [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:106-197]() ensures dependencies are satisfied (e.g., `msg_accepter` is bound before `block` which uses it).

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:1-213]()

## Binding Generation System

GNU Radio uses `gr_pybind_make_check_hash` to manage binding compilation and hash verification. This CMake function is defined in `GrPybind.cmake` (referenced but not provided in the files).

### Hash-Based Binding Management

The system works as follows:

```mermaid
graph TB
    SourceFiles["Binding Source Files<br/>*_python.cc"]
    CMakeList["CMakeLists.txt<br/>list(APPEND gr_python_files ...)"]
    GrPybindFunc["gr_pybind_make_check_hash()"]
    HashCheck["Hash Verification<br/>Check file modifications"]
    Compilation["Compile gr_python Module"]
    Install["Install to GR_PYTHON_DIR"]
    
    SourceFiles --> CMakeList
    CMakeList --> GrPybindFunc
    GrPybindFunc --> HashCheck
    HashCheck -->|Modified| Compilation
    HashCheck -->|Unchanged| Compilation
    Compilation --> Install
    
    style HashCheck fill:#fff
```

The CMake configuration at [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:91]() invokes:

```cmake
gr_pybind_make_check_hash(gr ../../../.. gr::gr "${gr_python_files}")
```

This function:
- Creates the `gr_python` target (Python extension module)
- Sets up dependencies on the C++ runtime library
- Configures hash checking to detect when bindings need regeneration
- Links against `gnuradio-runtime` and pybind11

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-101]()

## Build Process Integration

The Python bindings are built as part of the gnuradio-runtime module when `ENABLE_PYTHON` is true.

### CMake Build Hierarchy

```mermaid
graph TB
    RootCMake["CMakeLists.txt<br/>Project Root"]
    GrRuntime["gnuradio-runtime/<br/>CMakeLists.txt"]
    GrRuntimeLib["gnuradio-runtime/lib/<br/>CMakeLists.txt"]
    GrRuntimePython["gnuradio-runtime/python/<br/>CMakeLists.txt"]
    GrBindings["gnuradio-runtime/python/<br/>gnuradio/gr/bindings/<br/>CMakeLists.txt"]
    
    LibTarget["libgnuradio-runtime.so<br/>C++ Runtime Library"]
    PythonTarget["gr_python.so<br/>Python Extension Module"]
    
    RootCMake -->|add_subdirectory| GrRuntime
    GrRuntime -->|add_subdirectory| GrRuntimeLib
    GrRuntime -->|if ENABLE_PYTHON| GrRuntimePython
    GrRuntimePython -->|add_subdirectory| GrBindings
    
    GrRuntimeLib --> LibTarget
    GrBindings --> PythonTarget
    PythonTarget -.->|links against| LibTarget
```

The build process:

1. **C++ Library Compilation**: [gnuradio-runtime/lib/CMakeLists.txt:52-105]() compiles the C++ runtime into `libgnuradio-runtime.so`

2. **Python Binding Compilation**: [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:91]() compiles binding sources into `gr_python.so`

3. **Conditional Definitions**: Control port bindings are conditionally included at [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:71-89]() when `ENABLE_GR_CTRLPORT` is true

4. **Installation**: The compiled extension is installed to `${GR_PYTHON_DIR}/gnuradio/gr` at [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:97-100]()

**Sources:** [gnuradio-runtime/CMakeLists.txt:1-97](), [gnuradio-runtime/lib/CMakeLists.txt:1-365](), [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-101]()

## Module and File Organization

The binding files are organized to mirror the C++ header structure:

| Binding Category | Files | Purpose |
|-----------------|-------|---------|
| Core Blocks | `block_python.cc`, `basic_block_python.cc`, `sync_block_python.cc` | Block base classes |
| Synchronization | `sync_decimator_python.cc`, `sync_interpolator_python.cc` | Decimation/interpolation blocks |
| Flowgraph | `flowgraph_python.cc`, `hier_block2_python.cc`, `top_block_python.cc` | Flowgraph construction |
| Buffers | `buffer_python.cc`, `buffer_reader_python.cc`, `buffer_type_python.cc` | Data buffers |
| Messages | `msg_accepter_python.cc`, `msg_handler_python.cc`, `msg_queue_python.cc` | Message passing |
| Utilities | `logger_python.cc`, `prefs_python.cc`, `constants_python.cc` | System utilities |
| Math | `math_python.cc`, `random_python.cc`, `fxpt_python.cc` | Mathematical functions |
| Tags | `tags_python.cc`, `tagged_stream_block_python.cc` | Stream tags |

The complete list is defined at [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:7-69]().

### Conditional Compilation

Control port bindings are conditionally included when the feature is enabled:

```mermaid
graph LR
    EnableCtrl["ENABLE_GR_CTRLPORT<br/>CMake Option"]
    CtrlSources["ControlPort Binding Files<br/>rpccallbackregister_base_python.cc<br/>rpcmanager_python.cc"]
    Definition["GR_HAVE_CTRLPORT<br/>Preprocessor Define"]
    Compilation["Conditional Code<br/>#ifdef GR_HAVE_CTRLPORT"]
    
    EnableCtrl -->|True| CtrlSources
    EnableCtrl -->|True| Definition
    Definition --> Compilation
    CtrlSources --> Compilation
```

The conditional compilation is controlled at [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:71-95]() and [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:78-94]().

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:1-101](), [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:1-213]()

## Installation and Runtime Loading

The compiled `gr_python` extension module is installed to the Python package directory structure:

```mermaid
graph TB
    BuildDir["Build Directory<br/>build/gnuradio-runtime/python/gnuradio/gr/"]
    Extension["gr_python.so"]
    InstallDir["Installation Directory<br/>${GR_PYTHON_DIR}/gnuradio/gr/"]
    PythonInit["__init__.py<br/>gnuradio.gr package"]
    UserCode["User Python Code<br/>from gnuradio import gr"]
    
    BuildDir --> Extension
    Extension -->|install| InstallDir
    InstallDir --> PythonInit
    PythonInit --> UserCode
    
    UserCode -.->|imports| Extension
```

The installation target is defined at [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:97-100]():

```cmake
install(
    TARGETS gr_python
    DESTINATION ${GR_PYTHON_DIR}/gnuradio/gr
    COMPONENT pythonapi)
```

When Python code executes `from gnuradio import gr`, the interpreter:
1. Locates the `gnuradio.gr` package in `${GR_PYTHON_DIR}`
2. Loads the `gr_python.so` extension module
3. Executes the `PYBIND11_MODULE(gr_python, m)` initialization function
4. Makes all bound C++ classes and functions available as Python objects

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:97-100](), [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:106-212]()

## Type Conversions and Constants

The binding system automatically handles type conversions between Python and C++ for standard types (integers, floats, strings). Complex types like `gr_complex` and numpy arrays require special handling through numpy's C API.

The module defines constants for data type sizes at [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:199-212]():

| Constant | C++ Expression | Purpose |
|----------|---------------|---------|
| `gr.sizeof_char` | `sizeof(char)` | Character type size |
| `gr.sizeof_short` | `sizeof(short)` | Short integer size |
| `gr.sizeof_int` | `sizeof(int)` | Integer size |
| `gr.sizeof_float` | `sizeof(float)` | Float size |
| `gr.sizeof_double` | `sizeof(double)` | Double size |
| `gr.sizeof_gr_complex` | `sizeof(gr_complex)` | Complex number size |

These constants are used throughout GNU Radio for buffer size calculations and type conversions.

**Sources:** [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc:96-212]()

## Extension to Other Modules

Each GNU Radio module (gr-blocks, gr-filter, gr-fft, etc.) follows the same binding pattern:

```mermaid
graph TB
    subgraph "Module: gr-blocks"
        BlocksLib["libgnuradio-blocks.so"]
        BlocksPy["blocks_python module"]
    end
    
    subgraph "Module: gr-filter"
        FilterLib["libgnuradio-filter.so"]
        FilterPy["filter_python module"]
    end
    
    subgraph "Module: gr-fft"
        FFTLib["libgnuradio-fft.so"]
        FFTPy["fft_python module"]
    end
    
    GrRuntime["gnuradio-runtime"]
    GrRuntimePy["gr_python module"]
    
    GrRuntime --> BlocksLib
    GrRuntime --> FilterLib
    GrRuntime --> FFTLib
    
    GrRuntimePy --> BlocksPy
    GrRuntimePy --> FilterPy
    GrRuntimePy --> FFTPy
    
    BlocksLib --> BlocksPy
    FilterLib --> FilterPy
    FFTLib --> FFTPy
```

Each module's Python bindings:
- Link against `gnuradio-runtime` and the module's C++ library
- Use `gr_pybind_make_check_hash` for compilation
- Install to `${GR_PYTHON_DIR}/gnuradio/<module_name>/`
- Follow the same file naming convention (`*_python.cc`)

The root `CMakeLists.txt` coordinates building all modules at [CMakeLists.txt:424-451]().

**Sources:** [CMakeLists.txt:424-451](), [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt:91]()