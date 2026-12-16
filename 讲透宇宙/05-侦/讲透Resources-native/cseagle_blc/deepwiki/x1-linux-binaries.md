<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · extra page Linux Binaries · fetched 2026-11-16 -->

# Linux Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/linux/ida70/blc.so](bins/linux/ida70/blc.so)
- [bins/linux/ida71/blc64.so](bins/linux/ida71/blc64.so)
- [bins/linux/ida77/blc.so](bins/linux/ida77/blc.so)
- [bins/linux/ida77/blc64.so](bins/linux/ida77/blc64.so)

</details>



This document covers the Linux shared object files distributed as part of the blc plugin's binary distribution system. These files enable the plugin to run on Linux versions of IDA Pro across different versions and architectures.

For information about Windows DLL files, see [Windows Binaries](#4.2.1). For macOS dylib files, see [macOS Binaries](#4.2.2). For building from source, see [Building from Source](#4.1).

## Binary Distribution Structure

The Linux binaries are organized in a hierarchical directory structure under `bins/linux/` with separate subdirectories for each supported IDA Pro version. Each version directory contains the compiled shared object files for that specific IDA release.

```mermaid
graph TD
    ROOT["bins/linux/"] --> IDA70["ida70/"]
    ROOT --> IDA71["ida71/"] 
    ROOT --> IDA72["ida72/"]
    ROOT --> IDA73["ida73/"]
    ROOT --> IDA75["ida75/"]
    ROOT --> IDA77["ida77/"]
    
    IDA70 --> BLC70["blc.so"]
    IDA70 --> BLC64_70["blc64.so"]
    
    IDA71 --> BLC71["blc.so"] 
    IDA71 --> BLC64_71["blc64.so"]
    
    IDA72 --> BLC72["blc.so"]
    IDA72 --> BLC64_72["blc64.so"]
    
    IDA73 --> BLC73["blc.so"]
    IDA73 --> BLC64_73["blc64.so"]
    
    IDA75 --> BLC75["blc.so"]
    IDA75 --> BLC64_75["blc64.so"]
    
    IDA77 --> BLC77["blc.so"]
    IDA77 --> BLC64_77["blc64.so"]
```

Sources: [bins/linux/ida70/blc.so:1-1](), [bins/linux/ida71/blc64.so:1-1]()

## Architecture Support

Linux binaries are provided in two architectures per IDA Pro version:

| File Name | Architecture | Target |
|-----------|-------------|---------|
| `blc.so` | 32-bit | IDA Pro (32-bit) |
| `blc64.so` | 64-bit | IDA Pro (64-bit) |

Both files are ELF shared objects as indicated by the ELF headers in the binary files. The 64-bit version uses the standard `blc64.so` naming convention to distinguish it from the 32-bit variant.

Sources: [bins/linux/ida70/blc.so:1-3](), [bins/linux/ida71/blc64.so:1-3]()

## Version Coverage

The Linux binary distribution supports the following IDA Pro versions:

- **IDA 7.0** - Early 7.x series support
- **IDA 7.1** - Enhanced 7.x compatibility  
- **IDA 7.2** - Mid-cycle 7.x release
- **IDA 7.3** - Advanced 7.x features
- **IDA 7.5** - Latest stable 7.x
- **IDA 7.7** - Extended 7.x support

This coverage spans the major IDA Pro 7.x release cycle, providing compatibility across different Linux installations and IDA Pro upgrades.

## Build System Integration

The Linux binaries are generated through the build system that compiles the core plugin sources for the Linux platform:

```mermaid
graph LR
    SOURCES["plugin.cc<br/>run.cc<br/>ast.cc"] --> MAKEFILE["Makefile"]
    MAKEFILE --> COMPILER["g++/clang++"]
    COMPILER --> LINKER["ld"]
    LINKER --> SO32["blc.so"]
    LINKER --> SO64["blc64.so"]
    
    IDASDK["IDA SDK"] --> LINKER
    GHIDRA["Ghidra Libraries"] --> LINKER
    
    SO32 --> DIST70["bins/linux/ida70/"]
    SO32 --> DIST71["bins/linux/ida71/"]
    SO32 --> DIST72["bins/linux/ida72/"]
    
    SO64 --> DIST70
    SO64 --> DIST71  
    SO64 --> DIST72
```

Sources: [bins/linux/ida70/blc.so:1-1](), [bins/linux/ida71/blc64.so:1-1]()

## Installation Process

Linux shared objects must be placed in IDA Pro's plugins directory for the specific installation. The installation location varies based on the IDA Pro installation path:

```mermaid
graph TD
    BINARY["blc.so / blc64.so"] --> IDADIR["IDA Pro Installation"]
    IDADIR --> PLUGINS["plugins/"]
    PLUGINS --> INSTALLED["Plugin Active"]
    
    ENV["GHIDRA_DIR"] --> SLEIGH["SLEIGH Files"]
    SLEIGH --> RUNTIME["Runtime Dependencies"]
    RUNTIME --> INSTALLED
```

The shared objects contain all necessary plugin functionality and link against IDA Pro's SDK libraries at runtime. The `GHIDRA_DIR` environment variable must also be configured to point to the Ghidra installation containing the required SLEIGH processor specifications.

Sources: [bins/linux/ida70/blc.so:1-1](), [bins/linux/ida71/blc64.so:1-1]()

## Binary Format Details

Each Linux shared object is an ELF (Executable and Linkable Format) file compiled for the Linux x86/x86_64 architecture. The binaries contain:

- **Plugin Entry Points** - Standard IDA Pro plugin interface functions
- **Ghidra Integration** - Decompilation engine interfaces  
- **Symbol Tables** - For runtime linking with IDA Pro
- **Dynamic Dependencies** - References to required system libraries

The ELF format enables dynamic loading by IDA Pro's plugin system and proper integration with the Linux dynamic linker.

Sources: [bins/linux/ida70/blc.so:1-5](), [bins/linux/ida71/blc64.so:1-5]()

---

