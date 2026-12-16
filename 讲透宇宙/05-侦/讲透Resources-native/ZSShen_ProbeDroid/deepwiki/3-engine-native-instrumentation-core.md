<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · page 3 Engine: Native Instrumentation Core · fetched 2026-11-16 -->

# Engine: Native Instrumentation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)

</details>



The native engine of ProbeDroid, compiled as `libProbeDroid.so`, serves as the core instrumentation middleware executing inside the target Android application process. Its primary responsibilities include runtime bootstrap, ART (Android Runtime) internals resolution, method entrypoint patching, hook management via "gadgets," argument/return value marshalling using `libffi`, and exception handling. 

This is a parent page providing a high-level architectural overview of the native instrumentation core. For comprehensive technical breakdowns, refer to the child pages:
- [Bootstrap Sequence](#3.1)
- [Gadget Architecture](#3.2)
- [Architecture-Specific Gadgets](#3.3)

---

## 3.1 Bootstrap Sequence

The bootstrap pipeline initializes the native environment immediately upon injection by the launcher. Implemented across `boot.cc` and `boot.h`, the sequence parses `/proc/self/maps` and `/proc/self/cmdline`, crafts private cache and dex directories, caches the Java Virtual Machine (`JavaVM* g_jvm`) via `GetCreatedJavaVMs`, caches hot Java types, and loads the analyst's instrumentation module via `DexClassLoader` or `DexFile`. 

Additionally, the bootstrap sequence resolves internal `libart.so` symbols (such as `IndirectReferenceTable::Add`, `IndirectReferenceTable::Remove`, and `Thread::DecodeJObject`), applies necessary `mprotect` permissions to modify executable code pages, and deploys the initial hook on `ClassLoader.loadClass` to intercept class loading and trigger analysis registration.

For deep technical details, see [Bootstrap Sequence](#3.1).

```mermaid
graph TD
    subgraph "Bootstrap Pipeline"
        A["Inject libProbeDroid.so"] --> B["boot.cc: Parse /proc/self/maps & cmdline"]
        B --> C["GetCreatedJavaVMs(): Cache JavaVM* g_jvm"]
        C --> D["Resolve libart.so Symbols & mprotect"]
        D --> E["Load Analysis Module via DexClassLoader"]
        E --> F["Deploy ClassLoader.loadClass Hook"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Native Bootstrap Pipeline mapping engine startup functions.*

Sources:
- `engine/jni/gadget_common.cc:38-84`
- `engine/jni/gadget.h:49-69`

---

## 3.2 Gadget Architecture

The gadget architecture (`gadget.h`) forms the abstraction layer between raw ART method invocations and high-level Java analysis callbacks. The core design centers around `InstrumentGadgetComposer`, which manages the initialization phase, and `MethodBundleNative`, which encapsulates metadata for each instrumented method (including static flags, input types, output types, and original quick code entrypoints).

Global caches (`g_map_method_bundle`) maintain active method bundles, while helper gadgets handle ART internal structures like the `IndirectReferenceTable`, object decoding (`Thread::DecodeJObject`), and exception swapping (`ArtQuickDeliverException`).

For comprehensive details on composition, registration, and the marshalling yard, see [Gadget Architecture](#3.2).

---

### 3.2.1 Gadget Composition and Registration

When the target application loads classes, the deployed `loadClass` hook triggers `ComposeInstrumentGadget`. This routine links the native engine with the analysis APK (`LinkWithAnalysisAPK`), instantiates the global method bundle map (`g_map_method_bundle`), and invokes `Instrument.onApplicationStart()` via `RegisterInstrumentGadget` to let the analysis module declare its instrumentation targets. Conversely, termination signals trigger `UnregisterInstrumentGadget`.

Sources:
- `engine/jni/gadget_common.cc:86-176`
- `engine/jni/gadget.h:49-69`

---

### 3.2.2 MarshallingYard: Argument and Return Marshalling

When an instrumented method is executed, control transfers to `ArtQuickInstrument`. This function retrieves the corresponding `MethodBundleNative` from `g_map_method_bundle`, and delegates the translation of inputs and outputs to `MarshallingYard::Launch`. 

The marshalling pipeline handles thread attachment, argument extraction via `InputMarshaller`, reentrancy protection (`g_entrant_count`), boxing/unboxing for Java reflection compatibility, object encapsulation, foreign function invocation via `libffi` (`InvokeOrigin`), and output injection via `OutputMarshaller`.

```mermaid
graph TD
    subgraph "Execution & Marshalling"
        G["ArtQuickInstrument()"] --> H["Lookup MethodBundleNative in g_map_method_bundle"]
        H --> I["InputMarshaller: Extract Arguments from Registers/Stack"]
        I --> J["MarshallingYard::Launch()"]
        J --> K["Box Arguments & Invoke beforeMethodExecute"]
        K --> L["libffi InvokeOrigin (Original Method)"]
        L --> M["Unbox & Invoke afterMethodExecute"]
        M --> N["OutputMarshaller: Inject Return Value"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Method execution interception and the `MarshallingYard` processing pipeline.*

Sources:
- `engine/jni/gadget_common.cc:133-152`
- `engine/jni/gadget.h:183-230`

---

### 3.2.3 Type System, Signatures and Exceptions

To support robust method interception, the engine relies on a custom type and signature parsing subsystem (`signature.h`/`.cc` and `java_type.h`/`.cc`) to map Java method descriptors to native representations and primitive wrapper caches. Furthermore, `jni_except.h`/`jni_except-inl.h` manages exception detouring using `setjmp`/`longjmp` checkpoints (`g_save_ptr`) to recover safely when native JNI interactions fail or throw unexpected exceptions.

Sources:
- `engine/jni/gadget.h:38-47`
- `engine/jni/gadget_common.cc:74-80`

---

## 3.3 Architecture-Specific Gadgets

Because ProbeDroid operates at the native assembly and runtime level, register conventions, stack layout, and function prologues differ significantly between processor architectures. The `engine/jni/arch/` directory provides specialized implementations for x86 and ARM (eabi v7a) targets.

- **x86 Backend**: Implemented via `gadget_x86.cc`/`.h` and `gadget-asm_x86.s`, handling register mapping for `InputMarshaller`/`OutputMarshaller`, prologue patching on runtime functions like `CloseRuntimeStackTrace`, and assembly trampolines.
- **ARM Backend**: Implemented via `gadget_arm.cc`/`.h` and `gadget-asm_arm.s`, managing Thread Local Storage (TLS) exception delivery get/set routines, `ArtQuickInstrumentTrampoline` stack frame construction, and Thumb mode interoperability.

For architecture-specific register layouts and trampoline code patterns, see [Architecture-Specific Gadgets](#3.3).

Sources:
- `engine/jni/gadget.h:41-45`
- `engine/jni/gadget_common.cc:133-157`

---

