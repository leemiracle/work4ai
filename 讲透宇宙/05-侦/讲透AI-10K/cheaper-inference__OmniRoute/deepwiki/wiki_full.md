# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/feature.md](.github/PULL_REQUEST_TEMPLATE/feature.md)
- [.github/labels.yml](.github/labels.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md](changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md)
- [changelog.d/maintenance/19066-drop-react18-json-view.md](changelog.d/maintenance/19066-drop-react18-json-view.md)
- [config/quality/dependency-allowlist.json](config/quality/dependency-allowlist.json)
- [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md)
- [docs/architecture/CODEBASE_DOCUMENTATION.md](docs/architecture/CODEBASE_DOCUMENTATION.md)
- [docs/architecture/MODIFICATION_SCENARIOS.md](docs/architecture/MODIFICATION_SCENARIOS.md)
- [docs/architecture/REPOSITORY_MAP.md](docs/architecture/REPOSITORY_MAP.md)
- [docs/architecture/meta.json](docs/architecture/meta.json)
- [docs/frameworks/OPEN_SSE_ARCHITECTURE.md](docs/frameworks/OPEN_SSE_ARCHITECTURE.md)
- [docs/openapi.yaml](docs/openapi.yaml)
- [docs/ops/BUILD_WARNINGS.md](docs/ops/BUILD_WARNINGS.md)
- [docs/ops/HARD_RULES_DETAIL.md](docs/ops/HARD_RULES_DETAIL.md)
- [docs/ops/RELEASE_CHECKLIST.md](docs/ops/RELEASE_CHECKLIST.md)
- [docs/ops/RELEASE_STRATEGY.md](docs/ops/RELEASE_STRATEGY.md)
- [docs/ops/WORKTREE_ISOLATION.md](docs/ops/WORKTREE_ISOLATION.md)
- [docs/ops/meta.json](docs/ops/meta.json)
- [docs/security/ERROR_SANITIZATION.md](docs/security/ERROR_SANITIZATION.md)
- [electron/package-lock.json](electron/package-lock.json)
- [electron/package.json](electron/package.json)
- [llm.txt](llm.txt)
- [open-sse/package.json](open-sse/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/openapi.yaml](public/openapi.yaml)
- [scripts/build/publicOpenApi.mjs](scripts/build/publicOpenApi.mjs)
- [scripts/release/dry-run-lts-cut.mjs](scripts/release/dry-run-lts-cut.mjs)
- [scripts/release/sync-labels.mjs](scripts/release/sync-labels.mjs)
- [src/app/api/token-health/route.ts](src/app/api/token-health/route.ts)
- [tests/unit/build/file-size-baseline-shape.test.ts](tests/unit/build/file-size-baseline-shape.test.ts)
- [tests/unit/build/public-openapi-artifact-18331.test.ts](tests/unit/build/public-openapi-artifact-18331.test.ts)
- [tests/unit/dry-run-lts-cut.test.ts](tests/unit/dry-run-lts-cut.test.ts)
- [tests/unit/electron-lockfile-closure-18452.test.ts](tests/unit/electron-lockfile-closure-18452.test.ts)
- [tests/unit/electron-lockfile-peers-18781.test.ts](tests/unit/electron-lockfile-peers-18781.test.ts)
- [tests/unit/error-message-sanitization.test.ts](tests/unit/error-message-sanitization.test.ts)
- [tests/unit/sync-labels.test.ts](tests/unit/sync-labels.test.ts)

</details>



## Purpose and scope

OmniRoute is a local-first AI API proxy and router. It exposes an OpenAI-compatible endpoint and routes requests to multiple AI providers, with features including load balancing, failover, and usage tracking [docs/openapi.yaml:5-8](). This page introduces the system, its main concepts, and the repository at a high level; detailed setup and directory guidance belongs in the child pages.

Sources: [docs/openapi.yaml:5-8]()

## What is OmniRoute?

OmniRoute provides a single interface between client applications and provider APIs, helping manage provider credentials, model access, and differing request formats. Its documented API includes OpenAI-compatible chat, Responses, embeddings, images, audio, and other endpoint families [docs/openapi.yaml:30-53](). The repository describes OmniRoute as supporting 393 providers; availability and capabilities depend on configured providers and their terms [README.md:64-76]().

Core concepts include providers and their connections, models in a shared catalog, combos for multi-target routing, and translators for working across API formats. Routing and resilience are implemented across the application and streaming-engine workspaces; this overview leaves their execution details to the routing and provider pages [AGENTS.md:34-42](). For install options, environment configuration, and first-run setup, see [Getting Started & Configuration](#1.1). For a directory-by-directory tour, see [Repository Map & Workspaces](#1.2).

Sources: [docs/openapi.yaml:30-53](), [README.md:64-76](), [AGENTS.md:34-42]()

### Core concepts mapped to code

This diagram connects user-facing terms to named code areas that help orient further exploration; it is not a complete request-flow diagram.

```mermaid
flowchart LR
    Client["Client application"] --> Endpoint["OpenAI-compatible API"]
    Endpoint --> Route["src/app/api/v1/"]
    Route --> Handler["open-sse/handlers/"]
    Handler --> Combo["Combo routing"]
    Combo --> Service["open-sse/services/"]
    Service --> Executor["open-sse/executors/"]
    Executor --> Provider["AI provider"]
    Handler --> Translator["open-sse/translator/"]
```

Sources: [AGENTS.md:34-39]()

### Repository areas mapped to system responsibilities

The repository separates the web application and API routes from the streaming engine, CLI entry points, shared workspaces, and desktop wrapper [docs/architecture/CODEBASE_DOCUMENTATION.md:52-71](). The root package declares `open-sse`, `packages/browser-pool`, and `packages/ui-kit` as npm workspaces [package.json:69-73]().

```mermaid
flowchart TB
    User["User or agent"] --> CLI["bin/omniroute.mjs"]
    User --> Dashboard["src/app/"]
    CLI --> App["OmniRoute application"]
    Dashboard --> App
    App --> Engine["open-sse/"]
    Engine --> Providers["Provider dispatch"]
    App --> Database["src/lib/db/"]
    App --> UI["packages/ui-kit"]
    Desktop["electron/"] --> App
    Workspace["packages/browser-pool"] --> App
```

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:52-71](), [package.json:6-8](), [package.json:69-73]()

## Monorepo Layout

OmniRoute uses a root package and npm workspaces to organize the application, streaming engine, and shared packages [package.json:69-73](). The repository map below is intentionally brief; see [Repository Map & Workspaces](#1.2) for the detailed directory tour.

| Area | High-level role |
|---|---|
| `src/` | Next.js application: App Router pages and APIs, libraries, domain logic, and server modules [docs/architecture/CODEBASE_DOCUMENTATION.md:76-96]() |
| `open-sse/` | Streaming engine workspace for provider dispatch, protocol translation, and SSE streaming [open-sse/package.json:1-6]() |
| `bin/` | CLI entry points, including the `omniroute` executable [package.json:6-8]() |
| `electron/` | Desktop application and packaging configuration [electron/package.json:1-5]() |
| `packages/` | Shared workspaces, including `packages/browser-pool` and `packages/ui-kit` [package.json:69-73]() |
| `@omniroute/` | Package namespace included in the root package’s published files [package.json:10-16]() |
| `tests/`, `scripts/`, `docs/` | Tests, build and development tooling, and project documentation [docs/architecture/CODEBASE_DOCUMENTATION.md:60-65]() |

Sources: [package.json:6-8](), [package.json:10-16](), [package.json:69-73](), [open-sse/package.json:1-6](), [electron/package.json:1-5](), [docs/architecture/CODEBASE_DOCUMENTATION.md:52-71](), [docs/architecture/CODEBASE_DOCUMENTATION.md:76-96]()

## Getting Started & Configuration

OmniRoute provides a CLI entry point through the npm package, and the repository also defines Docker and Electron-related run and packaging workflows [package.json:6-8](), [package.json:138-143](). Configuration includes environment-variable support; the root package includes `.env.example` among its published files [package.json:10-26]().

For installation paths, environment variables, feature flags, and first-run setup, see [Getting Started & Configuration](#1.1).

Sources: [package.json:6-8](), [package.json:10-26](), [package.json:138-143]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [changelog.d/maintenance/18866-ccr-dedup-operator-guide.md](changelog.d/maintenance/18866-ccr-dedup-operator-guide.md)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/chatgpt-web-codex-browser/Dockerfile](docker/chatgpt-web-codex-browser/Dockerfile)
- [docker/chatgpt-web-codex-browser/cdp-proxy.mjs](docker/chatgpt-web-codex-browser/cdp-proxy.mjs)
- [docs/architecture/AUTHZ_GUIDE.md](docs/architecture/AUTHZ_GUIDE.md)
- [docs/architecture/admission-lanes.md](docs/architecture/admission-lanes.md)
- [docs/compression/COMPRESSION_ENGINES.md](docs/compression/COMPRESSION_ENGINES.md)
- [docs/compression/COMPRESSION_LANGUAGE_PACKS.md](docs/compression/COMPRESSION_LANGUAGE_PACKS.md)
- [docs/compression/COMPRESSION_RULES_FORMAT.md](docs/compression/COMPRESSION_RULES_FORMAT.md)
- [docs/frameworks/EVALS.md](docs/frameworks/EVALS.md)
- [docs/frameworks/MCP-SERVER.md](docs/frameworks/MCP-SERVER.md)
- [docs/guides/CHATGPT-WEB-PERSISTENT-CDP.md](docs/guides/CHATGPT-WEB-PERSISTENT-CDP.md)
- [docs/guides/DOCKER_GUIDE.md](docs/guides/DOCKER_GUIDE.md)
- [docs/guides/SETUP_GUIDE.md](docs/guides/SETUP_GUIDE.md)
- [docs/guides/TROUBLESHOOTING.md](docs/guides/TROUBLESHOOTING.md)
- [docs/guides/UNINSTALL.md](docs/guides/UNINSTALL.md)
- [docs/guides/USER_GUIDE.md](docs/guides/USER_GUIDE.md)
- [docs/ops/VM_DEPLOYMENT_GUIDE.md](docs/ops/VM_DEPLOYMENT_GUIDE.md)
- [docs/reference/ENVIRONMENT.md](docs/reference/ENVIRONMENT.md)
- [docs/reference/FEATURE_FLAGS.md](docs/reference/FEATURE_FLAGS.md)
- [open-sse/executors/chatgpt-web-codex/storageState.ts](open-sse/executors/chatgpt-web-codex/storageState.ts)
- [open-sse/mcp-server/README.md](open-sse/mcp-server/README.md)
- [open-sse/utils/chatgptWebFirstParty.ts](open-sse/utils/chatgptWebFirstParty.ts)
- [open-sse/utils/optionalPlaywrightCore.ts](open-sse/utils/optionalPlaywrightCore.ts)
- [open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-diagnostics.ts](open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-diagnostics.ts)
- [open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-worker.ts](open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-worker.ts)
- [open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/concurrency.ts](open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/concurrency.ts)
- [open-sse/vendor/codex-chatgpt-web/browser-login.ts](open-sse/vendor/codex-chatgpt-web/browser-login.ts)
- [open-sse/vendor/codex-chatgpt-web/cdp-auth.ts](open-sse/vendor/codex-chatgpt-web/cdp-auth.ts)
- [open-sse/vendor/codex-chatgpt-web/chatgpt-session.ts](open-sse/vendor/codex-chatgpt-web/chatgpt-session.ts)
- [open-sse/vendor/codex-chatgpt-web/launcher-browser-host.ts](open-sse/vendor/codex-chatgpt-web/launcher-browser-host.ts)
- [open-sse/vendor/codex-chatgpt-web/persistent-cdp-context.ts](open-sse/vendor/codex-chatgpt-web/persistent-cdp-context.ts)
- [src/app/api/auth/oidc/callback/route.ts](src/app/api/auth/oidc/callback/route.ts)
- [src/app/api/auth/oidc/login/route.ts](src/app/api/auth/oidc/login/route.ts)
- [src/lib/a2a/README.md](src/lib/a2a/README.md)
- [src/lib/oauth/utils/pkce.ts](src/lib/oauth/utils/pkce.ts)
- [src/shared/constants/featureFlagDefinitions.ts](src/shared/constants/featureFlagDefinitions.ts)
- [src/shared/constants/securityImpactingSettings.ts](src/shared/constants/securityImpactingSettings.ts)
- [src/shared/middleware/chatAdmissionIdentity.ts](src/shared/middleware/chatAdmissionIdentity.ts)
- [src/shared/middleware/chatBodyAdmission.ts](src/shared/middleware/chatBodyAdmission.ts)
- [src/shared/utils/featureFlags.ts](src/shared/utils/featureFlags.ts)
- [src/shared/utils/timingSafeCompare.ts](src/shared/utils/timingSafeCompare.ts)
- [tests/security/test-cli-runtime.sh](tests/security/test-cli-runtime.sh)
- [tests/unit/11024-n-instance-scale-out-docs.test.ts](tests/unit/11024-n-instance-scale-out-docs.test.ts)
- [tests/unit/14773-chatgpt-web-bridge-failure-reason.test.ts](tests/unit/14773-chatgpt-web-bridge-failure-reason.test.ts)
- [tests/unit/cdp-proxy-fail-closed-no-token-14486.test.ts](tests/unit/cdp-proxy-fail-closed-no-token-14486.test.ts)
- [tests/unit/chat-admission-byte-healthy-headroom.test.ts](tests/unit/chat-admission-byte-healthy-headroom.test.ts)
- [tests/unit/chat-admission-selfloop-random-bearer-13679.test.ts](tests/unit/chat-admission-selfloop-random-bearer-13679.test.ts)
- [tests/unit/chat-body-admission-queue.test.ts](tests/unit/chat-body-admission-queue.test.ts)
- [tests/unit/chat-body-admission.test.ts](tests/unit/chat-body-admission.test.ts)
- [tests/unit/chatgpt-web-cdp-reconnect.test.ts](tests/unit/chatgpt-web-cdp-reconnect.test.ts)
- [tests/unit/chatgpt-web-codex-cdp-token-header-14486.test.ts](tests/unit/chatgpt-web-codex-cdp-token-header-14486.test.ts)
- [tests/unit/chatgpt-web-codex.test.ts](tests/unit/chatgpt-web-codex.test.ts)
- [tests/unit/chatgpt-web-connector-markup.test.ts](tests/unit/chatgpt-web-connector-markup.test.ts)
- [tests/unit/docker-build-memory-budget.test.ts](tests/unit/docker-build-memory-budget.test.ts)
- [tests/unit/docker-compose-cli-guidance-14638.test.ts](tests/unit/docker-compose-cli-guidance-14638.test.ts)
- [tests/unit/dockerfile-cli-runtime-flavors.test.ts](tests/unit/dockerfile-cli-runtime-flavors.test.ts)
- [tests/unit/dockerfile-npm-bundled-cve-patch.test.ts](tests/unit/dockerfile-npm-bundled-cve-patch.test.ts)
- [tests/unit/dockerfile-runner-cli-qodercli-9292.test.ts](tests/unit/dockerfile-runner-cli-qodercli-9292.test.ts)
- [tests/unit/feature-flags-settings.test.ts](tests/unit/feature-flags-settings.test.ts)
- [tests/unit/issue-16538-optional-browser-import.test.ts](tests/unit/issue-16538-optional-browser-import.test.ts)
- [tests/unit/oidc-callback.test.ts](tests/unit/oidc-callback.test.ts)
- [tests/unit/oidc-login-state.test.ts](tests/unit/oidc-login-state.test.ts)
- [tests/unit/oidc-settings-allowlist-guard.test.ts](tests/unit/oidc-settings-allowlist-guard.test.ts)
- [tests/unit/oidc-settings-reauth.test.ts](tests/unit/oidc-settings-reauth.test.ts)
- [tests/unit/per-connection-admission-9654.test.ts](tests/unit/per-connection-admission-9654.test.ts)
- [tests/unit/server-owned-tool-loop-flag.test.ts](tests/unit/server-owned-tool-loop-flag.test.ts)
- [tests/unit/settings-import-json-session-state.test.ts](tests/unit/settings-import-json-session-state.test.ts)
- [tests/unit/small-vps-docs.test.ts](tests/unit/small-vps-docs.test.ts)
- [tests/unit/timing-safe-compare.test.ts](tests/unit/timing-safe-compare.test.ts)
- [tests/unit/with-chat-admission-10786.test.ts](tests/unit/with-chat-admission-10786.test.ts)

</details>



## Purpose and scope

This page covers the install and run paths for OmniRoute, the environment-variable contract that controls first-run secrets and persistent storage, and how runtime feature flags are resolved. The supplied sources document the `.env` contract, the feature-flag resolver, and the Docker and Compose surfaces in detail. They do not include the npm `bin` implementation or the Electron startup code, so those paths are described only at the level the documentation supports. [.env.example:1-6]()

Sources: [.env.example:1-6](), [docs/reference/ENVIRONMENT.md:7-16](), [docs/guides/DOCKER_GUIDE.md:32-48]()

## Choose a run path

OmniRoute can be run three ways: as an installed `omniroute` command, as a Docker container, or as the Electron desktop app. The Docker guide documents a single-container run, an env-file run, and Compose profiles. Electron is referenced in the environment contract only as a consumer of the storage key version, so its startup flow is not detailed here. [docs/guides/DOCKER_GUIDE.md:32-64]() [.env.example:93-101]()

| Path | What the sources establish |
|---|---|
| `omniroute` command | The troubleshooting guide says to run `omniroute` when the service is unreachable. [docs/guides/TROUBLESHOOTING.md:19-24]() |
| Docker single container | `docker run` with port `20128`, a named volume at `/app/data`, and `--env-file .env` for configuration. [docs/guides/DOCKER_GUIDE.md:40-64]() |
| Docker Compose profiles | `base`, `cli`, `host`, `web`, and `cliproxyapi` profiles, selected with `--profile`. [docs/guides/DOCKER_GUIDE.md:66-95]() [docker-compose.yml:1-34]() |
| Electron | `electron/main.js` reads `STORAGE_ENCRYPTION_KEY_VERSION`; no install or launch steps are in the supplied sources. [.env.example:98-101]() |

Sources: [docs/guides/TROUBLESHOOTING.md:17-24](), [docs/guides/DOCKER_GUIDE.md:32-95](), [docker-compose.yml:1-34](), [.env.example:93-101]()

### Docker Compose defaults

The Compose file sets `DATA_DIR=/app/data` and mounts `./data` there. Port publishing is loopback-only by default (`APP_BIND_HOST` defaults to `127.0.0.1`), because `REQUIRE_API_KEY=false` is the template default and an unqualified publish would expose the anonymous `/v1` proxy on all interfaces. The Redis service also binds loopback by default. [docker-compose.yml:36-72]() [docker-compose.yml:76-95]() [docker-compose.yml:107-115]()

**Diagram: Compose service wiring to data and bind settings**

```mermaid
flowchart LR
    Env[".env via env_file"] --> Common["x-common anchor"]
    Common --> Base["service omniroute-base"]
    Common --> Web["service omniroute-web"]
    Base --> Data["volume ./data to /app/data"]
    Web --> Data
    Base --> Ports["ports APP_BIND_HOST default 127.0.0.1"]
    Base --> Redis["service redis REDIS_URL redis://redis:6379"]
    Web --> Cdp["CHATGPT_WEB_CODEX_CDP_URL"]
```

Sources: [docker-compose.yml:36-72](), [docker-compose.yml:76-117](), [docker-compose.yml:123-151]()

## First-run setup

### 1. Prepare secrets

`JWT_SECRET` signs and verifies dashboard session cookies, and `API_KEY_SECRET` encrypts stored API key values in SQLite. Both are marked required in the template, with generation commands `openssl rand -base64 48` and `openssl rand -hex 32`. [.env.example:14-22]() [docs/reference/ENVIRONMENT.md:56-59]()

`INITIAL_PASSWORD` sets the dashboard password at startup only while no password is saved. The template value `CHANGEME` is public, so npm and source installs must replace it or set it empty to use the onboarding wizard. [.env.example:24-31]() [docs/reference/ENVIRONMENT.md:60]()

| Variable | Consumer | First-run behavior |
|---|---|---|
| `JWT_SECRET` | `src/lib/auth` | Signs and verifies session cookies. [.env.example:14-17]() |
| `API_KEY_SECRET` | `src/lib/db/apiKeys.ts` | Encrypts API key values at rest. [.env.example:19-22]() |
| `INITIAL_PASSWORD` | `src/lib/auth/managementPassword.ts` | Used only while no password is saved; empty value routes to onboarding. [.env.example:24-31]() |

If `JWT_SECRET` or `API_KEY_SECRET` is unset, the reference says they are generated on first run and persisted to `server.env` in the data directory; set them explicitly when that directory is ephemeral. [docs/reference/ENVIRONMENT.md:52-54]()

Sources: [.env.example:14-31](), [docs/reference/ENVIRONMENT.md:52-60]()

### 2. Select the persistent data directory

`DATA_DIR` is the base directory for the SQLite database, logs, and backups, with a documented default of `~/.omniroute/`. `src/lib/db/core.ts` resolves the database path from it. `OMNIROUTE_DATA_DIR` is a fallback used only when `DATA_DIR` is unset, and is read by the PromptQL thread-sticky cache. [.env.example:39-49]()

`OMNIROUTE_ALLOW_DEFAULT_DATA_DIR=1` is an escape hatch for the test/eval guard in `src/lib/dataPaths.ts`. Without it, test and eval probes that never chose a `DATA_DIR` are redirected to a temp directory. The template says never to set it in CI. [.env.example:61-66]()

Sources: [.env.example:39-66]()

### 3. Configure encryption and backups

`STORAGE_ENCRYPTION_KEY` encrypts the whole SQLite database in `src/lib/db/encryption.ts`; empty disables it. `STORAGE_ENCRYPTION_KEY_VERSION` defaults to `v1` and is the rotation marker. [.env.example:93-101]()

`DISABLE_SQLITE_AUTO_BACKUP` controls routine backups in `src/lib/db/backup.ts`. It does not disable the migration runner's mandatory safety snapshot or its mass-migration guard. [.env.example:103-108]()

Sources: [.env.example:93-108]()

### 4. Finish in the dashboard

For npm and source installs, `.env.example` is copied to `.env`, so the `INITIAL_PASSWORD` placeholder must be changed before first boot. Later password changes are made in Dashboard → Settings → Security, or with `omniroute reset-password` as described in the reference. [.env.example:28-31]() [docs/reference/ENVIRONMENT.md:60]()

Sources: [.env.example:24-31](), [docs/reference/ENVIRONMENT.md:60]()

## Environment variables

### Contract and sync gate

`.env.example` is the runtime contract for every environment variable read by the runtime. `docs/reference/ENVIRONMENT.md` is the full reference. Every variable must appear in both files; `npm run check:env-doc-sync` enforces this, with an allowlist in `scripts/check/check-env-doc-sync.mjs`. [.env.example:1-6]() [docs/reference/ENVIRONMENT.md:12-16]()

Sources: [.env.example:1-6](), [docs/reference/ENVIRONMENT.md:12-16]()

### Environment-to-runtime mapping

| Variable | Consumer or effect | Operational note |
|---|---|---|
| `JWT_SECRET` | `src/lib/auth` | Set explicitly for stable deployments. [.env.example:14-17]() |
| `API_KEY_SECRET` | `src/lib/db/apiKeys.ts` | Set explicitly. [.env.example:19-22]() |
| `DATA_DIR` | `src/lib/db/core.ts` | Mount a persistent directory in Docker. [.env.example:39-44]() |
| `OMNIROUTE_PLUGINS_DIR` | `src/lib/plugins/scanner.ts` | Unset uses `<HOME>/.omniroute/plugins`. [.env.example:51-59]() |
| `STORAGE_ENCRYPTION_KEY` | `src/lib/db/encryption.ts` | Empty disables database encryption. [.env.example:93-96]() |
| `OMNIROUTE_BUILDING` | `src/lib/db/core.ts` | Build-phase only; makes the DB layer a no-op stub. [.env.example:82-86]() |
| `OMNIROUTE_SKIP_NATIVE_DEP_CHECK` | `scripts/check/check-native-deps.mjs` | Only for out-of-band native deps. [.env.example:88-91]() |

Sources: [.env.example:14-96](), [docs/reference/ENVIRONMENT.md:52-60]()

### Build-only settings

`OMNIROUTE_BUILDING=1` is set by `scripts/build/build-next-isolated.mjs` and inherited by build workers; the template warns never to set it for the running server. `OMNIROUTE_SKIP_NATIVE_DEP_CHECK` does not make a missing dependency buildable. [.env.example:82-91]()

Sources: [.env.example:82-91]()

## Feature flags

### Definitions and effective value

Each flag is a `FeatureFlagDefinition` with `key`, `label`, `description`, `category`, `defaultValue`, `type`, and `requiresRestart`. Types are boolean or enum; enums carry `enumValues`. [src/shared/constants/featureFlagDefinitions.ts:1-8]() [src/shared/constants/featureFlagDefinitions.ts:9-19]()

`resolveFeatureFlag(key)` returns the DB override first, then a non-empty `process.env[key]`, then the definition default. `isFeatureFlagEnabled(key)` treats `true`, `1`, and `yes` as enabled. [src/shared/utils/featureFlags.ts:13-31]()

**Diagram: Feature-flag resolution**

```mermaid
flowchart TD
    Caller["isFeatureFlagEnabled(key)"] --> Resolve["resolveFeatureFlag(key)"]
    Resolve --> Db["getFeatureFlagOverride(key)"]
    Db -->|"override defined"| DbValue["effective: db"]
    Db -->|"undefined"| Env["process.env[key]"]
    Env -->|"non-empty"| EnvValue["effective: env"]
    Env -->|"unset or empty"| Def["FEATURE_FLAG_DEFINITIONS defaultValue"]
    DbValue --> Parse["true / 1 / yes"]
    EnvValue --> Parse
    Def --> Parse
```

Sources: [src/shared/utils/featureFlags.ts:13-31](), [src/shared/constants/featureFlagDefinitions.ts:1-19]()

### Provenance and restart behavior

`resolveAllFeatureFlags()` returns each definition with `effectiveValue` and a `source` of `db`, `env`, or `default`. `UNPRICED_USAGE_BUDGET_POLICY` has a custom resolver that also reports `configuredSource` and `sourceKey`. [src/shared/utils/featureFlags.ts:40-67]() [src/shared/utils/featureFlags.ts:155-182]()

Flags with `requiresRestart: true` are persisted immediately but reread only at startup, and the dashboard shows a restart banner. [docs/reference/FEATURE_FLAGS.md:38-43]()

Sources: [src/shared/utils/featureFlags.ts:40-67](), [src/shared/utils/featureFlags.ts:155-182](), [docs/reference/FEATURE_FLAGS.md:24-43]()

### Representative flags

| Flag | Default | Notes |
|---|---|---|
| `REQUIRE_API_KEY` | `false` | Boolean; `isRequireApiKeyEnabled()` ignores case and whitespace. [src/shared/constants/featureFlagDefinitions.ts:9-19]() [src/shared/utils/featureFlags.ts:75-85]() |
| `INPUT_SANITIZER_ENABLED` | `true` | Boolean input sanitization. [src/shared/constants/featureFlagDefinitions.ts:20-30]() |
| `INJECTION_GUARD_MODE` | `off` | Enum: `off`, `warn`, `block`, `redact`. [src/shared/constants/featureFlagDefinitions.ts:31-42]() |
| `ENABLE_TLS_FINGERPRINT` | `false` | Requires restart. [src/shared/constants/featureFlagDefinitions.ts:141-151]() |
| `AUDIO_REMOTE_PROVIDER_NODES` | `false` | Allows remote audio provider nodes; danger-level warning. [src/shared/constants/featureFlagDefinitions.ts:152-163]() |

The catalog holds 122 flags across six categories. [docs/reference/FEATURE_FLAGS.md:47-49]() [tests/unit/feature-flags-settings.test.ts:76]()

Sources: [src/shared/constants/featureFlagDefinitions.ts:9-163](), [docs/reference/FEATURE_FLAGS.md:47-49](), [tests/unit/feature-flags-settings.test.ts:76]()

## Configuration data flow

**Diagram: Configuration concepts to code entities**

```mermaid
flowchart LR
    EnvFile[".env from .env.example"] --> ProcessEnv["process.env"]
    ProcessEnv --> Resolver["resolveFeatureFlag()"]
    Definitions["FEATURE_FLAG_DEFINITIONS"] --> Resolver
    Store["getFeatureFlagOverride()"] --> Resolver
    Resolver --> Bool["isFeatureFlagEnabled()"]
    Bool --> Consumers["flag consumers"]
    DataDir["DATA_DIR"] --> Core["src/lib/db/core.ts"]
    EnvFile --> DataDir
    EnvContract[".env.example"] --> Sync["check:env-doc-sync"]
    EnvRef["docs/reference/ENVIRONMENT.md"] --> Sync
```

Sources: [.env.example:1-6](), [docs/reference/ENVIRONMENT.md:12-16](), [src/shared/utils/featureFlags.ts:13-31](), [.env.example:39-44]()

## Verification

`tests/unit/feature-flags-settings.test.ts` points `DATA_DIR` at a temp directory before importing the DB layer, then asserts the definition count and that the FEATURE_FLAGS.md total matches the registry. [tests/unit/feature-flags-settings.test.ts:7-21]() [tests/unit/feature-flags-settings.test.ts:76-120]()

Sources: [tests/unit/feature-flags-settings.test.ts:7-21](), [tests/unit/feature-flags-settings.test.ts:76-120]()

---

# Page: Repository Map & Workspaces

# Repository Map & Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/feature.md](.github/PULL_REQUEST_TEMPLATE/feature.md)
- [.github/labels.yml](.github/labels.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile.bun](Dockerfile.bun)
- [ROADMAP.md](ROADMAP.md)
- [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md)
- [docs/architecture/CODEBASE_DOCUMENTATION.md](docs/architecture/CODEBASE_DOCUMENTATION.md)
- [docs/architecture/MODIFICATION_SCENARIOS.md](docs/architecture/MODIFICATION_SCENARIOS.md)
- [docs/architecture/REPOSITORY_MAP.md](docs/architecture/REPOSITORY_MAP.md)
- [docs/architecture/meta.json](docs/architecture/meta.json)
- [docs/frameworks/OPEN_SSE_ARCHITECTURE.md](docs/frameworks/OPEN_SSE_ARCHITECTURE.md)
- [docs/ops/BUILD_WARNINGS.md](docs/ops/BUILD_WARNINGS.md)
- [docs/ops/HARD_RULES_DETAIL.md](docs/ops/HARD_RULES_DETAIL.md)
- [docs/ops/RELEASE_CHECKLIST.md](docs/ops/RELEASE_CHECKLIST.md)
- [docs/ops/RELEASE_STRATEGY.md](docs/ops/RELEASE_STRATEGY.md)
- [docs/ops/WORKTREE_ISOLATION.md](docs/ops/WORKTREE_ISOLATION.md)
- [docs/ops/meta.json](docs/ops/meta.json)
- [public/openapi.yaml](public/openapi.yaml)
- [scripts/build/backendOnlyPages.mjs](scripts/build/backendOnlyPages.mjs)
- [scripts/build/build-next-isolated.mjs](scripts/build/build-next-isolated.mjs)
- [scripts/build/publicOpenApi.mjs](scripts/build/publicOpenApi.mjs)
- [scripts/dev/run-next-playwright.mjs](scripts/dev/run-next-playwright.mjs)
- [scripts/release/artifact-identity.mjs](scripts/release/artifact-identity.mjs)
- [scripts/release/dry-run-lts-cut.mjs](scripts/release/dry-run-lts-cut.mjs)
- [scripts/release/sync-labels.mjs](scripts/release/sync-labels.mjs)
- [tests/unit/artifact-identity.test.ts](tests/unit/artifact-identity.test.ts)
- [tests/unit/build-bundler-default-turbopack.test.ts](tests/unit/build-bundler-default-turbopack.test.ts)
- [tests/unit/build-next-isolated-windows-home-2402.test.ts](tests/unit/build-next-isolated-windows-home-2402.test.ts)
- [tests/unit/build-next-isolated.test.ts](tests/unit/build-next-isolated.test.ts)
- [tests/unit/build/backend-only-smoke-workflows.test.ts](tests/unit/build/backend-only-smoke-workflows.test.ts)
- [tests/unit/build/bun-runtime-native-addon.test.mjs](tests/unit/build/bun-runtime-native-addon.test.mjs)
- [tests/unit/build/contributor-build-script.test.mjs](tests/unit/build/contributor-build-script.test.mjs)
- [tests/unit/build/file-size-baseline-shape.test.ts](tests/unit/build/file-size-baseline-shape.test.ts)
- [tests/unit/build/public-openapi-artifact-18331.test.ts](tests/unit/build/public-openapi-artifact-18331.test.ts)
- [tests/unit/build/resolve-next-build-bundler-flag.test.mjs](tests/unit/build/resolve-next-build-bundler-flag.test.mjs)
- [tests/unit/bun-support.test.ts](tests/unit/bun-support.test.ts)
- [tests/unit/dry-run-lts-cut.test.ts](tests/unit/dry-run-lts-cut.test.ts)
- [tests/unit/run-next-playwright.test.ts](tests/unit/run-next-playwright.test.ts)
- [tests/unit/sync-labels.test.ts](tests/unit/sync-labels.test.ts)

</details>



This page is a directory-by-directory tour of the OmniRoute monorepo: `src/` (Next.js app), `open-sse/` (streaming engine), `bin/` (CLI), `electron/`, `packages/` (ui-kit and browser-pool), the `@omniroute/*` companion packages, `skills/`, `scripts/`, `tests/`, and `docs/`. It covers what each directory owns, how the workspaces are wired together, and which build and tooling files sit at the root. Deep behavior lives in the child pages linked from the Overview (1).

## Top-Level Layout and Workspace Wiring

OmniRoute is a single npm project whose root `package.json` declares npm workspaces. The workspace set is `open-sse`, `packages/browser-pool`, and `packages/ui-kit`. Path aliases in `tsconfig.json` resolve `@/*` to `src/*`, `@omniroute/open-sse` to `open-sse/index.ts`, and `@omniroute/ui-kit` to `packages/ui-kit/src`.

```mermaid
graph TD
    Root["OmniRoute root package.json"] --> WS["npm workspaces"]
    WS --> OSSE["open-sse (@omniroute/open-sse)"]
    WS --> BP["packages/browser-pool"]
    WS --> UIK["packages/ui-kit (@omniroute/ui-kit)"]
    Root --> SRC["src/ (Next.js app, alias @/*)"]
    Root --> EL["electron/ (Electron 41 wrapper)"]
    Root --> BIN["bin/ (omniroute, reset-password)"]
    Root --> OMP["@omniroute/opencode-plugin, opencode-provider"]
    SRC -->|"alias @omniroute/open-sse"| OSSE
    SRC -->|"alias @omniroute/ui-kit"| UIK
    BIN --> SRC
    EL --> SRC
```

| Directory | Role |
|---|---|
| `src/` | Next.js 16 App Router: dashboard UI, HTTP API, libs, domain, server-only modules |
| `open-sse/` | Streaming engine workspace `@omniroute/open-sse`: handlers, executors, translators, MCP server |
| `packages/ui-kit` | Vendored Keak CI UI Kit consumed as source |
| `packages/browser-pool` | Browser-instance workspace |
| `electron/` | Desktop wrapper (Electron 41 main + preload) |
| `bin/` | CLI entry points `omniroute` and `reset-password` |
| `@omniroute/` | Publishable companion packages (opencode-plugin, opencode-provider) |
| `skills/` | Agent skill packs (`cli-*`, `omni-*`, `config-codex-cli`) |
| `scripts/` | Build, sync, check, migration, release, and dev helpers |
| `tests/` | Unit, integration, e2e, protocols-e2e, translator, security, fixtures |
| `docs/` | Public documentation, architecture references, i18n mirrors |

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:24-72](), [docs/architecture/CODEBASE_DOCUMENTATION.md:38-45](), [docs/architecture/REPOSITORY_MAP.md:14-51]()

## Root Files Relevant to Workspaces

| File | Purpose |
|---|---|
| `package.json` | Workspace root, scripts (`build`, `build:contributor`, `build:release`, `build:fast`), engines |
| `next.config.mjs` | Next.js 16 config; standalone output is conditional on `shouldBuildStandalone(process.env)` |
| `tsconfig.json` | Path aliases and core compiler options |
| `Dockerfile` / `Dockerfile.bun` | Multi-stage images; `Dockerfile.bun` builds with `bun run --quiet build` and runs `bun dev/run-standalone.mjs` |
| `vitest.config.ts` / `vitest.mcp.config.ts` | Default suite and MCP/autoCombo/cache suites |
| `playwright.config.ts` | E2E configuration |

The build pipeline writes Next output to `.build/next` and assembles the shippable bundle into `dist/`. `build:release` removes both and writes `dist/BUILD_SHA`.

```mermaid
graph LR
    NB["npm run build"] --> NI["scripts/build/build-next-isolated.mjs"]
    NI --> NX["next build -> .build/next"]
    NX --> AS["assembleStandalone (scripts/build/assembleStandalone.mjs)"]
    AS --> DIST["dist/ (server.js, .next/static, public, node_modules)"]
    NBC["npm run build:contributor"] --> BO["backendOnlyPages.mjs stubs UI"]
    BO --> NI
```

Sources: [CONTRIBUTING.md:71-127](), [scripts/build/build-next-isolated.mjs:26-34](), [scripts/build/build-next-isolated.mjs:136-177](), [scripts/build/backendOnlyPages.mjs:1-31](), [scripts/build/backendOnlyPages.mjs:107-110](), [Dockerfile.bun:18-60](), [Dockerfile.bun:113-113]()

## `src/`: Next.js Application

`src/` holds the single Next.js process that serves both the dashboard and the API on default port `20128`. The data directory is controlled by `DATA_DIR`, defaulting to `~/.omniroute/`.

```
src/
├── app/                  # App Router pages + API routes
├── lib/                  # Core libraries (DB, auth, OAuth, skills, memory, …)
├── domain/               # Pure domain layer (policy, fallback, cost, lockout, …)
├── server/               # Server-only modules (authz, cors, auth)
├── shared/               # Types, constants, validation, contracts (cross-boundary safe)
├── mitm/                 # MITM proxy helpers for CLI integration
├── models/               # Local model metadata / aliasing
├── sse/                  # Legacy SSE handlers still under src/
├── store/                # Client-side state stores
├── middleware/           # Route-level middleware utilities (not global middleware)
├── i18n/                 # Locale bundles
├── instrumentation.ts    # Next.js instrumentation hook
├── instrumentation-node.ts
└── proxy.ts              # Top-level proxy bootstrap helper
```

### `src/app/`: App Router

There is no global Next.js middleware; interception is done per-route. Top-level segments include `api/` (all HTTP API routes), `a2a/` (JSON-RPC 2.0 endpoint), `.well-known/agent.json/` (Agent Card), `(dashboard)/` (UI route group), auth flows (`auth/`, `login/`, `callback/`), `docs/` (embedded API docs), and static error pages.

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:76-117]()

### Backend-only build stubbing

When `OMNIROUTE_BUILD_BACKEND_ONLY=1` or `OMNIROUTE_BUILD_PROFILE` is `backend` or `contributor`, `isBackendOnlyBuild` is true and the dashboard UI files are replaced with stubs before `next build`. Every `route.ts` is left intact. The stub set covers `page`, `layout`, `template`, `loading`, `error`, `global-error`, `not-found`, and `default`. `stripLeadingUseServer` removes a top-level `"use server"` directive from route handlers so phantom server-action registrations do not break `createActionAssets`.

```mermaid
graph TD
    ENV["OMNIROUTE_BUILD_PROFILE / OMNIROUTE_BUILD_BACKEND_ONLY"] --> IBO["isBackendOnlyBuild()"]
    IBO --> SDP["stubDashboardPages()"]
    SDP --> UI["UI_BASENAME_RE files: page/layout/error/..."]
    SDP --> RT["ROUTE_FILE_RE route.ts kept"]
    SDP --> SUS["stripLeadingUseServer()"]
    IBO --> SCI["stubContributorInstrumentation()"]
    SCI --> INS["src/instrumentation.ts register()"]
    SCI --> INN["src/instrumentation-node.ts registerNodejs()"]
    SDP --> RDP["restoreDashboardPages() in finally"]
```

Sources: [scripts/build/backendOnlyPages.mjs:1-31](), [scripts/build/backendOnlyPages.mjs:36-60](), [scripts/build/backendOnlyPages.mjs:62-91](), [scripts/build/backendOnlyPages.mjs:94-100](), [scripts/build/backendOnlyPages.mjs:112-127]()

### `src/instrumentation-node.ts`

This file holds Node-only startup logic, kept out of `instrumentation.ts` so Edge bundling does not trace into Node modules. It performs process-title renaming, SQLite readiness with retry on transient "database closed" errors, persistence of `JWT_SECRET` and `API_KEY_SECRET` into the database, a `isBackgroundServicesDisabled()` check against `OMNIROUTE_DISABLE_BACKGROUND_SERVICES`, and catalog sub-cache warming for `/v1/models`.

Sources: [src/instrumentation-node.ts:1-162]()

## `open-sse/`: Streaming Engine Workspace

`open-sse/` is the `@omniroute/open-sse` workspace containing the request handlers, provider executors, protocol translator, streaming SSE pipeline, and the MCP server. The root alias `@omniroute/open-sse` resolves to `open-sse/index.ts`, and `@omniroute/open-sse/*` to `open-sse/*`. Its own `package.json` is the only workspace manifest the root `tsconfig.json` resolves for this engine.

The Node polyfill that Bun needs before Next starts is `open-sse/utils/setupPolyfill.ts`; the build script preloads it when `process.versions.bun` is set.

```mermaid
graph LR
    HTTP["src/app/api/v1/* route.ts"] --> ALIAS["@omniroute/open-sse"]
    ALIAS --> IDX["open-sse/index.ts"]
    IDX --> HND["open-sse/handlers (chat core, combos)"]
    IDX --> EXE["open-sse/executors (provider dispatch)"]
    IDX --> TRN["open-sse/translator (format translation)"]
    IDX --> SSE["open-sse/ streaming SSE"]
    IDX --> MCP["open-sse/mcp-server"]
```

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:40-45](), [docs/architecture/CODEBASE_DOCUMENTATION.md:57](), [scripts/build/build-next-isolated.mjs:145-153]()

## `bin/`: CLI Entry Points

`bin/` holds the `omniroute` executable and the `reset-password` utility. The CLI exposes `serve`, `stop`, `tray`, `autostart`, `oauth`, `keys`, `provider`, `backup`, and `tunnel` commands; see child page 8.1 for the command registry and TUI.

Sources: [docs/architecture/REPOSITORY_MAP.md:22](), [docs/architecture/CODEBASE_DOCUMENTATION.md:60]()

## `electron/`: Desktop Wrapper

`electron/` is a separate workspace with an Electron 41 main process and preload script, packaged with `electron-builder` 26.10. It wraps the same Next.js app and has its own `package.json` version bumped by the release skill alongside the root.

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:32](), [docs/ops/RELEASE_CHECKLIST.md:126-128]()

## `packages/`: Workspaces

### `packages/ui-kit`

`@omniroute/ui-kit` is a vendored snapshot of the Keak CI UI Kit, consumed as source and transpiled by Next.js.

- **Consumption**: aliased in `tsconfig.json` to `packages/ui-kit/src`.
- **Styling**: `src/app/globals.css` imports `packages/ui-kit/src/ci-ui.css` and bridges `--ci-*` tokens to legacy `--color-*` names.
- **Theming**: `<html className="ci-theme">` in `src/app/layout.tsx`; `src/store/themeStore.ts` sets `data-theme` and the `.dark` class.
- **Adapters**: `src/shared/components/index.tsx` maps OmniRoute props onto kit components.
- **Fonts**: Switzer self-hosted; Inter as fallback for scripts Switzer lacks.

```mermaid
graph TD
    A["src/app/globals.css"] --> B["@import tailwindcss"]
    A --> C["@import fumadocs-ui neutral.css"]
    A --> E["@import packages/ui-kit/src/ci-ui.css"]
    A --> F["@import @fontsource/inter"]
    E --> H["packages/ui-kit/src/ci-tokens.css"]
    H --> I["packages/ui-kit/src/ci-fonts.css"]
    A -- "Token bridge" --> O[":root --color-* to var(--ci-color-*)"]
    A -- "Font stacks" --> P[":root --ci-font-ui Switzer, Inter"]
    A -- "Dark variant" --> R["@custom-variant dark"]
```

Sources: [src/app/globals.css:1-140](), [docs/architecture/DESIGN_SYSTEM.md:18-55](), [tests/unit/design-kit-bridge.test.ts:16-44]()

### `packages/browser-pool`

`@omniroute/browser-pool` is a workspace for browser-instance management used by web-session provider flows that need a real browser. It is listed in the root workspace set.

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:38](), [docs/architecture/REPOSITORY_MAP.md:20]()

## `@omniroute/*`: Companion Packages

These packages are published separately and sit outside `src/`.

### `@omniroute/opencode-plugin`

Implements the `@opencode-ai/plugin` contract. Hooks:

- **Auth hook**: `/connect <providerId>` API key flow.
- **Provider hook**: fetches `/v1/models` with TTL caching and passes capabilities through.
- **Config hook**: backward compatibility for OpenCode versions without the `provider.models` hook.
- **Multi-instance**: separate `providerId` per OmniRoute instance.

Options (`providerId`, `displayName`, `modelCacheTtl`, `autoSyncIntervalMs`, `baseURL`, `managementReadToken`, feature toggles such as `combos`, `enrichment`, `compressionMetadata`, `geminiSanitization`, `mcpAutoEmit`) are validated with Zod so typos fail immediately.

```mermaid
graph TD
    A["PluginOptions"] --> B["providerId string"]
    A --> C["displayName string"]
    A --> D["modelCacheTtl number"]
    A --> E["autoSyncIntervalMs number"]
    A --> F["baseURL string"]
    A --> G["managementReadToken string"]
    A --> H["FeatureToggles"]
    H --> H1["combos"]
    H --> H2["enrichment"]
    H --> H3["compressionMetadata"]
    H --> H4["geminiSanitization"]
    H --> H5["mcpAutoEmit"]
```

Sources: [@omniroute/opencode-plugin/src/index.ts:1-145](), [@omniroute/opencode-plugin/package.json:1-75]()

## `skills/`

Skill packs (`cli-*`, `omni-*`, `config-codex-cli`) define capabilities that agents and the CLI can discover. The public OpenAPI document lists the Agent Skills catalog as 42 `SKILL.md` files (22 REST, 20 CLI).

Sources: [docs/architecture/REPOSITORY_MAP.md:30](), [public/openapi.yaml:95-98]()

## `scripts/`

| Subdirectory | Contents |
|---|---|
| `scripts/build/` | `build-next-isolated.mjs`, `assembleStandalone.mjs`, `backendOnlyPages.mjs`, `publicOpenApi.mjs` |
| `scripts/release/` | `dry-run-lts-cut.mjs`, `artifact-identity.mjs`, `sync-labels.mjs` |
| `scripts/dev/` | `run-next-playwright.mjs`, `sync-env.mjs`, `healthcheck.mjs` |
| `scripts/i18n/` | `generate-global-error-messages.mjs` |
| `scripts/ops/` | `opencode-free-relay.ts` |

`build-next-isolated.mjs` also moves transient paths (`.tmp/wine32`, optionally `_tasks`) aside with an `EXDEV`-tolerant `movePath`, selects Turbopack or webpack by RAM (`resolveNextBuildBundlerFlag`, #18184), and forwards signals to the child `next build` process.

Sources: [scripts/build/build-next-isolated.mjs:36-63](), [scripts/build/build-next-isolated.mjs:94-113](), [scripts/build/build-next-isolated.mjs:179-190](), [Dockerfile.bun:94-94](), [scripts/build/build-next-isolated.mjs:3-14]()

## `tests/`

`tests/` is organized into unit, integration, e2e, protocols-e2e, translator, security, and fixtures. Build-script behavior is unit-tested under `tests/unit/build/` and `tests/unit/build-next-isolated*.test.ts`, which exercise `movePath`, `getTransientBuildPaths`, `resolveNextBuildEnv`, `pruneStandaloneArtifacts`, and `syncStandaloneExtraModules`. Child page 9.3 covers the test strategy.

Sources: [tests/unit/build-next-isolated.test.ts:1-186](), [tests/unit/build/contributor-build-script.test.mjs:1-69]()

## `docs/`

`docs/` holds public documentation. Architecture references live in `docs/architecture/` (`ARCHITECTURE.md`, `CODEBASE_DOCUMENTATION.md`, `REPOSITORY_MAP.md`, `DESIGN_SYSTEM.md`), operational runbooks in `docs/ops/` (release checklist, branching model, contribution golden path), and the OpenAPI spec in `public/openapi.yaml`. Translated mirrors live under `i18n/<locale>/docs/`.

Sources: [docs/architecture/ARCHITECTURE.md:7-11](), [docs/ops/RELEASE_CHECKLIST.md:1-16](), [CONTRIBUTING.md:5-8](), [public/openapi.yaml:1-8]()

---

# Page: Request Pipeline & Routing Engine

# Request Pipeline & Routing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19262-oauth-session-spread-priority.md](changelog.d/fixes/19262-oauth-session-spread-priority.md)
- [config/quality/complexity-baseline.json](config/quality/complexity-baseline.json)
- [config/quality/eslint-suppressions.json](config/quality/eslint-suppressions.json)
- [config/quality/file-size-baseline.json](config/quality/file-size-baseline.json)
- [config/quality/quality-baseline.json](config/quality/quality-baseline.json)
- [open-sse/handlers/chatCore.ts](open-sse/handlers/chatCore.ts)
- [open-sse/services/accountFallback.ts](open-sse/services/accountFallback.ts)
- [open-sse/services/combo.ts](open-sse/services/combo.ts)
- [open-sse/services/combo/attemptLoopTypes.ts](open-sse/services/combo/attemptLoopTypes.ts)
- [open-sse/services/combo/comboAttemptLoop.ts](open-sse/services/combo/comboAttemptLoop.ts)
- [open-sse/services/combo/comboCompatFallback.ts](open-sse/services/combo/comboCompatFallback.ts)
- [open-sse/services/combo/comboPredicates.ts](open-sse/services/combo/comboPredicates.ts)
- [open-sse/services/combo/dispatchPrelude.ts](open-sse/services/combo/dispatchPrelude.ts)
- [open-sse/services/combo/executeTargetAttempt.ts](open-sse/services/combo/executeTargetAttempt.ts)
- [open-sse/services/combo/executeTargetClassify.ts](open-sse/services/combo/executeTargetClassify.ts)
- [open-sse/services/combo/executeTargetGates.ts](open-sse/services/combo/executeTargetGates.ts)
- [open-sse/services/combo/roundRobinCombo.ts](open-sse/services/combo/roundRobinCombo.ts)
- [open-sse/services/combo/runtimeUnits.ts](open-sse/services/combo/runtimeUnits.ts)
- [open-sse/services/combo/types.ts](open-sse/services/combo/types.ts)
- [open-sse/utils/streamErrorFormat.ts](open-sse/utils/streamErrorFormat.ts)
- [src/sse/handlers/chat.ts](src/sse/handlers/chat.ts)
- [src/sse/handlers/chatHelpers.ts](src/sse/handlers/chatHelpers.ts)
- [src/sse/services/auth.ts](src/sse/services/auth.ts)
- [stryker.conf.json](stryker.conf.json)
- [tests/unit/account-fallback-service.test.ts](tests/unit/account-fallback-service.test.ts)
- [tests/unit/chat-helpers.test.ts](tests/unit/chat-helpers.test.ts)
- [tests/unit/claude-stream-error-type-5185.test.ts](tests/unit/claude-stream-error-type-5185.test.ts)
- [tests/unit/combo-loop-safety-timer-cleanup.test.ts](tests/unit/combo-loop-safety-timer-cleanup.test.ts)
- [tests/unit/combo-pinned-connection-binding.test.ts](tests/unit/combo-pinned-connection-binding.test.ts)
- [tests/unit/combo-roundrobin-compat-fallback-6238.test.ts](tests/unit/combo-roundrobin-compat-fallback-6238.test.ts)
- [tests/unit/combo-transient-persisted-precedence.test.ts](tests/unit/combo-transient-persisted-precedence.test.ts)
- [tests/unit/combo/execute-target-attempt.test.ts](tests/unit/combo/execute-target-attempt.test.ts)
- [tests/unit/combo/execute-target-gates.test.ts](tests/unit/combo/execute-target-gates.test.ts)
- [tests/unit/combo/round-robin-combo.test.ts](tests/unit/combo/round-robin-combo.test.ts)
- [tests/unit/model-connid-prefix-normalization-6772.test.ts](tests/unit/model-connid-prefix-normalization-6772.test.ts)
- [tests/unit/oauth-session-spread-priority.test.ts](tests/unit/oauth-session-spread-priority.test.ts)
- [tests/unit/repro-combo-persisted-cooldown-preskip.test.ts](tests/unit/repro-combo-persisted-cooldown-preskip.test.ts)
- [tests/unit/sse-auth.test.ts](tests/unit/sse-auth.test.ts)
- [tests/unit/stream-invalid-request-status.test.ts](tests/unit/stream-invalid-request-status.test.ts)

</details>



## Purpose and scope

This page summarizes how a chat request moves through OmniRoute’s HTTP handlers, chat execution path, routing and resilience layers, and response handling. It is a parent-page overview; implementation details are covered in the linked child pages. The chat handler imports `handleChatCore`, combo routing, and resilience-related services, while `chatCore.ts` imports translation and streaming components. [src/sse/handlers/chatHelpers.ts:27-29]()[src/sse/handlers/chat.ts:56-62]()[open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:112-114]()

Sources: [src/sse/handlers/chatHelpers.ts](), [src/sse/handlers/chat.ts](), [open-sse/handlers/chatCore.ts]()

## API Entrypoints (v1 Endpoints)

OmniRoute’s API surface includes OpenAI-, Anthropic-, and Gemini-compatible endpoints for chat and other request types. The chat handler is reached through the application’s API routing layer; the prior page identifies `src/app/api/v1/chat/completions/route.ts` as the chat-completions route. [src/app/api/v1/chat/completions/route.ts:113-114]()

For details, see [API Entrypoints (v1 Endpoints)](#2.1).

Sources: [src/app/api/v1/chat/completions/route.ts]()

## Chat Core Execution

The chat handler imports `handleChatCore` for core request processing. `chatCore.ts` brings together request setup, translation, streaming, non-streaming response handling, request logging, and other helpers; this page treats those as pipeline stages rather than detailing their individual gates. [src/sse/handlers/chatHelpers.ts:27-29]()[open-sse/handlers/chatCore.ts:12-13]()[open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:112-114]()[open-sse/handlers/chatCore.ts:123-139]()

For details, see [Chat Core Execution](#2.2).

Sources: [src/sse/handlers/chatHelpers.ts](), [open-sse/handlers/chatCore.ts]()

## Combos & Auto-Routing

The chat handler imports `handleComboChat` from `open-sse/services/combo.ts`. That service supports multiple routing strategies and connects target resolution, auto-routing, and attempt execution; individual strategy and retry behavior are outside this overview. [src/sse/handlers/chat.ts:56-59]()[open-sse/services/combo.ts:1-5]()[open-sse/services/combo.ts:143-169]()

For details, see [Combos & Auto-Routing](#2.3).

Sources: [src/sse/handlers/chat.ts](), [open-sse/services/combo.ts]()

## Resilience: Breakers, Cooldowns & Quotas

Resilience mechanisms interact with routing and provider availability: the combo service imports circuit-breaker and quota-preflight components, while `accountFallback.ts` imports breaker management, resilience settings, and 429 classification. Together, these modules provide the surrounding infrastructure for handling failures and availability signals during routing. [open-sse/services/combo.ts:36-40]()[open-sse/services/accountFallback.ts:34-53]()

For details, see [Resilience: Breakers, Cooldowns & Quotas](#2.4).

Sources: [open-sse/services/combo.ts](), [open-sse/services/accountFallback.ts]()

## Streaming & SSE Pipeline

The chat core imports `runStreamingResponse` and `runStreamingTail` as streaming-related components, alongside a stream controller and stream-failure finalization utilities. Streaming is one response path; non-streaming response handling is imported separately. [open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:119-120]()[open-sse/handlers/chatCore.ts:138-139]()

For details, see [Streaming & SSE Pipeline](#2.5).

Sources: [open-sse/handlers/chatCore.ts]()

## Protocol Translators

The chat core imports `translateRequest` and format definitions from the translator layer. The translator sits between request handling and provider execution; protocol-specific conversions and compatibility behavior are covered in the child page. [open-sse/handlers/chatCore.ts:112-116]()

For details, see [Protocol Translators](#2.6).

Sources: [open-sse/handlers/chatCore.ts]()

## Request Pipeline Flow

The diagram connects the user-visible request journey to the handler and service names in the codebase. The chat handler imports `handleChatCore` and `handleComboChat`; the chat core imports translation and streaming helpers. [src/sse/handlers/chatHelpers.ts:27-29]()[src/sse/handlers/chat.ts:56-59]()[open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:112-114]()

**Diagram: High-Level Request Flow**

```mermaid
graph TD
    Client["Client chat request"] --> API["v1 API route"]
    API --> ChatHandler["src/sse/handlers/chat.ts"]
    ChatHandler --> ChatCore["open-sse/handlers/chatCore.ts"]
    ChatCore --> Translation["translateRequest"]
    ChatHandler --> Combo["open-sse/services/combo.ts"]
    Combo --> Resilience["open-sse/services/accountFallback.ts"]
    Combo --> Upstream["Provider executor and upstream"]
    Upstream --> ChatCore
    ChatCore --> Streaming["runStreamingResponse"]
    ChatCore --> NonStreaming["runNonStreamingResponse"]
    Streaming --> ClientResponse["Client response"]
    NonStreaming --> ClientResponse
```

Sources: [src/sse/handlers/chatHelpers.ts](), [src/sse/handlers/chat.ts](), [open-sse/handlers/chatCore.ts](), [open-sse/services/combo.ts](), [open-sse/services/accountFallback.ts]()

## Core Components and Their Interactions

This diagram maps pipeline concepts to code entities. The handler imports combo routing and turn-execution context; the chat core imports request setup, translation, provider-request execution, and response handlers. [src/sse/handlers/chat.ts:56-66]()[open-sse/handlers/chatCore.ts:12-13]()[open-sse/handlers/chatCore.ts:112-114]()[open-sse/handlers/chatCore.ts:137-139]()

**Diagram: Pipeline Concepts Mapped to Code Entities**

```mermaid
graph LR
    Request["HTTP chat request"] --> Entry["src/sse/handlers/chat.ts"]
    Entry --> Core["handleChatCore"]
    Core --> Setup["resolveChatCoreRequestSetup"]
    Core --> Translate["translateRequest"]
    Entry --> Routing["handleComboChat"]
    Routing --> Candidates["scoreAutoTargets"]
    Routing --> Attempts["dispatchWithCooldownRetry"]
    Attempts --> Attempt["executeTargetAttempt"]
    Attempt --> Fallback["open-sse/services/accountFallback.ts"]
    Attempt --> Execute["executeProviderRequestLeaf"]
    Execute --> Provider["Provider executor"]
    Provider --> Stream["runStreamingResponse"]
    Provider --> Parse["runNonStreamingResponse"]
    Stream --> Response["HTTP response"]
    Parse --> Response
```

Sources: [src/sse/handlers/chat.ts](), [open-sse/handlers/chatCore.ts](), [open-sse/services/combo.ts](), [open-sse/services/combo/executeTargetAttempt.ts](), [open-sse/services/accountFallback.ts]()

---

# Page: API Entrypoints (v1 Endpoints)

# API Entrypoints (v1 Endpoints)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/18774-early-keepalive-terminal-error-event.md](changelog.d/fixes/18774-early-keepalive-terminal-error-event.md)
- [changelog.d/fixes/19035-anthropic-messages-correlation-id.md](changelog.d/fixes/19035-anthropic-messages-correlation-id.md)
- [changelog.d/fixes/19291-muse-alias-every-function.md](changelog.d/fixes/19291-muse-alias-every-function.md)
- [changelog.d/fixes/19574-bare-model-provider-failover.md](changelog.d/fixes/19574-bare-model-provider-failover.md)
- [changelog.d/fixes/live-test-mark-trust.md](changelog.d/fixes/live-test-mark-trust.md)
- [docs/OMNIROUTE_PROVIDER_FAILOVER.md](docs/OMNIROUTE_PROVIDER_FAILOVER.md)
- [docs/reference/API_REFERENCE.md](docs/reference/API_REFERENCE.md)
- [open-sse/config/searchRegistry.ts](open-sse/config/searchRegistry.ts)
- [open-sse/executors/firecrawl-fetch.ts](open-sse/executors/firecrawl-fetch.ts)
- [open-sse/executors/museToolNameAliases.ts](open-sse/executors/museToolNameAliases.ts)
- [open-sse/handlers/search.ts](open-sse/handlers/search.ts)
- [open-sse/handlers/search/firecrawlSearch.ts](open-sse/handlers/search/firecrawlSearch.ts)
- [open-sse/handlers/search/providerOptionsPassthrough.ts](open-sse/handlers/search/providerOptionsPassthrough.ts)
- [open-sse/handlers/search/reportedCost.ts](open-sse/handlers/search/reportedCost.ts)
- [open-sse/handlers/search/searchProxy.ts](open-sse/handlers/search/searchProxy.ts)
- [open-sse/services/model.ts](open-sse/services/model.ts)
- [open-sse/services/usage/firecrawl.ts](open-sse/services/usage/firecrawl.ts)
- [open-sse/translator/helpers/responsesToolNameRestore.ts](open-sse/translator/helpers/responsesToolNameRestore.ts)
- [open-sse/utils/codexPublicError.ts](open-sse/utils/codexPublicError.ts)
- [open-sse/utils/earlyStreamKeepalive.ts](open-sse/utils/earlyStreamKeepalive.ts)
- [open-sse/utils/passthroughTailProcessor.ts](open-sse/utils/passthroughTailProcessor.ts)
- [open-sse/utils/responsesKeepaliveFrame.ts](open-sse/utils/responsesKeepaliveFrame.ts)
- [open-sse/utils/responsesSequence.ts](open-sse/utils/responsesSequence.ts)
- [open-sse/utils/selfHop.ts](open-sse/utils/selfHop.ts)
- [open-sse/utils/sseHeartbeat.ts](open-sse/utils/sseHeartbeat.ts)
- [src/app/api/internal/codex-responses-ws/modelResolution.ts](src/app/api/internal/codex-responses-ws/modelResolution.ts)
- [src/app/api/search/providers/route.ts](src/app/api/search/providers/route.ts)
- [src/app/api/usage/call-logs/[id]/route.ts](src/app/api/usage/call-logs/[id]/route.ts)
- [src/app/api/v1/antigravity/route.ts](src/app/api/v1/antigravity/route.ts)
- [src/app/api/v1/api/chat/route.ts](src/app/api/v1/api/chat/route.ts)
- [src/app/api/v1/chat/completions/route.ts](src/app/api/v1/chat/completions/route.ts)
- [src/app/api/v1/completions/route.ts](src/app/api/v1/completions/route.ts)
- [src/app/api/v1/messages/route.ts](src/app/api/v1/messages/route.ts)
- [src/app/api/v1/providers/[provider]/chat/completions/route.ts](src/app/api/v1/providers/[provider]/chat/completions/route.ts)
- [src/app/api/v1/responses/[...path]/route.ts](src/app/api/v1/responses/[...path]/route.ts)
- [src/app/api/v1/responses/route.ts](src/app/api/v1/responses/route.ts)
- [src/app/api/v1/search/route.ts](src/app/api/v1/search/route.ts)
- [src/app/api/v1beta/models/[...path]/route.ts](src/app/api/v1beta/models/[...path]/route.ts)
- [src/lib/modelAliasResolver.ts](src/lib/modelAliasResolver.ts)
- [src/lib/modelAliasSeed.ts](src/lib/modelAliasSeed.ts)
- [src/lib/resilience/failureClassification.ts](src/lib/resilience/failureClassification.ts)
- [src/lib/routing/adaptiveRouting.ts](src/lib/routing/adaptiveRouting.ts)
- [src/lib/search/executeWebSearch.ts](src/lib/search/executeWebSearch.ts)
- [src/lib/usage/internalUsageCommand.ts](src/lib/usage/internalUsageCommand.ts)
- [src/shared/constants/providers/apikey/specialty-media.ts](src/shared/constants/providers/apikey/specialty-media.ts)
- [src/shared/constants/providers/search.ts](src/shared/constants/providers/search.ts)
- [src/shared/middleware/chatAdmissionRelease.ts](src/shared/middleware/chatAdmissionRelease.ts)
- [src/shared/middleware/withChatAdmission.ts](src/shared/middleware/withChatAdmission.ts)
- [src/shared/validation/schemas/apiV1.ts](src/shared/validation/schemas/apiV1.ts)
- [src/sse/handlers/chat/clientRawRequest.ts](src/sse/handlers/chat/clientRawRequest.ts)
- [src/sse/handlers/chat/museOwnership.ts](src/sse/handlers/chat/museOwnership.ts)
- [src/sse/handlers/chat/providerBoundResponse.ts](src/sse/handlers/chat/providerBoundResponse.ts)
- [src/sse/handlers/chat/providerFailover.ts](src/sse/handlers/chat/providerFailover.ts)
- [src/sse/services/model.ts](src/sse/services/model.ts)
- [src/sse/services/museSessionOwnership.ts](src/sse/services/museSessionOwnership.ts)
- [tests/e2e/system-failover.test.ts](tests/e2e/system-failover.test.ts)
- [tests/fixtures/codex-response-failed-boundary.fixture.ts](tests/fixtures/codex-response-failed-boundary.fixture.ts)
- [tests/integration/live-gemini-agentic-loop.test.ts](tests/integration/live-gemini-agentic-loop.test.ts)
- [tests/integration/search-providers-catalog.test.ts](tests/integration/search-providers-catalog.test.ts)
- [tests/unit/admission-rejection-withchat.test.ts](tests/unit/admission-rejection-withchat.test.ts)
- [tests/unit/anthropic-messages-correlation.test.ts](tests/unit/anthropic-messages-correlation.test.ts)
- [tests/unit/anysearch-search-provider.test.ts](tests/unit/anysearch-search-provider.test.ts)
- [tests/unit/auth-log-account-id-redaction-10539.test.ts](tests/unit/auth-log-account-id-redaction-10539.test.ts)
- [tests/unit/authz/handler-auth-bypass.test.ts](tests/unit/authz/handler-auth-bypass.test.ts)
- [tests/unit/chat-admission-abandoned-stream-lease.test.ts](tests/unit/chat-admission-abandoned-stream-lease.test.ts)
- [tests/unit/chat-admission-pending-handler-abort-14456.test.ts](tests/unit/chat-admission-pending-handler-abort-14456.test.ts)
- [tests/unit/chat-combo-live-test.test.ts](tests/unit/chat-combo-live-test.test.ts)
- [tests/unit/chat-keepalive-no-choice.test.ts](tests/unit/chat-keepalive-no-choice.test.ts)
- [tests/unit/codex-response-failed-boundary.test.ts](tests/unit/codex-response-failed-boundary.test.ts)
- [tests/unit/codex-responses-ws-model-resolution.test.ts](tests/unit/codex-responses-ws-model-resolution.test.ts)
- [tests/unit/codex-ws-http-fallback.test.ts](tests/unit/codex-ws-http-fallback.test.ts)
- [tests/unit/early-sse-route-intent.test.ts](tests/unit/early-sse-route-intent.test.ts)
- [tests/unit/early-stream-keepalive.test.ts](tests/unit/early-stream-keepalive.test.ts)
- [tests/unit/early-stream-midstream-failure-17292.test.ts](tests/unit/early-stream-midstream-failure-17292.test.ts)
- [tests/unit/firecrawl-quota-fetcher.test.ts](tests/unit/firecrawl-quota-fetcher.test.ts)
- [tests/unit/firecrawl-search-ssrf-guard.test.ts](tests/unit/firecrawl-search-ssrf-guard.test.ts)
- [tests/unit/hard-session-lease-bypass-inventory.test.ts](tests/unit/hard-session-lease-bypass-inventory.test.ts)
- [tests/unit/model-alias-seed-fallback.test.ts](tests/unit/model-alias-seed-fallback.test.ts)
- [tests/unit/muse-code-tool-name-aliases-18600.test.ts](tests/unit/muse-code-tool-name-aliases-18600.test.ts)
- [tests/unit/muse-owner-rate-limit-429.test.ts](tests/unit/muse-owner-rate-limit-429.test.ts)
- [tests/unit/muse-session-ownership.test.ts](tests/unit/muse-session-ownership.test.ts)
- [tests/unit/muse-session-pinned-reference-adoption.test.ts](tests/unit/muse-session-pinned-reference-adoption.test.ts)
- [tests/unit/parallel-web-provider.test.ts](tests/unit/parallel-web-provider.test.ts)
- [tests/unit/quota-combos-custom-and-synced.test.ts](tests/unit/quota-combos-custom-and-synced.test.ts)
- [tests/unit/quota-telemetry-adaptive-routing.test.ts](tests/unit/quota-telemetry-adaptive-routing.test.ts)
- [tests/unit/responses-combo-resolution-3227.test.ts](tests/unit/responses-combo-resolution-3227.test.ts)
- [tests/unit/responses-keepalive-spec-valid-17825.test.ts](tests/unit/responses-keepalive-spec-valid-17825.test.ts)
- [tests/unit/responses-parse-once-4041.test.ts](tests/unit/responses-parse-once-4041.test.ts)
- [tests/unit/responses-route-early-keepalive-wiring.test.ts](tests/unit/responses-route-early-keepalive-wiring.test.ts)
- [tests/unit/responses-synthetic-frame-ids-15202.test.ts](tests/unit/responses-synthetic-frame-ids-15202.test.ts)
- [tests/unit/search-exa-cost.test.ts](tests/unit/search-exa-cost.test.ts)
- [tests/unit/search-exa-lite.test.ts](tests/unit/search-exa-lite.test.ts)
- [tests/unit/search-exa-tavily-provider-options.test.ts](tests/unit/search-exa-tavily-provider-options.test.ts)
- [tests/unit/search-firecrawl-cost.test.ts](tests/unit/search-firecrawl-cost.test.ts)
- [tests/unit/search-handler-extended.test.ts](tests/unit/search-handler-extended.test.ts)
- [tests/unit/search-proxy-upstream-status.test.ts](tests/unit/search-proxy-upstream-status.test.ts)
- [tests/unit/search-quota-breaker.test.ts](tests/unit/search-quota-breaker.test.ts)
- [tests/unit/search-registry.test.ts](tests/unit/search-registry.test.ts)
- [tests/unit/search-route.test.ts](tests/unit/search-route.test.ts)
- [tests/unit/search-success-clears-connection-error.test.ts](tests/unit/search-success-clears-connection-error.test.ts)
- [tests/unit/search-tavily-cost.test.ts](tests/unit/search-tavily-cost.test.ts)
- [tests/unit/self-hop-token-module-copies.test.ts](tests/unit/self-hop-token-module-copies.test.ts)
- [tests/unit/sse-comments-default-10524.test.ts](tests/unit/sse-comments-default-10524.test.ts)
- [tests/unit/sse-comments-optout-9305.test.ts](tests/unit/sse-comments-optout-9305.test.ts)
- [tests/unit/sse-heartbeat-integration.test.ts](tests/unit/sse-heartbeat-integration.test.ts)
- [tests/unit/sse-heartbeat.test.ts](tests/unit/sse-heartbeat.test.ts)
- [tests/unit/sseHeartbeat.test.ts](tests/unit/sseHeartbeat.test.ts)
- [tests/unit/synced-effort-suffix-learned-validation.test.ts](tests/unit/synced-effort-suffix-learned-validation.test.ts)
- [tests/unit/usage-command-json-format.test.ts](tests/unit/usage-command-json-format.test.ts)

</details>



## Purpose and scope

OmniRoute exposes a public `/v1` API surface and documents `/v1/chat/completions` as an OpenAI-compatible request format. This page covers the supplied implementation details for chat completions, Responses, search, session admission, and streaming keepalives. Other modality and compatibility routes are inventoried where the supplied files establish their existence; their detailed handler behavior is not available in the supplied excerpts. [docs/reference/API_REFERENCE.md:11-16]() [docs/reference/API_REFERENCE.md:54-68]() [tests/unit/hard-session-lease-bypass-inventory.test.ts:57-89]()

Sources: `docs/reference/API_REFERENCE.md`, `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Chat Completions (`/v1/chat/completions`)

`POST /v1/chat/completions` accepts an OpenAI chat-completions-style JSON body with a `model`, `messages`, and optional `stream` field. [docs/reference/API_REFERENCE.md:54-68]()

The route’s `POST` handler initializes translator support, independently enforces client API authentication, rejects non-JSON content types, and uses chat admission controls before deeper request handling. It resolves a session ID and passes it to `admitChatRequest`; a denied admission returns the admission response. The route also defines a deliberately permissive `chatCompletionsRouteShapeSchema`: it checks the outer request shape while retaining additional fields for downstream handling. [src/app/api/v1/chat/completions/route.ts:67-78]() [src/app/api/v1/chat/completions/route.ts:84-104]() [src/app/api/v1/chat/completions/route.ts:113-150]()

After admission, the route proceeds through request parsing and subsequent routing/handling logic. The supplied excerpt identifies `handleChat` as the handler imported by the route and includes Bifrost routing dependencies, but does not include the later handler body; the detailed dispatch conditions are therefore not described here. [src/app/api/v1/chat/completions/route.ts:1-4]() [src/app/api/v1/chat/completions/route.ts:48-59]()

### Custom headers

The API reference excerpt explicitly documents `X-OmniRoute-No-Cache` and `x-omniroute-no-memory` as request headers for chat completions. [docs/reference/API_REFERENCE.md:70-75]()

| Header | Documented behavior |
|---|---|
| `X-OmniRoute-No-Cache` | Set to `true` to bypass cache. [docs/reference/API_REFERENCE.md:70-75]() |
| `x-omniroute-no-memory` | Set to `true` to skip memory and skills injection for the request. [docs/reference/API_REFERENCE.md:70-75]() |

Sources: `docs/reference/API_REFERENCE.md`, `src/app/api/v1/chat/completions/route.ts`

### Chat Completions Request Flow

**Diagram: route-level chat request flow**

```mermaid
flowchart TD
    Client["Client"] --> Post["POST /v1/chat/completions"]
    Post --> Init["ensureInitialized"]
    Init --> Auth["enforceClientApiRouteAuth"]
    Auth --> ContentType["application/json check"]
    ContentType --> Session["resolveSessionId"]
    Session --> Admission["admitChatRequest"]
    Admission --> Shape["chatCompletionsRouteShapeSchema"]
    Shape --> Handler["handleChat"]
    Handler --> Result["HTTP response"]
    Auth -->|rejected| AuthError["Authentication response"]
    ContentType -->|invalid| TypeError["415 response"]
    Admission -->|denied| AdmissionError["Admission response"]
```

Sources: `src/app/api/v1/chat/completions/route.ts:67-78`, `src/app/api/v1/chat/completions/route.ts:84-104`, `src/app/api/v1/chat/completions/route.ts:113-150`

### Model alias and model resolution context

The application-side model service imports `parseModel` and related catalog functions from `@omniroute/open-sse/services/model.ts`. Its `getCombinedModelAliases()` combines synced auto-aliases, database aliases, settings aliases, and wildcard aliases; settings aliases override database aliases, and wildcard entries are merged last. [src/sse/services/model.ts:12-20]() [src/sse/services/model.ts:67-104]()

The shared model service maintains a reverse index from catalog model IDs and aliases to provider IDs, and exposes `isKnownCatalogModelId()` for checking whether an ID is present in that catalog index. [open-sse/services/model.ts:60-88]()

**Diagram: model names and code entities**

```mermaid
flowchart LR
    RequestModel["Request model string"] --> AppAliases["getCombinedModelAliases"]
    AppAliases --> AutoAliases["getSyncedAutoAliases"]
    AppAliases --> DbAliases["getModelAliases"]
    AppAliases --> SettingsAliases["settings.modelAliases"]
    AppAliases --> Wildcards["settings.wildcardAliases"]
    RequestModel --> ParseModel["parseModel"]
    ParseModel --> CatalogIndex["MODEL_TO_PROVIDERS"]
    CatalogIndex --> KnownCheck["isKnownCatalogModelId"]
```

Sources: `src/sse/services/model.ts:12-20`, `src/sse/services/model.ts:67-104`, `open-sse/services/model.ts:60-88`

## OpenAI Responses API (`/v1/responses`)

The `/v1/responses` route describes itself as an OpenAI Responses API endpoint delegated to the unified chat handler, with the format auto-detected. Its route-level comment says it does not call `initTranslators()` directly: translator initialization is handled on the Open SSE side. [src/app/api/v1/responses/route.ts:38-45]() [src/app/api/v1/responses/route.ts:108-111]()

`postHandler` independently enforces client API authentication, resolves a session ID, and calls `admitChatRequest`. It parses the request JSON and checks that the body is an object before continuing. [src/app/api/v1/responses/route.ts:122-168]()

The exported `withCodexPreferredModel()` uses `resolveResponsesApiModel()` with `getModelInfo` and `getComboForModel`; when the resolver reports a change, the function constructs a request with the rewritten model. [src/app/api/v1/responses/route.ts:60-105]()

`buildRequestKeepaliveFrame()` selects the configured Responses transport keepalive frame when that feature is enabled; otherwise, it builds a `response.in_progress` frame using the request model when available. [src/app/api/v1/responses/route.ts:108-120]()

Sources: `src/app/api/v1/responses/route.ts`

## Early Stream Keepalive

`withEarlyStreamKeepalive` is designed to keep clients connected while a handler waits for upstream output. If the handler resolves within the threshold, the response is returned as-is. If it remains pending beyond the threshold, the wrapper opens a `200 text/event-stream` response, emits keepalive frames, and forwards the handler’s response body once available. If the handler fails after the stream has opened, the failure is sent in-band because the HTTP status can no longer be changed. [open-sse/utils/earlyStreamKeepalive.ts:10-31]()

The keepalive frame is protocol-sensitive. The utility defines an OpenAI chat chunk, an Anthropic `event: ping`, and separate OpenAI Chat Completions and Responses error frames. The Anthropic ping is a named SSE event; the OpenAI error frames use `data:` payloads rather than an `event:` field. [open-sse/utils/earlyStreamKeepalive.ts:45-62]() [open-sse/utils/earlyStreamKeepalive.ts:78-109]()

The mid-stream heartbeat utility selects a heartbeat shape by response format: `claude` maps to an Anthropic ping, `openai` to an OpenAI chunk, and `openai-responses` to a Responses in-progress event. Its default shape is an SSE comment; comment-shaped heartbeats are disabled unless `OMNIROUTE_SSE_COMMENTS` is enabled. [open-sse/utils/sseHeartbeat.ts:45-68]() [open-sse/utils/sseHeartbeat.ts:105-119]()

**Diagram: keepalive selection by response format**

```mermaid
flowchart TD
    Format["clientResponseFormat"] --> Shape["shapeForClientFormat"]
    Shape --> Claude["claude"]
    Shape --> OpenAI["openai"]
    Shape --> Responses["openai-responses"]
    Shape --> Default["default"]
    Claude --> Ping["ANTHROPIC_PING_FRAME"]
    OpenAI --> Chunk["OPENAI_KEEPALIVE_FRAME"]
    Responses --> InProgress["OPENAI_RESPONSES_IN_PROGRESS_FRAME"]
    Default --> Comment["COMMENT heartbeat"]
    Comment --> Gate["sseCommentsEnabled"]
```

Sources: `open-sse/utils/earlyStreamKeepalive.ts:45-62`, `open-sse/utils/sseHeartbeat.ts:45-68`, `open-sse/utils/sseHeartbeat.ts:105-119`

Sources: `open-sse/utils/earlyStreamKeepalive.ts`, `open-sse/utils/sseHeartbeat.ts`

## Embeddings (`/v1/embeddings`)

The supplied inventory identifies the local embeddings service and a provider-specific embeddings route. It also records credential-resolution sites in `src/lib/embeddings/service.ts`; the detailed route and service implementations are not included in the supplied excerpts, so this page does not assert their request or response behavior. [tests/unit/hard-session-lease-bypass-inventory.test.ts:80-102]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Image Generation (`/v1/images/generations`)

The supplied inventory identifies `/v1/images/generations` and a provider-specific image-generation route. It records credential-resolution sites in the generation route, but does not provide the route implementation needed to describe validation, dispatch, or response normalization. [tests/unit/hard-session-lease-bypass-inventory.test.ts:71-82]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Image Edits (`/v1/images/edits`)

The supplied inventory identifies `/v1/images/edits` and notes provider-specific credential-resolution branches in its route. The implementation details for input parsing, provider dispatch, and result formatting are not present in the supplied file excerpts. [tests/unit/hard-session-lease-bypass-inventory.test.ts:62-71]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Search (`/v1/search`)

The `/v1/search` route exposes `GET` and `POST` handlers. `GET` reads settings, obtains the available search providers, and returns a list containing provider IDs, names, and supported search types. [src/app/api/v1/search/route.ts:59-86]()

For `POST`, the route parses JSON, validates the body with `v1SearchSchema`, normalizes the `x_search` provider alias, applies API-key policy, and resolves credentials within the caller’s allowed connection scope. It then imports and calls `handleSearch`; the supplied route excerpt also shows cache-related, usage-cost, rate-limit, and logging dependencies. [src/app/api/v1/search/route.ts:1-50]() [src/app/api/v1/search/route.ts:91-154]() [src/app/api/v1/search/route.ts:168-190]()

`handleSearch` is the shared search handler. Its documented request options include `query`, optional `provider`, `max_results`, and `search_type`; its normalized result shape includes provider, query, results, answer, usage, metrics, and errors. [open-sse/handlers/search.ts:3-21]() [open-sse/handlers/search.ts:60-97]()

`SEARCH_PROVIDERS` defines search-provider configuration separately from LLM model catalogs: the registry describes search providers as providers without a model list, with configuration fields including authentication type, cost, supported search types, result limits, timeout, and cache TTL. [open-sse/config/searchRegistry.ts:1-29]() [open-sse/config/searchRegistry.ts:77-107]()

**Diagram: search route to provider handler**

```mermaid
flowchart TD
    Client["Client"] --> Route["src/app/api/v1/search/route.ts"]
    Route --> Parse["request.json"]
    Parse --> Validate["v1SearchSchema"]
    Validate --> Policy["enforceApiKeyPolicy"]
    Policy --> Scope["resolveSearchCredentials"]
    Scope --> Handler["handleSearch"]
    Handler --> Registry["SEARCH_PROVIDERS"]
    Registry --> Upstream["Search provider"]
    Upstream --> Result["SearchResponse"]
```

Sources: `src/app/api/v1/search/route.ts:1-50`, `src/app/api/v1/search/route.ts:91-154`, `src/app/api/v1/search/route.ts:168-190`, `open-sse/handlers/search.ts:3-21`, `open-sse/handlers/search.ts:60-97`, `open-sse/config/searchRegistry.ts:1-29`, `open-sse/config/searchRegistry.ts:77-107`

Sources: `src/app/api/v1/search/route.ts`, `open-sse/handlers/search.ts`, `open-sse/config/searchRegistry.ts`

## Rerank (`/v1/rerank`)

The supplied inventory identifies `/v1/rerank` and records credential-resolution sites in its route. The rerank handler and registry implementation are not included in the supplied excerpts, so this page does not detail provider selection or output formatting. [tests/unit/hard-session-lease-bypass-inventory.test.ts:80-83]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Models (`/v1/models`)

The API reference identifies `/v1/models` as the public model-listing endpoint. The supplied excerpts do not include its route implementation, so catalog aggregation and filtering behavior are not described here. [docs/reference/API_REFERENCE.md:20-28]()

Sources: `docs/reference/API_REFERENCE.md`

## Audio Endpoints

The supplied inventory identifies speech synthesis, transcription, and translation routes under `/v1/audio`. It lists credential-resolution sites for each route but does not include their handler implementations. [tests/unit/hard-session-lease-bypass-inventory.test.ts:57-60]()

### Transcriptions (`/v1/audio/transcriptions`)

The route is present in the supplied inventory; its request parsing and dispatch implementation are not shown. [tests/unit/hard-session-lease-bypass-inventory.test.ts:57-60]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

### Translations (`/v1/audio/translations`)

The route is present in the supplied inventory; its request parsing and dispatch implementation are not shown. [tests/unit/hard-session-lease-bypass-inventory.test.ts:57-60]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

### Speech (`/v1/audio/speech`)

The route is present in the supplied inventory; its request parsing and dispatch implementation are not shown. [tests/unit/hard-session-lease-bypass-inventory.test.ts:57-60]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Video Generation (`/v1/videos/generations`)

The supplied inventory identifies `/v1/videos/generations` and records credential-resolution sites. The route implementation is not included in the supplied excerpts. [tests/unit/hard-session-lease-bypass-inventory.test.ts:85-86]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Music Generation (`/v1/music/generations`)

The supplied inventory identifies `/v1/music/generations` and records a credential-resolution site. The route implementation is not included in the supplied excerpts. [tests/unit/hard-session-lease-bypass-inventory.test.ts:76-79]()

Sources: `tests/unit/hard-session-lease-bypass-inventory.test.ts`

## Session Leases and Keepalive/Heartbeat

Chat completions and Responses both resolve a session ID and use `admitChatRequest` as part of route-level admission. The chat completions route imports `releaseChatAdmissionAfterHandler` and `releaseChatAdmissionWhenDone`; the Responses route imports the same release functions and wraps its response with `releaseChatAdmissionWhenDone`. [src/app/api/v1/chat/completions/route.ts:23-30]() [src/app/api/v1/chat/completions/route.ts:141-150]() [src/app/api/v1/responses/route.ts:12-19]() [src/app/api/v1/responses/route.ts:129-151]()

The supplied test inventory includes `src/app/api/v1/session-leases/route.ts` as a credential-resolution location. The route implementation itself is not included in the excerpts, so lease acquisition semantics beyond the chat admission flow are not specified here. [tests/unit/hard-session-lease-bypass-inventory.test.ts:84-86]()

For streaming, `withEarlyStreamKeepalive` provides an early-response path when a handler takes longer than the configured threshold. The separate heartbeat transform supports a default 15-second interval and selects protocol-appropriate heartbeat shapes; it avoids inserting a heartbeat into the middle of an SSE event by tracking event framing. [open-sse/utils/earlyStreamKeepalive.ts:17-31]() [open-sse/utils/sseHeartbeat.ts:20-23]() [open-sse/utils/sseHeartbeat.ts:56-68]() [open-sse/utils/sseHeartbeat.ts:121-149]()

Sources: `src/app/api/v1/chat/completions/route.ts`, `src/app/api/v1/responses/route.ts`, `tests/unit/hard-session-lease-bypass-inventory.test.ts`, `open-sse/utils/earlyStreamKeepalive.ts`, `open-sse/utils/sseHeartbeat.ts`

---

# Page: Chat Core Execution

# Chat Core Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/features/trusted-internal-upstream-start-timeout.md](changelog.d/features/trusted-internal-upstream-start-timeout.md)
- [changelog.d/fixes/18902-opencode-automatic-prefix-cache.md](changelog.d/fixes/18902-opencode-automatic-prefix-cache.md)
- [changelog.d/fixes/19034-nonstream-usage-billed-from-provider-leg.md](changelog.d/fixes/19034-nonstream-usage-billed-from-provider-leg.md)
- [changelog.d/fixes/19208-openai-strip-canonical-effort.md](changelog.d/fixes/19208-openai-strip-canonical-effort.md)
- [changelog.d/fixes/19243-gpt6-default-reasoning-sampling.md](changelog.d/fixes/19243-gpt6-default-reasoning-sampling.md)
- [changelog.d/fixes/19262-oauth-session-spread-priority.md](changelog.d/fixes/19262-oauth-session-spread-priority.md)
- [changelog.d/fixes/19425-claude-final-assistant-trim.md](changelog.d/fixes/19425-claude-final-assistant-trim.md)
- [changelog.d/fixes/19425-error-body-read-cap.md](changelog.d/fixes/19425-error-body-read-cap.md)
- [changelog.d/fixes/19425-rate-limit-retry-hint-bounded-read.md](changelog.d/fixes/19425-rate-limit-retry-hint-bounded-read.md)
- [changelog.d/fixes/19601-semantic-cache-length-stop.md](changelog.d/fixes/19601-semantic-cache-length-stop.md)
- [changelog.d/fixes/19601-semantic-cache-wire-format.md](changelog.d/fixes/19601-semantic-cache-wire-format.md)
- [changelog.d/fixes/19601-stream-length-finish-reason.md](changelog.d/fixes/19601-stream-length-finish-reason.md)
- [config/quality/complexity-baseline.json](config/quality/complexity-baseline.json)
- [config/quality/eslint-suppressions.json](config/quality/eslint-suppressions.json)
- [config/quality/file-size-baseline.json](config/quality/file-size-baseline.json)
- [config/quality/quality-baseline.json](config/quality/quality-baseline.json)
- [open-sse/executors/rateLimitIntraRetry.ts](open-sse/executors/rateLimitIntraRetry.ts)
- [open-sse/handlers/chatCore.ts](open-sse/handlers/chatCore.ts)
- [open-sse/handlers/chatCore/compressionCacheStats.ts](open-sse/handlers/chatCore/compressionCacheStats.ts)
- [open-sse/handlers/chatCore/executeProviderRequest.ts](open-sse/handlers/chatCore/executeProviderRequest.ts)
- [open-sse/handlers/chatCore/liveZoneCompression.ts](open-sse/handlers/chatCore/liveZoneCompression.ts)
- [open-sse/handlers/chatCore/nonStreamingClientTranslate.ts](open-sse/handlers/chatCore/nonStreamingClientTranslate.ts)
- [open-sse/handlers/chatCore/nonStreamingProviderLeg.ts](open-sse/handlers/chatCore/nonStreamingProviderLeg.ts)
- [open-sse/handlers/chatCore/nonStreamingResponse.ts](open-sse/handlers/chatCore/nonStreamingResponse.ts)
- [open-sse/handlers/chatCore/passthroughToolNames.ts](open-sse/handlers/chatCore/passthroughToolNames.ts)
- [open-sse/handlers/chatCore/providerExecutionPipeline.ts](open-sse/handlers/chatCore/providerExecutionPipeline.ts)
- [open-sse/handlers/chatCore/semanticCache.ts](open-sse/handlers/chatCore/semanticCache.ts)
- [open-sse/handlers/chatCore/semanticCacheStore.ts](open-sse/handlers/chatCore/semanticCacheStore.ts)
- [open-sse/handlers/chatCore/streamingResponse.ts](open-sse/handlers/chatCore/streamingResponse.ts)
- [open-sse/handlers/chatCore/streamingSemanticCacheStore.ts](open-sse/handlers/chatCore/streamingSemanticCacheStore.ts)
- [open-sse/handlers/chatCore/upstreamBody.ts](open-sse/handlers/chatCore/upstreamBody.ts)
- [open-sse/services/accountFallback.ts](open-sse/services/accountFallback.ts)
- [open-sse/services/assistantPrefill.ts](open-sse/services/assistantPrefill.ts)
- [open-sse/services/codexAccount/capacity429.ts](open-sse/services/codexAccount/capacity429.ts)
- [open-sse/services/combo.ts](open-sse/services/combo.ts)
- [open-sse/services/combo/attemptLoopTypes.ts](open-sse/services/combo/attemptLoopTypes.ts)
- [open-sse/services/combo/comboAttemptLoop.ts](open-sse/services/combo/comboAttemptLoop.ts)
- [open-sse/services/combo/comboCompatFallback.ts](open-sse/services/combo/comboCompatFallback.ts)
- [open-sse/services/combo/comboPredicates.ts](open-sse/services/combo/comboPredicates.ts)
- [open-sse/services/combo/dispatchPrelude.ts](open-sse/services/combo/dispatchPrelude.ts)
- [open-sse/services/combo/executeTargetAttempt.ts](open-sse/services/combo/executeTargetAttempt.ts)
- [open-sse/services/combo/executeTargetClassify.ts](open-sse/services/combo/executeTargetClassify.ts)
- [open-sse/services/combo/executeTargetGates.ts](open-sse/services/combo/executeTargetGates.ts)
- [open-sse/services/combo/roundRobinCombo.ts](open-sse/services/combo/roundRobinCombo.ts)
- [open-sse/services/combo/runtimeUnits.ts](open-sse/services/combo/runtimeUnits.ts)
- [open-sse/services/combo/types.ts](open-sse/services/combo/types.ts)
- [open-sse/services/compression/cachingAware.ts](open-sse/services/compression/cachingAware.ts)
- [open-sse/services/gpt5SamplingGuard.ts](open-sse/services/gpt5SamplingGuard.ts)
- [open-sse/services/payloadRules.ts](open-sse/services/payloadRules.ts)
- [open-sse/services/provider.ts](open-sse/services/provider.ts)
- [open-sse/services/specificityTypes.ts](open-sse/services/specificityTypes.ts)
- [open-sse/translator/helpers/openaiHelper.ts](open-sse/translator/helpers/openaiHelper.ts)
- [open-sse/translator/response/openai-responses/requestToolIdentity.ts](open-sse/translator/response/openai-responses/requestToolIdentity.ts)
- [open-sse/utils/streamErrorFormat.ts](open-sse/utils/streamErrorFormat.ts)
- [src/lib/semanticCache.ts](src/lib/semanticCache.ts)
- [src/lib/skills/toolLoopTypes.ts](src/lib/skills/toolLoopTypes.ts)
- [src/sse/handlers/chat.ts](src/sse/handlers/chat.ts)
- [src/sse/handlers/chatHelpers.ts](src/sse/handlers/chatHelpers.ts)
- [src/sse/services/auth.ts](src/sse/services/auth.ts)
- [src/sse/services/internalUpstreamStartTimeout.ts](src/sse/services/internalUpstreamStartTimeout.ts)
- [stryker.conf.json](stryker.conf.json)
- [tests/unit/account-fallback-service.test.ts](tests/unit/account-fallback-service.test.ts)
- [tests/unit/chat-helpers.test.ts](tests/unit/chat-helpers.test.ts)
- [tests/unit/chatcore-compression-cache-stats.test.ts](tests/unit/chatcore-compression-cache-stats.test.ts)
- [tests/unit/chatcore-semantic-cache-store.test.ts](tests/unit/chatcore-semantic-cache-store.test.ts)
- [tests/unit/chatcore-semantic-cache.test.ts](tests/unit/chatcore-semantic-cache.test.ts)
- [tests/unit/chatcore-streaming-cache-store.test.ts](tests/unit/chatcore-streaming-cache-store.test.ts)
- [tests/unit/chatcore-upstream-body.test.ts](tests/unit/chatcore-upstream-body.test.ts)
- [tests/unit/claude-final-assistant-whitespace-wire.test.ts](tests/unit/claude-final-assistant-whitespace-wire.test.ts)
- [tests/unit/claude-stream-error-type-5185.test.ts](tests/unit/claude-stream-error-type-5185.test.ts)
- [tests/unit/codex-overload-scope.test.ts](tests/unit/codex-overload-scope.test.ts)
- [tests/unit/codex-prompt-compression-passthrough.test.ts](tests/unit/codex-prompt-compression-passthrough.test.ts)
- [tests/unit/combo-context-overflow-compression-probe.test.ts](tests/unit/combo-context-overflow-compression-probe.test.ts)
- [tests/unit/combo-loop-safety-timer-cleanup.test.ts](tests/unit/combo-loop-safety-timer-cleanup.test.ts)
- [tests/unit/combo-pinned-connection-binding.test.ts](tests/unit/combo-pinned-connection-binding.test.ts)
- [tests/unit/combo-roundrobin-compat-fallback-6238.test.ts](tests/unit/combo-roundrobin-compat-fallback-6238.test.ts)
- [tests/unit/combo-transient-persisted-precedence.test.ts](tests/unit/combo-transient-persisted-precedence.test.ts)
- [tests/unit/combo/execute-target-attempt.test.ts](tests/unit/combo/execute-target-attempt.test.ts)
- [tests/unit/combo/execute-target-gates.test.ts](tests/unit/combo/execute-target-gates.test.ts)
- [tests/unit/combo/round-robin-combo.test.ts](tests/unit/combo/round-robin-combo.test.ts)
- [tests/unit/compression-cache-automatic-prefix-policy.test.ts](tests/unit/compression-cache-automatic-prefix-policy.test.ts)
- [tests/unit/compression/cache-aware-opencode-18787.test.ts](tests/unit/compression/cache-aware-opencode-18787.test.ts)
- [tests/unit/gpt5-sampling-guard.test.ts](tests/unit/gpt5-sampling-guard.test.ts)
- [tests/unit/gpt5-tools-reasoning-guard.test.ts](tests/unit/gpt5-tools-reasoning-guard.test.ts)
- [tests/unit/gpt6-luna-tools-reasoning-16440.test.ts](tests/unit/gpt6-luna-tools-reasoning-16440.test.ts)
- [tests/unit/issue-12996-responses-streaming-namespace-followup.test.ts](tests/unit/issue-12996-responses-streaming-namespace-followup.test.ts)
- [tests/unit/model-connid-prefix-normalization-6772.test.ts](tests/unit/model-connid-prefix-normalization-6772.test.ts)
- [tests/unit/non-streaming-client-translate.test.ts](tests/unit/non-streaming-client-translate.test.ts)
- [tests/unit/non-streaming-provider-leg.test.ts](tests/unit/non-streaming-provider-leg.test.ts)
- [tests/unit/nonstream-usage-billed-from-provider-leg.test.ts](tests/unit/nonstream-usage-billed-from-provider-leg.test.ts)
- [tests/unit/oauth-session-spread-priority.test.ts](tests/unit/oauth-session-spread-priority.test.ts)
- [tests/unit/openai-gpt56-responses-routing.test.ts](tests/unit/openai-gpt56-responses-routing.test.ts)
- [tests/unit/payload-rules-restart-persistence.test.ts](tests/unit/payload-rules-restart-persistence.test.ts)
- [tests/unit/payload-rules.test.ts](tests/unit/payload-rules.test.ts)
- [tests/unit/provider-execution-pipeline.test.ts](tests/unit/provider-execution-pipeline.test.ts)
- [tests/unit/provider-service.test.ts](tests/unit/provider-service.test.ts)
- [tests/unit/reactive-context-compaction-policy.test.mjs](tests/unit/reactive-context-compaction-policy.test.mjs)
- [tests/unit/repro-combo-persisted-cooldown-preskip.test.ts](tests/unit/repro-combo-persisted-cooldown-preskip.test.ts)
- [tests/unit/semantic-cache-hit-wire-format.test.ts](tests/unit/semantic-cache-hit-wire-format.test.ts)
- [tests/unit/semantic-cache-no-truncated-writes.test.ts](tests/unit/semantic-cache-no-truncated-writes.test.ts)
- [tests/unit/semantic-cache-request-controls.test.ts](tests/unit/semantic-cache-request-controls.test.ts)
- [tests/unit/semantic-cache.test.ts](tests/unit/semantic-cache.test.ts)
- [tests/unit/sse-auth.test.ts](tests/unit/sse-auth.test.ts)
- [tests/unit/stream-invalid-request-status.test.ts](tests/unit/stream-invalid-request-status.test.ts)
- [tests/unit/translator/openai-canonical-effort-strip-18912.test.ts](tests/unit/translator/openai-canonical-effort-strip-18912.test.ts)

</details>



This page details the `handleChatCore` function, which is central to processing chat requests within OmniRoute. It covers the request lifecycle from initial parsing and model resolution through pipeline gates, upstream timeouts, and logging of execution attempts. It also explains how tool identity is managed and how non-streaming responses are parsed.

Sources:
* [open-sse/handlers/chatCore.ts:1-143]()
* [src/sse/handlers/chat.ts:1-136]()
* [open-sse/services/combo.ts:1-166]()
* [open-sse/services/accountFallback.ts:1-173]()
* [open-sse/services/combo/comboPredicates.ts:1-136]()
* [src/sse/handlers/chatHelpers.ts:1-159]()
* [tests/unit/chatcore-translation-paths.test.ts:1-190]()
* [config/quality/file-size-baseline.json:1-13]()
* [config/quality/eslint-suppressions.json:1-266]()
* [config/quality/quality-baseline.json:1-100]()

## The `handleChatCore` Function

The `handleChatCore` function [open-sse/handlers/chatCore.ts:24]() is the primary entry point for processing chat requests after initial API entrypoint handling. It orchestrates a complex flow involving request translation, model selection, resilience mechanisms, and interaction with upstream providers. The function is designed to be highly modular, delegating specific tasks to numerous helper functions and services.

The `handleChatCore` function was historically a "god-file" that has undergone significant refactoring to improve maintainability and testability. This refactoring involved splitting its responsibilities into smaller, focused modules located under `open-sse/handlers/chatCore/` [config/quality/file-size-baseline.json:2]().

### Execution Flow Overview

The execution flow within `handleChatCore` can be broadly categorized into several stages:

1.  **Request Setup and Pre-processing**: Initial parsing, header resolution, and basic validation.
2.  **Model Resolution and Capability Matching**: Determining the target model and ensuring it meets request requirements.
3.  **Pipeline Gates**: Applying various checks and policies before dispatching to an upstream provider.
4.  **Request Translation**: Adapting the request format to the chosen upstream provider.
5.  **Combo Execution**: Handling routing, fallback, and resilience for multiple potential providers.
6.  **Upstream Interaction**: Executing the request against the selected provider.
7.  **Response Handling**: Processing the upstream response, including streaming and non-streaming scenarios.
8.  **Logging and Finalization**: Recording attempt details and cleaning up.

### `handleChatCore` High-Level Flow

```mermaid
graph TD
    A["API Entrypoint"] --> B{"handleChatCore"};
    B --> C["Request Setup & Pre-processing"];
    C --> D["Model Resolution & Capability Matching"];
    D --> E{"Pipeline Gates"};
    E -- Pass --> F["Request Translation"];
    F --> G["Combo Execution"];
    G --> H["Upstream Interaction"];
    H --> I{"Response Handling"};
    I --> J["Logging & Finalization"];
    J --> K["Client Response"];
    E -- Fail --> L["Error Response"];
    G -- Fail --> L;
    H -- Fail --> L;
    I -- Fail --> L;
```

Sources:
* [open-sse/handlers/chatCore.ts:1-143]()
* [config/quality/file-size-baseline.json:2]()

## Model Resolution

Model resolution is a critical step where OmniRoute determines which specific model and provider to use for a given chat request. This involves several considerations, including the requested model, available connections, and potential overrides.

The `resolveModelOrError` function [src/sse/handlers/chatHelpers.ts:121-126]() is responsible for this process. It takes the requested model string, the request body, endpoint path, and headers as input.

Key aspects of model resolution:
*   **Model Info Retrieval**: It first retrieves information about the requested model using `getModelInfoOrRetirementResponse` [src/sse/handlers/chatHelpers.ts:127](). This function also handles cases where a model might be retired.
*   **Source Format Detection**: The `detectFormatFromEndpoint` function [src/sse/handlers/chatHelpers:129]() identifies the format of the incoming request (e.g., OpenAI, Claude).
*   **Provider Overrides**: OmniRoute can transparently reroute requests for certain models to different providers, especially for models that are not natively supported by an OAuth pool. For example, if a caller requests `codex/deepseek-v4-pro`, it might be rerouted to the `deepseek` provider if an API key is configured [src/sse/handlers/chatHelpers:159]().
*   **Codex Native Responses**: Special handling exists for `gpt-5.5` models when the source format is `openai-responses` and the request is identified as a Codex native responses request [src/sse/handlers/chatHelpers:131-140](). If only a Codex account is active, `gpt-5.5` requests are routed to Codex [src/sse/handlers/chatHelpers:143-157]().

```mermaid
graph TD
    A["Client Request"] --> B{"resolveModelOrError"};
    B --> C["getModelInfoOrRetirementResponse"];
    C --> D{"Is model retired?"};
    D -- Yes --> E["Return Retirement Error"];
    D -- No --> F["detectFormatFromEndpoint"];
    F --> G{"Check for Codex Native Responses"};
    G -- Yes --> H["Reroute to Codex"];
    G -- No --> I{"Check for Codex-only active account"};
    I -- Yes --> J["Reroute to Codex"];
    I -- No --> K{"Check for non-OAuth model prefixes"};
    K -- Yes --> L["Reroute to canonical provider"];
    K -- No --> M["Return Resolved ModelInfo"];
    E --> Z["Error Response"];
    H --> M;
    J --> M;
    L --> M;
    M --> N["Continue Chat Core Execution"];
```

Sources:
* [src/sse/handlers/chatHelpers.ts:121-159]()

## Pipeline Gates

Before a request is dispatched to an upstream provider, it passes through a series of "pipeline gates." These gates enforce various policies, checks, and transformations to ensure the request is valid, compliant, and optimized. The `checkPipelineGates` function [src/sse/handlers/chat.ts:105]() is responsible for orchestrating these checks.

Examples of pipeline gates include:

*   **Resource Pressure Guard**: `checkResourcePressureGuard` [open-sse/handlers/chatCore.ts:94]() prevents the system from being overloaded by rejecting requests if resource limits are exceeded.
*   **Model Lifecycle Policy**: `checkLifecycle` [open-sse/handlers/chatCore.ts:31]() ensures the model is active and not retired or undergoing maintenance.
*   **Capability Fit**: `checkRequestCapabilityFit` [open-sse/handlers/chatCore.ts:138]() verifies that the requested model and provider can fulfill the capabilities required by the request (e.g., tool calling, specific message types).
*   **Tool Calling Support**: `checkToolCallingRequiredButUnsupported` [open-sse/handlers/chatCore.ts:127]() ensures that if tool calling is requested, the selected model/provider supports it.
*   **Semantic Cache**: `checkSemanticCache` [open-sse/handlers/chatCore.ts:30]() attempts to serve the response from a cache if enabled and a match is found.
*   **Idempotency Cache**: `checkIdempotencyCache` [open-sse/handlers/chatCore.ts:28]() prevents duplicate processing of identical requests.
*   **Reasoning Input Gate**: `isReasoningContinuationIncompatible` [open-sse/handlers/chatCore.ts:44]() checks for incompatibilities in reasoning continuations.
*   **Output Token Budget**: `enforceFinalOutputTokenBudget` [open-sse/handlers/chatCore.ts:38]() ensures the requested output tokens are within limits.

```mermaid
graph TD
    A["Resolved Model & Request"] --> B{"checkResourcePressureGuard"};
    B -- Pass --> C{"checkLifecycle"};
    C -- Pass --> D{"checkRequestCapabilityFit"};
    D -- Pass --> E{"checkToolCallingRequiredButUnsupported"};
    E -- Pass --> F{"checkSemanticCache"};
    F -- Cache Hit --> G["Return Cached Response"];
    F -- Cache Miss --> H{"checkIdempotencyCache"};
    H -- Idempotent Hit --> G;
    H -- New Request --> I{"isReasoningContinuationIncompatible"};
    I -- Pass --> J{"enforceFinalOutputTokenBudget"};
    J -- Pass --> K["Proceed to Request Translation"];
    B -- Fail --> L["Error: Resource Pressure"];
    C -- Fail --> M["Error: Model Lifecycle"];
    D -- Fail --> N["Error: Capability Mismatch"];
    E -- Fail --> O["Error: Tooling Unsupported"];
    I -- Fail --> P["Error: Reasoning Incompatible"];
    J -- Fail --> Q["Error: Output Budget Exceeded"];
    L --> R["Return Error"];
    M --> R;
    N --> R;
    O --> R;
    P --> R;
    Q --> R;
```

Sources:
* [open-sse/handlers/chatCore.ts:30-44]()
* [open-sse/handlers/chatCore.ts:94]()
* [open-sse/handlers/chatCore.ts:127]()
* [open-sse/handlers/chatCore.ts:138]()
* [src/sse/handlers/chat.ts:105]()

## Upstream Timeouts

OmniRoute implements robust timeout mechanisms to prevent requests from hanging indefinitely and to manage upstream provider unresponsiveness. These timeouts are crucial for maintaining system stability and providing timely feedback to clients.

The `resolveConnectionTimeoutMs` function [open-sse/services/combo.ts:49]() determines the appropriate timeout duration for a given connection. This timeout can be influenced by several factors:

*   **Model-specific timeouts**: `getModelTimeoutMs` [open-sse/services/combo.ts:25]() can define timeouts for specific models.
*   **Combo-specific timeouts**: `resolveComboTargetTimeoutMsForCombo` [open-sse/services/combo.ts:22]() allows combos to specify their own timeouts.
*   **Explicit Combo Target Timeout**: `hasExplicitComboTargetTimeout` [open-sse/services/combo.ts:23]() checks if a combo explicitly sets a timeout.
*   **Safety Timeouts**: A hard ceiling, `COMBO_LOOP_SAFETY_TIMEOUT_MS` [open-sse/services/combo/comboPredicates.ts:51](), is enforced to prevent indefinite waits, especially when `comboTimeoutMs` is set to 0 (unlimited). This safety timeout is 10 minutes.
*   **Safety Drain**: After a safety timeout, `COMBO_SAFETY_DRAIN_MS` [open-sse/services/combo/comboPredicates.ts:54]() (2 seconds) is allowed for in-flight targets to report errors before a final safety response is returned.

Timeouts are handled within the combo execution loop, where `buildTargetTimeoutRunner` [open-sse/services/combo.ts:15]() is used to manage the timeout for each attempt. If a timeout occurs, it can trigger fallback mechanisms to other providers or connections.

```mermaid
graph TD
    A["Start Combo Attempt"] --> B{"resolveConnectionTimeoutMs"};
    B --> C{"getModelTimeoutMs"};
    B --> D{"resolveComboTargetTimeoutMsForCombo"};
    B --> E{"hasExplicitComboTargetTimeout"};
    B --> F["Apply COMBO_LOOP_SAFETY_TIMEOUT_MS"];
    C --> G["Calculated Timeout"];
    D --> G;
    E --> G;
    F --> G;
    G --> H["Execute Request with Timeout"];
    H -- Timeout --> I["Trigger Fallback / Error"];
    H -- Success --> J["Process Response"];
```

Sources:
* [open-sse/services/combo.ts:15]()
* [open-sse/services/combo.ts:22-25]()
* [open-sse/services/combo.ts:49]()
* [open-sse/services/combo/comboPredicates.ts:51-54]()

## Attempt Logging

Detailed logging of each attempt to an upstream provider is crucial for debugging, monitoring, and understanding routing decisions. OmniRoute captures comprehensive information about each request and its execution.

The `createRequestLogger` [open-sse/handlers/chatCore.ts:115]() and `createPreparedRequestLogger` [open-sse/handlers/chatCore.ts:116]() functions are used to initialize logging contexts.

Key aspects of attempt logging:

*   **Request Logger**: Captures the initial client request details.
*   **Prepared Request Logger**: Records the details of the request as it is prepared for a specific upstream provider, including any transformations.
*   **Combo Decision Trace**: `startComboTrace` and `finishComboTrace` [open-sse/services/combo.ts:126-127]() record the decisions made by the combo routing engine, including which targets were considered, why some were skipped, and which one was ultimately chosen.
*   **Outcome Recording**: `recordConnectionOutcome` [src/sse/handlers/chatHelpers.ts:70]() logs the result of each connection attempt, including latency and success/failure status.
*   **Proxy Journal**: `logProxyJournal` [src/sse/handlers/chatHelpers.ts:67]() records details related to proxy usage for the request.
*   **Translation Events**: `logTranslationEvent` [src/sse/handlers/chatHelpers.ts:69]() captures information about request and response translations.
*   **Failure Aggregation**: `recordComboFailure` [open-sse/services/combo.ts:13]() tracks failures within the combo loop, which helps in making subsequent routing decisions.

This detailed logging allows for post-mortem analysis of request failures, performance bottlenecks, and unexpected routing behavior.

Sources:
* [open-sse/handlers/chatCore.ts:115-116]()
* [open-sse/services/combo.ts:13]()
* [open-sse/services/combo.ts:126-127]()
* [src/sse/handlers/chatHelpers.ts:67]()
* [src/sse/handlers/chatHelpers.ts:69-70]()

## Tool Identity

Tool identity refers to how OmniRoute handles and normalizes tool definitions and calls across different LLM providers, which often have varying schemas and conventions for tools.

*   **Normalization**: `normalizeOpenAICompatibleTools` [open-sse/handlers/chatCore.ts:9]() is used to convert tool definitions into a consistent format, typically OpenAI's tool schema, which acts as a common lingua franca.
*   **Function Tools Only**: `shouldNormalizeFunctionToolsOnly` [open-sse/handlers/chatCore.ts:10]() indicates whether only function-based tools should be normalized.
*   **Client Tool Names**: `collectPreConversionClientToolNames` [open-sse/handlers/chatCore.ts:63]() gathers the original tool names from the client request before any conversions take place. This is important for maintaining context and for potential debugging or logging.
*   **Custom Tool Names**: `collectCustomToolNamesForSourceFormat` [open-sse/handlers/chatCore.ts:108]() handles custom tool names specific to certain source formats, particularly for `openai-responses`.

This normalization ensures that tools defined by the client can be understood and executed by a wide range of upstream providers, even if their native tool formats differ.

Sources:
* [open-sse/handlers/chatCore.ts:9-10]()
* [open-sse/handlers/chatCore.ts:63]()
* [open-sse/handlers/chatCore.ts:108]()

## Non-Streaming Parse

For non-streaming chat requests, OmniRoute needs to parse the complete response from the upstream provider. This involves handling the raw HTTP response and extracting the relevant chat completion data.

The `runNonStreamingResponse` function [open-sse/handlers/chatCore.ts:129]() is responsible for this process. It takes the raw response from the upstream provider and transforms it into a standardized format that OmniRoute can then return to the client.

Key aspects of non-streaming parsing:

*   **Response Body Extraction**: The function reads the entire response body, typically as JSON.
*   **Error Handling**: It includes logic to detect and handle errors returned by the upstream provider, classifying them appropriately.
*   **Usage Normalization**: `normalizeUsage` [open-sse/handlers/chatCore.ts:113]() processes the usage statistics (e.g., token counts) provided by the upstream model into a consistent format for OmniRoute's internal tracking and billing.
*   **Model Echoing**: `echoModelInObject` [open-sse/handlers/chatCore.ts:125]() ensures that the model identifier is correctly reflected in the final response object.
*   **Sanitization**: `sanitizeChatRequestBody` [open-sse/handlers/chatCore.ts:43]() might be applied to the request body before sending, and similar sanitization might occur on the response to remove sensitive information.

The `buildOpenAIResponse` and `buildClaudeResponse` functions in the test suite [tests/unit/chatcore-translation-paths.test.ts:90-127]() and [tests/unit/chatcore-translation-paths.test.ts:128-190]() respectively, illustrate the expected structure of non-streaming responses from different providers that `runNonStreamingResponse` would parse.

Sources:
* [open-sse/handlers/chatCore.ts:43]()
* [open-sse/handlers/chatCore.ts:113]()
* [open-sse/handlers/chatCore.ts:125]()
* [open-sse/handlers/chatCore.ts:129]()
* [tests/unit/chatcore-translation-paths.test.ts:90-127]()
* [tests/unit/chatcore-translation-paths.test.ts:128-190]()

---

# Page: Combos & Auto-Routing

# Combos & Auto-Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/features/15420-loop-detection.md](changelog.d/features/15420-loop-detection.md)
- [changelog.d/features/15421-model-compaction.md](changelog.d/features/15421-model-compaction.md)
- [changelog.d/features/18394-session-ttl-env.md](changelog.d/features/18394-session-ttl-env.md)
- [changelog.d/features/18846-combo-builder-nadir-settings.md](changelog.d/features/18846-combo-builder-nadir-settings.md)
- [changelog.d/fixes/18942-codex-quota-timeout-failopen.md](changelog.d/fixes/18942-codex-quota-timeout-failopen.md)
- [changelog.d/fixes/19026-claude-refusal-terminal.md](changelog.d/fixes/19026-claude-refusal-terminal.md)
- [changelog.d/fixes/19171-prompt-cache-account-binding.md](changelog.d/fixes/19171-prompt-cache-account-binding.md)
- [changelog.d/fixes/19278-masked-200-content-exhaustion.md](changelog.d/fixes/19278-masked-200-content-exhaustion.md)
- [docs/diagrams/auto-combo-scoring.mmd](docs/diagrams/auto-combo-scoring.mmd)
- [docs/guides/FEATURES.md](docs/guides/FEATURES.md)
- [docs/routing/AUTO-COMBO.md](docs/routing/AUTO-COMBO.md)
- [docs/routing/EMPTY_TURNS.md](docs/routing/EMPTY_TURNS.md)
- [open-sse/config/providers/registry/cloudflare-playground/index.ts](open-sse/config/providers/registry/cloudflare-playground/index.ts)
- [open-sse/config/providers/registry/duckduckgo-web/index.ts](open-sse/config/providers/registry/duckduckgo-web/index.ts)
- [open-sse/config/providers/registry/uncloseai/index.ts](open-sse/config/providers/registry/uncloseai/index.ts)
- [open-sse/executors/duckduckgo-web.ts](open-sse/executors/duckduckgo-web.ts)
- [open-sse/executors/duckduckgo-web/models.ts](open-sse/executors/duckduckgo-web/models.ts)
- [open-sse/executors/pollinations.ts](open-sse/executors/pollinations.ts)
- [open-sse/handlers/chatCore/keyHealth.ts](open-sse/handlers/chatCore/keyHealth.ts)
- [open-sse/handlers/chatCore/memoryExtraction.ts](open-sse/handlers/chatCore/memoryExtraction.ts)
- [open-sse/handlers/chatCore/outputTokenBudget.ts](open-sse/handlers/chatCore/outputTokenBudget.ts)
- [open-sse/handlers/chatCore/rateLimitConnectionGuard.ts](open-sse/handlers/chatCore/rateLimitConnectionGuard.ts)
- [open-sse/services/agenticCompaction.ts](open-sse/services/agenticCompaction.ts)
- [open-sse/services/agenticLoopGuard.ts](open-sse/services/agenticLoopGuard.ts)
- [open-sse/services/agenticPipeline.ts](open-sse/services/agenticPipeline.ts)
- [open-sse/services/apiKeyRotator.ts](open-sse/services/apiKeyRotator.ts)
- [open-sse/services/autoCombo/__tests__/chaosEngine.test.ts](open-sse/services/autoCombo/__tests__/chaosEngine.test.ts)
- [open-sse/services/autoCombo/__tests__/chaosVirtualCombo.test.ts](open-sse/services/autoCombo/__tests__/chaosVirtualCombo.test.ts)
- [open-sse/services/autoCombo/__tests__/speedRanking.test.ts](open-sse/services/autoCombo/__tests__/speedRanking.test.ts)
- [open-sse/services/autoCombo/autoPrefix.ts](open-sse/services/autoCombo/autoPrefix.ts)
- [open-sse/services/autoCombo/chaosEngine.ts](open-sse/services/autoCombo/chaosEngine.ts)
- [open-sse/services/autoCombo/complexityRouter.ts](open-sse/services/autoCombo/complexityRouter.ts)
- [open-sse/services/autoCombo/emulatedNoAuthAllowlist.ts](open-sse/services/autoCombo/emulatedNoAuthAllowlist.ts)
- [open-sse/services/autoCombo/engine.ts](open-sse/services/autoCombo/engine.ts)
- [open-sse/services/autoCombo/index.ts](open-sse/services/autoCombo/index.ts)
- [open-sse/services/autoCombo/modePacks.ts](open-sse/services/autoCombo/modePacks.ts)
- [open-sse/services/autoCombo/routerStrategy.ts](open-sse/services/autoCombo/routerStrategy.ts)
- [open-sse/services/autoCombo/scoring.ts](open-sse/services/autoCombo/scoring.ts)
- [open-sse/services/autoCombo/speedRanking.ts](open-sse/services/autoCombo/speedRanking.ts)
- [open-sse/services/autoCombo/virtualFactory.ts](open-sse/services/autoCombo/virtualFactory.ts)
- [open-sse/services/codexQuotaFetcher.ts](open-sse/services/codexQuotaFetcher.ts)
- [open-sse/services/combo/applyStrategyOrdering.ts](open-sse/services/combo/applyStrategyOrdering.ts)
- [open-sse/services/combo/autoConfig.ts](open-sse/services/combo/autoConfig.ts)
- [open-sse/services/combo/comboStructure.ts](open-sse/services/combo/comboStructure.ts)
- [open-sse/services/combo/contextOverrideGate.ts](open-sse/services/combo/contextOverrideGate.ts)
- [open-sse/services/combo/emptyTurnTrust.ts](open-sse/services/combo/emptyTurnTrust.ts)
- [open-sse/services/combo/promptCacheAffinity.ts](open-sse/services/combo/promptCacheAffinity.ts)
- [open-sse/services/combo/resolveAutoStrategy.ts](open-sse/services/combo/resolveAutoStrategy.ts)
- [open-sse/services/combo/sessionStickiness.ts](open-sse/services/combo/sessionStickiness.ts)
- [open-sse/services/combo/targetResolution.ts](open-sse/services/combo/targetResolution.ts)
- [open-sse/services/combo/validateQuality.ts](open-sse/services/combo/validateQuality.ts)
- [open-sse/services/comboConfig.ts](open-sse/services/comboConfig.ts)
- [open-sse/services/roleNormalizer.ts](open-sse/services/roleNormalizer.ts)
- [open-sse/services/sessionManager.ts](open-sse/services/sessionManager.ts)
- [open-sse/services/sessionPool/sessionPool.ts](open-sse/services/sessionPool/sessionPool.ts)
- [open-sse/translator/helpers/responsesTerminalStatus.ts](open-sse/translator/helpers/responsesTerminalStatus.ts)
- [open-sse/utils/aiSdkCompat.ts](open-sse/utils/aiSdkCompat.ts)
- [open-sse/utils/diagnostics.ts](open-sse/utils/diagnostics.ts)
- [open-sse/utils/streamFailureBoundary.ts](open-sse/utils/streamFailureBoundary.ts)
- [open-sse/utils/ttlFromEnv.ts](open-sse/utils/ttlFromEnv.ts)
- [scripts/check/check-docs-counts-sync.mjs](scripts/check/check-docs-counts-sync.mjs)
- [src/app/(dashboard)/dashboard/combos/BuilderIntelligentStep.tsx](src/app/(dashboard)/dashboard/combos/BuilderIntelligentStep.tsx)
- [src/app/(dashboard)/dashboard/combos/page.tsx](src/app/(dashboard)/dashboard/combos/page.tsx)
- [src/app/(dashboard)/dashboard/compression/page.tsx](src/app/(dashboard)/dashboard/compression/page.tsx)
- [src/app/api/v1/agents/tasks/[id]/route.ts](src/app/api/v1/agents/tasks/[id]/route.ts)
- [src/app/api/v1/agents/tasks/route.ts](src/app/api/v1/agents/tasks/route.ts)
- [src/lib/cloudAgent/api.ts](src/lib/cloudAgent/api.ts)
- [src/lib/cloudAgent/types.ts](src/lib/cloudAgent/types.ts)
- [src/lib/combos/intelligentRouting.ts](src/lib/combos/intelligentRouting.ts)
- [src/lib/db/migrations/103_strip_legacy_combo_config_keys.sql](src/lib/db/migrations/103_strip_legacy_combo_config_keys.sql)
- [src/shared/constants/providers/noauth.ts](src/shared/constants/providers/noauth.ts)
- [src/shared/constants/routingStrategies.ts](src/shared/constants/routingStrategies.ts)
- [src/shared/schemas/validation.ts](src/shared/schemas/validation.ts)
- [src/shared/validation/schemas/combo.ts](src/shared/validation/schemas/combo.ts)
- [tests/unit/8370-priority-affinity-reorder.test.ts](tests/unit/8370-priority-affinity-reorder.test.ts)
- [tests/unit/8488-capability-filter-fail-closed.test.ts](tests/unit/8488-capability-filter-fail-closed.test.ts)
- [tests/unit/BuilderIntelligentStep-nadir-settings.test.tsx](tests/unit/BuilderIntelligentStep-nadir-settings.test.tsx)
- [tests/unit/agentic-loop-detection.test.ts](tests/unit/agentic-loop-detection.test.ts)
- [tests/unit/agentic-model-compaction.test.ts](tests/unit/agentic-model-compaction.test.ts)
- [tests/unit/api-key-429-cooldown.test.ts](tests/unit/api-key-429-cooldown.test.ts)
- [tests/unit/auto-combo-engine.test.ts](tests/unit/auto-combo-engine.test.ts)
- [tests/unit/autoPrefix.test.ts](tests/unit/autoPrefix.test.ts)
- [tests/unit/autocombo-unification.test.ts](tests/unit/autocombo-unification.test.ts)
- [tests/unit/chaos-non-stream-json.test.ts](tests/unit/chaos-non-stream-json.test.ts)
- [tests/unit/chatcore-key-health.test.ts](tests/unit/chatcore-key-health.test.ts)
- [tests/unit/chatcore-model-output-cap-wiring.test.ts](tests/unit/chatcore-model-output-cap-wiring.test.ts)
- [tests/unit/chatcore-sanitization.test.ts](tests/unit/chatcore-sanitization.test.ts)
- [tests/unit/check-docs-counts-quality-pinning.test.ts](tests/unit/check-docs-counts-quality-pinning.test.ts)
- [tests/unit/check-docs-counts-sync.test.ts](tests/unit/check-docs-counts-sync.test.ts)
- [tests/unit/claude-refusal-passthrough.test.ts](tests/unit/claude-refusal-passthrough.test.ts)
- [tests/unit/cloud-agent-cors-failclosed.test.ts](tests/unit/cloud-agent-cors-failclosed.test.ts)
- [tests/unit/cloudAgent-types.test.ts](tests/unit/cloudAgent-types.test.ts)
- [tests/unit/codex-quota-fetcher.test.ts](tests/unit/codex-quota-fetcher.test.ts)
- [tests/unit/combo-13870-chars4-overdrops-override-primary.test.ts](tests/unit/combo-13870-chars4-overdrops-override-primary.test.ts)
- [tests/unit/combo-agentic-pipeline.test.ts](tests/unit/combo-agentic-pipeline.test.ts)
- [tests/unit/combo-auto-config-split.test.ts](tests/unit/combo-auto-config-split.test.ts)
- [tests/unit/combo-config.test.ts](tests/unit/combo-config.test.ts)
- [tests/unit/combo-context-window-filter.test.ts](tests/unit/combo-context-window-filter.test.ts)
- [tests/unit/combo-dispatch-prelude.test.ts](tests/unit/combo-dispatch-prelude.test.ts)
- [tests/unit/combo-effort-suffix-context-override-12475.test.ts](tests/unit/combo-effort-suffix-context-override-12475.test.ts)
- [tests/unit/combo-empty-turn-trust.test.ts](tests/unit/combo-empty-turn-trust.test.ts)
- [tests/unit/combo-quality-validator-reasoning.test.ts](tests/unit/combo-quality-validator-reasoning.test.ts)
- [tests/unit/combo-resolve-auto-strategy-split.test.ts](tests/unit/combo-resolve-auto-strategy-split.test.ts)
- [tests/unit/combo-responses-sse-failure-fallback.test.ts](tests/unit/combo-responses-sse-failure-fallback.test.ts)
- [tests/unit/combo-session-stickiness.test.ts](tests/unit/combo-session-stickiness.test.ts)
- [tests/unit/combo-silent-stop-gaps.test.ts](tests/unit/combo-silent-stop-gaps.test.ts)
- [tests/unit/combo-streaming-empty-completion-with-finish-reason-10404.test.ts](tests/unit/combo-streaming-empty-completion-with-finish-reason-10404.test.ts)
- [tests/unit/combo-streaming-empty-content-failover.test.ts](tests/unit/combo-streaming-empty-content-failover.test.ts)
- [tests/unit/combo-target-resolution-split.test.ts](tests/unit/combo-target-resolution-split.test.ts)
- [tests/unit/compression/ponytail-catalog.test.ts](tests/unit/compression/ponytail-catalog.test.ts)
- [tests/unit/ddg-duckai-live-models.test.ts](tests/unit/ddg-duckai-live-models.test.ts)
- [tests/unit/diagnostics-claude-thinking-5108.test.ts](tests/unit/diagnostics-claude-thinking-5108.test.ts)
- [tests/unit/diagnostics.test.ts](tests/unit/diagnostics.test.ts)
- [tests/unit/duckduckgo-bn-limit-418.test.ts](tests/unit/duckduckgo-bn-limit-418.test.ts)
- [tests/unit/duckduckgo-domain-4037.test.ts](tests/unit/duckduckgo-domain-4037.test.ts)
- [tests/unit/duckduckgo-error-sanitization-15159.test.ts](tests/unit/duckduckgo-error-sanitization-15159.test.ts)
- [tests/unit/duckduckgo-web-executor.test.ts](tests/unit/duckduckgo-web-executor.test.ts)
- [tests/unit/duckduckgo-web-model-catalog-8000.test.ts](tests/unit/duckduckgo-web-model-catalog-8000.test.ts)
- [tests/unit/executor-pollinations.test.ts](tests/unit/executor-pollinations.test.ts)
- [tests/unit/free-catalog-no-confidence-field.test.ts](tests/unit/free-catalog-no-confidence-field.test.ts)
- [tests/unit/gemini-midstream-responses.test.ts](tests/unit/gemini-midstream-responses.test.ts)
- [tests/unit/gemini-responses-error-redaction.test.ts](tests/unit/gemini-responses-error-redaction.test.ts)
- [tests/unit/intelligent-routing-weight-edit.test.ts](tests/unit/intelligent-routing-weight-edit.test.ts)
- [tests/unit/issue-9971-empty-choices-contentless-claude.test.ts](tests/unit/issue-9971-empty-choices-contentless-claude.test.ts)
- [tests/unit/masked-200-content-exhaustion-fallback-19278.test.ts](tests/unit/masked-200-content-exhaustion-fallback-19278.test.ts)
- [tests/unit/memory-extraction-pii-sanitization.test.ts](tests/unit/memory-extraction-pii-sanitization.test.ts)
- [tests/unit/no-memory-header.test.ts](tests/unit/no-memory-header.test.ts)
- [tests/unit/noauth-autocombo-allowlist.test.ts](tests/unit/noauth-autocombo-allowlist.test.ts)
- [tests/unit/openai-developer-role-pipeline.test.ts](tests/unit/openai-developer-role-pipeline.test.ts)
- [tests/unit/output-token-budget-model-cap.test.ts](tests/unit/output-token-budget-model-cap.test.ts)
- [tests/unit/prompt-cache-affinity.test.ts](tests/unit/prompt-cache-affinity.test.ts)
- [tests/unit/quota-cutoff-opt-ins.test.ts](tests/unit/quota-cutoff-opt-ins.test.ts)
- [tests/unit/repro-6692-sticky-terminal.test.ts](tests/unit/repro-6692-sticky-terminal.test.ts)
- [tests/unit/resolve-stream-flag.test.ts](tests/unit/resolve-stream-flag.test.ts)
- [tests/unit/responses-upstream-eof-15309.test.ts](tests/unit/responses-upstream-eof-15309.test.ts)
- [tests/unit/role-normalizer-system-fold-parts.test.ts](tests/unit/role-normalizer-system-fold-parts.test.ts)
- [tests/unit/role-normalizer.test.ts](tests/unit/role-normalizer.test.ts)
- [tests/unit/router-strategies.test.ts](tests/unit/router-strategies.test.ts)
- [tests/unit/session-manager-sweep.test.ts](tests/unit/session-manager-sweep.test.ts)
- [tests/unit/session-pool-dead-reclaim.test.ts](tests/unit/session-pool-dead-reclaim.test.ts)
- [tests/unit/session-ttl-env.test.ts](tests/unit/session-ttl-env.test.ts)
- [tests/unit/sse-nonstream-accept-5305.test.ts](tests/unit/sse-nonstream-accept-5305.test.ts)
- [tests/unit/stream-failure-terminal-preserve.test.ts](tests/unit/stream-failure-terminal-preserve.test.ts)
- [tests/unit/t26-ai-sdk-accept-header-compat.test.ts](tests/unit/t26-ai-sdk-accept-header-compat.test.ts)
- [tests/unit/translator-resp-openai-responses-roundtrip.test.ts](tests/unit/translator-resp-openai-responses-roundtrip.test.ts)
- [tests/unit/ttl-from-env.test.ts](tests/unit/ttl-from-env.test.ts)
- [tests/unit/ui/intelligent-routing-weight-edit.test.tsx](tests/unit/ui/intelligent-routing-weight-edit.test.tsx)
- [tests/unit/uncloseai-registry-refresh.test.ts](tests/unit/uncloseai-registry-refresh.test.ts)
- [tests/unit/validate-response-quality.test.ts](tests/unit/validate-response-quality.test.ts)
- [tests/unit/virtual-auto-combo.test.ts](tests/unit/virtual-auto-combo.test.ts)
- [tests/unit/vision-compression-authoritative-capability-7237.test.ts](tests/unit/vision-compression-authoritative-capability-7237.test.ts)

</details>



This page details OmniRoute's combo definitions, routing strategies, the attempt loop for request execution, target resolution and exhaustion, auto-combo scoring, task-aware routing, and quality validation. It covers how OmniRoute dynamically selects and executes models based on various criteria to ensure robust and efficient LLM interactions.

## Combo Definitions

A combo in OmniRoute is a defined sequence or collection of models and/or other combos that can be used to fulfill a request. Combos allow for sophisticated routing logic, including fallback mechanisms, weighted distribution, and sequential execution.

Combos are defined by a `name` and a list of `models`. Each model entry can be a simple string (e.g., `"openai/gpt-4o-mini"`) or a more complex object specifying `provider`, `model`, `connectionId`, `weight`, `label`, and other metadata [src/shared/validation/schemas/combo.ts:27-41](). Combos can also reference other combos, creating nested structures [src/shared/validation/schemas/combo.ts:43-47]().

```typescript
export const comboModelStepInputSchema = z.object({
  kind: z.literal("model").optional(),
  provider: z.string().trim().min(1).max(120).optional(),
  providerId: z.string().trim().min(1).max(120).optional(),
  model: z.string().trim().min(1).max(300),
  connectionId: z.string().trim().min(1).max(200).nullable().optional(),
  allowedConnectionIds: z.array(z.string().trim().min(1).max(200)).max(250).optional(),
  tags: z.array(z.string().trim().min(1).max(100)).max(20).optional(),
  prompt: z.string().trim().min(1).max(20000).optional(),
  ...comboStepMetaSchema,
});

export const comboRefStepInputSchema = z.object({
  kind: z.literal("combo-ref"),
  comboName: z.string().trim().min(1).max(100),
  ...comboStepMetaSchema,
});
```
[src/shared/validation/schemas/combo.ts:27-47]()

Sources:
- [src/shared/validation/schemas/combo.ts:27-47]()

## Routing Strategies

OmniRoute supports several routing strategies, which dictate how targets within a combo are selected and ordered. These strategies are defined by `ROUTING_STRATEGY_VALUES` [src/shared/validation/schemas/combo.ts:4-5]().

The primary strategies include:
*   **`auto`**: Dynamic routing based on a scoring engine, often used with auto-combos.
*   **`fallback`**: Tries models in order until one succeeds.
*   **`weighted`**: Distributes requests among models based on their assigned weights.
*   **`round-robin`**: Cycles through models sequentially.
*   **`priority`**: Prioritizes certain models, often used with pre-screening.
*   **`pipeline`**: Executes models sequentially, where the output of one model can inform the input of the next.
*   **`fusion`**: Combines outputs from multiple models.
*   **`chaos`**: For testing resilience by introducing controlled failures or parallel execution.

The `comboStrategySchema` validates these strategies [src/shared/validation/schemas/combo.ts:78-78]().

### Strategy Application Flow

The `resolveComboTargetPipeline` function orchestrates the target resolution process, applying various strategies and filters to produce an ordered list of targets for the attempt loop [open-sse/services/combo/targetResolution.ts:1-6]().

```mermaid
graph TD
    "A[Request to Combo]" --> "B{resolveComboTargetPipeline}";
    "B" --> "C{Provider Wildcard Expansion}";
    "C" --> "D{Weighted Step-Group Resolution}";
    "D" --> "E{Request Tag Routing}";
    "E" --> "F{Smart/Pipeline Dispatch}";
    "F" --> "G{Auto-Strategy Candidate Build/Scoring}";
    "G" --> "H{Prompt-Cache Affinity, Session Stickiness, Eval Scores}";
    "H" --> "I{Request Compatibility, Context Requirements}";
    "I" --> "J{Task-Aware Reordering}";
    "J" --> "K{Prompt-Cache Affinity Application}";
    "K" --> "L{Parallel Pre-Screen (Priority Strategy)}";
    "L" --> "M[Ordered Targets for Attempt Loop]";
```
**Diagram: Combo Target Resolution Pipeline**

Sources:
- [src/shared/validation/schemas/combo.ts:4-5]()
- [src/shared/validation/schemas/combo.ts:78-78]()
- [open-sse/services/combo/targetResolution.ts:1-6]()

## Attempt Loop

The attempt loop is responsible for executing requests against the resolved combo targets, handling retries, fallbacks, and error classification.

```mermaid
graph TD
    "A[Start Attempt Loop]" --> "B{Client Disconnected?}ंत्रिक";
    "B" -- Yes --> "Z[Abort]";
    "B" -- No --> "C{Global Attempts Exceeded?}ंत्रिक";
    "C" -- Yes --> "Z";
    "C" -- No --> "D{Evaluate Target Gates}";
    "D" -- Gates Pass --> "E[Execute Target]";
    "E" --> "F{Response Received}";
    "F" -- Success --> "G[Validate Quality]";
    "G" -- Quality OK --> "H[Return Success]";
    "G" -- Quality Fail --> "I{Classify Failure}";
    "F" -- Failure --> "I";
    "I" --> "J{Is Retryable?}";
    "J" -- Yes --> "K{Apply Cooldown/Delay}";
    "K" --> "L{Increment Retry Count}";
    "L" --> "D";
    "J" -- No --> "M{Apply Target Exhaustion}";
    "M" --> "N{Any Remaining Targets?}";
    "N" -- Yes --> "O[Select Next Target]";
    "O" --> "D";
    "N" -- No --> "P[Return Final Failure]";
```
**Diagram: Combo Attempt Loop**

Key aspects of the attempt loop:
*   **Target Gates**: Before executing a target, various gates are evaluated (e.g., circuit breakers, cooldowns, model lockouts).
*   **Retry Logic**: Handles transient errors by retrying the same target up to configured limits.
*   **Fallback Logic**: If a target fails non-transiently or exhausts its retries, the loop moves to the next target in `orderedTargets`.
*   **Quality Validation**: After a successful response, `validateResponseQuality` checks for malformed or undesirable content [open-sse/services/combo/validateQuality.ts:1-6]().
*   **Error Classification**: Failures are classified to determine if they are retryable, require a cooldown, or indicate a permanent issue.

Sources:
- [open-sse/services/combo/validateQuality.ts:1-6]()

## Target Resolution & Exhaustion

Target resolution is the process of transforming a combo definition into an ordered list of concrete models and connections (`ResolvedComboTarget[]`) that the attempt loop will try. This involves:

1.  **Normalization**: Converting various combo step formats into a consistent `ComboRuntimeStep` [open-sse/services/combo/comboStructure.ts:101-159]().
2.  **Provider Wildcard Expansion**: Replacing wildcard entries with actual models from available connections.
3.  **Visibility Filtering**: Removing models that are hidden based on user settings [open-sse/services/combo/comboStructure.ts:172-177]().
4.  **Request Compatibility**: Filtering targets based on the capabilities required by the incoming request (e.g., tool calls, vision, context window size).

Target exhaustion occurs when all eligible targets for a request have been tried and failed, or have been skipped due to pre-dispatch gates. When targets are exhausted, OmniRoute returns a diagnostic response indicating why no upstream model could fulfill the request.

Sources:
- [open-sse/services/combo/comboStructure.ts:101-159]()
- [open-sse/services/combo/comboStructure.ts:172-177]()

## Auto-Combo Scoring

Auto-combos provide zero-configuration routing by dynamically building a virtual combo from all active provider connections [docs/routing/AUTO-COMBO.md:13-15](). The `auto/` prefix triggers this behavior [docs/routing/AUTO-COMBO.md:13-15]().

The `virtualFactory.ts` module is central to auto-combo creation, generating `VirtualAutoComboCandidate` objects based on available connections and models [open-sse/services/autoCombo/virtualFactory.ts:122-148]().

```typescript
export interface VirtualAutoComboCandidate {
  provider: string;
  connectionId: string | null;
  allowedConnectionIds?: string[];
  model: string;
  modelStr: string; // e.g., 'openai/gpt-4o'
  costPer1MTokens: number; // from providerRegistry
  failureRate?: number | null;
  resolvedContextLength?: number | null;
  resolvedMaxOutputTokens?: number | null;
  resolvedSupportsVision?: boolean;
  resolvedReasoning?: boolean;
  resolvedSupportsThinking?: boolean;
  quality?: number | null;
  freeAccessExclusion?: import("./strictZeroCostFilter").StrictZeroCostExclusionReason | null;
}
```
[open-sse/services/autoCombo/virtualFactory.ts:122-148]()

Scoring is performed by evaluating each candidate against a set of configurable weights (`ScoringWeights`) [open-sse/services/autoCombo/virtualFactory.ts:4-4]().

```mermaid
graph TD
    "A[Request with auto/ Prefix]" --> "B{parseAutoPrefix}";
    "B" --> "C[createVirtualAutoCombo]";
    "C" --> "D{Get Active Provider Connections}";
    "D" --> "E{Filter Valid Credentials}";
    "E" --> "F{Determine Model per Connection}";
    "F" --> "G[Build VirtualAutoComboCandidate Pool]";
    "G" --> "H{Apply Category/Tier Filters}";
    "H" --> "I{Score Candidates}";
    "I" --> "J[Order Candidates by Score]";
    "J" --> "K[Execute via handleComboChat]";
```
**Diagram: Auto-Combo Generation and Scoring**

Sources:
- [docs/routing/AUTO-COMBO.md:13-15]()
- [open-sse/services/autoCombo/virtualFactory.ts:4-4]()
- [open-sse/services/autoCombo/virtualFactory.ts:122-148]()

## Task-Aware Routing

Task-aware routing allows OmniRoute to reorder combo targets based on the perceived task of the user's prompt. This helps in directing specific types of requests (e.g., coding, reasoning) to models that are best suited for them.

The `classifyTask` function analyzes the request body to determine the task category [open-sse/services/combo/targetResolution.ts:37-41](). Once classified, `reorderByTaskWeight` adjusts the order of `orderedTargets` to prioritize models known to perform well for that task [open-sse/services/combo/targetResolution.ts:37-41]().

Sources:
- [open-sse/services/combo/targetResolution.ts:37-41]()

## Quality Validation

Quality validation ensures that even if an upstream provider returns an HTTP 200 OK, the response content is actually usable and not indicative of a hidden failure.

The `validateResponseQuality` function performs several checks on the response body [open-sse/services/combo/validateQuality.ts:1-6](). Key validation checks include:
*   **Content Policy Refusal**: Detects if the response indicates a content policy violation [open-sse/services/combo/validateQuality.ts:17-17]().
*   **Exhaustion Markers**: Identifies phrases in error envelopes that signal quota or credit exhaustion, even in a 200 OK response [open-sse/services/combo/validateQuality.ts:98-100]().
*   **Tool Call Spec Violations**: Detects duplicate tool calls within a single assistant message [open-sse/services/combo/validateQuality.ts:64-83]().
*   **Response Validation Config**: Combos can specify custom quality criteria via `responseValidationSchema` [src/shared/validation/schemas/combo.ts:153-161]().

Sources:
- [src/shared/validation/schemas/combo.ts:153-161]()
- [open-sse/services/combo/validateQuality.ts:1-6]()
- [open-sse/services/combo/validateQuality.ts:17-17]()
- [open-sse/services/combo/validateQuality.ts:64-83]()
- [open-sse/services/combo/validateQuality.ts:98-100]()

---

# Page: Resilience: Breakers, Cooldowns & Quotas

# Resilience: Breakers, Cooldowns & Quotas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/18995-queue-budget-zero-sentinel.md](changelog.d/fixes/18995-queue-budget-zero-sentinel.md)
- [changelog.d/fixes/19123-retire-unreported-quota-windows.md](changelog.d/fixes/19123-retire-unreported-quota-windows.md)
- [changelog.d/fixes/quota-fetch-throttle-late-timer.md](changelog.d/fixes/quota-fetch-throttle-late-timer.md)
- [docs/architecture/RESILIENCE_GUIDE.md](docs/architecture/RESILIENCE_GUIDE.md)
- [open-sse/handlers/chatCore/queueBudget.ts](open-sse/handlers/chatCore/queueBudget.ts)
- [open-sse/services/__tests__/antigravity-quota-family.test.ts](open-sse/services/__tests__/antigravity-quota-family.test.ts)
- [open-sse/services/antigravityQuotaFamily.ts](open-sse/services/antigravityQuotaFamily.ts)
- [open-sse/services/codexAccount/types.ts](open-sse/services/codexAccount/types.ts)
- [open-sse/services/codexUsageQuotas.ts](open-sse/services/codexUsageQuotas.ts)
- [open-sse/services/combo/quotaExhaustionCutoff.ts](open-sse/services/combo/quotaExhaustionCutoff.ts)
- [open-sse/services/combo/quotaStrategies.ts](open-sse/services/combo/quotaStrategies.ts)
- [open-sse/services/providerDefaultRateLimit.ts](open-sse/services/providerDefaultRateLimit.ts)
- [open-sse/services/quotaFetchThrottle.ts](open-sse/services/quotaFetchThrottle.ts)
- [open-sse/services/quotaPreflight.ts](open-sse/services/quotaPreflight.ts)
- [open-sse/services/rateLimitManager.ts](open-sse/services/rateLimitManager.ts)
- [open-sse/services/rateLimitManager/queuedJobCancel.ts](open-sse/services/rateLimitManager/queuedJobCancel.ts)
- [open-sse/services/usage/claudeQuota.ts](open-sse/services/usage/claudeQuota.ts)
- [open-sse/services/usage/codex.ts](open-sse/services/usage/codex.ts)
- [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx](src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx)
- [src/app/api/admin/concurrency/route.ts](src/app/api/admin/concurrency/route.ts)
- [src/app/api/analytics/compression/route.ts](src/app/api/analytics/compression/route.ts)
- [src/app/api/resilience/route.ts](src/app/api/resilience/route.ts)
- [src/domain/quotaCache.ts](src/domain/quotaCache.ts)
- [src/domain/quotaCacheState.ts](src/domain/quotaCacheState.ts)
- [src/domain/quotaSnapshotPersistence.ts](src/domain/quotaSnapshotPersistence.ts)
- [src/lib/db/providers/codexAccountRecovery.ts](src/lib/db/providers/codexAccountRecovery.ts)
- [src/lib/db/providers/providerSpecificData.ts](src/lib/db/providers/providerSpecificData.ts)
- [src/lib/providers/codexQuotaDisplay.ts](src/lib/providers/codexQuotaDisplay.ts)
- [src/lib/providers/codexQuotaFiltering.ts](src/lib/providers/codexQuotaFiltering.ts)
- [src/lib/resilience/settings.ts](src/lib/resilience/settings.ts)
- [src/lib/resilience/settings/normalize.ts](src/lib/resilience/settings/normalize.ts)
- [src/lib/resilience/settings/types.ts](src/lib/resilience/settings/types.ts)
- [src/shared/validation/schemas/settings.ts](src/shared/validation/schemas/settings.ts)
- [tests/integration/compression-pipeline.test.ts](tests/integration/compression-pipeline.test.ts)
- [tests/unit/195-antigravity-tiered-quota-canonicalization.test.ts](tests/unit/195-antigravity-tiered-quota-canonicalization.test.ts)
- [tests/unit/antigravity-quota-skipping.test.ts](tests/unit/antigravity-quota-skipping.test.ts)
- [tests/unit/auth-antigravity-account-retry-v2.test.ts](tests/unit/auth-antigravity-account-retry-v2.test.ts)
- [tests/unit/claude-scoped-quota-auth.test.ts](tests/unit/claude-scoped-quota-auth.test.ts)
- [tests/unit/codex-quota-optout.test.ts](tests/unit/codex-quota-optout.test.ts)
- [tests/unit/codex-usage-quotas-latent-window.test.ts](tests/unit/codex-usage-quotas-latent-window.test.ts)
- [tests/unit/codex-usage-status-throttle-15172.test.ts](tests/unit/codex-usage-status-throttle-15172.test.ts)
- [tests/unit/codex-usage-windows.test.ts](tests/unit/codex-usage-windows.test.ts)
- [tests/unit/combo/reset-window-strategy-9330.test.ts](tests/unit/combo/reset-window-strategy-9330.test.ts)
- [tests/unit/queue-budget-zero-sentinel-14164.test.ts](tests/unit/queue-budget-zero-sentinel-14164.test.ts)
- [tests/unit/quota-fetch-throttle-6009.test.ts](tests/unit/quota-fetch-throttle-6009.test.ts)
- [tests/unit/quota-healthy-override-14359.test.ts](tests/unit/quota-healthy-override-14359.test.ts)
- [tests/unit/quota-park-cap-14359.test.ts](tests/unit/quota-park-cap-14359.test.ts)
- [tests/unit/quota-preflight-healthy-override-14359.test.ts](tests/unit/quota-preflight-healthy-override-14359.test.ts)
- [tests/unit/qwen-token-plan-quota-fetcher.test.ts](tests/unit/qwen-token-plan-quota-fetcher.test.ts)
- [tests/unit/rate-limit-abandoned-queued-job.test.ts](tests/unit/rate-limit-abandoned-queued-job.test.ts)
- [tests/unit/rate-limit-cancel-cause-custody.test.ts](tests/unit/rate-limit-cancel-cause-custody.test.ts)
- [tests/unit/rate-limit-cancel-received-storm.test.ts](tests/unit/rate-limit-cancel-received-storm.test.ts)
- [tests/unit/rate-limit-execution-per-conn.test.ts](tests/unit/rate-limit-execution-per-conn.test.ts)
- [tests/unit/rate-limit-manager-queue-bound.test.ts](tests/unit/rate-limit-manager-queue-bound.test.ts)
- [tests/unit/rate-limit-manager.test.ts](tests/unit/rate-limit-manager.test.ts)
- [tests/unit/rate-limit-remaining-budget.test.ts](tests/unit/rate-limit-remaining-budget.test.ts)
- [tests/unit/resilience-settings-normalize-split.test.ts](tests/unit/resilience-settings-normalize-split.test.ts)

</details>



This page details OmniRoute's resilience mechanisms, including account fallback, circuit breakers, 429 classification, the rate limit manager, quota preflight and caching, and the associated UI and API for resilience settings. These features ensure the system can gracefully handle upstream provider failures, rate limits, and quota exhaustion, maintaining service availability and optimizing resource utilization.

## 1. Resilience Model Overview

OmniRoute employs a three-layered resilience model to manage interactions with upstream providers, as described in the `Resilience Guide` [docs/architecture/RESILIENCE_GUIDE.md:7-13](). Each layer addresses a different scope and purpose:

1.  **Provider Circuit Breaker**: Operates at the entire provider level (e.g., `glm`, `openai`). Its purpose is to stop sending traffic to a provider that is repeatedly failing at the service level [docs/architecture/RESILIENCE_GUIDE.md:15-19]().
2.  **Connection Cooldown**: Applies to a single provider connection, account, or API key. It skips a problematic key while allowing other connections for the same provider to continue serving [docs/architecture/RESILIENCE_GUIDE.md:73-77]().
3.  **Quota Preflight & Lockout**: Manages quota exhaustion and ensures requests are only sent to connections with available quota.

```mermaid
graph TD
    A["Request"] --> B["Resilience Layers"];
    B --> C["1. Provider Circuit Breaker (src/shared/utils/circuitBreaker.ts)"];
    C --> D["2. Connection Cooldown (src/sse/services/auth.ts)"];
    D --> E["3. Quota Preflight & Lockout (open-sse/services/quotaPreflight.ts)"];
    E --> F["Upstream Provider"];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [docs/architecture/RESILIENCE_GUIDE.md:7-13]()

## 2. Provider Circuit Breaker

The Provider Circuit Breaker prevents OmniRoute from continuously sending requests to an unhealthy upstream provider.

### 2.1. Implementation Details

The core implementation resides in `src/shared/utils/circuitBreaker.ts`. It is wired into the request pipeline via `src/sse/handlers/chatHelpers.ts` and `src/sse/handlers/chat.ts` [docs/architecture/RESILIENCE_GUIDE.md:23-24](). The breaker's status can be queried via `GET /api/monitoring/health` and reset via `POST /api/resilience/reset` [docs/architecture/RESILIENCE_GUIDE.md:25-26]().

The circuit breaker operates in three states:
*   `CLOSED`: Normal traffic is allowed.
*   `DEGRADED`: Traffic is allowed, but elevated provider failures are tracked. It returns to `CLOSED` on enough successes, a valid connection test, or after a cooldown period without new failures [docs/architecture/RESILIENCE_GUIDE.md:31-33]().
*   `OPEN`: The provider is temporarily blocked, and combo routing skips it [docs/architecture/RESILIENCE_GUIDE.md:34]().
*   `HALF_OPEN`: After the reset timeout, a probe request is allowed to test if the provider has recovered [docs/architecture/RESILIENCE_GUIDE.md:35]().

The breaker trips only for provider-level statuses like `408`, `500`, `502`, `503`, `504`, and explicitly *not* for account-level errors such as `401`, `403`, or `429` [docs/architecture/RESILIENCE_GUIDE.md:47-48]().

Configuration for the circuit breaker, including `degradationThreshold`, `failureThreshold`, and `resetTimeoutMs`, can be found in `open-sse/config/constants.ts` and is exposed in the Dashboard's Resilience settings [docs/architecture/RESILIENCE_GUIDE.md:38-46]().

### 2.2. Provider Cooldown (Opt-in)

An optional `PROVIDER_COOLDOWN_ENABLED` feature (default off) provides a cross-request memory of failing providers. This prevents consecutive combo requests from repeatedly targeting a provider that just failed [docs/architecture/RESILIENCE_GUIDE.md:53-57](). This mechanism is implemented in `open-sse/services/providerCooldownTracker.ts`.

The cooldown parameters, such as `providerFailureThreshold`, `providerFailureWindowMs`, and `providerCooldownMs`, are configurable via environment variables and apply differently to OAuth and API-key providers [docs/architecture/RESILIENCE_GUIDE.md:59-68]().

Sources: [docs/architecture/RESILIENCE_GUIDE.md:15-68]()

## 3. Connection Cooldown

Connection cooldowns manage the health of individual provider connections (API keys or OAuth accounts).

### 3.1. Implementation Details

When a connection fails, it is marked unavailable via `src/sse/services/auth.ts::markAccountUnavailable()` [docs/architecture/RESILIENCE_GUIDE.md:79](). The cooldown duration is calculated by `open-sse/services/accountFallback.ts::checkFallbackError()` [docs/architecture/RESILIENCE_GUIDE.md:81]().

Key fields tracked per connection include:
*   `rateLimitedUntil`: Timestamp indicating when the cooldown expires.
*   `testStatus: "unavailable"`: Marks the connection as unavailable.
*   `lastError`, `lastErrorType`, `errorCode`: Details of the last error.
*   `backoffLevel`: An exponential backoff counter [docs/architecture/RESILIENCE_GUIDE.md:86-90]().

Default cooldowns are 5s for OAuth and 3s for API-key connections. For API-key `429` responses, upstream `Retry-After` headers or parseable reset text are preferred [docs/architecture/RESILIENCE_GUIDE.md:92-94](). Exponential backoff is applied using `baseCooldownMs * 2 ** failureIndex` [docs/architecture/RESILIENCE_GUIDE.md:95]().

A `CONCURRENCY_LIMIT_COOLDOWN_MS` (1s) is applied for `429` responses indicating a concurrency limit, without incrementing the `backoffLevel`. This allows failing over to another connection immediately while keeping the current connection healthy but busy [docs/architecture/RESILIENCE_GUIDE.md:100-106](). The `looksLikeConcurrencyLimit()` function in `src/shared/utils/classify429.ts` detects these cases [docs/architecture/RESILIENCE_GUIDE.md:106-107]().

Stream content stalls do not trigger a cooldown by default, as they often indicate a long reasoning turn rather than a connection issue. This behavior can be opted into via `resilienceSettings.streamStallCooldown.enabled` [docs/architecture/RESILIENCE_GUIDE.md:112-116]().

### 3.2. P2C Latency Signal

An opt-in latency signal (`resilienceSettings.p2cLatency.weight`) can influence account selection in `compareP2CConnections()` in `src/sse/services/auth.ts`. This uses time-to-first-byte and error rate from recent dispatches to favor faster, more reliable connections. It does not introduce new circuit breaking but informs the selection process [docs/architecture/RESILIENCE_GUIDE.md:119-129]().

Sources: [docs/architecture/RESILIENCE_GUIDE.md:73-129]()

## 4. 429 Classification

OmniRoute distinguishes between different types of `429` (Too Many Requests) responses to apply appropriate resilience strategies. This is crucial because a `429` can indicate either a temporary rate limit or a long-term quota exhaustion [src/shared/utils/classify429.ts:5-12]().

### 4.1. `classify429` Function

The `classify429` function inspects the HTTP status, response body, and headers to determine the `FailureKind`:
*   `rate_limit`: Short, transient back-off (e.g., "too many requests in the last minute").
*   `quota_exhausted`: Long-period cap hit (e.g., "daily/monthly limit reached").
*   `transient`: Any other non-429 error or unclassified 429 [src/shared/utils/classify429.ts:21-23]().

The function uses a set of heuristic regular expressions (`QUOTA_PATTERNS`) to detect explicit quota exhaustion keywords in the response body [src/shared/utils/classify429.ts:31-164](). This allows OmniRoute to apply a longer cooldown for quota exhaustion, preventing wasteful retries.

```mermaid
graph TD
    A["HTTP Response"] --> B{"Status Code?"};
    B -- "Not 429" --> C["FailureKind: transient"];
    B -- "Is 429" --> D{"Inspect Body/Headers"};
    D -- "Matches QUOTA_PATTERNS" --> E["FailureKind: quota_exhausted"];
    D -- "No Match, has Retry-After" --> F["FailureKind: rate_limit"];
    D -- "No Match, no Retry-After" --> G["FailureKind: rate_limit"];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [src/shared/utils/classify429.ts:21-164]()

## 5. Rate Limit Manager

The `Rate Limit Manager` (`open-sse/services/rateLimitManager.ts`) provides adaptive rate limiting using the `Bottleneck` library [open-sse/services/rateLimitManager.ts:1-12](). It creates per-provider and per-connection limiters that automatically learn rate limits from API response headers (e.g., `x-ratelimit-*`, `retry-after`, `anthropic-ratelimit-*`) [open-sse/services/rateLimitManager.ts:4-6]().

### 5.1. Limiter Management

Limiters are stored in a `Map` keyed by "provider:connectionId" (and optionally ":model") [open-sse/services/rateLimitManager.ts:86](). The manager tracks `LearnedLimitEntry` objects, which store `limit`, `remaining`, `minTime`, `capRequests`, and `capWindowMs` [open-sse/services/rateLimitManager.ts:58-70](). These learned limits are persisted using a `boundedMap` with an LRU eviction policy [open-sse/services/rateLimitManager.ts:101-102]().

The manager applies patches to `Bottleneck` for expiration and heartbeat functionality [open-sse/services/rateLimitManager.ts:13](). A `LimiterWedgeWatchdog` monitors limiters for wedged states (e.g., stuck queues) and triggers evictions if necessary [open-sse/services/rateLimitManager.ts:132-142]().

### 5.2. Request Queue Settings

The `RequestQueueSettings` [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:20-28]() define parameters for the rate limit queue, including:
*   `autoEnableApiKeyProviders`: Whether to automatically enable rate limiting for API key providers.
*   `requestsPerMinute`: Maximum requests per minute.
*   `minTimeBetweenRequestsMs`: Minimum delay between requests.
*   `concurrentRequests`: Maximum concurrent requests per connection.
*   `globalConcurrentRequests`: Maximum global concurrent requests.
*   `maxWaitMs`: Maximum time a request will wait in the queue.
*   `executionMaxWaitMs`: Maximum execution time for a request after dispatch [src/lib/resilience/settings.ts:64-77]().

These settings are part of the overall `ResilienceSettings` [src/lib/resilience/settings.ts:87-96]() and can be configured via the UI.

Sources: [open-sse/services/rateLimitManager.ts:1-142](), [src/lib/resilience/settings.ts:64-96]()

## 6. Quota Preflight & Caching

Quota preflight is a mechanism to check for available quota before sending a request to an upstream provider, preventing unnecessary calls to exhausted accounts.

### 6.1. Quota Cache

The `Quota Cache` (`src/domain/quotaCache.ts`) maintains an in-memory cache of provider quota data per `connectionId` [src/domain/quotaCache.ts:2-3](). This cache is populated by:
*   Dashboard usage endpoint (`GET /api/usage/[connectionId]`).
*   `429` responses indicating account exhaustion [src/domain/quotaCache.ts:5-7]().

The cache entries store information like `nextResetAt`, `exhausted` status, and `quota` details [src/domain/quotaCache.ts:55-57](). A background refresh runs every minute, with active accounts refreshing every 5 minutes and exhausted accounts also refreshing every 5 minutes (or immediately after `resetAt` passes) [src/domain/quotaCache.ts:9-12]().

The `isExhausted` function [src/domain/quotaCache.ts:145]() determines if an account is exhausted by checking if all reported quota windows have `remainingPercentage <= 0`.

### 6.2. Quota Fetchers and Registry

Providers register `QuotaFetcher` functions via `registerQuotaFetcher()` in `open-sse/services/quotaPreflight.ts` [open-sse/services/quotaPreflight.ts:146](). These fetchers are responsible for retrieving live quota information from the upstream provider. The `getQuotaFetcher()` function retrieves the appropriate fetcher for a given provider [open-sse/services/quotaPreflight.ts:154]().

The `QuotaInfo` interface [open-sse/services/quotaPreflight.ts:68-107]() defines the structure of quota data, including `plan`, `used`, `total`, `percentUsed`, `resetAt`, and optional `windows` for detailed breakdowns.

### 6.3. Preflight Logic

The `preflightQuota` function evaluates the `QuotaInfo` against configured thresholds. The `DEFAULT_MIN_REMAINING_PERCENT` (2%) and `DEFAULT_WARN_REMAINING_PERCENT` (20%) define when a connection should be blocked or warned about low quota [open-sse/services/quotaPreflight.ts:140-141]().

The `isQuotaHealthy` function [src/domain/quotaCacheState.ts:71]() (imported by `quotaPreflight.ts` [open-sse/services/quotaPreflight.ts:28]()) is used to determine if a connection is considered healthy from a quota perspective.

### 6.4. Combo Quota Strategies

The `open-sse/services/combo/quotaStrategies.ts` module implements stateful and async reset-aware quota strategies for combo routing [open-sse/services/combo/quotaStrategies.ts:1-25](). It uses the `resetAwareQuotaCache` to store quota snapshots and helps in selecting connections based on their quota status.

Functions like `orderTargetsByResetAwareQuota` and `orderTargetsByResetWindow` use this cached data to prioritize connections with available quota and upcoming resets [open-sse/services/combo/quotaStrategies.ts:1-68]().

```mermaid
graph TD
    A["Request to Combo"] --> B["Resolve Combo Target (src/domain/quotaCache.ts)"];
    B --> C["Get Quota-Aware Connections"];
    C --> D["Fetch Quota Info (open-sse/services/quotaPreflight.ts)"];
    D -- "Cache Miss/Stale" --> E["Update Quota Cache"];
    E --> F["Evaluate Quota (preflightQuota)"];
    F -- "Quota Exhausted" --> G["Exclude Connection"];
    F -- "Quota Available" --> H["Include Connection"];
    H --> I["Order Targets by Quota Strategy"];
    I --> J["Dispatch Request"];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [src/domain/quotaCache.ts:2-151](), [open-sse/services/quotaPreflight.ts:28-154](), [open-sse/services/combo/quotaStrategies.ts:1-68]()

## 7. Resilience Settings UI and API

OmniRoute provides a user interface and API endpoints to manage resilience settings.

### 7.1. Resilience Settings UI

The `ResilienceTab.tsx` component (`src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx`) provides the UI for configuring resilience settings [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:1-14](). It includes sections for:
*   **Request Queue**: Configures `requestsPerMinute`, `minTimeBetweenRequestsMs`, `concurrentRequests`, `globalConcurrentRequests`, `maxWaitMs`, and `executionMaxWaitMs` [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:20-28]().
*   **Connection Cooldown**: Settings for `oauth` and `apikey` profiles, including `baseCooldownMs`, `useUpstreamRetryHints`, and `maxBackoffSteps` [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:34-41]().
*   **Provider Breaker**: Settings for `oauth` and `apikey` profiles, including `failureThreshold`, `degradationThreshold`, and `resetTimeoutMs` [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:43-47]().
*   **Model Lockout Card**: Manages model-specific lockout settings [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:10]().
*   **Token Refresh Breaker Card**: Configures the token refresh breaker [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:11]().
*   **Auto Disable Card**: Manages automatic disabling of connections [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:9]().

The UI allows editing and saving these settings, with actions like `onEdit`, `onCancel`, and `onSave` [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:162-194]().

### 7.2. Resilience Settings API

The `ResilienceResponse` type [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:72-90]() defines the structure of resilience settings retrieved from the API. The `toResilienceResponse` function [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:92-110]() normalizes the API response.

The API endpoint for managing resilience settings is `src/app/api/resilience/route.ts`. This endpoint handles `GET` requests to retrieve current settings and `PATCH` requests to update them. The `resolveResilienceSettings` function in `src/lib/resilience/settings.ts` is responsible for resolving the effective resilience settings, merging stored settings with environment variables and default values [src/lib/resilience/settings.ts:1-46]().

```mermaid
graph TD
    A["Dashboard UI (src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx)"] --> B{"ResilienceTab"};
    B -- "GET /api/resilience" --> C["API Route (src/app/api/resilience/route.ts)"];
    C -- "Calls resolveResilienceSettings" --> D["Settings Lib (src/lib/resilience/settings.ts)"];
    D -- "Reads DB/Env" --> E["ResilienceSettings"];
    E --> C;
    C --> B;
    B -- "User Edits" --> F["Draft Settings"];
    F -- "PATCH /api/resilience" --> C;
    C -- "Calls updateSettings" --> G["Database"];
    G --> E;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [src/app/(dashboard)/dashboard/settings/components/ResilienceTab.tsx:1-110](), [src/app/api/resilience/route.ts:1-176](), [src/lib/resilience/settings.ts:1-46]()

---

# Page: Streaming & SSE Pipeline

# Streaming & SSE Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/features/18586-zero-byte-readiness-signal.md](changelog.d/features/18586-zero-byte-readiness-signal.md)
- [changelog.d/features/18844-gemini-media-resolution.md](changelog.d/features/18844-gemini-media-resolution.md)
- [changelog.d/fixes/18269-gemini-placeholder-reason-arg.md](changelog.d/fixes/18269-gemini-placeholder-reason-arg.md)
- [changelog.d/fixes/19205-responses-sse-metadata-lanes.md](changelog.d/fixes/19205-responses-sse-metadata-lanes.md)
- [changelog.d/fixes/19249-encrypted-reasoning-data-not-content.md](changelog.d/fixes/19249-encrypted-reasoning-data-not-content.md)
- [changelog.d/fixes/19250-gemini-duplicate-tool-call-snapshots.md](changelog.d/fixes/19250-gemini-duplicate-tool-call-snapshots.md)
- [changelog.d/fixes/19282-claude-open-block-redaction.md](changelog.d/fixes/19282-claude-open-block-redaction.md)
- [changelog.d/fixes/19591-gemini-to-claude-xml-flush.md](changelog.d/fixes/19591-gemini-to-claude-xml-flush.md)
- [open-sse/config/constants.ts](open-sse/config/constants.ts)
- [open-sse/config/providers/registry/hyperagent/index.ts](open-sse/config/providers/registry/hyperagent/index.ts)
- [open-sse/executors/hyperagent.ts](open-sse/executors/hyperagent.ts)
- [open-sse/handlers/responseSanitizer.ts](open-sse/handlers/responseSanitizer.ts)
- [open-sse/handlers/responseTranslator.ts](open-sse/handlers/responseTranslator.ts)
- [open-sse/handlers/sseParser.ts](open-sse/handlers/sseParser.ts)
- [open-sse/services/compression/engines/cavemanAdapter.ts](open-sse/services/compression/engines/cavemanAdapter.ts)
- [open-sse/services/hyperagentModels.ts](open-sse/services/hyperagentModels.ts)
- [open-sse/translator/helpers/geminiPlaceholderArgs.ts](open-sse/translator/helpers/geminiPlaceholderArgs.ts)
- [open-sse/translator/helpers/geminiToolsSanitizer.ts](open-sse/translator/helpers/geminiToolsSanitizer.ts)
- [open-sse/translator/response/gemini-to-claude.ts](open-sse/translator/response/gemini-to-claude.ts)
- [open-sse/translator/response/gemini-to-openai.ts](open-sse/translator/response/gemini-to-openai.ts)
- [open-sse/translator/response/openai-to-claude.ts](open-sse/translator/response/openai-to-claude.ts)
- [open-sse/utils/stream.ts](open-sse/utils/stream.ts)
- [open-sse/utils/streamEmptyChoices.ts](open-sse/utils/streamEmptyChoices.ts)
- [open-sse/utils/streamFailureSnapshot.ts](open-sse/utils/streamFailureSnapshot.ts)
- [open-sse/utils/streamHandler.ts](open-sse/utils/streamHandler.ts)
- [open-sse/utils/streamHelpers.ts](open-sse/utils/streamHelpers.ts)
- [open-sse/utils/streamPayloadCollector.ts](open-sse/utils/streamPayloadCollector.ts)
- [open-sse/utils/streamReadiness.ts](open-sse/utils/streamReadiness.ts)
- [open-sse/utils/textualToolCall.ts](open-sse/utils/textualToolCall.ts)
- [open-sse/utils/zeroWidth.ts](open-sse/utils/zeroWidth.ts)
- [src/lib/credentialOverflow.ts](src/lib/credentialOverflow.ts)
- [src/lib/credentialStreamBoundary.ts](src/lib/credentialStreamBoundary.ts)
- [src/lib/piiSanitizer.ts](src/lib/piiSanitizer.ts)
- [src/lib/responsesSseText.ts](src/lib/responsesSseText.ts)
- [src/lib/sseTextBuffers.ts](src/lib/sseTextBuffers.ts)
- [src/lib/sseTextTransform.ts](src/lib/sseTextTransform.ts)
- [src/lib/streamIndices.ts](src/lib/streamIndices.ts)
- [src/lib/streamingCredentialTransform.ts](src/lib/streamingCredentialTransform.ts)
- [src/lib/streamingPiiTransform.ts](src/lib/streamingPiiTransform.ts)
- [src/shared/utils/runtimeTimeouts.ts](src/shared/utils/runtimeTimeouts.ts)
- [tests/unit/12186-preserve-zwnj-zwj.test.ts](tests/unit/12186-preserve-zwnj-zwj.test.ts)
- [tests/unit/19183-tool-call-delta-dedup.test.ts](tests/unit/19183-tool-call-delta-dedup.test.ts)
- [tests/unit/adversarialPii.test.ts](tests/unit/adversarialPii.test.ts)
- [tests/unit/api/compression-preview-caveman-and-stacked-6425.test.ts](tests/unit/api/compression-preview-caveman-and-stacked-6425.test.ts)
- [tests/unit/capture-critical-db-state.test.ts](tests/unit/capture-critical-db-state.test.ts)
- [tests/unit/chatcore-compression-integration.test.ts](tests/unit/chatcore-compression-integration.test.ts)
- [tests/unit/claude-code-compatible-request.test.ts](tests/unit/claude-code-compatible-request.test.ts)
- [tests/unit/claude-open-block-redaction.test.ts](tests/unit/claude-open-block-redaction.test.ts)
- [tests/unit/codex-drop-nonstandard-events.test.ts](tests/unit/codex-drop-nonstandard-events.test.ts)
- [tests/unit/combo-stream-readiness-fallback.test.ts](tests/unit/combo-stream-readiness-fallback.test.ts)
- [tests/unit/compression/lite.test.ts](tests/unit/compression/lite.test.ts)
- [tests/unit/context-manager.test.ts](tests/unit/context-manager.test.ts)
- [tests/unit/db-core-extended.test.ts](tests/unit/db-core-extended.test.ts)
- [tests/unit/db-models-extended.test.ts](tests/unit/db-models-extended.test.ts)
- [tests/unit/db-settings-extended.test.ts](tests/unit/db-settings-extended.test.ts)
- [tests/unit/empty-stop-turn-16072.test.ts](tests/unit/empty-stop-turn-16072.test.ts)
- [tests/unit/empty-stream-no-content-8649.test.ts](tests/unit/empty-stream-no-content-8649.test.ts)
- [tests/unit/executor-hyperagent.test.ts](tests/unit/executor-hyperagent.test.ts)
- [tests/unit/gemini-bare-params-schema-4811.test.ts](tests/unit/gemini-bare-params-schema-4811.test.ts)
- [tests/unit/gemini-helper.test.ts](tests/unit/gemini-helper.test.ts)
- [tests/unit/gemini-placeholder-reason-arg.test.ts](tests/unit/gemini-placeholder-reason-arg.test.ts)
- [tests/unit/gemini-to-claude-xml-flush.test.ts](tests/unit/gemini-to-claude-xml-flush.test.ts)
- [tests/unit/issue-15507-pii-responses-text-snapshots.test.ts](tests/unit/issue-15507-pii-responses-text-snapshots.test.ts)
- [tests/unit/issue-19185-encrypted-reasoning-data-not-content.test.ts](tests/unit/issue-19185-encrypted-reasoning-data-not-content.test.ts)
- [tests/unit/issue-19293-mistral-padding-metadata-splice.test.ts](tests/unit/issue-19293-mistral-padding-metadata-splice.test.ts)
- [tests/unit/model-resolver.test.ts](tests/unit/model-resolver.test.ts)
- [tests/unit/openai-to-claude-file-attachments.test.ts](tests/unit/openai-to-claude-file-attachments.test.ts)
- [tests/unit/piiReproduction.test.ts](tests/unit/piiReproduction.test.ts)
- [tests/unit/piiSanitizerCodeSyntax.test.ts](tests/unit/piiSanitizerCodeSyntax.test.ts)
- [tests/unit/piiSanitizerIpv6.test.ts](tests/unit/piiSanitizerIpv6.test.ts)
- [tests/unit/response-sanitizer.test.ts](tests/unit/response-sanitizer.test.ts)
- [tests/unit/responses-continuation-client-payload-survives-cap-truncation.test.ts](tests/unit/responses-continuation-client-payload-survives-cap-truncation.test.ts)
- [tests/unit/runtime-timeouts.test.ts](tests/unit/runtime-timeouts.test.ts)
- [tests/unit/silent-sse-close-7699.test.ts](tests/unit/silent-sse-close-7699.test.ts)
- [tests/unit/stream-failure-event-count.test.ts](tests/unit/stream-failure-event-count.test.ts)
- [tests/unit/stream-handler.test.ts](tests/unit/stream-handler.test.ts)
- [tests/unit/stream-indices.test.ts](tests/unit/stream-indices.test.ts)
- [tests/unit/stream-keeps-generated-images.test.ts](tests/unit/stream-keeps-generated-images.test.ts)
- [tests/unit/stream-payload-collector-cap.test.ts](tests/unit/stream-payload-collector-cap.test.ts)
- [tests/unit/stream-payload-collector.test.ts](tests/unit/stream-payload-collector.test.ts)
- [tests/unit/stream-readiness-content-nonjson.test.ts](tests/unit/stream-readiness-content-nonjson.test.ts)
- [tests/unit/stream-readiness-thinking-liveness.test.ts](tests/unit/stream-readiness-thinking-liveness.test.ts)
- [tests/unit/stream-readiness-zero-byte-signal.test.ts](tests/unit/stream-readiness-zero-byte-signal.test.ts)
- [tests/unit/stream-readiness.test.ts](tests/unit/stream-readiness.test.ts)
- [tests/unit/stream-utils.test.ts](tests/unit/stream-utils.test.ts)
- [tests/unit/streamHelpers.test.ts](tests/unit/streamHelpers.test.ts)
- [tests/unit/streaming-credential-fragments-17291.test.ts](tests/unit/streaming-credential-fragments-17291.test.ts)
- [tests/unit/streaming-credential-incomplete-limit-17291.test.ts](tests/unit/streaming-credential-incomplete-limit-17291.test.ts)
- [tests/unit/streaming-credential-limits-17291.test.ts](tests/unit/streaming-credential-limits-17291.test.ts)
- [tests/unit/streaming-credential-transform.test.ts](tests/unit/streaming-credential-transform.test.ts)
- [tests/unit/streaming-responses-metadata.test.ts](tests/unit/streaming-responses-metadata.test.ts)
- [tests/unit/streamingPiiTransform.test.ts](tests/unit/streamingPiiTransform.test.ts)
- [tests/unit/translator-openai-to-claude.test.ts](tests/unit/translator-openai-to-claude.test.ts)
- [tests/unit/translator-resp-gemini-to-openai.test.ts](tests/unit/translator-resp-gemini-to-openai.test.ts)

</details>



This page details OmniRoute's streaming and Server-Sent Events (SSE) pipeline, covering how streaming responses are handled from upstream providers to the client. It explains the core components involved in creating, processing, parsing, transforming, and managing SSE streams, including readiness checks, timeout management, truncation policies, structured payload collection, and PII/credential stream transformations.

## `createSSEStream` and SSE Parsing

The core of OmniRoute's streaming architecture is the `createSSEStream` function defined in `open-sse/utils/stream.ts` [open-sse/utils/stream.ts:106-112](), which orchestrates the transformation of raw upstream responses into client-compatible SSE streams. It accepts streaming parameters such as `mode`, `sourceFormat`, `provider`, `model`, `connectionId`, and `onComplete` callback hooks [tests/unit/stream-utils.test.ts:124-137]().

Raw data arriving from upstream is parsed and normalized using helper utilities in `open-sse/utils/streamHelpers.ts` and error boundaries in `open-sse/handlers/sseParser.ts`:
*   `parseSSELine`: Extracts and parses a single line of SSE text, stripping ANSI escape codes or control characters.
*   `parseSSEDataPayload`: Parses raw data strings, handling `[DONE]` markers and event types.
*   `createSSEDataLineNormalizer`: Reassembles multi-line data events into unified JSON payloads.
*   `extractSSEErrorMessage` / `extractSSEErrorFrame`: Scans buffered error-only streams (`data: {"error": ...}`) where upstreams return `text/event-stream` instead of a standard JSON error body, preventing fallback overrides from swallowing actionable diagnostics [open-sse/handlers/sseParser.ts:31-96]().
*   `withBodyTimeout`: Protects the pipeline by racing response body reads against `FETCH_BODY_TIMEOUT_MS` to prevent indefinite hangs when upstreams send headers but stall on body chunks [open-sse/utils/stream.ts:131-145]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        UP[("Upstream HTTP Body")] -->|Raw Chunks| CS[open-sse/utils/stream.ts::createSSEStream]
        CS -->|Line Stream| PS[open-sse/utils/streamHelpers.ts::parseSSELine]
        PS -->|Data Payload| NORM[open-sse/utils/streamHelpers.ts::createSSEDataLineNormalizer]
        NORM -->|Error Frame?| ERR[open-sse/handlers/sseParser.ts::extractSSEErrorFrame]
        NORM -->|Valid Stream| OUT["Client-Facing SSE Sink"]
        CS -->|Timeout Guard| BT[open-sse/utils/stream.ts::withBodyTimeout]
    end

    style UP fill:#fff,stroke:#333,stroke-width:2px
    style OUT fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: SSE Parsing and Stream Entry Flow**

Sources:
*   [open-sse/utils/stream.ts:106-145]()
*   [open-sse/utils/streamHelpers.ts:1-36]()
*   [open-sse/handlers/sseParser.ts:31-96]()
*   [tests/unit/stream-utils.test.ts:124-137]()

## Stream Readiness and Heartbeat

Ensuring stream readiness prevents forwarding silent, empty, or invalid streams to clients, enabling smooth fallback across combo targets.

The `ensureStreamReadiness` function in `open-sse/utils/streamReadiness.ts` validates incoming response streams [open-sse/utils/streamReadiness.ts:29]():
*   **Useful Content Inspection**: `hasUsefulValue` inspects deltas for meaningful text, reasoning tokens, tool calls, or compaction outputs, distinguishing genuine reasoning blocks from empty envelopes [open-sse/utils/streamReadiness.ts:116-167]().
*   **Error Frame Detection**: Identifies structured error payloads masquerading as valid content frames.
*   **Parked Streams**: Inspects the `PARKED_STREAM_HEADER` to manage transient states [open-sse/utils/streamReadiness.ts:26-36]().
*   **Heartbeats & Metadata**: Injects synthetic keepalive comments using `buildOmniRouteSseMetadataComment` and `sseCommentsEnabled` to prevent strict proxies from timing out during long upstream thinking phases [open-sse/utils/stream.ts:37-41]().

```mermaid
graph TD
    subgraph "Stream Readiness Architecture"
        S[Incoming Upstream Response] --> R[open-sse/utils/streamReadiness.ts::ensureStreamReadiness]
        R --> HV{hasUsefulValue?}
        HV -- Yes --> OK[Stream Ready for Delivery]
        HV -- No --> ERR{isErrorOnlyStructuredPayload?}
        ERR -- Yes --> FAIL[Fail Stream & Trigger Fallback]
        ERR -- No --> PARK{isParkedResponse?}
        PARK -- Yes --> HOLD[Hold / Park Stream]
        PARK -- No --> TIMEOUT[Stream Readiness Timeout]
        
        OK --> HB[open-sse/utils/stream.ts::buildOmniRouteSseMetadataComment]
        HB --> CLIENT[Client SSE Consumer]
    end
```
**Diagram: Stream Readiness and Validation Pipeline**

Sources:
*   [open-sse/utils/stream.ts:37-41]()
*   [open-sse/utils/streamReadiness.ts:26-36]()
*   [open-sse/utils/streamReadiness.ts:29]()
*   [open-sse/utils/streamReadiness.ts:116-167]()

## Truncation Policy

OmniRoute implements deterministic truncation policies to handle upstream providers cutting off tokens mid-stream (e.g. `max_output_tokens` or connection aborts).

Key components in `open-sse/handlers/sseParser/truncation.ts`:
*   `hasSseDoneMarker`: Detects explicit stream termination markers [open-sse/handlers/sseParser/truncation.ts:8]().
*   `markTruncatedStreamBody`: Annotates incomplete response structures [open-sse/handlers/sseParser/truncation.ts:9]().
*   `isCompleteToolCallArguments`: Verifies that tool argument JSON is well-formed before exposing it to clients [open-sse/handlers/sseParser/truncation.ts:10]().
*   `withholdCutToolCalls`: Strips out or withholds incomplete tool invocations whose JSON boundaries were severed by truncation [open-sse/handlers/sseParser/truncation.ts:11]().
*   Constants like `TRUNCATED_STREAM_FINISH_REASON`, `TRUNCATED_STREAM_CLAUDE_STOP_REASON`, and `TRUNCATED_STREAM_RESPONSES_INCOMPLETE_REASON` map provider-specific cutoffs to standard stop reasons [open-sse/handlers/sseParser/truncation.ts:5-7]().

Sources:
*   [open-sse/handlers/sseParser/truncation.ts:1-12]()

## Payload Collectors

Payload collectors accumulate streaming chunks to assemble metrics, usage tokens, and complete response bodies for logging and usage accounting.

The `createStructuredSSECollector` function in `open-sse/utils/streamPayloadCollector.ts` manages event buffers and summaries [open-sse/utils/streamPayloadCollector.ts:39]():
*   Enforces `maxEvents` and `maxBytes` caps to safeguard memory [open-sse/utils/streamPayloadCollector.ts:14-15]().
*   Feeds every event into format-specific `SummaryReducer` instances to ensure usage metrics reflect the *full* stream even if individual events are truncated [open-sse/utils/streamPayloadCollector.ts:16-25]().
*   `splitConcatenatedToolCallArguments` repairs streams where upstreams emit multiple back-to-back JSON object strings inside tool call arguments without delimiters due to index-collision streaming bugs [open-sse/utils/streamPayloadCollector.ts:145-196]().

```mermaid
graph TD
    subgraph "Code Entity Space: Payload Collection"
        CH[Streaming Chunks] --> COL[open-sse/utils/streamPayloadCollector.ts::createStructuredSSECollector]
        COL -->|Event Capping| EVT[Retained Events Buffer]
        COL -->|Per-Format Reducer| RED[SummaryReducer Ingestion]
        COL -->|Tool Argument Glitch| SPL[open-sse/utils/streamPayloadCollector.ts::splitConcatenatedToolCallArguments]
        SPL --> ACC[Assembled Tool Call Arguments]
        RED --> SUM[Final Stream Summary & Usage]
    end

    style COL fill:#fff,stroke:#333,stroke-width:2px
    style SUM fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Structured SSE Payload Collection & Argument Repair**

Sources:
*   [open-sse/utils/streamPayloadCollector.ts:14-39]()
*   [open-sse/utils/streamPayloadCollector.ts:145-196]()

## PII/Credential Stream Transforms

OmniRoute routes streaming tokens through transformation layers to sanitize Personally Identifiable Information (PII) and shield downstream credentials.

*   **Field Classification**: `classifyField` and `METADATA_KEYS` in `src/lib/sseTextTransform.ts` distinguish user-visible answer text and reasoning tokens from system protocol metadata (`id`, `model`, `finish_reason`, `usage`, `signature`), preventing protocol tokens from being corrupted or spliced into sliding-window text buffers [src/lib/sseTextTransform.ts:22-68](), [src/lib/sseTextTransform.ts:154-168]().
*   **PII & Credential Gates**: `streamingPiiTransform.ts` and `streamingCredentialTransform.ts` apply regex and policy filters on streamed text blocks before they reach the client socket.

Sources:
*   [src/lib/sseTextTransform.ts:22-68]()
*   [src/lib/sseTextTransform.ts:154-168]()
*   `src/lib/streamingPiiTransform.ts`
*   `src/lib/streamingCredentialTransform.ts`

---

# Page: Protocol Translators

# Protocol Translators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/18275-opencode-go-claude-beta-flags.md](changelog.d/fixes/18275-opencode-go-claude-beta-flags.md)
- [changelog.d/fixes/18411-antigravity-claude-tool-result-adjacency.md](changelog.d/fixes/18411-antigravity-claude-tool-result-adjacency.md)
- [changelog.d/fixes/18892-antigravity-claude-implicit-output-cap.md](changelog.d/fixes/18892-antigravity-claude-implicit-output-cap.md)
- [changelog.d/fixes/18895-gemini35-native-thinking-levels.md](changelog.d/fixes/18895-gemini35-native-thinking-levels.md)
- [changelog.d/fixes/19114-upstream-response-limit-counts-decompressed-bytes.md](changelog.d/fixes/19114-upstream-response-limit-counts-decompressed-bytes.md)
- [changelog.d/fixes/19127-request-data-integrity.md](changelog.d/fixes/19127-request-data-integrity.md)
- [changelog.d/fixes/19245-anthropic-passthrough-hygiene.md](changelog.d/fixes/19245-anthropic-passthrough-hygiene.md)
- [changelog.d/fixes/19341-preserve-tool-choice-none.md](changelog.d/fixes/19341-preserve-tool-choice-none.md)
- [changelog.d/fixes/19548-responses-finish-flush-timer.md](changelog.d/fixes/19548-responses-finish-flush-timer.md)
- [changelog.d/fixes/19600-claude-to-gemini-documents.md](changelog.d/fixes/19600-claude-to-gemini-documents.md)
- [changelog.d/fixes/19600-gemini-schema-flatten.md](changelog.d/fixes/19600-gemini-schema-flatten.md)
- [changelog.d/fixes/19600-reused-tool-call-ids.md](changelog.d/fixes/19600-reused-tool-call-ids.md)
- [docs/i18n/pl/docs/security/EGRESS_POLICY.md](docs/i18n/pl/docs/security/EGRESS_POLICY.md)
- [open-sse/config/credentialLoader.ts](open-sse/config/credentialLoader.ts)
- [open-sse/config/providerFieldStrips.ts](open-sse/config/providerFieldStrips.ts)
- [open-sse/config/providers/registry/xai/index.ts](open-sse/config/providers/registry/xai/index.ts)
- [open-sse/executors/antigravity.ts](open-sse/executors/antigravity.ts)
- [open-sse/executors/antigravity/executeAttempt.ts](open-sse/executors/antigravity/executeAttempt.ts)
- [open-sse/executors/antigravity/requestSerializationCopy.ts](open-sse/executors/antigravity/requestSerializationCopy.ts)
- [open-sse/executors/antigravity/streamingPassthrough.ts](open-sse/executors/antigravity/streamingPassthrough.ts)
- [open-sse/executors/base/advisorRecovery.ts](open-sse/executors/base/advisorRecovery.ts)
- [open-sse/executors/base/fieldDowngradeRecovery.ts](open-sse/executors/base/fieldDowngradeRecovery.ts)
- [open-sse/executors/base/maxTokensRecovery.ts](open-sse/executors/base/maxTokensRecovery.ts)
- [open-sse/executors/codex/stripPassthroughRejectedParams.ts](open-sse/executors/codex/stripPassthroughRejectedParams.ts)
- [open-sse/executors/codex/toolCallRepair.ts](open-sse/executors/codex/toolCallRepair.ts)
- [open-sse/executors/opencodeClaudeBeta.ts](open-sse/executors/opencodeClaudeBeta.ts)
- [open-sse/executors/xai.ts](open-sse/executors/xai.ts)
- [open-sse/handlers/chatCore/passthroughHelpers.ts](open-sse/handlers/chatCore/passthroughHelpers.ts)
- [open-sse/handlers/chatCore/translatedRequestFinalize.ts](open-sse/handlers/chatCore/translatedRequestFinalize.ts)
- [open-sse/services/autoCombo/paidModelFilter.ts](open-sse/services/autoCombo/paidModelFilter.ts)
- [open-sse/services/autoCombo/persistence.ts](open-sse/services/autoCombo/persistence.ts)
- [open-sse/services/claudeCodeConstraints.ts](open-sse/services/claudeCodeConstraints.ts)
- [open-sse/services/learnedMaxTokensCaps.ts](open-sse/services/learnedMaxTokensCaps.ts)
- [open-sse/services/reasoningCache.ts](open-sse/services/reasoningCache.ts)
- [open-sse/services/targetRequestSanitizer.ts](open-sse/services/targetRequestSanitizer.ts)
- [open-sse/services/xaiMessageCap.ts](open-sse/services/xaiMessageCap.ts)
- [open-sse/transformer/responsesTransformer.ts](open-sse/transformer/responsesTransformer.ts)
- [open-sse/translator/helpers/claudeHelper.ts](open-sse/translator/helpers/claudeHelper.ts)
- [open-sse/translator/helpers/geminiHelper.ts](open-sse/translator/helpers/geminiHelper.ts)
- [open-sse/translator/helpers/responsesApiHelper.ts](open-sse/translator/helpers/responsesApiHelper.ts)
- [open-sse/translator/helpers/responsesToolHistory.ts](open-sse/translator/helpers/responsesToolHistory.ts)
- [open-sse/translator/helpers/toolArguments.ts](open-sse/translator/helpers/toolArguments.ts)
- [open-sse/translator/helpers/toolCallShim.ts](open-sse/translator/helpers/toolCallShim.ts)
- [open-sse/translator/index.ts](open-sse/translator/index.ts)
- [open-sse/translator/paramSupport.ts](open-sse/translator/paramSupport.ts)
- [open-sse/translator/request/claude-to-gemini.ts](open-sse/translator/request/claude-to-gemini.ts)
- [open-sse/translator/request/claude-to-openai.ts](open-sse/translator/request/claude-to-openai.ts)
- [open-sse/translator/request/openai-responses.ts](open-sse/translator/request/openai-responses.ts)
- [open-sse/translator/request/openai-responses/toResponses.ts](open-sse/translator/request/openai-responses/toResponses.ts)
- [open-sse/translator/request/openai-to-claude.ts](open-sse/translator/request/openai-to-claude.ts)
- [open-sse/translator/request/openai-to-claude/toolResultAdjacency.ts](open-sse/translator/request/openai-to-claude/toolResultAdjacency.ts)
- [open-sse/translator/request/openai-to-gemini.ts](open-sse/translator/request/openai-to-gemini.ts)
- [open-sse/translator/request/openai-to-gemini/helpers.ts](open-sse/translator/request/openai-to-gemini/helpers.ts)
- [open-sse/translator/response/openai-responses.ts](open-sse/translator/response/openai-responses.ts)
- [open-sse/translator/response/openai-responses/eventEmitter.ts](open-sse/translator/response/openai-responses/eventEmitter.ts)
- [open-sse/translator/response/openai-responses/pureHelpers.ts](open-sse/translator/response/openai-responses/pureHelpers.ts)
- [open-sse/translator/response/openai-responses/toolCallLocalIndex.ts](open-sse/translator/response/openai-responses/toolCallLocalIndex.ts)
- [open-sse/translator/response/openai-responses/toolSchemas.ts](open-sse/translator/response/openai-responses/toolSchemas.ts)
- [open-sse/utils/byteQueueStrategy.ts](open-sse/utils/byteQueueStrategy.ts)
- [open-sse/utils/readableCompaction.ts](open-sse/utils/readableCompaction.ts)
- [open-sse/utils/reasoningContentInjector.ts](open-sse/utils/reasoningContentInjector.ts)
- [open-sse/utils/responsesInputNormalization.ts](open-sse/utils/responsesInputNormalization.ts)
- [open-sse/utils/socksConnectorWithFamily.ts](open-sse/utils/socksConnectorWithFamily.ts)
- [src/app/api/cache/reasoning/route.ts](src/app/api/cache/reasoning/route.ts)
- [src/app/api/models/openrouter-catalog/route.ts](src/app/api/models/openrouter-catalog/route.ts)
- [src/lib/db/reasoningCache.ts](src/lib/db/reasoningCache.ts)
- [src/lib/jobs/reasoningCacheCleanupJob.ts](src/lib/jobs/reasoningCacheCleanupJob.ts)
- [src/shared/utils/freeModels.ts](src/shared/utils/freeModels.ts)
- [src/shared/utils/payloadFreeEvidence.ts](src/shared/utils/payloadFreeEvidence.ts)
- [tests/integration/tool-choice-none-outbound.test.ts](tests/integration/tool-choice-none-outbound.test.ts)
- [tests/unit/agentrouter-glm-thinking-adaptive-map.test.ts](tests/unit/agentrouter-glm-thinking-adaptive-map.test.ts)
- [tests/unit/antigravity-claude-alias-tool-result-order-18411.test.ts](tests/unit/antigravity-claude-alias-tool-result-order-18411.test.ts)
- [tests/unit/antigravity-claude-prefill-strip.test.ts](tests/unit/antigravity-claude-prefill-strip.test.ts)
- [tests/unit/antigravity-headers-budget.test.ts](tests/unit/antigravity-headers-budget.test.ts)
- [tests/unit/antigravity-request-serialization-copy.test.ts](tests/unit/antigravity-request-serialization-copy.test.ts)
- [tests/unit/antigravity-streaming-passthrough.test.ts](tests/unit/antigravity-streaming-passthrough.test.ts)
- [tests/unit/antigravity-thinking-config-preservation.test.ts](tests/unit/antigravity-thinking-config-preservation.test.ts)
- [tests/unit/api-models-hide-paid-6328.test.ts](tests/unit/api-models-hide-paid-6328.test.ts)
- [tests/unit/autoCombo/paid-model-filter-6512.test.ts](tests/unit/autoCombo/paid-model-filter-6512.test.ts)
- [tests/unit/autolearn-deprecated-param-executor.test.ts](tests/unit/autolearn-deprecated-param-executor.test.ts)
- [tests/unit/base-advisor-undecryptable-retry.test.ts](tests/unit/base-advisor-undecryptable-retry.test.ts)
- [tests/unit/base-thinking-unsupported-retry.test.ts](tests/unit/base-thinking-unsupported-retry.test.ts)
- [tests/unit/cc-compatible-provider.test.ts](tests/unit/cc-compatible-provider.test.ts)
- [tests/unit/chat-route-coverage.test.ts](tests/unit/chat-route-coverage.test.ts)
- [tests/unit/chatcore-translation-paths.test.ts](tests/unit/chatcore-translation-paths.test.ts)
- [tests/unit/chatgpt-composer-selector.test.ts](tests/unit/chatgpt-composer-selector.test.ts)
- [tests/unit/claude-code-parity.test.ts](tests/unit/claude-code-parity.test.ts)
- [tests/unit/claude-context-1m-client-beta-forward.test.ts](tests/unit/claude-context-1m-client-beta-forward.test.ts)
- [tests/unit/claude-passthrough-manual-thinking-no-final-block.test.ts](tests/unit/claude-passthrough-manual-thinking-no-final-block.test.ts)
- [tests/unit/claude-passthrough-unsigned-thinking-12917.test.ts](tests/unit/claude-passthrough-unsigned-thinking-12917.test.ts)
- [tests/unit/claude-prepare-request-preserve-fallback.test.ts](tests/unit/claude-prepare-request-preserve-fallback.test.ts)
- [tests/unit/claude-thinking-temperature-18636.test.ts](tests/unit/claude-thinking-temperature-18636.test.ts)
- [tests/unit/claude-to-gemini-documents.test.ts](tests/unit/claude-to-gemini-documents.test.ts)
- [tests/unit/claude-to-gemini-tool-result-image.test.ts](tests/unit/claude-to-gemini-tool-result-image.test.ts)
- [tests/unit/claude-to-openai-mid-system-user-normalize.test.ts](tests/unit/claude-to-openai-mid-system-user-normalize.test.ts)
- [tests/unit/claude-to-openai-system-role-6954.test.ts](tests/unit/claude-to-openai-system-role-6954.test.ts)
- [tests/unit/claude-unknown-block-types-4383.test.ts](tests/unit/claude-unknown-block-types-4383.test.ts)
- [tests/unit/claude-url-image-source.test.ts](tests/unit/claude-url-image-source.test.ts)
- [tests/unit/codex-responses-passthrough-strip-3317.test.ts](tests/unit/codex-responses-passthrough-strip-3317.test.ts)
- [tests/unit/context-handoff-native-passthrough-bug.test.ts](tests/unit/context-handoff-native-passthrough-bug.test.ts)
- [tests/unit/db/encryption-error-handling.test.mjs](tests/unit/db/encryption-error-handling.test.mjs)
- [tests/unit/executor-antigravity.test.ts](tests/unit/executor-antigravity.test.ts)
- [tests/unit/executor-xai-chat-to-responses-10165.test.ts](tests/unit/executor-xai-chat-to-responses-10165.test.ts)
- [tests/unit/executor-xai.test.ts](tests/unit/executor-xai.test.ts)
- [tests/unit/executors-strip-unsupported-params.test.ts](tests/unit/executors-strip-unsupported-params.test.ts)
- [tests/unit/field-400-downgrade.test.ts](tests/unit/field-400-downgrade.test.ts)
- [tests/unit/free-model-catalog.test.ts](tests/unit/free-model-catalog.test.ts)
- [tests/unit/free-models-isfree.test.ts](tests/unit/free-models-isfree.test.ts)
- [tests/unit/free-verdict-no-radar-resolution.test.ts](tests/unit/free-verdict-no-radar-resolution.test.ts)
- [tests/unit/gemini-array-items.test.ts](tests/unit/gemini-array-items.test.ts)
- [tests/unit/gemini-flash-lite-thinking-zero.test.ts](tests/unit/gemini-flash-lite-thinking-zero.test.ts)
- [tests/unit/gemini-function-response-ref-sanitization.test.ts](tests/unit/gemini-function-response-ref-sanitization.test.ts)
- [tests/unit/gemini-functionresponse-last-4802.test.ts](tests/unit/gemini-functionresponse-last-4802.test.ts)
- [tests/unit/gemini-schema-flatten.test.ts](tests/unit/gemini-schema-flatten.test.ts)
- [tests/unit/gemini35-native-thinking-level.test.ts](tests/unit/gemini35-native-thinking-level.test.ts)
- [tests/unit/groq-field-strip-wiring.test.ts](tests/unit/groq-field-strip-wiring.test.ts)
- [tests/unit/issue-13431-responses-post-keepalive-error-frame.test.ts](tests/unit/issue-13431-responses-post-keepalive-error-frame.test.ts)
- [tests/unit/kimi-coding-translator.test.ts](tests/unit/kimi-coding-translator.test.ts)
- [tests/unit/learned-max-tokens-caps.test.ts](tests/unit/learned-max-tokens-caps.test.ts)
- [tests/unit/models-db-isfree.test.ts](tests/unit/models-db-isfree.test.ts)
- [tests/unit/moonshot-k3.test.ts](tests/unit/moonshot-k3.test.ts)
- [tests/unit/nonstream-usage-cache-tokens.test.ts](tests/unit/nonstream-usage-cache-tokens.test.ts)
- [tests/unit/notrack-web.test.ts](tests/unit/notrack-web.test.ts)
- [tests/unit/openai-to-claude-strip-empty-signature-6953.test.ts](tests/unit/openai-to-claude-strip-empty-signature-6953.test.ts)
- [tests/unit/openai-to-claude-toolcall-keying.test.ts](tests/unit/openai-to-claude-toolcall-keying.test.ts)
- [tests/unit/openai-to-claude-undefined-signature-12105.test.ts](tests/unit/openai-to-claude-undefined-signature-12105.test.ts)
- [tests/unit/opencode-go-claude-beta.test.ts](tests/unit/opencode-go-claude-beta.test.ts)
- [tests/unit/param-filters-auto-learn.test.ts](tests/unit/param-filters-auto-learn.test.ts)
- [tests/unit/param-support-claude-diagnostics.test.ts](tests/unit/param-support-claude-diagnostics.test.ts)
- [tests/unit/param-support-opencode-task-budget.test.ts](tests/unit/param-support-opencode-task-budget.test.ts)
- [tests/unit/provider-field-strips.test.ts](tests/unit/provider-field-strips.test.ts)
- [tests/unit/providerModelMutationSchema-isfree.test.ts](tests/unit/providerModelMutationSchema-isfree.test.ts)
- [tests/unit/read-tool-client-schema.test.ts](tests/unit/read-tool-client-schema.test.ts)
- [tests/unit/reasoning-cache.test.ts](tests/unit/reasoning-cache.test.ts)
- [tests/unit/reasoning-replay-deepseek-v4-point-release-13430.test.ts](tests/unit/reasoning-replay-deepseek-v4-point-release-13430.test.ts)
- [tests/unit/reasoningContentInjector.test.ts](tests/unit/reasoningContentInjector.test.ts)
- [tests/unit/repro-6951.test.ts](tests/unit/repro-6951.test.ts)
- [tests/unit/repro-7023.test.ts](tests/unit/repro-7023.test.ts)
- [tests/unit/responses-chat-translation-gaps.test.ts](tests/unit/responses-chat-translation-gaps.test.ts)
- [tests/unit/responses-done-terminal-event.test.ts](tests/unit/responses-done-terminal-event.test.ts)
- [tests/unit/responses-readable-compaction.test.ts](tests/unit/responses-readable-compaction.test.ts)
- [tests/unit/responses-to-chat-no-tools-tool-choice-12141.test.ts](tests/unit/responses-to-chat-no-tools-tool-choice-12141.test.ts)
- [tests/unit/responses-tool-history-flag.test.ts](tests/unit/responses-tool-history-flag.test.ts)
- [tests/unit/responses-tool-search-call-skip.test.ts](tests/unit/responses-tool-search-call-skip.test.ts)
- [tests/unit/responses-transformer-deferred-completion-timer.test.ts](tests/unit/responses-transformer-deferred-completion-timer.test.ts)
- [tests/unit/responses-transformer.test.ts](tests/unit/responses-transformer.test.ts)
- [tests/unit/responses-translation-fixes.test.ts](tests/unit/responses-translation-fixes.test.ts)
- [tests/unit/responses-usage-trailing-6906.test.ts](tests/unit/responses-usage-trailing-6906.test.ts)
- [tests/unit/reused-tool-call-id-across-turns.test.ts](tests/unit/reused-tool-call-id-across-turns.test.ts)
- [tests/unit/socks-connect-timeout-e2e.test.ts](tests/unit/socks-connect-timeout-e2e.test.ts)
- [tests/unit/socks-connect-timeout.test.ts](tests/unit/socks-connect-timeout.test.ts)
- [tests/unit/socks-connector-family.test.ts](tests/unit/socks-connector-family.test.ts)
- [tests/unit/stream-deferred-completion-timer.test.ts](tests/unit/stream-deferred-completion-timer.test.ts)
- [tests/unit/tool-call-arguments-normalize.test.ts](tests/unit/tool-call-arguments-normalize.test.ts)
- [tests/unit/tool-choice-schema-normalization.test.ts](tests/unit/tool-choice-schema-normalization.test.ts)
- [tests/unit/translator-antigravity-claude-result-order.test.ts](tests/unit/translator-antigravity-claude-result-order.test.ts)
- [tests/unit/translator-claude-helper-thinking.test.ts](tests/unit/translator-claude-helper-thinking.test.ts)
- [tests/unit/translator-claude-to-gemini.test.ts](tests/unit/translator-claude-to-gemini.test.ts)
- [tests/unit/translator-claude-to-openai.test.ts](tests/unit/translator-claude-to-openai.test.ts)
- [tests/unit/translator-gemini-consecutive-role-2191.test.ts](tests/unit/translator-gemini-consecutive-role-2191.test.ts)
- [tests/unit/translator-helper-branches.test.ts](tests/unit/translator-helper-branches.test.ts)
- [tests/unit/translator-openai-responses-empty-tool-calls.test.ts](tests/unit/translator-openai-responses-empty-tool-calls.test.ts)
- [tests/unit/translator-openai-responses-req.test.ts](tests/unit/translator-openai-responses-req.test.ts)
- [tests/unit/translator-openai-to-gemini.test.ts](tests/unit/translator-openai-to-gemini.test.ts)
- [tests/unit/translator-request-openai-responses.test.ts](tests/unit/translator-request-openai-responses.test.ts)
- [tests/unit/translator-resp-openai-responses.test.ts](tests/unit/translator-resp-openai-responses.test.ts)
- [tests/unit/translator-responses-cache-usage.test.ts](tests/unit/translator-responses-cache-usage.test.ts)
- [tests/unit/translator-tool-call-shim.test.ts](tests/unit/translator-tool-call-shim.test.ts)
- [tests/unit/translator-tool-result-json-passthrough.test.ts](tests/unit/translator-tool-result-json-passthrough.test.ts)
- [tests/unit/xai-message-cap.test.ts](tests/unit/xai-message-cap.test.ts)
- [tests/unit/xai-oauth-provider.test.ts](tests/unit/xai-oauth-provider.test.ts)

</details>



## Purpose and scope

OmniRoute’s protocol translators adapt request and response payloads between client-facing API formats and upstream provider formats. This page focuses on the translator registry and the visible translation paths for OpenAI Chat Completions, OpenAI Responses, Claude, and Gemini, including tool-call compatibility, reasoning fields, and schema coercion. [open-sse/translator/index.ts:1-59]()

Sources: [open-sse/translator/index.ts:1-59]()

## Request Translation

Request translation converts a request body from one protocol format to another. The translator package bootstraps its registry, then uses registry lookup functions to obtain request and response translators. Before or around format-specific conversion, the package also imports helpers for tool-history repair, Claude preparation, schema coercion, role normalization, media integrity, reasoning policy, and Responses input normalization. [open-sse/translator/index.ts:1-59]()

### Data Flow

The central translator module initializes the registry with `bootstrapTranslatorRegistry()` and exports `register` for translator registration. Request normalization in that module includes handling Responses-shaped input and promoting Chat-style request fields such as `messages`, token limits, response format, and `reasoning_effort` into their Responses equivalents. [open-sse/translator/index.ts:29-59]()

At a high level, the translator path is:

1. Select a request translator by source and target format through `getRequestTranslator`. [open-sse/translator/index.ts:29-30]()
2. Normalize common request shapes and apply applicable shared transformations, including tool-history repair, schema coercion, reasoning policy, and role normalization. [open-sse/translator/index.ts:1-57]()
3. Convert protocol-specific message, tool, reasoning, and media representations in the selected translator. For example, `openaiToClaudeRequest` builds a Claude-shaped request, while the OpenAI-to-Gemini translator constructs Gemini `contents`, generation configuration, tools, and tool-calling configuration. [open-sse/translator/request/openai-to-claude.ts:153-179](), [open-sse/translator/request/openai-to-gemini.ts:98-112]()
4. Pass the translated body onward to the executor and upstream path. The provided translator excerpts establish the translation functions and registry, but do not show the full dispatch call site. [open-sse/translator/index.ts:29-30]()

Sources: [open-sse/translator/index.ts:1-59](), [open-sse/translator/request/openai-to-claude.ts:153-179](), [open-sse/translator/request/openai-to-gemini.ts:98-112]()

### Translator Path: Concepts to Code Entities

The diagram maps protocol-level concepts to names that can be searched in the codebase. The supplied sources show registry initialization and the named request translators; they do not expose the full route-to-executor dispatch path. [open-sse/translator/index.ts:29-30](), [open-sse/translator/request/openai-to-claude.ts:153-179](), [open-sse/translator/request/openai-to-gemini.ts:98-112]()

**Diagram: Request translation concepts mapped to code**

```mermaid
flowchart LR
    Client["Client protocol request"]
    Registry["bootstrapTranslatorRegistry()"]
    Lookup["getRequestTranslator()"]
    Chat["OpenAI Chat Completions"]
    Claude["openaiToClaudeRequest()"]
    Gemini["openai-to-gemini translator"]
    Responses["normalizeOpenAIResponsesRequest()"]
    Upstream["Provider-shaped request"]

    Client --> Registry
    Registry --> Lookup
    Lookup --> Chat
    Chat --> Claude
    Chat --> Gemini
    Chat --> Responses
    Claude --> Upstream
    Gemini --> Upstream
    Responses --> Upstream
```

Sources: [open-sse/translator/index.ts:29-30](), [open-sse/translator/index.ts:88-167](), [open-sse/translator/request/openai-to-claude.ts:153-179](), [open-sse/translator/request/openai-to-gemini.ts:98-112]()

### Key Request Translators

#### OpenAI Chat Completions to OpenAI Responses API (`openaiToOpenAIResponsesRequest`)

The Chat-to-Responses conversion is implemented in `open-sse/translator/request/openai-responses/toResponses.ts` and re-exported by `open-sse/translator/request/openai-responses.ts`. The available sources identify the function and its role but do not include the implementation body, so detailed field-by-field conversion behavior is not described here. [open-sse/translator/request/openai-responses.ts:23-45]()

Sources: [open-sse/translator/request/openai-responses.ts:23-45]()

#### OpenAI Responses API to OpenAI Chat Completions

The Responses-to-Chat request module documents the protocol distinction: Responses uses `input` and `instructions`, while Chat Completions uses `messages`. It imports `normalizeResponsesInputForChat`, tool collection and namespace helpers, historical tool-identity handling, argument coercion, and schema helpers. [open-sse/translator/request/openai-responses.ts:1-26]()

The visible helpers handle tool outputs that Chat Completions cannot represent directly. `toolOutputContentToString` extracts text parts, substitutes a placeholder for `input_image` parts in text-only tool results, and falls back to JSON serialization for other content. `toolOutputImagesToChatParts` can separately lift eligible `input_image` parts into Chat `image_url` parts; older tool-output images can be dropped to bound request size. [open-sse/translator/request/openai-responses.ts:47-83](), [open-sse/translator/request/openai-responses.ts:85-118](), [open-sse/translator/request/openai-responses.ts:135-174]()

Sources: [open-sse/translator/request/openai-responses.ts:1-26](), [open-sse/translator/request/openai-responses.ts:47-83](), [open-sse/translator/request/openai-responses.ts:85-118](), [open-sse/translator/request/openai-responses.ts:135-174]()

#### OpenAI Chat Completions to Claude (`openaiToClaudeRequest`)

`openaiToClaudeRequest` is defined in `open-sse/translator/request/openai-to-claude.ts`. It builds a Claude-shaped request with `model`, `max_tokens`, `stream`, `messages`, and optional fields such as `system`, `tools`, `tool_choice`, and `thinking`. [open-sse/translator/request/openai-to-claude.ts:153-179]()

The translator uses Claude-specific helpers for schema and tool-ID normalization, thinking configuration and budget fitting, tool-result adjacency, tool-definition unwrapping, tool-result IDs, and image blocks. It uses `CLAUDE_OAUTH_TOOL_PREFIX` (`proxy_`) as a tool-name prefix where applicable, with a per-request option to disable the prefix. [open-sse/translator/request/openai-to-claude.ts:4-25]()

The request also handles empty text blocks and nested cache-control placement: `stripEmptyTextBlocks` removes empty text blocks recursively inside tool results, while `hoistNestedToolResultCacheControl` extracts a nested cache-control marker for placement at the tool-result level. [open-sse/translator/request/openai-to-claude.ts:69-103](), [open-sse/translator/request/openai-to-claude.ts:105-134]()

Sources: [open-sse/translator/request/openai-to-claude.ts:4-25](), [open-sse/translator/request/openai-to-claude.ts:69-103](), [open-sse/translator/request/openai-to-claude.ts:105-179]()

#### Claude to OpenAI Chat Completions (`claudeToOpenAIRequest`)

`claudeToOpenAIRequest` converts Claude requests and tool/media history to OpenAI request format. Before conversion, `hoistSystemDirectiveEffort` can move the last system-message `output_config.effort` directive to top-level `output_config.effort`, allowing earlier processing stages to see it. [open-sse/translator/request/claude-to-openai.ts:48-77](), [open-sse/translator/request/claude-to-openai.ts:151-153]()

The converter strips an Anthropic billing-header line from system text and normalizes object tool schemas by adding `properties: {}` when an object schema omits `properties`. It also contains mappings for Claude server-side web search, service tiers, and reasoning effort. [open-sse/translator/request/claude-to-openai.ts:14-46](), [open-sse/translator/request/claude-to-openai.ts:87-149]()

Sources: [open-sse/translator/request/claude-to-openai.ts:14-77](), [open-sse/translator/request/claude-to-openai.ts:87-153]()

#### OpenAI Chat Completions to Gemini

The OpenAI-to-Gemini translator builds Gemini request structures, including `contents`, `generationConfig`, `systemInstruction`, `tools`, and `toolConfig`. Its `convertOpenAIToolChoiceToGemini` helper maps OpenAI tool choices to Gemini function-calling modes: `none` to `NONE`, `required` or `any` to `ANY`, a named function choice to `ANY` with an allowed function name, and other or absent choices to `VALIDATED`. [open-sse/translator/request/openai-to-gemini.ts:98-112](), [open-sse/translator/request/openai-to-gemini.ts:114-144]()

The translator imports helpers for Gemini content parts, thinking configuration, tool sanitization, schema cleanup, tool-call IDs, historical tool context, and content-role normalization. It also represents an Antigravity Cloud Code request envelope separately from a standard Gemini request. [open-sse/translator/request/openai-to-gemini.ts:14-63](), [open-sse/translator/request/openai-to-gemini.ts:159-184]()

Sources: [open-sse/translator/request/openai-to-gemini.ts:14-63](), [open-sse/translator/request/openai-to-gemini.ts:98-144](), [open-sse/translator/request/openai-to-gemini.ts:159-184]()

#### Claude to Gemini

`claude-to-gemini.ts` converts Claude media blocks into Gemini parts. HTTPS URL images become `fileData.fileUri`; base64 documents become `inlineData`; HTTPS URL documents become `fileData`; and text-source documents become text parts. Non-HTTPS URL images and documents are not mapped by the shown URL helpers. [open-sse/translator/request/claude-to-gemini.ts:39-94]()

The translator also merges trailing text around function responses into the response payload, supporting cases where text and tool-result content occur together in a Claude history. [open-sse/translator/request/claude-to-gemini.ts:96-163]()

Sources: [open-sse/translator/request/claude-to-gemini.ts:39-94](), [open-sse/translator/request/claude-to-gemini.ts:96-163]()

### Request Translation Diagram

This diagram connects the client-visible protocols to the named translator entities and representative conversions described above. [open-sse/translator/index.ts:29-30](), [open-sse/translator/request/openai-to-claude.ts:153-179](), [open-sse/translator/request/openai-to-gemini.ts:98-144](), [open-sse/translator/request/openai-responses.ts:1-26]()

**Diagram: Protocols and request translator entities**

```mermaid
flowchart LR
    OpenAIChat["OpenAI Chat Completions"]
    OpenAIResponses["OpenAI Responses input and instructions"]
    Claude["Claude messages and content blocks"]
    Gemini["Gemini contents and parts"]
    Registry["getRequestTranslator()"]
    ChatClaude["openaiToClaudeRequest()"]
    ClaudeChat["claudeToOpenAIRequest()"]
    ChatGemini["openai-to-gemini translator"]
    ClaudeGemini["claude-to-gemini translator"]
    ResponsesChat["normalizeResponsesInputForChat"]
    ChatResponses["openaiToOpenAIResponsesRequest"]

    Registry --> ChatClaude
    Registry --> ClaudeChat
    Registry --> ChatGemini
    Registry --> ClaudeGemini
    Registry --> ResponsesChat
    Registry --> ChatResponses

    OpenAIChat --> ChatClaude --> Claude
    Claude --> ClaudeChat --> OpenAIChat
    OpenAIChat --> ChatGemini --> Gemini
    Claude --> ClaudeGemini --> Gemini
    OpenAIResponses --> ResponsesChat --> OpenAIChat
    OpenAIChat --> ChatResponses --> OpenAIResponses
```

Sources: [open-sse/translator/index.ts:29-30](), [open-sse/translator/request/openai-to-claude.ts:153-179](), [open-sse/translator/request/claude-to-openai.ts:151-153](), [open-sse/translator/request/openai-to-gemini.ts:98-144](), [open-sse/translator/request/claude-to-gemini.ts:1-37](), [open-sse/translator/request/openai-responses.ts:1-26](), [open-sse/translator/request/openai-responses.ts:43-45]()

## Response Translation

Response translation converts upstream response data into a client-facing format. The shown response translator `openai-responses.ts` converts Chat Completions streaming chunks into Responses API events; the module’s header explicitly describes that direction. [open-sse/translator/response/openai-responses.ts:1-5]()

The response translator imports helpers for tool-call lifecycle management, argument delta accumulation, response event emission, text snapshots, reasoning extraction, terminal status, usage details, and error projection. [open-sse/translator/response/openai-responses.ts:5-56]()

### Data Flow

1. The response translator receives Chat Completions stream chunks for conversion to Responses events. [open-sse/translator/response/openai-responses.ts:1-5]()
2. Tool-call argument fragments are accumulated, and lifecycle helpers manage tool items and their event sequence. [open-sse/translator/response/openai-responses.ts:7-11](), [open-sse/translator/response/openai-responses.ts:40-47]()
3. Text deltas and snapshots are tracked for Responses output items. [open-sse/translator/response/openai-responses.ts:47-56]()
4. Reasoning values and terminal status are handled through dedicated helpers; failures can be projected into the expected stream form. [open-sse/translator/response/openai-responses.ts:10-30]()
5. Usage details and cache-related fields are normalized using imported usage helpers. [open-sse/translator/response/openai-responses.ts:6-17]()

Sources: [open-sse/translator/response/openai-responses.ts:1-56]()

### Key Response Translators

#### OpenAI Chat Completions to OpenAI Responses API

`openai-sse` response translation maintains tool-call and text state while emitting Responses API events. The translator imports `translatorToolCallLifecycle`, `createEventEmitter`, tool-item synthesis helpers, and text-snapshot helpers to support that conversion. [open-sse/translator/response/openai-responses.ts:8-9](), [open-sse/translator/response/openai-responses.ts:31-56]()

Tool-call argument deltas are appended incrementally. The module includes `escapeJsonStringValues`, which carries string/escape scan state across fragments and escapes literal control characters inside JSON string values. [open-sse/translator/response/openai-responses.ts:73-137]()

The module also imports reasoning and usage helpers, including `getReadableReasoningValue`, `resolveResponsesCacheUsageDetails`, `normalizeResponsesContextUsage`, and `pickCacheCreationTokens`. [open-sse/translator/response/openai-responses.ts:13-17]()

Sources: [open-sse/translator/response/openai-responses.ts:1-56](), [open-sse/translator/response/openai-responses.ts:73-137]()

#### Responses API stream transformation

`responsesTransformer.ts` describes a transformer that converts Chat Completions SSE into Codex Responses API SSE format. `normalizeResponsesUsage` accepts different naming conventions for input, output, cached, and reasoning token counts, then returns Responses-shaped usage fields. [open-sse/transformer/responsesTransformer.ts:26-30](), [open-sse/transformer/responsesTransformer.ts:76-169]()

Sources: [open-sse/transformer/responsesTransformer.ts:26-30](), [open-sse/transformer/responsesTransformer.ts:76-169]()

### Response Translation Diagram

This diagram maps the response concepts to the concrete translator and transformer entities visible in the supplied sources. [open-sse/translator/response/openai-responses.ts:1-56](), [open-sse/transformer/responsesTransformer.ts:26-30](), [open-sse/transformer/responsesTransformer.ts:76-169]()

**Diagram: Response translation concepts and code entities**

```mermaid
flowchart LR
    ChatChunks["Chat Completions stream chunks"]
    Translator["openai-responses.ts"]
    ToolLifecycle["translatorToolCallLifecycle"]
    Arguments["appendToolCallArgumentDelta"]
    TextSnapshots["synthesizeTextSnapshots helpers"]
    Reasoning["getReadableReasoningValue"]
    Usage["normalizeResponsesUsage()"]
    Events["createEventEmitter"]
    ResponsesEvents["Responses API SSE events"]

    ChatChunks --> Translator
    Translator --> ToolLifecycle
    Translator --> Arguments
    Translator --> TextSnapshots
    Translator --> Reasoning
    Translator --> Usage
    ToolLifecycle --> Events
    Arguments --> Events
    TextSnapshots --> Events
    Reasoning --> Events
    Usage --> Events
    Events --> ResponsesEvents
```

Sources: [open-sse/translator/response/openai-responses.ts:1-56](), [open-sse/transformer/responsesTransformer.ts:76-169]()

## Tool Call Shims

Tool-call shims bridge differences in how protocols represent declarations, calls, results, IDs, and streaming argument fragments.

The translator package imports shared helpers to ensure tool-call IDs, repair missing tool responses, repair displaced tool results, and strip orphaned tool results. These are part of the common translator setup. [open-sse/translator/index.ts:1-7]()

The OpenAI-to-Claude converter imports helpers for unwrapping tool definitions, resolving tool-result IDs, and enforcing tool-result adjacency. Its Claude OAuth path can prefix tool names with `proxy_`, and its request types represent Claude tools with `name`, `description`, and `input_schema`. [open-sse/translator/request/openai-to-claude.ts:15-25](), [open-sse/translator/request/openai-to-claude.ts:50-67]()

The OpenAI-to-Gemini translator normalizes tool-call IDs and validates chronological tool-call IDs through its tool-call ID helper module. It also maps OpenAI `tool_choice` to Gemini’s `functionCallingConfig`. [open-sse/translator/request/openai-to-gemini.ts:41-44](), [open-sse/translator/request/openai-to-gemini.ts:114-144]()

On response streams, `appendToolCallArgumentDelta`, `translatorToolCallLifecycle`, `buildResponsesToolCallItem`, and tool-call synthesis helpers are imported by the Chat-to-Responses translator. [open-sse/translator/response/openai-responses.ts:7-11](), [open-sse/translator/response/openai-responses.ts:31-47]()

Sources: [open-sse/translator/index.ts:1-7](), [open-sse/translator/request/openai-to-claude.ts:15-25](), [open-sse/translator/request/openai-to-claude.ts:50-67](), [open-sse/translator/request/openai-to-gemini.ts:41-44](), [open-sse/translator/request/openai-to-gemini.ts:114-144](), [open-sse/translator/response/openai-responses.ts:7-47]()

## Reasoning Fields

Reasoning fields differ across protocol formats and provider implementations. The translator package imports helpers for reasoning placeholders, reasoning input policy, reasoning effort normalization, model capability checks, and reasoning replay. [open-sse/translator/index.ts:19-21](), [open-sse/translator/index.ts:33-57]()

For Responses requests, `promoteStrayReasoningEffort` converts a top-level `reasoning_effort` to `reasoning.effort` when no `reasoning` field already exists, then removes the top-level field. `normalizeOpenAIResponsesRequest` also handles Chat-shaped bodies by promoting `messages` to `input`, mapping token limits to `max_output_tokens`, and converting `response_format` to `text.format`. [open-sse/translator/index.ts:88-113](), [open-sse/translator/index.ts:115-167]()

For Claude-to-OpenAI conversion, system-message `output_config.effort` directives are hoisted to top-level `output_config.effort` before subsequent processing. [open-sse/translator/request/claude-to-openai.ts:48-77]()

Claude helper logic distinguishes replayable thinking data from placeholders and unsigned blocks. It can remove unsigned historical thinking blocks and disable manual thinking when the final assistant turn lacks a suitable thinking block. [open-sse/translator/helpers/claudeHelper.ts:11-42](), [open-sse/translator/helpers/claudeHelper.ts:59-86]()

Sources: [open-sse/translator/index.ts:19-21](), [open-sse/translator/index.ts:33-57](), [open-sse/translator/index.ts:88-167](), [open-sse/translator/request/claude-to-openai.ts:48-77](), [open-sse/translator/helpers/claudeHelper.ts:11-42](), [open-sse/translator/helpers/claudeHelper.ts:59-86]()

## Schema Coercion

Schema coercion adapts tool schemas and arguments to the target protocol’s accepted subset.

The translator package imports `coerceToolSchemas`, tool-description sanitizers, and helpers that inject optional-field omissions or empty reasoning content for tool calls. [open-sse/translator/index.ts:22-28]()

For Gemini, `GEMINI_UNSUPPORTED_SCHEMA_KEYS` enumerates schema keywords that should be removed because the Gemini-compatible schema surface does not accept them. The list includes constraints and annotations such as `multipleOf`, `strict`, `encrypted`, `cache_control`, and tuple-related keywords. The helper comments explicitly note that `pattern` is intentionally retained. [open-sse/translator/helpers/geminiHelper.ts:12-45](), [open-sse/translator/helpers/geminiHelper.ts:72-90]()

The OpenAI-to-Claude request path imports `normalizeClaudeToolInputSchema` and `sanitizeToolId`; the Claude-to-OpenAI path normalizes object schemas by supplying `properties: {}` when absent. [open-sse/translator/request/openai-to-claude.ts:4-5](), [open-sse/translator/request/claude-to-openai.ts:27-40]()

On the response side, tool-call argument fragments may contain literal newlines, tabs, or carriage returns inside JSON string values. `escapeJsonStringValues` preserves scanning state across chunks and escapes those characters inside strings so the reassembled argument remains valid JSON. [open-sse/translator/response/openai-responses.ts:73-137]()

Sources: [open-sse/translator/index.ts:22-28](), [open-sse/translator/helpers/geminiHelper.ts:12-45](), [open-sse/translator/helpers/geminiHelper.ts:72-90](), [open-sse/translator/request/openai-to-claude.ts:4-5](), [open-sse/translator/request/claude-to-openai.ts:27-40](), [open-sse/translator/response/openai-responses.ts:73-137]()

## Translator Registry and Bootstrap

`open-sse/translator/index.ts` imports `getRequestTranslator` and `getResponseTranslator` from `registry.ts`, imports `bootstrapTranslatorRegistry`, calls `bootstrapTranslatorRegistry()` during module initialization, and re-exports `register`. This is the visible initialization and lookup surface for translators. [open-sse/translator/index.ts:29-31](), [open-sse/translator/index.ts:59-60]()

Sources: [open-sse/translator/index.ts:29-31](), [open-sse/translator/index.ts:59-60]()

---

# Page: Providers & Executors

# Providers & Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/PROVIDER_REFERENCE.md](docs/reference/PROVIDER_REFERENCE.md)
- [open-sse/config/providerRegistry.ts](open-sse/config/providerRegistry.ts)
- [open-sse/config/providers/index.ts](open-sse/config/providers/index.ts)
- [open-sse/executors/index.ts](open-sse/executors/index.ts)
- [open-sse/mcp-server/__tests__/pricingSync.test.ts](open-sse/mcp-server/__tests__/pricingSync.test.ts)
- [open-sse/mcp-server/schemas/a2a.ts](open-sse/mcp-server/schemas/a2a.ts)
- [open-sse/utils/geminiCookies.ts](open-sse/utils/geminiCookies.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/page.tsx](src/app/(dashboard)/dashboard/providers/[id]/page.tsx)
- [src/app/api/pricing/sync/route.ts](src/app/api/pricing/sync/route.ts)
- [src/app/api/providers/[id]/models/discovery/providerSets.ts](src/app/api/providers/[id]/models/discovery/providerSets.ts)
- [src/app/api/providers/[id]/models/route.ts](src/app/api/providers/[id]/models/route.ts)
- [src/app/api/settings/task-routing/route.ts](src/app/api/settings/task-routing/route.ts)
- [src/lib/providers/validation.ts](src/lib/providers/validation.ts)
- [src/lib/providers/validation/webProvidersB.ts](src/lib/providers/validation/webProvidersB.ts)
- [src/shared/constants/config.ts](src/shared/constants/config.ts)
- [src/shared/constants/providers.ts](src/shared/constants/providers.ts)
- [src/shared/constants/providers/apikey/frontier-labs.ts](src/shared/constants/providers/apikey/frontier-labs.ts)
- [src/shared/constants/providers/apikey/gateways.ts](src/shared/constants/providers/apikey/gateways.ts)
- [src/shared/constants/providers/apikey/regional.ts](src/shared/constants/providers/apikey/regional.ts)
- [src/shared/constants/providers/web-cookie.ts](src/shared/constants/providers/web-cookie.ts)
- [src/shared/providers/webSessionCredentials.ts](src/shared/providers/webSessionCredentials.ts)
- [src/shared/validation/schemas.ts](src/shared/validation/schemas.ts)
- [tests/snapshots/provider/translate-path.json](tests/snapshots/provider/translate-path.json)
- [tests/unit/devin-cloud-agent-validator-6142.test.ts](tests/unit/devin-cloud-agent-validator-6142.test.ts)
- [tests/unit/gemini-web-validation-requires-session.test.ts](tests/unit/gemini-web-validation-requires-session.test.ts)
- [tests/unit/provider-models-route.test.ts](tests/unit/provider-models-route.test.ts)
- [tests/unit/provider-node-reserved-prefix.test.ts](tests/unit/provider-node-reserved-prefix.test.ts)
- [tests/unit/providers-constants-split.test.ts](tests/unit/providers-constants-split.test.ts)
- [tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts](tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts)
- [tests/unit/task-routing-pattern-overrides.test.ts](tests/unit/task-routing-pattern-overrides.test.ts)
- [tests/unit/validation-web-providers-split.test.ts](tests/unit/validation-web-providers-split.test.ts)

</details>



## Purpose and scope

This page introduces how OmniRoute represents providers, supports different credential kinds, and connects provider selection to executor dispatch. It is a parent-page overview; implementation details are covered in the child pages below. [open-sse/config/providerRegistry.ts:1-11]()

Sources: [open-sse/config/providerRegistry.ts:1-11]()

## Provider Registry & Validation

The provider registry is the shared configuration source for provider entries: `open-sse/config/providerRegistry.ts` exports `REGISTRY`, and its helper functions expose registry data and lookups. Separately, `src/shared/constants/providers.ts` combines provider catalogs for categories such as API key, OAuth, web-cookie, local, search, audio, and no-auth. These structures support related but distinct concerns: registry configuration and provider classification. [open-sse/config/providerRegistry.ts:1-11]()[src/shared/constants/providers.ts:6-19]()

Credential kinds include API key, OAuth, web-cookie, and no-auth. Provider validation is organized in `src/lib/providers/validation.ts`; it draws on the registry, provider classification helpers, and format- or provider-specific validators. For the registry structure, categories, capability flags, credential validation, provider test routes, and connection CRUD, see [Provider Registry & Validation](#3.1). [src/shared/constants/providers.ts:6-19]()[src/lib/providers/validation.ts:1-20]()

Sources: [open-sse/config/providerRegistry.ts:1-11](); [src/shared/constants/providers.ts:6-19](); [src/lib/providers/validation.ts:1-20]()

### Provider names mapped to code entities

**Diagram: Provider configuration and classification entry points**

```mermaid
flowchart LR
    ProviderConfig["Provider configuration"] --> RegistryBarrel["providerRegistry.ts"]
    RegistryBarrel --> RegistryExport["REGISTRY"]
    ProviderCategories["Credential kinds and categories"] --> ConstantsBarrel["providers.ts"]
    ConstantsBarrel --> ApiKeyCatalog["APIKEY_PROVIDERS"]
    ConstantsBarrel --> OAuthCatalog["OAUTH_PROVIDERS"]
    ConstantsBarrel --> WebCookieCatalog["WEB_COOKIE_PROVIDERS"]
    ConstantsBarrel --> NoAuthCatalog["NOAUTH_PROVIDERS"]
    RegistryExport --> ProviderValidation["validation.ts"]
    ApiKeyCatalog --> ProviderValidation
    OAuthCatalog --> ProviderValidation
    WebCookieCatalog --> ProviderValidation
    NoAuthCatalog --> ProviderValidation
```

Sources: [open-sse/config/providerRegistry.ts:1-11](); [src/shared/constants/providers.ts:6-19](); [src/lib/providers/validation.ts:1-20]()

## Executor Framework

The executor layer maps provider identifiers to implementations. `open-sse/executors/index.ts` declares a lazy-loaded table of built-in executors, registers their aliases, and defers module loading and instance construction until an executor is needed. The table includes identifiers such as `antigravity`, `codex`, `kiro`, `glm`, `cursor`, and `opencode-zen`. [open-sse/executors/index.ts:7-10]()[open-sse/executors/index.ts:12-40]()

This dispatch layer connects provider-specific behavior to the request path without requiring every executor to be eagerly loaded. The executor contract and details such as URL construction, headers, request transforms, and context management belong in [Executor Framework](#3.2). Provider-specific implementations are covered in [Notable Provider Executors](#3.2.1). [open-sse/executors/index.ts:12-25]()

Sources: [open-sse/executors/index.ts:7-10](); [open-sse/executors/index.ts:12-40]()

### Executor dispatch and provider identity

**Diagram: Provider IDs mapped to executor registrations**

```mermaid
flowchart LR
    RequestProvider["Provider ID"] --> ExecutorTable["lazyExecutors"]
    ExecutorTable --> CodexKey["codex"]
    ExecutorTable --> KiroKey["kiro"]
    ExecutorTable --> GlmKey["glm"]
    ExecutorTable --> CursorKey["cursor"]
    ExecutorTable --> OpencodeKey["opencode-zen"]
    CodexKey --> CodexLoader["import codex.ts"]
    KiroKey --> KiroLoader["import kiro.ts"]
    GlmKey --> GlmLoader["import glm.ts"]
    CursorKey --> CursorLoader["import cursor.ts"]
    OpencodeKey --> OpencodeLoader["import opencode.ts"]
    CodexLoader --> LoadRegistry["loadRegisteredExecutor"]
    KiroLoader --> LoadRegistry
    GlmLoader --> LoadRegistry
    CursorLoader --> LoadRegistry
    OpencodeLoader --> LoadRegistry
    LoadRegistry --> SelectedExecutor["BaseExecutor instance"]
```

Sources: [open-sse/executors/index.ts:7-10](); [open-sse/executors/index.ts:12-25](); [open-sse/executors/index.ts:31-40]()

## OAuth & Token Health

OAuth provider configuration is represented in registry entries and can include client ID or secret environment-variable names and authorization or token URLs. The provider constants also distinguish OAuth, web-cookie, API-key, and no-auth catalogs; these categories give the broader provider system a way to represent different credential approaches. [open-sse/config/providerRegistry.ts:75-87]()[src/shared/constants/providers.ts:6-19]()

OAuth flows, token refresh, credential health checks, and related API and UI details are covered in [OAuth & Token Health](#3.3). [open-sse/config/providerRegistry.ts:75-87]()

Sources: [open-sse/config/providerRegistry.ts:75-87](); [src/shared/constants/providers.ts:6-19]()

## Model Catalog, Discovery & Pricing

Provider configuration and model availability meet in the provider model route: `src/app/api/providers/[id]/models/route.ts` imports registry lookup, provider model helpers, static models, and discovery utilities. This route is the entry point for provider-specific model listing and discovery; its detailed catalog behavior is covered in [Model Catalog, Discovery & Pricing](#3.4). [src/app/api/providers/[id]/models/route.ts:17-25]()[src/app/api/providers/[id]/models/route.ts:111-118]()

Sources: [src/app/api/providers/[id]/models/route.ts:17-25](); [src/app/api/providers/[id]/models/route.ts:111-118]()

---

# Page: Provider Registry & Validation

# Provider Registry & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/18288-commandcode-stable-session-id.md](changelog.d/fixes/18288-commandcode-stable-session-id.md)
- [changelog.d/fixes/19236-chat-probe-isolation-gate.md](changelog.d/fixes/19236-chat-probe-isolation-gate.md)
- [docs/reference/PROVIDER_REFERENCE.md](docs/reference/PROVIDER_REFERENCE.md)
- [open-sse/config/providerRegistry.ts](open-sse/config/providerRegistry.ts)
- [open-sse/config/providers/index.ts](open-sse/config/providers/index.ts)
- [open-sse/config/providers/registry/command-code/index.ts](open-sse/config/providers/registry/command-code/index.ts)
- [open-sse/executors/chatProbeIsolation.ts](open-sse/executors/chatProbeIsolation.ts)
- [open-sse/executors/chatgpt-web.ts](open-sse/executors/chatgpt-web.ts)
- [open-sse/executors/commandCode.ts](open-sse/executors/commandCode.ts)
- [open-sse/executors/commandCode/sessionId.ts](open-sse/executors/commandCode/sessionId.ts)
- [open-sse/executors/index.ts](open-sse/executors/index.ts)
- [open-sse/handlers/responsesHandler.ts](open-sse/handlers/responsesHandler.ts)
- [open-sse/mcp-server/__tests__/pricingSync.test.ts](open-sse/mcp-server/__tests__/pricingSync.test.ts)
- [open-sse/mcp-server/schemas/a2a.ts](open-sse/mcp-server/schemas/a2a.ts)
- [open-sse/services/codexAccount/quota.ts](open-sse/services/codexAccount/quota.ts)
- [open-sse/translator/response/openai-responses/functionCallIdentity.ts](open-sse/translator/response/openai-responses/functionCallIdentity.ts)
- [open-sse/translator/response/openai-responses/toolCallLifecycle.ts](open-sse/translator/response/openai-responses/toolCallLifecycle.ts)
- [open-sse/utils/chatgptWebExecutorAdapter.ts](open-sse/utils/chatgptWebExecutorAdapter.ts)
- [open-sse/utils/geminiCookies.ts](open-sse/utils/geminiCookies.ts)
- [open-sse/utils/toolCallName.ts](open-sse/utils/toolCallName.ts)
- [scripts/build/macosDevWorkaround.mjs](scripts/build/macosDevWorkaround.mjs)
- [src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/dual-auth-actions.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/dual-auth-actions.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/page.tsx](src/app/(dashboard)/dashboard/providers/[id]/page.tsx)
- [src/app/(dashboard)/dashboard/providers/page.tsx](src/app/(dashboard)/dashboard/providers/page.tsx)
- [src/app/(dashboard)/dashboard/providers/providerPageUtils.ts](src/app/(dashboard)/dashboard/providers/providerPageUtils.ts)
- [src/app/api/combos/test/route.ts](src/app/api/combos/test/route.ts)
- [src/app/api/models/test-all/route.ts](src/app/api/models/test-all/route.ts)
- [src/app/api/models/test/route.ts](src/app/api/models/test/route.ts)
- [src/app/api/pricing/route.ts](src/app/api/pricing/route.ts)
- [src/app/api/pricing/sync/route.ts](src/app/api/pricing/sync/route.ts)
- [src/app/api/provider-nodes/[id]/route.ts](src/app/api/provider-nodes/[id]/route.ts)
- [src/app/api/provider-nodes/route.ts](src/app/api/provider-nodes/route.ts)
- [src/app/api/provider-nodes/validate/route.ts](src/app/api/provider-nodes/validate/route.ts)
- [src/app/api/providers/[id]/models/discovery/providerSets.ts](src/app/api/providers/[id]/models/discovery/providerSets.ts)
- [src/app/api/providers/[id]/models/route.ts](src/app/api/providers/[id]/models/route.ts)
- [src/app/api/providers/[id]/route.ts](src/app/api/providers/[id]/route.ts)
- [src/app/api/providers/route.ts](src/app/api/providers/route.ts)
- [src/app/api/providers/test-batch/route.ts](src/app/api/providers/test-batch/route.ts)
- [src/app/api/settings/task-routing/route.ts](src/app/api/settings/task-routing/route.ts)
- [src/domain/assessment/assessor.ts](src/domain/assessment/assessor.ts)
- [src/lib/api/modelTestRunner.ts](src/lib/api/modelTestRunner.ts)
- [src/lib/combos/testHealth.ts](src/lib/combos/testHealth.ts)
- [src/lib/db/providers.ts](src/lib/db/providers.ts)
- [src/lib/db/providers/rateLimit.ts](src/lib/db/providers/rateLimit.ts)
- [src/lib/db/readCache.ts](src/lib/db/readCache.ts)
- [src/lib/db/settings/lkgp.ts](src/lib/db/settings/lkgp.ts)
- [src/lib/db/webSessionDedup.ts](src/lib/db/webSessionDedup.ts)
- [src/lib/providers/catalog.ts](src/lib/providers/catalog.ts)
- [src/lib/providers/chatProbePolicy.ts](src/lib/providers/chatProbePolicy.ts)
- [src/lib/providers/compatibleNodeCreation.ts](src/lib/providers/compatibleNodeCreation.ts)
- [src/lib/providers/validation.ts](src/lib/providers/validation.ts)
- [src/lib/providers/validation/openaiFormat.ts](src/lib/providers/validation/openaiFormat.ts)
- [src/lib/providers/validation/webProvidersB.ts](src/lib/providers/validation/webProvidersB.ts)
- [src/shared/constants/config.ts](src/shared/constants/config.ts)
- [src/shared/constants/providers.ts](src/shared/constants/providers.ts)
- [src/shared/constants/providers/apikey/frontier-labs.ts](src/shared/constants/providers/apikey/frontier-labs.ts)
- [src/shared/constants/providers/apikey/gateways.ts](src/shared/constants/providers/apikey/gateways.ts)
- [src/shared/constants/providers/apikey/regional.ts](src/shared/constants/providers/apikey/regional.ts)
- [src/shared/constants/providers/web-cookie.ts](src/shared/constants/providers/web-cookie.ts)
- [src/shared/providers/webSessionCredentials.ts](src/shared/providers/webSessionCredentials.ts)
- [src/shared/utils/turkishText.ts](src/shared/utils/turkishText.ts)
- [src/shared/validation/schemas.ts](src/shared/validation/schemas.ts)
- [tests/snapshots/provider/translate-path.json](tests/snapshots/provider/translate-path.json)
- [tests/unit/codex-connection-edit-6562.test.ts](tests/unit/codex-connection-edit-6562.test.ts)
- [tests/unit/codex-scope-cooldown-clear-12817.test.ts](tests/unit/codex-scope-cooldown-clear-12817.test.ts)
- [tests/unit/combo-delete-lkgp-cleanup-12326.test.ts](tests/unit/combo-delete-lkgp-cleanup-12326.test.ts)
- [tests/unit/combo-test-health.test.ts](tests/unit/combo-test-health.test.ts)
- [tests/unit/combo-test-route.test.ts](tests/unit/combo-test-route.test.ts)
- [tests/unit/command-code-executor.test.ts](tests/unit/command-code-executor.test.ts)
- [tests/unit/command-code-kimi-k3-1-pro-5172.test.ts](tests/unit/command-code-kimi-k3-1-pro-5172.test.ts)
- [tests/unit/command-code-maxtokens-negative-5166.test.ts](tests/unit/command-code-maxtokens-negative-5166.test.ts)
- [tests/unit/command-code-user-array-5166.test.ts](tests/unit/command-code-user-array-5166.test.ts)
- [tests/unit/command-code-vision.test.ts](tests/unit/command-code-vision.test.ts)
- [tests/unit/commandcode-cli-recovery-residual-14629.test.ts](tests/unit/commandcode-cli-recovery-residual-14629.test.ts)
- [tests/unit/commandcode-cli-session-id.test.ts](tests/unit/commandcode-cli-session-id.test.ts)
- [tests/unit/db-provider-apikey-name-overwrite-15070.test.ts](tests/unit/db-provider-apikey-name-overwrite-15070.test.ts)
- [tests/unit/db-providers-crud.test.ts](tests/unit/db-providers-crud.test.ts)
- [tests/unit/db-rate-limit-guard.test.ts](tests/unit/db-rate-limit-guard.test.ts)
- [tests/unit/db-settings-split.test.ts](tests/unit/db-settings-split.test.ts)
- [tests/unit/deepseek-v4-flash-vision-catalog.test.ts](tests/unit/deepseek-v4-flash-vision-catalog.test.ts)
- [tests/unit/devin-cli-fallback-spawn-local-only-15159.test.ts](tests/unit/devin-cli-fallback-spawn-local-only-15159.test.ts)
- [tests/unit/devin-cloud-agent-validator-6142.test.ts](tests/unit/devin-cloud-agent-validator-6142.test.ts)
- [tests/unit/executor-command-code.test.ts](tests/unit/executor-command-code.test.ts)
- [tests/unit/gemini-web-validation-requires-session.test.ts](tests/unit/gemini-web-validation-requires-session.test.ts)
- [tests/unit/guardrails/vision-bridge-sse-and-reasoning.test.ts](tests/unit/guardrails/vision-bridge-sse-and-reasoning.test.ts)
- [tests/unit/issue-13389-catalog-cache-backoff-reset.test.ts](tests/unit/issue-13389-catalog-cache-backoff-reset.test.ts)
- [tests/unit/issue-14990-catalog-cache-ratelimit.test.ts](tests/unit/issue-14990-catalog-cache-ratelimit.test.ts)
- [tests/unit/issue-7284-connection-test-masks-429.test.ts](tests/unit/issue-7284-connection-test-masks-429.test.ts)
- [tests/unit/kiro-second-oauth-connection-10815.test.ts](tests/unit/kiro-second-oauth-connection-10815.test.ts)
- [tests/unit/model-catalog-cache-runtime-state-invalidation.test.ts](tests/unit/model-catalog-cache-runtime-state-invalidation.test.ts)
- [tests/unit/model-test-runner.test.ts](tests/unit/model-test-runner.test.ts)
- [tests/unit/next-macos-typescript-config.test.mjs](tests/unit/next-macos-typescript-config.test.mjs)
- [tests/unit/pricing-cache-single-flight.test.ts](tests/unit/pricing-cache-single-flight.test.ts)
- [tests/unit/provider-create-binding-15970.test.ts](tests/unit/provider-create-binding-15970.test.ts)
- [tests/unit/provider-models-route.test.ts](tests/unit/provider-models-route.test.ts)
- [tests/unit/provider-models-target-format-scoping.test.ts](tests/unit/provider-models-target-format-scoping.test.ts)
- [tests/unit/provider-node-reserved-prefix.test.ts](tests/unit/provider-node-reserved-prefix.test.ts)
- [tests/unit/provider-section-visibility.test.ts](tests/unit/provider-section-visibility.test.ts)
- [tests/unit/provider-test-local-runtime-probe.test.ts](tests/unit/provider-test-local-runtime-probe.test.ts)
- [tests/unit/provider-validation-specialty.test.ts](tests/unit/provider-validation-specialty.test.ts)
- [tests/unit/providers-constants-split.test.ts](tests/unit/providers-constants-split.test.ts)
- [tests/unit/providers-page-utils.test.ts](tests/unit/providers-page-utils.test.ts)
- [tests/unit/providers-route-allow-no-credential.test.ts](tests/unit/providers-route-allow-no-credential.test.ts)
- [tests/unit/providers-route-managed-catalog.test.ts](tests/unit/providers-route-managed-catalog.test.ts)
- [tests/unit/providers-route-noauth.test.ts](tests/unit/providers-route-noauth.test.ts)
- [tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts](tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts)
- [tests/unit/responses-handler.test.ts](tests/unit/responses-handler.test.ts)
- [tests/unit/responses-node-model-test-13070.test.ts](tests/unit/responses-node-model-test-13070.test.ts)
- [tests/unit/responses-tool-call-lifecycle-16106.test.ts](tests/unit/responses-tool-call-lifecycle-16106.test.ts)
- [tests/unit/t25-provider-validation-modelid-fallback.test.ts](tests/unit/t25-provider-validation-modelid-fallback.test.ts)
- [tests/unit/task-routing-pattern-overrides.test.ts](tests/unit/task-routing-pattern-overrides.test.ts)
- [tests/unit/test-all-model-status.test.ts](tests/unit/test-all-model-status.test.ts)
- [tests/unit/turkishText.test.ts](tests/unit/turkishText.test.ts)
- [tests/unit/validation-web-providers-split.test.ts](tests/unit/validation-web-providers-split.test.ts)

</details>



This page details the structure and functionality of OmniRoute's Provider Registry, covering how providers are defined, categorized, and validated. It explains the core `REGISTRY` object, various provider categories, capability flags, and the mechanisms for validating provider credentials and testing connections.

## Provider Registry Structure (`REGISTRY`)

The `REGISTRY` is the single source of truth for all provider configurations within OmniRoute. It is modularized into `open-sse/config/providers/` and defines the characteristics and capabilities of each supported LLM provider. When adding a new provider, an entry is added to this registry, and all other related functionalities (like `generateLegacyProviders`, `generateModels`, `generateAliasMap`, and executor lookups) are automatically generated from it [open-sse/config/providerRegistry.ts:33-120]().

The `REGISTRY` object itself is imported from `open-sse/config/providers/index.ts` [open-sse/config/providerRegistry.ts:11-12](). This file aggregates individual provider definitions from subdirectories like `registry/aimlapi/index.ts`, `registry/anthropic/index.ts`, etc. [open-sse/config/providers/index.ts:4-109]().

Each entry in the `REGISTRY` is a `RegistryEntry` object [open-sse/config/providers/shared.ts:140-175](), which defines properties such as:
*   `id`: Unique identifier for the provider.
*   `alias`: An optional shorter name for the provider.
*   `format`: The API format (e.g., `"openai"`, `"claude"`, `"gemini"`).
*   `executor`: The name of the executor responsible for handling requests to this provider.
*   `baseUrl` / `baseUrls`: The base URL(s) for the provider's API.
*   `authType`: The authentication method (e.g., `"apikey"`, `"oauth"`, `"web-cookie"`).
*   `authHeader`: The HTTP header used for authentication.
*   `models`: An array of `RegistryModel` objects, detailing the models offered by the provider [open-sse/config/providers/shared.ts:47-111]().

### Registry Entry (`RegistryEntry`)

The `RegistryEntry` interface [open-sse/config/providers/shared.ts:140-175]() is central to defining a provider. Key fields include:
*   `id`: A unique string identifier for the provider.
*   `alias`: An optional, shorter string used as an alternative identifier.
*   `format`: Specifies the API protocol, such as `"openai"`, `"claude"`, or `"gemini"`. This dictates how requests and responses are translated.
*   `executor`: The name of the executor class responsible for interacting with this provider. Executors are dynamically loaded [open-sse/executors/index.ts:29-100]().
*   `baseUrl` / `baseUrls`: The primary API endpoint(s).
*   `testKeyBaseUrl` / `testKeyModelsUrl`: Overrides for base URLs specifically used during API key validation or model discovery [open-sse/config/providers/shared.ts:147-149]().
*   `authType`: Defines the authentication mechanism, e.g., `"apikey"`, `"oauth"`, `"web-cookie"`.
*   `authHeader`: The HTTP header name for sending credentials (e.g., `"Authorization"`).
*   `authPrefix`: An optional prefix for the authentication token (e.g., `"Bearer "`).
*   `headers` / `extraHeaders`: Default HTTP headers to be sent with requests.
*   `requestDefaults`: Default request parameters.
*   `oauth`: An optional `RegistryOAuth` object [open-sse/config/providers/shared.ts:125-135]() for OAuth-based providers, containing `clientIdEnv`, `clientSecretEnv`, `tokenUrl`, `refreshUrl`, and `authUrl`.
*   `models`: An array of `RegistryModel` objects [open-sse/config/providers/shared.ts:47-111]() describing the models available from this provider.

### Registry Model (`RegistryModel`)

Each `RegistryModel` object [open-sse/config/providers/shared.ts:47-111]() within a `RegistryEntry` describes a specific model offered by the provider. Important fields include:
*   `id`: Unique identifier for the model.
*   `name`: Display name of the model.
*   `aliases`: Alternative names for the model.
*   `liveCatalogIds`: Upstream model IDs used for authoritative synchronized catalogs.
*   `toolCalling`: Boolean indicating if the model supports tool calling.
*   `supportsReasoning`: Boolean indicating if the model supports reasoning.
*   `alwaysReasons`: If true, the model always reasons, affecting budget calculations [open-sse/config/providers/shared.ts:65-68]().
*   `supportedThinkingEfforts`: An array of supported thinking effort levels.
*   `supportsVision`, `supportsAudio`, `supportsVideo`: Booleans indicating multimodal capabilities.
*   `contextLength`: Maximum context window in tokens.
*   `maxInputTokens`: Explicit maximum input token budget [open-sse/config/providers/shared.ts:85-89]().
*   `interleavedField`: Signal for interleaved reasoning [open-sse/config/providers/shared.ts:92-96]().
*   `timeoutMs`: Per-model upstream header-response timeout override [open-sse/config/providers/shared.ts:98-99]().
*   `scoresAs`: Specifies another model ID from which this model inherits quality scores [open-sse/config/providers/shared.ts:101-110]().

#### Reasoning Capabilities
The `REASONING_UNSUPPORTED` constant [open-sse/config/providers/shared.ts:115-123]() lists parameters that are rejected by reasoning models, such as `temperature`, `top_p`, and `logprobs`.

### Legacy Provider Generation & Aliases

*   `generateLegacyProviders()` [open-sse/config/providerRegistry.ts:33-96]() creates a `Record<string, LegacyProvider>` for backward compatibility.
*   `generateModels()` [open-sse/config/providerRegistry.ts:99-110]() creates a map of provider aliases to their respective `RegistryModel` arrays.
*   `generateAliasMap()` [open-sse/config/providerRegistry.ts:113-120]() generates a mapping from provider IDs to their aliases.
*   `isLocalProvider()` [open-sse/config/providerRegistry.ts:142-152]() determines if a given `baseUrl` points to a local inference backend.
*   `getPassthroughProviders()` [open-sse/config/providerRegistry.ts:169-171]() identifies providers with `passthroughModels` enabled.
*   `getRegistryEntry(provider)` [open-sse/config/providerRegistry.ts:187-190]() retrieves a `RegistryEntry` by ID or alias.

```mermaid
graph TD
    subgraph "Registry_Module"
        A["REGISTRY"] --> B["generateLegacyProviders()"]
        A --> C["generateModels()"]
        A --> D["generateAliasMap()"]
        A --> E["isLocalProvider()"]
        A --> F["getPassthroughProviders()"]
        A --> G["getRegistryEntry()"]
    end
```
**Diagram: Provider Registry Code Entities**
Sources:
- [open-sse/config/providerRegistry.ts:33-120]()
- [open-sse/config/providerRegistry.ts:142-152]()
- [open-sse/config/providerRegistry.ts:169-171]()
- [open-sse/config/providerRegistry.ts:187-190]()
- [open-sse/config/providers/index.ts:4-109]()
- [open-sse/config/providers/shared.ts:47-175]()

## Provider Categories and Constants

OmniRoute categorizes providers based on their authentication method and capabilities via `src/shared/constants/providers.ts`.

### Authentication & Capability Categories
*   **No-auth Providers**: `NOAUTH_PROVIDERS` [src/shared/constants/providers.ts:6](), with `supportsApiKeyOnFreeProvider()` [src/shared/constants/providers.ts:43-49]() for optional priority keys.
*   **OAuth Providers**: `OAUTH_PROVIDERS` [src/shared/constants/providers.ts:8]().
*   **Web Cookie Providers**: `WEB_COOKIE_PROVIDERS` [src/shared/constants/providers.ts:10]().
*   **API Key Providers**: `APIKEY_PROVIDERS` [src/shared/constants/providers.ts:12]().
*   **Local Providers**: `LOCAL_PROVIDERS` [src/shared/constants/providers.ts:13]().
*   **Search Providers**: `SEARCH_PROVIDERS` [src/shared/constants/providers.ts:14]().
*   **Audio-Only Providers**: `AUDIO_ONLY_PROVIDERS` [src/shared/constants/providers.ts:15]().
*   **Upstream Proxy Providers**: `UPSTREAM_PROXY_PROVIDERS` [src/shared/constants/providers.ts:16]().
*   **Cloud Agent Providers**: `CLOUD_AGENT_PROVIDERS` [src/shared/constants/providers.ts:17]().
*   **System Providers**: `SYSTEM_PROVIDERS` [src/shared/constants/providers.ts:18]().

### Specific Sets & Compatibility
*   `FREE_APIKEY_PROVIDER_IDS`: Free providers optionally accepting API keys [src/shared/constants/providers.ts:25-42]().
*   `DUAL_AUTH_PROVIDER_IDS`: Providers supporting both OAuth and API key flows [src/shared/constants/providers.ts:54-66]().
*   `PROVIDER_CONNECTION_FAMILY_ALIASES`: Maps backend provider IDs managed under a single family [src/shared/constants/providers.ts:97-105]().
*   `IMAGE_ONLY_PROVIDER_IDS` [src/shared/constants/providers.ts:117-128](), `AGGREGATOR_PROVIDER_IDS` [src/shared/constants/providers.ts:130-197](), `ENTERPRISE_CLOUD_PROVIDER_IDS` [src/shared/constants/providers.ts:199-214](), `VIDEO_PROVIDER_IDS` [src/shared/constants/providers.ts:216-229]().

Sources:
- [src/shared/constants/providers.ts:1-229]()

## Credential Validation

Credential validation is orchestrated via `validateProviderApiKey()` in `src/lib/providers/validation.ts:9`.

### Validation Dispatcher
1. Fetches the `RegistryEntry` using `getRegistryEntry()` [src/lib/providers/validation.ts:2]().
2. Dispatches to specialized validators:
   - `validateWebCookieProvider()` [src/lib/providers/validation.ts:108]()
   - Cloud validators (`validateAzureOpenAIProvider`, `validateBedrockProvider`, etc.) [src/lib/providers/validation.ts:55-64]()
   - OpenAI/Anthropic format validators [src/lib/providers/validation.ts:93-104]()
   - Audio/Misc/Specialty validators [src/lib/providers/validation.ts:67-135]()
3. Returns a structured `ValidationResult` containing `{ valid, error, unsupported }`.

```mermaid
graph TD
    subgraph "Validation_Module"
        A["validateProviderApiKey()"] --> B["getRegistryEntry()"]
        B --> C{"Auth / Format Dispatch"}
        C --> D["validateWebCookieProvider()"]
        C --> E["validateOpenAICompatibleProvider()"]
        C --> F["validateAzureOpenAIProvider()"]
        C --> G["validateFreebuffProvider()"]
        D --> H["ValidationResult"]
        E --> H
        F --> H
        G --> H
    end
```
**Diagram: Credential Validation Entity Flow**
Sources:
- [src/lib/providers/validation.ts:2-138]()
- [src/lib/providers/validation.ts:149-180]()

## Provider Test Routes and Connection CRUD

Connection CRUD operations and runtime testing endpoints are exposed via Next.js route handlers under `src/app/api/providers/`.

### CRUD and Test Endpoints
*   **GET/POST `/api/providers`**: Lists configured connections or creates a new provider connection, validating input schemas and syncing models if enabled [src/app/api/providers/route.ts:1-160]().
*   **PUT/DELETE `/api/providers/[id]`**: Updates or removes a provider connection and clears associated cache entries [src/app/api/providers/[id]/route.ts:1-45]().
*   **POST `/api/providers/[id]/test`**: Invokes `validateProviderApiKey()`, checks OAuth tokens or CLI runtime status, persists health updates, and clears circuit breakers upon success [src/app/api/providers/[id]/test/route.ts:1-160]().

Sources:
- [src/app/api/providers/route.ts:1-160]()
- [src/app/api/providers/[id]/route.ts:1-45]()
- [src/app/api/providers/[id]/test/route.ts:1-160]()

---

# Page: Executor Framework

# Executor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/18891-codex-image-response-start-timeout.md](changelog.d/fixes/18891-codex-image-response-start-timeout.md)
- [changelog.d/fixes/18994-cloudflare-effort-none.md](changelog.d/fixes/18994-cloudflare-effort-none.md)
- [changelog.d/fixes/19516-image-direct-response-start-floor.md](changelog.d/fixes/19516-image-direct-response-start-floor.md)
- [docker-compose.ollama-local.yml](docker-compose.ollama-local.yml)
- [docs/guides/LOCAL_OLLAMA_DOCKER.md](docs/guides/LOCAL_OLLAMA_DOCKER.md)
- [docs/routing/REASONING_ROUTING.md](docs/routing/REASONING_ROUTING.md)
- [docs/security/STEALTH_GUIDE.md](docs/security/STEALTH_GUIDE.md)
- [open-sse/config/anthropicHeaders.ts](open-sse/config/anthropicHeaders.ts)
- [open-sse/config/providerModels.ts](open-sse/config/providerModels.ts)
- [open-sse/config/providers/registry/ghe-copilot/index.ts](open-sse/config/providers/registry/ghe-copilot/index.ts)
- [open-sse/config/providers/registry/ollama-cloud/index.ts](open-sse/config/providers/registry/ollama-cloud/index.ts)
- [open-sse/config/providers/registry/sensenova/index.ts](open-sse/config/providers/registry/sensenova/index.ts)
- [open-sse/executors/base.ts](open-sse/executors/base.ts)
- [open-sse/executors/base/reasoningEffort.ts](open-sse/executors/base/reasoningEffort.ts)
- [open-sse/executors/claudeIdentity.ts](open-sse/executors/claudeIdentity.ts)
- [open-sse/executors/default.ts](open-sse/executors/default.ts)
- [open-sse/executors/ghe-copilot.ts](open-sse/executors/ghe-copilot.ts)
- [open-sse/executors/opencodeFreeTierRetry.ts](open-sse/executors/opencodeFreeTierRetry.ts)
- [open-sse/services/antigravityIdentity.ts](open-sse/services/antigravityIdentity.ts)
- [open-sse/services/claudeCodeCompatible.ts](open-sse/services/claudeCodeCompatible.ts)
- [open-sse/services/combo/protectedPriorityStopStatus.ts](open-sse/services/combo/protectedPriorityStopStatus.ts)
- [open-sse/services/contextManager.ts](open-sse/services/contextManager.ts)
- [open-sse/services/opencodeReasoningSanitizer.ts](open-sse/services/opencodeReasoningSanitizer.ts)
- [open-sse/services/proxyAutoSelector.ts](open-sse/services/proxyAutoSelector.ts)
- [open-sse/utils/directResponseStartTimeout.ts](open-sse/utils/directResponseStartTimeout.ts)
- [open-sse/utils/geminiPlanningLeak.ts](open-sse/utils/geminiPlanningLeak.ts)
- [open-sse/utils/proxyDispatcher.ts](open-sse/utils/proxyDispatcher.ts)
- [open-sse/utils/proxyFallback.ts](open-sse/utils/proxyFallback.ts)
- [open-sse/utils/proxyFetch.ts](open-sse/utils/proxyFetch.ts)
- [src/app/api/services/cliproxy/provider-expose/route.ts](src/app/api/services/cliproxy/provider-expose/route.ts)
- [src/app/api/v1/models/catalogRequest.ts](src/app/api/v1/models/catalogRequest.ts)
- [src/lib/oauth/providers/claude.ts](src/lib/oauth/providers/claude.ts)
- [src/lib/services/serviceBackends.ts](src/lib/services/serviceBackends.ts)
- [src/mitm/_internal/aliasConfig.cjs](src/mitm/_internal/aliasConfig.cjs)
- [src/shared/constants/alibabaProviderRegions.ts](src/shared/constants/alibabaProviderRegions.ts)
- [src/sse/services/githubResponsesFallback.ts](src/sse/services/githubResponsesFallback.ts)
- [tests/_cp_mock_hook.mts](tests/_cp_mock_hook.mts)
- [tests/_cp_mock_module.mts](tests/_cp_mock_module.mts)
- [tests/_run_dns_guard_test.sh](tests/_run_dns_guard_test.sh)
- [tests/unit/alibaba-provider-regions.test.ts](tests/unit/alibaba-provider-regions.test.ts)
- [tests/unit/anthropic-auto-mode-classifier-beta.test.ts](tests/unit/anthropic-auto-mode-classifier-beta.test.ts)
- [tests/unit/antigravity-competitive-prompt-strip.test.ts](tests/unit/antigravity-competitive-prompt-strip.test.ts)
- [tests/unit/antigravity-dynamic-session-id-10443.test.ts](tests/unit/antigravity-dynamic-session-id-10443.test.ts)
- [tests/unit/antigravity-envelope-fidelity.test.ts](tests/unit/antigravity-envelope-fidelity.test.ts)
- [tests/unit/base-executor-sanitize-effort-max-mapping.test.ts](tests/unit/base-executor-sanitize-effort-max-mapping.test.ts)
- [tests/unit/base-executor-sanitize-effort.test.ts](tests/unit/base-executor-sanitize-effort.test.ts)
- [tests/unit/chat-openai-compat-providers.test.ts](tests/unit/chat-openai-compat-providers.test.ts)
- [tests/unit/chatcore-codex-account-pool.test.ts](tests/unit/chatcore-codex-account-pool.test.ts)
- [tests/unit/chatcore-combo-sibling-specific-14931.test.ts](tests/unit/chatcore-combo-sibling-specific-14931.test.ts)
- [tests/unit/claude-fast-mode-beta.test.ts](tests/unit/claude-fast-mode-beta.test.ts)
- [tests/unit/cloudflare-ai-reasoning-effort-none-18994.test.ts](tests/unit/cloudflare-ai-reasoning-effort-none-18994.test.ts)
- [tests/unit/codex-dedicated-image-response-start-timeout.test.ts](tests/unit/codex-dedicated-image-response-start-timeout.test.ts)
- [tests/unit/codex-images-dedicated-endpoint.test.ts](tests/unit/codex-images-dedicated-endpoint.test.ts)
- [tests/unit/combo-target-token-limit-8716.test.ts](tests/unit/combo-target-token-limit-8716.test.ts)
- [tests/unit/context-manager-purify-system-first.test.ts](tests/unit/context-manager-purify-system-first.test.ts)
- [tests/unit/dashboard/agentrouter-connection-modal-fields.test.ts](tests/unit/dashboard/agentrouter-connection-modal-fields.test.ts)
- [tests/unit/direct-response-start-timeout-reasoning-504.test.ts](tests/unit/direct-response-start-timeout-reasoning-504.test.ts)
- [tests/unit/executor-default-base.test.ts](tests/unit/executor-default-base.test.ts)
- [tests/unit/ghe-copilot-claude-target-format.test.ts](tests/unit/ghe-copilot-claude-target-format.test.ts)
- [tests/unit/ghe-copilot-targetformat-parity.test.ts](tests/unit/ghe-copilot-targetformat-parity.test.ts)
- [tests/unit/ghe-copilot.test.ts](tests/unit/ghe-copilot.test.ts)
- [tests/unit/github-copilot-responses-unsynced.test.ts](tests/unit/github-copilot-responses-unsynced.test.ts)
- [tests/unit/images-response-start-watchdog.test.ts](tests/unit/images-response-start-watchdog.test.ts)
- [tests/unit/issue-14200-anthropic-skills-beta-toolless.test.ts](tests/unit/issue-14200-anthropic-skills-beta-toolless.test.ts)
- [tests/unit/issue-14600-purify-history-prefix-cache.test.ts](tests/unit/issue-14600-purify-history-prefix-cache.test.ts)
- [tests/unit/issue-9407-gemini-web-validation-false-positive.test.ts](tests/unit/issue-9407-gemini-web-validation-false-positive.test.ts)
- [tests/unit/mistral-trailing-assistant.test.ts](tests/unit/mistral-trailing-assistant.test.ts)
- [tests/unit/mitm-alias-config-shim.test.ts](tests/unit/mitm-alias-config-shim.test.ts)
- [tests/unit/mitm-antigravity-reasoning-effort-override.test.ts](tests/unit/mitm-antigravity-reasoning-effort-override.test.ts)
- [tests/unit/ollama-cloud-reasoning-effort-tiers-10788.test.ts](tests/unit/ollama-cloud-reasoning-effort-tiers-10788.test.ts)
- [tests/unit/opencode-free-tier-refusal-rotation.test.ts](tests/unit/opencode-free-tier-refusal-rotation.test.ts)
- [tests/unit/opencode-go-mimo-reasoning-effort-clamp.test.ts](tests/unit/opencode-go-mimo-reasoning-effort-clamp.test.ts)
- [tests/unit/opencode-quota-retry-own-tools.test.ts](tests/unit/opencode-quota-retry-own-tools.test.ts)
- [tests/unit/opencode-request-shape-retry.test.ts](tests/unit/opencode-request-shape-retry.test.ts)
- [tests/unit/opencodeReasoningSanitizer.test.ts](tests/unit/opencodeReasoningSanitizer.test.ts)
- [tests/unit/probe-9064-code-execution-beta.test.ts](tests/unit/probe-9064-code-execution-beta.test.ts)
- [tests/unit/provider-models-config.test.ts](tests/unit/provider-models-config.test.ts)
- [tests/unit/proxy-dispatcher-family.test.ts](tests/unit/proxy-dispatcher-family.test.ts)
- [tests/unit/proxy-fetch.test.ts](tests/unit/proxy-fetch.test.ts)
- [tests/unit/proxyfetch-undici-retry.test.ts](tests/unit/proxyfetch-undici-retry.test.ts)
- [tests/unit/sensenova-provider.test.ts](tests/unit/sensenova-provider.test.ts)
- [tests/unit/sensenova-reasoning-effort.test.ts](tests/unit/sensenova-reasoning-effort.test.ts)
- [tests/unit/socks-stream-cancellation-isolation.test.ts](tests/unit/socks-stream-cancellation-isolation.test.ts)
- [tests/unit/ui/lobe-provider-icons-stepfun.test.tsx](tests/unit/ui/lobe-provider-icons-stepfun.test.tsx)
- [tests/unit/upstream-http2-optout.test.ts](tests/unit/upstream-http2-optout.test.ts)
- [tests/unit/upstream-http2-transport.test.ts](tests/unit/upstream-http2-transport.test.ts)
- [tests/unit/v1-models-auth-leak-9320.test.ts](tests/unit/v1-models-auth-leak-9320.test.ts)
- [tests/unit/v1-models-keyless-loopback-13354.test.ts](tests/unit/v1-models-keyless-loopback-13354.test.ts)

</details>



The Executor Framework is a core component of OmniRoute, responsible for abstracting the complexities of interacting with various upstream LLM providers. It defines a contract for how requests are built, transformed, and dispatched, ensuring a consistent interface regardless of the underlying provider's specific API. This framework handles critical aspects such as URL construction, header management, request body transformations, streaming behavior, and reasoning effort standardization.

At its heart, the framework provides `BaseExecutor` and `DefaultExecutor` classes (`[open-sse/executors/base.ts]()` and `[open-sse/executors/default.ts]()`), which establish the fundamental behaviors and offer a default implementation for common LLM API patterns. This design allows for easy extension and customization to support a wide array of providers, each with their unique requirements.

## Executor Contract

The `BaseExecutor` class defines the fundamental contract for all executors [open-sse/executors/base.ts:2-159](). It provides common functionalities and hooks that specialized executors can override or extend.

### URL Building

Executors are responsible for constructing the correct URL for each upstream request. This involves:
- Resolving the base URL for the provider.
- Appending the appropriate API path (e.g., `/v1/chat/completions`, `/v1/messages`).
- Handling provider-specific URL parameters or query strings.
- Sanitizing custom API paths to prevent path traversal vulnerabilities [tests/unit/executor-default-base.test.ts:42-66]().

For example, the `DefaultExecutor` handles various URL patterns for different providers like Gemini, Claude, and OpenAI-compatible endpoints [tests/unit/executor-default-base.test.ts:80-134]().

Sources:
- [open-sse/executors/base.ts:2-159]()
- [open-sse/executors/default.ts:47-51]()
- [tests/unit/executor-default-base.test.ts:42-134]()

### Headers Management

Proper header management is crucial for authentication, content negotiation, and provider-specific configurations. Executors handle:
- Setting standard headers like `Content-Type` and `Accept` [open-sse/services/claudeCodeCompatible.ts:161-173]().
- Applying authentication tokens (API keys, OAuth tokens).
- Merging custom headers provided by the client or configured for the provider [open-sse/executors/base.ts:122-127]().
- Applying provider-specific headers, such as `Anthropic-Version` for Claude-compatible APIs [open-sse/config/anthropicHeaders.ts:14-32]().
- Resolving and applying user-agent overrides [open-sse/executors/base.ts:8]() via `applyConfiguredUserAgent` [open-sse/executors/base.ts:139]().

Sources:
- [open-sse/executors/base.ts:8-23]()
- [open-sse/services/claudeCodeCompatible.ts:161-173]()
- [open-sse/config/anthropicHeaders.ts:14-32]()

### Request Body Transformation

Many providers have unique request body schemas or require specific modifications to the incoming request. Executors implement `transformRequest` methods to:
- Adapt the incoming OmniRoute request body to the upstream provider's format.
- Inject or modify fields like `reasoning_effort` based on provider capabilities and user settings [open-sse/executors/base/reasoningEffort.ts:1-76]().
- Strip unsupported parameters [open-sse/executors/default.ts:23]().
- Apply context editing or content injection [open-sse/executors/base.ts:24]().
- Handle tool-related transformations, such as remapping tool names or sanitizing schemas [open-sse/executors/base.ts:83-87]().

Sources:
- [open-sse/executors/base.ts:24-29]()
- [open-sse/executors/default.ts:23-28]()
- [open-sse/executors/base/reasoningEffort.ts:1-76]()

### Force-Stream Behavior

Some providers or specific models might require streaming responses, even if the client didn't explicitly request it. Executors can enforce streaming behavior (`force-stream`) via helper functions (`[open-sse/executors/default/forceStreamBody.ts]()`) to ensure compatibility or optimal performance across different model backends.

Sources:
- [open-sse/executors/default.ts:67]()

### Reasoning Effort Standardization

The concept of "reasoning effort" (e.g., `low`, `medium`, `high`, `max`, `xhigh`) is standardized across providers. Executors are responsible for:
- Sanitizing `reasoning_effort` values via `sanitizeReasoningEffortForProvider` to match what a specific provider or model supports [open-sse/executors/base/reasoningEffort.ts:19-39]().
- Mapping `xhigh` to `max` or `high` for providers that don't support the highest tiers [tests/unit/base-executor-sanitize-effort.test.ts:49-79]().
- Logging any transformations applied to reasoning effort [tests/unit/base-executor-sanitize-effort.test.ts:60-61]().
- Applying reasoning effort recovery mechanisms [open-sse/executors/base.ts:153]().

Sources:
- [open-sse/executors/base/reasoningEffort.ts:19-39]()
- [tests/unit/base-executor-sanitize-effort.test.ts:49-79]()

### Context Manager Integration

The executor framework integrates with the `ContextManager` subsystem (`[open-sse/services/contextManager.ts]()`) to handle context window limitations and apply strategies like message pruning or image removal to fit the model's constraints [open-sse/services/contextManager.ts:1-53](). This ensures that requests sent to upstream providers do not exceed their token limits.

Sources:
- [open-sse/services/contextManager.ts:1-53]()

### Executor Lifecycle and Code Mapping

```mermaid
graph TD
    A["ClientRequest"] --> B["RouterEngine"];
    B --> C["ProviderResolution"];
    C --> D["BaseExecutor or DefaultExecutor"];
    D --> E["BaseExecutor.buildUrl"];
    E --> F["BaseExecutor.transformRequest"];
    F --> G["BaseExecutor.buildHeaders"];
    G --> H["BaseExecutor.dispatch"];
    H --> I["UpstreamProviderEndpoint"];
    I --> J["UpstreamHttpResponse"];
    J --> K["DefaultExecutor.transformResponse"];
    K --> L["ClientHttpResponse"];

    subgraph "OmniRoute Executor Framework Space"
        D -- "Selects concrete instance" --> E;
        E -- "Executes buildUrl()" --> F;
        F -- "Invokes transformRequest()" --> G;
        G -- "Applies buildHeaders()" --> H;
        H -- "Dispatches via proxyFetch" --> I;
        K -- "Parses payload" --> L;
    end
```
Sources:
- [open-sse/executors/base.ts:2-159]()
- [open-sse/executors/default.ts:1-79]()

---

## `BaseExecutor` and `DefaultExecutor`

The `BaseExecutor` class (`[open-sse/executors/base.ts]()`) provides the foundational structure and common utilities for all executors. It handles generic tasks like URL sanitization, merging abort signals, and managing provider credentials.

The `DefaultExecutor` class (`[open-sse/executors/default.ts]()`) extends `BaseExecutor` and provides a default implementation for most common LLM providers. It includes logic for:
- Handling various OpenAI-compatible and Anthropic-compatible endpoints [open-sse/services/provider.ts:30-34]().
- Applying provider-specific request defaults [open-sse/executors/default.ts:22]().
- Normalizing URLs for different services like Azure AI, DataRobot, and Watsonx [open-sse/executors/default.ts:37-46]().
- Managing tool call IDs and other specific body transformations for providers like NVIDIA [open-sse/executors/default.ts:69-70]().

### Executor Class Hierarchy

```mermaid
classDiagram
    direction LR
    class BaseExecutor {
        +buildUrl()
        +transformRequest()
        +buildHeaders()
        +dispatch()
        +transformResponse()
        +handleError()
        +mergeAbortSignals()
        +sanitizePath()
    }
    class DefaultExecutor {
        +buildUrl()
        +transformRequest()
        +buildHeaders()
        +handleOAuth()
        +applyProviderRequestDefaults()
        +stripUnsupportedParams()
        +normalizeToolCallIds()
    }
    class SpecificExecutor {
        +buildUrl()
        +transformRequest()
        +buildHeaders()
    }

    BaseExecutor <|-- DefaultExecutor
    DefaultExecutor <|-- SpecificExecutor : "(e.g., ZaiWebExecutor)"
```
Sources:
- [open-sse/executors/base.ts:2-159]()
- [open-sse/executors/default.ts:1-79]()

---

## Context Manager

The `ContextManager` (`[open-sse/services/contextManager.ts]`) is a crucial service that works in conjunction with executors to ensure that the conversation history and other contextual elements fit within the upstream model's token limits. It employs various strategies to prune messages, images, and documents when the context window is exceeded.

Key functionalities include:
- Estimating token length for different content types (text, images, documents) [open-sse/services/contextManager.ts:104-120]().
- Prioritizing which parts of the context to keep (e.g., keeping the latest images) [open-sse/services/contextManager.ts:66-73]().
- Removing older messages or replacing images with placeholders to reduce context size [open-sse/services/contextManager.ts:76]().
- Handling provider-specific context limits and environment overrides [open-sse/services/contextManager.ts:17-44]().

### Context Management Flow in BaseExecutor

```mermaid
graph TD
    A["IncomingRequestPayload"] --> B["BaseExecutor.transformRequest"];
    B --> C["ContextManager.hasContextLengthEnvOverride"];
    C --> D["ContextManager.estimateStringChars"];
    D --> E["ContextManager.removeOldestMessages"];
    E --> F["ContextManager.removeOldestImages"];
    F --> G["SanitizedRequestBody"];
    G --> H["BaseExecutor.dispatch"];
    H --> I["UpstreamProvider"];

    subgraph "Context Management Pipeline Space"
        C -- "Validates limits" --> D;
        D -- "Measures payload size" --> E;
        E -- "Trims excess turns" --> F;
    end
```
Sources:
- [open-sse/services/contextManager.ts:1-1183]()

---

## Notable Provider Executors

While `DefaultExecutor` covers many common cases, some providers require highly specialized logic due to unique API designs, authentication flows, or data transformations. These are implemented as dedicated executors.

For deep dives on specific provider implementations, see [Notable Provider Executors](#3.2.1).

Sources:
- [open-sse/executors/base.ts:1-159]()
- [open-sse/executors/default.ts:1-79]()

---

# Page: Notable Provider Executors

# Notable Provider Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/features/16573-gemini-web-gemini-4-argon.md](changelog.d/features/16573-gemini-web-gemini-4-argon.md)
- [changelog.d/features/18318-grok-cli-unadvertised-models.md](changelog.d/features/18318-grok-cli-unadvertised-models.md)
- [changelog.d/fixes/19113-live-ws-frame-assembly-linear.md](changelog.d/fixes/19113-live-ws-frame-assembly-linear.md)
- [changelog.d/fixes/19181-bedrock-cache-points-thinking.md](changelog.d/fixes/19181-bedrock-cache-points-thinking.md)
- [changelog.d/fixes/19244-cursor-resumed-segment-cache.md](changelog.d/fixes/19244-cursor-resumed-segment-cache.md)
- [changelog.d/fixes/19427-cursor-grok47-standard-speed.md](changelog.d/fixes/19427-cursor-grok47-standard-speed.md)
- [changelog.d/fixes/19503-antigravity-empty-system-parts.md](changelog.d/fixes/19503-antigravity-empty-system-parts.md)
- [changelog.d/fixes/19503-gemini-web-text-parts.md](changelog.d/fixes/19503-gemini-web-text-parts.md)
- [changelog.d/fixes/19547-opencode-zen-responses-bearer.md](changelog.d/fixes/19547-opencode-zen-responses-bearer.md)
- [changelog.d/fixes/codex-console-review-followups.md](changelog.d/fixes/codex-console-review-followups.md)
- [changelog.d/maintenance/19503-bedrock-client-cache.md](changelog.d/maintenance/19503-bedrock-client-cache.md)
- [open-sse/config/agyModels.ts](open-sse/config/agyModels.ts)
- [open-sse/config/antigravityModelAliases.ts](open-sse/config/antigravityModelAliases.ts)
- [open-sse/config/antigravitySharedModels.ts](open-sse/config/antigravitySharedModels.ts)
- [open-sse/config/cliFingerprints.ts](open-sse/config/cliFingerprints.ts)
- [open-sse/config/codexClient.ts](open-sse/config/codexClient.ts)
- [open-sse/config/grokBuild.ts](open-sse/config/grokBuild.ts)
- [open-sse/config/opencodeZenGoSharedModels.ts](open-sse/config/opencodeZenGoSharedModels.ts)
- [open-sse/config/providerHeaderProfiles.ts](open-sse/config/providerHeaderProfiles.ts)
- [open-sse/config/providers/registry/cerebras/index.ts](open-sse/config/providers/registry/cerebras/index.ts)
- [open-sse/config/providers/registry/codex/index.ts](open-sse/config/providers/registry/codex/index.ts)
- [open-sse/config/providers/registry/gemini/web/index.ts](open-sse/config/providers/registry/gemini/web/index.ts)
- [open-sse/config/providers/registry/grok-cli/index.ts](open-sse/config/providers/registry/grok-cli/index.ts)
- [open-sse/config/providers/registry/kimi/coding/runtime.ts](open-sse/config/providers/registry/kimi/coding/runtime.ts)
- [open-sse/config/providers/registry/kiro/index.ts](open-sse/config/providers/registry/kiro/index.ts)
- [open-sse/config/providers/registry/opencode/go/index.ts](open-sse/config/providers/registry/opencode/go/index.ts)
- [open-sse/config/providers/registry/opencode/zen/index.ts](open-sse/config/providers/registry/opencode/zen/index.ts)
- [open-sse/config/providers/registry/zenmux-free/index.ts](open-sse/config/providers/registry/zenmux-free/index.ts)
- [open-sse/config/providers/shared.ts](open-sse/config/providers/shared.ts)
- [open-sse/executors/antigravity/sseCollect.ts](open-sse/executors/antigravity/sseCollect.ts)
- [open-sse/executors/base/headers.ts](open-sse/executors/base/headers.ts)
- [open-sse/executors/bedrock.ts](open-sse/executors/bedrock.ts)
- [open-sse/executors/cliproxyapi.ts](open-sse/executors/cliproxyapi.ts)
- [open-sse/executors/codex.ts](open-sse/executors/codex.ts)
- [open-sse/executors/codex/reasoningPolicy.ts](open-sse/executors/codex/reasoningPolicy.ts)
- [open-sse/executors/cursor.ts](open-sse/executors/cursor.ts)
- [open-sse/executors/cursor/builtinToolBridge.ts](open-sse/executors/cursor/builtinToolBridge.ts)
- [open-sse/executors/cursor/execRejections.ts](open-sse/executors/cursor/execRejections.ts)
- [open-sse/executors/gemini-web.ts](open-sse/executors/gemini-web.ts)
- [open-sse/executors/gemini-web/browserErrors.ts](open-sse/executors/gemini-web/browserErrors.ts)
- [open-sse/executors/gemini-web/browserLease.ts](open-sse/executors/gemini-web/browserLease.ts)
- [open-sse/executors/gemini-web/capabilities.ts](open-sse/executors/gemini-web/capabilities.ts)
- [open-sse/executors/gemini-web/modeSelection.ts](open-sse/executors/gemini-web/modeSelection.ts)
- [open-sse/executors/github.ts](open-sse/executors/github.ts)
- [open-sse/executors/grok-cli.ts](open-sse/executors/grok-cli.ts)
- [open-sse/executors/grokCliAdditionalTools.ts](open-sse/executors/grokCliAdditionalTools.ts)
- [open-sse/executors/grokCliCustomTools.ts](open-sse/executors/grokCliCustomTools.ts)
- [open-sse/executors/grokCliNamespaceTools.ts](open-sse/executors/grokCliNamespaceTools.ts)
- [open-sse/executors/grokCliToolCap.ts](open-sse/executors/grokCliToolCap.ts)
- [open-sse/executors/kiro.ts](open-sse/executors/kiro.ts)
- [open-sse/executors/opencode.ts](open-sse/executors/opencode.ts)
- [open-sse/executors/opencodeFreeTierContract.ts](open-sse/executors/opencodeFreeTierContract.ts)
- [open-sse/executors/opencodeToolObservation.ts](open-sse/executors/opencodeToolObservation.ts)
- [open-sse/executors/zedClientVersion.ts](open-sse/executors/zedClientVersion.ts)
- [open-sse/handlers/chatCore/executionCredentials.ts](open-sse/handlers/chatCore/executionCredentials.ts)
- [open-sse/handlers/chatCore/upstreamRequestParams.ts](open-sse/handlers/chatCore/upstreamRequestParams.ts)
- [open-sse/services/antigravityHeaders.ts](open-sse/services/antigravityHeaders.ts)
- [open-sse/services/claudeCodeToolRemapper.ts](open-sse/services/claudeCodeToolRemapper.ts)
- [open-sse/services/cursorSessionManager.ts](open-sse/services/cursorSessionManager.ts)
- [open-sse/services/kiroModels.ts](open-sse/services/kiroModels.ts)
- [open-sse/services/kiroRegion.ts](open-sse/services/kiroRegion.ts)
- [open-sse/services/responsesInputSanitizer.ts](open-sse/services/responsesInputSanitizer.ts)
- [open-sse/services/responsesItemId.ts](open-sse/services/responsesItemId.ts)
- [open-sse/services/tokenRefresh/providers/kiro.ts](open-sse/services/tokenRefresh/providers/kiro.ts)
- [open-sse/services/usage/kiro.ts](open-sse/services/usage/kiro.ts)
- [open-sse/translator/helpers/schemaCoercion.ts](open-sse/translator/helpers/schemaCoercion.ts)
- [open-sse/translator/request/openai-responses/helpers.ts](open-sse/translator/request/openai-responses/helpers.ts)
- [open-sse/translator/request/openai-to-claude/thinkingConfig.ts](open-sse/translator/request/openai-to-claude/thinkingConfig.ts)
- [open-sse/translator/request/openai-to-cursor.ts](open-sse/translator/request/openai-to-cursor.ts)
- [open-sse/translator/request/openai-to-kiro.ts](open-sse/translator/request/openai-to-kiro.ts)
- [open-sse/translator/request/openai-to-kiro/adaptiveThinking.ts](open-sse/translator/request/openai-to-kiro/adaptiveThinking.ts)
- [open-sse/utils/cacheControlPolicy.ts](open-sse/utils/cacheControlPolicy.ts)
- [open-sse/utils/cursorAgentProtobuf.ts](open-sse/utils/cursorAgentProtobuf.ts)
- [open-sse/utils/cursorAgentProtobuf/execResults.ts](open-sse/utils/cursorAgentProtobuf/execResults.ts)
- [open-sse/utils/cursorAgentProtobuf/nativeTodoWrite.ts](open-sse/utils/cursorAgentProtobuf/nativeTodoWrite.ts)
- [open-sse/utils/cursorAgentProtobuf/toolOutputLimit.ts](open-sse/utils/cursorAgentProtobuf/toolOutputLimit.ts)
- [open-sse/utils/opencodeCliVersion.ts](open-sse/utils/opencodeCliVersion.ts)
- [open-sse/utils/opencodeHeaders.ts](open-sse/utils/opencodeHeaders.ts)
- [scripts/build/fixPlaywrightAndroid.mjs](scripts/build/fixPlaywrightAndroid.mjs)
- [scripts/build/postinstall.mjs](scripts/build/postinstall.mjs)
- [scripts/build/postinstallSupport.mjs](scripts/build/postinstallSupport.mjs)
- [scripts/check/check-cli-fingerprint-drift.ts](scripts/check/check-cli-fingerprint-drift.ts)
- [scripts/dev/responses-ws-proxy.mjs](scripts/dev/responses-ws-proxy.mjs)
- [scripts/dev/v1-ws-bridge.mjs](scripts/dev/v1-ws-bridge.mjs)
- [src/app/api/internal/codex-responses-ws/route.ts](src/app/api/internal/codex-responses-ws/route.ts)
- [src/app/api/providers/[id]/models/discovery/codex.ts](src/app/api/providers/[id]/models/discovery/codex.ts)
- [src/app/api/providers/[id]/models/discovery/providerModelsConfig.ts](src/app/api/providers/[id]/models/discovery/providerModelsConfig.ts)
- [src/lib/oauth/providers/grok-cli-oauth.ts](src/lib/oauth/providers/grok-cli-oauth.ts)
- [src/lib/oauth/providers/grok-cli.ts](src/lib/oauth/providers/grok-cli.ts)
- [src/lib/oauth/providers/kiro.ts](src/lib/oauth/providers/kiro.ts)
- [src/lib/oauth/utils/grokCliAuthJson.ts](src/lib/oauth/utils/grokCliAuthJson.ts)
- [src/lib/usage/providerLimits/quotaNormalize.ts](src/lib/usage/providerLimits/quotaNormalize.ts)
- [src/lib/vscode/reasoningMetadata.ts](src/lib/vscode/reasoningMetadata.ts)
- [src/shared/constants/claudeCodeClient.ts](src/shared/constants/claudeCodeClient.ts)
- [src/shared/constants/codexClient.ts](src/shared/constants/codexClient.ts)
- [src/shared/constants/geminiCliClient.ts](src/shared/constants/geminiCliClient.ts)
- [src/shared/reasoning/effortStandardization.ts](src/shared/reasoning/effortStandardization.ts)
- [src/shared/services/codexDiscoveryPolicy.ts](src/shared/services/codexDiscoveryPolicy.ts)
- [src/shared/utils/backgroundRefresh.ts](src/shared/utils/backgroundRefresh.ts)
- [tests/integration/cursor-e2e.test.ts](tests/integration/cursor-e2e.test.ts)
- [tests/integration/obsidian-plugin-e2e.test.ts](tests/integration/obsidian-plugin-e2e.test.ts)
- [tests/unit/agentrouter-executor-protocols.test.ts](tests/unit/agentrouter-executor-protocols.test.ts)
- [tests/unit/agy-antigravity-shared-catalog-12724.test.ts](tests/unit/agy-antigravity-shared-catalog-12724.test.ts)
- [tests/unit/agy-provider.test.ts](tests/unit/agy-provider.test.ts)
- [tests/unit/anthropic-cache-fingerprint.test.ts](tests/unit/anthropic-cache-fingerprint.test.ts)
- [tests/unit/antigravity-empty-system-parts.test.ts](tests/unit/antigravity-empty-system-parts.test.ts)
- [tests/unit/antigravity-executor-split.test.ts](tests/unit/antigravity-executor-split.test.ts)
- [tests/unit/antigravity-headers.test.ts](tests/unit/antigravity-headers.test.ts)
- [tests/unit/antigravity-live-roster-catalog-12608.test.ts](tests/unit/antigravity-live-roster-catalog-12608.test.ts)
- [tests/unit/antigravity-model-aliases.test.ts](tests/unit/antigravity-model-aliases.test.ts)
- [tests/unit/antigravity-native-toolcall-collect.test.ts](tests/unit/antigravity-native-toolcall-collect.test.ts)
- [tests/unit/antigravity-retired-public-models.test.ts](tests/unit/antigravity-retired-public-models.test.ts)
- [tests/unit/antigravity-weekly-quota-4017.test.ts](tests/unit/antigravity-weekly-quota-4017.test.ts)
- [tests/unit/base-executor-sanitize-camelcase-alias.test.ts](tests/unit/base-executor-sanitize-camelcase-alias.test.ts)
- [tests/unit/bedrock-client-reuse.test.ts](tests/unit/bedrock-client-reuse.test.ts)
- [tests/unit/cache-control-policy.test.ts](tests/unit/cache-control-policy.test.ts)
- [tests/unit/cc-bridge-transforms.test.ts](tests/unit/cc-bridge-transforms.test.ts)
- [tests/unit/chatcore-execution-credentials.test.ts](tests/unit/chatcore-execution-credentials.test.ts)
- [tests/unit/chatcore/claude-codex-effort-18746.test.ts](tests/unit/chatcore/claude-codex-effort-18746.test.ts)
- [tests/unit/claude-billing-build-revision-override.test.ts](tests/unit/claude-billing-build-revision-override.test.ts)
- [tests/unit/claude-code-tool-casing-identity-echo.test.ts](tests/unit/claude-code-tool-casing-identity-echo.test.ts)
- [tests/unit/claude-code-tool-remapper-flag-leak.test.ts](tests/unit/claude-code-tool-remapper-flag-leak.test.ts)
- [tests/unit/claude-codex-identity-version-sync.test.ts](tests/unit/claude-codex-identity-version-sync.test.ts)
- [tests/unit/claude-oauth-tool-cloak.test.ts](tests/unit/claude-oauth-tool-cloak.test.ts)
- [tests/unit/claude-server-tool-name-preserve.test.ts](tests/unit/claude-server-tool-name-preserve.test.ts)
- [tests/unit/claude-tool-name-casing-fix.test.ts](tests/unit/claude-tool-name-casing-fix.test.ts)
- [tests/unit/claude-tool-name-casing.test.ts](tests/unit/claude-tool-name-casing.test.ts)
- [tests/unit/cli-client-version-env-12417.test.ts](tests/unit/cli-client-version-env-12417.test.ts)
- [tests/unit/cli-fingerprint-drift.test.ts](tests/unit/cli-fingerprint-drift.test.ts)
- [tests/unit/cli-tools.test.ts](tests/unit/cli-tools.test.ts)
- [tests/unit/client-identity-profiles.test.ts](tests/unit/client-identity-profiles.test.ts)
- [tests/unit/cliproxyapi-executor.test.ts](tests/unit/cliproxyapi-executor.test.ts)
- [tests/unit/cliproxyapi-fallback-wiring.test.ts](tests/unit/cliproxyapi-fallback-wiring.test.ts)
- [tests/unit/cliproxyapi-recovery-residual-14629.test.ts](tests/unit/cliproxyapi-recovery-residual-14629.test.ts)
- [tests/unit/codex-client-version-fetch.test.ts](tests/unit/codex-client-version-fetch.test.ts)
- [tests/unit/codex-client-version-observability.test.ts](tests/unit/codex-client-version-observability.test.ts)
- [tests/unit/codex-client-version-refresh.test.ts](tests/unit/codex-client-version-refresh.test.ts)
- [tests/unit/codex-discovery-github-catalog-append.test.ts](tests/unit/codex-discovery-github-catalog-append.test.ts)
- [tests/unit/codex-drop-grok-reasoning.test.ts](tests/unit/codex-drop-grok-reasoning.test.ts)
- [tests/unit/codex-gpt56-catalog.test.ts](tests/unit/codex-gpt56-catalog.test.ts)
- [tests/unit/codex-gpt61-sol.test.ts](tests/unit/codex-gpt61-sol.test.ts)
- [tests/unit/codex-hidden-runtime.test.ts](tests/unit/codex-hidden-runtime.test.ts)
- [tests/unit/codex-models-catalog-refresh.test.ts](tests/unit/codex-models-catalog-refresh.test.ts)
- [tests/unit/codex-reasoning-context.test.ts](tests/unit/codex-reasoning-context.test.ts)
- [tests/unit/codex-reasoning-wire-whitelist.test.ts](tests/unit/codex-reasoning-wire-whitelist.test.ts)
- [tests/unit/codex-web-search-history-actions.test.ts](tests/unit/codex-web-search-history-actions.test.ts)
- [tests/unit/codex-ws-policy-enforcement-6564.test.ts](tests/unit/codex-ws-policy-enforcement-6564.test.ts)
- [tests/unit/copilot-cli-version-fetch.test.ts](tests/unit/copilot-cli-version-fetch.test.ts)
- [tests/unit/cursor-agent-exec-router.test.ts](tests/unit/cursor-agent-exec-router.test.ts)
- [tests/unit/cursor-agent-protobuf.test.ts](tests/unit/cursor-agent-protobuf.test.ts)
- [tests/unit/cursor-agent-session.test.ts](tests/unit/cursor-agent-session.test.ts)
- [tests/unit/cursor-agent-tool-calls.test.ts](tests/unit/cursor-agent-tool-calls.test.ts)
- [tests/unit/cursor-available-models.test.ts](tests/unit/cursor-available-models.test.ts)
- [tests/unit/cursor-builtin-tool-bridge-shape.test.ts](tests/unit/cursor-builtin-tool-bridge-shape.test.ts)
- [tests/unit/cursor-builtin-tool-bridge.test.ts](tests/unit/cursor-builtin-tool-bridge.test.ts)
- [tests/unit/cursor-catalog-combo-compat.test.ts](tests/unit/cursor-catalog-combo-compat.test.ts)
- [tests/unit/cursor-conversation-cache.test.ts](tests/unit/cursor-conversation-cache.test.ts)
- [tests/unit/cursor-held-read-range.test.ts](tests/unit/cursor-held-read-range.test.ts)
- [tests/unit/cursor-model-effort-suffix-7289.test.ts](tests/unit/cursor-model-effort-suffix-7289.test.ts)
- [tests/unit/cursor-streaming.test.ts](tests/unit/cursor-streaming.test.ts)
- [tests/unit/cursor-tool-output-limit.test.ts](tests/unit/cursor-tool-output-limit.test.ts)
- [tests/unit/deepseek-native-max-effort.test.ts](tests/unit/deepseek-native-max-effort.test.ts)
- [tests/unit/default-executor-attribution-headers.test.ts](tests/unit/default-executor-attribution-headers.test.ts)
- [tests/unit/effort-thinking-standardization-6241.test.ts](tests/unit/effort-thinking-standardization-6241.test.ts)
- [tests/unit/executor-agy.test.ts](tests/unit/executor-agy.test.ts)
- [tests/unit/executor-base-utils.test.ts](tests/unit/executor-base-utils.test.ts)
- [tests/unit/executor-bedrock-cache-points-thinking.test.ts](tests/unit/executor-bedrock-cache-points-thinking.test.ts)
- [tests/unit/executor-bedrock.test.ts](tests/unit/executor-bedrock.test.ts)
- [tests/unit/executor-codex.test.ts](tests/unit/executor-codex.test.ts)
- [tests/unit/executor-github-prefill-sanitize.test.ts](tests/unit/executor-github-prefill-sanitize.test.ts)
- [tests/unit/executor-github.test.ts](tests/unit/executor-github.test.ts)
- [tests/unit/executor-kiro.test.ts](tests/unit/executor-kiro.test.ts)
- [tests/unit/gemini-to-claude-tool-name-case-9008.test.ts](tests/unit/gemini-to-claude-tool-name-case-9008.test.ts)
- [tests/unit/gemini-web-browser-lease.test.ts](tests/unit/gemini-web-browser-lease.test.ts)
- [tests/unit/gemini-web-capabilities-9356.test.ts](tests/unit/gemini-web-capabilities-9356.test.ts)
- [tests/unit/gemini-web-lifecycle-16935.test.ts](tests/unit/gemini-web-lifecycle-16935.test.ts)
- [tests/unit/gemini-web-text-content-parts.test.ts](tests/unit/gemini-web-text-content-parts.test.ts)
- [tests/unit/gemini-web.test.ts](tests/unit/gemini-web.test.ts)
- [tests/unit/github-copilot-claude-untagged-model-14575.test.ts](tests/unit/github-copilot-claude-untagged-model-14575.test.ts)
- [tests/unit/glm-executor.test.ts](tests/unit/glm-executor.test.ts)
- [tests/unit/grok-build-context-windows-discovery.test.ts](tests/unit/grok-build-context-windows-discovery.test.ts)
- [tests/unit/grok-cli-additional-tools.test.ts](tests/unit/grok-cli-additional-tools.test.ts)
- [tests/unit/grok-cli-auth-json-paste-7610.test.ts](tests/unit/grok-cli-auth-json-paste-7610.test.ts)
- [tests/unit/grok-cli-client-version.test.ts](tests/unit/grok-cli-client-version.test.ts)
- [tests/unit/grok-cli-custom-tools.test.ts](tests/unit/grok-cli-custom-tools.test.ts)
- [tests/unit/grok-cli-namespace-custom-tools.test.ts](tests/unit/grok-cli-namespace-custom-tools.test.ts)
- [tests/unit/grok-cli-namespace-tools.test.ts](tests/unit/grok-cli-namespace-tools.test.ts)
- [tests/unit/grok-cli-oauth.test.ts](tests/unit/grok-cli-oauth.test.ts)
- [tests/unit/grok-cli-proxy-selection.test.ts](tests/unit/grok-cli-proxy-selection.test.ts)
- [tests/unit/grok-cli-reasoning-strip-6288.test.ts](tests/unit/grok-cli-reasoning-strip-6288.test.ts)
- [tests/unit/grok-cli-responses-compat.test.ts](tests/unit/grok-cli-responses-compat.test.ts)
- [tests/unit/grok-cli-strip-params.test.ts](tests/unit/grok-cli-strip-params.test.ts)
- [tests/unit/grok-cli-tool-cap.test.ts](tests/unit/grok-cli-tool-cap.test.ts)
- [tests/unit/grok-cli-unadvertised-models-5134.test.ts](tests/unit/grok-cli-unadvertised-models-5134.test.ts)
- [tests/unit/grok-cli-vision-capability.test.ts](tests/unit/grok-cli-vision-capability.test.ts)
- [tests/unit/grok-cli-web-search-tool-args.test.ts](tests/unit/grok-cli-web-search-tool-args.test.ts)
- [tests/unit/issue-13381-gemini-web-model-selection.test.ts](tests/unit/issue-13381-gemini-web-model-selection.test.ts)
- [tests/unit/issue-13652-kiro-tooldocs-repeat.test.ts](tests/unit/issue-13652-kiro-tooldocs-repeat.test.ts)
- [tests/unit/issue-14629-remaining-executors-400-recovery.test.ts](tests/unit/issue-14629-remaining-executors-400-recovery.test.ts)
- [tests/unit/kimi-coding-apikey-quota-4435.test.ts](tests/unit/kimi-coding-apikey-quota-4435.test.ts)
- [tests/unit/kimi-coding-model-discovery.test.ts](tests/unit/kimi-coding-model-discovery.test.ts)
- [tests/unit/kiro-available-models.test.ts](tests/unit/kiro-available-models.test.ts)
- [tests/unit/kiro-builderid-branded-gateway-profilearn-400.test.ts](tests/unit/kiro-builderid-branded-gateway-profilearn-400.test.ts)
- [tests/unit/kiro-builderid-improperly-formed-15621.test.ts](tests/unit/kiro-builderid-improperly-formed-15621.test.ts)
- [tests/unit/kiro-catalog-real-models.test.ts](tests/unit/kiro-catalog-real-models.test.ts)
- [tests/unit/kiro-gpt56-family-registration.test.ts](tests/unit/kiro-gpt56-family-registration.test.ts)
- [tests/unit/kiro-idc-cross-region.test.ts](tests/unit/kiro-idc-cross-region.test.ts)
- [tests/unit/kiro-long-tool-description-docs.test.ts](tests/unit/kiro-long-tool-description-docs.test.ts)
- [tests/unit/kiro-orphan-tooluse-13170.test.ts](tests/unit/kiro-orphan-tooluse-13170.test.ts)
- [tests/unit/kiro-region-ssrf-guard.test.ts](tests/unit/kiro-region-ssrf-guard.test.ts)
- [tests/unit/kiro-runtime-gateway-fallback.test.ts](tests/unit/kiro-runtime-gateway-fallback.test.ts)
- [tests/unit/kiro-tool-args-streaming.test.ts](tests/unit/kiro-tool-args-streaming.test.ts)
- [tests/unit/l1-oauth-autosync-default.test.ts](tests/unit/l1-oauth-autosync-default.test.ts)
- [tests/unit/models-test-all-route.test.ts](tests/unit/models-test-all-route.test.ts)
- [tests/unit/opencode-background-identity-headers.test.ts](tests/unit/opencode-background-identity-headers.test.ts)
- [tests/unit/opencode-cli-headers-synthesis-5997.test.ts](tests/unit/opencode-cli-headers-synthesis-5997.test.ts)
- [tests/unit/opencode-cli-version.test.ts](tests/unit/opencode-cli-version.test.ts)
- [tests/unit/opencode-executor.test.ts](tests/unit/opencode-executor.test.ts)
- [tests/unit/opencode-free-tier-request-contract.test.ts](tests/unit/opencode-free-tier-request-contract.test.ts)
- [tests/unit/opencode-go-catalog-alignment.test.ts](tests/unit/opencode-go-catalog-alignment.test.ts)
- [tests/unit/opencode-go-effort-aliases-6922.test.ts](tests/unit/opencode-go-effort-aliases-6922.test.ts)
- [tests/unit/opencode-go-effort-aliases-8353.test.ts](tests/unit/opencode-go-effort-aliases-8353.test.ts)
- [tests/unit/opencode-grok-responses-format.test.ts](tests/unit/opencode-grok-responses-format.test.ts)
- [tests/unit/opencode-keyed-published-endpoint.test.ts](tests/unit/opencode-keyed-published-endpoint.test.ts)
- [tests/unit/opencode-models-discovery-x-api-key.test.ts](tests/unit/opencode-models-discovery-x-api-key.test.ts)
- [tests/unit/opencode-muse-spark-1-3-responses-12674.test.ts](tests/unit/opencode-muse-spark-1-3-responses-12674.test.ts)
- [tests/unit/opencode-session-fingerprint-headers-10571.test.ts](tests/unit/opencode-session-fingerprint-headers-10571.test.ts)
- [tests/unit/opencode-zen-deepseek-free-context.test.ts](tests/unit/opencode-zen-deepseek-free-context.test.ts)
- [tests/unit/opencode-zen-go-shared-models.test.ts](tests/unit/opencode-zen-go-shared-models.test.ts)
- [tests/unit/opencode-zen-responses-auth.test.ts](tests/unit/opencode-zen-responses-auth.test.ts)
- [tests/unit/plan3-p0.test.ts](tests/unit/plan3-p0.test.ts)
- [tests/unit/provider-header-profiles.test.ts](tests/unit/provider-header-profiles.test.ts)
- [tests/unit/provider-models-discovery-split.test.ts](tests/unit/provider-models-discovery-split.test.ts)
- [tests/unit/provider-models-route-codex.test.ts](tests/unit/provider-models-route-codex.test.ts)
- [tests/unit/providerlimits-quotanormalize-split.test.ts](tests/unit/providerlimits-quotanormalize-split.test.ts)
- [tests/unit/reasoning-input-policy-summary-11108.test.ts](tests/unit/reasoning-input-policy-summary-11108.test.ts)
- [tests/unit/refactor-buildHeaders-opencode.test.ts](tests/unit/refactor-buildHeaders-opencode.test.ts)
- [tests/unit/refactor-opencodeHeaders.test.ts](tests/unit/refactor-opencodeHeaders.test.ts)
- [tests/unit/repro-8841-context-overflow-opencode.test.ts](tests/unit/repro-8841-context-overflow-opencode.test.ts)
- [tests/unit/responses-input-sanitizer-name.test.ts](tests/unit/responses-input-sanitizer-name.test.ts)
- [tests/unit/responses-input-sanitizer-websearch-id.test.ts](tests/unit/responses-input-sanitizer-websearch-id.test.ts)
- [tests/unit/responses-to-chat-tool-schema-sanitize-18679.test.ts](tests/unit/responses-to-chat-tool-schema-sanitize-18679.test.ts)
- [tests/unit/responses-ws-proxy-error-sanitization.test.mjs](tests/unit/responses-ws-proxy-error-sanitization.test.mjs)
- [tests/unit/responses-ws-proxy-multi-turn-history.test.ts](tests/unit/responses-ws-proxy-multi-turn-history.test.ts)
- [tests/unit/responses-ws-proxy.test.mjs](tests/unit/responses-ws-proxy.test.mjs)
- [tests/unit/strip-internal-omniroute-markers.test.ts](tests/unit/strip-internal-omniroute-markers.test.ts)
- [tests/unit/t27-github-copilot-response-format.test.ts](tests/unit/t27-github-copilot-response-format.test.ts)
- [tests/unit/t28-model-catalog-updates.test.ts](tests/unit/t28-model-catalog-updates.test.ts)
- [tests/unit/translator-openai-to-cursor.test.ts](tests/unit/translator-openai-to-cursor.test.ts)
- [tests/unit/translator-openai-to-kiro.test.ts](tests/unit/translator-openai-to-kiro.test.ts)
- [tests/unit/ui/grok-device-oauth-modal.test.tsx](tests/unit/ui/grok-device-oauth-modal.test.tsx)
- [tests/unit/usage-providers.test.ts](tests/unit/usage-providers.test.ts)
- [tests/unit/v1-ws-bridge-frame-limits.test.ts](tests/unit/v1-ws-bridge-frame-limits.test.ts)
- [tests/unit/version-refresh-retry-window.test.ts](tests/unit/version-refresh-retry-window.test.ts)
- [tests/unit/vscode-token-routes-gpt56.test.ts](tests/unit/vscode-token-routes-gpt56.test.ts)
- [tests/unit/vscode-token-routes.test.ts](tests/unit/vscode-token-routes.test.ts)
- [tests/unit/ws-bridge-client-address.test.ts](tests/unit/ws-bridge-client-address.test.ts)
- [tests/unit/xai-oauth-discovery.test.ts](tests/unit/xai-oauth-discovery.test.ts)
- [tests/unit/zenmux-free-provider.test.ts](tests/unit/zenmux-free-provider.test.ts)

</details>



This page provides a detailed technical deep dive into several key provider executors within OmniRoute. It covers their implementation, data flow, and critical functions, focusing on how they interact with their respective upstream APIs and handle specific provider-centric logic. The executors discussed include OpenCode (Zen/Go free tier), Codex, Antigravity, Kiro, GLM, GitHub Copilot, Grok CLI, Cursor, cliproxyapi, and web-session executors.

## OpenCode (Zen/Go Free Tier) Executor

The OpenCode executor (`open-sse/executors/opencode.ts` [open-sse/executors/opencode.ts:1-1834]()) is designed to handle requests for OpenCode's Zen and Go free-tier services. It incorporates sophisticated logic for account rotation, proxy management, and free-tier contract enforcement.

### Implementation Details

The `OpencodeExecutor` class extends `BaseExecutor` [open-sse/executors/base.ts:1-20]() and implements methods for building URLs, headers, and handling responses specific to OpenCode.

#### Key Features:

*   **Free Tier Contract Enforcement**: The executor checks if a request is eligible for the free tier using `isGatedFreeTierRequest()` [open-sse/executors/opencodeFreeTierContract.ts:68-68]() and `resolveFreeTierCredential()` [open-sse/executors/opencodeFreeTierContract.ts:75-75](). It prepares free-tier requests with `prepareFreeTierRequest()` [open-sse/executors/opencodeFreeTierContract.ts:73-73]() and notes outcomes with `noteFreeTierOutcome()` [open-sse/executors/opencodeFreeTierContract.ts:71-71]().
*   **Account Rotation and Resilience**: OpenCode uses account rotation for resilience. Functions like `pickRotatableAccount()` [open-sse/executors/opencode.ts:46-46]() and `recordRotationSnapshot()` [open-sse/executors/opencode.ts:51-51]() manage account selection and track rotation events. It also handles transient failures and cooldowns using `markCooldown()` [open-sse/executors/opencode.ts:54-54]() and `isRetriableUpstreamFailure()` [open-sse/executors/opencode.ts:120-120]().
*   **Proxy Management**: The executor integrates with OmniRoute's proxy system. It can run requests with direct fetch context or through a proxy using `runWithDirectFetchContext()` [open-sse/executors/opencode.ts:18-18]() and `runWithProxyContext()` [open-sse/executors/opencode.ts:19-19](). It also guards required account proxies with `guardRequiredAccountProxies()` [open-sse/executors/opencode.ts:42-42]().
*   **Effort Tiers**: OpenCode Go models support various "effort" levels (e.g., "low", "high", "max"). The `EFFORT_LEVELS` constant [open-sse/executors/opencode.ts:172-172]() defines these for different base models.
*   **Muse Spark Stream Normalization**: For Muse Spark models, it normalizes stream finish reasons and applies output budget floors using `createMuseSparkStreamFinishNormalizer()` [open-sse/executors/opencodeMuseSpark.ts:81-84]() and `applyOpencodeOutputBudgetFloors()` [open-sse/executors/opencodeMuseSpark.ts:80-84]().

### Data Flow

1.  An incoming request is received by the `OpencodeExecutor` [open-sse/executors/opencode.ts:1-1834]().
2.  It determines if the request is for a free-tier model using `isGatedFreeTierRequest()` [open-sse/executors/opencodeFreeTierContract.ts:68-68]().
3.  If it's a free-tier request, `prepareFreeTierRequest()` [open-sse/executors/opencodeFreeTierContract.ts:73-73]() modifies the request as needed.
4.  The executor resolves an account, potentially rotating through available accounts based on health and proxy configurations.
5.  Headers are built, including forwarding client headers with `forwardOpencodeClientHeaders()` [open-sse/utils/opencodeHeaders.ts:34-36]() and applying tool name length aliases with `applyOpencodeToolNameLengthAliases()` [open-sse/executors/opencode.ts:40-40]().
6.  The request is sent to the OpenCode API.
7.  Responses are processed, including handling stream stalls with `makeStallGuardedCall()` [open-sse/executors/opencodeResponsesStall.ts:114-116]() and normalizing Muse Spark stream finishes.
8.  Account health and rotation snapshots are updated based on the response outcome.

### OpenCode Executor Data Flow
```mermaid
graph TD
    "IncomingRequest" --> "IsFreeTierRequest"
    "IsFreeTierRequest" -- "Yes" --> "PrepareFreeTierRequest"
    "IsFreeTierRequest" -- "No" --> "ResolveAccount"
    "PrepareFreeTierRequest" --> "ResolveAccount"
    "ResolveAccount" --> "BuildHeadersAndAliases"
    "BuildHeadersAndAliases" --> "SendRequestToOpenCodeAPI"
    "SendRequestToOpenCodeAPI" --> "ProcessResponse"
    "ProcessResponse" -- "StreamStalled" --> "HandleStreamStall"
    "ProcessResponse" -- "MuseSpark" --> "NormalizeMuseSparkStream"
    "ProcessResponse" -- "Other" --> "UpdateAccountHealth"
    "HandleStreamStall" --> "UpdateAccountHealth"
    "NormalizeMuseSparkStream" --> "UpdateAccountHealth"
    "UpdateAccountHealth" --> "ReturnResponse"
```
Sources:
- [open-sse/executors/opencode.ts:1-1834]()
- [open-sse/executors/opencodeFreeTierContract.ts:67-78]()
- [open-sse/utils/opencodeHeaders.ts:33-36]()
- [open-sse/executors/opencodeMuseSpark.ts:80-84]()
- [open-sse/executors/opencodeResponsesStall.ts:113-116]()
- [open-sse/executors/base.ts:1-20]()

## Codex Executor

The Codex executor (`open-sse/executors/codex.ts` [open-sse/executors/codex.ts:1-1644]()) is tailored for interacting with the Codex API, which is often associated with GitHub Copilot. It features specific handling for WebSocket transport, rate limiting, and client identity.

### Implementation Details

The `CodexExecutor` class extends `BaseExecutor` [open-sse/executors/codex.ts:14-20]() and manages the complexities of the Codex API.

#### Key Features:

*   **WebSocket Transport**: Codex can utilize a WebSocket transport for responses. The executor dynamically loads the `wreq-js` native module for WebSocket functionality using `loadDynamicModule()` [open-sse/executors/codex/wreqLoader.ts:1-9](). `getCodexWebSocketTransport()` [open-sse/executors/codex.ts:108-120]() handles this lazy loading and graceful fallback. The `OMNIROUTE_CODEX_WS_ENABLED` feature flag [tests/unit/executor-codex.test.ts:134-136]() can disable this globally.
*   **Rate Limiting**: Codex has distinct quota pools ("codex" and "spark"). `getCodexModelScope()` [open-sse/executors/codex.ts:8-8]() and `getCodexRateLimitKey()` [open-sse/executors/codex.ts:9-9]() are used to identify the correct scope for rate limiting. `parseCodexQuotaHeaders()` [open-sse/executors/codex/quota.ts:1-50]() extracts quota information from upstream headers.
*   **Client Identity and Fingerprinting**: The executor applies various client identity headers and metadata using functions like `applyCodexClientIdentityHeaders()` [open-sse/executors/codex.ts:33-33]() and `withCodexFingerprintCredentials()` [open-sse/executors/codex.ts:39-39](). This is crucial for mimicking legitimate client behavior.
*   **Responses API**: It supports the `/responses` subpath, including a `/responses/compact` mode [tests/unit/executor-codex.test.ts:161-164]().
*   **Tool Normalization**: `normalizeCodexTools()` [open-sse/executors/codex/tools.ts:1-80]() handles tool-related transformations.

### Data Flow

1.  An incoming request is processed by `CodexExecutor` [open-sse/executors/codex.ts:14-20]().
2.  `buildUrl()` constructs the target URL, potentially including `/responses` or `/responses/compact` [tests/unit/executor-codex.test.ts:151-165]().
3.  `buildHeaders()` adds authorization tokens, workspace IDs, and client identity headers [tests/unit/executor-codex.test.ts:167-186]().
4.  The executor checks if WebSocket transport is required using `isCodexResponsesWebSocketRequired()` [tests/unit/executor-codex.test.ts:12-12](), considering both connection-specific settings and the `OMNIROUTE_CODEX_WS_ENABLED` flag [tests/unit/executor-codex.test.ts:121-148]().
5.  If WebSocket is used, `getCodexWebSocketTransport()` [open-sse/executors/codex.ts:108-120]() provides the `wreq-js` WebSocket factory.
6.  The request is sent to the Codex API.
7.  Response headers are parsed for quota information using `parseCodexQuotaHeaders()` [open-sse/executors/codex/quota.ts:1-50]().
8.  The response body is processed, potentially handling SSE events or compact responses.

### Codex Executor Data Flow
```mermaid
graph TD
    "IncomingRequest" --> "CodexExecutorBuildUrl"
    "CodexExecutorBuildUrl" --> "CodexExecutorBuildHeaders"
    "CodexExecutorBuildHeaders" --> "IsWebSocketRequired"
    "IsWebSocketRequired" -- "Yes" --> "GetWreqJsWebSocketTransport"
    "IsWebSocketRequired" -- "No" --> "SendHttpRequest"
    "GetWreqJsWebSocketTransport" --> "SendWebSocketRequest"
    "SendHttpRequest" --> "ReceiveResponse"
    "SendWebSocketRequest" --> "ReceiveResponse"
    "ReceiveResponse" --> "ParseQuotaHeaders"
    "ReceiveResponse" --> "ProcessResponseBody"
    "ProcessResponseBody" --> "ReturnResponse"
```
Sources:
- [open-sse/executors/codex.ts:1-1644]()
- [open-sse/executors/codex/wreqLoader.ts:1-9]()
- [open-sse/executors/codex/quota.ts:1-50]()
- [open-sse/executors/codex/tools.ts:1-80]()
- [tests/unit/executor-codex.test.ts:1-187]()
- [open-sse/executors/base.ts:1-20]()

## Antigravity Executor

The Antigravity executor (`open-sse/executors/antigravity.ts`) is designed for Google's Antigravity API, which powers Gemini models. It includes complex logic for handling 429 rate limits, credit management, project bootstrapping, and specific Gemini model behaviors.

### Implementation Details

The `AntigravityExecutor` class extends `BaseExecutor` [open-sse/executors/base.ts:1-20]() and manages the unique aspects of the Antigravity API.

#### Key Features:

*   **429 Rate Limit Handling**: It employs a sophisticated 429 engine with `classify429()` and `decide429()` to determine retry strategies. It also remembers refusals with `rememberAntigravity429Refusal()` and builds replay responses with `buildAntigravityRefusalReplayResponse()`.
*   **Credit Management**: Antigravity uses a credit system. The executor handles credit-related logic with `shouldRetryWithCredits()`, `shouldUseCreditsFirst()`, and `handleCreditsFailure()`. Credit balances are persisted and cached.
*   **Project Bootstrapping**: Antigravity often requires a project ID. `ensureAntigravityProjectAssigned()` ensures a project is assigned, and `persistDiscoveredAntigravityProjectId()` stores it.
*   **Model-Specific Behaviors**: It handles specific Gemini model characteristics, such as stripping trailing model turns and resolving output caps.
*   **Request Envelope**: Requests are wrapped in an `AntigravityRequestEnvelope` which includes project, model, user agent, and request type.
*   **Schema Sanitization**: `cleanJSONSchemaForAntigravity()` removes unsupported JSON Schema constraints that Antigravity's API would reject.

### Data Flow

1.  An incoming request is received by `AntigravityExecutor`.
2.  `ensureAntigravityProjectAssigned()` verifies or assigns a project ID.
3.  The request body is finalized and wrapped in an `AntigravityRequestEnvelope`.
4.  Headers are built, including scrubbing proxy and fingerprint headers and adding Antigravity-specific content headers.
5.  The executor checks for active 429 refusals and credit availability.
6.  `sendAntigravityRequest()` sends the request.
7.  Responses are processed. If a 429 is encountered, `decide429()` determines if a retry is possible.
8.  Credit balances are updated based on the response.
9.  SSE text is processed and flushed using `processAntigravitySSEText()` and `flushAntigravitySSEText()`.

### Antigravity Executor Data Flow
```mermaid
graph TD
    "IncomingRequest" --> "EnsureProjectAssigned"
    "EnsureProjectAssigned" --> "FinalizeRequestBodyAndEnvelope"
    "FinalizeRequestBodyAndEnvelope" --> "BuildHeadersAndScrubSensitiveData"
    "BuildHeadersAndScrubSensitiveData" --> "Check429RefusalsAndCredits"
    "Check429RefusalsAndCredits" -- "RefusedOrNoCredits" --> "HandleRefusalOrCreditFailure"
    "Check429RefusalsAndCredits" -- "OK" --> "SendAntigravityRequest"
    "SendAntigravityRequest" --> "ReceiveResponse"
    "ReceiveResponse" --> "Is429"
    "Is429" -- "Yes" --> "Decide429RetryStrategy"
    "Is429" -- "No" --> "ProcessSSETextAndUpdateCredits"
    "Decide429RetryStrategy" --> "SendAntigravityRequest"
    "ProcessSSETextAndUpdateCredits" --> "ReturnResult"
    "HandleRefusalOrCreditFailure" --> "ReturnResult"
```
Sources:
- [open-sse/executors/antigravity.ts:1-250]()
- [open-sse/executors/base.ts:1-20]()

## Kiro Executor

The Kiro executor (`open-sse/executors/kiro.ts` [open-sse/executors/kiro.ts:1-1266]()) is designed to interact with the Kiro API, focusing on tool call repair and specific model capabilities.

### Implementation Details

The `KiroExecutor` class extends `BaseExecutor` [open-sse/executors/base.ts:1-20]().

#### Key Features:

*   **Tool Call Repair**: Kiro executor includes logic for repairing tool calls, which is enabled by the `KIRO_TOOL_CALL_REPAIR_ENABLED` feature flag [open-sse/executors/kiro/toolCallRepair.ts:1-50](). This ensures that tool calls conform to the expected format.
*   **Model Capabilities**: It leverages `kiroModels.ts` to understand and adapt to specific Kiro model capabilities.
*   **Request Transformation**: It transforms requests to align with the Kiro API's expectations, including handling tool definitions and function calls (`openai-to-kiro.ts` [open-sse/translator/request/openai-to-kiro.ts:1-181]()).

### Data Flow

1.  An incoming request is received by `KiroExecutor` [open-sse/executors/kiro.ts:1-1266]().
2.  The request is transformed, involving `openai-to-kiro.ts` [open-sse/translator/request/openai-to-kiro.ts:1-181]() for protocol translation.
3.  If tool call repair is active, tool calls are repaired [open-sse/executors/kiro/toolCallRepair.ts:1-50]().
4.  The request is sent to the Kiro API.
5.  The response is received and processed.

Sources:
- [open-sse/executors/kiro.ts:1-1266]()
- [open-sse/translator/request/openai-to-kiro.ts:1-181]()
- [open-sse/executors/base.ts:1-20]()

## Cursor Executor

The Cursor executor (`open-sse/executors/cursor.ts` [open-sse/executors/cursor.ts:1-1886]()) manages communication with Cursor's agent RPC endpoint (`agent.v1.AgentService/Run`).

### Implementation Details

The `CursorExecutor` class extends `BaseExecutor` [open-sse/executors/cursor.ts:13-13]() and handles protobuf framing, bidirectional streaming over HTTP/2, and builtin tool bridging.

#### Key Features:

*   **RPC Endpoint Routing**: Communicates with Cursor's `agent.v1.AgentService/Run` RPC, supporting models like `auto`, `composer-*`, `claude-*`, `gpt-*`, and `gemini-*` [open-sse/executors/cursor.ts:3-11]().
*   **Protobuf Payload Handling**: Uses helper modules like `cursorAgentProtobuf.ts` [open-sse/executors/cursor.ts:18-39]() to encode requests and decode incoming server frames (`ExecServerEvent`, `CursorTurnUsage`, etc.).
*   **Builtin Tool Bridging**: Integrates built-in tools (such as git diff, bash execution, TODO writes) via `builtinToolBridge.ts` [open-sse/executors/cursor.ts:70-78]().
*   **HTTP/2 Stream Driving**: Implements specialized streaming drivers (`streamDriver.ts` [open-sse/executors/cursor.ts:85-85](), `h2AgentStream.ts` [open-sse/executors/cursor.ts:88-88]()) to maintain long-lived bidirectional streams.

### Data Flow

1.  An incoming chat completion request is received by `CursorExecutor`.
2.  Prompt formatting, tool definitions, and image payloads are serialized into Cursor's protobuf agent request body via `buildAgentRequestBody()` [open-sse/executors/cursor.ts:18-18]().
3.  Bearer tokens and API keys are resolved via `resolveCursorBearerToken()` [open-sse/services/cursorApiKeyAuth.ts:64-64]().
4.  An HTTP/2 stream is opened against the Cursor agent endpoint (`resolveCursorAgentUrl()` [open-sse/executors/cursor.ts:84-84]()).
5.  Incoming server messages are decoded (`decodeAgentServerMessage()` [open-sse/executors/cursor.ts:19-19]()), tool executions are bridged if requested, and SSE chunks are emitted back to the client.

### Cursor Executor Data Flow
```mermaid
graph TD
    "IncomingRequest" --> "BuildAgentRequestBody"
    "BuildAgentRequestBody" --> "ResolveCursorBearerToken"
    "ResolveCursorBearerToken" --> "OpenCursorH2Stream"
    "OpenCursorH2Stream" --> "DriveCursorH2Stream"
    "DriveCursorH2Stream" --> "DecodeAgentServerMessage"
    "DecodeAgentServerMessage" --> "BridgeBuiltinToolsOrEmitSSE"
    "BridgeBuiltinToolsOrEmitSSE" --> "ReturnResponseStream"
```
Sources:
- [open-sse/executors/cursor.ts:1-1886]()
- [open-sse/services/cursorApiKeyAuth.ts:60-66]()
- [open-sse/executors/base.ts:1-20]()

## GLM Executor

The GLM executor (`open-sse/executors/glm.ts`) is tailored for the GLM (General Language Model) API, with specific handling for model configuration and request parameters.

### Implementation Details

The `GlmExecutor` class extends `BaseExecutor` [open-sse/executors/base.ts:1-20]().

#### Key Features:

*   **GLM-Specific Configuration**: It uses `glmProvider.ts` [open-sse/config/glmProvider.ts:1-35]() to manage GLM-specific provider configurations and model details.
*   **Request Parameter Adjustments**: The executor adjusts request parameters to match the GLM API's requirements, such as handling `temperature` and `top_p`.

### Data Flow

1.  An incoming request is received by `GlmExecutor`.
2.  Model configuration from `glmProvider.ts` [open-sse/config/glmProvider.ts:1-35]() is applied.
3.  Request parameters are adjusted.
4.  The request is sent to the GLM API.
5.  The response is received and processed.

Sources:
- [open-sse/executors/glm.ts]()
- [open-sse/config/glmProvider.ts:1-35]()
- [open-sse/executors/base.ts:1-20]()

## GitHub Copilot Executor

The GitHub Copilot executor (`open-sse/executors/github.ts`) is designed to interact with the GitHub Copilot API, which is a specialized service.

### Implementation Details

The `GithubExecutor` class extends `BaseExecutor` [open-sse/executors/base.ts:1-20]().

#### Key Features:

*   **Copilot-Specific Models**: It uses `githubCopilotModels.ts` to manage models specific to GitHub Copilot.
*   **Authentication**: Handles authentication mechanisms specific to GitHub Copilot, often involving OAuth tokens.

### Data Flow

1.  An incoming request is received by `GithubExecutor`.
2.  Authentication credentials are applied.
3.  The request is sent to the GitHub Copilot API.
4.  The response is received and processed.

Sources:
- [open-sse/executors/github.ts]()
- [open-sse/executors/base.ts:1-20]()

## Grok CLI Executor

The Grok CLI executor (`open-sse/executors/grok-cli.ts` [open-sse/executors/grok-cli.ts:1-424]()) is designed to interface with the Grok CLI / Grok Build proxy using OAuth authentication.

### Implementation Details

The `GrokCliExecutor` class extends `BaseExecutor` [open-sse/executors/base.ts:1-20]().

#### Key Features:

*   **Responses API Compatibility**: Routes Responses API requests through Grok's chat proxy with token refresh logic (`GROK_BUILD_TOKEN_URL`, `GROK_BUILD_RESPONSES_URL`) [open-sse/executors/grok-cli.ts:9-17]().
*   **Tool & Reasoning Sanity**: Sanitizes function call outputs (`sanitizeGrokBuildFunctionCallOutput()` [open-sse/executors/grok-cli.ts:68-102]()), hoists additional tools, and normalizes reasoning effort (`normalizeGrokBuildReasoning()` [open-sse/executors/grok-cli.ts:155-175]()).

### Data Flow

1.  An incoming request is received by `GrokCliExecutor`.
2.  Request parameters, reasoning configuration, and tool outputs are sanitized [open-sse/executors/grok-cli.ts:68-125]().
3.  The request is authenticated via OAuth session headers (`getGrokBuildSessionHeaders()` [open-sse/executors/grok-cli.ts:11-11]()).
4.  The request is dispatched to Grok Build's endpoint and the response is processed.

Sources:
- [open-sse/executors/grok-cli.ts:1-424]()
- [open-sse/executors/base.ts:1-20]()

## cliproxyapi Executor

The `cliproxyapi` executor (`open-sse/executors/cliproxyapi.ts` [open-sse/executors/cliproxyapi.ts:1-547]()) routes requests to a local CLIProxyAPI instance.

### Implementation Details

The `CliProxyApiExecutor` class extends `BaseExecutor` [open-sse/executors/cliproxyapi.ts:18-23]().

#### Key Features:

*   **OpenAI-Compatible Wire Format**: Always uses `/v1/chat/completions`, delegating internal model detection and CSH/CCH signing to CLIProxyAPI [open-sse/executors/cliproxyapi.ts:1-16]().
*   **MCP Tool Namespace Rewriting**: Rewrites reserved `mcp_*` prefixes to avoid upstream billing gates (`applyMcpToolNameRewrite()` [open-sse/executors/cliproxyapi.ts:86-146]()).
*   **Dynamic Base URL Resolution**: Resolves target base URL via database settings (`cliproxyapi_url`), environment variables, or default `127.0.0.1:8317` [open-sse/executors/cliproxyapi.ts:148-177]().

### Data Flow

1.  An incoming request is received by `CliProxyApiExecutor`.
2.  Base URL and auth tokens are resolved.
3.  MCP tool names are rewritten if necessary to bypass reserved namespaces [open-sse/executors/cliproxyapi.ts:86-146]().
4.  The request is sent to the local CLIProxyAPI endpoint and responses are streamed back.

Sources:
- [open-sse/executors/cliproxyapi.ts:1-547]()
- [open-sse/executors/base.ts:18-23]()

## Web-Session Executors (e.g., Gemini Web / DuckDuckGo Web)

Web-session executors, such as `gemini-web.ts` [open-sse/executors/gemini-web.ts:1-935]() and `duckduckgo-web.ts`, are designed to perform web scraping or interact with web services that require maintaining a session or mimicking browser behavior via Playwright automation.

### Implementation Details

The `GeminiWebExecutor` extends `BaseExecutor` [open-sse/executors/gemini-web.ts:16-16]() and drives Google Gemini's web interface using cookies (`__Secure-1PSID` + `__Secure-1PSIDTS`).

#### Key Features:

*   **Cookie Authentication & Browser Leases**: Manages browser launching via `getStableLauncher()` [open-sse/executors/gemini-web.ts:25-25]() and normalizes cookie input [open-sse/executors/gemini-web.ts:26-26]().
*   **Prompt Flattening**: Flattens multi-turn OpenAI messages into a single prompt transcript suitable for Gemini's web UI input box (`buildGeminiPrompt()` [open-sse/executors/gemini-web.ts:138-172]()).
*   **Pseudo-Streaming**: Waits for the full Gemini response and formats it into completion chunks or single SSE payloads.

### Data Flow

1.  An incoming request is received by `GeminiWebExecutor`.
2.  Cookies and session parameters are validated. Playwright launches or reuses a browser instance via `getStableLauncher()` [open-sse/executors/gemini-web.ts:25-25]().
3.  Conversation history is flattened into a single prompt string using `buildGeminiPrompt()` [open-sse/executors/gemini-web.ts:138-172]().
4.  The browser automation types the prompt into the web UI, selects the model/thinking mode, and captures the generated response.
5.  The response is formatted as an OpenAI-compatible chat completion or stream chunk and returned.

Sources:
- [open-sse/executors/gemini-web.ts:1-935]()
- [open-sse/executors/base.ts:1-20]()

---

# Page: OAuth & Token Health

# OAuth & Token Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19121-muse-refresh-policy-state.md](changelog.d/fixes/19121-muse-refresh-policy-state.md)
- [changelog.d/fixes/19433-codex-refresh-error-redaction.md](changelog.d/fixes/19433-codex-refresh-error-redaction.md)
- [changelog.d/fixes/19433-m365-client-rejection-backoff.md](changelog.d/fixes/19433-m365-client-rejection-backoff.md)
- [changelog.d/fixes/19433-refresh-error-redaction-rest.md](changelog.d/fixes/19433-refresh-error-redaction-rest.md)
- [changelog.d/fixes/19433-token-refresh-errors.md](changelog.d/fixes/19433-token-refresh-errors.md)
- [docs/guides/KIRO_SETUP.md](docs/guides/KIRO_SETUP.md)
- [open-sse/executors/devin-desktop.ts](open-sse/executors/devin-desktop.ts)
- [open-sse/handlers/chatCore/skipCredentialRefresh.ts](open-sse/handlers/chatCore/skipCredentialRefresh.ts)
- [open-sse/services/musePolicyRefusal.ts](open-sse/services/musePolicyRefusal.ts)
- [open-sse/services/tokenRefresh.ts](open-sse/services/tokenRefresh.ts)
- [open-sse/services/tokenRefresh/circuitBreaker.ts](open-sse/services/tokenRefresh/circuitBreaker.ts)
- [open-sse/services/tokenRefresh/providers/cline.ts](open-sse/services/tokenRefresh/providers/cline.ts)
- [open-sse/services/tokenRefresh/providers/codebuddyShared.ts](open-sse/services/tokenRefresh/providers/codebuddyShared.ts)
- [open-sse/services/tokenRefresh/providers/codex.ts](open-sse/services/tokenRefresh/providers/codex.ts)
- [open-sse/services/tokenRefresh/providers/copilot.ts](open-sse/services/tokenRefresh/providers/copilot.ts)
- [open-sse/services/tokenRefresh/providers/m365.ts](open-sse/services/tokenRefresh/providers/m365.ts)
- [open-sse/services/tokenRefresh/providers/museCode.ts](open-sse/services/tokenRefresh/providers/museCode.ts)
- [open-sse/services/tokenRefresh/providers/openference.ts](open-sse/services/tokenRefresh/providers/openference.ts)
- [open-sse/services/tokenRefresh/providers/qoder.ts](open-sse/services/tokenRefresh/providers/qoder.ts)
- [open-sse/services/tokenRefresh/shared.ts](open-sse/services/tokenRefresh/shared.ts)
- [open-sse/services/tokenRefresh/transientError.ts](open-sse/services/tokenRefresh/transientError.ts)
- [open-sse/utils/publicCreds.ts](open-sse/utils/publicCreds.ts)
- [src/app/api/oauth/[provider]/[action]/route.ts](src/app/api/oauth/[provider]/[action]/route.ts)
- [src/app/api/providers/[id]/refresh/route.ts](src/app/api/providers/[id]/refresh/route.ts)
- [src/app/api/providers/[id]/test/oauthTestConfig.ts](src/app/api/providers/[id]/test/oauthTestConfig.ts)
- [src/app/api/providers/[id]/test/route.ts](src/app/api/providers/[id]/test/route.ts)
- [src/lib/catalog/openrouterCatalog.ts](src/lib/catalog/openrouterCatalog.ts)
- [src/lib/oauth/constants/oauth.ts](src/lib/oauth/constants/oauth.ts)
- [src/lib/oauth/providers.ts](src/lib/oauth/providers.ts)
- [src/lib/oauth/providers/devin-desktop.ts](src/lib/oauth/providers/devin-desktop.ts)
- [src/lib/oauth/providers/index.ts](src/lib/oauth/providers/index.ts)
- [src/lib/tokenHealthCheck.ts](src/lib/tokenHealthCheck.ts)
- [src/shared/components/OAuthModal.tsx](src/shared/components/OAuthModal.tsx)
- [src/shared/constants/providers/oauth.ts](src/shared/constants/providers/oauth.ts)
- [src/sse/services/tokenRefresh.ts](src/sse/services/tokenRefresh.ts)
- [tests/unit/antigravity-geoblock-resilience.test.ts](tests/unit/antigravity-geoblock-resilience.test.ts)
- [tests/unit/claude-oauth-provider.test.ts](tests/unit/claude-oauth-provider.test.ts)
- [tests/unit/codex-manual-refresh-rotating-guard.test.ts](tests/unit/codex-manual-refresh-rotating-guard.test.ts)
- [tests/unit/kiro-api-key-service.test.ts](tests/unit/kiro-api-key-service.test.ts)
- [tests/unit/nvidia-nim-validator.test.ts](tests/unit/nvidia-nim-validator.test.ts)
- [tests/unit/oauth-modal-grok-cli-browser-login-7013.test.ts](tests/unit/oauth-modal-grok-cli-browser-login-7013.test.ts)
- [tests/unit/oauth-providers-config.test.ts](tests/unit/oauth-providers-config.test.ts)
- [tests/unit/oauth-providers-error-handling.test.ts](tests/unit/oauth-providers-error-handling.test.ts)
- [tests/unit/oauth-redirect-uri-mismatch.test.ts](tests/unit/oauth-redirect-uri-mismatch.test.ts)
- [tests/unit/oauth-test-config-8408.test.ts](tests/unit/oauth-test-config-8408.test.ts)
- [tests/unit/proxy-connection-test.test.ts](tests/unit/proxy-connection-test.test.ts)
- [tests/unit/publicCreds.test.ts](tests/unit/publicCreds.test.ts)
- [tests/unit/qoder-oauth-config.test.ts](tests/unit/qoder-oauth-config.test.ts)
- [tests/unit/token-health-check.test.ts](tests/unit/token-health-check.test.ts)
- [tests/unit/token-health-no-refresh-token-expired-5326.test.ts](tests/unit/token-health-no-refresh-token-expired-5326.test.ts)
- [tests/unit/token-refresh-service.test.ts](tests/unit/token-refresh-service.test.ts)
- [tests/unit/windsurf-devin-executors.test.ts](tests/unit/windsurf-devin-executors.test.ts)
- [tests/unit/xai-oauth-test-supported.test.ts](tests/unit/xai-oauth-test-supported.test.ts)

</details>



## Purpose and Scope

This page details OmniRoute's implementation of OAuth authentication, focusing on how it manages provider configurations, handles device and web-based authentication flows, maintains token health through a background refresh service, performs credential health checks, and presents this information via a dedicated API and UI modal.

---

## 1. OAuth Provider Configurations & Registry

OmniRoute supports numerous OAuth and token-based providers, each with specific configurations defining authorization URLs, client IDs, code challenge methods, and custom parameters. These configurations are managed across `src/lib/oauth/constants/oauth.ts` [src/lib/oauth/constants/oauth.ts:1-](), `src/lib/oauth/providers/index.ts` [src/lib/oauth/providers/index.ts:1-](), and metadata catalogs in `src/shared/constants/providers/oauth.ts` [src/shared/constants/providers/oauth.ts:1-]().

*   **Public Credentials & PKCE**: Public OAuth client credentials for desktop and CLI integrations are retrieved securely via `resolvePublicCred` [open-sse/utils/publicCreds.ts](). They rely on Proof Key for Code Exchange (PKCE) with `codeChallengeMethod: "S256"` [src/lib/oauth/constants/oauth.ts:35-68]().
*   **Multi-Account Isolation (`prompt: "login"`)**: For providers like OpenAI Codex, OmniRoute injects `prompt: "login"` into extra parameters. This forces Auth0 to re-authenticate the user instead of reusing an existing browser session, preventing OAuth flow #2 from invalidating the refresh token family of OAuth flow #1 [src/lib/oauth/constants/oauth.ts:72-84]().
*   **Provider Registry (`PROVIDERS`)**: The central dictionary in `src/lib/oauth/providers/index.ts` maps provider identifiers (`claude`, `codex`, `antigravity`, `github`, `grok-cli`, `kiro`, etc.) to their specific handlers and configuration objects [src/lib/oauth/providers/index.ts:43-90]().

Sources:
* `src/lib/oauth/constants/oauth.ts:1-164`
* `src/lib/oauth/providers/index.ts:1-92`
* `src/shared/constants/providers/oauth.ts:1-208`

---

## 2. Authentication Flows (Web, Device & Import)

OmniRoute exposes dynamic endpoints in `src/app/api/oauth/[provider]/[action]/route.ts` to orchestrate login sessions [src/app/api/oauth/[provider]/[action]/route.ts:1-156](). Three primary flows are supported:

1.  **Authorization Code Flow with PKCE (Web Flow)**: Used by providers like Claude, Codex, Antigravity, and Grok Build (`grok-cli`). Initiated via `GET /api/oauth/[provider]/authorize`, which builds the PKCE challenge and authorization URL using `generateAuthData` [src/lib/oauth/providers.ts:134-176](). Google-based providers automatically handle loopback-to-public URL upgrades for remote deployments via `resolveBrowserOAuthRedirectUri` [src/lib/oauth/providers.ts:71-112]().
2.  **Device Code Flow**: Used by GitHub Copilot, Kiro, Amazon Q, CodeBuddy, and MiniMax Code. The user obtains a verification code via `GET /api/oauth/[provider]/device-code` [src/app/api/oauth/[provider]/[action]/route.ts:159](), confirms it on the provider's portal, and OmniRoute completes persistence via `POST /api/oauth/[provider]/device-complete`.
3.  **Token Import & Paste Flows**: Providers such as Devin Desktop/CLI and Grok Build permit direct token ingestion or `.grok/auth.json` imports via `POST /api/oauth/[provider]/import-token` [src/app/api/oauth/[provider]/[action]/route.ts:96-104]().

```mermaid
graph TD
    UserInit["User Initiates OAuth"] --> FlowCheck{"Is Device Code Flow?"}
    FlowCheck -- Yes --> DeviceCodeReq["GET /api/oauth/[provider]/device-code"]
    DeviceCodeReq --> PollLoop["POST /api/oauth/[provider]/poll"]
    PollLoop -- Success --> Complete["POST /api/oauth/[provider]/device-complete"]
    FlowCheck -- No --> WebAuthReq["GET /api/oauth/[provider]/authorize"]
    WebAuthReq --> RedirectUser["User Grants Permission on Upstream"]
    RedirectUser --> Callback["Redirects to OmniRoute Callback URI"]
    Callback --> Exchange["POST /api/oauth/[provider]/exchange"]
    Exchange --> Persist["Persist Connection via connectionPersistence.ts"]
    Complete --> Persist
```
Sources:
* `src/app/api/oauth/[provider]/[action]/route.ts:1-175`
* `src/lib/oauth/providers.ts:71-176`
* `src/shared/components/OAuthModal.tsx:40-88`

---

## 3. Token Refresh Service & Circuit Breaker

Proactive token renewal runs as a background scheduler defined in `src/lib/tokenHealthCheck.ts`, ticking every 60 seconds (`TICK_MS`) to sweep eligible connections before expiration [src/lib/tokenHealthCheck.ts:8-44]().

*   **Orchestration**: The core refresh execution happens in `open-sse/services/tokenRefresh.ts` and `src/sse/services/tokenRefresh.ts`, managing in-flight deduplication maps, Compare-And-Swap (CAS) guards, and retry closures [open-sse/services/tokenRefresh.ts:1-47]().
*   **Lead Times (`REFRESH_LEAD_MS`)**: Per-provider lead times dictate when proactive refreshes trigger. For instance, Chatgpt uses 60s, Codex/Claude use 5 minutes, and non-rotating Google tokens use 15 minutes [open-sse/services/tokenRefresh.ts:125-139]().
*   **Proxy Safety (`resolveProxyForCredentials`)**: Background refresh requests evaluate proxy bindings using `resolveProxyForCredentials` in `src/sse/services/tokenRefresh.ts`. If an assigned proxy pool is dead and `PROXY_FAIL_OPEN` is disabled, the system refuses to egress token refreshes over direct connections, preventing IP provenance leaks [src/sse/services/tokenRefresh.ts:55-94]().

```mermaid
sequenceDiagram
    participant Scheduler as "tokenHealthCheck.ts"
    participant RefreshSvc as "tokenRefresh.ts"
    participant ProxyResolver as "resolveProxyForCredentials"
    participant ProviderAPI as "OAuth Provider API"
    participant DB as "db/providers.ts"

    Scheduler->>DB: "getProviderConnections()"
    DB-->>Scheduler: "Eligible connections"
    loop For each connection
        Scheduler->>RefreshSvc: "refreshAccessToken(provider, refreshToken, credentials)"
        RefreshSvc->>ProxyResolver: "resolveProxyForCredentials(provider, credentials)"
        ProxyResolver-->>RefreshSvc: "Proxy configuration or block"
        RefreshSvc->>ProviderAPI: "POST /token (refresh_token grant)"
        ProviderAPI-->>RefreshSvc: "New access_token, refresh_token, expiry"
        RefreshSvc->>DB: "updateProviderConnection(connectionId, tokens)"
        DB-->>RefreshSvc: "Persisted successfully"
    end
```
Sources:
* `src/lib/tokenHealthCheck.ts:1-54`
* `open-sse/services/tokenRefresh.ts:1-139`
* `src/sse/services/tokenRefresh.ts:55-105`

---

## 4. Credential Health Checks & Testing

OmniRoute performs targeted verification probes via `src/app/api/providers/[id]/test/route.ts` [src/app/api/providers/[id]/test/route.ts:1-60]() and `oauthTestConfig.ts` [src/app/api/providers/[id]/test/oauthTestConfig.ts:1-35]().

*   **Model-Surface Probing**: For Google-derived OAuth providers (`antigravity` and `agy`), `buildAntigravityProbe` tests the actual Cloud Code model endpoint (`streamGenerateContent`) rather than a simple userinfo ping, ensuring geo-blocks or invalid project bindings are accurately surfaced without false greens [src/app/api/providers/[id]/test/oauthTestConfig.ts:25-82]().
*   **Expired Retry Backoff**: When connections experience temporary expiration faults, retry counters and timestamps (`expiredRetryCount`, `expiredRetryAt`) are tracked inside `providerSpecificData` with exponential backoff [src/lib/tokenHealthCheck.ts:110-165]().

Sources:
* `src/app/api/providers/[id]/test/route.ts:1-90`
* `src/app/api/providers/[id]/test/oauthTestConfig.ts:25-140`
* `src/lib/tokenHealthCheck.ts:110-165`

---

## 5. Token Health API & Modal UI

Manual triggers and user interfaces allow operators to inspect and repair authentication states.

*   **API Endpoint**: `POST /api/providers/[id]/refresh` invokes manual token refreshing outside the scheduled background sweep.
*   **Modal UI (`OAuthModal.tsx`)**: The UI component in `src/shared/components/OAuthModal.tsx` handles device code countdowns, PKCE browser windows, manual token paste panels, and M365 web flows [src/shared/components/OAuthModal.tsx:1-175]().

```mermaid
stateDiagram-v2
    [*] --> Waiting: "Open Modal"
    Waiting --> DeviceCodeFlow: "Provider uses device-code"
    Waiting --> BrowserFlow: "Provider uses PKCE browser flow"
    Waiting --> TokenPaste: "Provider supports import-token"
    DeviceCodeFlow --> Polling: "Poll /api/oauth/[provider]/poll"
    Polling --> Success: "Tokens received & stored"
    Polling --> Error: "Device code expired / failed"
    BrowserFlow --> Redirect: "Open popup for authorization"
    Redirect --> Callback: "Redirects to callback URI"
    Callback --> Exchange: "POST /exchange code"
    Exchange --> Success: "Tokens received"
    TokenPaste --> Saving: "User submits raw token/JSON"
    Saving --> Success: "Credential persisted"
    Success --> [*]: "Modal closes / onSuccess()"
    Error --> Waiting: "Retry flow"
```
Sources:
* `src/shared/components/OAuthModal.tsx:1-190`
* `src/shared/components/OAuthModalPanels.tsx:1-50`
* `src/app/api/providers/[id]/refresh/route.ts:1-50`

---

# Page: Model Catalog, Discovery & Pricing

# Model Catalog, Discovery & Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/features/16178-context-window-override-add-and-catalog.md](changelog.d/features/16178-context-window-override-add-and-catalog.md)
- [changelog.d/fixes/18604-nvidia-gpt-oss-20b-catalog.md](changelog.d/fixes/18604-nvidia-gpt-oss-20b-catalog.md)
- [changelog.d/fixes/18917-antigravity-live-wire-tier-aliases.md](changelog.d/fixes/18917-antigravity-live-wire-tier-aliases.md)
- [changelog.d/fixes/19039-hidden-effort-variants.md](changelog.d/fixes/19039-hidden-effort-variants.md)
- [changelog.d/fixes/19210-codex-websocket-empty-turn.md](changelog.d/fixes/19210-codex-websocket-empty-turn.md)
- [changelog.d/fixes/19232-synced-endpoint-precedence.md](changelog.d/fixes/19232-synced-endpoint-precedence.md)
- [changelog.d/fixes/19253-free-only-empty-listing-cut.md](changelog.d/fixes/19253-free-only-empty-listing-cut.md)
- [changelog.d/fixes/19322-tool-alias-collision-catalog-prefix.md](changelog.d/fixes/19322-tool-alias-collision-catalog-prefix.md)
- [changelog.d/fixes/19337-model-import-capabilities-and-passthrough-vision.md](changelog.d/fixes/19337-model-import-capabilities-and-passthrough-vision.md)
- [changelog.d/fixes/19338-mistral-empty-turn-and-tool-id.md](changelog.d/fixes/19338-mistral-empty-turn-and-tool-id.md)
- [changelog.d/fixes/19512-ollama-cloud-free-tier-removed.md](changelog.d/fixes/19512-ollama-cloud-free-tier-removed.md)
- [changelog.d/fixes/19544-model-card-overflow.md](changelog.d/fixes/19544-model-card-overflow.md)
- [config/quality/free-catalog-evidence.json](config/quality/free-catalog-evidence.json)
- [docs/changelog/fragments/15659.md](docs/changelog/fragments/15659.md)
- [docs/diagrams/cli-terminal.svg](docs/diagrams/cli-terminal.svg)
- [docs/diagrams/comparison-table.svg](docs/diagrams/comparison-table.svg)
- [docs/diagrams/free-tier-budget.svg](docs/diagrams/free-tier-budget.svg)
- [docs/diagrams/promise-pillars.svg](docs/diagrams/promise-pillars.svg)
- [docs/diagrams/readme-hero.svg](docs/diagrams/readme-hero.svg)
- [docs/reference/FREE_TIERS.md](docs/reference/FREE_TIERS.md)
- [docs/screenshots/free-tier-budget-card.svg](docs/screenshots/free-tier-budget-card.svg)
- [open-sse/config/claudeCodeCompatibleIdentity.ts](open-sse/config/claudeCodeCompatibleIdentity.ts)
- [open-sse/config/freeModelCatalog.data.ts](open-sse/config/freeModelCatalog.data.ts)
- [open-sse/config/freeTierCatalog.ts](open-sse/config/freeTierCatalog.ts)
- [open-sse/config/glmProvider.ts](open-sse/config/glmProvider.ts)
- [open-sse/config/nvidiaHostedModels.snapshot.json](open-sse/config/nvidiaHostedModels.snapshot.json)
- [open-sse/config/providers/registry/anthropic/index.ts](open-sse/config/providers/registry/anthropic/index.ts)
- [open-sse/config/providers/registry/bedrock/index.ts](open-sse/config/providers/registry/bedrock/index.ts)
- [open-sse/config/providers/registry/claude/index.ts](open-sse/config/providers/registry/claude/index.ts)
- [open-sse/config/providers/registry/nvidia/index.ts](open-sse/config/providers/registry/nvidia/index.ts)
- [open-sse/config/providers/registry/vertex/index.ts](open-sse/config/providers/registry/vertex/index.ts)
- [open-sse/config/providers/registry/vertex/partner/index.ts](open-sse/config/providers/registry/vertex/partner/index.ts)
- [open-sse/config/providers/registry/zai/index.ts](open-sse/config/providers/registry/zai/index.ts)
- [open-sse/executors/glm.ts](open-sse/executors/glm.ts)
- [open-sse/mcp-server/__tests__/glmCodingProviderConfig.test.ts](open-sse/mcp-server/__tests__/glmCodingProviderConfig.test.ts)
- [open-sse/services/autoCombo/advertisedLimits.ts](open-sse/services/autoCombo/advertisedLimits.ts)
- [open-sse/services/autoCombo/intelligenceLookupCache.ts](open-sse/services/autoCombo/intelligenceLookupCache.ts)
- [open-sse/services/combo/autoStrategy.ts](open-sse/services/combo/autoStrategy.ts)
- [open-sse/services/devinDesktopModels.ts](open-sse/services/devinDesktopModels.ts)
- [open-sse/services/modelFamilyFallback.ts](open-sse/services/modelFamilyFallback.ts)
- [open-sse/services/providerCostData.ts](open-sse/services/providerCostData.ts)
- [open-sse/translator/helpers/toolCallHelper.ts](open-sse/translator/helpers/toolCallHelper.ts)
- [open-sse/utils/emptyTurnPolicy.ts](open-sse/utils/emptyTurnPolicy.ts)
- [open-sse/utils/functionalGatewayMirrors.ts](open-sse/utils/functionalGatewayMirrors.ts)
- [open-sse/utils/registeredEffortVariants.ts](open-sse/utils/registeredEffortVariants.ts)
- [scripts/docs/gen-readme-promise-pillars.mjs](scripts/docs/gen-readme-promise-pillars.mjs)
- [src/app/(dashboard)/dashboard/providers/[id]/__tests__/passthroughModelsSectionVision.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/__tests__/passthroughModelsSectionVision.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/__tests__/phase1e.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/__tests__/phase1e.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/__tests__/providerModelsSectionContextOverride.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/__tests__/providerModelsSectionContextOverride.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/__tests__/useModelImportHandlers.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/__tests__/useModelImportHandlers.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/__tests__/useModelVisibilityHandlers.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/__tests__/useModelVisibilityHandlers.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/CompatibleModelsSection.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/CompatibleModelsSection.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/ContextWindowOverrideEditor.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/ContextWindowOverrideEditor.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/CustomModelsSection.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/CustomModelsSection.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/ModelComboBadge.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/ModelComboBadge.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/ModelRow.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/ModelRow.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/PassthroughModelRow.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/PassthroughModelRow.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/PassthroughModelsSection.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/PassthroughModelsSection.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/ProviderModelsSection.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/ProviderModelsSection.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/customModelsAddContextWindow.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/customModelsAddContextWindow.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/hooks/modelImportWarning.ts](src/app/(dashboard)/dashboard/providers/[id]/hooks/modelImportWarning.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/hooks/useModelCompatState.ts](src/app/(dashboard)/dashboard/providers/[id]/hooks/useModelCompatState.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/hooks/useModelImportHandlers.ts](src/app/(dashboard)/dashboard/providers/[id]/hooks/useModelImportHandlers.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/hooks/useModelVisibilityHandlers.ts](src/app/(dashboard)/dashboard/providers/[id]/hooks/useModelVisibilityHandlers.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/hooks/useProviderContextOverrides.ts](src/app/(dashboard)/dashboard/providers/[id]/hooks/useProviderContextOverrides.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/providerPageHelpers.ts](src/app/(dashboard)/dashboard/providers/[id]/providerPageHelpers.ts)
- [src/app/api/provider-models/route.ts](src/app/api/provider-models/route.ts)
- [src/app/api/providers/[id]/models/devinDesktopDiscovery.ts](src/app/api/providers/[id]/models/devinDesktopDiscovery.ts)
- [src/app/api/providers/[id]/models/discovery/helpers.ts](src/app/api/providers/[id]/models/discovery/helpers.ts)
- [src/app/api/providers/[id]/sync-models/route.ts](src/app/api/providers/[id]/sync-models/route.ts)
- [src/app/api/v1/models/catalog.ts](src/app/api/v1/models/catalog.ts)
- [src/app/api/v1/models/catalogCache.ts](src/app/api/v1/models/catalogCache.ts)
- [src/app/api/v1/models/catalogHelpers.ts](src/app/api/v1/models/catalogHelpers.ts)
- [src/app/api/v1/models/catalogNodeModality.ts](src/app/api/v1/models/catalogNodeModality.ts)
- [src/app/api/v1/models/catalogPagination.ts](src/app/api/v1/models/catalogPagination.ts)
- [src/app/api/v1/models/catalogProviderMaps.ts](src/app/api/v1/models/catalogProviderMaps.ts)
- [src/app/api/v1/models/catalogResponse.ts](src/app/api/v1/models/catalogResponse.ts)
- [src/app/api/v1beta/models/route.ts](src/app/api/v1beta/models/route.ts)
- [src/app/callback/page.tsx](src/app/callback/page.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/lib/combos/builderOptions.ts](src/lib/combos/builderOptions.ts)
- [src/lib/combos/staleModelPrune.ts](src/lib/combos/staleModelPrune.ts)
- [src/lib/combos/staleModelRefs.ts](src/lib/combos/staleModelRefs.ts)
- [src/lib/db/apiKeys/publishedModelLookup.ts](src/lib/db/apiKeys/publishedModelLookup.ts)
- [src/lib/db/migrations/186_conversation_turn_nodes_last_seen_index.sql](src/lib/db/migrations/186_conversation_turn_nodes_last_seen_index.sql)
- [src/lib/db/modelIntelligenceGeneration.ts](src/lib/db/modelIntelligenceGeneration.ts)
- [src/lib/db/models.ts](src/lib/db/models.ts)
- [src/lib/db/models/activeSyncedCatalog.ts](src/lib/db/models/activeSyncedCatalog.ts)
- [src/lib/db/models/aliases.ts](src/lib/db/models/aliases.ts)
- [src/lib/db/models/compat.ts](src/lib/db/models/compat.ts)
- [src/lib/db/models/customVisionOverride.ts](src/lib/db/models/customVisionOverride.ts)
- [src/lib/db/models/freeOnlyAdmission.ts](src/lib/db/models/freeOnlyAdmission.ts)
- [src/lib/db/models/synced.ts](src/lib/db/models/synced.ts)
- [src/lib/db/providers/nodePrefix.ts](src/lib/db/providers/nodePrefix.ts)
- [src/lib/db/providers/nodes.ts](src/lib/db/providers/nodes.ts)
- [src/lib/modelCapabilities.ts](src/lib/modelCapabilities.ts)
- [src/lib/modelCapabilityResolutionSnapshot.ts](src/lib/modelCapabilityResolutionSnapshot.ts)
- [src/lib/modelMetadataRegistry.ts](src/lib/modelMetadataRegistry.ts)
- [src/lib/modelsDevSync.ts](src/lib/modelsDevSync.ts)
- [src/lib/oauth/utils/pkceLoopbackWarning.ts](src/lib/oauth/utils/pkceLoopbackWarning.ts)
- [src/lib/providerModels/managedAvailableModels.ts](src/lib/providerModels/managedAvailableModels.ts)
- [src/lib/providerModels/managedModelImport.ts](src/lib/providerModels/managedModelImport.ts)
- [src/lib/providerModels/modelDiscovery.ts](src/lib/providerModels/modelDiscovery.ts)
- [src/lib/providerModels/modelSyncTimings.ts](src/lib/providerModels/modelSyncTimings.ts)
- [src/lib/providerModels/reactiveModelSync.ts](src/lib/providerModels/reactiveModelSync.ts)
- [src/lib/providers/modelMetadataPrecedence.ts](src/lib/providers/modelMetadataPrecedence.ts)
- [src/lib/providers/staticModels.ts](src/lib/providers/staticModels.ts)
- [src/shared/components/OAuthModalPanels.tsx](src/shared/components/OAuthModalPanels.tsx)
- [src/shared/components/compression/compressionPipelineModel.ts](src/shared/components/compression/compressionPipelineModel.ts)
- [src/shared/components/compression/engineConfigSave.ts](src/shared/components/compression/engineConfigSave.ts)
- [src/shared/constants/modelSpecs.ts](src/shared/constants/modelSpecs.ts)
- [src/shared/constants/pricing/frontier-labs.ts](src/shared/constants/pricing/frontier-labs.ts)
- [src/shared/constants/pricing/inference-hosts.ts](src/shared/constants/pricing/inference-hosts.ts)
- [src/shared/constants/pricing/shared-tiers.ts](src/shared/constants/pricing/shared-tiers.ts)
- [src/shared/services/modelSyncScheduler.ts](src/shared/services/modelSyncScheduler.ts)
- [tests/integration/gemini-model-catalog-auth-prefix.test.ts](tests/integration/gemini-model-catalog-auth-prefix.test.ts)
- [tests/unit/10313-catalog-cache-key-hashing.test.ts](tests/unit/10313-catalog-cache-key-hashing.test.ts)
- [tests/unit/11836-custom-alias-pruned-by-sync.test.ts](tests/unit/11836-custom-alias-pruned-by-sync.test.ts)
- [tests/unit/12627-catalog-inflight-timeout.test.ts](tests/unit/12627-catalog-inflight-timeout.test.ts)
- [tests/unit/9147-catalog-eventloop-yield.test.ts](tests/unit/9147-catalog-eventloop-yield.test.ts)
- [tests/unit/antigravity-38-flash-tiered-only-account-15659.test.ts](tests/unit/antigravity-38-flash-tiered-only-account-15659.test.ts)
- [tests/unit/api-models-shared-custom-models-read.test.ts](tests/unit/api-models-shared-custom-models-read.test.ts)
- [tests/unit/api-providers-models-discovery-response.test.ts](tests/unit/api-providers-models-discovery-response.test.ts)
- [tests/unit/api/sync-models-readiness.test.ts](tests/unit/api/sync-models-readiness.test.ts)
- [tests/unit/auto-combo-credentialed-model-pool.test.ts](tests/unit/auto-combo-credentialed-model-pool.test.ts)
- [tests/unit/auto-combo-request-path-cpu-16814.test.ts](tests/unit/auto-combo-request-path-cpu-16814.test.ts)
- [tests/unit/catalog-cache-bounds.test.ts](tests/unit/catalog-cache-bounds.test.ts)
- [tests/unit/catalog-hidden-effort-variants-18726.test.ts](tests/unit/catalog-hidden-effort-variants-18726.test.ts)
- [tests/unit/catalog-prefix-lookup-budget.test.ts](tests/unit/catalog-prefix-lookup-budget.test.ts)
- [tests/unit/catalog-pricing-lookup-index-8697.test.ts](tests/unit/catalog-pricing-lookup-index-8697.test.ts)
- [tests/unit/catalog-pricing-name-fallbacks.test.ts](tests/unit/catalog-pricing-name-fallbacks.test.ts)
- [tests/unit/chatcore-hierarchical-admission.test.ts](tests/unit/chatcore-hierarchical-admission.test.ts)
- [tests/unit/codex-effort-variants-ultra-16027.test.ts](tests/unit/codex-effort-variants-ultra-16027.test.ts)
- [tests/unit/codex-websocket-empty-turn-19009.test.ts](tests/unit/codex-websocket-empty-turn-19009.test.ts)
- [tests/unit/combo-auto-candidate-expansion.test.ts](tests/unit/combo-auto-candidate-expansion.test.ts)
- [tests/unit/combo-builder-custom-provider-alias-14135.test.ts](tests/unit/combo-builder-custom-provider-alias-14135.test.ts)
- [tests/unit/combo-builder-effort-variants-8072.test.ts](tests/unit/combo-builder-effort-variants-8072.test.ts)
- [tests/unit/combo-builder-hidden-base-variants-16977.test.ts](tests/unit/combo-builder-hidden-base-variants-16977.test.ts)
- [tests/unit/combo-builder-options-route.test.ts](tests/unit/combo-builder-options-route.test.ts)
- [tests/unit/combo-builder-static-media-models.test.ts](tests/unit/combo-builder-static-media-models.test.ts)
- [tests/unit/combo-catalog-max-input-tokens.test.ts](tests/unit/combo-catalog-max-input-tokens.test.ts)
- [tests/unit/combo-stale-auto-prune-13505.test.ts](tests/unit/combo-stale-auto-prune-13505.test.ts)
- [tests/unit/combo-stale-model-refs-13505.test.ts](tests/unit/combo-stale-model-refs-13505.test.ts)
- [tests/unit/compression/engine-config-empty-number.test.ts](tests/unit/compression/engine-config-empty-number.test.ts)
- [tests/unit/compression/engine-config-save.test.ts](tests/unit/compression/engine-config-save.test.ts)
- [tests/unit/custom-models-live-catalog-12597.test.ts](tests/unit/custom-models-live-catalog-12597.test.ts)
- [tests/unit/deepseek-thinking-efforts.test.ts](tests/unit/deepseek-thinking-efforts.test.ts)
- [tests/unit/discovery-free-only-policy.test.ts](tests/unit/discovery-free-only-policy.test.ts)
- [tests/unit/discovery-live-capability-enrichment.test.ts](tests/unit/discovery-live-capability-enrichment.test.ts)
- [tests/unit/free-badge-provider-gate.test.ts](tests/unit/free-badge-provider-gate.test.ts)
- [tests/unit/free-catalog-audit-17028.test.ts](tests/unit/free-catalog-audit-17028.test.ts)
- [tests/unit/free-models-paid-veto-17028.test.ts](tests/unit/free-models-paid-veto-17028.test.ts)
- [tests/unit/free-models.test.ts](tests/unit/free-models.test.ts)
- [tests/unit/free-tier-reaudit-2026-09.test.ts](tests/unit/free-tier-reaudit-2026-09.test.ts)
- [tests/unit/glm-5.3-catalog-and-effort-tiers.test.ts](tests/unit/glm-5.3-catalog-and-effort-tiers.test.ts)
- [tests/unit/glm-anthropic-thinking-budget-tokens.test.ts](tests/unit/glm-anthropic-thinking-budget-tokens.test.ts)
- [tests/unit/glm-sse-transform-arity.test.ts](tests/unit/glm-sse-transform-arity.test.ts)
- [tests/unit/live-model-catalog-reconciliation-8926.test.ts](tests/unit/live-model-catalog-reconciliation-8926.test.ts)
- [tests/unit/managed-available-models.test.ts](tests/unit/managed-available-models.test.ts)
- [tests/unit/managed-model-import.test.ts](tests/unit/managed-model-import.test.ts)
- [tests/unit/model-alias-seed.test.ts](tests/unit/model-alias-seed.test.ts)
- [tests/unit/model-compat-vision-custom-node-prefix.test.ts](tests/unit/model-compat-vision-custom-node-prefix.test.ts)
- [tests/unit/model-discovery-free-metadata.test.ts](tests/unit/model-discovery-free-metadata.test.ts)
- [tests/unit/model-discovery-reasoning-levels.test.ts](tests/unit/model-discovery-reasoning-levels.test.ts)
- [tests/unit/model-import-degraded-catalog-15159.test.ts](tests/unit/model-import-degraded-catalog-15159.test.ts)
- [tests/unit/model-metadata-precedence.test.ts](tests/unit/model-metadata-precedence.test.ts)
- [tests/unit/model-metadata-registry-collision-log.test.ts](tests/unit/model-metadata-registry-collision-log.test.ts)
- [tests/unit/model-spec-lookup-index-8697.test.ts](tests/unit/model-spec-lookup-index-8697.test.ts)
- [tests/unit/model-sync-empty-discovery-19143.test.ts](tests/unit/model-sync-empty-discovery-19143.test.ts)
- [tests/unit/model-sync-route.test.ts](tests/unit/model-sync-route.test.ts)
- [tests/unit/model-sync-scheduler.test.ts](tests/unit/model-sync-scheduler.test.ts)
- [tests/unit/models-catalog-combo-active-seat-limits.test.ts](tests/unit/models-catalog-combo-active-seat-limits.test.ts)
- [tests/unit/models-catalog-combo-metadata.test.ts](tests/unit/models-catalog-combo-metadata.test.ts)
- [tests/unit/models-catalog-disable-thinking-level-variants.test.ts](tests/unit/models-catalog-disable-thinking-level-variants.test.ts)
- [tests/unit/models-catalog-functional-gateway-permissions.test.ts](tests/unit/models-catalog-functional-gateway-permissions.test.ts)
- [tests/unit/models-catalog-functional-gateway.test.ts](tests/unit/models-catalog-functional-gateway.test.ts)
- [tests/unit/models-catalog-pagination.test.ts](tests/unit/models-catalog-pagination.test.ts)
- [tests/unit/models-catalog-route.test.ts](tests/unit/models-catalog-route.test.ts)
- [tests/unit/models-dev-pricing-memoization-8697.test.ts](tests/unit/models-dev-pricing-memoization-8697.test.ts)
- [tests/unit/modelsDevSync-extended.test.ts](tests/unit/modelsDevSync-extended.test.ts)
- [tests/unit/noauth-autocombo-hidden-7620.test.ts](tests/unit/noauth-autocombo-hidden-7620.test.ts)
- [tests/unit/nvidia-eol-catalog.test.ts](tests/unit/nvidia-eol-catalog.test.ts)
- [tests/unit/nvidia-free-regime-18499.test.ts](tests/unit/nvidia-free-regime-18499.test.ts)
- [tests/unit/nvidia-nim-registry-6108.test.ts](tests/unit/nvidia-nim-registry-6108.test.ts)
- [tests/unit/oauth-modal-codex-lan-ip-8046.test.ts](tests/unit/oauth-modal-codex-lan-ip-8046.test.ts)
- [tests/unit/payload-free-evidence.test.ts](tests/unit/payload-free-evidence.test.ts)
- [tests/unit/perf-waterfall-elimination.test.ts](tests/unit/perf-waterfall-elimination.test.ts)
- [tests/unit/pricing-fallback.test.ts](tests/unit/pricing-fallback.test.ts)
- [tests/unit/provider-connection-row-mobile-layout.test.ts](tests/unit/provider-connection-row-mobile-layout.test.ts)
- [tests/unit/provider-model-row-card-overflow-19543.test.ts](tests/unit/provider-model-row-card-overflow-19543.test.ts)
- [tests/unit/provider-models-management-auth-contract.test.mjs](tests/unit/provider-models-management-auth-contract.test.mjs)
- [tests/unit/provider-models-management-route.test.ts](tests/unit/provider-models-management-route.test.ts)
- [tests/unit/provider-scoped-aliases.test.ts](tests/unit/provider-scoped-aliases.test.ts)
- [tests/unit/providers-autosync-ssrf-323.test.ts](tests/unit/providers-autosync-ssrf-323.test.ts)
- [tests/unit/quota-trackers-batch-init.test.ts](tests/unit/quota-trackers-batch-init.test.ts)
- [tests/unit/reactive-model-sync.test.ts](tests/unit/reactive-model-sync.test.ts)
- [tests/unit/resolve-model-alias-index-8697.test.ts](tests/unit/resolve-model-alias-index-8697.test.ts)
- [tests/unit/reverse-models-dev-providers-8697.test.ts](tests/unit/reverse-models-dev-providers-8697.test.ts)
- [tests/unit/scheduler-6h-stagger-13973.test.ts](tests/unit/scheduler-6h-stagger-13973.test.ts)
- [tests/unit/siliconflow-discovery-paid-evidence-17028.test.ts](tests/unit/siliconflow-discovery-paid-evidence-17028.test.ts)
- [tests/unit/siliconflow-paid-free-17028.test.ts](tests/unit/siliconflow-paid-free-17028.test.ts)
- [tests/unit/sse-stream-buffer-bytes.test.ts](tests/unit/sse-stream-buffer-bytes.test.ts)
- [tests/unit/synced-capability-warmup-8697.test.ts](tests/unit/synced-capability-warmup-8697.test.ts)
- [tests/unit/synced-row-models-body-18510.test.ts](tests/unit/synced-row-models-body-18510.test.ts)
- [tests/unit/t12-pricing-updates.test.ts](tests/unit/t12-pricing-updates.test.ts)
- [tests/unit/t31-t33-t34-t38-model-specs.test.ts](tests/unit/t31-t33-t34-t38-model-specs.test.ts)
- [tests/unit/tool-name-alias-collision.test.ts](tests/unit/tool-name-alias-collision.test.ts)
- [tests/unit/translator-displaced-tool-results.test.ts](tests/unit/translator-displaced-tool-results.test.ts)
- [tests/unit/ui/discovery-degraded-notice.test.tsx](tests/unit/ui/discovery-degraded-notice.test.tsx)
- [tests/unit/ui/oauth-callback-postmessage-scope.test.tsx](tests/unit/ui/oauth-callback-postmessage-scope.test.tsx)
- [tests/unit/v1-models-discovery-conformance.test.ts](tests/unit/v1-models-discovery-conformance.test.ts)
- [tests/unit/v1beta-models-route.test.ts](tests/unit/v1beta-models-route.test.ts)
- [tests/unit/vision-bridge-internal-node-16801.test.ts](tests/unit/vision-bridge-internal-node-16801.test.ts)
- [tests/unit/zed-hosted-loopback-port-derivation.test.ts](tests/unit/zed-hosted-loopback-port-derivation.test.ts)

</details>



This page details OmniRoute's unified `/v1/models` catalog, which provides a comprehensive view of all available AI models. It covers live model discovery, the integration of synced and custom models, model specifications and capabilities, the model synchronization scheduler, and pricing and free-tier catalogs. The catalog serves as the single source of truth for model information, enabling intelligent routing and feature exposure across the application.

## Unified `/v1/models` Catalog

The `/v1/models` endpoint is the central API for clients to discover all models accessible through OmniRoute. This endpoint aggregates information from various sources, including static provider registries, live API discoveries, and user-defined custom models. The core logic for building this catalog resides in `src/app/api/v1/models/catalog.ts` [src/app/api/v1/models/catalog.ts:1-163]().

The catalog response includes detailed metadata for each model, such as:
*   `id`: Unique identifier for the model.
*   `name`: Human-readable name.
*   `provider`: The underlying provider offering the model.
*   `context_window`: Maximum token limit for input.
*   `max_output_tokens`: Maximum token limit for output.
*   `capabilities`: Flags indicating support for features like tool calling, reasoning, vision, audio, video, etc.
*   `pricing`: Cost information for input and output tokens.

### Catalog Construction Flow

The `getUnifiedModelsResponse` function in `src/app/api/v1/models/catalog.ts` orchestrates the catalog generation. It involves several steps to gather, enrich, and filter model data.

```mermaid
graph TD
    A["HTTP Request to /v1/models"] --> B["authz.getUnifiedModelsResponse"];
    B --> C["db.getSettings / getUserDatabaseSettings"];
    C --> D["cache.getCachedRawProviderConnections"];
    D --> E["registry.PROVIDER_MODELS"];
    E --> F["models.getSyncedAvailableModelsByConnection"];
    F --> G["models.getAllCustomModels"];
    G --> H["autoCatalogIds.getAdvertisedAutoIds"];
    H --> I["combos.getCombos"];
    I --> J["embeddingRegistry.getAllEmbeddingModels"];
    J --> K["catalog.mergeAndDeduplicateModels"];
    K --> L["modelSpecs.getModelSpec"];
    L --> M["modelCapabilities.resolveModelCapabilities"];
    M --> N["catalogPricing.createComboPricingTargetResolver"];
    N --> O["catalogResponse.finalizeCatalogResponse"];
    O --> P["Return Unified Model Catalog JSON"];

    subgraph Code Entity Space
        B -->|calls| C
        C -->|calls| D
        D -->|reads| E
        E -->|merges| F
        F -->|merges| G
        G -->|merges| H
        H -->|merges| I
        I -->|merges| J
        J -->|invokes| K
        K -->|invokes| L
        L -->|invokes| M
        M -->|invokes| N
        N -->|invokes| O
    end
```
**Diagram: Catalog Construction Data Flow (Natural Language to Code Entity Space)**
Sources: [src/app/api/v1/models/catalog.ts:1-163](), [src/shared/constants/models.ts:1-43](), [src/lib/db/models.ts:102-135](), [src/lib/db/combos.ts:1-50](), [src/lib/modelCapabilities.ts:1-204]()

### Authentication and Authorization

Access to the `/v1/models` endpoint can be protected. If `settings.requireAuthForModels` is enabled, requests must include a valid API key (via Bearer token or path-scoped routes such as `/vscode/<token>/models`). The catalog will then be filtered based on the `allowedModels` patterns configured for that API key [tests/unit/models-catalog-route.test.ts:100-175]().

Sources: [src/app/api/v1/models/catalog.ts:1-163](), [tests/unit/models-catalog-route.test.ts:1-176]()

## Model Discovery

OmniRoute supports several mechanisms for model discovery:

### Static Registry Models

Many providers have their models hardcoded in the `PROVIDER_MODELS` constant [src/shared/constants/models.ts:1-43](). These are defined within the `open-sse/config/providers/registry` directory. Each entry specifies model IDs, names, capabilities, and other provider-specific details.

### Live Discovery (Synced Models)

For providers that offer a dynamic `/v1/models` endpoint, OmniRoute can perform live discovery. This process fetches the latest model list directly from the provider and stores it in the local database as `SyncedAvailableModel` entries [src/lib/db/models.ts:15-18]().

The `src/app/api/providers/[id]/sync-models/route.ts` API route handles the synchronization process. When triggered, it:
1. Fetches existing synced models for the connection [src/app/api/providers/[id]/sync-models/route.ts:3-8]().
2. Makes an internal request to the provider's `/v1/models` endpoint or discovery handler [src/app/api/providers/[id]/sync-models/route.ts:20-30]().
3. Parses the response and detects capabilities such as vision input (`detectVisionInput`) and reasoning efforts [src/lib/providerModels/modelDiscovery.ts:69-88]().
4. Replaces the existing synced models for that connection in the database [src/app/api/providers/[id]/sync-models/route.ts:34]().
5. Summarizes changes (added, removed, updated models) [src/app/api/providers/[id]/sync-models/route.ts:138-182]().

```mermaid
graph TD
    A["POST /api/providers/{id}/sync-models"] --> B["sync-models/route.ts:getCachedProviderConnectionById"];
    B --> C["modelListingCapability.providerUsesCuratedModelsOnly"];
    C -- "No" --> D["modelSyncScheduler.fetchModelSyncInternal"];
    D --> E["modelDiscovery.detectVisionInput"];
    E --> F["models.replaceSyncedAvailableModelsForConnection"];
    F --> G["compliance.logAuditEvent"];
    G --> H["Return Sync Summary Response"];

    subgraph Code Entity Space
        A -->|invokes| B
        B -->|guards| C
        C -->|fetches| D
        D -->|parses| E
        E -->|persists| F
        F -->|audits| G
    end
```
**Diagram: Model Synchronization Engine & Database Pipeline**
Sources: [src/app/api/providers/[id]/sync-models/route.ts:1-200](), [src/lib/providerModels/modelDiscovery.ts:69-88](), [src/lib/db/models.ts:15-23]()

### Custom Models

Users can define custom models directly within OmniRoute using management endpoints (`POST /api/provider-models`). These models are stored in the database key-value store under namespace `customModels` and integrated into the unified catalog via `getAllCustomModels()` [src/lib/db/models.ts:123-135](). Custom models allow users to expose local models or models from unsupported providers through OmniRoute's API with per-model token limits, api formats, and supported endpoints [src/lib/db/models.ts:137-192]().

Sources: [src/lib/db/models.ts:102-192](), [src/app/api/provider-models/route.ts:1-168](), [src/app/api/v1/models/catalog.ts:1-163]()

## Model Specifications, Capabilities & Reasoning Overrides

Each model in the catalog is enriched with detailed specifications and capabilities.

### Model Specifications (`ModelSpec`)

The `src/shared/constants/modelSpecs.ts` file defines the `ModelSpec` interface and centralized specifications for AI models. This includes:
*   `maxOutputTokens`: Maximum tokens the model can generate.
*   `contextWindow`: Total context length.
*   `defaultThinkingBudget`, `thinkingBudgetCap`, `thinkingOverhead`: Parameters related to reasoning/thinking budgets.
*   `supportsThinking`, `supportsTools`, `supportsVision`, `supportsAudio`, `supportsVideo`: Boolean flags for core capabilities.
*   `adaptiveThinkingOnly`, `rejectsThinkingDisabled`, `rejectsForcedToolChoice`: Behavioral flags for specific model quirks (e.g., Claude Opus 4.7+, Fable 5.1).
*   `defaultReasoningEffort`: Default reasoning effort tier (`none` | `low` | `medium` | `high` | `auto`) [src/shared/constants/modelSpecs.ts:9-69]().

### Capability Resolution

Model capabilities are resolved from multiple sources with strict precedence (Static Registry, Synced Models, Custom Models, `ModelSpec` Overrides, and Database Overrides). The `resolveModelCapabilities` function in `src/lib/modelCapabilities.ts` aggregates information to determine effective runtime capabilities, validating unsupported patterns (such as tool-calling or reasoning exclusion for whisper, TTS, embeddings, and moderation surfaces) [src/lib/modelCapabilities.ts:1-204]().

Sources: [src/shared/constants/modelSpecs.ts:1-69](), [src/lib/modelCapabilities.ts:1-204]()

## Model Sync Scheduler

OmniRoute includes a scheduler to periodically synchronize models from providers that support live discovery. This ensures the catalog remains up-to-date with upstream changes. The logic is defined in `src/shared/services/modelSyncScheduler.ts`, which coordinates background sync jobs and internal loopback requests.

Sources: [src/shared/services/modelSyncScheduler.ts](), [src/app/api/providers/[id]/sync-models/route.ts:20-25]()

## Pricing, Free-Tier Catalogs & Cost Accounting

Pricing information is crucial for cost tracking and routing decisions. OmniRoute integrates pricing data from several sources:

### Default & Synced Pricing

A static default pricing table provides baseline pricing for common models. Synced pricing data is captured during live model discovery (`/v1/models`) and stored alongside model metadata. Additionally, OmniRoute integrates with external `models.dev` pricing and capability synchronization via `getModelsDevPricing()` [src/app/api/v1/models/catalog.ts:75-79]().

### Free-Tier Catalogs & Budgets

OmniRoute features a hand-curated free-tier catalog (`open-sse/config/freeModelCatalog.data.ts`) tracking recurring monthly or daily token grants across providers (e.g., Mistral, Nara, LLM7, Groq, Cloudflare AI) [open-sse/config/freeModelCatalog.data.ts:1-56](). Documentation and total budget computations are CI-gated to ensure alignment with live token limits [docs/reference/FREE_TIERS.md:1-46]().

Sources: [src/app/api/v1/models/catalog.ts:75-79](), [open-sse/config/freeModelCatalog.data.ts:1-56](), [docs/reference/FREE_TIERS.md:1-46]()

---

# Page: Multimodal, Compression & Guardrails

# Multimodal, Compression & Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19002-hf-audio-router-host.md](changelog.d/fixes/19002-hf-audio-router-host.md)
- [docs/security/GUARDRAILS.md](docs/security/GUARDRAILS.md)
- [open-sse/config/audioRegistry.ts](open-sse/config/audioRegistry.ts)
- [open-sse/config/imageRegistry.ts](open-sse/config/imageRegistry.ts)
- [open-sse/config/musicRegistry.ts](open-sse/config/musicRegistry.ts)
- [open-sse/config/providers/registry/agnes/index.ts](open-sse/config/providers/registry/agnes/index.ts)
- [open-sse/config/providers/registry/kie/imageModels.ts](open-sse/config/providers/registry/kie/imageModels.ts)
- [open-sse/config/registryUtils.ts](open-sse/config/registryUtils.ts)
- [open-sse/config/videoRegistry.ts](open-sse/config/videoRegistry.ts)
- [open-sse/handlers/audioSpeech.ts](open-sse/handlers/audioSpeech.ts)
- [open-sse/handlers/audioTranscription.ts](open-sse/handlers/audioTranscription.ts)
- [open-sse/handlers/imageGeneration.ts](open-sse/handlers/imageGeneration.ts)
- [open-sse/handlers/musicGeneration.ts](open-sse/handlers/musicGeneration.ts)
- [open-sse/handlers/openrouterTranscription.ts](open-sse/handlers/openrouterTranscription.ts)
- [open-sse/handlers/videoGeneration.ts](open-sse/handlers/videoGeneration.ts)
- [open-sse/handlers/videoGeneration/job.ts](open-sse/handlers/videoGeneration/job.ts)
- [open-sse/handlers/videoGeneration/pollRetry.ts](open-sse/handlers/videoGeneration/pollRetry.ts)
- [open-sse/utils/transcriptionRemoteAudio.ts](open-sse/utils/transcriptionRemoteAudio.ts)
- [scripts/perf/video-bridge-bench.ts](scripts/perf/video-bridge-bench.ts)
- [src/app/api/modality-bridge/video/extract/route.ts](src/app/api/modality-bridge/video/extract/route.ts)
- [src/lib/guardrails/modalityBridge/bridgeCache.ts](src/lib/guardrails/modalityBridge/bridgeCache.ts)
- [src/lib/guardrails/modalityBridge/bridgeStats.ts](src/lib/guardrails/modalityBridge/bridgeStats.ts)
- [src/lib/guardrails/videoAudioFusion.ts](src/lib/guardrails/videoAudioFusion.ts)
- [src/lib/guardrails/videoBridge.ts](src/lib/guardrails/videoBridge.ts)
- [src/lib/guardrails/videoBridgeBrokerClient.ts](src/lib/guardrails/videoBridgeBrokerClient.ts)
- [src/lib/guardrails/videoBridgeHelpers.ts](src/lib/guardrails/videoBridgeHelpers.ts)
- [src/lib/guardrails/videoBridgeResultCache.ts](src/lib/guardrails/videoBridgeResultCache.ts)
- [src/lib/guardrails/videoBridgeRuntime.ts](src/lib/guardrails/videoBridgeRuntime.ts)
- [src/shared/constants/modalityBridgeDefaults.ts](src/shared/constants/modalityBridgeDefaults.ts)
- [tests/fixtures/videoBridgeDedupFixtures.ts](tests/fixtures/videoBridgeDedupFixtures.ts)
- [tests/unit/agnes-intl-max-effort.test.ts](tests/unit/agnes-intl-max-effort.test.ts)
- [tests/unit/agnes-provider.test.ts](tests/unit/agnes-provider.test.ts)
- [tests/unit/audio-speech-handler.test.ts](tests/unit/audio-speech-handler.test.ts)
- [tests/unit/audio-transcription-handler.test.ts](tests/unit/audio-transcription-handler.test.ts)
- [tests/unit/audio-transcription-openrouter.test.ts](tests/unit/audio-transcription-openrouter.test.ts)
- [tests/unit/audio-transcription-opus-filename.test.ts](tests/unit/audio-transcription-opus-filename.test.ts)
- [tests/unit/audio-transcription-url.test.ts](tests/unit/audio-transcription-url.test.ts)
- [tests/unit/guardrails/videoAudioFusion.test.ts](tests/unit/guardrails/videoAudioFusion.test.ts)
- [tests/unit/guardrails/videoBridge.test.ts](tests/unit/guardrails/videoBridge.test.ts)
- [tests/unit/guardrails/videoBridgeDedup.test.ts](tests/unit/guardrails/videoBridgeDedup.test.ts)
- [tests/unit/guardrails/videoBridgeHelpers.test.ts](tests/unit/guardrails/videoBridgeHelpers.test.ts)
- [tests/unit/guardrails/videoBridgeResultCache.test.ts](tests/unit/guardrails/videoBridgeResultCache.test.ts)
- [tests/unit/guardrails/videoBridgeSampler.test.ts](tests/unit/guardrails/videoBridgeSampler.test.ts)
- [tests/unit/guardrails/videoBridgeTranscriptCacheIdentity.test.ts](tests/unit/guardrails/videoBridgeTranscriptCacheIdentity.test.ts)
- [tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts](tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts)
- [tests/unit/huggingface-audio-router-host.test.ts](tests/unit/huggingface-audio-router-host.test.ts)
- [tests/unit/kie-image-catalog-contract-14335.test.ts](tests/unit/kie-image-catalog-contract-14335.test.ts)
- [tests/unit/kie-market-upstream-id-11296-probe.test.ts](tests/unit/kie-market-upstream-id-11296-probe.test.ts)
- [tests/unit/kie-market-upstream-model-id-11225.test.ts](tests/unit/kie-market-upstream-model-id-11225.test.ts)
- [tests/unit/minimax-image-provider-2482.test.ts](tests/unit/minimax-image-provider-2482.test.ts)
- [tests/unit/minimax-media-servicekinds.test.ts](tests/unit/minimax-media-servicekinds.test.ts)
- [tests/unit/modality-bridge-cache.test.ts](tests/unit/modality-bridge-cache.test.ts)
- [tests/unit/registry-utils.test.ts](tests/unit/registry-utils.test.ts)
- [tests/unit/video-bridge-broker.test.ts](tests/unit/video-bridge-broker.test.ts)
- [tests/unit/video-bridge-settings.test.ts](tests/unit/video-bridge-settings.test.ts)
- [tests/unit/video-custom-provider-route.test.ts](tests/unit/video-custom-provider-route.test.ts)
- [tests/unit/video-job-poll-429-15536.test.ts](tests/unit/video-job-poll-429-15536.test.ts)

</details>



## Purpose and scope

This page outlines OmniRoute’s non-chat media endpoints, context compression, and modality bridges. It is a parent-page overview; implementation details are covered in [Media Generation & Embeddings](#4.1), [Context Compression](#4.2), and [Vision & Video Modality Bridges](#4.3).

Sources: [open-sse/handlers/imageGeneration.ts:3-17](), [open-sse/handlers/audioTranscription.ts:7-18](), [open-sse/handlers/videoGeneration.ts:1-8](), [docs/security/GUARDRAILS.md:14-27]()

## Media Generation & Embeddings

OmniRoute exposes handlers for image, audio, video, and music generation, plus audio transcription and speech synthesis. Provider registries map provider and model identifiers to modality-specific configurations; handlers dispatch requests according to those configurations. For example, image requests use `parseImageModel` and `getImageProvider`, while transcription uses the audio provider registry. [open-sse/handlers/imageGeneration.ts:15-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:7-25](), [open-sse/config/audioRegistry.ts:1-8]()

Embeddings, reranking, and web search are also in this child page’s scope. For the modality handlers, registries, and service details, see [Media Generation & Embeddings](#4.1).

Sources: [open-sse/handlers/imageGeneration.ts:3-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:7-25](), [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/audioSpeech.ts:4-21](), [open-sse/handlers/videoGeneration.ts:1-15](), [open-sse/handlers/musicGeneration.ts:1-19]()

### Modality handlers at a glance

| Natural-language task | Code entry point | Registry or dispatch |
|---|---|---|
| Generate images | `handleImageGeneration` in `open-sse/handlers/imageGeneration.ts` | `parseImageModel`, `getImageProvider` in `open-sse/config/imageRegistry.ts` |
| Transcribe audio | `open-sse/handlers/audioTranscription.ts` | `getTranscriptionProvider`, `parseTranscriptionModel` in `open-sse/config/audioRegistry.ts` |
| Synthesize speech | `open-sse/handlers/audioSpeech.ts` | `getSpeechProvider`, `parseSpeechModel` in `open-sse/config/audioRegistry.ts` |
| Generate video | `open-sse/handlers/videoGeneration.ts` | `getVideoProvider`, `parseVideoModel` in `open-sse/config/videoRegistry.ts` |
| Generate music | `handleMusicGeneration` in `open-sse/handlers/musicGeneration.ts` | `getMusicProvider`, `parseMusicModel` in `open-sse/config/musicRegistry.ts` |

Sources: [open-sse/handlers/imageGeneration.ts:15-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:21-25](), [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/audioSpeech.ts:21-25](), [open-sse/handlers/videoGeneration.ts:10-15](), [open-sse/config/videoRegistry.ts:1-6](), [open-sse/handlers/musicGeneration.ts:17-19]()

### Natural Language Space to Code Entity Space: Media

The diagram connects user-facing modality tasks to the code entities that route them. Registry and handler responsibilities vary by modality; the child page covers them in detail.

**Diagram: Media task routing to code entities**

```mermaid
flowchart LR
    Image["Generate images"] --> ImageHandler["imageGeneration.ts"]
    ImageHandler --> ImageParse["parseImageModel"]
    ImageParse --> ImageRegistry["imageRegistry.ts"]
    Audio["Transcribe audio"] --> TranscriptionHandler["audioTranscription.ts"]
    TranscriptionHandler --> AudioRegistry["audioRegistry.ts"]
    Video["Generate video"] --> VideoHandler["videoGeneration.ts"]
    VideoHandler --> VideoRegistry["videoRegistry.ts"]
    Music["Generate music"] --> MusicHandler["musicGeneration.ts"]
    MusicHandler --> MusicRegistry["musicRegistry.ts"]
```

Sources: [open-sse/handlers/imageGeneration.ts:15-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:21-25](), [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/videoGeneration.ts:10-15](), [open-sse/config/videoRegistry.ts:1-6](), [open-sse/handlers/musicGeneration.ts:17-19]()

For details, see [Media Generation & Embeddings](#4.1).

## Context Compression

Context compression is a separate concern from modality handling: it focuses on managing request context. The child page covers the compression engines, strategy selection, preservation rules, worker protocol, settings UI, and analytics. For details, see [Context Compression](#4.2).

Sources: [docs/security/GUARDRAILS.md:14-17]()

## Vision & Video Modality Bridges

Guardrails provide hooks at the boundary between OmniRoute and upstream providers to inspect, transform, annotate, or reject request and response payloads. The documented guardrail system is fail-open when a guardrail throws, except when the caller’s request has been aborted; blocking is an explicit decision. [docs/security/GUARDRAILS.md:14-27]()

The vision and video bridges address modality mismatches in chat requests. The vision bridge can reroute image-bearing requests or replace image parts with descriptions for a target that cannot handle vision. The video bridge processes video parts and can use vision and audio-related analysis paths. These bridges have distinct processing and guardrail behavior; see [Vision & Video Modality Bridges](#4.3) for details. [docs/security/GUARDRAILS.md:45-59](), [src/lib/guardrails/videoBridge.ts:12-35]()

Sources: [docs/security/GUARDRAILS.md:14-27](), [docs/security/GUARDRAILS.md:45-59](), [src/lib/guardrails/videoBridge.ts:12-35]()

### Natural Language Space to Code Entity Space: Modality bridges

This diagram maps bridge behavior to named guardrail and helper entities. The bridges use shared media-detection and model-capability concepts, while the video bridge has additional processing helpers. [docs/security/GUARDRAILS.md:54-75](), [src/lib/guardrails/videoBridge.ts:12-35](), [src/lib/guardrails/videoBridgeHelpers.ts:1-23]()

**Diagram: Bridge decisions and implementation entities**

```mermaid
flowchart LR
    ImageInput["Image-bearing request"] --> VisionBridge["vision-bridge"]
    VisionBridge --> VisionDecision["Vision capability and bridge mode"]
    VisionDecision --> VisionReroute["Reroute to vision-capable model"]
    VisionDecision --> VisionDescribe["Describe images and replace parts"]
    VideoInput["Video-bearing request"] --> VideoBridge["video-bridge"]
    VideoBridge --> VideoExtract["extractVideoParts"]
    VideoExtract --> VideoPipeline["processVideoPart"]
    VideoPipeline --> VideoHelpers["videoBridgeHelpers.ts"]
```

Sources: [docs/security/GUARDRAILS.md:54-75](), [src/lib/guardrails/videoBridge.ts:12-35](), [src/lib/guardrails/videoBridgeHelpers.ts:1-23]()

For details, see [Vision & Video Modality Bridges](#4.3).

### Bridge boundaries

The documented vision bridge extracts supported image shapes and applies its mode selection to decide whether to reroute or describe. The video bridge extracts supported video shapes from request content and delegates processing through its pipeline and helper modules. These transformations take place in the guardrail layer before an upstream call; the child page covers cache, statistics, redaction, and quota bounds. [docs/security/GUARDRAILS.md:62-95](), [src/lib/guardrails/videoBridgeHelpers.ts:123-145](), [src/lib/guardrails/videoBridge.ts:12-35]()

Sources: [docs/security/GUARDRAILS.md:62-95](), [src/lib/guardrails/videoBridgeHelpers.ts:123-145](), [src/lib/guardrails/videoBridge.ts:12-35]()

---

# Page: Media Generation & Embeddings

# Media Generation & Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19002-hf-audio-router-host.md](changelog.d/fixes/19002-hf-audio-router-host.md)
- [changelog.d/fixes/19134-codex-image-independent-quota.md](changelog.d/fixes/19134-codex-image-independent-quota.md)
- [changelog.d/fixes/19275-embeddings-custom-node-429-cooldown.md](changelog.d/fixes/19275-embeddings-custom-node-429-cooldown.md)
- [changelog.d/fixes/19331-speech-image-cost-accounting.md](changelog.d/fixes/19331-speech-image-cost-accounting.md)
- [docs/guides/COST_TRACKING.md](docs/guides/COST_TRACKING.md)
- [docs/reference/API_REFERENCE.md](docs/reference/API_REFERENCE.md)
- [open-sse/config/audioRegistry.ts](open-sse/config/audioRegistry.ts)
- [open-sse/config/embeddingRegistry.ts](open-sse/config/embeddingRegistry.ts)
- [open-sse/config/imageRegistry.ts](open-sse/config/imageRegistry.ts)
- [open-sse/config/moderationRegistry.ts](open-sse/config/moderationRegistry.ts)
- [open-sse/config/musicRegistry.ts](open-sse/config/musicRegistry.ts)
- [open-sse/config/providers/registry/agnes/index.ts](open-sse/config/providers/registry/agnes/index.ts)
- [open-sse/config/providers/registry/kie/imageModels.ts](open-sse/config/providers/registry/kie/imageModels.ts)
- [open-sse/config/registryUtils.ts](open-sse/config/registryUtils.ts)
- [open-sse/config/rerankRegistry.ts](open-sse/config/rerankRegistry.ts)
- [open-sse/config/searchRegistry.ts](open-sse/config/searchRegistry.ts)
- [open-sse/config/videoRegistry.ts](open-sse/config/videoRegistry.ts)
- [open-sse/executors/firecrawl-fetch.ts](open-sse/executors/firecrawl-fetch.ts)
- [open-sse/handlers/audioSpeech.ts](open-sse/handlers/audioSpeech.ts)
- [open-sse/handlers/audioTranscription.ts](open-sse/handlers/audioTranscription.ts)
- [open-sse/handlers/embeddings.ts](open-sse/handlers/embeddings.ts)
- [open-sse/handlers/imageGeneration.ts](open-sse/handlers/imageGeneration.ts)
- [open-sse/handlers/musicGeneration.ts](open-sse/handlers/musicGeneration.ts)
- [open-sse/handlers/openrouterTranscription.ts](open-sse/handlers/openrouterTranscription.ts)
- [open-sse/handlers/rerank.ts](open-sse/handlers/rerank.ts)
- [open-sse/handlers/search.ts](open-sse/handlers/search.ts)
- [open-sse/handlers/search/firecrawlSearch.ts](open-sse/handlers/search/firecrawlSearch.ts)
- [open-sse/handlers/search/providerOptionsPassthrough.ts](open-sse/handlers/search/providerOptionsPassthrough.ts)
- [open-sse/handlers/search/reportedCost.ts](open-sse/handlers/search/reportedCost.ts)
- [open-sse/handlers/search/searchProxy.ts](open-sse/handlers/search/searchProxy.ts)
- [open-sse/handlers/videoGeneration.ts](open-sse/handlers/videoGeneration.ts)
- [open-sse/handlers/videoGeneration/job.ts](open-sse/handlers/videoGeneration/job.ts)
- [open-sse/handlers/videoGeneration/pollRetry.ts](open-sse/handlers/videoGeneration/pollRetry.ts)
- [open-sse/services/codexAccount/index.ts](open-sse/services/codexAccount/index.ts)
- [open-sse/services/codexAccount/write.ts](open-sse/services/codexAccount/write.ts)
- [open-sse/services/imageCombo.ts](open-sse/services/imageCombo.ts)
- [open-sse/services/speechCombo.ts](open-sse/services/speechCombo.ts)
- [open-sse/services/usage/firecrawl.ts](open-sse/services/usage/firecrawl.ts)
- [open-sse/services/videoCombo.ts](open-sse/services/videoCombo.ts)
- [open-sse/utils/speechUsage.ts](open-sse/utils/speechUsage.ts)
- [open-sse/utils/transcriptionRemoteAudio.ts](open-sse/utils/transcriptionRemoteAudio.ts)
- [src/app/api/search/providers/route.ts](src/app/api/search/providers/route.ts)
- [src/app/api/v1/_shared/mediaGenerationRoute.ts](src/app/api/v1/_shared/mediaGenerationRoute.ts)
- [src/app/api/v1/_shared/videoModelResolution.ts](src/app/api/v1/_shared/videoModelResolution.ts)
- [src/app/api/v1/audio/speech/route.ts](src/app/api/v1/audio/speech/route.ts)
- [src/app/api/v1/audio/transcriptions/route.ts](src/app/api/v1/audio/transcriptions/route.ts)
- [src/app/api/v1/audio/translations/route.ts](src/app/api/v1/audio/translations/route.ts)
- [src/app/api/v1/embeddings/route.ts](src/app/api/v1/embeddings/route.ts)
- [src/app/api/v1/images/edits/route.ts](src/app/api/v1/images/edits/route.ts)
- [src/app/api/v1/images/generations/route.ts](src/app/api/v1/images/generations/route.ts)
- [src/app/api/v1/moderations/route.ts](src/app/api/v1/moderations/route.ts)
- [src/app/api/v1/music/generations/route.ts](src/app/api/v1/music/generations/route.ts)
- [src/app/api/v1/providers/[provider]/embeddings/route.ts](src/app/api/v1/providers/[provider]/embeddings/route.ts)
- [src/app/api/v1/providers/[provider]/images/generations/route.ts](src/app/api/v1/providers/[provider]/images/generations/route.ts)
- [src/app/api/v1/rerank/route.ts](src/app/api/v1/rerank/route.ts)
- [src/app/api/v1/search/route.ts](src/app/api/v1/search/route.ts)
- [src/app/api/v1/videos/generations/route.ts](src/app/api/v1/videos/generations/route.ts)
- [src/lib/db/providers/codexAccountState.ts](src/lib/db/providers/codexAccountState.ts)
- [src/lib/embeddings/service.ts](src/lib/embeddings/service.ts)
- [src/lib/search/executeWebSearch.ts](src/lib/search/executeWebSearch.ts)
- [src/lib/usage/imageRequestAccounting.ts](src/lib/usage/imageRequestAccounting.ts)
- [src/lib/usage/internalUsageCommand.ts](src/lib/usage/internalUsageCommand.ts)
- [src/lib/usage/mediaRequestAccounting.ts](src/lib/usage/mediaRequestAccounting.ts)
- [src/shared/constants/providers/apikey/specialty-media.ts](src/shared/constants/providers/apikey/specialty-media.ts)
- [src/shared/constants/providers/search.ts](src/shared/constants/providers/search.ts)
- [src/shared/validation/schemas/apiV1.ts](src/shared/validation/schemas/apiV1.ts)
- [src/sse/services/credentialSelectionOptions.ts](src/sse/services/credentialSelectionOptions.ts)
- [src/sse/services/imageCredentialRetry.ts](src/sse/services/imageCredentialRetry.ts)
- [src/sse/services/imageQuotaSelectionPolicy.ts](src/sse/services/imageQuotaSelectionPolicy.ts)
- [src/sse/services/quotaPreflightUnavailable.ts](src/sse/services/quotaPreflightUnavailable.ts)
- [tests/integration/search-providers-catalog.test.ts](tests/integration/search-providers-catalog.test.ts)
- [tests/unit/agnes-intl-max-effort.test.ts](tests/unit/agnes-intl-max-effort.test.ts)
- [tests/unit/agnes-provider.test.ts](tests/unit/agnes-provider.test.ts)
- [tests/unit/anysearch-search-provider.test.ts](tests/unit/anysearch-search-provider.test.ts)
- [tests/unit/audio-speech-handler.test.ts](tests/unit/audio-speech-handler.test.ts)
- [tests/unit/audio-transcription-handler.test.ts](tests/unit/audio-transcription-handler.test.ts)
- [tests/unit/audio-transcription-openrouter.test.ts](tests/unit/audio-transcription-openrouter.test.ts)
- [tests/unit/audio-transcription-opus-filename.test.ts](tests/unit/audio-transcription-opus-filename.test.ts)
- [tests/unit/audio-transcription-url.test.ts](tests/unit/audio-transcription-url.test.ts)
- [tests/unit/audio-translations-combo-resolution.test.ts](tests/unit/audio-translations-combo-resolution.test.ts)
- [tests/unit/bedrock-embeddings-handler.test.ts](tests/unit/bedrock-embeddings-handler.test.ts)
- [tests/unit/combo/image-combo.test.ts](tests/unit/combo/image-combo.test.ts)
- [tests/unit/combo/speech-combo.test.ts](tests/unit/combo/speech-combo.test.ts)
- [tests/unit/combo/video-combo.test.ts](tests/unit/combo/video-combo.test.ts)
- [tests/unit/embedding-clova-v2.test.ts](tests/unit/embedding-clova-v2.test.ts)
- [tests/unit/embedding-rerank-provider-registry.test.ts](tests/unit/embedding-rerank-provider-registry.test.ts)
- [tests/unit/embeddings-custom-node-429-cooldown.test.ts](tests/unit/embeddings-custom-node-429-cooldown.test.ts)
- [tests/unit/firecrawl-quota-fetcher.test.ts](tests/unit/firecrawl-quota-fetcher.test.ts)
- [tests/unit/firecrawl-search-ssrf-guard.test.ts](tests/unit/firecrawl-search-ssrf-guard.test.ts)
- [tests/unit/huggingface-audio-router-host.test.ts](tests/unit/huggingface-audio-router-host.test.ts)
- [tests/unit/kie-image-catalog-contract-14335.test.ts](tests/unit/kie-image-catalog-contract-14335.test.ts)
- [tests/unit/kie-market-upstream-id-11296-probe.test.ts](tests/unit/kie-market-upstream-id-11296-probe.test.ts)
- [tests/unit/kie-market-upstream-model-id-11225.test.ts](tests/unit/kie-market-upstream-model-id-11225.test.ts)
- [tests/unit/local-rerank-logging.test.ts](tests/unit/local-rerank-logging.test.ts)
- [tests/unit/minimax-image-provider-2482.test.ts](tests/unit/minimax-image-provider-2482.test.ts)
- [tests/unit/minimax-media-servicekinds.test.ts](tests/unit/minimax-media-servicekinds.test.ts)
- [tests/unit/parallel-web-provider.test.ts](tests/unit/parallel-web-provider.test.ts)
- [tests/unit/registry-utils.test.ts](tests/unit/registry-utils.test.ts)
- [tests/unit/rerank-null-document.test.ts](tests/unit/rerank-null-document.test.ts)
- [tests/unit/rerank-object-documents-response-path.test.ts](tests/unit/rerank-object-documents-response-path.test.ts)
- [tests/unit/rerank-providers-5332.test.ts](tests/unit/rerank-providers-5332.test.ts)
- [tests/unit/rerank-voyage-7809.test.ts](tests/unit/rerank-voyage-7809.test.ts)
- [tests/unit/search-exa-cost.test.ts](tests/unit/search-exa-cost.test.ts)
- [tests/unit/search-exa-lite.test.ts](tests/unit/search-exa-lite.test.ts)
- [tests/unit/search-exa-tavily-provider-options.test.ts](tests/unit/search-exa-tavily-provider-options.test.ts)
- [tests/unit/search-firecrawl-cost.test.ts](tests/unit/search-firecrawl-cost.test.ts)
- [tests/unit/search-handler-extended.test.ts](tests/unit/search-handler-extended.test.ts)
- [tests/unit/search-proxy-upstream-status.test.ts](tests/unit/search-proxy-upstream-status.test.ts)
- [tests/unit/search-quota-breaker.test.ts](tests/unit/search-quota-breaker.test.ts)
- [tests/unit/search-registry.test.ts](tests/unit/search-registry.test.ts)
- [tests/unit/search-route.test.ts](tests/unit/search-route.test.ts)
- [tests/unit/search-success-clears-connection-error.test.ts](tests/unit/search-success-clears-connection-error.test.ts)
- [tests/unit/search-tavily-cost.test.ts](tests/unit/search-tavily-cost.test.ts)
- [tests/unit/sse-auth-codex-account-pool.test.ts](tests/unit/sse-auth-codex-account-pool.test.ts)
- [tests/unit/usage-command-json-format.test.ts](tests/unit/usage-command-json-format.test.ts)
- [tests/unit/video-combo-route.test.ts](tests/unit/video-combo-route.test.ts)
- [tests/unit/video-custom-provider-route.test.ts](tests/unit/video-custom-provider-route.test.ts)
- [tests/unit/video-job-poll-429-15536.test.ts](tests/unit/video-job-poll-429-15536.test.ts)

</details>



## Purpose and scope

This page describes the code paths and registries for image, video, and audio generation; transcription; embeddings; reranking; and web search. The available source excerpts show the image-generation API route and registry, the audio transcription registry and handler, the speech and video handler entry points, and the embedding registry and service. Where implementation details for other modalities are not present in the supplied excerpts, this page identifies the relevant files without inferring their internal behavior.

Sources: [src/app/api/v1/images/generations/route.ts:73-173](), [open-sse/config/imageRegistry.ts:1-32](), [open-sse/config/audioRegistry.ts:1-17](), [open-sse/handlers/audioTranscription.ts:1-45](), [open-sse/handlers/audioSpeech.ts:1-45](), [open-sse/config/videoRegistry.ts:1-45](), [open-sse/handlers/videoGeneration.ts:1-66](), [open-sse/config/embeddingRegistry.ts:1-23](), [src/lib/embeddings/service.ts:1-43]()

## Image Generation

OmniRoute exposes `POST /v1/images/generations` through a Next.js route and delegates generation to `handleImageGeneration` in `open-sse`. The route also exposes `GET` for listing image models. The implementation validates the request, authenticates the client, applies API-key policy and connection scoping, then resolves and dispatches the requested model. [src/app/api/v1/images/generations/route.ts:87-173]()

### Request Flow

The route parses JSON and validates it with `v1ImageGenerationSchema`. It authenticates before applying API-key policy, checks the raw requested model for a retired ChatGPT Web model before remapping, then resolves the caller’s connection scope. [src/app/api/v1/images/generations/route.ts:133-173]()

`parseImageModel` rejects unsafe model-ID syntax, resolves direct aliases, handles provider prefixes and provider aliases, and can search providers for an unprefixed model. That unprefixed lookup excludes cookie-auth providers. `getImageProvider` resolves provider IDs and configured aliases from the visible provider set. [open-sse/config/imageRegistry.ts:99-157]()

The route imports `handleImageGeneration` as its handler implementation. The handler module imports provider-specific adapters, image fan-out utilities, Pollinations anonymous-auth helpers, and image-fetch utilities. The supplied handler excerpt confirms those integrations are declared but does not show the dispatch body, so individual dispatch conditions are not described here. [src/app/api/v1/images/generations/route.ts:1-3](), [open-sse/handlers/imageGeneration.ts:15-90]()

The route also imports image-request accounting, credential fallback, quota-preflight selection, and optional playground image streaming. These dependencies establish that the route has accounting and credential-selection integrations; the supplied excerpt does not show their call sites. [src/app/api/v1/images/generations/route.ts:55-71]()

### Image Registry

`open-sse/config/imageRegistry.ts` re-exports registry types and data, including `IMAGE_PROVIDERS`. Its `visibleImageProviders` function adds subscription image providers only when `isGrokSubscriptionImagesEnabled` resolves true. If feature-flag resolution throws, the flag helper logs the failure and falls back to accepted truthy environment values. [open-sse/config/imageRegistry.ts:8-50]()

| Registry element | Role |
| --- | --- |
| `IMAGE_PROVIDERS` | Base image provider configurations, imported from `imageRegistryData.ts`. [open-sse/config/imageRegistry.ts:11-32]() |
| `XAI_SUBSCRIPTION_IMAGE_PROVIDERS` | Additional providers merged into the visible registry when the Grok subscription image flag is enabled. [open-sse/config/imageRegistry.ts:16-20](), [open-sse/config/imageRegistry.ts:47-50]() |
| `getImageProvider(providerId)` | Looks up a visible provider by ID or configured alias. [open-sse/config/imageRegistry.ts:96-107]() |
| `parseImageModel(modelStr)` | Resolves aliases, provider-prefixed names, provider aliases, and eligible bare model IDs. [open-sse/config/imageRegistry.ts:109-158]() |
| `imageProviderCatalogEntries` | Converts configured models into catalog entries with IDs, names, supported sizes, input modalities, and media capabilities. [open-sse/config/imageRegistry.ts:160-175]() |

Aliases are resolved with provider-awareness: a bare alias applied to an explicitly prefixed model is accepted only when it resolves to that same provider. This prevents a bare alias from redirecting an explicit provider-prefixed request to a different provider. [open-sse/config/imageRegistry.ts:52-66]()

#### Image Generation Request Flow

**Diagram: From image-generation request to registry and handler entities**

```mermaid
flowchart TD
    A["POST /v1/images/generations"] --> B["postHandler"]
    B --> C["validateBody(v1ImageGenerationSchema)"]
    C --> D["enforceClientApiRouteAuth"]
    D --> E["enforceApiKeyPolicy"]
    E --> F["resolveKeyConnectionScope"]
    F --> G["parseImageModel"]
    G --> H["getImageProvider"]
    H --> I["handleImageGeneration"]
    I --> J["Provider-specific image handler"]
    J --> K["Upstream image provider"]
```

Sources: [src/app/api/v1/images/generations/route.ts:133-173](), [open-sse/config/imageRegistry.ts:99-157](), [open-sse/handlers/imageGeneration.ts:15-18](), [open-sse/handlers/imageGeneration.ts:51-90]()

### Image Edits

`POST /v1/images/edits` is implemented separately from generation. Its route imports shared image-generation handlers and provider-specific edit handlers, including OpenAI, OpenRouter, Codex, Adobe Firefly, Syntx, and Fal. The route documentation states that input can be multipart form data or JSON containing data-URL images, and that model identifiers can be built-in IDs, provider/model strings, custom-provider prefixes, combos, or aliases. [src/app/api/v1/images/edits/route.ts:1-15](), [src/app/api/v1/images/edits/route.ts:67-81]()

Sources: [src/app/api/v1/images/edits/route.ts:1-15](), [src/app/api/v1/images/edits/route.ts:67-81]()

## Video Generation

`open-sse/handlers/videoGeneration.ts` is the video-generation handler module for `POST /v1/videos/generations`. Its documented response is OpenAI-like, with a creation timestamp and a data array containing video URLs and formats. The handler imports provider adapters, job-generation helpers, polling and abort utilities, ComfyUI workflow utilities, and Fal video generation. [open-sse/handlers/videoGeneration.ts:1-66]()

### Request Flow

The video registry defines `VIDEO_PROVIDERS`, including provider ID, base URL, authentication settings, format, and model list. Provider entries may also specify a status URL, file-retrieval URL, model-level job preset, or an unsupported reason. [open-sse/config/videoRegistry.ts:16-45]()

`resolveVideoBaseUrl` prefers `providerSpecificData.baseUrl`, then top-level credential `baseUrl`, and otherwise uses the supplied fallback unless `failClosed` is set. It removes trailing slashes and normalizes the result to the `/videos/generations` endpoint. [open-sse/handlers/videoGeneration.ts:67-97]()

For custom models, `getCustomModelVideoPreset` reads `generationConfig.preset` from the custom-model registry and returns `null` if no matching preset is available or the registry lookup fails. The job helper imports include `getVideoJobPreset` and `handleVideoJobGeneration`; the excerpt also defines `recordVideoJobCall`, which writes call-log and usage records for a finished job-preset generation. [open-sse/handlers/videoGeneration.ts:99-130](), [open-sse/handlers/videoGeneration.ts:147-177]()

The supplied excerpts do not include the video route body or the full video-handler dispatch logic. Therefore, they do not establish the exact route validation, authentication, or per-provider dispatch sequence.

### Video Registry

`VIDEO_PROVIDERS` contains entries for hosted and other video providers. The visible examples include Agnes, Qwen Cloud Token Plan, Bailian Coding Plan, Vertex, Fal, Google Flow, and KIE. Some models specify `jobPreset`; provider entries can be marked `unsupported` with an `unsupportedReason`. [open-sse/config/videoRegistry.ts:45-177]()

| Registry field | Meaning |
| --- | --- |
| `baseUrl` | Provider endpoint configured in the registry. [open-sse/config/videoRegistry.ts:26-35]() |
| `statusUrl` | Optional provider task-status endpoint. [open-sse/config/videoRegistry.ts:26-32]() |
| `filesUrl` | Optional file-retrieval endpoint. [open-sse/config/videoRegistry.ts:30-32]() |
| `format` | Provider-specific format identifier. [open-sse/config/videoRegistry.ts:33-36]() |
| `jobPreset` | Optional model-level override for the provider job preset. [open-sse/config/videoRegistry.ts:16-24]() |
| `unsupported` and `unsupportedReason` | Allow a provider to remain registered for diagnostics without advertising it as a working model. [open-sse/config/videoRegistry.ts:37-43]() |

#### Video Generation Request Flow

**Diagram: Video handler, registry, job helpers, and usage recording**

```mermaid
flowchart TD
    A["POST /v1/videos/generations"] --> B["videoGeneration handler"]
    B --> C["getVideoProvider / parseVideoModel"]
    C --> D["VIDEO_PROVIDERS"]
    B --> E["Provider-specific video handler"]
    E --> F["handleVideoJobGeneration"]
    F --> G["Upstream video job"]
    G --> H["Poll or retrieve result"]
    H --> I["recordVideoJobCall"]
    I --> J["saveCallLog"]
    I --> K["saveRequestUsage"]
```

Sources: [open-sse/config/videoRegistry.ts:1-45](), [open-sse/handlers/videoGeneration.ts:1-66](), [open-sse/handlers/videoGeneration.ts:147-177]()

## Audio Transcription & Translation

The audio registry documents provider configuration for transcription, translation, and speech endpoints. The supplied excerpts show the transcription registry and transcription handler; the translation route and implementation are identified in the supplied file list, but their contents are not included, so their internal behavior is not detailed here. [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/audioTranscription.ts:6-19]()

### Audio Transcription

`open-sse/handlers/audioTranscription.ts` handles `POST /v1/audio/transcriptions` in Whisper API format and proxies multipart form data to upstream providers. Its documented provider patterns include standard multipart proxying, Deepgram raw-binary requests, asynchronous AssemblyAI and Gladia workflows, Nvidia NIM response transformation, and Hugging Face raw-binary requests. [open-sse/handlers/audioTranscription.ts:6-19]()

The handler imports `getTranscriptionProvider` and `parseTranscriptionModel` from `audioRegistry.ts`, shared authentication-header construction, remote-audio input helpers, and specialized handlers or executors for OpenRouter, Grok, Syntx, KIE, Vertex, and Gemini Live. [open-sse/handlers/audioTranscription.ts:21-45]()

`resolveAudioContentType` preserves an existing `audio/*` MIME type, derives an audio MIME type from a supported filename extension when needed, and otherwise falls back to `application/octet-stream`. This accommodates inputs whose browser MIME type is empty or identifies a video container. [open-sse/handlers/audioTranscription.ts:76-113]()

`readDiarizationFlag` recognizes several client spellings for diarization. `readDeepgramOptions` combines those flags with `diarize_model` and `response_format`; diarization or `verbose_json` enables the verbose response mode. [open-sse/handlers/audioTranscription.ts:120-150]()

The registry describes provider configuration through fields such as `baseUrl`, `authType`, `authHeader`, `format`, supported formats, asynchronous behavior, model scoping, and model lists. For example, the shown entries include Grok CLI, Vertex, OpenAI, Mistral, OpenRouter, Cohere, Groq, Deepgram, Pollinations, deAPI, Together, and AssemblyAI. [open-sse/config/audioRegistry.ts:19-53](), [open-sse/config/audioRegistry.ts:55-197]()

### Audio Translation

The supplied file list identifies `src/app/api/v1/audio/translations/route.ts` as the translation API route. The provided excerpts do not include that route’s contents or a translation handler, so its validation, dispatch, and response behavior cannot be established from the available source material.

### Audio Registry

`AUDIO_TRANSCRIPTION_PROVIDERS` is shown as the transcription-provider map. The registry’s introductory comments also identify transcription, translation, and speech as its supported audio endpoint families. [open-sse/config/audioRegistry.ts:1-8](), [open-sse/config/audioRegistry.ts:55-63]()

The `AudioProvider` interface includes an optional `credentialProviderId` for dynamic provider nodes whose public prefix differs from the connection-storage ID. It also includes optional format and model metadata, an `async` flag, `defaultVoice`, and a `modelScoped` flag for adapters that support only specific models. [open-sse/config/audioRegistry.ts:19-53]()

Sources: [open-sse/config/audioRegistry.ts:1-8](), [open-sse/config/audioRegistry.ts:19-53](), [open-sse/config/audioRegistry.ts:55-197](), [open-sse/handlers/audioTranscription.ts:6-45](), [open-sse/handlers/audioTranscription.ts:76-150]()

## Audio Speech (TTS)

`open-sse/handlers/audioSpeech.ts` handles `POST /v1/audio/speech` in an OpenAI TTS-compatible request format and returns audio bytes. The module imports registry lookup and parsing helpers, authentication-header construction, provider-specific TTS executors and handlers, and shared audio response helpers. [open-sse/handlers/audioSpeech.ts:4-45]()

The handler’s documented provider formats include OpenAI-compatible JSON-to-audio proxying, base64 audio responses, binary audio responses, local no-auth TTS services, and provider-specific request bodies. The shown imports include Gemini TTS, AWS Polly, Google TTS, Fish Audio, Dashscope, Grok, Syntx, and Renderhour integrations. [open-sse/handlers/audioSpeech.ts:10-39]()

For KIE task results, `findAudioUrlDeep` searches nested objects and arrays for likely audio URL fields. `kieAudioResponse` downloads the resulting media using the audio-specific upstream media limit and returns a response with an audio content type; download failures become a 502 error response. [open-sse/handlers/audioSpeech.ts:67-109](), [open-sse/handlers/audioSpeech.ts:137-149]()

Sources: [open-sse/handlers/audioSpeech.ts:4-45](), [open-sse/handlers/audioSpeech.ts:67-109](), [open-sse/handlers/audioSpeech.ts:137-149]()

## Music Generation

The supplied file list identifies `src/app/api/v1/music/generations/route.ts`, `open-sse/handlers/musicGeneration.ts`, and `open-sse/config/musicRegistry.ts` as the music-generation route, handler, and registry. Their contents are not included in the source excerpts, so the request schema, provider set, dispatch behavior, and response shape cannot be verified here.

Sources: [src/app/api/v1/music/generations/route.ts:1-1](), [open-sse/handlers/musicGeneration.ts:1-1](), [open-sse/config/musicRegistry.ts:1-1]()

## Embeddings

The embedding registry defines OpenAI-compatible provider configuration for `/v1/embeddings`, while also representing providers that require structured serialization, single-text calls, or provider-native invocation. [open-sse/config/embeddingRegistry.ts:3-22]()

### Request Flow

`src/lib/embeddings/service.ts` imports `handleEmbedding`, the embedding registry’s parsing and lookup helpers, provider credential and connection-scope services, combo services, and response-billing utilities. The main service entry shown is `createEmbeddingResponse`. [src/lib/embeddings/service.ts:1-43](), [src/lib/embeddings/service.ts:105-108]()

For an unprefixed model or a `combo/` model, `createEmbeddingResponse` attempts to resolve a combo. When a combo is found, it checks the target models for incompatible vector dimensions using `findEmbeddingComboDimensionConflict`. If the client or combo pins `dimensions`, that effective dimension is passed to the guard. The service returns a bad-request response when the guard reports a conflict. [src/lib/embeddings/service.ts:109-151]()

The service also defines `localConnectionsServingModel`, which filters active local-provider connections by configured default model when connections declare one. Its comment explains that local servers may ignore the request’s model, so connections serving different configured defaults are not interchangeable. [src/lib/embeddings/service.ts:45-66]()

### Embedding Registry

The registry’s `EmbeddingModel` can specify vector dimensions, supported modalities, and model-level default parameters. `EmbeddingProvider` can declare a structured-input protocol, passthrough modalities, a single-text protocol, a native invoke protocol, a credential token field, identity headers, or an array-input requirement. [open-sse/config/embeddingRegistry.ts:24-78]()

| Type or field | Purpose |
| --- | --- |
| `EmbeddingModality` | Enumerates `text`, `image`, `audio`, `video`, and `document` modalities. [open-sse/config/embeddingRegistry.ts:13-15]() |
| `StructuredEmbeddingProtocol` | Names structured protocols `jina-v1`, `gemini-embed-content`, and `llama-cpp-mtmd`. [open-sse/config/embeddingRegistry.ts:13-15]() |
| `SingleTextEmbeddingProtocol` | Identifies the `clova-v2` protocol for one-text-per-request behavior. [open-sse/config/embeddingRegistry.ts:14-15](), [open-sse/config/embeddingRegistry.ts:54-59]() |
| `NativeInvokeEmbeddingProtocol` | Identifies `bedrock-invoke`, for model-specific native invocation rather than an OpenAI-compatible endpoint. [open-sse/config/embeddingRegistry.ts:16-22]() |
| `buildDynamicEmbeddingProvider(node)` | Validates a local provider node’s prefix and base URL, then creates a no-auth provider whose endpoint ends in `/embeddings`. [open-sse/config/embeddingRegistry.ts:88-107]() |
| `defaultParams` | Supplies model-level defaults when a request does not already provide them. [open-sse/config/embeddingRegistry.ts:24-37]() |

The shown Bedrock registry entry uses a URL template containing `{region}` and `{model}` and declares text and multimodal models with dimensions and modality metadata. The registry comments note that model availability depends on region. [open-sse/config/embeddingRegistry.ts:109-173]()

**Diagram: Embedding service concepts mapped to code entities**

```mermaid
flowchart LR
    A["Embedding request"] --> B["createEmbeddingResponse"]
    B --> C["parseEmbeddingModel"]
    C --> D["getEmbeddingProvider"]
    B --> E["findEmbeddingComboDimensionConflict"]
    B --> F["handleEmbedding"]
    F --> G["EmbeddingProvider"]
    G --> H["structuredInputProtocol"]
    G --> I["singleTextProtocol"]
    G --> J["nativeInvokeProtocol"]
    F --> K["OpenAI-compatible or native upstream"]
```

Sources: [src/lib/embeddings/service.ts:1-10](), [src/lib/embeddings/service.ts:105-151](), [open-sse/config/embeddingRegistry.ts:13-22](), [open-sse/config/embeddingRegistry.ts:39-78]()

**Diagram: Embedding registry provider shape and local-provider construction**

```mermaid
flowchart TD
    A["EmbeddingProviderNodeRow"] --> B["buildDynamicEmbeddingProvider"]
    B --> C["prefix validation"]
    C --> D["baseUrl normalization"]
    D --> E["EmbeddingProvider"]
    E --> F["baseUrl plus /embeddings"]
    E --> G["authType none"]
    E --> H["authHeader none"]
    I["EMBEDDING_PROVIDERS"] --> J["bedrock"]
    J --> K["nativeInvokeProtocol bedrock-invoke"]
    J --> L["region and model URL template"]
```

Sources: [open-sse/config/embeddingRegistry.ts:80-107](), [open-sse/config/embeddingRegistry.ts:109-132]()

Sources: [open-sse/config/embeddingRegistry.ts:3-22](), [open-sse/config/embeddingRegistry.ts:24-78](), [open-sse/config/embeddingRegistry.ts:80-107](), [open-sse/config/embeddingRegistry.ts:109-173](), [src/lib/embeddings/service.ts:1-43](), [src/lib/embeddings/service.ts:45-66](), [src/lib/embeddings/service.ts:105-151]()

## Rerank Services

The supplied file list identifies `src/app/api/v1/rerank/route.ts`, `open-sse/handlers/rerank.ts`, and `open-sse/config/rerankRegistry.ts` as the rerank route, handler, and registry. Their contents are not included in the source excerpts, so provider lookup, request validation, upstream normalization, and authentication behavior cannot be verified here.

Sources: [src/app/api/v1/rerank/route.ts:1-1](), [open-sse/handlers/rerank.ts:1-1](), [open-sse/config/rerankRegistry.ts:1-1]()

## Web Search

The supplied file list identifies `src/app/api/v1/search/route.ts`, `open-sse/handlers/search.ts`, `open-sse/config/searchRegistry.ts`, and `src/lib/search/executeWebSearch.ts` as the search route, handler, registry, and execution module. Their contents are not included in the source excerpts, so the supported providers, request/response shape, and search execution flow cannot be described reliably from the available material.

Sources: [src/app/api/v1/search/route.ts:1-1](), [open-sse/handlers/search.ts:1-1](), [open-sse/config/searchRegistry.ts:1-1](), [src/lib/search/executeWebSearch.ts:1-1]()

---

# Page: Context Compression

# Context Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/commands/memory.mjs](bin/cli/commands/memory.mjs)
- [changelog.d/fixes/18870-compression-protocol-instruction.md](changelog.d/fixes/18870-compression-protocol-instruction.md)
- [config/quality/test-masking-allowlist.json](config/quality/test-masking-allowlist.json)
- [open-sse/mcp-server/descriptionCompressor.ts](open-sse/mcp-server/descriptionCompressor.ts)
- [open-sse/mcp-server/scopeEnforcement.ts](open-sse/mcp-server/scopeEnforcement.ts)
- [open-sse/mcp-server/tools/compressionTools.ts](open-sse/mcp-server/tools/compressionTools.ts)
- [open-sse/mcp-server/tools/gamificationTools.ts](open-sse/mcp-server/tools/gamificationTools.ts)
- [open-sse/mcp-server/tools/memoryTools.ts](open-sse/mcp-server/tools/memoryTools.ts)
- [open-sse/mcp-server/tools/pluginTools.ts](open-sse/mcp-server/tools/pluginTools.ts)
- [open-sse/mcp-server/tools/skillTools.ts](open-sse/mcp-server/tools/skillTools.ts)
- [open-sse/services/compression/caveman.ts](open-sse/services/compression/caveman.ts)
- [open-sse/services/compression/cavemanRules.ts](open-sse/services/compression/cavemanRules.ts)
- [open-sse/services/compression/engines/ccr/index.ts](open-sse/services/compression/engines/ccr/index.ts)
- [open-sse/services/compression/engines/ccr/protocolInstruction.ts](open-sse/services/compression/engines/ccr/protocolInstruction.ts)
- [open-sse/services/compression/engines/codexResponses/index.ts](open-sse/services/compression/engines/codexResponses/index.ts)
- [open-sse/services/compression/engines/mcpAccessibility/index.ts](open-sse/services/compression/engines/mcpAccessibility/index.ts)
- [open-sse/services/compression/hardBudget.ts](open-sse/services/compression/hardBudget.ts)
- [open-sse/services/compression/index.ts](open-sse/services/compression/index.ts)
- [open-sse/services/compression/liveZone.ts](open-sse/services/compression/liveZone.ts)
- [open-sse/services/compression/preservation.ts](open-sse/services/compression/preservation.ts)
- [open-sse/services/compression/stats.ts](open-sse/services/compression/stats.ts)
- [open-sse/services/compression/strategySelector.ts](open-sse/services/compression/strategySelector.ts)
- [open-sse/services/compression/types.ts](open-sse/services/compression/types.ts)
- [open-sse/services/compression/ultra.ts](open-sse/services/compression/ultra.ts)
- [open-sse/services/compression/ultraHeuristic.ts](open-sse/services/compression/ultraHeuristic.ts)
- [open-sse/services/compression/validation.ts](open-sse/services/compression/validation.ts)
- [scripts/check/compression-budget-baseline.json](scripts/check/compression-budget-baseline.json)
- [src/app/(dashboard)/dashboard/memory/components/tabs/EngineTab.tsx](src/app/(dashboard)/dashboard/memory/components/tabs/EngineTab.tsx)
- [src/lib/db/compression.ts](src/lib/db/compression.ts)
- [src/shared/utils/tiktokenCounter.ts](src/shared/utils/tiktokenCounter.ts)
- [src/shared/validation/compressionConfigSchemas.ts](src/shared/validation/compressionConfigSchemas.ts)
- [tests/unit/api/compression/compression-api.test.ts](tests/unit/api/compression/compression-api.test.ts)
- [tests/unit/ccr-protocol-instruction.test.ts](tests/unit/ccr-protocol-instruction.test.ts)
- [tests/unit/cli-memory-commands.test.ts](tests/unit/cli-memory-commands.test.ts)
- [tests/unit/cli-memory-types.test.mjs](tests/unit/cli-memory-types.test.mjs)
- [tests/unit/compression/caveman-engine.test.ts](tests/unit/compression/caveman-engine.test.ts)
- [tests/unit/compression/caveman-latest-user-turn.test.ts](tests/unit/compression/caveman-latest-user-turn.test.ts)
- [tests/unit/compression/caveman-preservation.test.ts](tests/unit/compression/caveman-preservation.test.ts)
- [tests/unit/compression/caveman-rules.test.ts](tests/unit/compression/caveman-rules.test.ts)
- [tests/unit/compression/ccr-cross-tenant.test.ts](tests/unit/compression/ccr-cross-tenant.test.ts)
- [tests/unit/compression/ccr-mcp-integration.test.ts](tests/unit/compression/ccr-mcp-integration.test.ts)
- [tests/unit/compression/ccr-non-mcp-full-prompt-loss-7746.test.ts](tests/unit/compression/ccr-non-mcp-full-prompt-loss-7746.test.ts)
- [tests/unit/compression/ccr-protocol-pipeline.test.ts](tests/unit/compression/ccr-protocol-pipeline.test.ts)
- [tests/unit/compression/db.test.ts](tests/unit/compression/db.test.ts)
- [tests/unit/compression/live-zone-current-turn.test.ts](tests/unit/compression/live-zone-current-turn.test.ts)
- [tests/unit/compression/live-zone.test.ts](tests/unit/compression/live-zone.test.ts)
- [tests/unit/compression/mcpAccessibility.test.ts](tests/unit/compression/mcpAccessibility.test.ts)
- [tests/unit/compression/preserve-patterns-order.test.ts](tests/unit/compression/preserve-patterns-order.test.ts)
- [tests/unit/compression/preserve-system-reminder.test.ts](tests/unit/compression/preserve-system-reminder.test.ts)
- [tests/unit/compression/ultra-heuristic-polarity.test.ts](tests/unit/compression/ultra-heuristic-polarity.test.ts)
- [tests/unit/compression/ultra.test.ts](tests/unit/compression/ultra.test.ts)
- [tests/unit/compression/validation.test.ts](tests/unit/compression/validation.test.ts)
- [tests/unit/mcp-extra-forward-6178.test.ts](tests/unit/mcp-extra-forward-6178.test.ts)
- [tests/unit/mcp-memory-tools-strategy.test.ts](tests/unit/mcp-memory-tools-strategy.test.ts)
- [tests/unit/mcp-scope-denial-no-caller-id-15159.test.ts](tests/unit/mcp-scope-denial-no-caller-id-15159.test.ts)
- [tests/unit/mcp/serverSmartFilter.test.ts](tests/unit/mcp/serverSmartFilter.test.ts)
- [tests/unit/morph-provider-catalog.test.ts](tests/unit/morph-provider-catalog.test.ts)
- [tests/unit/rtk-enable-renderers-6703.test.ts](tests/unit/rtk-enable-renderers-6703.test.ts)
- [tests/unit/tiktoken-counter.test.ts](tests/unit/tiktoken-counter.test.ts)
- [tests/unit/ui/rerank-config-card.test.tsx](tests/unit/ui/rerank-config-card.test.tsx)

</details>



Context compression in OmniRoute reduces prompt token counts sent to upstream LLM providers, saving costs and optimizing context window usage. This page details the compression engines, strategy selector (`strategySelector.ts`), preservation rules (`preservation.ts`), worker protocol, database settings (`src/lib/db/compression.ts`), settings UI, and analytics.

Sources:
- [open-sse/services/compression/strategySelector.ts:1-158]()
- [src/lib/db/compression.ts:1-77]()

## Compression Engines

OmniRoute features multiple modular compression engines defined across the codebase, handling specific content types or operating at different intensity levels.

### Lite Mode & Proactive Tool Truncation
- Handled by `applyLiteCompression` [open-sse/services/compression/strategySelector.ts:16]().
- Manages proactive tool result length limits via `maxToolLength` and `compressToolResults` [open-sse/services/compression/types.ts:182-187]() and validated via `src/shared/validation/compressionConfigSchemas.ts` [src/shared/validation/compressionConfigSchemas.ts:1-12]() / `src/lib/db/compression.ts` [src/lib/db/compression.ts:45]().

### Caveman Mode
- Implemented in `caveman.ts` [open-sse/services/compression/caveman.ts:1-201]().
- Removes filler words and condenses verbose phrasing while preserving semantics using 30+ regex rules (`CAVEMAN_RULES`) [open-sse/services/compression/caveman.ts:9]().
- Configured via `CavemanConfig` (`enabled`, `compressRoles`, `skipRules`, `minMessageLength`, `preservePatterns`, `intensity`) [open-sse/services/compression/types.ts:66-76]() and normalized by `normalizeCavemanConfig` [src/lib/db/compression.ts:88-114]().

### RTK (Response Toolkit) Mode
- Optimized for verbose tool outputs, command execution logs, and code blocks.
- Configured via `RtkConfig` (`enabled`, `intensity`, `applyToToolResults`, `applyToCodeBlocks`, `applyToAssistantMessages`, `enabledFilters`, `disabledFilters`, `maxLinesPerResult`, `maxCharsPerResult`, etc.) [open-sse/services/compression/types.ts:91-122]() and normalized by `normalizeRtkConfig` [src/lib/db/compression.ts:148-179]().

### Aggressive Mode
- Manages long sessions via message aging and tool result compaction.
- Defined in `aggressive.ts` [open-sse/services/compression/strategySelector.ts:18]().

### Ultra Mode
- Provides maximum compression via heuristic token pruning (`ultraCompressHeuristic`, `ultraCompress`) [open-sse/services/compression/strategySelector.ts:19]() and an optional small language model (SLM) tier (`maybePrewarmUltraSlmOnConfig`) [src/lib/db/compression.ts:44]().

### Codex Responses Engine
- Conservative, lossless tool-output compression engine configured via `CodexResponsesConfig` [open-sse/services/compression/types.ts:125-134]() and normalized by `normalizeCodexResponsesConfig` [src/lib/db/compression.ts:200-210]().

### CCR (Content-Compression-Retrieve) Engine (H4)
- Implemented in `open-sse/services/compression/engines/ccr/index.ts` [open-sse/services/compression/engines/ccr/index.ts:1-180]().
- Replaces large contiguous blocks of text with content-addressed retrieve markers: `[CCR retrieve hash=<24hex> chars=<N>]`.
- Verbatim blocks are stored in a principal-scoped, bounded in-module store and durable second-tier database (`ccrBlocks.ts`) to prevent IDOR and cross-tenant state drift [open-sse/services/compression/engines/ccr/index.ts:1-45]().

### Stacked Mode & Live Zone
- Runs multiple compression engines in a deterministic pipeline (`CompressionPipelineStep[]`) [open-sse/services/compression/types.ts:189-192]().
- `liveZone.ts` caches transformed prefixes to align with upstream implicit caching [open-sse/services/compression/liveZone.ts:1-204]().

Sources:
- [open-sse/services/compression/strategySelector.ts:16-42]()
- [open-sse/services/compression/caveman.ts:1-201]()
- [open-sse/services/compression/types.ts:66-192]()
- [src/lib/db/compression.ts:44-210]()
- [open-sse/services/compression/engines/ccr/index.ts:1-45]()
- [open-sse/services/compression/liveZone.ts:1-204]()

## Strategy Selector & Plan Resolution

The strategy selector module (`strategySelector.ts`) determines the effective compression mode and stacked pipeline for each request.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SS[strategySelector.ts:resolveBasePlan]
        CF[strategySelector.ts:checkComboOverride]
        PH[strategySelector.ts:planFromHeader]
        RP[strategySelector.ts:resolveCompressionPlan]
        LP[strategySelector.ts:applyLossyRequestPolicy]
    end

    A[Client Request HTTP Body & Headers] --> SS
    SS --> B{Master Switch Enabled?}
    B -- No --> C[Plan: off]
    B -- Yes --> PH
    PH -- Header Match Found --> LP
    PH -- No Header --> CF
    CF -- Combo Override Match --> RP
    CF -- No Override --> D{Active Named Profile?}
    D -- Profile Exists --> RP
    D -- No Profile --> E{Auto-Trigger Threshold Met?}
    E -- Met --> RP
    E -- Not Met --> RP
    RP --> LP
    LP --> F[Effective Compression Plan]

    style SS fill:#fff,stroke:#333,stroke-width:2px
    style RP fill:#fff,stroke:#333,stroke-width:2px
    style CF fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Compression Plan Resolution Flow**
Sources: [open-sse/services/compression/strategySelector.ts:90-158]()

### Precedence Ordering in `resolveBasePlan`
1. Master Switch (`config.enabled`) [open-sse/services/compression/strategySelector.ts:135]()
2. Request Header Override (`planFromHeader`) [open-sse/services/compression/strategySelector.ts:140]()
3. Routing Combo Override (`checkComboOverride`) [open-sse/services/compression/strategySelector.ts:148]()
4. Active Named Profile (`config.activeComboId`) [open-sse/services/compression/strategySelector.ts:153]()
5. Auto-Trigger (`shouldAutoTrigger`) [open-sse/services/compression/strategySelector.ts:98-100]()
6. Derived Default Plan (`resolveCompressionPlan`) [open-sse/services/compression/strategySelector.ts:49]()

Sources:
- [open-sse/services/compression/strategySelector.ts:90-158]()

## Preservation Rules

Preservation rules (`preservation.ts`) protect sensitive prompt structures from being mangled or stripped by compression engines.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PB[preservation.ts:extractPreservedBlocks]
        FP[preservation.ts:findFencedCodeBlocks]
        SP[preservation.ts:preserveSpans]
        RP[preservation.ts:restorePreservedBlocks]
    end

    A[Original Prompt Text] --> PB
    PB --> FP
    PB --> SP
    PB --> |"Replace Frontmatter, Code, URLs, Math, System Reminders"| C["Placeholder Sentinel: OMNI_CAVEMAN"]
    C --> D[Opaque Text Passed to Compression Engines]
    D --> E[Compressed Output]
    E --> RP
    RP --> F[Final Prompt with Restored Verbatim Blocks]

    style PB fill:#fff,stroke:#333,stroke-width:2px
    style RP fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Preservation Rules Pipeline**
Sources: [open-sse/services/compression/preservation.ts:72-180]()

The `extractPreservedBlocks` function wraps matching spans (frontmatter, system instructions, fenced code blocks, math blocks, inline code, URLs, `CONST_CASE`, version strings, environment variables, error messages) in unique `\u0000OMNI_CAVEMAN` sentinels before compression passes [open-sse/services/compression/preservation.ts:72-152](). Validation is performed by `validateCompression` in `validation.ts` [open-sse/services/compression/validation.ts:94-142]().

Sources:
- [open-sse/services/compression/preservation.ts:72-180]()
- [open-sse/services/compression/validation.ts:94-142]()

## Worker Protocol & Settings UI

Computationally heavy compression tasks can be offloaded to worker threads via worker protocol modules.
Settings are managed in the dashboard via `CompressionSettingsTab.tsx` backed by database persistence functions in `src/lib/db/compression.ts` [src/lib/db/compression.ts:1-77]() and Zod validation schemas in `src/shared/validation/compressionConfigSchemas.ts` [src/shared/validation/compressionConfigSchemas.ts:1-177](). Analytics summaries are exposed via MCP tools (`compressionTools.ts`) [open-sse/mcp-server/tools/compressionTools.ts:27-137]().

Sources:
- [src/lib/db/compression.ts:1-77]()
- [src/shared/validation/compressionConfigSchemas.ts:1-177]()
- [open-sse/mcp-server/tools/compressionTools.ts:27-137]()

---

# Page: Vision & Video Modality Bridges

# Vision & Video Modality Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cancel-closed-pr-runs.yml](.github/workflows/cancel-closed-pr-runs.yml)
- [docs/security/GUARDRAILS.md](docs/security/GUARDRAILS.md)
- [open-sse/utils/mediaParts.ts](open-sse/utils/mediaParts.ts)
- [scripts/ci/cancel-closed-pr-runs.mjs](scripts/ci/cancel-closed-pr-runs.mjs)
- [scripts/ci/should-promote-latest.sh](scripts/ci/should-promote-latest.sh)
- [scripts/perf/video-bridge-bench.ts](scripts/perf/video-bridge-bench.ts)
- [src/app/api/modality-bridge/video/extract/route.ts](src/app/api/modality-bridge/video/extract/route.ts)
- [src/lib/guardrails/modalityBridge/bridgeCache.ts](src/lib/guardrails/modalityBridge/bridgeCache.ts)
- [src/lib/guardrails/modalityBridge/bridgeStats.ts](src/lib/guardrails/modalityBridge/bridgeStats.ts)
- [src/lib/guardrails/videoAudioFusion.ts](src/lib/guardrails/videoAudioFusion.ts)
- [src/lib/guardrails/videoBridge.ts](src/lib/guardrails/videoBridge.ts)
- [src/lib/guardrails/videoBridgeBrokerClient.ts](src/lib/guardrails/videoBridgeBrokerClient.ts)
- [src/lib/guardrails/videoBridgeHelpers.ts](src/lib/guardrails/videoBridgeHelpers.ts)
- [src/lib/guardrails/videoBridgeResultCache.ts](src/lib/guardrails/videoBridgeResultCache.ts)
- [src/lib/guardrails/videoBridgeRuntime.ts](src/lib/guardrails/videoBridgeRuntime.ts)
- [src/lib/guardrails/visionBridge.ts](src/lib/guardrails/visionBridge.ts)
- [src/lib/guardrails/visionBridgeCredentials.ts](src/lib/guardrails/visionBridgeCredentials.ts)
- [src/lib/guardrails/visionBridgeHelpers.ts](src/lib/guardrails/visionBridgeHelpers.ts)
- [src/lib/guardrails/visionBridgeRouter.ts](src/lib/guardrails/visionBridgeRouter.ts)
- [src/shared/constants/modalityBridgeDefaults.ts](src/shared/constants/modalityBridgeDefaults.ts)
- [src/shared/constants/visionBridgeDefaults.ts](src/shared/constants/visionBridgeDefaults.ts)
- [src/shared/utils/noAuthProviders.ts](src/shared/utils/noAuthProviders.ts)
- [src/sse/handlers/resolveRoutingModel.ts](src/sse/handlers/resolveRoutingModel.ts)
- [tests/fixtures/videoBridgeDedupFixtures.ts](tests/fixtures/videoBridgeDedupFixtures.ts)
- [tests/unit/cancel-closed-pr-runs.test.ts](tests/unit/cancel-closed-pr-runs.test.ts)
- [tests/unit/deprecated-provider-banner-13067.test.ts](tests/unit/deprecated-provider-banner-13067.test.ts)
- [tests/unit/guardrails/videoAudioFusion.test.ts](tests/unit/guardrails/videoAudioFusion.test.ts)
- [tests/unit/guardrails/videoBridge.test.ts](tests/unit/guardrails/videoBridge.test.ts)
- [tests/unit/guardrails/videoBridgeDedup.test.ts](tests/unit/guardrails/videoBridgeDedup.test.ts)
- [tests/unit/guardrails/videoBridgeHelpers.test.ts](tests/unit/guardrails/videoBridgeHelpers.test.ts)
- [tests/unit/guardrails/videoBridgeResultCache.test.ts](tests/unit/guardrails/videoBridgeResultCache.test.ts)
- [tests/unit/guardrails/videoBridgeSampler.test.ts](tests/unit/guardrails/videoBridgeSampler.test.ts)
- [tests/unit/guardrails/videoBridgeTranscriptCacheIdentity.test.ts](tests/unit/guardrails/videoBridgeTranscriptCacheIdentity.test.ts)
- [tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts](tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts)
- [tests/unit/guardrails/vision-bridge-callmodel.test.ts](tests/unit/guardrails/vision-bridge-callmodel.test.ts)
- [tests/unit/guardrails/vision-bridge-credentials-alias-mismatch-10702.test.ts](tests/unit/guardrails/vision-bridge-credentials-alias-mismatch-10702.test.ts)
- [tests/unit/guardrails/visionBridge-combo-reroute.test.ts](tests/unit/guardrails/visionBridge-combo-reroute.test.ts)
- [tests/unit/guardrails/visionBridge-mixed-combo-keeps-image-18008.test.ts](tests/unit/guardrails/visionBridge-mixed-combo-keeps-image-18008.test.ts)
- [tests/unit/guardrails/visionBridge-responses-9597.test.ts](tests/unit/guardrails/visionBridge-responses-9597.test.ts)
- [tests/unit/guardrails/visionBridge.test.ts](tests/unit/guardrails/visionBridge.test.ts)
- [tests/unit/guardrails/visionBridgeCredentials.test.ts](tests/unit/guardrails/visionBridgeCredentials.test.ts)
- [tests/unit/guardrails/visionBridgeCredentialsPrefix.test.ts](tests/unit/guardrails/visionBridgeCredentialsPrefix.test.ts)
- [tests/unit/guardrails/visionBridgeHelpers.callVisionModel.test.ts](tests/unit/guardrails/visionBridgeHelpers.callVisionModel.test.ts)
- [tests/unit/guardrails/visionBridgeHelpers.extractImageParts.test.ts](tests/unit/guardrails/visionBridgeHelpers.extractImageParts.test.ts)
- [tests/unit/guardrails/visionBridgeHelpers.replaceImageParts.test.ts](tests/unit/guardrails/visionBridgeHelpers.replaceImageParts.test.ts)
- [tests/unit/guardrails/visionBridgeRouter.test.ts](tests/unit/guardrails/visionBridgeRouter.test.ts)
- [tests/unit/media-parts.test.ts](tests/unit/media-parts.test.ts)
- [tests/unit/modality-bridge-cache.test.ts](tests/unit/modality-bridge-cache.test.ts)
- [tests/unit/resolve-routing-model.test.ts](tests/unit/resolve-routing-model.test.ts)
- [tests/unit/ui/visionBridgeSettingsTab.test.tsx](tests/unit/ui/visionBridgeSettingsTab.test.tsx)
- [tests/unit/video-bridge-broker.test.ts](tests/unit/video-bridge-broker.test.ts)
- [tests/unit/video-bridge-settings.test.ts](tests/unit/video-bridge-settings.test.ts)
- [tests/unit/vision-bridge-model-lockout-18268.test.ts](tests/unit/vision-bridge-model-lockout-18268.test.ts)
- [tests/unit/vision-bridge-policy-reroute-6640.test.ts](tests/unit/vision-bridge-policy-reroute-6640.test.ts)
- [tests/unit/visionBridgeDefaults.test.ts](tests/unit/visionBridgeDefaults.test.ts)

</details>



## Purpose and scope

This page describes the `vision-bridge` and `video-bridge` guardrails: how they detect media in requests, adapt media for targets without native support, select models, cache results, report bridge activity, and apply payload-size and log-redaction boundaries. The guardrails run in the request pre-call chain; the vision bridge is priority 5 and the video bridge is priority 7. [docs/security/GUARDRAILS.md:14-17]()[docs/security/GUARDRAILS.md:29-43]()

Sources: `docs/security/GUARDRAILS.md`

## Guardrail Overview

Guardrails inspect or transform request payloads at `preCall` and upstream responses at `postCall`; the vision and video bridges are request-stage guardrails. [docs/security/GUARDRAILS.md:14-17]()[docs/security/GUARDRAILS.md:34-41]()

The built-in guardrails run in ascending priority order: `vision-bridge` (5), `audio-bridge` (6), `video-bridge` (7), `pii-masker` (10), `prompt-injection` (20), and `credential-masker` (95). [docs/security/GUARDRAILS.md:29-43]()

### Guardrail Execution Flow

**Diagram: Request-stage guardrail order**

```mermaid
graph TD
    A["Incoming request"] --> B["vision-bridge"]
    B --> C["audio-bridge"]
    C --> D["video-bridge"]
    D --> E["pii-masker"]
    E --> F["prompt-injection"]
    F --> G["credential-masker"]
    G --> H["Upstream call"]
```

Sources: `docs/security/GUARDRAILS.md:29-43`

## Vision Bridge (`visionBridge.ts`)

The vision bridge handles image-bearing requests aimed at models without vision support. Depending on its mode and routing context, it can reroute the whole request to a vision-capable model or describe images and replace them with text before the upstream call. [docs/security/GUARDRAILS.md:45-58]()

### Vision Bridge Flow

1. **Check model capability.** The bridge skips a vision-capable target unless it is in the forced-bridge list, checked by `isVisionBridgeForcedModel`. [docs/security/GUARDRAILS.md:60-63]()
2. **Find replaceable images.** `extractImageParts(messages)` uses the shared `detectMediaParts()` detector. Extraction supports image shapes that `replaceImageParts` can splice back into the request: OpenAI `image_url`, Anthropic base64 and URL sources, and Responses API `input_image`. It also handles matching images nested in Claude Code tool results and Responses tool outputs. [docs/security/GUARDRAILS.md:64-75]()
3. **Resolve settings.** `resolveVisionBridgeRuntimeSettings()` resolves the modality-bridge settings. New `modalityBridge*` keys take precedence; legacy `visionBridge*` keys are retained as a one-cycle fallback. If disabled, the bridge skips media traversal. [docs/security/GUARDRAILS.md:76-80]()
4. **Choose a mode.** `modalityBridgeVisionMode` selects `auto`, `describe`, or `reroute`. In `auto`, non-combo targets reroute unless the original model has usable credentials, while combo targets describe. `describe` keeps the chosen model; `reroute` forces a target change but still requires a usable vision target. [docs/security/GUARDRAILS.md:80-106]()
5. **Describe when selected.** The bridge limits work to `maxImages`, composes a task-aware prompt, consults the describe cache, and calls the vision model concurrently with `Promise.allSettled`. It replaces images with `[Image N]: <description>` text. Failed descriptions preserve raw images for unknown or vision-capable targets; confirmed text-only targets receive an unavailable stub for images without descriptions. [docs/security/GUARDRAILS.md:84-93]()
6. **Return payload and metadata.** Results include a modified payload and bridge metadata such as `imagesProcessed`, `descriptions`, `processingTimeMs`, and `visionModel`. Reroute metadata includes `fromModel`, `toModel`, and `imagesKept`. [docs/security/GUARDRAILS.md:81-96]()

### Key Functions and Classes

The implementation separates request-level decisions, media extraction and replacement, and model selection:

- `VisionBridgeGuardrail` is the guardrail implementation in `src/lib/guardrails/visionBridge.ts`; it imports the capability resolver, media helpers, settings resolvers, router, cache, statistics, credential checks, and API-key scope logic. [src/lib/guardrails/visionBridge.ts:11-42]()
- `evaluateModelStepCapability()` evaluates a combo model step. For compatible-provider nodes, it checks node-owned custom overrides, compatibility overrides, and synced model data before treating the step as non-vision; other models use `getResolvedModelCapabilities()`. [src/lib/guardrails/visionBridge.ts:49-97]()
- `resolveComboRefVisionCapability()` recursively resolves nested combo references, with a maximum-depth guard and cycle detection. Unresolvable references conservatively count as non-vision leaves. [src/lib/guardrails/visionBridge.ts:99-147]()
- `extractImageParts()` and `replaceImageParts()` are imported from `visionBridgeHelpers`; the shared detector is `detectMediaParts()` from `@omniroute/open-sse/utils/mediaParts`. [src/lib/guardrails/visionBridge.ts:19-27]()
- `resolveVisionBridgeRuntimeSettings()` supplies runtime bridge settings, while `getBestVisionModel()` selects a vision model. [src/lib/guardrails/visionBridge.ts:29-34]()
- `bridgeCacheKey()` and `getSharedBridgeCacheFor()` provide bridge-cache integration; `recordBridgeUse()` records bridge activity. [src/lib/guardrails/visionBridge.ts:34-35]()
- `resolveVisionBridgeKeyScope()` and `combineCredentialChecks()` apply caller-key scope and credential checks. [src/lib/guardrails/visionBridge.ts:37-42]()

Sources: `docs/security/GUARDRAILS.md:60-96`; `src/lib/guardrails/visionBridge.ts:11-42`; `src/lib/guardrails/visionBridge.ts:49-147`

### Vision Bridge Model Selection

`visionBridgeRouter.ts` tracks candidate models, latency records, selection-cache entries, and negative-cache outcomes. Its defaults include a 60-second selection-cache TTL, a minimum of five latency samples, and three maximum fallback attempts. The no-candidate cache TTL defaults to 30 seconds and can be overridden with `OMNIROUTE_VISION_BRIDGE_NEGATIVE_CACHE_MS`; setting it to `0` disables negative caching. [src/lib/guardrails/visionBridgeRouter.ts:22-29]()[src/lib/guardrails/visionBridgeRouter.ts:38-83]()

`recordLatency()` retains at most 100 records per model. Average latency uses recent successful records from a five-minute window; success rate uses the most recent 50 attempts. [src/lib/guardrails/visionBridgeRouter.ts:98-143]()

Candidate eligibility also depends on usable credentials, model lockouts, provider availability, and exclusions. The router supports a `cacheScope` partition so key-scoped selections are not reused across unrelated scopes. [src/lib/guardrails/visionBridgeRouter.ts:10-20]()[src/lib/guardrails/visionBridgeRouter.ts:38-61]()

```mermaid
graph TD
    A["Image-bearing request"] --> B["visionBridge.ts"]
    B --> C["getResolvedModelCapabilities"]
    C --> D{"Target supports vision or forced bridge?"}
    D -->|"Native vision and not forced"| E["Pass through"]
    D -->|"Bridge required"| F["extractImageParts"]
    F --> G["detectMediaParts"]
    G --> H["resolveVisionBridgeRuntimeSettings"]
    H --> I{"modalityBridgeVisionMode"}
    I -->|"reroute"| J["getBestVisionModel"]
    I -->|"describe"| K["composeVisionPrompt"]
    I -->|"auto"| L["Credential and combo heuristic"]
    L --> J
    L --> K
    K --> M["bridgeCacheKey / shared cache"]
    M -->|"miss"| N["callVisionModel"]
    M -->|"hit"| O["Cached description"]
    N --> P["replaceImageParts"]
    O --> P
    J --> Q["Swap request model"]
    P --> R["Modified payload and metadata"]
    Q --> R
```

Sources: `docs/security/GUARDRAILS.md:60-96`; `src/lib/guardrails/visionBridge.ts:11-42`; `src/lib/guardrails/visionBridgeRouter.ts:22-29`[src/lib/guardrails/visionBridgeRouter.ts:38-143]()

## Video Bridge (`videoBridge.ts`)

The video bridge is a priority-7 pre-call guardrail. Its implementation imports video extraction and replacement helpers, the processing pipeline, a result cache, transcript fallback logic, vision-model selection, and adapters for STT and drilldown. [docs/security/GUARDRAILS.md:34-41]()[src/lib/guardrails/videoBridge.ts:12-42]()

### Video Bridge Flow

`extractVideoParts(body)` selects `messages` when present, otherwise `input`, then uses `detectMediaParts()` to find top-level video parts with non-empty references and replaceable shapes. Supported shapes are `input_video`, `video_url`, `video_source`, and `data_uri_string`. It collects optional focus-window bounds, transcript metadata, contact-sheet, audio-transcription, and drilldown flags from the part and its nested objects. [src/lib/guardrails/videoBridgeHelpers.ts:123-181]()

The guardrail’s dependency interface exposes settings and capability lookups, a video-description function, frame extraction and remote-fetch seams, a result cache, vision-model selection, credential checks, key-scope dependencies, and a vision-model call seam. This makes those operations injectable. [src/lib/guardrails/videoBridge.ts:111-135]()

Video references are bounded by `VIDEO_BRIDGE_MAX_BYTES` at 50 MiB. Inline base64 video has a separate 36 MiB limit to reserve space within the public 50 MiB JSON admission budget; remote downloads and the loopback broker retain the 50 MiB binary limit. [src/lib/guardrails/videoBridgeHelpers.ts:33-38]()

User-provided focus hints are treated as untrusted data: `normalizeVideoFocusHint()` normalizes Unicode, replaces control characters, collapses whitespace, trims, and limits the value to 500 code points. `extractVideoFocusHint()` reads text from the latest user-authored message in the request container that carries video parts. [src/lib/guardrails/videoBridgeHelpers.ts:48-93]()

Provided transcript metadata is normalized through `buildNormalizedVideoTranscript()`; the helper’s contract delegates validation, budgets, provenance, reconciliation, and focus scoping to the transcript-contract module. [src/lib/guardrails/videoBridgeHelpers.ts:109-121]() Tests verify that caller-supplied provenance is treated as client provenance and that a structured redacted shadow omits transcript text while retaining visual observations. [tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts:21-44]()[tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts:72-123]()

### Key Functions and Classes

- `VideoBridgeGuardrail` and its injected dependencies are defined in `src/lib/guardrails/videoBridge.ts`; the guardrail composes video helpers, pipeline processing, result caching, transcript fallback, and model-selection adapters. [src/lib/guardrails/videoBridge.ts:12-42]()[src/lib/guardrails/videoBridge.ts:111-135]()
- `extractVideoParts()` detects and maps supported video parts to `VideoPart` records. [src/lib/guardrails/videoBridgeHelpers.ts:95-107]()[src/lib/guardrails/videoBridgeHelpers.ts:123-181]()
- `extractVideoFocusHint()` and `normalizeVideoFocusHint()` derive and bound user task context. [src/lib/guardrails/videoBridgeHelpers.ts:48-93]()
- `normalizeVideoTranscript()` delegates transcript validation and normalization to `buildNormalizedVideoTranscript()`. [src/lib/guardrails/videoBridgeHelpers.ts:109-121]()
- The video module imports `processVideoPart()` from `videoBridgePipeline`, `getSharedVideoResultCacheFor()` from `videoBridgeResultCache`, and `appendVideoFallbackTranscripts()` from `videoBridgeFallbackTranscript`. [src/lib/guardrails/videoBridge.ts:25-36]()
- `VideoBridgeLogRedactionEntry` carries the exact text inserted into a replaced part and a separately rendered redacted version. Its positional indexes are advisory; the documented downstream log consumer matches by content. [src/lib/guardrails/videoBridge.ts:46-77]()
- `reanchorVideoBridgeRedaction()` reads the final chained payload at the advisory indexes and updates `fullText` to the text the log sink will see. [src/lib/guardrails/videoBridge.ts:79-109]()

### Video Analysis Modes

The video bridge imports `VideoAnalysisMode` and runtime resolvers for video, vision, and video-audio transcription settings. The supplied implementation excerpts establish these settings as inputs to the bridge but do not specify the complete behavior of each analysis mode. [src/lib/guardrails/videoBridge.ts:5-10]()[src/lib/guardrails/videoBridgeHelpers.ts:1-5]()

**Diagram: Video request to text replacement**

```mermaid
graph TD
    A["Request body"] --> B["extractVideoParts"]
    B --> C["detectMediaParts"]
    C --> D["VideoPart records"]
    D --> E["extractVideoFocusHint"]
    D --> F["normalizeVideoTranscript"]
    D --> G["processVideoPart"]
    E --> G
    F --> G
    G --> H["Describe frames and related observations"]
    H --> I["Video result cache"]
    I --> J["replaceVideoParts"]
    J --> K["Modified request payload"]
    K --> L["Video bridge redaction metadata"]
    L --> M["reanchorVideoBridgeRedaction"]
```

Sources: `src/lib/guardrails/videoBridge.ts:12-42`[src/lib/guardrails/videoBridge.ts:46-109]; `src/lib/guardrails/videoBridgeHelpers.ts:48-121`[src/lib/guardrails/videoBridgeHelpers.ts:123-181]()

## Bridge Cache and Statistics

### Bridge Cache (`bridgeCache.ts`)

`BridgeCache` is an in-memory LRU and TTL cache for bridge outputs. `bridgeCacheKey()` hashes a deterministic JSON payload containing the content reference, prompt, model, and optional dimensions such as media kind, analysis mode, sampling policy, frame count, transcript, and focus bounds. [src/lib/guardrails/modalityBridge/bridgeCache.ts:1-7]()[src/lib/guardrails/modalityBridge/bridgeCache.ts:12-64]()

The cache supports entry-count, TTL, and aggregate UTF-8 byte bounds. Entries may retain a `producerModel` and metadata; byte accounting includes the value, metadata, producer model, and key. Expired entries are deleted on lookup, and a hit is moved to the most-recently-used position. [src/lib/guardrails/modalityBridge/bridgeCache.ts:66-107]()[src/lib/guardrails/modalityBridge/bridgeCache.ts:110-173]()

`getSharedBridgeCache()` returns a process-wide cache and recreates it when its TTL, entry-count, or byte bounds change. [src/lib/guardrails/modalityBridge/bridgeCache.ts:175-206]()

### Bridge Statistics (`bridgeStats.ts`)

The vision bridge imports `recordBridgeUse()` from the modality-bridge statistics module. The video bridge tests demonstrate that video transformations update bridge statistics and that `buildModalityBridgeHeader()` can produce a transparency header such as `video->text;model=openai/gpt-4o-mini;parts=1`. [src/lib/guardrails/visionBridge.ts:34-35]()[tests/unit/guardrails/videoBridge.test.ts:73-89]()

**Diagram: Cache and telemetry entities**

```mermaid
graph TD
    A["Media part"] --> B["bridgeCacheKey"]
    B --> C["BridgeCache.getEntry"]
    C -->|"Hit"| D["Cached BridgeCacheEntry"]
    C -->|"Miss"| E["Bridge processing"]
    E --> F["BridgeCache.setEntry"]
    F --> D
    E --> G["recordBridgeUse"]
    G --> H["Bridge statistics"]
    H --> I["buildModalityBridgeHeader"]
```

Sources: `src/lib/guardrails/modalityBridge/bridgeCache.ts:12-64`[src/lib/guardrails/modalityBridge/bridgeCache.ts:66-173]; `src/lib/guardrails/visionBridge.ts:34-35`; `tests/unit/guardrails/videoBridge.test.ts:73-89`

## Redaction and Quota Bounds

### Redaction

Video transcript cues are represented in the description and also have a structured redacted shadow. The shadow preserves the cue header and visual description while substituting `[redacted-video-transcript]` for the transcript text. [tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts:108-123]()

`VideoBridgeLogRedactionEntry` records the inserted text as `fullText` and the safe counterpart as `redactedText`. Because later request mutations can move messages or rewrite text, the indexes are advisory and the downstream consumer matches by content. `reanchorVideoBridgeRedaction()` updates `fullText` from the final chained payload when the indexed part still resolves. [src/lib/guardrails/videoBridge.ts:46-109]()

### Quota Bounds

Video processing has explicit byte limits: a 50 MiB general video bound, a 36 MiB inline-base64 bound that reserves room for the surrounding JSON request, and a separate 50 MiB limit for remote downloads and loopback-broker binary data. [src/lib/guardrails/videoBridgeHelpers.ts:33-38]()

For vision-bridge calls, an API key’s restrictions on connections, quota pools, and models constrain which reroute and describe models may be selected. The describe call uses an OmniRoute self-loop with the `x-omniroute-self-loop-key-id` header so the receiving chat request can enforce the caller’s key scope. [docs/security/GUARDRAILS.md:108-115]()

The video bridge also imports `resolveVisionBridgeKeyScope()` and scoped credential-check dependencies for selecting a vision model under caller-key policy. [src/lib/guardrails/videoBridge.ts:37-42]()[src/lib/guardrails/videoBridge.ts:118-135]()

Sources: `tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts:108-123`; `src/lib/guardrails/videoBridge.ts:46-109`[src/lib/guardrails/videoBridge.ts:118-135]; `src/lib/guardrails/videoBridgeHelpers.ts:33-38`; `docs/security/GUARDRAILS.md:108-115`

---

# Page: Data, Usage & Observability

# Data, Usage & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19131-xkiro-free-token-usage.md](changelog.d/fixes/19131-xkiro-free-token-usage.md)
- [changelog.d/fixes/19237-runner-signal-test-detection.md](changelog.d/fixes/19237-runner-signal-test-detection.md)
- [changelog.d/fixes/19463-call-log-artifact-disk-floor.md](changelog.d/fixes/19463-call-log-artifact-disk-floor.md)
- [changelog.d/fixes/19501-analytics-long-context-aggregate.md](changelog.d/fixes/19501-analytics-long-context-aggregate.md)
- [changelog.d/maintenance/19463-team-usage-pricing-memo.md](changelog.d/maintenance/19463-team-usage-pricing-memo.md)
- [open-sse/services/errorClassifier.ts](open-sse/services/errorClassifier.ts)
- [open-sse/services/quotaTrackersBatch.ts](open-sse/services/quotaTrackersBatch.ts)
- [open-sse/services/usage.ts](open-sse/services/usage.ts)
- [open-sse/services/usage/fetcherProviders.ts](open-sse/services/usage/fetcherProviders.ts)
- [open-sse/services/usage/supportedProviders.ts](open-sse/services/usage/supportedProviders.ts)
- [open-sse/services/usage/xkiro.ts](open-sse/services/usage/xkiro.ts)
- [open-sse/utils/requestLogger.ts](open-sse/utils/requestLogger.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCard.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCard.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCardGrid.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCardGrid.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/constants.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/constants.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/parts/QuotaCardExpanded.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/parts/QuotaCardExpanded.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/useCodexResetCreditRedemption.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/useCodexResetCreditRedemption.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx)
- [src/app/api/usage/codex-reset-credit/route.ts](src/app/api/usage/codex-reset-credit/route.ts)
- [src/lib/db/core.ts](src/lib/db/core.ts)
- [src/lib/db/migrationRunner.ts](src/lib/db/migrationRunner.ts)
- [src/lib/db/providerLimits.ts](src/lib/db/providerLimits.ts)
- [src/lib/logEnv.ts](src/lib/logEnv.ts)
- [src/lib/logPayloads.ts](src/lib/logPayloads.ts)
- [src/lib/usage/analyticsPricing.ts](src/lib/usage/analyticsPricing.ts)
- [src/lib/usage/callLogArtifacts.ts](src/lib/usage/callLogArtifacts.ts)
- [src/lib/usage/costCalculator.ts](src/lib/usage/costCalculator.ts)
- [src/lib/usage/fetcher.ts](src/lib/usage/fetcher.ts)
- [src/lib/usage/providerLimits.ts](src/lib/usage/providerLimits.ts)
- [src/lib/usage/providerLimitsCache.ts](src/lib/usage/providerLimitsCache.ts)
- [src/lib/usage/teamUsageLimits.ts](src/lib/usage/teamUsageLimits.ts)
- [src/shared/utils/testProcess.ts](src/shared/utils/testProcess.ts)
- [src/sse/services/authTerminalStatus.ts](src/sse/services/authTerminalStatus.ts)
- [tests/unit/bailian-quota-fetcher.test.ts](tests/unit/bailian-quota-fetcher.test.ts)
- [tests/unit/call-log-artifact-disk-floor.test.ts](tests/unit/call-log-artifact-disk-floor.test.ts)
- [tests/unit/call-log-cap.test.ts](tests/unit/call-log-cap.test.ts)
- [tests/unit/claude-fable-usage.test.ts](tests/unit/claude-fable-usage.test.ts)
- [tests/unit/db-fresh-setup-9934.test.ts](tests/unit/db-fresh-setup-9934.test.ts)
- [tests/unit/db-health-startup-deferred-flag-13717.test.ts](tests/unit/db-health-startup-deferred-flag-13717.test.ts)
- [tests/unit/db-migration-missing-physical-schema.test.ts](tests/unit/db-migration-missing-physical-schema.test.ts)
- [tests/unit/db-migration-runner.test.ts](tests/unit/db-migration-runner.test.ts)
- [tests/unit/db-pre-write-snapshot-before-combo-delete.test.ts](tests/unit/db-pre-write-snapshot-before-combo-delete.test.ts)
- [tests/unit/db-pre-write-snapshot-before-mutation.test.ts](tests/unit/db-pre-write-snapshot-before-mutation.test.ts)
- [tests/unit/db-settings-routes-await-pre-write-snapshot.test.ts](tests/unit/db-settings-routes-await-pre-write-snapshot.test.ts)
- [tests/unit/error-classifier.test.ts](tests/unit/error-classifier.test.ts)
- [tests/unit/errorClassifier-noauth-403-6315.test.ts](tests/unit/errorClassifier-noauth-403-6315.test.ts)
- [tests/unit/fable-quota-rendering.test.tsx](tests/unit/fable-quota-rendering.test.tsx)
- [tests/unit/fixtures/provider-connection-test-error-boundaries.fixture.ts](tests/unit/fixtures/provider-connection-test-error-boundaries.fixture.ts)
- [tests/unit/migration-safety-abort-6260.test.ts](tests/unit/migration-safety-abort-6260.test.ts)
- [tests/unit/model-not-found-must-not-poison-credential.test.ts](tests/unit/model-not-found-must-not-poison-credential.test.ts)
- [tests/unit/provider-limits-recovery.test.ts](tests/unit/provider-limits-recovery.test.ts)
- [tests/unit/provider-limits-ui.test.ts](tests/unit/provider-limits-ui.test.ts)
- [tests/unit/quota-availability-integration.test.tsx](tests/unit/quota-availability-integration.test.tsx)
- [tests/unit/quota-card-expanded-loading-placeholder.test.ts](tests/unit/quota-card-expanded-loading-placeholder.test.ts)
- [tests/unit/quota-card-grid-horizontal-layout.test.ts](tests/unit/quota-card-grid-horizontal-layout.test.ts)
- [tests/unit/quota-card-grid-mobile-7072.test.ts](tests/unit/quota-card-grid-mobile-7072.test.ts)
- [tests/unit/quota-upstream-layouts.test.tsx](tests/unit/quota-upstream-layouts.test.tsx)
- [tests/unit/request-log-payloads.test.ts](tests/unit/request-log-payloads.test.ts)
- [tests/unit/request-logger-bounded-clone.test.ts](tests/unit/request-logger-bounded-clone.test.ts)
- [tests/unit/request-logger-header-mask-apikey-13273.test.ts](tests/unit/request-logger-header-mask-apikey-13273.test.ts)
- [tests/unit/test-process-detection.test.ts](tests/unit/test-process-detection.test.ts)
- [tests/unit/usage-analytics-long-context-cost.test.ts](tests/unit/usage-analytics-long-context-cost.test.ts)
- [tests/unit/usage-service-hardening.test.ts](tests/unit/usage-service-hardening.test.ts)
- [tests/unit/usage/xkiro-usage.test.ts](tests/unit/usage/xkiro-usage.test.ts)

</details>



## Purpose and scope

This page outlines how OmniRoute persists application data, gathers provider usage and quota information, and captures request details for inspection and analytics. It is a parent page: follow the child pages for implementation details. [src/lib/db/core.ts:1-5]()

Sources: `src/lib/db/core.ts`

## Database Layer & Migrations

OmniRoute’s database infrastructure is centered on `src/lib/db/core.ts`, which imports the SQLite driver factory, migration runner, health checks, backup support, and database helpers. In local operation, the database file is named `storage.sqlite`; the core also defines a backups directory and identifies tables whose state is important to preserve. [src/lib/db/core.ts:1-5]()[src/lib/db/core.ts:7-24]()[src/lib/db/core.ts:118-160]()

Schema changes are handled by `runMigrations` in `src/lib/db/migrationRunner.ts`. Its documented model is numbered SQL migrations tracked in a migration table, applied sequentially and transactionally, with safeguards including pre-migration backups and a check for an unexpectedly large number of pending migrations. For details, see [Database Layer & Migrations](#5.1). [src/lib/db/migrationRunner.ts:1-15]()

Sources: `src/lib/db/core.ts`, `src/lib/db/migrationRunner.ts`

### Database Core & Migration Flow

This overview connects the database startup and migration concepts to their code entities. It is a high-level map, not a complete account of every initialization step. [src/lib/db/core.ts:18-24]()[src/lib/db/core.ts:118-124]()[src/lib/db/migrationRunner.ts:1-15]()[src/lib/db/migrationRunner.ts:170-180]()

```mermaid
flowchart TD
    Startup["Database infrastructure"]
    Core["src/lib/db/core.ts"]
    DataPath["resolveWritableDataDir"]
    SqliteFile["SQLITE_FILE: storage.sqlite"]
    Driver["src/lib/db/adapters/driverFactory"]
    Migrations["runMigrations"]
    Runner["src/lib/db/migrationRunner.ts"]
    Ledger["_omniroute_migrations"]
    Backup["createPreMigrationBackup"]
    Health["runDbHealthCheck"]
    Startup --> Core
    Core --> DataPath
    DataPath --> SqliteFile
    Core --> Driver
    Core --> Migrations
    Migrations --> Runner
    Runner --> Ledger
    Runner --> Backup
    Core --> Health
```

Sources: `src/lib/db/core.ts`, `src/lib/db/migrationRunner.ts`

For details, see [Database Layer & Migrations](#5.1).

## Usage Tracking, Cost & Quotas

Provider usage collection is exposed through `getUsageForProvider` in `open-sse/services/usage.ts`. That module acts as a dispatcher: it selects provider-specific fetchers and shapes connection data for them. The separate `src/lib/usage/providerLimits.ts` module coordinates provider-limit fetching and persistence, including access to the provider-limits cache and usage events. [open-sse/services/usage.ts:1-10]()[open-sse/services/usage.ts:116-137]()[src/lib/usage/providerLimits.ts:10-27]()[src/lib/usage/providerLimits.ts:41-60]()

Cost calculation is separated from database access: `src/lib/usage/costCalculator.ts` describes itself as a pure calculator that uses locally sourced pricing, and includes lookup support for exact provider-reported costs as well as pricing-based calculations. The Provider Limits dashboard presents quota information and requests data through `/api/usage/${connectionId}`. For details, see [Usage Tracking, Cost & Quotas](#5.2). [src/lib/usage/costCalculator.ts:1-8]()[src/lib/usage/costCalculator.ts:96-112]()[src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:146-159]()

Sources: `open-sse/services/usage.ts`, `src/lib/usage/providerLimits.ts`, `src/lib/usage/costCalculator.ts`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx`

### Provider Usage and Quota Flow

This diagram links the provider-usage concepts to the dispatcher, persistence/cache coordination, and dashboard request entry point. It does not imply that every provider uses the same upstream usage format. [open-sse/services/usage.ts:1-10]()[open-sse/services/usage.ts:129-146]()[src/lib/usage/providerLimits.ts:18-27]()[src/lib/usage/providerLimits.ts:41-60]()[src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:146-159]()

```mermaid
flowchart LR
    Dashboard["Provider Limits dashboard"]
    Request["requestQuota"]
    Api["/api/usage/{connectionId}"]
    Limits["src/lib/usage/providerLimits.ts"]
    Fetch["getUsageForProvider"]
    Dispatcher["open-sse/services/usage.ts"]
    Provider["provider-specific usage fetcher"]
    Cache["getProviderLimitsCache"]
    Events["onUsageRecorded"]
    Dashboard --> Request
    Request --> Api
    Api --> Limits
    Limits --> Fetch
    Fetch --> Dispatcher
    Dispatcher --> Provider
    Limits --> Cache
    Limits --> Events
```

Sources: `open-sse/services/usage.ts`, `src/lib/usage/providerLimits.ts`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx`

For details, see [Usage Tracking, Cost & Quotas](#5.2).

## Logging, Request Inspector & Analytics

Request observability includes pipeline payload capture in `open-sse/utils/requestLogger.ts`. Its payload shape can represent route decisions, client and provider requests and responses, errors, tool-loop data, and stream chunks. The logger masks sensitive headers and redacts secrets in captured URLs before they are persisted. [open-sse/utils/requestLogger.ts:20-34]()[open-sse/utils/requestLogger.ts:92-147]()[open-sse/utils/requestLogger.ts:150-159]()

Detailed call-log payloads can be stored as filesystem artifacts managed by `src/lib/usage/callLogArtifacts.ts`; artifacts have a summary and may include request, response, error, and pipeline data. The artifact layer applies private file permissions and defines a size limit, helping bound and protect detailed records. For details, see [Logging, Request Inspector & Analytics](#5.3). [src/lib/usage/callLogArtifacts.ts:21-38]()[src/lib/usage/callLogArtifacts.ts:94-132]()

Sources: `open-sse/utils/requestLogger.ts`, `src/lib/usage/callLogArtifacts.ts`

### Request Capture and Artifact Flow

This diagram connects request-pipeline concepts to the logger’s payload model and the filesystem artifact layer. It shows the relationship between these components, not every call site or dashboard pathway. [open-sse/utils/requestLogger.ts:20-34]()[open-sse/utils/requestLogger.ts:36-61]()[src/lib/usage/callLogArtifacts.ts:94-132]()

```mermaid
flowchart LR
    Request["API request"]
    Logger["RequestLogger"]
    Payloads["RequestPipelinePayloads"]
    Route["routeDecision"]
    Provider["providerRequest and providerResponse"]
    Client["clientRawRequest and clientResponse"]
    Error["error"]
    Chunks["streamChunks"]
    Artifacts["src/lib/usage/callLogArtifacts.ts"]
    Artifact["CallLogArtifact"]
    Request --> Logger
    Logger --> Payloads
    Payloads --> Route
    Payloads --> Provider
    Payloads --> Client
    Payloads --> Error
    Payloads --> Chunks
    Payloads --> Artifacts
    Artifacts --> Artifact
```

Sources: `open-sse/utils/requestLogger.ts`, `src/lib/usage/callLogArtifacts.ts`

For details, see [Logging, Request Inspector & Analytics](#5.3)

---

# Page: Database Layer & Migrations

# Database Layer & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bin/cli/runtime/sqliteRuntime.mjs](bin/cli/runtime/sqliteRuntime.mjs)
- [changelog.d/fixes/17998-call-log-pipeline-setting-reader.md](changelog.d/fixes/17998-call-log-pipeline-setting-reader.md)
- [changelog.d/fixes/19021-cch-sign-billing-line-only.md](changelog.d/fixes/19021-cch-sign-billing-line-only.md)
- [changelog.d/fixes/19106-encryption-env-parse-keep-padding.md](changelog.d/fixes/19106-encryption-env-parse-keep-padding.md)
- [changelog.d/fixes/19115-batched-retention-delete-call-logs-usage-history.md](changelog.d/fixes/19115-batched-retention-delete-call-logs-usage-history.md)
- [changelog.d/fixes/19237-runner-signal-test-detection.md](changelog.d/fixes/19237-runner-signal-test-detection.md)
- [changelog.d/fixes/19502-key-store-probe.md](changelog.d/fixes/19502-key-store-probe.md)
- [changelog.d/maintenance/19457-semantic-cache-flag-cache.md](changelog.d/maintenance/19457-semantic-cache-flag-cache.md)
- [config/quality/install-upgrade-allowlist.json](config/quality/install-upgrade-allowlist.json)
- [docs/changelog/fragments/14268.md](docs/changelog/fragments/14268.md)
- [docs/ops/MONITORING_GUIDE.md](docs/ops/MONITORING_GUIDE.md)
- [open-sse/mcp-server/__tests__/audit.test.ts](open-sse/mcp-server/__tests__/audit.test.ts)
- [open-sse/mcp-server/__tests__/httpAuthContext.test.ts](open-sse/mcp-server/__tests__/httpAuthContext.test.ts)
- [open-sse/mcp-server/audit.ts](open-sse/mcp-server/audit.ts)
- [open-sse/services/ccBridgeTransforms.ts](open-sse/services/ccBridgeTransforms.ts)
- [open-sse/services/claudeCodeCCH.ts](open-sse/services/claudeCodeCCH.ts)
- [open-sse/services/claudeCodeFingerprint.ts](open-sse/services/claudeCodeFingerprint.ts)
- [open-sse/services/claudeCodeObfuscation.ts](open-sse/services/claudeCodeObfuscation.ts)
- [open-sse/services/credentialGate.ts](open-sse/services/credentialGate.ts)
- [open-sse/services/systemTransforms.ts](open-sse/services/systemTransforms.ts)
- [scripts/build/bootstrap-env.mjs](scripts/build/bootstrap-env.mjs)
- [scripts/check/check-install-upgrade.mjs](scripts/check/check-install-upgrade.mjs)
- [scripts/check/check-pack-boot.mjs](scripts/check/check-pack-boot.mjs)
- [scripts/dev/sync-env.mjs](scripts/dev/sync-env.mjs)
- [src/app/(dashboard)/dashboard/settings/appearance/page.tsx](src/app/(dashboard)/dashboard/settings/appearance/page.tsx)
- [src/app/(dashboard)/dashboard/settings/components/AccountEmailVisibilitySetting.tsx](src/app/(dashboard)/dashboard/settings/components/AccountEmailVisibilitySetting.tsx)
- [src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx](src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx)
- [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx](src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx)
- [src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx](src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx)
- [src/app/(dashboard)/dashboard/settings/components/systemTransformsHermesDefaults.ts](src/app/(dashboard)/dashboard/settings/components/systemTransformsHermesDefaults.ts)
- [src/app/api/logs/detail/route.ts](src/app/api/logs/detail/route.ts)
- [src/app/api/monitoring/health/route.ts](src/app/api/monitoring/health/route.ts)
- [src/app/api/providers/[id]/test/connectionTestHealth.ts](src/app/api/providers/[id]/test/connectionTestHealth.ts)
- [src/app/api/settings/database/route.ts](src/app/api/settings/database/route.ts)
- [src/app/api/settings/purge-usage-history/route.ts](src/app/api/settings/purge-usage-history/route.ts)
- [src/app/api/settings/route.ts](src/app/api/settings/route.ts)
- [src/instrumentation-node.ts](src/instrumentation-node.ts)
- [src/lib/config/runtimeSettings.ts](src/lib/config/runtimeSettings.ts)
- [src/lib/credentialHealth/cache.ts](src/lib/credentialHealth/cache.ts)
- [src/lib/dataPaths.ts](src/lib/dataPaths.ts)
- [src/lib/db/adapters/bunSqliteAdapter.ts](src/lib/db/adapters/bunSqliteAdapter.ts)
- [src/lib/db/adapters/driverFactory.ts](src/lib/db/adapters/driverFactory.ts)
- [src/lib/db/adapters/nodeSqliteShared.ts](src/lib/db/adapters/nodeSqliteShared.ts)
- [src/lib/db/adapters/runtimeRequire.ts](src/lib/db/adapters/runtimeRequire.ts)
- [src/lib/db/adapters/sqljsAdapter.ts](src/lib/db/adapters/sqljsAdapter.ts)
- [src/lib/db/booleanSetting.ts](src/lib/db/booleanSetting.ts)
- [src/lib/db/cleanup.ts](src/lib/db/cleanup.ts)
- [src/lib/db/cleanup/usagePurge.ts](src/lib/db/cleanup/usagePurge.ts)
- [src/lib/db/core.ts](src/lib/db/core.ts)
- [src/lib/db/databaseSettings.ts](src/lib/db/databaseSettings.ts)
- [src/lib/db/detailedLogs.ts](src/lib/db/detailedLogs.ts)
- [src/lib/db/encryption.ts](src/lib/db/encryption.ts)
- [src/lib/db/migrationRunner.ts](src/lib/db/migrationRunner.ts)
- [src/lib/db/omp.ts](src/lib/db/omp.ts)
- [src/lib/db/reclaimFreedPages.ts](src/lib/db/reclaimFreedPages.ts)
- [src/lib/db/settings.ts](src/lib/db/settings.ts)
- [src/lib/db/vacuumScheduler.ts](src/lib/db/vacuumScheduler.ts)
- [src/lib/monitoring/observability.ts](src/lib/monitoring/observability.ts)
- [src/lib/usage/providerDisplayNames.ts](src/lib/usage/providerDisplayNames.ts)
- [src/shared/utils/testProcess.ts](src/shared/utils/testProcess.ts)
- [src/shared/validation/settingsSchemas.ts](src/shared/validation/settingsSchemas.ts)
- [src/types/databaseSettings.ts](src/types/databaseSettings.ts)
- [tests/integration/integration-wiring.test.ts](tests/integration/integration-wiring.test.ts)
- [tests/integration/monitoring-health-cache.test.ts](tests/integration/monitoring-health-cache.test.ts)
- [tests/unit/8350-hermes-oauth-usage-400.test.ts](tests/unit/8350-hermes-oauth-usage-400.test.ts)
- [tests/unit/authz-bypass-globalthis-13995.test.ts](tests/unit/authz-bypass-globalthis-13995.test.ts)
- [tests/unit/bootstrap-env-inline-comment.test.ts](tests/unit/bootstrap-env-inline-comment.test.ts)
- [tests/unit/bootstrap-env.test.ts](tests/unit/bootstrap-env.test.ts)
- [tests/unit/call-log-pipeline-setting-17998.test.ts](tests/unit/call-log-pipeline-setting-17998.test.ts)
- [tests/unit/cch-signs-billing-header-only.test.ts](tests/unit/cch-signs-billing-header-only.test.ts)
- [tests/unit/chatcore-cache-policy.test.ts](tests/unit/chatcore-cache-policy.test.ts)
- [tests/unit/chatcore-semantic-cache-enabled-flag.test.ts](tests/unit/chatcore-semantic-cache-enabled-flag.test.ts)
- [tests/unit/check-install-upgrade-convergence.test.ts](tests/unit/check-install-upgrade-convergence.test.ts)
- [tests/unit/check-pack-boot.test.ts](tests/unit/check-pack-boot.test.ts)
- [tests/unit/claude-code-obfuscation.test.ts](tests/unit/claude-code-obfuscation.test.ts)
- [tests/unit/claude-code-rendering-fixes.test.ts](tests/unit/claude-code-rendering-fixes.test.ts)
- [tests/unit/cleanup-column-fix.test.mjs](tests/unit/cleanup-column-fix.test.mjs)
- [tests/unit/cli-ipv4-first-dns-2699.test.ts](tests/unit/cli-ipv4-first-dns-2699.test.ts)
- [tests/unit/combo/protected-priority-stop-status-13439.test.ts](tests/unit/combo/protected-priority-stop-status-13439.test.ts)
- [tests/unit/connection-test-health.test.ts](tests/unit/connection-test-health.test.ts)
- [tests/unit/credential-gate-recovery.test.ts](tests/unit/credential-gate-recovery.test.ts)
- [tests/unit/database-settings-maintenance.test.ts](tests/unit/database-settings-maintenance.test.ts)
- [tests/unit/datadir-legacy-before-xdg.test.ts](tests/unit/datadir-legacy-before-xdg.test.ts)
- [tests/unit/datadir-test-context-guard-10428.test.ts](tests/unit/datadir-test-context-guard-10428.test.ts)
- [tests/unit/db-adapters/bunSqliteAdapter.test.ts](tests/unit/db-adapters/bunSqliteAdapter.test.ts)
- [tests/unit/db-adapters/driverFactory.test.ts](tests/unit/db-adapters/driverFactory.test.ts)
- [tests/unit/db-adapters/nodeSqliteShared.test.ts](tests/unit/db-adapters/nodeSqliteShared.test.ts)
- [tests/unit/db-cleanup-compression-breakdown-14268.test.ts](tests/unit/db-cleanup-compression-breakdown-14268.test.ts)
- [tests/unit/db-cleanup-conversation-nodes-12453.test.ts](tests/unit/db-cleanup-conversation-nodes-12453.test.ts)
- [tests/unit/db-core-init.test.ts](tests/unit/db-core-init.test.ts)
- [tests/unit/db-detailed-logs.test.ts](tests/unit/db-detailed-logs.test.ts)
- [tests/unit/db-driver-bundling-externals.test.ts](tests/unit/db-driver-bundling-externals.test.ts)
- [tests/unit/db-encryption.test.ts](tests/unit/db-encryption.test.ts)
- [tests/unit/db-fresh-setup-9934.test.ts](tests/unit/db-fresh-setup-9934.test.ts)
- [tests/unit/db-health-startup-deferred-flag-13717.test.ts](tests/unit/db-health-startup-deferred-flag-13717.test.ts)
- [tests/unit/db-install-upgrade-schema-parity.test.ts](tests/unit/db-install-upgrade-schema-parity.test.ts)
- [tests/unit/db-migration-missing-physical-schema.test.ts](tests/unit/db-migration-missing-physical-schema.test.ts)
- [tests/unit/db-migration-runner.test.ts](tests/unit/db-migration-runner.test.ts)
- [tests/unit/db-pre-write-snapshot-before-combo-delete.test.ts](tests/unit/db-pre-write-snapshot-before-combo-delete.test.ts)
- [tests/unit/db-pre-write-snapshot-before-mutation.test.ts](tests/unit/db-pre-write-snapshot-before-mutation.test.ts)
- [tests/unit/db-retention-batched-delete.test.ts](tests/unit/db-retention-batched-delete.test.ts)
- [tests/unit/db-settings-crud.test.ts](tests/unit/db-settings-crud.test.ts)
- [tests/unit/db-settings-routes-await-pre-write-snapshot.test.ts](tests/unit/db-settings-routes-await-pre-write-snapshot.test.ts)
- [tests/unit/db-sqljs-atomic-persist.test.ts](tests/unit/db-sqljs-atomic-persist.test.ts)
- [tests/unit/db/cleanup-reclaim-freed-pages.test.ts](tests/unit/db/cleanup-reclaim-freed-pages.test.ts)
- [tests/unit/db/vacuum-scheduler.test.ts](tests/unit/db/vacuum-scheduler.test.ts)
- [tests/unit/encryption-env-fallback-db-migration.test.ts](tests/unit/encryption-env-fallback-db-migration.test.ts)
- [tests/unit/encryption-env-fallback-parse.test.ts](tests/unit/encryption-env-fallback-parse.test.ts)
- [tests/unit/encryption-key-store-probe.test.ts](tests/unit/encryption-key-store-probe.test.ts)
- [tests/unit/fixtures/provider-connection-test-error-boundaries.fixture.ts](tests/unit/fixtures/provider-connection-test-error-boundaries.fixture.ts)
- [tests/unit/instrumentation-warm-catalog-cache.test.ts](tests/unit/instrumentation-warm-catalog-cache.test.ts)
- [tests/unit/key-store-probe-wiring.test.ts](tests/unit/key-store-probe-wiring.test.ts)
- [tests/unit/migration-safety-abort-6260.test.ts](tests/unit/migration-safety-abort-6260.test.ts)
- [tests/unit/monitoring-deep-health.test.ts](tests/unit/monitoring-deep-health.test.ts)
- [tests/unit/monitoring-health-cached-credential.test.ts](tests/unit/monitoring-health-cached-credential.test.ts)
- [tests/unit/observability-payloads.test.ts](tests/unit/observability-payloads.test.ts)
- [tests/unit/pack-boot-runtime-paths.test.ts](tests/unit/pack-boot-runtime-paths.test.ts)
- [tests/unit/provider-connection-test-key-health.test.ts](tests/unit/provider-connection-test-key-health.test.ts)
- [tests/unit/repro-compression-run-telemetry-ms.test.ts](tests/unit/repro-compression-run-telemetry-ms.test.ts)
- [tests/unit/semantic-cache-flag-cache.test.ts](tests/unit/semantic-cache-flag-cache.test.ts)
- [tests/unit/settings/background-degradation-deletions-12424.test.ts](tests/unit/settings/background-degradation-deletions-12424.test.ts)
- [tests/unit/sqljs-build-warning-8135.test.ts](tests/unit/sqljs-build-warning-8135.test.ts)
- [tests/unit/sqljs-wasm-resolution-12960.test.ts](tests/unit/sqljs-wasm-resolution-12960.test.ts)
- [tests/unit/stepfun-mono-fallback-and-sidebar-hydration-7743.test.ts](tests/unit/stepfun-mono-fallback-and-sidebar-hydration-7743.test.ts)
- [tests/unit/sync-env.test.ts](tests/unit/sync-env.test.ts)
- [tests/unit/system-prompt-runtime-hotreload.test.ts](tests/unit/system-prompt-runtime-hotreload.test.ts)
- [tests/unit/system-transforms-provider-scope.test.ts](tests/unit/system-transforms-provider-scope.test.ts)
- [tests/unit/system-transforms.test.ts](tests/unit/system-transforms.test.ts)
- [tests/unit/telemetry-auto-cleanup-6848.test.ts](tests/unit/telemetry-auto-cleanup-6848.test.ts)
- [tests/unit/test-process-detection.test.ts](tests/unit/test-process-detection.test.ts)
- [tests/unit/turbopack-runtime-boundaries-12074.test.ts](tests/unit/turbopack-runtime-boundaries-12074.test.ts)
- [tests/unit/usage-history-reset.test.ts](tests/unit/usage-history-reset.test.ts)

</details>



This page details OmniRoute's database layer, focusing on its core infrastructure, migration system, driver adapters, read caching mechanisms, schema column management, settings tables, encryption, and automated cleanup and maintenance routines. The primary underlying database engine used is SQLite.

## Core Database Infrastructure

The core database infrastructure is centralized in `src/lib/db/core.ts` [src/lib/db/core.ts:1-1843](). This module coordinates database connection lifecycles, environment detection, file permission hardening, and startup health routines.

Key components and responsibilities include:
*   **Singleton Instance**: Providing a safe, memoized singleton connection handle via `getDbInstance()` (delegated via `src/lib/db/singleton.ts`) [src/lib/db/core.ts:49]().
*   **Adapter Factory & Drivers**: Managing adapters (`SqliteAdapter`) across various runtimes (e.g., `better-sqlite3` for Node.js, `sql.js` for cloud/WASM environments) via `src/lib/db/adapters/driverFactory.ts` [src/lib/db/core.ts:7-14]().
*   **Boot Instrumentation & Recovery**: Instrumentation hooks in `src/instrumentation-node.ts` invoke `ensureDbReadyForBoot()` to initialize the database and gracefully tolerate transient `database closed` errors (`TRANSIENT_DB_CLOSED_RE`) by retrying with a fresh connection [src/instrumentation-node.ts:69-105]().
*   **Path & Phase Resolution**: Resolving persistent data paths via `DATA_DIR` and `SQLITE_FILE`, while checking `isBuildPhase` (delegated to `src/lib/buildPhase.ts`) to prevent native module destruction during Next.js compilation builds [src/lib/db/core.ts:18-116]().
*   **Maintenance & Optimization**: Triggering WAL maintenance (`startWalMaintenance`, `stopWalMaintenance`) [src/lib/db/core.ts:51-57](), health checks (`runDbHealthCheck`) [src/lib/db/core.ts:21](), managed backups (`writeManagedDbBackup`) [src/lib/db/core.ts:22](), and file permission hardening (`hardenDbFilePermissions`) [src/lib/db/core.ts:23]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["src/instrumentation-node.ts:ensureDbReadyForBoot"] --> B["src/lib/db/core.ts:ensureDbInitialized"]
        B --> C["src/lib/db/singleton.ts:getExistingDbInstance"]
        B --> D["src/lib/db/adapters/driverFactory.ts:openDatabaseAsync"]
        D --> E["src/lib/db/migrationRunner.ts:runMigrations"]
        D --> F["src/lib/db/core.ts:applyDatabaseOptimizationSettingsForDb"]
        D --> G["src/lib/db/core.ts:startWalMaintenance"]
    end
```
**Diagram: Core Database Boot & Initialization Flow**
Sources: [src/lib/db/core.ts:1-57](), [src/instrumentation-node.ts:69-105]()

## Database Migrations & Safety Checks

Versioned SQL migrations are handled by `src/lib/db/migrationRunner.ts` [src/lib/db/migrationRunner.ts:1-1253](). 

Key aspects of the migration system:
*   **Naming & Execution**: Migration files follow the pattern `NNN_description.sql` (e.g., `001_initial_schema.sql`), located via `resolveMigrationsDir()` [src/lib/db/migrationRunner.ts:53-110]().
*   **Transactionality**: Each migration file executes sequentially within a single transaction to maintain atomicity [src/lib/db/migrationRunner.ts:1-10]().
*   **Ledger Tracking**: Applied versions are tracked in the `_omniroute_migrations` table, initialized via `ensureMigrationsTable()` [src/lib/db/migrationRunner.ts:170-180]().
*   **Safety Features**:
    *   **Pre-Migration Backups**: Automatically generates a backup snapshot before executing any pending migrations [src/lib/db/migrationRunner.ts:31-34]().
    *   **Mass-Migration Detection**: Aborts startup with a `MigrationSafetyAbortError` if an existing database encounters more pending migrations than the threshold specified by `OMNIROUTE_MAX_PENDING_MIGRATIONS` (default: `50`), preventing data loss from an accidentally wiped migration ledger [src/lib/db/migrationRunner.ts:123-155]().
    *   **Memoized Aborts**: Memoizes safety aborts (`memoizedSafetyAbort`) to suppress redundant log flooding across repeated boot health checks [src/lib/db/migrationRunner.ts:160-166]().

```mermaid
graph TD
    subgraph "Migration Pipeline"
        A["src/lib/db/migrationRunner.ts:runMigrations"] --> B["src/lib/db/migrationRunner.ts:resolveMigrationsDir"]
        B --> C["src/lib/db/migrationRunner.ts:ensureMigrationsTable"]
        C --> D["src/lib/db/migrationRunner.ts:createPreMigrationBackup"]
        D --> E["src/lib/db/migrationRunner.ts:getPlausiblePendingCount"]
        E --> F{"Pending > Threshold?"}
        F -- "Yes" --> G["MigrationSafetyAbortError"]
        F -- "No" --> H["Execute SQL Transaction"]
        H --> I["Update _omniroute_migrations Table"]
    end
```
**Diagram: Migration Runner Flow**
Sources: [src/lib/db/migrationRunner.ts:53-180]()

## Read Cache & Performance

OmniRoute features an in-memory read-through TTL cache (`src/lib/db/readCache.ts`) that accelerates frequently accessed database lookups.
*   **`TTLCache<T>`**: Generic caching primitive supporting time-to-live expiration, maximum size limits, and thundering-herd protection via Promise loading.
*   **Domain Caches**: Manages specialized caches including `settingsCache`, `pricingCache`, `connectionsCache`, `rawConnectionsCache`, `connectionByIdCache`, `nodesCache`, and `lkgpCache`.
*   **Invalidation Hooks**: Caches are explicitly invalidated on mutation actions (e.g., calling `updateSettings()` or altering proxy rules clears `settingsCache`).

Sources: [src/lib/db/readCache.ts:1-413](), [src/lib/db/core.ts:44]()

## Schema Columns & Migration Helpers

The `src/lib/db/schemaColumns.ts` and `src/lib/db/migrationRunner/schemaState.ts` modules supply structural inspection utilities:
*   `hasTable(tableName)`: Checks for table existence [src/lib/db/migrationRunner/schemaState.ts:41]().
*   `hasColumn(tableName, columnName)`: Verifies if a column is present [src/lib/db/migrationRunner/schemaState.ts:39]().
*   `getTableColumns(tableName)`: Returns all column definitions for a given table [src/lib/db/core.ts:70]().
*   Schema ensure-helpers like `ensureProviderConnectionsColumns()`, `ensureUsageHistoryColumns()`, and `ensureCallLogsColumns()` safely backfill missing columns during dynamic runtime boots [src/lib/db/core.ts:63-71]().

Sources: [src/lib/db/core.ts:62-71](), [src/lib/db/migrationRunner/schemaState.ts:39-43]()

## Key Database Tables & Field Encryption

OmniRoute persists operational state across several core tables:

### `provider_connections` Table
Stores configured LLM upstream connections, authentication tokens, backoff states, and rate-limit metadata [src/lib/db/core.ts:144](). 
*   **Field-Level Encryption**: Sensitive properties like `apiKey`, `accessToken`, `refreshToken`, and `idToken` are encrypted at rest using AES-256-GCM via `src/lib/db/encryption.ts` [src/lib/db/encryption.ts:1-42]().
*   **Key Derivation**: The encryption engine uses a static salt (`STATIC_SALT = "omniroute-field-encryption-v1"`) with automatic fallback migration for legacy dynamic-salt records [src/lib/db/encryption.ts:10-41]().

### `combos` Table
Defines custom multi-model routing combinations and auto-routing scoring weights (`models_json`, strategy definitions, and auto-combo thresholds) [src/lib/db/core.ts:146]().

### `key_value` Table & Settings Namespace
A generic store (`namespace`, `key`, `value`) powering application settings (`DatabaseSettings`) managed by `src/lib/db/settings.ts` and `src/lib/db/databaseSettings.ts` [src/lib/db/settings.ts:133-172](), [src/lib/db/databaseSettings.ts:22-26]().
*   **Settings CAS Revisions**: Settings updates enforce Optimistic Concurrency Control (OCC) using revision counters (`_settingsRevision`) validated via `If-Match` HTTP headers or body attributes [src/app/api/settings/route.ts:96-112]().
*   **Validation Schemas**: Incoming updates are strictly validated through Zod schemas defined in `src/shared/validation/settingsSchemas.ts` [src/shared/validation/settingsSchemas.ts:1-168]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["src/app/api/settings/route.ts:PATCH /api/settings"] --> B["src/lib/db/settings.ts:updateSettings"]
        B --> C["src/lib/db/encryption.ts:encrypt"]
        B --> D["src/lib/db/databaseSettings.ts:updateDatabaseSettings"]
        D --> E["src/lib/db/core.ts:key_value Table"]
    end
```
**Diagram: Settings Persistence & Encryption Flow**
Sources: [src/lib/db/settings.ts:1-175](), [src/lib/db/encryption.ts:28-42](), [src/app/api/settings/route.ts:1-112]()

## Cleanup, Maintenance & Telemetry

Automated maintenance routines reside in `src/lib/db/cleanup.ts` [src/lib/db/cleanup.ts:1-1206]() to keep database sizing bounded based on user-configured retention policies (`DatabaseSettings.retention`) [src/lib/db/cleanup.ts:48-50]().

*   **Retention Workers**:
    *   `cleanupQuotaSnapshots()`: Removes outdated records from `quota_snapshots` [src/lib/db/cleanup.ts:55-81]().
    *   `cleanupCallLogs()`: Batched deletion of historical call logs from `call_logs` [src/lib/db/cleanup.ts:86-120]().
    *   `cleanupUsageHistory()`: Rolls up raw analytics into `daily_usage_summary` via `rollupUsageHistoryBeforeDate()` prior to pruning `usage_history` rows [src/lib/db/cleanup.ts:125-169]().
    *   `cleanupCompressionAnalytics()`: Prunes old compression telemetry records [src/lib/db/cleanup.ts:174-194]().
*   **Space Reclamation**: Integrates with `reclaimFreedPages()` to return unused pages to the filesystem after large purges [src/lib/db/cleanup.ts:18-23]().

Sources: [src/lib/db/cleanup.ts:1-194]()

---
Sources: [src/lib/db/core.ts:1-1843](), [src/lib/db/migrationRunner.ts:1-1253](), [src/lib/db/readCache.ts:1-413](), [src/lib/db/encryption.ts:1-165](), [src/lib/db/settings.ts:1-175](), [src/lib/db/databaseSettings.ts:1-182](), [src/lib/db/cleanup.ts:1-194](), [src/instrumentation-node.ts:1-105](), [src/app/api/settings/route.ts:1-112](), [src/shared/validation/settingsSchemas.ts:1-168]()

---

# Page: Usage Tracking, Cost & Quotas

# Usage Tracking, Cost & Quotas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19123-retire-unreported-quota-windows.md](changelog.d/fixes/19123-retire-unreported-quota-windows.md)
- [changelog.d/fixes/19131-xkiro-free-token-usage.md](changelog.d/fixes/19131-xkiro-free-token-usage.md)
- [changelog.d/fixes/19463-call-log-artifact-disk-floor.md](changelog.d/fixes/19463-call-log-artifact-disk-floor.md)
- [changelog.d/fixes/19501-analytics-long-context-aggregate.md](changelog.d/fixes/19501-analytics-long-context-aggregate.md)
- [changelog.d/fixes/quota-fetch-throttle-late-timer.md](changelog.d/fixes/quota-fetch-throttle-late-timer.md)
- [changelog.d/maintenance/19463-team-usage-pricing-memo.md](changelog.d/maintenance/19463-team-usage-pricing-memo.md)
- [open-sse/handlers/chatCore/clientUsageBuffer.ts](open-sse/handlers/chatCore/clientUsageBuffer.ts)
- [open-sse/handlers/usageExtractor.ts](open-sse/handlers/usageExtractor.ts)
- [open-sse/services/__tests__/antigravity-quota-family.test.ts](open-sse/services/__tests__/antigravity-quota-family.test.ts)
- [open-sse/services/antigravityQuotaFamily.ts](open-sse/services/antigravityQuotaFamily.ts)
- [open-sse/services/codexAccount/types.ts](open-sse/services/codexAccount/types.ts)
- [open-sse/services/codexUsageQuotas.ts](open-sse/services/codexUsageQuotas.ts)
- [open-sse/services/combo/quotaExhaustionCutoff.ts](open-sse/services/combo/quotaExhaustionCutoff.ts)
- [open-sse/services/combo/quotaStrategies.ts](open-sse/services/combo/quotaStrategies.ts)
- [open-sse/services/errorClassifier.ts](open-sse/services/errorClassifier.ts)
- [open-sse/services/quotaFetchThrottle.ts](open-sse/services/quotaFetchThrottle.ts)
- [open-sse/services/quotaPreflight.ts](open-sse/services/quotaPreflight.ts)
- [open-sse/services/quotaTrackersBatch.ts](open-sse/services/quotaTrackersBatch.ts)
- [open-sse/services/usage.ts](open-sse/services/usage.ts)
- [open-sse/services/usage/claudeQuota.ts](open-sse/services/usage/claudeQuota.ts)
- [open-sse/services/usage/codex.ts](open-sse/services/usage/codex.ts)
- [open-sse/services/usage/fetcherProviders.ts](open-sse/services/usage/fetcherProviders.ts)
- [open-sse/services/usage/supportedProviders.ts](open-sse/services/usage/supportedProviders.ts)
- [open-sse/services/usage/xkiro.ts](open-sse/services/usage/xkiro.ts)
- [open-sse/utils/requestLogger.ts](open-sse/utils/requestLogger.ts)
- [open-sse/utils/usageTracking.ts](open-sse/utils/usageTracking.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCard.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCard.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCardGrid.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCardGrid.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/constants.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/constants.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/parts/QuotaCardExpanded.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/parts/QuotaCardExpanded.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/useCodexResetCreditRedemption.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/useCodexResetCreditRedemption.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx)
- [src/app/api/usage/codex-reset-credit/route.ts](src/app/api/usage/codex-reset-credit/route.ts)
- [src/app/api/v1/messages/count_tokens/route.ts](src/app/api/v1/messages/count_tokens/route.ts)
- [src/domain/quotaCache.ts](src/domain/quotaCache.ts)
- [src/domain/quotaCacheState.ts](src/domain/quotaCacheState.ts)
- [src/domain/quotaSnapshotPersistence.ts](src/domain/quotaSnapshotPersistence.ts)
- [src/lib/db/providerLimits.ts](src/lib/db/providerLimits.ts)
- [src/lib/db/providers/codexAccountRecovery.ts](src/lib/db/providers/codexAccountRecovery.ts)
- [src/lib/db/providers/providerSpecificData.ts](src/lib/db/providers/providerSpecificData.ts)
- [src/lib/logEnv.ts](src/lib/logEnv.ts)
- [src/lib/logPayloads.ts](src/lib/logPayloads.ts)
- [src/lib/providers/codexQuotaDisplay.ts](src/lib/providers/codexQuotaDisplay.ts)
- [src/lib/providers/codexQuotaFiltering.ts](src/lib/providers/codexQuotaFiltering.ts)
- [src/lib/usage/analyticsPricing.ts](src/lib/usage/analyticsPricing.ts)
- [src/lib/usage/callLogArtifacts.ts](src/lib/usage/callLogArtifacts.ts)
- [src/lib/usage/costCalculator.ts](src/lib/usage/costCalculator.ts)
- [src/lib/usage/fetcher.ts](src/lib/usage/fetcher.ts)
- [src/lib/usage/providerLimits.ts](src/lib/usage/providerLimits.ts)
- [src/lib/usage/providerLimitsCache.ts](src/lib/usage/providerLimitsCache.ts)
- [src/lib/usage/teamUsageLimits.ts](src/lib/usage/teamUsageLimits.ts)
- [src/lib/usage/tokenAccounting.ts](src/lib/usage/tokenAccounting.ts)
- [src/sse/services/authTerminalStatus.ts](src/sse/services/authTerminalStatus.ts)
- [tests/unit/195-antigravity-tiered-quota-canonicalization.test.ts](tests/unit/195-antigravity-tiered-quota-canonicalization.test.ts)
- [tests/unit/8331-usage-buffer-inflation.test.ts](tests/unit/8331-usage-buffer-inflation.test.ts)
- [tests/unit/antigravity-quota-skipping.test.ts](tests/unit/antigravity-quota-skipping.test.ts)
- [tests/unit/auth-antigravity-account-retry-v2.test.ts](tests/unit/auth-antigravity-account-retry-v2.test.ts)
- [tests/unit/bailian-quota-fetcher.test.ts](tests/unit/bailian-quota-fetcher.test.ts)
- [tests/unit/cache-read-cost-13746.test.ts](tests/unit/cache-read-cost-13746.test.ts)
- [tests/unit/call-log-artifact-disk-floor.test.ts](tests/unit/call-log-artifact-disk-floor.test.ts)
- [tests/unit/call-log-cap.test.ts](tests/unit/call-log-cap.test.ts)
- [tests/unit/chatcore-client-usage-buffer.test.ts](tests/unit/chatcore-client-usage-buffer.test.ts)
- [tests/unit/claude-fable-usage.test.ts](tests/unit/claude-fable-usage.test.ts)
- [tests/unit/claude-scoped-quota-auth.test.ts](tests/unit/claude-scoped-quota-auth.test.ts)
- [tests/unit/codex-quota-optout.test.ts](tests/unit/codex-quota-optout.test.ts)
- [tests/unit/codex-usage-quotas-latent-window.test.ts](tests/unit/codex-usage-quotas-latent-window.test.ts)
- [tests/unit/codex-usage-status-throttle-15172.test.ts](tests/unit/codex-usage-status-throttle-15172.test.ts)
- [tests/unit/codex-usage-windows.test.ts](tests/unit/codex-usage-windows.test.ts)
- [tests/unit/combo/reset-window-strategy-9330.test.ts](tests/unit/combo/reset-window-strategy-9330.test.ts)
- [tests/unit/error-classifier.test.ts](tests/unit/error-classifier.test.ts)
- [tests/unit/errorClassifier-noauth-403-6315.test.ts](tests/unit/errorClassifier-noauth-403-6315.test.ts)
- [tests/unit/fable-quota-rendering.test.tsx](tests/unit/fable-quota-rendering.test.tsx)
- [tests/unit/issue-17297-cache-read-zero-compat.test.ts](tests/unit/issue-17297-cache-read-zero-compat.test.ts)
- [tests/unit/messages-count-tokens-route.test.ts](tests/unit/messages-count-tokens-route.test.ts)
- [tests/unit/messages-count-tokens-zero-15763.test.ts](tests/unit/messages-count-tokens-zero-15763.test.ts)
- [tests/unit/model-not-found-must-not-poison-credential.test.ts](tests/unit/model-not-found-must-not-poison-credential.test.ts)
- [tests/unit/openai-to-claude-reasoning-usage-4536.test.ts](tests/unit/openai-to-claude-reasoning-usage-4536.test.ts)
- [tests/unit/provider-limits-recovery.test.ts](tests/unit/provider-limits-recovery.test.ts)
- [tests/unit/provider-limits-ui.test.ts](tests/unit/provider-limits-ui.test.ts)
- [tests/unit/quota-availability-integration.test.tsx](tests/unit/quota-availability-integration.test.tsx)
- [tests/unit/quota-card-expanded-loading-placeholder.test.ts](tests/unit/quota-card-expanded-loading-placeholder.test.ts)
- [tests/unit/quota-card-grid-horizontal-layout.test.ts](tests/unit/quota-card-grid-horizontal-layout.test.ts)
- [tests/unit/quota-card-grid-mobile-7072.test.ts](tests/unit/quota-card-grid-mobile-7072.test.ts)
- [tests/unit/quota-fetch-throttle-6009.test.ts](tests/unit/quota-fetch-throttle-6009.test.ts)
- [tests/unit/quota-healthy-override-14359.test.ts](tests/unit/quota-healthy-override-14359.test.ts)
- [tests/unit/quota-park-cap-14359.test.ts](tests/unit/quota-park-cap-14359.test.ts)
- [tests/unit/quota-preflight-healthy-override-14359.test.ts](tests/unit/quota-preflight-healthy-override-14359.test.ts)
- [tests/unit/quota-upstream-layouts.test.tsx](tests/unit/quota-upstream-layouts.test.tsx)
- [tests/unit/qwen-token-plan-quota-fetcher.test.ts](tests/unit/qwen-token-plan-quota-fetcher.test.ts)
- [tests/unit/request-log-payloads.test.ts](tests/unit/request-log-payloads.test.ts)
- [tests/unit/request-logger-bounded-clone.test.ts](tests/unit/request-logger-bounded-clone.test.ts)
- [tests/unit/request-logger-header-mask-apikey-13273.test.ts](tests/unit/request-logger-header-mask-apikey-13273.test.ts)
- [tests/unit/stream-impossible-input-usage.test.ts](tests/unit/stream-impossible-input-usage.test.ts)
- [tests/unit/stream-passthrough-usage-estimation.test.ts](tests/unit/stream-passthrough-usage-estimation.test.ts)
- [tests/unit/usage-analytics-long-context-cost.test.ts](tests/unit/usage-analytics-long-context-cost.test.ts)
- [tests/unit/usage-extractor.test.ts](tests/unit/usage-extractor.test.ts)
- [tests/unit/usage-service-hardening.test.ts](tests/unit/usage-service-hardening.test.ts)
- [tests/unit/usage-token-buffer.test.ts](tests/unit/usage-token-buffer.test.ts)
- [tests/unit/usage/xkiro-usage.test.ts](tests/unit/usage/xkiro-usage.test.ts)
- [tests/unit/xai-exact-cost-2453.test.ts](tests/unit/xai-exact-cost-2453.test.ts)

</details>



## Purpose and scope

This page describes how OmniRoute fetches provider usage, normalizes request token accounting, calculates estimated or provider-reported cost, records usage history, presents provider limits, and maintains quota state. The supplied implementation shows a provider-fetcher dispatcher, a request-usage extraction path, a pricing calculator, and quota cache and UI components. [open-sse/services/usage.ts:1-10]() [open-sse/utils/usageTracking.ts:1-15]() [src/lib/usage/costCalculator.ts:1-14]() [src/domain/quotaCache.ts:1-16]()

Sources: `open-sse/services/usage.ts`, `open-sse/utils/usageTracking.ts`, `src/lib/usage/costCalculator.ts`, `src/domain/quotaCache.ts`

## Usage Service

The provider usage service is an orchestration layer: it maps a provider connection to a provider-specific fetcher, while the fetcher and parser logic lives in separate files under `open-sse/services/usage/`. Consumers use `getUsageForProvider` and `USAGE_FETCHER_PROVIDERS`; the latter is re-exported from the dispatcher and is documented there as the provider-fetcher registration source of truth. [open-sse/services/usage.ts:1-10] [open-sse/services/usage.ts:116-127]()

### Implementation Details

`getUsageForProvider(connection, options)` accepts a connection containing fields such as `provider`, `accessToken`, `apiKey`, `providerSpecificData`, `projectId`, and `email`. Its options include `forceRefresh` and `includePlan`. [open-sse/services/usage.ts:105-114] [open-sse/services/usage.ts:129-138]()

Before the provider-name dispatch, the function applies connection-specific routing for Kimi Coding and Moonshot Open Platform. Those checks use `isKimiCodingConnection` and `isMoonshotOpenPlatformConnection`, then call their corresponding fetchers. [open-sse/services/usage.ts:74-77] [open-sse/services/usage.ts:134-146]()

The dispatcher imports a broad set of provider fetchers, including GitHub, Antigravity, Claude, Codex, Cursor, Kiro, OpenRouter, and OpenAI-compatible usage implementations. Provider-specific behavior is delegated to those modules rather than consolidated in the dispatcher. [open-sse/services/usage.ts:19-103]()

The `USAGE_FETCHER_PROVIDERS` registration list is maintained in `open-sse/services/usage/fetcherProviders.ts` and re-exported from the dispatcher. The dispatcher comments identify `genericQuotaFetcher.ts` and the provider-plugin manifest as consumers of that registration information. [open-sse/services/usage.ts:116-127]()

### Data Flow

1. A caller supplies a provider connection and optional refresh/plan options to `getUsageForProvider`. [open-sse/services/usage.ts:129-138]()
2. The dispatcher handles special connection families, such as Kimi Coding and Moonshot Open Platform, before the provider-name dispatch. [open-sse/services/usage.ts:140-146]()
3. The selected provider fetcher obtains and parses provider-specific usage data; the provider fetcher modules are imported as leaves by the dispatcher. [open-sse/services/usage.ts:19-103]()
4. The service returns the fetcher result to its caller. Provider-specific results may include quota data and plan information; the exact fields depend on the provider fetcher. [open-sse/services/usage.ts:129-138]()

### Usage Service: Natural-Language Concepts and Code Entities

**Diagram: Provider usage request mapped to dispatcher entities**

```mermaid
flowchart TD
    Caller["Usage consumer"] --> Dispatcher["getUsageForProvider"]
    Dispatcher --> SpecialCase["isKimiCodingConnection"]
    Dispatcher --> MoonshotCase["isMoonshotOpenPlatformConnection"]
    Dispatcher --> ProviderLeaves["Provider-specific usage fetchers"]
    Dispatcher --> Registry["USAGE_FETCHER_PROVIDERS"]
    SpecialCase --> KimiFetcher["getKimiUsage"]
    MoonshotCase --> MoonshotFetcher["getMoonshotOpenPlatformUsage"]
    ProviderLeaves --> UsageResult["Provider usage result"]
    KimiFetcher --> UsageResult
    MoonshotFetcher --> UsageResult
```

Sources: `open-sse/services/usage.ts:19-27`, `open-sse/services/usage.ts:74-77`, `open-sse/services/usage.ts:105-146`

Sources: `open-sse/services/usage.ts`

## Token Accounting

Token accounting accepts usage objects from multiple provider wire formats and normalizes the fields needed for logging and cost calculation. `UsageLike` includes aliases for input and output tokens, cache reads and writes, reasoning tokens, provider-reported costs, and Gemini-style token counts. [open-sse/utils/usageTracking.ts:20-70]()

### Implementation Details

`extractUsageFromResponse(responseBody, provider)` handles non-streaming response usage in `open-sse/handlers/usageExtractor.ts`. For OpenAI-shaped usage it reads prompt and completion counts, cache token details, reasoning token details, and available provider-reported cost fields. It preserves exact xAI `cost_in_usd_ticks`, provider credits, and OpenRouter’s normalized `cost_usd` when present. [open-sse/handlers/usageExtractor.ts:32-96]()

For Anthropic Messages-shaped usage, the extractor combines `input_tokens`, cache-read tokens, and cache-creation tokens to derive prompt usage. It also maps output tokens and, when reported, reasoning or thinking tokens. [open-sse/handlers/usageExtractor.ts:99-137]()

`usageTracking.ts` defines a configurable context-window safety buffer. `USAGE_TOKEN_BUFFER` takes precedence over the cached settings value; otherwise the default is 2,000 tokens. Settings are read asynchronously, and `getBufferTokens` returns the current cached value rather than blocking the hot path for the database read. [open-sse/utils/usageTracking.ts:95-144]()

The module explicitly separates context-budget headroom from client-visible and metered token fields: the safety margin is represented through `context_budget_*` fields so that it is not confused with reported usage. [open-sse/utils/usageTracking.ts:182-191]()

The usage-tracking module imports `appendRequestLog` for persistence and token-accounting helpers such as `getLoggedInputTokens`, `getLoggedOutputTokens`, and `getPromptCacheReadTokens`. [open-sse/utils/usageTracking.ts:5-15]()

### Token Types Tracked

| Usage field | Meaning in the accounting path |
|---|---|
| `input_tokens`, `prompt_tokens` | Input token aliases accepted from provider usage. [open-sse/utils/usageTracking.ts:35-43]() |
| `output_tokens`, `completion_tokens` | Output token aliases accepted from provider usage. [open-sse/utils/usageTracking.ts:35-43]() |
| `cached_tokens`, `cache_read_input_tokens` | Cache-read usage fields. [open-sse/utils/usageTracking.ts:42-52]() |
| `cache_creation_input_tokens`, `cache_write_tokens` | Cache-write or cache-creation usage fields. [open-sse/utils/usageTracking.ts:49-54]() |
| `reasoning_tokens`, `thoughtsTokenCount` | Reasoning/thinking usage fields. [open-sse/utils/usageTracking.ts:24-27] [open-sse/utils/usageTracking.ts:54-63]() |
| `cost_in_usd_ticks`, `cost_usd`, `provider_credits` | Provider-reported cost or credit measurements. [open-sse/utils/usageTracking.ts:43-48]() |
| `context_budget_*` | Context headroom fields, kept distinct from client-visible metering. [open-sse/utils/usageTracking.ts:61-64] [open-sse/utils/usageTracking.ts:182-191]() |

### Token Accounting Data Flow

**Diagram: Response usage mapped to accounting functions**

```mermaid
flowchart TD
    Response["Provider response body"] --> Extractor["extractUsageFromResponse"]
    Extractor --> FormatBranch["OpenAI-shaped or Anthropic Messages usage"]
    FormatBranch --> Normalized["Normalized token and cost fields"]
    Normalized --> Buffer["getBufferTokens"]
    Buffer --> ContextBudget["context_budget_* fields"]
    Normalized --> Logging["appendRequestLog"]
    Logging --> History["Usage persistence"]
```

Sources: `open-sse/handlers/usageExtractor.ts:32-137`, `open-sse/utils/usageTracking.ts:5-15`, `open-sse/utils/usageTracking.ts:95-164`, `open-sse/utils/usageTracking.ts:182-191`

Sources: `open-sse/utils/usageTracking.ts`, `open-sse/handlers/usageExtractor.ts`

## Cost Calculator

`src/lib/usage/costCalculator.ts` is a pure cost-calculation module: its module documentation describes pricing as being fetched from `localDb`, with no database interaction inside the calculator itself. It supports exact provider-reported cost and token-based calculation paths. [src/lib/usage/costCalculator.ts:1-14]()

### Implementation Details

`normalizeModelName(model)` strips provider path prefixes by selecting the final path segment. This allows model identifiers with provider or account prefixes to be matched against pricing keys. [src/lib/usage/costCalculator.ts:16-29]()

`getPricingLookupModels(provider, model)` produces candidate model IDs in lookup order. It tries the given model and normalized model name, then applies provider-specific fallbacks: Codex effort suffix handling for Codex providers, or Claude effort-variant base-model resolution for other providers. [src/lib/usage/costCalculator.ts:118-164]()

`resolvePricingRow(provider, model)` looks up pricing through `getPricingForModel`, trying the generated candidates in order. [src/lib/usage/costCalculator.ts:166-169]()

`extractExactCostUsd` prioritizes `cost_in_usd_ticks`, converting ticks to USD using `USD_TICKS_PER_DOLLAR`, and then accepts normalized `cost_usd`. If neither exact value is present, it returns `null`, leaving the caller to use pricing-based calculation. [src/lib/usage/costCalculator.ts:53-64] [src/lib/usage/costCalculator.ts:96-112]()

`CostCalculationOptions` includes `flatRateAsZero`, an opt-in for returning zero for flat-rate providers on display or analytics surfaces, and `aggregatedTokens`, which avoids applying per-request long-context pricing thresholds to summed token counts. [src/lib/usage/costCalculator.ts:31-51]()

### Cost Calculation Data Flow

**Diagram: Pricing candidates and exact-cost preference**

```mermaid
flowchart TD
    Usage["Normalized token usage"] --> Cost["Cost calculation"]
    Usage --> Exact["extractExactCostUsd"]
    Exact --> ExactPresent{"Exact cost present"}
    ExactPresent -->|"Yes"| ExactUsd["Provider-reported USD cost"]
    ExactPresent -->|"No"| Lookup["getPricingLookupModels"]
    Lookup --> Normalize["normalizeModelName"]
    Lookup --> Codex["Codex effort pricing keys"]
    Lookup --> Claude["Claude effort base model"]
    Normalize --> Pricing["resolvePricingRow"]
    Codex --> Pricing
    Claude --> Pricing
    Pricing --> ModelPricing["getPricingForModel"]
    ModelPricing --> Estimate["Token-based cost estimate"]
```

Sources: `src/lib/usage/costCalculator.ts:16-29`, `src/lib/usage/costCalculator.ts:53-64`, `src/lib/usage/costCalculator.ts:96-169`

Sources: `src/lib/usage/costCalculator.ts`

## Usage History

Usage history and request inspection are supported by pending-request and logging interfaces. The request logger imports `getPendingById` and `updatePendingRequestStreamChunksById` from `src/lib/usage/usageHistory`, tying pipeline capture to the pending usage-history record. [open-sse/utils/requestLogger.ts:1-1]()

### Request Logging and Stream Capture

`RequestPipelinePayloads` describes optional captured stages including the client request, route decision, OpenAI request, provider request and response, client response, errors, tool-loop legs, and provider/OpenAI/client stream chunks. [open-sse/utils/requestLogger.ts:20-34]()

`RequestLoggerOptions` can associate captured data with a request ID, model, provider, and connection ID, and can configure whether logging and stream chunk capture are enabled. [open-sse/utils/requestLogger.ts:63-72]()

The request logger masks sensitive headers and redacts secrets in captured URLs before storing them. It deliberately leaves `x-ratelimit-*` headers visible, while masking credentials and other sensitive headers. [open-sse/utils/requestLogger.ts:92-159]()

The file also bounds stream capture and logging payload size through configured limits, including stream chunk byte and item limits and shared log-payload limits. [open-sse/utils/requestLogger.ts:74-90]()

### Usage History: Natural-Language Concepts and Code Entities

**Diagram: Request-inspection capture connected to pending usage history**

```mermaid
flowchart LR
    Pipeline["Request pipeline"] --> Logger["RequestLogger"]
    Logger --> Payloads["RequestPipelinePayloads"]
    Logger --> Pending["getPendingById"]
    Logger --> Chunks["updatePendingRequestStreamChunksById"]
    Payloads --> Capture["routeDecision / providerRequest / providerResponse"]
    Chunks --> StreamCapture["provider / openai / client streamChunks"]
    Capture --> Inspect["Request inspection data"]
    StreamCapture --> Inspect
```

Sources: `open-sse/utils/requestLogger.ts:1-1`, `open-sse/utils/requestLogger.ts:20-34`, `open-sse/utils/requestLogger.ts:36-72`

Sources: `open-sse/utils/requestLogger.ts`

## Provider Limits UI

The Provider Limits UI is implemented under `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/`. Its main component coordinates connection loading, quota requests, filters, visibility, layout, and quota-card rendering. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:1-63]()

### Implementation Details

The `requestQuota(connectionId)` helper requests `/api/usage/${connectionId}`. It treats a 404 as not found, handles 401 responses with a re-authentication message, and raises an error for other unsuccessful responses. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:146-159]()

Quota display and filtering are supported by utilities imported from `utils.tsx`, including `parseQuotaData`, `formatQuotaLabel`, `formatCountdown`, `normalizePlanTier`, `calculatePercentage`, and `quotaStatusLevel`. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:6-17]()

`quotaParsing.ts` normalizes quota entries and can correct stale usage values after a reset window: when a reset time has passed and usage remains recorded, it returns zero used and, when a total is known, 100% remaining. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts:102-147]()

Quota sorting recognizes session, weekly, and monthly rolling windows. `quotaWindowRank` infers a rank from the quota name; `hasCanonicalWindowOrder` detects lists with multiple recognized ranks; and `sortQuotasByWindow` sorts recognized windows while retaining the relative order of otherwise unrecognized entries. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts:26-91]()

The UI filters include provider, tier, purchase type, status, and environment. Purchase types distinguish API-key connections from OAuth free and subscription connections. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:72-96] [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:169-179]()

The component bounds first-paint requests with a 20-second timeout and sets a minimum fetch interval of 30 seconds. It also includes an Antigravity-specific condition for automatic quota refresh when cached Gemini quota data is present. [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:65-77] [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:98-123]()

### Provider Limits UI Data Flow

**Diagram: Dashboard quota request mapped to UI entities**

```mermaid
flowchart TD
    Page["ProviderLimits index.tsx"] --> Connections["fetchDashboardConnections"]
    Page --> Request["requestQuota"]
    Request --> Endpoint["GET /api/usage/{connectionId}"]
    Endpoint --> UsageData["Quota response data"]
    UsageData --> Parse["parseQuotaData"]
    Parse --> Normalize["quotaParsing.ts normalization"]
    Normalize --> Format["formatQuotaLabel / formatCountdown"]
    Format --> Cards["QuotaCardGrid"]
    Page --> Filters["Provider / tier / status / environment filters"]
    Filters --> Cards
```

Sources: `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:6-63`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:146-179`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx:1-2`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts:102-157`

Sources: `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts`

## Quota Snapshots

Quota state is maintained in an in-memory cache keyed by connection ID and is populated by the dashboard usage endpoint and by 429 responses that mark an account exhausted. The cache module describes periodic background refresh and separate refresh behavior for active and exhausted accounts. [src/domain/quotaCache.ts:1-16]()

### Implementation Details

`src/lib/usage/providerLimits.ts` coordinates provider limit refreshes. It imports `getUsageForProvider`, provider-limit cache accessors, quota-cache updates, usage-event handling, quota normalization and sanitization, and connection/proxy helpers. [src/lib/usage/providerLimits.ts:10-67]()

`scheduleProviderLimitsPostUsageRefresh(connectionId)` deduplicates pending refreshes per connection, waits for a configurable delay (default 5 seconds), and then calls `fetchAndPersistProviderLimits` with scheduled-refresh options. [src/lib/usage/providerLimits.ts:149-174]()

The provider-limit coordinator imports `getProviderLimitsCache`, `setProviderLimitsCache`, and batch cache operations from `src/lib/db/providerLimits.ts`; it also imports `setQuotaCache` to update domain quota state. [src/lib/usage/providerLimits.ts:18-25]()

`quotaCache.ts` imports snapshot persistence helpers, snapshot retrieval, quota cleanup, and quota-window policy utilities. It exports `markQuotaHealthy` and `quotaSnapshotChanged` while keeping other cache state and snapshot helpers in internal modules. [src/domain/quotaCache.ts:33-40] [src/domain/quotaCache.ts:75-85]()

Quota exhaustion considers only quota entries that report a fraction; informational or unknown windows do not exhaust an account. An account is considered exhausted when every included entry has no remaining percentage. [src/domain/quotaCache.ts:145-151]()

### Quota Snapshot Data Flow

**Diagram: Provider refresh and quota cache entities**

```mermaid
flowchart TD
    UsageEvent["onUsageRecorded"] --> Schedule["scheduleProviderLimitsPostUsageRefresh"]
    Schedule --> Persist["fetchAndPersistProviderLimits"]
    Persist --> Fetch["getUsageForProvider"]
    Fetch --> ProviderUsage["Provider-specific usage fetcher"]
    ProviderUsage --> Normalize["normalizeUsageQuotasForProvider"]
    Normalize --> PersistedCache["setProviderLimitsCache"]
    PersistedCache --> QuotaCache["setQuotaCache"]
    QuotaCache --> Snapshot["persistQuotaWindowSnapshots"]
    Snapshot --> SnapshotRead["getLatestQuotaSnapshotsForConnection"]
    SnapshotRead --> Dashboard["Provider Limits UI"]
```

Sources: `src/lib/usage/providerLimits.ts:18-25`, `src/lib/usage/providerLimits.ts:42-67`, `src/lib/usage/providerLimits.ts:149-174`, `src/domain/quotaCache.ts:33-40`, `src/domain/quotaCache.ts:75-85`

Sources: `src/lib/usage/providerLimits.ts`, `src/domain/quotaCache.ts`

## Semantic Cache Accounting

Semantic cache accounting is part of the usage and cost picture because cache hits can avoid upstream requests and their associated token consumption. The page’s semantic-cache implementation details are sourced from the semantic-cache and chat-core accounting modules. [src/lib/semanticCache.ts:43-79] [open-sse/handlers/chatCore/semanticCache.ts:99-103]()

### Implementation Details

`ensureCacheMetricsTable` initializes the cache-metrics table, and `incrementMetric` updates metric values. The listed metrics include hits, misses, and tokens saved. [src/lib/semanticCache.ts:43-67]()

On a semantic cache hit, the chat-core semantic-cache path increments the hit count and records the cached response’s prompt-token savings. On a miss, it increments the miss count. [open-sse/handlers/chatCore/semanticCache.ts:99-103]()

`getMetricValue` reads a metric value for cache statistics. The semantic-cache module also exposes an in-memory LRU cache and its statistics. [src/lib/semanticCache.ts:72-79] [src/lib/semanticCache.ts:105-122]()

### Semantic Cache Accounting Data Flow

**Diagram: Semantic cache events mapped to accounting entities**

```mermaid
flowchart TD
    Request["Incoming request"] --> Lookup["Semantic cache lookup"]
    Lookup --> Hit{"Cache hit"}
    Hit -->|"Yes"| HitMetric["incrementMetric hits"]
    HitMetric --> Tokens["Cached response prompt_tokens"]
    Tokens --> Saved["incrementMetric tokens_saved"]
    Saved --> ReturnCached["Return cached response"]
    Hit -->|"No"| MissMetric["incrementMetric misses"]
    MissMetric --> Upstream["Continue to upstream"]
    Stats["Cache statistics"] --> ReadMetric["getMetricValue"]
    ReadMetric --> Metrics["cache_metrics"]
```

Sources: `src/lib/semanticCache.ts:43-79`, `src/lib/semanticCache.ts:105-122`, `open-sse/handlers/chatCore/semanticCache.ts:99-103`

Sources: `src/lib/semanticCache.ts`, `open-sse/handlers/chatCore/semanticCache.ts`

---

# Page: Logging, Request Inspector & Analytics

# Logging, Request Inspector & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19428-settings-import-invalid-keys.md](changelog.d/fixes/19428-settings-import-invalid-keys.md)
- [changelog.d/fixes/19428-settings-patch-ignored-keys.md](changelog.d/fixes/19428-settings-patch-ignored-keys.md)
- [open-sse/handlers/chatCore/attemptLogging.ts](open-sse/handlers/chatCore/attemptLogging.ts)
- [open-sse/handlers/chatCore/toolCallSpecViolationAudit.ts](open-sse/handlers/chatCore/toolCallSpecViolationAudit.ts)
- [open-sse/services/cloudCodeThinking.ts](open-sse/services/cloudCodeThinking.ts)
- [open-sse/utils/earlyKeepaliveByteBuffer.ts](open-sse/utils/earlyKeepaliveByteBuffer.ts)
- [src/app/api/combos/metrics/route.ts](src/app/api/combos/metrics/route.ts)
- [src/app/api/logs/[id]/route.ts](src/app/api/logs/[id]/route.ts)
- [src/app/api/providers/[id]/claude-auth/export/route.ts](src/app/api/providers/[id]/claude-auth/export/route.ts)
- [src/app/api/providers/[id]/codex-auth/apply-local/route.ts](src/app/api/providers/[id]/codex-auth/apply-local/route.ts)
- [src/app/api/providers/[id]/codex-auth/export/route.ts](src/app/api/providers/[id]/codex-auth/export/route.ts)
- [src/app/api/providers/[id]/models/modelRouteProjection.ts](src/app/api/providers/[id]/models/modelRouteProjection.ts)
- [src/app/api/settings/export-json/route.ts](src/app/api/settings/export-json/route.ts)
- [src/app/api/settings/import-json/route.ts](src/app/api/settings/import-json/route.ts)
- [src/app/api/usage/analytics/route.ts](src/app/api/usage/analytics/route.ts)
- [src/app/api/usage/call-logs/route.ts](src/app/api/usage/call-logs/route.ts)
- [src/app/api/usage/model-latency-stats/route.ts](src/app/api/usage/model-latency-stats/route.ts)
- [src/lib/db/jsonMigration.ts](src/lib/db/jsonMigration.ts)
- [src/lib/db/migrations/127_usage_history_account_identity.sql](src/lib/db/migrations/127_usage_history_account_identity.sql)
- [src/lib/db/migrations/129_usage_history_codex_strong_identity.sql](src/lib/db/migrations/129_usage_history_codex_strong_identity.sql)
- [src/lib/db/providers/usageIdentityReconciliation.ts](src/lib/db/providers/usageIdentityReconciliation.ts)
- [src/lib/db/schemaColumns.ts](src/lib/db/schemaColumns.ts)
- [src/lib/db/usageAnalytics.ts](src/lib/db/usageAnalytics.ts)
- [src/lib/db/usageAnalytics/sources.ts](src/lib/db/usageAnalytics/sources.ts)
- [src/lib/guardrails/videoBridgeSnapshotRedaction.ts](src/lib/guardrails/videoBridgeSnapshotRedaction.ts)
- [src/lib/oauth/utils/codexAuthFile.ts](src/lib/oauth/utils/codexAuthFile.ts)
- [src/lib/oauth/utils/codexAuthImport.ts](src/lib/oauth/utils/codexAuthImport.ts)
- [src/lib/oauth/utils/codexAuthValues.ts](src/lib/oauth/utils/codexAuthValues.ts)
- [src/lib/oauth/utils/codexConnectionSelection.ts](src/lib/oauth/utils/codexConnectionSelection.ts)
- [src/lib/proxyLogger.ts](src/lib/proxyLogger.ts)
- [src/lib/usage/accountIdentity.ts](src/lib/usage/accountIdentity.ts)
- [src/lib/usage/aggregateHistory.ts](src/lib/usage/aggregateHistory.ts)
- [src/lib/usage/callLogArtifactWorker.ts](src/lib/usage/callLogArtifactWorker.ts)
- [src/lib/usage/callLogs.ts](src/lib/usage/callLogs.ts)
- [src/lib/usage/completedRequestDetails.ts](src/lib/usage/completedRequestDetails.ts)
- [src/lib/usage/migrations.ts](src/lib/usage/migrations.ts)
- [src/lib/usage/usageHistory.ts](src/lib/usage/usageHistory.ts)
- [src/lib/usage/usageStats.ts](src/lib/usage/usageStats.ts)
- [src/lib/usage/usageWriteRetry.ts](src/lib/usage/usageWriteRetry.ts)
- [src/lib/usageAnalytics.ts](src/lib/usageAnalytics.ts)
- [src/shared/components/JsonTreeExpandControls.tsx](src/shared/components/JsonTreeExpandControls.tsx)
- [src/shared/components/ProxyLogDetail.tsx](src/shared/components/ProxyLogDetail.tsx)
- [src/shared/components/ProxyLogger.tsx](src/shared/components/ProxyLogger.tsx)
- [src/shared/components/RequestLoggerDetail.sections.tsx](src/shared/components/RequestLoggerDetail.sections.tsx)
- [src/shared/components/RequestLoggerDetail.tsx](src/shared/components/RequestLoggerDetail.tsx)
- [src/shared/components/RequestLoggerV2.tsx](src/shared/components/RequestLoggerV2.tsx)
- [src/shared/components/RequestTimeline.tsx](src/shared/components/RequestTimeline.tsx)
- [src/shared/components/RequestTimeline.utils.ts](src/shared/components/RequestTimeline.utils.ts)
- [src/shared/constants/colors.ts](src/shared/constants/colors.ts)
- [src/shared/utils/formatting.ts](src/shared/utils/formatting.ts)
- [tests/fixtures/dashboard-request-failed-redaction-probe.ts](tests/fixtures/dashboard-request-failed-redaction-probe.ts)
- [tests/unit/attempt-logging-early-keepalive-merge.test.ts](tests/unit/attempt-logging-early-keepalive-merge.test.ts)
- [tests/unit/call-log-artifact-file-perms.test.ts](tests/unit/call-log-artifact-file-perms.test.ts)
- [tests/unit/call-log-in-memory-usage.test.ts](tests/unit/call-log-in-memory-usage.test.ts)
- [tests/unit/call-log-linked-preview-detail.test.ts](tests/unit/call-log-linked-preview-detail.test.ts)
- [tests/unit/call-log-preview-durable-dedup.test.ts](tests/unit/call-log-preview-durable-dedup.test.ts)
- [tests/unit/call-logs-id-collision.test.ts](tests/unit/call-logs-id-collision.test.ts)
- [tests/unit/call-logs-row-filter.test.ts](tests/unit/call-logs-row-filter.test.ts)
- [tests/unit/chatcore-attempt-logging.test.ts](tests/unit/chatcore-attempt-logging.test.ts)
- [tests/unit/codex-auth-import-flat-json.test.ts](tests/unit/codex-auth-import-flat-json.test.ts)
- [tests/unit/codex-auth-import-userid-dedup-6301.test.ts](tests/unit/codex-auth-import-userid-dedup-6301.test.ts)
- [tests/unit/codex-auth-values.test.ts](tests/unit/codex-auth-values.test.ts)
- [tests/unit/codexAuthFile.test.ts](tests/unit/codexAuthFile.test.ts)
- [tests/unit/commandcode-reasoning-effort-none-clamp.test.ts](tests/unit/commandcode-reasoning-effort-none-clamp.test.ts)
- [tests/unit/completed-request-memory-retention-13621.test.ts](tests/unit/completed-request-memory-retention-13621.test.ts)
- [tests/unit/dashboard-request-failed-redaction.test.ts](tests/unit/dashboard-request-failed-redaction.test.ts)
- [tests/unit/db-migration-runner-account-identity.test.ts](tests/unit/db-migration-runner-account-identity.test.ts)
- [tests/unit/db-schema-columns-split.test.ts](tests/unit/db-schema-columns-split.test.ts)
- [tests/unit/db-usageanalytics-split.test.ts](tests/unit/db-usageanalytics-split.test.ts)
- [tests/unit/early-keepalive-byte-buffer.test.ts](tests/unit/early-keepalive-byte-buffer.test.ts)
- [tests/unit/export-json-hide-paid-combos-6328.test.ts](tests/unit/export-json-hide-paid-combos-6328.test.ts)
- [tests/unit/guardrails/videoBridgeSnapshotCarrierIdentity.test.ts](tests/unit/guardrails/videoBridgeSnapshotCarrierIdentity.test.ts)
- [tests/unit/guardrails/videoBridgeSnapshotRedaction.test.ts](tests/unit/guardrails/videoBridgeSnapshotRedaction.test.ts)
- [tests/unit/json-migration-combos.test.ts](tests/unit/json-migration-combos.test.ts)
- [tests/unit/model-latency-stats-route.test.ts](tests/unit/model-latency-stats-route.test.ts)
- [tests/unit/noauth-catalog-only-providers.test.ts](tests/unit/noauth-catalog-only-providers.test.ts)
- [tests/unit/noauth-local-catalog-intentional.test.ts](tests/unit/noauth-local-catalog-intentional.test.ts)
- [tests/unit/opencode-transient-retry-delay.test.ts](tests/unit/opencode-transient-retry-delay.test.ts)
- [tests/unit/perf-a-b-c-d.test.ts](tests/unit/perf-a-b-c-d.test.ts)
- [tests/unit/proxy-10348-log-redaction.test.ts](tests/unit/proxy-10348-log-redaction.test.ts)
- [tests/unit/reasoning-think-scan-19052.test.ts](tests/unit/reasoning-think-scan-19052.test.ts)
- [tests/unit/request-log-detail-stream.test.ts](tests/unit/request-log-detail-stream.test.ts)
- [tests/unit/request-logger-cache-percentage.test.ts](tests/unit/request-logger-cache-percentage.test.ts)
- [tests/unit/request-logger-stream-concatenated-json.test.ts](tests/unit/request-logger-stream-concatenated-json.test.ts)
- [tests/unit/settings-import-json-invalid-keys.test.ts](tests/unit/settings-import-json-invalid-keys.test.ts)
- [tests/unit/settings-patch-reports-ignored-keys.test.ts](tests/unit/settings-patch-reports-ignored-keys.test.ts)
- [tests/unit/token-accounting-input-fix.test.ts](tests/unit/token-accounting-input-fix.test.ts)
- [tests/unit/ui/import-codex-auth-modal-flat-json.test.tsx](tests/unit/ui/import-codex-auth-modal-flat-json.test.tsx)
- [tests/unit/ui/issue-7845-log-detail-structured-error.test.tsx](tests/unit/ui/issue-7845-log-detail-structured-error.test.tsx)
- [tests/unit/ui/log-detail-conversation-link-12646.test.tsx](tests/unit/ui/log-detail-conversation-link-12646.test.tsx)
- [tests/unit/ui/loggers-kit-controls.test.tsx](tests/unit/ui/loggers-kit-controls.test.tsx)
- [tests/unit/ui/request-logger-detail-timestamps.test.tsx](tests/unit/ui/request-logger-detail-timestamps.test.tsx)
- [tests/unit/ui/timeline-click-vs-drag-mode.test.tsx](tests/unit/ui/timeline-click-vs-drag-mode.test.tsx)
- [tests/unit/ui/timeline-header-responsive.test.tsx](tests/unit/ui/timeline-header-responsive.test.tsx)
- [tests/unit/usage-account-identity.test.ts](tests/unit/usage-account-identity.test.ts)
- [tests/unit/usage-analytics-route.test.ts](tests/unit/usage-analytics-route.test.ts)
- [tests/unit/usage-analytics.test.ts](tests/unit/usage-analytics.test.ts)
- [tests/unit/usage-history-provider-alias-13459.test.ts](tests/unit/usage-history-provider-alias-13459.test.ts)
- [tests/unit/usage-migrations-live-log-path.test.ts](tests/unit/usage-migrations-live-log-path.test.ts)
- [tests/unit/usage-pending-sweep.test.ts](tests/unit/usage-pending-sweep.test.ts)
- [tests/unit/usage/call-log-retry-on-lock.test.ts](tests/unit/usage/call-log-retry-on-lock.test.ts)
- [tests/unit/usage/proxy-log-retry-on-lock.test.ts](tests/unit/usage/proxy-log-retry-on-lock.test.ts)
- [tests/unit/usage/usageWriteRetry.test.ts](tests/unit/usage/usageWriteRetry.test.ts)
- [tests/unit/usage/write-lifecycle-16390.test.ts](tests/unit/usage/write-lifecycle-16390.test.ts)
- [tests/unit/video-bridge-derived-prompt-redaction.test.ts](tests/unit/video-bridge-derived-prompt-redaction.test.ts)
- [tests/unit/video-bridge-log-redaction.test.ts](tests/unit/video-bridge-log-redaction.test.ts)

</details>



## Purpose and scope

This page documents OmniRoute’s call-log and usage observability paths: per-attempt logging, persisted call-log summaries and detail artifacts, the request inspector, proxy-log storage, and the management analytics endpoint. The available implementation excerpts establish these paths and their data shapes; they do not establish behavior for every log-tail endpoint or dashboard chart named elsewhere in the repository. [src/lib/usage/callLogs.ts:6-15](), [open-sse/handlers/chatCore/attemptLogging.ts:10-27](), [src/lib/proxyLogger.ts:1-8](), [src/app/api/usage/analytics/route.ts:1-25]()

Sources: [src/lib/usage/callLogs.ts:6-15](), [open-sse/handlers/chatCore/attemptLogging.ts:10-27](), [src/lib/proxyLogger.ts:1-8](), [src/app/api/usage/analytics/route.ts:1-25]()

## Call Logs

OmniRoute separates call-log summary metadata from detailed payloads. `callLogs.ts` documents that SQLite stores summary metadata while detailed request and response payloads are stored as filesystem artifacts and loaded for explicit detail or export flows. [src/lib/usage/callLogs.ts:6-11]()

### Data Storage

The `CallLogSummaryRow` shape in `callLogs.ts` includes request identity and routing fields (`id`, `timestamp`, `method`, `path`, `status`, `model`, `requested_model`, `provider`, `account`, `connection_id`), timing and token fields (`duration`, `ttft_ms`, token and cache fields), API-key and combo metadata, error and detail state, and artifact references and presence flags. The shape also includes optional correlation, session, resilience, content, and usage-provenance fields. [src/lib/usage/callLogs.ts:102-156]()

The call-log module imports payload-protection and parsing helpers, artifact-writing and resolution helpers, persistence policy, usage-history update helpers, and rotation/cleanup operations. These imports show the module’s responsibilities, but the excerpts do not expose the implementations of those helpers. [src/lib/usage/callLogs.ts:13-29](), [src/lib/usage/callLogs.ts:48-83]()

| Data class | Examples of fields or mechanisms | Role |
|---|---|---|
| Summary metadata | `status`, `model`, `provider`, `duration`, `ttft_ms`, token counts | Supports list views and summary queries. [src/lib/usage/callLogs.ts:102-156]() |
| Artifact reference | `artifact_relpath`, `artifact_size_bytes`, `artifact_sha256` | References stored call details. [src/lib/usage/callLogs.ts:137-145]() |
| Detail indicators | `detail_state`, `has_request_body`, `has_response_body`, `has_pipeline_details` | Describes the available detail payloads. [src/lib/usage/callLogs.ts:137-145]() |
| Request context | `correlation_id`, `session_tag`, `client_session_id`, combo identifiers | Associates a log with related request or routing context. [src/lib/usage/callLogs.ts:132-155]() |

Sources: [src/lib/usage/callLogs.ts:6-11](), [src/lib/usage/callLogs.ts:13-29](), [src/lib/usage/callLogs.ts:48-83](), [src/lib/usage/callLogs.ts:102-156]()

### Call Log Generation

`attemptLogging.ts` defines per-attempt logging persistence for `chatCore`. Its module documentation says the attempt logger fills detailed pipeline payloads when detailed logging is enabled, writes a bounded/truncated call-log row, and treats persistence as best effort. It imports `saveCallLog` and `saveUpstreamHttpAttempt` from `@/lib/usageDb`, and imports `captureReasoningSnapshotMeta` from `@/lib/usage/callLogs`. [open-sse/handlers/chatCore/attemptLogging.ts:10-28]()

The `callLogs.ts` excerpt establishes that IDs are generated with `globalThis.crypto.randomUUID()` and that the module identifies primary-key and unique-constraint collisions involving `call_logs.id`. It also defines a retry limit constant; the shown excerpt does not include the write path that would establish how that limit is applied. [src/lib/usage/callLogs.ts:161-174]()

Payload protection is part of the logging subsystem: `callLogs.ts` imports helpers including `protectPayloadForLog`, `protectErrorPayloadForLog`, and `protectRequestBodyForLog`. Separately, the per-attempt module defines `applyVideoBridgeLogRedaction`, which operates on a clone of the request body and can return an omission marker when fail-closed handling applies. [src/lib/usage/callLogs.ts:48-55](), [open-sse/handlers/chatCore/attemptLogging.ts:79-92](), [open-sse/handlers/chatCore/attemptLogging.ts:121-147]()

Sources: [open-sse/handlers/chatCore/attemptLogging.ts:10-28](), [src/lib/usage/callLogs.ts:161-174](), [src/lib/usage/callLogs.ts:48-55](), [open-sse/handlers/chatCore/attemptLogging.ts:79-92](), [open-sse/handlers/chatCore/attemptLogging.ts:121-147]()

### Call Log Rotation and Cleanup

`callLogs.ts` imports rotation and cleanup operations from `callLogRotation.ts` and re-exports them for existing callers. The exported operations include orphan-artifact cleanup, overflow cleanup, deletion before a timestamp, row trimming, rotation, and scheduled rotation. The excerpt establishes the operation names and module boundary, but not their thresholds or scheduling intervals. [src/lib/usage/callLogs.ts:76-95]()

Sources: [src/lib/usage/callLogs.ts:76-95]()

### Call Log Detail Resolution

The call-log module imports `resolveCallLogDetail` and `dashboardDetailIo` from `callLogDetailResolver.ts`, and imports `parseStoredPayload` alongside payload-protection helpers. This establishes the detail-resolution and stored-payload parsing dependencies; their implementation details are not shown in the provided excerpt. [src/lib/usage/callLogs.ts:25-26](), [src/lib/usage/callLogs.ts:48-55]()

The call-log list API merges persisted log rows with in-memory request details. `buildCallLogListRows` constructs active entries from pending details, sets a pending status of `0`, carries request identity and timing information, and can merge matching persisted metadata into an active entry. It also processes recently completed details. [src/app/api/usage/call-logs/route.ts:117-190](), [src/app/api/usage/call-logs/route.ts:192-195]()

#### Call Log Data Flow

**Diagram: Attempt logging and inspector list/detail path**

```mermaid
flowchart TD
    ChatCore["chatCore attempt"] --> AttemptLogging["attemptLogging.ts"]
    AttemptLogging --> SaveCallLog["saveCallLog"]
    AttemptLogging --> SaveAttempt["saveUpstreamHttpAttempt"]
    SaveCallLog --> Summary["call_logs summary metadata"]
    SaveCallLog --> Artifacts["filesystem detail artifacts"]
    Summary --> CallLogsRoute["/api/usage/call-logs"]
    Pending["usageHistory pending details"] --> CallLogsRoute
    Completed["usageHistory completed details"] --> CallLogsRoute
    CallLogsRoute --> ListRows["buildCallLogListRows"]
    ListRows --> Logger["RequestLoggerV2"]
    Logger --> Detail["RequestLoggerDetail"]
    Detail --> Resolver["resolveCallLogDetail"]
    Resolver --> Artifacts
```

Sources: [open-sse/handlers/chatCore/attemptLogging.ts:10-28](), [src/lib/usage/callLogs.ts:6-11](), [src/lib/usage/callLogs.ts:22-26](), [src/lib/usage/usageHistory.ts:49-104](), [src/app/api/usage/call-logs/route.ts:117-195](), [src/shared/components/RequestLoggerV2.tsx:37-38](), [src/shared/components/RequestLoggerDetail.tsx:19-24]()

Sources: [open-sse/handlers/chatCore/attemptLogging.ts:10-28](), [src/lib/usage/callLogs.ts:6-11](), [src/lib/usage/callLogs.ts:22-26](), [src/lib/usage/usageHistory.ts:49-104](), [src/app/api/usage/call-logs/route.ts:117-195]()

## Request Inspector UI

The request-inspector list is implemented by `RequestLoggerV2`. The component declares a page size of 50 and provides state for logs, loading and recording status, search, filters, sorting, selection, and related rows. It defines sortable columns for status, model, tokens, throughput, duration, and time. [src/shared/components/RequestLoggerV2.tsx:66-94](), [src/shared/components/RequestLoggerV2.tsx:172-183]()

### Request Logger V2

`RequestLoggerV2` imports `RequestLoggerDetail` and exposes an imperative handle with `openDetail` and `getSortedLogs`. Its visible column definitions include status, cache source, model, requested model, provider, protocol, account, API key, combo, token counts, TPS, TTFT, duration, added wait, time, and conversation. [src/shared/components/RequestLoggerV2.tsx:37-38](), [src/shared/components/RequestLoggerV2.tsx:121-124](), [src/shared/components/RequestLoggerV2.tsx:149-170]()

The list API requires management authentication before processing the request. It obtains persisted call logs and combines them with pending and completed in-memory detail data; connection and provider-node data are also imported for row construction. [src/app/api/usage/call-logs/route.ts:1-9](), [src/app/api/usage/call-logs/route.ts:117-145]()

`rowMatchesFilter` applies status, model, provider, account, API-key, combo, correlation-ID, and free-text predicates to a row. Its comment explains that persisted rows are already filtered by `getCallLogs()`, while merged in-memory entries also need filtering. [src/app/api/usage/call-logs/route.ts:31-47](), [src/app/api/usage/call-logs/route.ts:48-115]()

### Request Logger Detail

`RequestLoggerDetail` is the inspector’s detail component. It imports structured payload-section helpers, conversation-context helpers, JSON-tree rendering, resilience badges, and timeline utilities. Its `buildCopyAllText` helper combines available provider, client, and OpenAI stream captures with visible payload sections, with legacy request/response fallbacks when no sections are present. [src/shared/components/RequestLoggerDetail.tsx:10-30](), [src/shared/components/RequestLoggerDetail.tsx:41-89]()

The component also parses captured stream text for display. `parseStreamIntoSegments` strips inserted timestamp markers, preserves event boundaries, and turns JSON `data:` payloads into structured segments while retaining other text as plain text. `splitConcatenatedJsonValues` handles concatenated top-level JSON values in captures. [src/shared/components/RequestLoggerDetail.tsx:93-111](), [src/shared/components/RequestLoggerDetail.tsx:112-166]()

**Diagram: Request-inspector code entities**

```mermaid
flowchart LR
    RequestLoggerV2["RequestLoggerV2.tsx"] --> CallLogsRoute["/api/usage/call-logs"]
    CallLogsRoute --> GetCallLogs["getCallLogs"]
    CallLogsRoute --> PendingDetails["getPendingById"]
    CallLogsRoute --> CompletedDetails["getCompletedDetails"]
    CallLogsRoute --> BuildRows["buildCallLogListRows"]
    BuildRows --> FilterRows["rowMatchesFilter"]
    BuildRows --> RequestLoggerV2
    RequestLoggerV2 --> RequestLoggerDetail["RequestLoggerDetail.tsx"]
    RequestLoggerDetail --> Sections["RequestLoggerDetail.sections.tsx"]
    RequestLoggerDetail --> StreamParser["parseStreamIntoSegments"]
    RequestLoggerDetail --> Timeline["RequestTimeline.utils.ts"]
    RequestLoggerDetail --> DetailResolver["resolveCallLogDetail"]
```

Sources: [src/shared/components/RequestLoggerV2.tsx:37-38](), [src/shared/components/RequestLoggerV2.tsx:121-124](), [src/app/api/usage/call-logs/route.ts:1-9](), [src/app/api/usage/call-logs/route.ts:31-47](), [src/app/api/usage/call-logs/route.ts:48-115](), [src/app/api/usage/call-logs/route.ts:117-195](), [src/shared/components/RequestLoggerDetail.tsx:19-30](), [src/shared/components/RequestLoggerDetail.tsx:112-166](), [src/lib/usage/callLogs.ts:25-26]()

Sources: [src/shared/components/RequestLoggerV2.tsx:66-94](), [src/shared/components/RequestLoggerV2.tsx:121-183](), [src/app/api/usage/call-logs/route.ts:1-9](), [src/app/api/usage/call-logs/route.ts:31-115](), [src/app/api/usage/call-logs/route.ts:117-195](), [src/shared/components/RequestLoggerDetail.tsx:10-30](), [src/shared/components/RequestLoggerDetail.tsx:41-89](), [src/shared/components/RequestLoggerDetail.tsx:93-166]()

## Proxy Logger

`src/lib/proxyLogger.ts` implements a hybrid in-memory and SQLite proxy logger. It keeps an in-memory ring buffer with a maximum of 200 entries and hydrates it from the `proxy_logs` table when disk persistence is enabled. Persistence is disabled in cloud and build-phase modes according to the module’s `shouldPersistToDisk` value. [src/lib/proxyLogger.ts:1-23](), [src/lib/proxyLogger.ts:91-107](), [src/lib/proxyLogger.ts:157-159]()

A proxy log entry can record proxy configuration, provider and target URL, inbound client IP, egress IP and address-family values, latency, error, connection and combo IDs, masked account identifiers, a call-log correlation ID, TLS fingerprint state, upstream status, attempt position and outcome, header latency, and first-chunk latency. [src/lib/proxyLogger.ts:25-76]()

During hydration, `loadFromDb()` maps SQLite columns into these entry fields, including mapping the historical `public_ip` column to `clientIp`. It also calls `ensureProxyLogsColumns` before querying and sanitizes timing values and hydration errors. [src/lib/proxyLogger.ts:93-107](), [src/lib/proxyLogger.ts:108-155]()

The module documents that process-log output containing raw client or egress IPs and an account prefix is opt-in through `PROXY_LOG_INCLUDE_IPS`; its default is off. The in-memory buffer and SQLite storage are described as retaining the full IP values. [src/lib/proxyLogger.ts:161-169]()

Sources: [src/lib/proxyLogger.ts:1-23](), [src/lib/proxyLogger.ts:25-76](), [src/lib/proxyLogger.ts:91-107](), [src/lib/proxyLogger.ts:108-169]()

## Log Tail Endpoints

The provided implementation excerpts establish a management-authenticated `/api/usage/call-logs` list route. It retrieves persisted rows with `getCallLogs`, then merges pending and completed request details before returning list rows. The excerpt does not show an SSE or long-polling contract for this route. [src/app/api/usage/call-logs/route.ts:1-9](), [src/app/api/usage/call-logs/route.ts:117-145]()

The supplied file inventory also names `src/app/api/logs/[id]/route.ts`, but its contents are not included here, so this page does not assert its request or response behavior. The provided files likewise do not establish implementations for console-log or CLI-tool log-tail endpoints.

Sources: [src/app/api/usage/call-logs/route.ts:1-9](), [src/app/api/usage/call-logs/route.ts:117-145]()

## Analytics Dashboards and Charts

The management analytics endpoint is `GET /api/usage/analytics`. It requires management authentication and delegates response construction through `serveAnalyticsCached`, keyed by the request query string. [src/app/api/usage/analytics/route.ts:1-4](), [src/app/api/usage/analytics/route.ts:104-119]()

The route accepts a `range` parameter, defaulting to `30d`, as well as `startDate`, `endDate`, `apiKeyIds`, `presets`, and `includeFlatRateEstimates`. `getRangeStartIso` supports `1d`, `7d`, `30d`, `90d`, `180d`, `365d`, and `ytd`; `all` and unrecognized values produce no range start. [src/app/api/usage/analytics/route.ts:46-79](), [src/app/api/usage/analytics/route.ts:121-139]()

For the response, the route imports query helpers for usage summaries, daily usage and cost, heatmaps, model usage, provider and account usage/cost, API-key usage, service tiers, weekly patterns, and preset cost/model rows. It also imports call-log fallback and error-type statistics, pricing utilities, cached-input analytics, and API-key aggregation helpers. [src/app/api/usage/analytics/route.ts:7-44]()

The route builds a unified source from recent raw usage rows and older aggregated history. It derives the raw cutoff from the configured `retention.usageHistory` value, defaulting to 30 days, and passes the cutoff and filters to `buildUnifiedSource`. [src/app/api/usage/analytics/route.ts:149-155](), [src/app/api/usage/analytics/route.ts:181-195]()

The route tests verify that the endpoint returns a summary with request count, unique model/account/API-key counts, total tokens, average latency, total cost, and activity streak. They also verify daily cost trends, daily-by-model token rows with zero-filled inactive models, and per-model cost data. [tests/unit/usage-analytics-route.test.ts:95-110](), [tests/unit/usage-analytics-route.test.ts:112-155](), [tests/unit/usage-analytics-route.test.ts:157-172]()

### Analytics Data Flow

**Diagram: Analytics endpoint and data-source code entities**

```mermaid
flowchart TD
    Client["Analytics dashboard client"] --> AnalyticsRoute["GET /api/usage/analytics"]
    AnalyticsRoute --> ManagementAuth["requireManagementAuth"]
    ManagementAuth --> ResponseCache["serveAnalyticsCached"]
    ResponseCache --> ComputeResponse["computeAnalyticsResponse"]
    ComputeResponse --> Range["getRangeStartIso"]
    ComputeResponse --> UnifiedSource["buildUnifiedSource"]
    UnifiedSource --> UsageAnalytics["usageAnalytics query helpers"]
    ComputeResponse --> CallLogStats["getFallbackStats and getErrorTypeBreakdown"]
    ComputeResponse --> Pricing["analyticsPricing helpers"]
    ComputeResponse --> CachedInput["getCachedInputAnalytics"]
    ComputeResponse --> ApiKeyGroups["analyticsApiKeys helpers"]
    UsageAnalytics --> UsageHistory["usage_history raw and aggregate data"]
    ComputeResponse --> AnalyticsResponse["analytics JSON response"]
```

Sources: [src/app/api/usage/analytics/route.ts:1-25](), [src/app/api/usage/analytics/route.ts:46-79](), [src/app/api/usage/analytics/route.ts:104-139](), [src/app/api/usage/analytics/route.ts:149-195]()

Sources: [src/app/api/usage/analytics/route.ts:1-25](), [src/app/api/usage/analytics/route.ts:46-79](), [src/app/api/usage/analytics/route.ts:104-139](), [src/app/api/usage/analytics/route.ts:149-195](), [tests/unit/usage-analytics-route.test.ts:95-172]()

## Usage History and Pending Request Details

`usageHistory.ts` describes the `usage_history` table as the backing store for usage tracking, querying, and analytics. Its pending-detail types can carry client and provider requests and responses, provider URL, status and error information, pipeline stage, correlation ID, session tag, stream chunks, and token counts. [src/lib/usage/usageHistory.ts:1-12](), [src/lib/usage/usageHistory.ts:49-104]()

Pending previews are normalized, pruned to a bounded preview shape, protected for logging, and then string-truncated. Provider URL query secrets are redacted before the URL is retained; errors are sanitized. These steps apply to the in-memory pending metadata normalization path shown in the excerpt. [src/lib/usage/usageHistory.ts:111-123](), [src/lib/usage/usageHistory.ts:125-177]()

Sources: [src/lib/usage/usageHistory.ts:1-12](), [src/lib/usage/usageHistory.ts:49-104](), [src/lib/usage/usageHistory.ts:111-177]()

## Display and Privacy Utilities

The request logger uses shared formatting utilities for timestamps, durations, account masking, stable account suffixes, API-key labels, and costs. For example, `maskAccount` can display an account as-is when email visibility is enabled, otherwise masks email or long account identifiers. [src/shared/components/RequestLoggerV2.tsx:41-48](), [src/shared/utils/formatting.ts:15-39](), [src/shared/utils/formatting.ts:48-80](), [src/shared/utils/formatting.ts:89-97](), [src/shared/utils/formatting.ts:126-134]()

Sources: [src/shared/components/RequestLoggerV2.tsx:41-48](), [src/shared/utils/formatting.ts:15-39](), [src/shared/utils/formatting.ts:48-80](), [src/shared/utils/formatting.ts:89-97](), [src/shared/utils/formatting.ts:126-134]()

---

# Page: Security, Auth & Policy

# Security, Auth & Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/api-commands/combos.mjs](bin/cli/api-commands/combos.mjs)
- [bin/cli/tray/tray.ps1](bin/cli/tray/tray.ps1)
- [bin/cli/tray/tray.ts](bin/cli/tray/tray.ts)
- [bin/cli/utils/cliToken.mjs](bin/cli/utils/cliToken.mjs)
- [docs/security/CLI_TOKEN.md](docs/security/CLI_TOKEN.md)
- [docs/security/ROUTE_GUARD_TIERS.md](docs/security/ROUTE_GUARD_TIERS.md)
- [open-sse/utils/error.ts](open-sse/utils/error.ts)
- [scripts/check/check-route-guard-membership.ts](scripts/check/check-route-guard-membership.ts)
- [scripts/check/lib/spawnImportGraph.ts](scripts/check/lib/spawnImportGraph.ts)
- [scripts/cli/generate-api-commands.mjs](scripts/cli/generate-api-commands.mjs)
- [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx](src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx)
- [src/app/api/keys/[id]/route.ts](src/app/api/keys/[id]/route.ts)
- [src/app/api/keys/route.ts](src/app/api/keys/route.ts)
- [src/app/api/sync/cloud/route.ts](src/app/api/sync/cloud/route.ts)
- [src/lib/cloudSync.stub.ts](src/lib/cloudSync.stub.ts)
- [src/lib/cloudSync.ts](src/lib/cloudSync.ts)
- [src/lib/db/apiKeyColumnFallbacks.ts](src/lib/db/apiKeyColumnFallbacks.ts)
- [src/lib/db/apiKeys.ts](src/lib/db/apiKeys.ts)
- [src/lib/db/apiKeys/permissionsUpdate.ts](src/lib/db/apiKeys/permissionsUpdate.ts)
- [src/lib/db/apiKeys/rowParsers.ts](src/lib/db/apiKeys/rowParsers.ts)
- [src/lib/logExport/googleServiceAccount.ts](src/lib/logExport/googleServiceAccount.ts)
- [src/lib/machineToken.ts](src/lib/machineToken.ts)
- [src/lib/middleware/cliTokenAuth.ts](src/lib/middleware/cliTokenAuth.ts)
- [src/server/authz/policies/management.ts](src/server/authz/policies/management.ts)
- [src/server/authz/routeGuard.ts](src/server/authz/routeGuard.ts)
- [src/shared/constants/spawnCapablePrefixes.ts](src/shared/constants/spawnCapablePrefixes.ts)
- [src/shared/validation/schemas/cloud.ts](src/shared/validation/schemas/cloud.ts)
- [src/shared/validation/schemas/keys.ts](src/shared/validation/schemas/keys.ts)
- [tests/e2e/memory-settings.spec.ts](tests/e2e/memory-settings.spec.ts)
- [tests/e2e/protocol-visibility.spec.ts](tests/e2e/protocol-visibility.spec.ts)
- [tests/integration/api-keys.test.ts](tests/integration/api-keys.test.ts)
- [tests/unit/api-keys-blocked-models-schema.test.ts](tests/unit/api-keys-blocked-models-schema.test.ts)
- [tests/unit/api-keys-create-no-hang-6570.test.ts](tests/unit/api-keys-create-no-hang-6570.test.ts)
- [tests/unit/apikeys-row-parsers-split.test.ts](tests/unit/apikeys-row-parsers-split.test.ts)
- [tests/unit/authz/local-only-bypass-spawn-denylist.test.ts](tests/unit/authz/local-only-bypass-spawn-denylist.test.ts)
- [tests/unit/authz/management-policy.test.ts](tests/unit/authz/management-policy.test.ts)
- [tests/unit/authz/route-guard-skills-collect.test.ts](tests/unit/authz/route-guard-skills-collect.test.ts)
- [tests/unit/authz/spawn-capable-prefixes-client-safe.test.ts](tests/unit/authz/spawn-capable-prefixes-client-safe.test.ts)
- [tests/unit/check-route-guard-membership.test.ts](tests/unit/check-route-guard-membership.test.ts)
- [tests/unit/check-route-guard-transitive-spawns-15159.test.ts](tests/unit/check-route-guard-transitive-spawns-15159.test.ts)
- [tests/unit/cli-api-generator-ref-params.test.ts](tests/unit/cli-api-generator-ref-params.test.ts)
- [tests/unit/cli-environment.test.ts](tests/unit/cli-environment.test.ts)
- [tests/unit/cli-machine-token.test.ts](tests/unit/cli-machine-token.test.ts)
- [tests/unit/cursor-models-route-spawn-gate-15159.test.ts](tests/unit/cursor-models-route-spawn-gate-15159.test.ts)
- [tests/unit/lib/machineToken.test.ts](tests/unit/lib/machineToken.test.ts)
- [tests/unit/lib/managementCliToken.test.ts](tests/unit/lib/managementCliToken.test.ts)
- [tests/unit/machine-token-random-salt-13679.test.ts](tests/unit/machine-token-random-salt-13679.test.ts)
- [tests/unit/mcp-connect-scope.test.ts](tests/unit/mcp-connect-scope.test.ts)
- [tests/unit/route-guard-cli-tools-settings-local-only.test.ts](tests/unit/route-guard-cli-tools-settings-local-only.test.ts)
- [tests/unit/route-guard-forge-jcode-settings-local-only.test.ts](tests/unit/route-guard-forge-jcode-settings-local-only.test.ts)
- [tests/unit/route-guard-private-lan.test.ts](tests/unit/route-guard-private-lan.test.ts)
- [tests/unit/security-token-endpoint-salt-14487.test.ts](tests/unit/security-token-endpoint-salt-14487.test.ts)
- [tests/unit/security/cloudsync-signature-fail-open-13679.test.ts](tests/unit/security/cloudsync-signature-fail-open-13679.test.ts)
- [tests/unit/settings/authz-bypass.test.ts](tests/unit/settings/authz-bypass.test.ts)

</details>



This page provides a high-level overview of OmniRoute's security architecture, focusing on authentication mechanisms, route authorization tiers, API key policy, and error sanitization. OmniRoute implements a multi-layered security approach to protect both the management interface and the API endpoints, ensuring secure operation in various deployment environments.

For detailed information on specific topics, please refer to the linked child pages.

## Management Auth & Route Guards

OmniRoute employs a robust authentication system for its management interface and API routes. Access to sensitive operations is controlled through a tiered route guarding system (`src/server/authz/routeGuard.ts`) [src/server/authz/routeGuard.ts:1-22](). This system classifies routes based on their potential impact and the required level of access control. Routes that can spawn child processes or perform system-level modifications are strictly restricted to local access by default, preventing remote code execution vulnerabilities ([GHSA-fhh6-4qxv-rpqj](https://github.com/advisories/GHSA-fhh6-4qxv-rpqj)). Authentication for the dashboard typically involves a password-based login or OpenID Connect (OIDC) integration handled by `src/app/api/auth/login/route.ts`.

For details, see [Management Auth & Route Guards](#6.1).

### Route Guard Tiers

OmniRoute's route guarding system categorizes API routes into three static protection tiers, evaluated before any auth branch runs (`docs/security/ROUTE_GUARD_TIERS.md`) [docs/security/ROUTE_GUARD_TIERS.md:9-12]():

1.  **`LOCAL_ONLY`**: Evaluated by `isLocalOnlyPath(path)` in `src/server/authz/routeGuard.ts` [docs/security/ROUTE_GUARD_TIERS.md:17](). Accessible only from loopback hosts (`localhost`, `127.0.0.1`, `::1`) [src/server/authz/routeGuard.ts:32-35](). Enforced unconditionally to guard spawn-capable prefixes (`SPAWN_CAPABLE_PREFIXES` in `src/shared/constants/spawnCapablePrefixes.ts`) [src/shared/constants/spawnCapablePrefixes.ts:26-28](). A narrow carve-out exists for specific paths via `isLocalOnlyBypassableByManageScope()` when requests carry an API key with the `manage` scope or an authenticated dashboard session [src/server/authz/routeGuard.ts:8-15]().
2.  **`ALWAYS_PROTECTED`**: Requires authentication unconditionally, even when `requireLogin=false`. Covers destructive or irreversible administrative operations.
3.  **`MANAGEMENT`**: Default management tier requiring authentication, but bypassed when `requireLogin=false` [src/server/authz/routeGuard.ts:17-22](). Managed by `managementPolicy` in `src/server/authz/policies/management.ts` [src/server/authz/policies/management.ts:70-71]().

#### Diagram: Route Guard Tier Evaluation Flow

```mermaid
graph TD
    IncomingReq["Request (src/server/authz/routeGuard.ts)"] --> CheckLoopback{"isLocalOnlyPath & IsLoopback?"}
    CheckLoopback -- "No (Remote)" --> CheckBypass{"isLocalOnlyBypassableByManageScope?"}
    CheckBypass -- "Yes + Manage Key" --> AllowAccess["Allow Access"]
    CheckBypass -- "No" --> RejectLocalOnly["Reject 403 LOCAL_ONLY"]
    CheckLoopback -- "Yes (Local)" --> CheckTier{"Route Classification"}
    CheckTier -- "ALWAYS_PROTECTED" --> AuthAlways["Require Auth (src/server/authz/policies/management.ts)"]
    CheckTier -- "MANAGEMENT" --> AuthMgmt["Require Auth or requireLogin=false"]
    CheckTier -- "PUBLIC" --> AllowAccess
    AuthAlways -- "Valid" --> AllowAccess
    AuthAlways -- "Invalid" --> RejectAuth["Reject 401 Unauthorized"]
    AuthMgmt -- "Valid/Bypassed" --> AllowAccess
    AuthMgmt -- "Invalid" --> RejectAuth
```
Sources:
- [src/server/authz/routeGuard.ts:1-22]()
- [src/server/authz/policies/management.ts:70-105]()
- [src/shared/constants/spawnCapablePrefixes.ts:26-28]()
- [docs/security/ROUTE_GUARD_TIERS.md:9-25]()

### Login Flow

The login process is handled by `src/app/api/auth/login/route.ts` and rendered via `src/app/login/page.tsx`. Brute-force protection, lockout keys, and password verification ensure secure administration setup.

Sources:
- [src/app/api/auth/login/route.ts:57-186]()
- [src/app/login/page.tsx:20-73]()

## API Keys, Teams & Quota Pools

OmniRoute supports flexible API key generation, scoping, and policy enforcement managed via `src/lib/db/apiKeys.ts` and exposed through `src/app/api/keys/route.ts` and `src/app/api/keys/[id]/route.ts`. Keys can be restricted to specific models (`modelAccessMode`), allowed connections, rate limits, and scopes. The frontend client `src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx` provides comprehensive administrative visibility, templates, and quota pool configurations.

For details, see [API Keys, Teams & Quota Pools](#6.2).

#### Diagram: API Key Creation & Policy Enforcement Pipeline

```mermaid
graph TD
    ClientRequest["POST /api/keys (src/app/api/keys/route.ts)"] --> AuthCheck["requireManagementAuth()"]
    AuthCheck -- "Valid" --> ParseSchema["Validate via createKeySchema (src/shared/validation/schemas/keys.ts)"]
    ParseSchema --> CheckScopes["normalizeSelfServiceScopesForCreate()"]
    CheckScopes --> DbInsert["createApiKeyFromPolicy() / createApiKey() (src/lib/db/apiKeys.ts)"]
    DbInsert --> EncryptSecret["Encrypt Secret At Rest (src/lib/db/apiKeys/secretAtRest.ts)"]
    EncryptSecret --> MaskResponse["Mask Stored Key (maskStoredApiKey)"]
    MaskResponse --> ReturnClient["Return JSON Response (201 Created)"]
```
Sources:
- [src/app/api/keys/route.ts:76-141]()
- [src/lib/db/apiKeys.ts:1-35]()
- [src/shared/validation/schemas/keys.ts:62-93]()

## Error Sanitization, Stealth & MITM Inspector

To maintain security and prevent information leakage, OmniRoute implements strict error sanitization policies (`open-sse/utils/error.ts`). Error messages, upstream provider responses, and diagnostics are scrubbed via `sanitizeErrorMessage()` and `sanitizeUpstreamDetails()` before returning standard OpenAI-compatible error payloads. Additionally, stealth headers, certificate installation managers, and the Traffic Inspector handle diagnostics securely.

For details, see [Error Sanitization, Stealth & MITM Inspector](#6.3).

Sources:
- [open-sse/utils/error.ts:1-100]()

---

# Page: Management Auth & Route Guards

# Management Auth & Route Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/tray/tray.ps1](bin/cli/tray/tray.ps1)
- [bin/cli/tray/tray.ts](bin/cli/tray/tray.ts)
- [bin/cli/utils/cliToken.mjs](bin/cli/utils/cliToken.mjs)
- [changelog.d/fixes/19083-api-init-require-auth.md](changelog.d/fixes/19083-api-init-require-auth.md)
- [docs/guides/HEADLESS.md](docs/guides/HEADLESS.md)
- [docs/security/CLI_TOKEN.md](docs/security/CLI_TOKEN.md)
- [docs/security/ROUTE_GUARD_TIERS.md](docs/security/ROUTE_GUARD_TIERS.md)
- [scripts/check/check-route-guard-membership.ts](scripts/check/check-route-guard-membership.ts)
- [scripts/check/lib/spawnImportGraph.ts](scripts/check/lib/spawnImportGraph.ts)
- [src/app/api/health/route.ts](src/app/api/health/route.ts)
- [src/app/api/init/route.ts](src/app/api/init/route.ts)
- [src/app/api/settings/require-login/route.ts](src/app/api/settings/require-login/route.ts)
- [src/app/login/page.tsx](src/app/login/page.tsx)
- [src/lib/logExport/googleServiceAccount.ts](src/lib/logExport/googleServiceAccount.ts)
- [src/lib/machineToken.ts](src/lib/machineToken.ts)
- [src/lib/middleware/cliTokenAuth.ts](src/lib/middleware/cliTokenAuth.ts)
- [src/proxy.ts](src/proxy.ts)
- [src/server/authz/classify.ts](src/server/authz/classify.ts)
- [src/server/authz/policies/management.ts](src/server/authz/policies/management.ts)
- [src/server/authz/routeGuard.ts](src/server/authz/routeGuard.ts)
- [src/server/authz/types.ts](src/server/authz/types.ts)
- [src/shared/constants/publicApiRoutes.ts](src/shared/constants/publicApiRoutes.ts)
- [src/shared/constants/spawnCapablePrefixes.ts](src/shared/constants/spawnCapablePrefixes.ts)
- [src/shared/utils/apiAuth.ts](src/shared/utils/apiAuth.ts)
- [tests/unit/api-health-version-source.test.ts](tests/unit/api-health-version-source.test.ts)
- [tests/unit/api-init-require-auth.test.ts](tests/unit/api-init-require-auth.test.ts)
- [tests/unit/api-init-session-starts-jobs.test.ts](tests/unit/api-init-session-starts-jobs.test.ts)
- [tests/unit/authz/classify.test.ts](tests/unit/authz/classify.test.ts)
- [tests/unit/authz/local-only-bypass-spawn-denylist.test.ts](tests/unit/authz/local-only-bypass-spawn-denylist.test.ts)
- [tests/unit/authz/management-policy.test.ts](tests/unit/authz/management-policy.test.ts)
- [tests/unit/authz/proxy-contract.test.ts](tests/unit/authz/proxy-contract.test.ts)
- [tests/unit/authz/public-policy.test.ts](tests/unit/authz/public-policy.test.ts)
- [tests/unit/authz/route-guard-skills-collect.test.ts](tests/unit/authz/route-guard-skills-collect.test.ts)
- [tests/unit/authz/spawn-capable-prefixes-client-safe.test.ts](tests/unit/authz/spawn-capable-prefixes-client-safe.test.ts)
- [tests/unit/check-route-guard-membership.test.ts](tests/unit/check-route-guard-membership.test.ts)
- [tests/unit/check-route-guard-transitive-spawns-15159.test.ts](tests/unit/check-route-guard-transitive-spawns-15159.test.ts)
- [tests/unit/cli-environment.test.ts](tests/unit/cli-environment.test.ts)
- [tests/unit/cli-machine-token.test.ts](tests/unit/cli-machine-token.test.ts)
- [tests/unit/combo-health-empty-snapshot.test.ts](tests/unit/combo-health-empty-snapshot.test.ts)
- [tests/unit/cursor-models-route-spawn-gate-15159.test.ts](tests/unit/cursor-models-route-spawn-gate-15159.test.ts)
- [tests/unit/health-root-public-liveness.test.ts](tests/unit/health-root-public-liveness.test.ts)
- [tests/unit/lib/machineToken.test.ts](tests/unit/lib/machineToken.test.ts)
- [tests/unit/lib/managementCliToken.test.ts](tests/unit/lib/managementCliToken.test.ts)
- [tests/unit/login-bootstrap-route.test.ts](tests/unit/login-bootstrap-route.test.ts)
- [tests/unit/machine-token-random-salt-13679.test.ts](tests/unit/machine-token-random-salt-13679.test.ts)
- [tests/unit/mcp-connect-scope.test.ts](tests/unit/mcp-connect-scope.test.ts)
- [tests/unit/public-api-routes.test.ts](tests/unit/public-api-routes.test.ts)
- [tests/unit/route-guard-cli-tools-settings-local-only.test.ts](tests/unit/route-guard-cli-tools-settings-local-only.test.ts)
- [tests/unit/route-guard-forge-jcode-settings-local-only.test.ts](tests/unit/route-guard-forge-jcode-settings-local-only.test.ts)
- [tests/unit/route-guard-private-lan.test.ts](tests/unit/route-guard-private-lan.test.ts)
- [tests/unit/security-token-endpoint-salt-14487.test.ts](tests/unit/security-token-endpoint-salt-14487.test.ts)
- [tests/unit/settings/authz-bypass.test.ts](tests/unit/settings/authz-bypass.test.ts)
- [tests/unit/ui/combo-health-null-quota.test.tsx](tests/unit/ui/combo-health-null-quota.test.tsx)

</details>



## Purpose and scope

This page describes dashboard login and authentication status, management-route authorization, the three route-guard tiers, and the restrictions around remote access to spawn-capable routes. It also identifies where the provided source establishes boundaries for OIDC, bootstrap access, and CLI machine credentials; implementation details not present in the supplied source are not inferred here. [src/app/login/page.tsx:20-35]()[src/shared/utils/apiAuth.ts:40-56]()[src/server/authz/routeGuard.ts:1-22]()

Sources: [src/app/login/page.tsx:20-35]()[src/shared/utils/apiAuth.ts:40-56]()[src/server/authz/routeGuard.ts:1-22]()

## Login and OIDC Callback

### Password Login

The client-side `LoginPage` first requests `/api/settings/require-login` to learn whether a session is already authenticated, whether login is required, whether a password is configured, and whether OIDC is enabled. If the response says the caller is authenticated or login is not required, it redirects to `/dashboard`; if the status request fails, it uses conservative defaults that keep the password-login UI available. [src/app/login/page.tsx:37-76]()

On form submission, `handleLogin` sends the password to `POST /api/auth/login`. A successful response either advances the UI to its MFA verification step when `mfaRequired` is returned or records a client-side login timestamp and redirects to the dashboard. If the response reports `needsSetup`, the page redirects to `/dashboard/onboarding`. [src/app/login/page.tsx:78-113]()

The supplied contents do not include the login route handler, so its password verification, brute-force controls, session-token minting, and cookie-setting implementation cannot be documented from this source. The client does separately submit an MFA code to `/api/auth/mfa/verify`; a successful response redirects to the dashboard, while `mfaExpired` returns the UI to the password step. [src/app/login/page.tsx:115-144]()

Sources: [src/app/login/page.tsx:37-76]()[src/app/login/page.tsx:78-113]()[src/app/login/page.tsx:115-144]()

### OIDC Callback

The provided files establish that the login page reads `oidcEnabled` and `oidcDisablePasswordLogin` from `/api/settings/require-login`, and that OIDC routes under `/api/auth/oidc/` are classified as public API routes. The public-route list also makes `/api/auth/login` and `/api/auth/mfa/verify` exact public routes. [src/app/login/page.tsx:25-28]()[src/shared/constants/publicApiRoutes.ts:17-20]()[src/shared/constants/publicApiRoutes.ts:38-47]()

The OIDC callback handler and OIDC login route contents were not provided. Therefore, this page does not assert how callback state is validated, how provider tokens are exchanged or verified, or how a dashboard session is issued. Those details should be added from the callback and login route implementations before relying on them as an implementation description.

Sources: [src/app/login/page.tsx:25-28]()[src/shared/constants/publicApiRoutes.ts:17-20]()[src/shared/constants/publicApiRoutes.ts:38-47]()

## Management Auth Helpers

### `requireManagementAuth`

`src/lib/api/requireManagementAuth.ts` is referenced by the management policy as the source of `hasManageScope`. The supplied source shows that the policy uses this helper when evaluating whether an API key’s scopes qualify for a manage-scope local-only bypass. The helper’s own implementation was not provided, so its complete behavior and other call sites are not described here. [src/server/authz/policies/management.ts:6-8]()[src/server/authz/policies/management.ts:104-120]()

Sources: [src/server/authz/policies/management.ts:6-8]()[src/server/authz/policies/management.ts:104-120]()

### `isAuthRequired` and request classification

`isAuthRequired` is imported by `managementPolicy` and is defined in `src/shared/utils/apiAuth.ts`. The supplied portion of that file establishes request-path and method extraction, password/OIDC configuration predicates, and bootstrap-write helpers. It also documents an important trust rule: bootstrap locality must not be inferred from client-controlled `Host`, `nextUrl.hostname`, or request URL values. The remainder of `isAuthRequired` is not included in the supplied contents, so its full decision tree is not reproduced here. [src/server/authz/policies/management.ts:1-4]()[src/shared/utils/apiAuth.ts:58-105]()[src/shared/utils/apiAuth.ts:107-142]()[src/shared/utils/apiAuth.ts:173-181]()

`classifyRoute` normalizes aliases and assigns route classes before policy evaluation. Dashboard paths classify as `MANAGEMENT`; `/api/v1` and `/api/v1beta` paths classify as `CLIENT_API`; and API paths not recognized as public classify as `MANAGEMENT`. `/dashboard/onboarding` is classified as `PUBLIC`. [src/server/authz/classify.ts:21-64]()[src/server/authz/classify.ts:66-141]()

The public-route list deliberately distinguishes subtree prefixes from exact routes. Prefix entries must represent genuine subtrees and end in `/`; single routes are matched exactly. It also excludes the host-credential import routes `/api/oauth/cursor/auto-import` and `/api/oauth/kiro/auto-import` from the otherwise public `/api/oauth/` subtree. [src/shared/constants/publicApiRoutes.ts:1-15]()[src/shared/constants/publicApiRoutes.ts:17-36]()[src/shared/constants/publicApiRoutes.ts:116-124]()

Sources: [src/server/authz/policies/management.ts:1-4]()[src/shared/utils/apiAuth.ts:58-105]()[src/shared/utils/apiAuth.ts:107-142]()[src/shared/utils/apiAuth.ts:173-181]()[src/server/authz/classify.ts:21-64]()[src/server/authz/classify.ts:66-141]()[src/shared/constants/publicApiRoutes.ts:1-15]()[src/shared/constants/publicApiRoutes.ts:17-36]()[src/shared/constants/publicApiRoutes.ts:116-124]()

### `requireOperatorCredential` and login-settings writes

The `/api/settings/require-login` handler exposes a `GET` response containing authentication status, `requireLogin`, password-configuration state, setup state, and OIDC settings. If settings cannot be read, it returns fail-closed values and marks `settingsUnavailable: true`. [src/app/api/settings/require-login/route.ts:61-111]()

For writes, `authorizeLoginSettingsWrite` leaves the initial bootstrap window open while no management password is configured. Outside that window, it calls `requireOperatorCredential`; missing credentials retain a 401 response, and machine credentials rejected with 403 produce a settings-failure audit event. The handler’s comments specify that API keys and access tokens cannot change the management password or login requirement. [src/app/api/settings/require-login/route.ts:29-45]()[src/app/api/settings/require-login/route.ts:114-142]()

A dashboard session changing a password must provide the current password. The handler lazily ensures a persistent password hash before verifying it. The supplied excerpt ends during this reauthentication helper, so subsequent write behavior is not detailed here. [src/app/api/settings/require-login/route.ts:144-169]()

Sources: [src/app/api/settings/require-login/route.ts:29-45]()[src/app/api/settings/require-login/route.ts:61-111]()[src/app/api/settings/require-login/route.ts:114-142]()[src/app/api/settings/require-login/route.ts:144-169]()

## Route Guard Tiers

The route-guard design defines three tiers: `LOCAL_ONLY`, `ALWAYS_PROTECTED`, and `MANAGEMENT`. The source comments specify that local-only routes are blocked from non-loopback access regardless of ordinary authentication, always-protected routes require authentication even when `requireLogin=false`, and management routes follow the existing `requireLogin=false` bypass behavior. [src/server/authz/routeGuard.ts:1-22]()

| Tier | Policy |
|---|---|
| `LOCAL_ONLY` | Loopback-only by default for sensitive routes. A narrow, configured bypass is possible for eligible paths when the caller has an accepted management credential. [src/server/authz/routeGuard.ts:4-15]() |
| `ALWAYS_PROTECTED` | Authentication is required even when `requireLogin=false`. [src/server/authz/routeGuard.ts:17-18]() |
| `MANAGEMENT` | The default management tier; authentication can be bypassed when `requireLogin=false`. [src/server/authz/routeGuard.ts:20-21]() |

`src/proxy.ts` invokes `runAuthzPipeline(request, { enforce: true })` after its headless-mode check. Its matcher includes dashboard and API paths, client API aliases, and `/v0` management compatibility paths, so matched requests enter the authorization pipeline before normal route handling. [src/proxy.ts:24-31]()[src/proxy.ts:41-62]()

### Route-guard decision flow

**Diagram: Request classification and management-policy gates**

```mermaid
flowchart TD
    Request["Incoming request"] --> Proxy["src/proxy.ts: proxy"]
    Proxy --> Pipeline["runAuthzPipeline"]
    Pipeline --> Classify["classifyRoute"]
    Classify --> Policy["managementPolicy.evaluate"]
    Policy --> WsSecret{"Valid WS bridge secret?"}
    WsSecret -->|"Yes"| AllowBridge["allow management_key"]
    WsSecret -->|"No"| Local{"LOCAL_ONLY and non-loopback/non-private-LAN?"}
    Local -->|"No"| OtherPolicy["Continue policy evaluation"]
    Local -->|"Yes"| Bypass{"Path is manage-scope-bypassable?"}
    Bypass -->|"No"| RejectLocal["Reject LOCAL_ONLY"]
    Bypass -->|"Yes"| Credential{"Valid scoped Bearer key or dashboard session?"}
    Credential -->|"Yes"| AllowBypass["Allow management_key"]
    Credential -->|"No"| RejectLocal
    AllowBridge --> Continue["Authorized request"]
    OtherPolicy --> Continue
    AllowBypass --> Continue
```

Sources: [src/proxy.ts:24-31]()[src/server/authz/classify.ts:66-141]()[src/server/authz/policies/management.ts:70-103]()[src/server/authz/policies/management.ts:104-138]()

## Spawn-Capable Prefixes

`SPAWN_CAPABLE_PREFIXES` is a compile-time deny-list of paths whose handlers can spawn local processes or execute runtime code. It is kept in the server-free `src/shared/constants/spawnCapablePrefixes.ts` module so client-reachable validation code can use it without importing server runtime dependencies. The file documents two enforcement layers: validation rejects disallowed bypass-prefix settings, and `isLocalOnlyBypassableByManageScope` rejects spawn-capable paths at runtime even if malformed database state claims otherwise. [src/shared/constants/spawnCapablePrefixes.ts:1-24]()

Examples in the supplied list include `/api/cli-tools/runtime/`, `/api/services/`, `/api/version-manager/`, `/api/tools/agent-bridge/`, `/api/plugins/`, `/api/local/`, `/api/skills/collect/`, and `/api/settings/mitm`. The list also includes exact CLI status and settings routes that reach process-spawning checks. It is not safe to treat `/api/cli-tools/` as one blanket prefix: the route-guard comments specifically distinguish spawn-capable entries from non-spawning sibling routes. [src/shared/constants/spawnCapablePrefixes.ts:26-67]()[src/server/authz/routeGuard.ts:34-50]()

`isSpawnCapableBypassPrefix` is imported by `routeGuard.ts`, but its definition is not included in the supplied excerpt. The source does establish that the runtime bypass predicate uses the spawn-capable deny-list to prevent these paths from becoming remotely bypassable. [src/server/authz/routeGuard.ts:24-29]()[src/shared/constants/spawnCapablePrefixes.ts:8-13]()

The repository check `check-route-guard-membership.ts` describes a quality gate that enumerates route files under spawn-capable roots and checks their resolved URL paths against the real local-only predicate. Its stated goal is to catch new spawn-capable routes that are not classified local-only. [scripts/check/check-route-guard-membership.ts:3-18]()[scripts/check/check-route-guard-membership.ts:48-84]()

### Natural-language risk to code entities

**Diagram: Spawn-capable host operations and the deny-list**

```mermaid
flowchart LR
    Risk["Host process or runtime execution"] --> Prefixes["SPAWN_CAPABLE_PREFIXES"]
    Prefixes --> CliRuntime["/api/cli-tools/runtime/"]
    Prefixes --> Services["/api/services/"]
    Prefixes --> VersionManager["/api/version-manager/"]
    Prefixes --> AgentBridge["/api/tools/agent-bridge/"]
    Prefixes --> Plugins["/api/plugins/"]
    Prefixes --> Skills["/api/skills/collect/"]
    Prefixes --> Mitm["/api/settings/mitm"]
    Prefixes --> Middleware["/api/middleware/"]
    Deny["isSpawnCapableBypassPrefix"] --> Runtime["isLocalOnlyBypassableByManageScope"]
    Prefixes --> Deny
    Runtime --> Decision["managementPolicy.evaluate"]
```

Sources: [src/shared/constants/spawnCapablePrefixes.ts:1-24]()[src/shared/constants/spawnCapablePrefixes.ts:26-67]()[src/server/authz/routeGuard.ts:24-29]()[src/server/authz/policies/management.ts:82-104]()

## Local-Only Bypass Rules

Local-only routes are guarded before the ordinary management-auth branches. In `managementPolicy.evaluate`, the guard checks whether a path is local-only and whether the request is loopback or private-LAN. If the request is neither, it can proceed only through the configured bypass path where that path is eligible; otherwise the policy returns a `LOCAL_ONLY` rejection. [src/server/authz/policies/management.ts:82-103]()

For a bypass-eligible path, the policy extracts the API key from the request without allowing a URL-borne key, validates it, loads its metadata, and checks its scopes. `/api/mcp/` accepts the narrow `mcp:connect` scope as well as management scope; other bypassable paths require `hasManageScope`. Successful decisions are labeled for auditing according to the privilege that granted access. [src/server/authz/policies/management.ts:104-138]()

The route-guard comments describe the bypass as opt-in per prefix through the live manage-scope bypass list, sourced from `getAuthzBypassSnapshot()`, and globally disableable through `localOnlyManageScopeBypassEnabled`. Unauthenticated requests to otherwise bypassable paths remain rejected. Spawn-capable prefixes remain ineligible for this bypass. [src/server/authz/routeGuard.ts:7-15]()[src/shared/constants/spawnCapablePrefixes.ts:1-13]()

The management policy also explicitly permits private-LAN requests past the initial local-only rejection condition. That is a separate locality condition from the manage-scope bypass; the supplied excerpt does not include the full implementation of `isPrivateLanRequest`, so its address-range rules are not expanded here. [src/server/authz/policies/management.ts:99-103]()

### Natural-language access modes to code entities

**Diagram: Local, LAN, and remote access through `managementPolicy.evaluate`**

```mermaid
flowchart TD
    Request["Request classified by classifyRoute"] --> Evaluate["managementPolicy.evaluate"]
    Evaluate --> PathCheck{"isLocalOnlyPath"}
    PathCheck -->|"No"| Management["Continue management policy"]
    PathCheck -->|"Yes"| PeerCheck{"isLoopbackRequest or isPrivateLanRequest"}
    PeerCheck -->|"Yes"| LocalAccess["Pass LOCAL_ONLY locality gate"]
    PeerCheck -->|"No"| Eligible{"isLocalOnlyBypassableByManageScope"}
    Eligible -->|"No"| Deny["Reject LOCAL_ONLY"]
    Eligible -->|"Yes"| Bearer["extractApiKey allowUrl false"]
    Bearer --> Validate["isValidApiKey and getApiKeyMetadata"]
    Validate --> Mcp{"Path starts /api/mcp/?"}
    Mcp -->|"Yes"| McpScope["hasMcpConnectOrManageScope"]
    Mcp -->|"No"| ManageScope["hasManageScope"]
    McpScope -->|"Granted"| AuditAllow["allow management_key"]
    ManageScope -->|"Granted"| AuditAllow
    McpScope -->|"Denied"| Deny
    ManageScope -->|"Denied"| Deny
    LocalAccess --> Management
    AuditAllow --> Management
```

Sources: [src/server/authz/policies/management.ts:82-103]()[src/server/authz/policies/management.ts:104-138]()

## CLI Machine Tokens

The supplied source identifies `requireOperatorCredential` as the gate for sensitive login-settings writes and states that API keys and access tokens cannot set the management password or toggle the login requirement. It does not include the implementation of CLI machine-token issuance, storage, validation, or CLI request construction. Those details should be documented from `src/lib/machineToken.ts`, `src/lib/middleware/cliTokenAuth.ts`, and the CLI token utilities before describing their token format or lifecycle. [src/app/api/settings/require-login/route.ts:29-45]()[src/app/api/settings/require-login/route.ts:114-142]()

Sources: [src/app/api/settings/require-login/route.ts:29-45]()[src/app/api/settings/require-login/route.ts:114-142]()

---

# Page: API Keys, Teams & Quota Pools

# API Keys, Teams & Quota Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/api-commands/combos.mjs](bin/cli/api-commands/combos.mjs)
- [docs/OMNIROUTE_ALLOCATION_HANDOFF.md](docs/OMNIROUTE_ALLOCATION_HANDOFF.md)
- [docs/OMNIROUTE_QUOTA_TELEMETRY.md](docs/OMNIROUTE_QUOTA_TELEMETRY.md)
- [docs/OMNIROUTE_ROUTING_POLICY.md](docs/OMNIROUTE_ROUTING_POLICY.md)
- [open-sse/services/combo/pinRecovery.ts](open-sse/services/combo/pinRecovery.ts)
- [open-sse/utils/error.ts](open-sse/utils/error.ts)
- [scripts/check/omniroute-verify.mjs](scripts/check/omniroute-verify.mjs)
- [scripts/cli/generate-api-commands.mjs](scripts/cli/generate-api-commands.mjs)
- [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx](src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx)
- [src/app/api/keys/[id]/route.ts](src/app/api/keys/[id]/route.ts)
- [src/app/api/keys/route.ts](src/app/api/keys/route.ts)
- [src/app/api/omniroute/route/preview/route.ts](src/app/api/omniroute/route/preview/route.ts)
- [src/app/api/omniroute/status/route.ts](src/app/api/omniroute/status/route.ts)
- [src/app/api/quota/groups/[id]/route.ts](src/app/api/quota/groups/[id]/route.ts)
- [src/app/api/quota/groups/route.ts](src/app/api/quota/groups/route.ts)
- [src/app/api/quota/pools/[id]/route.ts](src/app/api/quota/pools/[id]/route.ts)
- [src/app/api/quota/pools/[id]/usage/route.ts](src/app/api/quota/pools/[id]/usage/route.ts)
- [src/app/api/quota/pools/route.ts](src/app/api/quota/pools/route.ts)
- [src/app/api/sync/cloud/route.ts](src/app/api/sync/cloud/route.ts)
- [src/lib/cloudSync.stub.ts](src/lib/cloudSync.stub.ts)
- [src/lib/cloudSync.ts](src/lib/cloudSync.ts)
- [src/lib/db/apiKeyColumnFallbacks.ts](src/lib/db/apiKeyColumnFallbacks.ts)
- [src/lib/db/apiKeys.ts](src/lib/db/apiKeys.ts)
- [src/lib/db/apiKeys/permissionsUpdate.ts](src/lib/db/apiKeys/permissionsUpdate.ts)
- [src/lib/db/apiKeys/rowParsers.ts](src/lib/db/apiKeys/rowParsers.ts)
- [src/lib/quota/burnRate.ts](src/lib/quota/burnRate.ts)
- [src/lib/quota/quotaKey.ts](src/lib/quota/quotaKey.ts)
- [src/shared/schemas/quota.ts](src/shared/schemas/quota.ts)
- [src/shared/utils/apiKeyPolicy.ts](src/shared/utils/apiKeyPolicy.ts)
- [src/shared/validation/schemas/cloud.ts](src/shared/validation/schemas/cloud.ts)
- [src/shared/validation/schemas/keys.ts](src/shared/validation/schemas/keys.ts)
- [src/sse/handlers/comboCredentialAvailability.ts](src/sse/handlers/comboCredentialAvailability.ts)
- [tests/e2e/memory-settings.spec.ts](tests/e2e/memory-settings.spec.ts)
- [tests/e2e/protocol-visibility.spec.ts](tests/e2e/protocol-visibility.spec.ts)
- [tests/integration/api-keys.test.ts](tests/integration/api-keys.test.ts)
- [tests/unit/9303-recovery-hint-all-targets-skipped.test.ts](tests/unit/9303-recovery-hint-all-targets-skipped.test.ts)
- [tests/unit/api-key-policy.test.ts](tests/unit/api-key-policy.test.ts)
- [tests/unit/api-keys-blocked-models-schema.test.ts](tests/unit/api-keys-blocked-models-schema.test.ts)
- [tests/unit/api-keys-create-no-hang-6570.test.ts](tests/unit/api-keys-create-no-hang-6570.test.ts)
- [tests/unit/apikeypolicy-quota-only.test.ts](tests/unit/apikeypolicy-quota-only.test.ts)
- [tests/unit/apikeys-row-parsers-split.test.ts](tests/unit/apikeys-row-parsers-split.test.ts)
- [tests/unit/bare-403-neutral.test.ts](tests/unit/bare-403-neutral.test.ts)
- [tests/unit/cli-api-generator-ref-params.test.ts](tests/unit/cli-api-generator-ref-params.test.ts)
- [tests/unit/combo-auth-rejected-recovery-18360.test.ts](tests/unit/combo-auth-rejected-recovery-18360.test.ts)
- [tests/unit/combo-credential-availability.test.ts](tests/unit/combo-credential-availability.test.ts)
- [tests/unit/combo-recovery-quota-10966.test.ts](tests/unit/combo-recovery-quota-10966.test.ts)
- [tests/unit/combo-weighted-all-targets-cooling-down.test.ts](tests/unit/combo-weighted-all-targets-cooling-down.test.ts)
- [tests/unit/combo/pin-recovery.test.ts](tests/unit/combo/pin-recovery.test.ts)
- [tests/unit/error-config.test.ts](tests/unit/error-config.test.ts)
- [tests/unit/quota-catalog-filter.test.ts](tests/unit/quota-catalog-filter.test.ts)
- [tests/unit/quota-exclusivity-reconcile.test.ts](tests/unit/quota-exclusivity-reconcile.test.ts)
- [tests/unit/quota-group-scope.test.ts](tests/unit/quota-group-scope.test.ts)
- [tests/unit/quota-groups-route.test.ts](tests/unit/quota-groups-route.test.ts)
- [tests/unit/quota-key-resolve.test.ts](tests/unit/quota-key-resolve.test.ts)
- [tests/unit/quota-pool-update-full.test.ts](tests/unit/quota-pool-update-full.test.ts)
- [tests/unit/quota-pool-usage-summed-budget.test.ts](tests/unit/quota-pool-usage-summed-budget.test.ts)
- [tests/unit/quota-sharing-fixes.test.ts](tests/unit/quota-sharing-fixes.test.ts)
- [tests/unit/security/cloudsync-signature-fail-open-13679.test.ts](tests/unit/security/cloudsync-signature-fail-open-13679.test.ts)
- [tests/unit/stream-failure-499-classification.test.ts](tests/unit/stream-failure-499-classification.test.ts)

</details>



## Purpose and scope

This page describes API key metadata and policy enforcement, the management UI and HTTP routes, and how quota pools scope keys to provider connections and groups. The available code shows pool-to-key ownership through `allowedQuotas`; it does not establish a separate team entity as the budget owner. [src/lib/db/apiKeys.ts:115-158](), [src/lib/quota/quotaKey.ts:20-35]()

Sources: [src/lib/db/apiKeys.ts:115-158](), [src/lib/quota/quotaKey.ts:20-35]()

## API Key Storage and Policy

API key persistence and policy-related operations are centered in `src/lib/db/apiKeys.ts`. Its metadata shape includes model, combo, connection, quota, schedule, rate-limit, scope, and usage-limit fields. [src/lib/db/apiKeys.ts:104-158]()

### Key Metadata and Attributes

`ApiKeyMetadata` describes the policy and status fields associated with a key. The database module imports secret-at-rest helpers, model-permission helpers, row parsers, and permission-update normalization; the metadata interface itself includes `keyHash`, but the provided excerpt does not show the storage or verification implementation for that field. [src/lib/db/apiKeys.ts:29-39](), [src/lib/db/apiKeys.ts:51-90](), [src/lib/db/apiKeys.ts:115-158]()

| Attribute | Role |
|---|---|
| `id`, `name`, `machineId` | Key identity and associated machine identifier. [src/lib/db/apiKeys.ts:115-120]() |
| `modelAccessMode`, `allowedModels`, `blockedModels` | Model access policy. [src/lib/db/apiKeys.ts:119-123]() |
| `allowedCombos`, `allowedConnections`, `preferredConnections` | Combo and provider-connection restrictions or preferences. [src/lib/db/apiKeys.ts:120-124]() |
| `allowedQuotas` | Quota-pool IDs associated with the key. [src/lib/db/apiKeys.ts:123-126]() |
| `noLog`, `autoResolve`, `isActive`, `isBanned` | Logging, resolution, and key-status controls. [src/lib/db/apiKeys.ts:124-140]() |
| `accessSchedule`, request limits, `rateLimits`, `maxSessions` | Time-window and request/session controls. [src/lib/db/apiKeys.ts:127-135]() |
| `expiresAt`, `revokedAt`, `ipAllowlist`, `scopes`, `allowedEndpoints` | Expiration, revocation, network, scope, and endpoint policy fields. [src/lib/db/apiKeys.ts:135-143]() |
| `usageLimitEnabled`, `dailyUsageLimitUsd`, `weeklyUsageLimitUsd`, `fiveHourUsageLimitUsd` | Usage-based spending-limit settings. [src/lib/db/apiKeys.ts:146-152]() |
| `catalogScope`, `forcedModel`, `allowAutoCombos`, `compressionEnabled` | Catalog and request behavior settings. [src/lib/db/apiKeys.ts:152-158]() |

The key schema validates creation fields and adds cross-field constraints: `modelAccessMode: "all"` cannot be combined with a nonempty `allowedModels`; `lease:exclusive` requires explicit `allowedConnections`; and preferred connections must be included in the allowed-connection list when both are provided. [src/shared/validation/schemas/keys.ts:22-51](), [src/shared/validation/schemas/keys.ts:62-93]()

`src/lib/db/apiKeys.ts` imports `encryptApiKeySecret`, `decryptApiKeySecret`, and `backfillApiKeySecretsAtRest`, as well as `opaqueTokenFingerprint` and `timingSafeCompare`. These imports identify the secret-handling and comparison helpers used by the module; the supplied excerpt does not include their call sites or implementation details. [src/lib/db/apiKeys.ts:9-18](), [src/lib/db/apiKeys.ts:29-39]()

### API Key Creation and Updates

`GET /api/keys` and `POST /api/keys` are implemented in `src/app/api/keys/route.ts`; `GET` and `PATCH` for an individual key are implemented in `src/app/api/keys/[id]/route.ts`. The collection routes call `requireManagementAuth`, validate create requests, and use database-layer key functions. [src/app/api/keys/route.ts:2-29](), [src/app/api/keys/route.ts:76-100](), [src/app/api/keys/route.ts:143-180](), [src/app/api/keys/[id]/route.ts:1-28](), [src/app/api/keys/[id]/route.ts:51-76]()

The collection `POST` supports a policy-based creation branch: it validates with `createKeyFromPolicySchema`, normalizes self-service scopes, checks authorization for management-scoped keys, then calls `createApiKeyFromPolicy`. The other create branch validates with `createKeySchema` and obtains the machine ID server-side. [src/app/api/keys/route.ts:103-140](), [src/app/api/keys/route.ts:143-183]()

`PATCH /api/keys/[id]` validates its body, checks management-scope authorization, builds a partial permissions payload, and calls `updateApiKeyPermissions` when that payload is nonempty. Self-service-only changes are handled separately. [src/app/api/keys/[id]/route.ts:51-76](), [src/app/api/keys/[id]/route.ts:116-167]()

### API Key Policy Enforcement

`src/shared/utils/apiKeyPolicy.ts` documents itself as shared middleware for `/v1/*` endpoints that accept a model parameter. Its imports show the policy dependencies: API-key resolution and metadata, model access, budget and quota checks, token limits, rate limiting, and quota-key scope resolution. [src/shared/utils/apiKeyPolicy.ts:1-8](), [src/shared/utils/apiKeyPolicy.ts:11-45]()

The module exports `DEFAULT_RATE_LIMITS` as an empty list, meaning there is no implicit per-key request cap by default. `buildDefaultRateLimits` can construct daily, weekly, and monthly rules from an environment-provided daily limit. [src/shared/utils/apiKeyPolicy.ts:47-74]()

`isWithinSchedule` checks the current time and weekday against an enabled schedule in its configured timezone. Invalid timezones fail open; overnight ranges are supported. [src/shared/utils/apiKeyPolicy.ts:126-190]()

The policy module imports `errorResponse`, `buildErrorBody`, and `sanitizeErrorMessage` for constructing policy responses. The error utility’s `buildErrorBody` sanitizes the message and any supplied upstream details before returning an OpenAI-compatible error body. [src/shared/utils/apiKeyPolicy.ts:24-29](), [open-sse/utils/error.ts:59-99]()

**Request policy path: named code entities**

```mermaid
flowchart TD
    A["/v1 request with model"] --> B["extractApiKey / resolveClientApiKey"]
    B --> C["getApiKeyMetadata"]
    C --> D["isModelAllowedForKey"]
    C --> E["checkBudget / checkKeyQuota"]
    C --> F["checkTokenLimits / checkRateLimit"]
    C --> G["isWithinSchedule"]
    E --> H["resolveQuotaKeyScope"]
    D --> I["Policy decision"]
    E --> I
    F --> I
    G --> I
    I --> J["Allow request or return policy response"]
    J --> K["errorResponse / buildErrorBody"]
    K --> L["sanitizeErrorMessage"]
```

Sources: [src/shared/utils/apiKeyPolicy.ts:1-8](), [src/shared/utils/apiKeyPolicy.ts:11-45](), [src/shared/utils/apiKeyPolicy.ts:126-190](), [open-sse/utils/error.ts:59-99]()

## Key Management UI and Routes

The key management page is implemented by `ApiManagerPageClient` in `src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx`. Its state includes the key list, loading and creation state, key-reveal settings, filters, and quota-pool grouping. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:106-133]()

### UI Components and State

The page imports shared UI components and key-policy editors, and keeps key records in the `keys` state. `revealedKeys` stores fully revealed key strings fetched on demand, while `visibleKeys` tracks which rows are currently shown as visible; keys default to masked. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:3-30](), [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:64-98](), [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:106-133]()

| UI state | Purpose |
|---|---|
| `keys`, `loading`, `pageError` | Key list and page loading/error state. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:113-118]() |
| `showAddModal`, `createdKey`, `isSubmitting` | Key creation flow state. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:115-118]() |
| `revealedKeys`, `visibleKeys`, `allowKeyReveal` | On-demand reveal and per-row visibility state. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:122-126]() |
| `searchQuery`, `activeOnly`, `statusFilter`, `typeFilter` | Key-list search and filtering state. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:129-133]() |
| `quotaPoolGroup` | UI state for grouping by quota pool. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:129-134]() |

The page also imports `KeyPolicySixTabEditor`, template-management components, and helper functions for key status, counts, visibility, and provider/model permission summaries. [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:27-45]()

### API Endpoints for Management

| Route | Behavior |
|---|---|
| `GET /api/keys` | Requires management auth, parses pagination, fetches key records, adds self-service settings, masks key values, and returns an `allowKeyReveal` flag. [src/app/api/keys/route.ts:32-45](), [src/app/api/keys/route.ts:76-100]() |
| `POST /api/keys` | Requires management auth; supports policy-based creation or validated basic creation. [src/app/api/keys/route.ts:103-140](), [src/app/api/keys/route.ts:143-180]() |
| `GET /api/keys/[id]` | Requires management auth and returns the key with its value masked. [src/app/api/keys/[id]/route.ts:25-49]() |
| `PATCH /api/keys/[id]` | Requires management auth, validates the partial update, applies permission changes, and handles self-service settings. [src/app/api/keys/[id]/route.ts:51-76](), [src/app/api/keys/[id]/route.ts:116-167]() |

The list route masks keys with `maskStoredApiKey`; the detail route masks a string value to its first eight and last four characters. The UI declares an on-demand reveal path at `/api/keys/{id}/reveal`, but the implementation of that route is not included in the supplied files. [src/app/api/keys/route.ts:24](), [src/app/api/keys/route.ts:86-96](), [src/app/api/keys/[id]/route.ts:38-44](), [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:122-125]()

**Management flow: UI names to route and database entities**

```mermaid
flowchart LR
    A["ApiManagerPageClient"] --> B["GET /api/keys"]
    B --> C["requireManagementAuth"]
    C --> D["getApiKeys / getApiKeysCount"]
    D --> E["maskStoredApiKey"]
    E --> A
    A --> F["POST /api/keys"]
    F --> G["createKeySchema or createKeyFromPolicySchema"]
    G --> H["createApiKey or createApiKeyFromPolicy"]
    A --> I["PATCH /api/keys/[id]"]
    I --> J["updateKeyPermissionsSchema"]
    J --> K["updateApiKeyPermissions"]
```

Sources: [src/app/(dashboard)/dashboard/api-manager/ApiManagerPageClient.tsx:106-133](), [src/app/api/keys/route.ts:2-29](), [src/app/api/keys/route.ts:76-100](), [src/app/api/keys/route.ts:103-140](), [src/app/api/keys/route.ts:143-183](), [src/app/api/keys/[id]/route.ts:51-76](), [src/app/api/keys/[id]/route.ts:116-167]()

## Quota Pools and Key-to-Team Budget Ownership

Quota pools connect API-key policy to provider connections and quota groups. A key’s `allowedQuotas` contains pool IDs; `resolveQuotaKeyScope` expands those pool IDs to connection IDs, provider slugs, and group slugs. [src/lib/db/apiKeys.ts:115-158](), [src/lib/quota/quotaKey.ts:20-35](), [src/lib/quota/quotaKey.ts:58-80]()

The pool schema permits a primary `connectionId`, optional multiple `connectionIds`, a name, allocations, and an optional `groupId`. Pool updates can change allocations, exclusivity, group, and connection IDs. [src/shared/schemas/quota.ts:12-34]()

### Quota Pool Structure

The provided pool schema and update route establish these fields and operations:

| Field | Meaning in the supplied code |
|---|---|
| `id` | Pool identifier used by pool lookup and update routes. [src/app/api/quota/pools/[id]/route.ts:24-36]() |
| `groupId` | Associates a pool with a group. [src/shared/schemas/quota.ts:12-19]() |
| `connectionId`, `connectionIds` | Primary and optional member provider-connection IDs. [src/shared/schemas/quota.ts:12-26](), [src/shared/schemas/quota.ts:28-34]() |
| `allocations` | Pool allocations; the update route reads `apiKeyId` values from allocations when reconciling exclusivity. [src/shared/schemas/quota.ts:12-18](), [src/app/api/quota/pools/[id]/route.ts:55-66](), [src/app/api/quota/pools/[id]/route.ts:100-109]() |
| `exclusive` | Optional pool-update flag that triggers reconciliation of affected keys’ `allowedQuotas`. [src/shared/schemas/quota.ts:28-34](), [src/app/api/quota/pools/[id]/route.ts:55-66](), [src/app/api/quota/pools/[id]/route.ts:100-109]() |

The pool detail route requires management authentication. Its `PATCH` validates with `PoolUpdateSchema`, updates the pool, reconciles key quota membership when `exclusive` is explicitly present, and records an audit event. [src/app/api/quota/pools/[id]/route.ts:1-20](), [src/app/api/quota/pools/[id]/route.ts:43-120]()

### Resolving API Key Scope to Quota Pools

`resolveQuotaKeyScope(allowedQuotas)` returns a `QuotaKeyScope` containing `connectionIds`, `providers`, and `poolSlugs`. Empty input returns empty arrays. For each resolvable pool, it collects the pool’s group ID, then expands to all pools in each distinct group and aggregates usable connections and provider slugs. [src/lib/quota/quotaKey.ts:20-35](), [src/lib/quota/quotaKey.ts:58-80](), [src/lib/quota/quotaKey.ts:82-142]()

Despite its field name, `poolSlugs` contains group slugs, not individual pool-name slugs. A group slug is included only if at least one valid provider connection was found in the group. Missing pools and connections contribute nothing. [src/lib/quota/quotaKey.ts:26-35](), [src/lib/quota/quotaKey.ts:72-80](), [src/lib/quota/quotaKey.ts:93-140]()

`constrainConnectionsToQuota(existing, quotaConnectionIds)` leaves the existing list unchanged for a non-quota key, uses the quota list when no prior connection constraint exists, and intersects the lists when both are nonempty. [src/lib/quota/quotaKey.ts:37-56]()

Quota-exclusive enforcement is also covered by tests: a key with an allowed pool can use the corresponding `qtSd/...` virtual model, while a raw model name is rejected with a `QUOTA_ONLY` response. The tests additionally cover a virtual model belonging to another pool, empty `allowedQuotas`, and a dangling pool ID. [tests/unit/apikeypolicy-quota-only.test.ts:4-14]()

### Exclusivity Reconciliation

When a pool update explicitly includes `exclusive`, the route captures the previous allocation key IDs, updates the pool, extracts the next allocation key IDs, and calls `reconcilePoolExclusivity`. [src/app/api/quota/pools/[id]/route.ts:55-66](), [src/app/api/quota/pools/[id]/route.ts:100-109]()

`reconcilePoolExclusivity` updates affected keys’ `allowedQuotas`: with exclusivity enabled, it adds the pool ID to newly allocated keys and removes it from keys no longer allocated; with exclusivity disabled, it removes the pool ID from affected keys. It skips writes when the set has not changed and silently skips missing keys. [src/lib/quota/quotaKey.ts:148-160](), [src/lib/quota/quotaKey.ts:162-172]()

**Quota membership flow: group scope and exclusivity reconciliation**

```mermaid
flowchart TD
    A["ApiKeyMetadata.allowedQuotas"] --> B["resolveQuotaKeyScope"]
    B --> C["getPool(poolId)"]
    C --> D["pool.groupId"]
    D --> E["getPoolsByGroup(groupId)"]
    E --> F["getCachedProviderConnectionById(connId)"]
    F --> G["QuotaKeyScope.connectionIds / providers / poolSlugs"]
    G --> H["constrainConnectionsToQuota"]

    I["PATCH /api/quota/pools/[id]"] --> J["PoolUpdateSchema"]
    J --> K["updatePool"]
    K --> L["reconcilePoolExclusivity"]
    L --> M["updateApiKeyPermissions"]
    M --> A
```

Sources: [src/lib/db/apiKeys.ts:115-158](), [src/lib/quota/quotaKey.ts:10-14](), [src/lib/quota/quotaKey.ts:20-35](), [src/lib/quota/quotaKey.ts:37-56](), [src/lib/quota/quotaKey.ts:82-142](), [src/lib/quota/quotaKey.ts:148-172](), [src/app/api/quota/pools/[id]/route.ts:43-120](), [src/shared/schemas/quota.ts:28-34]()

---

# Page: Error Sanitization, Stealth & MITM Inspector

# Error Sanitization, Stealth & MITM Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md](changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md)
- [changelog.d/fixes/19480-mitm-hosts-exact-remove.md](changelog.d/fixes/19480-mitm-hosts-exact-remove.md)
- [changelog.d/maintenance/19066-drop-react18-json-view.md](changelog.d/maintenance/19066-drop-react18-json-view.md)
- [config/quality/dependency-allowlist.json](config/quality/dependency-allowlist.json)
- [docs/frameworks/AGENTBRIDGE.md](docs/frameworks/AGENTBRIDGE.md)
- [docs/frameworks/TRAFFIC_INSPECTOR.md](docs/frameworks/TRAFFIC_INSPECTOR.md)
- [docs/openapi.yaml](docs/openapi.yaml)
- [docs/security/EGRESS_POLICY.md](docs/security/EGRESS_POLICY.md)
- [docs/security/ERROR_SANITIZATION.md](docs/security/ERROR_SANITIZATION.md)
- [electron/package-lock.json](electron/package-lock.json)
- [electron/package.json](electron/package.json)
- [llm.txt](llm.txt)
- [next.config.mjs](next.config.mjs)
- [open-sse/package.json](open-sse/package.json)
- [open-sse/services/contextHandoff.ts](open-sse/services/contextHandoff.ts)
- [open-sse/services/reasoningTokenBuffer.ts](open-sse/services/reasoningTokenBuffer.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app/(dashboard)/dashboard/tools/agent-bridge/hooks/useMitmSudoPrompt.tsx](src/app/(dashboard)/dashboard/tools/agent-bridge/hooks/useMitmSudoPrompt.tsx)
- [src/app/api/cli-tools/antigravity-mitm/route.ts](src/app/api/cli-tools/antigravity-mitm/route.ts)
- [src/app/api/token-health/route.ts](src/app/api/token-health/route.ts)
- [src/app/api/tools/agent-bridge/agents/[id]/detect/route.ts](src/app/api/tools/agent-bridge/agents/[id]/detect/route.ts)
- [src/app/api/tools/agent-bridge/agents/[id]/dns/route.ts](src/app/api/tools/agent-bridge/agents/[id]/dns/route.ts)
- [src/app/api/tools/agent-bridge/agents/[id]/mappings/route.ts](src/app/api/tools/agent-bridge/agents/[id]/mappings/route.ts)
- [src/app/api/tools/agent-bridge/agents/[id]/route.ts](src/app/api/tools/agent-bridge/agents/[id]/route.ts)
- [src/app/api/tools/agent-bridge/agents/route.ts](src/app/api/tools/agent-bridge/agents/route.ts)
- [src/app/api/tools/agent-bridge/bypass/route.ts](src/app/api/tools/agent-bridge/bypass/route.ts)
- [src/app/api/tools/agent-bridge/cert/download/route.ts](src/app/api/tools/agent-bridge/cert/download/route.ts)
- [src/app/api/tools/agent-bridge/cert/regenerate/route.ts](src/app/api/tools/agent-bridge/cert/regenerate/route.ts)
- [src/app/api/tools/agent-bridge/cert/route.ts](src/app/api/tools/agent-bridge/cert/route.ts)
- [src/app/api/tools/agent-bridge/diagnose/route.ts](src/app/api/tools/agent-bridge/diagnose/route.ts)
- [src/app/api/tools/agent-bridge/server/route.ts](src/app/api/tools/agent-bridge/server/route.ts)
- [src/app/api/tools/agent-bridge/state/route.ts](src/app/api/tools/agent-bridge/state/route.ts)
- [src/mitm/cert/activeCert.ts](src/mitm/cert/activeCert.ts)
- [src/mitm/cert/generate.ts](src/mitm/cert/generate.ts)
- [src/mitm/cert/install.ts](src/mitm/cert/install.ts)
- [src/mitm/cert/regenerate.ts](src/mitm/cert/regenerate.ts)
- [src/mitm/cert/rootCa.ts](src/mitm/cert/rootCa.ts)
- [src/mitm/dns/dnsConfig.ts](src/mitm/dns/dnsConfig.ts)
- [src/mitm/manager.stub.ts](src/mitm/manager.stub.ts)
- [src/mitm/manager.ts](src/mitm/manager.ts)
- [src/mitm/privilegedMitmStep.ts](src/mitm/privilegedMitmStep.ts)
- [src/mitm/repair.ts](src/mitm/repair.ts)
- [src/mitm/stopDnsTeardown.ts](src/mitm/stopDnsTeardown.ts)
- [src/mitm/sudoGate.ts](src/mitm/sudoGate.ts)
- [src/mitm/systemCommands.ts](src/mitm/systemCommands.ts)
- [tests/unit/agent-bridge-cert-download-active-ca.test.ts](tests/unit/agent-bridge-cert-download-active-ca.test.ts)
- [tests/unit/agent-bridge-cert-regenerate-force-10467.test.ts](tests/unit/agent-bridge-cert-regenerate-force-10467.test.ts)
- [tests/unit/agent-bridge-cert-trust-mismatch.test.ts](tests/unit/agent-bridge-cert-trust-mismatch.test.ts)
- [tests/unit/agent-bridge-cert-trust-sudo-gate.test.ts](tests/unit/agent-bridge-cert-trust-sudo-gate.test.ts)
- [tests/unit/agent-bridge-dns-params-7271.test.ts](tests/unit/agent-bridge-dns-params-7271.test.ts)
- [tests/unit/agent-bridge-dns-sudo-gate.test.ts](tests/unit/agent-bridge-dns-sudo-gate.test.ts)
- [tests/unit/agentbridge-antigravity-cert-hosts-6494.test.ts](tests/unit/agentbridge-antigravity-cert-hosts-6494.test.ts)
- [tests/unit/cli-mitm-schema.test.ts](tests/unit/cli-mitm-schema.test.ts)
- [tests/unit/combo-context-relay.test.ts](tests/unit/combo-context-relay.test.ts)
- [tests/unit/combo-routing-engine.test.ts](tests/unit/combo-routing-engine.test.ts)
- [tests/unit/combo-strategies.test.ts](tests/unit/combo-strategies.test.ts)
- [tests/unit/context-handoff.test.ts](tests/unit/context-handoff.test.ts)
- [tests/unit/dns-config-generic.test.ts](tests/unit/dns-config-generic.test.ts)
- [tests/unit/dockerignore-docs-coverage.test.ts](tests/unit/dockerignore-docs-coverage.test.ts)
- [tests/unit/electron-lockfile-closure-18452.test.ts](tests/unit/electron-lockfile-closure-18452.test.ts)
- [tests/unit/electron-lockfile-peers-18781.test.ts](tests/unit/electron-lockfile-peers-18781.test.ts)
- [tests/unit/encryption.spec.ts](tests/unit/encryption.spec.ts)
- [tests/unit/error-message-sanitization.test.ts](tests/unit/error-message-sanitization.test.ts)
- [tests/unit/mitm-cert-install-mode-9442.test.ts](tests/unit/mitm-cert-install-mode-9442.test.ts)
- [tests/unit/mitm-cert-mac-fingerprint.test.ts](tests/unit/mitm-cert-mac-fingerprint.test.ts)
- [tests/unit/mitm-cert-regenerate-mode-aware.test.ts](tests/unit/mitm-cert-regenerate-mode-aware.test.ts)
- [tests/unit/mitm-dns-rollback-failed-start.test.ts](tests/unit/mitm-dns-rollback-failed-start.test.ts)
- [tests/unit/mitm-dns-win32-sudo-fold-11430.test.ts](tests/unit/mitm-dns-win32-sudo-fold-11430.test.ts)
- [tests/unit/mitm-hosts-remove-exact-lines.test.ts](tests/unit/mitm-hosts-remove-exact-lines.test.ts)
- [tests/unit/mitm-manager-stub.test.ts](tests/unit/mitm-manager-stub.test.ts)
- [tests/unit/mitm-settings-and-repair-active-ca.test.ts](tests/unit/mitm-settings-and-repair-active-ca.test.ts)
- [tests/unit/mitm-stop-dns-before-kill-1809.test.ts](tests/unit/mitm-stop-dns-before-kill-1809.test.ts)
- [tests/unit/mitm-systemCommands-no-sudo.test.ts](tests/unit/mitm-systemCommands-no-sudo.test.ts)
- [tests/unit/model-output-cap-synced-fallthrough-6714.test.ts](tests/unit/model-output-cap-synced-fallthrough-6714.test.ts)
- [tests/unit/next-config.test.ts](tests/unit/next-config.test.ts)
- [tests/unit/reasoning-min-budget-floor.test.ts](tests/unit/reasoning-min-budget-floor.test.ts)
- [tests/unit/reasoning-probe-truncated-response-10281.test.ts](tests/unit/reasoning-probe-truncated-response-10281.test.ts)
- [tests/unit/reasoning-token-buffer-6274.test.ts](tests/unit/reasoning-token-buffer-6274.test.ts)
- [tests/unit/reasoning-token-buffer-9507.test.ts](tests/unit/reasoning-token-buffer-9507.test.ts)
- [tests/unit/repro-6524.test.ts](tests/unit/repro-6524.test.ts)
- [tests/unit/t23-t24-fallback-resilience.test.ts](tests/unit/t23-t24-fallback-resilience.test.ts)
- [tests/unit/universal-handoff.test.ts](tests/unit/universal-handoff.test.ts)
- [tests/unit/windows-cert-identity-7275.test.ts](tests/unit/windows-cert-identity-7275.test.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page details OmniRoute's mechanisms for error message sanitization, maintaining stealth and identity, and the Man-in-the-Middle (MITM) Inspector. It covers the policy for scrubbing sensitive information from error messages, how headers are managed to control identity, the MITM manager's role in intercepting traffic, certificate installation, DNS configuration, and the functionalities of AgentBridge and Traffic Inspector [CHANGELOG.md:19-20](), [docs/openapi.yaml:97-111]().

## Error Message Sanitization Policy

OmniRoute implements a robust error sanitization policy to prevent sensitive information from leaking through API responses. This is crucial for security and privacy, especially when proxying requests to various LLM providers. The policy ensures that internal errors, file paths, credentials, and raw account metadata are not exposed to the client [CHANGELOG.md:19-20](), [docs/security/ERROR_SANITIZATION.md]().

The core logic for system-wide transformations, including error sanitization, resides in `open-sse/services/systemTransforms.ts` and is verified by unit tests in `tests/unit/error-message-sanitization.test.ts` [open-sse/services/systemTransforms.ts](), [tests/unit/error-message-sanitization.test.ts](). These transformations can be configured per provider and include operations like dropping paragraphs containing specific needles, dropping paragraphs starting with certain prefixes, replacing text, and obfuscating words [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:94-182]().

For example, transformation pipelines handle:
*   `drop_paragraph_if_contains`: Removes paragraphs that contain specific keywords or URLs, such as those related to internal provider infrastructure or telemetry [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:100-106]().
*   `drop_paragraph_if_starts_with`: Removes paragraphs that start with specific identity prefixes [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:108-111]().
*   `replace_text`: Replaces specific phrases to generalize identity [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:112-117]().
*   `obfuscate_words`: Replaces sensitive vendor words with generic terms across system messages, user messages, and tool definitions [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:119-122]().

### System Transforms & Sanitization Pipeline

```mermaid
graph TD
    Incoming["Incoming Request / Response"] --> SystemTransforms["open-sse/services/systemTransforms.ts"];
    SystemTransforms --> DropContains["drop_paragraph_if_contains"];
    SystemTransforms --> DropStarts["drop_paragraph_if_starts_with"];
    SystemTransforms --> ReplaceText["replace_text"];
    SystemTransforms --> ObfuscateWords["obfuscate_words"];
    SystemTransforms --> CcBridge["open-sse/services/ccBridgeTransforms.ts"];
    SystemTransforms --> ClaudeObfuscation["open-sse/services/claudeCodeObfuscation.ts"];
    DropContains --> Sanitized["Sanitized Payload"];
    DropStarts --> Sanitized;
    ReplaceText --> Sanitized;
    ObfuscateWords --> Sanitized;
    CcBridge --> Sanitized;
    ClaudeObfuscation --> Sanitized;
```
Sources:
- [CHANGELOG.md:19-20]()
- [docs/security/ERROR_SANITIZATION.md]()
- [open-sse/services/systemTransforms.ts]()
- [tests/unit/error-message-sanitization.test.ts]()
- [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:94-182]()
- [open-sse/services/ccBridgeTransforms.ts]()
- [open-sse/services/claudeCodeObfuscation.ts]()

## Stealth & Identity Headers

OmniRoute manages headers to control the identity presented to upstream providers and to ensure that client-specific headers do not leak. This is part of the broader system transformations framework [open-sse/services/systemTransforms.ts]().

The `ccBridgeTransforms.ts` file defines specific transformations for the Anthropic-compatible CC bridge, including injecting billing headers and obfuscating client-specific identifiers [open-sse/services/ccBridgeTransforms.ts](). A notable example is the `inject_billing_header` operation, which adds an `X-Anthropic-Client-CCH` header to requests. This header contains a client-computed hash (CCH) derived from the first user message, along with an entrypoint and version format [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:173-178]().

The `claudeCodeObfuscation.ts` service specifically handles obfuscating terms related to IDE agents to prevent upstream providers from identifying the specific client application [open-sse/services/claudeCodeObfuscation.ts]().

Sources:
- [open-sse/services/systemTransforms.ts]()
- [open-sse/services/ccBridgeTransforms.ts]()
- [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:173-178]()
- [open-sse/services/claudeCodeObfuscation.ts]()

## MITM Manager & Sudo Gate

The Man-in-the-Middle (MITM) Manager is a core component of OmniRoute's Traffic Inspector and AgentBridge functionalities, located in `src/mitm/manager.ts` (with fallback stubbing via `src/mitm/manager.stub.ts` for environments like Docker where native MITM cannot execute directly) [src/mitm/manager.ts](), [src/mitm/manager.stub.ts](), [next.config.mjs:136-146]().

The MITM Manager provides functionalities such as:
*   **Lifecycle Control**: Starting and stopping the proxy server instance [src/mitm/manager.ts]().
*   **Certificate & DNS Coordination**: Orchestrating root CA generation and DNS record redirection [src/mitm/manager.ts]().
*   **Bypass Lists**: Specifying domains or hosts that must be excluded from interception [src/mitm/manager.ts]().
*   **Sudo Gate**: Managing elevated system privileges required for administrative network operations via `src/mitm/sudoGate.ts` and `src/mitm/systemCommands.ts` [src/mitm/sudoGate.ts](), [src/mitm/systemCommands.ts]().

Sources:
- [src/mitm/manager.ts]()
- [src/mitm/manager.stub.ts]()
- [next.config.mjs:136-146]()
- [src/mitm/sudoGate.ts]()
- [src/mitm/systemCommands.ts]()

## Certificate Installation & Management

For OmniRoute's MITM proxy to intercept HTTPS traffic, a trusted root CA certificate must be installed on the client system [src/mitm/cert/install.ts](). 

The certificate installation pipeline involves:
*   **Generation**: Root CA generation is handled by `src/mitm/cert/generate.ts` [src/mitm/cert/generate.ts]().
*   **Installation**: System trust store installation is managed by `src/mitm/cert/install.ts` utilizing `src/mitm/sudoGate.ts` [src/mitm/cert/install.ts](), [src/mitm/sudoGate.ts]().
*   **Active Certificate Tracking**: The `src/mitm/cert/activeCert.ts` module tracks the currently loaded active CA certificate [src/mitm/cert/activeCert.ts]().
*   **API Control**: Endpoints such as `src/app/api/tools/agent-bridge/cert/route.ts` and `src/app/api/tools/agent-bridge/cert/regenerate/route.ts` expose these capabilities to the dashboard and API clients [src/app/api/tools/agent-bridge/cert/route.ts](), [src/app/api/tools/agent-bridge/cert/regenerate/route.ts]().

Sources:
- [src/mitm/cert/install.ts]()
- [src/mitm/cert/generate.ts]()
- [src/mitm/sudoGate.ts]()
- [src/mitm/cert/activeCert.ts]()
- [src/app/api/tools/agent-bridge/cert/route.ts]()
- [src/app/api/tools/agent-bridge/cert/regenerate/route.ts]()

## DNS Configuration & Routing Redirection

Proper DNS configuration is essential for redirecting traffic to the MITM proxy. OmniRoute manages DNS settings globally and per-agent.

The `src/mitm/dns/dnsConfig.ts` module handles:
*   **Resolver Modification**: Configuring system or host resolver tables to point target provider domains to the local proxy [src/mitm/dns/dnsConfig.ts]().
*   **Agent-Specific DNS**: Managing scoped DNS bindings per agent ID (`src/app/api/tools/agent-bridge/agents/[id]/dns/route.ts`) [src/app/api/tools/agent-bridge/agents/[id]/dns/route.ts]().
*   **Teardown**: Reverting resolver modifications cleanly via `src/mitm/stopDnsTeardown.ts` [src/mitm/stopDnsTeardown.ts]().

Sources:
- [src/mitm/dns/dnsConfig.ts]()
- [src/app/api/tools/agent-bridge/agents/[id]/dns/route.ts]()
- [src/mitm/stopDnsTeardown.ts]()

## AgentBridge Integration

AgentBridge enables MITM proxying for 9 popular IDE agents (Antigravity, Kiro, Copilot, Codex, Cursor, Zed, Claude Code, Open Code, Trae) [docs/openapi.yaml:97-104](). It intercepts agent traffic, applying model mappings, bypass rules, and credential injection [docs/openapi.yaml:97-104]().

API routes powering AgentBridge include:
*   `src/app/api/tools/agent-bridge/server/route.ts` — Server lifecycle control [src/app/api/tools/agent-bridge/server/route.ts]()
*   `src/app/api/tools/agent-bridge/state/route.ts` — State retrieval [src/app/api/tools/agent-bridge/state/route.ts]()
*   `src/app/api/tools/agent-bridge/cert/route.ts` — Certificate status and installation [src/app/api/tools/agent-bridge/cert/route.ts]()

Sources:
- [docs/openapi.yaml:97-104]()
- [src/app/api/tools/agent-bridge/server/route.ts]()
- [src/app/api/tools/agent-bridge/state/route.ts]()
- [src/app/api/tools/agent-bridge/cert/route.ts]()

## Traffic Inspector

The Traffic Inspector is an LLM-aware HTTPS traffic debugger that works in conjunction with AgentBridge [docs/openapi.yaml:105-111](). It provides real-time visibility into traffic, supporting session recording, HAR export, SSE merging, and conversation normalization [docs/openapi.yaml:105-111]().

Capture modes include AgentBridge, Custom Hosts, HTTP_PROXY (:8080), and System-wide interception, all exposed through dedicated API routes and dashboard views [docs/openapi.yaml:105-111]().

### MITM Manager & AgentBridge Architecture

```mermaid
graph TD
    ClientApp["IDE Agent Client"] -->|HTTPS Request| MITMProxy["src/mitm/manager.ts"];
    MITMProxy -->|Cert Check| ActiveCert["src/mitm/cert/activeCert.ts"];
    MITMProxy -->|DNS Lookup| DnsConfig["src/mitm/dns/dnsConfig.ts"];
    MITMProxy -->|Privileged Ops| SudoGate["src/mitm/sudoGate.ts"];
    MITMProxy -->|Inspect & Transform| TrafficInspector["Traffic Inspector Engine"];
    MITMProxy -->|Agent Control| AgentBridgeAPI["src/app/api/tools/agent-bridge/server/route.ts"];
    
    subgraph "Cert Subsystem"
        ActiveCert --> CertInstall["src/mitm/cert/install.ts"];
        CertInstall --> CertGen["src/mitm/cert/generate.ts"];
    end

    subgraph "DNS Subsystem"
        DnsConfig --> Teardown["src/mitm/stopDnsTeardown.ts"];
    end
```
Sources:
- [docs/openapi.yaml:105-111]()
- [src/mitm/manager.ts]()
- [src/mitm/cert/activeCert.ts]()
- [src/mitm/cert/install.ts]()
- [src/mitm/cert/generate.ts]()
- [src/mitm/dns/dnsConfig.ts]()
- [src/mitm/stopDnsTeardown.ts]()
- [src/mitm/sudoGate.ts]()
- [src/app/api/tools/agent-bridge/server/route.ts]()

---

# Page: Dashboard & Frontend

# Dashboard & Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/commands/setup-codex.mjs](bin/cli/commands/setup-codex.mjs)
- [config/quality/dashboard-typecheck-baseline.json](config/quality/dashboard-typecheck-baseline.json)
- [docs/architecture/DESIGN_SYSTEM.md](docs/architecture/DESIGN_SYSTEM.md)
- [docs/guides/CODEX-CLI-CONFIGURATION.md](docs/guides/CODEX-CLI-CONFIGURATION.md)
- [docs/providers/CSV-IMPORT.md](docs/providers/CSV-IMPORT.md)
- [packages/ui-kit/src/ci-editions.css](packages/ui-kit/src/ci-editions.css)
- [packages/ui-kit/src/ci-tokens.css](packages/ui-kit/src/ci-tokens.css)
- [packages/ui-kit/src/tokens.ts](packages/ui-kit/src/tokens.ts)
- [scripts/docs/readme-diagram-theme.mjs](scripts/docs/readme-diagram-theme.mjs)
- [skills/config-codex-cli/SKILL.md](skills/config-codex-cli/SKILL.md)
- [src/app/(dashboard)/dashboard/combos/strategyPalette.ts](src/app/(dashboard)/dashboard/combos/strategyPalette.ts)
- [src/app/(dashboard)/dashboard/compression/studio/nodes/EngineNode.tsx](src/app/(dashboard)/dashboard/compression/studio/nodes/EngineNode.tsx)
- [src/app/(dashboard)/dashboard/providers/components/CategoryDot.tsx](src/app/(dashboard)/dashboard/providers/components/CategoryDot.tsx)
- [src/app/(dashboard)/dashboard/providers/components/CodexCliGuideModal.tsx](src/app/(dashboard)/dashboard/providers/components/CodexCliGuideModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ImportProvidersFromFileModal.tsx](src/app/(dashboard)/dashboard/providers/components/ImportProvidersFromFileModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/NoAuthProvidersSection.tsx](src/app/(dashboard)/dashboard/providers/components/NoAuthProvidersSection.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderCountBadge.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderCountBadge.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderDisplayModeControl.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderDisplayModeControl.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderSummaryCard.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderSummaryCard.tsx)
- [src/app/(dashboard)/dashboard/providers/components/RiskNoticeModal.tsx](src/app/(dashboard)/dashboard/providers/components/RiskNoticeModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/__tests__/noAuthProvidersToggle.test.tsx](src/app/(dashboard)/dashboard/providers/components/__tests__/noAuthProvidersToggle.test.tsx)
- [src/app/(dashboard)/dashboard/providers/components/providerImportFeedback.ts](src/app/(dashboard)/dashboard/providers/components/providerImportFeedback.ts)
- [src/app/(dashboard)/dashboard/providers/components/useImportProvidersFromFile.ts](src/app/(dashboard)/dashboard/providers/components/useImportProvidersFromFile.ts)
- [src/app/(dashboard)/dashboard/providers/providerCategoryPalette.ts](src/app/(dashboard)/dashboard/providers/providerCategoryPalette.ts)
- [src/app/(dashboard)/dashboard/settings/components/FeatureFlagCard.tsx](src/app/(dashboard)/dashboard/settings/components/FeatureFlagCard.tsx)
- [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx](src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx)
- [src/app/(dashboard)/layout.tsx](src/app/(dashboard)/layout.tsx)
- [src/app/api/docs/codex-cli/route.ts](src/app/api/docs/codex-cli/route.ts)
- [src/app/globals.css](src/app/globals.css)
- [src/shared/components/FilterPills.tsx](src/shared/components/FilterPills.tsx)
- [src/shared/components/Sidebar.tsx](src/shared/components/Sidebar.tsx)
- [src/shared/components/SidebarPinButton.tsx](src/shared/components/SidebarPinButton.tsx)
- [src/shared/components/layouts/DashboardLayout.tsx](src/shared/components/layouts/DashboardLayout.tsx)
- [src/shared/components/layouts/DashboardShell.tsx](src/shared/components/layouts/DashboardShell.tsx)
- [src/shared/hooks/usePinnedSidebarItems.ts](src/shared/hooks/usePinnedSidebarItems.ts)
- [src/shared/utils/categoricalPalette.ts](src/shared/utils/categoricalPalette.ts)
- [tests/e2e/sidebar-navigation.spec.ts](tests/e2e/sidebar-navigation.spec.ts)
- [tests/e2e/sidebar-rtl.spec.ts](tests/e2e/sidebar-rtl.spec.ts)
- [tests/unit/categorical-palette-chart-tokens.test.ts](tests/unit/categorical-palette-chart-tokens.test.ts)
- [tests/unit/codex-provider-overlay-12782.test.ts](tests/unit/codex-provider-overlay-12782.test.ts)
- [tests/unit/dashboard-sidebar-desktop-visible.test.ts](tests/unit/dashboard-sidebar-desktop-visible.test.ts)
- [tests/unit/design-kit-bridge.test.ts](tests/unit/design-kit-bridge.test.ts)
- [tests/unit/docs/readme-diagram-theme.test.ts](tests/unit/docs/readme-diagram-theme.test.ts)
- [tests/unit/editions-warning-ink-contrast.test.ts](tests/unit/editions-warning-ink-contrast.test.ts)
- [tests/unit/noauth-blocked-partition-5183.test.ts](tests/unit/noauth-blocked-partition-5183.test.ts)
- [tests/unit/provider-import-feedback-12071.test.ts](tests/unit/provider-import-feedback-12071.test.ts)
- [tests/unit/radar-admin-sidebar.test.tsx](tests/unit/radar-admin-sidebar.test.tsx)
- [tests/unit/sidebar-accordion-header-click.test.tsx](tests/unit/sidebar-accordion-header-click.test.tsx)
- [tests/unit/sidebar-hierarchy-a11y-12869.test.tsx](tests/unit/sidebar-hierarchy-a11y-12869.test.tsx)
- [tests/unit/sidebar-pinned-items.test.tsx](tests/unit/sidebar-pinned-items.test.tsx)
- [tests/unit/ui/FeatureFlagCard.test.tsx](tests/unit/ui/FeatureFlagCard.test.tsx)
- [tests/unit/ui/feature-flags-pinning.test.tsx](tests/unit/ui/feature-flags-pinning.test.tsx)
- [tests/unit/ui/provider-summary-card-count-contrast.test.tsx](tests/unit/ui/provider-summary-card-count-contrast.test.tsx)
- [tests/unit/ui/rtl-logical-classes.test.tsx](tests/unit/ui/rtl-logical-classes.test.tsx)
- [tests/unit/ui/shell-single-trigger.test.tsx](tests/unit/ui/shell-single-trigger.test.tsx)
- [tests/unit/ui/sidebar-kit-render.test.tsx](tests/unit/ui/sidebar-kit-render.test.tsx)
- [tests/unit/ui/sidebar-search.test.tsx](tests/unit/ui/sidebar-search.test.tsx)

</details>



## Purpose and scope

This page introduces the Next.js dashboard’s shared layout, navigation, visual system, and feature-page areas. It stays at the parent-page level; the linked child pages cover implementation details. [src/shared/components/layouts/DashboardLayout.tsx:3-15]()

Sources: [src/shared/components/layouts/DashboardLayout.tsx:3-15]()

## UI Kit, Layout & Design System

The dashboard shell is provided by `DashboardLayout`, which renders `DashboardShell`; the sidebar is built with `@omniroute/ui-kit/sidebar` and shared navigation components. Navigation sections and items are resolved from sidebar configuration and user preferences, with support for search, pins, visibility, ordering, and feature flags. [src/shared/components/layouts/DashboardLayout.tsx:3-15]() [src/shared/components/Sidebar.tsx:17-61]() [src/shared/components/Sidebar.tsx:130-174]()

`src/app/globals.css` imports the vendored UI-kit stylesheet and maps OmniRoute’s existing color and status tokens to kit tokens. The design-system documentation identifies Editions as the default appearance and Classic as an alternative; Switzer is the primary UI typeface, with script-specific fallbacks. [src/app/globals.css:7-11]() [src/app/globals.css:55-115]() [docs/architecture/DESIGN_SYSTEM.md:8-18]()

**Dashboard shell: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
  Dashboard["Dashboard chrome"] --> DashboardLayout["DashboardLayout"]
  DashboardLayout --> DashboardShell["DashboardShell"]
  DashboardShell --> SidebarProvider["SidebarProvider"]
  SidebarProvider --> Sidebar["Sidebar"]
  Sidebar --> SidebarSections["SIDEBAR_SECTIONS"]
  Sidebar --> Visibility["resolveRuntimeSidebarSections"]
  Sidebar --> Search["filterSidebarSectionsByQuery"]
  Sidebar --> Pins["usePinnedSidebarItems"]
```

Sources: [src/shared/components/layouts/DashboardLayout.tsx:3-15]() [src/shared/components/Sidebar.tsx:7-14]() [src/shared/components/Sidebar.tsx:17-31]() [src/shared/components/Sidebar.tsx:43-61]()

For details, see [UI Kit, Layout & Design System](#7.1).

Sources: [src/shared/components/layouts/DashboardLayout.tsx:3-15]() [src/shared/components/Sidebar.tsx:7-14]() [src/shared/components/Sidebar.tsx:17-31]() [src/shared/components/Sidebar.tsx:43-61]() [src/shared/components/Sidebar.tsx:130-174]() [src/app/globals.css:7-11]() [src/app/globals.css:55-115]() [docs/architecture/DESIGN_SYSTEM.md:8-18]()

## Provider & Combo Management Pages

Provider-management UI includes provider cards and provider detail pages. `ProviderCard` presents provider identity and service-kind information and uses shared UI components; the dashboard’s provider detail and combo-builder areas are separate feature-page families. [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:13-23]() [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:51-100]() [config/quality/dashboard-typecheck-baseline.json:39-59]() [config/quality/dashboard-typecheck-baseline.json:82-83]()

**Provider management: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
  ProviderList["Provider list"] --> ProviderCard["ProviderCard"]
  ProviderCard --> ProviderIcon["ProviderIcon"]
  ProviderCard --> ProviderTest["ProviderTestSlideOver"]
  ProviderCard --> SharedUI["Badge / Button / Card / Modal / Toggle"]
  ProviderDetail["Provider detail page"] --> ProviderDetailClient["ProviderDetailPageClient"]
  ProviderDetailClient --> Connections["ConnectionsListPanel"]
  ProviderDetailClient --> Models["ProviderModelsSection"]
  ComboManagement["Combo management"] --> BuilderDraft["builderDraft"]
```

Sources: [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:13-23]() [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:73-100]() [config/quality/dashboard-typecheck-baseline.json:39-59]() [config/quality/dashboard-typecheck-baseline.json:82-83]()

For details, see [Provider & Combo Management Pages](#7.2).

Sources: [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:13-23]() [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:51-100]() [config/quality/dashboard-typecheck-baseline.json:39-59]() [config/quality/dashboard-typecheck-baseline.json:82-83]()

## Settings, Endpoint & Proxy Pages

Settings pages expose configuration through feature-specific screens. For example, `FeatureFlagsGrid` loads flag data from `/api/settings/feature-flags` and supports search and category filtering. The broader settings, endpoint/playground, and proxy areas are covered in the child page. [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:73-106]() [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:166-181]()

For details, see [Settings, Endpoint & Proxy Pages](#7.3).

Sources: [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:73-106]() [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:166-181]()

## Internationalization

Dashboard components use `next-intl`’s `useTranslations` hook; for example, `Sidebar` uses the `sidebar` and `common` namespaces. The sidebar also determines its position from the document’s text direction, placing it on the right for RTL locales. Catalogs, translation tooling, and locale parity are detailed in the child page. [src/shared/components/Sidebar.tsx:38-38]() [src/shared/components/Sidebar.tsx:63-76]() [src/shared/components/Sidebar.tsx:144-146]()

For details, see [Internationalization](#7.4).

Sources: [src/shared/components/Sidebar.tsx:38-38]() [src/shared/components/Sidebar.tsx:63-76]() [src/shared/components/Sidebar.tsx:144-146]()

---

# Page: UI Kit, Layout & Design System

# UI Kit, Layout & Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/api-route-typecheck.yml](.github/workflows/api-route-typecheck.yml)
- [bin/cli/commands/setup-codex.mjs](bin/cli/commands/setup-codex.mjs)
- [changelog.d/features/command-palette-ranking.md](changelog.d/features/command-palette-ranking.md)
- [config/quality/dashboard-typecheck-baseline.json](config/quality/dashboard-typecheck-baseline.json)
- [config/quality/vitest-exclusions.json](config/quality/vitest-exclusions.json)
- [docs/architecture/DESIGN_SYSTEM.md](docs/architecture/DESIGN_SYSTEM.md)
- [docs/guides/CODEX-CLI-CONFIGURATION.md](docs/guides/CODEX-CLI-CONFIGURATION.md)
- [docs/providers/CSV-IMPORT.md](docs/providers/CSV-IMPORT.md)
- [open-sse/executors/cloudflare-playground.ts](open-sse/executors/cloudflare-playground.ts)
- [open-sse/handlers/imageGeneration/providers/syntx.ts](open-sse/handlers/imageGeneration/providers/syntx.ts)
- [open-sse/handlers/imageUpscale.ts](open-sse/handlers/imageUpscale.ts)
- [open-sse/handlers/imageUpscale/syntx.ts](open-sse/handlers/imageUpscale/syntx.ts)
- [open-sse/handlers/syntxAudio.ts](open-sse/handlers/syntxAudio.ts)
- [open-sse/handlers/videoGeneration/syntxHandler.ts](open-sse/handlers/videoGeneration/syntxHandler.ts)
- [open-sse/services/obscura.ts](open-sse/services/obscura.ts)
- [open-sse/services/syntxMedia.ts](open-sse/services/syntxMedia.ts)
- [packages/ui-kit/src/ci-editions.css](packages/ui-kit/src/ci-editions.css)
- [packages/ui-kit/src/ci-tokens.css](packages/ui-kit/src/ci-tokens.css)
- [packages/ui-kit/src/tokens.ts](packages/ui-kit/src/tokens.ts)
- [playwright.config.ts](playwright.config.ts)
- [scripts/check/check-error-helper.mjs](scripts/check/check-error-helper.mjs)
- [scripts/dev/codemod-material-icons.mjs](scripts/dev/codemod-material-icons.mjs)
- [scripts/dev/gen-icon-map.mjs](scripts/dev/gen-icon-map.mjs)
- [scripts/docs/readme-diagram-theme.mjs](scripts/docs/readme-diagram-theme.mjs)
- [skills/config-codex-cli/SKILL.md](skills/config-codex-cli/SKILL.md)
- [src/app/(dashboard)/dashboard/combos/strategyPalette.ts](src/app/(dashboard)/dashboard/combos/strategyPalette.ts)
- [src/app/(dashboard)/dashboard/compression/studio/nodes/EngineNode.tsx](src/app/(dashboard)/dashboard/compression/studio/nodes/EngineNode.tsx)
- [src/app/(dashboard)/dashboard/discovery/DiscoveryPageClient.tsx](src/app/(dashboard)/dashboard/discovery/DiscoveryPageClient.tsx)
- [src/app/(dashboard)/dashboard/discovery/__tests__/DiscoveryPageClient.test.tsx](src/app/(dashboard)/dashboard/discovery/__tests__/DiscoveryPageClient.test.tsx)
- [src/app/(dashboard)/dashboard/endpoint/__tests__/ApiEndpointsTab.test.tsx](src/app/(dashboard)/dashboard/endpoint/__tests__/ApiEndpointsTab.test.tsx)
- [src/app/(dashboard)/dashboard/onboarding/components/TierFlowDiagram.tsx](src/app/(dashboard)/dashboard/onboarding/components/TierFlowDiagram.tsx)
- [src/app/(dashboard)/dashboard/onboarding/page.tsx](src/app/(dashboard)/dashboard/onboarding/page.tsx)
- [src/app/(dashboard)/dashboard/onboarding/steps/FreeProviderOnboardingCard.tsx](src/app/(dashboard)/dashboard/onboarding/steps/FreeProviderOnboardingCard.tsx)
- [src/app/(dashboard)/dashboard/onboarding/steps/TierTour.tsx](src/app/(dashboard)/dashboard/onboarding/steps/TierTour.tsx)
- [src/app/(dashboard)/dashboard/providers/components/CategoryDot.tsx](src/app/(dashboard)/dashboard/providers/components/CategoryDot.tsx)
- [src/app/(dashboard)/dashboard/providers/components/CodexCliGuideModal.tsx](src/app/(dashboard)/dashboard/providers/components/CodexCliGuideModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ImportProvidersFromFileModal.tsx](src/app/(dashboard)/dashboard/providers/components/ImportProvidersFromFileModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/NoAuthProvidersSection.tsx](src/app/(dashboard)/dashboard/providers/components/NoAuthProvidersSection.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderCountBadge.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderCountBadge.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderDisplayModeControl.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderDisplayModeControl.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderSummaryCard.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderSummaryCard.tsx)
- [src/app/(dashboard)/dashboard/providers/components/RiskNoticeModal.tsx](src/app/(dashboard)/dashboard/providers/components/RiskNoticeModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/__tests__/noAuthProvidersToggle.test.tsx](src/app/(dashboard)/dashboard/providers/components/__tests__/noAuthProvidersToggle.test.tsx)
- [src/app/(dashboard)/dashboard/providers/components/providerImportFeedback.ts](src/app/(dashboard)/dashboard/providers/components/providerImportFeedback.ts)
- [src/app/(dashboard)/dashboard/providers/components/useImportProvidersFromFile.ts](src/app/(dashboard)/dashboard/providers/components/useImportProvidersFromFile.ts)
- [src/app/(dashboard)/dashboard/providers/providerCategoryPalette.ts](src/app/(dashboard)/dashboard/providers/providerCategoryPalette.ts)
- [src/app/(dashboard)/dashboard/settings/components/FeatureFlagCard.tsx](src/app/(dashboard)/dashboard/settings/components/FeatureFlagCard.tsx)
- [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx](src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx)
- [src/app/(dashboard)/dashboard/settings/components/SidebarTab.tsx](src/app/(dashboard)/dashboard/settings/components/SidebarTab.tsx)
- [src/app/(dashboard)/dashboard/webhooks/__tests__/webhook-wizard.test.tsx](src/app/(dashboard)/dashboard/webhooks/__tests__/webhook-wizard.test.tsx)
- [src/app/(dashboard)/layout.tsx](src/app/(dashboard)/layout.tsx)
- [src/app/api/docs/codex-cli/route.ts](src/app/api/docs/codex-cli/route.ts)
- [src/app/api/network/info/route.ts](src/app/api/network/info/route.ts)
- [src/app/api/v1/images/upscale/route.ts](src/app/api/v1/images/upscale/route.ts)
- [src/app/globals.css](src/app/globals.css)
- [src/lib/quota/planResolver.ts](src/lib/quota/planResolver.ts)
- [src/shared/components/Collapsible.tsx](src/shared/components/Collapsible.tsx)
- [src/shared/components/CollapsibleSection.tsx](src/shared/components/CollapsibleSection.tsx)
- [src/shared/components/CommandPalette.tsx](src/shared/components/CommandPalette.tsx)
- [src/shared/components/FilterPills.tsx](src/shared/components/FilterPills.tsx)
- [src/shared/components/Header.tsx](src/shared/components/Header.tsx)
- [src/shared/components/Icon.tsx](src/shared/components/Icon.tsx)
- [src/shared/components/InfoTooltip.tsx](src/shared/components/InfoTooltip.tsx)
- [src/shared/components/LanguageSelector.tsx](src/shared/components/LanguageSelector.tsx)
- [src/shared/components/Modal.tsx](src/shared/components/Modal.tsx)
- [src/shared/components/NotificationToast.tsx](src/shared/components/NotificationToast.tsx)
- [src/shared/components/PresetSlider.tsx](src/shared/components/PresetSlider.tsx)
- [src/shared/components/SegmentedControl.tsx](src/shared/components/SegmentedControl.tsx)
- [src/shared/components/Sidebar.tsx](src/shared/components/Sidebar.tsx)
- [src/shared/components/SidebarPinButton.tsx](src/shared/components/SidebarPinButton.tsx)
- [src/shared/components/ThemeToggle.tsx](src/shared/components/ThemeToggle.tsx)
- [src/shared/components/Tooltip.tsx](src/shared/components/Tooltip.tsx)
- [src/shared/components/index.tsx](src/shared/components/index.tsx)
- [src/shared/components/layouts/DashboardLayout.tsx](src/shared/components/layouts/DashboardLayout.tsx)
- [src/shared/components/layouts/DashboardShell.tsx](src/shared/components/layouts/DashboardShell.tsx)
- [src/shared/constants/iconMap.ts](src/shared/constants/iconMap.ts)
- [src/shared/constants/sidebarVisibility.ts](src/shared/constants/sidebarVisibility.ts)
- [src/shared/constants/sidebarVisibility/sections.ts](src/shared/constants/sidebarVisibility/sections.ts)
- [src/shared/constants/sidebarVisibility/types.ts](src/shared/constants/sidebarVisibility/types.ts)
- [src/shared/hooks/__tests__/useDisplayBaseUrl.test.tsx](src/shared/hooks/__tests__/useDisplayBaseUrl.test.tsx)
- [src/shared/hooks/index.ts](src/shared/hooks/index.ts)
- [src/shared/hooks/useDisplayBaseUrl.ts](src/shared/hooks/useDisplayBaseUrl.ts)
- [src/shared/hooks/usePinnedSidebarItems.ts](src/shared/hooks/usePinnedSidebarItems.ts)
- [src/shared/utils/categoricalPalette.ts](src/shared/utils/categoricalPalette.ts)
- [tests/e2e/settings-toggles.spec.ts](tests/e2e/settings-toggles.spec.ts)
- [tests/e2e/sidebar-navigation.spec.ts](tests/e2e/sidebar-navigation.spec.ts)
- [tests/e2e/sidebar-rtl.spec.ts](tests/e2e/sidebar-rtl.spec.ts)
- [tests/unit/categorical-palette-chart-tokens.test.ts](tests/unit/categorical-palette-chart-tokens.test.ts)
- [tests/unit/check-error-helper-call-scope.test.ts](tests/unit/check-error-helper-call-scope.test.ts)
- [tests/unit/check-error-helper-false-positives-15159.test.ts](tests/unit/check-error-helper-false-positives-15159.test.ts)
- [tests/unit/check-error-helper.test.ts](tests/unit/check-error-helper.test.ts)
- [tests/unit/cloudflare-playground-provider.test.ts](tests/unit/cloudflare-playground-provider.test.ts)
- [tests/unit/codemod-material-icons.test.ts](tests/unit/codemod-material-icons.test.ts)
- [tests/unit/codex-provider-overlay-12782.test.ts](tests/unit/codex-provider-overlay-12782.test.ts)
- [tests/unit/dashboard-sidebar-desktop-visible.test.ts](tests/unit/dashboard-sidebar-desktop-visible.test.ts)
- [tests/unit/design-kit-bridge.test.ts](tests/unit/design-kit-bridge.test.ts)
- [tests/unit/docs/readme-diagram-theme.test.ts](tests/unit/docs/readme-diagram-theme.test.ts)
- [tests/unit/editions-warning-ink-contrast.test.ts](tests/unit/editions-warning-ink-contrast.test.ts)
- [tests/unit/icon-map-coverage.test.ts](tests/unit/icon-map-coverage.test.ts)
- [tests/unit/image-routes-proxy-error-sanitization-15159.test.ts](tests/unit/image-routes-proxy-error-sanitization-15159.test.ts)
- [tests/unit/material-symbols-removed.test.ts](tests/unit/material-symbols-removed.test.ts)
- [tests/unit/mcp-plugin-tools-error-sanitization-15159.test.ts](tests/unit/mcp-plugin-tools-error-sanitization-15159.test.ts)
- [tests/unit/models-test-error-shape.test.ts](tests/unit/models-test-error-shape.test.ts)
- [tests/unit/noauth-blocked-partition-5183.test.ts](tests/unit/noauth-blocked-partition-5183.test.ts)
- [tests/unit/notification-toast-coercion.test.ts](tests/unit/notification-toast-coercion.test.ts)
- [tests/unit/obscura-integration.test.ts](tests/unit/obscura-integration.test.ts)
- [tests/unit/provider-import-feedback-12071.test.ts](tests/unit/provider-import-feedback-12071.test.ts)
- [tests/unit/qwen-token-plan-console-site.test.ts](tests/unit/qwen-token-plan-console-site.test.ts)
- [tests/unit/radar-admin-sidebar.test.tsx](tests/unit/radar-admin-sidebar.test.tsx)
- [tests/unit/repro-14021-devtools-discoverability.test.ts](tests/unit/repro-14021-devtools-discoverability.test.ts)
- [tests/unit/sidebar-accordion-header-click.test.tsx](tests/unit/sidebar-accordion-header-click.test.tsx)
- [tests/unit/sidebar-back-compat.test.ts](tests/unit/sidebar-back-compat.test.ts)
- [tests/unit/sidebar-costs-section.test.ts](tests/unit/sidebar-costs-section.test.ts)
- [tests/unit/sidebar-hierarchy-a11y-12869.test.tsx](tests/unit/sidebar-hierarchy-a11y-12869.test.tsx)
- [tests/unit/sidebar-monitoring-reorg.test.ts](tests/unit/sidebar-monitoring-reorg.test.ts)
- [tests/unit/sidebar-pinned-items.test.tsx](tests/unit/sidebar-pinned-items.test.tsx)
- [tests/unit/sidebar-visibility.test.ts](tests/unit/sidebar-visibility.test.ts)
- [tests/unit/syntx-media-bounds.test.ts](tests/unit/syntx-media-bounds.test.ts)
- [tests/unit/tooltip-portal-behavior.test.ts](tests/unit/tooltip-portal-behavior.test.ts)
- [tests/unit/ui/FeatureFlagCard.test.tsx](tests/unit/ui/FeatureFlagCard.test.tsx)
- [tests/unit/ui/adapters/collapsible-segmented.test.tsx](tests/unit/ui/adapters/collapsible-segmented.test.tsx)
- [tests/unit/ui/adapters/icon.test.tsx](tests/unit/ui/adapters/icon.test.tsx)
- [tests/unit/ui/burn-rate-chart.test.tsx](tests/unit/ui/burn-rate-chart.test.tsx)
- [tests/unit/ui/command-palette-kit.test.tsx](tests/unit/ui/command-palette-kit.test.tsx)
- [tests/unit/ui/command-palette-ranking-17915.test.tsx](tests/unit/ui/command-palette-ranking-17915.test.tsx)
- [tests/unit/ui/display-base-url-hydration.test.tsx](tests/unit/ui/display-base-url-hydration.test.tsx)
- [tests/unit/ui/dnd-context-ssr-ids.test.ts](tests/unit/ui/dnd-context-ssr-ids.test.ts)
- [tests/unit/ui/feature-flags-pinning.test.tsx](tests/unit/ui/feature-flags-pinning.test.tsx)
- [tests/unit/ui/header-kit.test.tsx](tests/unit/ui/header-kit.test.tsx)
- [tests/unit/ui/language-selector-kit.test.tsx](tests/unit/ui/language-selector-kit.test.tsx)
- [tests/unit/ui/logs-page-detail-modal-reopen-on-close.test.tsx](tests/unit/ui/logs-page-detail-modal-reopen-on-close.test.tsx)
- [tests/unit/ui/modal-focus-restoration.test.tsx](tests/unit/ui/modal-focus-restoration.test.tsx)
- [tests/unit/ui/modal-width-70vw.test.tsx](tests/unit/ui/modal-width-70vw.test.tsx)
- [tests/unit/ui/onboarding-public-endpoint.test.tsx](tests/unit/ui/onboarding-public-endpoint.test.tsx)
- [tests/unit/ui/provider-summary-card-count-contrast.test.tsx](tests/unit/ui/provider-summary-card-count-contrast.test.tsx)
- [tests/unit/ui/request-logger-autorefresh-visibility-3972.test.tsx](tests/unit/ui/request-logger-autorefresh-visibility-3972.test.tsx)
- [tests/unit/ui/request-logger-cache-tokens.test.tsx](tests/unit/ui/request-logger-cache-tokens.test.tsx)
- [tests/unit/ui/request-logger-observed-reasoning-13965.test.tsx](tests/unit/ui/request-logger-observed-reasoning-13965.test.tsx)
- [tests/unit/ui/request-logger-position-9154.test.tsx](tests/unit/ui/request-logger-position-9154.test.tsx)
- [tests/unit/ui/rtl-logical-classes.test.tsx](tests/unit/ui/rtl-logical-classes.test.tsx)
- [tests/unit/ui/shell-single-trigger.test.tsx](tests/unit/ui/shell-single-trigger.test.tsx)
- [tests/unit/ui/sidebar-engine-items.test.ts](tests/unit/ui/sidebar-engine-items.test.ts)
- [tests/unit/ui/sidebar-kit-render.test.tsx](tests/unit/ui/sidebar-kit-render.test.tsx)
- [tests/unit/ui/sidebar-search.test.tsx](tests/unit/ui/sidebar-search.test.tsx)
- [tests/unit/ui/ui-kit-vitest-alias.test.tsx](tests/unit/ui/ui-kit-vitest-alias.test.tsx)
- [tests/unit/ui/web-session-cookie-modal-size-6265.test.tsx](tests/unit/ui/web-session-cookie-modal-size-6265.test.tsx)
- [tsconfig.typecheck-api.json](tsconfig.typecheck-api.json)
- [tsconfig.typecheck-core.json](tsconfig.typecheck-core.json)
- [tsconfig.typecheck-dashboard.json](tsconfig.typecheck-dashboard.json)
- [tsconfig.typecheck-noimplicit-core.json](tsconfig.typecheck-noimplicit-core.json)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and scope

This page describes OmniRoute’s dashboard UI foundation: the vendored `packages/ui-kit` workspace, shared component adapters, dashboard header and sidebar behavior, navigation visibility rules, icon lookup, and the CSS token bridge in `src/app/globals.css`. It also records how the Command Palette and table components fit into those systems. [docs/architecture/DESIGN_SYSTEM.md:8-18]()

Sources: [docs/architecture/DESIGN_SYSTEM.md:8-18]()

## 1. UI Kit Integration

OmniRoute vendors a snapshot of the Keak CI UI Kit as the `@omniroute/ui-kit` workspace. The kit supplies UI primitives, theme tokens, styles, and self-hosted fonts; application code consumes it alongside OmniRoute’s own shared components. [docs/architecture/DESIGN_SYSTEM.md:8-18]()

### 1.1. Kit Structure and Consumption

The kit is consumed from `packages/ui-kit/src` as source. The pinned upstream snapshot is recorded in `packages/ui-kit/UPSTREAM.md`; imports use package subpaths so an importer can depend on a specific component rather than the full kit barrel. [docs/architecture/DESIGN_SYSTEM.md:20-30]()

The global stylesheet imports Tailwind first, then Fumadocs styles, and then the kit stylesheet at `../../packages/ui-kit/src/ci-styles.css`. This ordering is intentional: the kit declares a Tailwind-compatible layer order, allowing Tailwind utilities on legacy screens to retain precedence over kit components. [src/app/globals.css:1-11]()

The project’s Vitest aliases resolve `@omniroute/ui-kit` subpaths to the workspace source. The explicit aliases for `styles.css`, `tokens.css`, and `brand` precede the general package alias so those exports resolve to their actual files. [vitest.config.ts:50-76]()

**Natural-language concept to code entities: kit consumption**

```mermaid
flowchart LR
    app["Dashboard and shared components"] --> imports["@omniroute/ui-kit subpath imports"]
    imports --> source["packages/ui-kit/src"]
    stylesheet["src/app/globals.css"] --> kitStyles["packages/ui-kit/src/ci-styles.css"]
    kitStyles --> tokens["packages/ui-kit/src/ci-tokens.css"]
    vitest["vitest.config.ts aliases"] --> source
```

Sources: [docs/architecture/DESIGN_SYSTEM.md:20-30](), [src/app/globals.css:1-11](), [vitest.config.ts:50-76]()

### 1.2. Design Tokens and Theming

The kit declares `--ci-*` tokens; `src/app/globals.css` maps OmniRoute’s established token names to those values. The bridge preserves consumers of variables such as `--color-primary`, `--color-bg`, `--color-surface`, `--color-border`, `--color-text-main`, and the chart token family while letting the kit control the underlying palette. [src/app/globals.css:55-59](), [src/app/globals.css:65-114](), [src/app/globals.css:116-138]()

The stylesheet sets shared font variables as well. `--ci-font-ui` uses Switzer first, followed by Inter and system sans-serif fallbacks; `--ci-font-code` and `--font-mono` use a monospace stack. Inter and Vazirmatn are imported for script coverage; the stylesheet comments specify Vazirmatn as the RTL Arabic-script face. [src/app/globals.css:4-25](), [src/app/globals.css:27-38]()

Tailwind scans the application and shared component trees explicitly, and `.dark` is registered as a custom variant. The stylesheet also sets the Fumadocs sidebar width to `220px`. [src/app/globals.css:39-53]()

A unit test guards the token bridge: it checks representative OmniRoute aliases against kit variables, verifies that the tested root and dark color blocks do not introduce hex values, and checks the dark color scheme. [tests/unit/design-kit-bridge.test.ts:48-89]()

**Natural-language concept to code entities: design-token flow**

```mermaid
flowchart LR
    kitTokens["packages/ui-kit/src/ci-tokens.css"] --> ciVars["--ci-* token values"]
    ciVars --> bridge["src/app/globals.css :root aliases"]
    bridge --> legacy["--color-* and --orch-status-* names"]
    legacy --> utilities["Tailwind utilities and existing var consumers"]
    darkTheme["data-theme=dark"] --> kitTokens
    bridgeTest["tests/unit/design-kit-bridge.test.ts"] --> bridge
```

Sources: [src/app/globals.css:55-59](), [src/app/globals.css:65-114](), [tests/unit/design-kit-bridge.test.ts:48-89]()

### 1.3. Component Adapters

`src/shared/components/index.tsx` is the public export point for OmniRoute’s shared component API. It exports components including `Button`, `Icon`, `Input`, `Modal`, `Sidebar`, `Header`, and `DataTable`; it also exports layout components from the `layouts` directory. [src/shared/components/index.tsx:1-10](), [src/shared/components/index.tsx:18-19](), [src/shared/components/index.tsx:43-59]()

The design-system documentation describes these shared components as adapters that preserve OmniRoute’s component names and props while mapping to kit components. For example, the `Modal` adapter uses kit dialog primitives, while `Header` and `Sidebar` use kit navigation and keyboard components directly. [docs/architecture/DESIGN_SYSTEM.md:76-83](), [src/shared/components/Modal.tsx:5-26](), [src/shared/components/Header.tsx:5-7]()

Sources: [src/shared/components/index.tsx:1-59](), [docs/architecture/DESIGN_SYSTEM.md:76-83](), [src/shared/components/Modal.tsx:5-26](), [src/shared/components/Header.tsx:5-7]()

## 2. Layout and Shared Components

The shared component export surface includes the dashboard `Header`, `Sidebar`, `DataTable`, `Modal`, and layout exports. The provided layout source material identifies `DashboardLayout` as a shared layout module, but does not include its implementation; therefore this section describes the visible component contracts and data flow rather than asserting shell internals. [src/shared/components/index.tsx:18-19](), [src/shared/components/index.tsx:43-59]()

Sources: [src/shared/components/index.tsx:18-59]()

### 2.1. Header

`Header` imports the kit’s `Kbd`, `KbdGroup`, `ProductSwitcher`, `SidebarTrigger`, and `useSidebar` interfaces. Its inputs include an optional `onOpenCommandPalette` callback. [src/shared/components/Header.tsx:3-8](), [src/shared/components/Header.tsx:168-170]()

For route metadata, the module builds `sidebarByHref` from `SIDEBAR_SECTIONS` and flattened section items, excluding external links. `getSidebarItem(pathname)` first checks an exact route match, then selects the longest matching href prefix. `HEADER_DESCRIPTIONS` maps sidebar item IDs to translation keys. [src/shared/components/Header.tsx:70-75](), [src/shared/components/Header.tsx:145-166]()

The header avoids rendering a duplicate page heading when a kit page header is present within `#main-content`. `PAGE_HEADER_SELECTOR` scopes the query to that content region, while `subscribePageHeader` observes its child-list mutations and schedules updates through `requestAnimationFrame`. The server snapshot reports no page header, preserving the server-rendered shell title until the client observes content. [src/shared/components/Header.tsx:17-41]()

**Header route and page-heading flow**

```mermaid
flowchart LR
    pathname["usePathname pathname"] --> lookup["getSidebarItem(pathname)"]
    sections["SIDEBAR_SECTIONS"] --> map["sidebarByHref"]
    map --> lookup
    lookup --> pageInfo["usePageInfo(pathname)"]
    descriptions["HEADER_DESCRIPTIONS"] --> pageInfo
    pageInfo --> header["Header"]
    content["#main-content"] --> selector["PAGE_HEADER_SELECTOR"]
    selector --> observer["subscribePageHeader MutationObserver"]
    observer --> heading["Header suppresses shell title when .ci-page-header exists"]
```

Sources: [src/shared/components/Header.tsx:17-41](), [src/shared/components/Header.tsx:70-75](), [src/shared/components/Header.tsx:145-179]()

### 2.2. Sidebar

`Sidebar` is a client component that must render inside the kit’s `SidebarProvider` and `<Sidebar>` context; it reads collapsed and mobile state through `useSidebar()`. It also reads the current route, translates sidebar labels, and consumes the shared sidebar visibility catalog and helper functions. [src/shared/components/Sidebar.tsx:1-14](), [src/shared/components/Sidebar.tsx:17-38](), [src/shared/components/Sidebar.tsx:130-147]()

Visibility has several distinct inputs:

- **Feature flags:** `isSidebarItemVisibleForFlags` returns true for items without a `featureFlagKey`; if a key exists, it hides the item only when the corresponding flag is explicitly `false`. Missing flag entries fail open. [src/shared/constants/sidebarVisibility.ts:17-30]()
- **Protected entries and section toggles:** `PROTECTED_SIDEBAR_ITEM_IDS` includes `proxy` and `settings-sidebar`. The section toggle excludes sections containing protected items, and `toggleSidebarSectionVisibility` refuses to hide a non-hideable section. [src/shared/constants/sidebarVisibility.ts:40-69](), [src/shared/constants/sidebarVisibility.ts:91-107]()
- **Runtime entries:** `resolveRuntimeSidebarSections` validates `radarAdminUrl` and, when valid, inserts the Radar Admin entry into the `costs` section. [src/shared/constants/sidebarVisibility.ts:109-148]()
- **Stored preferences and ordering:** the sidebar module imports setting keys and normalizers for hidden items, hidden sections, group labels, and ordering; its state includes the corresponding visibility and order values. [src/shared/components/Sidebar.tsx:39-61](), [src/shared/components/Sidebar.tsx:154-164]()
- **Expansion and persistence:** expanded and pinned section data use the `sidebar-expanded-sections` and `sidebar-pinned-sections` local-storage keys. The component includes safe parsing and storage helpers and imports expansion-state functions. [src/shared/components/Sidebar.tsx:10-14](), [src/shared/components/Sidebar.tsx:79-105]()
- **RTL side selection:** `useSidebarSide()` observes the root `dir` attribute and returns `"right"` for RTL documents and `"left"` otherwise. [src/shared/components/Sidebar.tsx:63-77]()

The sidebar settings and navigation catalog are shared with the Command Palette, but the two surfaces need not display the same set of items: the Essentials preset keeps advanced tools searchable in the palette. [src/shared/constants/sidebarVisibility.ts:158-186](), [src/shared/components/CommandPalette.tsx:167-195]()

**Sidebar visibility and render inputs**

```mermaid
flowchart TD
    catalog["SIDEBAR_SECTIONS"] --> runtime["resolveRuntimeSidebarSections"]
    runtime --> item["SidebarItemDefinition"]
    flags["featureFlags"] --> flagCheck["isSidebarItemVisibleForFlags"]
    item --> flagCheck
    settings["hiddenSidebarItems and hiddenSidebarSections"] --> sidebar["Sidebar"]
    ordering["SIDEBAR_SECTION_ORDER_KEY and SIDEBAR_ITEM_ORDER_KEY"] --> sidebar
    expansion["sidebar-expanded-sections and sidebar-pinned-sections"] --> sidebar
    runtime --> sidebar
    flagCheck --> sidebar
    protected["PROTECTED_SIDEBAR_ITEM_IDS"] --> sectionToggle["isSidebarSectionHideable and toggleSidebarSectionVisibility"]
    sectionToggle --> settings
    sidebar --> rendered["Kit sidebar navigation"]
```

Sources: [src/shared/components/Sidebar.tsx:39-61](), [src/shared/components/Sidebar.tsx:79-105](), [src/shared/components/Sidebar.tsx:130-174](), [src/shared/constants/sidebarVisibility.ts:17-30](), [src/shared/constants/sidebarVisibility.ts:40-107](), [src/shared/constants/sidebarVisibility.ts:125-148]()

### 2.3. Modal

`Modal` is a controlled adapter over the kit’s `Dialog`; its `isOpen` prop controls the open state, and `onClose` is called when the dialog’s open-change callback reports that it closed. The module also imports the kit’s `AlertDialog` primitives for the confirmation-dialog implementation. [src/shared/components/Modal.tsx:5-26](), [src/shared/components/Modal.tsx:36-66](), [src/shared/components/Modal.tsx:149-155]()

Its size options are `sm`, `md`, `lg`, `xl`, and `full`. The `sm` size uses a narrow max-width, while the other sizes use the shared `WIDE` style. `TALL_MODAL_PROPS` configures a single outer scroll owner with a `90vh` maximum height and a plain padded body. [src/shared/components/Modal.tsx:28-34](), [src/shared/components/Modal.tsx:74-86]()

Focus handling captures the element focused before an opening transition and retains it for restoration when the dialog closes. The implementation accounts for the case where a menu item unmounts when its menu closes by walking from the active element to the menu trigger. [src/shared/components/Modal.tsx:88-118](), [src/shared/components/Modal.tsx:131-143](), [src/shared/components/Modal.tsx:169-172]()

The adapter identifies toasts through `[data-slot="toaster"]`, preventing interactions with the portaled toaster from being treated as ordinary outside interactions. [src/shared/components/Modal.tsx:68-72]()

Sources: [src/shared/components/Modal.tsx:5-26](), [src/shared/components/Modal.tsx:28-34](), [src/shared/components/Modal.tsx:36-66](), [src/shared/components/Modal.tsx:68-86](), [src/shared/components/Modal.tsx:88-118](), [src/shared/components/Modal.tsx:131-172]()

### 2.4. DataTable

`DataTable` is exported from the shared component index, alongside `FilterBar` and `ColumnToggle`, which are also available as shared components. The design-system documentation categorizes `DataTable`, `FilterBar`, `ColumnToggle`, and `PresetSlider` as table-related adapters. The supplied source excerpts do not include `DataTable.tsx`, so they do not establish its internal props, rendering algorithm, or kit primitive usage. [src/shared/components/index.tsx:43-53](), [docs/architecture/DESIGN_SYSTEM.md:76-83]()

Sources: [src/shared/components/index.tsx:43-53](), [docs/architecture/DESIGN_SYSTEM.md:76-83]()

### 2.5. Command Palette

`CommandPalette` renders nothing when `isOpen` is false. When open, it mounts `CommandPaletteDialog`, which uses the kit’s `Command` primitives inside a kit `Dialog`. Each palette row is a `PaletteItem` with navigation target, icon, label, section metadata, and optional subgroup metadata. [src/shared/components/CommandPalette.tsx:6-57]()

On mount, `CommandPaletteDialog` fetches `/api/settings` and reads hidden sidebar items, the active sidebar preset, and `radarAdminUrl`. It normalizes the hidden-item setting and resolves runtime sidebar sections before constructing the palette’s item list. [src/shared/components/CommandPalette.tsx:120-153](), [src/shared/components/CommandPalette.tsx:167-195]()

Search metadata includes the label, subtitle, section label, and subgroup label. The module folds accents and case for its relevance scoring; exact label matches rank above label-prefix matches, which rank above label substring and other-field matches. The kit command filter determines which rows pass filtering, while `matchScore` orders them. [src/shared/components/CommandPalette.tsx:58-83](), [src/shared/components/CommandPalette.tsx:97-117]()

For the Essentials preset, advanced-tool IDs hidden from the sidebar are retained in the Command Palette. The palette also records the previously focused element when it mounts so focus can be restored on close. [src/shared/components/CommandPalette.tsx:120-134](), [src/shared/components/CommandPalette.tsx:167-195]()

**Command Palette data flow**

```mermaid
flowchart LR
    open["CommandPalette isOpen"] --> dialog["CommandPaletteDialog"]
    settings["fetch /api/settings"] --> hidden["normalizeHiddenSidebarItems"]
    settings --> preset["SIDEBAR_PRESET_KEY"]
    settings --> radar["radarAdminUrl"]
    catalog["SIDEBAR_SECTIONS"] --> runtime["resolveRuntimeSidebarSections"]
    radar --> runtime
    runtime --> items["allItems PaletteItem[]"]
    hidden --> items
    preset --> items
    advanced["ESSENTIALS_ADVANCED_TOOL_IDS"] --> items
    items --> groups["PaletteGroup and PaletteSubgroup"]
    query["CommandInput query"] --> score["fold and matchScore"]
    groups --> command["kit Command and CommandItem"]
    score --> command
    command --> navigate["onNavigate"]
```

Sources: [src/shared/components/CommandPalette.tsx:6-25](), [src/shared/components/CommandPalette.tsx:58-83](), [src/shared/components/CommandPalette.tsx:120-153](), [src/shared/components/CommandPalette.tsx:167-195]()

## 3. Icon Map

`ICON_MAP` in `src/shared/constants/iconMap.ts` maps the Material Symbols-style names used by screens to Lucide icon components. Its value type is `Record<string, LucideIcon>`. The source comment states that every name in use must map to a Lucide glyph; an unmapped name renders the `Icon` component’s neutral placeholder. [src/shared/constants/iconMap.ts:352-359]()

The map’s Lucide imports are organized into groups for shell and primitives, combo and routing strategy icons, cache/runtime/resilience icons, and other UI domains. The mapping comment also records that sidebar navigation uses one ink rather than per-item accent colors. [src/shared/constants/iconMap.ts:256-270](), [src/shared/constants/iconMap.ts:271-313](), [src/shared/constants/iconMap.ts:314-359]()

Coverage is guarded by unit tests for literal icon names and object-map values, and the source comment points to `npm run gen:icon-map` for reporting missing entries. [src/shared/constants/iconMap.ts:352-359]()

**Icon name resolution**

```mermaid
flowchart LR
    screen["Sidebar or UI screen icon name"] --> icon["Icon component"]
    icon --> map["src/shared/constants/iconMap.ts ICON_MAP"]
    map --> lucide["LucideIcon component"]
    lucide --> glyph["Rendered Lucide glyph"]
    map --> missing["Unmapped name"]
    missing --> placeholder["Neutral placeholder glyph"]
    coverage["icon-map-coverage tests"] --> map
    generator["npm run gen:icon-map"] --> missing
```

Sources: [src/shared/constants/iconMap.ts:352-359](), [src/shared/constants/iconMap.ts:359-360]()

## 4. Global CSS Tokens

`src/app/globals.css` imports Tailwind, Fumadocs styles, and the kit stylesheet. It configures source scanning for the application, shared components, and Fumadocs, and defines `.dark` as the Tailwind dark variant. [src/app/globals.css:1-11](), [src/app/globals.css:39-48]()

The root token bridge maps the OmniRoute names used by existing components and utilities to kit values. It covers brand/accent values, semantic status colors, backgrounds and surfaces, borders and text, orchestration status tokens, and chart series. [src/app/globals.css:55-114](), [src/app/globals.css:116-138]()

Font variables distinguish UI text from code text: `--ci-font-ui` starts with Switzer and falls back to Inter and system fonts; `--ci-font-code` is a monospace stack, and `--font-mono` aliases it. The file imports Inter and Vazirmatn font weights, with comments describing their script fallback roles. [src/app/globals.css:4-25](), [src/app/globals.css:27-38]()

The design-system bridge test verifies token aliasing and checks that the root and dark token blocks use kit-backed values rather than local hex color literals. [tests/unit/design-kit-bridge.test.ts:48-89]()

Sources: [src/app/globals.css:1-11](), [src/app/globals.css:27-48](), [src/app/globals.css:55-114](), [src/app/globals.css:116-138](), [tests/unit/design-kit-bridge.test.ts:48-89]()

---

# Page: Provider & Combo Management Pages

# Provider & Combo Management Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/features/15420-loop-detection.md](changelog.d/features/15420-loop-detection.md)
- [changelog.d/features/15421-model-compaction.md](changelog.d/features/15421-model-compaction.md)
- [changelog.d/features/18846-combo-builder-nadir-settings.md](changelog.d/features/18846-combo-builder-nadir-settings.md)
- [changelog.d/features/19065-zed-hosted-orb-billing-balance.md](changelog.d/features/19065-zed-hosted-orb-billing-balance.md)
- [changelog.d/fixes/18288-commandcode-stable-session-id.md](changelog.d/fixes/18288-commandcode-stable-session-id.md)
- [changelog.d/fixes/19430-classify429-per-minute-and-spent-budget.md](changelog.d/fixes/19430-classify429-per-minute-and-spent-budget.md)
- [changelog.d/fixes/19430-muse-bulk-key-whole.md](changelog.d/fixes/19430-muse-bulk-key-whole.md)
- [changelog.d/maintenance/19430-circuit-breaker-persist-on-change.md](changelog.d/maintenance/19430-circuit-breaker-persist-on-change.md)
- [docs/diagrams/auto-combo-scoring.mmd](docs/diagrams/auto-combo-scoring.mmd)
- [docs/guides/FEATURES.md](docs/guides/FEATURES.md)
- [docs/routing/AUTO-COMBO.md](docs/routing/AUTO-COMBO.md)
- [open-sse/config/providers/registry/command-code/index.ts](open-sse/config/providers/registry/command-code/index.ts)
- [open-sse/executors/commandCode.ts](open-sse/executors/commandCode.ts)
- [open-sse/executors/commandCode/sessionId.ts](open-sse/executors/commandCode/sessionId.ts)
- [open-sse/executors/copilot-web.ts](open-sse/executors/copilot-web.ts)
- [open-sse/handlers/responsesHandler.ts](open-sse/handlers/responsesHandler.ts)
- [open-sse/services/agenticCompaction.ts](open-sse/services/agenticCompaction.ts)
- [open-sse/services/agenticLoopGuard.ts](open-sse/services/agenticLoopGuard.ts)
- [open-sse/services/agenticPipeline.ts](open-sse/services/agenticPipeline.ts)
- [open-sse/services/autoCombo/__tests__/chaosEngine.test.ts](open-sse/services/autoCombo/__tests__/chaosEngine.test.ts)
- [open-sse/services/autoCombo/__tests__/chaosVirtualCombo.test.ts](open-sse/services/autoCombo/__tests__/chaosVirtualCombo.test.ts)
- [open-sse/services/autoCombo/__tests__/speedRanking.test.ts](open-sse/services/autoCombo/__tests__/speedRanking.test.ts)
- [open-sse/services/autoCombo/autoPrefix.ts](open-sse/services/autoCombo/autoPrefix.ts)
- [open-sse/services/autoCombo/chaosEngine.ts](open-sse/services/autoCombo/chaosEngine.ts)
- [open-sse/services/autoCombo/complexityRouter.ts](open-sse/services/autoCombo/complexityRouter.ts)
- [open-sse/services/autoCombo/engine.ts](open-sse/services/autoCombo/engine.ts)
- [open-sse/services/autoCombo/index.ts](open-sse/services/autoCombo/index.ts)
- [open-sse/services/autoCombo/modePacks.ts](open-sse/services/autoCombo/modePacks.ts)
- [open-sse/services/autoCombo/routerStrategy.ts](open-sse/services/autoCombo/routerStrategy.ts)
- [open-sse/services/autoCombo/scoring.ts](open-sse/services/autoCombo/scoring.ts)
- [open-sse/services/autoCombo/speedRanking.ts](open-sse/services/autoCombo/speedRanking.ts)
- [open-sse/services/combo/autoConfig.ts](open-sse/services/combo/autoConfig.ts)
- [open-sse/services/combo/resolveAutoStrategy.ts](open-sse/services/combo/resolveAutoStrategy.ts)
- [open-sse/services/comboConfig.ts](open-sse/services/comboConfig.ts)
- [open-sse/services/usage/zedHosted.ts](open-sse/services/usage/zedHosted.ts)
- [open-sse/translator/response/openai-responses/functionCallIdentity.ts](open-sse/translator/response/openai-responses/functionCallIdentity.ts)
- [open-sse/translator/response/openai-responses/toolCallLifecycle.ts](open-sse/translator/response/openai-responses/toolCallLifecycle.ts)
- [open-sse/utils/toolCallName.ts](open-sse/utils/toolCallName.ts)
- [scripts/check/check-docs-counts-sync.mjs](scripts/check/check-docs-counts-sync.mjs)
- [src/app/(dashboard)/dashboard/combos/BuilderIntelligentStep.tsx](src/app/(dashboard)/dashboard/combos/BuilderIntelligentStep.tsx)
- [src/app/(dashboard)/dashboard/combos/page.tsx](src/app/(dashboard)/dashboard/combos/page.tsx)
- [src/app/(dashboard)/dashboard/compression/page.tsx](src/app/(dashboard)/dashboard/compression/page.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/ProviderDetailPageClient.tsx](src/app/(dashboard)/dashboard/providers/[id]/ProviderDetailPageClient.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/ProviderModalsPanel.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/ProviderModalsPanel.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/dual-auth-actions.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/dual-auth-actions.test.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/modals/QuotaScrapingFields.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/modals/QuotaScrapingFields.tsx)
- [src/app/(dashboard)/dashboard/providers/[id]/components/modals/connectionProviderSpecificData.ts](src/app/(dashboard)/dashboard/providers/[id]/components/modals/connectionProviderSpecificData.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/components/modals/quotaScrapingFieldValues.ts](src/app/(dashboard)/dashboard/providers/[id]/components/modals/quotaScrapingFieldValues.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/providerInputParsers.ts](src/app/(dashboard)/dashboard/providers/[id]/providerInputParsers.ts)
- [src/app/(dashboard)/dashboard/providers/page.tsx](src/app/(dashboard)/dashboard/providers/page.tsx)
- [src/app/(dashboard)/dashboard/providers/providerPageUtils.ts](src/app/(dashboard)/dashboard/providers/providerPageUtils.ts)
- [src/app/api/pricing/route.ts](src/app/api/pricing/route.ts)
- [src/app/api/provider-nodes/[id]/route.ts](src/app/api/provider-nodes/[id]/route.ts)
- [src/app/api/provider-nodes/route.ts](src/app/api/provider-nodes/route.ts)
- [src/app/api/provider-nodes/validate/route.ts](src/app/api/provider-nodes/validate/route.ts)
- [src/app/api/providers/bulk/route.ts](src/app/api/providers/bulk/route.ts)
- [src/lib/combos/intelligentRouting.ts](src/lib/combos/intelligentRouting.ts)
- [src/lib/compliance/providerAudit.ts](src/lib/compliance/providerAudit.ts)
- [src/lib/db/migrations/103_strip_legacy_combo_config_keys.sql](src/lib/db/migrations/103_strip_legacy_combo_config_keys.sql)
- [src/lib/db/providers/providerSpecificDataSecrets.ts](src/lib/db/providers/providerSpecificDataSecrets.ts)
- [src/lib/providers/catalog.ts](src/lib/providers/catalog.ts)
- [src/lib/providers/requestDefaults.ts](src/lib/providers/requestDefaults.ts)
- [src/lib/providers/validation/openaiFormat.ts](src/lib/providers/validation/openaiFormat.ts)
- [src/shared/constants/routingStrategies.ts](src/shared/constants/routingStrategies.ts)
- [src/shared/schemas/validation.ts](src/shared/schemas/validation.ts)
- [src/shared/utils/bulkApiKeyParser.ts](src/shared/utils/bulkApiKeyParser.ts)
- [src/shared/utils/circuitBreaker.ts](src/shared/utils/circuitBreaker.ts)
- [src/shared/utils/classify429.ts](src/shared/utils/classify429.ts)
- [src/shared/utils/turkishText.ts](src/shared/utils/turkishText.ts)
- [src/shared/validation/providerSpecificData.ts](src/shared/validation/providerSpecificData.ts)
- [src/shared/validation/schemas/combo.ts](src/shared/validation/schemas/combo.ts)
- [tests/unit/BuilderIntelligentStep-nadir-settings.test.tsx](tests/unit/BuilderIntelligentStep-nadir-settings.test.tsx)
- [tests/unit/agentic-loop-detection.test.ts](tests/unit/agentic-loop-detection.test.ts)
- [tests/unit/agentic-model-compaction.test.ts](tests/unit/agentic-model-compaction.test.ts)
- [tests/unit/auto-combo-engine.test.ts](tests/unit/auto-combo-engine.test.ts)
- [tests/unit/autoPrefix.test.ts](tests/unit/autoPrefix.test.ts)
- [tests/unit/autocombo-unification.test.ts](tests/unit/autocombo-unification.test.ts)
- [tests/unit/bulk-add-keys-no-overwrite-2587.test.ts](tests/unit/bulk-add-keys-no-overwrite-2587.test.ts)
- [tests/unit/bulk-api-key-parser-cloudflare.test.ts](tests/unit/bulk-api-key-parser-cloudflare.test.ts)
- [tests/unit/bulk-api-key-parser-muse-key.test.ts](tests/unit/bulk-api-key-parser-muse-key.test.ts)
- [tests/unit/bulkApiKeyParser.test.ts](tests/unit/bulkApiKeyParser.test.ts)
- [tests/unit/chaos-non-stream-json.test.ts](tests/unit/chaos-non-stream-json.test.ts)
- [tests/unit/check-docs-counts-quality-pinning.test.ts](tests/unit/check-docs-counts-quality-pinning.test.ts)
- [tests/unit/check-docs-counts-sync.test.ts](tests/unit/check-docs-counts-sync.test.ts)
- [tests/unit/circuit-breaker-failure-kind.test.ts](tests/unit/circuit-breaker-failure-kind.test.ts)
- [tests/unit/circuit-breaker-persist-on-change.test.ts](tests/unit/circuit-breaker-persist-on-change.test.ts)
- [tests/unit/classify429-per-minute-and-spent-budget.test.ts](tests/unit/classify429-per-minute-and-spent-budget.test.ts)
- [tests/unit/classify429.test.ts](tests/unit/classify429.test.ts)
- [tests/unit/combo-agentic-pipeline.test.ts](tests/unit/combo-agentic-pipeline.test.ts)
- [tests/unit/combo-auto-config-split.test.ts](tests/unit/combo-auto-config-split.test.ts)
- [tests/unit/combo-config.test.ts](tests/unit/combo-config.test.ts)
- [tests/unit/combo-resolve-auto-strategy-split.test.ts](tests/unit/combo-resolve-auto-strategy-split.test.ts)
- [tests/unit/combo-silent-stop-gaps.test.ts](tests/unit/combo-silent-stop-gaps.test.ts)
- [tests/unit/command-code-executor.test.ts](tests/unit/command-code-executor.test.ts)
- [tests/unit/command-code-kimi-k3-1-pro-5172.test.ts](tests/unit/command-code-kimi-k3-1-pro-5172.test.ts)
- [tests/unit/command-code-maxtokens-negative-5166.test.ts](tests/unit/command-code-maxtokens-negative-5166.test.ts)
- [tests/unit/command-code-user-array-5166.test.ts](tests/unit/command-code-user-array-5166.test.ts)
- [tests/unit/command-code-vision.test.ts](tests/unit/command-code-vision.test.ts)
- [tests/unit/commandcode-cli-recovery-residual-14629.test.ts](tests/unit/commandcode-cli-recovery-residual-14629.test.ts)
- [tests/unit/commandcode-cli-session-id.test.ts](tests/unit/commandcode-cli-session-id.test.ts)
- [tests/unit/compression/ponytail-catalog.test.ts](tests/unit/compression/ponytail-catalog.test.ts)
- [tests/unit/copilot-web-executor.test.ts](tests/unit/copilot-web-executor.test.ts)
- [tests/unit/deepseek-v4-flash-vision-catalog.test.ts](tests/unit/deepseek-v4-flash-vision-catalog.test.ts)
- [tests/unit/executor-command-code.test.ts](tests/unit/executor-command-code.test.ts)
- [tests/unit/free-catalog-no-confidence-field.test.ts](tests/unit/free-catalog-no-confidence-field.test.ts)
- [tests/unit/guardrails/vision-bridge-sse-and-reasoning.test.ts](tests/unit/guardrails/vision-bridge-sse-and-reasoning.test.ts)
- [tests/unit/intelligent-routing-weight-edit.test.ts](tests/unit/intelligent-routing-weight-edit.test.ts)
- [tests/unit/issue-7284-connection-test-masks-429.test.ts](tests/unit/issue-7284-connection-test-masks-429.test.ts)
- [tests/unit/provider-models-target-format-scoping.test.ts](tests/unit/provider-models-target-format-scoping.test.ts)
- [tests/unit/provider-section-visibility.test.ts](tests/unit/provider-section-visibility.test.ts)
- [tests/unit/provider-specific-data-schema.test.ts](tests/unit/provider-specific-data-schema.test.ts)
- [tests/unit/provider-specific-data-secrets-drift.test.ts](tests/unit/provider-specific-data-secrets-drift.test.ts)
- [tests/unit/provider-validation-specialty.test.ts](tests/unit/provider-validation-specialty.test.ts)
- [tests/unit/providers-bulk-route.test.ts](tests/unit/providers-bulk-route.test.ts)
- [tests/unit/providers-page-utils.test.ts](tests/unit/providers-page-utils.test.ts)
- [tests/unit/providers-route-managed-catalog.test.ts](tests/unit/providers-route-managed-catalog.test.ts)
- [tests/unit/request-defaults-store-session.test.ts](tests/unit/request-defaults-store-session.test.ts)
- [tests/unit/responses-handler.test.ts](tests/unit/responses-handler.test.ts)
- [tests/unit/responses-tool-call-lifecycle-16106.test.ts](tests/unit/responses-tool-call-lifecycle-16106.test.ts)
- [tests/unit/router-strategies.test.ts](tests/unit/router-strategies.test.ts)
- [tests/unit/t25-provider-validation-modelid-fallback.test.ts](tests/unit/t25-provider-validation-modelid-fallback.test.ts)
- [tests/unit/turkishText.test.ts](tests/unit/turkishText.test.ts)
- [tests/unit/ui/intelligent-routing-weight-edit.test.tsx](tests/unit/ui/intelligent-routing-weight-edit.test.tsx)
- [tests/unit/zed-hosted-billing-portal-field.test.ts](tests/unit/zed-hosted-billing-portal-field.test.ts)

</details>



This page details the technical architecture and implementation of the Provider and Combo management subsystems within the OmniRoute Next.js dashboard. It covers the providers list and detail pages, connection and API key configuration modals, custom model management sections, the combo builder interface, and the unified model selection modal.

## Provider Management

The provider management interface controls upstream API integrations, credentials, health monitoring, and connection parameters.

### Provider List Page (`src/app/(dashboard)/dashboard/providers/page.tsx`)

The main provider hub renders a grid of provider cards categorized by authentication model and supported capabilities [src/app/(dashboard)/dashboard/providers/page.tsx:1-201](). It synchronizes display settings and search filters with URL query parameters via `useProviderUrlFilters` and `loadProviderPageData` [src/app/(dashboard)/dashboard/providers/page.tsx:37-51]().

Key parameters handled at the list level:
*   `search`: Filters providers by identifier or display name [src/app/(dashboard)/dashboard/providers/providerPageUtils.ts:128-128]().
*   `cat`: Filters by structural category (`oauth`, `ide`, `free`, `no-auth`) [src/app/(dashboard)/dashboard/providers/providerPageUtils.ts:131-131]().
*   `media`: Filters by supported media modality (`image`, `video`, `music`) [src/app/(dashboard)/dashboard/providers/providerPageUtils.ts:132-132]().

Sources:
* `src/app/(dashboard)/dashboard/providers/page.tsx`
* `src/app/(dashboard)/dashboard/providers/providerPageUtils.ts`

### Provider Detail Page Client (`src/app/(dashboard)/dashboard/providers/[id]/ProviderDetailPageClient.tsx`)

Individual provider configurations are managed through `ProviderDetailPageClient`, which orchestrates sub-components for connection rows, cooling states, custom model registration, and compatibility overrides [src/app/(dashboard)/dashboard/providers/[id]/ProviderDetailPageClient.tsx:1-128]().

It manages specialized modal states for actions such as bulk key injection, Volcengine and Kimi credential setups, and OAuth authorization flows [src/app/(dashboard)/dashboard/providers/[id]/ProviderDetailPageClient.tsx:84-116]().

Sources:
* `src/app/(dashboard)/dashboard/providers/[id]/page.tsx`
* `src/app/(dashboard)/dashboard/providers/[id]/ProviderDetailPageClient.tsx`

---

## Connection & API Key Modals

Modals handle ingestion and modification of upstream provider credentials, rate limit overrides, and provider-specific flags.

### Add API Key Modal (`src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx`)

`AddApiKeyModal` dynamically renders input fields based on whether the provider requires standard API keys, OAuth tokens, web sessions, or custom base URLs [src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx:1-172]().

*   **Bulk Parsing**: Supports parsing bulk lists of keys via `parseBulkApiKeys` [src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx:24-24]() for supported providers [src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx:21-21]().
*   **Provider-Specific Data**: Constructs payloads using `buildAddProviderSpecificData` to capture tuning values like Codex reasoning effort or Alibaba region settings [src/app/(dashboard)/dashboard/providers/[id]/components/modals/connectionProviderSpecificData.ts]().

Sources:
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx`
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/connectionProviderSpecificData.ts`

### Edit Connection Modal (`src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx`)

`EditConnectionModal` allows fine-grained adjustments to existing connection parameters [src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx:1-176]().

*   **Rate Limit Overrides**: Captures connection-level RPM, RPD, TPM, and TPD constraints via `buildRateLimitOverridesFromForm` [src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx:28-30]().
*   **Advanced Features**: Embeds quota scraping configuration fields (`QuotaScrapingFields`) and peak-hour protection editors (`PeakHourProtectionEditor`) [src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx:79-92]().

Sources:
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx`
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/QuotaScrapingFields.tsx`

---

## Model Sections & Validation Schemas

OmniRoute supports registering custom models, defining compatibility transformations, and setting token boundaries.

### Combo Configuration and Validation (`src/shared/validation/schemas/combo.ts`)

Combo routing and model step inputs are strictly validated using Zod schemas [src/shared/validation/schemas/combo.ts:1-161]().

*   `comboModelStepInputSchema`: Validates individual model steps, supporting provider overrides, custom connection pinning, and step-local prompts [src/shared/validation/schemas/combo.ts:27-41]().
*   `responseValidationSchema`: Implements custom response-body validation rules (forbidden/required substrings, JSONPath assertions) to trigger failover on semantic failure [src/shared/validation/schemas/combo.ts:153-161]().
*   `scoringWeightsSchema`: Configures heuristic balancing across quota, health, cost, and latency dimensions [src/shared/validation/schemas/combo.ts:80-110]().

Sources:
* `src/shared/validation/schemas/combo.ts`
* `open-sse/services/comboConfig.ts`

---

## Combo Builder & Routing Strategies

Combos chain models together using routing strategies like priority fallback, context relay, or reset-aware round-robin.

### Combo Builder Interface (`src/app/(dashboard)/dashboard/combos/page.tsx`)

The combo management interface (`src/app/(dashboard)/dashboard/combos/page.tsx`) guides operators through step-by-step combo composition [src/app/(dashboard)/dashboard/combos/page.tsx:1-168]().

*   **Builder Stages**: Managed through workflow state helpers (`COMBO_BUILDER_STAGES`, `getComboBuilderStages`) [src/app/(dashboard)/dashboard/combos/page.tsx:70-85]().
*   **Routing Strategies**: Integrates strategy pickers based on `ROUTING_STRATEGIES` (`priority`, `context-relay`, `reset-aware`) [src/app/(dashboard)/dashboard/combos/page.tsx:68-68, 151-162]().
*   **Global Model Search**: Embeds `GlobalModelSearchPanel` and lazy-loaded `ModelSelectModal` instances for candidate selection [src/app/(dashboard)/dashboard/combos/page.tsx:29-29, 142-144]().

Sources:
* `src/app/(dashboard)/dashboard/combos/page.tsx`
* `src/shared/constants/routingStrategies.ts`

---

## Model Select Modal & Unified Catalog

The unified model selection modal allows users to pick models from across all connected providers and custom catalogs.

*   **Unified Catalog**: Consolidates native models, synced provider catalogs, and local custom models into a searchable interface.
*   **Dynamic Filtering**: Filters items by capability flags (chat, embedding, vision, audio) and provider ownership.

Sources:
* `src/app/(dashboard)/dashboard/combos/page.tsx`
* `src/app/api/v1/models/route.ts`

---

## Architectural Data Flow

Diagram Title: "Provider and Combo Management Data Flow"

```mermaid
graph TD
    subgraph "Client_Layer"
        PPage["src/app/(dashboard)/dashboard/providers/page.tsx"]
        CPage["src/app/(dashboard)/dashboard/combos/page.tsx"]
        AddModal["src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx"]
        EditModal["src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx"]
        ModelModal["src/shared/components/ModelSelectModal.tsx"]
    end

    subgraph "Validation_and_Services"
        ComboSchema["src/shared/validation/schemas/combo.ts"]
        ComboConfig["open-sse/services/comboConfig.ts"]
        ProviderUtils["src/app/(dashboard)/dashboard/providers/providerPageUtils.ts"]
    end

    subgraph "Persistence_Layer"
        DbCore["src/lib/db/core.ts"]
    end

    PPage -->|Reads Config| ProviderUtils
    AddModal -->|Validates Input| DbCore
    EditModal -->|Updates Limits| DbCore
    CPage -->|Applies Schema| ComboSchema
    CPage -->|Resolves Config| ComboConfig
    CPage -->|Opens Modal| ModelModal
    ModelModal -->|Queries Catalog| DbCore
```

Sources:
* `src/app/(dashboard)/dashboard/providers/page.tsx`
* `src/app/(dashboard)/dashboard/combos/page.tsx`
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx`
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx`
* `src/shared/validation/schemas/combo.ts`
* `open-sse/services/comboConfig.ts`

---

## Code Entity to Natural Language Mapping

Diagram Title: "Management Subsystem Entity Mapping"

```mermaid
classDiagram
    direction BT
    class ProvidersPage {
      +page.tsx
      +providerPageUtils.ts
    }
    class ConnectionModals {
      +AddApiKeyModal.tsx
      +EditConnectionModal.tsx
      +connectionProviderSpecificData.ts
    }
    class ComboBuilder {
      +combos/page.tsx
      +schemas/combo.ts
      +comboConfig.ts
    }
    class ModelSelection {
      +ModelSelectModal.tsx
    }

    ProvidersPage --> ConnectionModals : "manages credentials"
    ComboBuilder --> ModelSelection : "selects targets"
    ConnectionModals --> ProvidersPage : "updates provider state"
    ComboBuilder --> ConnectionModals : "targets connections"
```

Sources:
* `src/app/(dashboard)/dashboard/providers/page.tsx`
* `src/app/(dashboard)/dashboard/providers/providerPageUtils.ts`
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/AddApiKeyModal.tsx`
* `src/app/(dashboard)/dashboard/providers/[id]/components/modals/EditConnectionModal.tsx`
* `src/app/(dashboard)/dashboard/combos/page.tsx`
* `src/shared/validation/schemas/combo.ts`
* `open-sse/services/comboConfig.ts`

---

# Page: Settings, Endpoint & Proxy Pages

# Settings, Endpoint & Proxy Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19021-cch-sign-billing-line-only.md](changelog.d/fixes/19021-cch-sign-billing-line-only.md)
- [changelog.d/fixes/19561-endpoint-tunnel-rows-mobile.md](changelog.d/fixes/19561-endpoint-tunnel-rows-mobile.md)
- [open-sse/services/ccBridgeTransforms.ts](open-sse/services/ccBridgeTransforms.ts)
- [open-sse/services/claudeCodeCCH.ts](open-sse/services/claudeCodeCCH.ts)
- [open-sse/services/claudeCodeFingerprint.ts](open-sse/services/claudeCodeFingerprint.ts)
- [open-sse/services/claudeCodeObfuscation.ts](open-sse/services/claudeCodeObfuscation.ts)
- [open-sse/services/systemTransforms.ts](open-sse/services/systemTransforms.ts)
- [src/app/(dashboard)/dashboard/api-manager/[id]/access/tabs/LimitsTab.tsx](src/app/(dashboard)/dashboard/api-manager/[id]/access/tabs/LimitsTab.tsx)
- [src/app/(dashboard)/dashboard/api-manager/components/UsageLimitSettings.tsx](src/app/(dashboard)/dashboard/api-manager/components/UsageLimitSettings.tsx)
- [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx](src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx)
- [src/app/(dashboard)/dashboard/endpoint/__tests__/EndpointPageClient.test.tsx](src/app/(dashboard)/dashboard/endpoint/__tests__/EndpointPageClient.test.tsx)
- [src/app/(dashboard)/dashboard/playground/PlaygroundStudio.tsx](src/app/(dashboard)/dashboard/playground/PlaygroundStudio.tsx)
- [src/app/(dashboard)/dashboard/playground/components/ExportCodeModal.tsx](src/app/(dashboard)/dashboard/playground/components/ExportCodeModal.tsx)
- [src/app/(dashboard)/dashboard/playground/components/ImageResultsInline.tsx](src/app/(dashboard)/dashboard/playground/components/ImageResultsInline.tsx)
- [src/app/(dashboard)/dashboard/playground/components/ImprovePromptButton.tsx](src/app/(dashboard)/dashboard/playground/components/ImprovePromptButton.tsx)
- [src/app/(dashboard)/dashboard/playground/components/PresetPicker.tsx](src/app/(dashboard)/dashboard/playground/components/PresetPicker.tsx)
- [src/app/(dashboard)/dashboard/playground/components/StructuredOutputEditor.tsx](src/app/(dashboard)/dashboard/playground/components/StructuredOutputEditor.tsx)
- [src/app/(dashboard)/dashboard/playground/components/StudioConfigPane.tsx](src/app/(dashboard)/dashboard/playground/components/StudioConfigPane.tsx)
- [src/app/(dashboard)/dashboard/playground/components/StudioTopBar.tsx](src/app/(dashboard)/dashboard/playground/components/StudioTopBar.tsx)
- [src/app/(dashboard)/dashboard/playground/components/ToolsBuilder.tsx](src/app/(dashboard)/dashboard/playground/components/ToolsBuilder.tsx)
- [src/app/(dashboard)/dashboard/playground/components/tabs/ApiTab.tsx](src/app/(dashboard)/dashboard/playground/components/tabs/ApiTab.tsx)
- [src/app/(dashboard)/dashboard/playground/components/tabs/BuildTab.tsx](src/app/(dashboard)/dashboard/playground/components/tabs/BuildTab.tsx)
- [src/app/(dashboard)/dashboard/playground/components/tabs/build/BuildWizard.tsx](src/app/(dashboard)/dashboard/playground/components/tabs/build/BuildWizard.tsx)
- [src/app/(dashboard)/dashboard/settings/appearance/page.tsx](src/app/(dashboard)/dashboard/settings/appearance/page.tsx)
- [src/app/(dashboard)/dashboard/settings/components/AccountEmailVisibilitySetting.tsx](src/app/(dashboard)/dashboard/settings/components/AccountEmailVisibilitySetting.tsx)
- [src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx](src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx)
- [src/app/(dashboard)/dashboard/settings/components/ProxyRegistryManager.tsx](src/app/(dashboard)/dashboard/settings/components/ProxyRegistryManager.tsx)
- [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx](src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx)
- [src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx](src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx)
- [src/app/(dashboard)/dashboard/settings/components/proxyStrategyOptions.ts](src/app/(dashboard)/dashboard/settings/components/proxyStrategyOptions.ts)
- [src/app/(dashboard)/dashboard/settings/components/systemTransformsHermesDefaults.ts](src/app/(dashboard)/dashboard/settings/components/systemTransformsHermesDefaults.ts)
- [src/app/(dashboard)/dashboard/tokens/page.tsx](src/app/(dashboard)/dashboard/tokens/page.tsx)
- [src/app/api/settings/proxies/pool/route.ts](src/app/api/settings/proxies/pool/route.ts)
- [src/app/api/settings/route.ts](src/app/api/settings/route.ts)
- [src/lib/config/runtimeSettings.ts](src/lib/config/runtimeSettings.ts)
- [src/lib/db/proxies.ts](src/lib/db/proxies.ts)
- [src/lib/db/proxies/mappers.ts](src/lib/db/proxies/mappers.ts)
- [src/lib/db/proxies/types.ts](src/lib/db/proxies/types.ts)
- [src/lib/db/proxySubscriptions.ts](src/lib/db/proxySubscriptions.ts)
- [src/lib/db/settings.ts](src/lib/db/settings.ts)
- [src/lib/proxySubscription/parse.ts](src/lib/proxySubscription/parse.ts)
- [src/lib/proxySubscription/proxyTransitionSubscriber.ts](src/lib/proxySubscription/proxyTransitionSubscriber.ts)
- [src/lib/proxySubscription/selectorClient.ts](src/lib/proxySubscription/selectorClient.ts)
- [src/lib/proxySubscription/selectorTrigger.ts](src/lib/proxySubscription/selectorTrigger.ts)
- [src/lib/proxySubscription/staleNodes.ts](src/lib/proxySubscription/staleNodes.ts)
- [src/lib/proxySubscription/subscriptionService.ts](src/lib/proxySubscription/subscriptionService.ts)
- [src/shared/validation/schemas/proxy.ts](src/shared/validation/schemas/proxy.ts)
- [src/shared/validation/settingsSchemas.ts](src/shared/validation/settingsSchemas.ts)
- [tests/unit/8350-hermes-oauth-usage-400.test.ts](tests/unit/8350-hermes-oauth-usage-400.test.ts)
- [tests/unit/authz-bypass-globalthis-13995.test.ts](tests/unit/authz-bypass-globalthis-13995.test.ts)
- [tests/unit/cch-signs-billing-header-only.test.ts](tests/unit/cch-signs-billing-header-only.test.ts)
- [tests/unit/claude-code-obfuscation.test.ts](tests/unit/claude-code-obfuscation.test.ts)
- [tests/unit/dashboard-endpoint-tunnel-rows-mobile-19553.test.ts](tests/unit/dashboard-endpoint-tunnel-rows-mobile-19553.test.ts)
- [tests/unit/db-proxies-crud.test.ts](tests/unit/db-proxies-crud.test.ts)
- [tests/unit/db-settings-crud.test.ts](tests/unit/db-settings-crud.test.ts)
- [tests/unit/proxy-bulk-import-dedup-7594.test.ts](tests/unit/proxy-bulk-import-dedup-7594.test.ts)
- [tests/unit/proxy-registry-attach.test.ts](tests/unit/proxy-registry-attach.test.ts)
- [tests/unit/proxy-registry.test.ts](tests/unit/proxy-registry.test.ts)
- [tests/unit/proxy-scope-id-guard.test.ts](tests/unit/proxy-scope-id-guard.test.ts)
- [tests/unit/proxy-selector-member-refusal-memory.test.ts](tests/unit/proxy-selector-member-refusal-memory.test.ts)
- [tests/unit/proxy-subscription-disabled-refresh.test.ts](tests/unit/proxy-subscription-disabled-refresh.test.ts)
- [tests/unit/proxySubscription.defaultPorts.test.ts](tests/unit/proxySubscription.defaultPorts.test.ts)
- [tests/unit/proxySubscription.lastgood.test.ts](tests/unit/proxySubscription.lastgood.test.ts)
- [tests/unit/proxySubscription.percentLabels.test.ts](tests/unit/proxySubscription.percentLabels.test.ts)
- [tests/unit/proxySubscription.selectorMemberMemory.test.ts](tests/unit/proxySubscription.selectorMemberMemory.test.ts)
- [tests/unit/proxySubscription.selectorThrottledTrace.test.ts](tests/unit/proxySubscription.selectorThrottledTrace.test.ts)
- [tests/unit/proxySubscription.selectorTransition.test.ts](tests/unit/proxySubscription.selectorTransition.test.ts)
- [tests/unit/proxySubscription.selectorUnservedMember.test.ts](tests/unit/proxySubscription.selectorUnservedMember.test.ts)
- [tests/unit/repro-8995.test.ts](tests/unit/repro-8995.test.ts)
- [tests/unit/settings/background-degradation-deletions-12424.test.ts](tests/unit/settings/background-degradation-deletions-12424.test.ts)
- [tests/unit/system-prompt-runtime-hotreload.test.ts](tests/unit/system-prompt-runtime-hotreload.test.ts)
- [tests/unit/system-transforms-provider-scope.test.ts](tests/unit/system-transforms-provider-scope.test.ts)
- [tests/unit/system-transforms.test.ts](tests/unit/system-transforms.test.ts)
- [tests/unit/ui-kit-emoji-glyphs-18071.test.ts](tests/unit/ui-kit-emoji-glyphs-18071.test.ts)
- [tests/unit/ui/playground-api-tab.test.tsx](tests/unit/ui/playground-api-tab.test.tsx)
- [tests/unit/ui/playground-build-tab.test.tsx](tests/unit/ui/playground-build-tab.test.tsx)
- [tests/unit/ui/playground-config-pane.test.tsx](tests/unit/ui/playground-config-pane.test.tsx)
- [tests/unit/ui/playground-export-modal.test.tsx](tests/unit/ui/playground-export-modal.test.tsx)
- [tests/unit/ui/playground-improve-prompt-button.test.tsx](tests/unit/ui/playground-improve-prompt-button.test.tsx)
- [tests/unit/ui/playground-preset-picker.test.tsx](tests/unit/ui/playground-preset-picker.test.tsx)
- [tests/unit/ui/playground-studio.test.tsx](tests/unit/ui/playground-studio.test.tsx)
- [tests/unit/v388-phase4-playground.test.ts](tests/unit/v388-phase4-playground.test.ts)

</details>



This page details the technical implementation of OmniRoute's management interfaces, including the unified settings dashboard tabs, the endpoint playground and API dashboard (MCP, A2A, context sources), and the proxy registry manager.

---

## Settings Tabs

OmniRoute features a persistent settings architecture backed by SQLite [src/lib/db/settings.ts:5-17] and validated via Zod schemas [src/shared/validation/settingsSchemas.ts:8-10]. Settings are dynamically exposed and updated through the `/api/settings` endpoint [src/app/api/settings/route.ts:4-8].

### Appearance Tab

The Appearance tab (`src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx`) governs visual theming, UI mode toggles, and desktop integration features.

*   **Theme Management**: Uses the `useTheme` hook to toggle between light, dark, and system themes [src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx:8,134-164]().
*   **Palette Selection**: Supports standard themes via `APPEARANCE_PALETTES` and `normalizeAppearancePalette` [src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx:16-18,189-196]().
*   **Combo Configuration Modes**: Switches between `guided` and `expert` modes via `COMBO_CONFIG_MODE_SETTING_KEY` [src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx:11-14,45]().
*   **Electron Integration**: Detects desktop runtime using `useIsElectron` and queries native autostart status via `window.electronAPI.getAutostartStatus()` [src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx:9-10,25-34]().

```mermaid
graph TD
    subgraph "Client Space"
        A["AppearanceTab.tsx"] --> B["useTheme()"]
        A --> C["fetch /api/settings"]
        D["PATCH /api/settings"] --> C
    end

    subgraph "Server Route Space"
        C --> E["src/app/api/settings/route.ts"]
        E --> F["updateSettingsSchema"]
        E --> G["src/lib/db/settings.ts"]
    end

    subgraph "Persistence Space"
        G --> H["encrypt() / decrypt()"]
        G --> I["getDbInstance()"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:2px
```
Sources:
* `src/app/(dashboard)/dashboard/settings/components/AppearanceTab.tsx`
* `src/app/api/settings/route.ts`
* `src/lib/db/settings.ts`
* `src/shared/validation/settingsSchemas.ts`

### Routing Tab

The Routing tab (`src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx`) manages request transformation pipelines, provider adapters, and routing policies.

*   **System Transforms Pipeline**: Configures per-provider body transformation pipelines (`drop_paragraph_if_contains`, `drop_paragraph_if_starts_with`, `replace_text`, `obfuscate_words`, `inject_billing_header`) [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:94-182]().
*   **Provider Catalog**: Maps canonical AI providers from `AI_PROVIDERS` alongside synthetic relay surfaces like `anthropic-compatible-cc` [src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx:27-40]().
*   **Runtime Propagation**: Changes are applied dynamically to runtime execution layers via `src/lib/config/runtimeSettings.ts` [src/lib/config/runtimeSettings.ts:20-37]().

Sources:
* `src/app/(dashboard)/dashboard/settings/components/RoutingTab.tsx`
* `src/lib/config/runtimeSettings.ts`
* `open-sse/services/systemTransforms.ts`

### Resilience, Storage, Cache & Compression Tabs

*   **Resilience Tab**: Controls fallback strategies (`accountFallbackStrategySchema`), circuit breaker timeouts, and model lockout parameters [src/shared/validation/settingsSchemas.ts:39-41]().
*   **Storage Tab**: Implemented via `SystemStorageTab.tsx` [src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx:41](), handling SQLite database backups (`fetchDatabaseSettingsData`, `backupDbFile`), vacuum operations, and log purging metrics [src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx:30-174]().
*   **Cache & Compression Tabs**: Configure prompt caching policies (`signatureCacheModeValues`) and upstream text transformation parameters.

Sources:
* `src/shared/validation/settingsSchemas.ts`
* `src/app/(dashboard)/dashboard/settings/components/SystemStorageTab.tsx`
* `src/lib/db/settings.ts`

### Settings API Endpoint (`/api/settings`)

The backend settings controller handles retrieval, optimistic concurrency control, and security validation.

*   **CAS & Concurrency**: Uses `If-Match` headers or `expectedRevision` payload checks against `readSettingsRevision()` to prevent race conditions [src/app/api/settings/route.ts:71,97-112]().
*   **Operator-Only Guards**: Restricts modifications to `OPERATOR_ONLY_SETTINGS_KEYS` (e.g., OIDC configurations, management passwords) to signed-in sessions or local loopback callers, blocking API keys from mutating security posture [src/app/api/settings/route.ts:143-160]().

Sources:
* `src/app/api/settings/route.ts`
* `src/lib/db/settings.ts`

---

## Endpoint Dashboard

The Endpoint Dashboard (`src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx`) unifies access to OpenAI-compatible base URLs, Model Context Protocol (MCP) servers, Agent-to-Agent (A2A) brokers, and context sources.

*   **Tunnel Manager**: Monitors and provisions local tunneling tunnels (`CloudflaredTunnelStatus`, `TailscaleTunnelStatus`, `NgrokTunnelStatus`) [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx:39-89]().
*   **Model Summaries**: Renders provider capability mappings and model catalogs via `EndpointModelSummary` and `EndpointProviderSummary` [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx:100-116]().
*   **Context Source Integrations**: Manages external data synchronization components such as `NotionSourceCard` and `ObsidianSourceCard` [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx:28-29]().

```mermaid
graph TD
    subgraph "Dashboard Client Space"
        A["EndpointPageClient.tsx"] --> B["APIs Tab"]
        A --> C["MCPDashboard.tsx"]
        A --> D["A2ADashboard.tsx"]
        A --> E["Context Sources Tab"]
    end

    subgraph "Tunnel Services"
        B --> F["CloudflaredTunnelStatus"]
        B --> G["TailscaleTunnelStatus"]
        B --> H["NgrokTunnelStatus"]
    end

    subgraph "Context Adapters"
        E --> I["NotionSourceCard"]
        E --> J["ObsidianSourceCard"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
Sources:
* `src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.tsx`

---

## Proxy Registry Manager

The Proxy Registry Manager (`src/app/(dashboard)/dashboard/settings/components/ProxyRegistryManager.tsx`) administers upstream proxies, proxy pools, and subscription feeds.

*   **Registry CRUD**: Interacts with backend tables via `insertProxyRow` and `updateProxyRow` in `src/lib/db/proxies.ts` [src/lib/db/proxies.ts:141-207]().
*   **Bulk Import**: Parses raw block text using `parseBulkImportText` constrained by `useProxyBulkImportLimit()` [src/app/(dashboard)/dashboard/settings/components/ProxyRegistryManager.tsx:42,117]().
*   **Pool Rotation**: Supports grouping proxy IDs into scopes with rotation strategies like `round-robin` using `getScopeProxyPool` and `resolveProxyForScopeFromRegistry` [src/app/(dashboard)/dashboard/settings/components/ProxyRegistryManager.tsx:104]().
*   **Relay Support**: Configures Vercel, Deno, and Cloudflare edge relays through JSON metadata in the `notes` column [src/lib/db/proxies.ts:1-5]().

```mermaid
graph TD
    subgraph "UI Component Space"
        A["ProxyRegistryManager.tsx"] --> B["useProxyBatchOperations"]
        A --> C["parseBulkImportText"]
    end

    subgraph "API Routing Space"
        A --> D["GET/POST /api/settings/proxies"]
    end

    subgraph "Database Layer Space"
        D --> E["src/lib/db/proxies.ts"]
        E --> F["insertProxyRow"]
        E --> G["updateProxyRow"]
        E --> H["resolveProxyForScopeFromRegistry"]
        E --> I["getScopeProxyPool"]
    end

    subgraph "Persistence Store"
        F --> J["proxy_registry table"]
        G --> J
        H --> J
        I --> J
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style J fill:none,stroke:#333,stroke-width:2px
```
Sources:
* `src/app/(dashboard)/dashboard/settings/components/ProxyRegistryManager.tsx`
* `src/lib/db/proxies.ts`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.i18n-state.json](.i18n-state.json)
- [docs/guides/I18N.md](docs/guides/I18N.md)
- [docs/i18n/bs/AGENTS.md](docs/i18n/bs/AGENTS.md)
- [docs/i18n/hr/docs/reference/ENVIRONMENT.md](docs/i18n/hr/docs/reference/ENVIRONMENT.md)
- [docs/i18n/hy/docs/reference/ENVIRONMENT.md](docs/i18n/hy/docs/reference/ENVIRONMENT.md)
- [docs/i18n/km/docs/reference/ENVIRONMENT.md](docs/i18n/km/docs/reference/ENVIRONMENT.md)
- [docs/i18n/lv/docs/reference/ENVIRONMENT.md](docs/i18n/lv/docs/reference/ENVIRONMENT.md)
- [docs/i18n/pt-BR/CLAUDE.md](docs/i18n/pt-BR/CLAUDE.md)
- [docs/i18n/pt-BR/docs/architecture/ARCHITECTURE.md](docs/i18n/pt-BR/docs/architecture/ARCHITECTURE.md)
- [docs/i18n/sl/docs/reference/ENVIRONMENT.md](docs/i18n/sl/docs/reference/ENVIRONMENT.md)
- [docs/i18n/sr/docs/reference/ENVIRONMENT.md](docs/i18n/sr/docs/reference/ENVIRONMENT.md)
- [docs/i18n/ta/docs/reference/ENVIRONMENT.md](docs/i18n/ta/docs/reference/ENVIRONMENT.md)
- [docs/i18n/vi/docs/reference/ENVIRONMENT.md](docs/i18n/vi/docs/reference/ENVIRONMENT.md)
- [docs/i18n/zh-CN/docs/reference/ENVIRONMENT.md](docs/i18n/zh-CN/docs/reference/ENVIRONMENT.md)
- [docs/i18n/zh-TW/docs/reference/ENVIRONMENT.md](docs/i18n/zh-TW/docs/reference/ENVIRONMENT.md)
- [src/i18n/messages/ar.json](src/i18n/messages/ar.json)
- [src/i18n/messages/az.json](src/i18n/messages/az.json)
- [src/i18n/messages/bg.json](src/i18n/messages/bg.json)
- [src/i18n/messages/bn.json](src/i18n/messages/bn.json)
- [src/i18n/messages/cs.json](src/i18n/messages/cs.json)
- [src/i18n/messages/da.json](src/i18n/messages/da.json)
- [src/i18n/messages/de.json](src/i18n/messages/de.json)
- [src/i18n/messages/el.json](src/i18n/messages/el.json)
- [src/i18n/messages/en.json](src/i18n/messages/en.json)
- [src/i18n/messages/es.json](src/i18n/messages/es.json)
- [src/i18n/messages/et.json](src/i18n/messages/et.json)
- [src/i18n/messages/fa.json](src/i18n/messages/fa.json)
- [src/i18n/messages/fi.json](src/i18n/messages/fi.json)
- [src/i18n/messages/fr.json](src/i18n/messages/fr.json)
- [src/i18n/messages/ga.json](src/i18n/messages/ga.json)
- [src/i18n/messages/gu.json](src/i18n/messages/gu.json)
- [src/i18n/messages/he.json](src/i18n/messages/he.json)
- [src/i18n/messages/hi.json](src/i18n/messages/hi.json)
- [src/i18n/messages/hr.json](src/i18n/messages/hr.json)
- [src/i18n/messages/hu.json](src/i18n/messages/hu.json)
- [src/i18n/messages/id.json](src/i18n/messages/id.json)
- [src/i18n/messages/it.json](src/i18n/messages/it.json)
- [src/i18n/messages/ja.json](src/i18n/messages/ja.json)
- [src/i18n/messages/ko.json](src/i18n/messages/ko.json)
- [src/i18n/messages/lt.json](src/i18n/messages/lt.json)
- [src/i18n/messages/lv.json](src/i18n/messages/lv.json)
- [src/i18n/messages/mr.json](src/i18n/messages/mr.json)
- [src/i18n/messages/ms.json](src/i18n/messages/ms.json)
- [src/i18n/messages/mt.json](src/i18n/messages/mt.json)
- [src/i18n/messages/nl.json](src/i18n/messages/nl.json)
- [src/i18n/messages/no.json](src/i18n/messages/no.json)
- [src/i18n/messages/phi.json](src/i18n/messages/phi.json)
- [src/i18n/messages/pl.json](src/i18n/messages/pl.json)
- [src/i18n/messages/pt-BR.json](src/i18n/messages/pt-BR.json)
- [src/i18n/messages/pt.json](src/i18n/messages/pt.json)
- [src/i18n/messages/ro.json](src/i18n/messages/ro.json)
- [src/i18n/messages/ru.json](src/i18n/messages/ru.json)
- [src/i18n/messages/sk.json](src/i18n/messages/sk.json)
- [src/i18n/messages/sl.json](src/i18n/messages/sl.json)
- [src/i18n/messages/sr.json](src/i18n/messages/sr.json)
- [src/i18n/messages/sv.json](src/i18n/messages/sv.json)
- [src/i18n/messages/sw.json](src/i18n/messages/sw.json)
- [src/i18n/messages/ta.json](src/i18n/messages/ta.json)
- [src/i18n/messages/te.json](src/i18n/messages/te.json)
- [src/i18n/messages/th.json](src/i18n/messages/th.json)
- [src/i18n/messages/tr.json](src/i18n/messages/tr.json)
- [src/i18n/messages/uk-UA.json](src/i18n/messages/uk-UA.json)
- [src/i18n/messages/ur.json](src/i18n/messages/ur.json)
- [src/i18n/messages/vi.json](src/i18n/messages/vi.json)
- [src/i18n/messages/zh-CN.json](src/i18n/messages/zh-CN.json)
- [src/i18n/messages/zh-TW.json](src/i18n/messages/zh-TW.json)
- [tests/unit/routing-strategy-docs-sync-15159.test.ts](tests/unit/routing-strategy-docs-sync-15159.test.ts)

</details>



This page details OmniRoute's internationalization (i18n) subsystem, covering the message catalogs across 67 supported locales, translation automation scripts, parity gates, documentation mirroring, and CLI localization.

## Purpose & Scope

The internationalization engine standardizes UI strings, error messages, and command-line interface prompts into a unified JSON-backed catalog system. English (`src/i18n/messages/en.json`) serves as the primary source of truth, while 66 additional locale files (`src/i18n/messages/*.json`) provide translated equivalents [src/i18n/messages/en.json:1-162](). Runtime systems dynamically load and interpolate these strings for both the Next.js frontend dashboard and the standalone CLI (`bin/omniroute`).

Sources:
- [src/i18n/messages/en.json:1-162]()
- [.i18n-state.json]()

## Message Catalogs & Hierarchical Structure

OmniRoute organizes its message catalogs hierarchically by feature domain. Top-level keys separate application sections such as `common`, `teamCosts`, `codexKeyServiceMode`, and `chatgptSignIn` [src/i18n/messages/en.json:1-162](). 

For instance, the `common` dictionary defines core UI actions and statuses shared across all interfaces:
```json
{
  "common": {
    "save": "Save",
    "cancel": "Cancel",
    "delete": "Delete",
    "loading": "Loading...",
    "error": "An error occurred",
    "success": "Success",
    "confirm": "Are you sure?",
    "refresh": "Refresh",
    "close": "Close"
  }
}
```
[src/i18n/messages/en.json:135-145]()

Localized counterparts, such as Portuguese (`src/i18n/messages/pt-BR.json`), maintain an identical structural contract:
```json
{
  "common": {
    "save": "Salvar",
    "cancel": "Cancelar",
    "delete": "Excluir",
    "loading": "Carregando...",
    "error": "Ocorreu um erro",
    "success": "Sucesso",
    "confirm": "Tem certeza?",
    "refresh": "Atualizar",
    "close": "Fechar"
  }
}
```
[src/i18n/messages/pt-BR.json:135-145]()

Interpolation variables (e.g., `{amount}`, `{team}`, `{source}`, `{destination}`, `{date}`) allow dynamic runtime data injection without breaking translation syntax.

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL_EN["English Prompt \"Save\" / \"Team costs\""]
      NL_PT["Portuguese Prompt \"Salvar\" / \"Custos da equipe\""]
      NL_VI["Vietnamese Prompt \"Lưu\" / \"Chi phí nhóm\""]
      NL_ZH["Chinese Prompt \"保存\" / \"团队费用\""]
    end

    subgraph "Code Entity Space"
      EN_JSON["src/i18n/messages/en.json"]
      PT_JSON["src/i18n/messages/pt-BR.json"]
      VI_JSON["src/i18n/messages/vi.json"]
      ZH_JSON["src/i18n/messages/zh-CN.json"]
      PARITY_STATE[".i18n-state.json"]
      RUNTIME_ENGINE["Runtime i18n Lookup & Interpolation"]
    end

    NL_EN --> EN_JSON
    NL_PT --> PT_JSON
    NL_VI --> VI_JSON
    NL_ZH --> ZH_JSON

    EN_JSON --> RUNTIME_ENGINE
    PT_JSON --> RUNTIME_ENGINE
    VI_JSON --> RUNTIME_ENGINE
    ZH_JSON --> RUNTIME_ENGINE
    PARITY_STATE --> RUNTIME_ENGINE
```
**Diagram: Natural Language to Code Entity Space Mapping for Message Catalogs**

Sources:
- [src/i18n/messages/en.json:1-162]()
- [src/i18n/messages/pt-BR.json:1-186]()
- [src/i18n/messages/vi.json:1-120]()
- [src/i18n/messages/zh-CN.json:1-134]()
- [.i18n-state.json]()

## Translation Scripts, Parity Gates & State Tracking

Maintaining 67 synchronized JSON catalogs requires strict validation scripts and parity gates integrated into the quality engineering pipeline. 

The state of all translations is tracked via `.i18n-state.json`, which indexes key completeness, missing properties, and translation age across locales. Parity gates execute during build validation to reject pull requests containing malformed JSON structures or missing keys relative to `src/i18n/messages/en.json` [src/i18n/messages/en.json:1-162]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      DEV_STRING["Developer Added String \"Current soft budget\""]
      MISSING_LOCALE["Unassigned Locale Entry in vi.json or de.json"]
    end

    subgraph "Code Entity Space"
      SRC_EN["src/i18n/messages/en.json"]
      STATE_JSON[".i18n-state.json"]
      PARITY_GATE["CI Parity Gate Validator"]
      BUILD_PIPELINE["Build & Packaging Pipeline"]
    end

    DEV_STRING --> SRC_EN
    SRC_EN --> PARITY_GATE
    STATE_JSON --> PARITY_GATE
    MISSING_LOCALE --> PARITY_GATE
    PARITY_GATE -- "Fails on Missing Key" --> BUILD_PIPELINE
    PARITY_GATE -- "Passes when Keys Match" --> BUILD_PIPELINE
```
**Diagram: Natural Language to Code Entity Space for Parity Gates**

Sources:
- [src/i18n/messages/en.json:1-162]()
- [.i18n-state.json]()

## Docs/i18n Mirrors

To support international users consulting system documentation, the repository mirrors structured Markdown and documentation assets under `docs/i18n/`. These mirrors align directly with core architecture guides, configuration manuals, and API endpoints, preserving terminology mapping between the core codebase and localized manuals.

Sources:
- [src/i18n/messages/en.json:1-162]()

## CLI Locales

The OmniRoute CLI (`bin/omniroute`) integrates the same message catalog infrastructure used by the web dashboard. Upon execution, the CLI checks environment variables and user configuration to resolve the target locale, loading the appropriate JSON map from `src/i18n/messages/` to localize prompts, logs, and error responses.

Sources:
- [src/i18n/messages/en.json:1-162]()

---

# Page: Clients, CLI & Integrations

# Clients, CLI & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/commands/backup.mjs](bin/cli/commands/backup.mjs)
- [bin/cli/commands/eval.mjs](bin/cli/commands/eval.mjs)
- [bin/cli/commands/fcc-claude.mjs](bin/cli/commands/fcc-claude.mjs)
- [bin/cli/commands/keys.mjs](bin/cli/commands/keys.mjs)
- [bin/cli/commands/logs.mjs](bin/cli/commands/logs.mjs)
- [bin/cli/commands/oauth.mjs](bin/cli/commands/oauth.mjs)
- [bin/cli/commands/providers.mjs](bin/cli/commands/providers.mjs)
- [bin/cli/commands/registry.mjs](bin/cli/commands/registry.mjs)
- [bin/cli/commands/test-provider.mjs](bin/cli/commands/test-provider.mjs)
- [bin/cli/commands/tunnel.mjs](bin/cli/commands/tunnel.mjs)
- [bin/cli/locales/en.json](bin/cli/locales/en.json)
- [bin/cli/locales/pt-BR.json](bin/cli/locales/pt-BR.json)
- [bin/cli/provider-node-key.mjs](bin/cli/provider-node-key.mjs)
- [bin/cli/tui/EvalWatch.jsx](bin/cli/tui/EvalWatch.jsx)
- [bin/cli/tui/OAuthFlow.jsx](bin/cli/tui/OAuthFlow.jsx)
- [bin/cli/tui/ProvidersTestAll.jsx](bin/cli/tui/ProvidersTestAll.jsx)
- [bin/cli/utils/claudeWindowEnv.mjs](bin/cli/utils/claudeWindowEnv.mjs)
- [changelog.d/fixes/19465-backup-restore-zero-files.md](changelog.d/fixes/19465-backup-restore-zero-files.md)
- [changelog.d/fixes/19465-claude-compact-window-per-model.md](changelog.d/fixes/19465-claude-compact-window-per-model.md)
- [changelog.d/fixes/19465-pid-identity-before-signal.md](changelog.d/fixes/19465-pid-identity-before-signal.md)
- [open-sse/mcp-server/__tests__/advancedTools.test.ts](open-sse/mcp-server/__tests__/advancedTools.test.ts)
- [open-sse/mcp-server/__tests__/essentialTools.test.ts](open-sse/mcp-server/__tests__/essentialTools.test.ts)
- [open-sse/mcp-server/__tests__/lazyApiKeyDb.test.ts](open-sse/mcp-server/__tests__/lazyApiKeyDb.test.ts)
- [open-sse/mcp-server/__tests__/radarCatalogTool.test.ts](open-sse/mcp-server/__tests__/radarCatalogTool.test.ts)
- [open-sse/mcp-server/analyticsShape.ts](open-sse/mcp-server/analyticsShape.ts)
- [open-sse/mcp-server/catalog.ts](open-sse/mcp-server/catalog.ts)
- [open-sse/mcp-server/httpAuthContext.ts](open-sse/mcp-server/httpAuthContext.ts)
- [open-sse/mcp-server/internalFetch.ts](open-sse/mcp-server/internalFetch.ts)
- [open-sse/mcp-server/mcpCallerIdentity.ts](open-sse/mcp-server/mcpCallerIdentity.ts)
- [open-sse/mcp-server/radarCatalog.ts](open-sse/mcp-server/radarCatalog.ts)
- [open-sse/mcp-server/schemas/index.ts](open-sse/mcp-server/schemas/index.ts)
- [open-sse/mcp-server/schemas/listModelsCatalog.ts](open-sse/mcp-server/schemas/listModelsCatalog.ts)
- [open-sse/mcp-server/schemas/tools.ts](open-sse/mcp-server/schemas/tools.ts)
- [open-sse/mcp-server/server.ts](open-sse/mcp-server/server.ts)
- [open-sse/mcp-server/tools/advancedTools.ts](open-sse/mcp-server/tools/advancedTools.ts)
- [open-sse/mcp-server/tools/pickFastestModel.ts](open-sse/mcp-server/tools/pickFastestModel.ts)
- [src/shared/constants/mcpScopes.ts](src/shared/constants/mcpScopes.ts)
- [tests/unit/cli-eval-commands.test.ts](tests/unit/cli-eval-commands.test.ts)
- [tests/unit/cli-expanded-commands.test.ts](tests/unit/cli-expanded-commands.test.ts)
- [tests/unit/cli-keys-api-key-fallback.test.ts](tests/unit/cli-keys-api-key-fallback.test.ts)
- [tests/unit/cli-oauth-commands.test.ts](tests/unit/cli-oauth-commands.test.ts)
- [tests/unit/cli-provider-node-key-13452.test.ts](tests/unit/cli-provider-node-key-13452.test.ts)
- [tests/unit/cli-provider-test-routes-10570.test.ts](tests/unit/cli-provider-test-routes-10570.test.ts)
- [tests/unit/cli-providers-metrics.test.ts](tests/unit/cli-providers-metrics.test.ts)
- [tests/unit/cli-tunnel-create-command.test.ts](tests/unit/cli-tunnel-create-command.test.ts)
- [tests/unit/cli/fcc-claude.test.ts](tests/unit/cli/fcc-claude.test.ts)
- [tests/unit/compression/ccr-mcp-principal-5649.test.ts](tests/unit/compression/ccr-mcp-principal-5649.test.ts)
- [tests/unit/mcp-advanced-tools-error-sanitization-15159.test.ts](tests/unit/mcp-advanced-tools-error-sanitization-15159.test.ts)
- [tests/unit/mcp-analytics-shape.test.ts](tests/unit/mcp-analytics-shape.test.ts)
- [tests/unit/mcp-internal-hop-caller-auth-15159.test.ts](tests/unit/mcp-internal-hop-caller-auth-15159.test.ts)
- [tests/unit/mcp-internal-hop-error-sanitization-15159.test.ts](tests/unit/mcp-internal-hop-error-sanitization-15159.test.ts)
- [tests/unit/mcp-internal-hop-single-source-15159.test.ts](tests/unit/mcp-internal-hop-single-source-15159.test.ts)
- [tests/unit/mcp-model-catalog.test.ts](tests/unit/mcp-model-catalog.test.ts)
- [tests/unit/mcp-tool-caller-owner.test.ts](tests/unit/mcp-tool-caller-owner.test.ts)
- [tests/unit/nvidia-cli-diagnostics-12849.test.ts](tests/unit/nvidia-cli-diagnostics-12849.test.ts)
- [tests/unit/oauth-device-flow-11164.test.ts](tests/unit/oauth-device-flow-11164.test.ts)
- [tests/unit/probe-12413-antigravity-oauth-redirect-hint.test.ts](tests/unit/probe-12413-antigravity-oauth-redirect-hint.test.ts)
- [tests/unit/provider-node-local-dispatch-13452.test.ts](tests/unit/provider-node-local-dispatch-13452.test.ts)
- [vitest.mcp.config.ts](vitest.mcp.config.ts)

</details>



## Purpose and scope

OmniRoute can be driven from its CLI, exposed to agent clients through MCP, and used through a desktop application and OpenCode plugins. This page summarizes how those entry points relate to the gateway; implementation details are covered by the child pages. The CLI command registry groups operational, provider, key, backup, tunnel, MCP, and agent-related commands [bin/cli/commands/registry.mjs:30-90](), while the MCP server registers tools that expose gateway capabilities to agent clients [open-sse/mcp-server/server.ts:4-7]().  
Sources: [bin/cli/commands/registry.mjs:30-90](), [open-sse/mcp-server/server.ts:4-7]()

## CLI

The `omniroute` CLI is a broad management and integration surface: its registry includes commands for serving and stopping the gateway, provider and key management, backups, tunnels, MCP, A2A, and client setup flows [bin/cli/commands/registry.mjs:30-90](). For example, the keys command supports adding, listing, removing, rotating, and managing policies for keys [bin/cli/commands/keys.mjs:29-49](), and tunnel commands expose list, create, stop, status, logs, info, and rotate operations [bin/cli/commands/tunnel.mjs:7-80](). CLI messages are localized; the supplied English and Brazilian Portuguese catalogs include setup, diagnostics, provider, and key labels [bin/cli/locales/en.json:1-30](), [bin/cli/locales/pt-BR.json:1-30]().

**Diagram: CLI user intent mapped to command registrations**

```mermaid
flowchart LR
    U["Start or manage gateway"] --> S["registerServe / registerStop"]
    U2["Manage credentials"] --> K["registerKeys / registerOAuth"]
    U3["Manage provider connections"] --> P["registerProviders / registerProvider"]
    U4["Expose or inspect a tunnel"] --> T["registerTunnel"]
    R["registerCommands(program)"] --> S
    R --> K
    R --> P
    R --> T
```

Sources: [bin/cli/commands/registry.mjs:4-5](), [bin/cli/commands/registry.mjs:30-41](), [bin/cli/commands/registry.mjs:92-99](), [bin/cli/commands/registry.mjs:122-130](), [bin/cli/commands/registry.mjs:146-149](), [bin/cli/commands/tunnel.mjs:7-80]()

For command groups, TUI components, setup generators, and CLI behavior, see [CLI (bin/omniroute)](#8.1).

## MCP Server & Agent Frameworks

The `open-sse/mcp-server` integrates with the Model Context Protocol using `McpServer` and `StdioServerTransport`; it imports tool schemas and handlers, as well as scope-enforcement and audit functionality [open-sse/mcp-server/server.ts:4-7](), [open-sse/mcp-server/server.ts:43-51](). Tool definitions use Zod schemas and specify scopes, audit levels, and source endpoints—for example, `omniroute_get_health` declares the `read:health` scope and health-related endpoints [open-sse/mcp-server/schemas/tools.ts:108-118](). The tool catalog also includes operational, inference, web, skills, plugin, memory, and compression tool modules [open-sse/mcp-server/server.ts:78-105]().

**Diagram: Agent intent mapped to MCP code entities**

```mermaid
flowchart LR
    A["Ask for gateway health"] --> T["omniroute_get_health"]
    B["Inspect configured routing combos"] --> C["omniroute_list_combos"]
    D["Simulate a routing decision"] --> E["omniroute_simulate_route"]
    T --> S["MCP_TOOLS and getHealthInput"]
    C --> S2["listCombosInput"]
    E --> S3["simulateRouteInput"]
    S --> M["McpServer in server.ts"]
    S2 --> M
    S3 --> M
    M --> G["scope enforcement and audit"]
```

Sources: [open-sse/mcp-server/schemas/tools.ts:38-39](), [open-sse/mcp-server/schemas/tools.ts:108-118](), [open-sse/mcp-server/schemas/tools.ts:120-164](), [open-sse/mcp-server/server.ts:4-7](), [open-sse/mcp-server/server.ts:43-51](), [open-sse/mcp-server/server.ts:53-69]()

**Diagram: MCP server modules mapped to agent-facing capabilities**

```mermaid
flowchart LR
    U["Agent client"] --> S["open-sse/mcp-server/server.ts"]
    S --> O["opsTools.ts handlers"]
    S --> I["inferenceTools.ts handlers"]
    S --> X["advancedTools.ts handlers"]
    S --> SK["skillTools and agentSkillTools"]
    O --> H["health and combo operations"]
    I --> R["route requests and model catalog"]
    X --> Q["simulate, explain, and recommend routes"]
    SK --> K["skill-related tools"]
```

Sources: [open-sse/mcp-server/server.ts:53-69](), [open-sse/mcp-server/server.ts:78-105](), [open-sse/mcp-server/tools/advancedTools.ts:1-17]()

For MCP transport, schemas, scopes, auditing, A2A/AgentBridge, and skills, see [MCP Server & Agent Frameworks](#8.2).

## Electron Desktop App & OpenCode Plugins

The desktop app and OpenCode plugins provide additional ways to work with OmniRoute alongside the CLI and agent-facing MCP tools. The provided CLI localization catalogs describe setup support for installing and configuring the bundled `@omniroute/opencode-plugin` [bin/cli/locales/en.json:17-30](), [bin/cli/locales/pt-BR.json:17-30](). The CLI registry also includes setup commands for OpenCode and other client tools [bin/cli/commands/registry.mjs:67-82](). For Electron lifecycle and packaging, and plugin package details, see [Electron Desktop App & OpenCode Plugins](#8.3).

Sources: [bin/cli/locales/en.json:17-30](), [bin/cli/locales/pt-BR.json:17-30](), [bin/cli/commands/registry.mjs:67-82]()

---

# Page: CLI (bin/omniroute)

# CLI (bin/omniroute)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/commands/autostart.mjs](bin/cli/commands/autostart.mjs)
- [bin/cli/commands/backup.mjs](bin/cli/commands/backup.mjs)
- [bin/cli/commands/eval.mjs](bin/cli/commands/eval.mjs)
- [bin/cli/commands/fcc-claude.mjs](bin/cli/commands/fcc-claude.mjs)
- [bin/cli/commands/keys.mjs](bin/cli/commands/keys.mjs)
- [bin/cli/commands/logs.mjs](bin/cli/commands/logs.mjs)
- [bin/cli/commands/oauth.mjs](bin/cli/commands/oauth.mjs)
- [bin/cli/commands/providers.mjs](bin/cli/commands/providers.mjs)
- [bin/cli/commands/registry.mjs](bin/cli/commands/registry.mjs)
- [bin/cli/commands/serve.mjs](bin/cli/commands/serve.mjs)
- [bin/cli/commands/setup-claude.mjs](bin/cli/commands/setup-claude.mjs)
- [bin/cli/commands/setup-opencode.mjs](bin/cli/commands/setup-opencode.mjs)
- [bin/cli/commands/stop.mjs](bin/cli/commands/stop.mjs)
- [bin/cli/commands/test-provider.mjs](bin/cli/commands/test-provider.mjs)
- [bin/cli/commands/tray.mjs](bin/cli/commands/tray.mjs)
- [bin/cli/commands/tunnel.mjs](bin/cli/commands/tunnel.mjs)
- [bin/cli/locales/en.json](bin/cli/locales/en.json)
- [bin/cli/locales/pt-BR.json](bin/cli/locales/pt-BR.json)
- [bin/cli/provider-node-key.mjs](bin/cli/provider-node-key.mjs)
- [bin/cli/tray/autostart.mjs](bin/cli/tray/autostart.mjs)
- [bin/cli/tray/preferences.mjs](bin/cli/tray/preferences.mjs)
- [bin/cli/tui/EvalWatch.jsx](bin/cli/tui/EvalWatch.jsx)
- [bin/cli/tui/OAuthFlow.jsx](bin/cli/tui/OAuthFlow.jsx)
- [bin/cli/tui/ProvidersTestAll.jsx](bin/cli/tui/ProvidersTestAll.jsx)
- [bin/cli/utils/claudeWindowEnv.mjs](bin/cli/utils/claudeWindowEnv.mjs)
- [bin/cli/utils/pid.mjs](bin/cli/utils/pid.mjs)
- [bin/cli/utils/serverHost.mjs](bin/cli/utils/serverHost.mjs)
- [changelog.d/features/16709-antigravity-mitm-claude-5-5-aliases.md](changelog.d/features/16709-antigravity-mitm-claude-5-5-aliases.md)
- [changelog.d/fixes/19001-hermes-yaml-refuses-overwrite.md](changelog.d/fixes/19001-hermes-yaml-refuses-overwrite.md)
- [changelog.d/fixes/19465-backup-restore-zero-files.md](changelog.d/fixes/19465-backup-restore-zero-files.md)
- [changelog.d/fixes/19465-claude-compact-window-per-model.md](changelog.d/fixes/19465-claude-compact-window-per-model.md)
- [changelog.d/fixes/19465-pid-identity-before-signal.md](changelog.d/fixes/19465-pid-identity-before-signal.md)
- [docs/reference/CLI-TOOLS.md](docs/reference/CLI-TOOLS.md)
- [src/app/api/cli-tools/apply/route.ts](src/app/api/cli-tools/apply/route.ts)
- [src/app/api/cli-tools/guide-settings/[toolId]/route.ts](src/app/api/cli-tools/guide-settings/[toolId]/route.ts)
- [src/lib/cli-helper/config-generator/hermes-agent.ts](src/lib/cli-helper/config-generator/hermes-agent.ts)
- [src/lib/cli-helper/config-generator/index.ts](src/lib/cli-helper/config-generator/index.ts)
- [src/lib/cli-helper/config-generator/opencode.ts](src/lib/cli-helper/config-generator/opencode.ts)
- [src/lib/cli-helper/tool-detector.ts](src/lib/cli-helper/tool-detector.ts)
- [src/lib/startup/nonLoopbackApiKeyGuard.ts](src/lib/startup/nonLoopbackApiKeyGuard.ts)
- [src/shared/constants/cliTools.ts](src/shared/constants/cliTools.ts)
- [src/shared/constants/pricing.ts](src/shared/constants/pricing.ts)
- [src/shared/schemas/cliCatalog.ts](src/shared/schemas/cliCatalog.ts)
- [src/shared/services/apiKeyResolver.ts](src/shared/services/apiKeyResolver.ts)
- [src/shared/services/cliRuntime.ts](src/shared/services/cliRuntime.ts)
- [src/shared/services/cliRuntimeKnownPath.ts](src/shared/services/cliRuntimeKnownPath.ts)
- [src/shared/services/loginShellPath.ts](src/shared/services/loginShellPath.ts)
- [src/shared/services/opencodeConfig.ts](src/shared/services/opencodeConfig.ts)
- [src/shared/utils/requireApiKeyValue.mjs](src/shared/utils/requireApiKeyValue.mjs)
- [tests/unit/antigravity-mitm-claude-5-5-aliases.test.ts](tests/unit/antigravity-mitm-claude-5-5-aliases.test.ts)
- [tests/unit/api-key-reveal-route.test.ts](tests/unit/api-key-reveal-route.test.ts)
- [tests/unit/catalog-updates-v3x.test.ts](tests/unit/catalog-updates-v3x.test.ts)
- [tests/unit/cli-catalog-counts.test.ts](tests/unit/cli-catalog-counts.test.ts)
- [tests/unit/cli-eval-commands.test.ts](tests/unit/cli-eval-commands.test.ts)
- [tests/unit/cli-expanded-commands.test.ts](tests/unit/cli-expanded-commands.test.ts)
- [tests/unit/cli-helper/config-generator.test.ts](tests/unit/cli-helper/config-generator.test.ts)
- [tests/unit/cli-helper/tool-detector-win32-7279.test.ts](tests/unit/cli-helper/tool-detector-win32-7279.test.ts)
- [tests/unit/cli-helper/tool-detector.test.ts](tests/unit/cli-helper/tool-detector.test.ts)
- [tests/unit/cli-keys-api-key-fallback.test.ts](tests/unit/cli-keys-api-key-fallback.test.ts)
- [tests/unit/cli-oauth-commands.test.ts](tests/unit/cli-oauth-commands.test.ts)
- [tests/unit/cli-provider-node-key-13452.test.ts](tests/unit/cli-provider-node-key-13452.test.ts)
- [tests/unit/cli-provider-test-routes-10570.test.ts](tests/unit/cli-provider-test-routes-10570.test.ts)
- [tests/unit/cli-providers-metrics.test.ts](tests/unit/cli-providers-metrics.test.ts)
- [tests/unit/cli-runtime-detection.test.ts](tests/unit/cli-runtime-detection.test.ts)
- [tests/unit/cli-runtime-extended.test.ts](tests/unit/cli-runtime-extended.test.ts)
- [tests/unit/cli-runtime-known-path-shortcircuit-7774.test.ts](tests/unit/cli-runtime-known-path-shortcircuit-7774.test.ts)
- [tests/unit/cli-serve-hostname.test.ts](tests/unit/cli-serve-hostname.test.ts)
- [tests/unit/cli-serve-port-in-use-preflight.test.mjs](tests/unit/cli-serve-port-in-use-preflight.test.mjs)
- [tests/unit/cli-serve-stop-command.test.ts](tests/unit/cli-serve-stop-command.test.ts)
- [tests/unit/cli-stop-port-option-15177.test.ts](tests/unit/cli-stop-port-option-15177.test.ts)
- [tests/unit/cli-stop-supervisor-respawn-9455.test.ts](tests/unit/cli-stop-supervisor-respawn-9455.test.ts)
- [tests/unit/cli-tools-apply-opencode-jsonc.test.ts](tests/unit/cli-tools-apply-opencode-jsonc.test.ts)
- [tests/unit/cli-tools-schema.test.ts](tests/unit/cli-tools-schema.test.ts)
- [tests/unit/cli-tunnel-create-command.test.ts](tests/unit/cli-tunnel-create-command.test.ts)
- [tests/unit/cli-waitForServer.test.mjs](tests/unit/cli-waitForServer.test.mjs)
- [tests/unit/cli/autostart-macos-launchctl.test.ts](tests/unit/cli/autostart-macos-launchctl.test.ts)
- [tests/unit/cli/autostart-windows-stale-cli-18601.test.ts](tests/unit/cli/autostart-windows-stale-cli-18601.test.ts)
- [tests/unit/cli/autostart-windows.test.ts](tests/unit/cli/autostart-windows.test.ts)
- [tests/unit/cli/fcc-claude.test.ts](tests/unit/cli/fcc-claude.test.ts)
- [tests/unit/cli/setup-claude.test.ts](tests/unit/cli/setup-claude.test.ts)
- [tests/unit/cli/tray-preferences-17330.test.ts](tests/unit/cli/tray-preferences-17330.test.ts)
- [tests/unit/cliRuntime-symlink-escape-7753.test.ts](tests/unit/cliRuntime-symlink-escape-7753.test.ts)
- [tests/unit/guide-settings-route.test.ts](tests/unit/guide-settings-route.test.ts)
- [tests/unit/hermes-agent-yaml-parse-error-refuses-overwrite.test.ts](tests/unit/hermes-agent-yaml-parse-error-refuses-overwrite.test.ts)
- [tests/unit/login-shell-path-3321.test.ts](tests/unit/login-shell-path-3321.test.ts)
- [tests/unit/nvidia-cli-diagnostics-12849.test.ts](tests/unit/nvidia-cli-diagnostics-12849.test.ts)
- [tests/unit/oauth-device-flow-11164.test.ts](tests/unit/oauth-device-flow-11164.test.ts)
- [tests/unit/opencode-limit-output-10940.test.ts](tests/unit/opencode-limit-output-10940.test.ts)
- [tests/unit/opencode-merge-provider-guard.test.ts](tests/unit/opencode-merge-provider-guard.test.ts)
- [tests/unit/opencode-v2-config-11070.test.ts](tests/unit/opencode-v2-config-11070.test.ts)
- [tests/unit/probe-12413-antigravity-oauth-redirect-hint.test.ts](tests/unit/probe-12413-antigravity-oauth-redirect-hint.test.ts)
- [tests/unit/provider-node-local-dispatch-13452.test.ts](tests/unit/provider-node-local-dispatch-13452.test.ts)
- [tests/unit/repro-12783-setup-opencode-apikey.test.ts](tests/unit/repro-12783-setup-opencode-apikey.test.ts)
- [tests/unit/require-api-key-parse-consistency.test.ts](tests/unit/require-api-key-parse-consistency.test.ts)
- [tests/unit/t40-opencode-cli-tools-integration.test.ts](tests/unit/t40-opencode-cli-tools-integration.test.ts)
- [tests/unit/waitForServer-tcp-fallback-6800.test.mjs](tests/unit/waitForServer-tcp-fallback-6800.test.mjs)

</details>



## Purpose and scope

The OmniRoute CLI provides commands for starting and stopping the server, managing providers and keys, handling OAuth, backups and tunnels, and configuring external CLI tools. This page describes the command registry and the implementation details visible in the supplied source excerpts. [bin/cli/commands/registry.mjs:1-90]()

Sources: [bin/cli/commands/registry.mjs:1-90]()

## Command Registry

The CLI registers commands through `registerCommands(program)` in `bin/cli/commands/registry.mjs`. The registry imports individual `register*` functions and calls them with the Commander program instance; it includes commands such as `registerServe`, `registerStop`, `registerOAuth`, `registerKeys`, `registerBackup`, and `registerTunnel`. [bin/cli/commands/registry.mjs:1-90]()[bin/cli/commands/registry.mjs:92-172]()

**Diagram: Command names mapped to registry functions**

```mermaid
graph TD
    CLI["bin/cli/omniroute.mjs"] --> Registry["registerCommands(program)"]
    Registry --> Serve["registerServe"]
    Registry --> Stop["registerStop"]
    Registry --> OAuth["registerOAuth"]
    Registry --> Keys["registerKeys"]
    Registry --> Providers["registerProviders"]
    Registry --> Backup["registerBackup"]
    Registry --> Tunnel["registerTunnel"]
    Registry --> Tray["registerTray"]
    Registry --> Autostart["registerAutostart"]
```

Sources: [bin/cli/commands/registry.mjs:30-61]()[bin/cli/commands/registry.mjs:92-154]()

The registry is the integration point for command modules: each module owns command definitions and actions, while `registerCommands` makes those commands available on the shared program. The registry also includes setup commands for individual CLI tools and registers API commands through `registerApiCommands`. [bin/cli/commands/registry.mjs:63-90]()[bin/cli/commands/registry.mjs:155-184]()

Sources: [bin/cli/commands/registry.mjs:63-90]()[bin/cli/commands/registry.mjs:155-184]()

## Server Management: `serve`, `stop`, `restart`

The registry exposes `serve`, `stop`, and `restart` through `registerServe`, `registerStop`, and `registerRestart`. [bin/cli/commands/registry.mjs:30-33]()

Sources: [bin/cli/commands/registry.mjs:30-33]()

### `serve`

`registerServe(program)` defines `serve` as the default command and adds options for port, browser opening, daemon mode, logging, recovery, restart limits, headless mode, tray behavior, readiness timeout, and TLS certificate and key paths. Its action calls `runServe(opts)`. [bin/cli/commands/serve.mjs:84-118]()

Sources: [bin/cli/commands/serve.mjs:84-118]()

`resolveServeHeadless` determines headless mode from `--headless` or a truthy `OMNIROUTE_HEADLESS` value. `applyHeadlessServeEnv` returns a copy of the child environment with `OMNIROUTE_HEADLESS=1` when headless mode is requested. [bin/cli/commands/serve.mjs:56-77]()

Sources: [bin/cli/commands/serve.mjs:56-77]()

Tray selection is resolved by `resolveServeTrayOptions`. Daemon, headless, logging, or disabled-recovery modes are treated as incompatible with tray mode; otherwise the function uses an explicit tray option or the saved tray preference. The module imports `ServerSupervisor`, PID/readiness helpers, tray helpers, and autostart refresh logic for the server lifecycle. [bin/cli/commands/serve.mjs:7-36]()[bin/cli/commands/serve.mjs:144-159]()

Sources: [bin/cli/commands/serve.mjs:7-36]()[bin/cli/commands/serve.mjs:144-159]()

**Diagram: `serve` option resolution and startup dependencies**

```mermaid
graph TD
    Command["registerServe(program)"] --> Action["runServe(opts)"]
    Action --> Headless["resolveServeHeadless"]
    Action --> TrayOptions["resolveServeTrayOptions"]
    TrayOptions --> Preference["resolveTrayPreference"]
    Action --> Supervisor["ServerSupervisor"]
    Action --> Readiness["waitForServer"]
    Action --> PidFiles["writePidFile"]
    Action --> Tray["startDetachedTray"]
```

Sources: [bin/cli/commands/serve.mjs:7-36]()[bin/cli/commands/serve.mjs:84-118]()[bin/cli/commands/serve.mjs:144-159]()

### `stop`

The PID utility stores service PID files under the resolved data directory. `writePidFile(service, pid)` creates the service directory and writes the PID; `readPidFile(service)` reads the PID and, for a running process, checks its identity before returning it. A live process that cannot be verified as OmniRoute is not returned for signaling. [bin/cli/utils/pid.mjs:10-23]()[bin/cli/utils/pid.mjs:36-44]()[bin/cli/utils/pid.mjs:96-105]()

Sources: [bin/cli/utils/pid.mjs:10-23]()[bin/cli/utils/pid.mjs:36-44]()[bin/cli/utils/pid.mjs:96-105]()

`killAllSubprocesses()` iterates the tracked server, supervisor, MITM, and tunnel services, checks each PID through `readPidFile`, sends `SIGTERM` only when the PID is accepted, and cleans up its PID file. [bin/cli/utils/pid.mjs:6-8]()[bin/cli/utils/pid.mjs:107-124]()

Sources: [bin/cli/utils/pid.mjs:6-8]()[bin/cli/utils/pid.mjs:107-124]()

**Diagram: PID verification and safe termination**

```mermaid
graph TD
    Stop["omniroute stop"] --> Read["readPidFile(service)"]
    Read --> Running["isPidRunning(pid)"]
    Running --> Identity["classifyPidIdentity(pid)"]
    Identity -->|ours| Signal["process.kill(pid, SIGTERM)"]
    Identity -->|foreign or unknown| Skip["Do not signal"]
    Signal --> Cleanup["cleanupPidFile(service)"]
    Skip --> Cleanup
```

Sources: [bin/cli/utils/pid.mjs:43-45]()[bin/cli/utils/pid.mjs:96-124]()

### `restart`

`restart` is registered alongside `serve` and `stop`; the supplied excerpt does not include its implementation, so its precise action sequence is not documented here. [bin/cli/commands/registry.mjs:30-33]()

Sources: [bin/cli/commands/registry.mjs:30-33]()

## Tray Icon and Autostart

### `tray`

The command registry includes `registerTray`. The `serve` module imports `startDetachedTray` and `validateTrayOptions`, and resolves whether tray mode is enabled through `resolveServeTrayOptions`. [bin/cli/commands/registry.mjs:60-61]()[bin/cli/commands/serve.mjs:34-36]()[bin/cli/commands/serve.mjs:144-159]()

Sources: [bin/cli/commands/registry.mjs:60-61]()[bin/cli/commands/serve.mjs:34-36]()[bin/cli/commands/serve.mjs:144-159]()

### `autostart`

The command registry includes `registerAutostart`. The `serve` module also imports `refreshWinAutostartCliPath` and defines `refreshAutostartEntry`, which is intended to keep a Windows Startup entry pointed at the current installation. [bin/cli/commands/registry.mjs:60-62]()[bin/cli/commands/serve.mjs:34-36]()[bin/cli/commands/serve.mjs:167-174]()

Sources: [bin/cli/commands/registry.mjs:60-62]()[bin/cli/commands/serve.mjs:34-36]()[bin/cli/commands/serve.mjs:167-174]()

## OAuth, Keys, Provider, Backup, and Tunnel Commands

### `oauth`

The OAuth command defines a provider list with flow types: browser for Gemini, Antigravity, and Claude Code; import for Cursor and Zed; social for Kiro; callback for Codex; and device for GitHub Copilot. [bin/cli/commands/oauth.mjs:6-21]()

Sources: [bin/cli/commands/oauth.mjs:6-21]()

The CLI-facing provider ID can differ from the server’s OAuth backend key. `resolveBackendKey(id)` applies `BACKEND_OAUTH_KEY` mappings for `claude-code` to `claude` and `copilot` to `github`. [bin/cli/commands/oauth.mjs:23-43]()

Sources: [bin/cli/commands/oauth.mjs:23-43]()

For browser authorization, `runBrowserFlow` constructs an `/api/oauth/{backendKey}/authorize` request, calls `apiFetch`, reads the returned authorization URL and flow state, optionally opens the browser, and asks the user to paste the callback URL or authentication code. [bin/cli/commands/oauth.mjs:122-162]()

Sources: [bin/cli/commands/oauth.mjs:122-162]()

**Diagram: Browser OAuth flow from CLI to server endpoint**

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "runBrowserFlow"
    participant API as "apiFetch"
    CLI->>CLI: "resolveBackendKey(def.id)"
    CLI->>API: "GET /api/oauth/{backendKey}/authorize"
    API-->>CLI: "authUrl, codeVerifier, state, redirectUri"
    CLI->>User: "Print URL and request callback/code"
    User-->>CLI: "Paste callback URL or authentication code"
```

Sources: [bin/cli/commands/oauth.mjs:41-43]()[bin/cli/commands/oauth.mjs:122-162]()

### `keys`

The English locale describes key operations including add, list, remove, regenerate, revoke, reveal, usage, rotation, policy management, and expiration listing. It also provides messages for confirmation prompts and warns that `reveal` displays the full unmasked key. [bin/cli/locales/en.json:88-137]()

Sources: [bin/cli/locales/en.json:88-137]()

### `providers`

Provider locale strings cover provider listing and testing, metrics, connection-key rotation, and connection status. The status messages specify that the server must be running for `providers status`. [bin/cli/locales/en.json:43-86]()

Sources: [bin/cli/locales/en.json:43-86]()

### `backup`

The registry registers both `registerBackup` and `registerRestore`. Tests confirm that the backup command module exports `runBackupCommand` and the automatic-backup enable, disable, and status command functions. [bin/cli/commands/registry.mjs:47-50]()[tests/unit/cli-expanded-commands.test.ts:63-70]()

Sources: [bin/cli/commands/registry.mjs:47-50]()[tests/unit/cli-expanded-commands.test.ts:63-70]()

### `tunnel`

The registry registers `registerTunnel`. Tests verify that the tunnel module exports `registerTunnel` and command functions for status, logs, info, and credential rotation. [bin/cli/commands/registry.mjs:53-56]()[tests/unit/cli-expanded-commands.test.ts:54-61]()

Sources: [bin/cli/commands/registry.mjs:53-56]()[tests/unit/cli-expanded-commands.test.ts:54-61]()

## TUI Components

The supplied source excerpts do not show the TUI component implementation or its call sites, so this page does not describe specific TUI components. The registry does establish that the CLI includes command modules for interactive and operational tasks, but it does not identify a TUI component API. [bin/cli/commands/registry.mjs:1-90]()

Sources: [bin/cli/commands/registry.mjs:1-90]()

## CLI Locales

CLI messages are stored in locale JSON files. The supplied English and Brazilian Portuguese catalogs include common messages and translations for setup, diagnostics, provider operations, and key management. [bin/cli/locales/en.json:1-143]()[bin/cli/locales/pt-BR.json:1-134]()

Sources: [bin/cli/locales/en.json:1-143]()[bin/cli/locales/pt-BR.json:1-134]()

The `serve` command uses the `t` translation function for its command description and option descriptions. [bin/cli/commands/serve.mjs:6-6]()[bin/cli/commands/serve.mjs:84-110]()

Sources: [bin/cli/commands/serve.mjs:6-6]()[bin/cli/commands/serve.mjs:84-110]()

## CLI Tool Config Generators

`CLI_TOOLS` in `src/shared/constants/cliTools.ts` is a catalog of supported external CLI tools and their configuration metadata. Entries include tool identifiers, display names, configuration types, categories, endpoint support, and tool-specific settings. For example, the Claude Code entry defines `ANTHROPIC_BASE_URL` and model environment variables, while Codex is represented as a custom-config tool. [src/shared/constants/cliTools.ts:10-40]()[src/shared/constants/cliTools.ts:74-87]()

Sources: [src/shared/constants/cliTools.ts:10-40]()[src/shared/constants/cliTools.ts:74-87]()

The OpenCode generator fetches OmniRoute’s live `/v1/models` catalog using `fetchOmniRouteCatalog`. It normalizes the base URL to include `/v1`, validates the catalog URL with `assertSafeCatalogUrl`, applies a timeout using `AbortController`, and parses model IDs, provider IDs, and available context-length fields from the response. [src/lib/cli-helper/config-generator/opencode.ts:22-34]()[src/lib/cli-helper/config-generator/opencode.ts:104-164]()

Sources: [src/lib/cli-helper/config-generator/opencode.ts:22-34]()[src/lib/cli-helper/config-generator/opencode.ts:104-164]()

`assertSafeCatalogUrl` rejects unsupported or credential-bearing URLs through `parseOutboundUrl` and blocks cloud-metadata hostnames. It returns the parsed URL that the catalog fetch uses. [src/lib/cli-helper/config-generator/opencode.ts:13-34]()

Sources: [src/lib/cli-helper/config-generator/opencode.ts:13-34]()

**Diagram: CLI tool catalog and OpenCode config-generation data flow**

```mermaid
graph TD
    Catalog["CLI_TOOLS"] --> Tool["Tool entry"]
    Tool --> Setup["setup-opencode"]
    Setup --> Generator["fetchOmniRouteCatalog"]
    Generator --> Guard["assertSafeCatalogUrl"]
    Guard --> Models["GET /v1/models"]
    Models --> Parse["CatalogFetchResult"]
    Parse --> Config["OpenCode configuration"]
```

Sources: [src/shared/constants/cliTools.ts:10-40]()[bin/cli/commands/registry.mjs:67-82]()[src/lib/cli-helper/config-generator/opencode.ts:22-34]()[src/lib/cli-helper/config-generator/opencode.ts:93-164]()

---

# Page: MCP Server & Agent Frameworks

# MCP Server & Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/maintenance/18866-ccr-dedup-operator-guide.md](changelog.d/maintenance/18866-ccr-dedup-operator-guide.md)
- [docs/architecture/AUTHZ_GUIDE.md](docs/architecture/AUTHZ_GUIDE.md)
- [docs/architecture/admission-lanes.md](docs/architecture/admission-lanes.md)
- [docs/compression/COMPRESSION_ENGINES.md](docs/compression/COMPRESSION_ENGINES.md)
- [docs/compression/COMPRESSION_LANGUAGE_PACKS.md](docs/compression/COMPRESSION_LANGUAGE_PACKS.md)
- [docs/compression/COMPRESSION_RULES_FORMAT.md](docs/compression/COMPRESSION_RULES_FORMAT.md)
- [docs/frameworks/EVALS.md](docs/frameworks/EVALS.md)
- [docs/frameworks/MCP-SERVER.md](docs/frameworks/MCP-SERVER.md)
- [docs/guides/SETUP_GUIDE.md](docs/guides/SETUP_GUIDE.md)
- [docs/guides/TROUBLESHOOTING.md](docs/guides/TROUBLESHOOTING.md)
- [docs/guides/UNINSTALL.md](docs/guides/UNINSTALL.md)
- [docs/guides/USER_GUIDE.md](docs/guides/USER_GUIDE.md)
- [open-sse/mcp-server/README.md](open-sse/mcp-server/README.md)
- [open-sse/mcp-server/__tests__/advancedTools.test.ts](open-sse/mcp-server/__tests__/advancedTools.test.ts)
- [open-sse/mcp-server/__tests__/essentialTools.test.ts](open-sse/mcp-server/__tests__/essentialTools.test.ts)
- [open-sse/mcp-server/__tests__/lazyApiKeyDb.test.ts](open-sse/mcp-server/__tests__/lazyApiKeyDb.test.ts)
- [open-sse/mcp-server/__tests__/radarCatalogTool.test.ts](open-sse/mcp-server/__tests__/radarCatalogTool.test.ts)
- [open-sse/mcp-server/analyticsShape.ts](open-sse/mcp-server/analyticsShape.ts)
- [open-sse/mcp-server/catalog.ts](open-sse/mcp-server/catalog.ts)
- [open-sse/mcp-server/httpAuthContext.ts](open-sse/mcp-server/httpAuthContext.ts)
- [open-sse/mcp-server/internalFetch.ts](open-sse/mcp-server/internalFetch.ts)
- [open-sse/mcp-server/mcpCallerIdentity.ts](open-sse/mcp-server/mcpCallerIdentity.ts)
- [open-sse/mcp-server/radarCatalog.ts](open-sse/mcp-server/radarCatalog.ts)
- [open-sse/mcp-server/schemas/index.ts](open-sse/mcp-server/schemas/index.ts)
- [open-sse/mcp-server/schemas/listModelsCatalog.ts](open-sse/mcp-server/schemas/listModelsCatalog.ts)
- [open-sse/mcp-server/schemas/tools.ts](open-sse/mcp-server/schemas/tools.ts)
- [open-sse/mcp-server/server.ts](open-sse/mcp-server/server.ts)
- [open-sse/mcp-server/tools/advancedTools.ts](open-sse/mcp-server/tools/advancedTools.ts)
- [open-sse/mcp-server/tools/pickFastestModel.ts](open-sse/mcp-server/tools/pickFastestModel.ts)
- [src/app/api/auth/oidc/callback/route.ts](src/app/api/auth/oidc/callback/route.ts)
- [src/app/api/auth/oidc/login/route.ts](src/app/api/auth/oidc/login/route.ts)
- [src/lib/a2a/README.md](src/lib/a2a/README.md)
- [src/lib/oauth/utils/pkce.ts](src/lib/oauth/utils/pkce.ts)
- [src/shared/constants/mcpScopes.ts](src/shared/constants/mcpScopes.ts)
- [src/shared/constants/securityImpactingSettings.ts](src/shared/constants/securityImpactingSettings.ts)
- [src/shared/middleware/chatAdmissionIdentity.ts](src/shared/middleware/chatAdmissionIdentity.ts)
- [src/shared/middleware/chatBodyAdmission.ts](src/shared/middleware/chatBodyAdmission.ts)
- [src/shared/utils/timingSafeCompare.ts](src/shared/utils/timingSafeCompare.ts)
- [tests/unit/chat-admission-selfloop-random-bearer-13679.test.ts](tests/unit/chat-admission-selfloop-random-bearer-13679.test.ts)
- [tests/unit/chat-body-admission-queue.test.ts](tests/unit/chat-body-admission-queue.test.ts)
- [tests/unit/chat-body-admission.test.ts](tests/unit/chat-body-admission.test.ts)
- [tests/unit/compression/ccr-mcp-principal-5649.test.ts](tests/unit/compression/ccr-mcp-principal-5649.test.ts)
- [tests/unit/mcp-advanced-tools-error-sanitization-15159.test.ts](tests/unit/mcp-advanced-tools-error-sanitization-15159.test.ts)
- [tests/unit/mcp-analytics-shape.test.ts](tests/unit/mcp-analytics-shape.test.ts)
- [tests/unit/mcp-internal-hop-caller-auth-15159.test.ts](tests/unit/mcp-internal-hop-caller-auth-15159.test.ts)
- [tests/unit/mcp-internal-hop-error-sanitization-15159.test.ts](tests/unit/mcp-internal-hop-error-sanitization-15159.test.ts)
- [tests/unit/mcp-internal-hop-single-source-15159.test.ts](tests/unit/mcp-internal-hop-single-source-15159.test.ts)
- [tests/unit/mcp-model-catalog.test.ts](tests/unit/mcp-model-catalog.test.ts)
- [tests/unit/mcp-tool-caller-owner.test.ts](tests/unit/mcp-tool-caller-owner.test.ts)
- [tests/unit/oidc-callback.test.ts](tests/unit/oidc-callback.test.ts)
- [tests/unit/oidc-login-state.test.ts](tests/unit/oidc-login-state.test.ts)
- [tests/unit/oidc-settings-allowlist-guard.test.ts](tests/unit/oidc-settings-allowlist-guard.test.ts)
- [tests/unit/oidc-settings-reauth.test.ts](tests/unit/oidc-settings-reauth.test.ts)
- [tests/unit/per-connection-admission-9654.test.ts](tests/unit/per-connection-admission-9654.test.ts)
- [tests/unit/settings-import-json-session-state.test.ts](tests/unit/settings-import-json-session-state.test.ts)
- [tests/unit/timing-safe-compare.test.ts](tests/unit/timing-safe-compare.test.ts)
- [vitest.mcp.config.ts](vitest.mcp.config.ts)

</details>



## Purpose and scope

This page describes OmniRoute’s MCP server and the agent-facing integrations visible in the supplied code: MCP tool registration, Zod contracts, transports, audit and scope-enforcement components, and the skill-related modules connected to the server. The available source excerpts do not show the HTTP transport implementation, audit implementation, A2A route handlers, or skill-definition files; those details are identified as areas whose behavior cannot be established from the excerpts. [open-sse/mcp-server/server.ts:4-7]()

Sources: [open-sse/mcp-server/server.ts:4-7]()

## Model Context Protocol (MCP) Server

The MCP server is assembled from tool definitions, handlers, and supporting modules in `open-sse/mcp-server`. Its entry file imports the MCP SDK’s `McpServer` and `StdioServerTransport`, tool schemas and handler modules, audit functions, scope-enforcement functions, and skill-related modules. [open-sse/mcp-server/server.ts:4-7]()[open-sse/mcp-server/server.ts:39-51]()[open-sse/mcp-server/server.ts:53-106]()

The project’s MCP documentation describes three transports: `stdio`, `sse`, and `streamable-http`. It identifies `/api/mcp/sse` and `/api/mcp/stream` as the HTTP transport paths, and says the HTTP transports are served in-process by the dashboard server. The implementation of those transport routes is not included in the supplied source excerpts. [docs/frameworks/MCP-SERVER.md:21-56]()

### Core architecture

`server.ts` imports the MCP SDK server and stdio transport alongside registration and handler dependencies. The visible imports show separate handler modules for operations, inference, web tools, advanced tools, and other tool families; this establishes the module boundaries, but not the omitted registration or dispatch code. [open-sse/mcp-server/server.ts:4-7]()[open-sse/mcp-server/server.ts:53-106]()

| Component | Role established by the supplied source |
|---|---|
| `McpServer` | MCP SDK server type imported by `server.ts`. [open-sse/mcp-server/server.ts:4-5]() |
| `StdioServerTransport` | MCP SDK stdio transport imported by `server.ts`. [open-sse/mcp-server/server.ts:4-5]() |
| `MCP_TOOLS` | Tool definitions imported from `schemas/tools.ts` and included in the inputs to `countUniqueMcpTools`. [open-sse/mcp-server/server.ts:8-39]()[open-sse/mcp-server/server.ts:130-143]() |
| Tool handler modules | Handler functions are imported from `opsTools.ts`, `inferenceTools.ts`, `webTools.ts`, and `advancedTools.ts`. [open-sse/mcp-server/server.ts:53-91]() |
| Scope enforcement | `evaluateToolScopes`, `resolveCallerScopeContext`, `shouldForceScopeEnforcement`, and `buildScopeDenialMessage` are imported for scope-related handling. [open-sse/mcp-server/server.ts:43-51]() |
| Audit | `logToolCall` and `closeAuditDb` are imported from `audit.ts`. [open-sse/mcp-server/server.ts:40-44]() |
| Skill integration | The server imports skill tool groups and the shared `skillRegistry` and `skillExecutor`. [open-sse/mcp-server/server.ts:93-99]() |

**Diagram: MCP concepts mapped to code entities**

Sources: [open-sse/mcp-server/server.ts:4-7]()[open-sse/mcp-server/server.ts:39-51]()[open-sse/mcp-server/server.ts:53-106]()

```mermaid
flowchart LR
    Agent["MCP client or agent"] --> Transport["StdioServerTransport"]
    Transport --> Server["McpServer in server.ts"]
    Server --> Definitions["MCP_TOOLS from schemas/tools.ts"]
    Server --> Handlers["opsTools.ts, inferenceTools.ts, webTools.ts"]
    Server --> Advanced["advancedTools.ts"]
    Server --> Scope["evaluateToolScopes and resolveCallerScopeContext"]
    Server --> Audit["logToolCall and closeAuditDb"]
    Server --> Skills["skillTools, agentSkillTools, githubSkillTools"]
    Skills --> Registry["skillRegistry"]
    Skills --> Executor["skillExecutor"]
```

### MCP tool definitions and schemas

The tool schema module documents itself as defining input and output Zod schemas, descriptions, scopes, and audit levels for canonical MCP tools. It imports `z` from `zod` and uses `McpToolDefinition` as the shared tool type. [open-sse/mcp-server/schemas/tools.ts:1-28]()

For example, `getHealthInput` is an empty Zod object, while `getHealthOutput` describes health fields such as uptime, version, memory usage, circuit-breaker state, and rate-limit data. The `getHealthTool` definition names the tool `omniroute_get_health`, assigns the `read:health` scope and `basic` audit level, and lists source endpoints. [open-sse/mcp-server/schemas/tools.ts:38-118]()

The schemas file also defines `omniroute_list_combos` and `omniroute_get_combo_metrics`, with input/output shapes for combo configuration and metrics. These definitions associate scopes and source endpoint metadata with each tool. [open-sse/mcp-server/schemas/tools.ts:120-200]()

| Schema metadata | Example from `omniroute_get_health` |
|---|---|
| Tool name | `omniroute_get_health`. [open-sse/mcp-server/schemas/tools.ts:108-110]() |
| Input and output contracts | `getHealthInput` and `getHealthOutput`. [open-sse/mcp-server/schemas/tools.ts:38-106]() |
| Required scope | `read:health`. [open-sse/mcp-server/schemas/tools.ts:108-118]() |
| Audit level | `basic`. [open-sse/mcp-server/schemas/tools.ts:108-118]() |
| Source endpoint metadata | `/api/monitoring/health`, `/api/resilience`, and `/api/rate-limits`. [open-sse/mcp-server/schemas/tools.ts:108-118]() |

`server.ts` imports `MCP_TOOLS` and numerous schema inputs, and computes `TOTAL_MCP_TOOL_COUNT` by passing tool collections—including `MCP_TOOLS`, memory, skill, plugin, pool, compression, and context-source tools—to `countUniqueMcpTools`. [open-sse/mcp-server/server.ts:8-39]()[open-sse/mcp-server/server.ts:130-143]()

The MCP framework documentation reports 110 unique tools and describes the canonical and auxiliary groups contributing to that count. This is documentation-level inventory; the supplied `server.ts` excerpt shows the counting call but not its result or the complete tool-registration code. [docs/frameworks/MCP-SERVER.md:7-11]()[open-sse/mcp-server/server.ts:130-143]()

**Diagram: Tool contract and handler mapping**

Sources: [open-sse/mcp-server/schemas/tools.ts:23-35]()[open-sse/mcp-server/schemas/tools.ts:38-118]()[open-sse/mcp-server/server.ts:8-39]()[open-sse/mcp-server/server.ts:53-91]()

```mermaid
flowchart TD
    Schema["getHealthInput and getHealthOutput"]
    Definition["getHealthTool: omniroute_get_health"]
    Metadata["scopes: read:health; auditLevel: basic"]
    Registry["MCP_TOOLS"]
    Server["server.ts"]
    Handler["handleGetHealth from opsTools.ts"]
    Schema --> Definition
    Metadata --> Definition
    Definition --> Registry
    Registry --> Server
    Server --> Handler
```

### HTTP transport

The MCP framework documentation lists the transport paths and their intended use. `stdio` is associated with IDE integrations; `sse` is exposed at `/api/mcp/sse`; and `streamable-http` is exposed at `/api/mcp/stream`, including `POST`, `GET`, and `DELETE` operations. The document says HTTP transport selection is controlled by the `mcpTransport` setting and that switching transports closes sessions on the other transport. [docs/frameworks/MCP-SERVER.md:46-56]()

The supplied source excerpts do not include `httpTransport.ts` or the route handlers, so session lifecycle internals, transport class names, and request-to-server call flow cannot be verified here. The documented remote-access policy places `/api/mcp/*` in the `LOCAL_ONLY` route tier by default and describes a `manage`-scope Bearer-key bypass for non-loopback access. [docs/frameworks/MCP-SERVER.md:58-76]()

The same documentation describes Origin validation for MCP requests, including allowed loopback origins and configured public origins, as well as rejection of other origins. These are documented behaviors; the validation implementation is not among the supplied excerpts. [docs/frameworks/MCP-SERVER.md:78-86]()

**Diagram: Documented transport paths and implementation entry points**

Sources: [docs/frameworks/MCP-SERVER.md:46-56]()[open-sse/mcp-server/server.ts:4-7]()

```mermaid
flowchart LR
    Client["MCP client"]
    Stdio["stdio"]
    SSE["sse: /api/mcp/sse"]
    Stream["streamable-http: /api/mcp/stream"]
    Factory["createMcpServer factory (documented)"]
    Entry["McpServer in server.ts"]
    Client --> Stdio
    Client --> SSE
    Client --> Stream
    Stdio --> Entry
    SSE --> Factory
    Stream --> Factory
    Factory --> Entry
```

### Audit logging

`server.ts` imports `logToolCall` and `closeAuditDb` from `audit.ts`, establishing the audit module’s integration point in the MCP server. [open-sse/mcp-server/server.ts:40-44]()

The provided excerpts do not include `audit.ts` implementation or its schema. Consequently, storage format, redaction or hashing behavior, output summarization, database adapters, and exact audit call timing cannot be confirmed from the available code. The MCP framework documentation lists an audit management route among management routes, but does not provide its implementation in the shown lines. [docs/frameworks/MCP-SERVER.md:78-80]()

Sources: [open-sse/mcp-server/server.ts:40-44]()[docs/frameworks/MCP-SERVER.md:78-80]()

### Scope enforcement

`server.ts` imports the scope-evaluation and caller-context helpers `evaluateToolScopes`, `resolveCallerScopeContext`, `shouldForceScopeEnforcement`, and `buildScopeDenialMessage`. It also imports `resolveMcpToolOwnerId` and the `McpToolExtraLike` type, indicating that caller identity and tool metadata are part of the server’s scope-related dependencies. The call sites and enforcement flow are not included in the excerpt. [open-sse/mcp-server/server.ts:43-51]()

The server reads `OMNIROUTE_MCP_SCOPES` into `MCP_ALLOWED_SCOPES` by splitting the environment value on commas, trimming entries, and dropping empty values. It also imports `isMcpScopeEnforcementEnabled`, but the supplied lines do not show how either setting participates in authorization decisions. [open-sse/mcp-server/server.ts:117-129]()

Tool definitions carry scope metadata: for example, `omniroute_get_health` requires `read:health`, while combo listing and metrics require `read:combos`. The framework documentation describes broader scope categories, but the supplied source only shows these specific tool definitions. [open-sse/mcp-server/schemas/tools.ts:108-118]()[open-sse/mcp-server/schemas/tools.ts:154-200]()

Sources: [open-sse/mcp-server/server.ts:43-51]()[open-sse/mcp-server/server.ts:117-129]()[open-sse/mcp-server/schemas/tools.ts:108-118]()[open-sse/mcp-server/schemas/tools.ts:154-200]()

## A2A / AgentBridge Endpoints and Skills

The available source excerpts show MCP-side skill integration, but do not include A2A or AgentBridge route definitions or handlers. Therefore, specific endpoint paths, request/response contracts, authentication behavior, and the AgentBridge data flow cannot be established from the supplied code. [open-sse/mcp-server/server.ts:93-99]()

`server.ts` imports `skillTools`, `agentSkillTools`, and `githubSkillTools`, alongside `skillRegistry` and `skillExecutor` from `src/lib/skills`. These imports establish that the MCP server connects multiple skill tool groups to shared skill registry and execution modules; the registry contents, skill-definition format, and execution semantics are not shown. [open-sse/mcp-server/server.ts:93-99]()

The server also imports tool groups for Notion, Obsidian, and local corpus operations. Their presence in the imports demonstrates additional context-source tool modules, but does not establish that they are A2A skills or describe their external endpoint behavior. [open-sse/mcp-server/server.ts:103-106]()

**Diagram: Skill-related names mapped to code entities**

Sources: [open-sse/mcp-server/server.ts:93-106]()

```mermaid
flowchart LR
    MCP["MCP server: server.ts"]
    SkillTools["skillTools"]
    AgentSkills["agentSkillTools"]
    GitHubSkills["githubSkillTools"]
    Registry["skillRegistry: src/lib/skills/registry.ts"]
    Executor["skillExecutor: src/lib/skills/executor.ts"]
    Notion["notionTools"]
    Obsidian["obsidianTools"]
    Corpus["localCorpusTools"]
    MCP --> SkillTools
    MCP --> AgentSkills
    MCP --> GitHubSkills
    SkillTools --> Registry
    SkillTools --> Executor
    AgentSkills --> Registry
    AgentSkills --> Executor
    GitHubSkills --> Registry
    GitHubSkills --> Executor
    MCP --> Notion
    MCP --> Obsidian
    MCP --> Corpus
```

Sources: [open-sse/mcp-server/server.ts:93-106]()

---

# Page: Electron Desktop App & OpenCode Plugins

# Electron Desktop App & OpenCode Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/opencode-plugin-ci.yml](.github/workflows/opencode-plugin-ci.yml)
- [@omniroute/opencode-plugin-v2/package-lock.json](@omniroute/opencode-plugin-v2/package-lock.json)
- [@omniroute/opencode-plugin-v2/package.json](@omniroute/opencode-plugin-v2/package.json)
- [@omniroute/opencode-plugin/README.md](@omniroute/opencode-plugin/README.md)
- [@omniroute/opencode-plugin/package-lock.json](@omniroute/opencode-plugin/package-lock.json)
- [@omniroute/opencode-plugin/package.json](@omniroute/opencode-plugin/package.json)
- [@omniroute/opencode-plugin/src/index.ts](@omniroute/opencode-plugin/src/index.ts)
- [@omniroute/opencode-plugin/src/naming.ts](@omniroute/opencode-plugin/src/naming.ts)
- [@omniroute/opencode-plugin/tests/auto-sync.test.ts](@omniroute/opencode-plugin/tests/auto-sync.test.ts)
- [@omniroute/opencode-plugin/tests/combos.test.ts](@omniroute/opencode-plugin/tests/combos.test.ts)
- [@omniroute/opencode-plugin/tests/config-shim.test.ts](@omniroute/opencode-plugin/tests/config-shim.test.ts)
- [@omniroute/opencode-plugin/tests/features.test.ts](@omniroute/opencode-plugin/tests/features.test.ts)
- [@omniroute/opencode-plugin/tests/fork-features.test.ts](@omniroute/opencode-plugin/tests/fork-features.test.ts)
- [@omniroute/opencode-plugin/tests/free-budget-magnitude.test.ts](@omniroute/opencode-plugin/tests/free-budget-magnitude.test.ts)
- [@omniroute/opencode-plugin/tests/issue-13000-cold-start-combo-limit.test.ts](@omniroute/opencode-plugin/tests/issue-13000-cold-start-combo-limit.test.ts)
- [@omniroute/opencode-plugin/tests/log-level.test.ts](@omniroute/opencode-plugin/tests/log-level.test.ts)
- [@omniroute/opencode-plugin/tests/management-read-token.test.ts](@omniroute/opencode-plugin/tests/management-read-token.test.ts)
- [@omniroute/opencode-plugin/tests/model-allowlist.test.ts](@omniroute/opencode-plugin/tests/model-allowlist.test.ts)
- [@omniroute/opencode-plugin/tests/naming.test.ts](@omniroute/opencode-plugin/tests/naming.test.ts)
- [@omniroute/opencode-plugin/tests/no-auto-combos-fetch.test.ts](@omniroute/opencode-plugin/tests/no-auto-combos-fetch.test.ts)
- [@omniroute/opencode-plugin/tests/provider-id-routing.test.ts](@omniroute/opencode-plugin/tests/provider-id-routing.test.ts)
- [@omniroute/opencode-plugin/tests/provider.test.ts](@omniroute/opencode-plugin/tests/provider.test.ts)
- [@omniroute/opencode-plugin/tests/warm-startup.test.ts](@omniroute/opencode-plugin/tests/warm-startup.test.ts)
- [bin/cli/commands/setup-open-code.mjs](bin/cli/commands/setup-open-code.mjs)
- [changelog.d/fixes/18174-security-dependency-chains.md](changelog.d/fixes/18174-security-dependency-chains.md)
- [docs/security/SUPPLY_CHAIN.md](docs/security/SUPPLY_CHAIN.md)
- [electron/README.md](electron/README.md)
- [electron/assets/remoteServerPrompt.html](electron/assets/remoteServerPrompt.html)
- [electron/lib/remoteServerPreferences.js](electron/lib/remoteServerPreferences.js)
- [electron/lib/resolveRemoteServerUrl.js](electron/lib/resolveRemoteServerUrl.js)
- [electron/lib/windowClosePolicy.js](electron/lib/windowClosePolicy.js)
- [electron/lib/windowLifecycle.js](electron/lib/windowLifecycle.js)
- [electron/main.js](electron/main.js)
- [electron/preload.js](electron/preload.js)
- [electron/remoteServerPromptPreload.js](electron/remoteServerPromptPreload.js)
- [electron/remoteServerPromptRenderer.js](electron/remoteServerPromptRenderer.js)
- [electron/types.d.ts](electron/types.d.ts)
- [knip.json](knip.json)
- [promptfooconfig.yaml](promptfooconfig.yaml)
- [src/shared/hooks/useElectron.ts](src/shared/hooks/useElectron.ts)
- [tests/unit/electron-lazy-window.test.ts](tests/unit/electron-lazy-window.test.ts)
- [tests/unit/electron-main.test.ts](tests/unit/electron-main.test.ts)
- [tests/unit/electron-preload.test.ts](tests/unit/electron-preload.test.ts)
- [tests/unit/electron-remote-server.test.ts](tests/unit/electron-remote-server.test.ts)
- [tests/unit/electron-window-close-policy.test.ts](tests/unit/electron-window-close-policy.test.ts)
- [tests/unit/extract-zip-14482-exposure.test.ts](tests/unit/extract-zip-14482-exposure.test.ts)
- [tests/unit/setup-open-code-win32-shell.test.mjs](tests/unit/setup-open-code-win32-shell.test.mjs)

</details>



This page covers the OmniRoute Electron desktop shell (`electron/`) and the two OpenCode plugin packages (`@omniroute/opencode-plugin` and `@omniroute/opencode-plugin-v2`). The Electron shell is a native window and tray around an OmniRoute server. It either spawns a bundled Next.js standalone server or attaches to a remote one. The plugins run inside OpenCode and build a live model provider from an OmniRoute instance's `/v1/models` and `/api/*` endpoints.

Sources: [electron/main.js:1-18](), [electron/README.md:1-17](), [@omniroute/opencode-plugin/src/index.ts:1-14](), [@omniroute/opencode-plugin-v2/package.json:1-5]()

## Electron Desktop App

The desktop app has three parts: the main process (`electron/main.js`), a preload bridge (`electron/preload.js`), and the renderer, which is the Next.js dashboard loaded into a `BrowserWindow`.

| File | Role |
|---|---|
| `electron/main.js` | Main process: single-instance lock, server spawn/attach, window and tray, IPC handlers, auto-update |
| `electron/preload.js` | `contextBridge` exposing a whitelisted `electronAPI` object to the renderer |
| `electron/lib/serverReadiness.js` | `buildReadinessUrl`, `probeServer`, `waitForServer` |
| `electron/lib/windowLifecycle.js` | `shouldStartHidden`, `showOrCreateWindow` |
| `electron/lib/windowClosePolicy.js` | `normalizeCloseBehavior`, `resolveRendererUrl`, close-behavior constants |
| `electron/lib/remoteServerPreferences.js` | Persists `closeBehavior` and remote URL to `electron-preferences.json` |
| `electron/lib/resolveRemoteServerUrl.js` | Resolves the remote URL from env and prefs |
| `electron/lib/healthWatchdog.js` | `shouldRestartHealthCheck` |
| `electron/processTree.js` | `killProcessTree` |
| `electron/sqlite-inspection.js` | `hasEncryptedCredentials` |
| `src/shared/hooks/useElectron.ts` | Renderer hooks over `window.electronAPI` |

Sources: [electron/main.js:20-53](), [electron/README.md:5-17]()

### Main Process Responsibilities

`electron/main.js` loads these responsibilities through `require` calls:

- **Window management**: `showOrCreateWindow` and `shouldStartHidden` from `./lib/windowLifecycle` [electron/main.js:47](), and close-behavior handling through `CLOSE_BEHAVIOR_KEEP_LOADED`, `CLOSE_BEHAVIOR_UNLOAD`, `normalizeCloseBehavior`, `resolveRendererUrl` [electron/main.js:48-53]().
- **Server readiness**: `buildReadinessUrl`, `probeServer`, `waitForServer` [electron/main.js:45]().
- **Health watchdog**: `shouldRestartHealthCheck` [electron/main.js:46]().
- **Process management**: `spawn` from `child_process` [electron/main.js:32] and `killProcessTree` [electron/main.js:36].
- **Auto-update**: `autoUpdater` from `electron-updater` [electron/main.js:34].
- **Single instance**: `app.requestSingleInstanceLock()` quits the process if the lock is not obtained [electron/main.js:56-60]. The `second-instance` handler skips window display in headless mode, which is set by `--headless`, `--cli`, or `OMNIROUTE_HEADLESS=true` [electron/main.js:62-69].
- **Runtime detection**: `isDev` is `NODE_ENV === "development"` or `!app.isPackaged` [electron/main.js:72]. In packaged builds, `RESOURCES_PATH` is `process.resourcesPath`, and the server lives at `<resources>/app` [electron/main.js:75-77].
- **Module state**: `mainWindow`, `tray`, `nextServer`, `serverPort` (default `20128`), `isServerStopped`, `closeBehavior`, `lastRendererUrl` [electron/main.js:80-87].

Sources: [electron/main.js:32-87]()

### Remote Server Mode

The shell can attach to an existing OmniRoute server, for example in a Docker or OrbStack container, instead of spawning its own. The configuration is resolved as follows:

- Preferences live at `<DATA_DIR>/electron-preferences.json`, built from `resolveDataDir(null, process.env)` [electron/main.js:94-97].
- Preferences are read at startup with `readPreferences`, which also supplies `closeBehavior` [electron/main.js:98-99].
- `remoteServerUrl` comes from `resolveRemoteServerUrl({ env, prefsPath })`. The env var `OMNIROUTE_REMOTE_URL` takes precedence over the persisted preference [electron/main.js:100-103]. The README confirms this and states that the env var is session-scoped and is not written to the prefs file [electron/README.md:174-177].
- `getServerUrl()` returns `remoteServerUrl` when set, otherwise `http://localhost:${serverPort}`. `getServerReadinessUrl()` wraps that with `buildReadinessUrl` [electron/main.js:105-106].
- Only `http://` and `https://` URLs are accepted [electron/README.md:179-180], enforced by `isValidHttpUrl` [electron/main.js:39].

```mermaid
flowchart TD
    "envVar OMNIROUTE_REMOTE_URL" --> "resolveRemoteServerUrl"
    "electron-preferences.json via readPreferences" --> "resolveRemoteServerUrl"
    "resolveRemoteServerUrl" --> "remoteServerUrl"
    "remoteServerUrl set?" --> "getServerUrl returns remote URL"
    "remoteServerUrl set?" --> "getServerUrl returns localhost serverPort"
    "getServerUrl returns remote URL" --> "buildReadinessUrl"
    "getServerUrl returns localhost serverPort" --> "buildReadinessUrl"
    "buildReadinessUrl" --> "waitForServer"
```
**Diagram: Server URL resolution (`resolveRemoteServerUrl`, `getServerUrl`)**
Sources: [electron/main.js:94-106](), [electron/main.js:39](), [electron/README.md:160-180]()

### Node Executable Selection

`resolveNodeExecutable()` decides which binary runs the Next.js standalone server.

- On macOS packaged builds, it uses the Helper binary from `resolveDarwinHelperExecutable({ execPath: process.execPath })`. This avoids a second Dock icon [electron/main.js:117-129]. Helper name is derived from the packaged binary name, not `app.getName()` [electron/main.js:118-124].
- Otherwise it returns `process.execPath`, the Electron binary running with `ELECTRON_RUN_AS_NODE` [electron/main.js:130].

Optional runtime packs are installed under `${DATA_DIR}/packs/<name>/node_modules`. `resolvePackNodePaths(dataDir)` lists those directories [electron/main.js:138-156]. `resolveServerNodePath(env, extraDirs)` builds `NODE_PATH` from the env value and pack directories, deduplicating entries and skipping nonexistent paths [electron/main.js:158-175]. This lets dynamic imports such as playwright and the LLMLingua closure resolve when they are installed as packs.

Sources: [electron/main.js:108-175]()

### Startup Sequence

```mermaid
sequenceDiagram
    participant "EM" as "electron/main.js"
    participant "SR" as "lib/serverReadiness"
    participant "NS" as "Next.js standalone server"
    participant "BW" as "BrowserWindow (windowLifecycle)"
    participant "PL" as "electron/preload.js"
    "EM"->>"EM": "requestSingleInstanceLock"
    "EM"->>"EM": "readPreferences and resolveRemoteServerUrl"
    alt "remoteServerUrl is empty"
        "EM"->>"NS": "spawn resolveNodeExecutable with resolveServerNodePath as NODE_PATH, stdio pipe"
    else "remoteServerUrl set"
        "EM"->>"EM": "attach to remote URL, no spawn"
    end
    "EM"->>"SR": "waitForServer(getServerReadinessUrl)"
    "SR"-->>"EM": "ready"
    "EM"->>"BW": "showOrCreateWindow with resolveRendererUrl"
    "BW"->>"PL": "preload executes, installMacDragRegion, contextBridge exposeInMainWorld electronAPI"
```
**Diagram: Startup sequence (`requestSingleInstanceLock`, `waitForServer`, `showOrCreateWindow`)**
Sources: [electron/main.js:56-60](), [electron/main.js:98-106](), [electron/main.js:32](), [electron/main.js:45](), [electron/main.js:47](), [electron/main.js:50-53](), [electron/main.js:108-131](), [electron/main.js:158-175](), [electron/preload.js:90](), [electron/preload.js:142]()

Note on the flow: `stdio: 'pipe'` is used so the main process captures server stdout/stderr for logging and readiness detection, and does not inherit them [electron/README.md:24](), [electron/main.js:15]().

### Close Behavior

`closeBehavior` is read from the prefs file [electron/main.js:99]. The two modes are `CLOSE_BEHAVIOR_KEEP_LOADED` and `CLOSE_BEHAVIOR_UNLOAD` [electron/main.js:49-50]. Values are normalized by `normalizeCloseBehavior` [electron/main.js:51]. The `keepAliveWithoutWindows` flag at [electron/main.js:86] tracks whether the app keeps running with no window open.

Sources: [electron/main.js:48-51](), [electron/main.js:86](), [electron/main.js:98-99]()

### Preload Bridge

`electron/preload.js` runs with `contextIsolation: true` and exposes only `window.electronAPI` through `contextBridge.exposeInMainWorld` [electron/preload.js:12](), [electron/preload.js:142]().

**Channel whitelist** [electron/preload.js:93-116]:

| Direction | Channels |
|---|---|
| `invoke` | `get-app-info`, `open-external`, `get-data-dir`, `restart-server`, `check-for-updates`, `download-update`, `install-update`, `get-app-version`, `get-autostart-status`, `enable-autostart`, `disable-autostart`, `remote-server-prompt:get-initial-url` |
| `send` | `window-minimize`, `window-maximize`, `window-close`, `remote-server-prompt:submit`, `remote-server-prompt:cancel` |
| `receive` | `server-status`, `port-changed`, `update-status` |

**Wrappers:**

- `safeInvoke` rejects any channel not in `VALID_CHANNELS.invoke` [electron/preload.js:119-124].
- `safeSend` silently drops non-whitelisted channels [electron/preload.js:126-130].
- `safeOn` returns a disposer that removes only its own handler, avoiding `removeAllListeners` [electron/preload.js:133-139].

**Renderer API** `electronAPI` [electron/preload.js:142-177] includes `getAppInfo`, `openExternal`, `getDataDir`, `restartServer`, `getAppVersion`, `checkForUpdates`, `downloadUpdate`, `installUpdate`, `getAutostartStatus`, `enableAutostart`, `disableAutostart`, `minimizeWindow`, `maximizeWindow`, `closeWindow`, `onServerStatus`, `onPortChanged`, `onUpdateStatus`, plus the static fields `isElectron` and `platform`. The `server-status` payload includes `remoteUrl` when in remote mode. This is read-only in the renderer, and the URL is set from the tray [electron/preload.js:167-169].

**macOS drag region:** `installMacDragRegion()` [electron/preload.js:18-88] injects a `<style>` tag with `-webkit-app-region: drag` on `header` and a fixed drag `div` with id `omniroute-electron-drag-region`. A `MutationObserver` hides the fallback once a `<header>` exists [electron/preload.js:67-80]. The observer self-disconnects after 5 seconds [electron/preload.js:78].

```mermaid
flowchart LR
    "Next.js renderer useElectron hook" --> "window.electronAPI"
    "window.electronAPI" --> "safeInvoke"
    "window.electronAPI" --> "safeSend"
    "window.electronAPI" --> "safeOn"
    "safeInvoke" -->|"VALID_CHANNELS.invoke"| "ipcRenderer.invoke"
    "safeSend" -->|"VALID_CHANNELS.send"| "ipcRenderer.send"
    "safeOn" -->|"VALID_CHANNELS.receive"| "ipcRenderer.on"
    "ipcRenderer.invoke" --> "ipcMain handlers in electron/main.js"
    "ipcMain handlers in electron/main.js" --> "ipcRenderer.on server-status port-changed update-status"
```
**Diagram: Renderer-to-main IPC path (`safeInvoke`, `safeSend`, `safeOn`)**
Sources: [electron/preload.js:93-139](), [electron/preload.js:142-177](), [electron/main.js:23](), [src/shared/hooks/useElectron.ts]()

Sources: [electron/preload.js:12](), [electron/preload.js:14-16](), [electron/preload.js:18-88](), [electron/preload.js:67-80](), [electron/preload.js:78](), [electron/preload.js:90](), [electron/preload.js:93-116](), [electron/preload.js:119-139](), [electron/preload.js:142-177](), [electron/README.md:21-28]()

### Design Decisions

| Decision | Source |
|---|---|
| Readiness polling before loading the window | [electron/README.md:23]() |
| `stdio: 'pipe'` for logs and readiness | [electron/README.md:24]() |
| Disposer pattern for listeners | [electron/README.md:25]() |
| `useSyncExternalStore` for `useIsElectron()` | [electron/README.md:26]() |
| CSP via session headers | [electron/main.js:17](), [electron/README.md:27]() |
| `titleBarStyle` only on macOS | [electron/main.js:14](), [electron/README.md:28]() |
| Destroy old tray before recreating | [electron/main.js:11]() |

### Environment Variables

| Variable | Default | Source |
|---|---|---|
| `OMNIROUTE_PORT` | `20128` | [electron/README.md:188]() |
| `OMNIROUTE_MEMORY_MB` | `512` (range 64–16384) | [electron/README.md:189]() |
| `OMNIROUTE_REMOTE_URL` | unset | [electron/README.md:190](), [electron/main.js:100-103]() |
| `NODE_ENV` | `production` | [electron/README.md:191]() |
| `OMNIROUTE_HEADLESS` | unset | [electron/main.js:66]() |

Sources: [electron/main.js:11](), [electron/main.js:14](), [electron/main.js:17](), [electron/main.js:62-69](), [electron/main.js:100-103](), [electron/README.md:21-28](), [electron/README.md:186-191]()

### Packaging and Build

Packaging uses `electron-builder`. The build order is to build the Next.js app first, then install Electron dependencies [electron/README.md:32-45]. Build scripts:

| Target | Command | Source |
|---|---|---|
| Current platform | `cd electron && npm run build` | [electron/README.md:81-84]() |
| Windows | `npm run build:win` | [electron/README.md:89-90]() |
| macOS (x64 + arm64) | `npm run build:mac` | [electron/README.md:92-93]() |
| Linux | `npm run build:linux` | [electron/README.md:95-96]() |

Outputs go to `dist-electron/`: NSIS `.exe` installer plus portable `.exe` on Windows, `.dmg` for Intel and Apple Silicon on macOS, and `.AppImage` on Linux [electron/README.md:99-105]. The macOS build is not Apple-signed, so Gatekeeper requires `xattr -cr` or right-click open on first launch [electron/README.md:116-122].

Sources: [electron/README.md:32-45](), [electron/README.md:77-105](), [electron/README.md:116-122](), [electron/main.js:117-129]()

## OpenCode Plugins

OmniRoute ships two OpenCode plugin packages. Both implement the `@opencode-ai/plugin` (v1) or `@opencode/plugin` (v2) contract. They let an OpenCode session list and select OmniRoute models without hand-maintained `provider.<id>.models` blocks.

| Package | Version | Peer contract | Status |
|---|---|---|---|
| `@omniroute/opencode-plugin` | `0.2.1` | `@opencode-ai/plugin` `*` | Recommended, bundled in the `omniroute` npm package since v3.8.23 |
| `@omniroute/opencode-plugin-v2` | `0.1.0` | `@opencode/plugin` `>=2.0.12 <3` | v2 Promise API, catalog transform |

Sources: [@omniroute/opencode-plugin/package.json:2-3](), [@omniroute/opencode-plugin/package.json:57-59](), [@omniroute/opencode-plugin/README.md:20-23](), [@omniroute/opencode-plugin-v2/package.json:2-3](), [@omniroute/opencode-plugin-v2/package.json:65-67]()

### `@omniroute/opencode-plugin` (v1)

#### Hook Surface

The plugin in `src/index.ts` implements three hooks [@omniroute/opencode-plugin/src/index.ts:4-14]:

- **`auth`**: registers the `/connect <providerId>` flow, which prompts for an API key.
- **`provider`**: fetches `/v1/models` with a TTL cache. It passes capabilities through and does no client-side variant synthesis. OmniRoute is the source of truth.
- **`config`**: a backward-compat shim for OpenCode versions at or below 1.14.48 that predate the `provider.models` hook. The shim behavior is exercised by `createOmniRouteConfigHook` in [@omniroute/opencode-plugin/tests/config-shim.test.ts:4-19]. It mutates `input.provider[id]` with a stripped per-model shape and fails open when `/v1/models` or `/api/combos` errors [@omniroute/opencode-plugin/tests/config-shim.test.ts:6-10]().

The `index.ts` module exports `OmniRoutePlugin`, `createOmniRouteProviderHook`, `createOmniRouteConfigHook`, `buildStaticProviderEntry`, and `resolveOmniRoutePluginOptions` [@omniroute/opencode-plugin/tests/config-shim.test.ts:30-35]().

Sources: [@omniroute/opencode-plugin/src/index.ts:4-14](), [@omniroute/opencode-plugin/tests/config-shim.test.ts:4-35]()

#### Plugin Options

Options are validated by a strict Zod schema, so unknown keys fail at plugin construction time [@omniroute/opencode-plugin/src/index.ts:86-90]. The second element of the `plugin: [name, opts]` tuple in `opencode.json` supplies them.

| Option | Default | Behavior | Source |
|---|---|---|---|
| `providerId` | `"omniroute"` | Binds the instance to `ProviderHook.id` and `AuthHook.provider` | [src/index.ts:94-99]() |
| `displayName` | derived from `providerId` | UI label | [src/index.ts:100-101]() |
| `modelCacheTtl` | `300000` ms | TTL for `/v1/models` on-demand refresh | [src/index.ts:102-103]() |
| `autoSyncIntervalMs` | `300000` ms, minimum `60000`, `0` disables | Background re-discovery | [src/index.ts:104-107]() |
| `baseURL` | falls back to the `/connect` credential | Override OmniRoute base URL | [src/index.ts:108-110]() |
| `managementReadToken` | falls back to `apiKey` | Read-only token for `/api/*` GETs only | [src/index.ts:111-114]() |
| `combos` | `true` | Surfaces `/api/combos` as pseudo-models with LCD capabilities | [src/index.ts:121-122]() |
| `enrichment` | `true` | Overlays display names and pricing from `/api/pricing/models` | [src/index.ts:123-127]() |
| `compressionMetadata` | `false` | Adds `/api/context/combos` compression tags | [src/index.ts:128-132]() |
| `geminiSanitization` | `true` | Strips `$schema`, `$ref`, `additionalProperties` for Gemini models | [src/index.ts:133-135]() |
| `mcpAutoEmit` | `false` | Writes `mcp.<providerId>` to `<baseURL>/api/mcp/stream` | [src/index.ts:136-140]() |
| `mcpToken` | falls back to the provider API key | Separate bearer token for the MCP entry | [src/index.ts:141-145]() |

Multi-instance example: two `plugin` entries with different `providerId` values, for example `omniroute` and `omniroute-preprod` [@omniroute/opencode-plugin/src/index.ts:27-37]().

Sources: [@omniroute/opencode-plugin/src/index.ts:27-37](), [@omniroute/opencode-plugin/src/index.ts:86-145]()

#### Catalog Refresh

The plugin keeps the catalog fresh in two ways [@omniroute/opencode-plugin/README.md:97-102]:

- **`modelCacheTtl`**: on-demand. The next `provider`/`models` hook call after expiry re-fetches `/v1/models`.
- **`autoSyncIntervalMs`**: a background timer that proactively invalidates and re-fetches while OpenCode is running. Setting it to `0` disables the timer, but the TTL still applies.

Force refresh is exposed as a tool and two command templates, because OpenCode has no slash-command registration API [@omniroute/opencode-plugin/README.md:104-114]:

- Tool `omniroute_sync_models` invalidates in-memory and disk caches, re-fetches `GET /v1/models` (and combos and enrichment when enabled), and returns `{ ok, count, ... }` [@omniroute/opencode-plugin/README.md:106]().
- `/omni-sync` asks the agent to call the tool. `/omni-autosync` reports the current `autoSyncIntervalMs` and `modelCacheTtl` [@omniroute/opencode-plugin/README.md:108-110]().

Sources: [@omniroute/opencode-plugin/README.md:97-114](), [@omniroute/opencode-plugin/src/index.ts:102-107]()

#### Installation Paths

```mermaid
flowchart TD
    "omniroute setup opencode --auth" --> "setup-open-code.mjs bin/cli/commands"
    "setup-open-code.mjs bin/cli/commands" --> "copy dist and package.json to ~/.config/opencode/plugins/omniroute"
    "setup-open-code.mjs bin/cli/commands" --> "write opencode.json plugin entry"
    "setup-open-code.mjs bin/cli/commands" --> "opencode auth login --provider opencode-omniroute"
    "Manual npm pack" --> "extract to plugins/omniroute-opencode-plugin"
    "opencode.json plugin entry" --> "OpenCode loads dist/index.js"
    "OpenCode loads dist/index.js" --> "auth hook and provider hook and config hook"
```
**Diagram: Plugin installation paths (`setup-open-code.mjs`, manual install)**
Sources: [@omniroute/opencode-plugin/README.md:20-63](), [bin/cli/commands/setup-open-code.mjs]()

The `--auth` flag runs the login step automatically. `--base-url` sets a non-default OmniRoute address [@omniroute/opencode-plugin/README.md:33-38]. Re-running the setup updates the plugin and removes legacy `@omniroute/opencode-provider` and `opencode-omniroute-auth` entries [@omniroute/opencode-plugin/README.md:44-49].

The `--provider` flag must be given explicitly. `opencode auth login omniroute` is parsed as a `url` argument by OpenCode ≤1.15.5 [@omniroute/opencode-plugin/README.md:91].

Sources: [@omniroute/opencode-plugin/README.md:20-63](), [@omniroute/opencode-plugin/README.md:86-91]()

#### Multi-Instance Limitation

OpenCode ≤1.15.5 dedupes plugin loads by absolute module path. Two entries that point at the same `dist/index.js` collapse into one, and the last one listed wins. The workaround is to install the plugin twice into separate directories [@omniroute/opencode-plugin/README.md:118-122]. A future `instances: [...]` option will register N providers from one load [@omniroute/opencode-plugin/README.md:118]().

Sources: [@omniroute/opencode-plugin/README.md:116-130]()

#### Build, Test and Publish

From `@omniroute/opencode-plugin/package.json`:

- `build` runs `tsup` and emits `dist/index.js` and `dist/index.d.ts` [@omniroute/opencode-plugin/package.json:6-7](), [@omniroute/opencode-plugin/package.json:24]().
- Exports include `.` and `./runtime`, both mapped to `dist/index.js` [@omniroute/opencode-plugin/package.json:8-17]().
- `test` runs `node --import tsx/esm --test` over the list of `tests/*.test.ts` files, including `config-shim`, `provider`, `combos`, `auto-sync`, `management-read-token`, and `warm-startup` coverage [@omniroute/opencode-plugin/package.json:26]().
- `prepublishOnly` runs clean, build, and test [@omniroute/opencode-plugin/package.json:27]().
- `engines.node` is `>=22.22.3` [@omniroute/opencode-plugin/package.json:51-53]().
- Runtime dependency is `zod` [@omniroute/opencode-plugin/package.json:60-62]. `@opencode-ai/plugin` is a peer and a dev dependency [@omniroute/opencode-plugin/package.json:57-59](), [@omniroute/opencode-plugin/package.json:64]().

Sources: [@omniroute/opencode-plugin/package.json:6-27](), [@omniroute/opencode-plugin/package.json:51-69]()

### `@omniroute/opencode-plugin-v2`

The v2 package targets the `@opencode/plugin` v2 Promise API. It focuses on catalog transform: models, combos, enrichment, and naming [@omniroute/opencode-plugin-v2/package.json:4]. It is a separate package with its own lockfile and test suite.

| Field | Value | Source |
|---|---|---|
| Dev contract | `@opencode/plugin` `2.1.4` | [@omniroute/opencode-plugin-v2/package.json:30]() |
| Peer contract | `>=2.0.12 <3` | [@omniroute/opencode-plugin-v2/package.json:65-67]() |
| Published files | `dist`, `server.js`, `README.md`, `LICENSE` | [@omniroute/opencode-plugin-v2/package.json:14-19]() |
| Test script | `node --import tsx/esm --test tests/*.test.ts` | [@omniroute/opencode-plugin-v2/package.json:23]() |
| Node engine | `>=22.22.3` | [@omniroute/opencode-plugin-v2/package.json:36-38]() |

Its `package-lock.json` pins the same `zod` and build toolchain as v1, with `@opencode/plugin` 2.1.4 as the dev dependency [@omniroute/opencode-plugin-v2/package-lock.json:11-26].

Sources: [@omniroute/opencode-plugin-v2/package.json:1-38](), [@omniroute/opencode-plugin-v2/package-lock.json:1-26]()

### CI for the Plugins

`.github/workflows/opencode-plugin-ci.yml` runs on pushes and pull requests to `main` and `release/**` when plugin paths change [.github/workflows/opencode-plugin-ci.yml:3-14]. Jobs:

| Job | Working dir | Steps | Source |
|---|---|---|---|
| `test` | `@omniroute/opencode-plugin` | `npm install`, `npm run build`, `npm test`, matrix Node 22 and 24 | [.github/workflows/opencode-plugin-ci.yml:29-47]() |
| `test-v2` | `@omniroute/opencode-plugin-v2` | `npm ci`, `npm run build`, `npm test`, matrix Node 22 and 24 | [.github/workflows/opencode-plugin-ci.yml:49-70]() |
| `build` | v2 | Needs `test` and `test-v2`, builds and uploads `opencode-plugin-v2-dist` artifact, 7-day retention | [.github/workflows/opencode-plugin-ci.yml:72-90]() |

The concurrency group cancels in-progress runs for the same ref [.github/workflows/opencode-plugin-ci.yml:17-19]. Permissions are `contents: read` only [.github/workflows/opencode-plugin-ci.yml:21-22].

```mermaid
flowchart LR
    "push or pull_request on plugin paths" --> "test Node 22 and 24"
    "push or pull_request on plugin paths" --> "test-v2 Node 22 and 24"
    "test Node 22 and 24" --> "build"
    "test-v2 Node 22 and 24" --> "build"
    "build" --> "upload opencode-plugin-v2-dist"
```
**Diagram: `opencode-plugin-ci.yml` job graph**
Sources: [.github/workflows/opencode-plugin-ci.yml:3-90]()

Sources: [.github/workflows/opencode-plugin-ci.yml:1-90](), [.github/dependabot.yml:1-116]()

### Dependency Pins

`@opencode/plugin` and `@opencode-ai/plugin` are not in Dependabot's default update groups. The v1 plugin's `@opencode-ai/plugin` is a dev dependency and a peer [@omniroute/opencode-plugin/package.json:57-59](). Dependabot policy for the root repo ignores majors on large toolchain packages and lists `bun`, `@types/bun`, and `promptfoo` as exact manual-bump pins [.github/dependabot.yml:88-109](). The plugin lockfiles and CI are maintained independently of the root `package.json` [.github/workflows/opencode-plugin-ci.yml:44](), [.github/workflows/opencode-plugin-ci.yml:67]().

Sources: [.github/dependabot.yml:1-116](), [@omniroute/opencode-plugin/package.json:57-69](), [.github/workflows/opencode-plugin-ci.yml:44](), [.github/workflows/opencode-plugin-ci.yml:67]()

Sources: [electron/main.js:1-175](), [electron/preload.js:1-177](), [electron/README.md:1-196](), [@omniroute/opencode-plugin/src/index.ts:1-145](), [@omniroute/opencode-plugin/package.json:1-75](), [@omniroute/opencode-plugin/README.md:1-130](), [@omniroute/opencode-plugin/tests/config-shim.test.ts:1-204](), [@omniroute/opencode-plugin-v2/package.json:1-72](), [@omniroute/opencode-plugin-v2/package-lock.json:1-186](), [.github/workflows/opencode-plugin-ci.yml:1-90](), [.github/dependabot.yml:1-116]()

---

# Page: Build, CI/CD & Quality Engineering

# Build, CI/CD & Quality Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.github/workflows/lock-released-branch.yml](.github/workflows/lock-released-branch.yml)
- [.github/workflows/nightly-basepath-build.yml](.github/workflows/nightly-basepath-build.yml)
- [.github/workflows/nightly-release-green.yml](.github/workflows/nightly-release-green.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.trivyignore](.trivyignore)
- [config/quality/gate-manifest.json](config/quality/gate-manifest.json)
- [docs/architecture/QUALITY_GATES.md](docs/architecture/QUALITY_GATES.md)
- [scripts/build/afterpack-copy-node-modules.mjs](scripts/build/afterpack-copy-node-modules.mjs)
- [scripts/check/check-ts7-diagnostics-ratchet.mjs](scripts/check/check-ts7-diagnostics-ratchet.mjs)
- [scripts/check/check-workflows.mjs](scripts/check/check-workflows.mjs)
- [scripts/check/lib/provenanceRunner.mjs](scripts/check/lib/provenanceRunner.mjs)
- [scripts/ci/blacksmith-budget.mjs](scripts/ci/blacksmith-budget.mjs)
- [scripts/ci/docker-image-complete.mjs](scripts/ci/docker-image-complete.mjs)
- [scripts/ci/install-workflow-scanners.sh](scripts/ci/install-workflow-scanners.sh)
- [scripts/ci/release-green-result.mjs](scripts/ci/release-green-result.mjs)
- [scripts/ci/release-green-suite.mjs](scripts/ci/release-green-suite.mjs)
- [scripts/dev/smoke-electron-packaged.mjs](scripts/dev/smoke-electron-packaged.mjs)
- [scripts/quality/measure-boundary.mjs](scripts/quality/measure-boundary.mjs)
- [scripts/quality/validate-release-green.mjs](scripts/quality/validate-release-green.mjs)
- [tests/integration/_providerJourneyHarness.ts](tests/integration/_providerJourneyHarness.ts)
- [tests/unit/blacksmith-budget.test.ts](tests/unit/blacksmith-budget.test.ts)
- [tests/unit/build/check-boundary-ratchet.test.ts](tests/unit/build/check-boundary-ratchet.test.ts)
- [tests/unit/build/check-ts7-diagnostics-ratchet.test.ts](tests/unit/build/check-ts7-diagnostics-ratchet.test.ts)
- [tests/unit/build/check-workflows.test.ts](tests/unit/build/check-workflows.test.ts)
- [tests/unit/build/docker-image-complete.test.mjs](tests/unit/build/docker-image-complete.test.mjs)
- [tests/unit/build/docker-publish-multiarch.test.mjs](tests/unit/build/docker-publish-multiarch.test.mjs)
- [tests/unit/build/docker-published-image-smoke-11835.test.ts](tests/unit/build/docker-published-image-smoke-11835.test.ts)
- [tests/unit/build/hosted-lane-concurrency.test.ts](tests/unit/build/hosted-lane-concurrency.test.ts)
- [tests/unit/build/nightly-basepath-build-workflow.test.ts](tests/unit/build/nightly-basepath-build-workflow.test.ts)
- [tests/unit/build/release-green-complexity-outcomes.test.ts](tests/unit/build/release-green-complexity-outcomes.test.ts)
- [tests/unit/build/release-green-hosted-suites.test.ts](tests/unit/build/release-green-hosted-suites.test.ts)
- [tests/unit/build/release-green-suite-provenance.test.mjs](tests/unit/build/release-green-suite-provenance.test.mjs)
- [tests/unit/build/release-green-workflow-evidence.test.ts](tests/unit/build/release-green-workflow-evidence.test.ts)
- [tests/unit/build/release-green-workflow-verdict.test.ts](tests/unit/build/release-green-workflow-verdict.test.ts)
- [tests/unit/check-workflows-provenance-runner.test.ts](tests/unit/check-workflows-provenance-runner.test.ts)
- [tests/unit/cli-env-quality-docs-mirrors.test.ts](tests/unit/cli-env-quality-docs-mirrors.test.ts)
- [tests/unit/docker-publish-amd64-runner-selector.test.ts](tests/unit/docker-publish-amd64-runner-selector.test.ts)
- [tests/unit/docker-publish-runner-preflight-14560.test.ts](tests/unit/docker-publish-runner-preflight-14560.test.ts)
- [tests/unit/docs/remote-token-privilege-locales.test.ts](tests/unit/docs/remote-token-privilege-locales.test.ts)
- [tests/unit/electron-smoke-script.test.ts](tests/unit/electron-smoke-script.test.ts)
- [tests/unit/measure-boundary.test.ts](tests/unit/measure-boundary.test.ts)
- [tests/unit/quality-rail-gate-membership.test.ts](tests/unit/quality-rail-gate-membership.test.ts)
- [tests/unit/release-green-scanner-setup.test.mjs](tests/unit/release-green-scanner-setup.test.mjs)
- [tests/unit/validate-release-green.test.ts](tests/unit/validate-release-green.test.ts)
- [tests/unit/workflow-audit-execution.test.mjs](tests/unit/workflow-audit-execution.test.mjs)
- [tests/unit/workflow-scanner-installer.test.mjs](tests/unit/workflow-scanner-installer.test.mjs)

</details>



This page summarizes how OmniRoute builds and distributes artifacts, validates changes, and monitors release branches. It is a parent page: for implementation details, see [Build & Packaging](#9.1), [CI Workflows & Release Train](#9.2), and [Testing & Quality Gates](#9.3).

Sources: [.github/workflows/ci.yml:1-20](), [.github/workflows/quality.yml:1-14](), [docs/architecture/QUALITY_GATES.md:18-46]()

## Build & Packaging

Build and packaging workflows connect the shared application build to multiple distribution channels. The Electron release workflow can reuse a `next-build` artifact for the same commit and has a fallback that runs `npm run build`; it then packs the standalone bundle. Docker and npm publication are handled by separate workflows. For the assembly process, artifact inclusion policy, and deployment targets, see [Build & Packaging](#9.1).

Sources: [.github/workflows/electron-release.yml:67-79](), [.github/workflows/electron-release.yml:100-156](), [.github/workflows/docker-publish.yml:1-31](), [.github/workflows/npm-publish.yml:1-19]()

### Diagram: Build and Distribution Systems

```mermaid
flowchart LR
    Source["OmniRoute source"] --> Build["npm run build"]
    Build --> Standalone[".build/next/standalone"]
    Standalone --> Bundle["scripts/build/standaloneBundle.mjs"]
    Bundle --> Electron["electron-release.yml"]
    Source --> Docker["docker-publish.yml"]
    Source --> Npm["npm-publish.yml"]
```

Sources: [.github/workflows/electron-release.yml:100-156](), [.github/workflows/docker-publish.yml:1-31](), [.github/workflows/npm-publish.yml:1-19]()

## CI Workflows & Release Train

`.github/workflows/ci.yml` and `.github/workflows/quality.yml` classify changes and run applicable checks for pull requests to `main` or `release/**`, pushes to `main`, merge groups, and manual dispatches. Their selection logic distinguishes code, documentation, and localization changes; the quality workflow provides a docs fast path and fast quality gates, while the full build and package authority remains in CI. For job-level behavior and release automation, see [CI Workflows & Release Train](#9.2).

Release automation is distributed across workflows: Docker publishing supports branch, tag, release, and manual triggers; npm publishing responds to releases and manual dispatch; Electron builds run for version tags or dispatch. Release-Green validates release branches and `main`: it performs quick checks on relevant pushes and scheduled full sweeps, reporting hard failures separately from quality-metric drift. It is not a required contributor status check. For details, see [CI Workflows & Release Train](#9.2).

Sources: [.github/workflows/ci.yml:3-20](), [.github/workflows/ci.yml:93-115](), [.github/workflows/quality.yml:3-14](), [.github/workflows/quality.yml:84-108](), [.github/workflows/docker-publish.yml:3-31](), [.github/workflows/npm-publish.yml:3-19](), [.github/workflows/electron-release.yml:3-21](), [.github/workflows/nightly-release-green.yml:1-22](), [.github/workflows/nightly-release-green.yml:24-43]()

### Diagram: Workflow Names and Their Roles

```mermaid
flowchart TD
    PullRequest["Pull request or merge group"] --> CI["ci.yml"]
    PullRequest --> Quality["quality.yml"]
    CI --> Admission["Gate / CI"]
    Quality --> AdmissionQuality["Gate / Quality"]
    ReleasePush["release/v* push"] --> GreenQuick["nightly-release-green.yml quick validation"]
    Schedule["Scheduled sweep"] --> GreenFull["nightly-release-green.yml full validation"]
    VersionTag["Version tag or release"] --> Docker["docker-publish.yml"]
    VersionTag --> Npm["npm-publish.yml"]
    VersionTag --> Desktop["electron-release.yml"]
```

Sources: [.github/workflows/ci.yml:3-20](), [.github/workflows/quality.yml:3-14](), [docs/architecture/QUALITY_GATES.md:20-46](), [.github/workflows/nightly-release-green.yml:10-22](), [.github/workflows/nightly-release-green.yml:24-43](), [.github/workflows/docker-publish.yml:3-21](), [.github/workflows/npm-publish.yml:3-19](), [.github/workflows/electron-release.yml:3-21]()

## Testing & Quality Gates

Quality checks span workflow validation, documentation checks, static analysis, type checking, and test suites. The gate manifest records validation-related npm aliases and is checked by CI; it distinguishes aliases from workflow jobs and does not itself certify release acceptance. The authoritative gate reference describes admission policy and the relationship between CI and quality workflows. For the test layout, test configurations, and gate inventory, see [Testing & Quality Gates](#9.3).

Release-Green groups checks into hard failures and drift checks. Hard failures affect its verdict; ratchet drift is reported but does not independently fail that verdict. The validator also supports quick runs that skip slower suites and options for broader CI-equivalent checks. For baselines, suppressions, and local gate commands, see [Testing & Quality Gates](#9.3).

Sources: [config/quality/gate-manifest.json:1-5](), [docs/architecture/QUALITY_GATES.md:18-46](), [docs/architecture/QUALITY_GATES.md:62-85](), [scripts/quality/validate-release-green.mjs:14-48](), [tests/unit/validate-release-green.test.ts:138-158]()

### Diagram: Quality Engineering from Gate Inventory to Release-Green

```mermaid
flowchart LR
    Manifest["config/quality/gate-manifest.json"] --> CheckManifest["npm run check:gate-manifest"]
    CheckManifest --> Workflows["ci.yml and quality.yml"]
    Workflows --> Hard["Hard checks"]
    Workflows --> Drift["Ratchet drift checks"]
    Hard --> Validator["validate-release-green.mjs"]
    Drift --> Validator
    Validator --> Verdict["Release-Green verdict"]
```

Sources: [config/quality/gate-manifest.json:1-5](), [.github/workflows/ci.yml:65-79](), [.github/workflows/quality.yml:49-63](), [scripts/quality/validate-release-green.mjs:14-28](), [tests/unit/validate-release-green.test.ts:138-158]()

---

# Page: Build & Packaging

# Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.bun](Dockerfile.bun)
- [bin/cli/utils/formatCliError.mjs](bin/cli/utils/formatCliError.mjs)
- [bin/omniroute.mjs](bin/omniroute.mjs)
- [changelog.d/fixes/19590-cli-debug-stack.md](changelog.d/fixes/19590-cli-debug-stack.md)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/chatgpt-web-codex-browser/Dockerfile](docker/chatgpt-web-codex-browser/Dockerfile)
- [docker/chatgpt-web-codex-browser/cdp-proxy.mjs](docker/chatgpt-web-codex-browser/cdp-proxy.mjs)
- [docs/guides/CHATGPT-WEB-PERSISTENT-CDP.md](docs/guides/CHATGPT-WEB-PERSISTENT-CDP.md)
- [docs/guides/DOCKER_GUIDE.md](docs/guides/DOCKER_GUIDE.md)
- [docs/ops/VM_DEPLOYMENT_GUIDE.md](docs/ops/VM_DEPLOYMENT_GUIDE.md)
- [next.config.mjs](next.config.mjs)
- [open-sse/executors/chatgpt-web-codex/storageState.ts](open-sse/executors/chatgpt-web-codex/storageState.ts)
- [open-sse/services/contextHandoff.ts](open-sse/services/contextHandoff.ts)
- [open-sse/services/reasoningTokenBuffer.ts](open-sse/services/reasoningTokenBuffer.ts)
- [open-sse/utils/chatgptWebFirstParty.ts](open-sse/utils/chatgptWebFirstParty.ts)
- [open-sse/utils/optionalPlaywrightCore.ts](open-sse/utils/optionalPlaywrightCore.ts)
- [open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-diagnostics.ts](open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-diagnostics.ts)
- [open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-worker.ts](open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/browser-worker.ts)
- [open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/concurrency.ts](open-sse/vendor/codex-chatgpt-web/adapters/chatgpt-web/concurrency.ts)
- [open-sse/vendor/codex-chatgpt-web/browser-login.ts](open-sse/vendor/codex-chatgpt-web/browser-login.ts)
- [open-sse/vendor/codex-chatgpt-web/cdp-auth.ts](open-sse/vendor/codex-chatgpt-web/cdp-auth.ts)
- [open-sse/vendor/codex-chatgpt-web/chatgpt-session.ts](open-sse/vendor/codex-chatgpt-web/chatgpt-session.ts)
- [open-sse/vendor/codex-chatgpt-web/launcher-browser-host.ts](open-sse/vendor/codex-chatgpt-web/launcher-browser-host.ts)
- [open-sse/vendor/codex-chatgpt-web/persistent-cdp-context.ts](open-sse/vendor/codex-chatgpt-web/persistent-cdp-context.ts)
- [scripts/build/assembleStandalone.mjs](scripts/build/assembleStandalone.mjs)
- [scripts/build/backendOnlyPages.mjs](scripts/build/backendOnlyPages.mjs)
- [scripts/build/build-next-isolated.mjs](scripts/build/build-next-isolated.mjs)
- [scripts/build/electronRuntimeDocs.mjs](scripts/build/electronRuntimeDocs.mjs)
- [scripts/build/pack-artifact-policy.ts](scripts/build/pack-artifact-policy.ts)
- [scripts/build/prepare-electron-standalone.mjs](scripts/build/prepare-electron-standalone.mjs)
- [scripts/dev/h2c-upgrade-guard.cjs](scripts/dev/h2c-upgrade-guard.cjs)
- [scripts/dev/main-server-timeouts.mjs](scripts/dev/main-server-timeouts.mjs)
- [scripts/dev/run-next-playwright.mjs](scripts/dev/run-next-playwright.mjs)
- [scripts/dev/run-next.mjs](scripts/dev/run-next.mjs)
- [scripts/dev/standalone-server-ws.mjs](scripts/dev/standalone-server-ws.mjs)
- [scripts/release/artifact-identity.mjs](scripts/release/artifact-identity.mjs)
- [src/app/api/cli-tools/antigravity-mitm/route.ts](src/app/api/cli-tools/antigravity-mitm/route.ts)
- [src/lib/oauth/providers/zed-hosted.ts](src/lib/oauth/providers/zed-hosted.ts)
- [src/mitm/manager.stub.ts](src/mitm/manager.stub.ts)
- [src/mitm/systemCommands.ts](src/mitm/systemCommands.ts)
- [tests/security/test-cli-runtime.sh](tests/security/test-cli-runtime.sh)
- [tests/unit/11024-n-instance-scale-out-docs.test.ts](tests/unit/11024-n-instance-scale-out-docs.test.ts)
- [tests/unit/14773-chatgpt-web-bridge-failure-reason.test.ts](tests/unit/14773-chatgpt-web-bridge-failure-reason.test.ts)
- [tests/unit/artifact-identity.test.ts](tests/unit/artifact-identity.test.ts)
- [tests/unit/build-bundler-default-turbopack.test.ts](tests/unit/build-bundler-default-turbopack.test.ts)
- [tests/unit/build-next-isolated-windows-home-2402.test.ts](tests/unit/build-next-isolated-windows-home-2402.test.ts)
- [tests/unit/build-next-isolated.test.ts](tests/unit/build-next-isolated.test.ts)
- [tests/unit/build/assemble-standalone.test.ts](tests/unit/build/assemble-standalone.test.ts)
- [tests/unit/build/backend-only-smoke-workflows.test.ts](tests/unit/build/backend-only-smoke-workflows.test.ts)
- [tests/unit/build/bun-runtime-native-addon.test.mjs](tests/unit/build/bun-runtime-native-addon.test.mjs)
- [tests/unit/build/contributor-build-script.test.mjs](tests/unit/build/contributor-build-script.test.mjs)
- [tests/unit/build/resolve-next-build-bundler-flag.test.mjs](tests/unit/build/resolve-next-build-bundler-flag.test.mjs)
- [tests/unit/bun-support.test.ts](tests/unit/bun-support.test.ts)
- [tests/unit/cdp-proxy-fail-closed-no-token-14486.test.ts](tests/unit/cdp-proxy-fail-closed-no-token-14486.test.ts)
- [tests/unit/chat-admission-byte-healthy-headroom.test.ts](tests/unit/chat-admission-byte-healthy-headroom.test.ts)
- [tests/unit/chatgpt-web-cdp-reconnect.test.ts](tests/unit/chatgpt-web-cdp-reconnect.test.ts)
- [tests/unit/chatgpt-web-codex-cdp-token-header-14486.test.ts](tests/unit/chatgpt-web-codex-cdp-token-header-14486.test.ts)
- [tests/unit/chatgpt-web-codex.test.ts](tests/unit/chatgpt-web-codex.test.ts)
- [tests/unit/chatgpt-web-connector-markup.test.ts](tests/unit/chatgpt-web-connector-markup.test.ts)
- [tests/unit/cli-mitm-schema.test.ts](tests/unit/cli-mitm-schema.test.ts)
- [tests/unit/cli-opt-in-error-stack.test.ts](tests/unit/cli-opt-in-error-stack.test.ts)
- [tests/unit/combo-context-relay.test.ts](tests/unit/combo-context-relay.test.ts)
- [tests/unit/combo-routing-engine.test.ts](tests/unit/combo-routing-engine.test.ts)
- [tests/unit/combo-strategies.test.ts](tests/unit/combo-strategies.test.ts)
- [tests/unit/context-handoff.test.ts](tests/unit/context-handoff.test.ts)
- [tests/unit/docker-build-memory-budget.test.ts](tests/unit/docker-build-memory-budget.test.ts)
- [tests/unit/docker-compose-cli-guidance-14638.test.ts](tests/unit/docker-compose-cli-guidance-14638.test.ts)
- [tests/unit/dockerfile-cli-runtime-flavors.test.ts](tests/unit/dockerfile-cli-runtime-flavors.test.ts)
- [tests/unit/dockerfile-npm-bundled-cve-patch.test.ts](tests/unit/dockerfile-npm-bundled-cve-patch.test.ts)
- [tests/unit/dockerfile-runner-cli-qodercli-9292.test.ts](tests/unit/dockerfile-runner-cli-qodercli-9292.test.ts)
- [tests/unit/dockerignore-docs-coverage.test.ts](tests/unit/dockerignore-docs-coverage.test.ts)
- [tests/unit/electron-packaging.test.ts](tests/unit/electron-packaging.test.ts)
- [tests/unit/encryption.spec.ts](tests/unit/encryption.spec.ts)
- [tests/unit/glm-provider-model-import-route.test.ts](tests/unit/glm-provider-model-import-route.test.ts)
- [tests/unit/h2c-upgrade-guard.test.ts](tests/unit/h2c-upgrade-guard.test.ts)
- [tests/unit/issue-16538-optional-browser-import.test.ts](tests/unit/issue-16538-optional-browser-import.test.ts)
- [tests/unit/main-server-keepalive-timeout-7003.test.ts](tests/unit/main-server-keepalive-timeout-7003.test.ts)
- [tests/unit/main-server-timeouts-parity.test.ts](tests/unit/main-server-timeouts-parity.test.ts)
- [tests/unit/mitm-manager-stub.test.ts](tests/unit/mitm-manager-stub.test.ts)
- [tests/unit/mitm-systemCommands-no-sudo.test.ts](tests/unit/mitm-systemCommands-no-sudo.test.ts)
- [tests/unit/model-output-cap-synced-fallthrough-6714.test.ts](tests/unit/model-output-cap-synced-fallthrough-6714.test.ts)
- [tests/unit/next-config.test.ts](tests/unit/next-config.test.ts)
- [tests/unit/pack-artifact-entrypoint-closures.test.ts](tests/unit/pack-artifact-entrypoint-closures.test.ts)
- [tests/unit/pack-artifact-policy.test.ts](tests/unit/pack-artifact-policy.test.ts)
- [tests/unit/reasoning-min-budget-floor.test.ts](tests/unit/reasoning-min-budget-floor.test.ts)
- [tests/unit/reasoning-probe-truncated-response-10281.test.ts](tests/unit/reasoning-probe-truncated-response-10281.test.ts)
- [tests/unit/reasoning-token-buffer-6274.test.ts](tests/unit/reasoning-token-buffer-6274.test.ts)
- [tests/unit/reasoning-token-buffer-9507.test.ts](tests/unit/reasoning-token-buffer-9507.test.ts)
- [tests/unit/repro-6524.test.ts](tests/unit/repro-6524.test.ts)
- [tests/unit/run-next-playwright.test.ts](tests/unit/run-next-playwright.test.ts)
- [tests/unit/small-vps-docs.test.ts](tests/unit/small-vps-docs.test.ts)
- [tests/unit/standalone-server-ws-keepalive-timeout-7003.test.ts](tests/unit/standalone-server-ws-keepalive-timeout-7003.test.ts)
- [tests/unit/standalone-server-ws-shutdown-owner.test.ts](tests/unit/standalone-server-ws-shutdown-owner.test.ts)
- [tests/unit/t23-t24-fallback-resilience.test.ts](tests/unit/t23-t24-fallback-resilience.test.ts)
- [tests/unit/universal-handoff.test.ts](tests/unit/universal-handoff.test.ts)
- [tests/unit/with-chat-admission-10786.test.ts](tests/unit/with-chat-admission-10786.test.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page details the build and packaging processes for OmniRoute, covering how the application is assembled into various deployable artifacts. It explains the role of `next.config.mjs` in the Next.js build, the standalone assembly process, artifact policies, npm packaging, Docker images (both Node.js and Bun-based), and deployment considerations for Helm and Kubernetes.

## Next.js Configuration (`next.config.mjs`)

The `next.config.mjs` file is the central configuration for the Next.js application, influencing both development and production builds. It defines how the frontend and backend components are bundled, optimized, and served.

Key aspects configured in `next.config.mjs` include:

*   **Internationalization (i18n)**: Integration with `next-intl` for multi-language support [next.config.mjs:1-1]().
*   **MDX Support**: Uses `fumadocs-mdx/next` for documentation pages [next.config.mjs:2-2]().
*   **Build Output Directory**: The `distDir` variable specifies the output directory for the Next.js build, defaulting to `.build/next` [next.config.mjs:21-22]().
*   **Content Security Policy (CSP)**: Defines `contentSecurityPolicy` and `securityHeaders` to enhance application security, including directives for script sources, frame ancestors, and transport security [next.config.mjs:27-72]().
*   **Minimal Build Profile**: The `OMNIROUTE_BUILD_PROFILE=minimal` environment variable triggers a "minimal" build, which physically removes optional privileged modules (like MITM cert installation, Zed keychain import, Cloud Sync, and 9router installer) by aliasing them to feature-disabled stubs [next.config.mjs:74-93](). This creates a more secure artifact, `omniroute-secure` [next.config.mjs:74-78]().
*   **Dashboard Embed Mode**: Configures whether the dashboard can be embedded, controlled by `DASHBOARD_ALLOW_EMBED` [next.config.mjs:81-84]().
*   **Base Path and Asset Prefix**: `basePath` and `assetPrefix` are normalized using `normalizeBasePath` to support subpath deployments behind reverse proxies (e.g., `/omniroute/`) [next.config.mjs:112-119]().
*   **Environment Variables**: Exposes certain environment variables to the client-side bundle, such as `NEXT_PUBLIC_OMNIROUTE_BASE_PATH` and `NEXT_PUBLIC_SW_BUILD_ID` for PWA service worker updates [next.config.mjs:123-132]().
*   **Turbopack Aliases**: Configures aliases for Turbopack, allowing specific modules to be replaced with stubs under certain conditions. For example, `better-sqlite3` is aliased to a stub when `OMNIROUTE_BETTER_SQLITE3_STUB=1` [next.config.mjs:135-145](), and `@/mitm/manager` is aliased when `OMNIROUTE_MITM_STUB=1` [tests/unit/next-config.test.ts:166-167](). This is crucial for Docker builds where the MITM stack might not be runnable [next.config.mjs:138-145]().
*   **Server External Packages**: Specifies packages that should not be bundled by Next.js and instead resolved at runtime. This includes native modules like `better-sqlite3`, `sqlite-vec`, and Node.js built-in modules like `fs`, `path`, `child_process`, `crypto`, `net`, and `tls` [tests/unit/next-config.test.ts:125-141]().
*   **Output File Tracing**: Defines `outputFileTracingIncludes` and `outputFileTracingExcludes` to control which files are included or excluded in the standalone build, ensuring necessary assets like `sql-wasm.wasm` are present and development-only files are omitted [tests/unit/next-config.test.ts:81-123]().

```mermaid
graph TD
    A["next.config.mjs"] --> B{"Environment Variables"}
    B -- "OMNIROUTE_BUILD_PROFILE=minimal" --> C["Minimal Build Aliases"]
    B -- "OMNIROUTE_BASE_PATH" --> D["Base Path & Asset Prefix"]
    B -- "OMNIROUTE_MITM_STUB=1" --> E["MITM Manager Stub Alias"]
    B -- "OMNIROUTE_BETTER_SQLITE3_STUB=1" --> F["better-sqlite3 Stub Alias"]
    A --> G["i18n Plugin"]
    A --> H["MDX Plugin"]
    A --> I["Security Headers & CSP"]
    A --> J["distDir Configuration"]
    A --> K["Server External Packages"]
    A --> L["Output File Tracing"]
    C --> M["Reduced Bundle Size"]
    E --> N["MITM Feature Disabled"]
    F --> O["SQLite Stubbed"]
    D --> P["Subpath Deployment Support"]
    K --> Q["Runtime Resolution of Native Modules"]
    L --> R["Optimized Standalone Bundle"]
```
Title: `next.config.mjs` Configuration Flow
Sources:
- [next.config.mjs:1-1]()
- [next.config.mjs:2-2]()
- [next.config.mjs:21-22]()
- [next.config.mjs:27-72]()
- [next.config.mjs:74-93]()
- [next.config.mjs:81-84]()
- [next.config.mjs:112-119]()
- [next.config.mjs:123-132]()
- [next.config.mjs:135-145]()
- [tests/unit/next-config.test.ts:166-167]()
- [tests/unit/next-config.test.ts:125-141]()
- [tests/unit/next-config.test.ts:81-123]()

## Standalone Assembly

The standalone assembly process is responsible for creating a self-contained, shippable bundle of the OmniRoute application. This process is orchestrated by `scripts/build/assembleStandalone.mjs` and `scripts/build/build-next-isolated.mjs`.

The `npm run build` command triggers the following sequence:
1.  **Next.js Build**: `next build` is executed, which compiles the Next.js application and outputs it to the `distDir` (e.g., `.build/next/standalone`) [CONTRIBUTING.md:101-101](). This step can use either Webpack or Turbopack, with Turbopack being the default [scripts/build/build-next-isolated.mjs:140-149]().
2.  **Standalone Assembly**: The `assembleStandalone()` function then copies the Next.js output, along with static assets, public files, and native modules, into the final `dist/` directory [CONTRIBUTING.md:103-104]().

The `assembleStandalone.mjs` script defines a `NATIVE_ASSET_ENTRIES` array, which is the single source of truth for native assets and extra modules/sidecars that need to be copied into the standalone bundle [scripts/build/assembleStandalone.mjs:70-79](). This includes:
*   `better-sqlite3` native binaries [scripts/build/assembleStandalone.mjs:81-90]().
*   `onnxruntime-node` native binaries (e.g., `libonnxruntime.so.1`) for LLMLingua inference [scripts/build/assembleStandalone.mjs:91-103]().
*   `wreq-js` native bindings [scripts/build/assembleStandalone.mjs:53-53]().
*   `sqlite-vec` native binaries [scripts/build/assembleStandalone.mjs:31-32]().

The assembly process also handles:
*   Copying `public/` assets [scripts/build/assembleStandalone.mjs:10-13]().
*   Copying `src/lib/db/migrations` [scripts/build/assembleStandalone.mjs:19-19]().
*   Including various development and runtime support scripts like `standalone-server-ws.mjs` and `healthcheck.mjs` [scripts/build/assembleStandalone.mjs:22-29]().

For contributor builds (`npm run build:contributor`), the process temporarily stubs dashboard UI files and focuses on backend/API-only compilation, restoring original files afterward. This is faster but not a replacement for a full release build [CONTRIBUTING.md:110-114]().

```mermaid
graph TD
    A["npm run build"] --> B["next build"]
    B --> C["Next.js Output: .build/next/standalone"]
    C --> D["assembleStandalone.mjs"]
    D -- "Copies" --> E["Static Assets: public/"]
    D -- "Copies" --> F["Native Assets: node_modules/better-sqlite3/build"]
    D -- "Copies" --> G["Native Assets: node_modules/onnxruntime-node/bin"]
    D -- "Copies" --> H["Extra Modules: wreq-js, sqlite-vec"]
    D -- "Copies" --> I["DB Migrations: src/lib/db/migrations"]
    D -- "Copies" --> J["Runtime Scripts: server-ws.mjs, healthcheck.mjs"]
    D --> K["Final Shippable Bundle: dist/"]
```
Title: Standalone Assembly Process
Sources:
- [scripts/build/assembleStandalone.mjs:70-79]()
- [scripts/build/assembleStandalone.mjs:81-90]()
- [scripts/build/assembleStandalone.mjs:91-103]()
- [scripts/build/assembleStandalone.mjs:53-53]()
- [scripts/build/assembleStandalone.mjs:31-32]()
- [scripts/build/assembleStandalone.mjs:10-13]()
- [scripts/build/assembleStandalone.mjs:19-19]()
- [scripts/build/assembleStandalone.mjs:22-29]()
- [CONTRIBUTING.md:101-101]()
- [CONTRIBUTING.md:103-104]()
- [scripts/build/build-next-isolated.mjs:140-149]()
- [CONTRIBUTING.md:110-114]()

## Pack Artifact Policy

The `scripts/build/pack-artifact-policy.ts` file defines strict rules for what gets included in the final npm package artifact. This policy ensures that only necessary files are shipped, keeping the package size small and preventing the inclusion of development-only files, test suites, or sensitive information.

Key policies include:
*   **Staging Forbidden Directories**: A list of directories that are explicitly excluded from the staged `dist/` tree, such as `coverage`, `electron`, `logs`, `scripts/scratch`, and `tests` [scripts/build/pack-artifact-policy.ts:11-23]().
*   **Staging Forbidden Files**: Specific files like `audit-report.json` and `package-lock.json` are also excluded [scripts/build/pack-artifact-policy.ts:25-25]().
*   **`APP_STAGING_REMOVAL_PATHS`**: Combines forbidden directories and files, and specifically excludes large files like the `onnxruntime-node` CUDA provider binary to prevent the npm tarball from exceeding registry limits [scripts/build/pack-artifact-policy.ts:27-34]().
*   **`APP_STAGING_ALLOWED_EXACT_PATHS`**: A whitelist of exact file paths that *must* be included, even if they might otherwise be caught by a broader exclusion rule. This includes `.env.example`, `BUILD_SHA`, `docs/openapi.yaml`, and various runtime scripts and configuration files [scripts/build/pack-artifact-policy.ts:36-86]().
*   **`APP_STAGING_ALLOWED_PATH_PREFIXES`**: A whitelist of directory prefixes that are allowed, such as `.build/next/`, `node_modules/`, `public/`, and `src/lib/db/migrations/` [scripts/build/pack-artifact-policy.ts:88-100]().
*   **`PACK_ARTIFACT_ALLOWED_EXACT_PATHS` and `PACK_ARTIFACT_ALLOWED_PATH_PREFIXES`**: These are derived from the `APP_STAGING` lists but prefixed with `dist/`, reflecting the final layout of the npm package [scripts/build/pack-artifact-policy.ts:113-119]().
*   **`PACK_ARTIFACT_ROOT_ALLOWED_EXACT_PATHS`**: Specifies files allowed directly in the root of the npm package, such as `LICENSE`, `README.md`, `bin/omniroute.mjs`, and CLI utility scripts [scripts/build/pack-artifact-policy.ts:126-155]().

This policy is critical for maintaining the integrity and efficiency of the published npm package. Unit tests like `tests/unit/pack-artifact-policy.test.ts` validate that these policies are correctly applied, catching regressions where unwanted files might be included or essential files are accidentally excluded [tests/unit/pack-artifact-policy.test.ts:18-31]().

```mermaid
graph TD
    A["Source Code & Build Artifacts"] --> B{"pack-artifact-policy.ts"}
    B -- "Defines" --> C["STAGING_FORBIDDEN_DIRECTORIES"]
    B -- "Defines" --> D["STAGING_FORBIDDEN_FILES"]
    B -- "Defines" --> E["APP_STAGING_REMOVAL_PATHS"]
    B -- "Defines" --> F["APP_STAGING_ALLOWED_EXACT_PATHS"]
    B -- "Defines" --> G["APP_STAGING_ALLOWED_PATH_PREFIXES"]
    B -- "Derives" --> H["PACK_ARTIFACT_ALLOWED_EXACT_PATHS"]
    B -- "Derives" --> I["PACK_ARTIFACT_ALLOWED_PATH_PREFIXES"]
    B -- "Defines" --> J["PACK_ARTIFACT_ROOT_ALLOWED_EXACT_PATHS"]
    A -- "Filtered by" --> E
    A -- "Filtered by" --> F
    A -- "Filtered by" --> G
    A -- "Filtered by" --> H
    A -- "Filtered by" --> I
    A -- "Filtered by" --> J
    K["Final npm Package Artifact"] <-- "Result of Filtering"
```
Title: Pack Artifact Policy Flow
Sources:
- [scripts/build/pack-artifact-policy.ts:11-23]()
- [scripts/build/pack-artifact-policy.ts:25-25]()
- [scripts/build/pack-artifact-policy.ts:27-34]()
- [scripts/build/pack-artifact-policy.ts:36-86]()
- [scripts/build/pack-artifact-policy.ts:88-100]()
- [scripts/build/pack-artifact-policy.ts:113-119]()
- [scripts/build/pack-artifact-policy.ts:126-155]()
- [tests/unit/pack-artifact-policy.test.ts:18-31]()

## npm Bin Packaging

OmniRoute is distributed as an npm package, providing a command-line interface (CLI) executable via `npm bin`. The primary entry point for the CLI is `bin/omniroute.mjs`.

The `bin/omniroute.mjs` script handles several critical functions:
*   **Fast-path Version Check**: For bare `--version` or `-V` arguments, it quickly prints the package version and exits, avoiding the overhead of loading the full CLI environment [bin/omniroute.mjs:60-64]().
*   **Node.js Runtime Support Check**: Before loading heavy dependencies, it verifies that the current Node.js runtime is supported, providing actionable error messages if not [bin/omniroute.mjs:77-92]().
*   **Stdout Redirection for Data Output**: For commands like `--mcp` (MCP server over stdio) or `deploy` (Kubernetes YAML output), `console.log` and `console.warn` are redirected to `process.stderr` to prevent corruption of the data stream [bin/omniroute.mjs:106-113]().
*   **`tsx` and Polyfill Imports**: It registers `tsx/esm` to enable dynamic imports of `.ts` source files and imports `open-sse/utils/setupPolyfill.ts` for necessary polyfills [bin/omniroute.mjs:115-119]().
*   **Alias Resolver**: Registers an ESM resolve hook to map `@/...` specifiers to absolute file URLs, addressing issues when OmniRoute is installed globally [bin/omniroute.mjs:121-128]().
*   **Data Directory Management**: Ensures the private data directory exists and handles secret provisioning [bin/omniroute.mjs:41-45]().

The `package.json` `bin` field points to `bin/omniroute.mjs`, making it directly executable after `npm install -g omniroute` or `npx omniroute` [bin/omniroute.mjs:1-1]().

The `scripts/build/pack-artifact-policy.ts` ensures that `bin/omniroute.mjs` and other necessary CLI-related files (like `bin/aliasResolver.mjs`, `bin/mcp-server.mjs`, `bin/nodeRuntimeSupport.mjs`, and various operator tools) are included in the final npm package [scripts/build/pack-artifact-policy.ts:134-152]().

```mermaid
graph TD
    A["User runs omniroute command via npm bin"] --> B["bin/omniroute.mjs"]
    B -- "Fast-path" --> C{"--version / -V?"}
    C -- "Yes" --> D["Print version & Exit"]
    C -- "No" --> E{"Node.js Runtime Check"}
    E -- "Incompatible" --> F["Error & Exit"]
    E -- "Compatible" --> G{"Command is --mcp or deploy?"}
    G -- "Yes" --> H["Redirect console.log/warn to stderr"]
    G -- "No" --> I["Continue with normal console"]
    H --> J["Load tsx/esm & Polyfills"]
    I --> J
    J --> K["Register Alias Resolver"]
    K --> L["Ensure Data Dir & Migrate Env"]
    L --> M["Load Commander & Execute Command"]
```
Title: npm Bin Execution Flow
Sources:
- [bin/omniroute.mjs:60-64]()
- [bin/omniroute.mjs:77-92]()
- [bin/omniroute.mjs:106-113]()
- [bin/omniroute.mjs:115-119]()
- [bin/omniroute.mjs:121-128]()
- [bin/omniroute.mjs:41-45]()
- [bin/omniroute.mjs:1-1]()
- [scripts/build/pack-artifact-policy.ts:134-152]()

## Docker/Dockerfile.bun Images

OmniRoute provides Docker images for various deployment scenarios, built using both Node.js (`Dockerfile`) and Bun (`Dockerfile.bun`). These Dockerfiles define multi-stage builds to create optimized and secure images.

### Dockerfile (Node.js)

The main `Dockerfile` uses a Node.js base image and follows a multi-stage build process:

1.  **`base` stage**:
    *   Starts with `node:26.12.1-trixie-slim` [Dockerfile:7-7]().
    *   Configures APT and NPM mirrors for build reproducibility and network flexibility [Dockerfile:26-28]().
    *   Installs runtime dependencies like `libsecret-1-0` and `ca-certificates` [Dockerfile:40-43]().
    *   Applies CVE patches to npm's bundled dependencies by overlaying patched versions, addressing scanner warnings without upgrading npm itself [Dockerfile:71-85](). This is crucial because the application shells out to npm at runtime [Dockerfile:60-64]().

2.  **`builder` stage**:
    *   Extends from `base` [Dockerfile:88-88]().
    *   Disables Next.js telemetry during the build [Dockerfile:91-95]().
    *   Installs build tools like `python3`, `make`, and `g++` for native module compilation [Dockerfile:99-103]().
    *   Copies `package.json` and workspace manifests (`open-sse/package.json`) to ensure `npm ci` installs all dependencies, including workspace-only ones [Dockerfile:105-110]().
    *   Runs `npm ci` with legacy peer dependencies and ignores broad postinstall scripts for security [Dockerfile:115-116]().

The `docs/guides/DOCKER_GUIDE.md` provides comprehensive guidance on running OmniRoute in Docker, including:
*   Quick run commands [docs/guides/DOCKER_GUIDE.md:40-48]().
*   Using environment files [docs/guides/DOCKER_GUIDE.md:51-64]().
*   Docker Compose configurations with various profiles (`base`, `cli`, `host`, `cliproxyapi`, `web`) to include different tools and capabilities [docs/guides/DOCKER_GUIDE.md:67-97]().
*   Recommendations for configuring host CLI tools when OmniRoute runs in Docker, including bind-mounting config directories [docs/guides/DOCKER_GUIDE.md:100-147]().

### Dockerfile.bun (Bun Native)

The `Dockerfile.bun` provides an alternative image built on the Bun runtime, offering potentially faster startup and lower memory usage. It features multiple builder and runner stages (`runner-base`, `runner-web`), handles native bindings, and includes built-in health checks.

```mermaid
graph TD
    subgraph "Node.js Dockerfile"
        N1["FROM node:26.12.1-trixie-slim AS base"] --> N2["Install runtime deps & CVE patches"]
        N2 --> N3["FROM base AS builder"]
        N3 --> N4["Install build tools"]
        N4 --> N5["npm ci --ignore-scripts"]
        N5 --> N6["next build"]
        N6 --> N7["FROM base AS runner"]
        N7 --> N8["Copy standalone build"]
        N8 --> N9["Set ENV, Entrypoint, Healthcheck"]
    end

    subgraph "Bun Dockerfile.bun"
        B1["FROM oven/bun AS base"] --> B2["Install build essentials & runtime deps"]
        B2 --> B3["FROM base AS builder"]
        B3 --> B4["bun install"]
        B4 --> B5["Smoke checks: wreq-js, bun:sqlite"]
        B5 --> B6["bun run build"]
        B6 --> B7["FROM oven/bun AS runner-base"]
        B7 --> B8["Install runtime deps, remove better-sqlite3"]
        B8 --> B9["Copy standalone build"]
        B9 --> B10["Set ENV, Entrypoint, Healthcheck"]
    end

    N9 --> D["Docker Deployment"]
    B10 --> D
```
Title: Docker Image Build Process (Node.js vs. Bun)
Sources:
- [Dockerfile:7-7]()
- [Dockerfile:26-28]()
- [Dockerfile:40-43]()
- [Dockerfile:71-85]()
- [Dockerfile:60-64]()
- [Dockerfile:88-88]()
- [Dockerfile:91-95]()
- [Dockerfile:99-103]()
- [Dockerfile:105-110]()
- [Dockerfile:115-116]()
- [docs/guides/DOCKER_GUIDE.md:40-48]()
- [docs/guides/DOCKER_GUIDE.md:51-64]()
- [docs/guides/DOCKER_GUIDE.md:67-97]()
- [docs/guides/DOCKER_GUIDE.md:100-147]()

## Deploy/Helm & Kubernetes Manifests

While specific Helm charts and Kubernetes manifests are maintained as deployment templates, the codebase includes robust infrastructure and configuration integration for Kubernetes environments:

*   **`deploy` CLI command**: The `bin/omniroute.mjs` entry point explicitly handles the `deploy` command, redirecting `stdout` to `stderr` to ensure that Kubernetes YAML or JSON output is clean and uncorrupted by log messages [bin/omniroute.mjs:106-113]().
*   **`OMNIROUTE_BASE_PATH`**: Handled consistently across `next.config.mjs` and Dockerfiles for subpath deployments [next.config.mjs:112-119]().
*   **`BUILD_OMNIROUTE_BASE_PATH` sentinel**: Written during the build and checked at container startup to validate baked-in base path integrity [scripts/build/pack-artifact-policy.ts:37-44]().
*   **Health Checks and Persistent Storage**: Docker images include health check scripts and designate `/app/data` as the storage volume mount point, ensuring proper pod lifecycle and data persistence under Kubernetes orchestration [docker-compose.yml:41-41](), [docker-compose.yml:67-72]().

```mermaid
graph TD
    A["omniroute CLI"] --> B{"deploy command"}
    B -- "Generates" --> C["Kubernetes YAML/JSON"]
    C --> D["kubectl apply -f -"]
    D --> E["Kubernetes Cluster"]
    E --> F["OmniRoute Pods"]
    F -- "Reads" --> G["OMNIROUTE_BASE_PATH"]
    F -- "Uses" --> H["Persistent Volume DATA_DIR"]
    F -- "Monitored by" --> I["Health Checks"]
    J["next.config.mjs"] --> G
    K["Dockerfile / Dockerfile.bun"] --> G
    K --> H
    K --> I
    L["scripts/build/pack-artifact-policy.ts"] --> M["BUILD_OMNIROUTE_BASE_PATH"]
    M --> F
```
Title: Kubernetes Deployment Flow
Sources:
- [bin/omniroute.mjs:106-113]()
- [next.config.mjs:112-119]()
- [scripts/build/pack-artifact-policy.ts:37-44]()
- [docker-compose.yml:41-41]()
- [docker-compose.yml:67-72]()

---

# Page: CI Workflows & Release Train

# CI Workflows & Release Train

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/npm-ci-retry/README.md](.github/actions/npm-ci-retry/README.md)
- [.github/actions/npm-ci-retry/action.yml](.github/actions/npm-ci-retry/action.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dast-smoke.yml](.github/workflows/dast-smoke.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.github/workflows/lock-released-branch.yml](.github/workflows/lock-released-branch.yml)
- [.github/workflows/mutation-redundancy.yml](.github/workflows/mutation-redundancy.yml)
- [.github/workflows/nightly-basepath-build.yml](.github/workflows/nightly-basepath-build.yml)
- [.github/workflows/nightly-compat.yml](.github/workflows/nightly-compat.yml)
- [.github/workflows/nightly-llm-security.yml](.github/workflows/nightly-llm-security.yml)
- [.github/workflows/nightly-mutation.yml](.github/workflows/nightly-mutation.yml)
- [.github/workflows/nightly-property.yml](.github/workflows/nightly-property.yml)
- [.github/workflows/nightly-release-green.yml](.github/workflows/nightly-release-green.yml)
- [.github/workflows/nightly-resilience.yml](.github/workflows/nightly-resilience.yml)
- [.github/workflows/nightly-schemathesis.yml](.github/workflows/nightly-schemathesis.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/radar-export.yml](.github/workflows/radar-export.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.trivyignore](.trivyignore)
- [config/quality/gate-manifest.json](config/quality/gate-manifest.json)
- [docs/architecture/QUALITY_GATES.md](docs/architecture/QUALITY_GATES.md)
- [scripts/build/afterpack-copy-node-modules.mjs](scripts/build/afterpack-copy-node-modules.mjs)
- [scripts/check/check-ts7-diagnostics-ratchet.mjs](scripts/check/check-ts7-diagnostics-ratchet.mjs)
- [scripts/check/check-workflows.mjs](scripts/check/check-workflows.mjs)
- [scripts/check/lib/provenanceRunner.mjs](scripts/check/lib/provenanceRunner.mjs)
- [scripts/ci/blacksmith-budget.mjs](scripts/ci/blacksmith-budget.mjs)
- [scripts/ci/docker-image-complete.mjs](scripts/ci/docker-image-complete.mjs)
- [scripts/ci/install-workflow-scanners.sh](scripts/ci/install-workflow-scanners.sh)
- [scripts/ci/release-green-result.mjs](scripts/ci/release-green-result.mjs)
- [scripts/ci/release-green-suite.mjs](scripts/ci/release-green-suite.mjs)
- [scripts/ci/verify-ci-install.mjs](scripts/ci/verify-ci-install.mjs)
- [scripts/dev/smoke-electron-packaged.mjs](scripts/dev/smoke-electron-packaged.mjs)
- [scripts/quality/measure-boundary.mjs](scripts/quality/measure-boundary.mjs)
- [scripts/quality/validate-release-green.mjs](scripts/quality/validate-release-green.mjs)
- [scripts/release/radar-export.mjs](scripts/release/radar-export.mjs)
- [src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/phase1d.test.tsx](src/app/(dashboard)/dashboard/providers/[id]/components/__tests__/phase1d.test.tsx)
- [tests/integration/_providerJourneyHarness.ts](tests/integration/_providerJourneyHarness.ts)
- [tests/unit/blacksmith-budget.test.ts](tests/unit/blacksmith-budget.test.ts)
- [tests/unit/build/a11y-nightly-prebuilt-artifact.test.ts](tests/unit/build/a11y-nightly-prebuilt-artifact.test.ts)
- [tests/unit/build/check-boundary-ratchet.test.ts](tests/unit/build/check-boundary-ratchet.test.ts)
- [tests/unit/build/check-ts7-diagnostics-ratchet.test.ts](tests/unit/build/check-ts7-diagnostics-ratchet.test.ts)
- [tests/unit/build/check-workflows.test.ts](tests/unit/build/check-workflows.test.ts)
- [tests/unit/build/ci-toolchain-parity.test.ts](tests/unit/build/ci-toolchain-parity.test.ts)
- [tests/unit/build/docker-image-complete.test.mjs](tests/unit/build/docker-image-complete.test.mjs)
- [tests/unit/build/docker-publish-multiarch.test.mjs](tests/unit/build/docker-publish-multiarch.test.mjs)
- [tests/unit/build/docker-published-image-smoke-11835.test.ts](tests/unit/build/docker-published-image-smoke-11835.test.ts)
- [tests/unit/build/hosted-lane-concurrency.test.ts](tests/unit/build/hosted-lane-concurrency.test.ts)
- [tests/unit/build/llm-security-nightly-promptfoo-pin.test.ts](tests/unit/build/llm-security-nightly-promptfoo-pin.test.ts)
- [tests/unit/build/nightly-basepath-build-workflow.test.ts](tests/unit/build/nightly-basepath-build-workflow.test.ts)
- [tests/unit/build/npm-ci-retry-composite.test.ts](tests/unit/build/npm-ci-retry-composite.test.ts)
- [tests/unit/build/release-green-complexity-outcomes.test.ts](tests/unit/build/release-green-complexity-outcomes.test.ts)
- [tests/unit/build/release-green-hosted-suites.test.ts](tests/unit/build/release-green-hosted-suites.test.ts)
- [tests/unit/build/release-green-suite-provenance.test.mjs](tests/unit/build/release-green-suite-provenance.test.mjs)
- [tests/unit/build/release-green-workflow-evidence.test.ts](tests/unit/build/release-green-workflow-evidence.test.ts)
- [tests/unit/build/release-green-workflow-verdict.test.ts](tests/unit/build/release-green-workflow-verdict.test.ts)
- [tests/unit/build/verify-ci-install.test.mjs](tests/unit/build/verify-ci-install.test.mjs)
- [tests/unit/check-workflows-provenance-runner.test.ts](tests/unit/check-workflows-provenance-runner.test.ts)
- [tests/unit/cli-env-quality-docs-mirrors.test.ts](tests/unit/cli-env-quality-docs-mirrors.test.ts)
- [tests/unit/docker-publish-amd64-runner-selector.test.ts](tests/unit/docker-publish-amd64-runner-selector.test.ts)
- [tests/unit/docker-publish-build-heap-14325.test.ts](tests/unit/docker-publish-build-heap-14325.test.ts)
- [tests/unit/docker-publish-runner-preflight-14560.test.ts](tests/unit/docker-publish-runner-preflight-14560.test.ts)
- [tests/unit/docs/remote-token-privilege-locales.test.ts](tests/unit/docs/remote-token-privilege-locales.test.ts)
- [tests/unit/electron-smoke-script.test.ts](tests/unit/electron-smoke-script.test.ts)
- [tests/unit/measure-boundary.test.ts](tests/unit/measure-boundary.test.ts)
- [tests/unit/nightly-compat-node26-webpack-8090.test.ts](tests/unit/nightly-compat-node26-webpack-8090.test.ts)
- [tests/unit/quality-rail-gate-membership.test.ts](tests/unit/quality-rail-gate-membership.test.ts)
- [tests/unit/radar-export.test.mjs](tests/unit/radar-export.test.mjs)
- [tests/unit/release-green-scanner-setup.test.mjs](tests/unit/release-green-scanner-setup.test.mjs)
- [tests/unit/ui/connection-row-proxy-name-7643.test.tsx](tests/unit/ui/connection-row-proxy-name-7643.test.tsx)
- [tests/unit/upstream-error-call-log-16558.test.ts](tests/unit/upstream-error-call-log-16558.test.ts)
- [tests/unit/validate-release-green.test.ts](tests/unit/validate-release-green.test.ts)
- [tests/unit/workflow-audit-execution.test.mjs](tests/unit/workflow-audit-execution.test.mjs)
- [tests/unit/workflow-scanner-installer.test.mjs](tests/unit/workflow-scanner-installer.test.mjs)

</details>



## Purpose and scope

This page describes the visible implementation of OmniRoute’s CI and release workflows: change classification in `ci.yml` and `quality.yml`, candidate admission policy, CodeQL and scheduled security/resilience checks, Release-Green validation, and Docker, npm, and Electron publishing. The available workflow excerpts cover only parts of several files, so descriptions below are limited to behavior shown in those excerpts. [`.github/workflows/ci.yml:1-139`]() [`.github/workflows/quality.yml:1-135`]() [`.github/workflows/codeql.yml:1-32`]() [`.github/workflows/nightly-release-green.yml:1-151`]() [docs/architecture/QUALITY_GATES.md:18-46]()

Sources: [`.github/workflows/ci.yml:1-139`]() [`.github/workflows/quality.yml:1-135`]() [`.github/workflows/codeql.yml:1-32`]() [`.github/workflows/nightly-release-green.yml:1-151`]() [docs/architecture/QUALITY_GATES.md:18-46]()

## CI workflows overview

The core workflows, `CI` and `Quality Gates`, run for pull requests targeting `main` or `release/**`, merge-group checks, and manual dispatch. On pushes, both run on `main`; release-branch pushes are instead covered by Release-Green. The workflows classify PR changes before selecting path-sensitive jobs, and the quality-gate reference describes stable verdict checks named `Gate / CI` and `Gate / Quality`. [`.github/workflows/ci.yml:3-19`]() [`.github/workflows/quality.yml:3-14`]() [docs/architecture/QUALITY_GATES.md:20-34]()

Sources: [`.github/workflows/ci.yml:3-19`]() [`.github/workflows/quality.yml:3-14`]() [docs/architecture/QUALITY_GATES.md:20-34]()

### Core CI workflow (`ci.yml`)

`ci.yml` is triggered by pushes to `main`, pull requests into `main` or `release/**`, merge-group `checks_requested` events, and manual dispatch. Its global environment sets `OMNIROUTE_SKIP_SYSTEM_TRUST=1` so CI does not mutate the runner’s OS trust store, and defines Node-version variables for its jobs. [`.github/workflows/ci.yml:3-19`]() [`.github/workflows/ci.yml:29-40`]()

The concurrency group normally combines the workflow name and ref, with `cancel-in-progress: true`. A Mergify queue-draft description edit from the official bot on a same-repository merge-queue branch gets a run-specific group instead, preventing that edit’s run from cancelling the candidate’s real run. The `changes` job itself skips this special edit event. [`.github/workflows/ci.yml:21-27`]() [`.github/workflows/ci.yml:41-45`]()

Sources: [`.github/workflows/ci.yml:3-45`]()

#### Change classification

The `changes` job checks out full history without persisting credentials, sets up Node, and validates both the gate inventory (`npm run check:gate-manifest`) and recurring free-catalog evidence (`npm run check:free-catalog-evidence`). For pull requests, it writes the base-to-head changed-file list and passes it to `scripts/quality/classify-pr-changes.mjs`. The resulting outputs include `code`, `docs`, `i18n`, `workflow`, `testsOnly`, and `domains`; the workflow comments that `domains` is exposed but not yet consumed by a job. [`.github/workflows/ci.yml:41-79`]() [`.github/workflows/ci.yml:93-115`]()

For non-PR events, the classifier step sets the code, docs, i18n, and workflow lanes to `true`, `testsOnly` to `false`, and emits the full listed domain set. On PR events, a separate step rejects a PR that targets its own head branch by invoking `scripts/check/check-pr-self-target.mjs`. The job also publishes a `queueCandidate` output only when the PR is a draft from the identified Mergify bot, uses the expected merge-queue branch prefix, and both head and base repositories match the event repository. [`.github/workflows/ci.yml:47-64`]() [`.github/workflows/ci.yml:81-91`]() [`.github/workflows/ci.yml:93-115`]()

**Change classification: event and file flow**

```mermaid
flowchart TD
    Event["GitHub event"] --> Changes["ci.yml: changes"]
    Changes --> Inventory["npm run check:gate-manifest"]
    Changes --> Evidence["npm run check:free-catalog-evidence"]
    Changes --> EventType{"pull_request?"}
    EventType -->|"no"| FullLanes["Set code, docs, i18n, workflow true"]
    EventType -->|"yes"| Diff["git diff BASE_SHA HEAD_SHA"]
    Diff --> Classifier["scripts/quality/classify-pr-changes.mjs"]
    Classifier --> Outputs["code, docs, i18n, workflow, testsOnly, domains"]
    Changes --> SelfTarget["scripts/check/check-pr-self-target.mjs"]
    Outputs --> LintCondition["ci.yml: lint job condition"]
```

Sources: [`.github/workflows/ci.yml:41-115`]()

#### Lint job

The `lint` job depends on `changes`. For PRs it is gated on the PR not being a draft—or being a qualified queue candidate—and on the `code` classification being true. Non-PR events run the job. Its shown environment includes CI-only secrets and `DISABLE_SQLITE_AUTO_BACKUP=true`; the workflow notes that some TypeScript gates import modules that open SQLite during module loading. The shown setup checks out full history without persisted credentials and configures Node using `CI_NODE_VERSION`. [`.github/workflows/ci.yml:116-139`]()

Sources: [`.github/workflows/ci.yml:116-139`]()

### Quality Gates workflow (`quality.yml`)

`quality.yml` uses the same event classes as `ci.yml`: pushes to `main`, pull requests into `main` or `release/**`, merge-group checks, and manual dispatch. It also uses the system-trust safeguard and a concurrency group with a separate run group for qualifying Mergify queue-draft edits. [`.github/workflows/quality.yml:3-32`]()

Its `changes` job runs the gate-manifest and free-catalog-evidence checks, then uses the same `scripts/quality/classify-pr-changes.mjs` classifier for PR file changes. For non-PR events, it enables the code, docs, i18n, and workflow lanes and sets `testsOnly=false`. [`.github/workflows/quality.yml:34-82`]()

The shown `docs-gates` job depends on classification. For PRs, it runs when the PR is not a draft or is on a Mergify queue branch, and when the docs or code lane applies. It installs dependencies through the local `npm-ci-retry` action, then runs `npm run check:api-docs-refs` and `npm run check:docs-all`. [`.github/workflows/quality.yml:86-108`]()

The shown `fast-gates` job is restricted to code changes on PRs, with the same draft/queue distinction. It is pinned to `ubuntu-latest`; the workflow comments explain this avoids a measured setup-and-install slowdown on its self-hosted pool. Its SQLite-related gate environment is described in the excerpt, but the remaining job steps are not shown here. [`.github/workflows/quality.yml:110-135`]()

Sources: [`.github/workflows/quality.yml:3-82`]() [`.github/workflows/quality.yml:86-108`]() [`.github/workflows/quality.yml:110-135`]()

### Candidate admission policy

The quality-gate reference defines stable verdict checks named `Gate / CI` and `Gate / Quality`. Its versioned admission policy enumerates upstream jobs as required or advisory. For an applicable required job, only success establishes a pass: missing, cancelled, skipped, pending, or unknown results do not. A valid docs-only or catalog-only classification can make a code lane inapplicable, but draft PRs are not accepted candidates and a `hotfix` label does not waive evidence. [docs/architecture/QUALITY_GATES.md:20-28]()

The reference says ordinary PRs use a fast selection, while `full-code` and `full-code-e2e` lanes run on a Mergify queue draft or a full workflow run. It also states that receipts identify the checked-out SHA, workflow run, and attempt; the CLI rejects an event/check-out SHA mismatch. Tests bind policy membership to the verdict job’s `needs` list so a lane cannot silently disappear from the verdict. The receipts do not certify publication, deployment, or advisory-scanner internals, and enabling the check names in branch rules is a separate administrative action. [docs/architecture/QUALITY_GATES.md:29-46]()

The same reference identifies `config/quality/gate-manifest.json` as the versioned npm-alias and static-scan inventory. `npm run check:gate-manifest` validates script names and exact commands against `package.json`; additions, removals, and command drift fail the local hook and change-classification jobs in CI. The reference distinguishes static-scan profiles from full candidate acceptance: a static scan alone does not certify product tests, coverage, packaging, external checks, or the complete release acceptance set. [docs/architecture/QUALITY_GATES.md:62-82]()

| Admission concept | Meaning |
|---|---|
| Required job | Must succeed when applicable; skipped, pending, cancelled, missing, and unknown results cannot establish PASS. [docs/architecture/QUALITY_GATES.md:20-28]() |
| Advisory job | Reported but does not establish or replace required-job success. [docs/architecture/QUALITY_GATES.md:20-25]() |
| Inapplicable code lane | A valid docs-only or catalog-only classification may make a code lane inapplicable. [docs/architecture/QUALITY_GATES.md:25-28]() |
| Candidate identity | Receipts identify the checked-out SHA, workflow run, and attempt; SHA mismatch is rejected. [docs/architecture/QUALITY_GATES.md:41-43]() |
| Gate inventory | `config/quality/gate-manifest.json` and `npm run check:gate-manifest` detect gate-command drift. [docs/architecture/QUALITY_GATES.md:62-68]() |

**Admission: workflow verdict and evidence flow**

```mermaid
flowchart TD
    PR["Pull request or merge candidate"] --> Classify["ci.yml / quality.yml: changes"]
    Classify --> Applicable["Determine applicable upstream jobs"]
    Applicable --> Jobs["Required and advisory job results"]
    Jobs --> Policy["config/quality/admission-policy.json"]
    Policy --> Verdict["scripts/quality/admission-verdict.mjs"]
    Verdict --> Pass{"Every applicable required job succeeded?"}
    Pass -->|"yes"| Admit["Candidate may pass admission"]
    Pass -->|"no or unknown"| Reject["No PASS established"]
    Jobs --> Receipt["Receipt: SHA, run, attempt"]
```

Sources: [docs/architecture/QUALITY_GATES.md:20-46]() [docs/architecture/QUALITY_GATES.md:62-82]()

### CodeQL

The advanced CodeQL workflow is currently manual-dispatch only. Its header explains that enabling push, pull-request, or schedule triggers requires an owner to switch repository CodeQL settings from Default to Advanced; otherwise the advanced analyze step conflicts with GitHub’s default setup and fails. The workflow notes that the `codeqlAlerts` ratchet continues to use alerts from the default setup while advanced analysis remains manually triggered. [`.github/workflows/codeql.yml:1-10`]()

The `analyze` job runs on `ubuntu-latest` with job-level `security-events: write`, `actions: read`, and `contents: read` permissions. It checks out without persisted credentials, initializes CodeQL for `javascript-typescript` with `security-extended` queries, and runs the analyze action with the JavaScript/TypeScript category. [`.github/workflows/codeql.yml:11-32`]()

Sources: [`.github/workflows/codeql.yml:1-32`]()

### Release-Green validation

Release-Green addresses a coverage gap described by its validator: the full CI gate runs on the release PR into `main`, while PRs into `release/**` receive fast gates. The validator diagnoses the current working tree so maintainers can assess release-branch state independently of waiting for the release PR. It explicitly does not reproduce every workflow, matrix, hosted scanner, or merge-candidate gate; a local PASS is not merge admission. [scripts/quality/validate-release-green.mjs:4-31]()

The validator separates checks into two classes:

| Class | Examples listed by the validator | Effect |
|---|---|---|
| HARD | Typecheck, lint errors, DB rules, public credentials, docs-all, unit, Vitest, integration, optionally package-artifact | A failure is a defect and contributes to exit failure. [scripts/quality/validate-release-green.mjs:14-17]() |
| DRIFT | ESLint warnings, complexity, file size, dead code, type coverage, compression budget, OpenAPI coverage, pricing freshness, workflow lint/zizmor, CodeQL ratchet | Reported as drift; does not change the exit code. [scripts/quality/validate-release-green.mjs:18-24]() |

The script supports `--quick` to skip the slow unit, Vitest, and integration suites; `--with-build` to include the package-artifact check; `--full-ci` to extract selected static gates from `ci.yml`; and `--hermetic` to remove live-test URL and API-key variables from gate environments. Per-gate logs are written under `_artifacts/release-green/`, with log persistence best-effort. [scripts/quality/validate-release-green.mjs:33-51]() [scripts/quality/validate-release-green.mjs:67-77]()

The validator exports helpers including `baselineValue`, `firstFailureLine`, `eslintCounts`, and `parseEslintJson`. `baselineValue` reads the committed quality baseline; `firstFailureLine` filters out clear pass lines and selects a likely failure marker; `eslintCounts` sums error and warning counts. The unit tests exercise these helpers and assert that `computeVerdict` returns release-green when there are no hard failures even if drift exists, while a hard failure makes the verdict non-green. [scripts/quality/validate-release-green.mjs:79-130]() [tests/unit/validate-release-green.test.ts:129-158]()

`nightly-release-green.yml` runs a quick validation for relevant pushes to `release/v*` and `main`, and scheduled full sweeps. Push validation is intended to catch direct pushes and merged combinations; scheduled sweeps run three times daily, with the workflow comment specifying release-branch and main timing. The workflow is explicitly not a required status check and does not touch contributor PRs. [`.github/workflows/nightly-release-green.yml:3-22`]() [`.github/workflows/nightly-release-green.yml:24-44`]()

For scheduled or manually dispatched runs, `resolve-target` resolves a release branch and its commit SHA once. The `suites` job checks out that SHA and runs a hosted matrix of eight unit shards, two integration shards, and one Vitest lane, so all suite jobs use the resolved target even if a push occurs during the sweep. [`.github/workflows/nightly-release-green.yml:68-106`]() [`.github/workflows/nightly-release-green.yml:108-151`]()

**Release-Green: trigger, target, and verdict model**

```mermaid
flowchart TD
    Push["Push to release/v* or main"] --> Quick["nightly-release-green.yml: push quick mode"]
    Schedule["Scheduled run"] --> Resolve["resolve-target: resolve branch and SHA"]
    Dispatch["workflow_dispatch"] --> Resolve
    Resolve --> Suites["Hosted suite matrix: unit-1..unit-8, integration-1..integration-2, vitest"]
    Quick --> Validator["scripts/quality/validate-release-green.mjs"]
    Suites --> Validator
    Validator --> Hard["HARD checks"]
    Validator --> Drift["DRIFT checks"]
    Hard --> Verdict{"Any hard failures?"}
    Verdict -->|"yes"| Issue["Open or update tracking issue"]
    Verdict -->|"no"| Green["Release-Green"]
    Drift --> Report["Report drift; does not block"]
```

Sources: [`.github/workflows/nightly-release-green.yml:3-22`]() [`.github/workflows/nightly-release-green.yml:24-44`]() [`.github/workflows/nightly-release-green.yml:68-151`]() [scripts/quality/validate-release-green.mjs:14-31]()

### Mergify merge-queue handling

The CI and quality workflows have special handling for Mergify queue-draft description edits. Their concurrency expressions isolate qualifying edits into a run-specific group; the CI workflow also excludes those edits from its `changes` job. The CI classifier’s `queueCandidate` output is more restrictive than a branch-name check: it verifies bot identity and type, draft status, merge-queue branch prefix, and matching repository IDs. [`.github/workflows/ci.yml:21-27`]() [`.github/workflows/ci.yml:41-57`]() [`.github/workflows/quality.yml:16-22`]() [`.github/workflows/quality.yml:34-48`]()

The quality-gate reference describes the queue flow: Mergify opens a draft PR on a `mergify/merge-queue/` branch, and CI runs the full selection there. It also explains why queue-draft edits use a separate concurrency group and skip the gate/matrix: otherwise an edit could cancel the candidate’s real run, while a skipped `Gate / CI` check can be interpreted by Mergify as failure. [docs/architecture/QUALITY_GATES.md:48-60]()

Sources: [`.github/workflows/ci.yml:21-27`]() [`.github/workflows/ci.yml:41-57`]() [`.github/workflows/quality.yml:16-22`]() [docs/architecture/QUALITY_GATES.md:48-60]()

## Nightly security and resilience workflows

### LLM security

`nightly-llm-security.yml` schedules a daily run and supports manual dispatch. Its `promptfoo-guard` job builds the backend-only CLI bundle, starts OmniRoute in injection-guard `block` mode on port `21778`, waits for `/api/monitoring/health`, and runs a pinned `promptfoo@0.125.1` evaluation against the local server. The step uses a placeholder API key because the guard is expected to block before upstream access. [`.github/workflows/nightly-llm-security.yml:1-5`]() [`.github/workflows/nightly-llm-security.yml:45-83`]()

The workflow creates a fresh `DATA_DIR` under `$RUNNER_TEMP` and a plugins directory for runtime state. Its comments explain that this avoids stale SQLite state in a persistent self-hosted runner home. The separate `garak` job checks for `PROMPTFOO_PROVIDER_KEY` in a step; when absent, its probe steps are skipped with a notice rather than using a job-level secrets condition. [`.github/workflows/nightly-llm-security.yml:24-41`]() [`.github/workflows/nightly-llm-security.yml:88-129`]()

The shown security jobs select `omni-light` when `USE_VPS_RUNNER=true`, otherwise `ubuntu-latest`. They use a dedicated test port and fail if the test server does not become healthy, rather than allowing evaluations to run against an unknown process on the machine. [`.github/workflows/nightly-llm-security.yml:10-17`]() [`.github/workflows/nightly-llm-security.yml:51-71`]() [`.github/workflows/nightly-llm-security.yml:141-143`]()

### Resilience and load checks

`nightly-resilience.yml` schedules heap-growth, fault-injection chaos, k6 load/soak, and accessibility-build jobs. The `heap` and `chaos` jobs run `npm run test:heap` and `npm run test:chaos` respectively. [`.github/workflows/nightly-resilience.yml:1-43`]()

The `k6-soak` job builds a backend-only CLI bundle, starts a server on port `21776` with fresh runner-temporary data, waits for the health endpoint, and runs `tests/load/k6-soak.js` with a three-minute duration and ten virtual users. It stops the server with an `always()` step. [`.github/workflows/nightly-resilience.yml:45-116`]()

The `a11y-build` job builds a production Next.js artifact and archives it for a later accessibility job. The excerpt shows its runner selection, isolated runtime state, dependency installation, production build, and artifact archive step; the remainder of the workflow is not shown here. [`.github/workflows/nightly-resilience.yml:118-161`]()

**Nightly test topology**

```mermaid
flowchart TD
    SecuritySchedule["nightly-llm-security.yml: schedule"] --> Promptfoo["promptfoo-guard"]
    Promptfoo --> IsolatedData["DATA_DIR under RUNNER_TEMP"]
    IsolatedData --> BuildCLI["npm run build:cli"]
    BuildCLI --> BlockServer["PORT 21778, INJECTION_GUARD_MODE block"]
    BlockServer --> HealthGuard["/api/monitoring/health"]
    HealthGuard --> PromptfooEval["promptfoo@0.125.1 eval"]
    SecuritySchedule --> Garak["garak probes"]
    Garak --> SecretGate["PROMPTFOO_PROVIDER_KEY presence check"]
    SecretGate -->|"present"| GarakRun["Run gated probes"]
    SecretGate -->|"absent"| Skip["Skip with notice"]
    ResilienceSchedule["nightly-resilience.yml: schedule"] --> Heap["npm run test:heap"]
    ResilienceSchedule --> Chaos["npm run test:chaos"]
    ResilienceSchedule --> K6["k6-soak: tests/load/k6-soak.js"]
    K6 --> SoakServer["PORT 21776 and health wait"]
    ResilienceSchedule --> A11yBuild["Production dashboard build and archive"]
```

Sources: [`.github/workflows/nightly-llm-security.yml:1-83`]() [`.github/workflows/nightly-llm-security.yml:88-143`]() [`.github/workflows/nightly-resilience.yml:1-43`]() [`.github/workflows/nightly-resilience.yml:45-116`]() [`.github/workflows/nightly-resilience.yml:118-161`]()

## Publish workflows

### Docker publish

`docker-publish.yml` is triggered by pushes to `main` and `release/v*`, version tags, released GitHub releases, scheduled runs, and manual dispatch. The manual inputs include a version and an optional `promote_latest` flag. The scheduled run is described as a runner-alert mechanism; publish jobs are guarded against running for the scheduled event. [`.github/workflows/docker-publish.yml:1-31`]() [`.github/workflows/docker-publish.yml:56-68`]()

The concurrency group separates scheduled runner-alert runs from ref-based publishing. Release-branch pushes do not cancel an already-running build; the workflow comments explain this allows the in-flight build to finish while newer pending pushes replace older pending runs. Other event types retain cancellation behavior. The workflow defaults to read-only repository permissions, while individual jobs grant additional permissions as needed. [`.github/workflows/docker-publish.yml:33-55`]()

The `prepare` job resolves release metadata and exposes `version`, `promote_latest`, `skip`, and `blacksmith` outputs. It runs `scripts/ci/blacksmith-budget.mjs` to select whether the configured Blacksmith runner is within its monthly usage cap. It then resolves the version/channel through `scripts/ci/resolve-docker-publish-version.sh`; a `skip` result prevents a non-default release branch from overwriting the mutable `next` channel. [`.github/workflows/docker-publish.yml:56-106`]() [`.github/workflows/docker-publish.yml:118-144`]()

Sources: [`.github/workflows/docker-publish.yml:1-144`]()

### npm publish

`npm-publish.yml` supports released-release events, manual dispatch, and reusable `workflow_call`. Manual inputs include the version, a dist-tag choice (`auto`, `latest`, `next`, `nightly`, `lts`, or `historic`), and a publish mode (`auto`, `staged`, or `direct`). The workflow defaults to read-only permissions and grants the publish job the permissions it needs, including OIDC and GitHub Packages access. [`.github/workflows/npm-publish.yml:1-58`]()

The `publish` job checks out full history because stable-tag comparisons inform the `latest` decision, installs dependencies with scripts disabled, and resolves the version from the input or release ref. It validates the version format before using it. The job then calls `scripts/release/dist-tag.mjs` with the version and requested tag; the documented rules distinguish nightly and prerelease channels, highest stable versions, older-major LTS candidates, and historic versions. [`.github/workflows/npm-publish.yml:60-137`]()

Before publishing, the workflow checks whether `omniroute@VERSION` is already present on npm and sets a `skip` output when it is. The comments warn against using `npm view --silent`, since suppressing stdout would break that comparison. [`.github/workflows/npm-publish.yml:139-153`]()

Sources: [`.github/workflows/npm-publish.yml:1-58`]() [`.github/workflows/npm-publish.yml:60-153`]()

### Electron release

`electron-release.yml` runs on version-tag pushes and manual dispatch. The workflow deliberately builds the ref on which dispatch occurs rather than accepting a ref input; its comments identify this as a protection against input-controlled checkout adjacent to the npm cache. The `validate` job obtains the tag or supplied version and accepts only the shown `vX.Y.Z` format. [`.github/workflows/electron-release.yml:3-21`]() [`.github/workflows/electron-release.yml:29-66`]()

The `web-build` job builds the shared Next.js standalone bundle once for reuse across desktop build legs. It first attempts to find a `next-build` artifact from a CI run for the same SHA and repository, then verifies the extracted standalone server path. If no usable artifact is found, it falls back to `npm run build`. The standalone bundle is packed with `scripts/build/standaloneBundle.mjs`. [`.github/workflows/electron-release.yml:67-80`]() [`.github/workflows/electron-release.yml:100-156`]()

Sources: [`.github/workflows/electron-release.yml:3-21`]() [`.github/workflows/electron-release.yml:29-66`]() [`.github/workflows/electron-release.yml:67-80`]() [`.github/workflows/electron-release.yml:100-156`]()

### Release-train flow

The workflows connect PR validation, release-branch monitoring, and artifact publication. The diagram shows only relationships stated in the workflow excerpts and quality-gate reference; it does not imply that a successful CI run automatically triggers publication. [docs/architecture/QUALITY_GATES.md:20-46]() [`.github/workflows/nightly-release-green.yml:3-22`]() [`.github/workflows/docker-publish.yml:1-16`]() [`.github/workflows/npm-publish.yml:1-9`]() [`.github/workflows/electron-release.yml:3-12`]()

**Release-train entry points and artifact workflows**

```mermaid
flowchart LR
    PR["Pull request to main or release/**"] --> CI["ci.yml"]
    PR --> Quality["quality.yml"]
    CI --> Admission["Gate / CI admission verdict"]
    Quality --> Admission2["Gate / Quality admission verdict"]
    ReleasePush["Push to release/v* or main"] --> ReleaseGreen["nightly-release-green.yml"]
    TagPush["Push tag v*"] --> Electron["electron-release.yml"]
    BranchOrTag["Docker push, tag, release, or dispatch"] --> Docker["docker-publish.yml"]
    ReleaseEvent["Release event: released"] --> Npm["npm-publish.yml"]
    Manual["workflow_dispatch"] --> Npm
```

Sources: [docs/architecture/QUALITY_GATES.md:20-34]() [`.github/workflows/nightly-release-green.yml:24-44`]() [`.github/workflows/docker-publish.yml:3-31`]() [`.github/workflows/npm-publish.yml:3-36`]() [`.github/workflows/electron-release.yml:3-21`]()

---

# Page: Testing & Quality Gates

# Testing & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/api-route-typecheck.yml](.github/workflows/api-route-typecheck.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.github/workflows/lock-released-branch.yml](.github/workflows/lock-released-branch.yml)
- [.github/workflows/nightly-basepath-build.yml](.github/workflows/nightly-basepath-build.yml)
- [.github/workflows/nightly-release-green.yml](.github/workflows/nightly-release-green.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.trivyignore](.trivyignore)
- [bin/cli/commands/memory.mjs](bin/cli/commands/memory.mjs)
- [changelog.d/fixes/18870-compression-protocol-instruction.md](changelog.d/fixes/18870-compression-protocol-instruction.md)
- [config/quality/gate-manifest.json](config/quality/gate-manifest.json)
- [config/quality/test-masking-allowlist.json](config/quality/test-masking-allowlist.json)
- [config/quality/vitest-exclusions.json](config/quality/vitest-exclusions.json)
- [docs/architecture/QUALITY_GATES.md](docs/architecture/QUALITY_GATES.md)
- [open-sse/mcp-server/scopeEnforcement.ts](open-sse/mcp-server/scopeEnforcement.ts)
- [open-sse/mcp-server/tools/compressionTools.ts](open-sse/mcp-server/tools/compressionTools.ts)
- [open-sse/mcp-server/tools/gamificationTools.ts](open-sse/mcp-server/tools/gamificationTools.ts)
- [open-sse/mcp-server/tools/memoryTools.ts](open-sse/mcp-server/tools/memoryTools.ts)
- [open-sse/mcp-server/tools/pluginTools.ts](open-sse/mcp-server/tools/pluginTools.ts)
- [open-sse/mcp-server/tools/skillTools.ts](open-sse/mcp-server/tools/skillTools.ts)
- [open-sse/services/compression/engines/ccr/index.ts](open-sse/services/compression/engines/ccr/index.ts)
- [open-sse/services/compression/engines/ccr/protocolInstruction.ts](open-sse/services/compression/engines/ccr/protocolInstruction.ts)
- [open-sse/services/compression/engines/mcpAccessibility/index.ts](open-sse/services/compression/engines/mcpAccessibility/index.ts)
- [open-sse/services/compression/liveZone.ts](open-sse/services/compression/liveZone.ts)
- [playwright.config.ts](playwright.config.ts)
- [scripts/build/afterpack-copy-node-modules.mjs](scripts/build/afterpack-copy-node-modules.mjs)
- [scripts/check/check-ts7-diagnostics-ratchet.mjs](scripts/check/check-ts7-diagnostics-ratchet.mjs)
- [scripts/check/check-workflows.mjs](scripts/check/check-workflows.mjs)
- [scripts/check/lib/provenanceRunner.mjs](scripts/check/lib/provenanceRunner.mjs)
- [scripts/ci/blacksmith-budget.mjs](scripts/ci/blacksmith-budget.mjs)
- [scripts/ci/docker-image-complete.mjs](scripts/ci/docker-image-complete.mjs)
- [scripts/ci/install-workflow-scanners.sh](scripts/ci/install-workflow-scanners.sh)
- [scripts/ci/release-green-result.mjs](scripts/ci/release-green-result.mjs)
- [scripts/ci/release-green-suite.mjs](scripts/ci/release-green-suite.mjs)
- [scripts/dev/codemod-material-icons.mjs](scripts/dev/codemod-material-icons.mjs)
- [scripts/dev/gen-icon-map.mjs](scripts/dev/gen-icon-map.mjs)
- [scripts/dev/smoke-electron-packaged.mjs](scripts/dev/smoke-electron-packaged.mjs)
- [scripts/quality/measure-boundary.mjs](scripts/quality/measure-boundary.mjs)
- [scripts/quality/validate-release-green.mjs](scripts/quality/validate-release-green.mjs)
- [src/app/(dashboard)/dashboard/discovery/DiscoveryPageClient.tsx](src/app/(dashboard)/dashboard/discovery/DiscoveryPageClient.tsx)
- [src/app/(dashboard)/dashboard/discovery/__tests__/DiscoveryPageClient.test.tsx](src/app/(dashboard)/dashboard/discovery/__tests__/DiscoveryPageClient.test.tsx)
- [src/app/(dashboard)/dashboard/endpoint/__tests__/ApiEndpointsTab.test.tsx](src/app/(dashboard)/dashboard/endpoint/__tests__/ApiEndpointsTab.test.tsx)
- [src/app/(dashboard)/dashboard/memory/components/tabs/EngineTab.tsx](src/app/(dashboard)/dashboard/memory/components/tabs/EngineTab.tsx)
- [src/app/(dashboard)/dashboard/onboarding/components/TierFlowDiagram.tsx](src/app/(dashboard)/dashboard/onboarding/components/TierFlowDiagram.tsx)
- [src/app/(dashboard)/dashboard/onboarding/page.tsx](src/app/(dashboard)/dashboard/onboarding/page.tsx)
- [src/app/(dashboard)/dashboard/onboarding/steps/FreeProviderOnboardingCard.tsx](src/app/(dashboard)/dashboard/onboarding/steps/FreeProviderOnboardingCard.tsx)
- [src/app/(dashboard)/dashboard/onboarding/steps/TierTour.tsx](src/app/(dashboard)/dashboard/onboarding/steps/TierTour.tsx)
- [src/app/(dashboard)/dashboard/webhooks/__tests__/webhook-wizard.test.tsx](src/app/(dashboard)/dashboard/webhooks/__tests__/webhook-wizard.test.tsx)
- [src/app/api/network/info/route.ts](src/app/api/network/info/route.ts)
- [src/shared/components/Icon.tsx](src/shared/components/Icon.tsx)
- [src/shared/constants/iconMap.ts](src/shared/constants/iconMap.ts)
- [src/shared/hooks/__tests__/useDisplayBaseUrl.test.tsx](src/shared/hooks/__tests__/useDisplayBaseUrl.test.tsx)
- [src/shared/hooks/index.ts](src/shared/hooks/index.ts)
- [src/shared/hooks/useDisplayBaseUrl.ts](src/shared/hooks/useDisplayBaseUrl.ts)
- [tests/e2e/settings-toggles.spec.ts](tests/e2e/settings-toggles.spec.ts)
- [tests/integration/_providerJourneyHarness.ts](tests/integration/_providerJourneyHarness.ts)
- [tests/unit/blacksmith-budget.test.ts](tests/unit/blacksmith-budget.test.ts)
- [tests/unit/build/check-boundary-ratchet.test.ts](tests/unit/build/check-boundary-ratchet.test.ts)
- [tests/unit/build/check-ts7-diagnostics-ratchet.test.ts](tests/unit/build/check-ts7-diagnostics-ratchet.test.ts)
- [tests/unit/build/check-workflows.test.ts](tests/unit/build/check-workflows.test.ts)
- [tests/unit/build/docker-image-complete.test.mjs](tests/unit/build/docker-image-complete.test.mjs)
- [tests/unit/build/docker-publish-multiarch.test.mjs](tests/unit/build/docker-publish-multiarch.test.mjs)
- [tests/unit/build/docker-published-image-smoke-11835.test.ts](tests/unit/build/docker-published-image-smoke-11835.test.ts)
- [tests/unit/build/hosted-lane-concurrency.test.ts](tests/unit/build/hosted-lane-concurrency.test.ts)
- [tests/unit/build/nightly-basepath-build-workflow.test.ts](tests/unit/build/nightly-basepath-build-workflow.test.ts)
- [tests/unit/build/release-green-complexity-outcomes.test.ts](tests/unit/build/release-green-complexity-outcomes.test.ts)
- [tests/unit/build/release-green-hosted-suites.test.ts](tests/unit/build/release-green-hosted-suites.test.ts)
- [tests/unit/build/release-green-suite-provenance.test.mjs](tests/unit/build/release-green-suite-provenance.test.mjs)
- [tests/unit/build/release-green-workflow-evidence.test.ts](tests/unit/build/release-green-workflow-evidence.test.ts)
- [tests/unit/build/release-green-workflow-verdict.test.ts](tests/unit/build/release-green-workflow-verdict.test.ts)
- [tests/unit/ccr-protocol-instruction.test.ts](tests/unit/ccr-protocol-instruction.test.ts)
- [tests/unit/check-workflows-provenance-runner.test.ts](tests/unit/check-workflows-provenance-runner.test.ts)
- [tests/unit/cli-env-quality-docs-mirrors.test.ts](tests/unit/cli-env-quality-docs-mirrors.test.ts)
- [tests/unit/cli-memory-commands.test.ts](tests/unit/cli-memory-commands.test.ts)
- [tests/unit/cli-memory-types.test.mjs](tests/unit/cli-memory-types.test.mjs)
- [tests/unit/codemod-material-icons.test.ts](tests/unit/codemod-material-icons.test.ts)
- [tests/unit/compression/ccr-cross-tenant.test.ts](tests/unit/compression/ccr-cross-tenant.test.ts)
- [tests/unit/compression/ccr-mcp-integration.test.ts](tests/unit/compression/ccr-mcp-integration.test.ts)
- [tests/unit/compression/ccr-non-mcp-full-prompt-loss-7746.test.ts](tests/unit/compression/ccr-non-mcp-full-prompt-loss-7746.test.ts)
- [tests/unit/compression/ccr-protocol-pipeline.test.ts](tests/unit/compression/ccr-protocol-pipeline.test.ts)
- [tests/unit/compression/live-zone-current-turn.test.ts](tests/unit/compression/live-zone-current-turn.test.ts)
- [tests/unit/compression/live-zone.test.ts](tests/unit/compression/live-zone.test.ts)
- [tests/unit/compression/mcpAccessibility.test.ts](tests/unit/compression/mcpAccessibility.test.ts)
- [tests/unit/docker-publish-amd64-runner-selector.test.ts](tests/unit/docker-publish-amd64-runner-selector.test.ts)
- [tests/unit/docker-publish-runner-preflight-14560.test.ts](tests/unit/docker-publish-runner-preflight-14560.test.ts)
- [tests/unit/docs/remote-token-privilege-locales.test.ts](tests/unit/docs/remote-token-privilege-locales.test.ts)
- [tests/unit/electron-smoke-script.test.ts](tests/unit/electron-smoke-script.test.ts)
- [tests/unit/icon-map-coverage.test.ts](tests/unit/icon-map-coverage.test.ts)
- [tests/unit/material-symbols-removed.test.ts](tests/unit/material-symbols-removed.test.ts)
- [tests/unit/mcp-extra-forward-6178.test.ts](tests/unit/mcp-extra-forward-6178.test.ts)
- [tests/unit/mcp-memory-tools-strategy.test.ts](tests/unit/mcp-memory-tools-strategy.test.ts)
- [tests/unit/mcp-scope-denial-no-caller-id-15159.test.ts](tests/unit/mcp-scope-denial-no-caller-id-15159.test.ts)
- [tests/unit/mcp/serverSmartFilter.test.ts](tests/unit/mcp/serverSmartFilter.test.ts)
- [tests/unit/measure-boundary.test.ts](tests/unit/measure-boundary.test.ts)
- [tests/unit/quality-rail-gate-membership.test.ts](tests/unit/quality-rail-gate-membership.test.ts)
- [tests/unit/release-green-scanner-setup.test.mjs](tests/unit/release-green-scanner-setup.test.mjs)
- [tests/unit/ui/adapters/icon.test.tsx](tests/unit/ui/adapters/icon.test.tsx)
- [tests/unit/ui/burn-rate-chart.test.tsx](tests/unit/ui/burn-rate-chart.test.tsx)
- [tests/unit/ui/display-base-url-hydration.test.tsx](tests/unit/ui/display-base-url-hydration.test.tsx)
- [tests/unit/ui/logs-page-detail-modal-reopen-on-close.test.tsx](tests/unit/ui/logs-page-detail-modal-reopen-on-close.test.tsx)
- [tests/unit/ui/onboarding-public-endpoint.test.tsx](tests/unit/ui/onboarding-public-endpoint.test.tsx)
- [tests/unit/ui/request-logger-autorefresh-visibility-3972.test.tsx](tests/unit/ui/request-logger-autorefresh-visibility-3972.test.tsx)
- [tests/unit/ui/request-logger-cache-tokens.test.tsx](tests/unit/ui/request-logger-cache-tokens.test.tsx)
- [tests/unit/ui/request-logger-observed-reasoning-13965.test.tsx](tests/unit/ui/request-logger-observed-reasoning-13965.test.tsx)
- [tests/unit/ui/request-logger-position-9154.test.tsx](tests/unit/ui/request-logger-position-9154.test.tsx)
- [tests/unit/ui/rerank-config-card.test.tsx](tests/unit/ui/rerank-config-card.test.tsx)
- [tests/unit/ui/ui-kit-vitest-alias.test.tsx](tests/unit/ui/ui-kit-vitest-alias.test.tsx)
- [tests/unit/validate-release-green.test.ts](tests/unit/validate-release-green.test.ts)
- [tests/unit/workflow-audit-execution.test.mjs](tests/unit/workflow-audit-execution.test.mjs)
- [tests/unit/workflow-scanner-installer.test.mjs](tests/unit/workflow-scanner-installer.test.mjs)
- [tsconfig.typecheck-api.json](tsconfig.typecheck-api.json)
- [tsconfig.typecheck-core.json](tsconfig.typecheck-core.json)
- [tsconfig.typecheck-dashboard.json](tsconfig.typecheck-dashboard.json)
- [tsconfig.typecheck-noimplicit-core.json](tsconfig.typecheck-noimplicit-core.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This page describes the testing and quality-gate mechanisms evidenced in the repository configuration and workflow files provided here. It covers the Vitest test selection, the CI and Quality Gates workflow structure, release-green validation, and the gate inventory. The available configuration excerpt does not expose the Playwright configuration or the full test directory, so those details are limited to what the cited files establish. [vitest.config.ts:5-78]() [docs/architecture/QUALITY_GATES.md:18-44]()

Sources: [vitest.config.ts:5-78]() [docs/architecture/QUALITY_GATES.md:18-44]()

## 9.3.1 Test Layout and Types

### Unit and UI Tests

`vitest.config.ts` runs tests in `jsdom`, loads `tests/_setup/vitestUiPolyfills.ts`, and selects test files by explicit path patterns. The selected paths include dashboard UI tests, shared-hook tests, memory and skills tests, `tests/unit/**/*.test.tsx`, the encryption unit test, and `open-sse` test directories. The configuration sets a 20-second test timeout and enables threaded, parallel execution with worker and concurrency limits of 20. [vitest.config.ts:5-30]()

The configuration also defines aliases for `@`, `@omniroute/open-sse`, and selected `@omniroute/ui-kit` exports, plus a test-time replacement for `@huggingface/transformers`. These mappings let tests resolve application and package imports in the test runtime. [vitest.config.ts:49-76]()

One test file shown, `tests/unit/validate-release-green.test.ts`, uses Node’s built-in `node:test` and `node:assert/strict` to test exported helpers from `scripts/quality/validate-release-green.mjs`. Its cases cover parsing ESLint output, interpreting complexity counts, distinguishing drift from hard failures, and calculating the release-green verdict. [tests/unit/validate-release-green.test.ts:1-35]()

Sources: [vitest.config.ts:5-30]() [vitest.config.ts:49-76]() [tests/unit/validate-release-green.test.ts:1-35]() [tests/unit/validate-release-green.test.ts:37-169]()

### Integration and Live-Server Tests

The Vitest configuration explicitly excludes `tests/e2e/ecosystem.test.ts` and `tests/e2e/protocol-clients.test.ts`, noting that they drive a real running server and use separate runners with `vitest.e2e-live.config.ts`. This keeps those live-server tests out of the `jsdom` Vitest selection. [vitest.config.ts:31-43]()

The Release-Green workflow defines hosted suite entries for eight unit shards, two integration shards, and a Vitest lane. Each suite entry names its npm script and, where applicable, its shard identifier. [nightly-release-green.yml:108-132]()

Sources: [vitest.config.ts:31-43]() [.github/workflows/nightly-release-green.yml:108-132]()

### End-to-End Tests

The provided Vitest configuration identifies two `tests/e2e` files as live-server tests and excludes them from the `jsdom` job. The available Playwright configuration contents were not included, so browser selection, retries, timeouts, and project settings cannot be specified from the provided evidence. [vitest.config.ts:39-43]()

Sources: [vitest.config.ts:39-43]()

### Security and Isolation in Test Workflows

The CI and Quality Gates workflows set `OMNIROUTE_SKIP_SYSTEM_TRUST` to `"1"` and comment that this prevents tests from mutating the runner’s operating-system trust store. Both workflows point to `tests/_setup/isolateDataDir.ts` as a second isolation measure. [ci.yml:32-39]() [quality.yml:27-32]()

The CI workflow also provides test and gate jobs with CI-only database secrets and disables SQLite auto-backup where imported modules may initialize SQLite. The Release-Green hosted suite similarly sets CI secrets and disables SQLite auto-backup before running its matrix. [ci.yml:125-130]() [.github/workflows/nightly-release-green.yml:133-136]()

These excerpts establish test-environment safeguards, but do not expose the contents of CodeQL, dependency-scanning, or DAST workflows; this page therefore does not characterize their configuration. [ci.yml:32-39]()

Sources: [ci.yml:32-39]() [ci.yml:125-130]() [quality.yml:27-32]() [.github/workflows/nightly-release-green.yml:133-136]()

## 9.3.2 Vitest and Playwright Configurations

### Vitest Configuration

`vitest.config.ts` configures a `jsdom` environment, global test APIs, UI polyfills, a 20-second timeout, and threaded parallel execution. Its `include` list selects UI, unit, and `open-sse` test patterns; its `exclude` list removes tooling directories and the two live-server E2E tests. Coverage output is directed to `coverage`. [vitest.config.ts:5-48]()

The resolver aliases mirror application and package paths for tests. The configuration includes explicit aliases for UI-kit CSS and brand exports before the package-prefix alias, and maps `@omniroute/open-sse` to the local `open-sse` directory. [vitest.config.ts:49-76]()

Sources: [vitest.config.ts:5-48]() [vitest.config.ts:49-76]()

### Playwright Configuration

The provided file listing names `playwright.config.ts` and `tests/e2e/settings-toggles.spec.ts`, but their contents were not supplied. The available evidence therefore confirms their presence only; it does not establish the Playwright projects, browser matrix, or execution policy.

Sources: [vitest.config.ts:39-43]()

### Test Selection in CI

The Release-Green workflow’s hosted suite matrix calls `test:unit:ci:shard` eight times, `test:integration:ci` twice, and `test:vitest` once. The workflow comments state that shard counts should match CI and that a unit test pins those counts. [nightly-release-green.yml:108-132]()

The release-green validator distinguishes a quick mode, which skips the slow unit, Vitest, and integration suites, from its fuller run modes. It also supports consuming hosted suite receipts instead of executing suites locally. [scripts/quality/validate-release-green.mjs:33-48]()

Sources: [.github/workflows/nightly-release-green.yml:108-132]() [scripts/quality/validate-release-green.mjs:33-48]()

## 9.3.3 Quality Baselines

The quality system distinguishes hard failures from drift. The release-green validator describes typecheck, lint errors, database rules, public credentials, documentation, unit, Vitest, integration, and optionally package-artifact checks as hard checks. It treats measures such as ESLint warnings, cognitive complexity, file size, cyclomatic complexity, dead code, type coverage, and other listed ratchets as drift that is reported but does not itself change the exit code. [scripts/quality/validate-release-green.mjs:14-28]()

The validator’s `baselineValue` helper reads a metric value from `config/quality/quality-baseline.json`; if the file, metric, or numeric value is unavailable, it returns `null`. The supplied excerpt does not show the baseline file’s metric values or schema beyond this lookup behavior. [scripts/quality/validate-release-green.mjs:79-92]()

### Complexity and File-Size Ratchets

The release-green validator classifies cognitive complexity, cyclomatic complexity, and file size as drift checks. Its tests verify that drift means growth beyond a committed baseline, while equality or improvement is not drift; missing or unparsed values also do not count as drift. [scripts/quality/validate-release-green.mjs:18-24]() [tests/unit/validate-release-green.test.ts:121-127]()

The test suite also covers parsing cognitive-complexity output when the combined complexity command reports both cyclomatic and cognitive counts, ensuring the cognitive parser selects the unambiguous cognitive metric rather than the other count. [tests/unit/validate-release-green.test.ts:95-119]()

Sources: [scripts/quality/validate-release-green.mjs:18-24]() [tests/unit/validate-release-green.test.ts:95-127]()

### ESLint Suppressions and Warnings

The validator parses ESLint JSON, sums per-file errors and warnings, and evaluates the run against a warning baseline. Its parser is designed to recover a JSON report from combined output containing leading banners or trailing text, including ESLint’s unpruned-suppressions message. [scripts/quality/validate-release-green.mjs:122-144]() [tests/unit/validate-release-green.test.ts:58-77]()

The test cases establish that a nonzero ESLint process exit remains a failure even when the parsed JSON reports no findings, and that ESLint timeout results are not misreported as invalid JSON. [tests/unit/validate-release-green.test.ts:42-46]() [tests/unit/validate-release-green.test.ts:79-93]()

Sources: [scripts/quality/validate-release-green.mjs:122-144]() [tests/unit/validate-release-green.test.ts:42-93]()

### Test-Masking Allowlist

`config/quality/test-masking-allowlist.json` is identified in its comment as an anti-test-masking allowlist. Its stated scope is narrow: listed files are exempt only from the net-assertion-reduction signal for reviewed legitimate refactors or field removals. The comment explicitly says that new tautologies, new `.skip`/`.todo`/`.only` markers, and test-file deletions remain flagged. [config/quality/test-masking-allowlist.json:1-3]()

Sources: [config/quality/test-masking-allowlist.json:1-3]()

### Gate Inventory and Admission

The quality-gate reference identifies `config/quality/gate-manifest.json` as the versioned npm-alias inventory and static-scan membership source. `npm run check:gate-manifest` validates script names and exact commands against `package.json`; the reference says additions, removals, or command drift fail both the local hook and change-classification jobs in CI. [docs/architecture/QUALITY_GATES.md:62-75]()

The same reference describes `config/quality/admission-policy.json` and `scripts/quality/admission-verdict.mjs` as the admission-policy and verdict components. It states that required upstream jobs must succeed, and that missing, cancelled, skipped, pending, or unknown results cannot establish a pass. [docs/architecture/QUALITY_GATES.md:20-46]()

Sources: [docs/architecture/QUALITY_GATES.md:20-46]() [docs/architecture/QUALITY_GATES.md:62-85]()

## 9.3.4 `scripts/check` Gates

Policy checks live under `scripts/check/`, while the ratchet engine lives under `scripts/quality/`. The quality-gate reference names `.github/workflows/ci.yml` as the CI source of truth and describes the gate manifest as the inventory used to validate npm aliases and exact commands. [docs/architecture/QUALITY_GATES.md:62-85]()

The CI workflow runs `npm run check:gate-manifest` in its change-classification job before classifying changes. It also runs `npm run check:free-catalog-evidence` and invokes `scripts/check/check-pr-self-target.mjs` to reject a pull request targeting its own head branch. [ci.yml:65-91]()

The Quality Gates workflow also validates the gate manifest and free-catalog evidence before classifying changes. Its fast-path divides work by change type: documentation checks run in `Docs Gates (fast-path)`, while code checks run in `Fast Quality Gates`; the workflow comments state that the full build/package/boot authority remains in CI. [quality.yml:34-63]() [quality.yml:84-114]()

Sources: [docs/architecture/QUALITY_GATES.md:62-85]() [ci.yml:65-91]() [quality.yml:34-63]() [quality.yml:84-114]()

### Release-Green Validation

`scripts/quality/validate-release-green.mjs` is a diagnostic validator for release-equivalent checks. Its documented modes include `--quick`, `--with-build`, `--full-ci`, and `--hermetic`. It records per-gate output under `_artifacts/release-green/`; log persistence is best-effort and does not itself fail a gate. [scripts/quality/validate-release-green.mjs:26-50]() [scripts/quality/validate-release-green.mjs:67-77]()

The validator separates hard failures from drift and computes release-green status from hard failures: its tests assert that drift alone does not make the result fail, while a hard failure does. [scripts/quality/validate-release-green.mjs:14-24]() [tests/unit/validate-release-green.test.ts:138-158]()

The nightly Release-Green workflow runs a quick validation after relevant pushes and schedules deeper sweeps. Its stated purpose is continuous release-branch validation and reporting; it is not a required status check and does not run on contributor pull requests. [nightly-release-green.yml:5-22]()

Sources: [scripts/quality/validate-release-green.mjs:14-50]() [scripts/quality/validate-release-green.mjs:67-77]() [tests/unit/validate-release-green.test.ts:138-158]() [.github/workflows/nightly-release-green.yml:5-22]()

### Diagram: Test and Quality-Gate Flow

```mermaid
flowchart TD
    PR["Pull request or CI event"] --> CLASSIFY["Change classification"]
    CLASSIFY --> MANIFEST["npm run check:gate-manifest"]
    CLASSIFY --> QUALITY["quality.yml"]
    CLASSIFY --> CI["ci.yml"]
    QUALITY --> DOCS["Docs Gates (fast-path)"]
    QUALITY --> FAST["Fast Quality Gates"]
    CI --> UNIT["test:unit:ci:shard"]
    CI --> INTEGRATION["test:integration:ci"]
    CI --> VITEST["test:vitest"]
    UNIT --> RELEASEGREEN["validate-release-green.mjs"]
    INTEGRATION --> RELEASEGREEN
    VITEST --> RELEASEGREEN
    RELEASEGREEN --> HARD["Hard-check verdict"]
    RELEASEGREEN --> DRIFT["Drift report"]
```

Sources: [.github/workflows/ci.yml:65-91]() [.github/workflows/quality.yml:34-63]() [.github/workflows/quality.yml:84-114]() [.github/workflows/nightly-release-green.yml:108-132]() [scripts/quality/validate-release-green.mjs:14-28]()

### Diagram: Natural-Language Test Areas to Code Entities

```mermaid
flowchart LR
    UNIT["Unit and UI tests"] --> VITESTCONFIG["vitest.config.ts"]
    UNIT --> UNITPATHS["tests/unit/**/*.test.tsx"]
    UNIT --> RELEASEGREEN_TEST["tests/unit/validate-release-green.test.ts"]
    UI["Dashboard UI tests"] --> DASHBOARDPATHS["src/app/**/dashboard/**/__tests__/**/*.test.tsx"]
    LIVE["Live-server E2E tests"] --> ECOSYSTEM["tests/e2e/ecosystem.test.ts"]
    LIVE --> PROTOCOL["tests/e2e/protocol-clients.test.ts"]
    LIVE --> E2ECONFIG["vitest.e2e-live.config.ts"]
    HOSTED["Hosted suite matrix"] --> UNITSHARD["test:unit:ci:shard"]
    HOSTED --> INTEGRATIONCI["test:integration:ci"]
    HOSTED --> TESTVITEST["test:vitest"]
```

Sources: [vitest.config.ts:17-43]() [.github/workflows/nightly-release-green.yml:108-132]() [tests/unit/validate-release-green.test.ts:1-35]()

### Diagram: Natural-Language Quality Checks to Code Entities

```mermaid
flowchart LR
    INVENTORY["Gate inventory validation"] --> MANIFEST["config/quality/gate-manifest.json"]
    INVENTORY --> CHECKMANIFEST["npm run check:gate-manifest"]
    CLASSIFY["Pull-request change classification"] --> CLASSIFIER["scripts/quality/classify-pr-changes.mjs"]
    RELEASECHECK["Release-equivalent validation"] --> VALIDATOR["scripts/quality/validate-release-green.mjs"]
    BASELINES["Metric baselines"] --> BASELINEFILE["config/quality/quality-baseline.json"]
    COMPLEXITY["Complexity drift"] --> PARSER["parseCognitiveCount"]
    VERDICT["Hard versus drift verdict"] --> COMPUTE["computeVerdict"]
    VALIDATOR --> PARSER
    VALIDATOR --> COMPUTE
```

Sources: [docs/architecture/QUALITY_GATES.md:62-85]() [ci.yml:93-115]() [scripts/quality/validate-release-green.mjs:79-92]() [tests/unit/validate-release-green.test.ts:95-119]() [tests/unit/validate-release-green.test.ts:138-158]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md](changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md)
- [changelog.d/fixes/19262-oauth-session-spread-priority.md](changelog.d/fixes/19262-oauth-session-spread-priority.md)
- [changelog.d/maintenance/19066-drop-react18-json-view.md](changelog.d/maintenance/19066-drop-react18-json-view.md)
- [config/quality/complexity-baseline.json](config/quality/complexity-baseline.json)
- [config/quality/dependency-allowlist.json](config/quality/dependency-allowlist.json)
- [config/quality/eslint-suppressions.json](config/quality/eslint-suppressions.json)
- [config/quality/file-size-baseline.json](config/quality/file-size-baseline.json)
- [config/quality/quality-baseline.json](config/quality/quality-baseline.json)
- [docs/openapi.yaml](docs/openapi.yaml)
- [docs/reference/PROVIDER_REFERENCE.md](docs/reference/PROVIDER_REFERENCE.md)
- [docs/security/ERROR_SANITIZATION.md](docs/security/ERROR_SANITIZATION.md)
- [electron/package-lock.json](electron/package-lock.json)
- [electron/package.json](electron/package.json)
- [llm.txt](llm.txt)
- [open-sse/config/providerRegistry.ts](open-sse/config/providerRegistry.ts)
- [open-sse/config/providers/index.ts](open-sse/config/providers/index.ts)
- [open-sse/executors/index.ts](open-sse/executors/index.ts)
- [open-sse/handlers/chatCore.ts](open-sse/handlers/chatCore.ts)
- [open-sse/mcp-server/__tests__/pricingSync.test.ts](open-sse/mcp-server/__tests__/pricingSync.test.ts)
- [open-sse/mcp-server/schemas/a2a.ts](open-sse/mcp-server/schemas/a2a.ts)
- [open-sse/package.json](open-sse/package.json)
- [open-sse/services/accountFallback.ts](open-sse/services/accountFallback.ts)
- [open-sse/services/combo.ts](open-sse/services/combo.ts)
- [open-sse/services/combo/attemptLoopTypes.ts](open-sse/services/combo/attemptLoopTypes.ts)
- [open-sse/services/combo/comboAttemptLoop.ts](open-sse/services/combo/comboAttemptLoop.ts)
- [open-sse/services/combo/comboCompatFallback.ts](open-sse/services/combo/comboCompatFallback.ts)
- [open-sse/services/combo/comboPredicates.ts](open-sse/services/combo/comboPredicates.ts)
- [open-sse/services/combo/dispatchPrelude.ts](open-sse/services/combo/dispatchPrelude.ts)
- [open-sse/services/combo/executeTargetAttempt.ts](open-sse/services/combo/executeTargetAttempt.ts)
- [open-sse/services/combo/executeTargetClassify.ts](open-sse/services/combo/executeTargetClassify.ts)
- [open-sse/services/combo/executeTargetGates.ts](open-sse/services/combo/executeTargetGates.ts)
- [open-sse/services/combo/roundRobinCombo.ts](open-sse/services/combo/roundRobinCombo.ts)
- [open-sse/services/combo/runtimeUnits.ts](open-sse/services/combo/runtimeUnits.ts)
- [open-sse/services/combo/types.ts](open-sse/services/combo/types.ts)
- [open-sse/utils/geminiCookies.ts](open-sse/utils/geminiCookies.ts)
- [open-sse/utils/streamErrorFormat.ts](open-sse/utils/streamErrorFormat.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app/(dashboard)/dashboard/providers/[id]/page.tsx](src/app/(dashboard)/dashboard/providers/[id]/page.tsx)
- [src/app/api/pricing/sync/route.ts](src/app/api/pricing/sync/route.ts)
- [src/app/api/providers/[id]/models/discovery/providerSets.ts](src/app/api/providers/[id]/models/discovery/providerSets.ts)
- [src/app/api/providers/[id]/models/route.ts](src/app/api/providers/[id]/models/route.ts)
- [src/app/api/settings/task-routing/route.ts](src/app/api/settings/task-routing/route.ts)
- [src/app/api/token-health/route.ts](src/app/api/token-health/route.ts)
- [src/lib/providers/validation.ts](src/lib/providers/validation.ts)
- [src/lib/providers/validation/webProvidersB.ts](src/lib/providers/validation/webProvidersB.ts)
- [src/shared/constants/config.ts](src/shared/constants/config.ts)
- [src/shared/constants/providers.ts](src/shared/constants/providers.ts)
- [src/shared/constants/providers/apikey/frontier-labs.ts](src/shared/constants/providers/apikey/frontier-labs.ts)
- [src/shared/constants/providers/apikey/gateways.ts](src/shared/constants/providers/apikey/gateways.ts)
- [src/shared/constants/providers/apikey/regional.ts](src/shared/constants/providers/apikey/regional.ts)
- [src/shared/constants/providers/web-cookie.ts](src/shared/constants/providers/web-cookie.ts)
- [src/shared/providers/webSessionCredentials.ts](src/shared/providers/webSessionCredentials.ts)
- [src/shared/validation/schemas.ts](src/shared/validation/schemas.ts)
- [src/sse/handlers/chat.ts](src/sse/handlers/chat.ts)
- [src/sse/handlers/chatHelpers.ts](src/sse/handlers/chatHelpers.ts)
- [src/sse/services/auth.ts](src/sse/services/auth.ts)
- [stryker.conf.json](stryker.conf.json)
- [tests/snapshots/provider/translate-path.json](tests/snapshots/provider/translate-path.json)
- [tests/unit/account-fallback-service.test.ts](tests/unit/account-fallback-service.test.ts)
- [tests/unit/chat-helpers.test.ts](tests/unit/chat-helpers.test.ts)
- [tests/unit/claude-stream-error-type-5185.test.ts](tests/unit/claude-stream-error-type-5185.test.ts)
- [tests/unit/combo-loop-safety-timer-cleanup.test.ts](tests/unit/combo-loop-safety-timer-cleanup.test.ts)
- [tests/unit/combo-pinned-connection-binding.test.ts](tests/unit/combo-pinned-connection-binding.test.ts)
- [tests/unit/combo-roundrobin-compat-fallback-6238.test.ts](tests/unit/combo-roundrobin-compat-fallback-6238.test.ts)
- [tests/unit/combo-transient-persisted-precedence.test.ts](tests/unit/combo-transient-persisted-precedence.test.ts)
- [tests/unit/combo/execute-target-attempt.test.ts](tests/unit/combo/execute-target-attempt.test.ts)
- [tests/unit/combo/execute-target-gates.test.ts](tests/unit/combo/execute-target-gates.test.ts)
- [tests/unit/combo/round-robin-combo.test.ts](tests/unit/combo/round-robin-combo.test.ts)
- [tests/unit/devin-cloud-agent-validator-6142.test.ts](tests/unit/devin-cloud-agent-validator-6142.test.ts)
- [tests/unit/electron-lockfile-closure-18452.test.ts](tests/unit/electron-lockfile-closure-18452.test.ts)
- [tests/unit/electron-lockfile-peers-18781.test.ts](tests/unit/electron-lockfile-peers-18781.test.ts)
- [tests/unit/error-message-sanitization.test.ts](tests/unit/error-message-sanitization.test.ts)
- [tests/unit/gemini-web-validation-requires-session.test.ts](tests/unit/gemini-web-validation-requires-session.test.ts)
- [tests/unit/model-connid-prefix-normalization-6772.test.ts](tests/unit/model-connid-prefix-normalization-6772.test.ts)
- [tests/unit/oauth-session-spread-priority.test.ts](tests/unit/oauth-session-spread-priority.test.ts)
- [tests/unit/provider-models-route.test.ts](tests/unit/provider-models-route.test.ts)
- [tests/unit/provider-node-reserved-prefix.test.ts](tests/unit/provider-node-reserved-prefix.test.ts)
- [tests/unit/providers-constants-split.test.ts](tests/unit/providers-constants-split.test.ts)
- [tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts](tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts)
- [tests/unit/repro-combo-persisted-cooldown-preskip.test.ts](tests/unit/repro-combo-persisted-cooldown-preskip.test.ts)
- [tests/unit/sse-auth.test.ts](tests/unit/sse-auth.test.ts)
- [tests/unit/stream-invalid-request-status.test.ts](tests/unit/stream-invalid-request-status.test.ts)
- [tests/unit/task-routing-pattern-overrides.test.ts](tests/unit/task-routing-pattern-overrides.test.ts)
- [tests/unit/validation-web-providers-split.test.ts](tests/unit/validation-web-providers-split.test.ts)

</details>



## Purpose and scope

This page defines OmniRoute-specific routing, resilience, protocol, security, and operations terms and points to the code or documentation that names them. Definitions describe only the behavior supported by the cited repository excerpts. [open-sse/services/combo.ts:1-6]() [open-sse/handlers/chatCore.ts:48-53]() [docs/openapi.yaml:65-68]()

Sources: [open-sse/services/combo.ts:1-6]() [open-sse/handlers/chatCore.ts:48-53]() [docs/openapi.yaml:65-68]()

## Routing and resilience

### Combo

A **combo** is a model-combination routing configuration. The combo service supports strategies including `priority`, `weighted`, `round-robin`, `random`, `least-used`, `cost-optimized`, `auto`, `p2c`, `lkgp`, and `fusion`. Its implementation is organized around setup, target resolution, and attempt dispatch: `phaseComboSetup`, `resolveComboTargets`, and `dispatchWithCooldownRetry` are among the named components. [open-sse/services/combo.ts:1-6]() [open-sse/services/combo.ts:41-44]() [open-sse/services/combo.ts:121-131]() [open-sse/services/combo.ts:162-169]()

**Combo execution path**

```mermaid
flowchart TD
    Request["Chat request"] --> Setup["phaseComboSetup"]
    Setup --> Targets["resolveComboTargets"]
    Targets --> Filter["filterTargetsByRequestCompatibility"]
    Filter --> Dispatch["dispatchWithCooldownRetry"]
    Dispatch --> Attempt["executeTargetAttempt"]
    Attempt -->|"success"| Response["Return response"]
    Attempt -->|"retry or fallback"| Dispatch
```

Sources: [open-sse/services/combo.ts:41-44]() [open-sse/services/combo.ts:121-131]() [open-sse/services/combo.ts:162-169]()

### Auto-combo

An **auto-combo** uses the `auto` strategy to score and expand candidate targets at runtime. The combo service imports `projectAccountTier`, `scoreAutoTargets`, and `expandAutoComboCandidatePool`; quota-related scoring and target filtering are separate components. These names identify the implementation areas, but the provided excerpts do not specify the full scoring formula. [open-sse/services/combo.ts:46-46]() [open-sse/services/combo.ts:139-153]()

Sources: [open-sse/services/combo.ts:46-46]() [open-sse/services/combo.ts:139-153]()

### LKGP (Last Known Good Provider)

**LKGP** means “Last Known Good Provider” in the combo strategy list. The combo service also imports `clearStaleLKGP`, indicating that stale LKGP state has a cleanup path. The supplied excerpts do not establish the persistence key or selection algorithm. [open-sse/services/combo.ts:1-6]() [open-sse/services/combo.ts:171-172]()

Sources: [open-sse/services/combo.ts:1-6]() [open-sse/services/combo.ts:171-172]()

### Circuit breaker

A **circuit breaker** is a resilience mechanism consulted by combo routing. The combo service obtains it through `getCircuitBreaker`; it also imports predicates that determine whether a failure should count toward provider-breaker failure handling. [open-sse/services/combo.ts:37-40]() [open-sse/services/combo.ts:79-97]()

Sources: [open-sse/services/combo.ts:37-40]() [open-sse/services/combo.ts:79-97]()

### Connection cooldown

A **connection cooldown** is a reason for skipping a persisted provider connection during routing. The combo service imports `getPersistedConnectionCooldownSkipReason` and `resolvePersistedConnectionCooldownSkipReason`, which identify and resolve that skip condition. The available excerpts do not specify the complete set of cooldown durations or failure classifications. [open-sse/services/combo.ts:88-97]()

Sources: [open-sse/services/combo.ts:88-97]()

### Model lockout

A **model lockout** is a model-scoped availability mechanism, distinct from general connection selection. The request handler imports `lockModel`, `clearModelLock`, and `recordModelLockoutFailure`; the authentication service imports `isModelLocked`, `getModelLockoutInfo`, `lockModel`, and `lockExactModel`. Together, these symbols indicate that lockout state can be queried, recorded, applied, and cleared. [src/sse/handlers/chat.ts:29-34]() [src/sse/services/auth.ts:106-124]()

Sources: [src/sse/handlers/chat.ts:29-34]() [src/sse/services/auth.ts:106-124]()

### Quota preflight

**Quota preflight** means checking quota-related state as part of request eligibility or target selection, before dispatching an upstream attempt. The authentication service imports `preflightQuota`, quota cache helpers, and policy functions such as `shouldApplyQuotaCutoff`; the combo service imports `evaluateQuotaCutoff` and quota-fetching utilities. The supplied excerpts show these components but not their complete ordering or cache policy. [src/sse/services/auth.ts:69-100]() [src/sse/services/auth.ts:142-143]() [open-sse/services/combo.ts:36-40]()

Sources: [src/sse/services/auth.ts:69-100]() [src/sse/services/auth.ts:142-143]() [open-sse/services/combo.ts:36-40]()

### Session affinity pin

A **session affinity pin** associates a session with an account or connection for routing purposes. The chat handler imports `getSessionAccountAffinity`, `deleteSessionAccountAffinity`, and an asynchronous eviction function; it also routes dispatch through `dispatchChatWithAffinityEviction`. The combo service separately imports sticky-binding helpers. [src/sse/handlers/chat.ts:103-107]() [open-sse/services/combo.ts:48-50]()

Sources: [src/sse/handlers/chat.ts:103-107]() [open-sse/services/combo.ts:48-50]()

### Session lease

A **session lease** is an exclusive, managed connection lease. The API documentation describes the Session Leases API as providing “client-neutral exclusive managed session connection leases.” In the authentication service, `getActiveExclusiveConnectionLease` is imported alongside lease-owner hashing and the lease type. [docs/openapi.yaml:65-66]() [src/sse/services/auth.ts:45-50]()

Sources: [docs/openapi.yaml:65-66]() [src/sse/services/auth.ts:45-50]()

### Admission policy

An **admission policy** determines whether work is admitted before resource-intensive routing or fan-out. The changelog describes lane-aware admission probes for combo, fusion, and chaos fan-out, with fail-open behavior and queueing disabled; it also describes an environment-controlled virtual-lane activation flag. [CHANGELOG.md:29-29]()

Sources: [CHANGELOG.md:29-29]()

## Catalog, provider, and request terms

### Passthrough models

**Passthrough models** are enabled through a provider registry entry’s `passthroughModels` setting. The registry builds a set of provider IDs with that setting enabled; the accompanying comment specifies that a 404 for these providers is treated as model-specific rather than account-level. `getPassthroughProviders` exposes the resulting set. [open-sse/config/providerRegistry.ts:154-171]()

Sources: [open-sse/config/providerRegistry.ts:154-171]()

### Authoritative live catalog

**Authoritative live catalog** is a catalog concept rather than a single implementation name in the supplied excerpts. The provider registry is documented as the single source of truth for provider configuration, and it can generate legacy provider objects, provider-model maps, and alias maps. Separately, the changelog describes a “live offers feed” and live model discovery. Those references indicate distinct catalog inputs and behaviors; the excerpts do not establish that every live or discovered catalog is authoritative. [open-sse/config/providerRegistry.ts:1-4]() [open-sse/config/providerRegistry.ts:31-120]() [CHANGELOG.md:22-27]()

Sources: [open-sse/config/providerRegistry.ts:1-4]() [open-sse/config/providerRegistry.ts:31-120]() [CHANGELOG.md:22-27]()

### Lazy executor

A **lazy executor** is an executor whose creation or setup is deferred until needed. The supplied excerpts identify the executor framework entry point as `open-sse/executors/index.ts` only by filename, without its contents; they therefore do not support a more specific account of instantiation or caching behavior. [package.json:10-23]()

Sources: [package.json:10-23]()

### Free-tier request contract

A **free-tier request contract** is the set of economic and quota checks that constrain routing to a free-tier candidate. The changelog describes the opt-in `freeAccessPolicy: "strict"` policy: auto-combo candidates are checked against live quota state and per-connection economic safety, and `allowedConnectionIds` is narrowed to connections independently verified as safe. [CHANGELOG.md:8-16]()

Sources: [CHANGELOG.md:8-16]()

### Effort tier

An **effort tier** is a model’s reasoning-effort vocabulary or requested reasoning level. The registry exports `getRegistryModelThinkingEfforts`, which resolves a model’s explicit reasoning vocabulary; the chat handler also imports `normalizeReasoningRequest`. The excerpts do not define the supported tier labels for individual models. [open-sse/config/providerRegistry.ts:192-196]() [src/sse/handlers/chat.ts:13-18]()

Sources: [open-sse/config/providerRegistry.ts:192-196]() [src/sse/handlers/chat.ts:13-18]()

### Codex service mode

**Codex service mode** refers to request handling that recognizes Codex-originated traffic and Codex-specific execution state. The chat core imports Codex identity helpers and native-Codex passthrough helpers; the chat handler checks whether a request is a verified native Codex request. The supplied excerpts do not enumerate service-mode values. [open-sse/handlers/chatCore.ts:57-60]() [open-sse/handlers/chatCore.ts:71-78]() [src/sse/handlers/chat.ts:59-62]()

Sources: [open-sse/handlers/chatCore.ts:57-60]() [open-sse/handlers/chatCore.ts:71-78]() [src/sse/handlers/chat.ts:59-62]()

## Translation and multimodal terms

### Modality bridge

A **modality bridge** adapts or routes modality-specific request content through a compatible path. The changelog describes a video bridge for Chat and Responses video parts, implemented through a trusted-loopback, quota-bounded FFmpeg broker. The README lists vision, audio, and video modality bridging as a supported capability. [CHANGELOG.md:23-23]() [README.md:70-75]()

Sources: [CHANGELOG.md:23-23]() [README.md:70-75]()

### Vision/video bridge

The **vision/video bridge** is the modality-bridge functionality for visual or video input. The changelog specifies that the video bridge applies trusted-loopback and quota bounds, validates HTTPS redirects and SSRF exposure, and enforces format, protocol, stream, pixel, frame, size, and time limits. It also notes abort propagation and telemetry that preserves the successful fallback model. [CHANGELOG.md:23-23]()

Sources: [CHANGELOG.md:23-23]()

### RTK compression

**RTK compression** is part of OmniRoute’s prompt-compression terminology. The README describes RTK and Caveman as stacked compression; the API documentation names prompt compression and RTK filters among the Compression API features. These excerpts do not define RTK’s transformation algorithm. [README.md:8-12]() [docs/openapi.yaml:71-72]()

Sources: [README.md:8-12]() [docs/openapi.yaml:71-72]()

### Structured SSE collector

A **structured SSE collector** is a collector that assembles streaming events into structured output. The supplied chat-core excerpt identifies streaming response and streaming tail components, but does not show the collector implementation itself. In particular, the cited symbols alone do not establish its event schema or buffering rules. [open-sse/handlers/chatCore.ts:48-53]()

Sources: [open-sse/handlers/chatCore.ts:48-53]()

### Passthrough vs. translate mode

**Passthrough** and **translation** describe different request-handling paths. The chat core imports native-passthrough predicates and `translateRequest`; it also resolves request and target formats. This supports the distinction between preserving a compatible native request path and translating between formats, but the precise conditions for choosing each path are implemented in helpers not shown in the supplied excerpts. [open-sse/handlers/chatCore.ts:71-78]() [open-sse/handlers/chatCore.ts:104-113]()

**Request path: natural-language terms to code entities**

```mermaid
flowchart LR
    ClientFormat["Client request format"] --> Resolve["resolveChatCoreRequestFormat"]
    Resolve --> Mode{"Selected request path"}
    Mode -->|"native-compatible"| Native["shouldUseNativeCodexPassthrough"]
    Mode -->|"format conversion"| Translate["translateRequest"]
    Native --> Execute["executeProviderRequest"]
    Translate --> Execute
```

Sources: [open-sse/handlers/chatCore.ts:71-78]() [open-sse/handlers/chatCore.ts:104-113]() [open-sse/handlers/chatCore.ts:135-138]()

## Operations, policy, and inspection

### Release-green

**Release-green** is a release-validation term. The supplied files identify build and verification scripts, including `omniroute:verify` and `build:release`, but do not provide a definition of a release-green gate or its pass criteria. [package.json:118-128]()

Sources: [package.json:118-128]()

### Route guard tier

A **route guard tier** is an authorization category applied to routes. The API documentation explicitly marks AgentBridge and Traffic Inspector routes as `LOCAL_ONLY` and `SPAWN_CAPABLE`; it also marks embedded-service routes as `LOCAL_ONLY`. The supplied excerpts do not include the `routeGuard` implementation or a complete tier enumeration. [docs/openapi.yaml:79-82]() [docs/openapi.yaml:99-111]()

Sources: [docs/openapi.yaml:79-82]() [docs/openapi.yaml:99-111]()

### Soft budget

A **soft budget** is a budget concept exposed by the Teams API documentation, which describes temporal assignment, soft-budget, and usage management. The available excerpts do not specify budget enforcement, warning thresholds, or whether exceeding a budget blocks requests. [docs/openapi.yaml:61-64]()

Sources: [docs/openapi.yaml:61-64]()

### Unpriced usage

**Unpriced usage** means usage for which the available evidence does not establish a known cost. The supplied excerpts do not show the usage-accounting implementation or the rules for classifying a request as unpriced; this term should not be used to infer a particular pricing fallback behavior.

Sources: [docs/openapi.yaml:73-74]()

### MITM / AgentBridge

**MITM** means man-in-the-middle proxying. **AgentBridge** is documented as a MITM proxy manager for IDE agents, with controls for server lifecycle, DNS/model mappings, bypass lists, and certificates. Its routes are marked `LOCAL_ONLY` and `SPAWN_CAPABLE`. The Traffic Inspector is separately described as an LLM-aware HTTPS traffic debugger with multiple capture modes, a WebSocket stream, session recording, HAR export, SSE merge, and conversation normalization. [docs/openapi.yaml:99-111]()

**AgentBridge and Traffic Inspector: natural-language names to API entities**

```mermaid
flowchart LR
    AgentBridge["MITM / AgentBridge"] --> AgentBridgeTag["OpenAPI tag: AgentBridge"]
    AgentBridgeTag --> AgentBridgeControls["Lifecycle, DNS/model mappings, bypass list, certificates"]
    AgentBridgeTag --> AgentBridgeGuard["LOCAL_ONLY + SPAWN_CAPABLE"]
    Inspector["Traffic Inspector"] --> InspectorTag["OpenAPI tag: Traffic Inspector"]
    InspectorTag --> InspectorFeatures["Capture modes, WebSocket stream, HAR export, SSE merge"]
    InspectorTag --> InspectorGuard["LOCAL_ONLY + SPAWN_CAPABLE"]
```

Sources: [docs/openapi.yaml:99-111]()

### Bounded tail reader

A **bounded tail reader** reads only a bounded tail of a stream or log rather than consuming the whole source. The supplied chat-core excerpt imports `runStreamingTail`, but does not show its implementation or specify the bound; use the symbol as a code pointer, not as evidence of a particular size or algorithm. [open-sse/handlers/chatCore.ts:48-53]()

Sources: [open-sse/handlers/chatCore.ts:48-53]()

## Code-entity map

The following map groups the principal terms above by the code entities identified in the supplied excerpts.

```mermaid
flowchart TD
    Routing["Combo and auto-combo"] --> ComboService["open-sse/services/combo.ts"]
    ComboService --> Setup["phaseComboSetup"]
    ComboService --> Targets["resolveComboTargets"]
    ComboService --> Attempt["dispatchWithCooldownRetry"]
    Attempt --> Execute["executeTargetAttempt"]
    Resilience["Quota and account resilience"] --> Auth["src/sse/services/auth.ts"]
    Auth --> Preflight["preflightQuota"]
    Auth --> Fallback["accountFallback"]
    Catalog["Provider configuration"] --> Registry["open-sse/config/providerRegistry.ts"]
    Registry --> LiveModels["REGISTRY"]
    Registry --> Passthrough["getPassthroughProviders"]
    Protocol["Chat request handling"] --> ChatCore["open-sse/handlers/chatCore.ts"]
    ChatCore --> Translate["translateRequest"]
    ChatCore --> Stream["runStreamingResponse"]
    Security["Agent inspection"] --> OpenAPI["docs/openapi.yaml"]
    OpenAPI --> Bridge["AgentBridge"]
    OpenAPI --> Traffic["Traffic Inspector"]
```

Sources: [open-sse/services/combo.ts:41-44]() [open-sse/services/combo.ts:121-131]() [open-sse/services/combo.ts:162-169]() [src/sse/services/auth.ts:69-100]() [src/sse/services/auth.ts:142-143]() [open-sse/config/providerRegistry.ts:1-4]() [open-sse/config/providerRegistry.ts:154-171]() [open-sse/handlers/chatCore.ts:48-53]() [open-sse/handlers/chatCore.ts:104-113]() [docs/openapi.yaml:99-111]()