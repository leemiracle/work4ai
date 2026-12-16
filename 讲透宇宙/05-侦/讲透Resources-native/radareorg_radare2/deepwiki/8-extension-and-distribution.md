<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 8 Extension and Distribution · fetched 2026-11-16 -->

# Extension and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/pic/plugin.c](libr/arch/p/pic/plugin.c)
- [libr/core/cplugin.c](libr/core/cplugin.c)
- [libr/include/r_event.h](libr/include/r_event.h)
- [libr/include/r_util/r_file.h](libr/include/r_util/r_file.h)
- [libr/include/r_util/r_sandbox.h](libr/include/r_util/r_sandbox.h)
- [libr/include/r_util/r_sys.h](libr/include/r_util/r_sys.h)
- [libr/lang/p/qjs.c](libr/lang/p/qjs.c)
- [libr/lang/p/qjs/arch.c](libr/lang/p/qjs/arch.c)
- [libr/lang/p/qjs/core.c](libr/lang/p/qjs/core.c)
- [libr/lang/p/qjs/loader.c](libr/lang/p/qjs/loader.c)
- [libr/lang/p/qjs/test.qjs](libr/lang/p/qjs/test.qjs)
- [libr/lang/p/tsc.c](libr/lang/p/tsc.c)
- [libr/main/r2pm.c](libr/main/r2pm.c)
- [libr/util/file.c](libr/util/file.c)
- [libr/util/sandbox.c](libr/util/sandbox.c)
- [libr/util/sys.c](libr/util/sys.c)
- [libr/util/syscmd.c](libr/util/syscmd.c)
- [man/r2pm.1](man/r2pm.1)
- [mk/termux-host.mk](mk/termux-host.mk)
- [shlr/qjs/Makefile](shlr/qjs/Makefile)
- [shlr/qjs/js_r2papi.c](shlr/qjs/js_r2papi.c)
- [shlr/qjs/js_r2papi.qjs](shlr/qjs/js_r2papi.qjs)
- [shlr/qjs/js_repl.c](shlr/qjs/js_repl.c)
- [shlr/qjs/js_repl.qjs](shlr/qjs/js_repl.qjs)
- [shlr/qjs/js_require.c](shlr/qjs/js_require.c)
- [shlr/qjs/package.json](shlr/qjs/package.json)
- [test/db/cmd/cmd_js](test/db/cmd/cmd_js)
- [test/db/cmd/posixshell](test/db/cmd/posixshell)
- [test/db/cmd/sandbox](test/db/cmd/sandbox)
- [test/db/tools/r2pm](test/db/tools/r2pm)
- [test/unit/test_util.c](test/unit/test_util.c)

</details>



This page documents the systems for extending radare2 and distributing those extensions. Radare2 is designed as a modular framework where most functionality is implemented via plugins. These plugins can be distributed as part of the core distribution or managed via external package management.

## Plugin Architecture (RLib)

The core of radare2's extensibility is the `RLib` subsystem, which manages the loading, validation, and lifecycle of plugins. Plugins in radare2 are typically shared libraries (`.so`, `.dylib`, or `.dll`) that export a specific symbol named `radare_plugin` [libr/include/r_lib.h:20]().

### Plugin Lifecycle and Management

Plugins are categorized by type, such as IO, Debug, Analysis, or Assembler [libr/include/r_lib.h:100-120](). The `RLib` structure maintains lists of loaded plugins and handlers for each type [libr/include/r_lib.h:128-142]().

- **ABI Validation**: To prevent crashes, r2 validates the `abiversion` of a plugin against the current framework version [libr/include/r_lib.h:26-27](), [libr/include/r_lib.h:93]().
- **Safe Loading**: The system supports a "safe loading" mode which can validate a plugin without executing its constructors [libr/util/lib.c:19-33]().
- **Internal vs. External**: Plugins can be built-in (static) or loaded dynamically from directories like `~/.local/share/radare2/plugins` [libr/include/r_lib.h:160-166]().

For details, see [Plugin Development Guide](#8.1).

### Code Entity Map: Plugin System

```mermaid
graph TD
    subgraph "RLib Core Entities"
        RLib["RLib (struct)<br/>Central registry"]
        RLibPlugin["RLibPlugin (struct)<br/>Loaded instance"]
        RLibHandler["RLibHandler (struct)<br/>Type-specific manager"]
        RLibStruct["RLibStruct (struct)<br/>The 'radare_plugin' symbol"]
    end

    subgraph "Loading Logic"
        r_lib_new["r_lib_new()<br/>Initialize registry"]
        r_lib_open["r_lib_open()<br/>Load specific file"]
        r_lib_dl_open["r_lib_dl_open()<br/>OS-level dlopen/LoadLibrary"]
        r_lib_run_handler["r_lib_run_handler()<br/>Execute constructor"]
    end

    RLib --> RLibPlugin
    RLib --> RLibHandler
    RLibPlugin --> RLibStruct
    r_lib_open --> r_lib_dl_open
    r_lib_open --> r_lib_run_handler
    r_lib_run_handler --> RLibHandler
```
Sources: [libr/include/r_lib.h:64-94](), [libr/include/r_lib.h:128-142](), [libr/util/lib.c:14-86](), [libr/util/lib.c:178-197]()

## Package Manager (r2pm)

`r2pm` is the official package manager for radare2. It handles the discovery, installation, and updates of external plugins, tools, and documentation. It operates by managing git repositories and executing package scripts to build and install extensions.

- **Repository**: By default, it uses the [radare2-pm](https://github.com/radareorg/radare2-pm) repository as its database [libr/main/r2pm.c:8]().
- **Environment**: It manages its own directory structure for git clones (`R2PM_GITDIR`) and package metadata (`R2PM_DBDIR`) [libr/main/r2pm.c:190-210]().
- **Actions**: Supports installation (`-i`), uninstallation (`-u`), searching (`-s`), and global system-wide installation (`-gi`) [libr/main/r2pm.c:16-43]().
- **Registration**: Once installed, packages are registered in the `pkg` directory with installation dates and metadata [libr/main/r2pm.c:222-238]().

For details, see [Package Manager (r2pm)](#8.2).

Sources: [libr/main/r2pm.c:16-43](), [libr/main/r2pm.c:190-214](), [libr/main/r2pm.c:222-238](), [man/r2pm.1:3-69]()

## Scripting and Language Bindings

Radare2 provides multiple ways to script the framework beyond C plugins.

- **RLang**: A plugin type (`R_LIB_TYPE_LANG`) that allows implementing r2 plugins in high-level languages like Python, Lua, or JavaScript [libr/include/r_lib.h:103]().
- **QuickJS Integration**: Radare2 bundles the QuickJS engine (`qjs`) for high-performance JavaScript scripting directly within the core. The `QjsPluginManager` handles JavaScript-based core, arch, IO, and assembly plugins [libr/lang/p/qjs.c:136-145]().
- **r2pipe**: A simple protocol for interacting with r2 from any language using pipes, sockets, or HTTP. The `R2Shell` class in JavaScript provides a high-level API over `r2pipe` [shlr/qjs/js_r2papi.qjs:10-18]().
- **TypeScript Support**: Support for TypeScript is provided through the `tsc` lang plugin [libr/lang/p/tsc.c]().

For details, see [Scripting and Language Bindings](#8.3).

Sources: [libr/include/r_lib.h:103](), [libr/lang/p/qjs.c:136-145](), [shlr/qjs/js_r2papi.qjs:10-18](), [libr/lang/p/tsc.c]()

## Testing Framework (r2r)

The `r2r` (radare2 regression) framework is used to ensure the stability of the codebase and its extensions.

- **Test Database**: Tests are defined in a JSON or key-value format within `test/db/`.
- **Execution**: The framework runs r2 commands and compares the output against expected results.
- **Sandboxing**: Tests often utilize the sandbox system to ensure security and isolation during execution [libr/util/sandbox.c:157-162]().

For details, see [Testing Framework](#8.4).

Sources: [test/db/tools/r2pm:1-5](), [libr/util/sandbox.c:157-162]()

## Code Entity Bridge: Distribution Logic

This diagram illustrates how the `RCore` orchestrator interacts with the filesystem and the plugin system to load extensions.

```mermaid
graph LR
    subgraph "Filesystem Space"
        UserPlugins["~/.local/share/radare2/plugins"]
        SysPlugins["/usr/lib/radare2/plugins"]
        Scripts["p/script.js, p/script.py"]
    end

    subgraph "Code Entity Space"
        RCore["RCore (struct)<br/>Central context"]
        r_core_loadlibs["r_core_loadlibs()<br/>Main entry point"]
        load_plugins["load_plugins()<br/>Scan directories"]
        load_scripts["load_scripts()<br/>Auto-run scripts"]
        r_lib_opendir["r_lib_opendir()<br/>Iterate and dlopen"]
    end

    RCore --> r_core_loadlibs
    r_core_loadlibs --> load_plugins
    r_core_loadlibs --> load_scripts
    load_plugins --> r_lib_opendir
    r_lib_opendir --> UserPlugins
    r_lib_opendir --> SysPlugins
    load_scripts --> Scripts
```
Sources: [libr/core/libs.c:57-72](), [libr/core/libs.c:119-158](), [libr/util/file.c:54-91]()

## Filesystem and Utility Integration

Extending radare2 often involves interacting with the filesystem and sandboxing mechanisms.

- **r_file**: Provides cross-platform abstractions for file operations, path resolution, and directory traversal [libr/include/r_util/r_file.h:23-86]().
- **Sandbox**: A security layer that restricts file access and system calls. It checks paths for directory traversal and manages "grains" of allowed operations [libr/util/sandbox.c:65-120](), [libr/util/sandbox.c:151-155]().
- **System Commands**: The `r_syscmd` utilities provide internal implementations of common shell commands like `ls`, `cat`, and `mkdir` that respect the r2 environment [libr/util/syscmd.c:147-152]().

Sources: [libr/include/r_util/r_file.h:23-86](), [libr/util/sandbox.c:65-120](), [libr/util/sandbox.c:151-155](), [libr/util/syscmd.c:147-152]()

---

