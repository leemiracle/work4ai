<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 7 Algorithm Implementation · fetched 2026-11-22 -->

# Algorithm Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taccl/algorithm.py](taccl/algorithm.py)
- [taccl/cli/common.py](taccl/cli/common.py)

</details>



## Purpose and Scope

This document provides a technical overview of how communication algorithms are represented, validated, and processed within the TACCL system. It focuses on the core algorithm implementation details, including the data structures, validation mechanisms, and execution model. For information about algorithm generation using the solve command, see [solve Command](#4.1). For details about converting algorithms to execution format, see [ncclize Command](#4.3).

## Core Algorithm Components

The TACCL algorithm implementation centers around two key classes: `Step` and `Algorithm`. These classes provide the foundation for representing collective communication algorithms in a format that can be optimized, validated, and eventually converted to hardware-specific execution code.

```mermaid
classDiagram
    class Step {
        +rounds: int
        +sends: list
    }
    
    class Algorithm {
        +name: str
        +topology: Topology
        +collective: Collective
        +instance: Instance
        +steps: list[Step]
        +input_map: dict
        +output_map: dict
        +cont: bool
        +make_implementation()
        +check_implements()
        +ranks()
        +num_steps()
        +extra_rounds()
        +is_pipelined()
    }
    
    Algorithm "1" *-- "many" Step : contains
```

Sources: [taccl/algorithm.py:4-22]()

### Step Class

The `Step` class is a simple dataclass that represents a single step in a communication algorithm. Each step contains:

- `rounds`: The number of rounds needed to complete the step
- `sends`: A list of send operations to be performed in this step

The `sends` list contains tuples that describe each communication operation, with varying formats depending on the context:
- 3-tuple format: `(address, source, destination)`
- 5-tuple format: `(address, source, destination, _, _)`
- 6-tuple format: `(address, source, destination, _, _, _)`

Sources: [taccl/algorithm.py:7-10]()

### Algorithm Class

The `Algorithm` class is the central component that represents a complete communication algorithm. It contains:

- `name`: A unique identifier for the algorithm
- `topology`: Reference to the network topology
- `collective`: The collective operation this algorithm implements
- `instance`: Configuration parameters for the algorithm
- `steps`: A list of `Step` objects that make up the algorithm
- `input_map`: Maps ranks to their input addresses
- `output_map`: Maps ranks to their output addresses
- `cont`: Flag indicating if the algorithm uses a continuous scheduler

Sources: [taccl/algorithm.py:12-22]()

## Algorithm Creation Process

### The make_implementation Method

The `make_implementation` class method is the primary factory method for creating `Algorithm` instances. This method:

1. Determines input and output addresses for each rank based on the collective's preconditions and postconditions
2. Creates a name for the algorithm based on the collective, topology, and instance parameters
3. Constructs the algorithm object and validates it
4. Checks that the algorithm respects the constraints on extra rounds

```mermaid
flowchart TD
    subgraph "make_implementation Method"
        A["Input: collective, topology, instance, steps"] --> B["Identify input/output addresses\nbased on pre/post conditions"]
        B --> C["Generate algorithm name\nbased on components"]
        C --> D["Create Algorithm instance"]
        D --> E["Validate algorithm using\ncheck_implements()"]
        E --> F["Check extra rounds\nconstraints"]
        F --> G["Return validated Algorithm"]
    end
```

Sources: [taccl/algorithm.py:29-58]()

### Input and Output Mapping

The algorithm identifies which ranks need which data chunks through the input and output mappings:

- `input_map`: A dictionary mapping ranks to sets of input addresses. An address is considered an input for a rank if any of its chunks appear in the collective's precondition for that rank.
- `output_map`: A dictionary mapping ranks to sets of output addresses. An address is considered an output for a rank if any of its chunks appear in the collective's postcondition for that rank.

Sources: [taccl/algorithm.py:31-47]()

## Algorithm Validation

### Correctness Checking

The `check_implements` method verifies that an algorithm correctly implements a collective operation. This validation follows these steps:

1. Verify that the topology and collective have the same number of nodes
2. Initialize a state array based on the collective's preconditions
3. Simulate the execution of each step in the algorithm, updating the state
4. Verify that the final state satisfies the collective's postconditions

This simulation ensures that every rank receives all the chunks required by the collective's postcondition by the end of the algorithm.

```mermaid
flowchart TD
    A["check_implements() starts with\ncollective as input"] --> B["Check topology and collective\nhave same number of nodes"]
    B --> C["Initialize state from\ncollective's preconditions"]
    C --> D["For each step in algorithm"]
    D --> E["Update state based on step's sends"]
    E --> F{"All steps\nprocessed?"}
    F -->|"No"| D
    F -->|"Yes"| G["Verify postconditions are met\nfor all ranks and chunks"]
    G --> H{"All postconditions\nsatisfied?"}
    H -->|"Yes"| I["Return success"]
    H -->|"No"| J["Raise RuntimeError"]
```

Sources: [taccl/algorithm.py:75-111]()

### Bandwidth Constraint Checking

TACCL enforces bandwidth constraints to ensure algorithms don't exceed the available bandwidth of the hardware topology. Two methods handle this verification:

- `_check_bandwidth_constraints`: Used for discrete algorithms, ensuring that total bandwidth utilization in each step doesn't exceed limits
- `_check_real_bandwidth_constraints`: Used for continuous algorithms, checking time-based constraints

The system tracks link utilization for each step and verifies that it doesn't exceed the bandwidth limits specified by the topology.

Sources: [taccl/algorithm.py:129-155]()

## Execution Model

### Communication Pattern Representation

TACCL algorithms represent communication patterns through a sequence of steps, where each step consists of multiple send operations. The execution model has these key components:

1. **Steps**: Each algorithm is composed of sequential steps
2. **Rounds**: Each step can require multiple rounds to complete
3. **Sends**: Each step contains multiple send operations that can execute in parallel

This model allows TACCL to represent both bandwidth-optimal and latency-optimal algorithms by adjusting the number of steps and rounds.

```mermaid
flowchart TD
    subgraph "TACCL Algorithm Execution Model"
        A["Algorithm"] --> B["Step 1"]
        A --> C["Step 2"]
        A --> D["..."]
        A --> E["Step N"]
        
        B --> B1["rounds: int"]
        B --> B2["send(addr1, src1, dst1)"]
        B --> B3["send(addr2, src2, dst2)"]
        B --> B4["..."]
        
        C --> C1["rounds: int"]
        C --> C2["send operations..."]
    end
```

Sources: [taccl/algorithm.py:7-10](), [taccl/algorithm.py:158-173]()

### Pipeline Support

TACCL algorithms can be pipelined, allowing different chunks to be processed in overlapping steps. The `is_pipelined` method checks if an algorithm uses pipelining based on the instance configuration. When pipelining is enabled, bandwidth constraint checking accounts for overlapping steps.

Sources: [taccl/algorithm.py:72-73](), [taccl/algorithm.py:136-139]()

## Integration with Other TACCL Components

### Relationship with Topologies and Collectives

The `Algorithm` class integrates with other core TACCL components:

- **Topology**: Provides the network structure, link capabilities, and bandwidth constraints
- **Collective**: Defines the communication operation (e.g., AllReduce, AllGather) through preconditions and postconditions
- **Instance**: Configures algorithm parameters such as steps, chunks, and pipelining options

```mermaid
classDiagram
    class Algorithm {
        +name: str
        +topology: Topology
        +collective: Collective
        +instance: Instance
        +steps: list[Step]
    }
    
    class Topology {
        +name: str
        +num_nodes(): int
        +bandwidth_constraints(): list
    }
    
    class Collective {
        +name: str
        +num_nodes: int
        +chunks(): list
        +ranks(): list
        +precondition(): bool
        +postcondition(): bool
    }
    
    class Instance {
        +steps: int
        +extra_rounds: int
        +chunks: int
        +pipeline: int
    }
    
    Algorithm "1" --> "1" Topology : uses
    Algorithm "1" --> "1" Collective : implements
    Algorithm "1" --> "1" Instance : configured by
```

Sources: [taccl/algorithm.py:12-22]()

### Algorithm Creation in the TACCL Workflow

The algorithm implementation fits into the broader TACCL workflow as follows:

1. User creates topology and sketch files
2. `taccl solve` command parses these files and builds topology and collective objects
3. Optimization components (routing, ordering, scheduling) generate an algorithm
4. The algorithm is validated using `check_implements`
5. The validated algorithm is serialized to JSON
6. Later, `taccl ncclize` converts the algorithm to TACCL-EF format for execution

```mermaid
sequenceDiagram
    participant User
    participant Solve as "solve command"
    participant Parser as "Input Parser"
    participant Optimizer as "Algorithm Optimizer"
    participant Algorithm as "Algorithm class"
    participant Serializer as "SCCLEncoder"
    
    User->>Solve: taccl solve --topology-file --sketch-file
    Solve->>Parser: parse_and_get_topo()
    Parser-->>Solve: topology, route_sketch
    Solve->>Optimizer: generate algorithm
    Optimizer->>Algorithm: make_implementation()
    Algorithm->>Algorithm: check_implements()
    Algorithm-->>Optimizer: validated algorithm
    Optimizer-->>Solve: algorithm
    Solve->>Serializer: encode(algorithm)
    Serializer-->>Solve: JSON serialized algorithm
    Solve-->>User: algorithm.json
```

Sources: [taccl/cli/common.py:227-364](), [taccl/algorithm.py:29-58]()

## String Representation

For debugging and display purposes, the `Algorithm` class provides a string representation that shows each step and its send operations. This representation is used when printing algorithms to the console.

Example format:
```
(step 1) chunk1:0→1, chunk2:1→0
(step 2, rounds=2) chunk1:1→2, chunk2:0→2
```

For steps with multiple rounds, the representation includes the round count.

Sources: [taccl/algorithm.py:158-173]()

## Serialization and Deserialization

TACCL algorithms can be serialized to JSON files and later deserialized. This allows algorithms to be saved, shared, and loaded for further processing or execution. The serialization process is handled by the `SCCLEncoder` class, which converts algorithm objects to JSON and back.

The serialized representation preserves all essential algorithm properties, including steps, rounds, and send operations. Files produced during serialization typically use the `.sccl.json` extension.

Sources: [taccl/cli/common.py:87-92](), [taccl/cli/common.py:126-131]()

---

