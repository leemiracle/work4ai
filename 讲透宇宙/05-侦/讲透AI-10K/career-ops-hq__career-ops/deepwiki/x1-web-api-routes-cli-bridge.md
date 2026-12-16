<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · extra page Web API Routes & CLI Bridge · fetched 2026-11-19 -->

# Web API Routes & CLI Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/company-key-corpus.json](tests/fixtures/company-key-corpus.json)
- [web/src/app/actions/registry.ts](web/src/app/actions/registry.ts)
- [web/src/app/api/assistant/route.ts](web/src/app/api/assistant/route.ts)
- [web/src/app/api/cv/ingest/route.ts](web/src/app/api/cv/ingest/route.ts)
- [web/src/app/api/explore/ai/route.ts](web/src/app/api/explore/ai/route.ts)
- [web/src/app/api/run/route.ts](web/src/app/api/run/route.ts)
- [web/src/app/api/status/route.ts](web/src/app/api/status/route.ts)
- [web/src/app/api/whats-new/route.ts](web/src/app/api/whats-new/route.ts)
- [web/src/lib/career-ops.ts](web/src/lib/career-ops.ts)
- [web/src/lib/cli-fencing-probe.mjs](web/src/lib/cli-fencing-probe.mjs)
- [web/src/lib/cli-fencing.mjs](web/src/lib/cli-fencing.mjs)
- [web/src/lib/clis.ts](web/src/lib/clis.ts)
- [web/src/lib/core/data-root.mjs](web/src/lib/core/data-root.mjs)
- [web/src/lib/core/normalize-text-key.mjs](web/src/lib/core/normalize-text-key.mjs)
- [web/src/lib/core/run-registry.ts](web/src/lib/core/run-registry.ts)
- [web/src/lib/core/text-key.ts](web/src/lib/core/text-key.ts)
- [web/src/lib/core/tracker-lock.ts](web/src/lib/core/tracker-lock.ts)
- [web/src/lib/run-cli-support.mjs](web/src/lib/run-cli-support.mjs)
- [web/src/lib/run-prompts.mjs](web/src/lib/run-prompts.mjs)
- [web/src/lib/spawn-cli.mjs](web/src/lib/spawn-cli.mjs)
- [web/src/lib/status-cli.mjs](web/src/lib/status-cli.mjs)
- [web/src/lib/whats-new-suppression.mjs](web/src/lib/whats-new-suppression.mjs)
- [web/src/lib/whats-new.mjs](web/src/lib/whats-new.mjs)
- [web/src/lib/worker-capabilities.mjs](web/src/lib/worker-capabilities.mjs)
- [web/tests/lib/cli-fencing-probe.test.mjs](web/tests/lib/cli-fencing-probe.test.mjs)
- [web/tests/lib/cli-fencing.test.mjs](web/tests/lib/cli-fencing.test.mjs)
- [web/tests/lib/clis-coverage.test.mjs](web/tests/lib/clis-coverage.test.mjs)
- [web/tests/lib/clis-permissions.test.mjs](web/tests/lib/clis-permissions.test.mjs)
- [web/tests/lib/data-root.test.mjs](web/tests/lib/data-root.test.mjs)
- [web/tests/lib/normalize-text-key.test.mjs](web/tests/lib/normalize-text-key.test.mjs)
- [web/tests/lib/run-cli-support.test.mjs](web/tests/lib/run-cli-support.test.mjs)
- [web/tests/lib/run-prompts.test.mjs](web/tests/lib/run-prompts.test.mjs)
- [web/tests/lib/spawn-cli.test.mjs](web/tests/lib/spawn-cli.test.mjs)
- [web/tests/lib/status-cli.test.mjs](web/tests/lib/status-cli.test.mjs)
- [web/tests/lib/tracker-lock-error-classification.test.mjs](web/tests/lib/tracker-lock-error-classification.test.mjs)
- [web/tests/lib/tracker-lock.test.mjs](web/tests/lib/tracker-lock.test.mjs)
- [web/tests/lib/whats-new-suppression.test.mjs](web/tests/lib/whats-new-suppression.test.mjs)
- [web/tests/lib/whats-new.test.mjs](web/tests/lib/whats-new.test.mjs)

</details>



This page details how the Career-Ops web application interacts with the underlying command-line interface (CLI) to perform various operations. It covers the `/api/run` route, the `career-ops.ts` utility, prompt generation, CLI process spawning, security fencing, worker capabilities, origin guarding, the status route, tracker locking, and the "What's New" feature. The web app acts as an orchestration layer, invoking the core Career-Ops engine rather than reimplementing its logic.

## The `/api/run` Route

The `/api/run` route [web/src/app/api/run/route.ts:25-26]() is the primary entry point for the web application to execute CLI commands. It handles `POST` requests and expects a JSON body containing `kind`, `input`, and `cliId`.

The `kind` parameter specifies the type of operation to perform, such as `evaluate`, `fix-portal`, or `pdf`. The `input` parameter provides the necessary data for the operation (e.g., a job URL for evaluation, a company name for `fix-portal`, or a report number for `pdf`). The `cliId` identifies the chosen AI CLI (e.g., "claude", "codex").

Before executing any command, the route performs several validation checks:
*   **Input and CLI ID:** Ensures `input` and `cliId` are provided [web/src/app/api/run/route.ts:33-35]().
*   **CLI Resolution:** Verifies that the specified `cliId` corresponds to a known and resolved CLI binary [web/src/app/api/run/route.ts:36-43]().
*   **Core Checkout Presence:** For operations like `evaluate` or `pdf`, it checks if the required core script (e.g., `modes/oferta.md` for `evaluate`, `generate-pdf.mjs` for `pdf`) exists within the `CAREER_OPS_ROOT` [web/src/app/api/run/route.ts:50-65](). This ensures the web app is pointing to a complete Career-Ops installation.
*   **Shell Safety for Company Names:** For `fix-portal` operations, it validates the company name using `isShellSafeCompanyName()` [web/src/app/api/run/route.ts:71-76]() to prevent shell injection vulnerabilities.
*   **CV Presence:** For `evaluate` and `pdf` operations, it requires `cv.md` to be present, as these operations are meaningless without a CV to score against or render [web/src/app/api/run/route.ts:79-85]().

For `pdf` operations, the route precomputes deterministic scratch and final paths for PDF generation using `resolvePdfPaths()` [web/src/app/api/run/route.ts:96-104](). It also resolves the `postedAt` date for evaluation from `data/pipeline.md` or `data/scan-history.tsv` to ensure accuracy [web/src/app/api/run/route.ts:106-115]().

The core logic involves building the prompt for the CLI using `buildPrompt()` [web/src/app/api/run/route.ts:116-116]() and then spawning the CLI process using `spawnHeadlessCli()` [web/src/app/api/run/route.ts:131-131](). The output of the CLI is streamed back to the client, and various events (status updates, tool calls, text output, token usage, errors) are parsed and sent as server-sent events (SSE).

### Data Flow for `/api/run`

```mermaid
graph TD
    A[Web UI Request] --> B{POST /api/run};
    B -- JSON Body: kind, input, cliId --> C[Input Validation];
    C -- Invalid Input --> D[400 Bad Request];
    C -- Valid Input --> E[Resolve CLI Binary (resolveCli)];
    E -- CLI Not Found --> F[404 Not Found];
    E -- CLI Found --> G[Check Core Checkout & Required Scripts];
    G -- Missing Script --> H[400 Missing Core];
    G -- Scripts Present --> I[Validate Company Name (isShellSafeCompanyName)];
    I -- Unsafe Name --> J[400 Unsafe Input];
    I -- Safe Name --> K[Check cv.md Presence];
    K -- CV Missing --> L[400 CV Required];
    K -- CV Present --> M[Resolve PDF Paths (if kind="pdf")];
    M --> N[Read Inbox & Scan Dates (readInbox, readScanDates)];
    N --> O[Build Prompt (buildPrompt)];
    O --> P[Spawn Headless CLI (spawnHeadlessCli)];
    P -- Stream Output --> Q[Parse CLI Events (parseClaudeEvent/parseCodexEvent/parseGrokEvent)];
    Q -- Events --> R[Stream to Web UI (SSE)];
    R -- Final Status/Report --> S[Update UI];
```
Sources:
- [web/src/app/api/run/route.ts:25-26]()
- [web/src/app/api/run/route.ts:33-35]()
- [web/src/app/api/run/route.ts:36-43]()
- [web/src/app/api/run/route.ts:50-65]()
- [web/src/app/api/run/route.ts:71-76]()
- [web/src/app/api/run/route.ts:79-85]()
- [web/src/app/api/run/route.ts:96-104]()
- [web/src/app/api/run/route.ts:106-115]()
- [web/src/app/api/run/route.ts:116-116]()
- [web/src/app/api/run/route.ts:131-131]()

## `career-ops.ts` Utilities

The `web/src/lib/career-ops.ts` file provides essential utilities for the web application to interact with the Career-Ops core.

*   **`careerOpsRoot()`**: This function resolves the root directory of the Career-Ops installation [web/src/lib/career-ops.ts:23-41](). In production, this is typically the parent directory of the `web` folder. In development, it can be overridden by `CAREER_OPS_ROOT` environment variable to point to a separate checkout.
*   **`rootScript(nameNoExt: string)`**: Returns the absolute path to a core script (e.g., `doctor.mjs`, `verify-portals.mjs`) [web/src/lib/career-ops.ts:50-54](). This is crucial for dynamically invoking core scripts without hardcoding paths that might be affected by Next.js bundling.
*   **`readInbox()`**: Parses `data/pipeline.md` to retrieve a list of `InboxJob` objects, representing jobs in the user's inbox [web/src/lib/career-ops.ts:91-120](). It handles positional and labeled segments in the markdown file.
*   **`readScanDates()`**: Reads `data/scan-history.tsv` to create a map of job URLs to their first seen dates [web/src/lib/career-ops.ts:132-147](). This provides freshness signals for job postings.
*   **`readMemory()`**: Reads the user's profile memory from `config/profile.yml` [web/src/lib/career-ops.ts:161-169]().
*   **`readLanguageConfig()`**: Reads the language configuration from `config/lang.yml` [web/src/lib/career-ops.ts:171-179]().

These functions ensure the web app can access and interpret the user's Career-Ops data files consistently with the CLI.

Sources:
- [web/src/lib/career-ops.ts:23-41]()
- [web/src/lib/career-ops.ts:50-54]()
- [web/src/lib/career-ops.ts:91-120]()
- [web/src/lib/career-ops.ts:132-147]()
- [web/src/lib/career-ops.ts:161-169]()
- [web/src/lib/career-ops.ts:171-179]()

## `run-prompts`

The `web/src/lib/run-prompts.mjs` module is responsible for constructing the exact prompts sent to the AI CLI for different operations. This is a critical component as it dictates the behavior of the AI agent.

*   **`buildPrompt({ kind, input, memory, today, postedAt, lang })`**: This function generates the prompt string based on the `kind` of operation.
    *   For `research` kind, it instructs the agent to investigate the user's portfolio and report strengths, explicitly forbidding submission or contact [web/src/lib/run-prompts.mjs:71-77]().
    *   For `pdf` kind, it guides the agent to tailor the CV content according to `modes/pdf.md` rules, inject keywords, reorder experience, and build the competency grid. Crucially, it instructs the agent to *emit the CV inline* using `CV_ENVELOPE_INSTRUCTION` and *not to save or edit any files* [web/src/lib/run-prompts.mjs:88-94](). This is a key security measure to prevent the AI from writing to the filesystem.
    *   For `fix-portal` kind, it provides instructions to run `verify-portals.mjs` and update `portals.yml` for a specific company, with strict limitations on what files can be edited [web/src/lib/run-prompts.mjs:97-99]().
    *   Every prompt includes a `VERDICT:` instruction for client-side parsing [web/tests/lib/run-prompts.test.mjs:74-83]().
    *   It also includes a direct no-submission clause for all relevant kinds [web/tests/lib/run-prompts.test.mjs:106-122]().
*   **`isShellSafeCompanyName(name)`**: This function validates company names to ensure they are safe to be interpolated into shell commands, preventing shell injection [web/src/lib/run-prompts.mjs:27-36]().

The prompts are designed to be explicit about the agent's role (e.g., "PROPOSER" for `research`), its read/write permissions, and the expected output format.

Sources:
- [web/src/lib/run-prompts.mjs:27-36]()
- [web/src/lib/run-prompts.mjs:71-77]()
- [web/src/lib/run-prompts.mjs:88-94]()
- [web/src/lib/run-prompts.mjs:97-99]()
- [web/tests/lib/run-prompts.test.mjs:74-83]()
- [web/tests/lib/run-prompts.test.mjs:106-122]()

## `spawn-cli`

The `web/src/lib/spawn-cli.mjs` module is responsible for spawning the headless CLI processes.

*   **`spawnHeadlessCli()`**: This function is the core of CLI invocation. It takes the CLI binary path, arguments, capabilities, and other options.
    *   It explicitly closes `stdin` for the spawned process [web/src/app/api/run/route.ts:1-4](), preventing the CLI from hanging while waiting for user input.
    *   It applies security fencing to the CLI arguments using `fenceArgs()` from `cli-fencing.mjs` [web/src/lib/cli-fencing.mjs:11-12](), ensuring the CLI operates within its defined permissions.
    *   It handles process timeouts and graceful termination.
    *   It streams `stdout` and `stderr` back to the caller, parsing events for structured CLIs (like Claude and Codex) and accumulating tokens.

This module is crucial for the secure and reliable execution of CLI commands from the web interface.

Sources:
- [web/src/app/api/run/route.ts:1-4]()
- [web/src/lib/cli-fencing.mjs:11-12]()

## `cli-fencing` and Probe

The `web/src/lib/cli-fencing.mjs` and `web/src/lib/cli-fencing-probe.mjs` modules implement the security fencing mechanism for AI CLIs. This is a critical security layer to restrict the actions of AI agents.

### `cli-fencing.mjs`

This module translates a worker's declared capabilities into specific permission flags for the chosen CLI.
*   **`FENCERS`**: This internal table defines how different CLIs (currently Claude and Codex) are fenced [web/src/lib/cli-fencing.mjs:17-20]().
*   **`fenceArgs({ cliId, args, capabilities })`**: This function takes the original CLI arguments and the worker's `capabilities` (e.g., `localReadOnly`, `networkReadOnly`, `workspaceWrite`) and modifies the arguments to enforce those capabilities.
    *   For **Codex**, it sets `sandbox_mode` to `read-only` or `workspace-write` and controls `network_access` [web/src/lib/cli-fencing.mjs:70-72](). It also adds `--ask-for-approval never` to prevent the CLI from prompting for user approval in a headless environment [web/src/lib/cli-fencing.mjs:90-92]().
    *   For **Claude**, it uses `verifyClaudeArgs()` [web/src/lib/cli-fencing.mjs:36-36]() to construct `--allowedTools` and `--disallowedTools` arguments based on the capabilities.
*   **`fencingReport({ cliId, cliName, capabilities })`**: This function generates a report on the fencing level (full, partial, none) for a given CLI and its capabilities [web/src/lib/cli-fencing.mjs:30-33](). This provides transparency to the user about the security posture of their chosen CLI.

The fencing mechanism is applied at the `spawnHeadlessCli` boundary, ensuring that all CLI invocations from the web app are subject to these restrictions.

### `cli-fencing-probe.mjs`

This module determines if a specific CLI binary on the user's machine supports the necessary fencing flags.
*   **`codexFencingSupported(binPath, { alsoRequiresInExec })`**: This function probes the Codex binary by running `--help` commands to check for the presence of required flags like `--sandbox`, `--ask-for-approval`, and `--search` [web/src/lib/cli-fencing-probe.mjs:22-28]().
*   **`readCliHelp(binPath, args)`**: Spawns the CLI with `--help` and captures its output to analyze supported flags [web/src/lib/cli-fencing-probe.mjs:63-66]().
*   **`helpSatisfiesFencing(help, routeExecFlags)`**: Parses the help text to verify that all required flags are declared [web/src/lib/cli-fencing-probe.mjs:101-102](). It fails closed, meaning if any required flag is missing or malformed, the CLI is considered unsupported for fencing.

This probe ensures that the web app only reports a CLI as "fenced" if the underlying binary actually supports the necessary security features.

```mermaid
graph TD
    A[Worker Capabilities (CAPS)] --> B{cli-fencing.mjs};
    B -- Translate to CLI-specific flags --> C[fenceArgs()];
    C -- Modified CLI Args --> D[spawnHeadlessCli()];
    D -- CLI Binary Path --> E{cli-fencing-probe.mjs};
    E -- Probe CLI with --help --> F[readCliHelp()];
    F -- Help Text --> G[helpSatisfiesFencing()];
    G -- Supported? --> H{codexFencingSupported()};
    H -- Yes --> I[Run Fenced CLI];
    H -- No --> J[Report Unsupported CLI];
```
Sources:
- [web/src/lib/cli-fencing.mjs:17-20]()
- [web/src/lib/cli-fencing.mjs:30-33]()
- [web/src/lib/cli-fencing.mjs:36-36]()
- [web/src/lib/cli-fencing.mjs:70-72]()
- [web/src/lib/cli-fencing.mjs:90-92]()
- [web/src/lib/cli-fencing-probe.mjs:22-28]()
- [web/src/lib/cli-fencing-probe.mjs:63-66]()
- [web/src/lib/cli-fencing-probe.mjs:101-102]()

## Worker Capabilities (`worker-capabilities.mjs`)

The `web/src/lib/worker-capabilities.mjs` module defines the granular permissions that can be granted to an AI worker. These capabilities are then translated by `cli-fencing.mjs` into CLI-specific arguments.

*   **`CAPS`**: An object defining various capability sets:
    *   `localReadOnly`: Allows reading local files but no network access or writes.
    *   `networkReadOnly`: Allows network fetches but no local writes.
    *   `webSearchOnly`: Allows web search (model's own tool) but keeps local filesystem read-only.
    *   `workspaceWrite`: Allows writing to the workspace and network access.

These capabilities are crucial for implementing the principle of least privilege, ensuring that AI agents only have the permissions necessary for their specific task. For example, a PDF generation worker (`pdf` kind) might only need `localReadOnly` to read `cv.md` and `modes/pdf.md`, while an evaluation worker (`evaluate` kind) might need `workspaceWrite` to persist reports.

Sources:
- [web/src/lib/worker-capabilities.mjs]()

## Origin Guard

The `web/src/app/api/run/route.ts` includes an origin guard to prevent cross-site request forgery (CSRF) attacks. It checks the `Origin` header of incoming requests. If the origin is not `null` (for same-origin requests) and does not match the expected `NEXT_PUBLIC_WEB_BASE_URL`, the request is rejected with a 403 Forbidden status [web/src/app/api/run/route.ts:140-150](). This ensures that only requests originating from the legitimate web application can invoke CLI commands.

Sources:
- [web/src/app/api/run/route.ts:140-150]()

## Status Route and Tracker Locking

The `web/src/app/api/status/route.ts` provides an endpoint to check the status of the Career-Ops system, including the tracker lock.

*   **`GET /api/status`**: This route returns information about the system's health and the state of the tracker lock.
*   **`acquireTrackerWrite()` and `releaseTrackerWrite()`**: These functions from `web/src/lib/core/run-registry.ts` are used to manage a global write lock on the `data/applications.md` file. This prevents race conditions and data corruption when multiple processes (e.g., web app and CLI) try to modify the tracker simultaneously.
    *   The `/api/run` route acquires this lock before operations that modify the tracker (like `evaluate` which adds a report and updates the tracker) and releases it upon completion or failure [web/src/app/api/run/route.ts:19-19]().
    *   The `web/src/lib/core/tracker-lock.ts` module implements the actual locking mechanism, using file-based locks to ensure atomicity.

This locking mechanism is crucial for maintaining data integrity in a local-first, multi-process environment.

```mermaid
graph TD
    A[Web UI] --> B{GET /api/status};
    B --> C[Check Tracker Lock Status];
    C -- Lock Acquired? --> D{Return Status: {locked: true/false}};

    E[Web UI (e.g., /api/run)] --> F[acquireTrackerWrite()];
    F -- Lock Acquired --> G[Perform Tracker-Modifying Operation];
    G -- Operation Complete/Failed --> H[releaseTrackerWrite()];
```
Sources:
- [web/src/app/api/run/route.ts:19-19]()
- [web/src/app/api/status/route.ts]()
- [web/src/lib/core/run-registry.ts]()
- [web/src/lib/core/tracker-lock.ts]()

## "What's New" (`whats-new.mjs`)

The `web/src/app/api/whats-new/route.ts` and `web/src/lib/whats-new.mjs` modules implement a mechanism to inform users about new features or updates.

*   **`GET /api/whats-new`**: This route returns a list of "What's New" entries that the user has not yet seen.
*   **`whatsNew()`**: This function from `web/src/lib/whats-new.mjs` reads the `whats-new.json` file, filters out entries that have been suppressed by the user (stored in `data/whats-new-suppressed.json`), and returns the remaining new items.
*   **`suppressWhatsNew(id)`**: This function marks a "What's New" entry as suppressed, preventing it from being shown again.

This feature helps keep users informed about changes and improvements in the Career-Ops system.

Sources:
- [web/src/app/api/whats-new/route.ts]()
- [web/src/lib/whats-new.mjs]()
- [web/src/lib/whats-new-suppression.mjs]()

---

