<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · page 4 Java Instrumentation API · fetched 2026-11-16 -->

# Java Instrumentation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/bridge/org_probedroid_Instrument.cc](engine/jni/bridge/org_probedroid_Instrument.cc)
- [engine/jni/bridge/org_probedroid_Instrument.h](engine/jni/bridge/org_probedroid_Instrument.h)
- [engine/src/org/probedroid/Instrument.java](engine/src/org/probedroid/Instrument.java)
- [engine/src/org/probedroid/support/MethodBundle.java](engine/src/org/probedroid/support/MethodBundle.java)

</details>



The `org.probedroid` API jar provides the analyst-facing Java interface for ProbeDroid. Built from `engine/src`, it defines the base classes required to build analysis APKs and communicate with the native execution engine via JNI bindings located in `engine/jni/bridge/org_probedroid_Instrument.cc` [engine/jni/bridge/org_probedroid_Instrument.cc:39-42](). 

This page provides a high-level overview of the Java Instrumentation API components and their interaction with the native bridge.

```mermaid
graph TD
  AnalysisAPK["Analysis APK Module"] -->|extends| InstrumentClass["org.probedroid.Instrument"]
  InstrumentClass -->|invokes| NativeBridge["instrumentMethodNative(...)"]
  NativeBridge -->|bridged by| JNIImplementation["Java_org_probedroid_Instrument_instrumentMethodNative"]
  MethodBundleClass["org.probedroid.support.MethodBundle"] -->|supplies callbacks| NativeBridge
  MethodBundleClass -->|defines| BeforeMethod["beforeMethodExecute(Object[])"]
  MethodBundleClass -->|defines| AfterMethod["afterMethodExecute(Object)"]
```
Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:39-42](), [engine/src/org/probedroid/Instrument.java:31-33](), [engine/src/org/probedroid/support/MethodBundle.java:51-114]()

---

## 4.1. Instrument Base Class

The `org.probedroid.Instrument` abstract class serves as the primary entry point for analysts defining custom instrumentation routines [engine/src/org/probedroid/Instrument.java:28-57](). Analysts inherit from this class to manage application lifecycle events and register method hooks [engine/src/org/probedroid/Instrument.java:31-33]().

Key responsibilities of `Instrument` include:
* **Lifecycle Hooks**: Providing `onApplicationStart()` and `onApplicationStop()` callbacks to initialize and finalize profiling tasks [engine/src/org/probedroid/Instrument.java:156-168]().
* **Native Library Loading**: Loading the core native library via `prepareNativeBridge(String)` [engine/src/org/probedroid/Instrument.java:80-82]().
* **Method Registration & Exception Translation**: Validating registration parameters and mapping native error codes (`ERR_EMPTY_STRING`, `ERR_CLASS_NOT_FOUND`, `ERR_NO_SUCH_METHOD`, `ERR_ABNORMAL_BUNDLE`) to standard Java exceptions (`ClassNotFoundException`, `NoSuchMethodException`, `IllegalArgumentException`) [engine/src/org/probedroid/Instrument.java:60-64,114-153]().

```mermaid
graph TD
  InstrumentCall["instrumentMethod(...)"] -->|calls native| NativeCall["instrumentMethodNative(...)"]
  NativeCall -->|returns status code| StatusSwitch["switch(stat)"]
  StatusSwitch -->|ERR_EMPTY_STRING| ExArg["throw new IllegalArgumentException(...)"]
  StatusSwitch -->|ERR_ABNORMAL_BUNDLE| ExBundle["throw new IllegalArgumentException(...)"]
  StatusSwitch -->|ERR_CLASS_NOT_FOUND| ExClass["throw new ClassNotFoundException()"]
  StatusSwitch -->|ERR_NO_SUCH_METHOD| ExMethod["throw new NoSuchMethodException(...)"]
```
Sources: [engine/src/org/probedroid/Instrument.java:58-173]()

For deep technical details, see [Instrument Base Class](#4.1).

---

## 4.2. MethodBundle Gadgets

The `org.probedroid.support.MethodBundle` abstract class defines the contract for individual method interception gadgets [engine/src/org/probedroid/support/MethodBundle.java:26-51](). Analysts implement this class to specify pre-execution and post-execution behavior [engine/src/org/probedroid/support/MethodBundle.java:27-30]().

Key features provided by `MethodBundle`:
* **Interception Flags**: `mInterceptBefore` and `mInterceptAfter` determine whether the engine intercepts execution prior to method invocation, after return, or both [engine/src/org/probedroid/support/MethodBundle.java:51-66]().
* **Boxed Argument Manipulation**: `beforeMethodExecute(Object[] inputs)` receives target arguments boxed as `java.lang.Object`, allowing analysts to inspect values, modify array elements, or replace arguments entirely [engine/src/org/probedroid/support/MethodBundle.java:69-90]().
* **Return Value Interception**: `afterMethodExecute(Object output)` provides access to the method return value (or `null` for void methods) for inspection or post-processing [engine/src/org/probedroid/support/MethodBundle.java:109-113]().

For details, see [MethodBundle Gadgets](#4.2).

Sources: [engine/src/org/probedroid/support/MethodBundle.java:51-114]()

---

## 4.3. JNI Bridge Internals

The JNI bridge layer connects the Java-level `Instrument` class to the native engine implemented in `libProbeDroid.so`. Its primary implementation resides in `Java_org_probedroid_Instrument_instrumentMethodNative` [engine/jni/bridge/org_probedroid_Instrument.cc:39-42]().

Key mechanisms handled by the JNI bridge:
* **Runtime Stack Trace Silencing**: Invokes `CloseRuntimeStackTrace()` to prevent ART from throwing unchecked `NULL` `ArtMethod` errors when dynamic hooks generate artificial stack traces [engine/jni/bridge/org_probedroid_Instrument.cc:43-50]().
* **Class and Method Resolution**: Resolves target classes via `g_ref_class_loader` and `g_meth_load_class`, and locates target methods using `GetMethodID` or `GetStaticMethodID` [engine/jni/bridge/org_probedroid_Instrument.cc:86-111]().
* **Exception Safety**: Utilizes `setjmp` (`g_save_ptr`) and exception delivery hooks (`ArtQuickDeliverExceptionTrampoline`) to safely catch resolution errors and restore control flow [engine/jni/bridge/org_probedroid_Instrument.cc:76-85]() [engine/jni/bridge/org_probedroid_Instrument.cc:113-114]().
* **Quick Code Entrypoint Patching**: Extracts original quick compiled code entrypoints from `ArtMethod` structures to configure trampolines [engine/jni/bridge/org_probedroid_Instrument.cc:116-118]().

For details, see [JNI Bridge Internals](#4.3).

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:39-151](), [engine/jni/bridge/org_probedroid_Instrument.h:25-54]()

---

