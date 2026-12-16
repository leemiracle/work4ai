<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iphoneos/classdump-dyld](iphoneos/classdump-dyld)
- [readme.md](readme.md)

</details>



`classdump-dyld` is an advanced Objective-C runtime inspection and header generation utility [readme.md:46-50](). It parses Mach-O binaries, frameworks, system bundles, or the entire system `dyld_shared_cache` directly without requiring manual extraction of binaries from protected caches [readme.md:50-52](). 

Sources: `[readme.md:46-52]()`

## What classdump-dyld Is and What It Produces

The tool bridges the gap between binary analysis and runtime metadata extraction. It inspects Objective-C runtime structures—such as classes, categories, methods, properties, ivars, and protocols—translating type encodings into compilable header files [readme.md:65-66](). It produces standard Objective-C `.h` files, structured import dependencies, generated symbol lists via `-g`, and consolidated `-Structs.h` definitions [readme.md:65-66]().

Sources: `[readme.md:65-66]()`

## Supported Platforms

`classdump-dyld` supports 32-bit and 64-bit Mach-O executables [readme.md:48]() across iOS 5.x through iOS 8.x devices and Mac OS X 10.8+ environments [readme.md:132-134](). It handles binaries physically stored on disk as well as those mapped inside the `dyld_shared_cache` [readme.md:54-56]().

Sources: `[readme.md:48-56]`, `[readme.md:132-134]()`

## The Two Deliverables

The codebase compiles into two distinct software artifacts:
1. **Command-Line Interface (CLI) Tool (`classdump-dyld`)**: A standalone executable supporting recursive directory sweeps, single-class targeting, and whole-cache mass dumps [readme.md:54-56]().
2. **Injectable Library (`libclassdumpdyld.dylib`)**: A dynamic library (`/usr/lib/libclassdumpdyld.dylib`) designed for in-process injection and runtime extraction via `dlopen`/`dlsym` or interactive environments like Cycript [readme.md:9-17]().

Sources: `[readme.md:9-17]`, `[readme.md:54-56]()`

### System Architecture Overview

```mermaid
graph TD
    User[UserCommandOrScript] --> CLI[CLIExecutable classdump-dyld]
    User --> Dylib[InjectableLibrary libclassdumpdyld.dylib]
    
    CLI --> Engine[CoreParsingEngine parseImage]
    Dylib --> Engine
    
    Engine --> Disk[FilesystemOutputDir .h and Structs.h]

    sub:classdump-dyld-System
    class User,CLI,Dylib,Engine,Disk text
```
Sources: `[readme.md:9-17]`, `[readme.md:50-56]()`

### Deliverable Execution Pathways

```mermaid
graph TD
    CLI_Mode["CLI Tool (main.xm)"] -->| "-c, -r, -j flags" | Parse["parseImage / dyld Shared Cache"]
    Dylib_Mode["Injectable Dylib (classdumpdyldlib.xm)"] -->| "dumpClass / dumpBundle" | Cycript["Cycript Helper (classdumpdyld.cy)"]
    
    Parse --> Output["Generated Headers & Symbols"]
    Cycript --> Output

    sub:Execution-Paths
    class CLI_Mode,Dylib_Mode,Parse,Cycript,Output text
```
Sources: `[readme.md:9-43]`, `[readme.md:75-110]()`

## Child Pages

For comprehensive details on installation, prebuilt artifacts, and execution options, refer to the child pages:
- [Getting Started & CLI Usage](#1.1) — Detailed command-line flags (`-o`, `-r`, `-c`, `-j`, `-g`, `-h`, `-b`, `-u`, `-s`, `-D`, `-e`, `-a`) and usage examples [readme.md:80-110]().
- [Runtime Injection with Cycript](#1.2) — In-process extraction using `libclassdumpdyld.dylib`, C APIs (`dumpClass`, `dumpBundle`, `dumpBundleForClass`), and the `classdumpdyld.cy` helper script [readme.md:9-43]().

Sources: `[readme.md:9-43]`, `[readme.md:80-110]()`

---

