<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 4 65816 CPU Module · fetched 2026-11-16 -->

# 65816 CPU Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Cpu.65816/src/CPU65C816.cs](Diz.Cpu.65816/src/CPU65C816.cs)
- [Diz.Cpu.65816/src/Cpu.cs](Diz.Cpu.65816/src/Cpu.cs)
- [Diz.Cpu.65816/src/CpuUtils.cs](Diz.Cpu.65816/src/CpuUtils.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)
- [Diz.Cpu.65816/src/SnesData.cs](Diz.Cpu.65816/src/SnesData.cs)

</details>



## Purpose and Scope

This page documents the `Diz.Cpu.65816` project, which provides the 65C816 CPU logic used during SNES ROM disassembly. It covers the abstract `Cpu<TByteSource>` base class, the `Cpu65C816<TByteSource>` concrete implementation, all 65816 addressing modes, instruction length and intermediate address calculation, in/out point marking, the instruction formatting pipeline, both auto-stepping modes, and the `SnesApi` facade that binds the CPU logic to the core data model.

For the per-byte annotation fields (`FlagType`, `InOutPoint`, `MFlag`, `XFlag`, `DataBank`, `DirectPage`) that the CPU reads and writes, see [ROM Byte Flags and Metadata](#3.2). For the label lookup used during operand formatting, see [Label Management](#5). For how this module is wired into the application container, see [Dependency Injection and Service Registration](#10).

---

## Class Hierarchy

The module defines an abstract `Cpu<TByteSource>` base in [`Diz.Cpu.65816/src/Cpu.cs`]() and a concrete `Cpu65C816<TByteSource>` in [`Diz.Cpu.65816/src/CPU65C816.cs`](). `CpuSpc700` and `CpuSuperFx` are declared stubs with no implementation.

**CPU type hierarchy and virtual interface**

```mermaid
classDiagram
    class Cpu_TByteSource["Cpu~TByteSource~"] {
        +Step(data, offset, branch, force, prevOffset) int
        +GetInstructionLength(data, offset) int
        +GetIntermediateAddress(data, offset, resolve) int
        +MarkInOutPoints(data, offset) void
        +CalculateInOutPointsFromOffset(data, offset, out ia, out offset) int
        +GetInstructionStr(data, offset) string
        +GetInstructionData(data, offset) CpuInstructionDataFormatted
        +AutoStepSafe(byteSource, offset) int
        +AutoStepHarsh(byteSource, offset, amount) int
    }
    class Cpu65C816_TByteSource["Cpu65C816~TByteSource~"] {
        +AttemptToUseDirectPageArithmeticInFinalOutput bool
        +AttemptToUnmirrorLabels bool
        +MarkAsOpcodeAndOperandsStartingAt(...) int
    }
    class CpuSpc700_TByteSource["CpuSpc700~TByteSource~"] {
        <<stub>>
    }
    class CpuSuperFx_TByteSource["CpuSuperFx~TByteSource~"] {
        <<stub>>
    }
    Cpu_TByteSource <|-- Cpu65C816_TByteSource
    Cpu_TByteSource <|-- CpuSpc700_TByteSource
    Cpu_TByteSource <|-- CpuSuperFx_TByteSource
```

Sources: [`Diz.Cpu.65816/src/Cpu.cs`](), [`Diz.Cpu.65816/src/CPU65C816.cs:8-22`]()

---

## The `Cpu<TByteSource>` Base Class

All methods are `virtual` with minimal or no-op defaults. `AutoStepHarsh` is the only non-trivial implementation in the base — it calls `byteSource.Step(newOffset, false, true, prevOffset)` in a loop, advancing linearly through `amount` bytes regardless of control flow.

| Method | Default return | Purpose |
|---|---|---|
| `Step` | `offset` (unchanged) | Mark opcode+operands, return next offset |
| `GetInstructionLength` | `1` | Byte count of instruction at offset |
| `GetIntermediateAddress` | `-1` | Compute effective/indirect SNES address |
| `MarkInOutPoints` | no-op | Annotate branch/jump flow points |
| `CalculateInOutPointsFromOffset` | `-1` | Compute `InOutPoint` flags without writing them |
| `GetInstructionStr` | `""` | Formatted instruction text (short form) |
| `GetInstructionData` | empty record | Full `CpuInstructionDataFormatted` |
| `AutoStepSafe` | `offset` | Trace-safe auto-step |
| `AutoStepHarsh` | next offset after N bytes | Force-step N bytes, ignoring control flow |

Sources: [`Diz.Cpu.65816/src/Cpu.cs`]()

---

## `Cpu65C816<TByteSource>`: Type Constraints

The generic parameter `TByteSource` must implement all of the following interfaces. In production, this is always `SnesApi`.

```mermaid
graph LR
    TByteSource["TByteSource (constraint)"]
    TByteSource --> A["IRomByteFlagsGettable"]
    TByteSource --> B["IRomByteFlagsSettable"]
    TByteSource --> C["IRomSize"]
    TByteSource --> D["ISnesAddressConverter"]
    TByteSource --> E["ISteppable"]
    TByteSource --> F["IReadOnlyByteSource"]
    TByteSource --> G["ISnesIntermediateAddress"]
    TByteSource --> H["IInOutPointSettable"]
    TByteSource --> I["IInOutPointGettable"]
    TByteSource --> J["IReadOnlyLabels"]
    TByteSource --> K["ICommentTextProvider"]
    TByteSource --> L["IRegionProvider"]
```

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:8-22`]()

---

## Addressing Modes and Instruction Lengths

All 65816 addressing modes are defined in `Cpu65C816Constants.AddressMode`. Byte lengths are returned by the private `GetInstructionLength(AddressMode)` overload in [`Diz.Cpu.65816/src/CPU65C816.cs:450-487`]().

| Bytes | Addressing Modes |
|---|---|
| 1 | `Implied`, `Accumulator` |
| 2 | `Constant8`, `Immediate8`, `DirectPage`, `DirectPageXIndex`, `DirectPageYIndex`, `DirectPageSIndex`, `DirectPageIndirect`, `DirectPageXIndexIndirect`, `DirectPageIndirectYIndex`, `DirectPageSIndexIndirectYIndex`, `DirectPageLongIndirect`, `DirectPageLongIndirectYIndex`, `Relative8` |
| 3 | `Immediate16`, `Address`, `AddressXIndex`, `AddressYIndex`, `AddressIndirect`, `AddressXIndexIndirect`, `AddressLongIndirect`, `BlockMove`, `Relative16` |
| 4 | `Long`, `LongXIndex` |

Whether an immediate operand is `Immediate8` or `Immediate16` depends on the M and X CPU state flags stored per-byte. This is why `MarkAsOpcodeAndOperandsStartingAt` writes `MFlag` and `XFlag` to a byte **before** calling `GetInstructionLength` — the length result would differ otherwise. See [`Diz.Cpu.65816/src/CPU65C816.cs:129-135`]().

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:450-487`]()

---

## Intermediate Address Calculation

`GetIntermediateAddress(data, offset, resolve)` returns a **SNES address** (not a PC offset). When `resolve` is `true`, Direct Page modes add `GetDirectPage(offset)` into the result.

| Mode Group | Result (`resolve=false`) | Result (`resolve=true`) |
|---|---|---|
| `DirectPage` and variants | 1-byte operand as-is | `DirectPage + operand` |
| `DirectPageSIndex`, `DirectPageSIndexIndirectYIndex` | 1-byte operand | 1-byte operand (same) |
| `Address` / `AddressXIndex` / `AddressYIndex` / `AddressXIndexIndirect` | `(bank << 16) | word operand`; JSR/JMP use current PC bank, others use `DataBank` | same |
| `AddressIndirect`, `AddressLongIndirect` | 2-byte operand | same |
| `Long`, `LongXIndex` | 3-byte operand | same |
| `Relative8` | `(bank << 16) | ((PC+2 + (sbyte)operand) & 0xFFFF)` | same |
| `Relative16` | `(bank << 16) | ((PC+3 + (short)operand) & 0xFFFF)` | same |

Opcodes `0x20` (JSR), `0x4C` (JMP), `0x7C` (JMP X indirect), and `0xFC` (JSR X indirect) use the current instruction's bank rather than the Data Bank register.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:146-241`]()

---

## The `Step` Function

`Step` is the main forward-walk entry point.

```mermaid
flowchart TD
    A["Step(data, offset, branch, force, prevOffset)"]
    A --> B["GetCpuStateFor(offset, prevOffset)\nreturns opcode, dataBank, directPage, xFlag, mFlag"]
    B --> C["MarkAsOpcodeAndOperandsStartingAt(data, offset, ...)"]
    C --> D["MarkInOutPoints(data, offset)"]
    D --> E{"force == true\nOR opcode is not a jump/branch?"}
    E -- "yes" --> F["return offset + length (nextOffset)"]
    E -- "no" --> G["GetIntermediateAddress(data, offset, resolve=true)"]
    G --> H["ConvertSnesToPc(ia)"]
    H --> I{"iaNextOffsetPc >= 0?"}
    I -- "yes" --> J["return iaNextOffsetPc"]
    I -- "no" --> F
```

`GetCpuStateFor` (in [`Diz.Cpu.65816/src/SnesData.cs:701-743`]()) propagates CPU state forward by copying `DataBank`, `DirectPage`, `MFlag`, `XFlag` from `prevOffset` when available. It also handles `REP` (0xC2) and `SEP` (0xE2) inline to update the M/X flags immediately after the instruction at `offset`.

Opcodes that cause a branch/jump to be followed:

| Condition | Opcodes |
|---|---|
| Always followed | `0x4C` JMP, `0x5C` JML, `0x80` BRA, `0x82` BRL |
| Only when `branch=true` | `0x10` BPL, `0x30` BMI, `0x50` BVC, `0x70` BVS, `0x90` BCC, `0xB0` BCS, `0xD0` BNE, `0xF0` BEQ, `0x20` JSR, `0x22` JSL |

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:27-47`](), [`Diz.Cpu.65816/src/SnesData.cs:701-743`]()

---

## `MarkAsOpcodeAndOperandsStartingAt`

For each byte in the instruction at `offsetToMarkAsOpcode` [`Diz.Cpu.65816/src/CPU65C816.cs:102-142`]():

1. Writes the supplied `DataBank`, `DirectPage`, `XFlag`, `MFlag` to that byte's metadata (if non-null).
2. Sets `FlagType.Opcode` on the first byte, then `FlagType.Operand` on all subsequent bytes.
3. Calls `GetInstructionLength` **only after** writing flags to the opcode byte, because M/X flags affect the length result.

Returns the total instruction byte count.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:102-142`]()

---

## `MarkInOutPoints` and `CalculateInOutPointsFromOffset`

`MarkInOutPoints` calls `CalculateInOutPointsFromOffset` then ORs the resulting flags into existing values via `data.SetInOutPoint` — flags are never cleared here.

`CalculateInOutPointsFromOffset` in [`Diz.Cpu.65816/src/CPU65C816.cs:49-100`]() sets:

| Flag | Applied to | Triggering condition |
|---|---|---|
| `ReadPoint` | IA offset | Opcode is a read/write/math instruction (opcode bit patterns `0x04`, `0x0F==0x01`, etc.) and not a jump |
| `EndPoint` | Current offset | RTI (`0x40`), JMP (`0x4C`), JML (`0x5C`), RTS (`0x60`), RTL (`0x6B`), JMP (`0x6C`/`0x7C`), BRA (`0x80`), BRL (`0x82`), STP (`0xDB`), JML (`0xDC`) |
| `OutPoint` | Current offset | Any jump/call/branch opcode with a valid IA |
| `InPoint` | IA offset | Same condition as `OutPoint` |

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:49-100`](), [`Diz.Cpu.65816/src/CPU65C816.cs:440-448`]()

---

## Instruction Formatting Pipeline

`GetInstructionStr` is a shortcut returning `GetInstructionData(...).FullGeneratedText`. `GetInstructionData` builds a `CpuInstructionDataFormatted` record containing `FullGeneratedText`, `OriginalNonOverridenOperand1/2`, and `OverriddenOperand1/2`.

```mermaid
flowchart TD
    A["GetInstructionData(data, offset)"]
    A --> B["GetAddressMode(data, offset)"]
    A --> C["GetInstructionFormatString(data, offset)"]
    A --> D["GetMnemonic(data, offset)"]
    B --> E{"AddressMode?"}
    E -- "BlockMove" --> F["op1 = byte at offset+1\nop2 = byte at offset+2\nnumDigits = 2 each"]
    E -- "Constant8/Immediate8/Immediate16" --> G["op1 = byte or word at offset+1\noverridesAllowed = true"]
    E -- "all others" --> H["FormatOperandAddress(data, offset)"]
    G --> I{"overridesAllowed\nAND special directive in comment?"}
    I -- "yes: text override" --> J["operandFinalStr1 = directive.TextToOverride"]
    I -- "yes: decimal format" --> K["operandFinalStr1 = operandValue.ToString()"]
    I -- "no" --> L["CreateHexStr(operandValue, numDigits)"]
    H --> M["GetFinalLabelExpressionToUse\nOR GetFormattedRawHexIa"]
    F --> N["string.Format(format, mnemonic, op1, op2)"]
    J --> N
    K --> N
    L --> N
    M --> N
    N --> O{"FlagType is Pointer16Bit\nor Pointer24Bit or Pointer32Bit?"}
    O -- "yes" --> P["GetPointerStr(data, offset)\noverrides finalStr"]
    O -- "no" --> Q["CpuInstructionDataFormatted\n(FullGeneratedText, ...)"]
    P --> Q
```

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:243-337`]()

### Mnemonic Size Hints

`GetMnemonic` appends a suffix based on `GetNumBytesToShow(mode)`. `Constant8`, `Relative8`, and `Relative16` modes never get a suffix.

| Bytes shown | Suffix appended |
|---|---|
| 1 | `.B` |
| 2 | `.W` |
| 3 | `.L` |
| other | (none) |

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:794-816`]()

### `FormatOperandAddress` — Priority Order

Used for all modes other than immediate and block-move. Evaluated in order:

1. **Special directive** — if the comment at this SNES address starts with `!!`, `CpuUtils.ParseCommentSpecialDirective` may inject raw text or suppress label lookup.
2. **Label expression** — `GetFinalLabelExpressionToUse`, which handles: direct label match at the IA, mirrored label search via `SearchForMirroredLabel`, Direct Page displacement expressions (`label-$100`), and context-aware label name overrides via `IRegion.ContextMappings`.
3. **Raw hex fallback** — `GetFormattedRawHexIa` prints the intermediate address as a hex constant.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:490-530`]()

### Comment Special Directives (`!!` Syntax)

`CpuUtils.ParseCommentSpecialDirective` in [`Diz.Cpu.65816/src/CpuUtils.cs`]() parses `!!`-prefixed strings from a byte's comment field, returning a `CpuUtils.OperandOverride` record:

| Directive | Effect |
|---|---|
| `!!o <text>` | Replace operand with literal `<text>` verbatim; no validation |
| `!!n` | Suppress label lookup; always print raw hex |
| `!!is` | Mark as `incsrc` region start |
| `!!ie` | Mark as `incsrc` region end |
| `!!fd` | Format the constant operand as decimal instead of hex |

Anything after a `;` in the comment is treated as a trailing comment and stripped before parsing.

Sources: [`Diz.Cpu.65816/src/CpuUtils.cs`]()

### Pointer Table Display

When the current byte has `FlagType.Pointer16Bit`, `Pointer24Bit`, or `Pointer32Bit`, `GetPointerStr` in [`Diz.Cpu.65816/src/CPU65C816.cs:363-411`]() overrides the formatted instruction text:

1. Walks backward to find the start of the contiguous pointer block (`SearchForRomOffsetBoundsOfPointerTableFrom`).
2. At bytes that fall on a stride boundary (every 2/3/4 bytes), shows the label at the IA if one exists, otherwise shows the raw hex pointer value.
3. Returns an empty string `""` (not `null`) for non-first bytes of a multi-byte pointer entry, suppressing any text output for those bytes.

Sources: [`Diz.Cpu.65816/src/CPU65C816.cs:339-411`]()

---

## Auto-Stepping Modes

### `AutoStepSafe`

Delegates to `AutoStepper65816<TByteSource>` in [`Diz.Cpu.65816/src/CPU65C816.cs:413-418`]():

```csharp
var cmd = new AutoStepper65816<TByteSource>(byteSource);
cmd.Run(offset);
return cmd.Offset;
```

`AutoStepper65816` follows control flow conservatively. It stops when it reaches a terminating opcode (RTS, RTL, RTI, unconditional JMP/JML/BRA/BRL) or revisits already-marked code. Safe for use during interactive disassembly.

### `AutoStepHarsh`

Implemented in `Cpu<TByteSource>` in [`Diz.Cpu.65816/src/Cpu.cs:48-61`]():

```
while newOffset < offset + amount:
    nextOffset = byteSource.Step(newOffset, branch=false, force=true, prevOffset)
    prevOffset = newOffset
    newOffset = nextOffset
```

`force=true` means jumps and branches are never followed — the disassembler advances linearly. Use when the boundary of a known code block is already established.

Sources: [`Diz.Cpu.65816/src/Cpu.cs:48-61`](), [`Diz.Cpu.65816/src/CPU65C816.cs:413-418`]()

---

## The `SnesApi` Class

`SnesApi` (in [`Diz.Cpu.65816/src/SnesData.cs:90-610`]()) is the concrete `TByteSource` used throughout production code. It wraps an `IData` instance and implements `ISnesData`, the full aggregate interface.

**`SnesApi` and its interface hierarchy**

```mermaid
classDiagram
    class ISnesApi_TData["ISnesApi~TData~"] {
        <<interface>>
        +Data : TData
        +CacheVerificationInfoFor(cache) void
    }
    class ISnesData {
        <<interface>>
    }
    class SnesApi {
        +Data : IData
        +GetFlag(i) FlagType
        +SetFlag(i, flag) void
        +GetDataBank(i) int
        +SetDataBank(i, dBank) void
        +GetDirectPage(i) int
        +GetMFlag(i) bool
        +GetXFlag(i) bool
        +ConvertPCtoSnes(offset) int
        +ConvertSnesToPc(address) int
        +Step(offset, branch, force, prevOffset) int
        +AutoStepSafe(offset) int
        +AutoStepHarsh(offset, count) int
        +GetIntermediateAddress(offset, resolve) int
        +GetInstructionStr(offset) string
        +GetInstructionData(offset) CpuInstructionDataFormatted
        +RescanInOutPoints() void
        +FixMisalignedFlags() int
        +NormalizeWramLabels() void
        +FindNextUnreachedBranchPointAfter(...) ValueTuple
        +DetectNextPointerTableFromAddressingModeUsageAfter(...) int
    }
    class IData {
        <<interface>>
    }
    ISnesApi_TData <|-- ISnesData
    ISnesData <|.. SnesApi
    SnesApi --> IData : "wraps Data"
```

Sources: [`Diz.Cpu.65816/src/SnesData.cs:55-97`]()

### `SnesApi` Delegation Table

| Method / Property | Delegates to |
|---|---|
| `GetFlag` / `SetFlag` | `Data.RomBytes[i].TypeFlag` |
| `GetDataBank` / `SetDataBank` | `Data.RomBytes[i].DataBank` |
| `GetDirectPage` / `SetDirectPage` | `Data.RomBytes[i].DirectPage` |
| `GetMFlag` / `SetMFlag` | `Data.RomBytes[i].MFlag` |
| `GetXFlag` / `SetXFlag` | `Data.RomBytes[i].XFlag` |
| `ConvertPCtoSnes` / `ConvertSnesToPc` | `RomUtil` static methods |
| `Step`, `AutoStepSafe`, `AutoStepHarsh` | `CpuDispatcher.Cpu(this, offset)` → `Cpu<SnesApi>` subclass |
| `GetIntermediateAddress` | `CpuDispatcher.Cpu(this, offset).GetIntermediateAddress(...)` |
| `GetInstructionStr` / `GetInstructionData` | `CpuDispatcher.Cpu(this, offset).GetInstructionStr/Data(...)` |
| `GetRomByte` / `GetRomWord` / `GetRomLong` | `Data.GetRomByte/Word/Long(offset)` |
| `Labels` | `Data.Labels` (as `IReadOnlyLabelProvider`) |

Sources: [`Diz.Cpu.65816/src/SnesData.cs:136-247`]()

### SNES-Specific Header Properties

| Property | Formula |
|---|---|
| `RomSettingsOffset` | `RomUtil.GetRomSettingOffset(RomMapMode)` |
| `RomComplementOffset` | `RomSettingsOffset + 0x07` |
| `RomChecksumOffset` | `RomComplementOffset + 2` |
| `CartridgeTitleStartingOffset` | `RomUtil.GetCartridgeTitleStartingRomOffset(RomSettingsOffset)` |
| `CartridgeTitleName` | Reads 21 bytes from `CartridgeTitleStartingOffset` via `RomUtil.GetCartridgeTitleFromBuffer` |
| `RomChecksum` | `GetRomWord(RomChecksumOffset)` |
| `RomComplement` | `GetRomWord(RomComplementOffset)` |

Sources: [`Diz.Cpu.65816/src/SnesData.cs:99-134`]()

---

## `SnesApiExtensions`

Static extension methods on `ISnesApi<IData>` in [`Diz.Cpu.65816/src/SnesData.cs:639-698`]() for bulk-marking a range of bytes:

| Method | Action |
|---|---|
| `MarkTypeFlag(offset, type, count)` | Sets `FlagType` on N bytes; also sets `DataBank` to the byte's own SNES bank for pointer types |
| `MarkDataBank(offset, db, count)` | Sets `DataBank` on N bytes |
| `MarkDirectPage(offset, dp, count)` | Sets `DirectPage` on N bytes |
| `MarkXFlag(offset, x, count)` | Sets `XFlag` on N bytes |
| `MarkMFlag(offset, m, count)` | Sets `MFlag` on N bytes |
| `MarkArchitecture(offset, arch, count)` | Sets `Architecture` on N bytes |
| `SetCartridgeTitle(utf8Title)` | Encodes to Shift-JIS, pads to 21 bytes, writes into ROM header |

Sources: [`Diz.Cpu.65816/src/SnesData.cs:639-698`]()

---

## Navigation Utilities

`SnesApi` exposes two `IMiscNavigable` search methods used by the GUI to help the user locate interesting areas:

**`FindNextUnreachedBranchPointAfter`** — Scans forward or backward from a starting offset looking for unreached bytes that are either:
- Immediately following a conditional branch or JSR/JSL opcode (the "untaken path"), or
- Flagged as `InPoint` with a confirmed `OutPoint` source that jumps to them.

Returns `(unreachedOffsetFound, iaSourceAddress)`.

**`DetectNextPointerTableFromAddressingModeUsageAfter`** — Scans for `Opcode`-marked bytes using `AddressXIndexIndirect` addressing mode (the typical pattern for `JSR (#table,X)`) whose IA is not yet marked as `Pointer16Bit`. Returns the PC offset of the first candidate pointer table found, or `-1`.

Sources: [`Diz.Cpu.65816/src/SnesData.cs:280-459`]()

---

## Utility Operations: `FixMisalignedFlags` and `NormalizeWramLabels`

Both are exposed on `SnesApi` as `IDataUtilities`.

**`FixMisalignedFlags`** (in [`Diz.Cpu.65816/src/SnesData.cs:485-533`]()) performs a single linear pass over all ROM bytes and corrects inconsistencies:

- `Opcode` byte whose following bytes are not `Operand` → re-marks them as `Operand`.
- `Operand` byte with no preceding `Opcode` → re-marks it as `Opcode` and re-scans from that position.
- Non-instruction multi-byte types (`Data16Bit`, `Pointer16Bit`, etc.) → fills all `n` bytes with the same flag.

Returns the number of bytes changed.

**`NormalizeWramLabels`** (in [`Diz.Cpu.65816/src/SnesData.cs:535-556`]()) moves labels defined at non-canonical WRAM mirror addresses to the canonical `$7E`/`$7F` equivalent, skipping any that would collide with an existing label.

Sources: [`Diz.Cpu.65816/src/SnesData.cs:485-556`]()

---

## Service Registration

`DizCpu65816ServiceRoot` in [`Diz.Cpu.65816/src/ServiceRegistration.cs`]() is the LightInject `ICompositionRoot` for this module. It registers:

| Service | Implementation | Notes |
|---|---|---|
| `IAddRomDataCommand` | `AddRomDataCommand` | |
| `IDataFactory` | `DataAddSnesApiDecorator` | Decorator — wraps existing `IDataFactory` to attach `SnesApi` to every created `IData` |
| `IData → ISnesData` | `SnesApi(data)` | Factory binding |
| `ImportRomSettings → IProjectFactoryFromRomImportSettings` | `SnesProjectFactoryFromRomImportSettings` | |
| `IProjectImportDefaultSettingsFactory` | `SnesDefaultSettingsFactory` | |
| `ISnesRomImportSettingsBuilder` | `SnesRomImportSettingsBuilder` | |
| `ISnesRomAnalyzer` | `SnesRomAnalyzer` | |
| `IVectorTableCache` | `CachedVectorTableEntries` | |
| `IMigration` (named `migrate_100_to_101`) | `MigrationBugfix050JapaneseText` | |
| `IMigration` (named `migrate_101_to_104`) | `MigrationNoOp` (×3) | Version chain no-ops |
| `ISampleDataFactory` | `SnesSampleRomDataFactory` | |
| `ISnesSampleProjectFactory` | `SnesSampleProjectFactory` | |

The `DataAddSnesApiDecorator` is the key registration: it ensures that any `IData` instance created through the container automatically has a `SnesApi` registered as its `IArchitectureApi`, making CPU operations available through the data model without requiring callers to hold a direct `SnesApi` reference.

Sources: [`Diz.Cpu.65816/src/ServiceRegistration.cs`]()

---

