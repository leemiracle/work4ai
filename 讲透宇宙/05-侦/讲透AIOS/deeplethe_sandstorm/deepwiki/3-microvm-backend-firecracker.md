<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 3 MicroVM Backend (Firecracker) · fetched 2026-11-16 -->

# MicroVM Backend (Firecracker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN-v0.4-PHASE6.md](DESIGN-v0.4-PHASE6.md)
- [DESIGN-v0.4.md](DESIGN-v0.4.md)
- [docs/VENDORED-FIRECRACKER.md](docs/VENDORED-FIRECRACKER.md)
- [scripts/dev/test-wp-uffd-memfd.py](scripts/dev/test-wp-uffd-memfd.py)

</details>



## Purpose and Scope

The MicroVM backend provides an optional, hardware-accelerated KVM/Firecracker execution path for Sandstorm, complementing the default gVisor (`runsc`) container runtime. Designed for high-density, secure sandbox isolation with rapid fork-on-write branching, this subsystem spans three core crates and a patched Firecracker VMM: `sandstorm-vmm` for VM lifecycle management, `sandstorm-uffd` for page-level write-protection and live-forking, and `sandstorm-cli` for developer operations. 

For full technical deep-dives, see the designated child pages:
- [Snapshots, Chains & Branching](#3.1)
- [Userfaultfd & Live Fork](#3.2)
- [Guest Rootfs, Kernel & Agent](#3.3)
- [CLI (sandstorm-cli)](#3.4)

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI & Tooling"]
        VMM["VM Management"]
        UFFD["Live Fork / UFFD"]
        Agent["Guest Agent"]
    end

    subgraph "Code Entity Space"
        C_CLI["crates/sandstorm-cli"]
        C_VMM["crates/sandstorm-vmm"]
        C_UFFD["crates/sandstorm-uffd"]
        C_AGENT["crates/sandstorm-agent"]
    end

    CLI --> C_CLI
    VMM --> C_VMM
    UFFD --> C_UFFD
    Agent --> C_AGENT

    C_VMM -.->|"uses memfd/chain"| docs1[docs/VENDORED-FIRECRACKER.md:57-61]
    C_UFFD -.->|"provides WpBranch"| design1[DESIGN-v0.4-PHASE6.md:14-22]

    style CLI fill:none,stroke:#000,stroke-width:1px
    style VMM fill:none,stroke:#000,stroke-width:1px
    style UFFD fill:none,stroke:#000,stroke-width:1px
    style Agent fill:none,stroke:#000,stroke-width:1px
    style C_CLI fill:none,stroke:#000,stroke-width:1px
    style C_VMM fill:none,stroke:#000,stroke-width:1px
    style C_UFFD fill:none,stroke:#000,stroke-width:1px
    style C_AGENT fill:none,stroke:#000,stroke-width:1px
    style docs1 fill:none,stroke:#000,stroke-width:1px
    style design1 fill:none,stroke:#000,stroke-width:1px
```
*Sources: `docs/VENDORED-FIRECRACKER.md:57-61` [docs/VENDORED-FIRECRACKER.md:57-61](), `DESIGN-v0.4-PHASE6.md:14-22` [DESIGN-v0.4-PHASE6.md:14-22]()*

---

## 3.1 Snapshots, Chains & Branching

Snapshot chains and fork-on-write branch semantics allow parent microVMs to be cloned into specialized child sandboxes without repeating cold-boot overhead. The VMM backend handles memory layouts using anonymous memory files (`memfd`), organizing incremental state changes into hierarchical snapshot chains with automated compaction.

For detailed technical analysis of chain management, memory backing descriptors, and cgroup resource containment, see [Snapshots, Chains & Branching](#3.1).

Sources: `docs/VENDORED-FIRECRACKER.md:57-61` [docs/VENDORED-FIRECRACKER.md:57-61]()

---

## 3.2 Userfaultfd & Live Fork

To achieve sub-10ms branch latency, Sandstorm implements an asynchronous live-fork mechanism leveraging userfaultfd write-protection (`UFFD_WP`). Because upstream Firecracker hardcodes `MAP_PRIVATE` for guest memory, Sandstorm relies on a vendored Firecracker branch that adds an opt-in `shared` configuration field for `MAP_SHARED` memfd mappings and `SnapshotType::VmstateOnly` [docs/VENDORED-FIRECRACKER.md:7-20]().

For detailed mechanics on raw page tracking, userfaultfd protocol handling, and the upstream Firecracker patch, see [Userfaultfd & Live Fork](#3.2).

```mermaid
graph TD
    subgraph "Live Fork Execution Flow"
        Start["BranchRequest"] --> UFFD["WpBranch::begin"]
        UFFD --> Pause["Pause Firecracker"]
        Pause --> Vmstate["SnapshotType::VmstateOnly"]
        Vmstate --> WP["Arm UFFDIO_WRITEPROTECT"]
        WP --> Resume["Resume Parent VM"]
        Resume --> Copy["Background Bulk Copy & Fault Handler"]
    end

    style Start fill:none,stroke:#000,stroke-width:1px
    style UFFD fill:none,stroke:#000,stroke-width:1px
    style Pause fill:none,stroke:#000,stroke-width:1px
    style Vmstate fill:none,stroke:#000,stroke-width:1px
    style WP fill:none,stroke:#000,stroke-width:1px
    style Resume fill:none,stroke:#000,stroke-width:1px
    style Copy fill:none,stroke:#000,stroke-width:1px
```
*Sources: `docs/VENDORED-FIRECRACKER.md:7-20` [docs/VENDORED-FIRECRACKER.md:7-20](), `DESIGN-v0.4-PHASE6.md:14-22` [DESIGN-v0.4-PHASE6.md:14-22]()*

Sources: `docs/VENDORED-FIRECRACKER.md:7-73` [docs/VENDORED-FIRECRACKER.md:7-72](), `DESIGN-v0.4-PHASE6.md:1-72` [DESIGN-v0.4-PHASE6.md:1-72]()

---

## 3.3 Guest Rootfs, Kernel & Agent

Guest environments are built using reproducible scripts (`build-rootfs.sh`) bundled with a custom minimalist kernel and the `rootfs-init` guest agent. The agent runs inside the microVM via a dedicated serial/vsock channel, orchestrating file streaming, environment configuration, and execution health checks.

For detailed instructions on rootfs generation, kernel compilation, and agent test suites, see [Guest Rootfs, Kernel & Agent](#3.3).

Sources: `docs/VENDORED-FIRECRACKER.md:44-51` [docs/VENDORED-FIRECRACKER.md:44-51]()

---

## 3.4 CLI (`sandstorm-cli`)

The `sandstorm-cli` utility exposes administrative and developer verbs for managing the MicroVM backend. It provides introspection commands (`doctor`), benchmarking suites (`bench`, `wp_bench`), sandbox control interfaces (`sandbox`), and image registry interactions (`hub pull/pack`, `from-image`).

For detailed documentation on CLI verbs and developer console simulations, see [CLI (sandstorm-cli)](#3.4).

Sources: `scripts/dev/test-wp-uffd-memfd.py:1-40` [scripts/dev/test-wp-uffd-memfd.py:1-40]()

---

