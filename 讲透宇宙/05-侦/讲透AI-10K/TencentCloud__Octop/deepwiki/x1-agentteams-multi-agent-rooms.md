<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · extra page AgentTeams & Multi-Agent Rooms · fetched 2026-11-19 -->

# AgentTeams & Multi-Agent Rooms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx](dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx)
- [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx](dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx)
- [dashboard/src/pages/Chat/components/ChatTitleBar.tsx](dashboard/src/pages/Chat/components/ChatTitleBar.tsx)
- [dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx](dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx)
- [dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts](dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts)
- [dashboard/src/pages/Chat/hooks/useCollapseThinking.ts](dashboard/src/pages/Chat/hooks/useCollapseThinking.ts)
- [dashboard/src/pages/Chat/utils/messageGrouping.test.ts](dashboard/src/pages/Chat/utils/messageGrouping.test.ts)
- [dashboard/src/pages/Chat/utils/messageGrouping.ts](dashboard/src/pages/Chat/utils/messageGrouping.ts)
- [docs/expert-teams.md](docs/expert-teams.md)
- [src/octop/infra/agents/teams/__init__.py](src/octop/infra/agents/teams/__init__.py)
- [src/octop/infra/agents/teams/team_manager.py](src/octop/infra/agents/teams/team_manager.py)
- [src/octop/infra/agents/teams/template/AGENTS.md](src/octop/infra/agents/teams/template/AGENTS.md)
- [src/octop/infra/agents/teams/template/SOUL.md](src/octop/infra/agents/teams/template/SOUL.md)
- [src/octop/infra/db/repos/sessions.py](src/octop/infra/db/repos/sessions.py)
- [src/octop/infra/gateway/slash/handlers/memory.py](src/octop/infra/gateway/slash/handlers/memory.py)
- [src/octop/infra/gateway/threads.py](src/octop/infra/gateway/threads.py)
- [tests/unit/db/test_repo_sessions_threads.py](tests/unit/db/test_repo_sessions_threads.py)
- [tests/unit/gateway/test_global_processor_team.py](tests/unit/gateway/test_global_processor_team.py)

</details>



## Purpose and Scope

This page details the multi-agent team subsystem in Octop, covering the `TeamManager` runtime, peer session isolation via `ThreadRegistry`, the `ask_agent` dispatch protocol between hosts and member experts, team thread models, and frontend live stream rendering with wrap-up semantics.

---

## 1. TeamManager & Room Architecture

The multi-agent team architecture relies on a designated team host (a wrapped expert configured with team system prompts) that coordinates one or more member experts [src/octop/infra/agents/teams/team_manager.py:1-10](). While the harness engine manages core execution and tool invocations, `TeamManager` coordinates room-side state, project history, and peer communication streams [src/octop/infra/agents/teams/team_manager.py:100-118]().

The host agent uses a specialized runtime briefing combined with custom system prompts via `host_system_prompt()` [src/octop/infra/agents/teams/team_manager.py:87-97](). Member agents operate as independent expert nodes accessed through the `ask_agent` tool dispatch [src/octop/infra/agents/teams/team_manager.py:1-4]().

### Diagram: Team Room Dispatch Architecture (Natural Language to Code Entity)

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    UserPrompt["User Team Room Query"] --> HostAgent["Team Host Agent"]
    HostAgent -->|"Delegate Task"| MemberAgent["Member Expert (e.g. Researcher/Doctor)"]
    MemberAgent -->|"Synthesized Findings"| HostAgent
    HostAgent -->|"Final Wrap-up"| UserResponse["User Interface Output"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    GlobalProc["GlobalProcessor\nsrc/octop/infra/gateway/process/processor.py"] --> TeamMgr["TeamManager\nsrc/octop/infra/agents/teams/team_manager.py"]
    TeamMgr -->|"prepare_peer_session()"| ThreadReg["ThreadRegistry\nsrc/octop/infra/gateway/threads.py"]
    TeamMgr -->|"compose_followup()"| InboxMsg["InboxMessage / ReplyEvent\noctop_harness.teams"]
    ChatStore["chatStore.teamStream.test.ts\nStreaming State"] --> MsgGroup["groupConsecutiveAssistantMessages()\ndashboard/src/pages/Chat/utils/messageGrouping.ts"]
  end

  HostAgent -.-> TeamMgr
  MemberAgent -.-> InboxMsg
  UserResponse -.-> ChatStore
```
Sources: `src/octop/infra/agents/teams/team_manager.py:1-118`, `src/octop/infra/gateway/threads.py:13-79`, `dashboard/src/pages/Chat/utils/messageGrouping.ts:153-196`

---

## 2. Team Room Thread Model & Routing

Team rooms require specialized thread and session isolation so that peer dispatches do not collide with standard 1:1 direct message (DM) histories. The `ThreadRegistry` class constructs unique session keys and manages thread bindings [src/octop/infra/gateway/threads.py:13-79]().

When a team host delegates a task to a member via `ask_agent`, `ThreadRegistry.peer_room_session_key()` generates a session key scoped to the specific room thread ID [src/octop/infra/gateway/threads.py:58-79](). This isolates the member's execution context from its global 1:1 DM channel [src/octop/infra/agents/teams/team_manager.py:148-161]().

```python
# Session key structure for team rooms and peer calls
session_key = ThreadRegistry.peer_room_session_key(
    source_session_key,
    agent_id,
    room_thread_id=room_thread_id,
    group=True
)
```

The underlying database representation is managed by `SessionRepo`, which upserts sessions with backfilled channel metadata and routing properties [src/octop/infra/db/repos/sessions.py:111-172]().

### Diagram: Thread Routing & Storage Flow

```mermaid
graph TD
  Req["Incoming ask_agent Call"] --> Reg["ThreadRegistry.peer_room_session_key()\nsrc/octop/infra/gateway/threads.py"]
  Reg --> Check["SessionRepo.get()\nsrc/octop/infra/db/repos/sessions.py"]
  Check -->|Exists| UseThread["Reuse bound thread_id"]
  Check -->|Missing| InsertThread["ThreadRepo.insert()\nsrc/octop/infra/db/repos/threads.py"]
  InsertThread --> UpsertSession["SessionRepo.upsert()\nsrc/octop/infra/db/repos/sessions.py"]
  UpsertSession --> ActiveSession["Active Member Session Ready"]
```
Sources: `src/octop/infra/gateway/threads.py:58-184`, `src/octop/infra/db/repos/sessions.py:111-172`

---

## 3. The `ask_agent` Dispatch & Peer Session Coordination

The `TeamManager` handles the lifecycle of an `ask_agent` call through `prepare_peer_session()`, which initializes peer threads, stores dispatched prompts, and sets up session structures for member execution [src/octop/infra/agents/teams/team_manager.py:125-186]().

1. **Group and Peer Detection**: `_is_group_dispatch()` determines whether the delegation occurs within a multi-agent room context [src/octop/infra/agents/teams/team_manager.py:134]().
2. **Assignment Text Generation**: The system builds structured assignment descriptions for the member expert [src/octop/infra/agents/teams/team_manager.py:139]().
3. **Stashing Peer Prompts**: `stash_peer_prompt()` caches the context required for the member agent to understand its assignment within the room [src/octop/infra/agents/teams/team_manager.py:142-147]().
4. **Follow-up Composition**: `GlobalProcessor.compose_followup()` formats the returning findings or error states, injecting member answers into the host's wake-up prompt while enforcing character limits [tests/unit/gateway/test_global_processor_team.py:80-134]().

```python
def test_compose_followup_truncates_long_member_result(processor_env: dict) -> None:
    # Truncation logic ensures fan-in history stays lean under _FOLLOWUP_RESULT_MAX_CHARS
    ...
```
Sources: `src/octop/infra/agents/teams/team_manager.py:125-186`, `tests/unit/gateway/test_global_processor_team.py:80-134`

---

## 4. Team Stream Rendering & Wrap-up Semantics

On the frontend, multi-agent room streams interleave tokens and tool executions from both the host and various member experts. The chat store and UI components process these streams to maintain clean separation between speakers [dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts:12-85]().

### Speaker Grouping & Message Partitioning

* **`sameStreamingSpeaker()`**: In team rooms, every frame is explicitly stamped with an `agent_id`. Unlabeled tokens are never aliased to the host in team mode to prevent distinct member streams from merging [dashboard/src/pages/Chat/utils/messageGrouping.ts:22-37]().
* **`groupConsecutiveAssistantMessages()`**: Groups assistant and tool rows into unified turns while breaking groups when the speaker ID changes or when a team wrap-up flag is encountered [dashboard/src/pages/Chat/utils/messageGrouping.ts:153-196]().
* **`findSpeakerThreadToContinue()`**: Allows team members to keep a single answer bubble across completed ReAct tool iterations while treating completed host dispatches as turn breaks for subsequent wrap-ups [dashboard/src/pages/Chat/utils/messageGrouping.ts:78-117]().

### Diagram: Frontend Stream Ingestion to Render Pipeline (Natural Language to Code Entity)

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
  WsStream["WebSocket Stream (Host + Member Chunks)"] --> LiveIngest["Live Team Room Chat View"]
  LiveIngest --> FoldedThinking["Collapsed Thinking & Tool Summaries"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
  WsStream --> IngestFn["ingestHarnessChunk()\ndashboard/src/pages/Chat/hooks/chatStore.ts"]
  IngestFn --> Grouping["groupConsecutiveAssistantMessages()\ndashboard/src/pages/Chat/utils/messageGrouping.ts"]
  Grouping --> ProcessSummary["AssistantProcessSummary\ndashboard/src/pages/Chat/components/AssistantProcessSummary.tsx"]
  ProcessSummary --> TurnBlocks["TurnProcessBlocks\ndashboard/src/pages/Chat/components/TurnProcessBlocks.tsx"]
  TurnBlocks --> StorageKey["useCollapseThinking()\ndashboard/src/pages/Chat/hooks/useCollapseThinking.ts"]
  end

  FoldedThinking -.-> ProcessSummary
```
Sources: `dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts:12-85`, `dashboard/src/pages/Chat/utils/messageGrouping.ts:22-196`, `dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:67-195`, `dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx:32-117`, `dashboard/src/pages/Chat/hooks/useCollapseThinking.ts:16-21`

### UI State and Collapse Preferences

Team rooms default to collapsed thinking and tool execution logs while streaming to reduce visual clutter during multi-agent consultations [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:77](). This is governed by `useCollapseThinking(isTeam)` which stores preferences under dedicated keys (`octop:collapse-thinking:team` vs solo) in local storage [dashboard/src/pages/Chat/hooks/useCollapseThinking.ts:4-21]().
Sources: `dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:67-197`, `dashboard/src/pages/Chat/hooks/useCollapseThinking.ts:1-21`

---

