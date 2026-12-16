<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · page 5 Game Ports and Title Projects · fetched 2026-11-16 -->

# Game Ports and Title Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puyo/game.toml](puyo/game.toml)
- [puyo/puyo_spec.c](puyo/puyo_spec.c)
- [puyo/puyo_tcp_fuzz.ps1](puyo/puyo_tcp_fuzz.ps1)
- [recompiler/src/tomlc99.VENDORED.txt](recompiler/src/tomlc99.VENDORED.txt)
- [rka/game.toml](rka/game.toml)
- [rka/rka_executed_pcs_12000.txt](rka/rka_executed_pcs_12000.txt)
- [rka/rka_funcs.txt](rka/rka_funcs.txt)
- [rka/rka_spec.c](rka/rka_spec.c)
- [sonicthehedgehog/game.toml](sonicthehedgehog/game.toml)
- [sonicthehedgehog/sonic1.disasm_jumptables.toml](sonicthehedgehog/sonic1.disasm_jumptables.toml)
- [tests/tools/gen_disasm_jumptables.py](tests/tools/gen_disasm_jumptables.py)
- [tests/tools/rederive_extras.py](tests/tools/rederive_extras.py)

</details>



## Purpose and Scope

The `segagenesisrecomp` codebase organizes game-specific metadata, discovery seeds, RAM layouts, and runtime bindings into dedicated per-title directories: `sonicthehedgehog`, `rka` (Rocket Knight Adventures), and `puyo` (Puyo Puyo). Each title project supplies a `game.toml` configuration file, a `GameSpec` C implementation (`_spec.c`), and title-specific assets or tooling scripts that bridge static recompiler requirements with native runtime execution.

```mermaid
graph TD
    sub5[""TitleProjects""] -->|"Sonic"| s1[""sonicthehedgehog/game.toml""]
    sub5 -->|"RKA"| rka[""rka/game.toml""]
    sub5 -->|"Puyo"| puyo[""puyo/game.toml""]
    
    s1 -->|"Metadata & Seeds"| gen[""GenesisRecomp""]
    rka -->|"Heuristics & Floor"| gen
    puyo -->|"Auto-Walk & Extras"| gen
    
    rka -->|"Spec"| rkasp[""rka/rka_spec.c""]
    puyo -->|"Spec"| puyosp[""puyo/puyo_spec.c""]
    
    rkasp -->|"GameSpec"| run[""runner/game_spec.h""]
    puyosp -->|"GameSpec"| run
```
*Sources: [`sonicthehedgehog/game.toml:1-21`](), [`rka/game.toml:1-24`](), [`puyo/game.toml:1-17`](), [`rka/rka_spec.c:35-53`](), [`puyo/puyo_spec.c:33-46`]()*

---

## 5.1 Sonic the Hedgehog Port

For detailed coverage of the Sonic 1 specification, symbol annotations, jump tables, disassembly provenance, and Ghidra integration, see [Sonic the Hedgehog Port](#5.1).

The Sonic the Hedgehog port serves as the primary reference implementation for community-disassembled titles. It leverages a strict disassembly provenance (`s1disasm`) mapped via `annotations = "annotations_from_disasm.csv"` and explicit discovery files like `sonic1.disasm_jumptables.toml` [`sonicthehedgehog/game.toml:8-21`](). It also includes robust widescreen support via post-patch instruction sites (`[[widescreen_site]]`) defined directly in `game.toml` [`sonicthehedgehog/game.toml:45-61`]().

```mermaid
graph TD
    disasm[""_s1disasm/sonic.lst""] -->|"gen_disasm_jumptables.py"| jt[""sonic1.disasm_jumptables.toml""]
    jt -->|"discovery_files"| cfg[""sonicthehedgehog/game.toml""]
    cfg -->|"Annotations & RAM"| recomp[""GenesisRecomp""]
```
*Sources: [`sonicthehedgehog/game.toml:8-21`](), [`tests/tools/gen_disasm_jumptables.py:1-37`](), [`sonicthehedgehog/sonic1.disasm_jumptables.toml:1-20`]()*

*Sources: [`sonicthehedgehog/game.toml:1-53`](), [`sonicthehedgehog/sonic1.disasm_jumptables.toml:1-20`]()*

---

## 5.2 Rocket Knight Adventures (rka)

For detailed coverage of the RKA specification, discovery audits, probe scripts, and boot smoke baselines, see [Rocket Knight Adventures (rka)](#5.2).

Rocket Knight Adventures represents the first non-Sonic bring-up project lacking an in-tree community disassembly [`rka/game.toml:1-17`](). Discovery relies on heuristic vector-table scans, automatic PC-relative jump-table walking (`jump_table_autodiscovery = true`) [`rka/game.toml:18-24`](), and the Tier-3 interpreter fallback floor enabled by default (`tier3_floor_default = 1`) [`rka/rka_spec.c:35-53`]().

*Sources: [`rka/game.toml:1-62`](), [`rka/rka_spec.c:35-53`](), [`rka/rka_executed_pcs_12000.txt:1-15`]()*

---

## 5.3 Puyo Puyo

For detailed coverage of the Puyo Puyo configuration, specifications, input fixtures, and TCP fuzz scripts, see [Puyo Puyo](#5.3).

Puyo Puyo is an identity-mapped 512 KB ROM project utilizing pure heuristic discovery seeded from its reset vector table and interrupt handlers [`puyo/game.toml:1-17`](). Because it lacks a community disassembly, it relies on `jump_table_autodiscovery = true` [`puyo/game.toml:19-31`](), customized vblank yield gating [`puyo/game.toml:30`](), and automated TCP command server fuzzing scripts (`puyo_tcp_fuzz.ps1`) [`puyo/puyo_tcp_fuzz.ps1:1-50`]().

*Sources: [`puyo/game.toml:1-32`](), [`puyo/puyo_spec.c:33-46`](), [`puyo/puyo_tcp_fuzz.ps1:1-50`]()*

---

## Shared Port Tooling and Configuration Infrastructure

Title projects share common Python utility scripts in the test and tooling suites to manage listing extractions and address remapping across disassembler re-runs:
- `gen_disasm_jumptables.py`: Walks `.lst` assembler outputs to emit parseable TOML jump-table definitions [`tests/tools/gen_disasm_jumptables.py:1-37`]().
- `rederive_extras.py`: Anchors interior code addresses to global symbol labels and byte offsets, enabling safe remapping of `[functions].extra` lists across disassembler modifications [`tests/tools/rederive_extras.py:1-18`]().

*Sources: [`tests/tools/gen_disasm_jumptables.py:1-37`](), [`tests/tools/rederive_extras.py:1-18`]()*

---

