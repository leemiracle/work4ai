<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 4 Runtime: serve and start · fetched 2026-12-07 -->

# Runtime: serve and start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve](serve)
- [start](start)
- [tests/test_serve_decimal.py](tests/test_serve_decimal.py)
- [tests/test_serve_range.py](tests/test_serve_range.py)
- [tests/test_start_options.py](tests/test_start_options.py)

</details>



## Purpose and Scope

The runtime layer of `openset-llm` provides robust wrapper scripts around the underlying `llama-server` engine, facilitating inference execution, parameter safety validation, multi-stream allocation, and seamless web UI initialization. This page offers a high-level overview of the launcher wrappers (`serve` and `start`), their configuration flags, and integer validation pipelines.

For deep technical details, flag reference ranges, and launcher mechanics, refer to the child pages:
- [./serve Flags and Validation](#4.1)
- [./start Launcher and Web UI](#4.2)

```mermaid
graph TD
    User["User Command ./start"] --> StartScript["Launcher Wrapper (start)"]
    StartScript --> CheckInstall{"Binary and Model Exist?"}
    CheckInstall -- "No" --> InstallScript["install.sh"]
    CheckInstall -- "Yes" --> PollHealth["Readiness Polling (/health)"]
    PollHealth --> OpenBrowser["Browser Launch (xdg-open / wslview)"]
    PollHealth --> ExecServe["Process Replacement (exec serve)"]
    ExecServe --> ServeScript["Engine Wrapper (serve)"]
    ServeScript --> LlamaServer["Engine Binary (llama-server)"]
```
Sources: [serve:1-110](), [start:1-44]()

---

## Launcher Architecture and Execution Flow

The runtime utilities are designed for zero-friction deployment on resource-constrained hardware. The `start` script [start:1-44]() acts as an entry point for end users, ensuring that required model files and engine binaries are present [start:19-22]() before handing control over to `serve` [serve:1-212] via process replacement (`exec`) [start:43-44](). 

```mermaid
graph TD
    CLI["CLI Arguments (--ctx, --multi, --threads)"] --> ServeParsing["Option Parsing Loop (serve)"]
    ServeParsing --> NumericSanity["Leading Zero Strip & Decimal Check"]
    NumericSanity --> BoundsCheck{"Exceeds 2147483647?"}
    BoundsCheck -- "Yes" --> ExitError["Exit with Error Code 2"]
    BoundsCheck -- "No" --> Validated["Safe Integer Assignment"]
    Validated --> TestCoverage["Tested by test_serve_range.py & test_serve_decimal.py"]
```
Sources: [serve:28-73](), [tests/test_serve_range.py:11-60](), [tests/test_serve_decimal.py:11-33]()

---

## Sub-Topics and Child Pages

### `./serve Flags and Validation`
The `serve` script handles configuration parsing, flag normalization, memory-budget enforcement, and multi-stream context allocation before invoking `llama-server`. It implements strict input sanitization to prevent octal interpretation errors and integer overflows.

For complete coverage of context bounds, quantization caches (`--kv8`, `--kv6`, `--kv5`), speculative decoding flags, and parsing test suites, see [./serve Flags and Validation](#4.1).

Sources: [serve:1-110](), [tests/test_serve_range.py:11-60](), [tests/test_serve_decimal.py:11-33]()

### `./start Launcher and Web UI`
The `start` script manages the first-run installation bootstrap, background readiness probing against the server's `/health` endpoint, cross-platform web browser launching, and terminal signal handling.

For details on readiness polling intervals, `--host` and `--no-webui` options, build-from-source pathways, and smoke test integration, see [./start Launcher and Web UI](#4.2).

Sources: [start:1-44](), [tests/test_start_options.py:12-54]()

---

