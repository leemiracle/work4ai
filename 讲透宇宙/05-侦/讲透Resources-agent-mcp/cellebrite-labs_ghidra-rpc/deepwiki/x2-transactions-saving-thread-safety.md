<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · extra page Transactions, Saving & Thread Safety · fetched 2026-11-16 -->

# Transactions, Saving & Thread Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/internals.md](docs/internals.md)

</details>



## Purpose and Scope
This page covers the technical mechanisms governing data modifications, persistence, and concurrency within the `ghidra-rpc` server runtime. It details how Ghidra transactions are managed during write operations, how program states are saved to disk, the workflow for handling fresh binary imports using `saveAs` and reopening, how the decompiler pool ensures thread-safe analysis, and the critical JVM and PyGhidra concurrency gotchas encountered when bridging Python's async/threading model with Ghidra's Java-based architecture.

---

## 1. Ghidra Transaction Management (`ghidra_transaction`)

In Ghidra, any modification to a `Program` object (such as renaming a function, applying a data type, writing memory bytes, or setting a comment) must be performed inside an active transaction. Failing to open a transaction results in a runtime exception thrown by Ghidra's domain object layer.

The daemon's modification tools wrap these operations using transaction helper contexts (typically a `ghidra_transaction` context manager or equivalent block structure) that acquire a transaction ID from `Program.startTransaction(String description)` and guarantee that `Program.endTransaction(int transactionId, boolean commit)` is called even if exceptions occur during execution.

```mermaid
graph TD
    ClientRequest["Client Request (e.g. rename/patch)"] --> ModTool["Modifications Tool (ghidra_rpc/server/tools/modifications.py)"]
    ModTool --> TxManager["ghidra_transaction Context Manager"]
    TxManager --> StartTx["Program.startTransaction()"]
    StartTx --> ApplyChanges["Execute Ghidra API Calls (e.g. SymbolTable, Listing)"]
    ApplyChanges --> EndTx["Program.endTransaction(txId, true)"]
    EndTx --> Success["Return JSON Response"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Transaction lifecycle for program modification tools.*

**Sources:**
- `[AGENTS.md:64-103]()`
- `[docs/internals.md:1-125]()`

---

## 2. Saving Programs (`save_program`)

Once modifications are committed within transactions, changes reside in memory within Ghidra's open domain object. Persistence back to the underlying project database or `.gpr` file is handled explicitly via save commands.

The persistence logic in `analysis.py` (`[AGENTS.md:66-70]`) interacts with Ghidra's domain file and domain object interfaces to flush memory state to storage:
- **Project-backed programs**: Calling save serializes the current in-memory edits back into the open project container.
- **Background flushing**: The server ensures that changes made via remote RPC commands do not remain purely transient unless explicitly requested, preventing data loss when sessions terminate.

```mermaid
graph TD
    SaveCommand["RPC Save Request"] --> AnalysisTool["analysis.py save Handler"]
    AnalysisTool --> DomainObj["Program Domain Object (In-Memory)"]
    DomainObj --> DomainFile["DomainFile.save() / saveAs()"]
    DomainFile --> DiskStorage["Project Database / Storage"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Data persistence flow during program saves.*

**Sources:**
- `[AGENTS.md:66-70]()`
- `[docs/internals.md:1-125]()`

---

## 3. Fresh Imports, `saveAs` & Reopening

When dealing with fresh imports (such as raw binaries, ELF/PE executables, or Android APK/DEX containers as detailed in `[AGENTS.md:30]()`), the binary is initially loaded into an ephemeral workspace or headless context. 

To persist a fresh import into a managed Ghidra project:
1. The binary is imported via Ghidra's import loaders.
2. If no project file was specified at startup, the program must be saved using a `saveAs` operation into a newly created project locator or database path.
3. Depending on the execution mode (Headless vs. GUI via `GuiContext`), the project is either kept open in-memory or closed and reopened to synchronize workspace references with the project database.

**Sources:**
- `[AGENTS.md:27-30]()`
- `[docs/internals.md:1-125]()`

---

## 4. Decompiler Pool Locking (`DecompilerPool`)

Decompilation is a CPU-intensive and stateful operation in Ghidra. To support concurrent RPC requests without corrupting decompiler state or causing deadlocks in the JVM, `ghidra_rpc` utilizes a `DecompilerPool` managed within `context.py` (`[AGENTS.md:58-60]()`).

The `DecompilerPool` maintains a pool of `DecompInterface` instances. When a decompiler request arrives:
1. A worker thread requests a free `DecompInterface` instance from the pool.
2. If all instances are busy, the thread blocks or waits according to pool leasing rules.
3. Once acquired, the interface decompiles the target function, and the instance is immediately released back to the pool.

```mermaid
graph TD
    DecompileReq["Decompilation Request (_handle_decompile)"] --> PoolAcquire["DecompilerPool.acquire()"]
    PoolAcquire --> CheckPool{"Instance Available?"}
    CheckPool -- Yes --> LeaseInst["Lease DecompInterface"]
    CheckPool -- No --> WaitQueue["Wait for Released Instance"]
    WaitQueue --> LeaseInst
    LeaseInst --> RunDecomp["DecompInterface.decompileFunction()"]
    RunDecomp --> PoolRelease["DecompilerPool.release()"]
    PoolRelease --> ReturnResult["Return C Code to Client"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Decompiler pool acquisition and release lifecycle.*

**Sources:**
- `[AGENTS.md:58-60]()`
- `[docs/internals.md:1-125]()`

---

## 5. JVM & PyGhidra Thread Safety Gotchas

Running Ghidra inside a Python daemon via `pyghidra` introduces unique multi-threading and runtime challenges:

- **GUI Mode & Swing EDT**: In GUI mode, Ghidra's user interface runs on the Swing Event Dispatch Thread (EDT). Operations that interact with GUI components, navigation (`navigation.py`), or active project state (`GuiContext` in `[AGENTS.md:58]`) must coordinate with the EDT to avoid thread-safety violations in Swing.
- **Headless Background Threads**: Analysis tasks (such as `_run_analysis()` in `context.py` supporting timeouts and best-effort cancellation) run in dedicated daemon threads to prevent blocking the main RPC request dispatch loop (`[AGENTS.md:58-60]()`).
- **JVM Thread Attachment**: Python worker threads handling incoming socket connections (`server/main.py`) must be properly attached to the JVM runtime when invoking Java/Ghidra APIs. PyGhidra handles this transparently, but long-running background loops require careful handling of native thread lifecycles.
- **GIL and Java Interop**: While Java threads execute concurrently, heavy JNI boundary crossings can experience contention if multiple Python threads attempt massive batch modifications simultaneously without proper transaction scoping.

**Sources:**
- `[AGENTS.md:53-64]()`
- `[docs/internals.md:1-125]()`

---

