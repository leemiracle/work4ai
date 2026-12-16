# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [main.go](main.go)

</details>



`gxpc` is a Frida-based command-line interface (CLI) tool designed to monitor, intercept, and inspect macOS XPC traffic in real time. Inspired by `xpcspy`, `gxpc` recursively parses `xpc_object_t` structures, decodes binary plists, and unmarshals messages back into structured data representations [README.md:1-5]().

## Architecture at a Glance

The architecture is split between a Go host application that handles CLI parsing, process attachment, script compilation, and output formatting, and an injected TypeScript Frida agent that hooks `libxpc.dylib` primitives within the target macOS process.

```mermaid
graph TD
    CLI["User CLI Invocation"] -->|Cobra Command| RootCmd["rootCmd RunE [main.go:49]"]
    RootCmd -->|Enumerate/Connect| DevMgr["frida.NewDeviceManager() [main.go:96]"]
    RootCmd -->|Embeds & Stages| Stager["tempFiles Staging [main.go:33]"]
    Stager -->|Builds Bundle| Compiler["frida.NewCompiler() [main.go:231]"]
    Compiler -->|Injects Script| Session["frida.Session [main.go:167]"]
    Session -->|Hooks libxpc| Agent["frida.Script (script.ts)"]
```
Sources: [main.go:33-37](), [main.go:49-96](), [main.go:167-189](), [main.go:231-267]()

The Go host leverages the `frida-go` bindings and `cobra` for command routing [go.mod:7-8](). Upon execution, it packages the embedded TypeScript agent (`script.ts`) and dependency manifests into a temporary staging directory (`/tmp/gxpc`), resolves dependencies via `npm install`, and compiles the agent using `frida.Compiler` with Terser compression before injecting it into the target PID or spawned binary [main.go:24-25, main.go:205-255]().

## Child Pages

For detailed documentation on specific subsystems, refer to the following child pages:

- **[Getting Started & Installation](#1.1)** — Covers prerequisites including the Frida devkit, Go, npm, and `jlutil`, alongside build instructions and first run verification [README.md:7-14]().
- **[CLI Usage and Flags](#1.2)** — Details all configuration flags (`-i`, `-r`, `-n`, `-p`, `-f`, `-o`, `-c`, and their whitelist/blacklist variants), attach versus spawn execution modes, and example invocation scenarios [README.md:15-51]().

Sources: [README.md:1-51](), [go.mod:1-18](), [main.go:1-285]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope

This document details the system requirements, environment configuration, dependency installation, and compilation steps necessary to set up `gxpc`. It focuses on the underlying toolchain requirements—specifically the Go runtime, CGO bindings for the Frida devkit (`github.com/frida/frida-go`), Node.js/npm tooling, and the compilation sequence required to produce a functional macOS XPC traffic sniffer binary.

---

## 1. System Prerequisites

Before building or running `gxpc`, the host environment must satisfy several toolchain and library dependencies. Because `gxpc` interfaces directly with target processes via Frida's native core bindings, standard Go compilation requires properly linked C headers and libraries.

### Core Dependencies
* **Go Runtime (v1.20+)**: Required to compile the host CLI application, manage command-line parsing via `github.com/spf13/cobra`, and execute the core monitoring loop [go.mod:3-8]().
* **Frida Devkit**: The Frida C devkit (`frida-core`) must be present in the system library path or specified via CGO flags so that `github.com/frida/frida-go` can resolve dynamic symbols during compilation [go.mod:7](), [README.md:12]().
* **Node.js & npm**: Required to compile and bundle the TypeScript-based instrumentation agent injected into target processes.
* **macOS Host**: `gxpc` is designed specifically for macOS (supporting both `x86_64` and `arm64` architectures) to intercept and parse Mach-O `xpc_object_t` structures [README.md:9]().

```
Sources: [go.mod:1-18](), [README.md:1-12]()
```

---

## 2. Frida Devkit & CGO Setup

The Go host module imports `github.com/frida/frida-go`, which relies on CGO to communicate with the native Frida core library [go.mod:7](). 

```
Sources: [go.mod:5-9]()
```

### Devkit Configuration Steps
1. Download the appropriate architecture-specific Frida devkit (`frida-core-dev-macos-*.tar.xz`) matching your host machine (`x86_64` or `arm64`) from the official Frida releases [README.md:9-12]().
2. Extract the header files (`frida-core.h`) and static/shared libraries (`libfrida-core.a`) into your local C include and library search paths (e.g., `/usr/local/include/frida-core` and `/usr/local/lib`, or via environment variables `CGO_CFLAGS` and `CGO_LDFLAGS`).
3. Ensure the `pkg-config` utility can locate `frida-core.pc` if utilizing automated build flags.

```
Sources: [README.md:9-12]()
```

---

## 3. Building and Installation

Once the prerequisite Frida devkit and Go toolchain are configured, `gxpc` can be installed directly via the Go command-line tool or compiled manually from source.

### Automated Installation via Go
To fetch and install the latest version of `gxpc` directly into your `$GOPATH/bin`:

```bash
go install github.com/ReverseApple/gxpc@latest
```

```
Sources: [README.md:13]()
```

### Manual Source Build
To clone and build from a local working copy:

```bash
git clone https://github.com/ReverseApple/gxpc.git
cd gxpc
go build -o gxpc .
```

```
Sources: [README.md:1-14]()
```

---

## 4. Architecture and Build Data Flow

The following diagram illustrates the relationship between the developer environment, external dependencies (`go.mod`), the Frida devkit, and the final compiled `gxpc` binary.

Title: "Build and Dependency Architecture"
```mermaid
graph TD
    A["DeveloperEnvironment"] -->|Provides| B["GoRuntime_v1.20"]
    A -->|Provides| C["FridaDevkit_CGO"]
    A -->|Provides| D["NodeJS_npm"]
    B -->|ResolvesDeps| E["go.mod"]
    E -->|Imports| F["github.com/frida/frida-go"]
    E -->|Imports| G["github.com/spf13/cobra"]
    E -->|Imports| H["github.com/fatih/color"]
    C -->|LinksNative| F
    F -->|CompilesTo| I["gxpcBinary"]
    D -->|BundlesAgent| I
```

```
Sources: [go.mod:1-18](), [README.md:1-14]()
```

---

## 5. Runtime Initialization Flow

When the compiled binary initializes for the first time, it configures command-line options via `github.com/spf13/cobra` and establishes communication channels with the target device.

Title: "Runtime Initialization Sequence"
```mermaid
graph TD
    J["MainEntrypoint"] -->|ParsesFlags| K["CobraRootCmd"]
    K -->|EnumeratesDevices| L["frida.DeviceManager"]
    L -->|TargetsProcess| M["SpawnOrAttach"]
    M -->|InjectsAgent| N["TypeScriptAgent_Script"]
    N -->|StreamsTraffic| O["HostMessageLoop"]
```

```
Sources: [go.mod:8](), [README.md:17-36]()
```

---

## 6. First Run and Verification

To verify that `gxpc` is successfully installed and that your host environment can communicate with local Frida targets, execute the device listing command:

```bash
gxpc --list
```

Or connect to the default USB/local device layer to inspect a spawned binary:

```bash
gxpc -i local -f /bin/cat /tmp/somefile
```

If specific command-line arguments must be passed to the target binary being spawned, separate them using double dashes (`--`):

```bash
gxpc -i local -f /path/to/binary -- -a -b "TEST"
```

```
Sources: [README.md:28-43]()
```

---

# Page: CLI Usage and Flags

# CLI Usage and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [airplane_mode.png](airplane_mode.png)
- [main.go](main.go)
- [running.png](running.png)
- [running_one.png](running_one.png)

</details>



The purpose of this page is to document the command-line interface (CLI) implementation, option flags, execution modes (attach versus spawn), filtering capabilities, and practical invocations of `gxpc`. The host CLI is written in Go using the `github.com/spf13/cobra` package (`[main.go:10]()`) and interacts with the Frida instrumentation framework (`[main.go:96-131]()`).

---

## 1.2.1 Command-Line Interface Structure (`rootCmd`)

The core command entrypoint is defined by `rootCmd` (`[main.go:43-49]`), which processes arbitrary positional binary arguments (`[spawn_args]`) and flag values within its `RunE` execution closure (`[main.go:49]`). 

```mermaid
graph TD
    A["CLIInvocation"] --> B["rootCmd RunE"["main.go:49"]]
    B --> C["cmd.Flags().GetStringconfig"["main.go:50"]]
    B --> D["cmd.Flags().GetBoollist"["main.go:60"]]
    B --> E["frida.NewDeviceManager"["main.go:96"]]
    E --> F["mgr.EnumerateDevices"["main.go:97"]]
    
    Sources: [main.go:43-110]()
```

Sources: [main.go:43-110]()

---

## 1.2.2 Flag Reference and Options

`gxpc` exposes a comprehensive flag set for device selection, process targeting, output redirection, configuration overrides, and filtering.

| Flag | Long Flag | Default | Description |
| :--- | :--- | :--- | :--- |
| `-c` | `--config` | `~/gxpc.conf` | Path to the JSON configuration store for symbol offsets (`[main.go:50-58]()`). |
| `-l` | `--list` | `false` | Enumerates available Frida devices and terminates (`[main.go:60-63]`, `[main.go:102-110]()`). |
| `-i` | `--id` | `""` | Connects to a specific Frida device ID (`[main.go:65-68]`, `[main.go:116-120]()`). Defaults to USB (`[main.go:129]()`). |
| `-r` | `--remote` | `""` | Connects to a remote Frida device at a given IP address (`[main.go:70-73]`, `[main.go:121-127]()`). |
| `-p` | `--pid` | `-1` | Attaches directly to an existing process PID (`[main.go:75-78]`, `[main.go:166-170]()`). |
| `-n` | `--name` | `""` | Resolves a process name to its PID via `dev.EnumerateProcesses` (`[main.go:80-83]`, `[main.go:141-153]()`). |
| `-f` | `--file` | `""` | Spawns a binary executable file path with optional arguments (`[main.go:155-158]`, `[main.go:172-189]()`). |
| `-o` | `--output` | `""` | Persists terminal session output to the specified file (`[main.go:85-94]()`). |
| `-b` | `--blacklist` | `[]` | Blacklists XPC connections by name patterns (`[README.md:24]`, `[main.go:270]()`). |
|      | `--blacklistp`| `[]` | Blacklists XPC connections by process IDs (`[README.md:25]`, `[main.go:280]()`). |
| `-w` | `--whitelist` | `[]` | Whitelists XPC connections by name patterns (`[README.md:34]`, `[main.go:275]()`). |
|      | `--whitelistp`| `[]` | Whitelists XPC connections by process IDs (`[README.md:35]`, `[main.go:285]()`). |

Sources: [main.go:50-94](), [README.md:23-36]()

---

## 1.2.3 Attachment vs. Spawn Execution Modes

`gxpc` supports two distinct target acquisition lifecycles: **Attach Mode** and **Spawn Mode**.

```mermaid
graph TD
    Start["rootCmd RunE Entry"] --> CheckPID{"procPid != -1 or procName resolved?"}
    
    CheckPID -- Yes --> AttachMode["dev.AttachprocPid"["main.go:167"]]
    CheckPID -- No --> CheckFile{"file flag provided?"}
    
    CheckFile -- Yes --> SpawnMode["frida.NewSpawnOptions / dev.Spawnfile"["main.go:172-179"]]
    SpawnMode --> AttachSpawned["dev.AttachspawnedPID"["main.go:184"]]
    AttachSpawned --> SetSpawnedFlag["spawned = true"["main.go:188"]]
    
    CheckFile -- No --> Err["Return error: missing target"["main.go:160-162"]]
    
    AttachMode --> CompileAgent["Compile & Inject Agent script"["main.go:204-268"]]
    SetSpawnedFlag --> CompileAgent
    
    Sources: [main.go:139-192]()
```

*   **Attach Mode (`-p PID` or `-n ProcessName`):** The Go host queries the device via `dev.EnumerateProcesses` if only a name is given (`[main.go:141-153]()`), resolves the PID, and establishes an active debugging session via `dev.Attach(procPid, nil)` (`[main.go:167]()`).
*   **Spawn Mode (`-f /path/to/binary`):** If no PID or process name is specified, `gxpc` configures a new process instance using `frida.NewSpawnOptions()`, sets the argument vector `argv` (including positional flags after `--`), spawns the process via `dev.Spawn(file, opts)`, and subsequently attaches to the newly allocated PID (`[main.go:172-188]()`).

Sources: [main.go:139-192]()

---

## 1.2.4 Filtering Subsystem

Connection monitoring can be scoped using name-based or PID-based whitelist and blacklist rules. The Cobra flag parser extracts these rules into string slices (`[main.go:270-285]()`).

*   **Precedence:** If both connection name filters and PID filters are supplied simultaneously, connection names take precedence over PIDs (`[README.md:45]()`).
*   **Multiple Values:** Filters accept comma-delimited or multi-value inputs (e.g., `--blacklistp "89,32,41"`) (`[README.md:46-47]()`).

Sources: [main.go:270-285](), [README.md:45-47]()

---

## 1.2.5 Example Invocations and Visual Output

### Basic Attachment
To attach to an existing process ID (`PID 1337`) on the default USB device:
```bash
gxpc -p 1337
```
Sources: [README.md:32](), [README.md:38]()

### Spawning with Arguments
To spawn a binary with standard file arguments:
```bash
gxpc -i local -f /bin/cat /tmp/somefile
```
Sources: [README.md:42]()

### Spawning with Sub-Arguments Separator (`--`)
To pass specific flag arguments directly to the target child binary rather than Cobra:
```bash
gxpc -i local -f /path/to/binary -- -a -b "TEST"
```
Sources: [README.md:43]()

### Visual Terminal Output
Below is an illustration of `gxpc` capturing live XPC messages in the terminal interface:

![Running gxpc](running.png)

Sources: [README.md:49]()

---

# Page: Go Host Application

# Go Host Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)

</details>



## Purpose and Scope
The Go host application serves as the core orchestration layer for `gxpc`. Built around the Cobra CLI framework [main.go:10] and the Frida Go bindings [main.go:9], it handles user command-line arguments, communicates with target devices, manages process lifecycles (spawn/attach), stages and compiles the TypeScript agent, processes real-time message streams, and formats output. 

This page provides a high-level summary of the Go architecture and links to detailed child pages for each subsystem.

Sources: [main.go:1-49]()

---

## Architecture Overview

The execution flow begins in `rootCmd` [main.go:43], where flags are evaluated to discover target devices [main.go:96-138], target processes are attached or spawned [main.go:166-189], and the Frida agent is compiled [main.go:230-262] and injected into the target session [main.go:264-267].

Diagram Title: Go Host Execution and Session Initialization Flow
```mermaid
graph TD
    A["rootCmd RunE" / main.go:49] --> B["frida.NewDeviceManager" / main.go:96]
    B --> C["Device Resolution / main.go:115-131"]
    C --> D["Target Attach or Spawn / main.go:166-189]
    D --> E["Staging & npm install / main.go:204-224]
    E --> F["frida.NewCompiler / main.go:231]
    F --> G["session.CreateScript / main.go:264]
```
Sources: [main.go:43-267]()

---

## Subsystem Overviews and Child Pages

### Command Entrypoint and Frida Session Lifecycle
The CLI entrypoint parses flags, manages device enumeration (USB, remote, or local host), resolves target processes by PID or name, handles spawn vs. attach logic, and manages clean teardown upon receiving termination signals.
* For details, see [Command Entrypoint and Frida Session Lifecycle](#2.1).

Sources: [main.go:43-202]()

### Agent Staging and Compilation
`gxpc` embeds the TypeScript agent source files (`script.ts`, `package.json`, `package-lock.json`) using Go's `embed` package [main.go:24-31]. It stages these assets into a temporary directory (`/tmp/gxpc`), resolves dependencies via `npm install`, and compiles the agent using `frida.Compiler` with Terser compression, caching the result as `_agent.js` [main.go:204-262].
* For details, see [Agent Staging and Compilation](#2.2).

Sources: [main.go:24-38, 204-262]()

### Message Handling, Filtering and Output Formatting
Once the agent script is injected, incoming messages from the Frida script are intercepted via event listeners. Messages pass through whitelist and blacklist regex filters, and payloads are formatted for terminal output or decoded via external tools like `jlutil`.
* For details, see [Message Handling, Filtering and Output Formatting](#2.3).

Sources: [main.go:270-285]()

### Logging Subsystem
The host application uses a centralized logging mechanism to handle console output, severity levels, colorization, and file persistence when an output path is supplied via flags.
* For details, see [Logging Subsystem](#2.4).

Sources: [main.go:41, 85-94]()

### Offsets Configuration Store
Configuration management handles persistence of offsets data (`gxpc.conf`), enabling the host to supply architecture-specific symbol offsets to the Frida agent during startup.
* For details, see [Offsets Configuration Store](#2.5).

Sources: [main.go:50-58]()

---

## Subsystem Relationships

Diagram Title: Host Subsystem Interactions
```mermaid
graph LR
    subgraph "Go Host Application"
    A["rootCmd" / main.go:43] --> B["Logger" / main.go:41]
    A --> C["frida.DeviceManager" / main.go:96]
    A --> D["frida.Compiler" / main.go:231]
    end
    C --> E["frida.Session" / main.go:113]
    D --> E
    E --> F["frida.Script" / main.go:264]
```
Sources: [main.go:43-264]()

---

# Page: Command Entrypoint and Frida Session Lifecycle

# Command Entrypoint and Frida Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)

</details>



## Purpose and Scope
This document details the execution flow of the `gxpc` Go host application starting from the Cobra command entrypoint (`rootCmd.RunE`). It covers command-line flag parsing, Frida device enumeration and resolution, process targeting via PID or process name, choosing between attach and spawn modes, managing session lifecycle events (such as detach and crash signals), and resource cleanup.

Sources: [main.go:43-193]()

---

## Command Entrypoint and Flag Extraction

The CLI application is structured around a single root Cobra command, `rootCmd`, defined in `main.go`. When executed, `RunE` first retrieves and validates execution flags such as configuration paths, target device identifiers, PIDs, target process names, files to spawn, and logging output destinations [main.go:49-94]().

```
+-------------------------------------------------------------+
|                     rootCmd.RunE                            |
|                 [main.go:49-193]()                          |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|              cmd.Flags() Flag Extraction                    |
|       (config, list, id, remote, pid, name, output)         |
|                 [main.go:50-88]()                           |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|               frida.NewDeviceManager()                      |
|                 [main.go:96-100]()                          |
+-------------------------------------------------------------+
```

Sources: [main.go:43-110]()

---

## Device Enumeration and Resolution

Once the `frida.DeviceManager` instance is initialized via `frida.NewDeviceManager()`, `gxpc` enumerates available devices using `mgr.EnumerateDevices()` [main.go:96-100](). 

If the `--list` flag is specified, the application iterates through the enumerated devices, logs their types, names, and IDs, and terminates early [main.go:102-110](). Otherwise, it resolves the target device using the following selection priority:
1. **Device ID (`--id`)**: Matches a specific device ID [main.go:116-120]().
2. **Remote Device (`--remote`)**: Connects to a remote address using `mgr.AddRemoteDevice()` [main.go:121-127]().
3. **Default Device**: Falls back to `frida.USBDevice()` [main.go:129]() if no specific targeting flags are provided.

```mermaid
graph TD
    A["rootCmd.RunE"] --> B["frida.NewDeviceManager()"]
    B --> C["mgr.EnumerateDevices()"]
    C --> D{"--list flag set?"}
    D -- Yes --> E["Print devices and exit"]
    D -- No --> F{"Target specified?"}
    F -- "--id" --> G["Match d.ID()"]
    F -- "--remote" --> H["mgr.AddRemoteDevice()"]
    F -- Default --> I["frida.USBDevice()"]
    G --> J["Device Resolved"]
    H --> J
    I --> J
```

Sources: [main.go:96-138]()

---

## Process Targeting, Spawn, and Attach Logic

After establishing a valid `frida.Device`, `gxpc` determines how to hook into the target application. Target resolution supports three modes:
- **PID Targeting (`--pid`)**: Attaches directly to an already running process by its numeric PID [main.go:166-170]().
- **Process Name Targeting (`--name`)**: If PID is not provided (`-1`) but a process name is supplied via `--name`, `gxpc` enumerates minimal process scopes (`dev.EnumerateProcesses(frida.ScopeMinimal)`) to locate and resolve the matching PID [main.go:139-153]().
- **File Spawn (`--file` / arguments)**: If neither PID nor name resolves to an active process, `gxpc` spawns a new binary using `dev.Spawn()` configured with custom command-line arguments via `frida.NewSpawnOptions()`, followed by attaching to the newly created process ID [main.go:171-189]().

```mermaid
graph TD
    A["Device Resolution"] --> B{"PID provided?"}
    B -- Yes --> C["dev.Attach(procPid)"]
    B -- No --> D{"Process Name provided?"}
    D -- Yes --> E["dev.EnumerateProcesses()"]
    E --> F["Match process.Name() == procName"]
    F --> G["Resolve procPid"]
    G --> C
    D -- No --> H{"File provided?"}
    H -- Yes --> I["dev.Spawn(file, opts)"]
    I --> J["dev.SpawnedPID"]
    J --> C
    H -- No --> K["Return error: missing target"]
```

Sources: [main.go:139-190]()

---

## Frida Session Lifecycle and Detach Signals

Upon successful attachment, a `frida.Session` is obtained (`dev.Attach`) [main.go:167,184](). `gxpc` registers an event listener on the session for the `"detached"` event [main.go:196](). 

If the target process crashes or detaches unexpectedly, the event callback captures the `frida.SessionDetachReason` and any associated `frida.Crash` reports, logs the summary, and signals the internal `detached` channel to tear down execution [main.go:196-202](). Session resources and device connections are cleaned up using deferred calls to `session.Clean()` and `dev.Clean()` [main.go:136,190]().

```mermaid
graph TD
    A["dev.Attach()"] --> B["frida.Session Created"]
    B --> C["session.On('detached')"]
    C --> D{"Reason / Crash Occurred?"}
    D -- Yes --> E["logger.Errorf(Crash Report)"]
    E --> F["Send to detached channel"]
    D -- No --> F
    F --> G["defer session.Clean()"]
    G --> H["defer dev.Clean()"]
```

Sources: [main.go:136-202]()

---

# Page: Agent Staging and Compilation

# Agent Staging and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This page documents the agent staging, dependency management, and compilation pipeline implemented in the Go host application. Before injecting the Frida agent into a target process, `gxpc` extracts embedded TypeScript source files and package manifests, stages them into a temporary directory (`/tmp/gxpc`), resolves Node.js dependencies via `npm`, and compiles the agent script using `frida.Compiler` with Terser compression. It also implements an optimization caching mechanism via `_agent.js` to avoid redundant compilation overhead across runs.

Sources: `main.go:20-262`, `package.json:1-14`, `package-lock.json:1-23`

---

## Embedded Assets and Staging Architecture

The Go binary encapsulates the TypeScript agent source and Node.js project manifests directly within its executable image using Go's `embed` directive. This guarantees that `gxpc` remains a self-contained CLI tool without requiring external file distributions on the host system at runtime.

The embedded variables `scriptContent`, `packageJSON`, and `packageLockJSON` are aggregated into a configuration map `tempFiles` [main.go:24-37]():

```go
//go:embed script.ts
var scriptContent []byte

//go:embed package.json
var packageJSON []byte

//go:embed package-lock.json
var packageLockJSON []byte

var tempFiles = map[string][]byte{
	"script.ts":         scriptContent,
	"package.json":      packageJSON,
	"package-lock.json": packageLockJSON,
}
```

During execution within `rootCmd`'s `RunE` lifecycle, `gxpc` targets the operating system's temporary directory, creating a dedicated staging workspace at `filepath.Join(os.TempDir(), "gxpc")` [main.go:204-207](). If `script.ts` does not already exist in the staging directory, all elements of `tempFiles` are written to disk with full permissions [main.go:209-213]().

### Staging Architecture Flow

```mermaid
graph TD
  subgraph "Natural Language Space: Go Binary Assets"
    A["Embedded TypeScript Agent"] -->|go:embed| B["scriptContent"]
    C["Embedded Package Manifest"] -->|go:embed| D["packageJSON"]
    E["Embedded Lockfile"] -->|go:embed| F["packageLockJSON"]
  end

  subgraph "Code Entity Space: Staging Execution"
    B & D & F --> G["tempFiles map [main.go:33-37]"]
    G --> H["os.MkdirAll tempDir [main.go:207]"]
    H --> I["os.WriteFile script.ts [main.go:210-212]"]
  end
```
Sources: `main.go:20-213`

---

## Dependency Installation & npm Integration

Once the project structure is materialized in `/tmp/gxpc`, the host checks for the presence of the `node_modules` directory [main.go:215](). If missing, `gxpc` temporarily changes its working directory to the staging path and executes `npm install` via `os/exec` [main.go:217-223]():

```go
if _, err = os.Stat(filepath.Join(tempDir, "node_modules")); os.IsNotExist(err) {
    pwd, _ := os.Getwd()
    os.Chdir(tempDir)
    command := exec.Command("npm", "install")
    if err := command.Err; err != nil { // or command.Run()
        logger.Errorf("Error installing modules: %v", err)
    }
    os.Chdir(pwd)
}
```

This step ensures that bridge dependencies such as `frida-objc-bridge` (defined in `package.json` [package.json:11-13]()) are fully resolved locally before the compiler attempts to resolve imports within `script.ts`.

Sources: `main.go:215-224`, `package.json:1-14`

---

## Compilation with Frida Compiler

With dependencies prepared, `gxpc` invokes the Frida compilation subsystem (`frida.Compiler`) to bundle `script.ts` into a standalone JavaScript execution unit [main.go:230-249]().

```mermaid
graph TD
  subgraph "Natural Language Space: Compilation Pipeline"
    J["Compiler Initialization"] -->|frida.NewCompiler| K["Configure Options"]
    K -->|SetProjectRoot| L["Build script.ts"]
    L -->|Terser Compression| M["Generated Bundle"]
  end

  subgraph "Code Entity Space: Implementation"
    J --> N["frida.NewCompiler() [main.go:231]"]
    K --> O["frida.NewCompilerOptions() [main.go:241]"]
    O --> P["buildOptions.SetProjectRoot(tempDir) [main.go:242]"]
    O --> Q["buildOptions.SetJSCompression(frida.JSCompressionTerser) [main.go:243]"]
    O --> R["buildOptions.SetSourceMaps(frida.SourceMapsOmitted) [main.go:244]"]
    L --> S["comp.Build(script.ts, buildOptions) [main.go:246]"]
  end
```

### Compiler Callbacks and Options
- **Project Root**: Set to `tempDir` so relative module imports resolve correctly against `node_modules` [main.go:242]().
- **JS Compression**: Enforces `frida.JSCompressionTerser` to reduce agent footprint [main.go:243]().
- **Source Maps**: Configured to `frida.SourceMapsOmitted` [main.go:244]().
- **Diagnostics Event**: Bound via `comp.On("diagnostics", ...)` to log compilation warnings or errors directly through the host's logging facility [main.go:237-239]().
- **Finished Event**: Bound via `comp.On("finished", ...)` to log completion notices [main.go:233-235]().

Sources: `main.go:230-255`

---

## Caching Mechanism (`_agent.js`)

To prevent recurring compilation delays on subsequent invocations, `gxpc` uses disk-based caching inside the staging directory via `agentFilename` (`_agent.js`) [main.go:20-22, 226-262]().

```mermaid
graph TD
  subgraph "Natural Language Space: Caching State Machine"
    T["Check Agent Path existence"] -->|Exists| U["Read Cached _agent.js"]
    T -->|Missing| V["Compile script.ts via Compiler"]
    V --> W["Write Bundle to _agent.js"]
  end

  subgraph "Code Entity Space: Methods"
    T --> X["os.Stat(agentPath) [main.go:230]"]
    U --> Y["os.ReadFile(agentPath) [main.go:257]"]
    V --> Z["comp.Build(...) [main.go:246]"]
    W --> AA["os.WriteFile(agentPath, ...) [main.go:251]"]
  end
```

If `_agent.js` is found at `agentPath`, it bypasses `frida.Compiler` entirely, reading the compiled bytecode directly into `scriptBody` [main.go:256-262](). Otherwise, the compiler generates the bundle, writes it to `agentPath`, and populates `scriptBody` for immediate session injection [main.go:246-255]().

Sources: `main.go:20-22, 226-262`

---

# Page: Message Handling, Filtering and Output Formatting

# Message Handling, Filtering and Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [object.go](object.go)

</details>



## Purpose and Scope

This page details the message handling, filtering, and output formatting pipeline of `gxpc`. It covers how messages streamed from the Frida agent (injected via `script.ts`) are caught by the Go host application via `script.On("message")`, filtered through regex-based connection and process ID (PID) whitelists/blacklists, recursively formatted using reflection (`reflect.Value`), and ultimately routed to standard output, script-specific loggers, and persistent file sinks.

Sources: `main.go:1-285`, `object.go:1-152`

---

## Frida Script Message Dispatch Loop (`script.On("message")`)

Once the Frida script is compiled and loaded into the target process session [main.go:264-267](), the Go host listens for asynchronous JSON messages emitted by the agent using the `script.On("message", ...)` event listener. 

```
+-------------------------------------------------------------------------+
|                  Natural Language Space: Message Dispatch               |
|                                                                         |
|  Frida Agent (script.ts) ===[JSON payload]===> script.On("message")     |
|                                                      |                  |
|                                              Unmarshal JSON             |
|                                                      |                  |
|                                                      v                  |
|                                               PrintData(...)            |
+-------------------------------------------------------------------------+
```

### Data Flow and Dispatch Architecture

1. **Agent Emission**: The injected TypeScript agent intercepts XPC messages, parses dictionary structures, and calls `send({ name: ..., connName: ..., dictionary: ... })`.
2. **Host Interception**: The Go host captures the raw payload stream through the Frida Go binding callback registered on the `frida.Script` instance.
3. **Payload Parsing**: The raw message payload is unmarshaled into structured Go maps or `any` types before being dispatched to `PrintData` [object.go:19-100]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["script.On(\"message\")"] --> B["json.Unmarshal"]
        B --> C["PrintData(value any, ...)"]
        C --> D["connInList / pidInList"]
        D --> E["printData(reflect.Value, ...)"]
        E --> F["logger.writeToFileScript()"]
    end
```
*Figure 1: Message dispatch and formatting pipeline bridging host callback entry points.*

Sources: `main.go:264-267`, `object.go:19-100`

---

## Data Filtering Subsystem (Whitelist / Blacklist Regex)

Before any formatting or logging occurs, `PrintData` evaluates whether an incoming XPC message should be processed or silently discarded based on user-supplied regular expression filters (`-w`/`--whitelist`, `-b`/`--blacklist`, `-W`/`--whitelistp`, `-P`/`--blacklistp`).

### Filtering Logic

The filtering mechanism inspects either the connection name (`connName`) or the process ID (`pid`).

```
+-------------------------------------------------------------------------+
|                Natural Language Space: Regex Filtering                  |
|                                                                         |
|  Incoming Message ---> Has Connection Filters?                          |
|                             |-- Yes ---> Matches Whitelist?             |
|                             |               |-- No  ---> DROP           |
|                             |               |-- Yes ---> Check Blacklist|
|                             |                             |-- Match -> DROP|
|                             |-- No  ---> Has PID Filters?               |
|                                              |-- Yes ---> Check PID List|
+-------------------------------------------------------------------------+
```

### Key Filtering Functions

| Function Name | Location | Role |
| :--- | :--- | :--- |
| `connInList` | `object.go:134-141` | Iterates over a slice of compiled regular expressions (`[]*regexp.Regexp`) and matches against the XPC connection name string. |
| `pidInList` | `object.go:143-151` | Formats a float64 PID as a string and evaluates it against compiled process filter regular expressions. |
| `PrintData` | `object.go:19-60` | Coordinates filter evaluation, enforcing whitelist precedence over blacklist rules. |

```mermaid
graph TD
    subgraph "Code Entity Space"
        G["PrintData"] --> H{"len(whitelist) > 0 || len(blacklist) > 0"}
        H -- Yes --> I{"connInList(name, whitelist)"}
        I -- False --> J["Return / Drop"]
        I -- True --> K{"connInList(name, blacklist)"}
        K -- True --> J
        K -- False --> L["Proceed to Format"]
        H -- No --> M{"pid > 0"}
        M -- Yes --> N{"pidInList(pid, whitelistp)"}
        N -- False --> J
        N -- True --> O{"pidInList(pid, blacklistp)"}
        O -- True --> J
        O -- False --> L
    end
```
*Figure 2: Whitelist and blacklist filtering decision tree.*

Sources: `object.go:19-60`, `object.go:134-151`

---

## Reflection-Based Output Formatting (`PrintData` & `printData`)

Once an XPC message passes the filtering checks, `PrintData` assigns an incremented message sequence number using a thread-safe counter (`ctr`) [object.go:12-17] and delegates dictionary formatting to the recursive `printData` function [object.go:102-132] using Go's `reflect` package.

### Reflection Formatting Rules

The `printData` function handles various Go types dynamically:
- **Maps**: Recursively iterates through map keys, sorting or iterating keys and indenting child properties.
- **Arrays and Slices**: Formats elements with indexed keys (`0`, `1`, etc.) enclosed in bracket blocks (`[]`).
- **Scalars/Primitives**: Appends key-value pairs (`key => value`) or standalone values to the message buffer.

```go
// Example conceptual reflection dispatch inside printData
func printData(v reflect.Value, key, indent string, message *string) {
    // Unwraps pointers and interfaces
    if v.Kind() == reflect.Interface || v.Kind() == reflect.Pointer {
        v = v.Elem()
    }
    // Switch on reflection kind...
}
```

```mermaid
graph TD
    subgraph "Code Entity Space"
        P["PrintData"] --> Q["reflect.ValueOf(value)"]
        Q --> R["Extract connName, name, pid, dictionary"]
        R --> S["printData(reflect.Value, key, indent, message)"]
        S --> T{"v.Kind()"}
        T -- reflect.Map --> U["Iterate MapKeys() & Recurse"]
        T -- reflect.Slice/Array --> V["Iterate Index() & Recurse"]
        T -- Default --> W["Format scalar key => value"]
    end
```
*Figure 3: Reflection traversal flow in `printData`.*

Sources: `object.go:12-132`

---

## jlutil Decoding and Binary Property Lists

XPC messages frequently embed binary property lists (`bplist`), dictionaries, or serialized payload buffers. The agent extracts these objects, and the Go host processes them. While `gxpc` relies primarily on standard reflection formatting for structured dictionaries, binary plist decoding interoperability (such as `bplist15`, `bplist16`, `bplist17`, and `NSXPCDecoder`) is handled in tandem with external decoders and system tools like `jlutil` as referenced in the architecture.

Sources: `object.go:19-132`

---

## Output Sinks and File Persistence

Formatted XPC messages are multiplexed across multiple output sinks simultaneously:

1. **Standard Output (`fmt.Println`)**: Printed with horizontal separator dividers (`=`) for readability on the terminal [object.go:96]().
2. **Script Logger (`logger.Scriptf`)**: Emitted via the custom logging subsystem [object.go:89-95]().
3. **File Persistence (`logger.writeToFileScript`)**: Appended to log files when file output flags are active [object.go:98]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        X["PrintData builder string"] --> Y1["fmt.Println"]
        X --> Y2["logger.Scriptf"]
        X --> Y3["logger.writeToFileScript"]
    end
```
*Figure 4: Multiplexed output sinks for formatted messages.*

Sources: `object.go:79-100`

---

# Page: Logging Subsystem

# Logging Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.go](logger.go)

</details>



The purpose of the logging subsystem is to provide structured, severity-based console and file logging for `gxpc`, featuring colorized output using the `github.com/fatih/color` package and optional log file persistence via `SetOutput` and `writeToFile` routines [logger.go:1-94]().

## 1. Logger Structure and Severity Levels

The core logging component is managed through the `Logger` type, which wraps standard library `log.Logger` instances and an optional output file handle `f` [logger.go:20-27]().

Five severity levels and categories are supported:
- **Info**: General operational messages prefixed with a green lightning symbol (`⚡`) [logger.go:13,31,55]().
- **Warn**: Warning messages prefixed with a yellow warning symbol (`⚠`) [logger.go:14,32,60]().
- **Error**: Error messages written to `os.Stderr` and prefixed with a red exclamation symbol (`❗️`) [logger.go:15,33,65]().
- **Fatal**: Critical errors that trigger `os.Exit(1)` after writing, prefixed with a high-intensity red stop symbol (`⛔️`) [logger.go:16,34,70-74]().
- **Script**: Agent/script output messages prefixed with a magenta checkmark symbol (`✅`) without standard timestamps [logger.go:17,35,76-78]().

```mermaid
graph TD
    A["Client Code"] -->|Infof/Warnf/Errorf/Fatalf/Scriptf| B["Logger Struct"]
    B --> C["infoLogger -> os.Stdout"]
    B --> D["warnLogger -> os.Stdout"]
    B --> E["errorLogger -> os.Stderr"]
    B --> F["fatalLogger -> os.Stderr"]
    B --> G["scriptLogger -> os.Stdout"]
    B -->|writeToFile| H["*os.File (Optional)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [logger.go:20-78]()*, *Sources: [logger.go:80-87]()*

## 2. Initialization and File Persistence

New logger instances are instantiated via `NewLogger()`, which maps each severity level to its corresponding output stream (`os.Stdout` or `os.Stderr`) and color configuration [logger.go:29-37]().

File persistence is enabled dynamically using `SetOutput(output string)`, which opens or creates a log file with append permissions (`os.O_RDWR|os.O_CREATE|os.O_APPEND`) and mode `os.ModePerm` [logger.go:39-46](). When an output file is configured, `writeToFile` formats entries with an RFC3339 timestamp, severity label, formatted message, and a separator line, appending them to the log file [logger.go:80-87](). 

Resources can be cleaned up using the `Close()` method, which safely closes the file handle if one was initialized [logger.go:48-53]().

```mermaid
classDiagram
    class Logger {
        -log.Logger infoLogger
        -log.Logger warnLogger
        -log.Logger errorLogger
        -log.Logger fatalLogger
        -log.Logger scriptLogger
        -os.File f
        +NewLogger() *Logger
        +SetOutput(string output) error
        +Close() error
        +Infof(string format, ...any args)
        +Warnf(string format, ...any args)
        +Errorf(string format, ...any args)
        +Fatalf(string format, ...any args)
        +Scriptf(string format, ...any args)
        -writeToFile(string level, string format, ...any args)
        -writeToFileScript(string body)
    }
```
*Sources: [logger.go:20-94]()*

## 3. Key Functions Reference

The following table summarizes the methods provided by the `Logger` type:

| Method Name | Parameters | Behavior | Sources |
| :--- | :--- | :--- | :--- |
| `NewLogger` | None | Returns a newly allocated `*Logger` with configured streams and colors. | [logger.go:29-37]() |
| `SetOutput` | `output string` | Opens/creates a file at path `output` for append operations and assigns it to `l.f`. | [logger.go:39-46]() |
| `Close` | None | Closes the underlying file descriptor `l.f` if present. | [logger.go:48-53]() |
| `Infof` | `format string, args ...any` | Logs an info message to `os.Stdout` and mirrors to file. | [logger.go:55-58]() |
| `Warnf` | `format string, args ...any` | Logs a warning message to `os.Stdout` and mirrors to file. | [logger.go:60-63]() |
| `Errorf` | `format string, args ...any` | Logs an error message to `os.Stderr` and mirrors to file. | [logger.go:65-68]() |
| `Fatalf` | `format string, args ...any` | Logs a fatal error, mirrors to file, and calls `os.Exit(1)`. | [logger.go:70-74]() |
| `Scriptf` | `format string, args ...any` | Logs script output to `os.Stdout` without timestamp formatting. | [logger.go:76-78]() |
| `writeToFile` | `level, format string, args ...any` | Internal helper to write structured logs with RFC3339 timestamps to `l.f`. | [logger.go:80-87]() |

*Sources: [logger.go:29-87]()*

---

# Page: Offsets Configuration Store

# Offsets Configuration Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [offsets.go](offsets.go)

</details>



## Purpose and Scope
This section details the configuration store subsystem responsible for managing OS-specific binary offsets for `libxpc.dylib` internals. These offsets, such as `__CFBinaryPlistCreate15` and `_xpc_connection_call_event_handler`, vary across macOS versions and builds. The configuration is serialized into a JSON format typically stored at `~/gxpc.conf` [main.go:55-58](). The subsystem is defined entirely within `offsets.go` and provides data structures and persistence logic to append or initialize build-specific memory offsets.

Sources: `offsets.go:1-87](), [main.go:55-58]()`

---

## Configuration Schema Definition
The configuration schema is structured hierarchically to support multiple operating systems, each containing multiple build versions mapped to specific function offsets.

The following data structures define the JSON schema:
- `OffsetsData`: The root container holding a slice of `Offset` elements [offsets.go:19-21]().
- `Offset`: Represents a target operating system/machine identifier and its associated builds [offsets.go:14-17]().
- `BuildData`: Contains the hexadecimal string offsets for `PlistCreate` and `CallHandler` [offsets.go:9-12]().
- `NewOffset`: Represents an incoming runtime-resolved offset payload used for updates [offsets.go:23-28]().

```go
type BuildData struct {
	PlistCreate string `json:"PlistCreate"`
	CallHandler string `json:"CallHandler"`
}

type Offset struct {
	OS     string                 `json:"os"`
	Builds []map[string]BuildData `json:"builds"`
}

type OffsetsData struct {
	Offsets []Offset `json:"offsets"`
}

type NewOffset struct {
	Machine     string `json:"machine"`
	Version     string `json:"version"`
	CallEvent   string `json:"callEvent"`
	PlistCreate string `json:"plistCreate"`
}
```

Title: JSON Schema Hierarchical Relationship
```mermaid
graph TD
  subgraph "Code Entity Space"
    OD[OffsetsData] -->|contains slice| O[Offset]
    O -->|properties| OS["os (string)"]
    O -->|contains slice| BMap["builds ([]map[string]BuildData)"]
    BMap -->|key is version string| BD[BuildData]
    BD -->|properties| PC["PlistCreate (string)"]
    BD -->|properties| CH["CallHandler (string)"]
    
    NO[NewOffset] -->|inputs| UCF[updateConfig]
    UCF -->|modifies| OD
  end
```

Sources: `offsets.go:9-28()`

---

## Persistence Logic and Data Flow
The persistence operations are centralized in `updateConfig(configPath string, off *NewOffset) error` [offsets.go:30-86](). This function handles two distinct execution paths depending on whether the configuration file already exists on disk:

1. **File Creation Path**: If `os.Stat(configPath)` indicates the file does not exist, a new file is created via `os.Create(configPath)`, a fresh `OffsetsData` struct is initialized with the new offset data, indented JSON is encoded using `json.NewEncoder`, and it is written to disk [offsets.go:32-55]().
2. **File Update Path**: If the configuration file exists, it is opened with read/write permissions (`os.OpenFile`), decoded into an `OffsetsData` instance, appended with a new `Offset` entry containing the new build mapping, truncated, rewound via `io.SeekStart`, and re-encoded [offsets.go:56-85]().

Title: "Persistence Data Flow in updateConfig"
```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant UC as "updateConfig(configPath, off)"
    participant FS as "os.Stat / os.OpenFile"
    participant Disk as "gxpc.conf (Disk)"

    Caller->>UC: "Invoke updateConfig"
    UC->>FS: "os.Stat(configPath)"
    alt File Does Not Exist
        FS--->UC: "IsNotExist error"
        UC->>Disk: "os.Create(configPath)"
        UC->>Disk: "json.NewEncoder(f).Encode(OffsetsData)"
    else File Exists
        FS--->UC: "File descriptor"
        UC->>Disk: "os.OpenFile(configPath, os.O_RDWR)"
        Disk--->UC: "Read file contents"
        UC->>UC: "json.NewDecoder(f).Decode(&configData)"
        UC->>UC: "Append new Offset to configData.Offsets"
        UC->>Disk: "f.Truncate(0) & f.Seek(0)"
        UC->>Disk: "json.NewEncoder(f).Encode(configData)"
    end
    UC--->Caller: "Return error status"
```

Sources: `offsets.go:30-86()`

---

# Page: Frida Agent (script.ts)

# Frida Agent (`script.ts`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script.ts](script.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the Frida-based JavaScript/TypeScript agent (`script.ts`) injected into target macOS processes by the `gxpc` host. The agent is responsible for intercepting `libxpc.dylib` exports, extracting complex XPC message types, decoding binary property lists (including custom variants like `bplist15`), and streaming structured payloads back to the Go host application.

As a parent page, this document outlines the core architecture of the Frida agent and delegates deep technical specifics to its child pages:
- For intercepting exports and tracing event handlers, see [XPC Hooks and CModule Trampolines](#3.1).
- For recursive XPC object parsing and binary plist decoding, see [XPC Object Parsing and bplist Decoding](#3.2).
- For host-supplied offsets and dynamic resolution, see [RPC setup() and Symbol Offset Resolution](#3.3).

---

## Architecture Overview

The Frida agent initializes by resolving `libxpc.dylib` [script.ts:3-4]() and binding to key Objective-C runtime classes such as `NSXPCDecoder` and `NSPropertyListSerialization` [script.ts:7-11](). It maps native XPC type symbols (`_xpc_type_dictionary`, `_xpc_type_array`, etc.) [script.ts:56-82]() to identify data structures dynamically at runtime.

```mermaid
graph TD
  sub:Host["Go Host Application"] -->|RPC setup()| ag:Init["script.ts Initialization"]
  ag:Init --> lib:XPC["libxpc.dylib Exports"]
  lib:XPC --> hooks["XPC Connection Hooks"]
  hooks --> parser["XPC Object & bplist Parser"]
  parser -->|send()| sub:Host
  
  classDef default font-family:monospace;
```
*Figure 1: High-level data flow between the Go host and the injected agent.*

**Sources:** `script.ts:1-147`

---

## 3.1. XPC Hooks and CModule Trampolines

The agent intercepts core messaging routines exported by `libxpc.dylib`, including `xpc_connection_send_message`, `xpc_connection_send_message_with_reply`, `xpc_connection_send_message_with_reply_sync`, and `xpc_connection_set_event_handler` [script.ts:14-19](). To capture arguments efficiently and trace message flow across asynchronous boundaries, it leverages Frida interceptors and custom CModule trampolines.

For details on the intercepted functions, argument extraction, the `ps()` callback, and event handler tracing, see [XPC Hooks and CModule Trampolines](#3.1).

```mermaid
graph TD
  sub:Export["libxpc.dylib Export"] -->|Intercept| hook["Frida Interceptor.attach"]
  hook --> tr["CModule / Native Trampoline"]
  tr --> ext["Argument Extraction"]
  ext --> cb["ps() Callback"]
  
  classDef default font-family:monospace;
```
*Figure 2: Interception pipeline for XPC exports.*

**Sources:** `script.ts:14-20`

---

## 3.2. XPC Object Parsing and bplist Decoding

When an `xpc_object_t` is intercepted, the agent determines its underlying type using `xpc_get_type()` and compares it against global type references like `xpc_type_dictionary` and `xpc_type_array` [script.ts:35-82](). It recursively traverses complex containers via helper functions such as `xpc_dictionary_get_value()` and `xpc_array_get_value()` [script.ts:36-48](). Special binary plist formats (`bplist15`, `bplist16`, `bplist17`) are decoded using CoreFoundation helpers and Objective-C runtime bridges like `NSXPCDecoder`.

For details on type detection, recursive extraction, dictionary key scraping, and `jlutil` round-trips, see [XPC Object Parsing and bplist Decoding](#3.2).

```mermaid
graph TD
  obj["xpc_object_t"] -->|xpc_get_type| typeCheck["getValueTypeName()"]
  typeCheck -->|dictionary| dict["xpc_dictionary_get_value"]
  typeCheck -->|array| arr["xpc_array_get_value"]
  typeCheck -->|data| bplist["CFBinaryPlistCreate15 / NSXPCDecoder"]
  dict --> parse["Recursive extract()"]
  arr --> parse
  
  classDef default font-family:monospace;
```
*Figure 3: Recursive parsing tree for XPC objects.*

**Sources:** `script.ts:33-83`, `script.ts:104-147`

---

## 3.3. RPC setup() and Symbol Offset Resolution

Because macOS system library offsets can vary across operating system versions and builds, the Go host exposes an RPC configuration mechanism. Upon injection, the host calls the agent's setup routine to supply exact virtual memory offsets for internal functions such as `__CFBinaryPlistCreate15` and `_xpc_connection_call_event_handler`. If offsets are missing or dynamic discovery fails, the agent falls back to runtime symbol resolution.

For details on how host-supplied offsets configure function pointers and handle dynamic fallbacks, see [RPC setup() and Symbol Offset Resolution](#3.3).

```mermaid
graph TD
  host["Go Host"] -->|RPC setup()| agentSetup["script.ts RPC Handler"]
  agentSetup -->|Configure Offset| cfp["__CFBinaryPlistCreate15"]
  agentSetup -->|Configure Offset| ehp["_xpc_connection_call_event_handler"]
  cfp --> fallback["Dynamic Fallback Resolution"]
  ehp --> fallback
  
  classDef default font-family:monospace;
```
*Figure 4: Symbol offset resolution and RPC configuration flow.*

**Sources:** `script.ts:27-31`

---

# Page: XPC Hooks and CModule Trampolines

# XPC Hooks and CModule Trampolines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script.ts](script.ts)

</details>



## Purpose and Scope
This section details the Frida agent implementation for intercepting inter-process communication (IPC) via `libxpc.dylib` on macOS [script.ts:3-19](). It covers the targeted library exports, argument extraction mechanisms, event handler interception routines, and connection/process tracking logic utilized by `gxpc`.

Sources: [script.ts:1-19]()

---

## Intercepted `libxpc.dylib` Exports
The Frida agent maps `libxpc.dylib` at runtime via `Process.getModuleByName()` [script.ts:3-4]() and hooks core messaging and connection creation routines using Frida's `Interceptor`. 

The primary exports targeted for interception are:
- `xpc_connection_send_notification` [script.ts:14]()
- `xpc_connection_send_message` [script.ts:15]()
- `xpc_connection_send_message_with_reply` [script.ts:16]()
- `xpc_connection_send_message_with_reply_sync` [script.ts:17]()
- `xpc_connection_create_mach_service` [script.ts:18]()
- `xpc_connection_set_event_handler` [script.ts:19]()

### Export Interception Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["XPCNotification"]
        B["SendMessage"]
        C["SynchronousReply"]
        D["EventHandlerSetup"]
    end

    subgraph "CodeEntitySpace"
        E["xpc_connection_send_notification"]
        F["xpc_connection_send_message"]
        G["xpc_connection_send_message_with_reply_sync"]
        H["xpc_connection_set_event_handler"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [script.ts:3-19]()

---

## CModule Argument Extraction and Interceptors
To extract arguments efficiently without performance degradation from high-frequency JS/Native boundary crossings, the agent uses helper functions built around Frida's `NativeFunction` and `NativePointer` [script.ts:84-92](). 

Type checking for `xpc_object_t` instances is performed by comparing against exported type global pointers (`_xpc_type_dictionary`, `_xpc_type_string`, `_xpc_type_uint64`, etc.) [script.ts:56-82]().

### Core Helper Function Reference

| Function Name | Return Type | Arguments | Source Reference | Role |
| :--- | :--- | :--- | :--- | :--- |
| `getFunc` | `NativeFunction` | `(name, ret_type, args)` | [script.ts:85-87]() | Dynamically resolves global exports into native bindings |
| `getPtr` | `NativePointer` | `(name)` | [script.ts:90-92]() | Resolves global export symbols to raw memory pointers |
| `getValueTypeName` | `string` | `(val: NativePointer)` | [script.ts:105-147]() | Maps `xpc_object_t` pointers to type descriptor strings |

Sources: [script.ts:56-147]()

---

## Event Handler Tracing and Trampolines
Asynchronous messages received over an `xpc_connection_t` are processed through user-defined event handlers registered via `xpc_connection_set_event_handler` [script.ts:19]() and executed internally via `_xpc_connection_call_event_handler` [script.ts:28]().

The agent intercepts the event handler registration to capture the underlying callback function pointers and wrap them with tracing trampolines.

### Event Handler Interception Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Registration["RegisterEventHandler"]
        Invocation["TriggerCallback"]
    end

    subgraph "CodeEntitySpace"
        EH["xpc_connection_set_event_handler"]
        CEH["_xpc_connection_call_event_handler"]
        Getter["xpc_connection_get_name"]
    end

    Registration --> EH
    EH -->|"Captures Handler Function Pointer"| CEH
    CEH --> Invocation
    Invocation --> Getter
```
Sources: [script.ts:19-38]()

---

## Process Information and Connection Identification
To enrich captured XPC payloads with contextual metadata, the agent queries connection names and process identifiers. It makes use of `xpc_connection_get_name` [script.ts:34](), `xpc_connection_get_pid` [script.ts:54](), and global helper utilities like `sysctlbyname` [script.ts:21-22]() and `proc_name` [script.ts:24-25]() to translate process IDs into human-readable executable names.

Sources: [script.ts:21-55]()

---

# Page: XPC Object Parsing and bplist Decoding

# XPC Object Parsing and bplist Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [object.go](object.go)
- [script.ts](script.ts)

</details>



## Purpose and Scope
This page details the implementation of XPC object type detection, recursive extraction, dictionary key scraping, binary property list (bplist 15/16/17) handling, `NSXPCDecoder` integration, and round-trip formatting across the Frida agent (`script.ts`) and Go host application (`object.go`).

---

## 1. XPC Type Detection and Primitive Extraction

The Frida agent identifies the data type of any `xpc_object_t` pointer by querying its runtime type descriptor using `xpc_get_type` and comparing it against exported libxpc type global pointers (such as `_xpc_type_dictionary`, `_xpc_type_array`, `_xpc_type_string`, etc.) [script.ts:35-82](). 

The helper function `getValueTypeName` maps these type pointers to string representations [script.ts:105-147](). Once the type is identified, specific native accessor functions extract the primitive values:
- Strings: `xpc_string_get_string_ptr` [script.ts:37]()
- Unsigned 64-bit integers: `xpc_uint64_get_value` [script.ts:40]()
- Signed 64-bit integers: `xpc_int64_get_value` [script.ts:41]()
- Doubles: `xpc_double_get_value` [script.ts:42]()
- Booleans: `xpc_bool_get_value` [script.ts:43]()
- UUIDs: `xpc_uuid_get_bytes` [script.ts:44]()
- Dates: `xpc_date_get_value` [script.ts:52]()
- Data buffers: `xpc_data_get_length` and `xpc_data_get_bytes` [script.ts:49-50]()

```mermaid
graph TD
    A["xpc_object_t"] --> B["xpc_get_type"]
    B --> C{getValueTypeName}
    C -->|_xpc_type_string| D["xpc_string_get_string_ptr"]
    C -->|_xpc_type_uint64| E["xpc_uint64_get_value"]
    C -->|_xpc_type_dictionary| F["xpc_dictionary_get_value"]
    C -->|_xpc_type_array| G["xpc_array_get_value"]
    C -->|_xpc_type_data| H["xpc_data_get_bytes"]
```
*Figure 1: XPC Type Resolution and Primitive Extraction Flow*

Sources: `[script.ts:34-82]()`, `[script.ts:105-147]()`

---

## 2. Recursive `extract()` and Dictionary Key Scraping

Complex XPC structures—specifically dictionaries and arrays—require recursive traversal to fully deserialize nested objects before sending them over the Frida RPC channel to the Go host. 

- **Dictionary Key Scraping:** Dictionaries are iterated to extract key-value pairs via `xpc_dictionary_get_value` [script.ts:36]().
- **Array Traversal:** Arrays are queried for their count via `xpc_array_get_count` [script.ts:46]() and iterated using `xpc_array_get_value` [script.ts:47]().
- **Go-side Representation:** On the Go host, `PrintData` and `printData` receive the serialized structure as reflection values (`reflect.Value`), recursively formatting maps, slices, and primitive types into hierarchical indented strings [object.go:19-132]().

```mermaid
graph TD
    A["script.ts:extract"] -->|Dictionary| B["xpc_dictionary_get_value"]
    A -->|Array| C["xpc_array_get_value"]
    B --> D["RPC Message Payload"]
    C --> D
    D --> E["object.go:PrintData"]
    E --> F["object.go:printData"]
    F --> G["Formatted Output String"]
```
*Figure 2: Recursive Extraction and Host Formatting Pipeline*

Sources: `[script.ts:34-54]()`, `[object.go:19-132]()`

---

## 3. Binary Property List (bplist) Variants (15 / 16 / 17) & NSXPCDecoder

macOS XPC messages frequently embed binary property lists (bplists) and object graphs serialized via Foundation frameworks. The agent leverages Objective-C runtime bridges via `frida-objc-bridge` to invoke system decoders:

- **Objective-C Classes:** `NSData`, `NSPropertyListSerialization`, and `NSXPCDecoder` are imported directly from `ObjC.classes` [script.ts:7-11]().
- **bplist15/16/17 Handling:** Specialized internal functions like `__CFBinaryPlistCreate15` / `CFBinaryPlistCreate15` are dynamically resolved and hooked to decode modern binary plist variants [script.ts:27-29]().
- **NSXPCDecoder:** Used for decoding keyed archiving and custom object graphs transmitted across XPC boundaries.

Sources: `[script.ts:1-31]()`

---

## 4. `jlutil` Integration and Round-Trip

To handle serialized payloads and present them cleanly to the user, `gxpc` supports round-trip decoding workflows. 

The Go host processes incoming messages through `PrintData`, applying optional regular expression filters (`whitelist`, `blacklist`, `whitelistp`, `blacklistp`) against connection names and process IDs before persisting or displaying the decoded structure [object.go:19-100]().

```mermaid
graph TD
    A["Raw XPC Message"] --> B["Frida Agent Parsing"]
    B --> C["JSON / RPC Transport"]
    C --> D["object.go:PrintData"]
    D --> E{Regex Whitelist/Blacklist Filter}
    E -->|Pass| F["object.go:printData Formatting"]
    E -->|Fail| G["Discard Message"]
    F --> H["Terminal & File Output"]
```
*Figure 3: Message Filtering and Round-Trip Dispatch*

Sources: `[object.go:19-100]()`

---

# Page: RPC setup() and Symbol Offset Resolution

# RPC setup() and Symbol Offset Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offsets.go](offsets.go)
- [script.ts](script.ts)

</details>



## Purpose and Scope

This page details the mechanism by which `gxpc` resolves non-exported internal symbols within macOS system libraries—specifically `__CFBinaryPlistCreate15` and `_xpc_connection_call_event_handler`—during agent initialization. It covers the Go host configuration schema (`offsets.go`), the Frida agent's RPC interface (`script.ts`), and the fallback heuristics used when host-supplied offsets are absent or invalid.

---

## 1. Go Host Offset Configuration (`offsets.go`)

The Go host maintains a configuration file (typically `gxpc.conf`) that maps operating system versions and build numbers to specific memory offsets or symbol addresses for internal functions like `PlistCreate` and `CallHandler`. 

### Data Structures

The configuration schema is defined using several Go structs:
- `BuildData`: Stores the string representations of the `PlistCreate` and `CallHandler` offsets for a specific OS build [offsets.go:9-12]().
- `Offset`: Associates an operating system or architecture name (`os`) with a slice of build-to-offset maps [offsets.go:14-17]().
- `OffsetsData`: Represents the root container for the array of `Offset` configurations [offsets.go:19-21]().
- `NewOffset`: Captures runtime offset submissions containing `machine`, `version`, `callEvent`, and `plistCreate` [offsets.go:23-28]().

```go
type BuildData struct {
	PlistCreate string `json:"PlistCreate"`
	CallHandler string `json:"CallHandler"`
}

type Offset struct {
	OS     string                 `json:"os"`
	Builds []map[string]BuildData `json:"builds"`
}

type OffsetsData struct {
	Offsets []Offset `json:"offsets"`
}
```

### Configuration Persistence (`updateConfig`)

The `updateConfig` function manages the creation and updating of the configuration JSON file [offsets.go:30-86](). If the configuration file does not exist at `configPath`, it initializes a new JSON structure containing the provided `NewOffset` values [offsets.go:32-55]() and writes it out with indentation [offsets.go:53-54](). If the file already exists, it decodes the existing `OffsetsData`, appends the new build entry, truncates the file, and rewrites the updated JSON database [offsets.go:56-85]().

```go
func updateConfig(configPath string, off *NewOffset) error {
	if _, err := os.Stat(configPath); os.IsNotExist(err) {
		f, err := os.Create(configPath)
        // ... file creation and JSON encoding ...
	} else {
        // ... file reading, appending, and encoding ...
    }
}
```

Sources: `offsets.go:9-86`

---

## 2. Frida Agent Symbol Binding (`script.ts`)

In the Frida agent, `libxpc.dylib` is loaded via `Process.getModuleByName()` using its absolute path `/usr/lib/system/libxpc.dylib` [script.ts:3-4](). 

### Internal Symbol Variables

The agent declares unexported pointer references for binary plist creation and event handling callbacks [script.ts:27-30]():
- `__CFBinaryPlistCreate15`: A `NativePointer` holding the resolved address for binary property list creation.
- `_xpc_connection_call_event_handler`: A `NativePointer` holding the address for XPC connection event dispatching.
- `CFBinaryPlistCreate15`: A `NativeFunction` wrapper around `__CFBinaryPlistCreate15`.
- `xpc_connection_call_event_handler`: A `NativeFunction` wrapper around `_xpc_connection_call_event_handler`.

```typescript
let __CFBinaryPlistCreate15: NativePointer;
let _xpc_connection_call_event_handler: NativePointer;
let CFBinaryPlistCreate15: NativeFunction<any, any>;
let xpc_connection_call_event_handler: NativeFunction<any, any>;
```

### Helper Functions

Helper functions `getFunc()` and `getPtr()` wrap Frida's `Module.getGlobalExportByName()` to resolve exported functions and global pointers cleanly [script.ts:85-92]():

```typescript
function getFunc(name: any, ret_type: any, args: any) {
    return new NativeFunction(Module.getGlobalExportByName(name), ret_type, args);
}

function getPtr(name: string) {
    return new NativePointer(Module.getGlobalExportByName(name));
}
```

Sources: `script.ts:3-30`, `script.ts:85-92`

---

## 3. RPC Setup and Resolution Architecture

The setup process bridges host-configured offsets with the running process's memory space. When the Frida agent initializes, it expects either explicit offset configuration via RPC or relies on dynamic pattern-scanning / export-lookup fallbacks.

```mermaid
graph TD
    subgraph "Go Host"
        A["offsets.go:updateConfig()"] -->|Supplies JSON Offsets| B["gxpc CLI Host"]
    end
    subgraph "Frida Agent"
        B -->|RPC setup() call| C["script.ts Initialization"]
        C -->|Load Module| D["Process.getModuleByName()"]
        D -->|Resolve Exports| E["Module.getGlobalExportByName()"]
        E -->|Fallback / Configured| F["__CFBinaryPlistCreate15"]
        E -->|Fallback / Configured| G["_xpc_connection_call_event_handler"]
    end
```
Sources: `offsets.go:30-86`, `script.ts:3-30`

### Resolution Flow and Data Flow

```mermaid
sequenceDiagram
    participant Host as Go Host
    participant Agent as Frida Agent (script.ts)
    participant LibXPC as libxpc.dylib / System

    Host->>Agent: rpc.setup(offsets)
    Agent->>LibXPC: Process.getModuleByName("/usr/lib/system/libxpc.dylib")
    alt Host Offsets Provided
        Agent->>Agent: Apply static offsets to module base
    else Dynamic Fallback
        Agent->>LibXPC: Module.getGlobalExportByName() / Scan
    end
    Agent->>Agent: Instantiate NativeFunction for PlistCreate15 & CallHandler
    Agent-->>Host: Ready acknowledgment
```
Sources: `offsets.go:9-86`, `script.ts:3-30`

---

# Page: Build, Release and Repository Infrastructure

# Build, Release and Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yaml](.goreleaser.yaml)

</details>



## Purpose and Scope

This page provides a high-level overview of the build pipelines, release automation, dependency management, and repository metadata for the `gxpc` codebase. Because `gxpc` combines a Go host application with Frida's C bindings and native libraries (`libfrida-core`), building and releasing require cross-compilation infrastructure capable of integrating native Frida development kits (`devkits`) via CGO.

For detailed technical breakdowns of individual infrastructure components, see the following child pages:
- [Release Workflow and GoReleaser](#4.1) — Detailed breakdown of the tag-triggered GitHub Actions workflow and GoReleaser configuration.
- [Frida Devkit Install Action](#4.2) — Implementation of the composite action that downloads and unpacks architecture-specific Frida devkits.
- [Dependencies and Repo Meta](#4.3) — Overview of `go.mod`, npm manifests, Dependabot configuration, and repository metadata files.

```
Title: "Build and Release Pipeline Architecture"
graph TD
    Tag[".github/workflows/release.yml:3-5"] -->|Triggers| GH[GitHubActionsWorkflow]
    GH -->|Downloads amd64 Devkit| IDA1[./.github/actions/install-frida-devkit]
    GH -->|Downloads arm64 Devkit| IDA2[./.github/actions/install-frida-devkit]
    IDA1 -->|Populates /tmp/data/macos_amd64| GR[.goreleaser.yaml]
    IDA2 -->|Populates /tmp/data/macos_arm64| GR
    GR -->|Builds darwin/amd64| Bin1["bin/gxpc (amd64)"]
    GR -->|Builds darwin/arm64| Bin2["bin/gxpc (arm64)"]
```
Sources: [.github/workflows/release.yml:1-5](), [.github/workflows/release.yml:29-44](), [.goreleaser.yaml:5-30]()

---

## 4.1 Release Workflow and GoReleaser

The automated release process is driven by GitHub Actions when a version tag (`v*.*.*`) is pushed to the repository [.github/workflows/release.yml:1-5](). The workflow executes on a macOS runner (`macos-latest`) to ensure native compatibility with macOS target environments [.github/workflows/release.yml:12](). 

After setting up the Go environment and fetching repository tags [.github/workflows/release.yml:20-27](), the workflow invokes GoReleaser [.github/workflows/release.yml:45-50](). GoReleaser compiles multi-architecture macOS binaries (`darwin/amd64` and `darwin/arm64`) with CGO enabled, linking against the pre-extracted Frida devkits [.goreleaser.yaml:5-30]().

For detailed configuration steps, environment variables, and artifact publishing details, see [Release Workflow and GoReleaser](#4.1).

Sources: [.github/workflows/release.yml:1-52](), [.goreleaser.yaml:1-40]()

---

## 4.2 Frida Devkit Install Action

Because `gxpc` links directly against Frida's core C libraries via CGO, the build pipeline requires architecture-specific Frida development headers and static/dynamic libraries. These assets are fetched and provisioned using a custom composite GitHub Actions workflow located in the repository [.github/workflows/release.yml:29-44]().

The install action downloads the requested Frida version's devkit for target architectures (`x86_64` and `arm64`) and unpacks them into designated staging directories (such as `/tmp/data/macos_amd64` and `/tmp/data/macos_arm64`), making them accessible to GoReleaser's CGO compiler flags [.github/workflows/release.yml:29-44](), [.goreleaser.yaml:7-24]().

For implementation details of the composite action, see [Frida Devkit Install Action](#4.2).

Sources: [.github/workflows/release.yml:29-44](), [.goreleaser.yaml:7-24]()

---

## 4.3 Dependencies and Repo Meta

Repository maintenance is supported by dependency tracking and repository metadata configurations. Go dependencies are governed by standard module files (`go.mod` and `go.sum`), while the TypeScript Frida agent manages its dependencies via npm manifests. 

Additionally, repository hygiene is enforced through automated update bots (Dependabot), code owners files (`CODEOWNERS`), ignore patterns (`.gitignore`), and licensing information (`LICENSE`).

For a comprehensive review of these dependency manifests and repository meta files, see [Dependencies and Repo Meta](#4.3).

Sources: [.goreleaser.yaml:1-3]()

---

# Page: Release Workflow and GoReleaser

# Release Workflow and GoReleaser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yaml](.goreleaser.yaml)

</details>



## Purpose and Scope

This page details the release and deployment infrastructure for `gxpc`, focusing on the tag-triggered GitHub Actions workflow and the GoReleaser configuration. It covers how macOS binaries for both `amd64` and `arm64` architectures are compiled with CGO enabled, linked against downloaded Frida devkits, version-stamped via git tags, and published as release artifacts.

---

## 1. GitHub Actions Release Pipeline

The release pipeline is defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-52](). It automates the packaging and publishing process whenever a semantic version tag matching `v*.*.*` is pushed to the repository [.github/workflows/release.yml:1-5]().

### Job Execution Flow

The workflow runs on the `macos-latest` runner architecture [.github/workflows/release.yml:9-12]() and executes the following sequential stages:
1. **Repository Checkout & Go Setup**: Checks out the repository with full git depth (to preserve tag history) and installs Go version `^1.22.x` [.github/workflows/release.yml:15-24]().
2. **Tag Synchronization**: Explicitly fetches all tags using `git fetch --force --tags` [.github/workflows/release.yml:26-27]().
3. **Frida Devkit Staging**: Invokes the custom action `/.github/actions/install-frida-devkit` twice to download and unpack architecture-specific Frida development headers and libraries into local paths:
   - `x86_64` (macOS `amd64`) extracted to `/tmp/data/macos_amd64` [.github/workflows/release.yml:29-35]().
   - `arm64` (macOS `arm64`) extracted to `/tmp/data/macos_arm64` [.github/workflows/release.yml:37-43]().
4. **GoReleaser Execution**: Runs GoReleaser via `goreleaser/goreleaser-action@v4` with `release --clean` using the repository's GitHub token [.github/workflows/release.yml:45-52]().

### Workflow Pipeline Architecture

```mermaid
graph TD
    Trigger["Tag Push v*.*.*" .github/workflows/release.yml:1-5] --> Job["Job release" .github/workflows/release.yml:8-12]
    Job --> Checkout["actions/checkout@v3" .github/workflows/release.yml:15-18]
    Job --> SetupGo["actions/setup-go@v5" .github/workflows/release.yml:20-23]
    SetupGo --> FetchTags["git fetch --force --tags" .github/workflows/release.yml:26-27]
    FetchTags --> InstallAmd64["install-frida-devkit x86_64" .github/workflows/release.yml:29-35]
    FetchTags --> InstallArm64["install-frida-devkit arm64" .github/workflows/release.yml:37-43]
    InstallAmd64 --> RunReleaser["goreleaser-action@v4" .github/workflows/release.yml:45-52]
    InstallArm64 --> RunReleaser
    RunReleaser --> Artifacts["Published Release Artifacts"]
```
*Sources: [.github/workflows/release.yml:1-52]()*

---

## 2. GoReleaser Configuration

GoReleaser coordinates local dependency preparation, cross-compilation with CGO constraints, binary stripping, version injection, and checksum generation [._goreleaser.yaml:1-41]().

### Pre-build Hooks and Build Targets

Before executing compilation, GoReleaser runs `go mod tidy` to verify module dependencies [._goreleaser.yaml:1-3](). The `builds` array defines two distinct targets for macOS (`darwin`) [._goreleaser.yaml:4-30]():

1. **`darwin_amd64`**:
   - Target Architecture: `amd64` [._goreleaser.yaml:13-14]()
   - CGO Settings: `CGO_ENABLED=1`, `CGO_LDFLAGS=-L/tmp/data/macos_amd64/lib`, `CGO_CFLAGS=-I/tmp/data/macos_amd64/include` [._goreleaser.yaml:8-10]()
2. **`darwin_arm64`**:
   - Target Architecture: `arm64` [._goreleaser.yaml:26-27]()
   - CGO Settings: `CGO_ENABLED=1`, `CGO_LDFLAGS=-L/tmp/data/macos_arm64/lib`, `CGO_CFLAGS=-I/tmp/data/macos_arm64/include` [._goreleaser.yaml:21-23]()

### Build Flags and Linker Options

Both build targets share common optimization and metadata injection flags [._goreleaser.yaml:5-30]():
- Binary Name: `gxpc` [._goreleaser.yaml:6,19]()
- Compiler Flags: `-trimpath` to remove local file system paths from compiled binaries [._goreleaser.yaml:16,29]()
- Linker Flags: `-s -w` (strips debugging information and symbol tables) combined with `-X main.Version={{.Tag}}` to inject the git tag version dynamically into the main package variable [._goreleaser.yaml:17,30]().

### Checksums, Snapshots, and Changelog Filters

- **Checksums**: Generates a `checksums.txt` file containing SHA-256 sums of all generated artifacts [._goreleaser.yaml:31-32]().
- **Snapshots**: Formats snapshot version tags using `incpatch` with a `-next` suffix [._goreleaser.yaml:33-34]().
- **Changelog**: Sorts entries in ascending order while automatically filtering out commits prefixed with `docs:` or `test:` [._goreleaser.yaml:35-41]().

### Compilation and Packaging Pipeline

```mermaid
graph TD
    Start["GoReleaser Execution" .goreleaser.yaml:1-3] --> Hook["Pre-build: go mod tidy" .goreleaser.yaml:1-3]
    Hook --> TargetAmd64["Build target: darwin_amd64" .goreleaser.yaml:5-17]
    Hook --> TargetArm64["Build target: darwin_arm64" .goreleaser.yaml:18-30]
    
    TargetAmd64 --> LinkAmd64["CGO Link /tmp/data/macos_amd64" .goreleaser.yaml:9-10]
    TargetArm64 --> LinkArm64["CGO Link /tmp/data/macos_arm64" .goreleaser.yaml:22-23]
    
    LinkAmd64 --> TrimAmd64["Flags: -trimpath -s -w -X main.Version" .goreleaser.yaml:16-17]
    LinkArm64 --> TrimArm64["Flags: -trimpath -s -w -X main.Version" .goreleaser.yaml:29-30]
    
    TrimAmd64 --> Out["Binary: gxpc" .goreleaser.yaml:6]
    TrimArm64 --> Out2["Binary: gxpc" .goreleaser.yaml:19]
    
    Out --> Checksum["Checksums Generation checksums.txt" .goreleaser.yaml:31-32]
    Out2 --> Checksum
    Checksum --> Changelog["Changelog Filtering exclude docs/test" .goreleaser.yaml:35-41]
```
*Sources: [._goreleaser.yaml:1-41]()*

---

# Page: Frida Devkit Install Action

# Frida Devkit Install Action

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-frida-devkit/action.yml](.github/actions/install-frida-devkit/action.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope

The **Frida Devkit Install Action** is a GitHub Actions composite action located at `[.github/actions/install-frida-devkit/action.yml]()` [`.github/actions/install-frida-devkit/action.yml:1-28](). Its primary purpose is to automate the downloading, extraction, and staging of architecture-specific Frida core devkits (`frida-core`) [`.github/actions/install-frida-devkit/action.yml:19-27](). These devkits supply the necessary C headers (`frida-core.h`) and static/shared libraries (`libfrida-core.*`) required for `cgo` linking when compiling the `gxpc` Go host application across different target architectures on macOS [`.github/workflows/release.yml:29-44]().

Sources: `[.github/actions/install-frida-devkit/action.yml]()`, `[.github/workflows/release.yml]()`

---

## Action Inputs

The composite action accepts four mandatory input parameters that define the target Frida devkit configuration:

| Input Parameter | Description | Defined At |
|-----------------|-------------|------------|
| `arch` | Target architecture (e.g., `x86_64`, `arm64`) | `[.github/actions/install-frida-devkit/action.yml:4-6]()` |
| `os` | Target operating system (e.g., `macos`) | `[.github/actions/install-frida-devkit/action.yml:7-9]()` |
| `version` | Frida release version string (e.g., `17.2.16`) | `[.github/actions/install-frida-devkit/action.yml:10-12]()` |
| `outdir` | Destination path where header and libraries are saved | `[.github/actions/install-frida-devkit/action.yml:13-15]()` |

Sources: `[.github/actions/install-frida-devkit/action.yml]()`

---

## Implementation Details

The action runs as a composite `bash` script step within a GitHub Actions runner [`.github/actions/install-frida-devkit/action.yml:16-27](). 

### Execution Steps
1. **Directory Staging**: Creates and enters a temporary directory `/tmp/frida-core-devkit` [`.github/actions/install-frida-devkit/action.yml:20]().
2. **Download & Extraction**: Uses `wget` to fetch the `.tar.xz` archive from the official Frida GitHub releases repository based on the provided inputs, piping it directly into `tar --extract --xz` [`.github/actions/install-frida-devkit/action.yml:21]().
3. **Layout Organization**: Creates the target `include` and `lib` subdirectories under the user-specified `outdir` [`.github/actions/install-frida-devkit/action.yml:22-23]().
4. **Asset Placement**: Copies `frida-core.h` into `${{ inputs.outdir }}/include` and `libfrida-core.*` into `${{ inputs.outdir }}/lib` [`.github/actions/install-frida-devkit/action.yml:24-25]().
5. **Cleanup**: Removes the temporary working directory `/tmp/frida-core-devkit` [`.github/actions/install-frida-devkit/action.yml:26]().

```mermaid
sequenceDiagram
    participant Runner as "GitHubActionsRunner"
    participant Action as "install-frida-devkit/action.yml"
    participant Release as "GitHubFridaReleases"

    Runner->>Action: "Invoke action with (arch, os, version, outdir)"
    Action->>Action: "mkdir /tmp/frida-core-devkit && cd /tmp/frida-core-devkit"
    Action->>Release: "wget frida-core-devkit-${version}-${os}-${arch}.tar.xz"
    Release-->>Action: "Stream archive"
    Action->>Action: "tar --extract --xz"
    Action->>Action: "mkdir -p ${outdir}/include & lib"
    Action->>Action: "cp frida-core.h ${outdir}/include"
    Action->>Action: "cp libfrida-core.* ${outdir}/lib"
    Action->>Action: "rm -rf /tmp/frida-core-devkit"
```

Sources: `[.github/actions/install-frida-devkit/action.yml:16-27]()`

---

## Integration in the Release Workflow

The release workflow `[.github/workflows/release.yml]()` invokes this composite action twice during its matrix build strategy to provision both `macos_amd64` and `macos_arm64` build environments prior to executing `GoReleaser` [[.github/workflows/release.yml:7-44]().

```mermaid
graph TD
    A["ReleaseWorkflow" / .github/workflows/release.yml] -->|Matrix Strategy| B["DownloadFridaMacOS_amd64" / .github/actions/install-frida-devkit/action.yml]
    A -->|Matrix Strategy| C["DownloadFridaMacOS_arm64" / .github/actions/install-frida-devkit/action.yml]
    B -->|Outputs to| D["Amd64StagingDir" / /tmp/data/macos_amd64]
    C -->|Outputs to| E["Arm64StagingDir" / /tmp/data/macos_arm64]
    D --> F["GoReleaser" / goreleaser-action]
    E --> F
```

In `[.github/workflows/release.yml]()`, the action is called with specific parameters for x86_64 and arm64 targets [[.github/workflows/release.yml:29-43]()]:

* **x86_64 target**: Staged to `/tmp/data/macos_amd64` with `arch: x86_64` [[.github/workflows/release.yml:29-35]().
* **arm64 target**: Staged to `/tmp/data/macos_arm64` with `arch: arm64` [[.github/workflows/release.yml:37-43]().

Sources: `[.github/workflows/release.yml:1-52]()`, `[.github/actions/install-frida-devkit/action.yml:1-27]()`

---

# Page: Dependencies and Repo Meta

# Dependencies and Repo Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [CODEOWNERS](CODEOWNERS)
- [LICENSE](LICENSE)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope
This page documents the repository metadata, dependency manifests, licensing, and automated maintenance configurations for `gxpc`. It covers the Go module declarations (`go.mod`, `go.sum`), Node.js ecosystem manifests (`package.json`, `package-lock.json`), licensing terms (`LICENSE`), code ownership assignments (`CODEOWNERS`), dependency update automation (`.github/dependabot.yml`), and version control exclusion rules (`.gitignore`).

Sources: `[go.mod:1-18](), [package.json:1-14](), [LICENSE:1-21](), [CODEOWNERS:1-2](), [.github/dependabot.yml:1-11](), [.gitignore:1-75]()`

---

## 1. Go Dependency Management (`go.mod` and `go.sum`)

The Go host application relies on Go 1.20 and uses Go modules for dependency resolution. The module path is defined as `github.com/ReverseApple/gxpc`. 

### Direct Dependencies
* `github.com/fatih/color`: Provides ANSI color styling and terminal output helpers used by the logging and CLI message formatting subsystems.
* `github.com/frida/frida-go`: The core Go bindings for Frida, allowing the host binary to spawn/attach to target processes, compile scripts, and manage IPC messaging with the agent.
* `github.com/spf13/cobra`: The CLI framework used to build command structures, handle arguments, and manage flag parsing.

### Indirect Dependencies
* `github.com/google/uuid`: Used for generating unique identifiers.
* `github.com/inconshreveable/mousetrap`: Prevents running CLI binaries by double-clicking on Windows.
* `github.com/mattn/go-colorable` & `github.com/mattn/go-isatty`: Terminal capability detectors and color stream handlers supporting `fatih/color`.
* `github.com/spf13/pflag`: POSIX/GNU-standard command-line flag parser underlying Cobra.
* `golang.org/x/sys`: Low-level OS-specific system call primitives.

```mermaid
graph TD
    subgraph "Natural Language Space"
      CLI["CLI Command Parser"]
      FridaHost["Frida Host Controller"]
      ColorLog["Colorized Logger"]
    end

    subgraph "Code Entity Space"
      Cobra["github.com/spf13/cobra"]
      PFlag["github.com/spf13/pflag"]
      FridaGo["github.com/frida/frida-go"]
      ColorPkg["github.com/fatih/color"]
      Colorable["github.com/mattn/go-colorable"]
    end

    CLI --> Cobra
    CLI --> PFlag
    FridaHost --> FridaGo
    ColorLog --> ColorPkg
    ColorPkg --> Colorable

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Mapping high-level Go architectural subsystems to external Go module code entities.*

Sources: `[go.mod:1-18](), [go.sum:1-25]()`

---

## 2. Node.js Dependency Manifests (`package.json` and `package-lock.json`)

The JavaScript/TypeScript side of `gxpc` (which compiles into the injected Frida agent) is organized as an npm package. 

### Manifest Properties
* **Name & Version**: Defined as `gxpc` version `1.0.0` [package.json:2-3]().
* **Module Type**: Configured with `"type": "module"` [package.json:4](), enforcing ECMAScript modules (ESM) syntax for the TypeScript agent source files.
* **License**: Marked under the `ISC` license [package.json:9]().
* **Dependencies**: Relies specifically on `frida-objc-bridge` (`^8.0.4`) [package.json:11-13](), which provides helper utilities for interacting with Objective-C runtime classes and methods within the iOS/macOS target processes.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      AgentBuild["Agent Compiler Staging"]
      ObjCBridge["Objective-C Interop Bridge"]
    end

    subgraph "Code_Entity_Space"
      PkgJson["package.json"]
      PkgLock["package-lock.json"]
      FridaObjC["frida-objc-bridge"]
    end

    AgentBuild --> PkgJson
    PkgJson --> PkgLock
    PkgLock --> FridaObjC

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Mapping agent staging components to npm manifests and dependency packages.*

Sources: `[package.json:1-14](), [package-lock.json:1-22]()`

---

## 3. Repository Metadata and Governance (`LICENSE` and `CODEOWNERS`)

### Licensing
The repository is distributed under the **MIT License**, protecting software usage, modification, and distribution while disclaiming warranties. The copyright is held by `ReverseApple` (2023).

```text
MIT License

Copyright (c) 2023 ReverseApple
...
```
[LICENSE:1-21]()

### Code Ownership
The `CODEOWNERS` file assigns global review and ownership responsibilities to `@NSEcho` for all paths within the repository.

```text
# Global
* @NSEcho
```
[CODEOWNERS:1-2]()

Sources: `[LICENSE:1-21](), [CODEOWNERS:1-2]()`

---

## 4. Automation and Ignore Configurations (`dependabot.yml` and `.gitignore`)

### Dependabot Configuration
Automated dependency updates are managed via GitHub Actions / Dependabot. Version updates are configured for the Go ecosystem (`gomod`) at the repository root on a weekly schedule.

```yaml
version: 2
updates:
  - package-ecosystem: "gomod"
    directory: "/"
    schedule:
      interval: "weekly"
```
[.github/dependabot.yml:1-11]()

### Git Exclusion Rules
The `.gitignore` file suppresses local build artifacts, test outputs, dependency directories, and operating system clutter. It combines rules for Go binaries, macOS metadata, and Git merge artifacts:
* **Go Artifacts**: Binaries, test files (`*.test`), coverage profiles (`*.out`), and dynamic libraries (`*.dylib`, `*.so`) [.gitignore:24-34]().
* **macOS Metadata**: `.DS_Store`, AppleDouble files, and temporary volume folders [.gitignore:43-68]().
* **Git Conflict Files**: `.orig`, `*.BACKUP.*`, `*.LOCAL.*`, etc. [.gitignore:7-17]().

Sources: `[.github/dependabot.yml:1-11](), [.gitignore:1-75]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [object.go](object.go)
- [offsets.go](offsets.go)
- [script.ts](script.ts)

</details>



## Purpose and Scope
This page provides technical definitions and domain-specific terminology for the `gxpc` codebase. It covers Apple's XPC architecture, Binary Property List (`bplist`) serialization variants, core Frida instrumentation concepts, and `gxpc`-specific Go and TypeScript identifiers with explicit code pointers.

---

## 5.1 XPC and Inter-Process Communication Definitions
* **XPC**: Apple's inter-process communication (IPC) technology built on top of Mach messages and Grand Central Dispatch (GCD). It abstracts low-level message passing into structured dictionaries and typed objects.
* **`libxpc.dylib`**: The system library containing the core XPC implementation, exported routines, and type structures located at `/usr/lib/system/libxpc.dylib` [script.ts:3-4]().
* **`xpc_connection_t`**: An opaque C pointer representing an XPC communication channel between processes or daemons.
* **`xpc_object_t`**: A generic pointer representing any XPC data type (dictionaries, strings, uint64s, arrays, etc.). `gxpc` intercepts interactions involving these objects using Frida hooks on exports such as `xpc_connection_send_message` and `xpc_connection_set_event_handler` [script.ts:14-19]().

Sources: `script.ts`

---

## 5.2 Binary Property List (`bplist`) Variants
* **`bplist`**: Apple's binary serialization format for property lists, used extensively within XPC payloads for structured data exchange.
* **`bplist15`, `bplist16`, `bplist17`**: Internal or extended binary plist format variations. `gxpc` resolves internal symbols like `__CFBinaryPlistCreate15` to parse complex plists embedded within XPC structures [script.ts:27-30]().
* **`OffsetsData` / `BuildData`**: JSON schema structures mapping macOS builds to specific function offsets for `PlistCreate` and `CallHandler` to handle OS version drift [offsets.go:9-17]().

Sources: `script.ts`, `offsets.go`

---

## 5.3 Frida Instrumentation Terms
* **`NativeFunction`**: A Frida construct representing a native C function pointer with a specific signature, return type, and argument list, used in `script.ts` to invoke `xpc_get_type` and related helpers [script.ts:85-87]().
* **`NativePointer`**: An abstraction over a raw memory address, used for reading C strings, pointers, and traversing XPC structures [script.ts:89-92]().
* **`CModule`**: A Frida mechanism for compiling and injecting C source code directly into the target process for high-performance trampling and hook execution.
* **`frida-go`**: The official Go bindings for Frida, used by the Go host application to manage devices, sessions, and script compilation [main.go:9-10]().
* **`frida.Compiler`**: The TypeScript/JavaScript compiler interface used by the Go host to bundle `script.ts` and its dependencies via Terser [main.go:231-246]().

Sources: `main.go`, `script.ts`

---

## 5.4 gxpc-Specific Identifiers and Code Entities

The following diagrams map conceptual components of `gxpc` to their concrete code entities in the codebase.

### Natural Language to Code Entity: Go Host Components

```mermaid
graph TD
  GoHostCLI["Go CLI Root Command"] --> RootCmd["main.go: rootCmd"]
  GoHostCLI --> ObjectPrinter["object.go: PrintData"]
  GoHostCLI --> ConfigUpdater["offsets.go: updateConfig"]
  ObjectPrinter --> RecursivePrinter["object.go: printData"]
  ConfigUpdater --> ConfigStruct["offsets.go: OffsetsData"]
  GoHostCLI --> AgentManager["main.go: agentFilename"]
```
Sources: `main.go`, `object.go`, `offsets.go`

### Natural Language to Code Entity: Frida Agent Components

```mermaid
graph TD
  FridaAgent["Frida TypeScript Agent"] --> LibXpcPath["script.ts: LIBXPC_PATH"]
  FridaAgent --> XpcExports["script.ts: xpc_connection_send_message"]
  FridaAgent --> ObjCClasses["script.ts: NSXPCDecoder"]
  FridaAgent --> TypeGetters["script.ts: getValueTypeName"]
  FridaAgent --> FuncHelpers["script.ts: getFunc"]
```
Sources: `script.ts`

* **`PrintData`**: Go function that processes intercepted XPC data payloads, evaluates whitelist/blacklist regex filters, and formats output streams [object.go:19-100]().
* **`updateConfig`**: Go routine responsible for persisting discovered or user-supplied binary offset configurations to `gxpc.conf` [offsets.go:30-86]().
* **`agentFilename`**: Constant defining the compiled agent filename (`_agent.js`) staged in the temporary directory [main.go:20-22]().

Sources: `main.go`, `object.go`, `offsets.go`