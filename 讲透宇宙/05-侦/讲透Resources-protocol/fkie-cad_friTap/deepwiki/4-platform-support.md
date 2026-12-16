<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 4 Platform Support · fetched 2026-11-16 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ios/ios_agent.ts](agent/ios/ios_agent.ts)
- [agent/linux/linux_agent.ts](agent/linux/linux_agent.ts)
- [agent/macos/macos_agent.ts](agent/macos/macos_agent.ts)
- [agent/windows/windows_agent.ts](agent/windows/windows_agent.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



## Purpose and Scope

This page provides an overview of friTap's platform-specific implementations and the mechanisms used to detect, load, and hook SSL/TLS libraries across different operating systems. It explains the high-level architecture that enables friTap to function on Linux, Windows, macOS, Android, and iOS platforms.

For detailed platform-specific setup, usage patterns, and troubleshooting, see the individual platform guides:
- [Linux Platform](#4.1) - Full support with comprehensive library coverage
- [Windows Platform](#4.2) - Full support including Schannel via LSASS hooking
- [Android Platform](#4.3) - Full support for mobile app analysis
- [iOS and macOS Platforms](#4.4) - Limited to TLS key extraction (keylog only)

For information about specific SSL/TLS library implementations, see [SSL/TLS Library Support](#5).

## Platform Architecture Overview

friTap uses a platform detection and loading system to dynamically initialize the appropriate platform-specific agent code when running inside a target process. The architecture consists of three key components:

1. **Platform Detection** - Identifies the operating system and framework environment
2. **Platform Agent Loading** - Loads platform-specific hooking logic
3. **Dynamic Loader Interception** - Hooks native library loaders to catch SSL/TLS libraries loaded at runtime

### Platform Detection and Loading Flow

```mermaid
flowchart TD
    Entry["Agent Entry Point<br/>agent/ssl_log.ts"]
    Detection["getDetailedPlatformInfo()<br/>Detect OS and frameworks"]
    
    IsWindows{"Process.platform<br/>== 'windows'?"}
    IsLinux{"Process.platform<br/>== 'linux'?"}
    IsDarwin{"Process.platform<br/>== 'darwin'?"}
    
    AndroidCheck{"ObjC.available &&<br/>Java.available?"}
    iOSCheck{"ObjC.available &&<br/>UIKit framework?"}
    macOSCheck{"ObjC.available &&<br/>AppKit framework?"}
    WineCheck{"Wine detected?"}
    
    LoadWindows["load_windows_hooking_agent()<br/>agent/windows/windows_agent.ts"]
    LoadLinux["load_linux_hooking_agent()<br/>agent/linux/linux_agent.ts"]
    LoadAndroid["load_android_hooking_agent()<br/>agent/android/android_agent.ts"]
    LoadiOS["load_ios_hooking_agent()<br/>agent/ios/ios_agent.ts"]
    LoadMacOS["load_macos_hooking_agent()<br/>agent/macos/macos_agent.ts"]
    LoadWine["load_wine_hooking_agent()<br/>agent/wine/wine_agent.ts"]
    
    Entry --> Detection
    Detection --> IsWindows
    Detection --> IsLinux
    Detection --> IsDarwin
    
    IsWindows -->|Yes| WineCheck
    WineCheck -->|Yes| LoadWine
    WineCheck -->|No| LoadWindows
    
    IsLinux -->|Yes| AndroidCheck
    AndroidCheck -->|Yes| LoadAndroid
    AndroidCheck -->|No| LoadLinux
    
    IsDarwin -->|Yes| iOSCheck
    iOSCheck -->|Yes| LoadiOS
    iOSCheck -->|No| macOSCheck
    macOSCheck -->|Yes| LoadMacOS
    macOSCheck -->|No| LoadiOS
```

**Sources:** [agent/ssl_log.ts](), [agent/linux/linux_agent.ts:85-104](), [agent/windows/windows_agent.ts:79-94](), [agent/macos/macos_agent.ts:80-90](), [agent/ios/ios_agent.ts:65-73]()

## Platform Detection System

Platform detection in friTap uses a combination of Frida's `Process.platform` property and framework-specific checks to determine the exact execution environment.

| Detection Method | Platforms | Code Reference |
|-----------------|-----------|----------------|
| `Process.platform == 'windows'` | Windows, Wine | [agent/ssl_log.ts]() |
| `Process.platform == 'linux'` | Linux, Android | [agent/ssl_log.ts]() |
| `Process.platform == 'darwin'` | macOS, iOS | [agent/ssl_log.ts]() |
| `Java.available && ObjC.available` | Android | [agent/ssl_log.ts]() |
| `ObjC.available && UIKit` | iOS | [agent/ssl_log.ts]() |
| `ObjC.available && AppKit` | macOS | [agent/ssl_log.ts]() |
| Wine-specific module patterns | Wine on Linux | [agent/ssl_log.ts]() |

The detection system accounts for edge cases such as Android (which reports as Linux but has Java runtime) and Wine (which emulates Windows on Linux). Framework availability checks using Frida's `Java.available` and `ObjC.available` properties enable distinguishing between similar platforms.

**Sources:** [agent/ssl_log.ts](), [agent/android/android_agent.ts]()

## Platform Agent Loaders

Each platform implements a loader function that initializes platform-specific hooking logic. These loaders configure the `module_library_mapping` data structure with regex patterns matching SSL/TLS library names and their corresponding hooking functions.

### Platform Loader Functions

```mermaid
graph TB
    subgraph "Platform Loaders"
        LinuxLoader["load_linux_hooking_agent()<br/>agent/linux/linux_agent.ts:85"]
        WindowsLoader["load_windows_hooking_agent()<br/>agent/windows/windows_agent.ts:79"]
        MacOSLoader["load_macos_hooking_agent()<br/>agent/macos/macos_agent.ts:80"]
        iOSLoader["load_ios_hooking_agent()<br/>agent/ios/ios_agent.ts:65"]
        AndroidLoader["load_android_hooking_agent()<br/>agent/android/android_agent.ts"]
        WineLoader["load_wine_hooking_agent()<br/>agent/wine/wine_agent.ts"]
    end
    
    subgraph "Initialization Tasks"
        MapLibs["Configure module_library_mapping<br/>Map regex patterns to hook functions"]
        StaticHook["hook_*_SSL_Libs()<br/>Hook already-loaded SSL libraries"]
        DynHook["hook_*_Dynamic_Loader()<br/>Hook dlopen/LoadLibrary for future loads"]
    end
    
    LinuxLoader --> MapLibs
    WindowsLoader --> MapLibs
    MacOSLoader --> MapLibs
    iOSLoader --> MapLibs
    AndroidLoader --> MapLibs
    WineLoader --> MapLibs
    
    MapLibs --> StaticHook
    MapLibs --> DynHook
```

**Sources:** [agent/linux/linux_agent.ts:85-104](), [agent/windows/windows_agent.ts:79-94](), [agent/macos/macos_agent.ts:80-90](), [agent/ios/ios_agent.ts:65-73]()

### Module Library Mapping Structure

Each platform loader populates the `module_library_mapping` dictionary with entries that map library name patterns to hooking functions:

```typescript
module_library_mapping[plattform_name] = [
    [/regex_pattern/, invokeHookingFunction(hook_function)],
    [/regex_pattern/, invokeHookingFunction(hook_function), "optional_path_filter"],
    // ...
]
```

This structure enables:
- **Pattern-based library detection** using regular expressions
- **Lazy loading** of hooking logic via `invokeHookingFunction` wrapper
- **Path filtering** (third array element) to distinguish between libraries with similar names

**Sources:** [agent/linux/linux_agent.ts:86-100](), [agent/windows/windows_agent.ts:80-90](), [agent/macos/macos_agent.ts:81-86](), [agent/ios/ios_agent.ts:66-69](), [agent/shared/shared_structures.ts]()

## Platform-Specific Implementations

Each platform has unique architectural characteristics that require specialized implementation approaches.

### Platform Comparison Matrix

| Platform | Full Support | Key Extraction | Dynamic Loader | Socket Library | Special Features |
|----------|-------------|----------------|----------------|----------------|------------------|
| **Linux** | ✓ | ✓ | `dlopen` in `libdl*.so` | `libc` | Most comprehensive library support |
| **Windows** | ✓ | ✓ | `LoadLibraryExW` in `KERNELBASE.dll` | `WS2_32.dll` | Dual hooking: target app + LSASS |
| **macOS** | ✗ | ✓ | `dlopen` in `libSystem.B.dylib` | `libSystem.B.dylib` | BoringSSL and Python OpenSSL only |
| **Android** | ✓ | ✓ | `android_dlopen_ext` | `libc` | Java + Native dual-layer hooking |
| **iOS** | ✗ | ✓ | `dlopen` in `libSystem.B.dylib` | `libSystem.B.dylib` | BoringSSL and Flutter only |
| **Wine** | ✓ | ✓ | Hybrid DLL/SO | `libc` + `WS2_32.dll` | Experimental Windows-on-Linux |

**Legend:**
- ✓ = Supported
- ✗ = Not implemented

**Sources:** [docs/platforms/index.md:40-50](), [agent/linux/linux_agent.ts:18](), [agent/windows/windows_agent.ts:18](), [agent/macos/macos_agent.ts:12](), [agent/ios/ios_agent.ts:12]()

### Linux Platform

Linux provides the most comprehensive support with full read/write hooking and key extraction for the widest range of SSL/TLS libraries.

**Key characteristics:**
- **Socket library:** `libc` (for `getpeername`, `getsockname`, `socket` functions)
- **Dynamic loader:** `dlopen` in `libdl*.so` or similar libraries
- **Library detection:** Pattern matching on `.so` files

**Supported libraries:** OpenSSL, BoringSSL, GnuTLS, NSS, WolfSSL, mbedTLS, S2N-TLS, MatrixSSL, Rustls, Cronet, Go TLS

**Sources:** [agent/linux/linux_agent.ts:1-104](), [docs/platforms/linux.md]()

### Windows Platform

Windows has a unique architecture due to the Schannel SSL/TLS provider using LSASS (Local Security Authority Subsystem Service) for key isolation.

**Key characteristics:**
- **Socket library:** `WS2_32.dll` (Windows Sockets 2 API)
- **Dynamic loader:** `LoadLibraryExW` in `KERNELBASE.dll`
- **Dual-hooking strategy:** Hooks both target application and `lsass.exe` process
- **LSASS hooking:** Required for native Windows applications using Schannel/SSPI

**Supported libraries:** Schannel (via LSASS), OpenSSL, BoringSSL, NSS, GnuTLS, WolfSSL, mbedTLS, Cronet

**Special functions:**
- `load_windows_hooking_agent()` - Standard application hooks
- `load_windows_lsass_agent()` - LSASS-specific hooks for `ncrypt.dll` and `sspicli.dll`

**Sources:** [agent/windows/windows_agent.ts:1-106](), [docs/platforms/windows.md:155-286]()

### macOS Platform

macOS support is limited to TLS key extraction (keylog) due to lack of support for Apple's native SecureTransport and Network.framework APIs.

**Key characteristics:**
- **Socket library:** `libSystem.B.dylib`
- **Dynamic loader:** `dlopen` in `libSystem.B.dylib`
- **Limitation:** No plaintext traffic interception, only keylog extraction
- **Supported apps:** BoringSSL-based (Chrome, Chromium derivatives) and Python OpenSSL

**Supported libraries:** BoringSSL (keylog only), Python OpenSSL (keylog only), Cronet (experimental)

**Sources:** [agent/macos/macos_agent.ts:1-90](), [docs/platforms/macos.md:1-659]()

### iOS Platform

iOS support mirrors macOS limitations with additional mobile-specific considerations.

**Key characteristics:**
- **Socket library:** `libSystem.B.dylib`
- **Dynamic loader:** `dlopen` in `libSystem.B.dylib`
- **Requirement:** Jailbroken device with frida-server
- **Limitation:** No plaintext traffic interception, only keylog extraction
- **Supported apps:** BoringSSL-based, Flutter, Cronet

**Supported libraries:** BoringSSL (keylog only), Flutter (keylog only), Cronet (experimental)

**Sources:** [agent/ios/ios_agent.ts:1-73](), [docs/platforms/ios.md:1-550]()

### Android Platform

Android has the most complex architecture due to its dual Java and native execution layers.

**Key characteristics:**
- **Socket library:** `libc` (native layer)
- **Dynamic loader:** `android_dlopen_ext` and standard `dlopen`
- **Dual-layer hooking:** Both Java SSL APIs and native SSL libraries
- **Special handling:** Conscrypt (Android's Java SSL provider), OkHttp, Flutter

**Supported libraries:** BoringSSL, Conscrypt, OpenSSL, GnuTLS, WolfSSL, S2N-TLS, Flutter, Cronet, Go TLS

**Sources:** [agent/android/android_agent.ts](), [docs/platforms/android.md]()

## Dynamic Loader Hooking Strategy

All platforms implement a dual-phase hooking strategy:

1. **Static Phase** - Enumerate and hook SSL/TLS libraries already loaded when friTap attaches
2. **Dynamic Phase** - Hook the platform's dynamic loader to intercept libraries loaded after friTap attachment

### Dynamic Loader Functions by Platform

```mermaid
graph LR
    subgraph "Linux"
        LinuxApp["Application"]
        LinuxDL["dlopen()<br/>in libdl*.so"]
        LinuxSSL["SSL Library<br/>.so files"]
        
        LinuxApp -->|"dlopen('libssl.so')"| LinuxDL
        LinuxDL -->|"returns handle"| LinuxSSL
    end
    
    subgraph "Windows"
        WinApp["Application"]
        WinDL["LoadLibraryExW()<br/>in KERNELBASE.dll"]
        WinSSL["SSL Library<br/>.dll files"]
        
        WinApp -->|"LoadLibraryExW(L'libssl.dll')"| WinDL
        WinDL -->|"returns handle"| WinSSL
    end
    
    subgraph "macOS/iOS"
        DarwinApp["Application"]
        DarwinDL["dlopen()<br/>in libSystem.B.dylib"]
        DarwinSSL["SSL Library<br/>.dylib files"]
        
        DarwinApp -->|"dlopen('libssl.dylib')"| DarwinDL
        DarwinDL -->|"returns handle"| DarwinSSL
    end
    
    subgraph "Android"
        AndroidApp["Application"]
        AndroidDL["android_dlopen_ext()<br/>Bionic linker"]
        AndroidSSL["SSL Library<br/>.so files"]
        
        AndroidApp -->|"dlopen_ext('libssl.so')"| AndroidDL
        AndroidDL -->|"returns handle"| AndroidSSL
    end
```

**Sources:** [agent/linux/linux_agent.ts:20-78](), [agent/windows/windows_agent.ts:20-73](), [agent/macos/macos_agent.ts:15-71](), [agent/ios/ios_agent.ts:15-56]()

### Dynamic Loader Hook Implementation

Each platform's dynamic loader hook follows this pattern:

1. **Attach interceptor** to the dynamic loader function
2. **In `onEnter`** - Capture the library path being loaded
3. **In `onLeave`** - Check if the loaded library matches any SSL/TLS patterns
4. **Execute hooks** - If matched, invoke the corresponding hooking function

Example from Linux:

```
Interceptor.attach(Process.getModuleByName(libdl).getExportByName(dlopen), {
    onEnter: function (args) {
        this.moduleName = args[0].readCString()  // Library path
    },
    onLeave: function (retval: any) {
        // Check against module_library_mapping patterns
        // If matched, execute hooking function
    }
})
```

**Sources:** [agent/linux/linux_agent.ts:30-71](), [agent/windows/windows_agent.ts:29-67](), [agent/macos/macos_agent.ts:25-64](), [agent/ios/ios_agent.ts:25-49]()

## SSL/TLS Library Support by Platform

The following matrix shows which SSL/TLS libraries are supported on each platform. For detailed information about each library's implementation, see [SSL/TLS Library Support](#5).

| Library | Linux | Windows | macOS | Android | iOS |
|---------|-------|---------|-------|---------|-----|
| **OpenSSL** | Full | R/W | Keys | Full | Keys |
| **BoringSSL** | Full | R/W | Keys | Full | Keys |
| **NSS** | Full | R/W | - | Full | - |
| **GnuTLS** | R/W | R/W | - | Full | - |
| **WolfSSL** | R/W | R/W | - | Full | - |
| **mbedTLS** | R/W | R/W | - | R/W | - |
| **Schannel** | - | Full (LSASS) | - | - | - |
| **Conscrypt** | - | - | - | Full | - |
| **S2N-TLS** | Full | - | - | Full | - |
| **Rustls** | Keys | - | - | Keys | - |
| **Go TLS** | Full | Full | Full | Full | Full |
| **Cronet** | Full | Full | Keys | Full | Experimental |
| **Flutter** | - | - | - | Full | Keys |

**Legend:**
- **Full** = Complete key extraction and plaintext traffic interception
- **R/W** = Read/write traffic hooks (may not include key extraction)
- **Keys** = Key extraction only (keylog)
- **-** = Not implemented or not applicable

**Sources:** [docs/libraries/index.md:6-32](), [agent/linux/linux_agent.ts:86-100](), [agent/windows/windows_agent.ts:80-90](), [agent/macos/macos_agent.ts:81-86](), [agent/ios/ios_agent.ts:66-69]()

## Socket Library Integration

Each platform uses different socket APIs for network operations. friTap must hook the appropriate socket library to extract connection metadata (IP addresses, ports) for correlating SSL/TLS traffic with network connections.

### Socket Library Exports

```mermaid
graph TB
    subgraph "Linux & Android"
        LinuxSocket["socket_library = 'libc'<br/>agent/linux/linux_agent.ts:18"]
        LinuxFuncs["Functions:<br/>socket()<br/>getpeername()<br/>getsockname()<br/>recv()/send()"]
        LinuxSocket --> LinuxFuncs
    end
    
    subgraph "Windows"
        WinSocket["socket_library = 'WS2_32.dll'<br/>agent/windows/windows_agent.ts:18"]
        WinFuncs["Functions:<br/>socket()<br/>getpeername()<br/>getsockname()<br/>recv()/send()"]
        WinSocket --> WinFuncs
    end
    
    subgraph "macOS & iOS"
        DarwinSocket["socket_library = 'libSystem.B.dylib'<br/>agent/macos/macos_agent.ts:12"]
        DarwinFuncs["Functions:<br/>socket()<br/>getpeername()<br/>getsockname()<br/>recv()/send()"]
        DarwinSocket --> DarwinFuncs
    end
```

**Sources:** [agent/linux/linux_agent.ts:18](), [agent/windows/windows_agent.ts:18](), [agent/macos/macos_agent.ts:12](), [agent/ios/ios_agent.ts:12]()

The `socket_library` constant exported by each platform agent informs the socket hooking logic where to find socket-related functions. This is critical for:
- Extracting source/destination IP addresses and ports
- Correlating decrypted SSL/TLS data with network connections
- Generating accurate PCAP files with proper TCP/IP headers

## Platform Limitations and Considerations

### macOS and iOS Limitations

**Critical limitation:** Apple's native SSL/TLS implementations (SecureTransport and Network.framework) are **not supported**. This means:

- Most native Apple applications cannot be analyzed (Safari, Mail, Messages, etc.)
- Only applications using BoringSSL (Chrome, Chromium-based browsers) or bundled OpenSSL (Python) can be analyzed
- Only **keylog extraction** is available - no plaintext traffic interception
- Socket file descriptor information is often unavailable

**Workaround:** Use `--enable_default_fd` flag to enable default socket correlation behavior.

**Sources:** [docs/platforms/macos.md:1-7](), [docs/platforms/ios.md:1-7]()

### Windows Schannel and LSASS

**Architectural requirement:** Windows applications using Schannel (native Windows SSL/TLS) store TLS secrets in `lsass.exe` due to key isolation security features. This requires:

- Administrator privileges to hook `lsass.exe`
- friTap automatically hooks both target application and LSASS (enabled by default)
- Use `--no-lsass` flag to disable LSASS hooking (for non-Schannel applications)

**Security considerations:**
- Antivirus software may block LSASS access
- Protected Process Light (PPL) may prevent hooking on some systems
- EDR solutions typically monitor LSASS access

**Sources:** [agent/windows/windows_agent.ts:96-106](), [docs/platforms/windows.md:155-286]()

### Android Complexity

**Multi-layer architecture:** Android requires hooking at multiple levels:

1. **Java layer** - Javax.net.ssl APIs, Conscrypt provider
2. **Native layer** - NDK-based SSL libraries (BoringSSL, OpenSSL)
3. **Special handling** - Flutter, Cronet, OkHttp frameworks

**Requirements:**
- Root access on device
- frida-server running as root
- ADB connection (USB or network)

**Sources:** [docs/platforms/android.md]()

### Platform-Specific File Path Filtering

Some platform agents support optional path filtering (third element in `module_library_mapping` tuples) to distinguish between libraries with similar names:

```typescript
[/.*libssl.*\.so/, invokeHookingFunction(ssl_python_execute), "python"]
```

This pattern matches `libssl*.so` files but **only** if the module's full path contains "python", enabling special handling for Python's bundled OpenSSL on Linux, Windows, and macOS.

**Sources:** [agent/linux/linux_agent.ts:39-53](), [agent/windows/windows_agent.ts:39-53](), [agent/macos/macos_agent.ts:34-48]()

## Summary

friTap's platform support architecture provides:

1. **Automatic platform detection** using `Process.platform` and framework checks
2. **Platform-specific loaders** that configure library patterns and hooking logic
3. **Dual-phase hooking** - static enumeration plus dynamic loader interception
4. **Socket library abstraction** for network metadata extraction
5. **Platform-appropriate SSL/TLS library coverage** based on ecosystem characteristics

The most comprehensive support is available on **Linux** and **Android**, with full key extraction and plaintext traffic interception. **Windows** provides full support but requires LSASS hooking for native applications. **macOS** and **iOS** are limited to keylog extraction for BoringSSL-based applications due to lack of SecureTransport support.

For platform-specific setup instructions, usage examples, and troubleshooting, refer to the detailed platform guides:
- [Linux Platform](#4.1)
- [Windows Platform](#4.2)
- [Android Platform](#4.3)
- [iOS and macOS Platforms](#4.4)

---

