<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 8 Building and Running · fetched 2026-11-19 -->

# Building and Running

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install/action.yml](.github/actions/install/action.yml)
- [.github/actions/v8-snapshot/action.yml](.github/actions/v8-snapshot/action.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.zig](build.zig)
- [build.zig.zon](build.zig.zon)

</details>



This page provides a high-level overview of the Lightpanda browser build system and runtime usage. It outlines the primary build dependencies, the build orchestration with Zig and Makefile, and the main runtime modes. For detailed technical explanations, refer to the child pages:
- [Build System](#8.1) — Deep dive into the Zig build system, dependency management, V8 snapshot creation, and platform support.
- [CLI Commands and Modes](#8.2) — Command-line interface detail, operational modes, and configuration.
- [Native and Rust Dependencies](#8.3) — Native libraries and Rust integration including sys/bindings and FFI crates.

---

## Overview

Lightpanda is built with Zig (minimum version specified in `build.zig.zon`) and depends heavily on native libraries such as V8 (prebuilt JavaScript engine), curl and its TLS stack (boringssl-zig), compression libraries (brotli, zlib, zstd), SQLite, and others [[build.zig.zon:1-60]](). The build process is controlled by Zig’s native build system (`build.zig`), with a supporting `Makefile` providing common targets and platform detection [[build.zig:19-137]](), [[Makefile:1-60]]().

Prebuilt V8 static libraries are typically downloaded to speed up build times and avoid compiling V8 from source, which can take 10+ minutes [[Makefile:35-56]](), [[.github/actions/install/action.yml:4-73]]().

The build supports multiple platforms and CPU architectures, with convenience detection in the `Makefile` (Linux and macOS x86_64/aarch64) [[Makefile:10-32]]().

---

## Build System

### Build Orchestration

The core build is implemented in `build.zig`. It performs environment validation (e.g., Zig version check), configures compiler options, sets build targets, and links native dependencies. The primary module is `lightpanda` built from `src/lightpanda.zig` [[build.zig:26-137]]().

Key features of the build system include:
- Support for sanitizers (Thread, Address, C sanitizers) via build flags [[build.zig:41-60]]().
- Linking a prebuilt or shared V8 static library (`libc_v8.a` or `.so`) [[build.zig:87-92]]().
- Building native dependencies (curl, boringssl-zig, SQLite, brotli, pcre2, zenai, and others) from source [[build.zig:133-137]]().
- Handling snapshot creation (V8 snapshot) for faster startup and runtime execution [[Dockerfile:54-57]]().
- Hot-code layout optimizations enabled by orderfiles on Linux with LLD [[build.zig:92-94]]().

### Makefile Convenience Targets

The `Makefile` provides portability and shortcut commands for common tasks:
- `make build-v8-snapshot`: Builds V8 snapshot binary `src/snapshot.bin` using the snapshot creator executable.
- `make build`: Default release-fast build; depends on snapshot creation.
- `make build-dev`: Debug build without optimizations.
- `make run`: Builds and runs Lightpanda.
- `make test`: Runs unit tests.
- `make download-v8`: Downloads prebuilt V8 libraries to cache.
- `make clean`: Removes build artifacts [[Makefile:82-147]]().

Supported OS and CPU combinations detected automatically include various Linux and macOS architectures [[Makefile:14-32]]().

#### Build Call Graph Diagram

```mermaid
graph TB
    make_run["make run"]
    zig_build["zig build (build.zig)"]
    snapshot_creator["snapshot_creator executable"]
    snapshot_bin["src/snapshot.bin"]
    rust_build["cargo build (html5ever)"]
    lightpanda_bin["lightpanda executable"]

    make_run --> zig_build
    zig_build --> snapshot_creator
    snapshot_creator --> snapshot_bin
    zig_build --> rust_build
    zig_build --> lightpanda_bin
```

Sources: [build.zig:19-137](), [Makefile:80-117](), [Dockerfile:52-57]()

---

## Native and Rust Dependencies

The build integrates several native C libraries and Rust crates:

- **V8 JavaScript Engine**: Prebuilt static library from `zig-v8-fork` repository.
- **Curl HTTP stack**: Built from source including lots of compression and encryption libs such as boringssl, nghttp2, brotli, zlib [[build.zig.zon:11-58]]().
- **SQLite3**: Built from source, used for HTTP cache and IndexedDB backend.
- **PCRE2**: Regex support through PCRE2 [[build.zig.zon:50-52]]().
- **Rust crates**: `html5ever` for HTML parsing and `render` for page rendering are built via Cargo and linked [[build.zig:134-134]]().

For a detailed breakdown of dependencies and their integration, see [Native and Rust Dependencies](#8.3).

---

## Running the Browser

Lightpanda is primarily executed via its CLI, supporting multiple modes which dispatch different functionality. The main entrypoint is `src/main.zig` which initializes the application state and parses CLI arguments [[src/main.zig:55-169]]().

### Execution Modes

- **Fetch Mode (`fetch`)**: Runs a one-off fetch and content dump of a URL, optionally obeying `robots.txt`, waiting for scripts, and dumping data as HTML, Markdown, PNG or PDF [[src/main.zig:118-146]]().
- **Serve Mode (`serve`)**: Runs a WebSocket server exposing the Chrome DevTools Protocol (CDP), listening on a specified host/port for automation clients like Puppeteer or Playwright [[src/main.zig:90-117]]().
- **MCP Mode (`mcp`)**: Runs the Model Context Protocol server handling JSON-RPC commands for AI integration [[src/main.zig:147-167]]().

### Dispatch Flow Diagram

```mermaid
graph TB
    main["main()"]
    run["run(allocator, main_arena)"]
    parse_args["Config.parseArgs(main_arena)"]
    app_init["App.init(allocator, &args)"]

    main --> run
    run --> parse_args
    parse_args --> app_init

    app_init --> mode_choice{"args.mode"}

    mode_choice --> help["Print usage & exit"]
    mode_choice --> version["Print version & exit"]
    mode_choice --> serve["Serve mode (CDP Server)"]
    mode_choice --> fetch["Fetch mode"]
    mode_choice --> mcp["MCP mode"]

    serve --> server_init["lp.Server.init(app, address)"]
    server_init --> server_run["app.network.run()"]

    fetch --> lp_fetch["lp.fetch(app, url, options)"]

    mcp --> mcp_server["lp.mcp.Server.init(...)" ]
```

---

## Summary and Further References

- Building uses Zig’s native build system with extensive dependency management handled in `build.zig`.
- The `Makefile` provides easy commands for building, testing, and running.
- Prebuilt V8 static libraries dramatically reduce build times.
- Runtime modes (`fetch`, `serve`, `mcp`) are dispatched via CLI arguments.
- For detailed technical documentation on these areas, please consult:
  - [Build System](#8.1)
  - [CLI Commands and Modes](#8.2)
  - [Native and Rust Dependencies](#8.3)

---

Sources:  
[README.md:37-179](),  
[build.zig.zon:1-60](),  
[build.zig:19-137](),  
[Makefile:1-60](),  
[.github/actions/install/action.yml:4-72](),  
[Dockerfile:1-57](),  
[src/main.zig:55-169]()

---

