<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 3 CLI Reference (ax) · fetched 2026-11-19 -->

# CLI Reference (ax)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/ax/apply_test.go](cmd/ax/apply_test.go)
- [cmd/ax/main.go](cmd/ax/main.go)
- [cmd/ax/main_test.go](cmd/ax/main_test.go)

</details>



This page provides an overview of the `ax` command-line tool implemented in `cmd/ax/main.go`. The `ax` CLI serves as the primary administration and interaction interface for the AX control plane, following a Kubernetes-style operational model (`apply`, `get`, `describe`, `delete`, plus agent-specific verbs). 

As a PARENT page, this document outlines global flags, command dispatching logic, telemetry tracing setup, and gRPC client configuration. Detailed documentation for specific command groups is available in the child pages:
- For resource manifest operations, see [Resource Commands: apply, get, describe, delete](#3.1).
- For live streaming, suspension, and debugging, see [Lifecycle & Debug Commands: suspend, resume, ssh](#3.2).
- For context discovery and port-forwarding tunnels, see [Context & Tunnel Management](#3.3).
- For CLI tracing and OpenTelemetry integration, see [CLI Tracing (--trace)](#3.4).

Sources: [cmd/ax/main.go:43-135]()

---

## Global Flags and Configuration

The `ax` CLI accepts several global flags that control scoping, server endpoints, Kubernetes integration, and tracing before executing any subcommand [cmd/ax/main.go:151-202]().

| Flag | Shorthand | Default | Description |
| :--- | :--- | :--- | :--- |
| `--atespace` | `-a` | `"default"` | Scopes resource operations to a specific atespace [cmd/ax/main.go:159]() |
| `--namespace` | `-n` | `v1alpha1.DefaultSystemNamespace` | Kubernetes namespace where the AX control plane is deployed [cmd/ax/main.go:155-158]() |
| `--context` | *none* | `""` | Kubernetes context name; defaults to active context [cmd/ax/main.go:150]() |
| `--server` | *none* | `""` | Explicit AX API server address (bypasses auto-tunneling when provided) [cmd/ax/main.go:149]() |
| `--trace` | *none* | `false` | Enables OpenTelemetry command tracing to `os.Stderr` [cmd/ax/main.go:97](), [cmd/ax/main.go:199-200]() |

Sources: [cmd/ax/main.go:97](), [cmd/ax/main.go:141-202]()

---

## Command Dispatch and Server Connection

When invoked, the CLI reads `os.Args` via `parseGlobalArgs` to extract global flags, separate subcommand arguments (`cleanArgs`), and identify the primary command verb [cmd/ax/main.go:43-62](), [cmd/ax/main.go:155-207](). Certain commands like `version`, `help`, `ctx`, and `tunnel` execute locally without needing a control plane connection [cmd/ax/main.go:64-83](). For all resource and execution commands, `ax` initializes tracing via `startCommandTrace` and resolves the control plane endpoint via `tunnel.EnsureServerURL` before dispatching to the appropriate runner function [cmd/ax/main.go:97-135]().

### CLI Execution & Dispatch Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_ARGS["ax [command] [flags]"]
        STANDALONE["StandaloneCommands (ctx, tunnel, version)"]
        REMOTE_CMDS["ControlPlaneCommands (apply, get, ssh, etc.)"]
    end

    subgraph "CodeEntitySpace"
        MAIN["main.main()"]
        FLAG_PARSE["parseGlobalArgs()"]
        TRACE_START["startCommandTrace()"]
        TUNNEL_RESOLVE["tunnel.EnsureServerURL()"]
        CMD_SWITCH["command dispatch switch"]
    end

    CLI_ARGS --> MAIN
    MAIN --> FLAG_PARSE
    FLAG_PARSE -->|"cmd == version/ctx/tunnel"| STANDALONE
    FLAG_PARSE -->|"cmd == apply/get/ssh/etc"| TRACE_START
    TRACE_START --> TUNNEL_RESOLVE
    TUNNEL_RESOLVE --> CMD_SWITCH
```
Sources: [cmd/ax/main.go:43-135](), [cmd/ax/main.go:151-207]()

---

## gRPC Client Setup and Tunnel Resolution

The connection layer translates high-level cluster context into a functional gRPC endpoint. If `--server` is omitted, `tunnel.EnsureServerURL` inspects the active Kubernetes context, verifies the `ax-server` service in the target namespace, and establishes background port-forwarding tunnels if necessary [cmd/ax/main.go:98-106](). Once a server URL is acquired, commands connect to the server over gRPC using insecure credentials [cmd/ax/main.go:37]().

### gRPC Client Initialization

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ_URL["ServerURL / KubeContext"]
        INSECURE_CONN["InsecureGRPCChannel"]
    end

    subgraph "CodeEntitySpace"
        ENSURE_URL["tunnel.EnsureServerURL()"]
        NET_DIAL["net.Dial / grpc.NewClient()"]
        INSECURE_CRED["insecure.NewCredentials()"]
        GRPC_STUB["v1alpha1.AXClient"]
    end

    REQ_URL --> ENSURE_URL
    ENSURE_URL --> NET_DIAL
    INSECURE_CRED --> NET_DIAL
    NET_DIAL --> GRPC_STUB
```
Sources: [cmd/ax/main.go:35-38](), [cmd/ax/main.go:98-106](), [internal/tunnel/tunnel.go:179-222]()

---

## Command Groups and Child Pages

The `ax` tool delegates execution to specialized command handlers based on the requested verb. These are structured into the following child pages:

### 1. Resource Commands
- **Covered Commands:** `apply`, `get`, `describe`, `delete`
- **Scope:** Multi-document YAML parsing, resource kind dispatching, state comparison, output formatting via `text/tabwriter` and YAML, and deletion workflows.
- **For details, see:** [Resource Commands: apply, get, describe, delete](#3.1)

### 2. Lifecycle & Debug Commands
- **Covered Commands:** `suspend`, `resume`, `ssh`
- **Scope:** Snapshot-based execution freezing and restoration, interactive terminal embedding, direct worker-IP dials, and guest process/filesystem service interaction.
- **For details, see:** [Lifecycle & Debug Commands: suspend, resume, ssh](#3.2)

### 3. Context & Tunnel Management
- **Covered Commands:** `ctx`, `tunnel list`, `tunnel stop`
- **Scope:** Kubernetes context detection, automatic port-forward tunnel orchestration, background process management, and local state persistence under `~/.ax/tunnels`.
- **For details, see:** [Context & Tunnel Management](#3.3)

### 4. CLI Tracing (--trace)
- **Covered Flag:** `--trace`
- **Scope:** OpenTelemetry environment configuration via `internal/telemetry/otelenv`, span emission for CLI RPCs, and correlation with server-side trace contexts.
- **For details, see:** [CLI Tracing (--trace)](#3.4)

Sources: [cmd/ax/main.go:97-135]()

---

