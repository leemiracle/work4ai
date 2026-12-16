<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 6 Utilities · fetched 2026-11-12 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/utils/Array.java
- gdx/src/com/badlogic/gdx/utils/ArrayMap.java
- gdx/src/com/badlogic/gdx/utils/BooleanArray.java
- gdx/src/com/badlogic/gdx/utils/ByteArray.java
- gdx/src/com/badlogic/gdx/utils/CharArray.java
- gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java
- gdx/src/com/badlogic/gdx/utils/FloatArray.java
- gdx/src/com/badlogic/gdx/utils/IdentityMap.java
- gdx/src/com/badlogic/gdx/utils/IntArray.java
- gdx/src/com/badlogic/gdx/utils/IntFloatMap.java
- gdx/src/com/badlogic/gdx/utils/IntIntMap.java
- gdx/src/com/badlogic/gdx/utils/IntMap.java
- gdx/src/com/badlogic/gdx/utils/IntSet.java
- gdx/src/com/badlogic/gdx/utils/LongArray.java
- gdx/src/com/badlogic/gdx/utils/LongMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectFloatMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectIntMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectSet.java
- gdx/src/com/badlogic/gdx/utils/OrderedMap.java
- gdx/src/com/badlogic/gdx/utils/OrderedSet.java
- gdx/src/com/badlogic/gdx/utils/ShortArray.java
- gdx/src/com/badlogic/gdx/utils/SnapshotArray.java

</details>



The LibGDX Utilities package (`com.badlogic.gdx.utils`) provides a comprehensive set of helper classes designed to optimize and simplify common programming tasks in game development. These utilities cover specialized collections, serialization frameworks, asset management, particle systems, and tiled map support. They are tailored for high performance and cross-platform compatibility, ensuring efficient use of memory and CPU across desktop, mobile, and web platforms.

This page gives a high-level overview of the utility subsystems and their interrelations. Detailed explanations and usage guides for each are provided in dedicated child pages.

---

## 6.1 Collections

LibGDX offers an extensive suite of custom collection classes optimized for game development. They are designed to avoid the boxing/unboxing overhead of standard Java collections for primitive types, and to provide fast predictable iteration and modification behaviors.

### Key Features of LibGDX Collections

- **Primitive Collections:** Includes arrays and maps for primitive types such as `IntArray`, `FloatArray`, `LongArray`, `IntIntMap`, `IntFloatMap`, `ObjectIntMap`, and others.
- **Object Collections:** Generic implementations like `Array<T>`, `ObjectMap<K, V>`, and `ObjectSet<T>` providing unordered or ordered collections.
- **Specialized Collections:** Classes such as `SnapshotArray` and `DelayedRemovalArray` support safe modification during iteration.

### Conceptual Diagram of Collections

```mermaid
classDiagram
    class Array~T~ {
        +T[] items
        +int size
        +boolean ordered
        +add()
        +removeIndex()
        +get()
    }
    class IntArray {
        +int[] items
        +int size
        +boolean ordered
        +add()
        +removeIndex()
        +get()
    }
    class FloatArray {
        +float[] items
        +int size
        +boolean ordered
    }
    class ObjectMap~K,V~ {
        +int size
        +K[] keyTable
        +V[] valueTable
        +put()
        +get()
    }
    class IntIntMap {
        +int[] keyTable
        +int[] valueTable
        +put()
        +get()
    }
    class ObjectSet~T~ {
        +T[] keyTable
        +add()
        +contains()
    }
    class SnapshotArray~T~ {
        +begin()
        +end()
        +snapshot
    }
    class DelayedRemovalArray~T~ {
        +begin()
        +end()
        +delayed removal logic
    }

    Array~T~ <|-- SnapshotArray~T~
    Array~T~ <|-- DelayedRemovalArray~T~
```

### Design Highlights

- Collections like `Array<T>` offer both *ordered* and *unordered* modes. Unordered arrays eliminate costly memory copies on removal by swapping with the last element.
- Maps such as `ObjectMap<K,V>` use **linear probing** with **Fibonacci hashing** to minimize collisions and improve lookup speed.
- Primitive specialized collections avoid boxing, enabling better memory and performance characteristics.
- `SnapshotArray` and `DelayedRemovalArray` provide safe iteration with concurrent modifications by snapshotting or delaying removals respectively.

For comprehensive API details and usage patterns, see the child page [Collections](#6.1).

Sources:  
- [gdx/src/com/badlogic/gdx/utils/Array.java:27-36]()  
- [gdx/src/com/badlogic/gdx/utils/IntArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/FloatArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:25-39]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectSet.java:25-40]()

---

## 6.2 Serialization

Serialization utilities in LibGDX support JSON and XML formats, facilitating conversion between Java objects and data representations for storage or transmission.

### JSON Framework

- Core classes include `Json`, `JsonValue`, `JsonReader`, and `JsonWriter`.
- `JsonReader` parses raw JSON text into a tree of `JsonValue` nodes, representing arrays, objects, and primitive values.
- `Json` handles high-level serialization and deserialization with optional configuration for custom serializers.
- Supports advanced features like reading/writing UBJSON (binary JSON).
- Used extensively for data-driven game configuration and saving.

### XML Processing

- `XmlReader` provides a simple DOM-style parser with methods to access elements and attributes.
- Targets lightweight parsing scenarios such as loading tiled map assets and UI skinning resources.

### Serialization Data Flow

```mermaid
flowchart LR
    JsonReader["JsonReader.parse()"] --> JsonValue["JsonValue (tree node)"]
    JsonValue --> Json["Json.toJson() / fromJson()"]
    Json --> JsonWriter["JsonWriter.write()"]
    JsonValue -.-> PrimitiveData["Primitives & Collections"]

    subgraph Serialization_System
        JsonReader
        JsonValue
        Json
        JsonWriter
    end
```

The above flow illustrates parsing JSON text into an in-memory structure (`JsonValue`), then serializing/deserializing to/from Java objects through `Json`.

For detailed mechanisms, customization, and Skin resource integration, see the child page [Serialization](#6.2).

Sources:  
- [gdx/src/com/badlogic/gdx/utils/Json.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonReader.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonValue.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonWriter.java]()

---

## 6.3 Asset Management

LibGDX’s `AssetManager` abstracts asynchronous loading and management of game assets such as textures, fonts, sounds, and skins.

### AssetManager Features:

- **Asynchronous Loading:** Non-blocking load() calls with progress tracking for smooth startup/loading screens.
- **Dependency Resolution:** Automatically loads dependencies between assets (e.g., a Skin’s TextureAtlas).
- **Asset Loaders:** Uses specific `AssetLoader` instances to handle various formats.
- **Reference Counting:** Ensures assets are kept in memory as long as needed and disposed when no longer referenced.

This utility is critical for efficiently managing memory and load times in games with numerous resources.

For detailed concepts, supported asset types, and loader implementation, see the child page [Asset Management](#6.3).

Sources:  
- (Note: AssetManager code not provided in snippets, refer to LibGDX repo)

---

## 6.4 Particle Systems

LibGDX supports sophisticated particle effects in both 2D and 3D, facilitating rich visual effects like smoke, fire, and explosions.

### 2D Particles

- Main classes: `ParticleEffect`, `ParticleEmitter`, `ParticleEffectPool`.
- Particles are described using configuration files, supporting varied behaviors and animations.
- Emitters control particle emission, life cycle, and properties.

### 3D Particles

- Core classes: `ParticleController`, `ParticleSystem`.
- Supports billboard and point sprite batches for performance rendering.
- Modular design for complex particle behaviors combining multiple controllers.

Particle systems integrate with the rendering pipeline and can be pooled for memory efficiency.

For full API and usage examples, see the child page [Particle Systems](#6.4).

---

## 6.5 Tiled Maps

LibGDX provides a comprehensive framework for working with tiled maps created using the Tiled Map Editor.

### Tiled Map Support:

- Loaders for TMX (XML) and TMJ (JSON) formats via `TmxMapLoader` and `TmjMapLoader`.
- Supports tile layers, tile animations, and tile properties.
- Handles diverse map objects for scripting and gameplay logic.
- Offers multiple renderers for drawing tile maps efficiently.

This system enables rapid creation of complex 2D game worlds with flexible layer and object management.

For an in-depth guide, see the child page [Tiled Maps](#6.5).

---

## Utilities Overview Diagram: Concept to Code Entities

```mermaid
graph TD
    Utilities["LibGDX Utilities"] --> Collections["Collections (IntArray, ObjectMap, etc.)"]
    Utilities --> Serialization["Serialization (Json, JsonReader, Skin)"]
    Utilities --> AssetManagement["AssetManager"]
    Utilities --> ParticleSystems["Particle Systems (2D & 3D)"]
    Utilities --> TiledMaps["Tiled Map System"]

    Collections --> ArrayClass["Array.java"]
    Collections --> IntArrayClass["IntArray.java"]
    Collections --> FloatArrayClass["FloatArray.java"]
    Collections --> ObjectMapClass["ObjectMap.java"]

    Serialization --> JsonClass["Json.java"]
    Serialization --> JsonReaderClass["JsonReader.java"]
    Serialization --> JsonValueClass["JsonValue.java"]
    Serialization --> SkinClass["Skin (ui package)"]

    AssetManagement --> AssetManagerClass["AssetManager.java"]

    ParticleSystems --> ParticleEffect2D["ParticleEffect, ParticleEmitter"]
    ParticleSystems --> ParticleController3D["ParticleController, ParticleSystem"]

    TiledMaps --> TmxMapLoaderClass["TmxMapLoader.java"]
    TiledMaps --> TmjMapLoaderClass["TmjMapLoader.java"]
```

This diagram maps the major utility systems to their relevant code entities for easy navigation and understanding how the components relate.

---

## Performance Considerations

LibGDX Utilities are designed with the following performance optimizations:

- **Avoid Boxing:** Primitive type collections (`IntArray`, `FloatArray`, etc.) use raw arrays to eliminate boxing overhead [IntArray.java, FloatArray.java, LongArray.java].
- **Fibonacci Hashing:** Maps utilize Fibonacci hashing with linear probing to reduce collisions and improve lookup times [ObjectMap.java, IntIntMap.java].
- **Direct Array Access:** Collections expose their underlying arrays for direct iteration without method overhead [Array.java].
- **Safe Iteration Support:** Collections like `SnapshotArray` and `DelayedRemovalArray` enable safe modification during iteration without compromising performance.

---

For detailed technical and API documentation, consult the following child pages:

- [Collections](#6.1)
- [Serialization](#6.2)
- [Asset Management](#6.3)
- [Particle Systems](#6.4)
- [Tiled Maps](#6.5)

---

Sources:  
- [gdx/src/com/badlogic/gdx/utils/Array.java:27-36]()  
- [gdx/src/com/badlogic/gdx/utils/IntArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/FloatArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:25-39]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectSet.java:25-40]()  
- [gdx/src/com/badlogic/gdx/utils/Json.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonReader.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonValue.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonWriter.java]()

---

