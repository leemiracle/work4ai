<!-- source: DeepWiki mcp.deepwiki.com · repo 0xZ0F/Z0FCourse_ReverseEngineering · page 3 Assembly Language · fetched 2026-11-16 -->

# Assembly Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 3 - Assembly/3.1 Registers.md](Chapter 3 - Assembly/3.1 Registers.md)
- [Chapter 3 - Assembly/3.2 MemoryLayout.md](Chapter 3 - Assembly/3.2 MemoryLayout.md)
- [Chapter 3 - Assembly/3.5 CallingConventions.md](Chapter 3 - Assembly/3.5 CallingConventions.md)
- [Chapter 3 - Assembly/[ignore]/DataLayout.png](Chapter 3 - Assembly/[ignore]/DataLayout.png)
- [Chapter 5 - BasicReversing/5.2 FunctionCall.md](Chapter 5 - BasicReversing/5.2 FunctionCall.md)

</details>



This page provides a comprehensive overview of x64 Assembly language as it relates to reverse engineering on Windows systems. Assembly language is the foundation for understanding disassembled code when performing reverse engineering tasks. This document covers registers, memory organization, and function call mechanisms necessary for analyzing binary code.

For information about the binary number system and bit-level operations that underpin assembly, see [Binary Basics](#2).

## What Is Assembly Language?

Assembly language is the human-readable representation of machine code that a CPU executes. When you compile a program, the compiler translates high-level code into assembly instructions that are then converted to binary machine code.

In reverse engineering, when you don't have access to the source code, assembly is what you'll see in tools like x64dbg and Ghidra. Understanding assembly language allows you to determine what a program is doing at the machine level.

Consider this comparison between C code and its equivalent assembly:

```c
if(x == 4){
    func1();
}else{
    return;
}
```

```assembly
mov RAX, x      ; Load value of x into RAX
cmp RAX, 4      ; Compare RAX with 4
jne exit        ; Jump to exit if not equal
call func1      ; Call func1() function
exit:
ret             ; Return from function
```

Sources: [Chapter 3 - Assembly/3.1 Registers.md:6-25]()

## CPU Registers

Registers are small, high-speed storage locations directly inside the CPU. They store data being actively processed, including operands for calculations, memory addresses, and control information.

### Register Architecture

```mermaid
graph TD
    subgraph "x64 Register Architecture"
        REG["CPU Registers"] --> GPR["General Purpose Registers"]
        REG --> SPR["Special Purpose Registers"]
        
        GPR --> RAX["RAX (Accumulator)"]
        GPR --> RBX["RBX (Base)"]
        GPR --> RCX["RCX (Counter)"]
        GPR --> RDX["RDX (Data)"]
        GPR --> RSI["RSI (Source Index)"]
        GPR --> RDI["RDI (Destination Index)"]
        GPR --> RSP["RSP (Stack Pointer)"]
        GPR --> RBP["RBP (Base Pointer)"]
        GPR --> R8R15["R8-R15 (Extended)"]
        
        SPR --> RIP["RIP (Instruction Pointer)"]
        SPR --> XMM["XMM0-15 (Float Operations)"]
        SPR --> YMM["YMM0-15 (AVX Extensions)"]
    end
```

Sources: [Chapter 3 - Assembly/3.1 Registers.md:29-41]()

### General Purpose Registers (GPRs)

| Register | Common Name | Typical Usage | 
|----------|-------------|---------------|
| RAX | Accumulator | Function return values, general arithmetic |
| RBX | Base | Base pointer for memory access | 
| RCX | Counter | Loop counter, 1st function parameter |
| RDX | Data | I/O operations, 2nd function parameter |
| RSI | Source Index | Source in string operations, 3rd parameter |
| RDI | Destination Index | Destination in string operations, 4th parameter |
| RSP | Stack Pointer | Points to the top of the stack |
| RBP | Base Pointer | Points to the base of the current stack frame |
| R8-R15 | Extended Registers | Additional general-purpose storage, parameters |

While each register has a traditional purpose, they can be used for almost any general data storage with a few exceptions. RSP and RBP should generally be used only for their intended stack management purposes.

Sources: [Chapter 3 - Assembly/3.1 Registers.md:31-46]()

### Instruction Pointer (RIP)

The RIP register holds the memory address of the next instruction to be executed. It is a critical register for program execution flow and is automatically updated after each instruction. It cannot be directly modified except through control flow instructions (jumps, calls, returns).

Sources: [Chapter 3 - Assembly/3.1 Registers.md:47-48]()

### Register Size Breakdown

x64 registers can be accessed in various sizes:

```mermaid
graph TD
    subgraph "Register Size Breakdown"
        RAX["RAX (Full 64 bits/8 bytes)"] --> EAX["EAX (Lower 32 bits/4 bytes)"]
        EAX --> AX["AX (Lower 16 bits/2 bytes)"]
        AX --> AH["AH (Upper 8 bits of AX)"]
        AX --> AL["AL (Lower 8 bits of AX)"]
    end
```

For example, if RAX contains `0x0123456789ABCDEF`:
- RAX refers to the full `0x0123456789ABCDEF`
- EAX refers to `0x89ABCDEF` (lower 32 bits)
- AX refers to `0xCDEF` (lower 16 bits)
- AH refers to `0xCD` (upper 8 bits of AX)
- AL refers to `0xEF` (lower 8 bits of AX)

The "E" prefix stands for "extended" (32-bit), while the "R" prefix stands for "register" (64-bit).

Sources: [Chapter 3 - Assembly/3.1 Registers.md:50-60]()

### Floating-Point Registers

For floating-point operations, x64 architecture uses specialized registers:

- **XMM0-XMM15**: 128-bit registers that can hold:
  - 4 single-precision (32-bit) float values
  - 2 double-precision (64-bit) float values

- **YMM0-YMM15**: 256-bit registers (extensions of XMM registers) that can hold:
  - 8 single-precision float values
  - 4 double-precision float values

XMM registers are the lower half of the corresponding YMM registers.

Sources: [Chapter 3 - Assembly/3.1 Registers.md:65-71]()

## Memory Layout

Memory in a running program is organized into several distinct sections, each with a specific purpose.

### Memory Organization

```mermaid
graph TD
    subgraph "Memory Layout in x64 Windows"
        MEM["Process Memory"] --> LOWADDR["Low Memory Addresses"]
        MEM --> HIGHADDR["High Memory Addresses"]
        
        LOWADDR --> STACK["Stack (Grows Downward)"]
        STACK --> STACKFRAME["Stack Frames"]
        
        HIGHADDR --> HEAP["Heap (Grows Upward)"]
        HIGHADDR --> DATA[".data (Initialized Globals)"]
        HIGHADDR --> BSS[".bss (Uninitialized Globals)"]
        HIGHADDR --> TEXT[".text (Code)"]
        HIGHADDR --> PEB["Process Environment Block"]
        HIGHADDR --> TEB["Thread Environment Block"]
    end
```

Sources: [Chapter 3 - Assembly/3.2 MemoryLayout.md:4-10](), [Chapter 3 - Assembly/3.2 MemoryLayout.md:28-33]()

### Memory Sections

1. **Stack**: Holds non-static local variables, function parameters, return addresses. The stack grows downward toward lower memory addresses when data is pushed onto it.

2. **Heap**: Contains dynamically allocated data that can be uninitialized at first. The heap grows upward toward higher memory addresses.

3. **.data**: Contains global and static data initialized to non-zero values.

4. **.bss**: Contains global and static data that is uninitialized or initialized to zero.

5. **.text**: Contains the program's executable code.

6. **PEB (Process Environment Block)**: Stores information about the process and loaded modules. Contains the "BeingDebugged" flag used to detect debugging.

7. **TEB (Thread Environment Block)**: Stores information about the currently running thread(s).

Sources: [Chapter 3 - Assembly/3.2 MemoryLayout.md:4-10](), [Chapter 3 - Assembly/3.2 MemoryLayout.md:30-33]()

### Stack Frames

When a function is called, a stack frame is created to manage the function's execution context:

```mermaid
graph TD
    subgraph "Stack Frame Structure"
        SF["Stack Frame"] --> LV["Local Variables (Top of Frame)"]
        SF --> SBP["Saved Base Pointer (RBP)"]
        SF --> RA["Return Address"]
        SF --> FP["Function Parameters (Bottom of Frame)"]
    end
```

The stack is a "last-in-first-out" (LIFO) structure. When a function is called:
1. The return address (next instruction after the call) is saved on the stack
2. The current base pointer (RBP) is saved
3. RBP is updated to point to the new stack frame
4. Space is allocated for local variables

When the function returns, this process is reversed to restore the calling function's context.

Sources: [Chapter 3 - Assembly/3.2 MemoryLayout.md:42-65]()

### Endianness

Endianness refers to the order in which bytes are stored in memory:

- **Big Endian**: Most significant byte is stored first
  - Example: `0xDEADBEEF` stored as `DE AD BE EF`
  
- **Little Endian**: Least significant byte is stored first
  - Example: `0xDEADBEEF` stored as `EF BE AD DE`

x86/x64 systems use little-endian byte ordering, which is important to understand when examining data in memory during reverse engineering.

Sources: [Chapter 3 - Assembly/3.2 MemoryLayout.md:69-78]()

## Calling Conventions

Calling conventions define how functions receive parameters, return values, and manage registers and stack space. The Windows x64 platform uses a specific calling convention known as "fastcall."

### Windows x64 Calling Convention (Fastcall)

```mermaid
graph TD
    subgraph "Windows x64 Calling Convention"
        CC["Function Call Mechanism"] --> PP["Parameter Passing"]
        CC --> RV["Return Values"]
        CC --> RP["Register Usage"]
        
        PP --> INT["Integer/Pointer Parameters"]
        INT --> P1["1st: RCX"]
        INT --> P2["2nd: RDX"]
        INT --> P3["3rd: R8"]
        INT --> P4["4th: R9"]
        INT --> P5PLUS["5th+: Stack [RSP+0x20], [RSP+0x28], etc."]
        
        PP --> FP["Floating-Point Parameters"]
        FP --> FP1["1st: XMM0"]
        FP --> FP2["2nd: XMM1"]
        FP --> FP3["3rd: XMM2"]
        FP --> FP4["4th: XMM3"]
        
        RV --> INTRET["Integer/Pointer: RAX"]
        RV --> FPRET["Float/Double: XMM0"]
        
        RP --> VOL["Volatile (Caller-Saved)"]
        VOL --> VOLREGS["RAX, RCX, RDX, R8-R11"]
        
        RP --> NVOL["Non-Volatile (Callee-Saved)"]
        NVOL --> NVOLREGS["RBX, RBP, RDI, RSI, RSP, R12-R15"]
    end
```

Sources: [Chapter 3 - Assembly/3.5 CallingConventions.md:10-24]()

#### Key Aspects of x64 Windows Fastcall

1. **Parameter Passing**:
   - First four non-floating point parameters: RCX, RDX, R8, R9
   - First four floating-point parameters: XMM0, XMM1, XMM2, XMM3
   - Additional parameters are pushed onto the stack
   - Space for at least 4 parameters (32 bytes) is always reserved on the stack

2. **Return Value**:
   - Integer or pointer return values: RAX
   - Floating-point return values: XMM0

3. **Register Preservation**:
   - Volatile registers (caller must save if needed): RAX, RCX, RDX, R8, R9, R10, R11
   - Non-volatile registers (callee must preserve): RBX, RBP, RDI, RSI, RSP, R12, R13, R14, R15

4. **Stack Management**:
   - The caller is responsible for allocating stack space for parameters
   - The caller must allocate space for at least 4 parameters even if fewer are used

5. **Member Functions**:
   - Class/struct member functions have an implicit first parameter for the "this" pointer, passed in RCX

Sources: [Chapter 3 - Assembly/3.5 CallingConventions.md:13-24]()

### Example: Function Call in Assembly

Here's how parameters are passed to a function in x64 assembly:

```assembly
MOV DWORD PTR SS:[RSP + 0x38], 0x8  ; 8th parameter
MOV DWORD PTR SS:[RSP + 0x30], 0x7  ; 7th parameter
MOV DWORD PTR SS:[RSP + 0x28], 0x6  ; 6th parameter
MOV DWORD PTR SS:[RSP + 0x20], 0x5  ; 5th parameter
MOV R9D, 0x4                        ; 4th parameter
MOV R8D, 0x3                        ; 3rd parameter
MOV EDX, 0x2                        ; 2nd parameter
MOV ECX, 0x1                        ; 1st parameter
CALL function                       ; Call the function
```

Note that the first four parameters are passed via registers (RCX, RDX, R8, R9), while additional parameters are placed on the stack at offsets from RSP.

Sources: [Chapter 3 - Assembly/3.5 CallingConventions.md:35-46](), [Chapter 5 - BasicReversing/5.2 FunctionCall.md:18-38]()

## Stack Access in Functions

Local variables and parameters in a function are typically accessed relative to RSP (stack pointer) or RBP (base pointer):

1. **Parameters**:
   - First 4 parameters have space reserved on stack but are passed via registers
   - 5th parameter is at RSP+0x20
   - 6th parameter is at RSP+0x28
   - And so on...

2. **Local Variables**:
   - Accessed at negative offsets from RBP (when RBP is used as frame pointer)
   - Or at positive offsets from RSP when RBP is used for other purposes

In x64 code, RBP is sometimes used as a general-purpose register rather than a frame pointer, with all stack access done relative to RSP.

Sources: [Chapter 3 - Assembly/3.5 CallingConventions.md:26-34](), [Chapter 3 - Assembly/3.2 MemoryLayout.md:105-106]()

## Practical Application in Reverse Engineering

Understanding assembly language is crucial for reverse engineering tasks such as:

1. **Function Analysis**: Identifying function boundaries, parameters, and return values
2. **Control Flow Analysis**: Understanding conditional statements and loops
3. **Data Structure Recovery**: Determining how data is organized and accessed
4. **Algorithm Identification**: Recognizing common programming patterns
5. **Vulnerability Research**: Finding security weaknesses in code

For detailed information on applying assembly knowledge to real-world reverse engineering, see [Basic Reversing](#5) and [DLL Reverse Engineering](#5.1).

Sources: [Chapter 5 - BasicReversing/5.2 FunctionCall.md:1-43]()

## Memory Data Storage

Data is written into allocated memory from lower to higher addresses (left to right, top to bottom), similar to how English text is written. The first byte of data is stored at the base address, with subsequent bytes at higher addresses.

For example, for data "12345678" where each number is 2 bytes, the data would be stored as:
- 1 at offset 0x0
- 2 at offset 0x2
- 3 at offset 0x4
- 4 at offset 0x6
- and so on...

This is in contrast to how space for variables is allocated (from higher to lower addresses). Understanding this distinction is critical when analyzing memory structures in reverse engineering.

Sources: [Chapter 3 - Assembly/3.2 MemoryLayout.md:79-103]()

## Conclusion

Assembly language is the foundation of reverse engineering. By understanding registers, memory layout, and calling conventions, you can analyze compiled programs even without access to source code. This knowledge allows you to determine what a program is doing at the machine level and how it interacts with the system.

The concepts covered in this page will be applied throughout the course, from basic static analysis to more complex dynamic analysis using debuggers like x64dbg.

---

