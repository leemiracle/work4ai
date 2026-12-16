<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 8 API Reference · fetched 2026-11-17 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [quickjs.h](quickjs.h)
- [readme.txt](readme.txt)

</details>



This page provides a comprehensive reference of the QuickJS API for developers who want to embed the QuickJS JavaScript engine in their applications or extend it with native modules. This covers both the C API for embedding and the JavaScript API extensions provided by QuickJS.

If you're looking for information about using the command-line tools like `qjs` or `qjsc`, see [Command-line Tools](#4). For details on embedding QuickJS in your own applications, see [Embedding QuickJS](#7.3).

## Core API Architecture

The QuickJS API is designed to be simple and efficient, with a small memory footprint. It centers around three main concepts: Runtime, Context, and Values.

```mermaid
flowchart TB
    subgraph "Core Components"
        direction TB
        JSRuntime["JSRuntime"] --> |"contains"| JSContext["JSContext"]
        JSContext --> |"contains"| JSValues["JSValue objects"]
    end

    subgraph "Memory Management"
        RefCount["Reference Counting"]
        GC["Cycle Removal GC"]
        Malloc["Memory Allocator"]
    end

    subgraph "Value Types"
        JSValues -.- Primitives["Primitive Values\n(Number, String, Bool, etc.)"]
        JSValues -.- Objects["JS Objects"]
        JSValues -.- Functions["JS Functions"]
    end

    JSRuntime --- RefCount
    JSRuntime --- GC
    JSRuntime --- Malloc

    Objects --> |"references"| Properties["Properties"]
    Objects --> |"has"| Prototype["Prototype Chain"]
    Functions --> |"are"| CallableObj["Callable Objects"]
```

Sources: [quickjs.h:49-55](), [quickjs.h:597-631](), [README.md:597-616]()

### Runtime and Context Model

The QuickJS engine uses a hierarchical structure with runtimes containing contexts, which in turn contain JavaScript values and objects.

```mermaid
flowchart TB
    JSRuntime["JSRuntime (memory pool)"] --> JSContext1["JSContext (realm 1)"]
    JSRuntime --> JSContext2["JSContext (realm 2)"]
    JSRuntime --> |"shared"| AtomTable["Atom Table"]
    JSRuntime --> |"shared"| ShapeCache["Shape Cache"]
    JSRuntime --> |"manages"| MemMgmt["Memory Management"]
    
    JSContext1 --> GlobalObj1["Global Object 1"]
    JSContext1 --> Prototypes1["Standard Prototypes"]
    JSContext2 --> GlobalObj2["Global Object 2"]
    JSContext2 --> Prototypes2["Standard Prototypes"]
    
    GlobalObj1 --> Properties1["Properties"]
    GlobalObj2 --> Properties2["Properties"]
```

Sources: [quickjs.h:333-358](), [README.md:597-599]()

## C API Reference

### Runtime Management

The JSRuntime represents a JavaScript runtime corresponding to an object heap. Multiple runtimes can exist in parallel but cannot exchange objects.

```c
// Create a new runtime
JSRuntime *JS_NewRuntime(void);

// Set memory limit for a runtime
void JS_SetMemoryLimit(JSRuntime *rt, size_t limit);

// Set garbage collection threshold
void JS_SetGCThreshold(JSRuntime *rt, size_t gc_threshold);

// Free a runtime
void JS_FreeRuntime(JSRuntime *rt);

// Run garbage collection
void JS_RunGC(JSRuntime *rt);
```

Sources: [quickjs.h:333-351](), [README.md:597-599]()

### Context Management

A JSContext represents a JavaScript context (or realm). Each JSContext has its own global objects and standard objects. Several JSContexts can share the same JSRuntime.

```c
// Create a new context
JSContext *JS_NewContext(JSRuntime *rt);

// Free a context
void JS_FreeContext(JSContext *ctx);

// Duplicate a context
JSContext *JS_DupContext(JSContext *ctx);

// Get the runtime from a context
JSRuntime *JS_GetRuntime(JSContext *ctx);
```

Sources: [quickjs.h:353-360](), [README.md:599]()

### JSValue System

The JSValue type represents a JavaScript value which can be a primitive type or an object. It uses reference counting for memory management.

```mermaid
flowchart TB
    JSValue["JSValue"] --> Tag["Tag field\n(identifies the type)"]
    JSValue --> ValueUnion["Value union\n(stores the actual value)"]

    Tag --> |"tag=0"| INT["Integer"]
    Tag --> |"tag=1"| BOOL["Boolean"]
    Tag --> |"tag=2"| NULL["Null"]
    Tag --> |"tag=3"| UNDEFINED["Undefined"]
    Tag --> |"tag=7"| FLOAT64["Float64"]
    Tag --> |"tag<0"| RefCountedTypes["Reference-counted types"]
    
    RefCountedTypes --> |"tag=-1"| OBJECT["Object"]
    RefCountedTypes --> |"tag=-7"| STRING["String"]
    RefCountedTypes --> |"tag=-8"| SYMBOL["Symbol"]
    RefCountedTypes --> |"tag=-10"| BIGINT["BigInt"]
```

Sources: [quickjs.h:67-87](), [quickjs.h:196-245](), [README.md:602-604]()

Key operations on JSValues:

```c
// Create values of different types
JSValue JS_NewBool(JSContext *ctx, JS_BOOL val);
JSValue JS_NewInt32(JSContext *ctx, int32_t val);
JSValue JS_NewFloat64(JSContext *ctx, double d);
JSValue JS_NewString(JSContext *ctx, const char *str);

// Reference counting
JSValue JS_DupValue(JSContext *ctx, JSValueConst v);
void JS_FreeValue(JSContext *ctx, JSValue v);

// Type checking and conversion
JS_BOOL JS_IsNumber(JSValueConst v);
JS_BOOL JS_IsBool(JSValueConst v);
JS_BOOL JS_IsNull(JSValueConst v);
JS_BOOL JS_IsUndefined(JSValueConst v);
JS_BOOL JS_IsString(JSValueConst v);
JS_BOOL JS_IsObject(JSValueConst v);

int JS_ToInt32(JSContext *ctx, int32_t *pres, JSValueConst val);
int JS_ToInt64(JSContext *ctx, int64_t *pres, JSValueConst val);
int JS_ToFloat64(JSContext *ctx, double *pres, JSValueConst val);
const char *JS_ToCString(JSContext *ctx, JSValueConst val1);
```

Sources: [quickjs.h:507-615](), [quickjs.h:684-712](), [README.md:602-604]()

### Object Operations

QuickJS provides functions to create, manipulate and access properties of JavaScript objects:

```c
// Object creation
JSValue JS_NewObject(JSContext *ctx);
JSValue JS_NewObjectProto(JSContext *ctx, JSValueConst proto);
JSValue JS_NewArray(JSContext *ctx);

// Property access
JSValue JS_GetProperty(JSContext *ctx, JSValueConst this_obj, JSAtom prop);
JSValue JS_GetPropertyStr(JSContext *ctx, JSValueConst this_obj, const char *prop);
JSValue JS_GetPropertyUint32(JSContext *ctx, JSValueConst this_obj, uint32_t idx);

// Property setting
int JS_SetProperty(JSContext *ctx, JSValueConst this_obj, JSAtom prop, JSValue val);
int JS_SetPropertyStr(JSContext *ctx, JSValueConst this_obj, const char *prop, JSValue val);
int JS_SetPropertyUint32(JSContext *ctx, JSValueConst this_obj, uint32_t idx, JSValue val);

// Property definition with attributes
int JS_DefineProperty(JSContext *ctx, JSValueConst this_obj, JSAtom prop, JSValueConst val,
                     JSValueConst getter, JSValueConst setter, int flags);
```

Sources: [quickjs.h:714-753](), [quickjs.h:793-803]()

### Function Calls and Script Evaluation

QuickJS provides a way to call JavaScript functions from C and evaluate script code:

```c
// Function calls
JSValue JS_Call(JSContext *ctx, JSValueConst func_obj, JSValueConst this_obj,
               int argc, JSValueConst *argv);
JSValue JS_Invoke(JSContext *ctx, JSValueConst this_val, JSAtom atom,
                  int argc, JSValueConst *argv);
JSValue JS_CallConstructor(JSContext *ctx, JSValueConst func_obj,
                           int argc, JSValueConst *argv);

// Script evaluation
JSValue JS_Eval(JSContext *ctx, const char *input, size_t input_len,
                const char *filename, int eval_flags);
```

Sources: [quickjs.h:773-785](), [README.md:616-622]()

### Error and Exception Handling

QuickJS uses a specific JSValue to represent exceptions:

```c
// Throw an exception
JSValue JS_Throw(JSContext *ctx, JSValue obj);

// Get the current exception
JSValue JS_GetException(JSContext *ctx);

// Predefined exception creators
JSValue JS_ThrowSyntaxError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowTypeError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowReferenceError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowRangeError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowInternalError(JSContext *ctx, const char *fmt, ...);
JSValue JS_ThrowOutOfMemory(JSContext *ctx);
```

Sources: [quickjs.h:633-643](), [README.md:612-614]()

### C Functions in JavaScript

You can define C functions that can be called from JavaScript:

```c
// C function type definitions
typedef JSValue JSCFunction(JSContext *ctx, JSValueConst this_val, int argc, JSValueConst *argv);
typedef JSValue JSCFunctionMagic(JSContext *ctx, JSValueConst this_val, int argc, JSValueConst *argv, int magic);
typedef JSValue JSCFunctionData(JSContext *ctx, JSValueConst this_val, int argc, JSValueConst *argv, int magic, JSValue *func_data);

// Create a function object
JSValue JS_NewCFunction(JSContext *ctx, JSCFunction *func, const char *name, int length);
JSValue JS_NewCFunctionMagic(JSContext *ctx, JSCFunctionMagic *func, const char *name, int length, int magic);
```

Sources: [quickjs.h:314-316](), [README.md:606-610]()

### JS Classes and C Opaque Data

QuickJS allows attaching C opaque data to JavaScript objects through a class system:

```c
// Define a class ID
JSClassID JS_NewClassID(JSClassID *pclass_id);

// Register a class with the runtime
int JS_NewClass(JSRuntime *rt, JSClassID class_id, const JSClassDef *class_def);

// Create an object of a given class
JSValue JS_NewObjectClass(JSContext *ctx, int class_id);

// Set and get the opaque data of an object
void JS_SetOpaque(JSValue obj, void *opaque);
void *JS_GetOpaque(JSValueConst obj, JSClassID class_id);
```

Sources: [quickjs.h:479-506](), [README.md:624-631]()

### Memory Management

QuickJS provides functions to manage memory allocation and set limits:

```c
// Set the maximum stack size
void JS_SetMaxStackSize(JSRuntime *rt, size_t stack_size);

// Memory allocation functions for use by application code
void *js_malloc(JSContext *ctx, size_t size);
void js_free(JSContext *ctx, void *ptr);
void *js_realloc(JSContext *ctx, void *ptr, size_t size);
char *js_strdup(JSContext *ctx, const char *str);
```

Sources: [quickjs.h:339-348](), [quickjs.h:387-400](), [README.md:638-644]()

## JavaScript API Extensions

QuickJS provides several JavaScript API extensions beyond the standard ECMAScript specification.

### Standard Library Modules

QuickJS includes two main modules: `std` and `os`.

```mermaid
flowchart TB
    subgraph "Standard Library"
        STD["std module"] --- FileOps["File Operations"]
        STD --- Utilities["String/Array Utilities"]
        STD --- Eval["Script Evaluation"]
        
        OS["os module"] --- Process["Process Management"]
        OS --- Signals["Signal Handling"]
        OS --- Timer["Timers"]
        OS --- Workers["Worker Threads"]
        OS --- LowLevelIO["Low-level File I/O"]
    end
```

Sources: [README.md:310-489]()

#### std Module

The `std` module provides wrappers for standard C library functions:

```javascript
// Import the std module
import * as std from "std";

// File operations
let file = std.open("file.txt", "r");
let content = file.readAsString();
file.close();

// Console output
std.puts("Hello, world!");
std.printf("Value: %d\n", 42);

// Global eval
std.evalScript("console.log('Dynamic code');");
```

Sources: [README.md:329-479]()

#### os Module

The `os` module provides operating system-specific functionality:

```javascript
// Import the os module
import * as os from "os";

// Low-level file operations
let fd = os.open("file.txt", os.O_RDONLY);
let buffer = new Uint8Array(100);
let bytesRead = os.read(fd, buffer.buffer, 0, 100);
os.close(fd);

// Timers
let timerID = os.setTimeout(() => {
    console.log("Timeout occurred");
}, 1000);
os.clearTimeout(timerID);
```

Sources: [README.md:481-589]()

### Mathematical Extensions

QuickJS provides mathematical extensions in the `qjsbn` version:

```mermaid
flowchart LR
    Math["Math Extensions"] --> BigInt["BigInt\n(arbitrary precision integers)"]
    Math --> BigFloat["BigFloat\n(arbitrary precision floating point)"]
    Math --> BigDecimal["BigDecimal\n(decimal floating point)"]
    Math --> Operators["Operator Overloading"]
    Math --> Modes["Special Modes"]
    
    Modes --> BigIntMode["BigInt Mode\n('use bigint')"]
    Modes --> MathMode["Math Mode\n('use math')"]
```

Sources: [README.md:292-301]()

## Module System

QuickJS supports ES6 modules with both JavaScript and C implementations:

```mermaid
flowchart TB
    ModuleSystem["Module System"] --> ESModules["ES6 Modules"]
    ModuleSystem --> NativeModules["Native C Modules"]
    ModuleSystem --> DynamicModules["Dynamically Loaded Modules (.so)"]
    
    ESModules --> |"import * from 'x'"| ImportSyntax["ES6 Import Syntax"]
    NativeModules --> |"linked at compile time"| StaticLinking["Static C Modules"]
    DynamicModules --> |"loaded at runtime"| DynamicLinking["Dynamic Libraries"]
```

Sources: [README.md:303-309](), [README.md:634-636]()

## API Use Cases

### Embedding QuickJS in Applications

The typical workflow for embedding QuickJS in an application:

```mermaid
sequenceDiagram
    participant App as Application
    participant RT as JSRuntime
    participant CTX as JSContext
    participant Code as JavaScript Code
    
    App->>RT: JS_NewRuntime()
    App->>CTX: JS_NewContext(runtime)
    App->>CTX: Add intrinsic objects (JS_AddIntrinsicBaseObjects, etc.)
    App->>CTX: Register C functions/modules
    App->>Code: JS_Eval() to execute code
    Code->>App: Call back through registered C functions
    App->>CTX: Process results
    App->>CTX: JS_FreeContext()
    App->>RT: JS_FreeRuntime()
```

Sources: [quickjs.h:333-376](), [README.md:597-631]()

### Creating Native Modules

The process for creating native C modules in QuickJS:

```c
// Define module initialization function
JSModuleDef *js_init_module(JSContext *ctx, const char *module_name) {
    JSModuleDef *m;
    m = JS_NewCModule(ctx, module_name, js_my_module_init);
    if (!m)
        return NULL;
    
    // Add exports
    JS_AddModuleExport(ctx, m, "myFunction");
    return m;
}

// Initialize module and define exported functions
static int js_my_module_init(JSContext *ctx, JSModuleDef *m) {
    // Define exported functions
    JS_SetModuleExport(ctx, m, "myFunction",
                      JS_NewCFunction(ctx, js_my_function, "myFunction", 1));
    return 0;
}

// Implementation of exported function
static JSValue js_my_function(JSContext *ctx, JSValueConst this_val,
                           int argc, JSValueConst *argv) {
    // Function implementation
    return JS_NewInt32(ctx, 42);
}
```

Sources: [README.md:634-636]()

## API Best Practices

1. **Reference Counting**: Always balance calls to `JS_DupValue()` and `JS_FreeValue()` to avoid memory leaks.
2. **Exception Handling**: Check for `JS_IsException()` after API calls that can return exceptions.
3. **Memory Management**: Set appropriate memory limits for constrained environments.
4. **Context Lifetime**: Ensure contexts are properly freed after use.
5. **GC Pressure**: Be aware of object creation patterns that may affect garbage collection.

Sources: [quickjs.h:645-664]()

## Related Documentation

For more detailed information about specific aspects of QuickJS:

- [Runtime and Memory Management](#2.3) - Details of QuickJS memory management and garbage collection
- [Module System](#3.4) - Information about the module system implementation
- [Mathematical Extensions](#6) - Comprehensive documentation of the mathematical extensions

---

