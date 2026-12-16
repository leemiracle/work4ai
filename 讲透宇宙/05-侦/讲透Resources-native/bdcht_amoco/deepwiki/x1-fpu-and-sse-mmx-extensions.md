<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · extra page FPU and SSE/MMX Extensions · fetched 2026-11-16 -->

# FPU and SSE/MMX Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/x64/spec_fpu.py](amoco/arch/x64/spec_fpu.py)
- [amoco/arch/x64/spec_sse.py](amoco/arch/x64/spec_sse.py)
- [amoco/arch/x86/spec_fpu.py](amoco/arch/x86/spec_fpu.py)
- [amoco/arch/x86/spec_sse.py](amoco/arch/x86/spec_sse.py)
- [tests/test_arch_x64.py](tests/test_arch_x64.py)

</details>



This page details the implementation of x87 Floating Point Unit (FPU) and Streaming SIMD Extensions (SSE/MMX) instruction decoders within the Amoco x86 and x64 architecture backends. Specifically, it covers `amoco/arch/x86/spec_fpu.py`, `amoco/arch/x64/spec_fpu.py`, `amoco/arch/x86/spec_sse.py`, and `amoco/arch/x64/spec_sse.py`, highlighting how instruction specifications (`ISPECS`), prefix-based SIMD disambiguation, and operand parsing are structured and tested.

---

## 1. x87 FPU Specification Subsystem (`spec_fpu.py`)

The FPU decoding logic is shared conceptually between x86 and x64 architectures via `amoco/arch/x86/spec_fpu.py` and `amoco/arch/x64/spec_fpu.py`. These modules populate the `ISPECS` collection with decoders for x87 stack manipulation, arithmetic, transcendental, and control/environment instructions.

### Core FPU Handler Functions
Instruction specifications in `spec_fpu.py` map binary patterns to specific handler routines using the `@ispec_ia32` decorator:
* `ia32_nooperand`: Handles zero-operand instructions such as `EMMS` (`amoco/arch/x86/spec_fpu.py:20-22`).
* `ia32_fpu_reg`: Handles instructions operating on x87 stack registers (`st(i)`), resolving operands via `env.st(reg)` (`amoco/arch/x86/spec_fpu.py:25-38`).
* `ia32_fpu_mem`: Decodes memory-accessing FPU instructions (`FLD`, `FST`, `FADD`, etc.) across various sizes (32-bit, 64-bit, 80-bit packed/BCD, or environment states) using `getModRM` (`amoco/arch/x86/spec_fpu.py:40-110`).
* `ia32_fstsw_ax` and `ia32_fstsw`: Handle variants of `FSTSW` targeting either the `AX` register or a memory destination (`amoco/arch/x86/spec_fpu.py:113-127`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["spec_fpu.py:ISPECS"] -->|"@ispec_ia32"| B["ia32_nooperand"]
    A -->|"@ispec_ia32"| C["ia32_fpu_reg"]
    A -->|"@ispec_ia32"| D["ia32_fpu_mem"]
    A -->|"@ispec_ia32"| E["ia32_fstsw_ax"]
    C -->|calls| F["env.st(reg)"]
    D -->|calls| G["getModRM()"]
```
*Sources: [amoco/arch/x86/spec_fpu.py:17-127](), [amoco/arch/x64/spec_fpu.py:19-128]()*

---

## 2. SSE and MMX Extension Subsystem (`spec_sse.py`)

Streaming SIMD Extensions and MMX instructions are defined in `amoco/arch/x86/spec_sse.py` and `amoco/arch/x64/spec_sse.py`. These decoders manage 128-bit XMM registers, 64-bit MMX registers, packed/scalar single/double precision floating-point operations, and packed integer arithmetic.

### Prefix-Based SIMD Disambiguation
SSE specifications rely heavily on escape opcodes (`0f`, `0f38`), ModRM bytes, and mandatory or optional prefix checks (`check_nopfx`, `set_opdsz_128`, `set_opdsz_mm`). The primary handler functions include:
* `sse_ps`: Decodes packed single-precision (PS) operations, scalar single operations, and MMX/XMM conversion instructions (`amoco/arch/x86/spec_sse.py:52-146`).
* `sse_pd`: Decodes packed double-precision (PD) and integer transfer instructions (such as `MOVD` / `MOVQ`), checking REX prefix widths in x64 mode (`amoco/arch/x64/spec_sse.py:156-168`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    H["spec_sse.py:ISPECS"] -->|"*>[ {0f}{10} /r ]"| I["sse_ps"]
    H -->|"*>[ {0f}{38}{00} /r ]"| J["sse_ps (PSHUFB)"]
    H -->|"*>[ {0f}{6e} /r ]"| K["sse_pd (MOVD/MOVQ)"]
    I -->|calls| L["check_nopfx()"]
    I -->|calls| M["getModRM()"]
    K -->|inspects| N["obj.misc['REX']"]
```
*Sources: [amoco/arch/x86/spec_sse.py:26-194](), [amoco/arch/x64/spec_sse.py:26-196]()*

---

## 3. Decoder Integration and Test Suite Validation

The correctness of FPU and SSE/MMX decoding paths is verified through unit tests in `tests/test_arch_x64.py`. These tests validate complex prefix combinations, operand sizes, and memory reference resolution for SIMD instructions.

### Notable Test Cases
* `test_decoder_001`: Decodes `MOVDQA` with prefix `f\x0f` referencing an XMM register and memory base (`tests/test_arch_x64.py:19-25`).
* `test_decoder_009`: Decodes `CVTSI2SS` with the `\xf3` prefix (`tests/test_arch_x64.py:73-77`).
* `test_decoder_027`: Decodes `CVTTSD2SI` with `\xf2\x48` prefix combination (`tests/test_arch_x64.py:221-226`).
* `test_decoder_30`: Decodes `MOVQ` utilizing `\x66\x48` prefix mapping (`tests/test_arch_x64.py:249-252`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    P["cpu_x64.py:cpu.disassemble"] -->|bytes input| Q["spec_sse.py / spec_fpu.py"]
    Q -->|matches ISPECS| R["Instruction Object"]
    R -->|asserted by| S["tests/test_arch_x64.py"]
    S -->|validates mnemonic & operands| T["Test Pass"]
```
*Sources: [tests/test_arch_x64.py:13-252]()*

---

