<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/Detect-It-Easy · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/_init](db/Binary/_init)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)
- [die_version.txt](die_version.txt)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)
- [help/Archive.md](help/Archive.md)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/ELF.md](help/ELF.md)
- [help/Global.md](help/Global.md)
- [help/LE.md](help/LE.md)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)
- [yara_rules/DiE_BasicHeuristics_by_DosX.yar](yara_rules/DiE_BasicHeuristics_by_DosX.yar)
- [yara_rules/DiE_EnhancedHeuristics_by_DosX.yar](yara_rules/DiE_EnhancedHeuristics_by_DosX.yar)
- [yara_rules/DiE_InterestingThings_by_DosX.yar](yara_rules/DiE_InterestingThings_by_DosX.yar)
- [yara_rules/crypto_signature.yar](yara_rules/crypto_signature.yar)
- [yara_rules/malware_analisys.yar](yara_rules/malware_analisys.yar)
- [yara_rules/packer.yar](yara_rules/packer.yar)
- [yara_rules/packer_compiler_signatures.yar](yara_rules/packer_compiler_signatures.yar)
- [yara_rules/peid.yar](yara_rules/peid.yar)

</details>



This glossary provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the **Detect It Easy (DiE)** project. It covers the DiE-JS scripting runtime, file format terminology, detection categories, heuristic terminology, and build system concepts.

## Purpose and Scope

The scope of this document is to serve as a comprehensive reference for developers, contributors, and reverse engineers interacting with the DiE codebase, script databases (`db/`), analysis modules, and build environments.

Sources: [README.md:8-25]()

---

## 1. Core Scripting Concepts (DiE-JS)

The DiE engine utilizes a customized JavaScript (ES5) runtime environment to execute detection rules located in `.sg` files.

*   **`meta()`**: A core function called at the beginning of a detection script to define the target metadata, including type, name, version, options, language, and language version. [db/_init:38-57]()
*   **`init()`**: A deprecated alias for `meta()`, maintained for backward compatibility. [db/_init:59-62]()
*   **`result()`**: Finalizes the detection process. If `bDetected` is set to `true`, it registers the finding with the engine via `_setResult()`. It enforces duplicate result thresholds using `oDuplicateResultThresholds`. [db/_init:75-107]()
*   **`bDetected`**: A global boolean flag within scripts. Setting `bDetected = true` signals to the core framework that a positive match has occurred. [db/_init:8-14]()
*   **`oDuplicateResultThresholds`**: A configuration dictionary mapping detection types (`tool`, `linker`, `compiler`, `packer`, `cryptor`, `protector`, `protection`) to maximum allowed duplicate results per scan. [db/_init:18-26]()

### Detection Categories (`sType`)
Standardized classification labels passed as the first argument to `meta()`:
*   `compiler`: Source-to-machine-code translators (e.g., GCC, MSVC, Delphi).
*   `linker`: Object and library combiners.
*   `packer`: Executable compressors/packers (e.g., UPX, MPRESS).
*   `protector`: Reverse-engineering deterrents and license managers (e.g., VMProtect, ASProtect).
*   `tool`: Installers and general utilities (e.g., Inno Setup, NSIS).
*   `language`: Target programming language inferred from code structures or runtimes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Identify Compiler Toolchain"]
        NL2["Detect Executable Packer"]
        NL3["Register Detection Result"]
    end

    subgraph "Code Entity Space"
        CE1["meta('compiler', sName, sVersion)"]
        CE2["meta('packer', sName, sVersion)"]
        CE3["result() -> _setResult()"]
    end

    NL1 -- "Mapped to" --> CE1
    NL2 -- "Mapped to" --> CE2
    NL3 -- "Executed by" --> CE3

    style CE1 font-family:monospace
    style CE2 font-family:monospace
    style CE3 font-family:monospace
```
Sources: [db/_init:18-57](), [db/_init:75-107]()

---

## 2. Binary Reading System and Endianness Jargon

The DiE framework provides low-level file reading primitives and character set conversion maps to support both modern and legacy binary formats.

*   **`_BE` / `_LE`**: Global endianness flags (`_BE = true` for Big-Endian, `_LE = false` for Little-Endian) passed to multi-byte reading functions like `read_uint16()` and `read_uint32()`. [db/read:11-14]()
*   **BitReader**: An internal utility and object structure for reading sub-byte bit streams with explicit endianness handling. [db/read:14]()
*   **Code Pages (`CP437`, `CP866`, `CP1251`, `CP1252`, `KOI8R`, `CPAmiga`, `CPAtariST`, `CPSpeccy`)**: Custom string decoding tables mapping byte arrays to Unicode strings for retro platform and multi-lingual file analysis. [db/read:21-102]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Read Big-Endian Word"]
        B["Decode CP437 String"]
    end

    subgraph "Code Entity Space"
        A1["read_uint16(nOffset, _BE)"]
        B1["X.SC(nOffset, nLen, 'CP437')"]
    end

    A -- "Implemented via" --> A1
    B -- "Implemented via" --> B1

    style A1 font-family:monospace
    style B1 font-family:monospace
```
Sources: [db/read:11-102]()

---

## 3. File Format Analysis and Object APIs

File format parsers expose specialized class hierarchies extending the base `Binary` class.

*   **EP (Entry Point)**: The virtual address or file offset where program execution begins. Checked via `compareEP()`. [help/PE.md:11-13](), [help/Binary.md:91-92]()
*   **Overlay**: Unmapped data appended to the physical end of an executable file, frequently utilized by self-extracting archives and installers. [db/Binary/audio.1.sg:15-25]()
*   **Import / Export Tables**: Structures within PE (`PE`), ELF (`ELF`), and Mach-O (`MACH`) binaries enumerating imported external functions and exported symbols. [help/PE.md:144-163]()
*   **Class Inheritance Hierarchy**: `Binary` serves as the root class providing fundamental search and reading primitives, which format-specific classes like `PE`, `MSDOS`, `ELF`, and `MACH` inherit from and extend. [help/PE.md:5-9]()

Sources: [help/Binary.md:1-192](), [help/PE.md:1-202]()

---

## 4. Heuristic Terminology and Engine Concepts

Heuristic analysis goes beyond strict static signature matching to evaluate structural anomalies, entropy, and control-flow patterns.

*   **Generic Heuristic Analysis Engine (`__GenericHeuristicAnalysis_By_DosX`)**: An advanced multi-pass PE heuristic engine authored by DosX that detects obfuscation, packers, anti-debugging, and virtualized code. [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:26-38](), [README.md:36-38]()
*   **`logType`**: An enumeration dictionary defining log verbosity levels within heuristic modules (`warning: -2`, `about: -1`, `nothing: 0`, `any: 1`, `net: 2`, `emulation: 3`). [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:99-106]()
*   **`heurLabel`**: The standard string prefix (`"HEUR"`) used to classify probabilistic heuristic detections versus exact signature matches. [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:107]()
*   **Anti-Analysis**: Defensive techniques (anti-debugging, anti-dumping, VM detection) identified via static heuristic pattern matching in managed and native code. [README.md:67-76]()

Sources: [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg:95-107](), [README.md:34-76]()

---

## 5. Build System, Tooling, and Environment Concepts

The DiE project is structured around cross-platform compilation targets, command-line interfaces, and signature compilation pipelines.

*   **DIEC**: The headless Command-Line Interface (CLI) version of Detect It Easy, used for automated batch file scanning and integration scripts. [README.md:8]()
*   **DIEL**: The lightweight GUI version optimized for rapid scanning.
*   **DB Database (`db/`, `db_extra`, `db_custom`)**: The repository layout containing `.sg` signature and script files processed by the detection engine. [changelog.txt:39]()
*   **Build Toolchains**: Support across CMake, Autotools, qmake, and platform-specific shell scripts (`build_dpkg.sh`, `build_mac.sh`, `build_win32.bat`). [docs/BUILD.md:39-216]()

Sources: [README.md:8](), [changelog.txt:39](), [docs/BUILD.md:1-288]()