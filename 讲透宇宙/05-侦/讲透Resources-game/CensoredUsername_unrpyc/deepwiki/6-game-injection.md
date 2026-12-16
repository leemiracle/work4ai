<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 6 Game Injection · fetched 2026-11-16 -->

# Game Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yaml](.github/workflows/python-app.yaml)
- [README.md](README.md)
- [testcases/test_un_rpyc.py](testcases/test_un_rpyc.py)
- [un.rpyc/compile.py](un.rpyc/compile.py)
- [un.rpyc/unrpyc-compile.py](un.rpyc/unrpyc-compile.py)

</details>



## Purpose and Scope

Game Injection is a method for automatically decompiling Ren'Py script files by placing a specially packaged version of the unrpyc decompiler directly into a game's directory. This approach allows users to decompile a game's script files without using the command-line interface, making it more accessible to users unfamiliar with command-line tools. This page documents how the Game Injection system works, how to use it, and its implementation details.

For information about using unrpyc as a command-line tool, see [Command Line Interface](#3.3).

Sources: [README.md:177-181]()

## Overview

Game Injection works by deploying one of three special files into a game's `game` directory:

1. `un.rpyc` - The primary method for injection
2. `bytecode.rpyb` - An alternative injection method
3. `un.rpy` - A human-readable version that functions the same way

When the game is launched, these files are automatically loaded by the Ren'Py engine. The injected decompiler then scans for all compiled script files (`.rpyc` files) in the game directory, decompiles them, and writes the decompiled source (`.rpy` files) back to the same location.

```mermaid
flowchart TD
    A["User places un.rpyc in game directory"] --> B["Game is launched"]
    B --> C["Ren'Py engine loads un.rpyc"]
    C --> D["Decompiler scans for .rpyc files"]
    D --> E["Decompiles files to .rpy format"]
    E --> F["Writes log to unrpyc.log.txt"]
```

Sources: [README.md:177-181](), [un.rpyc/unrpyc-compile.py:49-70]()

## Compatibility

Game Injection requires different versions based on the Ren'Py version used by the target game:

| Ren'Py Version | Required unrpyc Version | File to Use |
|----------------|-------------------------|-------------|
| Ren'Py 8.x     | unrpyc v2 (2.x.x)       | un.rpyc from v2 release |
| Ren'Py 6.x/7.x | unrpyc v1 (1.x.x)       | un.rpyc from v1 release |

This distinction is necessary because Ren'Py 8 uses Python 3, while earlier versions use Python 2. The environment in which the injected code runs is the Python environment provided by the game's Ren'Py engine.

Sources: [README.md:72-90]()

## How It Works

### Game Injection Architecture

```mermaid
graph TD
    subgraph "Game Directory"
        game["Ren'Py Game"]
        rpyc_files[".rpyc Files"]
        un_rpyc["un.rpyc"]
        rpy_files[".rpy Files"]
        log["unrpyc.log.txt"]
    end

    subgraph "Injection Process"
        direction LR
        load["Load un.rpyc"] --> scan["Scan for .rpyc files"]
        scan --> extract["Extract AST from files"]
        extract --> decompile["Decompile AST"]
        decompile --> write["Write .rpy files"]
        decompile --> log_result["Log results"]
    end

    game --> load
    rpyc_files --> scan
    write --> rpy_files
    log_result --> log
```

Sources: [un.rpyc/unrpyc-compile.py:49-70](), [README.md:177-181]()

### Decompilation Process

When the injected decompiler runs, it follows these steps:

1. Creates a log file at `game/unrpyc.log.txt`
2. Scans the game directory for all `.rpyc` files (excluding `un.rpyc` itself and files in the `common` directory)
3. For each file:
   - Reads the file's data
   - Extracts the Abstract Syntax Tree (AST)
   - Decompiles the AST to human-readable Ren'Py script
   - Writes the decompiled script to a `.rpy` file with the same name
   - Logs the result (success or failure)

```mermaid
sequenceDiagram
    participant Game as "Ren'Py Game"
    participant Loader as "un.rpyc"
    participant Decompiler as "decompiler Module"
    participant FS as "File System"
    
    Game->>Loader: Load at startup
    Loader->>FS: Create log file
    Loader->>Game: Get list of .rpyc files
    Game-->>Loader: File list
    
    loop For each .rpyc file
        Loader->>Game: Read file data
        Game-->>Loader: Binary data
        Loader->>Decompiler: Decompile data
        Decompiler-->>Loader: Decompiled code
        Loader->>FS: Write .rpy file
        Loader->>FS: Update log file
    end
```

Sources: [un.rpyc/unrpyc-compile.py:49-70](), [un.rpyc/unrpyc-compile.py:37-47]()

## Implementation Details

### Packaging for Injection

The unrpyc tool is packaged for game injection using a specialized compiler script that creates several output formats:

1. `un.rpyc` - A compressed pickle file that can be loaded by Ren'Py
2. `bytecode.rpyb` - An alternative format for bytecode injection
3. `un.rpy` - A human-readable version that can be used for debugging

The packaging process:
1. Combines the core decompiler modules into a single package
2. Adds bootstrap code to handle execution within the Ren'Py environment
3. Compresses and serializes the result using Python's pickle mechanism
4. Optionally minimizes the code for smaller file size

```mermaid
graph TD
    subgraph "Packaging Process"
        direction LR
        
        modules["Decompiler Modules"] --> combine["Combine Modules"]
        bootstrap["Bootstrap Code"] --> combine
        
        combine --> serialize["Serialize with Pickle"]
        serialize --> compress["Compress Data"]
        
        compress --> rpyc["un.rpyc"]
        compress --> rpyb["bytecode.rpyb"]
        serialize --> rpy["un.rpy"]
    end
    
    subgraph "Input Modules"
        util["decompiler/util.py"]
        magic["decompiler/magic.py"]
        renpycompat["decompiler/renpycompat.py"]
        testcase["decompiler/testcasedecompiler.py"]
        atl["decompiler/atldecompiler.py"]
        sl2["decompiler/sl2decompiler.py"]
        init["decompiler/__init__.py"]
        unrpyc["un.rpyc/unrpyc-compile.py"]
    end
    
    util --> modules
    magic --> modules
    renpycompat --> modules
    testcase --> modules
    atl --> modules
    sl2 --> modules
    init --> modules
    unrpyc --> modules
```

Sources: [un.rpyc/compile.py:27-285]()

### Key Components

The Game Injection system consists of several key components:

1. **Bootstrap Code**: Sets up the environment and handles the integration with Ren'Py
   - Located in [un.rpyc/compile.py:93-162]()
   - Configures the Python environment
   - Collects the list of files to decompile
   - Manages module imports and cleanup

2. **Decompiler Core**: The actual decompilation functionality
   - Packaged from the main decompiler module
   - Structured as a module sequence that can be imported at runtime

3. **Main Decompilation Function**: Handles the decompilation process
   - Defined in [un.rpyc/unrpyc-compile.py:49-70]()
   - Controls the overall decompilation workflow
   - Manages error handling and logging

Sources: [un.rpyc/compile.py:93-162](), [un.rpyc/compile.py:164-176](), [un.rpyc/unrpyc-compile.py:49-70]()

### File Processing

The decompilation process for each file follows these steps:

1. **Read AST**: Extract the Abstract Syntax Tree from the compiled file
   - Implemented in [un.rpyc/unrpyc-compile.py:28-30]()
   - Uses `pickle_safe_loads` to safely unpickle the data

2. **Directory Creation**: Ensure the output directory exists
   - Implemented in [un.rpyc/unrpyc-compile.py:32-35]()
   - Creates parent directories as needed

3. **Decompilation**: Convert the AST to human-readable code
   - Implemented in [un.rpyc/unrpyc-compile.py:37-47]()
   - Uses the main decompiler functionality

4. **Output**: Write the decompiled code to a .rpy file
   - Outputs to a file with the same name but .rpy extension
   - Records log information for diagnostic purposes

Sources: [un.rpyc/unrpyc-compile.py:28-47]()

## Using Game Injection

To use the Game Injection method:

1. Download the appropriate version of `un.rpyc` from the releases page:
   - Use v2.x versions for Ren'Py 8 games
   - Use v1.x versions for Ren'Py 6 and 7 games

2. Place the `un.rpyc` file in the `game` directory of the target Ren'Py game

3. Run the game - the decompiler will automatically run during startup

4. Check the `game` directory for the decompiled `.rpy` files

5. Review `unrpyc.log.txt` for information about the decompilation process

Sources: [README.md:177-181]()

## Testing and Development

The Game Injection system includes tests to verify its functionality:

```mermaid
graph TD
    subgraph "Testing Process"
        direction TB
        
        test_script["testcases/test_un_rpyc.py"] --> mock["Mock Ren'Py Environment"]
        mock --> load_unrpyc["Load un.rpyc"]
        mock --> load_unrpyb["Load bytecode.rpyb"]
        mock --> load_unrpy["Load un.rpy"]
        
        load_unrpyc --> validate["Validate Decompilation"]
        load_unrpyb --> validate
        load_unrpy --> validate
        
        validate --> check_output["Check Output Files"]
        validate --> check_log["Check Log File"]
        validate --> check_env["Check Environment Cleanup"]
    end
```

The test script creates a minimal Ren'Py environment to load the injection files without needing a full Ren'Py installation. It verifies that:

1. The injected decompiler correctly processes .rpyc files
2. It generates proper .rpy output files
3. It creates appropriate log entries
4. It cleans up the environment after execution

Sources: [testcases/test_un_rpyc.py:23-315](), [.github/workflows/python-app.yaml:28-43]()

## Conclusion

Game Injection provides a convenient way to decompile Ren'Py script files without requiring command-line knowledge or additional software. By placing a single file in the game directory, users can quickly access the decompiled source code of a Ren'Py game. The system is designed to be compatible with different Ren'Py versions and includes safeguards to prevent interference with the normal game operation.

For more detailed information about the implementation of the injection decompiler, see [Injection Decompiler Implementation](#6.1). For information about the packaging process, see [Packaging for Game Injection](#6.2).

---

