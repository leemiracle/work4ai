<!-- source: DeepWiki mcp.deepwiki.com · repo ReverseApple/gxpc · page 2 Go Host Application · fetched 2026-11-16 -->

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

