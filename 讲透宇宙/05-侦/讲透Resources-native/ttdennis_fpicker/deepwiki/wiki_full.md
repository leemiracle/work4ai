# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/fpicker_logo.png](assets/fpicker_logo.png)

</details>



This page provides an introduction to fpicker, a Frida-based fuzzing suite designed for in-process fuzzing. Here you'll learn about the core capabilities, architecture, and supported platforms of fpicker. For detailed information about specific subsystems, please refer to the corresponding wiki pages linked throughout this document.

## What is fpicker?

fpicker is a versatile fuzzing suite that leverages the Frida instrumentation framework to enable efficient in-process fuzzing across multiple platforms. It provides different fuzzing modes to accommodate various testing scenarios, including integration with AFL++ and standalone operation.

```mermaid
graph TD
    subgraph "fpicker Core Capabilities"
        InProc["In-Process Fuzzing"]
        CrossPlat["Cross-Platform Support"]
        ModArch["Modular Architecture"]
        CovColl["Code Coverage Collection"]
        MultModes["Multiple Fuzzing Modes"]
    end
    
    InProc --> Frida["Frida Instrumentation Framework"]
    CrossPlat --> Frida
    ModArch --> Components["Core Components"]
    CovColl --> Stalker["Frida Stalker API"]
    MultModes --> AFLMode["AFL++ Integration"]
    MultModes --> StandMode["Standalone Modes"]
    
    Components --> FuzzerCore["fpicker.c/h"]
    Components --> CommMod["fp_communication.c"]
    Components --> AFLImpl["fp_afl_mode.c"]
    Components --> StandImpl["fp_standalone_mode.c"]
    Components --> JSHarness["JavaScript Harness"]
```

Sources: [README.md:1-6](), [README.md:13-18]()

## Key Features

fpicker offers several key features that distinguish it from other fuzzing tools:

1. **Multiple Fuzzing Modes:**
   - AFL++ mode: Acts as a proxy between AFL++ and the target process
   - Standalone Active mode: Performs fuzzing with internal mutation strategies
   - Standalone Passive mode: Monitors function calls and collects corpus on new coverage

2. **Flexible Input Methods:**
   - In-process fuzzing: Directly calls target functions within the process
   - Command-line input: Uses external commands to deliver fuzzing payloads

3. **Efficient Communication:**
   - Shared Memory (SHM): High-performance communication using shared memory
   - Frida Messaging (SEND): Universal communication over Frida's messaging interface

4. **Cross-Platform Support:**
   - Works on all platforms supported by Frida (macOS, Linux, iOS, Android, Windows)
   - Supports remote fuzzing via USB or network connection

5. **Instrumentation:**
   - Uses Frida's Stalker API to track code coverage
   - Optimized for performance with targeted instrumentation

Sources: [README.md:177-204](), [README.md:205-213](), [README.md:214-238]()

## System Architecture

fpicker follows a modular architecture with distinct components handling different aspects of the fuzzing process:

```mermaid
classDiagram
    class fpicker_core {
        +main()
        +configure_fuzzer()
        +run_fuzzer()
    }
    
    class fuzzer_config_t {
        +fuzzer_mode_t fuzzer_mode
        +coverage_mode_t coverage_mode
        +communication_mode_t communication_mode
        +input_mode_t input_mode
        +exec_mode_t exec_mode
    }
    
    class fuzzer_state_t {
        +fuzzer_config_t* config
        +FridaSession* session
        +FridaDevice* frida_device
        +FridaScript* script
        +pid_t target_pid
    }
    
    class fp_communication {
        +init_communication()
        +send_payload()
        +receive_coverage()
    }
    
    class fp_afl_mode {
        +run_afl_mode()
        +handle_afl_input()
    }
    
    class fp_standalone_mode {
        +run_standalone_mode()
        +mutate_input()
        +handle_coverage()
    }
    
    class JS_Fuzzer {
        +prepare()
        +fuzz()
        +passiveCallback()
    }
    
    fpicker_core --> fuzzer_config_t : configures
    fpicker_core --> fuzzer_state_t : maintains
    fpicker_core --> fp_communication : uses
    fpicker_core --> fp_afl_mode : uses in AFL mode
    fpicker_core --> fp_standalone_mode : uses in standalone mode
    fp_communication --> JS_Fuzzer : communicates with
    JS_Fuzzer --> Target_Function : calls
```

Sources: [README.md:20-29]()

## Communication Flow

The following diagram illustrates how fpicker communicates with the target process during a fuzzing operation:

```mermaid
sequenceDiagram
    participant Fuzzer as "fpicker_core"
    participant Frida as "Frida Framework"
    participant Agent as "JS Harness"
    participant Target as "Target Function"
    
    Fuzzer->>Frida: Initialize Frida session
    Frida->>Target: Inject JS Harness
    Agent->>Fuzzer: Signal ready
    
    alt SHM Communication Mode
        Fuzzer->>Agent: Write payload to shared memory
        Fuzzer->>Agent: Signal exec_sem
        Agent->>Target: Call target with payload
        Target->>Agent: Return execution result
        Agent->>Fuzzer: Update coverage in shared memory
        Agent->>Fuzzer: Signal iteration_sem
    else SEND Communication Mode
        Fuzzer->>Agent: Send payload via Frida message
        Agent->>Target: Call target with payload
        Target->>Agent: Return execution result
        Agent->>Fuzzer: Send coverage via Frida message
    end
    
    Fuzzer->>Fuzzer: Process coverage
    Fuzzer->>Fuzzer: Generate next input
```

Sources: [README.md:214-238]()

## Supported Platforms

fpicker is designed to work on all platforms supported by Frida:

| Platform | Support Level | Notes |
|----------|--------------|-------|
| macOS    | Full         | Both x86_64 and arm64 architectures |
| Linux    | Full         | Various distributions supported     |
| iOS      | Full         | Jailbroken devices and Frida Gadget |
| Android  | Full         | Via USB device connection           |
| Windows  | Experimental | Basic functionality works           |

For remote devices (over network or USB), fpicker provides special connection options. The remote device must be running a Frida server instance.

Sources: [README.md:259-284]()

## Fuzzing Modes

fpicker offers three distinct fuzzing modes, each designed for different use cases:

```mermaid
graph TD
    subgraph "fpicker_fuzzer_modes"
        AFL["AFL++ Mode\n(fp_afl_mode.c)"]
        Active["Standalone Active Mode\n(fp_standalone_mode.c)"]
        Passive["Standalone Passive Mode\n(fp_standalone_mode.c)"]
    end
    
    AFL --> AFLFork["Fork Server Model"]
    AFL --> AFLCoverage["AFL Coverage Bitmap"]
    AFL --> AFLMutation["AFL Mutation Engine"]
    
    Active --> StalkerCov["Stalker Coverage Collection"]
    Active --> Mutators["Mutation Strategies"]
    
    Mutators --> NullMutator["NULL Mutator"]
    Mutators --> RandMutator["Random Mutator"] 
    Mutators --> CmdMutator["Custom Command Mutator"]
    
    Passive --> Monitor["Function Call Monitor"]
    Passive --> CorpusCollect["New Coverage Corpus Collection"]
    
    class AFL,Active,Passive,AFLFork,AFLCoverage,AFLMutation,StalkerCov,Mutators,Monitor,CorpusCollect,NullMutator,RandMutator,CmdMutator default
```

Sources: [README.md:177-204](), [README.md:242-258]()

### AFL++ Mode

In AFL++ mode, fpicker acts as a proxy between AFL++ and the target process. It leverages AFL++'s powerful mutation engine and coverage guidance while using Frida's instrumentation capabilities to interact with the target process. This mode is ideal when you need the advanced fuzzing capabilities of AFL++ but want to target specific functions within a process.

### Standalone Active Mode

Standalone Active mode allows fpicker to operate independently, without requiring AFL++. It uses Frida's Stalker API to collect code coverage information and implements its own mutation strategies. This mode is useful in environments where AFL++ cannot be used or when you need more control over the fuzzing process.

### Standalone Passive Mode

Passive mode operates differently from the other modes. Instead of actively generating inputs, it monitors function calls in the target process and collects coverage information. When new coverage is observed, it stores both the coverage information and the input that triggered it. This mode is particularly useful for collecting a corpus of interesting inputs during normal program operation.

Sources: [README.md:177-204]()

## Getting Started

To start using fpicker, refer to the following wiki pages:

- [Building fpicker](#3) - Instructions for building on different platforms
- [Creating Fuzzing Harnesses](#4) - Guide to creating custom harnesses
- [Examples](#5) - Example implementations and use cases

For a comprehensive understanding of fpicker's architecture and components, see [Architecture](#2).

Sources: [README.md:38-52](), [README.md:95-162]()

---

# Page: Architecture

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

# Page: Fuzzing Modes

# Fuzzing Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fpicker.c](fpicker.c)
- [fpicker.h](fpicker.h)

</details>



This document provides detailed information about the different fuzzing modes supported by fpicker. It covers how each mode works, their configuration options, and provides guidance on when to use each mode. For information on communication mechanisms between fpicker and the target process, see [Communication Mechanisms](#2.2).

## Overview of Fuzzing Modes

fpicker offers three distinct fuzzing modes, each designed for different use cases:

```mermaid
graph TD
    classDef mode stroke:#333,stroke-width:2px
    
    Start["fpicker Core"] --> Modes{"Fuzzing Mode"}
    
    Modes -->|"--fuzzer-mode afl"| AFL["AFL++ Mode"]
    Modes -->|"--fuzzer-mode active"| Active["Standalone Active Mode"]
    Modes -->|"--fuzzer-mode passive"| Passive["Standalone Passive Mode"]
    
    AFL --> AFLDesc["Proxy between AFL++ and target\nUses AFL's mutation engine\nPopulates AFL coverage bitmap"]
    
    Active --> ActiveDesc["Self-contained fuzzer\nCustom mutation strategies\nStalker coverage collection"]
    
    Passive --> PassiveDesc["Monitor-only mode\nCollects coverage and inputs\nNo mutation generation"]
    
    class AFL,Active,Passive mode
```

**Diagram: Fuzzing Modes in fpicker**

Sources: [fpicker.h:42-46](), [README.md:181-199]()

## AFL++ Mode

In AFL++ mode, fpicker acts as a bridge between AFL++ (American Fuzzy Lop) and the target process. It leverages AFL++'s powerful mutation engine while using Frida's instrumentation capabilities to collect coverage information.

### How It Works

1. fpicker launches and sets up a shared memory region with AFL++
2. The Frida agent is injected into the target process
3. fpicker simulates AFL's forkserver
4. For each fuzzing iteration:
   - fpicker receives input payload from AFL++
   - The payload is delivered to the target process via the injected agent
   - The agent collects coverage information 
   - The coverage data is translated to AFL's bitmap format
   - The result is returned to AFL++

```mermaid
sequenceDiagram
    participant AFL as "AFL++"
    participant FP as "fpicker"
    participant Agent as "Frida Agent"
    participant Target as "Target Function"
    
    Note over AFL,Target: AFL++ Mode Operation Flow
    
    AFL->>FP: Initialize shared memory
    FP->>Agent: Inject agent script
    Agent->>Agent: Set up instrumentation
    
    loop For each fuzzing iteration
        AFL->>FP: Provide input payload
        FP->>Agent: Forward payload
        Agent->>Target: Execute target with payload
        Agent->>Agent: Collect coverage
        Agent->>FP: Return coverage data
        FP->>AFL: Update coverage bitmap
        AFL->>AFL: Generate next payload
    end
```

**Diagram: AFL++ Mode Operational Flow**

Sources: [fpicker.c:546-548](), [fpicker.c:618-620]()

### Configuration

To use AFL++ mode, the following is required:
- AFL++ must be installed on the system
- The `__AFL_SHM_ID` environment variable must be defined (automatically set when running with afl-fuzz)

### Example Usage

```bash
afl-fuzz -i examples/test-network/in -o ./examples/test-network/out -- \
    ./fpicker --fuzzer-mode afl -e attach -p test-network -f ./examples/test-network/harness.js
```

### Constraints and Compatibility

- AFL++ mode cannot be used with USB or remote devices
- It works with both in-process and command-line input modes
- It provides high throughput when used with shared memory communication mode

Sources: [fpicker.c:618-620](), [README.md:65-69](), [fpicker.h:223-224]()

## Standalone Active Mode

Standalone Active mode allows fpicker to operate as a self-contained fuzzer without requiring AFL++. In this mode, fpicker manages its own corpus of test cases, performs mutations, and collects coverage information.

### How It Works

1. fpicker loads the initial corpus from the provided corpus directory
2. The Frida agent is injected into the target process
3. For each fuzzing iteration:
   - fpicker selects a test case from the corpus
   - The test case is mutated using the configured mutator
   - The mutated input is delivered to the target process
   - The agent collects coverage information using Frida's Stalker
   - If new coverage is found, the input is saved to the corpus

```mermaid
flowchart TD
    Start["Initialize fpicker"] --> LoadCorpus["Load initial corpus"]
    LoadCorpus --> InjectAgent["Inject Frida agent"]
    InjectAgent --> FuzzLoop["Enter fuzzing loop"]
    
    FuzzLoop --> SelectTestCase["Select test case from corpus"]
    SelectTestCase --> Mutate["Mutate test case"]
    Mutate --> ExecuteTarget["Execute target with input"]
    ExecuteTarget --> CollectCoverage["Collect coverage data"]
    
    CollectCoverage --> NewCoverage{"New coverage?"}
    NewCoverage -->|"Yes"| SaveCorpus["Save to corpus"]
    NewCoverage -->|"No"| NextIteration["Continue to next iteration"]
    SaveCorpus --> NextIteration
    
    NextIteration --> SelectTestCase
```

**Diagram: Standalone Active Mode Operation**

Sources: [fpicker.c:620-622](), [README.md:190-193]()

### Mutation Strategies

Standalone Active mode offers three mutation strategies:

| Mutator Type | Description | Command Line Option |
|--------------|-------------|---------------------|
| Null | Does not mutate the payload (testing only) | `--standalone-mutator null` |
| Random | Simple random byte modification | `--standalone-mutator rand` |
| Custom | Uses an external command to generate mutations | `--standalone-mutator cmd --mutator-command "<cmd>"` |

Sources: [fpicker.h:53-57](), [README.md:249-257]()

### Example Usage

```bash
./fpicker --fuzzer-mode active --communication-mode shm -e attach -p server-process -f harness.js \
    -i indir -o outdir --standalone-mutator cmd --mutator-command "radamsa"
```

### Requirements and Compatibility

- Requires both input (`-i`) and output (`-o`) directories to be specified
- Compatible with both shared memory and send communication modes
- Compatible with both in-process and command-line input modes
- Can be used with local, USB, and remote devices (with limitations)

Sources: [fpicker.c:114-132](), [README.md:79-80]()

## Standalone Passive Mode

Standalone Passive mode is not a fuzzer in the traditional sense but rather a tracing and corpus collection tool. In this mode, fpicker does not generate or mutate inputs; it only monitors execution and collects coverage information.

### How It Works

1. fpicker injects the Frida agent into the target process
2. The agent sets up hooks on the specified target function
3. When the function is called:
   - The agent collects coverage information
   - If new coverage is observed, the input data that triggered it is captured
   - Both the coverage and input are stored in the output directory

```mermaid
sequenceDiagram
    participant FP as "fpicker"
    participant Agent as "Frida Agent"
    participant Target as "Target Function"
    participant External as "External Input Source"
    
    Note over FP,External: Passive Mode Operation
    
    FP->>Agent: Inject agent script
    Agent->>Target: Set up function hooks
    
    loop For each function call
        External->>Target: Send input (external)
        Target->>Target: Execute function
        Agent->>Agent: Monitor execution
        Agent->>Agent: Collect coverage
        
        alt New coverage detected
            Agent->>FP: Send input and coverage
            FP->>FP: Save to corpus
        end
    end
```

**Diagram: Standalone Passive Mode Operation**

Sources: [fpicker.c:622-624](), [README.md:195-199]()

### Example Usage

```bash
./fpicker --fuzzer-mode passive --communication-mode send -e attach -p server-process -o outdir -f harness.js
```

### Use Cases

- Capturing valid inputs during normal operation of a target application
- Building an initial corpus for future fuzzing activities
- Monitoring production systems for unexpected behaviors
- Reverse engineering protocol implementations

### Constraints and Compatibility

- Only compatible with send communication mode (not shared memory)
- Does not require an input corpus directory (collects inputs dynamically)
- Requires an output directory for storing collected corpus
- Can be used with local, USB, and remote devices

Sources: [fpicker.c:103-113](), [README.md:84-85]()

## Mode Compatibility and Configuration Matrix

The following table shows which configuration options are compatible with each fuzzing mode:

| Configuration Option | AFL++ Mode | Standalone Active | Standalone Passive |
|----------------------|------------|------------------|-------------------|
| **Communication Mode** |
| Send | ✓ | ✓ | ✓ |
| Shared Memory | ✓ | ✓ | ✗ |
| **Input Mode** |
| In-Process | ✓ | ✓ | N/A |
| Command-line | ✓ | ✓ | N/A |
| **Device Type** |
| Local | ✓ | ✓ | ✓ |
| USB | ✗ | ✓ | ✓ |
| Remote | ✗ | ✓ | ✓ |
| **Requirements** |
| Input Directory | ✓ | ✓ | ✗ |
| Output Directory | ✓ | ✓ | ✓ |

Sources: [fpicker.c:102-161](), [README.md:177-280]()

## Code Implementation Details

The fuzzing mode is specified as an enumeration in the fpicker codebase and is set via command-line arguments:

```mermaid
graph LR
    subgraph "Fuzzer Mode Selection"
        ArgParse["parse_args()"] --> FuzzerMode["fuzzer_config_t.fuzzer_mode"]
        FuzzerMode --> ModeCheck["check_config()"]
        ModeCheck --> MainLoop["main()"]
        
        MainLoop -->|"FUZZER_MODE_AFL"| RunForkserver["run_forkserver()"]
        MainLoop -->|"FUZZER_MODE_STANDALONE_ACTIVE"| RunActive["run_standalone_active()"]
        MainLoop -->|"FUZZER_MODE_STANDALONE_PASSIVE"| RunPassive["run_standalone_passive()"]
    end
```

**Diagram: Fuzzing Mode Selection Flow in Code**

Sources: [fpicker.c:247-260](), [fpicker.c:617-624]()

Each mode delegates to a specific function that implements the core logic for that mode:

- `run_forkserver()` - Implements the AFL++ mode logic
- `run_standalone_active()` - Implements the Standalone Active mode logic
- `run_standalone_passive()` - Implements the Standalone Passive mode logic

The configuration options for each mode are defined in the `fuzzer_config_t` structure and validated by the `check_config()` function to ensure compatibility.

Sources: [fpicker.h:80-111](), [fpicker.c:102-161]()

## Summary

fpicker's three fuzzing modes provide flexibility for different use cases:

1. **AFL++ Mode** leverages AFL++'s powerful mutation engine while using Frida's instrumentation for coverage collection.

2. **Standalone Active Mode** provides a self-contained fuzzing solution with customizable mutation strategies.

3. **Standalone Passive Mode** offers a way to collect real-world inputs and their coverage information without actively generating inputs.

The choice of mode depends on your specific requirements, target environment, and the type of testing you need to perform. Each mode has its strengths and limitations that should be considered when setting up a fuzzing campaign.

---

# Page: Communication Mechanisms

# Communication Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fp_communication.c](fp_communication.c)
- [fpicker.h](fpicker.h)

</details>



## Purpose and Scope

This document explains the communication mechanisms used in fpicker to transfer data between the fuzzer component and the target process being fuzzed. These mechanisms are essential for transferring fuzzing payloads to the target and collecting coverage information from the instrumented code. For information about how the target process is instrumented, see [Instrumentation](#2.3).

## Communication Modes Overview

fpicker supports two primary communication modes, defined in the `communication_mode_t` enum:

```mermaid
graph TD
    F["fpicker"] --> |"fuzzer_config_t.communication_mode"| C{"Communication Mode"}
    
    C --> |"COMMUNICATION_MODE_SHM"| SHM["Shared Memory Mode"]
    C --> |"COMMUNICATION_MODE_SEND"| S["Send Mode"]
    
    SHM --> |"create_communication_map()"| SM["Shared Memory Setup"]
    SM --> |"Platform?"| PS{"Platform"}
    PS --> |"__APPLE__"| PAS["POSIX shm_open"]
    PS --> |"Linux"| PLS["System V shmget"]
    
    SHM --> |"_open_sem()"| SEMS["Semaphores"]
    SEMS --> ESEM["exec_sem"]
    SEMS --> ISEM["iteration_sem"]
    
    S --> |"frida_script_post()"| FM["Frida Messaging"]
    FM --> |"Base64 Encoding"| B64["Base64 Payload"]
    FM --> |"JSON-RPC"| RPC["RPC Calls"]
```

Sources: [fpicker.h:59-62](), [fp_communication.c:218-266]()

## Shared Memory (SHM) Mode

In Shared Memory mode, fpicker establishes a shared memory region with the target process, allowing efficient data transfer without serialization overhead.

### Implementation

The SHM implementation varies by platform:
- **Apple platforms (macOS, iOS)**: Uses POSIX shared memory via `shm_open` and `mmap`
- **Linux**: Uses System V shared memory via `shmget` and `shmat`

The shared memory region contains a `communication_map_t` structure that holds the fuzzing payload and metadata.

### Synchronization

Two named semaphores manage synchronization between fpicker and the target:
- `exec_sem`: Signals the agent to execute the target function with the current payload
- `iteration_sem`: Signals fpicker that execution is complete and results are available

### SHM Mode Execution Flow

```mermaid
sequenceDiagram
    participant Fpicker as "fpicker"
    participant SHM as "Shared Memory (commap)"
    participant Semaphores as "Semaphores"
    participant Agent as "JS Agent"
    participant Target as "Target Function"
    
    Fpicker->>SHM: "Write payload to commap->payload"
    Fpicker->>SHM: "Set commap->payload_len"
    Fpicker->>Semaphores: "sem_post(exec_sem)"
    Note over Fpicker,Semaphores: "Signal agent to start execution"
    
    Semaphores->>Agent: "Unblock Agent"
    Agent->>SHM: "Read payload from commap->payload"
    Agent->>Target: "Execute target with payload"
    Target->>Agent: "Return execution result"
    Agent->>SHM: "Write coverage data"
    Agent->>Semaphores: "sem_post(iteration_sem)"
    Note over Agent,Semaphores: "Signal fpicker that execution is complete"
    
    Semaphores->>Fpicker: "sem_wait(iteration_sem) returns"
    Fpicker->>SHM: "Read coverage data"
    Fpicker->>Fpicker: "Process results"
```

Sources: [fp_communication.c:317-343](), [fp_communication.c:191-216]()

## Send (SEND) Mode

Send mode uses Frida's messaging capabilities to transfer data between fpicker and the target. This mode is particularly useful for remote targets, such as USB-connected devices, where shared memory is not available.

### Implementation

Send mode uses JSON-RPC calls through Frida's messaging system. Since binary data cannot be directly transmitted in JSON, it is Base64-encoded before transmission.

### Synchronization

Unlike SHM mode, Send mode uses a busy-waiting approach:
1. The fuzzer sets a volatile flag `exec_finished` to `false`
2. After sending the payload, it repeatedly checks this flag
3. The `on_message` callback sets the flag to `true` when execution completes

### SEND Mode Execution Flow

```mermaid
sequenceDiagram
    participant Fpicker as "fpicker"
    participant FridaAPI as "Frida API"
    participant Agent as "JS Agent"
    participant Target as "Target Function"
    
    Fpicker->>Fpicker: "g_base64_encode(buf, len)"
    Fpicker->>Fpicker: "Create JSON-RPC call to fuzz()"
    Fpicker->>FridaAPI: "frida_script_post(script, send_buf, NULL)"
    
    FridaAPI->>Agent: "Deliver message"
    Agent->>Agent: "Base64 decode payload"
    Agent->>Target: "Execute target with payload"
    Target->>Agent: "Return execution result"
    
    Agent->>FridaAPI: "Send coverage data via 'send' message"
    FridaAPI->>Fpicker: "Invoke on_message() callback"
    Note over FridaAPI,Fpicker: "Message sets exec_finished=true"
    
    Fpicker->>Fpicker: "_busy_wait_for_exec_finished()"
    Note over Fpicker: "Continues when exec_finished becomes true"
    Fpicker->>Fpicker: "Process results"
```

Sources: [fp_communication.c:286-315](), [fp_communication.c:268-284](), [fp_communication.c:44-149]()

## Communication Data Structures

### communication_map_t

This structure represents the shared memory layout used for SHM mode:

```mermaid
classDiagram
    class communication_map_t {
        uint64_t state_flag
        uint64_t payload_len
        char sem_name[16]
        char payload[]
    }
```

- `state_flag`: Indicates the current state of communication
- `payload_len`: Length of the fuzzing payload in bytes
- `sem_name`: Name of the semaphore used for synchronization
- `payload`: Variable-length array containing the actual fuzzing data

Sources: [fpicker.h:113-120]()

### Communication Fields in fuzzer_state_t

The fuzzer state contains several fields related to communication:

| Field | Type | Purpose |
|-------|------|---------|
| `shm_id` | `char*` | Identifier for AFL shared memory |
| `commap_fd` | `int` | File descriptor for communication map (Apple platforms) |
| `commap_id` | `char*` | Identifier for the communication map |
| `commap` | `communication_map_t*` | Pointer to the communication map in shared memory |
| `iteration_sem` | `sem_t*` | Semaphore for signaling iteration completion |
| `exec_sem` | `sem_t*` | Semaphore for signaling execution start |
| `send_buf` | `char*` | Buffer for Send mode messages |
| `req_id` | `size_t` | Request ID counter for Frida RPC calls |
| `exec_finished` | `volatile bool` | Flag indicating execution completion (for Send mode) |

Sources: [fpicker.h:159-213]()

## Integration with Input Modes

The communication mechanisms integrate with fpicker's input modes to create four possible fuzzing methods:

```mermaid
graph TD
    DFI["do_fuzz_iteration()"] --> |"fuzzer_config_t.input_mode"| IM{"Input Mode"}
    
    IM --> |"INPUT_MODE_IN_PROCESS"| IP["In-Process"]
    IM --> |"INPUT_MODE_CMD"| CMD["Command-line"]
    
    IP --> |"fuzzer_config_t.communication_mode"| IPC{"Comm Mode"}
    CMD --> |"fuzzer_config_t.communication_mode"| CMDC{"Comm Mode"}
    
    IPC --> |"COMMUNICATION_MODE_SEND"| IPS["fuzz_iteration_in_process_send()"]
    IPC --> |"COMMUNICATION_MODE_SHM"| IPSHM["fuzz_iteration_in_process_shm()"]
    
    CMDC --> |"COMMUNICATION_MODE_SEND"| CMDS["fuzz_iteration_cmd_send()"]
    CMDC --> |"COMMUNICATION_MODE_SHM"| CMDSHM["fuzz_iteration_cmd_shm()"]
    
    IPS --> FIN["Final Implementation"]
    IPSHM --> FIN
    CMDS --> FIN
    CMDSHM --> FIN
```

Sources: [fp_communication.c:400-432]()

### Input-Communication Mode Combinations

| Input Mode | Communication Mode | Implementation Function | Use Case |
|------------|-------------------|-------------------------|----------|
| In-Process | SHM | `fuzz_iteration_in_process_shm()` | Local fuzzing with direct function calls |
| In-Process | SEND | `fuzz_iteration_in_process_send()` | Remote fuzzing with direct function calls |
| Command-line | SHM | `fuzz_iteration_cmd_shm()` | Local fuzzing of command-line tools |
| Command-line | SEND | `fuzz_iteration_cmd_send()` | Remote fuzzing of command-line tools |

Sources: [fp_communication.c:286-392]()

## Message Handling

The `on_message` function processes messages from the Frida agent and performs appropriate actions:

| Message Type | Action |
|--------------|--------|
| `log` | Displays log messages from the agent |
| `send` with `"INTERCEPTOR_DONE"` | Marks execution as finished |
| `send` with coverage data | Processes coverage information |
| `send` with crash information | Sets the execution status to indicate a crash |
| `error` | Handles JavaScript errors in the agent |

The message handling system is crucial for Send mode but is also used in SHM mode for logging and error handling.

Sources: [fp_communication.c:44-149]()

## Harness Preparation

The communication mechanisms are integrated with the JavaScript agent through the `harness_prepare` function, which configures the agent with:

- Selected communication mode ("SHM" or "SEND")
- Fuzzer mode ("AFL" or "STANDALONE")
- Input mode ("IN_PROCESS" or "CMD")
- Shared memory identifiers
- Verbosity settings

```
harness_prepare(fuzzer_state_t *fstate)
  |
  +--> frida_script_post()
       |
       +--> "prepare" RPC call to agent
           |
           +--> Agent configures communication based on parameters
```

Sources: [fp_communication.c:151-189]()

## Platform-Specific Considerations

### Apple Platforms (macOS, iOS)
- Uses POSIX shared memory via `shm_open` and `mmap` 
- Requires special permissions (0777) for iOS when fuzzer runs as root and target as mobile user
- Includes support for cleaning up shared memory with `shm_unlink`

### Linux
- Uses System V shared memory via `shmget` and `shmat`
- Generally offers better performance for local fuzzing

Sources: [fp_communication.c:219-254]()

## Choosing a Communication Mode

| Scenario | Recommended Mode | Reason |
|----------|------------------|--------|
| Local fuzzing | SHM | More efficient, lower overhead |
| Remote device (USB, network) | SEND | Shared memory not available across devices |
| Limited permissions | SEND | May bypass shared memory permission issues |
| Performance-critical fuzzing | SHM | Avoids Base64 encoding/decoding overhead |

The mode is selected by setting `fuzzer_config_t.communication_mode` to either `COMMUNICATION_MODE_SHM` or `COMMUNICATION_MODE_SEND`.

Sources: [fpicker.h:59-62]()

---

# Page: Instrumentation

# Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/fuzzer.js](harness/fuzzer.js)

</details>



This page describes how fpicker instruments target processes to collect code coverage information during fuzzing. Code instrumentation is a critical component of effective fuzzing, allowing the fuzzer to understand which code paths are being executed and to discover new program behaviors.

For information about how fpicker communicates the collected coverage information back to the fuzzer, see [Communication Mechanisms](#2.2).

## Overview of Instrumentation in fpicker

fpicker relies on Frida's Stalker API to dynamically instrument target processes. Stalker is a dynamic instrumentation engine that allows code to be traced and modified at runtime. In the context of fpicker, Stalker is primarily used to track basic block execution for code coverage collection.

The instrumentation system operates differently depending on the fuzzing mode:
- In AFL++ mode: Instruments code blocks and updates a shared memory bitmap for AFL++ to process
- In Standalone mode: Collects detailed code coverage information from Stalker events

```mermaid
flowchart TD
    subgraph "Instrumentation System"
        direction TB
        fuzzer["Fuzzer Class"] -->|imports| stalker["stalker_instrumentation"]
        stalker -->|provides| transform["Transform Function"]
        fuzzer -->|configures| stalkerConfig["Stalker Configuration"]
        
        subgraph "Runtime Flow"
            direction TB
            targetFunc["Target Function"] -->|intercepted by| interceptor["Frida Interceptor"]
            interceptor -->|activates| stalkerFollow["Stalker.follow()"]
            stalkerFollow -->|uses| transform
            stalkerFollow -->|generates| events["Coverage Events"]
            events -->|processed by| onReceive["onReceive Callback"]
        end
    end
    
    fuzzer -->|sets up| interceptor
```

Sources: [harness/fuzzer.js:14-15](), [harness/fuzzer.js:129-223]()

## Instrumentation Configuration

fpicker configures Frida's Stalker with specific settings to optimize it for fuzzing:

```javascript
Stalker.trustThreshold = 3;      // Only trust translated stalker blocks after 3 executions
Stalker.queueCapacity = 0x8000;  // If queue capacity is too big, the stalker won't work
Stalker.queueDrainInterval = 1000 * 1000;
```

The `stalker_event_config` object defines which events are tracked during instrumentation:

```mermaid
classDiagram
    class "stalker_event_config" {
        call: false
        ret: false
        exec: false
        block: false
        compile: true
    }
```

This configuration focuses only on compile events, which are sufficient for basic block coverage while minimizing overhead.

Sources: [harness/fuzzer.js:44-46](), [harness/fuzzer.js:165-171]()

## User Data Structure for AFL Mode

When operating in AFL mode, fpicker uses a special user data structure to pass information to the Stalker transformation function:

```mermaid
classDiagram
    class "_user_data structure" {
        uint8_t *afl_area_ptr
        uint64_t base
        uintptr_t module_start
        uintptr_t module_end
        uintptr_t prev_loc
        void (*log)(long)
    }
```

This structure is passed to the Stalker transform function and contains:
- `afl_area_ptr`: Pointer to the AFL coverage bitmap in shared memory
- `base`: Base address of the target module
- `module_start` and `module_end`: Address range of the target module
- `prev_loc`: Previous code location (for edge coverage calculation)
- `log`: Optional debug logging function

Sources: [harness/fuzzer.js:130-153]()

## Instrumentation Process Flow

The instrumentation process begins when the target function is called and consists of the following steps:

```mermaid
sequenceDiagram
    participant Target as "Target Process"
    participant Interceptor as "Frida Interceptor"
    participant Stalker as "Frida Stalker"
    participant Transform as "Transform Function"
    participant Fuzzer as "fpicker Fuzzer"
    
    Target->>Interceptor: Call target function
    Interceptor->>Fuzzer: onEnter callback
    
    alt Standalone Mode
        Fuzzer->>Fuzzer: passiveCallback(args)
        Fuzzer->>Stalker: follow with onReceive
        Stalker-->>Fuzzer: Send stalker_events
    else AFL Mode
        Fuzzer->>Stalker: follow with transform
        Stalker->>Transform: Pass basic blocks
        Transform-->>Transform: Instrument for coverage
    end
    
    Target->>Interceptor: Function returns
    Interceptor->>Fuzzer: onLeave callback
    Fuzzer->>Stalker: unfollow() and flush()
    
    alt SEND Communication Mode
        Fuzzer->>Target: send coverage data
    else SHM Communication Mode
        Fuzzer->>Fuzzer: Write coverage to commap
        Fuzzer->>Fuzzer: sem_post(iteration_sem)
    end
```

Sources: [harness/fuzzer.js:172-223]()

## Mode-Specific Instrumentation

fpicker's instrumentation behavior differs significantly between AFL and Standalone modes:

| Aspect | AFL Mode | Standalone Mode |
|--------|----------|----------------|
| Coverage Collection | Updates AFL bitmap directly | Collects Stalker events |
| Transformation | Uses `stalker_instrumentation.transform` | No transform, uses `onReceive` |
| User Data | Passes `_user_data` structure | Not used |
| Data Processing | Bitmap-based edge coverage | JSON representation of basic blocks |

### AFL Mode Instrumentation

In AFL mode, fpicker follows the target function's execution with a transform function that instruments basic blocks to update the AFL coverage bitmap:

```javascript
Stalker.follow({
    events: stalker_event_config,
    transform: self.stalker_instrumentation.transform,
    data: ptr(_user_data),
});
```

The transform function (defined in stalker-instrumentation.js) inserts instrumentation instructions at each basic block to track edge coverage in the format expected by AFL.

Sources: [harness/fuzzer.js:184-189]()

### Standalone Mode Instrumentation

In Standalone mode, fpicker collects complete Stalker events for detailed coverage analysis:

```javascript
Stalker.follow({
    events: stalker_event_config,
    onReceive: function (events) {
        self.stalker_events = Stalker.parse(events, {stringify: false, annotate: false});
    }
});
```

These events are then processed and can be either:
1. Sent back to the fuzzer via Frida messaging (`send({"type": "_fpicker_coverage", "data": self.stalker_events})`)
2. Written to shared memory (`commap.add(32).writeUtf8String(JSON.stringify(self.stalker_events))`)

Sources: [harness/fuzzer.js:175-183](), [harness/fuzzer.js:201-217]()

## Stalker Optimization Techniques

fpicker implements several optimization techniques to improve the performance of instrumentation:

1. **Module Exclusion**: Excludes all modules except the target module from instrumentation to reduce overhead:

```javascript
for (let map in this.maps) {
    if (this.maps[map].name != this.module) {
        Stalker.exclude(this.maps[map]);
    }
}
```

2. **Garbage Collection**: Periodically calls `Stalker.garbageCollect()` to prevent memory leaks:

```javascript
if (self.gc_counter > 300) {
    Stalker.garbageCollect();
    self.gc_counter = 0;
}
self.gc_counter++;
```

3. **Minimal Event Configuration**: Only tracks compile events, ignoring call, ret, exec, and block events

Sources: [harness/fuzzer.js:156-162](), [harness/fuzzer.js:195-199]()

## Integration with Frida Interceptor

fpicker uses Frida's Interceptor to attach to the target function and apply Stalker instrumentation:

```mermaid
flowchart LR
    subgraph "Target Process"
        targetFn["Target Function"]
    end
    
    subgraph "fpicker Instrumentation"
        interceptor["Frida Interceptor"] -->|onEnter| stalker["Stalker.follow()"]
        targetFn -->|called| interceptor
        interceptor -->|onLeave| cleanup["Stalker.unfollow()"]
        cleanup -->|coverage data| communication["Coverage Communication"]
    end
    
    communication -->|SHM| sem["sem_post(iteration_sem)"]
    communication -->|SEND| msg["send(_fpicker_coverage)"]
```

The interceptor is set up during the `_stalker_setup()` method and captures the execution before and after the target function is called.

Sources: [harness/fuzzer.js:172-223]()

## Handling Exceptions During Instrumentation

fpicker sets up an exception handler to catch crashes that occur during the instrumented execution:

```javascript
Process.setExceptionHandler(function (details) {
    send(JSON.stringify({
        "event": "crash",
        "err": details,
        "stacktrace": Thread.backtrace(details.context, Backtracer.ACCURATE).map(DebugSymbol.fromAddress).join('\n'),
        "base": self.base,
    }));
});
```

This allows fpicker to detect and report crashes in the target process, which is crucial for bug discovery during fuzzing.

Sources: [harness/fuzzer.js:117-127]()

## Passive Fuzzing Mode Instrumentation

In passive fuzzing mode, the instrumentation is also used to capture function arguments, which can be extracted in the `passiveCallback` method:

```javascript
if (self.fuzzer_mode == "STANDALONE") {
    // call passive callback so that the fuzzer script can extract the payload and send it back
    self.passiveCallback(args);
    // ... instrumentation setup ...
}
```

This allows fpicker to monitor real function calls and extract inputs that can be added to the fuzzing corpus.

Sources: [harness/fuzzer.js:175-177](), [harness/fuzzer.js:268-273]()

## Summary

fpicker's instrumentation system leverages Frida's Stalker API to dynamically track code execution in target processes. It operates differently based on the fuzzing mode, with specialized handling for AFL++ integration and standalone operation. The system is optimized for performance through module exclusion, targeted event tracking, and periodic garbage collection.

The collected coverage information is a crucial feedback mechanism that guides the fuzzing process, allowing fpicker to discover new code paths and potential vulnerabilities in the target application.

---

# Page: Building fpicker

# Building fpicker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [update_frida_version.sh](update_frida_version.sh)

</details>



This page provides detailed instructions for building fpicker, a Frida-based fuzzing suite, on different supported platforms (macOS, Linux, and iOS). For information about the architecture and design of fpicker, see [Architecture](#2).

## Prerequisites

Before building fpicker, ensure you have the following prerequisites installed on your system:

- **C Compiler**: clang (default) or gcc
- **Build Tools**: make, wget/curl
- **Optional**: xcrun (for macOS/iOS builds)
- **Disk Space**: ~50MB for the Frida DevKit and build artifacts

## Build Process Overview

The fpicker build process involves downloading the Frida Core DevKit, extracting it, and then compiling the source code with platform-specific settings.

```mermaid
flowchart TD
    A["make fpicker-{platform}"]
    B["Download Frida DevKit"]
    C["Extract Frida DevKit"]
    D["Copy libfrida-core.a and frida-core.h"]
    E["Compile fpicker"]
    F["fpicker binary"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "setup-devkit target"
    B
    C
    D
    end
```

Sources: [Makefile:36-70]()

## Building for Different Platforms

fpicker supports three platforms: macOS, Linux, and iOS. The build process is slightly different for each platform.

### Building for macOS

To build fpicker for macOS:

```
make fpicker-macos
```

This will:
1. Download the Frida Core DevKit for macOS
2. Extract and set up the DevKit
3. Build fpicker with macOS-specific settings

#### macOS-Specific Build Details

```mermaid
flowchart LR
    A["fpicker sources"]
    B["Frida Core DevKit"]
    C["macOS Frameworks"]
    D["fpicker binary"]
    
    A --> D
    B --> D
    C --> D
    
    subgraph "macOS Frameworks"
    C1["Foundation"]
    C2["CoreGraphics"]
    C3["AppKit"]
    C4["IOKit"]
    C5["Security"]
    end
    
    C1 --- C
    C2 --- C
    C3 --- C
    C4 --- C
    C5 --- C
```

The macOS build:
- Uses `xcrun -r clang` as the compiler
- Links against additional macOS frameworks (Foundation, CoreGraphics, AppKit, IOKit, Security)
- Includes the BSM library (`-lbsm`)

Sources: [Makefile:10-15]()

### Building for Linux

To build fpicker for Linux:

```
make fpicker-linux
```

This will:
1. Download the Frida Core DevKit for Linux
2. Extract and set up the DevKit
3. Build fpicker with Linux-specific settings

#### Linux-Specific Build Details

```mermaid
flowchart LR
    A["fpicker sources"]
    B["Frida Core DevKit"]
    C["Linux Libraries"]
    D["fpicker binary"]
    
    A --> D
    B --> D
    C --> D
    
    subgraph "Linux-specific flags"
    C1["librt"]
    C2["--export-dynamic"]
    C3["--gc-sections"]
    C4["-z noexecstack"]
    end
    
    C1 --- C
    C2 --- C
    C3 --- C
    C4 --- C
```

The Linux build:
- Uses the default compiler (clang or gcc)
- Links against librt (`-lrt`)
- Uses additional linker flags for security and optimization (`--export-dynamic --gc-sections,-z,noexecstack`)

Sources: [Makefile:17-20]()

### Building for iOS

To build fpicker for iOS:

```
make fpicker-ios
```

This will:
1. Download the Frida Core DevKit for iOS (arm64)
2. Extract and set up the DevKit
3. Build fpicker with iOS-specific settings

#### iOS-Specific Build Details

```mermaid
flowchart LR
    A["fpicker sources"]
    B["Frida Core DevKit"]
    C["iOS Frameworks"]
    D["fpicker binary"]
    
    A --> D
    B --> D
    C --> D
    
    subgraph "iOS Frameworks"
    C1["Foundation"]
    C2["CoreGraphics"]
    C3["UIKit"]
    C4["IOKit"]
    C5["Security"]
    end
    
    C1 --- C
    C2 --- C
    C3 --- C
    C4 --- C
    C5 --- C
```

The iOS build:
- Targets arm64 architecture
- Uses `xcrun -sdk iphoneos -r clang` as the compiler
- Links against iOS frameworks (Foundation, CoreGraphics, UIKit, IOKit, Security)
- Adds `-arch arm64` to the linker flags

Sources: [Makefile:22-28]()

## Frida DevKit Management

The build process manages the Frida Core DevKit automatically. The version is specified in the Makefile.

### Frida DevKit Download and Setup

The build process will:
1. Check if the DevKit tarball exists
2. Download it if necessary
3. Extract it to a directory named `frida-devkit-{os}-{arch}`
4. Copy the necessary files (`libfrida-core.a` and `frida-core.h`) to the project root

```mermaid
flowchart TD
    A["Check for DevKit tarball"]
    B["Download DevKit"]
    C["Check for extracted DevKit"]
    D["Extract DevKit"]
    E["Copy libfrida-core.a and frida-core.h"]
    
    A -->|Not found| B
    A -->|Found| C
    B --> C
    C -->|Not found| D
    C -->|Found| E
    D --> E
```

Sources: [Makefile:36-70]()

### Updating the Frida Version

The Frida version used by fpicker can be updated using the `update_frida_version.sh` script:

```
./update_frida_version.sh
```

This script:
1. Checks the current Frida version in the Makefile
2. Queries the latest Frida version from the GitHub releases page
3. Updates the Makefile if a newer version is available

Sources: [update_frida_version.sh:1-20]()

## Build Output

Upon successful build, you will find the `fpicker` binary in the project root directory. The following build artifacts are also created:

| Artifact | Description |
|----------|-------------|
| `fpicker` | The main executable binary |
| `fpicker.dSYM` | Debug symbols (on macOS) |
| `libfrida-core.a` | Frida Core static library |
| `frida-core.h` | Frida Core header file |
| `frida-devkit-*` | Directory containing the extracted DevKit |

Sources: [.gitignore:1-33](), [Makefile:75-77]()

## Cleaning Up

To clean up build artifacts:

```
make clean
```

This removes:
- The fpicker binary
- Debug symbols
- Frida DevKit files
- Downloaded tarballs
- Extracted libraries and headers

Sources: [Makefile:75-77]()

## Compiler Flags and Optimization

fpicker is built with the following compiler flags across all platforms:

```
-fPIC -ffunction-sections -fdata-sections -Wall -Os -pipe -g3
```

These flags:
- Enable position-independent code (`-fPIC`)
- Optimize for code size (`-Os`)
- Enable section-based code organization (`-ffunction-sections -fdata-sections`)
- Enable all warnings (`-Wall`)
- Include debug information (`-g3`)

Sources: [Makefile:7]()

## Troubleshooting

### Common Build Issues

1. **DevKit Download Failure**
   - Ensure your internet connection is working
   - Verify that the specified Frida version exists
   - Check if your platform is supported by Frida

2. **Compiler Not Found**
   - Ensure clang (or the specified compiler) is installed
   - For macOS/iOS builds, ensure Xcode and Command Line Tools are installed

3. **Missing Libraries or Frameworks**
   - Install development packages for required libraries
   - For macOS/iOS, ensure Xcode is properly installed

If you encounter issues not addressed here, consider checking the detailed build logs for specific error messages.

---

# Page: Creating Fuzzing Harnesses

# Creating Fuzzing Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/test/test-fuzzer.js](examples/test/test-fuzzer.js)
- [harness/fuzzer.js](harness/fuzzer.js)

</details>



This document explains how to create custom fuzzing harnesses for fpicker, which are essential JavaScript components required to interface with target functions. For information about executing these harnesses, see [Building fpicker](#3) and for example implementations, see [Examples](#5).

## 1. Fuzzing Harness Overview

A fuzzing harness in fpicker is a JavaScript file that defines how the fuzzer interacts with the target function. Each harness extends the base `Fuzzer` class and implements the necessary methods to locate and call the target function, process inputs, and handle results.

```mermaid
flowchart TD
    subgraph "Fuzzing Harness Components"
        baseClass["Base Fuzzer Class"]
        customFuzzer["Custom Fuzzer Implementation"]
        targetFunction["Target Function"]
        
        baseClass -->|"extends"| customFuzzer
        customFuzzer -->|"calls"| targetFunction
    end
    
    subgraph "Harness Methods"
        constructor["constructor()"]
        prepare["prepare()"]
        fuzz["fuzz(payload, len)"]
        passive["passiveCallback(args)"]
    end
    
    customFuzzer --- constructor
    customFuzzer --- prepare
    customFuzzer --- fuzz
    customFuzzer --- passive
```

Sources: [README.md:95-175](), [harness/fuzzer.js:7-59]()

## 2. Creating a Basic Harness

A basic fuzzing harness requires:
1. Importing the base `Fuzzer` class 
2. Extending the class with a custom implementation
3. Implementing required methods
4. Exporting the fuzzer instance

Here's the minimum structure of a harness:

```mermaid
classDiagram
    class Fuzzer {
        +constructor(module, target_function_addr, target_function)
        +prepare()
        +fuzz(payload, len)
        +passiveCallback(args)
        +sendPassiveCorpus(data, len)
    }
    
    class CustomFuzzer {
        +constructor()
        +prepare()
        +fuzz(payload, len)
        +passiveCallback(args)~optional~
    }
    
    Fuzzer <|-- CustomFuzzer
```

Sources: [examples/test/test-fuzzer.js:1-44](), [harness/fuzzer.js:7-386]()

### 2.1 Constructor Implementation

The constructor is responsible for:
- Locating the target function in memory
- Creating a `NativeFunction` object for the target
- Passing these to the parent class constructor

```javascript
constructor() {
    // Locate the target function
    const target_addr = Module.getExportByName(null, "target_function");
    // Create a NativeFunction for calling it
    const target_func = new NativeFunction(
        target_addr,
        "void", ["pointer", "int64"]
    );
    
    // Pass the module name, function address, and NativeFunction to the base class
    super("moduleName", target_addr, target_func);
}
```

If the target function is not exported, you can find it by enumerating all symbols:

```javascript
const target_addr = Module.enumerateSymbolsSync("moduleName")
    .filter(function(o) {return o.name == "target_function";})[0].address;
```

Sources: [examples/test/test-fuzzer.js:6-26](), [README.md:101-127]()

### 2.2 Prepare Method

The `prepare` method is called once when the script is loaded into the target process. Implement this method to set up any required state or resources before fuzzing begins:

```javascript
prepare() {
    // Initialize required objects or state
    this.required_object = some_initialization_function();
    return true;
}
```

Sources: [examples/test/test-fuzzer.js:28-32](), [README.md:164-174](), [harness/fuzzer.js:259-262]()

### 2.3 Fuzz Method

The `fuzz` method is called on each fuzzing iteration and is responsible for invoking the target function with the provided payload:

```javascript
fuzz(payload, len) {
    // Call the target function with the payload
    this.target_function(payload, parseInt(len));
}
```

The payload parameter is a pointer to a memory region containing the fuzz input, and len is the length of the input.

Sources: [examples/test/test-fuzzer.js:34-39](), [README.md:134-144](), [harness/fuzzer.js:264]()

### 2.4 Passive Mode Callback

For passive mode fuzzing, implement the `passiveCallback` method to extract input data from the target function parameters:

```javascript
passiveCallback(args) {
    const len = args[1];
    const data = new Uint8Array(Memory.readByteArray(args[0], parseInt(len)));
    
    // Send the extracted data back to the fuzzer
    this.sendPassiveCorpus(data, len);
}
```

Sources: [README.md:146-161](), [harness/fuzzer.js:268-273]()

### 2.5 Exporting the Fuzzer

Finally, export the fuzzer instance so fpicker can access it:

```javascript
const fuzzer = new CustomFuzzer();
rpc.exports.fuzzer = fuzzer;
```

Sources: [examples/test/test-fuzzer.js:43-44]()

## 3. Harness Interaction Flow

The following diagram illustrates how a harness interacts with fpicker and the target process:

```mermaid
sequenceDiagram
    participant F as "fpicker"
    participant H as "Fuzzing Harness"
    participant T as "Target Function"
    
    F->>H: Load harness script
    activate H
    H->>H: Initialize fuzzer
    H->>F: Signal ready
    deactivate H
    
    F->>H: Call prepare()
    activate H
    H->>H: Set up required state
    H->>F: Return ready status
    deactivate H
    
    alt In-process Mode
        F->>H: Send payload
        activate H
        H->>T: Call target_function(payload, len)
        activate T
        T->>T: Process input
        T->>H: Return result
        deactivate T
        H->>F: Return coverage information
        deactivate H
    else Passive Mode
        F->>H: Install interceptor
        activate H
        Note over H,T: Wait for external calls
        T->>H: Function called with args
        activate T
        H->>H: Extract payload via passiveCallback
        H->>F: Send extracted payload
        T->>H: Return result
        deactivate T
        H->>F: Return coverage information
        deactivate H
    end
```

Sources: [harness/fuzzer.js:172-224](), [harness/fuzzer.js:275-342](), [harness/fuzzer.js:344-385]()

## 4. Communication Modes

fpicker supports two communication modes that affect how your harness interacts with the fuzzer:

| Mode | Description | Use Case |
|------|-------------|----------|
| SHM  | Uses shared memory and semaphores for faster communication | Local fuzzing where shared memory is supported |
| SEND | Uses Frida's messaging system | Remote devices or when shared memory isn't available |

The communication mode is set in the fpicker configuration and automatically handled by the base class, so your harness doesn't need special code for different modes.

Sources: [README.md:214-238](), [harness/fuzzer.js:343-385]()

## 5. Advanced Harness Features

### 5.1 Handling Different Input Types

For some targets, you may need to transform the raw byte payload into a more complex structure:

```javascript
fuzz(payload, len) {
    // Convert payload to a string
    const str = Memory.readUtf8String(payload, len);
    
    // Or parse as JSON
    try {
        const jsonObj = JSON.parse(str);
        this.target_function(jsonObj);
    } catch (e) {
        // Handle invalid JSON
    }
}
```

### 5.2 Memory Management

When working with complex data structures, proper memory management is important:

```javascript
fuzz(payload, len) {
    // Allocate memory for a complex structure
    const struct = Memory.alloc(32);
    
    // Fill the structure with data from the payload
    struct.writePointer(payload).add(8).writeU32(len);
    
    // Call the target function
    this.target_function(struct);
}
```

### 5.3 Custom State Management

For stateful targets, you can maintain state between fuzzing iterations:

```javascript
constructor() {
    // ... normal constructor code ...
    
    // Initialize state variables
    this.sessionState = null;
}

prepare() {
    // Create a persistent session
    this.sessionState = this.initializeSession();
    return true;
}

fuzz(payload, len) {
    // Use the session state when calling the target
    this.target_function(this.sessionState, payload, len);
}
```

## 6. Example Harness Implementation

Let's examine a complete example of a basic fuzzing harness:

```javascript
// Import the fuzzer base class
import { Fuzzer } from "../../harness/fuzzer.js";

// Extend the base class with a custom implementation
class TestFuzzer extends Fuzzer {
    constructor() {
        // Find the target function address
        const proc_fn_addr = Module.getExportByName(null, "proc_fn");
        
        // Create a NativeFunction object for calling it
        const proc_fn = new NativeFunction(
            proc_fn_addr,
            "void", ["pointer", "int64"]
        );
        
        // Call the parent constructor
        super("test", proc_fn_addr, proc_fn);
    }
    
    // Optional: set up any required state
    prepare() {
        // No preparation needed for this example
    }
    
    // Called on each fuzzing iteration
    fuzz(payload, len) {
        // Debug logging if needed
        this.debug_log(payload, len);
        
        // Call the target function
        this.target_function(payload, parseInt(len));
    }
}

// Create and export the fuzzer instance
const f = new TestFuzzer();
rpc.exports.fuzzer = f;
```

Sources: [examples/test/test-fuzzer.js:1-44]()

## 7. Platform-Specific Considerations

When creating harnesses for different platforms, be aware of the following:

| Platform | Considerations |
|----------|----------------|
| iOS      | Requires darwin-specific shared memory handling (handled by base class) |
| Android  | USB communication may require using SEND mode instead of SHM |
| Linux    | Shared memory setup may require specific permissions |
| Remote devices | Must use SEND communication mode |

Sources: [README.md:259-284](), [harness/fuzzer.js:226-237]()

## 8. Troubleshooting

Common issues when creating harnesses:

1. **Target function not found**: Verify the function name and try using `Module.enumerateSymbolsSync()` instead of `getExportByName()`.

2. **Crashes during fuzzing**: Implement proper error handling in your `fuzz` method:
   ```javascript
   fuzz(payload, len) {
       try {
           this.target_function(payload, parseInt(len));
       } catch (e) {
           this.debug_log("Error in target function:", e);
       }
   }
   ```

3. **Poor performance**: Check if you're instrumenting too much code. Limit the scope of instrumentation by selecting a more specific entry point function.

4. **No coverage detected**: Ensure the target function is actually being called and that it contains branching logic that can generate coverage information.

Sources: [harness/fuzzer.js:335-340](), [README.md:127-132]()

## 9. Best Practices

1. **Minimize instrumentation scope**: Choose the entry function carefully to avoid instrumenting unnecessary code.

2. **Handle errors gracefully**: Implement proper error handling to prevent the harness from crashing.

3. **Debug incrementally**: Use `this.debug_log()` to output debug information during development.

4. **Test with simple targets first**: Start with a simple, well-understood target before moving to complex ones.

5. **Document assumptions**: Comment your harness code to explain any assumptions about the target function's behavior.

Sources: [harness/fuzzer.js:253-257](), [README.md:127-132]()

## 10. Related Resources

For more information on specific topics:
- For examples of complete harnesses, see [Examples](#5)
- For information on fpicker modes, see [Fuzzing Modes](#2.1)
- For coverage instrumentation details, see [Instrumentation](#2.3)

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/protocol_example/README.md](examples/protocol_example/README.md)
- [examples/protocol_example/wisec21_tutorial_frida_fuzzing.pdf](examples/protocol_example/wisec21_tutorial_frida_fuzzing.pdf)

</details>



This page provides an overview of the example fuzzing harnesses included with fpicker. These examples demonstrate different use cases and implementation approaches for creating custom fuzzing targets. For information about creating your own fuzzing harnesses, see [Creating Fuzzing Harnesses](#4).

## Purpose of the Examples

The included examples serve multiple purposes:

1. Demonstrate the practical application of fpicker's fuzzing capabilities
2. Provide templates for creating custom fuzzing harnesses
3. Illustrate different fuzzing modes and configurations
4. Show techniques for instrumenting different types of targets

## Overview of Included Examples

fpicker includes three primary examples, each demonstrating different fuzzing scenarios:

| Example | Location | Description | Key Features |
|---------|----------|-------------|--------------|
| Protocol Example | `examples/protocol_example/` | Demonstrates fuzzing a simple protocol handler | - Protocol fuzzing<br>- Attaching to a running process |
| Test Network Example | `examples/test-network/` | Shows fuzzing of network-related functions | - Network function fuzzing<br>- In-process input handling |
| Basic Test Example | `examples/test/` | Provides a minimal fuzzing harness | - Simple target function<br>- Basic instrumentation setup |

Each example follows a similar structure but targets different types of functions and demonstrates different aspects of fpicker's capabilities.

Sources: [README.md:54-58](), [examples/protocol_example/README.md:1-8]()

## Example Harness Structure

All example harnesses follow a common pattern as they extend the base `Fuzzer` class provided by fpicker:

```mermaid
classDiagram
    class "Fuzzer" {
        +constructor(name, function_addr, native_function)
        +prepare()
        +fuzz(payload, len)
        +passiveCallback(args)
        +sendPassiveCorpus(data, len)
    }
    
    class "TestFuzzer" {
        +constructor()
        +fuzz(payload, len)
    }
    
    class "TestNetworkFuzzer" {
        +constructor()
        +prepare()
        +fuzz(payload, len)
    }
    
    class "ProtocolFuzzer" {
        +constructor()
        +prepare()
        +fuzz(payload, len)
    }
    
    Fuzzer <|-- TestFuzzer
    Fuzzer <|-- TestNetworkFuzzer
    Fuzzer <|-- ProtocolFuzzer
```

Each example harness consists of:
1. A JavaScript class that extends the base `Fuzzer` class
2. A constructor that identifies the target function to instrument
3. Implementation of the `fuzz` method for in-process mode
4. Optional implementation of `prepare` for setup operations
5. Optional implementation of `passiveCallback` for passive mode

Sources: [README.md:96-162]()

## Protocol Example

The Protocol Example demonstrates how to fuzz a protocol handler function in a target application. This example targets a simple server process that accepts connections and processes them through a protocol handler.

### Implementation Details

The Protocol Example:
1. Attaches to a running `protocol_example` process
2. Instruments the `protocol_handler` function
3. Sends fuzzed data to trigger the protocol handling logic
4. Collects coverage information to guide the fuzzing process

```mermaid
sequenceDiagram
    participant "AFL++" as AFL
    participant "fpicker" as FP
    participant "Protocol Harness" as PH
    participant "protocol_example" as PE
    
    AFL->>FP: Generate test case
    FP->>PH: Inject harness script
    FP->>PH: Send payload
    PH->>PE: Call protocol_handler()
    PE-->>PH: Return execution result
    PH->>FP: Return coverage information
    FP->>AFL: Update coverage bitmap
```

### Running the Protocol Example

The protocol example can be run using AFL++ mode with the following steps:
1. Compile the target binary: `gcc -o protocol_example protocol_example.c`
2. Compile the fuzzer script: `frida-compile test-fuzzer.js -o harness.js`
3. Run the target process: `./protocol_example $PORT`
4. Run AFL++ with fpicker: `afl-fuzz -i in -o out -- fpicker --fuzzer-mode afl --communication-mode shm -e attach -p protocol_example -f ./harness.js`

Sources: [examples/protocol_example/README.md:14-27]()

## Test Network Example

The Test Network Example demonstrates fuzzing network-related functions. This example is designed to show how fpicker can be used to test network protocol implementations or socket APIs.

### Implementation Details

This example:
1. Targets network handling functions
2. Shows how to handle multi-parameter functions in the harness
3. Demonstrates working with binary network payloads

```mermaid
flowchart TB
    subgraph "Test Network Example"
        TN["TestNetworkFuzzer"]
        NF["Network Function"]
        
        TN -- "1. Prepare payload" --> P["Packet construction"]
        P -- "2. Call with payload" --> NF
        NF -- "3. Process packet" --> Res["Result handling"]
        Res -- "4. Coverage collection" --> Cov["Coverage data"]
    end
    
    Input["Input corpus"] --> TN
    Cov --> FP["fpicker core"]
```

### Running the Test Network Example

The Test Network Example can be run either in AFL++ mode or standalone mode. For AFL++ mode:

```
afl-fuzz -i examples/test-network/in -o ./examples/test-network/out -- \
    ./fpicker --fuzzer-mode afl -e attach -p test-network -f ./examples/test-network/harness.js
```

Sources: [README.md:67-69]()

## Basic Test Example

The Basic Test Example provides a minimal implementation of a fuzzing harness. It's designed to demonstrate the essential components needed to create a functional fuzzer using fpicker.

### Implementation Details

This example:
1. Defines a minimal harness that extends the Fuzzer class
2. Targets a simple function for fuzzing
3. Demonstrates basic payload handling

```mermaid
flowchart LR
    subgraph "Basic Test Example"
        TF["TestFuzzer"]
        FF["FUZZ_FUNCTION"]
        
        TF -- "Call with fuzzed input" --> FF
    end
    
    FP["fpicker"] -- "1. Send payload" --> TF
    FF -- "2. Return coverage" --> FP
```

### Example Code Structure

The minimal implementation looks like:

```javascript
// Example structure (not actual code)
class TestFuzzer extends Fuzzer {
    constructor() {
        const FUZZ_FUNCTION_ADDR = Module.getExportByName(null, "FUZZ_FUNCTION");
        const FUZZ_FUNCTION = new NativeFunction(FUZZ_FUNCTION_ADDR, "void", ["pointer", "int64"]);
        super("test", FUZZ_FUNCTION_ADDR, FUZZ_FUNCTION);
    }
    
    fuzz(payload, len) {
        this.target_function(payload, parseInt(len));
    }
}
```

This minimal structure provides all the necessary components to start fuzzing a target function.

Sources: [README.md:101-144]()

## Comparison of Examples

The following table compares the key characteristics of the included examples:

| Feature | Protocol Example | Test Network Example | Basic Test Example |
|---------|------------------|----------------------|-------------------|
| Complexity | Medium | Medium | Low |
| Target Type | Protocol handler | Network functions | Simple function |
| Requires External Process | Yes | Yes | No |
| Communication Mode | SHM | Both | Both |
| Custom Preparation | Yes | Yes | No |
| Primary Use Case | Protocol fuzzing | Network API fuzzing | Learning/Simple testing |

## Examples Execution Flow

The following diagram illustrates the general execution flow across all examples:

```mermaid
flowchart TD
    subgraph "Fuzzing Process"
        I["Initialize fpicker"] --> SC["Select Configuration"]
        SC --> IF{"Input Mode?"}
        IF -->|In-process| IP["Call function directly"]
        IF -->|CMD| CMD["Execute external command"]
        IP --> Cov["Collect coverage"]
        CMD --> Cov
        Cov --> NI["Generate next input"]
        NI --> IF
    end
    
    subgraph "Example Harness"
        F["Fuzz method"]
        P["Prepare method (optional)"]
        PC["PassiveCallback (passive mode)"]
    end
    
    IP --> F
    CMD --> External["External program"]
    External --> PC
```

This diagram shows how the different example harnesses fit into the overall fuzzing process, regardless of the specific target or mode being used.

Sources: [README.md:157-174]()

## Key Takeaways from Examples

The provided examples demonstrate several important aspects of using fpicker effectively:

1. **Extension pattern**: All examples extend the base `Fuzzer` class to implement specific functionality.
2. **Target identification**: Each example identifies its target function by address or export name.
3. **Payload handling**: The examples show different approaches to handling fuzzed payloads based on the target's requirements.
4. **Mode flexibility**: The examples demonstrate the various operating modes of fpicker (AFL++, standalone active, passive).
5. **Communication options**: Different communication mechanisms (SHM, SEND) are showcased.

By studying these examples, users can understand the basic patterns needed to create effective custom fuzzing harnesses for their own targets.

---

# Page: Protocol Example

# Protocol Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/protocol_example/README.md](examples/protocol_example/README.md)
- [examples/protocol_example/in/1](examples/protocol_example/in/1)
- [examples/protocol_example/protocol_example.c](examples/protocol_example/protocol_example.c)
- [examples/protocol_example/test-fuzzer.js](examples/protocol_example/test-fuzzer.js)
- [examples/protocol_example/wisec21_tutorial_frida_fuzzing.pdf](examples/protocol_example/wisec21_tutorial_frida_fuzzing.pdf)

</details>



This page details the Protocol Example included with fpicker, which demonstrates how to fuzz a protocol handler. The example provides a minimal implementation of what would be required to fuzz a protocol-based service like bluetoothd on iOS. It showcases fpicker's ability to attach to a running process and fuzz specific functions while preserving the application state.

## 1. Protocol Overview

The Protocol Example implements a simple TCP server that handles multiple client connections. The key component that we'll fuzz is the `protocol_handler` function which processes incoming data packets.

```mermaid
flowchart TD
    subgraph "Protocol Example Architecture"
        CS["Client Socket"] --> Accept
        Accept["accept()"] --> Create["create_connection()"]
        Create --> Thread["pthread_create()"]
        Thread --> CH["connection_handler()"]
        CH --> Read["read()"]
        Read --> PH["protocol_handler()"]
        PH -->|"data[0] != 'U'"| Disconnect["disconnect()"]
        PH -->|"random condition"| Disconnect
        PH -->|"Valid data"| Print["printf() response"]
    end
```

Sources: [examples/protocol_example/protocol_example.c:47-76](), [examples/protocol_example/protocol_example.c:78-88]()

### 1.1 Connection Handling

The protocol server accepts TCP connections and creates a thread to handle each connection. The server can handle up to 16 connections simultaneously (defined by `MAX_CONNECTIONS`). For each connection, a handle is created and stored in a global array of connection structures.

```mermaid
classDiagram
    class connection_t {
        short handle
        int fd
        char addr[7]
    }
    
    main --> "g_connections[MAX_CONNECTIONS]" : Creates
    connection_handler --> protocol_handler : Calls
    protocol_handler --> disconnect : May call
```

Sources: [examples/protocol_example/protocol_example.c:11-18](), [examples/protocol_example/protocol_example.c:20-35]()

### 1.2 Protocol Requirements

The protocol has two specific requirements that must be satisfied to maintain the connection:

1. **Message Format**: All messages must begin with the character 'U'. If a message starts with any other character, the connection is disconnected.
   
2. **Random Disconnect**: There's a random condition that can lead to disconnection, simulating unpredictable behavior in real-world protocols.

These requirements make this example suitable for demonstrating how fpicker can be used to fuzz protocol handlers while maintaining connection state.

Sources: [examples/protocol_example/protocol_example.c:63-73]()

## 2. Fuzzing Approach

To fuzz the protocol handler, we need to:

1. Create a harness that targets the `protocol_handler` function
2. Maintain connection state during fuzzing (prevent disconnections)
3. Ensure input constraints are met (prepend 'U' to all messages)

The fuzzing harness is implemented in JavaScript and uses Frida to instrument the target application.

```mermaid
sequenceDiagram
    participant Fuzzer as "fpicker Fuzzer"
    participant Target as "protocol_example"
    participant PH as "protocol_handler()"
    
    Fuzzer->>Target: Attach with Frida
    Fuzzer->>Target: Intercept disconnect()
    Fuzzer->>Target: Create connection
    
    loop Fuzzing Process
        Fuzzer->>Fuzzer: Generate/mutate payload
        Fuzzer->>Fuzzer: Prepend 'U' to payload
        Fuzzer->>PH: Call with handle, length, payload
        PH->>PH: Process payload
        PH-->>Fuzzer: Return (coverage tracked)
    end
```

Sources: [examples/protocol_example/test-fuzzer.js:1-55]()

### 2.1 Fuzzing Harness Implementation

The fuzzing harness is implemented in the `test-fuzzer.js` file, which extends the base `Fuzzer` class provided by fpicker. 

Key aspects of the harness:

1. **Target Function**: The harness identifies and targets the `protocol_handler` function.
   
2. **Connection Maintenance**: The harness replaces the `disconnect` function with a no-op implementation to prevent connections from being closed during fuzzing.
   
3. **Input Preparation**: The `fuzz` method prepends 'U' to the payload to ensure it passes the protocol's basic validation.

Here's how the harness prepares for fuzzing:

```mermaid
flowchart LR
    subgraph "TestFuzzer Initialization"
        Constructor["constructor()"] --> GetAddr["Get protocol_handler address"]
        GetAddr --> CreateNF["Create NativeFunction"]
        CreateNF --> SuperInit["Initialize base Fuzzer"]
        
        Prepare["prepare()"] --> GetConnect["Get create_connection function"]
        GetConnect --> InterceptDisconnect["Intercept disconnect()"]
        InterceptDisconnect --> CreateConn["Create connection with fd=934"]
        
        Fuzz["fuzz(payload, len)"] --> AllocBuf["Allocate buffer"]
        AllocBuf --> PrependU["Prepend 'U' to payload"]
        PrependU --> CallTarget["Call target_function"]
    end
```

Sources: [examples/protocol_example/test-fuzzer.js:4-52]()

## 3. Running the Example

To run the Protocol Example with fpicker, you need to:

1. Compile the protocol example
2. Compile the fuzzer script
3. Run the protocol example server
4. Run fpicker with the appropriate configuration

### 3.1 Compilation and Setup

The following steps prepare the environment for fuzzing:

| Step | Command | Description |
|------|---------|-------------|
| 1 | `gcc -o protocol_example protocol_example.c` | Compile the protocol example server |
| 2 | `frida-compile test-fuzzer.js -o harness.js` | Compile the fuzzer script |
| 3 | `./protocol_example $PORT` | Run the protocol example server on specified port |
| 4 | `mkdir -p in && echo "Utest" > in/1` | Create initial input for the fuzzer |

Sources: [examples/protocol_example/README.md:14-21](), [examples/protocol_example/in/1]()

### 3.2 Running with AFL++

To run the fuzzer using AFL++ integration:

```
afl-fuzz -i in -o out -- fpicker --fuzzer-mode afl --communication-mode shm -e attach -p protocol_example -f ./harness.js
```

This command:
- Uses AFL++ as the mutation engine (`--fuzzer-mode afl`)
- Uses shared memory for communication (`--communication-mode shm`)
- Attaches to the running process (`-e attach`)
- Targets the "protocol_example" process (`-p protocol_example`)
- Uses the compiled harness script (`-f ./harness.js`)

Sources: [examples/protocol_example/README.md:20]()

## 4. Key Elements of the Harness

Let's examine the main components of the fuzzing harness in greater detail:

### 4.1 TestFuzzer Class

The `TestFuzzer` class extends the base `Fuzzer` class and implements the required methods:

1. **Constructor**: Initializes the fuzzer by identifying the target function and creating a NativeFunction object.

2. **prepare()**: Sets up the fuzzing environment by:
   - Getting the `create_connection` function
   - Replacing the `disconnect` function with a no-op implementation
   - Creating a connection with file descriptor 934

3. **fuzz()**: Processes the fuzzer payload by:
   - Allocating a buffer
   - Prepending 'U' to the payload (to satisfy protocol requirements)
   - Calling the target function with the handle, length, and prepared data

Sources: [examples/protocol_example/test-fuzzer.js:5-50]()

### 4.2 Handling Disconnections

A critical aspect of this harness is how it handles the `disconnect` function. In the original program, connections can be disconnected if the message doesn't start with 'U' or due to a random condition. The harness replaces the `disconnect` function with a no-op to maintain the connection throughout the fuzzing process:

```mermaid
flowchart TD
    subgraph "Original Protocol Behavior"
        PH1["protocol_handler()"] -->|"data[0] != 'U'"| D1["disconnect()"]
        PH1 -->|"random condition"| D1
    end
    
    subgraph "Modified (Fuzzing) Behavior"
        PH2["protocol_handler()"] -->|"data[0] != 'U'"| D2["disconnect() (No-op)"]
        PH2 -->|"random condition"| D2
    end
```

Sources: [examples/protocol_example/test-fuzzer.js:29-33](), [examples/protocol_example/protocol_example.c:37-45]()

### 4.3 Input Preparation

The harness prepares each input by prepending 'U' to the payload. This ensures that every input passes the initial validation check in the protocol handler:

```mermaid
flowchart LR
    subgraph "Input Preparation"
        Payload["Fuzzer Payload"] --> Allocate["Allocate Buffer"]
        Allocate --> PrependU["Prepend 'U'"]
        PrependU --> FinalPayload["Final Payload: 'U' + Original Payload"]
    end
```

Sources: [examples/protocol_example/test-fuzzer.js:42-47]()

## 5. Expected Results

When running this example, you should see AFL++ performing the fuzzing process, but you are unlikely to encounter any crashes. This is because the `protocol_handler` function in this example doesn't do much with the input except for printing it.

The example is primarily valuable for demonstrating:

1. How to target a specific function in a protocol implementation
2. How to maintain connection state during fuzzing
3. How to prepare inputs to meet protocol requirements

These techniques can be applied to more complex protocol implementations where real vulnerabilities might exist.

Sources: [examples/protocol_example/README.md:22-26]()

## 6. Relation to Real-World Fuzzing

While this example is simplified, it demonstrates techniques that can be applied to real-world protocol fuzzing, such as fuzzing iOS's bluetoothd service. The key concepts remain the same:

1. **Target function identification**: Identify the function that handles protocol packets
2. **State maintenance**: Prevent disconnections to maintain fuzzing efficiency
3. **Input constraints**: Ensure inputs satisfy basic protocol requirements
4. **Memory manipulation**: Use Frida to allocate memory and prepare inputs

For more complex examples of fuzzing network-based services, see the [Test Network Example](#5.2) which demonstrates fuzzing network functions more specifically.

Sources: [examples/protocol_example/README.md:3-7]()

---

# Page: Test Network Example

# Test Network Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test-network/in/1](examples/test-network/in/1)
- [examples/test-network/test-network-fuzzer.js](examples/test-network/test-network-fuzzer.js)
- [examples/test-network/test-network.c](examples/test-network/test-network.c)

</details>



This document describes the Test Network Example included with fpicker, which demonstrates how to fuzz network-related functions in a simple TCP server application. The example shows how to create a custom fuzzer that targets a specific function in a networked application, highlighting fpicker's capabilities for instrumenting network code. For information on other examples, see [Protocol Example](#5.1) and [Basic Test Example](#5.3).

## Overview

The Test Network Example consists of a simple TCP server application and a custom fpicker fuzzer that targets the `proc_fn` function within this application. This example demonstrates how to:

1. Create a custom fuzzer by extending the base Fuzzer class
2. Target a specific function in a networked application
3. Use fpicker to generate and test inputs against the target function

```mermaid
graph TD
    subgraph "Test Network Example"
        TNC["test-network.c"] --> |"implements"| Server["TCP Server"]
        Server --> |"contains"| ProcFn["proc_fn()"]
        TNFJS["test-network-fuzzer.js"] --> |"extends"| FuzzerClass["Fuzzer base class"]
        TNFJS --> |"targets"| ProcFn
        InDir["Input corpus directory"] --> TNFJS
    end
    
    FuzzerClass --> |"from"| FpickerHarness["fpicker harness"]
    TNFJS --> |"uses"| FridaAPI["Frida API"]
    FridaAPI --> |"instruments"| ProcFn
```

Sources: [examples/test-network/test-network.c](), [examples/test-network/test-network-fuzzer.js]()

## Target Application

The target application (`test-network.c`) is a simple TCP server that:

1. Listens on a port specified as a command-line argument
2. Accepts client connections
3. Reads data from clients
4. Processes the data using the `proc_fn` function
5. Continues handling connections until terminated

The `proc_fn` function is the primary target for fuzzing. It:

- Takes a buffer and length as parameters
- Outputs the buffer contents and length
- Performs several string length checks and comparisons
- Has conditional logic that can be triggered by specific inputs
- Contains a potential buffer overflow vulnerability when copying data to a local buffer

```mermaid
flowchart TD
    subgraph "proc_fn Function Flow"
        Start["proc_fn(buf, len)"] --> Log["Log buffer contents"]
        Log --> Check1["Check if strlen(buf) == 23001"]
        Check1 --> |"Yes"| Return2["Return 2"]
        Check1 --> |"No"| Check2["Check if strlen(buf) == 4 && buf[3] == 'X'"]
        Check2 --> |"Yes"| Return1["Return 1"]
        Check2 --> |"No"| Check3["Check if strlen(buf) > 0 && buf[0] == 'A'"]
        Check3 --> |"Yes"| MemCpy["memcpy to local_buf[32]"]
        Check3 --> |"No"| BBCall["Call bb('u')"]
        MemCpy --> BBCall
        BBCall --> Return1Final["Return 1"]
    end
```

Sources: [examples/test-network/test-network.c:26-45]()

The `proc_fn` function contains several code paths that can be exercised by different inputs, making it a good target for fuzzing. It includes conditions that check string length and specific byte values, demonstrating how fpicker can discover these conditions through fuzzing.

## Test Network Fuzzer Implementation

The test network fuzzer is implemented in `test-network-fuzzer.js` and extends the base `Fuzzer` class provided by fpicker. It consists of four main components:

1. **Constructor**: Sets up the fuzzer by locating the target function address and creating a NativeFunction wrapper
2. **prepare()**: Called when the script is loaded into the target process (empty in this example)
3. **passiveCallback()**: Used in passive mode to extract payloads from function calls
4. **fuzz()**: The main fuzzing function that passes the payload to the target function

```mermaid
classDiagram
    class Fuzzer {
        +constructor(name, function_addr, native_function)
        +prepare()
        +fuzz(payload, len)
        +passiveCallback(args)
        +sendPassiveCorpus(data, len)
    }
    
    class TestFuzzer {
        +constructor()
        +prepare()
        +passiveCallback(args)
        +fuzz(payload, len)
    }
    
    Fuzzer <|-- TestFuzzer
    
    TestFuzzer --> "proc_fn" : targets
```

Sources: [examples/test-network/test-network-fuzzer.js:5-49]()

### Key Implementation Details

1. **Target Function Location**: Unlike most examples where the target function would be located using `Module.getExportByName()`, this example uses `Module.enumerateSymbolsSync()` to find the `proc_fn` symbol, demonstrating how to target non-exported functions.

   ```javascript
   const proc_fn_addr = Module.enumerateSymbolsSync("test-network").filter(function(o) {return o.name == "proc_fn";})[0].address;
   ```
   Source: [examples/test-network/test-network-fuzzer.js:14]()

2. **NativeFunction Definition**: The target function is wrapped in a NativeFunction object, specifying its return type and parameters:

   ```javascript
   const proc_fn = new NativeFunction(
       proc_fn_addr,
       "void", ["pointer", "int64"], {
   });
   ```
   Source: [examples/test-network/test-network-fuzzer.js:15-18]()

3. **Fuzzer Initialization**: The constructor calls the base class constructor with the module name, function address, and NativeFunction:

   ```javascript
   super("test-network", proc_fn_addr, proc_fn);
   ```
   Source: [examples/test-network/test-network-fuzzer.js:24]()

4. **Fuzzing Function**: The `fuzz` method sends the payload to the target function:

   ```javascript
   fuzz(payload, len) {
       this.target_function(payload, parseInt(len));
   }
   ```
   Source: [examples/test-network/test-network-fuzzer.js:45-47]()

5. **Passive Mode Support**: The `passiveCallback` method extracts data from function calls in passive mode:

   ```javascript
   passiveCallback(args) {
       const len = args[1];
       const data = new Uint8Array(Memory.readByteArray(args[0], parseInt(len)));
       this.sendPassiveCorpus(data, len);
   }
   ```
   Source: [examples/test-network/test-network-fuzzer.js:35-41]()

6. **RPC Export**: The fuzzer instance is exported via RPC for fpicker to communicate with:

   ```javascript
   const f = new TestFuzzer();
   rpc.exports.fuzzer = f;
   ```
   Source: [examples/test-network/test-network-fuzzer.js:51-52]()

## Fuzzing Process Flow

The following diagram illustrates the flow of the test network fuzzing process:

```mermaid
sequenceDiagram
    participant FPicker as fpicker
    participant Frida as Frida
    participant JS as test-network-fuzzer.js
    participant Target as proc_fn()
    
    FPicker->>Frida: Attach to target process
    FPicker->>Frida: Inject fuzzer script
    Frida->>JS: Load TestFuzzer
    JS->>JS: Initialize (find proc_fn)
    JS->>FPicker: Ready signal
    
    loop Fuzzing Iterations
        FPicker->>JS: Send payload
        JS->>Target: Call proc_fn(payload, len)
        Target->>Target: Process payload
        Target->>JS: Return result
        JS->>FPicker: Return coverage
        FPicker->>FPicker: Track coverage
        FPicker->>FPicker: Generate next payload
    end
```

Sources: [examples/test-network/test-network-fuzzer.js](), [examples/test-network/test-network.c]()

## Vulnerabilities Demonstrated

The test network example demonstrates several types of vulnerabilities that can be discovered through fuzzing:

1. **Buffer Overflow**: The `proc_fn` function contains a potentially exploitable buffer overflow when certain conditions are met:

   ```c
   if (stlen(buf) > 0 && buf[0] == 'A') {
       memcpy(local_buf, buf, stlen(buf));
   }
   ```
   Source: [examples/test-network/test-network.c:38-40]()

   Here, if the input starts with 'A' and is longer than the 32-byte `local_buf` array, a buffer overflow will occur.

2. **Logic Bugs**: The function contains specific conditions that can only be triggered with precise inputs, such as:

   ```c
   if (stlen(buf) == 4 && buf[3] == 'X') return 1;
   ```
   Source: [examples/test-network/test-network.c:36]()

   This demonstrates how fuzzing can discover edge cases in application logic.

## Running the Example

To run the Test Network Example:

1. Build the `test-network` binary using the provided Makefile
2. Start the `test-network` server with a port number
3. Run fpicker targeting the `test-network` process with the `test-network-fuzzer.js` harness
4. fpicker will fuzz the `proc_fn` function, generating inputs and tracking code coverage

The example can be run in different modes:

| Mode | Description | Command Example |
|------|-------------|----------------|
| AFL++ | Use AFL++ as the mutation engine | `./fpicker -m afl -p test-network -a examples/test-network/test-network-fuzzer.js` |
| Standalone Active | Use fpicker's built-in mutators | `./fpicker -m standalone-active -p test-network -a examples/test-network/test-network-fuzzer.js -d examples/test-network/in` |
| Standalone Passive | Monitor function calls | `./fpicker -m standalone-passive -p test-network -a examples/test-network/test-network-fuzzer.js -o examples/test-network/out` |

## Summary

The Test Network Example demonstrates how to use fpicker to fuzz a network-related function in a TCP server application. It showcases:

1. Creating a custom fuzzer by extending the base `Fuzzer` class
2. Locating and targeting a specific function, even if it's not exported
3. Setting up proper function signatures using Frida's NativeFunction
4. Supporting both active and passive fuzzing modes
5. Discovering potential vulnerabilities like buffer overflows and logic bugs

This example serves as a template for creating fuzzers for more complex networked applications and demonstrates fpicker's flexibility in targeting various types of functions.

Sources: [examples/test-network/test-network-fuzzer.js](), [examples/test-network/test-network.c](), [examples/test-network/in/1]()

---

# Page: Basic Test Example

# Basic Test Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test/Makefile](examples/test/Makefile)
- [examples/test/test-fuzzer.js](examples/test/test-fuzzer.js)

</details>



This page documents the simplest fuzzing harness included in fpicker, which serves as a minimal demonstration for understanding how to create custom fuzzers. For more complex examples, refer to the [Protocol Example](#5.1) or [Test Network Example](#5.2).

## Purpose

The Basic Test Example demonstrates:
1. How to extend the base `Fuzzer` class
2. The minimum requirements for implementing a working fuzzing harness
3. How to target a specific function in a binary
4. How to process and pass fuzzing inputs to the target function

Sources: [examples/test/test-fuzzer.js:1-45]()

## Implementation Overview

### Test Fuzzer Architecture

```mermaid
graph TD
    fpicker["fpicker Core"] --> TestFuzzer["TestFuzzer Class"]
    TestFuzzer --> proc_fn["proc_fn Function"]
    proc_fn --> StalkerInst["Stalker Instrumentation"]
    StalkerInst --> fpicker
    
    subgraph "JavaScript Harness (test-fuzzer.js)"
        TestFuzzer
    end
    
    subgraph "Target Binary (test)"
        proc_fn
    end
    
    subgraph "Coverage Collection"
        StalkerInst
    end
```

This diagram shows the key components of the Basic Test Example. The `TestFuzzer` class defined in the JavaScript harness targets the `proc_fn` function in the test binary. The Stalker instrumentation collects coverage information that is sent back to fpicker.

Sources: [examples/test/test-fuzzer.js:1-45]()

## Key Components

### Target Function

The harness targets a C function called `proc_fn` within the test binary. This function:
- Takes a pointer to input data and its length as parameters
- Has the signature `void proc_fn(pointer, int64)`
- Is accessed by enumerating symbols in the "test" module

### Fuzzer Implementation

The `TestFuzzer` class extends the base `Fuzzer` class to provide the minimal implementation needed for fuzzing:

```mermaid
classDiagram
    class Fuzzer {
        +constructor(name, function_addr, native_function)
        +prepare()
        +fuzz(payload, len)
        +debug_log(payload, len)
        +target_function(payload, len)
    }
    
    class TestFuzzer {
        +constructor()
        +prepare()
        +fuzz(payload, len)
    }
    
    Fuzzer <|-- TestFuzzer : extends
    TestFuzzer --> "proc_fn" : targets
```

Sources: [examples/test/test-fuzzer.js:5-41]()

## Implementation Details

### Constructor

The constructor performs three critical tasks:
1. Finds the address of the `proc_fn` function by enumerating symbols in the test module
2. Creates a `NativeFunction` object representing the target function with its proper signature
3. Initializes the base class with the module name, function address, and NativeFunction object

Sources: [examples/test/test-fuzzer.js:6-25]()

### Empty Preparation

The `prepare()` method is left empty in this example as no special initialization is required:

```
prepare() {
}
```

In more complex examples, this method would handle any setup needed before fuzzing begins.

Sources: [examples/test/test-fuzzer.js:31-32]()

### Fuzzing Function

The `fuzz()` method provides the core functionality:
1. Logs debug information about the input using `debug_log`
2. Calls the target function with the provided payload and length

```
fuzz(payload, len) {
    this.debug_log(payload, len);
    this.target_function(payload, parseInt(len));
}
```

Sources: [examples/test/test-fuzzer.js:36-39]()

## Fuzzing Execution Flow

```mermaid
sequenceDiagram
    participant fpicker as "fpicker Core"
    participant TestFuzzer as "TestFuzzer"
    participant proc_fn as "proc_fn Function"
    participant Stalker as "Stalker Instrumentation"
    
    fpicker->>TestFuzzer: Initialize
    TestFuzzer->>TestFuzzer: Find proc_fn address
    TestFuzzer->>TestFuzzer: Create NativeFunction
    fpicker->>TestFuzzer: Call fuzz(payload, len)
    TestFuzzer->>TestFuzzer: debug_log(payload, len)
    TestFuzzer->>proc_fn: Call with payload and len
    proc_fn->>Stalker: Execute with instrumentation
    Stalker->>fpicker: Return coverage information
    fpicker->>fpicker: Process coverage
    fpicker->>fpicker: Generate next input
```

This diagram illustrates the execution flow during a fuzzing iteration. The fpicker core initializes the TestFuzzer, which finds the target function and creates a NativeFunction object. During each fuzzing iteration, fpicker calls the fuzz method with a payload, which then calls the target function. Stalker instruments the execution and collects coverage information that is returned to fpicker.

Sources: [examples/test/test-fuzzer.js:36-39]()

## Building and Running

The example includes a Makefile with targets for different platforms:

| Platform | Build Command | Compiler Flags |
|----------|--------------|----------------|
| macOS    | `make test-macos` | `-O0 -fno-stack-protector -framework Foundation` |
| iOS      | `make test-ios` | `-fno-stack-protector -arch arm64 -framework Foundation` |
| Linux    | `make test-linux` | `-fno-stack-protector` |

Sources: [examples/test/Makefile:1-9]()

To run the example:

1. Build the target binary for your platform:
   ```
   cd examples/test
   make test-macos  # Or test-ios or test-linux
   ```

2. Run fpicker with the appropriate configuration:
   ```
   ./fpicker -p test -s examples/test/test-fuzzer.js -m standalone-active
   ```

## Implementation Highlights

### Function Discovery

The harness demonstrates how to locate a function when it may not be directly exportable:

```javascript
const proc_fn_addr = Module.enumerateSymbolsSync("test").filter(function(o) {return o.name == "proc_fn";})[0].address;
```

This approach enumerates all symbols in the "test" module and filters for the one named "proc_fn".

Sources: [examples/test/test-fuzzer.js:14]()

### Fuzzer Instantiation and Export

The harness creates a single instance of TestFuzzer and exports it for fpicker:

```javascript
const f = new TestFuzzer();
rpc.exports.fuzzer = f;
```

This is a standard pattern that all fpicker fuzzing harnesses must follow to allow the main process to communicate with the JavaScript harness.

Sources: [examples/test/test-fuzzer.js:43-44]()

## Summary

The Basic Test Example provides a minimal but complete implementation of a fpicker fuzzing harness. It demonstrates the essential components needed to create a custom fuzzer:

1. Extending the base `Fuzzer` class
2. Finding and creating a NativeFunction for the target function
3. Implementing the `fuzz()` method to handle inputs
4. Exporting the fuzzer instance for fpicker to use

This example serves as a foundation for understanding more complex fuzzing scenarios covered in other examples.

---

# Page: API Reference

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

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fpicker.c](fpicker.c)
- [fpicker.h](fpicker.h)

</details>



This document describes the primary data structures that form the foundation of the fpicker fuzzing system. These structures define how configuration is managed, state is maintained, and communication occurs between system components. For information about the JavaScript API used for creating custom fuzzing harnesses, see [JavaScript API](#6.2).

## Overview

The fpicker system uses several key data structures to manage its operation. These structures handle configuration parameters, runtime state, communications, corpus management, and coverage tracking. Understanding these structures is essential for extending or modifying the fpicker system.

```mermaid
classDiagram
    direction TB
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
    
    class communication_map_t {
        +uint64_t state_flag
        +uint64_t payload_len
        +char sem_name[16]
        +char payload[]
    }
    
    class corpus_entry_t {
        +uint8_t* data
        +size_t length
        +char* name
        +uint8_t exclusion_factor
        +bool excluded
        +corpus_entry_t* next
    }
    
    class coverage_t {
        +basic_block_t* basic_blocks
        +size_t basic_block_count
    }
    
    class basic_block_t {
        +uint64_t start
        +uint64_t end
    }
    
    fuzzer_state_t --> fuzzer_config_t : contains
    fuzzer_state_t --> communication_map_t : contains
    fuzzer_state_t --> corpus_entry_t : contains
    fuzzer_state_t --> coverage_t : contains
    corpus_entry_t --> corpus_entry_t : linked list via next
    coverage_t --> basic_block_t : contains array
```

Sources: [fpicker.h:80-143]()

## Configuration Structure

The `fuzzer_config_t` structure stores all the configuration parameters that control how fpicker operates. This structure is initialized based on command-line arguments and determines the fuzzing mode, communication method, and various other operational parameters.

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `fuzzer_mode` | `fuzzer_mode_t` | Specifies whether to use AFL mode, standalone active mode, or standalone passive mode |
| `coverage_mode` | `coverage_mode_t` | Determines how code coverage is collected (AFL bitmap or Stalker summary) |
| `communication_mode` | `communication_mode_t` | Defines how fpicker communicates with the target (SEND or SHM) |
| `input_mode` | `input_mode_t` | Controls whether input is passed in-process or via command line |
| `exec_mode` | `exec_mode_t` | Determines whether to spawn a new process or attach to an existing one |
| `device` | `device_t` | Specifies the target device type (local, remote, or USB) |
| `process_name` | `char*` | Name of the target process |
| `agent_path` | `char*` | Path to the JavaScript agent script |
| `corpus_dir` | `char*` | Directory containing initial corpus files |
| `out_dir` | `char*` | Directory for storing fuzzing outputs |
| `fuzzer_timeout` | `uint32_t` | Timeout value for fuzzing operations |

Sources: [fpicker.h:80-111](), [fpicker.c:163-202]()

## State Structure

The `fuzzer_state_t` structure represents the runtime state of fpicker. It contains pointers to all the resources and information needed during the fuzzing process, including the configuration, Frida objects, communication channels, corpus entries, and coverage data.

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `config` | `fuzzer_config_t*` | Pointer to the configuration structure |
| `session` | `FridaSession*` | Frida session for the target process |
| `frida_device` | `FridaDevice*` | Frida device object |
| `script` | `FridaScript*` | Frida script injected into the target |
| `target_pid` | `pid_t` | Process ID of the target |
| `agent_code` | `char*` | JavaScript code for the Frida agent |
| `commap` | `communication_map_t*` | Pointer to the communication map |
| `iteration_sem` | `sem_t*` | Semaphore for synchronizing iterations |
| `exec_sem` | `sem_t*` | Semaphore for synchronizing execution |
| `corpus` | `corpus_entry_t*` | Linked list of corpus entries |
| `corpus_count` | `size_t` | Number of corpus entries |
| `coverage` | `coverage_t` | Coverage information for the target |

Sources: [fpicker.h:159-213](), [fpicker.c:30-47]()

## Communication Structure

The `communication_map_t` structure facilitates communication between fpicker and the target process when using shared memory mode. It contains state flags, payload length information, semaphore names, and the payload data itself.

```mermaid
flowchart TB
    subgraph "Communication Flow"
        direction LR
        A["fpicker Core"] -->|"1. Write payload"| B["communication_map_t"]
        A -->|"2. Signal exec_sem"| C["exec_sem"]
        D["Frida Agent"] -->|"3. Read payload"| B
        D -->|"6. Signal iteration_sem"| E["iteration_sem"]
        D -->|"5. Write coverage data"| B
        D -->|"4. Execute target function"| F["Target Function"]
    end
```

### Structure Definition

```c
typedef struct _communication_map_t {
  uint64_t state_flag;
  uint64_t payload_len;
  char sem_name[16];
  char payload[];
} communication_map_t;
```

The `state_flag` field uses the following flags to coordinate execution:
- `STATE_FLAG_SENT` (1): Indicates that data has been sent to the target
- `STATE_FLAG_EXEC_FINISHED` (2): Indicates that execution has completed

Sources: [fpicker.h:113-120]()

## Corpus Management Structures

Corpus management in fpicker relies on the `corpus_entry_t` structure, which represents a single test case in the fuzzing corpus. These entries form a linked list, allowing for efficient traversal and management of the corpus.

### Corpus Entry Structure

```c
typedef struct _corpus_entry_t {
    uint8_t *data;
    size_t length;
    char *name;
    uint8_t exclusion_factor;
    bool excluded;
    struct _corpus_entry_t *next;
} corpus_entry_t;
```

Each corpus entry contains:
- `data`: Pointer to the test case data
- `length`: Size of the test case in bytes
- `name`: Name or identifier for the test case
- `exclusion_factor`: Used for corpus minimization
- `excluded`: Flag indicating if the entry is excluded from testing
- `next`: Pointer to the next entry in the list

Sources: [fpicker.h:126-133]()

## Coverage Tracking Structures

Coverage information is essential for determining the effectiveness of fuzzing. The fpicker system uses the `coverage_t` and `basic_block_t` structures to track which parts of the target program have been executed.

### Coverage Structure

```c
typedef struct _coverage_t {
    basic_block_t *basic_blocks;
    size_t basic_block_count;
} coverage_t;
```

### Basic Block Structure

```c
typedef struct _basic_block_t {
    uint64_t start;
    uint64_t end;
} basic_block_t;
```

The coverage tracking mechanism records basic blocks (continuous sequences of instructions with no branches) that have been executed during fuzzing. This information is used to determine whether a test case explores new code paths.

Sources: [fpicker.h:135-143]()

## Enumeration Types

Several enumeration types are used to define the operational modes and behaviors of fpicker:

```mermaid
classDiagram
    class fuzzer_mode_t {
        <<enumeration>>
        FUZZER_MODE_AFL
        FUZZER_MODE_STANDALONE_ACTIVE
        FUZZER_MODE_STANDALONE_PASSIVE
    }
    
    class coverage_mode_t {
        <<enumeration>>
        COVERAGE_MODE_STALKER_SUMMARY
        COVERAGE_MODE_AFL_BITMAP
    }
    
    class communication_mode_t {
        <<enumeration>>
        COMMUNICATION_MODE_SEND
        COMMUNICATION_MODE_SHM
    }
    
    class input_mode_t {
        <<enumeration>>
        INPUT_MODE_IN_PROCESS
        INPUT_MODE_CMD
    }
    
    class exec_mode_t {
        <<enumeration>>
        EXEC_MODE_SPAWN
        EXEC_MODE_ATTACH
    }
    
    class device_t {
        <<enumeration>>
        DEVICE_LOCAL
        DEVICE_REMOTE
        DEVICE_USB
    }
    
    class standalone_mutator_t {
        <<enumeration>>
        STANDALONE_MUTATOR_NULL
        STANDALONE_MUTATOR_RAND
        STANDALONE_MUTATOR_CUSTOM
    }
```

| Enumeration | Description |
|-------------|-------------|
| `fuzzer_mode_t` | Defines the fuzzing operation mode |
| `coverage_mode_t` | Specifies the coverage collection method |
| `communication_mode_t` | Determines how fpicker communicates with the target |
| `input_mode_t` | Controls how inputs are provided to the target |
| `exec_mode_t` | Specifies whether to spawn or attach to the target process |
| `device_t` | Defines the type of device being targeted |
| `standalone_mutator_t` | Specifies the mutation strategy for standalone mode |

Sources: [fpicker.h:42-78]()

## Data Flow in Fuzzing Process

The following diagram illustrates how these data structures interact during the fuzzing process:

```mermaid
flowchart TB
    subgraph "Fuzzing Process Data Flow"
        direction TB
        A["parse_args()"] -->|"Creates"| B["fuzzer_config_t"]
        A -->|"Creates"| C["fuzzer_state_t"]
        C -->|"Contains"| B
        D["spawn_or_attach()"] -->|"Sets"| C
        E["inject_frida_script()"] -->|"Sets"| C
        F["create_communication_map()"] -->|"Creates"| G["communication_map_t"]
        C -->|"Contains"| G
        
        subgraph "Mode-Specific Execution"
            H["run_forkserver()"]
            I["run_standalone_active()"]
            J["run_standalone_passive()"]
        end
        
        C -->|"FUZZER_MODE_AFL"| H
        C -->|"FUZZER_MODE_STANDALONE_ACTIVE"| I
        C -->|"FUZZER_MODE_STANDALONE_PASSIVE"| J
        
        I -->|"Manages"| K["corpus_entry_t"]
        J -->|"Collects"| K
        C -->|"Contains"| K
        
        I -->|"Tracks"| L["coverage_t"]
        J -->|"Tracks"| L
        C -->|"Contains"| L
        
        L -->|"Contains array of"| M["basic_block_t"]
    end
```

Sources: [fpicker.c:204-395](), [fpicker.c:522-631]()

## Structure Initialization and Cleanup

The key data structures in fpicker are initialized and cleaned up as follows:

1. `fuzzer_config_t` and `fuzzer_state_t` are created in `parse_args()` [fpicker.c:204-395]()
2. The configuration is validated using `check_config()` [fpicker.c:102-161]()
3. Communication structures are initialized in `create_communication_map()` when using shared memory mode
4. Resources are cleaned up in `do_exit()` [fpicker.c:30-47]()

The `fuzzer_state_t` structure is the central hub that holds all the information and resources needed during the fuzzing process. It is passed to most functions in the fpicker system, allowing them to access the configuration, communication channels, and other resources.

Sources: [fpicker.c:30-47](), [fpicker.c:102-161](), [fpicker.c:204-395]()

---

# Page: JavaScript API

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/fuzzer.js](harness/fuzzer.js)

</details>



This page documents the JavaScript API provided by fpicker for creating custom fuzzing harnesses. The API centers around the `Fuzzer` base class, which developers extend to implement target-specific fuzzing logic. For information about the core C data structures, see [Core Data Structures](#6.1).

## Overview

The JavaScript API serves as the bridge between the fpicker fuzzing engine and the target functions to be fuzzed. It provides mechanisms for:

1. Instrumenting target functions to collect coverage information
2. Communicating with the fpicker core process
3. Handling fuzzing payloads
4. Managing different fuzzing modes (AFL, standalone active, standalone passive)

```mermaid
flowchart TD
    subgraph "JavaScript API Components"
        Fuzzer["Fuzzer Base Class"]
        StalkerInst["Stalker Instrumentation"]
        DarwinSHM["Darwin SHM Handler"]
    end

    subgraph "User Implementation"
        CustomFuzzer["Custom Fuzzer"]
    end

    subgraph "Target Application"
        TargetFunction["Target Function"]
    end

    subgraph "fpicker Core"
        FPCore["fpicker C Core"]
    end

    Fuzzer --> StalkerInst
    Fuzzer --> DarwinSHM
    CustomFuzzer --> Fuzzer
    CustomFuzzer --> TargetFunction
    FPCore <--> Fuzzer
```

Sources: [harness/fuzzer.js:7-386]()

## Fuzzer Base Class

The `Fuzzer` class is the primary component of the JavaScript API. It handles all the communication with the fpicker core process and provides the foundation for implementing custom fuzzing harnesses.

### Class Structure

```mermaid
classDiagram
    class Fuzzer {
        +String module
        +NativePointer target_function_addr
        +Function target_function
        +Boolean DEBUG
        +String platform
        +NativePointer base
        +String communication_mode
        +String fuzzer_mode
        +constructor(module, target_function_addr, target_function)
        +prepare()
        +fuzz(payload, length)
        +passiveCallback(args)
        +sendPassiveCorpus(data, length)
        +isReady()
        -_stalker_setup()
        -_function_setup()
        -_rpc_setup()
        -_exception_setup()
        -prepareInternal()
        -fuzzInternal()
    }
```

Sources: [harness/fuzzer.js:7-386]()

### Constructor

The constructor initializes the fuzzer with information about the target function.

```
constructor(module, target_function_addr, target_function)
```

Parameters:
- `module`: Name of the module containing the target function
- `target_function_addr`: Memory address of the target function
- `target_function`: Reference to the target function

The constructor performs these key operations:
1. Platform detection for macOS/iOS specific implementations
2. Initialization of Stalker instrumentation
3. Memory allocation for fuzzing payloads
4. Setting default communication and fuzzing modes

Sources: [harness/fuzzer.js:8-59]()

## Creating Custom Fuzzers

To create a custom fuzzer, extend the base `Fuzzer` class and implement at minimum the required methods.

### Required Implementations

| Method | Purpose | When Called |
|--------|---------|-------------|
| `fuzz(payload, length)` | Execute the target function with the provided payload | During each fuzzing iteration |

### Optional Implementations

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `prepare()` | Setup code before fuzzing begins | Returns true without action |
| `passiveCallback(args)` | Extract and process function arguments in passive mode | No action |
| `isReady()` | Indicate whether the fuzzer is ready to process payloads | Returns true |

### Implementation Example Flow

```mermaid
sequenceDiagram
    participant FPCore as fpicker Core
    participant BaseFuzzer as Fuzzer Base Class
    participant CustomFuzzer as Custom Fuzzer Implementation
    participant Target as Target Function

    FPCore->>BaseFuzzer: prepareInternal()
    BaseFuzzer->>CustomFuzzer: prepare()
    CustomFuzzer-->>BaseFuzzer: Custom preparation completed
    BaseFuzzer->>FPCore: Signal ready

    loop For each fuzzing iteration
        FPCore->>BaseFuzzer: Send payload
        BaseFuzzer->>CustomFuzzer: fuzz(payload, length)
        CustomFuzzer->>Target: Execute with payload
        Target-->>CustomFuzzer: Execution result
        CustomFuzzer-->>BaseFuzzer: Return execution result
        BaseFuzzer->>FPCore: Report coverage
    end
```

Sources: [harness/fuzzer.js:259-268](), [harness/fuzzer.js:275-282](), [harness/fuzzer.js:344-385]()

## Communication Modes

The Fuzzer class supports two primary communication modes for exchanging data between the fpicker core and the JavaScript harness.

### Shared Memory (SHM) Mode

In SHM mode, payloads and coverage information are exchanged through shared memory regions, with semaphores used for synchronization.

Key components:
- `commap`: Shared memory region for communication
- `iteration_sem`: Semaphore signaled when an iteration is complete
- `exec_sem`: Semaphore signaled when execution should begin

### Send (RPC) Mode

In Send mode, payloads and coverage information are exchanged using Frida's RPC messaging system.

```mermaid
flowchart TD
    subgraph "SHM Mode"
        SHM["Shared Memory Region"]
        IterSem["Iteration Semaphore"]
        ExecSem["Execution Semaphore"]
    end

    subgraph "Send Mode"
        FridaRPC["Frida RPC/Messaging"]
    end

    subgraph "Core Components"
        FPCore["fpicker Core"]
        JSHarness["JavaScript Harness"]
    end

    FPCore <--> SHM
    FPCore <--> IterSem
    FPCore <--> ExecSem
    JSHarness <--> SHM
    JSHarness <--> IterSem
    JSHarness <--> ExecSem

    FPCore <--> FridaRPC
    JSHarness <--> FridaRPC
```

Sources: [harness/fuzzer.js:76-105](), [harness/fuzzer.js:226-245](), [harness/fuzzer.js:361-365]()

## Instrumentation and Coverage Collection

The fuzzer uses Frida's Stalker to instrument the target function and collect coverage information.

### Stalker Setup

The `_stalker_setup()` method configures the Stalker instrumentation:

1. Allocates a user_data structure for instrumentation
2. Excludes non-target modules from instrumentation
3. Sets up interceptors for the target function
4. Configures event handling for coverage collection

### Coverage Collection Flows

```mermaid
flowchart TD
    subgraph "AFL Mode Coverage"
        AFLCov["_user_data Structure"]
        AFLMap["AFL Coverage Map"]
        Transform["transform() Function"]
    end

    subgraph "Standalone Mode Coverage"
        StEvents["Stalker Events"]
        OnRec["onReceive Callback"]
        Parse["Stalker.parse()"]
    end

    subgraph "Target Function"
        Enter["Function Entry"]
        Leave["Function Exit"]
    end

    Enter --> |"AFL Mode"| Transform
    Transform --> AFLMap
    AFLMap --> AFLCov

    Enter --> |"Standalone Mode"| StEvents
    StEvents --> OnRec
    OnRec --> Parse
    Parse --> |"JSON Events"| Leave
```

Sources: [harness/fuzzer.js:129-224]()

## API Reference

### Core Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `prepare()` | None | Override to implement custom preparation logic |
| `fuzz(payload, length)` | `payload`: Buffer containing input data<br>`length`: Length of the payload | Override to implement the fuzzing logic for the target function |
| `passiveCallback(args)` | `args`: Function arguments array | Override to extract payloads in passive fuzzing mode |
| `sendPassiveCorpus(data, length)` | `data`: Buffer containing corpus data<br>`length`: Length of the data | Send a corpus entry back to fpicker in passive mode |
| `isReady()` | None | Indicate readiness for fuzzing |

### Helper Methods

| Method | Description |
|--------|-------------|
| `debug_log()` | Print debug logs when DEBUG is enabled |
| `bytesArrToBase64(arr)` | Convert a bytes array to base64 string |
| `base64ToBytesArr(str)` | Convert a base64 string to bytes array |
| `sleep(ms)` | Sleep for the specified milliseconds |

Sources: [harness/fuzzer.js:253-318]()

### Internal Methods

These methods are used internally by the Fuzzer class and generally should not be called directly in custom implementations:

| Method | Description |
|--------|-------------|
| `_make_maps()` | Create a map of all modules with metadata |
| `_get_module_obj(name)` | Get a module object by name |
| `_function_setup()` | Set up native function pointers |
| `_rpc_setup()` | Configure RPC exports |
| `_exception_setup()` | Set up exception handling |
| `_stalker_setup()` | Configure Stalker instrumentation |
| `_open_shm(id, size)` | Open shared memory region |
| `_sem_open_with_type(type)` | Open a semaphore with a specific type |
| `_afl_reset_prev_loc()` | Reset previous location for AFL instrumentation |
| `prepareInternal()` | Internal preparation method called by fpicker core |
| `fuzzInternal()` | Internal fuzzing method called via RPC |
| `wait_for_exec()` | Main loop for SHM communication mode |

Sources: [harness/fuzzer.js:62-342]()