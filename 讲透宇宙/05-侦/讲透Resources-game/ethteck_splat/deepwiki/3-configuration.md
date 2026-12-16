<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 3 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/Configuration.md](docs/Configuration.md)
- [docs/Segments.md](docs/Segments.md)
- [pyproject.toml](pyproject.toml)
- [src/splat/util/options.py](src/splat/util/options.py)

</details>



Configuration is a core part of splat, enabling you to specify how the binary splitting tool processes and analyzes your target binary. This document covers the configuration system, explaining the available options and how they affect splat's behavior.

For information on configuring individual segment types, see [Segment Types](2.2). For creating configuration files, see [Creating Configuration Files](3.2).

## Configuration System Overview

Splat uses YAML files to define all aspects of the splitting process, from basic project information to detailed disassembly settings. The configuration is parsed into a central `SplatOpts` object that controls the tool's behavior.

```mermaid
graph TD
    User["User"] -->|writes| YAMLConfig["YAML Configuration File"]
    YAMLConfig -->|loaded by| ConfigLoader["Configuration Loader\n(util/conf.py)"]
    ConfigLoader -->|parsed by| OptParser["Options Parser\n(util/options.py)"]
    OptParser -->|creates| SplatOpts["SplatOpts Object"]
    SplatOpts -->|configures| SplitProcess["Split Process"]
    
    SplitProcess -->|outputs| Files["Output Files\n(ASM, C, Assets)"]
    SplitProcess -->|generates| Linker["Linker Script"]
```

Sources: [src/splat/util/options.py:10-577]()

## Configuration File Structure

A splat configuration file contains two main sections:

```mermaid
graph LR
    ConfigFile["YAML Configuration"] --> Options["options:"]
    ConfigFile --> Segments["segments:"]
    ConfigFile --> VRAMClasses["vram_classes: (optional)"]
    
    Options --> ProjectSettings["Project settings"]
    Options --> Paths["File paths"]
    Options --> LinkerOptions["Linker options"]
    Options --> DisassemblyOptions["Disassembly options"]
    Options --> PlatformSpecific["Platform-specific options"]
    
    Segments --> SegmentList["List of segment definitions"]
```

Sources: [docs/Configuration.md:1-826](), [src/splat/util/options.py:346-576]()

### The `options` Section

The `options` section contains global settings that affect how splat operates, organized into several categories:

1. **Project configuration** - Basic settings like target platform and compiler
2. **Paths** - Locations for input and output files
3. **Linker script configuration** - Controls how linker scripts are generated
4. **C file options** - Settings for C file generation and analysis
5. **Disassembly options** - Controls how code is disassembled
6. **Platform-specific options** - Settings for particular platforms like N64

### The `segments` Section

The `segments` section defines how the binary should be split into different parts. Each segment has a type, start address, and other properties that control how it's processed.

### The `vram_classes` Section (Optional)

This optional section allows defining common VRAM location definitions that can be applied to multiple segments.

## Configuration Loading Process

When you run splat, it processes your configuration like this:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "splat CLI"
    participant ConfLoader as "util.conf.load()"
    participant Options as "util.options"
    participant SplitModule as "Split Module"
    
    User->>CLI: Run splat with config path
    CLI->>ConfLoader: Load YAML file
    ConfLoader->>ConfLoader: Parse YAML into dict
    ConfLoader->>Options: initialize(config)
    Options->>Options: Parse options into SplatOpts
    Options->>SplitModule: Configure with SplatOpts
    SplitModule->>User: Process binary with configuration
```

Sources: [src/splat/util/options.py:580-600]()

## Common Configuration Options

### Project Configuration

These options define the basic properties of your project:

| Option | Description | Default |
|--------|-------------|---------|
| `base_path` | Base directory for all other paths | `.` (current directory) |
| `target_path` | Path to the binary to split | (required) |
| `platform` | Target platform (`n64`, `psx`, `ps2`, `psp`) | (required) |
| `compiler` | Compiler used (`IDO`, `GCC`, etc.) | `IDO` |
| `endianness` | Binary endianness (`big`, `little`) | Based on platform |
| `section_order` | Default order of sections | `[".text", ".data", ".rodata", ".bss"]` |

Sources: [docs/Configuration.md:3-152](), [src/splat/util/options.py:394-415]()

### Path Configuration

These options control where splat looks for files and where it outputs the results:

| Option | Description | Default |
|--------|-------------|---------|
| `src_path` | Path for C source files | `src` |
| `asm_path` | Path for assembly files | `asm` |
| `asset_path` | Path for extracted assets | `assets` |
| `build_path` | Path for built files | `build` |
| `symbol_addrs_path` | Path to symbol address file(s) | `symbol_addrs.txt` |
| `cache_path` | Path for splat cache | `.splache` |

Sources: [docs/Configuration.md:157-345](), [src/splat/util/options.py:416-446]()

### Linker Script Configuration

These options control how the linker script is generated:

| Option | Description | Default |
|--------|-------------|---------|
| `ld_script_path` | Path for output linker script | `{basename}.ld` |
| `subalign` | Sub-alignment of sections (bytes) | `16` |
| `ld_bss_is_noload` | Whether BSS sections are NOLOAD | `True` |
| `ld_fill_value` | Value for FILL statements | `0` |
| `ld_align_segment_start` | Alignment for segment starts | `null` |

Sources: [docs/Configuration.md:347-581](), [src/splat/util/options.py:447-486]()

### Disassembly Configuration

These options control the disassembly process:

| Option | Description | Default |
|--------|-------------|---------|
| `find_file_boundaries` | Detect and suggest file splits | `True` |
| `migrate_rodata_to_functions` | Move rodata into functions | `True` |
| `disassemble_all` | Disassemble already matched functions | `False` |
| `symbol_name_format` | Format for symbol names | `$VRAM` |
| `asm_function_macro` | Macro for function declarations | Compiler-dependent |

Sources: [docs/Configuration.md:582-773](), [src/splat/util/options.py:493-574]()

## Configuration Object Structure

Internally, the configuration is represented by a `SplatOpts` dataclass. This diagram shows the main categories of options:

```mermaid
classDiagram
    class SplatOpts {
        +verbose: bool
        +modes: List[str]
        
        +base_path: Path
        +target_path: Path
        +platform: str
        +compiler: Compiler
        
        +src_path: Path
        +asm_path: Path
        +asset_path: Path
        
        +ld_script_path: Path
        +subalign: Optional[int]
        
        +create_c_files: bool
        +do_c_func_detection: bool
        
        +find_file_boundaries: bool
        +migrate_rodata_to_functions: bool
        
        +is_mode_active(mode: str)
    }
```

Sources: [src/splat/util/options.py:11-266]()

## Setting Up Your Configuration

### Basic Configuration Example

Here's a minimal configuration for an N64 project:

```yaml
options:
  base_path: .
  target_path: game.z64
  platform: n64
  compiler: IDO
  
  # Paths
  src_path: src
  asm_path: asm
  
  # Linker options
  ld_script_path: game.ld
  
segments:
  - name: header
    type: header
    start: 0x0
    
  - name: boot
    type: code
    start: 0x1000
    vram: 0x80000400
    subsegments:
      - [0x1000, asm, entrypoint]
      - [0x1200, c, main]
```

### Platform-Specific Configuration

Different platforms require specific configurations:

#### N64-Specific Options

```yaml
options:
  # General N64 settings
  platform: n64
  gfx_ucode: f3dex2
  
  # Optional features
  libultra_symbols: true
  hardware_regs: true
  image_type_in_extension: true
```

Sources: [docs/Configuration.md:774-811](), [src/splat/util/options.py:544-554]()

#### PlayStation Options

```yaml
options:
  platform: psx  # or ps2, psp
  endianness: little
  # PS-specific settings will vary by platform
```

## Differences Between Configuration Modes

### Creating vs. Running Configuration

When first setting up splat, you might use the `create_config` command to generate an initial configuration:

```
python3 -m splat create_config path/to/binary
```

This generates a basic configuration you can then customize for your project. When running the main split process, splat uses this configuration to control the entire splitting process.

## Common Configuration Patterns

### Configuring for Accurate Disassembly

To get the most accurate disassembly:

```yaml
options:
  find_file_boundaries: true
  pair_rodata_to_text: true
  migrate_rodata_to_functions: true
  disasm_unknown: false
  detect_redundant_function_end: true
```

### Build System Integration

When integrating with a build system:

```yaml
options:
  create_asm_dependencies: true
  ld_dependencies: true
  elf_path: build/game.elf
```

## Configuration Best Practices

1. **Start small**: Begin with a minimal configuration and add options as needed
2. **Use consistent paths**: Keep path settings consistent to avoid confusion
3. **Platform-specific settings**: Ensure you've set the correct platform-specific options
4. **Review defaults**: Check if the default values are appropriate for your project
5. **Version control**: Keep your configuration under version control alongside your project

## Conclusion

The configuration system is the central control point for splat's behavior. By understanding and properly configuring the available options, you can customize how splat analyzes and splits your binary, leading to more effective reverse engineering projects.

For detailed information about all available configuration options, see the [Configuration Options Reference](3.3).

Sources: [docs/Configuration.md:1-826](), [src/splat/util/options.py:1-600]()

---

