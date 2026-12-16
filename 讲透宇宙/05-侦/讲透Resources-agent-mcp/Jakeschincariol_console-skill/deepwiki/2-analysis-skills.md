<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 2 Analysis Skills · fetched 2026-11-16 -->

# Analysis Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-reverse/SKILL.md](console-reverse/SKILL.md)
- [console-tester/SKILL.md](console-tester/SKILL.md)

</details>



The purpose of this section is to provide a high-level overview of the analysis skills in `console-skill`, which are responsible for inspecting the original PlayStation 2 game disc, reverse engineering its executable structure, running binaries under controlled environments, triaging runtime crashes, and managing backend stubs and syscall layers. 

For full technical details, consult the respective child pages:
- [console-reverse: ISO, ELF and State](#2.1)
- [console-tester: Run, Triage and A/B Diff](#2.2)
- [console-backend: Stubs, Syscalls and Runtime Layers](#2.3)

```mermaid
graph TD
    UserQuery["User Natural Language Query"] --> ReverseIntent["Port Setup & Reverse Engineering"]
    UserQuery --> TesterIntent["Execution, Soak, & Triage"]
    UserQuery --> BackendIntent["Syscalls & Runtime Stubs"]

    ReverseIntent --> StatePy["state.py"]
    ReverseIntent --> IsoPy["iso.py"]
    ReverseIntent --> ElfPy["elf.py"]

    TesterIntent --> RunPy["run.py"]
    TesterIntent --> TriagePy["triage.py"]
    TesterIntent --> AbDiffPy["abdiff.py"]

    BackendIntent --> StubsPy["stubs.py"]
    BackendIntent --> RuntimeLayer["ps2xRuntime / ps2xIOP"]

    subcode1["console-reverse/SKILL.md"]
    subcode2["console-tester/SKILL.md"]
```
Sources: `console-reverse/SKILL.md:30-42](), `[console-tester/SKILL.md:31-44]()

---

## 2.1 console-reverse: ISO, ELF and State

The `console-reverse` skill serves as the entry point for every porting session, converting user-owned disc images into structured recompiler projects [console-reverse/SKILL.md:4-21](). It maintains persistent workspace state in `console/STATE.md` and generates functional maps required by `ran-j/PS2Recomp` [console-reverse/SKILL.md:18-21]().

Key python tools managed by this skill include:
- `iso.py`: Inspects, extracts, and parses ISO 9660 disc images and raw 2352-byte dumps without reading them entirely into memory [console-reverse/SKILL.md:6-36]().
- `elf.py`: Inspects executable segments, calculates CRC-32 and PCSX2 CRCs, identifies IRX modules, and generates initial TOML configuration bindings [console-reverse/SKILL.md:7-38]().
- `state.py`: Initializes session state, tracks porting phases (`PHASE_SETUP` through `PHASE_IO_MENUS`), records build configurations, and logs strikes and crashes [console-reverse/SKILL.md:8-41]().

For details, see [console-reverse: ISO, ELF and State](#2.1).

```mermaid
graph TD
    ISO["Disc Image .iso / .bin"] -->|iso.py extract| DiscDir["console/disc/"]
    DiscDir -->|elf.py info| BootELF["Boot ELF Executable"]
    BootELF -->|elf.py toml| TOML["console/<serial>.toml"]
    TOML --> Recomp["PS2Recomp Engine"]
    StatePy["state.py"] --> StateMD["console/STATE.md"]
```
Sources: `console-reverse/SKILL.md:30-60]()

---

## 2.2 console-tester: Run, Triage and A/B Diff

The `console-tester` skill handles iterative execution, log parsing, crash ranking, and regression verification [console-tester/SKILL.md:3-12](). It ensures that every build runs under strict timeouts, prevents runaway processes, and categorizes failure states [console-tester/SKILL.md:18-24]().

Key utilities provided:
- `run.py`: Executes `ps2EntryRunner` with strict time limits, manages process trees, feeds scripted controller inputs, and archives logs in `console/runs/` [console-tester/SKILL.md:5-37]().
- `triage.py`: Parses runtime logs, clusters fatal errors by program counter (`PC`), queries Ghidra CSV symbol maps (`console/functions.csv`), and routes bugs to their respective skill owners [console-tester/SKILL.md:8-41]().
- `abdiff.py`: Performs register and memory divergence comparisons between PCSX2 dumps and the native port [console-tester/SKILL.md:9-43]().

For details, see [console-tester: Run, Triage and A/B Diff](#2.2).

```mermaid
graph TD
    RunPy["run.py boot/soak"] -->|Executes ELF| Runtime["ps2EntryRunner"]
    Runtime -->|Outputs Stdout/Stderr| LogFile["console/runs/latest.log"]
    LogFile --> TriagePy["triage.py scan"]
    TriagePy --> CSVMap["console/functions.csv"]
    CSVMap --> RankedBugs["Ranked Fix List & Owner Skill"]
    AbDiffPy["abdiff.py regs/mem"] --> PCSX2Comp["PCSX2 vs Port Divergence"]
```
Sources: `console-tester/SKILL.md:31-44]()

---

## 2.3 console-backend: Stubs, Syscalls and Runtime Layers

The `console-backend` skill bridges the gap between recompiled game code and native execution through runtime wrappers, IOP emulation layers, system call bindings, and stub management. When recompiled games invoke missing or unresolved functions, this skill provides the infrastructure to map, stub, or implement the required behavior.

Key capabilities include:
- `stubs.py`: Scans for missing bindings, manages stub generation, and registers syscall handlers.
- `ps2xRuntime` & `ps2xIOP`: Layering structures handling Emotion Engine (EE) execution environment and Input/Output Processor communication.
- TOML Bindings & Triage Stubs: Maps memory regions and hooks unhandled routines to prevent execution faults.

For details, see [console-backend: Stubs, Syscalls and Runtime Layers](#2.3).

```mermaid
graph TD
    RecompiledCode["Recompiled C++ Code"] --> SyscallLayer["ps2xRuntime / Syscall Handlers"]
    SyscallLayer --> StubsPy["stubs.py scan & handlers"]
    StubsPy --> IOPLayer["ps2xIOP Module Layer"]
    IOPLayer --> NativeBackend["Native OS System APIs"]
```
Sources: `console-reverse/SKILL.md:7-12](), `console-tester/SKILL.md:8-12]()

---

