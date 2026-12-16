<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page ARM 32-bit, AVR, Xtensa, and Embedded Targets · fetched 2026-11-17 -->

# ARM 32-bit, AVR, Xtensa, and Embedded Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/common/config/arm/arm-common.cc](gcc/common/config/arm/arm-common.cc)
- [gcc/common/config/avr/avr-common.cc](gcc/common/config/avr/avr-common.cc)
- [gcc/config/arm/aarch-bti-insert.cc](gcc/config/arm/aarch-bti-insert.cc)
- [gcc/config/arm/arm-builtins.cc](gcc/config/arm/arm-builtins.cc)
- [gcc/config/arm/arm-modes.def](gcc/config/arm/arm-modes.def)
- [gcc/config/arm/arm-mve-builtins-base.cc](gcc/config/arm/arm-mve-builtins-base.cc)
- [gcc/config/arm/arm-mve-builtins-base.def](gcc/config/arm/arm-mve-builtins-base.def)
- [gcc/config/arm/arm-mve-builtins-base.h](gcc/config/arm/arm-mve-builtins-base.h)
- [gcc/config/arm/arm-mve-builtins-shapes.cc](gcc/config/arm/arm-mve-builtins-shapes.cc)
- [gcc/config/arm/arm-mve-builtins-shapes.h](gcc/config/arm/arm-mve-builtins-shapes.h)
- [gcc/config/arm/arm-mve-builtins.cc](gcc/config/arm/arm-mve-builtins.cc)
- [gcc/config/arm/arm-mve-builtins.h](gcc/config/arm/arm-mve-builtins.h)
- [gcc/config/arm/arm-opts.h](gcc/config/arm/arm-opts.h)
- [gcc/config/arm/arm-protos.h](gcc/config/arm/arm-protos.h)
- [gcc/config/arm/arm.cc](gcc/config/arm/arm.cc)
- [gcc/config/arm/arm.h](gcc/config/arm/arm.h)
- [gcc/config/arm/arm.md](gcc/config/arm/arm.md)
- [gcc/config/arm/arm.opt](gcc/config/arm/arm.opt)
- [gcc/config/arm/arm_mve.h](gcc/config/arm/arm_mve.h)
- [gcc/config/arm/arm_mve_types.h](gcc/config/arm/arm_mve_types.h)
- [gcc/config/arm/constraints.md](gcc/config/arm/constraints.md)
- [gcc/config/arm/mve.md](gcc/config/arm/mve.md)
- [gcc/config/arm/thumb1.md](gcc/config/arm/thumb1.md)
- [gcc/config/arm/thumb2.md](gcc/config/arm/thumb2.md)
- [gcc/config/avr/avr-c.cc](gcc/config/avr/avr-c.cc)
- [gcc/config/avr/avr-fixed.md](gcc/config/avr/avr-fixed.md)
- [gcc/config/avr/avr-log.cc](gcc/config/avr/avr-log.cc)
- [gcc/config/avr/avr-passes-fuse-move.h](gcc/config/avr/avr-passes-fuse-move.h)
- [gcc/config/avr/avr-passes.cc](gcc/config/avr/avr-passes.cc)
- [gcc/config/avr/avr-passes.def](gcc/config/avr/avr-passes.def)
- [gcc/config/avr/avr-protos.h](gcc/config/avr/avr-protos.h)
- [gcc/config/avr/avr.cc](gcc/config/avr/avr.cc)
- [gcc/config/avr/avr.h](gcc/config/avr/avr.h)
- [gcc/config/avr/avr.md](gcc/config/avr/avr.md)
- [gcc/config/avr/avr.opt](gcc/config/avr/avr.opt)
- [gcc/config/avr/avr.opt.urls](gcc/config/avr/avr.opt.urls)
- [gcc/config/avr/builtins.def](gcc/config/avr/builtins.def)
- [gcc/config/avr/gen-avr-mmcu-specs.cc](gcc/config/avr/gen-avr-mmcu-specs.cc)
- [gcc/config/avr/genmultilib.awk](gcc/config/avr/genmultilib.awk)
- [gcc/config/avr/specs.h](gcc/config/avr/specs.h)
- [gcc/config/bpf/bpf-c.cc](gcc/config/bpf/bpf-c.cc)
- [gcc/config/bpf/bpf-protos.h](gcc/config/bpf/bpf-protos.h)
- [gcc/config/bpf/bpf.cc](gcc/config/bpf/bpf.cc)
- [gcc/config/bpf/bpf.md](gcc/config/bpf/bpf.md)
- [gcc/config/bpf/bpf.opt](gcc/config/bpf/bpf.opt)
- [gcc/config/bpf/btfext-out.cc](gcc/config/bpf/btfext-out.cc)
- [gcc/config/bpf/btfext-out.h](gcc/config/bpf/btfext-out.h)
- [gcc/config/gcn/constraints.md](gcc/config/gcn/constraints.md)
- [gcc/config/gcn/gcn-opts.h](gcc/config/gcn/gcn-opts.h)
- [gcc/config/gcn/gcn-valu.md](gcc/config/gcn/gcn-valu.md)
- [gcc/config/gcn/gcn.cc](gcc/config/gcn/gcn.cc)
- [gcc/config/gcn/gcn.h](gcc/config/gcn/gcn.h)
- [gcc/config/gcn/gcn.md](gcc/config/gcn/gcn.md)
- [gcc/config/gcn/mkoffload.cc](gcc/config/gcn/mkoffload.cc)
- [gcc/config/nvptx/nvptx.opt.urls](gcc/config/nvptx/nvptx.opt.urls)
- [gcc/config/stormy16/stormy16.cc](gcc/config/stormy16/stormy16.cc)
- [gcc/config/xtensa/constraints.md](gcc/config/xtensa/constraints.md)
- [gcc/config/xtensa/predicates.md](gcc/config/xtensa/predicates.md)
- [gcc/config/xtensa/t-xtensa](gcc/config/xtensa/t-xtensa)
- [gcc/config/xtensa/uclinux.opt](gcc/config/xtensa/uclinux.opt)
- [gcc/config/xtensa/xtensa-passes.def](gcc/config/xtensa/xtensa-passes.def)
- [gcc/config/xtensa/xtensa-protos.h](gcc/config/xtensa/xtensa-protos.h)
- [gcc/config/xtensa/xtensa.cc](gcc/config/xtensa/xtensa.cc)
- [gcc/config/xtensa/xtensa.h](gcc/config/xtensa/xtensa.h)
- [gcc/config/xtensa/xtensa.md](gcc/config/xtensa/xtensa.md)
- [gcc/config/xtensa/xtensa.opt](gcc/config/xtensa/xtensa.opt)
- [gcc/target.h](gcc/target.h)
- [gcc/testsuite/g++.target/arm/mve/general-c++/nomve_fp_1.c](gcc/testsuite/g++.target/arm/mve/general-c++/nomve_fp_1.c)
- [gcc/testsuite/gcc.target/arm/armv8_2-fp16-move-1.c](gcc/testsuite/gcc.target/arm/armv8_2-fp16-move-1.c)
- [gcc/testsuite/gcc.target/arm/armv8_2-fp16-move-2.c](gcc/testsuite/gcc.target/arm/armv8_2-fp16-move-2.c)
- [gcc/testsuite/gcc.target/arm/atomic-comp-swap-release-acquire-4.c](gcc/testsuite/gcc.target/arm/atomic-comp-swap-release-acquire-4.c)
- [gcc/testsuite/gcc.target/arm/cbz-range.c](gcc/testsuite/gcc.target/arm/cbz-range.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/asrl-various-ranges.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/asrl-various-ranges.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/lsll-various-ranges.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/lsll-various-ranges.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/pr117814-2-f16.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/pr117814-2-f16.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/pr117814-2-f32.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/pr117814-2-f32.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/pr124870.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/pr124870.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_f16_bounds.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_f16_bounds.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_f32_bounds.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_f32_bounds.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_s16_bounds.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_s16_bounds.c)
- [gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_s32_bounds.c](gcc/testsuite/gcc.target/arm/mve/intrinsics/vsetq_lane_s32_bounds.c)
- [gcc/testsuite/gcc.target/arm/mve/pr122858.c](gcc/testsuite/gcc.target/arm/mve/pr122858.c)
- [gcc/testsuite/gcc.target/arm/pr123271.c](gcc/testsuite/gcc.target/arm/pr123271.c)
- [gcc/testsuite/gcc.target/arm/pr124077.c](gcc/testsuite/gcc.target/arm/pr124077.c)
- [gcc/testsuite/gcc.target/arm/pr124134.c](gcc/testsuite/gcc.target/arm/pr124134.c)
- [gcc/testsuite/gcc.target/arm/pr124933.c](gcc/testsuite/gcc.target/arm/pr124933.c)
- [gcc/testsuite/gcc.target/avr/cmpdi-1.c](gcc/testsuite/gcc.target/avr/cmpdi-1.c)
- [gcc/testsuite/gcc.target/avr/dtofx.c](gcc/testsuite/gcc.target/avr/dtofx.c)
- [gcc/testsuite/gcc.target/avr/fminfmax-1.c](gcc/testsuite/gcc.target/avr/fminfmax-1.c)
- [gcc/testsuite/gcc.target/avr/fx.h](gcc/testsuite/gcc.target/avr/fx.h)
- [gcc/testsuite/gcc.target/avr/fx16-div-1.c](gcc/testsuite/gcc.target/avr/fx16-div-1.c)
- [gcc/testsuite/gcc.target/avr/fx16-div-2.c](gcc/testsuite/gcc.target/avr/fx16-div-2.c)
- [gcc/testsuite/gcc.target/avr/fx16-div-3.c](gcc/testsuite/gcc.target/avr/fx16-div-3.c)
- [gcc/testsuite/gcc.target/avr/fx16.h](gcc/testsuite/gcc.target/avr/fx16.h)
- [gcc/testsuite/gcc.target/avr/fx64-div-1.c](gcc/testsuite/gcc.target/avr/fx64-div-1.c)
- [gcc/testsuite/gcc.target/avr/fx64-div-2.c](gcc/testsuite/gcc.target/avr/fx64-div-2.c)
- [gcc/testsuite/gcc.target/avr/fx64-div-3.c](gcc/testsuite/gcc.target/avr/fx64-div-3.c)
- [gcc/testsuite/gcc.target/avr/fx64-mul-1.c](gcc/testsuite/gcc.target/avr/fx64-mul-1.c)
- [gcc/testsuite/gcc.target/avr/fx64-mul-2.c](gcc/testsuite/gcc.target/avr/fx64-mul-2.c)
- [gcc/testsuite/gcc.target/avr/fx64.h](gcc/testsuite/gcc.target/avr/fx64.h)
- [gcc/testsuite/gcc.target/avr/fxtod.c](gcc/testsuite/gcc.target/avr/fxtod.c)
- [gcc/testsuite/gcc.target/avr/pr122220.c](gcc/testsuite/gcc.target/avr/pr122220.c)
- [gcc/testsuite/gcc.target/avr/pr122222-sitod.c](gcc/testsuite/gcc.target/avr/pr122222-sitod.c)
- [gcc/testsuite/gcc.target/avr/pr127188.c](gcc/testsuite/gcc.target/avr/pr127188.c)
- [gcc/testsuite/gcc.target/avr/sat-shift-s.c](gcc/testsuite/gcc.target/avr/sat-shift-s.c)
- [gcc/testsuite/gcc.target/avr/sat-shift-u.c](gcc/testsuite/gcc.target/avr/sat-shift-u.c)
- [gcc/testsuite/gcc.target/avr/sincos-1.c](gcc/testsuite/gcc.target/avr/sincos-1.c)
- [gcc/testsuite/gcc.target/avr/torture/fx-to-double.c](gcc/testsuite/gcc.target/avr/torture/fx-to-double.c)
- [gcc/testsuite/gcc.target/avr/torture/pr127098.c](gcc/testsuite/gcc.target/avr/torture/pr127098.c)
- [gcc/testsuite/gcc.target/avr/torture/pr127482.c](gcc/testsuite/gcc.target/avr/torture/pr127482.c)
- [gcc/testsuite/gcc.target/bpf/btfext-funcinfo.c](gcc/testsuite/gcc.target/bpf/btfext-funcinfo.c)
- [gcc/testsuite/gcc.target/bpf/btfext-lineinfo.c](gcc/testsuite/gcc.target/bpf/btfext-lineinfo.c)
- [gcc/testsuite/gcc.target/bpf/diag-indcalls-2.c](gcc/testsuite/gcc.target/bpf/diag-indcalls-2.c)
- [gcc/testsuite/gcc.target/bpf/diag-indcalls.c](gcc/testsuite/gcc.target/bpf/diag-indcalls.c)
- [gcc/testsuite/gcc.target/bpf/feature-macro-1.c](gcc/testsuite/gcc.target/bpf/feature-macro-1.c)
- [gcc/testsuite/gcc.target/bpf/feature-macro-3.c](gcc/testsuite/gcc.target/bpf/feature-macro-3.c)
- [gcc/testsuite/gcc.target/bpf/feature-macro-4.c](gcc/testsuite/gcc.target/bpf/feature-macro-4.c)
- [gcc/testsuite/gcc.target/bpf/indirect-call-1.c](gcc/testsuite/gcc.target/bpf/indirect-call-1.c)
- [gcc/testsuite/gcc.target/bpf/indirect-call-2.c](gcc/testsuite/gcc.target/bpf/indirect-call-2.c)
- [gcc/testsuite/gcc.target/bpf/zero-ext.c](gcc/testsuite/gcc.target/bpf/zero-ext.c)
- [gcc/testsuite/gcc.target/gcn/addr-space-convert-1.c](gcc/testsuite/gcc.target/gcn/addr-space-convert-1.c)
- [gcc/testsuite/gcc.target/gcn/addr-space-convert-2.c](gcc/testsuite/gcc.target/gcn/addr-space-convert-2.c)
- [gcc/testsuite/gcc.target/gcn/avgpr-spill-double.c](gcc/testsuite/gcc.target/gcn/avgpr-spill-double.c)
- [gcc/testsuite/gcc.target/gcn/avgpr-spill-int.c](gcc/testsuite/gcc.target/gcn/avgpr-spill-int.c)
- [gcc/testsuite/gcc.target/gcn/avgpr-spill-long.c](gcc/testsuite/gcc.target/gcn/avgpr-spill-long.c)
- [gcc/testsuite/gcc.target/gcn/avgpr-spill-short.c](gcc/testsuite/gcc.target/gcn/avgpr-spill-short.c)
- [gcc/testsuite/gcc.target/gcn/sgpr-spill-double.c](gcc/testsuite/gcc.target/gcn/sgpr-spill-double.c)
- [gcc/testsuite/gcc.target/gcn/sgpr-spill-int.c](gcc/testsuite/gcc.target/gcn/sgpr-spill-int.c)
- [gcc/testsuite/gcc.target/gcn/sgpr-spill-long.c](gcc/testsuite/gcc.target/gcn/sgpr-spill-long.c)
- [gcc/testsuite/gcc.target/gcn/sgpr-spill-short.c](gcc/testsuite/gcc.target/gcn/sgpr-spill-short.c)
- [gcc/testsuite/gcc.target/xtensa/BGEUI-BLTUI-32k-64k.c](gcc/testsuite/gcc.target/xtensa/BGEUI-BLTUI-32k-64k.c)
- [gcc/testsuite/gcc.target/xtensa/MOVSP.c](gcc/testsuite/gcc.target/xtensa/MOVSP.c)
- [gcc/testsuite/gcc.target/xtensa/constsynthV2_O2_costs0.c](gcc/testsuite/gcc.target/xtensa/constsynthV2_O2_costs0.c)
- [gcc/testsuite/gcc.target/xtensa/constsynthV2_O2_costs5.c](gcc/testsuite/gcc.target/xtensa/constsynthV2_O2_costs5.c)
- [gcc/testsuite/gcc.target/xtensa/constsynthV2_Os.c](gcc/testsuite/gcc.target/xtensa/constsynthV2_Os.c)
- [gcc/testsuite/gcc.target/xtensa/elim_callee_saved.c](gcc/testsuite/gcc.target/xtensa/elim_callee_saved.c)
- [gcc/testsuite/gcc.target/xtensa/regA0-allocatability.c](gcc/testsuite/gcc.target/xtensa/regA0-allocatability.c)
- [gcc/testsuite/gcc.target/xtensa/zero-scratch-regs-1.c](gcc/testsuite/gcc.target/xtensa/zero-scratch-regs-1.c)
- [libgcc/config/arm/libgcc-bpabi.ver](libgcc/config/arm/libgcc-bpabi.ver)
- [libgcc/config/arm/sfp-exceptions.c](libgcc/config/arm/sfp-exceptions.c)
- [libgcc/config/arm/sfp-machine.h](libgcc/config/arm/sfp-machine.h)
- [libgcc/config/arm/t-softfp](libgcc/config/arm/t-softfp)
- [libgcc/config/avr/asm-defs.h](libgcc/config/avr/asm-defs.h)
- [libgcc/config/avr/lib1funcs-fixed.S](libgcc/config/avr/lib1funcs-fixed.S)
- [libgcc/config/avr/lib1funcs.S](libgcc/config/avr/lib1funcs.S)
- [libgcc/config/avr/libf7/f7-renames.h](libgcc/config/avr/libf7/f7-renames.h)
- [libgcc/config/avr/libf7/f7-wraps.h](libgcc/config/avr/libf7/f7-wraps.h)
- [libgcc/config/avr/libf7/libf7-asm.sx](libgcc/config/avr/libf7/libf7-asm.sx)
- [libgcc/config/avr/libf7/libf7-common.mk](libgcc/config/avr/libf7/libf7-common.mk)
- [libgcc/config/avr/libf7/libf7.c](libgcc/config/avr/libf7/libf7.c)
- [libgcc/config/avr/libf7/libf7.h](libgcc/config/avr/libf7/libf7.h)
- [libgcc/config/avr/libf7/t-libf7](libgcc/config/avr/libf7/t-libf7)
- [libgcc/config/avr/t-avr](libgcc/config/avr/t-avr)
- [libgomp/configure.tgt](libgomp/configure.tgt)
- [libgomp/testsuite/lib/libgomp.exp](libgomp/testsuite/lib/libgomp.exp)

</details>



This page details the implementation of several embedded and specialized target backends within GCC. It covers the ARM 32-bit backend, including its support for MVE/Neon builtins, the AVR backend with its fixed-point `libgcc` support and machine-specific passes, the Xtensa backend, the SuperH (SH) backend, the Berkeley Packet Filter (BPF) backend, and the GCN offload targets. Each backend integrates with GCC's RTL (Register Transfer Language) and target hook interface to provide architecture-specific code generation and optimizations.

## ARM 32-bit Backend

The ARM 32-bit backend (`gcc/config/arm/arm.cc`[]) is responsible for generating machine code for ARM processors. It includes extensive support for various ARM architectures, instruction sets (ARM, Thumb, Thumb-2), and extensions like Neon and MVE.

### Core Code Generation

The `arm.cc` file contains the core logic for ARM 32-bit code generation. This includes:
*   **Frame Layout and Stack Management**: Functions like `arm_compute_frame_layout` [gcc/config/arm/arm.cc:99]() determine the stack frame structure for functions.
*   **Address Legitimation**: `arm_legitimize_address` [gcc/config/arm/arm.cc:111]() and `thumb_legitimize_address` [gcc/config/arm/arm.cc:113]() handle converting generic memory references into valid ARM addressing modes.
*   **Operand Printing**: `arm_print_operand` [gcc/config/arm/arm.cc:119]() and `arm_print_operand_address` [gcc/config/arm/arm.cc:120]() are used to format operands for assembly output.
*   **Instruction Costing**: `arm_adjust_cost` [gcc/config/arm/arm.cc:160]() and `arm_barrier_cost` [gcc/config/arm/arm.cc:137]() contribute to the instruction scheduler's decisions.
*   **Builtin Functions**: `arm_builtins.cc` provides implementations for various ARM-specific builtins.

The machine description file `gcc/config/arm/arm.md` defines the instruction patterns and attributes for the ARM architecture.

Sources:
*   [gcc/config/arm/arm.cc:1-174]()
*   [gcc/config/arm/arm.md]()
*   [gcc/config/arm/arm-builtins.cc]()

### MVE/Neon Builtins

The ARM 32-bit backend supports the M-profile Vector Extension (MVE) and Advanced SIMD (Neon) instructions through a set of builtins. These builtins allow developers to leverage the vector processing capabilities of ARM processors.

*   **MVE Builtins**: The MVE builtins are defined in `gcc/config/arm/arm_mve.h` and `gcc/config/arm/arm-mve-builtins-base.def`. Their shapes and base implementations are handled by `arm-mve-builtins-shapes.cc` and `arm-mve-builtins-base.cc`.
*   **Instruction Patterns**: The `gcc/config/arm/mve.md` file contains the RTL instruction patterns for MVE operations, enabling the compiler to generate efficient vector code.

Sources:
*   [gcc/config/arm/mve.md]()
*   [gcc/config/arm/arm_mve.h]()
*   [gcc/config/arm/arm-mve-builtins-shapes.cc]()
*   [gcc/config/arm/arm-mve-builtins-base.cc]()
*   [gcc/config/arm/arm-mve-builtins-base.h]()
*   [gcc/config/arm/arm-mve-builtins-base.def]()

## AVR Backend

The AVR backend (`gcc/config/avr/avr.cc`[]) targets 8-bit AVR microcontrollers. It includes specific handling for memory spaces, fixed-point arithmetic, and machine-specific optimizations.

### Memory Spaces and Addressing

AVR microcontrollers often have multiple distinct memory spaces (e.g., RAM, Flash/Program Memory). The AVR backend manages these through:
*   **Address Space Definitions**: `avr_addrspace_t` and the `avr_addrspace` array [gcc/config/avr/avr.cc:109-127]() define the characteristics of different address spaces (RAM, FLASH, MEMX).
*   **Section Flags**: `AVR_SECTION_PROGMEM` [gcc/config/avr/avr.cc:70]() and `AVR_SYMBOL_FLAG_PROGMEM` [gcc/config/avr/avr.cc:73]() are used to mark sections and symbols that reside in program memory.
*   **SFR Handling**: `avr_addr_t` [gcc/config/avr/avr.cc:153-169]() stores RAM addresses of Special Function Registers (SFRs) like SREG, RAMPX, RAMPY, RAMPZ, and SP.

Sources:
*   [gcc/config/avr/avr.cc:1-200]()
*   [gcc/config/avr/avr.h]()
*   [gcc/config/avr/avr.md]()

### Fixed-Point `libgcc` Support

The AVR backend provides extensive support for fixed-point arithmetic through `libgcc`. This is crucial for embedded systems where floating-point hardware is often absent.
*   **Assembly Routines**: `libgcc/config/avr/lib1funcs-fixed.S` contains assembly implementations for various fixed-point conversion and arithmetic operations, such as `__fractqqsf`, `__fractuqqsf`, `__fractsfqq`, and `__fractsfuqq` [libgcc/config/avr/lib1funcs-fixed.S:42-239](). These routines handle conversions between fixed-point types (e.g., `qq`, `hq`, `ha`, `sq`, `sa`) and single-precision floating-point (`sf`).
*   **Build System Integration**: The `libgcc/config/avr/t-avr` makefile fragment defines which fixed-point functions are included in `libgcc.a` based on the target configuration, and also handles the compilation of C functions from `lib2funcs.c` for various modes and fixed-point suffixes [libgcc/config/avr/t-avr:91-235]().

Sources:
*   [libgcc/config/avr/lib1funcs-fixed.S:1-239]()
*   [libgcc/config/avr/t-avr:1-240]()
*   [libgcc/config/avr/lib1funcs.S]()
*   [libgcc/config/avr/libf7/libf7-asm.sx]()
*   [libgcc/config/avr/libf7/libf7-common.mk]()
*   [libgcc/config/avr/libf7/libf7.c]()
*   [libgcc/config/avr/libf7/f7-wraps.h]()

### Machine-Specific Passes and Optimizations

The AVR backend includes several machine-specific passes and optimizations to generate efficient code for AVR devices.
*   **Instruction Costing**: `avr_rtx_costs` [gcc/config/avr/avr.cc:186]() helps the instruction scheduler make informed decisions.
*   **Instruction Length Adjustment**: The `adjust_len` attribute in `gcc/config/avr/avr.md` [gcc/config/avr/avr.md:178-183]() indicates when and how instruction lengths need to be adjusted, which is critical for AVR's variable-length instruction set.
*   **Option Overrides**: `avr.opt` and `avr.opt.urls` define and document AVR-specific command-line options, such as `-mcall-prologues`, `-mmcu=`, and `-mrelax` [gcc/config/avr/avr.opt.urls:3-49](). These options influence various aspects of code generation, including prologue/epilogue generation, MCU selection, and linker relaxation.
*   **Machine-Specific Passes**: `avr-passes.cc` contains passes like `fuse-move` which optimizes sequences of move instructions.

Sources:
*   [gcc/config/avr/avr.cc:1-200]()
*   [gcc/config/avr/avr.md:1-183]()
*   [gcc/config/avr/avr.opt.urls:1-134]()
*   [gcc/config/avr/avr.opt]()
*   [gcc/config/avr/avr-passes.cc]()
*   [gcc/config/avr/avr-passes-fuse-move.h]()
*   [gcc/config/avr/avr-log.cc]()
*   [gcc/config/avr/avr-c.cc]()
*   [gcc/config/avr/gen-avr-mmcu-specs.cc]()
*   [gcc/config/avr/specs.h]()
*   [gcc/common/config/avr/avr-common.cc]()
*   [libgcc/config/avr/asm-defs.h]()

## Xtensa Backend

The Xtensa backend (`gcc/config/xtensa/xtensa.cc`[]) supports Tensilica's Xtensa configurable processors. It adapts to various Xtensa configurations through dynamic configuration settings.

### Dynamic Configuration and Features

Xtensa processors are highly configurable, and the GCC backend reflects this:
*   **Configuration Macros**: `xtensa.h` defines macros like `TARGET_BIG_ENDIAN`, `TARGET_DENSITY`, `TARGET_MAC16`, `TARGET_MUL32`, `TARGET_HARD_FLOAT`, and `TARGET_LOOPS` [gcc/config/xtensa/xtensa.h:28-54](). These macros are derived from `xtensa-dynconfig.h` and control which features are available.
*   **CPU Builtins**: `TARGET_CPU_CPP_BUILTINS` [gcc/config/xtensa/xtensa.h:76-90]() defines preprocessor macros based on the Xtensa configuration, such as `__xtensa__`, `__XTENSA_WINDOWED_ABI__`, and `__XTENSA_SOFT_FLOAT__`.
*   **Machine Description**: `xtensa.md` uses code and mode iterators (e.g., `any_extend`, `any_minmax`, `HQI`) [gcc/config/xtensa/xtensa.md:61-92]() to generate instruction patterns for various data types and operations based on the configured features.

Sources:
*   [gcc/config/xtensa/xtensa.cc:1-187]()
*   [gcc/config/xtensa/xtensa.h:1-182]()
*   [gcc/config/xtensa/xtensa.md:1-210]()
*   [gcc/config/xtensa/xtensa-dynconfig.h]()
*   [gcc/config/xtensa/xtensa-protos.h]()
*   [gcc/config/xtensa/predicates.md]()
*   [gcc/config/xtensa/constraints.md]()

### Pipeline Model and Attributes

The Xtensa backend includes a pipeline model for accurate instruction scheduling and costing:
*   **Instruction Attributes**: `xtensa.md` defines attributes like `type`, `mode`, and `length` [gcc/config/xtensa/xtensa.md:116-124]() for instructions.
*   **Insn Reservations**: `define_insn_reservation` directives [gcc/config/xtensa/xtensa.md:142-168]() specify the pipeline stages and latencies for different instruction types (e.g., `xtensa_memory` for loads, `xtensa_mul16` for 16-bit multiplies).

Sources:
*   [gcc/config/xtensa/xtensa.md:116-168]()

## BPF Backend

The BPF (Berkeley Packet Filter) backend (`gcc/config/bpf/bpf.cc`[]) targets the eBPF virtual machine. It focuses on generating code suitable for kernel-level packet filtering and other eBPF applications.

### eBPF Specifics

*   **Function Attributes**: The backend defines specific attributes for eBPF programs, such as `kernel_helper` and `preserve_access_index` [gcc/config/bpf/bpf.cc:98-156](). `kernel_helper` marks functions as kernel helpers, while `preserve_access_index` is used for CO-RE (Compile Once, Run Everywhere) support to record accesses to structs/unions/arrays.
*   **CO-RE Support**: The `TARGET_BPF_CORE` flag enables CO-RE, which requires BTF (BPF Type Format) debug information. The backend enforces `-gbtf` and disallows LTO for CO-RE compilations due to complexities in BTF/CO-RE debug info merging [gcc/config/bpf/bpf.cc:194-215]().
*   **Builtins**: `bpf_builtins` [gcc/config/bpf/bpf.cc:172]() stores information about BPF-specific builtin functions.
*   **Machine Description**: `bpf.md` defines the instruction patterns for eBPF.

Sources:
*   [gcc/config/bpf/bpf.cc:1-220]()
*   [gcc/config/bpf/bpf.md]()
*   [gcc/config/bpf/bpf-protos.h]()
*   [gcc/config/bpf/bpf.opt]()
*   [gcc/testsuite/gcc.target/bpf/diag-indcalls.c]()

## GCN Offload Targets

The GCN (Graphics Core Next) backend (`gcc/config/gcn/gcn.cc`[]) supports AMD's GCN architecture, primarily for offloading computations to GPUs.

### Offload Architecture and ISA Variants

*   **ISA Variants**: The `gcn_isa` variable [gcc/config/gcn/gcn.cc:72]() tracks the specific GCN ISA variant (e.g., GCN5) based on command-line parameters. The `gcn_devices` array [gcc/config/gcn/gcn.cc:104-110]() provides details for different GCN processors.
*   **LDS (Local Data Share) Management**: The backend manages LDS memory for workgroups, with `acc_lds_size` [gcc/config/gcn/gcn.cc:82]() and `OMP_LDS_SIZE` [gcc/config/gcn/gcn.cc:88]() defining default and configurable sizes. `lds_allocs` [gcc/config/gcn/gcn.cc:94]() tracks LDS allocations.
*   **Register Limits**: `MAX_NORMAL_SGPR_COUNT` [gcc/config/gcn/gcn.cc:97]() and `MAX_NORMAL_VGPR_COUNT` [gcc/config/gcn/gcn.cc:98]() define the maximum number of scalar and vector general-purpose registers available.
*   **Option Overrides**: `gcn_option_override` [gcc/config/gcn/gcn.cc:136]() sets up machine status, forces PIE (Position-Independent Executable) for HSA runtime compatibility, and handles XNACK/SRAM ECC settings.
*   **Kernel Attributes**: `gcn_kernel_arg_type` [gcc/config/gcn/gcn.cc:203]() defines attributes for `amdgpu_hsa_kernel` to encode HSA metadata.
*   **Machine Description**: `gcn.md` and `gcn-valu.md` define the instruction patterns for GCN, including extensive vector mode iterators like `V_QI`, `V_HI`, `V_SI`, `V_SF`, `V_DI`, `V_DF` [gcc/config/gcn/gcn-valu.md:21-34]() for various vector lengths and data types.

Sources:
*   [gcc/config/gcn/gcn.cc:1-209]()
*   [gcc/config/gcn/gcn.md]()
*   [gcc/config/gcn/gcn-valu.md:1-204]()
*   [gcc/config/gcn/gcn.h]()
*   [gcc/config/gcn/mkoffload.cc]()
*   [libgomp/testsuite/lib/libgomp.exp]()

## Backend Architecture Overview

The following diagram illustrates the general interaction between the target-specific files for these backends.

```mermaid
graph TD
    subgraph "GCC Frontend/Middle-End"
        A[GIMPLE/RTL IR] --> BPF_CC
        A --> ARM_CC
        A --> AVR_CC
        A --> XTENSA_CC
        A --> GCN_CC
    end

    subgraph "BPF Backend"
        BPF_CC[gcc/config/bpf/bpf.cc] --> BPF_MD[gcc/config/bpf/bpf.md]
        BPF_CC -- "Handles attributes" --> BPF_ATTR[bpf_handle_fndecl_attribute, bpf_handle_preserve_access_index_attribute]
        BPF_CC -- "Manages builtins" --> BPF_BUILTINS[bpf_builtins]
        BPF_CC -- "Initializes machine status" --> BPF_INIT_MACHINE_STATUS[bpf_init_machine_status]
    end

    subgraph "ARM 32-bit Backend"
        ARM_CC[gcc/config/arm/arm.cc] --> ARM_MD[gcc/config/arm/arm.md]
        ARM_CC -- "MVE/Neon Builtins" --> ARM_MVE_H[gcc/config/arm/arm_mve.h]
        ARM_CC -- "MVE/Neon Builtins" --> ARM_MVE_MD[gcc/config/arm/mve.md]
        ARM_CC -- "MVE/Neon Builtins" --> ARM_MVE_BASE_CC[gcc/config/arm/arm-mve-builtins-base.cc]
        ARM_CC -- "MVE/Neon Builtins" --> ARM_MVE_SHAPES_CC[gcc/config/arm/arm-mve-builtins-shapes.cc]
        ARM_CC -- "Builtin Definitions" --> ARM_BUILTINS_CC[gcc/config/arm/arm-builtins.cc]
    end

    subgraph "AVR Backend"
        AVR_CC[gcc/config/avr/avr.cc] --> AVR_MD[gcc/config/avr/avr.md]
        AVR_CC -- "Address Space Management" --> AVR_ADDRSPACE[avr_addrspace_t, avr_addrspace]
        AVR_CC -- "SFR Handling" --> AVR_ADDR[avr_addr_t]
        AVR_CC -- "Machine-specific passes" --> AVR_PASSES_CC[gcc/config/avr/avr-passes.cc]
        AVR_CC -- "Option Handling" --> AVR_OPT_URLS[gcc/config/avr/avr.opt.urls]
        AVR_CC -- "Fixed-point libgcc" --> AVR_LIB1FUNCS_FIXED_S[libgcc/config/avr/lib1funcs-fixed.S]
        AVR_CC -- "Fixed-point libgcc" --> AVR_T_AVR[libgcc/config/avr/t-avr]
    end

    subgraph "Xtensa Backend"
        XTENSA_CC[gcc/config/xtensa/xtensa.cc] --> XTENSA_MD[gcc/config/xtensa/xtensa.md]
        XTENSA_CC -- "Dynamic Configuration" --> XTENSA_H[gcc/config/xtensa/xtensa.h]
        XTENSA_H -- "Configuration Data" --> XTENSA_DYNCONFIG_H[xtensa-dynconfig.h]
        XTENSA_MD -- "Predicates" --> XTENSA_PREDICATES_MD[gcc/config/xtensa/predicates.md]
        XTENSA_MD -- "Constraints" --> XTENSA_CONSTRAINTS_MD[gcc/config/xtensa/constraints.md]
    end

    subgraph "GCN Offload Backend"
        GCN_CC[gcc/config/gcn/gcn.cc] --> GCN_MD[gcc/config/gcn/gcn.md]
        GCN_CC --> GCN_VALU_MD[gcc/config/gcn/gcn-valu.md]
        GCN_CC -- "ISA Variants" --> GCN_DEVICES[gcn_devices]
        GCN_CC -- "LDS Management" --> GCN_LDS_ALLOCS[lds_allocs]
        GCN_CC -- "Kernel Attributes" --> GCN_KERNEL_ARG_TYPE[gcn_kernel_arg_type]
    end

    BPF_MD --> C[RTL Instruction Selection]
    ARM_MD --> C
    AVR_MD --> C
    XTENSA_MD --> C
    GCN_MD --> C
    GCN_VALU_MD --> C
    C --> D[Assembly Output]
```
Title: "Backend Component Interaction"
Sources:
*   [gcc/config/bpf/bpf.cc:98-156]()
*   [gcc/config/bpf/bpf.cc:172]()
*   [gcc/config/bpf/bpf.cc:178-183]()
*   [gcc/config/arm/arm.cc:99]()
*   [gcc/config/arm/arm.cc:111]()
*   [gcc/config/arm/arm.cc:113]()
*   [gcc/config/arm/arm.cc:119]()
*   [gcc/config/arm/arm.cc:120]()
*   [gcc/config/arm/arm.cc:137]()
*   [gcc/config/arm/arm.cc:160]()
*   [gcc/config/avr/avr.cc:109-127]()
*   [gcc/config/avr/avr.cc:70]()
*   [gcc/config/avr/avr.cc:73]()
*   [gcc/config/avr/avr.cc:153-169]()
*   [gcc/config/avr/avr.cc:186]()
*   [gcc/config/avr/avr.md:178-183]()
*   [libgcc/config/avr/lib1funcs-fixed.S:42-239]()
*   [libgcc/config/avr/t-avr:91-235]()
*   [gcc/config/xtensa/xtensa.h:28-54]()
*   [gcc/config/xtensa/xtensa.h:76-90]()
*   [gcc/config/xtensa/xtensa.md:61-92]()
*   [gcc/config/xtensa/xtensa.md:116-124]()
*   [gcc/config/xtensa/xtensa.md:142-168]()
*   [gcc/config/gcn/gcn.cc:72]()
*   [gcc/config/gcn/gcn.cc:104-110]()
*   [gcc/config/gcn/gcn.cc:82]()
*   [gcc/config/gcn/gcn.cc:88]()
*   [gcc/config/gcn/gcn.cc:94]()
*   [gcc/config/gcn/gcn.cc:97]()
*   [gcc/config/gcn/gcn.cc:98]()
*   [gcc/config/gcn/gcn.cc:136]()
*   [gcc/config/gcn/gcn.cc:203]()
*   [gcc/config/gcn/gcn-valu.md:21-34]()

## Data Flow for AVR Fixed-Point Conversions

The following diagram illustrates the data flow for fixed-point to single-precision float conversions in the AVR backend, specifically focusing on the `lib1funcs-fixed.S` assembly routines.

```mermaid
graph TD
    subgraph "Input Fixed-Point Values"
        A[__fractqqsf: QI (8-bit) fixed-point]
        B[__fractuqqsf: UQI (8-bit unsigned) fixed-point]
        C[__fracthqsf: HI (16-bit) fixed-point]
        D[__fractuhqsf: UHI (16-bit unsigned) fixed-point]
        E[__fracthasf: HA (16-bit) fixed-point]
        F[__fractuhasf: UHA (16-bit unsigned) fixed-point]
        G[__fractsqsf: SI (32-bit) fixed-point]
        H[__fractusqsf: USI (32-bit unsigned) fixed-point]
        I[__fractsasf: SA (16-bit) fixed-point]
        J[__fractusasf: USA (16-bit unsigned) fixed-point]
    end

    subgraph "Intermediate Processing (lib1funcs-fixed.S)"
        A -- "Move to r23, r24; Sign-extend to 32-bit" --> K[__fractsasf]
        B -- "Move to r23, r24; Zero-extend to 32-bit" --> L[__fractusasf]
        C -- "Move to r22, r23, r24, r25; Sign-extend to 32-bit" --> K
        D -- "Move to r22, r23, r24, r25; Zero-extend to 32-bit" --> L
        E -- "Move to r22, r23, r24, r25; Sign-extend to 32-bit" --> K
        F -- "Move to r22, r23, r24, r25; Zero-extend to 32-bit" --> L
        G -- "Call __floatsisf" --> M[__floatsisf (libgcc)]
        H -- "Call __floatunsisf" --> N[__floatunsisf (libgcc)]
        I -- "Call __floatsisf" --> M
        J -- "Call __floatunsisf" --> N
    end

    subgraph "Final Adjustment"
        M -- "Adjust exponent by 2^15 or 2^31" --> O[Single-precision float]
        N -- "Adjust exponent by 2^16 or 2^32" --> O
        K -- "Adjust exponent by 2^15" --> O
        L -- "Adjust exponent by 2^16" --> O
    end

    O[Output Single-precision float]
```
Title: "AVR Fixed-Point to Float Conversion Data Flow"
Sources:
*   [libgcc/config/avr/lib1funcs-fixed.S:42-239]()

---

