<!-- source: DeepWiki mcp.deepwiki.com · repo tobefuturer/restore-symbol · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [source/main.m](source/main.m)

</details>



This guide covers the essential steps to build, configure, and use the restore-symbol tool for iOS reverse engineering. The restore-symbol tool restores stripped symbol tables in iOS Mach-O binaries, enabling symbolic debugging and analysis of iOS applications.

For detailed build system information, see [Building the Project](#2.1). For comprehensive command-line reference, see [Command Line Usage](#2.2). For information about the core symbol restoration engine, see [Core Symbol Restoration Engine](#3).

## Prerequisites

Before using restore-symbol, ensure you have the following:

| Requirement | Purpose |
|-------------|---------|
| macOS development environment | Building and running the tool |
| Xcode command line tools | Compilation and code signing |
| Git with recursive submodule support | Downloading dependencies |
| iOS Developer Certificate | Code signing modified binaries |
| iOS device or simulator | Testing restored binaries |

Optional tools for advanced usage:
- IDA Pro (for block symbol extraction)
- ios-deploy (for device deployment)
- lldb (for symbolic debugging)

Sources: [README.md:13-46]()

## Quick Start Workflow

The typical restore-symbol workflow follows these steps:

### Basic Symbol Restoration Workflow
```mermaid
flowchart TD
    A["Clone repository with submodules"] --> B["Build restore-symbol tool"]
    B --> C["Run restore-symbol on Mach-O binary"]
    C --> D["Copy modified binary to app bundle"]
    D --> E["Re-sign app bundle with codesign"]
    E --> F["Install app to iOS device"]
    F --> G["Debug with lldb using symbolic breakpoints"]
    
    C --> H["Optional: Include JSON symbols from IDA Pro"]
    H --> D
```

### Step-by-Step Instructions

1. **Clone and Build**
   ```bash
   git clone --recursive https://github.com/tobefuturer/restore-symbol.git
   cd restore-symbol && make
   ```

2. **Basic Symbol Restoration**
   ```bash
   ./restore-symbol /path/to/original_binary -o /path/to/binary_with_symbols
   ```

3. **Replace Binary in App Bundle**
   ```bash
   # Copy the restored binary to the app bundle
   cp /path/to/binary_with_symbols /path/to/app.app/original_binary_name
   ```

4. **Re-sign the App Bundle**
   ```bash
   codesign -f -s "iPhone Developer: XXXXXXX" --signing-time none --entitlement ./app.app.xcent ./app.app
   ```

5. **Deploy and Debug**
   ```bash
   # Install to device
   ios-deploy -d -b app.app
   
   # Set symbolic breakpoints in lldb
   (lldb) b -[ClassName methodName]
   ```

Sources: [README.md:11-47]()

## Command Line Interface

The `restore-symbol` tool provides several options for different restoration scenarios:

### Command Line Options Mapping
```mermaid
flowchart LR
    CLI["restore-symbol CLI"] --> Required["Required Arguments"]
    CLI --> Optional["Optional Flags"]
    
    Required --> InputFile["-o output_file"]
    Required --> MachOFile["mach_o_input_file"]
    
    Optional --> JSON["-j json_symbol_file"]
    Optional --> DisableOC["--disable-oc-detect"]
    Optional --> ReplaceRestrict["--replace-restrict"]
    Optional --> Version["--version"]
    
    JSON --> JSONProcessor["RSSymbol JSON parsing"]
    DisableOC --> OCToggle["oc_detect_enable = false"]
    ReplaceRestrict --> RestrictBypass["replace_restrict = true"]
    
    InputFile --> RestoreEngine["restore_symbol() function"]
    MachOFile --> RestoreEngine
    JSONProcessor --> RestoreEngine
    OCToggle --> RestoreEngine
    RestrictBypass --> RestoreEngine
```

### Core Command Structure

The basic command syntax is:
```bash
restore-symbol -o <output-file> [-j <json-symbol-file>] <mach-o-file>
```

### Key Options

| Option | Purpose | Code Reference |
|--------|---------|----------------|
| `-o <output-file>` | Specify output path for modified binary | [main.m:94-96]() |
| `-j <json-symbol-file>` | Include additional symbols from JSON | [main.m:97-99]() |
| `--disable-oc-detect` | Skip automatic Objective-C method detection | [main.m:105-107]() |
| `--replace-restrict` | Bypass dylib injection protection | [main.m:109-111]() |

### JSON Symbol File Format

When using the `-j` option, the JSON file must follow this structure:
```json
[
  {
    "name": "main",
    "address": "0xXXXXXX"
  },
  {
    "name": "-[ClassName methodName]",
    "address": "0xXXXXXX"
  }
]
```

Sources: [main.m:32-52](), [main.m:67-129](), [README.md:67-92]()

## Integration with Reverse Engineering Workflow

### Symbol Source Integration
```mermaid
flowchart TB
    subgraph "Symbol Sources"
        AutoOC["Automatic OC Detection<br/>RSScanMethodVisitor"]
        IDABlocks["IDA Pro Block Analysis<br/>ida_search_block.py"]
        CustomJSON["Custom JSON Symbols<br/>Manual analysis"]
    end
    
    subgraph "restore-symbol Core"
        CLI["main.m CLI parser"]
        Engine["restore_symbol() function"]
        Collector["RSSymbolCollector"]
    end
    
    subgraph "Output Integration"
        ModifiedBinary["Modified Mach-O"]
        CodeSign["codesign re-signing"]
        Deploy["ios-deploy installation"]
        LLDB["lldb symbolic debugging"]
    end
    
    AutoOC --> Collector
    IDABlocks --> CustomJSON
    CustomJSON --> CLI
    CLI --> Engine
    Collector --> Engine
    Engine --> ModifiedBinary
    ModifiedBinary --> CodeSign
    CodeSign --> Deploy
    Deploy --> LLDB
```

### Advanced Usage Scenarios

1. **Objective-C Method Only Restoration**
   - Uses automatic detection via class-dump integration
   - No additional JSON file required
   - Suitable for most iOS apps with Objective-C code

2. **Block Symbol Restoration**
   - Requires IDA Pro analysis using `ida_search_block.py`
   - Generates JSON file with block symbols
   - Combined with automatic OC detection by default

3. **Custom Symbol Injection**
   - Manual creation of JSON symbol files
   - Useful for C functions, custom symbols
   - Can be combined with `--disable-oc-detect` for precise control

4. **Dylib Injection Bypass**
   - Uses `--replace-restrict` flag
   - Modifies `LC_SEGMENT(__RESTRICT,__restrict)` segments
   - Enables runtime injection for dynamic analysis

Sources: [README.md:49-65](), [main.m:56]()

## Next Steps

After completing the basic workflow:

1. **Advanced Building**: Learn about the makefile build system and Xcode integration in [Building the Project](#2.1)
2. **Command Reference**: Explore all command-line options in [Command Line Usage](#2.2)  
3. **Symbol Processing**: Understand how symbols are collected and processed in [Symbol Processing System](#4)
4. **External Tools**: Set up IDA Pro integration for block detection in [External Tool Integration](#5)

Sources: [README.md:1-93](), [main.m:1-129]()

---

