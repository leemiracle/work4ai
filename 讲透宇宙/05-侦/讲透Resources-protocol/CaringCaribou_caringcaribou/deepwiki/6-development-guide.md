<!-- source: DeepWiki mcp.deepwiki.com · repo CaringCaribou/caringcaribou · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [caringcaribou/caringcaribou.py](caringcaribou/caringcaribou.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides comprehensive information for developers who want to extend or modify Caring Caribou. It outlines the system architecture from a developer's perspective, explains how to create new modules, and provides best practices for contributing to the project. For information about using existing modules, see [Command Line Interface](#3) and [Module Reference](#4).

## Architecture Overview

Caring Caribou follows a modular architecture that makes it easy to extend with new functionality. The system is organized around a central entry point that dynamically loads and executes modules based on user commands.

```mermaid
graph TD
    User([User]) --> |"caringcaribou [module] [args]"| CLI["caringcaribou.py<br>Main Entry Point"]
    CLI --> |"load_module()"| ModuleLoader["Module Loading System"]
    ModuleLoader --> |"import"| Module["Module Implementation<br>module_main()"]
    Module --> |"uses"| Utils["Utility Libraries"]
    Utils --> |"interfaces with"| CAN["CAN Bus Hardware"]
    
    subgraph "Module System"
        ModuleLoader
        Module
    end
    
    subgraph "Utility Layer"
        Utils
    end
```

Sources: [caringcaribou/caringcaribou.py:104-121](), [README.md:33-38]()

### Code Organization

The Caring Caribou codebase is organized into several key directories:

| Directory | Purpose |
|-----------|---------|
| `caringcaribou/` | Root package directory |
| `caringcaribou/modules/` | Contains all module implementations |
| `caringcaribou/utils/` | Contains shared utilities used by modules |
| `caringcaribou/tests/` | Contains automated test suites |

Sources: [README.md:33-38]()

### Main Execution Flow

When a user runs Caring Caribou, the following execution flow occurs:

```mermaid
sequenceDiagram
    actor User
    participant Main as "caringcaribou.py"
    participant ModLoader as "load_module()"
    participant Module as "Specific Module"
    participant Utils as "Utility Functions"
    
    User->>Main: caringcaribou [options] module [args]
    Main->>Main: parse_arguments()
    Main->>Main: show_script_header()
    Main->>Main: Set interface if specified
    Main->>ModLoader: load_module(module_name)
    ModLoader->>Main: Return loaded module
    Main->>Module: module_main(args)
    Module->>Utils: Call utility functions
    Utils-->>Module: Return results
    Module-->>Main: Return control
    Main-->>User: Display output
```

Sources: [caringcaribou/caringcaribou.py:123-154]()

## Creating New Modules

### Module Requirements

Every Caring Caribou module must:
1. Reside in the `caringcaribou/modules/` directory
2. Implement a `module_main(args)` function that serves as the entry point
3. Be registered in the project's entry points

### Step-by-Step Module Creation

1. **Create a new module file**
   - Create a Python file in the `caringcaribou/modules/` directory
   - Implement the `module_main(args)` function

2. **Register the module**
   - Add an entry point in `setup.py` under `caringcaribou.modules`
   - Also add it to `pyproject.toml` if applicable

3. **Reinstall the package**
   - Run `python setup.py install`
   - Or use your preferred installation method

4. **Verify installation**
   - Run `caringcaribou --help` to check if your module appears in the module list

### Module Template

A template file is available at `caringcaribou/modules/module_template.py` which provides a starting point for new modules.

Basic module structure:

```
def module_main(args):
    """
    Module main function that will be called when running the module.
    
    :param args: List of command line arguments
    """
    # Parse arguments specific to this module
    # Initialize CAN connection if needed
    # Implement core functionality
    # Clean up resources
```

Sources: [README.md:141-149](), [setup.py:37-54](), [pyproject.toml:30-43]()

## Module Registration System

Caring Caribou uses Python's entry points system to dynamically discover and load modules. This allows for a clean separation between the core framework and individual modules.

```mermaid
graph TD
    Setup["setup.py/pyproject.toml<br>Entry Points Configuration"] --> |"defines"| EntryPoints["caringcaribou.modules<br>Entry Points"]
    
    EntryPoints --> |"registers"| UdsModule["uds = caringcaribou.modules.uds"]
    EntryPoints --> |"registers"| FuzzerModule["fuzzer = caringcaribou.modules.fuzzer"]
    EntryPoints --> |"registers"| CustomModule["my_module = caringcaribou.modules.my_module"]
    
    CC["caringcaribou.py"] --> |"discovers via"| EntryPoints
    CC --> |"loads"| ModuleImplementation["Module Implementation"]
    
    UdsModule --> ModuleImplementation
    FuzzerModule --> ModuleImplementation
    CustomModule --> ModuleImplementation
```

Sources: [caringcaribou/caringcaribou.py:55-67](), [setup.py:37-54](), [pyproject.toml:30-43]()

## Utility Libraries

Caring Caribou provides several utility libraries that modules can leverage for common functionality:

### can_actions.py

Provides abstraction for CAN bus access and operations:
- Connection management
- Message sending and receiving
- Bruteforce engines

### iso15765_2.py

Implementation of the ISO-TP transport protocol (ISO-15765-2):
- Enables sending messages longer than 8 bytes
- Handles message segmentation and reassembly

### iso14229_1.py

Implementation of the UDS protocol (ISO-14229-1):
- Defines UDS service IDs and structures
- Provides functions for creating and parsing UDS messages

### common.py

Provides shared functions used across modules:
- Type converters
- Formatting helpers
- Other common utilities

### constants.py

Defines constants used throughout the codebase:
- Service IDs
- Error codes
- Configuration values

Sources: [README.md:115-131]()

## Module Architecture Patterns

Most Caring Caribou modules follow a similar architecture pattern:

```mermaid
classDiagram
    class ModuleMain {
        +module_main(args)
    }
    
    class ArgumentParser {
        +parse_args()
        +setup_subparsers()
    }
    
    class CoreFunctionality {
        +execute_function1()
        +execute_function2()
    }
    
    class CanInterface {
        +connect()
        +send_message()
        +receive_message()
    }
    
    ModuleMain --> ArgumentParser: uses
    ModuleMain --> CoreFunctionality: dispatches to
    CoreFunctionality --> CanInterface: interfaces with
```

A typical module will:
1. Parse module-specific arguments
2. Set up CAN interface connections
3. Execute core functionality
4. Clean up resources

Sources: [caringcaribou/caringcaribou.py:85-102](), [README.md:141-149]()

## Testing Your Module

Caring Caribou includes a test module that can be used to verify functionality:

1. Create tests for your module in the `caringcaribou/tests/` directory
2. Run tests using the test module: `caringcaribou test`

## Best Practices

### Code Style
- Follow PEP 8 Python style guidelines
- Document functions with docstrings
- Include type hints where appropriate

### Error Handling
- Catch exceptions specific to your module
- Allow global error handlers to catch general exceptions
- Provide useful error messages

### Resource Management
- Close CAN connections when done
- Handle KeyboardInterrupt gracefully
- Clean up temporary files or resources

### Command Line Interface
- Provide helpful usage examples
- Implement meaningful --help output
- Follow the existing pattern for subcommands

## Conclusion

This development guide covers the essentials for extending Caring Caribou with new modules. For more specific information about creating particular types of modules, refer to [Creating New Modules](#6.1).

Sources: [README.md:33-38](), [caringcaribou/caringcaribou.py:85-121](), [setup.py:37-54](), [pyproject.toml:30-43]()

---

