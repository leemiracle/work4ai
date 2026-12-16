<!-- source: DeepWiki mcp.deepwiki.com · repo tihmstar/img4tool · page 5 Building and Configuration · fetched 2026-11-16 -->

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [img4tool/Makefile.am](img4tool/Makefile.am)

</details>



This page covers the prerequisites, platform differences, dependency matrix, and high-level build steps required to compile `img4tool` from source. It serves as the entry point for the three sub-pages that cover specific subsystems:

- For the full Autotools setup (`configure.ac`, `Makefile.am`, pkg-config), see [Autotools Build System](#5.1).
- For the GitHub Actions CI/CD workflow, see [CI/CD Pipeline](#5.2).
- For the Xcode project (macOS-native development), see [Xcode Project](#5.3).

---

## Build Outputs

The build system produces two artifacts from a single source tree:

| Artifact | Type | Primary Sources |
|---|---|---|
| `libimg4tool` | Shared library | `ASN1DERElement.cpp`, `lzssdec.c`, `img4tool.cpp` |
| `img4tool` | Executable | `main.cpp` + links against `libimg4tool` |

The library and binary are defined together in [img4tool/Makefile.am:5-19]().

---

## Required Tools

| Tool | Purpose |
|---|---|
| `autoconf` | Generates `configure` from `configure.ac` |
| `automake` | Generates `Makefile.in` from `Makefile.am` |
| `aclocal` | Collects M4 macro definitions from the `m4/` directory |
| `libtool` | Manages shared library creation (`AM_PROG_LIBTOOL`) |
| `pkg-config` | Resolves external library flags at configure time |
| C++11 compiler | Required; `configure.ac` appends `-std=c++11` to `CXXFLAGS` |
| C11 compiler | Required; `configure.ac` appends `-std=c11` to `CFLAGS` |

---

## Dependency Matrix

Dependencies are resolved at configure time using `pkg-config`. One dependency is mandatory; the rest are optional but affect which features are compiled in.

| Library | pkg-config name | Version | Status | Feature Gated By |
|---|---|---|---|---|
| `libgeneral` | `libgeneral` | `>= 75` | **Required** | Always linked |
| `openssl` | `openssl` | `>= 0.9.8` | Optional | `HAVE_OPENSSL`, `HAVE_CRYPTO` |
| `libplist` | `libplist-2.0` | `>= 2.3.0` | Optional | `HAVE_PLIST` |
| `libfwkeyfetch` | `libfwkeyfetch` | `>= 1` | Optional | `HAVE_LIBFWKEYFETCH` |
| `libcompression` or `liblzfse` | — | any | Optional | bvx2/LZFSE decompression |
| `CommonCrypto` | (platform SDK) | macOS only | Auto-detected | `HAVE_COMMCRYPTO`, `HAVE_CRYPTO` |

These version strings are defined as M4 variables in [configure.ac:42-45]().

---

## Platform Differences

The `configure.ac` host-OS check at [configure.ac:25-35]() governs two important platform-specific behaviors:

**Diagram: Platform-Specific Configure Branches**

```mermaid
flowchart TD
    hostcheck["host_os check\n(AC_CANONICAL_HOST)"]
    hostcheck --> darwin["darwin*"]
    hostcheck --> mingw["*mingw32* / *cygwin* / *msys*"]
    hostcheck --> linux["everything else\n(Linux, etc.)"]

    darwin --> commcrypto["Define HAVE_COMMCRYPTO=1\ncrypto_backend = CommCrypto\nCXXFLAGS += -stdlib=libc++"]
    mingw --> win32["win32=true\nLDFLAGS += -no-undefined -lws2_32"]
    linux --> openssl_check["OpenSSL checked via pkg-config\ncrypto_backend = openssl (if found)"]

    commcrypto --> have_crypto_darwin["HAVE_CRYPTO=1\n(no OpenSSL needed)"]
    openssl_check --> have_crypto_linux["HAVE_CRYPTO=1\n(only if openssl present)"]
```

Sources: [configure.ac:22-35](), [configure.ac:116-137]()

- On **macOS**, `CommonCrypto` is always available as part of the platform SDK and is used automatically. OpenSSL is not required for crypto functionality.
- On **Linux**, OpenSSL must be present for AES decryption, SHA hashing, and signature verification. Without it, `crypto_backend` remains `"none"` and `HAVE_CRYPTO` is not defined.
- On **Windows** (`mingw32`/`cygwin`), `-no-undefined` and `-lws2_32` are added to `LDFLAGS` after library checks complete [configure.ac:160-163]().

---

## Bootstrap and Build Steps

**Diagram: Build Invocation Sequence**

```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant autogen as "autogen.sh"
    participant aclocal as "aclocal"
    participant autoconf as "autoconf"
    participant autoheader as "autoheader"
    participant automake as "automake"
    participant configure as "configure"
    participant make as "make"

    dev->>autogen: "./autogen.sh [--without-X ...]"
    autogen->>aclocal: "aclocal -I m4"
    autogen->>autoconf: "autoconf"
    autogen->>autoheader: "autoheader  (generates config.h.in)"
    autogen->>automake: "automake --add-missing"
    autogen->>configure: "autoreconf -i && ./configure [args]"
    configure-->>dev: "prints configuration summary"
    dev->>make: "make"
    make-->>dev: "libimg4tool.la + img4tool binary"
    dev->>make: "make install"
```

Sources: [autogen.sh:1-13]()

The script `autogen.sh` clears `autom4te.cache` before running to ensure version metadata (derived from `git rev-list`) is recalculated correctly on repeated invocations [autogen.sh:4-5]().

---

## Configuration Flags

All flags are passed to `./configure` (or forwarded through `autogen.sh`).

### Feature Disable Flags

| Flag | Default | Effect |
|---|---|---|
| `--without-libfwkeyfetch` | enabled if available | Disables automatic KBAG key/IV lookup via `libfwkeyfetch` |
| `--without-plist` | enabled | Disables BuildManifest and SHSH plist support via `libplist`. Causes a **hard error** if `libplist` is unavailable and this flag is omitted [configure.ac:101-113]() |
| `--without-openssl` | enabled | Disables OpenSSL crypto; causes a **hard error** if OpenSSL is missing and this flag is omitted [configure.ac:116-130]() |
| `--without-compression` | enabled | Disables bvx2/LZFSE decompression (skips `libcompression`/`liblzfse` check) |

### Debug Flag

| Flag | Default | Effect |
|---|---|---|
| `--enable-debug` | disabled | Appends `-g -O0 -DDEBUG=1` to both `CFLAGS` and `CXXFLAGS` [configure.ac:139-143]() |

---

## `config.h` Preprocessor Defines

`configure` generates `config.h` (from `AC_CONFIG_HEADERS`) containing the following defines that gate optional features throughout the source:

| Define | Set When |
|---|---|
| `HAVE_COMMCRYPTO` | Building on macOS |
| `HAVE_OPENSSL` | OpenSSL found and not disabled |
| `HAVE_CRYPTO` | Either `HAVE_COMMCRYPTO` or `HAVE_OPENSSL` is true |
| `HAVE_PLIST` | `libplist` found and not disabled |
| `HAVE_LIBFWKEYFETCH` | `libfwkeyfetch` found and not disabled |
| `VERSION_COMMIT_COUNT` | Always; set from `git rev-list --count HEAD` |
| `VERSION_COMMIT_SHA` | Always; set from `git rev-parse HEAD` |

Sources: [configure.ac:13-16](), [configure.ac:27](), [configure.ac:86](), [configure.ac:103](), [configure.ac:118](), [configure.ac:132-137]()

---

## Compiler Flag Composition

**Diagram: Flag Flow into Build Targets**

```mermaid
flowchart LR
    subgraph inputs["configure.ac outputs"]
        libgeneral_CFLAGS["libgeneral_CFLAGS / _LIBS"]
        libplist_CFLAGS["libplist_CFLAGS / _LIBS"]
        openssl_CFLAGS["openssl_CFLAGS / _LIBS"]
        libfwkeyfetch_CFLAGS["libfwkeyfetch_CFLAGS / _LIBS"]
    end

    subgraph makefile["img4tool/Makefile.am"]
        AM_CFLAGS["AM_CFLAGS\n= -I$(top_srcdir)/include\n+ libplist + openssl + libgeneral"]
        AM_LDFLAGS["AM_LDFLAGS\n= libplist + openssl + libgeneral"]

        libimg4tool_la["libimg4tool_la\n(uses AM_CFLAGS, AM_LDFLAGS)"]
        img4tool_bin["img4tool\n(uses AM_CFLAGS + libfwkeyfetch_CFLAGS\nand AM_LDFLAGS + libfwkeyfetch_LIBS)"]
    end

    libgeneral_CFLAGS --> AM_CFLAGS
    libplist_CFLAGS --> AM_CFLAGS
    openssl_CFLAGS --> AM_CFLAGS
    libgeneral_CFLAGS --> AM_LDFLAGS
    libplist_CFLAGS --> AM_LDFLAGS
    openssl_CFLAGS --> AM_LDFLAGS
    libfwkeyfetch_CFLAGS --> img4tool_bin

    AM_CFLAGS --> libimg4tool_la
    AM_LDFLAGS --> libimg4tool_la
    AM_CFLAGS --> img4tool_bin
    AM_LDFLAGS --> img4tool_bin
    libimg4tool_la --> img4tool_bin
```

Sources: [img4tool/Makefile.am:1-19]()

Note that `libfwkeyfetch` is linked only into the `img4tool` executable, not into `libimg4tool`. This means the shared library itself does not require `libfwkeyfetch` at runtime; only the CLI tool does.

---

## Installed Files

After `make install`, the build system places the following files on the system:

| File | Location | Purpose |
|---|---|---|
| `libimg4tool.so` / `.dylib` | `$(libdir)` | Shared library |
| `img4tool` | `$(bindir)` | CLI executable |
| `img4tool.hpp` | `$(includedir)/img4tool/` | Public library header |
| `ASN1DERElement.hpp` | `$(includedir)/img4tool/` | Public ASN.1 parser header |
| `libimg4tool.pc` | `$(libdir)/pkgconfig/` | pkg-config descriptor |

The pkg-config file and include subdirectory are configured in [Makefile.am:1-6]() and [configure.ac:174-178]().

---

## Configuration Summary Output

After a successful `./configure` run, a summary is printed. For example:

```
Configuration for img4tool-<count>:
-------------------------------------------

  install prefix ..........: /usr/local
  with libfwkeyfetch ......: yes
  with plist ..............: yes
  with bvx2 ...............: yes
  crypto backend ..........: openssl

  compiler ................: gcc

  Now type 'make' to build img4tool-<count>,
  and then 'make install' for installation.
```

If `crypto_backend` is not `openssl` (e.g., on Linux without OpenSSL installed), a warning is printed that some features will be missing [configure.ac:198-200]().

---

