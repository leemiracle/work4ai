<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 6 Version History · fetched 2026-11-16 -->

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)

</details>



This page summarizes the development history of ME Analyzer as recorded in `Changelog.txt`. It covers software (`MEA.py`) releases, database (`MEA.dat`) revisions, and the firmware families added at each stage. For a description of what each command-line flag does today, see page [3.1](#3.1). For a description of the database format itself, see page [2](#2).

---

## Versioning Scheme

ME Analyzer maintains two independent version tracks that advance separately and are both recorded in `Changelog.txt`.

**Versioning: Two-Track System**

```mermaid
graph LR
    CL["Changelog.txt"]

    CL --> RTrack["Database Revisions\n rNNN format\n e.g. r376"]
    CL --> VTrack["Script Versions\n vMAJOR.MINOR.PATCH format\n e.g. v1.309.0"]

    RTrack --> MEAdat["MEA.dat\nFirmware signature database\nRevision tag on line 2"]
    VTrack --> MEApy["MEA.py\nMain analysis script\nVersion string embedded in script"]
```

Sources: [Changelog.txt:1-10](), [MEA.dat:1-2]()

| Track | Format | What changes | File modified |
|---|---|---|---|
| Database revision | `rNNN` | New firmware signature entries added to the database | `MEA.dat` |
| Script version | `vMAJOR.MINOR.PATCH` | Feature additions, bug fixes, or behavioral changes in the analysis engine | `MEA.py` |

A single `Changelog.txt` block may contain only a database revision, only a script version, or both. The current state is:

- **Database**: `r376` (2025-12-22)
- **Script**: `v1.309.0`

The `MEA.dat` header records the revision and date directly: [MEA.dat:1-2]()

```
*** ME Analyzer Engine Firmware Repository Database ***
*** Revision r376 (2025-12-22 , 17:33) ***
```

---

## Changelog Entry Structure

Each changelog block follows a consistent pattern: the revision or version identifier appears on its own line, followed by the items that changed.

**Changelog Entry Format**

```mermaid
flowchart TD
    Rev["r376\n(database revision block)"]
    Ver["v1.309.0\n(script version block)"]

    Rev --> FW1["New firmware identity entries\ne.g. CSME 15.0.55.2751_CON_H_B_PRD_EXTR"]
    Rev --> FW2["Additional firmware entries..."]

    Ver --> Feat["Feature additions\ne.g. Added CSME Chrome(book) SKU detection"]
    Ver --> Fix["Bug fixes\ne.g. Fixed FTPR detection with MFTP present"]
```

Sources: [Changelog.txt:1-11]()

Database revision entries name firmware using the same key format stored in `MEA.dat`: `<family> <version>_<SKU>_<platform>_<stepping>_<interface>_<release>_<type>`. Script version entries use plain-English descriptions of code changes.

---

## Major Script Version History

The table below lists every distinct `vX.Y.Z` version visible in `Changelog.txt`, from newest to oldest, with the principal changes.

| Version | Paired DB revision(s) | Key changes |
|---|---|---|
| **v1.309.0** | r376–r375 | Added CSME Chromebook (`CHR`) SKU detection; fixed FTPR detection when MFTP is present |
| **v1.307.0** | r346 | Fixed custom output directory unpacking paths (#54); fixed unexpected empty JSON files and unexpected pauses during unpacking |
| **v1.304.5** | r343 | Improved unknown `UTOK > UTFL` value handling |
| **v1.304.4** | r339 | Added error messages for unsupported CSE/GSC IUP; adjusted CSME 16.x and CSSPS 6.x to unsupported; adjusted CSME 15.20 and GSC DG2 to unsupported; fixed CSE IUP variant detection (CNP and WTL); fixed crash when parsing unknown MFS hashes |
| **v1.300.0** | r337 | Re-written parsable JSON output (`-json`) for all operations; added `-out` flag for output directory; added `-dcm` flag to disable automatic copy on messages; improved HTML output (`-html`); added `PLTable >= v1.1.0` as required dependency |
| **v1.283.3** | — | Updated help screen year and frozen status |
| **v1.283.2** | r303 | Fixed CSSPS 6 TA Chipset & Stepping detection |
| **v1.283.1** | r303 | Improved error messages for unsupported new firmware |
| **v1.283.0** | r298 | Added partial RSA signature hash at firmware names; added error message for unsupported new firmware |
| **v1.282.0** | r296 | Added CSE Extensions 37 & 55 detection |
| **v1.281.0** | r294 | Removed (CS)ME Partial Firmware Update support |
| **v1.280.0** | r293 | Removed (CS)ME/TXE/SPS Latest version status |
| **v1.279.0** | r292 | Removed CSE/GSC IUP Latest version status |
| **v1.278.0** | r290 | Added basic support for CSSPS 5 (IDV) firmware; improved CSTXE initialized File System (AFS) analysis; removed all CSE/GSC & stitched IUP compatibility checks |
| **v1.274.0** | r277 | Fixed CSE detection when IE is present; fixed PHY ADP N PRE Variant detection |
| **v1.273.1** | r276 | Fixed bad (CS)SPS EXTR RSA Signature detection |
| **v1.273.0** | r276 | Improved bad (CS)SPS EXTR RSA Signature detection |
| **v1.272.0** | r274 | Applied regex improvements (#32) |
| **v1.271.0** | r272 | Added GSC DG2 OROM IUP support |
| **v1.270.0** | r270 | Added GSC DG2 proper firmware detection; improved GSC DG1 firmware SKU detection; improved GSC IUP (PMC, PHY) analysis |
| **v1.260.0** | r268 | Added `-duc` flag to disable automatic update check; improved CSME 12+ firmware SKU Type detection; improved CSME 15.0 LP firmware naming format; improved CSME 16 FWUpdate Support detection |
| **v1.255.0** | r266 | Improved CSME 16 FWUpdate Support detection; improved CSE Update Firmware Type detection; improved duplicate firmware name detection |
| **v1.254.0** | r264 | Improved CSE & GSC File System analysis |
| **v1.253.0** | r262 | Improved CSE, GSC & IUP Manifest analysis; improved PHY CMP P IUP Release detection |
| **v1.250.0** | r260 | Added support for CSSPS 6 (EBG) firmware; improved CSSPS 4 Ignition firmware support; improved handling of known bad CSE hashes |
| **v1.242.0** | r259 | Improved CSE Layout Table size detection |
| **v1.241.0** | r258 | Improved CSME Partial Firmware Update detection; improved encoding support for Windows/Linux/Mac |
| **v1.240.0** | r257 | Added initial support for future CSE platforms; added multiple same-type CSE/GSC IUPs detection; improved CSE/GSC main Manifest detection; fixed CSE/GSC PHY IUP Engineering Release detection; fixed CSE/GSC Intel Configuration FS module parsing |
| **v1.230.0** | r256 | Added CSME >= 15.0.35 firmware detection; added GSC DG2 initial firmware detection; improved CSE Release (PRD/PRE) detection; improved duplicate firmware name detection |
| **v1.221.0** | r255 | Improved PHY N TGP C IUP detection |
| **v1.220.0** | r252 | Added automatic check for MEA & DB updates |
| **v1.212.0** | r251 | Improved support for future platforms |
| **v1.210.2** | r249 | Improved uncharted `$FPT` partition detection; improved duplicate firmware name separation |
| **v1.210.0** | r248 | Added CSME 14.5 (CMP-V) Initialized VFS support; improved ignoring of unimportant/expected errors |
| **v1.207.0** | r246 | Improved CSE EFS File System analysis; improved CSE Module Huffman detection |
| **v1.206.4** | r245 | Improved CSME 14.x Latest detection |

Sources: [Changelog.txt:1-1500]()

---

## Command-Line Flag Introduction Timeline

Several flags were introduced in specific versions. This diagram maps version milestones to the flags or behaviors they introduced in `MEA.py`.

**Script Feature Additions Mapped to Flags and Code**

```mermaid
timeline
    title "Major Flag and Feature Additions by Script Version"
    section "v1.220.0"
        "Automatic update check" : "Enabled by default, disabled with -duc"
    section "v1.260.0"
        "-duc flag" : "Disable automatic update check"
    section "v1.300.0"
        "-out flag" : "Set output directory"
        "-dcm flag" : "Disable file copy on messages"
        "-json flag" : "Re-written parsable JSON output"
        "-html flag" : "Improved HTML output"
    section "v1.307.0"
        "Unpacking path fix" : "Custom -out + -unp86 interaction corrected"
```

Sources: [Changelog.txt:244-248](), [Changelog.txt:319-326](), [Changelog.txt:1153-1160](), [Changelog.txt:1419-1422]()

---

## Firmware Family Support Milestones

The following table documents when support for each major firmware family was first added or significantly extended. The database revision (`rNNN`) indicates when the first entries for that family appeared in `MEA.dat`; the script version (`vX.Y.Z`) indicates when `MEA.py` gained parsing logic for it.

**Firmware Family Support Introduction**

```mermaid
flowchart LR
    subgraph "Engine Firmware"
        CSME["CSME\nv2–v15\npresent from initial versions"]
        CSME15_35["CSME >= 15.0.35\nv1.230.0 / r256"]
        CSME16["CSME 16.x\nfirst entries: r263"]
        CSME15_40["CSME 15.40 SVR\nfirst entries: r250"]
        CSMEChr["CSME CHR (Chromebook)\nv1.309.0 / r375"]
    end

    subgraph "Server Firmware"
        CSSPS4["CSSPS 4 (BA/HA/PU)\npresent from initial versions"]
        CSSPS4WH["CSSPS 4.4 WH (Ignition)\nv1.250.0 / r260"]
        CSSPS5["CSSPS 5 IDV\nv1.278.0 / r290"]
        CSSPS6["CSSPS 6 EBG (TA)\nv1.250.0 / r260"]
    end

    subgraph "Graphics Firmware"
        GSCDG1["GSC DG1\nfirst entries: r270"]
        GSCDG2["GSC DG2 initial\nv1.230.0 / r257"]
        GSCDG2_proper["GSC DG2 proper\nv1.270.0 / r270"]
        GSCOROM["GSC DG2 OROM IUP\nv1.271.0 / r272"]
    end
```

Sources: [Changelog.txt:1116-1120](), [Changelog.txt:894-898](), [Changelog.txt:1305-1310](), [Changelog.txt:1372-1376](), [Changelog.txt:7-11]()

| Firmware Family | First detected version | Script version | Notes |
|---|---|---|---|
| CSME (all) | Earlier than visible log | — | Foundational to the tool |
| CSME 15.40 SVR | r250 | — | SoC variant for server |
| CSME 15.0.35+ | r256 | v1.230.0 | Explicit version range check added |
| CSME 16.x | r263 | — | Detection coverage added incrementally |
| CSME CHR (Chromebook) | r375 | v1.309.0 | New SKU type |
| CSSPS 4 (BA/HA/PU/SLM) | Earlier than visible log | — | Foundational |
| CSSPS 4.4 WH (Ignition) | r260 | v1.250.0 | Ignition firmware sub-variant |
| CSSPS 5 IDV | r290 | v1.278.0 | Basic support added |
| CSSPS 6 EBG (TA) | r260 | v1.250.0 | New generation |
| GSC DG1 | r270 | v1.270.0 | SKU detection improved |
| GSC DG2 (initial) | r257 | v1.230.0 | Basic detection only |
| GSC DG2 (full) | r270 | v1.270.0 | Proper detection logic |
| GSC DG2 OROM IUP | r272 | v1.271.0 | New IUP subtype |
| CSME 14.5 CMP-V VFS | r248 | v1.210.0 | Initialized VFS parsing |

Sources: [Changelog.txt:1372-1379](), [Changelog.txt:1116-1120](), [Changelog.txt:1305-1308](), [Changelog.txt:894-898](), [Changelog.txt:7-11]()

---

## Notable Removals

Some features were explicitly removed as the tool matured.

| Script version | Item removed | Reason stated |
|---|---|---|
| v1.280.0 | (CS)ME/TXE/SPS Latest version status display | — |
| v1.279.0 | CSE/GSC IUP Latest version status | — |
| v1.281.0 | (CS)ME Partial Firmware Update support | — |

Sources: [Changelog.txt:838-842](), [Changelog.txt:860-862](), [Changelog.txt:872-874]()

---

## Database Revision Volume

The `MEA.dat` database grows via database revision blocks in `Changelog.txt`. Each revision may add anywhere from one to over thirty firmware entries. The current database header confirms the most recent revision:

```
*** Revision r376 (2025-12-22 , 17:33) ***
```

The naming format for every entry in `MEA.dat` follows a fixed schema:

```
<version>_<SKU>_<platform>_<stepping>_<interface>_<release>_<type>_<RSA_hash>
```

For example:
```
15.0.55.2751_CON_H_B_PRD_EXTR_6CCBF45F1605982D...
```

Each revision block in `Changelog.txt` lists additions by the same prefix format, associating them with their firmware family label (`CSME`, `CSSPS`, `GSC`, `PMC`, `PCHC`, `PHY`, `OROM`, `ME`, `TXE`, `SPS`).

**Database Entry Key Components**

```mermaid
graph LR
    Key["MEA.dat entry key\n15.0.55.2751_CON_H_B_PRD_EXTR_6CCB..."]

    Key --> V["Version\n15.0.55.2751"]
    Key --> SKU["SKU\nCON = Consumer\nCOR = Corporate\nSLM = Slim\nCHR = Chromebook\nSVR = Server"]
    Key --> Plat["Platform\nH = Desktop-H\nLP = Low Power\nN = Netbook\nV = CMP-V"]
    Key --> Step["Stepping\nA / B / BA / C / D"]
    Key --> Rel["Release\nPRD = Production\nPRE = Pre-Production"]
    Key --> Type["Type\nEXTR = Extracted\nRGN = Region\nUPD = Update"]
    Key --> Hash["RSA Sig hash\nhex string suffix"]
```

Sources: [MEA.dat:6-25](), [Changelog.txt:1-6]()

---

## Recent Database Revisions (r350–r376)

The following is a condensed view of the most recent database revision blocks, showing which firmware families received new entries.

| Revision | Firmware families updated |
|---|---|
| r376 | CSME 15.0.55, CSME 12.1.1, CSME 11.8.98 |
| r375 | CSME 15.0.23/10/14/13.50/12.1 (CHR SKU) |
| r374 | CSME 15.40.37, CSME 11.22/12.98, CSME 11.8.97 |
| r373 | CSME 12.0.97, CSME 11.8.98, PMC CNP |
| r372 | CSME 13.0.72, CSSPS 05.01.05, CSSPS 04.01.05 |
| r371 | CSME 15.0.52, CSME 14.5.57, CSME 13.50.32, CSME 12.0.97 |
| r370 | CSME 11.8.98 |
| r369 | CSME 15.0.52 LP |
| r368 | CSME 15.0.52 H, CSME 14.1.77, CSME 12.0.97 |
| r367 | CSME 11.8.98 |
| r366 | CSME 14.1.77 LP |
| r365 | CSME 11.8.97, ME 4.1.3 |
| r364 | CSSPS 04.01.05 |
| r363 | CSME 15.40.35, CSSPS 04.01.05/04.00.05 |
| r362 | CSSPS 05.01.05 |
| r361 | CSME 13.50.30 |
| r360 | CSME 14.1.60, CSME 14.0.32, CSME 13.0.70, CSME 12.0.68/6 |
| r359 | CSME 15.0.50, CSME 14.5.55, CSME 14.1.75, CSME 12.0.96, CSME 11.x, CSTXE 4.0.55 |
| r358 | CSME 15.0.50 LP, CSME 14.1.75 LP |
| r357 | CSME 15.0.50 H, CSME 12.0.96 |
| r356 | CSME 13.0.69, CSME 12.0.96 |
| r355 | CSME 15.40.34, CSTXE 4.0.52 |
| r354 | CSME 11.8.96 |
| r353 | CSME 14.1.74 SLM |
| r352 | CSME 15.0.35 LP, CSME 13.0.69 SLM, CSME 12.0.95, CSTXE 3.1.93 |
| r351 | CSME 14.1.74 LP, CSME 12.0.95, CSME 11.8.96 |
| r350 | CSME 15.0.49, CSME 14.5.54, CSME 13.50.29, CSME 12.0.95, CSME 11.22/12.96, PMC TGP |

Sources: [Changelog.txt:1-204]()

---

