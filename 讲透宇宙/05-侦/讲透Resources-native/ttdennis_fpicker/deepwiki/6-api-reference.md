<!-- source: DeepWiki mcp.deepwiki.com · repo ttdennis/fpicker · page 6 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fpicker.c](fpicker.c)
- [fpicker.h](fpicker.h)
- [harness/fuzzer.js](harness/fuzzer.js)

</details>



This document provides a comprehensive reference of the core APIs for fpicker, a Frida-based fuzzing suite. It covers the essential data structures, C interfaces, and JavaScript APIs that developers need to understand when extending or customizing fpicker. For information on creating custom fuzzing harnesses, see [Creating Fuzzing Harnesses](#4). For detailed examples, see [Examples](#5).

## Core Data Structures

The fpicker system relies on several key data structures that control its configuration, execution state, and communication between components.

### Fuzzer Configuration

The `fuzzer_config_t` structure defines all the configuration options for a fuzzing session:

```mermaid
classDiagram
    class fuzzer_config_t {
        +fuzzer_mode_t fuzzer_mode
        +coverage_mode_t coverage_mode
        +standalone_mutator_t standalone_mutator
        +communication_mode_t communication_mode
        +input_mode_t input_mode
        +exec_mode_t exec_mode
        +device_t device
        +bool verbose
        +char* process_name
        +char** spawn_argv
        +int spawn_argc
        +char* command
        +char* custom_mutator_cmd
        +char* agent_path
        +uint32_t fuzzer_timeout
        +uint32_t fuzzer_sleep
        +uint64_t seed
        +char* corpus_dir
        +char* out_dir
        +bool metrics
    }
```

Key configuration fields include:

| Field | Type | Description |
|-------|------|-------------|
| `fuzzer_mode` | `fuzzer_mode_t` | Specifies the fuzzing mode: AFL, standalone active, or standalone passive |
| `coverage_mode` | `coverage_mode_t` | Coverage collection method: AFL bitmap or Stalker summary |
| `communication_mode` | `communication_mode_t` | Communication mechanism: shared memory (SHM) or message-based (SEND) |
| `input_mode` | `input_mode_t` | How input is provided: in-process or via command line |
| `device` | `device_t` | Target device type: local, USB, or remote |
| `agent_path` | `char*` | Path to the JavaScript agent script |
| `corpus_dir` | `char*` | Directory containing input corpus files |
| `out_dir` | `char*` | Directory for storing output files |

Sources: [fpicker.h:80-111]()

### Fuzzer State

The `fuzzer_state_t` structure maintains the runtime state of the fuzzer:

```mermaid
classDiagram
    class fuzzer_state_t {
        +fuzzer_config_t* config
        +FridaSession* session
        +FridaDevice* frida_device
        +FridaScript* script
        +pid_t target_pid
        +char* agent_code
        +char* send_buf
        +size_t req_id
        +bool exec_finished
        +int32_t exec_ret_status
        +char* shm_id
        +communication_map_t* commap
        +sem_t* iteration_sem
        +sem_t* exec_sem
        +corpus_entry_t* corpus
        +corpus_entry_t* last_corpus
        +size_t corpus_count
        +coverage_t coverage
        +coverage_t* last_coverage
    }
```

This structure tracks all the runtime information needed during a fuzzing session, including:

- Frida-related objects (session, device, script)
- Communication channels (shared memory, semaphores)
- Corpus and coverage information
- Execution state

Sources: [fpicker.h:159-213]()

### Communication Structures

The `communication_map_t` structure facilitates communication between the fuzzer and the target process:

```mermaid
classDiagram
    class communication_map_t {
        +uint64_t state_flag
        +uint64_t payload_len
        +char sem_name[16]
        +char payload[]
    }
```

The structure contains:
- `state_flag`: Indicates the current state of communication
- `payload_len`: The length of the payload data
- `sem_name`: Name of the semaphore for synchronization
- `payload`: The variable-length payload buffer

Sources: [fpicker.h:113-120]()

### Coverage and Corpus

fpicker uses the following structures for tracking coverage and managing the corpus:

```mermaid
classDiagram
    class corpus_entry_t {
        +uint8_t* data
        +size_t length
        +char* name
        +uint8_t exclusion_factor
        +bool excluded
        +corpus_entry_t* next
    }
    
    class basic_block_t {
        +uint64_t start
        +uint64_t end
    }
    
    class coverage_t {
        +basic_block_t* basic_blocks
        +size_t basic_block_count
    }
    
    coverage_t o-- basic_block_t : contains
    corpus_entry_t --> corpus_entry_t : linked-list
```

- `corpus_entry_t`: Represents an entry in the corpus, with a linked-list structure
- `basic_block_t`: Defines a basic block in the target program's code
- `coverage_t`: Aggregates basic blocks for coverage tracking

Sources: [fpicker.h:126-143]()

## C API Functions

### Initialization Functions

These functions handle the initialization and setup of the fuzzer:

```mermaid
flowchart TD
    A["parse_args(argc, argv)"] --> B["check_config(config)"]
    B --> C["spawn_or_attach(fstate)"]
    C --> D["inject_frida_script(fstate)"]
    D --> E["harness_prepare(fstate)"]
```

| Function | Description |
|----------|-------------|
| `parse_args` | Parses command-line arguments to create a fuzzer configuration |
| `check_config` | Validates the configuration for consistency |
| `spawn_or_attach` | Creates or attaches to the target process |
| `inject_frida_script` | Injects the JavaScript fuzzer script into the target |
| `harness_prepare` | Prepares the fuzzing harness for execution |

Sources: [fpicker.c:204-508]()

### Fuzzing Mode Functions

fpicker supports three main fuzzing modes, each with its own control function:

```mermaid
flowchart TD
    A["main()"] --> B{"fuzzer_mode?"}
    B -->|"FUZZER_MODE_AFL"| C["run_forkserver(fstate)"]
    B -->|"FUZZER_MODE_STANDALONE_ACTIVE"| D["run_standalone_active(fstate)"]
    B -->|"FUZZER_MODE_STANDALONE_PASSIVE"| E["run_standalone_passive(fstate)"]
```

| Function | Description |
|----------|-------------|
| `run_forkserver` | Runs the AFL compatibility mode, acting as a proxy to AFL++ |
| `run_standalone_active` | Actively generates mutations and collects coverage independently |
| `run_standalone_passive` | Passively monitors function calls and collects corpus entries |

Sources: [fpicker.c:522-631](), [fpicker.h:223-228]()

### Communication Functions

These functions manage communication between the fuzzer and the target process:

| Function | Description |
|----------|-------------|
| `create_communication_map` | Creates shared memory for communication |
| `do_fuzz_iteration` | Performs a single fuzzing iteration |
| `on_message` | Handles messages from the Frida script |
| `on_detached` | Handles Frida session detachment events |

Sources: [fpicker.h:234-238]()

## JavaScript API

The JavaScript API is built around the `Fuzzer` class, which provides the foundation for creating custom fuzzing harnesses.

### Fuzzer Class Overview

```mermaid
classDiagram
    class Fuzzer {
        -module
        -target_function_addr
        -target_function
        -platform
        -communication_mode
        -fuzzer_mode
        +constructor(module, target_function_addr, target_function)
        +prepare()
        +fuzz(payload, len)
        +isReady()
        +passiveCallback(args)
        +sendPassiveCorpus(data, len)
        -_function_setup()
        -_rpc_setup()
        -_exception_setup()
        -_stalker_setup()
    }
```

The `Fuzzer` class serves as a base class that custom fuzzing harnesses extend. It handles:

- Setting up Frida Stalker instrumentation
- Managing communication with the fpicker process
- Providing hooks for customization

Sources: [harness/fuzzer.js:7-386]()

### Key Methods

| Method | Description |
|--------|-------------|
| `constructor(module, target_function_addr, target_function)` | Initializes the fuzzer with the target function information |
| `prepare()` | Placeholder for setup code, to be overridden by custom implementations |
| `fuzz(payload, len)` | Placeholder for fuzzing logic, to be overridden by custom implementations |
| `passiveCallback(args)` | Called in passive mode when the target function is invoked |
| `sendPassiveCorpus(data, len)` | Sends discovered corpus entries back to fpicker in passive mode |

The JavaScript harness interacts with the target using these communication methods:

```mermaid
sequenceDiagram
    participant Fpicker as "fpicker C Process"
    participant JSFuzzer as "JavaScript Fuzzer"
    participant Target as "Target Function"
    
    Note over Fpicker,JSFuzzer: SHM Communication Mode
    Fpicker->>JSFuzzer: Write payload to shared memory
    Fpicker->>JSFuzzer: Signal exec_sem
    JSFuzzer->>Target: Call with payload
    Target->>JSFuzzer: Return result
    JSFuzzer->>Fpicker: Signal iteration_sem
    
    Note over Fpicker,JSFuzzer: SEND Communication Mode
    Fpicker->>JSFuzzer: Send payload via message
    JSFuzzer->>Target: Call with payload
    Target->>JSFuzzer: Return result
    JSFuzzer->>Fpicker: Send coverage via message
```

Sources: [harness/fuzzer.js:257-282]()

### Creating Custom Harnesses

To create a custom fuzzing harness, you need to extend the `Fuzzer` class and implement at minimum:

1. The `prepare()` method to set up your environment
2. The `fuzz(payload, len)` method to invoke the target function with the provided payload

In passive mode, you should also implement:

1. The `passiveCallback(args)` method to process function arguments
2. Call `sendPassiveCorpus(data, len)` to report interesting inputs

Sources: [harness/fuzzer.js:259-269]()

## API Usage Flow

The following diagram illustrates the typical flow of API calls when using fpicker:

```mermaid
flowchart TD
    subgraph "C Process"
        A["parse_args()"] --> B["spawn_or_attach()"]
        B --> C["inject_frida_script()"]
        C --> D["harness_prepare()"]
        D --> E{"fuzzer_mode?"}
        E -->|"AFL"| F["run_forkserver()"]
        E -->|"Standalone Active"| G["run_standalone_active()"]
        E -->|"Standalone Passive"| H["run_standalone_passive()"]
        F & G & H --> I["do_fuzz_iteration()"]
    end
    
    subgraph "JavaScript Harness"
        J["Fuzzer constructor"] --> K["prepareInternal()"]
        K --> L["prepare()"]
        L --> M["_stalker_setup()"]
        M --> N["fuzz(payload, len)"]
        N --> O["Target Function"]
        P["Coverage Collection"]
    end
    
    C -.-> J
    I -.-> N
    O -.-> P
    P -.-> I
```

This diagram shows how the C and JavaScript components interact during a fuzzing session, from initialization through execution and coverage collection.

Sources: [fpicker.c:522-631](), [harness/fuzzer.js:343-385]()

## Communication Protocol

The following diagram details the communication protocol between the main fpicker process and the JavaScript harness:

```mermaid
sequenceDiagram
    participant Fpicker as "fpicker C Process"
    participant Frida as "Frida Framework" 
    participant JSFuzzer as "JavaScript Fuzzer"
    participant Target as "Target Function"
    
    Fpicker->>Frida: inject_frida_script()
    Frida->>JSFuzzer: Load script
    JSFuzzer->>Fpicker: {"type": "_fpicker_ready", "data": maps}
    
    alt SHM Communication Mode
        Fpicker->>JSFuzzer: Write payload to shared memory
        Fpicker->>JSFuzzer: sem_post(exec_sem)
        JSFuzzer->>Target: fuzz(payload, len)
        Target->>JSFuzzer: Return result
        JSFuzzer->>Fpicker: Write coverage to shared memory
        JSFuzzer->>Fpicker: sem_post(iteration_sem)
    else SEND Communication Mode
        Fpicker->>JSFuzzer: Send payload via RPC
        JSFuzzer->>Target: fuzz(payload, len)
        Target->>JSFuzzer: Return result
        JSFuzzer->>Fpicker: Send coverage via message
    end
    
    alt Passive Mode
        Target->>JSFuzzer: Function called naturally
        JSFuzzer->>JSFuzzer: passiveCallback(args)
        JSFuzzer->>Fpicker: sendPassiveCorpus(data, len)
    end
```

This sequence diagram illustrates the communication patterns for different modes of operation, showing how payloads and coverage information are exchanged between components.

Sources: [harness/fuzzer.js:319-342](), [harness/fuzzer.js:274-282]()

---

