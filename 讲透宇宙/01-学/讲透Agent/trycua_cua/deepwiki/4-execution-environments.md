<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 4 Execution Environments · fetched 2026-11-13 -->

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cua-spaces-desktop/src/model/app-model.ts](apps/cua-spaces-desktop/src/model/app-model.ts)
- [apps/cua-spaces-desktop/src/model/local-runtime.test.ts](apps/cua-spaces-desktop/src/model/local-runtime.test.ts)
- [apps/cua-spaces-desktop/src/model/local-runtime.ts](apps/cua-spaces-desktop/src/model/local-runtime.ts)
- [apps/cua-spaces-web/e2e/first-space.spec.ts](apps/cua-spaces-web/e2e/first-space.spec.ts)
- [apps/cua-spaces-web/src/bridge/new-space.ts](apps/cua-spaces-web/src/bridge/new-space.ts)
- [apps/cua-spaces/src/components/desktop/MainWindow.tsx](apps/cua-spaces/src/components/desktop/MainWindow.tsx)
- [apps/cua-spaces/src/components/desktop/NewSpaceWizard.test.tsx](apps/cua-spaces/src/components/desktop/NewSpaceWizard.test.tsx)
- [apps/cua-spaces/src/components/desktop/NewSpaceWizard.tsx](apps/cua-spaces/src/components/desktop/NewSpaceWizard.tsx)
- [apps/cua-spaces/src/components/desktop/Sym.tsx](apps/cua-spaces/src/components/desktop/Sym.tsx)
- [apps/cua-spaces/src/model/window.ts](apps/cua-spaces/src/model/window.ts)
- [apps/cua-spaces/src/styles/app.css](apps/cua-spaces/src/styles/app.css)
- [docs/content/docs/cua-sdk/guides/local-runtimes.mdx](docs/content/docs/cua-sdk/guides/local-runtimes.mdx)
- [libs/cua/crates/cua-disk/src/gc.rs](libs/cua/crates/cua-disk/src/gc.rs)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/create-gpu.json](libs/cua/crates/cua-spaces-app-core/parity/golden/create-gpu.json)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/create-microvm.json](libs/cua/crates/cua-spaces-app-core/parity/golden/create-microvm.json)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/create-resources.json](libs/cua/crates/cua-spaces-app-core/parity/golden/create-resources.json)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/create-space.json](libs/cua/crates/cua-spaces-app-core/parity/golden/create-space.json)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/placement-picker.json](libs/cua/crates/cua-spaces-app-core/parity/golden/placement-picker.json)
- [libs/cua/crates/cua-spaces-app-core/parity/golden/your-cloud.json](libs/cua/crates/cua-spaces-app-core/parity/golden/your-cloud.json)
- [libs/cua/crates/cua-spaces-app-core/src/wizard.rs](libs/cua/crates/cua-spaces-app-core/src/wizard.rs)
- [libs/cua/crates/cua-vmm/src/auto.rs](libs/cua/crates/cua-vmm/src/auto.rs)
- [libs/cua/crates/cua-vmm/src/container/egress.rs](libs/cua/crates/cua-vmm/src/container/egress.rs)
- [libs/cua/crates/cua-vmm/src/container/mod.rs](libs/cua/crates/cua-vmm/src/container/mod.rs)
- [libs/cua/crates/cua-vmm/src/egress.rs](libs/cua/crates/cua-vmm/src/egress.rs)
- [libs/cua/crates/cua-vmm/src/gpu.rs](libs/cua/crates/cua-vmm/src/gpu.rs)
- [libs/cua/crates/cua-vmm/src/managed.rs](libs/cua/crates/cua-vmm/src/managed.rs)
- [libs/cua/crates/cua-vmm/src/managed_wsl.rs](libs/cua/crates/cua-vmm/src/managed_wsl.rs)
- [libs/cua/crates/cua-vmm/src/storage.rs](libs/cua/crates/cua-vmm/src/storage.rs)
- [libs/cua/crates/cua-vmm/src/types.rs](libs/cua/crates/cua-vmm/src/types.rs)
- [libs/images/README.md](libs/images/README.md)
- [libs/images/sandbox-images.json](libs/images/sandbox-images.json)

</details>



This page serves as the parent section for virtual machine and container runtimes, image catalogs, and execution backends that host computer-use sandboxes in the Cua platform. The execution environment subsystem handles runtime resolution, image distribution, and resource isolation across local and remote hosts.

For deep technical details, refer to the child pages:
- [Runtime and Provider Architecture](#4.1) — cua-vmm auto/managed/container runtimes, runtime/kind resolution, density, GPU and egress; cua_sandbox runtime backends
- [Docker, XFCE and KASM Images](#4.2) — libs/xfce, libs/xfce-cua, libs/kasm Dockerfiles, supervisord/noVNC setup, lumier container wrapper
- [QEMU and Android Runtimes](#4.3) — libs/qemu-docker linux/windows/android images, QEMU runtime modes, Android emulator transport
- [Sandbox Image Catalog and Build Pipeline](#4.4) — libs/images: sandbox-images.json pins, bench/osworld/omarchy/macos/linux/windows image builds, manifest tooling in scripts/images, and CD workflows

---

## Overview of Execution Backends

The Cua runtime architecture manages execution spaces via `cua-vmm` and associated container or VM engines [libs/cua/crates/cua-vmm/src/auto.rs:1-17](). Depending on the host operating system, guest image type (`ImageKind::Vm` or `ImageKind::Container`), and available acceleration, the system automatically resolves the appropriate backend [libs/cua/crates/cua-vmm/src/auto.rs:30-44]().

Title: Runtime and Provider Architecture Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    AutoSelect["Backend_Auto_Selection"]
    ManagedVM["Built_In_Linux_Runtime"]
    ContainerEngine["Container_Runtime_Engine"]
    end

    subgraph "CodeEntitySpace"
    AutoModule["auto.rs<br/>libs/cua/crates/cua-vmm/src/auto.rs:1"]
    ManagedModule["managed.rs<br/>libs/cua/crates/cua-vmm/src/managed.rs:1"]
    ContainerModule["container/mod.rs<br/>libs/cua/crates/cua-vmm/src/container/mod.rs:1"]
    WslModule["managed_wsl.rs<br/>libs/cua/crates/cua-vmm/src/managed_wsl.rs:1"]
    end

    AutoSelect --> AutoModule
    ManagedVM --> ManagedModule
    ContainerEngine --> ContainerModule
    ManagedVM --> WslModule

    AutoModule -->|"selects backend"| ContainerModule
    AutoModule -->|"falls back to"| ManagedModule
```

Sources: [libs/cua/crates/cua-vmm/src/auto.rs:1-44](), [libs/cua/crates/cua-vmm/src/managed.rs:1-46](), [libs/cua/crates/cua-vmm/src/container/mod.rs:1-13](), [libs/cua/crates/cua-vmm/src/managed_wsl.rs:1-42]()

---

## Image Catalogs and Wizard Integration

Sandbox creation is driven by centralized image catalogs defined in `libs/images/sandbox-images.json` [libs/images/sandbox-images.json:1-3](). These definitions ensure consistency across the Cua Spaces application UI, CLI tools, and automated evaluation benchmarks.

Title: Image Catalog to Wizard Component Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    Catalog["Sandbox_Image_Catalog"]
    WizardUI["New_Space_Wizard"]
    end

    subgraph "CodeEntitySpace"
    SandboxImagesJson["sandbox_images_json<br/>libs/images/sandbox-images.json:1"]
    WizardModule["wizard.rs<br/>libs/cua/crates/cua-spaces-app-core/src/wizard.rs:15"]
    NewSpaceWizard["NewSpaceWizard.tsx<br/>apps/cua-spaces/src/components/desktop/NewSpaceWizard.tsx:1"]
    end

    Catalog --> SandboxImagesJson
    WizardUI --> WizardModule
    WizardModule -->|"includes"| SandboxImagesJson
    NewSpaceWizard -->|"renders options from"| WizardModule
```

Sources: [libs/images/sandbox-images.json:1-8](), [libs/cua/crates/cua-spaces-app-core/src/wizard.rs:15-25](), [apps/cua-spaces/src/components/desktop/NewSpaceWizard.tsx:1-42]()

---

## Sub-Topic Summary

### 1. Runtime and Provider Architecture
The `cua-vmm` crate provides automated runtime selection (`auto::select`), managing container runtimes (`container::ContainerRuntime`), managed Linux VMs via Colima/Lima (`managed::*`), and WSL2 integration on Windows (`managed::wsl::*`) [libs/cua/crates/cua-vmm/src/auto.rs:37-55](), [libs/cua/crates/cua-vmm/src/managed.rs:1-46](), [libs/cua/crates/cua-vmm/src/container/mod.rs:1-13](), [libs/cua/crates/cua-vmm/src/managed_wsl.rs:1-42](). For details, see [Runtime and Provider Architecture](#4.1).

### 2. Docker, XFCE and KASM Images
Container environments utilizing XFCE desktop environments, `supervisord`, `noVNC`, and the `lumier` container wrapper for nested execution [libs/images/README.md:5-12](). For details, see [Docker, XFCE and KASM Images](#4.2).

### 3. QEMU and Android Runtimes
Hardware-emulated execution environments supporting Linux, Windows, and Android workloads via QEMU image wrappers and gRPC-based emulator transport layers [libs/images/README.md:13-15](). For details, see [QEMU and Android Runtimes](#4.3).

### 4. Sandbox Image Catalog and Build Pipeline
Managed image definitions (`sandbox-images.json`), pinned base layers, automated multi-arch build pipelines, and manifest verification tools [libs/images/sandbox-images.json:1-10](), [libs/images/README.md:15-36](). For details, see [Sandbox Image Catalog and Build Pipeline](#4.4).

Sources: [libs/cua/crates/cua-vmm/src/auto.rs:37-55](), [libs/cua/crates/cua-vmm/src/managed.rs:1-46](), [libs/cua/crates/cua-vmm/src/container/mod.rs:1-13](), [libs/cua/crates/cua-vmm/src/managed_wsl.rs:1-42](), [libs/images/README.md:5-36](), [libs/images/sandbox-images.json:1-10]()

---

