<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 4 Feature Plugins · fetched 2026-11-13 -->

# Feature Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-community-plugins/package.json](packages/dsh-community-plugins/package.json)
- [packages/dsh-git-graph/package.json](packages/dsh-git-graph/package.json)
- [packages/dsh-liangshen/package.json](packages/dsh-liangshen/package.json)
- [packages/dsh-pet/package.json](packages/dsh-pet/package.json)
- [packages/dsh-plugin-manager/package.json](packages/dsh-plugin-manager/package.json)
- [packages/dsh-remote-web-ui/package.json](packages/dsh-remote-web-ui/package.json)
- [packages/dsh-skill-explorer/package.json](packages/dsh-skill-explorer/package.json)
- [packages/dsh-ssh/package.json](packages/dsh-ssh/package.json)
- [packages/dsh-task-board/package.json](packages/dsh-task-board/package.json)
- [packages/dsh-tool-describe-image/package.json](packages/dsh-tool-describe-image/package.json)
- [packages/skins/skin-center/package.json](packages/skins/skin-center/package.json)

</details>



This section provides a high-level overview of the core functional plugin packages housed under the `packages/` directory of the DSH Web GUI codebase. Each plugin encapsulates distinct features and capabilities, typically comprising client and host components, APIs, UI panels, and runtime logic. These plugins extend the DSH Web platform’s modularity by enabling dynamic feature sets that can be composed, enabled, or updated independently without modifying the core DSH source.

For detailed technical information, internal architecture, and usage examples, please see the dedicated child pages linked for each plugin. This parent page focuses primarily on summarizing the purpose, scope, and key responsibilities of each plugin and how these relate to one another within the system.

---

## Task Board

The Task Board plugin (`@linxin666/dsh-client-ui-task-board`) provides a host-authoritative task ledger system integral to managing and executing complex workflows in the DSH environment. It integrates a domain core that maintains task state, workflows, tags, and project partitions with client-side Kanban-style UI components. On the host side, it offers cron scheduling, session-level ledger persistence, and optional cross-platform idle-sleep protection to ensure task reliability.

The plugin’s architecture cleanly separates domain logic, UI rendering, and host runtime services, allowing mounting without source code changes. It leverages injected dependencies such as workspace and session controllers, connection clients, and remote API clients.

For architectural and implementation details, see the [Task Board](#4.1) child page.

---

## Remote Web UI

The Remote Web UI plugin (`@linxin666/dsh-remote-web-ui`) enables seamless cross-device sharing of the DSH Web GUI session. Its key feature is scan-to-pair device integration, using QR codes and one-time tokens to securely bind multiple devices (e.g., phones and PCs) into a shared interface session. It supports gated remote API channels for communication, LAN bind toggles, and optionally Cloudflare tunnels with stable-origin relays for robust WAN connectivity.

This plugin also adapts the web GUI for mobile portrait use with gesture and CSS enhancements. Additionally, it includes a self-update mechanism for the remote UI codebase, ensuring synchronized software versions across devices.

See the detailed discussion in the [Remote Web UI](#4.2) page.

---

## Desktop Pet

The Desktop Pet plugin (`@linxin666/dsh-pet`) is a fun companion feature providing registry-driven floating pets rendered over the main UI. Each pet tracks affinity scores based on interactions like feeding and petting, reacting dynamically to model activity. The host side includes a PetService that manages the pet registry, assets, events, decorations, and voice packs.

Client-side rendering merges several animation techniques including sprite sheets, 2D frames, and Live2D runtime, allowing rich visual effects and seamless renderer switching. The gameplay ledger maintains pet economy and user affinity, complemented by settings cards and HUD elements for user interaction.

For a full architectural walkthrough and gameplay description, refer to [Desktop Pet](#4.3).

---

## SSH Plugin

The SSH plugin (`@linxin666/dsh-ssh`) equips the DSH GUI with remote SSH capabilities including a persistent SSH connection pool with jump-host support. It supports executing remote commands with PTY terminals, SFTP file transfers, local port-forward tunneling, and cluster command execution for managing multiple hosts. SSH configurations are imported from user-managed JSON stores or standard SSH config files.

UI elements include routes and panel interfaces for host management and connection controls. This plugin facilitates deep integration of remote system control within the DSH Web environment.

More details can be found on the [SSH Plugin](#4.4) page.

---

## Git Graph

The Git Graph plugin (`@linxin666/dsh-client-ui-git-graph`) brings host-backed git repository management to the DSH Web UI. It provides a blank-session branch selector, branch chips, and an interactive Git graph dialog for visualizing commit history. Underlying host services run git commands securely with appropriate guards and maintain synchronization.

The plugin boundary and integration with the host git runner is documented as an architectural decision record (ADR). The UI seamlessly integrates with conversation and session controllers to augment workflows involving code repositories.

For implementation details, refer to [Git Graph](#4.5).

---

## Describe Image & Model Capabilities

This plugin (`@linxin666/dsh-tool-describe-image`) offers a vision client tool that enables text-based image understanding via vision-language models compatible with OpenAI endpoints. It provides native image capability detection, attach routes for image references, and hooks into the send flow for querying model capabilities. The related `model-capabilities` package and a settings card provide user controls over this feature.

It enables models to “describe” images from local paths, URLs, or attachments, enhancing multimodal workflows within DSH.

See [Describe Image & Model Capabilities](#4.6) for architecture and usage.

---

## LiangShen Agent Preset

The LiangShen Agent Preset plugin (`@linxin666/dsh-liangshen`) composes a minimalistic agent persona with a structured workspace prompt setup for disciplined AI interaction. It anchors user sessions on a foundational tool surface exposing native utilities like bash, string replacement editors, skill calls, and exit plan modes. From the second dialogue turn onward, it enables a Programmatic Tool Call (PTC) execution mode, passing calls via a single `run_code` API transport.

The preset integrates a tool catalog and an SDK to maintain semantic input/output contracts with error handling. The client UI adds a lever for switching the preset’s modes, with hot-pluggable support via cordis patching to avoid source changes.

More on this can be found in [LiangShen Agent Preset](#4.7).

---

## Doctor (Diagnosis & Recovery)

Doctor is a critical plugin that provides system diagnosis, inventory, snapshot management, journaling, transaction logging, and recovery mechanisms. It includes core locking logic, an agent supervisor, a capsule environment for safe execution, CLI tools, and a recovery console for troubleshooting and restoring system states.

This plugin functions as the core backbone for diagnosis and persistent state recovery in DSH, supporting robust operational reliability.

Refer to [Doctor (Diagnosis & Recovery)](#4.8) for details.

---

## Plugin Manager

The Plugin Manager plugin (`@linxin666/dsh-client-ui-plugin-manager`) manages the lifecycle of other plugins. It exposes host routes and gateways for enabling, disabling, updating plugins, and conflict resolution. On the client, it surfaces a PluginManagerTab UI integrated into the Plugins settings section for user control over installed extensions.

It maintains plugin profile state, orchestrates version logic, and handles install-time conflict actions with undo capabilities, offloading failures to repair conversations.

Details are available on [Plugin Manager](#4.9).

---

## Session Archive, Session ID, Usage & Skill Explorer

This grouping includes smaller utility plugins:

- Session Archive supports selection, cascade deletion, and janitor housekeeping of archived sessions.
- Session ID manages unique session identification tokens.
- Usage plugin manages tokens and vouchers for API usage tracking.
- Skill Explorer provides a skill-centric browser panel to view, enable, disable, create, or delete skills by source category (bundled, project, custom, runtime).

These plugins offer utility and user experience enhancements around session and skill management.

See [Session Archive, Session ID, Usage & Skill Explorer](#4.10) page for descriptions and UI details.

---

# Feature Plugins and the Code Structure

Each feature plugin typically includes:

- A `cordis.patch.yml` file for the patch bundling and hot-pluggable mounting system.
- Host runtime code implementing core services, schedulers, or connection pools.
- Client UI components including panels, routes, and interactors.
- Dependency injection configuration declaring injected client and API packages.
- Typically split into a client half exposing UI and a host half managing domain and runtime responsibilities.

---

# Bridging Natural Language Features to Code Entities

```mermaid
flowchart TB
  subgraph Natural Language Space
    direction TB
    NL_TaskBoard["Task Board\n(Host Task Ledger, UI Kanban)"]
    NL_RemoteWebUI["Remote Web UI\n(Device Pairing, Tunnels, Mobile)"]
    NL_DesktopPet["Desktop Pet\n(Pet Registry, Animation, Economy)"]
    NL_SSHPlugin["SSH Plugin\n(Connection Pool, PTY, SFTP, Tunnels)"]
    NL_GitGraph["Git Graph\n(Host Git Runner, Branch Selector, UI)"]
    NL_DescribeImage["Describe Image & Model Caps\n(Vision Client, Attachment Routes)"]
    NL_LiangShen["LiangShen Agent Preset\n(PTC run_code, Tool Catalog)"]
    NL_Doctor["Doctor\n(Diagnosis, Recovery, CLI)"]
    NL_PluginManager["Plugin Manager\n(Enable/Disable, Update, Conflict Management)"]
    NL_SessionGroup["Session Archive, ID, Usage, Skill Explorer\n(Utility Plugins)"]
  end
    
  subgraph Code Entity Space
    direction TB
    Code_TaskBoard["@linxin666/dsh-client-ui-task-board\n/src/, /client/, host-runner"]
    Code_RemoteWebUI["@linxin666/dsh-remote-web-ui\n/src/, client.js, cordis.patch.yml"]
    Code_DesktopPet["@linxin666/dsh-pet\n/PetService, renderers, assets, ledger"]
    Code_SSHPlugin["@linxin666/dsh-ssh\n/ssh2 pool, PTY, SFTP, tunnels"]
    Code_GitGraph["@linxin666/dsh-client-ui-git-graph\n/host git runner, branch chips"]
    Code_DescribeImage["@linxin666/dsh-tool-describe-image\n/vision client, routes, hooks"]
    Code_LiangShen["@linxin666/dsh-liangshen\n/presets/, tools/, run_code mode"]
    Code_Doctor["@linxin666/dsh-doctor\n/journal, recover core, CLI console"]
    Code_PluginManager["@linxin666/dsh-client-ui-plugin-manager\n/plugin-manager tab, host routes"]
    Code_SessionGroup["@linxin666/dsh-session-archive & dsh-skill-explorer\n/selection, token bank, skill panel"]
  end

  NL_TaskBoard -->|Implements| Code_TaskBoard
  NL_RemoteWebUI -->|Implements| Code_RemoteWebUI
  NL_DesktopPet -->|Implements| Code_DesktopPet
  NL_SSHPlugin -->|Implements| Code_SSHPlugin
  NL_GitGraph -->|Implements| Code_GitGraph
  NL_DescribeImage -->|Implements| Code_DescribeImage
  NL_LiangShen -->|Implements| Code_LiangShen
  NL_Doctor -->|Implements| Code_Doctor
  NL_PluginManager -->|Implements| Code_PluginManager
  NL_SessionGroup -->|Implements| Code_SessionGroup
```

---

# Feature Plugins Interaction Overview

```mermaid
graph LR
  DSH_Web[DSH Web GUI Host]

  TB["@linxin666/dsh-client-ui-task-board"]
  RWUI["@linxin666/dsh-remote-web-ui"]
  PET["@linxin666/dsh-pet"]
  SSH["@linxin666/dsh-ssh"]
  GG["@linxin666/dsh-client-ui-git-graph"]
  DIAG["@linxin666/dsh-tool-describe-image"]
  LP["@linxin666/dsh-liangshen"]
  DOCTOR["@linxin666/dsh-doctor"]
  PM["@linxin666/dsh-client-ui-plugin-manager"]
  UTIL["@linxin666/dsh-session-archive, session-id, usage, skill-explorer"]

  DSH_Web --> TB
  DSH_Web --> RWUI
  DSH_Web --> PET
  DSH_Web --> SSH
  DSH_Web --> GG
  DSH_Web --> DIAG
  DSH_Web --> LP
  DSH_Web --> DOCTOR
  DSH_Web --> PM
  DSH_Web --> UTIL
```

This diagram shows all feature plugins as integrated components mounted on the main DSH Web GUI host environment. Each plugin operates either as a host runtime extension, a client UI extension, or both, interacting with shared APIs and services.

---

# Summary

The feature plugins form the functional backbone of the DSH Web ecosystem, each targeting specific domains:

- **Task Board** manages task workflows with session synchronicity and host cron.
- **Remote Web UI** enables secure, multi-device Web GUI sharing.
- **Desktop Pet** adds a lively avatar and gameplay economy.
- **SSH Plugin** provides rich remote SSH capabilities inside DSH.
- **Git Graph** integrates Git repository visualization and operations.
- **Describe Image & Model Capabilities** provides vision-language integration.
- **LiangShen Agent Preset** composes a disciplined AI agent environment.
- **Doctor** secures system diagnosis and recovery functions.
- **Plugin Manager** controls lifecycle and conflict management of plugins.
- **Session Archive and Utility Plugins** handle session data, tokens, and skills.

Each plugin can be hot-plugged and updated independently, mounted via Cordis patch configuration with minimal source intrusion. This modularity enables flexible extensions of the DSH Web platform.

For full technical and usage details, please visit the individual child pages of each plugin.

---

## Sources

- `packages/dsh-task-board/package.json:1-99`  
- `packages/dsh-remote-web-ui/package.json:1-106`  
- `packages/dsh-pet/package.json:1-107`  
- `packages/dsh-ssh/package.json:1-104`  
- `packages/dsh-git-graph/package.json:1-102`  
- `packages/dsh-tool-describe-image/package.json:1-105`  
- `packages/dsh-liangshen/package.json:1-94`  
- `packages/dsh-plugin-manager/package.json:1-81`  
- `packages/dsh-skill-explorer/package.json:1-75`  
- `packages/skins/skin-center/package.json:1-80`

---

