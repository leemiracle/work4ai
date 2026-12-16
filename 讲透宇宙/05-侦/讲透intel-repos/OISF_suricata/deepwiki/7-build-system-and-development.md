<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 7 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/authors.yml](.github/workflows/authors.yml)
- [.github/workflows/builds.yml](.github/workflows/builds.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codeqlpy.yml](.github/workflows/codeqlpy.yml)
- [.github/workflows/commits.yml](.github/workflows/commits.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/formatting.yml](.github/workflows/formatting.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/prepare-deps.yml](.github/workflows/prepare-deps.yml)
- [.github/workflows/rust-checks.yml](.github/workflows/rust-checks.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/scan-build.yml](.github/workflows/scan-build.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
- [requirements.txt](requirements.txt)
- [rust/Cargo.lock.in](rust/Cargo.lock.in)
- [rust/Cargo.toml.in](rust/Cargo.toml.in)
- [rust/Makefile.am](rust/Makefile.am)
- [rust/src/applayer.rs](rust/src/applayer.rs)
- [rust/sys/src/sys.rs](rust/sys/src/sys.rs)
- [scripts/bundle.sh](scripts/bundle.sh)
- [src/app-layer-parser.c](src/app-layer-parser.c)
- [src/app-layer-parser.h](src/app-layer-parser.h)
- [src/app-layer-register.c](src/app-layer-register.c)
- [src/app-layer-register.h](src/app-layer-register.h)
- [src/bindgen.h](src/bindgen.h)
- [src/output-tx.c](src/output-tx.c)

</details>



## Purpose and Scope

This document covers the build system architecture, C-Rust integration mechanics, and development workflows for Suricata. It explains how the hybrid C-Rust codebase is configured, compiled, and tested across multiple platforms through Autoconf, Makefiles, Cargo, and GitHub Actions CI/CD.

For information about runtime configuration, see [Configuration System](#2.2). For application layer parser registration specifically, see [Parser Framework and Registration](#5.1).

---

## Build Configuration System

Suricata uses **GNU Autoconf** for build configuration, with [configure.ac]() as the main configuration script. This generates platform-specific build settings and detects available libraries.

### Configuration Phase

```mermaid
flowchart TB
    ACLOCAL["autogen.sh<br/>Runs aclocal + autoconf"]
    CONFIGURE["configure.ac<br/>AC_INIT, AC_CHECK_*"]
    
    ACLOCAL --> CONFIGURE
    CONFIGURE --> CHECKS["Dependency Checks"]
    
    CHECKS --> COMPILER["Compiler Detection<br/>GCC vs Clang"]
    CHECKS --> LIBS["Library Detection<br/>pcre2, yaml, jansson"]
    CHECKS --> FEATURES["Feature Detection<br/>eBPF, DPDK, Hyperscan"]
    CHECKS --> PLATFORM["Platform Detection<br/>Linux, BSD, Darwin"]
    
    COMPILER --> CFLAGS["Generate CFLAGS"]
    LIBS --> LDFLAGS["Generate LDFLAGS"]
    FEATURES --> DEFINES["Generate AC_DEFINE"]
    PLATFORM --> OSFLAGS["OS-Specific Flags"]
    
    CFLAGS --> AUTOCONF["src/autoconf.h"]
    LDFLAGS --> AUTOCONF
    DEFINES --> AUTOCONF
    OSFLAGS --> AUTOCONF
    
    AUTOCONF --> MAKEFILES["Generate Makefiles"]
    MAKEFILES --> RUSTCFG["Configure Rust Build"]
```

**Sources:** [configure.ac:1-2889]()

### Key Configuration Checks

The configuration script performs several critical checks:

| Check Type | Function | Purpose |
|------------|----------|---------|
| Compiler | [configure.ac:15-29]() | Detects GCC or Clang, sets compiler-specific flags |
| C11 Support | [configure.ac:308-322]() | Verifies C11 with thread-local storage (`_Thread_local`) |
| Thread-Local | [configure.ac:336-346]() | Falls back to GNU `__thread` if C11 TLS unavailable |
| Linker Groups | [configure.ac:325-333]() | Tests for `--start-group` support (circular dependencies) |
| Libraries | [configure.ac:596-745]() | zlib, pcre2, yaml, pthread, hwloc |
| Optional Features | [configure.ac:674-712]() | Hyperscan, eBPF, DPDK, netfilter |

**Sources:** [configure.ac:308-346](), [configure.ac:596-745]()

### Platform-Specific Configuration

```mermaid
flowchart LR
    PLATFORM["Platform Detection<br/>configure.ac:246-304"]
    
    PLATFORM --> FREEBSD["FreeBSD<br/>-DOS_FREEBSD<br/>-I/usr/local/include"]
    PLATFORM --> OPENBSD["OpenBSD<br/>-D__OpenBSD__<br/>-lc++ -lc++abi"]
    PLATFORM --> DARWIN["Darwin/macOS<br/>-DOS_DARWIN<br/>-framework Security"]
    PLATFORM --> LINUX["Linux<br/>-fPIC -DOS_LINUX<br/>-ldl -lrt -lm"]
    PLATFORM --> WINDOWS["Windows/MinGW<br/>-DOS_WIN32<br/>-lws2_32 -liphlpapi"]
    
    LINUX --> SYSTEMD["Enable systemd<br/>AC_DEFINE SYSTEMD_NOTIFY"]
```

**Sources:** [configure.ac:246-305]()

### Generated Build Artifacts

Configuration produces:

- `src/autoconf.h` - C preprocessor defines for conditional compilation
- `config.status` - Regenerates configuration
- `Makefile` (top-level) and `src/Makefile` - C build rules
- `rust/Cargo.toml` - Rust dependencies (from `rust/Cargo.toml.in`)
- `rust/.cargo/config.toml` - Cargo configuration

**Sources:** [configure.ac:1-6]()

---

## C Build System

The C portion of Suricata is built using traditional Makefiles generated by Automake. The build produces `libsuricata_c.a` (static library) and the `suricata` binary.

### C Build Flow

```mermaid
flowchart TB
    MAKEAM["src/Makefile.am<br/>C Source Definitions"]
    CSRC["~600 C Source Files<br/>src/*.c"]
    CHEADER["~400 C Headers<br/>src/*.h"]
    
    MAKEAM --> COMPILE["Compilation<br/>$(CC) $(CFLAGS)"]
    CSRC --> COMPILE
    CHEADER --> COMPILE
    
    COMPILE --> OBJFILES["Object Files<br/>*.o"]
    OBJFILES --> AR["Archive<br/>ar rcs"]
    AR --> LIBCSTATIC["libsuricata_c.a<br/>Static Library"]
    
    LIBCSTATIC --> LINK["Final Linking"]
    RUSTLIB["libsuricata_rust.a"] --> LINK
    
    LINK --> BINARY["suricata<br/>Main Binary"]
    
    MAKEAM --> SHAREDLIB["Optional Shared Lib"]
    SHAREDLIB --> LIBCSO["libsuricata.so"]
```

**Sources:** [src/Makefile.am:1-500]() (implied structure)

### Compiler Flags

Suricata uses strict compilation flags to catch errors early:

```c
// From configure.ac and .github/workflows/builds.yml
DEFAULT_CFLAGS = "-Wall -Wextra -Werror -Wno-unused-parameter -Wno-unused-function"

// Additional flags based on compiler:
// GCC: -Wextra
// Clang: -Wextra -Werror-implicit-function-declaration -Wno-error=unused-command-line-argument
```

**Sources:** [.github/workflows/builds.yml:30](), [configure.ac:42-60]()

### Conditional Compilation

The generated `src/autoconf.h` contains platform and feature defines:

```c
// Examples of defines in autoconf.h
#define HAVE_PCRE2 1
#define HAVE_PTHREAD_SPIN_UNLOCK 1
#define TLS_C11 1
#define BUILD_HYPERSCAN 1
#define SYSTEMD_NOTIFY 1
```

**Sources:** [configure.ac:3]()

---

## Rust Build System

Rust code is compiled using Cargo with custom integration into the Autotools build system. The Rust portion produces `libsuricata_rust.a`.

### Rust Build Flow

```mermaid
flowchart TB
    CARGOIN["rust/Cargo.toml.in<br/>Template with @PACKAGE_VERSION@"]
    CONFIGURE["configure"]
    
    CONFIGURE --> CARGOTOML["rust/Cargo.toml<br/>Actual dependency file"]
    CARGOIN --> CARGOTOML
    
    CARGOTOML --> WORKSPACE["Cargo Workspace<br/>Members: ., derive, sys, htp"]
    
    WORKSPACE --> MAIN["Main Crate<br/>rust/src/lib.rs"]
    WORKSPACE --> DERIVE["Derive Macros<br/>rust/derive/"]
    WORKSPACE --> SYS["FFI Bindings<br/>rust/sys/"]
    WORKSPACE --> HTP["libhtp Bindings<br/>rust/htp/"]
    
    MAIN --> FEATURES["Feature Flags<br/>strict, debug, ja3, ja4"]
    
    FEATURES --> CARGOBUILD["cargo build<br/>--release or debug"]
    CARGOBUILD --> RUSTLIB["target/.../libsuricata.a"]
    
    RUSTLIB --> RENAME["Copy/Rename<br/>libsuricata_rust.a"]
```

**Sources:** [rust/Cargo.toml.in:1-96](), [rust/Makefile.am:67-86]()

### Cargo Workspace Structure

The Rust build uses a workspace to organize multiple crates:

| Crate | Purpose | Location |
|-------|---------|----------|
| `suricata` | Main Rust library with protocol parsers | [rust/src/]() |
| `suricata-derive` | Procedural macros for `AppLayerEvent` etc. | [rust/derive/]() |
| `suricata-sys` | C bindings generated by bindgen | [rust/sys/]() |
| `suricata-htp` | Rust wrapper for libhtp | [rust/htp/]() |
| `suricatasc` | Python control client (Rust port) | [rust/suricatasc/]() |
| `suricatactl` | Control utility | [rust/suricatactl/]() |

**Sources:** [rust/Cargo.toml.in:9-23]()

### Rust Feature Flags

```mermaid
flowchart LR
    FEATURES["Cargo Features"]
    
    FEATURES --> STRICT["strict<br/>Extra compiler warnings"]
    FEATURES --> DEBUG["debug<br/>SCLogDebug! enabled"]
    FEATURES --> DEBUGVAL["debug-validate<br/>DEBUG_VALIDATE_BUG_ON"]
    FEATURES --> JA3["ja3<br/>JA3 fingerprinting"]
    FEATURES --> JA4["ja4<br/>JA4 fingerprinting"]
    
    MAKEFILE["rust/Makefile.am"] --> FEATURES
    CONFIGURE["configure --enable-*"] --> MAKEFILE
```

Enabled via `rust/Makefile.am`:
```makefile
if HAVE_JA3
RUST_FEATURES += ja3
endif
if DEBUG
RUST_FEATURES += debug
endif
```

**Sources:** [rust/Cargo.toml.in:32-37](), [rust/Makefile.am:30-44]()

### Rust Dependencies

Key external crates used:

| Crate | Version | Purpose |
|-------|---------|---------|
| `nom7/nom8` | 7.1/8.0 | Parser combinators for protocol parsing |
| `bitflags` | 1.3.2 | Type-safe bit flag structures |
| `der-parser` | 9.0.0 | ASN.1/DER parsing for certificates |
| `tls-parser` | 0.11.0 | TLS record parsing |
| `kerberos-parser` | 0.8.0 | Kerberos protocol support |
| `sawp-modbus` | 0.13.1 | Modbus protocol |
| `lzma-rs` | 0.2.0 | LZMA decompression |
| `aes-gcm` | 0.10.3 | AES-GCM encryption (QUIC) |

**Sources:** [rust/Cargo.toml.in:39-95]()

### Cargo Build Integration

The Rust build is integrated into the C build via [rust/Makefile.am]():

```makefile
all-local: Cargo.toml
    cd $(abs_top_srcdir)/rust && \
        CC="$(CC)" AR="$(AR)" RANLIB="$(RANLIB)" \
        $(CARGO_ENV) \
        $(CARGO) build $(RELEASE) $(NIGHTLY_ARGS) \
            --features "$(RUST_FEATURES)" $(RUST_TARGET)
```

**Sources:** [rust/Makefile.am:67-77]()

---

## C-Rust FFI Integration

Suricata uses bidirectional FFI with two code generation tools:

1. **bindgen**: Generates Rust bindings from C headers (C → Rust)
2. **cbindgen**: Generates C headers from Rust code (Rust → C)

For detailed FFI patterns and trait abstractions, see [C-Rust FFI Integration](#7.2).

### FFI Architecture

```mermaid
flowchart TB
    subgraph "C Side"
        BINDGENH["src/bindgen.h<br/>C API for Rust"]
        CSRC["C Source Files<br/>app-layer-parser.c, etc."]
        LIBCSTATIC["libsuricata_c.a"]
    end
    
    subgraph "Bindgen Generation"
        BINDGENH --> BINDGEN["bindgen tool<br/>C header parser"]
        BINDGEN --> SYSRS["rust/sys/src/sys.rs<br/>Rust FFI types + extern fns"]
    end
    
    subgraph "Rust Side"
        RUSTSRC["Rust Source<br/>Protocol parsers"]
        RUSTLIB["libsuricata_rust.a"]
    end
    
    subgraph "cbindgen Generation"
        RUSTSRC --> CBINDGEN["cbindgen tool<br/>Rust AST parser"]
        CBINDGEN --> RUSTH["gen/rust-bindings.h<br/>C prototypes for Rust"]
    end
    
    SYSRS --> RUSTSRC
    RUSTH --> CSRC
    
    LIBCSTATIC --> LINKER["Linker with<br/>--start-group/--end-group"]
    RUSTLIB --> LINKER
    LINKER --> SURICATA["suricata binary"]
    
    style BINDGEN fill:#f9f9f9
    style CBINDGEN fill:#f9f9f9
```

**Sources:** [rust/Makefile.am:134-174](), [rust/Makefile.am:176-192]()

### Bindgen: C → Rust Bindings

`bindgen` generates Rust FFI declarations from [src/bindgen.h]():

```bash
# From rust/Makefile.am:135-154
$(BINDGEN) \
    -o sys/src/sys.rs.tmp \
    --rust-target 1.68 \
    --no-layout-tests \
    --allowlist-type 'AppProto.*' \
    --allowlist-function 'SC.*' \
    --opaque-type 'SCConfNode' \
    $(abs_top_srcdir)/src/bindgen.h \
    -- -DHAVE_CONFIG_H -I../src $(CPPFLAGS)
```

This generates [rust/sys/src/sys.rs]() with:

```rust
// Auto-generated from src/bindgen.h
pub type AppProto = u16;

#[repr(C)]
pub struct StreamSlice {
    pub input: *const u8,
    pub input_len: u32,
    pub flags: u8,
    pub offset: u64,
}

extern "C" {
    pub fn AppProtoToString(alproto: AppProto) -> *const c_char;
    pub fn SCAppLayerRegisterParser(det: *const AppLayerParser, alproto: AppProto) -> c_int;
}
```

**Sources:** [rust/Makefile.am:134-174](), [rust/sys/src/sys.rs:1-50](), [src/bindgen.h:1-20]()

### cbindgen: Rust → C Headers

`cbindgen` generates C headers from Rust code:

```bash
# From rust/Makefile.am:177-180
CARGO=$(CARGO) $(CBINDGEN) \
    --config cbindgen.toml \
    --quiet --verify \
    --output gen/rust-bindings.h
```

Configuration in [rust/cbindgen.toml]() specifies:
- Which Rust functions to export
- Type mappings (e.g., `bool` → `bool`)
- Documentation style

Generated [rust/gen/rust-bindings.h]() contains:

```c
// Auto-generated from Rust code
extern bool rs_smb_tx_get_status(...);
extern void *rs_quic_state_new(void *_orig_state, AppProto _alproto);
extern AppLayerResult rs_quic_parse_ts(...);
```

**Sources:** [rust/Makefile.am:176-192](), [rust/cbindgen.toml:1-50]() (implied)

### Circular Dependency Resolution

C and Rust libraries have circular dependencies (C calls Rust parsers, Rust calls C utilities). The linker uses special flags:

```makefile
# Linker flags for circular dependencies
LDFLAGS += -Wl,--start-group libsuricata_c.a libsuricata_rust.a -Wl,--end-group
```

**Sources:** [configure.ac:325-333]()

### FFI Type Mapping

| C Type | Rust Type | Notes |
|--------|-----------|-------|
| `uint8_t` | `u8` | Direct mapping |
| `void *` | `*mut c_void` | Opaque pointers for state |
| `const char *` | `*const c_char` | C strings |
| `AppProto` | `u16` | typedef'd in C, type alias in Rust |
| `bool` | `bool` | C99 `_Bool` |
| `Flow *` | `*mut Flow_` | Opaque struct with forward declaration |

**Sources:** [rust/sys/src/sys.rs:4-50](), [src/app-layer-parser.h:33-40]()

---

## CI/CD Pipeline

Suricata uses **GitHub Actions** for continuous integration with extensive testing across multiple distributions and configurations.

### CI/CD Architecture

```mermaid
flowchart TB
    TRIGGER["Trigger<br/>push/PR/schedule"]
    
    TRIGGER --> PREP["prepare-deps<br/>Bundle suricata-update/verify"]
    TRIGGER --> CBIND["prepare-cbindgen<br/>Build static cbindgen"]
    
    PREP --> ALMA10["AlmaLinux 10<br/>Schema, plugins, distcheck"]
    CBIND --> ALMA10
    
    PREP --> ALMA9["AlmaLinux 9<br/>Schema validation"]
    CBIND --> ALMA9
    
    PREP --> ALMA9TPL["AlmaLinux 9<br/>Template generators"]
    CBIND --> ALMA9TPL
    
    PREP --> ALMA8["AlmaLinux 8<br/>Duplicate SID check"]
    CBIND --> ALMA8
    
    PREP --> CENTOS9["CentOS Stream 9<br/>nDPI plugin"]
    
    PREP --> FEDORA43CC["Fedora 43<br/>Clang + asan + systemd"]
    CBIND --> FEDORA43CC
    
    PREP --> FEDORA43GCC["Fedora 43<br/>GCC + asan + flto"]
    CBIND --> FEDORA43GCC
    
    PREP --> FEDORA43COV["Fedora 43<br/>Coverage codecov"]
    CBIND --> FEDORA43COV
    
    PREP --> RPMS["RPM Builds<br/>Fedora 43, AlmaLinux 9"]
    
    ALMA10 --> ARTIFACTS["Build Artifacts<br/>Binaries, RPMs, logs"]
    FEDORA43CC --> ARTIFACTS
    FEDORA43GCC --> ARTIFACTS
    FEDORA43COV --> CODECOV["Upload to Codecov"]
    RPMS --> ARTIFACTS
```

**Sources:** [.github/workflows/builds.yml:1-1363]()

### CI/CD Job Matrix

| Job Name | Container | Compiler | Key Tests | Purpose |
|----------|-----------|----------|-----------|---------|
| `almalinux-10` | AlmaLinux 10 | GCC | distcheck, plugins, schema | Main validation + PDF docs |
| `almalinux-9` | AlmaLinux 9 | GCC | schema, plugins | Stability testing |
| `almalinux-9-templates` | AlmaLinux 9 | GCC | Template generation | Test `setup-app-layer.py` |
| `almalinux-8` | AlmaLinux 8 | GCC/Rust toolset | Duplicate SIDs | Older distro support |
| `centos-stream9` | CentOS Stream | GCC | nDPI integration | Plugin testing |
| `fedora-43-clang` | Fedora 43 | Clang | asan, Hyperscan, systemd | Memory safety + features |
| `fedora-43-gcc` | Fedora 43 | GCC | asan, flto, Hyperscan | LTO optimization testing |
| `fedora-43-sv-codecov` | Fedora 43 | Clang | Coverage + suricata-verify | Code coverage metrics |
| `rpms` | AlmaLinux 9, Fedora 43 | GCC | RPM build | Package testing |

**Sources:** [.github/workflows/builds.yml:70-575]()

### Build Workflow: AlmaLinux 10 Example

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant DNF as Package Manager
    participant PREP as prepare-deps
    participant CFG as configure
    participant MAKE as make
    participant TEST as Test Suite
    
    GH->>DNF: Install build dependencies
    DNF-->>GH: autoconf, gcc, rust-toolset, etc.
    
    GH->>PREP: Download artifacts
    PREP-->>GH: suricata-update.tar.gz, suricata-verify.tar.gz
    
    GH->>CFG: ./autogen.sh && ./configure
    CFG-->>GH: Generate Makefiles + autoconf.h
    
    GH->>MAKE: make -j CPUS distcheck
    MAKE->>MAKE: Compile C sources
    MAKE->>MAKE: Build Rust (cargo build)
    MAKE->>MAKE: Link binaries
    MAKE->>MAKE: Run unit tests
    MAKE->>MAKE: Build docs (PDF)
    MAKE->>MAKE: Test distribution tarball
    MAKE-->>GH: Success
    
    GH->>TEST: Test plugins
    TEST->>TEST: ci-capture plugin
    TEST->>TEST: altemplate plugin
    TEST->>TEST: c-json-filetype plugin
    TEST-->>GH: All pass
    
    GH->>TEST: Validate schema
    TEST->>TEST: Check schema.json ordering
    TEST->>TEST: Check additionalProperties
    TEST-->>GH: Schema valid
```

**Sources:** [.github/workflows/builds.yml:70-246]()

### Test Types

The CI pipeline runs multiple test categories:

1. **Unit Tests**: C and Rust unit tests via `make check`
2. **Integration Tests**: suricata-verify test suite (1000+ tests)
3. **Plugin Tests**: Load and execute example plugins
4. **Library Tests**: Build examples against installed headers
5. **Static Analysis**: scan-build, CodeQL, clippy
6. **Format Checks**: clang-format, rustfmt
7. **Schema Validation**: EVE schema ordering and completeness
8. **Commit Checks**: Build every commit in a PR

**Sources:** [.github/workflows/builds.yml:179-245](), [.github/workflows/commits.yml:1-105]()

### Static Analysis Workflows

```mermaid
flowchart LR
    PUSH["Push/PR"]
    
    PUSH --> CODEQL["CodeQL<br/>C/Rust Security"]
    PUSH --> SCANBUILD["scan-build<br/>Clang Static Analyzer"]
    PUSH --> FORMATTING["clang-format-14<br/>Code Style"]
    PUSH --> RUSTCHECK["Cargo Check<br/>clippy + fmt"]
    PUSH --> COMMITS["Commit Check<br/>Build all commits"]
    
    CODEQL --> RESULTS["Security Alerts"]
    SCANBUILD --> RESULTS
    FORMATTING --> FAIL["Fail if not formatted"]
    RUSTCHECK --> FAIL
    COMMITS --> FAIL
```

**Sources:** [.github/workflows/codeql.yml:1-66](), [.github/workflows/scan-build.yml:1-96](), [.github/workflows/formatting.yml:1-165](), [.github/workflows/rust.yml:1-115](), [.github/workflows/commits.yml:1-105]()

---

## Development Workflows

### Building from Source

```bash
# 1. Bootstrap (generate configure script)
./autogen.sh

# 2. Configure with options
./configure \
    --prefix=/usr/local \
    --enable-debug \
    --enable-unittests \
    --enable-warnings \
    --enable-rust-strict \
    --enable-hyperscan

# 3. Build
make -j$(nproc)

# 4. Run tests
make check

# 5. Install
sudo make install
sudo make install-conf  # Install default configs
```

**Sources:** [configure.ac:1-6](), [.github/workflows/builds.yml:152-160]()

### Common Configure Options

| Option | Effect |
|--------|--------|
| `--enable-debug` | Enable `SCLogDebug()` statements |
| `--enable-unittests` | Compile unit test code |
| `--enable-warnings` | Enable `-Wall -Wextra -Werror` |
| `--enable-rust-strict` | Extra Rust compiler warnings |
| `--enable-gccprofile` | Enable profiling with `-pg` |
| `--enable-gccmarch-native` | Optimize for local CPU (`-march=native`) |
| `--enable-hyperscan` | Enable Hyperscan pattern matching |
| `--enable-dpdk` | Enable DPDK packet capture |
| `--enable-ebpf-build` | Build eBPF filter programs |
| `--disable-shared` | Static linking only |

**Sources:** [configure.ac:473-527](), [configure.ac:674-712](), [configure.ac:436-467]()

### Cross-Compilation

For cross-compilation (e.g., ARM targets):

```bash
# Set Rust target
export RUST_TARGET="--target aarch64-unknown-linux-gnu"

# Configure with host triplet
./configure \
    --host=aarch64-linux-gnu \
    CC=aarch64-linux-gnu-gcc \
    AR=aarch64-linux-gnu-ar
```

**Sources:** [rust/Makefile.am:46-48]()

### Developer Tools

#### Regenerating FFI Bindings

```bash
# Update C → Rust bindings
cd rust
make update-bindings

# Update Rust → C headers (automatic during build)
make gen/rust-bindings.h
```

**Sources:** [rust/Makefile.am:134-174]()

#### Format Checking

```bash
# C code formatting
git-clang-format-14 origin/main

# Rust code formatting
cd rust
cargo fmt --check
cargo clippy --all-features
```

**Sources:** [.github/workflows/formatting.yml:109-151](), [.github/workflows/rust.yml:83-96]()

#### Adding a New Protocol Parser

Suricata provides a script to generate parser templates:

```bash
# Generate parser boilerplate
./scripts/setup-app-layer.py --parser --logger --detect FooBar payload

# This creates:
# - rust/src/applayerfoobar/ (Rust parser code)
# - Makefile entries
# - Registration stubs
```

**Sources:** [.github/workflows/builds.yml:492-501]()

### Plugin Development

Suricata supports three plugin types:

1. **Capture Plugins**: Custom packet sources
2. **App-Layer Plugins**: Protocol parsers
3. **Output Plugins**: Custom logging

Example plugin build workflow:

```bash
# Build in-tree plugin
cd examples/plugins/altemplate
cargo build

# Test plugin
../../../src/suricata \
    --set plugins.0=./target/debug/libsuricata_altemplate.so \
    -r test.pcap
```

**Sources:** [.github/workflows/builds.yml:187-194]()

### Library Usage

Suricata can be built as a library for embedding:

```bash
# Install library and headers
make install-library
make install-headers

# Headers installed to: /usr/local/include/suricata/
# Libraries installed to: /usr/local/lib/libsuricata_c.a, libsuricata_rust.a
```

Example library usage:
```bash
# Build against installed library
cd examples/lib/simple
make -f Makefile.example

# Uses libsuricata-config tool
CFLAGS=$(libsuricata-config --cflags)
LDFLAGS=$(libsuricata-config --libs)
```

**Sources:** [.github/workflows/builds.yml:208-220](), [.github/workflows/builds.yml:229-239]()

### Release Process

1. **Version Update**: Update version in [configure.ac:1]() (`AC_INIT`)
2. **Changelog**: Update [ChangeLog:1-50]() with release notes
3. **Dependency Locks**: Update [rust/Cargo.lock.in]() via `make update-lock`
4. **Distribution Archive**: Create with `make dist` or `make distcheck`
5. **Tag Release**: Git tag with version (e.g., `suricata-8.0.0`)
6. **Build Packages**: RPMs built via [.github/workflows/builds.yml:503-576]()

**Sources:** [configure.ac:1](), [rust/Makefile.am:216-218]()

---

## Build System File Reference

| File | Purpose |
|------|---------|
| [configure.ac]() | Autoconf configuration script |
| [Makefile.am]() | Top-level Automake file |
| [src/Makefile.am]() | C source build rules |
| [rust/Makefile.am]() | Rust build integration |
| [rust/Cargo.toml.in]() | Rust dependency template |
| [rust/Cargo.lock.in]() | Locked Rust dependencies |
| [rust/cbindgen.toml]() | cbindgen configuration |
| [src/bindgen.h]() | C API exposed to Rust |
| [.github/workflows/builds.yml]() | Main CI/CD pipeline |
| [.github/workflows/codeql.yml]() | Security scanning |
| [.github/workflows/rust.yml]() | Rust checks (clippy, fmt) |

**Sources:** All files listed in table

---

