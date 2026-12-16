<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Detection and Identification Tools · fetched 2026-11-16 -->

# Detection and Identification Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the tools listed in the `awesome-executable-packing` repository that are specifically used to **detect whether an executable is packed** and/or **identify which packer was used**. Tools are drawn from the `:wrench: Tools` section of [README.md:714-834]().

This page does not cover:
- Tools primarily designed to unpack executables (see page [1.5.2]())
- General binary analysis and instrumentation frameworks (see page [1.5.3]())
- YARA rule generators (see page [1.5.3]())

---

## Detection Approaches

Detection tools generally operate on one or more of the following strategies:

| Approach | Description | Typical Signal |
|---|---|---|
| **Signature-based** | Matches byte patterns or metadata against a database of known packer signatures | Entry-point bytes, section names, import table patterns |
| **Entropy-based** | Measures randomness in file sections; high entropy suggests compression or encryption | Shannon entropy of `.text`, entry section, or whole file |
| **Structural heuristic** | Inspects PE/ELF header fields for anomalous values | Mismatched section sizes, unusual entry point offset |
| **Capability-based** | Identifies behaviors or code patterns associated with packing stubs | API call patterns, self-modification indicators |
| **ML-based** | Classifies executables using models trained on labeled packed/unpacked samples | Feature vectors derived from headers, sections, or byte n-grams |
| **Dynamic** | Monitors execution to detect packing stubs at runtime | Memory write patterns, OEP detection after stub execution |

---

## Tool Inventory

The following table covers all detection and identification tools catalogued in [README.md:714-834]().

| Tool | Format(s) Supported | Primary Approach | Notes |
|---|---|---|---|
| `APKiD` | APK (Android) | Signature-based | PEiD equivalent for Android; detects packers, protectors, obfuscators |
| `Bintropy` | PE, ELF, others | Entropy-based | Estimates likelihood of compressed/encrypted bytes |
| `Capa` | PE, ELF, .NET | Capability-based | Identifies capabilities via MITRE ATT&CK–aligned rules |
| `ChkEXE` | EXE, COM (DOS) | Signature-based | Identifies DOS-era packers, crypters, and protectors |
| `DIE` (Detect It Easy) | PE, ELF, Mach-O, others | Signature + heuristic | Broad format support; extensible via scripts |
| `EXEInfo-PE` | PE | Signature-based | Fast detector for PE files |
| `ExeScan` | EXE, COM | Signature-based | Detects protectors, packers, converters, and compilers |
| `GetTyp` | DOS executables | Signature-based | String/byte-code–based format detection |
| `Manalyze` | PE | Structural heuristic | Plugin architecture; flags suspicious PE attributes |
| `MRC` (Mandiant Red Curtain) | PE | Heuristic + scoring | Scores suspiciousness based on a criteria set |
| `PackerID` | PE | Signature-based | Fork of `packerid.py`; uses PEiD signature database |
| `PackID` | Multi-platform | Signature-based | Uses the same database syntax as PEiD |
| `PE Detective` | PE | Signature-based | Scans single files or directories; generates reports |
| `PEFrame` | PE | Structural heuristic | Static analysis with anomaly flagging |
| `PEiD` | PE | Signature-based | Original packed executable identifier; widely referenced |
| `PEiD (CLI)` | PE | Signature-based | Python reimplementation; includes signature creation utility |
| `PEiD (yara)` | PE | Signature-based (YARA) | PEiD reimplemented over YARA rules |
| `PEscan` | PE | Structural heuristic | CLI scan of PE construction details |
| `PROTECTiON iD` | PE | Signature-based | Signature scanner for protectors and packers |
| `PyPackerDetect` | PE | Heuristic | Small Python script/library |
| `PyPackerDetect (refactored)` | PE | Heuristic | Full Python package with console entry point |
| `PyPeid` | PE | Signature-based (YARA) | Yet another PEiD implementation via `yara-python` |
| `RDG Packer Detector` | PE | Signature-based | Standalone packer detection tool |
| `REMINDer` | PE | Entropy + structural | Detection based on entry-point section entropy and WRITE attribute |
| `TrID` | Generic | Signature-based | Binary signature–based file type identification |
| `Unpckarc` | PE (DOS/Win32) | Heuristic | Multiple heuristics; legacy tool |

---

## PEiD Ecosystem

PEiD is the most widely referenced detection tool in this list; several independent reimplementations exist. The diagram below maps the tools in the PEiD lineage to their implementations.

**PEiD Tool Lineage**

```mermaid
graph TD
    PEID_ORIG["PEiD (original)\nClosed-source, archived\nSignature .db files"]
    PEID_CLI["PEiD (CLI)\ngithub: dhondta/peid\nPython package + console script\nIncludes signature creation"]
    PEID_YARA["PEiD (yara)\ngithub: K-atc/PEiD\nReplaces .db with YARA rules"]
    PYPEID["PyPeid\ngithub: FFRI/pypeid\nyara-python based\nFFRI implementation"]
    PACKERID["PackerID\ngithub: sooshie/packerid\nFork of packerid.py\nAdditional output formats + disassembly"]
    PACKID["PackID\ngithub: mesaleh/PackiD\nMultiplatform\nSame database syntax as PEiD"]
    SIGDB["PEiD Signature Database\n(.db format)"]
    YARA_RULES["YARA Rules\n(.yar format)"]

    PEID_ORIG --> SIGDB
    PEID_ORIG --> PEID_CLI
    PEID_ORIG --> PEID_YARA
    PEID_ORIG --> PACKERID
    PEID_ORIG --> PACKID
    PEID_CLI --> SIGDB
    PEID_YARA --> YARA_RULES
    PYPEID --> YARA_RULES
    PACKERID --> SIGDB
    PACKID --> SIGDB
```

Sources: [README.md:786-788](), [README.md:772-773]()

---

## Entropy-Based Detection Tools

Entropy-based tools do not require a signature database. They measure the Shannon entropy of file regions to infer whether content has been compressed or encrypted.

**Entropy-Based Tool Architecture**

```mermaid
flowchart LR
    INPUT["Executable File\n(PE / ELF / other)"]

    subgraph BINTROPY["Bintropy\ngithub: dhondta/bintropy"]
        BIN_PARSE["Parse binary segments"]
        BIN_ENTROPY["Compute per-segment entropy"]
        BIN_SCORE["Estimate packed likelihood"]
    end

    subgraph REMINDER["REMINDer\ngithub: packing-box/reminder"]
        REM_EP["Locate entry-point section"]
        REM_ENT["Measure section entropy"]
        REM_WRITE["Check WRITE attribute"]
        REM_DECISION["Packed / Not Packed decision"]
    end

    INPUT --> BINTROPY
    INPUT --> REMINDER
    BIN_PARSE --> BIN_ENTROPY --> BIN_SCORE
    REM_EP --> REM_ENT --> REM_WRITE --> REM_DECISION
```

Sources: [README.md:723](), [README.md:807]()

Key distinctions:
- `Bintropy` computes entropy across all binary segments and produces a probability estimate [README.md:723]().
- `REMINDer` focuses specifically on the **entry-point section** and additionally checks the `WRITE` flag on that section, making it sensitive to self-modifying unpacking stubs [README.md:807]().

---

## Tool Detail: DIE (Detect It Easy)

`DIE` ([README.md:739]()) is one of the most feature-complete identification tools in this list. It supports a broad range of formats beyond PE, including ELF and Mach-O. Detection logic is expressed in embedded scripts, making it extensible without recompiling.

- Repository: `horsicq/DIE-engine`
- Approach: Signature-based with scriptable heuristics
- Formats: PE, ELF, Mach-O, and others
- Comparable to `PEiD` but with broader format coverage and active maintenance [README.md:739-741]().

---

## Tool Detail: APKiD

`APKiD` ([README.md:718]()) applies PEiD-style packer identification to Android APK files. It detects packers, protectors, and obfuscators and is described in the README as *"PEiD for Android."*

- Repository: `rednaga/APKiD`
- Format: APK (Android)
- Approach: Signature-based, targeting DEX-level packing patterns [README.md:718-720]().
- Detects: packers, protectors, obfuscators, and oddities

---

## Tool Detail: Capa

`Capa` ([README.md:727]()) differs from signature-only tools by mapping detected **code capabilities** (rather than raw byte patterns) to the MITRE ATT&CK framework. It supports PE, ELF, and .NET files.

- Repository: `mandiant/capa`
- Formats: PE, ELF, .NET [README.md:727-729]().
- Approach: Rule-driven capability identification
- Output: ATT&CK technique IDs, MBC behaviors, and capability names
- Relevant techniques include `T1027.002` (Software Packing), which is documented in [README.md:82-83]()

---

## Tool Detail: PyPackerDetect

Two versions are listed:

| Entry | Repository | Description |
|---|---|---|
| `PyPackerDetect` | `cylance/PyPackerDetect` | Original small Python script/library |
| `PyPackerDetect (refactored)` | `dhondta/PyPackerDetect` | Full Python package rewrite with console script |

Both are restricted to PE files and use heuristic structural checks rather than a signature database [README.md:801-802]().

---

## Detection Approach Comparison

The diagram below maps detection tools to the detection approach they use, using tool names as listed in the README.

**Tools by Detection Method**

```mermaid
graph TD
    subgraph SIG["Signature-Based"]
        PEID["PEiD"]
        PEID_CLI["PEiD_CLI"]
        PEID_YARA["PEiD_yara"]
        PYPEID["PyPeid"]
        PACKERID["PackerID"]
        PACKID["PackID"]
        DIE["DIE"]
        PROT_ID["PROTECTiON_iD"]
        TRID["TrID"]
        CHKEXE["ChkEXE"]
        EXESCAN["ExeScan"]
        GETTYP["GetTyp"]
        RDG["RDG_Packer_Detector"]
        APKID["APKiD"]
        EXEINFOPE["EXEInfo-PE"]
    end

    subgraph ENT["Entropy-Based"]
        BINTROPY["Bintropy"]
        REMINDER["REMINDer"]
    end

    subgraph HEUR["Structural Heuristic"]
        PYPACKERDETECT["PyPackerDetect"]
        MANALYZE["Manalyze"]
        PESCAN["PEscan"]
        UNPCKARC["Unpckarc"]
        PEFRAME["PEFrame"]
        PE_DETECTIVE["PE_Detective"]
    end

    subgraph CAP["Capability-Based"]
        CAPA["Capa"]
    end

    subgraph SCORE["Scoring / ML"]
        MRC["MRC"]
    end
```

Sources: [README.md:718](), [README.md:723](), [README.md:727](), [README.md:731](), [README.md:739](), [README.md:745-746](), [README.md:749](), [README.md:755](), [README.md:761](), [README.md:762](), [README.md:772-773](), [README.md:780](), [README.md:785-788](), [README.md:791](), [README.md:799](), [README.md:801-803](), [README.md:805](), [README.md:807](), [README.md:820](), [README.md:825]()

---

## Format Coverage

| Format | Covered By |
|---|---|
| PE (Win32/Win64) | PEiD, PEiD (CLI), PEiD (yara), PyPeid, PackerID, PackID, DIE, PROTECTiON iD, EXEInfo-PE, Manalyze, PEscan, PEFrame, PE Detective, Bintropy, REMINDer, PyPackerDetect, MRC, Capa, TrID, RDG Packer Detector |
| ELF | DIE, Capa, Bintropy, TrID |
| Mach-O | DIE, Bintropy, TrID |
| .NET | Capa, PEiD (CLI) |
| APK (Android) | APKiD |
| DOS EXE/COM | ChkEXE, ExeScan, GetTyp, Unpckarc |

Sources: [README.md:714-834]()

---

## Relationship to the Broader Tools Section

Detection and identification tools sit at the beginning of the analysis pipeline. Their output (packed/not packed, packer name) feeds downstream into unpacking tools (see page [1.5.2]()) and analysis frameworks (see page [1.5.3]()).

**Detection Tools in the Analysis Pipeline**

```mermaid
flowchart LR
    EXE["Executable\n(PE / ELF / APK / ...)"]

    subgraph DETECT["Detection and Identification (this page)"]
        SIG_TOOLS["Signature tools\nPEiD, DIE, APKiD, PackerID"]
        ENT_TOOLS["Entropy tools\nBintropy, REMINDer"]
        HEUR_TOOLS["Heuristic tools\nPyPackerDetect, Manalyze"]
        CAP_TOOLS["Capability tools\nCapa"]
    end

    RESULT_PACKED["Verdict: Packed\n+ Packer name (if identified)"]
    RESULT_CLEAN["Verdict: Not Packed"]

    UNPACK["Unpacking Tools\n(see 1.5.2)"]
    ANALYSIS["Analysis Frameworks\n(see 1.5.3)"]

    EXE --> SIG_TOOLS
    EXE --> ENT_TOOLS
    EXE --> HEUR_TOOLS
    EXE --> CAP_TOOLS

    SIG_TOOLS --> RESULT_PACKED
    ENT_TOOLS --> RESULT_PACKED
    HEUR_TOOLS --> RESULT_PACKED
    CAP_TOOLS --> RESULT_PACKED
    SIG_TOOLS --> RESULT_CLEAN
    ENT_TOOLS --> RESULT_CLEAN
    HEUR_TOOLS --> RESULT_CLEAN

    RESULT_PACKED --> UNPACK
    UNPACK --> ANALYSIS
    RESULT_CLEAN --> ANALYSIS
```

Sources: [README.md:714-834]()

---

