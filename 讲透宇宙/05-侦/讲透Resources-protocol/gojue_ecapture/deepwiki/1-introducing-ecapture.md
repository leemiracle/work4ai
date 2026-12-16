<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 1 Introducing eCapture · fetched 2026-11-16 -->

# Introducing eCapture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [images/ecapture-architecture.png](images/ecapture-architecture.png)
- [images/ecapture-logo-400x400.png](images/ecapture-logo-400x400.png)
- [images/ecapture-user-manual.png](images/ecapture-user-manual.png)
- [images/how-ecapture-works.png](images/how-ecapture-works.png)
- [main.go](main.go)

</details>



eCapture (旁观者) is a multi-platform, open-source tool designed to capture SSL/TLS plaintext content and perform system auditing without the need for CA certificates. By leveraging **eBPF (Extended Berkeley Packet Filter)** technology, eCapture hooks into user-space libraries and kernel functions to intercept data at the point of encryption or decryption.

## What is eCapture?

eCapture acts as a "bystander" that observes system behavior. Unlike traditional proxy tools (e.g., mitmproxy, Charles, or Burp Suite) that require installing a Root CA certificate and re-signing traffic, eCapture uses **uprobes** and **kprobes** to read data directly from the memory of the target process.

### Key Capabilities
*   **SSL/TLS Interception:** Supports OpenSSL, BoringSSL, GnuTLS, NSPR (NSS), and GoTLS (Go's standard library) [[README.md:37-38]]().
*   **System Auditing:** Captures commands executed in Bash and Zsh [[README.md:39-41]]().
*   **Database Auditing:** Intercepts SQL queries for MySQL (5.6, 5.7, 8.0) and PostgreSQL (10+) [[README.md:41-43]]().
*   **Multiple Output Formats:** Supports text, PCAP/PCAPNG (with decryption secrets), and NSS Key Log format [[README.md:113-118]]().

For a deep dive into these features and comparison with traditional tools, see **[Introduction and Core Capabilities](#1.1)**.

## How it Works

eCapture operates by loading eBPF bytecode into the Linux kernel. It uses the `uprobe` mechanism to hook specific symbols within shared libraries (like `SSL_write` in `libssl.so`) or Go binaries [[README.md:101-103]](). When these functions are called, the eBPF program executes, copies the plaintext data from the function arguments, and sends it to user-space via a BPF perf buffer or ring buffer.

### System Architecture

The following diagram illustrates the relationship between the CLI layer, the probe factory, and the eBPF kernel programs.

**eCapture Component Architecture**
```mermaid
graph TD
    subgraph "UserSpace_Go"
        ["main.main"] -- "calls" --> ["cli.Start()"]
        ["cli.Start()"] -- "dispatches" --> ["cli.runProbe()"]
        ["cli.runProbe()"] -- "requests" --> ["factory.CreateProbe()"]
        
        subgraph "Probe_Implementations"
            ["EBPFProbeOPENSSL"]
            ["EBPFProbeGoTLS"]
            ["EBPFProbeBASH"]
        end
        
        ["factory.CreateProbe()"] -.-> ["EBPFProbeOPENSSL"]
        ["EBPFProbeOPENSSL"] -- "sends_events" --> ["EventProcessor"]
        ["EventProcessor"] -- "parses" --> ["IParser"]
    end

    subgraph "Kernel_Space_eBPF"
        ["EBPFProbeOPENSSL"] -- "Load" --> ["openssl_3_0_0_kern_core.o"]
        ["openssl_3_0_0_kern_core.o"] -- "uprobe_SSL_write" --> ["Target_Process"]
        ["Target_Process"] -- "perf_event" --> ["EBPFProbeOPENSSL"]
    end

    ["IParser"] -- "output" --> ["OutputWriter"]
```
**Sources:** [[main.go:9-11]](), [[README.md:94-103]](), [[CHANGELOG.md:102-111]]().

## Platform Support

eCapture is optimized for modern Linux environments and Android GKI.

| Platform | Architecture | Minimum Kernel | Requirements |
| :--- | :--- | :--- | :--- |
| **Linux** | x86_64 | 4.18+ | Root or CAP_BPF, BTF (for CO-RE) [[README.md:12-14]]() |
| **Linux** | aarch64 | 5.5+ | Root or CAP_BPF [[README.md:12-14]]() |
| **Android** | aarch64 | 5.10+ (GKI) | Root access, `ecap_android` tag [[CHANGELOG.md:98-99]]() |

For details on distribution compatibility and the difference between CO-RE and non-CO-RE modes, see **[Supported Platforms and Versions](#1.2)**.

## Architecture Overview

Following the v2.0.0 refactoring, the codebase is organized into a standardized three-layer architecture [[CHANGELOG.md:97-101]]():

1.  **CLI Layer (`cli/`)**: Entry point using Cobra to manage probe lifecycles [[main.go:6-10]]().
2.  **Internal Probe Layer (`internal/probe/`)**: Standardized probe implementations (OpenSSL, GoTLS, etc.) managed by a factory pattern [[CHANGELOG.md:103-106]]().
3.  **Kernel Layer (`ebpfassets/`)**: Relocated eBPF bytecode assets [[CHANGELOG.md:100]]().
4.  **Event Processing (`pkg/event_processor/`)**: A pipeline that identifies protocols (HTTP/1.1, HTTP/2) and manages event ordering [[CHANGELOG.md:107]]().

### Data Flow Entity Map

The following diagram maps high-level operations to specific code entities within the pipeline.

**From Capture to Output**
```mermaid
sequenceDiagram
    participant K as "eBPF (kern/openssl_kern.c)"
    participant EP as "EventProcessor (pkg/event_processor)"
    participant W as "eventWorker (pkg/event_processor/worker.go)"
    participant P as "IParser (pkg/event_processor/parser.go)"
    participant O as "OutputWriter (internal/output)"

    K->>EP: Raw Perf Event (SSLDataEvent)
    EP->>W: Dispatch via UUID Affinity
    W->>P: Protocol Identification
    P-->>W: Decoded Payload
    W->>O: Write(LogEntry)
```
**Sources:** [[CHANGELOG.md:107-119]](), [[README.md:113-118]]().

## Navigation

*   **[Introduction and Core Capabilities](#1.1)**: Deep dive into what eCapture can do and why it uses eBPF.
*   **[Supported Platforms and Versions](#1.2)**: Technical requirements for Linux and Android environments.
*   **[Getting Started](Getting-Started)**: Installation and running your first capture.

---
**Sources:**
*   [[README.md:10-43]]() - Project introduction and module descriptions.
*   [[CHANGELOG.md:93-120]]() - v2.0.0 Architecture refactoring details.
*   [[main.go:1-11]]() - Application entry point.

---

