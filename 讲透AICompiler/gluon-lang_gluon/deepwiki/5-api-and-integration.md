<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 5 API and Integration · fetched 2026-11-17 -->

# API and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/lib.rs](base/src/lib.rs)
- [c-api/src/lib.rs](c-api/src/lib.rs)
- [check/src/lib.rs](check/src/lib.rs)
- [tests/de.rs](tests/de.rs)
- [vm/src/api/de.rs](vm/src/api/de.rs)
- [vm/src/api/function.rs](vm/src/api/function.rs)
- [vm/src/api/mod.rs](vm/src/api/mod.rs)
- [vm/src/api/opaque.rs](vm/src/api/opaque.rs)
- [vm/src/api/ser.rs](vm/src/api/ser.rs)

</details>



This document provides a technical overview of Gluon's API and integration systems. It covers how to interact with the Gluon VM from host languages, primarily focusing on Rust and C interfaces, type marshaling, and function interoperability.

## Core API Architecture

Gluon's API system is designed to provide seamless integration between the Gluon language and host applications, with the primary focus on Rust integration and a C API for other languages.

```mermaid
graph TD
    subgraph "Rust Application"
        RustCode["Rust Code"]
    end

    subgraph "API Layer" 
        TypeMarshaling["Type Marshaling System"]
        RustAPI["VM API (Rust)"]
        CAPI["C API"]
        FFI["Foreign Function Interface"]
        Serialize["Serialization/Deserialization"]
    end

    subgraph "Gluon Runtime"
        VM["VM"]
        Stack["Stack"]
        Thread["Thread"]
        GC["Garbage Collector"]
    end

    RustCode --> RustAPI
    RustCode --> FFI
    RustCode --> Serialize
    
    RustAPI --> TypeMarshaling
    TypeMarshaling --> VM
    
    FFI --> VM
    
    Serialize --> TypeMarshaling
    
    CAPI --> VM
    
    VM --> Stack
    VM --> Thread
    VM --> GC
```

Sources: [vm/src/api/mod.rs:1-47](), [c-api/src/lib.rs:1-18]()

## Type Marshaling System

At the core of Gluon's API is the type marshaling system that converts between Rust and Gluon types. This system relies on three key traits:

```mermaid
classDiagram
    class VmType {
        +Type: type
        +make_type(vm: &Thread) -> ArcType
        +make_forall_type(vm: &Thread) -> ArcType
        +EXTRA_ARGS: VmIndex
    }
    
    class Pushable {
        +vm_push(self, context: &mut ActiveThread) -> Result<()>
        +status_push(self, context: &mut ActiveThread) -> Status
        +marshal<T>(self, vm: &Thread) -> Result<RootedValue<T>>
    }
    
    class Getable {
        +Proxy: type
        +from_value(vm: &Thread, value: Variants) -> Self
        +to_proxy(vm: &Thread, value: Variants) -> Result<Self::Proxy>
        +from_proxy(vm: &Thread, proxy: &mut Self::Proxy) -> Self
    }
    
    class AsyncPushable {
        +async_push(self, context: &mut ActiveThread, lock: Lock, frame_index: VmIndex) -> Poll<Result<()>>
        +async_status_push(self, context: &mut ActiveThread, lock: Lock, frame_index: VmIndex) -> Status
    }
    
    AsyncPushable <|-- Pushable
```

### VmType

The `VmType` trait creates a mapping between Rust types and Gluon types:

- `Type`: Associated type providing the Rust representation
- `make_type`: Generates the Gluon type representation
- `EXTRA_ARGS`: Specifies extra arguments for abstract return types

### Pushable

The `Pushable` trait allows Rust values to be pushed to the Gluon VM:

- `vm_push`: Pushes a value onto the VM stack
- `marshal`: Converts a Rust value to a rooted Gluon value

### Getable

The `Getable` trait extracts Gluon values as Rust values:

- `from_value`: Converts a Gluon value to a Rust value
- `to_proxy`/`from_proxy`: Handles borrowing semantics

Sources: [vm/src/api/mod.rs:437-462](), [vm/src/api/mod.rs:518-548](), [vm/src/api/mod.rs:562-568]()

## Primitive Type Conversions

Gluon implements the type marshaling traits for standard Rust types:

| Rust Type | Gluon Type | API Implementation |
|-----------|------------|-------------------|
| `()`      | `()` | [vm/src/api/mod.rs:812-827]() |
| `bool`    | `Bool` | [vm/src/api/mod.rs:925-952]() |
| `u8`      | `Byte` | [vm/src/api/mod.rs:829-849]() |
| `i32`, `i64`, etc. | `Int` | [vm/src/api/mod.rs:851-879]() |
| `f32`, `f64` | `Float` | [vm/src/api/mod.rs:881-924]() |
| `String`, `&str` | `String` | [vm/src/api/mod.rs:992-1026]() |
| `Vec<T>` | `Array a` | [vm/src/api/mod.rs:1182-1212]() |
| `Option<T>` | `Option a` | Handled in serialization |

The conversion system handles references, borrowing, and nesting generics automatically. Every type that needs to be passed between Gluon and Rust should implement these traits.

Sources: [vm/src/api/mod.rs:812-1134]()

## Function Interoperability

Gluon provides infrastructure for calling between Rust and Gluon.

### Rust Functions in Gluon

The `Primitive` and associated functions allow exposing Rust functions to Gluon:

```mermaid
flowchart TD
    RustFn["Rust Function"]
    VmFnTrait["VmFunction trait"]
    PrimWrap["Primitive wrapper"]
    GluonVM["Gluon VM"]
    
    RustFn -->|"implements"| VmFnTrait
    RustFn -->|"wrapped by"| PrimWrap
    PrimWrap -->|"pushed to"| GluonVM
    GluonVM -->|"calls"| RustFn
```

### Gluon Functions in Rust

The `Function<T, F>` type represents a Gluon function that can be called from Rust:

```mermaid
flowchart TD
    GluonFn["Gluon Function"]
    FnRef["Function<T, F>"]
    RustCall["Rust code calls function"]
    
    GluonFn -->|"referenced by"| FnRef
    FnRef -->|"call()/call_async()"| RustCall
    RustCall -->|"executes"| GluonFn
```

Sources: [vm/src/api/function.rs:27-51](), [vm/src/api/function.rs:129-185](), [vm/src/api/function.rs:407-475]()

## C API Integration

Gluon provides a C API to enable integration with other languages. The C API provides essential VM management functions and value conversion utilities.

### Key Functions

| Function | Purpose |
|----------|---------|
| `glu_new_vm()` | Creates a new Gluon VM |
| `glu_free_vm()` | Cleans up a VM instance |
| `glu_run_expr()` | Runs a Gluon expression |
| `glu_load_script()` | Loads a Gluon script |
| `glu_call_function()` | Calls a Gluon function |
| `glu_push_*()` | Pushes values to the stack |
| `glu_get_*()` | Retrieves values from the stack |

### C API Workflow Example

```mermaid
sequenceDiagram
    participant CCode as C/C++ Application
    participant CAPI as Gluon C API
    participant GVM as Gluon VM
    
    CCode->>CAPI: glu_new_vm()
    CAPI->>GVM: RootedThread::new()
    
    CCode->>CAPI: glu_load_script("module", "source")
    CAPI->>GVM: thread.load_script()
    
    CCode->>CAPI: glu_push_int(vm, 42)
    CAPI->>GVM: Thread::push()
    
    CCode->>CAPI: glu_call_function(vm, 1)
    CAPI->>GVM: thread.call_function()
    
    CCode->>CAPI: glu_get_int(vm, 0, &result)
    CAPI->>GVM: T::from_value()
    
    CCode->>CAPI: glu_free_vm(vm)
    CAPI->>GVM: RootedThread::from_raw()
```

Sources: [c-api/src/lib.rs:29-162](), [c-api/src/lib.rs:175-243]()

## Serialization

Gluon includes optional Serde integration for more complex type conversions.

### Deserialization (De\<T>)

The `De<T>` wrapper type facilitates deserializing Gluon values to Rust structures:

```mermaid
flowchart LR
    GluonValue["Gluon Value"]
    DeWrapper["De&lt;T&gt; Wrapper"]
    RustStruct["Rust Struct"]
    
    GluonValue -->|"from_value"| DeWrapper
    DeWrapper -->|"Deserialize"| RustStruct
```

### Serialization (Ser\<T>)

The `Ser<T>` wrapper type enables serializing Rust structures to Gluon values:

```mermaid
flowchart LR
    RustStruct["Rust Struct"]
    SerWrapper["Ser&lt;T&gt; Wrapper"]
    GluonValue["Gluon Value"]
    
    RustStruct -->|"Serialize"| SerWrapper
    SerWrapper -->|"vm_push"| GluonValue
```

Sources: [vm/src/api/de.rs:29-150](), [vm/src/api/de.rs:152-179](), [vm/src/api/ser.rs:21-149](), [vm/src/api/ser.rs:150-161]()

## Opaque Values

For safe type-erased handling of Gluon values, the API provides the `Opaque` type:

- `OpaqueRef<'a, V>` - A borrowed reference to a value
- `OpaqueValue<T, V>` - An owned value

Opaque values preserve type safety while allowing values to be passed through contexts where full type information may not be available.

```mermaid
classDiagram
    class Opaque {
        +from_value(value: T) -> Self
        +into_inner() -> T
        +get_value() -> &Value
        +get_variant() -> Variants
    }
    
    class OpaqueRef {
        +deref() -> &V
    }
    
    class OpaqueValue {
        +vm() -> &Thread
        +to_value() -> V
    }
    
    Opaque <|-- OpaqueRef
    Opaque <|-- OpaqueValue
```

Sources: [vm/src/api/opaque.rs:98-105](), [vm/src/api/opaque.rs:102-105](), [vm/src/api/opaque.rs:157-172](), [vm/src/api/opaque.rs:323-334]()

## Integration Examples

### Embedding Gluon in Rust

```rust
// Create a new VM
let thread = gluon::new_vm();

// Define a value we'll expose to Gluon
let value = 42;

// Add a global value to the VM
thread.get_database_mut().set_global("my_value", value);

// Run an expression that uses our value
let result = thread.run_expr::<i32>("test", "my_value + 1").unwrap();
assert_eq!(result, 43);

// Expose a Rust function to Gluon
fn add(x: i32, y: i32) -> i32 { x + y }
thread.register_function("add", add);

// Call our function from Gluon
let result = thread.run_expr::<i32>("test", "add 40 2").unwrap();
assert_eq!(result, 42);

// Get a Gluon function for use in Rust
let (mut fun, _) = thread.run_expr::<FunctionRef<fn(i32) -> i32>>(
    "test", "\\x -> x * 2"
).unwrap();

// Call the Gluon function from Rust
let result = fun.call(21).unwrap();
assert_eq!(result, 42);
```

### Using the C API

```c
// Create a VM
thread_t* vm = glu_new_vm();

// Load a script with a function
glu_load_script(vm, "math", 4, "let add x y = x + y in { add }", 28);

// Push arguments to the stack
glu_push_int(vm, 40);
glu_push_int(vm, 2);

// Call the function (takes 2 arguments)
glu_call_function(vm, 2);

// Get the result from the stack
int result;
glu_get_int(vm, 0, &result);
assert(result == 42);

// Clean up
glu_free_vm(vm);
```

Sources: [c-api/src/lib.rs:273-316](), [c-api/src/lib.rs:333-356]()

## Function Workflow in Detail

When working with functions between Gluon and Rust, the marshaling system handles the conversion of arguments and return values automatically:

```mermaid
sequenceDiagram
    participant Rust as Rust Code
    participant API as Gluon API
    participant VM as Gluon VM
    
    note over Rust,VM: Calling Gluon from Rust
    
    Rust->>VM: Obtain Function reference
    Rust->>API: Call function.call(args...)
    API->>API: Convert arguments with Pushable
    API->>VM: Push arguments to stack
    API->>VM: Execute function
    VM->>API: Return value on stack
    API->>API: Extract with Getable
    API->>Rust: Return typed result
    
    note over Rust,VM: Calling Rust from Gluon
    
    VM->>API: Invoke registered Rust function
    API->>API: Extract arguments with Getable
    API->>Rust: Call function with typed args
    Rust->>API: Return result
    API->>API: Convert result with Pushable
    API->>VM: Push result to stack
```

Sources: [vm/src/api/function.rs:407-475](), [vm/src/api/function.rs:266-317]()

## Conclusion

Gluon's API and integration system provides a comprehensive way to use Gluon within Rust applications and to expose Gluon to other languages via the C API. The type marshaling system, function interoperability, and optional serialization support enable seamless integration of Gluon with host applications.

For more information on the VM internals that underpin this API, see [Virtual Machine](#4). For details on embedding Gluon in an application, the [REPL](#6.1) provides a good example implementation.

---

