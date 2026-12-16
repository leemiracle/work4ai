<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/nextpnr · page 5 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/build_common.sh](.github/ci/build_common.sh)
- [.github/ci/build_ecp5.sh](.github/ci/build_ecp5.sh)
- [.github/ci/build_generic.sh](.github/ci/build_generic.sh)
- [.github/ci/build_ice40.sh](.github/ci/build_ice40.sh)
- [.github/ci/build_machxo2.sh](.github/ci/build_machxo2.sh)
- [.github/ci/build_mistral.sh](.github/ci/build_mistral.sh)
- [.github/ci/build_nexus.sh](.github/ci/build_nexus.sh)
- [.github/ci/build_rust.sh](.github/ci/build_rust.sh)
- [.github/workflows/arch_ci.yml](.github/workflows/arch_ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BBAsm.cmake](cmake/BBAsm.cmake)
- [docs/nexus.md](docs/nexus.md)
- [ecp5/CMakeLists.txt](ecp5/CMakeLists.txt)
- [himbaechel/CMakeLists.txt](himbaechel/CMakeLists.txt)
- [himbaechel/uarch/example/CMakeLists.txt](himbaechel/uarch/example/CMakeLists.txt)
- [himbaechel/uarch/gowin/CMakeLists.txt](himbaechel/uarch/gowin/CMakeLists.txt)
- [himbaechel/uarch/ng-ultra/CMakeLists.txt](himbaechel/uarch/ng-ultra/CMakeLists.txt)
- [himbaechel/uarch/xilinx/CMakeLists.txt](himbaechel/uarch/xilinx/CMakeLists.txt)
- [ice40/CMakeLists.txt](ice40/CMakeLists.txt)
- [ice40/smoketest/attosoc/smoketest.sh](ice40/smoketest/attosoc/smoketest.sh)
- [machxo2/CMakeLists.txt](machxo2/CMakeLists.txt)
- [nexus/CMakeLists.txt](nexus/CMakeLists.txt)

</details>



This document provides an overview of the nextpnr build system, explaining how it is configured, compiled, and how the various architecture implementations are integrated. For information about architecture-specific features, see [Architecture Implementations](#3).

## 1. Overview

The nextpnr build system is based on CMake and is designed to support multiple FPGA architecture backends while sharing common code. It handles the compilation of the core codebase, architecture-specific implementations, chip database generation, and packaging of final binaries.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        cmake["CMake Configuration"]
        options["Build Options"]
        arch_select["Architecture Selection<br>-DARCH=..."]
        
        cmake --> options
        options --> arch_select
        options --> gui["GUI Support<br>-DBUILD_GUI=..."]
        options --> python["Python Bindings<br>-DBUILD_PYTHON=..."]
        options --> rust["Rust Integration<br>-DBUILD_RUST=..."]
        options --> static["Static Build<br>-DSTATIC_BUILD=..."]
        options --> tests["Build Tests<br>-DBUILD_TESTS=..."]
        options --> chipdb["External ChipDB<br>-DEXTERNAL_CHIPDB=..."]
    end

    subgraph "Build Targets"
        arch_select --> targets["Architecture-specific Targets"]
        targets --> ice40["nextpnr-ice40"]
        targets --> ecp5["nextpnr-ecp5"]
        targets --> nexus["nextpnr-nexus"]
        targets --> machxo2["nextpnr-machxo2"]
        targets --> mistral["nextpnr-mistral"]
        targets --> himbaechel["nextpnr-himbaechel"]
        targets --> generic["nextpnr-generic"]
    end

    subgraph "Dependencies"
        deps["External Dependencies"]
        deps --> boost["Boost"]
        deps --> eigen["Eigen3"]
        deps --> py["Python 3.5+"]
        deps --> qt["Qt5 (if GUI enabled)"]
        deps --> arch_deps["Architecture-specific Dependencies"]
        arch_deps --> icestorm["IceStorm (ice40)"]
        arch_deps --> trellis["Trellis (ecp5/machxo2)"]
        arch_deps --> oxide["Project Oxide (nexus)"]
        arch_deps --> apycula["Apycula (himbaechel-gowin)"]
    end

    cmake -.-> deps
```

Sources: [CMakeLists.txt:25-34](), [CMakeLists.txt:120-132]()

## 2. Build Configuration

### 2.1 Basic Setup

To build nextpnr, you need to:

1. Create a build directory (in-tree builds are not supported)
2. Run CMake with the desired configuration options
3. Build the desired targets

```bash
# Example build for ice40 architecture
cmake . -B build -DARCH=ice40
cmake --build build
```

The most important CMake options are:

| Option | Default | Description |
|--------|---------|-------------|
| `ARCH` | (None, Required) | Target architecture(s) to build |
| `BUILD_GUI` | OFF | Build graphical user interface |
| `BUILD_PYTHON` | ON | Build Python integration |
| `BUILD_TESTS` | OFF | Build test suite |
| `STATIC_BUILD` | OFF | Create static build |
| `EXTERNAL_CHIPDB` | OFF | Use external chip database binaries |

Sources: [CMakeLists.txt:25-34](), [CMakeLists.txt:120-132]()

### 2.2 Architecture Selection

The `ARCH` option must be provided and can be:
- A single architecture name (e.g., `ice40`, `ecp5`)
- `all` - build all stable architectures
- `all+alpha` - build all architectures including experimental ones
- A list of architectures to build

```bash
# Build just ice40
cmake . -B build -DARCH=ice40

# Build multiple architectures
cmake . -B build -DARCH="ice40;ecp5"

# Build all stable architectures
cmake . -B build -DARCH=all
```

Currently available architectures:

| Architecture | Status | Description |
|--------------|--------|-------------|
| `generic` | Stable | Generic architecture not tied to specific hardware |
| `ice40` | Stable | Lattice iCE40 FPGAs |
| `ecp5` | Stable | Lattice ECP5 FPGAs |
| `nexus` | Experimental | Lattice Nexus FPGAs |
| `machxo2` | Experimental | Lattice MachXO2 FPGAs |
| `mistral` | Experimental | Intel Cyclone V FPGAs |
| `himbaechel` | Experimental | Multi-vendor architecture framework |

Sources: [CMakeLists.txt:116-138]()

### 2.3 Device Selection

For each architecture, you can configure which specific device variants to include:

```bash
# Build ice40 with only specific devices
cmake . -B build -DARCH=ice40 -DICE40_DEVICES="1k;8k"

# Build ECP5 with specific devices
cmake . -B build -DARCH=ecp5 -DECP5_DEVICES="25k;85k"
```

Sources: [ice40/CMakeLists.txt:43-46](), [ecp5/CMakeLists.txt:37-40](), [nexus/CMakeLists.txt:30-32](), [machxo2/CMakeLists.txt:34-36](), [himbaechel/uarch/gowin/CMakeLists.txt:23-27]()

## 3. ChipDB Generation Process

A critical part of the nextpnr build process is the generation of chip databases (ChipDBs), which contain information about the FPGA architecture, including the available logic elements, routing resources, and timing data.

```mermaid
flowchart TD
    subgraph "ChipDB Generation Pipeline"
        direction LR
        
        source_data["Source Data<br>(Architecture-specific)"]
        python_script["Python Generator Script<br>(architecture/xxx_import.py)"]
        bba_files["BBA Files<br>(Binary Blob Assembly)"]
        bbasm["bbasm Compiler"]
        binary_chipdb["Binary ChipDB Files"]
        
        source_data --> python_script
        python_script --> bba_files
        bba_files --> bbasm
        bbasm --> binary_chipdb
    end
    
    subgraph "Embedding Methods"
        direction TB
        binary_chipdb --> embed_method{"Embedding Method<br>(BBASM_MODE)"}
        
        embed_method --> binary["binary<br>(separate file)"]
        embed_method --> embed["embed<br>(C++ variables)"]
        embed_method --> string["string<br>(C++ string literals)"]
        embed_method --> resource["resource<br>(Windows resources)"]
    end
    
    subgraph "Usage in nextpnr"
        direction TB
        binary --> extload["Load at runtime"]
        embed --> compiled["Compiled into executable"]
        string --> compiled
        resource --> compiled
        
        compiled --> nextpnr["nextpnr binary"]
        extload --> nextpnr
    end
```

Sources: [CMakeLists.txt:60-71](), [cmake/BBAsm.cmake:1-229](), [ice40/CMakeLists.txt:68-90](), [ecp5/CMakeLists.txt:47-72]()

### 3.1 BBA File Production

For each supported device:

1. Architecture-specific Python scripts generate Binary Blob Assembly (BBA) files
2. The BBA files contain a standardized representation of chip resources
3. The `bbasm` tool compiles these BBA files into the final ChipDB binary format

The process is managed through CMake functions:

- `add_bba_produce_command`: Generates BBA files from source data
- `add_bba_compile_command`: Compiles BBA files into binary or embedded formats

Sources: [cmake/BBAsm.cmake:24-102](), [cmake/BBAsm.cmake:104-229]()

### 3.2 ChipDB Embedding Modes

The `BBASM_MODE` setting determines how ChipDBs are included in nextpnr:

- `binary`: ChipDBs are stored as separate files, loaded at runtime
- `embed`: ChipDBs are embedded as C++ variables in generated code
- `string`: ChipDBs are embedded as string literals in C++ code
- `resource`: ChipDBs are embedded as Windows resources (Windows only)

The mode is selected based on platform and build options:

```mermaid
flowchart TD
    start["BBASM_MODE Selection"] --> ext{"EXTERNAL_CHIPDB?"}
    ext -->|"Yes"| binary["binary mode"]
    ext -->|"No"| hash{"Has Hash Embed?"}
    hash -->|"Yes"| embed["embed mode"]
    hash -->|"No"| win{"Windows?"}
    win -->|"Yes"| resource["resource mode"]
    win -->|"No"| string["string mode"]
```

Sources: [CMakeLists.txt:60-71](), [cmake/BBAsm.cmake:104-227]()

## 4. Multi-Architecture Build System

The nextpnr build system is designed to support multiple FPGA architectures through a modular approach.

```mermaid
flowchart LR
    subgraph "Core Components"
        kernel["nextpnr_kernel"]
        place["nextpnr_place"]
        route["nextpnr_route"]
        frontend["nextpnr_frontend"]
        json["nextpnr_json"]
    end
    
    subgraph "Architecture Support"
        add_arch["add_nextpnr_architecture()"]
        
        add_arch --> arch_defs["Architecture-Defs Library"]
        add_arch --> arch_core["Architecture-Core Library"]
        add_arch --> arch_chipdb["Architecture-ChipDB"]
        add_arch --> arch_exe["Architecture Executable"]
        add_arch --> arch_test["Architecture Tests"]
        
        arch_core --> kernel
        arch_core --> place
        arch_core --> route
        arch_core --> frontend
        arch_core --> json
    end
    
    subgraph "Architecture Implementation"
        for_each["foreach (family ${ARCH})"]
        for_each --> arch_cmake["Include architecture CMakeLists.txt"]
        arch_cmake --> arch_sources["Architecture Sources"]
        arch_sources --> add_arch
    end
```

Sources: [CMakeLists.txt:248-377](), [CMakeLists.txt:380-383]()

### 4.1 Architecture Function

The `add_nextpnr_architecture` function is the core of the multi-architecture support. It:

1. Creates the necessary library targets for an architecture
2. Sets up architecture-specific compile definitions
3. Links with common code components
4. Configures chip database generation
5. Creates the final executable target

This allows each architecture to be built as a separate executable (e.g., `nextpnr-ice40`, `nextpnr-ecp5`) while sharing common code.

Sources: [CMakeLists.txt:248-377]()

### 4.2 Himbächel Special Case

The Himbächel architecture is a special case that supports multiple "microarchitectures" (vendor-specific implementations). It can be built in two ways:

1. **Unified Mode**: One `nextpnr-himbaechel` executable supporting all configured microarchitectures
2. **Split Mode**: Separate executables for each microarchitecture (`nextpnr-himbaechel-gowin`, etc.)

```mermaid
flowchart TD
    himbaechel["himbaechel Architecture"]
    
    himbaechel --> split{"HIMBAECHEL_SPLIT?"}
    
    split -->|"Yes"| separate["Separate Executables"]
    separate --> gowin_exe["nextpnr-himbaechel-gowin"]
    separate --> xilinx_exe["nextpnr-himbaechel-xilinx"]
    separate --> ngultra_exe["nextpnr-himbaechel-ng-ultra"]
    
    split -->|"No"| unified["Unified Executable"]
    unified --> unified_exe["nextpnr-himbaechel"]
    unified_exe --> gowin_lib["himbaechel-gowin-chipdb"]
    unified_exe --> xilinx_lib["himbaechel-xilinx-chipdb"]
    unified_exe --> ngultra_lib["himbaechel-ng-ultra-chipdb"]
    
    subgraph "Microarchitectures"
        uarch_config["HIMBAECHEL_UARCH=..."]
        uarch_config --> uarch_list["all OR specific uarch"]
        uarch_list --> uarch_gowin["gowin"]
        uarch_list --> uarch_xilinx["xilinx"]
        uarch_list --> uarch_ngultra["ng-ultra"]
        uarch_list --> uarch_example["example"]
    end
    
    uarch_config --> himbaechel
```

Sources: [himbaechel/CMakeLists.txt:1-93](), [himbaechel/uarch/gowin/CMakeLists.txt:1-55](), [himbaechel/uarch/xilinx/CMakeLists.txt:1-56](), [himbaechel/uarch/ng-ultra/CMakeLists.txt:1-63]()

## 5. Build Dependencies

### 5.1 Common Dependencies

All nextpnr builds require:

- Boost (filesystem, program_options, iostreams, system, thread)
- Eigen3
- Python 3.5+ (if Python bindings are enabled)
- Qt5 (if GUI is enabled)

Sources: [CMakeLists.txt:171-186](), [CMakeLists.txt:198-207]()

### 5.2 Architecture-Specific Dependencies

Different architectures require specific external tools and databases:

| Architecture | Dependencies | CMake Module |
|--------------|--------------|-------------|
| `ice40` | Project IceStorm | FindIceStorm.cmake |
| `ecp5`, `machxo2` | Project Trellis | FindTrellis.cmake |
| `nexus` | Project Oxide | FindOxide.cmake |
| `himbaechel-gowin` | Apycula | FindApycula.cmake |
| `himbaechel-xilinx` | Project X-Ray DB | Manual path setting |
| `himbaechel-ng-ultra` | Project Beyond DB | Manual path setting |

Sources: [ice40/CMakeLists.txt:1-3](), [ecp5/CMakeLists.txt:1-3](), [nexus/CMakeLists.txt:1-3](), [himbaechel/uarch/gowin/CMakeLists.txt:1-3](), [himbaechel/uarch/xilinx/CMakeLists.txt:26-29](), [himbaechel/uarch/ng-ultra/CMakeLists.txt:25-29]()

## 6. CI/GitHub Actions Integration

The nextpnr CI system uses GitHub Actions to build and test the codebase for different architectures. The workflow is defined in `.github/workflows/arch_ci.yml`.

Each architecture has a dedicated build script (e.g., `build_ice40.sh`, `build_ecp5.sh`) that:

1. Installs required dependencies
2. Configures and builds nextpnr for the specific architecture
3. Runs architecture-specific tests

This ensures that all architecture backends remain functional during development.

Sources: [.github/workflows/arch_ci.yml:1-96](), [.github/ci/build_ice40.sh:1-28](), [.github/ci/build_ecp5.sh:1-24]()

## 7. Build Examples

### 7.1 Building for iCE40

```bash
# Clone the repository
git clone https://github.com/YosysHQ/nextpnr
cd nextpnr

# Install dependencies (Ubuntu example)
sudo apt-get install build-essential cmake python3-dev python3-pip \
    libboost-all-dev libeigen3-dev qt5-default

# Install IceStorm (required for ice40 support)
# Instructions: https://github.com/YosysHQ/icestorm

# Configure and build
cmake . -B build -DARCH=ice40 -DICESTORM_INSTALL_PREFIX=/usr/local
cmake --build build -j$(nproc)

# The executable will be in build/nextpnr-ice40
```

### 7.2 Building Multiple Architectures

```bash
# Configure and build for both ice40 and ecp5
cmake . -B build -DARCH="ice40;ecp5" \
    -DICESTORM_INSTALL_PREFIX=/usr/local \
    -DTRELLIS_INSTALL_PREFIX=/usr/local
cmake --build build -j$(nproc)

# The executables will be in build/nextpnr-ice40 and build/nextpnr-ecp5
```

### 7.3 Building Himbächel with Gowin Support

```bash
# Configure and build
cmake . -B build -DARCH=himbaechel -DHIMBAECHEL_UARCH=gowin \
    -DHIMBAECHEL_GOWIN_DEVICES="GW1N-1;GW1N-4" 
cmake --build build -j$(nproc)

# The executable will be in build/nextpnr-himbaechel
```

---

