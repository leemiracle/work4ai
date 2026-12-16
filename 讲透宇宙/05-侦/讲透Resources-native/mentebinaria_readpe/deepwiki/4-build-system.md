<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [doc/manual/en_us/pev.docbook](doc/manual/en_us/pev.docbook)
- [include/common.h](include/common.h)
- [lib/libpe/Makefile](lib/libpe/Makefile)
- [pev.spec](pev.spec)
- [src/Makefile](src/Makefile)
- [src/plugins/Makefile](src/plugins/Makefile)
- [src/windows/Makefile](src/windows/Makefile)

</details>



## Purpose and Scope

This document describes the hierarchical Makefile-based build system used to compile the readpe PE analysis toolkit across multiple platforms. The build system handles compilation of the core `libpe` library, command-line analysis tools, output format plugins, and platform-specific configurations. For information about the plugin architecture and loading mechanisms, see [Plugin System](#5). For details about cross-platform compatibility features, see [Cross-Platform Support](#4.2).

## Build Architecture Overview

The build system follows a hierarchical structure with the top-level `Makefile` coordinating builds of the library, tools, and plugins:

```mermaid
graph TD
    subgraph "Top Level"
        TopMakefile["Makefile"] --> LibPE["lib/libpe/Makefile"]
        TopMakefile --> SrcMakefile["src/Makefile"]
    end
    
    subgraph "Library Build"
        LibPE --> LibPETargets["libpe.so/dylib/dll"]
        LibPETargets --> LibPEObjs["libpe object files"]
        LibPEObjs --> LibPESrcs["lib/libpe/*.c, lib/libpe/libfuzzy/*.c"]
    end
    
    subgraph "Tools Build"
        SrcMakefile --> ToolTargets["readpe, pehash, pescan, etc."]
        SrcMakefile --> PluginMakefile["src/plugins/Makefile"]
        SrcMakefile --> WindowsMakefile["src/windows/Makefile"]
        
        ToolTargets --> CommonDeps["pev_COMMON_DEPS"]
        CommonDeps --> ConfigObj["config.o"]
        CommonDeps --> PluginsObj["plugins.o"]
        CommonDeps --> OutputObj["output.o"]
        CommonDeps --> MallocObj["malloc_s.o"]
        CommonDeps --> StrlcatObj["compat/strlcat.o"]
    end
    
    subgraph "Plugin Build"
        PluginMakefile --> PluginTargets["csv_plugin, html_plugin, etc."]
        PluginTargets --> PluginObjs["plugin object files"]
    end
    
    subgraph "Platform Detection"
        PlatformOS["PLATFORM_OS := $(shell uname | cut -d_ -f1)"]
        PlatformOS --> LinuxConfig["Linux: .so libraries"]
        PlatformOS --> DarwinConfig["Darwin: .dylib libraries"] 
        PlatformOS --> CygwinConfig["CYGWIN: .dll libraries"]
        PlatformOS --> BSDConfig["*BSD: .so libraries"]
    end
```

Sources: [Makefile:1-28](), [src/Makefile:1-181](), [lib/libpe/Makefile:1-170](), [src/plugins/Makefile:1-102]()

## Top-Level Build Coordination

The root `Makefile` implements a simple delegation pattern that ensures proper build order by building the library first, then the tools:

### Build Sequence

| Build Phase | Target | Implementation |
|-------------|--------|----------------|
| 1. Library | `lib/libpe` | Builds `libpe.so`/`libpe.dylib`/`libpe.dll` |
| 2. Tools | `src` | Builds all command-line tools |
| 3. Plugins | `src/plugins` | Builds output format plugins |
| 4. Windows Tools | `src/windows` | Builds Windows-specific utilities |

### Special Packaging Target

The `zip` target creates Windows distribution packages:

```mermaid
graph LR
    ZipTarget["make zip"] --> WindowsBuild["src/windows build"]
    WindowsBuild --> CreateZipDir["mkdir $(ZIPDIR)"]
    CreateZipDir --> CopyPlugins["copy plugins/*.dll"]
    CopyPlugins --> CopyLibPE["copy libpe.dll"]
    CopyLibPE --> CopyCygwin["copy cygwin1.dll, cygcrypto-3.dll"]
    CopyCygwin --> CopyExes["copy *.exe"]
    CopyExes --> CreateZip["zip -r $(ZIPFILE)"]
```

Sources: [Makefile:7-28]()

## Platform Detection and Configuration

The build system uses runtime platform detection to configure compiler and linker options appropriately:

### Platform Variables

The platform detection mechanism uses shell commands to determine the target environment:

- **PLATFORM_OS**: Extracted via `uname | cut -d_ -f1` [src/Makefile:4]()
- **Supported Platforms**: Linux, Darwin, CYGWIN, NetBSD, FreeBSD, OpenBSD, GNU, GNU/kFreeBSD [lib/libpe/Makefile:95-114]()

### Compiler Configuration

| Variable | Purpose | Example Values |
|----------|---------|---------------|
| `CC` | C compiler | `gcc` (default) |
| `CFLAGS` | Compilation flags | `-O2 -ffast-math -W -Wall -Wextra -std=c99` |
| `LDFLAGS` | Linker flags | `-L$(LIBPE) -lpe -lcrypto -lssl -ldl -lm` |
| `CPPFLAGS` | Preprocessor flags | `-D_GNU_SOURCE -DSHAREDIR="..."` |

### Platform-Specific Adaptations

```mermaid
graph TD
    PlatformCheck{"PLATFORM_OS"} --> Darwin["Darwin (macOS)"]
    PlatformCheck --> Linux["Linux"]
    PlatformCheck --> Cygwin["CYGWIN"]
    PlatformCheck --> BSD["*BSD variants"]
    
    Darwin --> DarwinStrip["STRIP = strip -x"]
    Darwin --> DarwinWarn["CFLAGS += -Wno-deprecated-declarations"]
    Darwin --> DarwinLib["libpe.dylib with install_name"]
    
    Linux --> LinuxStrip["STRIP = strip --strip-unneeded"]
    Linux --> LinuxLib["libpe.so with soname"]
    
    Cygwin --> CygwinDefs["CPPFLAGS += -D_XOPEN_SOURCE=600"]
    Cygwin --> CygwinLib["libpe.dll"]
    
    BSD --> BSDLib["libpe.so with soname"]
```

Sources: [src/Makefile:47-71](), [lib/libpe/Makefile:43-114]()

## Build Target Dependencies

The build system defines explicit dependencies between tools, common objects, and external libraries:

### Tool Build Dependencies

```mermaid
graph TD
    subgraph "Tool Executables"
        readpe["readpe"]
        pehash["pehash"] 
        pescan["pescan"]
        pesec["pesec"]
        pedis["pedis"]
        pestr["pestr"]
        peres["peres"]
        pepack["pepack"]
        rva2ofs["rva2ofs"]
        ofs2rva["ofs2rva"]
        peldd["peldd"]
    end
    
    subgraph "Common Dependencies (pev_COMMON_DEPS)"
        config_o["config.o"]
        dylib_o["dylib.o"]
        malloc_s_o["malloc_s.o"]
        plugins_o["plugins.o"]
        output_plugin_o["output_plugin.o"]
        output_o["output.o"]
        pev_api_o["pev_api.o"]
        strlcat_o["compat/strlcat.o"]
    end
    
    subgraph "External Libraries"
        libpe["libpe (L$(LIBPE) -lpe)"]
        openssl["OpenSSL (-lcrypto -lssl)"]
        libudis86["libudis86 (embedded)"]
        systemlibs["-ldl -lm"]
    end
    
    readpe --> config_o
    readpe --> plugins_o
    readpe --> output_o
    readpe --> libpe
    
    pehash --> config_o
    pehash --> openssl
    pehash --> libpe
    
    pesec --> openssl
    pesec --> libpe
    
    pedis --> libudis86
    pedis --> libpe
    
    pescan --> systemlibs
    pescan --> libpe
    
    config_o --> libpe
    plugins_o --> libpe
    output_o --> libpe
```

### Special Build Requirements

| Tool | Additional Dependencies | Notes |
|------|------------------------|-------|
| `pedis` | `libudis86`, `-DHAVE_STRING_H` | Embeds disassembler source |
| `pesec` | `-lcrypto` | Extra OpenSSL crypto functions |
| `pescan` | `-lm` | Math library for calculations |

Sources: [src/Makefile:87-142]()

## Directory Structure and Installation

The build system follows GNU Makefile conventions for installation directories:

### Directory Variables

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `prefix` | `/usr/local` | Installation prefix |
| `bindir` | `$(prefix)/bin` | Executable programs |
| `libdir` | `$(prefix)/lib` | Libraries |
| `pluginsdir` | `$(libdir)/pev/plugins` | Output format plugins |
| `mandir` | `$(prefix)/share/man` | Manual pages |
| `docdir` | `$(prefix)/share/doc/pev` | Documentation |

### Installation Process

```mermaid
graph TD
    InstallTarget["make install"] --> InstallDirs["installdirs"]
    InstallDirs --> InstallProgs["Install executables to bindir"]
    InstallProgs --> InstallMans["Compress and install man pages"]
    InstallMans --> InstallData["Install userdb.txt to SHAREDIR"]
    InstallData --> InstallPlugins["Install plugins to pluginsdir"]
    
    InstallLibPE["libpe install"] --> LibInstall["Install versioned library"]
    LibInstall --> LibSymlinks["Create symlinks (.so/.dylib)"]
    
    subgraph "Platform-Specific Library Installation"
        LinuxInst["Linux: libpe.so.VERSION + symlinks"]
        DarwinInst["Darwin: libpe.VERSION.dylib + symlinks"] 
        CygwinInst["CYGWIN: libpe.dll (TODO)"]
    end
```

Sources: [src/Makefile:149-175](), [lib/libpe/Makefile:120-162]()

---

