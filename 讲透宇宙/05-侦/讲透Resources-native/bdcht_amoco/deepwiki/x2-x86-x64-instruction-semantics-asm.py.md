<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · extra page x86/x64 Instruction Semantics (asm.py) · fetched 2026-11-16 -->

# x86/x64 Instruction Semantics (asm.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/x64/asm.py](amoco/arch/x64/asm.py)
- [amoco/arch/x86/asm.py](amoco/arch/x86/asm.py)
- [amoco/arch/x86/hw.py](amoco/arch/x86/hw.py)
- [amoco/arch/x86/structs.py](amoco/arch/x86/structs.py)

</details>



This leaf page details the implementation of instruction semantics for x86 and x64 architectures within `amoco/arch/x86/asm.py` and `amoco/arch/x64/asm.py`. These modules define the translation rules mapping decoded instruction objects (`i`) to state transformations over a functional map (`fmap`), capturing arithmetic, flag updates, control flow transfers, string operations, and system-level mechanisms.

---

## 1. The Functional Map (`fmap`) and Execution State Management

The core abstraction of instruction semantics in Amoco is the `fmap` (functional map), which represents the state of machine registers, memory locations, instruction pointers (`eip` / `rip`), and processor flags (`eflags` / `rflags`). Semantic handlers (`i_*` functions) receive an instruction instance `i` and mutate or update the `fmap`.

Stack manipulation relies on architectural helper functions `push` and `pop` which adjust stack pointers (`esp` / `rsp`) and read/write stack memory zones:

- `push(fmap, x)` decrements the stack pointer by the length of operand `x` and writes `x` to memory at the stack address using stack segment registers (`ss`) [amoco/arch/x86/asm.py:20-23](), [amoco/arch/x64/asm.py:24-27]().
- `pop(fmap, l, sz=0)` reads from stack memory into destination `l` and increments the stack pointer [amoco/arch/x86/asm.py:25-30](), [amoco/arch/x64/asm.py:29-32]().
- `_r32_zx64(op1, x)` handles 32-bit register zero-extension rules to 64-bit general-purpose registers in x64 mode [amoco/arch/x64/asm.py:62-67]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction Decoding"]
        B["Stack Push Operation"]
        C["Register / Flag State"]
    end
    subgraph "Code Entity Space"
        D["amoco/arch/core.py"]
        E["amoco/arch/x64/asm.py::push"]
        F["amoco/arch/x64/env.py"]
        G["amoco/arch/x64/asm.py::i_RET"]
    end
    A --> D
    B --> E
    C --> F
    C --> G
```
*(Sources: `amoco/arch/x64/asm.py` [24-33](), `amoco/arch/x64/env.py` [7-12]())*

Sources: `amoco/arch/x86/asm.py` [20-30](), `amoco/arch/x64/asm.py` [24-67]()

---

## 2. Arithmetic, Flags, and Binary Coded Decimal (BCD)

Arithmetic and logical operations leverage computer algebra system (CAS) primitives like `AddWithCarry`, `SubWithBorrow`, `ROL`, and `ROR` [amoco/arch/x64/asm.py:13-14](), [amoco/arch/x86/asm.py:10](). Flags such as carry (`cf`), zero (`zf`), overflow (`of`), auxiliary carry (`af`), parity (`pf`), and sign (`sf`) are explicitly updated.

Parity and half-carry/half-borrow helpers compute bitwise evaluations:
- `parity(x)` / `parity8(x)` compute bit parity across operands [amoco/arch/x64/asm.py:35-48](), [amoco/arch/x86/asm.py:32-44]().
- `halfcarry` and `halfborrow` evaluate nibble-level carries for BCD operations [amoco/arch/x64/asm.py:51-58](), [amoco/arch/x86/asm.py:47-54]().

x86 legacy BCD instructions are fully implemented in `amoco/arch/x86/asm.py`:

| Handler | Description | Source Reference |
| :--- | :--- | :--- |
| `i_AAA` | ASCII adjust after addition | `[amoco/arch/x86/asm.py:58-66]()` |
| `i_DAA` | Decimal adjust after addition | `[amoco/arch/x86/asm.py:68-81]()` |
| `i_AAS` | ASCII adjust after subtraction | `[amoco/arch/x86/asm.py:83-92]()` |
| `i_DAS` | Decimal adjust after subtraction | `[amoco/arch/x86/asm.py:94-107]()` |
| `i_AAD` | ASCII adjust before division | `[amoco/arch/x86/asm.py:109-119]()` |
| `i_AAM` | ASCII adjust after multiplication | `[amoco/arch/x86/asm.py:121-130]()` |

```mermaid
graph TD
    subgraph "Execution Data Flow"
        H["Instruction i"] --> I["Semantic Handler i_DAA"]
        I --> J["AddWithCarry / SubWithBorrow"]
        J --> K["Update fmap: al, cf, af"]
    end
```
*(Sources: `amoco/arch/x86/asm.py` [68-81]())*

Sources: `amoco/arch/x86/asm.py` [32-136](), `amoco/arch/x64/asm.py` [35-67]()

---

## 3. Control Flow and Stack Operations

Control flow instructions modify the instruction pointer (`eip` or `rip`) and manage procedure linkage frames.

- `i_RET`: Pops the return address from the stack into `ip`/`eip`/`rip`, optionally adjusting the stack pointer by an immediate operand (e.g., `ret imm16`) [amoco/arch/x86/asm.py:187-196](), [amoco/arch/x64/asm.py:107-109]().
- `i_LEAVE`: Implements stack frame teardown (`mov esp, ebp; pop ebp`) [amoco/arch/x86/asm.py:181-185](), [amoco/arch/x64/asm.py:101-105]().
- `i_ENTER`: Allocates a stack frame with nesting level support [amoco/arch/x86/asm.py:161-178]().
- `i_HLT`: Sets the instruction pointer to a top-level symbolic value `top()` representing processor halt state [amoco/arch/x86/asm.py:198-200](), [amoco/arch/x64/asm.py:111-113]().

Sources: `amoco/arch/x86/asm.py` [161-200](), `amoco/arch/x64/asm.py` [101-113]()

---

## 4. String and I/O Operations

String primitives (`INS`, `OUTS`, `CMPS`, `SCAS`, `LODS`, `STOS`) handle repeated memory transfers using address size modifiers (`adrsz`), counters (`ecx`/`rcx`), direction flags (`df`), and segment registers.

- `_ins_(i, fmap, l)` and `_outs_(i, fmap, l)` manage port input/output streams, invoking hardware hooks defined in `amoco/arch/x86/hw.py` [amoco/arch/x86/asm.py:205-255](), [amoco/arch/x64/asm.py:116-164]().
- When the `rep` prefix is active, conditional tests (`tst`) handle loop counter decrements and conditional branch updates based on `ecx` / `rcx` exhaustion [amoco/arch/x64/asm.py:116-128]().

```mermaid
graph TD
    subgraph "String Operation Processing"
        L["Instruction with REP prefix"] --> M["Check adrsz and ecx/rcx counter"]
        M --> N["Perform Memory / Port Transfer"]
        N --> O["Update Source/Destination Register via df flag"]
        O --> P["Update rip/eip and loop counter"]
    end
```
*(Sources: `amoco/arch/x86/asm.py` [205-221](), `amoco/arch/x64/asm.py` [116-128]())*

Sources: `amoco/arch/x86/asm.py` [205-255](), `amoco/arch/x64/asm.py` [116-164]()

---

## 5. Protected Mode, System Structures, and Descriptors

Protected mode, Global/Interrupt Descriptor Tables (GDT/IDT), Task State Segments (TSS), and paging structures are formalized using declarative structure definitions in `amoco/arch/x86/structs.py`. These classes inherit from `StructFormatter` and `StructDefine`:

- **Descriptors & Tables**: `struct_gdtr`, `gdt_entry_t`, `struct_idtr`, `idt_entry_t` parse segment selector limits, base addresses, privilege levels (`dpl`), and gate types [amoco/arch/x86/structs.py:6-163]().
- **Task State Segments**: `tss16_entry_t` and `tss32_entry_t` layout task switch register contexts [amoco/arch/x86/structs.py:192-248]().
- **Paging**: `CR3`, `PDE`, and `PTE` decode page directory and table entries for virtual-to-physical address translation [amoco/arch/x86/structs.py:254-290]().

Sources: `amoco/arch/x86/structs.py` [1-290]()

---

