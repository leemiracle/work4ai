<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 7 Binary Synthesis · fetched 2026-11-16 -->

# Binary Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/synthesis/BinarySynthesizer.py](src/smda/synthesis/BinarySynthesizer.py)
- [src/smda/synthesis/ElfSynthesizer.py](src/smda/synthesis/ElfSynthesizer.py)
- [src/smda/synthesis/MachoSynthesizer.py](src/smda/synthesis/MachoSynthesizer.py)
- [src/smda/synthesis/PeSynthesizer.py](src/smda/synthesis/PeSynthesizer.py)
- [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored](tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored)
- [tests/fuzz_regressions/synthesis_oversized_section_span_xored](tests/fuzz_regressions/synthesis_oversized_section_span_xored)
- [tests/testSynthesis.py](tests/testSynthesis.py)

</details>



The binary synthesis subsystem is responsible for reconstructing fictive, unmapped executable files from an `SmdaReport` [src/smda/synthesis/BinarySynthesizer.py:22-29](). This capability allows analysis tooling to take disassembled memory dumps or raw shellcode analyses performed by SMDA and regenerate valid structural file formats (PE, ELF, or Mach-O) for further inspection, fuzz regression validation, or compatibility testing [src/smda/synthesis/BinarySynthesizer.py:22-29](), [tests/testSynthesis.py:2-8]().

This page provides a high-level overview of the binary synthesis architecture. For detailed technical information, refer to the following child pages:
- [BinarySynthesizer Base and Planting Pipeline](#7.1) — Covers the `BinarySynthesizer` base class, instruction planting logic, padding, section overflow handling, validation checks, and fuzz regressions [src/smda/synthesis/BinarySynthesizer.py:22-145]().
- [Format-Specific Synthesizers (PE, ELF, Mach-O)](#7.2) — Covers format implementations (`PeSynthesizer`, `ElfSynthesizer`, and `MachoSynthesizer`) including IAT reconstruction, dynamic linking structures, and segment/section layout strategies [src/smda/synthesis/PeSynthesizer.py:49-57](), [src/smda/synthesis/ElfSynthesizer.py:73-81](), [src/smda/synthesis/MachoSynthesizer.py:77-87]().

---

## Subsystem Architecture

Synthesis is coordinated by format-specific extensions of the core `BinarySynthesizer` base class [src/smda/synthesis/BinarySynthesizer.py:22-29](). Once instantiated, the synthesizer coordinates offset validation, layout parsing or minimal header fabrication, instruction and string planting, and metadata re-fusion.

### Diagram: Synthesis Dispatch Flow
```mermaid
graph TD
SmdaReport["SmdaReport"] --> BinarySynthesizer["BinarySynthesizer"]
BinarySynthesizer --> PeSynthesizer["PeSynthesizer"]
BinarySynthesizer --> ElfSynthesizer["ElfSynthesizer"]
BinarySynthesizer --> MachoSynthesizer["MachoSynthesizer"]
```
Sources: [src/smda/synthesis/BinarySynthesizer.py:22-29](), [src/smda/synthesis/PeSynthesizer.py:49-57](), [src/smda/synthesis/ElfSynthesizer.py:73-81](), [src/smda/synthesis/MachoSynthesizer.py:77-87]()

---

## 7.1. BinarySynthesizer Base and Planting Pipeline

The `BinarySynthesizer` base class provides common utilities for all format-specific synthesizers [src/smda/synthesis/BinarySynthesizer.py:22-29](). It handles function offset resolution within bounds (`MAX_IMAGE_SIZE`), entry-point validation, instruction chunk iteration per basic block, and dynamic section extension when basic blocks overflow standard section boundaries [src/smda/synthesis/BinarySynthesizer.py:43-131]().

### Diagram: Base Planting and Offset Resolution Pipeline
```mermaid
graph TD
_resolveFunctionOffsets["_resolveFunctionOffsets"] --> _syntheticSpan["_syntheticSpan"]
_syntheticSpan --> _plantFunctionChunks["_plantFunctionChunks"]
_plantFunctionChunks --> _growSectionForOverflow["_growSectionForOverflow"]
```
Sources: [src/smda/synthesis/BinarySynthesizer.py:43-131]()

The base class also defines helper routines for instruction planting and section overflow management [src/smda/synthesis/BinarySynthesizer.py:115-131](). Validation checks are performed to prevent issues like oversized image spans [src/smda/synthesis/BinarySynthesizer.py:55-60]() and invalid entry points [src/smda/synthesis/BinarySynthesizer.py:62-78](). Fuzz regressions, such as `synthesis_entry_point_beyond_rva_space_xored` [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored:1-6]() and `synthesis_oversized_section_span_xored` [tests/fuzz_regressions/synthesis_oversized_section_span_xored:1-3](), are used to test the robustness of these checks.

For detailed coverage of instruction planting, nop-fill strategies, overflow handling, and fuzz regressions, see [BinarySynthesizer Base and Planting Pipeline](#7.1).

Sources: [src/smda/synthesis/BinarySynthesizer.py:22-145](), [tests/fuzz_regressions/synthesis_entry_point_beyond_rva_space_xored:1-6](), [tests/fuzz_regressions/synthesis_oversized_section_span_xored:1-3]()

---

## 7.2. Format-Specific Synthesizers (PE, ELF, Mach-O)

Format-specific synthesizers extend `BinarySynthesizer` to rebuild valid operating system executables:
- **`PeSynthesizer`**: Rebuilds Windows PE files, handling IAT and thunk reconstruction, import packaging, and ordinal validation [src/smda/synthesis/PeSynthesizer.py:49-57](). It uses constants like `IMAGE_SCN_CNT_CODE` [src/smda/synthesis/PeSynthesizer.py:10]() and `IMAGE_DIRECTORY_ENTRY_IMPORT` [src/smda/synthesis/PeSynthesizer.py:24]() for PE structure.
- **`ElfSynthesizer`**: Rebuilds ELF binaries around `PT_LOAD` segments, constructing synthetic dynamic symbol (`.dynsym`), string (`.dynstr`), and relocation tables [src/smda/synthesis/ElfSynthesizer.py:73-81](). Key constants include `PT_LOAD` [src/smda/synthesis/ElfSynthesizer.py:7]() and `SHT_DYNSYM` [src/smda/synthesis/ElfSynthesizer.py:17]().
- **`MachoSynthesizer`**: Handles Apple Mach-O files using either parsed `xheader` load commands or heuristic segment grouping (`__TEXT`, `__DATA`) along with indirect symbol resolution [src/smda/synthesis/MachoSynthesizer.py:77-87](). It leverages constants such as `LC_SEGMENT` [src/smda/synthesis/MachoSynthesizer.py:23]() and `S_ATTR_PURE_INSTRUCTIONS` [src/smda/synthesis/MachoSynthesizer.py:36]().

For detailed implementations, layout parsing rules, and fallback mechanisms, see [Format-Specific Synthesizers (PE, ELF, Mach-O)](#7.2).

Sources: [src/smda/synthesis/PeSynthesizer.py:10-57](), [src/smda/synthesis/ElfSynthesizer.py:7-81](), [src/smda/synthesis/MachoSynthesizer.py:23-87]()

---

