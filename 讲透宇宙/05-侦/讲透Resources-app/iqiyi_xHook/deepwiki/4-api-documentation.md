<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 4 API Documentation · fetched 2026-11-16 -->

# API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libxhook/jni/xhook.h](libxhook/jni/xhook.h)

</details>



This page provides comprehensive documentation for xHook's API, detailing both the native C/C++ functions and the Java API wrapper. The documentation covers all public interfaces for integrating and utilizing xHook in Android applications to implement PLT hooking. For conceptual information about PLT hooking, see [PLT Hooking on Android](#2.1). For implementation details, see [Core Implementation](#3.1).

## API Overview

xHook provides a straightforward API for implementing PLT hooks in native Android libraries. The API enables developers to:

- Register function hooks for specific symbols in shared libraries
- Ignore previously registered hooks
- Refresh and apply all registered hooks
- Control debug output and safety features

```mermaid
flowchart TB
    subgraph "API Entry Points"
        Register["xhook_register()"]
        Ignore["xhook_ignore()"]
        Refresh["xhook_refresh()"]
        Clear["xhook_clear()"]
        Debug["xhook_enable_debug()"]
        SigSegv["xhook_enable_sigsegv_protection()"]
    end
    
    subgraph "Internal Processing"
        HookRegistry["Hook Registry"]
        ELFParser["ELF Parser"]
        MemoryManager["Memory Manager"]
        PLTModifier["PLT/GOT Modifier"]
    end
    
    subgraph "Target Application"
        NativeLibs["Native Libraries"]
        TargetFunc["Target Functions"]
        ReplacementFunc["Replacement Functions"]
    end
    
    Register --> HookRegistry
    Ignore --> HookRegistry
    Refresh --> HookRegistry
    Refresh --> ELFParser
    Refresh --> MemoryManager
    Refresh --> PLTModifier
    Clear --> HookRegistry
    Debug --> HookRegistry
    SigSegv --> MemoryManager
    
    HookRegistry --> PLTModifier
    ELFParser --> PLTModifier
    MemoryManager --> PLTModifier
    
    PLTModifier --> NativeLibs
    NativeLibs --> TargetFunc
    PLTModifier -.-> ReplacementFunc
    ReplacementFunc -.-> TargetFunc
```

Sources: [libxhook/jni/xhook.h](libxhook/jni/xhook.h), [README.md:52-132](README.md:52-132)

## Native C API

The native C API is defined in [libxhook/jni/xhook.h](libxhook/jni/xhook.h) and provides direct access to xHook's functionality. This API can be used from native C/C++ code in Android applications.

### Function Reference

#### xhook_register

```c
int xhook_register(const char *pathname_regex_str, const char *symbol, 
                   void *new_func, void **old_func);
```

**Purpose:** Registers a hook for a specific symbol in libraries matching the provided pathname pattern.

**Parameters:**
- `pathname_regex_str`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to hook
- `new_func`: Pointer to the replacement function
- `old_func`: Output parameter that will receive a pointer to the original function (can be NULL)

**Returns:** 0 on success, non-zero on failure

**Notes:**
- The replacement function must have the same signature as the original function
- The regular expression only supports POSIX BRE (Basic Regular Expression)
- This function only registers the hook, it doesn't apply it immediately

**Example:**
```c
void *old_malloc = NULL;
xhook_register(".*\\.so$", "malloc", my_malloc_function, &old_malloc);
```

#### xhook_ignore

```c
int xhook_ignore(const char *pathname_regex_str, const char *symbol);
```

**Purpose:** Ignores previously registered hook(s) based on pathname pattern and symbol.

**Parameters:**
- `pathname_regex_str`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to ignore (NULL to ignore all symbols)

**Returns:** 0 on success, non-zero on failure

**Notes:**
- When `symbol` is NULL, all hooks for libraries matching `pathname_regex_str` will be ignored
- This function only modifies the hook registry, it doesn't affect already applied hooks

**Example:**
```c
xhook_ignore(".*/libwebviewchromium.so$", NULL); // Ignore all hooks in this library
```

#### xhook_refresh

```c
int xhook_refresh(int async);
```

**Purpose:** Applies all registered hooks to loaded libraries.

**Parameters:**
- `async`: 1 for asynchronous hook application, 0 for synchronous

**Returns:** 0 on success, non-zero on failure

**Notes:**
- xHook maintains a cache of loaded libraries from `/proc/self/maps` to optimize performance
- Only newly loaded libraries will be processed in subsequent calls
- Asynchronous mode performs hooking in a separate thread

**Example:**
```c
xhook_refresh(1); // Apply hooks asynchronously
```

#### xhook_clear

```c
void xhook_clear();
```

**Purpose:** Clears all cached data and resets global flags to default values.

**Parameters:** None

**Returns:** None

**Notes:**
- Call this after you've applied all hooks to free memory
- This does not remove hooks that have already been applied

**Example:**
```c
xhook_refresh(0);
xhook_clear(); // Free memory after hooks are applied
```

#### xhook_enable_debug

```c
void xhook_enable_debug(int flag);
```

**Purpose:** Enables or disables debug logging.

**Parameters:**
- `flag`: 1 to enable debug logs, 0 to disable

**Returns:** None

**Notes:**
- Debug logs are sent to logcat with the tag "xhook"
- Disabled by default for performance

**Example:**
```c
xhook_enable_debug(1); // Enable debug logs
```

#### xhook_enable_sigsegv_protection

```c
void xhook_enable_sigsegv_protection(int flag);
```

**Purpose:** Enables or disables protection against segmentation faults during hooking.

**Parameters:**
- `flag`: 1 to enable protection, 0 to disable

**Returns:** None

**Notes:**
- Enabled by default
- Prevents crashes caused by xHook's memory operations
- Should be enabled in release builds but disabled in debug builds

**Example:**
```c
xhook_enable_sigsegv_protection(0); // Disable for debugging
```

Sources: [libxhook/jni/xhook.h:33-44](libxhook/jni/xhook.h:33-44), [README.md:56-130](README.md:56-130)

## Java API

xHook provides a Java wrapper for Android applications, allowing hook management from Java code.

```mermaid
classDiagram
    class XHookJava {
        -boolean inited
        +static XHookJava getInstance()
        +boolean init(Context context)
        +int register(String pathname_regex, String symbol, long new_func, long[] old_func)
        +int ignore(String pathname_regex, String symbol)
        +int refresh(boolean async)
        +void clear()
        +void enableDebug(boolean flag)
        +void enableSigSegvProtection(boolean flag)
    }
    
    class NativeHandler {
        -native int register(String pathname_regex, String symbol, long new_func, long[] old_func)
        -native int ignore(String pathname_regex, String symbol)
        -native int refresh(boolean async)
        -native void clear()
        -native void enableDebug(boolean flag)
        -native void enableSigSegvProtection(boolean flag)
    }
    
    XHookJava --> NativeHandler : uses
```

### XHookJava Class

#### Singleton Access

```java
public static XHookJava getInstance()
```

**Purpose:** Gets the singleton instance of the XHookJava class.

**Returns:** Singleton instance of XHookJava

**Example:**
```java
XHookJava xhook = XHookJava.getInstance();
```

#### Initialization

```java
public boolean init(Context context)
```

**Purpose:** Initializes the xHook library with Android context.

**Parameters:**
- `context`: Android context object

**Returns:** true if initialization succeeded, false otherwise

**Example:**
```java
if (xhook.init(getApplicationContext())) {
    // xHook initialized successfully
}
```

#### Register Hook

```java
public int register(String pathname_regex, String symbol, long new_func, long[] old_func)
```

**Purpose:** Registers a hook for a specific symbol in libraries matching the provided pathname pattern.

**Parameters:**
- `pathname_regex`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to hook
- `new_func`: Address of the replacement function
- `old_func`: Array of size 1 to receive the address of the original function

**Returns:** 0 on success, non-zero on failure

**Example:**
```java
long[] oldFunc = new long[1];
int result = xhook.register(".*\\.so$", "malloc", myMallocFuncAddress, oldFunc);
```

#### Ignore Hook

```java
public int ignore(String pathname_regex, String symbol)
```

**Purpose:** Ignores previously registered hook(s) based on pathname pattern and symbol.

**Parameters:**
- `pathname_regex`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to ignore (null to ignore all symbols)

**Returns:** 0 on success, non-zero on failure

**Example:**
```java
xhook.ignore(".*/libwebviewchromium.so$", null);
```

#### Refresh Hooks

```java
public int refresh(boolean async)
```

**Purpose:** Applies all registered hooks to loaded libraries.

**Parameters:**
- `async`: true for asynchronous hook application, false for synchronous

**Returns:** 0 on success, non-zero on failure

**Example:**
```java
xhook.refresh(true); // Apply hooks asynchronously
```

#### Clear Cache

```java
public void clear()
```

**Purpose:** Clears all cached data and resets global flags to default values.

**Example:**
```java
xhook.clear();
```

#### Enable Debug

```java
public void enableDebug(boolean flag)
```

**Purpose:** Enables or disables debug logging.

**Parameters:**
- `flag`: true to enable debug logs, false to disable

**Example:**
```java
xhook.enableDebug(true);
```

#### Enable Segmentation Fault Protection

```java
public void enableSigSegvProtection(boolean flag)
```

**Purpose:** Enables or disables protection against segmentation faults during hooking.

**Parameters:**
- `flag`: true to enable protection, false to disable

**Example:**
```java
xhook.enableSigSegvProtection(true);
```

Sources: Architecture diagrams and information from the provided system overview

## Common Usage Patterns

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "xHook Library"
    participant ELF as "ELF/Libraries"
    
    App->>XHook: Initialize (init/xhook_enable_*)
    App->>XHook: Register hooks (xhook_register)
    App->>XHook: Ignore specific hooks (xhook_ignore)
    App->>XHook: Refresh (xhook_refresh)
    
    XHook->>ELF: Parse ELF headers
    XHook->>ELF: Locate symbols
    XHook->>ELF: Modify GOT/PLT entries
    
    Note over XHook,ELF: Hooking complete
    
    App->>XHook: Clear cache (xhook_clear)
    
    Note over App,ELF: Function calls redirected
    
    ELF-->>App: Calls through hooked functions
```

### Basic Hooking Pattern

The typical pattern for using xHook follows these steps:

1. **Initialize**: Set up xHook with appropriate configuration
2. **Register**: Register hooks for functions you want to intercept
3. **Refresh**: Apply the hooks to currently loaded libraries
4. **Clear**: Optionally clear caches after hooking is complete

#### Native C/C++ Example

```c
// Initialize with debug output
xhook_enable_debug(1);

// Register hooks
xhook_register(".*\\.so$", "malloc", my_malloc, &old_malloc);
xhook_register(".*\\.so$", "free", my_free, &old_free);

// Ignore specific libraries
xhook_ignore(".*/linker$", NULL);

// Apply hooks synchronously
xhook_refresh(0);

// Clear cache to save memory
xhook_clear();
```

#### Java Example

```java
// Get instance and initialize
XHookJava xhook = XHookJava.getInstance();
xhook.init(context);

// Configure
xhook.enableDebug(true);
xhook.enableSigSegvProtection(true);

// Register hooks
xhook.register(".*\\.so$", "malloc", myMallocPtr, oldMallocPtr);
xhook.register(".*\\.so$", "free", myFreePtr, oldFreePtr);

// Ignore specific libraries
xhook.ignore(".*/linker$", null);

// Apply hooks asynchronously
xhook.refresh(true);

// Clear cache
xhook.clear();
```

### Common Use Cases

The xHook API can be used for various purposes, including:

| Use Case | Functions to Hook | Purpose |
|----------|-------------------|---------|
| Memory Leak Detection | `malloc`, `calloc`, `realloc`, `free` | Track memory allocations and detect leaks |
| Network Monitoring | `socket`, `connect`, `getaddrinfo`, etc. | Monitor network activity and connections |
| Performance Profiling | Various system and library calls | Measure execution time of functions |
| Security Analysis | Critical API calls | Monitor for potential security issues |
| Bug Fixes | Problematic functions | Replace buggy library functions with fixed versions |
| Logging/Debugging | Logging functions | Intercept and redirect logging |

Sources: [README.md:135-178](README.md:135-178)

## Error Handling and Best Practices

### Error Codes

The functions `xhook_register()`, `xhook_ignore()`, and `xhook_refresh()` return integer error codes:

- **0**: Success
- **Non-zero**: Failure (specific error codes are documented in the implementation)

### Best Practices

1. **Error Checking**
   ```c
   if (0 != xhook_register(".*\\.so$", "malloc", my_malloc, &old_malloc)) {
       // Handle error
   }
   ```

2. **Hook Registration Order**
   - Register all hooks before calling `xhook_refresh()`
   - Call `xhook_ignore()` after registering hooks but before refreshing

3. **Function Signatures**
   - Ensure replacement functions have exactly the same signature as original functions
   - Cast function pointers appropriately to avoid undefined behavior

4. **Thread Safety**
   - For thread safety, use synchronous refresh (`xhook_refresh(0)`) before any hooked functions might be called
   - Asynchronous refresh is suitable for initialization phases

5. **Performance Considerations**
   - Limit the scope of regular expressions to only target necessary libraries
   - Use specific symbol names rather than hooking all functions
   - Call `xhook_clear()` after successful hooking to free memory

6. **Debugging**
   - Enable debug mode with `xhook_enable_debug(1)` during development
   - Disable SFP with `xhook_enable_sigsegv_protection(0)` during debugging to catch errors
   - Re-enable SFP for production builds

7. **Library Loading Timing**
   - Account for dynamically loaded libraries by periodically calling `xhook_refresh()`
   - Consider hooking the dynamic loader functions to detect when new libraries are loaded

Sources: [README.md:125-130](README.md:125-130)

## API Limitations and Considerations

1. **PLT Hook Limitations**
   - xHook can only hook functions called through the PLT
   - Direct function calls within the same binary cannot be hooked
   - Inline functions cannot be hooked

2. **Regular Expression Support**
   - Only POSIX BRE (Basic Regular Expression) syntax is supported
   - Complex patterns might impact performance

3. **Android Version Compatibility**
   - Supports Android 4.0 - 10 (API level 14 - 29)
   - Different Android versions may have variations in ELF structure

4. **Architecture Support**
   - Supports armeabi, armeabi-v7a, arm64-v8a, x86, and x86_64
   - Each architecture has different PLT/GOT implementation details

5. **Memory Impact**
   - Hooking many functions increases memory footprint
   - Call `xhook_clear()` to reduce memory usage after hooking

6. **Symbol Resolution**
   - Supports both ELF HASH and GNU HASH indexed symbols
   - Supports SLEB128 encoded relocation info

Sources: [README.md:15-28](README.md:15-28)

---

