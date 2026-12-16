<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 6 Effect and Backend Patterns · fetched 2026-11-19 -->

# Effect and Backend Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/ATTRIBUTION.md](.claude/skills/effect-program-design/ATTRIBUTION.md)
- [.claude/skills/effect-program-design/SKILL.md](.claude/skills/effect-program-design/SKILL.md)

</details>



The Effect-TS programming model (`effect` and `@effect/*` packages) serves as the core runtime foundation across the HumanLayer (RIPTIDE) API, daemon, and shared backend packages. This page provides a high-level overview of how Effect governs our architecture—emphasizing type-safe error handling, dependency injection via Layers, platform abstractions, and reactive frontend state—while detailing the migration away from plain oRPC handlers toward robust, observable Effect programs.

For granular details on specific sub-topics, refer to the child pages:
- [Services, Layers and Errors](#6.1) — Service/Layer composition, tagged errors, observability and logging conventions (`packages/logger`), config and secrets handling.
- [Concurrency, Scheduling and Caching](#6.2) — Resource/concurrency management, workers and schedules, caching and batching, and HTTP client patterns in Effect services.
- [Persistence Boundaries and Platform](#6.3) — Repository/boundary patterns over Drizzle, platform abstractions (`@effect/platform`, `platform-node`), vendor/effect-orpc bridge and `effect-proper-lockfile`.
- [Effect Atom on the Frontend](#6.4) — `effect-atom` usage for reactive state in the UI and bridging Effect services into React.

---

## The Effect Programming Model in RIPTIDE

Effect-TS underpins our entire backend and shared package ecosystem. Rather than relying on unmanaged promises, thrown exceptions, or ambient configuration, all core operations are modeled as explicit `Effect<A, E, R>` values. This guarantees that:
1. **Errors are tracked in types (`E`)**: Expected failures are classified as tagged errors, ensuring callers must explicitly handle or propagate them [.claude/skills/effect-program-design/SKILL.md:59-62]().
2. **Dependencies are declared in `R`**: Services such as database clients, loggers, and filesystem access are injected via Effect's Context system rather than imported globally [.claude/skills/effect-program-design/SKILL.md:59-65]().
3. **Operations are observable**: Public modules use `Effect.fn` and `Effect.withSpan` to enforce structured logging and Sentry error capture [.claude/skills/effect-program-design/SKILL.md:64-74]().

```mermaid
title "Effect Core Architecture to Code Entities"
graph TD
    subgraph "Natural Language Space"
        A["Request Processing"] --> B["Error Management"]
        B --> C["Dependency Injection"]
    end
    subgraph "Code Entity Space"
        D["Effect.fn(\"domain.operation\")"] --> E["Schema.TaggedError"]
        E --> F["Context.Service & Layer.effect"]
    end
    A --> D
    B --> E
    C --> F
```
*Sources: [.claude/skills/effect-program-design/SKILL.md:1-103]()*

---

## Migration from Plain oRPC Handlers to Effect Services

Historically, routers in `apps/riptide-api` utilized plain oRPC handlers with ad-hoc error checking and unmanaged promise resolution. The system has migrated to a unified Effect-backed pattern where oRPC endpoints act purely as thin transport adapters that delegate directly to domain-shaped Effect services.

```mermaid
title "Transport to Effect Domain Boundary"
graph LR
    subgraph "Transport Layer"
        A["oRPC Router Endpoint"] --> B["Adapter Translation"]
    end
    subgraph "Effect Domain Space"
        B --> C["Effect.gen Domain Workflow"]
        C --> D["Context Service Layer"]
        D --> E["Drizzle Repository / Platform"]
    end
```
*Sources: [.claude/skills/effect-program-design/SKILL.md:1-103]()*

---

## Summary of Sub-Topics

### Services, Layers and Errors
Building deep modules where the interface hides implementation details. Collocating service tags, tagged errors, and live layers. Enforcing two-tier error handling (rich internal faults captured before narrowing to caller-actionable unions) and telemetry integration (`packages/logger`).
- For details, see [Services, Layers and Errors](#6.1).
*Sources: [.claude/skills/effect-program-design/SKILL.md:32-35]*

### Concurrency, Scheduling and Caching
Managing resources, scopes, workers, and schedules (`Effect.schedule`, retry/backoff policies), along with TTL caches and request deduplication within Effect services.
- For details, see [Concurrency, Scheduling and Caching](#6.2).
*Sources: [.claude/skills/effect-program-design/SKILL.md:40-44]*

### Persistence Boundaries and Platform
Bridging Drizzle database repositories with Effect models, using `@effect/platform` and `platform-node` for environment-neutral filesystem, process, and socket handling, and integrating the `effect-orpc` bridge.
- For details, see [Persistence Boundaries and Platform](#6.3).
*Sources: [.claude/skills/effect-program-design/SKILL.md:39-49]*

### Effect Atom on the Frontend
Leveraging `effect-atom` to bridge Effect-managed states, services, and reactive atoms into React UI components across the frontend applications.
- For details, see [Effect Atom on the Frontend](#6.4).
*Sources: [.claude/skills/effect-program-design/SKILL.md:50]*

---

