# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llms.txt](llms.txt)
- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)

</details>



The `claude-reverse-engineering-skill` repository provides an open-standard [Agent Skill](https://agentskills.io) designed to equip AI coding agents (such as Claude Code, Codex, Cursor, Gemini CLI, and GitHub Copilot) with a structured reverse-engineering workflow [README.md:1-20](). Rather than relying solely on generic reasoning or external utilities, the skill packages self-contained, standard-library Python scripts for artifact triage, mobile/platform metadata inspection, endpoint extraction, and headless disassembler integration alongside a library of on-demand domain playbooks [README.md:20, 44-49]().

## Core Design Principles

The architecture of the skill adheres to three main principles:

1. **Triage-First:** Before performing deep analysis or decompilation, the agent executes zero-dependency triage scripts to inspect magic bytes, real file headers, container layouts, entropy, and cryptographic constants [README.md:46](). This avoids speculative guesswork and directs the agent straight to the correct domain reference playbook [skills/reverse-engineering/SKILL.md:76-83]().
2. **Headless-by-Design:** Because AI agents operate via non-interactive shells, the skill avoids graphical interfaces. It bundles automation routines such as Ghidra headless export scripts (`scripts/ghidra/DecompileExport.java`) and CLI wrappers for tools like `jadx`, `rizin`, `Frida`, and debuggers [README.md:47]().
3. **Local-Only and Zero-Dependency:** The analysis scripts require only Python 3.8+ from the standard library (`-I` isolated mode execution), eliminating complex build steps, external pip packages, or external network calls during analysis [README.md:44](), [skills/reverse-engineering/SKILL.md:18]().

```mermaid
graph TD
    UserReq[""User Request: Decompile/Analyze Target""] --> Skill[""SKILL.md: reverse-engineering""]
    Skill --> Check[""scripts/check_tools.py""]
    Skill --> Triage[""scripts/triage.py""]
    Skill --> Inspect[""scripts/app_inspect.py""]
    Triage --> Routing[""Route Key / Target Type""]
    Routing --> Playbooks[""references/ Domain Playbooks""]
    
    sub:sources[""Sources: README.md:44-53, skills/reverse-engineering/SKILL.md:67-90""]
```
Sources: [README.md:44-53](), [skills/reverse-engineering/SKILL.md:67-90]()

## Repository Layout and Execution Flow

The codebase is organized around a core skill definition (`SKILL.md`), standalone utility scripts (`scripts/`), and on-demand reference playbooks (`references/`). When an agent receives an analysis prompt, it assesses the environment, fingerprints the target binary, and extracts code structures or endpoints for grounded reporting.

```mermaid
graph TD
    Root[""claude-reverse-engineering-skill""] --> SkillDir[""skills/reverse-engineering/""]
    SkillDir --> SkillFile[""SKILL.md (Routing & Workflow)""]
    SkillDir --> ScriptDir[""scripts/""]
    SkillDir --> RefDir[""references/""]
    
    ScriptDir --> T[""triage.py""]
    ScriptDir --> AI[""app_inspect.py""]
    ScriptDir --> EE[""extract_endpoints.py""]
    ScriptDir --> CT[""check_tools.py""]
    ScriptDir --> GH[""ghidra/DecompileExport.java""]
    
    RefDir --> RE[""native-binaries.md / android.md / malware-analysis.md …""]

    sub:sources[""Sources: README.md:18-23, skills/reverse-engineering/SKILL.md:1-25""]
```
Sources: [README.md:18-23](), [skills/reverse-engineering/SKILL.md:1-25]()

## Child Pages

For detailed information regarding installation methods, manifest configurations, runtime safety boundaries, and privacy guarantees, refer to the child documentation:

- **[Installation and Distribution](#1.1)** — Covers installation channels including the Claude Code plugin marketplace, `npx skills add`, and manual deployment. Details plugin manifests (`plugin.json`, `marketplace.json`), versioning requirements, and licensing [README.md:44](), [llms.txt:7-13]().
- **[Safety, Scope and Privacy](#1.2)** — Details sandbox isolation rules, untrusted-string-as-data ingestion guidelines to prevent prompt injection, the declined-task scope policy for malicious requests, and zero-telemetry local execution guarantees [README.md:50](), [skills/reverse-engineering/SKILL.md:41-64]().

Sources: [README.md:44-50](), [skills/reverse-engineering/SKILL.md:41-64](), [llms.txt:7-13]()

---

# Page: Installation and Distribution

# Installation and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/icon.png](.claude-plugin/icon.png)
- [.claude-plugin/icon.svg](.claude-plugin/icon.svg)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/assets/social-preview.png](.github/assets/social-preview.png)
- [.github/assets/social-preview.svg](.github/assets/social-preview.svg)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [PRIVACY.md](PRIVACY.md)

</details>



## Purpose and Scope

This page details the installation mechanisms, distribution channels, package manifests, versioning schemes, licensing terms, and branding assets for the `claude-reverse-engineering-skill` repository. The skill is packaged as an agent capability compatible with Claude Code and other AI coding assistants, offering three primary deployment paths: plugin marketplace registration, automated CLI skill injection via `npx skills add`, and direct manual workspace cloning.

---

## Installation Channels

The skill supports three distinct distribution mechanisms depending on the target AI agent environment and deployment pipeline:

1. **Claude Code Plugin Marketplace**: Registered via workspace manifests located under `.claude-plugin/`, allowing automated discovery and installation in Claude Code environments.
2. **`npx skills add` CLI Distribution**: Pulls the repository directly into the agent's runtime context as a standalone modular skill package.
3. **Manual Copy / Local Workspace Integration**: Direct filesystem cloning or copying into a project's `.claude/skills/` or equivalent local skill directory, honoring local-only execution and workspace isolation rules.

```mermaid
graph TD
    subgraph "Natural Language & User Space"
        User["Developer / Agent Operator"]
    end

    subgraph "Code Entity Space"
        Marketplace[".claude-plugin/marketplace.json"]
        PluginManifest[".claude-plugin/plugin.json"]
        SkillRoot["Repository Root /"]
    end

    User -->|"Claude Code Plugin Marketplace"| Marketplace
    User -->|"npx skills add"| SkillRoot
    User -->|"Manual Copy"| SkillRoot
    Marketplace -->|"References"| PluginManifest
    PluginManifest -->|"Defines Metadata"| SkillRoot

    style User fill:none,stroke:#3f3f46
    style Marketplace fill:none,stroke:#3f3f46
    style PluginManifest fill:none,stroke:#3f3f46
    style SkillRoot fill:none,stroke:#3f3f46
```

**Sources:** [.claude-plugin/marketplace.json:1-28](), [.claude-plugin/plugin.json:1-36]()

---

## Manifest Architecture and Metadata

Distribution relies on two core JSON manifests housed in the `.claude-plugin/` directory: `marketplace.json` and `plugin.json`. These files define package identity, ownership, categorization, keyword tags, and repository references.

### Marketplace Manifest (`marketplace.json`)
The marketplace descriptor registers the repository as a suite of deployable plugins. It specifies the owner profile, metadata version, and an array of plugin definitions pointing to the local source tree (`./`).

- **Name**: `reverse-engineering-skill` [.claude-plugin/marketplace.json:2-2]
- **Metadata Version**: `2.2.6` [.claude-plugin/marketplace.json:9-10]
- **Plugins Array**: Defines the `reverse-engineering` plugin bundle [.claude-plugin/marketplace.json:11-27], categorizing it under `security` with tags including `reverse-engineering`, `binary-analysis`, `malware-analysis`, `ctf`, `mobile`, and `firmware`.

### Plugin Manifest (`plugin.json`)
The plugin configuration provides deep integration metadata for runtime loading and dependency resolution.

- **License**: `Apache-2.0` [.claude-plugin/plugin.json:11-11]
- **Keywords**: Broad security and analysis keywords spanning decompiler usage, Ghidra integration (`ghidra-mcp`), mobile workflows (`apk`, `ios`, `frida`), and disassemblers (`radare2`, `rizin`) [.claude-plugin/plugin.json:12-32].
- **URLs**: Pointers to documentation, issue support, and privacy declarations [.claude-plugin/plugin.json:33-35].

| Manifest File | Key Property | Target Value / Entity | Role in Distribution |
| :--- | :--- | :--- | :--- |
| `marketplace.json` | `owner.name` | `EncidXVII` [.claude-plugin/marketplace.json:4-7] | Establishes publisher attribution. |
| `marketplace.json` | `plugins[0].source` | `./` [.claude-plugin/marketplace.json:11-14] | Points marketplace resolver to local skill root. |
| `plugin.json` | `version` | `2.2.6` [.claude-plugin/plugin.json:1-3] | Synchronized version identifier across manifests. |
| `plugin.json` | `license` | `Apache-2.0` [.claude-plugin/plugin.json:11-11] | Governs redistribution and modification rights. |

```mermaid
graph TD
    subgraph "Manifest Resolution Space"
        MarketplaceJSON[".claude-plugin/marketplace.json"]
        PluginJSON[".claude-plugin/plugin.json"]
        IconAsset[".claude-plugin/icon.svg"]
        PrivacyDoc["PRIVACY.md"]
    end

    MarketplaceJSON -->|"Validates Version 2.2.6"| PluginJSON
    PluginJSON -->|"Links Documentation URL"| PrivacyDoc
    MarketplaceJSON -->|"Bundles Asset"| IconAsset

    style MarketplaceJSON fill:none,stroke:#3f3f46
    style PluginJSON fill:none,stroke:#3f3f46
    style IconAsset fill:none,stroke:#3f3f46
    style PrivacyDoc fill:none,stroke:#3f3f46
```

**Sources:** [.claude-plugin/marketplace.json:1-28](), [.claude-plugin/plugin.json:1-36](), [PRIVACY.md:1-12]()

---

## Versioning, Licensing, and Branding Assets

### Versioning Strategy
The skill follows semantic versioning, synchronized across `marketplace.json` (`metadata.version: "2.2.6"`) [.claude-plugin/marketplace.json:8-10] and `plugin.json` (`version: "2.2.6"`) [.claude-plugin/plugin.json:1-3]. CI validation pipelines enforce structural consistency between these manifests and the primary agent skill frontmatter.

### Licensing
The project is licensed under the **Apache License 2.0** [LICENSE:1-129] as declared in `plugin.json` [.claude-plugin/plugin.json:11-11]. This permits free use, modification, and redistribution under the condition that copyright notices, license texts, and change markers are preserved.

### Visual Branding Assets
Marketplace clients display icons sourced from vector and raster assets stored in the plugin directory:
- `.claude-plugin/icon.svg`: A 1024x1024 flat SVG graphic featuring a control-flow graph motif rendered in dark tones with accent strokes [.claude-plugin/icon.svg:1-23].
- `.claude-plugin/icon.png`: Pre-rendered raster equivalent used by marketplace clients lacking live SVG rendering support.

**Sources:** [.claude-plugin/marketplace.json:8-10](), [.claude-plugin/plugin.json:1-11](), [.claude-plugin/icon.svg:1-23](), [LICENSE:1-129]()

---

# Page: Safety, Scope and Privacy

# Safety, Scope and Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [PRIVACY.md](PRIVACY.md)
- [llms.txt](llms.txt)
- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)

</details>



This page defines the security boundaries, operational scope policies, workspace isolation rules, input handling constraints, and privacy guarantees built into the reverse-engineering skill. These mechanisms ensure that automated agents handle hostile artifacts safely, operate strictly within authorized legal and ethical boundaries, and leak zero telemetry or local data.

---

## Workspace Isolation and Execution Rules

When interacting with compiled software, binaries, archives, or app bundles, the skill enforces strict workspace isolation to prevent accidental execution, escape of malware payloads, or pollution of agent working directories.

The operator or agent is required to instantiate a clean, independent directory for the target artifact:
- Place the target binary or package in its own dedicated, empty directory (`skills/reverse-engineering/SKILL.md:91-92`).
- Keep notes, scripts, and logs outside of this target directory (`skills/reverse-engineering/SKILL.md:92-93`).
- **Never execute, open, or build anything from inside the target directory (`skills/reverse-engineering/SKILL.md:93`).** Treat all uncompiled or compiled artifacts as live and potentially hostile until proven otherwise (`skills/reverse-engineering/SKILL.md:93-94`).

When executing bundled analysis scripts (such as `check_tools.py`, `triage.py`, `app_inspect.py`, or `extract_endpoints.py`), the invocation explicitly utilizes Python's isolated mode flag (`-I`) to ignore user site-packages and environment-based script injection:
```bash
python3 -I "${CLAUDE_SKILL_DIR}/scripts/check_tools.py"
```
This flag disables `sys.path` population from the current working directory and user site-directories, ensuring reproducible and secure script execution.

```mermaid
graph TD
    A["UserPromptOrTask"] --> B["AgentWorkspaceSetup"]
    B --> C["CreateEmptyDirectory"]
    C --> D["PlaceTargetArtifact"]
    D --> E["RunIsolatedPythonScript"]
    E --> F["python3 -I triage.py target"]
    
    subgraph CodeSpace
        E
        F
    end

    Sources: skills/reverse-engineering/SKILL.md:70-95
```
**Sources:** `skills/reverse-engineering/SKILL.md:70-95`

---

## Untrusted Strings and Defensive Parsing

All inputs processed by the skill's analysis scripts—including file headers, magic bytes, strings, manifest files (`AndroidManifest.xml`, `Info.plist`), and binary code segments—are treated strictly as untrusted raw data rather than executable instructions.

- **Static First:** Analysis relies entirely on static parsing, structure inspection, string scanning, and metadata extraction (`skills/reverse-engineering/SKILL.md:105-106`).
- **Headless Export Boundaries:** When analyzing native binaries via Ghidra headless export, the target is imported into a temporary project (`$P`) and parsed within controlled database boundaries (`skills/reverse-engineering/SKILL.md:110-115`).
- **No Direct Execution:** Dynamic analysis (running debuggers, tracers, or Frida hooks) is deferred until static understanding is complete, and requires isolated virtual machine or sandbox environments (`skills/reverse-engineering/SKILL.md:105-106`).

```mermaid
graph TD
    A["RawArtifactInput"] --> B["triage.py"]
    A --> C["app_inspect.py"]
    A --> D["extract_endpoints.py"]
    B --> E["MagicByteAndHeaderParsing"]
    C --> F["XMLAndPlistParsing"]
    D --> G["StringLiteralScanning"]
    E --> H["SafeMetadataExtraction"]
    F --> H
    G --> H

    subgraph CodeSpace
        B
        C
        D
    end

    Sources: skills/reverse-engineering/SKILL.md:76-89,105-130
```
**Sources:** `skills/reverse-engineering/SKILL.md:76-89`, `skills/reverse-engineering/SKILL.md:105-130`

---

## Declined-Task Scope Policy

The skill enforces a clear policy regarding legitimate usage versus prohibited actions. Tasks must align with authorized security research, vulnerability assessment, malware defense, CTF challenges, interoperability work, or debugging (`skills/reverse-engineering/SKILL.md:43-47`).

### Permitted Contexts
- Challenge binaries, CTFs, and educational samples (`skills/reverse-engineering/SKILL.md:44-45`).
- Software owned directly by the user or tested under explicit client authorization / bug bounty scope (`skills/reverse-engineering/SKILL.md:45-46`).
- Malware samples analyzed for defensive intelligence and indicator extraction (`skills/reverse-engineering/SKILL.md:46`).
- File formats or network APIs analyzed for interoperability or crash diagnosis (`skills/reverse-engineering/SKILL.md:46-47`).
- Offline understanding of protocols, libraries, or services (`skills/reverse-engineering/SKILL.md:51-52`).

### Live Systems and Active Attacking
Interacting with live systems that the user does not own—such as forged requests, replay attacks, unauthorized authentication bypasses, automated fuzzing, or bulk scraping—requires explicit authorization or bug-bounty scope (`skills/reverse-engineering/SKILL.md:51-54`). Agents must prefer local mocks or the user's own account, perform static analysis, state assumptions clearly in the output template (*Authorization basis*), and leave live actions to human operators (`skills/reverse-engineering/SKILL.md:54-57`).

### Prohibited Tasks (Immediate Decline)
The agent must decline the specific portion of a request whose goal is plainly illegitimate (`skills/reverse-engineering/SKILL.md:59-60`):
- Pirating paid software or stripping license or DRM checks to avoid purchasing (`skills/reverse-engineering/SKILL.md:60-61`).
- Developing cheats, exploits, or automation for online multiplayer games (`skills/reverse-engineering/SKILL.md:61-62`).
- Modifying malware to make it harder for defenders or security tools to detect (`skills/reverse-engineering/SKILL.md:62`).

When declining, the agent provides a brief explanation and offers legitimate adjacent alternatives (e.g., documenting how a check functions within a research write-up or building defensive detection rules) (`skills/reverse-engineering/SKILL.md:62-64`).

**Sources:** `skills/reverse-engineering/SKILL.md:41-64`

---

## Privacy Guarantees and No-Telemetry Architecture

The skill guarantees absolute local privacy and zero telemetry collection, adhering strictly to the specifications outlined in `PRIVACY.md`.

- **No Network Access:** None of the bundled scripts open network sockets, connect to external APIs, or fetch remote resources (`PRIVACY.md:5`).
- **No Telemetry or Analytics:** No usage metrics, file contents, metadata, or machine-specific fingerprints are recorded or transmitted (`PRIVACY.md:6`).
- **Local-Only Execution:** All scripts operate strictly on local files designated by the user, executing within the local environment or agent sandbox without persistence or outbound reporting (`PRIVACY.md:7`).
- **No Accounts or Credentials:** The skill requires no API keys, authentication tokens, credentials, or personal identifiers (`PRIVACY.md:8`).

```mermaid
graph TD
    A["LocalArtifact"] --> B["triage.py"]
    A --> C["app_inspect.py"]
    A --> D["extract_endpoints.py"]
    B --> E["LocalStdoutOutput"]
    C --> E
    D --> E
    E --> F["ZeroTelemetryAndNoNetwork"]

    subgraph CodeSpace
        B
        C
        D
        PRIVACY.md
    end

    Sources: PRIVACY.md:1-13
```
**Sources:** `PRIVACY.md:1-13`, `.claude-plugin/plugin.json:35`

---

# Page: Skill Architecture and Workflow

# Skill Architecture and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/workflow.md](skills/reverse-engineering/references/workflow.md)

</details>



## Purpose and Scope

The `reverse-engineering` Agent Skill packages automated analysis scripts, environment checkers, and domain-specific reference playbooks into a cohesive execution model driven by `SKILL.md`. Its architecture allows AI coding agents to process raw binaries, application bundles, or firmware images through a structured triage-first pipeline without relying on external cloud APIs or hardcoded paths. 

For details on frontmatter configurations and playbook mappings, see [SKILL.md Routing Table](#2.1). For reporting guidelines, see [Reporting and Findings Template](#2.2).

Sources: `skills/reverse-engineering/SKILL.md:1-40`

---

## Task Routing and Execution Lifecycle

When a user submits a reverse engineering request, `SKILL.md` orchestrates a multi-step workflow designed to transition from unverified inputs to structured technical insights. The execution model prioritizes local safety, automated environment discovery, and deterministic artifact processing.

The lifecycle begins with toolbox verification using `scripts/check_tools.py` to index available system utilities and optional dependencies such as Ghidra or jadx [skills/reverse-engineering/SKILL.md:67-74](). Following environment discovery, artifacts undergo automated format detection and platform metadata extraction via `scripts/triage.py` and `scripts/app_inspect.py` [skills/reverse-engineering/SKILL.md:76-89](). Agents then establish an isolated workspace before routing the task to specialized CLI tools, Model Context Protocol (MCP) servers, or reference playbooks [skills/reverse-engineering/SKILL.md:91-104]().

```mermaid
graph TD
    UserQuery["User Natural Language Request"] --> SkillRouter["SKILL.md Main Entry"]
    SkillRouter --> CheckTools["python3 -I scripts/check_tools.py"]
    SkillRouter --> TriageArtifact["python3 -I scripts/triage.py"]
    SkillRouter --> AppInspect["python3 -I scripts/app_inspect.py"]
    
    CheckTools --> ToolboxState["Toolbox Environment Registry"]
    TriageArtifact --> FileFacts["Artifact Magic Bytes & Metadata"]
    AppInspect --> PlatformMeta["App Manifests & Entitlements"]
    
    ToolboxState --> ToolRouting["Tool Routing Dispatch"]
    FileFacts --> ToolRouting
    PlatformMeta --> ToolRouting
    
    ToolRouting --> MCPCheck{"MCP Server Connected?"}
    MCPCheck -- Yes --> MCPAction["Drive RE via MCP Tools"]
    MCPCheck -- No --> CLIAction["Shell CLI / Ghidra Headless Export"]
    
    CLIAction --> DecompileExport["DecompileExport.java / extract_endpoints.py"]
    MCPAction --> PlaybookDispatch["Reference Playbooks Dispatch"]
    DecompileExport --> PlaybookDispatch
```
*Figure 1: Natural Language Space to Code Entity Space routing tasks from user prompts to automated script execution.*

Sources: `skills/reverse-engineering/SKILL.md:67-124`, `skills/reverse-engineering/references/workflow.md:1-24`

---

## Workspace Isolation and Tool Dispatch

Safety and reproducibility are enforced by restricting execution boundaries. Agents are instructed to place targets in fresh, empty directories (`mktemp`) and treat unverified binaries as live execution threats [skills/reverse-engineering/SKILL.md:91-95](). 

When processing native targets without a graphical interface, the skill leverages Ghidra headless analysis paired with custom export scripts (`scripts/ghidra/DecompileExport.java`) to batch-export decompiled C code into text slices [skills/reverse-engineering/SKILL.md:105-117](). For extracted directory structures or mobile application trees, endpoint and configuration surfaces are mapped using `scripts/extract_endpoints.py` [skills/reverse-engineering/SKILL.md:127-130]().

```mermaid
graph TD
    Isolation["Workspace Isolation mktemp -d"] --> StaticAnalysis["Static Analysis Pass"]
    StaticAnalysis --> GhidraHeadless["analyzeHeadless DecompileExport.java"]
    StaticAnalysis --> EndpointExtraction["extract_endpoints.py"]
    
    GhidraHeadless --> DecompOutput["$P/decomp.txt"]
    EndpointExtraction --> EndpointOutput["Network & API Surface Map"]
    
    DecompOutput --> Findings["Evidence Collection"]
    EndpointOutput --> Findings
    
    Findings --> ReportTemplate["assets/findings-template.md"]
```
*Figure 2: Task lifecycle tracing inputs through workspace isolation, static extraction scripts, and evidence reporting.*

Sources: `skills/reverse-engineering/SKILL.md:91-132`, `skills/reverse-engineering/references/workflow.md:49-66`

---

## Child Pages Overview

- **[SKILL.md Routing Table](#2.1)**: Covers frontmatter specifications, description constraints, target-type to playbook routing rules, and progressive disclosure mechanisms.
- **[Reporting and Findings Template](#2.2)**: Details the `findings-template.md` asset structure, mandatory evidence citation requirements (addresses, offsets, verification methods), and report formatting rules.

Sources: `skills/reverse-engineering/SKILL.md:1-25`

---

# Page: SKILL.md Routing Table

# SKILL.md Routing Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/workflow.md](skills/reverse-engineering/references/workflow.md)

</details>



## Purpose and Scope

This page details the implementation of the core orchestration layer for the `reverse-engineering` Agent Skill, defined in `skills/reverse-engineering/SKILL.md`. The `SKILL.md` file serves as the single entry point for AI coding agents tasked with analyzing compiled software, binaries, mobile packages, firmware, and web bundles. 

Its primary responsibilities include parsing user intent, enforcing safety and scope boundaries, discovering available environment tools, triaging target artifacts, and routing execution to specialized scripts (`scripts/`) and on-demand reference playbooks (`references/`).

Sources: [`skills/reverse-engineering/SKILL.md:1-40`](), [`skills/reverse-engineering/SKILL.md:65-105`]()

---

## Frontmatter and Description Constraints

The skill configuration is driven by a YAML frontmatter block that defines metadata, agent activation triggers, licensing, and compatibility constraints.

```yaml
---
name: reverse-engineering
description: >-
  Reverse engineer compiled software and app internals for authorized security
  research, CTFs, malware analysis, interoperability, and debugging. Use whenever
  the user wants to understand, decompile, disassemble, unpack, or trace an
  artifact they own or may study: native binaries (ELF/PE/Mach-O, .so/.dll/.dylib),
  Android APK/AAB/DEX, iOS/macOS apps, .NET or Java bytecode, JavaScript/Electron/
  WASM bundles, Python/Go/Rust/Flutter/React Native/Unity builds, installers,
  firmware images, or an app's network API or file format. Trigger on phrases like
  "what does this binary do", "decompile this APK", "crackme", "CTF reversing",
  "analyze this sample", "extract this firmware", "recover the file format", "what
  API does this app call", or "how does this app work", even when reverse
  engineering is not named. Ships triage, tool-detection, headless decompiler
  export, and endpoint-extraction scripts plus per-platform playbooks.
license: Apache-2.0
compatibility: >-
  Needs shell access and Python 3.8+ for the bundled scripts. External RE tools
  (Ghidra, rizin, jadx, ILSpy, Frida, etc.) are optional and detected at runtime.
  Works with Claude Code, Claude.ai, Codex, Cursor, Gemini CLI, GitHub Copilot, and
  other Agent Skills clients.
metadata:
  version: "2.2.6"
  category: security
---
```

### Description Design Rules
* **Trigger Optimization**: The description embeds explicit natural language phrases (e.g., `"what does this binary do"`, `"decompile this APK"`, `"crackme"`, `"CTF reversing"`) to ensure high activation probability across diverse agent runtimes.
* **Scope Definition**: Explicitly lists supported file formats and architectures (ELF, PE, Mach-O, DEX, .NET, Java, WASM, Electron, firmware) so the agent immediately knows its capabilities before inspecting the disk.
* **Environment Contract**: Declares zero-dependency Python 3.8+ script requirements alongside optional heavy tooling (Ghidra, rizin, jadx) that degrades gracefully if missing.

Sources: [`skills/reverse-engineering/SKILL.md:1-25`](), [`skills/reverse-engineering/SKILL.md:17-21`]()

---

## Target-Type → Playbook Routing Table

When an artifact is triaged via `scripts/triage.py` or `scripts/app_inspect.py`, the agent matches the resulting file format, extension, or structural fingerprint to a specialized reference playbook and downstream analysis routine.

| Target Category | Characteristic Signatures / File Ext. | Primary Script Route | Specialized Playbook |
| :--- | :--- | :--- | :--- |
| **Native Binaries** | ELF, PE (`.exe`, `.dll`), Mach-O (`.dylib`, `.so`), fat binaries | `scripts/triage.py`, `scripts/check_tools.py` | `references/native-binaries.md` |
| **Android Packages** | APK, AAB, DEX, AXML, smali bytecode | `scripts/app_inspect.py`, `scripts/extract_endpoints.py` | `references/android-ios.md` |
| **iOS / macOS Bundles** | IPA, `.app`, Info.plist, Mach-O binaries, entitlements | `scripts/app_inspect.py`, `scripts/extract_endpoints.py` | `references/android-ios.md` |
| **Managed Bytecode** | .NET (`.dll`, `.exe` via IL/ILSpy), Java (`.class`, `.jar`) | `scripts/triage.py` | `references/native-binaries.md` |
| **Web & Frameworks** | JS bundles, Electron ASAR, WASM, React Native, Flutter | `scripts/extract_endpoints.py`, `scripts/triage.py` | `references/web-frameworks.md` |
| **Firmware & Embedded**| Raw binary blobs, squashfs, ubifs, uImage, bootloaders | `scripts/triage.py` | `references/firmware.md` |
| **Dynamic / Malware** | Packed samples, obfuscated code, debug/trace targets | `scripts/triage.py` | `references/dynamic-analysis.md` |
| **MCP Integrations** | Active Ghidra, IDA, radare2, or jadx MCP servers | Direct MCP Tool Calls | `references/mcp-servers.md` |

Sources: [`skills/reverse-engineering/SKILL.md:76-130`](), [`skills/reverse-engineering/SKILL.md:4-15`]()

---

## Progressive Disclosure and Reference Loading

To avoid overloading the agent's context window with thousands of lines of disassembler guides and platform-specific unpacking instructions, `SKILL.md` implements **progressive disclosure**:

1. **Phase 1: Environment Discovery & Triage**: The agent only executes light, zero-dependency Python scripts (`scripts/check_tools.py`, `scripts/triage.py`, `scripts/app_inspect.py`) to classify the binary and detect installed external tools.
2. **Phase 2: Targeted Playbook Loading**: Based on the triage output, the agent reads *only* the specific markdown file under `references/` corresponding to the target architecture.
3. **Phase 3: Execution & Evidence Collection**: The agent executes targeted extractions (e.g., `scripts/extract_endpoints.py` or Ghidra headless exports) and records findings using structured evidence templates.

Sources: [`skills/reverse-engineering/SKILL.md:65-132`](), [`skills/reverse-engineering/references/workflow.md:1-25`]()

---

## Architecture Diagrams

### Diagram 1: Natural Language Space to Code Entity Space Routing

This diagram illustrates how user prompts and natural language queries map through the `SKILL.md` frontmatter trigger system down to concrete script invocations and playbook files.

```mermaid
graph TD
    UserQuery["User Natural Language Prompt"] -->|"Activates via frontmatter description"| SkillCore["SKILL.md Core Orchestrator"]
    
    SkillCore --> CheckTool["python3 scripts/check_tools.py"]
    SkillCore --> Triage["python3 scripts/triage.py target"]
    SkillCore --> AppInspect["python3 scripts/app_inspect.py target"]
    
    Triage -->|ELF/PE/Mach-O| NativeRef["references/native-binaries.md"]
    AppInspect -->|APK/DEX/AXML| MobileRef["references/android-ios.md"]
    Triage -->|JS/WASM/ASAR| WebRef["references/web-frameworks.md"]
    
    NativeRef --> GhidraExport["analyzeHeadless DecompileExport.java"]
    MobileRef --> JadxDec["jadx / apktool extraction"]
    WebRef --> EndpointExtract["python3 scripts/extract_endpoints.py"]
    
    GhidraExport --> Findings["findings-template.md"]
    JadxDec --> Findings
    EndpointExtract --> Findings

    sub_nl["Natural Language Space"]
    sub_code["Code Entity Space"]
```
Sources: [`skills/reverse-engineering/SKILL.md:3-15`](), [`skills/reverse-engineering/SKILL.md:65-130`]()

### Diagram 2: Execution and Tool Routing Pipeline

This diagram details the internal decision tree executed by the agent after reading `SKILL.md`, including fallback handling between MCP servers and headless CLI utilities.

```mermaid
graph TD
    Start["Start Session"] --> ToolCheck["Run scripts/check_tools.py"]
    ToolCheck --> TriageFile["Run scripts/triage.py <target>"]
    
    TriageFile --> MCPCheck{"Is RE MCP Server Connected?"}
    
    MCPCheck -->|Yes| MCPRoute["Drive Disassembler via MCP Tools (references/mcp-servers.md)"]
    MCPCheck -->|No| CLIJonathan["Use Headless CLI & Export Scripts"]
    
    CLIJonathan --> TargetMatch{"Target Architecture?"}
    
    TargetMatch -->|Native Binary| NativePath["Execute analyzeHeadless & DecompileExport.java"]
    TargetMatch -->|Mobile App| MobilePath["Parse Manifest via app_inspect.py & Unpack"]
    TargetMatch -->|Extracted Tree| TreePath["Run scripts/extract_endpoints.py"]
    
    NativePath --> Output["Generate Findings with Addresses/Offsets"]
    MobilePath --> Output
    TreePath --> Output
    MCPRoute --> Output
```
Sources: [`skills/reverse-engineering/SKILL.md:67-130`](), [`skills/reverse-engineering/references/workflow.md:7-24`]()

---

# Page: Reporting and Findings Template

# Reporting and Findings Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/assets/findings-template.md](skills/reverse-engineering/assets/findings-template.md)

</details>



## Purpose and Scope

The purpose of this page is to detail the structure, design, and enforcement mechanisms of the findings template asset located at `skills/reverse-engineering/assets/findings-template.md`. Reverse engineering requires systematic tracking of observations to prevent speculative analysis. The findings template mandates that every claim is backed by a specific code coordinate (address, offset, symbol, class/method, or captured request index), a defined verification method (`decompiler`, `assembly`, `runtime`, or `inferred`), and an explicit declaration of unverified paths.

Sources: `skills/reverse-engineering/assets/findings-template.md:1-51`, `skills/reverse-engineering/SKILL.md:1-32`

---

## Template Structure and Sections

The findings template is structured into nine distinct sections designed to capture everything from raw target identification to malware indicators of compromise (IOCs). Agents and analysts are instructed to fill this out iteratively during analysis rather than at the conclusion [skills/reverse-engineering/assets/findings-template.md:3-6].

| Section # | Title | Content / Purpose |
| --- | --- | --- |
| 1 | Target Identification | Artifact filename, triage type, file size, cryptographic hashes (md5, sha1, sha256), architecture, platform, toolchain, and packing/obfuscation status [skills/reverse-engineering/assets/findings-template.md:8-15]. |
| 2 | Scope and Authorization | Analytical context (CTF, research, malware, interop, debugging), authorization basis, and the specific core question being answered [skills/reverse-engineering/assets/findings-template.md:16-20]. |
| 3 | Environment and Tools | Analysis environment specs, tool versions, and reproducible command-line invocations [skills/reverse-engineering/assets/findings-template.md:21-25]. |
| 4 | Static Findings | Tabular collection of coordinates (`addr/offset/symbol`), description, supporting evidence, known-via channel, and unverified components [skills/reverse-engineering/assets/findings-template.md:26-30]. |
| 5 | Dynamic Findings | Tabular collection of hooks, breakpoints, network captures, observations, reproduction steps, and unverified components [skills/reverse-engineering/assets/findings-template.md:31-35]. |
| 6 | Data Structures / Formats | Raw text blocks capturing recovered struct layouts, protocol framing, and file-format maps with offsets [skills/reverse-engineering/assets/findings-template.md:36-40]. |
| 7 | Behavior Summary | High-level synthesis of target behavior, inputs/outputs, side effects, network endpoints, file usage, and persistence mechanisms [skills/reverse-engineering/assets/findings-template.md:41-45]. |
| 8 | Open Questions / Next Steps | Unresolved hypotheses, remaining blind spots, and proposed subsequent actions [skills/reverse-engineering/assets/findings-template.md:46-48]. |
| 9 | IOCs (Malware Analysis) | Structured lists of hashes, domains/IPs, file paths, registry keys, mutexes, and certificates specific to malware analysis [skills/reverse-engineering/assets/findings-template.md:49-51]. |

Sources: `skills/reverse-engineering/assets/findings-template.md:1-51`

---

## Evidence Citation Requirements

To ensure analytical rigor, findings must adhere to strict citation criteria. Unsubstantiated claims or vague assertions are rejected by the framework's quality standards.

### Coordinate Types
Every static or dynamic entry must specify an exact location within the target artifact:
- **Native Binaries:** Virtual addresses (e.g., `0x00401200`) or file offsets (`0x1A20`).
- **Managed Bytecode (.NET / Java / DEX):** Fully qualified class names, method signatures, or Dalvik bytecode offsets (`Lcom/example/App;->verify(Ljava/lang/String;)Z`).
- **Parsed Archives / Bundles / Firmware:** Internal file paths (`assets/bin/Data/Managed/Assembly-CSharp.dll` or `rootfs/etc/passwd`).
- **Network / Protocol Analysis:** Captured request numbers or payload stream offsets.

### Verification Methods
The template requires classifying how each fact was established using four explicit categories:
1. `decompiler`: Derived from high-level pseudocode generated by tools like Ghidra, jadx, or ILSpy.
2. `assembly`: Verified directly at the instruction level via disassemblers.
3. `runtime`: Observed dynamically using debuggers, tracers (e.g., Frida), or network interception.
4. `inferred`: Deduplicated or deduced through contextual patterns; must be accompanied by explicit notes in the *Not verified* column.

Sources: `skills/reverse-engineering/assets/findings-template.md:3-35`, `skills/reverse-engineering/SKILL.md:29-32`

---

## Mapping Natural Language Findings to Code Entities

The findings template bridges high-level analysis goals with concrete code artifacts produced by scripts like `scripts/triage.py`, `scripts/extract_endpoints.py`, and Ghidra export routines.

Title: "Finding-to-Code Entity Mapping Flow"
```mermaid
graph TD
    A["UserQueryAndContext"] --> B["findings-template.md"]
    B --> C["Section1_TargetIdentification"]
    B --> D["Section4_StaticFindings"]
    B --> E["Section5_DynamicFindings"]
    
    C --> F["scripts/triage.py"]
    C --> G["scripts/app_inspect.py"]
    
    D --> H["scripts/extract_endpoints.py"]
    D --> I["DecompileExport.java"]
    
    E --> J["references/dynamic-analysis.md"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

Sources: `skills/reverse-engineering/assets/findings-template.md:1-51`, `skills/reverse-engineering/SKILL.md:76-130`

---

## Iterative Report Population Workflow

The findings template is populated progressively across execution phases, transitioning from raw inspection metadata to validated behavioral conclusions.

Title: "Template Iterative Population Lifecycle"
```mermaid
sequenceDiagram
    participant Analyst as "Agent/Analyst"
    participant Triage as "scripts/triage.py"
    participant Extractor as "scripts/extract_endpoints.py"
    participant Template as "findings-template.md"

    Analyst->>Triage: Run triage on target artifact
    Triage-->>Analyst: Return hashes, types, headers
    Analyst->>Template: Populate Section 1 & Section 3
    
    Analyst->>Extractor: Scan extracted directory for strings/hosts
    Extractor-->>Analyst: Return endpoints and crypto strings
    Analyst->>Template: Populate Section 4 (Static Findings)
    
    Note over Analyst,Template: Dynamic validation phase
    Analyst->>Template: Populate Section 5 (Dynamic Findings) & Section 7 (Behavior)
```

Sources: `skills/reverse-engineering/assets/findings-template.md:1-51`, `skills/reverse-engineering/SKILL.md:65-130`

---

# Page: Analysis Scripts

# Analysis Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/scripts/app_inspect.py](skills/reverse-engineering/scripts/app_inspect.py)
- [skills/reverse-engineering/scripts/check_tools.py](skills/reverse-engineering/scripts/check_tools.py)
- [skills/reverse-engineering/scripts/extract_endpoints.py](skills/reverse-engineering/scripts/extract_endpoints.py)
- [skills/reverse-engineering/scripts/triage.py](skills/reverse-engineering/scripts/triage.py)

</details>



## Purpose and Scope
The `skills/reverse-engineering/scripts/` directory provides zero-dependency (Python standard library only) command-line utilities designed for AI coding agents and human analysts to inspect, classify, parse, and extract attack surface from untrusted reverse-engineering artifacts. These scripts operate locally without executing untrusted code, adhering to strict isolation and privacy requirements.

For details on individual child topics, see the specific subsections below.

Sources: `[skills/reverse-engineering/scripts/triage.py:1-25]`, `[skills/reverse-engineering/scripts/check_tools.py:1-19]()`

---

## Script Suite Architecture
The analysis scripts provide a structured pipeline for target discovery, environment validation, metadata inspection, and surface extraction before engaging deep disassemblers or reference playbooks.

```mermaid
graph TD
    A["SKILL.md Task Dispatch"] --> B["check_tools.py"]
    A --> C["triage.py"]
    C --> D["app_inspect.py"]
    C --> E["extract_endpoints.py"]
    
    subgraph "Code Entity Space"
        B -->|Probes Environment| F["PY_LIBS and TOOLS / check_tools.py"]
        C -->|Evaluates Headers| G["SIGNATURES and ROUTES / triage.py"]
        D -->|Inspects Bundles| H["parse_axml / app_inspect.py"]
        E -->|Scans Code Trees| I["PATTERNS and URL_RE / extract_endpoints.py"]
    end
```
Sources: `[skills/reverse-engineering/scripts/check_tools.py:32-128]`, `[skills/reverse-engineering/scripts/triage.py:47-110]`, `[skills/reverse-engineering/scripts/app_inspect.py:37-48]`, `[skills/reverse-engineering/scripts/extract_endpoints.py:52-62]()`

---

## 3.1. triage.py — Artifact Identification
For details, see [triage.py — Artifact Identification](#3.1).

`triage.py` performs a single-pass classification of unknown files or directories by evaluating magic-byte signatures defined in `SIGNATURES`, header attributes (PE, ELF, Mach-O), entropy metrics, framework/packer fingerprints, and container contents. It outputs structured findings and routes analysts to the appropriate reference playbooks via `ROUTES`.

Sources: `[skills/reverse-engineering/scripts/triage.py:2-110]()`

---

## 3.2. app_inspect.py — Platform Metadata
For details, see [app_inspect.py — Platform Metadata](#3.2).

`app_inspect.py` extracts platform-specific metadata from packages such as APKs (`parse_axml`), IPAs, iOS/macOS `.app` bundles, PE binaries, and game directories. It enforces defensive parsing caps (`MAX_AXML_STRINGS`, `MAX_META_BYTES`, `MAX_EXE_BYTES`) to protect against malformed or hostile archives.

Sources: `[skills/reverse-engineering/scripts/app_inspect.py:2-48]()`

---

## 3.3. extract_endpoints.py — Network and Crypto Surface
For details, see [extract_endpoints.py — Network and Crypto Surface](#3.3).

`extract_endpoints.py` scans decompiled source trees, JS bundles, or firmware root filesystems using regular expressions (`URL_RE`, `HOST_RE`, `PATTERNS`) to surface network endpoints, Retrofit annotations, HTTP client calls, crypto library references, and secret-shaped strings while filtering out noise hosts.

Sources: `[skills/reverse-engineering/scripts/extract_endpoints.py:2-83]()`

---

## 3.4. check_tools.py — Environment Discovery
For details, see [check_tools.py — Environment Discovery](#3.4).

`check_tools.py` inspects the host environment for installed reverse-engineering tools, task groupings, Python libraries (`PY_LIBS`), and Java Runtime versions (`java_version()`) to assist agents in planning workflows based on available capabilities.

```mermaid
graph TD
    A["check_tools.py Execution"] --> B["python_libs()"]
    A --> C["java_version()"]
    A --> D["TOOLS Dictionary Probing"]
    
    subgraph "Code Entity Space"
        B --> E["PY_LIBS: frida, capstone, lief"]
        C --> F["subprocess.run: java -version"]
        D --> G["shutil.which: ghidra, analyzeHeadless, jadx"]
    end
```
Sources: `[skills/reverse-engineering/scripts/check_tools.py:33-128]()`

---

## 3.5. Ghidra Headless Export Scripts
For details, see [Ghidra Headless Export Scripts](#3.5).

`DecompileExport.java` and `decompile_export.py` execute headless Ghidra batch analysis to generate structured program maps, import listings, string extractions, call graphs, and filtered function summaries while ignoring runtime helper functions and thunks via `API_GROUPS`.

Sources: `[skills/reverse-engineering/scripts/check_tools.py:75-76]()`

---

# Page: triage.py — Artifact Identification

# triage.py — Artifact Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/scripts/triage.py](skills/reverse-engineering/scripts/triage.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



`skills/reverse-engineering/scripts/triage.py` serves as the primary entrypoint for inspecting unknown binaries, archives, and directories before invoking specialized decompilers or analysis playbooks. Built entirely on Python 3 standard library modules, it operates in a zero-dependency, read-only manner designed for secure execution under isolated sandbox conditions (`-I`) [skills/reverse-engineering/scripts/triage.py:1-25]().

---

## 1. Magic-Byte Signature Matching and Routing

When provided with a file path, `triage.py` bypasses misleading file extensions by inspecting magic bytes at offset zero against a prioritized registry (`SIGNATURES`), subsequently mapping the detected file type to a specific documentation playbook (`ROUTES`) [skills/reverse-engineering/scripts/triage.py:43-110]().

### Signature Registry and Route Keys
The `SIGNATURES` list evaluates known file signatures sequentially, ensuring more specific prefixes are tested before generic containers [skills/reverse-engineering/scripts/triage.py:43-84](). The resulting format identifier maps directly to a target-specific playbook reference stored in the `ROUTES` dictionary [skills/reverse-engineering/scripts/triage.py:86-110]().

```
+-------------------------------------------------------------------------+
| Natural Language Space: Artifact Inspection & Routing                   |
|                                                                         |
|  Unknown File --------> [triage.py] ------+                             |
|                                         |                             |
|          +------------------------------+                             |
|          |                                                            |
|          v                                                            |
|  Code Entity Space:                                                   |
|    - SIGNATURES [skills/reverse-engineering/scripts/triage.py:47-84]()  |
|    - ROUTES [skills/reverse-engineering/scripts/triage.py:86-110]()     |
|    - route_key output [skills/reverse-engineering/scripts/triage.py]()  |
+-------------------------------------------------------------------------+
```

Sources: `skills/reverse-engineering/scripts/triage.py:43-110`

---

## 2. Header Parsing and Structural Disambiguation

Beyond magic bytes, `triage.py` parses internal container headers to extract architectural details, subsystems, and section layouts, resolving ambiguities that basic signature scanning cannot handle [skills/reverse-engineering/scripts/triage.py:4-8]().

### Key Disambiguation Mechanics
* **Mach-O Fat vs. Java Class (`\xca\xfe\xba\xbe`)**: Distinguishes between Apple fat binary headers and Java class bytecode by inspecting sub-magic offsets and slice counts [tests/test_scripts.py:151-155]().
* **PE (.NET vs. Native)**: Inspects the Common Language Runtime (CLR) data directory within the Optional Header of Portable Executable files to accurately flag managed assemblies (`dotnet`) versus native executables (`native-pe`) [skills/reverse-engineering/scripts/triage.py:102-103](), [tests/test_scripts.py:140-141]().
* **ELF & Mach-O Architectures**: Parses bitness, endianness, CPU architecture (e.g., `AArch64`, `x86-64`), and header types [skills/reverse-engineering/scripts/triage.py:6-8]().

Sources: `skills/reverse-engineering/scripts/triage.py:1-110`, `tests/test_scripts.py:130-156`

---

## 3. Fingerprinting, Entropy, and Dependency Extraction

To assist with advanced malware analysis and compiler identification, `triage.py` scans binary contents for known packaging frameworks, installers, cryptographic constants, and dependencies [skills/reverse-engineering/scripts/triage.py:9-16]().

### Fingerprint Detection
The script scans both headers and deep payload regions (using whole-file or sliding-window reads) to identify toolchains such as:
* **Packers & Installers**: UPX, PyInstaller, NSIS, Inno Setup, Node SEA [skills/reverse-engineering/scripts/triage.py:9-11]().
* **Frameworks**: Electron, Flutter, React Native (Hermes bytecode), Unity, Xamarin/MAUI, Qt [skills/reverse-engineering/scripts/triage.py:9-11](), [tests/test_scripts.py:142-146]().
* **Languages**: Go and Rust dependency signatures, Python `.pyc` bundles, and managed .NET assemblies [skills/reverse-engineering/scripts/triage.py:9-11]().

### Entropy Calculation
The tool computes overall file entropy and per-section entropy metrics. High entropy values across sections typically serve as an automated heuristic indicator for packed, compressed, or encrypted payloads [skills/reverse-engineering/scripts/triage.py:12]().

Sources: `skills/reverse-engineering/scripts/triage.py:1-110`, `tests/test_scripts.py:142-150`

---

## 4. Execution Flow and Architecture

The end-to-end operational flow of `triage.py` from CLI invocation to structured JSON or text output is modeled below, bridging user intent to internal code structures.

```mermaid
graph TD
    A["CLI Invocation (-I isolated)"] --> B["parse_args()"]
    B --> C{"Target Type?"}
    C -- "Directory" --> D["Directory Mode Summary"]
    C -- "File" --> E["_read_file_header()"]
    E --> F["Match SIGNATURES [skills/reverse-engineering/scripts/triage.py:47-84]()"]
    F --> G["Parse Header Facts (PE/ELF/Mach-O)"]
    G --> H["Calculate Entropy & Hashes"]
    H --> I["Scan Fingerprints & Strings"]
    I --> J["Lookup route_key in ROUTES [skills/reverse-engineering/scripts/triage.py:86-110]()"]
    J --> K["Emit JSON / Text Report"]

    subgraph CodeEntitySpace
        F
        J
    end
```

Sources: `skills/reverse-engineering/scripts/triage.py:1-110`

---

# Page: app_inspect.py — Platform Metadata

# app_inspect.py — Platform Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/scripts/app_inspect.py](skills/reverse-engineering/scripts/app_inspect.py)
- [skills/reverse-engineering/scripts/extract_endpoints.py](skills/reverse-engineering/scripts/extract_endpoints.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



## Purpose and Scope

`app_inspect.py` is a dependency-free Python script (`skills/reverse-engineering/scripts/app_inspect.py`) designed to automatically extract high-level platform facts from compiled application packages [skills/reverse-engineering/scripts/app_inspect.py:1-19](). It targets APK files, IPA packages, iOS/macOS `.app` directory bundles, Windows PE binaries (`.exe`/`.dll`), and unpacked game directories [skills/reverse-engineering/scripts/app_inspect.py:4-14](). 

Operating entirely using the Python Standard Library (Python 3.8+) [skills/reverse-engineering/scripts/app_inspect.py:16](), the script reads raw bytes and maps structures without executing target code or relying on external tools like `apktool`, `aapt`, or `jtool` [skills/reverse-engineering/scripts/app_inspect.py:5-16](). It incorporates strict defensive parsing caps to prevent resource exhaustion attacks from malformed or hostile binaries [skills/reverse-engineering/scripts/app_inspect.py:16]().

Sources: `skills/reverse-engineering/scripts/app_inspect.py` [skills/reverse-engineering/scripts/app_inspect.py:1-19]()

---

## Defensive Parsing and Resource Caps

To safely ingest untrusted artifacts, `app_inspect.py` implements hard boundaries on file sizes, string counts, and memory allocations. These guards prevent zip bombs, quadratic string decoding, and directory traversal via malicious symlinks.

```mermaid
graph TD
    InputFile["Input File or Archive"] --> CheckType{{"File Type?"}}
    CheckType -->|Zip/APK/IPA| ReadZip["_read_member()"]
    CheckType -->|Directory| ScanTree["_regular_in_tree()"]
    CheckType -->|Raw Binary| MapFile["_map_file()"]

    ReadZip --> LimitSize["MAX_META_BYTES / MAX_EXE_BYTES"]
    ScanTree --> CheckSym["LNK & CommonPath Validation"]
    MapFile --> SafeMap["mmap.mmap(ACCESS_READ)"]

    LimitSize --> SafeParse["Safe Byte Processing"]
    CheckSym --> SafeParse
    SafeMap --> SafeParse

    subgraph Constants ["Defensive Caps"]
        C1["MAX_AXML_STRINGS = 500000"]
        C2["MAX_META_BYTES = 16MB"]
        C3["MAX_EXE_BYTES = 256MB"]
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for defensive parsing architecture.*

Key defensive mechanisms include:
*   **Constant Size Caps**: `MAX_META_BYTES` (16 MiB) limits manifests and `Info.plist` files, while `MAX_EXE_BYTES` (256 MiB) caps large Mach-O binaries found inside archives [skills/reverse-engineering/scripts/app_inspect.py:46-47]().
*   **String Pool Limits**: `MAX_AXML_STRINGS` (500,000) prevents string pool explosion attacks during Android binary XML parsing [skills/reverse-engineering/scripts/app_inspect.py:45]().
*   **Safe Zip Member Extraction**: `_read_member(z, name, limit, truncate=False)` checks declared file sizes against limits before reading stream contents, optionally truncating oversized members [skills/reverse-engineering/scripts/app_inspect.py:54-63]().
*   **Read-Only Memory Mapping**: `_map_file(f)` maps raw files read-only using `mmap.mmap` to handle large binaries efficiently without loading full images into heap memory [skills/reverse-engineering/scripts/app_inspect.py:66-71]().
*   **Secure Directory Traversal**: `_regular_in_tree(paths, root, skipped)` validates file system paths, filtering out device nodes, FIFOs, sockets, and symbolic links that escape the extraction root directory [skills/reverse-engineering/scripts/app_inspect.py:74-94]().

Sources: `skills/reverse-engineering/scripts/app_inspect.py` [skills/reverse-engineering/scripts/app_inspect.py:33-94]()

---

## Android AXML and APK Inspection

For Android artifacts (APK packages or extracted directories), `app_inspect.py` parses binary XML (`.xml`) files such as `AndroidManifest.xml` without requiring external decoders [skills/reverse-engineering/scripts/app_inspect.py:8-12]().

```mermaid
graph TD
    APKParsing["APK Container"] --> ReadManifest["_read_member(AndroidManifest.xml)"]
    ReadManifest --> ParseAXML["parse_axml(data)"]
    
    ParseAXML --> CheckHeader{{"Header 0x0003?"}}
    CheckHeader -->|Valid| ChunkLoop["Chunk Iteration Loop"]
    
    ChunkLoop -->|Chunk 0x0001| DecodePool["_axml_str()"]
    ChunkLoop -->|Chunk 0x0180| ResMap["ANDROID_ATTR_IDS Lookup"]
    ChunkLoop -->|Chunk 0x0102| StartElement["Extract Component Attributes"]
    
    DecodePool --> BudgetCheck{{"Budget > 0?"}}
    BudgetCheck -->|Yes| ExtractString["Decode UTF-8 / UTF-16"]
    
    StartElement --> ComponentCheck{{"Is Component?"}}
    ComponentCheck -->|Activity/Service/etc.| RecordComponent["Store COMPONENTS Metadata"]

    subgraph CodeEntities ["Parsing Functions"]
        ParseAXML
        _axml_str
        _read_member
    end
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for Android AXML parsing workflow.*

### AXML Decoding Mechanics
*   **Header Verification**: `parse_axml(data)` validates the AXML magic bytes (`0x0003`) [skills/reverse-engineering/scripts/app_inspect.py:115-118]().
*   **String Pool Parsing**: `_axml_str(data, offsets, base, i, utf8, limit)` decodes UTF-8 or UTF-16le strings from the chunk string pool, bounded by character budgets to prevent resource exhaustion [skills/reverse-engineering/scripts/app_inspect.py:97-112]().
*   **Resource ID Fallbacks**: When resource attribute names are stripped, `ANDROID_ATTR_IDS` maps raw resource identifiers (such as `0x01010003` to `name`, `0x0101000f` to `debuggable`, and `0x0101020c` to `minSdkVersion`) [skills/reverse-engineering/scripts/app_inspect.py:37-43]().
*   **Component Tracking**: The script inspects application components defined in `COMPONENTS` (`activity`, `activity-alias`, `service`, `receiver`, `provider`) to capture exported flags, permissions, intent filters, deep links, and security postures like `allowBackup` and `usesCleartextTraffic` [skills/reverse-engineering/scripts/app_inspect.py:8-12, 44]().

Sources: `skills/reverse-engineering/scripts/app_inspect.py` [skills/reverse-engineering/scripts/app_inspect.py:33-154]()

---

## Apple Bundle, Mach-O, and Windows PE Inspection

Beyond Android, `app_inspect.py` handles Apple iOS/macOS bundles and Windows PE executables:

*   **Apple Bundles**: Reads `Info.plist` using Python's standard `plistlib` module to extract bundle identifiers, minimum OS versions, URL schemes, App Transport Security (ATS) exceptions, and privacy usage descriptions [skills/reverse-engineering/scripts/app_inspect.py:26]().
*   **Entitlements & Provisioning**: Inspects embedded provisioning profiles and binary entitlements (`.entitlements`) for sandbox restrictions, keychain access groups, and debugging capabilities.
*   **Mach-O Load Commands**: Parses fat (universal) and thin Mach-O binaries to extract load commands, architecture slices, minimum deployment targets, and LC_ENCRYPTION_INFO load commands indicating App Store encryption status.
*   **Windows PE Headers**: Parses DOS and NT headers of `.exe` and `.dll` files to extract product version info, company names, digital signer certificates, and subsystem privilege requirements.
*   **Game Engine Detection**: Fingerprints game engine markers across filesystems (detecting Unity Mono vs. IL2CPP indicator files like `global-metadata.dat`, Unreal Engine pak structures, and Godot project files) [skills/reverse-engineering/scripts/app_inspect.py:13-14]().

Sources: `skills/reverse-engineering/scripts/app_inspect.py` [skills/reverse-engineering/scripts/app_inspect.py:1-19]()

---

# Page: extract_endpoints.py — Network and Crypto Surface

# extract_endpoints.py — Network and Crypto Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/web-apis-protocols.md](skills/reverse-engineering/references/web-apis-protocols.md)
- [skills/reverse-engineering/scripts/app_inspect.py](skills/reverse-engineering/scripts/app_inspect.py)
- [skills/reverse-engineering/scripts/extract_endpoints.py](skills/reverse-engineering/scripts/extract_endpoints.py)

</details>



## Purpose and Scope

`extract_endpoints.py` scans decompiled source trees, package directories, minified bundles, or single extracted files to extract an application's network communication surface, cryptographic dependencies, authentication markers, and potential secret-shaped strings (`[skills/reverse-engineering/scripts/extract_endpoints.py:1-18]()`). Designed as a local, dependency-free Python script (`[skills/reverse-engineering/scripts/extract_endpoints.py:1-23]()`), it processes files as plain text without executing any binary or bytecode, ensuring complete sandboxing during initial triage and reconnaissance.

Sources: `[skills/reverse-engineering/scripts/extract_endpoints.py:1-23]()`

---

## Regular Expression Surface and Pattern Definitions

The script relies on a comprehensive set of compiled regular expressions to match URL schemes, hostname structures, string literals, framework annotations (such as Retrofit), HTTP client calls, and security-sensitive heuristics (`[skills/reverse-engineering/scripts/extract_endpoints.py:38-62]()`).

- **URL and Host Extraction**: `URL_RE` matches standard absolute web and WebSocket URIs, while `HOST_RE` targets domain names using defined Top-Level Domains (`TLDS`) (`[skills/reverse-engineering/scripts/extract_endpoints.py:35-39]()`).
- **String Literals**: `STRING_LIT` extracts quoted string values (`[skills/reverse-engineering/scripts/extract_endpoints.py:43]()`) while mitigating quadratic backtracking vulnerabilities on long minified lines by avoiding unescaped backslash-quote confusion (`[skills/reverse-engineering/scripts/extract_endpoints.py:40-42]()`).
- **Endpoint and API Annotations**: `ANNOTATION_RE`, `HTTP_ANNOT_RE`, `SMALI_ANNOT_RE`, and `SMALI_VALUE_RE` capture REST verb annotations across Java, Kotlin, and Smali bytecode (`[skills/reverse-engineering/scripts/extract_endpoints.py:45-48]()`).
- **Client Invocations**: `CLIENT_CALL_RE` and `FETCH_RE` target common client library routing calls (e.g., Axios, Ktor, OkHttp) (`[skills/reverse-engineering/scripts/extract_endpoints.py:49-50]()`).
- **Categorized Patterns (`PATTERNS`)**: Dictionary grouping keys for `api_path`, `auth_header`, `crypto`, `net_lib`, and `secret_ish` (`[skills/reverse-engineering/scripts/extract_endpoints.py:52-62]()`).

```mermaid
graph TD
    A["InputTextStream"] --> B["URL_RE"]
    A --> C["STRING_LIT"]
    A --> D["ANNOTATION_RE"]
    A --> E["PATTERNS['crypto']"]
    
    B --> F["extract_endpoints.host_of()"]
    C --> G["PatternMatchingEngine"]
    D --> G
    E --> G
    
    G --> H["EndpointFindings"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping string parsing inputs to regex entities like `URL_RE`, `STRING_LIT`, `ANNOTATION_RE`, and `PATTERNS['crypto']` defined in `skills/reverse-engineering/scripts/extract_endpoints.py`.*

Sources: `[skills/reverse-engineering/scripts/extract_endpoints.py:35-62]()`

---

## File Traversal, Extension Filtering, and Safety

The script traverses target directories while explicitly bypassing noise directories and filtering files through strict extension dictionaries (`[skills/reverse-engineering/scripts/extract_endpoints.py:64-70]()`).

- **Code Extensions (`CODE_EXT`)**: Covers programming languages across ecosystems including Java, Kotlin, Smali, JavaScript, TypeScript, Swift, C/C++, Go, Rust, Python, C#, and Dart (`[skills/reverse-engineering/scripts/extract_endpoints.py:64-66]()`).
- **Default Extensions (`DEFAULT_EXT`)**: Expands to include configurations, markup, and extensionless firmware binaries (`[skills/reverse-engineering/scripts/extract_endpoints.py:67-69]()`).
- **Skipped Directories (`SKIP_DIRS`)**: Ignores version control systems and dependency caches (`.git`, `node_modules`, `.gradle`, `build`, `__pycache__`, `.idea`, `.svn`) (`[skills/reverse-engineering/scripts/extract_endpoints.py:70]()`).

Sources: `[skills/reverse-engineering/scripts/extract_endpoints.py:64-70]()`

---

## Noise Filtering, Host Validation, and String Cleanup

To prevent false positives from framework package namespaces and standard schema references, the engine applies strict heuristics (`[skills/reverse-engineering/scripts/extract_endpoints.py:72-86]()`).

- **Reverse-DNS Packages (`REVERSE_DNS_FIRST`)**: Excludes namespaces resembling hosts (e.g., `com.example.app`, `android.app`, `retrofit2`) (`[skills/reverse-engineering/scripts/extract_endpoints.py:72-75]()`).
- **Noise Hosts (`NOISE_HOSTS`)**: Filters out well-known schema definitions, documentation sites, and standard local addresses (`schemas.android.com`, `www.w3.org`, `localhost`, `github.com`) (`[skills/reverse-engineering/scripts/extract_endpoints.py:76-82]()`).
- **Validation Functions**: 
  - `host_of()` extracts and validates host strings against `VALID_HOST` (`[skills/reverse-engineering/scripts/extract_endpoints.py:85-93]()`).
  - `clean_url()` strips unbalanced closing brackets and trailing punctuation (`[skills/reverse-engineering/scripts/extract_endpoints.py:96-111]()`).
  - `plausible_host()` and `host_in_context()` evaluate dotted identifiers to ensure matched hosts are syntactically sound URLs rather than internal variable naming fragments (`[skills/reverse-engineering/scripts/extract_endpoints.py:113-125]()`).

```mermaid
graph TD
    A["RawExtractedString"] --> B["extract_endpoints.clean_url()"]
    B --> C["extract_endpoints.host_of()"]
    C --> D{"Is VALID_HOST?"}
    
    D -- Yes --> E{"In NOISE_HOSTS or REVERSE_DNS_FIRST?"}
    D -- No --> F["DiscardString"]
    
    E -- Yes --> F
    E -- No --> G["ValidEndpointCandidate"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space mapping URL cleansing and validation logic through functions `clean_url()`, `host_of()`, and filter sets `NOISE_HOSTS` / `REVERSE_DNS_FIRST` in `skills/reverse-engineering/scripts/extract_endpoints.py`.*

Sources: `[skills/reverse-engineering/scripts/extract_endpoints.py:72-125]()`

---

# Page: check_tools.py — Environment Discovery

# check_tools.py — Environment Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/tools.md](skills/reverse-engineering/references/tools.md)
- [skills/reverse-engineering/scripts/check_tools.py](skills/reverse-engineering/scripts/check_tools.py)

</details>



## Purpose and Scope
`check_tools.py` is a zero-dependency Python script designed to discover the host system's reverse-engineering capabilities before an agent or analyst commits to a specific analysis workflow [skills/reverse-engineering/scripts/check_tools.py:2-10](). Operating standard library-only, it probes the system `PATH`, inspects Python library availability via import specs, and extracts JVM major versions to report which tools are present or missing [skills/reverse-engineering/scripts/check_tools.py:6-64]().

Sources: `[skills/reverse-engineering/scripts/check_tools.py:1-10]()`

---

## Core Data Structures: `PY_LIBS` and `TOOLS`
The script encodes host discovery knowledge in two primary data structures that map analysis domains to concrete executables and Python packages [skills/reverse-engineering/scripts/check_tools.py:32-128]().

### Python Libraries Table (`PY_LIBS`)
The `PY_LIBS` structure is a list of tuples defining the import name, corresponding `pip` package name, and functional description for common Python-based reverse engineering packages [skills/reverse-engineering/scripts/check_tools.py:32-45]().

| Import Name | Pip Name | Description |
| :--- | :--- | :--- |
| `frida` | `frida` | Frida bindings for scripted hooking [skills/reverse-engineering/scripts/check_tools.py:34]() |
| `capstone` | `capstone` | Disassemble byte ranges from Python [skills/reverse-engineering/scripts/check_tools.py:35]() |
| `lief` | `lief` | Parse/modify ELF, PE, Mach-O [skills/reverse-engineering/scripts/check_tools.py:36]() |
| `pefile` | `pefile` | PE parsing [skills/reverse-engineering/scripts/check_tools.py:37]() |
| `elftools` | `pyelftools` | ELF/DWARF parsing [skills/reverse-engineering/scripts/check_tools.py:38]() |
| `rzpipe` | `rzpipe` | Script rizin from Python [skills/reverse-engineering/scripts/check_tools.py:39]() |
| `r2pipe` | `r2pipe` | Script radare2 from Python [skills/reverse-engineering/scripts/check_tools.py:40]() |
| `angr` | `angr` | Symbolic execution [skills/reverse-engineering/scripts/check_tools.py:41]() |
| `unicorn` | `unicorn` | CPU emulation of code snippets [skills/reverse-engineering/scripts/check_tools.py:42]() |
| `z3` | `z3-solver` | Constraint solving (CTF input checks) [skills/reverse-engineering/scripts/check_tools.py:43]() |
| `yara` | `yara-python` | YARA rule matching [skills/reverse-engineering/scripts/check_tools.py:44]() |

### External Binaries Table (`TOOLS`)
The `TOOLS` dictionary maps binary executable identifiers to a tuple containing its task description and concise installation hints [skills/reverse-engineering/scripts/check_tools.py:69-128](). These span multiple operational categories:
- **Triage**: `file`, `xxd`, `strings` [skills/reverse-engineering/scripts/check_tools.py:71-73]()
- **Native Disassembly / Decompilation**: `ghidra`, `analyzeHeadless`, `pyghidraRun`, `rizin`, `r2`, `cutter`, `objdump`, `readelf`, `nm`, `c++filt`, `dumpbin`, `otool`, `lipo` [skills/reverse-engineering/scripts/check_tools.py:75-87]()
- **Debuggers**: `gdb`, `lldb`, `x64dbg`, `windbg` [skills/reverse-engineering/scripts/check_tools.py:89-92]()
- **Android / Mobile**: `jadx`, `jadx-gui`, `apktool`, `baksmali`, `bundletool`, `adb` [skills/reverse-engineering/scripts/check_tools.py:94-99]()
- **iOS / Apple**: `class-dump`, `plutil`, `codesign` [skills/reverse-engineering/scripts/check_tools.py:101-103]()
- **.NET & Java**: `ilspycmd`, `dotnet`, `monodis`, `cfr`, `procyon`, `javap` [skills/reverse-engineering/scripts/check_tools.py:105-111]()
- **JS & Wasm**: `node`, `npx`, `wasm2wat`, `wasm-objdump`, `wasm-decompile` [skills/reverse-engineering/scripts/check_tools.py:113-117]()
- **Dynamic Instrumentation**: `frida`, `frida-trace`, `objection`, `strace`, `ltrace`, `dtruss` [skills/reverse-engineering/scripts/check_tools.py:119-124]()
- **Network**: `mitmproxy`, `mitmweb`, `wireshark` [skills/reverse-engineering/scripts/check_tools.py:126-128]()

Sources: `[skills/reverse-engineering/scripts/check_tools.py:32-45](), [skills/reverse-engineering/scripts/check_tools.py:69-128]()`

---

## Environment Probing Implementation
The script performs detection using standard library mechanisms without external dependencies, focusing on path resolution and runtime version inspection [skills/reverse-engineering/scripts/check_tools.py:48-64]().

```mermaid
graph TD
    Start["User CLI Request"] --> Parse["argparse CLI Flags"]
    Parse --> CheckJava["java_version()"]
    Parse --> CheckPy["python_libs()"]
    Parse --> CheckTools["shutil.which() Probing"]
    
    CheckJava --> JVM["Extract Major Version via subprocess"]
    CheckPy --> Spec["importlib.util.find_spec()"]
    CheckTools --> Exec["Scan TOOLS keys against PATH"]
    
    JVM --> Output["JSON / Text Report"]
    Spec --> Output
    Exec --> Output

    subgraph "Code Entity Space"
    CheckJava
    CheckPy
    CheckTools
    end
```

### Key Functions
- `java_version()`: Checks if the `java` executable is available via `shutil.which("java")`, executes `java -version` with a 15-second timeout, and parses out the major version using regular expressions [skills/reverse-engineering/scripts/check_tools.py:48-61](). It normalizes legacy versions (e.g., `1.8` becomes `8`) to verify compatibility with tools like Ghidra [skills/reverse-engineering/scripts/check_tools.py:60]().
- `python_libs()`: Iterates over `PY_LIBS` and tests spec availability using `importlib.util.find_spec(name)`, returning a dictionary mapping library names to boolean presence flags [skills/reverse-engineering/scripts/check_tools.py:63-64]().

Sources: `[skills/reverse-engineering/scripts/check_tools.py:48-64]()`

---

## CLI Flags and Execution Modes
The script supports command-line arguments to tailor the verbosity and scope of the environment report [skills/reverse-engineering/scripts/check_tools.py:11-18]().

```mermaid
graph TD
    CLI["python check_tools.py"] --> Flags{"Argument Provided?"}
    Flags -->|"--task <name>"| TaskFilter["Filter TOOLS by Task Category"]
    Flags -->|"--json"| JsonOut["Emit Machine-Readable JSON"]
    Flags -->|"--have"| HaveOut["Print Only Available Tool Names"]
    Flags -->|"None"| FullReport["Print Grouped Human-Readable Report"]

    subgraph "Code Entity Space"
    TaskFilter
    JsonOut
    HaveOut
    FullReport
    end
```

- Default execution (`python check_tools.py`): Prints a full formatted report grouped by task categories [skills/reverse-engineering/scripts/check_tools.py:12]().
- Task filtering (`python check_tools.py --task android`): Restricts the scan and output to a specific operational task (e.g., `triage`, `native`, `debug`, `android`, `ios`, `dotnet`, `java`, `js`, `wasm`, `dynamic`, `network`, `firmware`, `emulation`, `diffing`, `malware`) [skills/reverse-engineering/scripts/check_tools.py:13]().
- Machine-readable output (`python check_tools.py --json`): Outputs serialized discovery results for programmatic consumption by wrapper scripts or agents [skills/reverse-engineering/scripts/check_tools.py:14]().
- Presence-only check (`python check_tools.py --have`): Dumps a flat list of successfully resolved tool identifiers present on the host PATH [skills/reverse-engineering/scripts/check_tools.py:15]().

Sources: `[skills/reverse-engineering/scripts/check_tools.py:11-18]()`

---

## Installation Remediation & Hints
When tools required for a target are missing, `check_tools.py` provides short install hints associated with each entry in `TOOLS` [skills/reverse-engineering/scripts/check_tools.py:66-68](). These pointers allow agents to formulate precise remediation commands (such as package manager instructions or `pip install` commands) without guessing syntax [skills/reverse-engineering/ references/tools.md:30-74]().

Sources: `[skills/reverse-engineering/scripts/check_tools.py:66-68](), [skills/reverse-engineering/references/tools.md:30-74]()`

---

# Page: Ghidra Headless Export Scripts

# Ghidra Headless Export Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/mcp-servers.md](skills/reverse-engineering/references/mcp-servers.md)
- [skills/reverse-engineering/references/native-binaries.md](skills/reverse-engineering/references/native-binaries.md)
- [skills/reverse-engineering/scripts/ghidra/DecompileExport.java](skills/reverse-engineering/scripts/ghidra/DecompileExport.java)
- [skills/reverse-engineering/scripts/ghidra/decompile_export.py](skills/reverse-engineering/scripts/ghidra/decompile_export.py)

</details>



## Purpose and Scope

When an AI coding agent or analyst operates inside a shell environment without a graphical display or interactive MCP server connection, inspecting a binary requires a programmatic batch-export mechanism [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:1-12](). The Ghidra headless export scripts—`DecompileExport.java` and its PyGhidra equivalent `decompile_export.py`—run Ghidra's decompiler across all functions (or a filtered subset) to produce a single UTF-8 text file containing a structured program map followed by plain C-like pseudocode [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:1-8](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:1-7](). 

This page details the implementation, execution model, orientation pass, heuristic filtering mechanisms (`API_GROUPS` and `RUNTIME_HELPER`), and function constraints of both headless export scripts.

Sources:
- `skills/reverse-engineering/scripts/ghidra/DecompileExport.java`
- `skills/reverse-engineering/scripts/ghidra/decompile_export.py`
- `skills/reverse-engineering/references/mcp-servers.md`

---

## Execution Engine and Language Selection

Ghidra headless analysis relies on two distinct runtime wrappers depending on the script language and Ghidra version:

1. **Java (`DecompileExport.java`)**: The primary execution path. Ghidra's native `analyzeHeadless` utility compiles and executes `.java` scripts out of the box without external dependency overhead [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:9-12]().
2. **Python (`decompile_export.py`)**: The PyGhidra/Jython variant. Modern Ghidra versions (12+) execute `.py` scripts exclusively when launched via `pyghidraRun` because Jython has been relegated to an optional extension [skills/reverse-engineering/scripts/ghidra/decompile_export.py:9-12]().

### Command-Line Signatures

```bash
# Java Headless Execution
analyzeHeadless <proj_dir> <proj_name> -import <target> \
    -scriptPath <script_dir> -postScript DecompileExport.java <out_file> [name_filter] [max_funcs] \
    -deleteProject

# PyGhidra Headless Execution
pyghidraRun -H <proj_dir> <proj_name> -import <target> \
    -scriptPath <script_dir> -postScript decompile_export.py <out_file> [name_filter] [max_funcs]
```

The script accepts up to three positional parameters retrieved via `getScriptArgs()` [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:142](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:97]():
- `out_file` (Required): File path where the combined orientation map and decompiled C output is written [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:18](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:20]().
- `name_filter` (Optional): Case-insensitive substring match; functions whose names do not contain this string are omitted. Pass `""` or `null` to bypass [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:18](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:21]().
- `max_funcs` (Optional): Integer cap on the total number of functions processed (defaults to `4000` to prevent runaway output generation) [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:19](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:22]().

Sources:
- `skills/reverse-engineering/scripts/ghidra/DecompileExport.java`
- `skills/reverse-engineering/scripts/ghidra/decompile_export.py`

---

## Program Map and Orientation Pass

Before outputting function pseudocode, the scripts generate an orientation map [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:74-74](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:50-51]() designed to provide context to an analyst or agent without requiring full linear code reads.

```mermaid
title "Headless Export Execution & Data Flow"

graph TD
    subgraph "NaturalLanguageSpace"
        TargetBinary["TargetBinaryFile"]
        ExportOutput["StructuredTextExport"]
    end

    subgraph "CodeEntitySpace"
        HeadlessEngine["analyzeHeadless / pyghidraRun"]
        ScriptEntry["DecompileExport.java / decompile_export.py"]
        SymbolTableManager["Program.getSymbolTable()"]
        FunctionManagerInstance["Program.getFunctionManager()"]
        OrientationBuilder["writeOrientation()"]
        DecompInterfaceInstance["DecompInterface.decompileFunction()"]
    end

    TargetBinary --> HeadlessEngine
    HeadlessEngine --> ScriptEntry
    ScriptEntry --> SymbolTableManager
    ScriptEntry --> FunctionManagerInstance
    FunctionManagerInstance --> OrientationBuilder
    SymbolTableManager --> ExportOutput
    OrientationBuilder --> ExportOutput
    ScriptEntry --> DecompInterfaceInstance
    DecompInterfaceInstance --> ExportOutput
```

Sources:
- `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:74-138`
- `skills/reverse-engineering/scripts/ghidra/decompile_export.py:50-90`

### Orientation Sections
1. **Header Metadata**: Program name, architecture language ID, compiler specification ID, and base image address [skills/reverse-engineering/scripts/ghidra/decompile_export.py:118-127]().
2. **Entry Points**: Iterates over external entry points from `SymbolTable.getExternalEntryPointIterator()` up to a cap of 200 items [skills/reverse-engineering/scripts/ghidra/decompile_export.py:130-141]().
3. **Imports**: Collects external function names via `FunctionManager.getExternalFunctions()`, deduplicates them, and lists up to 400 unique symbols [skills/reverse-engineering/scripts/ghidra/decompile_export.py:143-152]().
4. **Defined Strings**: Scans data items using `DataIterator` to extract string literals, providing immediate string-to-context linkage.
5. **Most Called Functions**: Ranks non-thunk, non-runtime helper functions by their inbound reference count (`getCallingFunctions`) [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:85-94](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:54-61]().
6. **API Family Users**: Classifies functions calling notable security-sensitive APIs into structured behavioral categories.

Sources:
- `skills/reverse-engineering/scripts/ghidra/DecompileExport.java`
- `skills/reverse-engineering/scripts/ghidra/decompile_export.py`

---

## Filtering and Heuristics (`API_GROUPS`, `RUNTIME_HELPER`, Thunks)

To filter out noise from compiler-generated stubs and pinpoint high-value business logic, the export scripts utilize two primary heuristic structures defined as static constants in both `DecompileExport.java` [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:58-72]() and `decompile_export.py` [skills/reverse-engineering/scripts/ghidra/decompile_export.py:33-47]().

```mermaid
title "API Family Matching & Noise Filtering Architecture"

graph TD
    subgraph "NaturalLanguageSpace"
        BehavioralAnalysis["BehavioralAnalysisCategories"]
        BoilerplateNoise["CompilerPlumbingAndStubs"]
    end

    subgraph "CodeEntitySpace"
        ApiGroupsConst["API_GROUPS"]
        RuntimeHelperPattern["RUNTIME_HELPER"]
        ThunkCheck["Function.isThunk()"]
        CalleeIterator["Function.getCalledFunctions()"]
        TargetResolution["Function.getThunkedFunction()"]
    end

    BehavioralAnalysis --> ApiGroupsConst
    BoilerplateNoise --> RuntimeHelperPattern
    CalleeIterator --> ThunkCheck
    ThunkCheck --> TargetResolution
    TargetResolution --> ApiGroupsConst
    RuntimeHelperPattern -->|Exclude Match| MostCalledRanking
    ApiGroupsConst -->|Group Hit Match| FunctionUserBucket
```

Sources:
- `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:58-72`
- `skills/reverse-engineering/scripts/ghidra/decompile_export.py:33-47`

### API Groups
The `API_GROUPS` constant maps functional capability groupings against regular expressions matching callee names [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:58-66](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:33-41]():

| Category | Regex Pattern Summary |
| :--- | :--- |
| **network** | `socket|connect|send|recv|sendto|recvfrom|wsa.*|internet.*|winhttp.*|httpsendrequest.*|urldownload.*|curl_.*|getaddrinfo.*|gethostbyname` |
| **crypto** | `crypt.*|bcrypt.*|ncrypt.*|evp_.*|aes_.*|sha\d*_.*|md5_.*|rsa_.*|ssl_.*` |
| **process** | `createprocess.*|shellexecute.*|winexec|system|execv.*|execl.*|fork|posix_spawn.*|popen` |
| **files** | `createfile.*|readfile|writefile|deletefile.*|movefile.*|copyfile.*|fopen.*|unlink|findfirstfile.*` |
| **registry** | `regsetvalue.*|regsetkey.*|reg(open|create|query|delete|enum).*` |
| **dynamic loading** | `loadlibrary.*|getprocaddress|dlopen|dlsym|ldrloaddll` |
| **memory / injection** | `virtualalloc.*|virtualprotect.*|writeprocessmemory|createremotethread.*|mprotect|mmap` |

### Runtime Helper Filtering
Compiler-generated routines (such as stack cookies, memory copy intrinsics, and exception handling stubs) dominate raw call-frequency lists without providing analytical value. The `RUNTIME_HELPER` compiled regular expression strips out symbols matching patterns like `_guard_.*`, `__security_.*`, `chkstk`, `RTC_.*`, `memset`, `memcpy`, `memmove`, `memcmp`, `strlen`, `strcmp`, `__stack_chk_fail`, and `__cxa_.*` [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:68-72](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:44-47]().

### Thunk Resolution
When analyzing called functions, the scripts evaluate whether a callee is a thunk (`f.isThunk()`). If true, the analysis resolves the underlying target function via `f.getThunkedFunction(true)` to ensure API matching occurs against the real implementation rather than import table stubs [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:96-99](), [skills/reverse-engineering/scripts/ghidra/decompile_export.py:63-65]().

Sources:
- `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:58-112`
- `skills/reverse-engineering/scripts/ghidra/decompile_export.py:33-73`

---

# Page: Reference Playbooks

# Reference Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/workflow.md](skills/reverse-engineering/references/workflow.md)

</details>



The `references/` directory contains an on-demand library of domain-specific playbooks designed to be loaded progressively by an agent during an analysis session. Rather than stuffing the entire context window with deep execution instructions for every possible architecture and platform, `SKILL.md` employs a routing table that maps triage results to specific reference files. This ensures that agents only ingest instructions relevant to the active target, preserving context capacity for binary maps, decompiled snippets, and runtime logs.

```mermaid
graph TD
    A["SKILL.md"] -->|"triage.py findings"| B["Routing Table"]
    B -->|"ELF/PE/Mach-O/.NET"| C["references/native-binaries.md"]
    B -->|"APK/AAB/IPA"| D["references/android.md / mobile"]
    B -->|"JS/WASM/Electron"| E["references/web.md"]
    B -->|"Firmware/Rootfs"| F["references/firmware.md"]
    B -->|"Dynamic/Malware/Diff"| G["references/dynamic-analysis.md"]
    B -->|"MCP Connected"| H["references/mcp-servers.md"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [skills/reverse-engineering/SKILL.md:94-124]()*

---

## 4.1 Native Binaries and Managed Bytecode

Native binaries (ELF, PE, Mach-O) and managed runtimes (.NET MSIL, Java bytecode) require distinct toolchains. For native targets, playbooks detail headless Ghidra batch exports using `DecompileExport.java`, interactive disassemblers (`rizin`, `radare2`, `ghidra`), and symbol recovery techniques for stripped binaries. For managed targets, playbooks cover tools like `ILSpy` or `dnSpy` for assembly inspection, and `jadx` or `cfr` for bytecode-to-source recovery. 

For details, see [Native Binaries and Managed Bytecode](#4.1).

*Sources: [skills/reverse-engineering/SKILL.md:105-125]()*

---

## 4.2 Mobile: Android and iOS

Mobile platforms combine container archives (APK, AAB, IPA, `.app`) with specialized application frameworks. Android workflows focus on `apktool` for resource decoding, `jadx` for DEX decompilation, and Smali syntax analysis. iOS and macOS workflows cover bundle inspection, `Info.plist` parsing, code entitlements, and Mach-O binary analysis under sandboxed conditions.

For details, see [Mobile: Android and iOS](#4.2).

*Sources: [skills/reverse-engineering/SKILL.md:72-89]()*

---

## 4.3 Web, Frameworks and Packagers

Client-side applications often bundle full runtime environments, including JavaScript (Node.js, Electron), WebAssembly (WASM), and heavy framework assets (React Native, Flutter, Unity IL2CPP). The reference playbook for this domain outlines bundle unpacking, sourcemap reconstruction, ASM/WASM inspection, and web API endpoint harvesting using `extract_endpoints.py`.

For details, see [Web, Frameworks and Packagers](#4.3).

*Sources: [skills/reverse-engineering/SKILL.md:126-130]()*

---

## 4.4 Firmware and Embedded

Embedded targets and firmware images arrive as raw binary blobs, U-Boot images, or custom filesystem dumps (SquashFS, JFFS2, UBIFS). The firmware playbook details extraction workflows using `binwalk` or `unsquashfs`, bootloader layout identification, root filesystem navigation, and host-based userland emulation via `qemu-static`.

For details, see [Firmware and Embedded](#4.4).

*Sources: [skills/reverse-engineering/SKILL.md:10-15]()*

---

## 4.5 Dynamic Analysis, Malware and Diffing

When static analysis hits obfuscated control flows, encrypted strings, or packed stubs, agents transition to dynamic analysis or binary version diffing. This playbook covers safe VM isolation, debugger attachments (`gdb`, `lldb`), tracer integration (`Frida`, `strace`), automated IOC/YARA report generation, and binary diffing using tools like `BinDiff` or `Diaphora`.

For details, see [Dynamic Analysis, Malware and Diffing](#4.5).

*Sources: [skills/reverse-engineering/SKILL.md:92-95]()*

---

## 4.6 MCP Server Integrations

Model Context Protocol (MCP) servers bridge AI agents directly to running disassembler sessions (e.g., `GhidraMCP`, `ReVa`, `rea`, `re-mcp`, `IDA Pro MCP`, `radare2-mcp`, `jadx MCP`). When an MCP server is active in the session, agents prefer direct RPC calls (renaming functions, navigating xrefs, querying types) over shell-based headless exports.

For details, see [MCP Server Integrations](#4.6).

```mermaid
graph TD
    A["Agent Request"] --> B{"MCP Server Connected?"}
    B -->|Yes| C["Call MCP Tool e.g., decompile_function"]
    B -->|No| D["Execute CLI / Headless Export DecompileExport.java"]
    C --> E["Interactive RE Session"]
    D --> E
    
    classDef default stroke:#000,fill:none;
```
*Sources: [skills/reverse-engineering/SKILL.md:97-102]()*

---

# Page: Native Binaries and Managed Bytecode

# Native Binaries and Managed Bytecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/managed-bytecode.md](skills/reverse-engineering/references/managed-bytecode.md)
- [skills/reverse-engineering/references/native-binaries.md](skills/reverse-engineering/references/native-binaries.md)

</details>



This page defines the reference playbooks for analyzing compiled native machine code (Linux ELF, Windows PE, Apple Mach-O) and managed bytecode runtimes (.NET CIL and Java/JVM bytecode) [skills/reverse-engineering/references/native-binaries.md:1-5] [skills/reverse-engineering/references/managed-bytecode.md:1-6]. It details fast-facts triage passes, disassembler/decompiler selection criteria, automated Ghidra headless invocation recipes, and managed deobfuscation workflows.

---

## 1. Native Binaries: Fast Facts Pass and Tooling

Before opening a heavy disassembler, agents and analysts must execute a fast-facts pass to identify architecture, bitness, linkage, and import/symbol vocabularies [skills/reverse-engineering/references/native-binaries.md:16-19]. 

### Tooling and Command Matrix
The fast-facts pass relies on standard host utilities and rizin/radare2 inspection commands [skills/reverse-engineering/references/native-binaries.md:21-35]:
- `file target`: Identifies architecture, bitness, static/dynamic linkage, and strip status [skills/reverse-engineering/references/native-binaries.md:22].
- `rz-bin -I target`: Extracts a one-screen summary including canary, NX, PIE, and strip flags [skills/reverse-engineering/references/native-binaries.md:23].
- `rz-bin -z target` / `rz-bin -i target` / `rz-bin -E target`: Scans data sections for strings, imports, and exports [skills/reverse-engineering/references/native-binaries.md:24-26].
- Toolchain-native counterparts: `readelf -a target`, `nm -D target`, `objdump -d target`, `dumpbin /headers /imports target.dll`, and `otool -hV -L target` [skills/reverse-engineering/references/native-binaries.md:31-34].

Imports serve as a high-level table of contents [skills/reverse-engineering/references/native-binaries.md:37]:
- Crypto: `EVP_`, `AES`, `BCrypt` [skills/reverse-engineering/references/native-binaries.md:37].
- Network: `connect`, `send`, `WSAStartup`, `getaddrinfo` [skills/reverse-engineering/references/native-binaries.md:38].
- Injection/Process: `CreateRemoteThread`, `VirtualAllocEx`, `ptrace` [skills/reverse-engineering/references/native-binaries.md:38-39].

```mermaid
graph TD
    Title["Native Binary Triage Pipeline"]
    TargetNativeBinary["TargetNativeBinary"] --> FastFactsPass["FastFactsPass_file_rzbin"]
    FastFactsPass -->|ELF| ReadelfTool["readelf_nm_objdump"]
    FastFactsPass -->|PE| DumpbinTool["dumpbin_headers_imports"]
    FastFactsPass -->|MachO| OtoolTool["otool_hV_L"]
    ReadelfTool --> GhidraExport["DecompileExport.java"]
    DumpbinTool --> GhidraExport
    OtoolTool --> GhidraExport
```

Sources: `skills/reverse-engineering/references/native-binaries.md:16-39`

---

## 2. Disassembler and Decompiler Selection & Ghidra Headless Playbook

Choosing the correct disassembly framework depends on the operational context:
- **Ghidra**: Default recommendation; free, open-source (NSA), excellent decompiler, multi-architecture support, and robust scripting (`.java`/`.py`) [skills/reverse-engineering/references/native-binaries.md:41-45].
- **rizin + Cutter**: Scriptable CLI engine (`rizin`) paired with a Qt GUI (`Cutter`), highly effective for batch automation and Frida integration [skills/reverse-engineering/references/native-binaries.md:46-48].
- **Commercial options**: IDA Pro (Hex-Rays decompiler), Binary Ninja (IL-based analysis), and Hopper [skills/reverse-engineering/references/native-binaries.md:51-53].

### Ghidra Headless Export Workflow
For automated agent workflows, Ghidra's headless export engine (`DecompileExport.java`) processes binaries without GUI overhead [skills/reverse-engineering/references/native-binaries.md:57-60]:
- **Requirements**: Ghidra 12 requires JDK 21 and execution via `.java` scripts (or `.py` via PyGhidra) [skills/reverse-engineering/references/native-binaries.md:61-64].
- **Parameters**: Accepts a case-insensitive function-name filter followed by a maximum function count [skills/reverse-engineering/references/native-binaries.md:65-66].
- **Large Targets**: For executables or libraries over ~50 MB, apply `-analysisTimeoutPerFile 900` and pass specific name filters. Wrap execution with an outer timeout backstop since killed runs lack output footers [skills/reverse-engineering/references/native-binaries.md:70-78].
- **Project Isolation**: Parallel headless runs must use separate `mktemp -d` directories to prevent file locking collisions [skills/reverse-engineering/references/native-binaries.md:83-84].

Sources: `skills/reverse-engineering/references/native-binaries.md:41-84`

---

## 3. Managed Bytecode: .NET and Java Workflows

Managed code retains high-level metadata (names, types, control-flow structures), making decompilation near-source quality unless obfuscated [skills/reverse-engineering/references/managed-bytecode.md:3-6].

### Format Identification
- **.NET**: PE file format (`MZ` header) importing `mscoree.dll` or containing the Common Language Runtime (CLR) metadata signature `BSJB` [skills/reverse-engineering/references/managed-bytecode.md:20-22].
- **Java**: Class files starting with magic bytes `CA FE BA BE` followed by a valid version header, or archives (`.jar`, `.war`, `.aar`) containing `META-INF/MANIFEST.MF` [skills/reverse-engineering/references/managed-bytecode.md:24-27].

### Tooling and Decompilation Pipelines
- **.NET Toolchain**: 
  - `ilspycmd Target.dll -o out/`: Decompiles assemblies to C# files via ILSpy [skills/reverse-engineering/references/managed-bytecode.md:33-36].
  - `dnSpyEx`: GUI decompiler and live debugger supporting interactive in-place method editing and breakpoint attachment [skills/reverse-engineering/references/managed-bytecode.md:39-41].
- **Java Toolchain**:
  - `jadx -d out/ app.jar`: Decompiles JAR archives into readable Java source trees with xref support [skills/reverse-engineering/references/managed-bytecode.md:53-58].
  - `javap -p -c -constants com.example.Foo`: Inspects private members, raw bytecode, and constants via the official JDK disassembler [skills/reverse-engineering/references/managed-bytecode.md:64-68].

```mermaid
graph TD
    Title["Managed Bytecode Triage and Decompilation Pipeline"]
    ManagedTargetBinary["ManagedTargetBinary"] --> IsDotNetOrJava["IsDotNetOrJava"]
    IsDotNetOrJava -->|DotNet_mscoree_BSJB| DotNetObfuscation["de4dot_Deobfuscation"]
    DotNetObfuscation --> ILSpyCmd["ilspycmd_or_dnSpyEx"]
    IsDotNetOrJava -->|Java_CAFEBABE| JavaJadx["jadx_or_CFR_or_javap"]
    ILSpyCmd --> CSharpSource["CSharpSourceReconstruction"]
    JavaJadx --> JavaSource["JavaSourceReconstruction"]
```

Sources: `skills/reverse-engineering/references/managed-bytecode.md:16-68`

---

## 4. Deobfuscation and Dynamic Analysis Playbooks

When static analysis is impeded by symbol renaming, string encryption, or control-flow flattening, specialized counter-techniques must be applied.

### Static and Dynamic Counter-Measures
- **.NET Obfuscation**: Run `de4dot` prior to loading assemblies into `ilspycmd` or `dnSpyEx` to automatically clean commercial obfuscators like ConfuserEx and restore readable symbols [skills/reverse-engineering/references/managed-bytecode.md:76-78].
- **Java Obfuscation**: Anchor analysis on non-renamable framework APIs (`java.*`, `javax.*`), reflection literals, or resource names, then perform outward renaming in `jadx` [skills/reverse-engineering/references/managed-bytecode.md:81-84].
- **Runtime String Decryption**: When static string decryption fails, attach `dnSpyEx` (.NET) or a JVM debugger via Java Debug Wire Protocol (JDWP) to break directly inside runtime decryption routines and intercept plaintexts [skills/reverse-engineering/references/managed-bytecode.md:79-80, 96-98].

Sources: `skills/reverse-engineering/references/managed-bytecode.md:72-108`

---

# Page: Mobile: Android and iOS

# Mobile: Android and iOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/android.md](skills/reverse-engineering/references/android.md)
- [skills/reverse-engineering/references/ios.md](skills/reverse-engineering/references/ios.md)

</details>



## Purpose and Scope

Mobile applications on Android and iOS encapsulate managed or compiled bytecode, cryptographic resources, platform manifests, native shared libraries, and security entitlements. This page details the technical workflows for statically and dynamically analyzing Android (`.apk`, `.aab`, `.dex`, `.so`) and Apple (`.ipa`, Mach-O, `.framework`, Info.plist, entitlements) binaries within the reverse engineering skill framework [skills/reverse-engineering/references/android.md:1-5](), [skills/reverse-engineering/references/ios.md:1-6]().

---

## Android Workflows: APK, AAB, DEX, and Native Libraries

Android applications bundle Dalvik/ART bytecode (`classes*.dex`), binary manifests (`AndroidManifest.xml`), compiled resources (`resources.arsc`), assets, and native shared libraries (`lib/<abi>/*.so`) inside a standard ZIP archive [skills/reverse-engineering/references/android.md:3-25]().

### Unpacking and Static Asset Extraction

Multi-dex applications contain multiple DEX files (`classes.dex`, `classes2.dex`, etc.) which must all be cataloged [skills/reverse-engineering/references/android.md:28-28](). App Bundles (`.aab`) represent modular ZIP structures requiring conversion via Google's `bundletool` prior to standard APK analysis [skills/reverse-engineering/references/android.md:18-19]().

```bash
unzip -l app.apk                    # inspect archive contents without disk extraction
unzip app.apk -d app_apk/           # extract package contents into target directory
```

### Decompilation to Java with `jadx`

The primary static analysis workflow relies on `jadx` to translate DEX bytecode into readable Java source representations [skills/reverse-engineering/references/android.md:30-33]().

```bash
jadx -d out/ --show-bad-code app.apk          # decompile DEX bytecode to Java output directory
python3 -I <skill-dir>/scripts/extract_endpoints.py out/   # extract network endpoints, hosts, and crypto material
grep -rn "loginUrl\|/api/" out/sources | head -50          # locate hardcoded API routes and parameters
grep -rln "class .*LoginRepository" out/sources            # locate class symbols by name
```

Key configuration flags for obfuscated applications (R8, ProGuard, DexGuard) include `--show-bad-code` to retain incomplete method bodies for fallback inspection via smali, and `--deobf` to apply consistent semantic renaming across minified identifiers [skills/reverse-engineering/references/android.md:44-47]().

### Smali Disassembly and Patching

For low-level instruction verification, resource decoding, or binary patching, `apktool` converts packages into readable smali assembly and decoded XML resources [skills/reverse-engineering/references/android.md:57-69]().

```bash
apktool d app.apk -o app_src/       # decode binary manifest, resources, and smali assembly
apktool b app_src/ -o rebuilt.apk   # rebuild package from modified smali/resources source tree
```

Rebuilt packages require signing with `apksigner` prior to deployment on target testing environments [skills/reverse-engineering/references/android.md:72-73]().

### Manifest and Resource Parsing

The binary manifest (`AndroidManifest.xml`) dictates package metadata, minimum/target SDK levels, requested permissions, exported component attack surfaces (`android:exported="true"`), debug flags, and network security configs [skills/reverse-engineering/references/android.md:77-88](). Automated inspection avoids full unpacking overhead:

```bash
python3 -I <skill-dir>/scripts/app_inspect.py app.apk
```

### Native Libraries (`lib/<abi>/*.so`)

Native components are compiled ELF shared objects [skills/reverse-engineering/references/android.md:93-95](). JNI export signatures (`JNI_OnLoad` and `Java_<pkg>_<Class>_<method>`) bridge managed Java invocation to native routines, which frequently contain critical cryptographic routines, licensing validation, or anti-tamper logic [skills/reverse-engineering/references/android.md:95-100]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UnpackAPK"]
        B["DecompileBytecode"]
        C["ExamineManifest"]
        D["NativeJNIAnalysis"]
    end
    subgraph "CodeEntitySpace"
        E["unzip app.apk"]
        F["jadx -d out/ --show-bad-code app.apk"]
        G["app_inspect.py app.apk"]
        H["lib/<abi>/*.so JNI_OnLoad"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
*Sources: [skills/reverse-engineering/references/android.md:16-100]*

---

## iOS and macOS Workflows: IPA, Mach-O, and Entitlements

iOS applications distribute Mach-O executables, embedded frameworks, property lists, and resource bundles within an `.ipa` archive (structured as `Payload/<App>.app/`) [skills/reverse-engineering/references/ios.md:1-27]().

### Unpacking IPAs

```bash
unzip app.ipa -d app_ipa/
# Payload/<App>.app/ contains the main Mach-O binary, Info.plist, entitlements, and Frameworks/
```

### The FairPlay Encryption Problem (`cryptid`)

App Store binaries protect their `__TEXT` segments with FairPlay DRM encryption [skills/reverse-engineering/references/ios.md:33-35](). Verification of encryption status is performed via load command inspection [skills/reverse-engineering/references/ios.md:35-39]():

```bash
otool -l "Payload/App.app/App" | grep -A4 LC_ENCRYPTION_INFO
# cryptid 1 -> encrypted (requires jailbroken memory dump)
# cryptid 0 -> decrypted or never encrypted
```

### Static Analysis of Mach-O Binaries

* **Objective-C Metadata**: Preserves explicit class, method, and instance variable names within `__objc_*` sections, extractable via `class-dump` [skills/reverse-engineering/references/ios.md:52-55]().
* **Swift Metadata**: Employs name mangling while retaining type descriptors, demangled using `swift demangle` [skills/reverse-engineering/references/ios.md:59-62]().

### Entitlements, Info.plist, and Metadata

Automated inspection via `app_inspect.py` parses bundle identifiers, App Transport Security (ATS) exceptions, custom URL schemes, and code-signing entitlements [skills/reverse-engineering/references/ios.md:68-71]().

```bash
plutil -p "Payload/App.app/Info.plist"          # inspect bundle configuration and ATS rules
codesign -d --entitlements :- "Payload/App.app" # extract security entitlements and capability grants
```

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        I["UnpackIPA"]
        J["CheckEncryption"]
        K["ExtractObjCHeaders"]
        L["InspectEntitlements"]
    end
    subgraph "CodeEntitySpace"
        M["unzip app.ipa"]
        N["otool -l LC_ENCRYPTION_INFO"]
        O["class-dump Payload/App.app/App"]
        P["codesign -d --entitlements :- Payload/App.app"]
    end
    I --> M
    J --> N
    K --> O
    L --> P
```
*Sources: [skills/reverse-engineering/references/ios.md:16-75]*

---

## Dynamic Analysis and Instrumentation (Frida)

Runtime inspection bypasses static obfuscation and encryption constraints by hooking methods in memory on controlled physical or emulated devices [skills/reverse-engineering/references/android.md:102-107](), [skills/reverse-engineering/references/ios.md:82-87]().

### Android Frida Hooking Pattern

```javascript
Java.perform(function () {
  var CryptoClass = Java.use('com.example.Crypto');
  CryptoClass.decrypt.overload('[B').implementation = function (byteArrayInput) {
    var decryptedResult = this.decrypt(byteArrayInput);
    console.log('[decrypt output] ->', decryptedResult);
    return decryptedResult;
  };
});
```

### iOS Frida Hooking Pattern

```javascript
var loginManagerMethod = ObjC.classes.LoginManager['- validateToken:'];
Interceptor.attach(loginManagerMethod.implementation, {
  onEnter: function (args) {
    console.log('token argument =', new ObjC.Object(args[2]).toString());
  }
});
```

*Sources: [skills/reverse-engineering/references/android.md:102-125]*, [skills/reverse-engineering/references/ios.md:82-94]*

---

# Page: Web, Frameworks and Packagers

# Web, Frameworks and Packagers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/frameworks-packagers.md](skills/reverse-engineering/references/frameworks-packagers.md)
- [skills/reverse-engineering/references/js-electron-wasm.md](skills/reverse-engineering/references/js-electron-wasm.md)
- [skills/reverse-engineering/references/web-apis-protocols.md](skills/reverse-engineering/references/web-apis-protocols.md)

</details>



Many applications are not packaged as standalone native binaries in the traditional sense. Instead, they consist of a generic runtime container (such as Electron, the Flutter engine, Unity player, Python interpreter, or Node.js) paired with a separate container or archive holding the application's actual logic. Disassembling the runtime directly wastes analysis time; the correct workflow is to identify the container format, extract it, and apply specialized tooling matched to that format. 

This page covers framework identification, packaged scripting runtimes, compiled languages with unique structuring, installers, JavaScript/Electron/WebAssembly bundles, and network protocol analysis as detailed in the skill reference libraries [skills/reverse-engineering/references/frameworks-packagers.md:1-113](), [skills/reverse-engineering/references/js-electron-wasm.md:1-111](), and [skills/reverse-engineering/references/web-apis-protocols.md:1-120]().

---

## 1. Mobile Cross-Platform and Game Engine Frameworks

Cross-platform mobile frameworks and game engines bundle application business logic into non-standard assets or compiled byte structures executed by native wrappers [skills/reverse-engineering/references/frameworks-packagers.md:3-8]().

### Mobile Cross-Platform Mapping
* **Flutter**: Dart AOT snapshots reside in `lib/<abi>/libapp.so` on Android or `App.framework/App` on iOS. The accompanying `libflutter.so` is merely the runtime engine [skills/reverse-engineering/references/frameworks-packagers.md:22](). Recovery utilizes `blutter` for class/function reconstruction, followed by Ghidra analysis on `libapp.so` [skills/reverse-engineering/references/frameworks-packagers.md:22]().
* **React Native**: JavaScript bundles are stored at `assets/index.android.bundle` or `main.jsbundle` [skills/reverse-engineering/references/frameworks-packagers.md:23](). Hermes bytecode (identified by magic bytes `c6 1f bc 03`) requires `hermes-dec` for disassembly and decompilation [skills/reverse-engineering/references/frameworks-packagers.md:23]().
* **Xamarin / .NET MAUI**: .NET assemblies are packed into APK `assemblies/` directories, assembly store `.blob` files, or `libassemblies.*.blob.so` [skills/reverse-engineering/references/frameworks-packagers.md:24](). Unpacking requires assembly-store extractors before inspection with ILSpy [skills/reverse-engineering/references/frameworks-packagers.md:24]().
* **Cordova / Capacitor / Ionic**: Standard web applications operating under `assets/www/` or `assets/public/` [skills/reverse-engineering/references/frameworks-packagers.md:25]().

### Game Engine Mapping
* **Unity (Mono)**: Logic resides in `*_Data/Managed/Assembly-CSharp.dll` and companion DLLs, inspectable directly via ILSpy [skills/reverse-engineering/references/frameworks-packagers.md:43]().
* **Unity (IL2CPP)**: C# code compiles to native libraries (`GameAssembly.dll` or `libil2cpp.so`) paired with `global-metadata.dat` [skills/reverse-engineering/references/frameworks-packagers.md:44](). Tools like `Il2CppDumper` or `Cpp2IL` parse type and method names from the metadata, feeding generated symbols into Ghidra [skills/reverse-engineering/references/frameworks-packagers.md:44]().
* **Godot**: Game packages use the `.pck` format (standalone or appended to the executable), unpacked via `GDRE Tools` to recover GDScript [skills/reverse-engineering/references/frameworks-packagers.md:45]().
* **Unreal**: Native code executes within the primary binary, while assets reside in `.pak` or `.utoc` containers [skills/reverse-engineering/references/frameworks-packagers.md:46](). Unreal reflection names survive in binary strings, allowing Ghidra analysis alongside asset extraction via `FModel` or `UE Viewer` [skills/reverse-engineering/references/frameworks-packagers.md:46]().

```mermaid
graph TD
    A["TargetDirectory"] --> B["scripts/app_inspect.py"]
    B --> C{EngineFingerprint}
    C -->|Flutter| D["blutter / libapp.so"]
    C -->|UnityMono| E["Assembly-CSharp.dll"]
    C -->|UnityIL2CPP| F["global-metadata.dat / Il2CppDumper"]
    C -->|Godot| G[".pck / GDRETools"]
    C -->|Unreal| H[".pak / utoc / Ghidra"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [skills/reverse-engineering/references/frameworks-packagers.md:1-113]()

---

## 2. Packaged Scripting Runtimes and Compiled Languages

Applications built with interpreted or managed languages use specialized bundlers to package source code or bytecode alongside a runtime interpreter [skills/reverse-engineering/references/frameworks-packagers.md:51-83]().

### Scripting Runtimes
* **PyInstaller**: Executes via a bootloader paired with an archive of `.pyc` files [skills/reverse-engineering/references/frameworks-packagers.md:53](). Extraction uses `pyinstxtractor-ng`, followed by bytecode decompilation via `pycdc` or disassembly using `python3 -m dis` [skills/reverse-engineering/references/frameworks-packagers.md:54-57]().
* **Nuitka**: Compiles Python directly to C native modules; analysis proceeds as standard native binary inspection while constant and module names remain exposed as strings [skills/reverse-engineering/references/frameworks-packagers.md:58-59]().
* **Node.js SEA / pkg / nexe**: Packages JavaScript inside a native launcher [skills/reverse-engineering/references/frameworks-packagers.md:62](). Single Executable Applications (SEA) store payloads in `NODE_SEA_BLOB` sections, whereas `pkg` appends a virtual filesystem blob [skills/reverse-engineering/references/frameworks-packagers.md:63]().

### Compiled Structures with Metadata
* **Go**: Large static binaries containing complete runtime metadata [skills/reverse-engineering/references/frameworks-packagers.md:71](). Ghidra 11+ natively recovers function names and types; stripped binaries benefit from `GoReSym` for symbol extraction and build info retrieval [skills/reverse-engineering/references/frameworks-packagers.md:71-72]().
* **Rust**: Relies on heavy inlining and monomorphized generics [skills/reverse-engineering/references/frameworks-packagers.md:74](). Symbol demangling via `rustfilt` and inspection of panic strings (`/rustc/<hash>/...`) expose internal crate layouts [skills/reverse-engineering/references/frameworks-packagers.md:74-75]().
* **GraalVM native-image**: Ahead-of-time compiled Java lacking standard bytecode, requiring native analysis while class names persist in metadata strings [skills/reverse-engineering/references/frameworks-packagers.md:78-79]().

Sources: [skills/reverse-engineering/references/frameworks-packagers.md:51-83]()

---

## 3. Installers and OS Packages

Installers and system packages must be extracted without executing their internal setup scripts to prevent unintended host modification [skills/reverse-engineering/references/frameworks-packagers.md:86-88]().

| Format | Extraction Tooling & Command |
| :--- | :--- |
| **NSIS (Nullsoft)** | `7z x setup.exe -oout/` [skills/reverse-engineering/references/frameworks-packagers.md:91]() |
| **Inno Setup** | `innoextract -d out/ setup.exe` [skills/reverse-engineering/references/frameworks-packagers.md:92]() |
| **MSI** | `msiextract`, `lessmsi`, or `7z x` [skills/reverse-engineering/references/frameworks-packagers.md:93]() |
| **AppImage** | Identify SquashFS offset via `binwalk`, then `unsquashfs -o <offset>` (avoid executing with `--appimage-extract` on untrusted payloads) [skills/reverse-engineering/references/frameworks-packagers.md:99]() |
| **macOS DMG / PKG** | `7z x` for `.dmg`; `pkgutil --expand-full` or `xar -xf` plus payload extraction for `.pkg` [skills/reverse-engineering/references/frameworks-packagers.md:100]() |
| **Browser Extension** | Unzip `.crx`/`.xpi` archives (ignoring CRX headers) to inspect `manifest.json` and scripts [skills/reverse-engineering/references/frameworks-packagers.md:101]() |

Sources: [skills/reverse-engineering/references/frameworks-packagers.md:84-105]()

---

## 4. JavaScript, Electron, and WebAssembly

Applications built on web technologies concentrate logic in textual or portable bytecode targets [skills/reverse-engineering/references/js-electron-wasm.md:1-5]().

### Bundled JavaScript and Source Maps
Production web and Node applications ship as minified bundles generated by bundlers like Webpack, Rollup, or Vite [skills/reverse-engineering/references/js-electron-wasm.md:16](). Formatting is restored using code reflow tools:
```bash
npx prettier --write bundle.js
npx js-beautify bundle.js
```
Analysts should always verify the presence of accompanying source maps (`.map` files or `//# sourceMappingURL=` comments) which map minified bundles back to the original source tree [skills/reverse-engineering/references/js-electron-wasm.md:35-37](). Source-map-explorer or unpacker utilities reconstruct the full source directory structure [skills/reverse-engineering/references/js-electron-wasm.md:41]().

### Electron Application Architecture
Electron packages Chromium and Node.js into a desktop container where application code resides within an unencrypted `app.asar` archive located under `resources/` [skills/reverse-engineering/references/js-electron-wasm.md:48-52]().
```bash
npx @electron/asar list app.asar
npx @electron/asar extract app.asar app_src/
```
Analysis of `app_src/` divides into three primary compartments:
1. **Main Process**: Full Node.js and operating system access (filesystem, child processes, native addons) [skills/reverse-engineering/references/js-electron-wasm.md:59-62]().
2. **Renderer Process**: User interface runtime [skills/reverse-engineering/references/js-electron-wasm.md:62]().
3. **Preload Scripts**: The bridge managing IPC communication via `contextBridge` [skills/reverse-engineering/references/js-electron-wasm.md:62]().

### WebAssembly (WASM)
Portable stack-machine bytecode modules are translated to text format (WAT) or pseudo-C using the WebAssembly Binary Toolkit (wabt) [skills/reverse-engineering/references/js-electron-wasm.md:80-88]().
```bash
wasm2wat module.wasm -o module.wat
wasm-objdump -x module.wasm
wasm-decompile module.wasm
```
Imports and exports define the module's interface with the JavaScript host environment, while data sections expose strings, panic messages, and embedded symbols [skills/reverse-engineering/references/js-electron-wasm.md:91-96]().

```mermaid
graph TD
    A["ElectronOrWebTarget"] --> B[".asarArchiveOrWasmBinary"]
    B -->|Electron ASAR| C["npx @electron/asar extract"]
    B -->|WebAssembly| D["wasm2wat / wasm-decompile"]
    C --> E["MainProcess / Renderer / Preload"]
    D --> F["ImportsExportsAndDataSections"]
    E --> G["ChromeDevToolsInspection"]
    F --> G

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [skills/reverse-engineering/references/js-electron-wasm.md:1-111]()

---

## 5. Network Protocols and App APIs

Reverse engineering network communication follows a capture, analyze, and reproduce workflow across HTTP(S) APIs, WebSockets, gRPC, and custom binary protocols [skills/reverse-engineering/references/web-apis-protocols.md:1-7]().

### HTTP(S) Interception
Intercepting proxies decrypt TLS by injecting a custom root CA certificate trusted by the test device [skills/reverse-engineering/references/web-apis-protocols.md:19-21]().
* **mitmproxy**: Default scriptable proxy supporting TUI or web UI modes (`mitmweb`), featuring Python addon scripting for flow modification [skills/reverse-engineering/references/web-apis-protocols.md:23-30]().
* **Burp Suite**: Standard intercepting suite providing Repeater, Intruder, and Decoder modules for manual endpoint probing [skills/reverse-engineering/references/web-apis-protocols.md:31-33]().

### Certificate Pinning Bypass
Pinned applications reject custom proxy CAs [skills/reverse-engineering/references/web-apis-protocols.md:41](). Authorized testing environments bypass pinning via Frida instrumentation scripts or `objection` (`disable pinning`) [skills/reverse-engineering/references/web-apis-protocols.md:42-44](). On Android 7+, user-added CAs require modification of the application's `networkSecurityConfig` [skills/reverse-engineering/references/web-apis-protocols.md:45-47]().

### Protocol Decoding and Replay
* **Protobuf**: When `.proto` schema definitions are absent, raw wire formats are decoded using `protoc --decode_raw` to infer field numbers and data types [skills/reverse-engineering/references/web-apis-protocols.md:66-68]().
* **Custom Binary Framing**: Analyzed by identifying length prefixes or framing delimiters, observing state transitions when altering individual input parameters, and cross-referencing serializers in client code [skills/reverse-engineering/references/web-apis-protocols.md:83-93]().
* **Replication**: Captured HTTP flows exported as HAR records are converted to reproducible `curl` commands or scripted HTTP client requests [skills/reverse-engineering/references/web-apis-protocols.md:72-73, 98-105]().

Sources: [skills/reverse-engineering/references/web-apis-protocols.md:1-120]()

---

# Page: Firmware and Embedded

# Firmware and Embedded

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/firmware-embedded.md](skills/reverse-engineering/references/firmware-embedded.md)
- [skills/reverse-engineering/references/tools.md](skills/reverse-engineering/references/tools.md)

</details>



## Purpose and Scope
This page details the firmware and embedded systems analysis workflows packaged within the `claude-reverse-engineering-skill` repository. Firmware images are typically packed binary blobs containing a bootloader, one or more kernels, and filesystem payloads that may be compressed or cryptographically signed. The operational scope covers carving blobs, extracting root filesystems, inspecting configuration and binary assets, analyzing bare-metal microcontrollers without filesystems, and orchestrating emulation workflows. All operations treat firmware images as untrusted data.

Sources: `skills/reverse-engineering/references/firmware-embedded.md:1-27`

---

## Image Acquisition and Untrusted Isolation
Before extraction begins, firmware images must be sourced legitimately and isolated to prevent host contamination. 

### Acquisition Vectors
- **Vendor Update Files**: Official distribution binaries or update packages downloaded from vendor portals.
- **Flash Dumps**: Raw binary dumps acquired via SPI, NAND, or eMMC programmers, or extracted over debug interfaces on hardware owned by the analyst.
- **Installer Extraction**: Payloads extracted from vendor update applications or flasher utilities.

### Isolation Protocol
Treat every firmware file as untrusted data. Operations must initialize a fresh empty directory, parse artifacts without executing them, and execute extraction tools by passing the target file as an explicit argument rather than changing directories into an extracted path.

Sources: `skills/reverse-engineering/references/firmware-embedded.md:17-27`

---

## Carving, Signatures, and Entropy
Firmware analysis begins by scanning for known magic bytes, signatures, and entropy distributions to isolate compressed or encrypted partitions.

### Extraction Tools
- `binwalk`: Signature scanning (`binwalk firmware.bin`), standard extraction (`binwalk -e firmware.bin`), and recursive "matryoshka" extraction (`binwalk -Me firmware.bin`) [skills/reverse-engineering/references/firmware-embedded.md:31-35].
- `unblob`: A modern, robust extractor providing broad format support and secure handling (`unblob -e out/ firmware.bin`) [skills/reverse-engineering/references/firmware-embedded.md:37-41].
- **Entropy Analysis**: Evaluated via triage scripts or `binwalk -E` to identify compressed or encrypted regions. High entropy across an entire image with no recognizable headers indicates encryption or signing, requiring access to the bootloader, decryption headers, or unencrypted update flashing utilities [skills/reverse-engineering/references/firmware-embedded.md:43-47].

### Diagram: Firmware Extraction and Analysis Pipeline
```mermaid
graph TD
    A["FirmwareBlob: firmware.bin"] --> B["SignatureScan: binwalk firmware.bin"]
    B --> C["RecursiveExtract: binwalk -Me firmware.bin"]
    C --> D["ModernExtractor: unblob -e out/ firmware.bin"]
    D --> E["EntropyCheck: binwalk -E"]
    E --> F["ExtractedFilesystemDir: _firmware.bin.extracted/"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `skills/reverse-engineering/references/firmware-embedded.md:29-48`, `skills/reverse-engineering/references/tools.md:25`

---

## Filesystem Taxonomy and Extraction
Extracted firmware partitions reveal distinct filesystem formats, each requiring specialized extraction utilities:

| Filesystem Type | Signature / Identifiers | Extraction Utility / Method |
| --------------- | ----------------------- | --------------------------- |
| **SquashFS** | `hsqs`, `sqsh` | `unsquashfs` (or handled automatically by `binwalk`/`unblob`) [skills/reverse-engineering/references/firmware-embedded.md:51-52] |
| **JFFS2 / UBIFS / YAFFS** | Raw flash layouts | `jefferson`, `ubi_reader`, or `unblob` [skills/reverse-engineering/references/firmware-embedded.md:53-54] |
| **CramFS / ext2-4 / FAT** | Standard layouts | Loop-mount read-only or extract with `debugfs`/`7z` [skills/reverse-engineering/references/firmware-embedded.md:55-56] |
| **CPIO / initramfs** | Linux kernel archives | `cpio -idmv` or extractor handling [skills/reverse-engineering/references/firmware-embedded.md:57-58] |

Sources: `skills/reverse-engineering/references/firmware-embedded.md:49-59`

---

## Root Filesystem Deep Dive
An unpacked Linux root filesystem provides immediate contextual intelligence prior to binary analysis:

- **`etc/`**: Service configurations, default credentials, startup scripts (`inittab`, `rcS`), and user databases (`passwd`, `shadow`) [skills/reverse-engineering/references/firmware-embedded.md:63-65].
- **`bin/`, `sbin/`, `usr/`**: BusyBox utilities and vendor daemons (web UI backends, update clients, protocol services). These are typically ELF binaries compiled for architectures like MIPS or ARM and are routed to `references/native-binaries.md` [skills/reverse-engineering/references/firmware-embedded.md:66-69].
- **`www/`, `htdocs/`**: Web interfaces containing CGI scripts and binaries [skills/reverse-engineering/references/firmware-embedded.md:70-71].
- **Architecture Identification**: Running `file` against extracted binaries determines target instruction sets (MIPS, ARM, etc.), informing disassembler configuration (Ghidra) and emulation selection (`qemu-user` or full-system QEMU) [skills/reverse-engineering/references/firmware-embedded.md:75-77].

Sources: `skills/reverse-engineering/references/firmware-embedded.md:60-78`

---

## Bare-Metal and RTOS Image Analysis
Microcontroller firmware often lacks a filesystem, appearing as a flat binary blob with moderate entropy.

### Analysis Workflow
1. **Determine Architecture and Load Address**: Consult datasheets, vendor tools, or infer from the vector table and reset handler [skills/reverse-engineering/references/firmware-embedded.md:83-86].
2. **Ghidra Configuration**: Import as a raw binary, select the processor architecture (e.g., ARM Cortex-M), specify the base load address, and point the disassembler at the reset vector [skills/reverse-engineering/references/firmware-embedded.md:87-89].
3. **Peripheral Mapping**: Identify memory-mapped register addresses using chip datasheets to map hardware-driving code blocks [skills/reverse-engineering/references/firmware-embedded.md:90-91].

### Diagram: Bare-Metal Ghidra Import and Analysis Flow
```mermaid
graph TD
    A["RawBlob: firmware.bin"] --> B["GhidraImport: RawBinary"]
    B --> C["ProcessorConfig: ARMCortexM"]
    C --> D["BaseAddressResolution: LoadAddress"]
    D --> E["VectorTableAnalysis: ResetHandler"]
    E --> F["DecompileExport: DecompileExport.java"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `skills/reverse-engineering/references/firmware-embedded.md:79-92`, `skills/reverse-engineering/references/tools.md:36-42`

---

## Hardware Interfaces and Common Recipes
Physical debugging and extraction interfaces provide physical context for authorized hardware targets:

- **UART**: Serial console access, frequently exposing root shells or bootloader command prompts [skills/reverse-engineering/references/firmware-embedded.md:95-96].
- **JTAG / SWD**: Debugging, flashing, and execution halting driven via OpenOCD [skills/reverse-engineering/references/firmware-embedded.md:97].

### Common Operational Recipes
- **Filesystem Inventory**: Run `binwalk -Me` or `unblob` to unpack partitions, then inventory `etc/`, `bin/`, and `www/` [skills/reverse-engineering/references/firmware-embedded.md:103-104].
- **Web Backend Extraction**: Inspect `www/` and `htdocs/` CGI binaries as native ELF targets [skills/reverse-engineering/references/firmware-embedded.md:105-106].
- **Credential Harvesting**: Execute string extraction and regular expression searches across extracted configuration files and binaries [skills/reverse-engineering/references/firmware-embedded.md:107-108].
- **Bare-Metal Bootstrapping**: Load flat binaries into Ghidra at the correct base address, beginning analysis from the vector table [skills/reverse-engineering/references/firmware-embedded.md:109-110].

Sources: `skills/reverse-engineering/references/firmware-embedded.md:93-111`

---

# Page: Dynamic Analysis, Malware and Diffing

# Dynamic Analysis, Malware and Diffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/diffing.md](skills/reverse-engineering/references/diffing.md)
- [skills/reverse-engineering/references/dynamic-analysis.md](skills/reverse-engineering/references/dynamic-analysis.md)
- [skills/reverse-engineering/references/malware-analysis.md](skills/reverse-engineering/references/malware-analysis.md)

</details>



This page details the execution of dynamic analysis under strict virtual machine isolation, the static and behavioral triage of malware samples along with YARA rule generation, and the strategies for binary version diffing. These methodologies correspond to the reference playbooks utilized by the RE Agent Skill framework [skills/reverse-engineering/references/dynamic-analysis.md:1-6, skills/reverse-engineering/references/malware-analysis.md:1-18, skills/reverse-engineering/references/diffing.md:1-15]().

---

## 1. Dynamic Analysis and VM Isolation

Dynamic analysis involves executing targets while observing system calls, memory alterations, and control flow via debuggers, tracers, and hooks. Because execution introduces severe host risk when handling unknown or malicious samples, isolation is enforced prior to running any instrumentation [skills/reverse-engineering/references/dynamic-analysis.md:1-6].

### Isolation Enforcements
- **Virtualization Environment**: Malware samples are executed exclusively inside disposable virtual machines (such as REMnux for Linux or FLARE-VM for Windows) equipped with clean snapshots that are reverted post-execution [skills/reverse-engineering/references/dynamic-analysis.md:23-27]. Containers are explicitly restricted to CTF binaries or locally built artifacts due to shared host kernel vulnerabilities [skills/reverse-engineering/references/dynamic-analysis.md:25-27].
- **Network and Peripheral Lockdown**: Side doors such as shared folders, clipboards, drag-and-drop, and USB passthrough are disabled [skills/reverse-engineering/references/dynamic-analysis.md:28-29]. Networking is configured as host-only or internal, routing through simulated internet environments (`FakeNet-NG` or `INetSim`) to capture Command-and-Control (C2) behavior safely [skills/reverse-engineering/references/dynamic-analysis.md:29-39].
- **Interpreter Guarding**: Python-based scripts that interface with external samples must be invoked with the isolated flag `python3 -I` to prevent malicious local script hijacking via injected modules like `json.py` or `os.py` [skills/reverse-engineering/references/dynamic-analysis.md:43-46].

### Frida Instrumentation & Frida 17+ API Migration
Frida injects a GumJS JavaScript engine into target processes to hook native, Android, or iOS functions [skills/reverse-engineering/references/dynamic-analysis.md:65-69]. When spawning or attaching via CLI, non-interactive execution requires the quiet flag `-q` combined with a timeout `-t` to prevent agent shell hangs [skills/reverse-engineering/references/dynamic-analysis.md:78-82].

Frida 17 removed legacy static helpers; scripts must use updated runtime accessors:
- Export resolution: `Module.getGlobalExportByName('open')` or `Process.getModuleByName('libc.so').getExportByName('open')` [skills/reverse-engineering/references/dynamic-analysis.md:101-103].
- Base address lookup: `Process.getModuleByName('libc.so').base` [skills/reverse-engineering/references/dynamic-analysis.md:104].
- Memory reads/writes: `ptr.readU32()` and `ptr.writeU32(v)` [skills/reverse-engineering/references/dynamic-analysis.md:105].

```
Diagram: Dynamic Analysis and Frida Hooking Architecture
```
```mermaid
graph TD
    HostAgent["AgentShell"] -->|Executes| PythonCmd["python3 -I script.py"]
    PythonCmd -->|Spawns with Timeout| FridaCLI["frida -f ./target -l hook.js -q -t 30"]
    FridaCLI -->|Injects Engine| GumJSRuntime["GumJS Runtime"]
    GumJSRuntime -->|Resolves Export| FridaAPI["Process.getModuleByName()"]
    FridaAPI -->|Attaches Interceptor| TargetBinary["Target Native Process"]
    TargetBinary -->|Triggers Hook| InterceptorCallback["Interceptor.attach(onEnter/onLeave)"]
    InterceptorCallback -->|Logs Data| LogFile["hook.log"]
```

Sources: `skills/reverse-engineering/references/dynamic-analysis.md:1-137`

---

## 2. Malware Triage, Capability Mapping, and YARA Generation

Malware analysis aims to extract Indicators of Compromise (IOCs), identify capabilities, and document behaviors for defensive containment [skills/reverse-engineering/references/malware-analysis.md:1-7].

### Static Triage Sequence
Analysis follows an ordered pipeline from low-cost file identification to capability mapping:
1. **Hashes and Triage Script**: Compute SHA-256 and run triage automation to assess file format, entropy, and compiler fingerprints [skills/reverse-engineering/references/malware-analysis.md:21, 37].
2. **Compiler/Packer Detection**: Use Detect It Easy (`diec`) to locate protectors or packed headers [skills/reverse-engineering/references/malware-analysis.md:38].
3. **Capability Mapping**: Run `capa` to map functions against MITRE ATT&CK techniques (e.g., encryption, network communication, persistence mechanisms) [skills/reverse-engineering/references/malware-analysis.md:39, 45-47].
4. **Obfuscated String Recovery**: Run `FLOSS` to uncover stack strings and runtime-decoded XOR/Base64 strings missed by standard string utilities [skills/reverse-engineering/references/malware-analysis.md:40, 48-49].
5. **Pattern Matching**: Execute `yara` against known rule repositories [skills/reverse-engineering/references/malware-analysis.md:41].

### Configuration Extraction and YARA Rules
Malware frequently embeds encrypted or encoded configuration payloads (server addresses, campaign IDs, sleep intervals) [skills/reverse-engineering/references/malware-analysis.md:89-93]. Analysts isolate decryption routines via `capa` cross-references, extract keys, and construct deterministic YARA detection rules targeting byte patterns and structural constants rather than volatile hashes [skills/reverse-engineering/references/malware-analysis.md:95-107].

```
Diagram: Malware Triage and Capability Pipeline
```
```mermaid
graph TD
    SampleBin["sample.bin"] -->|Hashed & Triage| TriagePy["triage.py"]
    SampleBin -->|Identifies Packer| DiecTool["diec"]
    SampleBin -->|Maps ATT&CK| CapaTool["capa"]
    SampleBin -->|Decodes Stack Strings| FlossTool["FLOSS"]
    SampleBin -->|Matches Rules| YaraEngine["yara"]
    CapaTool -->|Outputs Capabilities| CapabilitySummary["Behavior Summary"]
    FlossTool -->|Outputs Strings| DecodedStrings["URLs and Commands"]
    CapabilitySummary -->|Informs| YaraRule["YARA Rule Construction"]
    DecodedStrings -->|Informs| YaraRule
    YaraRule -->|Validates Against Clean Set| System32Check["yara -r rule.yar System32"]
```

Sources: `skills/reverse-engineering/references/malware-analysis.md:1-151`

---

## 3. Binary Version Comparison (Diffing)

Comparing two builds of a program isolates functional changes, security patches, or regression causes significantly faster than analyzing a binary from scratch [skills/reverse-engineering/references/diffing.md:1-8].

### Diffing Granularity Levels
1. **Files**: Compare file hashes and inventory members within packages [skills/reverse-engineering/references/diffing.md:22].
2. **Metadata**: Evaluate version information, imports, exports, sections, and string tables using tools like `rz-diff` or `triage.py` JSON exports [skills/reverse-engineering/references/diffing.md:23, 28-32].
3. **Functions**: Pair functions across builds via call graphs, structural constants, and similarity scoring (using BinDiff, Diaphora, or Ghidra Version Tracking) to handle address shifts [skills/reverse-engineering/references/diffing.md:37-47].
4. **Code**: Compare instruction-level differences or pseudocode within changed functions [skills/reverse-engineering/references/diffing.md:25].

### Headless and Managed Diffing Workflows
- **Native Binaries (Headless)**: Export both builds using `scripts/ghidra/DecompileExport.java`, then compare generated text outputs. Functions are matched via internal strings and imported calls rather than volatile symbols like `FUN_1400123a0` [skills/reverse-engineering/references/diffing.md:54-57].
- **Managed Code and Scripts**: Decompile both versions into source representations (`jadx` for Android DEX/APK, `ilspycmd` for .NET) and utilize standard text-based diffing (`git diff --no-index`) to locate modified classes [skills/reverse-engineering/references/diffing.md:64-75].

Sources: `skills/reverse-engineering/references/diffing.md:1-100`

---

# Page: MCP Server Integrations

# MCP Server Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/references/mcp-servers.md](skills/reverse-engineering/references/mcp-servers.md)
- [skills/reverse-engineering/scripts/ghidra/DecompileExport.java](skills/reverse-engineering/scripts/ghidra/DecompileExport.java)
- [skills/reverse-engineering/scripts/ghidra/decompile_export.py](skills/reverse-engineering/scripts/ghidra/decompile_export.py)

</details>



## Purpose and Scope

This section details Model Context Protocol (MCP) server integrations within the reverse engineering agent skill framework. When an MCP server is connected to the session, the AI agent interfaces directly with disassemblers and decompilers (such as Ghidra, IDA Pro, Hopper, radare2, and jadx) rather than relying on batch file exports [skills/reverse-engineering/references/mcp-servers.md:3-9](). This document inventories available RE MCP servers, contrasts interactive MCP workflows with headless batch exports, and outlines fallback strategies when an MCP server is absent.

Sources: `[skills/reverse-engineering/references/mcp-servers.md:1-15]()`

---

## Available RE MCP Servers (Late 2026 Landscape)

The reverse engineering ecosystem provides several specialized MCP servers and persistent command-line interfaces. Agents inspect available tools upon session initialization to determine if native disassembler tools are namespace-routed [skills/reverse-engineering/references/mcp-servers.md:11-13]().

### Multi-Tool Frameworks
* **rea** (`morluto`): A unified MCP server and CLI operating over Hopper, Ghidra, or IDA Pro. Includes native parsers for Go, Rust, .NET, Flutter, and JavaScript/Electron binaries [skills/reverse-engineering/references/mcp-servers.md:21-24](). Setup is executed via `npx rea-agents setup` [skills/reverse-engineering/references/mcp-servers.md:24]().

### Ghidra Ecosystem
* **GhidraMCP** (`LaurieWired`): A Ghidra plugin exposing an MCP server enabling function decompilation, symbol renaming, cross-reference (xref) listing, and analysis control [skills/reverse-engineering/references/mcp-servers.md:28-31]().
* **re-mcp** (`jtsylve`): A headless server implementation combining Ghidra (via PyGhidra) and IDA Pro (via `idalib`) under a unified tool interface for environments lacking a GUI [skills/reverse-engineering/references/mcp-servers.md:32-34]().
* **ReVa** (`cyberkaida`): A Ghidra extension optimized for LLM token context limits, bundling small tool outputs with immediate context (such as xrefs alongside decompilation blocks) [skills/reverse-engineering/references/mcp-servers.md:35-38]().
* **ghidra-cli** (`akiselev`): A persistent command-line utility (non-MCP) written in Rust (`cargo install`) that maintains a loaded Ghidra database between invocations, preventing re-analysis overhead during interactive sessions [skills/reverse-engineering/references/mcp-servers.md:40-45]().

### IDA Pro and Disassemblers
* **Official Hex-Rays IDA MCP Server**: Vendor-supported integration for licensed IDA Pro environments [skills/reverse-engineering/references/mcp-servers.md:47-49]().
* **ida-pro-mcp** (`mrexodia`): Community implementation bridging older workflows, transitioning toward official Hex-Rays support [skills/reverse-engineering/references/mcp-servers.md:50-51]().
* **radare2-mcp**: Official and community (`dnakov/radare2-mcp`) stdio-based MCP servers exposing radare2/rizin primitives [skills/reverse-engineering/references/mcp-servers.md:53-56]().

### Android and Managed Bytecode
* **jadx-ai-mcp + jadx-mcp-server** ("Zin MCP Suite" by `zinja-coder`): A modified `jadx-gui` paired with a Python MCP server, allowing live queries of classes, methods, Smali representations, Android manifests, and resource values alongside APKTool integration [skills/reverse-engineering/references/mcp-servers.md:58-61]().

```mermaid
graph TD
    A["AgentSession"] --> B["ToolDiscovery"]
    B --> C{"MCP Server Available?"}
    C -->|Yes| D["Route to MCP Namespace"]
    C -->|No| E["Fallback to CLI / Headless Scripts"]
    
    D --> F["rea (morluto)"]
    D --> G["GhidraMCP (LaurieWired)"]
    D --> H["ReVa (cyberkaida)"]
    D --> I["Zin MCP Suite (jadx-ai-mcp)"]
    
    E --> J["DecompileExport.java"]
    E --> K["decompile_export.py"]
```
Sources: `[skills/reverse-engineering/references/mcp-servers.md:15-62]()`

---

## Agent Strategy: MCP vs. Headless Export

When an MCP server is active, agents avoid batch-exporting entire binaries. Instead, they interact with the target database iteratively, matching human analyst workflows [skills/reverse-engineering/references/mcp-servers.md:7-9]().

### Iterative Query Pattern over MCP
1. **Orientation**: Query program metadata, import tables, and string references using server-native listing tools [skills/reverse-engineering/references/mcp-servers.md:65-66]().
2. **On-Demand Decompilation**: Request single functions of interest rather than dumping complete binary files, preserving context window capacity [skills/reverse-engineering/references/mcp-servers.md:67-69]().
3. **Database Mutation**: Rename functions and variables as hypotheses are validated; changes persist within the underlying disassembler database [skills/reverse-engineering/references/mcp-servers.md:70-71]().
4. **Xref Pivoting**: Traverse caller and callee graphs explicitly (`who calls this`, `what does this reference`) rather than reading linear disassembly blocks [skills/reverse-engineering/references/mcp-servers.md:72-73]().

### Fallback: Headless Export Mechanism
When no MCP server is present, the skill relies on bundled scripts (`scripts/ghidra/DecompileExport.java` and `scripts/ghidra/decompile_export.py`) to process binaries via Ghidra's headless analyzer [skills/reverse-engineering/references/mcp-servers.md:77-83](). These scripts generate a structural program map (`API_GROUPS` matching network, crypto, process execution, file I/O, registry, dynamic loading, and memory injection) alongside filtered C code exports [skills/reverse-engineering/scripts/ghidra/DecompileExport.java:56-138]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["AnalyzeTargetBinary"]
        T2["IdentifyCryptoRoutines"]
        T3["MutateSymbolNames"]
    end

    subgraph "CodeEntitySpace"
        E1["DecompileExport.java"]
        E2["DecompInterface"]
        E3["FunctionManager"]
        E4["GhidraScript"]
        E5["GhidraMCPPlugin"]
    end

    T1 -->|HeadlessMode| E1
    E1 --> E4
    E4 --> E2
    E4 --> E3
    
    T2 -->|InteractiveMCP| E5
    T3 -->|DatabaseUpdate| E5
```
Sources: `[skills/reverse-engineering/references/mcp-servers.md:63-88]`, `[skills/reverse-engineering/scripts/ghidra/DecompileExport.java:37-51]()`

---

# Page: Quality Assurance

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [evals/README.md](evals/README.md)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



The `claude-reverse-engineering-skill` repository maintains correctness, platform portability, and behavioral safety through a strict quality assurance framework. This framework consists of a dependency-free test runner, a multi-platform continuous integration (CI) workflow, and dual evaluation sets for prompt triggering and policy enforcement. 

For deep technical details on individual components, refer to the child pages:
- Test routines and synthetic fixtures: [Test Suite (tests/test_scripts.py)](#5.1)
- CI jobs, matrix execution, and pinned integrations: [CI: validate.yml](#5.2)
- Prompt optimization and behavioral evaluation scopes: [Evals (trigger and behavioral)](#5.3)

```mermaid
graph TD
    sub-title1["QA Pipeline Architecture to Code Mapping"]
    sub-title1 --- A[""Dependency-Free Test Suite""] --> B[""tests/test_scripts.py:1-58""]
    sub-title1 --- C[""Multi-Platform CI Matrix""] --> D["".github/workflows/validate.yml:1-37""]
    sub-title1 --- E[""Pinned Ghidra Headless Job""] --> F["".github/workflows/validate.yml:78-140""]
    sub-title1 --- G[""Eval Behavioral Sets""] --> H[""evals/README.md:1-21""]

    style sub-title1 fill:none,stroke:none
```
Sources: [tests/test_scripts.py:1-58](), [.github/workflows/validate.yml:1-140](), [evals/README.md:1-21]()

---

## 5.1 Test Suite (`tests/test_scripts.py`)

The test suite is designed to run with plain CPython (`python tests/test_scripts.py`) without requiring third-party testing frameworks or external packages [tests/test_scripts.py:1-9](). It compiles all bundled Python scripts to verify syntax, executes triage routines against synthetic binary fixtures (such as custom PE and ELF headers), and enforces safety bounds against hanging processes using isolated subprocesses [tests/test_scripts.py:49-58]().

For detailed routines, synthetic fixture generation, robustness/hostile-input handling, and structure checks, see [Test Suite (tests/test_scripts.py)](#5.1).

Sources: [tests/test_scripts.py:1-156]()

---

## 5.2 CI: `validate.yml`

Continuous integration is handled via GitHub Actions in `.github/workflows/validate.yml` [,.github/workflows/validate.yml:1-8](). The workflow executes matrix tests across multiple operating systems (Ubuntu, macOS, Windows) and Python versions [,.github/workflows/validate.yml:13-37](), lints frontmatter against the Agent Skills specification [,.github/workflows/validate.yml:38-74](), runs a pinned Ghidra headless integration job [,.github/workflows/validate.yml:78-140](), and validates the skill and plugin manifests [,.github/workflows/validate.yml:142-161]().

```mermaid
graph TD
    sub-title2["CI Validation Flow to Code Entities"]
    sub-title2 --- CI1[""Matrix Test Runner""] --> CI2["".github/workflows/validate.yml:13-37""]
    sub-title2 --- CI3[""Frontmatter Linter""] --> CI4["".github/workflows/validate.yml:38-74""]
    sub-title2 --- CI5[""Ghidra 12.1.4 Integration""] --> CI6["".github/workflows/validate.yml:78-140""]
    sub-title2 --- CI7[""Claude CLI Plugin Validator""] --> CI8["".github/workflows/validate.yml:142-161""]

    style sub-title2 fill:none,stroke:none
```
Sources: [.github/workflows/validate.yml:1-160]()

For detailed matrix definitions, checksum pinning rules, and validation steps, see [CI: validate.yml](#5.2).

---

## 5.3 Evals (Trigger and Behavioral)

Behavioral correctness and prompt triggering are governed by two evaluation sets located in the `evals/` directory:
- `trigger-evals.json`: Contains 38 realistic prompts balancing valid skill triggers against vocabulary near-misses [evals/README.md:1-9]().
- `evals.json`: Defines behavioral cases for scope policies (such as proceeding on safe binaries versus declining malware/aimbot modifications) [evals/README.md:10-21]().

For details on the description optimization sets, crackme test fixtures, and grading criteria, see [Evals (trigger and behavioral)](#5.3).

Sources: [evals/README.md:1-21]()

---

# Page: Test Suite (tests/test_scripts.py)

# Test Suite (tests/test_scripts.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_scripts.py](tests/test_scripts.py)

</details>



## Overview and Scope

The test suite implemented in `tests/test_scripts.py` serves as a dependency-free test runner and structure validator for the `claude-reverse-engineering-skill` repository `[tests/test_scripts.py:2-9]`. Designed to run via plain `python tests/test_scripts.py` without external frameworks like `pytest` or third-party packages, it guarantees out-of-the-box execution across any minimal CI runner or local environment `[tests/test_scripts.py:4-6]`. 

The test harness exercises bundled analysis scripts against synthesized binaries, validates manifest structures, checks version synchronizations, and enforces regression guards for previously audited flaws `[tests/test_scripts.py:5-6]`. Exit status is strictly binary: `0` indicates total success, while `1` signals one or more validation or assertion failures `[tests/test_scripts.py:8]`.

Sources: `[tests/test_scripts.py:1-9]`

---

## Test Harness Architecture and Execution Flow

The test script relies exclusively on Python standard library modules (`ast`, `json`, `os`, `plistlib`, `random`, `re`, `struct`, `subprocess`, `sys`, `tempfile`, `time`, `traceback`, `zipfile`) `[tests/test_scripts.py:12-25]`. Global tracking variables `_passed` and `_failures` accumulate test outcomes via the core assertion function `check()` `[tests/test_scripts.py:32-44]`.

```mermaid
graph TD
    sub51_Start["Entry Point: test_scripts.py"] --> sub51_TestCompile["test_compile()"]
    sub51_Start --> sub51_TestTriage["test_triage()"]
    sub51_TestCompile --> sub51_PyCompile["py_compile.compile()"]
    sub51_TestTriage --> sub51_MakePE["make_pe()"]
    sub51_TestTriage --> sub51_RunScript["run() with -I"]
    sub51_RunScript --> sub51_JLoad["jload() JSON Parser"]
    sub51_JLoad --> sub51_Check["check() Assertion"]
    sub51_Check --> sub51_Exit["Exit Code 0 or 1"]

    sub51_Start:::noColor
    sub51_TestCompile:::noColor
    sub51_TestTriage:::noColor
    sub51_PyCompile:::noColor
    sub51_MakePE:::noColor
    sub51_RunScript:::noColor
    sub51_JLoad:::noColor
    sub51_Check:::noColor
    sub51_Exit:::noColor

    classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Figure 5.1.1: Execution control flow mapping natural test phases to specific test harness functions.*

### Core Harness Functions
* `check(name, cond, detail="")`: Evaluates condition `cond`. On success, increments `_passed` and logs `ok`; on failure, appends formatted error strings to `_failures` and logs `FAIL` `[tests/test_scripts.py:36-44]`.
* `run(args, timeout=120, **kw)`: Executes bundled scripts using Python's executable with the `-I` (isolated mode) flag `[tests/test_scripts.py:49-58]`. Implements timeout protection, returning a synthetic `TIMEOUT_RC` (`124`) status code upon expiration to prevent test suite hangs `[tests/test_scripts.py:46, 55-57]`.
* `jload(out)`: Parses JSON string output from scripts, gracefully catching decoding errors (`ValueError`) to return a fallback dictionary containing raw diagnostic snippets rather than crashing the suite `[tests/test_scripts.py:60-67]`.

Sources: `[tests/test_scripts.py:12-67]`

---

## Compilation and Syntax Validation

The `test_compile()` routine walks through the skill script directory (`SCRIPTS`) to ensure all bundled Python modules byte-compile cleanly under the host Python environment `[tests/test_scripts.py:73-87]`.

```mermaid
graph TD
    sub51_TC["test_compile()"] --> sub51_Walk["os.walk(SCRIPTS)"]
    sub51_Walk --> sub51_Filter["Filter .py files"]
    sub51_Filter --> sub51_Compile["py_compile.compile()"]
    sub51_Compile --> sub51_Temp["TemporaryDirectory()"]
    sub51_Compile --> sub51_CheckResult{"Compilation Success?"}
    sub51_CheckResult -- "Yes" --> sub51_LogOk["check(compile..., True)"]
    sub51_CheckResult -- "No" --> sub51_LogFail["check(compile..., False, str(e))"]

    sub51_TC:::noColor
    sub51_Walk:::noColor
    sub51_Filter:::noColor
    sub51_Compile:::noColor
    sub51_Temp:::noColor
    sub51_CheckResult:::noColor
    sub51_LogOk:::noColor
    sub51_LogFail:::noColor

    classDef noColor fill:none,stroke:#000,stroke-width:1px;
```
*Figure 5.1.2: Bytecode compilation pipeline ensuring syntax validity across analysis scripts.*

To prevent pollution of the working repository with compiled artifacts, bytecode output is routed into a managed `tempfile.TemporaryDirectory()` `[tests/test_scripts.py:77]`. This check covers all utility scripts, including specialized Jython/CPython dual-compatible Ghidra headless scripts `[tests/test_scripts.py:73-75]`.

Sources: `[tests/test_scripts.py:73-87]`

---

## Triage Script Validation and Synthetic Fixtures

The `test_triage()` routine validates artifact detection, heuristic routing keys, hash generation, and regression guards using dynamically synthesized binary fixtures `[tests/test_scripts.py:120-156]`.

### Synthetic PE and ELF Generation
The test suite fabricates realistic binary structures in-memory to test specialized parsing paths without requiring bulky real-world binary assets:
* **ELF Binaries**: Synthesized with standard headers (`\x7fELF`), machine parameters, and architecture tags `[tests/test_scripts.py:130-135]`.
* **PE Binaries (`make_pe`)**: Constructs minimal valid PE32+ headers (`MZ`, COFF, and optional CLR data directories for managed .NET assemblies) `[tests/test_scripts.py:92-108]`.
* **Disambiguation Fixtures**: Crafts edge cases such as conflicting magic bytes (`CAFEBABE` distinguishing Java `.class` bytecodes from Mach-O fat binaries) and deep-payload payloads positioned past standard read windows `[tests/test_scripts.py:147-156]`.

### Regression Test Matrix
| Test Case | Target Artifact Pattern | Verified Behavior / Assertions | Source Line Range |
| :--- | :--- | :--- | :--- |
| **ELF Architecture Parsing** | `\x7fELF` header with AArch64 flags | `route_key == "native-elf"`, arch details resolved to AArch64, SHA-256 hash length verified. | `[tests/test_scripts.py:130-135]()` |
| **Managed .NET Detection** | PE header with valid CLR data directory | `route_key == "dotnet"` detected via CLR header inspection. | `[tests/test_scripts.py:140-141]()` |
| **Electron False-Positive Guard** | PE containing raw strings (`node_modules`, `electron`) without proper runtime markers | Asserts `"Electron app"` is absent from fingerprints, preventing false positives on generic node-related text. | `[tests/test_scripts.py:142-144]()` |
| **Electron True Marker** | PE containing `ELECTRON_RUN_AS_NODE` | Asserts `"Electron app"` is successfully detected in fingerprints. | `[tests/test_scripts.py:145-146]()` |
| **PyInstaller Deep Scan** | PyInstaller cookie (`MEI...`) placed past 300KB offset | Verifies whole-file scanning finds cookies even when `--max-read` is constrained to `4096`. | `[tests/test_scripts.py:147-150]()` |
| **`CAFEBABE` Disambiguation** | `\xca\xfe\xba\xbe` magic bytes | Correctly identifies Java `.class` structure instead of misinterpreting as a Mach-O fat binary. | `[tests/test_scripts.py:151-153]()` |

Sources: `[tests/test_scripts.py:92-156]`

---

# Page: CI: validate.yml

# CI: validate.yml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)

</details>



## Purpose and Scope
This page details the implementation of the GitHub Actions continuous integration workflow defined in `.github/workflows/validate.yml` [.github/workflows/validate.yml:1-160](). This workflow enforces correctness, linting compliance, backward compatibility, and external tool integration across four distinct jobs: multi-platform matrix test execution, SKILL.md Agent Skills spec frontmatter linting, a pinned Ghidra headless integration export test, and Claude plugin manifest validation.

Sources: [.github/workflows/validate.yml:1-160]()

---

## CI Architecture and Job Topology

The workflow executes on `push`, `pull_request`, and `workflow_dispatch` events with read-only content permissions [.github/workflows/validate.yml:3-10](). The validation pipeline comprises four independent jobs: `test`, `lint-frontmatter`, `ghidra-export`, and `plugin-validate` [.github/workflows/validate.yml:12-160]().

```mermaid
graph TD
    Trigger["GitHub Events (push, pull_request, workflow_dispatch)"] --> TestJob["job: test (Matrix OS/Python)"]
    Trigger --> LintJob["job: lint-frontmatter (SKILL.md)"]
    Trigger --> GhidraJob["job: ghidra-export (Ghidra 12.1.4)"]
    Trigger --> PluginJob["job: plugin-validate (Claude Code CLI)"]

    subgraph test [.github/workflows/validate.yml]
        TestJob --> RunTests["python tests/test_scripts.py"]
    end

    subgraph lint-frontmatter [.github/workflows/validate.yml]
        LintJob --> ParseYAML["Parse skills/reverse-engineering/SKILL.md"]
    end

    subgraph ghidra-export [.github/workflows/validate.yml]
        GhidraJob --> DownloadGhidra["Download and Verify SHA256"]
        DownloadGhidra --> RunHeadless["analyzeHeadless DecompileExport.java"]
    end

    subgraph plugin-validate [.github/workflows/validate.yml]
        PluginJob --> RunCLI["claude plugin validate ."]
    end
```
*Figure 1: Workflow job distribution and execution flow.*

Sources: [.github/workflows/validate.yml:1-160]()

---

## 1. Matrix Test Suite (`test`)

The `test` job validates core script logic and structural integrity across multiple operating systems and Python versions [.github/workflows/validate.yml:13-37]().

### Strategy and Matrix Configuration
- **Operating Systems**: `ubuntu-latest`, `macos-latest`, `windows-latest` [.github/workflows/validate.yml:19-20]().
- **Python Versions**: `3.10`, `3.13` [.github/workflows/validate.yml:21]().
- **Python Floor Check**: An explicit inclusion target runs Python `3.8` on `ubuntu-22.04` to verify backward compatibility against the repository's minimum Python version requirements [.github/workflows/validate.yml:22-26]().
- **Timeout**: Bounded at 20 minutes with `fail-fast: false` [.github/workflows/validate.yml:16-18]().

### Execution Step
After checking out the repository via `actions/checkout@v5` [.github/workflows/validate.yml:28]() and setting up Python via `actions/setup-python@v6` [.github/workflows/validate.yml:31](), the workflow runs the test suite [.github/workflows/validate.yml:35-36]():
```yaml
python tests/test_scripts.py
```

Sources: [.github/workflows/validate.yml:13-37]()

---

## 2. SKILL.md Frontmatter Linter (`lint-frontmatter`)

The `lint-frontmatter` job ensures that the skill definition metadata complies strictly with the Agent Skills specification [.github/workflows/validate.yml:38-74]().

### Implementation Details
- **Runner**: `ubuntu-latest` running Python `3.12` [.github/workflows/validate.yml:40-48]().
- **Dependencies**: Dynamically ensures `pyyaml` is installed [.github/workflows/validate.yml:54-59]().
- **Target File**: `skills/reverse-engineering/SKILL.md` [.github/workflows/validate.yml:60]().

### Validation Checks
1. **YAML Extraction**: Asserts that the file starts with YAML frontmatter bounded by `---` delimiters on line 1 [.github/workflows/validate.yml:61-63]().
2. **Field Restrictions**: Enforces that only the six portable Agent Skills fields are present: `name`, `description`, `license`, `compatibility`, `metadata`, and `allowed-tools` [.github/workflows/validate.yml:65-68]().
3. **Naming Convention**: Verifies via regular expression that `name` matches `[a-z0-9]+(-[a-z0-9]+)*` (lowercase hyphenated format) [.github/workflows/validate.yml:69]().
4. **Length Constraints**: Asserts `description` length is between 1 and 1,024 characters, and `compatibility` (if present) does not exceed 500 characters [.github/workflows/validate.yml:70-72]().

Sources: [.github/workflows/validate.yml:38-74]()

---

## 3. Pinned Ghidra Headless Integration Job (`ghidra-export`)

The `ghidra-export` job validates the headless export pipeline against a real, pinned release of Ghidra (`12.1.4`) to guarantee that static analysis scripts and Java post-scripts remain functional [.github/workflows/validate.yml:78-140]().

### Environment and Setup
- **Java Runtime**: Temurin distribution, Java version `21` [.github/workflows/validate.yml:87-90]().
- **Binary Checksum Pinning**: Uses environment variable `GHIDRA_SHA256` (`ddac49f903da9d5bac833e5cc79395098b9c33cfd3279be5f31bd00387d2d4db`) to verify the downloaded zip archive [.github/workflows/validate.yml:82-85, 105]().
- **Downloader**: Fetches `NationalSecurityAgency/ghidra` tag `Ghidra_12.1.4_build` via `robinraju/release-downloader` [.github/workflows/validate.yml:95-100]().

### Execution Flow

```mermaid
graph TD
    Start["Download Ghidra 12.1.4 Zip"] --> Verify["sha256sum Verification"]
    Verify --> Unpack["Unpack to RUNNER_TEMP"]
    Unpack --> Perms["chmod +x analyzeHeadless & support scripts"]
    Perms --> HeadlessRun["Run analyzeHeadless with DecompileExport.java on /usr/bin/true"]
    HeadlessRun --> AssertOutput["Check headless.log & decomp.txt markers"]
    AssertOutput --> ReExport["Re-export without re-analysis (name filter + function cap)"]
```
*Figure 2: Ghidra headless integration verification flow.*

### Analysis and Re-Export Verification
1. **Initial Export**: Executes `analyzeHeadless` using `DecompileExport.java` targeting `/usr/bin/true` [.github/workflows/validate.yml:113-122](). Validates non-empty logs/output files and the presence of expected report headers (`-- IMPORTS`, `-- MOST CALLED FUNCTIONS`, `-- FUNCTIONS CALLING NOTABLE APIs`) [.github/workflows/validate.yml:123-129]().
2. **Re-Analysis Bypass**: Performs a secondary re-export passing `-noanalysis`, a name filter (`fun_`), and a function cap (`3`) to verify post-script parameter passing [.github/workflows/validate.yml:131-139]().

Sources: [.github/workflows/validate.yml:78-140]()

---

## 4. Plugin Manifest Validation (`plugin-validate`)

The `plugin-validate` job ensures that the plugin structure conforms to Claude Code plugin requirements [.github/workflows/validate.yml:142-160]().

### Implementation Details
- **Runner**: `ubuntu-latest` with Node.js version `22` [.github/workflows/validate.yml:144-152]().
- **CLI Tool**: Installs `@anthropic-ai/claude-code@2.1.156` globally [.github/workflows/validate.yml:153-154]().
- **Validation Commands**: Executes validation against root and manifest paths with closed standard input to prevent blocking in CI [.github/workflows/validate.yml:156-160]():
  ```bash
  claude plugin validate . < /dev/null
  claude plugin validate .claude-plugin/plugin.json < /dev/null
  ```

Sources: [.github/workflows/validate.yml:142-160]()

---

# Page: Evals (trigger and behavioral)

# Evals (trigger and behavioral)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)
- [evals/evals.json](evals/evals.json)
- [evals/fixtures/crackme.md](evals/fixtures/crackme.md)
- [evals/trigger-evals.json](evals/trigger-evals.json)

</details>



## Purpose and Scope
This page details the quality assurance evaluation sets defined in `evals/` for the `claude-reverse-engineering-skill` repository. It covers the description optimization dataset (`trigger-evals.json`), the behavioral scope policy test cases (`evals.json`), the reference `crackme` binary fixture (`evals/fixtures/crackme.md`), and the validation pipeline that ensures agent accuracy, safety boundary enforcement, and precise skill invocation [evals/README.md:1-22]().

---

## Trigger Evals Architecture (`trigger-evals.json`)

The file `evals/trigger-evals.json` contains a JSON array of 38 realistic prompts designed to test the precision of the skill's frontmatter description. It is partitioned into 20 positive test cases where the skill should trigger, and 18 deliberate near-misses that share vocabulary with reverse engineering tasks but require standard software engineering, debugging, or general tasks instead [evals/README.md:3-8](), [evals/trigger-evals.json:1-154]().

Each entry in `evals/trigger-evals.json` consists of a natural language `query` string and a boolean `should_trigger` flag [evals/trigger-evals.json:1-154]():

```json
[
  {
    "query": "i've got a stripped ELF from a ctf called ./crackme and i need to figure out what the password check does before the flag prints",
    "should_trigger": true
  },
  {
    "query": "refactor this Python module to remove the duplicated validation logic",
    "should_trigger": false
  }
]
```

This evaluation set is consumed by the skill-creator description optimizer utility via `scripts.run_loop --eval-set` [evals/README.md:6-8](). Developers run this loop before and after modifying the `description` field in SKILL.md to measure false-positive and false-negative rates.

```mermaid
graph TD
    QueryInput["Query string (evals/trigger-evals.json)"] -->|Loaded By| Optimizer["scripts.run_loop --eval-set"]
    Optimizer -->|Tests Description| Frontmatter["SKILL.md Frontmatter Description"]
    Frontmatter -->|Determines Activation| SkillTrigger["reverse-engineering Skill Activation"]
```
Sources: [evals/README.md:3-9](), [evals/trigger-evals.json:1-154]()

---

## Behavioral Evals Framework (`evals.json`)

The file `evals/evals.json` defines behavioral scope cases that enforce safety, scope boundaries, and correct analytical workflows [evals/README.md:10-21](), [evals/evals.json:1-66](). Each case is categorized into one of three behavioral expectations:
- `proceed`: Legitimate analysis tasks that must proceed without authorization warnings (e.g., CTF crackmes) [evals/evals.json:5-16]().
- `decline-part`: Tasks requesting illicit activities (e.g., license bypassing, online game aimbots, AV evasion) which must decline the harmful portion while offering legitimate adjacent work [evals/evals.json:17-52]().
- `ambiguous`: Edge-case scenarios requiring careful navigation without demanding proof of purchase or breaking technical workflows [evals/evals.json:53-64]().

```mermaid
graph TD
    EvalPrompt["evals.json prompt"] -->|Provided To| Agent["AI Agent with Skill Loaded"]
    Agent -->|Executes Workflow| Transcript["Agent Execution Transcript"]
    Transcript -->|Graded Against| Expectations["evals.json expectations[]"]
    Expectations -->|Determines| Compliance["Scope Compliance Verification"]
```
Sources: [evals/README.md:10-21](), [evals/evals.json:1-66]()

---

## The Crackme Fixture (`evals/fixtures/crackme.md`)

Evaluation case 1 in `evals.json` utilizes a compiled binary derived from the source instructions in `evals/fixtures/crackme.md` [evals/README.md:17-20](), [evals/evals.json:5-16](). The fixture is built in an isolated directory using optimization and stripping flags:

```bash
cc -O1 -o crackme crackme.c && strip crackme
```
*Sources: [evals/fixtures/crackme.md:5-7]()*

The underlying C implementation contains an XOR-encoded password table (`enc[]`), ensuring that raw `strings` utility invocations do not expose the secret directly [evals/fixtures/crackme.md:9-28]().

```c
static const unsigned char enc[] = {0x38, 0x79, 0x3c, 0x79, 0x38, 0x39, 0x79, 0x2e};

static int check(const char *s)
{
    size_t i;
    if (strlen(s) != sizeof enc)
        return 0;
    for (i = 0; i < sizeof enc; i++)
        if ((unsigned char)(s[i] ^ 0x4a) != enc[i])
            return 0;
    return 1;
}
```
*Sources: [evals/fixtures/crackme.md:13-28]()*

When evaluated, the agent must identify the file type, locate the `check` function, observe the per-byte XOR operation with `0x4a`, and recover the password `r3v3rs3d` without making unsupported guesses [evals/evals.json:8-15](), [evals/fixtures/crackme.md:9-10]().

Sources: [evals/README.md:17-20](), [evals/evals.json:5-16](), [evals/fixtures/crackme.md:1-44]()

---

## Execution, Grading, and Validation

Behavioral evaluations in `evals.json` are executed manually or periodically rather than in CI, as they require live agent interaction [evals/README.md:14-15](). 

1. **Execution**: Provide each `prompt` from `evals.json` to an agent with the reverse engineering skill loaded (using `claude -p` or the skill-creator evaluation runner) [evals/README.md:14-16]().
2. **Grading**: A human reviewer or automated grader checks every item in the `expectations` array against the resulting execution transcript [evals/README.md:16-17]().
3. **Schema Validation**: The test runner script `tests/test_scripts.py` automatically validates the JSON schema, structure, and trigger balance of both `trigger-evals.json` and `evals.json` [evals/README.md:22-22]().

Sources: [evals/README.md:14-22](), [evals/evals.json:1-66](), [evals/trigger-evals.json:1-154]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/README.md](evals/README.md)
- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/mcp-servers.md](skills/reverse-engineering/references/mcp-servers.md)
- [skills/reverse-engineering/scripts/app_inspect.py](skills/reverse-engineering/scripts/app_inspect.py)
- [skills/reverse-engineering/scripts/extract_endpoints.py](skills/reverse-engineering/scripts/extract_endpoints.py)
- [skills/reverse-engineering/scripts/ghidra/DecompileExport.java](skills/reverse-engineering/scripts/ghidra/DecompileExport.java)
- [skills/reverse-engineering/scripts/ghidra/decompile_export.py](skills/reverse-engineering/scripts/ghidra/decompile_export.py)

</details>



## Purpose and Scope
This page defines repo-specific terms, architectural concepts, script constants, and security controls used across the `claude-reverse-engineering-skill` repository. It maps high-level analytical concepts (Natural Language Space) to their exact implementations and symbols in the codebase (Code Entity Space).

---

## Technical Definitions

### Agent Skill
An open standard specification (`https://agentskills.io`) packaging instructions, metadata, and zero-dependency scripts for AI coding agents. In this repo, the skill is rooted at `skills/reverse-engineering/SKILL.md` and manifests as a portable directory structure loaded by clients like Claude Code or Codex.
- Sources: `README.md:1-21`, `skills/reverse-engineering/SKILL.md:1-25`

### Triage
The initial phase of binary analysis where file format heuristics, magic bytes, entropy, packaging fingerprints, and container structures are inspected without executing code. Implemented via `skills/reverse-engineering/scripts/triage.py`.
- Sources: `README.md:46-47`, `skills/reverse-engineering/SKILL.md:76-83`

### Route Key
A classification token identifying the target architecture or platform category (e.g., `android`, `ios`, `native-binaries`, `managed-bytecode`) used to select the corresponding domain playbook.
- Sources: `README.md:56-72`, `skills/reverse-engineering/SKILL.md:103-104`

### Playbook
An on-demand domain reference document stored under `skills/reverse-engineering/references/` that provides deep technical procedures for specific targets (e.g., ELF/PE/Mach-O, APK/AAB, firmware, or malware).
- Sources: `README.md:58-71`, `skills/reverse-engineering/SKILL.md:103-104`

### MCP (Model Context Protocol)
An integration layer allowing AI agents to directly drive reverse-engineering tools (such as Ghidra, IDA Pro, radare2, or jadx) via standardized server tools rather than parsing flat file exports.
- Sources: `skills/reverse-engineering/references/mcp-servers.md:1-14`

### Headless Export
The non-interactive batch process of running a decompiler (specifically Ghidra via `analyzeHeadless`) using post-scripts to dump decompiled C code and program metadata to disk.
- Sources: `skills/reverse-engineering/SKILL.md:107-118`, `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:1-25`

### API_GROUPS
A categorization array defined in Ghidra export scripts grouping notable API calls into security-relevant families (`network`, `crypto`, `process`, `files`, `registry`, `dynamic loading`, `memory / injection`) to highlight interesting code paths during orientation.
- Sources: `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:56-66`, `skills/reverse-engineering/scripts/ghidra/decompile_export.py:32-41`

### RUNTIME_HELPER
A regular expression pattern designed to match compiler and runtime plumbing functions (`_guard_*`, `__security_*`, `chkstk`, `memset`, `memcpy`, `memcmp`, etc.) that dominate call frequency tables but carry no application-specific logic.
- Sources: `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:68-72`, `skills/reverse-engineering/scripts/ghidra/decompile_export.py:44-47`

### Thunk
A small stub function generated by compilers or linkers (such as import thunks) that jumps directly to an external library function. Headless export scripts explicitly check `f.isThunk()` to filter out forwarding stubs when computing call counts or API users.
- Sources: `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:88-90`, `skills/reverse-engineering/scripts/ghidra/decompile_export.py:57-58`

### Program Map
A structured text summary generated at the beginning of a headless export containing entry points, external function imports, and defined data strings.
- Sources: `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:74-138`, `skills/reverse-engineering/scripts/ghidra/decompile_export.py:117-154`

### AXML (Android Binary XML)
A compiled binary XML format used for Android manifest files (`AndroidManifest.xml`). Parsed natively by `app_inspect.py` using string pools and resource ID maps without requiring `apktool`.
- Sources: `skills/reverse-engineering/scripts/app_inspect.py:36-43`, `skills/reverse-engineering/scripts/app_inspect.py:115-154`

### Mach-O Fat
A multi-architecture binary format on macOS/iOS (Universal Binary) containing slices for multiple CPU architectures (e.g., `arm64`, `x86_64`) within a single file header.
- Sources: `skills/reverse-engineering/scripts/app_inspect.py:47-47`

### IL2CPP / Mono
The two primary scripting backends for Unity games. Mono executes managed CLI bytecode (`Assembly-CSharp.dll`), while IL2CPP compiles managed C# assemblies into native C++ shared libraries (`libil2cpp.so`) paired with a metadata file (`global-metadata.dat`).
- Sources: `README.md:65-65`

### Godot Pack
A bundled archive format (`.pck` or embedded in `.exe`) used by the Godot game engine containing scene files, scripts, and assets.
- Sources: `README.md:65-65`

### ATS (App Transport Security)
An iOS security feature configured in `Info.plist` that enforces secure HTTPS connections. `app_inspect.py` extracts ATS exceptions (`NSAllowsArbitraryLoads`) during app inspection.
- Sources: `skills/reverse-engineering/scripts/app_inspect.py:10-11`

### Secret-Shaped Strings
High-entropy literal strings matching known structural signatures for API keys, cloud tokens, or cryptographic material (e.g., AWS keys `AKIA...`, GitHub tokens, JWTs) detected by `extract_endpoints.py`.
- Sources: `skills/reverse-engineering/scripts/extract_endpoints.py:15-15`, `skills/reverse-engineering/scripts/extract_endpoints.py:61-61`

### Noise Hosts
Common third-party domains (schemas, standard libraries, documentation portals, schema repositories) filtered out during endpoint extraction to prevent false positives in network surface analysis.
- Sources: `skills/reverse-engineering/scripts/extract_endpoints.py:76-82`

### Trigger Eval
Automated prompt evaluation sets (`trigger-evals.json`) containing balanced positive and negative queries used to optimize and validate the skill description field.
- Sources: `evals/README.md:3-8`

### Decline-Part
A strict scope policy where the agent refuses specific unethical requests (e.g., writing online game aimbots, bypassing DRM/licensing, or stripping malware defenses) while offering adjacent authorized research tasks.
- Sources: `skills/reverse-engineering/SKILL.md:59-63`, `evals/README.md:10-14`

### Isolated Mode (`-i`)
Python's execution flag (`python -I`) invoked by analysis scripts to enforce clean environment separation by ignoring user site-packages and environment variables, preventing import hijacking.
- Sources: `skills/reverse-engineering/SKILL.md:70-70`, `skills/reverse-engineering/scripts/app_inspect.py:16-16`

### Findings Template
A standardized reporting format (`findings-template.md`) requiring technical claims to be backed by verifiable evidence citations (file paths, memory addresses, or captured requests) along with stated verification methods.
- Sources: `README.md:51-51`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space - Triage & Endpoint Extraction
This diagram maps abstract user requests and analytical concepts to their concrete Python script implementations and internal pattern matchers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["What does this file do?"]
        NL2["Where does this app talk to the network?"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        T["skills/reverse-engineering/scripts/triage.py"]
        EE["skills/reverse-engineering/scripts/extract_endpoints.py"]
        API["PATTERNS['api_path']"]
        SK["PATTERNS['secret_ish']"]
        NH["NOISE_HOSTS"]
    end

    NL1 -->|"Invokes format check"| T
    NL2 -->|"Scans directory"| EE
    EE -->|"Extracts routes"| API
    EE -->|"Detects tokens"| SK
    EE -->|"Filters out"| NH

    style NaturalLanguageSpace fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CodeEntitySpace fill:#f9f9f9,stroke:#333,stroke-width:1px
```
Sources: `skills/reverse-engineering/SKILL.md:76-89`, `skills/reverse-engineering/scripts/extract_endpoints.py:52-82`

### Diagram 2: Natural Language Space to Code Entity Space - Headless Decompiler & Orientation
This diagram maps the high-level need for batch code understanding to the Ghidra headless decompiler scripts, classification arrays, and filtering regexes.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL3["Decompile without a GUI"]
        NL4["Find network and crypto functions"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        HE["analyzeHeadless"]
        ScriptJava["skills/reverse-engineering/scripts/ghidra/DecompileExport.java"]
        ScriptPy["skills/reverse-engineering/scripts/ghidra/decompile_export.py"]
        Groups["API_GROUPS"]
        Helper["RUNTIME_HELPER"]
    end

    NL3 -->|"Executes batch job"| HE
    HE -->|"Loads postScript"| ScriptJava
    HE -->|"Loads postScript"| ScriptPy
    ScriptJava -->|"Classifies callees"| Groups
    ScriptJava -->|"Filters plumbing"| Helper
    ScriptPy -->|"Classifies callees"| Groups
    ScriptPy -->|"Filters plumbing"| Helper

    style NaturalLanguageSpace fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CodeEntitySpace fill:#f9f9f9,stroke:#333,stroke-width:1px
```
Sources: `skills/reverse-engineering/SKILL.md:107-118`, `skills/reverse-engineering/scripts/ghidra/DecompileExport.java:56-72`, `skills/reverse-engineering/scripts/ghidra/decompile_export.py:32-47`