<!-- source: DeepWiki mcp.deepwiki.com · repo ttdennis/fpicker · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fpicker.c](fpicker.c)
- [fpicker.h](fpicker.h)

</details>



This document describes the high-level architecture of fpicker, explaining its main components and how they interact. It provides an overview of the system design, communication mechanisms, and data structures that form the foundation of this Frida-based fuzzing suite. For specific information about fuzzing modes, see [Fuzzing Modes](#2.1). For details on communication mechanisms, see [Communication Mechanisms](#2.2).

## System Overview

fpicker is built around a core fuzzer that leverages the Frida instrumentation framework to perform dynamic instrumentation of target processes for fuzzing purposes. The architecture follows a modular design that supports multiple operational modes, input methods, and communication channels.

```mermaid
graph TD
    subgraph "fpicker Core"
        FuzzerCore["Fuzzer Core"] --- FuzzerState["fuzzer_state_t"]
        FuzzerCore --- Config["fuzzer_config_t"]
        FuzzerCore --- Communication["Communication Mechanisms"]
    end
    
    subgraph "Frida Framework"
        FridaSession["FridaSession"] --- FridaDevice["FridaDevice"]
        FridaSession --- FridaScript["FridaScript"]
    end
    
    subgraph "JavaScript Harness"
        JSFuzzer["Fuzzer Class"] --- StalkerInst["Stalker Instrumentation"]
        JSFuzzer --- TargetCall["Target Function Call"]
    end
    
    FuzzerCore --- FridaSession
    FridaScript --- JSFuzzer
    Communication --- SHMMode["Shared Memory Mode"]
    Communication --- SendMode["Send Mode (RPC)"]
    
    subgraph "Target Process"
        TargetCall --- FunctionUnderTest["Function Under Test"]
    end
    
    subgraph "Coverage Collection"
        StalkerInst --- CoverageSummary["Stalker Summary"]
        StalkerInst --- AFLBitmap["AFL Bitmap"]
    end
    
    subgraph "Operational Modes"
        FuzzerCore --- AFLMode["AFL++ Mode"]
        FuzzerCore --- StandaloneActive["Standalone Active Mode"]
        FuzzerCore --- StandalonePassive["Standalone Passive Mode"]
    end
```

Sources: [fpicker.h:42-46](), [fpicker.h:159-213](), [README.md:177-199]()

## Core Components

fpicker's architecture is built around several key components that work together to provide a flexible fuzzing framework.

### Fuzzer Core

The fuzzer core is responsible for orchestrating the fuzzing process. It manages the configuration, maintains state, handles communication with the target process, and implements different fuzzing strategies. The core is primarily implemented in C and interacts with the Frida framework for instrumentation.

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
        +char* agent_path
        +char* corpus_dir
        +char* out_dir
        +uint32_t fuzzer_timeout
    }
    
    class fuzzer_state_t {
        +fuzzer_config_t* config
        +FridaSession* session
        +FridaDevice* frida_device
        +FridaScript* script
        +pid_t target_pid
        +char* agent_code
        +communication_map_t* commap
        +sem_t* iteration_sem
        +sem_t* exec_sem
        +corpus_entry_t* corpus
        +coverage_t coverage
    }
    
    fuzzer_state_t --> fuzzer_config_t: contains
    fuzzer_state_t --> "FridaSession": contains
    fuzzer_state_t --> "FridaDevice": contains
    fuzzer_state_t --> "FridaScript": contains
```

Sources: [fpicker.h:80-111](), [fpicker.h:159-213]()

### JavaScript Harness

The JavaScript harness runs inside the target process through Frida injection. It's responsible for:
1. Setting up instrumentation using Frida Stalker
2. Calling the target function with the fuzzing input
3. Collecting coverage information
4. Communicating results back to the fuzzer core

The harness is built around a base `Fuzzer` class that can be extended to create custom fuzzing harnesses for specific targets.

```mermaid
classDiagram
    class Fuzzer {
        +constructor(name, function_addr, native_function)
        +prepare()
        +fuzz(payload, len)
        +passiveCallback(args)
        +sendPassiveCorpus(data, len)
    }
    
    class CustomFuzzer {
        +constructor()
        +prepare()
        +fuzz(payload, len)
    }
    
    Fuzzer <|-- CustomFuzzer: extends
```

Sources: [README.md:95-144]()

## Operational Flow

The following sequence diagram illustrates the typical operational flow during a fuzzing operation:

```mermaid
sequenceDiagram
    participant FuzzerCore as "Fuzzer Core"
    participant FridaFramework as "Frida Framework"
    participant JSHarness as "JavaScript Harness"
    participant TargetFunction as "Target Function"
    
    FuzzerCore->>FuzzerCore: Parse configuration
    FuzzerCore->>FridaFramework: Initialize Frida session
    FuzzerCore->>FridaFramework: Spawn or attach to target process
    FuzzerCore->>FridaFramework: Inject JavaScript harness
    FridaFramework->>JSHarness: Load and execute harness
    JSHarness->>JSHarness: Set up instrumentation
    JSHarness->>FuzzerCore: Signal ready
    
    alt AFL++ Mode
        FuzzerCore->>FuzzerCore: Act as AFL++ proxy
    else Standalone Active Mode
        FuzzerCore->>FuzzerCore: Generate mutation
    else Standalone Passive Mode
        FuzzerCore->>FuzzerCore: Wait for input detection
    end
    
    alt Communication Mode: SHM
        FuzzerCore->>FuzzerCore: Write payload to shared memory
        FuzzerCore->>JSHarness: Signal via semaphore
        JSHarness->>JSHarness: Read payload from shared memory
    else Communication Mode: Send
        FuzzerCore->>JSHarness: Send payload via Frida RPC
    end
    
    JSHarness->>TargetFunction: Call with test input
    TargetFunction->>JSHarness: Return result
    
    alt Communication Mode: SHM
        JSHarness->>FuzzerCore: Update coverage in shared memory
        JSHarness->>FuzzerCore: Signal via semaphore
    else Communication Mode: Send
        JSHarness->>FuzzerCore: Send coverage via Frida messaging
    end
    
    FuzzerCore->>FuzzerCore: Process coverage
    FuzzerCore->>FuzzerCore: Update corpus if new coverage
```

Sources: [fpicker.c:397-470](), [fpicker.c:472-508](), [fpicker.c:521-631]()

## Communication Architecture

fpicker supports two primary communication modes between the fuzzer core and the JavaScript harness:

### 1. Shared Memory (SHM) Mode

In SHM mode, a shared memory region is established between the fuzzer and the target process. This memory region, represented by the `communication_map_t` structure, is used to transfer payloads and coverage information. Semaphores are used for synchronization.

```mermaid
graph TD
    subgraph "Fuzzer Core"
        FuzzerCore["Fuzzer Core"]
        SHM["Shared Memory Region"]
        IterSem["Iteration Semaphore"]
        ExecSem["Execution Semaphore"]
    end
    
    subgraph "Target Process"
        JSHarness["JavaScript Harness"]
        TargetFunc["Target Function"]
    end
    
    FuzzerCore -->|"1. Write payload"| SHM
    FuzzerCore -->|"2. Post"| ExecSem
    ExecSem -->|"3. Wait"| JSHarness
    JSHarness -->|"4. Read payload"| SHM
    JSHarness -->|"5. Call"| TargetFunc
    TargetFunc -->|"6. Return"| JSHarness
    JSHarness -->|"7. Write coverage"| SHM
    JSHarness -->|"8. Post"| IterSem
    IterSem -->|"9. Wait"| FuzzerCore
    FuzzerCore -->|"10. Read coverage"| SHM
```

Sources: [fpicker.h:113-120](), [README.md:214-238]()

### 2. Send Mode (RPC)

In Send mode, Frida's messaging system is used to communicate between the fuzzer core and the JavaScript harness. The fuzzer sends the payload using Frida's RPC mechanism, and the harness sends back coverage information using Frida's send API.

This mode is more versatile but typically slower than SHM mode, especially for binary data. It's the only option when working with remote devices.

```mermaid
graph TD
    subgraph "Fuzzer Core"
        FuzzerCore["Fuzzer Core"]
        MessageHandler["Message Handler"]
    end
    
    subgraph "Target Process"
        FridaRuntime["Frida Runtime"]
        JSHarness["JavaScript Harness"]
        TargetFunc["Target Function"]
    end
    
    FuzzerCore -->|"1. Send payload via RPC"| FridaRuntime
    FridaRuntime -->|"2. Deliver payload"| JSHarness
    JSHarness -->|"3. Call"| TargetFunc
    TargetFunc -->|"4. Return"| JSHarness
    JSHarness -->|"5. Send coverage"| FridaRuntime
    FridaRuntime -->|"6. Deliver coverage"| MessageHandler
    MessageHandler -->|"7. Process coverage"| FuzzerCore
```

Sources: [README.md:214-238](), [fpicker.c:472-508]()

## Core Data Structures

The architecture of fpicker is built around several key data structures that manage configuration, state, and data flow.

### Configuration Structure

The `fuzzer_config_t` structure holds all configuration parameters for the fuzzer, including operational modes, target information, and paths to required files.

```
struct _fuzzer_config_t {
    fuzzer_mode_t fuzzer_mode;             // AFL, standalone active, or standalone passive
    coverage_mode_t coverage_mode;         // Stalker summary or AFL bitmap
    standalone_mutator_t standalone_mutator; // Mutation strategy for standalone mode
    communication_mode_t communication_mode; // SHM or Send
    input_mode_t input_mode;               // In-process or CMD
    exec_mode_t exec_mode;                 // Spawn or attach
    device_t device;                       // Local, USB, or remote
    
    bool verbose;                          // Verbose logging
    
    char *process_name;                    // Target process name
    char **spawn_argv;                     // Arguments for spawn mode
    int spawn_argc;
    
    char *command;                         // Command for CMD input mode
    char *custom_mutator_cmd;              // Command for custom mutator
    
    char *agent_path;                      // Path to JS harness
    
    uint32_t fuzzer_timeout;               // Timeout for fuzzing operations
    uint32_t fuzzer_sleep;                 // Sleep between operations
    
    uint64_t seed;                         // Random seed
    
    char* corpus_dir;                      // Input corpus directory
    char* out_dir;                         // Output directory
    
    bool metrics;                          // Enable metrics collection
}
```

Sources: [fpicker.h:80-111]()

### State Structure

The `fuzzer_state_t` structure maintains the runtime state of the fuzzer, including:
- The Frida session and related objects
- Communication channels
- Coverage information
- Corpus entries

```
struct _fuzzer_state_t {
    fuzzer_config_t *config;               // Configuration
    
    FridaSession *session;                 // Frida session
    FridaDevice *frida_device;             // Frida device
    FridaScript *script;                   // Frida script (JS harness)
    
    pid_t target_pid;                      // Target process ID
    
    char *agent_code;                      // JS harness code
    
    // Communication-related fields
    communication_map_t *commap;           // Shared memory region
    sem_t *iteration_sem;                  // Iteration semaphore
    sem_t *exec_sem;                       // Execution semaphore
    
    // Corpus and coverage
    corpus_entry_t *corpus;                // Corpus entries
    coverage_t coverage;                   // Coverage information
    
    // Various other state fields
    bool is_ready;                         // Ready state
    module_t *modules;                     // Module information
}
```

Sources: [fpicker.h:159-213]()

### Communication Map

The `communication_map_t` structure defines the layout of the shared memory region used for communication in SHM mode:

```
struct _communication_map_t {
    uint64_t state_flag;                   // State flags for synchronization
    uint64_t payload_len;                  // Length of payload
    char sem_name[16];                     // Semaphore name
    char payload[];                        // Flexible array for payload data
}
```

Sources: [fpicker.h:113-120]()

## Initialization and Setup Process

The following diagram illustrates the initialization and setup process for fpicker:

```mermaid
flowchart TD
    Start["Start fpicker"] --> ParseArgs["Parse command-line arguments"]
    ParseArgs --> CheckConfig["Check configuration validity"]
    CheckConfig --> InitFrida["Initialize Frida framework"]
    InitFrida --> FindDevice["Find appropriate Frida device"]
    
    FindDevice --> ExecMode{"Execution Mode?"}
    ExecMode -->|"Spawn"| SpawnProcess["Spawn target process"]
    ExecMode -->|"Attach"| AttachProcess["Attach to existing process"]
    
    SpawnProcess --> InjectScript["Inject JavaScript harness"]
    AttachProcess --> InjectScript
    
    InjectScript --> HarnessPrepare["Prepare harness"]
    
    HarnessPrepare --> FuzzerMode{"Fuzzer Mode?"}
    FuzzerMode -->|"AFL++"| RunForkserver["Run AFL forkserver"]
    FuzzerMode -->|"Standalone Active"| RunStandaloneActive["Run standalone active mode"]
    FuzzerMode -->|"Standalone Passive"| RunStandalonePassive["Run standalone passive mode"]
```

Sources: [fpicker.c:204-395](), [fpicker.c:397-470](), [fpicker.c:521-631]()

## Device Support

fpicker supports three types of target devices:

1. **Local**: The target process runs on the same system as fpicker
2. **USB**: The target process runs on a device connected via USB (e.g., an iPhone)
3. **Remote**: The target process runs on a remote system accessible via network

The architecture accommodates these different device types, though certain combinations of modes and device types are not supported. For example, SHM communication mode is only available for local devices.

```mermaid
graph TD
    fpicker["fpicker Core"] --- Local["Local Device"]
    fpicker --- USB["USB Device"]
    fpicker --- Remote["Remote Device"]
    
    subgraph "Local Device Capabilities"
        Local --- LocalAFL["AFL++ Mode"]
        Local --- LocalStandalone["Standalone Modes"]
        Local --- LocalSHM["SHM Communication"]
        Local --- LocalSend["Send Communication"]
    end
    
    subgraph "USB Device Capabilities"
        USB --- USBStandalone["Standalone Modes"]
        USB --- USBSend["Send Communication"]
    end
    
    subgraph "Remote Device Capabilities"
        Remote --- RemoteStandalone["Standalone Modes"]
        Remote --- RemoteSend["Send Communication"]
    end
    
    class LocalAFL,LocalStandalone,LocalSHM,LocalSend,USBStandalone,USBSend,RemoteStandalone,RemoteSend transparent
```

Sources: [fpicker.h:74-78](), [fpicker.c:102-161](), [README.md:259-284]()

## Conclusion

The architecture of fpicker is designed to be flexible and modular, supporting various fuzzing modes, input methods, and communication mechanisms. This flexibility allows it to adapt to different fuzzing scenarios and target environments.

The core components—fuzzer core, JavaScript harness, and Frida instrumentation—work together to provide a powerful platform for fuzzing applications across different devices and execution environments.

For more detailed information on specific aspects of fpicker, see the following related pages:
- [Fuzzing Modes](#2.1)
- [Communication Mechanisms](#2.2)
- [Instrumentation](#2.3)
- [Creating Fuzzing Harnesses](#4)

---

