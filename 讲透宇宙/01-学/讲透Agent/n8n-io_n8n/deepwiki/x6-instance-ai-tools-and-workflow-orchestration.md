<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · extra page Instance AI Tools and Workflow Orchestration · fetched 2026-11-13 -->

# Instance AI Tools and Workflow Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/instance-ai/knowledge-base/reference/workflow-builder-guardrails.md](packages/@n8n/instance-ai/knowledge-base/reference/workflow-builder-guardrails.md)
- [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md](packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md)
- [packages/@n8n/instance-ai/src/agent/shared-prompts.ts](packages/@n8n/instance-ai/src/agent/shared-prompts.ts)
- [packages/@n8n/instance-ai/src/knowledge-base/__tests__/materialize-knowledge-base.test.ts](packages/@n8n/instance-ai/src/knowledge-base/__tests__/materialize-knowledge-base.test.ts)
- [packages/@n8n/instance-ai/src/knowledge-base/materialize-knowledge-base.ts](packages/@n8n/instance-ai/src/knowledge-base/materialize-knowledge-base.ts)
- [packages/@n8n/instance-ai/src/tools/__tests__/credentials.tool.test.ts](packages/@n8n/instance-ai/src/tools/__tests__/credentials.tool.test.ts)
- [packages/@n8n/instance-ai/src/tools/__tests__/workflows.tool.test.ts](packages/@n8n/instance-ai/src/tools/__tests__/workflows.tool.test.ts)
- [packages/@n8n/instance-ai/src/tools/credentials.tool.ts](packages/@n8n/instance-ai/src/tools/credentials.tool.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/__tests__/report-verification-verdict.tool.test.ts](packages/@n8n/instance-ai/src/tools/orchestration/__tests__/report-verification-verdict.tool.test.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/__tests__/verify-built-workflow.tool.test.ts](packages/@n8n/instance-ai/src/tools/orchestration/__tests__/verify-built-workflow.tool.test.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/report-verification-verdict.tool.ts](packages/@n8n/instance-ai/src/tools/orchestration/report-verification-verdict.tool.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verification/__tests__/analyze-result.test.ts](packages/@n8n/instance-ai/src/tools/orchestration/verification/__tests__/analyze-result.test.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verification/__tests__/scripted-gate-run.test.ts](packages/@n8n/instance-ai/src/tools/orchestration/verification/__tests__/scripted-gate-run.test.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verification/analyze-result.ts](packages/@n8n/instance-ai/src/tools/orchestration/verification/analyze-result.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verification/finalize-result.ts](packages/@n8n/instance-ai/src/tools/orchestration/verification/finalize-result.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verification/scripted-gate-run.ts](packages/@n8n/instance-ai/src/tools/orchestration/verification/scripted-gate-run.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verification/types.ts](packages/@n8n/instance-ai/src/tools/orchestration/verification/types.ts)
- [packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts](packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts)
- [packages/@n8n/instance-ai/src/tools/workflows.tool.ts](packages/@n8n/instance-ai/src/tools/workflows.tool.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts](packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/__tests__/credential-utils.test.ts](packages/@n8n/instance-ai/src/tools/workflows/__tests__/credential-utils.test.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/__tests__/resolve-credentials.test.ts](packages/@n8n/instance-ai/src/tools/workflows/__tests__/resolve-credentials.test.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/__tests__/setup-workflow.service.test.ts](packages/@n8n/instance-ai/src/tools/workflows/__tests__/setup-workflow.service.test.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/__tests__/workflow-validation-warnings.test.ts](packages/@n8n/instance-ai/src/tools/workflows/__tests__/workflow-validation-warnings.test.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts](packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/credential-utils.ts](packages/@n8n/instance-ai/src/tools/workflows/credential-utils.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/resolve-credentials.ts](packages/@n8n/instance-ai/src/tools/workflows/resolve-credentials.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/setup-workflow.service.ts](packages/@n8n/instance-ai/src/tools/workflows/setup-workflow.service.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/workflow-build-telemetry.ts](packages/@n8n/instance-ai/src/tools/workflows/workflow-build-telemetry.ts)
- [packages/@n8n/instance-ai/src/tools/workflows/workflow-validation-warnings.ts](packages/@n8n/instance-ai/src/tools/workflows/workflow-validation-warnings.ts)
- [packages/@n8n/instance-ai/src/workflow-loop/__tests__/guidance.test.ts](packages/@n8n/instance-ai/src/workflow-loop/__tests__/guidance.test.ts)
- [packages/@n8n/instance-ai/src/workflow-loop/__tests__/workflow-loop-controller.test.ts](packages/@n8n/instance-ai/src/workflow-loop/__tests__/workflow-loop-controller.test.ts)
- [packages/@n8n/instance-ai/src/workflow-loop/guidance.ts](packages/@n8n/instance-ai/src/workflow-loop/guidance.ts)
- [packages/@n8n/instance-ai/src/workflow-loop/workflow-loop-controller.ts](packages/@n8n/instance-ai/src/workflow-loop/workflow-loop-controller.ts)
- [packages/@n8n/instance-ai/src/workflow-loop/workflow-loop-state.ts](packages/@n8n/instance-ai/src/workflow-loop/workflow-loop-state.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/prebaked-workspace-bundle.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/prebaked-workspace-bundle.test.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/workspace-files.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/workspace-files.test.ts)
- [packages/@n8n/instance-ai/src/workspace/prebaked-workspace-bundle.ts](packages/@n8n/instance-ai/src/workspace/prebaked-workspace-bundle.ts)
- [packages/@n8n/instance-ai/src/workspace/workspace-files.ts](packages/@n8n/instance-ai/src/workspace/workspace-files.ts)
- [packages/@n8n/workflow-sdk/src/lint/sdk/workflow-sdk-lint.test.ts](packages/@n8n/workflow-sdk/src/lint/sdk/workflow-sdk-lint.test.ts)
- [packages/@n8n/workflow-sdk/src/lint/sdk/workflow-sdk-lint.ts](packages/@n8n/workflow-sdk/src/lint/sdk/workflow-sdk-lint.ts)
- [packages/@n8n/workflow-sdk/src/prompts/index.ts](packages/@n8n/workflow-sdk/src/prompts/index.ts)
- [packages/@n8n/workflow-sdk/src/prompts/sdk-reference/index.ts](packages/@n8n/workflow-sdk/src/prompts/sdk-reference/index.ts)
- [packages/@n8n/workflow-sdk/src/prompts/sdk-reference/sdk-language.test.ts](packages/@n8n/workflow-sdk/src/prompts/sdk-reference/sdk-language.test.ts)
- [packages/@n8n/workflow-sdk/src/prompts/sdk-reference/sdk-language.ts](packages/@n8n/workflow-sdk/src/prompts/sdk-reference/sdk-language.ts)
- [packages/cli/src/modules/mcp/__tests__/get-workflow-best-practices.tool.test.ts](packages/cli/src/modules/mcp/__tests__/get-workflow-best-practices.tool.test.ts)
- [packages/cli/src/modules/mcp/__tests__/get-workflow-sdk-reference.tool.test.ts](packages/cli/src/modules/mcp/__tests__/get-workflow-sdk-reference.tool.test.ts)
- [packages/cli/src/modules/mcp/tools/workflow-builder/get-workflow-best-practices.tool.ts](packages/cli/src/modules/mcp/tools/workflow-builder/get-workflow-best-practices.tool.ts)
- [packages/cli/src/modules/mcp/tools/workflow-builder/get-workflow-sdk-reference.tool.ts](packages/cli/src/modules/mcp/tools/workflow-builder/get-workflow-sdk-reference.tool.ts)
- [packages/cli/src/modules/mcp/tools/workflow-builder/sdk-reference-content.ts](packages/cli/src/modules/mcp/tools/workflow-builder/sdk-reference-content.ts)

</details>



## Purpose and Scope
This page details the implementation, data flow, architecture, and tool catalog of n8n's Instance AI autonomous agent system (`@n8n/instance-ai` and `packages/cli/src/modules/instance-ai/`). It covers core domain tools such as workflow compilation (`build-workflow`), automated simulation/verification (`verify-built-workflow`), execution monitoring (`executions`), credential resolution (`credentials`), data management (`data-tables`), and runtime skills. It also documents verification claims and human-in-the-loop (HITL) confirmation session grants (`always allow`).

Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:1-175](), `packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts:1-50]()

---

## 1. Instance AI Tool Catalog Architecture

The Instance AI engine exposes a specialized tool catalog designed to interact directly with the core n8n runtime. These tools perform workflow compilation from code, simulate and verify workflow behavior, manage and query workflow executions, resolve credentials with security scopes, manipulate in-workflow data tables, and provide runtime skills that enhance the agent's capabilities.

This catalog provides the bridge from natural language commands issued by the orchestrator agent to concrete backend service calls interacting with n8n's workflow engine and persistence layers.

Diagram: Instance AI Tool Catalog Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[AI Agent]"
        A["User / Orchestrator Prompt"] --> B["InstanceAgent / Orchestrator"]
    end

    subgraph "ToolRoutingAndInvocationLayer"
        B --> C["buildWorkflowTool"]
        B --> D["verifyBuiltWorkflowTool"]
        B --> E["executionsTool"]
        B --> F["credentialsTool"]
        B --> G["dataTableTool"]
    end

    subgraph "CodeEntityAndBackendServiceLayer"
        C --> H["InstanceAiAdapterService (Workflow CRUD)"]
        D --> I["PlanVerificationSimulation & ExecutionEngine"]
        E --> J["ExecutionRepository & ActiveExecutions"]
        K["CredentialsService & CredentialsFinderService"] --> F
        L["DataTableRepository & DataTableService"] --> G
    end

    classDef codeEntity fill:#f0f0f0,stroke:#000,stroke-width:1px;
    class H,I,J,K,L codeEntity;

    style B stroke-dasharray: 5 5
```
Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:1-175](), `packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts:1-50](), `packages/@n8n/instance-ai/src/tools/workflows.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows.tool.ts:1-50]()

### Core Domain Tools

- **`build-workflow`**  
  Converts TypeScript SDK source files (`@n8n/workflow-sdk`) into executable workflow JSON via `compileWorkflowSource`. It ensures workflow node IDs and webhook IDs are stable, applies credential resolution, runs validation and diagnostics, handles node grouping and build failure tracker logic, and persists build results including draft or published workflows [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:1-175]().

- **`verify-built-workflow`**  
  Executes a simulated verification plan for a workflow via `runWorkflowVerification`. This includes trigger simulation, step continuity checks, and verification obligations assessment. It produces structured outcomes regarding readiness or deficiencies of a workflow [packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts:1-150]().

- **`executions`**  
  Manages workflow executions: retrieving run logs, interacting with step execution modes, running individual nodes or steps for testing or debugging, and analyzing execution outcomes via `ExecutionService` [packages/@n8n/instance-ai/src/tools/__tests__/workflows.tool.test.ts:129-137]().

- **`credentials`**  
  Lists credentials, resolves scoped credentials for workflow usage via `resolveCredentials`, generates credential resolution notes to guide setup or remediation, and manages credential lifecycle in the workflow context [packages/@n8n/instance-ai/src/tools/credentials.tool.ts:1-110]().

- **`data-tables`**  
  Provides tools for managing in-workflow data tables, structured data storage critical for certain workflows. Supports table schema inspection, row querying, insertion, updates, and summaries via `DataTableService` [packages/@n8n/instance-ai/src/tools/__tests__/workflows.tool.test.ts:149-160]().

Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:1-175](), `packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/orchestration/verify-built-workflow.tool.ts:1-150](), `packages/@n8n/instance-ai/src/tools/credentials.tool.ts` [packages/@n8n/instance-ai/src/tools/credentials.tool.ts:1-110]()

---

## 2. Build Pipeline & Workflow Orchestration

The `build-workflow` tool manages a deterministic pipeline that converts workspace TypeScript source files into runtime workflows through these core stages:

1. **Workspace Source Binding**  
   Normalizes paths and binds source files to workflows, tracking this via `WorkflowSourceFileBinding` records [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:63-71]().

2. **Compilation**  
   Calls `compileWorkflowSource` to convert the TypeScript SDK code into a `WorkflowJSON` object [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:77-78]().

3. **Validation and Credential Resolution**  
   Runs detailed checks on the compiled workflow to ensure node consistency, webhook ID preservation, and credential availability via `resolveCredentials` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:18-22]().

4. **Saving and Publishing**  
   Persists the workflow using optimistic concurrency control with checksum hashes via workflow document services (`createFromWorkflowJSON` / `updateFromWorkflowJSON`) [packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts:183-208]().

Diagram: Build Pipeline Execution Flow
```mermaid
sequenceDiagram
    participant Agent as "InstanceAgent"
    participant Tool as "BuildWorkflowTool"
    participant Compiler as "compileWorkflowSource"
    participant Adapter as "WorkflowService"
    participant Repo as "WorkflowRepository"

    Agent->>Tool: "build-workflow({ filePath })"
    Tool->>Compiler: "compileWorkflowSource(filePath)"
    Compiler-->>Tool: "WorkflowJSON & Diagnostics"
    Tool->>Adapter: "createFromWorkflowJSON / updateFromWorkflowJSON"
    Adapter->>Repo: "Persist Workflow Entity & Version"
    Repo-->>Adapter: "Saved VersionId & ActiveVersionId"
    Adapter-->>Tool: "WorkflowBuildOutcome"
    Tool-->>Agent: "Build Success / Warnings / Publish State"
```
Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:77-78](), `packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts` [packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts:183-208]()

Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:63-80](), `packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts` [packages/@n8n/instance-ai/src/tools/workflows/__tests__/build-workflow.tool.test.ts:183-208]()

---

## 3. Runtime Skills System

Runtime skills are modular behavioral components loaded dynamically by the agent to extend its capabilities. They reside under `packages/@n8n/instance-ai/skills/` [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md:1-32]().

| Skill ID                   | Recommended Tools                                        | Description & Primary Use Case                                                                                                                                                             |
|----------------------------|---------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `workflow-builder`          | `read_file`, `write_file`, `build-workflow`, `workflows` | Main skill for creating new workflows or editing existing ones using `@n8n/workflow-sdk` [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md:1-32](). |
| `data-table-manager`       | `data-tables`                                           | Loaded when workflows create or modify Data Tables [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md:9-10]().                                      |
| `credential-recipe-research`| `research`, `workflows`                                 | Composes credential parameter hints and security recipes.                                                                                                                                  |
| `post-build-flow`           | `ask_user`, `credentials`, `executions`, `workflows`   | Manages post-build tasks such as setup completion and workflow activation.                                                                                                                 |

Diagram: Runtime Skills and Tool Mapping
```mermaid
graph LR
    subgraph RuntimeSkillsModule ["Runtime Skills Module"]
        WFBuilder["workflow-builder"]
        DataTableMgr["data-table-manager"]
        CredResearch["credential-recipe-research"]
        PostBuildFlow["post-build-flow"]
    end

    subgraph ToolLayer ["Tools"]
        B["build-workflow"]
        V["verify-built-workflow"]
        C["credentials"]
        DT["data-tables"]
        E["executions"]
    end

    WFBuilder --> B
    DataTableMgr --> DT
    CredResearch --> C
    PostBuildFlow --> B
    PostBuildFlow --> C
    PostBuildFlow --> E
```
Sources: `packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md` [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md:1-32]()

Sources: `packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md` [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md:1-32]()

---

## 4. Verification Claims and HITL Session Grants

Instance AI enforces a human-in-the-loop (HITL) security model for sensitive state changes via session-scoped "always allow" grants stored per thread (`buildWorkflowActionSessionGrantKey`, `buildCredentialDestinationGrantKey`).

Diagram: HITL Confirmation and Session Grant Flow
```mermaid
graph LR
    A["Agent Tool Request"] --> B{"Requires Permission?"}
    B -- No --> C["Execute Operation"]
    B -- Yes --> D{"Session Grant Exists?"}
    D -- Yes --> C
    D -- No --> E["Suspend and Emit Confirmation Card"]
    E --> F["User Approval / Always Allow"]
    F --> G["Persist Grant Key to Thread Store"]
    G --> C
```
Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:111-120](), `packages/@n8n/instance-ai/src/tools/workflows.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows.tool.ts:9-14]()

Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:111-120](), `packages/@n8n/instance-ai/src/tools/workflows.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows.tool.ts:9-14]()

---

# Summary

This page outlined the technical design of Instance AI's tool catalog and workflow orchestration, including domain tools, the build pipeline, runtime skills, and HITL session grants.

Sources: `packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts` [packages/@n8n/instance-ai/src/tools/workflows/build-workflow.tool.ts:1-175](), `packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md` [packages/@n8n/instance-ai/skills/workflow-builder/SKILL.md:1-32]()

---

