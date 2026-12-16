<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-learning-hub · extra page getDynResolutions.js — Dynamic API Resolution Discovery · fetched 2026-11-16 -->

# getDynResolutions.js — Dynamic API Resolution Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Labs/getDynResolutions.js](ttd/Labs/getDynResolutions.js)

</details>



## Purpose and Scope

The `getDynResolutions.js` script automates the discovery of dynamically resolved API functions and loaded modules within a Time Travel Debugging (TTD) trace. It targets common dynamic resolution mechanisms (`kernel32!GetProcAddress`, `kernel32!LoadLibraryA`, `kernel32!LoadLibraryW`) by querying recorded execution traces, extracting architecture-specific arguments (handling x86 stdcall vs x64 fastcall conventions), and outputting resolved module and function names along with their return addresses.

Sources: [ttd/Labs/getDynResolutions.js:1-104]()

---

## Script Initialization and Alias Registration

The script exposes an initialization hook recognized by the WinDbg JavaScript provider. `initializeScript()` registers a function alias `gdr` that maps directly to the core analysis routine `getDynResolutions` [ttd/Labs/getDynResolutions.js:19-24].

```javascript
function initializeScript() {
	return [new host.functionAlias(getDynResolutions, 'gdr')];
}
```

This allows analysts to invoke the script inside WinDbg using the shortcut command:
```windbg
!gdr @$startAddr @$endAddr
```

```mermaid
graph TD
    A["UserCommand(!gdr)"] --> B["initializeScript()"]
    B --> C["host.functionAlias(getDynResolutions,gdr)"]
    C --> D["getDynResolutions(startAddr,endAddr)"]
```
*Figure 1: Initialization and command registration flow linking the user alias to `getDynResolutions` [ttd/Labs/getDynResolutions.js:19-24].*

Sources: [ttd/Labs/getDynResolutions.js:19-24]()

---

## TTD Call Querying and LINQ Filtering

The core logic resides in `getDynResolutions(startAddr, endAddr)`, which queries the current debugging session's TTD trace [ttd/Labs/getDynResolutions.js:32-37]. It retrieves all historical calls to `kernel32!GetProcAddress` and any variation of `kernel32!LoadLibrary*` [ttd/Labs/getDynResolutions.js:37].

The raw call set is refined using a LINQ method chain [ttd/Labs/getDynResolutions.js:37]:
1. `.Where(c => c.ReturnAddress > startAddr && c.ReturnAddress < endAddr)`: Filters calls occurring within the user-specified instruction address boundary.
2. `.GroupBy(m => m.ReturnAddress)`: Groups duplicate invocation records by their return address.
3. `.Select(n => n.First())`: Selects the first occurrence from each group to deduplicate entries.
4. `.OrderBy(p => p.TimeStart)`: Sorts the resulting calls chronologically based on execution timestamp.

Sources: [ttd/Labs/getDynResolutions.js:32-37]()

---

## Architecture-Dependent Argument Extraction

Because calling conventions differ between 32-bit (x86) and 64-bit (x64) Windows binaries, the script queries the debugger's pseudo-registers to determine pointer size (`ptrsize`) and branches accordingly [ttd/Labs/getDynResolutions.js:38-73].

```javascript
const is64Bit = host.namespace.Debugger.State.PseudoRegisters.General.ptrsize == 8;
```

### x64 Fastcall Convention
On x64 architectures, arguments are passed via registers [ttd/Labs/getDynResolutions.js:53-59]:
* For `GetProcAddress`, the second argument (the API name string pointer) resides in `rdx` [ttd/Labs/getDynResolutions.js:55-56].
* For `LoadLibraryA` or `LoadLibraryW`, the first argument (the module name string pointer) resides in `rcx` [ttd/Labs/getDynResolutions.js:57-59].

### x86 Stdcall Convention
On x86 architectures, arguments are passed on the stack referenced by `esp` [ttd/Labs/getDynResolutions.js:60-73]:
* For `GetProcAddress`, the second argument is located at `[esp + 8]` [ttd/Labs/getDynResolutions.js:64-66].
* For `LoadLibraryA` or `LoadLibraryW`, the first argument is located at `[esp + 4]` [ttd/Labs/getDynResolutions.js:67-70].
* The 4-byte pointer value is read explicitly using `host.memory.readMemoryValues` [ttd/Labs/getDynResolutions.js:71-73].

```mermaid
graph TD
    A["getDynResolutions(startAddr,endAddr)"] --> B{"is64Bit?"}
    B -- "True (ptrsize == 8)" --> C["X64FastcallEvaluation"]
    B -- "False (ptrsize == 4)" --> D["X86StdcallEvaluation"]
    C --> E{"functionName.includes(GetProcAddress)"}
    E -- "True" --> F["namePointer = regs.rdx"]
    E -- "False" --> G["namePointer = regs.rcx"]
    D --> H{"functionName.includes(GetProcAddress)"}
    H -- "True" --> I["namePointerAddress = esp.add(8)"]
    H -- "False" --> J["namePointerAddress = esp.add(4)"]
    I --> K["host.memory.readMemoryValues(namePointerAddress, 1, 4)"]
    J --> K
```
*Figure 2: Architecture branch resolution and register/stack extraction mapping inside `getDynResolutions` [ttd/Labs/getDynResolutions.js:38-73].*

Sources: [ttd/Labs/getDynResolutions.js:38-73]()

---

## Memory Reading and Output Formatting

Once the valid `namePointer` is isolated, the script moves the debugger execution context to the precise timestamp of the call using `call.TimeStart.SeekTo()` [ttd/Labs/getDynResolutions.js:46]. 

It inspects the API name to determine string type and category [ttd/Labs/getDynResolutions.js:80-89]:
* If `functionName.includes('LoadLibraryW')`, it reads a wide character string via `host.memory.readWideString(namePointer)` [ttd/Labs/getDynResolutions.js:82-83].
* Otherwise, it reads an ANSI string via `host.memory.readString(namePointer)` [ttd/Labs/getDynResolutions.js:84-85].
* If `functionName.includes('GetProcAddress')`, the resolution type is marked as `'function'`; otherwise, it defaults to `'module'` [ttd/Labs/getDynResolutions.js:86-88].

Finally, the results are formatted and logged to the debugger console using `host.diagnostics.debugLog` [ttd/Labs/getDynResolutions.js:91-103]:

```javascript
const returnAddress = call.ReturnAddress.toString(16);
lines.push(`${i}. Resolved ${resolutionType}: ${resolvedName} at address 0x${returnAddress}\r\n`);
```

Sources: [ttd/Labs/getDynResolutions.js:43-104]()

---

