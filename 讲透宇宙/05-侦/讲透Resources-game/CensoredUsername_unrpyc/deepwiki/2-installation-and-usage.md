<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 2 Installation and Usage · fetched 2026-11-16 -->

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yaml](.github/workflows/python-app.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [setup.py](setup.py)
- [testcases/test_un_rpyc.py](testcases/test_un_rpyc.py)
- [unrpyc.py](unrpyc.py)

</details>



This page explains how to install unrpyc and the different ways it can be used to decompile Ren'Py compiled script files (.rpyc). unrpyc provides three different usage modes: command-line tool, game injection, and Python library integration. For a general overview of what unrpyc is and what problem it solves, see [Overview](#1).

## System Requirements

unrpyc version 2.x requires:
- Python 3.9 or higher (checked in [unrpyc.py:333-336]())
- Compatible with Ren'Py 8.x down to 6.18.0 (with some limitations for older versions)

For Ren'Py 7.x or 6.x games, you should use unrpyc v1.x instead, which requires Python 2.7.

Sources: [unrpyc.py:333-336](), [README.md:76-90]()

## Installation Methods

### Method 1: Direct Repository Usage

The simplest way to use unrpyc is to clone or download the repository and run it directly:

```bash
git clone https://github.com/CensoredUsername/unrpyc.git
cd unrpyc
python unrpyc.py [options] file [file ...]
```

This method requires no formal installation but does require keeping the directory structure intact.

Sources: [README.md:35-40]()

### Method 2: Python Package Installation

You can install unrpyc as a Python package using pip:

```bash
# From repository
pip install git+https://github.com/CensoredUsername/unrpyc.git

# Or from a local clone
pip install .
```

The package setup is defined in [setup.py:7-17](), which installs the `unrpyc` module and makes the `unrpyc.py` script available in your path.

Sources: [setup.py:7-17]()

### Method 3: Game Injection Files

For game injection, download the pre-built files from the releases page:
- `un.rpyc` - The main injection file
- `bytecode.rpyb` - Alternative injection file

These files are placed directly in a Ren'Py game's `game` directory without requiring Python installation.

Sources: [README.md:177-181]()

## Usage Modes

**Title: unrpyc Usage Modes**
```mermaid
flowchart LR
    User["User"] --> A["Command Line\nUsage"]
    User --> B["Game Injection\nUsage"]
    User --> C["Library\nUsage"]
    
    A --> D["unrpyc.py"]
    B --> E1["un.rpyc"]
    B --> E2["bytecode.rpyb"]
    C --> F["decompile_rpyc()"]
    
    D & E1 & E2 & F --> G[".rpyc files"]
    G --> H["Decompilation\nProcess"]
    H --> I[".rpy files"]
```

Sources: [README.md:35-37](), [unrpyc.py:170-202](), [README.md:177-181]()

### 1. Command-line Usage

The command-line interface is implemented in [unrpyc.py:332-566]() and is the primary way to use unrpyc for batch decompilation. The basic syntax is:

```bash
python unrpyc.py [options] file [file ...]
```

Where `file` can be:
- Individual .rpyc files
- Directories containing .rpyc files (all .rpyc files in the directory and subdirectories will be processed)
- Wildcard patterns (e.g., `*.rpyc`)

Sources: [unrpyc.py:339-347](), [README.md:95-101]()

#### Command-line Options

The command-line arguments are defined in [unrpyc.py:340-426]() and include:

| Option | Description |
|--------|-------------|
| `-c, --clobber` | Overwrites output files if they already exist |
| `--try-harder` | Attempts workarounds against common obfuscation methods (slower) |
| `-p, --processes` | Number of processes to use for decompilation |
| `-t, --translate` | Changes dialogue language in decompiled scripts using translations in the game |
| `-d, --dump` | Instead of decompiling, pretty prints the AST to a file |
| `--no-init-offset` | Disables guessing of init offset statements |
| `--register-sl-displayable` | Registers custom Screen Language displayables |

For a complete list of options, run `python unrpyc.py --help`.

Sources: [unrpyc.py:340-426](), [README.md:104-162]()

**Title: Command-line Decompilation Process**
```mermaid
flowchart TD
    A[".rpyc file"] --> B["read_ast_from_file()\nRead file content"]
    B --> C{"Obfuscated?"}
    C -->|"Yes"| D["deobfuscate.read_ast()\nAttempt deobfuscation"]
    C -->|"No"| E["pickle_safe_loads()\nExtract AST"]
    D --> E
    E --> F["decompiler.pprint()\nGenerate code"]
    F --> G{"Output file exists?"}
    G -->|"Yes"| H{"--clobber option?"}
    H -->|"No"| J["Skip file"]
    H -->|"Yes"| K["Write to .rpy file"]
    G -->|"No"| K
```

Sources: [unrpyc.py:90-153](), [unrpyc.py:156-167](), [unrpyc.py:170-202]()

#### Examples

Decompile a single file:
```bash
python unrpyc.py script.rpyc
```

Decompile all .rpyc files in a directory and its subdirectories:
```bash
python unrpyc.py path/to/game/
```

Use translation to change the dialogue language:
```bash
python unrpyc.py -t french path/to/game/
```

Force overwrite of existing files:
```bash
python unrpyc.py -c script.rpyc
```

Use multiple processes for faster decompilation:
```bash
python unrpyc.py -p 4 path/to/game/
```

Sources: [README.md:164-167](), [unrpyc.py:483-489]()

### 2. Game Injection Usage

Game injection allows you to decompile scripts by placing a special file in a Ren'Py game's directory. When the game runs, it will automatically extract and decompile all script files.

**Title: Game Injection Process**
```mermaid
flowchart TD
    A["Download un.rpyc or\nbytecode.rpyb"] --> B["Place file in\ngame directory"]
    B --> C["Run the game"]
    C --> D["Automatic decompilation\nof all scripts"]
    D --> E["Check unrpyc.log.txt\nfor results"]
```

Sources: [README.md:177-181](), [testcases/test_un_rpyc.py:22-26]()

#### Steps for Game Injection

1. Download the appropriate version of `un.rpyc` or `bytecode.rpyb` from the releases page
   - Use version 2.x for Ren'Py 8 games
   - Use version 1.x for Ren'Py 6/7 games
2. Place the file in the `game` directory of the Ren'Py game
3. Run the game
4. The tool will automatically extract and decompile all game script files into the `game` directory
5. Check `unrpyc.log.txt` in the game directory for decompilation logs

This method is particularly useful when you don't have direct access to the command line or when dealing with games where the scripts are not easily accessible outside the game.

Sources: [README.md:177-181](), [testcases/test_un_rpyc.py:110-119]()

### 3. Library Usage

unrpyc can also be used as a Python library, allowing you to integrate it into your own tools or scripts.

The main function for decompiling is `decompile_rpyc` defined in [unrpyc.py:170-202]():

```python
decompile_rpyc(input_filename, context, overwrite=False, try_harder=False, dump=False,
              comparable=False, no_pyexpr=False, translator=None, init_offset=False,
              sl_custom_names=None)
```

The `Context` class defined in [unrpyc.py:51-81]() is used to store logs and results:

```python
context = unrpyc.Context()
context.log("Message")  # Add a log message
context.set_state("ok")  # Set the result state
context.set_error(exception)  # Set an error
```

Sources: [unrpyc.py:51-81](), [unrpyc.py:170-202](), [README.md:183-186]()

**Title: Library Usage Components**
```mermaid
classDiagram
    class Context {
        +log_contents[]
        +error
        +state
        +value
        +log(message)
        +set_error(error)
        +set_result(value)
        +set_state(state)
    }
    
    class DecompilationFunctions {
        +read_ast_from_file(in_file, context)
        +get_ast(in_file, try_harder, context)
        +decompile_rpyc(input_filename, context, ...)
    }
    
    class ParallelProcessing {
        +worker_tl(arg_tup)
        +worker_common(arg_tup)
        +run_workers(worker, common_args, private_args, parallelism)
    }
    
    DecompilationFunctions --> Context : uses
    ParallelProcessing --> DecompilationFunctions : uses
    ParallelProcessing --> Context : returns
```

Sources: [unrpyc.py:51-81](), [unrpyc.py:90-153](), [unrpyc.py:156-167](), [unrpyc.py:170-202](), [unrpyc.py:204-289]()

#### Example Library Usage

```python
import unrpyc
from pathlib import Path

# Create a context object to store logs and results
context = unrpyc.Context()

# Decompile a file
unrpyc.decompile_rpyc(Path("script.rpyc"), context, overwrite=True)

# Check if decompilation was successful
if context.state == "ok":
    print("Decompilation successful!")
else:
    print("Decompilation failed:", context.error)
    for line in context.log_contents:
        print(line)
```

Note: The README indicates that library usage "has changed with python 3 and might not work. This is under active development."

Sources: [unrpyc.py:170-202](), [README.md:183-186]()

## Troubleshooting

### Common Issues

- **File already exists**: By default, unrpyc will not overwrite existing files. Use the `-c/--clobber` option to force overwriting.
- **Decompilation errors**: Some files may fail to decompile due to obfuscation. Try using the `--try-harder` option.
- **Python version errors**: Make sure you're using Python 3.9+ for unrpyc v2.x.
- **Broken file header**: If you see a "bad header" error, try using the `--try-harder` option.

The decompilation results summary provides statistics about successful, failed, skipped, and broken files, with specific advice for addressing each type of issue.

Sources: [unrpyc.py:183-187](), [unrpyc.py:530-563](), [README.md:208-222]()

### Issue Reporting Guidelines

When reporting issues with unrpyc, include:
1. The version of unrpyc you're using
2. The version of Ren'Py that created the .rpyc files
3. Complete command line output or log files
4. The problematic .rpyc file if possible

For more information on reporting issues, see the README section on issue reports.

Sources: [README.md:207-225]()

---

