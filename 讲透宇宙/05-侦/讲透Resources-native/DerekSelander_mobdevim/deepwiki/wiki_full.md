# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mobdevim/TODOs](mobdevim/TODOs)
- [mobdevim/main.m](mobdevim/main.m)

</details>



`mobdevim` (Mobile Device Improved) is a command-line interface (CLI) wrapper built on top of Apple's private `MobileDevice` framework [README.md:1-3]. It provides developers and security researchers with utilities to interact with iOS devices connected over USB or Wi-Fi, handling operations ranging from application lifecycle management and sandbox file transfer to process inspection, debugging, and diagnostics.

```mermaid
graph TD
    User["User CLI Input"] --> Main["mobdevim/main.m"]
    Main --> Discovery["AMDCreateDeviceList / AMDeviceConnect"]
    Discovery --> Session["AMDeviceStartSession / AMDeviceValidatePairing"]
    Session --> Dispatch["actionFunc (Callback Table)"]
    Dispatch --> Services["MobileDevice Services & Instruments"]

    style User fill:none,stroke:#000,stroke-width:2px
    style Main fill:none,stroke:#000,stroke-width:2px
    style Discovery fill:none,stroke:#000,stroke-width:2px
    style Session fill:none,stroke:#000,stroke-width:2px
    style Dispatch fill:none,stroke:#000,stroke-width:2px
    style Services fill:none,stroke:#000,stroke-width:2px
```
Sources: [mobdevim/main.m:48-138](), [README.md:1-3]()

## Repository Layout and Core Concepts

The codebase is organized as a monolithic Objective-C command-line tool. Execution begins in `mobdevim/main.m`, which parses command-line arguments using standard option structures, queries attached hardware, establishes secure sessions, and dispatches specific tasks via function pointers (`actionFunc`) [mobdevim/main.m:48-138]. 

Key functional domains include:
* **Device Connection & Lifecycle**: Enumerating devices using `AMDCreateDeviceList`, managing USB and Wi-Fi interface preferences, pairing validation, and teardown via destructor hooks [mobdevim/main.m:148-212].
* **Application & Process Management**: Installing, uninstalling, listing apps, launching executables, and communicating with the `com.apple.instruments.remoteserver` subsystem [README.md:50-120].
* **Diagnostics & Filesystem**: Retrieving crash logs, mounting Developer Disk Images (DDI), simulating locations, and traversing application sandboxes (`yoink`/`send`) [README.md:42-114].

Sources: [mobdevim/main.m:48-212](), [README.md:22-133]()

## Child Pages

This wiki is partitioned into detailed child pages covering specific subsystems of the codebase:

- **[Getting Started and CLI Usage](#1.1)** — Covers building the project with Xcode, installing the binary to `/usr/local/bin`, a full reference of CLI flags (`-F`, `-f`, `-g`, `-l`, `-i`, `-o`, etc.), supported environment variables (`DSCOLOR`, `DSDEBUG`, `DSPLIST`, `OS_ACTIVITY_DT_MODE`), and man page output generation.
- **[Build System and Project Configuration](#1.2)** — Details the Xcode project structure, build schemes (`mobdevim`, `distribute`), code signing entitlements, build scripts, process/makefile configurations, and `.gitignore` rules.

Sources: [README.md:10-17](), [README.md:125-132]()

---

# Page: Getting Started and CLI Usage

# Getting Started and CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mobdevim/misc/helpers.m](mobdevim/misc/helpers.m)
- [mobdevim/mobdevim.l](mobdevim/mobdevim.l)

</details>



## Purpose and Scope

This page covers the compilation, installation, command-line interface (CLI) options, and environment configuration of `mobdevim`. It provides a comprehensive technical reference for building the project with Xcode, installing the binary to `/usr/local/bin`, parsing runtime flags, configuring environment variables, and generating man page documentation.

---

## Building and Installing

`mobdevim` is designed as an Objective-C command-line tool built using Xcode. The build process relies on an Xcode target that compiles the source files and copies the resulting binary (`mobdevim`) to `/usr/local/bin` during a post-build phase.

### Prerequisites and Installation Steps
1. Clone the repository.
2. Open the Xcode project workspace/project.
3. Build the target. Ensure that the executing user has write permissions to `/usr/local/bin`, as the post-build installation script requires write access to deploy the compiled binary.
4. Alternatively, precompiled binaries can be retrieved directly from the repository release assets.

Sources: `[README.md:10-21]()`

---

## CLI Flag Reference

The CLI options dictate how `mobdevim` discovers devices, manages applications, handles files, and controls debugging states. The option layout and documentation strings are defined within the helper implementation (`print_manpage` in `[mobdevim/misc/helpers.m:143-202]()`).

| Flag | Argument | Description | Code Reference / Behavior |
| :--- | :--- | :--- | :--- |
| `-F` | `[UDID/query]` | List all available connections, or connect to a specific device matching a UDID substring. Passing `?` checks for connected devices. | `[mobdevim/misc/helpers.m:151-154]()`, `[README.md:32-37]()` |
| `-U` | None | Prefer connection over USB. | `[mobdevim/misc/helpers.m:156]()`, `[README.md:38-39]()` |
| `-W` | None | Prefer connection over WiFi. | `[mobdevim/misc/helpers.m:158]()`, `[README.md:40-41]()` |
| `-f` | None | Get device info for a connected device (defaults to the first USB connection). | `[mobdevim/misc/helpers.m:160]()`, `[README.md:42-42]()` |
| `-g` | `[log/ALL]` | Retrieve device crash logs, issues, or specify an app identifier / log index. | `[mobdevim/misc/helpers.m:162-166]()`, `[README.md:44-49]()` |
| `-l` | `[bundleIdent key]` | List all apps, inspect detailed info for an app bundle, or query specific keys (e.g., `Entitlements`). | `[mobdevim/misc/helpers.m:168-171]()`, `[README.md:50-55]()` |
| `-r` | `[path]` | Remove a file from the device sandbox. | `[mobdevim/misc/helpers.m:173-174]()`, `[README.md:56-59]()` |
| `-y` | `[bundleIdent]` | Yoink (pull) sandbox content from an application. | `[mobdevim/misc/helpers.m:176-177]()`, `[README.md:60-63]()` |
| `-s` | `[bundleIdent path]` | Send content to an application's sandbox (reversing `-y`). | `[mobdevim/misc/helpers.m:179-180]()`, `[README.md:64-67]()` |
| `-i` | `[path]` | Install an application bundle (`.app`/`.ipa` unpacked path). | `[mobdevim/misc/helpers.m:182]()`, `[README.md:68-69]()` |
| `-I` | `[sig path] [dmg path]` | Install and mount a Developer Disk Image (DDI). | `[mobdevim/misc/helpers.m:183-184]()`, `[README.md:70-73]()` |
| `-M` | None | Unmount an already mounted Developer Disk Image (DDI). | `[mobdevim/misc/helpers.m:185-186]()`, `[README.md:74-77]()` |
| `-u` | `[bundleIdent]` | Uninstall an application by bundle identifier. | `[mobdevim/misc/helpers.m:188-189]()`, `[README.md:78-81]()` |
| `-w` | `[uuid/off]` | Configure wireless debugging connection states for the host computer or specific device UUID. | `[mobdevim/misc/helpers.m:191-195]()`, `[README.md:82-88]()` |
| `-S` | `[plist/asshole/restore]` | Backup, restore, or modify SpringBoard icon layout configurations. | `[mobdevim/misc/helpers.m:197-201]()`, `[README.md:89-95]()` |
| `-L` | `[lat] [lon]` | Simulate device GPS coordinates (requires DDI). | `[README.md:96-100]()` |
| `-c` | None | Stream the device system console output (terminate with `Ctrl+C`). | `[README.md:101-102]()` |
| `-C` | None | Retrieve developer certificates installed on the device. | `[README.md:103-104]()` |
| `-p` | None | List running processes on the device (requires DDI). | `[README.md:105-106]()` |
| `-k` | `[pid/name]` | Kill a running process on the device (requires DDI). | `[README.md:107-108]()` |
| `-P` | `[uuid]` | Display developer provisioning profile information or list installed profiles. | `[README.md:111-115]()` |
| `-o` | `[bundleIdent]` | Launch an application with optional launch arguments (`-A`) and environment variables (`-V`) (requires DDI). | `[README.md:116-120]()` |
| `-R` | None | Enable ANSI color output. | `[README.md:121-122]()` |
| `-Q` | None | Enable quiet mode, suppressing non-essential output for return-code verification. | `[README.md:123-124]()` |

Sources: `[mobdevim/misc/helpers.m:143-202]`, `[README.md:22-133]()`

---

## Environment Variables

Runtime configurations can be driven using environment variables evaluated dynamically via `dispatch_once` blocks within helper routines.

- `DSCOLOR`: Enables ANSI colorization in standard output. Evaluated by `dcolor(dc_colors)` and `colorEnd()` in `[mobdevim/misc/helpers.m:24-72]()`. Setting this variable has the same effect as supplying the `-R` CLI flag.
- `DSDEBUG`: Toggles verbose diagnostic and debugging logging streams. Evaluated in `dsdebug(const char *format, ...)` (`[mobdevim/misc/helpers.m:91-110]()`).
- `DSPLIST`: Instructs output formatters to emit results in property list (plist) serialization format (e.g., when inspecting application metadata via `-l`) (`[README.md:129-130]()`).
- `OS_ACTIVITY_DT_MODE`: When combined with `DSDEBUG`, this activates internal logging facilities inside Apple's underlying `MobileDevice` framework (`[README.md:131-132]()`).

Sources: `[mobdevim/misc/helpers.m:24-110]`, `[README.md:125-133]()`

---

## Man Page Output and Implementation

The command-line help screen is generated programmatically via the `print_manpage()` function. This function streams formatted usage instructions, example syntaxes, and build metadata (`__DATE__`, `__TIME__`) directly to `stdout`.

```mermaid
title "CLI Man Page Generation Flow"

graph TD
    A["main (argv parsing)"] --> B["print_manpage()"]
    B --> C["dprint() Format Strings"]
    C --> D["stderr / stdout Terminal Output"]
    
    subgraph HelpersModule ["mobdevim/misc/helpers.m"]
        B
        C
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[mobdevim/misc/helpers.m:143-202]()`

---

## Initialization and Color State Management Architecture

The subsystem responsible for color management and diagnostic printing interacts with environment descriptors upon the first evaluation of any CLI command.

```mermaid
title "Environment Parsing and Color Resolution Architecture"

graph TD
    subgraph Execution ["CLI Execution Space"]
        E1["getenv('DSCOLOR')"] --> F1["dispatch_once useColor"]
        E2["getenv('DSDEBUG')"] --> F2["dispatch_once debugFlag"]
    end

    subgraph Formatting ["mobdevim/misc/helpers.m"]
        F1 --> G1["dcolor(dc_colors color)"]
        F1 --> G2["colorEnd()"]
        F2 --> G3["dsdebug(const char *format, ...)"]
    end

    G1 --> H1["Return ANSI Escape Codes"]
    G2 --> H2["Return Reset Code \e[0m"]
    G3 --> H3["Conditional vfprintf to stdout"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[mobdevim/misc/helpers.m:24-110]()`

---

# Page: Build System and Project Configuration

# Build System and Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [compiled/mobdevim](compiled/mobdevim)
- [mobdevim.xcodeproj/project.pbxproj](mobdevim.xcodeproj/project.pbxproj)
- [mobdevim.xcodeproj/project.xcworkspace/contents.xcworkspacedata](mobdevim.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [mobdevim.xcodeproj/xcshareddata/xcschemes/distribute.xcscheme](mobdevim.xcodeproj/xcshareddata/xcschemes/distribute.xcscheme)
- [mobdevim.xcodeproj/xcshareddata/xcschemes/mobdevim.xcscheme](mobdevim.xcodeproj/xcshareddata/xcschemes/mobdevim.xcscheme)
- [mobdevim/misc/Entitlements.entitlements](mobdevim/misc/Entitlements.entitlements)
- [mobdevim/process/makefile](mobdevim/process/makefile)

</details>



## Purpose and Scope
This page details the build system configuration for `mobdevim`, covering the Xcode project layout, build schemes (`mobdevim` and `distribute`), app entitlements, compiled binaries, the standalone subsystem `makefile`, and workspace hygiene via `.gitignore`. 

---

## Xcode Project Structure and Targets
The `mobdevim` project is managed via a standard Xcode project file located at `mobdevim.xcodeproj/project.pbxproj`. The project defines multiple source files spanning Objective-C, C, and C++, compiling them into executable CLI binaries. 

Key source references include the main entrypoint (`main.m`), helper frameworks (`helpers.m`, `NSArray+Output.m`), and specialized command modules such as `open_program.mm`, `debug_application.m`, and `install_ddi.m`.

```mermaid
graph TD
    PBX["mobdevim.xcodeproj/project.pbxproj"] --> MainTarget["mobdevim / mobdevim_dbg Target"]
    MainTarget --> Entry["main.m"]
    MainTarget --> Helpers["helpers.m"]
    MainTarget --> ProcessModules["process.mm & ios_instruments_client.mm"]
    MainTarget --> CommandModules["debug_application.m & install_ddi.m"]

    style PBX fill:#f9f,stroke:#333,stroke-width:2px
    style MainTarget fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [mobdevim.xcodeproj/project.pbxproj:1-61]()*

---

## Build Schemes
Xcode scheme configurations define how the project is built, run, profiled, and analyzed. Two primary shared schemes exist within `mobdevim.xcodeproj/xcshareddata/xcschemes/`:

1. **`mobdevim.xcscheme`**: The development and debugging scheme. It targets the `mobdevim_dbg` build product (`mobdevim.xcodeproj/xcshareddata/xcschemes/mobdevim.xcscheme:18-19]()), enables Address Sanitizer (ASan) and Undefined Behavior Sanitizer (UBSan), and embeds default command-line argument stubs for interactive testing (`mobdevim.xcodeproj/xcshareddata/xcschemes/mobdevim.xcscheme:46-49]`).
2. **`distribute.xcscheme`**: The production release scheme. It builds the optimized binary `mobdevim` using Release configurations (`mobdevim.xcodeproj/xcshareddata/xcschemes/distribute.xcscheme:33-35]`).

```mermaid
graph TD
    SchemeDir["xcshareddata/xcschemes/"] --> MobdevimScheme["mobdevim.xcscheme"]
    SchemeDir --> DistScheme["distribute.xcscheme"]
    
    MobdevimScheme -->|"Builds Target"| DebugBin["mobdevim_dbg"]
    DistScheme -->|"Builds Target"| ReleaseBin["mobdevim"]

    DebugBin -->|"Enables ASan/UBSan"| DevRun["Development & Debugging Execution"]
    ReleaseBin -->|"Optimized Release"| ProdRun["Distribution Execution"]

    style SchemeDir fill:#f9f,stroke:#333,stroke-width:2px
    style MobdevimScheme fill:#f9f,stroke:#333,stroke-width:2px
    style DistScheme fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [mobdevim.xcodeproj/xcshareddata/xcschemes/mobdevim.xcscheme:1-50](), [mobdevim.xcodeproj/xcshareddata/xcschemes/distribute.xcscheme:1-62]()*

---

## Entitlements and Security
Because `mobdevim` interacts with Apple's private MobileDevice framework and communicates with system daemons, it requires specific security entitlements. The entitlements file grants explicit access to necessary global Mach lookup services.

Specifically, it requests temporary exception access to the `com.apple.remoted` daemon to facilitate remote debugging and instrument services:

```xml
<key>com.apple.security.temporary-exception.mach-lookup.global-name</key>
<array>
    <string>com.apple.remoted</string>
</array>
```
*Sources: [mobdevim/misc/Entitlements.entitlements:1-10]()*

---

## Subsystem Process Makefile
In addition to the primary Xcode project, the `mobdevim/process/` directory contains a standalone `makefile` used to compile the `ios_instruments_client` utility. This standalone build process compiles individual modules (`common`, `cftypes`, `mobile_device`, and the main client driver) into object files within an `obj/` subdirectory before linking them against the Objective-C runtime, Foundation, and CoreFoundation frameworks.

```mermaid
graph TD
    Makefile["mobdevim/process/makefile"] --> SubMain["ios_instruments_client.cpp"]
    Makefile --> SubCommon["common.cpp"]
    Makefile --> SubCf["cftypes.cpp"]
    Makefile --> SubMd["mobile_device.cpp"]

    SubMain --> Linker["g++ Linking Stage"]
    SubCommon --> Linker
    SubCf --> Linker
    SubMd --> Linker

    Linker --> TargetBin["ios_instruments_client Binary"]

    style Makefile fill:#f9f,stroke:#333,stroke-width:2px
    style Linker fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [mobdevim/process/makefile:1-33]()*

---

## Compiled Binaries and Git Configuration
* **Compiled Binary Output**: Final build products (such as `compiled/mobdevim`) are packaged as standalone command-line executable binaries capable of direct invocation or installation into paths like `/usr/local/bin`.
* **Workspace Hygiene**: The repository root `.gitignore` file explicitly excludes user-specific Xcode workspace files, breakpoint states, and macOS metadata files (`.DS_Store`) to keep the source tree clean.

```
/.DS_Store
/mobdevim/.DS_Store
*.xcuserstate
*.xcbkptlist
UserInterfaceState.xcuserstate
Breakpoints_v2.xcbkptlist
```
*Sources: [.gitignore:1-7](), [compiled/mobdevim:1-1]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/main.m](mobdevim/main.m)
- [mobdevim/misc/helpers.h](mobdevim/misc/helpers.h)

</details>



## Purpose and Scope
This page outlines the core architectural execution flow of `mobdevim`, tracking how a command transforms from raw command-line arguments (`argv`) into specific device management actions. It covers option parsing, target device discovery and selection, session establishment, and action dispatch. 

This is a parent overview page. Detailed implementation mechanics for each subsystem are documented in their respective child pages:
- [CLI Entrypoint and Action Dispatch](#2.1)
- [Device Discovery, Pairing and Sessions](#2.2)
- [Shared Helpers and Output Formatting](#2.3)
- [MobileDevice Private API Bindings](#2.4)

```
Title: "Command Execution Flow to Device Action"
flowchart TD
    subgraph "Natural Language Space"
        A["User Terminal Input"] --> B["Command Line Options"]
        B --> C["Target iOS Device"]
        C --> D["Action Execution"]
    end
    subgraph "Code Entity Space"
        E["main() / getopt_long"] --> F["option_params global_options"]
        F --> G["checkIfMultipleDevicesAndQueryIfNeeded() / AMDCreateDeviceList()"]
        G --> H["connect_and_handle_device() / AMDeviceStartSession()"]
        H --> I["actionFunc(AMDeviceRef device, id getopt_options)"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```
*Sources: [mobdevim/main.m:48-53](), [mobdevim/main.m:95-141](), [mobdevim/main.m:148-196]() *

---

## 2.1. CLI Entrypoint and Action Dispatch

The command-line execution begins in `main.m`, where command line arguments are processed using standard `getopt_long` parsing [mobdevim/main.m:48-51](). Parsed flags populate global configuration structures, and a function pointer (`actionFunc`) is assigned based on the requested verb or command (e.g., application listing, proxy setup, or log streaming). 

Additionally, constructor functions (`__attribute__((constructor))`) and explicit exit handlers (`exit_handler`) manage environment initialization and teardown tasks, such as gracefully disconnecting active device sessions and cleaning up notification subscriptions when the tool terminates [mobdevim/main.m:199-212]().

For details, see [CLI Entrypoint and Action Dispatch](#2.1).

*Sources: [mobdevim/main.m:48-212]()*

---

## 2.2. Device Discovery, Pairing and Sessions

Once arguments are parsed, `mobdevim` queries connected iOS hardware using `AMDCreateDeviceList()` [mobdevim/main.m:149](). Device selection logic handles cases with single or multiple connected units, prioritizing interfaces (USB over Wi-Fi) and matching partial UDIDs specified via command-line options [mobdevim/main.m:148-196]().

When a target is selected, `connect_and_handle_device()` establishes communication [mobdevim/main.m:95-141](). This lifecycle includes establishing a connection (`AMDeviceConnect`), verifying pairing state (`AMDeviceIsPaired`), validating the pairing relationship against the host (`AMDeviceValidatePairing`), starting an active communication session (`AMDeviceStartSession`), and finally executing the dispatched action callback [mobdevim/main.m:99-138]().

```
Title: "Device Connection and Session Lifecycle"
flowchart TD
    A["AMDCreateDeviceList"] --> B["AMDeviceConnect"]
    B --> C{"AMDeviceIsPaired"}
    C -- "No" --> D["AMDevicePairWithCallback"]
    C -- "Yes" --> E["AMDeviceValidatePairing"]
    D --> E
    E --> F["AMDeviceStartSession"]
    F --> G["actionFunc Execution"]
    G --> H["AMDeviceStopSession / Disconnect"]
```
*Sources: [mobdevim/main.m:95-141](), [mobdevim/main.m:148-196]() *

For details, see [Device Discovery, Pairing and Sessions](#2.2).

*Sources: [mobdevim/main.m:95-196]()*

---

## 2.3. Shared Helpers and Output Formatting

To maintain consistency across diverse utility commands, `mobdevim` centralizes common operations into helper modules (`helpers.h` and `helpers.m`). Global configuration state is encapsulated within the `option_params` struct (`global_options`), tracking parameters such as verbosity, quiet execution flags, target bundle identifiers, and partial UDIDs [mobdevim/misc/helpers.h:111-137]().

Output formatting handles both human-readable text and machine-parsable property lists (`plist`), supported by categories like `NSArray+Output`. Diagnostic utilities (`dprint`, `dsdebug`, `derror`) respect environment overrides like `DSCOLOR` and `DSDEBUG`. Furthermore, service initialization macros (`AMDStartService`, `AMDStartService_NOUNLOCK`) encapsulate secure service handshakes with lockdown daemons while handling error logging automatically [mobdevim/misc/helpers.h:59-86]().

For details, see [Shared Helpers and Output Formatting](#2.3).

*Sources: [mobdevim/misc/helpers.h:59-139]()*

---

## 2.4. MobileDevice Private API Bindings

Because Apple's `MobileDevice` framework is private, `mobdevim` relies on an extensive header-based declaration layer (`ExternalDeclarations.h`). This file defines opaque client references (`AMDeviceRef`), service connection structures (`am_device_service_connection`), AFC (Apple File Conduit) file-system references, and MobileDevice service error codes.

Low-level error handling macros (such as `HANDLE_ERR_RET`) map framework-level return values to standard execution statuses, insulating individual command modules from boilerplate interface verification code and providing direct access to private daemon APIs.

For details, see [MobileDevice Private API Bindings](#2.4).

*Sources: [mobdevim/ExternalDeclarations.h](), [mobdevim/misc/helpers.h:59-87]()*

---

# Page: CLI Entrypoint and Action Dispatch

# CLI Entrypoint and Action Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/main.m](mobdevim/main.m)
- [mobdevim/on_load.m](mobdevim/on_load.m)

</details>



## Purpose and Scope

This page covers the execution flow of `mobdevim` from binary load time through command-line argument parsing, device discovery, connection establishment, action dispatch, and process termination. It details the implementation of `main.m` and the shared runtime constructor in `on_load.m`.

Sources: [mobdevim/main.m:1-213](), [mobdevim/on_load.m:1-41]()

---

## Library Loading and Runtime Initialization (`on_load.m`)

The binary initialization lifecycle begins before `main()` is executed, leveraging a Mach-O constructor attribute (`__attribute__((constructor))`) defined in `on_load.m`. 

The `onLoad` function inspects environment variables to configure global logging and output flags:
- `DSPLIST`: When set, forces `global_options.quiet` to `YES`, muting standard text console outputs to favour structured property lists [mobdevim/on_load.m:16-18]().
- `DSDEBUG`: When set, enables verbose internal MobileDevice logging. It queries the Mach-O section data of the `MobileDevice` framework (`__DATA`, `__data`), iterates through its symbols using `dladdr`, locates the internal `gLogLevel` symbol, and overrides its value to `INT32_MAX - 1` to crank up framework verbosity [mobdevim/on_load.m:27-40]().

```mermaid
graph TD
    sub5["Framework Loading"]
    sub5 --> load["onLoad [mobdevim/on_load.m:15-41]()"]
    load --> check1{"getenv DSPLIST"}
    check1 -->|Yes| setQuiet["global_options.quiet = YES [mobdevim/on_load.m:16-18]()"]
    load --> check2{"getenv DSDEBUG"}
    check2 -->|Yes| getSec["getsectdatafromFramework MobileDevice [mobdevim/on_load.m:30]()"]
    getSec --> findSym["dladdr locate gLogLevel [mobdevim/on_load.m:33-34]()"]
    findSym --> patch["gLogLevel = INT32_MAX - 1 [mobdevim/on_load.m:36]()"]
    
    style load fill:#fff,stroke:#000,stroke-width:1px
    style patch fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Natural Language to Code Entity mapping for runtime initialization.*

Sources: [mobdevim/on_load.m:15-41]()

---

## CLI Argument Parsing and Option Storage

The primary entry point `main()` processes command-line arguments using standard `getopt_long` parsing. Parameters and flags populate an options dictionary (`getopt_options`), which acts as a key-value store passed down to individual command implementations. Global variables track state such as timeouts, required arguments, and the selected action callback function pointer (`actionFunc`) [mobdevim/main.m:41-51]().

Sources: [mobdevim/main.m:41-51]()

---

## Device Selection and Connection Lifecycle

Once options are parsed, `mobdevim` resolves target devices. If multiple devices are attached or specific criteria are supplied, `checkIfMultipleDevicesAndQueryIfNeeded` queries the connected device list via `AMDCreateDeviceList()` [mobdevim/main.m:148-196]().

When a target device is identified, the connection and session lifecycle is managed by `connect_and_handle_device()` [mobdevim/main.m:95-141]():
1. **Connection**: Calls `AMDeviceConnect()` [mobdevim/main.m:99]().
2. **Pairing Validation**: Checks `AMDeviceIsPaired()`. If unpaired, attempts pairing or errors out; verifies pairing with `AMDeviceValidatePairing()` [mobdevim/main.m:102-118]().
3. **Session Initiation**: Calls `AMDeviceStartSession()`, ignoring `AMDSessionActiveError` if a session is already active [mobdevim/main.m:120-126]().
4. **Action Dispatch**: If successful, invokes the selected `actionFunc(device, getopt_options)` callback pointer [mobdevim/main.m:136-138]().

```mermaid
sequenceDiagram
    participant Main as main [mobdevim/main.m]
    participant List as AMDCreateDeviceList [mobdevim/main.m:149]
    participant Handler as connect_and_handle_device [mobdevim/main.m:95]
    participant Dev as AMDeviceRef [mobdevim/main.m:95]
    
    Main->>List: "AMDCreateDeviceList"
    List--->Main: "NSArray devices"
    Main->>Handler: "connect_and_handle_device(device)"
    Handler->>Dev: "AMDeviceConnect(device)"
    Dev--->Handler: "mach_error_t status"
    Handler->>Dev: "AMDeviceIsPaired(device)"
    Handler->>Dev: "AMDeviceValidatePairing(device)"
    Handler->>Dev: "AMDeviceStartSession(device)"
    Handler->>Main: "actionFunc(device, getopt_options)"
```
*Figure 2: Execution and device connection sequence.*

Sources: [mobdevim/main.m:95-196]()

---

## Action Dispatch and Exit Handling

Commands are routed through a static function pointer table represented by `actionFunc`, which accepts an `AMDeviceRef` and an `NSDictionary` of options [mobdevim/main.m:48](). 

Upon program completion or termination, an exit handler marked with `__attribute__((destructor))` ensures proper cleanup of device states [mobdevim/main.m:199-212]():
- `exit_handler()` checks if an active device session exists and is paired [mobdevim/main.m:201-203]().
- Safely calls `AMDeviceDisconnect()` and `AMDeviceStopSession()` to tear down the host-device connection handle [mobdevim/main.m:204-205]().

Sources: [mobdevim/main.m:48-51, 199-212]()

---

# Page: Device Discovery, Pairing and Sessions

# Device Discovery, Pairing and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/main.m](mobdevim/main.m)
- [mobdevim/misc/ExternalDeclarations.h](mobdevim/misc/ExternalDeclarations.h)

</details>



## Purpose and Scope
This page details the mechanisms `mobdevim` uses to discover iOS devices, distinguish between USB and Wi-Fi interface types, perform partial UDID matching, handle trust/pairing validations, and manage the complete connection and session lifecycle via Apple's private MobileDevice framework.

Sources: [`mobdevim/main.m:53-141`]()

---

## Device Discovery and Enumeration

Device discovery begins by querying the MobileDevice framework for connected devices using `AMDCreateDeviceList()`. The function `checkIfMultipleDevicesAndQueryIfNeeded` iterates through the returned array of `AMDeviceRef` objects to inspect individual device attributes [`mobdevim/main.m:148-151`].

If multiple devices are present and no specific UDID or interface constraint is fully satisfied, `mobdevim` lists the available devices with their index, device name, UDID, and interface type (`USB` or `WIFI`) [`mobdevim/main.m:187-188`].

```
+-------------------------------------------------------+
                Device Discovery Flow
+-------------------------------------------------------+

  [AMDCreateDeviceList] 
          │
          ▼
  [Iterate AMDeviceRef array]
          │
          ├─► Query AMDeviceGetInterfaceType()
          ├─► Query AMDeviceGetName() / UDID
          │
          ▼
  [Match expectedPartialUDID & InterfaceType]
          │
          ├─► Match Found ──► [connect_and_handle_device]
          │
          └─► No Match ───► [Print Device List Table]
```
*Diagram 1: Device Discovery and Selection Flow bridging natural selection logic to `mobdevim/main.m` code entities.*

Sources: [`mobdevim/main.m:148-196`]()

---

## USB vs. Wi-Fi Interface Preference and UDID Matching

`mobdevim` defines an `InterfaceType` enumeration to differentiate connection mediums [`mobdevim/misc/ExternalDeclarations.h:102-106`]:

| Enum Value | Identifier | Description |
| :--- | :--- | :--- |
| `0` | `InterfaceTypeYOLODontCare` | No preference specified |
| `1` | `InterfaceTypeUSB` | Physical USB connection |
| `2` | `InterfaceTypeWIFI` | Wireless lockdown connection |

When selecting a device, the selection logic prioritizes both partial UDID strings and interface type preferences [`mobdevim/main.m:164-184`]:
1. It checks if `deviceUDID` contains the `global_options.expectedPartialUDID` substring [`mobdevim/main.m:166`].
2. If the UDID matches, it checks if the `selection->type` matches the device's `InterfaceType` (`AMDeviceGetInterfaceType(device)`) [`mobdevim/main.m:168-174`].
3. If the UDID does not match, it falls back to matching strictly by interface type [`mobdevim/main.m:177-181`].

Sources: [`mobdevim/misc/ExternalDeclarations.h:102-106`](), [`mobdevim/main.m:148-196`]()

---

## Pairing, Trust Verification, and Lockdown Sessions

Once a candidate device is identified, establishing a working session requires passing through a strict validation sequence inside `connect_and_handle_device(AMDeviceRef device)` [`mobdevim/main.m:95-141`]:

1. **Connection**: `AMDeviceConnect(device)` establishes the underlying lockdown socket connection [`mobdevim/main.m:99`].
2. **Pairing Check**: `AMDeviceIsPaired(device)` determines if the host computer has an established pairing record with the device [`mobdevim/main.m:102`]. If unpaired, it invokes `AMDevicePairWithCallback()` to initiate the pairing prompt flow [`mobdevim/main.m:104-108`].
3. **Pairing Validation**: `AMDeviceValidatePairing(device)` validates the pairing crypto records [mobdevim/main.m:115]. If validation fails, an error instructs the user to unlock the device and tap "Trust" [`mobdevim/main.m:116`].
4. **Session Start**: `AMDeviceStartSession(device)` initiates the secure lockdown session [`mobdevim/main.m:121`]. If the session is already active (`AMDSessionActiveError`), the error is safely ignored [`mobdevim/main.m:122`].

Sources: [`mobdevim/main.m:95-141`]()

---

## The `connect_and_handle_device` Lifecycle

The complete lifecycle from discovery to action execution and teardown is managed across `connect_and_handle_device` and the process destructor `exit_handler` [`mobdevim/main.m:53-141`, `mobdevim/main.m:199-212`].

```
+-------------------------------------------------------+
            connect_and_handle_device Lifecycle
+-------------------------------------------------------+

  [AMDeviceConnect]
          │
          ▼
  [AMDeviceIsPaired] ──(False)──► [AMDevicePairWithCallback]
          │ (True)
          ▼
  [AMDeviceValidatePairing]
          │
          ▼
  [AMDeviceStartSession]
          │
          ▼
  [Execute actionFunc(device, getopt_options)]
          │
          ▼
  [exit_handler (Destructor Cleanup)]
    ├─► AMDeviceDisconnect
    └─► AMDeviceStopSession
```
*Diagram 2: Lifecycle state machine connecting `AMDevice` functions in `mobdevim/main.m`.*

### Key Functions and Cleanup
* **`connect_and_handle_device`**: Coordinates connection, pairing verification, session activation, prints connection details including interface type and device name, and executes the registered `actionFunc` callback [`mobdevim/main.m:95-141`].
* **`exit_handler`**: Marked with `__attribute__((destructor))` to ensure that when the CLI utility terminates, active sessions are cleanly terminated and disconnected via `AMDeviceDisconnect()` and `AMDeviceStopSession()` [`mobdevim/main.m:199-212`].

Sources: [`mobdevim/main.m:53-141`](), [`mobdevim/main.m:199-212`]()

---

# Page: Shared Helpers and Output Formatting

# Shared Helpers and Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/misc/NSArray+Output.h](mobdevim/misc/NSArray+Output.h)
- [mobdevim/misc/NSArray+Output.m](mobdevim/misc/NSArray+Output.m)
- [mobdevim/misc/Progress Bar/progressbar.c](mobdevim/misc/Progress Bar/progressbar.c)
- [mobdevim/misc/Progress Bar/progressbar.h](mobdevim/misc/Progress Bar/progressbar.h)
- [mobdevim/misc/Progress Bar/statusbar.c](mobdevim/misc/Progress Bar/statusbar.c)
- [mobdevim/misc/Progress Bar/statusbar.h](mobdevim/misc/Progress Bar/statusbar.h)
- [mobdevim/misc/helpers.h](mobdevim/misc/helpers.h)
- [mobdevim/misc/helpers.m](mobdevim/misc/helpers.m)

</details>



## Purpose and Scope

This section documents the shared infrastructure located in `mobdevim/misc/`. This subsystem provides global configuration management (`global_options`), terminal coloring, formatted debugging and error logging macros, robust MobileDevice service initialization helpers, dynamic Objective-C categorization for dual-mode text/plist output generation (`NSArray+Output`), and command-line progress/status indicator utilities. These modules form the underlying support layer utilized across all command handlers and device interaction flows in `mobdevim`.

Sources: `mobdevim/misc/helpers.h:1-150](), [mobdevim/misc/helpers.m:1-202]()`

---

## Global Options Structure (`option_params`)

The execution context and CLI parameter selections are maintained in a global struct instance named `global_options` of type `option_params`. This structure is initialized during command-line argument parsing and read throughout subcommand handlers.

```c
typedef struct {
    NSString *programBundleID;
    NSString *programArguments;
    NSString *springboardCommand;
    NSString *pushNotificationPayloadPath;
    NSString *ddiInstallPath;
    NSString *ddiSignatureInstallPath;
    BOOL quiet;
    DeviceSelection deviceSelection;
    NSString *expectedPartialUDID;
    BOOL choose_specific_device;
    int verbose;
} option_params;

extern option_params global_options;
```

`DeviceSelection` tracks the target device reference and interface preference:
```c
typedef struct {
    AMDeviceRef device;
    InterfaceType type;
} DeviceSelection;
```

Sources: `mobdevim/misc/helpers.h:106-139]()`

---

## Logging, Coloring, and Terminal Output Helpers

`mobdevim` supports terminal styling governed by environment variables such as `DSCOLOR`, `DSDEBUG`, and `DSPLIST`.

### Key Functions and Macros
* **`dcolor(dc_colors color)`**: Inspects the `DSCOLOR` environment variable via `dispatch_once` and returns ANSI escape sequence strings (`\e[36m`, `\e[33m`, `\e[95m`, `\e[91m`, `\e[34m`, `\e[90m`, `\e[1m`) or an empty string if disabled.
* **`colorEnd(void)`**: Resets terminal color codes if `DSCOLOR` is active.
* **`dsdebug(const char *format, ...)`**: Conditionally prints debug statements to `stdout` when the `DSDEBUG` environment variable is set and `global_options.quiet` is false.
* **`derror(STR_, ...)`**: Macro that formats error messages to `stderr`. If `global_options.verbose` is enabled, it automatically prepends the source file path and line number (`__FILE__`, `__LINE__`).
* **`ErrorMessageThenDie(const char *message, ...)`**: Outputs formatted errors to `stderr` and terminates process execution with exit code `1`.

```mermaid
graph TD
    A["CLI Call / Execution"] --> B{"Check global_options.quiet"}
    B -- "Yes" --> C["Suppress Output"]
    B -- "No" --> D{"Inspect Environment"}
    D -- "DSDEBUG" --> E["dsdebug() prints to stdout"]
    D -- "DSCOLOR" --> F["dcolor() applies ANSI sequences"]
    D -- "derror invoked" --> G{"Check global_options.verbose"}
    G -- "Verbose" --> H["Print File:Line prefix + Error"]
    G -- "Standard" --> I["Print Error string"]

    subcode1["mobdevim/misc/helpers.m:74-110"]
    subcode2["mobdevim/misc/helpers.h:59-68"]
```
Sources: `mobdevim/misc/helpers.h:51-68](), [mobdevim/misc/helpers.m:24-140]()`

---

## MobileDevice Service Initialization Macros

To streamline interactions with lockdown and companion daemons on the iOS device, `helpers.h` provides convenient wrapper macros over `AMDeviceSecureStartService()`.

* **`AMDStartService(_D, _S, _C)`**: Starts a secure service (`_S`) on device (`_D`), passing standard options (`InvalidateOnDetach`, `CloseOnInvalidate`, `UnlockEscrowBag`). Validates the resulting connection pointer (`_C`), logging detailed error strings via `derror` and returning the error code upon failure.
* **`AMDStartService_NOUNLOCK(_D, _S, _C)`**: Identical to `AMDStartService`, but omits the `UnlockEscrowBag` input key.
* **`handle_err(_D)`**: Evaluates an expression yielding an `amd_err`. If non-zero, logs file, line, and `AMDErrorString` representation before returning the error code.

```mermaid
graph TD
    Start["Caller Function"] --> CallMacro["AMDStartService(_D, _S, _C)"]
    CallMacro --> SecureService["AMDeviceSecureStartService(_D, _S, inputDict, _C)"]
    SecureService --> CheckConnection{"Is *_C valid connection?"}
    CheckConnection -- "No" --> LogError["derror() outputs AMDErrorString and file/line"]
    LogError --> ReturnErr["Return amd_err code"]
    CheckConnection -- "Yes" --> Proceed["Continue Service Operations"]

    subcode["mobdevim/misc/helpers.h:70-87"]
```
Sources: `mobdevim/misc/helpers.h:70-87]()`

---

## Plist vs. Text Output Formatting (`NSArray+Output`)

The codebase implements Objective-C categories on `NSObject`, `NSDictionary`, `NSArray`, `NSString`, `NSNumber`, and `NSDate` to support dual-mode rendering: human-readable colored terminal output or raw XML property lists (`plist`).

### Runtime Property Injection for Indentation
Using Objective-C associated objects (`objc_setAssociatedObject`), any `NSObject` can hold a `dsIndentOffset` property to track recursive nesting depths during formatting string generation.

```objc
@interface NSObject (Output)
@property (nonatomic, strong) NSNumber* dsIndentOffset;
@end
```

### Output Routing Mechanism
* If the `DSPLIST` environment variable is present (`getenv("DSPLIST") != NULL`), methods like `- (const char *)dsformattedOutput` construct XML tags (`<dict>`, `<array>`, `<key>`, `<string>`, `<true/>`, `<false/>`) complete with plist headers and DOCTYPE declarations for root containers.
* Otherwise, collections are formatted using indentation, bracket delimiters (`[]`, `{}`), and cyan keys via `dcolor(dc_cyan)`.

| Data Type | Text Mode Representation | Plist Mode Representation (`DSPLIST`) |
| :--- | :--- | :--- |
| **`NSArray`** | Indented lines with bold brackets `[...]` | `<array>` ... `</array>` block with XML preamble |
| **`NSDictionary`** | Indented key-value pairs (`Key: Value`) with bold braces `{...}` | `<dict>` ... `</dict>` block with `<key>` tags |
| **`NSNumber`** | Numeric or boolean text value | `<string>` or `<true/>`/`<false/>` XML elements |
| **`NSDate`** | Formatted string (`MMMM d, yyyy h:mm a`) | ISO/standard date or string representation |

Sources: `mobdevim/misc/NSArray+Output.h:1-25](), [mobdevim/misc/NSArray+Output.m:1-184]()`

---

## Progress Bar and Status Bar UI

For long-running tasks (such as device backups, application transfers, or disk image mounting), `mobdevim` includes command-line progress indicators that render directly to `stderr`.

### Progress Bar (`progressbar`)
Managed via functions in `progressbar.c`, a progress bar tracks maximum steps, elapsed time, and dynamic remaining time (ETA).
* **`progressbar_new(const char *label, unsigned long max)`**: Allocates and initializes a progress bar with default format `|=|`.
* **`progressbar_new_with_format(const char *label, unsigned long max, const char *format)`**: Customizes border and fill characters.
* **`progressbar_inc(progressbar *bar)` / `progressbar_update(...)`**: Increments/sets progress state and triggers screen redraws utilizing terminal width calculations (`tgetent`/`tgetnum`).
* **`progressbar_finish(progressbar *bar)`**: Completes the progress bar, prints a newline, and frees allocated memory.

### Status Bar (`statusbar`)
Used for indefinite background operations requiring a spinning or sequential animation indicator (e.g., `-\|/`).
* **`statusbar_new(const char *label)`**: Initializes a status bar with default rotation frames.
* **`statusbar_inc(statusbar *bar)`**: Advances the animation frame index and updates the display via backspace escape sequences (`\b`).
* **`statusbar_finish(statusbar *bar)`**: Cleans up the line and prints total elapsed duration formatted as `HHH:MM:SS`.

Sources: `mobdevim/misc/Progress Bar/progressbar.c:1-212](), [mobdevim/misc/Progress Bar/progressbar.h:1-96](), [mobdevim/misc/Progress Bar/statusbar.c:1-117](), [mobdevim/misc/Progress Bar/statusbar.h:1-61]()`

---

# Page: MobileDevice Private API Bindings

# MobileDevice Private API Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/misc/ExternalDeclarations.h](mobdevim/misc/ExternalDeclarations.h)
- [mobdevim/process/mobile_device.h](mobdevim/process/mobile_device.h)
- [mobdevim/process/mobile_device.mm](mobdevim/process/mobile_device.mm)

</details>



## Purpose and Scope

Section 2.4 covers the low-level private API bindings used by `mobdevim` to communicate with iOS devices over USB and Wi-Fi. Because Apple does not expose a public API for device management, lockdown services, Apple File Connection (AFC), and backup routines, `mobdevim` relies on runtime dynamic loading (`dlopen`/`dlsym`) of Apple's private `MobileDevice.framework` via `mobile_device_lib_t` [mobdevim/process/mobile_device.h:27-70](), [mobdevim/process/mobile_device.mm:8-48](), alongside structural declarations, error types, and operation macros defined in `ExternalDeclarations.h` [mobdevim/misc/ExternalDeclarations.h:1-168]().

Sources: [mobdevim/misc/ExternalDeclarations.h:1-168](), [mobdevim/process/mobile_device.h:1-74](), [mobdevim/process/mobile_device.mm:1-157]()

---

## 1. Dynamic Library Resolution: `mobile_device_lib_t`

To avoid hard linking against Apple's proprietary frameworks (which are absent on non-macOS hosts or standard SDK paths), `mobdevim` implements a dynamic loading facade via `mobile_device_lib_t` [mobdevim/process/mobile_device.h:27-70](). 

The `load()` method invokes `dlopen()` on the private framework path `/System/Library/PrivateFrameworks/MobileDevice.framework/MobileDevice` with `RTLD_NOW` [mobdevim/process/mobile_device.mm:13-14](). It then resolves core device lifecycle and service connection functions using `dlsym()` wrapped by the `BINDFUN` macro [mobdevim/process/mobile_device.mm:21-44](). If any required symbol is missing, `unload()` is triggered and the loader returns `false` [mobdevim/process/mobile_device.mm:23-28]().

```mermaid
graph TD
  A["CLI Command Invocation"] --> B["mobile_device_lib_t::load()"]
  B --> C["dlopen /System/Library/PrivateFrameworks/MobileDevice.framework/MobileDevice"]
  C --> D["dlsym AMDeviceNotificationSubscribe"]
  C --> E["dlsym AMDeviceSecureStartService"]
  C --> F["dlsym AMDServiceConnectionSend"]
  D & E & F --> G["Global Instance MobileDevice"]
```
*Sources:* [mobdevim/process/mobile_device.h:27-70](), [mobdevim/process/mobile_device.mm:8-48]()

The global singleton `MobileDevice` exposes safe C++ wrapper methods for underlying function pointers, including:
* `AMDeviceNotificationSubscribe` / `AMDeviceNotificationUnsubscribe` [mobdevim/process/mobile_device.h:33-34](), [mobdevim/process/mobile_device.mm:61-75]()
* `AMDeviceConnect`, `AMDeviceIsPaired`, `AMDeviceValidatePairing` [mobdevim/process/mobile_device.h:36-38](), [mobdevim/process/mobile_device.mm:84-99]()
* `AMDeviceStartSession`, `AMDeviceStopSession`, `AMDeviceDisconnect` [mobdevim/process/mobile_device.h:39-41](), [mobdevim/process/mobile_device.mm:102-117]()
* `AMDeviceSecureStartService` [mobdevim/process/mobile_device.h:42](), [mobdevim/process/mobile_device.mm:120-127]()
* `AMDServiceConnectionInvalidate`, `AMDServiceConnectionGetSocket`, `AMDServiceConnectionSend`, `AMDServiceConnectionReceive` [mobdevim/process/mobile_device.h:43-46](), [mobdevim/process/mobile_device.mm:130-157]()

Sources: [mobdevim/process/mobile_device.h:27-70](), [mobdevim/process/mobile_device.mm:1-157]()

---

## 2. Core Device Structures and Interface Types

`ExternalDeclarations.h` declares underlying C structures, opaque handles, and interface preferences mirroring the internal layout of Apple's `MobileDevice` types [mobdevim/misc/ExternalDeclarations.h:1-168]().

### The `AMDevice` Structure
The packed `_AMDevice` struct defines internal fields used during device session tracking, such as `deviceID` (`CFStringRef`), `connection_type`, `lockdown_conn`, `session`, `mutex_lock`, `service_name`, and `network_address` [mobdevim/misc/ExternalDeclarations.h:37-52](). It is aliased to `AMDeviceRef` [mobdevim/misc/ExternalDeclarations.h:57]().

### Connection Status and Interface Preferences
* `DeviceConnectionStatus`: Enum tracking connection states such as `DeviceConnectionStatusConnect` (1), `DeviceConnectionStatusDisconnected` (2), and `DeviceConnectionPairRequest` (4) [mobdevim/misc/ExternalDeclarations.h:64-70]().
* `InterfaceType`: Differentiates between USB and Wi-Fi transport channels (`InterfaceTypeUSB` = 1, `InterfaceTypeWIFI` = 2, `InterfaceTypeYOLODontCare` = 0) [mobdevim/misc/ExternalDeclarations.h:102-106]().

```mermaid
graph TD
  sub:AMDevice["AMDeviceRef Struct"]
  sub:AMDevice -->|Contains| fieldDeviceID["deviceID CFStringRef"]
  sub:AMDevice -->|Contains| fieldConnType["connection_type int32_t"]
  sub:AMDevice -->|Contains| fieldLockdown["lockdown_conn void*"]
  sub:AMDevice -->|Contains| fieldSession["session CFStringRef"]
  
  sub:Interface["InterfaceType Enum"]
  sub:Interface --> typeUSB["InterfaceTypeUSB = 1"]
  sub:Interface --> typeWIFI["InterfaceTypeWIFI = 2"]
  sub:Interface --> typeYOLO["InterfaceTypeYOLODontCare = 0"]
```
*Sources:* [mobdevim/misc/ExternalDeclarations.h:37-52](), [mobdevim/misc/ExternalDeclarations.h:102-106]()

Sources: [mobdevim/misc/ExternalDeclarations.h:37-106]()

---

## 3. AFC File Operations and Backup Subsystem Bindings

File transfer, sandbox navigation, and device backups utilize dedicated API sets declared in `ExternalDeclarations.h` [mobdevim/misc/ExternalDeclarations.h:109-168]().

### Apple File Connection (AFC) Bindings
AFC operations manage file descriptors and remote directory operations over an AFC service connection (`AFCConnectionRef`) [mobdevim/misc/ExternalDeclarations.h:62](). Key functions include:
* File I/O: `AFCFileRefOpen`, `AFCFileRefClose`, `AFCFileRefSeek`, `AFCFileRefTell`, `AFCFileRefRead`, `AFCFileRefWrite`, `AFCFileRefSetFileSize` [mobdevim/misc/ExternalDeclarations.h:127-134]().
* Operation Scheduling: `AFCConnectionSubmitOperation` (asynchronous callback) and `AFCConnectionProcessOperation` (synchronous with timeout) [mobdevim/misc/ExternalDeclarations.h:143-145]().
* Error Handling: `AFCCopyErrorString` translating `afc_err` numeric error codes into human-readable descriptions [mobdevim/misc/ExternalDeclarations.h:158]().

### Apple Mobile Sync (AMS) Backup Subsystem
Backup routines are driven through the `AMS` family of functions [mobdevim/misc/ExternalDeclarations.h:116-120]():
* `AMSInitialize(NSString *backupPath)`: Initializes the backup context [mobdevim/misc/ExternalDeclarations.h:118]().
* `AMSBackupWithOptions(...)`: Executes device backups with custom options and progress reporting via `AMSBackupProgressCallback` [mobdevim/misc/ExternalDeclarations.h:117-119]().
* `AMSCleanup(void)`: Teardown and resource release [mobdevim/misc/ExternalDeclarations.h:120]().

Sources: [mobdevim/misc/ExternalDeclarations.h:109-168]()

---

# Page: Application Management Commands

# Application Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Install Application/install_application.m](mobdevim/Install Application/install_application.m)
- [mobdevim/List Applications/list_applications.m](mobdevim/List Applications/list_applications.m)

</details>



## Purpose and Scope

The application management subsystem within `mobdevim` provides command-line interfaces for querying, installing, removing, launching, and debugging applications on connected iOS devices. These capabilities wrap private Apple APIs from the `MobileDevice` framework and auxiliary developer services. 

This is a parent page providing a high-level overview of the application lifecycle commands. For comprehensive technical details on specific commands, refer to the following child pages:
- [Install, Uninstall and List Applications](#3.1)
- [Launching Applications (-o)](#3.2)
- [Debugging Applications with LLDB (-d/-D)](#3.3)

---

## Architecture Overview

Application management commands interact directly with target `AMDeviceRef` handles, invoking secure transfer, package installation, bundle lookup, and remote process control.

### Natural Language Space to Code Entity Space: Application Commands

The following diagram bridges high-level user intents to specific implementation files and functions within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List Installed Apps (-l)"]
        B["Install Package (-i)"]
        C["Uninstall App (-u)"]
        D["Launch Program (-o)"]
        E["Debug with LLDB (-d/-D)"]
    end

    subgraph "Code Entity Space"
        F["list_applications() \n mobdevim/List Applications/list_applications.m:14"]
        G["install_application() \n mobdevim/Install Application/install_application.m:39"]
        H["Uninstall Service / AFC \n mobdevim/"]
        I["open_program() \n mobdevim/"]
        J["debug_application() \n mobdevim/"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [mobdevim/Install Application/install_application.m:39-81](), [mobdevim/List Applications/list_applications.m:14-77]()

---

## 3.1 Install, Uninstall and List Applications

The `-i`, `-u`, and `-l` flags handle package deployment, removal, and inventory queries. 
- **Installation (`-i`)**: Utilizes `AMDeviceSecureTransferPath` to upload bundles to the device staging area, followed by `AMDeviceSecureInstallApplication` with progress reporting hooks [mobdevim/Install Application/install_application.m:56-65]().
- **Listing (`-l`)**: Queries installed bundles using `AMDeviceLookupApplications`, filtering metadata such as `ProfileValidated`, `ApplicationType`, and `SBAppTags` to color-code or dump property lists [mobdevim/List Applications/list_applications.m:20-72]().
- **Uninstallation (`-u`)**: Interacts with the device uninstall service to remove target bundles by identifier.

For full implementation details, see [Install, Uninstall and List Applications](#3.1).

Sources: [mobdevim/Install Application/install_application.m:1-82](), [mobdevim/List Applications/list_applications.m:1-78]()

---

## 3.2 Launching Applications (-o)

The `-o` flag starts installed binaries on the device sandbox. It performs bundle identifier lookups, constructs environment variable dictionaries and launch arguments, and communicates with device instrumentation daemons (`com.apple.instruments.remoteserver`) to spawn processes under control.

For full implementation details, see [Launching Applications (-o)](#3.2).

Sources: [mobdevim/Install Application/install_application.m:1-82]()

---

## 3.3 Debugging Applications with LLDB (-d/-D)

The `-d` and `-D` flags initiate debugging sessions against device processes. This involves connecting to the remote `debugserver` service, proxying sockets over local loopback using `CFSocket`, extracting embedded stub targets (`WOMP.app`), and auto-generating LLDB configuration scripts for developer workflows.

For full implementation details, see [Debugging Applications with LLDB (-d/-D)](#3.3).

Sources: [mobdevim/Install Application/install_application.m:1-82]()

---

# Page: Install, Uninstall and List Applications

# Install, Uninstall and List Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Delete Application/delete_application.h](mobdevim/Delete Application/delete_application.h)
- [mobdevim/Delete Application/delete_application.m](mobdevim/Delete Application/delete_application.m)
- [mobdevim/Install Application/install_application.h](mobdevim/Install Application/install_application.h)
- [mobdevim/Install Application/install_application.m](mobdevim/Install Application/install_application.m)
- [mobdevim/List Applications/list_applications.h](mobdevim/List Applications/list_applications.h)
- [mobdevim/List Applications/list_applications.m](mobdevim/List Applications/list_applications.m)

</details>



This section covers the implementation details for application management commands (`-i`, `-u`, and `-l`), which correspond to installing, uninstalling, and listing/inspecting applications on an attached iOS device via Apple's private `MobileDevice` framework.

---

## Overview and Scope

Application management in `mobdevim` interacts directly with device services like `com.apple.mobile.installation_proxy` and leverages APIs such as `AMDeviceSecureInstallApplication`, `AMDeviceSecureUninstallApplication`, and `AMDeviceLookupApplications`. 

The core capabilities documented in this section include:
- **Installation (`-i`)**: Transferring and installing `.ipa` packages with real-time progress callbacks.
- **Uninstallation (`-u`)**: Removing apps by bundle identifier via the installation proxy service after checking existence and optionally prompting for confirmation.
- **Listing & Inspection (`-l`)**: Querying application metadata with filter options, attribute projection, color-coded classification (System, Internal, Developer, Hidden), and raw property list formatting.

---

## Installation Implementation (`-i`)

The installation command is implemented in `mobdevim/Install Application/install_application.m` and `mobdevim/Install Application/install_application.h`. It takes an options dictionary containing the path to the application archive.

### Key Flow and Functions
1. **Validation**: Verifies that the path provided via `kInstallApplicationPath` (`mobdevim/Install Application/install_application.m:41-47` [mobdevim/Install Application/install_application.m:41-47]()) exists on disk.
2. **Transfer**: Uses `AMDeviceSecureTransferPath` to upload the application bundle to the device (`mobdevim/Install Application/install_application.m:56-60` [mobdevim/Install Application/install_application.m:56-60]()).
3. **Progress Reporting**: The `installCallback` function parses `PercentComplete` keys from the dictionary returned during transfer and installation, updating a terminal progress bar (`mobdevim/Install Application/install_application.m:17-27` [mobdevim/Install Application/install_application.m:17-27]()).
4. **Execution**: Invokes `AMDeviceSecureInstallApplication` to complete the installation (`mobdevim/Install Application/install_application.m:57` [mobdevim/Install Application/install_application.m:57](), `mobdevim/Install Application/install_application.m:65` [mobdevim/Install Application/install_application.m:65]()).

```mermaid
graph TD
    A["CLI Option parsing (-i)"] --> B["install_application()"]
    B --> C["Verify file at kInstallApplicationPath"]
    C --> D["AMDeviceSecureTransferPath()"]
    D --> E["installCallback() (Progress Bar)"]
    E --> F["AMDeviceSecureInstallApplication()"]
    F --> G{"Error?"}
    G -- Yes --> H["printInstallErrorAndDie()"]
    G -- No --> I["Success Output"]

    sub:InstallSources ["Sources: mobdevim/Install Application/install_application.m"]
```
Sources: `mobdevim/Install Application/install_application.m`

---

## Uninstallation Implementation (`-u`)

The uninstallation logic resides in `mobdevim/Delete Application/delete_application.m` and `mobdevim/Delete Application/delete_application.h`.

### Key Flow and Functions
1. **Bundle ID Retrieval**: Reads the bundle identifier from options via `kDeleteApplicationIdentifier` (`mobdevim/Delete Application/delete_application.m:17` [mobdevim/Delete Application/delete_application.m:17]()).
2. **Lookup Check**: Queries applications using `AMDeviceLookupApplications` to ensure the bundle identifier exists before attempting removal (`mobdevim/Delete Application/delete_application.m:23-27` [mobdevim/Delete Application/delete_application.m:23-27]()).
3. **Prompt**: If not running in quiet mode, requests user confirmation (`mobdevim/Delete Application/delete_application.m:29-35` [mobdevim/Delete Application/delete_application.m:29-35]()).
4. **Service Connection**: Starts the `com.apple.mobile.installation_proxy` service via `AMDeviceSecureStartService` (`mobdevim/Delete Application/delete_application.m:37-39` [mobdevim/Delete Application/delete_application.m:37-39]()).
5. **Uninstall Command**: Calls `AMDeviceSecureUninstallApplication` using the established service connection (`mobdevim/Delete Application/delete_application.m:43` [mobdevim/Delete Application/delete_application.m:43]()).

```mermaid
graph TD
    A["CLI Option (-u)"] --> B["delete_application()"]
    B --> C["AMDeviceLookupApplications()"]
    C --> D{"Exists?"}
    D -- No --> E["Print Error & Exit"]
    D -- Yes --> F{"Quiet Mode?"}
    F -- No --> G["Prompt User [Y/N]"]
    F -- Yes --> H["AMDeviceSecureStartService(installation_proxy)"]
    G --> H
    H --> I["AMDeviceSecureUninstallApplication()"]
    I --> J{"Error?"}
    J -- Yes --> K["Print Error & Return 1"]
    J -- No --> L["Success Output"]

    sub:DeleteSources ["Sources: mobdevim/Delete Application/delete_application.m"]
```
Sources: `mobdevim/Delete Application/delete_application.m`

---

## Listing and Key Filtering Implementation (`-l`)

Listing applications is handled in `mobdevim/List Applications/list_applications.m` and `mobdevim/List Applications/list_applications.h`. It supports both high-level summaries of all installed bundle identifiers and detailed key-value dumps of specific applications.

### Attribute Querying and Filtering
- **All Applications**: Queries apps with specific attribute projection filters (`ProfileValidated`, `CFBundleIdentifier`, `SBAppTags`, `ApplicationType`, `CFBundleDisplayName`) to optimize lookup performance (`mobdevim/List Applications/list_applications.m:47` [mobdevim/List Applications/list_applications.m:47]()).
- **Color-Coded Classification**: Categorizes output based on installation profile or app type (`mobdevim/List Applications/list_applications.m:52-60` [mobdevim/List Applications/list_applications.m:52-60]()):
  - **Developer / ProfileValidated**: Cyan (`mobdevim/List Applications/list_applications.m:52-53` [mobdevim/List Applications/list_applications.m:52-53]())
  - **Internal**: Magenta (`mobdevim/List Applications/list_applications.m:54-55` [mobdevim/List Applications/list_applications.m:54-55]())
  - **Hidden (SBAppTags)**: Yellow (`mobdevim/List Applications/list_applications.m:56-57` [mobdevim/List Applications/list_applications.m:56-57]())
  - **System**: Red (`mobdevim/List Applications/list_applications.m:58-59` [mobdevim/List Applications/list_applications.m:58-59]())
- **Specific App Inspection**: When an application name and optional key are provided (`kListApplicationsName`, `kListApplicationsKey`), it extracts specific properties and prints them formatted or as raw property lists when `DSPLIST` environment variables are detected (`mobdevim/List Applications/list_applications.m:19-44` [mobdevim/List Applications/list_applications.m:19-44]()).

```mermaid
graph TD
    A["CLI Option (-l)"] --> B["list_applications()"]
    B --> C{"AppName Provided?"}
    C -- No --> D["AMDeviceLookupApplications(Attributes: ProfileValidated, SBAppTags, etc.)"]
    D --> E["Iterate & Apply Color Rules (System, Internal, Developer, Hidden)"]
    E --> F["Print Bundle ID Summary"]
    C -- Yes --> G["AMDeviceLookupApplications(ReturnAttributes: YES)"]
    G --> H{"Key Provided?"}
    H -- Yes --> I["Extract Property Key & Format Output"]
    H -- No --> J["Dump Full Application Dictionary"]

    sub:ListSources ["Sources: mobdevim/List Applications/list_applications.m"]
```
Sources: `mobdevim/List Applications/list_applications.m`

---

## Summary of Constants and Options

| Command / File | Option Constants | Description |
| :--- | :--- | :--- |
| **Install** (`install_application.m`) | `kInstallApplicationPath` | File system path to the target `.ipa` file (`mobdevim/Install Application/install_application.h:14` [mobdevim/Install Application/install_application.h:14]()). |
| **Delete** (`delete_application.m`) | `kDeleteApplicationIdentifier` | Target bundle identifier to remove (`mobdevim/Delete Application/delete_application.h:14` [mobdevim/Delete Application/delete_application.h:14]()). |
| **List** (`list_applications.m`) | `kListApplicationsName`, `kListApplicationsKey` | Specific app name and sub-property key for granular inspection (`mobdevim/List Applications/list_applications.h:14-17` [mobdevim/List Applications/list_applications.h:14-17]()). |

Sources: `mobdevim/Install Application/install_application.h`, `mobdevim/Delete Application/delete_application.h`, `mobdevim/List Applications/list_applications.h`

---

# Page: Launching Applications (-o)

# Launching Applications (-o)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Open Program/open_program.h](mobdevim/Open Program/open_program.h)
- [mobdevim/Open Program/open_program.mm](mobdevim/Open Program/open_program.mm)

</details>



## Purpose and Scope

This page documents the application launching mechanism implemented in `open_program.mm` (`-o` flag). It covers target application bundle lookup via Apple's MobileDevice APIs, command-line argument extraction, environment variable parsing, and process control delegation to the `com.apple.instruments.remoteserver` service.

Sources: `[mobdevim/Open Program/open_program.mm:16-64]()`, `[mobdevim/Open Program/open_program.h:13-20]()`

---

## Application Lookup and Validation

The `open_program` function accepts an `AMDeviceRef` device handle and an options dictionary. It initiates the process by retrieving installed application metadata using `AMDeviceLookupApplications` with attributes enabled and launch-prohibited applications included.

```objc
NSString *name = global_options.programBundleID;
NSDictionary *dict = nil;
mach_error_t err = AMDeviceLookupApplications(d, @{ @"ReturnAttributes": @YES, @"ShowLaunchProhibitedApps" : @YES }, &dict);
```

If the lookup fails or the target bundle identifier (`global_options.programBundleID`) is absent, execution terminates with an error. Upon a successful dictionary return, the target app's parameter dictionary is extracted, verifying both the bundle installation path and the exact `CFBundleIdentifier`.

Sources: `[mobdevim/Open Program/open_program.mm:18-41]()`

---

## Argument and Environment Variable Parsing

Once the application identity is validated, the execution context parses user-supplied arguments and environment variables:

1. **Arguments**: Retrieved directly from `global_options.programArguments` and split into an array via space separation.
2. **Environment Variables**: Extracted from the `options` dictionary using the `kProcessEnvVars` key. Each string entry (formatted as `KEY=VALUE`) is split into component parts to populate a mutable dictionary (`dictionaryEnvironment`). Malformed environment strings missing the `=` delimiter are logged to standard error and skipped.

Sources: `[mobdevim/Open Program/open_program.mm:43-56]()`

---

## Process Launch via Instruments

After parsing the configuration, `open_program` establishes a connection to the remote instruments service via `connect_to_instruments_server(d)`. It then invokes `launch_application`, passing the service connection, bundle identifier, argument array, and environment dictionary.

```objc
am_device_service_connection* instruments_connection = (__bridge am_device_service_connection*) connect_to_instruments_server(d);

launch_application(instruments_connection, bundleID.UTF8String, [arguments componentsSeparatedByString:@" "], dictionaryEnvironment);
```

Sources: `[mobdevim/Open Program/open_program.mm:59-62]()`

---

## Data Flow Diagram

```mermaid
graph TD
    A["CLI Command (-o)"] --> B["open_program(AMDeviceRef d, NSDictionary *options)"]
    B --> C["AMDeviceLookupApplications()"]
    C --> D["Extract bundleID and Path"]
    D --> E["Parse global_options.programArguments"]
    D --> F["Parse kProcessEnvVars into dictionaryEnvironment"]
    E --> G["connect_to_instruments_server(d)"]
    F --> G
    G --> H["launch_application()"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[mobdevim/Open Program/open_program.mm:16-64]()`

---

## Natural Language to Code Entity Space Mapping

The following diagram bridges conceptual actions performed during application launch to their concrete implementations within the codebase.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["Bundle Identifier Lookup"]
        NL2["Environment Variable Parsing"]
        NL3["Instruments Connection"]
        NL4["Remote Process Launch"]
    end

    subgraph "CodeEntitySpace"
        CE1["AMDeviceLookupApplications"]
        CE2["dictionaryEnvironment"]
        CE3["connect_to_instruments_server"]
        CE4["launch_application"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4

    style NL1 fill:#fff,stroke:#333,stroke-width:1px
    style NL2 fill:#fff,stroke:#333,stroke-width:1px
    style NL3 fill:#fff,stroke:#333,stroke-width:1px
    style NL4 fill:#fff,stroke:#333,stroke-width:1px
    style CE1 fill:#fff,stroke:#333,stroke-width:1px
    style CE2 fill:#fff,stroke:#333,stroke-width:1px
    style CE3 fill:#fff,stroke:#333,stroke-width:1px
    style CE4 fill:#fff,stroke:#333,stroke-width:1px
```
Sources: `[mobdevim/Open Program/open_program.mm:18-62]()`, `[mobdevim/Open Program/open_program.h:17-17]()`

---

# Page: Debugging Applications with LLDB (-d/-D)

# Debugging Applications with LLDB (-d/-D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Debug Application/debug_application.h](mobdevim/Debug Application/debug_application.h)
- [mobdevim/Debug Application/debug_application.m](mobdevim/Debug Application/debug_application.m)

</details>



## Purpose and Scope
This page details the implementation of application debugging facilities in `mobdevim` via the `-d` and `-D` CLI options, defined primarily in `debug_application.m` [mobdevim/Debug Application/debug_application.m:1-302] and `debug_application.h` [mobdevim/Debug Application/debug_application.h:1-18]. It covers launching and attaching to remote iOS processes using Apple's `debugserver` service, proxying local loopback traffic through `CFSocket` connections, extracting an embedded dummy target (`WOMP.app`) from Mach-O binary sections, and generating automated LLDB setup scripts.

---

## Dummy Target Extraction (`extractDummyTarget`)

To initiate a debug session on a locked down iOS device without a fully compiled/signed app on disk for certain attachment workflows, `mobdevim` relies on an embedded dummy target payload. The function `extractDummyTarget(NSString *name)` handles checking, extraction, and unzipping of this target.

```
┌────────────────────────────────────────────────────────┐
│ mobdevim Binary Execution                              │
│   └── getsectiondata(&_mh_execute_header, "__TEXT", ...) │
└───────────────────────────┬────────────────────────────┘
                            │ Raw blob bytes
                            ▼
┌────────────────────────────────────────────────────────┐
│ /tmp/SBTargetDummy/dsblob                              │
│   └── /usr/bin/unzip (via NSTask)                      │
└───────────────────────────┬────────────────────────────┘
                            │ Extracted payload
                            ▼
┌────────────────────────────────────────────────────────┐
│ /tmp/SBTargetDummy/WOMP.app                            │
└────────────────────────────────────────────────────────┘
```
*Figure 1: Dummy target extraction flow bridging Mach-O segments to the filesystem.*

Sources: `[mobdevim/Debug Application/debug_application.m:24-73]()`

Key implementation details of `extractDummyTarget`:
* **Path Management**: Checks if the target path exists inside `/tmp/SBTargetDummy/`, creating intermediate directories via `NSFileManager` if necessary [mobdevim/Debug Application/debug_application.m:31-44].
* **Mach-O Section Extraction**: Locates the binary blob using `getsectiondata` targeting `__TEXT`, `__SBDummyTarget` from the main executable header `_mh_execute_header` [mobdevim/Debug Application/debug_application.m:47-52].
* **Unzipping via `NSTask`**: Writes the raw bytes to `DUMMY_TARGET_BLOB` (`/tmp/SBTargetDummy/dsblob`) [mobdevim/Debug Application/debug_application.m:54] and spawns `/usr/bin/unzip` with arguments `@[`-q`, DUMMY_TARGET_BLOB, `-d`, targetFolder]` to unpack `WOMP.app` [mobdevim/Debug Application/debug_application.m:56-66].

Sources: `[mobdevim/Debug Application/debug_application.m:24-73]()`

---

## CFSocket Proxy Architecture

Because LLDB connects to a local loopback port (`127.0.0.1`), but communication must reach the device's `debugserver` service over a lockdown or usbmux channel, `mobdevim` implements a TCP-to-socket proxy structure (adapted from `ios-deploy` under GPL v3) [mobdevim/Debug Application/debug_application.m:104-105].

```
┌───────────────────────────────────────────┐
│ LLDB Client                               │
└─────────────────────┬─────────────────────┘
                      │ Local TCP Socket
                      ▼
┌───────────────────────────────────────────┐
│ server_socket / lldb_socket (CFSocketRef) │
│   ├── lldb_callback()                     │
│   └── server_callback()                   │
└─────────────────────┬─────────────────────┘
                      │ fdvendor_callback()
                      ▼
┌───────────────────────────────────────────┤
│ iOS Device debugserver Service            │
└───────────────────────────────────────────┘
```
*Figure 2: CFSocket proxy routing data between LLDB and remote debugserver.*

Sources: `[mobdevim/Debug Application/debug_application.m:104-180]()`

The proxying mechanism is split into three primary CFSocket callback functions:
* **`fdvendor_callback()`**: Listens for incoming socket accept events on the local listener socket, wrapping the native handle into `lldb_socket` using `CFSocketCreateWithNative`, sets `TCP_NODELAY`, and adds it to the main run loop [mobdevim/Debug Application/debug_application.m:165-179].
* **`lldb_callback()`**: Invoked when data arrives from the local LLDB client socket. It reads data and writes it directly to `lldbfd` (the connection linked to the device-side service) [mobdevim/Debug Application/debug_application.m:112-131].
* **`server_callback()`**: Invoked when data arrives from the remote server/device side, mirroring bytes back into `lldb_socket` via `write()` [mobdevim/Debug Application/debug_application.m:134-149].

Sources: `[mobdevim/Debug Application/debug_application.m:106-180]()`

---

## LLDB Setup Script Generation

To automate the debugging session, `mobdevim` dynamically writes a command script to `LLDB_SCRIPT_PATH` (`/tmp/mobdevim_setupscript`) [mobdevim/Debug Application/debug_application.m:18] that LLDB can source upon startup.

```c
void generateSetupScript(const char *localExecutablePath, const char * remoteExecutablePath, const char *launchCommand, int port) {
    NSString *setupScript =
@"platform select remote-ios\n\
target create \"%s\"\n\
script lldb.target.module[0].SetPlatformFileSpec(lldb.SBFileSpec(\"%s\"))\n\
process connect connect://127.0.0.1:%d\n";
...
```
Sources: `[mobdevim/Debug Application/debug_application.m:75-99]()`

* **Platform Selection**: Selects `remote-ios` as the active target platform [mobdevim/Debug Application/debug_application.m:77].
* **Target Creation**: Creates the target pointing to `localExecutablePath` [mobdevim/Debug Application/debug_application.m:78].
* **File Specification Override**: Invokes Python scripting inside LLDB via `script lldb.target.module[0].SetPlatformFileSpec(lldb.SBFileSpec(...))` to align remote paths with local symbols [mobdevim/Debug Application/debug_application.m:79].
* **Loopback Connection**: Connects the debugger process to `127.0.0.1` at the dynamically assigned proxy `port` [mobdevim/Debug Application/debug_application.m:80].
* **Quick Launch Generation**: If `kDebugQuickLaunch` options are specified, `generateLaunchString()` builds a launch command wrapper utilizing `process launch -X true` with environment variables (`kProcessEnvVars`) [mobdevim/Debug Application/debug_application.m:151-163].

Sources: `[mobdevim/Debug Application/debug_application.m:75-163]()`

---

# Page: Instruments / DTX Subsystem

# Instruments / DTX Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Instruments/instruments.m](mobdevim/Instruments/instruments.m)
- [mobdevim/process/ios_instruments_client.mm](mobdevim/process/ios_instruments_client.mm)
- [mobdevim/process/process.mm](mobdevim/process/process.mm)

</details>



## Purpose and Scope

The Instruments / DTX Subsystem in `mobdevim` provides the client-side infrastructure required to communicate with Apple's `com.apple.instruments.remoteserver` service running on target iOS devices. This subsystem enables high-level device management features such as querying running processes, terminating applications, launching remote tasks, and leveraging Instruments private framework classes. 

Because this is a parent page, this document provides a high-level overview of the subsystem's architecture. Deep technical specifications, implementation details, and serialization protocols are delegated to the child pages.

Sources: `mobdevim/process/process.mm:20-35`(), `mobdevim/process/ios_instruments_client.mm:113-137`()

---

## 4.1. DTX Protocol and Message Encoding

Communication with the remote instruments server relies on the Developer Tools Exchange (DTX) protocol. The client establishes a secure or raw service connection, sets up channels, and transmits serialized auxiliary parameters (`message_aux_t`) wrapped in DTX message headers. Depending on the target iOS version, `mobdevim` negotiates either a raw socket connection (`com.apple.instruments.remoteserver`) or an SSL-wrapped proxy connection (`com.apple.instruments.remoteserver.DVTSecureSocketProxy`).

```mermaid
title "DTX Client Connection and Message Serialization"
graph TD
    A["connect_to_instruments_server"] --> B["AMDeviceSecureStartService"]
    B -->|"Raw Service Fails"| C["AMDeviceSecureStartService DVTSecureSocketProxy"]
    C -->|"SSL Enabled"| D["ssl_enabled = true"]
    E["message_aux_t"] --> F["append_obj / append_int / append_long"]
    F --> G["get_bytes"]
    G --> H["Serialized bytevec_t Header & Payload"]
```
Sources: `mobdevim/process/process.mm:20-49`(), `mobdevim/process/ios_instruments_client.mm:26-78`()

For details, see [DTX Protocol and Message Encoding](#4.1).

---

## 4.2. Process Listing and Control (-p, -k)

Process management commands—specifically listing running processes (`-p`) and terminating targets (`-k`)—utilize the connection established with the instruments server to query device state or issue process control signals. When a user requests a kill operation by name rather than PID, `mobdevim` retrieves the process list, performs name-to-PID matching, and issues termination requests to the matched processes.

```mermaid
title "Process Listing and Termination Flow"
graph TD
    A["kill_process"] --> B["connect_to_instruments_server"]
    B --> C["Check kProcessKillPID Option"]
    C -->|"Is Name"| D["get_proclist_matching_name"]
    C -->|"Is PID"| E["kill serviceConnection"]
    D --> F["Iterate pids"]
    F --> E
    G["running_processes"] --> H["connect_to_instruments_server"]
    H --> I["print_proclist"]
```
Sources: `mobdevim/process/process.mm:51-80`(), `mobdevim/process/process.mm:82-138`()

For details, see [Process Listing and Control (-p, -k)](#4.2).

---

## 4.3. Instruments Plugin Interfaces

The `mobdevim` codebase incorporates definitions and declarations intended to interface with private DVT (Developer Tools) and Instruments frameworks. These interfaces support auxiliary tooling and plugin structures used when interacting with deeper debugging and profiling services on the device.

Sources: `mobdevim/Instruments/instruments.m:1-17`()

For details, see [Instruments Plugin Interfaces](#4.3).

---

# Page: DTX Protocol and Message Encoding

# DTX Protocol and Message Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/process/cftypes.h](mobdevim/process/cftypes.h)
- [mobdevim/process/cftypes.mm](mobdevim/process/cftypes.mm)
- [mobdevim/process/common.h](mobdevim/process/common.h)
- [mobdevim/process/common.mm](mobdevim/process/common.mm)
- [mobdevim/process/ios_instruments_client.h](mobdevim/process/ios_instruments_client.h)
- [mobdevim/process/ios_instruments_client.mm](mobdevim/process/ios_instruments_client.mm)
- [mobdevim/process/process.mm](mobdevim/process/process.mm)

</details>



## Purpose and Scope

This page documents the internal mechanics of the Developer Tools Exchange (DTX) protocol implementation within `mobdevim`, specifically targeting how commands and queries interact with Apple's `com.apple.instruments.remoteserver` service on iOS devices. It covers transport socket establishment (including raw vs. SSL-proxied channels), core wire headers (`DTXMessageHeader` and `DTXMessagePayloadHeader`), method argument serialization via `message_aux_t`, and CFType/CoreFoundation serialization and parsing utilities (`cftypes` and `common`).

---

## Connection Initialization: Raw Socket vs. SSL

When executing instruments-based commands (such as process listing or process control), `mobdevim` connects to the device by starting a secure service on `AMDeviceRef`. It attempts to connect to the standard remote server first, falling back to the DVT secure socket proxy if necessary (which enables SSL).

```mermaid
graph TD
    sub5["AMDeviceSecureStartService"]
    sub6["AMDeviceSecureStartService DVTSecureSocketProxy"]
    sub7["perform_handshake"]
    
    sub1["connect_to_instruments_server"] --> sub2["AMDeviceRef d"]
    sub2 --> sub3{"Start com.apple.instruments.remoteserver"}
    sub3 -- "Success (kAMDSuccess)" --> sub7
    sub3 -- "Failure" --> sub4{"Start com.apple.instruments.remoteserver.DVTSecureSocketProxy"}
    sub4 -- "Success" --> sub6_success["Set ssl_enabled = true"] --> sub7
    sub4 -- "Failure" --> sub_err["derror: Unable to establish connection"] --> sub_exit["exit(1)"]
    
    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Instruments Service Connection Flow*

Sources:
- `mobdevim/process/process.mm:20-49`
- `mobdevim/process/ios_instruments_client.mm:113-137`

---

## DTX Protocol Headers

Communication over the instruments service channel is structured around fixed-size binary headers followed by payload data and auxiliary arguments. The protocol relies on two primary header structures: `DTXMessageHeader` and `DTXMessagePayloadHeader`.

### Header Definitions

`DTXMessageHeader` defines the routing, fragmentation, and conversational context of a message sent across a channel:

```cpp
struct DTXMessageHeader
{
  uint32_t magic;
  uint32_t cb;
  uint16_t fragmentId;
  uint16_t fragmentCount;
  uint32_t length;
  uint32_t identifier;
  uint32_t conversationIndex;
  uint32_t channelCode;
  uint32_t expectsReply;
};
```
*[mobdevim/process/ios_instruments_client.h:9-20]()*

Following the message header, payloads are framed with `DTXMessagePayloadHeader`:

```cpp
struct DTXMessagePayloadHeader
{
  uint32_t flags;
  uint32_t auxiliaryLength;
  uint64_t totalLength;
};
```
*[mobdevim/process/ios_instruments_client.h:23-28]()*

```mermaid
graph TD
    sub_head["DTXMessageHeader"] --> sub_payload["DTXMessagePayloadHeader"]
    sub_payload --> sub_aux["Auxiliary Data Buffer message_aux_t"]
    sub_payload --> sub_body["Payload Body Object Data"]
    
    style sub_head fill:none,stroke:#000,stroke-width:2px
    style sub_payload fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: DTX Protocol Packet Layout*

Sources:
- `mobdevim/process/ios_instruments_client.h:9-28`

---

## Data Serialization and Auxiliary Buffers (`message_aux_t`)

To pass arguments to remote instruments selectors, `mobdevim` uses the `message_aux_t` helper class to pack parameters into a type-length-value byte vector (`bytevec_t`).

### `message_aux_t` Implementation

`message_aux_t` manages an internal `bytevec_t` buffer and provides methods to append integers, 64-bit longs, and CoreFoundation/Objective-C objects:

```cpp
class message_aux_t
{
  bytevec_t buf;

public:
  void append_int(int32_t val);
  void append_long(int64_t val);
  void append_obj(CFTypeRef obj);
  void append_obj(id obj);

  void get_bytes(bytevec_t *out) const;
};
```
*[mobdevim/process/ios_instruments_client.h:31-43]()*

When appending objects, the helper serializes them using `NSKeyedArchiver`:

```cpp
void message_aux_t::append_obj(CFTypeRef obj)
{
    append_d(buf, 10);  // empty dictionary key
    append_d(buf, 2);   // archived object
    
    bytevec_t tmp;
    archive(&tmp, obj);
    
    append_d(buf, (uint32_t)tmp.size());
    append_b(buf, tmp);
}
```
*[mobdevim/process/ios_instruments_client.mm:42-53]()*

Sources:
- `mobdevim/process/ios_instruments_client.h:31-43`
- `mobdevim/process/ios_instruments_client.mm:26-78`

---

## CoreFoundation Types (`cftypes`) and Common Byte Helpers (`common`)

Low-level buffer manipulation and serialization routines are shared across `common.mm` and `cftypes.mm`.

### Common Byte Appenders

The `common` module provides primitive append helpers to write numbers and raw byte vectors into `bytevec_t` containers:

```cpp
void append_d(bytevec_t &out, uint32_t num);
void append_q(bytevec_t &out, uint64_t num);
void append_b(bytevec_t &out, const bytevec_t &bv);
void append_v(bytevec_t &out, const void *v, size_t len);
```
*[mobdevim/process/common.h:13-16]()*

### CFTypes Serialization and Deserialization

`cftypes` wraps Foundation archiving (`NSKeyedArchiver` / `NSKeyedUnarchiver`) and custom buffer parsing to deserialize replies from the remote instruments daemon into `NSArray` structures:

```cpp
NSArray* deserialize(
        const uint8_t *buf,
        size_t bufsize,
        string_t *errbuf)
{
  if ( bufsize < 16 )
  {
    sprnt(errbuf, "Error: buffer of size 0x%lx is too small for a serialized array", bufsize);
    return NULL;
  }
  // Parses types: archived objects (type 2), 32-bit ints (type 3/5), 64-bit ints (type 4/6)
  ...
}
```
*[mobdevim/process/cftypes.mm:69-147]()*

Sources:
- `mobdevim/process/common.h:1-21`
- `mobdevim/process/common.mm:1-47`
- `mobdevim/process/cftypes.h:1-29`
- `mobdevim/process/cftypes.mm:1-150`

---

# Page: Process Listing and Control (-p, -k)

# Process Listing and Control (-p, -k)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/process/ios_instruments_client.mm](mobdevim/process/ios_instruments_client.mm)
- [mobdevim/process/process.h](mobdevim/process/process.h)
- [mobdevim/process/process.mm](mobdevim/process/process.mm)

</details>



## Purpose and Scope

This page documents the implementation of process management commands within `mobdevim`, specifically focusing on process listing (`-p`) and process termination (`-k`). These capabilities leverage Apple's private `com.apple.instruments.remoteserver` service channel (and its secure proxy variant) via the DTX messaging subsystem to query running processes and send termination signals.

Sources: `mobdevim/process/process.mm:1-80`

---

## Instruments Server Connection Setup

Before listing or killing processes, `mobdevim` must establish an active service connection to the remote instruments daemon running on the iOS device. This is handled by `connect_to_instruments_server()`, which attempts to start the standard instruments service or falls back to the secure socket proxy variant.

```mermaid
graph TD
    A["MainFunction"] --> B["connect_to_instruments_server"]
    B --> C["AMDeviceSecureStartService com.apple.instruments.remoteserver"]
    C -->|Success| D["load_extern_implementation"]
    C -->|Failure| E["AMDeviceSecureStartService DVTSecureSocketProxy"]
    E -->|Success| F["ssl_enabled = true"]
    F --> D
    E -->|Failure| G["derror and exit(1)"]
    D --> H["perform_handshake"]
    H --> I["Return AMDServiceConnectionRef"]
```
*Figure 1: Connection initialization flow bridging natural language options to `connect_to_instruments_server()` and service activation.*

Sources: `mobdevim/process/process.mm:20-49`

---

## Process Listing (`running_processes`)

The `running_processes()` function acts as the entry point for the `-p` CLI flag. It establishes communication with the device via `connect_to_instruments_server()` and retrieves the active process list.

### Implementation Details

1. Establishes the service connection through `connect_to_instruments_server(d)` [mobdevim/process/process.mm:126]().
2. Invokes `print_proclist(instruments_connection)` to query and display all active processes running under the instruments daemon context [mobdevim/process/process.mm:133]().

Sources: `mobdevim/process/process.mm:82-138`

---

## Process Control and Name-to-PID Matching (`kill_process`)

The `kill_process()` function implements the `-k` CLI flag, allowing users to terminate remote processes either by providing a numeric Process ID (PID) or a string matching a process/bundle name.

```mermaid
graph TD
    A["kill_process"] --> B["connect_to_instruments_server"]
    B --> C["Fetch kProcessKillPID from options"]
    C --> D{"Contains non-digits?"}
    D -->|Yes| E["get_proclist_matching_name"]
    E --> F["Iterate matching PIDs"]
    F --> G["kill service connection, pid"]
    D -->|No| H["kill service connection, killpid.intValue"]
    G --> I["AMDeviceStopSession and Disconnect"]
    H --> I
```
*Figure 2: Process termination workflow displaying name-to-PID resolution paths.*

### Name-to-PID Resolution Logic

* **Numeric PIDs**: If the value provided via `kProcessKillPID` consists solely of decimal digits, it is converted directly to an integer and passed to the remote `kill()` function [mobdevim/process/process.mm:62-75]().
* **Name Matching**: If the string contains non-digit characters (e.g., process names or bundle identifiers), `mobdevim` queries the running process list using `get_proclist_matching_name()` to resolve all matching PIDs before executing termination calls for each match [mobdevim/process/process.mm:62-71]().

Sources: `mobdevim/process/process.mm:51-80`

---

## DTX Protocol Message Serialization Helpers

To communicate parameters across the instruments channel during process operations, auxiliary serialization helpers defined in `message_aux_t` pack data into typed binary structures.

| Helper Method | Code Definition | Purpose |
| :--- | :--- | :--- |
| `append_int` | `mobdevim/process/ios_instruments_client.mm:26-31` | Appends a 32-bit integer parameter to the message payload. |
| `append_long` | `mobdevim/process/ios_instruments_client.mm:34-39` | Appends a 64-bit integer parameter to the message payload. |
| `append_obj` | `mobdevim/process/ios_instruments_client.mm:42-64` | Archives and appends a `CFTypeRef` or Objective-C `id` object. |
| `get_bytes` | `mobdevim/process/ios_instruments_client.mm:67-78` | Prefixes the buffer with magic constants and length headers (`0x1F0`). |

Sources: `mobdevim/process/ios_instruments_client.mm:26-78`

---

# Page: Instruments Plugin Interfaces

# Instruments Plugin Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Instruments/instruments.h](mobdevim/Instruments/instruments.h)
- [mobdevim/Instruments/instruments.m](mobdevim/Instruments/instruments.m)
- [mobdevim/misc/InstrumentsPlugin.h](mobdevim/misc/InstrumentsPlugin.h)

</details>



## Purpose and Scope

This page documents the internal declarations found in `mobdevim/misc/InstrumentsPlugin.h` [mobdevim/misc/InstrumentsPlugin.h:1-205]() and their relation to the Xcode Instruments and DVT (Developer Tools) private frameworks. These private Objective-C interfaces provide the high-level abstractions used to communicate with the `com.apple.instruments.remoteserver` daemon running on target iOS devices, enabling process control, application monitoring, and remote debugging services beyond what the public MobileDevice APIs offer.

Sources: `mobdevim/misc/InstrumentsPlugin.h:1-205()`, `mobdevim/Instruments/instruments.h:1-18()`, `mobdevim/Instruments/instruments.m:1-17()`

---

## DVT and Instruments Private Framework Hierarchy

Xcode bundles several private frameworks (such as `DVTFoundation`, `DTXConnectionServices`, and `InstrumentsPlugIn`) that manage communication with remote iOS devices. `InstrumentsPlugin.h` [mobdevim/misc/InstrumentsPlugin.h:1-205]() bridges these unexported symbols into the `mobdevim` codebase by declaring classes, protocols, and methods that mirror Xcode's internal implementation.

### Key Classes and Protocols

* **`XRDevice` and `XRRemoteDevice`**: Represent physical or remote devices connected via USB or Wi-Fi. `XRRemoteDevice` inherits from `XRDevice` and provides numerous channels and methods for process management (`launchProcess:suspended:error:`, `terminateProcess:`, `runningProcesses`) [mobdevim/misc/InstrumentsPlugin.h:67-173]().
* **`DTXChannel` and `DTXMessage`**: The underlying messaging primitives used over the DTX transport layer. `DTXChannel` handles multiplexed communication services (such as process control and device info), while `DTXMessage` encapsulates selector-based remote procedure calls and parameters [mobdevim/misc/InstrumentsPlugin.h:36-47]().
* **`PFTProcess`**: Represents a target process on the remote device, tracking its PID, bundle identifier, user-provided arguments, environment variables, and execution state [mobdevim/misc/InstrumentsPlugin.h:179-205]().
* **`DVTPlatform` and `DVTFilePath`**: Provide platform-specific metadata, including product versions, device properties, and developer path utilities [mobdevim/misc/InstrumentsPlugin.h:49-58]().

### Diagram: Instruments Plugin Interface Mapping
```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5 -->|DeviceAbstraction| NodeA["XRRemoteDevice"]
    sub5 -->|MessageTransport| NodeB["DTXChannel"]
    sub5 -->|ProcessRepresentation| NodeC["PFTProcess"]
    sub5 -->|PlatformMetadata| NodeD["DVTPlatform"]

    NodeA -->|DeclaresChannels| NodeB
    NodeA -->|ManagesProcesses| NodeC
    NodeA -->|Queries| NodeD

    classDef default fill:#000,stroke:#fff,stroke-width:2px;
```
*Sources: [mobdevim/misc/InstrumentsPlugin.h:36-173]()*

---

## Implementation in `Instruments/instruments.m`

The file `mobdevim/Instruments/instruments.m` provides an integration entrypoint for instrument-based workflows [mobdevim/Instruments/instruments.m:1-16]().

```objc
int instruments(AMDeviceRef d, NSDictionary *options) {
    return 0;
}
```
*Cited from: [mobdevim/Instruments/instruments.m:12-16]()*

While currently structured as a stub or placeholder routine taking an `AMDeviceRef` and an options dictionary [mobdevim/Instruments/instruments.h:17](), this module serves as the architectural hook point for initializing DVT developer paths (`DVTDeveloperPaths`) [mobdevim/misc/InstrumentsPlugin.h:14-16]() and scanning for instrument plugins (`DVTPlugInManager`) [mobdevim/misc/InstrumentsPlugin.h:18-20]() when establishing communication with `com.apple.instruments.remoteserver`.

### Diagram: Instruments Subsystem Interaction Flow
```mermaid
sequenceDiagram
    participant CLI as "CLIEntry"
    participant Inst as "instruments(d,options)"
    participant Plug as "DVTPlugInManager"
    participant Dev as "XRRemoteDevice"

    CLI->>Inst: "Invoke instruments() with AMDeviceRef"
    Inst->>Plug: "scanForPlugIns:"
    Plug-->>Inst: "Load available plugins"
    Inst->>Dev: "initWithDevice:d"
    Dev-->>Inst: "Establish DTX channels"
```
*Sources: [mobdevim/Instruments/instruments.h:17](), [mobdevim/Instruments/instruments.m:12-16](), [mobdevim/misc/InstrumentsPlugin.h:18-20](), [mobdevim/misc/InstrumentsPlugin.h:107]() *

---

## Summary of `InstrumentsPlugin.h` Declarations

The following table summarizes key interface declarations utilized or referenced across the instruments subsystem:

| Class / Protocol Name | Role / Purpose | File Citation |
| :--- | :--- | :--- |
| `DVTDeveloperPaths` | Initializes developer application directory paths | `[mobdevim/misc/InstrumentsPlugin.h:14-16]()` |
| `DVTPlugInManager` | Scans and loads internal DVT plugins | `[mobdevim/misc/InstrumentsPlugin.h:18-20]()` |
| `DTXMessage` | Encapsulates payloads and selectors for remote procedure calls | `[mobdevim/misc/InstrumentsPlugin.h:36-40]()` |
| `DTXChannel` | Multiplexes communication channels over DTX connections | `[mobdevim/misc/InstrumentsPlugin.h:43-47]()` |
| `XRRemoteDevice` | Manages remote device state, channels, and process lifecycle | `[mobdevim/misc/InstrumentsPlugin.h:93-173]()` |
| `PFTProcess` | Models remote target process attributes and launch options | `[mobdevim/misc/InstrumentsPlugin.h:179-205]()` |

*Sources: [mobdevim/misc/InstrumentsPlugin.h:1-205]()*

---

# Page: Device Data and Filesystem Commands

# Device Data and Filesystem Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Device Info/get_device_info.m](mobdevim/Device Info/get_device_info.m)
- [mobdevim/logs/get_logs.m](mobdevim/logs/get_logs.m)

</details>



The device data and filesystem subsystem of `mobdevim` encompasses capabilities for querying system properties, streaming console logs, retrieving crash reports via Apple File Connection (AFC), performing sandbox file operations through House Arrest, managing provisioning profiles, and executing full device backups. 

As a parent page, this document provides a high-level overview of these facilities. For detailed technical implementations, refer to the child pages linked below.

- [Device Info, Console and Provisioning Profiles](#5.1)
- [Crash Logs Retrieval (-g)](#5.2)
- [Sandbox File Transfer: yoink, send, remove](#5.3)
- [Device Backup (-b)](#5.4)

---

## 5.1 Device Info, Console and Provisioning Profiles

The tool allows operators to inspect deep device telemetry, stream real-time system logs, and manage developer certificates and provisioning profiles. Property queries extract values across lockdownd domains such as disk capacity, battery status, device class, and network addresses. 

Basic device property extraction is handled by formatting queries through private MobileDevice APIs, as seen in `mobdevim/Device Info/get_device_info.m` where properties like `DeviceName`, `BatteryCurrentCapacity`, and `AmountDataAvailable` are retrieved and rendered to stdout. Console streaming and provisioning profile management utilize distinct lockdown and notification proxy channels.

For details, see [Device Info, Console and Provisioning Profiles](#5.1).

```mermaid
graph TD
    subcode["Natural Language Space"]
    CLI["CLI Option Parsing"] --> DeviceQuery["Device Property Query"]
    DeviceQuery --> Lockdownd["Lockdownd Domain Inspection"]
    
    subcode2["Code Entity Space"]
    CLI2["main.m"] --> Func["get_device_info.m:get_device_info()"]
    Func --> AMDevice["AMDeviceCopyValue()"]
    AMDevice --> Domain["com.apple.disk_usage / battery"]
```
*Figure 1: Natural Language to Code Entity mapping for device info queries.*

Sources: `mobdevim/Device Info/get_device_info.m:11-82`

---

## 5.2 Crash Logs Retrieval (-g)

Crash log collection utilizes the `com.apple.crashreportcopymobile` service to mount an AFC interface against the device filesystem [mobdevim/logs/get_logs.m:81-91]. `mobdevim` iterates recursively through remote directories, inspects file attributes using AFC key-value pairs, and pulls diagnostic reports back to a local staging directory.

The process manages socket sessions via `AMDServiceConnectionRef`, wraps them in an `AFCConnectionRef`, and handles directory traversal iteratively using an unexplored directories set [mobdevim/logs/get_logs.m:80-108].

For details, see [Crash Logs Retrieval (-g)](#5.2).

```mermaid
graph TD
    subcode["Natural Language Space"]
    Start["Start Crash Log Sync"] --> Connect["Connect to crashreportcopymobile"]
    Connect --> Traverse["Traverse AFC Directories"]
    Traverse --> Download["Download Files Locally"]

    subcode2["Code Entity Space"]
    StartCode["get_logs.m:get_logs()"] --> Service["AMDStartService_NOUNLOCK()"]
    Service --> AFC["AFCConnectionCreate()"]
    AFC --> Read["AFCDirectoryRead() & AFCFileInfoOpen()"]
```
*Figure 2: Natural Language to Code Entity mapping for crash log retrieval.*

Sources: `mobdevim/logs/get_logs.m:37-172`

---

## 5.3 Sandbox File Transfer: yoink, send, remove (-y/-s/-r)

Application sandboxes are accessed dynamically by leveraging House Arrest services coupled with AFC connections. This allows users to pull files out of an app's container (`yoink`), push files into it (`send`), or purge remote paths (`remove`) without requiring a jailbroken device. 

The command resolves the target application's bundle identifier, negotiates a House Arrest proxy session, and performs recursive file transfers over the resulting AFC channel.

For details, see [Sandbox File Transfer: yoink, send, remove](#5.3).

Sources: `mobdevim/logs/get_logs.m:37-108`

---

## 5.4 Device Backup (-b)

Device backups are orchestrated using Apple Mobile Backup infrastructure (`AMSInitialize` and `AMSBackupWithOptions`). These APIs provide progress reporting callbacks and handle the secure transfer of encrypted or unencrypted device archives over the host-device connection.

The implementation manages backup options dictionaries, error states, and asynchronous progress notifications streamed from the device daemon.

For details, see [Device Backup (-b)](#5.4).

Sources: `mobdevim/logs/get_logs.m:37-90`

---

# Page: Device Info, Console and Provisioning Profiles

# Device Info, Console and Provisioning Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Console/console_print.h](mobdevim/Console/console_print.h)
- [mobdevim/Console/console_print.m](mobdevim/Console/console_print.m)
- [mobdevim/Device Info/get_device_info.m](mobdevim/Device Info/get_device_info.m)
- [mobdevim/Provisioning Porfiles/get_provisioning_profiles.h](mobdevim/Provisioning Porfiles/get_provisioning_profiles.h)
- [mobdevim/Provisioning Porfiles/get_provisioning_profiles.m](mobdevim/Provisioning Porfiles/get_provisioning_profiles.m)
- [mobdevim/console.temp_caseinsensitive_rename.m](mobdevim/console.temp_caseinsensitive_rename.m)

</details>



## Purpose and Scope
This leaf page documents the implementation of device data inspection and monitoring commands in `mobdevim`. Specifically, it covers device property queries (`-f`), real-time system console streaming (`-c`), and the retrieval or extraction of provisioning profiles and developer certificates (`-C`/`-P`). These subsystems interface directly with Apple's `lockdownd`, the `com.apple.syslog_relay` service, and MobileInstallation/MIS private APIs via `AMDeviceRef` handles.

---

## 1. Device Property Queries (`-f`)

The device info subsystem gathers core diagnostics, hardware identifiers, and state configurations by querying lockdown domains using `AMDeviceCopyValue`. 

### Implementation Details
The primary entry point is `get_device_info` located in `mobdevim/Device Info/get_device_info.m`. It queries various keys across domains such as default lockdown, `"com.apple.mobile.battery"`, `"com.apple.disk_usage"`, `"com.apple.mobile.wireless_lockdown"`, and `"com.apple.xcode.developerdomain"`.

```objc
int get_device_info(AMDeviceRef d, NSDictionary *options) {
  NSString *udid = AMDeviceGetName(d);
  NSString *deviceName = AMDeviceCopyValue(d, nil, @"DeviceName", 0);
  NSNumber *battery = AMDeviceCopyValue(d, @"com.apple.mobile.battery", @"BatteryCurrentCapacity", 0);
  NSNumber *diskAmountAvailable = AMDeviceCopyValue(d, @"com.apple.disk_usage", @"AmountDataAvailable", 0);
  NSNumber *totalDataCapacity = AMDeviceCopyValue(d, @"com.apple.disk_usage", @"TotalDataCapacity", 0);
  // ...
}
```
*Sources: [mobdevim/Device Info/get_device_info.m:11-82]()*

### Code Entity Mapping: Device Info Query Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
    CLI["main.m"] -->|Dispatches| GDI["get_device_info.m:get_device_info"]
    GDI -->|AMDeviceCopyValue nil| LD["Lockdown Domain (DeviceName, UDID, ProductType)"]
    GDI -->|AMDeviceCopyValue com.apple.mobile.battery| Bat["Battery Domain"]
    GDI -->|AMDeviceCopyValue com.apple.disk_usage| Disk["Disk Usage Domain"]
    GDI -->|AMDeviceCopyValue com.apple.xcode.developerdomain| Dev["Developer Status Domain"]
    end
```
*Sources: [mobdevim/Device Info/get_device_info.m:11-82]()*

---

## 2. Console Streaming (`-c`)

The console command hooks into the device's syslog relay service to stream log messages in real-time to standard output, with support for filtering by process name.

### Implementation Details
The console streaming mechanism is implemented in `mobdevim/Console/console_print.m`. It starts the `com.apple.syslog_relay` service with an escrow bag unlock flag using `AMDeviceSecureStartService`, then terminates the lockdown session to keep the data connection active.

```int console_print(AMDeviceRef d, NSDictionary* options) {
    AMDServiceConnectionRef connection = NULL;
    handle_err(AMDeviceSecureStartService(d, @"com.apple.syslog_relay",
                               @{@"UnlockEscrowBag" : @YES},
                               &connection));
    handle_err(AMDeviceStopSession(d));
    
    const char *processName = [[options objectForKey:kConsoleProcessName] UTF8String];
    // ...
```
*Sources: [mobdevim/Console/console_print.h:1-17](), [mobdevim/Console/console_print.m:16-125]()*

Incoming bytes are read via `AMDServiceConnectionReceive`, parsed for PID, message type (`Notice`, `Error`), and subsystem boundaries, and optionally filtered against `kConsoleProcessName`.

### Code Entity Mapping: Console Streaming Pipeline

```mermaid
graph TD
    subgraph "Code Entity Space"
    CP["console_print.m:console_print"] -->|AMDeviceSecureStartService| SR["com.apple.syslog_relay"]
    SR -->|AMDeviceStopSession| Sess["Session Terminated, Socket Open"]
    Sess -->|AMDServiceConnectionReceive| Recv["Buffer Read Loop"]
    Recv -->|Parse & Filter| Out["stdout Formatting with dcolor"]
    end
```
*Sources: [mobdevim/Console/console_print.m:16-125]()*

---

## 3. Provisioning Profiles and Developer Certificates (`-C`, `-P`)

The provisioning profiles subsystem interacts with device-installed profiles to inspect entitlements, check expiration dates, and optionally export embedded developer certificates.

### Implementation Details
Handled in `mobdevim/Provisioning Porfiles/get_provisioning_profiles.m`, the function `get_provisioning_profiles` calls `AMDeviceCopyProvisioningProfiles(d)` to obtain an array of raw profile dictionaries.

```int get_provisioning_profiles(AMDeviceRef d, NSDictionary *options) {
    NSArray *profiles = AMDeviceCopyProvisioningProfiles(d);
    BOOL copyDeveloperCertificates = [[options objectForKey:kProvisioningProfilesCopyDeveloperCertificates] boolValue];
    NSString* filterProvisioninProfilesThatOnlyFitDevice = [options objectForKey:kProvisioningProfilesFilteredByDevice];
    
    NSArray *filteredProfiles = [profiles filteredArrayUsingPredicate:[NSPredicate predicateWithBlock:^BOOL(id  _Nullable evaluatedObject, NSDictionary<NSString *,id> * _Nullable bindings) {
        if (filterProvisioninProfilesThatOnlyFitDevice) {
            return [[MISProfileCopyPayload(evaluatedObject) objectForKey:@"UUID"] containsString:filterProvisioninProfilesThatOnlyFitDevice];
        }
        return (BOOL)[MISProfileCopyPayload(evaluatedObject) objectForKey:@"Name"];
    }]];
```
*Sources: [mobdevim/Provisioning Porfiles/get_provisioning_profiles.h:1-21](), [mobdevim/Provisioning Porfiles/get_provisioning_profiles.m:15-136]()*

When iterating through filtered profiles, `MISProfileCopyPayload` extracts metadata fields such as `TeamName`, `AppIDName`, `Entitlements`, `UUID`, and `DeveloperCertificates`. If `-C` is provided (`kProvisioningProfilesCopyDeveloperCertificates`), the binary DER representations of the certificates are written out to `/tmp/<UDID>_certificates/`.

### Sources
* [mobdevim/Console/console_print.h:1-17]()
* [mobdevim/Console/console_print.m:16-125]()
* [mobdevim/Device Info/get_device_info.m:11-82]()
* [mobdevim/Provisioning Porfiles/get_provisioning_profiles.h:1-21]()
* [mobdevim/Provisioning Porfiles/get_provisioning_profiles.m:15-136]()

---

# Page: Crash Logs Retrieval (-g)

# Crash Logs Retrieval (-g)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/logs/get_logs.h](mobdevim/logs/get_logs.h)
- [mobdevim/logs/get_logs.m](mobdevim/logs/get_logs.m)

</details>



## Purpose and Scope

The crash logs retrieval subsystem provides functionality to extract crash reports and diagnostic logs from a connected iOS device. Triggered via the `-g` command-line flag, this feature establishes a connection to the private `com.apple.crashreportcopymobile` lockdown service, mounts an Apple File Connection (AFC) interface to traverse the remote directory structure, downloads log files to a local directory (`/tmp/ios_crashes` by default or a user-specified path), and optionally deletes the retrieved logs from the device.

The core implementation resides in `mobdevim/logs/get_logs.m` and is declared in `mobdevim/logs/get_logs.h`.

Sources: `mobdevim/logs/get_logs.h:1-27`, `mobdevim/logs/get_logs.m:1-236`

---

## Command Options and Constants

The retrieval command utilizes several Foundation string constants defined in `mobdevim/logs/get_logs.m` to parse dictionary options passed from the CLI entrypoint:

* `kGetLogsFilePath` (`com.selander.get_logs.sendfilepath`): Specifies the local destination path where retrieved crash files are stored [mobdevim/logs/get_logs.m:12].
* `kGetLogsAppBundle` (`com.selander.get_logs.appbundle`): Specifies a target application bundle identifier or `ALL` to capture all system crash reports [mobdevim/logs/get_logs.m:14,40-42].
* `kGetLogsDelete` (`com.selander.get_logs.delete`): A boolean flag determining whether logs should be deleted from the device after successful retrieval [mobdevim/logs/get_logs.m:16].

Sources: `mobdevim/logs/get_logs.m:12-16`

---

## Service Initialization and AFC Connection

When `get_logs(AMDeviceRef d, NSDictionary *options)` is invoked, it sets up the local destination directory and starts the remote crash reporting service without requiring an immediate lockdown unlock state:

1. **Path Resolution**: Evaluates `kGetLogsFilePath` or defaults to `/tmp/ios_crashes`, ensuring the local directory exists via `NSFileManager` [mobdevim/logs/get_logs.m:66-79].
2. **Service Startup**: Calls `AMDStartService_NOUNLOCK` for the `com.apple.crashreportcopymobile` service [mobdevim/logs/get_logs.m:80-81].
3. **Socket Extraction**: Retrieves the underlying file descriptor socket and secure I/O context from the resulting `AMDServiceConnectionRef` [mobdevim/logs/get_logs.m:82-87].
4. **AFC Context Creation**: Initializes an `AFCConnectionRef` using `AFCConnectionCreate`, applying the secure context if present [mobdevim/logs/get_logs.m:91-98].

```mermaid
graph TD
    A["CLI Command (-g)"] --> B["get_logs(AMDeviceRef d, NSDictionary *options)"]
    B --> C["AMDStartService_NOUNLOCK(d, com.apple.crashreportcopymobile, &serviceConnection)"]
    C --> D["AMDServiceConnectionGetSocket(serviceConnection)"]
    D --> E["AFCConnectionCreate(NULL, soc, false, 0, 0)"]
    E --> F["AFCConnectionSetSecureContext(connectionRef, secureContext)"]
```
Sources: `mobdevim/logs/get_logs.m:37-99`

---

## Remote Filesystem Traversal

Once the `AFCConnectionRef` is established, `get_logs` performs a breadth-first or stack-based traversal of the remote AFC directories to locate crash reports.

1. **Directory Queue**: Initializes a mutable set `unexploredDirectories` with the root path `"."` [mobdevim/logs/get_logs.m:100-101].
2. **Iteration**: Opens directories using `AFCDirectoryOpen` and reads entries using `AFCDirectoryRead` [mobdevim/logs/get_logs.m:108,132].
3. **File Info Inspection**: For each entry, `AFCFileInfoOpen` and `AFCKeyValueRead` are used to inspect metadata keys such as `st_ifmt` and values such as `S_IFDIR` to distinguish between regular files and subdirectories [mobdevim/logs/get_logs.m:139-168].
4. **Recursive Discovery**: Subdirectories (excluding special folders like `Retired` or parent/current directory markers `.` and `..`) are added back to `unexploredDirectories` for later scanning [mobdevim/logs/get_logs.m:134-164].

```mermaid
graph TD
    A["unexploredDirectories"] --> B["AFCDirectoryOpen(connectionRef, currentDir, &iteratorRef)"]
    B --> C["AFCDirectoryRead(connectionRef, iteratorRef, &remotePath)"]
    C --> D["AFCFileInfoOpen(connectionRef, resolvedRemoteFile, &fileInfo)"]
    D --> E["AFCKeyValueRead(fileInfo, &key, &value)"]
    E --> F{"Is Directory? S_IFDIR"}
    F -- Yes --> G["Add to unexploredDirectories"]
    F -- No --> H["Read/Download File Data"]
```
Sources: `mobdevim/logs/get_logs.m:100-172`

---

## Sources

* `mobdevim/logs/get_logs.h` [mobdevim/logs/get_logs.h:1-27]
* `mobdevim/logs/get_logs.m` [mobdevim/logs/get_logs.m:1-236]

---

# Page: Sandbox File Transfer: yoink, send, remove

# Sandbox File Transfer: yoink, send, remove

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/remove_file/remove_file.h](mobdevim/remove_file/remove_file.h)
- [mobdevim/remove_file/remove_file.m](mobdevim/remove_file/remove_file.m)
- [mobdevim/send_files/send_files.h](mobdevim/send_files/send_files.h)
- [mobdevim/send_files/send_files.m](mobdevim/send_files/send_files.m)
- [mobdevim/yoink/yoink.h](mobdevim/yoink/yoink.h)
- [mobdevim/yoink/yoink.m](mobdevim/yoink/yoink.m)

</details>



## Purpose and Scope

This section documents the technical implementation of the sandbox file transfer commands in `mobdevim`: `-y` (`yoink_app`), `-s` (`send_files`), and `-r` (`remove_file`). These functions leverage Apple's private `com.apple.mobile.house_arrest` service combined with Apple File Connection (AFC) protocols to securely traverse, copy files recursively out of (yoink), push files into (send), or remove items from a sandboxed application container on an iOS device. Because container access is restricted, these operations require valid developer provisioning profiles and signing identities matching the target application bundle identifier.

Sources: `mobdevim/yoink/yoink.h:1-18]`, `mobdevim/send_files/send_files.h:1-22]`, `mobdevim/remove_file/remove_file.h:1-22]()`

---

## House Arrest and AFC Connection Initialization

Before any file transfer or traversal can occur, `mobdevim` must locate the target application's container path, start the `com.apple.mobile.house_arrest` service, vend the container via a secure message command, and establish an AFC socket connection.

```mermaid
graph TD
    A["CLI Command Option Parsing"] --> B["AMDeviceLookupApplications"]
    B --> C["AMDeviceSecureStartService com.apple.mobile.house_arrest"]
    C --> D["AMDServiceConnectionSendMessage VendContainer"]
    D --> E["AMDServiceConnectionReceiveMessage"]
    E --> F["AFCConnectionCreate"]
    F --> G["AFC Session Established"]

    sub5["mobdevim/yoink/yoink.m"]
    sub6["mobdevim/send_files/send_files.m"]
    sub7["mobdevim/remove_file/remove_file.m"]
```
*Figure 1: Code-level sequence for establishing a House Arrest AFC session across `yoink`, `send`, and `remove` commands.*

Sources: `mobdevim/yoink/yoink.m:43-92]`, `mobdevim/send_files/send_files.m:67-95]`, `mobdevim/remove_file/remove_file.m:45-94]()`

---

## Pulling Data from the Sandbox (`yoink` / `-y`)

The `yoink_app` function recursively copies the contents of an app's sandboxed container (such as Library, Documents, and Caches) back to the host machine. 

### Implementation Details

1. **Bundle Resolution**: `AMDeviceLookupApplications` queries the device for the application path associated with `kYoinkBundleIDContents` (`[mobdevim/yoink/yoink.m:22-49]()`).
2. **Service Activation**: Starts `com.apple.mobile.house_arrest` using `AMDeviceSecureStartService` and sends the `VendContainer` command dictionary (`[mobdevim/yoink/yoink.m:53-65]()`).
3. **Recursive Traversal**: Maintains `unexploredDirectories` and `exploredDirectories` sets. It uses `AFCDirectoryOpen` and `AFCDirectoryRead` to iterate through remote paths, querying file attributes via `AFCFileInfoOpen` (`[mobdevim/yoink/yoink.m:95-139]()`).
4. **File Download**: Iterates over `exploredFiles`, opening file descriptors with `AFCFileRefOpen` and reading chunks via `AFCFileRefRead` up to `MAX_TRANSFER_FILE_SIZE` bytes (`[mobdevim/yoink/yoink.m:147-215]()`).

```mermaid
graph TD
    H["yoink_app"] --> I["AFCDirectoryOpen Root"]
    I --> J["AFCDirectoryRead Loop"]
    J --> K["AFCFileInfoOpen Check Attributes"]
    K --> L{"Is Directory?"}
    L -->|Yes| M["Add to unexploredDirectories"]
    L -->|No| N["Add to exploredFiles"]
    N --> O["AFCFileRefOpen & AFCFileRefRead"]
    O --> P["Write to local outputDirectory"]

    sub8["mobdevim/yoink/yoink.m"]
```
*Figure 2: Data flow and traversal logic in `yoink_app`.*

Sources: `mobdevim/yoink/yoink.m:19-219]()`

---

## Pushing Data into the Sandbox (`send` / `-s`)

The `send_files` function transmits local directories or files (including `.xcappdata` bundles) into a remote application container.

### Implementation Details

1. **Local Enumeration**: Standardizes the local path and creates an `NSDirectoryEnumerator` with `NSDirectoryEnumeration` properties (`[mobdevim/send_files/send_files.m:18-40]()`).
2. **Container Vending**: Vends the application container via `com.apple.mobile.house_arrest` and establishes an `AFCConnectionRef` (`[mobdevim/send_files/send_files.m:75-95]()`).
3. **Remote Directory Creation**: For each enumerated URL, computes the relative remote path. If the item is a directory and does not exist remotely, it creates it using `AFCDirectoryCreate` (`[mobdevim/send_files/send_files.m:100-141]()`).
4. **File Upload**: Opens remote files using `AFCFileRefOpen` with write mode (`0x3`), reads local data chunks via `NSData`, and writes them using `AFCFileRefWrite` (`[mobdevim/send_files/send_files.m:145-168]()`).

Sources: `mobdevim/send_files/send_files.m:16-172]()`

---

## Remote File Exploration and Deletion (`remove` / `-r`)

The `remove_file` function handles searching for specific paths within a sandboxed application container and removing target files or reviewing container contents.

### Implementation Details

1. **Container Targeting**: Looks up the target bundle ID using `AMDeviceLookupApplications` and opens a House Arrest AFC connection (`[mobdevim/remove_file/remove_file.m:21-94]()`).
2. **Traversal & Searching**: Traverses the remote container structure similarly to `yoink_app` to build a complete inventory of explored files and directories (`[mobdevim/remove_file/remove_file.m:96-139]()`).
3. **File Matching & Deletion**: Checks if `kRemoveFileRemotePath` matches any discovered entries. If specified, it interacts with AFC functions to delete or inspect the target file (`[mobdevim/remove_file/remove_file.m:53-59]()`).

Sources: `mobdevim/remove_file/remove_file.m:21-256]()`

---

# Page: Device Backup (-b)

# Device Backup (-b)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/backup_device/backup_device.h](mobdevim/backup_device/backup_device.h)
- [mobdevim/backup_device/backup_device.m](mobdevim/backup_device/backup_device.m)

</details>



## Purpose and Scope
This page documents the implementation of the device backup command (`-b`), which is driven by `mobdevim/backup_device/backup_device.m` and declared in `mobdevim/backup_device/backup_device.h`. The feature leverages Apple's private `MobileDevice` framework and Automated Mobile Backup (AMS) APIs to initiate a full backup of a connected iOS device, monitor progress via asynchronous callbacks, and render progress in the terminal.

Sources: `[mobdevim/backup_device/backup_device.h:1-17]()`, `[mobdevim/backup_device/backup_device.m:1-116]()`

---

## Architecture and Core Functions

The device backup subsystem relies on initializing the MobileDevice framework path, gathering device attributes, and invoking asynchronous backup options with progress reporting.

### Key Symbols and Functions
* `backup_device(AMDeviceRef d, NSDictionary *options)`: The primary entry point for the `-b` CLI flag. It collects device properties, initializes AMS, and kicks off the backup routine `[mobdevim/backup_device/backup_device.m:60-116]()`.
* `backup_callback(NSString * identifier, int percent, void *context)`: A C callback function invoked by the AMS framework during backup progress, handling percentage increments, error codes, and cancellation events `[mobdevim/backup_device/backup_device.m:41-58]()`.

```
+-----------------------------------------------------------------+
|                    backup_device.m                              |
|                                                                 |
|  +-----------------------+     +-----------------------------+  |
|  | backup_device()       |---> | AMSInitialize()             |  |
|  +-----------------------+     +-----------------------------+  |
|              |                                                  |
|              v                 +-----------------------------+  |
|  +-----------------------+     | AMSBackupWithOptions()      |  |
|  | AMDeviceCopyValue()   |---> | (Registers backup_callback) |  |
|  +-----------------------+     +-----------------------------+  |
|                                               |                 |
|                                               v                 |
|                                +-----------------------------+  |
|                                | backup_callback()           |  |
|                                |   - progressbar_update()    |  |
|                                +-----------------------------+  |
+-----------------------------------------------------------------+
```
Sources: `[mobdevim/backup_device/backup_device.m:41-116]()`

---

## Backup Workflow and Implementation Details

When the user runs `mobdevim -b`, the control flow executes the following steps:

1. **Metadata Collection**: Queries the connected device using `AMDeviceGetName()` and `AMDeviceCopyValue()` to retrieve properties such as `DeviceName`, `ProductVersion`, and `ProductType` `[mobdevim/backup_device/backup_device.m:71-77]()`.
2. **Info Dictionary Construction**: Packs the metadata into an `NSDictionary` containing `Display Name`, `Product Type`, `Target Identifier`, `Product Version`, and a `Notes` field set to `"created by mobdevim"` `[mobdevim/backup_device/backup_device.m:80-86]()`.
3. **AMS Framework Initialization**: Calls `AMSInitialize()` passing the path `/System/Library/PrivateFrameworks/MobileDevice.framework/Versions/Current/` `[mobdevim/backup_device/backup_device.m:90-93]()`.
4. **Backup Execution**: Invokes `AMSBackupWithOptions(@"-1", deviceUUID, info, @{@"ForceFullBackup" : @YES, @"WillEncrypt": @NO}, backup_callback, d)` to trigger an unencrypted full backup `[mobdevim/backup_device/backup_device.m:100]()`.
5. **Progress & Cleanup**: As data streams, `backup_callback` updates the terminal progress bar. Upon completion, `AMSCleanup()` is called, and the local file path `~/Library/Application Support/MobileSync/Backup/<UDID>` is printed `[mobdevim/backup_device/backup_device.m:109-113]()`.

```
+-------------------------------------------------------------------------+
|                      Backup Execution Sequence                          |
|                                                                         |
|  CLI (-b) -> backup_device()                                            |
|                  |                                                      |
|                  +--> AMDeviceCopyValue(...)                            |
|                  +--> AMSInitialize(...)                                |
|                  +--> AMSBackupWithOptions(..., backup_callback, ...)   |
|                           |                                             |
|                           +--> [AMS Framework Engine]                   |
|                                     |                                   |
|                                     v                                   |
|                                 backup_callback()                       |
|                                     |                                   |
|                                     +--> percent == -35 -> Cancel       |
|                                     +--> percent < 0   -> Error         |
|                                     +--> percent >= 0  -> Update Bar    |
+-------------------------------------------------------------------------+
```
Sources: `[mobdevim/backup_device/backup_device.m:41-116]()`

---

## Error Handling and Progress Callbacks

The progress callback `backup_callback` interprets integer percentage codes returned by the backup engine:

| Percent / Code Value | Meaning / Action Taken |
|----------------------|------------------------|
| `-35` | User canceled the backup request (`dprint("user canceled backup request\n")`) `[mobdevim/backup_device/backup_device.m:42-45]()`. |
| `< 0` (other negative numbers) | Process link setup or transport error; prints `err: ProcessLinkSetupParent%d` `[mobdevim/backup_device/backup_device.m:46-49]()`. |
| `0` (first encounter) | Initializes the terminal progress bar with `progressbar_new("Extracting...", 100)` `[mobdevim/backup_device/backup_device.m:51-54]()`. |
| `0` to `100` | Updates the progress bar via `progressbar_update(progress, percent)` `[mobdevim/backup_device/backup_device.m:56]()`. |

Sources: `[mobdevim/backup_device/backup_device.m:41-58]()`

---

# Page: Device Configuration and Developer Services

# Device Configuration and Device Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/install_ddi/install_ddi.m](mobdevim/install_ddi/install_ddi.m)
- [mobdevim/wifi connect/wifi_connect.m](mobdevim/wifi connect/wifi_connect.m)

</details>



This parent page provides an overview of commands in `mobdevim` that modify device state, configuration, and developer environment settings. These capabilities include enabling wireless debugging over Wi-Fi, mounting Developer Disk Images (DDIs) required by debugging and profiling services, managing SpringBoard application layouts, simulating GPS locations, and dispatching push notifications.

For deep technical details, implementation specifics, and edge cases, please refer to the respective child pages:
- [Wireless Debugging Setup (-w)](#6.1)
- [Developer Disk Image Mounting (-I/-M)](#6.2)
- [SpringBoard, Location Simulation and Notifications](#6.3)

---

## 6.1 Wireless Debugging Setup (`-w`)

The `-w` command enables or disables wireless debugging connectivity on connected iOS devices. The core logic handles host UUID resolution, querying and updating wireless buddy flags via lockdown values, and authorizing the local host in the device's `WirelessHosts` domain configuration [mobdevim/wifi connect/wifi_connect.m:20-72]().

When enabling wireless debugging, `wifi_connect()` queries `AMDeviceGetWirelessBuddyFlags()` [mobdevim/wifi connect/wifi_connect.m:37-37]() and merges flags to enable Wi-Fi discovery and broadcasting [mobdevim/wifi connect/wifi_connect.m:47-47](). It then retrieves existing entries under `com.apple.xcode.developerdomain` for `WirelessHosts` [mobdevim/wifi connect/wifi_connect.m:50-50](), appends the local host UUID if missing [mobdevim/wifi connect/wifi_connect.m:61-65](), and updates lockdown keys `EnableWifiDebugging` and `EnableWifiConnections` to `@YES` [mobdevim/wifi connect/wifi_connect.m:67-68](). When the disable option is specified, these values are reset or cleared [mobdevim/wifi connect/wifi_connect.m:39-45]().

```mermaid
graph TD
    A["CLIArgv"] --> B["wifi_connect(AMDeviceRef d, NSDictionary *options)"]
    B --> C["AMDeviceGetWirelessBuddyFlags(d, &flags)"]
    C --> D{"should_disable"}
    D -- Yes --> E["AMDeviceSetWirelessBuddyFlags(d, 0)"]
    E --> F["AMDeviceSetValue(d, wireless_lockdown, EnableWifiDebugging, @NO)"]
    D -- No --> G["AMDeviceSetWirelessBuddyFlags(d, flags | 3)"]
    G --> H["AMDeviceCopyValue(d, developerdomain, WirelessHosts, 0)"]
    H --> I["AMDeviceSetValue(d, developerdomain, WirelessHosts, mutableHosts)"]
    I --> J["AMDeviceSetValue(d, wireless_lockdown, EnableWifiDebugging, @YES)"]
```
Sources: [mobdevim/wifi connect/wifi_connect.m:20-72]()

For details, see [Wireless Debugging Setup (-w)](#6.1).

---

## 6.2 Developer Disk Image Mounting (`-I` / `-M`)

Developer Disk Images (DDIs) provide the core developer runtime libraries, developer disk mounts (`/Developer`), and debugging support services on iOS devices. Mounting a DDI is a prerequisite for executing instruments-based commands, process launching (`-o`), process listing/killing (`-p`/`-k`), and location simulation (`-L`).

The installation and uninstallation are handled by `install_ddi()` and `uninstall_ddi()` [mobdevim/install_ddi/install_ddi.m:27-78](). The `install_ddi()` function reads a cryptographic signature file and a DMG path from global options, tracks upload progress via `image_callback()` using a CLI progress bar [mobdevim/install_ddi/install_ddi.m:17-25](), and invokes `AMDeviceMountImage()` [mobdevim/install_ddi/install_ddi.m:62-62](). Conversely, `uninstall_ddi()` unmounts the `/Developer` volume via `AMDeviceUnmountImage()` [mobdevim/install_ddi/install_ddi.m:30-30]().

```mermaid
graph TD
    A["install_ddi(AMDeviceRef d, NSDictionary *options)"] --> B["NSData dataWithContentsOfFile:global_options.ddiSignatureInstallPath"]
    B --> C["progressbar_new"]
    C --> D["AMDeviceMountImage(d, ddiPath, op, image_callback, nil)"]
    D --> E{"Error Check"}
    E -- Success --> F["progressbar_update(progress, 100)"]
    E -- Failure --> G["derror(AMDErrorString)"]
    
    subgraph "Progress Handler"
    H["image_callback(NSDictionary *dict, id something)"] --> I["progressbar_update(progress, value)"]
    end
```
Sources: [mobdevim/install_ddi/install_ddi.m:17-78]()

For details, see [Developer Disk Image Mounting (-I/-M)](#6.2).

---

## 6.3 SpringBoard, Location Simulation and Notifications

Advanced device state management commands allow operators to interact with SpringBoard, simulate device coordinates, and broadcast notifications:
- **SpringBoard Layout (`-S`)**: Backs up, restores, or alters icon layouts and grid structures.
- **Location Simulation (`-L`)**: Connects to DDI-backed mobile services to inject latitude and longitude coordinates for testing location-aware applications.
- **Notification Proxy (`-n`)**: Communicates with the notification proxy service to broadcast system or application-level notifications.

For details, see [SpringBoard, Location Simulation and Notifications](#6.3).

---

# Page: Wireless Debugging Setup (-w)

# Wireless Debugging Setup (-w)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/wifi connect/wifi_connect.m](mobdevim/wifi connect/wifi_connect.m)
- [mobdevim/wifi connect/wifie_connect.h](mobdevim/wifi connect/wifie_connect.h)

</details>



## Purpose and Scope
This page documents the technical implementation of wireless debugging configuration in `mobdevim`, triggered by the `-w` command-line flag. Implemented primarily in `mobdevim/wifi connect/wifi_connect.m` [mobdevim/wifi connect/wifi_connect.m:1-73] and declared in `mobdevim/wifi connect/wifie_connect.h` [mobdevim/wifi connect/wifie_connect.h:1-22], this module enables or disables wireless debugging connections between an iOS device and a host machine. It manipulates low-level lockdown values, wireless buddy flags, and the device's authorized `WirelessHosts` developer domain configuration.

Sources: `mobdevim/wifi connect/wifi_connect.m:1-73`, `mobdevim/wifi connect/wifie_connect.h:1-22`

---

## Core Implementation and Workflow

The primary entry point for this subsystem is the function `wifi_connect(AMDeviceRef d, NSDictionary *options)` [mobdevim/wifi connect/wifi_connect.m:20-72]. It processes user-supplied configuration options regarding UUID overrides and disable flags, communicates with the connected device via MobileDevice APIs, and alters lockdown domains.

### Execution Steps
1. **Option Parsing & UUID Resolution**: The function inspects `options` for `kWifiConnectUUIDDisable` (`com.selander.wificonnect.uuid.disable`) to determine if wireless debugging should be disabled [mobdevim/wifi connect/wifi_connect.m:23]. It then checks for a custom UUID via `kWifiConnectUUID` (`com.selander.wificonnect.uuid`) [mobdevim/wifi connect/wifi_connect.m:17-18, 24]. If provided, it validates and normalizes the string using `CFUUIDCreateFromString` [mobdevim/wifi connect/wifi_connect.m:26-32]. If omitted, it defaults to the local host's UUID using `GetHostUUID()` [mobdevim/wifi connect/wifi_connect.m:34].
2. **Wireless Buddy Flags Management**: It retrieves current buddy flags using `AMDeviceGetWirelessBuddyFlags` [mobdevim/wifi connect/wifi_connect.m:37]. 
   - If `should_disable` is active, flags are set to `0` [mobdevim/wifi connect/wifi_connect.m:41].
   - Otherwise, flags are bitwise-ORed with `3` (`1` to enable Wi-Fi, `2` to broadcast) [mobdevim/wifi connect/wifi_connect.m:47].
3. **Lockdown and Domain Updates**: Depending on the desired state, lockdown keys under `com.apple.mobile.wireless_lockdown` and `com.apple.xcode.developerdomain` are updated [mobdevim/wifi connect/wifi_connect.m:42-44, 64-68].

```mermaid
graph TD
    A["CLI Entrypoint (-w)"] --> B["wifi_connect(AMDeviceRef d, NSDictionary *options)"]
    B --> C{"should_disable?"}
    C -- "Yes" --> D["AMDeviceSetWirelessBuddyFlags(d, 0)"]
    D --> E["AMDeviceSetValue: EnableWifiDebugging = @NO"]
    E --> F["AMDeviceSetValue: EnableWifiConnections = @NO"]
    F --> G["AMDeviceSetValue: WirelessHosts = @[]"]
    C -- "No" --> H["GetHostUUID() / kWifiConnectUUID"]
    H --> I["AMDeviceGetWirelessBuddyFlags"]
    I --> J["AMDeviceSetWirelessBuddyFlags(d, flags | 3)"]
    J --> K["AMDeviceCopyValue: WirelessHosts"]
    K --> L{"Host UUID Present?"}
    L -- "No" --> M["Append UUID to mutableHosts"]
    M --> N["AMDeviceSetValue: WirelessHosts = mutableHosts"]
    L -- "Yes" --> O["AMDeviceSetValue: EnableWifiDebugging = @YES"]
    N --> O
    O --> P["AMDeviceSetValue: EnableWifiConnections = @YES"]
```
Sources: `mobdevim/wifi connect/wifi_connect.m:20-72`

---

## Lockdown Keys and Domain Configuration

`mobdevim` interacts with specific domains and keys managed by `lockdownd` on the iOS device to authorize wireless connectivity.

| Domain | Key | Type | Role in `wifi_connect.m` |
| :--- | :--- | :--- | :--- |
| `com.apple.mobile.wireless_lockdown` | `EnableWifiDebugging` | Boolean (`@YES` / `@NO`) | Toggles the device's willingness to accept remote debugging connections over Wi-Fi [mobdevim/wifi connect/wifi_connect.m:42, 67]. |
| `com.apple.mobile.wireless_lockdown` | `EnableWifiConnections` | Boolean (`@YES` / `@NO`) | Controls general Wi-Fi connectivity features for developer tooling [mobdevim/wifi connect/wifi_connect.m:43, 68]. |
| `com.apple.xcode.developerdomain` | `WirelessHosts` | Array of Strings | Maintains a whitelist of host UUIDs authorized to debug the device wirelessly [mobdevim/wifi connect/wifi_connect.m:44, 50]. |

Sources: `mobdevim/wifi connect/wifi_connect.m:42-44, 67-68`

---

## Host UUID Handling

Host identification relies heavily on string representation of UUIDs. When a user passes an explicit UUID string via `kWifiConnectUUID`, `mobdevim` ensures it parses correctly:

```objc
CFUUIDRef ref = CFUUIDCreateFromString(kCFAllocatorDefault, (CFStringRef)uuid_param);
NSString *resolved_uuid = CFBridgingRelease(CFUUIDCreateString(kCFAllocatorDefault, ref));
if ([resolved_uuid isEqualToString:@"00000000-0000-0000-0000-000000000000"]) {
    derror("Couldn't resolve UUID: \"%s\"\n", uuid_param.UTF8String);
    exit(1);
}
uuid_param = resolved_uuid;
```
*Ref: [mobdevim/wifi connect/wifi_connect.m:26-32]*

If the resolved or default host UUID is not present within the array retrieved by `AMDeviceCopyValue` for `WirelessHosts`, `mobdevim` injects it into the mutable copy of the host array and commits the change back to the device via `AMDeviceSetValue` [mobdevim/wifi connect/wifi_connect.m:50-65].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Host Machine"] -->|Supplies UUID| B["mobdevim CLI Options"]
        B -->|Configures Connection| C["iOS Target Device"]
    end

    subgraph "Code Entity Space"
        D["wifi_connect.m:wifi_connect()"] -->|Calls| E["GetHostUUID()"]
        D -->|Calls| F["AMDeviceGetWirelessBuddyFlags()"]
        D -->|Calls| G["AMDeviceCopyValue()"]
        G -->|Checks WirelessHosts| H["NSMutableArray"]
        H -->|Updates Domain| I["AMDeviceSetValue()"]
    end

    B -.-> D
```
Sources: `mobdevim/wifi connect/wifi_connect.m:20-72`, `mobdevim/wifi connect/wifie_connect.h:1-22`

---

# Page: Developer Disk Image Mounting (-I/-M)

# Developer Disk Image Mounting (-I/-M)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/install_ddi/install_ddi.h](mobdevim/install_ddi/install_ddi.h)
- [mobdevim/install_ddi/install_ddi.m](mobdevim/install_ddi/install_ddi.m)

</details>



## Purpose and Scope

This page covers the implementation of Developer Disk Image (DDI) management in `mobdevim` via the `-I` (install) and `-M` (uninstall) commands. It details how DMG images and cryptographic signatures are uploaded to connected iOS devices using private `MobileDevice` APIs, how progress is tracked, and why mounting a DDI is a prerequisite for running developer-centric commands like process control (`-p`, `-k`), application launching (`-o`), and location simulation (`-L`).

Sources: `[mobdevim/install_ddi/install_ddi.m:1-78](), [mobdevim/install_ddi/install_ddi.h:1-22]()`

---

## Why DDI is Required for Developer Services

iOS devices run in a locked-down production state by default. While basic management tasks (such as app listing or standard installation) operate via standard lockdownd services, advanced developer operations require the iOS device to mount a developer disk image (`/Developer`). 

Commands that rely on the remote instruments server (`com.apple.instruments.remoteserver`) or specialized developer services fail if the DDI is not mounted:
* **Process Listing (`-p`) and Process Killing (`-k`)**: These communicate with the instruments service running inside the mounted developer disk image via DTX channels.
* **Launching Applications (`-o`)**: Process control and instrumentation tools require the DDI to spawn and attach to target processes.
* **Location Simulation (`-L`)**: Simulating GPS coordinates relies on DDI-hosted daemons and services.

Sources: `[mobdevim/install_ddi/install_ddi.m:1-78]()`

---

## DDI Installation and Unmounting Implementation

The core logic for mounting and unmounting developer images is implemented in `mobdevim/install_ddi/install_ddi.m`. 

### Unmounting (`uninstall_ddi`)
The `uninstall_ddi` function unmounts the developer disk image from the `/Developer` mount point on the target device by invoking the private function `AMDeviceUnmountImage()`.

```objc
int uninstall_ddi(AMDeviceRef d, NSDictionary *options) {
    dprint("attempting to unmount the /Developer image... ");
    amd_err er = AMDeviceUnmountImage(d, @"/Developer");
    if ( er != ERR_SUCCESS) {
        derror("Error (%s) %d\n", AMDErrorString(er), er);
        return 1;
    } else {
        dprint("Image successfully unmounted!\n");
    }
    return 0;
}
```

Sources: `[mobdevim/install_ddi/install_ddi.m:27-39]()`

### Installing (`install_ddi`)
The `install_ddi` function validates global configuration options (`global_options.ddiInstallPath` and `global_options.ddiSignatureInstallPath`), loads the cryptographic signature into an `NSData` container, builds an options dictionary specifying the image type and destination, and passes them to `AMDeviceMountImage()`.

```objc
int install_ddi(AMDeviceRef d, NSDictionary *options) {
    if (!global_options.ddiInstallPath || !global_options.ddiSignatureInstallPath) {
        derror("<DDI> <DDI Signature> needed\n");
        exit(1);
    }
    
    NSData *dataSIG = [NSData dataWithContentsOfFile:global_options.ddiSignatureInstallPath];
    if (!dataSIG) {
        dprint("Need a valid signature\n");
        exit(1);
    }
    NSDictionary *op = @{@"ImageSignature" :  dataSIG, @"ImageType": @"Developer", @"DiskImage" : @"/Developer"};

    progress = progressbar_new("Installing... ", 100);
    progressbar_update(progress, 0);
    amd_err er = AMDeviceMountImage(d,  global_options.ddiInstallPath, op, image_callback, nil);
    
    if (er != ERR_SUCCESS) {
        progressbar_update_label(progress, "Error:");
        progressbar_update(progress, 0);
        progressbar_finish(progress);
        derror("Error (%s) %d\n", AMDErrorString(er), er);
        return 1;
    } else {
        progressbar_update(progress, 100);
        progressbar_update_label(progress, "DDI mounted to /Developer!");
        progressbar_finish(progress);
    }
    AMDeviceStopSession(d);
    AMDeviceDisconnect(d);
    return 0;
}
```

Sources: `[mobdevim/install_ddi/install_ddi.m:42-78]()`

---

## Progress Tracking and Callbacks

During DDI mounting, `AMDeviceMountImage()` accepts a callback function pointer (`image_callback`) to report real-time installation progress.

```objc
static void image_callback(NSDictionary *dict, id something) {
    if (progress) {
        NSNumber *complete = dict[@"PercentComplete"];
        if (complete) {
            unsigned long value = [complete unsignedIntegerValue];
            progressbar_update(progress, value);
        }
    }
}
```

The callback extracts the `PercentComplete` key from the dictionary sent by the MobileDevice subsystem and updates the CLI progress bar (`progressbar *progress`).

Sources: `[mobdevim/install_ddi/install_ddi.m:15-25]()`

---

## Architectural Data Flow

```mermaid
graph TD
    CLI["CLI Argument Parser"] -->|"-I <dmg> <sig>"| InstallDDI["install_ddi()"]
    InstallDDI -->|Load Signature| NSDataSig["NSData dataWithContentsOfFile"]
    NSDataSig -->|Build Options Dict| OpDict["NSDictionary op (@ImageSignature, @ImageType, @DiskImage)"]
    OpDict -->|AMDeviceMountImage| MobileDevice["MobileDevice Framework"]
    MobileDevice -->|Callback Dictionary| Callback["image_callback()"]
    Callback -->|PercentComplete| ProgressBar["progressbar_update()"]
    MobileDevice -->|Success/Error| Finish["AMDeviceStopSession() & Disconnect"]
```

Sources: `[mobdevim/install_ddi/install_ddi.m:42-78]()`

---

## Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DDI Mount Command (-I)"]
        B["Progress Tracking Callback"]
        C["Unmount Command (-M)"]
    end

    subgraph "CodeEntitySpace"
        D["install_ddi(AMDeviceRef d, NSDictionary *options)"]
        E["image_callback(NSDictionary *dict, id something)"]
        F["uninstall_ddi(AMDeviceRef d, NSDictionary *options)"]
    end

    A --> D
    B --> E
    C --> F
```

Sources: `[mobdevim/install_ddi/install_ddi.m:17-78](), [mobdevim/install_ddi/install_ddi.h:21-22]()`

---

# Page: SpringBoard, Location Simulation and Notifications

# SpringBoard, Location Simulation and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/SimulateLocation/sim_location.h](mobdevim/SimulateLocation/sim_location.h)
- [mobdevim/SimulateLocation/sim_location.m](mobdevim/SimulateLocation/sim_location.m)
- [mobdevim/notifications/notifications.h](mobdevim/notifications/notifications.h)
- [mobdevim/notifications/notifications.mm](mobdevim/notifications/notifications.mm)
- [mobdevim/springboardservices/springboardservices.h](mobdevim/springboardservices/springboardservices.h)
- [mobdevim/springboardservices/springboardservices.m](mobdevim/springboardservices/springboardservices.m)

</details>



## Purpose and Scope

This page documents the implementation of device configuration and interaction features in `mobdevim` under section 6.3: SpringBoard layout manipulation (`-S`), location simulation (`-L`), and notification proxy operations (`-n`). These utilities communicate with specialized Apple mobile services (`com.apple.springboardservices`, `com.apple.dt.simulatelocation`, and `com.apple.mobile.notification_proxy`) via lockdown service connections to modify device state, simulate coordinates, or inject payloads.

---

## 1. SpringBoard Icon Management (`-S`)

SpringBoard layout management is implemented in `mobdevim/springboardservices/springboardservices.m`. The entry point function `springboard_services(AMDeviceRef d, NSDictionary *options)` opens a connection to the `com.apple.springboardservices` lockdown service [mobdevim/springboardservices/springboardservices.m:22-30]().

### Protocol Commands and Metrics

The service relies on property list messaging exchanged over `AMDServiceConnectionRef`:
- **`getHomeScreenIconMetrics`**: Retrieves home screen grid geometry, including maximum pages, folder pages, rows, and columns [mobdevim/springboardservices/springboardservices.m:35-45]().
- **`getIconState`**: Fetches the current nested array structure representing icon placement across pages, folders, and the dock [mobdevim/springboardservices/springboardservices.m:49-55]().
- **`setIconState`**: Applies a modified icon array back to SpringBoard [mobdevim/springboardservices/springboardservices.m:64]().

### Backup, Restore, and "Asshole Mode"

The `-S` flag supports several operational modes governed by `options[kSBCommand]` [mobdevim/springboardservices/springboardservices.m:57]():
1. **Backup / Export**: If no command option is specified, the current icon state is serialized into an XML plist at `/tmp/<UDID>_sbicons.plist` and opened via `NSWorkspace` [mobdevim/springboardservices/springboardservices.m:83-90](). A backup is also maintained at `$TMPDIR/<UDID>_sbicons.backup` [mobdevim/springboardservices/springboardservices.m:25]().
2. **Restore**: If a backup file exists and `"restore"` is specified, the layout is restored from the local backup file [mobdevim/springboardservices/springboardservices.m:59-69]().
3. **Custom Plist Import**: If `optionsCommand` points to a valid file path on the host, that property list is parsed and applied as the new icon state [mobdevim/springboardservices/springboardservices.m:96-113]().
4. **"Asshole" Mode**: If `optionsCommand` equals `"asshole"`, all apps and nested folder contents are flattened into a single array, shuffled using `arc4random_uniform`, and randomly redistributed across pages [mobdevim/springboardservices/springboardservices.m:116-153]().

```mermaid
graph TD
    A["springboard_services"] --> B["AMDStartService com.apple.springboardservices"]
    B --> C["getHomeScreenIconMetrics"]
    B --> D["getIconState"]
    D --> E{"Command Type"}
    E -->|None| F["Export to /tmp/sbicons.plist"]
    E -->|restore| G["Load backup & setIconState"]
    E -->|filepath| H["Load external plist & setIconState"]
    E -->|asshole| I["Flatten & Shuffle Icons"]
    I --> J["setIconState"]
```
Sources: [mobdevim/springboardservices/springboardservices.m:22-160]()

---

## 2. Location Simulation (`-L`)

Location simulation is handled in `mobdevim/SimulateLocation/sim_location.m`. The function `sim_location(AMDeviceRef d, NSDictionary *options)` interfaces with the Developer Disk Image (DDI) service `com.apple.dt.simulatelocation` [mobdevim/SimulateLocation/sim_location.m:31-41]().

### Data Serialization and Protocol Flow

The service expects binary control messages followed by length-prefixed UTF-8 coordinate strings:
1. A 4-byte integer command flag (`SERVICE_START` (`0x0000000`) or `SERVICE_STOP` (`0x1000000`)) is sent via `AMDServiceConnectionSend` [mobdevim/SimulateLocation/sim_location.m:28-44]().
2. If stopping simulation, the service disconnects immediately [mobdevim/SimulateLocation/sim_location.m:45-48]().
3. If starting, latitude and longitude strings are transmitted via `write_string()`, which prefixes the string length in network byte order (`htonl`) followed by the raw UTF-8 bytes [mobdevim/SimulateLocation/sim_location.m:15-26, 50-58]().

```mermaid
graph TD
    A["sim_location"] --> B["AMDStartService com.apple.dt.simulatelocation"]
    B --> C{"Lat/Lon Valid?"}
    C -->|No| D["Send SERVICE_STOP"]
    C -->|Yes| E["Send SERVICE_START"]
    E --> F["write_string latitude"]
    F --> G["write_string longitude"]
    G --> H["AMDeviceDisconnect"]
```
Sources: [mobdevim/SimulateLocation/sim_location.m:15-63]()

---

## 3. Notifications and Notification Proxy (`-n`)

Notification proxy interactions are implemented in `mobdevim/notifications/notifications.mm`. The `notification_proxy` function communicates with `com.apple.mobile.notification_proxy` and integrates with DTX channels for process/device signaling [mobdevim/notifications/notifications.mm:96, 107]().

### Payload Management

When triggering push notifications or notification proxy payloads:
- `handleNoFilepathGiven()` checks `global_options.pushNotificationPayloadPath` [mobdevim/notifications/notifications.mm:45-46]().
- If no path is provided, it attempts to load or create a default Apple Push Notification service (APNS) dictionary at `/tmp/apns_payload.plist` containing standard alert title, body, badge, and sound dictionaries [mobdevim/notifications/notifications.mm:54-62]().
- The notification proxy connection can query device capabilities or interact with springboard metrics via `AMDServiceConnectionSendMessage` and `AMDServiceConnectionReceiveMessage` [mobdevim/notifications/notifications.mm:95-103]().

```mermaid
graph TD
    A["notification_proxy"] --> B["handleNoFilepathGiven"]
    B --> C{"Payload Path Exists?"}
    C -->|Yes| D["Read NSDictionary from file"]
    C -->|No| E["Generate default APNS plist at /tmp/apns_payload.plist"]
    D --> F["AMDStartService com.apple.mobile.notification_proxy"]
    E --> F
    F --> G["Send/Receive proxy commands"]
```
Sources: [mobdevim/notifications/notifications.mm:45-105]()

---

## Code Entity Mapping

The following diagram associates the functional subsystems with their underlying C/Objective-C symbols and service strings.

```mermaid
graph TD
    subgraph "SpringBoard Service"
      SB["springboardservices.m"] --> S1["springboard_services"]
      S1 --> S2["com.apple.springboardservices"]
    end
    subgraph "Location Simulation Service"
      LS["sim_location.m"] --> L1["sim_location"]
      L1 --> L2["com.apple.dt.simulatelocation"]
    end
    subgraph "Notification Proxy Service"
      NP["notifications.mm"] --> N1["notification_proxy"]
      N1 --> N2["com.apple.mobile.notification_proxy"]
    end
```
Sources: [mobdevim/springboardservices/springboardservices.m:30](), [mobdevim/SimulateLocation/sim_location.m:41](), [mobdevim/notifications/notifications.mm:96]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mobdevim/misc/ExternalDeclarations.h](mobdevim/misc/ExternalDeclarations.h)
- [mobdevim/misc/helpers.h](mobdevim/misc/helpers.h)
- [mobdevim/process/ios_instruments_client.mm](mobdevim/process/ios_instruments_client.mm)
- [mobdevim/process/process.mm](mobdevim/process/process.mm)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of key terms, data structures, macros, protocols, and subsystem identifiers used throughout the `mobdevim` codebase. Each entry maps high-level iOS engineering and jailbreak/developer concepts directly to their concrete implementations and code pointers within the repository.

---

## Core Device & Connection Terms

* **`AMDeviceRef`**  
  Opaque pointer to the primary device representation struct (`AMDevice`), encapsulating session state, USB/WiFi connection handles, lockdown connections, and device identifiers. Defined in `[mobdevim/misc/ExternalDeclarations.h:37-57]()`.

* **`InterfaceType`**  
  An enumeration defining the transport medium preference (`InterfaceTypeUSB`, `InterfaceTypeWIFI`, or `InterfaceTypeYOLODontCare`) used during device selection and discovery filtering. Defined in `[mobdevim/misc/ExternalDeclarations.h:102-106]()`.

* **`UDID`**  
  The unique device identifier string associated with an iOS device. In `mobdevim`, partial UDID matching is supported via `expectedPartialUDID` to filter devices during discovery. Defined in `[mobdevim/misc/helpers.h:133]()`.

* **`lockdownd`**  
  The system daemon running on iOS devices (`lockdownd`) responsible for device pairing, validation, session establishment, and spawning secure services via `AMDeviceSecureStartService`. Referenced across process connection flows in `[mobdevim/process/process.mm:23]()`.

* **`escrow bag`**  
  An encrypted data archive sent to `lockdownd` during secure service startup to authenticate and unlock device capabilities. Activated via the `@"UnlockEscrowBag": @YES` dictionary key. Defined in `[mobdevim/misc/helpers.h:71]()`.

* **`DDI` (Developer Disk Image)**  
  The developer disk image (`DeveloperDiskImage.dmg` and its signature file) that must be mounted on the device (`-I`) to unlock developer services like instruments (`com.apple.instruments.remoteserver`), process control, and location simulation. Handled in `[mobdevim/process/ios_instruments_client.mm:131]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Device Discovery"]
        B["Secure Service Launch"]
        C["Transport Preference"]
    end
    subgraph CodeEntitySpace
        D["AMDCreateDeviceList"]
        E["AMDeviceSecureStartService"]
        F["InterfaceType"]
        G["AMDeviceRef"]
    end
    A --> D
    A --> G
    B --> E
    C --> F
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `[mobdevim/misc/ExternalDeclarations.h:37-106]()`, `[mobdevim/misc/helpers.h:70-77]()`, `[mobdevim/process/ios_instruments_client.mm:114-137]()`*

---

## Services & Communication Subsystems

* **`AFC` (Apple File Connection)**  
  Protocol and file-transfer subsystem used to interact with application sandboxes and the device filesystem. Declared via `AFCConnectionRef`, `AFCFileDescriptorRef`, and related low-level file I/O APIs. Defined in `[mobdevim/misc/ExternalDeclarations.h:62-168]()`.

* **`House Arrest`**  
  A specialized lockdown service (`com.apple.afc.eatmydata` or similar proxy) that brokers AFC connections specifically into an installed application's container sandbox (used for `-y` yoink and `-s` send operations).

* **`DTX` (Developer Tools Transport)**  
  The binary protocol used by Xcode instruments to communicate with devices over `com.apple.instruments.remoteserver`. Implemented in `[mobdevim/process/ios_instruments_client.mm]()`.

* **`channel`**  
  An independent communication stream within the DTX protocol multiplexed over a single instruments service connection. Tracked via `cur_channel`. Defined in `[mobdevim/process/ios_instruments_client.mm:11]()`.

* **`message_aux_t`**  
  A serialization helper class used to construct argument payloads (integers, longs, objects, dictionaries) for DTX messages sent to the instruments server. Defined in `[mobdevim/process/ios_instruments_client.mm:26-78]()`.

* **`instruments remoteserver`**  
  The primary device service (`com.apple.instruments.remoteserver`) responsible for process listing, app launching, and performance monitoring. Connected in `[mobdevim/process/process.mm:23]()`.

* **`DVTSecureSocketProxy`**  
  An SSL-wrapped fallback service (`com.apple.instruments.remoteserver.DVTSecureSocketProxy`) used for instruments communication on newer iOS versions (iOS 14+). Implemented in `[mobdevim/process/process.mm:26]()`.

* **`debugserver`**  
  The remote debugging daemon (`com.apple.debugserver`) launched on the device to handle LLDB debugging sessions via socket proxying.

* **`AMS backup`**  
  Apple Mobile Sync backup subsystem providing programmatic device backups via `AMSInitialize` and `AMSBackupWithOptions`. Declared in `[mobdevim/misc/ExternalDeclarations.h:116-119]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Instruments Protocol"]
        B["Payload Serialization"]
        C["File Transfer"]
    end
    subgraph CodeEntitySpace
        D["com.apple.instruments.remoteserver"]
        E["message_aux_t"]
        F["AFCConnectionRef"]
    end
    A --> D
    B --> E
    C --> F
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: `[mobdevim/misc/ExternalDeclarations.h:62-168]()`, `[mobdevim/process/process.mm:20-35]()`, `[mobdevim/process/ios_instruments_client.mm:26-78]()`*

---

## Architecture & CLI Runtime

* **`global_options`**  
  Global configuration structure (`option_params`) holding runtime state, CLI flag values, bundle identifiers, paths, and device selection criteria. Defined in `[mobdevim/misc/helpers.h:106-137]()`.

* **`actionFunc`**  
  Function pointer signature used in dispatch tables to map parsed command-line flags to their corresponding subsystem implementation functions.

* **`derror`**  
  A variadic logging macro that formats error messages to `stderr` with file and line annotations when verbose mode (`DSDEBUG`) is enabled. Defined in `[mobdevim/misc/helpers.h:59-68]()`.

* **`AMDStartService`**  
  A convenience macro wrapping `AMDeviceSecureStartService` with standard input dictionaries (`InvalidateOnDetach`, `CloseOnInvalidate`, `UnlockEscrowBag`) and error-checking. Defined in `[mobdevim/misc/helpers.h:70-77]()`.

* **`DSCOLOR / DSDEBUG / DSPLIST`**  
  Environment variables that control runtime output formatting: ANSI colorization (`DSCOLOR`), verbose debugging output (`DSDEBUG`), and property list formatting (`DSPLIST`). Documented in `[README.md:125-131]()`.

* **`wireless buddy flags`**  
  Configuration keys and authorization state markers (`WirelessHosts`, host UUIDs) used when pairing and connecting devices over Wi-Fi debugging (`-w`). Implemented in `[mobdevim/device/wifi_connect.m]()`.

---
*Sources: `[README.md:125-131]()`, `[mobdevim/misc/helpers.h:59-137]()`*

---

## Application & Device State Features

* **`SpringBoard`**  
  The iOS graphical home screen manager. Icon layout backup, restoration, and custom layouts (`-S asshole`) are managed via SpringBoard services. Implemented in `[mobdevim/springboard/springboardservices.m]()`.

* **`yoink`**  
  The feature (`-y`) that extracts an application's container sandbox contents to the local host machine using House Arrest and AFC traversal.

* **`WOMP.app / SBDummyTarget`**  
  Embedded dummy target applications extracted and installed transiently during LLDB debugging sessions to bootstrap the `debugserver` proxy workflow. Implemented in `[mobdevim/application/debug_application.m]()`.

* **`provisioning profile`**  
  Developer provisioning profiles installed on the device, queried and inspected via the `-P` command line option. Implemented in `[mobdevim/device/device_info.m]()`.

---
*Sources: `[README.md:82-95]()`, `[mobdevim/application/debug_application.m]()`, `[mobdevim/springboard/springboardservices.m]()`*