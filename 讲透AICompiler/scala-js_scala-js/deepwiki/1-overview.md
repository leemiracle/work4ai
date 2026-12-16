<!-- source: DeepWiki mcp.deepwiki.com · repo scala-js/scala-js · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPING.md](DEVELOPING.md)
- [JAVALIB.md](JAVALIB.md)
- [Jenkinsfile](Jenkinsfile)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala](compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Hashers.scala](ir/shared/src/main/scala/org/scalajs/ir/Hashers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Printers.scala](ir/shared/src/main/scala/org/scalajs/ir/Printers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/ScalaJSVersions.scala](ir/shared/src/main/scala/org/scalajs/ir/ScalaJSVersions.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Serializers.scala](ir/shared/src/main/scala/org/scalajs/ir/Serializers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Transformers.scala](ir/shared/src/main/scala/org/scalajs/ir/Transformers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Traversers.scala](ir/shared/src/main/scala/org/scalajs/ir/Traversers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Trees.scala](ir/shared/src/main/scala/org/scalajs/ir/Trees.scala)
- [ir/shared/src/test/scala/org/scalajs/ir/PrintersTest.scala](ir/shared/src/test/scala/org/scalajs/ir/PrintersTest.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/FunctionEmitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/FunctionEmitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/checker/ClassDefChecker.scala](linker/shared/src/main/scala/org/scalajs/linker/checker/ClassDefChecker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/checker/IRChecker.scala](linker/shared/src/main/scala/org/scalajs/linker/checker/IRChecker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/OptimizerCore.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/OptimizerCore.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/BaseLinkerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/BaseLinkerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/LinkerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/LinkerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/checker/ClassDefCheckerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/checker/ClassDefCheckerTest.scala)
- [partest/src/main/scala/scala/tools/nsc/MainGenericRunner.scala](partest/src/main/scala/scala/tools/nsc/MainGenericRunner.scala)
- [project/BinaryIncompatibilities.scala](project/BinaryIncompatibilities.scala)
- [project/Build.scala](project/Build.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/NoIDEExport.scala](project/NoIDEExport.scala)
- [project/build.properties](project/build.properties)
- [project/build.sbt](project/build.sbt)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala)
- [sbt-plugin/src/sbt-test/cross-version/2.13/build.sbt](sbt-plugin/src/sbt-test/cross-version/2.13/build.sbt)
- [scala-test-suite/src/test/resources/2.13.5/BlacklistedTests.txt](scala-test-suite/src/test/resources/2.13.5/BlacklistedTests.txt)
- [scripts/publish.sh](scripts/publish.sh)
- [test-suite-linker/src/main/scala/org/scalajs/bootstrap/TestSuiteLinker.scala](test-suite-linker/src/main/scala/org/scalajs/bootstrap/TestSuiteLinker.scala)

</details>



Scala.js is a compiler that translates Scala code to JavaScript, enabling Scala applications to run in web browsers and other JavaScript environments. This page provides a technical overview of the Scala.js architecture, components, and compilation pipeline. It serves as an entry point to understanding how Scala.js works internally.

## System Architecture

Scala.js consists of several interconnected components that work together to transform Scala source code into optimized JavaScript or WebAssembly.

### High-Level Compilation Pipeline

```mermaid
flowchart TD
    scalaCode["Scala Source Code"] --> compiler["Scala.js Compiler"]
    compiler --> IR["Intermediate Representation"]
    IR --> linker["Scala.js Linker"]
    
    subgraph "Frontend"
        linker --> analyzer["Analyzer"]
        analyzer --> baseLinker["BaseLinker"]
        baseLinker --> optimizer["Optimizer"]
        optimizer --> refiner["Refiner"]
        refiner --> moduleSplitter["ModuleSplitter"]
    end
    
    subgraph "Backend"
        moduleSplitter --> jsBackend["JavaScript Backend"]
        moduleSplitter --> wasmBackend["WebAssembly Backend"]
        
        jsBackend --> jsEmitter["Emitter"]
        jsEmitter --> closureCompiler["Closure Compiler (optional)"]
        closureCompiler --> jsOutput["JavaScript Output"]
        
        wasmBackend --> wasmEmitter["WasmEmitter"]
        wasmEmitter --> wasmOutput["WebAssembly Output"]
    end
```

The compilation pipeline consists of:

1. **Compiler**: The Scala.js compiler plugin transforms Scala ASTs into a specialized Intermediate Representation (IR) instead of JVM bytecode.
2. **Linker Frontend**:
   - **Analyzer**: Determines which code is reachable from entry points
   - **BaseLinker**: Links classes and methods together
   - **Optimizer**: Applies various optimizations to the IR
   - **Refiner**: Performs additional dead code elimination
   - **ModuleSplitter**: Divides code into modules based on configuration
3. **Backends**:
   - **JavaScript Backend**: Generates JavaScript code (the primary target)
   - **WebAssembly Backend**: Generates WebAssembly code (experimental)

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala:56-587](), [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala:62-140](), [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/OptimizerCore.scala:45-186]()

## Compiler Component

The compiler plugin (`GenJSCode`) extends the standard Scala compiler and converts Scala code to Scala.js IR instead of JVM bytecode.

```mermaid
flowchart LR
    scalac["Scala Compiler"] --> jsCodePhase["JSCodePhase"]
    jsCodePhase --> genClassMethod["genClass/genNonNativeJSClass/genInterface"]
    genClassMethod --> genMethod["genMethod"]
    genMethod --> genJSAST["generatedJSAST"]
    genJSAST --> genIRFile["genIRFile"]
```

Key responsibilities:
- Transforms Scala expressions into their JavaScript equivalents
- Handles Scala.js-specific annotations and features
- Generates IR files (`.sjsir`) for the linker

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala:159-588]()

## Intermediate Representation (IR)

The IR is a representation of code that can be efficiently analyzed and transformed. It captures Scala semantics while being close enough to JavaScript for efficient code generation.

```mermaid
classDiagram
    IRNode <|-- Tree
    IRNode <|-- TreeOrJSSpread
    Tree --|> TreeOrJSSpread
    
    Tree <|-- VarDef
    Tree <|-- Block
    Tree <|-- If
    Tree <|-- Apply
    Tree <|-- New
    Tree <|-- JSNew
    
    class IRNode {
        +Position pos
        +String show()
    }
    
    class Tree {
        +Type tpe
    }
```

The IR includes:
- Class definitions
- Method definitions
- Tree nodes for expressions and statements
- Type information
- Position information for error reporting

Sources: [ir/shared/src/main/scala/org/scalajs/ir/Trees.scala:31-65](), [ir/shared/src/main/scala/org/scalajs/ir/Serializers.scala:36-129]()

## Linker

The linker processes IR files to produce optimized JavaScript or WebAssembly code.

```mermaid
flowchart TD
    IRFiles["IR Files"] --> analyzer["Analyzer"]
    moduleInitializers["ModuleInitializers"] --> analyzer
    
    analyzer --> classInfos["ClassInfos/Analysis"]
    classInfos --> baseLinker["BaseLinker"]
    
    baseLinker --> linkedClasses["LinkedClasses"]
    linkedClasses --> optimizer["IncOptimizer"]
    
    optimizer --> optimizedClasses["Optimized ClassDefs"]
    optimizedClasses --> refiner["Refiner"]
    
    refiner --> refinedClasses["Refined Classes"]
    refinedClasses --> moduleSplitter["ModuleSplitter"]
    
    moduleSplitter --> moduleSet["ModuleSet"]
    moduleSet --> emitter["Emitter"]
    
    subgraph "Caching System"
        irCache["IRFileCache"]
        moduleCache["ModuleCache"]
        classCache["ClassCache"]
        methodCache["MethodCache"]
    end
    
    IRFiles -.-> irCache
    emitter -.-> moduleCache
    emitter -.-> classCache
    emitter -.-> methodCache
```

Key components:
- **Analyzer**: Determines reachability of classes and methods
- **Optimizer**: Performs optimizations like inlining and constant folding
- **Emitter**: Generates JavaScript or WebAssembly code
- **Caching system**: Enables incremental compilation for faster development cycles

The linker has two main operating modes:
- **fastLinkJS**: Quick compilation with minimal optimizations (for development)
- **fullLinkJS**: Full optimization including optional Closure Compiler (for production)

Sources: [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala:62-202](), [linker/shared/src/main/scala/org/scalajs/linker/checker/IRChecker.scala:32-85]()

## JavaScript Interoperability

Scala.js provides extensive interoperability with JavaScript through annotations and specialized types.

```mermaid
flowchart TD
    subgraph "Scala.js Compiler Plugin"
        prepJSInterop["PrepJSInterop"]
        genJSExports["GenJSExports"]
        genJSCode["GenJSCode"]
    end
    
    subgraph "Annotations"
        jsExport["@JSExport"]
        jsExportTopLevel["@JSExportTopLevel"]
        jsImport["@JSImport"]
        jsGlobal["@JSGlobal"]
        jsNative["@js.native"]
    end
    
    subgraph "Runtime Types"
        jsAny["js.Any"]
        jsObject["js.Object"]
        jsDynamic["js.Dynamic"]
        jsFunction["js.Function"]
        jsArray["js.Array"]
        jsPromise["js.Promise"]
    end
    
    jsExport --> prepJSInterop
    jsExportTopLevel --> prepJSInterop
    jsImport --> prepJSInterop
    jsGlobal --> prepJSInterop
    
    prepJSInterop --> genJSExports
    genJSExports --> genJSCode
    
    jsAny --> genJSCode
    jsObject --> genJSCode
    jsDynamic --> genJSCode
```

The interoperability system allows:
1. **Export**: Making Scala entities accessible from JavaScript
   - `@JSExport`: Export class members
   - `@JSExportTopLevel`: Export to global JavaScript scope
   - `@JSExportAll`: Export all members of a class

2. **Import**: Accessing JavaScript entities from Scala
   - `@JSImport`: Import from JavaScript modules
   - `@JSGlobal`: Access global JavaScript objects
   - `@js.native`: Mark entities defined in JavaScript

3. **Types**: Special types for JavaScript values
   - `js.Any`: Base type for all JavaScript values
   - `js.Object`: Base type for JavaScript objects
   - `js.Function`: Base type for JavaScript functions
   - `js.Array`: Type for JavaScript arrays
   - `js.Promise`: Type for JavaScript promises

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala:76-77]()

## Build System Integration

Scala.js integrates with sbt through the `ScalaJSPlugin`, which provides tasks and settings for building and running Scala.js applications.

```mermaid
flowchart TD
    sbt["sbt"] --> scalaJSPlugin["ScalaJSPlugin"]
    
    subgraph "Configuration"
        config["scalaJSLinkerConfig"]
        config --> moduleKind["ModuleKind"]
        config --> esFeatures["ESFeatures"]
        config --> semantics["Semantics"]
        config --> moduleSplitStyle["ModuleSplitStyle"]
        config --> sourceMap["sourceMap"]
    end
    
    subgraph "Tasks"
        scalaJSPlugin --> fastLinkJS["fastLinkJS"]
        scalaJSPlugin --> fullLinkJS["fullLinkJS"]
        scalaJSPlugin --> testHtml["testHtml"]
        scalaJSPlugin --> run["run"]
        scalaJSPlugin --> test["test"]
    end
    
    subgraph "JavaScript Environments"
        jsEnv["jsEnv"]
        jsEnv --> nodeJSEnv["NodeJSEnv"]
        jsEnv --> jsdomEnv["JSDOMEnv"]
    end
    
    config --> fastLinkJS
    config --> fullLinkJS
    jsEnv --> run
    jsEnv --> test
```

Key tasks:
- `fastLinkJS`: Quick compilation with minimal optimizations
- `fullLinkJS`: Full optimization for production
- `run`: Run the Scala.js application
- `test`: Run tests

Important settings:
- `scalaJSLinkerConfig`: Configure the linker (optimization, module kind, etc.)
- `scalaJSModuleInitializers`: Specify entry points
- `jsEnv`: JavaScript environment for running code

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:29-103](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:45-150](), [project/Build.scala:109-148]()

### Module Kinds

Scala.js supports three module kinds:

| Module Kind | Description | Use Case |
|-------------|-------------|----------|
| `NoModule` | Global scope (no module system) | Simple applications, direct browser usage |
| `CommonJSModule` | CommonJS module format | Node.js applications |
| `ESModule` | ECMAScript module format | Modern browsers, bundlers, WebAssembly |

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:151-185]()

## Testing Infrastructure

Scala.js provides infrastructure for testing Scala.js applications using familiar testing frameworks.

```mermaid
flowchart TD
    tests["Scala.js Test Code"] --> testFramework["Test Framework"]
    
    subgraph "JavaScript Environments"
        jsEnv["JavaScript Environment"]
        jsEnv --> nodeJSEnv["NodeJSEnv"]
        jsEnv --> jsdomEnv["JSDOMEnv"]
    end
    
    subgraph "Testing Frameworks"
        testFramework --> junitFramework["JUnitFramework"]
        testFramework --> scalaTestFramework["ScalaTestFramework"]
    end
    
    testFramework --> testAdapter["TestAdapter"]
    testAdapter --> htmlRunnerBuilder["HTMLRunnerBuilder"]
    htmlRunnerBuilder --> htmlTestRunner["HTML Test Runner"]
    
    jsEnv --> testRunner["Test Runner"]
    testRunner --> testResults["Test Results"]
```

Key components:
- **Test Adapter**: Bridges between Scala test frameworks and JavaScript environments
- **JavaScript Environments**: Execute tests in various contexts (Node.js, browser simulation)
- **HTML Runner**: Generates HTML pages to run tests in browsers

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:491-554]()

## Versioning and Compatibility

Scala.js maintains specific versioning schemes for its binary IR compatibility and cross-versioning.

```mermaid
flowchart LR
    scalaJSVersion["scalaJSVersion (e.g., 1.19.0)"] --> binaryEmitted["binaryEmitted (e.g., 1.19)"]
    binaryEmitted --> binaryCross["binaryCross (e.g., 1)"]
    
    subgraph "Version Compatibility"
        supportedBinary["Supported Binary Versions"]
        binaryEmitted --> supportedBinary
        checkSupported["checkSupported()"]
    end
    
    checkSupported --> supportedBinary
```

Scala.js uses:
- **Current version**: Full semantic version (e.g., "1.19.0")
- **Binary emitted version**: Binary version emitted by the compiler (e.g., "1.19")
- **Binary cross version**: Major version for cross-building (e.g., "1")

The IR serialization system ensures compatibility across supported versions.

Sources: [ir/shared/src/main/scala/org/scalajs/ir/ScalaJSVersions.scala:19-127]()

## Conclusion

Scala.js provides a complete solution for compiling Scala code to JavaScript or WebAssembly. Its architecture balances development speed with production optimization through configurable linking modes. The interoperability system allows seamless integration with JavaScript libraries while maintaining Scala's type safety.

For more detailed information about specific components, refer to other pages in this wiki:
- For detailed information about the compilation pipeline, see [Compilation Pipeline](#2)
- For JavaScript interoperability details, see [JavaScript Interoperability](#3)
- For build system documentation, see [Build System](#5)
- For testing framework information, see [Testing Framework](#6)

---

