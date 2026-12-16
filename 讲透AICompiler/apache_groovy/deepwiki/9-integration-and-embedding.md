<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 9 Integration and Embedding · fetched 2026-11-17 -->

# Integration and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/lang/GroovyClassLoader.java](src/main/java/groovy/lang/GroovyClassLoader.java)
- [src/main/java/groovy/lang/GroovyCodeSource.java](src/main/java/groovy/lang/GroovyCodeSource.java)
- [src/main/java/groovy/lang/GroovyShell.java](src/main/java/groovy/lang/GroovyShell.java)
- [src/main/java/groovy/lang/groovydoc/Groovydoc.java](src/main/java/groovy/lang/groovydoc/Groovydoc.java)
- [src/main/java/groovy/lang/groovydoc/GroovydocTag.java](src/main/java/groovy/lang/groovydoc/GroovydocTag.java)
- [src/main/java/groovy/ui/GroovySocketServer.java](src/main/java/groovy/ui/GroovySocketServer.java)
- [src/main/java/groovy/util/GroovyScriptEngine.java](src/main/java/groovy/util/GroovyScriptEngine.java)
- [src/main/java/groovy/util/ObservableList.java](src/main/java/groovy/util/ObservableList.java)
- [src/main/java/groovy/util/ObservableMap.java](src/main/java/groovy/util/ObservableMap.java)
- [src/main/java/groovy/util/ObservableSet.java](src/main/java/groovy/util/ObservableSet.java)
- [src/main/java/org/apache/groovy/internal/util/ReevaluatingReference.java](src/main/java/org/apache/groovy/internal/util/ReevaluatingReference.java)
- [src/spec/test/AsyncAwaitSpecTest.groovy](src/spec/test/AsyncAwaitSpecTest.groovy)
- [src/test/groovy/bugs/groovy9742/Bar.groovy](src/test/groovy/bugs/groovy9742/Bar.groovy)
- [src/test/groovy/bugs/groovy9742/CustomGroovyClassLoader.java](src/test/groovy/bugs/groovy9742/CustomGroovyClassLoader.java)
- [src/test/groovy/bugs/groovy9742/DelegatingGroovyClassLoader.java](src/test/groovy/bugs/groovy9742/DelegatingGroovyClassLoader.java)
- [src/test/groovy/bugs/groovy9742/Foo.groovy](src/test/groovy/bugs/groovy9742/Foo.groovy)
- [src/test/groovy/bugs/groovy9742/Groovy9742.groovy](src/test/groovy/bugs/groovy9742/Groovy9742.groovy)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptExtensions.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptExtensions.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptStaticExtensions.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptStaticExtensions.java)
- [subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy](subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy)
- [subprojects/groovy-jsr223/src/test/java/org/codehaus/groovy/jsr223/JSR223SecurityTest.java](subprojects/groovy-jsr223/src/test/java/org/codehaus/groovy/jsr223/JSR223SecurityTest.java)

</details>



This section provides a high-level overview of how Groovy can be embedded and integrated into Java applications. Groovy is designed with interoperability and dynamic embedding in mind, offering multiple APIs and mechanisms for invoking Groovy code, compiling scripts on the fly, integrating with Java's scripting frameworks, and managing runtime dependencies. Key components include the `GroovyClassLoader` and `GroovyShell` for dynamic code loading and execution, Java's standardized JSR-223 scripting engine interfaces, compilation customization options, and the Grape system for automatic dependency resolution.

For detailed technical information, consult the child pages dedicated to each topic:
- [GroovyClassLoader and GroovyShell](#9.1)
- [JSR-223 Scripting Engine](#9.2)
- [Grape Dependency Manager](#9.3)

---

## 9.1 GroovyClassLoader and GroovyShell: Dynamic Class Loading and Script Execution

### Overview
At the core of Groovy's integration capabilities are the `GroovyClassLoader` and `GroovyShell` classes which facilitate dynamic Groovy code compilation, class loading, and script execution from within Java applications.

- **GroovyClassLoader** is a specialized class loader that compiles Groovy source code into Java bytecode and loads the resulting classes dynamically at runtime. It maintains internal caches of compiled classes to optimize reuse and provides fine control over the compilation environment and classpath. It supports recompilation of scripts and classes if needed, making it suitable for dynamic scripting environments. Typical usage involves loading Groovy source, compiling it, and then instantiating or invoking methods reflectively.

- **GroovyShell** offers an easy-to-use interface wrapping around `GroovyClassLoader`. It manages script bindings (variables accessible to the script), compiler configurations, and class loading. The shell can evaluate arbitrary Groovy scripts either from strings, readers, or files. It supports creating nested shells (child shells) that inherit contexts or have customized loaders/configurations, enabling sandboxing or different class loading policies.

- **GroovyScriptEngine** focuses on file/resource-based script execution with dependency tracking. It detects changes in scripts and dependent scripts, recompiling them as necessary. This engine is useful for scenarios where Groovy scripts form a modular set with complex dependencies.

- **Compilation Customizers** are mechanisms that allow embedding applications to modify the Groovy compilation process programmatically. They can inject imports, restrict certain language features for sandboxing, or add bytecode instrumentation. These customizers can be attached to the compiler configuration used by `GroovyClassLoader` or `GroovyShell` to customize behavior globally or per script.

### Key Interactions

```mermaid
flowchart TD
  A[Java Application] -->|Uses| B[GroovyShell]
  B -->|Wraps| C[GroovyClassLoader]
  C -->|Compiles source| D[Groovy Compiler]
  D -->|Generates bytecode| E[Groovy Classes]
  B -->|Executes scripts| F[Groovy Script Instances]
  C -->|Supports| G[Compilation Customizers]
  H[GroovyScriptEngine] -->|Monitors and recompiles| E
  H -->|Delegates loading to| C
```

This diagram depicts how a Java application uses `GroovyShell` to execute scripting commands, which internally uses `GroovyClassLoader` to compile and load Groovy classes dynamically. The `GroovyScriptEngine` provides file-based script execution capabilities with dependency tracking and recompilation. Compilation customizers mediate the compilation process by adding constraints, imports, or instrumentation.

For implementation details and advanced usage examples, see [GroovyClassLoader and GroovyShell](#9.1).

---

## 9.2 JSR-223 Scripting Engine: Standardized Java Scripting API Integration

### Overview
Groovy integrates seamlessly with the Java Scripting API (JSR-223), enabling Groovy scripts to be executed in any Java environment that supports scripting engines. This integration exposes Groovy as a `ScriptEngine` implementation via classes:

- **GroovyScriptEngineImpl**: The core implementation of the `javax.script.ScriptEngine` interface for Groovy. It supports both evaluation and compilation of Groovy scripts, script caching, and invocation of methods/functions within scripts. It maintains an internal `GroovyClassLoader` and leverages the Groovy runtime to execute script code adhering to JSR-223 contracts.

- **GroovyScriptEngineFactory**: Provides metadata and factory logic for creating `GroovyScriptEngineImpl` instances. This includes language name, version, supported file extensions, and MIME types. It allows discovery and automatic integration of Groovy scripting engines through the standard `ScriptEngineManager`.

- **GroovyCompiledScript**: Represents a compiled Groovy script that can be executed multiple times efficiently without recompilation, conforming to the `CompiledScript` abstraction in JSR-223.

### Features and Benefits

* **Script Evaluation:** Arbitrary Groovy code can be submitted as strings or readers and executed within a script context.

* **Compilation:** Scripts can be compiled once and executed multiple times, improving performance in repeated execution scenarios.

* **Invocable Interface:** Methods and functions defined in Groovy scripts can be invoked dynamically through the `Invocable` interface.

* **Context Integration:** Script variables and output writers can be controlled via the `ScriptContext`, supporting fine control over execution environments and result handling.

* **Script Caching:** Groovy caches compiled classes of scripts internally to avoid unnecessary recompilation when the same script source is reused.

### JSR-223 Groovy Engine in Architectural Context

```mermaid
flowchart TD
  subgraph JSR223 API
    A[ScriptEngineManager] --> B[GroovyScriptEngineFactory]
    B --> C[GroovyScriptEngineImpl]
    C --> D[GroovyClassLoader]
    C -->|Evaluate/Compile scripts| E[Groovy Runtime]
  end

  F[Java Application] -->|Obtain ScriptEngine| A
  F -->|Invoke eval()/invokeFunction()| C
  C -->|Executes compiled bytecode| E
```

Here, the Java application obtains and interacts with Groovy via the standard `ScriptEngineManager`. The `GroovyScriptEngineFactory` creates Groovy engine instances wrapped in `GroovyScriptEngineImpl`. This engine manages compilation, caching, and script execution by utilizing `GroovyClassLoader` and the Groovy runtime.

For further technical exposition and API usage, refer to [JSR-223 Scripting Engine](#9.2).

---

## 9.3 Grape Dependency Manager: Runtime Dependency Resolution

### Overview
Groovy's Grape (Groovy Adaptable Packaging Engine) is a runtime dependency management system that enables Groovy scripts and applications to declaratively specify and resolve external libraries as dependencies. Grape automates downloading and adding required JAR files to the runtime classpath, simplifying development and deployment of Groovy scripts that use external libraries.

### Core Components

- **@Grab Annotation:** Groovy scripts may declare dependencies using the `@Grab` annotation, specifying group, module, and version identifiers. This instructs Grape to resolve and download dependencies before script execution.

- **GrapeIvy and GrapeMaven Backends:** Internally, Grape integrates with Ivy and Maven repository systems to locate, cache, and download artifacts.

- **grape CLI Tool:** A command-line interface is provided to manage dependencies separately from scripts, allowing pre-fetching or manual interaction with the dependency system.

- **Configuration and Repository Management:** Grape supports configuration files and options to specify repositories, proxies, and caching behaviors.

### Integration Workflow

1. At runtime, upon detecting `@Grab` dependencies, Grape invokes the appropriate backend to resolve and download missing artifacts.

2. Dependencies are cached in a local repository directory for reuse.

3. The downloaded libraries are added to the running classloader, making their classes available to the executing Groovy script.

### Conceptual Flow

```mermaid
flowchart TD
  A[Groovy Script with @Grab] -->|Dependency declaration| B[Grape Dependency Manager]
  B -->|Resolve| C[Remote Ivy/Maven Repositories]
  C -->|Download| D[Local Cache]
  D -->|Add to Classpath| E[GroovyClassLoader]
  E -->|Enables| F[Script Execution with Dependencies]
```

This diagram shows how Grape captures dependency declarations from Groovy scripts, performs runtime resolution and caching, and dynamically updates the classloader to include necessary libraries.

For comprehensive guidance on Grape usage and internals, see [Grape Dependency Manager](#9.3).

---

# Summary and Relationships

Groovy's embedding and integration offer a comprehensive toolkit for Java developers to dynamically compile, execute, and manage Groovy scripts and classes. The fundamental `GroovyClassLoader` and `GroovyShell` provide flexible mechanisms to load and run Groovy code programmatically, supported by compilation customization for advanced use cases. Groovy extends Java's scripting infrastructure through JSR-223, providing a standardized API compatible with any Java scripting-aware platform or tool. Runtime dependency management is simplified via Grape, enabling automatic inclusion of external libraries.

Collectively, these components enable Groovy to serve as a powerful, embeddable dynamic language atop the JVM, seamlessly integrating with Java applications, build systems, and tools.

```mermaid
graph TD
  subgraph "Groovy Integration and Embedding"
    A[Java Application]

    subgraph "Dynamic Compilation & Execution"
      B[GroovyClassLoader]
      C[GroovyShell]
      D[Compilation Customizers]
      E[GroovyScriptEngine]
    end

    subgraph "Standard Java Scripting API"
      F[GroovyScriptEngineFactory] --> G[GroovyScriptEngineImpl] --> B
      G --> H[GroovyCompiledScript]
    end

    subgraph "Runtime Dependency Management"
      I[Grape Dependency Manager] --> J[Dependency Resolvers (Ivy/Maven)]
      J --> K[Local Cache & Classpath Update] --> B
    end

    A --> C
    A --> G
    A --> I

    C --> B
    E --> B
  end

  style A fill:none,stroke:none
  style B fill:none,stroke:none
  style C fill:none,stroke:none
  style D fill:none,stroke:none
  style E fill:none,stroke:none
  style F fill:none,stroke:none
  style G fill:none,stroke:none
  style H fill:none,stroke:none
  style I fill:none,stroke:none
  style J fill:none,stroke:none
  style K fill:none,stroke:none
```

---

# References

- `GroovyClassLoader` - dynamic Groovy class compilation and loading with caching and recompilation support [src/main/java/groovy/lang/GroovyClassLoader.java:81-312]().
- `GroovyShell` - Groovy scripting shell managing bindings, compilation configuration, and execution of Groovy scripts [src/main/java/groovy/lang/GroovyShell.java:48-207]().
- `GroovyScriptEngine` - resource based script execution with dependency tracking and dynamic recompilation [src/main/java/groovy/util/GroovyScriptEngine.java:58-347]().
- `GroovyScriptEngineImpl` - JSR-223 ScriptEngine implementation for Groovy integrating with Java scripting framework [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java:47-228]().
- `GroovyScriptEngineFactory` - factory for creating JSR-223 Groovy script engines and exposing metadata [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java:47-186]().
- `GroovyCompiledScript` - compiled Groovy script wrapper supporting repeated evaluation in JSR-223 [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java:48-97]().

For detailed discussion and usage patterns, please visit the child pages:
- [GroovyClassLoader and GroovyShell](#9.1)
- [JSR-223 Scripting Engine](#9.2)
- [Grape Dependency Manager](#9.3)

---

Sources:  
[src/main/java/groovy/lang/GroovyClassLoader.java:81-312](),  
[src/main/java/groovy/lang/GroovyShell.java:48-207](),  
[src/main/java/groovy/util/GroovyScriptEngine.java:58-347](),  
[subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java:47-228](),  
[subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java:47-186](),  
[subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java:48-97]()

---

