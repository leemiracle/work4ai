<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 7 Packed Binaries (.smolmachine) · fetched 2026-11-16 -->

# Packed Binaries (.smolmachine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-checkpoint/examples/roundtrip.rs](crates/smolvm-checkpoint/examples/roundtrip.rs)
- [crates/smolvm-checkpoint/tests/consumer.rs](crates/smolvm-checkpoint/tests/consumer.rs)
- [crates/smolvm-pack/src/lib.rs](crates/smolvm-pack/src/lib.rs)
- [crates/smolvm-pack/src/macho.rs](crates/smolvm-pack/src/macho.rs)
- [crates/smolvm-pack/src/packer.rs](crates/smolvm-pack/src/packer.rs)
- [crates/smolvm-smolfile/src/lib.rs](crates/smolvm-smolfile/src/lib.rs)
- [docs/smolfile.md](docs/smolfile.md)
- [src/checkpoint_store.rs](src/checkpoint_store.rs)
- [src/cli/pack.rs](src/cli/pack.rs)
- [src/cli/pack_run.rs](src/cli/pack_run.rs)
- [src/cli/smolfile.rs](src/cli/smolfile.rs)
- [src/data/resources.rs](src/data/resources.rs)
- [src/pack_export.rs](src/pack_export.rs)

</details>



This page provides an overview of the packaging system in `smolvm`, which allows users to bundle a complete Linux microVM workload—including OCI image layers, runtime libraries, and VM configuration—into a single portable artifact [src/cli/pack.rs:1-8](). These artifacts (`.smolmachine` files or standalone executables) enable hardware-isolated workloads to be distributed and run on any compatible host without requiring a pre-installed `smolvm` daemon [src/cli/pack.rs:1-8]().

For deep technical details, see the child pages:
- [Creating Packed Binaries](#7.1)
- [Running Packed Binaries](#7.2)

---

### Overview of Portability

A packed binary encapsulates the entire execution environment. When executed, it extracts its contents into a content-addressed cache and initializes a microVM via libkrun [src/cli/pack_run.rs:1-10]().

| Feature | Description |
| :--- | :--- |
| **Isolation** | Real hardware-level isolation via `Hypervisor.framework` (macOS) or KVM (Linux) [crates/smolvm-pack/src/format.rs:5-7](). |
| **Zero-Install** | Binaries can be single-file executables or a stub combined with a `.smolmachine` sidecar [src/cli/pack.rs:42-50](). |
| **Footers** | Uses trailing binary headers such as `SMOLPACK` and `SMOLLIBS` for asset discovery [crates/smolvm-pack/src/format.rs:23-30](). |
| **Modes** | Supports `PackMode::Container` (ephemeral OCI layers) and `PackMode::Vm` (persistent overlay states) [crates/smolvm-pack/src/format.rs:23-30](). |

Sources: [src/cli/pack.rs:1-8](), [crates/smolvm-pack/src/format.rs:5-30]()

---

### The Packing Format

The packing format utilizes a trailing footer mechanism to append compressed assets and metadata to an executable without interfering with OS binary loaders [crates/smolvm-pack/src/format.rs:1-30](). On macOS, Mach-O binary section manipulation is used to preserve code-signing validity [crates/smolvm-pack/src/macho.rs:1-12]().

#### Binary Structure
In standard sidecar mode, a stub binary is paired with a `.smolmachine` archive:
1. **Stub Executable**: A small wrapper binary containing extraction logic and platform libraries (`SMOLLIBS` footer) [src/cli/pack_run.rs:1-10]().
2. **Sidecar (`.smolmachine`)**: Contains:
   - **Assets**: Compressed tarballs (`assets.tar.zst`) with OCI layers and the agent rootfs [crates/smolvm-pack/src/packer.rs:1-15]().
   - **Manifest**: A JSON `PackManifest` describing hardware configuration (CPU, memory) [crates/smolvm-pack/src/packer.rs:1-15]().
   - **`SMOLPACK` Footer**: A trailing structure containing offsets, sizes, and a CRC32 checksum [crates/smolvm-pack/src/packer.rs:1-15]().

**Diagram: Pack System Components**
```mermaid
graph TD
    subgraph "StubBinary"
        STUB["src/cli/pack_run.rs run_as_packed_binary"]
        LIBS_FOOTER["crates/smolvm-pack/src/format.rs LibsFooter SMOLLIBS"]
    end

    subgraph "SidecarArtifact"
        ASSETS["crates/smolvm-pack/src/assets.rs AssetCollector"]
        MANIFEST["crates/smolvm-pack/src/format.rs PackManifest"]
        PACK_FOOTER["crates/smolvm-pack/src/format.rs PackFooter SMOLPACK"]
    end

    STUB -->|extracts| LIBS_FOOTER
    STUB -->|reads| PACK_FOOTER
    PACK_FOOTER -->|locates| MANIFEST
    PACK_FOOTER -->|locates| ASSETS

    classDef code font-family:monospace;
    class STUB,MANIFEST,PACK_FOOTER,LIBS_FOOTER code;
```
Sources: [crates/smolvm-pack/src/format.rs:23-30](), [src/cli/pack_run.rs:1-10]()

---

### Container vs. VM Execution Modes

Packed binaries support distinct execution semantics determined by `PackMode` [crates/smolvm-pack/src/format.rs:23-30]():

1. **Container Mode**: The default for OCI-sourced packages. Layers are extracted and executed via `crun` inside the guest VM. The rootfs is ephemeral; filesystem mutations do not persist after the VM terminates [src/pack_export.rs:60-70]().
2. **VM Mode**: Used when packing from a stopped VM state (`--from-vm`). Restores a pre-configured overlay disk snapshot, retaining pre-installed software, configurations, and state [src/pack_export.rs:60-70]().

**Diagram: Execution Flow Overview**
```mermaid
sequenceDiagram
    participant User
    participant Stub as "src/cli/pack_run.rs run_as_packed_binary"
    participant Detect as "crates/smolvm-pack/src/detect.rs detect_packed_mode"
    participant Extractor as "crates/smolvm-pack/src/extract.rs safe_unpack"
    participant Launcher as "src/cli/pack_run.rs PackRunCmd"
    
    User->>Stub: "./my-app run --args"
    Stub->>Detect: "detect_packed_mode()"
    Detect-->>Stub: "PackedMode Sidecar/Section/Embedded"
    Stub->>Extractor: "safe_unpack()"
    Stub->>Launcher: "run()"
    Launcher->>Launcher: "Boot VM & Execute CMD"
```
Sources: [crates/smolvm-pack/src/extract.rs:1-15](), [crates/smolvm-pack/src/detect.rs:1-25](), [src/cli/pack_run.rs:1-30]()

---

### Sub-Pages

- [Creating Packed Binaries](#7.1) — Covers the `PackCreateCmd` pipeline [src/cli/pack.rs:43-50](), transient pack VMs, `AssetCollector` [crates/smolvm-pack/src/assets.rs:1-12](), and Mach-O signing [crates/smolvm-pack/src/macho.rs:1-12]().
- [Running Packed Binaries](#7.2) — Covers `PackRunCmd`, execution mode detection [crates/smolvm-pack/src/detect.rs:1-25](), asset extraction caches [crates/smolvm-pack/src/extract.rs:1-15](), and dynamic `libkrun` invocation [src/cli/pack_run.rs:10-20]().

---
**Sources:**
* [src/cli/pack.rs:1-50]()
* [src/cli/pack_run.rs:1-30]()
* [crates/smolvm-pack/src/format.rs:1-30]()
* [crates/smolvm-pack/src/extract.rs:1-15]()
* [crates/smolvm-pack/src/assets.rs:1-12]()
* [crates/smolvm-pack/src/detect.rs:1-25]()
* [crates/smolvm-pack/src/macho.rs:1-12]()
* [src/pack_export.rs:60-70]()

---

