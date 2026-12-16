<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 8 GitHub App Backend · fetched 2026-11-19 -->

# GitHub App Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github-app.md](docs/github-app.md)
- [src/app/brain-build.ts](src/app/brain-build.ts)
- [src/app/checkout.ts](src/app/checkout.ts)
- [src/app/identity.ts](src/app/identity.ts)
- [src/app/main.ts](src/app/main.ts)
- [src/app/review.ts](src/app/review.ts)
- [src/app/server.ts](src/app/server.ts)
- [src/brain/attach.ts](src/brain/attach.ts)
- [src/brain/connect.ts](src/brain/connect.ts)
- [src/legacy-args.ts](src/legacy-args.ts)
- [test/app-checkout.test.ts](test/app-checkout.test.ts)

</details>



The GitHub App backend is a server-side service responsible for automated pull request reviews (computing blast radii and posting markdown reports) and on-demand repository onboarding into Trail brains (`docs/github-app.md:1-128`, `src/app/server.ts:1-18`). It runs as a standalone `node:http` server designed for zero-trust environments: it evaluates code via deterministic static analysis (`tree-sitter`) without executing package managers, build scripts, or untrusted hooks (`src/app/checkout.ts:1-17`).

For deep technical dives into the individual components, refer to the child pages:
- [HTTP Server, Routes and Identity](#8.1) — createApp routing, webhook HMAC verification, page store, health, App JWT and installation tokens, work queue and events.
- [Review and Brain Build Workers](#8.2) — Checkout, review generation, review-process/worker child processes, brain-build worker and digest construction.

---

## 8.1. HTTP Server, Routes and Identity

The HTTP server layer provides a minimal, framework-free API surface using `node:http` (`src/app/server.ts:1-11`). It exposes endpoints for health checks (`/healthz`), signed interactive page rendering (`/p/:id`), GitHub webhook ingestion (`/webhook`), and authenticated remote brain building (`/brain/build`) (`src/app/server.ts:119-149`). 

To protect against GitHub's 10-second webhook timeout during intensive multi-minute code reviews, incoming webhook payloads are cryptographically verified using HMAC signatures, queued in memory via `WorkQueue`, and immediately acknowledged with a `202 Accepted` response (`src/app/server.ts:9-17`, `src/app/server.ts:131-149`). Authentication relies on signing short-lived JSON Web Tokens (JWTs) using the app's private RSA key, which are then exchanged for repository-scoped installation tokens managed by `InstallationTokens` (`src/app/identity.ts:1-44`).

For detailed implementation details, routing logic, and identity management, see [HTTP Server, Routes and Identity](#8.1).

### Architecture of HTTP Routing and Request Handling

```mermaid
graph TD
    Client["Incoming Request"] --> Server["src/app/server.ts:createServer"]
    Server --> Health{"GET /healthz"}
    Server --> Page{"GET /p/:id"}
    Server --> Webhook{"POST /webhook"}
    Server --> Build{"POST /brain/build"}
    
    Webhook --> Verify["src/app/identity.ts:verifySignature"]
    Verify --> Queue["src/app/queue.ts:WorkQueue"]
    Page --> Pages["src/app/pages.ts:PageStore"]
    Build --> Access["src/app/brain-build.ts:checkRepoAccess"]

    sub-graph "Sources"
    style Server fill:none
    end
```
Sources: `src/app/server.ts:119-149`, `src/app/identity.ts:1-44`

---

## 8.2. Review and Brain Build Workers

Review and build execution is isolated from the main HTTP event loop by running jobs in dedicated child processes (`src/app/server.ts:13-17`). When a pull request event is dispatched, `reviewPullRequest` clones the target branch into a temporary directory using strict containment flags: git hooks are disabled (`core.hooksPath=/dev/null`), terminal prompts are suppressed, and installation tokens are passed via headers rather than persisted in `.git/config` (`src/app/checkout.ts:64-98`).

The worker builds a structural code graph via `buildGraph`, computes the change blast radius against the base ref, names affected components, attaches codeowners, and posts a self-contained markdown report alongside a signed interactive viewer link (`src/app/review.ts:45-99`). Similarly, `buildRepoIntoBrain` extracts commit histories, issue threads, and exported symbols to construct a serialized `RepoDigest` without transmitting raw source code (`src/app/brain-build.ts:1-79`, `docs/github-app.md:104-113`).

For detailed execution workflows, checkout strategies, and child process workers, see [Review and Brain Build Workers](#8.2).

### Worker Isolation and Execution Pipeline

```mermaid
graph TD
    QueueJob["WorkQueue Dispatch"] --> ChildProc["src/app/review-process.ts:reviewInChildProcess"]
    ChildProc --> Checkout["src/app/checkout.ts:checkoutPullRequest"]
    Checkout --> GraphBuild["src/graph/build.ts:buildGraph"]
    GraphBuild --> Blast["src/blast/blast.ts:blastRadiusIn"]
    Blast --> Report["src/blast/render.ts:markdownReport"]
    Report --> Comment["src/app/review.ts:upsertComment"]

    sub-graph "Sources"
    style QueueJob fill:none
    end
```
Sources: `src/app/review.ts:45-99`, `src/app/checkout.ts:64-98`, `src/app/brain-build.ts:1-79`

---

