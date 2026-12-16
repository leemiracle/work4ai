<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · extra page Vector Instruction Families · fetched 2026-11-19 -->

# Vector Instruction Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/insns/vcompress_vm.h](riscv/insns/vcompress_vm.h)
- [riscv/insns/vcpop_m.h](riscv/insns/vcpop_m.h)
- [riscv/insns/vfirst_m.h](riscv/insns/vfirst_m.h)
- [riscv/insns/vfncvt_f_f_w.h](riscv/insns/vfncvt_f_f_w.h)
- [riscv/insns/vfncvt_f_x_w.h](riscv/insns/vfncvt_f_x_w.h)
- [riscv/insns/vfncvt_f_xu_w.h](riscv/insns/vfncvt_f_xu_w.h)
- [riscv/insns/vfncvt_rod_f_f_w.h](riscv/insns/vfncvt_rod_f_f_w.h)
- [riscv/insns/vfncvt_rtz_x_f_w.h](riscv/insns/vfncvt_rtz_x_f_w.h)
- [riscv/insns/vfncvt_rtz_xu_f_w.h](riscv/insns/vfncvt_rtz_xu_f_w.h)
- [riscv/insns/vfncvt_x_f_w.h](riscv/insns/vfncvt_x_f_w.h)
- [riscv/insns/vfncvt_xu_f_w.h](riscv/insns/vfncvt_xu_f_w.h)
- [riscv/insns/vfredmax_vs.h](riscv/insns/vfredmax_vs.h)
- [riscv/insns/vfredmin_vs.h](riscv/insns/vfredmin_vs.h)
- [riscv/insns/vfredosum_vs.h](riscv/insns/vfredosum_vs.h)
- [riscv/insns/vfwcvt_f_f_v.h](riscv/insns/vfwcvt_f_f_v.h)
- [riscv/insns/vfwcvt_f_x_v.h](riscv/insns/vfwcvt_f_x_v.h)
- [riscv/insns/vfwcvt_f_xu_v.h](riscv/insns/vfwcvt_f_xu_v.h)
- [riscv/insns/vfwcvt_rtz_x_f_v.h](riscv/insns/vfwcvt_rtz_x_f_v.h)
- [riscv/insns/vfwcvt_rtz_xu_f_v.h](riscv/insns/vfwcvt_rtz_xu_f_v.h)
- [riscv/insns/vfwcvt_x_f_v.h](riscv/insns/vfwcvt_x_f_v.h)
- [riscv/insns/vfwcvt_xu_f_v.h](riscv/insns/vfwcvt_xu_f_v.h)
- [riscv/insns/vfwredosum_vs.h](riscv/insns/vfwredosum_vs.h)
- [riscv/insns/vghsh_vv.h](riscv/insns/vghsh_vv.h)
- [riscv/insns/vgmul_vv.h](riscv/insns/vgmul_vv.h)
- [riscv/insns/vid_v.h](riscv/insns/vid_v.h)
- [riscv/insns/viota_m.h](riscv/insns/viota_m.h)
- [riscv/insns/vmandn_mm.h](riscv/insns/vmandn_mm.h)
- [riscv/insns/vmnand_mm.h](riscv/insns/vmnand_mm.h)
- [riscv/insns/vmnor_mm.h](riscv/insns/vmnor_mm.h)
- [riscv/insns/vmorn_mm.h](riscv/insns/vmorn_mm.h)
- [riscv/insns/vmsbf_m.h](riscv/insns/vmsbf_m.h)
- [riscv/insns/vmsif_m.h](riscv/insns/vmsif_m.h)
- [riscv/insns/vmsof_m.h](riscv/insns/vmsof_m.h)
- [riscv/insns/vmv_s_x.h](riscv/insns/vmv_s_x.h)
- [riscv/insns/vmv_x_s.h](riscv/insns/vmv_x_s.h)
- [riscv/insns/vmxnor_mm.h](riscv/insns/vmxnor_mm.h)
- [riscv/insns/vnclip_wi.h](riscv/insns/vnclip_wi.h)
- [riscv/insns/vnclip_wv.h](riscv/insns/vnclip_wv.h)
- [riscv/insns/vnclip_wx.h](riscv/insns/vnclip_wx.h)
- [riscv/insns/vnclipu_wi.h](riscv/insns/vnclipu_wi.h)
- [riscv/insns/vnclipu_wv.h](riscv/insns/vnclipu_wv.h)
- [riscv/insns/vnclipu_wx.h](riscv/insns/vnclipu_wx.h)
- [riscv/insns/vslide1down_vx.h](riscv/insns/vslide1down_vx.h)
- [riscv/insns/vslide1up_vx.h](riscv/insns/vslide1up_vx.h)
- [riscv/insns/vslidedown_vi.h](riscv/insns/vslidedown_vi.h)
- [riscv/insns/vslidedown_vx.h](riscv/insns/vslidedown_vx.h)
- [riscv/insns/vslideup_vi.h](riscv/insns/vslideup_vi.h)
- [riscv/insns/vslideup_vx.h](riscv/insns/vslideup_vx.h)
- [riscv/insns/vsm3c_vi.h](riscv/insns/vsm3c_vi.h)
- [riscv/insns/vsm3me_vv.h](riscv/insns/vsm3me_vv.h)
- [riscv/insns/vsm4k_vi.h](riscv/insns/vsm4k_vi.h)
- [riscv/insns/vsm4r_vs.h](riscv/insns/vsm4r_vs.h)
- [riscv/insns/vsm4r_vv.h](riscv/insns/vsm4r_vv.h)
- [riscv/insns/vsmul_vv.h](riscv/insns/vsmul_vv.h)
- [riscv/insns/vsmul_vx.h](riscv/insns/vsmul_vx.h)
- [riscv/insns/vwsll_vi.h](riscv/insns/vwsll_vi.h)
- [riscv/insns/vwsll_vv.h](riscv/insns/vwsll_vv.h)
- [riscv/insns/vwsll_vx.h](riscv/insns/vwsll_vx.h)
- [riscv/zvk_ext_macros.h](riscv/zvk_ext_macros.h)
- [riscv/zvkned_ext_macros.h](riscv/zvkned_ext_macros.h)
- [riscv/zvksed_ext_macros.h](riscv/zvksed_ext_macros.h)
- [riscv/zvksh_ext_macros.h](riscv/zvksh_ext_macros.h)

</details>



## Purpose and Scope
This page surveys the organizational patterns and implementation strategies used across Spike's individual RISC-V Vector instruction definitions located in `riscv/insns/v*.h`. Spike implements vector instructions by combining pre-check validation macros, vector loop helper macros (such as `VI_GENERAL_LOOP_BASE` and `VI_LOOP_END`), type-dispatch switches over SEW (Selected Element Width), and specialized helper libraries (like SoftFloat and `riscv/zvk_ext_macros.h`).

---

## 1. Arithmetic and Saturating Operations Organization
Arithmetic and saturating instructions leverage standardized loop macros to iterate over active vector elements up to the vector length (`vl`), starting from `vstart`. Saturating operations (e.g., `vsmul`, `vnclip`) incorporate clipping logic handled via inline functions or macro expansions that clamp results to prevent overflow based on signedness and bit-width.

For example, widening and narrowing arithmetic converters rely on specialized macro families like `VI_VFP_NCVT_FP_TO_INT` and `VI_VFP_WCVT_INT_TO_FP` to handle rounding modes and sign conversions across different source and destination element widths [riscv/insns/vfncvt_xu_f_w.h:1-13](), [riscv/insns/vfwcvt_f_x_v.h:1-13]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      A["Vector_Arithmetic_Execution"]
      B["Saturating_Clip_Logic"]
    end
    subgraph "Code_Entity_Space"
      C["VI_GENERAL_LOOP_BASE"]
      D["softfloat_roundingMode"]
      E["P.VU.elt"]
    end
    A --> C
    B --> D
    C --> E
```
**Figure 1**: Mapping vector arithmetic conceptual execution to macro and template entities.

Sources: `riscv/insns/vfncvt_xu_f_w.h`, `riscv/insns/vfwcvt_f_x_v.h`, `riscv/zvk_ext_macros.h`

---

## 2. Permutation, Slide, Gather, and Compress Families
Permutation, slide, gather, and compress operations (`vcompress`, `viota`, `vmv_x_s`) manage complex intra-register and inter-register data movement. 

- **Compress (`vcompress`)**: Iterates through source elements, checking mask status via `P.VU.mask_elt()`, and packs valid elements densely into the destination vector register starting from position zero [riscv/insns/vcompress_vm.h:1-31]().
- **Iota (`viota`)**: Computes prefix sums of mask bits, storing running counts into destination elements according to the current SEW [riscv/insns/viota_m.h:1-48]().
- **Scalar Move (`vmv_x_s`)**: Extracts scalar values from element zero of a vector register group based on SEW and writes a sign-extended result to an integer register [riscv/insns/vmv_x_s.h:1-27]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      F["Masked_Compression"]
      G["Prefix_Sum_Iota"]
      H["Scalar_Extraction"]
    end
    subgraph "Code_Entity_Space"
      I["vcompress_vm.h"]
      J["viota_m.h"]
      K["vmv_x_s.h"]
    end
    F --> I
    G --> J
    H --> K
```
**Figure 2**: Mapping permutation and move abstractions to header file implementations.

Sources: `riscv/insns/vcompress_vm.h`, `riscv/insns/viota_m.h`, `riscv/insns/vmv_x_s.h`

---

## 3. Mask Operations and Boolean/Find Functions
Mask register instructions (`vmsbf.m`, `vmsof.m`, `vmsif.m`, `vcpop.m`, `vfirst.m`) process boolean bit-arrays stored in mask registers. 
- `vcpop` counts active set bits in a mask.
- `vfirst` finds the index of the first active bit.
- `vmsbf` (set-before-first), `vmsof` (set-only-first), and `vmsif` (set-including-first) modify destination mask states based on occurrence tracking.

These routines access underlying element masks through helper routines in the vector unit state (`P.VU`).

Sources: `riscv/insns/viota_m.h`, `riscv/insns/vcompress_vm.h`

---

## 4. Widening and Narrowing Conversions
Conversion instructions handle type promotion and demotion between floating-point and integer representations, including alternative floating-point formats (such as `bf16`). 

- **Narrowing Floating-Point to Integer (`vfncvt_xu_f_w`)**: Dispatches conversion bodies based on `P.VU.altfmt` and SEW, checking support via `require_zvfbfa_or_zvfh` [riscv/insns/vfncvt_xu_f_w.h:1-13]().
- **Widening Integer to Floating-Point (`vfwcvt_f_x_v`)**: Promotes narrow integer elements to wider floating-point formats [riscv/insns/vfwcvt_f_x_v.h:1-13]().

| Instruction Family | Representative File | Key Macro / Check | Target Conversions |
| :--- | :--- | :--- | :--- |
| Narrowing FP-to-Int | `riscv/insns/vfncvt_x_f_w.h` | `VI_VFP_NCVT_FP_TO_INT` | `f16/bf16/f32/f64` to smaller integer types [riscv/insns/vfncvt_x_f_w.h:1-13]() |
| Widening Int-to-FP | `riscv/insns/vfwcvt_f_x_v.h` | `VI_VFP_WCVT_INT_TO_FP` | Integer to wider `f16/bf16/f32/f64` [riscv/insns/vfwcvt_f_x_v.h:1-13]() |
| Narrowing FP-to-FP | `riscv/insns/vfncvt_f_f_w.h` | `VI_VFP_NCVT_FP_TO_FP` | `f32->bf16/f16`, `f64->f32` [riscv/insns/vfncvt_f_f_w.h:1-7]() |

Sources: `riscv/insns/vfncvt_xu_f_w.h`, `riscv/insns/vfncvt_x_f_w.h`, `riscv/insns/vfncvt_f_xu_w.h`, `riscv/insns/vfncvt_f_x_w.h`, `riscv/insns/vfncvt_f_f_w.h`, `riscv/insns/vfncvt_rod_f_f_w.h`, `riscv/insns/vfwcvt_f_x_v.h`, `riscv/insns/vfwcvt_f_xu_v.h`

---

## 5. Zvk Crypto and Specialized Vector Macros
The Vector Cryptography extension (`Zvk*`) defines specialized instruction helpers and predicate macros in `riscv/zvk_ext_macros.h` [riscv/zvk_ext_macros.h:1-186](). Because standard C++ function templates are constrained by the header inclusion model of instruction definitions, `riscv/zvk_ext_macros.h` provides preprocessor macros for validation and data extraction.

### Predicate and Group Validation Macros
- **Extension Checks**: Macros like `require_zvkb`, `require_zvbb`, `require_zvbc`, and `require_zvkg` verify that both the vector unit and the specific cryptographic extension are active [riscv/zvk_ext_macros.h:18-46]().
- **Element Group Alignment**: `require_element_groups_32x4` and related checks validate that `vl` and `vstart` align with effective element group sizes (`EGS`) required by crypto instructions [riscv/zvk_ext_macros.h:130-172]().
- **Parameter Extraction**: Macros such as `VV_VD_VS1_VS2_EGU32x4_PARAMS` fetch structured element group references (`EGU32x4_t`) from vector registers [riscv/zvk_ext_macros.h:181-184]().

Sources: `riscv/zvk_ext_macros.h`

---

