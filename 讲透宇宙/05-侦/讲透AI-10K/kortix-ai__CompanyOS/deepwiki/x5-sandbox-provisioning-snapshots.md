<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · extra page Sandbox Provisioning & Snapshots · fetched 2026-11-19 -->

# Sandbox Provisioning & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-10-13T124701Z-claim-every-provider-mutating-repair-with-a-row-cas-never-a.md](.agents/skills/learnings/entries/2026-10-13T124701Z-claim-every-provider-mutating-repair-with-a-row-cas-never-a.md)
- [.agents/skills/learnings/entries/2026-10-14T212226Z-report-repairing-only-when-a-repair-will-run-and-request-a-d.md](.agents/skills/learnings/entries/2026-10-14T212226Z-report-repairing-only-when-a-repair-will-run-and-request-a-d.md)
- [.agents/skills/learnings/entries/2026-10-16T091934Z-trust-a-per-replica-memo-of-a-box-s-env-only-while-the-durab.md](.agents/skills/learnings/entries/2026-10-16T091934Z-trust-a-per-replica-memo-of-a-box-s-env-only-while-the-durab.md)
- [.agents/skills/learnings/entries/2026-11-03T224500Z-every-file-an-image-fingerprint-hashes-must-be-in-the-api-runtime-image.md](.agents/skills/learnings/entries/2026-11-03T224500Z-every-file-an-image-fingerprint-hashes-must-be-in-the-api-runtime-image.md)
- [.trivyignore](.trivyignore)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/scripts/legacy-runtime-sweep.ts](apps/api/scripts/legacy-runtime-sweep.ts)
- [apps/api/src/__tests__/helpers/env-sync-durable-fake.ts](apps/api/src/__tests__/helpers/env-sync-durable-fake.ts)
- [apps/api/src/__tests__/integration-legacy-bootstrap-claim.test.ts](apps/api/src/__tests__/integration-legacy-bootstrap-claim.test.ts)
- [apps/api/src/__tests__/integration-session-drive-conflicts.test.ts](apps/api/src/__tests__/integration-session-drive-conflicts.test.ts)
- [apps/api/src/__tests__/unit-api-dockerfile-runtime-artifacts.test.ts](apps/api/src/__tests__/unit-api-dockerfile-runtime-artifacts.test.ts)
- [apps/api/src/__tests__/unit-daytona-snapshot-context.test.ts](apps/api/src/__tests__/unit-daytona-snapshot-context.test.ts)
- [apps/api/src/__tests__/unit-dockerfile-layer.test.ts](apps/api/src/__tests__/unit-dockerfile-layer.test.ts)
- [apps/api/src/__tests__/unit-permissions-policy.test.ts](apps/api/src/__tests__/unit-permissions-policy.test.ts)
- [apps/api/src/__tests__/unit-platinum-snapshot-size.test.ts](apps/api/src/__tests__/unit-platinum-snapshot-size.test.ts)
- [apps/api/src/__tests__/unit-public-edge-rate-limit.test.ts](apps/api/src/__tests__/unit-public-edge-rate-limit.test.ts)
- [apps/api/src/__tests__/unit-runtime-versions.test.ts](apps/api/src/__tests__/unit-runtime-versions.test.ts)
- [apps/api/src/__tests__/unit-snapshot-hash-fingerprint.test.ts](apps/api/src/__tests__/unit-snapshot-hash-fingerprint.test.ts)
- [apps/api/src/middleware/public-edge-rate-limit.ts](apps/api/src/middleware/public-edge-rate-limit.ts)
- [apps/api/src/platform/providers/platinum-start-restore.test.ts](apps/api/src/platform/providers/platinum-start-restore.test.ts)
- [apps/api/src/projects/lib/agent-config-push.test.ts](apps/api/src/projects/lib/agent-config-push.test.ts)
- [apps/api/src/projects/lib/env-sync-coalescer.test.ts](apps/api/src/projects/lib/env-sync-coalescer.test.ts)
- [apps/api/src/projects/lib/env-sync-coalescer.ts](apps/api/src/projects/lib/env-sync-coalescer.ts)
- [apps/api/src/projects/lib/env-sync-durable-state.test.ts](apps/api/src/projects/lib/env-sync-durable-state.test.ts)
- [apps/api/src/projects/lib/env-sync-durable-state.ts](apps/api/src/projects/lib/env-sync-durable-state.ts)
- [apps/api/src/projects/lib/env-sync-skip-decision.ts](apps/api/src/projects/lib/env-sync-skip-decision.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.test.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.test.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap-wiring.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap.sh](apps/api/src/projects/lib/legacy-runtime-bootstrap.sh)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap.test.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap.test.ts)
- [apps/api/src/projects/lib/legacy-runtime-bootstrap.ts](apps/api/src/projects/lib/legacy-runtime-bootstrap.ts)
- [apps/api/src/projects/lib/legacy-runtime-dead-daemon.test.ts](apps/api/src/projects/lib/legacy-runtime-dead-daemon.test.ts)
- [apps/api/src/projects/lib/legacy-runtime-repair-credential.test.ts](apps/api/src/projects/lib/legacy-runtime-repair-credential.test.ts)
- [apps/api/src/projects/lib/sandbox-env-push.ts](apps/api/src/projects/lib/sandbox-env-push.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.backoff.test.ts](apps/api/src/projects/lib/sandbox-env-sync.backoff.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.boundary.test.ts](apps/api/src/projects/lib/sandbox-env-sync.boundary.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.durable-skip.test.ts](apps/api/src/projects/lib/sandbox-env-sync.durable-skip.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.prefetch.test.ts](apps/api/src/projects/lib/sandbox-env-sync.prefetch.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.prompt.test.ts](apps/api/src/projects/lib/sandbox-env-sync.prompt.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.refresh-models.test.ts](apps/api/src/projects/lib/sandbox-env-sync.refresh-models.test.ts)
- [apps/api/src/projects/lib/sandbox-env-sync.ts](apps/api/src/projects/lib/sandbox-env-sync.ts)
- [apps/api/src/projects/lib/trigger-model-override.test.ts](apps/api/src/projects/lib/trigger-model-override.test.ts)
- [apps/api/src/projects/routes/session-drives.ts](apps/api/src/projects/routes/session-drives.ts)
- [apps/api/src/projects/session-lifecycle/__tests__/deliver-env-prefetch.test.ts](apps/api/src/projects/session-lifecycle/__tests__/deliver-env-prefetch.test.ts)
- [apps/api/src/projects/session-lifecycle/runtime-wake-fence.test.ts](apps/api/src/projects/session-lifecycle/runtime-wake-fence.test.ts)
- [apps/api/src/projects/session-lifecycle/runtime-wake-fence.ts](apps/api/src/projects/session-lifecycle/runtime-wake-fence.ts)
- [apps/api/src/runtime-assets/__tests__/agent-route.test.ts](apps/api/src/runtime-assets/__tests__/agent-route.test.ts)
- [apps/api/src/runtime-assets/__tests__/manifest.test.ts](apps/api/src/runtime-assets/__tests__/manifest.test.ts)
- [apps/api/src/runtime-assets/index.ts](apps/api/src/runtime-assets/index.ts)
- [apps/api/src/runtime-assets/manifest.ts](apps/api/src/runtime-assets/manifest.ts)
- [apps/api/src/snapshots/build-context.ts](apps/api/src/snapshots/build-context.ts)
- [apps/api/src/snapshots/builder.ts](apps/api/src/snapshots/builder.ts)
- [apps/api/src/snapshots/daemon-build-fingerprint.test.ts](apps/api/src/snapshots/daemon-build-fingerprint.test.ts)
- [apps/api/src/snapshots/dockerfile-layer.ts](apps/api/src/snapshots/dockerfile-layer.ts)
- [apps/api/src/snapshots/meta-image-build-dedupe.test.ts](apps/api/src/snapshots/meta-image-build-dedupe.test.ts)
- [apps/api/src/snapshots/providers/daytona-snapshot-state-auth.test.ts](apps/api/src/snapshots/providers/daytona-snapshot-state-auth.test.ts)
- [apps/api/src/snapshots/providers/daytona.ts](apps/api/src/snapshots/providers/daytona.ts)
- [apps/api/src/snapshots/providers/index.ts](apps/api/src/snapshots/providers/index.ts)
- [apps/api/src/snapshots/providers/platinum.ts](apps/api/src/snapshots/providers/platinum.ts)
- [apps/api/src/snapshots/runtime-images.ts](apps/api/src/snapshots/runtime-images.ts)
- [apps/api/src/snapshots/template-runtime-fingerprint.ts](apps/api/src/snapshots/template-runtime-fingerprint.ts)
- [apps/api/src/snapshots/templates-fingerprint.test.ts](apps/api/src/snapshots/templates-fingerprint.test.ts)
- [apps/api/src/snapshots/templates.ts](apps/api/src/snapshots/templates.ts)
- [apps/kortix-app-runtime/build.sh](apps/kortix-app-runtime/build.sh)
- [apps/kortix-app-runtime/build_test.go](apps/kortix-app-runtime/build_test.go)
- [apps/kortix-app-runtime/caddy/go.mod](apps/kortix-app-runtime/caddy/go.mod)
- [apps/kortix-app-runtime/caddy/go.sum](apps/kortix-app-runtime/caddy/go.sum)
- [apps/kortix-sandbox-agent-server/src/__tests__/compiled-agent-config-env.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/compiled-agent-config-env.test.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/runtime-truth.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/runtime-truth.test.ts)
- [apps/kortix-sandbox-agent-server/src/services/runtime-assets/runtime-truth.ts](apps/kortix-sandbox-agent-server/src/services/runtime-assets/runtime-truth.ts)
- [apps/sandbox/Dockerfile](apps/sandbox/Dockerfile)
- [apps/sandbox/MACHINE.md](apps/sandbox/MACHINE.md)
- [apps/sandbox/entrypoint.sh](apps/sandbox/entrypoint.sh)
- [apps/web/src/config/permissions-policy.test.ts](apps/web/src/config/permissions-policy.test.ts)
- [packages/shared/src/runtime-versions.json](packages/shared/src/runtime-versions.json)
- [packages/shared/src/runtime-versions.ts](packages/shared/src/runtime-versions.ts)
- [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap](packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap)
- [packages/shared/src/sandbox/__tests__/defaults.test.ts](packages/shared/src/sandbox/__tests__/defaults.test.ts)
- [packages/shared/src/sandbox/__tests__/drive-owner.test.ts](packages/shared/src/sandbox/__tests__/drive-owner.test.ts)
- [packages/shared/src/sandbox/__tests__/layer-render.test.ts](packages/shared/src/sandbox/__tests__/layer-render.test.ts)
- [packages/shared/src/sandbox/__tests__/layer-split.test.ts](packages/shared/src/sandbox/__tests__/layer-split.test.ts)
- [packages/shared/src/sandbox/__tests__/my-kortix-dockerfile.test.ts](packages/shared/src/sandbox/__tests__/my-kortix-dockerfile.test.ts)
- [packages/shared/src/sandbox/dockerfile-layer.ts](packages/shared/src/sandbox/dockerfile-layer.ts)
- [packages/ui/src/files/drives/session-drives-chip.tsx](packages/ui/src/files/drives/session-drives-chip.tsx)

</details>



## Purpose and scope

This page describes how sandbox templates are resolved, how a user Dockerfile is combined with the Kortix runtime layer, and how provider-neutral build context is used to produce sandbox images. It covers the visible implementation for Platinum and the shared staging contract; it does not detail session-start orchestration beyond the builder’s documented responsibilities. [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

Sources: [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

## Overview

A sandbox template is the durable description of the image a session can boot from. The template service combines platform-shared templates with project-specific templates, can synchronize `kortix.yaml` declarations into the database, and returns resolved template data for callers such as the snapshot builder. [apps/api/src/snapshots/templates.ts:1-12](); [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:92-99]()

The builder’s documented flow is to resolve a `(project, slug)` pair into a `ResolvedTemplate`, compute a content-addressed snapshot name, then ask the provider whether the image is active; if it is not, the builder builds inline. The provider is authoritative for image existence: the database row is a cache and audit log, not the decision-maker for whether an image exists. Build attempts are recorded in `project_snapshot_builds`. [apps/api/src/snapshots/builder.ts:1-14]()

Sources: [apps/api/src/snapshots/templates.ts:1-12](); [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:92-99](); [apps/api/src/snapshots/builder.ts:1-14]()

### Natural-language concepts mapped to code entities

| Concept | Code entity | Role |
|---|---|---|
| “Sandbox template” | `ResolvedTemplate` | Resolved template view consumed by boot and UI paths; includes source, image/Dockerfile inputs, resource sizing, provider state, and build metadata. [apps/api/src/snapshots/templates.ts:49-90]() |
| “Template catalog for a project” | `listTemplatesForProject` | Loads shared and project-specific template rows, with TOML synchronization and in-memory caching. [apps/api/src/snapshots/templates.ts:126-163]() |
| “Image build coordinator” | `builder.ts` orchestration | Resolves a template, derives snapshot identity, checks provider state, and initiates a build if needed. [apps/api/src/snapshots/builder.ts:1-14]() |
| “Provider-neutral build input” | `stageRuntimeBuildContext` / `StagedContext` | Shared build-context staging is explicitly used by the provider adapters; the staged result carries a context directory and Dockerfile paths. [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:81-88]() |
| “Platinum snapshot” | Platinum template | Platinum templates are the snapshots; builds are submitted through `POST /v1/templates/from-build`. [apps/api/src/snapshots/providers/platinum.ts:1-11]() |
| “Daytona snapshot build” | `Image.fromDockerfile(ctx)` | The shared build-context module documents Daytona’s build submission path. [apps/api/src/snapshots/build-context.ts:4-9]() |

Sources: [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:126-163](); [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:81-88](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

### Provisioning flow: names in code and system responsibilities

**Diagram: template resolution to provider build**

```mermaid
flowchart LR
  Project["GitBackedProject"] --> List["listTemplatesForProject"]
  List --> Manifest["syncManifestTemplatesForProject"]
  List --> Resolved["ResolvedTemplate"]
  Resolved --> Builder["builder.ts"]
  Builder --> Identity["computeTemplateIdentity"]
  Identity --> Provider["SandboxProviderAdapter"]
  Provider --> Platinum["Platinum: POST /v1/templates/from-build"]
  Provider --> Daytona["Daytona: Image.fromDockerfile(ctx)"]
  Builder --> BuildLog["project_snapshot_builds"]
```

Sources: [apps/api/src/snapshots/templates.ts:92-99](); [apps/api/src/snapshots/templates.ts:126-163](); [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/providers/platinum.ts:1-11](); [apps/api/src/snapshots/build-context.ts:4-9]()

## Template resolution and identity inputs

### Template sources and precedence

`ResolvedTemplate.source` distinguishes `platform`, `toml`, and `ui` origins. A template can carry an image reference, a Dockerfile path or inline Dockerfile text, an entrypoint, resource sizing, and the `containerRuntime` setting. It also exposes provider/build state including `providerSnapshotName`, `contentHash`, `builtFromCommit`, `swapKey`, and per-provider `lastReady` records. [apps/api/src/snapshots/templates.ts:49-90]()

`listTemplatesForProject` is the project-facing catalog operation. It synchronizes TOML declarations into the database when required, then selects project rows and shared rows. If no rows exist, it synthesizes a platform default. If a project-specific row and a shared row use the same slug, the project row shadows the shared row. [apps/api/src/snapshots/templates.ts:126-163]()

The implementation uses two caches with different purposes: the resolved template list is cached for five seconds, while TOML synchronization is throttled per project for sixty seconds. `invalidateTemplateCache` removes the resolved-list cache entry for a project; callers can request `forceTomlSync` to bypass the normal synchronization timing. [apps/api/src/snapshots/templates.ts:101-124](); [apps/api/src/snapshots/templates.ts:126-141]()

Sources: [apps/api/src/snapshots/templates.ts:49-90](); [apps/api/src/snapshots/templates.ts:101-124](); [apps/api/src/snapshots/templates.ts:126-163]()

### Build identity, provider state, and readiness

The builder documents a content-addressed naming step after template resolution, using `computeTemplateIdentity`. It also documents the rule that provider state is checked on the boot path rather than trusting a database row as proof that an image still exists. [apps/api/src/snapshots/builder.ts:1-14]()

`findServableLastReadyImage` is an optimization for selecting a still-active prior image. It reads ready-image history for the project, slug, provider, and shared-template status; combines history with the template’s provider-specific `lastReady` record; derives candidate names; then asks the provider for an active candidate. Lookup failures return `null`, allowing the ordinary build path to proceed instead of failing boot. [apps/api/src/snapshots/builder.ts:97-149]()

`SESSION_IMAGE_BUDGET_MS` is declared as 8,000 milliseconds. Its comment describes the budget as the time a session start waits for an image choice before booting the image its project booted last. [apps/api/src/snapshots/builder.ts:152-156]()

Sources: [apps/api/src/snapshots/builder.ts:1-14](); [apps/api/src/snapshots/builder.ts:97-149](); [apps/api/src/snapshots/builder.ts:152-156]()

## Layered Dockerfile

### User base plus Kortix runtime

The layer renderer lives in `packages/shared/src/sandbox/dockerfile-layer.ts`; the API’s `apps/api/src/snapshots/dockerfile-layer.ts` is a re-export shim. [packages/shared/src/sandbox/dockerfile-layer.ts:1-23](); [apps/api/src/snapshots/dockerfile-layer.ts:1-7]()

`buildLayeredDockerfile` takes literal user Dockerfile text plus Kortix artifact-layer options. The documented composition is the user’s Dockerfile followed by the Kortix runtime layer: defaults setup, workstation tooling, then defaults tail. The platform default Dockerfile is Ubuntu-based with `/workspace` as its working directory. [packages/shared/src/sandbox/dockerfile-layer.ts:1-23](); [packages/shared/src/sandbox/dockerfile-layer.ts:58-75](); [packages/shared/src/sandbox/dockerfile-layer.ts:99-104]()

The workstation layer adds project-agent tools after the Kortix defaults setup. The visible implementation includes document and build tooling, the session desktop install command, and optional container-runtime support. When `containerRuntime` is enabled, it adds `kmod`, ensures a `docker` group, adds the `kortix` user to that group, and sets `KORTIX_CONTAINER_RUNTIME=1`. The workstation layer returns to `USER kortix` before the subsequent runtime setup. [packages/shared/src/sandbox/dockerfile-layer.ts:106-146]()

The golden rendered layer illustrates that the user’s `FROM` and `WORKDIR` precede the auto-injected Kortix runtime section. It also shows the standard account and workspace setup, runtime toolchain installation, and the transition into workstation packages. [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-34](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:81-90]()

Sources: [packages/shared/src/sandbox/dockerfile-layer.ts:1-23](); [packages/shared/src/sandbox/dockerfile-layer.ts:58-75](); [packages/shared/src/sandbox/dockerfile-layer.ts:99-146](); [apps/api/src/snapshots/dockerfile-layer.ts:1-7](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-34](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:81-90]()

### Runtime toolchain and baked artifacts

The renderer’s toolchain setup uses pinned runtime versions and verifies downloaded artifacts with SHA-256 checks. The layer-render tests assert that the rendered text includes architecture-specific checksums and rejects remote shell-installer patterns. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-113]()

The golden layer shows a managed `kortix` user, a managed Python runtime installed through `uv`, and pinned Node/pnpm/npm/Bun versions. The renderer’s workstation implementation is documented as supporting project skills with document/build tools, the session desktop, a Python package floor, Chromium with `agent-browser`, and `anydoc`. [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:25-79](); [packages/shared/src/sandbox/dockerfile-layer.ts:106-111]()

The API’s unit tests assert that the rendered layer stages and installs `kortix-agent`, the `kortix` CLI, `MACHINE.md`, the Slack CLI assets, and the `kortix-entrypoint`. These tests also assert that the entrypoint is wired as the image entrypoint and that the user Dockerfile text remains at the beginning of the rendered image definition. [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

Sources: [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-113](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:25-79](); [packages/shared/src/sandbox/dockerfile-layer.ts:106-111](); [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

### Workspace separation and image reuse

The project workspace is intentionally not baked into the layered image. The layer module documents that agents clone the workspace on demand, so project source changes do not invalidate the image identity and projects can share the platform default image. [packages/shared/src/sandbox/dockerfile-layer.ts:16-23]()

The golden test includes both a shared platform default and a custom template that seeds `/workspace`. This makes the distinction testable: a custom Dockerfile may define image-time seed content, while ordinary project source remains outside the image build. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:54-78](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-11]()

Sources: [packages/shared/src/sandbox/dockerfile-layer.ts:16-23](); [packages/shared/src/sandbox/__tests__/layer-render.test.ts:54-78](); [packages/shared/src/sandbox/__tests__/__snapshots__/layer-render.test.ts.snap:3-11]()

## Build context and provider adapters

### Shared staging contract

`build-context.ts` defines shared snapshot build-context staging. Its module documentation states that Daytona and Platinum build the same image from the user Dockerfile plus the Kortix runtime layer, and that staging the context in one place is intended to make the produced image byte-identical across providers. The documented provider submission paths are Daytona’s `Image.fromDockerfile(ctx)` and Platinum’s `POST /v1/templates/from-build`. [apps/api/src/snapshots/build-context.ts:1-13]()

A `StagedContext` identifies the temporary context directory, the composed Dockerfile path, and its Dockerfile basename. The module also defines default CPU, memory, and disk values from positive integer environment settings, with defaults of 2 CPU, 4 GB memory, and 20 GB disk. [apps/api/src/snapshots/build-context.ts:68-88]()

The visible `stageAppBuildContext` function is a separate build-context path for Kortix Apps. It validates the app runtime binaries, copies optional source files, reserves `.kortix-app-runtime`, stages `kortix-appd`, Caddy, and a JSON runtime specification, then composes a Dockerfile that copies those artifacts and sets `KORTIX_APP_SPEC_PATH`. This App-specific path should not be conflated with the sandbox snapshot context described in the module documentation. [apps/api/src/snapshots/build-context.ts:102-157]()

Sources: [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:68-88](); [apps/api/src/snapshots/build-context.ts:102-157]()

### Platinum and Daytona

Platinum implements `SandboxProviderAdapter`. Its template resources are the snapshots, and the adapter submits a tar-gzipped staged build context to `POST /v1/templates/from-build`. The module states that the Platinum host runs `podman build` and bakes its microVM init/agent. [apps/api/src/snapshots/providers/platinum.ts:1-11]()

The visible Platinum size configuration defines a provider build ceiling of 20,480 MB and a minimum configurable ceiling of 1,024 MB. `platinumBuildSizeMb` reads `PLATINUM_BUILD_SIZE_MB` lazily on each call, falls back to the provider maximum for invalid or non-positive values, and clamps valid values to the configured minimum and maximum. [apps/api/src/snapshots/providers/platinum.ts:41-80]()

Platinum size-cap failures are represented by `PlatinumSizeCapBuildError` and the `PLATINUM_SIZE_CAP_EXCEEDED` token. The adapter’s comments classify an oversized registration or a build that exhausts the configured build filesystem as deterministic failures rather than transient errors. [apps/api/src/snapshots/providers/platinum.ts:83-129]()

Daytona’s build submission is identified in the shared staging contract as `Image.fromDockerfile(ctx)`. The provided source excerpt does not expose the Daytona adapter’s implementation details, so this page limits the Daytona description to that documented integration point. [apps/api/src/snapshots/build-context.ts:4-13]()

Sources: [apps/api/src/snapshots/providers/platinum.ts:1-11](); [apps/api/src/snapshots/providers/platinum.ts:41-80](); [apps/api/src/snapshots/providers/platinum.ts:83-129](); [apps/api/src/snapshots/build-context.ts:4-13]()

### Build context to provider image

**Diagram: shared staged inputs and provider submission**

```mermaid
flowchart TD
  UserDockerfile["userDockerfile"] --> Layer["buildLayeredDockerfile"]
  RuntimeArtifacts["kortix-agent / kortix CLI / entrypoint / runtime assets"] --> Layer
  Layer --> Context["stageRuntimeBuildContext"]
  Context --> Staged["StagedContext"]
  Staged --> Daytona["Daytona: Image.fromDockerfile(ctx)"]
  Staged --> Tar["tarBuildContext"]
  Tar --> Platinum["Platinum: POST /v1/templates/from-build"]
  Platinum --> Host["Platinum host: podman build"]
```

Sources: [apps/api/src/snapshots/build-context.ts:1-13](); [apps/api/src/snapshots/build-context.ts:81-88](); [apps/api/src/snapshots/providers/platinum.ts:1-11]()

## Runtime artifact production and deployment image

The API Dockerfile contains build stages for runtime artifacts used when building snapshots. Its comments describe an API runtime stage that builds `kortix-appd` and Caddy, a sandbox-agent stage that compiles the in-sandbox daemon, and a CLI stage that compiles the `kortix` binary. [apps/api/Dockerfile:19-35](); [apps/api/Dockerfile:37-66](); [apps/api/Dockerfile:68-107]()

The API image’s sandbox-agent stage mirrors the standalone package layout for `apps/kortix-sandbox-agent-server`, copies the API contract and selected shared modules, then runs the agent build script. The CLI stage assembles a minimal workspace and compiles the CLI with a version and commit stamp. [apps/api/Dockerfile:43-66](); [apps/api/Dockerfile:81-107]()

The standalone `apps/sandbox/Dockerfile` documents a three-stage image build: compile the agent, compile the CLI, then copy the binaries into a runtime image. It also describes the base image’s intended contents, including Git and certificates, Python tooling, Node/pnpm, `kortix-agent`, and `kortix`. [apps/sandbox/Dockerfile:3-28](); [apps/sandbox/Dockerfile:30-93]()

Sources: [apps/api/Dockerfile:19-35](); [apps/api/Dockerfile:37-66](); [apps/api/Dockerfile:68-107](); [apps/sandbox/Dockerfile:3-28](); [apps/sandbox/Dockerfile:30-93]()

## Build and verification boundaries

The rendered Dockerfile is checked with a golden snapshot because the remote provider executes the rendered layer later; the tests describe this as a gap that ordinary unit substring checks do not fully cover. Updating the golden makes emitted Dockerfile changes reviewable and prompts consideration of the runtime-layer version. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:1-18]()

The layer-render suite also checks runtime artifact integrity, managed Python behavior, package pins, import mappings, and architecture-specific checksums. The API’s Dockerfile-layer tests check key rendered invariants such as preservation of the user Dockerfile and presence of the baked binaries and entrypoint. [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-170](); [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

Sources: [packages/shared/src/sandbox/__tests__/layer-render.test.ts:1-18](); [packages/shared/src/sandbox/__tests__/layer-render.test.ts:88-170](); [apps/api/src/__tests__/unit-dockerfile-layer.test.ts:102-125]()

---

