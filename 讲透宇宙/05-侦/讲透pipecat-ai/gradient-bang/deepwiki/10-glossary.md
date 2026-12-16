<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 10 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [client/app/.ladle/components.tsx](client/app/.ladle/components.tsx)
- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/components/MapZoomControls.tsx](client/app/src/components/MapZoomControls.tsx)
- [client/app/src/components/SectorMap.tsx](client/app/src/components/SectorMap.tsx)
- [client/app/src/components/panels/BigMapPanel.tsx](client/app/src/components/panels/BigMapPanel.tsx)
- [client/app/src/components/panels/MiniMapPanel.tsx](client/app/src/components/panels/MiniMapPanel.tsx)
- [client/app/src/components/screens/ScreenContainer.tsx](client/app/src/components/screens/ScreenContainer.tsx)
- [client/app/src/fx/map/SectorMapFX.tsx](client/app/src/fx/map/SectorMapFX.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stores/mapSlice.ts](client/app/src/stores/mapSlice.ts)
- [client/app/src/stories/game.stories.tsx](client/app/src/stories/game.stories.tsx)
- [client/app/src/stories/map.stories.tsx](client/app/src/stories/map.stories.tsx)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/constants.ts](client/app/src/types/constants.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [client/app/src/utils/map.ts](client/app/src/utils/map.ts)
- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/_shared/version.ts](deployment/supabase/functions/_shared/version.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/__init__.py](src/gradientbang/__init__.py)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)
- [uv.lock](uv.lock)

</details>



This glossary provides definitions for the domain-specific language, technical architecture terms, and UI concepts used throughout the Gradient Bang codebase.

## Game Concepts

Core mechanics and entities within the Gradient Bang universe.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **Sector** | A discrete location in the hex-grid universe. Contains coordinates, regions, and potential objects (Ports, Garrisons, Salvage). | `Sector` interface in [client/app/src/types/global.d.ts:151-165]() |
| **Warp Power** | The resource required for ship movement between sectors. Recharged at Mega-Ports or transferred between ships. | `ShipSelf.warp_power` in [client/app/src/types/global.d.ts:102-103]() |
| **Garrison** | A player-deployed defensive unit in a sector. Modes include `offensive`, `defensive`, and `toll`. | `Garrison` interface in [client/app/src/types/global.d.ts:128-138]() |
| **Fedspace** | Federation Space. High-security sectors where specific combat rules apply and Mega-Ports are located. | `isBorderSector` usage in [client/app/src/fx/map/SectorMapFX.tsx:1-1]() |
| **Mega-Port** | Specialized ports (usually central hubs) that offer services like ship purchasing and warp power sales. | `megaPort` style in [client/app/src/fx/map/SectorMapFX.tsx:119-119]() |
| **Port Code** | A 3-character string representing the trade configuration (Buying/Selling) of commodities at a port. | `PortBase.code` in [client/app/src/types/global.d.ts:210-210]() |
| **Salvage** | Remains of destroyed ships or dumped cargo. Can be collected for credits, scrap, or resources. | `Salvage` interface in [client/app/src/types/global.d.ts:180-205]() |
| **Hyperspace** | The state of a ship during transit between sectors. Movement events track start and completion. | `MovementStartMessage` in [client/app/src/types/messages.ts:100-103]() |
| **Toll** | A credit fee extracted from ships passing through a sector containing a Garrison in `toll` mode. | `Garrison.toll_amount` in [client/app/src/types/global.d.ts:136-136]() |

**Sources:** [client/app/src/types/global.d.ts](), [client/app/src/types/messages.ts](), [client/app/src/fx/map/SectorMapFX.tsx]()

---

## Technical Terms

Infrastructure and AI-specific terminology for the Pipecat-based agent system.

### RTVI (Real-Time Voice Interface)
The protocol used for communication between the web client and the Pipecat bot. It handles audio streaming and JSON control messages.
*   **Implementation:** `RTVIProcessor` handles message framing.
*   **Code:** [src/gradientbang/pipecat_server/bot.py:52-55](), [client/app/src/GameContext.tsx:3-4]()

### AgentBus
An internal message bus used by the `MainAgent` to coordinate between the `VoiceAgent` (handling player speech) and multiple `TaskAgent` instances.
*   **Code:** `AgentBus` in [src/gradientbang/pipecat_server/subagents/voice_agent.py:49-54]()

### EventRelay
A service that routes game events to either the UI (via RTVI) or the LLM context (via message injection).
*   **Code:** `EventRelay` class in [src/gradientbang/pipecat_server/subagents/voice_agent.py:46-46]()

### Local Pooler Mode
A performance optimization where the bot connects directly to the PostgreSQL database via a session pooler, bypassing Edge Function HTTP overhead.
*   **Code:** Enabled via `LOCAL_API_POSTGRES_URL` in [README.md:142-145]()

### Inference Gate
Logic that prevents the LLM from generating a response while it is still waiting for tool outputs or while the bot is currently speaking.
*   **Code:** `PreLLMInferenceGate` and `PostLLMInferenceGate` in [src/gradientbang/pipecat_server/bot.py:89-93]()

### Async Tool Pattern
A pattern where a tool call (like `start_task`) returns immediately to the LLM, but the actual game logic continues in a background `TaskAgent`.
*   **Code:** `start_task` tool in [src/gradientbang/pipecat_server/subagents/voice_agent.py:57-57]()

### Context Summarization
The process of condensing LLM conversation history to fit within token limits while retaining key game state information.
*   **Code:** `LLMAutoContextSummarizationConfig` in [src/gradientbang/pipecat_server/bot.py:65-68]()

**Sources:** [src/gradientbang/pipecat_server/bot.py](), [src/gradientbang/pipecat_server/subagents/voice_agent.py](), [README.md]()

---

## UI & Visual Terms

Frontend terminology for the React/Three.js client.

*   **UIMode:** Switches the main view between the `tasks` interface and the `map` interface. [client/app/src/types/global.d.ts:285-285]()
*   **SectorMapFX:** The canvas-based renderer for the 2D tactical map, handling hex grids and lanes. [client/app/src/fx/map/SectorMapFX.tsx:24-69]()
*   **Dither Mask:** A visual effect used in the starfield or UI to create transparency patterns.
*   **Elbow / Visor:** Design tokens for the sci-fi "bracketed" UI layout used in panel styling. [client/app/src/types/global.d.ts:287-287]()
*   **DiamondFX:** Visual controller for UI frame animations. [client/app/src/stores/game.ts:5-5]()
*   **Ladle:** The component development environment used for isolated UI testing. [README.md:151-153]()

**Sources:** [client/app/src/types/global.d.ts](), [client/app/src/fx/map/SectorMapFX.tsx](), [README.md]()

---

## Gameplay & Logic Terms

Terms relating to the simulation and player progression.

*   **Steering:** Adjusting the parameters of a currently running task using `steer_task`. [src/gradientbang/prompts/agents/voice_agent.md:125-128]()
*   **Corp Ship:** A ship owned by a corporation. A player can manage up to 3 concurrent tasks for corp ships. [src/gradientbang/pipecat_server/subagents/voice_agent.py:66-67]()
*   **Combat Tick:** A round in turn-based combat. Rounds resolve and emit `combat.round_resolved`. [client/app/src/types/messages.ts:276-281]()
*   **Contracts:** Implicit agreements, such as paying a toll to a garrison to ensure safe passage. [CHANGELOG.md:52-52]()
*   **Commodities:** The three primary resources traded at ports:
    *   **QF:** `quantum_foam`
    *   **RO:** `retro_organics`
    *   **NS:** `neuro_symbolics`
    *   **Code:** [client/app/src/types/global.d.ts:77-77]()

**Sources:** [src/gradientbang/pipecat_server/subagents/voice_agent.py](), [src/gradientbang/prompts/agents/voice_agent.md](), [client/app/src/types/global.d.ts]()

---

## Architecture Diagrams

### From Natural Language to Code Entities (Voice Pipeline)

The following diagram bridges the user's spoken intent to the internal classes and files that process it.

```mermaid
graph TD
    UserSpeech["'Move to Sector 5'"] -- "STT (Deepgram)" --> TranscribedText["Text Frame"]
    
    subgraph "Voice Bot Pipeline (src/gradientbang/pipecat_server/bot.py)"
        TranscribedText --> RTVI["RTVIProcessor"]
        RTVI -- "User Message" --> LLM["LLMService"]
        LLM -- "start_task tool call" --> VoiceAgent["VoiceAgent (subagents/voice_agent.py)"]
    end

    subgraph "Execution Layer"
        VoiceAgent -- "spawn_agent" --> TaskAgent["TaskAgent (subagents/task_agent.py)"]
        TaskAgent -- "RPC call" --> DB["Supabase/Postgres"]
    end

    DB -- "event.emitted" --> Relay["EventRelay"]
    Relay -- "Appends to context" --> LLM
    Relay -- "ServerMessage" --> RTVI
    RTVI -- "JSON Frame" --> WebClient["GameProvider (client/app/src/GameContext.tsx)"]
```
**Sources:** [src/gradientbang/pipecat_server/bot.py](), [src/gradientbang/pipecat_server/subagents/voice_agent.py](), [client/app/src/GameContext.tsx]()

### Game State Management (Frontend)

This diagram shows how inbound server messages are mapped to specific store logic.

```mermaid
graph LR
    subgraph "Inbound Message (client/app/src/types/messages.ts)"
        Msg["ServerMessage"]
    end

    subgraph "GameProvider (client/app/src/GameContext.tsx)"
        Handler["useRTVIClientEvent(ServerMessage)"]
    end

    subgraph "State Updates"
        Handler -- "applyCombatRoundResolvedState" --> Combat["Combat Utils (utils/combat.ts)"]
        Handler -- "dispatchAction" --> Store["useGameStore (stores/game.ts)"]
    end

    Store -- "Render" --> MapFX["SectorMapFX (fx/map/SectorMapFX.tsx)"]
```
**Sources:** [client/app/src/GameContext.tsx](), [client/app/src/types/messages.ts](), [client/app/src/stores/game.ts]()