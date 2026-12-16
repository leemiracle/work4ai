<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 2 Getting Started · fetched 2026-11-16 -->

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

