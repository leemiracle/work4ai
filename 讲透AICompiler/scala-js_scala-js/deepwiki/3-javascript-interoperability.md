<!-- source: DeepWiki mcp.deepwiki.com · repo scala-js/scala-js · page 3 JavaScript Interoperability · fetched 2026-11-17 -->

# JavaScript Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/main/scala/org/scalajs/nscplugin/CompatComponent.scala](compiler/src/main/scala/org/scalajs/nscplugin/CompatComponent.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSGlobalAddons.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSGlobalAddons.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala](compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala](compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/StaticForwardersWarningsTopLevelOnlyTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/StaticForwardersWarningsTopLevelOnlyTest.scala)
- [library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala](library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/JSNativeInPackage.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/JSNativeInPackage.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/compiler/RegressionTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/compiler/RegressionTest.scala)

</details>



JavaScript Interoperability is a core feature of Scala.js that enables seamless integration between Scala code and JavaScript. This document explains how Scala.js code can interact with existing JavaScript libraries and APIs, and conversely, how Scala.js code can be exposed to JavaScript.

For information about the Scala.js compilation pipeline, see [Compilation Pipeline](#2). For details on the build system and configuration, see [Build System](#5).

## The Interoperability Architecture

The JavaScript interoperability system in Scala.js consists of several components that work together during compilation and at runtime to enable interaction between Scala.js and JavaScript code.

```mermaid
flowchart TD
    subgraph "Scala.js Application"
        scalaCode["Scala Code"]
        jsTypes["js.* Types"]
        annotations["JS Annotations"]
    end
    
    subgraph "Compiler Components"
        prepJSInterop["PrepJSInterop"]
        genJSExports["GenJSExports"]
    end
    
    subgraph "JavaScript Environment"
        jsLibraries["JS Libraries"]
        jsGlobal["JS Global Scope"]
        jsObjects["JS Objects"]
    end
    
    scalaCode --> jsTypes
    scalaCode --> annotations
    
    jsTypes --> prepJSInterop
    annotations --> prepJSInterop
    
    prepJSInterop --> genJSExports
    genJSExports --> compiledJS["Compiled JavaScript"]
    
    compiledJS --> jsObjects
    jsLibraries --> jsTypes
    jsGlobal --> jsTypes
    
    classDef primary fill:#f0f0f0,stroke:#333,stroke-width:1px;
    class jsTypes,annotations,prepJSInterop,genJSExports primary;
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:13-35](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:13-27]()

## Type Hierarchy and Core Concepts

The interoperability system is based on a special type hierarchy starting with `js.Any`, which represents values that exist in the JavaScript world.

```mermaid
classDiagram
    Any <|-- AnyRef
    Any <|-- AnyVal
    Any <|-- js.Any
    
    js.Any <|-- js.Object
    js.Any <|-- js.Dictionary
    js.Any <|-- js.Array
    js.Any <|-- js.Promise
    
    js.Object <|-- js.Function
    js.Function <|-- js.Function0
    js.Function <|-- js.Function1
    js.Function <|-- js.Function2
    
    js.Object <|-- UserDefinedJSClass
    
    class js.Any {
        Base type for JS values
    }
    
    class js.Object {
        Base type for JS objects
    }
    
    class js.Function {
        Base type for JS functions
    }
    
    class UserDefinedJSClass {
        extends js.Object
        @js.native or not
    }
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:15-32]()

### Key Concepts

1. **js.Any**: Base trait for all JavaScript types
2. **js.Object**: Base class for JavaScript objects
3. **js.Function**: Base trait for JavaScript functions
4. **js.Dynamic**: Type for dynamic access to JavaScript
5. **Native vs. Non-Native**: 
   - Native (`@js.native`) represents existing JavaScript entities
   - Non-native are Scala.js-defined JavaScript entities

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:13-46]()

## Using JavaScript from Scala.js

Scala.js provides multiple ways to access JavaScript APIs from Scala code.

### JavaScript Facade Types

Facade types provide type-safe access to JavaScript APIs.

```scala
// Using a JavaScript class/library
@js.native
@JSGlobal("React")
object React extends js.Object {
  def createElement(tag: js.Any, props: js.Object, children: js.Any*): ReactNode = js.native
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:98-118]()

### JavaScript Import Annotations

```mermaid
flowchart LR
    subgraph "JS Import Annotations"
        direction TB
        JSImport["@JSImport"] 
        JSGlobal["@JSGlobal"]
        JSGlobalScope["@JSGlobalScope"]
    end
    
    subgraph "JavaScript Entities"
        direction TB
        ModuleImports["ES Module Imports"]
        GlobalObjects["Global Objects/Functions"]
        WindowScope["Window/Global Scope"]
    end
    
    JSImport --> ModuleImports
    JSGlobal --> GlobalObjects
    JSGlobalScope --> WindowScope
    
    style JSImport stroke-width:2px
    style JSGlobal stroke-width:2px
    style JSGlobalScope stroke-width:2px
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:181-327](), [compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala:29-66]()

#### @JSGlobal

Used to access global JavaScript objects, classes, or functions.

```scala
@js.native
@JSGlobal("Math")
object JsMath extends js.Object {
  def abs(x: Double): Double = js.native
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:366-394]()

#### @JSImport

Used to import entities from JavaScript modules.

```scala
@js.native
@JSImport("react", JSImport.Namespace)
object React extends js.Object {
  def createElement(tag: js.Any, props: js.Object): ReactNode = js.native
}
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:261-290]()

#### @JSGlobalScope

Used to access the JavaScript global scope.

```scala
@js.native
@JSGlobalScope
object Window extends js.Object {
  val document: Document = js.native
  def setTimeout(callback: js.Function0[Unit], delay: Int): Int = js.native
}
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala:38-66]()

### Using js.Dynamic

The `js.Dynamic` class provides a way to access JavaScript objects dynamically without type checking.

```scala
// Accessing JavaScript objects dynamically
val document = js.Dynamic.global.document
val element = document.getElementById("example")
element.innerHTML = "Hello, JavaScript!"
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:280-295]()

## Exporting Scala.js to JavaScript

Scala.js provides several annotations to expose Scala classes, objects, and methods to JavaScript.

```mermaid
flowchart TD
    subgraph "Export Annotations"
        direction TB
        JSExport["@JSExport"]
        JSExportAll["@JSExportAll"]
        JSExportTopLevel["@JSExportTopLevel"]
        JSExportStatic["@JSExportStatic"]
    end
    
    subgraph "Scala Entities"
        direction TB
        Method["Methods"]
        Property["Properties"]
        Class["Classes"]
        Object["Objects"]
    end
    
    subgraph "JavaScript Access"
        direction TB
        InstanceMember["Instance Members"]
        GlobalEntity["Global Entities"]
        StaticMember["Static Members"]
    end
    
    Method --> JSExport
    Property --> JSExport
    Class --> JSExport
    Object --> JSExport
    
    Method --> JSExportAll
    Property --> JSExportAll
    
    Method --> JSExportTopLevel
    Class --> JSExportTopLevel
    Object --> JSExportTopLevel
    
    Method --> JSExportStatic
    Property --> JSExportStatic
    
    JSExport --> InstanceMember
    JSExportAll --> InstanceMember
    JSExportTopLevel --> GlobalEntity
    JSExportStatic --> StaticMember
    
    style JSExport stroke-width:2px
    style JSExportAll stroke-width:2px
    style JSExportTopLevel stroke-width:2px
    style JSExportStatic stroke-width:2px
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:30-153](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:26-63]()

### @JSExport

Exports a method, field, or class to JavaScript.

```scala
class Example {
  @JSExport
  def sayHello(name: String): String = s"Hello, $name!"
  
  @JSExport("customName")
  def greet(): String = "Greetings!"
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:30-57]()

### @JSExportAll

Exports all public members of a class to JavaScript.

```scala
@JSExportAll
class Example {
  def method1(): String = "Method 1"
  def method2(x: Int): Int = x * 2
  val property: String = "A property"
}
```

Sources: [library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala:1-25](), [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:90-108]()

### @JSExportTopLevel

Exports a Scala entity to the top level of the JavaScript global scope.

```scala
@JSExportTopLevel("Example")
class Example(val value: String)

object Utilities {
  @JSExportTopLevel("formatDate")
  def formatDate(date: js.Date): String = {
    // Implementation
  }
}
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala:174-189]()

### @JSExportStatic

Exports a method or property of an object as a static member of its companion class.

```scala
class Example(val name: String)

object Example {
  @JSExportStatic
  val DEFAULT_NAME: String = "default"
  
  @JSExportStatic
  def create(): Example = new Example(DEFAULT_NAME)
}
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:296-315]()

## Special Interoperability Features

### Name Conversions and Special Methods

Scala.js has special handling for certain method names to provide idiomatic access to JavaScript features.

| Scala Method | JavaScript Equivalent |
|--------------|----------------------|
| `apply()`    | Function invocation  |
| `update(key, value)` | Property assignment |
| `selectDynamic(name)` | Property access |
| `applyDynamic(name)(args...)` | Method call |

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:85-171]()

### JavaScript Operators

JavaScript operators can be mapped to Scala methods with appropriate annotations.

```scala
class Calculator extends js.Object {
  @JSOperator
  def +(that: Calculator): Calculator = ???
  
  @JSOperator
  def unary_-(): Calculator = ???
}
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:174-203]()

### Property Access

JavaScript properties can be accessed using getter and setter methods.

```scala
class Person extends js.Object {
  // Define a property with getter and setter
  def name: String = js.native
  def name_=(v: String): Unit = js.native
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:65-85]()

## Native vs. Non-Native JS Types

Scala.js distinguishes between native and non-native JavaScript types.

```mermaid
flowchart LR
    subgraph "JavaScript Types"
        direction TB
        Native["@js.native Types"]
        NonNative["Non-native Types"]
    end
    
    subgraph "Purpose"
        direction TB
        ExistingJS["Access Existing JS APIs"]
        CreateNewJS["Create New JS Entities"]
    end
    
    subgraph "Implementation"
        direction TB
        JSNative["js.native implementation"]
        ScalaImpl["Scala implementation"]
    end
    
    Native --> ExistingJS
    Native --> JSNative
    
    NonNative --> CreateNewJS
    NonNative --> ScalaImpl
    
    style Native stroke-width:2px
    style NonNative stroke-width:2px
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:32-66]()

### Native JS Types

Native JS types represent existing JavaScript entities and are marked with `@js.native`.

```scala
@js.native
@JSGlobal("Date")
class JsDate extends js.Object {
  def this(milliseconds: Double) = this()
  def getTime(): Double = js.native
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/JSNativeInPackage.scala:22-40]()

### Non-Native JS Types

Non-native JS types define new JavaScript entities implemented in Scala.js.

```scala
class Person(val name: String) extends js.Object {
  def greet(): String = s"Hello, $name!"
}
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:32-46]()

## Advanced Interoperability Features

### Variadic Functions

Scala.js supports JavaScript variadic functions through Scala's varargs.

```scala
// Defining a variadic function
class Utility extends js.Object {
  def concat(strings: String*): String = strings.mkString(" ")
}

// Calling a JavaScript variadic function
val console = js.Dynamic.global.console
console.log("Message", 1, true)
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:324-349]()

### Default Parameters

Scala.js supports JavaScript functions with default parameters.

```scala
// Defining a function with default parameters
class Calculator extends js.Object {
  def add(a: Int, b: Int = 0): Int = a + b
}

// Using default parameters when calling JavaScript functions
val jsFunction = js.Dynamic.global.someFunction
jsFunction(1, 2) // Providing all parameters
jsFunction(1)    // Using default for second parameter
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:530-550]()

### Dynamic Types

The `js.Dynamic` type provides a way to interact with JavaScript objects dynamically.

```scala
// Creating a dynamic object
val obj = js.Dynamic.literal(name = "John", age = 30)

// Accessing properties dynamically
val name = obj.name
obj.age = 31

// Dynamic method calls
val result = js.Dynamic.global.Math.abs(-5)
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:536-586]()

## Compiler Support for JS Interoperability

The Scala.js compiler handles JavaScript interoperability through several components:

1. **PrepJSInterop**: Prepares classes for JavaScript interoperability
2. **GenJSExports**: Generates export code for JavaScript access
3. **JSGlobalAddons**: Handles global JavaScript functionality

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:35-75](), [compiler/src/main/scala/org/scalajs/nscplugin/JSGlobalAddons.scala:26-45]()

## Best Practices

- Use facade types rather than `js.Dynamic` when possible for type safety
- Be careful with naming conflicts between Scala and JavaScript identifiers
- Use the appropriate export annotation based on your needs
- Avoid exporting private members or abstract classes
- Use `@JSName` to control the exact JavaScript name of exported members

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala:32-108](), [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:47-108]()

## Limitations and Restrictions

- JS types cannot directly extend AnyRef; they must extend another JS class
- Non-native JS classes cannot directly implement native JS traits
- Non-native JS classes cannot declare methods named `apply` without `@JSName`
- JavaScript special operators need `@JSName` or `@JSOperator` annotations
- Some JavaScript patterns may require dynamic access

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:32-66](), [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:85-171]()

By understanding and using these JavaScript interoperability features, you can seamlessly integrate Scala.js code with JavaScript libraries and expose your Scala.js functionality to JavaScript code.

---

