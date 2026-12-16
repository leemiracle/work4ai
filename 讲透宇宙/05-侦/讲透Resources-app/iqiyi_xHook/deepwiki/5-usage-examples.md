<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 5 Usage Examples · fetched 2026-11-16 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java](xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java)
- [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/NativeHandler.java](xhookwrapper/xhook/src/main/java/com/qiyi/xhook/NativeHandler.java)
- [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java](xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java)

</details>



This page provides practical examples and patterns for using xHook in various Android application scenarios. Here you'll find common use cases, integration patterns, and code examples to help you effectively implement PLT hooking in your projects. For background information on PLT hooking concepts, see [Core Concepts](#2) and for complete API documentation, see [API Documentation](#4).

## Overview of xHook Usage Flow

The typical usage pattern of xHook follows a consistent flow from initialization to hook execution:

```mermaid
flowchart TD
    subgraph "1. Initialization"
        A["Loading xHook library"] --> B["Initialize xHook"]
    end
    
    subgraph "2. Hook Registration"
        C["Register hooks using regex patterns"] --> D["Optional: Ignore specific hooks"]
    end
    
    subgraph "3. Hook Activation"
        E["Perform refresh (sync/async)"] --> F["Load target libraries"]
        F --> G["Optional: Periodic refresh"]
    end
    
    subgraph "4. Optional Configuration"
        H["Enable/disable debug logging"] 
        I["Enable/disable SIGSEGV protection"]
    end
    
    B --> C
    D --> E
    G --> E
    B --> H
    B --> I
```

Sources: [README.md:52-130](), [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]()

## Basic Usage

### Initialization

The first step in using xHook is to initialize the library:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "XHook.java"
    participant Native as "NativeHandler.java"
    participant Lib as "libxhook.so"
    
    App->>XHook: "getInstance()"
    App->>XHook: "init(context)"
    XHook->>XHook: "System.loadLibrary('xhook')"
    XHook-->>App: "return inited status"
    App->>XHook: "Optional: enableDebug(boolean)"
    XHook->>Native: "enableDebug(boolean)"
    Native->>Lib: "native call"
    App->>XHook: "Optional: enableSigSegvProtection(boolean)"
    XHook->>Native: "enableSigSegvProtection(boolean)"
    Native->>Lib: "native call"
```

Example initialization code:

```java
// Initialize xHook
com.qiyi.xhook.XHook.getInstance().init(context);
if(!com.qiyi.xhook.XHook.getInstance().isInited()) {
    // Handle initialization failure
    return;
}

// Optional: Enable debug logging
com.qiyi.xhook.XHook.getInstance().enableDebug(true);

// Optional: Disable segmentation fault protection (enabled by default)
com.qiyi.xhook.XHook.getInstance().enableSigSegvProtection(false);
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-20](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:25-120]()

### Registering Hooks

After initialization, you need to register the functions you want to hook:

```java
// Native code example
xhook_register("libpattern.so", "function_name", replacement_function, &original_function);
```

The registration is typically done in a native module via JNI. The first parameter is a regular expression matching the library pathname, the second is the function symbol name, the third is your replacement function, and the fourth is an optional pointer to store the original function address.

Sources: [README.md:58-63]()

### Hook Activation

To activate the registered hooks, you need to call the `refresh` method:

```java
// Sync mode (blocking call)
com.qiyi.xhook.XHook.getInstance().refresh(false);

// Async mode (non-blocking call)
com.qiyi.xhook.XHook.getInstance().refresh(true);
```

For libraries loaded after the initial hook activation, you may need to call `refresh` again. A common pattern is to periodically refresh in a background thread:

```java
new Thread(new Runnable() {
    @Override
    public void run() {
        while(true) {
            com.qiyi.xhook.XHook.getInstance().refresh(true);
            try {
                Thread.sleep(5000);
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }
    }
}).start();
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:27-59](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:58-70]()

## Common Use Cases

### Memory Leak Detection

One common use case is detecting memory leaks by hooking memory allocation and deallocation functions:

```mermaid
flowchart LR
    subgraph "Original Flow"
        A1["App code"] -->|"malloc()"| B1["libc.so:malloc"]
        A2["App code"] -->|"free()"| B2["libc.so:free"]
    end
    
    subgraph "Hooked Flow"
        C1["App code"] -->|"malloc()"| D1["my_malloc()"]
        D1 -->|"Track allocation"| E1["Memory Tracker"]
        D1 -->|"Call original"| F1["libc.so:malloc"]
        
        C2["App code"] -->|"free()"| D2["my_free()"]
        D2 -->|"Track deallocation"| E2["Memory Tracker"]
        D2 -->|"Call original"| F2["libc.so:free"]
    end
```

Native code example:

```c
// Hook registration
xhook_register(".*\\.so$", "malloc",  my_malloc,  NULL);
xhook_register(".*\\.so$", "calloc",  my_calloc,  NULL);
xhook_register(".*\\.so$", "realloc", my_realloc, NULL);
xhook_register(".*\\.so$", "free",    my_free,    NULL);

// Implementation example of hooked function
void* my_malloc(size_t size) {
    void* ptr = original_malloc(size);
    // Track allocation
    track_memory_allocation(ptr, size);
    return ptr;
}
```

Sources: [README.md:136-140]()

### Network Traffic Monitoring

You can monitor network activity by hooking socket-related functions:

```c
// Hook registration
xhook_register(".*\\.so$", "getaddrinfo", my_getaddrinfo, NULL);
xhook_register(".*\\.so$", "socket",      my_socket,      NULL);
xhook_register(".*\\.so$", "setsockopt",  my_setsockopt,  NULL);
xhook_register(".*\\.so$", "bind",        my_bind,        NULL);
xhook_register(".*\\.so$", "listen",      my_listen,      NULL);
xhook_register(".*\\.so$", "connect",     my_connect,     NULL);
xhook_register(".*\\.so$", "shutdown",    my_shutdown,    NULL);
xhook_register(".*\\.so$", "close",       my_close,       NULL);
```

This approach allows you to:
- Log all network connections
- Collect metrics on network performance
- Detect security issues in network communication
- Implement custom network policies

Sources: [README.md:143-150]()

### Android Logging Interception

You can intercept Android logging functions to:
- Filter logs
- Save logs to a local file
- Modify log content
- Analyze application behavior

```c
// Hook registration
xhook_register(".*\\.so$", "__android_log_write",  my_log_write,  NULL);
xhook_register(".*\\.so$", "__android_log_print",  my_log_print,  NULL);
xhook_register(".*\\.so$", "__android_log_vprint", my_log_vprint, NULL);
xhook_register(".*\\.so$", "__android_log_assert", my_log_assert, NULL);
```

Sources: [README.md:153-156]()

### System Function Tracking

You can track system functions while ignoring specific libraries:

```c
// Hook registration
xhook_register("^/system/.*$", "mmap",   my_mmap,   NULL);
xhook_register("^/vendor/.*$", "munmap", my_munmap, NULL);

// Ignore specific libraries
xhook_ignore(".*/linker$",   "mmap");
xhook_ignore(".*/linker$",   "munmap");
xhook_ignore(".*/linker64$", "mmap");
xhook_ignore(".*/linker64$", "munmap");
```

Sources: [README.md:159-164]()

### Security Applications

xHook can be used for security purposes:

```c
// Defense against potential injection attacks
xhook_register(".*com\\.hacker.*\\.so$", "malloc", my_malloc_always_return_NULL, NULL);
xhook_register(".*/libhacker\\.so$", "connect", my_connect_with_recorder, NULL);
```

Sources: [README.md:167-168]()

### Bug Fixes for Third-party Libraries

You can fix bugs in third-party libraries by replacing problematic functions:

```c
// Fix buggy function in vendor library
xhook_register(".*some_vendor.*/libvictim\\.so$", "bad_func", my_nice_func, NULL);
```

Sources: [README.md:171]()

## Advanced Usage Patterns

### Combining Multiple Hook Types

You can combine different hook types in a single application:

```mermaid
flowchart TD
    A["Application Initialization"] --> B["Initialize xHook"]
    B --> C1["Register memory hooks"]
    B --> C2["Register network hooks"]
    B --> C3["Register custom hooks"]
    C1 --> D["Refresh hooks (sync)"]
    C2 --> D
    C3 --> D
    D --> E["Load target libraries"]
    E --> F["Start background refresh thread"]
    F -->|"Periodically"| G["Refresh hooks (async)"]
```

### Selective Library Hooking

You can be selective about which libraries to hook using regular expressions:

```c
// Hook all .so files
xhook_register(".*\\.so$", "function", my_function, NULL);

// Hook only system libraries
xhook_register("^/system/.*\\.so$", "function", my_function, NULL);

// Hook only a specific library
xhook_register("^/data/app/.*myapp.*/lib/arm/libspecific\\.so$", "function", my_function, NULL);
```

### Ignoring Libraries

You can choose to ignore all hooks for certain libraries:

```c
// Ignore WebView Chromium library
xhook_ignore(".*/libwebviewchromium.so$", NULL);
```

This is particularly useful for large libraries or libraries that might be incompatible with your hooking approach.

Sources: [README.md:174]()

## Best Practices

1. **Initialize Early**: Initialize xHook as early as possible in your application lifecycle.

2. **Refresh Strategically**: Call `refresh` at appropriate times:
   - After initial hook registration
   - After loading new libraries
   - Periodically in a background thread

3. **Debug Mode Management**:
   - Enable debug mode during development: `enableDebug(true)`
   - Disable debug mode in production for better performance

4. **SIGSEGV Protection**:
   - Keep SIGSEGV protection enabled in production: `enableSigSegvProtection(true)`
   - Disable it during debugging to catch coding issues: `enableSigSegvProtection(false)`

5. **Memory Management**:
   - Call `clear()` after completing your hook operations to free memory
   - Be cautious with hook patterns that affect a large number of libraries

6. **Regular Expression Usage**:
   - Use precise regular expressions to limit scope
   - Remember that xHook only supports POSIX Basic Regular Expressions (BRE)

Sources: [README.md:89-130](), [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:25-120]()

## Complete Integration Example

Below is a complete integration example showing the typical usage flow of xHook in an Android application:

```mermaid
sequenceDiagram
    participant App as "MainActivity"
    participant XHook as "XHook.getInstance()"
    participant BizLib as "Business Library"
    participant TargetLib as "Target Library"
    
    App->>XHook: "init(context)"
    Note over XHook: Loads libxhook.so
    XHook-->>App: "return initialization status"
    
    App->>XHook: "enableDebug(true/false)"
    App->>XHook: "enableSigSegvProtection(true/false)"
    
    App->>BizLib: "init()"
    Note over BizLib: Registers hook points
    Note over BizLib: via native JNI calls to xhook_register
    
    App->>XHook: "refresh(false)"
    Note over XHook: Synchronously applies hooks
    
    App->>TargetLib: "init()"
    Note over TargetLib: Target functions now hooked
    
    App->>TargetLib: "start()"
    Note over TargetLib: Hooked functions execute
    
    App->>XHook: "refresh(false)"
    Note over XHook: Refresh again for newly loaded libraries
    
    App->>App: "Create background refresh thread"
    loop Every 5 seconds
        App->>XHook: "refresh(true)"
        Note over XHook: Asynchronously applies hooks
    end
```

This example reflects the integration pattern shown in [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]() and demonstrates a complete implementation of xHook in a real application scenario.

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]()

For more specific use cases and examples, refer to [Basic Usage](#5.1) and [Advanced Examples](#5.2).

---

