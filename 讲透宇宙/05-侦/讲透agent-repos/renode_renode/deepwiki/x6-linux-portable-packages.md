<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Linux Portable Packages · fetched 2026-11-19 -->

# Linux Portable Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renode-test](renode-test)
- [tools/packaging/common_copy_files.sh](tools/packaging/common_copy_files.sh)
- [tools/packaging/export_linux_workdir.sh](tools/packaging/export_linux_workdir.sh)
- [tools/packaging/linux/renode-mono-template](tools/packaging/linux/renode-mono-template)
- [tools/packaging/linux_portable/additional.c](tools/packaging/linux_portable/additional.c)
- [tools/packaging/make_linux_packages.sh](tools/packaging/make_linux_packages.sh)
- [tools/packaging/make_linux_portable.sh](tools/packaging/make_linux_portable.sh)
- [tools/packaging/make_osx_packages.sh](tools/packaging/make_osx_packages.sh)

</details>



## Purpose and Scope

This document describes Renode's Linux portable package format, which creates self-contained, distribution-agnostic `.tar.gz` archives. These packages bundle the Mono runtime, all assemblies, and required native libraries into a single executable, enabling Renode to run on any Linux system without requiring a separate Mono installation.

For other packaging formats (DEB, RPM, Arch), see [Distribution-Specific Packages](#7.3.2). For the overall build system, see [Build System Overview](#7.1).

## Package Contents

A portable package (`renode-$VERSION.linux-portable.tar.gz`) contains:

| Component | Description |
|-----------|-------------|
| `renode` | Single bundled executable with embedded Mono runtime and assemblies |
| `*.so` files | Native shared libraries (libmono-btls-shared, GTK# glue libraries, libllvm-disas) |
| `scripts/` | Platform description (.repl) and initialization (.resc) files |
| `platforms/` | Platform definitions library |
| `tests/` | Robot Framework test suite and test infrastructure |
| `tools/` | Analysis tools (execution_tracer, csv2resd, etc.) |
| `plugins/` | Co-simulation integration libraries |
| `licenses/` | License files for all components |

Sources: [tools/packaging/make_linux_portable.sh:1-161](), [tools/packaging/common_copy_files.sh:1-52]()

## Build Process Overview

The portable package is created by `make_linux_portable.sh`, which orchestrates a multi-stage build process:

```mermaid
graph TB
    Start["make_linux_portable.sh"] --> CommonSetup["Source common_make_packages.sh<br/>Set VERSION, TARGET variables"]
    CommonSetup --> CopyFiles["common_copy_files_portable.sh<br/>Copy scripts, platforms, tests, tools"]
    CopyFiles --> CreateConfig["Generate Mono config file<br/>with custom dllmap entries"]
    
    CreateConfig --> ExtractSymbols["Extract MonoPosixHelper symbols<br/>from additional.c"]
    ExtractSymbols --> AddDllmaps["Add symbol remapping<br/>to config file"]
    
    AddDllmaps --> Mkbundle["Run mkbundle --simple --custom<br/>Bundle all DLLs"]
    Mkbundle --> MkbundleOutput["Generates temp.c and temp.s<br/>Assembly data and metadata"]
    
    MkbundleOutput --> CreateWrapper["Concatenate:<br/>bundler.c = temp.c + additional.c"]
    CreateWrapper --> CompileGCC["gcc with --wrap flags<br/>Static link libmono-2.0"]
    CompileGCC --> Executable["renode executable<br/>Self-contained binary"]
    
    Executable --> CopyDeps["Copy .so dependencies<br/>libmono-btls, GTK# glue"]
    CopyDeps --> CreateTarball["tar -czf<br/>renode-VERSION.linux-portable.tar.gz"]
    
    CreateTarball --> Output["output/packages/<br/>renode-VERSION.linux-portable.tar.gz"]
    
    style Mkbundle fill:#f9f9f9
    style CompileGCC fill:#f9f9f9
    style Executable fill:#e8f4f8
```

**Diagram: Portable Package Build Pipeline**

Sources: [tools/packaging/make_linux_portable.sh:1-161]()

## mkbundle Integration

### Bundling Process

Renode uses Mono's `mkbundle` utility to create a self-contained executable. The key invocation is at [tools/packaging/make_linux_portable.sh:98-107]():

```
mkbundle \
    --simple \
    --custom \
    --machine-config /etc/mono/4.5/machine.config \
    --config $CONFIG_FILE \
    -L $RENODE_OUTPUT_DIR \
    -L $WORKDIR/dependencies \
    -L /usr/lib/mono/4.5 \
    -z --static --keeptemp --nomain \
    $RENODE_BIN
```

**Key flags:**

| Flag | Purpose |
|------|---------|
| `--simple` | Create simple bundle without compression |
| `--custom` | Allow custom initialization code |
| `--keeptemp` | Preserve temp.c and temp.s for recompilation |
| `--nomain` | Don't generate main() function (we provide our own) |
| `--static` | Statically link Mono runtime |
| `-z` | Compress assemblies in bundle |

### Generated Artifacts

mkbundle generates two critical files:

- **temp.c** - C code containing:
  - `MonoBundledAssembly` structures with assembly metadata
  - `compressed[]` and `bundled[]` arrays
  - `mono_mkbundle_init()` initialization function
  
- **temp.s** - Assembly file with embedded assembly data blobs

Sources: [tools/packaging/make_linux_portable.sh:98-108]()

## Custom Wrapper Implementation

### Wrapper Source Composition

The final executable is compiled from a composite source file [tools/packaging/make_linux_portable.sh:112-121]():

```
bundler.c = temp.c + additional.c
```

This combines mkbundle's generated code with custom wrapper functions from `additional.c`.

### dlopen/dlsym Wrapper Architecture

The portable executable uses custom `dlopen` and `dlsym` wrappers to intercept library loading and properly resolve paths relative to the executable location:

```mermaid
graph LR
    subgraph "Mono Runtime"
        MonoDL["mono_dl_open_file()"]
        MonoSym["mono_dl_lookup_symbol()"]
    end
    
    subgraph "Custom Wrappers (additional.c)"
        WrapOpen["__wrap_mono_dl_open_file()<br/>Path resolution<br/>Filter .dll.so"]
        WrapSym["__wrap_mono_dl_lookup_symbol()<br/>Debug tracking"]
        BinaryPath["binary_path variable<br/>from /proc/self/exe"]
        ListCache["list_ptrs[] and list_names[]<br/>Cache opened libraries"]
    end
    
    subgraph "System Libraries"
        Dlopen["dlopen()"]
        Dlsym["dlsym()"]
    end
    
    MonoDL -->|"--wrap linker flag"| WrapOpen
    MonoSym -->|"--wrap linker flag"| WrapSym
    
    WrapOpen --> BinaryPath
    WrapOpen --> ListCache
    WrapOpen --> Dlopen
    
    WrapSym --> ListCache
    WrapSym --> Dlsym
    
    style WrapOpen fill:#f9f9f9
    style WrapSym fill:#f9f9f9
```

**Diagram: Dynamic Library Loading Wrapper Architecture**

Key wrapper functions in [tools/packaging/linux_portable/additional.c:70-114]():

- **`__wrap_mono_dl_open_file()`** - Intercepts library loading to:
  - Filter out `.dll.so` calls
  - Resolve relative paths using `binary_path` from `/proc/self/exe`
  - Handle `__Internal` pseudo-library for internal symbols
  - Cache loaded libraries in `list_ptrs[]` and `list_names[]`

- **`__wrap_mono_dl_lookup_symbol()`** - Wraps symbol lookups with debug tracking

Sources: [tools/packaging/linux_portable/additional.c:64-114]()

### libc Function Wrappers

The wrapper provides implementations for functions that may not exist in older glibc versions [tools/packaging/linux_portable/additional.c:11-25]():

| Function | Implementation |
|----------|----------------|
| `__wrap_getrandom()` | Direct syscall to `__NR_getrandom` |
| `__wrap_powf()` | Placeholder (TODO) |
| `__wrap_logf()` | Placeholder (TODO) |
| `__wrap_expf()` | Placeholder (TODO) |

Sources: [tools/packaging/linux_portable/additional.c:10-25]()

## Symbol Remapping and Configuration

### Mono Configuration File

The build process generates a custom Mono configuration file that remaps DLL references to Linux shared libraries [tools/packaging/make_linux_portable.sh:26-73]():

```mermaid
graph TB
    BaseConfig["/etc/mono/config<br/>Base system config"] --> WorkConfig["$WORKDIR/config<br/>Modified config"]
    
    WorkConfig --> StripPaths["sed: Remove $mono_libdir/<br/>Make paths relative"]
    StripPaths --> AddDlopen["Add custom dlopen mapping<br/>for __Internal"]
    
    AddDlopen --> ExtractSymbols["awk: Extract symbols from<br/>additional.c"]
    ExtractSymbols --> RemapPosix["Remap MonoPosixHelper<br/>symbols to __Internal"]
    
    RemapPosix --> AddGTK["Add GTK/GLib dllmap entries<br/>Win32 DLLs to Linux .so"]
    
    AddGTK --> FinalConfig["Final config file<br/>Passed to mkbundle"]
    
    style ExtractSymbols fill:#f9f9f9
    style FinalConfig fill:#e8f4f8
```

**Diagram: Configuration File Generation Process**

### MonoPosixHelper Symbol Extraction

The build extracts symbols to remap from a marked section in `additional.c` [tools/packaging/make_linux_portable.sh:40-52]():

```awk
/--- REMAPPED SYMBOLS SECTION STARTS ---/ { flag = 1; next }
/--- REMAPPED SYMBOLS SECTION ENDS ---/   { flag = 0; }
flag                                      { gsub(/\(\);/, "", $0); print }
```

This extracts function names between the markers and generates `<dllentry>` mappings that redirect MonoPosixHelper calls to `__Internal` (the bundled executable itself).

Remapped symbols from [tools/packaging/linux_portable/additional.c:138-149]():

```
Mono_Posix_Syscall_get_at_fdcwd
Mono_Posix_Syscall_L_ctermid
Mono_Posix_Syscall_get_utime_now
Mono_Posix_Syscall_readlink
Mono_Posix_Stdlib_SIG_DFL
Mono_Posix_Stdlib_EXIT_FAILURE
CreateZStream
CloseZStream
ReadZStream
WriteZStream
```

Sources: [tools/packaging/make_linux_portable.sh:40-52](), [tools/packaging/linux_portable/additional.c:138-149]()

### GTK# Library Mappings

The config file adds mappings for GTK# dependencies [tools/packaging/make_linux_portable.sh:54-73]():

| Windows DLL | Linux Shared Library |
|-------------|---------------------|
| `libglib-2.0-0.dll` | `libglib-2.0.so.0` |
| `libgobject-2.0-0.dll` | `libgobject-2.0.so.0` |
| `libgtk-win32-2.0-0.dll` | `libgtk-x11-2.0.so.0` |
| `libgdk-win32-2.0-0.dll` | `libgdk-x11-2.0.so.0` |
| `glibsharpglue-2` | `libglibsharpglue-2.so` |
| `gtksharpglue-2` | `libgtksharpglue-2.so` |

Sources: [tools/packaging/make_linux_portable.sh:54-73]()

## GCC Compilation with Symbol Wrapping

### Compilation Command

The wrapper is compiled with extensive linker flags to wrap functions and statically link Mono [tools/packaging/make_linux_portable.sh:123-146]():

```bash
gcc \
    -Wl,--wrap=powf \
    -Wl,--wrap=logf \
    -Wl,--wrap=expf \
    -Wl,--wrap=getrandom \
    -Wl,--wrap=mono_dl_open_file \
    -Wl,--wrap=mono_dl_lookup_symbol \
    -Wl,--wrap=__shm_directory \
    -fvisibility=hidden \
    -Wl,--export-dynamic \
    $WRAPPER_SOURCE_FILE \
    $WORKDIR/temp.s \
    -I/usr/include/mono-2.0 \
    -ldl \
    -Wl,-Bstatic \
    -lmono-2.0 \
    -lMonoPosixHelper \
    -lz \
    -lrt \
    -lbsd \
    -Wl,-Bdynamic [additional libs] \
    libopenlibm-Linux.a \
    -static-libgcc \
    -o $DESTINATION/renode
```

**Key linker flags:**

| Flag | Purpose |
|------|---------|
| `-Wl,--wrap=SYMBOL` | Redirect `SYMBOL` calls to `__wrap_SYMBOL` |
| `-Wl,-Bstatic` | Begin static linking section |
| `-lmono-2.0` | Static link Mono runtime |
| `-lMonoPosixHelper` | Static link POSIX helper library |
| `-Wl,-Bdynamic` | Resume dynamic linking |
| `-fvisibility=hidden` | Hide symbols by default |
| `-Wl,--export-dynamic` | Export wrapper symbols |
| `-static-libgcc` | Static link GCC runtime |

The static linking of Mono ensures the executable has no external Mono dependency, while selected system libraries (glib, gtk) remain dynamically linked.

Sources: [tools/packaging/make_linux_portable.sh:123-146]()

## Runtime Dependencies

### Required Shared Libraries

The portable package includes dynamically-linked shared libraries that must be present [tools/packaging/make_linux_portable.sh:149-155]():

| Library | Source | Purpose |
|---------|--------|---------|
| `libllvm-disas.so` | Renode output | LLVM disassembly support |
| `libmono-btls-shared.so` | System Mono | Boring TLS (SSL/TLS backend) |
| `libglibsharpglue-2.so` | System Mono | GTK# GLib binding glue |
| `libgtksharpglue-2.so` | System Mono | GTK# GTK binding glue |
| `libgdksharpglue-2.so` | System Mono | GTK# GDK binding glue |

These libraries are located using the `find_file()` helper [tools/packaging/make_linux_portable.sh:81-87](), which searches `/usr/lib` and `/usr/lib64`.

### LZ4 DLL Linking

The script creates symbolic links for LZ4 variants [tools/packaging/make_linux_portable.sh:77-79]():

```bash
ln -sf $RENODE_OUTPUT_DIR/LZ4.dll $WORKDIR/LZ4cc.dll
ln -sf $RENODE_OUTPUT_DIR/LZ4.dll $WORKDIR/LZ4mm.dll
ln -sf $RENODE_OUTPUT_DIR/LZ4.dll $WORKDIR/LZ4pn.dll
```

This allows a single LZ4 implementation to satisfy multiple API variants.

Sources: [tools/packaging/make_linux_portable.sh:77-79](), [tools/packaging/make_linux_portable.sh:149-155]()

## Helper Methods for Bundle Access

The wrapper provides C functions for accessing bundled assemblies from external code [tools/packaging/linux_portable/additional.c:159-189]():

```mermaid
graph LR
    subgraph "Mono Runtime"
        CompressedArr["compressed[]<br/>Array of bundle pointers"]
        BundledArr["bundled[]<br/>Array of bundles"]
    end
    
    subgraph "Helper Functions (additional.c)"
        GetCount["GetBundlesCount()<br/>Returns bundle count"]
        GetBundle["get_bundle(id)<br/>Get bundle by index"]
        GetName["GetBundleName(id)<br/>Get assembly name"]
        GetSize["GetBundleDataSize(id)<br/>Get data size"]
        GetPtr["GetBundleDataPointer(id)<br/>Get data pointer"]
    end
    
    CompressedArr --> GetCount
    BundledArr --> GetBundle
    GetBundle --> GetName
    GetBundle --> GetSize
    GetBundle --> GetPtr
    
    style GetCount fill:#f9f9f9
    style GetName fill:#f9f9f9
    style GetSize fill:#f9f9f9
    style GetPtr fill:#f9f9f9
```

**Diagram: Bundle Access Helper Functions**

These functions are marked with `__attribute__((__visibility__("default")))` to ensure they remain exported despite `-fvisibility=hidden`.

Sources: [tools/packaging/linux_portable/additional.c:159-189]()

## Main Entry Point

The wrapper provides a custom `main()` function [tools/packaging/linux_portable/additional.c:195-234]():

```c
int main(int argc, char* argv[]) {
    // Determine binary path from /proc/self/exe
    readlink("/proc/self/exe", tmp, MAX_FILENAME_LENGTH);
    sprintf(binary_path, "%s/", dirname(tmp));
    
    // Prepare arguments
    newargs[k++] = image_name;
    for (i = 1; i < argc; i++) {
        newargs[k++] = argv[i];
    }
    
    // Initialize Mono
    mono_mkbundle_init();
    MonoDomain *domain = mono_jit_init("Renode.exe");
    MonoAssembly *assembly = mono_domain_assembly_open(domain, "Renode.exe");
    
    // Execute
    mono_jit_exec(domain, assembly, k, newargs);
    int retval = mono_environment_exitcode_get();
    mono_jit_cleanup(domain);
    
    return retval;
}
```

Key operations:
1. Resolve executable path via `/proc/self/exe` and store in `binary_path` for dlopen wrapper
2. Call `mono_mkbundle_init()` to register bundled assemblies
3. Initialize Mono JIT with `mono_jit_init()`
4. Open the Renode.exe assembly
5. Execute with `mono_jit_exec()`
6. Retrieve exit code and cleanup

Sources: [tools/packaging/linux_portable/additional.c:195-234]()

## Final Package Structure

The completed tarball is created at [tools/packaging/make_linux_portable.sh:157-161]():

```
renode_${VERSION}_portable/
├── renode                          # Bundled executable
├── libllvm-disas.so               # LLVM disassembly
├── libmono-btls-shared.so         # TLS support
├── lib{glib,gtk,gdk}sharpglue-2.so # GTK# glue
├── scripts/                        # .resc files
├── platforms/                      # .repl files
├── tests/                          # Test suite
│   ├── renode-keywords.robot
│   ├── tests.yaml
│   └── ...
├── tools/                          # Analysis tools
└── licenses/                       # License files
```

The package is distribution-agnostic and can run on any Linux system with compatible glibc and GTK dependencies.

Sources: [tools/packaging/make_linux_portable.sh:157-161](), [tools/packaging/common_copy_files.sh:1-52]()

## Usage

To use a portable package:

```bash
# Extract
tar xzf renode-$VERSION.linux-portable.tar.gz

# Run Renode
./renode_$VERSION_portable/renode

# Run tests
cd renode_$VERSION_portable/tests
./run_tests.py
```

The bundled `renode` executable requires no external Mono installation, making it suitable for environments where installing system packages is restricted or when consistent Mono versions are required across different distributions.

Sources: [tools/packaging/make_linux_portable.sh:1-161]()

---

