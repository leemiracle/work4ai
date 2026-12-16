<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · extra page ARM Backend · fetched 2026-11-16 -->

# ARM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/arch/arm/gadget-asm_arm.s](engine/jni/arch/arm/gadget-asm_arm.s)
- [engine/jni/arch/arm/gadget_arm.cc](engine/jni/arch/arm/gadget_arm.cc)
- [engine/jni/arch/arm/gadget_arm.h](engine/jni/arch/arm/gadget_arm.h)
- [engine/jni/arch/x86/gadget_x86.h](engine/jni/arch/x86/gadget_x86.h)

</details>



## Purpose and Scope

Section 3.3.2 describes the ARM architecture-specific backend components of ProbeDroid's native engine (`libProbeDroid.so`). These components handle architecture-dependent low-level operations including Thread Local Storage (TLS) exception delivery management, ARM assembly trampolines, stack frame crafting for ART quick instrumentation, parameter extraction, and return value marshalling according to the ARM EABI v7a calling convention. The implementation spans `engine/jni/arch/arm/gadget_arm.cc` [engine/jni/arch/arm/gadget_arm.cc:1-149](), `engine/jni/arch/arm/gadget_arm.h` [engine/jni/arch/arm/gadget_arm.h:1-96](), and `engine/jni/arch/arm/gadget-asm_arm.s` [engine/jni/arch/arm/gadget-asm_arm.s:1-103]().

---

## TLS Deliver-Exception Get and Set

ProbeDroid manages ART exception delivery across threads by storing exception hooks within Thread Local Storage (TLS). The ARM backend defines the TLS offset constant `TLS_OFST_DELIVER_EXCEPTION` at `0x234` [engine/jni/arch/arm/gadget-asm_arm.s:27-27]().

Two assembly functions manage this TLS slot:
* `GetFuncDeliverException`: Reads the deliver-exception function pointer from the thread pointer held in register `r9` at offset `0x234`, storing the result into the memory location pointed to by `r0` [engine/jni/arch/arm/gadget-asm_arm.s:33-37]().
* `SetFuncDeliverException`: Stores the function pointer passed in `r0` into the thread TLS slot at `r9 + 0x234` [engine/jni/arch/arm/gadget-asm_arm.s:40-43]().

### Diagram: TLS Exception Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Thread TLS Access"] --> B["Get Exception Deliver Function"]
    A --> C["Set Exception Deliver Function"]
  end
  subgraph "Code Entity Space"
    B --> D["GetFuncDeliverException"]
    C --> E["SetFuncDeliverException"]
    D --> F["TLS_OF_DELIVER_EXCEPTION"]
    E --> F
  end
```
*Sources: [engine/jni/arch/arm/gadget-asm_arm.s:27-43]()*

---

## ARM Assembly Trampolines and Stack Frame Crafting

Assembly trampolines bridge ART execution flows to ProbeDroid's C++ native instrumentation engine.

* `ComposeInstrumentGadgetTrampoline`: Preserves the link register (`lr`), invokes `ComposeInstrumentGadget`, and restores execution flow [engine/jni/arch/arm/gadget-asm_arm.s:46-54]().
* `ArtQuickInstrumentTrampoline`: Crafts the stack frame required when intercepting ART quick compiled methods. It pushes `r0`-`r3` and `lr`, allocates stack space, populates arguments for `ArtQuickInstrument`, invokes the instrumentation handler, and restores the stack layout [engine/jni/arch/arm/gadget-asm_arm.s:57-95]().
* `ArtQuickDeliverExceptionTrampoline`: Wraps the invocation of `ArtQuickDeliverException` [engine/jni/arch/arm/gadget-asm_arm.s:98-103]().

### Diagram: Trampoline Execution Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    AA["ART Quick Code Entrypoint"] --> AB["Method Interception"]
  end
  subgraph "Code Entity Space"
    AB --> AC["ArtQuickInstrumentTrampoline"]
    AC --> AD["ArtQuickInstrument"]
    AC --> AE["ArtQuickDeliverExceptionTrampoline"]
  end
```
*Sources: [engine/jni/arch/arm/gadget-asm_arm.s:46-103]()*

---

## ARM Marshalling (`InputMarshaller` and `OutputMarshaller`)

Method arguments and return values are marshalled according to the ARM calling convention by `InputMarshaller` and `OutputMarshaller` [engine/jni/arch/arm/gadget_arm.h:48-94]().

### Input Extraction
`InputMarshaller::Extract` processes an input type vector against the ARM register and stack layout [engine/jni/arch/arm/gadget_arm.cc:60-116](). 
* `r0` holds the `jmethodID` [engine/jni/arch/arm/gadget_arm.h:66-69]().
* `r1` holds the receiver object pointer [engine/jni/arch/arm/gadget_arm.h:61-64]().
* `r2` and `r3` hold subsequent arguments or primitive values.
* Stack arguments are accessed through `stack_` offset by `kStackAlignment = 4` [engine/jni/arch/arm/gadget_arm.h:56-72]().
* Handles primitives (`kTypeBoolean`, `kTypeByte`, `kTypeChar`, `kTypeShort`, `kTypeInt`, `kTypeFloat`, `kTypeLong`, `kTypeDouble`) and object references (`kTypeObject`) [engine/jni/arch/arm/gadget_arm.cc:63-115]().

### Output Injection
`OutputMarshaller::Inject` stores return values and updates return format specifiers (`kNoData`, `kDwordInt`, `kDwordFloat`, `kQwordLong`, `kQwordDouble`) [engine/jni/arch/arm/gadget_arm.cc:118-148]().

### Diagram: Marshalling Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    FA["Extract Method Arguments"] --> FB["Inject Method Return Value"]
  end
  subgraph "Code Entity Space"
    FA --> FC["InputMarshaller::Extract"]
    FB --> FD["OutputMarshaller::Inject"]
    FC --> FE["r2"]
    FC --> FF["r3"]
    FC --> FG["stack_"]
  end
```
*Sources: [engine/jni/arch/arm/gadget_arm.cc:60-148](), [engine/jni/arch/arm/gadget_arm.h:48-94]()*

---

## Runtime Stack Trace Interception

To prevent infinite recursion or unwanted tracing noise during internal engine operations, ProbeDroid patches the prologue of `Thread::CreateInternalStackTrace`.

* `CloseRuntimeStackTrace`: Copies the first 8 bytes of `g_create_internal_stack_trace` into `g_prologue_original_stack_trace`, then overwrites the prologue with `g_prologue_hooked_stack_trace` (`mov r0, #0; bx lr`) [engine/jni/arch/arm/gadget_arm.cc:37-52]().
* `OpenRuntimeStackTrace`: Restores the original instructions from `g_prologue_original_stack_trace` [engine/jni/arch/arm/gadget_arm.cc:54-58]().

*Sources: [engine/jni/arch/arm/gadget_arm.cc:37-58]()*

---

