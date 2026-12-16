<!-- source: DeepWiki mcp.deepwiki.com · repo iddoeldor/frida-snippets · extra page Native Method Arguments · fetched 2026-11-16 -->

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

