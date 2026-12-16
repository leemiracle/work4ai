<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo seed · fetched 2026-11-16 -->

# ooo seed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)

</details>



This document describes the `ooo seed` command, which crystallizes interview results into validated Seed specifications. A Seed is a structured YAML document that serves as the executable specification for workflow execution.

For the interview process that precedes seed generation, see [ooo interview](4.1.1). For executing a generated seed, see [ooo run](4.1.3). For the broader evolutionary context, see [The Evolutionary Loop](3.2).

---

## What is a Seed?

A Seed is a machine-readable specification that transforms conversational requirements into executable workflow definitions. It bridges the gap between human intent (captured during interview) and automated execution (via the orchestrator). In the Ouroboros architecture, the `Seed` class is an immutable Pydantic model (`frozen=True`) that acts as the "constitution" for a workflow [[src/ouroboros/core/seed.py:155-173]]().

The Seed format contains:

| Component | Purpose | Required |
|-----------|---------|----------|
| `goal` | Primary objective statement | Yes |
| `constraints` | Hard limitations (tech stack, dependencies, exclusions) | Yes |
| `acceptance_criteria` | Measurable success criteria for validation | Yes |
| `ontology_schema` | Domain model structure (name, fields, types) | Yes |
| `evaluation_principles` | Quality principles with weights | No |
| `exit_conditions` | Workflow termination criteria | No |
| `metadata` | Version, timestamp, ambiguity score, interview ID | Yes |

**Sources:** [[src/ouroboros/core/seed.py:155-173]](), [[src/ouroboros/bigbang/seed_generator.py:1-12]]()

---

## Execution Modes

Seed generation is handled by the `SeedGenerator` class [[src/ouroboros/bigbang/seed_generator.py:51-74]](). It transforms an `InterviewState` into a `Seed` by extracting requirements via an `LLMAdapter` [[src/ouroboros/bigbang/seed_generator.py:90-98]]().

### MCP Mode (Preferred)

In MCP mode, the `GenerateSeedHandler` manages the transition from interview to seed [[src/ouroboros/mcp/tools/authoring_handlers.py:4-5]](). This handler acts as the bridge between the MCP tool interface and the underlying `SeedGenerator`.

**Diagram: Seed Generation Request Flow**

```mermaid
graph TD
    "mcp_client" -- "call_tool(ouroboros_generate_seed)" --> "GenerateSeedHandler[handle]"
    "GenerateSeedHandler[handle]" -- "load_state" --> "EventStore"
    "GenerateSeedHandler[handle]" -- "generate(state, score)" --> "SeedGenerator[generate]"
    
    subgraph "SeedGenerator Logic"
        "SeedGenerator[generate]" -- "check" --> "AmbiguityScore[is_ready_for_seed]"
        "AmbiguityScore[is_ready_for_seed]" -- "score <= 0.2" --> "Extractor[_extract_requirements]"
        "Extractor[_extract_requirements]" -- "LLM Prompt" --> "LLMAdapter[complete]"
        "LLMAdapter[complete]" -- "YAML Content" --> "SeedBuilder[_build_seed]"
    end
    
    "SeedBuilder[_build_seed]" -- "Seed Object" --> "GenerateSeedHandler[handle]"
    "GenerateSeedHandler[handle]" -- "MCPToolResult" --> "mcp_client"
```

**Sources:** [[src/ouroboros/mcp/tools/authoring_handlers.py:38-58]](), [[src/ouroboros/bigbang/seed_generator.py:90-122]](), [[src/ouroboros/bigbang/ambiguity.py:202-206]]()

### Plugin Mode

When running in "plugin" mode (e.g., via OpenCode), the handler does not execute the generation locally. Instead, it returns a `_subagent` dispatch payload [[src/ouroboros/mcp/tools/authoring_handlers.py:44-50]](). This allows the client (like Claude) to perform the heavy lifting of requirement extraction using its own context window. The `GenerateSeedHandler` in plugin mode specifically preserves `client_gates` acknowledgements in the subagent context [[src/ouroboros/mcp/tools/authoring_handlers.py:164-178]]().

**Sources:** [[src/ouroboros/mcp/tools/subagent.py:44-50]](), [[src/ouroboros/mcp/tools/authoring_handlers.py:164-178]]()

---

## The Ambiguity Gate

Seed generation is strictly gated by an **ambiguity score**. The system enforces a threshold of `AMBIGUITY_THRESHOLD = 0.2` [[src/ouroboros/bigbang/ambiguity.py:35]](). If the score is above this value, the `SeedGenerator` will return a `ValidationError` unless the `force=True` flag is used [[src/ouroboros/bigbang/seed_generator.py:134-159]]().

**Diagram: Ambiguity Scoring and Gating**

```mermaid
graph LR
    "InterviewState" --> "AmbiguityScorer[score]"
    
    subgraph "Scoring Components"
        "AmbiguityScorer[score]" --> "GoalClarity[0.40]"
        "AmbiguityScorer[score]" --> "ConstraintClarity[0.30]"
        "AmbiguityScorer[score]" --> "SuccessCriteria[0.30]"
    end
    
    "GoalClarity[0.40]" & "ConstraintClarity[0.30]" & "SuccessCriteria[0.30]" --> "AmbiguityScore[overall_score]"
    
    "AmbiguityScore[overall_score]" --> "Gate{Score <= 0.2?}"
    "Gate{Score <= 0.2?}" -- "No" --> "Error[ValidationError]"
    "Gate{Score <= 0.2?}" -- "Yes" --> "Success[Proceed to Extraction]"
```

### Scoring Dimensions

The `AmbiguityScorer` uses an LLM to evaluate the interview transcript across several dimensions [[src/ouroboros/bigbang/ambiguity.py:6-10]]().

| Dimension | Greenfield Weight | Brownfield Weight | Floor Threshold |
|-----------|-------------------|-------------------|-----------------|
| Goal Clarity | 40% [[src/ouroboros/bigbang/ambiguity.py:46]]() | 35% [[src/ouroboros/bigbang/ambiguity.py:51]]() | 0.75 [[src/ouroboros/bigbang/ambiguity.py:40]]() |
| Constraint Clarity | 30% [[src/ouroboros/bigbang/ambiguity.py:47]]() | 25% [[src/ouroboros/bigbang/ambiguity.py:52]]() | 0.65 [[src/ouroboros/bigbang/ambiguity.py:41]]() |
| Success Criteria | 30% [[src/ouroboros/bigbang/ambiguity.py:48]]() | 25% [[src/ouroboros/bigbang/ambiguity.py:53]]() | 0.70 [[src/ouroboros/bigbang/ambiguity.py:42]]() |
| Context Clarity | N/A | 15% [[src/ouroboros/bigbang/ambiguity.py:54]]() | 0.60 [[src/ouroboros/bigbang/ambiguity.py:43]]() |

**Sources:** [[src/ouroboros/bigbang/ambiguity.py:35-54]](), [[src/ouroboros/bigbang/seed_generator.py:133-159]]()

---

## Seed Component Specification

### Requirement Extraction
The `SeedGenerator._extract_requirements` method uses a specific prompt to pull structured data from the interview [[src/ouroboros/bigbang/seed_generator.py:171-176]](). It looks for:
- **GOAL**: The high-level objective.
- **CONSTRAINTS**: Technical and process boundaries.
- **ACCEPTANCE_CRITERIA**: Testable requirements.
- **ONTOLOGY**: The data structures (entities and fields) the workflow will manipulate.

### Ontology Schema
The `OntologySchema` defines the "shape" of the solution [[src/ouroboros/core/seed.py:74-89]](). It includes `OntologyField` definitions specifying names, types (string, number, boolean, array, object), and descriptions [[src/ouroboros/core/seed.py:56-72]]().

### Client Gates
In the MCP implementation, seed generation may also require explicit "Client Gates" to be acknowledged by the user, such as `seed_ready_acceptance_guard` and `restate_goal_approved` [[src/ouroboros/mcp/tools/authoring_handlers.py:83-89]](). These are passed as `client_gates` in the tool arguments [[src/ouroboros/mcp/tools/authoring_handlers.py:102-110]](). If `OUROBOROS_REQUIRE_CLIENT_GATES=1` is set, missing gates will hard-block generation [[src/ouroboros/mcp/tools/authoring_handlers.py:120-139]]().

**Sources:** [[src/ouroboros/bigbang/seed_generator.py:171-196]](), [[src/ouroboros/core/seed.py:56-89]](), [[src/ouroboros/mcp/tools/authoring_handlers.py:83-139]]()

---

## Evolutionary Generation (Gen 2+)

When generating a Seed as part of an evolutionary loop (Gen 2 and beyond), the process differs:
1. The `reflect_output` from a previous evaluation is provided [[src/ouroboros/bigbang/seed_generator.py:95]]().
2. The `SeedGenerator` calls `generate_from_reflect` [[src/ouroboros/bigbang/seed_generator.py:123-125]]().
3. **Ambiguity gating is bypassed**, as the requirements are being refined based on execution feedback rather than initial discovery [[src/ouroboros/bigbang/seed_generator.py:101-104]]().

**Sources:** [[src/ouroboros/bigbang/seed_generator.py:90-125]]()

---

