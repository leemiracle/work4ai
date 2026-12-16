# Page: Overview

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

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CommonFunctions.m](CommonFunctions.m)
- [macosx/usr/local/bin/classdump-dyld](macosx/usr/local/bin/classdump-dyld)
- [macosx/usr/local/lib/libclassdumpdyld.dylib](macosx/usr/local/lib/libclassdumpdyld.dylib)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This page details the installation layout, prebuilt binaries provided in the `iphoneos/` and `macosx/` directories, and a complete reference of all command-line interface (CLI) flags for `classdump-dyld`. It outlines how to invoke the tool for single files, frameworks, whole directory structures, or the system `dyld_shared_cache`.

Sources: [readme.md:46-135]()

---

## Prebuilt Binaries & Directory Layout
`classdump-dyld` includes prebuilt packages for both iOS (`iphoneos/`) and macOS (`macosx/`). The binaries and libraries are typically structured under standard UNIX hierarchy paths within these packaging directories:

- **CLI Tool**: `usr/local/bin/classdump-dyld` [macosx/usr/local/bin/classdump-dyld:1-2]()
- **Injectable Dylib**: `usr/local/lib/libclassdumpdyld.dylib` [macosx/usr/local/lib/libclassdumpdyld.dylib:1-3]()

The environment supports command-line shells on iOS 5+ devices and macOS 10.8+, handling both 32-bit and 64-bit Mach-O architectures seamlessly [readme.md:48-56](), [readme.md:132-135]().

Sources: [readme.md:132-135](), [macosx/usr/local/bin/classdump-dyld:1-2](), [macosx/usr/local/lib/libclassdumpdyld.dylib:1-3]()

---

## Command Line Interface (CLI) Reference
The tool can be invoked against a single filename, framework, or recursively via source paths [readme.md:75-78]().

### Basic Syntax
```bash
classdump-dyld [<options>] <filename|framework>
classdump-dyld [<options>] -r <sourcePath>
```

### Options Breakdown

| Flag | Category | Description |
| :--- | :--- | :--- |
| `-o <outputdir>` | Output | Save generated header files to the specified directory path [readme.md:88-89](). Required for mass dumping operations (`-c`, `-r`) [readme.md:95-97](). |
| `-r <sourcepath>` | Mass Dumping | Recursively search and dump any compatible Mach-O file found within the given path [readme.md:97](). |
| `-c` | Mass Dumping | Dump all images found in the system `dyld_shared_cache` [readme.md:96](). |
| `-j <className>` | Single Class | Dump only the specified class name (incompatible with `-c` or `-r`) [readme.md:91-93](). May also pull in required/imported headers. |
| `-g` | Structure | Generate symbol names alongside the headers [readme.md:83](). |
| `-h` | Structure | Create a nested `"Headers"` directory inside the output path to place generated headers [readme.md:84](). |
| `-b` | Structure | Replicate the original directory structure inside the output directory [readme.md:85](). |
| `-u` | Structure | Use flat header imports (`"Header.h"` instead of `<frameworkName/Header.h>`) [readme.md:86](). |
| `-s` | Mass Dumping | Skip header files that already exist in the target output directory during a recursive dump [readme.md:98](). |
| `-D` | Miscellaneous | Enable verbose debug printing for troubleshooting extraction errors [readme.md:100-101](). |
| `-e` | Miscellaneous | dlopen 32-bit executables instead of injecting them (iOS 5+, skips 64-bit binaries) [readme.md:102](). |
| `-a` | Miscellaneous | Include `'Applications'` directories during a recursive dump (skipped by default) [readme.md:103](). |
| `-x` | Miscellaneous | Extended execution or target architecture specifier flag. |

Sources: [readme.md:75-110]()

---

## Practical Examples

Here are common usage patterns for `classdump-dyld`:

```bash
# Example 1: Dump a specific framework
classdump-dyld -o outdir /System/Library/Frameworks/UIKit.framework

# Example 2: Dump a system daemon or executable
classdump-dyld -o outdir /usr/libexec/backboardd

# Example 3: Mass-dump all images residing in the dyld_shared_cache
classdump-dyld -o outdir -c

# Example 4: Recursively dump all binaries under /Applications
classdump-dyld -o outdir -r /Applications

# Example 5: Mass-dump almost everything on the device (root filesystem + shared cache)
classdump-dyld -o outdir -r / -c
```

Sources: [readme.md:104-110]()

---

## CLI Execution Architecture Flow

The following diagram illustrates how command-line options are received, validated via Mach-O inspection functions, and dispatched to image parsing routines.

```mermaid
graph TD
    User[""UserInvocation""] --> Main[""main.xm:main()""]
    Main --> CheckExec[""CommonFunctions.m:isMachOExecutable()""]
    Main --> Check64[""CommonFunctions.m:is64BitMachO()""]
    Main --> CheckDisk[""CommonFunctions.m:fileExistsOnDisk()""]
    Main --> GenForbidden[""CommonFunctions.m:generateForbiddenClassesArray()""]
    CheckExec --> Dispatch[""parseImage()""]
    Check64 --> Dispatch
    CheckDisk --> Dispatch
    GenForbidden --> Dispatch
```

Sources: [readme.md:75-110](), [CommonFunctions.m:17-68](), [CommonFunctions.m:94-114]()

---

# Page: Runtime Injection with Cycript

# Runtime Injection with Cycript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classdumpdyldlib/classdumpdyld.cy](classdumpdyldlib/classdumpdyld.cy)
- [classdumpdyldlib/classdumpdyldlib.xm](classdumpdyldlib/classdumpdyldlib.xm)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This page details the runtime injection capabilities provided by `libclassdumpdyld.dylib` and its integration with Cycript via the helper script `classdumpdyld.cy`. This mechanism allows developers to dump Objective-C classes, bundles, and frameworks directly inside a running target process (such as `SpringBoard` or any sandboxed application) without needing to extract binaries from the `dyld_shared_cache` statically [readme.md:9-22]().

---

## 1. Architecture and Loading Mechanism

The injectable library `libclassdumpdyld.dylib` is designed to be loaded dynamically into a target process address space [readme.md:9](). Once injected via environment variables (`DYLD_INSERT_LIBRARIES`) or loaded explicitly via `dlopen`, it exposes a set of C-compatible runtime functions [readme.md:9-17]().

In Cycript, this loading sequence is automated by importing the module `net.limneos.classdumpdyld`, which executes a `dlopen` call on `/usr/lib/libclassdumpdyld.dylib` with `RTLD_NOW` [readme.md:28](), [classdumpdyldlib/classdumpdyld.cy:12]().

```mermaid
graph TD
    UserREPL[""Cycript REPL / App Injection""] -->| "@import net.limneos.classdumpdyld" | CycriptModule["""classdumpdyld.cy"""]
    CycriptModule -->| "dlopen(/usr/lib/libclassdumpdyld.dylib, RTLD_NOW)" | SharedLibrary["""libclassdumpdyld.dylib"""]
    SharedLibrary -->| "dlsym binding" | ExportedSymbols["""dumpClass / dumpBundle / dumpBundleForClass"""]
```
Sources: [readme.md:9-28](), [classdumpdyldlib/classdumpdyld.cy:12-22]()

---

## 2. Exported C API Functions

`libclassdumpdyld.dylib` exports three primary C functions using `extern "C"` linkage, enabling foreign function interfaces (FFI) like Cycript to resolve them via `dlsym` [readme.md:13-17](), [classdumpdyldlib/classdumpdyld.cy:14-16]():

| Function Signature | Description |
| :--- | :--- |
| `extern "C" NSString * dumpClass(Class *aClass);` | Dumps headers for a single specified `Class` [readme.md:13]() |
| `extern "C" NSString * dumpBundle(NSBundle *aBundle);` | Dumps all classes and headers associated with a given `NSBundle` instance [readme.md:15]() |
| `extern "C" NSString * dumpBundleForClass(Class *aClass);` | Resolves the bundle or image containing `aClass` and mass-dumps its headers [readme.md:17]() |

Sources: [readme.md:13-17](), [classdumpdyldlib/classdumpdyld.cy:14-16]()

---

## 3. Cycript Helper Module (`classdumpdyld.cy`)

The `classdumpdyld.cy` script serves as the bridge between the Cycript environment and the underlying compiled library [classdumpdyldlib/classdumpdyld.cy:1-22](). 

### Script Implementation Structure
1. **Dynamic Loading:** Loads the dylib into the running process space [classdumpdyldlib/classdumpdyld.cy:12]().
2. **Function Declarations:** Declares the external C signatures for runtime resolution [classdumpdyldlib/classdumpdyld.cy:14-16]().
3. **Module Exports:** Maps the native functions to JavaScript/Cycript properties exposed through `module.exports` [classdumpdyldlib/classdumpdyld.cy:18-22]().

```javascript
dlopen("/usr/lib/libclassdumpdyld.dylib",RTLD_NOW);

extern "C" NSString *dumpBundle(NSBundle *bundle);
extern "C" NSString *dumpClass(Class klass);
extern "C" NSString *dumpBundleForClass(Class klass);

module.exports = {
	dumpBundle: dumpBundle,
	dumpClass: dumpClass,
	dumpBundleForClass: dumpBundleForClass
};
```
Sources: [classdumpdyldlib/classdumpdyld.cy:12-22]()

---

## 4. Runtime Image Resolution and Execution Flow

When a function such as `dumpClass` or `dumpBundle` is invoked via Cycript, execution transfers to `parseImage` inside `classdumpdyldlib.xm` [classdumpdyldlib/classdumpdyldlib.xm:7](). The runtime queries loaded Mach-O images using `objc_copyImageNames` and `objc_copyClassNamesForImage` to extract Objective-C metadata directly from active memory [classdumpdyldlib/classdumpdyldlib.xm:134-154]().

```mermaid
graph TD
    CycriptCall[""classdumpdyld.dumpClass(SpringBoard)""] -->|Invokes| ExportedAPI["""dumpClass() / dumpBundle()"""]
    ExportedAPI -->|Calls| ParseImageImpl["""parseImage(char *image, ...)"""]
    ParseImageImpl -->|Queries Runtime| ObjcImages["""objc_copyImageNames()"""]
    ObjcImages -->|Iterates Matches| ObjcClasses["""objc_copyClassNamesForImage()"""]
    ObjcClasses -->|Extracts Metadata| HeaderWriter["""Header File Generator"""]
```
Sources: [classdumpdyldlib/classdumpdyldlib.xm:7-154](), [classdumpdyldlib/classdumpdyldlib.xm:134-209]()

---

# Page: Core Dumping Engine

# Core Dumping Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classdumpdyldlib/classdumpdyldlib.xm](classdumpdyldlib/classdumpdyldlib.xm)
- [main.xm](main.xm)

</details>



The **Core Dumping Engine** is the central pipeline responsible for inspecting Mach-O binaries, traversing runtime images, and extracting Objective-C metadata, structures, protocols, and methods. This pipeline is shared across both primary deliverables of `classdump-dyld`: the standalone command-line interface tool and the injectable library.

For a comprehensive breakdown of the individual components that comprise this engine, refer to the child pages:
- [CLI Tool Entrypoint (main.xm)](#2.1) — Argument parsing, recursive directory sweeps, shared cache mmapping, and dispatching.
- [parseImage and Runtime Metadata Extraction](#2.2) — Dynamic image loading, runtime metadata queries, and header generation.
- [Injectable Library (classdumpdyldlib.xm)](#2.3) — Constructor initialization, in-process extraction, and C/Cycript API integrations.

---

## Pipeline Architecture Overview

The dumping engine operates by locating target images—either via file paths, directory recursion, dyld shared caches, or the active process runtime—and forwarding them to a unified parsing routine. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Command Execution"]
        Runtime["In-Process Runtime / Cycript"]
        Cache["dyld Shared Cache"]
    end

    subgraph "Code Entity Space"
        Main["main.xm:main()"]
        Lib["classdumpdyldlib.xm:constructor"]
        ListDir["main.xm:list_dir()"]
        ParseImg["parseImage()"]
        Extract["objc_copyClassNamesForImage()"]
    end

    CLI --> Main
    Runtime --> Lib
    Cache --> ListDir
    Main --> ListDir
    Main --> ParseImg
    Lib --> ParseImg
    ListDir --> ParseImg
    ParseImg --> Extract
```
*Diagram 1: Core Dumping Engine pipeline bridging high-level invocation methods to code entities.*

Sources: [main.xm:20-88](), [classdumpdyldlib.xm:115-157]()

---

## Sub-Components and Child Page Summaries

### 2.1 CLI Tool Entrypoint (`main.xm`)
The command-line tool initializes execution inside `main.xm`, where command-line flags are parsed and recursive directory traversal is managed via `list_dir` [main.xm:1-88](). When dealing with iOS system frameworks or custom root directories, it coordinates dyld shared cache parsing or falls back to standard file system scans.

For detailed information on argument handling, directory filtering rules, and shared cache parsing logic, see [CLI Tool Entrypoint (main.xm)](#2.1).

Sources: [main.xm:1-1604]()

### 2.2 `parseImage` and Runtime Metadata Extraction
At the heart of the engine is `parseImage`, which interfaces directly with the Objective-C runtime [classdumpdyldlib.xm:115-209](). It ensures libraries are loaded using `dlopen` or `dlopen_preflight`, queries class counts via `objc_copyClassNamesForImage`, and iterates through instance variables, properties, protocols, and methods to synthesize compilable header files, `-Structs.h`, and `-Symbols.h`.

For detailed information on runtime symbol querying, type encoding analysis, and header formatting, see [parseImage and Runtime Metadata Extraction](#2.2).

Sources: [classdumpdyldlib.xm:115-209]()

### 2.3 Injectable Library (`classdumpdyldlib.xm`)
The injectable library (`libclassdump-dyld.dylib`) utilizes constructor-driven entrypoints to execute dumps directly within the address space of a target host application [classdumpdyldlib.xm:1-114](). It exposes a C-based API and integrates with Cycript to allow interactive runtime class dumping.

For detailed information on constructor initialization, export definitions, and output path configuration, see [Injectable Library (classdumpdyldlib.xm)](#2.3).

Sources: [classdumpdyldlib.xm:1-114]()

---

## Control Flow & Execution Mapping

```mermaid
graph TD
    subgraph "Execution Dispatch"
        Entry["Invocation Source"]
        Filter["Target Validation & Skip Check"]
        Parse["parseImage()"]
        Write["Header File Generation"]
    end

    Entry --> Filter
    Filter --> Parse
    Parse --> Write
```
*Diagram 2: High-level control flow from invocation to disk output.*

Sources: [main.xm:88-160](), [classdumpdyldlib.xm:115-209]()

---

# Page: CLI Tool Entrypoint (main.xm)

# CLI Tool Entrypoint (main.xm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.xm](main.xm)

</details>



## Purpose and Scope

The `main.xm` file serves as the primary entrypoint for the `classdump-dyld` command-line interface (CLI) tool. It is responsible for parsing command-line arguments, managing global configuration flags (such as debug mode and iOS version detection), initializing runtime symbol resolution for `dyld`, performing recursive directory traversal via `list_dir`, and dispatching target binaries to `parseImage`. It also coordinates fallback behaviors when interacting with the dynamic linker and the dyld shared cache.

For details on how the tool maps and parses the dyld shared cache directly, see [dyld Shared Cache Traversal](#2.1.1).

Sources: [main.xm:1-27]()

---

## `main()` Initialization and Argument Processing

When executed from the shell, the binary processes various command-line flags controlling output directories, recursive scanning, header generation styles, symbol extraction, and application filtering. Global state variables such as `inDebug` and `isIOS11` are configured during this startup phase [main.xm:13-16](). 

The tool inspects whether it is running as a standalone CLI utility or via runtime injection, setting up appropriate hooks and resolving internal function pointers required to locate loaded Mach-O images.

### CLI Execution Flow

```mermaid
graph TD
    A["CLI Entrypoint"] --> B["main()"]
    B --> C["Parse Command-Line Flags"]
    C --> D["findDyldGetAllImageInfosSymbol()"]
    D --> E{"Target Specified?"}
    E -->|Directory / Path| F["list_dir()"]
    E -->|Shared Cache| G["Parse dyld_shared_cache"]
    F --> H["parseImage()"]
    G --> H
```
*Sources: [main.xm:13-83]()*, *Sources: [main.xm:88-159]()*

Sources: [main.xm:13-83]()

---

## Recursive Directory Traversal (`list_dir`)

The `list_dir` function [main.xm:88-159]() handles recursive exploration of the filesystem when searching for frameworks, bundles, and application binaries to dump. 

Key behaviors of `list_dir` include:
- Skipping symbolic links (`DT_LNK`) to prevent infinite recursion and circular loops [main.xm:106-109]().
- Applying directory filters to avoid scanning system-critical mount points like `/dev`, `/bin`, or designated output directories [main.xm:117-119]().
- Identifying bundle containers (`.app`, `.framework`, `.bundle`) and verifying path structures before passing candidate image paths to `parseImage` [main.xm:144-158]().

### Directory Traversal & Dispatch Logic

```mermaid
graph TD
    A["list_dir(dir_name)"] --> B["opendir(dir_name)"]
    B --> C{"readdir(d)"}
    C -->|Null| D["End of Directory"]
    C -->|Entry Found| E{"Is DT_LNK?"}
    E -->|Yes| C
    E -->|No| F{"Is Excluded Path /dev /bin outputDir?"}
    F -->|Yes| C
    F -->|No| G["Construct imageToPass path"]
    G --> H{"Matches .app / .framework / .bundle?"}
    H -->|Yes| I["parseImage(imageToPass)"]
    H -->|No| C
```
*Sources: [main.xm:88-159]()*

Sources: [main.xm:88-159]()*

---

## Symbol Resolution and Injection Fallback

To inspect loaded images and interact with the dynamic linker, `main.xm` implements `findDyldGetAllImageInfosSymbol` [main.xm:45-83](). This routine attempts to locate `_dyld_get_all_image_infos` via standard runtime symbol lookup (`dlsym`). 

If direct symbol resolution fails (common in restricted environments or specific iOS configurations), the function falls back to scanning loaded image names via `objc_copyImageNames` [main.xm:53-60](), utilizing MobileSubstrate helpers (`MSGetImageByName` and `MSFindSymbol`) or attempting a manual `dlopen` of `/opt/theos/lib/libsubstrate.dylib` to resolve the internal dyld structures [main.xm:61-81]().

Sources: [main.xm:45-83]()

---

## dyld Shared Cache Traversal

When operating on the dyld shared cache rather than individual file paths on disk, `main.xm` coordinates with shared cache mapping logic. 

For full technical details on how the shared cache header is parsed, how memory regions are mapped via `mmap`, and how individual images within the shared cache are iterated, see [dyld Shared Cache Traversal](#2.1.1).

Sources: [main.xm:24-27](), *[dyld Shared Cache Traversal](#2.1.1)*

---

# Page: dyld Shared Cache Traversal

# dyld Shared Cache Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iphoneos/classdump-dyld](iphoneos/classdump-dyld)
- [main.xm](main.xm)

</details>



## Purpose and Scope

This page details the implementation of dynamic linker (`dyld`) shared cache processing and image discovery within `classdump-dyld`. Specifically, it covers memory mapping of the shared cache, parsing the `cache_header`, per-image iteration, platform-specific cache path resolutions, and the runtime resolution of image information structures via `_dyld_get_all_image_infos`.

---

## Platform Cache Paths and Shared Cache Architecture

On Apple platforms (iOS, macOS, tvOS, watchOS), system frameworks are consolidated into a single prelinked file known as the `dyld_shared_cache`. `classdump-dyld` interacts with these caches to extract Objective-C runtime metadata without needing to load every individual library separately from disk when scanning system paths.

* **Cache Location on iOS:** `/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64` (or architecture-specific variants).
* **Cache Location on macOS:** `/System/Library/Caches/com.apple.dyld/dyld_shared_cache_x86_64`.

The engine maintains global pointers to track the mapped cache buffer and its header structure:

```objc
static uint8_t *_cacheData;
static struct cache_header *_cacheHead;
```
[main.xm:24-25]()

Sources: [main.xm:24-25]()

---

## Image Info Resolution (`_dyld_get_image_infos`)

To inspect loaded binaries and their load addresses, `classdump-dyld` resolves `_dyld_get_all_image_infos` or its internal equivalent `__dyld_get_all_image_infos`. This is handled dynamically via `findDyldGetAllImageInfosSymbol()` to support different OS versions and execution contexts (including the iOS Simulator).

```mermaid
graph TD
    A["findDyldGetAllImageInfosSymbol()"] --> B{"dlsym(_dyld_get_all_image_infos)"}
    B -- "Found" --> C["my_dyld_get_all_image_infos assigned directly"]
    B -- "Not Found" --> D["objc_copyImageNames()"]
    D --> E{"Search for /libdyld.dylib"}
    E -- "Found" --> F["Resolve MSGetImageByName & MSFindSymbol"]
    F --> G{"Simulator / Runtime check"}
    G -- "Fallback dlopen" --> H["dlopen /opt/theos/lib/libsubstrate.dylib"]
    H --> I["Retrieve __dyld_get_all_image_infos symbol"]
    I --> J["my_dyld_get_all_image_infos assigned via Substrate"]
```

### Implementation Details

The function first attempts a standard symbol lookup using `dlsym`:

```c
static const struct dyld_all_image_infos *(*my_dyld_get_all_image_infos)();

static void findDyldGetAllImageInfosSymbol(){
    if (dlsym(RTLD_DEFAULT,"_dyld_get_all_image_infos")){
        my_dyld_get_all_image_infos=(const struct dyld_all_image_infos*(*)(void))dlsym(RTLD_DEFAULT,"_dyld_get_all_image_infos");
    }
...
```
[main.xm:41-48]()

If the primary export is stripped or unavailable, it enumerates loaded image names via `objc_copyImageNames()` to locate `libdyld.dylib`, then uses MobileSubstrate symbols (`MSGetImageByName` and `MSFindSymbol`) to extract `__dyld_get_all_image_infos`:

```c
        unsigned int count;
        const char *dyldImage=NULL;
        const char **names=objc_copyImageNames(&count);
        for (unsigned int i=0; i<count; i++){
            if (strstr(names[i],"/libdyld.dylib")){
                dyldImage=names[i];
                break;
            }
        }
...
```
[main.xm:51-60]()

Sources: [main.xm:41-83]()

---

## Per-Image Iteration and File System Traversal

When operating in recursive traversal mode (`-r`), the CLI tool utilizes `list_dir()` to scan directories, filter out symbolic links and excluded system volumes, and identify valid application bundles, frameworks, and dynamic libraries.

```mermaid
graph TD
    A["list_dir(dir_name)"] --> B["opendir(dir_name)"]
    B --> C{"readdir(d)"}
    C -- "End of Stream" --> D["Return"]
    C -- "Entry Found" --> E{"Check d_type == DT_LNK"}
    E -- "Is Symlink" --> C
    E -- "Not Symlink" --> F{"Filter System Paths /dev /bin"}
    F -- "Excluded Path" --> C
    F -- "Valid Path" --> G["Construct imageToPass path string"]
    G --> H{"Check bundle extension .app / .framework / .bundle"}
    H -- "Match" --> I["parseImage() dispatched"]
    H -- "No Match" --> C
```

### Directory Scanning and Filtering Logic

The `list_dir()` function iterates through filesystem entries while skipping symbolic links (`DT_LNK`) and restricted directories (such as `/dev` or `/bin`):

```c
static void list_dir(const char *dir_name,BOOL writeToDisk,NSString *outputDir,BOOL getSymbols,BOOL recursive,BOOL simpleHeader,BOOL skipAlreadyFound,BOOL skipApplications){
    
    DIR * d;
    d = opendir (dir_name);
    
    if (! d) {
        return;
    }
    
    while (1) {
        struct dirent * entry;
        const char * d_name;
        
        entry = readdir (d);
        if (! entry) {
            break;
        }
        while (entry && entry->d_type == DT_LNK){
            entry = readdir (d);
        }
...
```
[main.xm:88-109]()

Once a valid file path is assembled, `list_dir` inspects the path components to ensure it targets an application, framework, or bundle before invoking `parseImage()`:

```c
                if ([[imageWithoutLastPart lastPathComponent] rangeOfString:@".app"].location!=NSNotFound  || [[imageWithoutLastPart lastPathComponent] rangeOfString:@".framework"].location!=NSNotFound || [[imageWithoutLastPart lastPathComponent] rangeOfString:@".bundle"].location!=NSNotFound){
                    NSString *skipString=[imageWithoutLastPart lastPathComponent];
                    skipString=[skipString stringByReplacingOccurrencesOfString:@".framework" withString:@""];
                    skipString=[skipString stringByReplacingOccurrencesOfString:@".bundle" withString:@""];
                    skipString=[skipString stringByReplacingOccurrencesOfString:@".app" withString:@""];
                    
                    if ([skipString isEqualToString:[imageToPass lastPathComponent]]){
                        parseImage((char *)[imageToPass UTF8String ],writeToDisk,outputDir,getSymbols,recursive,YES,simpleHeader,skipAlreadyFound,skipApplications,0);
                    }
                }
```
[main.xm:146-157]()

Sources: [main.xm:88-159]()

---

# Page: parseImage and Runtime Metadata Extraction

# parseImage and Runtime Metadata Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classdumpdyldlib/classdumpdyldlib.xm](classdumpdyldlib/classdumpdyldlib.xm)
- [main.xm](main.xm)

</details>



## Purpose and Scope
This page covers the technical implementation of `parseImage` and the runtime metadata extraction engine within `classdump-dyld`. It details how target Mach-O images are loaded via dynamic linker APIs (`dlopen`, `dlopen_preflight`), how Objective-C classes are discovered using `objc_copyClassNamesForImage`, and how runtime structures (ivars, properties, protocols, and methods) are enumerated and translated into compilable Objective-C header files, `-Structs.h`, and `-Symbols.h` files.

Sources: [main.xm:20-20](), [classdumpdyldlib/classdumpdyldlib.xm:115-115]()

---

## Image Loading and Resolution
Before metadata can be extracted from a target binary or framework, `classdump-dyld` must ensure the image is loaded into the process's address space. 

When invoked, `parseImage` receives a target image path or identifier (`char *image`) [main.xm:20-20](), [classdumpdyldlib/classdumpdyldlib.xm:115-115](). It resolves the canonical path by querying the runtime's loaded image inventory using `objc_copyImageNames` [main.xm:53-53](), [classdumpdyldlib/classdumpdyldlib.xm:135-135](). If an image is not yet fully loaded or initialized by dyld, safety mechanisms or `dlopen` / `dlopen_preflight` checks are employed to prepare the Mach-O load commands and register Objective-C metadata with the runtime.

```mermaid
graph TD
    Start["CLI/Library Entry"] --> ResolveImage["objc_copyImageNames / parseImage"]
    ResolveImage --> CheckLoaded{"Is Image Loaded?"}
    CheckLoaded -- No --> LoadImage["dlopen / dlopen_preflight"]
    CheckLoaded -- Yes --> GetClasses["objc_copyClassNamesForImage"]
    LoadImage --> GetClasses
    
    style Start fill:none,stroke:#000,stroke-width:2px
    style ResolveImage fill:none,stroke:#000,stroke-width:2px
    style CheckLoaded fill:none,stroke:#000,stroke-width:2px
    style LoadImage fill:none,stroke:#000,stroke-width:2px
    style GetClasses fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Image loading and resolution flow in `parseImage`.*

Sources: [main.xm:53-83](), [classdumpdyldlib/classdumpdyldlib.xm:134-142]()

---

## Class Enumeration via `objc_copyClassNamesForImage`
Once the target image is verified and resident in memory, `parseImage` invokes `objc_copyClassNamesForImage(image, &count)` to retrieve an array of all Objective-C class names defined within that specific image [classdumpdyldlib/classdumpdyldlib.xm:151-153]().

This approach avoids manual parsing of the `__objc_classlist` section in raw Mach-O files by leveraging the Objective-C runtime (`objc/runtime.h`), which handles slide adjustments, shared cache optimizations, and category attachments automatically.

```mermaid
graph TD
    ParseImageFunc["parseImage(char *image, ...)" ] --> CopyNames["objc_copyClassNamesForImage(image, &count)"]
    CopyNames --> HasCount{"count > 0?"}
    HasCount -- Yes --> PrintInfo["Log Class Count & Memory Status"]
    HasCount -- No --> ReturnEmpty["Return / Skip Image"]
    PrintInfo --> ClassLoop["Begin Class Iteration Loop"]
    
    style ParseImageFunc fill:none,stroke:#000,stroke-width:2px
    style CopyNames fill:none,stroke:#000,stroke-width:2px
    style HasCount fill:none,stroke:#000,stroke-width:2px
    style PrintInfo fill:none,stroke:#000,stroke-width:2px
    style ReturnEmpty fill:none,stroke:#000,stroke-width:2px
    style ClassLoop fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Runtime class enumeration workflow.*

Sources: [classdumpdyldlib/classdumpdyldlib.xm:115-156]()

---

## Runtime Metadata Enumeration
For each class name retrieved from the image, `classdump-dyld` obtains the corresponding `Class` pointer via `objc_getRequiredClass()` or `objc_getClass()`. It then inspects the class structure using standard runtime APIs:

1. **Instance Variables (Ivars)**: Enumerated using `class_copyIvarList`, extracting names, types, and offsets.
2. **Properties**: Enumerated using `class_copyPropertyList`, decoding attributes and backing atomic/nonatomic/weak modifiers.
3. **Protocols**: Enumerated using `class_copyProtocolList` for both adopted protocols and optional/required methods.
4. **Methods**: Enumerated using `class_copyMethodList` (separating instance methods from class methods), querying method types via `method_getTypeEncoding` for argument and return type reconstruction.

Sources: [classdumpdyldlib/classdumpdyldlib.xm:201-209]()

---

## Header Writing and Specialized Files (`-Structs.h` and `-Symbols.h`)
After traversing all classes, ivars, properties, protocols, and methods for an image, `classdump-dyld` serializes the findings to disk:

- **Class Headers (`.h`)**: Individual header files are written for each class, detailing superclasses, adopted protocols, properties, and method declarations.
- **`-Structs.h`**: Aggregates complex structures and unions discovered during type encoding parsing, prefixing them with `SCD_Struct_` or `SCD_Union_`.
- **`-Symbols.h`**: Captures exported symbols, global variables, or function pointers if the `-s` (`getSymbols`) flag is enabled.

Sources: [main.xm:20-20](), [classdumpdyldlib/classdumpdyldlib.xm:115-115]()

---

# Page: Injectable Library (classdumpdyldlib.xm)

# Injectable Library (classdumpdyldlib.xm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classdumpdyldlib/classdumpdyldlib.xm](classdumpdyldlib/classdumpdyldlib.xm)

</details>



## Purpose and Scope
This section details the implementation of the injectable library component of `classdump-dyld`, located at `classdumpdyldlib/classdumpdyldlib.xm` [classdumpdyldlib/classdumpdyldlib.xm:1-1570](). Unlike the command-line utility which operates externally or via auxiliary injection mechanisms, `libclassdumpdyld.dylib` is designed to be loaded directly into a target process's address space (e.g., via `dlopen` or runtime injection frameworks like Cycript). It leverages the Objective-C runtime and `dyld` structures in-process to extract class definitions, protocols, properties, and methods, writing the generated headers directly to the file system.

---

## Logging and Initialization
The injectable library establishes an in-process logging mechanism (`mylog`) that intercepts standard logging calls to assist with debugging when standard output is not readily accessible [classdumpdyldlib/classdumpdyldlib.xm:19-58](). 

The logging system attempts to write messages to `/tmp/syslog`. If `/tmp` is unavailable or read-only within the sandboxed application environment, it falls back to the application's `NSDocumentDirectory`, appending to a file named `classdump-log` [classdumpdyldlib/classdumpdyldlib.xm:35-42](). Control flags such as `inCycript` and `inDebug` govern verbosity and operational context [classdumpdyldlib/classdumpdyldlib.xm:1-3]().

```mermaid
graph TD
    Start["CDLog or NSLog Invocation"] --> CheckDebug{"inDebug or inCycript Enabled?"}
    CheckDebug -- Yes --> FormatMsg["Format Timestamp and Process Info"]
    FormatMsg --> TryTmp["Attempt write to /tmp/syslog"]
    TryTmp --> TmpSuccess{"File Open Success?"}
    TmpSuccess -- No --> FallbackDoc["Resolve NSDocumentDirectory"]
    FallbackDoc --> WriteDoc["Append to /classdump-log"]
    TmpSuccess -- Yes --> WriteTmp["Write Log Entry"]
    CheckDebug -- No --> End["Skip Logging"]
    WriteTmp --> End
    WriteDoc --> End

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [classdumpdyldlib/classdumpdyldlib.xm:1-60]()*

---

## Dyld Image Info Resolution
Because an injectable library operates inside a running process where image layouts shift dynamically, `classdumpdyldlib.xm` includes helper routines to locate internal loader structures. The `findDyldGetAllImageInfosSymbol` function attempts to locate the `_dyld_get_all_image_infos` symbol [classdumpdyldlib/classdumpdyldlib.xm:67-72]().

If direct resolution fails, it scans loaded image names via `objc_copyImageNames` to find `libdyld.dylib`, then utilizes MobileSubstrate symbols (`MSGetImageByName` and `MSFindSymbol`) to resolve `__dyld_get_all_image_infos` from the dyld image [classdumpdyldlib/classdumpdyldlib.xm:73-106]().

```mermaid
graph TD
    Entry["findDyldGetAllImageInfosSymbol"] --> TryDefault["dlsym RTLD_DEFAULT _dyld_get_all_image_infos"]
    TryDefault --> FoundDirect{"Found?"}
    FoundDirect -- Yes --> AssignDirect["Set my_dyld_get_all_image_infos"]
    FoundDirect -- No --> ScanImages["objc_copyImageNames search for libdyld.dylib"]
    ScanImages --> LoadSubstrate["dlopen libsubstrate.dylib"]
    LoadSubstrate --> FindMS["Resolve MSGetImageByName and MSFindSymbol"]
    FindMS --> GetMSImage["MSGetImageByName dyldImage"]
    GetMSImage --> FindSym["MSFindSymbol __dyld_get_all_image_infos"]
    FindSym --> AssignMS["Set my_dyld_get_all_image_infos"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [classdumpdyldlib/classdumpdyldlib.xm:67-111]()*

---

## In-Process Image Parsing (`parseImage`)
The core workhorse of the dylib is the `parseImage` function [classdumpdyldlib/classdumpdyldlib.xm:115-190](). It matches a partial or full image name against loaded runtime images using `objc_copyImageNames` [classdumpdyldlib/classdumpdyldlib.xm:134-142](). Once matched, it queries the Objective-C runtime for all class names belonging to that image via `objc_copyClassNamesForImage` [classdumpdyldlib/classdumpdyldlib.xm:153]().

### Output Path Selection
`parseImage` dynamically constructs target output directories based on whether the target image is a standalone binary, a bundle, or an OS framework [classdumpdyldlib/classdumpdyldlib.xm:174-189](). 
* It analyzes path components to detect framework structures [classdumpdyldlib/classdumpdyldlib.xm:174-184]().
* Respects flags like `addHeadersFolder` to nest outputs appropriately [classdumpdyldlib/classdumpdyldlib.xm:185]().
* Cleans up path syntax errors (such as redundant slashes) before initializing the dump loop [classdumpdyldlib/classdumpdyldlib.xm:186-189]().

```mermaid
graph TD
    NLP_Image["Target Image Name String"] --> Code_ParseImage["parseImage function"]
    Code_ParseImage --> Code_CopyImages["objc_copyImageNames"]
    Code_CopyImages --> Code_Match["Find matching image path"]
    Code_Match --> Code_ClassCount["objc_copyClassNamesForImage"]
    Code_ClassCount --> Code_PathEval["Evaluate Framework vs Bundle Structure"]
    Code_PathEval --> Code_WriteDir["Construct writeDir Path"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [classdumpdyldlib/classdumpdyldlib.xm:115-190]()*

---

# Page: Type Parsing & Header Generation

# Type Parsing & Header Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ParsingFunctions.m](ParsingFunctions.m)

</details>



## Purpose and Scope

The type parsing and header generation engine is responsible for translating low-level Objective-C runtime type encoding strings (such as `@?`, `^{objc_object=}`, or complex struct/union definitions) into clean, compilable C and Objective-C header declarations. Because the standard `NSMethodSignature` API does not natively support unions or unknown/anonymous structs, `classdump-dyld` introduces robust wrapper categories and custom parsing routines to handle these edge cases gracefully.

For details, see the child pages:
- [Type Encoding Decoder](#3.1)
- [Structs, Unions, Properties and Protocols](#3.2)

---

## Architecture Overview

The translation pipeline takes raw runtime metadata—method types, ivar encodings, and property attributes—and normalizes them into valid header syntax. The subsystem relies heavily on regular expression rewriting, custom wrapper categories on `NSMethodSignature`, and specialized helper functions defined in `ParsingFunctions.m`.

```mermaid
graph TD
    A["RawRuntimeTypeEncodings"] --> B["NSMethodSignaturecd_category"]
    A --> C["PropertyAttributesString"]
    B --> D["cd_signatureWithObjCTypes"]
    C --> E["propertyLineGenerator"]
    D --> F["cd_getArgumentTypeAtIndex"]
    E --> G["NormalizedHeaderTypes"]
    F --> G
```
Sources: [ParsingFunctions.m:9-164]()

---

## 3.1 Type Encoding Decoder

The type decoding subsystem handles the conversion of encoded runtime strings into readable types. Because standard system APIs fail when encountering unions or complex nested structures within method signatures, `classdump-dyld` implements `NSMethodSignature (classdump_dyld_helper)` to mask, manipulate, and unmask these types.

For deep technical details, common type mappings, union masking strategies, bitfields, arrays, and block/function pointer parsing, see [Type Encoding Decoder](#3.1).

```mermaid
graph TD
    Subsys["TypeEncodingSubsystem"] --> Cat["NSMethodSignaturecd_category"]
    Cat --> Sig["cd_signatureWithObjCTypes"]
    Cat --> Arg["cd_getArgumentTypeAtIndex"]
    Sig --> Mask["UnionAndStructMasking"]
    Mask --> Decode["UnmaskedRuntimeOutput"]
```
Sources: [ParsingFunctions.m:9-120]()

---

## 3.2 Structs, Unions, Properties and Protocols

Beyond basic type encodings, `classdump-dyld` must synthesize complete declarations for custom structures, unions, properties, and protocol conformances. Functions like `propertyLineGenerator` parse attribute strings, extract type encodings, manage class references, and format property declarations for output headers.

For details on `representedStructFromStruct`, `representedUnionFromUnion`, `SCD_Struct_`/`SCD_Union_` naming conventions, property line generation, protocol file building, and method line generation, see [Structs, Unions, Properties and Protocols](#3.2).

```mermaid
graph TD
    PropEngine["PropertyParsingEngine"] --> Gen["propertyLineGenerator"]
    Gen --> Attr["AttributesParser"]
    Attr --> ClassRef["classesInClassTracking"]
    Attr --> TypeConv["commonTypesNormalization"]
```
Sources: [ParsingFunctions.m:127-164]()

---

# Page: Type Encoding Decoder

# Type Encoding Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ParsingFunctions.m](ParsingFunctions.m)

</details>



The Type Encoding Decoder module is responsible for translating low-level Objective-C runtime type encodings (such as method signatures, property attribute strings, and ivar layouts) into compilable C, C++, and Objective-C header declarations. Standard foundation APIs like `NSMethodSignature` do not natively support unions or unindexed/unknown structures on input. To bypass these runtime limitations, `classdump-dyld` implements a custom category on `NSMethodSignature` and string-parsing heuristics located in `ParsingFunctions.m`.

---

## 1. `NSMethodSignature` Extension & Union Masking

Because standard runtime functions fail when encountering unions or complex nested structures inside method type encodings, `classdump-dyld` introduces `NSMethodSignature (classdump_dyld_helper)` [ParsingFunctions.m:9-120](). This category preprocesses type strings by masking unions and unknown structures into tokens that `NSMethodSignature` can safely parse, then unmasks them upon query.

```mermaid
graph TD
    A["RawObjCTypesString"] --> B["cd_signatureWithObjCTypes"]
    B --> C{ContainsParentheses}
    C -->|Yes| D["TestForFunctionOrUnion"]
    D -->|Union Detected| E["MaskAsFakeStruct"]
    D -->|Function Detected| F["PreserveFunctionTokens"]
    E --> G["CallStandardSignatureMethod"]
    F --> G
    C -->|No| G
    G --> H["NSMethodSignatureInstance"]
    
    Sources: ParsingFunctions.m:11-84
```

### Key Methods
* `+ (id)cd_signatureWithObjCTypes:(const char *)types` [ParsingFunctions.m:11-84](): Scans the input type encoding string. If it detects parentheses `(...)`, it inspects whether the block represents a function definition or a union. Unions are transformed into a disguised struct format (`{union={...}ficificifloc}`) to trick the runtime parser. It also prefixes complex structures with `^^^` to prevent parsing failures [ParsingFunctions.m:50-57]().
* `- (const char *)cd_getArgumentTypeAtIndex:(int)anIndex` [ParsingFunctions.m:86-119](): Intercepts argument type requests, strips the internal `^^^` struct flags, and reverses the union masking (`{union={...}ficificifloc}` back to `(...)`), restoring the accurate Objective-C type encoding string.

Sources: `ParsingFunctions.m:1-120`

---

## 2. Property Generation and Type Mapping

Properties require translating complex attribute strings into clean Objective-C syntax. The `propertyLineGenerator` function processes attribute lists, separating types, atomicity, memory management semantics, and accessor names.

```mermaid
graph TD
    A["propertyLineGenerator"] --> B["TrimParenthesesAndSplit"]
    B --> C["ExtractFirstAttributeType"]
    C --> D{IsObjectAtSign}
    D -->|Quoted Class Name| E["ExtractClassNameAndAddDependencies"]
    D -->|Plain @| F["SetAsIdType"]
    D -->|Primitive/Other| G["CallCommonTypes"]
    E --> H["GeneratePropertyDeclaration"]
    F --> H
    G --> H
    
    Sources: ParsingFunctions.m:129-164
```

### Key Functions
* `propertyLineGenerator(NSString *attributes, NSString *name)` [ParsingFunctions.m:129-164](): Parses property attributes retrieved from the runtime (`objc_property_t`), identifies object types, handles protocol conformance `<Protocol>`, and delegates non-object types to `commonTypes`.
* `commonTypes()` [ParsingFunctions.m:159-159](): Maps primitive encodings (such as `i`, `I`, `f`, `d`, `B`, `^v`) and complex pointers to their corresponding C type equivalents.

Sources: `ParsingFunctions.m:129-164`

---

## 3. Handling Special Encodings: Bitfields, Arrays, and Pointers

Objective-C type encodings specify layout details using single characters and modifier symbols. The decoder maps these specialized encodings to valid C language constructs:

* **Bitfields**: Encodings containing bitfield lengths (e.g., `b3`) are parsed to generate bitfield members inside structures (e.g., `unsigned int fieldName:3`).
* **Arrays**: Fixed-size arrays encoded as `[counttype]` (e.g., `[10i]`) are transformed into standard C array declarations (`int name[10]`).
* **Block Pointers**: Encodings representing blocks (`@?`) are mapped to standard block syntax or generic block pointers.
* **Function Pointers**: Encodings representing function pointers (`^?`) are decoded into generic function pointer typedefs or signatures.

Sources: `ParsingFunctions.m:1-164`

---

## 4. Architecture and Data Flow

The flow from raw runtime encoding strings to cleanly formatted header files involves preprocessing, method signature wrapping, and property line assembly.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RuntimeTypeEncodingString"]
        B["PropertyAttributesString"]
    end

    subgraph "Code Entity Space"
        A --> C["NSMethodSignature cd_signatureWithObjCTypes"]
        C --> D["ParsingFunctions.m cd_getArgumentTypeAtIndex"]
        B --> E["ParsingFunctions.m propertyLineGenerator"]
        E --> F["ParsingFunctions.m commonTypes"]
    end

    C --> G["DecodedMethodSignature"]
    D --> G
    E --> H["CompilablePropertyDeclaration"]
    F --> H

    Sources: ParsingFunctions.m:1-164
```

Sources: `ParsingFunctions.m:1-164`

---

# Page: Structs, Unions, Properties and Protocols

# Structs, Unions, Properties and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ParsingFunctions.m](ParsingFunctions.m)

</details>



This section covers the specialized parsing and header-generation mechanisms used by `classdump-dyld` to translate Objective-C runtime type encodings into clean, compilable C and Objective-C structures, unions, properties, and protocol definitions. It focuses on helper routines defined in `ParsingFunctions.m` that handle complex data representations.

---

### 1. Structs, Unions, and `SCD_Struct_` Naming

Objective-C runtime type encodings often contain anonymous or complex nested structs and unions. Because standard `NSMethodSignature` does not natively support unions or unhandled structs on input [ParsingFunctions.m:1-6](), `classdump-dyld` implements custom pre-processing logic to wrap and unwrap these types.

- **`representedStructFromStruct` & `representedUnionFromUnion`**: These functions process raw type strings, normalizing nested definitions into identifiable representations.
- **`SCD_Struct_` / `SCD_Union_` Naming**: When anonymous structs or unions are encountered, `classdump-dyld` assigns sequential identifiers prefixed with `SCD_Struct_` or `SCD_Union_` to ensure valid compilation in generated `-Structs.h` headers.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["cd_signatureWithObjCTypes"] --> B["representedStructFromStruct"]
        A --> C["representedUnionFromUnion"]
        B --> D["SCD_Struct_Prefix"]
        C --> E["SCD_Union_Prefix"]
    end

    style A fill:none,stroke:black,stroke-width:1px
    style B fill:none,stroke:black,stroke-width:1px
    style C fill:none,stroke:black,stroke-width:1px
    style D fill:none,stroke:black,stroke-width:1px
    style E fill:none,stroke:black,stroke-width:1px

    classDef default stroke:#000,fill:none;
```
*Figure 1: Struct and union normalization flow bridging type signatures to `SCD_Struct_` naming.*

Sources: `ParsingFunctions.m:1-120`

---

### 2. Property Generation (`propertyLineGenerator`)

Properties extracted from the runtime via property introspection are formatted into valid Objective-C property declarations using `propertyLineGenerator(NSString *attributes, NSString *name)` [ParsingFunctions.m:129-164]().

- **Attribute Parsing**: Trims parentheses and splits attributes by commas [ParsingFunctions.m:131-133]().
- **Type Mapping**: The first attribute component represents the type encoding [ParsingFunctions.m:134-136](). Object types (prefixed with `@`) are cleaned (e.g., `"@\"NSTimer\""` becomes `NSTimer *`) [ParsingFunctions.m:137-140]().
- **Class Collection**: If a property references a class not yet tracked, it is added to `classesInClass` [ParsingFunctions.m:141-144](). Primitives and other types are resolved using `commonTypes` [ParsingFunctions.m:159]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        P["propertyLineGenerator"] --> A["attributesComponent"]
        A --> T1["Object_Type_Check"]
        A --> T2["commonTypes"]
        T1 --> C["classesInClass_Collection"]
    end

    style P fill:none,stroke:black,stroke-width:1px
    style A fill:none,stroke:black,stroke-width:1px
    style T1 fill:none,stroke:black,stroke-width:1px
    style T2 fill:none,stroke:black,stroke-width:1px
    style C fill:none,stroke:black,stroke-width:1px

    classDef default stroke:#000,fill:none;
```
*Figure 2: Property line generation pipeline utilizing `propertyLineGenerator` and `commonTypes`.*

Sources: `ParsingFunctions.m:129-164`

---

### 3. Protocol File Construction (`buildProtocolFile`)

Protocols adopted by classes or declared independently are processed via `buildProtocolFile`. This function iterates through protocol method lists (required and optional, instance and class methods) and constructs standalone protocol header files or interface declarations containing `@protocol` blocks, property lists, and method signatures.

Sources: `ParsingFunctions.m:1-164`

---

### 4. Method Generation & Type Encoding Decoding (`generateMethodLines`)

Method signatures are generated using `generateMethodLines`, which translates runtime method lists into Objective-C syntax. To handle unions and unknown structs that `NSMethodSignature` would otherwise reject, `classdump-dyld` uses category extensions on `NSMethodSignature` [ParsingFunctions.m:9-120]():

- **`cd_signatureWithObjCTypes:`**: Encodes unions and unknown structs as temporary, non-conflicting structure placeholders (`{union={...}ficificifloc}` or `^^^`) before passing the string to the native runtime signature parser [ParsingFunctions.m:11-84]().
- **`cd_getArgumentTypeAtIndex:`**: Reverses the encoding transformation when retrieving argument types, restoring original union and struct definitions for accurate header emission [ParsingFunctions.m:86-119]().

Sources: `ParsingFunctions.m:1-120`

---

# Page: Support Utilities & Safety Mechanisms

# Support Utilities & Safety Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CommonDefines.m](CommonDefines.m)
- [CommonFunctions.m](CommonFunctions.m)

</details>



## Purpose & Scope
The support utilities and safety mechanisms in `classdump-dyld` provide the foundational checks, blocklists, macro definitions, and helper functions necessary to keep mass-dumping operations stable. When traversing the dynamic loader shared cache or inspecting arbitrary third-party and system frameworks, the tool encounters binary formats, memory constraints, and unstable Objective-C classes that can trigger segmentation faults or unhandled exceptions. This section provides a high-level overview of how `classdump-dyld` validates binaries and shields the runtime environment from crashes.

For deep technical details, see the child pages:
- [CommonFunctions: Mach-O checks, help, progress, memory guard](#4.1)
- [Forbidden Classes & Paths and Shared Defines](#4.2)

---

## 4.1. CommonFunctions: Mach-O checks, help, progress, memory guard

The codebase relies on file-level inspection routines to ensure targets are valid Mach-O executables or dynamic libraries before attempting runtime metadata extraction. Functions such as `isMachOExecutable()` and `is64BitMachO()` read file headers directly from disk [CommonFunctions.m:17-59](). Additionally, architectural queries (`arch64()`) and execution environment helpers manage memory bounds and user-facing progress reporting during heavy multi-image processing.

### Mach-O Validation & Utility Mapping

```mermaid
Title: "Mach-O Validation and Utility Flow"
graph TD
    A["FileValidation"] -->|InspectsHeader| B["isMachOExecutable"]
    A -->|VerifiesBitness| C["is64BitMachO"]
    D["ArchitectureQuery"] -->|ChecksLP64| E["arch64"]
    F["RuntimeDiagnostics"] -->|MonitorsMemory| G["print_free_memory"]
    F -->|DisplaysProgress| H["loadBar"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

For complete details on Mach-O validation, memory checks, and UI progress bars, see [CommonFunctions: Mach-O checks, help, progress, memory guard](#4.1).

Sources: `CommonFunctions.m:1-83`

---

## 4.2. Forbidden Classes & Paths and Shared Defines

To prevent crashes caused by querying classes that misbehave when accessed outside of their native execution context (such as certain UIKit extensions, WebKit components, and iWork internal style engines), `classdump-dyld` maintains dynamic blocklists. The function `generateForbiddenClassesArray` constructs this blocklist at runtime depending on the OS version and execution mode [CommonFunctions.m:94-114](). Accompanying these blocklists, `CommonDefines.m` establishes shared global variables, terminal formatting macros, and framework imports used across both the CLI tool and the injectable library [CommonDefines.m:1-36]().

### Blocklist Generation and Global State Mapping

```mermaid
Title: "Blocklist Generation and Global State Architecture"
graph TD
    A["CrashPrevention"] -->|ConstructsBlocklist| B["generateForbiddenClassesArray"]
    A -->|ExcludesPaths| C["generateForbiddenPathsArray"]
    D["GlobalExecutionState"] -->|Includes| E["CommonDefines.m"]
    E -->|TracksStructs| F["allStructsFound"]
    E -->|TracksImages| G["processedImages"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

For complete details on blocklist criteria, OS-version checks, and shared global states, see [Forbidden Classes & Paths and Shared Defines](#4.2).

Sources: `CommonFunctions.m:94-194`, `CommonDefines.m:1-37`

---

# Page: CommonFunctions: Mach-O checks, help, progress, memory guard

# CommonFunctions: Mach-O checks, help, progress, memory guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CommonFunctions.m](CommonFunctions.m)

</details>



This page documents the implementation and architecture of support utilities found in `CommonFunctions.m`. These routines provide file validation, Mach-O binary inspections, architecture detection macros, help message formatting, memory tracking (`print_free_memory`), and progress rendering (`loadBar`) to ensure stability during mass class-dumping operations.

---

## Mach-O Validation and Architecture Inspection

Before attempting to parse an image or binary, `classdump-dyld` validates target paths using low-level file stream operations and Mach-O header evaluations.

### Binary Verification Functions
- `isMachOExecutable(const char *image)`: Opens the target file path in binary read mode (`"rb"`), reads the leading `mach_header_64` struct, and evaluates whether `machHeader.filetype` equals `MH_EXECUTE` [CommonFunctions.m:17-39](). If the file cannot be opened or reading fails, it safely returns `NO`.
- `is64BitMachO(const char *image)`: Inspects the magic number in the binary header by reading `mach_header_64`. It determines 64-bit compliance via `machHeader.magic != MH_MAGIC` [CommonFunctions.m:41-59]().
- `fileExistsOnDisk(const char *image)`: Performs a basic file existence check using `fopen` with `"r"` [CommonFunctions.m:61-68]().
- `arch64()`: Evaluates the compilation environment using the preprocessor macro `__LP64__` to return whether the running binary is compiled for 64-bit architectures [CommonFunctions.m:70-83]().

```
Title: MachO Inspection Data Flow
graph TD
    A["Caller Input: image path"] --> B{"fileExistsOnDisk"}
    B -- "Exists" --> C["isMachOExecutable"]
    B -- "Missing" --> D["Return NO"]
    C --> E["fopen(image, rb)"]
    E --> F["fread(mach_header_64)"]
    F --> G{"machHeader.filetype == MH_EXECUTE?"}
    G -- "Yes" --> H["Return YES"]
    G -- "No" --> I["Return NO"]
```
Sources: `CommonFunctions.m:17-83`

---

## UI, Help, Progress, and Memory Guards

`CommonFunctions.m` houses routine text-formatting and process-monitoring helpers used by the CLI tool (`main.xm`) and injectable library (`classdumpdyldlib.xm`). 

### Key Functions
- `copyrightMessage`: Prints version and author copyright headers to standard output.
- `printHelp`: Outputs CLI usage instructions, listing options such as `-o`, `-r`, `-c`, `-j`, `-g`, `-h`, `-b`, `-u`, `-s`, `-D`, `-e`, `-a`, and `-x`.
- `print_free_memory`: Queries the current task or system memory footprint to prevent out-of-memory panics during massive shared-cache dumps.
- `loadBar`: Renders a text-based progress bar in the terminal to visualize class and image processing completion ratios.

```
Title: Utility Routing and Execution Flow
graph TD
    subgraph "CLI / Library Interface"
        CLI["main.xm / classdumpdyldlib.xm"]
    end
    subgraph "CommonFunctions.m"
        CF1["printHelp"]
        CF2["copyrightMessage"]
        CF3["print_free_memory"]
        CF4["loadBar"]
    end
    CLI -->|"Show Usage"| CF1
    CLI -->|"Initialize UI"| CF2
    CLI -->|"Monitor RSS"| CF3
    CLI -->|"Update Terminal"| CF4
```
Sources: `CommonFunctions.m:1-430`

---

# Page: Forbidden Classes & Paths and Shared Defines

# Forbidden Classes & Paths and Shared Defines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CommonDefines.m](CommonDefines.m)
- [CommonFunctions.m](CommonFunctions.m)

</details>



## Purpose and Scope
This page details the implementation of safety mechanisms and shared global states within `classdump-dyld`. Specifically, it covers the rationale and implementation of blocklists (`generateForbiddenClassesArray` and `generateForbiddenPathsArray`) which prevent crashes during runtime introspection of third-party applications and system frameworks. It also documents core macros, shared includes, and global runtime tracking variables defined in `CommonDefines.m`.

---

## 1. The Role and Mechanics of Blocklists

During mass-dumping operations—particularly when running recursively or injecting into foreign processes— ciertos classes and paths trigger fatal exceptions, infinite loops, or segmentation faults if their metadata or methods are inspected via the Objective-C runtime. 

To maintain stability, `classdump-dyld` maintains dynamic blocklists implemented via `generateForbiddenClassesArray` [CommonFunctions.m:94-194] and associated global variables [CommonFunctions.m:1-2].

### Classification of Forbidden Classes
The blocklist handles several distinct classes of hazardous symbols:
1. **Legacy Application Containers:** Pre-iOS 7 application wrappers (`SBApplication`, `SBSMSApplication`, etc.) [CommonFunctions.m:101-108].
2. **Recursive Traversal Hazards:** Classes that cause infinite loops or cyclic dependencies when parsed recursively (`UIScreen`, `UICollectionViewData`) [CommonFunctions.m:110-113].
3. **iWork and Graphics Rendering Engines:** Heavy document-rendering frameworks (Keynote, Pages, Numbers styling classes) which frequently crash when their property lists or style structs are enumerated outside their native application context (`KNSlideStyle`, `TSWPParagraphStyle`, `TSCH3DGLRenderProcessor`) [CommonFunctions.m:115-140].
4. **Font and Hardware Controllers:** Classes interfacing directly with hardware graphics contexts, core text, or audio controller state machines (`UIFont`, `NSFont`, `UICTFont`, `MPMusicPlayerController`) [CommonFunctions.m:141-194].

```mermaid
graph TD
    A["generateForbiddenClassesArray"] --> B["PriorToiOS7Checks"]
    A --> C["IsRecursiveChecks"]
    A --> D["iWorkStyleClasses"]
    A --> E["RenderingAndFontClasses"]
    
    B --> B1["SBApplication [CommonFunctions.m:103-106]()"]
    C --> C1["UIScreen [CommonFunctions.m:111]()"]
    C --> C2["UICollectionViewData [CommonFunctions.m:112]()"]
    D --> D1["KNSlideStyle [CommonFunctions.m:116]()"]
    D --> D2["TSTTableStyle [CommonFunctions.m:121]()"]
    E --> E1["UIFont [CommonFunctions.m:156]()"]
    E --> E2["NSFont [CommonFunctions.m:157]()"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for blocklist generation logic.*

**Sources:** [CommonFunctions.m:1-194]()

---

## 2. CommonDefines.m Architecture and Global State

The `CommonDefines.m` file acts as a central header-inclusion and global state repository for the dumping engine. It defines terminal formatting macros, essential headers, and tracking arrays used across both the CLI tool and the injectable library.

### Global State Management
The runtime maintains state regarding processed images, structural hierarchies, and filtering parameters via static global variables:

* `addHeadersFolder` [CommonDefines.m:17] — Flag controlling whether header subdirectories are structured on disk.
* `shouldImportStructs` [CommonDefines.m:18] — Toggles automatic import generation for discovered structures.
* `allStructsFound`, `classesInStructs`, `classesInClass` [CommonDefines.m:19-21] — Accumulator arrays tracking cross-dependencies between classes and structures.
* `processedImages` [CommonDefines.m:22] — Deduplication array preventing double-parsing of Mach-O images.
* `classID`, `onlyOneClass` [CommonDefines.m:23-24] — Filtering states used when targeting specific symbols via CLI flags.

```mermaid
graph TD
    subgraph "Global State Namespace"
    A["addHeadersFolder [CommonDefines.m:17]()"]
    B["shouldImportStructs [CommonDefines.m:18]()"]
    C["allStructsFound [CommonDefines.m:19]()"]
    D["processedImages [CommonDefines.m:22]()"]
    E["onlyOneClass [CommonDefines.m:24]()"]
    end

    subgraph "Execution Consumers"
    F["parseImage [CommonDefines.m:22]()"]
    G["Struct Parser Engine [CommonDefines.m:19]()"]
    H["CLI Filter Engine [CommonDefines.m:24]()"]
    end

    D --> F
    C --> G
    E --> H
```
*Diagram 2: Global state dependencies mapped to engine consumers.*

**Sources:** [CommonDefines.m:1-36]()

---

## 3. Terminal Formatting and System Includes

To ensure proper logging output and compatibility with low-level runtime APIs, `CommonDefines.m` imports essential system frameworks and defines ANSI escape sequence macros for CLI presentation:

* **ANSI Macros:** `RESET` (`\033[0m`), `BOLDWHITE` (`\033[1m\033[37m`), and `CLEARSCREEN` (`\e[1;1H\e[2J`) [CommonDefines.m:1-3].
* **System Headers:** Includes standard I/O (`stdio.h`), dynamic loading (`dlfcn.h`), directory traversal (`dirent.h`), memory mapping (`sys/mman.h`), process control (`sys/sysctl.h`), and the Objective-C runtime (`objc/runtime.h`) [CommonDefines.m:5-15].
* **Categories:** Implements an `NSArray` category extension adding `reversedArray` for reverse-order evaluation of hierarchical paths and symbol lists [CommonDefines.m:26-28].

**Sources:** [CommonDefines.m:1-36]()

---

# Page: Build & Packaging

# Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [control](control)

</details>



The Build & Packaging section provides a high-level overview of how `classdump-dyld` is compiled using the Theos build system and packaged into a distributable Debian package (`.deb`) for iOS jailbroken environments. The build pipeline handles compilation targets for both the standalone command-line executable and the injectable runtime library, applying specific linker flags and code signing entitlements.

---

## 5.1 Theos Makefiles

The project relies on Theos makefiles to manage the compilation of both the `classdump-dyld` command-line tool and the `classdumpdyldlib` subproject library [Makefile:1-17](). The root `Makefile` sets environment targets, architectures (`armv7`, `arm64`, `arm64e`), linker flags such as `-Wl,-segalign,0x4000`, and code-signing flags referencing entitlements [Makefile:1-17]().

For details, see [Theos Makefiles](#5.1).

```mermaid
graph TD
    A["TheosEnvironment"] -->|includes| B["common.mk"]
    B -->|buildsTool| C["classdump-dyld"]
    B -->|buildsLibrary| D["classdumpdyldlib"]
    C -->|usesLDFLAGS| E["-Wl,-segalign,0x4000"]
    C -->|usesCodesign| F["ent.plist"]
    D -->|viaSubprojects| G["aggregate.mk"]

    classDef default stroke:#000,fill:none;
```

*Sources:* [Makefile:1-17]()

---

## 5.2 Entitlements and Package Metadata

Distribution of `classdump-dyld` as a jailbreak tweak package is governed by control metadata and code-signing entitlements [control:1-9](). The package metadata file defines package identifiers, versions, architectures (`iphoneos-arm`), and maintainer info, while code-signing entitlements authorize operations like memory mapping and runtime inspection on iOS devices [control:1-9]().

For details, see [Entitlements and Package Metadata](#5.2).

```mermaid
graph TD
    A["DebianPackage"] -->|control| B["net.limneos.classdump-dyld"]
    A -->|architecture| C["iphoneos-arm"]
    A -->|metadata| D["Elias Limneos"]
    B -->|bundles| E["classdump-dyld Executable"]
    B -->|bundles| F["classdumpdyldlib.dylib"]

    classDef default stroke:#000,fill:none;
```

*Sources:* [control:1-9]()

---

# Page: Theos Makefiles

# Theos Makefiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [classdumpdyldlib/Makefile](classdumpdyldlib/Makefile)

</details>



## Purpose and Scope

The `classdump-dyld` build system relies on Theos makefiles to orchestrate compilation across multiple architectures, configure target SDKs, set custom linker flags for modern iOS requirements, sign binaries with required entitlements, and package runtime components such as Cycript helpers. This page details the configuration of both the root CLI tool Makefile and the subproject library Makefile.

---

## Root Makefile Tool Target and Configuration

The root `Makefile` defines the primary command-line tool target `classdump-dyld`, establishes global build flags like `GO_EASY_ON_ME`, targets iOS SDK `11.2` with deployment target `9.3`, compiles for `armv7`, `arm64`, and `arm64e` architectures, and includes Theos common, tool, library, and aggregate makefile fragments [Makefile:1-17]().

```
Makefile
├── Global Settings (GO_EASY_ON_ME, TARGET, ARCHS)
├── TOOL_NAME = classdump-dyld
├── classdump-dyld_FILES = main.xm
├── classdump-dyld_LDFLAGS = -Wl,-segalign,0x4000
├── classdump-dyld_CODESIGN_FLAGS = -Sent.plist
└── SUBPROJECTS += classdumpdyldlib
```

### Key Variables and Targets

*   **`TARGET` & `ARCHS`**: Configured for iOS compilation targeting multiple CPU architectures, including legacy `armv7` and modern `arm64`/`arm64e` platforms [Makefile:6-7]().
*   **`TOOL_NAME`**: Specifies `classdump-dyld` as the primary executable tool built from `main.xm` [Makefile:10-11]().
*   **`CODESIGN_FLAGS`**: Injects entitlements defined in `ent.plist` during the tool's code-signing phase [Makefile:13]().
*   **`SUBPROJECTS`**: Declares `classdumpdyldlib` as a dependent subproject, built via `aggregate.mk` [Makefile:16-17]().

```mermaid
graph TD
    RootMakefile["Makefile"] --> CommonMk["$(THEOS_MAKE_PATH)/common.mk"]
    RootMakefile --> ToolTarget["classdump-dyld (TOOL_NAME)"]
    ToolTarget --> MainFile["main.xm (classdump-dyld_FILES)"]
    ToolTarget --> LinkerFlags["-Wl,-segalign,0x4000 (classdump-dyld_LDFLAGS)"]
    ToolTarget --> Codesign["ent.plist (classdump-dyld_CODESIGN_FLAGS)"]
    RootMakefile --> Subprojects["SUBPROJECTS += classdumpdyldlib"]
    Subprojects --> AggregateMk["include $(THEOS_MAKE_PATH)/aggregate.mk"]

    class RootMakefile,CommonMk,ToolTarget,MainFile,LinkerFlags,Codesign,Subprojects,AggregateMk default;
```

Sources: `[Makefile:1-17]()`

---

## Subproject Library Makefile and Cycript Staging

The injectable runtime library is configured via `classdumpdyldlib/Makefile` [classdumpdyldlib/Makefile:1-18](). It builds `libclassdumpdyld` from `classdumpdyldlib.xm` and stages the Cycript helper script `classdumpdyld.cy` into the proper system directory structure during the packaging phase [classdumpdyldlib/Makefile:8-18]().

```
classdumpdyldlib/Makefile
├── LIBRARY_NAME = libclassdumpdyld
├── libclassdumpdyld_FILES = classdumpdyldlib.xm
├── libclassdumpdyld_LDFLAGS += -Wl,-segalign,0x4000
└── after-libclassdumpdyld-stage:: rule
    └── Stages classdumpdyld.cy to THEOS_STAGING_DIR
```

### Staging Rules

The `after-libclassdumpdyld-stage::` rule executes post-staging tasks for the library [classdumpdyldlib/Makefile:14-18](). It ensures that the Cycript directory hierarchy exists inside `THEOS_STAGING_DIR` and copies `classdumpdyld.cy` to `/usr/lib/cycript0.9/net/limneos` so that it is automatically loaded by Cycript in target processes [classdumpdyldlib/Makefile:16-18]().

```mermaid
graph TD
    LibraryMakefile["classdumpdyldlib/Makefile"] --> LibTarget["libclassdumpdyld (LIBRARY_NAME)"]
    LibTarget --> LibFiles["classdumpdyldlib.xm (libclassdumpdyld_FILES)"]
    LibTarget --> LibLdflags["-Wl,-segalign,0x4000 (libclassdumpdyld_LDFLAGS)"]
    LibraryMakefile --> StageHook["after-libclassdumpdyld-stage::"]
    StageHook --> CreateDir["mkdir -p THEOS_STAGING_DIR/usr/lib/cycript0.9/net/limneos"]
    StageHook --> CopyCycript["cp classdumpdyld.cy THEOS_STAGING_DIR/..."]

    class LibraryMakefile,LibTarget,LibFiles,LibLdflags,StageHook,CreateDir,CopyCycript default;
```

Sources: `[classdumpdyldlib/Makefile:1-18]()`

---

## Architectures and Segment Alignment Linker Flag

Both the root tool target and the library subproject incorporate specific linker flags and architecture selections to maintain compatibility with modern iOS kernels and arm64e hardware.

### Architectures (`ARCHS`)
The makefiles explicitly target three distinct architectures:
*   `armv7`: Legacy 32-bit ARM architecture.
*   `arm64`: Standard 64-bit ARM architecture.
*   `arm64e`: Pointer-authenticated 64-bit ARM architecture used on newer Apple Silicon devices.

Sources: `[Makefile:6-7](), [classdumpdyldlib/Makefile:4-5]()`

### Segment Alignment (`-Wl,-segalign,0x4000`)
Both makefiles append `-Wl,-segalign,0x4000` to their respective `_LDFLAGS` variables [Makefile:12](), [classdumpdyldlib/Makefile:11](). 

*   **Purpose**: Forces the Mach-O linker to align segments to `0x4000` (16KB boundaries) rather than the default `0x1000` (4KB) boundaries.
*   **Significance**: Modern iOS kernels (starting with iOS 14+ and arm64e pages) require 16KB page alignment for binary mapping, making this flag mandatory for correct execution and injection under strict runtime constraints.

Sources: `[Makefile:12](), [classdumpdyldlib/Makefile:11]()`

---

# Page: Entitlements and Package Metadata

# Entitlements and Package Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [control](control)
- [ent.plist](ent.plist)
- [macosx/usr/local/bin/classdump-dyld](macosx/usr/local/bin/classdump-dyld)
- [macosx/usr/local/lib/libclassdumpdyld.dylib](macosx/usr/local/lib/libclassdumpdyld.dylib)

</details>



## Purpose and Scope
This page documents the security entitlements (`ent.plist`), Debian packaging configuration (`control`), and prebuilt artifact layouts used by `classdump-dyld`. These metadata files define how the tool and its injectable library interact with the iOS kernel sandbox, security validation checks, and package managers (such as Cydia/APT) during installation and execution on jailbroken devices.

---

## 1. Entitlements Configuration (`ent.plist`)

To bypass strict iOS code-signing restrictions, dynamic library validation, and sandbox boundaries when inspecting system daemons or SpringBoard, `classdump-dyld` requires specific Mach-O entitlements defined in `ent.plist`.

The entitlements file configures the following capabilities:
- `platform-application`: Grants the task system application status, enabling privileged platform APIs.
- `com.apple.springboard-ui.client`: Allows interaction with SpringBoard UI client interfaces.
- `com.apple.private.skip-library-validation`: Disables dyld library validation, permitting the execution and injection of unsigned or third-party dylibs into system processes.
- `com.apple.springboard.remote-alert`: Permits triggering or interfacing with SpringBoard remote alerts.
- `com.apple.springboard.manageicons`: Grants control over SpringBoard icon management APIs.
- `com.apple.private.security.container-required`: Set to `false` to prevent the OS from enforcing a strict sandboxed data container for the executable.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>platform-application</key>
	<true/>
	<key>com.apple.springboard-ui.client</key>
        <true/>
	<key>com.apple.private.skip-library-validation</key>
        <true/>
	<key>com.apple.springboard.remote-alert</key>
	<true/>
	<key>com.apple.springboard.manageicons</key>
	<true/>
	<key>com.apple.private.security.container-required</key>
        <false/>
</dict>
</plist>
```

```mermaid
graph TD
    A["ent.plist"] --> B["platform-application: true"]
    A --> C["com.apple.private.skip-library-validation: true"]
    A --> D["com.apple.private.security.container-required: false"]
    B --> E["Bypasses Standard Sandbox Restrictions"]
    C --> F["Allows Injection into System Daemons & SpringBoard"]
    D --> G["Disables Strict Data Container Enforcement"]
```
*Title: Entitlements Security Privilege Mapping*

Sources: `ent.plist:1-19`

---

## 2. Debian Package Metadata (`control`)

The `control` file defines the package parameters required by Debian-based package managers (`dpkg` / `APT`) on iOS jailbreaks. It establishes the package identifier, human-readable name, target architecture, and developer metadata.

| Field | Value | Purpose |
| :--- | :--- | :--- |
| `Package` | `net.limneos.classdump-dyld` | Unique bundle identifier for the Debian package. |
| `Name` | `classdump-dyld` | Display name shown in package managers. |
| `Version` | `1.1` | Current release version of the package. |
| `Architecture` | `iphoneos-arm` | Target CPU architecture (`arm`-based iOS devices). |
| `Description` | `Class-dump most images on device or shared cache` | Brief summary of package functionality. |
| `Author` | `Elias Limneos <limneoselias@gmail.com>` | Creator and maintainer contact information. |
| `Section` | `System` | Category within package manager interfaces. |
| `Tag` | `purpose::extension, role::developer` | Semantic tags identifying the package as a developer utility extension. |
| `dev` | `limneos` | Developer namespace identifier. |

```text
Package: net.limneos.classdump-dyld
Name: classdump-dyld
Version: 1.1
Architecture: iphoneos-arm
Description: Class-dump most images on device or shared cache
Author: Elias Limneos <limneoselias@gmail.com>
Section: System
Tag: purpose::extension, role::developer
dev: limneos
```

```mermaid
graph TD
    H["control"] --> I["Package: net.limneos.classdump-dyld"]
    H --> J["Architecture: iphoneos-arm"]
    H --> K["Section: System"]
    I --> L["DPKG Installation Target"]
    J --> M["iOS ARM Runtime Compatibility"]
    K --> N["APT Category Classification"]
```
*Title: Debian Control Metadata Dependency Flow*

Sources: `control:1-10`

---

## 3. Prebuilt Artifacts Layout

The repository includes prebuilt binary structures intended for direct staging on macOS and iOS development environments. The layout maps compiled Mach-O executables and dynamic libraries to standard filesystem hierarchies.

```text
macosx/
└── usr/
    └── local/
        ├── bin/
        │   └── classdump-dyld
        └── lib/
            └── libclassdumpdyld.dylib
```

- `macosx/usr/local/bin/classdump-dyld`: The precompiled command-line interface binary distributed for host-side or developer use.
- `macosx/usr/local/lib/libclassdumpdyld.dylib`: The precompiled injectable dynamic library (`libclassdumpdyld.dylib`) used for in-process runtime dumping and Cycript integration.

```mermaid
graph TD
    O["Prebuilt Artifacts Directory"] --> P["macosx/usr/local/bin/classdump-dyld"]
    O --> Q["macosx/usr/local/lib/libclassdumpdyld.dylib"]
    P --> R["CLI Executable Target"]
    Q --> S["Injectable Dylib Target"]
```
*Title: Prebuilt Artifact Layout Mapping*

Sources: `macosx/usr/local/bin/classdump-dyld:1-338`, `macosx/usr/local/lib/libclassdumpdyld.dylib:1-430`

---

# Page: Glossary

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