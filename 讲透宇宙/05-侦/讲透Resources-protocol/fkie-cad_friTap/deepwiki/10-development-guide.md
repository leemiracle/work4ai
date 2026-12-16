<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 10 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ssl_log.ts](agent/ssl_log.ts)
- [agent/util/process_infos.ts](agent/util/process_infos.ts)
- [agent/wine/wine_agent.ts](agent/wine/wine_agent.ts)
- [friTap/assets/tcpdump_binaries/tcpdump_arm32_android](friTap/assets/tcpdump_binaries/tcpdump_arm32_android)
- [friTap/assets/tcpdump_binaries/tcpdump_arm64_android](friTap/assets/tcpdump_binaries/tcpdump_arm64_android)
- [friTap/assets/tcpdump_binaries/tcpdump_x86_64_android](friTap/assets/tcpdump_binaries/tcpdump_x86_64_android)
- [friTap/assets/tcpdump_binaries/tcpdump_x86_android](friTap/assets/tcpdump_binaries/tcpdump_x86_android)
- [package-lock.json](package-lock.json)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide is intended for developers who want to extend friTap by adding support for new SSL/TLS libraries, platforms, or contribute to the core functionality. It covers the project structure, build system, extension patterns, and development workflows.

For information about using friTap as a tool, see [Getting Started](#2). For the Python API reference, see [Python API Reference](#7). For command-line usage, see [Command-Line Interface Reference](#8).

---

## Project Structure

The friTap codebase is organized into two main components: the Python host process and the TypeScript Frida agent that runs inside target processes.

### Repository Layout

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> PythonPkg["friTap/ (Python package)"]
    Root --> AgentSrc["agent/ (TypeScript source)"]
    Root --> BuildConfig["Build Configuration"]
    
    PythonPkg --> PyCore["Core Python modules<br/>ssl_logger.py, pcap.py, android.py"]
    PythonPkg --> PyAssets["assets/<br/>Compiled agent & binaries"]
    
    AgentSrc --> AgentCore["ssl_log.ts (entry point)"]
    AgentSrc --> Platforms["Platform modules<br/>linux/, windows/, android/, ios/, macos/, wine/"]
    AgentSrc --> SSLLibs["SSL library handlers<br/>ssl_lib/"]
    AgentSrc --> Shared["shared/<br/>shared_functions.ts, shared_structures.ts"]
    AgentSrc --> Utils["util/<br/>log.ts, process_infos.ts, anti_root.ts"]
    
    BuildConfig --> SetupPy["setup.py<br/>Python package metadata"]
    BuildConfig --> PackageJson["package.json & package-lock.json<br/>npm dependencies"]
    BuildConfig --> TsConfig["TypeScript configuration"]
    
    style AgentCore fill:#f9f9f9
    style PyCore fill:#f9f9f9
```

**Sources:** [setup.py:1-84](), [agent/ssl_log.ts:1-286](), [package-lock.json:1-2000]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `friTap/` | Python package implementing the host-side logic | `ssl_logger.py`, `pcap.py`, `android.py`, `friTap.py` |
| `agent/` | TypeScript source for the Frida agent | `ssl_log.ts`, platform agents, SSL library handlers |
| `agent/ssl_lib/` | SSL/TLS library hooking implementations | Individual library handlers (OpenSSL, NSS, etc.) |
| `agent/shared/` | Cross-platform shared code | `shared_functions.ts`, `shared_structures.ts` |
| `agent/util/` | Utility functions | `process_infos.ts`, `log.ts`, `anti_root.ts` |
| `friTap/assets/` | Compiled agent and binaries | `_ssl_log.js`, `tcpdump_binaries/` |

**Sources:** [setup.py:49-61](), Repository structure analysis

---

## Development Environment Setup

### Prerequisites

Install the required development tools:

```bash
# Python dependencies (runtime + development)
pip install -r requirements.txt

# Node.js dependencies for TypeScript compilation
npm install
```

The key development dependencies are:
- **frida-compile** (v19.0.4+): Compiles TypeScript to single-file JavaScript agent
- **TypeScript** (v5.8.2+): TypeScript compiler
- **@types/frida-gum** (v19.0.1+): Type definitions for Frida's Gum API

**Sources:** [package-lock.json:406-419](), [requirements.txt:1-10](), [setup.py:20-32]()

### Project Dependencies

```mermaid
graph LR
    Dev["Developer"]
    
    Dev --> Python["Python Environment<br/>Python 3.8+"]
    Dev --> Node["Node.js Environment<br/>npm"]
    
    Python --> PythonDeps["Python Dependencies<br/>frida>=15.0.0<br/>frida-tools>=10.0.0<br/>scapy, hexdump, etc."]
    
    Node --> NodeDeps["Node Dependencies<br/>frida-compile<br/>typescript<br/>@types/frida-gum"]
    
    PythonDeps --> Runtime["Runtime Components"]
    NodeDeps --> BuildProcess["Build Process"]
    
    BuildProcess --> CompiledAgent["_ssl_log.js<br/>(Compiled Agent)"]
    
    Runtime --> Deploy["Deployed friTap"]
    CompiledAgent --> Deploy
    
    style CompiledAgent fill:#f9f9f9
    style Deploy fill:#f9f9f9
```

**Sources:** [package-lock.json:6-26](), [requirements.txt:1-10]()

---

## Building the Frida Agent

The TypeScript agent source in `agent/` must be compiled into a single JavaScript file that Frida can load. This is done using `frida-compile`.

### Build Process Overview

```mermaid
graph TB
    TSSource["TypeScript Source Files<br/>agent/**/*.ts"]
    
    TSSource --> EntryPoint["Entry Point<br/>agent/ssl_log.ts"]
    
    EntryPoint --> FridaCompile["frida-compile<br/>Bundler & Transpiler"]
    
    FridaCompile --> SingleJS["Single JavaScript File<br/>friTap/assets/_ssl_log.js"]
    
    SingleJS --> LoadedByPython["Loaded by ssl_logger.py<br/>get_script method"]
    
    LoadedByPython --> InjectedAgent["Injected into<br/>Target Process"]
    
    style FridaCompile fill:#f9f9f9
    style SingleJS fill:#f9f9f9
```

**Sources:** [agent/ssl_log.ts:1-286](), [setup.py:54-60](), [package-lock.json:406-419]()

### Compilation Command

The compilation process uses `frida-compile` which is defined as a dev dependency:

```bash
# Compile the agent
npx frida-compile agent/ssl_log.ts -o friTap/assets/_ssl_log.js
```

The `frida-compile` tool:
1. Resolves all TypeScript imports starting from `agent/ssl_log.ts`
2. Transpiles TypeScript to JavaScript
3. Bundles all modules into a single file
4. Outputs to `friTap/assets/_ssl_log.js`

**Sources:** [package-lock.json:406-419](), [setup.py:54-60]()

### Template Variables

The compiled agent contains placeholder strings that are replaced at runtime by the Python host:

```mermaid
graph LR
    CompiledAgent["Compiled _ssl_log.js<br/>Contains placeholders"]
    
    CompiledAgent --> Placeholder1["{OFFSETS}"]
    CompiledAgent --> Placeholder2["{PATTERNS}"]
    
    Placeholder1 --> Runtime1["Replaced at runtime<br/>with offset configuration"]
    Placeholder2 --> Runtime2["Replaced at runtime<br/>with pattern data"]
    
    Runtime1 --> FinalAgent["Final Agent Code"]
    Runtime2 --> FinalAgent
    
    FinalAgent --> Injected["Injected into<br/>Target Process"]
    
    style CompiledAgent fill:#f9f9f9
    style FinalAgent fill:#f9f9f9
```

The agent code receives configuration via `recv()` calls that wait for the Python host to send data:

[agent/ssl_log.ts:134-148]() demonstrates the offset configuration exchange:
```typescript
send("offset_hooking")
const enable_offset_based_hooking_state = recv('offset_hooking', value => {
    if (value.payload !== null && value.payload !== undefined) {
        offsets = value.payload;
    }
});
enable_offset_based_hooking_state.wait();
```

**Sources:** [agent/ssl_log.ts:116-148](), Python ssl_logger.py (not in provided files)

---

## Adding New SSL/TLS Library Support

To add support for a new SSL/TLS library, you need to create a handler that intercepts the library's read/write functions and key generation functions.

### Library Handler Architecture

```mermaid
graph TB
    NewLib["New SSL Library<br/>(e.g., CustomTLS)"]
    
    NewLib --> BaseClass["Create Base Class<br/>agent/ssl_lib/customtls.ts"]
    
    BaseClass --> CoreMethods["Implement Core Methods<br/>install_plaintext_read_hook<br/>install_plaintext_write_hook<br/>install_key_extraction_hook"]
    
    CoreMethods --> PlatformImpl["Create Platform Implementations<br/>agent/linux/customtls_linux.ts<br/>agent/windows/customtls_windows.ts"]
    
    PlatformImpl --> Registration["Register in Platform Agent<br/>module_library_mapping"]
    
    Registration --> Loader["Loaded by ssl_library_loader<br/>shared/shared_functions.ts"]
    
    style BaseClass fill:#f9f9f9
    style Registration fill:#f9f9f9
```

**Sources:** [agent/ssl_log.ts:1-286](), SSL library implementations in agent/ssl_lib/

### Step 1: Create Base Handler Class

Create a new file `agent/ssl_lib/your_library.ts` with the core hooking logic:

```typescript
// Essential imports
import { devlog } from "../util/log.js";
import { socket_library } from "../shared/shared_structures.js";
import { getPortsAndAddresses, ResolveSocketFd } from "../shared/shared_functions.js";

export class YourLibrary {
    // Module handle for the library
    private module_name: string;
    
    // Address resolution function (varies by platform)
    private socket_library_methods: any;
    
    constructor(moduleName: string, socketLibrary: string) {
        this.module_name = moduleName;
        this.socket_library_methods = ResolveSocketFd(socketLibrary);
    }
    
    // Core hooking methods to implement:
    install_plaintext_read_hook(): void {
        // Hook read function (e.g., SSL_read, gnutls_record_recv)
    }
    
    install_plaintext_write_hook(): void {
        // Hook write function (e.g., SSL_write, gnutls_record_send)
    }
    
    install_key_extraction_hook(): void {
        // Hook key generation or install callback
    }
}
```

### Step 2: Create Platform-Specific Implementations

Extend the base class for each platform in `agent/<platform>/your_library_<platform>.ts`:

```typescript
import { YourLibrary } from "../ssl_lib/your_library.js";

export class YourLibrary_Linux extends YourLibrary {
    constructor(moduleName: string, socketLibrary: string) {
        super(moduleName, socketLibrary);
    }
    
    // Override methods with platform-specific implementations
    install_plaintext_read_hook(): void {
        // Linux-specific hooking (e.g., Module.getExportByName)
        const read_ptr = Module.getExportByName(this.module_name, "your_lib_read");
        Interceptor.attach(read_ptr, {
            onEnter: function(args) {
                // Capture arguments
            },
            onLeave: function(retval) {
                // Send plaintext data
            }
        });
    }
}
```

**Sources:** Various SSL library implementations across agent/ directory

### Step 3: Register in Platform Module Mapping

Add your library to the `module_library_mapping` in the platform agent file:

[agent/linux/linux_agent.ts:1-100]() (conceptual example):
```typescript
export function load_linux_hooking_agent() {
    var moduleNames = getModuleNames();
    
    const mapping: Array<[RegExp, ModuleHookingType, string?]> = [
        // Add your library pattern
        [/your_lib/, ModuleHookingType.YourLibrary],
        
        // Existing patterns...
        [/(libssl|libcrypto)/, ModuleHookingType.OpenSSL_BoringSSL],
        // ...
    ];
    
    ssl_library_loader(moduleNames, mapping, platform_name, socket_library);
}
```

### Step 4: Add to ModuleHookingType Enum

Update the `ModuleHookingType` enum in [agent/shared/shared_structures.ts]():

```typescript
export enum ModuleHookingType {
    // Existing types...
    OpenSSL_BoringSSL,
    NSS,
    GnuTLS,
    
    // Add your new type
    YourLibrary
}
```

### Step 5: Implement Hooking Function

Add the actual hooking function that gets invoked when your library is detected:

```typescript
export function your_library_execute(moduleName: string, platform: string) {
    if (platform === "linux") {
        const lib = new YourLibrary_Linux(moduleName, socket_library);
        lib.install_plaintext_read_hook();
        lib.install_plaintext_write_hook();
        lib.install_key_extraction_hook();
    }
    // Handle other platforms...
}
```

**Sources:** [agent/shared/shared_structures.ts:1-100]() (conceptual), Various platform agents

### Data Flow for New Library

```mermaid
sequenceDiagram
    participant Target as "Target App<br/>using CustomTLS"
    participant Hook as "Interceptor Hook<br/>on customtls_read"
    participant Agent as "Frida Agent"
    participant Host as "Python Host"
    
    Target->>Hook: customtls_read(ctx, buf, len)
    Hook->>Hook: Capture args in onEnter
    Hook->>Target: Call original function
    Target->>Hook: Return plaintext data
    Hook->>Hook: Extract plaintext in onLeave
    Hook->>Agent: getPortsAndAddresses(sockfd)
    Agent->>Agent: Format datalog message
    Agent->>Host: send({ contentType: "datalog", ... })
    Host->>Host: Write to PCAP
```

**Sources:** SSL library implementations across agent/ directory

---

## Adding New Platform Support

Adding support for a new platform (e.g., FreeBSD, Solaris) involves creating a platform-specific agent module and integrating it with the platform detection system.

### Platform Detection Flow

```mermaid
graph TB
    AgentInit["Agent Initialization<br/>ssl_log.ts:load_os_specific_agent"]
    
    AgentInit --> PlatformInfo["getDetailedPlatformInfo<br/>util/process_infos.ts"]
    
    PlatformInfo --> Checks["Platform Check Functions"]
    
    Checks --> IsWindows["isWindows()<br/>Process.platform == 'windows'"]
    Checks --> IsAndroid["isAndroid()<br/>Java.available && Process.platform == 'linux'"]
    Checks --> IsLinux["isLinux()<br/>Process.platform == 'linux' && !Java"]
    Checks --> IsWine["isWine()<br/>wine64 or ntdll.dll.so modules"]
    Checks --> IsiOS["isiOS()<br/>darwin + UIApplication framework"]
    Checks --> IsMacOS["isMacOS()<br/>darwin + NSApplication framework"]
    
    IsWindows --> LoadWindows["load_windows_hooking_agent"]
    IsAndroid --> LoadAndroid["load_android_hooking_agent"]
    IsLinux --> LoadLinux["load_linux_hooking_agent"]
    IsWine --> LoadWine["load_wine_hooking_agent"]
    IsiOS --> LoadiOS["load_ios_hooking_agent"]
    IsMacOS --> LoadMacOS["load_macos_hooking_agent"]
    
    style PlatformInfo fill:#f9f9f9
    style AgentInit fill:#f9f9f9
```

**Sources:** [agent/ssl_log.ts:206-274](), [agent/util/process_infos.ts:1-360]()

### Step 1: Create Platform Detection Function

Add a new detection function in [agent/util/process_infos.ts]():

```typescript
export function isYourPlatform(): boolean {
    // Implement platform-specific detection logic
    // Examples:
    // - Check Process.platform
    // - Check for platform-specific modules
    // - Check for platform-specific system calls
    
    if (Process.platform === "your_platform") {
        // Additional verification if needed
        return true;
    }
    return false;
}
```

[agent/util/process_infos.ts:201-250]() demonstrates Wine detection using module enumeration:
```typescript
export function isWine(): boolean {
    if (Process.platform !== "linux") {
        return false;
    }
    
    try {
        const modules = Process.enumerateModules();
        const moduleNames = modules.map(m => m.name.toLowerCase());
        
        // Early indicators: Wine process loader
        const earlyIndicators = ["wine64", "wine-preloader", "wine64-preloader"];
        
        // Late indicators: Wine DLL wrappers
        const lateIndicators = ["ntdll.dll.so", "ntdll.so", "kernelbase.dll.so"];
        
        // Check for indicators...
    }
}
```

**Sources:** [agent/util/process_infos.ts:201-250]()

### Step 2: Create Platform Agent Module

Create `agent/your_platform/your_platform_agent.ts`:

```typescript
import { module_library_mapping, ModuleHookingType } from "../shared/shared_structures.js";
import { log } from "../util/log.js";
import { getModuleNames, ssl_library_loader } from "../shared/shared_functions.js";

var platform_name = "your_platform";
var moduleNames: Array<string> = getModuleNames();

// Define socket library for your platform
export const socket_library = "libc"; // or platform-specific

// Define library patterns to hook
const platform_library_patterns: Array<[RegExp, ModuleHookingType, string?]> = [
    [/(libssl|libcrypto)/, ModuleHookingType.OpenSSL_BoringSSL],
    [/libgnutls/, ModuleHookingType.GnuTLS],
    // Add platform-specific patterns...
];

export function load_your_platform_hooking_agent() {
    log(`Running Script on YourPlatform`);
    
    // Initialize platform-specific hooks (e.g., dynamic loader interception)
    // hook_dlopen(); // if applicable
    
    // Load SSL library hooks
    ssl_library_loader(moduleNames, platform_library_patterns, platform_name, socket_library);
}
```

[agent/wine/wine_agent.ts:1-77]() provides a complete example of platform agent structure, including the socket library definition and pattern mapping.

**Sources:** [agent/wine/wine_agent.ts:1-77](), [agent/linux/linux_agent.ts]() (not fully shown)

### Step 3: Integrate with Platform Loader

Update [agent/ssl_log.ts:206-274]() to include your platform:

```typescript
function load_os_specific_agent() {
    const platformInfo = getDetailedPlatformInfo();
    
    if(isWindows()){
        // ...
    } else if(isAndroid()){
        // ...
    } else if(isYourPlatform()){
        log('Running Script on YourPlatform');
        if(enable_socket_tracing){
            socket_trace_execute();
        }
        load_your_platform_hooking_agent();
    } else if(isLinux()){
        // ...
    }
    // ...
}
```

**Sources:** [agent/ssl_log.ts:206-274]()

### Step 4: Create Platform-Specific Library Implementations

For each SSL library you want to support, create platform-specific implementations:

- `agent/your_platform/openssl_boringssl_your_platform.ts`
- `agent/your_platform/gnutls_your_platform.ts`
- etc.

These should extend the base library classes and implement platform-specific hooking logic (symbol resolution, calling conventions, etc.).

**Sources:** Various platform-specific library implementations across agent/ directory

---

## Testing and Debugging

### Local Testing Workflow

```mermaid
graph LR
    Edit["Edit TypeScript<br/>agent/**/*.ts"]
    
    Edit --> Compile["Compile Agent<br/>frida-compile"]
    
    Compile --> TestApp["Prepare Test App<br/>with target library"]
    
    TestApp --> RunFriTap["Run friTap<br/>fritap -t <target>"]
    
    RunFriTap --> Verify["Verify Output<br/>PCAP, keylog, console"]
    
    Verify --> Debug["Debug if needed<br/>-v, -do, -d flags"]
    
    Debug --> Edit
    
    style Compile fill:#f9f9f9
    style Verify fill:#f9f9f9
```

**Sources:** CLI usage patterns, Development workflow

### Debugging Techniques

#### 1. Enable Verbose Logging

Use the logging functions in [agent/util/log.ts]():

```typescript
import { log, devlog } from "../util/log.js";

// Regular logs (always shown with -v)
log("[YourLibrary] Hooking read function");

// Development logs (shown with -do)
devlog(`[YourLibrary] Found function at ${ptr}`);
```

#### 2. Use Debug Flags

- **`-v` / `--verbose`**: Enable verbose output from the agent
- **`-do` / `--debug_output`**: Show devlog() messages
- **`-d` / `--enable_debugger`**: Wait for debugger attach (not fully shown in files)

#### 3. List Loaded Libraries

Use `--list-libraries` to see what modules are loaded:

```bash
fritap --list-libraries -t <target>
```

This helps verify that your library pattern correctly matches the loaded module.

#### 4. Test Individual Hooks

When developing a new library handler, test incrementally:

1. First, just install read hook
2. Verify plaintext is captured correctly
3. Add write hook
4. Finally, add key extraction

#### 5. Socket Resolution Testing

Ensure socket file descriptor resolution works on your platform:

```typescript
// In your hook's onEnter or onLeave
const sockInfo = getPortsAndAddresses(sockfd, this.socket_library_methods);
devlog(`Socket info: ${JSON.stringify(sockInfo)}`);
```

**Sources:** [agent/util/log.ts]() (conceptual), CLI flags from usage patterns

### Pattern-Based Hooking Testing

For libraries that require pattern-based hooking (stripped binaries), test pattern accuracy:

1. Use BoringSecretHunter or manual analysis to extract patterns
2. Add patterns to `patterns.json`
3. Test with `--enable-pattern-based-hooking`
4. Verify hooks are installed at correct addresses

**Sources:** Pattern-based hooking system (referenced in overview diagrams)

---

## Contribution Guidelines

### Code Organization Principles

1. **Platform Independence in Base Classes**: Core library logic in `agent/ssl_lib/` should be platform-agnostic where possible
2. **Platform-Specific Extensions**: Platform-specific behavior goes in `agent/<platform>/`
3. **Shared Utilities**: Common functions in `agent/shared/` and `agent/util/`
4. **No Platform-Specific Code in ssl_log.ts**: The main entry point should only do platform detection and delegation

**Sources:** Observed code organization patterns

### Naming Conventions

| Component | Convention | Example |
|-----------|-----------|---------|
| Base library class | Library name in PascalCase | `OpenSSL_BoringSSL` |
| Platform-specific class | Base name + `_` + Platform | `OpenSSL_BoringSSL_Linux` |
| Execute function | `<library>_execute` | `boring_execute` |
| Agent loader function | `load_<platform>_hooking_agent` | `load_linux_hooking_agent` |
| Platform detection | `is<Platform>()` | `isAndroid()`, `isLinux()` |

**Sources:** [agent/util/process_infos.ts:10-258](), Various library implementations

### TypeScript to JavaScript Compilation

Always test your changes after compilation:

```bash
# 1. Edit TypeScript
vim agent/your_platform/your_library.ts

# 2. Compile
npx frida-compile agent/ssl_log.ts -o friTap/assets/_ssl_log.js

# 3. Test without reinstalling package (during development)
python3 -m friTap.friTap -t <target>
```

### Configuration Interfaces

If adding new configuration options, update the interfaces in [agent/ssl_log.ts:16-114]():

```typescript
interface IOffsets {
    openssl?: {
        SSL_read?: IAddress,
        SSL_write?: IAddress,
        // ...
    },
    your_library?: {
        your_lib_read?: IAddress,
        your_lib_write?: IAddress,
        // ...
    }
}
```

This allows users to provide manual address offsets for your library via `offsets.json`.

**Sources:** [agent/ssl_log.ts:16-114]()

### Python Integration

If your changes require Python-side modifications:

1. Update `friTap/ssl_logger.py` to pass new configuration to agent
2. Update CLI argument parsing in `friTap/friTap.py`
3. Update [setup.py:54-60]() if adding new asset files

### Testing Checklist

Before submitting contributions:

- [ ] Code compiles without TypeScript errors
- [ ] frida-compile produces valid JavaScript
- [ ] Library pattern correctly matches target module name
- [ ] Read hooks capture plaintext correctly
- [ ] Write hooks capture plaintext correctly
- [ ] Key extraction works (if applicable)
- [ ] Socket information is retrieved correctly
- [ ] Works on at least one target platform
- [ ] No console errors in verbose mode (`-v`)
- [ ] PCAP output is valid (can be opened in Wireshark)
- [ ] Keylog output is in NSS Key Log format (if keys extracted)

**Sources:** Development workflow, Output formats

### Development Workflow Diagram

```mermaid
graph TB
    Fork["Fork Repository"]
    
    Fork --> Clone["Clone & Setup<br/>npm install<br/>pip install -r requirements.txt"]
    
    Clone --> Branch["Create Feature Branch<br/>git checkout -b feature/new-library"]
    
    Branch --> Implement["Implement Changes<br/>Add library handler<br/>Add platform support"]
    
    Implement --> Build["Build Agent<br/>npx frida-compile"]
    
    Build --> Test["Test Locally<br/>Run against test app"]
    
    Test --> Verify["Verify Output<br/>Check PCAP, keylog"]
    
    Verify --> Commit["Commit Changes<br/>git commit"]
    
    Commit --> Push["Push to Fork<br/>git push origin feature/new-library"]
    
    Push --> PR["Create Pull Request<br/>Describe changes & testing"]
    
    style Build fill:#f9f9f9
    style Test fill:#f9f9f9
    style PR fill:#f9f9f9
```

**Sources:** Standard Git/GitHub workflow, Build process

---

## Advanced Topics

### Custom Frida Scripts Integration

Users can provide custom scripts that run before friTap's hooks using the `-c` flag. Your new library handlers should be compatible with this:

1. Custom script runs first
2. friTap's `load_os_specific_agent()` runs second
3. Both sets of hooks coexist

Ensure your hooks don't conflict with common custom hooking patterns.

**Sources:** Custom script feature mentioned in architecture overview

### Offset-Based Hooking

For advanced use cases, implement support for manual address offsets in your library handler:

```typescript
export function your_library_execute(moduleName: string, platform: string) {
    const lib = new YourLibrary_Platform(moduleName, socket_library);
    
    // Check if user provided manual offsets
    if (offsets.your_library?.your_lib_read) {
        const offsetConfig = offsets.your_library.your_lib_read;
        const baseAddr = offsetConfig.absolute 
            ? ptr(offsetConfig.address)
            : Module.getBaseAddress(moduleName).add(offsetConfig.address);
        
        // Hook at specified address
        Interceptor.attach(baseAddr, { /* ... */ });
    } else {
        // Use symbol-based or pattern-based hooking
        lib.install_plaintext_read_hook();
    }
}
```

**Sources:** [agent/ssl_log.ts:16-114](), Offset configuration interface

### Pattern-Based Hooking Integration

If your library might be statically linked or stripped, implement pattern-based hooking support:

1. Define primary, fallback, and secondary patterns for key functions
2. Add patterns to `patterns.json` structure
3. Use `Memory.scan()` to locate functions by byte patterns
4. See Pattern-Based Hooking (page #6.1) for detailed information

**Sources:** Pattern-based hooking system (referenced in overview)

---

## Summary

Extending friTap involves:

1. **For new libraries**: Create base class in `agent/ssl_lib/`, platform implementations in `agent/<platform>/`, and register in module mapping
2. **For new platforms**: Add detection function in `process_infos.ts`, create platform agent in `agent/<platform>/`, integrate in `ssl_log.ts`
3. **Build process**: Use `frida-compile` to bundle TypeScript into single JavaScript file
4. **Testing**: Compile, test with real applications, verify PCAP and keylog output
5. **Contribution**: Follow naming conventions, test thoroughly, submit PR with documentation

The modular architecture allows independent development of platform support and library support, which can be combined through the `module_library_mapping` system.

**Sources:** [agent/ssl_log.ts:1-286](), [agent/util/process_infos.ts:1-360](), [package-lock.json:406-419](), [setup.py:1-84](), Various platform and library implementations

---

