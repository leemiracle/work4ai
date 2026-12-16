<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-code · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/README.md](mods/README.md)
- [mods/diff/README.md](mods/diff/README.md)
- [mods/diff/hooks/register.ts](mods/diff/hooks/register.ts)
- [mods/diff/tests/fixtures/in-repository.ts](mods/diff/tests/fixtures/in-repository.ts)
- [mods/diff/tests/fixtures/index.ts](mods/diff/tests/fixtures/index.ts)
- [mods/diff/tests/fixtures/wheel-over-list.ts](mods/diff/tests/fixtures/wheel-over-list.ts)
- [mods/diff/tests/register.test.ts](mods/diff/tests/register.test.ts)
- [mods/diff/tests/views.test.ts](mods/diff/tests/views.test.ts)
- [mods/sec-default/README.md](mods/sec-default/README.md)
- [mods/sec-default/hooks/held-verdict/ask-kind.ts](mods/sec-default/hooks/held-verdict/ask-kind.ts)
- [mods/sec-default/hooks/held-verdict/held-kind.ts](mods/sec-default/hooks/held-verdict/held-kind.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts](mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/index.ts](mods/sec-default/hooks/held-verdict/verdicts/index.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts](mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts)
- [mods/sec-default/hooks/register.ts](mods/sec-default/hooks/register.ts)
- [mods/sec-default/tests/fixtures/tool-check/checked.ts](mods/sec-default/tests/fixtures/tool-check/checked.ts)
- [mods/sec-default/tests/fixtures/tool-check/host-ask.ts](mods/sec-default/tests/fixtures/tool-check/host-ask.ts)
- [mods/sec-default/tests/held-verdict.test.ts](mods/sec-default/tests/held-verdict.test.ts)
- [mods/sec-default/tests/register.test.ts](mods/sec-default/tests/register.test.ts)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



This page provides technical definitions for codebase-specific terms, architectural patterns, and jargon used within the Claude Code project (`https://github.com/anthropics/claude-code`). It bridges natural language concepts to precise code entities, classes, and file paths across the repository.

---

## Core Architecture & Plugin System Terms

### Mod
A built-in Claude Code plugin whose behavior resides in a dedicated hooks module [mods/README.md:3-6](). Mods implement a `register(on, options)` entry point and are bundled directly into the Claude Code binary [mods/README.md:3-6]().
*   **Code Pointers**: First-party mods include `sec-default`, `diff`, `telemetry`, and `agents-md` [mods/README.md:10-13]().
*   **Sources**: [mods/README.md:3-13]()

### Register
The primary export function required by a mod or plugin's hooks module, invoked by the engine to set up event subscriptions [mods/diff/hooks/register.ts:42-45]().
*   **Signature**: `export function register(on: On)` [mods/diff/hooks/register.ts:42-45]()
*   **Sources**: [mods/diff/hooks/register.ts:42-45]()

### EngineInterface (`$`)
The core programmatic interface of the Claude Code engine, exposed to hooks as the `$` parameter [mods/types/claude-code.d.ts:87-90](). It provides access to subsystems such as UI (`$.ui`), commands (`$.command`), filesystem (`$.fs`), process execution (`$.process`), store (`$.store`), and telemetry (`$.telemetry`) [mods/types/claude-code.d.ts:87-90]().
*   **Sources**: [mods/types/claude-code.d.ts:87-90]()

### Hook & Registrar (`On`)
An event listener mechanism paired with `On`, the registrar function passed to a mod's `register` function, used to bind event handlers to specific lifecycle events [mods/diff/hooks/register.ts:42-45]().
*   **Sources**: [mods/diff/hooks/register.ts:42-45]()

### Noun Contract
A mechanism for defining and extending the `EngineInterface` (`$`) with new capabilities (nouns) contributed by plugins or mods [mods/README.md:84-89](). Each mod defines its noun's type declarations in a `.d.ts` file and augments `EngineInterface` [mods/README.md:84-89]().
*   **Sources**: [mods/README.md:84-89]()

### StarNext
A pattern for narrowing the type of the `next` function in a hook chain, enabling specialized return types and provenance filtering based on event contexts [mods/README.md:3-6]().
*   **Sources**: [mods/README.md:3-6]()

### Tier
An organizational level used in testing and plugin execution priority (e.g., `prepend`, `user`, `append`, `builtin`) [mods/sec-default/README.md:3-10](). For example, `tier('builtin')` designates built-in test environments [mods/diff/tests/register.test.ts:11-11]().
*   **Sources**: [mods/sec-default/README.md:3-10](), [mods/diff/tests/register.test.ts:11-11]()

### Plugin
An external or packaged extension that adds custom commands, agents, or hooks to Claude Code [mods/README.md:3-6]().
*   **Sources**: [mods/README.md:3-6]()

### Skill
A set of domain-specific instructions or structured markdown documents (`SKILL.md`) bundled within a plugin to guide agent behavior and declare allowed tools [mods/README.md:1-14]().
*   **Sources**: [mods/README.md:1-14]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NaturalMod[""Built-in Plugin / Mod""]
        NaturalHook[""Event Hook Registration""]
    end

    subgraph "CodeEntitySpace"
        ModRegister["mods/diff/hooks/register.ts:register(on: On)"]
        EngineObject["mods/types/claude-code.d.ts:EngineInterface"]
    end

    NaturalMod --> ModRegister
    NaturalHook --> ModRegister
    ModRegister --> EngineObject
```
**Sources**: [mods/diff/hooks/register.ts:42-45](), [mods/types/claude-code.d.ts:87-90](), [mods/README.md:3-6]()

---

## Diff Mod Subsystem Terms

### PaneModel
The internal state object representing the layout, active view mode, selection ring, and windowing dimensions of the `/diff` pane [mods/diff/hooks/register.ts:77-78]().
*   **Code Pointers**: Initialized via `PaneState.INITIAL_MODEL` [mods/diff/hooks/register.ts:77-78]().
*   **Sources**: [mods/diff/hooks/register.ts:77-78]()

### Pinned Git
The state where the `diff` mod has verified and locked onto a specific repository working directory path (`pin.cwd`) and epoch [mods/diff/hooks/register.ts:75-76]().
*   **Sources**: [mods/diff/hooks/register.ts:75-76]()

### Baseline
The Git reference point against which uncommitted working tree changes are compared (e.g., `HEAD`, session start, or merge-base with the default branch) [mods/diff/README.md:57-62]().
*   **Sources**: [mods/diff/README.md:57-62]()

### Armed Ask
A feature in the `diff` mod where a file's specific hunks are "armed" so they can be injected into the next prompt submission as context [mods/diff/README.md:54-56]().
*   **Sources**: [mods/diff/README.md:54-56]()

### Noise
Generated files, test files, and lockfiles that are categorized separately and folded by default within the `/diff` view unless explicitly requested [mods/diff/README.md:63-68]().
*   **Sources**: [mods/diff/README.md:63-68]()

---

## Security & Policy Subsystem Terms

### Held Verdict
A security mechanism implemented in the `sec-default` mod where user-tier plugin hook decisions are evaluated against enterprise organization policies during `tool.check` events [mods/sec-default/hooks/register.ts:111-148](). If a user mod attempts to loosen an organization policy, the organization's verdict is held [mods/sec-default/hooks/register.ts:111-148]().
*   **Sources**: [mods/sec-default/hooks/register.ts:111-148]()

### Managed Settings
Centrally managed configuration options (e.g., enterprise policies, managed MCP allowlists, strict rules) fetched from Anthropic's API or local enterprise templates, enforced outermost by `sec-default` [mods/sec-default/README.md:3-10]().
*   **Sources**: [mods/sec-default/README.md:3-10]()

### Sandbox
A restricted operating environment that isolates process execution, restricts network egress, and enforces file access permissions for tool operations [mods/README.md:1-14]().
*   **Sources**: [mods/README.md:1-14]()

### Gateway
An authenticated proxy service (`claude gateway`) that sits between Claude Code client applications and upstream LLM infrastructure providers like Google Vertex AI or Amazon Bedrock [CHANGELOG.md:6-18]().
*   **Sources**: [CHANGELOG.md:6-18]()

### OIDC Federation
OpenID Connect federation mechanism used for secure authentication across enterprise identity providers and cloud deployment environments [CHANGELOG.md:52-53]().
*   **Sources**: [CHANGELOG.md:52-53]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PolicyEnforcement[""Enterprise Security Policy & Held Verdict""]
    end

    subgraph "CodeEntitySpace"
        SecDefaultModule["mods/sec-default/hooks/register.ts"]
        ToolCheckHook["tool.check hook handler"]
        PolicyEval["mods/sec-default/hooks/policy/index.ts"]
    end

    PolicyEnforcement --> SecDefaultModule
    SecDefaultModule --> ToolCheckHook
    ToolCheckHook --> PolicyEval
```
**Sources**: [mods/sec-default/hooks/register.ts:111-148](), [mods/sec-default/README.md:3-10]()

---

## Infrastructure & Operational Terms

### MCP (Model Context Protocol)
An open standard protocol for connecting AI models to external data sources, tools, and custom servers [CHANGELOG.md:27-37](). Claude Code integrates MCP for dynamic tool discovery and execution via `$.mcp` [CHANGELOG.md:27-37]().
*   **Sources**: [CHANGELOG.md:27-37]()

### Compaction
The automated process of summarizing historical conversation turns and context blocks to prevent exceeding the LLM model's context window limits [CHANGELOG.md:40-41]().
*   **Sources**: [CHANGELOG.md:40-41]()

### Worktree
An isolated git working directory associated with a repository, enabling parallel execution of agent subtasks [mods/diff/tests/register.test.ts:14-30]().
*   **Sources**: [mods/diff/tests/register.test.ts:14-30]()

### Statsig
A feature flag and experimentation platform integration used for A/B testing, rollout gating, and event telemetry logging [CHANGELOG.md:1-9800]().
*   **Sources**: [CHANGELOG.md:1-9800]()

### Lifecycle Labels
Metadata tags applied to GitHub issues and pull requests to automate triage, deduplication, and workflow states [CHANGELOG.md:1-9800]().
*   **Sources**: [CHANGELOG.md:1-9800]()