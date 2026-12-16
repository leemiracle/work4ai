<!-- source: DeepWiki mcp.deepwiki.com · repo mnfst/awesome-free-llm-apis · page 4 Verification Harness · fetched 2026-11-19 -->

# Verification Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.verify/report-2026-07-30-v2.json](.verify/report-2026-07-30-v2.json)
- [scripts/verify-providers.js](scripts/verify-providers.js)

</details>



The Verification Harness is an automated health-check system designed to validate the availability, response schema, and operational status of every provider and model registered in the catalog. Executed via `scripts/verify-providers.js`, the harness queries providers using configured API keys, tests individual models against live endpoints, classifies error states, and emits structured health reports into the `.verify/` directory.

Sources: `scripts/verify-providers.js:1-6`, `.verify/report-2026-07-30-v2.json:1-15`

## 4.1. `verify-providers.js` Internals

The harness core script (`scripts/verify-providers.js`) manages command-line arguments, securely loads environment keys from `.env.verify`, and dispatches requests through provider-specific callers. It supports standard OpenAI-compatible endpoints as well as custom payload structures for services like Google Gemini, Cohere, Cloudflare, and Ollama. The engine includes timeout handling, retry logic, and base URL pings to establish precise operational verdicts (`PASS`, `FAIL`, `SKIPPED`, `UNKNOWN`).

For deep technical details on CLI flags, environment key loading, provider-specific request handlers, retry logic, and error classification classes, see [verify-providers.js Internals](#4.1).

```mermaid
graph TD
    A["CLIArguments"] --> B["scripts/verify-providers.js"]
    C[".env.verify"] --> B
    B --> D["httpRequest()"]
    D --> E["classify()"]
    E --> F["verdict()"]
```
Sources: `scripts/verify-providers.js:16-64`, `scripts/verify-providers.js:74-100`, `scripts/verify-providers.js:114-146`

Sources: `scripts/verify-providers.js:1-169`

## 4.2. Verification Reports (`.verify/`)

The verification run serializes its findings into structured JSON artifacts stored within the `.verify/` directory. These reports capture comprehensive metadata including `modelResults`, `baseUrlChecks`, latency measurements, HTTP status codes, and specific error classes. Additionally, auxiliary state files like `state.json` track historical trends to help maintainers monitor API reliability over time and diagnose intermittent regressions.

For deep technical details on the report JSON schema, state tracking, sample reports, and how to interpret failure verdicts, see [Verification Reports (.verify/)](#4.2).

```mermaid
graph TD
    A["HealthCheckRun"] --> B["scripts/verify-providers.js"]
    B --> C["modelResults"]
    B --> D["baseUrlChecks"]
    C --> E[".verify/ report-YYYY-MM-DD.json"]
    D --> E
    B --> F[".verify/ state.json"]
```
Sources: `scripts/verify-providers.js:1-6`, `.verify/report-2026-07-30-v2.json:1-15`

Sources: `.verify/report-2026-07-30-v2.json:1-50`

---

