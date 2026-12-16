<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 3 Meta-Programming · fetched 2026-11-17 -->

# Meta-Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/lang/Closure.java](src/main/java/groovy/lang/Closure.java)
- [src/main/java/groovy/lang/ExpandoMetaClass.java](src/main/java/groovy/lang/ExpandoMetaClass.java)
- [src/main/java/groovy/lang/MetaClassImpl.java](src/main/java/groovy/lang/MetaClassImpl.java)
- [src/main/java/groovy/lang/MetaMethod.java](src/main/java/groovy/lang/MetaMethod.java)
- [src/main/java/groovy/transform/stc/POJO.java](src/main/java/groovy/transform/stc/POJO.java)
- [src/main/java/org/codehaus/groovy/ast/ImportNode.java](src/main/java/org/codehaus/groovy/ast/ImportNode.java)
- [src/main/java/org/codehaus/groovy/ast/ModuleNode.java](src/main/java/org/codehaus/groovy/ast/ModuleNode.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java)
- [src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java](src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java)
- [src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java](src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java)
- [src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java](src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java)
- [src/spec/doc/core-domain-specific-languages.adoc](src/spec/doc/core-domain-specific-languages.adoc)
- [src/spec/doc/core-getting-started.adoc](src/spec/doc/core-getting-started.adoc)
- [src/spec/doc/core-metaprogramming.adoc](src/spec/doc/core-metaprogramming.adoc)
- [src/spec/doc/core-program-structure.adoc](src/spec/doc/core-program-structure.adoc)
- [src/spec/doc/design-patterns-in-groovy.adoc](src/spec/doc/design-patterns-in-groovy.adoc)
- [src/spec/doc/grape.adoc](src/spec/doc/grape.adoc)
- [src/spec/test/ClassDesignASTTransformsTest.groovy](src/spec/test/ClassDesignASTTransformsTest.groovy)
- [src/spec/test/CodeGenerationASTTransformsTest.groovy](src/spec/test/CodeGenerationASTTransformsTest.groovy)
- [src/spec/test/CustomizersTest.groovy](src/spec/test/CustomizersTest.groovy)
- [src/spec/test/DelegatesToSpecTest.groovy](src/spec/test/DelegatesToSpecTest.groovy)
- [src/spec/test/DesignPatternsTest.groovy](src/spec/test/DesignPatternsTest.groovy)
- [src/spec/test/PackageTest.groovy](src/spec/test/PackageTest.groovy)
- [src/spec/test/ScriptsAndClassesSpecTest.groovy](src/spec/test/ScriptsAndClassesSpecTest.groovy)
- [src/spec/test/gdk/ConfigSlurperTest.groovy](src/spec/test/gdk/ConfigSlurperTest.groovy)
- [src/spec/test/gdk/ExpandoTest.groovy](src/spec/test/gdk/ExpandoTest.groovy)
- [src/spec/test/gdk/ObservableTest.groovy](src/spec/test/gdk/ObservableTest.groovy)
- [src/spec/test/metaprogramming/ASTXFormSpecTest.groovy](src/spec/test/metaprogramming/ASTXFormSpecTest.groovy)
- [src/spec/test/metaprogramming/MyTransformToDebug.groovy](src/spec/test/metaprogramming/MyTransformToDebug.groovy)
- [src/test/groovy/bugs/Groovy11929.groovy](src/test/groovy/bugs/Groovy11929.groovy)
- [src/test/groovy/bugs/Groovy4193.groovy](src/test/groovy/bugs/Groovy4193.groovy)
- [src/test/groovy/bugs/Groovy6567.groovy](src/test/groovy/bugs/Groovy6567.groovy)
- [src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java](src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java)
- [src/test/groovy/gls/invocation/ClosureDelegationTest.groovy](src/test/groovy/gls/invocation/ClosureDelegationTest.groovy)
- [src/test/groovy/gls/invocation/MethodSelectionTest.groovy](src/test/groovy/gls/invocation/MethodSelectionTest.groovy)
- [src/test/groovy/groovy/ImportTest.groovy](src/test/groovy/groovy/ImportTest.groovy)
- [src/test/groovy/groovy/lang/MixinTest.groovy](src/test/groovy/groovy/lang/MixinTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy)

</details>



## Purpose and Scope

This document introduces Apache Groovy's meta-programming capabilities, which enable both runtime and compile-time modifications of classes and objects. Meta-programming is one of Groovy's hallmark features, allowing dynamic method interception, addition, and behavioral changes of classes or instances at runtime, as well as code generation during compilation.

We provide a high-level overview of core meta-programming concepts in Groovy here. Detailed coverage of the meta-class implementation, extension methods, and AST transformations is available on the child pages:

- [MetaClass Implementation](#3.1) — See for details on the MetaClass system for dynamic method dispatch and property/properties interception.
- [Extension Methods (DefaultGroovyMethods)](#3.2) — Explore how Groovy enriches standard Java classes dynamically via the Groovy Development Kit (GDK).
- [AST Transformations](#6.1) — (Linked from parent page table of contents) For compile-time meta-programming via source code transformations.

## Core Concepts of Groovy Meta-Programming

Groovy supports two main flavors of meta-programming:

- **Runtime Meta-Programming**: Alters class behavior dynamically as the program runs, enabling method and property interception, dynamic method addition, and fallbacks for missing methods/properties.
- **Compile-Time Meta-Programming**: Uses AST transformations to modify or generate code during compilation, offering static code generation and domain-specific language (DSL) support.

The primary mechanism for runtime meta-programming is the **MetaClass** system, which overlays each Groovy object and intercepts all method calls and property access. Together with hooks like `methodMissing()` and `propertyMissing()`, this machinery supports powerful dynamic language features.

### Runtime Meta-Programming Flavors

- **MetaClass-based method dispatch**: Groovy intercepts all method calls via the `MetaClass` and enables overriding the dispatch logic.
- **Dynamic method/property addition**: New methods or properties can be injected into classes or instances at runtime.
- **Missing method/property hooks**: Methods named `methodMissing()` and `propertyMissing()` provide fallback invocation when calls/properties don't exist formally.
- **Extension methods via GDK**: Groovy dynamically extends existing Java classes with rich APIs through default extension method classes.
- **Category classes**: Scoped runtime extensions using the `use` keyword allow temporary injection of methods into classes.

Sources: [src/spec/doc/core-metaprogramming.adoc:36-86](), [src/main/java/groovy/lang/MetaClassImpl.java:119-160]()

## Meta-Programming Architecture

### High-level Architecture Diagram

```mermaid
classDiagram
    class GroovyObject {
        <<interface>>
        +invokeMethod(String, Object[]): Object
        +getProperty(String): Object
        +setProperty(String, Object)
        +getMetaClass(): MetaClass
        +setMetaClass(MetaClass)
    }
    class MetaClass {
        <<interface>>
        +invokeMethod(Object, String, Object[]): Object
        +getProperty(Object, String): Object
        +setProperty(Object, String, Object)
        +getMetaMethods(): List~MetaMethod~
        +pickMethod(String, Class~[]~): MetaMethod
    }
    class MetaClassImpl {
        -MetaMethodIndex methodIndex
        +invokeMethod(Object, String, Object[]): Object
        +getProperty(Object, String): Object
        +setProperty(Object, String, Object)
        +registerInstanceMethod(String, Closure)
        +handleMissingMethod(...)
    }
    class ExpandoMetaClass {
        +registerInstanceMethod(String, Closure)
        +registerStaticMethod(String, Closure)
        +registerProperty(String, Closure getter, Closure setter)
        +enableGlobally()
        +disableGlobally()
    }
    class MetaMethod {
        +invoke(Object, Object[]): Object
        +isStatic(): boolean
        +getModifiers(): int
        +getReturnType(): Class
        +getParameterTypes(): Class~[]~
    }
    
    GroovyObject <|-- GroovyObjectSupport
    GroovyObject <.. MetaClass
    MetaClassImpl --|> MetaClass
    ExpandoMetaClass --|> MetaClassImpl
    MetaClassImpl "1" *-- "*" MetaMethod : contains
```

This architecture shows:

- `GroovyObject`: The interface implemented by Groovy objects, mediating method and property access.
- `MetaClass`: The abstraction over method dispatch and property access handlers.
- `MetaClassImpl`: The default runtime meta-class implementing dynamic dispatch with method indices and hooks for missing methods.
- `ExpandoMetaClass`: A flexible MetaClass subclass enabling easy dynamic addition of methods and properties.
- `MetaMethod`: Representations of meta-level methods used during dispatch.

Sources: [src/spec/doc/core-metaprogramming.adoc:40-85](), [src/main/java/groovy/lang/MetaClassImpl.java:123-160](), [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:31-156]()

### Method Dispatch Flowchart

```mermaid
flowchart TD
    A["Groovy Method Call\n(obj.method(args))"] --> B["Get obj.metaClass"]
    B --> C{"Method Exists?"}
    C -->|Yes| D["Invoke metaClass.invokeMethod(obj, methodName, args)"]
    C -->|No| E{"methodMissing() defined?"}
    E -->|Yes| F["Invoke metaClass.invokeMissingMethod(obj, methodName, args)"]
    E -->|No| G["Throw MissingMethodException"]

    H["Property Access\n(obj.prop)"] --> I["Get obj.metaClass"]
    I --> J{"Property Exists?"}
    J -->|Yes| K["Invoke metaClass.getProperty(obj, prop)"]
    J -->|No| L{"propertyMissing() defined?"}
    L -->|Yes| M["Invoke metaClass.invokeMissingProperty(obj, prop)"]
    L -->|No| N["Throw MissingPropertyException"]
```

This illustrates Groovy's interception mechanism at runtime using the `MetaClass`. Method and property calls are first checked for existence; if not found, fallback hooks `methodMissing` or `propertyMissing` are invoked.

Sources: [src/spec/doc/core-metaprogramming.adoc:49-86]()

## Key Meta-Programming Features

### MetaClass

The `MetaClass` interface is the core API representing the meta-object for Groovy classes and instances. Every Groovy object delegates method calls and property access to its `MetaClass`.

You can get or set the meta-class of an object via:

```groovy
def obj = new MyClass()
obj.metaClass.newMethod = { -> "Hello from newMethod" }
```

The `MetaClass` typically provides:

- `invokeMethod(Object, String, Object[])` — core method invocation.
- `getProperty(Object, String)` and `setProperty(Object, String, Object)` — property interception.
- Methods for meta-method discovery like `respondsTo()`.

For the default `MetaClass` implementation details, including the method indexing and caching strategies for dispatch, see [MetaClass Implementation](#3.1).

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:119-160](), [src/spec/doc/core-metaprogramming.adoc:88-158]()

### ExpandoMetaClass

Groovy provides `ExpandoMetaClass`, a more flexible variant that eases runtime modification by allowing registration of new methods and properties dynamically:

```mermaid
flowchart LR
    subgraph "ExpandoMetaClass Usage"
        A["Enable Globally via ExpandoMetaClass.enableGlobally()"]
        B["Modify Classes by registering new methods or properties"]
        C["Disable Globally via ExpandoMetaClass.disableGlobally()"]
        A --> B --> C
    end
    
    subgraph "Modification Methods"
        D["registerInstanceMethod(String, Closure)"]
        E["registerStaticMethod(String, Closure)"]
        F["registerProperty(String, Closure getter, Closure setter)"]
    end
    
    B --> D
    B --> E
    B --> F
```

`ExpandoMetaClass` supports global activation/deactivation and fine-grained method/property injection.

Sources: [src/test/groovy/bugs/Groovy5272Bug.groovy:82-123](), [src/main/java/groovy/lang/ExpandoMetaClass.java]()

### Method & Property Missing Hooks

Groovy supports fallback hooks that are invoked when a method or property is missing:

- `methodMissing(String name, Object args)` — called when no method matches.
- `propertyMissing(String name)` — called when a property gets accessed but does not exist for reading.
- `propertyMissing(String name, Object value)` — called when a property is assigned but does not exist.

These hooks facilitate dynamic delegation and dynamic proxies, enhancing Groovy's metaprogramming abilities.

### Category Classes and `use` Blocks

Groovy also supports scoped extension methods called *category classes*. Using the `use` keyword with category classes, methods can be temporarily added to classes within a limited scope:

```groovy
class StringCategory {
    static String shout(String self) {
        self.toUpperCase() + "!"
    }
}

use(StringCategory) {
    assert "hello".shout() == "HELLO!"
}
```

Category methods only apply within the `use` block, avoiding global pollution.

Sources: [src/spec/doc/core-metaprogramming.adoc:40-86]()

## Extension Methods and the Groovy Development Kit (GDK)

Groovy extends many standard Java classes at runtime with a rich set of additional methods, collectively called *extension methods*, through the Groovy Development Kit (GDK).

Key pattern:

- Extension methods are implemented as static methods in classes such as:
  - `DefaultGroovyMethods`
  - `ArrayGroovyMethods`
  - `StringGroovyMethods`
  - and others

- Groovy dynamically adds these as instance methods to the extended classes via the meta-class system, enabling idiomatic Groovy syntax on Java core types.

### Extension Method Classes and Target Types Diagram

```mermaid
flowchart TB
    subgraph "Extension Method Classes (GDK)"
        DGM["DefaultGroovyMethods"]
        AGM["ArrayGroovyMethods"]
        SGM["StringGroovyMethods"]
        NGM["NumberGroovyMethods"]
        Other["Other Extension Classes"]
    end
    
    subgraph "Target Classes Extended"
        Object["java.lang.Object"]
        String["java.lang.String"]
        Number["java.lang.Number"]
        Collection["java.util.Collection"]
        Map["java.util.Map"]
        Array["Array types"]
        File["java.io.File"]
    end
    
    DGM --> Object
    DGM --> Collection
    DGM --> Map
    AGM --> Array
    SGM --> String
    NGM --> Number
```

These runtime extensions provide numerous utilities, enhancing Java types with Groovy idioms like GString support, collection methods, file handling, and functional programming constructs.

For comprehensive details, see [Extension Methods (DefaultGroovyMethods)](#3.2).

Sources: [src/test/groovy/bugs/Groovy3818Bug.groovy:24-49](), [src/test/groovy/bugs/Groovy8026Bug.groovy:24-36]()

## Meta-Programming Use Cases

Groovy's meta-programming enables various powerful programming techniques:

1. **Runtime Method Addition:**

   Add new methods to existing classes or objects at runtime.

   ```groovy
   String.metaClass.shout = { -> delegate.toUpperCase() + "!" }
   assert "hello".shout() == "HELLO!"
   ```

2. **Method Interception:**

   Intercept method calls to add logging, validation, or alter behavior.

   ```groovy
   String.metaClass.invokeMethod = { String name, args ->
       println "Calling method: $name"
       def result = String.metaClass.getMetaMethod(name, args).invoke(delegate, args)
       println "Result: $result"
       return result
   }
   ```

3. **Testing and Mocking:**

   Create test mocks and stubs by overriding methods dynamically.

   ```groovy
   def stub = new StubFor(SomeClass)
   stub.demand.someMethod(1..3) { arg -> "Stubbed result for $arg" }
   stub.use {
       def instance = new SomeClass()
       assert instance.someMethod("test") == "Stubbed result for test"
   }
   ```

4. **Domain-Specific Languages (DSLs):**

   Build expressive DSLs by intercepting method calls and properties for dynamic behavior.

   ```groovy
   class DSLBuilder {
       def methodMissing(String name, args) {
           println "Processing $name with args: $args"
       }
   }

   def dsl = new DSLBuilder()
   dsl.create(name: "Task", priority: "high")
   ```

Sources: [src/spec/doc/core-metaprogramming.adoc:36-86](), [src/test/groovy/bugs/Groovy2271Bug.groovy:27-40]()

## Performance Considerations

Meta-programming adds flexibility but comes with runtime costs:

- Dynamic method dispatch through the meta-class system is slower than static dispatch.
- Fallbacks like `methodMissing` incur extra overhead.
- Modifying the meta-class dynamically affects JVM optimizations like inlining.

For high-performance scenarios, consider:

- Limiting meta-programming to non-critical code
- Using static compilation (`@CompileStatic`) where possible
- Caching meta-method lookups to minimize repeated cost

## Integration with Static Compilation

Groovy's meta-programming is primarily dynamic, but static compilation provides options to customize or restrict meta-programming usage:

- Type checking extensions can integrate compile-time checks
- Static extension methods can be added for compile-time usage
- Compile-time AST transformations effectively generate or rewrite code before runtime resolution

Static compilation sometimes disables features like runtime methodMissing interception for safety and performance.

See the [Static Type Checking System](#2.1) for details on the static compilation and type checking interplay.

## Summary

Groovy's meta-programming system is foundational for its dynamic capabilities, enabling runtime modifications and extensions to classes and objects. The key pillars are:

- **MetaClass system** for method dispatch and property interception
- **ExpandoMetaClass** for easy runtime method/property addition
- **Missing method/property hooks** providing fallback dynamic behavior
- **Category classes and `use` blocks** for scoped behavior injection
- **Extension methods (GDK)** enriching Java types dynamically

Together, these features empower dynamic languages constructs, DSLs, testing utilities, and flexible application design.

For deep dives, follow the child pages:

- [MetaClass Implementation](#3.1)
- [Extension Methods (DefaultGroovyMethods)](#3.2)
- [AST Transformations](#6.1)

---

Sources:  
[src/spec/doc/core-metaprogramming.adoc:36-86](),  
[src/main/java/groovy/lang/MetaClassImpl.java:119-160](),  
[src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:31-156](),  
[src/test/groovy/bugs/Groovy2271Bug.groovy:27-40](),  
[src/test/groovy/bugs/Groovy3818Bug.groovy:24-49](),  
[src/test/groovy/bugs/Groovy8026Bug.groovy:24-36](),  
[src/test/groovy/bugs/Groovy5272Bug.groovy:82-123](),  
[src/main/java/groovy/lang/ExpandoMetaClass.java](),  
[src/spec/doc/core-getting-started.adoc:25-100]()

---

