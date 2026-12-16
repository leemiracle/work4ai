<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 9 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/.env.example](apps/sim/.env.example)
- [apps/sim/lib/core/config/enterprise-entitlements.test.ts](apps/sim/lib/core/config/enterprise-entitlements.test.ts)
- [apps/sim/lib/core/config/enterprise-entitlements.ts](apps/sim/lib/core/config/enterprise-entitlements.ts)
- [apps/sim/lib/core/config/env-flags.test.ts](apps/sim/lib/core/config/env-flags.test.ts)
- [apps/sim/lib/core/config/env-flags.ts](apps/sim/lib/core/config/env-flags.ts)
- [apps/sim/lib/core/config/env.ts](apps/sim/lib/core/config/env.ts)
- [apps/sim/lib/core/config/feature-flags.test.ts](apps/sim/lib/core/config/feature-flags.test.ts)
- [apps/sim/lib/core/config/feature-flags.ts](apps/sim/lib/core/config/feature-flags.ts)
- [helm/sim/.claude/skills/sim-helm/references/values-model.md](helm/sim/.claude/skills/sim-helm/references/values-model.md)
- [helm/sim/Chart.yaml](helm/sim/Chart.yaml)
- [helm/sim/README.md](helm/sim/README.md)
- [helm/sim/examples/values-aws.yaml](helm/sim/examples/values-aws.yaml)
- [helm/sim/examples/values-azure.yaml](helm/sim/examples/values-azure.yaml)
- [helm/sim/examples/values-copilot.yaml](helm/sim/examples/values-copilot.yaml)
- [helm/sim/examples/values-development.yaml](helm/sim/examples/values-development.yaml)
- [helm/sim/examples/values-existing-secret.yaml](helm/sim/examples/values-existing-secret.yaml)
- [helm/sim/examples/values-external-db.yaml](helm/sim/examples/values-external-db.yaml)
- [helm/sim/examples/values-gcp.yaml](helm/sim/examples/values-gcp.yaml)
- [helm/sim/examples/values-production.yaml](helm/sim/examples/values-production.yaml)
- [helm/sim/examples/values-whitelabeled.yaml](helm/sim/examples/values-whitelabeled.yaml)
- [helm/sim/templates/NOTES.txt](helm/sim/templates/NOTES.txt)
- [helm/sim/templates/_helpers.tpl](helm/sim/templates/_helpers.tpl)
- [helm/sim/templates/certificate-postgresql.yaml](helm/sim/templates/certificate-postgresql.yaml)
- [helm/sim/templates/configmap-branding.yaml](helm/sim/templates/configmap-branding.yaml)
- [helm/sim/templates/deployment-app.yaml](helm/sim/templates/deployment-app.yaml)
- [helm/sim/templates/deployment-copilot.yaml](helm/sim/templates/deployment-copilot.yaml)
- [helm/sim/templates/deployment-ollama.yaml](helm/sim/templates/deployment-ollama.yaml)
- [helm/sim/templates/deployment-realtime.yaml](helm/sim/templates/deployment-realtime.yaml)
- [helm/sim/templates/external-secret-app.yaml](helm/sim/templates/external-secret-app.yaml)
- [helm/sim/templates/external-secret-copilot.yaml](helm/sim/templates/external-secret-copilot.yaml)
- [helm/sim/templates/external-secret-external-db.yaml](helm/sim/templates/external-secret-external-db.yaml)
- [helm/sim/templates/external-secret-postgresql.yaml](helm/sim/templates/external-secret-postgresql.yaml)
- [helm/sim/templates/ingress-internal.yaml](helm/sim/templates/ingress-internal.yaml)
- [helm/sim/templates/ingress.yaml](helm/sim/templates/ingress.yaml)
- [helm/sim/templates/job-copilot-migrations.yaml](helm/sim/templates/job-copilot-migrations.yaml)
- [helm/sim/templates/networkpolicy.yaml](helm/sim/templates/networkpolicy.yaml)
- [helm/sim/templates/poddisruptionbudget.yaml](helm/sim/templates/poddisruptionbudget.yaml)
- [helm/sim/templates/secrets-app.yaml](helm/sim/templates/secrets-app.yaml)
- [helm/sim/templates/secrets-copilot.yaml](helm/sim/templates/secrets-copilot.yaml)
- [helm/sim/templates/services.yaml](helm/sim/templates/services.yaml)
- [helm/sim/templates/statefulset-copilot-postgres.yaml](helm/sim/templates/statefulset-copilot-postgres.yaml)
- [helm/sim/templates/statefulset-postgresql.yaml](helm/sim/templates/statefulset-postgresql.yaml)
- [helm/sim/templates/telemetry.yaml](helm/sim/templates/telemetry.yaml)
- [helm/sim/tests/env-null-deletion_test.yaml](helm/sim/tests/env-null-deletion_test.yaml)
- [helm/sim/tests/networkpolicy_test.yaml](helm/sim/tests/networkpolicy_test.yaml)
- [helm/sim/tests/schema-secret-length_test.yaml](helm/sim/tests/schema-secret-length_test.yaml)
- [helm/sim/tests/smoke_test.yaml](helm/sim/tests/smoke_test.yaml)
- [helm/sim/tests/values/preset-free-limits.yaml](helm/sim/tests/values/preset-free-limits.yaml)
- [helm/sim/tests/values/unset-free-limits.yaml](helm/sim/tests/values/unset-free-limits.yaml)
- [helm/sim/values.schema.json](helm/sim/values.schema.json)
- [helm/sim/values.yaml](helm/sim/values.yaml)
- [packages/testing/src/mocks/env-flags.mock.ts](packages/testing/src/mocks/env-flags.mock.ts)

</details>



This document provides a comprehensive guide to the configuration system in Sim Studio. It covers how the platform manages settings across different deployment scenarios, from local development to production-grade Kubernetes clusters.

This is a parent configuration page. For detailed reference information, see the child pages:
- [Environment Variables](#9.1) — Comprehensive list of environment variables: database, authentication, AI providers, feature flags, and deployment settings.
- [Next.js Configuration](#9.2) — Documentation of `next.config.ts`: image handling, headers, redirects, rewrites, and server external packages.
- [Feature Flags & Runtime Config](#9.3) — Explanation of runtime configuration, feature toggles, and environment-based settings.
- [Redis & Caching Configuration](#9.4) — Documentation of Redis configuration, rate limiter storage backends, budgets, and pub/sub usage in app and realtime services.

Sources: `[apps/sim/lib/core/config/env.ts:1-128]()`, `[helm/sim/values.yaml:60-130]()`, `[apps/sim/lib/core/config/feature-flags.ts:1-149]()`

---

## Purpose and Scope

Sim Studio's configuration system is designed for flexibility, security, and type safety. It ensures sensitive secrets are handled appropriately while enabling the platform to adapt to diverse infrastructures including local Docker, Kubernetes, Railway, and custom VPS setups.

Key design aspects include:

- **Type-Safe Environment Variables**: Environment variables are validated using Zod schemas via `@t3-oss/env-nextjs`, primarily defined in `apps/sim/lib/core/config/env.ts`. This runtime validation prevents misconfiguration and enhances developer experience `[apps/sim/lib/core/config/env.ts:10-108]()`.
- **Monorepo Shared Configuration**: Configuration is consistently shared across multiple apps like `sim` and `realtime` through shared packages and workspace tooling to reduce duplication and mistakes `[apps/sim/lib/core/config/env.ts:109-128]()`.
- **Deployment Agnostic Patterns**: Support exists for `.env` files in local dev, multi-stage Docker builds for container production, Helm chart values in Kubernetes deployments, and CI/CD environment injection `[helm/sim/values.yaml:60-130]()`.
- **Feature Flag System**: Feature toggles and environment-based gating are centrally managed in `feature-flags.ts` with AWS AppConfig support on hosted deployments, allowing fine-grained rollout controls `[apps/sim/lib/core/config/feature-flags.ts:48-149]()`.

Sources: `[apps/sim/lib/core/config/env.ts:10-128]()`, `[apps/sim/lib/core/config/feature-flags.ts:48-149]()`, `[helm/sim/values.yaml:60-130]()`

---

## Configuration Architecture

Sim Studio’s configuration transforms raw environment inputs into typed runtime values consumed throughout the app. This transformation occurs in multiple stages — from deployment artifacts or environment files, through runtime hydration, to application logic.

### Configuration Flow Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Environment_Space"
        EnvFile[".env File"] --> ProcessEnv["process.env"]
        K8sSecrets["Kubernetes Secrets"] --> RuntimeEnv["Runtime Env"]
    end

    subgraph "Code_Entity_Space"
        RuntimeEnv --> EnvTs["apps/sim/lib/core/config/env.ts"]
        EnvTs --> EnvFlags["apps/sim/lib/core/config/env-flags.ts"]
        EnvTs --> FeatureFlagsTs["apps/sim/lib/core/config/feature-flags.ts"]
    end

    subgraph "Consumer_Space"
        EnvTs --> DrizzleORM["@sim/db via Drizzle ORM"]
        EnvFlags --> NextConfig["apps/sim/next.config.ts"]
        FeatureFlagsTs --> ApiMiddleware["API Middleware, UI Feature Flags"]
    end
```

- Raw environment variables come from `.env` files, Kubernetes secrets injected via `envFrom`, or CI workflows providing build-time arguments `[helm/sim/values.yaml:60-110]()`.
- Core type-safe environment configuration resides in `apps/sim/lib/core/config/env.ts`, exporting validated and memoized environment properties `[apps/sim/lib/core/config/env.ts:10-89]()`.
- Derived flags and feature toggles are computed in `apps/sim/lib/core/config/feature-flags.ts`, which can consult AWS AppConfig or fall back to environment secrets `[apps/sim/lib/core/config/feature-flags.ts:123-152]()`.
- Feature flags influence both server-side routes and client-side UI rendering, via hydration of public environment variables embedded in HTML `[apps/sim/lib/core/config/env.ts:39-102]()`.

Sources: `[apps/sim/lib/core/config/env.ts:10-89]()`, `[apps/sim/lib/core/config/feature-flags.ts:123-152]()`, `[helm/sim/values.yaml:60-110]()`

---

## Deployment Scenarios

### Local Development (Bun & Docker)

- Use the `.env` file pattern to specify environment variables (`[apps/sim/.env.example:1-99]()`).
- The monorepo orchestrates multiple services (`sim`, `realtime`, `trigger`) via Turborepo commands.
- Individual apps run with `next dev` or Bun commands.
- Local Redis and Postgres can be configured with default settings or switched to external services.

### Production (Docker & Kubernetes)

- The multi-stage Dockerfile builds a minimal production image for the Next.js standalone output, optimizing dependency pruning and native module handling.
- The Helm chart (`helm/sim/values.yaml`) manages detailed configuration of the main app container, real-time services, PostgreSQL StatefulSet or external databases, and optional components such as Copilot, Ollama, PII redaction, telemetry, and ingress.
- Secrets can be managed inline in Helm values, via external Kubernetes secrets, or integrated with External Secrets Operator.
- Production examples show enabling HA with replica counts > 1, resource limits/requests, and networking best practices for ingress and egress `[helm/sim/examples/values-production.yaml:1-218]()`, `[helm/sim/README.md:39-61]()`.
- Security best practices include generating robust secrets (`BETTER_AUTH_SECRET`, `ENCRYPTION_KEY`, etc.) and setting appropriate trusted proxy and allowed egress hosts/IPs `[helm/sim/values.yaml:60-123]()`.

Sources: `[apps/sim/.env.example:1-99]()`, `[helm/sim/values.yaml:60-130]()`, `[helm/sim/README.md:39-61]()`, `[helm/sim/examples/values-production.yaml:1-218]()`

---

## Configuration Entity Mapping

This diagram relates natural-language deployment elements and runtime configuration stores to the key code artifacts handling them.

```mermaid
graph LR
    subgraph "Environment_Variables"
        DBEnv["DATABASE_URL & Replicas"] --> DrizzleModule["@sim/db (apps/sim/lib/db)"]
        AuthEnv["BETTER_AUTH_SECRET & BETTER_AUTH_URL"] --> AuthModule["Authentication (apps/sim/lib/auth)"]
        RedisEnv["REDIS_URL & SOCKET URLs"] --> RealtimeService["Realtime Service (apps/realtime)"]
    end

    subgraph "Code_Entity_Space"
        DrizzleModule --> DbIndex["@sim/db/index.ts"]
        AuthModule --> AuthIndex["auth/index.ts"]
        RealtimeService --> RealtimeIndex["realtime/index.ts"]
        EnvConfig["apps/sim/lib/core/config/env.ts"] --> FeatureFlags["feature-flags.ts"]
    end

    subgraph "Deployment_Artifacts"
        HelmValues["Helm Chart Values"] --> K8sSecrets["Kubernetes Secrets"]
        EnvFiles[".env Files"] --> ProcessEnv["process.env"]
    end
```

Sources: `[apps/sim/lib/core/config/env.ts:110-128]()`, `[apps/sim/lib/core/config/feature-flags.ts:48-114]()`, `[helm/sim/values.yaml:60-122]()`

---

## Core Configuration Categories

The configuration system covers several primary categories, each backed by environment variables validated in `apps/sim/lib/core/config/env.ts`:

| Category          | Key Variables                                                                                   | Description                                                                                                                    |
|-------------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------|
| **Database**      | `DATABASE_URL`, `DATABASE_REPLICA_URL`, `DATABASE_URL_WEB`, `DATABASE_URL_TRIGGER`, `DATABASE_URL_REALTIME` | Connection strings for main and read replicas, with per-role overrides for app, trigger, and realtime workers. Role overrides optimize resource usage for each process `[apps/sim/lib/core/config/env.ts:114-126]()`. |
| **Authentication** | `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`                                                        | Secrets and URLs securing user authentication/session management through Better Auth service `[apps/sim/lib/core/config/env.ts:127-128]()`. |
| **Security**      | `ENCRYPTION_KEY`, `INTERNAL_API_SECRET`, `API_ENCRYPTION_KEY`                                   | Keys for sensitive encryption, internal API service authentication, and API key encryption at rest `[helm/sim/values.yaml:85-90]()`. |
| **AI Providers**  | `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OLLAMA_URL`                                            | API keys and endpoints for integrated AI model providers, supporting multiple backends `[apps/sim/.env.example:30-99]()`.        |
| **Real-time**     | `REDIS_URL`, `NEXT_PUBLIC_SOCKET_URL`, `SOCKET_SERVER_URL`                                     | Redis cache config, rate limiter storage backends, and WebSocket URLs for collaborative realtime features `[helm/sim/values.yaml:98-123]()`. |
| **Feature Flags** | Feature flag keys defined with fallback environment variables in `feature-flags.ts`             | Managed feature toggles supporting global rollout, org targeting, and admin overrides. Enables safe gradual deployment and experimentation `[apps/sim/lib/core/config/feature-flags.ts:48-114]()`. |

Sources: `[apps/sim/lib/core/config/env.ts:114-128]()`, `[helm/sim/values.yaml:85-123]()`, `[apps/sim/lib/core/config/feature-flags.ts:48-114]()`

---

## Child Pages

For granular technical instructions and detailed architecture for each sub-topic, refer to the child pages:

- **[Environment Variables](#9.1)** — Comprehensive list of environment variables: database, auth, AI providers, feature flags, deployment settings. The environment layer uses Zod to validate server and client environment contracts `[apps/sim/lib/core/config/env.ts:109-128]()`.
- **[Next.js Configuration](#9.2)** — Documentation of `next.config.ts`: images, headers, redirects, rewrites, server external packages, and proxy `[apps/sim/next.config.ts:1-150]()`.
- **[Feature Flags & Runtime Config](#9.3)** — Explanation of AppConfig-based feature flags, env-flags, public env hydration, and enterprise entitlements `[apps/sim/lib/core/config/feature-flags.ts:1-149]()`.
- **[Redis & Caching Configuration](#9.4)** — Documentation of Redis config, budgets, rate limiter storage backends, and pub/sub usage across app and realtime `[helm/sim/values.yaml:122-130]()`. 

Sources: `[apps/sim/lib/core/config/env.ts:109-128]()`, `[apps/sim/lib/core/config/feature-flags.ts:1-149]()`, `[helm/sim/values.yaml:122-130]()`

---

