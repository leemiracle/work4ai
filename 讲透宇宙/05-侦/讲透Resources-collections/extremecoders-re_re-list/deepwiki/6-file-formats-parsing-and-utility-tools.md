<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/re-list · page 6 File Formats, Parsing and Utility Tools · fetched 2026-11-16 -->

# File Formats, Parsing and Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The parsing of container formats, declarative structural modeling, bit-level manipulation, and auxiliary program analysis tool interfaces form a critical layer in reverse engineering workflows. This page provides a high-level overview of tools designed to parse, modify, visualize, and deobfuscate binary structures without requiring full execution engines.

For comprehensive details, refer to the following child pages:
- [Binary Format Libraries](#6.1) — Covers programmatic parsing and modification of ELF, PE, and Mach-O binaries via LIEF, and declarative binary data structures via Kaitai Struct.
- [Deobfuscation and Visualization Helpers](#6.2) — Covers control flow simplification, bitstream visualization, and specialized reverse engineering software interfaces like `hobbits`, `Simplify`, `SimplifyGraph`, `Sibyl`, and `ERESI`.

---

## 6.1 Binary Format Libraries

Binary format libraries abstract away the underlying byte layouts of executable headers, section tables, and symbol definitions. Tools like **LIEF** provide cross-platform APIs to parse, modify, and abstract ELF, PE, and Mach-O formats programmatically. Complementing procedural parsers, **Kaitai Struct** introduces a declarative language model where binary structures, network packets, and custom file formats are defined in YAML and compiled into target parsers [README.md:59-60]().

These libraries enable automated patching, packer analysis, and custom container parsing without manual offset arithmetic. For in-depth code examples, API usage, and structural modification workflows, see [Binary Format Libraries](#6.1).

```mermaid
graph TD
    NL["Declarative and Procedural Parsing"] --> K["KaitaiStruct"]
    NL --> L["LIEFParser"]
    K --> Y["YamlFormatDefinition"]
    L --> E["ELFHeader"]
    L --> P["PEHeader"]
    L --> M["MachOHeader"]
```
*Sources: [README.md:59-60]*

---

## 6.2 Deobfuscation and Visualization Helpers

Auxiliary tooling handles the visualization of raw bitstreams, graph simplification for obfuscated binaries, and domain-specific scripting interfaces. **hobbits** provides a multi-platform GUI geared toward bit-level analysis, processing, and visual inspection [README.md:51-52](). Frameworks like **ERESI** offer domain-specific languages tailored specifically to binary analysis and program manipulation [README.md:39-40](). 

Other specialized tools focus on graph-based deobfuscation (`Simplify`, `SimplifyGraph`) and function signature matching (`Sibyl`). For detailed usage patterns and architectural overviews of these visualization and auxiliary helpers, see [Deobfuscation and Visualization Helpers](#6.2).

```mermaid
graph TD
    TS["AuxiliaryToolingAndVisualization"] --> H["hobbitsGui"]
    TS --> E["ERESIEngine"]
    H --> B["BitStreamProcessing"]
    E --> Dsl["DomainSpecificLanguage"]
```
*Sources: [README.md:39-40](), [README.md:51-52]*

---

