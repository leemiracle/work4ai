<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 7 Core Engine · fetched 2026-11-12 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/net.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs

</details>



The Core Engine is the foundation upon which the Fyrox Engine is built. It provides fundamental systems that enable other components of the engine to operate efficiently, safely, and with a high degree of flexibility. This page introduces the key systems of the Core Engine, focusing on the runtime reflection system, property inheritance mechanisms, and handle-based memory management.

For information about the overall engine architecture, see [Overview](#1).

## Key Components

The Core Engine consists of several critical subsystems:

1. **Reflection System**: Enables runtime type inspection and property manipulation
2. **Property Inheritance**: Provides mechanisms for inheriting properties from parent objects
3. **Handle System**: Offers safe references to objects in memory pools
4. **Visitor System**: Supports serialization and deserialization of engine objects

Together, these systems create a solid foundation that allows the rest of the engine to function with robustness and flexibility.

Sources: [fyrox-core/src/reflect.rs:21-22](), [fyrox-core/src/variable.rs:21-23]()

## Reflection System

The Reflection System provides runtime type information and property access capabilities. It allows inspection and manipulation of objects at runtime, which is essential for editor functionality, serialization, and dynamic behavior.

```mermaid
classDiagram
    class Reflect {
        <<trait>>
        +source_path() static
        +derived_types() static
        +query_derived_types()
        +type_name()
        +doc()
        +fields_ref()
        +fields_mut()
        +into_any()
        +as_any()
        +as_any_mut()
        +as_reflect()
        +as_reflect_mut()
        +set()
        +set_field()
        +field()
        +field_mut()
    }

    class FieldRef {
        +metadata: FieldMetadata
        +value: dyn FieldValue
        +cast_value()
    }

    class FieldMut {
        +metadata: FieldMetadata
        +value: dyn FieldValue
    }

    class FieldMetadata {
        +name: str
        +display_name: str
        +description: str
        +tag: str
        +doc: str
        +read_only: bool
        +immutable_collection: bool
        +min_value: Option<f64>
        +max_value: Option<f64>
        +step: Option<f64>
        +precision: Option<usize>
    }

    class ReflectArray {
        <<trait>>
        +reflect_index()
        +reflect_index_mut()
        +reflect_len()
    }

    class ReflectList {
        <<trait>>
        +reflect_push()
        +reflect_pop()
        +reflect_remove()
        +reflect_insert()
    }

    class ReflectInheritableVariable {
        <<trait>>
        +try_inherit()
        +reset_modified_flag()
        +flags()
        +set_flags()
        +is_modified()
        +value_equals()
        +clone_value_box()
        +mark_modified()
        +inner_value_mut()
        +inner_value_ref()
    }

    class ResolvePath {
        <<trait>>
        +resolve_path()
        +resolve_path_mut()
        +get_resolve_path()
        +get_resolve_path_mut()
    }

    Reflect <|-- ReflectArray
    ReflectArray <|-- ReflectList
    Reflect <|-- ReflectInheritableVariable
    Reflect ..|> ResolvePath
```

### Reflect Trait

The core of the reflection system is the `Reflect` trait, which provides a standard interface for runtime type inspection and manipulation. This trait allows:

1. Type information retrieval
2. Field access and modification
3. Type casting
4. Path-based property access

```rust
pub trait Reflect: ReflectBase {
    fn source_path() -> &'static str;
    fn derived_types() -> &'static [TypeId];
    fn query_derived_types(&self) -> &'static [TypeId];
    fn type_name(&self) -> &'static str;
    fn doc(&self) -> &'static str;
    fn fields_ref(&self, func: &mut dyn FnMut(&[FieldRef]));
    fn fields_mut(&mut self, func: &mut dyn FnMut(&mut [FieldMut]));
    // ...and many other methods
}
```

The reflection system is designed to be ergonomic through procedural macros that automatically implement the `Reflect` trait for user types.

### Field Access

Fields are accessed through callback-based methods to avoid memory allocation overhead:

```rust
// To access fields by name
my_object.field("field_name", &mut |field_opt| {
    if let Some(field) = field_opt {
        // Use field...
    }
});

// To access all fields at once
my_object.fields_ref(&mut |fields| {
    for field in fields {
        // Use field.metadata.name, field.value, etc.
    }
});
```

### Path Resolution

The reflection system supports path-based property access, allowing for deep property traversal:

```rust
// Access nested properties with path syntax
my_object.resolve_path("outer.inner.value", &mut |result| {
    match result {
        Ok(value) => {/* Use value */},
        Err(error) => {/* Handle error */}
    }
});
```

Paths can include array indices and map keys:
- `some_array[0]` - Access array element by index
- `some_map[key]` - Access map element by key
- `nested.path[0].field` - Complex path with nesting

Sources: [fyrox-core/src/reflect.rs:232-251](), [fyrox-core/src/reflect.rs:516-528](), [fyrox-core-derive/src/reflect.rs:232-237]()

## Property Inheritance

The property inheritance system allows objects to inherit values from parent objects while tracking modifications. This is particularly useful for resource inheritance, where derived resources can inherit properties from their base resources.

```mermaid
classDiagram
    class InheritableVariable~T~ {
        -value: T
        -flags: Cell~VariableFlags~
        +new_modified()
        +new_non_modified()
        +new_with_flags()
        +set_value_and_mark_modified()
        +set_value_with_flags()
        +set_value_silent()
        +get_value_ref()
        +get_value_mut_and_mark_modified()
        +get_value_mut_silent()
        +is_modified()
        +mark_modified()
        +take()
    }

    class VariableFlags {
        +NONE
        +MODIFIED
        +NEED_SYNC
    }

    class Reflect {
        <<trait>>
    }

    class ReflectInheritableVariable {
        <<trait>>
        +try_inherit()
        +reset_modified_flag()
        +flags()
        +set_flags()
        +is_modified()
        +value_equals()
        +clone_value_box()
        +mark_modified()
        +inner_value_mut()
        +inner_value_ref()
    }

    InheritableVariable ..> VariableFlags
    InheritableVariable ..|> Reflect
    InheritableVariable ..|> ReflectInheritableVariable
```

### InheritableVariable

The `InheritableVariable<T>` is a wrapper type that tracks whether a value has been modified. This tracking enables the property inheritance system:

```rust
pub struct InheritableVariable<T> {
    value: T,
    flags: Cell<VariableFlags>,
}
```

Key features of `InheritableVariable<T>`:

1. **Modification Tracking**: Using the `MODIFIED` flag, it tracks when values are changed
2. **Automatic Marking**: Through the `DerefMut` implementation, values are automatically marked as modified when accessed mutably
3. **Silent Modification**: Special methods allow modifying values without marking them as modified
4. **Inheritance Control**: Values can be inherited from parent objects if not modified

### Inheritance Process

The inheritance process is handled through the `try_inherit_properties` function:

```rust
pub fn try_inherit_properties(
    child: &mut dyn Reflect,
    parent: &dyn Reflect,
    ignored_types: &[TypeId],
) -> Result<(), InheritError>
```

This function:
1. Recursively traverses the fields of both child and parent objects
2. For unmodified inheritable variables in the child, copies values from the parent
3. Handles collections specially, inheriting items individually if collections have matching sizes
4. Respects types in the `ignored_types` list by not inheriting them

### Use Cases

The property inheritance system is particularly useful for:

1. **Resource Templates**: Creating variations of resources while maintaining a link to the original
2. **Object Hierarchies**: Building complex object hierarchies with shared properties
3. **Prefab Instantiation**: Creating instances of prefabs while allowing per-instance customization

A common application is in scene editing, where modified properties of instantiated objects are preserved while unmodified ones track changes from the source template.

Sources: [fyrox-core/src/variable.rs:84-101](), [fyrox-core/src/variable.rs:637-733](), [fyrox-ui/src/node/mod.rs:249-272]()

## Handle System

The Handle System provides a safe way to reference objects in memory pools without the issues of dangling pointers or invalid references. It's a crucial part of the engine's memory management strategy.

```mermaid
classDiagram
    class Handle~T~ {
        +index: u32
        +generation: u32
        -type_marker: PhantomData~T~
        +NONE: Handle~T~ static
        +is_none()
        +is_some()
        +index()
        +generation()
        +new()
        +transmute()
        +decode_from_u128()
        +encode_to_u128()
    }

    class AtomicHandle {
        -0: AtomicUsize
        +none()
        +new()
        +set()
        +set_from_handle()
        +is_some()
        +is_none()
        +index()
        +generation()
    }

    class ErasedHandle {
        +index: u32
        +generation: u32
        +none()
        +new()
        +is_some()
        +is_none()
        +index()
        +generation()
    }

    class ReflectHandle {
        <<trait>>
        +reflect_inner_type_id()
        +reflect_inner_type_name()
        +reflect_is_some()
        +reflect_set_index()
        +reflect_index()
        +reflect_set_generation()
        +reflect_generation()
        +reflect_as_erased()
    }

    Handle ..|> ReflectHandle
    Handle --> ErasedHandle : converts to
    AtomicHandle --> Handle : converts to
    Handle --> AtomicHandle : converts from
```

### Handle<T>

The `Handle<T>` is a type-safe reference to an object in a memory pool:

```rust
pub struct Handle<T> {
    pub(super) index: u32,
    pub(super) generation: u32,
    pub(super) type_marker: PhantomData<T>,
}
```

Key components:
1. **Index**: Points to a location in the pool
2. **Generation**: Ensures the reference is still valid (matches the generation of the target object)
3. **Type Marker**: Provides type safety at compile time

### Handle Variants

The Handle System includes several specialized handle types:

1. **Handle<T>**: Type-safe reference to an object of type T
2. **AtomicHandle**: Thread-safe handle with atomic operations
3. **ErasedHandle**: Type-erased handle that can be used across type boundaries

### Safety Mechanisms

The Handle System uses several mechanisms to ensure memory safety:

1. **Generation Checking**: Each slot in a pool has a generation counter that's incremented when the object is removed. A handle is valid only if its generation matches the slot's generation.
2. **None Handles**: Special `NONE` handles that represent absence of a reference
3. **Type Safety**: Generic parameter ensures type safety at compile time

### Handle Usage

Handles are used throughout the engine to reference objects in various pools:

```rust
// Creating a handle
let handle = Handle::<Node>::new(index, generation);

// Checking if a handle is valid
if handle.is_some() {
    // Use handle...
}

// Converting between handle types
let erased_handle: ErasedHandle = handle.into();
let typed_handle: Handle<Node> = erased_handle.into();
```

The Handle System provides a balance between safety and performance, avoiding the overhead of reference counting while still preventing invalid memory access.

Sources: [fyrox-core/src/pool/handle.rs:37-51](), [fyrox-core/src/pool/handle.rs:236-280](), [fyrox-core/src/pool/handle.rs:334-395](), [fyrox-core/src/pool/handle.rs:415-507]()

## Core Engine Integration

The Core Engine components are integrated throughout the Fyrox Engine, providing essential functionality to higher-level systems.

```mermaid
flowchart TD
    CoreEngine["Core Engine"] --> SceneSystem["Scene System"]
    CoreEngine --> RenderingSystem["Rendering System"]
    CoreEngine --> UISystem["UI System"]
    CoreEngine --> ResourceSystem["Resource System"]
    CoreEngine --> AnimationSystem["Animation System"]
    
    subgraph CoreEngine["Core Engine"]
        Reflection["Reflection System"]
        PropertyInheritance["Property Inheritance"]
        HandleSystem["Handle System"]
        VisitorSystem["Visitor System"]
    end
    
    subgraph Functionality["Core Functionality"]
        Reflection --> Serialization["Serialization"]
        Reflection --> PropertyEditing["Property Editing"]
        Reflection --> TypeInspection["Type Inspection"]
        
        PropertyInheritance --> ResourceTemplates["Resource Templates"]
        PropertyInheritance --> PrefabSystem["Prefab System"]
        
        HandleSystem --> SafeReferences["Safe References"]
        HandleSystem --> ObjectPooling["Object Pooling"]
        
        VisitorSystem --> DataPersistence["Data Persistence"]
        VisitorSystem --> SceneSaving["Scene Saving"]
    end
```

### Reflection in UI System

The UI system uses reflection to provide property editing capabilities:

```rust
impl UiNode {
    pub(crate) fn set_inheritance_data(
        &mut self,
        original_handle: Handle<UiNode>,
        model: Resource<UserInterface>,
    ) {
        // Notify instantiated node about resource it was created from.
        self.resource = Some(model.clone());

        // Reset resource instance root flag
        self.is_resource_instance_root = false;

        // Reset inheritable properties
        self.as_reflect_mut(&mut |reflect| {
            variable::mark_inheritable_properties_non_modified(
                reflect,
                &[TypeId::of::<UntypedResource>()],
            )
        });

        // Fill original handles to instances.
        self.original_handle_in_resource = original_handle;
    }
}
```

### Property Inheritance in Animations

The animation system uses property inheritance for transitions between states:

```rust
impl<T: EntityId> Transition<T> {
    pub fn calculate_value(
        &self,
        parameters: &ParameterContainer,
        animations: &AnimationContainer<T>,
    ) -> bool {
        match &self.rule {
            Some(rule) => rule.calculate_value(parameters, animations),
            None => true,
        }
    }
}
```

### Handle System in Scene Graph

The scene graph heavily uses handles for node references:

```rust
pub struct Limb {
    /// A handle of a scene node, that is used as a bone in some other scene node (mesh).
    pub bone: Handle<Node>,
    /// A handle to a rigid body scene node.
    pub physical_bone: Handle<Node>,
    /// A set of children limbs.
    pub children: Vec<Limb>,
}
```

Sources: [fyrox-ui/src/node/mod.rs:249-272](), [fyrox-animation/src/machine/transition.rs:443-453](), [fyrox-impl/src/scene/ragdoll.rs:57-64]()

## Core Engine and Scripts

The Script System builds on the Core Engine to provide a flexible way to add custom behavior to scene nodes.

```mermaid
classDiagram
    class ScriptTrait {
        <<trait>>
        +on_init()
        +on_start()
        +on_deinit()
        +on_os_event()
        +on_update()
        +on_message()
    }

    class BaseScript {
        <<trait>>
        +clone_box()
        +as_any_ref()
        +as_any_ref_mut()
        +id()
    }

    class Script {
        -instance: Box~dyn ScriptTrait~
        -initialized: bool
        -started: bool
    }

    class ScriptContext {
        +dt: f32
        +elapsed_time: f32
        +plugins: PluginsRefMut
        +handle: Handle~Node~
        +scene: &mut Scene
        +scene_handle: Handle~Scene~
        +resource_manager: &ResourceManager
        +message_sender: &ScriptMessageSender
        +message_dispatcher: &mut ScriptMessageDispatcher
        +task_pool: &mut TaskPoolHandler
        +graphics_context: &mut GraphicsContext
        +user_interfaces: &mut UiContainer
        +script_index: usize
    }

    class ScriptMessageContext {
        +dt: f32
        +elapsed_time: f32
        +plugins: PluginsRefMut
        +handle: Handle~Node~
        +scene: &mut Scene
        +scene_handle: Handle~Scene~
        +resource_manager: &ResourceManager
        +message_sender: &ScriptMessageSender
        +task_pool: &mut TaskPoolHandler
        +graphics_context: &mut GraphicsContext
        +user_interfaces: &mut UiContainer
        +script_index: usize
    }

    BaseScript <|-- ScriptTrait
    Script o-- ScriptTrait
    ScriptTrait ..> ScriptContext : uses
    ScriptTrait ..> ScriptMessageContext : uses
```

The Script System demonstrates how the Core Engine's reflection capabilities enable powerful features:

1. **Dynamic Script Loading**: Scripts can be loaded and instantiated at runtime
2. **Property Editing**: Script properties can be edited in the editor
3. **Serialization**: Scripts can be saved and loaded with scenes
4. **Type Safety**: The handle system ensures safe access to scene objects

Sources: [fyrox-impl/src/script/mod.rs:572-654](), [fyrox-impl/src/script/mod.rs:657-663](), [fyrox-impl/src/script/mod.rs:315-399]()

## Summary

The Core Engine provides the foundational systems that enable the rest of the Fyrox Engine to function with flexibility, safety, and performance. Through its reflection system, property inheritance mechanism, and handle-based memory management, it creates a solid base upon which higher-level systems can be built.

The key benefits of the Core Engine include:

1. **Runtime Flexibility**: The reflection system enables dynamic behavior and editor functionality
2. **Inheritance-Based Customization**: The property inheritance system allows for efficient resource variability
3. **Memory Safety**: The handle system prevents invalid memory access without the overhead of reference counting
4. **Serialization Support**: The visitor system enables data persistence and scene loading/saving

These systems work together to create a robust foundation for game development with Fyrox.

---

