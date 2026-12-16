<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · extra page MarshallingYard: Argument and Return Marshalling · fetched 2026-11-16 -->

# MarshallingYard: Argument and Return Marshalling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)
- [engine/jni/java_type.cc](engine/jni/java_type.cc)
- [engine/jni/java_type.h](engine/jni/java_type.h)
- [engine/jni/jni_except-inl.h](engine/jni/jni_except-inl.h)

</details>



The `MarshallingYard` component handles the interception, transformation, and re-invocation pipeline when an instrumented Java method is executed in ProbeDroid. It bridges native ART stack frames and registers with the Java-layer callbacks defined in `MethodBundle` (`beforeMethodExecute` and `afterMethodExecute`), manages argument boxing and unboxing, handles object encapsulation via JNI indirect references, protects against recursive reentrancy loops, and uses `libffi` to invoke the original method (`InvokeOrigin`).

---

## 1. The Interception and Launch Pipeline

When an instrumented method is called, execution hits a trampoline that redirects control to `ArtQuickInstrument` [engine/jni/gadget_common.cc:133-152](). `ArtQuickInstrument` initializes the current thread's `JNIEnv`, looks up the corresponding `MethodBundleNative` instance from the global map `g_map_method_bundle` using the method ID, instantiates an `InputMarshaller` and an `OutputMarshaller`, and passes them to `MarshallingYard` [engine/jni/gadget_common.cc:133-152]().

To prevent infinite recursion when instrumented methods invoke other internal or framework methods during callback execution, ProbeDroid relies on a thread-local reentrancy counter, `g_entrant_count` [engine/jni/gadget_common.cc:74-75]().

### Diagram: MarshallingYard Pipeline and Code Entities

```mermaid
graph TD
    A["ArtQuickInstrument(void** ret_format, void** ret_value, void* meth, ...)" ] --> B["Find MethodBundleNative in g_map_method_bundle" ]
    B --> C["InputMarshaller(meth, receiver, first_arg, second_arg, stack)" ]
    C --> D["OutputMarshaller(ret_format, ret_value)" ]
    D --> E["MarshallingYard yard(env, bundle_native, input_marshaller, output_marshaller)" ]
    E --> F["yard.Launch()" ]

    subgraph "MarshallingYard::Launch Phases"
        F --> F1["Check g_entrant_count Reentrancy Guard" ]
        F1 --> F2["BoxInput / EncapsulateObject" ]
        F2 --> F3["Invoke beforeMethodExecute Callback" ]
        F3 --> F4["InvokeOrigin via libffi" ]
        F4 --> F5["Invoke afterMethodExecute Callback" ]
        F5 --> F6["UnboxOutput / DecapsulateObject" ]
    end
```

Sources: [engine/jni/gadget_common.cc:133-152](), [engine/jni/gadget.h:183-230]()

---

## 2. Argument Extraction and Boxing

The `InputMarshaller` extracts raw arguments from architecture-specific registers and stack locations (`receiver`, `first_arg`, `second_arg`, and `stack`) [engine/jni/gadget_common.cc:133-146](). `MarshallingYard::BoxInput` translates these raw C/C++ primitives and pointers into Java boxed objects (`jobjectArray`) so they can be consumed by the Java-layer `MethodBundle.beforeMethodExecute(Object[])` API [engine/jni/gadget.h:205]().

Primitive values (such as `int`, `boolean`, `long`) are converted to their corresponding Java wrapper objects using the cached constructors defined in `PrimitiveTypeWrapper` [engine/jni/java_type.h:36-68]() and managed by `g_map_primitive_wrapper` [engine/jni/java_type.h:104-108]().

| Primitive Type | Signature / Code | Wrapper Class (`java_type.cc`) | Accessor Method |
| -------------- |------------------|--------------------------------|-----------------|
| `boolean`      | `kTypeBoolean`   | `java/lang/Boolean`            | `booleanValue`  |
| `byte`         | `kTypeByte`      | `java/lang/Byte`               | `byteValue`     |
| `char`         | `kTypeChar`      | `java/lang/Character`          | `charValue`     |
| `short`        | `kTypeShort`     | `java/lang/Short`              | `shortValue`    |
| `int`          | `kTypeInt`       | `java/lang/Integer`            | `intValue`      |
| `long`         | `kTypeLong`      | `java/lang/Long`               | `longValue`     |
| `float`        | `kTypeFloat`     | `java/lang/Float`              | `floatValue`    |
| `double`       | `kTypeDouble`    | `java/lang/Double`             | `doubleValue`   -

Sources: [engine/jni/gadget.h:205](), [engine/jni/java_type.h:36-68](), [engine/jni/java_type.cc:44-171]()

---

## 3. Object Encapsulation and Reference Management

Reference management during marshalling prevents premature garbage collection of objects passed between native code and Java callbacks. `MarshallingYard` maintains two collection vectors: `gc_auto_` and `gc_manual_` [engine/jni/gadget.h:228-229]().

- **`EncapsulateObject`**: Wraps raw object pointers into JNI local or global references using `JNIEnvExt` structures, local reference cookies, and indirect reference tables [engine/jni/gadget.h:209]() (matching the mechanism used in `ComposeInstrumentGadget` [engine/jni/gadget_common.cc:90-104]()).
- **`DecapsulateObject`**: Cleans up and unwraps references after callback execution finishes, releasing entries from the local reference table [engine/jni/gadget.h:210]().

### Diagram: Object Encapsulation Flow

```mermaid
graph TD
    A["Raw Object Pointer void*" ] --> B["EncapsulateObject(char type, void*** slot, jobject* ref)" ]
    B --> C["AddIndirectReference(ref_table, cookie, ptr)" ]
    C --> D["jobject Reference Stored in gc_auto_ / gc_manual_" ]
    D --> E["Passed to Java MethodBundle Callback" ]
    E --> F["DecapsulateObject(char type, bool is_modified, void*** slot, jobject ref)" ]
    F --> G["RemoveIndirectReference or Extract Mutated Value" ]
```

Sources: [engine/jni/gadget_common.cc:90-131](), [engine/jni/gadget.h:209-230]()

---

## 4. Invoking Original Methods via libffi (`InvokeOrigin`)

Once `beforeMethodExecute` completes and potential argument mutations are applied, the `MarshallingYard` invokes the original uninstrumented method using `libffi` [engine/jni/gadget.h:214]().

`MarshallingYard::InvokeOrigin` performs the following steps:
1. Constructs a generic input layout via `MakeGenericInput` [engine/jni/gadget.h:212-213]() to map boxed or raw parameters back to the signature expected by `libffi`.
2. Prepares a call interface (`ffi_cif`) matching the target method's return type and parameter types.
3. Invokes `ffi_call` pointing to the original ART quick compiled code entrypoint (`MethodBundleNative::GetQuickCodeOriginalEntry()`) [engine/jni/gadget.h:142-145]().
4. Captures exceptions thrown during execution, routing them through `ArtQuickDeliverException` and `g_save_ptr` [engine/jni/gadget_common.cc:79](), [engine/jni/gadget_common.cc:154-157]().

Sources: [engine/jni/gadget.h:212-214](), [engine/jni/gadget_common.cc:79](), [engine/jni/gadget_common.cc:154-157]()

---

## 5. Output Injection

After `InvokeOrigin` finishes executing the original method, the return value (whether primitive or reference) is processed by `OutputMarshaller` and `MarshallingYard` [engine/jni/gadget_common.cc:147]().

- **`BoxOutput`**: Converts the raw return value from the original method into a Java object for the `MethodBundle.afterMethodExecute(Object)` callback [engine/jni/gadget.h:207]().
- **`UnboxOutput`**: Takes the (potentially mutated) return object from the Java callback and unboxes it back into the raw return register/stack format required by the caller frame (`ret_format` and `ret_value`) [engine/jni/gadget_common.cc:133](), [engine/jni/gadget.h:208]().

Sources: [engine/jni/gadget_common.cc:133-152](), [engine/jni/gadget.h:207-208]()

---

