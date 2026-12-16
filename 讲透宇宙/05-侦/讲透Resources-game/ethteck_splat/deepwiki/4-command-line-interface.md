<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 4 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [create_config.py](create_config.py)
- [pyproject.toml](pyproject.toml)
- [split.py](split.py)

</details>



This page documents the command-line interface of splat, providing details on available commands and their usage. For information about configuration options within YAML files, see [Configuration](#3).

## Overview

The splat command-line interface provides two main commands:
1. `split` - The main command for splitting binary files into segments
2. `create_config` - A utility command for generating YAML configuration files

These commands can be invoked either through standalone scripts or through the installed package.

```mermaid
flowchart TD
    A["User"] -->|"executes"| B["splat CLI"]
    B --> C["split command"]
    B --> D["create_config command"]
    
    C -->|"requires"| E["YAML Config"]
    C -->|"requires"| F["Binary ROM/File"]
    C -->|"produces"| G["Output Files"]
    
    D -->|"analyzes"| F
    D -->|"produces"| E
    
    G -->|"includes"| H["Assembly (.s)"]
    G -->|"includes"| I["C Files (.c)"]
    G -->|"includes"| J["Assets (.png, etc)"]
    G -->|"includes"| K["Linker Script (.ld)"]
```

Sources: [split.py:1-16](), [create_config.py:1-10](), [pyproject.toml:1-54]()

## Installation and Command Execution

There are two ways to use splat's commands:

1. **As an installed package**:
   ```
   # Install the package
   python -m pip install -U splat64[mips]
   
   # Execute commands
   splat split [options]
   splat create_config [options]
   ```

2. **From source**:
   ```
   # Clone the repository
   git clone https://github.com/ethteck/splat
   cd splat
   
   # Execute commands
   ./split.py [options]
   ./create_config.py [options]
   ```

The `mips` parameter in the installation command is an architecture specifier. It installs dependencies specific to MIPS architecture support, which is required for N64, PlayStation, PS2, and PSP platforms.

Sources: [pyproject.toml:21-36]()

## Command Structure

```mermaid
classDiagram
    class "splat CLI" {
        +split()
        +create_config()
        +capy()
    }
    
    class "split command" {
        +config: Path
        +modes: List[str]
        +verbose: bool
        +use_cache: bool
        +skip_version_check: bool
        +stdout_only: bool
        +disassemble_all: bool
        +make_full_disasm_for_code: bool
    }
    
    class "create_config command" {
        +file: Path
    }
    
    "splat CLI" --> "split command"
    "splat CLI" --> "create_config command"
```

Sources: [split.py:1-16](), [create_config.py:1-10](), [CHANGELOG.md:12-19]()

## Main Commands

### split Command

The `split` command is the primary function of splat, which splits a binary file according to a YAML configuration.

#### Usage

```
splat split [options] <config_path>
```

or

```
./split.py [options] <config_path>
```

#### Arguments

| Argument | Description |
|----------|-------------|
| `config_path` | Path to the YAML configuration file that defines how to split the binary |

#### Options

| Option | Description |
|--------|-------------|
| `--modes <mode1,mode2,...>` | Comma-separated list of modes to run |
| `--verbose` | Enable verbose logging |
| `--use-cache` | Use cached data to speed up processing |
| `--skip-version-check` | Skip checking the version of dependencies |
| `--stdout-only` | Redirect progress bar output to stdout instead of stderr |
| `--disassemble-all` | Disassemble already matched functions and migrated data |
| `--make-full-disasm-for-code` | Emit a full `.s` file for each `c`/`cpp` segment besides the generated `nonmatchings` individual functions |

Sources: [split.py:1-16](), [CHANGELOG.md:12-19](), [CHANGELOG.md:23-25](), [CHANGELOG.md:558-561]()

### create_config Command

The `create_config` command analyzes a binary file and generates a basic YAML configuration that can be used as a starting point for the split command.

#### Usage

```
splat create_config <binary_path>
```

or

```
./create_config.py <binary_path>
```

#### Arguments

| Argument | Description |
|----------|-------------|
| `binary_path` | Path to the binary file to analyze |

Sources: [create_config.py:1-10](), [CHANGELOG.md:49-50](), [CHANGELOG.md:267-269]()

## Workflow Examples

### Basic Usage

1. Generate an initial configuration file:
   ```
   splat create_config game.z64
   ```

2. Edit the generated `splat.yaml` file to refine the configuration:
   - Adjust segment definitions
   - Set platform-specific options
   - Configure output paths

3. Run the split command with the configuration:
   ```
   splat split splat.yaml
   ```

### Advanced Usage

1. Use cache to speed up subsequent runs:
   ```
   splat split splat.yaml --use-cache
   ```

2. Generate full disassembly for code segments:
   ```
   splat split splat.yaml --make-full-disasm-for-code
   ```

3. Disassemble all code, including already matched functions:
   ```
   splat split splat.yaml --disassemble-all
   ```

Sources: [CHANGELOG.md:12-19](), [CHANGELOG.md:558-561]()

## Error Handling

The CLI provides error messages for common issues:

1. **Configuration errors**: Provides detailed information about YAML syntax or semantic errors
2. **Binary file issues**: Reports problems with the input ROM or binary file
3. **Segment overlaps**: Warns about overlapping segments that could cause problems
4. **Symbol errors**: Reports issues with symbol definitions or duplicates

If you encounter errors during execution, the `--verbose` flag can provide additional debugging information.

Sources: [CHANGELOG.md:40-42](), [CHANGELOG.md:131-133](), [CHANGELOG.md:221-226]()

## Integration with Build Systems

Splat can be integrated into your build system using its dependency generation features:

1. **Assembly dependencies**: When enabled with the `create_asm_dependencies` option, splat generates `.asmproc.d` files that inform the build system which assembly files a C file depends on.

2. **Linker script dependencies**: When the `ld_dependencies` option is enabled, splat generates dependency files for linker scripts.

These features allow build systems to correctly determine when to rebuild files after changes, improving build efficiency.

Sources: [CHANGELOG.md:775-779](), [CHANGELOG.md:499-500]()

## Additional Commands

### capy

A simple easter egg command that prints a capybara ASCII art:

```
splat capy
```

This command was mainly added as a fun feature and has no practical use in the splitting process.

Sources: [CHANGELOG.md:376-377]()

---

