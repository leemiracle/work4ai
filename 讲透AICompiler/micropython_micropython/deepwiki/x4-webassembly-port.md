<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · extra page WebAssembly Port · fetched 2026-11-17 -->

# WebAssembly Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ports/webassembly/Makefile](ports/webassembly/Makefile)
- [ports/webassembly/README.md](ports/webassembly/README.md)
- [ports/webassembly/api.js](ports/webassembly/api.js)
- [ports/webassembly/asyncio/core.py](ports/webassembly/asyncio/core.py)
- [ports/webassembly/lexer_dedent.c](ports/webassembly/lexer_dedent.c)
- [ports/webassembly/lexer_dedent.h](ports/webassembly/lexer_dedent.h)
- [ports/webassembly/library.h](ports/webassembly/library.h)
- [ports/webassembly/library.js](ports/webassembly/library.js)
- [ports/webassembly/main.c](ports/webassembly/main.c)
- [ports/webassembly/modjs.c](ports/webassembly/modjs.c)
- [ports/webassembly/modjsffi.c](ports/webassembly/modjsffi.c)
- [ports/webassembly/mpconfigport.h](ports/webassembly/mpconfigport.h)
- [ports/webassembly/mphalport.c](ports/webassembly/mphalport.c)
- [ports/webassembly/mphalport.h](ports/webassembly/mphalport.h)
- [ports/webassembly/objjsproxy.c](ports/webassembly/objjsproxy.c)
- [ports/webassembly/proxy_c.c](ports/webassembly/proxy_c.c)
- [ports/webassembly/proxy_c.h](ports/webassembly/proxy_c.h)
- [ports/webassembly/proxy_js.js](ports/webassembly/proxy_js.js)
- [ports/webassembly/qstrdefsport.h](ports/webassembly/qstrdefsport.h)
- [tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs](tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs)
- [tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs.exp](tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs.exp)
- [tests/ports/webassembly/asyncio_top_level_await.mjs](tests/ports/webassembly/asyncio_top_level_await.mjs)
- [tests/ports/webassembly/asyncio_top_level_await.mjs.exp](tests/ports/webassembly/asyncio_top_level_await.mjs.exp)
- [tests/ports/webassembly/await_error_handling.mjs](tests/ports/webassembly/await_error_handling.mjs)
- [tests/ports/webassembly/await_error_handling.mjs.exp](tests/ports/webassembly/await_error_handling.mjs.exp)
- [tests/ports/webassembly/fun_proxy.mjs](tests/ports/webassembly/fun_proxy.mjs)
- [tests/ports/webassembly/fun_proxy.mjs.exp](tests/ports/webassembly/fun_proxy.mjs.exp)
- [tests/ports/webassembly/gc_behaviour.mjs](tests/ports/webassembly/gc_behaviour.mjs)
- [tests/ports/webassembly/gc_behaviour.mjs.exp](tests/ports/webassembly/gc_behaviour.mjs.exp)
- [tests/ports/webassembly/jsffi_create_proxy.mjs.exp](tests/ports/webassembly/jsffi_create_proxy.mjs.exp)
- [tests/ports/webassembly/jsffi_to_js.mjs](tests/ports/webassembly/jsffi_to_js.mjs)
- [tests/ports/webassembly/jsffi_to_js.mjs.exp](tests/ports/webassembly/jsffi_to_js.mjs.exp)
- [tests/ports/webassembly/method_bind_behaviour.mjs](tests/ports/webassembly/method_bind_behaviour.mjs)
- [tests/ports/webassembly/method_bind_behaviour.mjs.exp](tests/ports/webassembly/method_bind_behaviour.mjs.exp)
- [tests/ports/webassembly/py_proxy_dict_undefined.mjs](tests/ports/webassembly/py_proxy_dict_undefined.mjs)
- [tests/ports/webassembly/py_proxy_dict_undefined.mjs.exp](tests/ports/webassembly/py_proxy_dict_undefined.mjs.exp)
- [tests/ports/webassembly/py_proxy_to_js.mjs.exp](tests/ports/webassembly/py_proxy_to_js.mjs.exp)
- [tests/ports/webassembly/register_js_module.js](tests/ports/webassembly/register_js_module.js)
- [tests/ports/webassembly/register_js_module.js.exp](tests/ports/webassembly/register_js_module.js.exp)
- [tests/ports/webassembly/run_python_async.mjs.exp](tests/ports/webassembly/run_python_async.mjs.exp)
- [tests/ports/webassembly/run_python_async_no_await.mjs](tests/ports/webassembly/run_python_async_no_await.mjs)
- [tests/ports/webassembly/run_python_async_no_await.mjs.exp](tests/ports/webassembly/run_python_async_no_await.mjs.exp)

</details>



## Purpose and Scope

The WebAssembly (Wasm) port enables MicroPython to run within WebAssembly-compatible environments, specifically browsers and Node.js, via the Emscripten toolchain [ports/webassembly/README.md:1-4](). This port provides a robust, bi-directional proxying mechanism (`PyProxy` and `JsProxy`) allowing seamless interaction between Python and JavaScript objects, types, and functions, alongside a customized `asyncio` integration for non-blocking asynchronous execution and promise resolution.

---

## 1. Build System and Runtime Initialization

The WebAssembly port compiles MicroPython into an ES module (`micropython.mjs`) and a WebAssembly binary (`micropython.wasm`) using `emcc` [ports/webassembly/Makefile:38-140](). The build infrastructure exports key runtime functions and runtime methods such as `_mp_js_init`, `_mp_js_do_exec`, and `_mp_js_do_import` [ports/webassembly/Makefile:81-92]().

Runtime initialization is orchestrated on the C side by `mp_js_init()`, which sets up the call stack, Python stack (`pystack`), GC heap, and mounts the host filesystem via POSIX VFS (`mp_type_vfs_posix`) [ports/webassembly/main.c:76-111]().

```mermaid
graph TD
    sub5 ["JavaScript Environment"]
    sub5 -->|Calls `loadMicroPython()`| sub4["ports/webassembly/api.js"]
    sub4 -->|Calls `_mp_js_init`| sub1["ports/webassembly/main.c"]
    sub1 -->|Initializes C Stack| sub2["mp_cstack_init_with_sp_here"]
    sub1 -->|Initializes GC Heap| sub3["gc_init"]
    sub1 -->|Mounts VFS| sub6["mp_vfs_mount"]

    style sub1 fill:none,stroke:black,stroke-width:2px
    style sub4 fill:none,stroke:black,stroke-width:2px
```
*Diagram 1: Runtime Initialization Flow*

Sources: `ports/webassembly/Makefile:38-140](), [ports/webassembly/mpconfigport.h:37-68](), [ports/webassembly/main.c:76-111]()`

---

## 2. Bi-Directional Proxying Layer (`proxy_c` and `proxy_js`)

To bridge the distinct memory models and type systems of JavaScript and MicroPython, the port implements a dual-sided proxy layer:
* **`proxy_c.c` / `objjsproxy.c`**: Manages references to JavaScript objects (`mp_obj_jsproxy_t`) inside the C runtime, maintaining tracking lists (`proxy_c_ref`) and lookup dictionaries (`proxy_c_dict`) [ports/webassembly/proxy_c.c:35-124](). Attributes accessed on a `JsProxy` trigger Emscripten `EM_JS` helper functions like `lookup_attr`, `store_attr`, and function invocation handlers (`call0`, `call1`, `calln`) [ports/webassembly/objjsproxy.c:35-176]().
* **`proxy_js.js`**: Manages references to Python objects (`PyProxy`) on the JavaScript side, utilizing `proxy_js_ref`, `proxy_js_map`, and a `FinalizationRegistry` (`pyProxyFinalizationRegistry`) to automatically release Python-side references when JavaScript proxies are garbage collected [ports/webassembly/proxy_js.js:55-76]().

```mermaid
graph TD
    sub0 ["JavaScript Side"]
    sub0 -->|JS Object / Function| sub1["ports/webassembly/proxy_js.js"]
    sub1 -->|`proxy_convert_js_to_mp_obj_cside`| sub2["ports/webassembly/proxy_c.c"]
    sub2 -->|`mp_obj_jsproxy_t`| sub3["MicroPython VM"]
    
    sub3 -->|Python Object| sub4["ports/webassembly/objjsproxy.c"]
    sub4 -->|`proxy_convert_mp_to_js_obj_jsside`| sub5["ports/webassembly/proxy_js.js"]
    sub5 -->|`PyProxy` instance| sub0

    style sub2 fill:none,stroke:black,stroke-width:2px
    style sub5 fill:none,stroke:black,stroke-width:2px
```
*Diagram 2: Bi-Directional Object Proxying Architecture*

Sources: `ports/webassembly/proxy_c.c:35-124](), [ports/webassembly/proxy_js.js:27-123](), [ports/webassembly/objjsproxy.c:35-176]()`

---

## 3. High-Level JavaScript API

The high-level JavaScript API is exported by `ports/webassembly/api.js` via the `loadMicroPython()` asynchronous factory function [ports/webassembly/api.js:37-108](). It configures stdin/stdout/stderr streaming handlers, initializes memory pools, and returns an interpreter handle containing:
* `runPython(code)`: Executes synchronous MicroPython code [ports/webassembly/api.js:136-149]().
* `runPythonAsync(code)`: Executes asynchronous code, supporting top-level `await` and promise resolution [ports/webassembly/api.js:150-167]().
* `pyimport(name)`: Imports a Python module and returns a proxied handle [ports/webassembly/api.js:91-100]().
* `registerJsModule(name, module)`: Registers a JavaScript object to be importable directly from Python via `import name` [ports/webassembly/api.js:124-134]().

Sources: `ports/webassembly/api.js:37-185]()`

---

## 4. Asyncio and Promise Integration

The port features a custom `asyncio` runtime (`ports/webassembly/asyncio/core.py`) tailored for JavaScript and WebAssembly concurrency models [ports/webassembly/asyncio/core.py:1-8](). 

Key components include:
* **`ThenableEvent`**: Wraps JavaScript Promises / Thenables (`thenable.then(self.set, self.cancel)`) to yield control back to the MicroPython task queue while awaiting asynchronous JavaScript operations (such as `js.fetch`) [ports/webassembly/asyncio/core.py:80-116]().
* **`_run_iter()`**: Manages the event loop task queue (`_task_queue`), scheduling timeouts via browser/Node.js `setTimeout` (`_schedule_run_iter`) when execution delays are required [ports/webassembly/asyncio/core.py:123-150]().

```mermaid
graph TD
    sub0 ["MicroPython Coroutine"] -->|Awaits JS Promise| sub1["ports/webassembly/asyncio/core.py:ThenableEvent"]
    sub1 -->|Registers callbacks| sub2["JavaScript Promise / Thenable"]
    sub2 -->|Resolves / Rejects| sub1
    sub1 -->|`_task_queue.push(waiting)`| sub3["ports/webassembly/asyncio/core.py:_run_iter"]
    sub3 -->|Resumes Task Execution| sub0

    style sub1 fill:none,stroke:black,stroke-width:2px
    style sub3 fill:none,stroke:black,stroke-width:2px
```
*Diagram 3: Asyncio Promise Interoperability Flow*

Sources: `ports/webassembly/asyncio/core.py:1-198]()`

---

