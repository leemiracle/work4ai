<!-- source: DeepWiki mcp.deepwiki.com · repo ttdennis/fpicker · page 1 Overview · fetched 2026-11-16 -->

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

