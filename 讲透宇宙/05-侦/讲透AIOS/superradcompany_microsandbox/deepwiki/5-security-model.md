<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 5 Security Model · fetched 2026-11-16 -->

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/agentd/lib/tls.rs](crates/agentd/lib/tls.rs)
- [crates/cli/lib/commands/modify.rs](crates/cli/lib/commands/modify.rs)
- [crates/network/lib/builder.rs](crates/network/lib/builder.rs)
- [crates/network/lib/config.rs](crates/network/lib/config.rs)
- [crates/network/lib/conn.rs](crates/network/lib/conn.rs)
- [crates/network/lib/dns/forwarder.rs](crates/network/lib/dns/forwarder.rs)
- [crates/network/lib/network.rs](crates/network/lib/network.rs)
- [crates/network/lib/policy/types.rs](crates/network/lib/policy/types.rs)
- [crates/network/lib/proxy.rs](crates/network/lib/proxy.rs)
- [crates/network/lib/secrets/config.rs](crates/network/lib/secrets/config.rs)
- [crates/network/lib/secrets/handler.rs](crates/network/lib/secrets/handler.rs)
- [crates/network/lib/tls/proxy.rs](crates/network/lib/tls/proxy.rs)
- [docs/networking/dns.mdx](docs/networking/dns.mdx)
- [docs/networking/overview.mdx](docs/networking/overview.mdx)
- [docs/networking/tls.mdx](docs/networking/tls.mdx)
- [docs/sdk/go/networking.mdx](docs/sdk/go/networking.mdx)
- [docs/sdk/python/networking.mdx](docs/sdk/python/networking.mdx)
- [docs/sdk/rust/networking.mdx](docs/sdk/rust/networking.mdx)
- [docs/sdk/typescript/networking.mdx](docs/sdk/typescript/networking.mdx)
- [sdk/python/microsandbox/types.py](sdk/python/microsandbox/types.py)
- [sdk/rust/lib/sandbox/modify.rs](sdk/rust/lib/sandbox/modify.rs)
- [sdk/rust/tests/domain_policy.rs](sdk/rust/tests/domain_policy.rs)
- [sdk/rust/tests/http_connect_secret.rs](sdk/rust/tests/http_connect_secret.rs)

</details>



Microsandbox is designed to execute **untrusted workloads** (AI agents, user-provided plugins, or automation scripts) while maintaining strict control over the host environment. The security model relies on hardware-level isolation supplemented by a defense-in-depth networking and filesystem stack.

## Trust Boundary

The microsandbox security model defines a clear boundary between the **Trusted Host** and the **Untrusted Guest**.

### The Isolation Hierarchy
1.  **Hardware Hypervisor (The Barrier)**: The strongest layer. On Linux, this is **KVM**; on macOS, it is **Hypervisor.framework** (HVF); on Windows, it is **WHP**. This ensures that the guest CPU and memory are physically isolated from the host [README.md:119-121]().
2.  **`msb_krun` / `libkrun` (The Monitor)**: A specialized VMM (Virtual Machine Monitor) that exposes a minimal set of `virtio` devices (console, network, files, disks) to the guest [README.md:32-37]().
3.  **Guest Agent (`agentd`)**: Runs as PID 1 inside the guest. While it is part of the microsandbox infrastructure, it operates within the untrusted boundary and communicates with the host via a restricted CBOR-based protocol over a serial channel.

### Trust Assumptions
*   **Host is Trusted**: The user's machine, the `msb` binary, and the SDKs are trusted.
*   **Guest is Untrusted**: Any code running inside the VM—even if running as `root`—is considered malicious. A "root" user inside the guest does **not** have root privileges on the host.
*   **Network is Untrusted**: Egress is denied by default to prevent data exfiltration or SSRF attacks [docs/networking/overview.mdx:9-11]().

### Conceptual Security Flow

```mermaid
graph TD
    subgraph "Trusted Host Space"
        SDK["SDK / CLI"]
        Runtime["crates/runtime (VmBuilder)"]
        NetStack["crates/network (smoltcp)"]
        SecretStore["Secret Handling (Host-only)"]
    end

    subgraph "Hardware Isolation Layer"
        Hypervisor["KVM / HVF / WHP"]
    end

    subgraph "Untrusted Guest Space"
        AgentD["crates/agentd (PID 1)"]
        UserCode["Untrusted AI Agent / Script"]
    end

    SDK --> Runtime
    Runtime -- "Spawns" --> Hypervisor
    Hypervisor -- "Encloses" --> AgentD
    AgentD -- "Executes" --> UserCode
    
    UserCode -- "Network Request" --> NetStack
    NetStack -- "Placeholder Swap" --> SecretStore
    SecretStore -- "Clean Request" --> Internet["Public Internet"]
```
**Sources:** [README.md:28-40](), [crates/network/lib/proxy.rs:159-188](), [docs/networking/overview.mdx:7-11]()

## Subsystem Overviews

The security model is implemented across three primary subsystems, each documented in detail on its respective child page.

### 1. Isolation Boundary & Hardening
The core of the sandbox is the microVM. Unlike containers which share the host kernel, microsandbox boots a dedicated kernel for every sandbox.
*   **Virtio Channels**: Communication is limited to specific virtio devices.
*   **Privilege Separation**: Root inside the guest is mapped to a non-privileged process on the host.
*   **Hardening**: Supports dropping Linux capabilities and read-only rootfs mounts.

For details, see [Isolation Boundary & Hardening](#5.1).

### 2. Network Defenses & Secret Handling
All networking is implemented via an in-process TCP/IP stack (`smoltcp`) on the host. The guest has no direct raw socket access to the host's physical network.
*   **Egress Filtering**: Denies private ranges, loopback, and cloud metadata (SSRF protection) by default [crates/network/lib/policy/types.rs:164-188]().
*   **DNS Interception**: Protects against DNS rebinding and TOCTOU attacks by pinning resolutions [docs/networking/dns.mdx:7-14]().
*   **Secret Substitution**: Secrets never enter the VM. The host scans outgoing traffic for placeholders and injects real credentials only when the destination host is verified [crates/network/lib/secrets/handler.rs:1-5]().

For details, see [Network Defenses & Secret Handling](#5.2).

### 3. Filesystem & Image Security
The filesystem model ensures that a sandbox can only see what it is explicitly granted.
*   **Private Root**: The guest rootfs is typically an OCI image or a specific local directory.
*   **Copy-on-Write (CoW)**: Writable layers are isolated per sandbox, ensuring one sandbox cannot corrupt the shared image cache.
*   **Mount Minimization**: Virtio-fs is used to provide fine-grained access to host directories with strict permission mapping.

For details, see [Filesystem & Image Security](#5.3).

## Security Entity Mapping

The following diagram maps high-level security concepts to the specific Rust entities and files that enforce them.

```mermaid
classDiagram
    class NetworkPolicy {
        +default_egress: Action
        +rules: Vec~Rule~
        evaluate_egress()
    }
    class SecretsHandler {
        +eligible_for_substitution: Vec
        substitute(data)
    }
    class DnsForwarder {
        +gateway_ips: HashSet
        forward(query)
    }
    class TlsProxyContext {
        +expected_sni: String
        +tls_state: TlsState
    }

    NetworkPolicy --|> "crates/network/lib/policy/types.rs"
    SecretsHandler --|> "crates/network/lib/secrets/handler.rs"
    DnsForwarder --|> "crates/network/lib/dns/forwarder.rs"
    TlsProxyContext --|> "crates/network/lib/tls/proxy.rs"

    style NetworkPolicy stroke-width:2px
    style SecretsHandler stroke-width:2px
```
**Sources:** [crates/network/lib/policy/types.rs:43-60](), [crates/network/lib/secrets/handler.rs:72-111](), [crates/network/lib/dns/forwarder.rs:84-109](), [crates/network/lib/tls/proxy.rs:41-54]()

## Out of Scope
*   **Side-Channel Attacks**: While hardware isolation is used, protection against advanced CPU side-channels (e.g., Spectre/Meltdown) depends on the host kernel and hardware mitigations.
*   **Host Resource Exhaustion**: While CPU and Memory limits can be set, extreme disk I/O or process spawning on the host side (outside the VM) by the SDK is the responsibility of the host OS.
*   **Image Integrity (Signatures)**: Currently, microsandbox verifies OCI images by digest but does not perform cryptographic signature verification (e.g., Cosign) by default.

---
**Next Steps:**
*   Learn about [Isolation Boundary & Hardening](#5.1)
*   Configure [Network Defenses & Secret Handling](#5.2)
*   Understand [Filesystem & Image Security](#5.3)

---

