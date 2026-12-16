<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 9 Runtimes & Sandboxes · fetched 2026-11-16 -->

# Runtimes & Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/runtime/errors.json](integ/runtime/errors.json)
- [integ/runtime/sandlock.json](integ/runtime/sandlock.json)
- [integ/runtime/smolvm.json](integ/runtime/smolvm.json)
- [python/mirage/commands/builtin/general/interpreter.py](python/mirage/commands/builtin/general/interpreter.py)
- [python/mirage/commands/builtin/general/js.py](python/mirage/commands/builtin/general/js.py)
- [python/mirage/commands/builtin/general/python.py](python/mirage/commands/builtin/general/python.py)
- [python/mirage/runtime/base.py](python/mirage/runtime/base.py)
- [python/mirage/runtime/routing/decide.py](python/mirage/runtime/routing/decide.py)
- [python/mirage/runtime/routing/facts.py](python/mirage/runtime/routing/facts.py)
- [python/mirage/runtime/routing/types.py](python/mirage/runtime/routing/types.py)
- [python/mirage/runtime/sandbox/base.py](python/mirage/runtime/sandbox/base.py)
- [python/mirage/runtime/sandbox/smolvm/__init__.py](python/mirage/runtime/sandbox/smolvm/__init__.py)
- [python/mirage/runtime/sandbox/smolvm/config.py](python/mirage/runtime/sandbox/smolvm/config.py)
- [python/mirage/runtime/sandbox/smolvm/constants.py](python/mirage/runtime/sandbox/smolvm/constants.py)
- [python/mirage/runtime/sandbox/smolvm/runtime.py](python/mirage/runtime/sandbox/smolvm/runtime.py)
- [python/mirage/runtime/table.py](python/mirage/runtime/table.py)
- [python/mirage/runtime/types.py](python/mirage/runtime/types.py)
- [python/mirage/workspace/workspace/routing.py](python/mirage/workspace/workspace/routing.py)
- [python/mirage/workspace/workspace/runtimes.py](python/mirage/workspace/workspace/runtimes.py)
- [python/tests/commands/builtin/general/test_interpreter.py](python/tests/commands/builtin/general/test_interpreter.py)
- [python/tests/runtime/sandbox/smolvm/test_runtime.py](python/tests/runtime/sandbox/smolvm/test_runtime.py)
- [python/tests/runtime/test_table.py](python/tests/runtime/test_table.py)
- [python/tests/workspace/test_runtime_binding.py](python/tests/workspace/test_runtime_binding.py)
- [typescript/knip.json](typescript/knip.json)
- [typescript/packages/core/src/commands/builtin/general/js.ts](typescript/packages/core/src/commands/builtin/general/js.ts)
- [typescript/packages/core/src/commands/builtin/general/python.ts](typescript/packages/core/src/commands/builtin/general/python.ts)
- [typescript/packages/core/src/runtime/base.ts](typescript/packages/core/src/runtime/base.ts)
- [typescript/packages/core/src/runtime/routing/decide.ts](typescript/packages/core/src/runtime/routing/decide.ts)
- [typescript/packages/core/src/runtime/routing/facts.ts](typescript/packages/core/src/runtime/routing/facts.ts)
- [typescript/packages/core/src/runtime/routing/types.ts](typescript/packages/core/src/runtime/routing/types.ts)
- [typescript/packages/core/src/runtime/table.test.ts](typescript/packages/core/src/runtime/table.test.ts)
- [typescript/packages/core/src/runtime/table.ts](typescript/packages/core/src/runtime/table.ts)
- [typescript/packages/core/src/runtime/types.ts](typescript/packages/core/src/runtime/types.ts)
- [typescript/packages/core/src/workspace/executor/interpreter.ts](typescript/packages/core/src/workspace/executor/interpreter.ts)
- [typescript/packages/core/src/workspace/executor/js/handle.ts](typescript/packages/core/src/workspace/executor/js/handle.ts)
- [typescript/packages/core/src/workspace/executor/python/handle.ts](typescript/packages/core/src/workspace/executor/python/handle.ts)
- [typescript/packages/core/src/workspace/runtime_routing.test.ts](typescript/packages/core/src/workspace/runtime_routing.test.ts)
- [typescript/packages/core/src/workspace/workspace/routing.ts](typescript/packages/core/src/workspace/workspace/routing.ts)
- [typescript/packages/core/src/workspace/workspace/runtimes.ts](typescript/packages/core/src/workspace/workspace/runtimes.ts)
- [typescript/packages/node/src/runtime/sandbox/smolvm/runtime.test.ts](typescript/packages/node/src/runtime/sandbox/smolvm/runtime.test.ts)
- [typescript/packages/node/src/runtime/sandbox/smolvm/runtime.ts](typescript/packages/node/src/runtime/sandbox/smolvm/runtime.ts)

</details>



Mirage provides a unified multi-tier code execution system allowing agents to run Python and JavaScript in isolated or bridged environments, maintaining strict control and observability over filesystem and resource access. These **runtimes** vary from lightweight sandboxed interpreters using in-process VFS bridging to fully isolated remote or host-executed sandboxes.

This page gives a high-level overview of the runtime infrastructure — the runtime table, language bindings, runtime routing and policy enforcement, and the VFS bridging mechanism. For more detailed information, see the linked child pages covering Python runtimes, JavaScript/browser runtimes, and sandbox runtimes.

---

## Runtime Table: Source of Truth for Execution Engines

The runtime implementations are centrally recorded in a runtime table enumerating all known engines. This table is the foundation for command dispatch: it maps command words to runtime classes and names, tracks their capabilities, reach, and capture sets, and enables runtime registration and lookup in a uniform way.

- The table is maintained separately in each language SDK:
  - Python's table is in `python/mirage/runtime/table.py` [python/mirage/runtime/table.py:29-149]()
  - TypeScript's table is in `typescript/packages/core/src/runtime/table.ts` [typescript/packages/core/src/runtime/table.ts:20-150]()

- Key runtime entries include:
  | Runtime Name | Language | Reach    | Description                                       |
  |--------------|----------|----------|-------------------------------------------------|
  | `monty`      | Python   | `vfs`    | Sandbox Rust interpreter, default Python (Py SDK) |
  | `pyodide`    | Python   | `vfs`    | WebAssembly CPython interpreter (TS SDK default) |
  | `wasi`       | Python   | `vfs`    | WASI CPython via wasmtime sandbox                 |
  | `quickjs`    | JavaScript | `vfs`  | QuickJS WASM sandboxed JS interpreter              |
  | `local`      | Python   | `process` | Host subprocess execution (unconfined)            |
  | `sandlock`   | Python   | `process` | Linux Landlock/seccomp sandboxed subprocess       |
  | `vfs`        | Bash     | `vfs`    | Built-in command engine, catch-all for unknown commands |

- The `reach` property distinguishes the modality:
  - `vfs`: In-process sandboxed runtime, I/O goes through the Mirage VFS gate.
  - `process`: Host subprocess access, with direct OS/system I/O.
  - `remote`: Remote machine execution, outside local resource gates.

- The runtime table also supports dynamic registration of additional host or sandbox runtimes, extensible by embedding programs but disallowing shadowing builtins [python/mirage/runtime/table.py:80-122](), [typescript/packages/core/src/runtime/table.ts:137-145]().

---

## Language Bindings & Builtin Commands

Mirage supports multi-language runtimes, primarily Python and JavaScript, each with command bindings that interpret their language's execution semantics while integrating with the workspace's VFS and policy systems.

- Python runtimes (e.g. `monty`, `wasi`, `local`) are bound to the commands `python3` and `python`, parsing arguments like `-c`, `-m`, and script operands, resolving code from scripts, inline code, or stdin, then executing through the selected runtime's run interface [python/mirage/commands/builtin/general/python.py:30-87](), [typescript/packages/core/src/commands/builtin/general/python.ts:60-190]().

- JavaScript runtimes (notably `quickjs`) bind to `js` and `node` commands, supporting inline code (`-e`), module mode, and script files. Arguments are parsed and the code dispatched to the JS runtime with respect to permissions and context [python/mirage/commands/builtin/general/js.py:27-63](), [typescript/packages/core/src/commands/builtin/general/js.ts:29-150]().

Both language bindings rely on a workspace dispatch function that bridges filesystem I/O through the VFS gate, ensuring every open, read, write, or directory operation respects mount mode and policy. This dispatch function is passed into runtimes via a `WorkspaceBinding` object, enabling interpreter calls to access the Mirage VFS transparently.

---

## Runtime Routing and Policy Enforcement

Mirage enforces line routing to runtimes through a layered policy system, combining:

- Explicit runtime selections in the `execute()` call.
- Static workspace routing policies (optional).
- Per-runtime routing scripts, which can dynamically decide capture and rejection.

The router uses code parsing (tree-sitter) to identify stage commands, consults workspace static bindings and the runtime table, then evaluates policies and entry scripts to resolve a final runtime [python/mirage/workspace/workspace/routing.py:27-131](), [typescript/packages/core/src/workspace/workspace/routing.ts:33-122]().

### Routing Process Diagram

```mermaid
graph LR
  subgraph Natural_Language_Space
    UserInput["User types command line"]
  end

  subgraph Code_Entity_Space
    WorkspaceExec["Workspace.execute(line)"]
    RouterInstance["Router.decide()"]
    RuntimeTable["Runtime Table (NAMED, RUNTIMES)"]
    PolicyEngine["RoutePolicy (optional)"]
    EntryScripts["Runtime Entry Scripts"]
    RuntimeBindings["Bindings overlay for runtime argument"]
    CommandDispatch["Command dispatch to Selected Runtime"]
  end

  UserInput --> WorkspaceExec
  WorkspaceExec --> RouterInstance
  RouterInstance --> RuntimeTable
  RouterInstance --> PolicyEngine
  RouterInstance --> EntryScripts
  RouterInstance --> RuntimeBindings
  RouterInstance --> CommandDispatch
```

- If no explicit `runtime` argument or policy decides, dispatch falls back to static bindings or the built-in `vfs` runtime.
- Nested evals inherit parent routing decisions for consistency.
- Route errors due to unknown runtimes or policy failures are surfaced promptly.

---

## Virtual File System (VFS) Bridging

Runtimes running inside the process or sandbox rely on a narrow bridge interface for file I/O, exposing a limited set of operations (read, write, unlink, readdir, stat, mkdir, symlink, and others) on string paths with positional or named parameters.

- The bridge applies mount policies, checks on open modes and execution permissions, and routes calls through the workspace mount resolver and dispatch system [typescript/packages/core/src/runtime/types.ts:80-108](), [python/mirage/runtime/types.py:62-81]().

- Run argument structures include code string, argv, environment, working directory, stdin bytes, interpreter flags, cancellation signal, and timeout seconds. Run results capture stdout/stderr bytes and exit codes [typescript/packages/core/src/runtime/types.ts:122-169]().

- For sandboxed runtimes (e.g. `monty`, `quickjs`, `pyodide`), the guest interpreter lacks direct system access and must go through this bridge, ensuring sandbox integrity and observability.

- Host subprocess runtimes (e.g. `local`, `sandlock`) run with `process` reach, executing commands with full OS access, though the workspace still tracks and logs their effects.

---

## Child Pages for Detailed Runtime Categories

This parent page links to three detailed child pages covering runtime types by category:

- **[Python Runtimes (Monty, WASI, Sandlock, Local)](#9.1)**  
  Detailed overview of Python interpreter runtimes including their sandboxing strategies, code injection, interpreter flags, and the VFS bridging mechanics.

- **[JavaScript & Browser Runtimes (QuickJS, Pyodide)](#9.2)**  
  Execution environments for JavaScript and Python-in-browser, including QuickJS WASM interpreter and Pyodide, guest execution details, JS Python interface (JSPI), and builtin command implementations.

- **[Sandbox Runtimes (Docker, E2B, Daytona, SmolVM, SSH)](#9.3)**  
  External sandboxes that run commands isolated in Docker containers, microVMs, SSH hosts, or other sandboxed environments, including mounting strategies and execution routing.

---

# Summary Diagram: From Input to Runtime Entities in Code

```mermaid
graph TD
  subgraph Natural_Language
    UserCommand["User inputs command line"]
    ExecAPI["Workspace.execute(commandLine, runtime?)"]
  end

  subgraph Python_Codebase
    RuntimeTablePy[/"python/mirage/runtime/table.py\nRUNTIMES: MontyRuntime, WasiRuntime, LocalRuntime, QuickJsRuntime, SandlockRuntime"/]
    RuntimeClassesPy["MontyRuntime\nWasiRuntime\nLocalRuntime\nSandlockRuntime"]
    RuntimeRegistryPy["register_runtime(name, cls)"]
    RouterPy["Router.decide()"]
  end

  subgraph TS_Codebase
    RuntimeTableTS[/"typescript/packages/core/src/runtime/table.ts\nRUNTIMES: PyodideRuntime, MontyRuntime, QuickJsRuntime"/]
    RuntimeClassesTS["PyodideRuntime\nMontyRuntime\nQuickJsRuntime\nVFSRuntime"]
    RuntimeRegistryTS["registerRuntime(name, class)"]
    RouterTS["Router.decide()"]
    CmdPythonTS["commands/builtin/general/python.ts"]
    CmdJsTS["commands/builtin/general/js.ts"]
  end

  UserCommand --> ExecAPI
  ExecAPI --> RouterPy
  ExecAPI --> RouterTS
  RouterPy --> RuntimeTablePy --> RuntimeClassesPy
  RouterTS --> RuntimeTableTS --> RuntimeClassesTS

  CmdPythonTS --> RuntimeClassesTS
  CmdJsTS --> RuntimeClassesTS

  RuntimeRegistryPy -. allows adding runtimes .-> RuntimeTablePy
  RuntimeRegistryTS -. allows adding runtimes .-> RuntimeTableTS
```

---

# Summary

Mirage runtimes form a layered execution ecosystem that bridges and sandboxes code in language-appropriate interpreters, enforcing mount and policy controls via a unified routing system. The core runtime table maps commands to sandboxed or host interpreters, while routing logic dynamically chooses the proper engine per line. The VFS bridge unifies access to remote resources behind a consistent API.

For full technical details, consult the child pages:

- [Python Runtimes (Monty, WASI, Sandlock, Local)](#9.1)  
- [JavaScript & Browser Runtimes (QuickJS, Pyodide)](#9.2)  
- [Sandbox Runtimes (Docker, E2B, Daytona, SmolVM, SSH)](#9.3)

---

## Sources

- python/mirage/runtime/table.py:1-149  
- python/mirage/runtime/types.py:15-81  
- python/mirage/commands/builtin/general/python.py:30-87  
- python/mirage/commands/builtin/general/js.py:27-64  
- python/mirage/workspace/workspace/routing.py:27-132  
- typescript/packages/core/src/runtime/table.ts:15-150  
- typescript/packages/core/src/runtime/types.ts:15-176  
- typescript/packages/core/src/commands/builtin/general/python.ts:60-190  
- typescript/packages/core/src/commands/builtin/general/js.ts:29-151  
- typescript/packages/core/src/workspace/workspace/routing.ts:33-122

---

