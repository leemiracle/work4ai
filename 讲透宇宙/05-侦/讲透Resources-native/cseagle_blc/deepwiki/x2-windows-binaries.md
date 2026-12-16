<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · extra page Windows Binaries · fetched 2026-11-16 -->

# Windows Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/win/ida70/blc.dll](bins/win/ida70/blc.dll)
- [bins/win/ida73/blc.dll](bins/win/ida73/blc.dll)
- [bins/win/ida73/blc64.dll](bins/win/ida73/blc64.dll)
- [bins/win/ida75/blc.dll](bins/win/ida75/blc.dll)
- [bins/win/ida75/blc64.dll](bins/win/ida75/blc64.dll)
- [bins/win/ida82/blc.dll](bins/win/ida82/blc.dll)
- [bins/win/ida82/blc64.dll](bins/win/ida82/blc64.dll)

</details>



This document covers the pre-compiled Windows DLL files for the IDA Pro plugin that integrates Ghidra's decompiler. These binaries provide the compiled plugin implementation for different versions of IDA Pro on Windows platforms.

For information about building these binaries from source, see [Building from Source](#4.1). For macOS and Linux binaries, see [macOS Binaries](#4.2.2) and [Linux Binaries](#4.2.3) respectively.

## Binary Distribution Structure

The Windows binaries are organized in a hierarchical directory structure under `bins/win/`, with separate subdirectories for each supported IDA Pro version:

```mermaid
graph TD
    ROOT["bins/win/"] --> IDA73["ida73/"]
    ROOT --> IDA75["ida75/"]
    ROOT --> IDA82["ida82/"]
    
    IDA73 --> BLC73_32["blc.dll"]
    
    IDA75 --> BLC75_32["blc.dll"]
    IDA75 --> BLC75_64["blc64.dll"]
    
    IDA82 --> BLC82_32["blc.dll"]
    IDA82 --> BLC82_64["blc64.dll"]
    
    BLC73_32 --> ARCH32_73["32-bit IDA 7.3"]
    BLC75_32 --> ARCH32_75["32-bit IDA 7.5"]
    BLC75_64 --> ARCH64_75["64-bit IDA 7.5"]
    BLC82_32 --> ARCH32_82["32-bit IDA 8.2"]
    BLC82_64 --> ARCH64_82["64-bit IDA 8.2"]
```

**Sources:** [bins/win/ida73/blc.dll](), [bins/win/ida75/blc.dll](), [bins/win/ida75/blc64.dll](), [bins/win/ida82/blc.dll](), [bins/win/ida82/blc64.dll]()

## Architecture and Version Support

The Windows distribution provides binaries for multiple IDA Pro versions with both 32-bit and 64-bit architecture support:

| IDA Version | 32-bit Support | 64-bit Support | Binary Files |
|-------------|----------------|----------------|--------------|
| IDA 7.3     | ✓              | ✗              | `blc.dll` |
| IDA 7.5     | ✓              | ✓              | `blc.dll`, `blc64.dll` |
| IDA 8.2     | ✓              | ✓              | `blc.dll`, `blc64.dll` |

### Binary Naming Convention

The plugin binaries follow a consistent naming pattern:
- `blc.dll` - 32-bit version of the plugin
- `blc64.dll` - 64-bit version of the plugin

**Sources:** [bins/win/ida75/blc.dll](), [bins/win/ida75/blc64.dll](), [bins/win/ida82/blc.dll](), [bins/win/ida82/blc64.dll]()

## Plugin Integration Architecture

The Windows binaries implement the IDA Pro plugin interface and integrate with the Ghidra decompilation engine:

```mermaid
graph TB
    subgraph "IDA Pro Process"
        IDA_CORE["IDA Pro Core"]
        PLUGIN_API["Plugin API"]
    end
    
    subgraph "blc.dll / blc64.dll"
        BLC_INIT["blc_init"]
        BLC_HOOK["blc_hook"]
        DECOMP_AT["decompile_at"]
        GHIDRA_INIT["ghidra_init"]
        DO_DECOMP["do_decompile"]
    end
    
    subgraph "Ghidra Engine"
        SLEIGH["SLEIGH Processor"]
        ACTION_SYS["Action System"]
        XML_PROC["XML Processing"]
    end
    
    IDA_CORE --> PLUGIN_API
    PLUGIN_API --> BLC_INIT
    BLC_INIT --> BLC_HOOK
    BLC_HOOK --> DECOMP_AT
    DECOMP_AT --> GHIDRA_INIT
    GHIDRA_INIT --> DO_DECOMP
    DO_DECOMP --> SLEIGH
    DO_DECOMP --> ACTION_SYS
    DO_DECOMP --> XML_PROC
```

**Sources:** [bins/win/ida75/blc.dll](), [bins/win/ida75/blc64.dll]()

## Binary Characteristics

### File Sizes and Compilation Details

The compiled binaries contain the complete plugin implementation including:
- IDA Pro plugin interface code
- Ghidra decompilation engine integration
- SLEIGH processor specifications
- XML processing capabilities
- Action system implementation

### DLL Dependencies

The Windows DLLs require:
- IDA Pro SDK libraries (linked during compilation)
- Ghidra decompilation libraries
- Standard Windows system libraries
- Visual C++ runtime components

**Sources:** [bins/win/ida75/blc.dll:1-10](), [bins/win/ida82/blc64.dll:1-10]()

## Installation and Deployment

### Target Installation Locations

The compiled DLLs are designed to be deployed to IDA Pro's plugin directory:
- Default: `%IDADIR%\plugins\`
- User plugins: `%APPDATA%\Hex-Rays\IDA Pro\plugins\`

### Runtime Requirements

For successful operation, the Windows binaries require:
1. Compatible IDA Pro installation
2. Ghidra installation with `GHIDRA_DIR` environment variable set
3. Compiled SLEIGH files (`.sla` specifications)
4. Appropriate architecture match (32-bit vs 64-bit)

### Version Compatibility Matrix

```mermaid
graph LR
    subgraph "Development Timeline"
        V73["IDA 7.3<br/>Legacy Support"]
        V75["IDA 7.5<br/>Full Support"]
        V82["IDA 8.2<br/>Latest Support"]
    end
    
    subgraph "Binary Availability"
        B73["32-bit only"]
        B75["32-bit + 64-bit"]
        B82["32-bit + 64-bit"]
    end
    
    V73 --> B73
    V75 --> B75
    V82 --> B82
```

**Sources:** [bins/win/ida73/](), [bins/win/ida75/](), [bins/win/ida82/]()

The Windows binary distribution provides comprehensive coverage for IDA Pro users on Windows platforms, supporting both legacy and current IDA Pro versions with appropriate architecture variants for each supported release.

---

