# Page: Frida Snippets Overview

# Frida Snippets Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Frida Snippets is a comprehensive collection of code examples and utilities for dynamic instrumentation of applications across multiple platforms. This repository provides security researchers, reverse engineers, and developers with ready-to-use code snippets for analyzing and modifying application behavior at runtime using the Frida dynamic instrumentation toolkit.

This overview introduces the repository's organization, core functionality, and primary components. For detailed information about specific techniques, please refer to the corresponding sections of this wiki.

## Repository Organization

The Frida Snippets repository is organized primarily by platform and functionality, providing examples for Android, iOS, and cross-platform use cases. The repository consists of individual script files that each serve a specific instrumentation purpose.

### Repository Structure Diagram

```mermaid
graph TD
    subgraph "Frida Snippets Repository"
        A["README.md<br>Main Documentation"]
        
        subgraph "Platform Categories"
            B["Native/Cross-Platform"]
            C["Android-Specific"]
            D["iOS-Specific"]
        end
        
        subgraph "Core Functionality"
            E["Dynamic Tracing"]
            F["Security Bypasses"]
            G["System Interaction"]
            H["Memory Manipulation"]
        end
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    E --> E1["trace_class.js"]
    G --> G1["exec_shell_cmd.py"]
    C --> C1["check_for_native_calls.py"]
    C --> C2["dump_dynamically_created_files.py"]
    F --> F1["objc_ssl_unpinning_helper.js"]
```

Sources: [README.md:1-138]()

## Core Functional Areas

Frida Snippets covers four primary functional domains that span across all supported platforms:

### Functional Domains Diagram

```mermaid
graph LR
    subgraph "Runtime Instrumentation"
        A["Method Hooking"]
        B["Function Interception"]
        C["Memory Operations"]
        D["Native Library Analysis"]
    end
    
    subgraph "Security Analysis"
        E["SSL Unpinning"]
        F["File Operations Monitoring"]
        G["String Operations Analysis"]
        H["Native Method Inspection"]
    end
    
    subgraph "Platform Tools"
        I["Android Utilities"]
        J["iOS Utilities"]
        K["Frida Infrastructure"]
    end
    
    A --> E1["trace_class.js"]
    B --> B1["check_for_native_calls.py"]
    F --> F1["dump_dynamically_created_files.py"]
    G --> G1["log_string_builders_and_string_compare.js"]
    E --> E2["objc_ssl_unppining_helper.js"]
    H --> H1["print_native_method_arguments.py"]
    K --> K1["install_frida_server.sh"]
```

Sources: [README.md:138-566]()

## Method Tracing and Dynamic Analysis

The central component of Frida Snippets is the method tracing functionality, which allows for real-time monitoring and analysis of application behavior. The `trace_class.js` script provides a powerful framework for instrumenting method calls with detailed logging capabilities.

### Java Instrumentation System

```mermaid
flowchart TD
    A["Java Application"] -->|"loads"| B["Frida"]
    B -->|"hooks"| C["Java Classes/Methods"]
    
    subgraph "Tracing Framework"
        C -->|"intercepted by"| D["trace_class.js"]
        D -->|"logs arguments"| E["Method Entry"]
        D -->|"logs return value"| F["Method Exit"]
        D -->|"captures"| G["Stack Trace"]
        E --> H["Console Output"]
        F --> H
        G --> H
    end
    
    subgraph "String Analysis"
        C -->|"intercepted by"| I["log_string_builders_and_string_compare.js"]
        I -->|"monitors"| J["String.equals"]
        I -->|"monitors"| K["StringBuilder.toString"]
        I -->|"monitors"| L["StringBuffer.toString"]
    end
```

Sources: [README.md:1566-1720]()

For comprehensive method tracing functionality, refer to the Method Tracing guide [Core Instrumentation Techniques](#2.1).

## System Interaction and Infrastructure

Frida Snippets provides tools for interacting with the target device's operating system and managing the Frida environment. These tools facilitate tasks such as executing shell commands, monitoring system activities, and setting up the Frida infrastructure.

### System Interaction Architecture

```mermaid
flowchart LR
    A["Developer Machine"] -->|"runs"| B["Frida Scripts"]
    
    subgraph "Target Device"
        C["Frida Server"]
        D["Application"]
        E["Native Libraries"]
        F["File System"]
        G["System Services"]
    end
    
    B -->|"connects to"| C
    C -->|"instruments"| D
    D -->|"uses"| E
    D -->|"accesses"| F
    D -->|"interacts with"| G
    
    subgraph "Device Control"
        H["install_frida_server.sh"]
        I["exec_shell_cmd.py"]
    end
    
    H -->|"installs"| C
    I -->|"executes commands on"| G
    
    subgraph "Application Analysis"
        J["check_for_native_calls.py"]
        K["dump_dynamically_created_files.py"]
        L["trace_class.js"]
    end
    
    J -->|"monitors"| E
    K -->|"monitors"| F
    L -->|"traces"| D
```

Sources: [README.md:440-566]()

For more details on system interaction capabilities, see the [System Interaction](#3) section.

## Platform-Specific Features

Frida Snippets includes specialized tools and utilities tailored for specific platforms:

### Android-Specific Tools

The repository contains numerous Android-specific snippets for various tasks:

| Category | Description | Key Snippets |
|----------|-------------|--------------|
| Native Library Analysis | Tools for monitoring and analyzing native code in Android apps | [check_for_native_calls.py](#4.1.1) |
| File Operations | Utilities for monitoring file activities | [dump_dynamically_created_files.py](#4.1.2) |
| System Services | Snippets for interacting with Android system services | WiFi control, proxy settings |
| UI Manipulation | Tools for modifying and interacting with app UI | Toast creation, FLAG_SECURE bypass |
| Security | Security testing and bypass utilities | SSL unpinning, reflection hooking |

Sources: [README.md:26-56](), [README.md:1722-1813]()

For more information, refer to the [Android Instrumentation](#4.1) section.

### iOS-Specific Tools

For iOS applications, Frida Snippets includes:

| Category | Description | Key Snippets |
|----------|-------------|--------------|
| Security Bypass | Tools for bypassing iOS security mechanisms | [objc_ssl_unpinning_helper.js](#4.2.1) |
| Runtime Analysis | Utilities for analyzing Objective-C runtime | Class observation, class hierarchy |
| Data Extraction | Tools for extracting data from iOS apps | Cookie extraction, file access |
| System Access | Snippets for accessing iOS system features | Device properties, screenshots |

Sources: [README.md:62-75](), [README.md:2036-2105]()

For more information, refer to the [iOS Instrumentation](#4.2) section.

## Memory Operations

Frida Snippets provides powerful tools for memory manipulation and analysis:

| Operation | Description | Key Snippets |
|-----------|-------------|--------------|
| Memory Scanning | Utilities for scanning application memory | [Memory scan functions](#6) |
| Memory Dumping | Tools for dumping memory segments | [Dump memory segments](#6) |
| Watchpoints | Setting watchpoints to monitor memory access | [One-time watchpoint](#6) |
| Function Stalking | Detailed tracing of code execution | [Stalker](#6) |

Sources: [README.md:8-22](), [README.md:2342-2511]()

For more information on memory operations, refer to the [Memory Operations](#6) section.

## Getting Started

To use Frida Snippets:

1. Clone the repository: `git clone https://github.com/iddoeldor/frida-snippets.git`
2. Install Frida on your host machine: `pip install frida-tools`
3. Set up Frida server on the target device (methods vary by platform)
4. Select the appropriate snippet based on your instrumentation needs
5. Adapt the snippet to your specific target application
6. Execute using the Frida CLI or through Python scripts using the Frida API

## Common Usage Patterns

The Frida Snippets repository supports several common instrumentation workflows:

1. **Dynamic Method Tracing**: Using [trace_class.js]() to monitor method calls, parameters, and return values in real-time.
2. **Security Testing**: Bypassing security controls like SSL certificate pinning to analyze encrypted communications.
3. **Reverse Engineering**: Understanding application behavior by monitoring file operations, string manipulations, and native library calls.
4. **Runtime Modification**: Changing application behavior by intercepting and modifying method implementations.

For more advanced techniques and troubleshooting advice, see the [Advanced Techniques](#5) and [Troubleshooting and Best Practices](#7) sections.

## Conclusion

Frida Snippets serves as a comprehensive toolkit for dynamic application analysis and instrumentation across multiple platforms. The repository continually evolves with new techniques and improvements, making it a valuable resource for security researchers, reverse engineers, and developers working on application analysis and testing.

Sources: [README.md:1-150]()

---

# Page: Core Instrumentation Techniques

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

# Page: Method Tracing

# Method Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/trace_class.js](scripts/trace_class.js)

</details>



Method Tracing is a core instrumentation technique in Frida Snippets that allows you to intercept and analyze Java method calls at runtime. It provides a robust framework for logging method entries, arguments, return values, and stack traces with detailed, colorized output to aid in reverse engineering and debugging applications.

Unlike simple print statements or one-off hooks, Method Tracing offers comprehensive visibility into class behavior by automatically hooking all methods of a target class or specific methods with their overloads.

For string-specific monitoring techniques, see [String Operations Monitoring](#2.2).

## Overview of Method Tracing

Method Tracing allows security researchers and developers to:

1. Hook all methods of a Java class automatically
2. Capture all arguments passed to methods
3. Log return values from methods
4. Generate and display stack traces
5. Format output with color coding for improved readability
6. Handle various data types and edge cases

```mermaid
flowchart TD
    subgraph "Method Tracing System"
        A["Java Application"] -->|"loads"| B["Frida Instrumentation"]
        B -->|"hooks"| C["Target Class"]
        C -->|"intercepts"| D["Method Calls"]
        
        D -->|"captured by"| E["traceClass()"]
        D -->|"or"| F["traceMethod()"]
        
        E --> G["Hooks All Methods"]
        F --> H["Hooks Specific Method"]
        
        G --> I["Method Execution"]
        H --> I
        
        I -->|"before"| J["Capture Arguments"]
        I -->|"after"| K["Capture Return Value"]
        
        J --> L["Format & Log Output"]
        K --> L
    end
```

Sources: [README.md:1570-1712](), [scripts/trace_class.js:1-156]()

## Key Components

The method tracing system consists of several core components that work together:

### 1. Class Tracer

The `traceClass` function is responsible for automatically discovering and hooking all methods within a specified Java class.

```mermaid
flowchart LR
    A["traceClass(targetClass)"] --> B["Java.use(targetClass)"]
    B --> C["Get Declared Methods"]
    C --> D["Parse Method Names"]
    D --> E["Filter Duplicates"]
    E --> F["Trace Each Method"]
    F -->|"for each unique method"| G["traceMethod(targetClass + '.' + methodName)"]
```

Sources: [scripts/trace_class.js:51-73]()

### 2. Method Tracer

The `traceMethod` function handles hooking a specific method and all its overloads:

```mermaid
flowchart TD
    A["traceMethod(targetClassMethod)"] --> B["Parse Class & Method"]
    B --> C["Get Method Overloads"]
    C --> D["Hook Each Overload"]
    D -->|"for each overload"| E["Replace Implementation"]
    E --> F["Intercept Arguments"]
    E --> G["Execute Original Method"]
    E --> H["Capture Return Value"]
    E --> I["Format & Log Information"]
```

Sources: [scripts/trace_class.js:75-122]()

### 3. Logging System

The method tracing feature includes a customizable logging system with color support:

| Component | Purpose |
|-----------|---------|
| `LOG` function | Formats and outputs data with color coding |
| `Color` object | Defines color constants for different output types |
| `printBacktrace` | Generates and formats stack traces |

The system displays captured data in JSON format for easy analysis, with customizable formatting options.

Sources: [scripts/trace_class.js:16-48]()

## How Method Tracing Works

When you trace a class or method, the following process occurs:

1. **Class Discovery**: The system loads the target class using Frida's Java API
2. **Method Enumeration**: All methods of the class are enumerated and filtered
3. **Hook Installation**: Each method implementation is replaced with a custom function
4. **Interception**: When methods are called, the hook captures arguments before execution
5. **Original Execution**: The original method is called with the supplied arguments
6. **Return Capture**: The return value is intercepted and logged
7. **Formatted Output**: All information is formatted in a readable way with color coding

## Usage Examples

### Basic Usage

To trace all methods of a specific class:

```javascript
// Trace all methods of java.net.Socket
Java.perform(function() {
    traceClass("java.net.Socket");
});
```

To trace a specific method:

```javascript
// Trace only the connect method of java.net.Socket
Java.perform(function() {
    traceMethod("java.net.Socket.connect");
});
```

### Sample Output

When a traced method is called, you'll see output similar to this (with color coding in the terminal):

```json
{
  "#": "java.net.Socket.connect",
  "args": [
    {
      "i": 0,
      "o": {"$handle": "0x1234", "class": "java.net.InetSocketAddress"},
      "s": "example.com/192.168.1.1:443"
    },
    {
      "i": 1,
      "o": 30000,
      "s": "30000"
    }
  ],
  "returns": {
    "val": null,
    "s": null
  }
}
```

### Advanced Usage with Stack Traces

You can also capture stack traces when methods are called:

```javascript
Java.perform(function() {
    traceClass("java.net.Socket");
    
    // Add extra hook with stack trace for specific method
    Java.use("java.net.Socket").isConnected.overload().implementation = function() {
        LOG("Socket.isConnected.overload", { c: Color.Light.Cyan });
        printBacktrace();
        return true;
    };
});
```

Sources: [scripts/trace_class.js:134-146]()

## Method Tracing Architecture

The method tracing feature integrates with Frida's instrumentation framework to provide deep visibility into Java applications:

```mermaid
flowchart TD
    subgraph "Frida Instrumentation Stack"
        A["Application Process"] -->|"hosts"| B["Frida Runtime"]
        B -->|"executes"| C["JavaScript VM"]
        C -->|"runs"| D["trace_class.js"]
        D -->|"uses"| E["Java Bridge API"]
        E -->|"manipulates"| F["Java Runtime"]
        F -->|"rewrites"| G["Method Implementations"]
    end
    
    subgraph "Method Tracing Components"
        D --- H["LOG()"]
        D --- I["traceClass()"]
        D --- J["traceMethod()"]
        D --- K["printBacktrace()"]
    end
    
    subgraph "Output Processing"
        H -->|"formats"| L["JSON Structure"]
        H -->|"applies"| M["Color Formatting"]
        L --> N["Console Output"]
        M --> N
    end
```

Sources: [README.md:1571-1712](), [scripts/trace_class.js:1-156]()

## Implementation Details

### Argument and Return Value Handling

The tracing system handles various argument types and edge cases, including:

1. **Array and Object Formatting**: Special handling for objects that don't stringify well
2. **Null Value Handling**: Proper handling of null/undefined values
3. **Exception Handling**: Try/catch blocks to ensure tracing doesn't break the application

This implementation ensures that the original application behavior is preserved while providing detailed visibility.

Sources: [scripts/trace_class.js:90-117]()

### Method Overload Support

Java methods can have multiple overloads with different parameter types. The tracing system:

1. Identifies all method overloads
2. Hooks each overload independently
3. Handles parameters appropriately for each overload

This allows for comprehensive coverage of method behavior regardless of how the method is called.

Sources: [scripts/trace_class.js:85-118]()

## Performance Considerations

Method tracing adds overhead to application execution, which can impact performance:

| Consideration | Impact | Mitigation |
|---------------|--------|------------|
| Multiple method hooks | Can slow down application | Trace only specific classes/methods of interest |
| Large argument logging | Memory consumption | Limit tracing to essential methods |
| Colored output | Processing overhead | Disable color in performance-sensitive scenarios |
| Stack trace generation | Significant overhead | Use selectively when needed |

For performance-sensitive applications, it's recommended to trace only specific methods of interest rather than entire classes.

## Advanced Customization

The method tracing system can be customized:

1. **Color Scheme**: Modify the `Color` object to change output colors
2. **Output Format**: Adjust the `LOG` function to change how data is presented
3. **Filtering**: Implement custom filters to trace only methods that match specific criteria
4. **Post-Processing**: Add custom logic to analyze or transform trace output

Sources: [scripts/trace_class.js:16-41]()

## Practical Applications

Method tracing is valuable for several security and reverse engineering tasks:

1. **API Analysis**: Understand how an application uses specific APIs
2. **Authentication Flow Analysis**: Track credential handling through method calls
3. **Network Communication**: Monitor socket and HTTP client usage
4. **Cryptographic Operations**: Observe encryption/decryption method calls
5. **Input Validation**: Check how user input is processed and validated

By tracing key classes, you can gain insights into application behavior without modifying its source code.

## Related Tools

The method tracing functionality complements other Frida Snippets features:

1. **String Operations Monitoring**: For focused analysis of string comparisons and builders
2. **Native Method Arguments**: For tracing lower-level native method calls
3. **File Operations Monitoring**: For tracking file system access

Together, these tools provide comprehensive visibility into application behavior across different layers of the software stack.

Sources: [README.md:46-47](), [README.md:1571-1712]()

---

# Page: String Operations Monitoring

# String Operations Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/log_string_builders_and_string_compare.js](scripts/log_string_builders_and_string_compare.js)

</details>



## Purpose and Scope

This page documents how to use Frida Snippets to monitor and analyze string operations in applications. String operations monitoring allows you to intercept and log both string comparison operations as well as string construction through StringBuilder and StringBuffer objects. This is particularly useful for security assessments, debugging, and understanding application behavior where string manipulations are critical to functionality.

For information about more general method tracing, see [Method Tracing](#2.1).

## Overview of String Operations Monitoring

String Operations Monitoring in Frida Snippets provides two main capabilities:

1. **String Comparison Monitoring**: Intercepts calls to `String.equals()` to observe when strings are being compared and the results of those comparisons
2. **String Building Monitoring**: Intercepts the output of `StringBuilder.toString()` and `StringBuffer.toString()` to monitor dynamically constructed strings

These capabilities allow security researchers and developers to gain insights into how applications manipulate strings at runtime without modifying the application's source code.

## String Monitoring Architecture

```mermaid
flowchart TD
    subgraph "Application Runtime"
        A["Target Application"]
        B["java.lang.String"]
        C["java.lang.StringBuilder"]
        D["java.lang.StringBuffer"]
    end
    
    subgraph "Frida Instrumentation"
        E["Frida Script"]
        F["String.equals() Hook"]
        G["StringBuilder.toString() Hook"]
        H["StringBuffer.toString() Hook"]
    end
    
    subgraph "Monitoring Output"
        I["Console/Log Output"]
        J["Custom Handling (Optional)"]
    end
    
    A --> B
    A --> C
    A --> D
    
    E --> F
    E --> G
    E --> H
    
    F --> B
    G --> C
    H --> D
    
    F --> I
    G --> I
    H --> I
    
    I --> J
```

Sources: [scripts/log_string_builders_and_string_compare.js:1-23]()

## Implementation Details

### String Comparison Monitoring

The script hooks into the `java.lang.String.equals()` method, which is called whenever strings are compared using the `.equals()` method. The hook:

1. Calls the original implementation to get the actual comparison result
2. Filters out short strings (less than 5 characters) to reduce noise
3. Logs both string values and the comparison result

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook as "String.equals() Hook"
    participant Original as "Original String.equals()"
    participant Log as "Console/Log"
    
    App->>Hook: str1.equals(str2)
    Hook->>Original: Call original implementation
    Original-->>Hook: Return result (true/false)
    Hook->>Hook: Check if strings are long enough
    Hook->>Log: Log comparison if strings > 5 chars
    Hook-->>App: Return original result
```

Sources: [scripts/log_string_builders_and_string_compare.js:3-12]()

### String Building Monitoring

The script also hooks into the `toString()` methods of both `StringBuilder` and `StringBuffer` classes. This allows monitoring of dynamically constructed strings:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Builder as "StringBuilder/StringBuffer"
    participant Hook as "toString() Hook"
    participant Original as "Original toString()"
    participant Log as "Console/Log"
    
    App->>Builder: append("value")
    App->>Hook: toString()
    Hook->>Original: Call original implementation
    Original-->>Hook: Return constructed string
    Hook->>Log: Log constructed string
    Hook-->>App: Return original string
```

Sources: [scripts/log_string_builders_and_string_compare.js:14-22]()

## Usage Guide

### Setup and Installation

To use String Operations Monitoring, you need to:

1. Have Frida installed and set up correctly
2. Load the script into your target application

The script can be loaded using the Frida CLI:

```
frida -U -l scripts/log_string_builders_and_string_compare.js [TARGET_PROCESS]
```

### Monitoring Output

The script outputs two types of information:

1. **String comparisons** in the format: `string1 == string2 ? result`
2. **Built strings** in the format: `[X] constructedString` where X is 0 for StringBuilder and 1 for StringBuffer

## Use Cases

### Security Analysis

String Operations Monitoring is particularly useful for:

1. **Identifying hardcoded credentials or secrets** - Capture string comparisons that might reveal authentication checks
2. **Detecting obfuscated strings** - See strings as they are dynamically constructed before use
3. **Analyzing encryption/decryption operations** - Many cryptographic operations involve string manipulation

### Application Debugging

This functionality can also be used for general debugging purposes:

1. **Tracing data flow** - See how strings are constructed and compared throughout application execution
2. **Identifying logic issues** - Find bugs related to string handling or unexpected string values
3. **Understanding third-party libraries** - Gain insights into how closed-source libraries handle strings

## Example Output

When monitoring an application that validates user input:

| Operation | Output Example |
|-----------|----------------|
| String comparison | `password123 == Sup3rS3cr3tP@ssword ? false` |
| StringBuilder | `[0] https://api.example.com/v2/login` |
| StringBuffer | `[1] {"username":"user","device_id":"a1b2c3d4"}` |

## Integration with Other Frida Capabilities

String Operations Monitoring works well with other Frida capabilities:

1. **Method Tracing**: Combine with [Method Tracing](#2.1) to see the full context of string operations
2. **File Operations Monitoring**: Pair with [File Operations Monitoring](#4.1.2) to track when string data is written to disk
3. **Network Traffic Analysis**: Use alongside network monitoring to correlate string operations with network requests

## Limitations

- The script only monitors string operations through the standard Java classes (`String`, `StringBuilder`, `StringBuffer`)
- Custom string handling implementations or native code string operations will not be captured
- Very high-volume string operations may impact performance

## Extending the Script

The script can be extended to include additional functionality:

1. **Filtering**: Add more sophisticated filtering to focus on specific strings
2. **Custom handlers**: Process string data for specific formats (JSON, XML, etc.)
3. **Storage**: Save monitored strings to a file or database for later analysis

Sources: [scripts/log_string_builders_and_string_compare.js:1-23]()

---

# Page: System Interaction

# System Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/exec_shell_cmd.py](scripts/exec_shell_cmd.py)

</details>



This document details how Frida Snippets enables interaction with the operating system on target devices. It covers executing shell commands, accessing system services, and managing device-level operations through Frida's instrumentation capabilities.

For information on specific platform tools and setup, see [Platform-Specific Guides](#4).

## Overview of System Interaction in Frida Snippets

System interaction in Frida Snippets allows security researchers and developers to execute commands, access system services, and interact with the underlying operating system on target devices. This capability is crucial for dynamic analysis, as it enables gathering information about the environment, modifying system settings, or accessing resources that applications interact with.

```mermaid
flowchart TB
    subgraph "Developer Environment"
        A["Frida Client"]
        B["Frida Scripts"]
    end
    
    subgraph "Target Device"
        C["Frida Server"]
        D["Shell Commands"]
        E["System Services"]
        F["File System"]
        G["Native Libraries"]
        H["Target Application"]
    end
    
    A -->|"Connect to"| C
    B -->|"Execute via"| A
    C -->|"Instrument"| H
    C -->|"Execute"| D
    H -->|"Access"| E
    H -->|"Read/Write"| F
    H -->|"Load"| G
    D -->|"Manipulate"| F
    D -->|"Control"| E
```

Sources: [README.md:11-12]()

## Shell Command Execution

The core of system interaction in Frida Snippets is the ability to execute shell commands on target devices. This functionality is implemented in the `Shell` class, which provides a clean interface for spawning processes, capturing their output, and handling process lifecycle events.

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant Shell as "Shell Class"
    participant Device as "Frida Device"
    participant Process as "Spawned Process"
    
    Client->>Shell: Create Shell(argv, env)
    Client->>Shell: exec()
    Shell->>Device: spawn(argv, env, stdio='pipe')
    Device->>Process: Create Process
    Device->>Shell: Return PID
    Shell->>Device: attach(pid)
    Shell->>Device: enable_child_gating()
    Shell->>Device: resume(pid)
    Process-->>Shell: Output Data
    Shell-->>Shell: Store in output array
    Process-->>Device: Process Exit
    Device-->>Shell: Detached Event
    Shell-->>Client: Return Control
```

Sources: [scripts/exec_shell_cmd.py:16-76]()

### Shell Class Implementation

The `Shell` class is the primary interface for executing commands. It handles:

1. Process spawning and management
2. Output capture
3. Child process monitoring
4. Event-driven execution flow

The class uses Frida's reactor pattern to manage asynchronous events and maintains sessions for all spawned processes.

Key components:

- **Initialization**: Sets up event listeners and initializes the command parameters
- **Execution**: Schedules command execution in the reactor
- **Output Handling**: Captures and stores command output
- **Process Lifecycle Management**: Handles child processes and cleanup

Sources: [scripts/exec_shell_cmd.py:16-35]()

### Event Handling

The Shell class implements several event handlers to manage the process lifecycle:

| Event Handler | Purpose |
|---------------|---------|
| `_on_child_added` | Instruments newly spawned child processes |
| `_on_child_removed` | Logs when child processes are removed |
| `_on_output` | Captures and stores process output |
| `_on_detached` | Handles cleanup when a session is detached |

This event-driven approach allows for clean handling of asynchronous processes and ensures proper resource management.

Sources: [scripts/exec_shell_cmd.py:55-76]()

## Usage Examples

### Basic Command Execution

The following example demonstrates how to use the Shell class to list directory contents on a target device:

```python
def list_directory(folder):
    cmd = Shell(['/bin/sh', '-c', 'ls -la ' + folder], None)
    cmd.exec()
    for chunk in cmd.output:
        print(chunk.strip().decode())
```

### File Extraction

The Shell class can also be used to extract files from a target device:

```python
def extract_file(remote_path, local_path):
    cmd = Shell(['/bin/sh', '-c', 'cat ' + remote_path], None)
    cmd.exec()
    with open(local_path, 'wb+') as f:
        f.writelines(cmd.output)
```

Sources: [README.md:515-535]()

## System Integration Architecture

The System Interaction components integrate with other parts of Frida Snippets to provide a comprehensive instrumentation solution.

```mermaid
flowchart LR
    subgraph "Frida Snippets Framework"
        A["Core Instrumentation"]
        B["System Interaction"]
        C["Platform-Specific Tools"]
        D["Security Analysis"]
    end
    
    subgraph "System Interaction Components"
        E["Shell Command Execution"]
        F["File System Access"]
        G["Process Management"]
        H["Environment Control"]
    end
    
    A <-->|"Uses"| B
    B <-->|"Enhances"| C
    B <-->|"Supports"| D
    
    B ----> E
    B ----> F
    B ----> G
    B ----> H
    
    E -->|"Implemented by"| E1["Shell Class"]
    F -->|"Enables"| F1["File Dumping"]
    F -->|"Enables"| F2["File Extraction"]
    G -->|"Provides"| G1["Process Spawning"]
    G -->|"Provides"| G2["Child Process Handling"]
    H -->|"Enables"| H1["Environment Variables"]
    H -->|"Enables"| H2["System Configuration"]
    
    class A,B,C,D,E,F,G,H,E1,F1,F2,G1,G2,H1,H2 default;
```

Sources: [README.md:436-538]()

## Socket and Network Interaction

Beyond shell command execution, Frida Snippets provides capabilities for monitoring and interacting with network connections:

```mermaid
flowchart TB
    A["Application"] -->|"Uses"| B["Socket API"]
    
    subgraph "Frida Instrumentation"
        C["Socket Activity Monitoring"]
        D["Connect/Send/Recv Hooks"]
        E["Address Information Extraction"]
    end
    
    B -->|"Intercepted by"| C
    C -->|"Implements"| D
    D -->|"Extracts"| E
    
    E -->|"Provides"| F["IP:Port Information"]
    
    class A,B,C,D,E,F default;
```

The socket activity monitoring hooks functions like `connect`, `recv`, `send`, `read`, and `write` to capture network traffic and connection information.

Sources: [README.md:336-356]()

## File System Interaction

Frida Snippets provides tools to monitor and intercept file system operations:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| File Open | Monitor file access | Hooks `libc.so#open` |
| File Read | Track data being read | Hooks `read`, `pread`, `readv` |
| File Write | Detect modifications | Hooks write operations |
| File Dump | Extract dynamically created files | Platform-specific implementations |

This capability is essential for understanding how applications interact with the file system, which is crucial for security analysis.

Sources: [README.md:376-426]()

## Integration with Other Components

System Interaction capabilities integrate with other components of Frida Snippets:

1. **Core Instrumentation**: System interaction provides the foundation for many instrumentation tasks
2. **Security Analysis**: File and network monitoring enable security assessments
3. **Platform-Specific Tools**: System interaction is tailored for each supported platform

Understanding how applications interact with the system is often key to uncovering security vulnerabilities or understanding application behavior.

## Best Practices

When using system interaction capabilities in Frida Snippets:

1. **Use Proper Error Handling**: Always check command outputs for errors
2. **Handle Binary Data Correctly**: Be aware that command output may contain binary data
3. **Consider Platform Differences**: Shell commands differ between Android, iOS, and other platforms
4. **Mind Performance Impact**: Excessive system interaction can slow down the target application
5. **Respect Privacy and Security**: Only use these capabilities on devices and applications you have permission to analyze

## Conclusion

The System Interaction capabilities in Frida Snippets provide powerful tools for interacting with target devices at the operating system level. By understanding and utilizing these capabilities, security researchers and developers can gain deeper insights into application behavior and system interaction patterns.

Sources: [README.md:436-538](), [scripts/exec_shell_cmd.py:1-76]()

---

# Page: Shell Command Execution

# Shell Command Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/exec_shell_cmd.py](scripts/exec_shell_cmd.py)

</details>



This page documents the Shell Command Execution module in Frida Snippets, which provides a way to execute shell commands on target devices from Python using Frida's process instrumentation capabilities. This functionality is particularly useful for device interaction, file operations, and system configuration during dynamic analysis sessions.

## Overview

The Shell Command Execution module enables running arbitrary shell commands on a connected device (Android, iOS, or other supported platforms) and capturing their output programmatically. Unlike direct application instrumentation, this approach allows for interaction with the underlying operating system and file system.

```mermaid
flowchart TD
    A["Python Script"] -->|"Creates"| B["Shell Object"]
    B -->|"Calls exec()"| C["Frida Device API"]
    C -->|"spawn()"| D["Shell Process on Device"]
    D -->|"Captures stdout"| E["Output Buffer"]
    E -->|"Returns to"| A
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [scripts/exec_shell_cmd.py:1-76]()

## Architecture

The Shell Command Execution module is implemented as a Python class that leverages Frida's process spawning and monitoring capabilities to execute commands and capture their output.

```mermaid
classDiagram
    class Shell {
        +argv: list
        +env: dict
        +output: list
        -_device: FridaDevice
        -_sessions: set
        -_reactor: Reactor
        -_stop_requested: Event
        +__init__(argv, env)
        +exec()
        -_start()
        -_stop_if_idle()
        -_instrument(pid)
        -_on_child_added(child)
        -_on_child_removed(child)
        -_on_output(pid, fd, data)
        -_on_detached(pid, session, reason)
        -_on_message(pid, message)
    }
```

Sources: [scripts/exec_shell_cmd.py:16-76]()

### Key Components

1. **Shell Class**: The main Python class that handles command execution and output collection
2. **Frida Device Interface**: Communication channel with the target device
3. **Process Monitoring**: Handles process spawning, attachment, and event handling
4. **Output Collection**: Captures and stores command output

## Execution Flow

When executing a shell command, the module follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Shell as "Shell Class"
    participant Reactor as "Frida Reactor"
    participant Device as "Frida Device"
    participant Process as "Shell Process"
    
    Client->>Shell: Create Shell(argv, env)
    Client->>Shell: call exec()
    Shell->>Reactor: schedule _start()
    Reactor->>Device: spawn(argv, env, stdio='pipe')
    Device->>Shell: return pid
    Shell->>Device: attach(pid)
    Device->>Shell: return session
    Shell->>Device: resume(pid)
    Process->>Device: generate output
    Device->>Shell: _on_output callback
    Shell->>Shell: store output in buffer
    Process-->>Device: process exits
    Device->>Shell: _on_detached callback
    Shell->>Reactor: stop_if_idle
    Reactor->>Shell: execution completes
    Shell->>Client: output available in .output
```

Sources: [scripts/exec_shell_cmd.py:32-76]()

## Using the Shell Class

The `Shell` class provides a straightforward interface for executing commands and collecting their output.

### Basic Usage Pattern

```python
# Create a Shell instance with command arguments
shell = Shell(['/bin/sh', '-c', 'your_command_here'], None)
    
# Execute the command
shell.exec()
    
# Access the command output
for chunk in shell.output:
    # Process output chunks (they are bytes objects)
    print(chunk.decode().strip())
```

### Example: Listing Directory Contents

```python
def ls(folder):
    cmd = Shell(['/bin/sh', '-c', 'ls -la ' + folder], None)
    cmd.exec()
    for chunk in cmd.output:
        print(chunk.strip().decode())
```

Sources: [scripts/exec_shell_cmd.py:1-9]()

### Example: Pulling Binary from iOS

```python
cmd = Shell(['/bin/sh', '-c', 'cat /path/to/binary'], None)
cmd.exec()
with open('/local/path/output', 'wb+') as f:
    f.writelines(cmd.output)
```

### Parameter Details

| Parameter | Type | Description |
|-----------|------|-------------|
| `argv` | List | Command and arguments to execute (e.g., `['/bin/sh', '-c', 'command']`) |
| `env` | Dict or None | Environment variables to set for the command |
| `output` | List | Contains the command output as byte arrays after execution |

Sources: [scripts/exec_shell_cmd.py:17-30]()

## Technical Implementation

The Shell Command Execution module relies on several key mechanisms:

### Process Lifecycle Management

1. **Spawning**: The command is spawned as a new process with piped stdin/stdout
2. **Attachment**: Frida attaches to the process to monitor and control it
3. **Child Process Handling**: Supports commands that spawn child processes
4. **Event Handling**: Tracks process lifecycle events (creation, termination)

```mermaid
stateDiagram-v2
    [*] --> Created: Shell object instantiated
    Created --> Running: exec() called
    Running --> ProcessSpawned: _start() executed
    ProcessSpawned --> ProcessAttached: _instrument(pid)
    ProcessAttached --> CollectingOutput: Process running
    CollectingOutput --> CollectingOutput: _on_output callbacks
    CollectingOutput --> ProcessDetached: Process completes
    ProcessDetached --> Idle: _on_detached callback
    Idle --> [*]: _stop_if_idle()
```

Sources: [scripts/exec_shell_cmd.py:32-54](), [scripts/exec_shell_cmd.py:63-72]()

### Output Handling

The module captures output from the process's stdout (file descriptor 1) and stores it in the `output` list:

```python
def _on_output(self, pid, fd, data):
    # fd=0 (input) fd=1(stdout) fd=2(stderr)
    if fd != 2:  # Ignore stderr
        self.output.append(data)
```

The output is stored as raw byte arrays, which allows for handling both text and binary data.

Sources: [scripts/exec_shell_cmd.py:63-67]()

## Integration with Frida Ecosystem

The Shell Command Execution module integrates with the broader Frida Snippets ecosystem in several ways:

```mermaid
flowchart LR
    subgraph "Frida Core Framework"
        A["Device API"]
        B["Process Instrumentation"]
        C["Script Injection"]
    end
    
    subgraph "Shell Command Execution"
        D["Shell Class"]
        E["Command Execution"]
        F["Output Capture"]
    end
    
    subgraph "Other Frida Snippets"
        G["Native Library Analysis"]
        H["System Interaction"]
        I["Security Bypasses"]
    end
    
    A --> D
    D --> E
    E --> F
    F --> H
    H --> G
    H --> I
```

### Common Use Cases in Combination with Other Snippets

1. **File System Access**: Examine files or directories that are inaccessible from the application context
2. **Environment Configuration**: Configure the device environment before running instrumentation
3. **Data Extraction**: Pull data or binaries from the device for further analysis
4. **Tool Execution**: Run native tools on the device to gather additional information

## Best Practices

When using the Shell Command Execution module, consider the following best practices:

1. **Command Sanitization**: Always sanitize and validate command parameters to prevent injection vulnerabilities
2. **Error Handling**: Check for errors in the output (the module doesn't distinguish between successful and failed commands)
3. **Resource Management**: Be aware that spawned processes consume device resources
4. **Platform Awareness**: Different platforms (Android, iOS) have different shell environments and commands
5. **Output Processing**: Remember that output is returned as byte arrays and may need decoding

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Command doesn't execute | Insufficient permissions | Ensure the Frida server has appropriate permissions |
| No output captured | Command writes to stderr | Modify the `_on_output` method to capture stderr |
| Process hangs | Command waiting for input | Provide input or use commands that don't require interaction |
| Child processes not working | Child gating issues | Ensure child gating is enabled properly |

Sources: [scripts/exec_shell_cmd.py:48-53]()

## Related Components

For other system interaction features, see:
- [System Interaction](#3) - Overview of all system interaction capabilities
- [Server Installation and Setup](#3.2) - Documentation on installing and configuring the Frida server on target devices

---

# Page: Server Installation and Setup

# Server Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/install_frida_server.sh](scripts/install_frida_server.sh)

</details>



This document provides instructions on how to install and configure the Frida server on target devices, which is a critical component for enabling dynamic instrumentation. The Frida server runs on the target device and communicates with the Frida client (running on your host machine) to enable code injection and inspection capabilities. For information about executing shell commands on target devices once the server is set up, see [Shell Command Execution](#3.1).

## What is the Frida Server?

The Frida server is a daemon process that runs on the target device (Android, iOS, etc.) and provides the necessary privileges and capabilities for the Frida framework to instrument applications. It acts as a bridge between the Frida client running on your host machine and the applications running on the target device.

### Architecture Overview

```mermaid
flowchart LR
    subgraph "Host Machine"
        A["Frida Client"]
        B["Frida Scripts"]
    end
    
    subgraph "Target Device"
        C["Frida Server"]
        D["Target Application"]
        E["Native Libraries"]
    end
    
    A -->|"TCP Connection\n(USB/Network)"| C
    B -->|"Loaded by"| A
    C -->|"Injects into"| D
    D -->|"Uses"| E
    C -->|"Hooks"| E
```

Sources: [README.md:540-546]()

## Platform-Specific Installation

### Android Installation

The repository includes a bash script that automates the process of downloading, extracting, and installing the Frida server on Android devices.

```mermaid
flowchart TD
    A["Detect Device Architecture"]
    B["Download Latest Frida Server"]
    C["Extract Server Binary"]
    D["Push to Device"]
    E["Set Permissions"]
    F["Start Server"]
    
    A -->|"Using adb shell\ngetprop ro.product.cpu.abi"| B
    B -->|"Match architecture in\nGitHub release assets"| C
    C -->|"Using unxz"| D
    D -->|"adb push to\n/data/local/tmp/"| E
    E -->|"chmod 755"| F
```

Sources: [scripts/install_frida_server.sh:1-20]()

#### Prerequisites

Before using the installation script, ensure you have the following tools installed:

- `adb` (Android Debug Bridge) version 1.0.32 or higher
- `jq` version 1.5 or higher
- `xz` version 5.1 or higher
- `wget` version 1.17.1 or higher

You can install these dependencies on Debian-based systems with:

```
sudo apt install wget jq xz-utils android-tools-adb
```

#### Installation Steps

1. Connect your Android device to your computer via USB and enable USB debugging
2. Ensure your device is detected by ADB with `adb devices`
3. Run the installation script:

```
bash scripts/install_frida_server.sh
```

The script performs the following operations:

1. Detects the CPU architecture of your connected Android device
2. Downloads the appropriate Frida server binary for that architecture
3. Extracts the downloaded binary
4. Attempts to gain root access on the device
5. Pushes the Frida server to `/data/local/tmp/` on the device
6. Sets the executable permission on the server binary
7. Starts the Frida server in the background

Sources: [scripts/install_frida_server.sh:11-20]()

#### Manual Installation

If you prefer to install the Frida server manually, follow these steps:

1. Determine your device's architecture:
   ```
   adb shell getprop ro.product.cpu.abi
   ```

2. Download the appropriate Frida server from the [Frida releases page](https://github.com/frida/frida/releases)

3. Extract the downloaded `.xz` file:
   ```
   unxz frida-server-version-android-architecture.xz
   ```

4. Push the server to your device:
   ```
   adb push frida-server-version-android-architecture /data/local/tmp/frida-server
   ```

5. Set execution permissions:
   ```
   adb shell "chmod 755 /data/local/tmp/frida-server"
   ```

6. Start the server:
   ```
   adb shell "/data/local/tmp/frida-server &"
   ```

For non-rooted devices, you'll need to use a rooted ROM or techniques like Magisk to gain the necessary privileges.

Sources: [scripts/install_frida_server.sh:11-20]()

### iOS Installation

Installing the Frida server on iOS devices requires a jailbroken device.

```mermaid
flowchart TD
    A["Jailbreak Device"]
    B["Determine iOS Version/Architecture"]
    C["Download Frida Server"]
    D["Transfer to Device"]
    E["Set Permissions"]
    F["Start Server"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

#### Prerequisites

- A jailbroken iOS device
- SSH access to the device
- `scp` (Secure Copy) tool on your host machine

#### Installation Steps

1. Determine your iOS device architecture (usually arm64 for modern devices)

2. Download the appropriate Frida server from the [Frida releases page](https://github.com/frida/frida/releases)

3. Extract the downloaded `.xz` file:
   ```
   unxz frida-server-version-ios-architecture.xz
   ```

4. Transfer the server to your device using SCP:
   ```
   scp frida-server-version-ios-architecture root@device-ip:/usr/local/bin/frida-server
   ```

5. Connect to your device via SSH:
   ```
   ssh root@device-ip
   ```

6. Set execution permissions:
   ```
   chmod +x /usr/local/bin/frida-server
   ```

7. Start the server:
   ```
   /usr/local/bin/frida-server &
   ```

For monitoring SSH commands on iOS, you can use the snippet in the repository that hooks into the SSH channel execution.

Sources: [README.md:733-744]()

## Server Connection Options

### Network vs USB Connection

The Frida server can be accessed in two primary ways:

| Connection Type | Command           | Advantages                      | Disadvantages                     |
|----------------|-------------------|---------------------------------|----------------------------------|
| USB            | `frida-ps -U`     | Faster, more stable             | Requires physical connection      |
| Network        | `frida-ps -H IP`  | Remote access, no cables needed | Slower, requires network configuration |

### USB Forwarding

To use USB forwarding (which allows you to connect via USB but use TCP protocol):

```
adb forward tcp:27042 tcp:27042
frida-ps -H 127.0.0.1
```

This forwards the Frida server port from the device to your local machine.

### Remote Network Access

To connect to a device over the network:

1. Start the Frida server with network listening enabled:
   ```
   adb shell "/data/local/tmp/frida-server -l 0.0.0.0:27042 &"
   ```

2. Connect using the device's IP address:
   ```
   frida-ps -H device-ip
   ```

Sources: [README.md:380-414]()

## Troubleshooting

### Common Issues and Solutions

| Issue                         | Possible Solution                                           |
|-------------------------------|-------------------------------------------------------------|
| `adb root` doesn't work       | Use `adb shell su` instead on non-emulator devices          |
| Architecture mismatch         | Manually verify device architecture and download correct server |
| Permission denied             | Ensure the device is properly rooted or jailbroken          |
| Server crashes on startup     | Check system logs; may need to try older Frida server version |
| Cannot connect to server      | Verify the server is running with `adb shell ps \| grep frida` |
| Socket connection refused     | Check firewall settings or try USB connection instead       |

### Checking Server Status

To verify the Frida server is running on an Android device:

```
adb shell ps | grep frida
```

For iOS:

```
ssh root@device-ip "ps aux | grep frida"
```

Sources: [scripts/install_frida_server.sh:10]()

## Advanced Configuration

### Server Command-Line Options

The Frida server supports several command-line options:

| Option           | Description                                           |
|------------------|-------------------------------------------------------|
| `-l [ADDRESS]`   | Listen on the specified network interface/address     |
| `-d`             | Enable debugging                                      |
| `-D`             | Enable high-level debugging                           |
| `--runtime=NAME` | Choose between V8, DUK or default JavaScript runtime  |

### Persistent Installation

For a more permanent installation on Android:

1. Move the server to a persistent location:
   ```
   adb shell "su -c 'cp /data/local/tmp/frida-server /data/local/frida-server'"
   ```

2. Set up auto-start using init scripts (requires advanced knowledge of Android system)

For iOS, consider creating a LaunchDaemon to start the Frida server automatically on boot.

Sources: [README.md:133-163]()

## Integration with System Interaction Tools

The installed Frida server enables the use of various system interaction capabilities in the Frida Snippets repository, such as executing shell commands and monitoring system events.

```mermaid
flowchart LR
    subgraph "Frida Client Capabilities"
        A["Shell Command\nExecution"]
        B["File System\nMonitoring"]
        C["Network\nInterception"]
        D["Module\nInstrumentation"]
    end
    
    subgraph "Frida Server Components"
        E["Privileged\nExecution Engine"]
        F["System API\nHooks"]
        G["Application\nInjection"]
    end
    
    A -->|"Requires"| E
    B -->|"Depends on"| F
    C -->|"Utilizes"| F
    D -->|"Leverages"| G
    
    E -->|"Powers"| H["exec_shell_cmd.py"]
    F -->|"Enables"| I["File Access Monitoring"]
    G -->|"Supports"| J["Module Enumeration"]
```

Sources: [README.md:439-535]()

This setup allows you to use tools like the shell command execution script (`exec_shell_cmd.py`) which depends on the Frida server to run commands with the appropriate privileges on the target device.

---

# Page: Platform-Specific Guides

# Platform-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of platform-specific instrumentation techniques available in the Frida Snippets repository. While Frida offers a unified JavaScript API across platforms, each operating system has unique features, security models, and APIs that require specialized approaches for effective dynamic analysis and instrumentation.

For general instrumentation techniques not specific to any platform, see [Core Instrumentation Techniques](#2). For system interaction methods like executing shell commands, see [System Interaction](#3).

## Platform Architecture Overview

### Diagram: Frida Cross-Platform Architecture

```mermaid
graph TD
    subgraph "Frida Platform Architecture"
        Developer["Developer Machine"] -->|"runs"| FridaScripts["Frida Scripts"]
        
        FridaScripts -->|"connects to"| FridaServer["Frida Server"]
        
        subgraph "Target Device"
            FridaServer -->|"instruments"| Application["Application"]
            Application -->|"uses"| Libraries["System Libraries"]
            Application -->|"accesses"| FileSystem["File System"]
            Application -->|"interacts with"| SystemServices["System Services"]
        end
        
        subgraph "Platform-Specific Components"
            AndroidComp["Android\nJava VM & Native Libs"]
            iOSComp["iOS\nObjective-C Runtime"]
            WindowsComp["Windows\nNative APIs"]
        end
        
        FridaServer --> AndroidComp
        FridaServer --> iOSComp
        FridaServer --> WindowsComp
        
        AndroidComp --> Application
        iOSComp --> Application
        WindowsComp --> Application
    end
```

Sources: [README.md:25-84]()

### Diagram: Platform-Specific Capabilities

```mermaid
graph TB
    subgraph "Platform-Specific Feature Map"
        Android["Android Instrumentation"]
        iOS["iOS Instrumentation"]
        CrossPlatform["Cross-Platform Utilities"]
        
        Android --> A1["Java Method Tracing\n(trace_class.js)"]
        Android --> A2["System Properties\n(system_property_get)"]
        Android --> A3["Native Method Detection\n(reveal_native_methods)"]
        Android --> A4["Class Enumeration"]
        Android --> A5["Binder Transactions"]
        Android --> A6["Native Library Monitoring"]
        Android --> A7["File Operations Monitoring"]
        
        iOS --> I1["OS Log Access"]
        iOS --> I2["Alert Box Creation"]
        iOS --> I3["File Access Monitoring"]
        iOS --> I4["Class Observation"]
        iOS --> I5["Application UUID Retrieval"]
        iOS --> I6["Cookie Extraction"]
        iOS --> I7["SSL Pinning Bypass"]
        
        CrossPlatform --> C1["Socket Activity Monitoring"]
        CrossPlatform --> C2["File Operation Interception"]
        CrossPlatform --> C3["Shell Command Execution"]
        CrossPlatform --> C4["Memory Operations"]
    end
```

Sources: [README.md:25-84](), [README.md:336-427](), [README.md:1964-2172]()

## Android Instrumentation

Android instrumentation with Frida Snippets provides extensive capabilities for analyzing and modifying Android applications at runtime.

### Java Runtime Instrumentation

The Frida Snippets repository includes powerful tools for instrumenting Java methods, monitoring class loading, and intercepting reflection operations:

- **Method Tracing**: Comprehensive tracing of Java method calls with argument and return value logging
- **String Operations Monitoring**: Track string building and comparison operations
- **Class Enumeration**: List loaded classes in the application
- **Java Reflection Hooking**: Intercept reflection-based method invocations
- **Constructor Hooking**: Intercept object instantiation

For more detailed information, see [Android Instrumentation](#4.1).

### Native Library Monitoring

For analyzing applications that use JNI (Java Native Interface), Frida Snippets provides tools to:

- Detect dynamic native method registrations
- Monitor native library loading
- Intercept JNI functions by address
- Print native method arguments

For more details, see [Native Library Monitoring](#4.1.1).

### System Service Access

The repository includes snippets for working with Android system services:

- **Binder Transaction Monitoring**: Intercept and analyze IPC communications
- **System Property Access**: Read system properties
- **WiFi Control**: Enable/disable WiFi programmatically
- **Proxy Configuration**: Set system-wide proxy
- **Location Services**: Modify location data

### File Operations

Frida Snippets enables comprehensive file operation monitoring:

- Track file creation
- Dump dynamically created files
- Intercept file opens
- Monitor shared preferences updates

For more information, see [File Operations Monitoring](#4.1.2).

Sources: [README.md:25-57](), [README.md:764-815](), [README.md:702-737](), [README.md:856-906](), [README.md:1166-1246]()

## iOS Instrumentation

iOS instrumentation focuses on the Objective-C runtime, system services, and security features.

### Objective-C Runtime Manipulation

The repository provides powerful tools for working with the Objective-C runtime:

- **Class Observation**: Monitor method calls on specific classes
- **Class Member Description**: Enumerate properties and methods of classes
- **Class Hierarchy Analysis**: Visualize inheritance relationships
- **Method Swizzling**: Replace method implementations at runtime

### System Services

Frida Snippets includes capabilities for interacting with iOS system services:

- **OS Log Access**: Tap into system logging
- **File Access Monitoring**: Track file operations
- **Device Properties**: Retrieve device-specific information
- **Alert Box Creation**: Display custom alert dialogs
- **Screenshot Capture**: Take programmatic screenshots

### Security Features

Several snippets address iOS security mechanisms:

- **SSL/TLS Certificate Pinning Bypass**: Circumvent certificate validation
- **Cookie Extraction**: Access and manipulate stored cookies
- **SSH Command Logging**: Monitor SSH commands

For more details on SSL/TLS certificate pinning bypass, see [SSL/TLS Certificate Pinning Bypass](#4.2.1).

Sources: [README.md:62-76](), [README.md:1964-2024](), [README.md:2037-2095](), [README.md:2119-2152](), [README.md:2162-2172](), [README.md:140-162]()

## Windows Instrumentation

The Frida Snippets repository currently contains limited Windows-specific functionality. The README indicates this with humor rather than actual content. Future versions of the repository may include more Windows-specific instrumentation techniques.

Sources: [README.md:80-84]()

## Cross-Platform Utilities

The repository includes several utilities that work across platforms with minimal modifications:

### Socket Activity Monitoring

Track network socket operations across different platforms by intercepting core socket functions:

```javascript
// Platform-specific socket library detection
Process.getModuleByName({ 
    linux: 'libc.so', 
    darwin: 'libSystem.B.dylib', 
    windows: 'ws2_32.dll' 
}[Process.platform])
```

Sources: [README.md:336-357]()

### File Operation Interception

Monitor and intercept file operations by hooking the appropriate functions on each platform:

- Android/Linux: `libc.so` open functions
- iOS: `NSFileManager` methods
- Windows: CreateFile APIs

Sources: [README.md:376-427](), [README.md:2037-2046]()

### Shell Command Execution

Execute shell commands on the target device regardless of platform through the provided Python utility.

Sources: [README.md:442-507]()

### Memory Operations

Perform memory operations like scanning, dumping, and manipulation:

- Memory segment dumping
- Pattern scanning
- Watchpoints for memory access

Sources: [README.md:2342-2396](), [README.md:247-333]()

## Platform Feature Comparison

| Feature | Android | iOS | Windows |
|---------|---------|-----|---------|
| Runtime Instrumentation | Java VM methods | Objective-C runtime | Limited |
| Native Library Access | JNI and direct hooking | Direct function hooking | Direct function hooking |
| File System Monitoring | Complete | Complete | Limited |
| Network Monitoring | Socket and HTTP | Socket and HTTP | Limited |
| UI Manipulation | Toast messages, activities | Alert boxes | Not available |
| Security Bypasses | Certificate pinning, FLAG_SECURE | Certificate pinning | Not available |
| Memory Operations | Scanning, dumping | Scanning, dumping | Scanning, dumping |

Sources: [README.md:25-84]()

## Platform Setup Requirements

### Android Setup

To use Frida on Android:

1. Install Frida Server on the target device
2. Enable USB debugging
3. Connect via ADB
4. Use the appropriate Frida client command to target the application

For Android instrumentation, additional dependencies may include:

- Android SDK tools
- Python libraries for ADB communication
- Device with appropriate permissions (rooted for some operations)

### iOS Setup

To use Frida on iOS:

1. Jailbreak the device (or use alternative deployment methods)
2. Install Frida Server
3. Connect via USB or network
4. Use the appropriate Frida client command to target the application

For iOS instrumentation, additional requirements may include:

- Jailbroken device or developer certificate
- SSH access to the device
- Knowledge of Objective-C runtime

### Windows Setup

Limited Windows-specific setup information is currently available in the repository.

Sources: [README.md:25-84]()

## Platform-Specific Script Examples

### Android Script Structure

Android scripts typically include the `Java.perform()` wrapper to ensure the Java VM is accessible:

```javascript
Java.perform(function() {
    // Android-specific instrumentation code
});
```

### iOS Script Structure

iOS scripts often use the `ObjC` namespace to interact with the Objective-C runtime:

```javascript
if (ObjC.available) {
    // iOS-specific instrumentation code
}
```

### Cross-Platform Script Structure

Scripts designed to work across platforms often include platform detection:

```javascript
if (Java.available) {
    // Android-specific code
} else if (ObjC.available) {
    // iOS-specific code
} else {
    // Generic or Windows-specific code
}
```

Sources: [README.md:25-84](), [README.md:764-815](), [README.md:1964-2172]()

## Platform-Specific Implementation Details

### Diagram: Platform Implementation Architecture

```mermaid
graph TD
    subgraph "Platform Implementation Details"
        FridaAPI["Frida Core API"]
        
        FridaAPI --> AndroidAPI["Android APIs"]
        FridaAPI --> iOSAPI["iOS APIs"]
        FridaAPI --> WinAPI["Windows APIs"]
        
        AndroidAPI --> JavaVM["Java VM Bridge"]
        AndroidAPI --> JNI["JNI Interface"]
        AndroidAPI --> AndroidSys["Android System Services"]
        
        JavaVM --> JavaHook["Java Method Hooking"]
        JNI --> NativeHook["Native Method Hooking"]
        AndroidSys --> SystemService["System Service Access"]
        
        iOSAPI --> ObjCRuntime["Objective-C Runtime"]
        iOSAPI --> iOSSys["iOS System Framework"]
        
        ObjCRuntime --> ObjCHook["Objective-C Method Swizzling"]
        iOSSys --> CocoaAPI["Cocoa Framework Access"]
        
        WinAPI --> WinNative["Windows Native APIs"]
        WinNative --> WinHook["Windows Function Hooking"]
    end
```

Sources: [README.md:25-84]()

## Conclusion

Platform-specific instrumentation with Frida Snippets offers powerful capabilities for analyzing and modifying application behavior on Android, iOS, and (to a limited extent) Windows platforms. By leveraging the platform-specific examples provided in this repository, you can effectively:

1. Instrument applications on different operating systems
2. Access platform-specific functionality
3. Bypass platform security mechanisms
4. Monitor and modify runtime behavior

For specific implementation details, refer to the child pages of this guide:
- [Android Instrumentation](#4.1)
- [iOS Instrumentation](#4.2)

---

# Page: Android Instrumentation

# Android Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/check_for_native_calls.py](scripts/check_for_native_calls.py)
- [scripts/dump_dynamically_created_files.py](scripts/dump_dynamically_created_files.py)

</details>



Android Instrumentation in Frida-Snippets provides tools and techniques for dynamically analyzing and modifying Android applications at runtime. This page covers core techniques for hooking Java methods, accessing system services, intercepting native calls, and manipulating UI elements on Android devices.

For specific techniques related to native libraries, see [Native Library Monitoring](#4.1.1), for file operations see [File Operations Monitoring](#4.1.2), and for native method arguments see [Native Method Arguments](#4.1.3).

## Android Instrumentation Architecture

The following diagram illustrates how Frida integrates with Android applications to enable dynamic instrumentation:

```mermaid
flowchart TB
    subgraph "Android Device"
        AndroidApp["Android Application"]
        JavaRuntime["Java Runtime"]
        NativeLibs["Native Libraries"]
        SystemServices["System Services"]
        
        subgraph "Frida Architecture"
            FridaServer["Frida Server"]
            FridaGadget["Frida Gadget (Optional)"]
            Injector["Process Injector"]
        end
        
        FridaServer --> Injector
        Injector --> AndroidApp
        FridaGadget --> AndroidApp
        
        AndroidApp --> JavaRuntime
        AndroidApp --> NativeLibs
        AndroidApp <--> SystemServices
    end
    
    subgraph "Host Machine"
        FridaClient["Frida Client"]
        FridaScripts["Frida Scripts"]
    end
    
    FridaClient <--> FridaServer
    FridaScripts --> FridaClient
```

Sources: [README.md:25-57]()

## Core Java Method Hooking

One of the fundamental techniques in Android instrumentation is hooking Java methods. This allows modification or monitoring of application behavior by intercepting method calls.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Frida as "Frida Hooks"
    participant Java as "Java Method"
    
    App->>Java: Method Call
    Frida->>Java: Intercept Call
    Note over Frida: onEnter Handler
    Frida->>Java: Original Method Call (optional)
    Java-->>Frida: Return Value
    Note over Frida: onLeave Handler
    Frida-->>App: Modified Return Value
```

Sources: [README.md:46-47](), [README.md:1483-1487]()

### Tracing Classes

The `trace_class.js` functionality is one of the most powerful features for Android instrumentation, allowing monitoring of all method calls to a specific class:

```mermaid
flowchart TD
    A["Target Android Class"] --> B["Frida Class Tracer"]
    B --> C["Method Discovery"]
    C --> D["Method Hooking"]
    D --> E["Method Entry Logging"]
    D --> F["Method Exit Logging"]
    D --> G["Return Value Capture"]
    D --> H["Argument Capture"]
    
    subgraph "Output"
        E --> I["Colored Console Output"]
        F --> I
        G --> I
        H --> I
    end
```

Sources: [README.md:1576-1710]()

The trace class functionality can be implemented by specifying the target class name. For example, to trace `java.net.Socket`:

```javascript
Java.perform(function() {
    traceClass('java.net.Socket');
});
```

The tracer will hook all methods of the specified class, displaying arguments, return values, and optionally stack traces.

Sources: [README.md:1697-1700]()

## System Service Access

Android applications interact with the system through various system services. Frida allows interception and manipulation of these interactions.

### WiFi Service Manipulation

Frida can be used to interact with system services like the WiFi manager:

```javascript
var WifiManager = Java.use("android.net.wifi.WifiManager");
Java.use("android.app.Activity").onCreate.overload("android.os.Bundle").implementation = function(bundle) {
    var wManager = Java.cast(this.getSystemService("wifi"), WifiManager);
    console.log('isWifiEnabled ?', wManager.isWifiEnabled());
    wManager.setWifiEnabled(false);
    this.$init(bundle);
}
```

Sources: [README.md:1211-1217]()

### Proxy Configuration

Similarly, the HTTP proxy settings can be modified:

```javascript
var ActivityThread = Java.use('android.app.ActivityThread');
var ConnectivityManager = Java.use('android.net.ConnectivityManager');
var ProxyInfo = Java.use('android.net.ProxyInfo');

var proxyInfo = ProxyInfo.$new('192.168.1.10', 8080, '');
var context = ActivityThread.currentApplication().getApplicationContext();
var connectivityManager = Java.cast(context.getSystemService('connectivity'), ConnectivityManager);
connectivityManager.setGlobalProxy(proxyInfo);
```

Sources: [README.md:1232-1239]()

## Native Library Monitoring

Android applications often use native libraries through JNI. Frida can intercept native library loading calls to understand which libraries an application uses.

```mermaid
flowchart LR
    AndroidApp["Android Application"]
    
    subgraph "Native Library Loading"
        SystemLoad["System.load()"]
        SystemLoadLibrary["System.loadLibrary()"]
        RuntimeLoad["Runtime.load()"]
        RuntimeLoadLibrary["Runtime.loadLibrary()"]
    end
    
    subgraph "Frida Native Monitor"
        Interceptor["Frida Interceptors"]
        StackTracer["Stack Tracer"]
    end
    
    AndroidApp --> SystemLoad
    AndroidApp --> SystemLoadLibrary
    AndroidApp --> RuntimeLoad
    AndroidApp --> RuntimeLoadLibrary
    
    SystemLoad --> Interceptor
    SystemLoadLibrary --> Interceptor
    RuntimeLoad --> Interceptor
    RuntimeLoadLibrary --> Interceptor
    
    Interceptor --> StackTracer
```

The `check_for_native_calls.py` script hooks all methods that can load native libraries and provides a stack trace when a library is loaded.

Sources: [scripts/check_for_native_calls.py:1-83]()

## File System Operations

Applications often create or modify files at runtime. The `dump_dynamically_created_files.py` script captures and dumps files created by an application:

```mermaid
flowchart TD
    subgraph "Android Application"
        FOS["FileOutputStream"]
        subgraph "File Operations"
            Constructor["Constructor Calls"]
            Write["write() Method"]
            Close["close() Method"]
        end
    end
    
    subgraph "Frida Hooks"
        ConstructorHook["Constructor Hooks"]
        WriteHook["Write Hook"]
        CloseHook["Close Hook"]
    end
    
    subgraph "Output"
        Memory["Memory Buffer"]
        DumpFile["Dumped File"]
    end
    
    FOS --> Constructor
    FOS --> Write
    FOS --> Close
    
    Constructor --> ConstructorHook
    Write --> WriteHook
    Close --> CloseHook
    
    ConstructorHook --> Memory
    WriteHook --> Memory
    CloseHook --> DumpFile
```

Sources: [scripts/dump_dynamically_created_files.py:1-119]()

## Runtime String Monitoring

String operations often contain sensitive information or reveal application logic. Monitoring string operations can provide valuable insights:

```javascript
Java.perform(function() {
  ['java.lang.StringBuilder', 'java.lang.StringBuffer'].forEach(function(clazz, i) {
    console.log('[?] ' + i + ' = ' + clazz);
    var func = 'toString';
    Java.use(clazz)[func].implementation = function() {
      var ret = this[func]();
      if (ret.indexOf('') != -1) {
        // print stacktrace if return value contains specific string
        Java.perform(function() {
          var jAndroidLog = Java.use("android.util.Log"), jException = Java.use("java.lang.Exception");
          console.log( jAndroidLog.getStackTraceString( jException.$new() ) );
        }); 
      }   
      send('[' + i + '] ' + ret);
      return ret;
    }   
  }); 
});
```

Sources: [README.md:1395-1412]()

## User Interface Manipulation

Android's UI can be manipulated through Frida hooks, allowing for various modifications to the user experience.

### Toast Messages

Creating toast messages can be useful for debugging or verifying hooks:

```javascript
Java.scheduleOnMainThread(() => {
  Java.use("android.widget.Toast")
    .makeText(Java.use("android.app.ActivityThread").currentApplication().getApplicationContext(), 
    Java.use("java.lang.StringBuilder").$new("Text to Toast here"), 0).show();
});
```

Sources: [README.md:1320-1323]()

### Bypassing FLAG_SECURE

The `FLAG_SECURE` window flag prevents screenshots. This can be bypassed for testing purposes:

```javascript
Java.perform(function() {
    Java.use('android.view.SurfaceView').setSecure.overload('boolean').implementation = function(flag){
        console.log('[1] flag:', flag);
        this.call(false);
    };
    var LayoutParams = Java.use('android.view.WindowManager$LayoutParams');
    Java.use('android.view.ViewWindow').setFlags.overload('int', 'int').implementation = function(flags, mask){
        console.log('flag secure: ', LayoutParams.FLAG_SECURE.value);
        console.log('before:', flags);
        flags = (flags.value & ~LayoutParams.FLAG_SECURE.value);
        console.log('after:', flags);
        this.call(this, flags, mask);
    };
});
```

Sources: [README.md:1772-1785]()

## Device Information Access

Frida can be used to access various device identifiers and information:

### IMEI Access

```javascript
function getIMEI(){
    console.log('IMEI =', Java.use("android.telephony.TelephonyManager").$new().getDeviceId());
}
Java.perform(getIMEI)
```

Sources: [README.md:1254-1257]()

### Android ID

```javascript
function getContext() {
  return Java.use('android.app.ActivityThread').currentApplication().getApplicationContext().getContentResolver();
}

function logAndroidId() {
  console.log('[-]', Java.use('android.provider.Settings$Secure').getString(getContext(), 'android_id'));
}
```

Sources: [README.md:1727-1733]()

## Location Spoofing

Location-aware applications can be tested by spoofing the device location:

```javascript
Java.perform(() => {
    var Location = Java.use('android.location.Location');
    Location.getLatitude.implementation = function() {
        return LATITUDE;
    }
    Location.getLongitude.implementation = function() {
        return LONGITUDE;
    }
})
```

Sources: [README.md:1748-1756]()

## Advanced Techniques

### Hooking Multiple Method Overloads

Many Android APIs have overloaded methods with different parameter types. This script hooks all overloads of a method:

```javascript
function hookOverloads(className, func) {
  var clazz = Java.use(className);
  var overloads = clazz[func].overloads;
  for (var i in overloads) {
    if (overloads[i].hasOwnProperty('argumentTypes') || overloads[i]['argumentTypes'] != undefined) {
      var parameters = [];
      var curArgumentTypes = overloads[i].argumentTypes, args = [], argLog = '[';
      for (var j in curArgumentTypes) {
        var cName = curArgumentTypes[j].className;
        parameters.push(cName);
        argLog += "'(" + cName + ") ' + v" + j + ",";
        args.push('v' + j);
      }
      argLog += ']';
      var script = "var ret = this." + func + '(' + args.join(',') + ") || '';\n"
        + "console.log(JSON.stringify(" + argLog + "));\n"
        + "return ret;"
      args.push(script);
      clazz[func].overload.apply(this, parameters).implementation = Function.apply(null, args);
    }
  }
}
```

Sources: [README.md:1816-1840]()

### Creating and Registering BroadcastReceivers

Dynamically creating and registering broadcast receivers allows for interception of system or application broadcasts:

```javascript
Java.perform(() => {
    const MyBroadcastReceiver = Java.registerClass({
        name: 'MyBroadcastReceiver',
        superClass: Java.use('android.content.BroadcastReceiver'),
        methods: {
            onReceive: [{
                returnType: 'void',
                argumentTypes: ['android.content.Context', 'android.content.Intent'],
                implementation: function(context, intent) {
                    // Implementation code
                }
            }]
        },
    });
    let ctx = Java.use('android.app.ActivityThread').currentApplication().getApplicationContext();
    ctx.registerReceiver(MyBroadcastReceiver.$new(), Java.use('android.content.IntentFilter').$new('com.example.JAVA_TO_AGENT'));
});
```

Sources: [README.md:1858-1874]()

## Monitoring Application Data

### SharedPreferences Monitoring

Android applications often store settings and data in SharedPreferences:

```javascript
Java.perform(function() {
    var shared_pref_class = Java.use('android.app.SharedPreferencesImpl$EditorImpl');

    shared_pref_class.putString.overload('java.lang.String', 'java.lang.String').implementation = function(k, v) {
        console.log('Shared preference updated: ', k, '=', v);
        return this.putString(k, v);
    }

    // Similar hooks for other data types (putInt, putBoolean, etc.)
});
```

Sources: [README.md:1426-1458]()

## Next Steps

This page has covered the core Android instrumentation techniques available in Frida-Snippets. For more specialized techniques, see:

- [Native Library Monitoring](#4.1.1) - Detailed techniques for detecting and monitoring native library loading
- [File Operations Monitoring](#4.1.2) - Guide on intercepting and dumping files created by Android applications
- [Native Method Arguments](#4.1.3) - Advanced techniques for hooking native methods and inspecting their arguments

For general instrumentation techniques that work across platforms, see [Core Instrumentation Techniques](#2).

---

# Page: Native Library Monitoring

# Native Library Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/check_for_native_calls.py](scripts/check_for_native_calls.py)

</details>



## Purpose and Scope

This document covers techniques for detecting and monitoring the loading of native libraries in Android applications using Frida. Native libraries, typically written in C/C++ and compiled to platform-specific code, provide performance-critical functionality and are accessed through the Java Native Interface (JNI). Monitoring when and how these libraries are loaded can be crucial for understanding application behavior and identifying potential security issues.

For monitoring file operations created by applications, see [File Operations Monitoring](#4.1.2). For inspecting native method arguments, see [Native Method Arguments](#4.1.3).

## Overview of Native Libraries in Android

Native libraries in Android applications are typically loaded through calls to `System.loadLibrary()`, `System.load()`, or their equivalents in the `Runtime` class. Once loaded, these libraries can expose native methods to Java code through JNI.

```mermaid
flowchart TD
    subgraph "Android Application"
        A["Java Code"] --> B["System.loadLibrary()"]
        A --> C["Runtime.loadLibrary()"]
        B --> D["JNI Bridge"]
        C --> D
        D --> E["Native Libraries (.so files)"]
        E --> F["Native Methods"]
        F --> D
        D --> A
    end
```

Sources: [scripts/check_for_native_calls.py:17-63]()

## Native Library Loading Detection

The primary tool for detecting native library loading is a Frida script that hooks into the system methods responsible for loading native libraries. This interception allows for real-time notification when libraries are loaded, along with stack traces that reveal which part of the application triggered the loading.

### Implementation Details

The native library monitoring script works by intercepting four key methods:

| Method | Description |
|--------|-------------|
| `System.load()` | Loads a library from a specific path |
| `System.loadLibrary()` | Loads a library using the standard library search path |
| `Runtime.load()` | Same as System.load() but through Runtime instance |
| `Runtime.loadLibrary()` | Same as System.loadLibrary() but through Runtime instance |

When any of these methods are called, the script captures information about the library being loaded and generates a stack trace to show the execution path that led to the library loading.

```mermaid
sequenceDiagram
    title "Native Library Loading Detection Flow"
    participant App as "Android App"
    participant Hooks as "Frida Hooks"
    participant System as "System/Runtime Classes"
    participant Native as "Native Library"
    
    App->>System: System.loadLibrary("native-lib")
    System->>Hooks: Intercepted by Frida
    Hooks->>Hooks: Capture library name
    Hooks->>Hooks: Generate stack trace
    Hooks->>System: Forward original call
    System->>Native: Load library
    Native-->>System: Loading complete
    System-->>App: Return to app
    Hooks->>App: Report library loaded with stack trace
```

Sources: [scripts/check_for_native_calls.py:17-73]()

### Usage Example

The script operates by attaching to a target application, either at launch time or to an already running process. When a native library is loaded, the script outputs:

1. The library being loaded
2. A stack trace showing the call path that led to loading the library
3. Markers to separate different loading events

This information helps identify:
- Which libraries are being loaded
- When during the application's execution they are loaded
- What components of the application depend on native code
- Potential security concerns related to native library usage

## Revealing Hidden Native Methods

Beyond detecting library loading, Frida can also reveal native methods that may not be explicitly visible in the application's code. This is particularly useful for reverse engineering obfuscated applications.

### Detecting Manually Registered Native Methods

Some applications use manual JNI registration techniques to make native methods harder to discover. The `RevealNativeMethods` function hooks into the JNI registration process to expose these hidden methods.

```mermaid
flowchart TD
    subgraph "Native Method Discovery"
        A["Java.vm.getEnv()"] --> B["Intercept FindClass"]
        A --> C["Intercept RegisterNatives"]
        B --> D["Map Class Names to Addresses"]
        C --> E["Extract Native Method Information"]
        E --> F["Report Name, Signature, and Address"]
    end
```

Sources: [README.md:860-905]()

The script provides detailed information about each native method:
- Module name that contains the native implementation
- Package and class that exposes the method
- Method name and JNI signature
- Memory address of the native implementation

## Integration with Other Tools

Native library monitoring works well in combination with other Frida snippets:

1. **Module Listing**: Enumerate all loaded modules to identify which libraries are present in memory
2. **JNI Argument Printing**: Inspect arguments passed to native methods
3. **Memory Scanning**: Locate specific patterns in memory segments of native libraries
4. **Hooking by Address**: Set hooks on specific addresses within native libraries
5. **Early Hooking**: Set hooks before native libraries are fully initialized

## Advanced Use Cases

### Security Auditing

Native libraries may contain vulnerabilities like buffer overflows that aren't possible in Java code. Monitoring can help identify libraries that process sensitive data and should be audited.

### Performance Analysis

By tracking when libraries are loaded, you can optimize application startup time by delaying non-critical native code loading.

### Anti-Tampering Assessment

Some applications use native libraries for security checks. Monitoring can help identify anti-tampering or root detection mechanisms.

### Debugging Native Crashes

When applications crash in native code, understanding which libraries are involved can accelerate debugging.

## Common Challenges

1. **Library name obfuscation**: Applications may obfuscate library names or use dynamic techniques to generate names at runtime.
2. **Custom loaders**: Some applications implement custom loading mechanisms to bypass standard methods.
3. **Multiple loading methods**: An application might use different loading techniques in different components.
4. **Memory limitations**: Extensive stack trace generation may impact performance on memory-constrained devices.

Sources: [scripts/check_for_native_calls.py:1-84](), [README.md:856-974]()

---

# Page: File Operations Monitoring

# File Operations Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/dump_dynamically_created_files.py](scripts/dump_dynamically_created_files.py)

</details>



## Purpose and Scope

This page describes how to monitor and intercept file operations in Android applications using Frida. The system enables security researchers and developers to capture files dynamically created at runtime, which can be useful for analyzing how apps store sensitive data, examining configuration files generated during execution, or retrieving otherwise inaccessible files from an application's sandbox.

For monitoring native library activities, see [Native Library Monitoring](#4.1.1). For viewing system-wide file access, see [Intercept Open](#2).

Sources: [scripts/dump_dynamically_created_files.py:1-120]()

## Technical Overview

File Operations Monitoring works by hooking into Android's Java file I/O operations. The system intercepts file creation and write operations, captures the data being written, and saves it to the researcher's local machine for analysis.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Host Machine"
        A["Python Script"]
        B["File Storage"]
    end
    
    subgraph "Android Device"
        C["Target Application"]
        D["Frida Server"]
        E["Java FileOutputStream"]
    end
    
    A -- "1. Injects JS code" --> D
    D -- "2. Hooks" --> E
    C -- "3. Uses" --> E
    E -- "4. Intercepts data" --> D
    D -- "5. Sends file data" --> A
    A -- "6. Saves files" --> B

    classDef default stroke-width:1px;
```

Sources: [scripts/dump_dynamically_created_files.py:23-109](), [README.md:375-397]()

## Core Components

The file operations monitoring system consists of two main components:

1. **Python Controller** - Orchestrates the monitoring process by:
   - Spawning or attaching to the target application
   - Injecting JavaScript code into the process
   - Receiving intercepted file data
   - Saving captured files to the local filesystem

2. **JavaScript Hooks** - Injected into the target application to:
   - Intercept `FileOutputStream` constructor calls
   - Capture data written to files
   - Collect file content and send it back to the Python controller

Sources: [scripts/dump_dynamically_created_files.py:8-21](), [scripts/dump_dynamically_created_files.py:111-119]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant FOS as "FileOutputStream"
    participant Hooks as "Frida JS Hooks"
    participant Script as "Python Script"
    participant Storage as "Local Storage"
    
    App->>FOS: "new FileOutputStream(file)"
    FOS-->>Hooks: Constructor intercepted
    Hooks->>Script: Send filename info
    App->>FOS: "write(byte[], offset, length)"
    FOS-->>Hooks: Write intercepted
    Hooks->>Hooks: Store bytes in buffer
    App->>FOS: "close()"
    FOS-->>Hooks: Close intercepted
    Hooks->>Script: Send collected file data
    Script->>Storage: Save file with original name
    
    Note over Script,Storage: Files saved in ./dump/{APP_NAME}/
```

Sources: [scripts/dump_dynamically_created_files.py:23-109]()

## Implementation Details

### Hooking FileOutputStream

The system intercepts four different constructor overloads of `java.io.FileOutputStream`:

1. `FileOutputStream(String filename)`
2. `FileOutputStream(File file)`
3. `FileOutputStream(String filename, boolean append)`
4. `FileOutputStream(File file, boolean append)`

It also hooks the `write(byte[], int offset, int length)` method to capture data being written and the `close()` method to signal when all data has been collected.

Sources: [scripts/dump_dynamically_created_files.py:33-42](), [scripts/dump_dynamically_created_files.py:54-92]()

### File Content Collection

When a file is written to, the system:

1. Stores each written byte in a buffer
2. Tracks the file path for later reference
3. Upon file close, sends the complete file data to the Python script

```mermaid
flowchart LR
    A["File Write\nOperation"] --> B["Intercept byte array"]
    B --> C["Store in buffer"]
    D["File Close\nOperation"] --> E["Send buffer to\nPython script"]
    E --> F["Reset buffer"]
    
    classDef default stroke-width:1px;
```

Sources: [scripts/dump_dynamically_created_files.py:94-106]()

### Output Format

The captured files are stored in a local directory structure:

```
./dump/
└── com.package.name/
    ├── file1.txt
    ├── file2.xml
    └── ...
```

The original filenames are preserved, but only the base filename is used (path information is stripped).

Sources: [scripts/dump_dynamically_created_files.py:8-17]()

## Usage Guide

### Prerequisites

- Frida installed on host machine
- Frida server running on target Android device
- USB debugging enabled on target device

### Setup Steps

1. Connect Android device to host machine
2. Update the `APP_NAME` variable with your target package name
3. Run the script with `python dump_dynamically_created_files.py`

### Example Usage

To monitor files created by an application with package name `com.example.app`:

```python
# Modify APP_NAME in the script
APP_NAME = 'com.example.app'
```

Then run the script:

```bash
$ python dump_dynamically_created_files.py
[*] Intercepting [12345]
[*] File opened for write /data/data/com.example.app/files/config.json
[*] Got 1024 bytes!
[*] Successfully dumped to config.json
```

Sources: [scripts/dump_dynamically_created_files.py:5-6](), [scripts/dump_dynamically_created_files.py:111-119]()

## Technical Details

### Communication Mechanism

The script uses Frida's messaging system to communicate between the Python controller and the JavaScript hooks:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| "File opened for write" | JS → Python | Notifies when a file is opened for writing |
| "Got X bytes!" | JS → Python | Reports the size of captured data |
| Data payload | JS → Python | Sends the actual file content and name |

When a file is closed, the JavaScript hook sends a message containing:
- The filename (just the base name)
- The complete file content as an array of bytes

Sources: [scripts/dump_dynamically_created_files.py:8-20](), [scripts/dump_dynamically_created_files.py:44-52]()

### Implementation Considerations

1. **Memory Usage**: The system stores the entire file content in memory before sending, which could cause issues with very large files.

2. **Binary Files**: The system supports both text and binary files by working with raw bytes.

3. **File Names**: Only the base filename is used for storage, potentially overwriting files with the same name from different directories.

4. **Real-time Monitoring**: The system intercepts files as they are created, allowing for real-time analysis of application behavior.

## Related Techniques

File Operations Monitoring is part of a larger toolkit for analyzing application behavior. Similar techniques include:

| Technique | Purpose | Related Wiki Section |
|-----------|---------|---------------------|
| Intercept Open | Monitor file open operations at the native level | [Intercept Open](#3) |
| Log SQLite Query | Monitor database operations | [Log SQLite Query](#3.1) |
| File Access (iOS) | Monitor file operations on iOS | [File Access](#4.2) |

Sources: [README.md:375-397](), [README.md:686-698](), [README.md:2037-2046]()

## Technical Comparison with Native Interception

| Feature | Java FileOutputStream Hooking | Native `open()` Hooking |
|---------|--------------------------------|-------------------------|
| Target | Java applications | All applications (including native) |
| Implementation | Hooks Java methods | Hooks libc functions |
| Captured Data | Complete file content | File paths only (by default) |
| Platform | Android only | Android/iOS/Linux |
| Memory Usage | Higher (stores complete files) | Lower (logs only) |

Sources: [README.md:375-397](), [scripts/dump_dynamically_created_files.py:23-109]()

By using File Operations Monitoring, researchers can gain valuable insights into how applications create and manipulate files at runtime, which is essential for security analysis, debugging, and reverse engineering efforts.

---

# Page: Native Method Arguments

# Native Method Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/print_native_method_arguments.py](scripts/print_native_method_arguments.py)

</details>



This document provides a detailed guide on hooking native methods in Android applications and examining their arguments using Frida. This functionality is particularly useful for reverse engineers and security researchers who need to understand how native libraries interact with the Android system and Java layer.

## Purpose and Scope

The native method argument inspection system allows you to:
1. Identify native methods in shared libraries
2. Hook these methods at runtime
3. Capture and display the arguments passed to these methods
4. Monitor when specific native methods are called

This document focuses specifically on the inspection of native method arguments. For techniques on detecting native library loading, see [Native Library Monitoring](#4.1.1).

## Overview

```mermaid
flowchart TD
    A["Native Method Arguments System"]
    B["Symbol Extraction"]
    C["Hook Generation"]
    D["Runtime Interception"]
    E["Argument Inspection"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B -->|"Uses nm utility"| B1["Extract symbols from .so"]
    B -->|"Parse output"| B2["Identify methods and signatures"]
    
    C -->|"Generate JS"| C1["Create Frida script"]
    C -->|"Customize by type"| C2["Type-specific argument handling"]
    
    D -->|"Monitor dlopen"| D1["Detect library loading"]
    D -->|"Attach to address"| D2["Hook at method address"]
    
    E -->|"Convert values"| E1["Type-appropriate conversion"]
    E -->|"Format output"| E2["JSON output of arguments"]
```

Sources: [scripts/print_native_method_arguments.py:7-24](), [README.md:996-1017]()

## How It Works

The system works by utilizing Frida's instrumentation capabilities along with native binary analysis to hook into specific native methods and extract their arguments at runtime.

```mermaid
sequenceDiagram
    participant User
    participant Script as "print_native_method_arguments.py"
    participant NM as "nm utility"
    participant Frida
    participant App as "Target Application"
    participant Library as "Native Library"
    
    User->>Script: Run with app, module, method params
    Script->>NM: Extract symbols from module
    NM-->>Script: Return symbol information
    Script->>Script: Parse symbols and find target method
    Script->>Script: Generate JavaScript hook
    Script->>Frida: Spawn application and attach
    Frida->>App: Instrument application
    Script->>Frida: Load hook script
    Frida->>App: Install dlopen hook
    App->>Library: dlopen loads library
    Frida->>Library: Install method hook
    Library->>Frida: Method call intercepted
    Frida->>Script: Send argument data
    Script->>User: Display arguments
```

Sources: [scripts/print_native_method_arguments.py:75-119]()

### Component Breakdown

1. **Symbol Extraction**: Uses the `nm` utility to extract symbols from native libraries
2. **Symbol Parsing**: Parses the output to identify methods, their addresses, and argument types
3. **Hook Script Generation**: Creates a JavaScript script for Frida that hooks the target method
4. **Runtime Monitoring**: Monitors for the loading of the target library and hooks the method
5. **Argument Conversion**: Converts native arguments to appropriate JavaScript representations

## Usage

The script requires three main parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--app` | The application package name | `com.example.app` |
| `--module` | The native library name | `libexample.so` |
| `--method` | The method name to hook | `SomeClass::someMethod` |

If the `--method` parameter is omitted, the script will display a list of available methods from the specified module for selection.

### Command-Line Example

```
python3 print_native_method_arguments.py --app com.example.app --module libexample.so --method SomeClass::someMethod
```

Sources: [scripts/print_native_method_arguments.py:122-129]()

### Interactive Method Selection

When running without the `--method` parameter, the script will:
1. Extract all symbols from the target library
2. Filter them to show only methods with arguments
3. Display a numbered list for selection
4. Prompt you to enter the number of the method you want to hook

```
$ python3 print_native_method_arguments.py --app com.example.app --module libexample.so
   0) SomeClass::method1 (2)
   1) SomeClass::method2 (3)
   2) AnotherClass::doSomething (1)
Enter symbol number: 
```

Sources: [scripts/print_native_method_arguments.py:90-103]()

## Technical Implementation

### Argument Type Handling

The script maps C/C++ data types to appropriate JavaScript readers to correctly interpret the arguments:

| C/C++ Type | JavaScript Handling |
|------------|---------------------|
| `int` | `args[i].toInt32()` |
| `unsigned int` | `args[i].toInt32()` |
| `std::string` | `Memory.readUtf8String(Memory.readPointer(args[i]))` |
| `bool` | `Boolean(args[i])` |

Additional data types can be added to the `switch` function as needed.

Sources: [scripts/print_native_method_arguments.py:8-22]()

### Hook Generation

The script generates a Frida JavaScript hook that:

1. Monitors for `dlopen` calls to detect when the target library is loaded
2. When the library is loaded, hooks the specified method at its offset
3. When the method is called, captures and logs the arguments

The generated hook also converts the arguments to appropriate JavaScript types based on the method signature.

Sources: [scripts/print_native_method_arguments.py:45-72]()

## Native Method Symbol Analysis

The script uses the `nm` utility to extract symbol information from native libraries. This utility provides details about:

- Symbol addresses
- Symbol types (function, data, etc.)
- Symbol names (including method names)
- Argument types (through name demangling)

Symbol types are indicated by single-letter codes:

| Code | Description |
|------|-------------|
| `T` | Symbol is in the text (code) section |
| `U` | Symbol is undefined |
| `D` | Symbol is in the initialized data section |
| `B` | Symbol is in the uninitialized data section |

Sources: [scripts/print_native_method_arguments.py:133-164]()

## Integration with Android Application Analysis

```mermaid
flowchart LR
    subgraph "Host Machine"
        A["print_native_method_arguments.py"]
        B["nm utility"]
    end
    
    subgraph "Target Device"
        C["Frida Server"]
        D["Android Application"]
        E["Native Library (.so)"]
    end
    
    A -->|"Extract symbols"| B
    B -->|"Return symbols"| A
    A -->|"Connect via USB"| C
    C -->|"Inject JS"| D
    D -->|"Load"| E
    E -->|"Intercept calls"| C
    C -->|"Return data"| A
```

Sources: [scripts/print_native_method_arguments.py:109-119]()

## Frida Script Structure

The generated Frida script follows this structure:

1. **Library Loading Detection**:
   ```javascript
   Interceptor.attach(Module.findExportByName(null, "dlopen"), {
       onEnter: function(args) {
           // Store library name
       },
       onLeave: function(retval) {
           // Check if target library and set up method hook
       }
   });
   ```

2. **Method Hooking**:
   ```javascript
   Interceptor.attach(Module.findBaseAddress(moduleName).add(nativeFuncAddr), {
       onEnter: function(args) {
           // Log arguments with appropriate type conversions
       }
   });
   ```

Sources: [scripts/print_native_method_arguments.py:46-62]()

## Practical Example Workflow

When running the script:

1. The script calls `nm` to extract symbols from the native library
2. It parses the output to identify methods and their signatures
3. The user selects a method to hook (or provides it via the command line)
4. The script generates a custom Frida script for that method
5. Frida attaches to the application and injects the script
6. When the library is loaded, the script hooks the target method
7. When the method is called, arguments are captured and logged

The logged output will look similar to:
```
[*] dlopen called with: /data/app/com.example.app-1/lib/arm64/libexample.so
[*] hook invoked {
	"1": 42,
	"2": "Hello, World!",
	"3": true
}
```

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Method not found | Ensure the correct library and method name are specified |
| Incorrect argument parsing | Add or modify type handlers in the `switch` function |
| Library not loading | Verify the application actually loads the specified library |
| Frida connection issues | Ensure Frida server is running on the target device |

## Conclusion

The Native Method Arguments system provides a powerful way to inspect the inner workings of native libraries in Android applications. By hooking into specific methods and analyzing their arguments, you can gain insights into how the application interacts with the native layer, which is particularly useful for security analysis, debugging, and reverse engineering.

Sources: [scripts/print_native_method_arguments.py](), [README.md:992-1125]()

---

# Page: iOS Instrumentation

# iOS Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/objc_ssl_unppining_helper.js](scripts/objc_ssl_unppining_helper.js)

</details>



This page documents how to use Frida for instrumenting iOS applications. It covers the core techniques for interacting with the Objective-C runtime, method hooking, bypassing security mechanisms, and extracting information from iOS applications. For Android-specific instrumentation, see [Android Instrumentation](#4.1).

## Overview of iOS Instrumentation

iOS instrumentation with Frida enables dynamic analysis of iOS applications through runtime modification and monitoring. Unlike static analysis, which examines application code without execution, Frida allows you to observe and modify behavior while the application is running.

```mermaid
graph TD
    DevMachine["Developer Machine"] --> |"USB/Network"| iOSDevice["iOS Device"]
    iOSDevice --> |"Hosts"| FridaServer["Frida Server"]
    FridaServer --> |"Injects into"| TargetApp["Target iOS Application"]
    DevMachine --> |"Runs"| FridaScript["Frida Scripts"]
    FridaScript --> |"Controls"| FridaServer
    TargetApp --> |"Uses"| ObjCRuntime["Objective-C Runtime"]
    TargetApp --> |"Interacts with"| iOSServices["iOS System Services"]
    TargetApp --> |"Accesses"| AppData["App Data Storage"]
    FridaServer --> |"Manipulates"| ObjCRuntime
    FridaServer --> |"Monitors"| iOSServices
    FridaServer --> |"Reads/Writes"| AppData
```

Sources: [README.md:62-76](), [scripts/objc_ssl_unppining_helper.js:19-27]()

## Objective-C Runtime Instrumentation

The Objective-C runtime is the foundation of most iOS applications. Frida provides comprehensive access to this runtime through the `ObjC` global object, allowing dynamic inspection and modification of classes, methods, and objects.

### Working with Classes and Methods

```javascript
// Access an Objective-C class
var UIDevice = ObjC.classes.UIDevice;

// Call a method
var currentDevice = UIDevice.currentDevice();

// Access a property
var systemVersion = currentDevice.systemVersion().toString();
```

### Class Observation

The repository includes utilities for monitoring the behavior of Objective-C classes:

```mermaid
flowchart TD
    Start["Start Observation"] --> EnumerateMethods["Enumerate Class Methods"]
    EnumerateMethods --> AttachInterceptors["Attach Interceptors to Methods"]
    AttachInterceptors --> OnEnter["Method Entry: Log Arguments"]
    OnEnter --> MethodExecution["Method Execution"]
    MethodExecution --> OnLeave["Method Exit: Log Return Value"]
    OnLeave --> LogResult["Log Complete Information"]
    
    subgraph "Each Method Call"
        OnEnter
        MethodExecution
        OnLeave
        LogResult
    end
```

Sources: [README.md:2054-2095]()

## Common iOS Instrumentation Techniques

### Observing Classes

The `observeClass` function monitors all methods of a specified class, logging calls, arguments, and return values:

```javascript
function observeClass(name) {
    var k = ObjC.classes[name];
    k.$ownMethods.forEach(function(m) {
        var impl = k[m].implementation;
        console.log('Observing ' + name + ' ' + m);
        Interceptor.attach(impl, {
            onEnter: function(a) {
                // Log method entry and arguments
            },
            onLeave: function(r) {
                // Log return value
            }
        });
    });
}
```

Sources: [README.md:2054-2095]()

### Accessing File System

Monitor file access operations in iOS applications:

```javascript
Interceptor.attach(ObjC.classes.NSFileManager['- fileExistsAtPath:'].implementation, {
    onEnter: function (args) {
        console.log('File access: ', ObjC.Object(args[2]).toString());
    }
});
```

Sources: [README.md:2039-2045]()

### Extracting Device Information

Extract device properties for environment fingerprinting:

```javascript
var UIDevice = ObjC.classes.UIDevice.currentDevice();
UIDevice.$ownMethods
  .filter(function(method) { 
    return method.indexOf(':') == -1 && method.indexOf('+') == -1
  })
  .forEach(function(method) { 
    console.log(method, ':', UIDevice[method]())
  });
```

Sources: [README.md:2572-2583]()

## SSL/TLS Certificate Pinning Bypass

One of the most common use cases for iOS instrumentation is bypassing certificate pinning for security analysis. The repository includes a dedicated helper script for this purpose.

```mermaid
flowchart TD
    App["iOS Application"] --> SSLConnection["SSL/TLS Connection"]
    SSLConnection --> CertValidation["Certificate Validation"]
    
    FridaScript["SSL Unpinning Script"] --> |"Intercepts"| SecurityFunctions["Security Functions"]
    SecurityFunctions --> |"Would normally perform"| CertValidation
    FridaScript --> |"Forces"| ModifiedValues["Modified Return Values"]
    ModifiedValues --> |"Always returns Valid"| CertValidation
    
    CertValidation --> |"Connection Proceeds"| SSLConnection
```

The SSL unpinning helper script works by:

1. Searching iOS modules for security-related functions using regex patterns
2. Attaching interceptors to matching functions
3. Optionally overriding return values to bypass certificate validation

Key patterns the script looks for include:
- Certificate validation methods (`/cert/i`)
- Trust evaluation functions (`/trust/i`)
- SSL-related functions (`/ssl/i`)
- Verification functions (`/verify/i`)

Sources: [scripts/objc_ssl_unppining_helper.js:1-105]()

## Advanced iOS Instrumentation Techniques

### Taking Screenshots Programmatically

Capture the screen contents of an iOS application:

```javascript
function screenshot() {
  ObjC.schedule(ObjC.mainQueue, function() {
    var view = ObjC.classes.UIWindow.keyWindow();
    var bounds = view.bounds();
    var size = bounds[1];
    // Capture screenshot logic
    // ...
  });
}
```

Sources: [README.md:2657-2688]()

### Extracting Cookies

Retrieve HTTP cookies stored by the application:

```javascript
var cookieJar = {};
var cookies = ObjC.classes.NSHTTPCookieStorage.sharedHTTPCookieStorage().cookies();
for (var i = 0, l = cookies.count(); i < l; i++) {
  var cookie = cookies['- objectAtIndex:'](i);
  cookieJar[cookie.Name()] = cookie.Value().toString();
}
```

Sources: [README.md:2162-2172]()

### Monitoring System Logs

Intercept system logging to capture application debug information:

```javascript
var logFunc = Module.findExportByName('libsystem_trace.dylib', '_os_log_impl');
Interceptor.attach(logFunc, {
  onEnter: function(args) {
    var type = args[2]; 
    var format = args[3];
    console.log(JSON.stringify({
      type: type,
      format: format.readCString()
    }));
  }
});
```

Sources: [README.md:1965-1998]()

### Monitoring SSH Commands

For applications that use SSH, monitor command execution:

```javascript
Interceptor.attach(ObjC.classes.NMSSHChannel['- execute:error:timeout:'].implementation, {  
  onEnter: function(args) {  
    this.cmd = ObjC.Object(args[2]).toString();
    this.timeout = args[4];
  }, 
  onLeave: function(retval) {  
    console.log(`CMD: ${this.cmd} Timeout: ${this.timeout} Ret: ${retval}`);
  }  
}); 
```

Sources: [README.md:2736-2744]()

## iOS Instrumentation Workflow

The typical workflow for instrumenting iOS applications with Frida follows these steps:

```mermaid
flowchart LR
    Setup["Setup Environment"] --> Identify["Identify Target Functions"]
    Identify --> Develop["Develop Frida Script"]
    Develop --> Execute["Execute Script"]
    Execute --> Analyze["Analyze Results"]
    Analyze --> Refine["Refine Script"]
    Refine --> Execute
    
    subgraph "iOS Application Analysis Targets"
        ClassHierarchy["Class Hierarchy"]
        NetworkRequests["Network Requests"]
        FileOperations["File Operations"]
        UIInteractions["UI Interactions"]
        Authentication["Authentication"]
    end
    
    Identify --> ClassHierarchy
    Identify --> NetworkRequests
    Identify --> FileOperations
    Identify --> UIInteractions
    Identify --> Authentication
```

Sources: [README.md:62-76](), [scripts/objc_ssl_unppining_helper.js:19-27]()

## Reference Table: Key iOS Instrumentation Functions

| Category | Function | Purpose |
|----------|----------|---------|
| Class Analysis | `ObjC.classes` | Access all loaded Objective-C classes |
| | `ObjC.choose()` | Find instances of a class in memory |
| | `observeClass()` | Monitor all methods of a class |
| Method Hooking | `Interceptor.attach()` | Hook a method to observe/modify behavior |
| | `implementation = function(){}` | Replace method implementation |
| UI Manipulation | `UIAlertController` | Create alert dialogs |
| | `takeScreenshot()` | Capture screen contents |
| Security | `SSLUnpinning` | Bypass certificate validation |
| File System | `NSFileManager` hooks | Monitor file operations |
| Network | `NSHTTPCookieStorage` | Access HTTP cookies |
| | `NMSSHChannel` | Monitor SSH operations |
| Device Info | `UIDevice.currentDevice()` | Access device properties |

Sources: [README.md:62-76](), [README.md:2162-2172](), [README.md:2039-2045](), [README.md:2572-2583](), [scripts/objc_ssl_unppining_helper.js:1-105]()

## Implementation Considerations

When instrumenting iOS applications, keep in mind:

1. **Performance Impact**: Heavy instrumentation can significantly slow down the application
2. **Jailbreak Detection**: Many apps implement checks that can detect Frida
3. **iOS Version Compatibility**: Some techniques are version-specific
4. **Process Attachment**: Attach to the correct process for apps with multiple processes
5. **Error Handling**: Implement proper error handling to avoid crashing the target app

For advanced SSL/TLS certificate pinning bypass techniques, see [SSL/TLS Certificate Pinning Bypass](#4.2.1).

Sources: [README.md:62-76](), [scripts/objc_ssl_unppining_helper.js:19-27]()

---

# Page: SSL/TLS Certificate Pinning Bypass

# SSL/TLS Certificate Pinning Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/objc_ssl_unppining_helper.js](scripts/objc_ssl_unppining_helper.js)

</details>



## Purpose and Scope

This document describes techniques for bypassing SSL/TLS certificate pinning in iOS applications using Frida. Certificate pinning is a security measure implemented by applications to prevent man-in-the-middle attacks by validating server certificates against a predefined set of trusted certificates. Bypassing this mechanism is essential for security researchers and penetration testers who need to analyze encrypted network traffic.

For Android SSL/TLS pinning bypass techniques, see the Android Instrumentation section [Android Instrumentation](#4.1).

## Certificate Pinning Overview

### What is Certificate Pinning?

Certificate pinning is a security technique where an application hard-codes or stores the expected certificate or public key of a server it communicates with. When establishing a connection, the application verifies that the server's certificate matches the pinned certificate, rather than just trusting the device's certificate store.

```mermaid
flowchart TD
    subgraph "Normal HTTPS Connection"
        A["Mobile App"] -->|"1. Connect to HTTPS server"| B["Server"]
        B -->|"2. Present certificate"| A
        A -->|"3. Verify against device CA store"| C["Device CA Store"]
        A -->|"4. Establish secure connection"| B
    end
```

Sources: [scripts/objc_ssl_unppining_helper.js:4-5]()

```mermaid
flowchart TD
    subgraph "Certificate Pinning"
        A["Mobile App"] -->|"1. Connect to HTTPS server"| B["Server"]
        B -->|"2. Present certificate"| A
        A -->|"3. Compare certificate with pinned certificate"| D["Pinned Certificate\nin App Bundle"]
        A -->|"4. If match, establish secure connection"| B
        A -->|"5. If no match, reject connection"| E["Connection Failed"]
    end
```

Sources: [scripts/objc_ssl_unppining_helper.js:4-5]()

## Bypass Implementation in Frida Snippets

The Frida Snippets repository provides a script specifically designed to bypass certificate pinning in iOS applications by intercepting and modifying the behavior of certificate validation methods.

### Key Components

```mermaid
flowchart TD
    subgraph "SSL Pinning Bypass System"
        A["objc_ssl_unppining_helper.js"] -->|"Uses"| B["Module Filtering"]
        A -->|"Uses"| C["Method Interception"]
        A -->|"Uses"| D["Return Value Override"]
        
        B -->|"Configures"| E["moduleKeyWords\nRegex Patterns"]
        C -->|"Targets"| F["methodKeyWords\nRegex Patterns"]
        D -->|"Based on"| G["overrideKeyWords\nRegex Patterns"]
        
        H["Process.enumerateModules()"] -->|"Feeds"| B
        I["Module.enumerateSymbols()"] -->|"Feeds"| C
        J["Interceptor.attach()"] -->|"Implements"| D
    end
```

Sources: [scripts/objc_ssl_unppining_helper.js:11-17](), [scripts/objc_ssl_unppining_helper.js:40-68]()

### Configuration Options

The script can be configured by modifying three regex pattern arrays:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `moduleKeyWords` | Filters modules to search for target methods | `[/.*/]` (All modules, not recommended) |
| `methodKeyWords` | Identifies certificate validation methods | `[/cert/i, /trust/i, /ssl/i, /verify/i, /509/]` |
| `overrideKeyWords` | Specifies methods to force return value of `1` | `[]` (Empty by default) |

Sources: [scripts/objc_ssl_unppining_helper.js:11-17]()

## Technical Implementation

### Method Interception Process

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant Script as "objc_ssl_unppining_helper.js"
    participant ObjC as "Objective-C Runtime"
    participant SSL as "SSL Validation Methods"
    
    Script->>ObjC: Check if ObjC runtime is available
    Script->>ObjC: Enumerate loaded modules
    loop For each matching module
        Script->>ObjC: Enumerate symbols
        loop For each matching method
            Script->>SSL: Attach interceptor
            Note over Script,SSL: Monitor calls & returns
        end
    end
    App->>SSL: Call certificate validation
    SSL->>Script: onEnter callback
    Script->>ObjC: Log method call
    SSL->>Script: onLeave callback
    Script->>ObjC: Log return value
    alt Method matches overrideKeyWords
        Script->>SSL: Replace return value with 1
    end
    SSL->>App: Return (possibly modified) result
```

Sources: [scripts/objc_ssl_unppining_helper.js:28-72](), [scripts/objc_ssl_unppining_helper.js:85-105]()

### Code Implementation Details

The script operates through these key functions:

1. **Module and Method Filtering**: Uses regex patterns to identify relevant modules and methods

```
matchesRegex(regexList, str)
```

This function checks if a string matches any of the provided regex patterns, allowing for flexible targeting of SSL-related methods.

Sources: [scripts/objc_ssl_unppining_helper.js:75-81]()

2. **Method Interception**: Attaches to matched methods to log and potentially modify their behavior

```
intercept(module, func)
```

This function attaches a Frida interceptor to the specified module and function, logging calls and return values. If the function matches the override patterns, it replaces the return value with `1` to force certificate validation to succeed.

Sources: [scripts/objc_ssl_unppining_helper.js:85-105]()

## Usage Guide

### Prerequisites

- Jailbroken iOS device
- Frida server installed (available through Cydia, package: re.frida.server)
- Frida client installed on your computer
- USB connection between your computer and iOS device

### Deployment Steps

1. Connect your jailbroken iOS device to your computer
2. Start the target application on the device
3. Run the script using Frida:

```
frida -U [APP_PROCESS_NAME] -l [PATH_TO_SCRIPT]
```

4. Interact with the application to trigger certificate validation functions
5. Observe the console output for intercepted methods

Sources: [scripts/objc_ssl_unppining_helper.js:19-27]()

### Customization for Specific Applications

For more targeted interception, modify the regex patterns in the script:

1. **Limit Module Scope**: Restrict `moduleKeyWords` to target specific libraries
2. **Refine Method Targeting**: Update `methodKeyWords` to match the specific certificate validation methods used by the application
3. **Override Behavior**: Populate `overrideKeyWords` with methods that should return `1` to bypass validation

Sources: [scripts/objc_ssl_unppining_helper.js:11-17]()

## Implementation Variations

While the current implementation uses regex patterns to identify and hook certificate validation methods, alternative approaches include:

1. **Hard-coded Method Names**: Directly targeting known method names for specific iOS versions
2. **Class-based Targeting**: Focusing on specific Objective-C classes related to certificate validation
3. **Comprehensive Approach**: Combining multiple techniques to ensure bypass effectiveness across different implementations

```mermaid
flowchart LR
    subgraph "SSL Pinning Bypass Architecture"
        A["Entry Point"] -->|"Initialize"| B["Method Discovery"]
        B -->|"Using Regex"| C["Method Matching"]
        C -->|"Found methods"| D["Interceptor Attachment"]
        D -->|"When method called"| E["onEnter Handler"]
        E -->|"Method returns"| F["onLeave Handler"]
        F -->|"If in override list"| G["Return Value Modification"]
    end
```

Sources: [scripts/objc_ssl_unppining_helper.js:28-72](), [scripts/objc_ssl_unppining_helper.js:85-105]()

## Common Certificate Pinning Implementations

Different applications implement certificate pinning in various ways:

| Implementation | Description | Bypass Approach |
|----------------|-------------|-----------------|
| **NSURLSession** | Uses delegate methods for certificate validation | Intercept authentication challenge methods |
| **AFNetworking** | Popular networking library with built-in pinning | Target AFSecurityPolicy methods |
| **TrustKit** | Dedicated framework for certificate pinning | Hook TrustKit evaluation methods |
| **Custom implementations** | App-specific certificate validation | Use regex patterns to identify and hook methods |

Sources: [scripts/objc_ssl_unppining_helper.js:11-17]()

## Troubleshooting

### Common Issues

1. **No Methods Found**: The script might not find any methods to intercept. This could happen if:
   - The application uses an unconventional implementation
   - The regex patterns don't match the actual method names

   **Solution**: Adjust the regex patterns or use more generic patterns.

2. **Bypass Not Working**: Methods are intercepted but pinning is still enforced. This could be because:
   - The intercepted methods are not the ones actually enforcing the pinning
   - The return value override is not properly configured

   **Solution**: Add the relevant method patterns to the `overrideKeyWords` array.

Sources: [scripts/objc_ssl_unppining_helper.js:85-105]()

## Security Considerations

SSL/TLS certificate pinning is implemented as a security measure, and bypassing it should only be done in controlled environments for legitimate security research, debugging, or testing purposes. Always:

1. Obtain proper authorization before testing applications
2. Use these techniques only on applications you own or have permission to test
3. Be aware of legal and ethical considerations regarding security testing

Sources: [scripts/objc_ssl_unppining_helper.js:4-5]()

## Conclusion

The SSL/TLS certificate pinning bypass script provided in the Frida Snippets repository offers a flexible and powerful way to intercept and modify certificate validation in iOS applications. By understanding the implementation details and customizing the script for specific applications, security researchers can effectively analyze encrypted network traffic for security vulnerabilities and other research purposes.

---

# Page: Advanced Techniques

# Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/how_to_access_inner_class_static_field.md](scripts/how_to_access_inner_class_static_field.md)

</details>



## Purpose and Scope

This document covers complex Frida usage scenarios that go beyond basic instrumentation methods. These advanced techniques enable deeper system analysis, sophisticated memory manipulation, and specialized hooking strategies particularly valuable for security research, reverse engineering, and in-depth application analysis.

For basic method tracing and interception, see [Core Instrumentation Techniques](#2). For platform-specific implementations, refer to [Platform-Specific Guides](#4).

## Overview of Advanced Capabilities

```mermaid
graph TD
    subgraph "Advanced Frida Techniques"
        MemoryOps["Memory Operations"]
        AdvHooking["Advanced Hooking"]
        StalkerTracing["Instruction Tracing (Stalker)"]
        SymbolDemangling["Symbol Demangling"]
        InnerClassAccess["Inner Class Access"]
        EarlyHook["Early Hooking"]
    end
    
    MemoryOps --> MemScan["Memory.scanSync()"]
    MemoryOps --> MemDump["Process.enumerateRanges()"]
    MemoryOps --> Watchpoints["Process.setExceptionHandler()"]
    
    AdvHooking --> CppModule["Module Loading"]
    AdvHooking --> JniHook["JNI Address Hooking"]
    AdvHooking --> ModuleHook["Module-wide Interception"]
    
    StalkerTracing --> InstructionTrace["Stalker.follow()"]
    StalkerTracing --> RegMonitor["Register Monitoring"]
    
    InnerClassAccess --> JavaUsage["Java.use('Class$InnerClass')"]
    
    EarlyHook --> LinkerHook["Linker Functions Interception"]
    
    SymbolDemangling --> CppSymbol["C++ Name Demangling"]
```

Sources: [README.md:135-209](), [README.md:2411-2519]()

## Loading Custom C/C++ Modules

Frida allows extending your instrumentation capabilities by loading custom compiled modules directly into the target process. This is particularly useful for complex operations that would be inefficient to implement in JavaScript.

### Example: Creating and Using a C++ Module

1. Create a C++ source file with exported functions:

```mermaid
flowchart LR
    A["C++ Source File"] -->|"Compile with NDK/Clang"| B["Shared Library (.so/.dylib)"]
    B -->|"Push to Device"| C["File on Target Device"]
    C -->|"Module.load()"| D["Loaded in Target Process"]
    D -->|"Module.findExportByName()"| E["Function Address"]
    E -->|"NativeFunction()"| F["JavaScript Wrapper"]
    F -->|"Call from JavaScript"| G["Native Code Execution"]
```

Sources: [README.md:169-203]()

The C++ module can be loaded and used from Frida scripts through the `Module.load()` API and functions exported from the module can be called using the `NativeFunction` interface.

Alternatively, you can use the CModule API which allows inline C code compilation:

```mermaid
flowchart TD
    A["CModule JavaScript API"] -->|"Compile at Runtime"| B["Memory-resident Module"]
    B -->|"Export Functions"| C["JavaScript Accessible Functions"]
```

Sources: [README.md:205-209]()

## One-Time Memory Watchpoints

This technique allows you to monitor when specific memory addresses are accessed by setting up memory protection violations as triggers:

```mermaid
sequenceDiagram
    participant F as "Frida Script"
    participant T as "Target Process"
    participant M as "Memory Region"
    
    F->>M: "Memory.protect(address, size, '---')"
    Note over M: "Memory becomes inaccessible"
    F->>F: "Set up exception handler"
    T->>M: "Attempts memory access"
    M->>F: "Triggers access violation"
    F->>F: "Exception handler logs access details"
    F->>M: "Restore memory permissions"
    Note over M: "Memory becomes accessible again"
    T->>M: "Can now access memory"
```

Sources: [README.md:247-271]()

This is implemented using `Process.setExceptionHandler()` to intercept memory access violations, providing detailed information about which code is accessing specific memory regions.

## Memory Operations

### Memory Scanning

Scan process memory for specific patterns or strings:

```mermaid
flowchart TD
    A["Process.enumerateModulesSync()"] -->|"Filter modules"| B["Target Modules"]
    B -->|"Convert search string to hex pattern"| C["Create search pattern"]
    C -->|"Memory.scanSync()"| D["Search Results"]
    D -->|"Process matches"| E["Matching Addresses"]
```

Sources: [README.md:2367-2396]()

### Memory Segment Dumping

Save specific memory regions to disk for offline analysis:

```mermaid
flowchart LR
    A["Process.enumerateRanges()"] -->|"Filter by permissions"| B["Target Memory Regions"]
    B -->|"For each region"| C["Create output file"]
    C -->|"readByteArray()"| D["Extract Memory Contents"]
    D -->|"Write to file"| E["Memory Dump File"]
```

Sources: [README.md:2339-2354]()

## Accessing Inner Class Static Fields

Java inner classes contain static fields that can be challenging to access. Frida provides a special syntax for accessing these fields.

### Technique Overview

```mermaid
flowchart TD
    A["Java Class with Inner Class"] -->|"Contains"| B["Static Field in Inner Class"]
    C["Frida Script"] -->|"Java.use('OuterClass$InnerClass')"| D["Inner Class Reference"]
    D -->|"Access static field"| E["field.value"]
    E -->|"Static field instance"| F["Use the instance"]
```

Sources: [scripts/how_to_access_inner_class_static_field.md:1-72]()

For a concrete example, consider a Java class like `Jingdong` with an inner class `a` containing a static field. The key is using the `$` notation to access inner classes, then accessing the static field with its direct field name.

## Hooking JNI by Address

When dealing with obfuscated native methods or when you need to target a specific implementation without relying on exported symbols, hooking by memory address becomes necessary.

```mermaid
flowchart TD
    A["Find Module Base Address"] -->|"Module.findBaseAddress()"| B["Base Address"]
    B -->|"Add offset to target function"| C["Target Function Address"]
    C -->|"Interceptor.attach()"| D["Hook Function"]
    E["Monitor Library Loading"] -->|"Hook dlopen"| F["Detect Library Load"]
    F -->|"When target library loads"| A
```

Sources: [README.md:1496-1527]()

This approach is particularly useful for hooking into native libraries that use dynamic registration of JNI methods or have obfuscated exports.

## Module-Wide Interception

For comprehensive analysis of a module's behavior, you can hook all exported functions in one operation:

```mermaid
flowchart LR
    A["Module.enumerateExportsSync()"] -->|"Filter functions"| B["List of Functions"]
    B -->|"Exclude unwanted functions"| C["Filtered Function List"]
    C -->|"For each function"| D["Interceptor.attach()"]
    D -->|"Hook all functions"| E["Complete Module Coverage"]
```

Sources: [README.md:2307-2329]()

This technique helps identify which functions are called and with what parameters, especially useful when dealing with undocumented libraries.

## Early Hooking Techniques

To intercept a module's initialization code, hooks must be set up before the module is fully loaded. This requires hooking the dynamic linker itself.

```mermaid
flowchart TD
    A["Process.findModuleByName('linker64')"] -->|"Find linker symbols"| B["do_dlopen & call_constructor"]
    B -->|"Interceptor.attach(do_dlopen)"| C["Hook Library Loading"]
    C -->|"When target library loads"| D["Interceptor.attach(call_constructor)"]
    D -->|"Before constructor runs"| E["Set up hooks"]
    E -->|"Module initialization continues"| F["Initialization hooked"]
```

Sources: [README.md:2522-2557]()

This advanced technique allows intercepting code that runs during library initialization, before regular hooking would be possible.

## Instruction Tracing with Stalker

Stalker is Frida's powerful instruction-level tracing engine that allows following execution at the CPU instruction level:

```mermaid
flowchart TD
    A["Identify Target Function"] -->|"Interceptor.attach()"| B["Hook Entry Point"]
    B -->|"In onEnter"| C["Stalker.follow(threadId)"]
    C -->|"Configure transform callback"| D["Process Each Instruction"]
    D -->|"iterator.putCallout()"| E["Inspect Execution Context"]
    E -->|"Access registers & memory"| F["Detailed Execution Analysis"]
    B -->|"In onLeave"| G["Stalker.unfollow()"]
    G -->|"Stalker.garbageCollect()"| H["Clean Up Resources"]
```

Sources: [README.md:2418-2466]()

Stalker is especially valuable for reverse engineering, understanding complex code flows, and analyzing anti-debugging techniques.

## C++ Symbol Demangling

C++ compilers mangle function names to encode type information. Demangling helps understand the original function signatures.

```mermaid
flowchart LR
    A["Module.enumerateExportsSync()"] -->|"Filter _Z prefixed symbols"| B["Mangled C++ Symbols"]
    B -->|"External Demangler Library"| C["Readable Function Signatures"]
    C -->|"Interceptor.attach()"| D["Hook with Understanding"]
```

Sources: [README.md:2478-2511]()

This technique aids in understanding and correctly hooking complex C++ applications, especially when source code is unavailable.

## Advanced Cross-Platform Techniques

The table below summarizes which advanced techniques work across different platforms:

| Technique | Android | iOS | General Availability |
|-----------|---------|-----|----------------------|
| Memory Scanning | ✓ | ✓ | All platforms |
| Memory Dumping | ✓ | ✓ | All platforms |
| C++ Module Loading | ✓ | ✓ | All platforms |
| Inner Class Access | ✓ | N/A | Java platforms |
| JNI Address Hooking | ✓ | N/A | Java platforms |
| Early Hooking | ✓ | ✓ | Platform-specific implementation |
| Stalker Tracing | ✓ | ✓ | All platforms, architecture-dependent |
| Symbol Demangling | ✓ | ✓ | All platforms |

Sources: [README.md:5-83]()

For more details on accessing inner class static fields, see [Accessing Inner Class Static Fields](#5.1).

## Technical Considerations

When using these advanced techniques, keep in mind:

1. **Performance Impact**: Techniques like Stalker can significantly slow down execution
2. **Stability Concerns**: Early hooking and memory watchpoints may destabilize the target
3. **Platform Differences**: Implementation details vary between Android, iOS, and other platforms
4. **Architecture Specifics**: Some techniques (especially Stalker) have architecture-dependent behaviors
5. **Error Handling**: Advanced techniques require robust error handling to prevent crashes

Sources: [README.md:169-209](), [README.md:2418-2466]()

These advanced techniques form the foundation for sophisticated dynamic analysis and instrumentation workflows, enabling deep inspection and modification of application behavior at runtime.

---

# Page: Accessing Inner Class Static Fields

# Accessing Inner Class Static Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/how_to_access_inner_class_static_field.md](scripts/how_to_access_inner_class_static_field.md)

</details>



## Purpose and Scope

This page explains how to access static fields in Java inner classes using Frida. Static fields in inner classes can be challenging to access through instrumentation due to their special naming conventions in bytecode and the way Java structures nested classes. This guide provides the techniques needed to properly reference and manipulate these fields in dynamic analysis scenarios.

For information about tracing method calls, see [Method Tracing](#2.1). For string operations monitoring, see [String Operations Monitoring](#2.2).

Sources: [scripts/how_to_access_inner_class_static_field.md:1-74]()

## Understanding Java Inner Class Structure

Java inner classes are compiled into separate class files with special naming conventions. Static inner classes, while logically nested within the outer class in source code, become standalone classes with names that follow the pattern `OuterClass$InnerClass`.

### Static Field Representation

Static fields in inner classes are accessible directly through the class reference, but require special syntax when accessing them through instrumentation tools like Frida.

```mermaid
classDiagram
    class "OuterClass" {
        +method()
    }
    class "OuterClass$InnerClass" {
        +static FIELD
    }
    "OuterClass" --> "OuterClass$InnerClass" : contains
```

Sources: [scripts/how_to_access_inner_class_static_field.md:3-29]()

## Accessing Inner Class Static Fields with Frida

When using Frida to access static fields in inner classes, you need to:

1. Reference the inner class using the dollar sign notation (`OuterClass$InnerClass`)
2. Access the static field as a property of the Java.use result
3. Use the `value` property to get the actual field value

```mermaid
sequenceDiagram
    participant "Frida Script" as F
    participant "Java.use()" as JU
    participant "OuterClass$InnerClass" as IC
    participant "Static Field" as SF
    participant "Field Value" as FV
    
    F->>JU: Java.use("OuterClass$InnerClass")
    JU->>IC: Return class reference
    F->>IC: Access field property
    IC->>SF: Return field wrapper
    F->>SF: Access .value property
    SF->>FV: Return actual field value
    FV->>F: Use field value
```

Sources: [scripts/how_to_access_inner_class_static_field.md:49-61]()

## Example Implementation

Consider a Java class structure like:

```mermaid
classDiagram
    class "Jingdong" {
        -int intResult
        +Jingdong()
        +static Jingdong a()
        +static int a(int, int)
        +String a(String, String)
    }
    class "Jingdong$a" {
        -static final Jingdong a
    }
    "Jingdong" --> "Jingdong$a" : contains
    "Jingdong$a" --> "Jingdong" : references
```

To access the static field `a` in the inner class `a` of `Jingdong`, use:

```javascript
// Get the inner class reference
var JingdongA = Java.use("tech.yusi.fridademo.Jingdong$a");  

// Access the static field
var Jingdong = JingdongA.a;

// Get the field type (optional)
console.log(Jingdong.fieldType);

// Get the actual field value
var JingdongInstance = Jingdong.value;   

// Use the instance
var ret = JingdongInstance.a("G8", "4tar");
```

Sources: [scripts/how_to_access_inner_class_static_field.md:49-61]()

## Practical Considerations

### Field Properties in Frida

When accessing fields through Frida, each field has several properties:

| Property | Description |
|----------|-------------|
| `fieldType` | The Java type of the field |
| `value` | The actual value of the field |
| `handle` | The underlying Frida reference |

### Handling Different Inner Class Types

| Inner Class Type | Access Pattern | Notes |
|------------------|---------------|-------|
| Static inner class | `OuterClass$InnerClass` | Direct reference |
| Non-static inner class | `OuterClass$InnerClass` | Requires instance of outer class |
| Anonymous inner class | `OuterClass$1`, `OuterClass$2`, etc. | Numbered sequentially |

Sources: [scripts/how_to_access_inner_class_static_field.md:1-74]()

## Common Issues and Solutions

### Cannot Find Inner Class

If you're having trouble locating an inner class, you can enumerate loaded classes and filter to find the correct name:

```javascript
Java.perform(function() {
    Java.enumerateLoadedClasses({
        onMatch: function(className) {
            if (className.includes("OuterClassName")) {
                console.log(className);
            }
        },
        onComplete: function() {}
    });
});
```

### Type Conversion Issues

When accessing primitive types through static fields, you may need to convert between JavaScript and Java types:

```javascript
// Convert Java int to JavaScript number
var javaInt = innerClass.staticIntField.value;
var jsNumber = parseInt(javaInt);

// Convert Java String to JavaScript string
var javaString = innerClass.staticStringField.value;
var jsString = javaString.toString();
```

Sources: [scripts/how_to_access_inner_class_static_field.md:42-47]()

## Integration with Other Frida Techniques

Static fields in inner classes can be monitored or modified like other fields once accessed:

```javascript
// Monitor changes
var originalValue = innerClass.staticField.value;
setInterval(function() {
    var currentValue = innerClass.staticField.value;
    if (currentValue != originalValue) {
        console.log("Field changed from", originalValue, "to", currentValue);
        originalValue = currentValue;
    }
}, 1000);

// Modify value
innerClass.staticField.value = newValue;
```

By understanding how to properly access inner class static fields, you can effectively analyze and manipulate Java applications that utilize this design pattern.

Sources: [scripts/how_to_access_inner_class_static_field.md:1-74]()

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the memory manipulation capabilities in the Frida Snippets repository, including scanning, watching, and dumping memory. These operations are essential tools for dynamic analysis, reverse engineering, and security testing.

## Overview

The Frida Snippets repository provides three primary memory manipulation techniques:

1. **One-time Watchpoints**: Monitor when specific memory addresses are accessed
2. **Memory Segment Dumping**: Extract memory regions to files for analysis
3. **Memory Scanning**: Search through process memory for specific patterns or strings

These techniques help identify how applications handle sensitive data in memory, locate security vulnerabilities, and analyze runtime behavior without source code access.

## One-time Watchpoint

The one-time watchpoint technique lets you monitor when a specific memory address is accessed by intercepting the access through an exception handler.

```mermaid
flowchart TD
    A["Process.setExceptionHandler"] --> B["Interceptor.attach()"]
    B --> C["Memory.protect(address, '---')"]
    C --> D["Application accesses memory"]
    D --> E["Exception triggered"]
    E --> F["Log access details"]
    F --> G["Restore permissions"]
    G --> H["Continue execution"]
```

The implementation works by:
1. Setting up an exception handler to catch memory access violations
2. Removing all permissions from the target memory address
3. When memory is accessed, logging detailed context information
4. Restoring permissions to allow execution to continue

```javascript
Process.setExceptionHandler(function(exp) {
  console.warn(JSON.stringify(Object.assign(exp, { 
    _lr: DebugSymbol.fromAddress(exp.context.lr), 
    _pc: DebugSymbol.fromAddress(exp.context.pc) 
  }), null, 2));
  Memory.protect(exp.memory.address, Process.pointerSize, 'rw-');
  return true; // continue execution
});

Interceptor.attach(funcPtr, {
  onEnter: function (args) {
    console.log('onEnter', JSON.stringify({
      x2: this.context.x2,
      mprotect_ret: Memory.protect(this.context.x2, 2, '---'),
      errno: this.errno
    }, null, 2));
  },
  onLeave: function (retval) {
    console.log('onLeave');
  }
});
```

This technique is particularly useful for:
- Identifying which functions access sensitive data
- Debugging memory corruption issues
- Understanding memory access patterns in complex applications
- Capturing the full context (registers, call stack) when memory is accessed

Sources: [README.md:247-271]()

## Dump Memory Segments

The memory dumping feature allows you to extract memory segments with specific protection flags (e.g., readable and writable) to files for offline analysis.

```mermaid
flowchart LR
    A["Process.enumerateRanges('rw-')"] --> B["onMatch callback"]
    B --> C["Create file with base address name"]
    C --> D["Read memory content"]
    D --> E["Write to file"]
    E --> F["Log memory details"]
```

The implementation:

```javascript
Process.enumerateRanges('rw-', {
  onMatch: function (range) {
    var fname = `/sdcard/${range.base}_dump`;
    var f = new File(fname, 'wb');
    f.write(instance.base.readByteArray(instance.size));
    f.flush();
    f.close();
    console.log(`base=${range.base} size=${range.size} prot=${range.protection} fname=${fname}`);
  },
  onComplete: function () {}
});
```

This functionality is valuable for:
- Extracting runtime data structures
- Capturing decrypted content in memory
- Creating memory snapshots for forensic analysis
- Recovering assets or resources from memory

Sources: [README.md:2340-2354]()

## Memory Scan

The memory scanning functionality searches through process memory for specific strings or patterns and reports matches with their addresses.

```mermaid
flowchart TD
    A["Define search string"] --> B["Convert to hex pattern"]
    B --> C["Process.enumerateModulesSync()"]
    C --> D["For each module"]
    D --> E["Memory.scanSync()"]
    E --> F{"Matches found?"}
    F -->|"Yes"| G["Log module and match info"]
    F -->|"No"| H["Continue to next module"]
    D --> I["Handle exceptions"]
```

The repository provides two implementations for memory scanning:

### Implementation 1: Filter modules by path
```javascript
function memscan(str) {
  Process.enumerateModulesSync().filter(m => m.path.startsWith('/data')).forEach(m => {
    var pattern = str.split('').map(letter => letter.charCodeAt(0).toString(16)).join(' ');
    try {
      var res = Memory.scanSync(m.base, m.size, pattern);
      if (res.length > 0)
        console.log(JSON.stringify({m, res}));
    } catch (e) {
      console.warn(e);
    }
  });
}
```

### Implementation 2: Scan all modules
```javascript
var memscn = function (str) {
  Process.enumerateModulesSync().forEach(function (m) {
    var pattern = str.split('').map(function (l) { return l.charCodeAt(0).toString(16) }).join(' ');
    try {
      var res = Memory.scanSync(m.base, m.size, pattern);
      if (res.length > 0)
        console.log(JSON.stringify({m, res}, null, 2));
    } catch (e) {
      console.warn(e);
    }
  });
}
```

Key differences between implementations:
- First implementation filters modules to app-specific paths (starting with '/data')
- Second implementation scans all loaded modules
- Both handle exceptions that might occur during scanning
- Both convert search strings to hex patterns for use with `Memory.scanSync`

This technique is useful for:
- Finding sensitive data like credentials or tokens
- Locating encryption keys in memory
- Identifying specific data structures
- Discovering hardcoded secrets

Sources: [README.md:2365-2396]()

## Integration with Other Frida Capabilities

Memory operations can be combined with other Frida features for more comprehensive analysis:

```mermaid
flowchart LR
    subgraph "Memory Operations"
        A["One-time Watchpoint"]
        B["Dump Memory Segments"]
        C["Memory Scan"]
    end
    
    subgraph "Core Frida Features"
        D["Interceptor.attach()"]
        E["Java.perform()"]
        F["Module.findExportByName()"]
    end
    
    D -->|"Triggers"| A
    D -->|"Initiates"| B
    E -->|"Provides context"| C
    F -->|"Identifies targets"| A
    C -->|"Finds addresses for"| A
    A -->|"Identifies regions for"| B
```

Common integration patterns include:
1. Using memory scanning to locate sensitive data
2. Setting watchpoints on those addresses to monitor access
3. Dumping memory regions when important functions execute

## Practical Examples

### Finding and Monitoring Sensitive Data

This workflow combines all three memory operations to find and monitor sensitive data:

1. **Step 1: Scan memory for sensitive data**
```javascript
Java.perform(function() {
  memscan("password=");
  memscan("api_key=");
});
```

2. **Step 2: Set watchpoint on addresses found during scanning**
```javascript
var sensitiveAddr = ptr("0x12345678"); // Address from scan result
Process.setExceptionHandler(function(exp) {
  console.log("Access to sensitive data detected:");
  console.log(Thread.backtrace(exp.context, Backtracer.ACCURATE)
    .map(DebugSymbol.fromAddress).join("\n"));
  Memory.protect(exp.memory.address, Process.pointerSize, 'rw-');
  return true;
});
Memory.protect(sensitiveAddr, 64, '---');
```

3. **Step 3: Dump memory when sensitive data is accessed**
```javascript
Interceptor.attach(suspiciousFunctionPtr, {
  onLeave: function(retval) {
    console.log("Dumping memory segments after suspicious function call");
    Process.enumerateRanges('rw-', {
      onMatch: function(range) {
        if (range.size > 1024 && range.size < 1024*1024) {
          var filename = '/data/local/tmp/dump_' + range.base;
          var file = new File(filename, 'wb');
          file.write(range.base.readByteArray(range.size));
          file.close();
        }
      }
    });
  }
});
```

### Analyzing Cryptographic Operations

This example monitors a cryptographic function and extracts keys and data:

```javascript
Interceptor.attach(Module.findExportByName("libcrypto.so", "AES_decrypt"), {
  onEnter: function(args) {
    this.inputAddr = args[0];
    this.outputAddr = args[1];
    this.keyAddr = args[2];
    
    // Dump the encryption key
    console.log("AES Key: " + hexdump(this.keyAddr, { length: 16 }));
  },
  onLeave: function(retval) {
    // Dump the decrypted output
    console.log("Decrypted data: " + hexdump(this.outputAddr, { length: 32 }));
    
    // Set watchpoint to see who accesses the decrypted data
    Memory.protect(this.outputAddr, 32, '---');
  }
});
```

## Memory Components Relationship

The following diagram shows how the different memory operations relate to each other and to the memory components in a target application:

```mermaid
flowchart TD
    subgraph "Target Application Memory"
        A["Code Segment (.text)"]
        B["Data Segment (.data)"]
        C["Heap Memory"]
        D["Stack Memory"]
    end
    
    subgraph "Frida Memory Operations"
        E["One-time Watchpoint"]
        F["Memory Segment Dumping"]
        G["Memory Scan"]
    end
    
    G -->|"Finds patterns in"| A
    G -->|"Searches"| B
    G -->|"Locates runtime data in"| C
    
    E -->|"Monitors access to"| B
    E -->|"Tracks changes in"| C
    
    F -->|"Extracts"| B
    F -->|"Dumps"| C
    F -->|"Captures"| D
```

## Best Practices

### Performance Optimization

1. **Filter Memory Regions**: When dumping or scanning memory, narrow your focus:

```javascript
Process.enumerateRanges('rw-', {
  onMatch: function(range) {
    // Only process regions of reasonable size
    if (range.size > 1024 && range.size < 1024*1024) {
      // Process region
    }
  }
});
```

2. **Target Specific Modules**: Scan only relevant modules instead of all process memory:

```javascript
var appModules = Process.enumerateModulesSync()
  .filter(m => m.path.includes('com.example.app'));
appModules.forEach(m => {
  // Scan only app-specific modules
});
```

### Error Handling

Always include error handling for memory operations, as they can fail due to protection mechanisms:

```javascript
try {
  var result = Memory.scanSync(moduleBase, moduleSize, pattern);
  // Process results
} catch (e) {
  console.error("Scan failed: " + e.message);
}
```

### Combining Techniques

For comprehensive analysis, combine memory operations with contextual information:

```javascript
Interceptor.attach(targetFunc, {
  onEnter: function(args) {
    // Store function context
    this.context = { arg1: args[0], timestamp: new Date() };
  },
  onLeave: function(retval) {
    // Use stored context in memory operations
    if (this.context.arg1.toInt32() > 0) {
      memscan("confidential");
    }
  }
});
```

## Summary

Memory operations in Frida Snippets provide powerful capabilities for dynamic analysis and instrumentation:

| Operation | Primary Function | Key API | Use Cases |
|-----------|------------------|---------|-----------|
| One-time Watchpoint | Monitor memory access | `Memory.protect`, `Process.setExceptionHandler` | Tracking sensitive data access, debugging memory corruption |
| Memory Segment Dumping | Extract memory to files | `Process.enumerateRanges`, `readByteArray` | Capturing runtime data, extracting decrypted content |
| Memory Scanning | Find patterns in memory | `Memory.scanSync`, `Process.enumerateModulesSync` | Locating credentials, keys, signatures |

These techniques form a comprehensive toolkit for reverse engineering, security testing, and understanding complex application behavior at runtime.

Sources: [README.md:247-271](), [README.md:2340-2354](), [README.md:2365-2396]()

---

# Page: Troubleshooting and Best Practices

# Troubleshooting and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides guidance on common issues encountered when using Frida Snippets and recommended approaches for effective dynamic instrumentation. It covers troubleshooting steps for common errors, debugging strategies, and best practices to follow when creating and using Frida scripts.

For specific instrumentation techniques, refer to [Core Instrumentation Techniques](#2), and for memory-specific operations, see [Memory Operations](#6).

## Common Issues and Solutions

### Process Attachment Problems

One of the most frequent issues when using Frida is failing to attach to the target process.

```mermaid
flowchart TD
    A["Process Attachment Failed"] --> B{"Error Message Check"}
    B -->|"Failed to attach"| C["Target Not Running"]
    B -->|"Device not found"| D["USB/Connection Issue"]
    B -->|"Access denied"| E["Permission Problem"]
    B -->|"Process not found"| F["Incorrect Process Name/PID"]
    
    C --> C1["Start target application first"]
    D --> D1["Check USB debugging (Android)<br>Check device connectivity"]
    E --> E1["Run Frida as root/admin<br>Check Frida server permissions"]
    F --> F1["Verify process name with frida-ps -Ua"]
    
    C1 --> G["Retry Attachment"]
    D1 --> G
    E1 --> G
    F1 --> G
```

Sources: [README.md:176-188](), [README.md:448-515]()

**Troubleshooting Steps:**

1. Verify the app is running with `frida-ps -Ua` (Android) or `frida-ps -Uai` (iOS)
2. Check if the Frida server is running on the device
3. For Android, ensure USB debugging is enabled
4. For iOS, verify the device is jailbroken and Frida is properly installed
5. When using a gadget, check the app has the gadget library embedded

### Script Loading Issues

If your script fails to load or execute properly:

1. Check for JavaScript syntax errors
2. Verify method/class names exist in the target app
3. Ensure you're using the correct API for the platform (Java/ObjC)

**Common Causes:**

- Missing `Java.perform()` wrapper on Android
- Missing platform checks when script targets multiple platforms
- Typos in class or method names
- Hooks executing before classes are loaded

### Method Hooking Failures

When method hooks don't trigger as expected:

1. Verify the method signature exactly matches the target
2. For overloaded methods, specify the correct parameter types
3. Check if the method is being called after your hook is established

**Example Fix for Overloaded Methods:**

```javascript
// Instead of this (might hook wrong overload):
Java.use('class.name').method.implementation = function() {...}

// Use this to specify exact method signature:
Java.use('class.name').method.overload('java.lang.String', 'int').implementation = function(str, num) {...}

// Or use this helper to hook all overloads:
hookOverloads('class.name', 'method')
```

Sources: [README.md:1813-1845]()

### Timing and Race Conditions

Many issues stem from timing problems - trying to hook methods before they're loaded:

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Frida as "Frida Script"
    participant Method as "Target Method"
    
    App->>App: Launch
    Frida->>Frida: Script loads
    Frida->>Frida: Set hooks too early
    App->>Method: Method loads
    Method->>Method: Method executes
    Note over Frida,Method: Hook missed!
    
    rect rgb(240, 240, 240)
    Note over App,Method: Proper Sequence
    App->>App: Launch
    App->>Method: Method loads
    Frida->>Frida: Script waits for condition
    Frida->>Method: Set hooks
    Method->>Method: Method executes
    Method->>Frida: Hook triggered
    end
```

Sources: [README.md:1334-1362]()

**Solutions:**

1. Use `Java.perform()` to wait for Java VM to be ready
2. Implement specific waiting patterns for module loading:

```javascript
var awaitForCondition = function(callback) {
    var interval = setInterval(function() {
        if (Module.findExportByName(null, "target_function")) {
            clearInterval(interval);
            callback();
            return;
        }
    }, 300);
};
```

3. For early hooking of native libraries, use the technique shown in [README.md:2522-2551]()

## Platform-Specific Issues

### Android

| Issue | Solution |
|-------|----------|
| Class not found | Verify class name with `Java.enumerateLoadedClasses()` |
| Native library not found | Check library name with `Process.enumerateModules()` |
| Hidden native methods | Use `RevealNativeMethods` from [README.md:859-906]() |
| Inconsistent behavior | Wrap code in `Java.perform()` |
| App crashes on hook | Verify method signature with `class.$methods` |

### iOS

| Issue | Solution |
|-------|----------|
| Class not found | Check availability with `ObjC.classes` |
| Method doesn't exist | Verify with instance `$methods` or `$ownMethods` |
| Selector errors | Use exact selector name including colons |
| Binary protection | Check for anti-Frida measures |
| Memory errors | Validate pointers before reading/writing |

Sources: [README.md:62-76](), [README.md:2054-2095]()

## Best Practices for Frida Scripts

### Script Organization

Organize your scripts for readability and maintainability:

```mermaid
flowchart TD
    A["Frida Script Structure"] --> B["1. Configuration"]
    A --> C["2. Helper Functions"]
    A --> D["3. Hooks Setup"]
    A --> E["4. Main Execution"]
    
    B --> B1["Global variables<br>Platform detection"]
    C --> C1["Utility functions<br>Error handlers"]
    D --> D1["Hook definitions<br>Interceptors"]
    E --> E1["Entry point (Java.perform)<br>Cleanup handlers"]
```

Sources: [README.md:1576-1710](), [README.md:85-101]()

**Best Practices:**

1. **Modularize your code**: Break complex scripts into logical functions
2. **Use consistent naming**: Makes scripts easier to maintain
3. **Add comments**: Explain complex logic and purpose of hooks
4. **Create helper functions**: For common operations like logging and error handling
5. **Include cleanup code**: Remove hooks when they're no longer needed

### Error Handling

Robust error handling prevents script crashes:

```javascript
try {
  // Potentially failing operation
  var instance = Java.use("com.example.Class");
  instance.method.implementation = function() {
    // Hook logic
  };
} catch (e) {
  console.error("Error setting up hook: " + e.message);
  // Optional fallback logic
}
```

**Key Error Handling Practices:**

1. Wrap critical operations in try-catch blocks
2. Validate parameters before use
3. Check for null/undefined values
4. Log meaningful error messages
5. Implement fallback logic where appropriate

### Performance Optimization

Inefficient hooks can significantly slow target applications:

1. **Hook selectively**: Target only necessary methods
2. **Limit logging**: Avoid excessive logging in frequently called methods
3. **Use conditional hooks**: Detach after collecting required information
4. **Batch output**: Collect data in memory and send in batches
5. **Filter data**: Process only relevant information

```javascript
// Example of conditional hook that detaches after a condition
var hook = Interceptor.attach(targetFunction, {
  onEnter: function(args) {
    this.shouldLog = args[0].toString() === "sensitive_value";
  },
  onLeave: function(retval) {
    if (this.shouldLog) {
      console.log("Sensitive operation detected!");
      hook.detach(); // Remove hook after detection
    }
  }
});
```

### Security Considerations

When using Frida for security testing:

1. **Be aware of anti-Frida measures**: Some apps detect and block Frida
2. **Cleanup after testing**: Remove all hooks and restore original state
3. **Minimize surface changes**: Only modify what's necessary
4. **Handle sensitive data carefully**: Don't log passwords, tokens, etc.
5. **Test modifications thoroughly**: Ensure they don't introduce vulnerabilities

## Debugging Techniques

### Effective Logging

```mermaid
flowchart LR
    A["Logging Strategy"] --> B["Development"]
    A --> C["Production"]
    
    B --> B1["Verbose logging"]
    B --> B2["Function entry/exit"]
    B --> B3["Variable state"]
    
    C --> C1["Error conditions only"]
    C --> C2["Performance metrics"]
    C --> C3["Security events"]
```

Sources: [README.md:1576-1710]()

**Logging Best Practices:**

1. Use consistent log formatting
2. Include context in log messages
3. Color-code logs for readability (as in `trace_class.js`)
4. Log entry and exit points of complex operations
5. Don't log sensitive information

**Example from trace_class.js:**

```javascript
var LOG = function (input, kwargs) {
    kwargs = kwargs || {};
    var logLevel = kwargs['l'] || 'log', colorPrefix = '\x1b[3', colorSuffix = 'm';
    if (typeof input === 'object')
        input = JSON.stringify(input, null, kwargs['i'] ? 2 : null);
    if (kwargs['c'])
        input = colorPrefix + kwargs['c'] + colorSuffix + input + Color.RESET;
    console[logLevel](input);
};
```

### Interactive Debugging

For complex issues, use Frida's interactive capabilities:

1. **REPL mode**: Run `frida -U [process]` without a script for interactive testing
2. **Incremental development**: Test small script pieces before combining
3. **Examine objects**: Use `console.log(JSON.stringify(obj))` to inspect objects
4. **Runtime evaluation**: Use `send()` and `recv()` for bidirectional communication

### Stacktrace Analysis

When crashes occur, collect and analyze stacktraces:

```javascript
function printBacktrace() {
    Java.perform(function() {
        var Exception = Java.use("java.lang.Exception");
        var Log = Java.use("android.util.Log");
        console.log(Log.getStackTraceString(Exception.$new()));
    });
}
```

Sources: [README.md:1604-1610]()

## Memory Operation Troubleshooting

Memory operations are particularly error-prone and require careful handling:

| Issue | Solution |
|-------|----------|
| Invalid memory access | Always validate pointers before reading/writing |
| Memory leaks | Release allocated memory with proper cleanup |
| Corrupted memory | Use watchpoints to identify unauthorized modifications |
| Process crashes | Verify memory alignment and buffer sizes |

**Example of safe memory reading:**

```javascript
function safeReadMemory(address, size) {
    try {
        // Validate address is readable
        if (!Memory.protect(address, size, 'r--')) {
            console.log('Memory region is not readable');
            return null;
        }
        return Memory.readByteArray(address, size);
    } catch (e) {
        console.error('Error reading memory: ' + e.message);
        return null;
    }
}
```

Sources: [README.md:247-272]()

## Recommended Workflows

### Development Process

```mermaid
flowchart LR
    A["1. Script Planning"] --> B["2. Basic Setup"]
    B --> C["3. Incremental Development"]
    C --> D["4. Testing"]
    D --> E["5. Refinement"]
    
    A --> A1["Identify target functionality"]
    A --> A2["Determine required hooks"]
    
    B --> B1["Create minimal attachment script"]
    B --> B2["Verify process connection"]
    
    C --> C1["Add one hook at a time"]
    C --> C2["Test each addition"]
    
    D --> D1["Test on different devices"]
    D --> D2["Test edge cases"]
    
    E --> E1["Optimize performance"]
    E --> E2["Improve error handling"]
```

Sources: [README.md:448-515](), [README.md:1576-1710]()

### Testing Workflow

1. **Test incrementally**: Add one feature at a time
2. **Use known test cases**: Verify against expected behavior
3. **Test across platforms**: Check on different OS versions
4. **Test edge cases**: Handle unexpected inputs
5. **Measure performance**: Ensure hooks don't slow the app significantly

### Production Considerations

When deploying Frida scripts in production environments:

1. **Remove debug logs**: Keep only essential logging
2. **Add comprehensive error handling**: Handle all potential exceptions
3. **Optimize for performance**: Remove unused hooks and inefficient code
4. **Document usage**: Add clear instructions for users
5. **Consider obfuscation**: If scripts need protection from analysis

## Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| `Failed to enumerate modules` | Process died or permissions issue | Check process state, run with elevated privileges |
| `Cannot hook [method]` | Method doesn't exist or wrong signature | Verify method exists and signature is correct |
| `Early instrumentation failed` | Script ran before process initialized | Use delayed attachment or early hook technique |
| `Java VM not found` | Not wrapping code in Java.perform | Ensure Android code is in Java.perform() callback |
| `Memory access violation` | Invalid memory address access | Validate pointers before memory operations |
| `ReferenceError: X is not defined` | Using variable before definition | Check variable scope and initialization |

## Conclusion

Effective troubleshooting and following best practices will significantly improve your experience with Frida Snippets. Remember that dynamic instrumentation is a powerful but complex technique that requires careful implementation and testing.

For more specific guidance on:
- Instrumentation techniques, see [Core Instrumentation Techniques](#2)
- Platform-specific guidance, see [Platform-Specific Guides](#4)
- Memory operations, see [Memory Operations](#6)

Sources: [README.md:1576-1710](), [README.md:247-272](), [README.md:1334-1362]()