<!-- source: DeepWiki mcp.deepwiki.com · repo songshikang0111/awesome-REA-cases · page 3 Category Indexes · fetched 2026-11-16 -->

# Category Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/algorithms.md](categories/algorithms.md)
- [categories/apps.md](categories/apps.md)
- [categories/en/algorithms.md](categories/en/algorithms.md)
- [categories/en/apps.md](categories/en/apps.md)
- [categories/en/games.md](categories/en/games.md)
- [categories/en/hardware.md](categories/en/hardware.md)
- [categories/games.md](categories/games.md)
- [categories/hardware.md](categories/hardware.md)

</details>



This page provides a high-level overview of the four domain verticals used to structure the curated reverse-engineering cases in `awesome-REA-cases`. The repository organizes records into discrete category index files (`categories/*.md` and `categories/en/*.md`) that map natural-language case descriptions to structured metadata and code entities. 

For detailed case lists and deep-dive technical breakdowns within each vertical, refer to the child pages linked below.

Sources: `categories/games.md:1-3`, `categories/hardware.md:1-3`, `categories/apps.md:1-3`, `categories/algorithms.md:1-3`

---

## 3.1. Games and Preservation

For details, see [Games and Preservation](#3.1) (Child Page).

The **Games and Preservation** vertical aggregates cases related to binary decompilation, static recompilation, matching decompilation, and native porting of classic or proprietary video games. Documented toolchains include Ghidra, IDA Pro, custom static recompilers (such as Xbox `XBE Recomp`), and AI-assisted harness pipelines (`scripts/build.py`, `data/cases.json`). Representative cases involve architectures from 6502/Z80 retro systems to modern console titles (`cases/en/games.md`).

```mermaid
graph TD;
  "NL_GameReport"["NaturalLanguageGameReport"] --> "BuildScript[scripts/build.py]"
  "BuildScript" --> "JsonRecord[data/cases.json]"
  "JsonRecord" --> "GamesCategory[categories/games.md]"
  "GamesCategory" --> "DecompModule[DecompilationEngine]"
  "DecompModule" --> "RecompTarget[StaticRecompilationTarget]"
```
Sources: `categories/games.md:5-25`, `categories/en/games.md:5-15`

---

## 3.2. Hardware and Interoperability

For details, see [Hardware and Interoperability](#3.2) (Child Page).

The **Hardware and Interoperability** vertical covers firmware dumping and flashing, Bluetooth Low Energy (BLE), USB-HID, and Controller Area Network (CAN) protocol reversing. Target domains include e-readers, smart TVs, automotive Electronic Control Units (ECUs), routers, and IoT appliances (`categories/hardware.md`). Cases track how LLMs and agent harnesses assist with schematic bring-up, sensor library debugging, and proprietary API investigations (`categories/en/hardware.md`).

```mermaid
graph TD;
  "NL_HardwareReport"["NaturalLanguageHardwareReport"] --> "Validator[scripts/build.py:validate]"
  "Validator" --> "HardwareIndex[categories/hardware.md]"
  "HardwareIndex" --> "FirmwareModule[FirmwareDumpingUtility]"
  "FirmwareIndex" --> "ProtocolModule[CAN_BLE_USB_Analyzer]"
```
Sources: `categories/hardware.md:5-30`, `categories/en/hardware.md:5-20`

---

## 3.3. Applications and Clients

For details, see [Applications and Clients](#3.3) (Child Page).

The **Applications and Clients** vertical documents desktop and mobile client rebuilds, clean-room reimplementations, static decoy removal (`BLA` static de-blinding CLI/MCP tools), driver analysis, and SaaS protocol reverse engineering (`categories/apps.md`). Cases highlight automated workflows utilizing Ghidra/IDA MCP bridges, compiler oracles, and test-driven code reconstruction (`categories/en/apps.md`).

Sources: `categories/apps.md:5-30`, `categories/en/apps.md:5-20`

---

## 3.4. Algorithms and Feature Recovery

For details, see [Algorithms and Feature Recovery](#3.4) (Child Page).

The **Algorithms and Feature Recovery** vertical focuses on algorithmic benchmarks (`CREBench`, `ProgramBench`, `MalwareBench`), constant fingerprinting, prompt reconstruction, and trading-rule extraction (`categories/algorithms.md`). Cases explore semantic feature extraction, neural network interpretability studies, and automated vulnerability recovery benchmarks (`categories/en/algorithms.md`).

Sources: `categories/algorithms.md:5-30`, `categories/en/algorithms.md:5-20`

---

