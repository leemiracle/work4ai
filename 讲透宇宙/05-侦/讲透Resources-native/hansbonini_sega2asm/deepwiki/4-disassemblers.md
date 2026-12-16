<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 4 Disassemblers · fetched 2026-11-16 -->

# Disassemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disasm/disasm.go](disasm/disasm.go)
- [disasm/m68k/m68k.go](disasm/m68k/m68k.go)
- [disasm/z80/z80.go](disasm/z80/z80.go)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope

The `disasm` package and its sub-packages provide CPU disassembler backends and shared state-tracking primitives for the `sega2asm` codebase. The architecture decouples stream navigation from instruction decoding, allowing both Motorola 68000 and Zilog Z80 processors to share a common base cursor abstraction while emitting syntax-compatible assembly outputs for external assemblers.

This is a parent page providing a high-level overview of the disassembler subsystems. For detailed technical specifics, refer to the child pages:
- [M68000 Disassembler](#4.1)
- [Z80 Disassembler & Shared Core](#4.2)
- [Code Analysis & VDP Decoding](#4.3)

---

## Shared Core Infrastructure (`disasm`)

The foundation of all disassembly passes in `sega2asm` resides in `disasm/disasm.go`, which defines the stream navigation state and baseline formatting structures [disasm/disasm.go:1-29](). 

- **`disasm.Cursor`**: Manages byte stream traversal over raw ROM segments. It encapsulates the binary data slice, a memory base address (`Base`), a symbol table (`Labels`), and the current byte offset (`Pos`) [disasm/disasm.go:15-23](). Helpers like `PC()` and `Remaining()` calculate current execution addresses and check buffer bounds [disasm/disasm.go:25-29]().
- **`disasm.BaseResult`**: Provides standard fields common to any CPU instruction result, including the instruction's virtual address (`Addr`), raw byte slice (`Bytes`), text representation (`Text`), and validity flag (`IsValid`) [disasm/disasm.go:6-13]().

```mermaid
title "Disassembler Core and CPU Backends Architecture"
graph TD
    A["disasm.Cursor"] -->|Embeds| B["m68k.Disassembler"]
    A -->|Embeds| C["z80.Disassembler"]
    D["disasm.BaseResult"] -->|Embeds| E["m68k.Result"]
    D -->|Alias| F["z80.Result"]
    
    subgraph "Shared Core"
        A
        D
    end
    
    subgraph "M68000 Backend"
        B
        E
    end
    
    subgraph "Z80 Backend"
        C
        F
    end
```

Sources: [disasm/disasm.go:1-29]()

---

## Motorola 68000 Disassembler

The Motorola 68000 disassembler parses M68K instruction opcodes and Effective Addresses (EAs) to produce assembly code compatible with Clownacy's `clownassembler` (`asm68k` clone) [disasm/m68k/m68k.go:1-12](). 

The backend tracks control-flow characteristics (`FlowKind`) such as subroutine calls (`FlowCall`), unconditional jumps (`FlowJump`), conditional branches (`FlowBranch`), and returns (`FlowReturn`) [disasm/m68k/m68k.go:18-29](). It also automatically pre-loads Sega Genesis hardware port registers into its symbol map during initialization [disasm/m68k/m68k.go:45-56]().

For detailed coverage of instruction decoding, effective address calculation, jump table detection, and hardware port labeling, see [M68000 Disassembler](#4.1).

```mermaid
title "M68000 Disassembler Processing Flow"
graph LR
    G["types.LabelMap"] -->|Merged with HW Ports| H["m68k.New()"]
    H --> I["m68k.Disassembler"]
    I -->|Next()| J["m68k.Result"]
    J -->|FlowKind & Target| K["Control-Flow Analysis"]
```

Sources: [disasm/m68k/m68k.go:1-56]()

---

## Zilog Z80 Disassembler

The Z80 backend disassembles sound driver and secondary processor code typically executed by the Genesis sound CPU [disasm/z80/z80.go:1-19](). It embeds `disasm.Cursor` to handle stream tracking and uses `disasm.BaseResult` directly for instruction results [disasm/z80/z80.go:13-19](). 

Unrecognized opcodes fallback to raw byte definitions (`defb`), while standard control flow instructions resolve jump and branch destinations against the shared label map [disasm/z80/z80.go:29-47]().

For detailed opcodes decoding tables, prefix handling (`CB`, `DD`, `ED`, `FD`), and integration dependencies, see [Z80 Disassembler & Shared Core](#4.2).

Sources: [disasm/z80/z80.go:1-27](), [go.mod:1-12]()

---

## Code Analysis and VDP Decoding

Beyond direct instruction-by-instruction translation, the disassembly engine performs high-level structural analysis over code segments. This includes detecting pointer tables, data blocks, skipped regions, and parsing VDP (Video Display Processor) register commands [4.3]().

For information on flow graph construction, inline hint handling, and VDP command interpreters, see [Code Analysis & VDP Decoding](#4.3).

---

