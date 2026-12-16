<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 9 Developer Documentation · fetched 2026-11-16 -->

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/CMake_doxyfile.cmake](docs/CMake_doxyfile.cmake)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [drsyscall/drsyscall.dox](drsyscall/drsyscall.dox)
- [framework/drmf.dox](framework/drmf.dox)
- [framework/public.h](framework/public.h)
- [umbra/umbra.dox](umbra/umbra.dox)

</details>



## Purpose and Scope

This document provides technical guidance for developers working on the Dr. Memory codebase itself, focusing on documentation generation systems, development workflows, and maintaining the Dr. Memory Framework (DRMF) documentation infrastructure. 

For information about using Dr. Memory or its extensions, see [Dr. Memory Overview](#1). For details on building Dr. Memory from source, see [Build System](#6).

## Documentation Generation System Overview

Dr. Memory uses a sophisticated multi-stage documentation generation system based on Doxygen, with custom CMake scripts for preprocessing and configuration. The system generates both standalone HTML documentation and embeddable web documentation.

### Documentation Build Architecture

```mermaid
flowchart TD
    subgraph "Source Files"
        DOX_SRC[".dox files<br/>main.dox, using.dox, drmf.dox"]
        DOX_IN[".dox.in files<br/>options-base.dox.in"]
        HEADERS["API Headers<br/>framework/public.h<br/>drsyscall/drsyscall.h<br/>umbra/umbra.h"]
        OPTIONS_C["options-docs.c<br/>Option Documentation"]
    end
    
    subgraph "Configuration Generation"
        CMAKE_CPP["CMAKE_CPP_FOR_OPS<br/>C Preprocessor"]
        DOXYFILE_SCRIPT["CMake_doxyfile.cmake<br/>Configuration Script"]
        DOXYFILE_IN["Doxyfile.in<br/>Template"]
    end
    
    subgraph "Build Outputs"
        OPTIONS_DOX["options-docs.dox<br/>Generated Options Docs"]
        DOXYFILE["Doxyfile<br/>Final Configuration"]
        HTML_DOCS["html/index.html<br/>Standalone Documentation"]
        EMBED_DOCS["embed/html/index.html<br/>Embeddable Documentation"]
    end
    
    OPTIONS_C --> CMAKE_CPP
    CMAKE_CPP --> OPTIONS_DOX
    
    DOX_SRC --> DOXYFILE_SCRIPT
    DOX_IN --> DOXYFILE_SCRIPT
    HEADERS --> DOXYFILE_SCRIPT
    OPTIONS_DOX --> DOXYFILE_SCRIPT
    DOXYFILE_IN --> DOXYFILE_SCRIPT
    
    DOXYFILE_SCRIPT --> DOXYFILE
    
    DOXYFILE --> HTML_DOCS
    DOXYFILE --> EMBED_DOCS
```

**Sources:** [docs/CMakeLists.txt:83-130](), [docs/CMake_doxyfile.cmake:82-228](), [docs/Doxyfile.in:1-250]()

The documentation system processes multiple input types:
- **Doxygen source files** (`.dox`) containing documentation content
- **Template files** (`.dox.in`) for dynamic content generation  
- **API headers** with embedded documentation comments
- **Configuration templates** (`Doxyfile.in`) for Doxygen settings

## Doxygen Configuration System

### Configuration Template Processing

The `Doxyfile.in` template uses CMake variable substitution and custom preprocessing to generate platform-specific and tool-specific documentation configurations.

```mermaid
flowchart LR
    subgraph "Template Variables"
        TOOL_VER["TOOL_VERSION=X.Y.Z"]
        FRONT_END["FRONT_END=drmemory"]
        PLATFORM["PLATFORM=Linux"]
        ENABLED_SEC["ENABLED_SECTIONS"]
    end
    
    subgraph "CMake Processing"
        CMAKE_DOXYFILE["CMake_doxyfile.cmake"]
        REPLACE_FUNC["replace_aliases()"]
        CONFIGURE["configure_file()"]
    end
    
    subgraph "Final Configuration"
        FINAL_DOXYFILE["Doxyfile"]
        PROJECT_NAME["PROJECT_NAME = Dr. Memory"]
        INPUT_PATHS["INPUT paths"]
        OUTPUT_DIR["OUTPUT_DIRECTORY"]
    end
    
    TOOL_VER --> CMAKE_DOXYFILE
    FRONT_END --> CMAKE_DOXYFILE
    PLATFORM --> CMAKE_DOXYFILE
    ENABLED_SEC --> CMAKE_DOXYFILE
    
    CMAKE_DOXYFILE --> REPLACE_FUNC
    CMAKE_DOXYFILE --> CONFIGURE
    
    REPLACE_FUNC --> FINAL_DOXYFILE
    CONFIGURE --> FINAL_DOXYFILE
    
    FINAL_DOXYFILE --> PROJECT_NAME
    FINAL_DOXYFILE --> INPUT_PATHS
    FINAL_DOXYFILE --> OUTPUT_DIR
```

**Sources:** [docs/CMake_doxyfile.cmake:102-130](), [docs/Doxyfile.in:47-49](), [docs/Doxyfile.in:135-176]()

### Key Configuration Parameters

| Parameter | Purpose | Configuration |
|-----------|---------|---------------|
| `ALIASES` | Tool-specific text substitution | `TOOL_VERSION=X.Y.Z FRONT_END=drmemory` |
| `ENABLED_SECTIONS` | Conditional documentation sections | `SCOPE_IS_PUBLIC_* TYPE_IS_BOOL_bool` |
| `INPUT` | Documentation source files | `main.dox using.dox options-docs.dox` |
| `PROJECT_NAME` | Generated documentation title | Dynamically set via `toolname_cap_spc` |

**Sources:** [docs/Doxyfile.in:47-49](), [docs/Doxyfile.in:81-86](), [docs/Doxyfile.in:107-108]()

## CMake Build System for Documentation

### Documentation Target Generation

The `generate_html()` macro in `CMakeLists.txt` creates documentation build targets with dependency tracking and custom processing steps.

```mermaid
flowchart TD
    subgraph "Macro Parameters"
        NAME["name: htmldocs/embed_docs"]
        DEST_DIR["dest_dir: build directory"]
        EMBEDDABLE["embeddable: ON/OFF"]
    end
    
    subgraph "Build Steps"
        OPTIONS_CMD["add_custom_command<br/>options-docs.dox.in generation"]
        DOXYFILE_CMD["add_custom_command<br/>Doxyfile generation"]
        HTML_CMD["add_custom_command<br/>HTML generation"]
    end
    
    subgraph "Dependencies"
        DOX_FILES["dox_files: *.dox"]
        HEADERS_DEP["headers: API headers"]
        OPTIONS_DEP["options-docs.c"]
        CMAKE_SCRIPTS["CMake_*.cmake scripts"]
    end
    
    subgraph "Outputs"
        OPTIONS_OUT["options-docs.dox.in"]
        DOXYFILE_OUT["Doxyfile"]
        HTML_OUT["html/index.html"]
        TARGET["Custom Target"]
    end
    
    NAME --> OPTIONS_CMD
    DEST_DIR --> OPTIONS_CMD
    EMBEDDABLE --> OPTIONS_CMD
    
    OPTIONS_DEP --> OPTIONS_CMD
    DOX_FILES --> DOXYFILE_CMD
    HEADERS_DEP --> DOXYFILE_CMD
    CMAKE_SCRIPTS --> DOXYFILE_CMD
    
    OPTIONS_CMD --> OPTIONS_OUT
    DOXYFILE_CMD --> DOXYFILE_OUT
    HTML_CMD --> HTML_OUT
    
    OPTIONS_OUT --> DOXYFILE_CMD
    DOXYFILE_OUT --> HTML_CMD
    HTML_OUT --> TARGET
```

**Sources:** [docs/CMakeLists.txt:83-179](), [docs/CMakeLists.txt:86-94](), [docs/CMakeLists.txt:96-130]()

### Build Target Configuration

The system creates two main documentation targets:

- **`htmldocs`**: Standalone HTML documentation with navigation tree
- **`embed_docs`**: Stripped-down version for web embedding

**Sources:** [docs/CMakeLists.txt:181-190](), [docs/CMakeLists.txt:203-208]()

## Framework Documentation Structure

### DRMF Extension Documentation

The Dr. Memory Framework documentation is organized into modular extension-specific documentation files, each following a consistent structure.

```mermaid
flowchart TD
    subgraph "Core Framework"
        DRMF_DOX["framework/drmf.dox<br/>Framework Overview"]
        PUBLIC_H["framework/public.h<br/>Common API Types"]
    end
    
    subgraph "Extension Documentation"
        DRSYSCALL_DOX["drsyscall/drsyscall.dox<br/>System Call Monitoring"]
        UMBRA_DOX["umbra/umbra.dox<br/>Shadow Memory"]
        DRSYMCACHE_DOX["drsymcache/drsymcache.dox<br/>Symbol Caching"]
        DRFUZZ_DOX["drfuzz/drfuzz.dox<br/>Fuzzing Framework"]
    end
    
    subgraph "Generated Content"
        OPTIONS_DOCS["options-docs.dox<br/>Generated from options-docs.c"]
        API_HEADERS["Extension Headers<br/>drsyscall.h, umbra.h, etc."]
    end
    
    DRMF_DOX --> DRSYSCALL_DOX
    DRMF_DOX --> UMBRA_DOX
    DRMF_DOX --> DRSYMCACHE_DOX
    DRMF_DOX --> DRFUZZ_DOX
    
    PUBLIC_H --> API_HEADERS
    OPTIONS_DOCS --> DRMF_DOX
```

**Sources:** [framework/drmf.dox:36-102](), [docs/CMakeLists.txt:60-66](), [docs/CMake_doxyfile.cmake:210-226]()

### Documentation Page Structure

Each extension follows a standard documentation pattern:

| Section | Purpose | Example |
|---------|---------|---------|
| `\page` directive | Top-level page definition | `\page page_drsyscall Dr. Syscall` |
| Setup section | CMake integration instructions | `find_package(DrMemoryFramework)` |
| API section | Technical API documentation | Event replacement, key features |
| Implementation details | Platform-specific information | System call number handling |

**Sources:** [drsyscall/drsyscall.dox:36-137](), [umbra/umbra.dox:36-106]()

## Development Workflows

### Adding New Extension Documentation

To add documentation for a new DRMF extension:

1. **Create documentation file**: `extension/extension.dox` with standard structure
2. **Update CMake configuration**: Add to `docs/CMakeLists.txt` headers list [docs/CMakeLists.txt:60-66]()
3. **Update Doxygen input**: Add to `docs/CMake_doxyfile.cmake` srclist [docs/CMake_doxyfile.cmake:210-226]()
4. **Update framework page**: Link from `framework/drmf.dox` [framework/drmf.dox:43-54]()

### Documentation Generation Commands

```bash
# Generate standalone documentation
cmake --build . --target htmldocs

# Generate embeddable documentation  
cmake --build . --target embed_docs

# Clean documentation outputs
cmake --build . --target clean
```

### Version and Alias Management

The documentation system uses version-aware alias replacement for tool-specific content:

- **Version substitution**: `TOOL_VERSION=X.Y.Z` → actual version number
- **Tool name replacement**: `drmemory` → `${toolname}` for other tools
- **Platform-specific content**: `PLATFORM=Linux` → Windows/MacOS as needed

**Sources:** [docs/CMake_doxyfile.cmake:155-176](), [docs/CMake_doxyfile.cmake:102-130]()

### Framework API Versioning

The DRMF uses a compatibility-based versioning system defined in `framework/public.h`:

```c
#define DRMF_VERSION_COMPAT ${DRMF_VERSION_COMPAT}
#define DRMF_VERSION_CUR ${DRMF_VERSION_CUR}
```

**Sources:** [framework/public.h:53-57]()

This enables extension compatibility checking and ensures proper API evolution across Dr. Memory releases.