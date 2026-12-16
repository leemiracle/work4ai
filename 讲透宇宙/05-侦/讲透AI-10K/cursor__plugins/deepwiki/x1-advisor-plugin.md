<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Advisor Plugin · fetched 2026-11-19 -->

# Advisor Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advisor/.cursor-plugin/plugin.json](advisor/.cursor-plugin/plugin.json)
- [advisor/CHANGELOG.md](advisor/CHANGELOG.md)
- [advisor/LICENSE](advisor/LICENSE)
- [advisor/README.md](advisor/README.md)
- [advisor/agents/advisor-subagent.md](advisor/agents/advisor-subagent.md)
- [advisor/assets/avatar.png](advisor/assets/avatar.png)
- [advisor/hooks/capture-response.sh](advisor/hooks/capture-response.sh)
- [advisor/hooks/hooks.json](advisor/hooks/hooks.json)
- [advisor/hooks/lib.sh](advisor/hooks/lib.sh)
- [advisor/skills/advisor/SKILL.md](advisor/skills/advisor/SKILL.md)

</details>



The Advisor plugin extends Cursor agents with a multi-model consultation protocol. It allows the main working model to consult a second, stronger model (pinned by default to Grok 4.6 at high reasoning effort) at critical project checkpoints: before making major decisions, when stuck on persistent errors, and prior to declaring a task complete. This wiki page provides a comprehensive technical reference for the plugin's architecture, state machine, checkpoint protocols, subagent definition, and event-driven hook infrastructure.

Sources: [`advisor/README.md:1-88]()`, [`advisor/.cursor-plugin/plugin.json:1-34]()`

---

## 1. Plugin Metadata and Component Architecture

The Advisor plugin is packaged as a developer tool component within the `cursor/plugins` repository. Its manifest configuration (`[advisor/.cursor-plugin/plugin.json:1-33]()`) registers its skills, agents, and hook suites.

```json
{
  "name": "advisor",
  "displayName": "Advisor",
  "version": "1.0.0",
  "skills": "./skills/",
  "agents": "./agents/",
  "hooks": "./hooks/hooks.json"
}
```

The plugin relies on convention-over-configuration layouts:
- **Skills (`skills/`)**: Houses the primary `/advisor` command logic (`[advisor/skills/advisor/SKILL.md:1-90]()`).
- **Agents (`agents/`)**: Houses the read-only consultation subagent (`[advisor/agents/advisor-subagent.md:1-48]()`).
- **Hooks (`hooks/`)**: Implements response capture, file edit tracking, consult logging, and end-of-turn nudges (`[advisor/hooks/hooks.json:1-27]()`, `[advisor/hooks/lib.sh:1-61]()`).

Sources: [`advisor/.cursor-plugin/plugin.json:1-34]()`, [`advisor/CHANGELOG.md:1-8]()`

---

## 2. Command Processing and State Management

The core interface is driven by the `/advisor` skill (`[advisor/skills/advisor/SKILL.md:19-31]()`), which interprets natural language commands and manages persistent project state inside `.cursor/advisor/state.json` (`[advisor/skills/advisor/SKILL.md:17-18]()`).

### Natural Language Space to Code Entity Mapping: Commands and State

The following diagram bridges user-facing command strings to the underlying script functions and state artifacts that process them.

```mermaid
flowchart TD
    UserInput["User types /advisor command"] --> SkillFile["advisor/skills/advisor/SKILL.md"]
    SkillFile --> StateWrite["Write .cursor/advisor/state.json"]
    HookInput["Hook execution event"] --> LibScript["advisor/hooks/lib.sh:advisor_bind_conversation"]
    LibScript --> StateUpdate["advisor/hooks/lib.sh:advisor_state_update"]
    StateUpdate --> StateFile[".cursor/advisor/state.json"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        SkillFile
        LibScript
        StateUpdate
        StateFile
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput
        HookInput
    end
```
Sources: [`advisor/skills/advisor/SKILL.md:19-67]()`, [`advisor/hooks/lib.sh:18-61]()`

### State File Schema and Conversation Binding

State lives at `.cursor/advisor/state.json` relative to the project root (`[advisor/skills/advisor/SKILL.md:17-18]()`). When enabled, hooks track active conversations using helper functions defined in `[advisor/hooks/lib.sh:1-61]()`.

```json
{
  "enabled": true,
  "model": "cursor-grok-4.6-xhigh",
  "nudge": true,
  "advisor_agent_id": null,
  "conversation_id": null,
  "transcript_path": null,
  "consults": 0,
  "last_consult_at": null,
  "enabled_at": "2026-03-30T00:00:00Z"
}
```

The function `advisor_bind_conversation` (`[advisor/hooks/lib.sh:42-61]()`) ensures that state updates only apply to the conversation that originally initialized the advisor, rejecting events from foreign conversations.

Sources: [`advisor/skills/advisor/SKILL.md:46-65]()`, [`advisor/hooks/lib.sh:42-61]()`

---

## 3. Checkpoint Protocols

To prevent excessive token consumption while maintaining high quality, the plugin enforces strict rules on *when* the advisor is consulted (`[advisor/skills/advisor/SKILL.md:70-80]()`). The main model must consult the advisor at exactly four categories of checkpoints:

1. **Before a Major Decision**: Choosing between conflicting architectures, performing schema/data migrations, deleting modules, altering public APIs, or touching security-sensitive code (auth, payments). Consultations occur once per plan, not per file (`[advisor/skills/advisor/SKILL.md:74-74]()`).
2. **When Stuck**: Encountering the same error or failing test after two genuine fix attempts, encountering unexplained behavior, or preparing to add workarounds (such as retry loops, `sleep` statements, broad `try/except` blocks, or disabled tests) (`[advisor/skills/advisor/SKILL.md:75-75]()`).
3. **Before Declaring Done**: On any task modifying logic or touching multiple files, a pre-completion consult must be performed before summarizing work (`[advisor/skills/advisor/SKILL.md:76-76]()`).
4. **On Request**: Explicit user invocation via `/advisor ask <question>` (`[advisor/skills/advisor/SKILL.md:77-77]()`).

Sources: [`advisor/skills/advisor/SKILL.md:70-80]()`

---

## 4. The Advisor Subagent (`advisor-subagent`)

The consultation target is a dedicated read-only subagent configured in `[advisor/agents/advisor-subagent.md:1-48]()`. 

### Natural Language Space to Code Entity Mapping: Checkpoints and Subagent Execution

```mermaid
flowchart TD
    NaturalTrigger["User/Agent Checkpoint Intent (Stuck/Decision/Done)"] --> SkillScript["advisor/skills/advisor/SKILL.md"]
    SkillScript --> BriefingGen["Briefing Generation"]
    BriefingGen --> AgentSpawn["Subagent Spawn (advisor/agents/advisor-subagent.md)"]
    AgentSpawn --> SubagentResult["Structured Verdict Output"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        SkillScript
        BriefingGen
        AgentSpawn
        SubagentResult
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NaturalTrigger
    end
```
Sources: [`advisor/agents/advisor-subagent.md:1-49]()`, [`advisor/skills/advisor/SKILL.md:81-90]()`

### Response Structure

The subagent responds concisely (under 400 words) using a structured evaluation template (`[advisor/agents/advisor-subagent.md:24-39]()`):
- **Verdict**: `proceed` | `proceed with changes` | `stop`
- **Why**: Two to three sentences explaining the reasoning.
- **Recommendations**: Specific actionable items with file paths or commands.
- **Risks / verify before done**: Potential failure modes and validation steps.
- **Answers**: Direct answers to questions raised in the briefing.
- **Confidence**: `high` | `medium` | `low` alongside failure conditions.

Sources: [`advisor/agents/advisor-subagent.md:20-40]()`

---

## 5. Hook Infrastructure and Event Tracking

The plugin registers four event hooks in `[advisor/hooks/hooks.json:1-27]()`:

| Hook Event | Script Target | Purpose |
| --- | --- | --- |
| `afterFileEdit` | `mark-pending.sh` | Creates a `.cursor/advisor/pending` marker indicating edits occurred since the last consult (`[advisor/hooks/hooks.json:4-8]()`). |
| `afterAgentResponse` | `capture-response.sh` | Captures the tail of the latest assistant response in `last-response.txt` (`[advisor/hooks/hooks.json:9-13]()`, `[advisor/hooks/capture-response.sh:1-20]()`). |
| `subagentStop` | `record-consult.sh` | Increments consult counters and appends verdicts to `log.md` (`[advisor/hooks/hooks.json:14-19]()`). |
| `stop` | `stop-hook.sh` | Nudges the agent to perform a pre-completion consult if unreviewed edits exist (`[advisor/hooks/hooks.json:20-25]()`). |

Sources: [`advisor/hooks/hooks.json:1-28]()`, [`advisor/hooks/capture-response.sh:1-20]()`, [`advisor/hooks/lib.sh:1-61]()`

---

## 6. Model Selection and Cost Profiles

By default, the advisor utilizes the latest Grok model configured at its maximum reasoning effort (`cursor-grok-4.6-xhigh`) (`[advisor/skills/advisor/SKILL.md:34-36]()`). Developers can override this by supplying an alternative subagent model slug via `/advisor <model>` (e.g., `/advisor composer-2.5`) (`[advisor/skills/advisor/SKILL.md:26-26]()`). Team policy restrictions and platform plan limits apply to the advisor subagent identically to standard subagents (`[advisor/README.md:58-60]()`).

Sources: [`advisor/skills/advisor/SKILL.md:34-45]()`, [`advisor/README.md:58-60]()`

---

