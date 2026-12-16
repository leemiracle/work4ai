# Page: Introducing eCapture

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

# Page: Introduction and Core Capabilities

# Introduction and Core Capabilities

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



eCapture is a multi-purpose diagnostic and security auditing tool powered by eBPF. It provides deep visibility into encrypted network traffic, database queries, and user shell activity without requiring the modification of target applications or the installation of CA certificates. By hooking directly into user-space libraries and kernel-space syscalls, eCapture provides a "sidecar" view of system behavior with minimal overhead.

## Core Capabilities

eCapture's functionality is divided into three primary domains, each targeting specific visibility gaps in modern Linux and Android environments.

### 1. TLS/SSL Plaintext Capture
The flagship capability of eCapture is capturing plaintext data from encrypted streams. Unlike traditional proxies (e.g., mitmproxy), eCapture does not perform a Man-in-the-Middle (MitM) attack. Instead, it hooks the entry and exit points of encryption functions within common libraries.

*   **Supported Libraries**: OpenSSL, BoringSSL, GnuTLS, NSPR (NSS), and Go's `crypto/tls` [README.md:38-39]().
*   **Mechanism**: Uprobes are attached to functions like `SSL_read` and `SSL_write`. When an application calls these, eCapture copies the plaintext buffer before encryption (write) or after decryption (read) [README.md:103]().
*   **No CA Required**: Because capture happens inside the application process memory, there is no need to trust a root CA or break the TLS chain of trust.

### 2. Database SQL Auditing
eCapture provides transparent auditing of SQL queries sent to popular database systems. This is achieved by hooking the internal query dispatchers of the database server or client libraries.

*   **Targets**: MySQL (5.6, 5.7, 8.0), MariaDB, and PostgreSQL (10+) [README.md:42-102]().
*   **Audit Scope**: Captures the full SQL statement, the executing PID, and the timestamp [README.md:100-102]().

### 3. Shell Command Auditing
For host security and compliance, eCapture monitors interactive shell sessions to log executed commands.

*   **Targets**: `bash` and `zsh` [README.md:40-41]().
*   **Implementation**: Hooks the `readline` library functions to capture the command string as it is entered by the user [README.md:96-97]().

---

## Technical Comparison: eCapture vs. Traditional Tools

| Feature | tcpdump / Wireshark | mitmproxy / Burp | eCapture |
| :--- | :--- | :--- | :--- |
| **Visibility** | Encrypted (Ciphertext) | Plaintext | **Plaintext** |
| **CA Certs** | Not required | **Required** | **Not required** |
| **Traffic Path** | Passive Sniffing | Active Proxy (MitM) | **eBPF Hooking** |
| **App Impact** | None | High (Proxy Config) | **Negligible (uprobes)** |
| **QUIC/HTTP3** | Partial (requires keys) | Required | **Full Support** [README.md:122]() |
| **Database/Shell**| No | No | **Yes** |

---

## System Architecture and Data Flow

eCapture follows a three-layer architecture: the **eBPF Kernel Layer** (C), the **Probe Layer** (Go), and the **Output Layer** (Go).

### Architecture Mapping: Code Entities
The following diagram maps high-level concepts to the specific code structures implemented in the v2 architecture [CHANGELOG.md:98-106]().

```mermaid
graph TD
    subgraph "Kernel Space (C)"
        K1["SSL_read/write Hook"] -->|perf_event| M1["BPF_MAP_TYPE_PERF_EVENT_ARRAY"]
        K2["dispatch_command Hook"] -->|perf_event| M1
    end

    subgraph "Probe Layer (internal/probe/)"
        M1 --> P1["BaseProbe (iface.go)"]
        P1 --> F1["Probe Factory (factory.go)"]
        F1 --> O1["OpenSSL Probe (openssl/openssl.go)"]
        F1 --> G1["GoTLS Probe (gotls/gotls.go)"]
    end

    subgraph "Processing & Output (pkg/)"
        O1 --> EP["event_processor/processor.go"]
        G1 --> EP
        EP --> W1["Writer (internal/output/)"]
        EP --> EQ["eCaptureQ (pkg/ecaptureq/)"]
    end
```
**Sources:** [CHANGELOG.md:103-106](), [CHANGELOG.md:111-111](), [README.md:98-99]()

### Data Flow: TLS Event Lifecycle
This diagram illustrates the journey of a single TLS packet from the moment it is decrypted in the application to the final output.

```mermaid
sequenceDiagram
    participant App as "Target Application (e.g. curl)"
    participant Kernel as "eBPF Program (kern/openssl_kern.c)"
    participant Go as "eCapture Userspace (pkg/event_processor)"
    participant Out as "Output (Terminal/JSON/Pcap)"

    App->>App: SSL_read() Decrypts Data
    Note over App,Kernel: Uprobe triggered at SSL_read exit
    Kernel->>Kernel: bpf_probe_read_user() copies buffer
    Kernel->>Go: perf_event_output(skb_events)
    Go->>Go: processor.go:Dispatch()
    Go->>Go: http_parser.go:Parse()
    Go->>Out: writer.go:Write()
    Out-->>Out: Display Plaintext
```
**Sources:** [CHANGELOG.md:107-107](), [CHANGELOG.md:119-119](), [README.md:80-85]()

---

## Typical Use Cases

1.  **Security Auditing & Threat Hunting**:
    *   Detecting malicious C2 (Command and Control) traffic that uses custom TLS certificates.
    *   Auditing shell activity on sensitive production servers to meet compliance requirements (PCI-DSS, SOC2).

2.  **Traffic Analysis & Debugging**:
    *   Debugging microservices communication where mTLS (mutual TLS) makes traditional proxying difficult.
    *   Analyzing HTTP/2 and HTTP/3 (QUIC) traffic without complex keylog exports [README.md:122]().

3.  **Database Monitoring**:
    *   Real-time SQL query monitoring for performance bottleneck identification.
    *   Security auditing of database access without enabling heavy native audit logs.

4.  **Mobile App Analysis**:
    *   Capturing traffic from Android applications that implement "Certificate Pinning," which prevents standard MitM tools from working [README.md:13]().

## Key Symbols Reference

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `IProbe` | [internal/probe/iface.go]() | Interface defining lifecycle methods (`Init`, `Start`, `Close`) for all capture modules. |
| `EventProcessor` | [pkg/event_processor/processor.go]() | Orchestrates the reading of raw eBPF events and routing to protocol parsers. |
| `SSL_read`/`SSL_write` | [kern/openssl_kern.c]() | The primary hook points for OpenSSL-based plaintext capture. |
| `ecaptureq` | [pkg/ecaptureq/]() | The remote streaming engine used to push events to centralized collectors via WebSocket. |

**Sources:** [CHANGELOG.md:98-106](), [CHANGELOG.md:111-111](), [README.md:103]()

---

# Page: Supported Platforms and Versions

# Supported Platforms and Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.golangci.yml](.golangci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/init_env.sh](builder/init_env.sh)
- [cli/cmd/env_detection.go](cli/cmd/env_detection.go)
- [functions.mk](functions.mk)
- [main.go](main.go)
- [pkg/util/kernel/kernel_version.go](pkg/util/kernel/kernel_version.go)
- [pkg/util/kernel/kernel_version_unsupport.go](pkg/util/kernel/kernel_version_unsupport.go)
- [pkg/util/kernel/version.go](pkg/util/kernel/version.go)
- [variables.mk](variables.mk)

</details>



This page details the operating systems, hardware architectures, and kernel versions supported by eCapture. It also explains the technical differences between CO-RE and non-CO-RE execution modes and how platform-specific constraints affect available features.

## Supported Operating Systems and Architectures

eCapture is designed for Linux-based systems, including traditional server distributions and Android. It does not support Windows or macOS [README.md:12-15]().

| Platform | Architectures | Minimum Kernel Version |
| :--- | :--- | :--- |
| **Linux** | x86_64, aarch64 | x86_64: 4.18+ / aarch64: 5.5+ |
| **Android (GKI)** | aarch64 | 5.5+ |

### Architecture-Specific Constraints
The minimum kernel version difference between architectures is driven by eBPF feature availability in the upstream Linux kernel. Specifically, the `bpf_probe_read_user` function, which is critical for uprobe-based data collection, was fully stabilized for the `arm64` architecture in version 5.5 [variables.mk:154-156]().

Sources: [README.md:12-15](), [cli/cmd/env_detection.go:32-43](), [variables.mk:147-157]()

## CO-RE vs. Non-CO-RE Modes

eCapture provides two primary modes for loading eBPF programs: **CO-RE** (Compile Once – Run Everywhere) and **Non-CO-RE**.

### 1. CO-RE (BTF Required)
This is the modern standard for eBPF. It uses BPF Type Format (BTF) to handle kernel structure offsets dynamically at load time.
*   **Requirement**: A kernel compiled with `CONFIG_DEBUG_INFO_BTF=y`.
*   **File Check**: eCapture looks for `/sys/kernel/btf/vmlinux` [variables.mk:163-163]().
*   **Build Target**: Created via `make all` [Makefile:6-6]().

### 2. Non-CO-RE (Legacy/Fallback)
For older kernels or environments without BTF support, eCapture supports a non-CO-RE mode. In this mode, the eBPF programs are compiled against the specific headers of the target kernel.
*   **Requirement**: Kernel headers must be installed on the host [Makefile:137-137]().
*   **Build Target**: Created via `make nocore` [Makefile:10-11]().
*   **Implementation**: Compiles the C source into LLVM IR and then to BPF bytecode using the host's kernel source path [Makefile:144-159]().

Sources: [Makefile:4-15](), [variables.mk:160-166](), [README.md:133-153]()

## Platform and Version Detection Logic

eCapture performs rigorous environment checks during the `detectEnv` phase before any probes are attached.

### Architecture and Kernel Mapping
The following diagram illustrates how the `detectKernel` function maps system information to support requirements.

**Architecture-Based Kernel Validation**
```mermaid
graph TD
    subgraph "System Information"
        UNAME["runtime.GOARCH"]
        K_VER["pkg/util/kernel:HostVersion()"]
    end

    subgraph "Logic: cli/cmd/env_detection.go"
        START["detectKernel()"] --> ARCH_SWITCH{GOARCH?}
        ARCH_SWITCH -- "amd64" --> X86_CHECK{"kv < 4.18.0?"}
        ARCH_SWITCH -- "arm64" --> ARM_CHECK{"kv < 5.5.0?"}
        
        X86_CHECK -- "Yes" --> ERR_X86["Error: Unsupported x86_64 Kernel"]
        ARM_CHECK -- "Yes" --> ERR_ARM["Error: Unsupported aarch64 Kernel"]
        
        X86_CHECK -- "No" --> SUCCESS["Kernel Supported"]
        ARM_CHECK -- "No" --> SUCCESS
    end
```
Sources: [cli/cmd/env_detection.go:26-46](), [pkg/util/kernel/version.go:22-32]()

## Verified Distributions and Environments

While eCapture generally runs on any kernel meeting the version requirements, the following environments are verified via the CI/CD and E2E test suites:

*   **Ubuntu**: 20.04, 22.04, 24.04 (Standard and HWE kernels) [builder/init_env.sh:18-35]().
*   **Android**: Android 13, 14, 15, and 16 (GKI - Generic Kernel Image) [variables.mk:190-193]().
*   **Docker**: Ubuntu-based builder images [builder/Dockerfile:1-11]().

### Feature Parity Across Platforms
Due to differences in available libraries and kernel features, some probes are excluded on Android:

| Probe Module | Linux (x86/arm64) | Android (arm64) |
| :--- | :---: | :---: |
| `tls` (OpenSSL/BoringSSL) | ✅ | ✅ |
| `gotls` | ✅ | ✅ |
| `bash` | ✅ | ✅ |
| `zsh` | ✅ | ❌ |
| `gnutls` | ✅ | ❌ |
| `nspr` (NSS) | ✅ | ❌ |
| `mysqld` | ✅ | ❌ |
| `postgres` | ✅ | ❌ |

Sources: [variables.mk:215-227](), [README.md:95-103](), [CHANGELOG.md:98-101]()

## Implementation of Version Comparison

The kernel version is converted into a `LINUX_VERSION_CODE` format (a<<16 + b<<8 + c) to allow for simple numerical comparison [pkg/util/kernel/kernel_version.go:31-34]().

**Version Parsing and Comparison Flow**
```mermaid
sequenceDiagram
    participant U as Userspace (cli/cmd)
    participant K as pkg/util/kernel
    participant S as System (/proc/version)

    U->>K: HostVersion()
    K->>S: Read /proc/version or /proc/version_signature
    S-->>K: "Linux version 5.15.0-..."
    K->>K: KernelVersionFromReleaseString("5.15.0")
    Note right of K: (5 << 16) + (15 << 8) + 0 = 331520
    K-->>U: Version(331520)
    U->>U: Compare against VersionCode(4, 18, 0)
```
Sources: [pkg/util/kernel/kernel_version.go:31-64](), [pkg/util/kernel/version.go:45-49](), [cli/cmd/env_detection.go:28-40]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.golangci.yml](.golangci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [cli/cmd/env_detection.go](cli/cmd/env_detection.go)
- [cli/cmd/root.go](cli/cmd/root.go)
- [main.go](main.go)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)

</details>



The **Getting Started** guide serves as the entry point for new users to quickly deploy and run eCapture. This section covers the transition from a fresh environment to a successful plaintext capture session. eCapture leverages eBPF to intercept data at the library level (e.g., OpenSSL, Go crypto/tls), meaning it requires no CA certificates but does require specific kernel support and system privileges.

### Quick Deployment Overview

eCapture is distributed as a standalone ELF binary, a Docker image, and various package formats (RPM/DEB). Before running, the system must meet minimum kernel requirements: **Linux x86_64 >= 4.18** or **aarch64 >= 5.5** [cli/cmd/env_detection.go:26-46]().

**From Download to Capture**
```mermaid
graph TD
    subgraph "Preparation"
        A["Download Binary/Docker"] --> B["Check Kernel & Privileges"]
    end

    subgraph "Execution (cli/cmd/)"
        B --> C["rootCmd.Execute()"]
        C --> D["detectEnv() Check"]
        D --> E["Select Probe (tls/gotls/bash/...)"]
    end

    subgraph "Processing (pkg/event_processor/)"
        E --> F["EventProcessor.Serve()"]
        F --> G["IWorker Pipeline"]
        G --> H["Output (Text/Pcap/Keylog)"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:4px
```
Sources: [cli/cmd/root.go:130-137](), [cli/cmd/env_detection.go:66-78](), [pkg/event_processor/processor.go:64-87]()

---

### Installation and Environment

Getting started requires choosing the installation method that fits your environment. eCapture provides pre-built binaries for Linux and Android (GKI), as well as Docker images for containerized environments. 

*   **Pre-requisites**: A supported Linux kernel and necessary Linux Capabilities (CAP_BPF, CAP_PERFMON, etc.) or Root access [README.md:12-15](), [cli/cmd/env_detection.go:47-64]().
*   **Build Options**: Users can build from source using the provided `Makefile` which supports both CO-RE (Compile Once – Run Everywhere) and non-CO-RE modes [Makefile:4-15]().

For details, see [Installation and Prerequisites](#2.1).

---

### Security and Privileges

Because eCapture uses eBPF uprobes and kprobes, it operates with high privileges. On modern kernels (>=5.8), you can avoid using full `root` by granting specific capabilities.

*   **CAP_BPF**: Required to load eBPF programs [cli/cmd/env_detection.go:56-61]().
*   **CAP_SYS_ADMIN**: Required for older kernels or specific attachment types [cli/cmd/env_detection.go:58]().
*   **Docker**: Use `--privileged=true` or specific capability flags [README.md:67-70]().

For details, see [Minimum Privileges](#2.2).

---

### First Capture Example

The most common "Hello World" for eCapture is capturing HTTPS traffic from `curl`. By running `sudo ecapture tls`, the tool automatically discovers system OpenSSL libraries and begins streaming plaintext [README.md:74-90]().

**Typical First Run Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant E as eCapture (rootCmd)
    participant K as Kernel (eBPF)
    participant T as Target (e.g. curl)

    U->>E: sudo ecapture tls
    E->>E: detectEnv() [env_detection.go:66]
    E->>K: Load eBPF Programs [ebpfassets/]
    E->>K: Attach Uprobes to SSL_read/write
    U->>T: curl https://google.com
    T->>K: Call SSL_write()
    K->>E: Perf Event (Plaintext)
    E->>U: Print HTTP/2 Request [README.md:85]
```
Sources: [README.md:74-90](), [cli/cmd/root.go:130-137](), [pkg/event_processor/processor.go:89-107]()

For details, see [Quick Start (Run the First Example in 5 Minutes)](#2.3).

---

### Output Formats

eCapture supports multiple ways to consume the captured data, configured via CLI flags.

| Format | CLI Flag | Code Entity | Use Case |
| :--- | :--- | :--- | :--- |
| **Text** | `-m text` | `DefaultParser` | Human-readable terminal output [pkg/event_processor/iparser.go:117](). |
| **PcapNG** | `-m pcap` | `pcapwriter` | Wireshark analysis of plaintext traffic [README.md:120-132](). |
| **Keylog** | `-m keylog` | `Keylogger` | Decrypting external captures with Wireshark [README.md:133-148](). |
| **JSON/Proto**| `--eventaddr` | `pb.LogEntry` | Integration with remote collectors like eCaptureQ [cli/cmd/root.go:169](), [pkg/event_processor/iworker.go:213-226](). |

For details, see [Output Formats (text / pcap / keylog)](#2.4).

Sources: [README.md:114-152](), [cli/cmd/root.go:158-176](), [pkg/event_processor/iworker.go:174-227]()

---

# Page: Installation and Prerequisites

# Installation and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/go-c-cpp.yml](.github/workflows/go-c-cpp.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/Makefile.release](builder/Makefile.release)
- [builder/init_env.sh](builder/init_env.sh)
- [builder/rpmBuild.spec](builder/rpmBuild.spec)
- [functions.mk](functions.mk)
- [pkg/util/ebpf/bpf.go](pkg/util/ebpf/bpf.go)
- [pkg/util/ebpf/bpf_linux.go](pkg/util/ebpf/bpf_linux.go)
- [pkg/util/ebpf/bpf_test.go](pkg/util/ebpf/bpf_test.go)
- [pkg/util/kernel/kernel_version.go](pkg/util/kernel/kernel_version.go)
- [pkg/util/kernel/kernel_version_unsupport.go](pkg/util/kernel/kernel_version_unsupport.go)
- [pkg/util/kernel/version.go](pkg/util/kernel/version.go)
- [variables.mk](variables.mk)

</details>



This page describes the technical requirements and installation procedures for eCapture. It covers environment validation, prebuilt binary usage, package management, Docker deployment, and building from source.

## Prerequisites

eCapture leverages eBPF (Extended Berkeley Packet Filter) for non-intrusive capture. Consequently, it has strict requirements regarding the host operating system, kernel version, and process privileges.

### System Requirements

| Requirement | Specification |
| :--- | :--- |
| **Operating System** | Linux (x86_64, aarch64) or Android GKI [variables.mk:60-68]() |
| **Kernel (x86_64)** | 4.18 or above [variables.mk:107-107]() |
| **Kernel (aarch64)** | 5.5 or above [variables.mk:154-156]() |
| **Architecture** | x86_64 (amd64) or aarch64 (arm64) [variables.mk:147-166]() |
| **Privileges** | Root or specific Capabilities (`CAP_BPF`, `CAP_PERFMON`, `CAP_SYS_PTRACE`) |

### Kernel Configuration & BTF
eCapture supports **CO-RE** (Compile Once – Run Everywhere) via BTF (BPF Type Format). The system checks for BTF availability by looking for `/sys/kernel/btf/vmlinux` or scanning well-known kernel image locations [pkg/util/ebpf/bpf.go:29, 37-45, 108-115]().

If BTF is unavailable, eCapture can fall back to **non-CO-RE** mode, which requires kernel headers to be present at `/lib/modules/$(uname -r)/build` for on-the-fly compilation or use of pre-compiled bytecode matching the specific kernel version [variables.mk:180-184]().

**Required Kernel Configs:**
* `CONFIG_BPF=y`
* `CONFIG_UPROBES=y`
* `CONFIG_ARCH_SUPPORTS_UPROBES=y`
* `CONFIG_DEBUG_INFO_BTF=y` (Required for CO-RE mode)
Sources: [pkg/util/ebpf/bpf.go:32-36](), [pkg/util/ebpf/bpf_linux.go:30]()

---

## Installation Paths

### 1. Prebuilt Binaries (GitHub Releases)
The primary distribution method is via GitHub Releases. Binaries are provided for both `x86_64` and `arm64` architectures, including specialized builds for Android.
* **Standard Linux**: `ecapture-vX.Y.Z-linux-amd64.tar.gz`
* **Android**: `ecapture-vX.Y.Z-android-arm64.tar.gz`
Sources: [builder/Makefile.release:102-112](), [.github/workflows/release.yml:100-109]()

### 2. Package Managers (DEB/RPM)
eCapture provides native packages for Debian/Ubuntu and RHEL/CentOS distributions.
* **DEB**: Built using `dpkg-deb`. Installs the binary to `/usr/local/bin/ecapture` and sets up the control file with version and architecture metadata [builder/Makefile.release:141-157]().
* **RPM**: Built via `rpmbuild` using the provided spec file. It includes a `%post` script to notify the user of the installation path [builder/rpmBuild.spec:39-51]().

### 3. Docker Deployment
A Docker image is available for isolated execution. The container must be run with `--privileged` to allow eBPF program loading into the host kernel.
```bash
docker pull gojue/ecapture:latest
docker run --rm --privileged=true --net=host gojue/ecapture tls
```
The Dockerfile uses a multi-stage build: an Ubuntu-based `ecapture_builder` stage with full toolchains and a lightweight Alpine-based `ecapture` stage for the final runtime [builder/Dockerfile:1-39]().

### 4. Building From Source
Building requires Go 1.24+ and Clang/LLVM 14+. The project provides an initialization script `builder/init_env.sh` to automate toolchain setup on Ubuntu [builder/init_env.sh:1-106]().

**Build Commands:**
* **CO-RE (Default)**: `make`
* **Non-CO-RE**: `make nocore`
* **Android**: `make android`
Sources: [.github/workflows/go-c-cpp.yml:40-67](), [variables.mk:1-20]()

---

## Environment Detection Logic

eCapture performs automated checks before probe initialization to ensure the environment can support eBPF operations.

### Logic Flow: Environment Validation
```mermaid
graph TD
    subgraph "Userspace Entry"
        START["CLI Start"] --> DETECT["ebpf.IsEnableBPF()"]
    end

    subgraph "Kernel Config Check"
        DETECT --> GET_CONF["GetSystemConfig()"]
        GET_CONF --> SEARCH["Search /proc/config.gz, /boot/config"]
        SEARCH --> VALIDATE["Check CONFIG_BPF, CONFIG_UPROBES"]
    end

    subgraph "BTF/CO-RE Check"
        START --> BTF_CHECK["ebpf.IsEnableBTF()"]
        BTF_CHECK --> BTF_FILE["Check /sys/kernel/btf/vmlinux"]
        BTF_FILE -- "Missing" --> VMLINUX["Scan /boot/vmlinux-$(uname -r)"]
    end

    subgraph "Container Detection"
        START --> CONT["ebpf.IsContainer()"]
        CONT --> CGROUP["Check /proc/1/cgroup"]
        CONT --> SCHED["Check /proc/1/sched"]
    end
```
Sources: [pkg/util/ebpf/bpf.go:89-143, 172-191](), [pkg/util/ebpf/bpf_linux.go:48-80]()

---

## Technical Implementation of Installation

### Cross-Compilation Data Flow
eCapture supports cross-compiling for different architectures (e.g., building arm64 binaries on x86_64). This is managed via `variables.mk` and `functions.mk`.

**Build Architecture Resolution**
```mermaid
sequenceDiagram
    participant Make as Makefile
    participant Vars as variables.mk
    participant Go as Go Toolchain
    participant Clang as LLVM/Clang

    Make->>Vars: CROSS_ARCH=arm64
    Vars->>Vars: Set CMD_CC_PREFIX=aarch64-linux-gnu-
    Vars->>Vars: Set GOARCH=arm64
    Vars->>Vars: Set LINUX_ARCH=arm64
    Make->>Clang: Compile BPF (target aarch64)
    Make->>Go: go build (GOARCH=arm64, CC=aarch64-gcc)
    Go-->>Make: ecapture (ELF 64-bit LSB shared object, ARM aarch64)
```
Sources: [variables.mk:111-137, 147-153](), [functions.mk:47-54]()

### Troubleshooting Common Issues

| Symptom | Root Cause | Resolution |
| :--- | :--- | :--- |
| `failed to load BPF: BTF not found` | Kernel lacks BTF support and CO-RE build used. | Use `make nocore` or provide BTF via `--btf` [pkg/util/ebpf/bpf.go:89-98](). |
| `permission denied` | Missing root or Capabilities. | Run with `sudo` or check `CAP_BPF` [pkg/util/ebpf/bpf_test.go:101-111](). |
| `kernel version too low` | Kernel < 4.18 (x86) or < 5.5 (arm). | Upgrade kernel or use supported distro [variables.mk:154-156](). |
| `failed to find symbol` | Target binary is stripped or uses unknown library version. | Ensure symbols are present or check if the library version is supported [variables.mk:189-212](). |

Sources: [pkg/util/ebpf/bpf.go:146-170](), [pkg/util/ebpf/bpf_test.go:22-71]()

---

# Page: Minimum Privileges

# Minimum Privileges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.golangci.yml](.golangci.yml)
- [README-zh_Hans.md](README-zh_Hans.md)
- [SECURITY.md](SECURITY.md)
- [cli/cmd/env_detection.go](cli/cmd/env_detection.go)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [pkg/util/ebpf/bpf.go](pkg/util/ebpf/bpf.go)
- [pkg/util/ebpf/bpf_linux.go](pkg/util/ebpf/bpf_linux.go)
- [pkg/util/ebpf/bpf_test.go](pkg/util/ebpf/bpf_test.go)

</details>



eCapture requires elevated privileges to load eBPF programs, attach uprobes to userspace libraries, and intercept network traffic. This page details the specific Linux Capabilities required for different operation modes and kernel versions, providing configuration examples for host and containerized deployments.

## Capability Requirements by Kernel Version

The Linux kernel has evolved to provide more fine-grained control over eBPF and monitoring features. eCapture adapts its requirements based on the host's kernel version.

### Modern Kernels (>= 5.8)
Starting with Linux 5.8, BPF-related operations were decoupled from the broad `CAP_SYS_ADMIN` capability. For these kernels, eCapture can run with a more restricted set:

| Capability | Purpose |
| :--- | :--- |
| `CAP_BPF` | Allows loading and managing eBPF programs. |
| `CAP_PERFMON` | Allows creating perf events and reading perf buffers used for data output. |
| `CAP_SYS_PTRACE` | Required to access target process memory maps (reading `/proc/<pid>/maps`). |
| `CAP_NET_ADMIN` | **Required only for pcapng mode** to attach TC (Traffic Control) classifiers. |

### Legacy Kernels (< 5.8)
On older kernels, the fine-grained `CAP_BPF` and `CAP_PERFMON` do not exist. These operations are bundled into `CAP_SYS_ADMIN`.

| Capability | Purpose |
| :--- | :--- |
| `CAP_SYS_ADMIN` | Encompasses BPF loading and perf event management. |
| `CAP_SYS_PTRACE` | Required for process memory map discovery. |
| `CAP_NET_ADMIN` | **Required only for pcapng mode**. |

### Summary Matrix
The following table summarizes the minimum set required for each capture mode:

| eCapture Mode | Kernel >= 5.8 | Kernel < 5.8 |
| :--- | :--- | :--- |
| `text` | `CAP_BPF` + `CAP_PERFMON` + `CAP_SYS_PTRACE` | `CAP_SYS_ADMIN` + `CAP_SYS_PTRACE` |
| `keylog` | `CAP_BPF` + `CAP_PERFMON` + `CAP_SYS_PTRACE` | `CAP_SYS_ADMIN` + `CAP_SYS_PTRACE` |
| `pcapng` | `CAP_BPF` + `CAP_PERFMON` + `CAP_SYS_PTRACE` + `CAP_NET_ADMIN` | `CAP_SYS_ADMIN` + `CAP_SYS_PTRACE` + `CAP_NET_ADMIN` |

Sources: [docs/minimum-privileges.md:7-34](), [cli/cmd/env_detection.go:47-64]()

---

## Runtime Privilege Detection

At startup, eCapture performs environment detection to ensure it has the necessary permissions to function. This logic is primarily handled in `cli/cmd/env_detection.go`.

### Privilege Check Flow
The `detectBpfCap` function uses the `unix.Capget` system call to inspect the process's permitted capability set.

1.  It checks for `CAP_BPF` (for kernels >= 5.8).
2.  It falls back to checking `CAP_SYS_ADMIN`.
3.  If neither is present, it returns an error and prevents the tool from starting.

### Capability Detection Logic
```mermaid
graph TD
    Start["detectEnv()"] --> Kernel["detectKernel()"]
    Kernel --> BPF["detectBpfCap()"]
    BPF --> CapGet["unix.Capget()"]
    CapGet --> Check58{"Has CAP_BPF?"}
    Check58 -- No --> CheckLegacy{"Has CAP_SYS_ADMIN?"}
    Check58 -- Yes --> Success["Privilege Check Passed"]
    CheckLegacy -- Yes --> Success
    CheckLegacy -- No --> Error["Error: Insufficient Privileges"]
```
Sources: [cli/cmd/env_detection.go:47-78]()

---

## Configuration Examples

### Host Deployment (setcap)
Using `setcap` allows you to grant specific capabilities to the eCapture binary so that it can be executed by non-root users.

**For Kernel >= 5.8 (Text/Keylog mode):**
```bash
sudo setcap 'cap_bpf,cap_perfmon,cap_sys_ptrace=eip' /usr/local/bin/ecapture
```

**For Kernel >= 5.8 (Pcapng mode):**
```bash
sudo setcap 'cap_bpf,cap_perfmon,cap_net_admin,cap_sys_ptrace=eip' /usr/local/bin/ecapture
```

**Verification:**
```bash
getcap /usr/local/bin/ecapture
```
Sources: [docs/minimum-privileges.md:45-73]()

### Container Deployment (Docker)
While `--privileged=true` is the easiest way to run eCapture in Docker, it is insecure for production. Use `--cap-add` to provide only what is needed.

**Example for Kernel >= 5.8:**
```bash
docker run --rm \
  --cap-add=BPF \
  --cap-add=PERFMON \
  --cap-add=NET_ADMIN \
  --cap-add=SYS_PTRACE \
  --pid=host \
  --net=host \
  -v /sys/kernel/debug:/sys/kernel/debug:ro \
  -v /sys/fs/bpf:/sys/fs/bpf \
  gojue/ecapture:latest tls
```
*   `--pid=host`: Required to find and attach uprobes to processes in the host namespace.
*   `--net=host`: Required for `pcapng` mode to see host network interfaces.
*   `/sys/kernel/debug`: Access to debugfs for uprobe registration.

Sources: [docs/minimum-privileges.md:75-119](), [docs/defense-detection.md:117-137]()

### Kubernetes SecurityContext
For Kubernetes deployments, configure the `securityContext` in your Pod specification:

```yaml
securityContext:
  capabilities:
    add:
      - BPF
      - PERFMON
      - NET_ADMIN
      - SYS_PTRACE
```
*Note: Ensure the underlying node kernel version supports these capabilities.*

---

## Implementation Details: Privilege & Environment Checks

The environment detection logic bridges the gap between the user's CLI command and the kernel's eBPF subsystem.

### Entity Relationship Diagram
This diagram maps the CLI detection logic to the underlying system calls and utility functions.

```mermaid
erDiagram
    CLI_CMD ||--|| ENV_DETECTION : "triggers"
    ENV_DETECTION ||--|| KERNEL_UTIL : "calls HostVersion()"
    ENV_DETECTION ||--|| UNIX_SYS : "calls Capget()"
    KERNEL_UTIL {
        string Release
        uint32 VersionCode
    }
    UNIX_SYS {
        uint32 CAP_BPF
        uint32 CAP_SYS_ADMIN
    }
    ENV_DETECTION {
        function detectKernel
        function detectBpfCap
    }
```

### Key Functions
*   `detectKernel()`: Checks if the architecture is `amd64` (>= 4.18) or `arm64` (>= 5.5). [cli/cmd/env_detection.go:26-46]()
*   `detectBpfCap()`: Performs bitmask comparisons on the `Permitted` capability set returned by the kernel. [cli/cmd/env_detection.go:47-64]()
*   `IsContainer()`: Utility to determine if eCapture is running inside a container by checking `/proc/1/cgroup` and `/proc/1/sched`. [pkg/util/ebpf/bpf.go:173-191]()

Sources: [cli/cmd/env_detection.go:1-78](), [pkg/util/ebpf/bpf.go:173-253]()

---

# Page: Quick Start (Run the First Example in 5 Minutes)

# Quick Start (Run the First Example in 5 Minutes)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README-zh_Hans.md](README-zh_Hans.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/root.go](cli/cmd/root.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [main.go](main.go)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)

</details>



This guide provides a hands-on walkthrough for running your first capture with eCapture. We will focus on the most common use case: capturing plaintext TLS traffic from `curl` using the `tls` probe.

## 1. Launching eCapture

The simplest way to start is using the `tls` module in `text` mode. This mode automatically detects OpenSSL/BoringSSL libraries and prints decrypted traffic directly to your terminal.

**Command:**
```shell
sudo ecapture tls
```

### What happens under the hood?
When you run this command, eCapture performs the following steps:
1. **Library Discovery**: It searches `/etc/ld.so.conf` and common paths to locate `libssl.so` [README.md:108-110]().
2. **eBPF Loading**: It loads eBPF bytecode (e.g., `openssl_3_0_x_bpf_core.o`) into the kernel [cli/cmd/tls.go:79]().
3. **Uprobe Attachment**: It attaches uprobes to `SSL_read` and `SSL_write` functions within the detected library.

### System Interaction Diagram
The following diagram illustrates the data flow from the target application to your terminal.

**eCapture TLS Capture Data Flow**
```mermaid
graph TD
    subgraph "User Space (Target)"
        A["curl / wget / nginx"] -- "SSL_write()" --> B["OpenSSL (libssl.so)"]
        B -- "SSL_read()" --> A
    end

    subgraph "Kernel Space (eBPF)"
        B -- "Uprobe Hook" --> C["eBPF Probe (kern/openssl_kern.c)"]
        C -- "perf_event_output()" --> D["Perf Buffer"]
    end

    subgraph "User Space (eCapture)"
        D -- "Poll" --> E["EventProcessor (pkg/event_processor/processor.go)"]
        E -- "UUID Affinity" --> F["eventWorker (pkg/event_processor/iworker.go)"]
        F -- "IParser (HTTP/1.1 or HTTP/2)" --> G["Stdout / File / Network"]
    end
```
**Sources:** [pkg/event_processor/processor.go:64-87](), [pkg/event_processor/iworker.go:229-244](), [cli/cmd/tls.go:29-48]()

---

## 2. Generating Traffic

Open a second terminal and perform an HTTPS request. eCapture will intercept the plaintext before it is encrypted (for egress) or after it is decrypted (for ingress).

**Example Commands:**
* **curl**: `curl https://www.google.com`
* **wget**: `wget https://www.google.com`

### Expected Output Format
You will see output similar to this in your eCapture terminal:

```text
INF module started successfully. moduleName=EBPFProbeOPENSSL
UUID:233851_233851_curl_5_1_172.16.71.1:51837, Name:HTTPRequest, Type:1, Length:84
GET / HTTP/1.1
Host: www.google.com
User-Agent: curl/7.74.0
Accept: */*
```
**Sources:** [README.md:80-90](), [pkg/event_processor/iworker.go:195-212]()

---

## 3. Filtering by Process (PID)

In production environments, capturing all system-wide TLS traffic is noisy. Use the `--pid` flag to isolate a specific process.

**Example: Capture only a specific Nginx instance**
1. Find the PID: `ps aux | grep nginx`
2. Run eCapture:
```shell
sudo ecapture tls --pid 1234
```
**Note:** On kernels < 5.2, eCapture will warn you if PID filtering is requested but might be silently ignored by the eBPF subsystem [CHANGELOG.md:7]().

---

## 4. Target-Specific Examples

| Target | Command Example | Key Flags |
| :--- | :--- | :--- |
| **Standard Tools** | `sudo ecapture tls` | Uses default `libssl` search [cli/cmd/tls.go:51]() |
| **Go Binaries** | `sudo ecapture gotls --elfpath=/path/to/binary` | Requires `--elfpath` for Go symbols [cli/cmd/gotls.go:46]() |
| **GnuTLS (wget)** | `sudo ecapture gnutls` | Targets GnuTLS instead of OpenSSL [cli/cmd/gnutls.go:34]() |
| **Custom Library** | `sudo ecapture tls --libssl=/opt/openssl/lib/libssl.so` | Manual path override [cli/cmd/tls.go:51]() |

### Code Entity Association
This diagram maps the CLI subcommands to their respective implementation configurations and factory types.

**CLI to Probe Mapping**
```mermaid
graph LR
    subgraph "CLI Layer (cli/cmd/)"
        T["tls.go"] -- "RunE" --> R["runProbe()"]
        G["gotls.go"] -- "RunE" --> R
        N["gnutls.go"] -- "RunE" --> R
    end

    subgraph "Factory & Config (internal/)"
        R -- "factory.ProbeTypeOpenSSL" --> P1["opensslProbe.NewConfig()"]
        R -- "factory.ProbeTypeGoTLS" --> P2["gotlsProbe.NewConfig()"]
        R -- "factory.ProbeTypeGnuTLS" --> P3["gnutlsProbe.NewConfig()"]
    end

    subgraph "Core Logic"
        P1 --> B["BaseConfig (internal/config/config.go)"]
        P2 --> B
        P3 --> B
    end
```
**Sources:** [cli/cmd/tls.go:26-32](), [cli/cmd/gotls.go:26-32](), [cli/cmd/gnutls.go:29-36](), [cli/cmd/root.go:79-86]()

---

## 5. Quick Troubleshooting

* **Permission Denied**: Ensure you are using `sudo`. eCapture requires `CAP_SYS_ADMIN` or `CAP_BPF` [README.md:14]().
* **Empty Output**: 
    * Verify the application is actually using a supported library (OpenSSL, BoringSSL, GnuTLS, NSS, or Go TLS).
    * If the binary is statically linked, use the `--libssl` flag pointing to the binary itself [README.md:112]().
* **Kernel Support**: Ensure your kernel is >= 4.18 (x86_64) or >= 5.5 (aarch64) [README.md:13]().

**Sources:** [README.md:13-15](), [cli/cmd/tls.go:33-45]()

---

# Page: Output Formats (text / pcap / keylog)

# Output Formats (text / pcap / keylog)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/root.go](cli/cmd/root.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [internal/output/writers/file_writer.go](internal/output/writers/file_writer.go)
- [internal/output/writers/pcap_writer.go](internal/output/writers/pcap_writer.go)
- [internal/probe/base/handlers/pcap_handler.go](internal/probe/base/handlers/pcap_handler.go)
- [kern/common.h](kern/common.h)
- [kern/ecapture.h](kern/ecapture.h)
- [kern/tc.h](kern/tc.h)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)

</details>



eCapture provides three distinct output modes to support different analysis workflows: direct plaintext viewing (**text**), full packet capture for network analysis (**pcap/pcapng**), and TLS session key extraction (**keylog**). These modes are powered by a userspace pipeline that transforms eBPF kernel events into structured data.

## 1. Capture Modes Overview

The capture mode is controlled via the `-m` or `--model` flag, available in most probes including `tls`, `gotls`, `gnutls`, and `nspr`.

| Mode | Flag | Description | Output Target |
| :--- | :--- | :--- | :--- |
| **Text** | `-m text` | Default mode. Decodes TLS/SSL buffers into plaintext strings. | Stdout / File / TCP / WS |
| **PCAP/NG** | `-m pcap` | Captures raw network packets via TC (Traffic Control) and associates them with process info. | `.pcapng` file |
| **Keylog** | `-m keylog` | Extracts TLS Master Secrets in NSS Key Log format for external decryption. | `.log` file |

**Sources:** [cli/cmd/tls.go:53-55](), [cli/cmd/gotls.go:50-51](), [cli/cmd/gnutls.go:53-55]()

---

## 2. Text Mode Implementation

Text mode is the default behavior. It utilizes the `EventProcessor` and `IWorker` infrastructure to reassemble fragmented eBPF events into readable protocol streams.

### Data Flow: Kernel to Text
1.  **Kernel Hook**: eBPF programs (e.g., `SSL_write`) copy data to a perf buffer [kern/common.h:39-43]().
2.  **Dispatch**: The `EventProcessor.dispatch` function receives the event and assigns it to an `IWorker` based on a unique UUID (PID + UID + Connection Tuple) [pkg/event_processor/processor.go:89-97]().
3.  **Parsing**: The `eventWorker` uses `NewParser` to identify the protocol (HTTP/1.1, HTTP/2, etc.) [pkg/event_processor/iparser.go:85-115]().
4.  **Encoding**: If the global `--hex` flag is set, data is encoded as hex strings [pkg/event_processor/iworker.go:191-193](). Otherwise, it is printed as plaintext.
5.  **Truncation**: Output can be limited using the `-t` or `--tsize` flag [cli/cmd/root.go:172](), which triggers `ew.payload.Truncate` in the worker [pkg/event_processor/iworker.go:235-241]().

**Text Mode Logic Diagram**
```mermaid
graph LR
    subgraph "Code Entity Space"
        K["kern/common.h"] -- "perf_event" --> EP["pkg/event_processor/EventProcessor"]
        EP -- "dispatch()" --> EW["pkg/event_processor/eventWorker"]
        EW -- "NewParser()" --> P["pkg/event_processor/IParser"]
        P -- "Display()" --> Out["Stdout / Logger"]
    end

    subgraph "Logic"
        P --> H{isHex?}
        H -- "Yes" --> Hex["hex.Dump()"]
        H -- "No" --> Plain["CToGoString()"]
    end
```
**Sources:** [pkg/event_processor/processor.go:89-107](), [pkg/event_processor/iworker.go:174-227](), [pkg/event_processor/iparser.go:152-161]()

---

## 3. PCAP / PCAPNG Mode

PCAP mode provides a Wireshark-compatible capture by combining eBPF TC (Traffic Control) probes with process metadata.

### Implementation Mechanism
*   **TC Classifier**: eCapture attaches eBPF programs to the network interface's ingress/egress hooks [cli/cmd/tls.go:56]().
*   **Packet Capture**: The `capture_packets` function in the kernel reads packet data and stores it in `skb_events` [kern/tc.h:136-200]().
*   **Metadata Association**: It uses a `network_map` to link network tuples (IP/Port) to process context (PID/Comm) [kern/tc.h:73-79]().
*   **Writer**: The userspace `PcapHandler` receives these packets and writes them using the `pcapng` format, allowing Wireshark to display the process name for each packet.

**Note**: This mode requires `CAP_NET_ADMIN` privileges as it interacts with network interfaces [cli/cmd/tls.go:33-36]().

**Sources:** [kern/tc.h:58-79](), [kern/tc.h:136-200](), [cli/cmd/tls.go:33-40]()

---

## 4. Keylog Mode

Keylog mode is specifically for TLS decryption. It captures the `ClientRandom` and `MasterSecret` (or equivalent secrets in TLS 1.3) from the memory of the target process.

*   **Format**: The output follows the standard **NSS Key Log Format**.
*   **Usage**: The resulting file can be loaded into Wireshark under `Preferences -> Protocols -> TLS -> (Pre)-Master-Secret log filename`.
*   **Probes**: Supported by `tls` (OpenSSL/BoringSSL), `gotls`, `gnutls`, and `nss` [cli/cmd/tls.go:54](), [cli/cmd/gotls.go:51]().

**CLI Example:**
```bash
# Capture keys to a specific file
ecapture tls -m keylog -k /tmp/openssl.keys
```

**Sources:** [cli/cmd/tls.go:39-40](), [cli/cmd/gotls.go:36-37]()

---

## 5. Output Encoders and Targets

eCapture decouples the **Encoder** (how data is formatted) from the **Writer** (where data is sent).

### Encoders
1.  **Plain/Hex**: Standard text output for human consumption [pkg/event_processor/iparser.go:158-160]().
2.  **JSON**: Used when forwarding events to external systems.
3.  **Protobuf**: Used by the `eCaptureQ` WebSocket interface for high-performance streaming [pkg/event_processor/iworker.go:213-225]().

### Targets (Writers)
The target is determined by the `--logaddr` and `--eventaddr` flags [cli/cmd/root.go:168-169]().

| Target Type | Prefix Example | Code Entity |
| :--- | :--- | :--- |
| **Stdout** | (Default) | `os.Stdout` |
| **File** | `/tmp/ecapture.log` | `file_writer.go` |
| **TCP** | `tcp://127.0.0.1:8080` | `net.Conn` |
| **WebSocket** | `ws://127.0.0.1:8090` | `pkg/util/ws` |

**Output Pipeline Architecture**
```mermaid
graph TD
    subgraph "Event Source"
        E["IEventStruct"]
    end

    subgraph "Encoder Layer"
        E --> P["Plain Encoder"]
        E --> J["JSON Encoder"]
        E --> PB["Protobuf Encoder (pb.LogEntry)"]
    end

    subgraph "Writer Layer (Targets)"
        P --> Std["Stdout"]
        J --> File["File (with Rotation)"]
        PB --> WS["WebSocket (eCaptureQ)"]
        P --> TCP["TCP Socket"]
    end

    style E fill:none
    style Std fill:none
    style File fill:none
    style WS fill:none
    style TCP fill:none
```
**Sources:** [cli/cmd/root.go:66-71](), [cli/cmd/root.go:168-170](), [pkg/event_processor/iworker.go:197-226](), [pkg/event_processor/processor.go:204-213]()

---

# Page: Probe Reference

# Probe Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [cli/cmd/bash.go](cli/cmd/bash.go)
- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/mysqld.go](cli/cmd/mysqld.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/postgres.go](cli/cmd/postgres.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [main.go](main.go)

</details>



The eCapture engine operates by deploying various specialized probes that instrument user-space libraries and kernel-space network stacks. Each probe is designed to hook into specific function symbols (uprobes) or kernel tracepoints (kprobes/TC) to extract plaintext data, cryptographic keys, or system activity. This page serves as a high-level index for all available probes in eCapture.

## Architecture Overview

Probes in eCapture follow a standardized lifecycle managed by the `internal/factory` and `internal/probe` packages. Each probe implements the standardized architecture migrated in v2.0.0 [CHANGELOG.md:97-106](), which defines methods for initialization, starting, and event dispatching.

### Probe Interaction Diagram

The following diagram illustrates how the CLI interacts with the Probe Factory to instantiate and run different probe types, mapping CLI commands to internal code entities.

```mermaid
graph TD
    subgraph "CLI Space (cli/cmd/)"
        ROOT["root.go:rootCmd"] -- "runProbe()" --> RUN["root.go:runProbe()"]
        TLS["tls.go:opensslCmd"] -. "factory.ProbeTypeOpenSSL" .-> RUN
        GOTLS["gotls.go:gotlsCmd"] -. "factory.ProbeTypeGoTLS" .-> RUN
        BASH["bash.go:bashCmd"] -. "factory.ProbeTypeBash" .-> RUN
    end

    subgraph "Code Entity Space (internal/)"
        RUN -- "factory.New()" --> FACT["factory.ProbeFactory"]
        FACT -- "Instantiates" --> PROBE_IF["domain.Probe Interface"]
        
        PROBE_IF <|-- E["openssl.Probe"]
        PROBE_IF <|-- F["gotls.Probe"]
        PROBE_IF <|-- G["gnutls.Probe / nspr.Probe"]
        PROBE_IF <|-- H["bash.Probe / mysql.Probe"]
    end

    subgraph "Target Space (Shared Libs / Binaries)"
        E -- "SSL_read/write" --> I["libssl.so / libcrypto.so"]
        F -- "crypto/tls" --> J["Go Binary"]
        G -- "gnutls_record_recv" --> K["libgnutls.so / libnspr4.so"]
        H -- "readline / dispatch_command" --> L["/bin/bash / mysqld"]
    end
```

**Sources:**
* [cli/cmd/tls.go:79-79]() - Execution of OpenSSL probe via `runProbe`.
* [cli/cmd/gotls.go:72-72]() - Execution of GoTLS probe via `runProbe`.
* [internal/factory/factory.go:25-50]() - Probe registration and creation logic.

---

## 3.1 TLS/SSL Plaintext Capture (OpenSSL / BoringSSL)

The `tls` probe targets the widely used OpenSSL and BoringSSL libraries. It is the primary module for capturing HTTPS traffic from tools like `curl`, `wget`, and web servers like `nginx`.

*   **Mechanism:** Hooks `SSL_read` and `SSL_write` for plaintext and extracts secrets for pcapng output [cli/cmd/tls.go:32-41]().
*   **Key Features:** Automatic library discovery, support for OpenSSL 1.0.x/1.1.x/3.x, and specific optimizations for Android BoringSSL [README.md:103-104]().
*   **Modes:** `text`, `pcap/pcapng`, and `keylog` [cli/cmd/tls.go:53-55]().

For details, see [TLS/SSL Plaintext Capture (OpenSSL / BoringSSL)](#3.1).

**Sources:**
* [cli/cmd/tls.go:29-48]() - OpenSSL command definition and usage.
* [README.md:106-114]() - OpenSSL module overview and search logic.

---

## 3.2 GoTLS Capture

The `gotls` probe is specifically designed for Go binaries. Since Go statically links its standard library (`crypto/tls`), this probe uses symbol table lookups to locate internal functions.

*   **Mechanism:** Instruments Go's internal TLS functions, handling both register-based (Go 1.17+) and stack-based ABIs [README.md:39-39]().
*   **Key Features:** Extraction of `tls.Conn` file descriptors for connection tuple support [CHANGELOG.md:77-78]().
*   **Requirements:** Requires the ELF path to the Go binary via `--elfpath` [cli/cmd/gotls.go:46-46]().

For details, see [GoTLS Capture](#3.2).

**Sources:**
* [cli/cmd/gotls.go:28-43]() - GoTLS command definition and examples.
* [CHANGELOG.md:108-108]() - Standardized architecture migration for GoTLS.

---

## 3.3 GnuTLS Capture

The `gnutls` probe targets applications using the GnuTLS library, common in many Linux distributions and available on Android via Termux [cli/cmd/gnutls.go:32-47]().

*   **Mechanism:** Hooks into library-specific read/write functions and supports keylog output for external decryption [README.md:98-98]().
*   **Configuration:** Allows manual specification of the library path via `--gnutls` [cli/cmd/gnutls.go:52-52]().

For details, see [GnuTLS Capture](#3.3).

**Sources:**
* [cli/cmd/gnutls.go:33-49]() - GnuTLS command definition.
* [internal/factory/factory.go:30-30]() - Registration of `ProbeTypeGnuTLS`.

---

## 3.4 NSS / NSPR Capture

The `nspr` (or `nss`) probe targets the Netscape Portable Runtime library, used by Firefox and some configurations of `curl`.

*   **Mechanism:** Hooks `PR_Read` and `PR_Write` within the NSPR library [README.md:101-101]().
*   **Key Features:** Automatic discovery of `libnspr4.so` [cli/cmd/nss.go:38-38]().

For details, see [NSS / NSPR Capture](#3.4).

**Sources:**
* [cli/cmd/nss.go:30-42]() - NSPR command definition.
* [internal/factory/factory.go:31-31]() - Registration of `ProbeTypeNSPR`.

---

## 3.5 Database Traffic Capture (MySQL / PostgreSQL)

These probes provide auditing for database queries before they are processed by the server.

### Database Probe Mapping

| Probe Type | Internal Constant | Target Binary | Hooked Function |
| :--- | :--- | :--- | :--- |
| **MySQL** | `factory.ProbeTypeMySQL` | `mysqld` | `dispatch_command` |
| **Postgres** | `factory.ProbeTypePostgres` | `postgres` | `exec_simple_query` |

*   **MySQL:** Supports versions 5.6, 5.7, 8.0, and MariaDB [cli/cmd/mysqld.go:33-35]().
*   **Postgres:** Supports PostgreSQL 10+ [cli/cmd/postgres.go:32-32]().

For details, see [Database Traffic Capture (MySQL / PostgreSQL)](#3.5).

**Sources:**
* [cli/cmd/mysqld.go:27-46]() - MySQL configuration and flags.
* [cli/cmd/postgres.go:27-42]() - Postgres configuration and flags.

---

## 3.6 Shell Auditing (Bash / Zsh)

Used for host security auditing, these probes capture shell commands as they are entered.

*   **Mechanism:** Hooks the `readline` function (for Bash) or equivalent line-buffer functions to capture the raw command string [README.md:96-97]().
*   **Key Features:** Auto-finds the shell path from the environment [cli/cmd/bash.go:30-31]().

For details, see [Shell Auditing (Bash / Zsh)](#3.6).

**Sources:**
* [cli/cmd/bash.go:27-39]() - Bash command definition.
* [internal/factory/factory.go:32-33]() - Registration of `ProbeTypeBash` and `ProbeTypeZsh`.

---

## Network Correlation (TC)

While not a standalone subcommand, the Traffic Control (TC) layer is utilized by TLS probes (OpenSSL, GoTLS, GnuTLS) to associate encrypted network packets with plaintext data [cli/cmd/tls.go:33-33]().

```mermaid
flowchart LR
    subgraph "Kernel Space"
        TC_PROG["TC BPF Program"]
        UPROBE_PROG["Uprobe BPF Program"]
        MAP[("Bpf Maps")]
    end

    UPROBE_PROG -- "Write Plaintext" --> MAP
    TC_PROG -- "Read/Correlate" --> MAP
    MAP -- "Perf/Ring Buffer" --> USER["Userspace Dispatcher"]
```

*   **Implementation:** Attaches to network interfaces (e.g., `eth0`, `wlan0`) via the `--ifname` or `-i` flag [cli/cmd/tls.go:56-56]().
*   **Filtering:** Supports BPF filter expressions (e.g., `tcp port 443`) for precise capture [cli/cmd/tls.go:36-36]().

**Sources:**
* [cli/cmd/tls.go:56-56]() - Interface selection flag.
* [cli/cmd/gotls.go:52-52]() - TC support in GoTLS.

---

# Page: TLS/SSL Plaintext Capture (OpenSSL / BoringSSL)

# TLS/SSL Plaintext Capture (OpenSSL / BoringSSL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [internal/probe/bash/bash_probe.go](internal/probe/bash/bash_probe.go)
- [internal/probe/mysql/mysql_probe.go](internal/probe/mysql/mysql_probe.go)
- [internal/probe/openssl/openssl_probe.go](internal/probe/openssl/openssl_probe.go)
- [internal/probe/postgres/postgres_probe.go](internal/probe/postgres/postgres_probe.go)
- [internal/probe/zsh/zsh_probe.go](internal/probe/zsh/zsh_probe.go)
- [kern/boringssl_a_13_kern.c](kern/boringssl_a_13_kern.c)
- [kern/boringssl_a_14_kern.c](kern/boringssl_a_14_kern.c)
- [kern/boringssl_a_15_kern.c](kern/boringssl_a_15_kern.c)
- [kern/boringssl_a_16_kern.c](kern/boringssl_a_16_kern.c)
- [kern/boringssl_masterkey.h](kern/boringssl_masterkey.h)
- [kern/boringssl_na_kern.c](kern/boringssl_na_kern.c)
- [kern/openssl.h](kern/openssl.h)
- [kern/openssl_1_0_2a_kern.c](kern/openssl_1_0_2a_kern.c)
- [kern/openssl_1_1_0a_kern.c](kern/openssl_1_1_0a_kern.c)
- [kern/openssl_1_1_1a_kern.c](kern/openssl_1_1_1a_kern.c)
- [kern/openssl_1_1_1b_kern.c](kern/openssl_1_1_1b_kern.c)
- [kern/openssl_1_1_1d_kern.c](kern/openssl_1_1_1d_kern.c)
- [kern/openssl_1_1_1j_kern.c](kern/openssl_1_1_1j_kern.c)
- [kern/openssl_3_0_0_kern.c](kern/openssl_3_0_0_kern.c)
- [kern/openssl_masterkey.h](kern/openssl_masterkey.h)
- [kern/openssl_masterkey_3.0.h](kern/openssl_masterkey_3.0.h)
- [utils/boringssl_android_offset.sh](utils/boringssl_android_offset.sh)
- [utils/boringssl_non_android_offset.sh](utils/boringssl_non_android_offset.sh)
- [utils/ecapture.lua](utils/ecapture.lua)

</details>



The OpenSSL/BoringSSL probe is a core component of eCapture designed to intercept plaintext data and TLS master secrets from processes using OpenSSL or its derivatives (like BoringSSL on Android). It utilizes eBPF uprobes to hook into specific function symbols within the target library's memory space, enabling the capture of encrypted traffic before encryption (on write) and after decryption (on read) without requiring CA certificates.

## Architecture and Data Flow

The probe operates by attaching uprobes to the `SSL_read` and `SSL_write` functions. It manages state across function entry and return using eBPF maps to correlate buffer addresses with their eventual return lengths.

### Data Capture Logic
1.  **Entry Probe**: When `SSL_read` or `SSL_write` is called, a uprobe captures the `SSL` context pointer and the data buffer address `const char *buf`. These are stored in `active_ssl_read_args_map` or `active_ssl_write_args_map` using the Thread ID (TID) as the key [kern/openssl.h:97-109]().
2.  **Return Probe**: When the function returns, the probe retrieves the stored buffer address and reads the number of bytes specified by the return value (the actual bytes read/written) [kern/openssl.h:163-167]().
3.  **Event Submission**: Captured data is packaged into a `struct ssl_data_event_t` and submitted to userspace via the `tls_events` perf event array [kern/openssl.h:187-190]().

### Code Entity Map: Kernel to Userspace
The following diagram illustrates how kernel-space eBPF structures map to userspace Go entities, specifically focusing on data events and connection metadata.

**Entity Correlation Diagram**
```mermaid
graph TD
    subgraph "Kernel Space (kern/openssl.h)"
        A["struct ssl_data_event_t"] -- "Perf Event" --> B["tls_events (Map)"]
        C["struct mastersecret_t"] -- "Perf Event" --> D["mastersecret_events (Map)"]
        I["struct connect_event_t"] -- "Perf Event" --> J["connect_events (Map)"]
    end

    subgraph "Userspace (internal/probe/openssl/)"
        B -- "Decode" --> G["SSLDataEvent"]
        D -- "Decode" --> H["MasterKeyEvent"]
        J -- "Decode" --> K["ConnDataEvent"]
    end

    subgraph "Logic Links"
        G -- "maps to" --> A
        H -- "maps to" --> C
        K -- "maps to" --> I
    end
```
Sources: [kern/openssl.h:28-39](), [kern/openssl.h:41-55](), [kern/openssl.h:79-84](), [internal/probe/openssl/openssl_probe.go:142-155](), [internal/probe/openssl/openssl_probe.go:163-179]()

## Version-Specific Offset Selection

OpenSSL and BoringSSL change their internal structure layouts (e.g., `ssl_st`, `ssl_session_st`) across versions. eCapture solves this by maintaining version-specific offset headers and kernel files, supporting a range from OpenSSL 1.0.2 through 3.x.

### Offset Management
eCapture maintains static offsets for known library versions to ensure reliable pointer arithmetic in the kernel:
*   **OpenSSL 1.0.2**: Uses offsets defined in `kern/openssl_1_0_2a_kern.c`, where `SSL_ST_SESSION` is at `0x130` [kern/openssl_1_0_2a_kern.c:11]().
*   **OpenSSL 1.1.1**: Uses offsets where `SSL_ST_S3` is typically at `0x90` and `SSL_ST_VERSION` is at `0x0` [kern/openssl_1_1_0a_kern.c:8-14]().
*   **OpenSSL 3.0.x**: Updates offsets for the significantly changed `ssl_st` structure, moving `SSL_ST_SESSION` to `0x918` [kern/openssl_3_0_0_kern.c:11]().

### Master Secret Extraction
To support Wireshark decryption, the probe extracts keys:
*   **TLS 1.2**: Extracts the `master_key` from `ssl_session_st` using the `SSL_SESSION_ST_MASTER_KEY` offset [kern/openssl_masterkey.h:88-96]().
*   **TLS 1.3**: Requires extracting multiple secrets (early, handshake, traffic) from the `ssl_st` structure. In OpenSSL 3.0+, it accesses `SSL_ST_CLIENT_APP_TRAFFIC_SECRET` and `SSL_ST_SERVER_APP_TRAFFIC_SECRET` [kern/openssl_masterkey_3.0.h:161-175]().

Sources: [kern/openssl_1_0_2a_kern.c:8-29](), [kern/openssl_3_0_0_kern.c:8-56](), [kern/openssl_masterkey.h:87-104](), [kern/openssl_masterkey_3.0.h:138-175]()

## Implementation Detail: SSL_read/write Hooks

The core logic for capturing plaintext resides in `process_SSL_data` and associated helpers.

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `data_buffer_heap` | Per-CPU array used to bypass the 512-byte eBPF stack limit | [kern/openssl.h:113-118]() |
| `ssl_st_fd` | Map storing the association between SSL objects and file descriptors | [kern/openssl.h:121-126]() |
| `create_ssl_data_event` | Helper to initialize event metadata (PID, TID, Timestamp) | [kern/openssl.h:141-157]() |
| `process_BIO_type` | Detects if the SSL connection is over a socket or other BIO | [kern/openssl.h:192-222]() |

**Function Call Sequence**
```mermaid
sequenceDiagram
    participant App as Target Application
    participant K as Kernel (uprobe)
    participant M as eBPF Maps
    participant U as eCapture Userspace

    App->>K: SSL_write(ssl, buf, num)
    K->>M: Store buf addr in active_ssl_write_args_map (Key: TID)
    App->>K: SSL_write_ret (Return Value)
    K->>M: Lookup buf addr by TID
    K->>K: bpf_probe_read_user(event->data, ret_len, buf)
    K->>U: bpf_perf_event_output(tls_events)
    U->>U: Decode & Display Plaintext
```
Sources: [kern/openssl.h:97-109](), [kern/openssl.h:163-190]()

## BoringSSL and Android Support

Android BoringSSL support involves specialized handling for various OS branches (a_13 ~ a_16 and na).

*   **Version Discovery**: The probe automatically detects if the target is BoringSSL and selects the appropriate BPF bytecode [internal/probe/openssl/openssl_probe.go:110-114]().
*   **Handshake State Tracking**: BoringSSL uses a state machine for TLS 1.3. eCapture monitors `state` and `tls13_state` in `ssl3_handshake_st` to identify the handshake completion point [kern/boringssl_masterkey.h:86-94]().
*   **Key Recovery**: The probe identifies keys by monitoring transitions to "Done" states, such as `TLS_1_3_SERVER_STATE_DONE` (16) or `TLS_CLIENT_STATE_DONE` (14) [kern/boringssl_masterkey.h:24-32]().
*   **Android-Specific Offsets**: Specialized scripts like `utils/boringssl_android_offset.sh` are used to maintain offsets for different Android releases.

Sources: [internal/probe/openssl/openssl_probe.go:106-114](), [kern/boringssl_masterkey.h:73-82](), [kern/boringssl_masterkey.h:135-160]()

## Wireshark Integration Flow

The OpenSSL probe facilitates full Wireshark integration through three primary output modes [cli/cmd/tls.go:53-57]().

### 1. Text Mode (`-m text`)
Directly outputs decrypted plaintext to the console or a log file. This is the default mode and is ideal for quick inspection of HTTP/JSON payloads.

### 2. Keylog Mode (`-m keylog`)
Captures TLS master secrets and writes them to an NSS-compatible keylog file (default: `ecapture_openssl_key.log`) [cli/cmd/tls.go:54]().
*   **Usage**: `ecapture tls -m keylog -k my_keys.log`
*   **Wireshark Config**: Set `Preferences -> Protocols -> TLS -> (Pre)-Master-Secret log filename` to the generated log file.

### 3. PCAPNG Mode (`-m pcap`)
The most comprehensive mode. It captures raw network packets using TC (Traffic Control) and embeds the TLS secrets directly into the PCAPNG file as a `Decryption Secrets Block` (DSB).
*   **Flow**:
    1.  eCapture attaches TC probes to the network interface (`-i eth0`) [cli/cmd/tls.go:56]().
    2.  Simultaneously, uprobes capture TLS secrets from the process.
    3.  The userspace component correlates the secrets with the packets using the `tcp_fd_infos` map [kern/openssl.h:129-134]().
    4.  The output is a single `.pcapng` file that Wireshark can open and decrypt automatically without external keylog files.

Sources: [cli/cmd/tls.go:35-40](), [cli/cmd/tls.go:53-57](), [kern/openssl.h:129-134]()

---

# Page: GoTLS Capture

# GoTLS Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [internal/config/base_config.go](internal/config/base_config.go)
- [internal/domain/configuration.go](internal/domain/configuration.go)
- [internal/probe/base/base_probe.go](internal/probe/base/base_probe.go)
- [internal/probe/gotls/config.go](internal/probe/gotls/config.go)
- [internal/probe/gotls/event.go](internal/probe/gotls/event.go)
- [internal/probe/gotls/event_test.go](internal/probe/gotls/event_test.go)
- [internal/probe/gotls/gotls_probe.go](internal/probe/gotls/gotls_probe.go)
- [internal/probe/openssl/config.go](internal/probe/openssl/config.go)
- [internal/probe/openssl/config_test.go](internal/probe/openssl/config_test.go)
- [kern/boringssl_const.h](kern/boringssl_const.h)
- [kern/go_argument.h](kern/go_argument.h)
- [kern/gotls_kern.c](kern/gotls_kern.c)
- [kern/include/openssl_masterkey_common.h](kern/include/openssl_masterkey_common.h)
- [kern/include/tls_constants.h](kern/include/tls_constants.h)
- [pkg/proc/go_elf/eprint.go](pkg/proc/go_elf/eprint.go)
- [pkg/proc/go_elf/gccgo.go](pkg/proc/go_elf/gccgo.go)
- [pkg/proc/proc.go](pkg/proc/proc.go)
- [pkg/proc/proc_test.go](pkg/proc/proc_test.go)

</details>



The GoTLS probe is a specialized eCapture module designed to intercept plaintext traffic and TLS master secrets from applications written in the Go programming language. Unlike OpenSSL, which is typically a shared library, Go statically compiles its `crypto/tls` package into the application binary. This requires eCapture to perform deep ELF analysis to locate internal function symbols and handle Go's unique Runtime ABI (Application Binary Interface) across different versions.

## Go Binary Analysis and Version Detection

Before attaching uprobes, eCapture must identify the Go toolchain version used to build the target binary. This is critical because Go transitioned from a stack-based ABI to a register-based ABI in version 1.17.

### Version Extraction
The probe uses `debug/buildinfo` to extract the Go version from the ELF binary. The `ExtraceGoVersion` function in `pkg/proc` parses the version string to determine the major and minor version numbers [pkg/proc/proc.go:35-45]().

### ABI Differences
- **Stack-based ABI (Go < 1.17):** Arguments are passed on the stack. The probe calculates offsets relative to the Stack Pointer (`SP`) [kern/go_argument.h:97-101]().
- **Register-based ABI (Go >= 1.17):** Arguments are passed via architecture-specific registers (e.g., `AX`, `BX`, `CX` on x86_64) [kern/go_argument.h:25-34]().

### Symbol Mapping
The probe searches for specific internal symbols within the Go binary to attach hooks [internal/probe/gotls/gotls_probe.go:45-49]():
- `crypto/tls.(*Conn).Read`: Captured for incoming plaintext.
- `crypto/tls.(*Conn).writeRecordLocked`: Captured for outgoing plaintext.
- `crypto/tls.(*Config).writeKeyLog`: Hooked to extract TLS 1.2/1.3 master secrets.

**Sources:** [pkg/proc/proc.go:1-74](), [kern/go_argument.h:1-109](), [internal/probe/gotls/gotls_probe.go:45-49]()

## Implementation Detail: Argument Extraction

The kernel-space component uses a unified `go_get_argument` helper to abstract ABI differences. It takes an `is_register_abi` boolean flag, which is determined in userspace during probe initialization based on the detected Go version [internal/probe/gotls/gotls_probe.go:95]().

### Argument Extraction Logic
```mermaid
graph TD
    subgraph "Kernel_Space [kern/go_argument.h]"
        A["go_get_argument(ctx, is_reg, index)"] --> B{"is_reg?"}
        B -- "True (>= 1.17)" --> C["go_get_argument_by_reg"]
        B -- "False (< 1.17)" --> D["go_get_argument_by_stack"]
        
        C --> C1["Read from AX, BX, CX, etc."]
        D --> D1["Read from PT_REGS_SP(ctx) + (index * 8)"]
    end
    
    subgraph "Target_Process [Go Binary]"
        E["crypto/tls.(*Conn).writeRecordLocked"]
    end
    
    C1 -.-> E
    D1 -.-> E
```
**Sources:** [kern/go_argument.h:74-108](), [kern/gotls_kern.c:17-18](), [internal/probe/gotls/gotls_probe.go:94-95]()

## Data Capture Flow

The GoTLS probe intercepts data at the `crypto/tls` layer. This allows it to capture plaintext before encryption (write) and after decryption (read).

### FD and Address Extraction
A unique challenge in Go is correlating the TLS connection to a file descriptor (FD) and network tuple. The probe traverses the `tls.Conn` structure in the target's memory:
1. **Connection Pointer**: Accesses `tls.Conn.conn` (an interface) to find the underlying `net.Conn` [kern/gotls_kern.c:108-120]().
2. **NetFD Pointer**: Follows the pointer to `net.TCPConn` and then to the `netFD` structure [kern/gotls_kern.c:122-130]().
3. **Sysfd**: Reads the `Sysfd` from the `internal/poll.FD` structure at offset 16 (8-byte int on 64-bit) [kern/gotls_kern.c:132-144]().
4. **Network Tuple**: Extracts source and destination IP/Port by reading `laddr` and `raddr` interfaces from the `netFD` structure [kern/gotls_kern.c:162-200]().

### Event Structure
Captured data is encapsulated in the `go_tls_event` struct and sent to userspace via the `events` perf event array [kern/gotls_kern.c:69-74]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `ts_ns` | `u64` | Kernel timestamp in nanoseconds [kern/gotls_kern.c:32]() |
| `pid` | `u32` | Process ID [kern/gotls_kern.c:33]() |
| `tid` | `u32` | Thread ID [kern/gotls_kern.c:34]() |
| `data_len` | `s32` | Length of the captured plaintext [kern/gotls_kern.c:35]() |
| `event_type` | `u8` | 0 for Write, 1 for Read [kern/gotls_kern.c:36]() |
| `fd` | `u32` | Extracted File Descriptor [kern/gotls_kern.c:38]() |
| `src_ip` | `u8[16]` | Source IP (IPv4/IPv6) [kern/gotls_kern.c:39]() |
| `dst_ip` | `u8[16]` | Destination IP (IPv4/IPv6) [kern/gotls_kern.c:42]() |
| `data` | `char[]` | Plaintext payload [kern/gotls_kern.c:47]() |

**Sources:** [kern/gotls_kern.c:31-48](), [internal/probe/gotls/event.go:54-74]()

## Userspace Event Processing

When the eBPF program calls `bpf_perf_event_output`, the data is received by the `GoTLSDataEvent` decoder in userspace.

### Event Decoding Logic
The `DecodeFromBytes` function deserializes the raw buffer into a structured Go object, handling alignment padding and variable-length data payloads [internal/probe/gotls/event.go:77-152]().

```mermaid
sequenceDiagram
    participant K as "Kernel [kern/gotls_kern.c]"
    participant M as "Perf Map [events]"
    participant U as "Userspace [GoTLSDataEvent]"
    participant O as "Output Pipeline [internal/output]"

    K->>K: get_gotls_event()
    K->>K: extract_fd_from_netfd_ptr()
    K->>K: extract_addr_from_netfd_ptr()
    K->>M: bpf_perf_event_output()
    M->>U: DecodeFromBytes(data)
    U->>U: GetTuple()
    U->>O: Dispatch to Writer
```

**Sources:** [internal/probe/gotls/event.go:77-152](), [kern/gotls_kern.c:83-106](), [internal/probe/gotls/gotls_probe.go:142-149]()

## Usage and Configuration

The `gotls` command provides flags to target specific binaries and control output formats [cli/cmd/gotls.go:45-54]().

### Example Commands
- **Basic capture**: `ecapture gotls --elfpath=/path/to/go_binary` [cli/cmd/gotls.go:35]()
- **Keylog output**: `ecapture gotls -m keylog -k /tmp/key.log --elfpath=/path/to/binary` [cli/cmd/gotls.go:36]()
- **PCAPNG mode**: `ecapture gotls -m pcap -w save.pcapng -i eth0 --elfpath=/path/to/binary` [cli/cmd/gotls.go:37]()

### Supported Modes
1.  **Text Mode**: Prints plaintext data to stdout or a log file [cli/cmd/gotls.go:50]().
2.  **Keylog Mode**: Hooks `crypto/tls.(*Config).writeKeyLog` to extract master secrets for Wireshark decryption [kern/gotls_kern.c:48](), [kern/gotls_kern.c:62-67]().
3.  **PCAP Mode**: Captures raw packets via TC and associates them with decrypted data using extracted network tuples [cli/cmd/gotls.go:49-52]().

### Limitations
- **Symbols Required**: Because Go binaries are statically linked, the binary must not be fully stripped of the symbol table, as eCapture relies on function names to locate uprobe offsets [internal/probe/gotls/gotls_probe.go:45-49]().
- **Kernel Version**: Requires a kernel supporting uprobes (typically 4.18+ for x86_64) [internal/probe/gotls/gotls_probe.go:42]().

**Sources:** [cli/cmd/gotls.go:28-55](), [internal/probe/gotls/gotls_probe.go:45-49](), [kern/gotls_kern.c:62-75]()

---

# Page: GnuTLS Capture

# GnuTLS Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [kern/gnutls.h](kern/gnutls.h)
- [kern/gnutls_3_6_12_kern.c](kern/gnutls_3_6_12_kern.c)
- [kern/gnutls_3_7_0_kern.c](kern/gnutls_3_7_0_kern.c)
- [kern/gnutls_3_7_3_kern.c](kern/gnutls_3_7_3_kern.c)
- [kern/gnutls_3_7_7_kern.c](kern/gnutls_3_7_7_kern.c)
- [kern/gnutls_3_8_4_kern.c](kern/gnutls_3_8_4_kern.c)
- [kern/gnutls_3_8_7_kern.c](kern/gnutls_3_8_7_kern.c)
- [kern/gnutls_masterkey.h](kern/gnutls_masterkey.h)
- [kern/openssl_masterkey_3.2.h](kern/openssl_masterkey_3.2.h)
- [kern/zsh_kern.c](kern/zsh_kern.c)
- [utils/gnutls_offset.c](utils/gnutls_offset.c)
- [utils/gnutls_offset.sh](utils/gnutls_offset.sh)

</details>



The GnuTLS probe enables eCapture to intercept plaintext traffic and cryptographic secrets from applications linked against the GnuTLS library (e.g., `wget`, `curl` with GnuTLS, `gnutls-cli`). It supports plaintext capture, keylog generation (NSS Key Log format), and pcapng output.

## Probe Implementation

The GnuTLS probe hooks into the library's record-layer functions to capture plaintext data and extracts cryptographic secrets from the internal `gnutls_session_int` structure.

### Version-Specific Offset Handling
GnuTLS internal structures change frequently across versions. eCapture manages this by providing version-specific kernel files that define the exact offsets for the `gnutls_session_int` structure.

| GnuTLS Versions | Kernel File |
| :--- | :--- |
| 3.6.12 | [kern/gnutls_3_6_12_kern.c:1-50]() |
| 3.7.0 - 3.7.2 | [kern/gnutls_3_7_0_kern.c:1-50]() |
| 3.7.3 - 3.7.6 | [kern/gnutls_3_7_3_kern.c:1-50]() |
| 3.7.7 - 3.8.3 | [kern/gnutls_3_7_7_kern.c:1-51]() |
| 3.8.4 - 3.8.6 | [kern/gnutls_3_8_4_kern.c:1-50]() |
| 3.8.7 - 3.8.9 | [kern/gnutls_3_8_7_kern.c:1-50]() |

The tool `utils/gnutls_offset.c` is used to generate these offsets by compiling against specific GnuTLS headers and using the `offsetof` macro [utils/gnutls_offset.c:39-46](). It targets fields such as `security_parameters`, `client_random`, and the `tls13` secret union [utils/gnutls_offset.c:10-25]().

### Keylog Extraction Logic
To support TLS 1.3 decryption in external tools like Wireshark, the GnuTLS probe extracts secrets from the `gnutls_key_st` union within the session object [kern/gnutls_masterkey.h:56-82](). The eBPF program `uretprobe_gnutls_master_key` is triggered after `gnutls_handshake` returns [kern/gnutls_masterkey.h:175-176]().

**Data Flow: GnuTLS Secret Extraction**
1. **Entry**: `uprobe_gnutls_master_key` saves the session address (Parameter 1) into the `gnutls_session_maps` LRU hash [kern/gnutls_masterkey.h:161-173]().
2. **Return**: `uretprobe_gnutls_master_key` verifies a successful handshake (return code 0) [kern/gnutls_masterkey.h:184-189]().
3. **Extraction**: It reads the `pversion` to determine the protocol version [kern/gnutls_masterkey.h:202-210]().
4. **TLS 1.3**: If version is `GNUTLS_TLS1_3` [kern/gnutls_masterkey.h:112](), it extracts:
    - `client_early_traffic_secret` [kern/gnutls_masterkey.h:97]()
    - `client_handshake_secret` / `server_handshake_secret` [kern/gnutls_masterkey.h:98-99]()
    - `client_traffic_secret` / `server_traffic_secret` [kern/gnutls_masterkey.h:100-101]()
    - `exporter_master_secret` [kern/gnutls_masterkey.h:102]().
5. **Output**: Data is sent to userspace via the `mastersecret_gnutls_events` perf event array [kern/gnutls_masterkey.h:120-125]().

**Sources:** [kern/gnutls_masterkey.h:89-210](), [utils/gnutls_offset.c:10-21](), [kern/gnutls_3_8_7_kern.c:1-50](), [cli/cmd/gnutls.go:33-48]().

---

## Data Capture Flow

The probe targets `gnutls_record_send` and `gnutls_record_recv` to intercept plaintext buffers. Because these functions are synchronous, eCapture uses a Map-based state machine to correlate entry arguments with return values.

**Code Entity Bridge: GnuTLS Data Flow**
```mermaid
graph TD
    subgraph "Userspace: libgnutls.so"
        GRS["gnutls_record_send(session, data, size)"]
        GRR["gnutls_record_recv(session, data, size)"]
    end

    subgraph "Kernel: gnutls.h"
        UEW["uprobe/gnutls_record_send"]
        URW["uretprobe/gnutls_record_send"]
        UER["uprobe/gnutls_record_recv"]
        URR["uretprobe/gnutls_record_recv"]
        
        MAP_W[("active_ssl_write_args_map")]
        MAP_R[("active_ssl_read_args_map")]
        
        PROC["process_SSL_data()"]
        PERF[("gnutls_events (Perf Array)")]
    end

    GRS --> UEW
    UEW -- "Store data pointer (PARM2)" --> MAP_W
    GRS -.-> URW
    URW -- "Lookup data + PT_REGS_RC" --> PROC
    
    GRR --> UER
    UER -- "Store data pointer (PARM2)" --> MAP_R
    GRR -.-> URR
    URR -- "Lookup data + PT_REGS_RC" --> PROC
    
    PROC -- "struct ssl_data_event_t" --> PERF
```

### Implementation Details
- **Heap Allocation**: To bypass the 512-byte eBPF stack limit, the probe uses a `BPF_MAP_TYPE_ARRAY` named `bpf_context_gen` and a `BPF_MAP_TYPE_LRU_HASH` named `bpf_context` to temporarily store the `gnutls_mastersecret_st` structure [kern/gnutls_masterkey.h:134-146]().
- **Stack Limit Evasion**: The `make_event()` function facilitates heap-based allocation for event data [kern/gnutls_masterkey.h:151-158]().
- **Plaintext Buffering**: The `ssl_data_event_t` structure holds the captured data and metadata like PID, TID, and timestamp [kern/gnutls.h:20-28]().

**Sources:** [kern/gnutls.h:69-106](), [kern/gnutls.h:117-187](), [kern/gnutls_masterkey.h:151-158]().

---

## CLI Usage and Configuration

The `gnutls` subcommand provides flags for library path discovery and capture modes.

```bash
# Basic plaintext capture
ecapture gnutls --hex --pid=3423

# Specify library path manually
ecapture gnutls --gnutls=/lib/x86_64-linux-gnu/libgnutls.so

# Keylog mode for Wireshark
ecapture gnutls -m keylog -k ecapture_gnutls_key.log --ssl_version=3.7.9
```

### Configuration Parameters
The `gnutlsConfig` object manages the probe settings [cli/cmd/gnutls.go:29]().

| Flag | Config Field | Description |
| :--- | :--- | :--- |
| `--gnutls` | `GnutlsPath` | Path to `libgnutls.so`. If empty, eCapture attempts automatic discovery [cli/cmd/gnutls.go:52](). |
| `-m`, `--model` | `CaptureMode` | `text`, `pcap/pcapng`, or `keylog` [cli/cmd/gnutls.go:53](). |
| `--ssl_version` | `GnuVersion` | Required for Keylog mode to select correct internal offsets [cli/cmd/gnutls.go:57](). |

**Code Entity Bridge: GnuTLS Version Mapping**
This diagram shows how eCapture maps GnuTLS versions to specific offset definitions in the kernel.

```mermaid
graph LR
    subgraph "CLI/Userspace Logic"
        CMD["cli/cmd/gnutls.go"]
        DET["Version Detection (--ssl_version)"]
    end

    subgraph "Kernel: Versioned Headers"
        V3612["gnutls_3_6_12_kern.c"]
        V370["gnutls_3_7_0_kern.c"]
        V377["gnutls_3_7_7_kern.c"]
        V387["gnutls_3_8_7_kern.c"]
    end

    subgraph "Common Logic"
        MK["gnutls_masterkey.h"]
        CORE["gnutls.h"]
    end

    CMD --> DET
    DET --> V3612
    DET --> V370
    DET --> V377
    DET --> V387

    V3612 --> MK
    V370 --> MK
    V377 --> MK
    V387 --> MK
    MK --> CORE
```

**Sources:** [cli/cmd/gnutls.go:51-60](), [kern/gnutls_3_6_12_kern.c:1-10](), [kern/gnutls_3_8_7_kern.c:1-10]().

## Comparison with OpenSSL Probe
The GnuTLS probe differs from the OpenSSL probe primarily in its structure:
1. **Offset Complexity**: While OpenSSL requires complex offsets to find the File Descriptor (FD) within `SSL*` structures, GnuTLS relies on version-specific headers to navigate the `gnutls_session_int` structure for key extraction [kern/gnutls_masterkey.h:16-24]().
2. **Binary Targets**: Use the GnuTLS probe for applications like `wget` or Debian/Ubuntu system utilities that favor GnuTLS over OpenSSL.
3. **Keylog Support**: Both probes support NSS Key Log format, but GnuTLS requires the user to specify the version via `--ssl_version` to ensure correct offset mapping [cli/cmd/gnutls.go:57]().

**Sources:** [cli/cmd/gnutls.go:33-47](), [kern/gnutls_masterkey.h:15-82]().

---

# Page: NSS / NSPR Capture

# NSS / NSPR Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/gnutls.go](cli/cmd/gnutls.go)
- [cli/cmd/gotls.go](cli/cmd/gotls.go)
- [cli/cmd/nss.go](cli/cmd/nss.go)
- [cli/cmd/tls.go](cli/cmd/tls.go)
- [internal/probe/bash/bash_probe.go](internal/probe/bash/bash_probe.go)
- [internal/probe/mysql/mysql_probe.go](internal/probe/mysql/mysql_probe.go)
- [internal/probe/openssl/openssl_probe.go](internal/probe/openssl/openssl_probe.go)
- [internal/probe/postgres/postgres_probe.go](internal/probe/postgres/postgres_probe.go)
- [internal/probe/zsh/zsh_probe.go](internal/probe/zsh/zsh_probe.go)
- [kern/bash_kern.c](kern/bash_kern.c)
- [kern/mysqld_kern.c](kern/mysqld_kern.c)
- [kern/nspr_kern.c](kern/nspr_kern.c)

</details>



The NSS (Network Security Services) and NSPR (Netscape Portable Runtime) probe allows eCapture to intercept plaintext traffic from applications that rely on the Mozilla-developed security stack. This includes major applications such as **Firefox**, **Thunderbird**, and **Curl** (when linked against NSS). Unlike the OpenSSL probe which hooks the SSL record layer, the NSPR probe targets the underlying portable runtime I/O layer used by NSS to perform encrypted communication.

## Hook Strategy: PR_Read and PR_Write

The NSPR probe implements a uprobe-based strategy targeting the `libnspr4.so` library. It specifically hooks the foundational I/O functions that NSS uses to read and write data to the network.

### Primary Hook Points
*   **`PR_Read`**: Hooked to capture incoming data. The probe intercepts the buffer after the library has decrypted the TLS record into plaintext.
*   **`PR_Write`**: Hooked to capture outgoing data. The probe intercepts the buffer containing plaintext before the library encrypts it for network transmission.

### Data Flow Implementation
The implementation uses a Map-based state machine to correlate function entry (where the buffer address is available) with function return (where the number of bytes processed is available).

**Code Entity Bridge: NSPR Data Flow**
```mermaid
graph TD
    subgraph "Userspace: libnspr4.so"
        PRW["PR_Write(fd, buf, amount)"]
        PRR["PR_Read(fd, buf, amount)"]
    end

    subgraph "Kernel: nspr_kern.c"
        UEW["probe_entry_SSL_write (uprobe/PR_Write)"]
        URW["probe_ret_SSL_write (uretprobe/PR_Write)"]
        UER["probe_entry_SSL_read (uprobe/PR_Read)"]
        URR["probe_ret_SSL_read (uretprobe/PR_Read)"]
        
        MAP_W[("active_ssl_write_args_map (HASH)")]
        MAP_R[("active_ssl_read_args_map (HASH)")]
        
        PROC["process_SSL_data()"]
        PERF[("nspr_events (PERF_EVENT_ARRAY)")]
        HEAP[("data_buffer_heap (PERCPU_ARRAY)")]
    end

    PRW --> UEW
    UEW -- "bpf_map_update_elem" --> MAP_W
    PRW -.-> URW
    URW -- "bpf_map_lookup_elem" --> PROC
    
    PRR --> UER
    UER -- "bpf_map_update_elem" --> MAP_R
    PRR -.-> URR
    URR -- "bpf_map_lookup_elem" --> PROC
    
    PROC -- "create_ssl_data_event" --> HEAP
    PROC -- "bpf_perf_event_output" --> PERF
```

1.  **Entry Hook**: In `probe_entry_SSL_write` [kern/nspr_kern.c:113-126]() and `probe_entry_SSL_read` [kern/nspr_kern.c:152-165](), the buffer pointer `buf` is extracted from the second parameter (`PT_REGS_PARM2`) and stored in a BPF hash map indexed by the thread ID (`current_pid_tgid`).
2.  **Return Hook**: In `probe_ret_SSL_write` [kern/nspr_kern.c:128-145]() and `probe_ret_SSL_read` [kern/nspr_kern.c:167-184](), the return value (number of bytes read/written) is retrieved via `PT_REGS_RC`. If successful, the probe looks up the original buffer pointer from the map and calls `process_SSL_data`.
3.  **Data Processing**: `process_SSL_data` [kern/nspr_kern.c:85-104]() copies the plaintext from user space into a `ssl_data_event_t` structure [kern/nspr_kern.c:19-27]() and submits it to the `nspr_events` perf buffer [kern/nspr_kern.c:29-34]().

**Sources:** [kern/nspr_kern.c:19-34](), [kern/nspr_kern.c:85-184]().

## Configuration and Library Path

The NSPR probe requires the path to the `libnspr4.so` binary. While eCapture attempts to find this automatically (often via `curl` defaults), it can be manually specified using the `--nspr` flag.

### CLI Usage
```bash
# Capture NSPR traffic from a specific process
ecapture nspr --pid 1234

# Manually specify the NSPR library path
ecapture nspr --nspr /usr/lib/x86_64-linux-gnu/libnspr4.so

# Enable hex output for binary protocols
ecapture nspr --hex
```

### Configuration Entity
The `Config` struct for NSPR manages the target binary path and filtering options.

**Code Entity Bridge: NSPR Configuration**
```mermaid
graph LR
    subgraph "CLI Layer (cli/cmd/nss.go)"
        CMD["nssCmd (cobra.Command)"]
        INIT["init()"]
    end

    subgraph "Probe Layer (internal/probe/nspr/)"
        PCFG["Config struct"]
        NCFG["NewConfig()"]
        PSTART["Probe.Start()"]
    end

    subgraph "Factory"
        FAC["factory.ProbeTypeNSPR"]
    end

    INIT -- "PersistentFlags" --> PCFG
    CMD -- "RunE" --> NCFG
    NCFG -- "runProbe" --> FAC
    FAC --> PSTART
```

**Sources:** [cli/cmd/nss.go:27-56](), [internal/probe/nspr/nspr_probe.go:1-50]().

## Keylog and Output Support

While the primary focus of the NSPR probe in eCapture is **Text Mode** (plaintext capture), the architecture supports integration with the broader eCapture output pipeline.

*   **Text Output**: Decrypted data is sent to the `EventProcessor` where it is parsed (e.g., as HTTP/1.1 or HTTP/2) and printed to stdout or a file.
*   **Keylog Support**: Unlike the OpenSSL or GnuTLS probes, which extract master secrets directly from library structures, NSS/NSPR users often rely on the `SSLKEYLOGFILE` environment variable natively supported by Firefox and NSS. eCapture's NSPR probe focuses on the direct interception of plaintext buffers rather than secret extraction.

## Choosing the Right Probe

When targeting applications, use the following guidance to decide between NSPR, GnuTLS, or OpenSSL probes:

| Target Application | Recommended Probe | Reason |
| :--- | :--- | :--- |
| **Firefox / Thunderbird** | `nspr` | These use NSS, which sits on top of NSPR I/O. |
| **Chrome / Android Apps** | `tls` (OpenSSL) | Most use BoringSSL/OpenSSL. |
| **Wget / GnuPG** | `gnutls` | These are standard GNU tools using GnuTLS. |
| **Curl** | `tls` or `nspr` | Depends on how `curl` was compiled (`curl -V` to check). |

### Technical Caveats
*   **Stack Limits**: To handle large data captures without hitting the 512-byte eBPF stack limit, the NSPR probe utilizes a `data_buffer_heap` [kern/nspr_kern.c:57-62](), which is a `BPF_MAP_TYPE_PERCPU_ARRAY`. This acts as a scratchpad for constructing the `ssl_data_event_t` before sending it to userspace.
*   **Architecture**: The NSPR probe is currently excluded from Android builds via build tags [cli/cmd/nss.go:1-2](), as Android typically uses BoringSSL for system-wide encryption.

**Sources:** [cli/cmd/nss.go:1-2](), [kern/nspr_kern.c:57-80]().

---

# Page: Database Traffic Capture (MySQL / PostgreSQL)

# Database Traffic Capture (MySQL / PostgreSQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/bash.go](cli/cmd/bash.go)
- [cli/cmd/mysqld.go](cli/cmd/mysqld.go)
- [cli/cmd/postgres.go](cli/cmd/postgres.go)
- [internal/probe/bash/bash_probe.go](internal/probe/bash/bash_probe.go)
- [internal/probe/mysql/event.go](internal/probe/mysql/event.go)
- [internal/probe/mysql/mysql_probe.go](internal/probe/mysql/mysql_probe.go)
- [internal/probe/openssl/openssl_probe.go](internal/probe/openssl/openssl_probe.go)
- [internal/probe/postgres/event.go](internal/probe/postgres/event.go)
- [internal/probe/postgres/postgres_probe.go](internal/probe/postgres/postgres_probe.go)
- [internal/probe/zsh/zsh_probe.go](internal/probe/zsh/zsh_probe.go)
- [kern/bash_kern.c](kern/bash_kern.c)
- [kern/mysqld_kern.c](kern/mysqld_kern.c)
- [kern/nspr_kern.c](kern/nspr_kern.c)
- [kern/postgres_kern.c](kern/postgres_kern.c)

</details>



The `mysqld` and `postgres` probes in eCapture provide visibility into plaintext SQL queries within relational database management systems. These probes utilize `uprobes` and `uretprobes` to hook into internal database functions to capture queries before they are processed and record their execution results.

## 1. MySQL Probe (`mysqld`)

The MySQL probe targets the `dispatch_command` function within the `mysqld` binary. It supports multiple versions (5.6, 5.7, and 8.0) and MariaDB by accounting for changes in function signatures and internal data structures.

### Supported Versions and Hook Points
*   **MySQL 5.6 / MariaDB**: Uses a direct signature where the command and packet length are passed as positional arguments [kern/mysqld_kern.c:51-55]().
*   **MySQL 5.7 / 8.0**: Uses a complex `COM_DATA` union/struct. eCapture defines a `COM_QUERY_DATA` struct to mirror the memory layout of the `query` and `length` fields for these versions [kern/mysqld_kern.c:157-162]().

### Implementation Details
The probe uses two primary eBPF programs depending on the target version:

1.  **`mysql56_query`**: Hooks `uprobe/dispatch_command`. It filters for `COM_QUERY` (0x03) [kern/mysqld_kern.c:60]() and reads the query string directly from `PT_REGS_PARM3` [kern/mysqld_kern.c:85]().
2.  **`mysql57_query`**: Hooks `uprobe/dispatch_command_57`. It reads the `COM_QUERY_DATA` pointer from `PT_REGS_PARM2` [kern/mysqld_kern.c:189]() and then dereferences the query string pointer [kern/mysqld_kern.c:192]().
3.  **Return Capturing**: Both versions use a `uretprobe` (e.g., `mysql56_query_return`) to capture the `dispatch_command_return` enum from `PT_REGS_RC(ctx)` to determine if the query succeeded [kern/mysqld_kern.c:115-121]().

### MySQL Capture Data Flow
This diagram maps the logical SQL capture process to the specific eBPF functions and maps defined in `kern/mysqld_kern.c`.

```mermaid
graph TD
    subgraph "mysqld Process Space"
        A["dispatch_command() Entry"]
        B["dispatch_command() Return"]
    end

    subgraph "eBPF Kernel Layer"
        C["mysql57_query / mysql56_query"]
        D["mysql57_query_return / mysql56_query_return"]
        
        subgraph "eBPF Maps"
            M1[("sql_hash (BPF_MAP_TYPE_HASH)")]
            M2[("events (BPF_MAP_TYPE_PERF_EVENT_ARRAY)")]
        end
    end

    A -- "uprobe" --> C
    C -- "Read Query String" --> M1
    B -- "uretprobe" --> D
    D -- "Lookup PID" --> M1
    D -- "Submit struct data_t" --> M2
```
**Sources:** [kern/mysqld_kern.c:29-41](), [kern/mysqld_kern.c:43-91](), [kern/mysqld_kern.c:93-125](), [kern/mysqld_kern.c:170-203]()

## 2. PostgreSQL Probe (`postgres`)

The PostgreSQL implementation hooks the `exec_simple_query` function, which has remained stable across major versions (from version 10 to current releases) [kern/postgres_kern.c:31-33]().

### Implementation
*   **Hook Point**: `uprobe/exec_simple_query` [kern/postgres_kern.c:35]().
*   **Data Extraction**: The query string is the first parameter. eCapture uses `PT_REGS_PARM1(ctx)` to locate the SQL string in user memory [kern/postgres_kern.c:48]() and `bpf_probe_read_user` to copy it into the `data_t` structure [kern/postgres_kern.c:50]().
*   **Event Structure**: Captured data includes the PID, timestamp, query string (up to `MAX_DATA_SIZE_POSTGRES`), and the process name (`comm`) [kern/postgres_kern.c:17-22]().

**Sources:** [kern/postgres_kern.c:17-29](), [kern/postgres_kern.c:35-53]()

## 3. Database Entity Mapping
This diagram illustrates how the userspace Go probe logic associates with the kernel-side eBPF entities.

```mermaid
graph LR
    subgraph "Userspace (Go)"
        G1["mysql.Probe"]
        G2["postgres.Probe"]
        CFG["mysql.Config / postgres.Config"]
    end

    subgraph "Kernel Space (C)"
        subgraph "MySQL Programs"
            K1["mysql57_query"]
            K2["mysql56_query"]
        end
        subgraph "Postgres Programs"
            K3["postgres_query"]
        end
        subgraph "Shared Structures"
            S1["struct data_t (MySQL)"]
            S2["struct data_t (Postgres)"]
        end
    end

    G1 -- "Init Manager" --> K1
    G1 -- "Init Manager" --> K2
    G2 -- "Init Manager" --> K3
    CFG -- "Set Offset/Func" --> G1
    K1 -- "Populate" --> S1
    K3 -- "Populate" --> S2
```
**Sources:** [internal/probe/mysql/mysql_probe.go:200-240](), [internal/probe/postgres/postgres_probe.go:140-160](), [kern/mysqld_kern.c:19-27](), [kern/postgres_kern.c:17-22]()

## 4. Configuration and Usage

Users can manually specify the binary path and function names if the automatic discovery fails or if a custom database build is used.

| Flag | Description | Probe |
| :--- | :--- | :--- |
| `--mysqld` / `-m` | Path to the `mysqld` or `mariadbd` binary [cli/cmd/mysqld.go:40]() | MySQL |
| `--postgres` / `-m` | Path to the `postgres` binary [cli/cmd/postgres.go:37]() | Postgres |
| `--funcname` / `-f` | Manually specify the function name to hook [cli/cmd/mysqld.go:42]() | Both |
| `--offset` | Specify a hex offset for the hook point [cli/cmd/mysqld.go:41]() | MySQL |

### Output Examples
Captured events include:
*   **PID/UID**: The process and user ID executing the query.
*   **Query**: The plaintext SQL statement.
*   **Retval**: (MySQL only) The return status of the command dispatch [kern/mysqld_kern.c:26]().

## 5. Production Caveats

*   **Performance Impact**: Both probes use `uprobes`, which involve a context switch between user and kernel space. High-frequency query environments may see a measurable latency increase (~1-2 microseconds per query).
*   **Permissions**: Capturing database traffic requires `CAP_SYS_ADMIN` or `CAP_BPF` + `CAP_PERFMON` + `CAP_SYS_PTRACE` privileges.
*   **Kernel Version**: On kernels `< 5.2`, global variable filtering (like `--pid`) is not supported in the eBPF layer and will be ignored [internal/probe/postgres/postgres_probe.go:219-229]().

**Sources:** [cli/cmd/mysqld.go:40-45](), [cli/cmd/postgres.go:37-41](), [internal/probe/postgres/postgres_probe.go:207-231]()

---

# Page: Shell Auditing (Bash / Zsh)

# Shell Auditing (Bash / Zsh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/bash.go](cli/cmd/bash.go)
- [cli/cmd/mysqld.go](cli/cmd/mysqld.go)
- [cli/cmd/postgres.go](cli/cmd/postgres.go)
- [cli/cmd/zsh.go](cli/cmd/zsh.go)
- [internal/probe/bash/bash_probe.go](internal/probe/bash/bash_probe.go)
- [internal/probe/mysql/mysql_probe.go](internal/probe/mysql/mysql_probe.go)
- [internal/probe/openssl/openssl_probe.go](internal/probe/openssl/openssl_probe.go)
- [internal/probe/postgres/postgres_probe.go](internal/probe/postgres/postgres_probe.go)
- [internal/probe/zsh/zsh_probe.go](internal/probe/zsh/zsh_probe.go)
- [kern/bash_kern.c](kern/bash_kern.c)
- [kern/mysqld_kern.c](kern/mysqld_kern.c)
- [kern/nspr_kern.c](kern/nspr_kern.c)
- [pkg/util/ws/client.go](pkg/util/ws/client.go)
- [pkg/util/ws/client_test.go](pkg/util/ws/client_test.go)

</details>



The Shell Auditing probes in eCapture provide deep visibility into plaintext command execution within `bash` and `zsh` environments. By leveraging `uprobes` and `uretprobes` on the `readline` library and shell-specific internal functions, eCapture intercepts user input and execution results. This is critical for security auditing, operational compliance, and monitoring administrative activity without relying on standard shell history files which can be easily manipulated.

## 1. Implementation Principles

Shell probes target the `readline` function (or shell equivalents like Zsh's ZLE) to capture command strings and internal execution functions to retrieve return values.

### Bash Auditing Logic
For Bash, the probe hooks the `readline` function to capture the command string and `uretprobe` on `execute_command` to retrieve the exit status. It also hooks `exec_builtin` and `exit_builtin` to track shell lifecycle events [kern/bash_kern.c:117-121]().

*   **Command Capture**: `uretprobe/bash_readline` is triggered when a user finishes typing a command. The command string is read from the return register `PT_REGS_RC(ctx)` using `bpf_probe_read_user` [kern/bash_kern.c:58]().
*   **State Management**: The event is temporarily stored in a BPF hash map `events_t` keyed by PID [kern/bash_kern.c:60]().
*   **Result Capture**: `uretprobe/bash_retval` hooks the end of command execution. It performs a lookup in `events_t` using the PID [kern/bash_kern.c:77](), updates the `retval` [kern/bash_kern.c:93](), and submits the final event to userspace [kern/bash_kern.c:97]().

### Zsh Auditing Logic
Zsh auditing operates similarly but targets the Zsh Line Editor (ZLE). The probe attaches a `uretprobe` to the function defined in `ReadlineFuncName` (typically `zle_main_entry` or `readline`) [internal/probe/zsh/zsh_probe.go:204-210]().

## 2. Code Entity Mapping

This diagram maps the logical shell capture process to the specific eBPF functions and maps defined in the kernel-space implementation.

### Bash Probe Entity Mapping
```mermaid
graph TD
    subgraph "User Space (Bash Binary / libreadline.so)"
        A["readline()"]
        B["execute_command()"]
        C["exit_builtin()"]
    end

    subgraph "Kernel Space (eBPF)"
        direction TB
        D["uretprobe_bash_readline"]
        E["uretprobe_bash_retval"]
        F["send_bash_exit_event"]
        
        subgraph "eBPF Maps"
            M1[("events_t (BPF_MAP_TYPE_HASH)")]
            M2[("events (BPF_MAP_TYPE_PERF_EVENT_ARRAY)")]
        end
    end

    A -- "Return (Command String)" --> D
    D -- "bpf_map_update_elem" --> M1
    D -- "bpf_perf_event_output" --> M2
    
    B -- "Return (Exit Code)" --> E
    E -- "bpf_map_lookup_elem" --> M1
    E -- "bpf_perf_event_output" --> M2
    
    C -- "Call" --> F
    F -- "bpf_perf_event_output" --> M2
```
**Sources:** [kern/bash_kern.c:17-40](), [kern/bash_kern.c:42-64](), [kern/bash_kern.c:65-100](), [kern/bash_kern.c:102-121]()

### Userspace Configuration Mapping
The userspace component handles the discovery of shell binaries and the management of multi-line command accumulation.

```mermaid
graph LR
    subgraph "CLI (Cobra)"
        CMD["cli/cmd/bash.go"]
        CONF["internal/probe/bash/Config"]
    end

    subgraph "Probe Management"
        PRB["internal/probe/bash/Probe"]
        HND["handleEvent()"]
        LMAP["lineMap (sync.RWMutex)"]
    end

    CMD -- "Init Config" --> CONF
    CONF -- "Initialize()" --> PRB
    PRB -- "StartPerfEventReader" --> HND
    HND -- "Accumulate Lines" --> LMAP
    LMAP -- "Final Output" --> PRB
```
**Sources:** [cli/cmd/bash.go:24-40](), [internal/probe/bash/bash_probe.go:171-209](), [internal/probe/bash/bash_probe.go:46-48]()

## 3. Data Structures and Output Format

The shell probes use a specialized event structure to ensure all relevant metadata is captured for security auditing.

### Kernel Event Structure
Captured data is packed into `struct event` in the kernel before being sent to the perf buffer.

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | `u32` | Event type (Readline, Retval, or Exit/Exec) [kern/bash_kern.c:18]() |
| `pid` | `u32` | Process ID of the shell instance [kern/bash_kern.c:19]() |
| `uid` | `u32` | User ID of the shell user [kern/bash_kern.c:20]() |
| `line` | `u8[]` | The captured command line (up to `MAX_DATA_SIZE_BASH`) [kern/bash_kern.c:21]() |
| `retval` | `u32` | The return value/exit code of the command [kern/bash_kern.c:22]() |
| `comm` | `char[]` | Task command name (usually "bash" or "zsh") [kern/bash_kern.c:23]() |

**Sources:** [kern/bash_kern.c:17-24]()

### Userspace Processing
Because users often input multi-line commands, the userspace `Probe` maintains a `lineMap` [internal/probe/bash/bash_probe.go:46](). 
1.  **Readline Events**: Commands are appended to the `lineMap` for that specific UUID [internal/probe/bash/bash_probe.go:178-186]().
2.  **Retval Events**: Once a return value is received, the accumulated lines are extracted, the map entry is deleted, and the complete command is sent to the output writer [internal/probe/bash/bash_probe.go:188-198]().

## 4. Usage and Configuration

The probes can be configured to target specific binary paths or filter results based on execution success.

### CLI Examples
```bash
# Audit bash commands for a specific user
ecapture bash --uid 1000

# Audit zsh commands and only show failed commands (exit code 128)
ecapture zsh --errnumber 128

# Specify a custom bash and readline path
ecapture bash --bash /bin/bash --readlineso /lib/x86_64-linux-gnu/libreadline.so.8
```

### Key Configuration Flags
*   `--bash` / `--zsh`: Path to the shell binary. eCapture attempts to find these automatically via environment variables if not provided [cli/cmd/bash.go:36](), [cli/cmd/zsh.go:39]().
*   `--readlineso`: Path to the external `libreadline.so` if the shell is dynamically linked [cli/cmd/bash.go:37]().
*   `--errnumber`: Filters output to only show commands that return a specific exit code [cli/cmd/bash.go:38](), [cli/cmd/zsh.go:40]().

**Sources:** [cli/cmd/bash.go:35-40](), [cli/cmd/zsh.go:38-41](), [internal/probe/bash/bash_probe.go:216-226]()

---

# Page: Integration and Deployment

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/ecaptureq.go](cli/cmd/ecaptureq.go)
- [cli/http/logger.go](cli/http/logger.go)
- [cli/http/resp.go](cli/http/resp.go)
- [cli/http/server.go](cli/http/server.go)
- [docs/event-forward-api.md](docs/event-forward-api.md)
- [docs/remote-config-update-api-zh_Hans.md](docs/remote-config-update-api-zh_Hans.md)
- [docs/remote-config-update-api.md](docs/remote-config-update-api.md)
- [examples/ecaptureq_client/main.go](examples/ecaptureq_client/main.go)
- [internal/output/writers/iowriter_adapter.go](internal/output/writers/iowriter_adapter.go)
- [pkg/ecaptureq/client.go](pkg/ecaptureq/client.go)
- [pkg/ecaptureq/hub.go](pkg/ecaptureq/hub.go)
- [pkg/ecaptureq/server.go](pkg/ecaptureq/server.go)
- [pkg/util/ws/server.go](pkg/util/ws/server.go)
- [pkg/util/ws/server_test.go](pkg/util/ws/server_test.go)

</details>



This page provides guidance for SREs and security engineers deploying eCapture in production environments. It covers mechanisms for remote management, high-performance event streaming, and logging configurations. eCapture is designed to be integrated into larger observability stacks (like ELK, Kafka, or custom security dashboards) through its structured Protobuf API and dynamic configuration server.

## Remote Event Streaming (eCaptureQ)

For production deployments where captured data must be aggregated centrally, eCapture provides **eCaptureQ**, a unified event forwarding mechanism. It uses a WebSocket server to stream both runtime logs and captured events as structured Protobuf messages.

*   **Unified Interface**: Streams `LOG_TYPE_HEARTBEAT`, `LOG_TYPE_PROCESS_LOG`, and `LOG_TYPE_EVENT` [pkg/ecaptureq/server.go:100-110]().
*   **Reliability**: Includes a 128-message startup buffer (`logbuff`) to ensure early initialization logs are available to clients that connect shortly after startup [pkg/ecaptureq/server.go:29-45]().
*   **Protocol**: Uses the `LogEntry` Protobuf message format [protobuf/proto/v1/ecaptureq.proto]().

For details, see [Remote Event Streaming (eCaptureQ WebSocket)](#4.1).

### eCaptureQ Data Flow
The following diagram shows how the `Server` entity in `pkg/ecaptureq` bridges internal writers to remote WebSocket clients.

```mermaid
graph TD
    subgraph "eCapture Internal"
        LW["ecaptureQLogWriter"]
        EW["ecaptureQEventWriter"]
    end

    subgraph "pkg/ecaptureq/ (Server)"
        S["Server (server.go)"]
        HUB["Hub (hub.go)"]
        BUFF["logbuff (History Buffer)"]
        
        LW -- "WriteLog()" --> S
        EW -- "WriteEvent()" --> S
        S -- "Initial Connect" --> BUFF
        S -- "Live Broadcast" --> HUB
    end

    subgraph "External Consumers"
        C1["Go Demo Client"]
        C2["Custom Python/Rust Client"]
    end

    HUB -- "WebSocket (Binary Protobuf)" --> C1
    HUB -- "WebSocket (Binary Protobuf)" --> C2
    BUFF -- "Replay on Connect" --> C1
```
Sources: [cli/cmd/ecaptureq.go:21-36](), [pkg/ecaptureq/server.go:31-57](), [pkg/ecaptureq/server.go:91-124]()

---

## Remote Dynamic Configuration API

eCapture includes a built-in HTTP server that allows operators to modify capture parameters at runtime without restarting the process. This is critical for long-running deployments where you may need to pivot targets (e.g., changing a target PID or adding a process filter) dynamically.

*   **Activation**: Enabled via the `--listen` flag (e.g., `--listen 127.0.0.1:28256`) [docs/remote-config-update-api.md:7]().
*   **Endpoints**: Provides paths like `/tls`, `/gotls`, `/bash`, and `/mysqld` [cli/http/server.go:57-74]().
*   **Mechanism**: Decodes JSON requests into `domain.Configuration` objects and sends them to a internal `confChan` for the probe to hot-reload [cli/http/server.go:108-178]().

For details, see [Remote Dynamic Configuration API](#4.2).

### Configuration Update Logic
This diagram associates the HTTP route handlers with the internal configuration validation and dispatch logic.

```mermaid
sequenceDiagram
    participant Admin as Admin (curl/UI)
    participant HS as HttpServer (cli/http/server.go)
    participant DC as decodeConf()
    participant CFG as domain.Configuration
    participant CH as confChan (Internal)

    Admin->>HS: POST /tls {json_config}
    HS->>DC: Tls(context)
    DC->>DC: createOpensslConfig(c)
    DC->>CFG: Validate()
    alt is Valid
        DC->>CH: Send to confChan
        HS-->>Admin: 200 OK (RespOK)
    else is Invalid
        HS-->>Admin: 400 Bad Request (RespConfigCheckFailed)
    end
```
Sources: [cli/http/server.go:80-82](), [cli/http/server.go:108-178](), [cli/http/resp.go:20-35]()

---

## Logging and Output Configuration

eCapture offers flexible output routing to balance human readability with machine-parsable requirements.

*   **Output Priority**: If both `--ecaptureq` (WebSocket) and `--eventaddr` (TCP/File) are set, eCapture prioritizes the structured eCaptureQ stream [docs/event-forward-api.md:64-70]().
*   **Target Types**: Supports local files, `tcp://` addresses, and `ws://` endpoints for both runtime logs (`--logaddr`) and capture data (`--eventaddr`) [docs/event-forward-api.md:24-37]().
*   **Log Rotation**: Supports size-based and time-based rotation to prevent disk exhaustion in high-traffic environments.

For details, see [Logging and Output Configuration](#4.3).

---

## Performance Overhead and Benchmarks

Running eBPF uprobes introduces overhead at the function entry and exit points. eCapture is optimized to minimize this impact, but production users should be aware of the performance model.

*   **Uprobe Latency**: Typically 1-2 microseconds per hook.
*   **Data Path**: Uses `perf_buffer` or `ring_buffer` for efficient kernel-to-userspace transfer.
*   **Resource Control**: The `--mapsize` flag allows tuning the eBPF map memory footprint [cli/cmd/root.go:165]().

For details, see [Performance Overhead and Benchmarks](#4.4).

---

## Summary Table: Integration Flags

| Flag | Purpose | Format |
| :--- | :--- | :--- |
| `--listen` | Enables the HTTP Dynamic Config API | JSON over HTTP |
| `--ecaptureq` | Enables WebSocket Protobuf streaming | Protobuf (LogEntry) |
| `--eventaddr` | Redirects captured events to file/network | Plain Text / Hex |
| `--logaddr` | Redirects eCapture runtime logs | Plain Text |

Sources: [docs/remote-config-update-api.md:7-10](), [docs/event-forward-api.md:11-16]()

---

# Page: Remote Event Streaming (eCaptureQ WebSocket)

# Remote Event Streaming (eCaptureQ WebSocket)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/ecaptureq.go](cli/cmd/ecaptureq.go)
- [examples/ecaptureq_client/README.md](examples/ecaptureq_client/README.md)
- [examples/ecaptureq_client/TESTING.md](examples/ecaptureq_client/TESTING.md)
- [examples/ecaptureq_client/go.mod](examples/ecaptureq_client/go.mod)
- [examples/ecaptureq_client/go.sum](examples/ecaptureq_client/go.sum)
- [examples/ecaptureq_client/main.go](examples/ecaptureq_client/main.go)
- [internal/output/writers/iowriter_adapter.go](internal/output/writers/iowriter_adapter.go)
- [pkg/ecaptureq/README.md](pkg/ecaptureq/README.md)
- [pkg/ecaptureq/client.go](pkg/ecaptureq/client.go)
- [pkg/ecaptureq/hub.go](pkg/ecaptureq/hub.go)
- [pkg/ecaptureq/server.go](pkg/ecaptureq/server.go)
- [pkg/util/ws/server.go](pkg/util/ws/server.go)
- [pkg/util/ws/server_test.go](pkg/util/ws/server_test.go)
- [protobuf/PROTOCOLS.md](protobuf/PROTOCOLS.md)
- [protobuf/README.md](protobuf/README.md)
- [protobuf/gen/v1/ecaptureq.pb.go](protobuf/gen/v1/ecaptureq.pb.go)
- [protobuf/proto/v1/ecaptureq.proto](protobuf/proto/v1/ecaptureq.proto)
- [utils/protobuf_visualizer/README.md](utils/protobuf_visualizer/README.md)
- [utils/protobuf_visualizer/README_CN.md](utils/protobuf_visualizer/README_CN.md)

</details>



The eCaptureQ live event push mechanism allows eCapture to act as a WebSocket server, streaming captured plaintext events and system logs to remote clients in real-time. This enables integration with centralized logging systems, security dashboards, or custom debugging tools without requiring local file access or terminal redirection.

## Architecture Overview

The eCaptureQ system follows a hub-and-spoke model where the eCapture process maintains a WebSocket server (`pkg/ecaptureq.Server`) that manages multiple client connections through a central `Hub`. Captured data is encapsulated into Protobuf messages before being broadcast to all connected clients.

### System Data Flow

The following diagram illustrates the flow from eBPF events to the remote WebSocket client:

**eCaptureQ Event Distribution Flow**

```mermaid
graph TD
    subgraph "Kernel Space"
        E["eBPF Programs"]
    end

    subgraph "eCapture Process (Userspace)"
        EP["EventProcessor"]
        WS_SRV["ecaptureq.Server"]
        HUB["ecaptureq.Hub"]
        BUFF["History Buffer (128 msgs)"]
        
        EP -->|Encoded Data| WS_SRV
        WS_SRV -->|WriteEvent| HUB
        WS_SRV -.->|Initial Logs| BUFF
    end

    subgraph "Remote Clients"
        CLI1["Go Client (Reference)"]
        CLI2["Python/Other Client"]
    end

    HUB -->|Broadcast| CLI1
    HUB -->|Broadcast| CLI2
    BUFF -.->|Replay on Connect| CLI1
```

**Sources:** [pkg/ecaptureq/server.go:31-57](), [pkg/ecaptureq/hub.go:1-30]() (referenced), [cli/cmd/ecaptureq.go:21-37]()

## Server Implementation

The server is initialized via `NewServer` and utilizes a custom WebSocket utility wrapper [pkg/util/ws/server.go:25-36](). It maintains a fixed-size buffer for startup logs to ensure that clients connecting after the process has started still receive the initial initialization context [pkg/ecaptureq/server.go:29-33]().

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ecaptureq.Server` | Main entry point; handles HTTP/WS lifecycle and log buffering. | [pkg/ecaptureq/server.go:31-39]() |
| `ecaptureq.Hub` | Manages active `Client` registrations and message broadcasting. | [pkg/ecaptureq/hub.go]() |
| `ecaptureq.Client` | Represents a single connection; handles `readPump` and `writePump`. | [pkg/ecaptureq/client.go:34-48]() |
| `ecaptureQEventWriter` | Implements `io.Writer` to bridge the event pipeline to the WS server. | [cli/cmd/ecaptureq.go:30-36]() |

### Startup History Buffer
The server maintains a history buffer defined by `LogBuffLen = 128` [pkg/ecaptureq/server.go:29]().
1.  **Buffering**: During the first 128 log entries, data is stored in `s.logbuff` [pkg/ecaptureq/server.go:97-102]().
2.  **Replay**: When a new client connects, the `handleWebSocket` function triggers `sendLogBuff(client)`, which pushes all cached messages to the new connection before live streaming begins [pkg/ecaptureq/server.go:75-88]().

**Sources:** [pkg/ecaptureq/server.go:29-105](), [cli/cmd/ecaptureq.go:21-37]()

## Protobuf Message Format

All data transmitted over the WebSocket is encoded using Protocol Buffers (v3). The top-level message is the `LogEntry`, which uses a `oneof` field to carry different payloads [protobuf/proto/v1/ecaptureq.proto]().

### LogEntry Structure

| Field | Type | Description |
| :--- | :--- | :--- |
| `log_type` | `LogType` | Enum: `LOG_TYPE_HEARTBEAT` (0), `LOG_TYPE_PROCESS_LOG` (1), `LOG_TYPE_EVENT` (2). |
| `event_payload` | `Event` | Captured business data (TLS, SQL, etc.). |
| `heartbeat_payload`| `Heartbeat` | Connection health check. |
| `run_log` | `string` | eCapture internal execution logs (stderr/stdout redirection). |

### Event Message Details
The `Event` message contains the metadata and the actual captured plaintext [protobuf/PROTOCOLS.md:24-41]():
*   **Metadata**: `timestamp`, `uuid`, `pid`, `pname`.
*   **Network Context**: `src_ip`, `src_port`, `dst_ip`, `dst_port`.
*   **Protocol Information**: `type` (1: HTTP/1.x Req, 2: HTTP/2 Req, etc.) and `length`.
*   **Payload**: `bytes payload` containing the raw decrypted data.

**Sources:** [pkg/ecaptureq/README.md:14-91](), [protobuf/PROTOCOLS.md:1-62]()

## Connection Lifecycle

The `Client` struct manages the duplex communication for each connected peer.

**WebSocket Client Connection State**

```mermaid
sequenceDiagram
    participant C as Remote Client
    participant S as ecaptureq.Server
    participant H as ecaptureq.Hub
    participant CP as Client.writePump

    C->>S: WebSocket Upgrade Request (/)
    S->>S: handleWebSocket()
    S->>H: register <- client
    S->>C: Send 128 buffered LogEntries
    S->>CP: Start writePump & readPump
    loop Every 15 Seconds
        CP->>C: Send Heartbeat (pb.LogType_LOG_TYPE_HEARTBEAT)
    end
    Note over S,H: Hub broadcasts live events to client.send chan
    H->>CP: event data
    CP->>C: websocket.Message.Send
```

### Heartbeat Mechanism
The server sends a heartbeat every 15 seconds to maintain the connection and verify client liveness [pkg/ecaptureq/client.go:83](). The heartbeat includes a `timestamp`, a sequence `count`, and a status `message` [pkg/ecaptureq/client.go:119-135]().

**Sources:** [pkg/ecaptureq/client.go:55-135](), [pkg/ecaptureq/server.go:65-82]()

## Reference Client Integration

A reference Go implementation is provided in `examples/ecaptureq_client/`. It demonstrates how to dial the server, unmarshal the Protobuf stream, and handle different `LogType` values.

### Multi-language Integration Pattern
To integrate with other languages (Python, Rust, Java), follow this pattern:
1.  **Dial**: Connect to `ws://<ip>:28257/` (note the trailing slash) [pkg/ecaptureq/README.md:12]().
2.  **Receive**: Read binary messages from the WebSocket.
3.  **Unmarshal**: Use the generated Protobuf code for `LogEntry`.
4.  **Dispatch**: Check `log_type` and route the payload to the appropriate handler [examples/ecaptureq_client/main.go:99-110]().

### Usage Example (Go)
```go
ws, _ := websocket.Dial(serverURL, "", "http://localhost/")
for {
    var msgData []byte
    websocket.Message.Receive(ws, &msgData)
    var logEntry pb.LogEntry
    proto.Unmarshal(msgData, &logEntry)
    if logEntry.LogType == pb.LogType_LOG_TYPE_EVENT {
        event := logEntry.GetEventPayload()
        fmt.Printf("Captured: %s\n", string(event.Payload))
    }
}
```

**Sources:** [examples/ecaptureq_client/main.go:44-110](), [pkg/ecaptureq/README.md:112-158]()

---

# Page: Remote Dynamic Configuration API

# Remote Dynamic Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/root.go](cli/cmd/root.go)
- [cli/http/logger.go](cli/http/logger.go)
- [cli/http/resp.go](cli/http/resp.go)
- [cli/http/server.go](cli/http/server.go)
- [docs/event-forward-api.md](docs/event-forward-api.md)
- [docs/remote-config-update-api-zh_Hans.md](docs/remote-config-update-api-zh_Hans.md)
- [docs/remote-config-update-api.md](docs/remote-config-update-api.md)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)

</details>



The Remote Dynamic Configuration API allows users to hot-update eCapture's runtime parameters without restarting the process. By enabling a built-in HTTP server, eCapture exposes endpoints for each probe module, allowing for live retargeting of PIDs, UIDs, process name filters, and other capture settings.

## 1. API Architecture and Implementation

The dynamic configuration system is implemented as an HTTP control plane that communicates with the probe's execution loop via a Go channel.

### 1.1 Data Flow
When a configuration update is received via the HTTP API, the following flow occurs:
1.  The `HttpServer` receives a `POST` request on a module-specific path.
2.  The JSON payload is decoded into a `domain.Configuration` object.
3.  The configuration is validated using the `Validate()` method.
4.  The validated configuration is sent into `confChan`.
5.  The internal probe manager receives the new configuration and restarts the specific eBPF probe with the updated parameters.

### 1.2 Code Entity Mapping
The following diagram illustrates the relationship between the HTTP API components and the core domain logic.

**Diagram: API to Code Entity Mapping**
```mermaid
graph TD
    subgraph "HTTP Control Plane"
        A["CLI --listen flag"] --> B["HttpServer struct [cli/http/server.go]"]
        B --> C["attachEndpoints() [cli/http/server.go:57-74]"]
        C --> D["POST /tls -> Tls()"]
        C --> E["POST /gotls -> Gotls()"]
        C --> F["POST /bash -> Bash()"]
    end

    subgraph "Processing Logic"
        D & E & F --> G["decodeConf() [cli/http/server.go:108]"]
        G --> H["domain.Configuration Interface [internal/domain/configuration.go]"]
        H --> I["confChan [cli/http/server.go:32]"]
    end

    subgraph "Probe Execution"
        I --> J["Probe Manager Loop"]
        J --> K["Module Restart/Update"]
    end
```
Sources: [cli/http/server.go:26-55](), [cli/http/server.go:57-74](), [cli/http/server.go:108-178]()

## 2. Configuration Endpoints

The API is disabled by default. It is enabled using the `--listen` flag [cli/cmd/root.go:171](). The default recommended port is `28256`.

### 2.1 Supported Paths and Platform Availability
Endpoints are mapped to specific probe modules. Some modules are exclusive to Linux.

| Path | Alias | Linux | Android | Module Target |
| :--- | :--- | :---: | :---: | :--- |
| `/tls` | `/openssl`, `/boringssl` | Yes | Yes | OpenSSL / BoringSSL |
| `/gotls` | - | Yes | Yes | Go native crypto/tls |
| `/gnutls` | - | Yes | Yes | GnuTLS |
| `/nss` | `/nspr` | Yes | Yes | NSS / NSPR (Firefox) |
| `/bash` | - | Yes | No | Bash Command Auditing |
| `/mysqld` | - | Yes | No | MySQL/MariaDB |
| `/postgress`| `/postgres` | Yes | No | PostgreSQL |

Sources: [docs/remote-config-update-api.md:37-75](), [cli/http/server.go:57-74]()

## 3. Request and Response Shapes

### 3.1 JSON Request Body
The request body must be a JSON object matching the `Config` struct of the target probe. Common fields inherited from `BaseConfig` include:

```json
{
  "pid": 1234,
  "uid": 0,
  "debug": true,
  "hex": false,
  "btf": 0,
  "per_cpu_map_size": 1024,
  "truncate_size": 0
}
```

### 3.2 Unified Response Format
Every request returns a `Resp` structure [cli/http/resp.go:30-35]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `code` | `uint8` | Status code (0 for success) |
| `module_type` | `string` | The identifier of the updated module |
| `msg` | `string` | Human-readable status message |
| `data` | `any` | Reserved for future use (usually `null`) |

**Status Codes (`Status` type):**
*   `0` (`RespOK`): Success.
*   `4` (`RespConfigDecodeFailed`): Invalid JSON structure.
*   `5` (`RespConfigCheckFailed`): Configuration failed validation (e.g., invalid PID).
*   `6` (`RespSendToChanFailed`): Internal buffer full; eCapture is busy.

Sources: [cli/http/resp.go:18-35](), [docs/remote-config-update-api.md:101-125]()

## 4. Usage Examples

### 4.1 Live Retargeting with curl
To change the TLS capture target to specific processes (e.g., `nginx` and `curl`) without restarting eCapture:

```bash
curl -X POST http://127.0.0.1:28256/tls \
  -H "Content-Type: application/json" \
  -d '{
    "pid": 0,
    "filters": {
      "target_process": ["nginx", "curl"],
      "ignore_process": ["ecapture"]
    }
  }'
```

### 4.2 Implementation Diagram: Configuration Update Sequence
This diagram shows how a `curl` request traverses the userspace components to trigger a probe update.

```mermaid
sequenceDiagram
    participant C as Client (curl)
    participant S as HttpServer [cli/http/server.go]
    participant D as Decoder [cli/http/server.go:108]
    participant Q as confChan [Go Channel]
    participant P as Probe Manager

    C->>S: POST /tls {json...}
    S->>D: decodeConf(ctx, "openssl")
    Note over D: Validates JSON & Logic
    D->>Q: Send domain.Configuration
    Q-->>S: Success
    S-->>C: HTTP 200 {"code": 0, "msg": "RespOK"}
    
    Note over P: Receives from Q
    P->>P: Stop current probe
    P->>P: Start new probe with new Config
```
Sources: [cli/http/server.go:108-178](), [docs/remote-config-update-api.md:127-132]()

## 5. Technical Constraints

*   **Concurrency**: The configuration channel (`confChan`) has a finite capacity. If updates are sent faster than the probes can restart, the API will return `HTTP 503` with code `6` (`RespSendToChanFailed`) [cli/http/server.go:169-176]().
*   **Android Limitations**: Due to the nature of Android GKI and environment restrictions, shell and database probes (`/bash`, `/mysqld`, `/postgress`) are unavailable and their endpoints will return `404` or "unknown probe type" [cli/http/server.go:128-136]().
*   **Validation**: Every configuration object sent via the API must pass `conf.Validate()`. If validation fails, the eBPF programs are not reloaded, ensuring the current stable capture state is maintained [cli/http/server.go:149-158]().

Sources: [cli/http/server.go:149-178](), [docs/remote-config-update-api.md:59-76]()

---

# Page: Logging and Output Configuration

# Logging and Output Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/root.go](cli/cmd/root.go)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)
- [pkg/util/roratelog/rorate.go](pkg/util/roratelog/rorate.go)

</details>



eCapture provides a comprehensive logging and event forwarding system designed to support both interactive debugging and large-scale production monitoring. The system supports multiple output targets, including local files with rotation, raw TCP sockets, and a specialized WebSocket-based streaming protocol (eCaptureQ) using Protobuf serialization.

## Output Flags and Priority Rules

The output behavior is controlled via persistent flags defined in the root command. These flags allow users to separate application-level diagnostic logs from captured traffic data [cli/cmd/root.go:162-176]().

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--logaddr` (`-l`) | String | `""` (Stdout) | Destination for eCapture runtime logs. Supports `tcp://`, `ws://`, or file paths [cli/cmd/root.go:168](). |
| `--eventaddr` | String | Same as logaddr | Destination for captured event data (e.g., decrypted TLS text) [cli/cmd/root.go:169](). |
| `--ecaptureq` | String | `""` | Address to start a WebSocket server for remote clients to pull logs and events [cli/cmd/root.go:170](). |
| `--hex` | Bool | `false` | When enabled, prints byte strings as hex encoded strings [cli/cmd/root.go:164](). |
| `--tsize` (`-t`) | Uint64 | `0` | Truncate size for text mode output (0 = no truncate) [cli/cmd/root.go:172](). |

### Output Logic Mapping
The following diagram maps the CLI configuration to the internal processing entities.

**Output Configuration to Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entry (cli/cmd/root.go)"
        CFG["CLIConfig struct"]
        LADDR["--logaddr"] --> CFG
        EADDR["--eventaddr"] --> CFG
        EQ["--ecaptureq"] --> CFG
    end

    subgraph "Processing Logic (pkg/event_processor)"
        EP["EventProcessor"]
        EW["eventWorker"]
        IP["IParser"]
    end

    subgraph "Output Drivers"
        RL["roratelog.Logger"]
        WS["ecaptureq.Server"]
        STDOUT["os.Stdout"]
    end

    CFG -- "initLogger()" --> RL
    CFG -- "NewEventProcessor()" --> EP
    EP -- "dispatch()" --> EW
    EW -- "Display()" --> IP
    IP -- "writeToChan()" --> EP
    EP -- "logger.Write()" --> RL
    EP -- "logger.Write()" --> STDOUT
    CFG -- "ecaptureq.NewServer()" --> WS

```
**Sources:** [cli/cmd/root.go:79-103](), [pkg/event_processor/processor.go:28-48](), [pkg/event_processor/iworker.go:69-88]()

## Local File Output and Log Rotation

When a file path is provided to `--logaddr` or `--eventaddr`, eCapture utilizes the `roratelog` package to manage file handles and rotation policies. This prevents eCapture from consuming all available disk space during long-running capture sessions [pkg/util/roratelog/rorate.go:46-66]().

### Rotation Configuration
Rotation is configured via specific flags that apply when the output target is a file:
*   **--eventroratesize**: Maximum size in MB before rotation (1MB~65535MB) [cli/cmd/root.go:173]().
*   **--eventroratetime**: Maximum time interval in seconds before rotation [cli/cmd/root.go:174]().

### Implementation Details
The `roratelog.Logger` implements `io.WriteCloser` [pkg/util/roratelog/rorate.go:44]().
1.  **Size-based**: Checked during every `Write()` call. If `l.size + writeLen >= l.max()`, the `rotate()` function is triggered [pkg/util/roratelog/rorate.go:131-135]().
2.  **Time-based**: Managed by `startRotateTicker()`, which runs a background goroutine to rotate files at the specified `MaxInterval` [pkg/util/roratelog/rorate.go:143-154]().
3.  **File Naming**: Rotated files are renamed using the `backupName` function, following the pattern `filename-2006-01-02T15-04-05.000.ext` [pkg/util/roratelog/rorate.go:60-66]().

**Sources:** [cli/cmd/root.go:173-174](), [pkg/util/roratelog/rorate.go:113-154]()

## Event Processing and Output Pipeline

The `EventProcessor` is the central hub for data flow. It receives raw events from eBPF probes and routes them to specialized workers for parsing and final output [pkg/event_processor/processor.go:64-87]().

### Data Flow in eventWorker
The `eventWorker` handles the lifecycle of a specific connection or stream [pkg/event_processor/iworker.go:69-88]().
1.  **Buffering**: Events are written to an internal `bytes.Buffer` called `payload` [pkg/event_processor/iworker.go:229-244]().
2.  **Truncation**: If `--tsize` is set, the payload is truncated once it reaches the limit [pkg/event_processor/iworker.go:235-241]().
3.  **Parsing**: The `Display()` method triggers the `IParser` (e.g., `HTTPRequest`, `HTTPResponse`, or `DefaultParser`) to format the data [pkg/event_processor/iworker.go:174-189](), [pkg/event_processor/iparser.go:85-115]().
4.  **Serialization**:
    *   **Text Mode**: Data is formatted as a string including PID, Process Name, and IP tuples [pkg/event_processor/iworker.go:198-211]().
    *   **eCaptureQ Mode**: Data is serialized into a `pb.LogEntry` Protobuf message [pkg/event_processor/iworker.go:213-226]().

**Worker Processing Flow**
```mermaid
sequenceDiagram
    participant EP as EventProcessor
    participant EW as eventWorker
    participant IP as IParser (e.g. HTTPRequest)
    participant OUT as Output (Stdout/File/WS)

    EP->>EW: Write(IEventStruct)
    EW->>EW: writeEvent() to payload buffer
    Note over EW: Check TruncateSize
    EW->>IP: Write(payload)
    IP-->>EW: Parser Results
    EW->>EW: Display()
    alt Text Output
        EW->>EP: writeToChan(Formatted String)
    else Protobuf Output
        EW->>EP: writeToChan(proto.Marshal(LogEntry))
    end
    EP->>OUT: Write(bytes)
```
**Sources:** [pkg/event_processor/processor.go:89-107](), [pkg/event_processor/iworker.go:174-227](), [pkg/event_processor/iparser.go:49-60]()

## External System Integration

eCapture's flexible output architecture allows for integration with modern observability stacks:

### ELK / Kafka Integration
Integration is typically achieved using the `--eventaddr` flag:
*   **File-based**: Use `--eventaddr /var/log/ecapture.json` and configure a Filebeat agent to harvest the logs.
*   **TCP-based**: Use `--eventaddr tcp://logstash-server:5044` to stream raw text directly to a socket.

### eCaptureQ WebSocket Integration
For real-time security analysis, the `--ecaptureq` flag starts a server that provides:
*   **History Replay**: A 128-entry log buffer is sent to new clients immediately upon connection.
*   **Structured Data**: Protobuf serialization ensures high-performance parsing in the consumer.
*   **Heartbeats**: Built-in 15-second heartbeats to maintain connection state across firewalls and load balancers.

### HTTP Configuration API
The runtime configuration can be modified via an HTTP API (default port 28256). This allows external systems to dynamically change which PIDs or UIDs are being captured without restarting the eCapture process [cli/cmd/root.go:171]().

**Sources:** [cli/cmd/root.go:168-171](), [pkg/event_processor/iworker.go:213-226](), [pkg/util/roratelog/rorate.go:15-23]()

---

# Page: Performance Overhead and Benchmarks

# Performance Overhead and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh_Hans.md](README-zh_Hans.md)
- [SECURITY.md](SECURITY.md)
- [cli/cmd/root.go](cli/cmd/root.go)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [kern/common.h](kern/common.h)
- [kern/ecapture.h](kern/ecapture.h)
- [kern/tc.h](kern/tc.h)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)

</details>



This page details the performance model of eCapture, explaining the costs associated with eBPF-based capture, benchmarking methodologies used for validation, and guidance for tuning eCapture in high-throughput production environments.

## 1. Performance Model

eCapture's performance impact is primarily determined by three factors: the context switch cost of the probe itself, the execution time of the eBPF program, and the data transfer overhead from kernel to userspace.

### 1.1 Uprobe Cost
Most eCapture probes (TLS, GoTLS, Bash, MySQL) rely on `uprobes`. A uprobe triggers a trap when the CPU hits the instrumented instruction, causing a context switch into the kernel to run the eBPF program.
*   **Latency:** Each uprobe entry/exit typically adds **1~2 microseconds** of latency to the hooked function call.
*   **Impact:** For high-frequency functions (e.g., small `SSL_write` calls in a tight loop), this overhead can become measurable.

### 1.2 eBPF Program Execution
The C programs located in the `kern/` directory are optimized for speed. They use helper functions like `bpf_probe_read` and `bpf_map_lookup_elem`.
*   **Filtering:** Programs use `passes_filter` [kern/ecapture.h:127-146]() to drop events early based on PID/UID, minimizing work for irrelevant processes.
*   **Data Handling:** Large payloads are handled using per-CPU heap maps [kern/tc.h:65-70]() to avoid stack size limitations while maintaining high performance.

### 1.3 Data Flow and Buffer Costs
eCapture uses `BPF_MAP_TYPE_PERF_EVENT_ARRAY` (Perf Buffer) or Ring Buffers to move data to userspace.

#### Data Path Diagram
"This diagram traces the cost from the kernel hook to the final output."

```mermaid
graph TD
    subgraph "Kernel Space"
        A["uprobe/tc Hook"] --> B["eBPF Program (kern/C)"]
        B --> C["Filter (passes_filter)"]
        C -- "Pass" --> D["Perf/Ring Buffer (skb_events)"]
        C -- "Drop" --> E["Exit"]
    end

    subgraph "Userspace (Go)"
        D --> F["EventProcessor (pkg/event_processor)"]
        F --> G["eventWorker (UUID Affinity)"]
        G --> H["IParser (Protocol Parsing)"]
        H --> I["Writer (Stdout/File/TCP)"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:4px
```
Sources: [kern/ecapture.h:127-146](), [kern/tc.h:58-63](), [pkg/event_processor/processor.go:64-87]()

## 2. Benchmarking Methodology

To evaluate eCapture's impact on high-performance web servers, we recommend a comparison using `wrk` against an Nginx/OpenSSL target.

### 2.1 Test Environment
*   **Target:** Nginx (HTTPS enabled).
*   **Tool:** `wrk` with multiple connections.
*   **Metric:** Requests Per Second (RPS) and Latency (P99).

### 2.2 Comparative Scenarios
1.  **Baseline:** Nginx running without eCapture.
2.  **eCapture (Text Mode):** Running `ecapture tls -m text`.
3.  **eCapture (Pcap Mode):** Running `ecapture tls -m pcap`.
4.  **eCapture (Keylog Mode):** Running `ecapture tls -m keylog`.

**Expected Results:**
*   **Keylog Mode:** Lowest overhead (~1-3%), as it only hooks handshake functions.
*   **Text/Pcap Mode:** Higher overhead (~5-15%) depending on payload size, as every `SSL_read`/`SSL_write` is intercepted.

## 3. Tuning Guidance

For high-throughput scenarios, eCapture provides several flags to tune resource consumption.

### 3.1 Buffer Sizes
The eBPF map size can be adjusted using the `--mapsize` flag.
*   **Default:** 1024 KB per CPU [cli/cmd/root.go:165]().
*   **Tuning:** Increase this for high-traffic environments to prevent "Event dropped" warnings in logs.

### 3.2 Truncation
Capturing large buffers (e.g., 16KB for OpenSSL [kern/common.h:39]()) consumes significant CPU and I/O.
*   **Flag:** `--tsize` [cli/cmd/root.go:172]().
*   **Effect:** Limits the number of bytes captured per event [pkg/event_processor/iworker.go:235-241](), significantly reducing the processing load on the `eventWorker`.

### 3.3 Protocol Filtering
eCapture's `EventProcessor` uses a worker pool where each `eventWorker` handles a specific connection (UUID affinity) [pkg/event_processor/processor.go:89-107]().
*   **Optimization:** Using `--pid` or `--uid` filters at the CLI level [cli/cmd/root.go:166-167]() ensures the eBPF program returns early [kern/ecapture.h:95-107](), preventing the `EventProcessor` from being flooded with irrelevant data.

## 4. Production Evaluation Checklist

Before deploying eCapture in a production environment, evaluate the following:

| Category | Checklist Item | Code Reference |
| :--- | :--- | :--- |
| **CPU** | Is the kernel version >= 5.2? (Enables `.rodata` for efficient filtering) | [kern/common.h:66]() |
| **Memory** | Is `--mapsize` sufficient for the expected peak RPS? | [cli/cmd/root.go:165]() |
| **I/O** | Are you using `--logaddr` to stream events off-host? | [cli/cmd/root.go:168]() |
| **Safety** | Is `--tsize` set to a reasonable limit (e.g., 1024) to avoid large buffer copies? | [pkg/event_processor/iworker.go:235]() |

### Code Entity Association Diagram
"This diagram links performance-critical CLI flags to their internal implementation entities."

```mermaid
classDiagram
    class CLI_Flags {
        --mapsize (PerCpuMapSize)
        --tsize (TruncateSize)
        --pid (Pid)
    }
    class BPF_Program {
        passes_filter()
        skb_events (Map)
    }
    class Userspace_Processor {
        EventProcessor.incoming
        eventWorker.payload
    }

    CLI_Flags --> BPF_Program : "Sets target_pid & map capacity"
    CLI_Flags --> Userspace_Processor : "Sets truncateSize"
    BPF_Program --> Userspace_Processor : "Data via Perf Buffer"
```
Sources: [cli/cmd/root.go:162-174](), [kern/ecapture.h:127-146](), [pkg/event_processor/processor.go:28-48]()

Sources:
* [cli/cmd/root.go:162-176]() (CLI Flag Definitions)
* [kern/ecapture.h:93-146]() (Early filtering logic)
* [kern/common.h:31-43]() (Buffer size constants)
* [pkg/event_processor/processor.go:54-87]() (Event dispatch loop)
* [pkg/event_processor/iworker.go:229-244]() (Truncation implementation)

---

# Page: FAQ and Troubleshooting

# FAQ and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/agents/pr-agent.md](.github/agents/pr-agent.md)
- [.golangci.yml](.golangci.yml)
- [README-zh_Hans.md](README-zh_Hans.md)
- [SECURITY.md](SECURITY.md)
- [cli/cmd/env_detection.go](cli/cmd/env_detection.go)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [internal/probe/gotls/config_iface.go](internal/probe/gotls/config_iface.go)
- [internal/probe/gotls/config_iface_test.go](internal/probe/gotls/config_iface_test.go)
- [internal/probe/openssl/config_ecandroid.go](internal/probe/openssl/config_ecandroid.go)
- [internal/probe/openssl/config_iface.go](internal/probe/openssl/config_iface.go)
- [internal/probe/openssl/config_iface_test.go](internal/probe/openssl/config_iface_test.go)
- [internal/probe/openssl/config_linux.go](internal/probe/openssl/config_linux.go)
- [pkg/util/ebpf/bpf.go](pkg/util/ebpf/bpf.go)
- [pkg/util/ebpf/bpf_linux.go](pkg/util/ebpf/bpf_linux.go)
- [pkg/util/ebpf/bpf_test.go](pkg/util/ebpf/bpf_test.go)
- [pkg/util/kernel/kernel_version.go](pkg/util/kernel/kernel_version.go)
- [pkg/util/kernel/kernel_version_unsupport.go](pkg/util/kernel/kernel_version_unsupport.go)
- [pkg/util/kernel/version.go](pkg/util/kernel/version.go)
- [test/e2e/android/android_tls_e2e_test.sh](test/e2e/android/android_tls_e2e_test.sh)

</details>



This page provides a high-level guide to diagnosing and resolving the most common issues encountered when deploying eCapture. eCapture relies heavily on kernel features (eBPF, BTF, uprobes) and specific userspace library symbols, which can lead to environment-specific failures.

## Diagnostic Flow

When eCapture fails to start or does not capture expected traffic, use the following diagram to identify the likely component at fault:

**eCapture Diagnostic Logic**
```mermaid
graph TD
    "Start_eCapture" --> "Env_Detection"["detectEnv()"]
    "Env_Detection" --> "Kernel_Check"{"Kernel >= 4.18/5.5?"}
    "Kernel_Check" -- "No" --> "Err_Unsupported_Kernel"["Unsupported Kernel Error"]
    "Kernel_Check" -- "Yes" --> "Cap_Check"{"CAP_BPF/SYS_ADMIN?"}
    "Cap_Check" -- "No" --> "Err_Privilege"["Insufficient Privileges"]
    "Cap_Check" -- "Yes" --> "Probe_Init"["Probe Initialization"]
    "Probe_Init" --> "BTF_Check"{"BTF Enabled?"}
    "BTF_Check" -- "No" --> "Non_CORE_Fallback"["Fallback to Non-CO-RE"]
    "BTF_Check" -- "Yes" --> "Attach_Uprobe"["Attach Uprobe"]
    "Attach_Uprobe" --> "Symbol_Check"{"Symbols Found?"}
    "Symbol_Check" -- "No" --> "Err_Missing_Symbols"["Attach Failure: Missing Symbols"]
    "Symbol_Check" -- "Yes" --> "Running"["Capturing Events"]
```

**Sources:**
* [cli/cmd/env_detection.go:66-78]()
* [pkg/util/ebpf/bpf.go:118-143]()

---

## Common Installation and Runtime Issues

Most issues stem from environmental constraints or library version mismatches.

### BTF and CO-RE Fallback
eCapture prefers **CO-RE (Compile Once – Run Everywhere)** mode, which requires BTF (BPF Type Format) information from the kernel. If `/sys/kernel/btf/vmlinux` is missing, eCapture attempts to find a local `vmlinux` image or checks `CONFIG_DEBUG_INFO_BTF` in the kernel config. If these fail, eCapture falls back to non-CO-RE mode.
* **For details on BTF discovery and non-CO-RE usage, see [Common Installation and Runtime Issues](#5.1).**

### Insufficient Privileges
eCapture requires specific Linux Capabilities to load eBPF programs and attach uprobes.
* **Kernel < 5.8**: Generally requires `CAP_SYS_ADMIN`.
* **Kernel >= 5.8**: Can use `CAP_BPF`, `CAP_PERFMON`, and `CAP_SYS_PTRACE`.
* **For detailed capability requirements and `setcap` examples, see [Common Installation and Runtime Issues](#5.1).**

### Probe Attach Failures
If eCapture starts but fails to attach to a target (e.g., OpenSSL or GoTLS), it is often because:
1. The library path was not automatically detected.
2. The binary is stripped of symbols required for uprobes.
3. The library version is newer than the supported range (e.g., OpenSSL 3.6+ support must be explicitly added).
* **For troubleshooting symbol discovery and library paths, see [Common Installation and Runtime Issues](#5.1).**

**Sources:**
* [pkg/util/ebpf/bpf.go:89-116]()
* [cli/cmd/env_detection.go:47-64]()
* [internal/probe/openssl/config_linux.go:40-75]()

---

## Android and Platform-Specific Issues

Android environments, particularly GKI (Generic Kernel Image) versions, have unique constraints regarding library locations and BTF availability.

### BoringSSL Versioning
Android uses BoringSSL, and eCapture maps specific Android OS versions (e.g., Android 13, 14, 15) to internal eBPF bytecode versions because BoringSSL does not follow standard semver.
* **For Android-specific BoringSSL troubleshooting, see [Android and Platform-Specific Issues](#5.2).**

### Environment Detection on Android
eCapture detects the Android version by reading `/system/build.prop` and looks for libraries in APEX modules (e.g., `/apex/com.android.conscrypt/lib64/libssl.so`).
* **For details on Android path detection and GKI support, see [Android and Platform-Specific Issues](#5.2).**

**Sources:**
* [internal/probe/openssl/config_ecandroid.go:36-62]()
* [internal/probe/openssl/config_ecandroid.go:89-105]()

---

## Reporting a Bug

If you cannot resolve an issue using the troubleshooting guides, please gather the following information before filing a GitHub Issue:

1. **Kernel Info**: Output of `uname -a`.
2. **eCapture Version**: Output of `ecapture -v`.
3. **Debug Logs**: Run eCapture with verbose logging if applicable.
4. **Environment**: Identify if you are running on a "Linux Server", "Android Device", or inside a "Container".

**System Entity Mapping for Reports**
```mermaid
classDiagram
    class IssueReport {
        +String Device
        +String KernelInfo
        +String eCaptureVersion
        +String AdditionalContext
    }
    class HostEnvironment {
        +detectKernel()
        +detectBpfCap()
        +IsContainer()
    }
    IssueReport --> HostEnvironment : gathers data from
```

**Sources:**
* [.github/ISSUE_TEMPLATE/bug_report.md:27-35]()
* [pkg/util/ebpf/bpf.go:173-191]()

---

# Page: Common Installation and Runtime Issues

# Common Installation and Runtime Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.golangci.yml](.golangci.yml)
- [cli/cmd/env_detection.go](cli/cmd/env_detection.go)
- [pkg/util/ebpf/bpf.go](pkg/util/ebpf/bpf.go)
- [pkg/util/ebpf/bpf_linux.go](pkg/util/ebpf/bpf_linux.go)
- [pkg/util/ebpf/bpf_test.go](pkg/util/ebpf/bpf_test.go)
- [pkg/util/ebpf/cgroup_linux.go](pkg/util/ebpf/cgroup_linux.go)
- [pkg/util/kernel/kernel_version.go](pkg/util/kernel/kernel_version.go)
- [pkg/util/kernel/kernel_version_unsupport.go](pkg/util/kernel/kernel_version_unsupport.go)
- [pkg/util/kernel/version.go](pkg/util/kernel/version.go)

</details>



This page documents the most frequent problems encountered when deploying and running eCapture. It covers environment compatibility checks, kernel requirements, and diagnostic steps for resolving probe attachment failures.

## Environment Detection and Kernel Requirements

eCapture performs automated environment checks upon startup to ensure the host system meets the minimum requirements for eBPF operations.

### Unsupported Kernel Version
eCapture relies on specific eBPF features (like `uprobes` and `BTF`) that are version-dependent. The `detectKernel` function validates the host version against architecture-specific thresholds:

| Architecture | Minimum Kernel Version | Source |
| :--- | :--- | :--- |
| **x86_64 (amd64)** | 4.18 | [cli/cmd/env_detection.go:34-36]() |
| **aarch64 (arm64)** | 5.5 | [cli/cmd/env_detection.go:38-40]() |

If your kernel is below these versions, eCapture will exit with an error. Use `uname -a` to verify your kernel version.

### Missing Kernel Configuration
Even with a supported version, specific kernel features must be enabled at compile-time. eCapture checks for:
* `CONFIG_BPF`: Base eBPF support.
* `CONFIG_UPROBES`: Required for hooking userspace libraries (OpenSSL, Go, etc.).
* `CONFIG_ARCH_SUPPORTS_UPROBES`: Architecture-level support for uprobes.

These are validated in the `IsEnableBPF` function [pkg/util/ebpf/bpf.go:146-170]().

**Diagnostic Command:**
```bash
# Check if the current kernel has the required configs
zgrep -E "CONFIG_BPF|CONFIG_UPROBES" /proc/config.gz
# OR
grep -E "CONFIG_BPF|CONFIG_UPROBES" /boot/config-$(uname -r)
```

## BTF and vmlinux Issues

eCapture uses Compile Once – Run Everywhere (CO-RE) by default, which requires BPF Type Format (BTF) information.

### BTF Not Found
If the system does not provide BTF data, eCapture cannot load CO-RE enabled eBPF programs. The `IsEnableBTF` function [pkg/util/ebpf/bpf.go:118-143]() checks for BTF availability in two ways:
1. **Raw BTF:** Presence of `/sys/kernel/btf/vmlinux` [pkg/util/ebpf/bpf_linux.go:29]().
2. **vmlinux ELF:** Scanning filesystem locations for a `vmlinux` image containing BTF [pkg/util/ebpf/bpf_linux.go:37-45]().

### Resolution: Non-CO-RE Fallback
If your environment lacks BTF (common on older kernels or custom distros), you must use the **non-CO-RE** version of eCapture. This version is compiled specifically for your kernel headers and does not require the `vmlinux` BTF file.
* **Build Command:** `make nocore`
* **Requirement:** Kernel headers must be installed (`apt-get install linux-headers-$(uname -r)`).

## Permission and Capability Errors

Running eCapture requires elevated privileges to load eBPF programs and attach probes.

### Insufficient Capabilities
The `detectBpfCap` function [cli/cmd/env_detection.go:47-64]() checks if the process has the necessary permissions. 
* **Kernels < 5.8:** Requires `CAP_SYS_ADMIN`.
* **Kernels >= 5.8:** Requires `CAP_BPF` and `CAP_PERFMON`.

If these are missing, you will see the error: `the current user does not have CAP_BPF to load bpf programs`.

**Resolution:**
* Run with `sudo` or as `root`.
* For Docker, use `--privileged` or explicitly add capabilities: `--cap-add=SYS_PTRACE --cap-add=NET_ADMIN --cap-add=BPF --cap-add=PERFMON`.

## Probe Attachment Failures

A common runtime issue is the failure to attach uprobes to target libraries (e.g., `libssl.so`, `libc.so`).

### Missing Symbols or Wrong Paths
eCapture attempts to automatically find library paths, but it may fail if:
1. The library is in a non-standard path.
2. The library is stripped of symbols (uprobes require symbol names like `SSL_read`).

**Diagnostic Diagram: Probe Attachment Data Flow**
This diagram shows how `detectEnv` and library discovery interact before the eBPF programs are loaded.

```mermaid
graph TD
    subgraph "Userspace Entry"
    A["cli/cmd/env_detection.go:detectEnv()"] --> B{"Check Kernel & Caps"}
    B -- "Fail" --> C["Exit with Error"]
    B -- "Success" --> D["internal/probe/BaseProbe:Start()"]
    end

    subgraph "Library Discovery"
    D --> E["Search for Library Path"]
    E --> F{"Symbol Found?"}
    F -- "No" --> G["Error: failed to find symbol"]
    F -- "Yes" --> H["unix.UprobeEvents"]
    end

    subgraph "Kernel Space"
    H --> I["Attach uprobe to Offset"]
    I --> J["eBPF Program Execution"]
    end
```
Sources: [cli/cmd/env_detection.go:66-78](), [pkg/util/ebpf/bpf.go:89-98]()

### Empty Output Scenarios
If eCapture runs without errors but shows no output:
1. **Wrong Library Path:** The target application is using a different SSL library than the one eCapture detected. Use `--libssl` to manually specify the path.
2. **Container Isolation:** If eCapture is running on the host but the target is in a container, ensure the container's libraries are accessible.
3. **Cgroup V2 Issues:** When using `--cgroupv2`, eCapture uses `GetCgroupIdFromPath` [pkg/util/ebpf/cgroup_linux.go:32]() to filter. If the path is not on a cgroup v2 mount, filtering will fail.

## Containerized Deployment Issues

When running inside a container, eCapture's environment detection behaves differently.

### Container Detection Logic
The `IsContainer` function [pkg/util/ebpf/bpf.go:173-191]() identifies the environment by checking:
* `/proc/1/cgroup`: Looking for `docker` or `kubepods` strings [pkg/util/ebpf/bpf.go:196-223]().
* `/proc/1/sched`: Checking the init process name [pkg/util/ebpf/bpf.go:227-253]().

If a container is detected, eCapture may skip certain BTF configuration checks as they might be inaccessible from within the namespace [pkg/util/ebpf/bpf_test.go:31-34]().

**Diagnostic Flow: Environment Check**

```mermaid
graph TD
    subgraph "ebpf.IsContainer() Logic"
    START["pkg/util/ebpf/bpf.go:IsContainer()"] --> CG["isContainerCgroup()"]
    CG -- "Found /docker or /kubepods" --> TRUE["Return True"]
    CG -- "Not Found" --> SCHED["isContainerSched()"]
    SCHED -- "PID 1 is bash/run-on-arch" --> TRUE
    SCHED -- "PID 1 is systemd/init" --> FALSE["Return False"]
    end
```
Sources: [pkg/util/ebpf/bpf.go:173-253]()

## Gathering Diagnostic Information

If the issues persist, please provide the following information when opening a Bug Report:
1. **Kernel Info:** Output of `uname -a`.
2. **eCapture Version:** Output of `ecapture -v`.
3. **System Config:** If possible, the content of `/proc/config.gz` or `/boot/config-$(uname -r)`.
4. **Environment:** Whether you are running on a Physical Server, VM, or Container (Docker/K8s).

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:27-32]()

---

# Page: Android and Platform-Specific Issues

# Android and Platform-Specific Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agents/pr-agent.md](.github/agents/pr-agent.md)
- [README-zh_Hans.md](README-zh_Hans.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [internal/probe/gotls/config_iface.go](internal/probe/gotls/config_iface.go)
- [internal/probe/gotls/config_iface_test.go](internal/probe/gotls/config_iface_test.go)
- [internal/probe/openssl/config_ecandroid.go](internal/probe/openssl/config_ecandroid.go)
- [internal/probe/openssl/config_iface.go](internal/probe/openssl/config_iface.go)
- [internal/probe/openssl/config_iface_test.go](internal/probe/openssl/config_iface_test.go)
- [internal/probe/openssl/config_linux.go](internal/probe/openssl/config_linux.go)
- [kern/boringssl_a_13_kern.c](kern/boringssl_a_13_kern.c)
- [kern/boringssl_a_14_kern.c](kern/boringssl_a_14_kern.c)
- [kern/boringssl_a_15_kern.c](kern/boringssl_a_15_kern.c)
- [kern/boringssl_a_16_kern.c](kern/boringssl_a_16_kern.c)
- [kern/boringssl_na_kern.c](kern/boringssl_na_kern.c)
- [pkg/util/ebpf/cgroup_ecandroid.go](pkg/util/ebpf/cgroup_ecandroid.go)
- [test/e2e/android/android_tls_e2e_test.sh](test/e2e/android/android_tls_e2e_test.sh)
- [utils/boringssl_android_offset.sh](utils/boringssl_android_offset.sh)
- [utils/boringssl_non_android_offset.sh](utils/boringssl_non_android_offset.sh)

</details>



This page documents the technical nuances, troubleshooting steps, and diagnostic procedures for running eCapture on Android GKI (Generic Kernel Image) and other platform-specific environments. Android presents unique challenges due to its highly customized BoringSSL library, APEX packaging system, and restricted kernel environment.

## Android BoringSSL Version Detection

Unlike standard Linux distributions that use OpenSSL, Android relies on **BoringSSL**. eCapture must identify the specific Android version to apply the correct struct offsets for eBPF hooks.

### Implementation Detail
The `detectOS` function in the Android-specific configuration [internal/probe/openssl/config_ecandroid.go:65-86]() performs the following:
1. Sets the `IsAndroid` and `IsBoringSSL` flags to `true`.
2. Calls `detectAndroidVersion()` to read the system version.
3. Maps the version to a specific eBPF bytecode file (e.g., `boringssl_a_13`).

The `detectAndroidVersion` function [internal/probe/openssl/config_ecandroid.go:89-105]() reads `/system/build.prop` and searches for the `ro.build.version.release=` prefix.

### Supported Android Versions and Bytecode
eCapture maintains specific kernel programs for different Android releases to account for internal BoringSSL changes:

| Android Version | eBPF Suffix | Logic/Offset Source |
| :--- | :--- | :--- |
| Android 13 | `boringssl_a_13` | [kern/boringssl_a_13_kern.c]() |
| Android 14 | `boringssl_a_14` | [kern/boringssl_a_14_kern.c]() |
| Android 15 | `boringssl_a_15` | [kern/boringssl_a_15_kern.c]() |
| Android 16 | `boringssl_a_16` | [kern/boringssl_a_16_kern.c]() |

### Data Flow: Android Version to Hook
The following diagram illustrates how eCapture resolves the correct BoringSSL hooks on Android.

**Android BoringSSL Resolution Path**
```mermaid
graph TD
    subgraph "Userspace Discovery"
        A["CLI Start (tls)"] --> B["detectOpenSSL()"]
        B --> C["Check /apex/com.android.conscrypt/lib64/libssl.so"]
        C --> D["detectOS()"]
        D --> E["Read /system/build.prop"]
        E --> F["Set SslVersion = 'boringssl_a_XX'"]
    end

    subgraph "Bytecode Selection"
        F --> G["Lookup sslVersionBpfMap"]
        G --> H["Select 'boringssl_a_XX_kern.o'"]
    end

    subgraph "Kernel Attachment"
        H --> I["Attach uprobes to SSL_read/SSL_write"]
    end
```
Sources: [internal/probe/openssl/config_ecandroid.go:36-86](), [internal/probe/openssl/libs.go:115-120]()

## GKI and BTF Availability

Android GKI (Generic Kernel Image) kernels typically support BTF (BPF Type Format), which allows eCapture to run in **CO-RE (Compile Once – Run Everywhere)** mode.

### Troubleshooting BTF
If eCapture fails to start with "BTF not found" errors:
1. **Check Kernel Config**: Ensure `CONFIG_DEBUG_INFO_BTF=y` is set [README-zh_Hans.md:161-163]().
2. **Missing vmlinux**: Android environments often lack the standard `/sys/kernel/btf/vmlinux` path found on desktop Linux. eCapture includes embedded BTF information for aarch64 [kern/bpf/arm64/vmlinux.h]().

## Missing Probes on Android

Due to the architectural differences between Android and standard GNU/Linux, several eCapture modules are **not available** or functional on Android:

*   **Bash/Zsh**: Android uses `mksh` (MirBSD Korn Shell) rather than GNU Bash. The `bash` and `zsh` probes target `readline` symbols which are not present in the Android shell environment [internal/probe/bash/]() [internal/probe/zsh/]().
*   **MySQL/Postgres**: These databases are rarely run natively on Android devices. The probes are not compiled into the Android build by default.

## ADB Setup and Execution

To run eCapture on an Android device via ADB, follow these steps derived from the E2E test suite [test/e2e/android/android_tls_e2e_test.sh:18-22]():

1.  **Push Binary**: `adb push ecapture /data/local/tmp/`
2.  **Set Permissions**: `adb shell chmod +x /data/local/tmp/ecapture`
3.  **Run with Root**: eCapture requires root privileges to access eBPF syscalls and attach uprobes.
    ```bash
    adb shell
    su
    /data/local/tmp/ecapture tls -m text
    ```

### Network Interface Detection
In Android emulators, `wlan0` may exist but have no IP address. eCapture's `setDefaultIfname` logic for Android [internal/probe/openssl/config_ecandroid.go:111-131]() attempts to:
1. Check `wlan0`.
2. Fallback to the first "UP" non-loopback interface with an IP address (often `eth0` in emulators).

## Diagnostic Information for Issue Reports

When filing an issue for Android or other platform-specific failures, provide the following diagnostic data:

### 1. System Metadata
*   **Android Version**: From `getprop ro.build.version.release`.
*   **Kernel Version**: From `uname -a`.
*   **CPU Arch**: (e.g., aarch64).

### 2. eCapture Logs
Run with verbose logging and capture the output:
```bash
./ecapture tls --debug
```

### 3. Library Paths
Verify the location of the SSL library eCapture is trying to hook:
```bash
ls -l /apex/com.android.conscrypt/lib64/libssl.so
```
Sources: [internal/probe/openssl/config_ecandroid.go:46-51](), [test/e2e/android/android_tls_e2e_test.sh:37-48]()

## Platform Architecture Mapping

The following diagram bridges the high-level platform concepts to the specific code entities responsible for handling them.

**Platform-Specific Code Entity Map**
```mermaid
graph LR
    subgraph "Platform Context"
        Android["Android GKI"]
        Linux["Standard Linux"]
    end

    subgraph "Code Entities"
        ConfigAndroid["config_ecandroid.go"]
        ConfigLinux["config_linux.go"]
        BoringOffset["boringssl_android_offset.sh"]
        CommonIface["config_iface.go"]
    end

    subgraph "Functionality"
        DetectVer["detectAndroidVersion()"]
        DetectLib["detectOpenSSL()"]
        ValidateCgroup["validateCgroupPath()"]
    end

    Android --> ConfigAndroid
    Linux --> ConfigLinux
    
    ConfigAndroid --> DetectVer
    ConfigAndroid --> DetectLib
    ConfigAndroid --> ValidateCgroup
    
    BoringOffset -.->|Generates| ConfigAndroid
    ConfigLinux --> DetectLib
    ConfigLinux --> ValidateCgroup
    
    ConfigAndroid --> CommonIface
    ConfigLinux --> CommonIface
```
Sources: [internal/probe/openssl/config_ecandroid.go:1-25](), [internal/probe/openssl/config_linux.go:1-26](), [utils/boringssl_android_offset.sh:1-12]()

---

# Page: Detection and Defense

# Detection and Defense

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.golangci.yml](.golangci.yml)
- [README-zh_Hans.md](README-zh_Hans.md)
- [SECURITY.md](SECURITY.md)
- [cli/cmd/env_detection.go](cli/cmd/env_detection.go)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [pkg/util/ebpf/bpf.go](pkg/util/ebpf/bpf.go)
- [pkg/util/ebpf/bpf_linux.go](pkg/util/ebpf/bpf_linux.go)
- [pkg/util/ebpf/bpf_test.go](pkg/util/ebpf/bpf_test.go)

</details>



eCapture is a powerful security auditing tool that leverages eBPF uprobes to intercept plaintext data from encrypted communications. While its primary purpose is legitimate security auditing and debugging, the same technology can be misused for unauthorized data interception. This page provides a high-level overview of how security teams can detect the presence of eCapture or similar eBPF-based tools and the defensive measures available to restrict their execution.

## Detecting eBPF Capture Tools

Detection of eCapture involves monitoring the system for specific eBPF artifacts and process behaviors. Because eCapture must interact with the kernel to load its probes, it leaves traces in standard Linux debugging and tracing subsystems.

### eBPF Program and Map Inspection
Security teams can use standard kernel tools to identify active probes. eCapture loads `uprobe` type programs that target functions such as `SSL_read`, `SSL_write`, and `SSL_do_handshake` within libraries like `libssl.so` [docs/defense-detection.md:13-17]().

*   **bpftool**: Running `bpftool prog list` allows administrators to see all loaded eBPF programs. Probes targeting SSL/TLS libraries will typically appear as `uprobe` types [docs/defense-detection.md:11-15]().
*   **Tracing Events**: The kernel maintains a list of registered uprobe events in the debug filesystem. Checking `/sys/kernel/debug/tracing/uprobe_events` for strings like "ssl", "gnutls", or "nspr" can reveal active interception points [docs/defense-detection.md:23-27]().
*   **Perf Buffers**: eCapture uses perf event arrays to transfer data from the kernel to userspace. These can be inspected via `bpftool map list | grep -i perf` [docs/defense-detection.md:33-34]().

### Process and System Monitoring
Beyond kernel artifacts, eCapture can be detected through process auditing and network monitoring:
*   **Auditd**: Monitoring the `bpf()` system call can catch any tool attempting to load eBPF programs [docs/defense-detection.md:46-46]().
*   **Network Artifacts**: If eCapture is configured for remote streaming (e.g., via eCaptureQ), it may listen on its default port `28256` [docs/defense-detection.md:143-149]().

For detailed detection commands and log examples, see [Detecting eBPF Capture Tools](#6.1).

## Defense Strategies

Defending against unauthorized eBPF capture involves a "defense in depth" approach, ranging from kernel-level restrictions to container security hardening.

### Restricting eBPF Access
The most effective defense is limiting who can execute eBPF operations. On modern kernels (>= 5.8), BPF capabilities are granular.
*   **Sysctl**: Unprivileged eBPF can be disabled entirely by setting `kernel.unprivileged_bpf_disabled=1` [docs/defense-detection.md:64-64]().
*   **Linux Capabilities**: eCapture requires specific capabilities like `CAP_BPF`, `CAP_PERFMON`, and `CAP_SYS_PTRACE` [docs/minimum-privileges.md:11-16](). Restricting these prevents the tool from functioning.

### Security Modules and Container Hardening
*   **LSMs**: AppArmor or SELinux profiles can be used to deny the `bpf` system call to specific users or applications [docs/defense-detection.md:76-85]().
*   **Docker Security**: Avoid running containers with `--privileged=true`, as this grants full host access and bypasses most protections [docs/minimum-privileges.md:104-104](). Instead, use the specific `--cap-add` flags for only the required capabilities [docs/minimum-privileges.md:81-90]().

For implementation details on these defenses, see [Defense Strategies and Responsible Use](#6.2).

## Legitimate Boundary and Responsible Use

eCapture is designed with a "legitimate boundary" for security professionals. The tool performs environment checks at startup to ensure it has the necessary permissions [cli/cmd/env_detection.go:66-78]().

### Security Entity Mapping
The following diagram bridges the natural language of security requirements to the specific code entities responsible for enforcing or verifying them.

**Diagram: eCapture Environment and Permission Validation**
```mermaid
graph TD
    subgraph "Code Entity Space"
        E["detectEnv()"] -- "calls" --> K["detectKernel()"]
        E -- "calls" --> C["detectBpfCap()"]
        K -- "uses" --> HV["kernel.HostVersion()"]
        C -- "uses" --> CG["unix.Capget()"]
    end

    subgraph "System/Security Boundary"
        KB["Kernel Version Check"]
        CB["Linux Capabilities Check"]
        CAP["CAP_BPF / CAP_SYS_ADMIN"]
    end

    E -.-> KB
    E -.-> CB
    HV -.-> KB
    CG -.-> CAP
    CAP -.-> CB
```
Sources: [cli/cmd/env_detection.go:26-78](), [pkg/util/kernel/kernel.go]()

### Responsible Use Guidelines
Security teams deploying eCapture should follow these principles:
1.  **Authorization**: Obtain written consent before production deployment [docs/defense-detection.md:155-155]().
2.  **Scope Limitation**: Use the `--pid` flag to target only the necessary processes [docs/defense-detection.md:156-156]().
3.  **Data Handling**: Treat captured plaintext as sensitive data (PII/Credentials) [docs/defense-detection.md:157-157]().

**Sources:**
* [docs/defense-detection.md:1-173]()
* [docs/minimum-privileges.md:1-154]()
* [cli/cmd/env_detection.go:1-79]()
* [SECURITY.md:1-84]()

---

# Page: Detecting eBPF Capture Tools

# Detecting eBPF Capture Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh_Hans.md](README-zh_Hans.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [kern/common.h](kern/common.h)
- [kern/ecapture.h](kern/ecapture.h)
- [kern/tc.h](kern/tc.h)
- [pkg/util/ebpf/bpf.go](pkg/util/ebpf/bpf.go)
- [pkg/util/ebpf/bpf_linux.go](pkg/util/ebpf/bpf_linux.go)
- [pkg/util/ebpf/bpf_test.go](pkg/util/ebpf/bpf_test.go)

</details>



eCapture is a powerful security auditing tool that leverages eBPF (Extended Berkeley Packet Filter) to intercept plaintext traffic and system activity without modifying target binaries or requiring CA certificates. Because eBPF tools operate primarily within the kernel, they can be difficult to detect using traditional process-monitoring tools. This page provides technical details on how security teams and SREs can detect unauthorized instances of eCapture or similar eBPF-based capture tools.

## Detection Mechanisms

### 1. Inspecting Active eBPF Programs
The primary method for detecting eBPF activity is using the `bpftool` utility. eCapture loads several types of programs, most notably `uprobes` for userspace function hooking (e.g., OpenSSL) and `TC` (Traffic Control) programs for network packet capture.

**Detection Command:**
```bash
# List all loaded eBPF programs
sudo bpftool prog list

# Specifically look for uprobe-type programs
sudo bpftool prog list | grep -i uprobe
```

When eCapture is running, you will see programs associated with its probes. For example, the `tls` probe attaches to `SSL_read` and `SSL_write` [internal/probe/tls.go](). The kernel-side programs are defined in C and compiled into ELF objects [kern/common.h:86-88]().

### 2. Monitoring Uprobe Events
Uprobes are userspace probes that eCapture uses to hook into libraries like `libssl.so`, `libgnutls.so`, or `libnspr4.so`. These registrations are visible in the tracefs file system.

**Detection Command:**
```bash
# Check registered uprobe events
sudo cat /sys/kernel/debug/tracing/uprobe_events

# Filter for common SSL/TLS library hooks
sudo cat /sys/kernel/debug/tracing/uprobe_events | grep -E "ssl|SSL|gnutls|nspr"
```

eCapture targets specific function symbols such as `SSL_read`, `SSL_write`, and `SSL_do_handshake` [docs/defense-detection.md:17-18](). Any unexpected entries in `uprobe_events` targeting these sensitive cryptographic functions are a strong indicator of capture activity.

### 3. Analyzing BPF Maps and Perf Buffers
eBPF programs use maps to communicate with userspace. eCapture extensively uses `BPF_MAP_TYPE_PERF_EVENT_ARRAY` to stream captured plaintext from the kernel to the Go control plane [kern/tc.h:58-63]().

**Detection Command:**
```bash
# List all BPF maps and look for perf_event_array types
sudo bpftool map list | grep -i perf
```

### 4. System Call Auditing (auditd)
While eBPF programs run in the kernel, the initial loading and attachment require the `bpf()` system call. Monitoring this syscall provides a high-fidelity audit trail of any tool attempting to load eBPF bytecode.

**Auditd Configuration:**
```bash
# Monitor the bpf() system call
sudo auditctl -a always,exit -F arch=b64 -S bpf -k bpf_activity

# Monitor the perf_event_open() call used for buffers
sudo auditctl -a always,exit -F arch=b64 -S perf_event_open -k perf_event
```

### 5. Privileged Container Inspection
In containerized environments (Docker/K8s), eCapture typically requires elevated privileges, such as `--privileged=true` or specific capabilities like `CAP_SYS_ADMIN`, `CAP_BPF`, and `CAP_PERFMON` [docs/minimum-privileges.md:9-16]().

**Detection Command:**
```bash
# Find containers running with privileged host access
docker ps --format '{{.Names}}' | xargs -I {} docker inspect --format='{{.Name}}: Privileged={{.HostConfig.Privileged}}' {}
```

## Architectural Data Flow and Detection Points

The following diagram illustrates how eCapture hooks into the system and where detection mechanisms can intercept its presence.

**Detection Surface Map**
```mermaid
graph TD
    subgraph "Userspace (Target Process)"
        A["libssl.so / SSL_read"] -- "Uprobe Hook" --> B["Kernel eBPF Program"]
    end

    subgraph "Kernel Space"
        B -- "Write Data" --> C["BPF Perf Buffer (Map)"]
        D["TC Classifier"] -- "Packet Capture" --> C
    end

    subgraph "Userspace (eCapture Control Plane)"
        E["eCapture Go Binary"] -- "bpf() Syscall" --> B
        C -- "Poll Events" --> E
    end

    subgraph "Detection Points"
        DP1["bpftool prog list"] -.-> B
        DP2["uprobe_events"] -.-> A
        DP3["auditd (bpf syscall)"] -.-> E
        DP4["bpftool map list"] -.-> C
    end
```
*Sources: [docs/defense-detection.md:7-47](), [kern/tc.h:58-63](), [docs/minimum-privileges.md:31-33]()*

## Mapping Code Entities to Detection Signatures

Security engineers can look for specific code signatures that identify eCapture. The tool uses a consistent naming convention for its maps and internal structures.

| Code Entity (C/Go) | Type | Detection Signature / Path |
| :--- | :--- | :--- |
| `skb_events` | `BPF_MAP_TYPE_PERF_EVENT_ARRAY` | Visible via `bpftool map list` [kern/tc.h:63]() |
| `network_map` | `BPF_MAP_TYPE_LRU_HASH` | Used for connection tracking [kern/tc.h:78]() |
| `target_pid` | `volatile const u64` | Configurable via `.rodata` [kern/common.h:68]() |
| `ecapture` | Process Name | Visible in `ps aux` or `top` [docs/defense-detection.md:40]() |
| `28256` | TCP Port | Default port for Remote Config API [docs/defense-detection.md:149]() |

**Control Plane to Kernel Interaction**
```mermaid
sequenceDiagram
    participant CLI as "cli/cmd (Go)"
    participant Loader as "internal/probe (Go)"
    participant Kernel as "Kernel (BPF Subsystem)"
    participant Target as "Target App (OpenSSL)"

    CLI->>Loader: Initialize Probe (e.g. TLS)
    Loader->>Kernel: bpf_prog_load() (Signature: auditd bpf_activity)
    Loader->>Kernel: bpf_obj_get_info_by_fd() (Signature: bpftool prog list)
    Loader->>Target: Attach Uprobe (Signature: /sys/kernel/debug/tracing/uprobe_events)
    Target->>Kernel: Trigger Hook (Signature: Perf Buffer Usage)
    Kernel->>Loader: Send Plaintext Event
```
*Sources: [docs/defense-detection.md:9-47](), [kern/common.h:18-26](), [docs/minimum-privileges.md:122-126]()*

## Defensive Strategies

To prevent unauthorized use of eCapture, the following host-hardening measures are recommended:

1.  **Restrict Unprivileged BPF**: Disable the ability for non-root users to use eBPF by setting `kernel.unprivileged_bpf_disabled=1` via sysctl [docs/defense-detection.md:63-68]().
2.  **LSM Enforcement**: Use AppArmor or SELinux to deny the `bpf` capability and access to `sys_admin` or `perfmon` for unauthorized binaries [docs/defense-detection.md:75-84]().
3.  **Kernel Lockdown**: Enable Kernel Lockdown mode (Integrity or Confidentiality) to restrict access to BPF and debugfs features that allow memory inspection.
4.  **Auditd Rules**: Deploy permanent audit rules to alert on any `uprobe_events` modification or `bpf()` system calls [docs/defense-detection.md:100-112]().

*Sources: [docs/defense-detection.md:56-115](), [SECURITY.md:70-74]()*

---

# Page: Defense Strategies and Responsible Use

# Defense Strategies and Responsible Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README-zh_Hans.md](README-zh_Hans.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/defense-detection.md](docs/defense-detection.md)
- [docs/example-outputs.md](docs/example-outputs.md)
- [docs/minimum-privileges.md](docs/minimum-privileges.md)
- [docs/performance-benchmarks.md](docs/performance-benchmarks.md)
- [docs/release-verification.md](docs/release-verification.md)
- [main.go](main.go)

</details>



This page provides comprehensive technical guidance for security teams on defending against unauthorized eBPF-based capture and establishes the responsible use framework for legitimate eCapture deployments. As eBPF provides deep observability into kernel and userspace memory, it is critical to implement a "defense-in-depth" strategy to monitor and restrict its usage.

## 1. System-Level Defenses

Defending against unauthorized eBPF tools involves restricting the ability to load eBPF programs and monitoring the kernel's tracing infrastructure.

### 1.1 Restricting eBPF Access via sysctl
The most effective global defense is disabling unprivileged eBPF. While eCapture typically requires elevated privileges, preventing unprivileged users from interacting with the BPF subsystem reduces the attack surface.

| Parameter | Recommended Value | Description |
|-----------|-------------------|-------------|
| `kernel.unprivileged_bpf_disabled` | `1` | Disables the `bpf()` syscall for unprivileged users. |
| `kernel.kptr_restrict` | `2` | Hides kernel symbol addresses in `/proc/kallsyms`, making kprobe-based attacks harder. |

**Implementation:**
```bash
# Apply immediately
sudo sysctl -w kernel.unprivileged_bpf_disabled=1
# Make persistent
echo "kernel.unprivileged_bpf_disabled=1" | sudo tee /etc/sysctl.d/99-disable-bpf.conf
```
*Sources: [docs/defense-detection.md:58-68]()*

### 1.2 Linux Security Modules (LSM)
Security modules like AppArmor and SELinux provide fine-grained control over the `bpf()` system call and the capabilities required by eCapture.

#### AppArmor Profile
You can create a profile that explicitly denies the capabilities eCapture needs to function:
* `CAP_BPF`
* `CAP_PERFMON`
* `CAP_SYS_PTRACE`
* `CAP_NET_ADMIN`

*Sources: [docs/defense-detection.md:72-85](), [docs/minimum-privileges.md:11-16]()*

## 2. Comprehensive Auditing with auditd

To detect tools like eCapture, security teams should monitor the `bpf()` and `perf_event_open()` system calls, as well as modifications to the tracing filesystem.

### Audit Rule Configuration
The following ruleset tracks the lifecycle of eBPF programs and uprobe registration:

```bash
# Monitor bpf() system calls (Loading programs/maps)
-a always,exit -F arch=b64 -S bpf -k ebpf_usage

# Monitor perf_event_open (Used for perf buffer data exfiltration)
-a always,exit -F arch=b64 -S perf_event_open -k perf_event

# Monitor uprobe registration (eCapture hooks)
-w /sys/kernel/debug/tracing/uprobe_events -p wa -k uprobe_modification
```
*Sources: [docs/defense-detection.md:95-115]()*

## 3. Container Security Hardening

eCapture is often run within Docker for portability. Security teams must enforce "Least Privilege" for containers to prevent them from becoming a vector for host-wide traffic interception.

### Avoiding --privileged
The `--privileged` flag disables all security profiles (AppArmor/Seccomp) and grants all capabilities. Instead, use specific capability grants.

**Secure Docker Execution Pattern:**
```bash
docker run --rm \
  --cap-add=BPF \
  --cap-add=PERFMON \
  --cap-add=NET_ADMIN \
  --cap-add=SYS_PTRACE \
  --pid=host \
  --net=host \
  -v /sys/kernel/debug:/sys/kernel/debug:ro \
  -v /sys/fs/bpf:/sys/fs/bpf \
  gojue/ecapture:latest tls
```
*Sources: [docs/minimum-privileges.md:75-90](), [docs/defense-detection.md:117-135]()*

## 4. Detection Logic and Code Entities

Detecting eCapture involves correlating system state with known eCapture behaviors. eCapture hooks specific functions in SSL/TLS libraries (e.g., `SSL_read`, `SSL_write`) using uprobes.

### Detection Flow: From System State to Code Entity
The following diagram illustrates how an administrator can trace a running eCapture instance back to its kernel-level hooks.

**eBPF Tool Detection Mapping**
```mermaid
graph TD
    subgraph "System Observability Space"
        A["bpftool prog list"] -- "Finds" --> B["uprobe programs"]
        C["/sys/kernel/debug/tracing/uprobe_events"] -- "Lists" --> D["Hooked Functions"]
        E["ss -tlnp"] -- "Detects" --> F["Port 28256 (HTTP API)"]
    end

    subgraph "eCapture Code Entity Space"
        B --> G["EBPFProbeOPENSSL (internal/probe)"]
        D --> H["SSL_read / SSL_write (OpenSSL)"]
        F --> I["HttpServer (cli/cmd/env_detection.go)"]
    end

    G -.-> H
    I -.-> G
```
*Sources: [docs/defense-detection.md:7-34](), [docs/example-outputs.md:41-42](), [docs/minimum-privileges.md:122-125]()*

## 5. Responsible Use Guidelines

For security and SRE teams using eCapture legitimately, the following requirements ensure compliance and data safety.

### 5.1 Authorization and Scope
1.  **Written Authorization**: Deployment in production must be preceded by a formal Change Request (CR) or security authorization.
2.  **Scope Limitation**: Always use the `--pid` or `--uid` flags to restrict capture to the specific application under investigation. Capturing system-wide traffic increases the risk of accidental PII (Personally Identifiable Information) exposure.
    *   *Note*: On kernels < 5.2, these filters may be silently ignored; eCapture provides a warning in such cases [CHANGELOG.md:7]().

### 5.2 Data Handling and Privacy
Captured plaintext may contain sensitive credentials, session tokens, or private user data.
*   **Encryption at Rest**: If saving to files (e.g., `--pcapfile`), ensure the destination directory has restricted permissions.
*   **Retention**: Delete capture files immediately after the analysis session is complete.
*   **Audit Trail**: Maintain a log of who executed eCapture, the target PID, and the duration of the capture.

### 5.3 Integrity Verification
Operators must verify the integrity of the eCapture binary before execution to ensure it has not been tampered with.

**Verification Workflow**
```mermaid
graph LR
    subgraph "Verification Process"
        V1["Download Binary"] --> V2["Download SHA256SUMS"]
        V2 --> V3["sha256sum -c"]
        V3 -- "Match" --> V4["Authorized Execution"]
        V3 -- "Mismatch" --> V5["Security Incident Report"]
    end
    
    subgraph "Release Entities"
        V2 -.-> R1["SHA256SUMS file"]
        V1 -.-> R2["ecapture-vX.Y.Z-linux-amd64.tar.gz"]
    end
```
*Sources: [docs/release-verification.md:5-24](), [SECURITY.md:64-67]()*

## 6. Security Summary Table

| Defense Layer | Mechanism | Effectiveness |
|---------------|-----------|---------------|
| **Prevention** | `sysctl kernel.unprivileged_bpf_disabled=1` | High (Prevents unprivileged access) |
| **Restriction** | LSM (AppArmor/SELinux) | High (Granular control over capabilities) |
| **Detection** | `auditd` monitoring `bpf()` syscalls | Medium (Detects activity, but doesn't block) |
| **Observation** | `bpftool prog list` | High (Identifies active kernel hooks) |
| **Hardening** | Specific Capability Grants (`CAP_BPF`) | High (Avoids `--privileged` risks) |

*Sources: [docs/defense-detection.md:56-115](), [docs/minimum-privileges.md:1-34]()*

---

# Page: Architecture

# Architecture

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



This page provides a high-level overview of the eCapture internal architecture. Following the v2.0.0 refactoring, eCapture has moved from a legacy structure to a standardized three-layer architecture designed for extensibility, performance, and clean separation of concerns. [CHANGELOG.md:97-113]()

## Three-Layer Design

eCapture is structured into three distinct layers that manage the lifecycle of data from the kernel to the end user.

1.  **eBPF Kernel Layer**: C programs compiled into eBPF bytecode (CO-RE and non-CO-RE). These programs use `uprobes`, `kprobes`, and `TC` classifiers to intercept plaintext data and metadata. [Makefile:118-160]()
2.  **Userspace Probe Layer**: Go modules located in `internal/probe` that manage the loading of eBPF programs, attachment of probes, and the initial decoding of events from the perf/ring buffers. [CHANGELOG.md:98-106]()
3.  **CLI & Output Layer**: The user interface (Cobra CLI) and the formatting pipeline that encodes events into text, JSON, or PCAPNG formats for delivery to various sinks. [cli/cmd/root.go:38-41]()

### Architecture Component Map

The following diagram bridges the natural language concepts of the capture system to the specific Go and C entities.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Kernel-Space (C)"
        K1["kern/openssl_kern.c"]
        K2["kern/bash_kern.c"]
    end

    subgraph "Userspace-Control (Go)"
        P1["internal/probe/openssl"]
        P2["internal/probe/bash"]
        F1["internal/factory"]
    end

    subgraph "Event-Pipeline (Go)"
        EP["pkg/event_processor"]
        OUT["internal/output"]
    end

    K1 -- "PerfBuffer" --> P1
    K2 -- "PerfBuffer" --> P2
    P1 -- "IEvent" --> EP
    P2 -- "IEvent" --> EP
    F1 -- "Instantiates" --> P1
    EP -- "Decoded Data" --> OUT
```
Sources: [CHANGELOG.md:103-107](), [internal/probe/probe.go:1-20](), [Makefile:118-125]()

## Core Frameworks

### Probe Framework
The `internal/probe` package implements a template-method pattern. Every probe (e.g., `tls`, `bash`, `mysqld`) implements the `IProbe` interface. This allows the core engine to manage all probes using a unified lifecycle: `Init()`, `Start()`, and `Close()`. [CHANGELOG.md:103-106]()

*   **BaseProbe**: Provides common functionality for eBPF bytecode loading and map management.
*   **Factory Pattern**: Probes are registered in `internal/factory`, allowing the CLI to dynamically instantiate the correct module based on user subcommands.

For details, see [Probe Framework and Extension Mechanism](#7.2).

### Event Processing Pipeline
Once data leaves the eBPF kernel space, it enters a multi-stage pipeline. The `pkg/event_processor` handles complex tasks like reassembling fragmented SSL reads/writes and identifying protocols (HTTP/1.1 vs HTTP/2). [CHANGELOG.md:107-109]()

**Data Path Diagram**
```mermaid
sequenceDiagram
    participant K as "Kernel (eBPF)"
    participant P as "internal/probe"
    participant EP as "pkg/event_processor"
    participant W as "internal/output/Writer"

    K->>P: "Raw Perf Event"
    P->>EP: "Dispatch(IEvent)"
    Note over EP: "UUID Affinity Scheduling"
    EP->>EP: "Protocol Parsing (IParser)"
    EP->>W: "Formatted Output"
```
Sources: [CHANGELOG.md:116-120](), [pkg/event_processor/processor.go:1-50]()

## Sub-pages

This architecture is explored in detail across the following chapters:

*   **[Three-layer Architecture](#7.1)**: Detailed look at the C-to-Go boundary, CO-RE vs. non-CO-RE loading, and the role of `ebpfmanager`.
*   **[Probe Framework and Extension Mechanism](#7.2)**: Deep dive into the `internal/domain` interfaces and how to use the `BaseProbe` template.
*   **[Event Processing Pipeline](#7.3)**: Analysis of the `eventWorker` loop, UUID-based affinity for connection tracking, and protocol parsers.

## Directory Structure Summary

| Package | Responsibility |
| :--- | :--- |
| `kern/` | eBPF C source code for all probes. |
| `ebpfassets/` | Embedded eBPF bytecode (generated by `go-bindata`). |
| `internal/probe/` | Userspace management logic for specific probes. |
| `pkg/event_processor/` | Protocol reassembly and stateful event parsing. |
| `internal/output/` | Encoders (JSON/Text) and Writers (File/TCP/WebSocket). |

Sources: [CHANGELOG.md:98-106](), [Makefile:162-173]()

---

# Page: Three-layer Architecture

# Three-layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/init_env.sh](builder/init_env.sh)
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
- [variables.mk](variables.mk)

</details>



This page describes the internal design of eCapture, which is organized into three distinct layers: the **eBPF Kernel Layer**, the **Userspace Probe Layer**, and the **CLI/Output Layer**. This architecture ensures a clean separation between high-performance data collection in the kernel and complex event processing and distribution in userspace.

## Architectural Overview

The following diagram illustrates the data flow from the kernel hooks to the final output destination.

### System Data Path Diagram
```mermaid
graph TD
    subgraph "Kernel Space (C Programs)"
        A["eBPF Programs (uprobe/kprobe/TC)"] -- "BPF_MAP_TYPE_PERF_EVENT_ARRAY" --> B["Perf/Ring Buffer"]
        A -- "BPF_MAP_TYPE_HASH / PERCPU_ARRAY" --> C["BPF Maps (State/Context)"]
     graph
    
    subgraph "Userspace Probe Layer (Go Modules)"
        D["internal/probe Modules"] -- "Listen" --> B
        D -- "Read/Update" --> C
        D -- "Dispatch Event" --> E["pkg/event_processor"]
    end

    subgraph "CLI/Output Layer (Go/Cobra)"
        F["cli/cmd Subcommands"] -- "Configure" --> D
        E -- "Encoded Data" --> G["internal/output (Writers/Encoders)"]
        G --> H["Stdout / File / TCP / WebSocket"]
    end

    [kern/openssl_kern.c] --> A
    [internal/probe/openssl/probe.go] --> D
    [cli/cmd/tls.go] --> F
    [internal/output/writer.go] --> G
```
**Sources:** [kern/openssl.h:74-135](), [internal/probe/](https://github.com/gojue/ecapture/tree/master/internal/probe), [cli/](https://github.com/gojue/ecapture/tree/master/cli)

---

## 1. eBPF Kernel Layer
The kernel layer consists of C programs compiled into eBPF bytecode. These programs are responsible for intercepting function calls or network packets with minimal overhead.

### Implementation Details
*   **Hooks:** Uses `uprobe` for user-space library functions (e.g., `SSL_read` in OpenSSL), `kprobe` for kernel functions, and `TC` (Traffic Control) classifiers for network packet capture [kern/tc.h:136-150]().
*   **Data Structures:** 
    *   `ssl_data_event_t`: Captures plaintext and metadata from TLS libraries [kern/openssl.h:28-39]().
    *   `skb_data_event_t`: Captures network packet metadata [kern/tc.h:30-37]().
*   **State Management:** Uses BPF Maps like `active_ssl_read_args_map` to store function arguments across `uprobe` (entry) and `uretprobe` (return) [kern/openssl.h:97-102]().
*   **Memory Efficiency:** Employs `BPF_MAP_TYPE_PERCPU_ARRAY` (e.g., `data_buffer_heap`) to act as a "heap" for large event structures, bypassing the 512-byte eBPF stack limit [kern/openssl.h:113-118]().

### CO-RE vs. Non-CO-RE Loading
eCapture supports two modes for loading eBPF bytecode:
1.  **CO-RE (Compile Once – Run Everywhere):** Uses BTF (BPF Type Format) to handle kernel structure offset changes dynamically. It requires `vmlinux.h` [kern/ecapture.h:18-25]().
2.  **Non-CO-RE:** Compiles against specific kernel headers at build time. Used for older kernels or Android versions without BTF support. It uses standard Linux headers [kern/ecapture.h:27-53]().

**Sources:** [kern/ecapture.h:18-88](), [kern/openssl.h:28-118](), [Makefile:117-160]()

---

## 2. Userspace Probe Layer
This layer acts as the bridge between the kernel and the application logic. It is implemented in Go and resides primarily in `internal/probe`.

### Core Responsibilities
*   **Binary Discovery:** Automatically finds the path to shared libraries (like `libssl.so`) or target binaries [README.md:108-110]().
*   **Lifecycle Management:** Manages the loading of eBPF programs, attaching hooks to specific symbols (e.g., `SSL_write`), and polling the perf/ring buffers.
*   **Event Dispatching:** Reads raw bytes from the kernel, decodes them into Go structures, and sends them to the `event_processor`.

### Code Entity Mapping
```mermaid
classDiagram
    class Probe {
        <<interface>>
        +Init(Config) error
        +Start() error
        +Stop() error
    }
    class BaseProbe {
        +Module eBPFManager
        +attachUprobes()
    }
    class OpenSSLProbe {
        +handleEvents()
    }
    Probe <|.. BaseProbe
    BaseProbe <|-- OpenSSLProbe
```
**Sources:** [CHANGELOG.md:98-106](), [internal/probe/](https://github.com/gojue/ecapture/tree/master/internal/probe)

---

## 3. CLI and Output Layer
The outermost layer handles user interaction and data formatting.

### CLI (Cobra Commands)
The CLI uses the Cobra framework to define subcommands for each probe (e.g., `tls`, `gotls`, `mysqld`). Each command translates CLI flags into a `Configuration` object passed to the probe [cli/main.go:6-10]().

### Output Pipeline (Writer/Encoder Composition)
Captured data can be formatted and sent to multiple destinations:
*   **Encoders:** Transform events into `Text`, `JSON`, or `Protobuf` formats.
*   **Writers:** Direct the encoded data to `Stdout`, `File`, `TCP` sockets, or `WebSocket` (eCaptureQ) [README.md:114-120]().
*   **Pcap Writer:** A specialized writer that wraps plaintext into valid Ethernet/IP/TCP packets to create `.pcapng` files for Wireshark [README.md:120-132]().

| Output Component | Implementation | Purpose |
| :--- | :--- | :--- |
| **Encoder** | `internal/output/encoder` | Logic for JSON/Text/Hex formatting |
| **Writer** | `internal/output/writer` | Interface for file/network IO |
| **eCaptureQ** | `pkg/ecaptureq` | WebSocket-based remote streaming |

**Sources:** [main.go:1-12](), [README.md:114-153](), [CHANGELOG.md:116-119]()

---

## Full Data Path Summary

1.  **Trigger:** A user application calls `SSL_write()`.
2.  **Kernel Hook:** The `uprobe` in `kern/openssl_kern.c` triggers, copying the buffer into an eBPF map [kern/openssl.h:163-190]().
3.  **Buffer Transfer:** The kernel program pushes the data to the `tls_events` perf buffer [kern/openssl.h:187-188]().
4.  **Userspace Polling:** The `internal/probe/openssl` module receives the raw event from the buffer.
5.  **Processing:** The `pkg/event_processor` identifies the protocol (e.g., HTTP/2) and formats the event.
6.  **Output:** The `internal/output` writer prints the plaintext to the terminal or saves it to a file based on CLI flags [README.md:77-90]().

**Sources:** [kern/openssl.h:163-190](), [README.md:77-90](), [CHANGELOG.md:107-109]()

---

# Page: Probe Framework and Extension Mechanism

# Probe Framework and Extension Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agents/pr-agent.md](.github/agents/pr-agent.md)
- [docs/refactoring-guide.md](docs/refactoring-guide.md)
- [internal/config/base_config.go](internal/config/base_config.go)
- [internal/domain/configuration.go](internal/domain/configuration.go)
- [internal/domain/perf_event.go](internal/domain/perf_event.go)
- [internal/probe/base/base_probe.go](internal/probe/base/base_probe.go)
- [internal/probe/base/perf_reorder.go](internal/probe/base/perf_reorder.go)
- [internal/probe/base/perf_reorder_test.go](internal/probe/base/perf_reorder_test.go)
- [internal/probe/bash/bash_probe.go](internal/probe/bash/bash_probe.go)
- [internal/probe/gotls/config.go](internal/probe/gotls/config.go)
- [internal/probe/gotls/config_iface.go](internal/probe/gotls/config_iface.go)
- [internal/probe/gotls/config_iface_test.go](internal/probe/gotls/config_iface_test.go)
- [internal/probe/gotls/event.go](internal/probe/gotls/event.go)
- [internal/probe/gotls/event_test.go](internal/probe/gotls/event_test.go)
- [internal/probe/gotls/gotls_probe.go](internal/probe/gotls/gotls_probe.go)
- [internal/probe/mysql/mysql_probe.go](internal/probe/mysql/mysql_probe.go)
- [internal/probe/openssl/config.go](internal/probe/openssl/config.go)
- [internal/probe/openssl/config_ecandroid.go](internal/probe/openssl/config_ecandroid.go)
- [internal/probe/openssl/config_iface.go](internal/probe/openssl/config_iface.go)
- [internal/probe/openssl/config_iface_test.go](internal/probe/openssl/config_iface_test.go)
- [internal/probe/openssl/config_linux.go](internal/probe/openssl/config_linux.go)
- [internal/probe/openssl/config_test.go](internal/probe/openssl/config_test.go)
- [internal/probe/openssl/openssl_probe.go](internal/probe/openssl/openssl_probe.go)
- [internal/probe/postgres/postgres_probe.go](internal/probe/postgres/postgres_probe.go)
- [internal/probe/zsh/zsh_probe.go](internal/probe/zsh/zsh_probe.go)
- [test/e2e/android/android_tls_e2e_test.sh](test/e2e/android/android_tls_e2e_test.sh)

</details>



The eCapture probe framework is designed to provide a consistent lifecycle and data flow for various eBPF-based capture targets (TLS, Databases, Shells). It abstracts the complexities of eBPF map management, event decoding, and output dispatching into a set of modular interfaces and base templates.

## Domain Interfaces

The foundation of the framework resides in `internal/domain/`, defining the contracts that all probes and their associated entities must satisfy.

### 1. Probe Interface
Defines the lifecycle of a capture module.
*   **`Initialize(ctx, Configuration)`**: Sets up the probe with its specific configuration [internal/probe/base/base_probe.go:73-135]().
*   **`Start(ctx)`**: Activates the eBPF programs and begins event polling [internal/probe/base/base_probe.go:139-147]().
*   **`Stop(ctx)`**: Halts event collection [internal/probe/base/base_probe.go:150-158]().
*   **`Close()`**: Releases all resources, including eBPF managers and file handles [internal/probe/base/base_probe.go:173-215]().

### 2. Configuration Interface
Defines how a probe is parameterized. Most probes extend `BaseConfig` to inherit common filtering flags like PID, UID, and BTF mode [internal/domain/configuration.go:20-77]().

### 3. Event and EventDecoder
*   **`Event`**: Represents a single unit of captured data (e.g., `GoTLSDataEvent`). It must implement methods for timestamping and metadata retrieval [internal/probe/gotls/event.go:54-74]().
*   **`EventDecoder`**: Responsible for deserializing raw bytes from the eBPF perf/ring buffer into an `Event` object [internal/probe/gotls/event.go:77-153]().

---

## Core Framework Architecture

The following diagram maps the natural language concepts of the framework to the specific code entities that implement them.

### Code Entity Mapping
```mermaid
graph TD
    subgraph "Domain Contracts (internal/domain/)"
        IProbe["interface Probe"]
        IConfig["interface Configuration"]
        IEvent["interface Event"]
    end

    subgraph "Framework Templates (internal/probe/base/)"
        BaseProbe["struct BaseProbe"]
        BaseProbe -- implements --> IProbe
    end

    subgraph "Concrete Implementation (internal/probe/gotls/)"
        GoTLSProbe["struct Probe"]
        GoTLSConfig["struct Config"]
        GoTLSDataEvent["struct GoTLSDataEvent"]
        
        GoTLSProbe -- embeds --> BaseProbe
        GoTLSConfig -- embeds --> BaseConfig
        GoTLSDataEvent -- implements --> IEvent
    end

    subgraph "Common Config (internal/config/)"
        BaseConfig["struct BaseConfig"]
        BaseConfig -- implements --> IConfig
    end

    GoTLSProbe -- uses --> GoTLSConfig
    GoTLSProbe -- produces --> GoTLSDataEvent
```
**Sources:** [internal/domain/configuration.go:20-77](), [internal/probe/base/base_probe.go:46-56](), [internal/config/base_config.go:45-66](), [internal/probe/gotls/gotls_probe.go:52-67]().

---

## BaseProbe Template-Method Pattern

The `BaseProbe` struct provides a standardized implementation of the `Probe` interface, handling common tasks so that concrete probes only need to implement target-specific logic.

### Lifecycle Flow
1.  **Initialization**: `BaseProbe.Initialize` creates the `Dispatcher` and registers a `TextHandler` to process events [internal/probe/base/base_probe.go:95-128]().
2.  **Bytecode Selection**: The `GetBPFName` helper automatically appends `_core.o` or `_noncore.o` based on the user's BTF configuration [internal/probe/base/base_probe.go:161-170]().
3.  **Event Reading**: It manages the `GoReaderLoop` for both `perf.Reader` and `ringbuf.Reader`, handling the concurrency required to pull data from the kernel [internal/probe/base/base_probe.go:240-270]().
4.  **Resource Cleanup**: The `Close` method ensures all readers are shut down and the dispatcher is closed in the correct order to prevent data loss [internal/probe/base/base_probe.go:173-215]().

---

## Data Flow: Kernel to Output

This diagram traces the flow of a single event through the framework components.

### Event Propagation Path
```mermaid
sequenceDiagram
    participant K as eBPF Kernel (kern/*.c)
    participant B as BaseProbe (internal/probe/base/)
    participant D as Decoder (internal/probe/*/event.go)
    participant Disp as Dispatcher (internal/events/)
    participant H as Handler (internal/probe/base/handlers/)

    K->>B: Raw Bytes (Perf/Ring Buffer)
    B->>D: DecodeFromBytes(data)
    D-->>B: Event Object
    B->>Disp: Dispatch(Event)
    Disp->>H: Handle(Event)
    H->>H: Format (Text/JSON/Hex)
    H->>Output: Write to stdout/file/network
```
**Sources:** [internal/probe/base/base_probe.go:240-270](), [internal/probe/gotls/event.go:77-153](), [internal/probe/base/base_probe.go:124-128]().

---

## Extension Mechanism: Factory and Registration

Adding a new probe requires registering it with the central factory located in `internal/factory/`.

1.  **Define Probe Type**: Add a new constant to the `ProbeType` list.
2.  **Implement Probe**: Create a new package under `internal/probe/` (e.g., `internal/probe/newtarget/`).
3.  **Factory Registration**: Update the factory to include the new probe in its creation logic.
4.  **Configuration Inheritance**: Ensure the new probe's configuration struct embeds `*config.BaseConfig` to support standard CLI flags like `--pid` and `--uid` [internal/config/base_config.go:45-66]().

### Configuration Hierarchy
Concrete configurations often perform target-specific validation, such as checking for the existence of an ELF binary or detecting library versions [internal/probe/gotls/config.go:105-127]().

| Feature | Entity | Purpose |
| :--- | :--- | :--- |
| **Common Flags** | `config.BaseConfig` | PID, UID, BTF, Map Size, Debug mode [internal/config/base_config.go:45-66]() |
| **Probe Specific** | `gotls.Config` | ELF Path, Go Version, ABI type [internal/probe/gotls/config.go:47-92]() |
| **OS Specific** | `openssl.Config` | Android vs. Linux library path detection [internal/probe/openssl/config_linux.go:40-75]() |

**Sources:** [internal/config/base_config.go:45-66](), [internal/probe/gotls/config.go:47-92](), [internal/probe/openssl/config_linux.go:40-75](), [internal/probe/openssl/config_ecandroid.go:36-62]().

---

# Page: Event Processing Pipeline

# Event Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cli/cmd/root.go](cli/cmd/root.go)
- [pkg/event_processor/base_event.go](pkg/event_processor/base_event.go)
- [pkg/event_processor/http2_request.go](pkg/event_processor/http2_request.go)
- [pkg/event_processor/http2_request_test.go](pkg/event_processor/http2_request_test.go)
- [pkg/event_processor/http2_response.go](pkg/event_processor/http2_response.go)
- [pkg/event_processor/http2_response_test.go](pkg/event_processor/http2_response_test.go)
- [pkg/event_processor/http_request.go](pkg/event_processor/http_request.go)
- [pkg/event_processor/http_response.go](pkg/event_processor/http_response.go)
- [pkg/event_processor/http_response_test.go](pkg/event_processor/http_response_test.go)
- [pkg/event_processor/iparser.go](pkg/event_processor/iparser.go)
- [pkg/event_processor/iworker.go](pkg/event_processor/iworker.go)
- [pkg/event_processor/processor.go](pkg/event_processor/processor.go)
- [pkg/event_processor/processor_test.go](pkg/event_processor/processor_test.go)
- [pkg/event_processor/testdata/all.json](pkg/event_processor/testdata/all.json)
- [pkg/util/hkdf/hkdf.go](pkg/util/hkdf/hkdf.go)
- [pkg/util/hkdf/hkdf_test.go](pkg/util/hkdf/hkdf_test.go)

</details>



The **Event Processing Pipeline** is the userspace component responsible for consuming raw eBPF events from kernel-space perf/ring buffers, reassembling fragmented data, identifying application-layer protocols, and formatting the final output. It bridges the gap between raw byte streams captured by probes and the human-readable or machine-parsable logs delivered to the user.

### Pipeline Overview

The pipeline operates as a dispatcher-worker system. A central `EventProcessor` receives events from various probes and routes them to specific `eventWorker` instances based on a unique identifier (UUID). This architecture allows eCapture to maintain state for multiple concurrent connections or processes, ensuring that interleaved packets from different streams are correctly reassembled before parsing.

#### High-Level Event Flow

1.  **Ingestion**: Probes write `IEventStruct` data into the `EventProcessor.incoming` channel [pkg/event_processor/processor.go:32-32]().
2.  **Dispatching**: The `EventProcessor` reads the event, extracts its UUID via `e.GetUUID()`, and routes it to a dedicated `IWorker` [pkg/event_processor/processor.go:89-107]().
3.  **Buffering**: The `eventWorker` buffers the payload in a `bytes.Buffer`. If the data belongs to a protocol like HTTP, it accumulates fragments until a complete message is formed or a timeout occurs [pkg/event_processor/iworker.go:229-244]().
4.  **Parsing**: The `IParser` interface is used to detect and decode the protocol (e.g., HTTP/1.1, HTTP/2, Gzip) [pkg/event_processor/iparser.go:49-60]().
5.  **Output**: Processed events are converted to text or Protobuf and sent to the `outComing` channel for final delivery via the `logger` [pkg/event_processor/iworker.go:174-227]().

### Code Entity Mapping

The following diagram maps the logical pipeline stages to the specific Go structs and interfaces that implement them.

**Pipeline Entity Map**
```mermaid
graph TD
    subgraph "Ingestion_Layer"
        IE["IEventStruct (BaseEvent)"]
    end

    subgraph "Dispatching_Layer_(pkg/event_processor)"
        EP["EventProcessor (processor.go)"]
        WQ["workerQueue map[string]IWorker"]
    end

    subgraph "Processing_Layer_(pkg/event_processor)"
        EW["eventWorker (iworker.go)"]
        P["IParser (HTTPRequest, HTTPResponse, etc.)"]
    end

    subgraph "Output_Layer"
        CW["CollectorWriter / io.Writer"]
        PB["pb.LogEntry (Protobuf)"]
    end

    IE -->|Write| EP
    EP -->|dispatch| WQ
    WQ -->|routes_to| EW
    EW -->|uses| P
    EW -->|Display| CW
    EW -->|Marshal| PB
```
Sources: [pkg/event_processor/processor.go:28-48](), [pkg/event_processor/iworker.go:69-88](), [pkg/event_processor/iparser.go:49-60](), [pkg/event_processor/base_event.go:76-87]()

### Component Summaries

#### 1. EventProcessor and Worker System
The `EventProcessor` is the heart of the pipeline. It manages the lifecycle of `eventWorker` goroutines. Each worker handles a specific stream (defined by a UUID, often mapping to a socket or process [pkg/event_processor/base_event.go:122-124]()). The system supports two lifecycle states: `LifeCycleStateDefault` (timer-based destruction) and `LifeCycleStateSock` (destruction tied to socket close events via `destroyConn` channel) [pkg/event_processor/iworker.go:56-62]().

The `EventProcessor` loop handles four main signals:
*   **Incoming Events**: Dispatched to workers via `dispatch` [pkg/event_processor/processor.go:68-77]().
*   **Connection Destruction**: Triggers `destroyWorkers` to close workers associated with a specific socket [pkg/event_processor/processor.go:78-79]().
*   **Outgoing Data**: Writes processed bytes to the final `logger` [pkg/event_processor/processor.go:80-81]().
*   **Close Signal**: Triggers `clearAllWorkers` for a clean shutdown [pkg/event_processor/processor.go:82-84]().

#### 2. Protocol Parsers
eCapture employs a trial-and-error strategy to identify protocols in `NewParser` [pkg/event_processor/iparser.go:85-115](). When a worker receives data, it iterates through registered parsers (e.g., `HTTPRequest`, `HTTPResponse`). Each parser implements a `detect()` method to check if the payload matches its signature [pkg/event_processor/http_request.go:83-92](). 

Key Parser Implementations:
*   **HTTP/1.1**: Uses `http.ReadRequest` and `http.ReadResponse` for identification [pkg/event_processor/http_request.go:61-64](), [pkg/event_processor/http_response.go:68-75]().
*   **HTTP/2**: Detects via `http2.ClientPreface` for requests [pkg/event_processor/http2_request.go:54-57]() or frame header inspection for responses [pkg/event_processor/http2_response.go:73-88](). It manages `hpack.Decoder` to maintain header compression state across frames [pkg/event_processor/http2_response.go:98-100]().
*   **DefaultParser**: Fallback parser that provides a hex dump or simple string conversion [pkg/event_processor/iparser.go:152-161]().

#### 3. Event Data Structures
Events are passed through the pipeline using the `IEventStruct` interface. The `BaseEvent` struct provides common fields like `Pid`, `Tid`, `Comm`, and `Data` [pkg/event_processor/base_event.go:76-87](). The `GetUUID` method generates a key based on `Pid`, `Tid`, `Comm`, `Fd`, and `DataType` to ensure affinity [pkg/event_processor/base_event.go:122-124]().

### Logical Data Flow Diagram

This diagram illustrates how a raw event is transformed as it moves through the `eventWorker` internal loop.

**Event Transformation Flow**
```mermaid
sequenceDiagram
    participant P as Probe (Kernel/User)
    participant EP as EventProcessor
    participant EW as eventWorker
    participant IP as IParser

    P->>EP: Write(IEventStruct)
    EP->>EW: Write(e) [incoming channel]
    Note over EW: ew.Run() loop
    EW->>EW: writeEvent(e) [buffer payload]
    EW->>IP: NewParser(payload) [detection]
    IP-->>EW: Parser Instance (e.g. HTTPResponse)
    EW->>IP: Write(payload)
    EW->>IP: Display()
    IP-->>EW: Formatted []byte
    EW->>EP: writeToChan(encodedData)
    EP->>EP: logger.Write(s)
```
Sources: [pkg/event_processor/processor.go:64-87](), [pkg/event_processor/iworker.go:174-227](), [pkg/event_processor/iparser.go:85-115]()

### State and Timeout Management

The `eventWorker` uses a `ProcessStatus` state machine and a `time.Ticker` to manage incomplete streams [pkg/event_processor/iworker.go:76-77]().
*   **Ticker-based Reclamation**: If no new data arrives for a certain number of ticks (`MaxTickerCount`), the worker forces a `Display()` of current buffered data and resets its state [pkg/event_processor/iworker.go:51-51]().
*   **Truncation**: If a `truncateSize` is configured via CLI, the `eventWorker` will truncate the `payload` buffer once the limit is reached to prevent memory exhaustion [pkg/event_processor/iworker.go:235-241]().

### Key Interfaces and Constants

| Interface/Type | File | Description |
| :--- | :--- | :--- |
| `IWorker` | [pkg/event_processor/iworker.go:34-48]() | Defines behavior for stream-specific processing workers. |
| `IParser` | [pkg/event_processor/iparser.go:49-60]() | Interface for protocol-specific detection and decoding. |
| `ProcessStatus` | [pkg/event_processor/iparser.go:23-31]() | Tracks worker state: `Init`, `Processing`, `Done`. |
| `ParserType` | [pkg/event_processor/iparser.go:40-47]() | Enum for protocols: `HttpRequest`, `Http2Response`, `WebSocket`, etc. |
| `LifeCycleState` | [pkg/event_processor/iworker.go:57-62]() | Determines if a worker is cleaned up by timer or socket close. |

Sources: [pkg/event_processor/iworker.go:1-122](), [pkg/event_processor/processor.go:1-214](), [pkg/event_processor/iparser.go:1-167]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/go-c-cpp.yml](.github/workflows/go-c-cpp.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/Makefile.release](builder/Makefile.release)
- [builder/init_env.sh](builder/init_env.sh)
- [functions.mk](functions.mk)
- [main.go](main.go)
- [variables.mk](variables.mk)

</details>



This page serves as the entry point for engineers looking to contribute to eCapture or build custom functionality on top of its eBPF framework. It provides a high-level overview of the build system, the process for extending the tool with new probes, and the automated quality assurance pipelines.

## Development Overview

eCapture development requires a specialized toolchain to handle the dual nature of the project: C-based eBPF kernel programs and a Go-based userspace control plane. The project uses a sophisticated multi-stage build process to handle eBPF bytecode compilation (both CO-RE and non-CO-RE), static linking of native libraries, and cross-platform packaging for Linux and Android.

### Key Build Components

| Component | Responsibility |
| :--- | :--- |
| **Makefile** | Defines primary targets like `all`, `nocore`, `ebpf`, and `build` [Makefile:4-15](). |
| **variables.mk** | Centralizes tool paths (`CMD_CLANG`, `CMD_GO`), versioning logic, and architecture detection [variables.mk:1-34](). |
| **functions.mk** | Contains reusable macros for tool version checking (`.checkver_clang`) and the `gobuild` logic [functions.mk:12-54](). |
| **libpcap** | Statically compiled as a git submodule to ensure network capture capabilities are portable [Makefile:177-186](). |
| **init_env.sh** | Shell script to automate the installation of dependencies (Clang, LLVM, Go) on Ubuntu systems [builder/init_env.sh:1-106](). |

For detailed toolchain requirements and step-by-step instructions, see [Compilation and Build](#8.1).

### Build Pipeline Flow

The following diagram illustrates the transition from source code to a functional eCapture binary.

**eCapture Build Pipeline: Source to Binary**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Compile eBPF Code"]
        S2["Link Static Libs"]
        S3["Embed Bytecode"]
        S4["Build Go Binary"]
    end

    subgraph "Code Entity Space"
        direction TB
        KERN["kern/*.c"]
        LIBP["lib/libpcap/"]
        BC["bytecode/*.o"]
        ASSETS["assets/ebpf_probe.go"]
        BIN["bin/ecapture"]

        KERN -- "make ebpf" --> BC
        LIBP -- "make lib/libpcap.a" --> BC
        BC -- "go-bindata" --> ASSETS
        ASSETS -- "gobuild macro" --> BIN
    end

    S1 -.-> KERN
    S2 -.-> LIBP
    S3 -.-> ASSETS
    S4 -.-> BIN
```
Sources: [Makefile:6-10](), [Makefile:163-165](), [functions.mk:47-54]()

---

## Extending eCapture

eCapture is designed to be extensible. Adding a new probe involves implementing specific Go interfaces in the `internal/domain` layer, writing corresponding eBPF C code in `kern/`, and registering the new module with the central factory.

The project supports two primary eBPF loading modes:
*   **CO-RE (Compile Once – Run Everywhere)**: Uses BTF (BPF Type Format) for portability across kernel versions [Makefile:117-127]().
*   **Non-CO-RE**: Compiles against specific kernel headers for older systems [Makefile:139-159]().

For a step-by-step walkthrough on adding a new capture target, see [How to Add a New Probe](#8.2).

---

## CI/CD and Quality Assurance

eCapture uses GitHub Actions to automate testing, security analysis, and the multi-platform release lifecycle. The CI ensures that every pull request and merge to the master branch is validated across `x86_64` and `arm64` architectures.

### Automated Workflows

*   **GO/C/C++ CI (`go-c-cpp.yml`)**: Triggered on every push/PR to master, v2, or v1 branches [.github/workflows/go-c-cpp.yml:1-6](). It performs linting via `golangci-lint` and executes builds for both CO-RE and non-CO-RE modes on multiple architectures [.github/workflows/go-c-cpp.yml:38-65]().
*   **Security Analysis (`codeql-analysis.yml`)**: Runs CodeQL scanning for `cpp` and `go` languages to identify potential vulnerabilities [.github/workflows/codeql-analysis.yml:32-37]().
*   **Release Pipeline (`release.yml`)**: Triggered by version tags (e.g., `v*`). It automates the creation of GitHub releases, generates release notes using the GitHub API, and handles binary packaging [.github/workflows/release.yml:1-5](), [.github/workflows/release.yml:89-98]().

### Release Lifecycle

The release process is orchestrated by `builder/Makefile.release`. It generates various distribution formats:
1.  **Tarballs**: Compressed archives created via the `release_tar` macro, containing the binary and documentation [builder/Makefile.release:102-112](), [functions.mk:62-76]().
2.  **Packages**: Automated generation of `.deb` files via `dpkg-deb` [builder/Makefile.release:141-157]() and `.rpm` files using `rpmbuild` [Makefile:65-71]().
3.  **Docker Images**: Multi-arch (`linux/amd64`, `linux/arm64`) images published to Docker Hub using `builder/Dockerfile` [.github/workflows/release.yml:163-173]().

**Release Automation Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions"
        TAG["git tag v*"]
        REL_WF["release.yml"]
        DOCK_WF["build-docker-image"]
    end

    subgraph "Build Logic"
        MK_REL["builder/Makefile.release"]
        DOCK_FILE["builder/Dockerfile"]
    end

    subgraph "Artifacts"
        DEB["build_deb target"]
        TAR["release_tar macro"]
        DOCK_HUB["Docker Hub Image"]
    end

    TAG --> REL_WF
    REL_WF -- "make release" --> MK_REL
    MK_REL --> DEB
    MK_REL --> TAR
    TAG --> DOCK_WF
    DOCK_WF -- "docker build" --> DOCK_FILE
    DOCK_FILE --> DOCK_HUB
```
Sources: [.github/workflows/release.yml:1-5](), [builder/Makefile.release:10-11](), [builder/Dockerfile:35-39](), [functions.mk:62-76]()

For a deeper dive into the automated testing infrastructure and CI configuration, see [Testing Strategy and CI/CD](#8.3).

---
Sources:
- [Makefile:1-15]()
- [variables.mk:1-137]()
- [functions.mk:1-76]()
- [.github/workflows/go-c-cpp.yml:1-128]()
- [.github/workflows/release.yml:1-174]()
- [builder/Makefile.release:1-157]()
- [builder/init_env.sh:1-106]()
- [builder/Dockerfile:1-39]()

---

# Page: Compilation and Build

# Compilation and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/go-c-cpp.yml](.github/workflows/go-c-cpp.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/Makefile.release](builder/Makefile.release)
- [builder/init_env.sh](builder/init_env.sh)
- [functions.mk](functions.mk)
- [kern/bpf/arm64/vmlinux.h](kern/bpf/arm64/vmlinux.h)
- [kern/bpf/arm64/vmlinux_614.h](kern/bpf/arm64/vmlinux_614.h)
- [kern/bpf/bpf_core_read.h](kern/bpf/bpf_core_read.h)
- [kern/bpf/bpf_helper_defs.h](kern/bpf/bpf_helper_defs.h)
- [kern/bpf/bpf_helpers.h](kern/bpf/bpf_helpers.h)
- [kern/bpf/bpf_tracing.h](kern/bpf/bpf_tracing.h)
- [kern/bpf/x86/vmlinux.h](kern/bpf/x86/vmlinux.h)
- [kern/bpf/x86/vmlinux_614.h](kern/bpf/x86/vmlinux_614.h)
- [kern/core_fixes.bpf.h](kern/core_fixes.bpf.h)
- [main.go](main.go)
- [variables.mk](variables.mk)

</details>



eCapture utilizes a sophisticated GNU Make-based build system designed to handle the complexities of eBPF compilation across multiple kernel versions, architectures (x86_64 and ARM64), and operating systems (Linux and Android). The pipeline manages a dual-mode eBPF strategy: Compile-Once Run-Everywhere (CO-RE) and non-CO-RE (legacy) modes, while ensuring static linking of dependencies like `libpcap`.

## 1. Build Architecture and Variables

The build system is driven by three primary files: `Makefile` [Makefile:1-3](), `variables.mk` [variables.mk:1-35](), and `functions.mk` [functions.mk:1-2]().

### Variable Configuration (`variables.mk`)
This file defines the toolchain, architecture detection, and versioning logic. It automatically detects the host architecture [variables.mk:105]() and sets up cross-compilation prefixes if `CROSS_ARCH` is provided [variables.mk:111-137]().

| Variable | Description | Source |
| :--- | :--- | :--- |
| `TARGET_ARCH` | Target CPU architecture (x86_64 or aarch64). | [variables.mk:45]() |
| `GOARCH` | Go-specific architecture string (amd64 or arm64). | [variables.mk:149,161]() |
| `ANDROID` | Boolean flag (0/1) to enable Android-specific builds. | [variables.mk:61-63]() |
| `DEBUG` | Enables `DEBUG_PRINT` macro in C and eBPF code. | [variables.mk:52-58]() |
| `CLANG_VERSION` | Extracted major version of the Clang compiler. | [variables.mk:73-74]() |

### Toolchain Validation
The build system enforces strict version requirements for the compiler suite via helper targets in `functions.mk`.
*   **Clang**: Must be version 9 or newer [functions.mk:17-21]().
*   **Go**: Must be version 1.24 or newer [functions.mk:28-34]().

**Sources:** [Makefile:1-3](), [variables.mk:1-166](), [functions.mk:12-35]()

## 2. eBPF Compilation Pipeline

eCapture compiles a large set of eBPF programs located in `kern/`. The build system generates two types of bytecode: CO-RE (using BTF) and non-CO-RE (using kernel headers).

### Build Logic Diagram: Kernel to Bytecode
This diagram illustrates how the Makefile transforms C source files into embedded Go assets.

```mermaid
graph TD
    subgraph "Kernel_Source_Space"
        K_SRC["kern/*_kern.c"]
        VMLINUX["vmlinux.h (BTF)"]
        K_HDRS["Kernel Headers (/lib/modules/...)"]
    end

    subgraph "Compilation_Stage"
        CLANG_CORE["clang -target bpf (CO-RE)"]
        CLANG_NOC["clang -emit-llvm (Non-CO-RE)"]
        LLC["llc -march=bpf"]
    end

    subgraph "Asset_Pipeline"
        BC_CORE["bytecode/*_core.o"]
        BC_NOC["bytecode/*_noncore.o"]
        BINDATA["go-bindata"]
        ASSETS["assets/ebpf_probe.go"]
    end

    K_SRC --> CLANG_CORE
    VMLINUX --> CLANG_CORE
    CLANG_CORE --> BC_CORE

    K_SRC --> CLANG_NOC
    K_HDRS --> CLANG_NOC
    CLANG_NOC --> LLC
    LLC --> BC_NOC

    BC_CORE --> BINDATA
    BC_NOC --> BINDATA
    BINDATA --> ASSETS
```
**Sources:** [Makefile:118-128](), [Makefile:140-160](), [Makefile:162-174]()

### CO-RE vs. Non-CO-RE Modes
1.  **CO-RE (Compile-Once Run-Everywhere)**: Uses `vmlinux.h` generated via `bpftool` [variables.mk:163](). It targets `bpfel` and includes debug information (`-g`) to allow the BPF loader to perform field relocation [Makefile:122-127]().
2.  **Non-CO-RE (Legacy)**: Used for older kernels lacking BTF support or Android GKI. It requires the local kernel's source headers [Makefile:144-155](). The compilation involves a two-step process: generating LLVM bitcode and then using `llc` to emit the BPF object [Makefile:156-159]().

**Sources:** [Makefile:118-160](), [variables.mk:163](), [variables.mk:241-249]()

## 3. Makefile Targets

The Makefile provides granular control over the build process.

| Target | Description | Implementation |
| :--- | :--- | :--- |
| `all` | Default target. Builds all eBPF bytecode (CORE + non-CORE), bundles assets, and builds the Go binary. | [Makefile:6-7]() |
| `nocore` | Builds only non-CORE eBPF bytecode and the binary. | [Makefile:10-11]() |
| `ebpf` | Compiles CO-RE eBPF objects from `kern/` to `bytecode/`. | [Makefile:133-134]() |
| `assets` | Uses `go-bindata` to convert `.o` files into Go source code in `assets/ebpf_probe.go`. | [Makefile:162-166]() |
| `build` | Compiles the final Go binary with static `libpcap`. | [Makefile:189-193]() |
| `env` | Prints all build variables and detected paths for debugging. | [Makefile:20-63]() |

**Sources:** [Makefile:4-15](), [Makefile:162-205]()

## 4. Static Dependency Management

### Libpcap Linking
eCapture captures network packets and requires `libpcap`. To ensure portability, it builds a static version of `libpcap` from a git submodule [Makefile:178-179]().
The build process:
1.  Configures `libpcap` with most features disabled (USB, Bluetooth, DBus, etc.) to minimize size and dependencies [Makefile:181-185]().
2.  Compiles it using the target architecture's GCC [Makefile:186]().
3.  The Go linker then statically includes `lib/libpcap.a` using CGO flags [functions.mk:48-52]().

### Go Binary Compilation (`gobuild` function)
The final binary is built using the `gobuild` macro [functions.mk:47-54](). Key flags include:
*   `CGO_ENABLED=1`: Required for `libpcap` integration.
*   `-buildmode=pie`: Position Independent Executable for security.
*   `-linkmode=external -extldflags -static`: Forces the Go linker to use the external linker for a completely static binary.
*   `-tags '...,ebpfassets,...'`: Enables the inclusion of the generated eBPF bytecode assets.

**Sources:** [Makefile:177-187](), [functions.mk:47-54]()

## 5. Cross-Compilation Logic

eCapture supports cross-compiling for different architectures (e.g., building for ARM64 on an x86_64 host). This is triggered by setting the `CROSS_ARCH` variable [variables.mk:111]().

### Cross-Compilation Flow Diagram
This diagram shows the relationship between host detection and toolchain selection.

```mermaid
graph LR
    subgraph "Input_Flags"
        CA["CROSS_ARCH=arm64"]
        AND["ANDROID=1"]
    end

    subgraph "Makefile_Logic_variables_mk"
        DET["Host Arch Detection (uname -m)"]
        PFX["Set CMD_CC_PREFIX (aarch64-linux-gnu-)"]
        T_ARCH["Set TARGET_ARCH (aarch64)"]
        L_ARCH["Set LINUX_ARCH (arm64)"]
    end

    subgraph "Toolchain_Execution"
        GCC["$(CMD_CC_PREFIX)gcc"]
        CLANG["clang -target bpf"]
        GO["GOARCH=arm64 go build"]
    end

    CA --> DET
    DET --> PFX
    DET --> T_ARCH
    T_ARCH --> L_ARCH
    
    PFX --> GCC
    L_ARCH --> CLANG
    T_ARCH --> GO
    AND --> GO
```

When `CROSS_ARCH=arm64` is set on an `x86_64` host:
1.  `CMD_CC_PREFIX` becomes `aarch64-linux-gnu-` [variables.mk:125]().
2.  `LINUX_ARCH` is set to `arm64` [variables.mk:148]().
3.  The build system triggers `prepare` to generate kernel headers for the target architecture [Makefile:98-104](), [variables.mk:172]().

**Sources:** [variables.mk:111-158](), [Makefile:98-104](), [.github/workflows/go-c-cpp.yml:56-65]()

## 6. CI/CD and Release Pipeline

The build system is integrated into GitHub Actions for automated testing and releases.

### Release Workflow (`builder/Makefile.release`)
The release process is managed by `builder/Makefile.release` [builder/Makefile.release:1-10]().
*   **Snapshot**: Creates an archive of build artifacts (`.tar.gz`) along with licenses and checksums [builder/Makefile.release:94-103]().
*   **DEB/RPM**: Generates Debian and RPM packages for distribution [builder/Makefile.release:137-157](), [Makefile:65-71]().
*   **Publish**: Uses the GitHub CLI (`gh`) to create a release and upload assets [builder/Makefile.release:114-130]().

### Docker Build
The `builder/Dockerfile` provides a reproducible environment for building eCapture. It installs the necessary toolchain (Clang 14, Go 1.24.6) and kernel sources [builder/Dockerfile:3-21](). The final image is a minimal Alpine container containing only the `ecapture` binary [builder/Dockerfile:35-38]().

**Sources:** [builder/Makefile.release:1-157](), [builder/Dockerfile:1-38](), [.github/workflows/release.yml:13-120]()

---

# Page: How to Add a New Probe

# How to Add a New Probe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/bash.go](cli/cmd/bash.go)
- [cli/cmd/mysqld.go](cli/cmd/mysqld.go)
- [cli/cmd/postgres.go](cli/cmd/postgres.go)
- [docs/refactoring-guide.md](docs/refactoring-guide.md)
- [internal/config/base_config.go](internal/config/base_config.go)
- [internal/domain/configuration.go](internal/domain/configuration.go)
- [internal/domain/perf_event.go](internal/domain/perf_event.go)
- [internal/probe/base/base_probe.go](internal/probe/base/base_probe.go)
- [internal/probe/base/perf_reorder.go](internal/probe/base/perf_reorder.go)
- [internal/probe/base/perf_reorder_test.go](internal/probe/base/perf_reorder_test.go)
- [internal/probe/gotls/config.go](internal/probe/gotls/config.go)
- [internal/probe/gotls/event.go](internal/probe/gotls/event.go)
- [internal/probe/gotls/event_test.go](internal/probe/gotls/event_test.go)
- [internal/probe/gotls/gotls_probe.go](internal/probe/gotls/gotls_probe.go)
- [internal/probe/openssl/config.go](internal/probe/openssl/config.go)
- [internal/probe/openssl/config_test.go](internal/probe/openssl/config_test.go)
- [kern/bash_kern.c](kern/bash_kern.c)
- [kern/mysqld_kern.c](kern/mysqld_kern.c)
- [kern/nspr_kern.c](kern/nspr_kern.c)

</details>



This guide provides a step-by-step technical walkthrough for extending eCapture with a new probe. Adding a probe involves implementing interfaces in the userspace Go control plane, writing eBPF C code for the kernel, and integrating with the CLI and factory registration system.

## Architectural Overview

Adding a new probe requires implementing components across three layers:
1.  **Kernel Layer**: C programs in `kern/` that hook into target functions (uprobes/kprobes) and emit events.
2.  **Domain Layer**: Go interfaces in `internal/domain/` for configuration, events, and decoding.
3.  **Userspace Layer**: Probe logic in `internal/probe/`, factory registration in `internal/factory/`, and CLI commands in `cli/cmd/`.

### Probe Interface Relationship

```mermaid
classDiagram
    class Configuration {
        <<interface>>
        +Validate() error
        +GetPid() uint64
    }
    class Event {
        <<interface>>
        +DecodeFromBytes([]byte) error
        +GetTimestamp() uint64
    }
    class Probe {
        <<interface>>
        +Initialize(context.Context, Configuration) error
        +Start(context.Context) error
        +Stop(context.Context) error
    }
    class BaseProbe {
        +Initialize()
        +StartPerfEventReader()
    }
    class BaseConfig {
        +Pid uint64
        +BtfMode uint8
    }

    Configuration <|.. BaseConfig
    Probe <|.. BaseProbe
    BaseProbe <|-- ConcreteProbe
    BaseConfig <|-- ConcreteConfig
    Event <|.. ConcreteEvent
```

**Sources**: [internal/domain/configuration.go:20-77](), [internal/probe/base/base_probe.go:46-56](), [internal/config/base_config.go:45-66]()

## Step 1: Implement the Kernel Program

Create a new C file in the `kern/` directory (e.g., `kern/myprobe_kern.c`). You must define the event structure and the BPF maps used to communicate with userspace.

### Key Components:
*   **Event Structure**: Must match the Go struct for decoding.
*   **Maps**: Usually a `BPF_MAP_TYPE_PERF_EVENT_ARRAY` for streaming data.
*   **Probes**: Use `SEC("uprobe/...")` or `SEC("uretprobe/...")` to define hook points.

For example, the bash probe hooks `readline` to capture command strings:
[kern/bash_kern.c:17-24]() (Event definition)
[kern/bash_kern.c:42-64]() (Uretprobe implementation)

**Sources**: [kern/bash_kern.c:15-121](), [kern/nspr_kern.c:19-34]()

## Step 2: Implement Domain Interfaces

In a new package under `internal/probe/yourprobe/`, implement the following:

### 1. Configuration
Extend `config.BaseConfig` to add probe-specific flags (e.g., binary paths or filter offsets).
[internal/probe/gotls/config.go:47-92]()

### 2. Event and Decoder
Implement the `domain.Event` interface. The `DecodeFromBytes` method must use `binary.Read` with `binary.LittleEndian` to match the C struct layout.
[internal/probe/gotls/event.go:54-74]() (Event struct)
[internal/probe/gotls/event.go:77-153]() (Decoding logic)

**Sources**: [internal/domain/configuration.go:20-77](), [internal/config/base_config.go:45-66](), [internal/probe/gotls/event.go:15-153]()

## Step 3: Implement the Probe Logic

Create the probe struct by embedding `base.BaseProbe`. This provides the default dispatcher and lifecycle management.

### Essential Methods:
*   **`NewProbe()`**: Constructor for the factory.
*   **`Initialize()`**: Validate config and setup loggers. [internal/probe/gotls/gotls_probe.go:80-103]()
*   **`Start()`**: Load eBPF bytecode using `assets.Asset`, initialize the `ebpfmanager`, and start the perf event reader. [internal/probe/gotls/gotls_probe.go:106-153]()

### Bytecode Selection
Use `p.BaseProbe.GetBPFName()` to automatically select between CO-RE (`_core.o`) and non-CO-RE (`_noncore.o`) bytecode based on the user's environment.
[internal/probe/base/base_probe.go:161-170]()

**Sources**: [internal/probe/base/base_probe.go:46-135](), [internal/probe/gotls/gotls_probe.go:70-153]()

## Step 4: Integration and Registration

### 1. Factory Registration
Add your probe to the `internal/factory` package to make it discoverable.
[internal/factory/factory.go:17-49]()

### 2. CLI Subcommand
Create a new file in `cli/cmd/` (e.g., `cli/cmd/myprobe.go`). Define a `cobra.Command` and register it to `rootCmd`.
[cli/cmd/bash.go:27-40]()

The command function should populate the config and call `runProbe`:
[cli/cmd/bash.go:43-55]()

**Sources**: [cli/cmd/bash.go:15-55](), [cli/cmd/mysqld.go:18-61](), [cli/cmd/postgres.go:18-57]()

## Step 5: Build and Test

1.  **Generate Assets**: Run `make assets` to use `go-bindata` to embed the compiled `.o` files from `kern/` into `assets/ebpf_probe.go`.
2.  **Unit Tests**: Write tests for your event decoder to ensure alignment with the C struct.
    [internal/probe/gotls/event_test.go]()
3.  **E2E Tests**: Add a test case in `.github/workflows/e2e.yml` to verify the probe works on a real kernel.

## Implementation Checklist

| Task | File/Path |
| :--- | :--- |
| Write eBPF C program | `kern/<name>_kern.c` |
| Define Event struct (Go) | `internal/probe/<name>/event.go` |
| Define Config struct | `internal/probe/<name>/config.go` |
| Implement Probe logic | `internal/probe/<name>/<name>_probe.go` |
| Register Probe Type | `internal/factory/factory.go` |
| Add CLI Command | `cli/cmd/<name>.go` |
| Add Unit Tests | `internal/probe/<name>/event_test.go` |

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant CLI as "cli/cmd/myprobe.go"
    participant Factory as "internal/factory/factory.go"
    participant Probe as "internal/probe/myprobe/"
    participant Manager as "ebpfmanager"
    participant Kernel as "eBPF (Kernel)"

    CLI->>Factory: CreateProbe(ProbeTypeMyProbe)
    Factory-->>CLI: return &MyProbe{}
    CLI->>Probe: Initialize(ctx, config)
    CLI->>Probe: Start(ctx)
    Probe->>Manager: InitWithOptions(bytecode)
    Manager->>Kernel: Load Maps & Programs
    Manager->>Kernel: Attach Uprobes
    Kernel-->>Probe: Perf Event Data
    Probe->>Probe: DecodeFromBytes(data)
    Probe->>CLI: Dispatch to Output
```

**Sources**: [internal/probe/base/base_probe.go:73-135](), [internal/probe/gotls/gotls_probe.go:106-153](), [cli/cmd/bash.go:43-55]()

---

# Page: Testing Strategy and CI/CD

# Testing Strategy and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android_e2e.yml](.github/workflows/android_e2e.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/go-c-cpp.yml](.github/workflows/go-c-cpp.yml)
- [.github/workflows/pr_build_debug.yml](.github/workflows/pr_build_debug.yml)
- [.github/workflows/pr_build_debug_comment.yml](.github/workflows/pr_build_debug_comment.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [builder/Makefile.release](builder/Makefile.release)
- [docs/e2e-tests.md](docs/e2e-tests.md)
- [pkg/event_processor/base_event.go](pkg/event_processor/base_event.go)
- [pkg/event_processor/processor_test.go](pkg/event_processor/processor_test.go)
- [pkg/event_processor/testdata/all.json](pkg/event_processor/testdata/all.json)
- [test/e2e/android/android_gotls_e2e_test.sh](test/e2e/android/android_gotls_e2e_test.sh)
- [test/e2e/android/common_android.sh](test/e2e/android/common_android.sh)
- [test/e2e/android/setup_android_env.sh](test/e2e/android/setup_android_env.sh)
- [test/e2e/bash_advanced_test.sh](test/e2e/bash_advanced_test.sh)
- [test/e2e/common.sh](test/e2e/common.sh)
- [test/e2e/ecaptureq_e2e_test.sh](test/e2e/ecaptureq_e2e_test.sh)
- [test/e2e/edge_cases_test.sh](test/e2e/edge_cases_test.sh)
- [test/e2e/gnutls_e2e_test.sh](test/e2e/gnutls_e2e_test.sh)
- [test/e2e/go_https_client.go](test/e2e/go_https_client.go)
- [test/e2e/gotls_advanced_test.sh](test/e2e/gotls_advanced_test.sh)
- [test/e2e/gotls_e2e_test.sh](test/e2e/gotls_e2e_test.sh)
- [test/e2e/run_e2e.sh](test/e2e/run_e2e.sh)
- [test/e2e/tls_e2e_test.sh](test/e2e/tls_e2e_test.sh)
- [test/e2e/tls_keylog_advanced_test.sh](test/e2e/tls_keylog_advanced_test.sh)
- [test/e2e/tls_pcap_advanced_test.sh](test/e2e/tls_pcap_advanced_test.sh)
- [test/e2e/tls_text_advanced_test.sh](test/e2e/tls_text_advanced_test.sh)

</details>



This page provides a technical deep dive into the eCapture testing system and the continuous integration/delivery pipelines. It covers the automated validation of eBPF and Go code, end-to-end (E2E) testing on real Linux kernels, and the multi-platform release lifecycle.

## Overview of Testing and CI/CD Architecture

The eCapture testing strategy follows a pyramid approach: Go unit tests for logic, CodeQL for security, and comprehensive E2E shell scripts for functional verification. The CI/CD system is built on GitHub Actions, designed to handle cross-compilation for ARM64 (Android/Linux) and AMD64, kernel header management, and CO-RE vs. non-CO-RE build variants.

**Testing and CI/CD Pipeline Flow**
```mermaid
graph TD
    subgraph "Validation Layers"
        UT["Go Unit Tests (go test)"]
        SA["Static Analysis (CodeQL/Lint)"]
        E2E["E2E Tests (Real Kernels)"]
    end

    subgraph "CI/CD Workflows"
        GOC["go-c-cpp.yml"]
        QL["codeql-analysis.yml"]
        E2E_WF["e2e.yml"]
        REL["release.yml"]
    end

    UT --> GOC
    SA --> QL
    E2E --> E2E_WF
    
    GOC --> |"Success"| E2E_WF
    E2E_WF --> |"Tag Push"| REL
    
    REL --> |"Makefile.release"| Assets["Tarballs, DEB, RPM"]
    REL --> |"Buildx"| Hub["DockerHub"]
```
Sources: [.github/workflows/go-c-cpp.yml:1-7](), [.github/workflows/e2e.yml:1-9](), [.github/workflows/release.yml:1-5]()

---

## Unit Testing Strategy

Go unit tests focus on the userspace logic, specifically the event processing pipeline, protocol parsers, and utility functions.

### 1. Event Processor Testing
The `EventProcessor` is tested by mocking eBPF events using recorded data. The test `TestEventProcessor_Serve` reads JSON-encoded event metadata from `testdata/all.json` and binary payloads from `.bin` files to simulate real kernel events [pkg/event_processor/processor_test.go:31-77]().
*   **Data Flow:** It feeds `BaseEvent` structs into the `ep.Write()` method and verifies the output log for parsing errors or truncated events [pkg/event_processor/processor_test.go:76, 98-101]().
*   **Truncation Logic:** `Test_Truncated_EventProcessor_Serve` validates that the processor correctly handles payloads exceeding the configured buffer size [pkg/event_processor/processor_test.go:116-130]().

### 2. Protocol and Utility Tests
*   **Event Decoding:** Tests verify that the `Decode` method in `BaseEvent` correctly unpacks binary data from the kernel into Go structs using `binary.LittleEndian` [pkg/event_processor/base_event.go:89-120]().
*   **UUID Generation:** Ensures that `GetUUID()` provides unique identifiers for connection tracking based on PID, TID, Comm, and FD [pkg/event_processor/base_event.go:122-124]().

Sources: [pkg/event_processor/processor_test.go:14-30](), [pkg/event_processor/base_event.go:76-124]()

---

## End-to-End (E2E) Testing

E2E tests run on real Linux environments within GitHub Actions to verify that eBPF probes correctly hook into target libraries and capture plaintext.

### 1. E2E Workflow (`e2e.yml`)
This workflow executes on `ubuntu-22.04` and requires `sudo` for eBPF operations [.github/workflows/e2e.yml:21, 108-113]().
*   **Environment Setup:** It installs `llvm-14`, `clang-14`, and Linux headers required for compilation [.github/workflows/e2e.yml:37-58, 69-77]().
*   **Test Matrix:** Includes TLS (OpenSSL), GnuTLS, and GoTLS modules [.github/workflows/e2e.yml:159-163]().

### 2. Implementation Details
The E2E suite uses a collection of Bash scripts in `test/e2e/` that share common utilities from `common.sh`.

| Test Script | Target | Verification Method |
| :--- | :--- | :--- |
| `tls_e2e_test.sh` | OpenSSL/BoringSSL | Runs `curl`, checks for "GitHub" in text mode output [test/e2e/tls_e2e_test.sh:119-125](). |
| `gotls_e2e_test.sh` | Go native TLS | Compiles `go_https_client.go`, hooks via `--elfpath`, verifies HTTP patterns [test/e2e/gotls_e2e_test.sh:118-122, 171-182](). |
| `gnutls_e2e_test.sh` | GnuTLS | Checks `ldd` for `libgnutls` linkage, runs `wget`/`curl`, verifies capture [test/e2e/gnutls_e2e_test.sh:72-86, 171-202](). |

**E2E Code Entity Mapping**
```mermaid
classDiagram
    class E2E_Common {
        +check_root()
        +build_ecapture()
        +verify_content_match()
        +kill_by_pattern()
    }
    class TLS_Test {
        +test_text_mode()
        +test_pcap_mode()
        +test_keylog_mode()
    }
    class GoTLS_Test {
        +build_go_programs()
        +main()
    }

    TLS_Test --|> E2E_Common : uses
    GoTLS_Test --|> E2E_Common : uses
    GoTLS_Test : GO_CLIENT="go_https_client"
```
Sources: [test/e2e/common.sh:32, 149, 247](), [test/e2e/tls_e2e_test.sh:60, 148, 214](), [test/e2e/gotls_e2e_test.sh:18, 57]()

---

## CI and Security Pipelines

### 1. Build Validation (`go-c-cpp.yml`)
Ensures compilation success for all supported architectures.
*   **Native & Cross-Builds:** Compiles for x86_64 and ARM64 [.github/workflows/go-c-cpp.yml:40-67]().
*   **Android:** Validates the Android-specific build using `ANDROID=1` and `make nocore` [.github/workflows/go-c-cpp.yml:67]().

### 2. Security Scanning (`codeql-analysis.yml`)
Runs weekly and on every PR to detect vulnerabilities in both the C eBPF code and Go userspace code [.github/workflows/codeql-analysis.yml:14-21, 35](). It uses a manual build step (`make nocore`) to ensure CodeQL captures the compilation database correctly [.github/workflows/codeql-analysis.yml:85-87]().

---

## Release and Packaging Pipeline

The release process is orchestrated by `release.yml` and `builder/Makefile.release`.

### 1. Artifact Generation
When a tag is pushed, the system generates several artifact types:
*   **Snapshots:** Tarballs containing the binary and license [builder/Makefile.release:94-112]().
*   **DEB Packages:** Constructed by creating the `DEBIAN/control` file and using `dpkg-deb` [builder/Makefile.release:141-157]().
*   **Docker Images:** Multi-arch images (`amd64`/`arm64`) are built and pushed to Docker Hub [.github/workflows/release.yml:115-167]().

### 2. Automated Release Steps
1.  **Release Notes:** Generated automatically using the GitHub API comparing the current tag to the previous one [.github/workflows/release.yml:80-92]().
2.  **Checksums:** SHA256 checksums are calculated for all binaries and packages [builder/Makefile.release:122]().
3.  **Publish:** Uses `gh release create` to upload all assets to the GitHub Release page [.github/workflows/release.yml:74, 114](), [builder/Makefile.release:126-130]().

Sources: [.github/workflows/release.yml:1-167](), [builder/Makefile.release:94-157]()

---

# Page: Glossary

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