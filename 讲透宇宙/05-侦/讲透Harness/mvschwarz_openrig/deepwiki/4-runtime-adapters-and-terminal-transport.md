<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 4 Runtime Adapters and Terminal Transport · fetched 2026-11-13 -->

# Runtime Adapters and Terminal Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/adapters/claude-code-adapter.ts](packages/daemon/src/adapters/claude-code-adapter.ts)
- [packages/daemon/src/adapters/claude-resume.ts](packages/daemon/src/adapters/claude-resume.ts)
- [packages/daemon/src/adapters/codex-resume.ts](packages/daemon/src/adapters/codex-resume.ts)
- [packages/daemon/src/adapters/codex-runtime-adapter.ts](packages/daemon/src/adapters/codex-runtime-adapter.ts)
- [packages/daemon/src/domain/native-resume-probe.ts](packages/daemon/src/domain/native-resume-probe.ts)
- [packages/daemon/src/domain/node-inventory.ts](packages/daemon/src/domain/node-inventory.ts)
- [packages/daemon/test/claude-resume.test.ts](packages/daemon/test/claude-resume.test.ts)
- [packages/daemon/test/claude-runtime-adapter.test.ts](packages/daemon/test/claude-runtime-adapter.test.ts)
- [packages/daemon/test/codex-resume.test.ts](packages/daemon/test/codex-resume.test.ts)
- [packages/daemon/test/codex-runtime-adapter.test.ts](packages/daemon/test/codex-runtime-adapter.test.ts)
- [packages/daemon/test/native-resume-probe.test.ts](packages/daemon/test/native-resume-probe.test.ts)
- [packages/daemon/test/node-inventory.test.ts](packages/daemon/test/node-inventory.test.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of how OpenRig launches, manages, and drives agent harnesses (such as Claude Code, Codex, and Pi) inside terminal panes. It covers the runtime adapter abstraction contract, native resume and probe mechanisms, session transports via `tmux` and `cmux`, the Pi runner protocol, and provider telemetry/transcripts. 

As a parent page, this document summarizes architectural boundaries and links to detailed child pages for each sub-topic.

Sources: `[packages/daemon/src/domain/runtime-adapter.ts:1-154]()`

---

## 4.1 RuntimeAdapter Contract and Providers
The core execution abstraction is defined by the `RuntimeAdapter` interface (`[packages/daemon/src/domain/runtime-adapter.ts:127-154]()`), which standardizes resource projection, startup file delivery, harness launching, and readiness assessment across different agent runtimes. Concrete implementations include `ClaudeCodeAdapter` (`[packages/daemon/src/adapters/claude-code-adapter.ts:50-107]()`), `CodexRuntimeAdapter` (`[packages/daemon/src/adapters/codex-runtime-adapter.ts:60-130]()`), and Pi adapters.

Launch posture and permission modes (such as YOLO mode versus workspace-write or accept-edits safety floors) are resolved deterministically via helper modules, ensuring uniform enforcement across fresh starts, forks, and restores.

Diagram: Runtime Launch Integration Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["LaunchAgentSeat"] --> B["ResolveYoloOrFloorPosture"]
      B --> C["ExecuteHarnessLaunch"]
    end
    subgraph "CodeEntitySpace"
      A1["RuntimeAdapter.launchHarness"] --> B1["claudePostureFlag / codexPostureArg"]
      B1 --> C1["ClaudeCodeAdapter / CodexRuntimeAdapter"]
      C1 --> D1["TmuxAdapter.sendText"]
    end
    A --> A1
    B --> B1
    C --> C1
```
*Sources: `[packages/daemon/src/domain/runtime-adapter.ts:127-154]`, `[packages/daemon/src/adapters/claude-code-adapter.ts:50-107]`, `[packages/daemon/src/adapters/codex-runtime-adapter.ts:60-130]()`*

For complete implementation details, resource projection rules, and YOLO posture behaviors, see [RuntimeAdapter Contract and Providers](#4.1).

---

## 4.2 Resume and Native Resume Probes
When recovering or restoring existing sessions, OpenRig utilizes resume adapters (`ClaudeResumeAdapter` and `CodexResumeAdapter`) combined with native resume probes (`[packages/daemon/src/domain/native-resume-probe.ts:84-158]()`). The probe mechanism inspects pane commands and raw terminal output content to classify runtime states into outcomes such as `resumed`, `failed`, `inconclusive`, or `attention_required` (e.g., handling trust gates, MCP approval screens, or Codex authentication refusals).

Diagram: Resume Probe Classification Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      R1["InspectPaneContent"] --> R2["ClassifyRuntimeState"]
      R2 --> R3["DetermineResumeOutcome"]
    end
    subgraph "CodeEntitySpace"
      P1["assessNativeResumeProbe"] --> P2["ClaudeResumeAdapter.resume"]
      P1 --> P3["CodexResumeAdapter.resume"]
      P2 --> P4["NativeResumeProbeResult"]
      P3 --> P4
    end
    R1 --> P1
    R2 --> P2
    R3 --> P4
```
*Sources: `[packages/daemon/src/domain/native-resume-probe.ts:84-158]`, `[packages/daemon/src/adapters/claude-resume.ts:48-113]`, `[packages/daemon/src/adapters/codex-resume.ts:50-128]()`*

For detailed token provenance, resume builders, and probe status taxonomy, see [Resume and Native Resume Probes](#4.2).

---

## 4.3 tmux, cmux and Session Transport
Terminal interaction and layout management are handled by underlying session transport drivers. The `TmuxAdapter` manages sessions, windows, panes, command execution, and scrollback captures. Alongside tmux, the `cmux` adapter and layout service provide surface management and socket-based message routing for terminal pods and seats.

For architectural specifics on session transport, pane envelopes, and walk consumption, see [tmux, cmux and Session Transport](#4.3).

Sources: `[packages/daemon/src/adapters/claude-code-adapter.ts:1-20]()`

---

## 4.4 Pi Runner Protocol
For the Pi agent harness, OpenRig implements a pane-hosted Pi RPC runner protocol. This subsystem manages sidecar state, launch-attempt scoping, environment variable allowlists, and bidirectional event mapping between the daemon and the running Pi process.

For protocol specifications and event handling loops, see [Pi Runner Protocol](#4.4).

Sources: `[packages/daemon/src/domain/runtime-adapter.ts:1-40]()`

---

## 4.5 Transcripts, Activity and Provider Telemetry
To monitor agent health and productivity, OpenRig captures telemetry, logs, and activity signals. This includes transcript stores with automated rotation and capture, seat activity services, provider collection telemetry, context usage monitors, and model divergence detectors.

For information on telemetry metrics, database stores, and alerting rules, see [Transcripts, Activity and Provider Telemetry](#4.5).

Sources: `[packages/daemon/src/domain/node-inventory.ts:1-25]()`

---

