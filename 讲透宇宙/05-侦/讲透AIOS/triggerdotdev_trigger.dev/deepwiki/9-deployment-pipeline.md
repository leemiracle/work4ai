<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 9 Deployment Pipeline · fetched 2026-11-16 -->

# Deployment Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/routes/api.v1.deployments.$deploymentId.build-env-vars.ts](apps/webapp/app/routes/api.v1.deployments.$deploymentId.build-env-vars.ts)
- [apps/webapp/app/routes/api.v1.deployments.$deploymentId.ts](apps/webapp/app/routes/api.v1.deployments.$deploymentId.ts)
- [apps/webapp/app/routes/api.v1.deployments.ts](apps/webapp/app/routes/api.v1.deployments.ts)
- [apps/webapp/app/utils/cron.ts](apps/webapp/app/utils/cron.ts)
- [apps/webapp/app/v3/deployBaseImages.server.ts](apps/webapp/app/v3/deployBaseImages.server.ts)
- [apps/webapp/app/v3/deploymentTelemetry.ts](apps/webapp/app/v3/deploymentTelemetry.ts)
- [apps/webapp/app/v3/services/createDeploymentBackgroundWorkerV4.server.ts](apps/webapp/app/v3/services/createDeploymentBackgroundWorkerV4.server.ts)
- [apps/webapp/app/v3/services/deployment.server.ts](apps/webapp/app/v3/services/deployment.server.ts)
- [apps/webapp/app/v3/services/failDeployment.server.ts](apps/webapp/app/v3/services/failDeployment.server.ts)
- [apps/webapp/app/v3/services/finalizeDeployment.server.ts](apps/webapp/app/v3/services/finalizeDeployment.server.ts)
- [apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts](apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts)
- [apps/webapp/app/v3/services/initializeDeployment.server.ts](apps/webapp/app/v3/services/initializeDeployment.server.ts)
- [apps/webapp/app/v3/services/recordDeploymentFinished.server.ts](apps/webapp/app/v3/services/recordDeploymentFinished.server.ts)
- [apps/webapp/app/v3/services/sweepDeploymentBuildEnvVars.server.test.ts](apps/webapp/app/v3/services/sweepDeploymentBuildEnvVars.server.test.ts)
- [apps/webapp/app/v3/services/sweepDeploymentBuildEnvVars.server.ts](apps/webapp/app/v3/services/sweepDeploymentBuildEnvVars.server.ts)
- [apps/webapp/app/v3/services/timeoutDeployment.server.ts](apps/webapp/app/v3/services/timeoutDeployment.server.ts)
- [apps/webapp/test/deployBaseImages.test.ts](apps/webapp/test/deployBaseImages.test.ts)
- [packages/cli-v3/src/apiClient.ts](packages/cli-v3/src/apiClient.ts)
- [packages/cli-v3/src/commands/deploy.ts](packages/cli-v3/src/commands/deploy.ts)
- [packages/core/src/v3/schemas/api.ts](packages/core/src/v3/schemas/api.ts)

</details>



## Purpose and scope

This page maps the deployment path from a project’s source code to a deployment in an environment. It is a high-level guide to the CLI, deployment initialization, image building, and related configuration; implementation details are covered in the child pages. The CLI exposes deployment options for environment selection, build mode, environment-variable syncing, and promotion [packages/cli-v3/src/commands/deploy.ts:84-119]().
Sources: `packages/cli-v3/src/commands/deploy.ts`

## Deployment path at a glance

A deployment crosses the CLI, the web application’s initialization service, and an image builder. The CLI’s `deploy` command imports the build and image-building helpers, while `InitializeDeploymentService.call` resolves the runtime and handles initialization requests [packages/cli-v3/src/commands/deploy.ts:25-27](), [packages/cli-v3/src/commands/deploy.ts:51-54](), [apps/webapp/app/v3/services/initializeDeployment.server.ts:61-76]().

**Deployment flow: platform concepts and code entities**
```mermaid
flowchart LR
    Source["Project source"] --> CLI["deploy command"]
    CLI --> Init["InitializeDeploymentService.call"]
    Init --> Build["buildImage"]
    Build --> Local["localBuildImage"]
    Build --> Remote["remoteBuildImage"]
    Local --> Image["Deployment image"]
    Remote --> Registry["Container registry"]
    Image --> Environment["Target environment"]
    Registry --> Environment
```
Sources: [packages/cli-v3/src/commands/deploy.ts:25-27](), [packages/cli-v3/src/commands/deploy.ts:51-54](), [apps/webapp/app/v3/services/initializeDeployment.server.ts:61-76]()

The CLI accepts options such as `--env`, `--dry-run`, `--skip-promotion`, `--local-build`, and `--native-build`. It also supports `--external-id`, which can associate a deployment with an external identifier such as a commit SHA [packages/cli-v3/src/commands/deploy.ts:84-119](). The CLI command and API client use deployment request and response schemas defined in the core package, providing a typed boundary between the client and platform [packages/cli-v3/src/commands/deploy.ts:9-16](), [packages/cli-v3/src/apiClient.ts:1-18]().
Sources: `packages/cli-v3/src/commands/deploy.ts`, `packages/cli-v3/src/apiClient.ts`

**Deployment concepts mapped to code entities**
```mermaid
flowchart TD
    Environment["Deployment environment"] --> Options["DeployCommandOptions"]
    Options --> Request["InitializeDeploymentRequestBody"]
    Request --> Service["InitializeDeploymentService.call"]
    Service --> Result["InitializeDeploymentResult"]
    Result --> BuildOptions["BuildImageOptions"]
    BuildOptions --> Builder["buildImage"]
```
Sources: [packages/cli-v3/src/commands/deploy.ts:84-124](), [packages/cli-v3/src/commands/deploy.ts:9-16](), [apps/webapp/app/v3/services/initializeDeployment.server.ts:46-66]()

## 9.1 Deployment Overview

Deployments can target production, staging, or preview environments. The CLI also supports external deployment identifiers and promotion controls. These mechanisms connect a build to a target environment and can help coordinate task deployments with application releases [packages/cli-v3/src/commands/deploy.ts:84-99](). The `InitializeDeploymentService` handles the initial request, checking for existing deployments with the same `externalId` and managing superseded deployments [apps/webapp/app/v3/services/initializeDeployment.server.ts:78-81]().

For details, see [Deployment Overview](#9.1).
Sources: `packages/cli-v3/src/commands/deploy.ts`, `apps/webapp/app/v3/services/initializeDeployment.server.ts`

## 9.2 Local Development Workflow

Local development is a separate workflow from production deployment. The CLI’s deployment command is the entry point for creating a deployment; local development and its file-watching and reload behavior are documented separately. For details, see [Local Development Workflow](#9.2).
Sources: `packages/cli-v3/src/commands/deploy.ts`

## 9.3 Docker Build Pipeline

The CLI includes a build pipeline and an image-building step. `buildWorker` and `writeContainerfile` are key functions for preparing the worker for deployment [packages/cli-v3/src/commands/deploy.ts:25](). The `buildImage` function then handles the actual image creation, branching between local and remote builds [packages/cli-v3/src/commands/deploy.ts:53](). The remote path builds a `Containerfile` for the requested platform before pushing the image. The child page covers bundling, build extensions, and base-image details.

For details, see [Docker Build Pipeline](#9.3).
Sources: `packages/cli-v3/src/commands/deploy.ts`

## 9.4 Deployment Process

`InitializeDeploymentService.call` validates and resolves the requested build runtime, then returns either a newly created deployment result or an existing deployment result [apps/webapp/app/v3/services/initializeDeployment.server.ts:61-76](). The CLI and web application exchange deployment data through shared request and response types [packages/cli-v3/src/commands/deploy.ts:9-16](). After initialization, `CreateDeploymentBackgroundWorkerServiceV4` creates the background worker, and `FinalizeDeploymentV2Service` handles the final steps, including pushing the image to the registry and promoting the deployment [apps/webapp/app/v3/services/createDeploymentBackgroundWorkerV4.server.ts:43-47](), [apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts:21-27](). The `DeploymentService` manages the progression of deployment statuses and event logging [apps/webapp/app/v3/services/deployment.server.ts:78-87]().

For details about deployment states, finalization, presenters, and UI, see [Deployment Process](#9.4).
Sources: `apps/webapp/app/v3/services/initializeDeployment.server.ts`, `packages/cli-v3/src/commands/deploy.ts`, `apps/webapp/app/v3/services/createDeploymentBackgroundWorkerV4.server.ts`, `apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts`, `apps/webapp/app/v3/services/deployment.server.ts`

## 9.5 Environment Variables and Configuration

Deployment options include an environment-file path and a switch to skip environment-variable syncing [packages/cli-v3/src/commands/deploy.ts:155-161](). The CLI also has utilities for loading environment values and resolving the deployment environment [packages/cli-v3/src/commands/deploy.ts:51-61](), [packages/cli-v3/src/commands/deploy.ts:84-99](). The `buildEnvVarsEnvelope` function is responsible for securely handling environment variables during deployment initialization [apps/webapp/app/v3/services/initializeDeployment.server.ts:23]().

For details about variable import, secrets, and sync extensions, see [Environment Variables and Configuration](#9.5).
Sources: `packages/cli-v3/src/commands/deploy.ts`, `apps/webapp/app/v3/services/initializeDeployment.server.ts`

## 9.6 Container Registry Configuration

Image building accepts registry-related settings, including whether to authenticate and whether to use registry caching. The remote image-build path configures the build output to push the image. `getRegistryConfig` is used to retrieve the appropriate registry configuration, and `isEcrRegistry` helps determine the registry type for authentication [apps/webapp/app/v3/services/initializeDeployment.server.ts:20](), [apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts:15](). Registry providers, authentication, and tagging are covered in the child page.

For details, see [Container Registry Configuration](#9.6).
Sources: `packages/cli-v3/src/commands/deploy.ts`, `apps/webapp/app/v3/services/initializeDeployment.server.ts`, `apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts`

## 9.7 Native Build Server

The deployment CLI exposes native-build and Depot-build options [packages/cli-v3/src/commands/deploy.ts:101-110](). `buildImage` uses external build identifiers and credentials to select its remote build path; the remote builder uses Depot-related tooling. `createRemoteImageBuild` is used to initiate remote builds, and `remoteBuildsEnabled` checks if this feature is active [apps/webapp/app/v3/services/initializeDeployment.server.ts:14](), [apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts:14](). The child page covers the native build server’s integration and optimization details.

For details, see [Native Build Server](#9.7).
Sources: `packages/cli-v3/src/commands/deploy.ts`, `apps/webapp/app/v3/services/initializeDeployment.server.ts`, `apps/webapp/app/v3/services/finalizeDeploymentV2.server.ts`

---

