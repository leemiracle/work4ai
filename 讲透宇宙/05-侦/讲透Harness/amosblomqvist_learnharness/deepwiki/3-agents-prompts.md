<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 3 Agents & Prompts · fetched 2026-11-13 -->

# Agents & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/narration-guard.ts](src/agent/narration-guard.ts)
- [src/agent/teacher-agent.ts](src/agent/teacher-agent.ts)
- [src/agent/tools.ts](src/agent/tools.ts)
- [src/agent/tools/send-to-user.ts](src/agent/tools/send-to-user.ts)
- [src/core/question-core.ts](src/core/question-core.ts)
- [tests/narration-guard.test.ts](tests/narration-guard.test.ts)
- [tests/question-core.test.ts](tests/question-core.test.ts)
- [tests/question-tools.test.ts](tests/question-tools.test.ts)
- [tests/send-to-user.test.ts](tests/send-to-user.test.ts)

</details>



The agent layer in LearnHarness provides the interactive intelligence powering teaching loops, probing sessions, practice challenges, specialized subagents, tool execution, and prompt composition. The entire agent architecture is built around a stateless per-turn request model where the persistent transcript acts as the source of truth, and agents are dynamically reconstructed on each turn [src/agent/teacher-agent.ts:23-29]().

For deep technical details, see the child pages:
- [Teacher & Prober Agents](#3.1)
- [Practice Agents](#3.2)
- [Tool Suite](#3.3)
- [Subagents (Research, PDF, Visuals, Demos)](#3.4)
- [Prompt System](#3.5)
- [Models, Keys & Cost](#3.6)
- [Provider Integrations](#3.7)

```mermaid
graph TD
    subgraph "Natural Language Space"
        TeacherRole["Teacher Agent (Explaining & Socratic Guidance)"]
        ProberRole["Prober Agent (Diagnostic Edge Finding)"]
        PracticeRole["Practice Agent (Problem Pose & Conclude)"]
        Subagents["Subagents (Research, Visuals, Demos, PDFs)"]
    end

    subgraph "Code Entity Space"
        TeacherCode["src/agent/teacher-agent.ts:composeInstructions"]
        ProberCode["src/agent/teacher-agent.ts:AgentKind"]
        PracticeCode["src/agent/tools/practice.ts:practiceTools"]
        RunnerCode["src/agent/subagents/pi-run.ts:runSubagent"]
    end

    TeacherRole --> TeacherCode
    ProberRole --> ProberCode
    PracticeRole --> PracticeCode
    Subagents --> RunnerCode
```
*Sources: [src/agent/teacher-agent.ts:47-79](), [src/agent/tools/practice.ts:1-17](), [src/agent/subagents/pi-run.ts:60-88]()*

---

## 3.1 Teacher & Prober Agents

The teaching subsystem splits responsibilities across two distinct agents sharing the same conversation transcript: the **Prober** and the **Teacher** [src/agent/teacher-agent.ts:23-29](). The Prober evaluates learner edge cases and administers diagnostic checks, while the Teacher delivers structured instruction using Socratic or expository methods [src/agent/teacher-agent.ts:9-16](). 

For full details on agent loops, phase splits, and planning prompts, see [Teacher & Prober Agents](#3.1).

*Sources: [src/agent/teacher-agent.ts:23-30]()*

---

## 3.2 Practice Agents

Practice agents manage interactive problem-solving cycles. They present doctrine-aligned challenges, handle pose/conclude flows, evaluate solutions, and apply self-healing tool patterns when errors occur during user interaction [src/agent/teacher-agent.ts:17-18]().

For full details on practice tools and recovery flows, see [Practice Agents](#3.2).

*Sources: [src/agent/teacher-agent.ts:17-18](), [src/agent/tools/practice.ts:1-17]()*

---

## 3.3 Tool Suite

The LearnHarness tool suite exposes domain-specific capabilities to agents, including question authoring (`quiz`, `ask_user_question`), plan manipulation, knowledge graph traversal, and filesystem/web/PDF operations. All tool executions are validated and dispatched via standardized handlers [src/agent/teacher-agent.ts:9-16]().

For complete tool definitions and dispatch logic, see [Tool Suite](#3.3).

*Sources: [src/agent/teacher-agent.ts:9-16](), [src/agent/tools.ts:1-20]*

---

## 3.4 Subagents (Research, PDF, Visuals, Demos)

Specialized background subagents execute complex multi-turn workflows using the shared subagent runner (`runSubagent`) [src/agent/subagents/pi-run.ts:62-88](). This includes the **PDF reader** [src/agent/subagents/pdf-reader.ts:11-24](), **visual-maker** (SVG authoring and verification via rendering) [src/agent/subagents/visual-maker.ts:10-31](), and **demo-builder** (interactive HTML/JS artifact creation with headless browser testing) [src/agent/subagents/demo-builder.ts:11-26]().

For detailed workflows, headless browser integration, and verification loops, see [Subagents (Research, PDF, Visuals, Demos)](#3.4).

*Sources: [src/agent/subagents/pi-run.ts:60-88]() *

---

## 3.5 Prompt System

```mermaid
graph TD
    subgraph "Prompt Assembly Space"
        Base["src/agent/system-prompt.md"]
        SharedFragments["src/agent/prompts/shared/*.md"]
        AgentFragments["src/agent/prompts/teacher/*.md or prober/*.md"]
        Overrides["src/store/prompt-overrides.ts"]
    end

    subgraph "Composition Pipeline"
        SegmentDiscovery["src/agent/prompt-segments.ts:effectivePromptSegments"]
        Composer["src/agent/teacher-agent.ts:composeInstructions"]
    end

    Base --> SegmentDiscovery
    SharedFragments --> SegmentDiscovery
    AgentFragments --> SegmentDiscovery
    Overrides --> SegmentDiscovery
    SegmentDiscovery --> Composer
```
*Sources: [src/agent/teacher-agent.ts:72-79](), [src/store/prompt-overrides.ts:1-50]*

Prompts are assembled dynamically per request by combining a foundational shared base prompt [src/agent/system-prompt.md:1-11](), numeric-prefixed markdown fragments from agent-specific directories, and shared mechanics appendices [src/agent/prompts/README.md:1-8](). The prompt system supports user overrides managed via persistent configuration ledgers [src/agent/teacher-agent.ts:51-71]().

For details on segment composition, markdown layers, and override resolution, see [Prompt System](#3.5).

*Sources: [src/agent/teacher-agent.ts:51-79]()*

---

## 3.6 Models, Keys & Cost

LearnHarness utilizes a model catalog and Bring-Your-Own-Key (BYOK) architecture to resolve LLM providers, manage authentication keys [src/agent/models.ts:1-7](), and track usage and token costs across chat turns and background subagent runs [src/agent/teacher-agent.ts:91-95]().

For model definitions, key storage strategies, and pricing telemetry, see [Models, Keys & Cost](#3.6).

*Sources: [src/agent/teacher-agent.ts:91-95](), [src/agent/models.ts:1-7]*

---

## 3.7 Provider Integrations

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClaudeCLI["Claude Code CLI Harness"]
        ChatGPTServ["ChatGPT Subscription Bridge"]
        CustomEp["Custom OpenAI-Compatible Endpoints"]
    end

    subgraph "Code Entity Space"
        ClaudeBridge["src/agent/claude-code"]
        SubCycle["src/agent/subscription-request-cycle.ts"]
        ModelCatalog["src/agent/models.ts:piEngineFor"]
    end

    ClaudeCLI --> ClaudeBridge
    ChatGPTServ --> SubCycle
    CustomEp --> ModelCatalog
```
*Sources: [src/agent/models.ts:1-7](), [src/agent/subscription-request-cycle.ts:1-30]*

Beyond standard API keys, LearnHarness supports non-API-key provider backends and local subscription bridges. This includes integration with the Claude Code CLI harness for local binary discovery and event stream parsing [src/agent/claude-code](), the ChatGPT subscription OAuth/IPC bridge [src/agent/subscription-request-cycle.ts:1-30](), and custom OpenAI-compatible endpoints configured through the settings layer.

For full architectural details on non-API-key backends, CLI parsing, and subscription bridges, see [Provider Integrations](#3.7).

*Sources: [src/agent/subscription-request-cycle.ts:1-30]()*

---

