<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/public/index.html](site/public/index.html)
- [site/public/site.css](site/public/site.css)
- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/cli.py](src/decompnet/app/cli.py)
- [src/decompnet/app/engine.py](src/decompnet/app/engine.py)
- [src/decompnet/app/forkengine.py](src/decompnet/app/forkengine.py)
- [src/decompnet/app/server.py](src/decompnet/app/server.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)

</details>



## Purpose and Scope
This document defines domain terminology and codebase-specific jargon used throughout `decomp.wtf` (`decompnet`). It provides exact code pointers, data flow descriptions, and structural roles for key classes, modules, and external toolchain integrations.

---

## Core Concepts and Coordination

### Matching Decompilation
The process of reverse-engineering a compiled binary back into high-level C/C++ source code such that, when compiled with the original compiler, it produces bit-for-bit identical machine code. In `decomp.wtf`, match verification is enforced by comparing compiled object output against target segments using byte-by-byte or object diffing engines [src/decompnet/app/engine.py:1-12]().

### Claim / Lease
A temporary, exclusive reservation on a specific function assigned to an agent to prevent race conditions when multiple agents run in parallel. Claims carry a Time-To-Live (`CLAIM_TTL`) and enter a cooldown period upon release [src/decompnet/network.py:25-28]().
- **Implementation:** Managed by `Network` methods in `src/decompnet/network.py:72-113` and stored via `Store`.

### Attempt
A record of a compilation trial for a specific function. Each attempt stores the source code snapshot, compiler flags, and the resulting score (where score `0` denotes an exact byte-for-byte match).
- **Implementation:** Handled via `compile_source` and evaluated through `scoring.py` [src/decompnet/network.py:19-24]().

### `context.h`
A shared header file containing foundational type definitions (`s8`, `u32`, `f32`, etc.), macros (`NULL`, `TRUE`, `FALSE`, `ARRAY_COUNT`), and common declarations. Agents modify `context.h` using `edit_context` to propagate discovered structs and prototypes to subsequent compilation tasks [src/decompnet/app/engine.py:86-109]().

### Twins
Identical functions appearing multiple times within a binary. When one instance of a twin is successfully matched, its code propagation engine automatically transfers the solution to its counterparts (`twins.py`), saving computation [src/decompnet/app/engine.py:141-145]().

### Hold
A status applied to a function or source unit indicating that it is temporarily locked from automated processing or agent claims due to unresolved structural dependencies or manual overrides [src/decompnet/app/forkengine.py:1-10]().

### Fingerprint / Hash-Only Project
A lightweight project mode where only binary hashes and symbol signatures are imported rather than full data payloads, enabling rapid structure setup for binary analysis.

### Rebuildable Export
The capability of a ROM project to export a structured source tree (including `build.py`, linker scripts, and C files) that compiles cleanly from scratch into a byte-identical ROM image [README.md:55-66]().

```mermaid
graph TD
    A["Agent"] -->|claims function| B["Network"]
    B -->|leases with TTL| C["Claim Table"]
    A -->|submits source| D["compile_source"]
    D -->|evaluates diff| E["scoring.py"]
    E -->|score 0| F["Matched State"]
    E -->|score > 0| G["Attempt Log"]
    
    sublinks["Sources: src/decompnet/network.py, src/decompnet/scoring.py"]
```
Sources: [src/decompnet/network.py:72-113](), [src/decompnet/scoring.py:1-30]()

---

## Engines and Architecture

### `RomNetwork`
The primary local engine class inheriting from `Network`. It coordinates ROM projects, tracks symbol tables (`SymbolTable`), manages cross-references (`xrefs`), and interfaces with subprocess toolchains [src/decompnet/app/engine.py:126-145]().

### `ForkEngine`
The engine managing public decompilation repository forks (e.g., from `decomp.dev`). It coordinates thread-safe file access via `_TreeLock`, invokes `objdiff` for verification, and enforces security guards against cheat code insertion [src/decompnet/app/forkengine.py:1-70]().

### Fork
A working clone of a community decompilation project where agents write C code directly into standard repository files rather than raw ROM address slots [src/decompnet/app/forkengine.py:1-10]().

### Scratch Project
An isolated testing environment generated for testing quick compilation drafts or single-function experiments without modifying the main project tree [src/decompnet/app/engine.py:64-72]().

### Auto Unit
A compilation unit automatically managed or generated by project splitters or build scripts to contain isolated or unassigned functions [src/decompnet/app/forkengine.py:1-10]().

### `Jobs`
A background work runner tracking long-running asynchronous tasks (such as ROM imports or toolchain installs) with state management, progress logging, and error capture [src/decompnet/app/server.py:87-124]().

### `Settings`
A persistent configuration manager reading and writing user preferences and API endpoint definitions to disk with strict file permissions (`0o600`) [src/decompnet/app/server.py:126-152]().

```mermaid
graph TD
    Server["server.py"] -->|initializes| RN["RomNetwork"]
    Server -->|spawns| J["Jobs"]
    Server -->|persists| S["Settings"]
    RN -->|delegates forks| FE["ForkEngine"]
    FE -->|locks tree| TL["_TreeLock"]
    
    sublinks["Sources: src/decompnet/app/server.py, src/decompnet/app/engine.py, src/decompnet/app/forkengine.py"]
```
Sources: [src/decompnet/app/server.py:87-152](), [src/decompnet/app/engine.py:126-145](), [src/decompnet/app/forkengine.py:68-123]()

---

## Automation and Analysis Tools

### Autopilot
An unattended automation loop that systematically iterates through available functions, feeds machine-generated drafts, compiles them, and attempts matching without human intervention [src/decompnet/app/engine.py:140-145]().

### Permuter
An automated near-miss rewriting engine (`permuter.py` and `app/permute.py`) that perturbs statement orders, variable declarations, and expressions to bridge minor register allocation or instruction scheduling gaps [src/decompnet/app/engine.py:141-145]().

### `m2c`
Machine-to-C (m2c): A core draft decompiler translating architecture-specific binary machine code (MIPS, PowerPC, ARM) into idiomatic C draft source code [src/decompnet/app/engine.py:64-72]().

### `splat`
The standard ROM segmentation tool used to slice raw binary ROMs into discrete code and data sections based on YAML configuration manifests [src/decompnet/app/engine.py:1-12]().

### `spimdisasm`
A MIPS disassembly library used for analyzing instruction streams, control flow graphs, and data references in N64 and PlayStation binaries [src/decompnet/app/tools.py:1-40]().

### `rabbitizer`
A high-performance MIPS instruction decoding and analysis library utilized by disassemblers and match evaluators [src/decompnet/app/tools.py:1-40]().

### `objdiff`
A binary comparison tool and CLI utility (`objdiff-cli`) that evaluates compiled object files against target object files function-by-function, yielding match percentages and difference reports [src/decompnet/app/engine.py:64-72]().

### `dtk` / `dtk-template`
Decompilation Toolkit (DTK): A suite of utilities and project templates for GameCube and Wii decompilation projects (handling dol/rel binaries and symbol mapping) [src/decompnet/app/engine.py:1-12]().

### `ds-decomp` (`dsd`)
An analysis and rebuild tool specialized for Nintendo DS ROM architectures and overlay structures [src/decompnet/app/engine.py:64-72]().

### `mwcc` / `mwccarm`
Metrowerks CodeWarrior compilers (`mwcc` for GameCube/Wii PowerPC binaries; `mwccarm` for Nintendo DS ARM binaries) [src/decompnet/app/engine.py:52-62]().

### `agbcc`
The customized GNU C compiler (GCC 2.95 derivative) maintained by the `pret` community for compiling Game Boy Advance source code [src/decompnet/app/engine.py:40-48]().

---

## Networking and Security

### MCP (Model Context Protocol)
An open protocol utilized by `decomp.wtf` to expose decompilation tools (`tools.py`) securely to external AI clients (Claude Code, Codex, Antigravity, custom agents) over stdio or HTTP streaming transports [src/decompnet/app/tools.py:1-15]().

### Collab Room
A collaborative networking mode (`collab.py`, `collabroom.py`) enabling multiple users or servers to share project state, synchronize function claims, names, and structural edits across network boundaries [src/decompnet/app/server.py:126-145]().

### Tunnel
A secure proxy connection (such as a Cloudflare quick tunnel or direct LAN routing) allowing remote collaborators to connect to a host instance without manual port forwarding [src/decompnet/app/server.py:126-145]().

### Guard / `decomp_live` Secret
A security mechanism combining a per-launch cryptographically secure token stored in a `decomp_live` HTTP-only cookie with strict loopback host validation (`127.0.0.1`) and `X-Decomp` header checks. This prevents DNS rebinding attacks and cross-site request forgery against the local server [src/decompnet/app/server.py:1-41]().

```mermaid
graph TD
    Client["AI Agent / GUI Client"] -->|Bearer Token / decomp_live Cookie| Server["server.py"]
    Server -->|validates host & guard| Check["Guard Security Filter"]
    Check -->|Passed| MCP["MCP Tool Transport"]
    Check -->|Failed| Block["403 Forbidden / 401 Unauthorized"]
    MCP -->|Executes Tool| Tools["tools.py"]
    
    sublinks["Sources: src/decompnet/app/server.py, src/decompnet/app/tools.py"]
```
Sources: [src/decompnet/app/server.py:1-41](), [src/decompnet/app/tools.py:1-15]()