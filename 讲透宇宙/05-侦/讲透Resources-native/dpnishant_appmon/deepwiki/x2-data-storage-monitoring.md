<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · extra page Data Storage Monitoring · fetched 2026-11-16 -->

# Data Storage Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js](scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js)
- [scripts/iOS/HTTP/setHTTPBody.js](scripts/iOS/HTTP/setHTTPBody.js)
- [scripts/iOS/KeyChain/SecItemCopyMatching.js](scripts/iOS/KeyChain/SecItemCopyMatching.js)
- [scripts/iOS/KeyChain/SecItemUpdate.js](scripts/iOS/KeyChain/SecItemUpdate.js)
- [scripts/iOS/Logging/NSLog.js](scripts/iOS/Logging/NSLog.js)
- [scripts/iOS/Plist/NSData_writeToFile_atomically.js](scripts/iOS/Plist/NSData_writeToFile_atomically.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js](scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js](scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js)

</details>



This document covers iOS data storage monitoring capabilities within the AppMon framework. The data storage monitoring system intercepts and logs various persistent storage operations including Keychain access, User Defaults modifications, Plist file operations, and Core Data transactions. For network-related data monitoring, see [Network Traffic Analysis](#6.1.3). For security-focused storage operations like Touch ID and SSL certificate handling, see [Security and Authentication](#6.1.1).

## Overview

The data storage monitoring system uses Frida-based JavaScript instrumentation to hook into iOS Foundation and Security framework APIs. It captures detailed information about data persistence operations, providing visibility into how applications store, retrieve, and modify sensitive information.

## Data Storage Monitoring Architecture

```mermaid
graph TB
    subgraph "iOS Application"
        APP["Target iOS App"]
    end
    
    subgraph "iOS Storage APIs"
        KEYCHAIN["Security Framework<br/>SecItemCopyMatching<br/>SecItemUpdate"]
        USERDEFAULTS["Foundation Framework<br/>NSUserDefaults<br/>standardUserDefaults<br/>setObject:forKey:"]
        PLIST["Foundation Framework<br/>NSData<br/>writeToFile:atomically:"]
        COREDATA["Core Data Framework<br/>NSManagedObjectContext<br/>save:"]
    end
    
    subgraph "Frida Monitoring Scripts"
        KEYCHAIN_MONITOR["SecItemCopyMatching.js<br/>SecItemUpdate.js"]
        USERDEFAULTS_MONITOR["NSUserDefaults_standardUserDefaults.js<br/>NSUserDefaults_setObject_forKey.js"]
        PLIST_MONITOR["NSData_writeToFile_atomically.js"]
        COREDATA_MONITOR["NSManagedObjectContext_save.js"]
    end
    
    subgraph "AppMon Core"
        JSON_PAYLOAD["JSON Payload<br/>Standardized Format"]
        DB_STORAGE[("SQLite Database<br/>api_captures table")]
    end
    
    APP --> KEYCHAIN
    APP --> USERDEFAULTS
    APP --> PLIST
    APP --> COREDATA
    
    KEYCHAIN --> KEYCHAIN_MONITOR
    USERDEFAULTS --> USERDEFAULTS_MONITOR
    PLIST --> PLIST_MONITOR
    COREDATA --> COREDATA_MONITOR
    
    KEYCHAIN_MONITOR --> JSON_PAYLOAD
    USERDEFAULTS_MONITOR --> JSON_PAYLOAD
    PLIST_MONITOR --> JSON_PAYLOAD
    COREDATA_MONITOR --> JSON_PAYLOAD
    
    JSON_PAYLOAD --> DB_STORAGE
```

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:1-65](), [scripts/iOS/KeyChain/SecItemUpdate.js:1-61](), [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:1-91](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:1-61](), [scripts/iOS/Plist/NSData_writeToFile_atomically.js:1-58](), [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:1-70]()

## Keychain Monitoring

The Keychain monitoring system intercepts iOS Security framework operations to track sensitive data access patterns.

### SecItemCopyMatching Hook

The `SecItemCopyMatching` function is hooked to monitor Keychain read operations. This captures attempts to retrieve stored credentials, certificates, and other sensitive data.

| Component | Description |
|-----------|-------------|
| **Target API** | `SecItemCopyMatching` from Security framework |
| **Hook Location** | [scripts/iOS/KeyChain/SecItemCopyMatching.js:18]() |
| **Data Captured** | Query parameters and retrieved data |
| **Transaction Type** | `KeyChain` |

```mermaid
sequenceDiagram
    participant App as "iOS Application"
    participant Security as "Security Framework"
    participant Hook as "SecItemCopyMatching.js"
    participant DB as "AppMon Database"
    
    App->>Security: "SecItemCopyMatching(query)"
    Security->>Hook: "onEnter: capture query dict"
    Security->>App: "return keychain data"
    Hook->>Hook: "onLeave: capture result"
    Hook->>DB: "send JSON payload"
```

The hook captures both the query dictionary containing search parameters and the returned Keychain data. Query parameters are enumerated and stored as key-value pairs [scripts/iOS/KeyChain/SecItemCopyMatching.js:20-29](), while the result is processed to handle both UTF-8 strings and binary data [scripts/iOS/KeyChain/SecItemCopyMatching.js:36-42]().

### SecItemUpdate Hook

The `SecItemUpdate` function hook monitors Keychain modification operations, tracking changes to stored sensitive data.

| Component | Description |
|-----------|-------------|
| **Target API** | `SecItemUpdate` from Security framework |
| **Hook Location** | [scripts/iOS/KeyChain/SecItemUpdate.js:18]() |
| **Data Captured** | Update attributes including `v_Data` values |
| **Transaction Type** | `KeyChain` |

The hook specifically processes the `v_Data` field containing the actual data being updated [scripts/iOS/KeyChain/SecItemUpdate.js:26-34](), handling both string and binary data formats.

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:18-64](), [scripts/iOS/KeyChain/SecItemUpdate.js:18-60]()

## User Defaults Monitoring

User Defaults monitoring tracks application preference storage and configuration changes through the `NSUserDefaults` API.

### NSUserDefaults Read Operations

The `standardUserDefaults` method hook captures when applications access their stored preferences and configuration data.

```mermaid
graph LR
    subgraph "NSUserDefaults Read Flow"
        CALL["standardUserDefaults call"]
        FILTER["Blacklist Filter<br/>UIKit, Foundation, etc."]
        EXTRACT["Extract Dictionary<br/>Representation"]
        PARSE["Parse Archived Objects<br/>NSKeyedUnarchiver"]
        SEND["Send JSON Payload"]
    end
    
    CALL --> FILTER
    FILTER --> EXTRACT
    EXTRACT --> PARSE
    PARSE --> SEND
```

The monitoring includes a blacklist mechanism to filter out system-generated User Defaults from frameworks like UIKit and Foundation [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:20-31](), focusing on application-specific data.

### NSUserDefaults Write Operations

Write operations are monitored through the `setObject:forKey:` method, capturing real-time preference modifications.

| Component | Description |
|-----------|-------------|
| **Target API** | `-[NSUserDefaults setObject:forKey:]` |
| **Hook Location** | [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:36]() |
| **Data Captured** | Key-value pairs being stored |
| **Transaction Type** | `UserDefaults` |

Sources: [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:32-91](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:26-61]()

## Plist File Monitoring

Plist (Property List) file monitoring tracks when applications write configuration or data files in the standard macOS/iOS plist format.

### NSData writeToFile Hook

The `writeToFile:atomically:` method is monitored specifically for `.plist` file extensions to capture structured data persistence.

```mermaid
flowchart TD
    NSDATA_CALL["NSData writeToFile:atomically:"]
    CHECK_EXTENSION["Check file extension<br/>matches \.plist$"]
    READ_CONTENTS["Read file contents<br/>Memory.readUtf8String"]
    CREATE_PAYLOAD["Create JSON payload<br/>txnType: 'Core Data'"]
    SEND_DATA["Send to AppMon database"]
    
    NSDATA_CALL --> CHECK_EXTENSION
    CHECK_EXTENSION -->|".plist match"| READ_CONTENTS
    CHECK_EXTENSION -->|"no match"| NSDATA_CALL
    READ_CONTENTS --> CREATE_PAYLOAD
    CREATE_PAYLOAD --> SEND_DATA
```

The hook uses a regular expression to filter only plist files [scripts/iOS/Plist/NSData_writeToFile_atomically.js:33]() and captures both the file path and complete file contents [scripts/iOS/Plist/NSData_writeToFile_atomically.js:32-38]().

Sources: [scripts/iOS/Plist/NSData_writeToFile_atomically.js:20-58]()

## Core Data Monitoring

Core Data monitoring intercepts `NSManagedObjectContext` save operations to track database-like persistent storage changes.

### NSManagedObjectContext Save Hook

The save operation hook captures detailed information about Core Data entity changes including insertions, updates, and deletions.

| Operation Type | Data Captured |
|----------------|---------------|
| **Inserted Objects** | New entities being added |
| **Updated Objects** | Existing entities being modified |
| **Deleted Objects** | Entities being removed |

```mermaid
graph TB
    subgraph "Core Data Save Monitoring"
        SAVE_CALL["NSManagedObjectContext save:"]
        GET_CHANGES["Extract Change Sets<br/>insertedObjects()<br/>updatedObjects()<br/>deletedObjects()"]
        ENUMERATE["Enumerate Objects<br/>objectEnumerator().allObjects()"]
        DESCRIBE["Get Object Descriptions<br/>description().UTF8String()"]
        LOG_STRUCTURE["Create Log Structure<br/>{inserted: [], updated: [], deleted: []}"]
        PAYLOAD["JSON Payload<br/>txnType: 'Core Data'"]
    end
    
    SAVE_CALL --> GET_CHANGES
    GET_CHANGES --> ENUMERATE
    ENUMERATE --> DESCRIBE
    DESCRIBE --> LOG_STRUCTURE
    LOG_STRUCTURE --> PAYLOAD
```

The monitoring captures comprehensive change information by accessing the managed object context's change tracking [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:33-52](), providing visibility into database-style operations.

Sources: [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:30-70]()

## Payload Structure and Data Flow

All data storage monitoring scripts follow a standardized JSON payload format for consistency across the AppMon framework.

### Standard Payload Format

```mermaid
classDiagram
    class JSONPayload {
        +Date time
        +String txnType
        +String lib
        +String method
        +Array artifact
    }
    
    class ArtifactData {
        +String name
        +Object value
        +Number argSeq
    }
    
    JSONPayload --> ArtifactData : contains array of
```

| Field | Description | Example Values |
|-------|-------------|----------------|
| **time** | Timestamp of the operation | `new Date()` |
| **txnType** | Category of operation | `KeyChain`, `UserDefaults`, `Core Data` |
| **lib** | Source framework/library | `Security`, `libobjc.a.dylib` |
| **method** | Specific API method hooked | `SecItemCopyMatching`, `setObject:forKey:` |
| **artifact** | Array of captured data objects | Varies by monitoring script |

### Data Transmission

All monitoring scripts use the same data transmission pattern:
1. Create standardized JSON payload structure
2. Populate with captured data and metadata
3. Send using `send(JSON.stringify(send_data))` [scripts/iOS/KeyChain/SecItemCopyMatching.js:62]()

This ensures consistent data format in the AppMon database for analysis and reporting through the web interface.

Sources: [scripts/iOS/KeyChain/SecItemCopyMatching.js:47-62](), [scripts/iOS/KeyChain/SecItemUpdate.js:37-52](), [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js:74-87](), [scripts/iOS/UserDefaults/NSUserDefaults_setObject_forKey.js:44-57](), [scripts/iOS/Plist/NSData_writeToFile_atomically.js:40-53](), [scripts/iOS/CoreDataIO/NSManagedObjectContext_save.js:53-66]()

---

