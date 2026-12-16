<!-- source: DeepWiki mcp.deepwiki.com · repo ReverseApple/gxpc · page 1 Overview · fetched 2026-11-16 -->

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

