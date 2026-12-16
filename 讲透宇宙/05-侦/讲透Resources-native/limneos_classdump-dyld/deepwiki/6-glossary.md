<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ParsingFunctions.m](ParsingFunctions.m)
- [ent.plist](ent.plist)
- [main.xm](main.xm)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This page provides precise technical definitions for core concepts, runtime structures, file formats, build artifacts, and configuration tokens referenced throughout `classdump-dyld`. Each term bridges high-level reverse engineering terminology with its specific implementation entities and code pointers within the codebase.

---

## 1. Mach-O
Mach-O (Mach Object) is the standard file format for executables, object code, shared libraries, dynamic libraries (`.dylib`), bundles (`.bundle`), and frameworks (`.framework`) on macOS and iOS. `classdump-dyld` operates exclusively on Mach-O binaries, whether they reside physically on disk or are mapped directly inside the shared cache (`readme.md:50-56`, `readme.md:114-116`). The engine verifies file validity using format checks [readme.md:114]().

```mermaid
graph TD
    A["Mach-O File"] --> B["Header Check"]
    B --> C["isMachOExecutable / is64BitMachO"]
    C --> D["parseImage"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Mach-O Processing Pipeline.*

**Sources:** `readme.md:50-56`, `readme.md:114-116`

---

## 2. dyld_shared_cache
The `dyld_shared_cache` is a monolithic file maintained by iOS and macOS (`/System/Library/Caches/com.apple.dyld/dyld_shared_cache_*`) that combines hundreds of system dynamic libraries into a single pre-linked, pre-mapped region. This optimization reduces launch times and memory overhead. `classdump-dyld` maps the shared cache directly into memory via `_cacheData` and `_cacheHead`, iterating through individual images (`-c` flag) without requiring manual disk extraction (`readme.md:50-54`, `main.xm:24-25`).

```mermaid
graph TD
    A["dyld_shared_cache"] --> B["_cacheData / _cacheHead"]
    B --> C["cache_header Parsing"]
    C --> D["Per-Image Iteration parseImage"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Shared Cache Traversal Workflow.*

**Sources:** `readme.md:50-54`, `main.xm:24-25`

---

## 3. Logos and `.xm` Files
Logos is a preprocessor extension framework created by the jailbreak development community (Theos) that simplifies Objective-C hooking and method manipulation. In `classdump-dyld`, source files utilize the `.xm` extension (such as `main.xm` and `classdumpdyldlib.xm`), blending standard C/C++, Objective-C runtime functions (`objc_copyClassNamesForImage`), and Logos syntax directives [main.xm:1-1604]()].

**Sources:** `main.xm:1-83`, `readme.md:1-138`

---

## 4. Theos
Theos is a cross-platform build system tailored for building jailbroken iOS and macOS applications, tweaks, command-line tools, and libraries. `classdump-dyld` uses Theos makefiles (`Makefile`, `common.mk`) to configure architectures, link flags (`-segalign`), and package Debian archives (`.deb`) [readme.md:1-137]().

**Sources:** `readme.md:1-138`

---

## 5. Cycript
Cycript is a runtime scripting engine that combines JavaScript syntax with Objective-C and C++. `classdump-dyld` provides integration via an injectable library (`libclassdumpdyld.dylib`), exposing C-exported functions (`dumpClass`, `dumpBundle`, `dumpBundleForClass`) that can be invoked dynamically within any injected process (e.g., `SpringBoard`) [readme.md:7-43]().

```mermaid
graph TD
    A["Cycript Console"] -->|@import net.limneos.classdumpdyld| B["libclassdumpdyld.dylib"]
    B --> C["dumpClass"]
    B --> D["dumpBundle"]
    B --> E["dumpBundleForClass"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Cycript Integration & API Mapping.*

**Sources:** `readme.md:7-43`

---

## 6. Type Encodings & `NSMethodSignature` Extensions
Objective-C runtime type encodings represent variable types, method return types, and arguments as concise strings (e.g., `v@:@`). Because standard `NSMethodSignature` does not natively parse complex unions or inline C structs, `classdump-dyld` implements a category `NSMethodSignature (classdump_dyld_helper)` in `ParsingFunctions.m` to preprocess, normalize, and reconstitute these type signatures [ParsingFunctions.m:9-120]().

```mermaid
graph TD
    A["Raw Type Encoding String"] --> B["cd_signatureWithObjCTypes"]
    B --> C["Regex Union / Struct Masking"]
    C --> D["Standard signatureWithObjCTypes"]
    D --> E["cd_getArgumentTypeAtIndex"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 4: Type Encoding Parsing Flow.*

**Sources:** `ParsingFunctions.m:9-120`

---

## 7. `SCD_Struct_` and `SCD_Union_`
When the header generator encounters anonymous structs, nested unions, or unknown composite types embedded in method signatures or properties, it synthesizes unique identifier names prefixed with `SCD_Struct_` or `SCD_Union_` to ensure valid C/C++ header compilation [ParsingFunctions.m:1-120]().

**Sources:** `ParsingFunctions.m:1-120`

---

## 8. Forbidden Classes and Paths
To prevent infinite recursion during recursive filesystem and image scans (such as traversing `/dev`, `/bin`, or self-referential bundles) and to filter out volatile runtime classes, `classdump-dyld` uses dynamic exclusion arrays built via `generateForbiddenClassesArray` and `generateForbiddenPathsArray` [main.xm:117-142]().

**Sources:** `main.xm:117-142`

---

## 9. `platform-application` and Entitlements
Entitlements (`ent.plist`) define security privileges required by executable tools and injectable libraries running on iOS. The `platform-application` entitlement (alongside `com.apple.private.skip-library-validation`) grants the tool system-level permissions required to inspect sandboxed applications, inject into system daemons, and load unverified dylibs [ent.plist:1-19]().

```json
{
  "platform-application": true,
  "com.apple.private.skip-library-validation": true
}
```

**Sources:** `ent.plist:1-19`