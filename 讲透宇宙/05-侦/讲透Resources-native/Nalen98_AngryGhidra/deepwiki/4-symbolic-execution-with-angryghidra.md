<!-- source: DeepWiki mcp.deepwiki.com · repo Nalen98/AngryGhidra · page 4 Symbolic Execution with AngryGhidra · fetched 2026-11-16 -->

# Symbolic Execution with AngryGhidra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angryghidra_script/angryghidra.py](angryghidra_script/angryghidra.py)
- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)

</details>



## Introduction

This document explains how to perform symbolic execution analyses using AngryGhidra. Symbolic execution allows you to automatically discover inputs that lead a program to reach specific code locations through mathematical constraint solving. AngryGhidra connects Ghidra's reverse engineering capabilities with the Angr symbolic execution engine, providing a graphical interface for configuring and running symbolic analysis.

For information about installing the plugin, see [Installation and Setup](#2). For details on the UI components, see [User Interface](#3).

## Symbolic Execution Workflow

AngryGhidra implements symbolic execution through a three-phase process:

```mermaid
flowchart TD
    subgraph "1. Configuration Phase"
        A["Set Target Addresses"] --> B["Configure Symbolic Values"]
        B --> C["Set Additional Options"]
        C --> D["Generate JSON Configuration"]
    end
    
    subgraph "2. Execution Phase"
        D --> E["Run Python Script"]
        E --> F["Angr Symbolic Execution"]
    end
    
    subgraph "3. Analysis Phase"
        F --> G["Receive Results"]
        G --> H["Display Solutions"]
        G --> I["Highlight Execution Path"]
    end

    classDef phaseStyle fill:#f9f9f9,stroke:#333,stroke-width:1px
    class "1. Configuration Phase" phaseStyle
    class "2. Execution Phase" phaseStyle
    class "3. Analysis Phase" phaseStyle
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1199-1337](), [angryghidra_script/angryghidra.py:28-170]()

## Setting Target Addresses

The first step in symbolic execution is setting the target addresses:

1. **Find Address** (required): The destination address that you want the program to reach
2. **Blank State Address** (optional): The starting address for execution (if not using program entry point)
3. **Avoid Addresses** (optional): Addresses that the execution should not pass through

```mermaid
flowchart LR
    User([User]) 
    User --> A["Set Find Address"]
    User --> B["Set Blank State (optional)"]
    User --> C["Set Avoid Addresses (optional)"]
    
    subgraph "AddressStorage"
        D["destinationAddress"]
        E["blankStateAddress"]
        F["avoidAddresses (List)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G["JSON Configuration"]
    E --> G
    F --> G
    
    G --> H["Angr Explorer Technique"]
```

### Setting Addresses Methods

1. **UI Input Fields**: Enter addresses directly in the UI fields
2. **Hotkeys**: Use keyboard shortcuts in the code listing (see [Hotkeys and Context Menu](#3.1))
3. **Context Menu**: Right-click on addresses in the code listing

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:366-456]()

## Configuring Symbolic Values

AngryGhidra allows you to define which memory regions and registers should be treated as symbolic during execution:

### Symbolic Memory Vectors

Symbolic memory vectors represent input data of a specific length at a specific memory address:

| Option | Description |
|--------|-------------|
| Address | Memory address where symbolic data should be placed |
| Length | Number of bytes for the symbolic value |

```mermaid
classDiagram
    class SymbolicVector {
        Address address
        Integer length
        claripy.BVS symbolicValue
    }
    
    class AngryGhidraUI {
        vectorAddressTF
        vectorLenTF
        storeSymbolicVector()
    }
    
    class AngrExecution {
        createSymbolicVector()
        storeInMemory()
    }
    
    AngryGhidraUI --> SymbolicVector : configures
    SymbolicVector --> AngrExecution : passed to
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:874-1009](), [angryghidra_script/angryghidra.py:76-85]()

### Symbolic Registers

You can set registers to contain symbolic values:

| Option | Description |
|--------|-------------|
| Register | Name of the register (e.g., eax, rdi) |
| Value | Concrete value OR symbolic vector (sv{length}) |

The special format `sv{length}` (e.g., `sv16`) creates a symbolic vector of the specified length in bytes.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:737-873](), [angryghidra_script/angryghidra.py:94-107]()

### Program Arguments

For executables that take command-line arguments, you can make these arguments symbolic:

| Option | Description |
|--------|-------------|
| Length | Length of each symbolic argument in bytes |

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:229-363](), [angryghidra_script/angryghidra.py:48-54]()

## Memory and State Management

### Memory Store Operations

You can specify concrete values to write to specific memory addresses before symbolic execution begins:

| Option | Description |
|--------|-------------|
| Address | Memory address to write to |
| Value | Concrete value to write (hex) |

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:574-689](), [angryghidra_script/angryghidra.py:86-92]()

### Hooks

Hooks allow you to modify program behavior at specific addresses during execution. You can create hooks to modify register values when execution reaches a particular address:

```mermaid
sequenceDiagram
    participant User
    participant AngryGhidra as "AngryGhidra GUI"
    participant Hook as "HookHandler"
    participant Angr as "Angr Engine"
    
    User->>AngryGhidra: Click "Add Hook"
    AngryGhidra->>Hook: Create hook window
    User->>Hook: Set hook address
    User->>Hook: Set instruction length
    User->>Hook: Configure register values
    Hook->>AngryGhidra: Store hook configuration
    AngryGhidra->>Angr: Pass hook information
    Angr->>Angr: Install hook_function
    Note over Angr: When execution reaches hook address
    Angr->>Angr: Modify program state according to hook
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1156-1199](), [angryghidra_script/angryghidra.py:10-26](), [angryghidra_script/angryghidra.py:109-119]()

## Running Symbolic Execution

Once you've configured all the necessary parameters:

1. Click the **Run** button to start symbolic execution
2. AngryGhidra will:
   - Create a JSON configuration file with all parameters
   - Execute the Python script with Angr
   - Monitor for results
   - Process and display solutions

```mermaid
sequenceDiagram
    participant User
    participant Provider as "AngryGhidraProvider"
    participant Processing as "AngrProcessing"
    participant Python as "angryghidra.py"
    participant Angr as "Angr Engine"
    
    User->>Provider: Click "Run" button
    Provider->>Provider: Validate inputs
    Provider->>Provider: Generate JSON configuration
    Provider->>Processing: preparetoRun(angrOptionsFile)
    Processing->>Python: Execute script
    Python->>Python: Parse configuration
    Python->>Angr: Configure Project
    Python->>Angr: Set up symbolic values
    Python->>Angr: Install hooks
    Python->>Angr: Create simulation manager
    Python->>Angr: Use Explorer technique
    Angr->>Angr: Run symbolic execution
    Angr->>Python: Return results
    Python->>Processing: Output execution trace
    Python->>Processing: Output solutions
    Processing->>Provider: Update UI with results
    Processing->>Provider: Highlight execution path
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1336](), [angryghidra_script/angryghidra.py:121-126]()

## JSON Configuration Format

The symbolic execution configuration is passed to Angr via a JSON file with the following structure:

```
{
  "binary_file": "/path/to/binary",
  "base_address": "0x400000",
  "auto_load_libs": true|false,
  "find_address": "0x401234",
  "blank_state": "0x401000",             // Optional
  "avoid_address": "0x401100,0x401200",  // Optional
  "arguments": {                         // Optional
    "1": "10",
    "2": "10"
  },
  "vectors": {                           // Optional
    "0x404000": "16",
    "0x404100": "8"
  },
  "mem_store": {                         // Optional
    "0x404200": "0xdeadbeef"
  },
  "regs_vals": {                         // Optional
    "eax": "0x10",
    "ebx": "sv8"
  },
  "hooks": [                             // Optional
    {
      "0x401500": {
        "length": "5",
        "eax": "0x1",
        "ebx": "sv4"
      }
    }
  ]
}
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1201-1316]()

## Analyzing Results

When symbolic execution finds a solution, AngryGhidra displays:

1. **Execution Trace**: The sequence of instructions executed to reach the target
2. **Solution Values**: The specific values for:
   - Command-line arguments
   - Symbolic memory regions
   - Symbolic vectors
   - Standard input values

```mermaid
flowchart TD
    subgraph "Solution Output"
        A["Execution Trace"]
        B["Command Line Arguments"]
        C["Symbolic Memory Values"]
        D["Symbolic Register Values"]
        E["Standard Input Solutions"]
    end
    
    subgraph "Visualization"
        F["Highlighted Instructions"]
        G["Colored Addresses"]
    end
    
    A --- F
    B --- H["Solution Display Box"]
    C --- H
    D --- H
    E --- H
```

### Result Format Example

```
t:0x401000
t:0x401005
...
t:0x401234
argv[1] = b'solution_value_1'
0x404000 = b'memory_solution'
b'symbolic_vector_solution'
stdin[1] = b'input_solution'
```

The `t:` prefix indicates a trace address (an instruction that was executed).

Sources: [angryghidra_script/angryghidra.py:128-169]()

## Common Issues and Troubleshooting

| Issue | Possible Solution |
|-------|------------------|
| Execution times out | Try using more avoid addresses to narrow the search space |
| No solution found | Check that the find address is reachable from the start point |
| Incorrect results | Verify symbolic memory configurations match program's expected input format |
| Performance issues | Reduce the size of symbolic vectors or add more constraints |

## Symbolic Execution Internals

AngryGhidra leverages the Angr framework's capabilities:

```mermaid
flowchart TB
    subgraph "AngryGhidra Java Components"
        A["AngryGhidraProvider"]
        B["AngrProcessing"]
        C["UserAddressStorage"]
    end
    
    subgraph "AngryGhidra Python Components"
        D["angryghidra.py"]
    end
    
    subgraph "Angr Components"
        E["Project"]
        F["SimulationManager"]
        G["Explorer Technique"]
        H["claripy Solver"]
    end
    
    A --> C
    A --> B
    B --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [angryghidra_script/angryghidra.py:28-126]()

### Angr Explorer Technique

The core of symbolic execution in AngryGhidra is Angr's Explorer technique, which:

1. Uses a simulation manager to maintain different execution states
2. Explores paths systematically to find the target address
3. Avoids specified addresses
4. Leverages constraint solving to determine input values

Sources: [angryghidra_script/angryghidra.py:121-126]()

## Conclusion

Symbolic execution with AngryGhidra provides an intuitive interface for leveraging Angr's powerful symbolic analysis capabilities. By properly configuring addresses, symbolic values, and constraints, you can automatically discover inputs that reach specific code locations, making it valuable for reverse engineering, vulnerability research, and CTF challenges.

For more details on how to configure specific aspects of symbolic execution, refer to the following pages:
- [Setting Execution Targets](#4.1)
- [Configuring Symbolic Memory and Registers](#4.2)
- [Analyzing Results](#4.3)

---

