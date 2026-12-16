<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 15 Open Computer · fetched 2026-11-16 -->

# Open Computer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open-computer/README.md](open-computer/README.md)
- [open-computer/assets/OPEN_COMPUTER.png](open-computer/assets/OPEN_COMPUTER.png)
- [open-computer/scripts/bundle-base-image.ps1](open-computer/scripts/bundle-base-image.ps1)
- [open-computer/scripts/bundle-base-image.sh](open-computer/scripts/bundle-base-image.sh)
- [open-computer/scripts/fetch-base-image.ps1](open-computer/scripts/fetch-base-image.ps1)
- [open-computer/scripts/fetch-base-image.sh](open-computer/scripts/fetch-base-image.sh)

</details>



The **Open Computer** subsystem provides AnythingLLM AI agents with an isolated, purpose-built virtual desktop environment. Unlike standard tool-calling interfaces that run scripts directly on the host, Open Computer gives each agent a dedicated **QEMU-based Linux VM** (Debian 13.5 "Trixie"). This architecture ensures security through isolation while providing the agent with a rich set of tools—including a Chromium browser, a terminal, and a desktop environment—that it can manipulate natively via accessibility (A11y) APIs rather than relying solely on vision-model pixel coordinates [open-computer/README.md:19-27](), [open-computer/README.md:44-50]().

### Core Objectives
*   **Human-in-the-Loop**: Provides a live UI (XFCE-based) for users to observe agent actions and intervene via the `ask-user` extension [open-computer/README.md:51-53]().
*   **Security & Isolation**: Uses QEMU virtualization to prevent agent contamination of the host system [open-computer/README.md:44-50]().
*   **Efficiency**: Designed to work without vision models by using A11y APIs and optimized browser drivers that reduce token usage by approximately 60% compared to standard browser-use tools [open-computer/README.md:56-58]().
*   **Provider Agnostic**: The system communicates with LLMs via an OpenAI-compatible proxy, allowing inference to run locally (e.g., LM Studio) or via cloud providers [open-computer/README.md:65-70]().

---

### System Architecture Overview

The Open Computer ecosystem bridges the gap between the host machine (running AnythingLLM) and the guest virtual machine (running the agent harness).

#### Natural Language to Code Entity Mapping
The following diagram illustrates how a user request flows from natural language into specific code entities within the Open Computer subsystem.

```mermaid
graph TD
    subgraph "Host Space (AnythingLLM)"
        User["User Prompt"] -- "CLI Command" --> CLI["open-computer/cli/src/index.ts"]
        CLI -- "Executes" --> VM_Logic["open-computer/cli/src/vm.ts"]
        VM_Logic -- "Spawns" --> QEMU["QEMU Process"]
    end

    subgraph "Guest Space (Open Computer VM)"
        QEMU -- "Runs" --> Interface["open-computer/services/interface-service/index.js"]
        Interface -- "Loads" --> PiHarness["Pi Agent Harness"]
        PiHarness -- "Uses" --> Extensions["open-computer/services/extensions/"]
    end

    User -- "Visual Observation" --> WebUI["public/index.html (Port 9800)"]
    WebUI -- "WebSocket" --> Interface
```
**Sources:** [open-computer/README.md:71-85](), [open-computer/cli/src/vm.ts:1-22](), [open-computer/DEVELOPMENT.md:109-142]()

---

### Key Components

The subsystem is divided into three primary functional areas:

#### 1. The CLI Manager
Located in `open-computer/cli`, this TypeScript-based utility manages the lifecycle of the virtual machines. It handles QEMU binary resolution, disk image cloning, and port forwarding for SSH and the web interface [open-computer/cli/src/config.ts:7-22](), [open-computer/cli/src/vm.ts:111-160]().
*   **Commands**: Includes `base` (for golden image setup), `create` (for new agent instances), and `up/down` (for session control) [open-computer/cli/src/commands/base.ts:25-30](), [open-computer/cli/src/commands/control.ts:89-95]().

#### 2. The Base Image
A "golden" Debian image stored in `master/base_image/base.qcow2`. Agents use **Copy-on-Write (CoW)** overlays to ensure that each agent starts from a clean state without duplicating the multi-gigabyte base image [open-computer/README.md:62-64](), [open-computer/cli/src/vm.ts:133-133]().
*   **Provisioning**: The `provision.sh` script pre-loads the VM with XFCE, Chromium, and the internal services required for agent operation [open-computer/cli/src/commands/base.ts:110-127]().
*   **Base Image Management**: Scripts like `fetch-base-image.sh` and `fetch-base-image.ps1` are used to download the base image, while `bundle-base-image.sh` and `bundle-base-image.ps1` are used to create the distributable base image archives [open-computer/scripts/fetch-base-image.sh:1-91](), [open-computer/scripts/fetch-base-image.ps1:1-105](), [open-computer/scripts/bundle-base-image.sh:1-59](), [open-computer/scripts/bundle-base-image.ps1:1-74]().

#### 3. Guest Services
Inside the VM, a suite of Node.js services facilitates communication:
*   **Interface Service**: An Express/WebSocket server that acts as the bridge between the agent harness and the VM's operating system [open-computer/README.md:77-78]().
*   **Memory Manager**: Handles long-term persistence of agent findings using the `pi-hermes-memory` package [open-computer/README.md:79-80]().

---

### Virtual Machine Lifecycle

The following diagram details the interaction between the CLI and the QEMU engine during VM instantiation.

```mermaid
sequenceDiagram
    participant U as User
    participant C as CLI (commands/control.ts)
    participant R as Registry (registry.ts)
    participant V as VM Builder (vm.ts)
    participant Q as QEMU

    U->>C: open-computer up <name>
    C->>R: agentExists(name)
    R-->>C: Agent Metadata (JSON)
    C->>V: buildQemuArgs(opts)
    V-->>C: -accel hvf/kvm/whpx, -drive file=disk.qcow2...
    C->>Q: spawn(qemu-system-arch)
    Q->>Q: Boot Debian + XFCE
    C->>C: waitForSsh(ssh_port)
    Note over C, Q: VM is ready for Agent interaction
```
**Sources:** [open-computer/cli/src/commands/control.ts:56-85](), [open-computer/cli/src/vm.ts:71-91](), [open-computer/cli/src/vm.ts:111-160]()

---

### Sub-Pages

For deeper technical documentation on specific parts of the Open Computer subsystem, refer to the following pages:

*   **[Open Computer Architecture and Setup](#15.1)**
    Covers the QEMU hardware acceleration (HVF on macOS, KVM on Linux, WHPX on Windows), base image creation via `fetch-base-image` scripts, and the directory structure for agent overlays [open-computer/cli/src/config.ts:7-22](), [open-computer/scripts/fetch-base-image.sh:11-20]().

*   **[Open Computer Services](#15.2)**
    Details the internal Node.js services running at `/opt/open-computer` inside the VM, including the `cdp-eval.js` bridge for Chromium automation and the tool extension system (e.g., `ask-user.ts`, `save-deliverable.ts`) [open-computer/DEVELOPMENT.md:130-142](), [open-computer/README.md:77-80]().

---
**Sources:**
- [open-computer/README.md:19-85]()
- [open-computer/DEVELOPMENT.md:1-179]()
- [open-computer/cli/src/vm.ts:71-160]()
- [open-computer/cli/src/config.ts:7-22]()
- [open-computer/cli/src/commands/base.ts:25-127]()
- [open-computer/cli/src/commands/control.ts:56-126]()
- [open-computer/scripts/fetch-base-image.sh:1-91]()
- [open-computer/scripts/fetch-base-image.ps1:1-105]()
- [open-computer/scripts/bundle-base-image.sh:1-59]()
- [open-computer/scripts/bundle-base-image.ps1:1-74]()

---

