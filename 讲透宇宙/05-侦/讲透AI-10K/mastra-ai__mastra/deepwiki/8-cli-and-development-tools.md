<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 8 CLI and Development Tools · fetched 2026-11-19 -->

# CLI and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/deploy-default-new-project.md](.changeset/deploy-default-new-project.md)
- [client-sdks/client-js/src/resources/channels.ts](client-sdks/client-js/src/resources/channels.ts)
- [docs/src/content/en/reference/cli/mastra.mdx](docs/src/content/en/reference/cli/mastra.mdx)
- [packages/cli/src/commands/deploy/index.test.ts](packages/cli/src/commands/deploy/index.test.ts)
- [packages/cli/src/commands/deploy/index.ts](packages/cli/src/commands/deploy/index.ts)
- [packages/cli/src/commands/env/resolve-project.test.ts](packages/cli/src/commands/env/resolve-project.test.ts)
- [packages/cli/src/commands/env/resolve-project.ts](packages/cli/src/commands/env/resolve-project.ts)
- [packages/cli/src/commands/platform-api.d.ts](packages/cli/src/commands/platform-api.d.ts)
- [packages/cli/src/commands/server/deploy.test.ts](packages/cli/src/commands/server/deploy.test.ts)
- [packages/cli/src/commands/server/deploy.ts](packages/cli/src/commands/server/deploy.ts)
- [packages/cli/src/commands/server/env.test.ts](packages/cli/src/commands/server/env.test.ts)
- [packages/cli/src/commands/server/env.ts](packages/cli/src/commands/server/env.ts)
- [packages/cli/src/commands/server/platform-api.test.ts](packages/cli/src/commands/server/platform-api.test.ts)
- [packages/cli/src/commands/server/platform-api.ts](packages/cli/src/commands/server/platform-api.ts)
- [packages/cli/src/commands/studio/deploy.test.ts](packages/cli/src/commands/studio/deploy.test.ts)
- [packages/cli/src/commands/studio/deploy.ts](packages/cli/src/commands/studio/deploy.ts)
- [packages/cli/src/commands/studio/platform-api.test.ts](packages/cli/src/commands/studio/platform-api.test.ts)
- [packages/cli/src/commands/studio/platform-api.ts](packages/cli/src/commands/studio/platform-api.ts)
- [packages/cli/src/commands/studio/project-config.test.ts](packages/cli/src/commands/studio/project-config.test.ts)
- [packages/cli/src/commands/studio/project-config.ts](packages/cli/src/commands/studio/project-config.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/core/src/auth/ee/interfaces/permissions.generated.ts](packages/core/src/auth/ee/interfaces/permissions.generated.ts)
- [packages/playground/src/domains/agents/components/agent-channels/platform-icons.tsx](packages/playground/src/domains/agents/components/agent-channels/platform-icons.tsx)
- [packages/server/src/server/handlers/agent-builder-loading.test.ts](packages/server/src/server/handlers/agent-builder-loading.test.ts)
- [packages/server/src/server/handlers/channels.test.ts](packages/server/src/server/handlers/channels.test.ts)
- [packages/server/src/server/handlers/channels.ts](packages/server/src/server/handlers/channels.ts)
- [packages/server/src/server/schemas/__tests__/route-contracts.typetest.ts](packages/server/src/server/schemas/__tests__/route-contracts.typetest.ts)
- [packages/server/src/server/schemas/channels.ts](packages/server/src/server/schemas/channels.ts)
- [packages/server/src/server/schemas/index.ts](packages/server/src/server/schemas/index.ts)
- [packages/server/src/server/server-adapter/routes/channels.ts](packages/server/src/server/server-adapter/routes/channels.ts)

</details>



The Mastra CLI provides the complete development lifecycle for AI applications, from project scaffolding to production deployment. This document covers the command-line interface, development server, build pipeline, and platform deployers.

For information about the HTTP server and API endpoints exposed by Mastra, see [Server and API Layer](#9). For details about the bundler configuration and options, see [Build, Test, and CI/CD](#12).

---

## Overview

The Mastra CLI is implemented in `packages/cli/src/index.ts` and provides primary commands for project management, development, and deployment:

| Command | Purpose | Action Handler |
|---------|---------|---------|
| `create` | Scaffold new projects with templates or interactive prompts | `createProject` |
| `init` | Initialize Mastra in existing projects | `initProject` |
| `dev` | Start development server with hot reload | `startDevServer` |
| `build` | Bundle for production deployment | `buildProject` |
| `deploy` | Deploy to supported cloud platforms | `unifiedDeployAction` |
| `start` | Start a locally built Mastra application in production mode | `startProject` |
| `lint` | Run project linter and preflight bundle checks | `lintProject` |

Sources: [packages/cli/src/index.ts:10-19](), [packages/cli/src/index.ts:74-185](), [docs/src/content/en/reference/cli/mastra.mdx:10-13]()

---

## CLI Architecture and Command Structure

The CLI uses Commander.js for argument parsing [packages/cli/src/index.ts:61](). Each command is registered with flags and options, then dispatched to action handlers. 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CreateUI[""create command""]
        InitUI[""init command""]
        DevUI[""dev command""]
        BuildUI[""build command""]
        DeployUI[""deploy command""]
    end

    subgraph "CodeEntitySpace"
        Entry[""packages/cli/src/index.ts"<br/>Commander Program"]
        CreateAction[""createProject()"<br/>packages/cli/src/commands/actions/create-project.ts"]
        InitAction[""initProject()"<br/>packages/cli/src/commands/actions/init-project.ts"]
        DevAction[""startDevServer()"<br/>packages/cli/src/commands/actions/start-dev-server.ts"]
        BuildAction[""buildProject()"<br/>packages/cli/src/commands/actions/build-project.ts"]
        DeployAction[""unifiedDeployAction()"<br/>packages/cli/src/commands/deploy/index.ts"]
    end

    CreateUI --> Entry
    InitUI --> Entry
    DevUI --> Entry
    BuildUI --> Entry
    DeployUI --> Entry

    Entry --> CreateAction
    Entry --> InitAction
    Entry --> DevAction
    Entry --> BuildAction
    Entry --> DeployAction
```
*Figure: Bridging CLI command intents in natural language to their corresponding action handlers in the codebase.*

Sources: [packages/cli/src/index.ts:61-190](), [packages/cli/src/commands/deploy/index.ts:2-9]()

---

## Project Creation and Initialization

The `create` command scaffolds projects from templates or via interactive prompts [packages/cli/src/index.ts:78](), configuring environment variables for providers like OpenAI, Anthropic, and Google [packages/cli/src/commands/init/utils.ts:108-124](). The `init` command sets up the directory structure, exports the `Mastra` instance, and installs required packages [packages/cli/src/index.ts:80-105]().

For details, see [Project Creation and Initialization](#8.1).

Sources: [packages/cli/src/index.ts:78](), [packages/cli/src/index.ts:80-105](), [packages/cli/src/commands/init/utils.ts:108-124]()

---

## Development Server and Hot Reload

The `mastra dev` command starts a local development server with hot-reloading [packages/cli/src/index.ts:129-147](). It uses a `DevBundler` to watch for file changes and manage server processes via environment variables such as `MASTRA_DEV=true`. It also supports HTTPS options and Node.js inspector flags [docs/src/content/en/reference/cli/mastra.mdx:23-32]().

For details, see [Development Server and Hot Reload](#8.2).

Sources: [packages/cli/src/index.ts:129-147](), [docs/src/content/en/reference/cli/mastra.mdx:23-32]()

---

## Build System and Dependency Analysis

The `mastra build` command prepares applications for production deployment by bundling the Mastra instance, performing static analysis, and resolving external dependencies [docs/src/content/en/reference/cli/mastra.mdx:123-128]().

For details, see [Build System and Dependency Analysis](#8.3).

Sources: [docs/src/content/en/reference/cli/mastra.mdx:123-128]()

---

## Bundler Architecture and Plugin System

Mastra uses a Rollup-based bundler abstraction to compile TypeScript files into production-ready artifacts.

```mermaid
classDiagram
    class MastraBundler {
        <<abstract>>
        +bundle()
    }
    class Bundler {
        #platform: BundlerPlatform
        +prepare(outputDir)
        +writePackageJson()
        #createBundler(input, output)
    }
    class DevBundler {
        +watch(entry, output, tools)
    }
    class BuildBundler {
        +bundle(entry, output, options)
    }
    MastraBundler <|-- Bundler
    Bundler <|-- DevBundler
    Bundler <|-- BuildBundler
```
*Figure: Class hierarchy for the bundler system.*

The `Bundler` class coordinates output directory setup and Rollup configuration, integrating plugins for transpilation and path resolution.

For details, see [Bundler Architecture and Plugin System](#8.4).

Sources: [packages/cli/src/commands/build/build.ts:126-128]()

---

## Platform Deployers

Deployers manage platform-specific stubs and configuration files for target cloud runtimes, working directly with the bundler to satisfy platform constraints. The `mastra deploy` command provides a unified entry point for deploying Mastra projects [packages/cli/src/commands/deploy/index.ts:2-9]().

For details, see [Platform Deployers](#8.5).

Sources: [packages/cli/src/commands/deploy/index.ts:2-9]()

---

## CLI Command Reference

For a complete reference of all CLI commands, option flags, and usage examples, see [CLI Command Reference](#8.6).

Sources: [packages/cli/src/index.ts:61-190](), [docs/src/content/en/reference/cli/mastra.mdx:8-213]()

---

## Agent Tooling Integration (Skills and MCP)

The CLI integrates AI coding assistants with project capabilities by installing pre-built agent skills and configuring Model Context Protocol (MCP) servers in editors like Cursor or Windsurf [packages/cli/src/index.ts:96-98]().

For details, see [Agent Tooling Integration (Skills and MCP)](#8.7).

Sources: [packages/cli/src/index.ts:96-98]()

---

## Analytics and Telemetry

Mastra collects anonymous usage telemetry via PostHog to guide framework improvements, managed by the `PosthogAnalytics` class [packages/cli/src/index.ts:53-57](). Telemetry can be opted out of via environment configuration.

For details, see [Analytics and Telemetry](#8.8).

Sources: [packages/cli/src/index.ts:53-57]()

---

