<!-- source: DeepWiki mcp.deepwiki.com · repo ReverseApple/gxpc · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [object.go](object.go)
- [offsets.go](offsets.go)
- [script.ts](script.ts)

</details>



## Purpose and Scope
This page provides technical definitions and domain-specific terminology for the `gxpc` codebase. It covers Apple's XPC architecture, Binary Property List (`bplist`) serialization variants, core Frida instrumentation concepts, and `gxpc`-specific Go and TypeScript identifiers with explicit code pointers.

---

## 5.1 XPC and Inter-Process Communication Definitions
* **XPC**: Apple's inter-process communication (IPC) technology built on top of Mach messages and Grand Central Dispatch (GCD). It abstracts low-level message passing into structured dictionaries and typed objects.
* **`libxpc.dylib`**: The system library containing the core XPC implementation, exported routines, and type structures located at `/usr/lib/system/libxpc.dylib` [script.ts:3-4]().
* **`xpc_connection_t`**: An opaque C pointer representing an XPC communication channel between processes or daemons.
* **`xpc_object_t`**: A generic pointer representing any XPC data type (dictionaries, strings, uint64s, arrays, etc.). `gxpc` intercepts interactions involving these objects using Frida hooks on exports such as `xpc_connection_send_message` and `xpc_connection_set_event_handler` [script.ts:14-19]().

Sources: `script.ts`

---

## 5.2 Binary Property List (`bplist`) Variants
* **`bplist`**: Apple's binary serialization format for property lists, used extensively within XPC payloads for structured data exchange.
* **`bplist15`, `bplist16`, `bplist17`**: Internal or extended binary plist format variations. `gxpc` resolves internal symbols like `__CFBinaryPlistCreate15` to parse complex plists embedded within XPC structures [script.ts:27-30]().
* **`OffsetsData` / `BuildData`**: JSON schema structures mapping macOS builds to specific function offsets for `PlistCreate` and `CallHandler` to handle OS version drift [offsets.go:9-17]().

Sources: `script.ts`, `offsets.go`

---

## 5.3 Frida Instrumentation Terms
* **`NativeFunction`**: A Frida construct representing a native C function pointer with a specific signature, return type, and argument list, used in `script.ts` to invoke `xpc_get_type` and related helpers [script.ts:85-87]().
* **`NativePointer`**: An abstraction over a raw memory address, used for reading C strings, pointers, and traversing XPC structures [script.ts:89-92]().
* **`CModule`**: A Frida mechanism for compiling and injecting C source code directly into the target process for high-performance trampling and hook execution.
* **`frida-go`**: The official Go bindings for Frida, used by the Go host application to manage devices, sessions, and script compilation [main.go:9-10]().
* **`frida.Compiler`**: The TypeScript/JavaScript compiler interface used by the Go host to bundle `script.ts` and its dependencies via Terser [main.go:231-246]().

Sources: `main.go`, `script.ts`

---

## 5.4 gxpc-Specific Identifiers and Code Entities

The following diagrams map conceptual components of `gxpc` to their concrete code entities in the codebase.

### Natural Language to Code Entity: Go Host Components

```mermaid
graph TD
  GoHostCLI["Go CLI Root Command"] --> RootCmd["main.go: rootCmd"]
  GoHostCLI --> ObjectPrinter["object.go: PrintData"]
  GoHostCLI --> ConfigUpdater["offsets.go: updateConfig"]
  ObjectPrinter --> RecursivePrinter["object.go: printData"]
  ConfigUpdater --> ConfigStruct["offsets.go: OffsetsData"]
  GoHostCLI --> AgentManager["main.go: agentFilename"]
```
Sources: `main.go`, `object.go`, `offsets.go`

### Natural Language to Code Entity: Frida Agent Components

```mermaid
graph TD
  FridaAgent["Frida TypeScript Agent"] --> LibXpcPath["script.ts: LIBXPC_PATH"]
  FridaAgent --> XpcExports["script.ts: xpc_connection_send_message"]
  FridaAgent --> ObjCClasses["script.ts: NSXPCDecoder"]
  FridaAgent --> TypeGetters["script.ts: getValueTypeName"]
  FridaAgent --> FuncHelpers["script.ts: getFunc"]
```
Sources: `script.ts`

* **`PrintData`**: Go function that processes intercepted XPC data payloads, evaluates whitelist/blacklist regex filters, and formats output streams [object.go:19-100]().
* **`updateConfig`**: Go routine responsible for persisting discovered or user-supplied binary offset configurations to `gxpc.conf` [offsets.go:30-86]().
* **`agentFilename`**: Constant defining the compiled agent filename (`_agent.js`) staged in the temporary directory [main.go:20-22]().

Sources: `main.go`, `object.go`, `offsets.go`