<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · extra page x86/x64 Instruction Specifications · fetched 2026-11-16 -->

# x86/x64 Instruction Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/__init__.py](amoco/__init__.py)
- [amoco/arch/x64/spec_ia32e.py](amoco/arch/x64/spec_ia32e.py)
- [amoco/arch/x64/utils.py](amoco/arch/x64/utils.py)
- [amoco/arch/x86/spec_ia32.py](amoco/arch/x86/spec_ia32.py)
- [amoco/arch/x86/utils.py](amoco/arch/x86/utils.py)

</details>



The scope of this page covers the instruction decoding specifications for the IA-32 (`amoco/arch/x86/spec_ia32.py` [amoco/arch/x86/spec_ia32.py:1-191]()) and IA-32e/x64 (`amoco/arch/x64/spec_ia32e.py` [amoco/arch/x64/spec_ia32e.py:1-206]()) backends within the `amoco` framework. It details how raw byte streams are parsed into structured instruction objects using custom `ispec` extensions, instruction prefix groups, REX prefix parsing, ModRM/SIB decoding routines, and attribute-based preconditions.

---

## 1. Custom Instruction Specification Decorator (`ispec_ia32`)

The `amoco` core architecture provides a base `ispec` class for pattern-matching bit strings. For x86 and x64 architectures, `amoco/arch/x64/utils.py` [amoco/arch/x64/utils.py:18-32]() and `amoco/arch/x86/utils.py` [amoco/arch/x86/utils.py:14-31]() redefine this decorator as `ispec_ia32`. 

This specialized decorator translates Intel-style ModRM shorthand notation (such as `/r` or `/0` through `/7`) into explicit bit fields (`RM(3)`, `REG(3)`, `Mod(2)`) before passing the format string down to the underlying `ispec` parser.

```mermaid
graph TD
    A["RawFormatString"] --> B["ispec_ia32.__init__"]
    B --> C{"Contains Slash?"}
    C -->|"/r"| D["Replace with RM(3) REG(3) Mod(2) ~data(*)"]
    C -->|"/0-/7"| E["Replace with RM(3) OpcodeBits(3) Mod(2) ~data(*)"]
    C -->|"None"| F["Keep Format As-Is"]
    D --> G["ispec.__init__"]
    E --> G
    F --> G

    sub:Sources
    %% amoco/arch/x64/utils.py:18-32
```
Sources: `amoco/arch/x64/utils.py:18-32` [amoco/arch/x64/utils.py:18-32]()

---

## 2. Prefix Groups and REX Prefix Handling

Instruction prefixes are processed before opcode decoding occurs. Prefixes are categorized into groups (Group 1 through Group 4) and tracked in the instruction's `misc` dictionary via helper functions defined in `amoco/arch/x64/spec_ia32e.py` [amoco/arch/x64/spec_ia32e.py:39-88]() and `amoco/arch/x86/spec_ia32.py` [amoco/arch/x86/spec_ia32.py:39-77]().

### Prefix Groups
* **Group 1**: Lock and Repeat prefixes (`0xf0`, `0xf2`, `0xf3`) handled by `prefix_grp1` [amoco/arch/x64/spec_ia32e.py:50-55]().
* **Group 2**: Segment override prefixes (`0x26`, `0x2e`, `0x36`, `0x3e`, `0x64`, `0x65`) handled by `prefix_grp2` [amoco/arch/x64/spec_ia32e.py:57-64]().
* **Group 3**: Operand-size override prefix (`0x66`) handled by `prefix_grp3` [amoco/arch/x64/spec_ia32e.py:67-72]().
* **Group 4**: Address-size override prefix (`0x67`) handled by `prefix_grp4` [amoco/arch/x64/spec_ia32e.py:74-81]().

### REX Prefixes (x64)
In 64-bit mode (`spec_ia32e.py`), REX prefixes (`0x40` to `0x4f`) are parsed by `prefix_REX` [amoco/arch/x64/spec_ia32e.py:83-88]():
```python
@ispec_ia32("8>[ B X R W 0010 ]+", _pfx=("REX", True))
def prefix_REX(obj, B, X, R, W, _pfx):
    if obj.misc["REX"] is not None:
        raise InstructionError(obj)
    obj.misc["REX"] = (W, R, X, B)
```
The REX tuple `(W, R, X, B)` extends register access and operand sizes (e.g., enabling 64-bit operands when `W=1`, or accessing extended registers via `R`, `X`, and `B` bits). Functions such as `getregR`, `getregRW`, `getregRB`, and `getregB` in `amoco/arch/x64/utils.py` [amoco/arch/x64/utils.py:48-81]() use these values to map register indices correctly.

Sources: `amoco/arch/x64/spec_ia32e.py:39-88` [amoco/arch/x64/spec_ia32e.py:39-88](), `amoco/arch/x64/utils.py:48-81` [amoco/arch/x64/utils.py:48-81]()

---

## 3. ModRM and SIB Decoding Engine

The `getModRM` function [amoco/arch/x64/utils.py:84-170]() bridges opcode byte streams and memory/register operands. It handles register-to-register operations, SIB (Scale-Index-Base) bytes, displacement values, and RIP-relative addressing.

```mermaid
graph TD
    A["getModRM(obj, Mod, RM, data)"] --> B{"Mod == 0b11?"}
    B -->|Yes| C["Return Register Operand"]
    B -->|No| D{"Address Size != 16 and RM == 0b100?"}
    D -->|Yes| E["Extract SIB Byte & Compute Index/Base"]
    D -->|No| F["Decode Base Register directly"]
    E --> G["Check RIP-Relative / Disp32 / Base Displacements"]
    F --> G
    G --> H["Read Displacement Bytes (Mod 01 / 10)"]
    H --> I["Return env.mem(...) and remaining data"]

    sub:Sources
    %% amoco/arch/x64/utils.py:84-170
```
Sources: `amoco/arch/x64/utils.py:84-170` [amoco/arch/x64/utils.py:84-170]()

### Key ModRM Behaviors:
1. **Register Direct (`Mod == 0b11`)**: Delegates to `getregB` [amoco/arch/x64/utils.py:92-94]().
2. **SIB Byte Parsing**: When `adrsz != 16` and `RM == 0b100`, the next byte is consumed as an SIB byte to extract base, index, and scale factor (`ss = 1 << sib[6:8].int()`) [amoco/arch/x64/utils.py:96-106]().
3. **RIP-Relative Addressing**: When `Mod == 0` and `RM == 0b101` in 64-bit mode, the base register is set to `env.rip` with a default `env.cs` segment [amoco/arch/x64/utils.py:124-129]().
4. **Displacements**: Consumes 8-bit or 32-bit displacement values based on the `Mod` bits and sign-extends them to match the address size [amoco/arch/x64/utils.py:145-163]().

Sources: `amoco/arch/x64/utils.py:84-170` [amoco/arch/x64/utils.py:84-170]()

---

## 4. Instruction Preconditions

Because many x86/x64 opcodes overlap depending on prefixes (`rep`, `repne`, operand sizes) or CPU operating modes, spec definitions rely on precondition functions (`__obj` parameter in `@ispec_ia32`).

Examples of precondition checks defined in `amoco/arch/x64/spec_ia32e.py` [amoco/arch/x64/spec_ia32e.py:90-134]() and `amoco/arch/x86/spec_ia32.py` [amoco/arch/x86/spec_ia32.py:82-118]() include:
* `precond_rep(obj)`: Ensures the `rep` (`0xf3`) prefix is active [amoco/arch/x64/spec_ia32e.py:90-91]().
* `precond_norep(obj)`: Ensures no `rep` prefix is present [amoco/arch/x64/spec_ia32e.py:94-95]().
* `precond_opdsz(obj)`: Checks operand size override flags [amoco/arch/x64/spec_ia32e.py:98-99]().
* `precond_REX(obj)` / `precond_W1(obj)`: Validates the presence of a REX prefix or `REX.W = 1` for 64-bit operations [amoco/arch/x64/spec_ia32e.py:119-128]().

```mermaid
graph LR
    A["Raw Opcode Byte"] --> B["Precondition Filter"]
    B -->|precond_rep| C["Match PAUSE Instruction"]
    B -->|precond_norep| D["Match NOP Instruction"]
    B -->|precond_W1| E["Match 64-bit width variant"]
    B -->|precond_opdsz| F["Match 16-bit operand variant"]

    sub:Sources
    %% amoco/arch/x64/spec_ia32e.py:90-134
```
Sources: `amoco/arch/x64/spec_ia32e.py:90-134` [amoco/arch/x64/spec_ia32e.py:90-134](), `amoco/arch/x86/spec_ia32.py:82-118` [amoco/arch/x86/spec_ia32.py:82-118]()

---

