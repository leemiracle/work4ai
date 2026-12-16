<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 7 Build System & CI/CD · fetched 2026-11-22 -->

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [VERSION](VERSION)
- [build.sh](build.sh)
- [ci/release/update-version.sh](ci/release/update-version.sh)
- [cmake/RAPIDS.cmake](cmake/RAPIDS.cmake)
- [cmake/rapids_config.cmake](cmake/rapids_config.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [java/.gitignore](java/.gitignore)
- [java/README.md](java/README.md)
- [java/build.sh](java/build.sh)
- [java/cuvs-java/pom.xml](java/cuvs-java/pom.xml)
- [java/internal/CMakeLists.txt](java/internal/CMakeLists.txt)
- [java/panama-bindings/generate-bindings.sh](java/panama-bindings/generate-bindings.sh)
- [python/cuvs/CMakeLists.txt](python/cuvs/CMakeLists.txt)
- [python/libcuvs/CMakeLists.txt](python/libcuvs/CMakeLists.txt)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and scope

This page summarizes how cuVS coordinates its C++/CUDA build, language-specific builds, tests, release version updates, and documentation build entrypoint. It is a parent page: detailed configuration and workflows are covered in the child pages below. The root `build.sh` exposes targets for C++, Python, Rust, Go, Java, Lucene, docs, tests, benchmarks, and examples [build.sh:22-37]().

Sources: [build.sh:22-37]()

---

## Unified Build Entrypoint: `build.sh`

The root `build.sh` provides a common interface for invoking component builds and related tasks. It defaults to Ninja when no CMake generator is specified and identifies separate build directories for C++, Python, Rust, and Java [build.sh:77-93](), [build.sh:127-128](). Its targets are entrypoints to the underlying component build systems, rather than a replacement for them.

| Target | Component or task | Build-system connection |
| :--- | :--- | :--- |
| `libcuvs` | C++ core and C-wrapper library | CMake [build.sh:26-27]() |
| `python` | Python package | Python build target [build.sh:28]() |
| `rust` | Rust bindings | Rust build target [build.sh:29]() |
| `go` | Go bindings | Go build target [build.sh:30]() |
| `java` | Java bindings | Java build target [build.sh:31]() |
| `lucene` | Lucene codecs; requires Java bindings | Java build target [build.sh:32]() |
| `docs` | Documentation | Documentation build target [build.sh:33]() |
| `tests` | Test targets | Test build target [build.sh:34]() |
| `bench-ann` | ANN benchmarks | Benchmark build target [build.sh:35]() |
| `examples` | Example programs | Example build target [build.sh:36]() |

Sources: [build.sh:22-37](), [build.sh:77-93](), [build.sh:127-128]()

**Build entrypoints and code entities**

```mermaid
flowchart LR
    root["build.sh"]
    cpp["libcuvs"]
    python["python"]
    rust["rust"]
    go["go"]
    java["java"]
    lucene["lucene"]
    docs["docs"]
    tests["tests"]
    bench["bench-ann"]
    examples["examples"]
    cmake["cpp/CMakeLists.txt"]
    pycmake["python/cuvs/CMakeLists.txt"]
    javabuild["java/build.sh"]
    maven["java/cuvs-java/pom.xml"]

    root --> cpp
    root --> python
    root --> rust
    root --> go
    root --> java
    root --> lucene
    root --> docs
    root --> tests
    root --> bench
    root --> examples
    cpp --> cmake
    python --> pycmake
    java --> javabuild
    javabuild --> maven
```

Sources: [build.sh:22-37](), [cpp/CMakeLists.txt:6-29](), [python/cuvs/CMakeLists.txt:8-25](), [java/build.sh:28-50](), [java/cuvs-java/pom.xml:5-16]()

---

## Build System Architecture

The native C++ project is configured through `cpp/CMakeLists.txt`, which initializes RAPIDS CMake modules, configures C/C++ and optionally CUDA languages, and exposes build options for libraries, tests, benchmarks, and multi-GPU support [cpp/CMakeLists.txt:6-29](), [cpp/CMakeLists.txt:60-86](). The root `build.sh` coordinates this native build with language targets; for detailed CMake configuration, see [C++ CMake Build System](#7.1).

Sources: [cpp/CMakeLists.txt:6-29](), [cpp/CMakeLists.txt:60-86](), [build.sh:22-37]()

### C++ & CUDA (CMake)

CMake controls the native cuVS build and its options, including CPU-only builds, test and C-library builds, and CUDA architecture initialization [cpp/CMakeLists.txt:13-29](), [cpp/CMakeLists.txt:60-86](). For details, see [C++ CMake Build System](#7.1).

Sources: [cpp/CMakeLists.txt:13-29](), [cpp/CMakeLists.txt:60-86]()

### Python & Conda Packaging

The Python package has a CMake project in `python/cuvs/CMakeLists.txt`; it initializes CUDA and Cython build support, finds cuVS components, and adds Python package subdirectories [python/cuvs/CMakeLists.txt:8-25](), [python/cuvs/CMakeLists.txt:33-59](). The packaging and Conda recipe details are covered in [Python & Conda Packaging](#7.2).

Sources: [python/cuvs/CMakeLists.txt:8-25](), [python/cuvs/CMakeLists.txt:33-59]()

### Multi-Language Bindings

The root build script has separate targets for Rust, Go, and Java, and a Lucene target that requires Java bindings [build.sh:22-37](). The Java build script configures and builds native support, generates Panama bindings, then runs Maven verification for `cuvs-java` [java/build.sh:28-50](). For language-binding build details, see [Python & Conda Packaging](#7.2) for Python packaging and [CI/CD Workflows & Testing](#7.3) for build and test automation.

Sources: [build.sh:22-37](), [java/build.sh:28-50]()

---

## CI/CD Workflows & Testing

The supplied build configuration shows how C++ tests are registered: `cpp/tests/CMakeLists.txt` enables testing, defines a shared test entrypoint, and uses `ConfigureTest` to create and register test executables [cpp/tests/CMakeLists.txt:8-20](), [cpp/tests/CMakeLists.txt:22-46](), [cpp/tests/CMakeLists.txt:100-110](). The root build script also exposes options for limiting test targets, selecting a cache tool, and building Java tests [build.sh:45-68](). For GitHub Actions pipelines and broader CI details, see [CI/CD Workflows & Testing](#7.3).

Sources: [cpp/tests/CMakeLists.txt:8-20](), [cpp/tests/CMakeLists.txt:22-46](), [cpp/tests/CMakeLists.txt:100-110](), [build.sh:45-68]()

**Test build flow and code entities**

```mermaid
flowchart LR
    build["build.sh"]
    target["tests"]
    cmake["cpp/tests/CMakeLists.txt"]
    enable["enable_testing"]
    configure["ConfigureTest"]
    register["rapids_test_add"]
    exe["NEIGHBORS_TEST"]
    build --> target
    target --> cmake
    cmake --> enable
    cmake --> configure
    configure --> exe
    configure --> register
```

Sources: [build.sh:22-35](), [cpp/tests/CMakeLists.txt:8-13](), [cpp/tests/CMakeLists.txt:22-46](), [cpp/tests/CMakeLists.txt:100-110](), [cpp/tests/CMakeLists.txt:117-124]()

---

## Documentation Site (Fern & Doxygen)

The root build script includes a `docs` target and sets `FERN_DOCS_DIR` to the repository’s `fern` directory [build.sh:22-37](), [build.sh:77-84](). The supplied files do not show the docs navigation or generation configuration; for those details, see [Documentation Site (Fern & Doxygen)](#7.4).

Sources: [build.sh:22-37](), [build.sh:77-84]()

---

## Release & Versioning

`ci/release/update-version.sh` accepts a version and a `main` or `release` run context, with command-line input taking precedence over the environment variable and default [ci/release/update-version.sh:8-19](), [ci/release/update-version.sh:34-68](). It updates the root `VERSION` and `RAPIDS_BRANCH`, dependency pins, Python project metadata, workflow references, and selected documentation and code references [ci/release/update-version.sh:103-135](), [ci/release/update-version.sh:137-165](). The Java Maven project also marks its version for automatic update by this script [java/cuvs-java/pom.xml:9-13]().

**Release version update flow**

```mermaid
flowchart LR
    script["ci/release/update-version.sh"]
    context["RUN_CONTEXT"]
    version["VERSION"]
    branch["RAPIDS_BRANCH"]
    deps["dependencies.yaml"]
    projects["python/*/pyproject.toml"]
    workflows[".github/workflows/*.yaml"]
    rust["rust/Cargo.toml"]
    docs["fern/pages/developer_guide.md"]
    pom["java/cuvs-java/pom.xml"]

    script --> context
    script --> version
    script --> branch
    script --> deps
    script --> projects
    script --> workflows
    script --> rust
    script --> docs
    script -. "Java version update marker" .-> pom
```

Sources: [ci/release/update-version.sh:52-68](), [ci/release/update-version.sh:103-135](), [ci/release/update-version.sh:137-159](), [java/cuvs-java/pom.xml:9-13]()

---

## Child Pages

- [C++ CMake Build System](#7.1) — CMake configuration, dependencies, CUDA architecture setup, and JIT LTO generation.
- [Python & Conda Packaging](#7.2) — Python packaging and Conda build details.
- [CI/CD Workflows & Testing](#7.3) — CI pipelines, test automation, and related checks.
- [Documentation Site (Fern & Doxygen)](#7.4) — Documentation build and site configuration.

---

