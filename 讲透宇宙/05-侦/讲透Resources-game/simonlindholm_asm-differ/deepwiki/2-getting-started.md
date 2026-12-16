<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff_settings.py](diff_settings.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through installing asm-differ, setting up a project configuration, and running your first assembly comparison. It covers dependency installation, creating a minimal `diff_settings.py` configuration file, and basic command-line usage.

For detailed information about configuration options beyond basic setup, see [Configuration Guide](#5). For advanced features like watch mode and HTML output, see [Advanced Features](#6).

---

## System Dependencies

The asm-differ tool requires Python and several external libraries for its core functionality. The dependency structure is defined in [pyproject.toml:10-15]() and locked in [poetry.lock:1-290]().

### Required Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | >= 3.9 | Runtime environment (minimum 3.6 supported per README) |
| `colorama` | ^0.4.6 | Cross-platform colored terminal text output |
| `watchdog` | ^6.0.0 | Filesystem monitoring for watch mode |
| `levenshtein` | ^0.27.1 | String distance calculation for diff scoring |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling |

```mermaid
graph TB
    subgraph "asm-differ Runtime"
        DiffPy["diff.py<br/>(main executable)"]
    end
    
    subgraph "Core Dependencies"
        Colorama["colorama<br/>Terminal coloring"]
        Watchdog["watchdog<br/>File monitoring"]
        Levenshtein["levenshtein<br/>String distance"]
        Cxxfilt["cxxfilt<br/>C++ demangling"]
    end
    
    subgraph "Transitive Dependencies"
        Rapidfuzz["rapidfuzz<br/>(via levenshtein)"]
    end
    
    DiffPy --> Colorama
    DiffPy --> Watchdog
    DiffPy --> Levenshtein
    DiffPy --> Cxxfilt
    Levenshtein --> Rapidfuzz
```

**Dependency Graph: Core Runtime Requirements**

Sources: [pyproject.toml:10-15](), [poetry.lock:1-290](), [README.md:7-10]()

---

## Installation Methods

### Method 1: Using pip (Quick Start)

The traditional installation method uses pip to install dependencies directly:

```bash
python3 -m pip install --user colorama watchdog levenshtein cxxfilt
```

For Python 3.6 users, the `dataclasses` backport is also required:

```bash
python3 -m pip install --user dataclasses
```

After installing dependencies, clone or download the repository and run `diff.py` directly.

Sources: [README.md:9-10]()

### Method 2: Using Poetry (Recommended for Development)

Poetry provides dependency management with locked versions. This method is recommended for contributors and users who want reproducible builds:

```bash
# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Clone the repository
git clone https://github.com/simonlindholm/asm-differ.git
cd asm-differ

# Install dependencies
poetry install

# Run diff.py within the Poetry environment
poetry run python diff.py --help
```

The Poetry configuration defines the project metadata and dependencies:

- Package name: `asm-differ` [pyproject.toml:2]()
- License: `UNLICENSE` (public domain) [pyproject.toml:6]()
- Python version constraint: `^3.9` [pyproject.toml:11]()

Sources: [pyproject.toml:1-21](), [poetry.lock:1-290]()

---

## Creating Your First Configuration File

The `diff_settings.py` file configures asm-differ for your specific project. This file must exist in the directory from which you run `diff.py`.

### Minimal Configuration Structure

```mermaid
graph LR
    User["User runs<br/>./diff.py"]
    DiffSettings["diff_settings.py<br/>(in current directory)"]
    Apply["apply function<br/>def apply(config, args)"]
    Config["config dictionary<br/>(populated)"]
    
    User -->|"reads"| DiffSettings
    DiffSettings -->|"contains"| Apply
    Apply -->|"populates"| Config
    Config -->|"used by"| User
```

**Configuration Loading Flow**

The `apply` function is the entry point that `diff.py` calls to load project-specific settings. It receives two parameters:
- `config`: A dictionary to populate with configuration values
- `args`: Command-line arguments passed to `diff.py`

Sources: [diff_settings.py:1-12]()

### Required Configuration Fields

Create a file named `diff_settings.py` with the following minimal content:

```python
def apply(config, args):
    config["baseimg"] = "target.bin"      # Reference binary
    config["myimg"] = "source.bin"        # Binary being worked on
    config["mapfile"] = "build.map"       # Symbol map file
    config["source_directories"] = ["."]  # Source code locations
```

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `baseimg` | str | Path to the target/reference binary to compare against | `"target.bin"` |
| `myimg` | str | Path to the binary being decompiled/modified | `"source.bin"` |
| `mapfile` | str | Path to the linker map file containing symbol addresses | `"build.map"` |
| `source_directories` | list[str] | Directories to search for source files | `["."]` or `["src", "lib"]` |

Sources: [diff_settings.py:2-5]()

### Optional Configuration Fields

Additional settings can be uncommented and configured as needed:

```python
def apply(config, args):
    # ... required fields ...
    
    # Optional settings (commented out by default)
    # config["show_line_numbers_default"] = True
    # config["arch"] = "mips"
    # config["map_format"] = "gnu"  # gnu, mw, ms
    # config["build_dir"] = "build/"
    # config["expected_dir"] = "expected/"
    # config["makeflags"] = []
    # config["objdump_executable"] = ""
```

| Optional Field | Type | Purpose | Default Behavior |
|----------------|------|---------|------------------|
| `show_line_numbers_default` | bool | Show line numbers in diff output | Auto-detected |
| `arch` | str | Target architecture (`mips`, `ppc`, `aarch64`, `arm32`, `x86`, `sh`, `m68k`) | Auto-detected from binary |
| `map_format` | str | Linker map format (`gnu`, `mw`, `ms`) | `"gnu"` |
| `build_dir` | str | Build output directory (for mw/ms formats) | `None` |
| `expected_dir` | str | Expected assembly directory (for `-o` flag) | `None` |
| `makeflags` | list[str] | Additional flags for `make` command | `[]` |
| `objdump_executable` | str | Custom objdump binary path | Auto-detected |

Sources: [diff_settings.py:6-12]()

---

## Running Your First Diff

### Basic Command Syntax

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant DiffPy["diff.py (main)"]
    participant DiffSettings["diff_settings.py"]
    participant Objdump["run_objdump"]
    participant Output["Formatted Output"]
    
    User->>Shell: ./diff.py [flags] function_name
    Shell->>DiffPy: Execute with arguments
    DiffPy->>DiffSettings: Load apply() function
    DiffSettings->>DiffPy: Return config dict
    DiffPy->>Objdump: Disassemble baseimg and myimg
    Objdump->>DiffPy: Return assembly text
    DiffPy->>DiffPy: Process and diff
    DiffPy->>Output: Format diff
    Output->>User: Display in pager/terminal
```

**Execution Flow: Running a Diff**

Sources: [README.md:12-20](), [diff_settings.py:1-12]()

### Command Line Format

From the directory containing `diff_settings.py`:

```bash
/path/to/diff.py [flags] (function_name|rom_address)
```

Arguments can specify either:
- **Function name**: A symbol name from the map file (e.g., `main`, `PlayerUpdate`)
- **ROM address**: A hexadecimal address (e.g., `0x80001234`)

### Example Invocations

**Compare a specific function:**
```bash
./diff.py calculate_damage
```

**Compare by ROM address:**
```bash
./diff.py 0x80001000
```

**With recommended flags (`-mwo`):**
```bash
./diff.py -mwo PlayerUpdate
```

Where:
- `-m`: Automatically run `make` when source files change (requires watch mode)
- `-w`: Enable watch mode (continuous monitoring and updating)
- `-o`: Include symbols/labels in the diff output

Sources: [README.md:14-20]()

---

## Common Usage Patterns

### Recommended Flag Combinations

```mermaid
graph TB
    BasicUsage["Basic Usage<br/>./diff.py function_name"]
    
    WatchMode["Watch Mode<br/>-w flag"]
    AutoMake["Auto Make<br/>-m flag"]
    ShowSymbols["Show Symbols<br/>-o flag"]
    
    Recommended["Recommended<br/>./diff.py -mwo function_name"]
    
    BasicUsage --> WatchMode
    BasicUsage --> ShowSymbols
    WatchMode --> AutoMake
    WatchMode --> Recommended
    ShowSymbols --> Recommended
    AutoMake --> Recommended
```

**Common Flag Combinations**

| Pattern | Flags | Use Case |
|---------|-------|----------|
| Basic one-shot | `./diff.py func` | Quick comparison, no monitoring |
| With symbols | `./diff.py -o func` | Include jump labels and symbol names |
| Watch mode | `./diff.py -w func` | Monitor files and auto-refresh |
| Full development | `./diff.py -mwo func` | Auto-rebuild + watch + symbols |

Sources: [README.md:20]()

### Understanding the Output

When you run a diff, the output shows:
- **Green lines**: Code that matches between binaries
- **Red lines**: Instructions present only in the base/target
- **Blue lines**: Instructions present only in your binary
- **Colored differences**: Specific instruction/operand differences highlighted

The output is displayed in a pager (typically `less`) by default for easy navigation.

---

## Next Steps

After successfully running your first diff:

1. **Explore configuration options** - See [Project Settings (diff_settings.py)](#5.1) for detailed configuration
2. **Learn watch mode** - See [Watch Mode](#6.1) for automated rebuilding and monitoring
3. **Try different output formats** - See [HTML Output Generation](#6.2) for shareable diffs
4. **Set up tab completion** - See [Tab Completion Setup](#6.3) for improved command-line experience
5. **Understand architecture support** - See [Architecture-Specific Details](#7) for platform-specific behavior

---

## Troubleshooting Common Issues

### "No module named 'colorama'" or similar

**Solution**: Install dependencies using pip or Poetry as described in [Installation Methods](#installation-methods).

### "Could not find diff_settings.py"

**Solution**: Ensure `diff_settings.py` exists in the current working directory when running `diff.py`.

### "objdump: command not found"

**Solution**: Install GNU binutils for your target architecture (e.g., `mips-linux-gnu-objdump` for MIPS).

### Binary files not found

**Solution**: Verify that the paths in `config["baseimg"]` and `config["myimg"]` are correct relative to the directory where you run `diff.py`.

Sources: [diff_settings.py:1-12](), [README.md:9-10]()

---

