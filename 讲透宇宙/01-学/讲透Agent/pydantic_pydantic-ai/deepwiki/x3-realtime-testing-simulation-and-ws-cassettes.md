<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · extra page Realtime Testing: Simulation and WS Cassettes · fetched 2026-11-13 -->

# Realtime Testing: Simulation and WS Cassettes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/realtime/openai.md](docs/realtime/openai.md)
- [docs/realtime/overview.md](docs/realtime/overview.md)
- [pydantic_ai_slim/pydantic_ai/realtime/_inferred_lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/_inferred_lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/_lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py](pydantic_ai_slim/pydantic_ai/realtime/openai_live.py)
- [tests/realtime/cassettes/test_openai_live_ws/test_a_question_asked_while_a_tool_runs_is_delegated_once_the_round_settles.yaml](tests/realtime/cassettes/test_openai_live_ws/test_a_question_asked_while_a_tool_runs_is_delegated_once_the_round_settles.yaml)
- [tests/realtime/simulation/_cassette_replay.py](tests/realtime/simulation/_cassette_replay.py)
- [tests/realtime/simulation/_conformance.py](tests/realtime/simulation/_conformance.py)
- [tests/realtime/simulation/_findings.py](tests/realtime/simulation/_findings.py)
- [tests/realtime/simulation/_gemini.py](tests/realtime/simulation/_gemini.py)
- [tests/realtime/simulation/_invariants.py](tests/realtime/simulation/_invariants.py)
- [tests/realtime/simulation/_live.py](tests/realtime/simulation/_live.py)
- [tests/realtime/simulation/_openai_server.py](tests/realtime/simulation/_openai_server.py)
- [tests/realtime/simulation/_openai_simulation.py](tests/realtime/simulation/_openai_simulation.py)
- [tests/realtime/simulation/_simulation.py](tests/realtime/simulation/_simulation.py)
- [tests/realtime/simulation/_truth.py](tests/realtime/simulation/_truth.py)
- [tests/realtime/simulation/test_conformance.py](tests/realtime/simulation/test_conformance.py)
- [tests/realtime/simulation/test_invariants.py](tests/realtime/simulation/test_invariants.py)
- [tests/realtime/simulation/test_simulation.py](tests/realtime/simulation/test_simulation.py)
- [tests/realtime/test_openai_live.py](tests/realtime/test_openai_live.py)
- [tests/realtime/test_openai_live_ws.py](tests/realtime/test_openai_live_ws.py)

</details>



This page details the advanced testing infrastructure for Pydantic AI's realtime features, focusing on the simulation harness, invariant and conformance tests, and WebSocket cassette recording and replay. These mechanisms ensure the robustness and correctness of the [`RealtimeSession`][pydantic_ai.realtime.RealtimeSession] and its underlying protocol adapters across various model providers.

Sources:
- docs/realtime/overview.md:1-140
- tests/realtime/simulation/test_simulation.py:1-14

## Realtime Simulation Harness

The realtime simulation harness, implemented in `tests/realtime/simulation/`, provides a controlled execution environment to test the session's state machine against randomized and deterministic scenarios [tests/realtime/simulation/test_simulation.py:1-14](). It leverages the `hypothesis` library for stateful testing (`RuleBasedStateMachine`) to explore complex interleavings of client operations, provider behaviors, and network faults [tests/realtime/simulation/test_simulation.py:30-34]().

### Exploration and Invariant Checking

The `test_exploration` function [tests/realtime/simulation/test_simulation.py:85-93]() runs each provider's state machine (such as `OpenAIMachine`, `GeminiMachine`, `LiveMachine`) through randomized interleavings governed by `exploration_settings()` [tests/realtime/simulation/test_simulation.py:56-68, 70-80](). During these runs, a comprehensive set of invariants defined in `tests/realtime/simulation/_invariants.py` [tests/realtime/simulation/_invariants.py:1-75]() is evaluated after every step. These cover critical session aspects:

*   **History Integrity**: `history.mutated`, `history.removed`, `history.reordered`, `history.inserted` [tests/realtime/simulation/_invariants.py:15-21]() ensure that the message history remains consistent and append-only, with specific exceptions for tool returns and interrupted responses.
*   **Response Handling**: `response.duplicated`, `response.mixed` [tests/realtime/simulation/_invariants.py:22-23]() verify that server responses map correctly to [`ModelResponse`][pydantic_ai.messages.ModelResponse] objects.
*   **Waiting Behavior**: `wait.early` [tests/realtime/simulation/_invariants.py:24]() checks for premature returns from `wait_for_reply()`.
*   **Codec and Lifecycle Conformance**: `codec.*` and `lifecycle.*` [tests/realtime/simulation/_invariants.py:28-32]() ensure the connection adheres to protocol contracts checked by `LifecycleChecker` [tests/realtime/simulation/_conformance.py:105]().
*   **API Error Handling**: `api.unexpected_error` [tests/realtime/simulation/_invariants.py:33-34]() catches undocumented exceptions and consumer errors (`consumer_errors`) [tests/realtime/simulation/test_invariants.py:36-44]().
*   **Simulator Correctness**: `simulator.malformed_frame` [tests/realtime/simulation/_invariants.py:35-36]() identifies malformed payloads generated by simulated servers like `ServerSession` [tests/realtime/simulation/_openai_server.py:104-105]() or `LiveServer` [tests/realtime/simulation/_live.py:95-98]().

When a violation occurs, it is reported with a stable code and context, then matched against a registry of known findings in `tests/realtime/simulation/_findings.py` [tests/realtime/simulation/_findings.py:1-18](). If matched, it is tolerated in default exploration mode and counted in `KNOWN_HIT_COUNTS` [tests/realtime/simulation/test_simulation.py:86](); otherwise, it raises an `InvariantViolation` [tests/realtime/simulation/_invariants.py:4-6]().

Sources:
- tests/realtime/simulation/test_simulation.py:30-93
- tests/realtime/simulation/_invariants.py:1-75
- tests/realtime/simulation/_findings.py:1-18
- tests/realtime/simulation/_openai_server.py:104-105
- tests/realtime/simulation/_live.py:95-98
- tests/realtime/simulation/test_invariants.py:36-44

### Known Findings and Pinned Scenarios

The `_findings.py` module maintains a registry of known invariant violations via the `Finding` dataclass [tests/realtime/simulation/_findings.py:43-55](). Each finding specifies an ID (e.g., `SIM-10` [tests/realtime/simulation/_findings.py:80-88](), `SIM-4` [tests/realtime/simulation/_findings.py:121-144]()), an evidence tier (`recorded`, `live-stress`, `simulated`) [tests/realtime/simulation/_findings.py:32-39](), affected providers, and a predicate function (`matches`) [tests/realtime/simulation/_findings.py:52]().

The `test_known_*` tests in `test_simulation.py` pin each known finding to a minimal scenario using the `known()` decorator [tests/realtime/simulation/test_simulation.py:100-106]() and `reproduce()` helper [tests/realtime/simulation/test_simulation.py:108-113](). These tests are marked with `pytest.mark.xfail(raises=FindingReproduced, strict=True)` [tests/realtime/simulation/test_simulation.py:105](), ensuring they fail with `FindingReproduced` until fixed.

Sources:
- tests/realtime/simulation/test_simulation.py:100-113
- tests/realtime/simulation/_findings.py:32-55

### Baseline and Scenario Tests

*   **Baseline Tests**: `test_baseline_*` tests ensure that every provider completes baseline conversations without invariant violations [tests/realtime/simulation/test_simulation.py:10-11]().
*   **Scenario Tests**: `test_scenario_*` tests walk simulated servers (such as `OpenAISimulation` [tests/realtime/simulation/test_simulation.py:42-47]() and `GeminiSimulation` [tests/realtime/simulation/test_simulation.py:38]()) through deterministic faults and edge behaviors [tests/realtime/simulation/test_simulation.py:12-13]().

Sources:
- tests/realtime/simulation/test_simulation.py:10-48

### Simulation Architecture

```mermaid
graph TD
    subgraph SimulationHarness["Simulation Harness Layer"]
        TestExploration["test_exploration()"] --> RunMachine["run_state_machine_as_test()"]
        RunMachine --> StateMachine["RuleBasedStateMachine (OpenAIMachine, GeminiMachine, LiveMachine)"]
        StateMachine --> Simulation["Simulation / OpenAISimulation"]
    end

    subgraph SimulatedServer["Simulated Server Layer"]
        Simulation --> ServerSession["ServerSession (_openai_server.py)"]
        Simulation --> LiveServer["LiveServer (_live.py)"]
        ServerSession --> Network["Network (_wire.py)"]
        LiveServer --> Network
    end

    subgraph EvaluationPipeline["Evaluation & Invariant Pipeline"]
        Simulation --> SessionCore["RealtimeSession / SessionCore"]
        SessionCore --> TruthModel["GroundTruth (_truth.py)"]
        SessionCore --> LifecycleChecker["LifecycleChecker (_conformance.py)"]
        LifecycleChecker --> Invariants["_invariants.py checks"]
        Invariants --> FindingMatch{"Matches FINDINGS_BY_ID?"}
        FindingMatch -- "Yes" --> Tolerated["Tolerated & Counted (KNOWN_HIT_COUNTS)"]
        FindingMatch -- "No" --> RaiseViolation["Raise InvariantViolation"]
    end

    style TestExploration fill:#fff,stroke:#333,stroke-width:2px
    style StateMachine fill:#fff,stroke:#333,stroke-width:2px
    style Simulation fill:#fff,stroke:#333,stroke-width:2px
    style ServerSession fill:#fff,stroke:#333,stroke-width:2px
    style LiveServer fill:#fff,stroke:#333,stroke-width:2px
    style SessionCore fill:#fff,stroke:#333,stroke-width:2px
    style Invariants fill:#fff,stroke:#333,stroke-width:2px
    style FindingMatch fill:#fff,stroke:#333,stroke-width:2px
```
Title: "Realtime Simulation Architecture and Invariant Pipeline"
Sources:
- tests/realtime/simulation/test_simulation.py:36-93
- tests/realtime/simulation/_findings.py:1-68
- tests/realtime/simulation/_invariants.py:1-112
- tests/realtime/simulation/_openai_server.py:104-141
- tests/realtime/simulation/_live.py:95-101

## WebSocket Cassette Recording and Replay

Realtime providers communicate over persistent WebSockets. Pydantic AI utilizes a dedicated WebSocket cassette system located in `tests/realtime/cassettes/` to record and replay wire interactions offline [tests/realtime/simulation/_cassette_replay.py:38-53]().

### Cassette Structure and Parsing

Cassette files contain recorded interactions including frames and closes [tests/realtime/simulation/_cassette_replay.py:105-115](). The `_cassette_replay.py` module parses these files via `_segments()` and `_named_inputs()` to extract provider frames per recorded socket, socket close states, and client input counts [tests/realtime/simulation/_cassette_replay.py:117-144](). The `cassette_protocol()` function maps cassette directories and file stems to target protocol adapters such as `openai`, `gemini`, `azure`, `xai`, `elevenlabs`, and `openai-live` [tests/realtime/simulation/_cassette_replay.py:81-97]().

Sources:
- tests/realtime/simulation/_cassette_replay.py:38-144

### Replay Mechanism and Socket Simulation

The `_InboundOnlySocket` class simulates a WebSocket connection that yields recorded frames and closes as recorded [tests/realtime/simulation/_cassette_replay.py:154-160](). This allows real connection classes—such as `OpenAIRealtimeConnection`, `GoogleRealtimeConnection`, `AzureRealtimeConnection`, and `OpenAILiveConnection`—to process recorded frames without live network access [tests/realtime/simulation/_cassette_replay.py:25-35]().

Sources:
- tests/realtime/simulation/_cassette_replay.py:25-35, 154-160

### Conformance and Parity Tests

The test suite runs conformance checks by replaying recorded WebSocket cassettes through connection protocol parsers and lifecycle checkers [tests/realtime/simulation/_cassette_replay.py:1-8](). Furthermore, test modules validate cross-provider parity and ensure that protocol adapters correctly map incoming WebSocket frames into robust lifecycle events and messages [tests/realtime/test_openai_live_ws.py:1-7]().

Sources:
- tests/realtime/simulation/_cassette_replay.py:1-8
- tests/realtime/test_openai_live_ws.py:1-7

```mermaid
graph TD
    subgraph CassetteStorage["Cassette Storage Layer"]
        CassetteFiles["RealtimeCassette YAML files"] --> WebSocketCassettes["websocket_cassettes()"]
    end

    subgraph ReplayEngine["Replay Engine Layer"]
        WebSocketCassettes --> CassetteProtocol["cassette_protocol()"]
        WebSocketCassettes --> Segments["_segments() / _named_inputs()"]
        Segments --> InboundSocket["_InboundOnlySocket"]
    end

    subgraph ConnectionAdapters["Realtime Connection Adapters"]
        InboundSocket --> OpenAIConn["OpenAIRealtimeConnection"]
        InboundSocket --> GoogleConn["GoogleRealtimeConnection"]
        InboundSocket --> LiveConn["OpenAILiveConnection"]
    end

    subgraph ValidationLayer["Validation & Conformance"]
        OpenAIConn --> LifecycleEvents["lifecycle_events()"]
        GoogleConn --> LifecycleEvents
        LiveConn --> LifecycleEvents
        LifecycleEvents --> ConformanceTests["test_conformance.py / test_parity_ws.py"]
    end

    style CassetteFiles fill:#fff,stroke:#333,stroke-width:2px
    style InboundSocket fill:#fff,stroke:#333,stroke-width:2px
    style OpenAIConn fill:#fff,stroke:#333,stroke-width:2px
    style LifecycleEvents fill:#fff,stroke:#333,stroke-width:2px
    style ConformanceTests fill:#fff,stroke:#333,stroke-width:2px
```
Title: "WebSocket Cassette Replay and Conformance Flow"
Sources:
- tests/realtime/simulation/_cassette_replay.py:81-160
- tests/realtime/simulation/test_conformance.py:1-10
- tests/realtime/simulation/_cassette_replay.py:37-38

---

