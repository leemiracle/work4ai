<!-- source: DeepWiki mcp.deepwiki.com · repo iosre/iOSAppReverseEngineering · extra page iOS File Types · fetched 2026-11-16 -->

# iOS File Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOSAppReverseEngineering.pdf](iOSAppReverseEngineering.pdf)

</details>



## Purpose and Scope

This document provides an overview of the various file types encountered when reverse engineering iOS applications. Understanding these file types is essential for identifying and analyzing different components of an iOS app, extracting useful information, and determining appropriate reverse engineering approaches. This knowledge forms a critical foundation before proceeding to the tools and techniques covered in later sections.

## Application Bundle Structure

An iOS application (.ipa file) is essentially a zip archive with a specific directory structure. When extracted, it reveals multiple file types that serve different purposes.

```mermaid
flowchart TD
    A["IPA File (.ipa)"] --> B["Payload Directory"]
    B --> C["Application Bundle (.app)"]
    C --> D["Binary Executable (Mach-O)"]
    C --> E["Resource Files"]
    C --> F["Property Lists (.plist)"]
    C --> G["NIB/XIB/Storyboard Files"]
    C --> H["Asset Catalogs (.car)"]
    C --> I["Frameworks Directory"]
    I --> J["Embedded Frameworks (.framework)"]
```

## Mach-O Binary Files

The Mach-O (Mach Object) file format is the native executable format used in iOS. It contains the compiled code of the application and is the primary target for most reverse engineering efforts.

### Mach-O Structure

```mermaid
flowchart TD
    A["Mach-O Binary"] --> B["Header"]
    A --> C["Load Commands"]
    A --> D["Data Segments"]
    B --> B1["Magic Number"]
    B --> B2["CPU Type"]
    B --> B3["File Type"]
    C --> C1["LC_SEGMENT/LC_SEGMENT_64"]
    C --> C2["LC_SYMTAB"]
    C --> C3["LC_DYSYMTAB"]
    C --> C4["LC_LOAD_DYLIB"]
    D --> D1["__TEXT Segment"]
    D --> D2["__DATA Segment"]
    D --> D3["__LINKEDIT Segment"]
    D1 --> D1A["__text section (code)"]
    D1 --> D1B["__cstring section (strings)"]
    D2 --> D2A["__data section"]
    D2 --> D2B["__objc_* sections"]
```

### Mach-O Types

| Type | Description | Relevance to Reverse Engineering |
|------|-------------|----------------------------------|
| Executable | The main application binary | Contains application logic, methods, and functions |
| Dylib | Dynamic library | Shared code that can be loaded by multiple applications |
| Bundle | Loadable code that isn't linked | Plugins and extensions |
| Framework | Package containing dylib and resources | Modular code organizations |
| Fat Binary | Contains multiple architectures | May need to be thinned to specific architecture |

### Mach-O Segments and Sections

```mermaid
flowchart TD
    A["Mach-O Binary Structure"] --> B["__TEXT Segment"]
    A --> C["__DATA Segment"]
    A --> D["__OBJC Segment"]
    
    B --> B1["__text (Executable Code)"]
    B --> B2["__stubs (Jump Table)"]
    B --> B3["__stub_helper"]
    B --> B4["__cstring (String Constants)"]
    B --> B5["__const (Constants)"]
    
    C --> C1["__data (Initialized Variables)"]
    C --> C2["__la_symbol_ptr (Lazy Symbol Pointers)"]
    C --> C3["__nl_symbol_ptr (Non-Lazy Symbol Pointers)"]
    
    D --> D1["__objc_classlist (ObjC Classes)"]
    D --> D2["__objc_protolist (ObjC Protocols)"]
    D --> D3["__objc_imageinfo (ObjC Image Info)"]
    D --> D4["__objc_selrefs (Method Selectors)"]
    D --> D5["__objc_methname (Method Names)"]
    
    B1 --> E["Contains Swift/ObjC compiled functions"]
    D1 --> F["OBJC_CLASS_$_ClassName structures"]
    D5 --> G["Strings like viewDidLoad, applicationDidFinishLaunching"]
```

## Property List Files (.plist)

Property lists store serialized objects in a structured format. They're used extensively for configuration and settings in iOS applications.

### Key Property Lists

| File Name | Purpose | Key Information for RE |
|-----------|---------|------------------------|
| Info.plist | Application metadata | Bundle ID, version, required capabilities |
| entitlements.plist | App capabilities | Permissions, app groups, keychain access |
| *-Info.plist | Framework metadata | Version info, dependencies |
| Root.plist | Settings bundle | User-configurable options |

```mermaid
flowchart LR
    A["Property List (.plist)"] --> B["XML Format"]
    A --> C["Binary Format"]
    B --> D["Human-readable"]
    C --> E["Requires conversion"]
    D --> F["Direct inspection"]
    E --> G["plutil -convert xml1"]
```

### Info.plist Key Structure

```mermaid
flowchart TD
    A["Info.plist Keys"] --> B["CFBundleIdentifier"]
    A --> C["CFBundleVersion"]
    A --> D["UIRequiredDeviceCapabilities"]
    A --> E["LSRequiresIPhoneOS"]
    A --> F["NSAppTransportSecurity"]
    A --> G["UIBackgroundModes"]
    
    B --> B1["com.example.appname"]
    C --> C1["1.2.3"]
    D --> D1["armv7, location, gps"]
    E --> E1["true"]
    F --> F2["NSAllowsArbitraryLoads"]
    G --> G1["audio, location, fetch"]
    
    F2 --> F3["ATS bypass for HTTP traffic"]
    G1 --> G2["Background execution capabilities"]
```

## NIB/XIB/Storyboard Files

These files define user interface elements and layouts. They are compiled from XML formats (.xib, .storyboard) into binary formats (.nib) for use in the application.

```mermaid
flowchart TD
    A["UI Files"] --> B["XIB Files (.xib)"]
    A --> C["Storyboard Files (.storyboard)"]
    A --> D["Compiled NIB Files (.nib)"]
    B --> E["XML Format Interface Builder files"]
    C --> F["Multiple scenes and segues"]
    D --> G["Binary Format UI definitions"]
    
    E --> H["ibtool for decompilation"]
    F --> H
    G --> H
```

## Asset Catalog Files (.car)

Asset catalogs contain images and other media resources for the application. These are compiled binary files that require specific tools for extraction.

```mermaid
flowchart LR
    A["Asset Catalog (.car)"] --> B["Images"]
    A --> C["Colors"]
    A --> D["Data Sets"]
    A --> E["AR Resources"]
    
    B --> F["Multiple resolutions (@2x, @3x)"]
    C --> G["Named colors"]
    
    A --> H["Requires extraction tools"]
    H --> I["acextract or cartool"]
```

## Database Files

### SQLite Databases (.sqlite, .db)

iOS applications often use SQLite for data storage. These files contain structured data in tables.

```mermaid
flowchart TD
    A["SQLite Database"] --> B["Table Structure"]
    A --> C["Indices"]
    A --> D["Data Records"]
    A --> E["WAL Files (.sqlite-wal)"]
    A --> F["SHM Files (.sqlite-shm)"]
    
    B --> G["Schema information"]
    D --> H["Application data"]
    E --> I["Write-ahead logging"]
```

### Core Data Files

Files used by Apple's Core Data framework, often built on top of SQLite.

```mermaid
flowchart LR
    A["Core Data Storage"] --> B["SQLite store (.sqlite)"]
    A --> C["Binary store (.bin)"]
    A --> D["XML store (.xml)"]
    
    B --> E["Database with tables per entity"]
    C --> F["Serialized object graph"]
    D --> G["Human-readable but large"]
```

## Secure Storage Files

### Keychain Data

The iOS Keychain stores sensitive information like passwords and certificates.

```mermaid
flowchart LR
    A["Keychain Items"] --> B["Passwords"]
    A --> C["Certificates"]
    A --> D["Keys"]
    A --> E["Identities"]
    
    B --> F["Service name & account"]
    C --> G["Certificate data"]
    D --> H["Cryptographic keys"]
    
    A --> I["Encrypted in device keychain"]
    I --> J["Accessible in jailbroken devices"]
```

### Data Protection Files

Files protected by iOS Data Protection classes.

| Protection Class | Description | File Availability |
|------------------|-------------|-------------------|
| NSFileProtectionComplete | Encrypted when device locked | Only when unlocked |
| NSFileProtectionCompleteUnlessOpen | Can remain open when lock | Accessible to background processes |
| NSFileProtectionCompleteUntilFirstUserAuthentication | Protected until first unlock | Available after first unlock until reboot |
| NSFileProtectionNone | No special protection | Always accessible |

## Web and Network-Related Files

### Binary Cookie Files (.binarycookies)

These files store HTTP cookies used by applications.

```mermaid
flowchart TD
    A["Binary Cookies File"] --> B["Cookie Header"]
    A --> C["Page Header"]
    A --> D["Cookie Records"]
    
    B --> E["Magic value cook"]
    C --> F["Number of cookies"]
    D --> G["Domain, path, name, value"]
```

### Network Cache Files

Cache files containing network responses.

```mermaid
flowchart TD
    A["Network Cache Files"] --> B["Response Cache"]
    A --> C["Image Cache"]
    A --> D["Web Data"]
    
    B --> E["HTTP response bodies"]
    C --> F["Cached image data"]
    D --> G["Web resources"]
```

## Application Settings and State

### UserDefaults Data

Application preferences stored by the UserDefaults system.

```mermaid
flowchart TD
    A["UserDefaults"] --> B["Property List Format"]
    B --> C["Bundle Identifier as filename"]
    B --> D["Key-Value Pairs"]
    D --> E["Application Settings"]
    D --> F["User Preferences"]
```

### State Restoration Files

Files used to preserve and restore application state.

```mermaid
flowchart LR
    A["State Restoration"] --> B["UI State"]
    A --> C["View Controller Hierarchy"]
    A --> D["Navigation Stack"]
    
    B --> E["Scroll positions, selections"]
    C --> F["Active views"]
    D --> G["Navigation history"]
```

## Files Relevant to Forensic Analysis

Several file types are particularly valuable for forensic analysis:

| File Type | Information | Forensic Value |
|-----------|-------------|----------------|
| Databases | User data, messages, settings | Contains application user data |
| Logs | Application events and errors | Activity timeline |
| Cache files | Temporary data storage | Recently accessed content |
| State files | Application state preservation | Last opened state |
| Document directory | User-created content | User-generated data |

## File Signatures and Identification

Identifying file types by their signatures (magic numbers):

| File Type | Signature (Hex) | ASCII Representation |
|-----------|----------------|-------|
| Mach-O 32-bit | 0xFEEDFACE | ÎÊï© |
| Mach-O 64-bit | 0xFEEDFACF | ÎÊïÏ |
| Mach-O Fat Binary | 0xCAFEBABE | Êþºü |
| Property List (binary) | 0x62706C6973 | bplist |
| SQLite Database | 0x53514C6974 | SQLit |
| PNG Image | 0x89504E47 | ‰PNG |
| JPEG Image | 0xFFD8FF | ÿØÿ |

## Tools for File Analysis

Different file types require specific tools for proper analysis:

| File Type | Recommended Tools | Purpose |
|-----------|-------------------|---------|
| Mach-O | otool, class-dump, IDA Pro, Hopper | Binary analysis |
| Property Lists | plutil, Xcode | Configuration examination |
| SQLite | sqlite3, DB Browser for SQLite | Database inspection |
| NIB/Storyboard | ibtool | Interface analysis |
| Asset Catalogs | acextract, cartool | Resource extraction |
| Keychain | keychain-dumper | Sensitive data extraction |

## Summary

Understanding iOS file types is fundamental to effective reverse engineering. Each file type contains different information and requires specific tools and approaches for analysis. By recognizing these file types and understanding their purpose, reverse engineers can more efficiently extract relevant information and gain insights into application functionality and security mechanisms.

For information about how these files are organized in the iOS filesystem, see [iOS Filesystem Hierarchy](#2.1.1).

---

