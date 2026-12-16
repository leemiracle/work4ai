<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-learning-hub · extra page decryptString.js — Recovering Decrypted Strings · fetched 2026-11-16 -->

# decryptString.js — Recovering Decrypted Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Labs/decryptString.js](ttd/Labs/decryptString.js)

</details>



This page provides a technical walkthrough of `ttd/Labs/decryptString.js`, a WinDbg JavaScript automation script designed to automate string decryption recovery using Time Travel Debugging (TTD) traces [ttd/Labs/decryptString.js:1-37](). It covers memory execution queries, timeline seeking, stack-based argument extraction, function step-out execution (`gu`), memory string reads, and result batching.

Sources: [ttd/Labs/decryptString.js:1-37]()

---

## 1. Script Architecture and Entry Point

The script runs inside the WinDbg JavaScript engine environment [ttd/Labs/decryptString.js:15-17](). The entry point is the `invokeScript()` function, which acts as the orchestrator for querying the TTD trace, extracting parameters from the stack, executing until function return, and retrieving decrypted strings [ttd/Labs/decryptString.js:19-37]().

```mermaid
graph TD
  A["Start invokeScript"] --> B["Query TTD Memory Execution: ttd/Labs/decryptString.js:21"]
  B --> C["Iterate Over Trace Calls: ttd/Labs/decryptString.js:25"]
  C --> D["Process Individual Call Stack"]

  subgraph Code Entities
    B
    C
  end
```

*Figure 1: Script initialization and iteration entry point mapping.*

Sources: [ttd/Labs/decryptString.js:15-37]()

---

## 2. TTD Memory Execution Queries and `SeekTo`

To locate where string decryption routines execute, `invokeScript()` invokes `host.currentSession.TTD.Memory()` [ttd/Labs/decryptString.js:21-21](). This queries the TTD trace for execution events (`'e'`) targeting the specific memory address range `0x401038` to `0x401039` [ttd/Labs/decryptString.js:21-21]().

For each execution instance returned in the resulting collection, the script retrieves the starting timestamp (`TimeStart`) and repositions the debugger timeline to that exact moment using `.SeekTo()` [ttd/Labs/decryptString.js:25-26]().

```mermaid
graph TD
  subgraph Natural Language Space
    NS1["Locate Decryption Function Calls"] --> NS2["Jump to Execution Timestamp"]
  end

  subgraph Code Entity Space
    CE1["host.currentSession.TTD.Memory(0x401038, 0x401039, 'e')"] --> CE2["call.TimeStart.SeekTo()"]
  end

  NS1 --- CE1
  NS2 --- CE2
```

*Figure 2: Bridging natural language trace queries to `TTD.Memory` and `SeekTo` code entities.*

Sources: [ttd/Labs/decryptString.js:21-26]()

---

## 3. Stack-Based Argument Parsing via `esp`

Once the debugger session is aligned to the exact call invocation via `SeekTo()`, the script reads arguments directly from the stack using CPU pseudo-registers [ttd/Labs/decryptString.js:26-28](). 

It accesses the current thread's stack pointer `esp`, adds an offset of `8` bytes to locate the target argument slot, and reads a 4-byte memory value representing the decryption buffer address (`secondArgAddress`) [ttd/Labs/decryptString.js:27-28]().

```javascript
const secondArgAddress = host.currentThread.Registers.User.esp.add(8)
const decryptBufAddress = host.memory.readMemoryValues(secondArgAddress, 1, 4)[0];
```
*(Source: [ttd/Labs/decryptString.js:27-28]())*

Sources: [ttd/Labs/decryptString.js:26-28]()

---

## 4. Function Step-Out (`gu`) and String Extraction

After capturing the target buffer address, the script executes the debugger control command `"gu"` (Go Up) to run until the current function returns [ttd/Labs/decryptString.js:29-29](). At this point, the decryption routine has completed its execution, populating the buffer with plaintext.

The script then reads the null-terminated string out of memory from `decryptBufAddress` using `host.memory.readString()` and pushes the formatted result to an array [ttd/Labs/decryptString.js:30-31]().

```mermaid
graph TD
  A["Execute gu Control Command: ttd/Labs/decryptString.js:29"] --> B["Run Until Function Returns"]
  B --> C["Read Decrypted String from Buffer: ttd/Labs/decryptString.js:30"]
  C --> D["Push Formatted Result to Array: ttd/Labs/decryptString.js:31"]
```

*Figure 3: Function return execution and string extraction workflow.*

Sources: [ttd/Labs/decryptString.js:29-32]()

---

## 5. Debug Log Batching

Rather than writing to the diagnostics console inside the main loop iteration, `invokeScript()` collects all formatted strings in a `lines` array [ttd/Labs/decryptString.js:23-32](). 

After processing all instances returned by the `TTD.Memory` query, a secondary loop iterates over the collected lines and dispatches them to the WinDbg output window in batch using `host.diagnostics.debugLog()` [ttd/Labs/decryptString.js:34-36]().

Sources: [ttd/Labs/decryptString.js:23-37]()

---

