<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 5 FAQ and Troubleshooting · fetched 2026-11-16 -->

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

