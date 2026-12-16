<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 9 Telemetry, Privacy and Operations · fetched 2026-11-19 -->

# Telemetry, Privacy and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/blast-cache.yml](.github/workflows/blast-cache.yml)
- [.github/workflows/blast-pages.yml](.github/workflows/blast-pages.yml)
- [.github/workflows/blast.yml](.github/workflows/blast.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [TELEMETRY.md](TELEMETRY.md)
- [src/telemetry/contract.ts](src/telemetry/contract.ts)
- [test/telemetry-contract.test.ts](test/telemetry-contract.test.ts)

</details>



This page provides an architectural overview of graft's anonymous telemetry contract, release and continuous integration infrastructure, and validation framework. 

For deep technical dives into individual operational domains, refer to the following child pages:
- [Telemetry Contract and Pipeline](#9.1) — Allowlist `EVENTS`, bucketing, identity UUIDs, queue/flush/gate/sessions, stamping the key at install time.
- [CI/CD and Security Workflows](#9.2) — `ci.yml` multi-platform native builds, `blast`/`blast-pages`/`blast-cache` split-trust design, codeql, scorecard, dependabot, Docker/App Runner deploy.
- [Testing Strategy](#9.3) — `test/` layout, `run-tests.mjs` runner, helpers, probes, language-specific graph tests, regression and node24 probes.

---

## 9.1. Telemetry Contract and Pipeline

graft collects a restricted set of anonymous usage events to measure adoption performance, command utility, and runtime stability without compromising repository privacy. The telemetry system relies on a hard allowlist enforced directly in `src/telemetry/contract.ts` [src/telemetry/contract.ts:1-32] and documented in `TELEMETRY.md` [TELEMETRY.md:1-13]. 

To preserve user privacy, no source paths, custom error strings, or repository contents ever cross the wire. Numerical metrics are strictly compressed into predefined buckets via helper functions like `filesBucket()` and `durationBucket()`, while string parameters are validated against strict closed enums [src/telemetry/contract.ts:14-19]. Execution commands never block on network operations; events are appended locally and dispatched asynchronously by a detached background process [TELEMETRY.md:15-18].

```mermaid
graph TD
  sub5["Command / Execution"] -->|track event| node1["track() src/telemetry/track.ts"]
  node1 -->|validate against allowlist| node2["EVENTS src/telemetry/contract.ts"]
  node2 -->|drop unknown keys/values| node3["queue.ts Local Storage"]
  node3 -->|detached process flush| node4["PostHog API Endpoint"]

  style node1 fill:none,stroke:#000,stroke-width:1px
  style node2 fill:none,stroke:#000,stroke-width:1px
  style node3 fill:none,stroke:#000,stroke-width:1px
  style node4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Telemetry filtering and queuing flow from runtime execution to background delivery.*

For details on allowed event schemas, bucketing algorithms, and install-time key stamping, see [Telemetry Contract and Pipeline](#9.1).

Sources: `TELEMETRY.md:1-40`, `src/telemetry/contract.ts:1-32`, `test/telemetry-contract.test.ts:1-40`

---

## 9.2. CI/CD and Security Workflows

Continuous integration, packaging, and security automation are orchestrated via GitHub Actions workflows [.github/workflows/ci.yml:1-12]. The test suite executes across multiple native operating systems to validate platform-specific path separators and tree-sitter C++ addon compilation via `node-gyp` [.github/workflows/ci.yml:13-59].

Pull request reviews incorporate a split-trust architecture for blast-radius visualization. Because fork pull requests run with restricted read-only tokens, the pipeline separates computation (`blast.yml`) from publishing and commenting (`blast-pages.yml`), utilizing shared caching layers (`blast-cache.yml`) to ensure consistency without exposing secrets to untrusted code [.github/workflows/blast-pages.yml:1-24, .github/workflows/blast.yml:1-15].

```mermaid
graph TD
  sub1["GitHub Actions Push / PR"] --> node1[".github/workflows/ci.yml"]
  sub1 --> node2[".github/workflows/blast.yml"]
  sub1 --> node3[".github/workflows/blast-pages.yml"]
  sub1 --> node4[".github/workflows/blast-cache.yml"]
  
  node1 -->|matrix os build| node5["npm test"]
  node2 -->|compute radius| node6["graft-blast Action"]
  node3 -->|publish gh-pages| node7["PR Review Comment"]
  node4 -->|restore/save cache| node8["graft/ Cache Store"]

  style node1 fill:none,stroke:#000,stroke-width:1px
  style node2 fill:none,stroke:#000,stroke-width:1px
  style node3 fill:none,stroke:#000,stroke-width:1px
  style node4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: CI/CD workflow orchestration and trust boundaries.*

For a complete breakdown of multi-platform build matrices, split-trust comment management, security scanning, and deployment pipelines, see [CI/CD and Security Workflows](#9.2).

Sources: `.github/workflows/ci.yml:1-60`, `.github/workflows/blast-pages.yml:1-45`, `.github/workflows/blast-cache.yml:1-30`, `.github/workflows/blast.yml:1-25`

---

## 9.3. Testing Strategy

The test suite validates engine correctness, schema constraints, and integration boundaries across a comprehensive layout under the `test/` directory. Automated tests leverage custom runner utilities and helper harnesses to simulate temporary repositories and verify deterministic code-graph extraction.

Specialized regression suites, such as `test/telemetry-contract.test.ts` and `test/generic-node24.test.ts`, ensure strict compliance with telemetry boundaries and compatibility across major Node.js runtimes [.github/workflows/ci.yml:60-80, test/telemetry-contract.test.ts:1-40].

```mermaid
graph TD
  sub2["Test Execution Runner"] --> node1["run-tests.mjs"]
  node1 --> node2["test/telemetry-contract.test.ts"]
  node1 --> node3["test/generic-node24.test.ts"]
  node1 --> node4["test/helpers.ts tmpRepo()"]
  
  node2 -->|assert allowlist| node5["src/telemetry/contract.ts"]
  node3 -->|exercise WASM| node6["Tree-sitter Grammars"]

  style node1 fill:none,stroke:#000,stroke-width:1px
  style node2 fill:none,stroke:#000,stroke-width:1px
  style node3 fill:none,stroke:#000,stroke-width:1px
  style node4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Testing framework organization and validation probes.*

For details on test file layouts, runner mechanisms, and language-specific graph probes, see [Testing Strategy](#9.3).

Sources: `.github/workflows/ci.yml:60-80`, `test/telemetry-contract.test.ts:1-75`

---

