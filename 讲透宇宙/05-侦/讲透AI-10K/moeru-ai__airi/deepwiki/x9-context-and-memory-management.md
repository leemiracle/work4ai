<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Context and Memory Management · fetched 2026-11-19 -->

# Context and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.fr.md](docs/README.fr.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko-KR.md](docs/README.ko-KR.md)
- [docs/README.md](docs/README.md)
- [docs/README.ru-RU.md](docs/README.ru-RU.md)
- [docs/README.vi.md](docs/README.vi.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [docs/ai/adr/2026-10-10-skills-automations-and-memory.md](docs/ai/adr/2026-10-10-skills-automations-and-memory.md)
- [packages/stage-pages/src/pages/settings/modules/memory-long-term-memories.search.ts](packages/stage-pages/src/pages/settings/modules/memory-long-term-memories.search.ts)
- [packages/stage-pages/src/pages/settings/modules/memory-long-term-memories.vue](packages/stage-pages/src/pages/settings/modules/memory-long-term-memories.vue)
- [packages/stage-ui/src/composables/use-data-maintenance.browser.test.ts](packages/stage-ui/src/composables/use-data-maintenance.browser.test.ts)
- [packages/stage-ui/src/composables/use-data-maintenance.ts](packages/stage-ui/src/composables/use-data-maintenance.ts)
- [packages/stage-ui/src/database/repos/__mocks__/memory.repo.ts](packages/stage-ui/src/database/repos/__mocks__/memory.repo.ts)
- [packages/stage-ui/src/database/repos/memory.repo.ts](packages/stage-ui/src/database/repos/memory.repo.ts)
- [packages/stage-ui/src/services/airi-card-modules.ts](packages/stage-ui/src/services/airi-card-modules.ts)
- [packages/stage-ui/src/stores/memory.browser.test.ts](packages/stage-ui/src/stores/memory.browser.test.ts)
- [packages/stage-ui/src/stores/memory.ts](packages/stage-ui/src/stores/memory.ts)
- [packages/stage-ui/src/stores/modules/airi-card-inheritance.test.ts](packages/stage-ui/src/stores/modules/airi-card-inheritance.test.ts)
- [packages/stage-ui/src/tools/memory.test.ts](packages/stage-ui/src/tools/memory.test.ts)
- [packages/stage-ui/src/tools/memory.ts](packages/stage-ui/src/tools/memory.ts)

</details>



This page documents the context boundary system, long-term memory architecture, auto-trimming policies, and context summarization layers used across AIRI's core agentic systems and specialized bot modules (such as the Minecraft Bot). For details on the Brain's event loop, see **4.1.1 Brain Architecture**. For character orchestration and spark notifications, see **3.6.3 Character Orchestrator and Spark Protocol**.

---

## 1. Overview of Context and Memory Systems

AIRI employs a multi-layered memory and context architecture designed to balance real-time conversational responsiveness with long-term persistence, cross-session recall, and token window safety:

1. **Active Context**: Current message turns and reactive environmental snapshots included directly in the LLM conversation history. For instance, the Minecraft Bot caps active history at a sliding window of 200 messages (`MAX_CONVERSATION_HISTORY_MESSAGES`) [services/minecraft/src/cognitive/conscious/brain.ts:232]().
2. **Archived Contexts**: Summarized records of older interactions that grow linearly rather than quadratically, preventing $O(\text{turns}^2)$ token bloat during extended runtime sessions [services/minecraft/src/cognitive/conscious/brain.ts:99-103]().
3. **Long-Term Memory Index**: Persistent fact repositories backed by IndexedDB, associating entries with specific character persona cards or general scopes [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:54-65]().
4. **Reflex/Reactive Context**: On-demand sampled environmental metrics (e.g., player status, coordinates, tool schemas) injected dynamically during prompt assembly [services/minecraft/src/cognitive/reflex/context.ts:1-163]().

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:81-242](), [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:54-65](), [services/minecraft/src/cognitive/reflex/context.ts:1-163]()

---

## 2. Active Context and Sliding Windows

### Active State and Module Resolution

Active conversation history is maintained within state stores and agent wrappers. Card-level module selections and overrides (such as model and provider bindings) are resolved against global defaults using helper functions like `resolveModuleSelection()` and `clearModuleSelections()` [packages/stage-ui/src/services/airi-card-modules.ts:11-50]().

**Diagram: Active Context and Card Module Flow (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        A["Active Conversation Turn"]
        B["Card Persona Settings"]
        C["Sliding Window History"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CH["conversationHistory: Message[]\n(services/minecraft/src/cognitive/conscious/brain.ts:85)"]
        RMS["resolveModuleSelection()\n(packages/stage-ui/src/services/airi-card-modules.ts:11-18)"]
        CMS["clearModuleSelections()\n(packages/stage-ui/src/services/airi-card-modules.ts:27-50)"]
        BC["Brain class\n(services/minecraft/src/cognitive/conscious/brain.ts:81-88)"]
    end

    A --> CH
    B --> RMS
    B --> CMS
    CH --> BC
    RMS --> BC
```

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:81-88](), [packages/stage-ui/src/services/airi-card-modules.ts:11-50]()

---

## 3. Long-Term Memory and Fact Indexing

As established in AIRI's architectural specification for memory and skills, long-term memory consists of an index paired with individual fact entries [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:54-65]():

- **Identifiers & Storage**: Fact entries are assigned UUIDv7 identifiers upon creation and persisted in IndexedDB via `memory.repo.ts` [packages/stage-ui/src/database/repos/memory.repo.ts:1-1](), [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:57]().
- **Character Scoping**: Entries are tied to specific character persona cards by default, preventing cross-card data leaks. Owners can flag entries as *general* in settings so all cards inherit them [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:61-63]().
- **Synchronization**: Multi-window synchronization utilizes synchronized Pinia plugins and locking mechanisms to prevent race conditions during memory writes or deletions [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:59]().

**Diagram: Long-Term Memory Architecture (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Concepts"]
        M1["Character Fact Memory"]
        M2["General Global Memory"]
        M3["Memory Fact Index"]
    end

    subgraph CodeSpace["Code Entities"]
        MEM_STORE["useMemoryStore()\n(packages/stage-ui/src/stores/memory.ts:1-1)"]
        MEM_REPO["memoryRepo\n(packages/stage-ui/src/database/repos/memory.repo.ts:1-1)"]
        MEM_TOOL["memoryTools\n(packages/stage-ui/src/tools/memory.ts:1-1)"]
    end

    M1 --> MEM_STORE
    M2 --> MEM_STORE
    M3 --> MEM_REPO
    MEM_STORE --> MEM_REPO
    MEM_STORE --> MEM_TOOL
```

Sources: [docs/ai/adr/2026-10-10-skills-automations-and-memory.md:54-65](), [packages/stage-ui/src/stores/memory.ts:1-1](), [packages/stage-ui/src/database/repos/memory.repo.ts:1-1](), [packages/stage-ui/src/tools/memory.ts:1-1]()

---

## 4. Context Summarization and Token Optimization

To prevent prompt bloat and manage token consumption during lengthy runs, AIRI applies specialized transformation and summarization steps:

1. **Reflex View Transformation**: Low-level telemetry or environmental attributes (e.g., in-game health and coordinates) are transformed into readable natural language narratives via `buildConsciousContextView()` [services/minecraft/src/cognitive/conscious/context-view.ts:8-27]().
2. **Tool Description Abbreviation**: Verbose JSON schema definitions and tool descriptions are shortened using `abbreviateToolDescription()` to preserve token budget for core conversation history [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:107-125]().

Sources: [services/minecraft/src/cognitive/conscious/context-view.ts:8-27](), [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:107-125]()

---

## 5. Memory Trimming, Safety Guards, and Data Maintenance

### Auto-Trimming and Purging

- **Sliding Window Limits**: Active conversation history is automatically sliced to maintain a maximum of 200 turns (`MAX_CONVERSATION_HISTORY_MESSAGES`) [services/minecraft/src/cognitive/conscious/brain.ts:232]().
- **Telemetry Cleanup**: Detailed `LlmLogEntry` objects purge raw message arrays after execution completes to avoid memory leaks [services/minecraft/src/cognitive/conscious/brain.ts:99-103]().
- **Data Maintenance**: The `useDataMaintenance()` composable provides explicit hooks to wipe or reset active chat sessions, stored models, provider configs, and long-term memories across application states [packages/stage-ui/src/composables/use-data-maintenance.ts:33-162]().

### Safety Guards

- **No-Action Follow-Up Budget**: If the LLM produces zero actionable commands for 3 consecutive turns (`MAX_NO_ACTION_FOLLOWUP_BUDGET`), autonomous follow-ups are temporarily suspended [services/minecraft/src/cognitive/conscious/brain.ts:184-188]().
- **Error Burst Guard**: The runtime monitors execution errors, pausing autonomous loops if 3 errors occur within 5 turns [services/minecraft/src/cognitive/conscious/brain.ts:190-197]().

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:99-239](), [packages/stage-ui/src/composables/use-data-maintenance.ts:33-162]()

---

