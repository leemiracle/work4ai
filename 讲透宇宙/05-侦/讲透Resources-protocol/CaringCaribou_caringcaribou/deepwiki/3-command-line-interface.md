<!-- source: DeepWiki mcp.deepwiki.com · repo CaringCaribou/caringcaribou · page 3 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/caringcaribou.py](caringcaribou/caringcaribou.py)
- [documentation/howtouse.md](documentation/howtouse.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document explains how to use the command line interface (CLI) of Caring Caribou, a modular automotive security exploration tool. It covers the command structure, options, module system, and execution flow. For specific module functionality, refer to the [Module Reference](#4).

## Command Structure

Caring Caribou uses a modular command structure where each functional capability is implemented as a separate module. The basic command structure is:

```
caringcaribou [options] module [module_args]
```

Where:
- `[options]` are global options that apply to all modules
- `module` is the name of the module to run
- `[module_args]` are arguments specific to the selected module

### Command Structure Diagram

```mermaid
flowchart LR
    A["caringcaribou"] --> B["[options]"]
    A --> C["module"]
    C --> D["[module_args]"]
    
    B -- "Examples" --> E["-i can0\n-h/--help"]
    C -- "Examples" --> F["uds\ndump\nfuzzer\nlistener"]
    D -- "Examples" --> G["discovery -min 0x100\nservices 0x7e0 0x7e8"]
```

Sources: [caringcaribou/caringcaribou.py:85-102](), [documentation/howtouse.md:8-34]()

## Global Options

The following global options can be used with any module:

| Option | Description |
|--------|-------------|
| `-i INTERFACE` | Force a specific CAN interface (e.g., 'can0', 'vcan0') |
| `-h, --help` | Display help information |

### Interface Selection

The `-i` option allows you to specify which CAN interface to use for communication. If not specified, Caring Caribou will use the default interface configured in the `.canrc` file.

Example:
```
caringcaribou -i vcan0 uds discovery
```

Sources: [caringcaribou/caringcaribou.py:94-96](), [documentation/howtouse.md:93-98]()

## Module System

Caring Caribou is built on a modular architecture where each module provides specific functionality. Modules are dynamically loaded at runtime based on the command provided.

### Available Modules

The following modules are available in Caring Caribou:

| Module | Description |
|--------|-------------|
| `dcm` | Deprecated diagnostic module (replaced by `uds`) |
| `doip` | Diagnostics over IP module |
| `dump` | CAN traffic capture module |
| `fuzzer` | CAN fuzzing module |
| `listener` | CAN bus monitoring module |
| `send` | Raw CAN message transmission module |
| `test` | System testing module |
| `uds` | Unified Diagnostic Services module |
| `uds_fuzz` | UDS-specific fuzzing module |
| `xcp` | Universal Measurement and Calibration Protocol module |

To see a list of all available modules, run:
```
caringcaribou -h
```

Sources: [caringcaribou/caringcaribou.py:55-67](), [pyproject.toml:33-43](), [setup.py:42-53]()

### Module Loading Mechanism

```mermaid
flowchart TD
    A["caringcaribou.py:main()"] --> B["parse_arguments()"]
    B --> C["Get module name"]
    C --> D["available_modules_dict()"]
    D --> E["load_module(module_name)"]
    E --> F["importlib.import_module(full_module_name)"]
    F --> G["cc_mod.module_main(module_args)"]
    
    H["Module Search Path"] --> D
    
    H -- "Registered in" --> I["pyproject.toml\nsetup.py"]
    
    subgraph "Module Execution"
        G
    end
```

Sources: [caringcaribou/caringcaribou.py:104-120](), [caringcaribou/caringcaribou.py:123-154]()

## Command Execution Flow

When you run a Caring Caribou command, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant User
    participant CC as "caringcaribou.py"
    participant Parser as "parse_arguments()"
    participant ModuleLoader as "load_module()"
    participant Module
    participant CAN as "CAN Interface"
    
    User->>CC: caringcaribou [options] module [module_args]
    CC->>Parser: Parse command line arguments
    Parser-->>CC: Return parsed arguments
    
    alt Interface specified
        CC->>CC: Set can_actions.DEFAULT_INTERFACE
    end
    
    CC->>ModuleLoader: Load specified module
    ModuleLoader-->>CC: Return loaded module
    
    CC->>Module: Execute module_main(module_args)
    
    Module->>CAN: Interact with CAN bus
    CAN-->>Module: Return CAN messages
    
    Module-->>CC: Return results
    CC-->>User: Display output
```

Sources: [caringcaribou/caringcaribou.py:123-154]()

## Using the Help System

Each module has its own help information that can be accessed by adding the `-h` or `--help` flag after the module name:

```
caringcaribou module -h
```

For subcommands within modules, you can request help for the specific subcommand:

```
caringcaribou module subcommand -h
```

Example:
```
caringcaribou send -h
caringcaribou send message -h
```

Sources: [documentation/howtouse.md:36-91]()

## Module Argument Structure

Most modules follow a command pattern where the module name is followed by a subcommand and then subcommand-specific options:

```
caringcaribou module subcommand [options]
```

Example:
```
caringcaribou uds discovery -min 0x100 -max 0x200
caringcaribou send message 0x7a0#c0.ff.ee.00.11.22.33.44
```

Sources: [documentation/howtouse.md:62-67](), [documentation/howtouse.md:80-91]()

## Error Handling

Caring Caribou includes error handling for common issues:

| Error Type | Possible Cause | Solution |
|------------|----------------|----------|
| `CanInterfaceNotImplementedError` | Missing `.canrc` configuration file | Create a proper `.canrc` file in your home directory |
| `CanError` | Issue with CAN interface | Check CAN interface status and configuration |
| `IOError` with "No such device" | Invalid or inactive CAN interface | Ensure the specified interface exists and is up |

Sources: [caringcaribou/caringcaribou.py:140-152]()

## Setting Up a Virtual CAN Bus

For testing without physical hardware, you can use a virtual CAN bus:

```
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set vcan0 up
```

You can then use this virtual interface with Caring Caribou:

```
caringcaribou -i vcan0 listener
```

Sources: [documentation/howtouse.md:100-106]()

## Example Usage Scenarios

### Basic Reconnaissance

1. Identify active arbitration IDs:
   ```
   caringcaribou listener
   ```

2. Discover UDS-enabled ECUs:
   ```
   caringcaribou uds discovery -min 0x100
   ```

3. Scan for supported services on a specific ECU:
   ```
   caringcaribou uds services 0x7e0 0x7e8
   ```

4. Discover XCP-enabled ECUs:
   ```
   caringcaribou xcp discovery -min 0x100
   ```

Sources: [documentation/howtouse.md:121-251]()

## Configuration File

Caring Caribou uses python-can's configuration system. If you encounter an error about missing interface configuration, create a `.canrc` file in your home directory:

```
[default]
interface = socketcan
channel = can0
```

Replace `socketcan` and `can0` with your interface type and channel name if different.

Sources: [caringcaribou/caringcaribou.py:45-52]()

---

