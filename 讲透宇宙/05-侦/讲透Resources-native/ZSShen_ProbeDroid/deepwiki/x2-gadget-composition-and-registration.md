<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · extra page Gadget Composition and Registration · fetched 2026-11-16 -->

# Gadget Composition and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)

</details>



## Purpose and Scope
This page details the native gadget composition and registration pipeline within ProbeDroid's engine core (`libProbeDroid.so`). It covers the interception of `ClassLoader.loadClass` via `ComposeInstrumentGadget`, the analysis module linking phase (`LinkWithAnalysisAPK`), method registration (`RegisterInstrumentGadget`), the global method bundle registry (`g_map_method_bundle`), and SIGTERM-driven cleanup via `UnregisterInstrumentGadget`.

---

## 1. Interception of `ClassLoader.loadClass` and `ComposeInstrumentGadget`

When the target application boots up, ProbeDroid hooks `ClassLoader.loadClass` to gain control at the exact moment the application class loader initializes. When `loadClass` is invoked, execution diverts to `ComposeInstrumentGadget` [engine/jni/gadget_common.cc:86-131]().

The function performs the following steps:
1. Attaches the current thread to the Java VM via `g_jvm->AttachCurrentThread` [engine/jni/gadget_common.cc:88-89]().
2. Casts `JNIEnv*` to `JNIEnvExt*` to access internal ART structures such as `local_ref_cookie_`, `local_refs_table_`, and `thread_` [engine/jni/gadget_common.cc:90-98]().
3. Adds indirect references for the `receiver` object and the first argument (`arg_first`) into the local reference table using `AddIndirectReference` [engine/jni/gadget_common.cc:102-103]().
4. Restores the original quick compiled code entry point for `loadClass` using `ArtMethod::SetEntryPointFromQuickCompiledCode` to prevent infinite recursion [engine/jni/gadget_common.cc:106-108]().
5. Instantiates and executes `InstrumentGadgetComposer::Compose()` [engine/jni/gadget_common.cc:114-115]().
6. Invokes the original `loadClass` method via `env->CallObjectMethod` to allow the application's `android.app.Application` to load successfully [engine/jni/gadget_common.cc:119]().
7. Decodes the resulting JObject with `DecodeJObject` and cleans up local indirect references [engine/jni/gadget_common.cc:123-127]().

```mermaid
graph TD
    A["ClassLoader.loadClass"] -->|Intercepted| B["ComposeInstrumentGadget(meth,receiver,arg_first)"]
    B --> C["g_jvm->AttachCurrentThread"]
    C --> D["Cast JNIEnv to JNIEnvExt"]
    D --> E["AddIndirectReference (receiver, arg_first)"]
    E --> F["ArtMethod::SetEntryPointFromQuickCompiledCode (Restore Original)"]
    F --> G["InstrumentGadgetComposer::Compose()"]
    G --> H["env->CallObjectMethod (Execute Original loadClass)"]
    H --> I["DecodeJObject & Cleanup References"]
    I --> J["Return Application Class Object"]

    sub5["Sources: engine/jni/gadget_common.cc:86-131"]
    style sub5 fill:none,stroke:none
```
Sources: [engine/jni/gadget_common.cc:86-131]()

---

## 2. InstrumentGadgetComposer Pipeline (`LinkWithAnalysisAPK` & `RegisterInstrumentGadget`)

The `InstrumentGadgetComposer` class [engine/jni/gadget.h:49-69]() orchestrates the initialization of the instrumentation environment once `loadClass` interception triggers. Its primary pipeline is defined in `InstrumentGadgetComposer::Compose()` [engine/jni/gadget_common.cc:160-176]():

1. **`LinkWithAnalysisAPK()`**: Loads and links the analysis module (the analysis APK containing user instrumentation logic) into the runtime process [engine/jni/gadget_common.cc:162-163]().
2. **Bundle Map Initialization**: Allocates a new thread-safe hash map (`BundleMap`) to maintain method bundles and assigns it to the global `g_map_method_bundle` smart pointer [engine/jni/gadget_common.cc:165-170]().
3. **`RegisterInstrumentGadget()`**: Invokes the overridden `Instrument.onApplicationStart()` method in the analysis APK, prompting it to register the specific methods it intends to instrument [engine/jni/gadget_common.cc:174-175]().

```mermaid
graph TD
    subgraph "InstrumentGadgetComposer::Compose"
        A["InstrumentGadgetComposer::Compose()"] --> B["LinkWithAnalysisAPK()"]
        B -->|PROC_SUCC| C["Allocate BundleMap"]
        C --> D["g_map_method_bundle.reset(bundle_map)"]
        D --> E["RegisterInstrumentGadget()"]
        E -->|Call Instrument.onApplicationStart()| F["Analysis APK Registers Methods"]
    end

    subSources["Sources: engine/jni/gadget_common.cc:160-176, engine/jni/gadget.h:49-69"]
    style subSources fill:none,stroke:none
```
Sources: [engine/jni/gadget_common.cc:160-176](), [engine/jni/gadget.h:49-69]()

---

## 3. The `g_map_method_bundle` Registry

The global registry `g_map_method_bundle` [engine/jni/gadget_common.cc:83]() is defined as a `PtrBundleMap` wrapper around an underlying `std::unordered_map<jmethodID, std::unique_ptr<MethodBundleNative>>` [engine/jni/gadget_common.cc:166]().

### Role and Mechanics
- **Lookup Key**: It uses `jmethodID` as the key to map target application methods to their corresponding native instrumentation configuration (`MethodBundleNative`) [engine/jni/gadget_common.cc:140-142]().
- **Fast Dispatches**: During method interception in `ArtQuickInstrument`, the engine queries `g_map_method_bundle` using the executing method ID to retrieve the `MethodBundleNative` instance [engine/jni/gadget_common.cc:140-142]().
- **Lifecycle**: The registry is instantiated during the execution of `InstrumentGadgetComposer::Compose()` [engine/jni/gadget_common.cc:165-170]() and persists throughout the lifetime of the instrumented application process, storing callbacks (`meth_before_exec_`, `meth_after_exec_`), original quick code entry points, type signatures, and synchronization primitives [engine/jni/gadget.h:71-181]().

Sources: [engine/jni/gadget_common.cc:83](), [engine/jni/gadget_common.cc:140-142](), [engine/jni/gadget_common.cc:165-170](), [engine/jni/gadget.h:71-181]()

---

## 4. SIGTERM-driven Unregistration (`UnregisterInstrumentGadget`)

To ensure clean teardown or dynamic unloading, ProbeDroid supports unregistering gadgets. 

- **Definition**: `UnregisterInstrumentGadget(int32_t)` is declared as a static method on `InstrumentGadgetComposer` [engine/jni/gadget.h:60]().
- **Trigger**: It can be driven by a `SIGTERM` signal or explicit shutdown sequences within the runtime.
- **Cleanup Actions**: It clears active hook entries, restores original ART method entry points, and releases resources held within `g_map_method_bundle`.

Sources: [engine/jni/gadget.h:49-69]()

---

