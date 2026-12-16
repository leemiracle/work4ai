<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · extra page Evaluation and Orchestration Plugins · fetched 2026-11-22 -->

# Evaluation and Orchestration Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/references/inputs-template.yaml](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/references/inputs-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/references/inputs-template.yaml](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/references/inputs-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/claude-gqas-setup.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/claude-gqas-setup.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/e2e-eval-template.yaml](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/e2e-eval-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/gqas-preflight.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/gqas-preflight.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/inputs-template.yaml](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/inputs-template.yaml)

</details>



## Purpose and Scope

This section details the implementation, data flows, configuration schemas, and execution logic of the evaluation (`sop-by-action-eval`, `sop-e2e-inference`) and orchestration (`sop-ft-orchestrate`) agentic plugin packages. These plugins translate natural language requirements and evaluation parameters into structured HTTP requests against the backend microservices, while enforcing budgeting, state tracking, and autonomous diagnostic loops.

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-15`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:1-6`

---

## 1. Evaluation Skills and API Client

The evaluation plugins interact with the `evaluation-ms` backend service via a shared Python client script, `eval_api_client.py`, located within the skill directories [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:17-23]().

### `sop-by-action-eval` and `sop-e2e-inference` Workflows

The `sop-by-action-eval` skill executes per-action VLM inference and computes accuracy metrics against isolated action clips [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-10](). The `sop-e2e-inference` skill manages the end-to-end pipeline combining DDM temporal segmentation with VLM action recognition and global scoring [agentic/sop-agentic-ft/plugins/sop-e2e-inference/SKILL.md:1-10]().

Both skills adhere to a three-step protocol:
1. **Parameter Parsing & Overrides**: Maps natural language or explicit overrides to `inputs-template.yaml` fields and writes them to temporary configuration files (`/tmp/by_action_overrides.yaml` or `/tmp/e2e_overrides.yaml`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:20-33]().
2. **Preflight Reachability Check**: Probes the `evaluation-ms` health endpoint via `curl` (`http://${EVAL_HOST:-localhost}:${EVAL_PORT:-32090}/health`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:34-44]().
3. **Execution & Polling via `eval_api_client.py`**: Submits a POST request, polls the job status endpoint periodically, and outputs a structured JSON envelope on `stdout` upon completion [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:45-60]().

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-118`, `agentic/sop-agentic-ft/plugins/sop-e2e-inference/SKILL.md:1-112`

### Shared API Client Implementation (`eval_api_client.py`)

The `eval_api_client.py` script serves as the unified transport layer for evaluation jobs [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:17-37](). Key internal functions include:
- `_http_json`: A dependency-free wrapper around `urllib.request` handling JSON serialization, custom headers, and `HTTPError` parsing [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:86-102]().
- `_build_request`: Constructs and validates payload dictionaries, filtering out `None` values to prevent schema violations in Pydantic models (such as `ResolutionConfig` which uses `extra='forbid'`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:129-168]().
- `_resolve_host_output_dir`: Maps container-side paths (`/workspace/sop-eval-ms/assets/results`) back to the host file system using `host_results_root` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:171-179]().

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:1-186`

### Evaluation Input Templates

The inputs template (`inputs-template.yaml`) defines required identifiers and hyperparameter options for evaluation jobs [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/references/inputs-template.yaml:1-74]().

```yaml
# Minimum required fields for by-action evaluation
training_job_id: <training_job_uuid>
val_dataset_id: <val_dataset_uuid>
host_results_root: /abs/path/to/results
backend: vllm
fps: 8
temperature: 0.0
```

Sources: `agentic/sop-agentic-ft/plugins/sop-by-action-eval/references/inputs-template.yaml:1-75`, `agentic/sop-agentic-ft/plugins/sop-e2e-inference/references/inputs-template.yaml:1-103`

### Diagram: Natural Language Space to Code Entity Space (Evaluation Pipeline)

```mermaid
graph TD
    NL[""NaturalLanguageRequest: Run By-Action or E2E Evaluation""] --> Skill[""SkillInvocation: /sop-by-action-eval or /sop-e2e-inference""]
    Skill --> ClientScript[""PythonScript: eval_api_client.py""]
    ClientScript --> BuildReq[""Function: _build_request()""]
    ClientScript --> HttpCall[""Function: _http_json()""]
    HttpCall --> EvalMsService[""HTTPService: evaluation-ms endpoint /api/v1/evaluation""]
    EvalMsService --> OutputResolver[""Function: _resolve_host_output_dir()""]
    OutputResolver --> StdoutJSON[""JSONEnvelope: stdout stream""]

    subgraph CodeEntitySpace
        ClientScript
        BuildReq
        HttpCall
        OutputResolver
    end

    subgraph NaturalLanguageSpace
        NL
        Skill
    end
```

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-51`, `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:86-179`

---

## 2. Orchestration Plugin (`sop-ft-orchestrate`)

The `sop-ft-orchestrate` plugin manages an autonomous end-to-end loop: Import $\rightarrow$ Augment $\rightarrow$ DDM Train $\rightarrow$ VLM Train $\rightarrow$ Evaluate $\rightarrow$ RCA [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:1-5].

### Iteration Budget and State Tracking

Execution is bounded by `max_pipeline_iterations` (default 8) tracked inside `run_state.yaml` [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:21-37](). Iterations are categorized into:
- `substantive`: Retraining steps or configuration adjustments that consume budget [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:39-47]().
- `eval-only`: Threshold sweeps or re-evaluations using existing checkpoints, which do not count against the budget [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:39-47]().
- `infrastructure`: Automated code or container fixes [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:39-47]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:21-50`

### Decision Logic and Re-run Scope

The pipeline separates failures along two independent axes (DDM temporal boundary detection vs. VLM action recognition) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:3-16](). Depending on the RCA recommendation, the orchestrator minimizes compute costs by selectively re-running phases:
- `eval-config-change` (threshold): Re-evaluates E2E metrics only (~2 min) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:21-30]().
- `training-config-change` (DDM): Retrains DDM and re-evaluates E2E (~15 min) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:21-30]().
- `augment-config-change`: Re-augments dataset, retrains VLM, and re-evaluates both by-action and E2E (~2+ hours) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:21-30]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:1-53`

### Orchestrator Hooks and Gate Script

Claude plugin hooks (`hooks.json`) intercept tool use (`PreToolUse`) and session termination (`Stop`) events to enforce orchestration gates via `sop_iter_gate.py` [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json:1-34]().

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Skill",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAU_PLUGIN_ROOT}/skills/sop-ft-orchestrate/scripts/sop_iter_gate.py\" --event pretooluse"
          }
        ]
      }
    ]
  }
}
```

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json:1-34`

### Templates and Configuration Guides

The plugin bundles configuration templates for augmentation and evaluation tasks:
- `augment-config-guide.md`: Documents DMCQ confusion mapping, WMCQ uniform chunking configurations, and `sequential_mcq` constraints [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md:1-84]().
- `by-action-eval-template.yaml`: Parameter template instantiated per iteration for by-action evaluations [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml:1-50]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md:1-85`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml:1-51`

### Diagram: Natural Language Space to Code Entity Space (Orchestration Loop)

```mermaid
graph TD
    NLGoal[""NaturalLanguagePrompt: Autonomous Fine-Tuning Request""] --> OrchestrateSkill[""SkillEntity: sop-ft-orchestrate""]
    OrchestrateSkill --> HookSystem[""HookConfig: hooks.json""]
    HookSystem --> GateScript[""PythonScript: sop_iter_gate.py""]
    GateScript --> StateManager[""StatePersistence: run_state.yaml""]
    StateManager --> DecisionEngine[""DecisionLogic: decision-logic.md Rules""]
    DecisionEngine --> PhaseSelector[""ExecutionRouter: Augment / Train / Evaluate""]

    subgraph CodeEntitySpace
        HookSystem
        GateScript
        StateManager
        DecisionEngine
        PhaseSelector
    end

    subgraph NaturalLanguageSpace
        NLGoal
        OrchestrateSkill
    end
```

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json:1-34`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:21-47`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:1-53`

---

