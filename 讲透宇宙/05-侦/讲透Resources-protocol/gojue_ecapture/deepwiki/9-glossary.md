<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/init_env.sh](builder/init_env.sh)
- [cli/cmd/root.go](cli/cmd/root.go)
- [functions.mk](functions.mk)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [kern/boringssl_masterkey.h](kern/boringssl_masterkey.h)
- [kern/common.h](kern/common.h)
- [kern/ecapture.h](kern/ecapture.h)
- [kern/openssl.h](kern/openssl.h)
- [kern/openssl_masterkey.h](kern/openssl_masterkey.h)
- [kern/openssl_masterkey_3.0.h](kern/openssl_masterkey_3.0.h)
- [kern/tc.h](kern/tc.h)
- [main.go](main.go)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)
- [variables.mk](variables.mk)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the eCapture codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level descriptions and the implementation details in the code.

## Core Concepts and eBPF Terminology

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **CO-RE** | Compile Once – Run Everywhere. A mechanism allowing eBPF programs to run on different kernel versions without recompilation by using BTF information. | [Makefile:6-15](), [variables.mk:163-163]() |
| **BTF** | BPF Type Format. Metadata describing C types used by the kernel, essential for CO-RE. | [variables.mk:163-163](), [README.md:13-14]() |
| **Uprobe** | User-space probe. eCapture uses these to hook functions in libraries like OpenSSL (`SSL_read`, `SSL_write`), GoTLS, or Bash (`readline`). | [kern/openssl.h:163-190](), [README.md:95-103]() |
| **TC** | Traffic Control. A kernel subsystem used by eCapture to capture network packets at the ingress/egress of network interfaces, used for pcap mode. | [kern/tc.h:136-205](), [README.md:120-123]() |
| **Master Secret** | The key material used in TLS to derive encryption keys. eCapture extracts this from memory to allow Wireshark-compatible decryption. | [kern/boringssl_masterkey.h:33-52](), [README.md:133-138]() |
| **Non-CO-RE** | A build mode for kernels lacking BTF support (often older versions), requiring kernel headers during compilation. | [Makefile:136-160](), [variables.mk:241-250]() |

**Sources:** [Makefile:6-15](), [variables.mk:163-163](), [variables.mk:241-250](), [kern/openssl.h:163-190](), [kern/tc.h:136-205](), [README.md:13-138]()

---

## Internal Architecture Jargon

### Probe Lifecycle
Following the v2.0.0 architecture refactoring, the codebase uses a standardized lifecycle for all capture modules (OpenSSL, GoTLS, Bash, etc.) migrated to the `internal/probe` directory.

*   **`Probe`**: The top-level interface for any capture module defined in `internal/domain`.
*   **`Initialize`**: Sets up configurations, detects library versions, and prepares eBPF managers.
*   **`Start`**: Loads eBPF bytecode into the kernel and attaches probes.
*   **`Stop` / `Close`**: Detaches probes and cleans up kernel resources.

### Event Processing Pipeline
The following diagram illustrates the flow from a kernel-space event to a user-space output, mapping natural language concepts to code entities.

**Data Flow: Kernel to User-space Output**
```mermaid
graph TD
    subgraph "Kernel Space"
        K_PROBE["eBPF Program (e.g., kern/openssl_kern.c)"]
        MAP["BPF_MAP_TYPE_PERF_EVENT_ARRAY (tls_events)"]
    end

    subgraph "User Space: pkg/event_processor"
        E_PROC["EventProcessor (processor.go)"]
        I_WORKER["IWorker (eventWorker in iworker.go)"]
        I_PARSER["IParser (e.g., HttpParser in iparser.go)"]
    end

    subgraph "User Space: internal/output"
        WRITER["OutputWriter / CollectorWriter"]
    end

    K_PROBE -- "bpf_perf_event_output()" --> MAP
    MAP -- "perf.Read()" --> E_PROC
    E_PROC -- "Dispatch by UUID" --> I_WORKER
    I_WORKER -- "parserEvents()" --> I_PARSER
    I_PARSER -- "Display()" --> I_WORKER
    I_WORKER -- "writeToChan()" --> WRITER
```
**Sources:** [pkg/event_processor/iworker.go:34-48](), [pkg/event_processor/iworker.go:229-259](), [kern/openssl.h:84-84](), [kern/openssl.h:187-188](), [CHANGELOG.md:98-111]()

---

## Domain Concepts

### 1. The UUID System
In eCapture, events are correlated using a `UUID`. This is not a standard GUID but a structured string typically composed of `Pid_Tid_Comm_Fd`. This allows the `EventProcessor` to route fragmented packets to the same `IWorker` instance to reconstruct streams (e.g., HTTP/2 frames).

*   **Code Entity**: `pkg/event_processor/iworker.go` defines `uuidParse` to handle `SocketLifecycleUUIDPrefix`.
*   **Implementation**: [pkg/event_processor/iworker.go:99-122]()
*   **Logic**: It splits the UUID string to extract process info and socket identifiers to determine the `LifeCycleState`.

### 2. BIO Type Extraction
In the OpenSSL module, eCapture must determine the type of BIO (Basic I/O) to correctly extract file descriptors and protocol information.
*   **Mechanism**: Traverses the `ssl_st` structure to find the `bio` and then its `method` type.
*   **Code Entity**: `kern/openssl.h` contains `process_BIO_type` and `process_SSL_bio`.
*   **Implementation**: [kern/openssl.h:192-234]()

### 3. eCaptureQ and Protobuf
The streaming protocol used to forward events to remote collectors via WebSockets.
*   **LogEntry**: The top-level Protobuf message containing either a heartbeat, a process log, or an event.
*   **Code Entity**: `pkg/event_processor/iworker.go` uses `pb.LogEntry` and `pb.LogType_LOG_TYPE_EVENT`.
*   **Implementation**: [pkg/event_processor/iworker.go:213-226]()

**Entity Mapping: CLI to Code**
```mermaid
graph LR
    CLI_SUB["Subcommand (e.g., tls, gotls in cli/cmd/)"] -- "Triggers" --> FACTORY["internal/factory/factory.go"]
    FACTORY -- "Creates" --> PROBE_INST["Probe Instance (e.g., OpenSSLProbe)"]
    PROBE_INST -- "Loads" --> BPF_ASSET["assets/ebpf_probe.go"]
    
    subgraph "CLI Layer"
        CLI_SUB
    end
    
    subgraph "Internal Domain"
        FACTORY
        PROBE_INST
    end
    
    subgraph "Generated Assets"
        BPF_ASSET
    end
```
**Sources:** [cli/cmd/root.go:105-137](), [cli/cmd/root.go:39-39](), [Makefile:162-166](), [CHANGELOG.md:104-106]()

---

## Build and Environment Terms

*   **`ecap_android`**: A build tag (formerly `androidgki`) used to compile eCapture specifically for Android environments. [CHANGELOG.md:99-99](), [variables.mk:65-68]()
*   **`vmlinux.h`**: A header file containing all kernel structure definitions, generated from the host kernel's BTF using `bpftool`. [variables.mk:163-163]()
*   **`lib/libpcap.a`**: A static library built during the eCapture compilation process to support pcapng output. [Makefile:177-187](), [variables.mk:48-48]()
*   **`assets/ebpf_probe.go`**: A Go file generated by `go-bindata` that embeds the compiled eBPF `.o` bytecode into the Go binary. [Makefile:162-166](), [variables.mk:172-173]()
*   **`CROSS_ARCH`**: A Makefile variable used to trigger cross-compilation (e.g., building arm64 binaries on an x86_64 host). [variables.mk:111-137]()
*   **`loggerType`**: Internal constants in the CLI to distinguish between stdout, file, TCP, and WebSocket output targets. [cli/cmd/root.go:66-71]()

**Sources:** [Makefile:162-187](), [variables.mk:65-68](), [variables.mk:111-137](), [cli/cmd/root.go:66-71](), [CHANGELOG.md:99-99]()