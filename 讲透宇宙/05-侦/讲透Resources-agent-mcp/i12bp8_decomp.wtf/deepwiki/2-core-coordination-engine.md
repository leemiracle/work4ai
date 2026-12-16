<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 2 Core Coordination Engine · fetched 2026-11-16 -->

# Core Coordination Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/engine.py](src/decompnet/app/engine.py)
- [src/decompnet/app/forkengine.py](src/decompnet/app/forkengine.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)

</details>



The core coordination layer of `decomp.wtf` manages multi-agent concurrency, task leasing, result scoring, and project state persistence. It enables multiple independent AI agents or human operators to collaborate on retro game decompilation projects without colliding or duplicating effort.

Sources: `src/decompnet/network.py:1-76`, `src/decompnet/app/engine.py:1-12`

---

## Network: Claims, Attempts and Context

The base `Network` class coordinates agent registration, secure token authentication, function claim leasing with Time-To-Live (TTL) expiration, and intelligent task strategies (`easiest`, `finish`, `closest`, `hardest`, `random`). It handles the shared regression-tested header (`context.h`), agent budgets, and policy enforcement.

For details, see [Network: Claims, Attempts and Context](#2.1).

```mermaid
graph TD
    A["Agent"] -->|Register/Auth| B["Network (network.py)"]
    B -->|Lease Claim| C["Store (store.py)"]
    B -->|Compile & Diff| D["compiler.py"]
    B -->|Edit Context| E["context.h"]
```
*Figure 1: Natural language to code entity mapping for base coordination.*

Sources: `src/decompnet/network.py:72-150`, `src/decompnet/app/engine.py:86-109`

---

## RomNetwork: ROM Project Engine

`RomNetwork` extends the base `Network` class to manage raw ROM binaries parsed via `splat`. It handles import pipelines, symbol tables, function splitting, cross-references (`xrefs`), automated function match drafting via `m2c`, and live event feeds for the web graphical user interface.

For details, see [RomNetwork: ROM Project Engine](#2.2).

```mermaid
graph TD
    subgraph "ROM Space"
        F["Binary ROM"] -->|import_rom| G["split.py"]
    end
    subgraph "Code Entity Space"
        G -->|Symbol Table| H["RomNetwork (engine.py)"]
        H -->|Claim & Attempt| I["Network (network.py)"]
        H -->|Find Similar| J["similarity.py"]
    end
```
*Figure 2: RomNetwork ingestion and coordination pipeline.*

Sources: `src/decompnet/app/engine.py:1-31`, `src/decompnet/app/engine.py:126-145`

---

## ForkEngine: Public Decomp Forks

`ForkEngine` manages public decompilation repository forks (e.g., from GitHub, GitLab, Codeberg). It handles the clone, scratch setup, synchronization, and object-diff workflows. Concurrency across different source files is regulated by `_TreeLock`, while strict guard rails prevent cheating (such as inline assembly or unauthorized build script modifications).

For details, see [ForkEngine: Public Decomp Forks](#2.3). For catalog listings, scratch templates (`scratch_dtk`, `scratch_dsd`), and `objdiff` integration, see [Fork Catalog, Scratch Templates and objdiff](#2.3.1).

Sources: `src/decompnet/app/forkengine.py:1-77`, `src/decompnet/app/forkengine.py:130-150`

---

## Scoring, Matching and Persistence

The persistence layer relies on SQLite via `Store`, tracking projects, functions, attempts, agent metrics, and settings. Diff scoring (`scoring.py`) evaluates instruction-level alignment, fuzzy match percentages, register allocation, and handwritten code detection.

For details, see [Scoring, Matching and Persistence](#2.4).

Sources: `src/decompnet/network.py:72-76`, `src/decompnet/app/engine.py:26-31`

---

