<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 6 Monitoring Scripts · fetched 2026-11-16 -->

# Monitoring Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Crypto/Cipher.js](scripts/Android/Crypto/Cipher.js)
- [scripts/Android/Crypto/Hash.js](scripts/Android/Crypto/Hash.js)
- [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js](scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js)
- [scripts/iOS/KeyChain/SecItemCopyMatching.js](scripts/iOS/KeyChain/SecItemCopyMatching.js)
- [scripts/iOS/KeyChain/SecItemUpdate.js](scripts/iOS/KeyChain/SecItemUpdate.js)
- [scripts/iOS/Logging/NSLog.js](scripts/iOS/Logging/NSLog.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js](scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js)

</details>



The monitoring scripts form the core instrumentation layer of the AppMon framework, providing platform-specific JavaScript hooks that intercept and analyze API calls in real-time. These scripts leverage Frida's dynamic instrumentation capabilities to monitor cryptographic operations, data storage activities, network communications, and security-related functions across iOS, Android, and macOS applications.

For information about how these scripts are integrated and executed, see [Dynamic Analysis Tools](#5). For details on script management and deployment, see [Intruder System](#5.1).

## Script Architecture and Data Flow

The monitoring scripts follow a standardized architecture for intercepting API calls and transmitting captured data to the AppMon core system. Each script implements platform-specific hooks while maintaining a consistent data format for analysis.

### Monitoring Script Integration Flow

```mermaid
graph TB
    subgraph "AppMon Core System"
        FRIDA_ENGINE["frida.attach()"]
        SCRIPT_LOADER["Script Loader"]
        DATA_RECEIVER["send() Handler"]
        DB_STORAGE[("SQLite Database<br/>api_captures")]
    end
    
    subgraph "Target Application Process"
        APP_RUNTIME["Application Runtime"]
        API_CALLS["API Method Calls"]
        INTERCEPTORS["Frida Interceptors"]
    end
    
    subgraph "Monitoring Scripts"
        IOS_SCRIPTS["iOS Scripts<br/>*.js files"]
        ANDROID_SCRIPTS["Android Scripts<br/>*.js files"]
        HOOK_FUNCTIONS["Hook Implementations"]
    end
    
    FRIDA_ENGINE --> SCRIPT_LOADER
    SCRIPT_LOADER --> IOS_SCRIPTS
    SCRIPT_LOADER --> ANDROID_SCRIPTS
    
    IOS_SCRIPTS --> HOOK_FUNCTIONS
    ANDROID_SCRIPTS --> HOOK_FUNCTIONS
    
    HOOK_FUNCTIONS --> INTERCEPTORS
    INTERCEPTORS --> API_CALLS
    API_CALLS --> APP_RUNTIME
    
    INTERCEPTORS --> DATA_RECEIVER
    DATA_RECEIVER --> DB_STORAGE
    
    classDef core fill:#e1f5fe
    classDef target fill:#e8f5e8
    classDef scripts fill:#fff3e0
    
    class FRIDA_ENGINE,SCRIPT_LOADER,DATA_RECEIVER,DB_STORAGE core
    class APP_RUNTIME,API_CALLS,INTERCEPTORS target
    class IOS_SCRIPTS,ANDROID_SCRIPTS,HOOK_FUNCTIONS scripts
```

Sources: [scripts/Android/Crypto/Cipher.js:81-890](), [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64]()

### Standard Payload Structure

All monitoring scripts implement a consistent JSON payload format for transmitting intercepted data:

```mermaid
graph LR
    subgraph "Payload Components"
        HEADER["Payload Header<br/>• time: timestamp<br/>• txnType: category<br/>• lib: library name<br/>• method: function name"]
        ARTIFACTS["artifact Array<br/>• name: parameter name<br/>• value: parameter data<br/>• argSeq: sequence number"]
    end
    
    subgraph "Data Categories"
        CRYPTO["Crypto<br/>Algorithm details<br/>Keys and IVs<br/>Input/Output data"]
        KEYCHAIN["KeyChain<br/>Query parameters<br/>Stored values<br/>Access patterns"]
        USERDEFAULTS["UserDefaults<br/>Key-value pairs<br/>Preference changes"]
        LOGGING["Logging<br/>Log messages<br/>Debug output"]
    end
    
    HEADER --> ARTIFACTS
    ARTIFACTS --> CRYPTO
    ARTIFACTS --> KEYCHAIN
    ARTIFACTS --> USERDEFAULTS
    ARTIFACTS --> LOGGING
```

Sources: [scripts/Android/Crypto/Cipher.js:90-103](), [scripts/iOS/KeyChain/SecItemCopyMatching.js:47-62](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:44-57]()

## Android Monitoring Implementation

Android monitoring scripts utilize Frida's `Java.perform()` function to hook into Java APIs and native Android libraries. The scripts focus on cryptographic operations, data storage, and system-level interactions.

### Cryptographic Operation Monitoring

The Android crypto monitoring scripts provide comprehensive coverage of `javax.crypto` APIs:

| Script | Target API | Monitored Operations |
|--------|------------|---------------------|
| `Cipher.js` | `javax.crypto.Cipher` | Algorithm selection, key initialization, encrypt/decrypt operations |
| `Hash.js` | `java.security.MessageDigest` | Hash algorithm usage, data input, digest output |

**Key Implementation Pattern (Android Cipher Monitoring):**

```mermaid
graph TB
    subgraph "Cipher.js Implementation"
        JAVA_PERFORM["Java.perform()"]
        CIPHER_CLASS["Java.use('javax.crypto.Cipher')"]
        
        subgraph "Method Overloads"
            GET_INSTANCE["getInstance() hooks<br/>8 overloads"]
            INIT_METHOD["init() hooks<br/>8 overloads"]  
            DO_FINAL["doFinal() hooks<br/>7 overloads"]
        end
        
        subgraph "Helper Functions"
            GET_MODE["getMode()<br/>ENCRYPT/DECRYPT"]
            NORMALIZE_KEY["normalizeKey()<br/>Extract key data"]
            BYTE_TO_HEX["byteArraytoHexString()<br/>Convert output"]
        end
    end
    
    JAVA_PERFORM --> CIPHER_CLASS
    CIPHER_CLASS --> GET_INSTANCE
    CIPHER_CLASS --> INIT_METHOD
    CIPHER_CLASS --> DO_FINAL
    
    GET_INSTANCE --> GET_MODE
    INIT_METHOD --> NORMALIZE_KEY
    DO_FINAL --> BYTE_TO_HEX
```

Sources: [scripts/Android/Crypto/Cipher.js:81-890](), [scripts/Android/Crypto/Hash.js:49-203]()

### Data Extraction and Normalization

The Android scripts implement sophisticated data extraction methods to handle different data types and object formats:

**Core Utility Functions:**

- `byteArraytoHexString()` - Converts byte arrays to hexadecimal strings [scripts/Android/Crypto/Cipher.js:21-29]()
- `normalizeInput()` - Handles various input data formats [scripts/Android/Crypto/Cipher.js:39-48]()
- `normalizeKey()` - Extracts cryptographic key information [scripts/Android/Crypto/Cipher.js:70-79]()
- `getMode()` - Translates cipher operation modes [scripts/Android/Crypto/Cipher.js:50-57]()

Sources: [scripts/Android/Crypto/Cipher.js:21-79](), [scripts/Android/Crypto/Hash.js:19-47]()

## iOS Monitoring Implementation

iOS monitoring scripts use Frida's `Interceptor.attach()` and `ObjC.Object` APIs to hook into Objective-C runtime and system frameworks. The implementation focuses on Security framework, Foundation APIs, and Core Data operations.

### Security Framework Monitoring

The iOS security monitoring provides deep visibility into keychain operations and secure storage access:

```mermaid
graph TB
    subgraph "iOS Security Monitoring"
        SEC_FRAMEWORK["Security Framework"]
        
        subgraph "Keychain Operations"
            SEC_COPY["SecItemCopyMatching<br/>Query keychain items"]
            SEC_UPDATE["SecItemUpdate<br/>Modify keychain data"]
        end
        
        subgraph "Data Processing"
            OBJC_DICT["ObjC.Object(args[0])<br/>Parse query dictionary"]
            KEY_ENUM["keyEnumerator()<br/>Iterate parameters"]
            MEMORY_READ["Memory.readUtf8String()<br/>Extract data values"]
        end
    end
    
    SEC_FRAMEWORK --> SEC_COPY
    SEC_FRAMEWORK --> SEC_UPDATE
    
    SEC_COPY --> OBJC_DICT
    SEC_UPDATE --> OBJC_DICT
    
    OBJC_DICT --> KEY_ENUM
    KEY_ENUM --> MEMORY_READ
```

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64](), [scripts/iOS/KeyChain/SecItemUpdate.js:18-61]()

### Foundation Framework Integration

iOS scripts leverage Foundation framework APIs for monitoring user preferences and logging activities:

**User Defaults Monitoring:**
- Uses `ApiResolver('objc')` to locate `NSUserDefaults` methods [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:18-34]()
- Intercepts `setObject:forKey:` calls to track preference changes [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:35-61]()

**Logging Interception:**
- Hooks `NSLog` function from Foundation framework [scripts/iOS/Logging/NSLog.js:17-60]()
- Processes format string substitution for complete log reconstruction [scripts/iOS/Logging/NSLog.js:25-38]()

Sources: [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:1-61](), [scripts/iOS/Logging/NSLog.js:1-102]()

## Script Categories and Coverage

The monitoring scripts are organized into functional categories that provide comprehensive coverage of security-relevant APIs:

### iOS Script Categories

| Category | Purpose | Key Scripts |
|----------|---------|-------------|
| **KeyChain** | Secure storage monitoring | `SecItemCopyMatching.js`, `SecItemUpdate.js` |
| **UserDefaults** | Preference tracking | `NSUserDefaults_setObject_forKey.js` |
| **CoreDataIO** | Database operations | `NSManagedObjectContext_save.js` |
| **Logging** | Debug output capture | `NSLog.js` |

### Android Script Categories

| Category | Purpose | Key Scripts |
|----------|---------|-------------|
| **Crypto** | Cryptographic operations | `Cipher.js`, `Hash.js` |
| **Database** | SQLite and data storage | *(Additional scripts not shown)* |
| **Network** | HTTP and network traffic | *(Additional scripts not shown)* |
| **System** | File system and permissions | *(Additional scripts not shown)* |

### Core Data Operations Monitoring

The iOS Core Data monitoring demonstrates complex object relationship tracking:

```mermaid
graph TB
    subgraph "NSManagedObjectContext Monitoring"
        SAVE_METHOD["-[NSManagedObjectContext save:]"]
        
        subgraph "Change Tracking"
            INSERTED["insertedObjects()<br/>New entities"]
            UPDATED["updatedObjects()<br/>Modified entities"] 
            DELETED["deletedObjects()<br/>Removed entities"]
        end
        
        subgraph "Data Extraction"
            ENUMERATOR["objectEnumerator()<br/>Iterate collections"]
            DESCRIPTIONS["description()<br/>Object details"]
            LOG_STRUCTURE["Structured log output"]
        end
    end
    
    SAVE_METHOD --> INSERTED
    SAVE_METHOD --> UPDATED
    SAVE_METHOD --> DELETED
    
    INSERTED --> ENUMERATOR
    UPDATED --> ENUMERATOR
    DELETED --> ENUMERATOR
    
    ENUMERATOR --> DESCRIPTIONS
    DESCRIPTIONS --> LOG_STRUCTURE
```

Sources: [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:29-70]()

## Error Handling and Performance Considerations

The monitoring scripts implement error handling and performance optimizations to maintain application stability:

**Error Handling Patterns:**
- Try-catch blocks around data extraction operations [scripts/iOS/Logging/NSLog.js:22-54]()
- Graceful fallback for different data types [scripts/iOS/KeyChain/SecItemCopyMatching.js:38-42]()
- Skipping format string substitution on errors [scripts/iOS/Logging/NSLog.js:35-37]()

**Performance Optimizations:**
- Omitting `onLeave` handlers where not needed [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:56-60]()
- Efficient byte array to hex conversion [scripts/Android/Crypto/Cipher.js:21-29]()
- Selective API hooking to reduce overhead

Sources: [scripts/iOS/Logging/NSLog.js:52-60](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:56-61](), [scripts/Android/Crypto/Cipher.js:21-29]()

---

