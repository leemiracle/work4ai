<!-- source: DeepWiki mcp.deepwiki.com · repo ttdennis/fpicker · page 5 Examples · fetched 2026-11-16 -->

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

