<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page security-guidance Test Suite · fetched 2026-11-22 -->

# security-guidance Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/security-guidance/tests/conftest.py](plugins/security-guidance/tests/conftest.py)
- [plugins/security-guidance/tests/test_base_url.py](plugins/security-guidance/tests/test_base_url.py)
- [plugins/security-guidance/tests/test_baseline_snapshot.py](plugins/security-guidance/tests/test_baseline_snapshot.py)
- [plugins/security-guidance/tests/test_custom_headers.py](plugins/security-guidance/tests/test_custom_headers.py)
- [plugins/security-guidance/tests/test_findings_delivery.py](plugins/security-guidance/tests/test_findings_delivery.py)
- [plugins/security-guidance/tests/test_gateway_sign_in.py](plugins/security-guidance/tests/test_gateway_sign_in.py)
- [plugins/security-guidance/tests/test_git_index_locks.py](plugins/security-guidance/tests/test_git_index_locks.py)
- [plugins/security-guidance/tests/test_inflight_reviews.py](plugins/security-guidance/tests/test_inflight_reviews.py)
- [plugins/security-guidance/tests/test_no_credentials_notice.py](plugins/security-guidance/tests/test_no_credentials_notice.py)
- [plugins/security-guidance/tests/test_review_model.py](plugins/security-guidance/tests/test_review_model.py)
- [plugins/security-guidance/tests/test_secret_renames.py](plugins/security-guidance/tests/test_secret_renames.py)
- [plugins/security-guidance/tests/test_slow_prompt_metrics.py](plugins/security-guidance/tests/test_slow_prompt_metrics.py)
- [plugins/security-guidance/tests/test_stop_scope_metrics.py](plugins/security-guidance/tests/test_stop_scope_metrics.py)
- [plugins/security-guidance/tests/test_temp_index_cleanup.py](plugins/security-guidance/tests/test_temp_index_cleanup.py)

</details>



## Purpose and scope

The `security-guidance` pytest suite exercises the plugin’s hook-facing behavior using temporary Git repositories, controlled environment variables, subprocesses, and local HTTP stubs. This page covers the test infrastructure and the supplied tests for gateway and credential handling, Git diff and rename behavior, in-flight reviews, metrics, and temporary-index cleanup. The supplied files are part of a larger suite; the additional files identified for this cluster include `test_review_model.py` and `test_baseline_snapshot.py`. [plugins/security-guidance/tests/conftest.py:16-47](); [plugins/security-guidance/tests/conftest.py:126-176](); [plugins/security-guidance/tests/test_review_model.py:1-1](); [plugins/security-guidance/tests/test_baseline_snapshot.py:1-1]()

Sources: `plugins/security-guidance/tests/conftest.py`; `plugins/security-guidance/tests/test_review_model.py`; `plugins/security-guidance/tests/test_baseline_snapshot.py`

## Test harness and shared fixtures

### Repository, Git, and hook helpers

`conftest.py` centralizes setup used by hook tests. It resolves `HOOKS_DIR` and `HOOK_SCRIPT` from the test directory, then adds the hooks directory to `sys.path`, allowing tests to import hook modules as well as invoke the hook script directly. [plugins/security-guidance/tests/conftest.py:16-19]()

The `GIT_ENV` mapping assigns predictable author and committer identities and disables global and system Git configuration. The `git()` helper runs Git with this environment and asserts success. `make_repo()` initializes a `main` branch, disables commit signing, writes the supplied files, and creates an initial commit. `commit_file()` stages and commits a file and returns its resulting SHA and commit output. [plugins/security-guidance/tests/conftest.py:21-61]()

The common fixtures and helpers form a repeatable hook test harness:

| Entity | Role |
|---|---|
| `workspace` | Creates a workspace containing a committed repository and a `node_modules/junk` directory. |
| `_no_net_err_from_an_earlier_test` | An autouse fixture that resets `_base._USAGE["net_err"]`, preventing in-process tests from inheriting a prior network error. |
| `_Stub` / `stub_api` | Runs a local HTTP server, records request paths and bodies, can delay or fail requests, and returns a stub message response containing configurable vulnerability results. |
| `hook_env` | Constructs a controlled environment with a temporary state directory, test API key, local stub base URL, proxy bypass, and explicit review-related settings. |
| `run_hook()` | Starts `security_reminder_hook.py` in a subprocess, supplies JSON on stdin, and returns its exit code, stdout, and stderr. |
| `metrics_of()` | Scans stdout for a JSON line containing `metrics` and returns that object. |
| `VULN_PY` / `STUB_VULN` | Provide representative vulnerable source and a structured command-injection finding for tests. |

[plugins/security-guidance/tests/conftest.py:64-86](); [plugins/security-guidance/tests/conftest.py:89-168](); [plugins/security-guidance/tests/conftest.py:171-196]()

### Hook subprocess data flow

The standard integration-test path is: prepare a temporary repository and environment; construct an event payload; run the hook subprocess; then inspect its output and any requests received by `stub_api`. The `hook_env` fixture removes potentially interfering credentials, proxy settings, provider flags, and plugin overrides before adding test-specific values. [plugins/security-guidance/tests/conftest.py:144-168]()

**Diagram: Shared pytest harness, from test intent to hook output**

Sources: `plugins/security-guidance/tests/conftest.py:16-19`; `plugins/security-guidance/tests/conftest.py:28-61`; `plugins/security-guidance/tests/conftest.py:126-176`; `plugins/security-guidance/tests/conftest.py:186-196`

```mermaid
flowchart LR
    Test["pytest test"] --> Repo["make_repo()"]
    Test --> Env["hook_env"]
    Repo --> Payload["event payload"]
    Env --> Run["run_hook()"]
    Payload --> Run
    Run --> Hook["security_reminder_hook.py"]
    Hook --> API["stub_api / _Stub"]
    Hook --> Output["stdout, stderr, return code"]
    Output --> Metrics["metrics_of(stdout)"]
    API --> Assertions["request and finding assertions"]
    Metrics --> Assertions
```

Sources: `plugins/security-guidance/tests/conftest.py:28-61`; `plugins/security-guidance/tests/conftest.py:126-176`; `plugins/security-guidance/tests/conftest.py:186-196`

### Natural-language test concerns mapped to code entities

The following diagram connects common test goals to the named fixtures and helpers used to implement them. For example, testing a “local API response” is expressed through `stub_api`, while testing a hook event uses `run_hook()` and a payload helper. [plugins/security-guidance/tests/conftest.py:126-176](); [plugins/security-guidance/tests/conftest.py:186-204]()

**Diagram: Test concerns to concrete harness entities**

Sources: `plugins/security-guidance/tests/conftest.py:126-176`; `plugins/security-guidance/tests/conftest.py:186-204`

```mermaid
flowchart TB
    Concern["Isolated Git state"] --> Entity1["make_repo()"]
    Concern2["Hook event execution"] --> Entity2["run_hook()"]
    Concern3["Controlled API behavior"] --> Entity3["stub_api"]
    Entity3 --> Handler["_Stub.do_POST()"]
    Concern4["Metric assertions"] --> Entity4["metrics_of(stdout)"]
    Concern5["Stable Git identity"] --> Entity5["GIT_ENV"]
    Concern6["Known vulnerable input"] --> Entity6["VULN_PY"]
    Concern7["Known finding response"] --> Entity7["STUB_VULN"]
```

Sources: `plugins/security-guidance/tests/conftest.py:21-61`; `plugins/security-guidance/tests/conftest.py:64-68`; `plugins/security-guidance/tests/conftest.py:89-120`; `plugins/security-guidance/tests/conftest.py:126-196`

## Credential, gateway, and endpoint tests

### Signed-in gateway sessions without hook credentials

`test_gateway_sign_in.py` tests sessions where Claude Code’s hooks receive no API credential, but a signed-in Claude CLI gateway session may permit review. `make_cli()` writes a fake CLI that records its arguments, working directory, and `SECURITY_GUIDANCE_DISABLE` value; it returns a configured response for `auth status --json` and fails other invocations. The parametrized sign-in test requires a JSON object indicating both `loggedIn: true` and `apiProvider: gateway`; malformed JSON, wrong field types, first-party provider data, and non-object responses do not qualify. [plugins/security-guidance/tests/test_gateway_sign_in.py:19-57](); [plugins/security-guidance/tests/test_gateway_sign_in.py:79-104]()

The tests also exercise CLI discovery and process edge cases. The supplied portion covers Windows lookup under the home directory’s `.local/bin`, the absence of PATH search in that Windows path, rejection of relative CLI paths, and the behavior when no CLI is available. The `no_credential` fixture clears provider and session-related environment variables, resets gateway caches, disables API credentials, and points the configured CLI path at a nonexistent file by default. [plugins/security-guidance/tests/test_gateway_sign_in.py:60-77](); [plugins/security-guidance/tests/test_gateway_sign_in.py:105-157]()

### Base URL and custom-header behavior

`test_base_url.py` verifies that unset or whitespace-only `ANTHROPIC_BASE_URL` resolves to `https://api.anthropic.com`, while a real value is trimmed and stripped of trailing slashes. A lone slash resolves to an empty string rather than silently selecting the default host. The tests also check that model probing, model listing, and message requests use the default endpoint for blank configuration, and that blank configuration is not reported as a gateway. [plugins/security-guidance/tests/test_base_url.py:11-38](); [plugins/security-guidance/tests/test_base_url.py:49-87]()

`test_custom_headers.py` checks parsing of `ANTHROPIC_CUSTOM_HEADERS`: valid name/value lines are trimmed, malformed or unsendable lines are ignored, and custom headers are included in auth headers. It checks that custom authorization can override the generated authorization header and that custom `anthropic-beta` lines do not replace the plugin’s required beta header. Its gateway integration test confirms that the gateway key reaches both `/v1/models` and `/v1/messages` requests, and that `gateway_cfg` is a numeric configuration indicator rather than a report of header names or values. [plugins/security-guidance/tests/test_custom_headers.py:11-51](); [plugins/security-guidance/tests/test_custom_headers.py:53-95]()

**Diagram: Gateway test paths mapped to test entities**

Sources: `plugins/security-guidance/tests/test_gateway_sign_in.py:19-57`; `plugins/security-guidance/tests/test_gateway_sign_in.py:79-104`; `plugins/security-guidance/tests/test_base_url.py:11-38`; `plugins/security-guidance/tests/test_custom_headers.py:11-40`; `plugins/security-guidance/tests/test_custom_headers.py:53-71`

```mermaid
flowchart LR
    SignIn["Signed-in gateway check"] --> CanReview["llm.can_review()"]
    CanReview --> CLI["make_cli()"]
    CLI --> AuthStatus["auth status --json"]
    Endpoint["Blank base URL"] --> BaseURL["_anthropic_base_url()"]
    BaseURL --> DefaultHost["https://api.anthropic.com"]
    Header["Gateway header"] --> CustomHeaders["_custom_headers()"]
    CustomHeaders --> Auth["_build_auth_headers()"]
    Auth --> Model["GET /v1/models"]
    Auth --> Message["POST /v1/messages"]
    Model --> GatewayCfg["gateway_cfg()"]
    Message --> GatewayCfg
```

Sources: `plugins/security-guidance/tests/test_gateway_sign_in.py:23-57`; `plugins/security-guidance/tests/test_gateway_sign_in.py:91-104`; `plugins/security-guidance/tests/test_base_url.py:11-38`; `plugins/security-guidance/tests/test_custom_headers.py:11-40`; `plugins/security-guidance/tests/test_custom_headers.py:53-96`

### Missing-credential notice behavior

`test_no_credentials_notice.py` isolates ambient environment settings that could affect whether a review runs, then builds test environments with or without credentials. The tests verify that the user-facing notice appears once, is suppressed for subsequent notices, and becomes eligible again after a week. They also check that the notice reflects relevant settings, does not promise pattern warnings when those are disabled, and does not appear when credentials are present, reviews are disabled, the event is outside a Git repository, or the state directory is unwritable. [plugins/security-guidance/tests/test_no_credentials_notice.py:14-52](); [plugins/security-guidance/tests/test_no_credentials_notice.py:54-151]()

The same file checks hook metrics for skipped Stop and commit reviews: missing credentials are reported with `no_creds`, with skip reasons asserted for Stop and commit/push review scenarios. It also asserts that no requests reach the API stub when credentials are absent. [plugins/security-guidance/tests/test_no_credentials_notice.py:154-174]()

Sources: `plugins/security-guidance/tests/test_no_credentials_notice.py`

## Git diff, baseline, and rename tests

### Secret-shaped filenames and rename origins

`test_secret_renames.py` focuses on a tracked file renamed from `deploy_rsa` to `settings.py`. It tests rename states created by a filesystem move, Git staging, a completed commit, and an amended commit. When another file contains code to review, the tests assert that the code reaches the stub API but the secret-shaped file contents do not. A rename-only review is expected to send no request and to report `skip_reason` 7. [plugins/security-guidance/tests/test_secret_renames.py:17-74]()

The in-process tests also check that Git path listings remain stable while `_secret_rename_origins` records the old secret-shaped name. `compute_v2_review_set()` is exercised to verify that the review set includes the origin and destination paths while excluding nested repositories. A simulated `E2BIG` error forces Git diff path lists to be split; the test checks that the old path remains paired in the generated diff commands and that parsed reviewed diffs omit the secret value. [plugins/security-guidance/tests/test_secret_renames.py:77-100](); [plugins/security-guidance/tests/test_secret_renames.py:102-149]()

### Baseline capture and index isolation

`test_git_index_locks.py` checks baseline capture through `diffstate.capture_git_baseline()`. The tests spy on `git add -u` to confirm the snapshot uses a temporary `GIT_INDEX_FILE`, leaves the repository’s real index unchanged, and cleans up temporary files. They also exercise cleanup after a simulated killed Git operation, capture while the real index has a lock, equality with a plain stash-created tree for staged and unstaged changes, clean-tree behavior, missing-index behavior, and linked worktrees. [plugins/security-guidance/tests/test_git_index_locks.py:73-159]()

Further supplied tests in that file cover “racily clean” edits and index stat behavior; the excerpt establishes that the test alters timestamps and refreshes the index before verifying the capture path. [plugins/security-guidance/tests/test_git_index_locks.py:162-174]()

### Temporary-index security and cleanup

`test_temp_index_cleanup.py` scopes temporary files under a test-owned root and checks `_temp_index()` and `_hook_tmpdir()`. The tests verify use of a private per-user directory with mode `0700`, cleanup of Git lock and stash sidecar files on normal exit and exceptions, preservation of a live copy during a sweep, and reclamation of stale files in both the private and bare temporary directories. [plugins/security-guidance/tests/test_temp_index_cleanup.py:15-23](); [plugins/security-guidance/tests/test_temp_index_cleanup.py:47-81](); [plugins/security-guidance/tests/test_temp_index_cleanup.py:83-109]()

Additional cases check that sweeping is restricted to eligible regular files and the intended owner, that a symlink or file at the predictable private-directory path is refused, that another owner’s directory is not accepted, and that systems without `getuid` fall back to the bare temporary directory. [plugins/security-guidance/tests/test_temp_index_cleanup.py:111-168]()

Sources: `plugins/security-guidance/tests/test_secret_renames.py`; `plugins/security-guidance/tests/test_git_index_locks.py`; `plugins/security-guidance/tests/test_temp_index_cleanup.py`

## Review concurrency and finding delivery

### In-flight review coordination

`test_inflight_reviews.py` models a review that holds a per-commit marker lock. `_held_by_another_review()` launches a helper process that imports `diffstate`, opens `.git/sg-inflight-<sha>`, and obtains the nonblocking exclusive lock. `_hook_in_background()` starts the hook with a JSON payload while leaving it running, enabling a push event to overlap a commit review. [plugins/security-guidance/tests/test_inflight_reviews.py:18-63]()

The tests create a bare remote, push a commit, and then trigger a push hook while the commit-review hook is delayed. They assert that the push sweep does not submit a second review for an in-flight commit, records the wait in `inflight_wait_s`, and leaves no marker afterward. Other cases cover a dead review whose marker remains without its lock, a review that ends without a verdict, and stopping the wait at the configured `SG_INFLIGHT_WAIT_S` limit. [plugins/security-guidance/tests/test_inflight_reviews.py:65-89](); [plugins/security-guidance/tests/test_inflight_reviews.py:91-153]()

The supplied excerpt also tests that the review wait and agentic race share a time budget, by patching hook timing constants and review functions, then asserting a timeout verdict and metrics. [plugins/security-guidance/tests/test_inflight_reviews.py:156-182]()

### Findings delivered through hook output

`test_findings_delivery.py` defines `_rewake_body()` to model the content Claude Code presents for an async-rewake hook: stderr if available, otherwise stdout. Commit tests configure the stub gateway with `STUB_VULN`, run a commit hook, and check that the finding is present in the rewake body and its summary/metrics, while inner-CLI warnings and SDK log text are not substituted for the finding. [plugins/security-guidance/tests/test_findings_delivery.py:15-25](); [plugins/security-guidance/tests/test_findings_delivery.py:28-54]()

The file also checks the Stop-event output path: `emit_metrics()` receives additional context, writes it to stderr, and emits JSON with a blocking decision and reason. A mocked `claude_agent_sdk` query sends an inner CLI stderr message through the configured callback, verifying that this warning is captured rather than leaking to the hook’s stderr. [plugins/security-guidance/tests/test_findings_delivery.py:56-88]()

Sources: `plugins/security-guidance/tests/test_inflight_reviews.py`; `plugins/security-guidance/tests/test_findings_delivery.py`

## Metrics and observability tests

### Stop review scope

`test_stop_scope_metrics.py` uses `_turn()` to model a prompt-start event, optional edit-tool events, optional file changes during the turn, and a Stop event. The tests assert `review_scope` values for edits inside and outside the repository, relative paths resolved against the session working directory, mixed edits, no edit-tool paths, skipped reviews, and repeated Stop reviews during the same turn. [plugins/security-guidance/tests/test_stop_scope_metrics.py:19-29](); [plugins/security-guidance/tests/test_stop_scope_metrics.py:44-103]()

The snapshot tests distinguish a missing prompt hook, a failed `git write-tree` snapshot, and a later successful snapshot. They also test a failed post-finding snapshot and subsequent turns, checking the resulting `review_scope` values and that the failed-snapshot state is cleared after a later real snapshot. [plugins/security-guidance/tests/test_stop_scope_metrics.py:118-157]()

### Slow prompt capture and privacy of metrics

`test_slow_prompt_metrics.py` inserts a shell-script `git` shim at the front of `PATH` to delay selected Git commands. Tests use these delays to distinguish baseline-capture time from untracked-file listing time, verify behavior when Stop review is off, and check indicators for missing baselines, failed snapshots, stalled Git, launcher probe duration, and WSL drive mounts. [plugins/security-guidance/tests/test_slow_prompt_metrics.py:12-41](); [plugins/security-guidance/tests/test_slow_prompt_metrics.py:44-109](); [plugins/security-guidance/tests/test_slow_prompt_metrics.py:147-168]()

The tests also check that fast prompts produce no output, portable output on other hosts remains quiet, metric rows contain neither repository nor temporary paths, and metric keys and values follow constrained formats. A fast-versus-slow comparison verifies that timing instrumentation preserves the same captured baseline tree and untracked-file list. [plugins/security-guidance/tests/test_slow_prompt_metrics.py:101-145]()

`test_custom_headers.py` checks that `gateway_cfg` is numeric and contains no header names or values; it also verifies that rows without API calls omit that metric. `test_findings_delivery.py` checks that vulnerability counts and rewake summaries accompany finding delivery. [plugins/security-guidance/tests/test_custom_headers.py:73-95](); [plugins/security-guidance/tests/test_findings_delivery.py:42-54]()

Sources: `plugins/security-guidance/tests/test_stop_scope_metrics.py`; `plugins/security-guidance/tests/test_slow_prompt_metrics.py`; `plugins/security-guidance/tests/test_custom_headers.py`; `plugins/security-guidance/tests/test_findings_delivery.py`

## Test coverage map

| Concern | Representative test file | Key test entities and assertions |
|---|---|---|
| Shared fixtures and subprocess harness | `conftest.py` | `make_repo()`, `hook_env`, `stub_api`, `run_hook()`, `metrics_of()` |
| Gateway sign-in without hook credentials | `test_gateway_sign_in.py` | Fake CLI, `auth status --json`, sign-in validation and CLI discovery |
| Missing credentials and user notice | `test_no_credentials_notice.py` | Notice state, expiry, suppression conditions, `no_creds` metrics |
| Base URL normalization | `test_base_url.py` | `_anthropic_base_url()`, default host, gateway classification |
| Custom gateway headers | `test_custom_headers.py` | `_custom_headers()`, `_build_auth_headers()`, gateway request assertions |
| Secret-shaped rename filtering | `test_secret_renames.py` | `_secret_rename_origins`, `compute_v2_review_set()`, diff splitting |
| In-flight commit review coordination | `test_inflight_reviews.py` | Marker locks, push sweep, wait limits, race timeout metrics |
| Finding delivery to Claude | `test_findings_delivery.py` | Rewake output, Stop decision/reason, captured SDK stderr |
| Stop review-scope metrics | `test_stop_scope_metrics.py` | `review_scope` across edit paths and snapshot states |
| Slow prompt metrics | `test_slow_prompt_metrics.py` | Git shims, timing metrics, path-free metric rows |
| Temporary Git index safety | `test_git_index_locks.py`, `test_temp_index_cleanup.py` | Temporary index, cleanup, lock and private-directory behavior |

[plugins/security-guidance/tests/conftest.py:28-61](); [plugins/security-guidance/tests/conftest.py:126-196](); [plugins/security-guidance/tests/test_gateway_sign_in.py:79-157](); [plugins/security-guidance/tests/test_no_credentials_notice.py:54-174](); [plugins/security-guidance/tests/test_base_url.py:11-87](); [plugins/security-guidance/tests/test_custom_headers.py:11-95](); [plugins/security-guidance/tests/test_secret_renames.py:43-149](); [plugins/security-guidance/tests/test_inflight_reviews.py:99-182](); [plugins/security-guidance/tests/test_findings_delivery.py:28-88](); [plugins/security-guidance/tests/test_stop_scope_metrics.py:44-157](); [plugins/security-guidance/tests/test_slow_prompt_metrics.py:44-168](); [plugins/security-guidance/tests/test_git_index_locks.py:73-174](); [plugins/security-guidance/tests/test_temp_index_cleanup.py:47-168]()

Sources: `plugins/security-guidance/tests/conftest.py`; `plugins/security-guidance/tests/test_gateway_sign_in.py`; `plugins/security-guidance/tests/test_no_credentials_notice.py`; `plugins/security-guidance/tests/test_base_url.py`; `plugins/security-guidance/tests/test_custom_headers.py`; `plugins/security-guidance/tests/test_secret_renames.py`; `plugins/security-guidance/tests/test_inflight_reviews.py`; `plugins/security-guidance/tests/test_findings_delivery.py`; `plugins/security-guidance/tests/test_stop_scope_metrics.py`; `plugins/security-guidance/tests/test_slow_prompt_metrics.py`; `plugins/security-guidance/tests/test_git_index_locks.py`; `plugins/security-guidance/tests/test_temp_index_cleanup.py`

---

