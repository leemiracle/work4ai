<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · page 2 The leanrea Skill · fetched 2026-11-16 -->

# The leanrea Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



The purpose of this page is to provide an overview of the `SKILL.md` structure within `leanrea`, detailing its frontmatter definition, operational rules, first-move reconnaissance recipes, and the comprehensive target router table. 

For granular technical guides on agent constraints, see [Agent Rules and Evidence Discipline](#2.1). For specialized commands across various binary formats and platforms, see [Target Router: Formats and Fast Paths](#2.2).

Sources: `[leanrea/SKILL.md:1-58]()`

---

## SKILL.md Frontmatter and Core Philosophy

The `leanrea/SKILL.md` file acts as a standalone prompt/skill file designed to guide AI coding assistants in reverse-engineering compiled or bundled software using plain local CLI tools, avoiding heavy Model Context Protocol (MCP) tool servers `[leanrea/SKILL.md:1-4]()`. The frontmatter defines the `leanrea` skill name and its broad scope covering Electron/JS bundles, native Mach-O/ELF/PE binaries, Go, Rust, .NET, Flutter, WASM, APKs, SQLite databases, pcaps, firmware, and websites `[leanrea/SKILL.md:1-4]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["Reverse engineer shipped software without MCP servers"]
    end
    subgraph "CodeEntitySpace"
        FM["leanrea/SKILL.md Frontmatter"] --> DESC["description: Reverse engineer shipped software with plain local CLI tools"]
        FM --> NAME["name: leanrea"]
    end
    NL --> FM
```
Sources: `[leanrea/SKILL.md:1-4]()`

---

## Agent Rules and Evidence Discipline

The skill mandates strict working-copy and evidence rules to optimize turn count and prevent context bloat. Agents must operate on local copies (such as `cp -c` on APFS), use `rg -uu` to search hidden or ignored bundler directories like `.webpack/` or `.vite/`, batch independent shell probes, and cap console outputs `[leanrea/SKILL.md:10-15]()`. 

Furthermore, strict evidence discipline is enforced: claims must be categorized as **seen** (with file/offset or symbol citations), **inferred**, or **unknown** rather than assumed absent `[leanrea/SKILL.md:16]()`.

For full details on working-copy rules, tool usage, output capping, and evidence marking, see [Agent Rules and Evidence Discipline](#2.1).

Sources: `[leanrea/SKILL.md:10-19]()`

---

## First-Move Recon Commands & Target Router

To minimize turn consumption (aiming for 2–4 tool calls per investigation), `SKILL.md` provides copy-pasteable first-move recon commands for Native Mach-O binaries, Electron archives, and Go binaries `[leanrea/SKILL.md:20-34]()`. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Analyze Native Binary"] --> B["Extract Electron App"]
        A --> C["Inspect Go Build Metadata"]
    end
    subgraph "CodeEntitySpace"
        B1["file / lipo -info / otool -L / nm -gU"] --> B2["otool -tV > dis.txt"]
        E1["npx -y @electron/asar extract"] --> E2["rg -uu -o ipcMain.handle"]
        G1["go version -m T"] --> G2["go tool nm T"]
    end
    A --> B1
    B --> E1
    C --> G1
```
Sources: `[leanrea/SKILL.md:20-34]()`

The core component of the skill is the **Target Router table**, which matches target signatures against high-performance, single-line extraction and analysis commands `[leanrea/SKILL.md:35-56]`.

```mermaid
graph LR
    Target["Shipped Software Target"] --> Magic["file -b T & Magic Bytes"]
    Magic --> Electron["Electron app.asar"]
    Magic --> Native["Mach-O / ELF / PE"]
    Magic --> Compiled["Go / Rust / .NET"]
    Electron --> EPath["npx -y @electron/asar extract"]
    Native --> NPath["otool -L / xcrun dyld_info / nm"]
    Compiled --> CPath["go version -m / cargo audit / ilspycmd"]
```
Sources: `[leanrea/SKILL.md:35-56]()`

For deep-dive instructions on per-format fast paths (including Electron, minified JS, Hermes/bytenode, Mach-O, ELF/PE, Go, Rust, and .NET), see [Target Router: Formats and Fast Paths](#2.2).

Sources: `[leanrea/SKILL.md:35-58]()`

---

