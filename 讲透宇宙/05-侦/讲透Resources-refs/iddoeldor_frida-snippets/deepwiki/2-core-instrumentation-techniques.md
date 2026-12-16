<!-- source: DeepWiki mcp.deepwiki.com · repo iddoeldor/frida-snippets · page 2 Core Instrumentation Techniques · fetched 2026-11-16 -->

# Core Instrumentation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/trace_class.js](scripts/trace_class.js)

</details>



Core instrumentation techniques are the fundamental methods for dynamically analyzing and modifying application behavior at runtime using Frida. This page documents the essential approaches for intercepting, tracing, and manipulating code execution within target applications.

For platform-specific instrumentation techniques, see [Platform-Specific Guides](#4). For advanced memory operations, see [Memory Operations](#6).

## Instrumentation Fundamentals

Frida works by injecting a JavaScript runtime into target processes, allowing dynamic code manipulation through hooks and interceptors. The diagram below illustrates the basic instrumentation flow:

```mermaid
flowchart TD
    subgraph "Target Application"
        A["Application Code"]
        B["Method/Function Execution"]
    end
    
    subgraph "Frida Instrumentation Layer"
        C["JavaScript Agent"]
        D["Hook Manager"]
        E["Method Interceptors"]
    end
    
    subgraph "Analysis Output"
        F["Console Logs"]
        G["Custom Behavior"]
    end
    
    A -->|"Calls"| B
    B <-->|"Intercepted by"| E
    E <-->|"Managed by"| D
    D <-->|"Controlled by"| C
    E -->|"Generates"| F
    E -->|"Implements"| G
```

Sources: [README.md:1568-1569]()

## Method Hooking

Method hooking is the foundation of dynamic instrumentation, allowing you to intercept function calls before they execute and modify their behavior or return values.

### Java Method Hooking

The basic pattern for hooking a Java method:

```javascript
Java.perform(function() {
    var TargetClass = Java.use("com.example.TargetClass");
    
    TargetClass.methodName.implementation = function(arg1, arg2) {
        console.log("Method called with:", arg1, arg2);
        
        // Call the original implementation
        var result = this.methodName(arg1, arg2);
        
        console.log("Method returned:", result);
        return result; // Or return a modified value
    };
});
```

### Handling Overloaded Methods

For methods with multiple overloads, specify the parameter types:

```javascript
TargetClass.methodName.overload('java.lang.String', 'int').implementation = function(str, num) {
    // Hook specific overload
};
```

You can also hook all overloads of a method automatically:

```mermaid
flowchart TD
    A["hookOverloads(className, methodName)"] -->|"Retrieves"| B["Class reference using Java.use()"]
    B -->|"Gets"| C["All method overloads"]
    C -->|"For each overload"| D["Replace implementation"]
    D -->|"Logs arguments"| E["Captures all parameters"]
    D -->|"Preserves original behavior"| F["Calls original method"]
    F -->|"Returns result"| G["Back to application"]
```

Sources: [README.md:1813-1845]()

## Comprehensive Method Tracing

The `trace_class.js` utility provides automated tracing of class methods, capturing arguments, return values, and execution flow.

### Core Tracing Architecture

```mermaid
flowchart TD
    A["traceClass(targetClass)"] -->|"Creates reference"| B["Java.use(targetClass)"]
    B -->|"Extracts"| C["All declared methods"]
    C -->|"For each unique method"| D["traceMethod()"]
    D -->|"Hooks"| E["All method overloads"]
    E -->|"When method executes"| F["Capture arguments"]
    F -->|"Execute original method"| G["Capture return value"]
    G -->|"Format and log"| H["Colored console output"]
```

Sources: [scripts/trace_class.js:51-73](), [scripts/trace_class.js:75-122]()

### Tracing Class Methods

To trace all methods in a class:

```javascript
Java.perform(function() {
    traceClass("java.net.Socket");
});
```

This will automatically:
1. Find all declared methods in the class
2. Hook each method and all its overloads
3. Log method calls with arguments and return values

The tracing system handles complex objects, nulls, and primitive types automatically, providing formatted output for easy analysis.

Sources: [scripts/trace_class.js:134-147]()

### Trace Output Format

Method trace output includes:
- Method signature
- All argument values with types
- Return value with type
- Optional stack trace (when enabled)

```
{
  "#": "java.net.Socket.connect",
  "args": [
    { "i": 0, "o": [object Object], "s": "SocketAddress@4f2bd8d0" },
    { "i": 1, "o": 30000, "s": "30000" }
  ],
  "returns": { 
    "val": null, 
    "str": null 
  }
}
```

Sources: [scripts/trace_class.js:90-117]()

## String Operations Monitoring

Monitoring string operations is particularly useful for identifying sensitive data handling, protocol implementations, and cryptographic operations.

### String Comparison Tracking

```javascript
Java.perform(function() {
    var str = Java.use('java.lang.String');
    str.equals.overload('java.lang.Object').implementation = function(obj) {
        var response = this.equals(obj);
        if (obj && obj.toString().length > 5) {
            console.log(this.toString() + ' == ' + obj.toString() + ' ? ' + response);
        }
        return response;
    }
});
```

This hook captures string comparisons, filtering out short strings to reduce noise.

Sources: [README.md:1476-1487]()

### StringBuilder and StringBuffer Monitoring

```javascript
Java.perform(function() {
    ['java.lang.StringBuilder', 'java.lang.StringBuffer'].forEach(function(clazz) {
        Java.use(clazz).toString.implementation = function() {
            var ret = this.toString();
            console.log(clazz + '.toString() => ' + ret);
            return ret;
        }
    });
});
```

This allows tracking of dynamically constructed strings, which is useful for understanding how applications construct URLs, commands, or other dynamic content.

Sources: [README.md:1394-1412]()

## Native Function Instrumentation

Beyond Java/ObjC code, Frida excels at instrumenting native libraries.

### Native Function Interception

```mermaid
flowchart TD
    A["Interceptor.attach(functionPointer, callbacks)"] -->|"Hooks"| B["Native Function"]
    B -->|"Before execution"| C["onEnter callback"]
    C -->|"Access"| D["Function arguments"]
    B -->|"After execution"| E["onLeave callback"]
    E -->|"Access"| F["Return value"]
    D -->|"Parse with"| G["Memory access APIs"]
    F -->|"Modify with"| H["retval.replace()"]
```

Basic pattern:

```javascript
Interceptor.attach(Module.findExportByName("libnative.so", "function_name"), {
    onEnter: function(args) {
        console.log("First argument:", args[0].toInt32());
        console.log("String argument:", Memory.readUtf8String(args[1]));
    },
    onLeave: function(retval) {
        console.log("Return value:", retval);
        // Optionally modify return value
        // retval.replace(1);
    }
});
```

Sources: [README.md:337-376]()

### Finding Native Functions

Methods to locate native function addresses:

1. Direct export lookup:
   ```javascript
   var funcPtr = Module.findExportByName("libnative.so", "function_name");
   ```

2. Base address + offset:
   ```javascript
   var baseAddr = Module.findBaseAddress("libnative.so");
   var funcPtr = baseAddr.add(0x1234); // offset from base
   ```

3. Symbol scanning (using debugging symbols):
   ```javascript
   Process.findModuleByName("libnative.so").enumerateSymbols().forEach(function(sym) {
       if (sym.name.includes("target_function")) {
           console.log("Found:", sym.name, "at", sym.address);
       }
   });
   ```

Sources: [README.md:855-864]()

## Intercept Function Arguments

The framework provides various mechanisms to intercept and interpret function arguments based on their types.

### Java Method Arguments

Java arguments are directly accessible in the hook implementation function:

```javascript
TargetClass.method.implementation = function(arg1, arg2) {
    console.log("Arguments:", arg1, arg2);
    return this.method(arg1, arg2);
};
```

### Native Function Arguments

Native function arguments require type interpretation:

| Type | Reading Method |
|------|---------------|
| Integer | `args[0].toInt32()` |
| Long | `args[0].toInt64()` |
| Float | `Memory.readFloat(args[0])` |
| String | `Memory.readUtf8String(args[0])` |
| C++ String | Custom reader function |
| Object | Custom parser based on memory layout |

Custom readers can be defined for complex types:

```javascript
function readStdString(str) {
    if ((str.readU8() & 1) === 1) { 
        return str.add(2 * Process.pointerSize).readPointer().readUtf8String();    
    }
    return str.add(1).readUtf8String();  
}
```

Sources: [README.md:190-203]()

## Integration With Other Techniques

The core instrumentation techniques can be combined with other Frida capabilities:

```mermaid
flowchart LR
    A["Method Hooking"] -->|"Enables"| B["Method Tracing"]
    A -->|"Enables"| C["String Monitoring"]
    A -->|"Works with"| D["Native Instrumentation"]
    
    E["Memory Operations"] -->|"Supports"| D
    F["File System Monitoring"] -->|"Extends"| A
    G["Network Monitoring"] -->|"Extends"| A
    
    H["Security Analysis"] -->|"Uses"| A
    H -->|"Uses"| E
```

## Best Practices

### Performance Optimization

1. **Be selective with hooks**: Avoid hooking frequently called methods without filtering
2. **Use efficient matching**: Filter conditions in `onEnter` to minimize processing
3. **Consider replacing instead of intercepting**: Use `Interceptor.replace()` when you don't need the original implementation

### Robust Instrumentation

1. **Error handling**: Wrap implementations in try/catch blocks
2. **Clean up hooks**: Set `implementation = null` to remove Java hooks
3. **Handle multiple process attachments**: Use unique identifiers for hooks if your script might be loaded multiple times

### Debugging Hooks

1. **Print backtraces**: Use `Thread.backtrace()` to see the call stack
2. **Inspect objects thoroughly**: Use recursion to inspect deeply nested objects
3. **Watch for timing issues**: Be aware of method interception order

Sources: [README.md:42-47](), [scripts/trace_class.js:43-49]()

---

This page covers the foundational instrumentation techniques provided by Frida Snippets. For more detailed documentation on specific topics, see:
- [Method Tracing](#2.1) - Detailed guide on using the trace_class.js utility
- [String Operations Monitoring](#2.2) - Advanced techniques for string analysis
- [Memory Operations](#6) - Techniques for memory manipulation and analysis

---

