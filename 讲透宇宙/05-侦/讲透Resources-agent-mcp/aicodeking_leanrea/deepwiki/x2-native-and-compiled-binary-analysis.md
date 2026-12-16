<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · extra page Native and Compiled Binary Analysis · fetched 2026-11-16 -->

# Native and Compiled Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



## Purpose and Scope

This section covers the methodology, command recipes, and rapid evidence-gathering strategies employed by `leanrea` when analyzing native and compiled binary targets across platforms (Mach-O on macOS, ELF on Linux, PE on Windows, alongside language-specific runtimes like Go, Rust, and .NET). Rather than launching heavy interactive debuggers or heavyweight decompilers (such as full Ghidra projects or interactive Radare2 sessions) immediately, `leanrea` relies on fast local CLI utilities (`otool`, `nm`, `dyld_info`, `codesign`, `readelf`, `objdump`, `lipo`, and `go`) to extract architectural info, exports, imports, linkage, and structural strings within a strict turn budget.

Sources: [leanrea/SKILL.md:21-25](), [leanrea/SKILL.md:41-46]()

---

## Mach-O and Apple Platform Analysis

For macOS, iOS, and other Apple platform binaries, Mach-O inspection forms the primary recon vector. Binaries frequently contain multiple architectures or complex dynamic library dependencies that must be unpacked or mapped before reading code.

### Universal Binaries and Architectural Thinning
Universal binaries combine multiple CPU architectures (e.g., `x86_64` and `arm64`) into a single file. Before deep analysis, `leanrea` inspects and thins the binary if necessary [leanrea/SKILL.md:23](), [leanrea/SKILL.md:41]():
- `file -b <target>`: Inspects magic bytes and binary container type.
- `lipo -info <target>`: Reports available architectures within a universal binary.
- `lipo -thin <arch> -o <output> <target>`: Extracts a single-architecture slice for downstream tools that expect un-fattened inputs.

### Linkage and Dynamic Loader Info
Dynamic libraries (`LC_LOAD_DYLIB`) and export/import namespaces define the runtime capability surface of a Mach-O binary [leanrea/SKILL.md:23](), [leanrea/SKILL.md:41]():
- `otool -L <target>`: Lists dependent dynamic libraries and install names.
- `xcrun dyld_info -exports -imports <target>`: Dumps all exported symbols (functions/data exposed to the system) and imported symbols (symbols resolved dynamically at load time via `dyld`).
- `otool -l <target> | rg -A3 'LC_(RPATH|BUILD_VERSION)'`: Inspects runtime search paths and target OS build versions.
- `codesign -d --entitlements :- <target>`: Extracts code signature details and sandbox entitlements embedded in the binary.

### Symbol Tables and Objective-C/Swift Metadata
Native binaries retain rich symbol tables unless fully stripped. `leanrea` queries these tables using `nm` [leanrea/SKILL.md:23](), [leanrea/SKILL.md:41]():
- `nm -gU <target>`: Dumps global (external) definitions (exports).
- `nm -u <target>`: Dumps undefined symbols (imports), acting as a capability map.
- `otool -ov <target>`: Inspects Objective-C class definitions, method lists, and selectors.
- `xcrun swift-demangle --compact`: Demangles mangled Swift symbols to human-readable signatures.

```mermaid
graph TD
    TargetBinary["Mach-O Binary T"] --> FileCheck["file -b T"]
    TargetBinary --> LipoCheck["lipo -info T"]
    LipoCheck --> Thin["lipo -thin arm64 -o T1 T"]
    Thin --> OtoolL["otool -L T1"]
    Thin --> Dyld["xcrun dyld_info -exports -imports T1"]
    Thin --> NmExp["nm -gU T1"]
    Thin --> NmImp["nm -u T1"]
    Thin --> CodeSign["codesign -d --entitlements :- T1"]
    NmExp --> Evidence["Export/Import Evidence Map"]
    NmImp --> Evidence
    Dyld --> Evidence

    Sources: leanrea/SKILL.md:21-25, leanrea/SKILL.md:41-42
```

Sources: [leanrea/SKILL.md:21-25](), [leanrea/SKILL.md:41-42]()

---

## ELF and PE Binary Analysis

For Linux (ELF) and Windows (PE) targets, `leanrea` utilizes standard system utilities to extract headers, dynamic sections, and security mitigations without invoking heavyweight IDAs [leanrea/SKILL.md:43]():

### ELF Analysis (Linux)
- `readelf -hlSW <target>`: Inspects ELF header, section headers, and program segments.
- `readelf -dW <target>`: Displays dynamic section entries, including `NEEDED` shared libraries.
- `nm -D --defined-only <target>`: Dumps dynamic symbols defined in the binary.
- `objdump -d -M intel <target>`: Disassembles text sections using Intel syntax.
- `pwn checksec --file=<target>`: Evaluates security mitigations (NX, PIE, Stack Canaries, RELRO, RPATH).

### PE Analysis (Windows)
- `objdump -x <target>`: Dumps PE headers, import tables, and export tables.
- `pefile` / `wrestool`: Inspects resources, version info, and embedded manifests.

```mermaid
graph TD
    PEELF["Compiled Binary ELF/PE"] --> Checksec["pwn checksec --file=T"]
    PEELF --> Readelf["readelf -hlSW / objdump -x"]
    PEELF --> Dynamic["readelf -dW / Import Table"]
    PEELF --> Disasm["objdump -d -M intel"]
    Checksec --> MitigationReport["Mitigations NX/PIE/RELRO"]
    Readelf --> SectionEvidence["Sections & Segments"]
    Dynamic --> LinkEvidence["NEEDED Libraries & Imports"]

    Sources: leanrea/SKILL.md:43
```

Sources: [leanrea/SKILL.md:43]()

---

## Language-Specific Build Artifacts (Go, Rust, .NET)

Modern compilers embed metadata, build flags, and dependency graphs directly into compiled binaries. `leanrea` leverages these artifacts to bypass standard disassembly entirely when investigating dependencies and versions [leanrea/SKILL.md:33](), [leanrea/SKILL.md:44-46]():

### Go Binaries
Go embeds a complete build information chunk (`__go_buildinfo` or `.go.buildinfo`) containing the Go toolchain version, module path, direct/indirect dependencies, and build flags [leanrea/SKILL.md:44]():
- `go version -m <target>`: Single command retrieving full toolchain, module versions, and build tags.
- Fallback without Go installed: `strings -a <target> | rg -m1 -A200 'Go buildinf'`.
- Symbol survival: Even when stripped, Go binaries retain package paths in symbol tables queryable via `go tool nm <target> | rg main\.`.

### Rust Binaries
Rust binaries include crate dependency trees and compiler provenance strings [leanrea/SKILL.md:45]():
- `cargo audit bin <target>`: Extracts dependencies via `cargo-auditable` metadata if embedded.
- Section extraction: Extracts `.dep-v0` or `__DATA,.dep-v0` and zlib-inflatres it to recover crate dependency graphs.
- Provenance: `strings -a <target> | rg -o '/rustc/[0-9a-f]{40}' | sort -u` identifies the exact compiler commit.
- Crate identification: `strings -a <target> | rg -o '[a-z0-9_-]+-[0-9]+\.[0-9]+\.[0-9]+/src' | sort -u`.

### .NET Assemblies
For compiled Mono or .NET Core assemblies [leanrea/SKILL.md:46]():
- `ilspycmd -p -o <output_dir> <target.dll>`: Decompiles IL bytecode back into readable C# project trees.
- P/Invoke surface: `rg DllImport <output_dir>` identifies native interop boundaries.
- NativeAOT / IL2CPP targets are treated as native binaries and routed through Mach-O or ELF native inspection pipelines.

Sources: [leanrea/SKILL.md:33](), [leanrea/SKILL.md:44-46]()

---

## Disassembly Reading and Fast-Path Strategies

When static metadata and strings are insufficient to explain a mechanism, `leanrea` reads native disassembly without loading full GUI decompilers. The workflow prioritizes grep-based slicing over linear reading [leanrea/SKILL.md:14](), [leanrea/SKILL.md:23](), [leanrea/SKILL.md:42]():

1. **Dump Once, Grep Many**: Dump the entire disassembly to a scratch file once, then perform regex searches against that file [leanrea/SKILL.md:14](), [leanrea/SKILL.md:23]():
   ```sh
   otool -tV <target> > $TMPDIR/re/dis.txt
   ```
2. **Function Indexing**: Find functions and entry points using anchored regular expressions [leanrea/SKILL.md:23](), [leanrea/SKILL.md:42]():
   ```sh
   rg '^[_a-zA-Z].*:$' $TMPDIR/re/dis.txt | rg -v '^_?_?Z?N?St3' | head -150
   ```
3. **Targeted Slicing**: Extract individual function bodies using `awk` or `sed` and inspect instruction trails (branching, comparisons, and stub calls) [leanrea/SKILL.md:25](), [leanrea/SKILL.md:42]():
   ```sh
   awk '/^FUNC_LABEL:$/{p=1;next} p&&/^[_a-zA-Z].*:$/{exit} p' $TMPDIR/re/dis.txt | rg 'bl|b\.|cmp|literal|mov\s+w2'
   ```
4. **Interactive Decompiler Fallbacks**: Only if high-level pseudo-code is strictly required, `leanrea` invokes headless Ghidra or Radare2 scripts [leanrea/SKILL.md:42]():
   ```sh
   Ghidra: analyzeHeadless $D p -import T -postScript DecompileAll.java -deleteProject
   Radare2: r2 -qc 'aaa; pdc @ sym.X' T
   ```

```mermaid
graph TD
    RawBinary["Native Binary"] --> OtoolDump["otool -tV T > dis.txt"]
    OtoolDump --> FindFunc["rg '^[_a-zA-Z].*:$' dis.txt"]
    FindFunc --> SliceFunc["awk extraction of target function"]
    SliceFunc --> InspectInstr["rg 'bl|call|literal|cmp'"]
    InspectInstr --> EvidenceMatch["Verified Evidence: Seen/Inferred"]

    Sources: leanrea/SKILL.md:23, leanrea/SKILL.md:42
```

Sources: [leanrea/SKILL.md:14](), [leanrea/SKILL.md:23](), [leanrea/SKILL.md:25](), [leanrea/SKILL.md:42]()

---

