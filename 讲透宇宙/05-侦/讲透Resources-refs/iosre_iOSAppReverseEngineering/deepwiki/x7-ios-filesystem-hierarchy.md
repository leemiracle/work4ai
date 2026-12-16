<!-- source: DeepWiki mcp.deepwiki.com · repo iosre/iOSAppReverseEngineering · extra page iOS Filesystem Hierarchy · fetched 2026-11-16 -->

# iOS Filesystem Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOSAppReverseEngineering.pdf](iOSAppReverseEngineering.pdf)

</details>



## Purpose and Scope

This document describes the iOS filesystem structure essential for reverse engineering iOS applications. Knowledge of the filesystem hierarchy is fundamental for locating app binaries, analyzing data storage mechanisms, identifying security vulnerabilities, and extracting sensitive information during iOS app reverse engineering. Understanding how iOS organizes files and enforces access controls provides the foundation for both static and dynamic analysis techniques.

For information about specific file types commonly encountered during iOS reverse engineering (such as Mach-O binaries, plists, and SQLite databases), see [iOS File Types](#2.1.2).

## iOS Filesystem Root Structure

iOS employs a Unix-based filesystem with a strict hierarchical organization that controls access to system resources. This structure is critical to understand when performing reverse engineering tasks.

```mermaid
graph TD
    A["/ (Root)"] --> B["/Applications"]
    A --> C["/Library"]
    A --> D["/System"]
    A --> E["/usr"]
    A --> F["/var"]
    
    B --> B1["/Applications/System Apps"]
    
    D --> D1["/System/Library"]
    D1 --> D11["/System/Library/Frameworks"]
    D1 --> D12["/System/Library/PrivateFrameworks"]
    
    F --> F1["/var/mobile"]
    F1 --> F11["/var/mobile/Containers"]
    F11 --> F111["/var/mobile/Containers/Bundle"]
    F11 --> F112["/var/mobile/Containers/Data"]
    F111 --> F1111["/var/mobile/Containers/Bundle/Application"]
    F112 --> F1121["/var/mobile/Containers/Data/Application"]
```

### Key Root-Level Directories

| Directory | Purpose | Relevance to Reverse Engineering |
|-----------|---------|----------------------------------|
| `/Applications` | System apps installed by Apple | Contains Apple's system applications |
| `/System` | Core system files and frameworks | Source of system frameworks for analysis |
| `/var` | Variable data files | Contains user app containers and data |
| `/var/mobile` | User-specific data | Main location for user application data |
| `/var/mobile/Containers` | App sandboxes | Primary target for app reverse engineering |

## Application Sandbox Structure

iOS implements app sandboxing - each application is contained within isolated directories that prevent direct access to other apps' data. This sandboxing model consists of two main containers:

```mermaid
graph TD
    A["App Sandbox"] --> B["Bundle Container"]
    A --> C["Data Container"]
    
    B --> B1["App Binary"]
    B --> B2["Info.plist"]
    B --> B3["Frameworks/"]
    B --> B4["Resources"]
    
    C --> C1["Documents/"]
    C --> C2["Library/"]
    C --> C3["tmp/"]
    
    C2 --> C21["Preferences/"]
    C2 --> C22["Caches/"]
```

### Bundle Container

Located at `/var/mobile/Containers/Bundle/Application/[UUID]/[AppName].app/`, the bundle container is your primary target for initial reverse engineering analysis.

| Component | Path | Reverse Engineering Value |
|-----------|------|---------------------------|
| App Binary | `[AppName].app/[AppName]` | Main executable for static analysis using tools like IDA Pro and Hopper |
| Info.plist | `[AppName].app/Info.plist` | Contains bundle ID, URL schemes, required permissions, and capabilities |
| Frameworks | `[AppName].app/Frameworks/` | Contains embedded frameworks that may need separate analysis |
| NIB/Storyboards | `[AppName].app/*.nib` or `*.storyboardc` | UI definitions that can reveal app structure |

### Data Container

Located at `/var/mobile/Containers/Data/Application/[UUID]/`, the data container holds the app's runtime data and is crucial for understanding data storage practices.

| Directory | Path | Content and Reverse Engineering Value |
|-----------|------|-------------------------------------|
| Documents | `/var/mobile/Containers/Data/Application/[UUID]/Documents/` | User-created content, often backed up, may contain sensitive data |
| Library | `/var/mobile/Containers/Data/Application/[UUID]/Library/` | App-specific support files |
| Preferences | `/var/mobile/Containers/Data/Application/[UUID]/Library/Preferences/` | Contains `[BundleID].plist` with app settings |
| Caches | `/var/mobile/Containers/Data/Application/[UUID]/Library/Caches/` | Temporary data, not backed up, may contain API responses |
| tmp | `/var/mobile/Containers/Data/Application/[UUID]/tmp/` | Temporary files, cleared by system, might contain unprotected sensitive data |

## App Directory Access Patterns

Understanding how iOS apps typically access the filesystem provides insight into where sensitive data might be stored and how the app manages state.

```mermaid
graph TD
    A["iOS App Operation"] --> B["NSBundle.mainBundle"]
    A --> C["FileManager.default"]
    
    B --> B1["Bundle Resource Access"]
    B1 --> B11["Bundle.main.path(forResource:)"]
    B1 --> B12["Bundle.main.url(forResource:)"]
    
    C --> C1["Documents Directory"]
    C --> C2["Library Directory"]
    C --> C3["Temporary Directory"]
    
    C1 --> C11["FileManager.default.urls(for: .documentDirectory)"]
    C2 --> C21["FileManager.default.urls(for: .libraryDirectory)"]
    C3 --> C31["FileManager.default.temporaryDirectory"]
```

## Data Protection Classes

iOS implements file protection classes that determine when encrypted data is accessible. These are crucial to identify during reverse engineering to assess security vulnerabilities.

```mermaid
graph TD
    A["NSFileManager Protection"] --> B["NSFileProtectionComplete"]
    A --> C["NSFileProtectionCompleteUnlessOpen"]
    A --> D["NSFileProtectionCompleteUntilFirstUserAuthentication"]
    A --> E["NSFileProtectionNone"]
    
    B --> B1["Accessible only when device unlocked"]
    C --> C1["Protected when closed, accessible when app running"]
    D --> D1["Protected until first unlock after reboot"]
    E --> E1["No protection, always accessible"]
```

| Protection Class | API Constant | Security Level | When Data is Available |
|------------------|--------------|----------------|------------------------|
| Complete Protection | `NSFileProtectionComplete` | Highest | Only when device is unlocked |
| Protected Unless Open | `NSFileProtectionCompleteUnlessOpen` | Medium-High | Protected when file is closed |
| Protected Until First User Authentication | `NSFileProtectionCompleteUntilFirstUserAuthentication` | Medium | After first unlock until reboot |
| No Protection | `NSFileProtectionNone` | None | Always, even when device is locked |

## File Operations for Monitoring

During dynamic analysis, monitoring specific filesystem operations can reveal how apps handle sensitive data:

```mermaid
graph TD
    A["Key File Operations"] --> B["Reading Operations"]
    A --> C["Writing Operations"]
    A --> D["Database Operations"]
    A --> E["Keychain Operations"]
    
    B --> B1["FileManager.contents(atPath:)"]
    B --> B2["FileHandle.read()"]
    B --> B3["String(contentsOfFile:)"]
    
    C --> C1["FileManager.createFile()"]
    C --> C2["Data.write(to:)"]
    C --> C3["FileHandle.write()"]
    
    D --> D1["sqlite3_open()"]
    D --> D2["FMDatabase.executeQuery()"]
    D --> D3["CoreData operations"]
    
    E --> E1["SecItemAdd()"]
    E --> E2["SecItemCopyMatching()"]
    E --> E3["SecItemUpdate()"]
```

## Accessing the Filesystem for Reverse Engineering

When reverse engineering iOS apps, several methods are available for accessing and analyzing the filesystem:

```mermaid
graph TD
    A["Filesystem Access Methods"] --> B["Jailbroken Device"]
    A --> C["Non-Jailbroken Methods"]
    
    B --> B1["SSH Access"]
    B --> B2["File Browser (Filza)"]
    
    C --> C1["iTunes/iCloud Backups"]
    C --> C2["App Store IPA Extraction"]
    C --> C3["Runtime Inspection"]
    
    C1 --> C11["iTunes Backup Browser"]
    C2 --> C21["decrypt-ios-apps tool"]
    C3 --> C31["Frida FileManager hooks"]
    C3 --> C32["LLDB file access"]
```

### Accessing App Data Through Backups

iTunes and iCloud backups contain app data that can be extracted for analysis:

| Backup Location | Content | Extraction Method |
|-----------------|---------|-------------------|
| iTunes Backup | App data, preferences, documents | iTunes Backup Extractor tools |
| iCloud Backup | Similar to iTunes but cloud-stored | iCloud Backup Analysis tools |

### Runtime File Access Monitoring

Dynamic analysis through hooking can reveal file access patterns:

```javascript
// Example Frida script to monitor file operations
Interceptor.attach(ObjC.classes.NSFileManager["- fileExistsAtPath:"].implementation, {
    onEnter: function(args) {
        var path = ObjC.Object(args[2]).toString();
        console.log("[*] Checking file exists: " + path);
    }
});
```

## Common Storage Mechanisms and Their Locations

| Storage Type | Common Path | iOS API | Data Typically Stored |
|--------------|-------------|---------|------------------------|
| NSUserDefaults | `Library/Preferences/[BundleID].plist` | `UserDefaults.standard` | App settings, small data |
| CoreData | `Documents/` or `Library/` | `NSPersistentContainer` | Structured app data |
| SQLite | Various locations | `sqlite3_*` functions | Relational data |
| Keychain | System keychain database | `SecItem*` functions | Credentials, tokens |
| Plist files | Various locations | `PropertyListEncoder` | Configuration, serialized objects |
| Flat files | Usually in `Documents/` | `FileManager` methods | User documents, media |

## Security Vulnerability Analysis

Knowledge of the filesystem hierarchy helps identify common security issues:

```mermaid
graph TD
    A["Common File-Related Vulnerabilities"] --> B["Insecure Data Storage"]
    A --> C["Insufficient Transport Security"]
    A --> D["Insecure Backup Storage"]
    A --> E["Sensitive Data in Logs"]
    
    B --> B1["NSFileProtectionNone for sensitive data"]
    B --> B2["Plaintext credentials in preferences"]
    B --> B3["Hardcoded secrets in binaries"]
    
    C --> C1["Certificate data stored insecurely"]
    C --> C2["Client certificates with weak protection"]
    
    D --> D1["Sensitive files not excluded from backups"]
    D --> D2["NSURLIsExcludedFromBackupKey not set"]
    
    E --> E1["NSLog of sensitive information"]
    E --> E2["Print statements with credentials"]
```

### Key Paths for Security Vulnerability Assessment

| Vulnerability | Path to Check | What to Look For |
|---------------|---------------|------------------|
| Insecure Data Storage | `Library/Preferences/*.plist` | Plaintext credentials, tokens |
| Exposed Database Data | `Documents/*.sqlite` or `Library/*.sqlite` | Unencrypted sensitive information |
| Backup-included Sensitive Data | Any files without backup exclusion flag | Financial data, personal information |
| Unprotected Temporary Files | `tmp/` directory | Session data, processing information |
| Weak Custom Encryption | Custom data files | Implementation flaws in protection |

## Summary

The iOS filesystem hierarchy provides a structured environment where applications operate within strictly controlled sandboxes. For reverse engineers, understanding this structure is essential for:

1. Locating application binaries for static analysis
2. Finding and extracting data files that may contain sensitive information
3. Identifying potential security vulnerabilities related to file storage
4. Monitoring file operations during dynamic analysis

Mastering the iOS filesystem hierarchy gives reverse engineers the foundation needed to effectively analyze iOS applications, extract critical information, and identify security weaknesses in how apps store and manage data.

---

