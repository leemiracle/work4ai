<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · page 2 Installation · fetched 2026-11-16 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [cmake/FindFUSE.cmake](cmake/FindFUSE.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/dislocker.bb](src/dislocker.bb)
- [src/dislocker.rb](src/dislocker.rb)
- [src/mbed_install.sh](src/mbed_install.sh)

</details>



This page covers building and installing Dislocker from source on Linux, macOS, and FreeBSD. It documents required packages, the standard CMake build sequence, optional build flags, and how to build individual binaries. For an explanation of what each binary does, see [User Tools](#5). For a detailed breakdown of the CMake build system internals (option variables, dependency finders, compiler flags), see [Build System](#6).

---

## Requirements

Dislocker requires the following tools and libraries before building:

| Dependency | Purpose | Minimum Version |
|---|---|---|
| `gcc` or `clang` | C compiler | — |
| `cmake` | Build system | 3.5 |
| `make` (or `gmake` on FreeBSD) | Build execution | — |
| `pkg-config` | Library discovery | — |
| FUSE 3 headers | FUSE filesystem support | 3.14 |
| mbedTLS 3 headers | AES/SHA cryptography | 3.x |
| Ruby headers | Optional — enables `dislocker-find` | — |

The FUSE dependency is located via `pkg-config` using `fuse3` as the module name ([cmake/FindFUSE.cmake:13]()). mbedTLS is located via a custom finder ([src/CMakeLists.txt:121]()).

### Package installation by platform

**Debian / Ubuntu:**
```sh
sudo apt-get install gcc cmake make libfuse3-dev libmbedtls-dev ruby-dev pkgconf
```

**Fedora:**
```sh
sudo dnf install gcc cmake make fuse-devel mbedtls3.6-devel ruby-devel rubypick
```
Alternatively, use the packaged RPM: `dnf install dislocker fuse-dislocker`

**RHEL / CentOS / Scientific Linux:**
```sh
sudo yum install gcc cmake make fuse-devel mbedtls-devel ruby-devel /usr/bin/ruby
```
Alternatively, use the EPEL RPM: `yum install dislocker fuse-dislocker`

**FreeBSD:**
```sh
pkg install cmake gmake fusefs-libs mbedtls3
```

**macOS (Homebrew):**
```sh
brew install cmake pkgconf mbedtls
brew install Caskroom/cask/macfuse
```

Sources: [INSTALL.md:1-51](), [.travis.yml:19-24]()

---

## Standard Build Sequence

Run all commands from the **repository root**, not from `src/`. Running `cmake` inside `src/` directly is explicitly rejected ([src/CMakeLists.txt:20-23]()).

```sh
cmake .
make
sudo make install
```

- `cmake .` — configures the build, detects dependencies, generates Makefiles.
- `make` — compiles `libdislocker` (shared library) and all enabled binaries.
- `sudo make install` — installs the library, binaries, and man pages to system paths.

To generate binaries without installing:
```sh
cmake .
make
```

To uninstall:
```sh
sudo make uninstall
```

The uninstall target is generated from [cmake/cmake_uninstall.cmake.in]() and registered in [CMakeLists.txt:52-58]().

Sources: [INSTALL.md:53-93](), [CMakeLists.txt:20-58]()

---

## macOS-Specific Notes

On macOS, CMake is configured to search for installed libraries before frameworks to avoid picking up system-level stubs ([src/CMakeLists.txt:26-29]()):

```cmake
set(CMAKE_FIND_FRAMEWORK Last)
```

Additionally, macOS links `libiconv` explicitly ([src/CMakeLists.txt:94]()):

```cmake
set (LIB ${LIB} iconv)
```

The `src/mbed_install.sh` script handles a special case where Homebrew has an older version of mbedTLS (2.0.0) that needs to be replaced by a patched build from source ([src/mbed_install.sh:1-18]()).

The Homebrew formula at [src/dislocker.rb]() automates the full install:
```sh
brew install src/dislocker.rb
```
This runs `cmake`, `make`, and `make install` via the formula's `install` block ([src/dislocker.rb:18-22]()).

Sources: [src/CMakeLists.txt:26-29](), [src/CMakeLists.txt:89-101](), [src/mbed_install.sh:1-18](), [src/dislocker.rb:7-23](), [INSTALL.md:58-63]()

---

## FreeBSD-Specific Notes

On FreeBSD, `/usr/local/lib` is added to the linker search path explicitly ([src/CMakeLists.txt:99]()):

```cmake
link_directories ( ${LINK_DIRECTORIES} /usr/local/lib )
```

The build sequence is identical to Linux except that `gmake` replaces `make`:

```sh
cmake .
gmake
sudo gmake install
```

Sources: [src/CMakeLists.txt:98-100](), [INSTALL.md:67-69]()

---

## Build Flow

The following diagram shows how the build process maps to the source files and outputs.

**Diagram: cmake/make build flow**

```mermaid
flowchart TD
    CMakeRoot["CMakeLists.txt\n(root)"] --> CMakeSrc["src/CMakeLists.txt"]
    CMakeRoot --> UninstallTarget["cmake_uninstall.cmake"]

    CMakeSrc --> FindMbedTLS["cmake/FindMbedTLS\n(MbedTLS REQUIRED)"]
    CMakeSrc --> FindFUSE["cmake/FindFUSE.cmake\n(fuse3 via pkg-config)"]
    CMakeSrc --> FindRuby["FindRuby\n(optional)"]

    FindMbedTLS --> libdislocker["libdislocker.so\n(SHARED library)"]
    FindFUSE --> libdislocker
    FindRuby -->|"if found"| libdislocker

    libdislocker --> BinFuse["dislocker-fuse\n(requires FUSE)"]
    libdislocker --> BinFile["dislocker-file"]
    libdislocker --> BinMeta["dislocker-metadata"]
    libdislocker --> BinBek["dislocker-bek"]
    FindRuby -->|"if found"| BinFind["dislocker-find\n(.rb script)"]

    BinFuse --> Install["make install\n(bindir, libdir, mandir)"]
    BinFile --> Install
    BinMeta --> Install
    BinBek --> Install
    BinFind --> Install
    libdislocker --> Install
```

Sources: [CMakeLists.txt:20-58](), [src/CMakeLists.txt:118-277]()

---

## Optional Build Flags

CMake variables can be passed at configure time with `-D<VAR>=<VALUE>`.

| CMake Variable | Default | Description |
|---|---|---|
| `WARN_FLAGS` | `"-Wall -Wextra"` | Compiler warning flags |
| `HARDEN_FLAGS` | `"-fstack-protector -fstrict-aliasing -D_FORTIFY_SOURCE=2 -O1"` | Security hardening flags |
| `WITH_FUSE` | `ON` | Enable FUSE support; set to `OFF` to build without it |
| `WITH_RUBY` | `AUTO` | Enable Ruby bindings: `ON`, `OFF`, or `AUTO` |
| `CFLAGS` | — | Additional C compiler flags |
| `LDFLAGS` | — | Additional linker flags |
| `LIB_INSTALL_DIR` | `lib` or `lib64` | Override the library install directory |

The `WARN_FLAGS` default intentionally omits `-Werror` in the recommended invocation. If `-Werror` causes build failures on older compilers (e.g., GCC < 4.3 or Ubuntu 10.04), override it:

```sh
cmake -D WARN_FLAGS:STRING="-Wall -Wextra" .
```

To build without FUSE (e.g., library-only use):
```sh
cmake -DWITH_FUSE=OFF .
```

To explicitly disable Ruby bindings:
```sh
cmake -DWITH_RUBY=OFF .
```

Sources: [src/CMakeLists.txt:68-115](), [src/CMakeLists.txt:125-160](), [INSTALL.md:83-93]()

---

## Building Individual Binaries

Any single binary target can be built in isolation. After running `cmake .`, pass the target name to `make`:

```sh
cmake .
make dislocker-fuse
```

Available named targets:

| Target name | Output | Notes |
|---|---|---|
| `dislocker-fuse` | `dislocker-fuse` binary | Requires `FUSE_FOUND` |
| `dislocker-file` | `dislocker-file` binary | Always available |
| `dislocker-metadata` | `dislocker-metadata` binary | Always available |
| `dislocker-bek` | `dislocker-bek` binary | Always available |
| `dislocker-find` | `dislocker-find` Ruby script | Requires `RUBY_FOUND` |

The targets are defined in [src/CMakeLists.txt:218-277](). Each binary is linked against `libdislocker` (`target_link_libraries` on lines 221, 237, 249, 255).

Sources: [src/CMakeLists.txt:218-277](), [INSTALL.md:118-141](), [README.md:98-103]()

---

## Binary and Install Path Layout

The following diagram maps CMake variables to the filesystem paths where outputs land after `make install`.

**Diagram: Install path resolution**

```mermaid
flowchart LR
    PREFIX["CMAKE_INSTALL_PREFIX\n(e.g. /usr/local)"] --> libdir["libdir\n= PREFIX/lib or lib64"]
    PREFIX --> bindir["bindir\n= PREFIX/bin"]
    PREFIX --> sharedir["sharedir\n= PREFIX/share"]
    sharedir --> mandir["mandir\n= sharedir/man"]

    libdir --> LibTarget["libdislocker.so\n(LIBRARY DESTINATION)"]
    bindir --> BinTargets["dislocker-fuse\ndislocker-file\ndislocker-metadata\ndislocker-bek\ndislocker-find"]
    mandir --> ManPages["dislocker-fuse.1.gz\ndislocker-file.1.gz\ndislocker-find.1.gz"]

    LIB_INSTALL_DIR["LIB_INSTALL_DIR\n(override)"] -->|"if set"| libdir
```

Sources: [src/CMakeLists.txt:163-200](), [src/CMakeLists.txt:206-232]()

---

