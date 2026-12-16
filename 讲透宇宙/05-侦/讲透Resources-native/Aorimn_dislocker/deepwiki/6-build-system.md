<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindFUSE.cmake](cmake/FindFUSE.cmake)
- [cmake/FindPackageHandleStandardArgs.cmake](cmake/FindPackageHandleStandardArgs.cmake)
- [cmake/FindPackageMessage.cmake](cmake/FindPackageMessage.cmake)
- [cmake/FindRuby.cmake](cmake/FindRuby.cmake)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/dislocker.bb](src/dislocker.bb)
- [src/dislocker.rb](src/dislocker.rb)
- [src/mbed_install.sh](src/mbed_install.sh)

</details>



This page documents the CMake build system used to compile and install Dislocker: its file layout, version derivation, dependency discovery, compiler flags, installation targets, CI pipeline, and platform-specific packaging. For information about installing the resulting binaries as an end user, see the Installation page ([2](#2)). For the tools that are produced by this build, see User Tools ([5](#5)).

---

## Overview

Dislocker uses CMake (minimum version 3.5) as its build system. The build is split across two `CMakeLists.txt` files:

| File | Role |
|---|---|
| [CMakeLists.txt:1-59]() | Top-level: sets version, author, Git metadata, delegates to `src/` |
| [src/CMakeLists.txt:1-290]() | Source-level: defines all compiler flags, finds dependencies, declares all targets |

Custom CMake modules live in the `cmake/` directory:

| File | Role |
|---|---|
| [cmake/FindFUSE.cmake]() | Locates FUSE3 via `pkg-config` |
| [cmake/FindMbedTLS.cmake]() | Locates MbedTLS (version 3 required) |
| [cmake/FindRuby.cmake]() | Locates Ruby interpreter and development headers |
| [cmake/FindPackageHandleStandardArgs.cmake]() | Standard result reporting for `find_package` |
| [cmake/FindPackageMessage.cmake]() | Deduplication helper for find-package status messages |
| [cmake/cmake_uninstall.cmake.in]() | Template for the `uninstall` target |

**Build flow diagram:**

```mermaid
flowchart TD
    TL["CMakeLists.txt\n(top-level)"]
    SRC["src/CMakeLists.txt"]
    MODS["cmake/ modules"]
    TL -->|"add_subdirectory"| SRC
    SRC -->|"find_package(MbedTLS)"| MODS
    SRC -->|"find_package(FUSE)"| MODS
    SRC -->|"find_package(Ruby)"| MODS
    SRC -->|"add_library"| LIB["libdislocker (SHARED)"]
    SRC -->|"add_executable"| BINS["dislocker-fuse\ndislocker-file\ndislocker-metadata\ndislocker-bek\ndislocker-find"]
    BINS -->|"target_link_libraries"| LIB
```

Sources: [CMakeLists.txt:1-59](), [src/CMakeLists.txt:1-30]()

---

## Version Numbering

The version is defined statically in [CMakeLists.txt:44-47]():

```
VERSION_MAJOR = 0
VERSION_MINOR = 7
VERSION_RELEASE = 3
VERSION = "0.7.3"
```

At configure time, CMake also queries Git for additional debug version metadata. If `git` is found on `PATH`, the following two commands are run [CMakeLists.txt:27-40]():

- `git rev-parse --abbrev-ref HEAD` → `GIT_RELEASE_BRANCH`
- `git log -n 1 --pretty=format:%t` → `GIT_RELEASE_COMMIT`

These are combined and passed to the compiler as `-DVERSION_DBG="<branch>:<commit>"`.

The shared library version is applied via `set_target_properties` using `VERSION` and `SOVERSION` [src/CMakeLists.txt:205]():

```
SOVERSION = "<MAJOR>.<MINOR>"   e.g. "0.7"
VERSION   = "0.7.3"
```

Sources: [CMakeLists.txt:25-47](), [src/CMakeLists.txt:205]()

---

## Preprocessor Definitions

The following `-D` definitions are set unconditionally for all compiled sources [src/CMakeLists.txt:31-45]():

| Definition | Value |
|---|---|
| `PROGNAME` | `"dislocker"` (from `PROJECT_NAME`) |
| `AUTHOR` | `"Romain Coltel"` |
| `VERSION` | `"0.7.3"` |
| `_FILE_OFFSET_BITS` | `64` (enables large file support) |
| `__OS` | `CMAKE_SYSTEM_NAME` (e.g. `"Linux"`) |
| `__LINUX` / `__DARWIN` / `__FREEBSD` | Set from uppercased system name |
| `__ARCH` | `"x86_64"` or `"x86"` |
| `__ARCH_X86_64` or `__ARCH_X86` | Architecture guard macro |

In debug builds, `DEBUG` and `__DIS_CORE_DUMPS` are additionally defined [src/CMakeLists.txt:86]().

Sources: [src/CMakeLists.txt:31-86]()

---

## CMake Options and Variables

### User-Configurable Options

| Variable | Type | Default | Meaning |
|---|---|---|---|
| `WITH_FUSE` | `option` (bool) | `ON` | Enable FUSE support; required for `dislocker-fuse` |
| `WITH_RUBY` | `STRING` | `"AUTO"` | Enable Ruby bindings: `ON`, `OFF`, or `AUTO` |
| `WARN_FLAGS` | `STRING` | `"-Wall -Wextra"` | Compiler warning flags |
| `HARDEN_FLAGS` | `STRING` | see below | Security hardening flags |
| `CFLAGS` | environment | — | Appended to `CMAKE_C_FLAGS` if set |
| `RPM_OPT_FLAGS` / `RPM_LD_FLAGS` | environment | — | For RPM-based packaging integration |
| `LIB_INSTALL_DIR` / `libdir` | path | `${prefix}/lib[64]` | Library installation directory |
| `bindir` | path | `${prefix}/bin` | Binary installation directory |
| `mandir` | path | `${prefix}/share/man` | Man page installation directory |

### `WITH_RUBY` Logic

[src/CMakeLists.txt:125-141]() shows three behaviors:

- `OFF` — Ruby bindings are skipped; `ruby.c` is excluded from `SOURCES`.
- `ON` — Ruby is required; CMake aborts if not found.
- `AUTO` (default) — Ruby is detected; bindings are silently disabled if not found.

### `WITH_FUSE` Logic

[src/CMakeLists.txt:146-160]() — `WITH_FUSE` defaults to `ON`. If FUSE cannot be found and `WITH_FUSE=ON`, CMake aborts with a fatal error. When `WITH_FUSE=OFF`, the `dislocker-fuse` target is not built.

Sources: [src/CMakeLists.txt:68-161]()

---

## Compiler Flags

### Warning Flags

Set via `WARN_FLAGS`, defaulting to `-Wall -Wextra` [src/CMakeLists.txt:68-70](). On Linux/FreeBSD, `-Wconversion` is added [src/CMakeLists.txt:97]().

### Hardening Flags

`HARDEN_FLAGS` defaults to [src/CMakeLists.txt:71-73]():

```
-fstack-protector -fstrict-aliasing -D_FORTIFY_SOURCE=2 -O1
```

All sources also receive `-fPIC` [src/CMakeLists.txt:75]().

### Linker Hardening

Applied conditionally per compiler [src/CMakeLists.txt:103-109]():

| Compiler | Extra flags |
|---|---|
| GCC (`CMAKE_COMPILER_IS_GNUCC`) | `-Wl,-z,now -Wl,-z,relro` |
| Clang | `-Qunused-arguments` |
| Other | Warning message only |

Binaries (not the shared library) are built with `-pie -fPIE` via `LINK_FLAGS` [src/CMakeLists.txt:223,238,250,256]().

### macOS-Specific Flags

On Darwin [src/CMakeLists.txt:89-101]():
- `CMAKE_FIND_FRAMEWORK` is set to `Last` to prevent system frameworks shadowing installed libraries.
- The shared linker flag `-Wl,-bind_at_load` is added.
- `iconv` is added to the link libraries.

### FreeBSD-Specific

`/usr/local/lib` is added to `link_directories` [src/CMakeLists.txt:99]().

**Compiler flags composition diagram:**

```mermaid
flowchart LR
    BASE["-fPIC"]
    WARN["WARN_FLAGS\n-Wall -Wextra"]
    HARDEN["HARDEN_FLAGS\n-fstack-protector\n-D_FORTIFY_SOURCE=2\n-O1"]
    GCC["-Wl,-z,now\n-Wl,-z,relro"]
    CLANG["-Qunused-arguments"]
    EXTRA["CFLAGS / RPM_OPT_FLAGS"]
    CMAKE_C_FLAGS["CMAKE_C_FLAGS"]
    BASE --> CMAKE_C_FLAGS
    WARN --> CMAKE_C_FLAGS
    HARDEN --> CMAKE_C_FLAGS
    GCC -->|"if GNUCC"| CMAKE_C_FLAGS
    CLANG -->|"if Clang"| CMAKE_C_FLAGS
    EXTRA --> CMAKE_C_FLAGS
```

Sources: [src/CMakeLists.txt:68-115]()

---

## Dependency Discovery

### MbedTLS

[src/CMakeLists.txt:121-122]() calls `find_package(MbedTLS 3 REQUIRED)`. This is handled by `cmake/FindMbedTLS.cmake`. On success, the import target `MbedTLS::mbedcrypto` is added to the link libraries. Version 3 is the minimum required; the build fails if not found.

### FUSE

[cmake/FindFUSE.cmake]() uses `pkg_check_modules(FUSE REQUIRED fuse3)` — it delegates entirely to `pkg-config`. The following variables are populated:

- `FUSE_INCLUDE_DIRS`
- `FUSE_LIBRARIES`
- `FUSE_LIBRARY_DIRS`
- `FUSE_FOUND`

[src/CMakeLists.txt:149-157]() then uses these to set up include directories and link libraries.

### Ruby

[cmake/FindRuby.cmake]() searches for the `ruby` executable (covering versions 1.8–2.7 via names like `ruby2.7`, `ruby27`, etc.), then interrogates `RbConfig::CONFIG` to find:

- `Ruby_ARCH_DIR` / `Ruby_HDR_DIR` — header locations
- `Ruby_POSSIBLE_LIB_DIR` — library search path
- `Ruby_LIBRARY` — the actual `.so`/`.dylib`

The `_RUBY_VALIDATE_INTERPRETER` function [cmake/FindRuby.cmake:188-225]() validates that the discovered executable runs and reports the expected version.

`FIND_PACKAGE_HANDLE_STANDARD_ARGS` from [cmake/FindPackageHandleStandardArgs.cmake]() is invoked at the end of `FindRuby.cmake` [cmake/FindRuby.cmake:477-479]() to set `RUBY_FOUND` and emit a standard status message via [cmake/FindPackageMessage.cmake]().

**Dependency discovery flow:**

```mermaid
flowchart TD
    SRC["src/CMakeLists.txt"]

    SRC -->|"find_package(MbedTLS 3 REQUIRED)"| FM["cmake/FindMbedTLS.cmake"]
    FM -->|"sets MbedTLS::mbedcrypto"| LIB["libdislocker"]

    SRC -->|"find_package(FUSE)"| FF["cmake/FindFUSE.cmake"]
    FF -->|"pkg_check_modules(fuse3)"| PC["pkg-config"]
    PC -->|"FUSE_LIBRARIES\nFUSE_INCLUDE_DIRS"| LIB

    SRC -->|"find_package(Ruby)"| FR["cmake/FindRuby.cmake"]
    FR -->|"find_program ruby"| RUBY["ruby executable"]
    RUBY -->|"RbConfig::CONFIG queries"| FR
    FR -->|"FIND_PACKAGE_HANDLE_STANDARD_ARGS"| FPHSA["cmake/FindPackageHandleStandardArgs.cmake"]
    FPHSA -->|"RUBY_FOUND"| SRC
```

Sources: [cmake/FindFUSE.cmake](), [cmake/FindRuby.cmake:1-491](), [cmake/FindPackageHandleStandardArgs.cmake](), [src/CMakeLists.txt:118-161]()

---

## Source Files and Targets

### Library Sources

The `SOURCES` variable [src/CMakeLists.txt:53-66]() lists all C files compiled into `libdislocker`:

| Module group | Files |
|---|---|
| Core | `dislocker.c`, `common.c`, `config.c` |
| Extended stdlib | `xstd/xstdio.c`, `xstd/xstdlib.c` |
| Metadata | `metadata/datums.c`, `metadata/metadata.c`, `metadata/vmk.c`, `metadata/fvek.c`, `metadata/extended_info.c`, `metadata/guid.c`, `metadata/print_metadata.c` |
| Access methods | `accesses/stretch_key.c`, `accesses/accesses.c`, `accesses/rp/recovery_password.c`, `accesses/user_pass/user_pass.c`, `accesses/bek/bekfile.c` |
| Encryption | `encryption/encommon.c`, `encryption/decrypt.c`, `encryption/encrypt.c`, `encryption/diffuser.c`, `encryption/crc32.c`, `encryption/aes-xts.c` |
| NTFS utilities | `ntfs/clock.c`, `ntfs/encoding.c` |
| I/O | `inouts/inouts.c`, `inouts/prepare.c`, `inouts/sectors.c` |
| Ruby (conditional) | `ruby.c` (added when `RUBY_FOUND`) |

### Build Targets

**Targets diagram (mapping target names to source files and output artifacts):**

```mermaid
flowchart LR
    SOURCES["SOURCES list\n(25 C files)"]
    RUBY_C["ruby.c\n(conditional)"]

    SOURCES --> LIB["add_library: dislocker SHARED\n→ libdislocker.so / .dylib"]
    RUBY_C -->|"if RUBY_FOUND"| LIB
    LIB -->|"APPLE only"| BUNDLE["add_library: dislocker_bundle MODULE\n→ dislocker.bundle"]

    LIB --> FUSE["add_executable: dislocker-fuse\n(if FUSE_FOUND)\nFUSE_USE_VERSION=314"]
    LIB --> FILE["add_executable: dislocker-file"]
    LIB --> META["add_executable: dislocker-metadata"]
    LIB --> BEK["add_executable: dislocker-bek"]
    RUBYSCRIPT["dislocker-find.rb.in\n→ dislocker-find.rb\n→ dislocker-find"] -->|"configure_file + custom_target\n(if RUBY_FOUND)"| FIND["add_custom_target: dislocker-find"]
```

Sources: [src/CMakeLists.txt:203-277]()

### Man Pages

Each binary target has a `POST_BUILD` custom command that gzip-compresses the relevant man page from `man/<osname>/` into `${CMAKE_BINARY_DIR}/man/` [src/CMakeLists.txt:224-232](). The compressed pages are then installed to `${mandir}/man1`.

After installing `dislocker-fuse`, a symlink `dislocker` → `dislocker-fuse` is created in both `${bindir}` and `${mandir}/man1` [src/CMakeLists.txt:231-232]().

---

## RPATH Configuration

[src/CMakeLists.txt:191-200]() configures RPATH so that installed binaries can locate `libdislocker` without requiring `LD_LIBRARY_PATH`:

| Setting | Value |
|---|---|
| `CMAKE_SKIP_BUILD_RPATH` | `FALSE` — RPATH is embedded during build |
| `CMAKE_BUILD_WITH_INSTALL_RPATH` | `FALSE` — build RPATH ≠ install RPATH |
| `CMAKE_INSTALL_RPATH_USE_LINK_PATH` | `TRUE` — linker paths added to install RPATH |
| `CMAKE_INSTALL_RPATH` | Set to `${libdir}` if it is not a system-implicit directory |

CMake policy `CMP0042` is set to `NEW` to handle macOS `@rpath` correctly [src/CMakeLists.txt:191-193]().

Sources: [src/CMakeLists.txt:190-200]()

---

## Installation Targets

| Target type | CMake call | Default destination |
|---|---|---|
| Shared library | `install(TARGETS dislocker LIBRARY ...)` | `${libdir}` (e.g. `/usr/local/lib`) |
| macOS bundle | `install(TARGETS dislocker_bundle ...)` | `${libdir}` |
| Binaries | `install(TARGETS <bin> RUNTIME ...)` | `${bindir}` (e.g. `/usr/local/bin`) |
| Man pages | `install(FILES <bin>.1.gz ...)` | `${mandir}/man1` |
| Ruby script | `install(PROGRAMS dislocker-find ...)` | `${bindir}` |

The `libdir` is determined with a fallback chain [src/CMakeLists.txt:171-185]():
1. Use `LIB_INSTALL_DIR` if set (for RPM/BitBake).
2. Use `libdir` if set.
3. Use `${prefix}/lib64` if that directory exists.
4. Fall back to `${prefix}/lib`.

An `uninstall` target is generated from [cmake/cmake_uninstall.cmake.in](), which reads `install_manifest.txt` and removes each listed file.

Sources: [src/CMakeLists.txt:162-232](), [cmake/cmake_uninstall.cmake.in]()

---

## CI Pipeline

The Travis CI configuration [.travis.yml]() defines a build matrix across compilers and OS images:

| OS | Image | Compilers |
|---|---|---|
| Linux | Ubuntu Focal | clang, gcc |
| Linux | Ubuntu Bionic | clang, gcc |
| Linux | Ubuntu Xenial | clang, gcc |
| macOS | Xcode 11.6 | clang, gcc |

### `before_install` steps

| Platform | Commands |
|---|---|
| Linux | `apt-get install libfuse-dev ruby-dev libmbedtls-dev` |
| macOS | `brew install macfuse`, then `./src/mbed_install.sh` |

`src/mbed_install.sh` [src/mbed_install.sh]() handles the case where Homebrew has an old MbedTLS 2.0.0 — it clones the ARM MbedTLS repository, checks out `mbedtls-2.0.0`, cherry-picks a required patch, builds, and installs from source.

### `install` steps

| Platform | CMake invocation |
|---|---|
| Linux | `cmake .` |
| macOS | `cmake . -DCMAKE_C_COMPILER=/usr/bin/clang` |

Followed by `make VERBOSE=1` and `sudo make install` on both.

### `script` step

Runs the `travis-test` custom target [src/CMakeLists.txt:282-289](), which invokes each binary with `-h` and checks that the `dislocker` man page is accessible:

```
dislocker-fuse -h
dislocker-file -h
dislocker-metadata -h
dislocker-bek -h
dislocker-find -h
man -w dislocker
```

Sources: [.travis.yml](), [src/CMakeLists.txt:282-289](), [src/mbed_install.sh]()

---

## Platform-Specific Packaging

### Homebrew Formula

[src/dislocker.rb]() is a Homebrew formula that packages version 0.7.2:

```
depends_on 'mbedtls'
depends_on 'cmake'
# osxfuse installed separately as a cask
```

The `install` block runs the standard `cmake` / `make` / `make install` sequence using `std_cmake_args`. The OSXFUSE dependency is intentionally excluded from the formula (must be installed via `brew install --cask macfuse`).

### BitBake Recipe

[src/dislocker.bb]() is a Yocto/OpenEmbedded recipe for use in embedded Linux builds. Key fields:

| Field | Value |
|---|---|
| `DEPENDS` | `mbedtls fuse` |
| `inherit` | `cmake` |
| `EXTRA_OECMAKE` | `-DLIB_INSTALL_DIR=${baselib}` |
| Source | `https://github.com/Aorimn/dislocker/archive/v${PV}.tar.gz` |

The `LIB_INSTALL_DIR` override ensures the library lands in the correct multilib path for the target architecture.

Sources: [src/dislocker.rb](), [src/dislocker.bb]()