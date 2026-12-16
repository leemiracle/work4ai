<!-- source: DeepWiki mcp.deepwiki.com · repo gopherjs/gopherjs · page 4 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/natives/src/runtime/runtime.go](compiler/natives/src/runtime/runtime.go)
- [compiler/prelude/prelude.go](compiler/prelude/prelude.go)
- [tests/js_test.go](tests/js_test.go)
- [tests/misc_test.go](tests/misc_test.go)
- [tests/numeric_test.go](tests/numeric_test.go)

</details>



The GopherJS Runtime System is the JavaScript execution environment that supports compiled Go code. It provides JavaScript implementations of Go's core runtime features such as goroutines, concurrency primitives, type system, and memory management. This document gives an overview of the runtime architecture; for detailed information about specific subsystems, see [Go Type System in JavaScript](#4.1), [Goroutines and Concurrency](#4.2), and [JavaScript Interoperability](#4.3).

## Runtime Architecture

The GopherJS runtime consists of several JavaScript modules that together provide a complete implementation of Go's runtime capabilities in a browser or Node.js environment.

```mermaid
graph TD
    subgraph "GopherJS Runtime Components"
        Prelude["Prelude\n(Core Runtime)"]
        Types["Types\n(Type System)"]
        Numeric["Numeric\n(Number Operations)"]
        JSMapping["JSMapping\n(Go-JS Conversion)"]
        Goroutines["Goroutines\n(Concurrency Model)"]
    end
    
    subgraph "JavaScript Environment"
        Browser["Browser APIs"]
        NodeJS["Node.js Runtime"]
        DOM["DOM APIs"]
    end
    
    subgraph "Generated Code"
        UserCode["Compiled Go Code"]
    end
    
    Prelude --> Types
    Prelude --> Numeric
    Prelude --> JSMapping
    Prelude --> Goroutines
    
    UserCode --> Prelude
    JSMapping --> Browser
    JSMapping --> NodeJS
    JSMapping --> DOM
```

Sources: [compiler/prelude/prelude.go:10-26]()

The runtime is structured as a set of JavaScript files that are combined into a single "Prelude" that's included at the beginning of every compiled GopherJS program. This prelude contains:

1. **Base Prelude (prelude.js)**: Core runtime functionality and utility functions
2. **Types (types.js)**: Implementation of Go's type system in JavaScript
3. **Numeric (numeric.js)**: Handling of Go's numeric types and operations
4. **JS Mapping (jsmapping.js)**: Conversion between Go and JavaScript values
5. **Goroutines (goroutines.js)**: Implementation of Go's concurrency model

The combined JavaScript code can be optionally minified for production use.

Sources: [compiler/prelude/prelude.go:28-48]()

## Go Runtime Package Implementation

GopherJS provides native JavaScript implementations of functions from Go's `runtime` package, allowing idiomatic Go code that uses these functions to work correctly when compiled to JavaScript.

```mermaid
flowchart LR
    subgraph "Go Code"
        RuntimeAPI["runtime.* API Calls"]
    end
    
    subgraph "GopherJS Runtime"
        JSImplementation["JavaScript\nImplementations"]
    end
    
    subgraph "Key Implemented Functions"
        Goexit["runtime.Goexit()"]
        Gosched["runtime.Gosched()"]
        NumGoroutine["runtime.NumGoroutine()"]
        GC["runtime.GC()"]
        GOMAXPROCS["runtime.GOMAXPROCS()"]
        Stack["runtime.Stack()"]
        Caller["runtime.Caller()"]
    end
    
    RuntimeAPI --> JSImplementation
    JSImplementation --> Goexit
    JSImplementation --> Gosched
    JSImplementation --> NumGoroutine
    JSImplementation --> GC
    JSImplementation --> GOMAXPROCS
    JSImplementation --> Stack
    JSImplementation --> Caller
```

Sources: [compiler/natives/src/runtime/runtime.go:10-14](), [compiler/natives/src/runtime/runtime.go:315-332]()

The runtime provides implementations for functions such as:

- `runtime.Goexit()`: Terminates the current goroutine
- `runtime.Gosched()`: Yields control to other goroutines
- `runtime.NumGoroutine()`: Returns the number of active goroutines
- `runtime.GOMAXPROCS()`: Set/get the maximum number of CPUs (always returns 1 in JavaScript)
- Stack trace functions: `runtime.Caller()`, `runtime.Callers()`, `runtime.Stack()`

Some runtime features have minimal or no implementation due to JavaScript environment limitations:

- `runtime.GC()`: No-op function as JavaScript handles garbage collection
- `runtime.SetFinalizer()`: Not fully implemented
- `runtime.ReadMemStats()`: Minimal stub implementation

Sources: [compiler/natives/src/runtime/runtime.go:315-394]()

## Goroutine Execution

The JavaScript runtime implements Go's concurrency model using a cooperative scheduler. Goroutines are transformed into state machines that can be paused and resumed.

```mermaid
flowchart TD
    subgraph "Goroutine Scheduler"
        Scheduler["$go\nScheduler"]
        Ready["Ready\nQueue"]
        Sleeping["Sleeping\nQueue"]
        Current["Currently\nExecuting"]
    end
    
    subgraph "Goroutine Creation"
        GoStatement["go statement"]
        NewGoroutine["$go\nCreate New Goroutine"]
        IncrementCounter["$totalGoroutines++"]
    end
    
    subgraph "Blocking Operations"
        Channel["Channel Operations"]
        Time["Time.Sleep"]
        Block["Blocking Call"]
        Unwind["Unwind Stack"]
        SaveState["Save Goroutine State"]
    end
    
    GoStatement --> NewGoroutine
    NewGoroutine --> IncrementCounter
    NewGoroutine --> Ready
    
    Scheduler --> Ready
    Ready --> Current
    Current --> Block
    Block --> Unwind
    Unwind --> SaveState
    SaveState --> Sleeping
    
    Channel --> Block
    Time --> Block
    
    Sleeping --> Ready
```

Sources: [tests/misc_test.go:85-99](), [tests/misc_test.go:301-317](), [compiler/natives/src/runtime/runtime.go:317-327]()

Key aspects of the goroutine implementation:

1. **Scheduling**: JavaScript is single-threaded, so goroutines are scheduled cooperatively
2. **State Management**: Goroutines can be suspended and resumed at specific points
3. **Blocking Operations**: Operations like channel communications and sleep are implemented to support cooperative scheduling
4. **Goroutine Exit**: Implemented via `$curGoroutine.exit = true` and throwing an exception to unwind the stack

The `runtime.Gosched()` function uses JavaScript's `setTimeout` with a 0ms delay to yield control, allowing other goroutines to execute:

```javascript
// Simplified implementation of runtime.Gosched()
function Gosched() {
    // Create a channel that will be closed after a setTimeout
    setTimeout(function() { 
        // Close the channel, allowing the goroutine to continue
    }, 0);
    // Wait on the channel, effectively yielding control
}
```

Sources: [compiler/natives/src/runtime/runtime.go:324-328]()

## Type System and Reflection

Go's rich type system and reflection capabilities are implemented in JavaScript through a combination of runtime type information and helper functions.

```mermaid
flowchart LR
    subgraph "Go Types"
        basic["Basic Types\n(int, string, etc.)"]
        struct["Struct Types"]
        interface["Interface Types"]
        slice["Slice Types"]
        map["Map Types"]
        func["Function Types"]
    end
    
    subgraph "Runtime Type Operations"
        assert["$assertType"]
        convert["Type Conversion"]
        typeSwitch["Type Switches"]
        reflection["Reflection API"]
    end
    
    subgraph "Type Errors"
        typeAssertionError["TypeAssertionError"]
        interfaceError["Interface Conversion Error"]
    end
    
    basic --> assert
    struct --> assert
    interface --> assert
    slice --> assert
    map --> assert
    func --> assert
    
    assert --> typeAssertionError
    convert --> interfaceError
    typeSwitch --> assert
    reflection --> convert
```

Sources: [compiler/natives/src/runtime/runtime.go:17-69](), [tests/misc_test.go:705-724]()

The runtime implements:

1. **Type Assertion**: Validates type compatibility at runtime
2. **Interface Conversion**: Checks if types implement required methods
3. **Error Handling**: Provides detailed error messages for type mismatches
4. **Reflection API**: JavaScript implementation of Go's reflect package

When an interface conversion fails, the runtime generates appropriate error messages with the same format as Go:

```
interface conversion: int is not tests.I: missing method Get
```

Sources: [compiler/natives/src/runtime/runtime.go:45-69](), [tests/misc_test.go:705-724]()

## JavaScript Interoperability

The runtime provides bidirectional interoperability between Go and JavaScript through the `js` package and internal conversion mechanisms.

```mermaid
graph TD
    subgraph "Go to JavaScript Conversion"
        GoValue["Go Value"]
        externalize["$externalize"]
        JSValue["JavaScript Value"]
    end
    
    subgraph "JavaScript to Go Conversion"
        JSValue2["JavaScript Value"]
        internalize["$internalize"]
        GoValue2["Go Value"]
    end
    
    subgraph "Wrapper Methods"
        MakeWrapper["js.MakeWrapper"]
        MakeFullWrapper["js.MakeFullWrapper"]
        JSObject["js.Object"]
    end
    
    GoValue --> externalize
    externalize --> JSValue
    
    JSValue2 --> internalize
    internalize --> GoValue2
    
    GoStruct["Go Struct"] --> MakeWrapper
    MakeWrapper --> JSObject
    GoStruct --> MakeFullWrapper
    MakeFullWrapper --> JSObject
```

Sources: [tests/js_test.go:52-107](), [tests/js_test.go:567-710]()

The interoperability layer handles:

1. **Value Conversion**: Converting between Go and JavaScript value types
2. **Method Wrapping**: Making Go methods callable from JavaScript
3. **JS Object Access**: Providing access to JavaScript objects and their properties
4. **Type Mapping**: Mapping between Go types and their JavaScript representations

Special handling exists for various Go types:

- **Slices**: Go slices become JavaScript arrays or typed arrays
- **Maps**: Go maps become JavaScript objects
- **Structs**: Go structs become JavaScript objects with properties
- **Functions**: Go functions are wrapped to handle parameter and return value conversions

Sources: [tests/js_test.go:772-830](), [tests/numeric_test.go:101-122]()

## Error Handling and Stack Traces

The runtime implements Go's error handling and stack trace capabilities in JavaScript.

```mermaid
flowchart TD
    subgraph "Error Handling"
        Panic["panic()"]
        Recover["recover()"]
        JSError["JavaScript Error"]
        GoError["Go Error"]
    end
    
    subgraph "Stack Traces"
        JSStack["JavaScript\nStack Trace"]
        ParseStack["Parse Stack"]
        GoStack["Go-compatible\nStack Trace"]
        Caller["runtime.Caller()"]
        Callers["runtime.Callers()"]
    end
    
    Panic --> JSError
    JSError --> Recover
    Recover --> GoError
    
    JSStack --> ParseStack
    ParseStack --> GoStack
    GoStack --> Caller
    GoStack --> Callers
```

Sources: [compiler/natives/src/runtime/runtime.go:109-290]()

The runtime implements:

1. **panic/recover**: Go's panic/recover mechanism using JavaScript exceptions
2. **Stack Traces**: Parsing JavaScript stack traces to provide Go-compatible stack information
3. **Error Types**: Runtime errors similar to Go's standard library

The stack trace implementation adapts JavaScript stack traces to match Go's conventions:

- Translates JavaScript function names to their Go equivalents
- Hides implementation details that wouldn't be visible in native Go
- Provides source file and line number information

Sources: [compiler/natives/src/runtime/runtime.go:135-239]()

## Conclusion

The GopherJS Runtime System provides a comprehensive JavaScript implementation of Go's runtime environment, enabling Go code to run effectively in browsers and Node.js. It implements goroutines, channels, the type system, error handling, and other Go-specific features while providing interoperability with JavaScript.

The runtime is the foundation that makes it possible to write idiomatic Go code that seamlessly compiles to JavaScript, maintaining Go's behavior and semantics while leveraging the reach and capabilities of JavaScript platforms.

For more detailed information about specific aspects of the runtime, refer to the specialized pages:
- [Go Type System in JavaScript](#4.1)
- [Goroutines and Concurrency](#4.2)
- [JavaScript Interoperability](#4.3)

Sources: [compiler/prelude/prelude.go:10-26]()

---

