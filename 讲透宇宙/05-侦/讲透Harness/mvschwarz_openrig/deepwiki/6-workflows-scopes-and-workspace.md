<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 6 Workflows, Scopes and Workspace · fetched 2026-11-13 -->

# Workflows, Slices and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/as-built/architecture/content-surfaces.md](docs/as-built/architecture/content-surfaces.md)
- [docs/as-built/architecture/coordination-primitive.md](docs/as-built/architecture/coordination-primitive.md)
- [docs/as-built/architecture/living-notes-review.md](docs/as-built/architecture/living-notes-review.md)
- [docs/as-built/architecture/mission-control.md](docs/as-built/architecture/mission-control.md)
- [docs/as-built/architecture/workflow-runtime.md](docs/as-built/architecture/workflow-runtime.md)
- [docs/as-built/architecture/workspace-primitive.md](docs/as-built/architecture/workspace-primitive.md)
- [docs/reference/project-release-profile.yaml](docs/reference/project-release-profile.yaml)
- [packages/cli/src/commands/workflow-follow.ts](packages/cli/src/commands/workflow-follow.ts)
- [packages/cli/src/commands/workflow-render.ts](packages/cli/src/commands/workflow-render.ts)
- [packages/cli/src/commands/workflow.ts](packages/cli/src/commands/workflow.ts)
- [packages/cli/test/workflow-follow-connect-deadline.test.ts](packages/cli/test/workflow-follow-connect-deadline.test.ts)
- [packages/cli/test/workflow-follow.test.ts](packages/cli/test/workflow-follow.test.ts)
- [packages/cli/test/workflow-render.test.ts](packages/cli/test/workflow-render.test.ts)
- [packages/cli/test/workflow.test.ts](packages/cli/test/workflow.test.ts)
- [packages/daemon/src/domain/workflow-exception-readiness.ts](packages/daemon/src/domain/workflow-exception-readiness.ts)
- [packages/daemon/src/domain/workflow-exception-router.ts](packages/daemon/src/domain/workflow-exception-router.ts)
- [packages/daemon/src/domain/workflow-projector.ts](packages/daemon/src/domain/workflow-projector.ts)
- [packages/daemon/src/domain/workflow-reconciliation.ts](packages/daemon/src/domain/workflow-reconciliation.ts)
- [packages/daemon/src/domain/workflow-runtime.ts](packages/daemon/src/domain/workflow-runtime.ts)
- [packages/daemon/src/domain/workflow-step-trail-log.ts](packages/daemon/src/domain/workflow-step-trail-log.ts)
- [packages/daemon/src/project-lifecycle-surface.ts](packages/daemon/src/project-lifecycle-surface.ts)
- [packages/daemon/src/routes/workflow.ts](packages/daemon/src/routes/workflow.ts)
- [packages/daemon/test/workflow-dependency-reentry.test.ts](packages/daemon/test/workflow-dependency-reentry.test.ts)
- [packages/daemon/test/workflow-reconciliation.test.ts](packages/daemon/test/workflow-reconciliation.test.ts)
- [packages/daemon/test/workflow-step-trail-log.test.ts](packages/daemon/test/workflow-step-trail-log.test.ts)

</details>



This section governs the execution graphs, state projections, and workspace primitives that power multi-agent missions in OpenRig. It bridges high-level project intentions (`project.yaml`, `mission.yaml`, `SPEC.md`) with concrete daemon-managed workflow instances, execution views, and validation runtimes.

This is a parent page. For deep technical details, refer to the following child pages:
- [Workflow Engine and Execution View](#6.1) — Workflow compile/instantiate, runtime, projector, reconciliation, exception routers, spec cache and validator, execution view model.
- [Scopes, Slices and Missions](#6.2) — Scope CLI/fs/audit, scope view projection, slice indexer and detail projector, missions and review composition.
- [Workspace Primitive and Doctor](#6.3) — Workspace scaffolding, project.yaml/mission/slice files, workspace doctor diagnostics, config routes.

---

## Workflow Engine and Execution Architecture

The workflow engine coordinates structured agent tasks through declarative specifications and a strict transactional-scribe contract (`[packages/daemon/src/domain/workflow-projector.ts:1-23]()`). Workflow specifications are compiled, validated via `WorkflowValidator`, and instantiated into managed runs via `WorkflowRuntime` (`[packages/daemon/src/domain/workflow-runtime.ts:5-12]()`). 

To prevent lost handoffs, the workflow projector enforces that closing a current frontier packet (`qitem`) and creating the next step queue item occur inside a single daemon-managed database transaction (`[packages/daemon/src/domain/workflow-projector.ts:6-23]()`). HTTP endpoints backing the CLI are mounted via `workflowRoutes()` (`[packages/daemon/src/routes/workflow.ts:14-30]()`).

### Diagram: Workflow Engine and Transactional Scribe
```mermaid
graph TD
  cli_workflow_cmd["cli_workflow_cmd [packages/cli/src/commands/workflow.ts]"] --> WorkflowRoutes["WorkflowRoutes [packages/daemon/src/routes/workflow.ts]"]
  WorkflowRoutes --> WorkflowRuntime["WorkflowRuntime [packages/daemon/src/domain/workflow-runtime.ts]"]
  WorkflowRuntime --> WorkflowSpecCache["WorkflowSpecCache [packages/daemon/src/domain/workflow-spec-cache.ts]"]
  WorkflowRuntime --> WorkflowProjector["WorkflowProjector [packages/daemon/src/domain/workflow-projector.ts]"]
  WorkflowProjector --> DBTx["db.transaction [packages/daemon/src/domain/workflow-projector.ts]"]
  DBTx --> QueueRepository["QueueRepository [packages/daemon/src/domain/queue-repository.ts]"]
  DBTx --> WorkflowStepTrailLog["WorkflowStepTrailLog [packages/daemon/src/domain/workflow-step-trail-log.ts]"]
```
*Sources: `[packages/cli/src/commands/workflow.ts:1-30]()`, `[packages/daemon/src/routes/workflow.ts:14-30]()`, `[packages/daemon/src/domain/workflow-runtime.ts:5-12]()`, `[packages/daemon/src/domain/workflow-projector.ts:1-23]()`, `[packages/daemon/src/domain/workflow-step-trail-log.ts:1-10]()`*

For complete compilation rules, exception routing, and execution view models, see [Workflow Engine and Execution View](#6.1).

---

## Scopes, Slices and Missions

Scopes, slices, and missions provide the structural hierarchy for project execution. Missions partition work into ordered waves and slices (`[docs/as-built/architecture/living-notes-review.md:14-22]()`). Each slice maintains frontmatter metadata, dependency graphs, and proof contracts (`[docs/as-built/architecture/living-notes-review.md:33-38]()`). Review gathers artifacts, judgment states, and approval audits (`[docs/as-built/architecture/living-notes-review.md:106-115]()`).

### Diagram: Scope Review Composition Pipeline
```mermaid
graph TD
  ReviewGatherer["ReviewGatherer [packages/daemon/src/domain/review/gather.ts]"] --> composeSliceReview["composeSliceReview [packages/daemon/src/domain/review/compose.ts]"]
  composeSliceReview --> readProofArtifacts["readProofArtifacts [packages/daemon/src/domain/review/proof-io.ts]"]
  composeSliceReview --> Judgments["Proof Judgments [packages/daemon/src/domain/proof/judgments.ts]"]
  composeSliceReview --> gatherApproval["gatherApproval [packages/daemon/src/domain/review/gather.ts]"]
```
*Sources: `[docs/as-built/architecture/living-notes-review.md:24-44]()`, `[docs/as-built/architecture/living-notes-review.md:106-115]()`*

For scope auditing, slice indexer details, and review composition, see [Scopes, Slices and Missions](#6.2).

---

## Workspace Primitive and Doctor

Workspaces anchor OpenRig projects to a local file system layout, integrating `project.yaml`, mission manifests, and slice trees (`[docs/as-built/architecture/workspace-primitive.md:19-27]()`). The workspace subsystem supports typed workspace declarations (`WorkspaceSpec`), persistence via migration `038`, and resolver logic (`[docs/as-built/architecture/workspace-primitive.md:58-106]()`). Filesystem path safety and atomic writing are handled via `resolveAllowedPath` and `FileWriteService` (`[docs/as-built/architecture/content-surfaces.md:51-78]()`).

For workspace scaffolding, file schemas, configuration routes, and doctor diagnostics, see [Workspace Primitive and Doctor](#6.3).

---
Sources: `[docs/as-built/architecture/workflow-runtime.md:1-40]()`, `[docs/as-built/architecture/living-notes-review.md:1-35]()`, `[docs/as-built/architecture/workspace-primitive.md:1-50]()`, `[docs/as-built/architecture/content-surfaces.md:1-78]()`

---

