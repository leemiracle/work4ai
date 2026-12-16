<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [src/commands/feedback.ts](src/commands/feedback.ts)

</details>



The `1688-cli` is a professional command-line interface designed for Alibaba's 1688.com wholesale platform [package.json:1-4](). It serves as a bridge between the complex, anti-bot-heavy 1688 web environment and programmatic consumers like AI agents (Claude Code, Codex) or shell-based workflows [README.md:10-13]().

Unlike traditional scrapers, `1688-cli` mirrors the authentic buyer journey: from product discovery and supplier research to cart management, real-time seller chat, and order logistics tracking [README.md:15-22]().

### Key Capabilities

*   **Sourcing & Research**: High-performance product and supplier discovery using keyword search, image search, and competitive research datasets with scoring engines [README.md:28-40]().
*   **Communication**: Real-time IM interception for pre-sale inquiries and post-sale chat, including decoding of proprietary card message formats [CHANGELOG.md:143-153]().
*   **Transactional**: Complete cart and checkout lifecycle, including SKU specification mapping and order status monitoring [README.md:47-53]().
*   **Agent-First Design**: Native JSON output support, stable data contracts, and safety protocols for "Write-Actions" to prevent unauthorized financial transactions [AGENTS.md:71-103]().

### System Architecture Overview

The system operates using a layered architecture that transitions from high-level CLI commands to low-level browser automation and network interception.

#### Logical Flow: Natural Language to Code Entities

The following diagram illustrates how a user intent (Natural Language Space) maps to specific code entities and subsystems (Code Entity Space).

**Intent Mapping Diagram**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'Find a supplier for keyboards'"]
    B["'Check my order status'"]
  end

  subgraph "Code Entity Space"
    direction LR
    A --> C["src/commands/supplier/search.ts"]
    B --> D["src/commands/order/list.ts"]
    
    C --> E["src/session/mtop-capture.ts"]
    D --> E
    
    E --> F["src/session/browser.ts"]
    F --> G["Playwright / Chrome"]
  end
  
  subgraph "Persistence"
    G --> H["~/.1688/profile/state.json"]
  end
```
Sources: [AGENTS.md:19-31](), [README.md:97-134](), [src/session/paths.ts:15-15]()

#### Subsystem Integration

The CLI utilizes a profile-scoped daemon architecture to maintain warm browser contexts, significantly reducing latency for subsequent commands.

**System Component Interaction**
```mermaid
graph TD
  subgraph "CLI Layer"
    CLI["src/cli.ts (Commander)"]
    IO["src/io/output.ts (emit/info)"]
  end

  subgraph "Daemon Layer (Profile-Scoped)"
    D_SRV["src/daemon/server.ts"]
    D_CLI["src/daemon/client.ts"]
    LOCK["proper-lockfile"]
  end

  subgraph "Session Layer"
    B_MGR["src/session/browser.ts"]
    MTOP["src/session/mtop-capture.ts"]
    GUARD["src/session/navigation-guard.ts"]
  end

  CLI --> D_CLI
  D_CLI -- "Unix Socket / Named Pipe" --> D_SRV
  D_SRV --> B_MGR
  B_MGR --> MTOP
  MTOP --> GUARD
  D_SRV --> IO
```
Sources: [CHANGELOG.md:69-82](), [AGENTS.md:19-31](), [src/commands/feedback.ts:13-15]()

### Core Subsystems

*   **CLI Entrypoint**: Built on `commander`, handling global flags like `--json`, `--profile`, and `--headed` [package.json:75](), [CHANGELOG.md:77-79]().
*   **Daemon Architecture**: Manages background processes per profile to persist sessions and handle `opChain` concurrency [CHANGELOG.md:69-76]().
*   **Browser & MTOP Layer**: Uses Playwright with stealth evasions to intercept Mobile Taobao Open Platform (MTOP) API calls, providing clean data instead of brittle DOM scraping [package.json:77-80](), [CHANGELOG.md:143-153]().
*   **Observability**: A robust event system that logs `CommandEvent` cycles to JSONL files and captures diagnostic artifacts like screenshots on failure [src/commands/feedback.ts:35-49]().

### Child Pages

For deeper technical documentation, refer to the following sections:

*   **[Getting Started](#1.1)**: Prerequisites (Node 20+), installation, and the `1688 login` flow.
*   **[Agent Integration Guide](#1.2)**: Detailed specs for AI agents, including the `AGENTS.md` contract and output shaping.

Sources: [package.json:1-93](), [README.md:1-150](), [CHANGELOG.md:1-160](), [AGENTS.md:1-113]()

---

