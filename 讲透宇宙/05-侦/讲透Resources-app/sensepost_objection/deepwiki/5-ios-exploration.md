<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 5 iOS Exploration · fetched 2026-11-16 -->

# iOS Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [objection/console/commands.py](objection/console/commands.py)

</details>



## Purpose and Scope

This document provides a high-level overview of objection's iOS application exploration capabilities. It covers the tools and techniques available for analyzing and manipulating iOS applications at runtime using the objection framework powered by Frida. The focus is on iOS-specific functionality, including binary analysis, filesystem interaction, keychain operations, security bypass mechanisms, and runtime manipulation.

As a parent page, this section introduces the core sub-systems. For detailed technical implementations, see the child pages:
- [iOS Hooking](#5.1)
- [iOS Jailbreak Detection Bypass](#5.2)
- [iOS SSL Pinning Bypass](#5.3)
- [iOS Keychain Operations](#5.4)
- [iOS Crypto Monitoring](#5.5)
- [iOS Data Storage and Binary Info](#5.6)

Sources: [agent/src/rpc/ios.ts:1-108]()

## Architecture Overview

The iOS exploration capabilities in objection are implemented as a set of specialized modules within the Frida agent (`agent/src/ios/`), exposed via a centralized RPC interface (`agent/src/rpc/ios.ts`). These modules interact with iOS-specific APIs and frameworks (`NSBundle`, `NSFileManager`, `SecItemCopyMatching`, etc.) to provide runtime inspection and manipulation.

### iOS Module Architecture

```mermaid
graph TD
    subgraph "User Interface"
        CLI["CLI Command Interface"]
    end

    subgraph "Command Layer"
        IOS["iOS Commands"]
    end
    
    subgraph "RPC Layer"
        IOSRPC["iOS RPC Interface<br>agent/src/rpc/ios.ts"]
    end
    
    subgraph "Frida Agent iOS Modules"
        Binary["Binary Analysis<br>agent/src/ios/binary.ts"]
        FileSystem["Filesystem Operations<br>agent/src/ios/filesystem.ts"]
        Keychain["Keychain Operations<br>agent/src/ios/keychain.ts"]
        UI["UI Interaction<br>agent/src/ios/userinterface.ts"]
        Hooking["Method Hooking<br>agent/src/ios/hooking.ts"]
        Jailbreak["Jailbreak Detection Bypass<br>agent/src/ios/jailbreak.ts"]
        SSLPinning["SSL Pinning Bypass<br>agent/src/ios/pinning.ts"]
        Crypto["Crypto Monitoring<br>agent/src/ios/crypto.ts"]
        Pasteboard["Pasteboard Monitoring<br>agent/src/ios/pasteboard.ts"]
        Bundles["Bundle/Framework Analysis<br>agent/src/ios/bundles.ts"]
        BinaryCookies["Cookie Management<br>agent/src/ios/binarycookies.ts"]
        CredStorage["Credential Storage<br>agent/src/ios/credentialstorage.ts"]
        NSUserDefaults["NSUserDefaults<br>agent/src/ios/nsuserdefaults.ts"]
        Plist["Plist Handling<br>agent/src/ios/plist.ts"]
        Heap["Heap Analysis<br>agent/src/ios/heap.ts"]
    end
    
    CLI --> IOS
    IOS --> IOSRPC
    IOSRPC --> Binary
    IOSRPC --> FileSystem
    IOSRPC --> Keychain
    IOSRPC --> UI
    IOSRPC --> Hooking
    IOSRPC --> Jailbreak
    IOSRPC --> SSLPinning
    IOSRPC --> Crypto
    IOSRPC --> Pasteboard
    IOSRPC --> Bundles
    IOSRPC --> BinaryCookies
    IOSRPC --> CredStorage
    IOSRPC --> NSUserDefaults
    IOSRPC --> Plist
    IOSRPC --> Heap
    
    subgraph "iOS Application"
        TargetApp["Target iOS Application"]
    end
    
    Binary -.-> TargetApp
    FileSystem -.-> TargetApp
    Keychain -.-> TargetApp
    UI -.-> TargetApp
    Hooking -.-> TargetApp
    Jailbreak -.-> TargetApp
    SSLPinning -.-> TargetApp
    Crypto -.-> TargetApp
    Pasteboard -.-> TargetApp
    Bundles -.-> TargetApp
    BinaryCookies -.-> TargetApp
    CredStorage -.-> TargetApp
    NSUserDefaults -.-> TargetApp
    Plist -.-> TargetApp
    Heap -.-> TargetApp
```

Sources: [agent/src/rpc/ios.ts:1-108]()

### iOS RPC Interface

The iOS RPC interface defined in `agent/src/rpc/ios.ts` bridges Python CLI commands and TypeScript agent handlers.

```mermaid
classClassDiagram
    class "ios" {
        +iosBinaryInfo()
        +iosCookiesGet()
        +iosCredentialStorage()
        +iosFileCwd()
        +iosFileDelete()
        +iosFileDownload()
        +iosFileExists()
        +iosFileLs()
        +iosHeapEvaluateJs()
        +iosHookingGetClasses()
        +iosMonitorCryptoEnable()
        +iosJailbreakDisable()
        +iosKeychainList()
        +iosNsuserDefaultsGet()
    }
    
    class "binary" {
        +info()
    }
    
    class "keychain" {
        +list()
        +listRaw()
        +add()
        +remove()
        +update()
        +empty()
    }
    
    class "iosfilesystem" {
        +pwd()
        +ls()
        +readFile()
        +writeFile()
        +exists()
        +readable()
        +writable()
        +deleteFile()
    }
    
    class "userinterface" {
        +take()
        +dump()
        +alert()
        +biometricsBypass()
    }
    
    class "hooking" {
        +getClasses()
        +getClassMethods()
        +setMethodReturn()
        +watch()
        +search()
    }
    
    "ios" --> "binary"
    "ios" --> "keychain"
    "ios" --> "iosfilesystem"
    "ios" --> "userinterface"
    "ios" --> "hooking"
```

Sources: [agent/src/rpc/ios.ts:30-108]()

## Summary of Core Capabilities

### 1. iOS Hooking
Enables runtime method interception, Objective-C class enumeration (with native filtering), method argument/return value inspection, pattern matching via `ApiResolver`, and dynamic return value overriding. For details, see [iOS Hooking](#5.1).

Sources: [agent/src/rpc/ios.ts:59-69](), [agent/src/ios/hooking.ts]()

### 2. iOS Jailbreak Detection Bypass
Bypasses jailbreak checks by hooking `NSFileManager.fileExistsAtPath`, `fopen`, `UIApplication.canOpenURL` for `cydia://` schemes, and `fork()` system calls. For details, see [iOS Jailbreak Detection Bypass](#5.2).

Sources: [agent/src/rpc/ios.ts:73-75](), [agent/src/ios/jailbreak.ts]()

### 3. iOS SSL Pinning Bypass
Disables SSL certificate pinning across `AFNetworking`, `NSURLSession`, TrustKit, and low-level SecureTransport/BoringSSL verification routines. For details, see [iOS SSL Pinning Bypass](#5.3).

Sources: [agent/src/rpc/ios.ts:87](), [agent/src/ios/pinning.ts]()

### 4. iOS Keychain Operations
Enumerates, queries, adds, updates, and deletes keychain items across `kSecClassGenericPassword`, `kSecClassKeychainItem`, and other item classes using `SecItemCopyMatching` and related APIs. For details, see [iOS Keychain Operations](#5.4).

Sources: [agent/src/rpc/ios.ts:96-104](), [agent/src/ios/keychain.ts:29-118]()

### 5. iOS Crypto Monitoring
Monitors cryptographic primitives by hooking `CommonCrypto` functions (`CCCryptorCreate`, `CCCryptorUpdate`, etc.) and decoding algorithms, operations, and keys. For details, see [iOS Crypto Monitoring](#5.5).

Sources: [agent/src/rpc/ios.ts:71](), [agent/src/ios/crypto.ts]()

### 6. iOS Data Storage and Binary Info
Inspects `NSUserDefaults`, plist files, binary cookies, credential storage (`NSURLCredentialStorage`), pasteboard content, and binary security attributes (PIE, ARC, stack canary, encryption). For details, see [iOS Data Storage and Binary Info](#5.6).

Sources: [agent/src/rpc/ios.ts:31-38](), [agent/src/ios/binary.ts](), [agent/src/ios/filesystem.ts:1-197]()

---

