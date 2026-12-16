<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/ghidra-nanomips · page 4 SLEIGH Code Generation Scripts · fetched 2026-11-16 -->

# SLEIGH Code Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/sleigh_scripts/bitrevb.py](data/sleigh_scripts/bitrevb.py)
- [data/sleigh_scripts/bitrevh.py](data/sleigh_scripts/bitrevh.py)
- [data/sleigh_scripts/bitrevw.py](data/sleigh_scripts/bitrevw.py)
- [data/sleigh_scripts/reglist_lwm.py](data/sleigh_scripts/reglist_lwm.py)

</details>



## Purpose and Scope

The `ghidra-nanomips` repository uses automated Python script generators located in `data/sleigh_scripts/` to emit repetitive SLEIGH rules and p-code expressions. Writing complex instruction sequences or large register-saving lists (such as those required for nanoMIPS `LWM`, `SWM`, or bit-reversal instructions) by hand is error-prone and verbose. These generators output the exact slaspec/sinc syntax needed by the SLEIGH compiler during language construction.

For details on register list generation, see [Register List Generators](#4.1).
For details on bit-reversal expression generation, see [Bit-Reversal Expression Generators](#4.2).

Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`, `data/sleigh_scripts/bitrevw.py:1-18`

```mermaid
graph TD
    subgraph Natural_Language_Space
    NL1["Register List Rules LWM SWM"]
    NL2["Bit-Reversal P-code Generation"]
    end

    subgraph Code_Entity_Space
    CE1["data/sleigh_scripts/reglist_lwm.py"]
    CE2["data/sleigh_scripts/bitrevw.py"]
    CE3["data/sleigh_scripts/bitrevh.py"]
    CE4["data/sleigh_scripts/bitrevb.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL2 --> CE4
```
Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`, `data/sleigh_scripts/bitrevw.py:1-18`, `data/sleigh_scripts/bitrevh.py:1-20`, `data/sleigh_scripts/bitrevb.py:1-20`

## 4.1 Register List Generators

The script `data/sleigh_scripts/reglist_lwm.py` handles the generation of load/store multiple instructions (`LWM` and `SWM`) which can save or restore an arbitrary contiguous block of general-purpose registers based on a register list and offset parameters. 

Key aspects covered in the child page include:
- Command-line flags such as `--load` to toggle between load (`LWM`) and store (`SWM`) rule generation.
- Generated rule naming conventions (`reglist_lwm_XX`, `reglist_swm_XX`, and pre-constructor rules).
- Zero-register handling where writing to `$zero` acts as a `NOP` and reading from `$zero` yields a constant zero value.

For full technical details, see [Register List Generators](#4.1).

Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`

```mermaid
graph TD
    subgraph Natural_Language_Space
    LWM_DESC["Load Multiple Register Generation"]
    SWM_DESC["Store Multiple Register Generation"]
    end

    subgraph Code_Entity_Space
    PY_SCRIPT["data/sleigh_scripts/reglist_lwm.py"]
    MAIN_FUNC["main()"]
    REGS_CONST["REGS"]
    end

    LWM_DESC --> PY_SCRIPT
    SWM_DESC --> PY_SCRIPT
    PY_SCRIPT --> MAIN_FUNC
    PY_SCRIPT --> REGS_CONST
```
Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`

## 4.2 Bit-Reversal Expression Generators

Bit-reversal instructions (`bitrevb`, `bitrevh`, `bitrevw`) require shifting and masking operations across 8-bit, 16-bit, and 32-bit widths respectively. Rather than manually expanding all bit permutations, Python scripts (`bitrevb.py`, `bitrevh.py`, and `bitrevw.py`) programmatically unroll the bit-swapping logic into direct bitwise OR and shift expressions.

Key aspects covered in the child page include:
- Loop unrolling algorithms across widths of 8, 16, and 32 bits.
- Output formatting for target registers (`rt` or `replaceme`).
- Integration into the main instruction semantic definitions (`nanomips.sinc`).

For full technical details, see [Bit-Reversal Expression Generators](#4.2).

Sources: `data/sleigh_scripts/bitrevw.py:1-18`, `data/sleigh_scripts/bitrevh.py:1-20`, `data/sleigh_scripts/bitrevb.py:1-20`

```mermaid
graph TD
    subgraph Natural_Language_Space
    BIT32["32-bit Word Bit-Reversal"]
    BIT16["16-bit Halfword Bit-Reversal"]
    BIT8["8-bit Byte Bit-Reversal"]
    end

    subgraph Code_Entity_Space
    W_SCRIPT["data/sleigh_scripts/bitrevw.py"]
    H_SCRIPT["data/sleigh_scripts/bitrevh.py"]
    B_SCRIPT["data/sleigh_scripts/bitrevb.py"]
    end

    BIT32 --> W_SCRIPT
    BIT16 --> H_SCRIPT
    BIT8 --> B_SCRIPT
```
Sources: `data/sleigh_scripts/bitrevw.py:1-18`, `data/sleigh_scripts/bitrevh.py:1-20`, `data/sleigh_scripts/bitrevb.py:1-20`

---

