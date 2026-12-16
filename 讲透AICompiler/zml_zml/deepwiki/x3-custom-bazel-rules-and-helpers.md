<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page Custom Bazel Rules and Helpers · fetched 2026-11-17 -->

# Custom Bazel Rules and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zed/settings.json](.zed/settings.json)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/bazel.zig](bazel/bazel.zig)
- [bazel/http_deb_archive.bzl](bazel/http_deb_archive.bzl)
- [bazel/stamp/BUILD.bazel](bazel/stamp/BUILD.bazel)
- [bazel/stamp/genstamp.c](bazel/stamp/genstamp.c)
- [bazel/stamp/stamp.zig](bazel/stamp/stamp.zig)
- [bazel/swig.bzl](bazel/swig.bzl)
- [bazel/zig_proto_library.bzl](bazel/zig_proto_library.bzl)
- [bazel/zig_srcs.bzl](bazel/zig_srcs.bzl)
- [third_party/com_google_sentencepiece/BUILD.bazel](third_party/com_google_sentencepiece/BUILD.bazel)
- [third_party/com_google_sentencepiece/repo.bzl](third_party/com_google_sentencepiece/repo.bzl)
- [third_party/com_google_sentencepiece/sentencepiece.bazel](third_party/com_google_sentencepiece/sentencepiece.bazel)
- [third_party/org_swig_swig/swig.bazel](third_party/org_swig_swig/swig.bazel)
- [third_party/xla/llvm.bzl](third_party/xla/llvm.bzl)
- [tools/workspace_status.sh](tools/workspace_status.sh)
- [zml/tokenizer/sentencepiece/BUILD.bazel](zml/tokenizer/sentencepiece/BUILD.bazel)

</details>



This page documents the custom Bazel build rules and supporting helper files housed in the `bazel/` directory of the ZML codebase. These build rules extend and tailor Bazel’s capabilities to the specific needs of ZML’s complex build pipeline, especially for Zig language support, protocol buffers integration, and third-party dependency handling.

The directory contains Starlark (.bzl) rules and Zig build entry points, covering:

- Custom rules for Zig source and proto compilation
- Helpers for package fetching, patching, and archive extraction
- Facilities for SWIG-based bindings generation
- Low-level runtime stamping and build metadata embedding
- Base Zig library for runfiles support during execution

---

## Overview of Key Files in `bazel/`

| File                    | Purpose                                                                                     |
|-------------------------|---------------------------------------------------------------------------------------------|
| `patchelf.bzl`          | (Not shown) Likely handles ELF binary patching for runtime library dependencies.            |
| `cc_import.bzl`          | (Not shown) Custom import rules for prebuilt C/C++ artifacts or libraries integration.      |
| `http_deb_archive.bzl`   | Implements a custom repository rule to fetch Debian package archives over HTTP, extract specific `data.tar.*` layers, and perform selective unpacking with patch support. |
| `http_aea_archive.bzl`   | (Not shown) Presumably similar to `http_deb_archive.bzl` but targeted to Apple Enterprise Archives (AEA) or related tooling. |
| `swig.bzl`               | Custom Bazel build rule wrapping SWIG execution, generates C++ sources and headers from SWIG interface files with fine control over compiler flags and dependencies. |
| `zig_proto_library.bzl`  | Implements a `zig_proto_library` rule for compiling Protobuf `.proto` definitions to Zig `.pb.zig` sources using a Zig protobuf plugin integration. |
| `zig_srcs.bzl`           | (Not shown) Likely a helper for assembling Zig source sets in Bazel packages.                |
| `stamping/`              | Contains build stamping utilities: generating source files embedding SCM revision/build metadata, integrating C and Zig stamping libraries for build consistency. |
| `bazel.zig`              | Zig source providing runfiles initialization code so binaries can resolve Bazel data dependencies at runtime reliably. |

---

## bazel.zig — Runfiles Initialization (Loading Bazel Data at Runtime)

The `bazel.zig` file implements initialization logic needed to support Bazel’s runfiles manifest system for Zig binaries, enabling Zig programs to locate their data dependencies at runtime regardless of how Bazel executes them.

- The file imports `bazel_runfiles` (a Zig wrapper around Bazel’s runfiles library).
- It exports a special linker-placed initialization function `_bazel_runfiles_init` that captures command-line arguments and environment variables.
- On initialization, it creates a global runfiles resolver `runfiles_global` using Bazel environment variables `RUNFILES_DIR` or `RUNFILES_MANIFEST_FILE` with standard allocator and I/O.
- The function `runfiles(source_repository: []const u8)` wraps access to the `runfiles_global` state scoped to a given repository name.
- The code supports different object formats for proper placement of the init function (Mach-O, ELF).

This allows Zig tools and binaries to resolve their runfiles (data deps) robustly in a Bazel build sandbox.

```zig
export const _bazel_runfiles_init linksection(init_array_section) = &struct {
    fn call(argc: c_int, argv: [*c][*:0]u8, envp: [*:null]?[*:0]u8) callconv(.c) void {
        ...
        runfiles_global = bazel_runfiles.Runfiles.create(...);
    }
}.call;

pub fn runfiles(source_repository: []const u8) !bazel_runfiles.Runfiles.WithSourceRepo {
    return runfiles_global.withSourceRepo(source_repository);
}
```

Sources: `bazel/bazel.zig:1-36`  
---

## swig.bzl — SWIG Rule Wrapper for C++ Bindings Generation

The `swig.bzl` file defines a sophisticated custom Bazel rule `_swig_cc_library` that automates invoking SWIG to generate C++ binding code from SWIG interface files.

### Implementation details:
- It collects compiler flags including C++17 standard, module name, defines, and features.
- It integrates with Bazel’s C++ toolchain detection to add builtin include directories and feature configurations.
- It merges compilation contexts from dependencies to correctly propagate defines and include paths.
- The rule runs SWIG executable `_swig` (defaulting to `@org_swig_swig//:swig`) to produce `.cpp` and `.h` outputs.
- It declares outputs for the generated source and header files and exposes them via Bazel's `DefaultInfo` and `OutputGroupInfo`.
- The façade function `swig_cc_library(name, deps, ...)` wraps this implementation to produce a layered target:
  - A `.swig` target running SWIG
  - Filegroups for generated headers and sources
  - A `cc_library` exposing the full library

This rule allows ZML to embed high-quality C++ bindings generated via SWIG easily and consistently.

```starlark
def _swig_cc_library_impl(ctx):
    ...
    cc_toolchain = find_cc_toolchain(ctx)
    ...
    ctx.actions.run(
        inputs = inputs,
        outputs = outputs,
        executable = ctx.executable._swig,
        arguments = [args],
        ...
    )
    ...
    
_swig_cc_library = rule(
    implementation = _swig_cc_library_impl,
    attrs = { ... },
)

def swig_cc_library(name, deps = [], **kwargs):
    _swig_cc_library(
        name = "{}.swig".format(name),
        deps = deps,
        **kwargs
    )
    native.filegroup(
        name = "{}.hdrs".format(name),
        srcs = [":{}.swig".format(name)],
        output_group = "hdrs",
    )
    native.filegroup(
        name = "{}.srcs".format(name),
        srcs = [":{}.swig".format(name)],
        output_group = "srcs",
    )
    cc_library(
        name = name,
        hdrs = [":{}.hdrs".format(name)],
        srcs = [":{}.srcs".format(name)],
        deps = deps,
    )
```

Sources: `bazel/swig.bzl:1-154`

---

## http_deb_archive.bzl — Custom HTTP Debian Archive Fetch and Extraction

The `http_deb_archive.bzl` Starlark file implements a complex repository rule to fetch Debian `.deb` archives over HTTP and extract their contents for use as Bazel dependencies.

### Key features and flow:
- Accepts either a single `url` or multiple `urls` as download sources.
- Downloads the `.deb` archive, then extracts the embedded `data.tar.*` payload from the Debian package.
- It supports different compression formats (`.gz`, `.xz`, `.zst`) dynamically by checking for presence.
- Selective inclusion and exclusion of specific file patterns inside the archive is supported via `includes` and `excludes` attributes.
- Processes `strip_prefix` to handle directory layout transformations after extraction.
- Creates placeholder marker files `.http_deb_archive.keep` in directories to avoid Bazel pruning.
- Uses a host platform BSD tar tool executable (`@bsd_tar_toolchains_...`) for extraction.
- Integrates patch application and selective file symlinking for local file overlays.
- Maintains reproducibility metadata with integrity hashes mapped for downloaded files and patches.

This rule is tailored to automatically download and unpack Debian archives as Bazel external repositories with fine control.

```starlark
def _http_deb_archive_impl(rctx):
    source_urls = _get_source_urls(rctx)
    archive = _downloaded_archive_name(rctx, source_urls)
    archive_info = rctx.download(source_urls, archive, ...)
    
    host_bsdtar = _host_bsdtar_label(rctx)
    res = rctx.execute([rctx.path(host_bsdtar), "-xf", archive, "--include=data.tar.*"])
    
    for ext in ["gz", "xz", "zst"]:
        data = "data.tar.{}".format(ext)
        if rctx.path(data).exists:
            archive = data
            break
    
    ...
    rctx.file(keep_file, "")
```

Sources: `bazel/http_deb_archive.bzl:1-191 (partial)`

---

## zig_proto_library.bzl — Zig Protobuf Compilation Rule

The `zig_proto_library.bzl` file defines a `zig_proto_library` rule to bridge protobuf `.proto` files with Zig source generation.

### Design and code flow:
- The rule expects exactly one dependency which is a `proto_library` target.
- It relies on a Zig protobuf compiler toolchain (default `@zig-protobuf//:zig_toolchain`).
- Uses an aspect `zig_proto_library_aspect` applied transitively to compile `.proto` files into corresponding `.pb.zig` files.
- Declares `ZigModuleInfo` provider modules for seamless Zig integration.
- Allows custom `import_name` to rename the generated Zig module for user convenience.
- Uses `proto_common.compile` to drive protobuf compilation, ensuring the generated Zig source is properly declared.
- The aspect also handles importing dependencies to produce a complete Zig module graph.

This rule simplifies generating and managing Zig protobuf bindings inside Bazel.

```starlark
def _zig_proto_library_impl(ctx):
    if len(ctx.attr.deps) != 1:
        fail("Requires exactly one 'deps'")

    (dep,) = ctx.attr.deps
    module = dep[ZigModuleInfo]
    import_name = ctx.attr.import_name or ctx.label.name

    if import_name:
        args = {k: getattr(module, k) for k in keys}
        args["name"] = import_name
        module = zig_module_info(**args)
    return [module]

zig_proto_library = rule(
    implementation = _zig_proto_library_impl,
    attrs = {
        "deps": attr.label_list(aspects=[zig_proto_library_aspect], ...),
        "import_name": attr.string(default=""),
    },
    provides = [ZigModuleInfo],
)
```

Sources: `bazel/zig_proto_library.bzl:1-109`

---

## Stamping Utilities — Embedding Build Metadata

In `bazel/stamp/`, a group of build targets and libraries generate source code embedding SCM revision, build timestamp, and other version data for runtime introspection.

- `stamp_cc_src` target generates a C source file `stamp.c` with build-time variables capturing version info.
- `genstamp` binary is a helper C tool to create stamping data from bazel stable/volatile status files.
- These are linked into a `zig_library` called `zig` in the stamp package.
- This stamp library is integrated as a dependency for other components to embed build info.

This stamping infrastructure ensures the generated binaries can report version and source control information for diagnostics and reproducibility.

Sources: `bazel/stamp/BUILD.bazel:1-38`

---

## bazel/BUILD.bazel — Package Build Targets and Dependencies

The root `bazel/BUILD.bazel` defines build targets for this directory:

- `retain_runfiles_init`: A C library exporting a special symbol to force linking of the runfiles init code, with platform-specific linker options.
- `bazel`: A Zig library wrapping `bazel.zig` that provides runfiles initialization support, depending on the runfiles C library and the `stdx` module.

These targets provide foundational binary and library components used throughout the ZML build system.

```starlark
cc_library(
    name = "retain_runfiles_init",
    linkopts = select({
        "@platforms//os:macos": ["-Wl,-u,__bazel_runfiles_init"],
        "//conditions:default": ["-Wl,-u,_bazel_runfiles_init"],
    }),
)

zig_library(
    name = "bazel",
    main = "bazel.zig",
    tags = ["manual"],
    visibility = ["//visibility:public"],
    deps = [
        ":retain_runfiles_init",
        "//stdx",
        "@rules_zig//zig/runfiles",
    ],
)
```

Sources: `bazel/BUILD.bazel:1-23`

---

# Integration and Data Flow Diagrams

Below are mermaid sequence and architecture diagrams illustrating the relationships among these custom Bazel rules and helpers in the ZML build pipeline.

### Diagram 1: Build System Components and Custom Rules Overview

```mermaid
graph TD
    A[Bazel Build Invocations] -->|Uses| B[Custom Bazel Rules]
    B --> C{Custom Rules}
    C --> |Runfiles Support| D[bazel.zig ↔ retain_runfiles_init]
    C --> |SWIG Bindings| E[swig.bzl Rule]
    C --> |Proto to Zig| F[zig_proto_library.bzl]
    C --> |Debian Archives| G[http_deb_archive.bzl]
    C --> |Stamping| H[stamp/]
    
    D -->|Zig Runtime Initialization| I[Zig Binary]
    E -->|Generates C++ Sources| J[C++ Libraries]
    F -->|Generates Zig Proto Sources| K[Zig Libraries]
    G -->|Downloads & Extracts| L[External Dep Data]
    H -->|Generates Build Metadata| M[Version Info Embedded]

    style B fill:#eee,stroke:#333,stroke-width:1px
```

Sources: `bazel/BUILD.bazel`, `bazel/bazel.zig`, `bazel/swig.bzl`, `bazel/zig_proto_library.bzl`, `bazel/http_deb_archive.bzl`, `bazel/stamp/BUILD.bazel`

### Diagram 2: SWIG Code Generation Flow

```mermaid
sequenceDiagram
    participant User as User Build Target
    participant Bazel as Bazel
    participant SWIGExec as SWIG Executable
    participant CppLib as cc_library Target

    User->>Bazel: Requests swig_cc_library(name, interface, srcs, ...)
    Bazel->>SWIGExec: Executes SWIG with args (module, defines, includes, features)
    SWIGExec-->>Bazel: Outputs generated .cpp and .h files
    Bazel->>CppLib: Declares cc_library with generated CPP and headers
    CppLib-->>User: Provides compiled C++ library
```

Sources: `bazel/swig.bzl:7-154`

### Diagram 3: Zig Protobuf Compilation in Bazel Pipeline

```mermaid
flowchart TD
    ProtoLib[proto_library Target]
    zig_proto_library_aspect -->|Compiles .proto to .pb.zig| ZigSrc[Zig Proto Sources]
    ZigMod[zig_proto_library Rule] --> ProtoLib
    ZigMod --> ZigSrc
    ZigSrc --> ZigBuilder[Zig Build Targets]
```

Sources: `bazel/zig_proto_library.bzl`

---

# Summary Table of Custom Rule APIs and Attributes

| Rule Name           | Type                | Key Attributes                                   | Description                                          |
|---------------------|---------------------|-------------------------------------------------|------------------------------------------------------|
| `swig_cc_library`   | `rule` (wrapper fn) | `interface`, `module`, `defines`, `deps`         | Generates C++ binding sources from SWIG interface.  |
| `zig_proto_library` | `rule`              | `deps`, `import_name`                             | Translates protobuf `.proto` files to Zig sources.   |
| `http_deb_archive`  | `repository_rule`   | `url`, `urls`, `strip_prefix`, `includes`, `excludes` | Downloads and extracts Debian package archives.     |

---

# Notes

- The `patchelf.bzl` and `cc_import.bzl` files are not shown but would typically implement binary patching and C/C++ integration helpers, useful in the cross-compilation and runtime packaging steps (likely under `7.2. Runtime Packages`).
- The `http_aea_archive.bzl` is not shown, but aligned with `http_deb_archive.bzl`, probably handles archives for Apple Enterprise Archive formats, relevant for the Metal runtime packaging.
- The stamping system is integrated into the core build to ensure binaries carry version metadata useful for runtime diagnostics and CI traceability.

---

This captures the design, implementation, and data flow of the custom Bazel rules and helpers that enable ZML's extensive build and deployment pipelines.

Sources:  
- `bazel/BUILD.bazel:1-23`  
- `bazel/bazel.zig:1-36`  
- `bazel/swig.bzl:1-154`  
- `bazel/http_deb_archive.bzl:1-191 (partial)`  
- `bazel/zig_proto_library.bzl:1-109`  
- `bazel/stamp/BUILD.bazel:1-38`

---

