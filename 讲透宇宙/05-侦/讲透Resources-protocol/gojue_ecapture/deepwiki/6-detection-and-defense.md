<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 6 Detection and Defense · fetched 2026-11-16 -->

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

