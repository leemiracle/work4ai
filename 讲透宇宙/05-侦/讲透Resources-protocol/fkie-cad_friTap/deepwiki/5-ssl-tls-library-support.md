<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 5 SSL/TLS Library Support · fetched 2026-11-16 -->

# SSL/TLS Library Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/android/openssl_boringssl_android.ts](agent/android/openssl_boringssl_android.ts)
- [agent/ios/openssl_boringssl_ios.ts](agent/ios/openssl_boringssl_ios.ts)
- [agent/linux/openssl_boringssl_linux.ts](agent/linux/openssl_boringssl_linux.ts)
- [agent/macos/openssl_boringssl_macos.ts](agent/macos/openssl_boringssl_macos.ts)
- [agent/shared/shared_functions.ts](agent/shared/shared_functions.ts)
- [agent/ssl_lib/openssl_boringssl.ts](agent/ssl_lib/openssl_boringssl.ts)
- [agent/windows/openssl_boringssl_windows.ts](agent/windows/openssl_boringssl_windows.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



This page provides a comprehensive overview of friTap's SSL/TLS library support architecture, detection mechanisms, and platform-specific implementations. friTap supports a wide range of SSL/TLS libraries through a flexible multi-strategy hooking system that adapts to different platforms, library implementations, and code obfuscation techniques.

For detailed information about specific libraries, see:
- [OpenSSL and BoringSSL](#5.1) - Most widely used SSL/TLS libraries
- [Platform-Specific Libraries](#5.2) - Native platform implementations (Schannel, Conscrypt, SecureTransport)
- [Modern TLS Libraries](#5.3) - Rust, AWS, and specialized implementations
- [Cronet and Flutter](#5.4) - Mobile framework-specific handling

For platform-specific considerations, see [Platform Support](#4).

---

## Library Support Matrix

friTap's support varies by platform and library. The following table shows the current support status:

| Library | Linux | Windows | macOS | Android | iOS | Implementation Strategy |
|---------|-------|---------|-------|---------|-----|------------------------|
| **OpenSSL** | Full | R/W | Keys | Full | Keys | Symbol + Pattern |
| **BoringSSL** | Full | R/W | Keys | Full | Keys | Symbol + Callback |
| **NSS** | Full | R/W | TBI | Full | TBI | Symbol-based |
| **GnuTLS** | Full | R/W | TBI | Full | TBI | Symbol-based |
| **WolfSSL** | Full | R/W | TBI | Full | TBI | Symbol-based |
| **mbedTLS** | R/W | R/W | TBI | R/W | TBI | Symbol-based |
| **Schannel** | ✗ | Full | ✗ | ✗ | ✗ | LSASS hooking |
| **Conscrypt** | TBA | TBA | TBA | Full | TBA | Java + Native |
| **S2N-TLS** | Full | ✗ | TBA | Full | ✗ | Symbol-based |
| **Rustls** | Keys | TBI | TBI | Keys | TBI | Pattern-based |
| **Go TLS** | Full | Full | Full | Full | Full | Pattern-based |
| **Cronet** | Full | Full | Full | Full | Full | Pattern-based |
| **Flutter** | TBI | TBI | TBI | Full | Full | Pattern-based |

**Legend:**
- **Full** = Key extraction + plaintext traffic interception
- **R/W** = Read/Write hooks only (plaintext traffic without keys)
- **Keys** = Key extraction only (keylog)
- **TBI** = To Be Implemented
- **TBA** = To Be Analyzed
- **✗** = Not applicable/supported on platform

Sources: [docs/libraries/index.md:1-52]()

---

## Library Detection and Loading Architecture

### Overview

friTap uses a multi-stage detection and loading system implemented in the Frida agent that runs inside the target process. The system identifies loaded SSL/TLS libraries, matches them to appropriate hooking handlers, and installs hooks using the optimal strategy for each library.

### Library Loader Architecture

```mermaid
graph TB
    subgraph "Platform Agent Entry"
        PlatformLoader["Platform-specific agent<br/>(e.g., linux_agent.ts)"]
        ModuleList["Process.enumerateModules()"]
    end
    
    subgraph "Module Detection"
        SSLLoader["ssl_library_loader()<br/>shared_functions.ts"]
        ModuleMapping["module_library_mapping<br/>{regex: [handler, type]}"]
        RegexMatch["Pattern matching<br/>new RegExp(pattern).test(name)"]
    end
    
    subgraph "Library Handlers"
        OpenSSLHandler["OpenSSL_BoringSSL_*<br/>Platform-specific class"]
        NSSHandler["NSS_*<br/>Handler"]
        GnuTLSHandler["GnuTLS_*<br/>Handler"]
        SchannelHandler["Schannel_Windows<br/>LSASS hooking"]
        ConscryptHandler["Conscrypt_Android<br/>Java + Native"]
        PatternHandler["PatternBasedHooking<br/>Memory scanning"]
    end
    
    subgraph "Hooking Execution"
        SymbolHook["Symbol-based<br/>Module.getExportByName()"]
        PatternHook["Pattern-based<br/>Memory.scan()"]
        OffsetHook["Offset-based<br/>Base + offset"]
        ReadAddresses["readAddresses()<br/>Resolve function pointers"]
    end
    
    PlatformLoader --> ModuleList
    ModuleList --> SSLLoader
    SSLLoader --> ModuleMapping
    ModuleMapping --> RegexMatch
    
    RegexMatch --> OpenSSLHandler
    RegexMatch --> NSSHandler
    RegexMatch --> GnuTLSHandler
    RegexMatch --> SchannelHandler
    RegexMatch --> ConscryptHandler
    RegexMatch --> PatternHandler
    
    OpenSSLHandler --> ReadAddresses
    NSSHandler --> ReadAddresses
    GnuTLSHandler --> ReadAddresses
    
    ReadAddresses --> SymbolHook
    OpenSSLHandler --> PatternHook
    PatternHandler --> PatternHook
    SchannelHandler --> OffsetHook
    
    SymbolHook --> Execute["install_plaintext_read_hook()<br/>install_plaintext_write_hook()<br/>install_tls_keys_callback_hook()"]
    PatternHook --> Execute
    OffsetHook --> Execute
```

Sources: [agent/shared/shared_functions.ts:21-64]()

### Core Loader Function

The `ssl_library_loader()` function is the central dispatcher for library hooking:

```typescript
// agent/shared/shared_functions.ts:21-64
ssl_library_loader(
    plattform_name: string,                      // "Linux" | "Windows" | "Android" | "iOS" | "macOS"
    module_library_mapping: { [key: string]: Array<[any, ModuleHookingType, string?]> },
    moduleNames: Array<string>,                  // List of loaded module names
    plattform_os: string,
    is_base_hook: boolean                        // true = startup, false = dynamic load
)
```

**Execution Flow:**
1. Iterate through `module_library_mapping[platform_name]` patterns
2. For each module name, test against regex patterns
3. If match found, invoke associated hooking function
4. Optional path filter for module disambiguation

Sources: [agent/shared/shared_functions.ts:21-64]()

---

## Module Library Mapping

Each platform agent defines a `module_library_mapping` dictionary that maps library name patterns (regex) to hooking functions. This mapping drives the library detection system.

### Mapping Structure

```mermaid
graph LR
    subgraph "module_library_mapping Data Structure"
        Platform["Platform key<br/>'Linux' | 'Windows' | 'Android'"]
        ArrayEntry["Array of tuples:<br/>[regex, handler_func, path_filter?]"]
    end
    
    subgraph "Tuple Components"
        Regex["regex: RegExp pattern<br/>e.g., /libssl.*\.so/"]
        Handler["handler_func: Function<br/>e.g., boring_execute"]
        PathFilter["path_filter?: string<br/>Optional module path filter"]
    end
    
    subgraph "Handler Functions"
        BoringExec["boring_execute(moduleName, is_base_hook)"]
        NSSExec["nss_execute(moduleName, is_base_hook)"]
        GnuTLSExec["gnutls_execute(moduleName, is_base_hook)"]
        ConscryptExec["conscrypt_execute(moduleName, is_base_hook)"]
    end
    
    Platform --> ArrayEntry
    ArrayEntry --> Regex
    ArrayEntry --> Handler
    ArrayEntry --> PathFilter
    
    Handler --> BoringExec
    Handler --> NSSExec
    Handler --> GnuTLSExec
    Handler --> ConscryptExec
    
    BoringExec --> InstallHooks["Install hooks:<br/>read/write/keylog"]
    NSSExec --> InstallHooks
    GnuTLSExec --> InstallHooks
    ConscryptExec --> InstallHooks
```

Sources: [agent/shared/shared_functions.ts:21-64]()

### Example: Linux Module Mapping

Linux platforms use pattern matching to identify OpenSSL/BoringSSL variants, NSS, GnuTLS, and other libraries:

```
module_library_mapping["Linux"] = [
    [/libssl\.so.*/, boring_execute],                    // Standard OpenSSL
    [/libssl\..*/, boring_execute],                      // OpenSSL variants
    [/libboringssl\.so/, boring_execute],                // Explicit BoringSSL
    [/.*libssl.*\.so/, boring_execute],                  // Catch-all SSL
    [/.*libnspr.*\.so/, nss_execute],                    // NSS (via NSPR)
    [/.*libgnutls.*\.so/, gnutls_execute],               // GnuTLS
    [/.*libwolfssl.*\.so/, wolfssl_execute],             // WolfSSL
    [/_ssl.*\.so/, ssl_python_execute, "/lib/python"]    // Python SSL (with path filter)
]
```

The path filter in the last entry ensures Python's bundled OpenSSL is handled separately from system OpenSSL.

Sources: [agent/shared/shared_functions.ts:21-64]()

---

## Three Interception Points

friTap hooks SSL/TLS libraries at three critical points to capture both plaintext traffic and cryptographic key material:

### Interception Architecture

| Hook Type | Purpose | Functions Hooked | Data Captured |
|-----------|---------|-----------------|---------------|
| **Read Hooks** | Incoming traffic | `SSL_read`, `SSL_read_ex`, `PR_Read` | Plaintext received data |
| **Write Hooks** | Outgoing traffic | `SSL_write`, `SSL_write_ex`, `PR_Write` | Plaintext transmitted data |
| **Key Hooks** | TLS secrets | `SSL_CTX_set_keylog_callback`, `ssl_log_secret` | Master secrets, client/server randoms |

### OpenSSL/BoringSSL Hook Implementation

```mermaid
graph TB
    subgraph "OpenSSL_BoringSSL Base Class"
        Constructor["constructor(moduleName, socket_library,<br/>is_base_hook, library_method_mapping)"]
        ReadAddressesFunc["readAddresses()<br/>Resolve function pointers"]
        KeylogCallback["keylog_callback: NativeCallback<br/>Sends keylog messages"]
    end
    
    subgraph "Hook Installation Methods"
        InstallRead["install_plaintext_read_hook()<br/>Interceptor.attach(SSL_read)"]
        InstallWrite["install_plaintext_write_hook()<br/>Interceptor.attach(SSL_write)"]
        InstallKeylog["install_tls_keys_callback_hook()<br/>Interceptor.attach(SSL_new)"]
        InstallOpenSSLKey["install_openssl_key_extraction_hook()<br/>Pattern-based ssl_log_secret hook"]
    end
    
    subgraph "Runtime Execution"
        OnEnterRead["onEnter: Extract fd, socket info"]
        OnLeaveRead["onLeave: Capture plaintext buffer"]
        OnEnterWrite["onEnter: Capture plaintext buffer"]
        SendMessage["send(message, data)<br/>to Python host"]
    end
    
    subgraph "Helper Functions"
        GetFD["SSL_get_fd(ssl_ptr)<br/>Extract socket file descriptor"]
        GetSession["SSL_get_session(ssl_ptr)"]
        GetSessionID["getSslSessionId(ssl_ptr)<br/>Extract session identifier"]
        GetPortsAddr["getPortsAndAddresses(fd)<br/>src/dst IP:port via getsockname/getpeername"]
    end
    
    Constructor --> ReadAddressesFunc
    ReadAddressesFunc --> InstallRead
    ReadAddressesFunc --> InstallWrite
    ReadAddressesFunc --> InstallKeylog
    
    InstallRead --> OnEnterRead
    OnEnterRead --> GetFD
    GetFD --> GetPortsAddr
    OnEnterRead --> GetSessionID
    OnLeaveRead --> SendMessage
    
    InstallWrite --> OnEnterWrite
    OnEnterWrite --> GetFD
    GetFD --> GetPortsAddr
    OnEnterWrite --> GetSessionID
    OnEnterWrite --> SendMessage
    
    InstallKeylog --> KeylogCallback
    KeylogCallback --> SendMessage
```

Sources: [agent/ssl_lib/openssl_boringssl.ts:64-568]()

### Read Hook Implementation Details

The `install_plaintext_read_hook()` method intercepts `SSL_read` to capture incoming plaintext data:

**Function Signature:** `SSL_read(SSL *ssl, void *buf, int num)`

**Hook Behavior:**
1. **onEnter:** Extract file descriptor via `SSL_get_fd(ssl)`, obtain socket metadata via `getPortsAndAddresses(fd)`, extract session ID
2. **onLeave:** Read plaintext data from buffer using `buf.readByteArray(retval)`, send to Python host with metadata

Sources: [agent/ssl_lib/openssl_boringssl.ts:190-258]()

### Write Hook Implementation Details

The `install_plaintext_write_hook()` method intercepts `SSL_write` to capture outgoing plaintext data:

**Function Signature:** `SSL_write(SSL *ssl, const void *buf, int num)`

**Hook Behavior:**
1. **onEnter:** Extract file descriptor, obtain socket metadata, extract session ID, capture plaintext data from buffer before encryption, send immediately

Sources: [agent/ssl_lib/openssl_boringssl.ts:262-330]()

### Key Extraction via Callback

The `install_tls_keys_callback_hook()` method injects a keylog callback to capture TLS master secrets:

**Mechanism:**
1. Intercept `SSL_new(SSL_CTX *ctx)` to capture new SSL object creation
2. Call `SSL_CTX_set_keylog_callback(ctx, keylog_callback)` to install custom callback
3. Custom callback invoked by OpenSSL/BoringSSL during key derivation
4. Callback reads keylog line (format: `CLIENT_RANDOM <random> <secret>`) and sends to Python host

**Alternative Hook:** For applications that set their own keylog callback, friTap also intercepts `SSL_CTX_set_keylog_callback()` and attaches to the application's callback.

Sources: [agent/ssl_lib/openssl_boringssl.ts:332-343](), [agent/android/openssl_boringssl_android.ts:12-66]()

---

## Address Resolution Strategies

friTap uses multiple strategies to resolve function addresses, adapting to different binary configurations:

### Resolution Hierarchy

```mermaid
graph TD
    Start["Function address resolution"]
    
    CheckOffsets{"Manual offsets<br/>provided?"}
    LoadOffsets["Load from offsets.json<br/>Base address + offset"]
    
    CheckSymbols{"Symbols<br/>available?"}
    SymbolResolve["Module.getExportByName()<br/>Symbol-based resolution"]
    
    CheckPatterns{"Patterns<br/>provided?"}
    PatternResolve["Memory.scan()<br/>Pattern-based scanning"]
    
    Fallback["Use default patterns<br/>or fail gracefully"]
    
    Execute["Install hooks using<br/>resolved addresses"]
    
    Start --> CheckOffsets
    CheckOffsets -->|Yes| LoadOffsets
    CheckOffsets -->|No| CheckSymbols
    
    LoadOffsets --> Execute
    
    CheckSymbols -->|Yes| SymbolResolve
    CheckSymbols -->|No| CheckPatterns
    
    SymbolResolve --> Execute
    
    CheckPatterns -->|Yes| PatternResolve
    CheckPatterns -->|No| Fallback
    
    PatternResolve --> Execute
    Fallback --> Execute
```

### Symbol-Based Resolution

The primary address resolution method uses `readAddresses()` to look up exported symbols:

```typescript
// agent/shared/shared_functions.ts:132-176
readAddresses(moduleName: string, library_method_mapping: { [key: string]: Array<string> }):
    { [library_name: string]: { [functionName: string]: NativePointer } }
```

**Process:**
1. Use `ApiResolver("module")` to query module exports
2. For each function in mapping, execute query: `"exports:" + library_name + "!" + method`
3. Handle multiple matches by selecting exact name match
4. Return dictionary of `{functionName: NativePointer}`

**Example Query:** `"exports:*libssl.so*!SSL_read"` resolves to the address of `SSL_read` in any module matching `libssl.so`.

Sources: [agent/shared/shared_functions.ts:132-176]()

### Offset-Based Resolution

When symbols are stripped or unavailable, friTap can use manual offset configuration:

```typescript
// Check if offsets are provided
if (offsets != "{OFFSETS}" && offsets.openssl != null) {
    const libraryBaseAddress = getBaseAddress(moduleName)
    for (const method of Object.keys(offsets.openssl)) {
        this.addresses[this.moduleName][method] = 
            offsets.openssl[method].absolute ? 
                ptr(offsets.openssl[method].address) : 
                libraryBaseAddress.add(ptr(offsets.openssl[method].address));
    }
}
```

**Offset Configuration Format:**
```json
{
  "openssl": {
    "SSL_read": {
      "address": "0x12340",
      "absolute": false
    },
    "SSL_write": {
      "address": "0x12450",
      "absolute": false
    }
  }
}
```

Sources: [agent/ssl_lib/openssl_boringssl.ts:136-160]()

### Pattern-Based Resolution

For stripped binaries, friTap uses byte pattern scanning to locate functions. See [Pattern-Based Hooking](#6.1) for detailed documentation.

Sources: [agent/linux/openssl_boringssl_linux.ts:95-120]()

---

## Platform-Specific Implementations

friTap provides platform-specific subclasses of the base `OpenSSL_BoringSSL` class to handle platform differences:

### Class Hierarchy

| Base Class | Platform Subclasses | Key Differences |
|------------|---------------------|-----------------|
| `OpenSSL_BoringSSL` | `OpenSSL_BoringSSL_Linux` | Pattern-based `ssl_log_secret` hooking |
| | `OpenSSL_BoringSSL_Windows` | No keylog callback support (R/W only) |
| | `OpenSSL_BoringSSL_Android` | Conscrypt support, additional Java hooks |
| | `OpenSSL_BoringSSL_iOS` | Keylog only via offset-based callback injection |
| | `OpenSSL_BoringSSL_MacOS` | Keylog only via offset-based callback injection |
| | `OpenSSL_From_Python_*` | Specialized handling for Python's `_ssl` module |

### Linux Implementation

**File:** [agent/linux/openssl_boringssl_linux.ts:1-265]()

**Key Features:**
- Full plaintext traffic interception (R/W)
- Pattern-based `ssl_log_secret` hooking for OpenSSL key extraction
- Support for `SSL_read_ex` / `SSL_write_ex` (OpenSSL 1.1.1+)
- Default byte patterns for x64, x86, arm64, arm architectures

**Unique Method:** `install_openssl_key_extraction_hook()` uses `PatternBasedHooking` class to locate and hook the internal `ssl_log_secret()` function.

Sources: [agent/linux/openssl_boringssl_linux.ts:8-135]()

### Windows Implementation

**File:** [agent/windows/openssl_boringssl_windows.ts:1-156]()

**Key Features:**
- Plaintext traffic interception (R/W)
- **No keylog callback support** - `SSL_CTX_set_keylog_callback` not exported by default on Windows OpenSSL builds
- For native Windows TLS, see Schannel/LSASS hooking in [Platform-Specific Libraries](#5.2)

**Limitation:** Windows OpenSSL builds often don't export `SSL_CTX_set_keylog_callback`, limiting friTap to traffic capture without key extraction.

Sources: [agent/windows/openssl_boringssl_windows.ts:6-143]()

### Android Implementation

**File:** [agent/android/openssl_boringssl_android.ts:1-121]()

**Key Features:**
- Full support (keys + traffic)
- Standard keylog callback installation via `SSL_new` and `SSL_CTX_new`
- Separate `install_conscrypt_tls_keys_callback_hook()` for Conscrypt-specific handling
- Hooks application-provided keylog callbacks for compatibility

**Execution Methods:**
- `execute_hooks()` - Full OpenSSL/BoringSSL support
- `execute_conscrypt_hooks()` - Conscrypt-only keylog extraction

Sources: [agent/android/openssl_boringssl_android.ts:6-121]()

### iOS/macOS Implementation

**Files:** 
- [agent/ios/openssl_boringssl_ios.ts:1-84]()
- [agent/macos/openssl_boringssl_macos.ts:1-194]()

**Key Features:**
- **Keylog extraction only** - No plaintext traffic interception
- Offset-based keylog callback injection using `SSL_CTX_set_info_callback` hook
- Dynamic offset calculation based on `kCFCoreFoundationVersionNumber`
- Separate `OpenSSL_From_Python_*` classes for Python applications

**Limitation:** Cannot extract socket file descriptors from SSL objects on Darwin platforms, preventing traffic interception.

**Callback Offset Table (iOS/macOS):**

| Foundation Version | iOS Version | Callback Offset |
|-------------------|-------------|-----------------|
| < 1751.108 | < 14 | 0x2A8 |
| 1751.108 - 1854 | 14.x | 0x2B8 |
| 1854 - 1946.102 | 15.x | 0x2F8 |
| 1946.102 - 1979.1 | 16.x | 0x300 |
| > 1979.1 | 17.x | 0x308 (iOS), 0x2F8 (macOS) |

Sources: [agent/ios/openssl_boringssl_ios.ts:9-69](), [agent/macos/openssl_boringssl_macos.ts:9-167]()

---

## Socket Metadata Extraction

friTap extracts socket connection information to correlate TLS traffic with network endpoints. This metadata is critical for PCAP reconstruction and traffic analysis.

### Socket Information Flow

```mermaid
graph LR
    subgraph "SSL Object"
        SSLPtr["SSL *ssl pointer"]
        GetFD["SSL_get_fd(ssl)<br/>Returns file descriptor"]
    end
    
    subgraph "Socket Library Functions"
        GetPeerName["getpeername(fd, addr, addrlen)<br/>Remote endpoint"]
        GetSockName["getsockname(fd, addr, addrlen)<br/>Local endpoint"]
        Ntohs["ntohs(port)<br/>Network to host byte order"]
        Ntohl["ntohl(addr)<br/>Network to host byte order"]
    end
    
    subgraph "Extracted Metadata"
        SrcAddr["src_addr: IP address"]
        SrcPort["src_port: Port number"]
        DstAddr["dst_addr: IP address"]
        DstPort["dst_port: Port number"]
        Family["ss_family: AF_INET | AF_INET6"]
    end
    
    subgraph "Message Structure"
        Message["message = {<br/>  src_addr, src_port,<br/>  dst_addr, dst_port,<br/>  ss_family,<br/>  ssl_session_id,<br/>  function: 'SSL_read' | 'SSL_write',<br/>  contentType: 'datalog'<br/>}"]
    end
    
    SSLPtr --> GetFD
    GetFD --> GetPeerName
    GetFD --> GetSockName
    
    GetPeerName --> Ntohs
    GetPeerName --> Ntohl
    GetSockName --> Ntohs
    GetSockName --> Ntohl
    
    Ntohs --> SrcPort
    Ntohs --> DstPort
    Ntohl --> SrcAddr
    Ntohl --> DstAddr
    GetPeerName --> Family
    
    SrcAddr --> Message
    SrcPort --> Message
    DstAddr --> Message
    DstPort --> Message
    Family --> Message
```

### getPortsAndAddresses Function

The core socket metadata extraction function:

```typescript
// agent/shared/shared_functions.ts:260-335
getPortsAndAddresses(
    sockfd: number,
    isRead: boolean,
    methodAddresses: { [key: string]: NativePointer },
    enable_default_fd: boolean
): { [key: string]: string | number }
```

**Process:**
1. Check if `sockfd` is in `unwantedFDs` set (non-IP sockets)
2. Call `getsockname()` for local endpoint
3. Call `getpeername()` for remote endpoint
4. Parse `sockaddr` structure based on address family (AF_INET or AF_INET6)
5. Convert network byte order to host byte order
6. Handle IPv6-mapped IPv4 addresses
7. Return metadata dictionary or null for unsupported address families

**Default Socket Fallback:** When `enable_default_fd` is true and socket extraction fails, friTap uses dummy values (`127.0.0.1:1234` ↔ `127.0.0.1:2345`) to maintain functionality.

Sources: [agent/shared/shared_functions.ts:260-335]()

---

## Library Method Mapping

Each platform-specific `OpenSSL_BoringSSL` subclass defines a `library_method_mapping` that specifies which functions to resolve from which modules:

### Linux Example

```typescript
// agent/ssl_lib/openssl_boringssl.ts:84-95
library_method_mapping[`*${moduleName}*`] = [
    "SSL_read", "SSL_write",              // Traffic interception
    "SSL_get_fd",                         // Socket extraction
    "SSL_get_session", "SSL_SESSION_get_id",  // Session tracking
    "SSL_new",                            // Context creation hook
    "SSL_CTX_set_keylog_callback"        // Keylog installation
]
library_method_mapping[`*${socket_library}*`] = [
    "getpeername", "getsockname",         // Socket metadata
    "ntohs", "ntohl"                      // Byte order conversion
]
```

**Extended Functions (OpenSSL 1.1.1+):**
- `SSL_read_ex` / `SSL_write_ex` - Added if symbol available
- `SSL_CTX_new` - Added if symbol available

Sources: [agent/ssl_lib/openssl_boringssl.ts:84-122]()

### iOS/macOS Example (Limited)

```typescript
// agent/ios/openssl_boringssl_ios.ts:46-50
library_method_mapping[`*${moduleName}*`] = [
    "SSL_CTX_set_info_callback"  // Only callback hooking for keylog
]
// No socket library functions - traffic interception not supported
```

Sources: [agent/ios/openssl_boringssl_ios.ts:44-54]()

---

## Session Tracking

friTap extracts SSL session IDs to correlate multiple connections that reuse the same TLS session:

### Session ID Extraction

The `getSslSessionId()` method extracts the session identifier:

```typescript
// agent/ssl_lib/openssl_boringssl.ts:541-564
getSslSessionId(ssl: NativePointer): string
```

**Process:**
1. Call `SSL_get_session(ssl)` to obtain `SSL_SESSION*` pointer
2. Call `SSL_SESSION_get_id(session, &len)` to obtain session ID buffer and length
3. Read bytes from buffer and convert to hexadecimal string
4. Return session ID as uppercase hex string (e.g., `"59FD71B7B90202F359D89E66AE4E61247954E28431F6C6AC46625D472FF76336"`)

**Fallback:** When `enable_default_fd` is true and session is null, returns dummy session ID.

Sources: [agent/ssl_lib/openssl_boringssl.ts:541-564]()

---

## Dynamic Library Loading Hooks

friTap intercepts dynamic library loading functions to detect SSL/TLS libraries loaded at runtime:

### Loader Function Hooks

| Platform | Function Hooked | Module |
|----------|----------------|--------|
| Linux | `dlopen` | `libdl*.so` |
| Windows | `LoadLibraryExW` | `KERNELBASE.dll` |
| Android | `android_dlopen_ext` | `libdl.so` |
| macOS/iOS | `dlopen` | `libSystem.B.dylib` |

When a new module is loaded, friTap re-runs the library detection logic to hook newly available SSL/TLS libraries.

### Two-Phase Hooking

**Phase 1: Base Hooks (`is_base_hook = true`)**
- Run at agent initialization
- Enumerate all currently loaded modules
- Install hooks on detected libraries
- Store resolved addresses in `globalThis.init_addresses`

**Phase 2: Dynamic Hooks (`is_base_hook = false`)**
- Triggered by loader function interception
- Re-run library detection on newly loaded modules
- Use stored addresses from Phase 1 as fallback if resolution fails

Sources: [agent/shared/shared_functions.ts:21-64]()

---

## Key Extraction Mechanisms

friTap uses different mechanisms for key extraction depending on the library and platform:

### Keylog Callback (Preferred)

**Supported:** OpenSSL, BoringSSL, modern libraries with callback support

**Mechanism:**
1. Hook `SSL_new()` or `SSL_CTX_new()` to intercept SSL context creation
2. Inject custom keylog callback via `SSL_CTX_set_keylog_callback(ctx, callback)`
3. Callback invoked during TLS handshake with keylog line
4. Parse and send keylog message to Python host

**Message Format:**
```
CLIENT_RANDOM <64-char-hex-random> <64/96-char-hex-secret>
```

Sources: [agent/android/openssl_boringssl_android.ts:12-66]()

### Pattern-Based ssl_log_secret Hooking

**Supported:** OpenSSL on Linux

**Mechanism:**
1. Use byte pattern scanning to locate internal `ssl_log_secret()` function
2. Hook function with `Interceptor.attach()`
3. Extract parameters: `label`, `ssl` (for client_random), `secret`, `secret_len`
4. Manually construct keylog line from parameters
5. Send keylog message

**Pattern Architecture:** See `install_openssl_key_extraction_hook()` in [agent/linux/openssl_boringssl_linux.ts:95-120]()

Sources: [agent/linux/openssl_boringssl_linux.ts:95-120]()

### Offset-Based Callback Injection

**Supported:** BoringSSL on iOS/macOS

**Mechanism:**
1. Hook `SSL_CTX_set_info_callback()` (exported function)
2. Calculate callback structure offset based on OS version
3. Write custom keylog callback pointer directly to SSL_CTX memory at calculated offset
4. Callback invoked during handshake

**Limitation:** Requires hardcoded offsets that change between iOS/macOS versions.

Sources: [agent/ios/openssl_boringssl_ios.ts:9-41](), [agent/macos/openssl_boringssl_macos.ts:9-42]()

### Manual Key Dumping

**Supported:** OpenSSL on Linux (via pattern hooking)

**Mechanism:**
1. Hook `ssl_log_secret(ssl, label, secret, secret_len)` directly
2. Read client_random from `ssl` structure at known offset (0x160 or 0x140)
3. Read secret bytes from `secret` buffer
4. Construct keylog line: `<label> <client_random_hex> <secret_hex>`

**Implementation:** See `dump_keys_openssl()` in [agent/ssl_lib/openssl_boringssl.ts:345-441]()

Sources: [agent/ssl_lib/openssl_boringssl.ts:345-441]()

---

## Message Passing to Python Host

All intercepted data and keys are sent to the Python host process via Frida's message passing system:

### Message Types

| contentType | Fields | Purpose |
|-------------|--------|---------|
| `"datalog"` | `src_addr`, `src_port`, `dst_addr`, `dst_port`, `ss_family`, `ssl_session_id`, `function` | Plaintext traffic data |
| `"keylog"` | `keylog` (string) | TLS key material in NSS Key Log format |

### Datalog Message Structure

```javascript
{
  "contentType": "datalog",
  "src_addr": "192.168.1.100",  // or hex string for IPv6
  "src_port": 54321,
  "dst_addr": "93.184.216.34",
  "dst_port": 443,
  "ss_family": "AF_INET",
  "ssl_session_id": "59FD71B7B90202F359D89E66AE4E61247954E28431F6C6AC46625D472FF76336",
  "function": "SSL_write"
}
// Followed by binary data as second argument to send()
```

### Keylog Message Structure

```javascript
{
  "contentType": "keylog",
  "keylog": "CLIENT_RANDOM 5AF1... 3D9E..."
}
```

The Python host's `on_fritap_message()` handler routes messages to appropriate processors (PCAP writer, keylog writer, JSON writer).

Sources: [agent/ssl_lib/openssl_boringssl.ts:110-116](), [agent/ssl_lib/openssl_boringssl.ts:247-252]()

---

## Module Exclusion and Filtering

friTap provides mechanisms to exclude specific modules from hooking:

### Path Filtering

Optional third parameter in `module_library_mapping` entries filters modules by path:

```typescript
[/_ssl.*\.so/, ssl_python_execute, "/lib/python"]  // Only hook if path contains "/lib/python"
```

**Use Case:** Distinguish between system OpenSSL and Python's bundled OpenSSL which requires different handling.

Sources: [agent/shared/shared_functions.ts:32-37]()

### Export Count Filtering

The `checkNumberOfExports()` function prevents hooking modules with too few exports (likely not real SSL libraries):

```typescript
// agent/shared/shared_functions.ts:89-108
checkNumberOfExports(moduleName: string): number
```

**Threshold:** Modules with ≤2 exports are typically skipped to avoid false positives.

Sources: [agent/shared/shared_functions.ts:89-108]()

---

## Next Steps

For detailed information about specific library implementations:

- **[OpenSSL and BoringSSL](#5.1)** - Deep dive into OpenSSL/BoringSSL architecture, callback mechanisms, pattern-based hooking
- **[Platform-Specific Libraries](#5.2)** - Schannel/LSASS hooking, Conscrypt Java/Native bridge, SecureTransport limitations
- **[Modern TLS Libraries](#5.3)** - Rustls, S2N-TLS, Go TLS, NSS, GnuTLS, WolfSSL implementations
- **[Cronet and Flutter](#5.4)** - Pattern-based hooking for statically-linked BoringSSL in mobile frameworks

For understanding hooking strategies:

- **[Hooking Strategies](#3.4)** - Symbol-based, pattern-based, and offset-based address resolution
- **[Pattern-Based Hooking](#6.1)** - BoringSecretHunter, pattern generation, memory scanning techniques

For platform-specific considerations:

- **[Linux Platform](#4.1)** - Linux-specific library handling
- **[Windows Platform](#4.2)** - Schannel/LSASS architecture, Windows-specific challenges
- **[Android Platform](#4.3)** - Android SSL ecosystem, Conscrypt, Java hooks
- **[iOS Platform](#4.4)** - iOS limitations, keylog-only support
- **[macOS Platform](#4.4)** - macOS limitations, Python OpenSSL support

---

