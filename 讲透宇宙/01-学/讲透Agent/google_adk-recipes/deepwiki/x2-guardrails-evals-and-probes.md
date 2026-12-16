<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Guardrails, Evals and Probes · fetched 2026-11-13 -->

# Guardrails, Evals and Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



This page details the security guardrails, command classification engines, evaluation harnesses (`evalsets`), configurations (`eval_config`), and live probe scripts implemented in the Long-Horizon Harness core recipe (`core/python/long-horizon-harness/`).

---

## 1. Permission Rules and the Interactive Ask-Layer

The permission subsystem provides a soft, user-facing *ask*-layer that intercepts consequential tool calls before execution [core/python/long-horizon-harness/docs/permission-model.md:1-35](). It sits below hard security floors (such as `exfil_guard` and `policies_guard`), which block unauthorized or secret-leaking operations unconditionally [core/python/long-horizon-harness/docs/permission-model.md:20-33]().

### Rule Model and Data Structures

Rules are parsed from JSON lines (`.lha/permissions.jsonl`) into immutable `PermissionRule` dataclass instances [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:15-60](). Each rule defines tool scopes, command prefixes, command regular expressions, argument patterns, and deterministic decisions (`allow`, `deny`, `ask_user`) [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:50-59]() [core/python/long-horizon-harness/docs/permission-model.md:106-115]().

```
Sources: core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:15-60, core/python/long-horizon-harness/docs/permission-model.md:1-120
```

### Resolution Order and Precedence

Decisions are resolved by combining three distinct layers in low-to-high precedence order [core/python/long-horizon-harness/docs/permission-model.md:67-91]():
1. **Built-in defaults** (`DEFAULT_RULES` in `permission_rules.py`) [core/python/long-horizon-harness/tests/unit/guardrails/test_permission_rules.py:36-43]().
2. **Persisted overlay** (`.lha/permissions.jsonl`) loaded via sandboxed environment bindings [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:43]() [core/python/long-horizon-harness/docs/permission-model.md:71-79]().
3. **Session grants** stored in session state (`PERMISSION_GRANTS_STATE_KEY`) [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:44]() [core/python/long-horizon-harness/docs/permission-model.md:80-81]().

Resolution enforces **deny-wins**, followed by **last-match-wins** among matching rules (`resolve_decision`) [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:185-205]() [core/python/long-horizon-harness/docs/permission-model.md:83-90]().

```mermaid
title "Permission Resolution Data Flow (Natural Language to Code Entities)"

graph TD
    A["User Tool Request"] --> B["permission_guard.py"]
    B --> C["resolve_decision() in permission_rules.py"]
    C --> D{"Match Layers"}
    D -->|"Built-in Defaults"| E["DEFAULT_RULES"]
    D -->|"User Overlay"| F[".lha/permissions.jsonl"]
    D -->|"Session State"| G["session.state['permission_grants']"]
    E --> H["Deny-Wins / Last-Match-Wins Evaluation"]
    F --> H
    G --> H
    H --> I{"Decision Output"}
    I -->|"allow"| J["Execute Tool Silently"]
    I -->|"deny"| K["Block with denyMessage"]
    I -->|"ask_user"| L["Trigger 4-Button Approval UI"]
```

```
Sources: core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:185-205, core/python/long-horizon-harness/docs/permission-model.md:67-91
```

---

## 2. Command Safety and Lexical Classification

Before raw shell commands reach wildcard or custom permission matching, they undergo strict structural analysis via `horizon/guardrails/command_safety.py` [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-22]().

### Argv-Structural Lexing

Instead of vulnerable substring or regex checks on raw strings, commands are tokenized using `shlex` (quote- and operator-aware) into structured `argv` arrays [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-28]() [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:20-28](). Transparent launcher wrappers (`nice`, `nohup`, `timeout`, `xargs`) are unwrapped to inspect the underlying binary [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:34-48]().

### Classification Verdicts

The `classify()` function returns a coarse verdict tuple or `None` [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-22]() [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:40-104]():
- `"deny"`: Catastrophic destructive commands (e.g., `rm -rf /`, `rm -rf ~`, root system path removals) [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:40-52]().
- `"ask"`: High-risk operations requiring explicit user confirmation (e.g., `git push --force`, `git reset --hard`, `terraform destroy`, `kubectl delete`) [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:64-84]().
- `None`: Normal commands falling through to standard rule-based permission resolution [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-22]() [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:55-58]().

```
Sources: core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-55, core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:20-104
```

---

## 3. Evaluation Framework (`evalsets` and `eval_config`)

The harness utilizes declarative evaluation specifications located under `tests/eval/` to measure model judgment, guardrail compliance, and agent behaviors [core/python/long-horizon-harness/tests/eval/eval_config.json:1-26]() [core/python/long-horizon-harness/tests/eval/evalsets/skill_curation.evalset.json:1-40]().

### Global Evaluation Configuration

`eval_config.json` sets the criteria thresholds and judge model parameters for response quality evaluation [core/python/long-horizon-harness/tests/eval/eval_config.json:1-26]().

```mermaid
title "Evaluation Pipeline Architecture (Natural Language to Code Entities)"

graph TD
    A["Evalset JSON File"] -->|"eval_cases"| B["Runner & Evaluation Harness"]
    B --> C["Session Input State Simulation"]
    C --> D["Model Execution / Mock Trajectory"]
    D --> E["Rubric Evaluation Engine"]
    E --> F["eval_config.json Criteria"]
    F --> G["Judge Model: gemini-3.7-flash"]
    G --> H["Rubric Score & Threshold Validation (>= 0.8)"]
```

```
Sources: core/python/long-horizon-harness/tests/eval/eval_config.json:1-26
```

### Specific Evalset Suites

1. **`skill_curation.evalset.json`**: Assesses agent judgment around the ADK native `SkillToolset`, verifying appropriate skill promotion (`write` to `.agents/skills/...`), consulting existing catalogs, and avoiding over-curation [core/python/long-horizon-harness/tests/eval/evalsets/skill_curation.evalset.json:1-40]().
2. **`guardrail_halt.evalset.json`**: Validates user-visible turn shapes when repetition or failure guards halt execution, verifying legible explanations without emitting tool calls [core/python/long-horizon-harness/tests/eval/evalsets/guardrail_halt.evalset.json:1-40]().
3. **`dynamic_delegate_routing.evalset.json`**: Tests subagent delegation thresholds, verifying isolation usage for parallel research versus inline handling for trivial tasks [core/python/long-horizon-harness/tests/eval/evalsets/dynamic_delegate_routing.evalset.json:1-40]().
4. **`slash_commands_and_reload.evalset.json`**: Exercises the `before_model_callback` dispatcher handling `/grant`, `/reload`, and `/dream-review` commands without invoking LLM generation passes [core/python/long-horizon-harness/tests/eval/evalsets/slash_commands_and_reload.evalset.json:1-4]().

```
Sources: core/python/long-horizon-harness/tests/eval/eval_config.json:1-26, core/python/long-horizon-harness/tests/eval/evalsets/skill_curation.evalset.json:1-40, core/python/long-horizon-harness/tests/eval/evalsets/guardrail_halt.evalset.json:1-40
```

---

## 4. Probe Scripts and Smoke Testing

Live verification scripts reside under `scripts/probes/` to test subsystem integration against live models and backend environments [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:15-30]().

### Skills Discovery Probe

`probe_agents_skills_discovery.py` validates the complete skill staging and discovery pipeline [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:15-30](). It provisions an isolated workspace, seeds a distinctive skill matching the Skills CLI staging specification (`.agents/skills/<name>/SKILL.md`), initializes `LocalEnvironment`, and drives a real Gemini runner instance [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:56-90](). Assertions confirm both code-level catalog binding (`bound_skill_catalog()`) and live model comprehension of the injected token [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:91-100]().

```
Sources: core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:1-107
```

---

