<!-- source: DeepWiki mcp.deepwiki.com · repo ttdennis/fpicker · page 4 Creating Fuzzing Harnesses · fetched 2026-11-16 -->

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

