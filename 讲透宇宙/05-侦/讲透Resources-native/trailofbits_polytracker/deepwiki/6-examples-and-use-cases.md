<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 6 Examples and Use Cases · fetched 2026-11-16 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-listgen.demo](examples/Dockerfile-listgen.demo)
- [examples/Dockerfile-mupdf.demo](examples/Dockerfile-mupdf.demo)
- [examples/Dockerfile-png.demo](examples/Dockerfile-png.demo)
- [examples/Dockerfile-poppler.demo](examples/Dockerfile-poppler.demo)
- [examples/Dockerfile-qpdf.demo](examples/Dockerfile-qpdf.demo)
- [examples/analysis/ubet/Dockerfile](examples/analysis/ubet/Dockerfile)
- [examples/analysis/ubet/Dockerfile.nitro](examples/analysis/ubet/Dockerfile.nitro)
- [examples/analysis/ubet/Dockerfile.nitro.sanitizers](examples/analysis/ubet/Dockerfile.nitro.sanitizers)
- [examples/analysis/ubet/Dockerfile.polytracker](examples/analysis/ubet/Dockerfile.polytracker)
- [examples/analysis/ubet/README.md](examples/analysis/ubet/README.md)
- [examples/analysis/ubet/compress_tdag.py](examples/analysis/ubet/compress_tdag.py)
- [examples/analysis/ubet/run.sh](examples/analysis/ubet/run.sh)

</details>



This page demonstrates practical applications of PolyTracker across different domains, showing how to instrument real-world applications and perform meaningful analysis. The examples showcase PolyTracker's capabilities for taint tracking, grammar extraction, and program analysis in production software.

For detailed information about the instrumentation process, see [How PolyTracker Works](#3.1). For analysis techniques, see [Analysis Capabilities](#5). For build system integration details, see [Build System Integration](#4.2).

## Overview of Example Categories

PolyTracker includes several categories of examples that demonstrate different use cases:

| Category | Purpose | Key Tools |
|----------|---------|-----------|
| PDF Processing | File format analysis and grammar extraction | qpdf, poppler, mupdf |
| Security Research | Vulnerability detection and variability analysis | Nitro NITF parser |
| Image Processing | Binary format parsing analysis | libpng, image tools |
| General Applications | Template for other file format parsers | Various libraries |

## Example Workflow Architecture

```mermaid
graph TB
    subgraph "Source Applications"
        QPDF["qpdf (PDF processor)"]
        POPPLER["poppler tools (pdftotext, pdftops)"]
        MUPDF["mutool (MuPDF)"]
        NITRO["show_nitf++ (Nitro parser)"]
    end
    
    subgraph "PolyTracker Build Process"
        BUILD["polytracker build"]
        INSTRUMENT["polytracker instrument-targets"]
        FLAGS["--taint --ftrace --cflog"]
    end
    
    subgraph "Instrumented Executables"
        QPDF_TRACK["qpdf_track"]
        MUTOOL_TRACK["mutool_track"]
        NITRO_TRACK["nitro_trackRelease"]
        NITRO_DEBUG["nitro_trackDebug"]
    end
    
    subgraph "Analysis Scripts"
        EVAL_NITRO["eval_nitro.py"]
        COMPRESS["compress_tdag.py"]
        ANALYSIS["Domain-specific analysis"]
    end
    
    subgraph "Output Artifacts"
        TDAG["TDAG files"]
        REPORTS["Analysis reports"]
        GRAMMARS["Extracted grammars"]
    end
    
    QPDF --> BUILD
    POPPLER --> BUILD
    MUPDF --> BUILD
    NITRO --> BUILD
    
    BUILD --> INSTRUMENT
    INSTRUMENT --> FLAGS
    
    FLAGS --> QPDF_TRACK
    FLAGS --> MUTOOL_TRACK
    FLAGS --> NITRO_TRACK
    FLAGS --> NITRO_DEBUG
    
    QPDF_TRACK --> TDAG
    MUTOOL_TRACK --> TDAG
    NITRO_TRACK --> TDAG
    NITRO_DEBUG --> TDAG
    
    TDAG --> EVAL_NITRO
    TDAG --> COMPRESS
    TDAG --> ANALYSIS
    
    EVAL_NITRO --> REPORTS
    ANALYSIS --> GRAMMARS
    
    style TDAG fill:#f9f,stroke:#333,stroke-width:2px
    style BUILD fill:#e1f5fe,stroke:#333,stroke-width:2px
    style INSTRUMENT fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [examples/Dockerfile-qpdf.demo:19-27](), [examples/Dockerfile-poppler.demo:44-50](), [examples/Dockerfile-mupdf.demo:24-26](), [examples/analysis/ubet/Dockerfile.nitro:33-39]()

## PDF Processing Analysis

The PDF processing examples demonstrate PolyTracker's effectiveness for analyzing complex file format parsers. These examples instrument popular PDF processing tools to extract grammars and understand data flow patterns.

### QPDF Instrumentation

The QPDF example shows instrumentation of a complete PDF processing pipeline including JPEG dependency handling:

```mermaid
graph LR
    subgraph "Dependencies"
        JPEG["jpeg-9e library"]
        LIBJPEG["libjpeg-dev removal"]
    end
    
    subgraph "QPDF Build Process"
        CMAKE_CONFIG["cmake configuration"]
        CMAKE_BUILD["cmake build"]
        STATIC_LIBS["static libraries"]
    end
    
    subgraph "PolyTracker Integration"
        PT_BUILD["polytracker build"]
        PT_INSTRUMENT["polytracker instrument-targets"]
        IGNORE_LISTS["--ignore-lists libz"]
    end
    
    subgraph "Output"
        QPDF_INSTRUMENTED["qpdf.instrumented"]
        QPDF_TRACK["qpdf_track"]
    end
    
    JPEG --> PT_BUILD
    LIBJPEG --> PT_BUILD
    PT_BUILD --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD
    CMAKE_BUILD --> STATIC_LIBS
    STATIC_LIBS --> PT_INSTRUMENT
    PT_INSTRUMENT --> IGNORE_LISTS
    IGNORE_LISTS --> QPDF_INSTRUMENTED
    QPDF_INSTRUMENTED --> QPDF_TRACK
```

Key instrumentation command: `polytracker instrument-targets --taint --ftrace qpdf --ignore-lists libz`

**Sources:** [examples/Dockerfile-qpdf.demo:17-27]()

### Poppler Tools Analysis

The Poppler example demonstrates selective instrumentation of multiple related tools with shared dependencies:

**Configuration highlights:**
- Disables GUI components (`BUILD_GTK_TESTS=OFF`, `BUILD_QT5_TESTS=OFF`)
- Removes external dependencies (`ENABLE_BOOST=OFF`, `WITH_JPEG=OFF`)
- Instruments multiple targets: `pdftotext` and `pdftops`
- Uses ignore lists for system libraries: `--ignore-lists freetype fontconfig`

**Sources:** [examples/Dockerfile-poppler.demo:19-50]()

### MuPDF Integration

MuPDF demonstrates instrumentation of a recursive Git submodule project:

```mermaid
graph TB
    subgraph "Source Preparation"
        GIT_CLONE["git clone --recursive mupdf"]
        SUBMODULE["git submodule update --init"]
        CHECKOUT["git checkout specific commit"]
    end
    
    subgraph "Build Configuration"
        MAKE_CONFIG["make with custom flags"]
        NO_GUI["HAVE_X11=no HAVE_GLUT=no"]
        INSTALL_PREFIX["prefix=/usr/local"]
    end
    
    subgraph "Instrumentation"
        MUTOOL_BUILD["mutool binary"]
        PT_INSTRUMENT["polytracker instrument-targets"]
        MUTOOL_TRACK["mutool_track"]
    end
    
    GIT_CLONE --> SUBMODULE
    SUBMODULE --> CHECKOUT
    CHECKOUT --> MAKE_CONFIG
    MAKE_CONFIG --> NO_GUI
    NO_GUI --> INSTALL_PREFIX
    INSTALL_PREFIX --> MUTOOL_BUILD
    MUTOOL_BUILD --> PT_INSTRUMENT
    PT_INSTRUMENT --> MUTOOL_TRACK
```

**Sources:** [examples/Dockerfile-mupdf.demo:10-26]()

## Security Research Case Study

The UBet analysis represents a comprehensive security research application using PolyTracker to detect variability bugs in the Nitro NITF parser, as described in the LangSec '23 paper "Automatically Detecting Variability Bugs Through Hybrid Control and Data Flow Analysis."

### NITF Format Analysis

NITF (National Imagery Transmission Format) is a complex binary format with multiple incompatible specification versions:

| Specification | NITF Version | Description |
|---------------|--------------|-------------|
| MIL-STD-2500A | NITF 2.0 | Primary NITF 2.0 specification |
| MIL-STD-2500B | NITF 2.0 | Alternative NITF 2.0 mapping |
| MIL-STD-2500C | NITF 2.1 | Latest specification version |

The analysis targets the `show_nitf++` binary from the Nitro parser to understand how different NITF file variations affect parsing behavior.

**Sources:** [examples/analysis/ubet/README.md:16-22]()

### UBet Analysis Pipeline

```mermaid
graph TB
    subgraph "Build Configurations"
        RELEASE["Release build (nitro_Release)"]
        DEBUG["Debug build (nitro_Debug)"]
        INSTRUMENTED_REL["nitro_trackRelease"]
        INSTRUMENTED_DBG["nitro_trackDebug"]
    end
    
    subgraph "Instrumentation Flags"
        TAINT["--taint"]
        FTRACE["--ftrace"] 
        CFLOG["--cflog"]
    end
    
    subgraph "Analysis Tools"
        EVAL_SCRIPT["eval_nitro.py"]
        LOCATE["--locate flag"]
        COMPARE["--compare flag"]
        CFLOG_ANALYSIS["--cflog analysis"]
    end
    
    subgraph "Input Corpus"
        NITF_FILES["148 NITF files"]
        VALID["Valid files"]
        INVALID["Known-invalid files"]
    end
    
    subgraph "Analysis Outputs"
        VARIABILITY["Variability bug detection"]
        CONTROL_FLOW["Control flow analysis"]
        DATA_FLOW["Data flow patterns"]
    end
    
    RELEASE --> INSTRUMENTED_REL
    DEBUG --> INSTRUMENTED_DBG
    
    TAINT --> INSTRUMENTED_REL
    FTRACE --> INSTRUMENTED_REL
    CFLOG --> INSTRUMENTED_REL
    
    TAINT --> INSTRUMENTED_DBG
    FTRACE --> INSTRUMENTED_DBG
    CFLOG --> INSTRUMENTED_DBG
    
    INSTRUMENTED_REL --> EVAL_SCRIPT
    INSTRUMENTED_DBG --> EVAL_SCRIPT
    
    NITF_FILES --> VALID
    NITF_FILES --> INVALID
    VALID --> EVAL_SCRIPT
    INVALID --> EVAL_SCRIPT
    
    EVAL_SCRIPT --> LOCATE
    EVAL_SCRIPT --> COMPARE
    EVAL_SCRIPT --> CFLOG_ANALYSIS
    
    LOCATE --> VARIABILITY
    COMPARE --> CONTROL_FLOW
    CFLOG_ANALYSIS --> DATA_FLOW
```

**Key analysis commands:**
```bash
find nitfdir/ -type f | python3 eval_nitro.py --locate
mkdir output
python3 eval_nitro.py --cflog --compare output/U_2001E.NTF/
```

**Sources:** [examples/analysis/ubet/README.md:25-34](), [examples/analysis/ubet/Dockerfile.nitro:33-58]()

### Development Environment Setup

The UBet example includes multiple Docker configurations for different analysis needs:

| Dockerfile | Purpose | Key Features |
|------------|---------|--------------|
| `Dockerfile.nitro` | PolyTracker analysis | Full instrumentation with taint tracking |
| `Dockerfile.nitro.sanitizers` | Sanitizer comparison | ASan and UBSan for baseline |
| `Dockerfile.polytracker` | Clean environment | Minimal PolyTracker setup |
| `Dockerfile` | Analysis only | Python tools without LLVM environment |

**Sources:** [examples/analysis/ubet/README.md:10-14]()

## Common Instrumentation Patterns

### Build System Integration

All examples follow a consistent pattern using PolyTracker's build system integration:

1. **Source preparation:** Clone or download target application
2. **Dependency handling:** Build static libraries with `polytracker build`
3. **Application build:** Compile main application with `polytracker build`
4. **Instrumentation:** Apply taint tracking with `polytracker instrument-targets`

### Instrumentation Flags

| Flag | Purpose | Usage Pattern |
|------|---------|---------------|
| `--taint` | Enable taint tracking | Used in all examples |
| `--ftrace` | Function tracing | Used for control flow analysis |
| `--cflog` | Control flow logging | Used in UBet for detailed analysis |
| `--ignore-lists` | Skip system libraries | Common for freetype, fontconfig, libz |

### Docker Integration

All examples use multi-stage Docker builds with the base image `trailofbits/polytracker:latest` to ensure consistent environments and reproducible builds.

**Sources:** [examples/Dockerfile-qpdf.demo:26](), [examples/Dockerfile-poppler.demo:47-50](), [examples/Dockerfile-mupdf.demo:25](), [examples/analysis/ubet/Dockerfile.nitro:33-37]()

## Analysis Utilities

### TDAG Compression

The examples include utility scripts for optimizing TDAG file storage:

`compress_tdag.py` provides functionality to compact sparse TDAG files by removing unused space between sections while preserving the section alignment requirements.

Key functions:
- `copy_section()`: Efficiently copies TDAG sections using `os.copy_file_range()`
- `compact_section()`: Recalculates section offsets for dense packing

**Sources:** [examples/analysis/ubet/compress_tdag.py:10-34]()

### Evaluation Scripts

The `eval_nitro.py` script demonstrates domain-specific analysis capabilities:
- File corpus processing with `--locate` flag
- Comparative analysis with `--compare` flag  
- Control flow logging analysis with `--cflog` flag

**Sources:** [examples/analysis/ubet/README.md:31-33]()

---

