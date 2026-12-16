<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · extra page Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1) · fetched 2026-11-16 -->

# Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [THIRD_PARTY_ATTRIBUTION.md](THIRD_PARTY_ATTRIBUTION.md)
- [runner/cmake/mmx_state_tests.cmake](runner/cmake/mmx_state_tests.cmake)
- [runner/src/desktop/host_main.h](runner/src/desktop/host_main.h)
- [runner/src/snes/CX4_NOTES.md](runner/src/snes/CX4_NOTES.md)
- [runner/src/snes/cart.c](runner/src/snes/cart.c)
- [runner/src/snes/cart.h](runner/src/snes/cart.h)
- [runner/src/snes/cx4.c](runner/src/snes/cx4.c)
- [runner/src/snes/cx4.h](runner/src/snes/cx4.h)
- [runner/src/snes/dsp1_hle.c](runner/src/snes/dsp1_hle.c)
- [runner/src/snes/dsp1_hle.h](runner/src/snes/dsp1_hle.h)
- [runner/src/snes/sdd1.c](runner/src/snes/sdd1.c)
- [runner/src/snes/sdd1.h](runner/src/snes/sdd1.h)
- [runner/src/snes/snes_other.c](runner/src/snes/snes_other.c)
- [runner/src/snes/superfx.c](runner/src/snes/superfx.c)
- [runner/src/snes/superfx.h](runner/src/snes/superfx.h)
- [runner/tests/mmx_state_runtime.c](runner/tests/mmx_state_runtime.c)
- [tests/dsp1/dsp1_firmware_test.c](tests/dsp1/dsp1_firmware_test.c)
- [tests/dsp1/dsp1_hle_test.c](tests/dsp1/dsp1_hle_test.c)
- [tests/superfx/enhancement_opt_in_test.c](tests/superfx/enhancement_opt_in_test.c)

</details>



## Purpose and Scope

While `snesrecomp` translates 65816 main CPU machine code into statically compiled C executables, many complex SNES titles rely on dedicated enhancement chips (coprocessors) soldered onto the cartridge. These modules—including the Nintendo Super FX (GSU), SA-1, Capcom Cx4, NEC DSP-1/DSP-1B, and S-DD1—require cycle-accurate or instruction-level hardware emulation, memory-mapping management, and tight synchronization with the shared SNES master-clock timeline. 

This page details the implementation architecture, execution models, high-level emulation (HLE) / low-level emulation (LLE) gating, and test harnesses for each supported coprocessor under `runner/src/snes/`.

---

## 1. Cartridge Lifecycle and Coprocessor Routing (`cart.c`)

Coprocessors are instantiated, reset, serialized, and synchronized via the cart subsystem (`[runner/src/snes/cart.c:23-126]()`). The shared `Cart` struct holds pointers to individual chip state structures (`SuperFx`, `Cx4`, `Dsp1`, `Sa1`, `Sdd1`), routing memory reads/writes and master clock ticks accordingly.

```mermaid
graph TD
    subgraph SnesRuntime ["SNES Runtime Loop"]
      SnesInit["snes_loadRom"] --> Detect["CartHeader Detection"]
      Detect -->|coprocessor=1| CreateSFX["superfx_create"]
      Detect -->|coprocessor=3| CreateSA1["sa1_create"]
      Detect -->|coprocessor=F, ex=10| CreateCX4["cx4_create"]
      Detect -->|NEC DSP map| CreateDSP["dsp1_create"]
      Detect -->|coprocessor=4| CreateSDD["sdd1_create"]
    end

    subgraph CartManagement ["Cartridge Management (cart.c)"]
      CreateSFX --> CartLoad["cart_load"]
      CreateSA1 --> CartLoad
      CreateCX4 --> CartLoad
      CreateDSP --> CartLoad
      CreateSDD --> CartLoad
      CartLoad --> CartSync["cart_sync_coprocessors"]
      CartSync --> TickSFX["superfx_sync"]
      CartSync --> TickCX4["cx4_sync"]
      CartSync --> TickDSP["dsp1_sync"]
      CartSync --> TickSA1["sa1_sync"]
      CartSync --> TickSDD["sdd1_sync"]
    end

    Sources: ["runner/src/snes/cart.c:23-126", "runner/src/snes/snes_other.c:77-142"]
```

During ROM loading (`[runner/src/snes/snes_other.c:46-147]()`), the header parser inspects coprocessor identification bytes (such as `$ffd6` and `$ffbf`) to determine the appropriate `cartType` and invoke `cart_load` (`[runner/src/snes/cart.c:71-113]()`).

Sources: [`runner/src/snes/cart.c:23-126`(), `runner/src/snes/snes_other.c:46-147]()`

---

## 2. Nintendo Super FX / GSU (`superfx.c`)

The Super FX (Graphics Support Unit) is modeled as a correctness-oriented Low-Level Emulation (LLE) core adapted from the ISC-licensed `ares` project (`[runner/src/snes/superfx.c:1-9]()`).

### Architectural State and Clocking
The `SuperFx` state structure (`[runner/src/snes/superfx.h:40-92]()`) tracks 16 working registers (`r`), status flags (`sfr`), program/ROM/RAM bank registers, instruction caches (`cache`), and pixel blitter caches (`pixel`).
- **Clock Credit Synchronization**: The core is advanced from the shared SNES master-clock timeline via `superfx_sync` (`[runner/src/snes/superfx.h:121]`), consuming clock credits based on instruction cycles, ROM buffer wait states (`romcl`), and RAM access wait states (`ramcl`) (`[runner/src/snes/superfx.c:75-92]()`).

### Presentation Enhancements
To support widescreen views and presentation replays without altering authoritative game state, the GSU module exposes opt-in enhancement modes (`[runner/src/snes/superfx.h:31-35]()`). 
- `kSuperFxEnhancement_WidescreenLinearProjection` enables auxiliary pixel framebuffers (`ws_pixels`, `ws_valid`) that project 3D geometry across an extended horizontal range (`[runner/src/snes/superfx.h:74-90]()`).
- Title-specific integration uses `superfx_set_widescreen` and callback hooks (`SuperFxReplayPrepare`, `SuperFxReplayComplete`) to execute bounded secondary passes over task snapshots (`[runner/src/snes/superfx.h:98-110]()`).

Sources: [`runner/src/snes/superfx.h:1-156`(), `runner/src/snes/superfx.c:1-777`()]()

---

## 3. Capcom Cx4 / CX4 (`cx4.c`)

The Capcom Cx4 coprocessor, used in *Mega Man X2* and *Mega Man X3*, is implemented as an instruction-level Hitachi HG51B S169 processor core (`[runner/src/snes/cx4.c:1-29]()`).

### Explicit Width Masking
Because C lacks native bit-precise integer types (such as `ares`'s `n1`, `n5`, `n15`, `n24`), all registers and arithmetic operations in `cx4.c` enforce explicit width masking (`[runner/src/snes/cx4.c:7-15]()`). Macros ranging from `M1` (`0x1u`) to `M48` (`0xFFFFFFFFFFFFull`) prevent silent arithmetic overflows across the 24-bit accumulator, 15-bit page registers, and 48-bit multiplier (`[runner/src/snes/cx4.c:40-52]()`).

```mermaid
graph TD
    subgraph HG51BCore ["Hitachi HG51B S169 Core (cx4.c)"]
      Exec["cx4_execute_opcode"] --> ReadReg["cx4_read_register"]
      Exec --> WriteReg["cx4_write_register"]
      Exec --> ALU["Flag-setting ALU & sx24 / asr24"]
      ALU --> Mask24["Apply M24 / M15 / M48 Masks"]
      Mask24 --> Cache["Two-Page Instruction Cache (programRAM)"]
    end

    subgraph BusWiring ["SNES Bus Wiring"]
      CartSync["cart_sync_coprocessors"] --> Cx4Sync["cx4_sync"]
      Cx4Sync --> RunCore["cx4_run (Budget & Cycles)"]
      RunCore --> Exec
    end

    Sources: ["runner/src/snes/cx4.c:1-136", "runner/src/snes/cart.c:115-126"]
```

### Firmware and Internal Data ROM
The HG51B's internal reciprocal and mathematical constant table (`dataROM`) is loaded via `cx4_load_firmware` (`[runner/src/snes/cart.c:102]()`). If the firmware file is missing or unverified, the runtime reports an error rather than falling back to uninitialized zeros (`[runner/src/snes/cart.c:100-103]()`).

Sources: [`runner/src/snes/cx4.c:1-1254`(), `runner/src/snes/cart.c:98-103`(), `runner/src/snes/CX4_NOTES.md`()]()

---

## 4. Nintendo DSP-1 / DSP-1B (`dsp1.c`, `dsp1_hle.c`)

The NEC uPD7725-based DSP-1 coprocessor (featured in *Super Mario Kart*) supports a dual-backend model: Low-Level Emulation (LLE) using verified firmware ROM images, and a fallback High-Level Emulation (HLE) command processor.

### Dual-Backend Architecture
- **LLE Backend**: Instantiated when valid firmware images (`dsp1b.rom`, `dsp1.rom`, or word-reversed `dsp1.bin`) are provided. The emulator executes uPD7725 microcode instructions while emulating command readiness flags (`kRqm`, `kDrc`) (`[runner/tests/dsp1/dsp1_firmware_test.c:8-31]()`).
- **HLE Backend (`dsp1_hle.c`)**: When no firmware file is found, the runtime invokes firmware-free command implementations for vector sizing, trigonometric calculations (sine/cosine lookup grids with sub-angle interpolation), 2D rotation, and perspective projection (`[runner/src/snes/dsp1_hle.c:9-133]()`).

```mermaid
graph TD
    subgraph DSP1Frontend ["DSP-1 Command Dispatch"]
      IO["dsp1_write / dsp1_read"] --> CheckFW{Firmware Loaded?}
      CheckFW -->|Yes| LLE["NEC uPD7725 LLE Microcode Core (dsp1.c)"]
      CheckFW -->|No| HLE["Stateful HLE Math Engine (dsp1_hle.c)"]
    end

    subgraph HLESubsystems ["HLE Command Implementations"]
      HLE --> Trig["q15_sin_grid & dsp1_sin / dsp1_cos"]
      HLE --> Proj["SMK Perspective Projection & Raster State"]
      HLE --> Inv["Normalized Inverse & Vector Sizing"]
    end

    Sources: ["runner/src/snes/dsp1_hle.c:1-133", "tests/dsp1/dsp1_firmware_test.c:8-31"]
```

Sources: [`runner/src/snes/dsp1.h`(), `runner/src/snes/dsp1_hle.c:1-504`(), `tests/dsp1/dsp1_firmware_test.c:1-182`(), `tests/dsp1/dsp1_hle_test.c:1-132`()]()

---

## 5. Nintendo SA-1 (`sa1.c`)

The Nintendo SA-1 coprocessor (used by titles such as *Super Mario RPG*) incorporates a secondary 65816-compatible CPU core running at a higher clock rate alongside dedicated hardware mapping engines.

### Key Architectural Features
- **Super MMC Banking**: Remaps ROM banks dynamically into the SNES memory map.
- **Memory Windows**: Manages Internal RAM (IRAM), Bit-Rate RAM (BW-RAM), and bitmap conversion windows.
- **Inter-CPU Communication**: Implements mailbox registers, handshake flags, programmable timers, and DMA character conversion logic for rapid transfer between the main S-CPU and the SA-1 coprocessor.

Sources: [`runner/src/snes/sa1.h`(), `runner/src/snes/SA1_NOTES.md`(), `runner/src/snes/cart.c:110-125`()]()

---

## 6. Nintendo S-DD1 (`sdd1.c`)

The S-DD1 coprocessor (utilized in games like *Star Ocean* and *Street Fighter Alpha 2*) provides real-time data decompression for graphics and tile data.
- **MMC Mapping**: Configures cartridge register windows (`$4800-$4807`) to intercept pointer lookups.
- **Decompression Hooks**: Implements the variable-length bit-stream decoding algorithm required to unpack tile data on demand before it reaches the PPU VRAM or CPU data buffers.

Sources: [`runner/src/snes/sdd1.h`(), `runner/src/snes/sdd1.c`(), `runner/src/snes/cart.c:108-121`()]()

---

## 7. Gating, Validation, and Test Suites

Coprocessor integration is continuously verified through dedicated unit tests and differential validation harnesses in the test suite:
- **`dsp1_firmware_test.c`**: Validates command handshaking, readiness flags (`kRqm`, `kDrc`), and mathematical outputs against reference behaviors (`[tests/dsp1/dsp1_firmware_test.c:23-182]()`).
- **`dsp1_hle_test.c`**: Directly tests HLE mathematical primitives (multiplication, sine/cosine, 2D rotation, inverse, and SMK perspective projection states) to ensure parity with hardware results (`[tests/dsp1/dsp1_hle_test.c:14-131]()`).
- **Enhancement Opt-In Gates**: Tests under `tests/superfx/` verify that presentation enhancements remain strictly opt-in and do not perturb authoritative LLE GSU state or native framebuffers (`[runner/src/snes/superfx.h:27-35]()`).

Sources: [`tests/dsp1/dsp1_firmware_test.c:1-260`(), `tests/dsp1/dsp1_hle_test.c:1-132`()]()

---

