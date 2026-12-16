<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · extra page Instance AI Evaluations Harness · fetched 2026-11-19 -->

# Instance AI Evaluations Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/create-agent-builder-eval/SKILL.md](.agents/skills/create-agent-builder-eval/SKILL.md)
- [.agents/skills/create-agent-builder-eval/local-setup.md](.agents/skills/create-agent-builder-eval/local-setup.md)
- [.agents/skills/create-instance-ai-eval/SKILL.md](.agents/skills/create-instance-ai-eval/SKILL.md)
- [.agents/skills/create-instance-ai-eval/case-shapes.md](.agents/skills/create-instance-ai-eval/case-shapes.md)
- [.agents/skills/create-instance-ai-eval/running-evals.md](.agents/skills/create-instance-ai-eval/running-evals.md)
- [.agents/skills/create-instance-ai-eval/sourcing-cases.md](.agents/skills/create-instance-ai-eval/sourcing-cases.md)
- [.env.eval.example](.env.eval.example)
- [.github/workflows/ci-instance-ai-evals.yml](.github/workflows/ci-instance-ai-evals.yml)
- [.github/workflows/ci-mcp-evals.yml](.github/workflows/ci-mcp-evals.yml)
- [.github/workflows/test-evals-instance-ai.yml](.github/workflows/test-evals-instance-ai.yml)
- [.github/workflows/test-evals-mcp.yml](.github/workflows/test-evals-mcp.yml)
- [.poutine.yml](.poutine.yml)
- [packages/@n8n/instance-ai/evaluations/ARCHITECTURE.md](packages/@n8n/instance-ai/evaluations/ARCHITECTURE.md)
- [packages/@n8n/instance-ai/evaluations/README.md](packages/@n8n/instance-ai/evaluations/README.md)
- [packages/@n8n/instance-ai/evaluations/__tests__/aggregator.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/aggregator.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/args.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/args.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/bucket-from-evaluation.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/bucket-from-evaluation.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/build-orchestrator.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/build-orchestrator.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/build-workflow-build-project.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/build-workflow-build-project.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/build-workflow-seed-cleanup.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/build-workflow-seed-cleanup.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/capture-run-debug.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/capture-run-debug.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/case-pipeline.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/case-pipeline.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/cleanup-build.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/cleanup-build.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/cleanup-lanes.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/cleanup-lanes.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/comparison-format.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/comparison-format.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/comparison-gate.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/comparison-gate.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/data-workflows.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/data-workflows.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/dataset-sync.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/dataset-sync.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/eval-results-dispatcher-contract.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/eval-results-dispatcher-contract.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/fetch-baseline.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/fetch-baseline.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/fixtures/eval-results.not-verified.json](packages/@n8n/instance-ai/evaluations/__tests__/fixtures/eval-results.not-verified.json)
- [packages/@n8n/instance-ai/evaluations/__tests__/fixtures/eval-results.partial-abort.json](packages/@n8n/instance-ai/evaluations/__tests__/fixtures/eval-results.partial-abort.json)
- [packages/@n8n/instance-ai/evaluations/__tests__/lane-allocator.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/lane-allocator.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/lane-users.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/lane-users.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/langtracer-client.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/langtracer-client.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/langtracer-normalize.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/langtracer-normalize.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/langtracer-provider.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/langtracer-provider.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/langtracer-push.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/langtracer-push.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/langtracer-to-exported.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/langtracer-to-exported.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/load-eval-cases.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/load-eval-cases.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/mcp-builder-timeout.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/mcp-builder-timeout.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/mcp-builder.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/mcp-builder.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/prebuilt-coverage.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/prebuilt-coverage.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/prebuilt-workflows.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/prebuilt-workflows.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/recorded-runs.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/recorded-runs.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/reshape.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/reshape.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/scenario-budget-stop.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/scenario-budget-stop.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/summary.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/summary.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/transient-error.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/transient-error.test.ts)
- [packages/@n8n/instance-ai/evaluations/__tests__/write-eval-results.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/write-eval-results.test.ts)
- [packages/@n8n/instance-ai/evaluations/cli/args.ts](packages/@n8n/instance-ai/evaluations/cli/args.ts)
- [packages/@n8n/instance-ai/evaluations/cli/build-mcp-manifest.ts](packages/@n8n/instance-ai/evaluations/cli/build-mcp-manifest.ts)
- [packages/@n8n/instance-ai/evaluations/cli/index.ts](packages/@n8n/instance-ai/evaluations/cli/index.ts)
- [packages/@n8n/instance-ai/evaluations/cli/langtracer-push.ts](packages/@n8n/instance-ai/evaluations/cli/langtracer-push.ts)
- [packages/@n8n/instance-ai/evaluations/cli/mcp-builder.ts](packages/@n8n/instance-ai/evaluations/cli/mcp-builder.ts)
- [packages/@n8n/instance-ai/evaluations/clients/n8n-client.ts](packages/@n8n/instance-ai/evaluations/clients/n8n-client.ts)
- [packages/@n8n/instance-ai/evaluations/comparison/fetch-baseline.ts](packages/@n8n/instance-ai/evaluations/comparison/fetch-baseline.ts)
- [packages/@n8n/instance-ai/evaluations/comparison/format.ts](packages/@n8n/instance-ai/evaluations/comparison/format.ts)
- [packages/@n8n/instance-ai/evaluations/data/agents/index.ts](packages/@n8n/instance-ai/evaluations/data/agents/index.ts)
- [packages/@n8n/instance-ai/evaluations/data/source.ts](packages/@n8n/instance-ai/evaluations/data/source.ts)
- [packages/@n8n/instance-ai/evaluations/data/workflows/index.ts](packages/@n8n/instance-ai/evaluations/data/workflows/index.ts)
- [packages/@n8n/instance-ai/evaluations/harness/agent-execution.ts](packages/@n8n/instance-ai/evaluations/harness/agent-execution.ts)
- [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts](packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts)
- [packages/@n8n/instance-ai/evaluations/harness/capture-run-debug.ts](packages/@n8n/instance-ai/evaluations/harness/capture-run-debug.ts)
- [packages/@n8n/instance-ai/evaluations/harness/cleanup.ts](packages/@n8n/instance-ai/evaluations/harness/cleanup.ts)
- [packages/@n8n/instance-ai/evaluations/harness/prebuilt-workflows.ts](packages/@n8n/instance-ai/evaluations/harness/prebuilt-workflows.ts)
- [packages/@n8n/instance-ai/evaluations/harness/recorded-runs.ts](packages/@n8n/instance-ai/evaluations/harness/recorded-runs.ts)
- [packages/@n8n/instance-ai/evaluations/harness/scenario-execution.ts](packages/@n8n/instance-ai/evaluations/harness/scenario-execution.ts)
- [packages/@n8n/instance-ai/evaluations/harness/schema.ts](packages/@n8n/instance-ai/evaluations/harness/schema.ts)
- [packages/@n8n/instance-ai/evaluations/harness/transient-error.ts](packages/@n8n/instance-ai/evaluations/harness/transient-error.ts)
- [packages/@n8n/instance-ai/evaluations/index.ts](packages/@n8n/instance-ai/evaluations/index.ts)
- [packages/@n8n/instance-ai/evaluations/langsmith/dataset-sync.ts](packages/@n8n/instance-ai/evaluations/langsmith/dataset-sync.ts)
- [packages/@n8n/instance-ai/evaluations/langtracer/client.ts](packages/@n8n/instance-ai/evaluations/langtracer/client.ts)
- [packages/@n8n/instance-ai/evaluations/langtracer/normalize.ts](packages/@n8n/instance-ai/evaluations/langtracer/normalize.ts)
- [packages/@n8n/instance-ai/evaluations/langtracer/provider.ts](packages/@n8n/instance-ai/evaluations/langtracer/provider.ts)
- [packages/@n8n/instance-ai/evaluations/langtracer/push.ts](packages/@n8n/instance-ai/evaluations/langtracer/push.ts)
- [packages/@n8n/instance-ai/evaluations/langtracer/to-exported.ts](packages/@n8n/instance-ai/evaluations/langtracer/to-exported.ts)
- [packages/@n8n/instance-ai/evaluations/report/workflow-report.ts](packages/@n8n/instance-ai/evaluations/report/workflow-report.ts)
- [packages/@n8n/instance-ai/evaluations/run/build-orchestrator.ts](packages/@n8n/instance-ai/evaluations/run/build-orchestrator.ts)
- [packages/@n8n/instance-ai/evaluations/run/case-pipeline.ts](packages/@n8n/instance-ai/evaluations/run/case-pipeline.ts)
- [packages/@n8n/instance-ai/evaluations/run/eval-session.ts](packages/@n8n/instance-ai/evaluations/run/eval-session.ts)
- [packages/@n8n/instance-ai/evaluations/run/lane-setup.ts](packages/@n8n/instance-ai/evaluations/run/lane-setup.ts)
- [packages/@n8n/instance-ai/evaluations/run/lane-users.ts](packages/@n8n/instance-ai/evaluations/run/lane-users.ts)
- [packages/@n8n/instance-ai/evaluations/run/persist.ts](packages/@n8n/instance-ai/evaluations/run/persist.ts)
- [packages/@n8n/instance-ai/evaluations/run/reshape.ts](packages/@n8n/instance-ai/evaluations/run/reshape.ts)
- [packages/@n8n/instance-ai/evaluations/run/tiers.ts](packages/@n8n/instance-ai/evaluations/run/tiers.ts)
- [packages/@n8n/instance-ai/evaluations/summary.ts](packages/@n8n/instance-ai/evaluations/summary.ts)
- [packages/@n8n/instance-ai/evaluations/system-prompts/mock-execution-verify.ts](packages/@n8n/instance-ai/evaluations/system-prompts/mock-execution-verify.ts)
- [packages/@n8n/instance-ai/evaluations/types.ts](packages/@n8n/instance-ai/evaluations/types.ts)
- [packages/@n8n/instance-ai/evaluations/utils/load-eval-cases.ts](packages/@n8n/instance-ai/evaluations/utils/load-eval-cases.ts)
- [packages/@n8n/instance-ai/scripts/run-eval-lanes.sh](packages/@n8n/instance-ai/scripts/run-eval-lanes.sh)
- [packages/cli/src/modules/instance-ai/eval/README.md](packages/cli/src/modules/instance-ai/eval/README.md)
- [packages/cli/src/modules/instance-ai/eval/__tests__/eval-mocked-credentials-helper.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/eval-mocked-credentials-helper.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/execution.service.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/execution.service.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/llm-completion-mock.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/llm-completion-mock.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/llm-wire-server.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/llm-wire-server.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/mock-handler.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/mock-handler.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/mock-quirks.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/mock-quirks.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/node-run-mock.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/node-run-mock.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/openai-responses-envelope.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/openai-responses-envelope.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/provider-shapes.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/provider-shapes.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/request-sanitizer.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/request-sanitizer.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/structured-output-conformance.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/structured-output-conformance.test.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/workflow-analysis.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/workflow-analysis.test.ts)
- [packages/cli/src/modules/instance-ai/eval/eval-mocked-credentials-helper.ts](packages/cli/src/modules/instance-ai/eval/eval-mocked-credentials-helper.ts)
- [packages/cli/src/modules/instance-ai/eval/execution.service.ts](packages/cli/src/modules/instance-ai/eval/execution.service.ts)
- [packages/cli/src/modules/instance-ai/eval/llm-completion-mock.ts](packages/cli/src/modules/instance-ai/eval/llm-completion-mock.ts)
- [packages/cli/src/modules/instance-ai/eval/llm-wire-server.ts](packages/cli/src/modules/instance-ai/eval/llm-wire-server.ts)
- [packages/cli/src/modules/instance-ai/eval/mock-handler.ts](packages/cli/src/modules/instance-ai/eval/mock-handler.ts)
- [packages/cli/src/modules/instance-ai/eval/mock-quirks.ts](packages/cli/src/modules/instance-ai/eval/mock-quirks.ts)
- [packages/cli/src/modules/instance-ai/eval/node-run-mock.ts](packages/cli/src/modules/instance-ai/eval/node-run-mock.ts)
- [packages/cli/src/modules/instance-ai/eval/openai-responses-envelope.ts](packages/cli/src/modules/instance-ai/eval/openai-responses-envelope.ts)
- [packages/cli/src/modules/instance-ai/eval/provider-shapes.ts](packages/cli/src/modules/instance-ai/eval/provider-shapes.ts)
- [packages/cli/src/modules/instance-ai/eval/request-sanitizer.ts](packages/cli/src/modules/instance-ai/eval/request-sanitizer.ts)
- [packages/cli/src/modules/instance-ai/eval/structured-output-conformance.ts](packages/cli/src/modules/instance-ai/eval/structured-output-conformance.ts)
- [packages/cli/src/modules/instance-ai/eval/workflow-analysis.ts](packages/cli/src/modules/instance-ai/eval/workflow-analysis.ts)
- [packages/cli/src/modules/mcp/evaluations/README.md](packages/cli/src/modules/mcp/evaluations/README.md)
- [packages/core/src/execution-engine/__tests__/eval-mock-fixtures.test.ts](packages/core/src/execution-engine/__tests__/eval-mock-fixtures.test.ts)
- [packages/core/src/execution-engine/eval-mock-fixtures.ts](packages/core/src/execution-engine/eval-mock-fixtures.ts)

</details>



## Purpose and scope

The Instance AI evaluations harness tests workflows and standalone Agents built by Instance AI. It exercises real configured models for builds and Agent scenarios, while mocking external tool and service calls; workflow runs use LLM-generated mock HTTP responses. The evaluation package contains several harnesses, including end-to-end Instance AI builds with mocked execution, standalone Agent cases, in-process discovery checks, and pairwise workflow-build comparisons. [packages/@n8n/instance-ai/evaluations/README.md:5-13]()

This page covers the evaluation CLI and scenario flow, mocked workflow execution and credentials, simulated user interaction, result persistence and comparison, case-authoring guidance, and CI entry points. The code is split between the evaluation runner in `packages/@n8n/instance-ai/evaluations/` and server-side evaluation execution services in `packages/cli/src/modules/instance-ai/eval/`. [packages/@n8n/instance-ai/evaluations/README.md:1-15]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:1-25]()[packages/cli/src/modules/instance-ai/eval/execution.service.ts:51-98]()

Sources: [packages/@n8n/instance-ai/evaluations/README.md:1-15](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:1-25](), [packages/cli/src/modules/instance-ai/eval/execution.service.ts:51-98]()

---

## 1. The Evals CLI and Scenario Harness

The CLI entry point, `main()` in `evaluations/cli/index.ts`, composes argument parsing, case loading and selection, lane setup, driver dispatch, persistence, and report emission. It selects either `runWithLangSmith()` when `LANGSMITH_API_KEY` is present or `runDirect()` otherwise; both paths run through the shared persistence wrapper. [packages/@n8n/instance-ai/evaluations/cli/index.ts:12-25]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:33-41]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:107-167]()

The evaluation README identifies five harness modes: `eval:instance-ai`, `eval:agents`, `eval:subagent`, `eval:discovery`, and `eval:pairwise`. They cover different test surfaces, from end-to-end builds and mocked execution through event-scored discovery and LLM-judged pairwise comparison. [packages/@n8n/instance-ai/evaluations/README.md:7-13]()

### CLI composition and run controls

`main()` calls `parseCliArgs()`, loads cases with `loadTestCases()`, and passes the loaded cases to `selectCases()`. The selected cases and any prebuilt-workflow manifest are then used to configure execution lanes. [packages/@n8n/instance-ai/evaluations/cli/index.ts:15-25]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:33-41]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:91-94]()

The CLI applies special concurrency constraints to browser-backed credential fixtures. A local fixture that uses the developer’s real browser must be selected as a single case and cannot run multiple iterations; the CLI forces concurrency to one. Browser-lane cases are also serialized when multiple cases or iterations could contend for the instance-wide browser relay. [packages/@n8n/instance-ai/evaluations/cli/index.ts:27-31]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:43-66]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:68-82]()

When requested, the CLI creates an MCP build-log directory. It also determines whether built workflows should be cleaned up, creates a row sink for completed results, and captures the commit SHA from `LANGSMITH_REVISION_ID` or `GITHUB_SHA`. [packages/@n8n/instance-ai/evaluations/cli/index.ts:84-105]()

### Scenario execution and verification

The README describes a typical end-to-end run as four stages: Instance AI builds a workflow from the test prompt; the server generates per-scenario mock-data hints; the workflow executes with HTTP requests intercepted and answered by an LLM; and an LLM verifies success criteria and categorizes failures. [packages/@n8n/instance-ai/evaluations/README.md:27-34]()

The scenario harness drives the build conversation, captures its server-sent events, extracts outcomes, and assembles a build result for later scenario execution and cleanup. `build-workflow.ts` connects the conversation loop, credential setup, conversation seeding, outcome extraction, and workflow checks. [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:1-8]()[packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:22-77]()

| Harness mode | Role |
|---|---|
| `eval:instance-ai` | End-to-end build, mocked execution, and LLM verification against a running n8n instance. [packages/@n8n/instance-ai/evaluations/README.md:7-10]() |
| `eval:agents` | Standalone Agent build cases from the `agents` suite. [packages/@n8n/instance-ai/evaluations/README.md:9-10]() |
| `eval:subagent` | Legacy command name for the workflow-build compatibility corpus, scored by binary checks. [packages/@n8n/instance-ai/evaluations/README.md:10-12]() |
| `eval:discovery` | In-process orchestrator evaluation scored against required or forbidden tool and dispatch events, without an n8n server. [packages/@n8n/instance-ai/evaluations/README.md:11-13]() |
| `eval:pairwise` | Live orchestrator workflow builds scored by an LLM judge panel, intended for head-to-head comparison. [packages/@n8n/instance-ai/evaluations/README.md:12-13]() |

### CLI and scenario flow

Title: CLI dispatch into the evaluation harness
```mermaid
flowchart TD
    Args["parseCliArgs()"] --> Load["loadTestCases()"]
    Load --> Select["selectCases()"]
    Select --> Lanes["setupLanes()"]
    Lanes --> Check["LANGSMITH_API_KEY present?"]
    Check -->|Yes| LangSmith["runWithLangSmith()"]
    Check -->|No| Direct["runDirect()"]
    LangSmith --> Persist["runEvalAndPersist()"]
    Direct --> Persist
    Persist --> Reports["emitRunReports()"]
    Build["build-workflow.ts conversation harness"] --> Outcome["BuildResult and discovered outcomes"]
    Outcome --> Scenario["Scenario execution and verification"]
```

Sources: [packages/@n8n/instance-ai/evaluations/README.md:7-13](), [packages/@n8n/instance-ai/evaluations/README.md:27-34](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:15-25](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:33-41](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:91-94](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:107-167](), [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:1-8]()

---

## 2. Mocked Execution and Credential Helpers

The server-side `EvalExecutionService` runs workflows with LLM-based HTTP mocking. Its implementation describes a two-phase process: generate per-node mock hints, then run the workflow with a per-execution mock handler. The service receives core workflow dependencies, including `WorkflowRunner`, `ActiveExecutions`, `BinaryDataService`, `DataTableService`, and the workflow and credential loading services. [packages/cli/src/modules/instance-ai/eval/execution.service.ts:100-155]()

`executeWithLlmMock()` establishes any requested wall-clock budget before setup begins and rejects queue mode. The service requires main-process execution because the `configureAdditionalData` closure used to wire the mock would not survive queue serialization; refusing queue mode prevents vendor calls from escaping to real providers without the mock. [packages/cli/src/modules/instance-ai/eval/execution.service.ts:157-177]()

### Workflow analysis and mock boundaries

`workflow-analysis.ts` identifies which workflow nodes need pin data and which AI roots should be treated as units. AI sub-nodes connected through `ai_*` connections are handled through their root rather than pinned individually. Some protocol-specific nodes bypass the HTTP mock and are selected for pin data; the implementation includes database, messaging, and other non-HTTP node types in its bypass list. [packages/cli/src/modules/instance-ai/eval/workflow-analysis.ts:25-56]()[packages/cli/src/modules/instance-ai/eval/workflow-analysis.ts:106-118]()

The README distinguishes four execution categories:

- **Mocked nodes** make HTTP requests that are intercepted and answered by an LLM.
- **Pinned nodes** receive generated output data directly, including triggers and nodes that do not use the intercepted HTTP layer.
- **Real nodes** execute their own logic on mocked or pinned data.
- **Data Table nodes** execute against real tables, which the harness empties and seeds before a scenario. [packages/@n8n/instance-ai/evaluations/README.md:36-43]()

For workflow execution, the server analysis code identifies AI roots, bypass nodes, vendor SDK nodes, and binary dependencies; the execution service imports the corresponding hint-generation, pin-data, HTTP mock, binary fixture, and credential-helper components. [packages/cli/src/modules/instance-ai/eval/workflow-analysis.ts:25-118]()[packages/cli/src/modules/instance-ai/eval/execution.service.ts:66-98]()

### LLM-generated HTTP responses and binary fixtures

`mock-handler.ts` defines the LLM-powered HTTP mock handler. It sanitizes request bodies before including them in the LLM prompt and uses node configuration and scenario context to generate a response with the expected API shape. Its prompt directs the mock model to obtain endpoint-specific quirks, generate the response, and submit it through the response tool. [packages/cli/src/modules/instance-ai/eval/mock-handler.ts:1-30]()[packages/cli/src/modules/instance-ai/eval/mock-handler.ts:35-57]()

The README documents binary response support: the mock layer synthesizes minimal-valid fixtures for common file types, while multipart and raw-binary request bodies are reduced to metadata before reaching the LLM. The trigger-side input can also include binary pin data when a downstream node references `$binary` or is a known binary consumer. [packages/@n8n/instance-ai/evaluations/README.md:45-49]()

### Credential and external-service isolation

`EvalExecutionService` constructs or uses `EvalMockedCredentialsHelper` as part of its evaluation execution dependencies. The helper is imported alongside other mocking components, and the verifier prompt explains the intended semantics: credentials used in eval execution are mock credentials that permit node code to run without reaching real APIs. [packages/cli/src/modules/instance-ai/eval/execution.service.ts:66-75]()[packages/@n8n/instance-ai/evaluations/system-prompts/mock-execution-verify.ts:3-11]()

The evaluation verifier treats mocked responses, missing real credentials, and mock credentials as expected harness behavior rather than failures. It also treats Data Table nodes differently: they run against real tables and are seeded before execution, so an incorrect starting state and an incorrect workflow-built result have different attribution. [packages/@n8n/instance-ai/evaluations/system-prompts/mock-execution-verify.ts:3-18]()

### Mocked execution path

Title: EvalExecutionService and workflow mock boundaries
```mermaid
sequenceDiagram
    participant CLI as "evaluations CLI"
    participant Service as "EvalExecutionService.executeWithLlmMock()"
    participant Analysis as "workflow-analysis.ts"
    participant Runner as "WorkflowRunner"
    participant Wire as "LlmWireServer"
    participant Handler as "mock-handler.ts"
    CLI->>Service: "Request workflow evaluation"
    Service->>Service: "Check main-process mode and establish budget"
    Service->>Analysis: "Analyze workflow and prepare hints or pin data"
    Service->>Wire: "Start local interception"
    Service->>Runner: "Execute workflow with evaluation additional data"
    Runner->>Wire: "Node issues intercepted HTTP request"
    Wire->>Handler: "Generate response from sanitized request and context"
    Handler-->>Wire: "Return mock response"
    Wire-->>Runner: "Deliver response to node"
    Runner-->>Service: "Return execution result"
```

Sources: [packages/cli/src/modules/instance-ai/eval/execution.service.ts:66-177](), [packages/cli/src/modules/instance-ai/eval/workflow-analysis.ts:25-118](), [packages/cli/src/modules/instance-ai/eval/mock-handler.ts:1-57](), [packages/@n8n/instance-ai/evaluations/README.md:36-49](), [packages/@n8n/instance-ai/evaluations/system-prompts/mock-execution-verify.ts:3-18]()

---

## 3. User Proxy and Simulation

The build harness wires `UserProxyLlm` into the multi-turn conversation driver. Its configuration supports conversation messages, follow-up messages, confirmation behavior, credential allowlists, and credential-test bypasses. This lets the test harness model the user side of a conversation while the live Instance AI system responds through its normal conversation path. [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:91-100]()[packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:121-167]()

The conversation harness starts an SSE connection, waits for activity, records user turns, drives a multi-turn conversation, and can construct auto-approval payloads. It also captures events and tracks approved requests as part of the conversation driver state. [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:22-31]()[packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:128-167]()

The evaluation types define captured events, tool calls, Agent activity, and conversation metrics. Captured tool calls record the tool name, arguments, result or error, and duration; metrics include tool calls, spawned sub-agents, confirmation requests, and run completion status. [packages/@n8n/instance-ai/evaluations/types.ts:63-107]()[packages/@n8n/instance-ai/evaluations/types.ts:113-131]()

### User proxy in the conversation loop

Title: Simulated user and streamed Instance AI conversation
```mermaid
sequenceDiagram
    participant Build as "build-workflow.ts"
    participant Proxy as "UserProxyLlm"
    participant Client as "N8nClient"
    participant Instance as "Instance AI thread"
    participant Events as "CapturedEvent[]"
    Build->>Client: "Start SSE connection"
    Build->>Proxy: "Drive multi-turn conversation"
    Proxy->>Client: "Submit user turn or confirmation"
    Client->>Instance: "Send message or confirm request"
    Instance-->>Events: "Stream tool, agent, and text events"
    Events-->>Build: "Extract outcome and conversation metrics"
    Build->>Build: "Wait for all activity and run workflow checks"
```

Sources: [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:22-31](), [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:71-77](), [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:91-100](), [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:121-167](), [packages/@n8n/instance-ai/evaluations/types.ts:63-131]()

---

## 4. Comparison Gates, Reporting, and Persistence

The CLI wraps driver execution in `runEvalAndPersist()`. The CLI comments describe an always-write guarantee: even if a run throws because of a timeout, budget abort, lane failure, or memory exhaustion, completed scenarios are aggregated from partial results so the run still writes `eval-results.json`. Completed rows are journaled through `createRowSink()`. [packages/@n8n/instance-ai/evaluations/cli/index.ts:102-114]()

After the persistence wrapper returns, the CLI calls `emitRunReports()`. When LangSmith is enabled, the CLI passes through experiment metadata from `runWithLangSmith()`; without it, the direct driver produces the same evaluation rows and local artifacts without LangSmith experiment tracking. [packages/@n8n/instance-ai/evaluations/cli/index.ts:107-167]()

The evaluation types distinguish checklist categories—`structure`, `data`, `behavior`, and `execution`—and verification strategies—`programmatic` and `llm`. Checklist results can include failure categories and root-cause attribution. [packages/@n8n/instance-ai/evaluations/types.ts:21-43]()

The README describes `eval:pairwise` as a live orchestrator workflow-build harness scored by an LLM judge panel against do/don’t lists. It is intended for head-to-head comparisons on the same dataset. [packages/@n8n/instance-ai/evaluations/README.md:12-13]()

### Persistence and reporting flow

Title: Completed rows, partial results, and run reports
```mermaid
flowchart TD
    Cases["Selected test cases"] --> Driver["runWithLangSmith() or runDirect()"]
    Driver --> Rows["createRowSink() journals completed rows"]
    Driver --> Partial["partialResults"]
    Rows --> Persist["runEvalAndPersist()"]
    Partial --> Persist
    Persist --> ResultFile["eval-results.json"]
    Persist --> Gate["outcome and gate"]
    Persist --> ReportPaths["JSON and PR-comment paths"]
    ReportPaths --> Emit["emitRunReports()"]
```

Sources: [packages/@n8n/instance-ai/evaluations/cli/index.ts:21-25](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:102-114](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:128-167]()

---

## 5. AI Agent Skills and CI Pipelines

### The `create-instance-ai-eval` skill

The `n8n:create-instance-ai-eval` skill is the authoring guide for Instance AI workflow and Agent evaluation cases. It directs workflow cases to `evaluations/data/workflows/` and standalone Agent cases to `evaluations/data/agents/`; the disk loader discovers JSON files in both locations. Cases are validated against a strict schema, so unknown fields fail during loading. [.agents/skills/create-instance-ai-eval/SKILL.md:1-22]()

The skill recommends authoring cases locally, calibrating them against a real build, and pushing them to a LangTracer suite with `eval:langtracer-push`, rather than committing new case JSON files as the durable case source. The evaluation CLI can read cases back from a suite using `--source langtracer`. [.agents/skills/create-instance-ai-eval/SKILL.md:24-41]()

Before sourcing or authoring a case, the skill instructs the agent to confirm the target suite and the desired autonomy level. It defines four decision gates—selection, shape and expectations, calibration, and push—and requires calibration verdicts that change a case’s meaning to be surfaced rather than silently accepted. [.agents/skills/create-instance-ai-eval/SKILL.md:43-105]()

In checkpoint mode, the skill has the driver review the live conversation and built workflow during calibration. It describes links to the thread and workflow on the instance and provides for sharing the credentials used to sign in. [.agents/skills/create-instance-ai-eval/SKILL.md:107-119]()

### CI eval workflows

The reusable workflow `.github/workflows/test-evals-instance-ai.yml` accepts inputs for branch, case filter, tier, LangTracer suite, sandbox provider, iterations, experiment name, PR number, cache and revision SHAs, model configuration, and concurrency settings. Its default suite is `baseline`, default sandbox provider is `n8n-sandbox`, and default iteration count is three. [.github/workflows/test-evals-instance-ai.yml:1-51]()[.github/workflows/test-evals-instance-ai.yml:97-154]()

The workflow’s model inputs support provider/model overrides, optional model URLs and keys, reasoning effort, and structured-output support. The lane and evaluation-concurrency inputs let callers vary the number of n8n containers and concurrent scenarios. [.github/workflows/test-evals-instance-ai.yml:62-95]()[.github/workflows/test-evals-instance-ai.yml:127-154]()

The CLI uses the selected cases and run arguments to set up lanes and dispatch to the direct or LangSmith driver. In the reusable workflow, the `run-evals` job is configured for an 8-vCPU runner; the workflow comments explain that full-suite, ten-iteration baselines need substantial execution time. [packages/@n8n/instance-ai/evaluations/cli/index.ts:33-41]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:91-94]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:107-167]()[.github/workflows/test-evals-instance-ai.yml:156-161]()

The provided file list also includes `.github/workflows/ci-instance-ai-evals.yml`, but its contents are not included here. This page therefore does not infer its triggers, job dependencies, or PR-gating behavior.

### Authoring-to-CI path

Title: Skill guidance mapped to evaluation code and CI inputs
```mermaid
flowchart LR
    Skill["create-instance-ai-eval/SKILL.md"] --> Case["JSON case in data/workflows or data/agents"]
    Case --> Schema["harness/schema.ts strict validation"]
    Case --> Suite["LangTracer suite"]
    Suite --> Source["loadTestCases() and selectCases()"]
    Inputs["test-evals-instance-ai.yml inputs"] --> CLI["evaluations/cli/index.ts"]
    Source --> CLI
    CLI --> Lanes["setupLanes()"]
    Lanes --> Driver["runWithLangSmith() or runDirect()"]
    Driver --> Persist["runEvalAndPersist()"]
```

Sources: [.agents/skills/create-instance-ai-eval/SKILL.md:11-41](), [.github/workflows/test-evals-instance-ai.yml:1-95](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:15-41](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:91-94]()

---

## Natural Language Space to Code Entity Space

The evaluations system’s domain concepts map to concrete code entities. The diagrams below use the implementation names so readers can follow the path from authoring and running an evaluation to server-side workflow execution.

Title: Evaluation concepts mapped to code entities
```mermaid
flowchart TD
    NLCase["Authored evaluation case"] --> Skill["create-instance-ai-eval/SKILL.md"]
    NLCase --> CaseDirs["data/workflows and data/agents"]
    NLCase --> Schema["harness/schema.ts"]
    NLRun["Run evaluation"] --> CLI["evaluations/cli/index.ts"]
    CLI --> Args["cli/args.ts parseCliArgs()"]
    CLI --> Source["data/source.ts loadTestCases()"]
    CLI --> Selection["run/case-selection.ts selectCases()"]
    CLI --> LaneSetup["run/lane-setup.ts setupLanes()"]
    NLConversation["Build conversation"] --> Build["harness/build-workflow.ts"]
    Build --> Proxy["utils/user-proxy/UserProxyLlm"]
    NLMocking["Mocked workflow execution"] --> Execution["eval/execution.service.ts EvalExecutionService"]
    Execution --> Analysis["eval/workflow-analysis.ts"]
    Execution --> Handler["eval/mock-handler.ts"]
    Execution --> Credentials["eval/eval-mocked-credentials-helper.ts"]
```

Sources: [.agents/skills/create-instance-ai-eval/SKILL.md:11-22](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:15-25](), [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:1-8](), [packages/@n8n/instance-ai/evaluations/harness/build-workflow.ts:91-100](), [packages/cli/src/modules/instance-ai/eval/execution.service.ts:66-98](), [packages/cli/src/modules/instance-ai/eval/execution.service.ts:134-177]()

Title: Evaluation outcomes mapped to persistence, reporting, and CI
```mermaid
flowchart LR
    NLDriver["Experiment-tracked run"] --> LangSmith["run/langsmith-driver.ts runWithLangSmith()"]
    NLDriver2["Local direct run"] --> Direct["run/direct-driver.ts runDirect()"]
    CLI["evaluations/cli/index.ts main()"] --> LangSmith
    CLI --> Direct
    LangSmith --> Persist["run/persist.ts runEvalAndPersist()"]
    Direct --> Persist
    Persist --> RowSink["createRowSink()"]
    Persist --> Reports["run/reporters.ts emitRunReports()"]
    CI["test-evals-instance-ai.yml"] --> CLI
    Skill["create-instance-ai-eval/SKILL.md"] --> Suite["LangTracer suite"]
    Suite --> CLI
```

Sources: [packages/@n8n/instance-ai/evaluations/cli/index.ts:21-25](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:107-167](), [.github/workflows/test-evals-instance-ai.yml:1-51](), [.github/workflows/test-evals-instance-ai.yml:97-154](), [.agents/skills/create-instance-ai-eval/SKILL.md:24-41]()

---

## Summary

The evaluation harness combines a CLI, case-selection and lane setup, conversational build scenarios, server-side workflow execution, and result persistence. It can use LangSmith experiment tracking or a direct local driver, while the server-side execution service uses LLM-generated hints and intercepted HTTP responses to test workflow behavior without relying on live external APIs. [packages/@n8n/instance-ai/evaluations/cli/index.ts:33-41]()[packages/@n8n/instance-ai/evaluations/cli/index.ts:91-167]()[packages/cli/src/modules/instance-ai/eval/execution.service.ts:100-177]()[packages/@n8n/instance-ai/evaluations/README.md:27-43]()

The case-authoring skill guides local authoring, calibration, and LangTracer suite publication, while the reusable GitHub Actions workflow exposes suite, tier, model, iteration, and concurrency inputs for evaluation runs. [.agents/skills/create-instance-ai-eval/SKILL.md:11-41]()[.github/workflows/test-evals-instance-ai.yml:1-95]()

Sources: [packages/@n8n/instance-ai/evaluations/cli/index.ts:33-41](), [packages/@n8n/instance-ai/evaluations/cli/index.ts:91-167](), [packages/cli/src/modules/instance-ai/eval/execution.service.ts:100-177](), [packages/@n8n/instance-ai/evaluations/README.md:27-43](), [.agents/skills/create-instance-ai-eval/SKILL.md:11-41](), [.github/workflows/test-evals-instance-ai.yml:1-95]()

---

*End of 5.5.4 - Instance AI Evaluations Harness*

---

