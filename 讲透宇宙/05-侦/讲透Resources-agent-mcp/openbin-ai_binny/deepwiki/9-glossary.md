<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/agent/prompt.go](internal/agent/prompt.go)
- [internal/tui/commands.go](internal/tui/commands.go)
- [internal/tui/decompile.go](internal/tui/decompile.go)

</details>



## Overview and Scope

This wiki page defines BINNY-specific architectural, operational, and domain terms used across the codebase. Each term includes its technical definition, runtime behavior, and precise code entity citations to bridge natural language concepts with implementation details.

Sources: [README.md:1-106]()

---

## 1. BYOK (Bring Your Own Key)

### Definition
Bring Your Own Key refers to BINNY's architecture where users supply their own provider API keys (Anthropic, OpenAI, DeepSeek, Qwen, Kimi, Gemini, or Bedrock) rather than routing traffic through a centralized proxy or paid SaaS infrastructure. 

### Implementation & Code Pointers
Keys are stored locally in configuration files (`~/.config/binny/config.json`) and injected into HTTP transport headers (`x-api-key` for Anthropic, Bearer tokens for OpenAI-compatible providers). 

Sources: [README.md:55-58](), [internal/tui/commands.go:107-148]()

---

## 2. MAR (Malware Analysis Report)

### Definition
Malware Analysis Report (MAR) is BINNY's primary analysis mode for reverse engineering executable binaries, packers, and droppers. It configures the agent to identify malicious intent, capture Indicators of Compromise (IOCs), map behaviors to the STIX 2.1 vocabulary, and perform active extraction of encrypted configurations.

### Implementation & Code Pointers
When `app.ModeMalware` is selected, the system prompt loads malware context, configures static sandbox extraction rules, and outputs structured indicators.

```mermaid
graph TD
    A["User Command: /mode malware"] --> B["Set Session Mode: app.ModeMalware"]
    B --> C["Inject malwareContext in internal/agent/prompt.go"]
    C --> D["Enable IOC Extraction & STIX 2.1 Mapping"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for MAR mode initialization.*

Sources: [README.md:41-43](), [internal/tui/commands.go:150-188](), [internal/agent/prompt.go:15-20]()

---

## 3. VRR (Vulnerability Research Report)

### Definition
Vulnerability Research Report (VRR) is the analysis mode focused on auditing target binaries or source trees (such as Android APKs) for exploitable security flaws, memory corruption bugs, or logic errors. It disables malware classification routines and focuses entirely on source-to-sink reachability.

### Implementation & Code Pointers
Activated via `/mode vuln`, setting `app.ModeVuln`. The prompt switches from malware attribution to vulnerability analysis, targeting execution paths from entry points to dangerous sinks.

Sources: [README.md:41](), [internal/tui/commands.go:150-188](), [internal/agent/prompt.go:20-24]()

---

## 4. STIX 2.1

### Definition
Structured Threat Information Expression (STIX) 2.1 is the standard taxonomy used by BINNY for classifying malware, indicators, and threat behaviors in malware analysis reports.

### Implementation & Code Pointers
The triage and synthesis loops enforce STIX 2.1 compliant vocabularies when generating findings and IOC summaries.

Sources: [README.md:41]()

---

## 5. Autonomy Modes

### Definition
Autonomy modes dictate how much human intervention is required during an agent run. BINNY supports three modes: `autonomous` (runs to completion without stopping), `supervised` (pauses at phase boundaries and uncertain steps), and `collaborative` (adds an interactive interview before drafting).

### Implementation & Code Pointers
Managed through the `app.Autonomy` type and controlled via `/autonomy <mode>`.

Sources: [README.md:43](), [internal/tui/commands.go:1-79](), [internal/agent/prompt.go:28]()

---

## 6. Spend Cap

### Definition
Spend cap (or token budget) is a configurable per-project limit on LLM token consumption to prevent runaway costs during deep investigation loops.

### Implementation & Code Pointers
Managed via the `/budget [n]` command and enforced by the agent evaluation engine to pause execution when token limits approach their threshold.

Sources: [README.md:85]()

---

## 7. Checkpoint

### Definition
Checkpoints represent automatic session state serializations saved after every step of the agent execution loop, enabling seamless recovery and resumption of interrupted analysis tasks.

### Implementation & Code Pointers
Sessions are serialized locally, permitting users to reopen resumable projects and continue where execution stopped.

Sources: [README.md:51]()

---

## 8. Intel

### Definition
Intel refers to human-provided context, notes, or analytical guidance injected into the active session to direct the agent's investigation path.

### Implementation & Code Pointers
Managed via the `/intel <free text>` TUI command, which stores the string directly in the session structure (`s.Intel`).

```mermaid
graph TD
    A["User Input: /intel <text>"] --> B["internal/tui/commands.go: handleSlash"]
    B --> C["Assign s.Intel = string"]
    C --> D["Inject into Agent Context Window"]
```
*Figure 2: Data flow for human intel integration into the agent session.*

Sources: [internal/tui/commands.go:62-71]()

---

## 9. Store Hit

### Definition
A store hit occurs when a binary being prepared for local decompilation already exists in the local analysis store, identified by its SHA-256 hash. This bypasses redundant containerized Ghidra executions.

### Implementation & Code Pointers
Checked via `store.Has(sha)` and loaded instantly via `store.Load(sha)` inside the local decompile pipeline.

```mermaid
graph TD
    A["File Path / Binary Input"] --> B["internal/tui/decompile.go: sha256FileTUI"]
    B --> C["store.Has(sha) check"]
    C -->|Hit| D["store.Load(sha): Return Cached Meta"]
    C -->|Miss| E["ghidra.Analyze execution container"]
```
*Figure 3: Store hit cache-lookup workflow in local analysis.*

Sources: [internal/tui/decompile.go:59-96]()

---

## 10. Processor ID

### Definition
Processor ID is a Ghidra architecture and language identifier string (e.g., `ARM:LE:32:v7`, `MIPS:BE:32:default`) passed to headless analysis workers to correctly disassemble raw, headerless, or embedded firmware images.

### Implementation & Code Pointers
Passed into `ghidra.Request` structures and handled during manual or automatic architecture detection routines.

Sources: [README.md:49](), [internal/tui/decompile.go:123-132]()

---

## 11. Reachability

### Definition
Reachability is the analysis property determining whether untrusted input from an external source can traverse internal control flows to reach a dangerous execution sink without adequate sanitization.

### Implementation & Code Pointers
Enforced in vulnerability research mode prompt instructions (`reachabilityLine`), requiring models to trace paths from sources to sinks.

Sources: [internal/agent/prompt.go:76-81]()

---

## 12. Active Extraction

### Definition
Active extraction is the capability where the agent writes, compiles, and executes custom extraction scripts inside a sealed sandbox against an attached sample to recover encrypted configurations, packed payloads, or embedded keys.

### Implementation & Code Pointers
Defined in system prompt guidelines, instructing the model to generate extraction scripts when encountering custom crypto or packing.

Sources: [README.md:47](), [internal/agent/prompt.go:58-66]()

---

## 13. Sandbox Run Tool

### Definition
The sandbox run tool (`run`) is a deterministic tool execution environment that runs scripts inside a hardened Docker container with no network access, a read-only root filesystem, dropped capabilities, and strict resource caps.

### Implementation & Code Pointers
Initialized via `sandbox.New()` and invoked to safely execute static analysis helper scripts or extraction binaries.

Sources: [README.md:47](), [internal/tui/decompile.go:161-180]()

---

## 14. Playbook

### Definition
Playbooks are predefined analysis scripts, checklists, and strategic guidance routines matched against sample classifications during the triage phase to direct investigation steps.

### Implementation & Code Pointers
Loaded dynamically based on sample triage and mode selection to guide agent tool orchestration.

Sources: [README.md:41](), [internal/tui/commands.go:10]()

---

## 15. Vuln Focus

### Definition
Vuln focus is a filtering mechanism that restricts vulnerability investigation tasks to specific vulnerability classes (e.g., buffer overflows, command injections, deserialization flaws).

### Implementation & Code Pointers
Managed through `s.VulnFocus` and modified using the `/focus <class...>` command or trailing arguments in `/mode vuln`.

Sources: [internal/tui/commands.go:150-195]()

---

## 16. Stream Sink

### Definition
Stream sink refers to the mechanism handling Server-Sent Events (SSE) streaming responses from LLM providers, accumulating token deltas, handling tool calls, and updating the terminal interface in real time.

### Implementation & Code Pointers
Implemented across OpenAI-compatible, Anthropic, and Bedrock client integrations to process incremental model outputs.

Sources: [README.md:57]()

---

## 17. OpenBin / OpenAPK

### Definition
OpenBin and OpenAPK are the cloud backend platforms providing remote project repositories, project metadata hosting, report storage, and APK analysis APIs integrated with BINNY.

### Implementation & Code Pointers
Accessed via authenticated API clients using session configuration credentials and CLI sign-in tokens.

Sources: [README.md:12](), [README.md:33]()