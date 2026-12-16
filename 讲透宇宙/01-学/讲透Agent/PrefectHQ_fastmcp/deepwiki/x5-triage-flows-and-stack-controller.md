<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · extra page Triage Flows and Stack Controller · fetched 2026-11-13 -->

# Triage Flows and Stack Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agentic/README.md](.github/agentic/README.md)
- [.github/agentic/flows/agentic_claims.py](.github/agentic/flows/agentic_claims.py)
- [.github/agentic/flows/agentic_freshness.py](.github/agentic/flows/agentic_freshness.py)
- [.github/agentic/flows/agentic_native_triage.py](.github/agentic/flows/agentic_native_triage.py)
- [.github/agentic/flows/agentic_review_app.py](.github/agentic/flows/agentic_review_app.py)
- [.github/agentic/flows/agentic_stack.py](.github/agentic/flows/agentic_stack.py)
- [.github/agentic/flows/agentic_stack_controller.py](.github/agentic/flows/agentic_stack_controller.py)
- [.github/agentic/flows/agentic_stack_plans.py](.github/agentic/flows/agentic_stack_plans.py)
- [.github/agentic/flows/agentic_stack_policy.py](.github/agentic/flows/agentic_stack_policy.py)
- [.github/agentic/flows/agentic_stack_runtime.py](.github/agentic/flows/agentic_stack_runtime.py)
- [.github/agentic/flows/agentic_triage.py](.github/agentic/flows/agentic_triage.py)
- [.github/agentic/flows/agentic_triage_plan.py](.github/agentic/flows/agentic_triage_plan.py)
- [.github/agentic/flows/agentic_triage_review.py](.github/agentic/flows/agentic_triage_review.py)
- [.github/agentic/flows/agentic_verification_process.py](.github/agentic/flows/agentic_verification_process.py)
- [.github/agentic/prefect.yaml](.github/agentic/prefect.yaml)
- [.github/agentic/scripts/agentic_stack.sh](.github/agentic/scripts/agentic_stack.sh)
- [.github/agentic/tests/test_agentic_backlog.py](.github/agentic/tests/test_agentic_backlog.py)
- [.github/agentic/tests/test_agentic_native_triage.py](.github/agentic/tests/test_agentic_native_triage.py)
- [.github/agentic/tests/test_agentic_triage_review.py](.github/agentic/tests/test_agentic_triage_review.py)
- [.github/agentic/tests/verification_canary.py](.github/agentic/tests/verification_canary.py)
- [.github/agentic/workflows/events/failure-notification.txt.j2](.github/agentic/workflows/events/failure-notification.txt.j2)
- [.github/agentic/workflows/fastmcp-stack-assess.plan.json](.github/agentic/workflows/fastmcp-stack-assess.plan.json)
- [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json](.github/agentic/workflows/fastmcp-stack-triage_review.plan.json)
- [.github/agentic/workflows/stack-models.json](.github/agentic/workflows/stack-models.json)

</details>



## Purpose and Scope

The agentic maintenance infrastructure within `FastMCP` operates as an isolated Python 3.12 project located in `.github/agentic` [.github/agentic/README.md:1-5](). Prefect Cloud workers fetch an immutable commit of `PrefectHQ/fastmcp` to run triage flows without treating Prefect as a runtime dependency of FastMCP itself [.github/agentic/README.md:3-5](). This document details the implementation of the stack controller (`stack_batch` and `run_batch`), `Runtime` Pydantic models, execution plan JSON generation, native triage nodes, issue claims, freshness re-validation, policy execution, and the standalone shell tooling (`agentic_stack.sh`) [.github/agentic/README.md:1-17]().

Sources: [.github/agentic/README.md:1-17]()

---

## Stack Controller: `stack_batch` and `run_batch`

The stack controller orchestrates bounded batches of GitHub issues or pull requests through assessment, reproduction, verification, and independent review. The core orchestration resides in `.github/agentic/flows/agentic_stack_controller.py` [.github/agentic/flows/agentic_stack_controller.py:1-39]().

### Controller Authorization and Initialization

Before executing any batch tasks, `batch_owner()` verifies that the active Prefect flow run is managed, executes from the pinned deployment version matching `runtime.source_sha`, uses the correct idempotency key `fastmcp-stack-{batch.id}`, and operates within the valid time window [.github/agentic/flows/agentic_stack_controller.py:40-55]().

```python
def batch_owner(batch: Batch, runtime: Runtime) -> UUID:
    context = FlowRunContext.get()
    if context is None or context.flow_run is None:
        raise ValueError("A managed controller run is required")
    owner = context.flow_run.id
    if (
        context.flow_run.deployment_version != runtime.source_sha
        or context.flow_run.work_pool_name != "managed"
    ):
        raise ValueError("Controller must run from its pinned managed deployment")
    if context.flow_run.idempotency_key != f"fastmcp-stack-{batch.id}":
        raise ValueError("Start the batch with its stable idempotency key")
    if datetime.now(UTC) < batch.started_at:
        raise ValueError("Batch window has not started")
    owner_alive(owner, batch.expires_at)
    return owner
```
*(Cited from [.github/agentic/flows/agentic_stack_controller.py:40-55]())*

### Batch Execution Flow

`run_batch()` records the initial configuration artifact (`{batch.id}-configuration`), checks for existing result bins (`{batch.id}-review-bins`), and sets up outcome categorization buckets (`existing_review`, `evidence`, `pruning`, `decisions`, `operational`, `unchanged`) [.github/agentic/flows/agentic_stack_controller.py:58-81](). It iterates through item groups, collects repository evidence via `collect()`, routes intake items, and invokes native triage nodes [.github/agentic/flows/agentic_stack_controller.py:104-183]().

Diagram: Stack Controller Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
    A["run_batch(batch, runtime)"] --> B["batch_owner(batch, runtime)"]
    B --> C["record(owner, configuration)"]
    C --> D["saved(owner, review-bins)"]
    D --> E["collect(number, group.branch)"]
    E --> F["route_intake(evidence)"]
    F --> G["run_native_triage(owner, admission)"]
    G --> H["deliver_reviews(owner, bins)"]
    end
```
*Sources: [.github/agentic/flows/agentic_stack_controller.py:40-183](), [.github/agentic/README.md:10-18]*

---

## Runtime Models and Output Schemas

Agent behaviors and execution parameters are governed by strict Pydantic models defined in `.github/agentic/flows/agentic_stack_runtime.py` and `.github/agentic/flows/agentic_stack_plans.py` [.github/agentic/flows/agentic_stack_runtime.py:114-152](), [.github/agentic/flows/agentic_stack_plans.py:1-124]().

### The `Runtime` Model

The `Runtime` class defines constraints for pinned agent plans, native triage deployments, source code SHAs, and Sol review app integration [.github/agentic/flows/agentic_stack_runtime.py:120-130]().

```python
class Runtime(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    plans: dict[str, AgentPlan]
    verification_id: UUID | None = None
    triage_plan: AgentPlan | None = None
    triage_verify_id: UUID | None = None
    triage_finalize_id: UUID | None = None
    source_sha: str = Field(pattern=r"^[a-f0-9]{40}$")
    publish_reviews: bool = False
    reviewer_app: ReviewApp | None = None
```
*(Cited from [.github/agentic/flows/agentic_stack_runtime.py:120-130]())*

Validation rules ensure that all required stack agent roles are present, native triage configurations include their plan and deployment IDs, and automatic review publication requires independent triage review via the `triage_review` role [.github/agentic/flows/agentic_stack_runtime.py:131-151]().

### Output Schemas

Structured outputs returned by agent nodes are validated against models defined in `OUTPUTS`:
- `Assessment`: Validates decision literals (`reproduce`, `existing_review`, `evidence_needed`, `prune`, `maintainer`, `skip`, `environment_failure`), reasons, contracts, prior art, and questions [.github/agentic/flows/agentic_stack_plans.py:14-30]().
- `Reproduction`: Captures reproduction outcomes, regression patches, commands, observed behavior, contracts, and source paths [.github/agentic/flows/agentic_stack_plans.py:32-47]().
- `TriageReview`: Governs adversarial reviews, findings lists, public reviews, and mutation recommendations [.github/agentic/flows/agentic_stack_plans.py:100-118]().

Sources: [.github/agentic/flows/agentic_stack_runtime.py:114-152](), [.github/agentic/flows/agentic_stack_plans.py:1-124]()

---

## Execution Plan JSON Generation

Execution plans specify DAGs of agent nodes and deployment nodes processed by Prefect's execution plan engine. They are generated and validated via `.github/agentic/flows/agentic_triage_plan.py` and stored as JSON artifacts like `.github/agentic/workflows/fastmcp-stack-triage_review.plan.json` [.github/agentic/flows/agentic_triage_plan.py:1-206](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-38]().

### Plan Structure

An execution plan consists of `schema_version`, `kind` (`ExecutionPlan`), `inputs`, `nodes`, `edges`, and `outputs` [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-40](), [.github/agentic/flows/agentic_triage_plan.py:152-206]().

Diagram: Triage Execution Plan DAG
```mermaid
graph TD
    subgraph "ExecutionPlan Graph"
    PI["plan_input · assess_request"] --> AN["AgentNode · assess"]
    AN -->|branch decisions| BR["Branch Evaluator · assessment_branch()"]
    BR --> RE["AgentNode · reproduce"]
    BR --> DN["DeploymentNode · verify"]
    BR --> FN["DeploymentNode · finalize"]
    RE --> FN
    DN --> FN
    FN --> OP["output · result"]
    end
```
*Sources: [.github/agentic/flows/agentic_triage_plan.py:34-178](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-38]*

Nodes include `AgentNode` instances (running models such as `gpt-6.1-sol` with bounded efforts) and `DeploymentNode` instances that wait for child flow runs until terminal states [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:18-72]().

Sources: [.github/agentic/flows/agentic_triage_plan.py:1-206](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-38]()

---

## Native Triage Nodes, Claims, Freshness, and Policy

Native triage processes individual issue admissions through modular subsystems:
- **Claims**: `.github/agentic/flows/agentic_claims.py` handles work claiming and issue assignments without exceeding authorization boundaries [.github/agentic/flows/agentic_stack_controller.py:15]()
- **Freshness**: `.github/agentic/flows/agentic_freshness.py` implements `revalidate()` to ensure retained reproduction evidence is not invalidated by late human comments or upstream commits [.github/agentic/flows/agentic_stack_controller.py:16](), [.github/agentic/tests/test_agentic_backlog.py:162-190]()
- **Policy**: `.github/agentic/flows/agentic_stack_policy.py` defines batch structures and evaluation rules [.github/agentic/flows/agentic_stack_controller.py:23]()
- **Native Triage Runner**: `.github/agentic/flows/agentic_native_triage.py` coordinates assessment execution, reproduction validation via `.github/agentic/flows/agentic_reproduction_evidence.py`, and disposition application via `.github/agentic/flows/agentic_triage_review.py` [.github/agentic/flows/agentic_stack_controller.py:18-20]().

Sources: [.github/agentic/flows/agentic_stack_controller.py:15-20](), [.github/agentic/tests/test_agentic_backlog.py:162-190]()

---

## The `agentic_stack.sh` Tooling

The orchestration shell script at `.github/agentic/scripts/agentic_stack.sh` provides local administrative operations for validating execution plans, registering deployments, triggering runs, and retrieving artifacts [.github/agentic/scripts/agentic_stack.sh:1-82]().

### CLI Command Reference

| Command | Implementation / Function | Description |
| :--- | :--- | :--- |
| `validate` | `workflows/fastmcp-stack-*.plan.json` | Validates execution plan JSON structures against Prefect API schemas [.github/agentic/scripts/agentic_stack.sh:20-27]() |
| `register` | `prefect.yaml` deployments | Deploys flows (`cloud-stack-batch`, `cloud-triage-intake`, etc.) to Prefect Cloud for a given git revision [.github/agentic/scripts/agentic_stack.sh:28-41]() |
| `intake` | `deployments/$deployment/create_flow_run` | Triggers a managed intake flow run with stable idempotency keys [.github/agentic/scripts/agentic_stack.sh:42-56]() |
| `run` | `deployments/$deployment/create_flow_run` | Submits a stack controller flow run for a given batch configuration [.github/agentic/scripts/agentic_stack.sh:57-69]() |
| `results` | `/flow_runs/$run` & `/artifacts/filter` | Retrieves final review bins and execution artifacts for a completed controller run [.github/agentic/scripts/agentic_stack.sh:70-81]() |

Sources: [.github/agentic/scripts/agentic_stack.sh:1-82]()

---

