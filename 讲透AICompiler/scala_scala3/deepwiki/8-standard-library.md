<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 8 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/scala/Array.scala](library/src/scala/Array.scala)
- [library/src/scala/Console.scala](library/src/scala/Console.scala)
- [library/src/scala/Option.scala](library/src/scala/Option.scala)
- [library/src/scala/Predef.scala](library/src/scala/Predef.scala)
- [library/src/scala/collection/ArrayOps.scala](library/src/scala/collection/ArrayOps.scala)
- [library/src/scala/collection/BuildFrom.scala](library/src/scala/collection/BuildFrom.scala)
- [library/src/scala/collection/Factory.scala](library/src/scala/collection/Factory.scala)
- [library/src/scala/collection/IndexedSeq.scala](library/src/scala/collection/IndexedSeq.scala)
- [library/src/scala/collection/IndexedSeqView.scala](library/src/scala/collection/IndexedSeqView.scala)
- [library/src/scala/collection/Iterable.scala](library/src/scala/collection/Iterable.scala)
- [library/src/scala/collection/IterableOnce.scala](library/src/scala/collection/IterableOnce.scala)
- [library/src/scala/collection/Iterator.scala](library/src/scala/collection/Iterator.scala)
- [library/src/scala/collection/MapView.scala](library/src/scala/collection/MapView.scala)
- [library/src/scala/collection/Searching.scala](library/src/scala/collection/Searching.scala)
- [library/src/scala/collection/SeqView.scala](library/src/scala/collection/SeqView.scala)
- [library/src/scala/collection/StrictOptimizedIterableOps.scala](library/src/scala/collection/StrictOptimizedIterableOps.scala)
- [library/src/scala/collection/StrictOptimizedSeqOps.scala](library/src/scala/collection/StrictOptimizedSeqOps.scala)
- [library/src/scala/collection/StringOps.scala](library/src/scala/collection/StringOps.scala)
- [library/src/scala/collection/View.scala](library/src/scala/collection/View.scala)
- [library/src/scala/collection/immutable/ArraySeq.scala](library/src/scala/collection/immutable/ArraySeq.scala)
- [library/src/scala/collection/immutable/ChampCommon.scala](library/src/scala/collection/immutable/ChampCommon.scala)
- [library/src/scala/collection/immutable/LazyList.scala](library/src/scala/collection/immutable/LazyList.scala)
- [library/src/scala/collection/immutable/List.scala](library/src/scala/collection/immutable/List.scala)
- [library/src/scala/collection/immutable/NumericRange.scala](library/src/scala/collection/immutable/NumericRange.scala)
- [library/src/scala/collection/immutable/Queue.scala](library/src/scala/collection/immutable/Queue.scala)
- [library/src/scala/collection/immutable/Range.scala](library/src/scala/collection/immutable/Range.scala)
- [library/src/scala/collection/immutable/Stream.scala](library/src/scala/collection/immutable/Stream.scala)
- [library/src/scala/collection/immutable/StrictOptimizedSeqOps.scala](library/src/scala/collection/immutable/StrictOptimizedSeqOps.scala)
- [library/src/scala/collection/immutable/Vector.scala](library/src/scala/collection/immutable/Vector.scala)
- [library/src/scala/collection/immutable/WrappedString.scala](library/src/scala/collection/immutable/WrappedString.scala)
- [library/src/scala/collection/mutable/ArrayBuffer.scala](library/src/scala/collection/mutable/ArrayBuffer.scala)
- [library/src/scala/collection/mutable/ArrayBuilder.scala](library/src/scala/collection/mutable/ArrayBuilder.scala)
- [library/src/scala/collection/mutable/ArrayDeque.scala](library/src/scala/collection/mutable/ArrayDeque.scala)
- [library/src/scala/collection/mutable/ArraySeq.scala](library/src/scala/collection/mutable/ArraySeq.scala)
- [library/src/scala/collection/mutable/Buffer.scala](library/src/scala/collection/mutable/Buffer.scala)
- [library/src/scala/collection/mutable/Builder.scala](library/src/scala/collection/mutable/Builder.scala)
- [library/src/scala/collection/mutable/ListBuffer.scala](library/src/scala/collection/mutable/ListBuffer.scala)
- [library/src/scala/collection/mutable/MultiMap.scala](library/src/scala/collection/mutable/MultiMap.scala)
- [library/src/scala/collection/mutable/PriorityQueue.scala](library/src/scala/collection/mutable/PriorityQueue.scala)
- [library/src/scala/collection/mutable/Queue.scala](library/src/scala/collection/mutable/Queue.scala)
- [library/src/scala/collection/mutable/Stack.scala](library/src/scala/collection/mutable/Stack.scala)
- [library/src/scala/collection/mutable/StringBuilder.scala](library/src/scala/collection/mutable/StringBuilder.scala)
- [library/src/scala/collection/mutable/UnrolledBuffer.scala](library/src/scala/collection/mutable/UnrolledBuffer.scala)
- [library/src/scala/math/ScalaNumber.java](library/src/scala/math/ScalaNumber.java)
- [library/src/scala/package.scala](library/src/scala/package.scala)
- [library/src/scala/runtime/BoxesRunTime.java](library/src/scala/runtime/BoxesRunTime.java)
- [library/src/scala/runtime/ScalaRunTime.scala](library/src/scala/runtime/ScalaRunTime.scala)
- [library/src/scala/runtime/Tuple2Zipped.scala](library/src/scala/runtime/Tuple2Zipped.scala)
- [library/src/scala/runtime/Tuple3Zipped.scala](library/src/scala/runtime/Tuple3Zipped.scala)
- [library/test/scala/runtime/BoxesRunTimeTest.scala](library/test/scala/runtime/BoxesRunTimeTest.scala)

</details>



The Scala 3 Standard Library provides the fundamental data structures, runtime support, and utility functions required by all Scala programs. This page provides an architectural overview of the library's organization and core subsystems.

For detailed information on specific components:
- Collections framework: see [Collections Framework](#8.1)
- Runtime support mechanisms: see [Runtime Support](#8.2)
- `Predef` object and core utilities: see [Predef and Core Utilities](#8.3)
- Concurrency and I/O: see [Concurrency and I/O](#8.4)
- Compile-time operations: see [Compile-Time Operations](#8.5)

## Library Organization

The Standard Library is organized into several key packages under `library/src/scala/`:

| Package | Purpose | Key Classes/Objects |
|---------|---------|---------------------|
| `scala/` | Core types, automatic imports | `Predef` [library/src/scala/Predef.scala:108](), `Array` [library/src/scala/Array.scala:38]() |
| `scala/collection/` | Base collection traits and iterators | `IterableOnce` [library/src/scala/collection/IterableOnce.scala:50](), `Iterator` [library/src/scala/collection/Iterator.scala:78](), `Iterable` [library/src/scala/collection/Iterable.scala:31](), `Seq` [library/src/scala/collection/Seq.scala:27]() |
| `scala/collection/immutable/` | Persistent data structures | `List` [library/src/scala/collection/immutable/List.scala:83](), `Vector` [library/src/scala/collection/immutable/Vector.scala:119](), `LazyList` [library/src/scala/collection/immutable/LazyList.scala:27]() |
| `scala/collection/mutable/` | In-place modifiable collections | `ArrayBuffer` [library/src/scala/collection/mutable/ArrayBuffer.scala:43](), `ListBuffer` [library/src/scala/collection/mutable/ListBuffer.scala:42]() |
| `scala/runtime/` | Low-level runtime support | `ScalaRunTime` [library/src/scala/runtime/ScalaRunTime.scala:30](), `BoxesRunTime` [library/src/scala/runtime/BoxesRunTime.java:13]() |
| `scala/reflect/` | Runtime type information | `ClassTag` [library/src/scala/reflect/ClassTag.scala:1](), `Manifest` [library/src/scala/reflect/Manifest.scala:51]() |
| `scala/concurrent/` | Concurrency primitives | `Future` [library/src/scala/concurrent/Future.scala:1](), `Promise` [library/src/scala/concurrent/Promise.scala:1]() |
| `scala/sys/process/` | External process management | `Process` [library/src/scala/sys/process/Process.scala:1]() |
| `scala/compiletime/` | Compile-time operations | `erasedValue` [library/src/scala/compiletime/package.scala:1](), `summonFrom` [library/src/scala/compiletime/package.scala:1]() |

Sources: [library/src/scala/Predef.scala:1-685](), [library/src/scala/collection/IterableOnce.scala:1-250](), [library/src/scala/runtime/ScalaRunTime.scala:1-312]()

## Core Subsystems

The Standard Library consists of five primary subsystems:

1. **Predef and Core Utilities**: Automatically imported definitions, type aliases, implicit conversions, and utility functions available in all compilation units.
2. **Collections Framework**: Hierarchical trait-based collections with immutable and mutable implementations.
3. **Runtime Support**: Low-level runtime methods for arrays, boxing/unboxing, case classes, and lazy vals.
4. **Concurrency and I/O**: Primitives for asynchronous programming, thread synchronization, and external process management.
5. **Compile-Time Operations**: Utilities for metaprogramming and compile-time computation.

## Architecture Overview

**Diagram: Standard Library Architecture - Core Components**

```mermaid
graph TB
    subgraph "Automatic Imports"
        PredefObject["Predef object<br/>library/src/scala/Predef.scala:108"]
        LowPriorityImplicits["LowPriorityImplicits<br/>library/src/scala/Predef.scala:622"]
    end
    
    subgraph "Array Support"
        ArrayObject["Array object<br/>library/src/scala/Array.scala:38"]
        ArrayOps["ArrayOps[A]<br/>library/src/scala/collection/ArrayOps.scala:57"]
        ArrayBuilder["ArrayBuilder[T]<br/>library/src/scala/collection/mutable/ArrayBuilder.scala:1"]
    end
    
    subgraph "Runtime Operations"
        ScalaRunTime["ScalaRunTime object<br/>library/src/scala/runtime/ScalaRunTime.scala:30"]
        BoxesRunTime["BoxesRunTime<br/>library/src/scala/runtime/BoxesRunTime.java:13"]
        array_apply["array_apply(xs, idx)<br/>library/src/scala/runtime/ScalaRunTime.scala:69"]
        array_update["array_update(xs, idx, value)<br/>library/src/scala/runtime/ScalaRunTime.scala:90"]
        wrapIntArray["wrapIntArray(xs)<br/>library/src/scala/runtime/ScalaRunTime.scala:302"]
    end
    
    subgraph "Type Tags"
        ClassTag["ClassTag[T]<br/>library/src/scala/reflect/ClassTag.scala:1"]
        Manifest["Manifest[T]<br/>library/src/scala/reflect/Manifest.scala:51"]
    end

    subgraph "Compile-Time"
        CompiletimePackage["scala.compiletime<br/>library/src/scala/compiletime/package.scala"]
        ErasedValue["erasedValue[T]<br/>library/src/scala/compiletime/package.scala:1"]
        SummonFrom["summonFrom[T]<br/>library/src/scala/compiletime/package.scala:1"]
    end

    subgraph "Concurrency & I/O"
        Future["Future<br/>scala.concurrent.Future"]
        Promise["Promise<br/>scala.concurrent.Promise"]
        Process["Process<br/>scala.sys.process.Process"]
    end
    
    PredefObject --> ArrayOps
    PredefObject --> LowPriorityImplicits
    LowPriorityImplicits --> ArrayOps
    
    ArrayObject --> ArrayBuilder
    ArrayObject --> ClassTag
    
    PredefObject --> ScalaRunTime
    ScalaRunTime --> BoxesRunTime
    ScalaRunTime --> array_apply
    ScalaRunTime --> array_update
    ScalaRunTime --> wrapIntArray
    
    ArrayOps --> ClassTag
    ArrayBuilder --> ClassTag
    
    Manifest --> ClassTag

    CompiletimePackage --> ErasedValue
    CompiletimePackage --> SummonFrom

    Future --> Promise
    Process --> Future
```

**Diagram: Collection Type Hierarchy**

```mermaid
graph TB
    subgraph "Base Traits"
        IterableOnce["IterableOnce[+A]<br/>library/src/scala/collection/IterableOnce.scala:50"]
        Iterator["Iterator[+A]<br/>library/src/scala/collection/Iterator.scala:78"]
        Iterable["Iterable[+A]<br/>library/src/scala/collection/Iterable.scala:31"]
    end
    
    subgraph "Sequence Hierarchy"
        Seq["Seq[+A]<br/>library/src/scala/collection/Seq.scala:27"]
        IndexedSeq["IndexedSeq[+A]<br/>library/src/scala/collection/IndexedSeq.scala:27"]
        LinearSeq["LinearSeq[+A]<br/>library/src/scala/collection/LinearSeq.scala:27"]
    end
    
    subgraph "Immutable Sequences"
        List["List[+A]<br/>library/src/scala/collection/immutable/List.scala:83"]
        ColonColon["::[+A]<br/>library/src/scala/collection/immutable/List.scala:103"]
        Nil["Nil object<br/>library/src/scala/collection/immutable/List.scala:444"]
        Vector["Vector[+A]<br/>library/src/scala/collection/immutable/Vector.scala:119"]
        Vector1["Vector1[+A]<br/>library/src/scala/collection/immutable/Vector.scala:101"]
        Vector2["Vector2[+A]<br/>library/src/scala/collection/immutable/Vector.scala:101"]
        LazyList["LazyList[+A]<br/>library/src/scala/collection/immutable/LazyList.scala:27"]
        ArraySeqImm["ArraySeq[+A]<br/>library/src/scala/collection/immutable/ArraySeq.scala:27"]
        Range["Range<br/>library/src/scala/collection/immutable/Range.scala:64"]
        NumericRange["NumericRange<br/>library/src/scala/collection/immutable/NumericRange.scala:27"]
    end
    
    subgraph "Mutable Sequences"
        ArrayBuffer["ArrayBuffer[A]<br/>library/src/scala/collection/mutable/ArrayBuffer.scala:43"]
        ListBuffer["ListBuffer[A]<br/>library/src/scala/collection/mutable/ListBuffer.scala:42"]
        ArrayDeque["ArrayDeque[A]<br/>library/src/scala/collection/mutable/ArrayDeque.scala:27"]
        ArraySeqMut["ArraySeq[A]<br/>library/src/scala/collection/mutable/ArraySeq.scala:27"]
    end

    subgraph "Maps and Sets"
        Map["Map[K,+V]<br/>scala.collection.Map"]
        Set["Set[A]<br/>scala.collection.Set"]
        HashMap["HashMap[K,+V]<br/>scala.collection.immutable.HashMap"]
        HashSet["HashSet[A]<br/>scala.collection.immutable.HashSet"]
        TreeMap["TreeMap[K,V]<br/>scala.collection.immutable.TreeMap"]
        TreeSet["TreeSet[A]<br/>scala.collection.immutable.TreeSet"]
    end
    
    IterableOnce --> Iterator
    IterableOnce --> Iterable
    Iterable --> Seq
    Iterable --> Map
    Iterable --> Set
    
    Seq --> IndexedSeq
    Seq --> LinearSeq
    
    IndexedSeq --> Vector
    IndexedSeq --> ArraySeqImm
    IndexedSeq --> ArrayBuffer
    IndexedSeq --> ArrayDeque
    IndexedSeq --> ArraySeqMut
    IndexedSeq --> Range
    Range --> NumericRange
    
    LinearSeq --> List
    List --> ColonColon
    List --> Nil
    LinearSeq --> LazyList
    LinearSeq --> ListBuffer
    
    Map --> HashMap
    Map --> TreeMap
    Set --> HashSet
    Set --> TreeSet
```

The architecture follows a layered design with three main tiers:

1.  **Core Runtime Layer**: `Predef` object provides automatic imports [library/src/scala/Predef.scala:108](), `ScalaRunTime` provides low-level operations [library/src/scala/runtime/ScalaRunTime.scala:30](), and `BoxesRunTime` handles boxing/unboxing [library/src/scala/runtime/BoxesRunTime.java:13](). The `scala.compiletime` package offers compile-time metaprogramming utilities.
2.  **Collection Abstractions**: Base traits like `IterableOnce` [library/src/scala/collection/IterableOnce.scala:50]() and `Iterator` [library/src/scala/collection/Iterator.scala:78]() define traversal protocols, while `Iterable` [library/src/scala/collection/Iterable.scala:31]() and `Seq` [library/src/scala/collection/Seq.scala:27]() add collection operations.
3.  **Concrete Implementations**: Specialized data structures optimize for different access patterns (e.g., `Vector` for balanced operations [library/src/scala/collection/immutable/Vector.scala:119](), `List` for prepend-heavy workloads [library/src/scala/collection/immutable/List.scala:83]()).

Sources: [library/src/scala/Predef.scala:108-685](), [library/src/scala/Array.scala:38-600](), [library/src/scala/runtime/ScalaRunTime.scala:30-312](), [library/src/scala/collection/IterableOnce.scala:50-95](), [library/src/scala/collection/Iterator.scala:78-100](), [library/src/scala/collection/Iterable.scala:31-82](), [library/src/scala/collection/Seq.scala:27-50](), [library/src/scala/collection/immutable/List.scala:83-145](), [library/src/scala/collection/immutable/Vector.scala:119-277](), [library/src/scala/compiletime/package.scala:1]()

## Predef and Core Utilities

The `Predef` object [library/src/scala/Predef.scala:108]() is automatically imported into every Scala compilation unit. It extends `LowPriorityImplicits` [library/src/scala/Predef.scala:622]() to provide a two-tier implicit resolution mechanism.

**Type Aliases** [library/src/scala/Predef.scala:165-183]():
- `type String = java.lang.String` - alias for Java strings
- `type Class[T] = java.lang.Class[T]` - alias for Java class objects
- `type Function[-A, +B] = Function1[A, B]` - single-argument function alias
- `type Map[K, +V] = immutable.Map[K, V]` - immutable map by default
- `type Set[A] = immutable.Set[A]` - immutable set by default

**Console I/O Methods** [library/src/scala/Predef.scala:453-487]():
- `def print(x: Any): Unit` [library/src/scala/Console.scala:100]() - delegates to `Console.print`
- `def println(x: Any): Unit` [library/src/scala/Console.scala:101]() - delegates to `Console.println`
- `def printf(text: String, xs: Any*): Unit` [library/src/scala/Console.scala:102]() - formatted output

**Assertion Methods**:
- `assert(assertion: Boolean)` [library/src/scala/Predef.scala:324-325]() - runtime assertion checking
- `assume(assumption: Boolean)` [library/src/scala/Predef.scala:339-342]() - for static analysis tools
- `require(requirement: Boolean)` [library/src/scala/Predef.scala:365-368]() - precondition checking (blames caller)
- `ensuring(cond: Boolean)` [library/src/scala/Predef.scala:400-403]() - postcondition checking (implicit class)

**Utility Methods**:
- `def classOf[T]: Class[T]` [library/src/scala/Predef.scala:124]() - compiler intrinsic for type erasure
- `def valueOf[T](implicit vt: ValueOf[T]): T` [library/src/scala/Predef.scala:139]() - retrieves singleton values
- `def identity[A](x: A): A` [library/src/scala/Predef.scala:229]() - identity function
- `def implicitly[T](implicit e: T): T` [library/src/scala/Predef.scala:237]() - summons implicit values
- `transparent inline def summon[T](using x: T): x.type` [library/src/scala/Predef.scala:244]() - Scala 3 given summoning

**Implicit Conversions**:
- Array operations: `genericArrayOps`, `intArrayOps`, etc. [library/src/scala/Predef.scala:501-511]() - add collection methods to arrays
- String operations: `augmentString` [library/src/scala/Predef.scala:449]() - adds `StringOps` methods
- Numeric wrappers: `intWrapper`, `byteWrapper`, etc. [library/src/scala/Predef.scala:635-642]() - add methods like `.to`, `.until`
- Boxing/unboxing: `byte2Byte`, `Byte2byte`, etc. [library/src/scala/Predef.scala:516-547]() - automatic primitive conversion

**Extension Methods via Implicit Classes**:
- `ArrowAssoc[A]` [library/src/scala/Predef.scala:392-396]() - provides `->` operator for tuple creation
- `Ensuring[A]` [library/src/scala/Predef.scala:399-404]() - adds `.ensuring` postcondition checks
- Extension method `.nn` [library/src/scala/Predef.scala:569-571]() - strips nullability with runtime check

For detailed information on `Predef` and its components, see [Predef and Core Utilities](#8.3).

Sources: [library/src/scala/Predef.scala:108-685](), [library/src/scala/Predef.scala:622-678](), [library/src/scala/Console.scala:100-102]()

## Runtime Support

The `scala.runtime` package provides low-level support required by compiler-generated code. These classes bridge Scala's high-level abstractions to JVM primitives.

**ScalaRunTime Object** [library/src/scala/runtime/ScalaRunTime.scala:30]():

*Array Operations* - Generic methods that dispatch to type-specific operations:
- `array_apply(xs: AnyRef, idx: Int): Any` [library/src/scala/runtime/ScalaRunTime.scala:69-81]() - type-safe array element access
- `array_update(xs: AnyRef, idx: Int, value: Any): Unit` [library/src/scala/runtime/ScalaRunTime.scala:90-103]() - type-safe array element update
- `array_length(xs: AnyRef): Int` [library/src/scala/runtime/ScalaRunTime.scala:110]() - delegates to `java.lang.reflect.Array.getLength`
- `array_clone(xs: AnyRef): AnyRef` [library/src/scala/runtime/ScalaRunTime.scala:114-125]() - type-specific array cloning

*Array-to-Collection Conversions* - Wrapping arrays as immutable `ArraySeq`:
- `wrapIntArray(xs: Array[Int]): ArraySeq[Int]` [library/src/scala/runtime/ScalaRunTime.scala:302]()
- `wrapRefArray[T](xs: Array[T]): ArraySeq[T]` [library/src/scala/runtime/ScalaRunTime.scala:301]()
- Similar methods for `Double`, `Long`, `Float`, `Char`, `Byte`, `Short`, `Boolean`, `Unit` [library/src/scala/runtime/ScalaRunTime.scala:302-310]()
- `mapNull[A, B](a: A, inline f: B): B` [library/src/scala/runtime/ScalaRunTime.scala:286-287]() - null-safe wrapper for conversions

*Case Class Support* - Methods used by synthetic case class methods:
- `_toString(x: Product): String` [library/src/scala/runtime/ScalaRunTime.scala:181-182]() - synthetic `toString` implementation
- `_hashCode(x: Product): Int` [library/src/scala/runtime/ScalaRunTime.scala:188]() - synthetic `hashCode` using `MurmurHash3`
- `typedProductIterator[T](x: Product): Iterator[T]` [library/src/scala/runtime/ScalaRunTime.scala:191-202]() - iterates over product elements

*String Representation* - Intelligent printing of any value:
- `stringOf(arg: Any): String` [library/src/scala/runtime/ScalaRunTime.scala:216]() - handles arrays, collections, nulls, cycles
- `stringOf(arg: Any, maxElements: Int): String` [library/src/scala/runtime/ScalaRunTime.scala:217-297]() - limits output size

**BoxesRunTime Class** [library/src/scala/runtime/BoxesRunTime.java:13]():

Java class providing boxing/unboxing and equality for primitives. Key methods include equality comparisons that handle numeric conversions correctly (e.g., `1.0 == 1` returns `true`).

**Other Runtime Classes**:
- `Statics` [library/src/scala/runtime/Statics.java:1]() - low-level JVM utilities like `releaseFence()` for memory visibility
- `LazyVals` [library/src/scala/runtime/LazyVals.java:1]() - thread-safe initialization for lazy vals
- `Tuple2Zipped` [library/src/scala/runtime/Tuple2Zipped.scala:1](), `Tuple3Zipped` [library/src/scala/runtime/Tuple3Zipped.scala:1]() - runtime support for zipped tuples

**Diagram: Runtime Support Flow**

```mermaid
graph LR
    subgraph "Compiler Generated Code"
        CaseClassToString["case class toString"]
        ArrayAccess["arr(i)"]
        VarargCall["method(xs: _*)"]
        LazyValAccess["lazy val x"]
    end
    
    subgraph "ScalaRunTime"
        _toString["_toString(product)<br/>library/src/scala/runtime/ScalaRunTime.scala:181"]
        array_apply["array_apply(arr, i)<br/>library/src/scala/runtime/ScalaRunTime.scala:69"]
        wrapIntArray["wrapIntArray(arr)<br/>library/src/scala/runtime/ScalaRunTime.scala:302"]
    end
    
    subgraph "Low-Level Operations"
        ProductIterator["typedProductIterator<br/>library/src/scala/runtime/ScalaRunTime.scala:191"]
        JavaArrayReflect["java.lang.reflect.Array"]
        ArraySeqCtor["ArraySeq constructor"]
        LazyValBitmap["@volatile bitmap"]
    end
    
    CaseClassToString --> _toString
    _toString --> ProductIterator
    
    ArrayAccess --> array_apply
    array_apply --> JavaArrayReflect
    
    VarargCall --> wrapIntArray
    wrapIntArray --> ArraySeqCtor
    
    LazyValAccess --> LazyValBitmap
```

Sources: [library/src/scala/runtime/ScalaRunTime.scala:30-312](), [library/src/scala/runtime/BoxesRunTime.java:13-400](), [library/src/scala/runtime/Statics.java:1](), [library/src/scala/runtime/LazyVals.java:1](), [library/src/scala/runtime/Tuple2Zipped.scala:1](), [library/src/scala/runtime/Tuple3Zipped.scala:1]()

For detailed information on runtime support mechanisms, see [Runtime Support](#8.2).

## Collections Framework

The collections framework provides a rich set of data structures organized hierarchically.

**Key Collection Types**:

| Category | Immutable | Mutable | Characteristics |
|----------|-----------|---------|-----------------|
| Indexed | `Vector`, `ArraySeq`, `Range`, `NumericRange` | `ArrayBuffer`, `ArrayDeque`, `ArraySeq` | O(log n) or O(1) random access |
| Linear | `List`, `LazyList` | `ListBuffer` | O(1) head/tail operations |
| Maps | `HashMap`, `TreeMap` | `mutable.HashMap`, `mutable.LinkedHashMap`, `mutable.TreeMap`, `mutable.TrieMap` | Key-value associations |
| Sets | `HashSet`, `TreeSet` | `mutable.HashSet`, `mutable.LinkedHashSet`, `mutable.TreeSet` | Unique element collections |
| Other | `Queue`, `Stack`, `PriorityQueue` | `mutable.Queue`, `mutable.Stack`, `mutable.PriorityQueue` | Specialized data structures |

**Iterator** [library/src/scala/collection/Iterator.scala:78]() provides the foundation for single-pass traversal:
- Abstract methods: `hasNext: Boolean` [library/src/scala/collection/Iterator.scala:86](), `next(): A` [library/src/scala/collection/Iterator.scala:100]()
- Transformation methods: `map[B](f: A => B)` [library/src/scala/collection/Iterator.scala:597](), `filter(p: A => Boolean)` [library/src/scala/collection/Iterator.scala:484](), `flatMap[B](f: A => IterableOnce[B])` [library/src/scala/collection/Iterator.scala:603]()
- Slicing methods: `take(n: Int)` [library/src/scala/collection/Iterator.scala:645](), `drop(n: Int)` [library/src/scala/collection/Iterator.scala:661](), `slice(from: Int, until: Int)` [library/src/scala/collection/Iterator.scala:798]()
- Terminal operations: `foreach[U](f: A => U)` [library/src/scala/collection/Iterator.scala:324-330](), `foldLeft[B](z: B)(op: (B, A) => B)` [library/src/scala/collection/Iterator.scala:342-350](), `toList` [library/src/scala/collection/Iterator.scala:589]()

For detailed information on collections implementation and usage, see [Collections Framework](#8.1).

Sources: [library/src/scala/collection/IterableOnce.scala:50-95](), [library/src/scala/collection/Iterator.scala:78-850](), [library/src/scala/collection/Iterable.scala:31-82](), [library/src/scala/collection/Seq.scala:27-50](), [library/src/scala/collection/immutable/Vector.scala:119-277](), [library/src/scala/collection/immutable/List.scala:83-442](), [library/src/scala/collection/immutable/Range.scala:64](), [library/src/scala/collection/immutable/NumericRange.scala:27](), [library/src/scala/collection/mutable/ArrayBuffer.scala:43](), [library/src/scala/collection/mutable/ArrayDeque.scala:27](), [library/src/scala/collection/mutable/ListBuffer.scala:42](), [library/src/scala/collection/immutable/Queue.scala:27](), [library/src/scala/collection/mutable/Queue.scala:27](), [library/src/scala/collection/mutable/Stack.scala:27](), [library/src/scala/collection/mutable/PriorityQueue.scala:27]()

## Concurrency and I/O

The Standard Library provides modules for concurrent programming and interacting with external processes.

**`scala.concurrent`**:
- `Future[T]` [library/src/scala/concurrent/Future.scala:1]() and `Promise[T]` [library/src/scala/concurrent/Promise.scala:1]() for asynchronous computations.
- `ExecutionContext` for managing thread pools.
- `Duration` for representing time spans.

**`scala.sys.process`**:
- `Process` [library/src/scala/sys/process/Process.scala:1]() for executing external commands and managing subprocesses.

**Interoperability with JDK**:
- `StreamConverters` [library/src/scala/jdk/StreamConverters.scala:1]() for converting Scala collections to Java 8 Streams.
- `CollectionConverters` [library/src/scala/jdk/CollectionConverters.scala:1]() for converting between Scala and Java collections.
- `FutureConverters` [library/src/scala/jdk/FutureConverters.scala:1]() for converting between Scala `Future` and Java `CompletionStage`.

For detailed information, see [Concurrency and I/O](#8.4).

Sources: [library/src/scala/concurrent/Future.scala:1](), [library/src/scala/concurrent/Promise.scala:1](), [library/src/scala/sys/process/Process.scala:1](), [library/src/scala/jdk/StreamConverters.scala:1](), [library/src/scala/jdk/CollectionConverters.scala:1](), [library/src/scala/jdk/FutureConverters.scala:1]()

## Compile-Time Operations

The `scala.compiletime` package provides utilities for compile-time metaprogramming, enabling advanced type-level programming and code generation.

- `erasedValue[T]`: Returns a dummy value of type `T` that is erased at compile time. Useful for providing type hints without runtime overhead.
- `summonFrom[T]`: A mechanism for compile-time implicit search, allowing for more flexible and powerful type class resolution.
- `error(msg: String)`: Emits a compile-time error with the given message.
- `constValue[T]`: Retrieves the constant value of a literal type `T`.
- `compiletime.ops`: Provides type-level operations for `int`, `string`, `boolean`, etc., enabling computations on types themselves.
- `boundary`/`break`: Control flow mechanisms for early exit from blocks, often used in metaprogramming contexts.

For detailed information, see [Compile-Time Operations](#8.5).

Sources: [library/src/scala/compiletime/package.scala:1]()

## Key Design Principles

The Standard Library follows several core design principles:

**1. Immutability by Default**: Immutable collections are the default in `scala.collection.immutable`, encouraging functional programming patterns and thread-safety.

**2. Structural Sharing**: Immutable collections use structural sharing to minimize copying overhead. Updates create new structures that share most nodes with the original.

**3. Uniform API**: Collections provide consistent interfaces through shared base traits (`Iterable`, `Seq`, `Map`, `Set`), making it easy to switch between implementations.

**4. Performance Specialization**: Multiple implementations optimize for different access patterns:
- `Vector`: Balanced random access and updates [library/src/scala/collection/immutable/Vector.scala:119]()
- `List`: Fast prepend and sequential access [library/src/scala/collection/immutable/List.scala:83]()
- `HashMap`: Fast key-based lookup
- `ArrayBuffer`: Fast append and random access (mutable) [library/src/scala/collection/mutable/ArrayBuffer.scala:43]()

**5. Type Safety**: Strong static typing catches errors at compile time while maintaining flexibility through parametric polymorphism.

**6. Lazy Evaluation**: Collections like `LazyList` [library/src/scala/collection/immutable/LazyList.scala:27]() and views provide lazy evaluation for efficient memory usage and infinite sequences.

**7. Builder Pattern**: Efficient collection construction through mutable builders that produce immutable results.

Sources: [library/src/scala/collection/Iterable.scala:31-82](), [library/src/scala/collection/immutable/Vector.scala:119-277](), [library/src/scala/collection/immutable/List.scala:83-442](), [library/src/scala/collection/immutable/LazyList.scala:27-120](), [library/src/scala/collection/mutable/ArrayBuffer.scala:43]()

## Integration with Compiler

The Standard Library is tightly integrated with the Scala 3 compiler:

**Automatic Imports**: The compiler automatically imports `scala.Predef._` and `scala._` [library/src/scala/Predef.scala:108](), making core functionality available without explicit imports.

**Compiler Intrinsics** - Methods replaced by compiler-generated code:
- `classOf[T]: Class[T]` [library/src/scala/Predef.scala:124]() - replaced with class literal at compile time
- `valueOf[T]: T` [library/src/scala/Predef.scala:154-156]() - retrieves singleton type values using `summonFrom`
- Array construction: `Array[T](xs: T*)` [library/src/scala/Array.scala:190-208]() - optimized in `Cleanup` phase to direct array allocation

**Pattern Matching Support** - Standard library types with special pattern matching syntax:
- `List` with `::` and `Nil` [library/src/scala/collection/immutable/List.scala:101]() - `case x :: xs =>` desugars to extractor calls
- Tuples with `->` [library/src/scala/Predef.scala:197]() - `val -> assigns Tuple2` extractor
- Case classes via `Product` [library/src/scala/runtime/ScalaRunTime.scala:181]() - compiler synthesizes unapply

**For Comprehensions** - Collections implement the for-comprehension protocol:
- `map[B](f: A => B)` - translates `for (x <- xs) yield f(x)`
- `flatMap[B](f: A => IterableOnce[B])` - translates nested generators
- `withFilter(p: A => Boolean)` [library/src/scala/collection/Iterator.scala:522]() - translates guards `if p(x)`
- `foreach[U](f: A => U)` [library/src/scala/collection/Iterator.scala:324-330]() - translates side-effecting for loops

**Implicit Resolution** - Two-tier implicit search:
- High priority: `Predef` object members [library/src/scala/Predef.scala:108-612]()
- Low priority: `LowPriorityImplicits` trait [library/src/scala/Predef.scala:622-678]()
- Examples: `augmentString` [library/src/scala/Predef.scala:449]() adds `StringOps`, `genericArrayOps` [library/src/scala/Predef.scala:501]() adds `ArrayOps`

**Varargs** - Integration with Java varargs:
- `Array.apply[T](xs: T*)` [library/src/scala/Array.scala:190]() - compiler optimizes vararg array allocation
- Vararg expansion: `method(array: _*)` wraps array using `ScalaRunTime.wrapArray` methods [library/src/scala/runtime/ScalaRunTime.scala:300-310]()

Sources: [library/src/scala/Predef.scala:108-685](), [library/src/scala/Array.scala:38-325](), [library/src/scala/collection/Iterator.scala:522](), [library/src/scala/runtime/ScalaRunTime.scala:181-310]()

## Summary

The Scala 3 Standard Library provides:

1.  **Core Runtime**: `Predef` for ubiquitous utilities, `ScalaRunTime` for low-level operations, and automatic boxing/unboxing.
2.  **Immutable Collections**: CHAMP-based `HashMap`/`HashSet`, Red-Black tree-based `TreeMap`/`TreeSet`, and specialized `Vector`/`List`/`LazyList`.
3.  **Mutable Collections**: Hash table-based `HashMap`/`HashSet`, dynamic `ArrayBuffer`, and specialized `ListBuffer`/`PriorityQueue`/`TrieMap`.
4.  **Concurrency and I/O**: `Future`/`Promise` for asynchronous programming and `Process` for external command execution.
5.  **Compile-Time Operations**: `scala.compiletime` for metaprogramming and type-level computations.

The design emphasizes:
-   **Performance**: Multiple implementations optimized for different access patterns.
-   **Immutability**: Default preference with efficient structural sharing.
-   **Consistency**: Uniform APIs across collection types.
-   **Type Safety**: Strong typing with minimal runtime overhead.
-   **Interoperability**: Seamless integration with Java collections and primitives.

Sources: All files cited throughout this document

---

