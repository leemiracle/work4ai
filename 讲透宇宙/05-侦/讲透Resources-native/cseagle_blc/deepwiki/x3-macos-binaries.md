<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · extra page macOS Binaries · fetched 2026-11-16 -->

# macOS Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/linux/ida75/blc.so](bins/linux/ida75/blc.so)
- [bins/linux/ida75/blc64.so](bins/linux/ida75/blc64.so)
- [bins/mac/ida70/blc.dylib](bins/mac/ida70/blc.dylib)
- [bins/mac/ida71/blc.dylib](bins/mac/ida71/blc.dylib)
- [bins/mac/ida75/blc.dylib](bins/mac/ida75/blc.dylib)
- [bins/mac/ida75/blc64.dylib](bins/mac/ida75/blc64.dylib)

</details>



This page documents the pre-compiled macOS dynamic library binaries for the blc plugin. These `.dylib` files provide ready-to-use plugin binaries for different versions of IDA Pro on macOS systems, eliminating the need to build from source code.

For information about building from source on macOS, see [Building from Source](#4.1). For Windows and Linux binaries, see [Windows Binaries](#4.2.1) and [Linux Binaries](#4.2.3).

## Distribution Structure

The macOS binaries are organized in a hierarchical directory structure under `bins/mac/`, with separate subdirectories for each supported IDA Pro version.

**Directory Structure**
```mermaid
graph TD
    A["bins/mac/"] --> B["ida70/"]
    A --> C["ida71/"]
    A --> D["ida75/"]
    
    B --> E["blc.dylib"]
    C --> F["blc.dylib"]
    D --> G["blc.dylib"]
    D --> H["blc64.dylib"]
    
    E --> I["32-bit IDA 7.0"]
    F --> J["32-bit IDA 7.1"]
    G --> K["32-bit IDA 7.5"]
    H --> L["64-bit IDA 7.5"]
```

Sources: [bins/mac/ida70/blc.dylib](), [bins/mac/ida71/blc.dylib](), [bins/mac/ida75/blc.dylib](), [bins/mac/ida75/blc64.dylib]()

## Supported IDA Pro Versions

The macOS binary distribution currently supports the following IDA Pro versions:

| IDA Version | 32-bit Binary | 64-bit Binary | File Path |
|-------------|---------------|---------------|-----------|
| IDA Pro 7.0 | ✓ | ✗ | `bins/mac/ida70/blc.dylib` |
| IDA Pro 7.1 | ✓ | ✗ | `bins/mac/ida71/blc.dylib` |
| IDA Pro 7.5 | ✓ | ✓ | `bins/mac/ida75/blc.dylib`, `bins/mac/ida75/blc64.dylib` |

**IDA Version Compatibility Matrix**
```mermaid
graph LR
    subgraph "IDA Pro Versions"
        V70["IDA 7.0"]
        V71["IDA 7.1"] 
        V75["IDA 7.5"]
    end
    
    subgraph "Architecture Support"
        A32["32-bit (blc.dylib)"]
        A64["64-bit (blc64.dylib)"]
    end
    
    V70 --> A32
    V71 --> A32
    V75 --> A32
    V75 --> A64
```

Sources: [bins/mac/ida70/blc.dylib](), [bins/mac/ida71/blc.dylib](), [bins/mac/ida75/blc.dylib](), [bins/mac/ida75/blc64.dylib]()

## Binary Architecture Details

The macOS binaries are Mach-O (Mach Object) dynamic libraries with specific architectural characteristics:

### 32-bit Binaries (`blc.dylib`)
- **Format**: Mach-O dynamic library
- **Architecture**: x86 (32-bit Intel)
- **File Extension**: `.dylib`
- **Target**: IDA Pro 32-bit installations

### 64-bit Binaries (`blc64.dylib`)
- **Format**: Mach-O dynamic library  
- **Architecture**: x86_64 (64-bit Intel)
- **File Extension**: `.dylib`
- **Target**: IDA Pro 64-bit installations

**Binary Loading Dependencies**
```mermaid
graph TD
    A["blc.dylib / blc64.dylib"] --> B["@executable_path/libida.dylib"]
    A --> C["/usr/lib/libc++.1.dylib"]
    A --> D["/usr/lib/libSystem.B.dylib"]
    
    B --> E["IDA Pro Core Library"]
    C --> F["C++ Standard Library"]
    D --> G["macOS System Library"]
```

Sources: [bins/mac/ida70/blc.dylib:7](), [bins/mac/ida71/blc.dylib:7](), [bins/mac/ida75/blc64.dylib:6]()

## Installation Process

The installation process involves copying the appropriate binary to IDA Pro's plugins directory and ensuring proper dependencies are available.

**Installation Flow**
```mermaid
flowchart TD
    A["Select IDA Version"] --> B{"Architecture?"}
    B -->|"32-bit"| C["Use blc.dylib"]
    B -->|"64-bit"| D["Use blc64.dylib"]
    
    C --> E["Copy to IDA plugins directory"]
    D --> E
    
    E --> F["Verify libida.dylib dependency"]
    F --> G["Set GHIDRA_DIR environment variable"]
    G --> H["Plugin ready for use"]
    
    subgraph "File Locations"
        I["bins/mac/idaXX/blc.dylib"]
        J["$IDA_INSTALL/plugins/"]
    end
    
    I --> E
    E --> J
```

### Installation Steps

1. **Identify IDA Pro version and architecture**
   - Check IDA Pro installation (32-bit or 64-bit)
   - Note the version number (7.0, 7.1, 7.5, etc.)

2. **Select appropriate binary**
   - For 32-bit IDA: Use `blc.dylib` from the corresponding version directory
   - For 64-bit IDA: Use `blc64.dylib` (available for IDA 7.5+)

3. **Copy to plugins directory**
   ```bash
   cp bins/mac/ida75/blc64.dylib $IDA_INSTALL/plugins/
   ```

4. **Configure environment**
   - Set `GHIDRA_DIR` environment variable to Ghidra installation path
   - Ensure compiled SLEIGH files are available

Sources: [bins/mac/ida70/blc.dylib](), [bins/mac/ida71/blc.dylib](), [bins/mac/ida75/blc.dylib](), [bins/mac/ida75/blc64.dylib]()

## Binary Validation

Each macOS binary contains standard Mach-O sections and linking information that can be verified:

### Key Mach-O Sections
- `__TEXT` segment: Executable code and read-only data
- `__DATA` segment: Initialized global variables
- `__LINKEDIT` segment: Linking and debugging information

### Dependency Verification
The binaries have specific load commands for required libraries:
- `@executable_path/libida.dylib` - IDA Pro core library (relative path)
- `/usr/lib/libc++.1.dylib` - C++ standard library
- `/usr/lib/libSystem.B.dylib` - macOS system library

**Runtime Dependency Resolution**
```mermaid
graph LR
    A["blc plugin startup"] --> B["Load @executable_path/libida.dylib"]
    B --> C["Resolve IDA Pro APIs"]
    C --> D["Initialize Ghidra interface"]
    D --> E["Plugin ready"]
    
    B --> F{"libida.dylib found?"}
    F -->|"No"| G["Plugin load failure"]
    F -->|"Yes"| C
```

Sources: [bins/mac/ida70/blc.dylib:7](), [bins/mac/ida75/blc64.dylib:6]()

---

