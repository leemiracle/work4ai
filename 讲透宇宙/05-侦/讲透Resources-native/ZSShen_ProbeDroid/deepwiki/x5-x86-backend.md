<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · extra page x86 Backend · fetched 2026-11-16 -->

# x86 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/arch/x86/gadget-asm_x86.s](engine/jni/arch/x86/gadget-asm_x86.s)
- [engine/jni/arch/x86/gadget_x86.cc](engine/jni/arch/x86/gadget_x86.cc)

</details>



## Purpose and Scope
This page details the x86 architecture-specific implementation of the ProbeDroid execution engine, located in `engine/jni/arch/x86/`. It covers register allocation and parameter extraction via `InputMarshaller::Extract`, return value injection via `OutputMarshaller::Inject` [engine/jni/arch/x86/gadget_x86.cc:69-157](), runtime stack trace silencing via prologue patching (`CloseRuntimeStackTrace`) [engine/jni/arch/x86/gadget_x86.cc:47-67](), and low-level assembly trampolines defined in `gadget-asm_x86.s` [engine/jni/arch/x86/gadget-asm_x86.s:1-144]().

---

## 1. Register Mapping and Marshalling

The x86 backend handles parameter extraction from specialized calling conventions and marshals return values back into registers according to ART and x86 ABI specifications.

### Input Marshalling (`InputMarshaller::Extract`)
When an instrumented Java method is intercepted, parameters are passed via registers (`edx_`, `ebx_`) and the stack (`stack_`). `InputMarshaller::Extract` iterates over the `input_type` vector and maps each parameter type to its storage location [engine/jni/arch/x86/gadget_x86.cc:69-124]():
- **Index 0 (`idx == 0`)**: Extracted from `edx_` for 32-bit types (`kTypeBoolean`, `kTypeByte`, `kTypeChar`, `kTypeShort`, `kTypeInt`, `kTypeObject`). For 64-bit types (`kTypeLong`, `kTypeDouble`), it spans `edx_` and `ebx_`.
- **Index 1 (`idx == 1`)**: Extracted from `ebx_` for 32-bit types, or `ebx_` and the first stack element for 64-bit types.
- **Index $\ge 2$**: Extracted sequentially from the stack pointer (`*stack_++`).
- **Floating-point types (`kTypeFloat`)**: Cast appropriately from the corresponding register or stack slot into a `jdouble` target buffer [engine/jni/arch/x86/gadget_x86.cc:88-107]().

### Output Marshaller (`OutputMarshaller::Inject`)
`OutputMarshaller::Inject` takes the raw output pointer from the invoked analysis handler and formats it into `ret_format_` and `ret_value_` fields based on `output_type` [engine/jni/arch/x86/gadget_x86.cc:126-157]():
- `kTypeVoid`: Sets format to `kNoData` [engine/jni/arch/x86/gadget_x86.cc:129-132]().
- 32-bit primitives and objects: Sets format to `kDwordInt` or `kDwordFloat` [engine/jni/arch/x86/gadget_x86.cc:133-145]().
- 64-bit primitives (`kTypeLong`, `kTypeDouble`): Sets format to `kQwordLong` or `kQwordDouble` and copies both 32-bit halves [engine/jni/arch/x86/gadget_x86.cc:146-157]().

```mermaid
graph TD
    subcode[InputMarshaller::Extract] --> CheckType{Type Selector}
    CheckType -->|idx == 0| RegEDX["edx_"]
    CheckType -->|idx == 1| RegEBX["ebx_"]
    CheckType -->|idx >= 2| StackPtr["*stack_++"]
    
    RegEDX --> StoreArgs["arguments buffer"]
    RegEBX --> StoreArgs
    StackPtr --> StoreArgs

    subcode2[OutputMarshaller::Inject] --> OutType{output_type}
    OutType -->|kTypeVoid| NoData["kNoData"]
    OutType -->|Int/Object| DwordInt["kDwordInt"]
    OutType -->|Long/Double| QwordLong["kQwordLong"]
    
    NoData --> RetVal["ret_value_"]
    DwordInt --> RetVal
    QwordLong --> RetVal
```
*Figure 1: Input and Output Marshalling Data Flow across `InputMarshaller::Extract` and `OutputMarshaller::Inject`.*

Sources: `engine/jni/arch/x86/gadget_x86.cc`

---

## 2. Runtime Stack Trace Silencing

To prevent ProbeDroid's internal instrumentation frames from leaking into application-level stack traces or crashing during ART stack walking, the engine patches the prologue of `Thread::CreateInternalStackTrace` [engine/jni/arch/x86/gadget_x86.cc:36-67]().

### Functions
- **`CloseRuntimeStackTrace()`**: Saves the first 4 bytes of `g_create_internal_stack_trace` into `g_prologue_original_stack_trace` and overwrites them with `g_prologue_hooked_stack_trace` (`xor %eax, %eax; ret; nop`), causing the function to immediately return null/empty [engine/jni/arch/x86/gadget_x86.cc:47-58]().
- **`OpenRuntimeStackTrace()`**: Restores the original 4 bytes from `g_prologue_original_stack_trace` back to `g_create_internal_stack_trace` [engine/jni/arch/x86/gadget_x86.cc:60-67]().

```mermaid
graph TD
    CallClose["CloseRuntimeStackTrace()"] --> ReadPtr["Read g_create_internal_stack_trace"]
    ReadPtr --> SaveOrig["Store first 4 bytes in g_prologue_original_stack_trace"]
    SaveOrig --> PatchBytes["Overwrite with xor %eax, %eax; ret; nop"]
    
    CallOpen["OpenRuntimeStackTrace()"] --> RestoreOrig["Write g_prologue_original_stack_trace back to g_create_internal_stack_trace"]
```
*Figure 2: Runtime Stack Trace Prophylactic Patching (`CloseRuntimeStackTrace` / `OpenRuntimeStackTrace`).*

Sources: `engine/jni/arch/x86/gadget_x86.cc`

---

## 3. Assembly Trampolines

Low-level hooks and execution redirection mechanisms are implemented in `engine/jni/arch/x86/gadget-asm_x86.s` [engine/jni/arch/x86/gadget-asm_x86.s:1-144]().

### TLS Exception Handlers
- **`GetFuncDeliverException`**: Accesses Thread Local Storage (TLS) at offset `TLS_OFST_DELIVER_EXCEPTION` (`0x234`) relative to `%fs` and stores the exception delivery function pointer [engine/jni/arch/x86/gadget-asm_x86.s:33-48]().
- **`SetFuncDeliverException`**: Writes a new exception delivery function pointer into `%fs:TLS_OFST_DELIVER_EXCEPTION` [engine/jni/arch/x86/gadget-asm_x86.s:51-65]().

### Method Interception Trampolines
- **`ComposeInstrumentGadgetTrampoline`**: Aligns registers (`%edx`, `%ecx`, `%eax`) as arguments and invokes `ComposeInstrumentGadget` [engine/jni/arch/x86/gadget-asm_x86.s:68-76]().
- **`ArtQuickInstrumentTrampoline`**: The primary runtime hook for compiled methods. It preserves `%esi`, allocates stack space, builds the argument frame for `ArtQuickInstrument` (including pointers for return value format and data), invokes the C++ engine handler, and subsequently unpacks the returned format (`kNoData`, `kQwordDouble`, `kQwordLong`, `kDwordFloat`, `DWORD_INT`) into the appropriate registers (`%eax`, `%edx:%eax`, `%xmm0`) [engine/jni/arch/x86/gadget-asm_x86.s:79-136]().
- **`ArtQuickDeliverExceptionTrampoline`**: A thin assembly wrapper passing `%eax` to `ArtQuickDeliverException` [engine/jni/arch/x86/gadget-asm_x86.s:138-144]().

```mermaid
graph TD
    ArtHook["ArtQuickInstrumentTrampoline"] --> PushRegs["Stash %esi & push ArtMethod*, receiver, args, stack ptr"]
    PushRegs --> CallCpp["call ArtQuickInstrument"]
    CallCpp --> CheckRet{Return Format?}
    
    CheckRet -->|kNoData| Exit["EXIT"]
    CheckRet -->|kDwordFloat| LoadXMM0["movd (%esp), %xmm0"]
    CheckRet -->|kQwordLong| LoadEDXEAX["movl (%esp), %eax; movl 4(%esp), %edx"]
    CheckRet -->|kQwordDouble| LoadXMM0Q["movq (%esp), %xmm0"]
    CheckRet -->|Default / Int| LoadEAX["movl (%esp), %eax"]
    
    LoadXMM0 --> Exit
    LoadEDXEAX --> Exit
    LoadXMM0Q --> Exit
    LoadEAX --> Exit
```
*Figure 3: Execution flow of `ArtQuickInstrumentTrampoline` in `gadget-asm_x86.s`.*

Sources: `engine/jni/arch/x86/gadget-asm_x86.s`

---

