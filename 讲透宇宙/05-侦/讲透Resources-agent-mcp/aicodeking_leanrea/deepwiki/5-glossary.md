<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [bench/run.py](bench/run.py)
- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



This page serves as a technical reference defining core concepts, terms, file formats, environment variables, configuration files, and benchmark metrics used throughout the `leanrea` codebase and its evaluation framework.

## Core Terminology and Architecture Concepts

- **REA (Reverse Engineer Anything)**: An upstream multi-tool reverse-engineering ecosystem (`morluto/rea`) providing 207 MCP tools, a 25 MB npm package (`rea-agents`), and dedicated agent skills [README.md:3-5]().
- **MCP (Model Context Protocol)**: An open protocol allowing AI models to communicate with external tool servers. In the context of the benchmark, REA uses MCP to expose hundreds of tool schemas [README.md:5]().
- **arm**: A distinct experimental configuration tested in the benchmark harness (`none`, `leanrea`, and `rea`) [bench/BENCHMARK.md:5-9](). Defined and executed via `bench/run.py` [bench/run.py:1-7]().
- **task**: A specific benchmark target evaluation workload (`electron`, `native`, `go`, `deep`) paired with a regex evaluation key [bench/BENCHMARK.md:10-15](), [bench/run.py:9]().
- **ToolSearch**: Claude Code's deferred tool-loading mechanism. When active, it loads MCP tools dynamically on demand, mitigating part of the context overhead [README.md:44](), [bench/BENCHMARK.md:61]().
- **probe**: A batched or singular shell exploration command executed via Bash tool calls to inspect target structures, magic bytes, or file inventories [leanrea/SKILL.md:12-15]().
- **hits/key**: The automated validation mechanism where regular expressions defined in task definitions (`task["key"]`) are matched against the agent's final text output to score correctness (`hits`) [bench/run.py:44]().
- **miss**: A verification failure where an expected regex assertion (`task["key"]`) fails to match, or a partial identification occurs (e.g., naming an older IPC channel version) [README.md:24](), [bench/run.py:49]().
- **ctx_tokens**: Token usage telemetry measuring context size, input tokens, cache read/write tokens, and output tokens during execution and overhead probes [bench/BENCHMARK.md:55-64](), [bench/run.py:45-49]().

Sources: [README.md:3-5](), [bench/BENCHMARK.md:5-9](), [bench/run.py:1-49](), [leanrea/SKILL.md:12-18]()

### Diagram: Benchmark Execution and Tool Routing
The following diagram bridges natural language benchmark configurations to concrete code entities in `bench/run.py` and `leanrea/SKILL.md`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Benchmark Arm (none, leanrea, rea)"]
        B["Evaluation Task (electron, native, go, deep)"]
        C["Skill Prompt & Instructions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["bench/run.py:ARM, TID, REP"]:::code
        E["bench/tasks.json:task['prompt'], task['key']"]:::code
        F["leanrea/SKILL.md:Router & Rules"]:::code
        G["bench/run.py:subprocess.run(cmd)"]:::code
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G

    classDef code font-family:monospace;
```
Sources: [bench/run.py:1-28](), [leanrea/SKILL.md:1-58]()

---

## File Formats and Runtimes

- **asar**: Electron archive format (`.asar`). An uncompressed tar-like archive format used to bundle web assets and JavaScript code in desktop Electron applications [README.md:27](), [leanrea/SKILL.md:38](). Extracted using `@electron/asar` [leanrea/SKILL.md:29]() or analyzed via unpacked directories (`app.asar.unpacked/`) [README.md:13-14]().
- **Mach-O**: The standard binary executable, library, and object code format on macOS. Analyzed in `leanrea` using `otool`, `nm`, `lipo`, and `codesign` [README.md:37](), [leanrea/SKILL.md:41]().
- **TCC (Transparency, Consent, and Control)**: The macOS subsystem responsible for enforcing privacy permissions and access control. Referenced in native binary analysis tasks [README.md:28]().
- **IPC (Inter-Process Communication)**: Communication channels within Electron applications (`ipcMain`, `ipcRenderer`, `contextBridge`) linking the main and renderer processes [README.md:27](), [leanrea/SKILL.md:38]().
- **Hermes / bytenode**: JavaScript bytecode engines and packaging formats used in React Native (`index.android.bundle`) and Node.js (`.jsc`) [leanrea/SKILL.md:40](). Hermes bytecode requires decompilers like `hermes-dec`, while `bytenode` requires string extraction and runtime hooks.
- **ELF/PE**: Standard executable and linkable formats for Linux (ELF) and Windows PE (Portable Executable) binaries. Inspected via `readelf`, `objdump`, and `checksec` [leanrea/SKILL.md:43]().
- **WASM (WebAssembly)**: Binary instruction format for stack-based virtual machines, analyzed using WABT tools (`wasm-objdump`, `wasm2wat`, `wasm-decompile`) [leanrea/SKILL.md:49]().

Sources: [README.md:27-29](), [leanrea/SKILL.md:38-49]()

---

## Configuration and Environment Variables

- **`LEANREA_WORK`**: Environment variable specifying the working directory for benchmark target staging and workspace execution [README.md:102](), [bench/run.py:6](). Defaults to `./work` relative to the `bench/` directory [bench/run.py:6]().
- **`BENCH_MODEL`**: Environment variable determining the model identifier passed to Claude Code during benchmark runs (`claude -p --model <BENCH_MODEL>`) [bench/run.py:8](). Defaults to `sonnet` [bench/run.py:8]().
- **`rea-mcp.json`**: JSON configuration file defining the Model Context Protocol server parameters for loading upstream REA tools [README.md:105](), [bench/run.py:22]().
- **`rea_tools.json`**: Ignored local repository artifact representing serialized REA tool definitions (207 tools, ~3.35 MB) [README.md:11](), [bench/BENCHMARK.md:65]().

Sources: [README.md:11](), [bench/BENCHMARK.md:65](), [bench/run.py:6-22]()

### Diagram: Target Routing and Extraction Pipeline
The following diagram maps high-level target formats to concrete shell commands and file extraction paths executed during agent reconnaissance.

```mermaid
graph TD
    subgraph TargetInput["Target Format Detection"]
        H["Electron app.asar"]:::code
        I["Mach-O Binary"]:::code
        J["Go Binary"]:::code
    end

    subgraph CommandRouting["Fast-Path Execution"]
        K["npx -y @electron/asar extract app.asar X"]:::code
        L["otool -L / nm -gU / codesign -d"]:::code
        M["go version -m T"]:::code
    end

    subgraph OutputWorkspace["Workspace / Evidence Artifacts"]
        N["$TMPDIR/re/asar (Extracted JS/Node)"]:::code
        O["$TMPDIR/re/bin/dis.txt (Disassembly)"]:::code
        P["stdout Build Info & Modules"]:::code
    end

    H --> K --> N
    I --> L --> O
    J --> M --> P

    classDef code font-family:monospace;
```
Sources: [leanrea/SKILL.md:21-33](), [leanrea/SKILL.md:38-44]()

---

## Summary of Key Metrics and Entities

| Identifier / Symbol | Category | Description / Role | Source Citation |
| :--- | :--- | :--- | :--- |
| `LEANREA_WORK` | Env Variable | Staging directory path for targets and run workspaces | [bench/run.py:6]() |
| `BENCH_MODEL` | Env Variable | Target model selector for Claude Code headless runs | [bench/run.py:8]() |
| `rea-mcp.json` | Config File | MCP server registration file for REA tool integration | [bench/run.py:22]() |
| `tasks.json` | Benchmark Asset | Defines benchmark prompt text and regex evaluation keys | [bench/run.py:9]() |
| `SKILL.md` | Skill Definition | Core prompt definition containing rules, fast paths, and router | [leanrea/SKILL.md:1-58]() |
| `final.jsonl` | Results Output | Per-run telemetry recording wall time, turns, cost, and hits | [README.md:40](), [bench/run.py:46-50]() |

Sources: [README.md:40](), [bench/run.py:6-50](), [leanrea/SKILL.md:1-58]()