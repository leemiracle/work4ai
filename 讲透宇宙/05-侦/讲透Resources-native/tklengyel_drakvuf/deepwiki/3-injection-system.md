<!-- source: DeepWiki mcp.deepwiki.com · repo tklengyel/drakvuf · page 3 Injection System · fetched 2026-11-16 -->

# Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drakvuf.cpp](src/drakvuf.cpp)
- [src/drakvuf.h](src/drakvuf.h)
- [src/libinjector/injector.c](src/libinjector/injector.c)
- [src/libinjector/injector_stack.c](src/libinjector/injector_stack.c)
- [src/libinjector/libinjector.h](src/libinjector/libinjector.h)
- [src/libusermode/running.cpp](src/libusermode/running.cpp)
- [src/libusermode/uh-private.hpp](src/libusermode/uh-private.hpp)
- [src/libusermode/userhook.cpp](src/libusermode/userhook.cpp)
- [src/libusermode/userhook.hpp](src/libusermode/userhook.hpp)
- [src/libusermode/userhook_inject.cpp](src/libusermode/userhook_inject.cpp)
- [src/libusermode/userhook_pf.cpp](src/libusermode/userhook_pf.cpp)

</details>



The DRAKVUF Injection System enables researchers to inject and execute code within guest virtual machines for dynamic analysis. This system provides mechanisms for launching applications, injecting code, and hooking user-mode functions to monitor and intercept application behavior. For information on hooking at the user-mode level specifically, see [User-Mode Hooking](#3.2).

## Overview

The Injection System consists of two primary components:

1. **Process Injection Library (libinjector)**: Handles code injection and process creation within guest VMs
2. **User-Mode Hooking (libusermode)**: Manages the interception of function calls in userspace applications

Both components enable powerful analysis capabilities through virtualization-based introspection, allowing DRAKVUF to manipulate and monitor guest applications with minimal footprint.

Sources:
- [src/libinjector/libinjector.h:119-213]()
- [src/libusermode/userhook.hpp:105-244]()

## System Architecture

```mermaid
flowchart TD
    subgraph "DRAKVUF Core"
        DrakvufCore["drakvuf_c"] --> LibVMI["LibVMI\nVM Memory Introspection"]
        DrakvufCore --> LibDrakvuf["libdrakvuf\nOS Operations"]
    end
    
    subgraph "Injection System"
        InjectionLib["libinjector\nProcess Injection"] --> InjMethods["Injection Methods\n- CreateProc\n- ShellExec\n- ShellCode\n- WriteFile\n- Others"]
        UserHooking["libusermode\nUserMode Hooks"] --> HookManager["Hook Management\n- DLL Detection\n- Function Interception"]
    end
    
    subgraph "Guest VM"
        TargetProc["Target Process"]
        DLLs["DLLs"]
        Functions["Functions"]
    end
    
    DrakvufCore --> InjectionLib
    DrakvufCore --> UserHooking
    InjectionLib --> TargetProc
    UserHooking --> DLLs
    DLLs --> Functions
    UserHooking -.-> Functions

    Plugins["DRAKVUF Plugins"] --> InjectionLib
    Plugins --> UserHooking
```

The Injection System serves as a bridge between DRAKVUF's analysis capabilities and the guest VM's processes. It leverages VMI (Virtual Machine Introspection) primitives to manipulate memory and execution context within the guest.

Sources:
- [src/drakvuf.h:125-182]()
- [src/drakvuf.cpp:105-455]()
- [src/libinjector/injector.c:105-214]()

## Injection Methods

The Injection System supports various methods to introduce code into a guest VM:

| Method | Description | Operating Systems |
|--------|-------------|-------------------|
| CreateProc | Creates a new process using OS APIs | Windows |
| ShellExec | Executes using ShellExecute API | Windows |
| ShellCode | Injects and executes raw shellcode | Windows |
| ReadFile | Reads file contents from the guest | Windows |
| WriteFile | Writes file contents to the guest | Windows |
| ExecProc | Executes a process | Linux |
| TerminateProc | Terminates a running process | Windows |
| ExitThread | Terminates a specific thread | Windows |

The appropriate method is selected based on the analysis requirements and guest OS.

```mermaid
flowchart LR
    start["inject_cmd()"] --> detect["Detect OS Type"]
    detect --> winOS{"Windows?"}
    winOS -->|Yes| winInject["injector_start_app_on_win()"]
    winOS -->|No| linuxCheck{"Linux?"}
    linuxCheck -->|Yes| linuxInject["injector_start_app_on_linux()"]
    linuxCheck -->|No| unsupported["Unsupported OS"]
    
    winInject --> method{"Injection Method"}
    method -->|"CREATEPROC"| createProc["Create Process"]
    method -->|"SHELLEXEC"| shellExec["Shell Execute"]
    method -->|"SHELLCODE"| shellCode["Inject Shellcode"]
    method -->|"WRITE_FILE"| writeFile["Write File"]
    
    linuxInject --> linuxMethod{"Injection Method"}
    linuxMethod -->|"EXECPROC"| execProc["Execute Process"]
    
    createProc --> complete["Return Status"]
    shellExec --> complete
    shellCode --> complete
    writeFile --> complete
    execProc --> complete
    unsupported --> complete
```

Sources:
- [src/libinjector/libinjector.h:133-156]()
- [src/libinjector/injector.c:110-213]()
- [src/drakvuf.cpp:369-408]()

## Process Injection Workflow

The process injection workflow in DRAKVUF follows these steps:

1. **Request Initialization**: A component (typically a plugin) requests injection by calling `inject_cmd()`
2. **Method Selection**: The appropriate injection method is selected based on the parameters provided
3. **Parameter Preparation**: Arguments and data for the injected code are prepared
4. **Stack Setup**: A stack frame is created for the injected code
5. **Execution**: The code is injected and executed within the guest VM
6. **Monitoring**: The system monitors for completion or failure
7. **Cleanup**: Resources are freed once the injection completes

During injection, DRAKVUF carefully manages the guest VM's state to ensure stability and proper execution.

Sources:
- [src/drakvuf.cpp:369-408]()
- [src/libinjector/injector_stack.c:116-742]()

## Stack Manipulation

A critical aspect of the injection process is stack manipulation to set up function calls within the guest VM. DRAKVUF handles both 32-bit and 64-bit application stacks, respecting the calling conventions for each architecture:

```mermaid
flowchart TD
    setup["setup_stack()"] --> detect{"Detect Architecture"}
    detect -->|32-bit| setup32["setup_stack_32()"]
    detect -->|64-bit| setup64["setup_stack_64()"]
    
    setup32 --> placeArgs32["Place arguments on stack\n(right-to-left)"]
    placeArgs32 --> saveRet32["Save return address"]
    saveRet32 --> growStack32["Adjust stack pointer"]
    
    setup64 --> firstFour["First 4 args in registers\n(rcx, rdx, r8, r9)"]
    firstFour --> restOnStack["5+ args on stack"]
    restOnStack --> homingSpace["Allocate homing space"]
    homingSpace --> saveRet64["Save return address"]
    saveRet64 --> growStack64["Adjust stack pointer"]
```

The stack manipulation code carefully handles different types of arguments, including:
- Integers
- Strings
- Structures
- Arrays

Each type requires specific handling to ensure proper placement on the stack or in registers.

Sources:
- [src/libinjector/injector_stack.c:116-742]()
- [src/libinjector/libinjector.h:186-235]()

## User-Mode Hooking

The User-Mode Hooking component allows DRAKVUF to intercept function calls within userspace applications. The system works by:

1. Observing when DLLs are loaded into a process through system calls like `NtMapViewOfSection` or `NtProtectVirtualMemory`
2. Identifying target DLLs and functions to hook
3. Installing breakpoints at the function entry points
4. Intercepting calls to these functions and executing custom callbacks

### DLL Monitoring and Hook Installation

```mermaid
sequenceDiagram
    participant VM as Guest VM
    participant System as System Call Trap
    participant DLLHook as DLL Hook Logic
    participant VMI as VMI Layer
    
    VM->>System: NtMapViewOfSection or NtProtectVirtualMemory
    System->>DLLHook: Notify DLL mapping
    DLLHook->>VMI: Get MMVAD info for DLL
    VMI-->>DLLHook: Return MMVAD info
    DLLHook->>DLLHook: Check if DLL is of interest
    
    alt DLL is interesting
        DLLHook->>VMI: Resolve export table
        VMI-->>DLLHook: Return export info
        DLLHook->>VMI: Translate function symbols
        VMI-->>DLLHook: Return function addresses
        DLLHook->>VMI: Install breakpoints
        DLLHook->>DLLHook: Mark DLL as hooked
    end
```

The user-mode hooking system employs two different approaches to ensure the target functions are accessible:

1. **Page-Fault-Based Method**: Triggers page faults to force loading of memory pages containing the target functions
2. **Injection-Based Method**: Uses memory copying functions to ensure the target code is loaded and accessible

Sources:
- [src/libusermode/userhook.cpp:105-992]()
- [src/libusermode/userhook_inject.cpp:105-262]()
- [src/libusermode/userhook_pf.cpp:105-217]()

### Hook Activation Flow

When a hooked function is called in the guest VM, the following sequence occurs:

1. The breakpoint at the function entry triggers a VM exit
2. DRAKVUF captures the event and identifies the corresponding hook
3. The registered callback is executed with context information
4. The callback can inspect and potentially modify function arguments
5. Execution is resumed, potentially with modified behavior

This mechanism provides visibility into application behavior and enables sophisticated analysis techniques.

Sources:
- [src/libusermode/uh-private.hpp:105-315]()
- [src/libusermode/userhook.cpp:150-467]()

## Injection System API

The Injection System exposes several key APIs for other components to leverage:

### Process Injection API

```c
// Main function to start an application in the guest VM
injector_status_t injector_start_app(
    drakvuf_t drakvuf,              // DRAKVUF instance
    vmi_pid_t pid,                  // Target process ID
    uint32_t tid,                   // Target thread ID (optional)
    const char* app,                // Command/application to run
    const char* cwd,                // Working directory
    injection_method_t method,      // Injection method
    output_format_t format,         // Output format
    const char* binary_path,        // Path for binary (if needed)
    const char* target_process,     // Target process name
    bool break_loop_on_detection,   // Break on detection flag
    injector_t* injector_to_be_freed, // Injector to be freed
    bool global_search,             // Global search flag
    bool wait_for_exit,             // Wait for exit flag
    int args_count,                 // Argument count
    const char* args[],             // Arguments array
    vmi_pid_t* injected_pid         // Resulting injected PID
);

// Terminate a process in the guest VM
void injector_terminate(
    drakvuf_t drakvuf,
    vmi_pid_t injection_pid,
    uint32_t injection_tid,
    vmi_pid_t pid
);
```

### User-Mode Hooking API

```c
// Register a usermode callback for hooking
void drakvuf_register_usermode_callback(
    drakvuf_t drakvuf,
    usermode_cb_registration* reg
);

// Request a hook on a function in a DLL
bool drakvuf_request_usermode_hook(
    drakvuf_t drakvuf,
    const dll_view_t* dll,
    const plugin_target_config_entry_t* target,
    callback_t callback,
    void* extra
);

// Hook a function in a running process
void drakvuf_request_userhook_on_running_process(
    drakvuf_t drakvuf,
    addr_t target_process,
    const std::string& dll_name,
    const std::string& func_name,
    callback_t cb,
    void* extra
);
```

Sources:
- [src/libinjector/libinjector.h:250-279]()
- [src/libusermode/userhook.hpp:240-270]()
- [src/drakvuf.cpp:369-408]()

## High-Level Integration

The Injection System is integrated with the main DRAKVUF component through the `drakvuf_c` class, which provides high-level methods:

```mermaid
classDiagram
    class drakvuf_c {
        +inject_cmd()
        +write_file()
        +exit_thread()
        +terminate()
        +loop()
        +pause()
        +resume()
    }
    
    class libinjector {
        +injector_start_app()
        +injector_terminate()
        +injector_exitthread()
    }
    
    class userhook {
        +request_usermode_hook()
        +register_plugin()
        +is_supported()
    }
    
    drakvuf_c --> libinjector: uses
    drakvuf_c --> userhook: uses
```

The main `drakvuf_c` class handles timeouts, error conditions, and the integration of the Injection System with the rest of DRAKVUF.

Sources:
- [src/drakvuf.h:125-182]()
- [src/drakvuf.cpp:369-455]()

## Usage Considerations

When using the Injection System, consider the following:

1. **OS Compatibility**: Different injection methods have different OS compatibility. Always check if your target method is supported on the guest OS.

2. **Architecture Support**: The user-mode hooking system has some limitations based on guest architecture, particularly for 32-bit systems.

3. **Stability Impact**: Injecting code and hooking functions can impact guest stability. Use appropriate error handling and timeouts.

4. **Execution Context**: Be aware of the execution context in which injected code runs, particularly regarding privileges and access rights.

5. **Timing**: DLL hooks may not be active immediately after the DLL is loaded. There's a process to ensure the target functions are properly accessible before hooks can be placed.

Sources:
- [src/libusermode/userhook.cpp:848-868]()
- [src/libinjector/injector.c:128-166]()

## Conclusion

The DRAKVUF Injection System provides powerful capabilities for dynamic analysis through process injection and user-mode function hooking. By leveraging virtual machine introspection techniques, it enables researchers to:

1. Launch applications within the guest VM
2. Inject custom code into running processes
3. Monitor and intercept function calls in userspace applications
4. Manipulate execution and data for analysis purposes

This functionality forms a core part of DRAKVUF's analysis capabilities, enabling sophisticated dynamic analysis of guest systems with minimal footprint and high stealth.

---

