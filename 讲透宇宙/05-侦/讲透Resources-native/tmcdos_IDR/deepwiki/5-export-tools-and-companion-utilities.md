<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · page 5 Export Tools and Companion Utilities · fetched 2026-11-16 -->

# Export Tools and Companion Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDCGen.pas](IDCGen.pas)
- [idp2txt/Main.pas](idp2txt/Main.pas)

</details>



The purpose of this page is to provide a high-level overview of IDR's output generators and companion utilities. IDR provides mechanisms to export its internal reconstructed binary metadata into formats that can be consumed by external disassemblers and debuggers (such as IDA Pro), alongside standalone tools like `idp2txt` for converting IDP project state files into readable text representations.

For full technical details, consult the child pages:
- [IDC / Map / Comment Generators](#5.1)
- [idp2txt Utility](#5.2)

---

## 5.1 IDC / Map / Comment Generators

IDR includes capabilities to generate IDA Pro IDC scripts (`IDCGen.pas`), map files, and comments to preserve reconstruction efforts across disassembler environments. The `TIDCGen` class handles the sequential writing of IDC commands—such as defining bytes, words, dwords, arrays, short strings, C-strings, and complex RTTI structures—into output streams [IDCGen.pas:8-77](). It also supports splitting large IDC outputs into smaller part files based on a configurable byte threshold via `TSaveIDCDialog` [IDCGen.pas:79-82]().

For detailed information on script generation routines, split-size configuration, and map/comment exporters, see [IDC / Map / Comment Generators](#5.1).

### Export Generator Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IDA_IDC_Script_Exporter"]
        B["Map_File_Exporter"]
        C["Comment_Exporter"]
    end
    subgraph "CodeEntitySpace"
        D["IDCGen.pas:TIDCGen"]
        E["IDCGen.pas:TSaveIDCDialog"]
        F["IDCGen.pas:OutputProc"]
    end
    A --> D
    A --> E
    C --> F
```
Sources: `IDCGen.pas:8-82`

---

## 5.2 idp2txt Utility

The `idp2txt` companion utility is a standalone Delphi project designed to deserialize and inspect IDR project files (`.idp`) without running the main IDR graphical interface. Centered around `TForm1` in `idp2txt/Main.pas`, the utility provides progress bars and routines like `read_info` to parse stored types, names, RTTI elements, and cross-references, dumping them into textual logs [idp2txt/Main.pas:10-40,189-246]().

For deeper coverage of its form layout, entry point, and build configuration, see [idp2txt Utility](#5.2).

### Companion Utility Dataflow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U["ProjectFileReader"]
        V["TextDumper"]
    end
    subgraph "CodeEntitySpace"
        X["idp2txt/Main.pas:TForm1"]
        Y["idp2txt/Main.pas:read_info"]
        Z["idp2txt/Main.pas:MakeString"]
    end
    U --> X
    V --> Y
    Y --> Z
```
Sources: `idp2txt/Main.pas:10-40`, `idp2txt/Main.pas:189-246`

---

