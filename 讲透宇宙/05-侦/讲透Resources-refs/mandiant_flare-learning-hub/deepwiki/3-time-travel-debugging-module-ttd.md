<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-learning-hub · page 3 Time Travel Debugging Module (/ttd) · fetched 2026-11-16 -->

# Time Travel Debugging Module (/ttd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ttd/README.md](ttd/README.md)

</details>



## Purpose and Scope

The Time Travel Debugging (TTD) module provides an introduction to Microsoft's Time Travel Debugging technology within the context of Windows malware analysis and reverse engineering [README.md:51-62](). Maintained by Josh Stroschein and Jae Young Kim [README.md:52](), this module is hosted via a web-published Google Doc [README.md:51-54]() accompanied by artifact packages, demonstration traces, lab binaries, and automation scripts located in the `/ttd` directory [README.md:56](), [ttd/README.md:1-5](). 

This parent page outlines the core architectural concepts of TTD trace recording and replay, summarizes the demo and lab tracks, and introduces the WinDbg JavaScript automation capabilities. For exhaustive implementation details, see the child pages:
- [TTD Demos and Trace Files](#3.1)
- [Practical TTD Triage Lab Artifacts](#3.2)
- [TTD JavaScript Automation Scripts](#3.3)

Sources: [README.md:51-62](), [ttd/README.md:1-5]()

---

## Core Concepts: WinDbg Trace Recording and Replay

Time Travel Debugging records the execution of a user-mode process to produce a trace file (`.run`), allowing an analyst to execute code both forwards and backwards [README.md:58-60](). Unlike live debugging, which is strictly unidirectional, TTD records memory states, register values, and OS interactions through a transparent virtualization layer [README.md:58-60](). 

Key capabilities emphasized in this module include:
* **Rewind Execution**: Step backwards to pinpoint the exact instruction that corrupted memory or unpacked a payload [README.md:58-60]().
* **Trace Sharing**: Distribute self-contained `.run` files to team members, eliminating environmental discrepancies between analysis setups [README.md:60]().
* **Debugger Data Model and LINQ Queries**: Query the execution history programmatically using WinDbg's data model objects (`TTD.Memory`, `TTD.Calls`) to instantly locate module loads, API resolutions, and injection events [README.md:60]().

```mermaid
graph TD
    sub5["UserModeProcess"] -->|Recording| sub6["TraceFileRun"]
    sub6 -->|ReplayAndAnalysis| sub7["WinDbgDataModel"]
    sub7 -->|Querying| sub8["LINQAndJavaScriptAutomation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level flow from process execution recording to WinDbg data model queries.*

Sources: [README.md:58-60]()

---

## Module Layout and Artifact Organization

The `/ttd` module directory houses all local demonstration binaries, trace archives, lab files, and triage scripts [ttd/README.md:1-5](). Password-protected archives across the repository use the standard password `flare` [README.md:21](), [ttd/README.md:2]().

```mermaid
graph TD
    Root["/ttd"] --> Demos["Demos/"]
    Root --> Labs["Labs/"]
    Demos --> Lab01["lab01_01.zip"]
    Demos --> ExtHost["ttd_prochollow.zip (Google Drive)"]
    Labs --> LabFiles["Practical TTD Triage Lab Artifacts"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Directory layout and artifact organization within the `/ttd` module.*

Sources: [README.md:21](), [ttd/README.md:1-5]()

---

## TTD Demos and Trace Files

The demo track introduces analysts to basic trace navigation and advanced multi-stage malware scenarios. Artifacts include local demonstration packages like `lab01_01.zip` and externally hosted traces such as `ttd_prochollow.zip`, which captures a .NET dropper performing process hollowing [ttd/README.md:3-4]().

For detailed walkthroughs, trace consumption methods, and analysis steps, see [TTD Demos and Trace Files](#3.1).

Sources: [ttd/README.md:3-4]()

---

## Practical TTD Triage Lab Artifacts

The practical lab track equips analysts to handle real-world triage scenarios using TTD. Supporting artifacts in the `Labs/` directory include packed binaries, raw shellcode payloads like `popcalc.raw32`, string obfuscation samples (`encStrings.zip`), and FakeNet-NG HTTP listener capture configurations [ttd/README.md:5]().

For comprehensive lab instructions, artifact breakdowns, and solutions, see [Practical TTD Triage Lab Artifacts](#3.2).

Sources: [ttd/README.md:5]()

---

## TTD JavaScript Automation Scripts

WinDbg supports JavaScript providers that enable automation of repetitive debugging tasks, state extraction, and trace parsing. Within the FLARE Learning Hub, JavaScript utilities leverage objects such as `TTD.Memory` and `TTD.Calls` to automate string decryption recovery and dynamic API resolution discovery.

```mermaid
graph TD
    sub1["WinDbgJavaScriptProvider"] --> sub2["decryptService.js"]
    sub1 --> sub3["getDynResolutions.js"]
    sub2 --> sub4["TTD.Memory"]
    sub3 --> sub5["TTD.Calls"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: WinDbg JavaScript provider integration with TTD automation scripts and data model APIs.*

For detailed implementation walkthroughs of individual automation scripts, see [TTD JavaScript Automation Scripts](#3.3), including:
- [decryptString.js — Recovering Decrypted Strings](#3.3.1)
- [getDynResolutions.js — Dynamic API Resolution Discovery](#3.3.2)

Sources: [README.md:60](), [ttd/README.md:2-5]()

---

