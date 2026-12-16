# Page: Overview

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

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala](compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Hashers.scala](ir/shared/src/main/scala/org/scalajs/ir/Hashers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Printers.scala](ir/shared/src/main/scala/org/scalajs/ir/Printers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/ScalaJSVersions.scala](ir/shared/src/main/scala/org/scalajs/ir/ScalaJSVersions.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Serializers.scala](ir/shared/src/main/scala/org/scalajs/ir/Serializers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Transformers.scala](ir/shared/src/main/scala/org/scalajs/ir/Transformers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Traversers.scala](ir/shared/src/main/scala/org/scalajs/ir/Traversers.scala)
- [ir/shared/src/main/scala/org/scalajs/ir/Trees.scala](ir/shared/src/main/scala/org/scalajs/ir/Trees.scala)
- [ir/shared/src/test/scala/org/scalajs/ir/PrintersTest.scala](ir/shared/src/test/scala/org/scalajs/ir/PrintersTest.scala)
- [library/src/main/scala/scala/scalajs/js/package.scala](library/src/main/scala/scala/scalajs/js/package.scala)
- [library/src/main/scala/scala/scalajs/js/special/package.scala](library/src/main/scala/scala/scalajs/js/special/package.scala)
- [library/src/main/scala/scala/scalajs/runtime/package.scala](library/src/main/scala/scala/scalajs/runtime/package.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analysis.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analysis.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/InfoLoader.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/InfoLoader.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Infos.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/Infos.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/FunctionEmitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/FunctionEmitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/checker/ClassDefChecker.scala](linker/shared/src/main/scala/org/scalajs/linker/checker/ClassDefChecker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/checker/IRChecker.scala](linker/shared/src/main/scala/org/scalajs/linker/checker/IRChecker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/OptimizerCore.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/OptimizerCore.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkedClass.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/LinkedClass.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/AnalyzerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/AnalyzerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/BaseLinkerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/BaseLinkerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/IRCheckerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/IRCheckerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/OptimizerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/OptimizerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/checker/ClassDefCheckerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/checker/ClassDefCheckerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/testutils/LinkingUtils.scala](linker/shared/src/test/scala/org/scalajs/linker/testutils/LinkingUtils.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/testutils/TestIRBuilder.scala](linker/shared/src/test/scala/org/scalajs/linker/testutils/TestIRBuilder.scala)
- [project/BinaryIncompatibilities.scala](project/BinaryIncompatibilities.scala)
- [project/Build.scala](project/Build.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala)

</details>



This document provides an overview of the Scala.js compilation pipeline, which transforms Scala source code into JavaScript or WebAssembly. It explains the different phases of compilation, from the initial Scala.js compiler plugin to the final emitted code.

For information about JavaScript interoperability features, see [JavaScript Interoperability](#3).

## Overview of the Compilation Pipeline

The Scala.js compilation pipeline consists of several distinct phases that transform the code from Scala source to JavaScript or WebAssembly output. These phases are coordinated through the build system (typically sbt) via the ScalaJSPlugin.

```mermaid
flowchart TB
    scalaSource["Scala Source Files"] --> scalaCompiler["Scala Compiler + Scala.js Plugin"]
    scalaCompiler --> irFiles["IR Files (.sjsir)"]
    irFiles --> linker["Scala.js Linker"]
    
    subgraph "Linker Frontend"
        linker --> analyzer["Analyzer"]
        analyzer --> baseLinker["BaseLinker"]
        baseLinker --> optimizer["Optimizer"]
        optimizer --> refiner["Refiner"]
        refiner --> moduleSplitter["ModuleSplitter"]
    end
    
    subgraph "Backend"
        moduleSplitter --> jsBackend["JavaScript Backend"]
        moduleSplitter --> wasmBackend["WebAssembly Backend (Experimental)"]
        
        jsBackend --> emitter["Emitter"]
        emitter --> closureCompiler["Closure Compiler (Optional)"]
        closureCompiler --> jsOutput["JavaScript Output"]
        
        wasmBackend --> wasmEmitter["WasmEmitter"]
        wasmEmitter --> wasmOutput["WebAssembly Output"]
    end
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala:57-83](), [linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala:32-75](), [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala:47-99](), [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala:62-140](), [linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala:30-60]()

## Compilation Phases

### 1. Scala.js Compiler Plugin (GenJSCode)

The Scala.js compiler plugin (`GenJSCode`) is integrated with the Scala compiler and transforms Scala ASTs (Abstract Syntax Trees) into the Scala.js Intermediate Representation (IR). 

```mermaid
flowchart LR
    scalaAST["Scala AST"] --> genJSCode["GenJSCode"]
    genJSCode --> jsAST["Scala.js IR"]
    jsAST --> irFile["IR Files (.sjsir)"]
    
    subgraph "GenJSCode Implementation"
        jsAddons["JSGlobalAddons"]
        scalaJSOpts["ScalaJSOptions"]
        jsGen["JSGen"]
        jsExports["JSExports"]
    end
```

Key responsibilities:
- Transforms Scala ASTs to Scala.js IR
- Handles JavaScript interoperability
- Implements static analysis to determine which methods reference `this`
- Generates code for lambdas and anonymous functions

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSCode.scala:57-588]()

### 2. Intermediate Representation (IR)

The Scala.js IR is a serializable representation of the program that serves as the input to the linker. IR files have the `.sjsir` extension and contain a structured representation of classes, methods, and other program elements.

```mermaid
classDiagram
    class IRNode {
        +Position pos
        +String show()
    }
    class Tree {
        +Type tpe
    }
    IRNode <|-- TreeOrJSSpread
    TreeOrJSSpread <|-- Tree
    IRNode <|-- ClassDef
    IRNode <|-- MethodDef
    
    ClassDef --> "*" MethodDef: methods
    ClassDef --> "*" FieldDef: fields
    
    class ClassDef {
        +ClassIdent name
        +ClassKind kind
        +Option~ClassName~ superClass
        +List~ClassName~ interfaces
        +List~MethodDef~ methods
        +List~FieldDef~ fields
    }
    
    class MethodDef {
        +Flags flags
        +MethodIdent name
        +List~ParamDef~ params
        +Type resultType
        +Option~Tree~ body
    }
```

The IR structure includes:
- Class definitions with fields and methods
- Method definitions with parameters and body
- Expressions and statements
- Types and identifiers

Sources: [ir/shared/src/main/scala/org/scalajs/ir/Trees.scala:23-45](), [ir/shared/src/main/scala/org/scalajs/ir/Serializers.scala:36-78]()

### 3. Linker Frontend

The linker frontend processes the IR files and performs multiple transformations before sending the code to the backend.

#### 3.1. Analyzer

The Analyzer is responsible for computing reachability information - determining which classes, methods, and fields are reachable from the entry points and need to be included in the final output.

```mermaid
flowchart TB
    irFiles["IR Files"] --> analyzer["Analyzer"]
    moduleInitializers["Module Initializers"] --> analyzer
    symbolRequirements["Symbol Requirements"] --> analyzer
    
    analyzer --> classInfos["ClassInfos / Analysis"]
    
    subgraph "Analysis Components"
        classInfo["ClassInfo"]
        methodInfo["MethodInfo"]
        reachabilityInfo["ReachabilityInfo"]
    end
    
    classInfos --> classInfo
    classInfo --> "*" methodInfo
    methodInfo --> reachabilityInfo
```

Key responsibilities:
- Identifies all reachable code starting from module initializers
- Tracks dependencies between classes and methods
- Handles reflection-based access patterns
- Supports incremental analysis for fast recompilation

Sources: [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala:47-99](), [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Infos.scala:29-113]()

#### 3.2. BaseLinker

The BaseLinker uses the reachability information from the Analyzer to link the IR files into LinkedClasses, performing a first round of dead code elimination.

```mermaid
flowchart LR
    analyzer["Analyzer"] --> analysis["Analysis"]
    irFiles["IR Files"] --> baseLinker["BaseLinker"]
    analysis --> baseLinker
    baseLinker --> linkingUnit["Linking Unit"]
    
    subgraph "BaseLinker Process"
        loadIR["Load IR"]
        computeReachability["Compute Reachability"]
        assembleClasses["Assemble LinkedClasses"]
        checkIR["Check IR (Optional)"]
    end
```

Key responsibilities:
- Links IR files based on reachability information
- Eliminates unreachable code
- Optionally checks the correctness of the IR

Sources: [linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala:32-75]()

#### 3.3. Optimizer

The Optimizer performs various optimizations on the linked classes to improve performance and reduce code size.

```mermaid
flowchart TB
    linkingUnit["LinkingUnit"] --> optimizer["IncOptimizer"]
    optimizer --> optimizedClasses["Optimized ClassDefs"]
    
    subgraph "Optimizer Components"
        methodImpl["MethodImpl"]
        optimizerCore["OptimizerCore"]
        intrinsics["Intrinsics"]
        caching["Incremental Caching"]
    end
    
    optimizer --> methodImpl
    methodImpl --> optimizerCore
    optimizerCore --> intrinsics
    optimizer --> caching
```

Key optimizations:
- Inlining of methods
- Constant folding and propagation
- Dead code elimination
- Class hierarchy analysis
- Type-based optimizations
- Incremental optimization for fast recompilation

Sources: [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/IncOptimizer.scala:62-140](), [linker/shared/src/main/scala/org/scalajs/linker/frontend/optimizer/OptimizerCore.scala:45-187]()

#### 3.4. Refiner

The Refiner performs a second pass of dead code elimination after optimization to further reduce code size.

```mermaid
flowchart LR
    optimizedClasses["Optimized ClassDefs"] --> refiner["Refiner"]
    moduleInitializers["Module Initializers"] --> refiner
    refiner --> analyzer2["Analyzer (2nd pass)"]
    analyzer2 --> refinedClasses["Refined LinkingUnit"]
```

Key responsibilities:
- Runs the Analyzer again on the optimized code
- Removes code that became unreachable after optimization
- Ensures the IR is still valid after optimization

Sources: [linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala:30-60]()

### 4. Backend

The backend takes the refined code from the linker frontend and produces the final output (JavaScript or WebAssembly).

#### 4.1. JavaScript Backend

The JavaScript backend transforms the Scala.js IR into JavaScript code.

```mermaid
flowchart TB
    refinedClasses["Refined Classes"] --> jsBackend["JavaScript Backend"]
    jsBackend --> emitter["Emitter"]
    emitter --> jsGen["JSGen"]
    jsGen --> javascript["JavaScript Code"]
    
    subgraph "Function Emitter"
        desugar["Desugaring"]
        unnest["Unnesting Complex Constructs"]
        pushLhs["Push LHS Inside Complex RHS"]
    end
    
    emitter --> functionEmitter["FunctionEmitter"]
    functionEmitter --> desugar
    desugar --> unnest
    desugar --> pushLhs
```

Key responsibilities:
- Transforms IR trees into JavaScript AST
- Handles complex control flow constructs
- Implements proper JavaScript semantics
- Optimizes code for specific ECMAScript versions
- Supports different module formats (NoModule, CommonJS, ES modules)

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/FunctionEmitter.scala:250-332]()

#### 4.2. WebAssembly Backend (Experimental)

The WebAssembly backend transforms the Scala.js IR into WebAssembly code. This is an experimental feature of Scala.js.

```mermaid
flowchart LR
    refinedClasses["Refined Classes"] --> wasmBackend["WebAssembly Backend"]
    wasmBackend --> wasmEmitter["WasmEmitter"]
    wasmEmitter --> wasmOutput["WebAssembly Code"]
```

The WebAssembly backend can be enabled with specific configuration options:

```scala
scalaJSLinkerConfig ~= { 
  _.withExperimentalUseWebAssembly(true)
   .withModuleKind(ModuleKind.ESModule)
}
```

Node.js requires specific flags to run WebAssembly code:

```
--experimental-wasm-exnref
--experimental-wasm-imported-strings
--experimental-wasm-jspi
--turboshaft-wasm
```

Sources: [project/Build.scala:162-169](), [project/Build.scala:249-264]()

## IR Checking

Throughout the compilation pipeline, the IR can be checked for correctness at various stages. This is especially important for ensuring that optimizations don't introduce bugs.

```mermaid
flowchart TB
    irCode["IR Code"] --> irChecker["IRChecker"]
    irChecker --> classDefChecker["ClassDefChecker"]
    
    subgraph "Checking Phases"
        compiler["After Compiler"]
        baseLinker["After BaseLinker"]
        optimizer["After Optimizer"]
        refiner["After Refiner"]
    end
    
    classDefChecker --> validationResult["Validation Result"]
```

The main IR checkers:
- `ClassDefChecker`: Validates the correctness of class definitions
- `IRChecker`: Validates the entire IR, including type correctness

Sources: [linker/shared/src/main/scala/org/scalajs/linker/checker/IRChecker.scala:32-72](), [linker/shared/src/main/scala/org/scalajs/linker/checker/ClassDefChecker.scala:31-79]()

## Configuration Options

The Scala.js compilation pipeline can be configured with various options to control the output:

| Option | Description | Default |
|--------|-------------|---------|
| `ModuleKind` | Output module format (NoModule, CommonJS, ESModule) | NoModule |
| `ESFeatures` | ECMAScript features to use (ES5_1, ES2015, etc.) | ES2015 |
| `Semantics` | Semantics of certain Scala.js operations | Defaults |
| `ModuleSplitStyle` | How to split code into modules | FewestModules |
| `OptimizeOptions` | Optimization level and settings | Enabled |
| `UseWebAssembly` | Use experimental WebAssembly backend | Disabled |

Configuration can be set in build.sbt:

```scala
scalaJSLinkerConfig ~= { _.withModuleKind(ModuleKind.ESModule)
  .withESFeatures(_.withESVersion(ESVersion.ES2015))
  .withOptimizer(true)
  .withSourceMap(true)
}
```

Sources: [project/Build.scala:162-169](), [Jenkinsfile:138-148]()

## Conclusion

The Scala.js compilation pipeline transforms Scala code into JavaScript or WebAssembly through a series of phases. Each phase serves a specific purpose:

1. The Scala.js compiler plugin generates IR from Scala ASTs
2. The linker frontend (Analyzer, BaseLinker, Optimizer, Refiner) processes the IR
3. The backend (JavaScript or WebAssembly) generates the final output

This multi-phase approach allows for comprehensive optimization while maintaining type safety and correctness. The result is high-performance JavaScript or WebAssembly code that preserves the semantics of the original Scala code.

---

# Page: Compiler

# Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/main/scala/org/scalajs/nscplugin/GenJSExports.scala](compiler/src/main/scala/org/scalajs/nscplugin/GenJSExports.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSEncoding.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSEncoding.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala)
- [library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala](library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala)
- [library/src/main/scala/scala/scalajs/js/package.scala](library/src/main/scala/scala/scalajs/js/package.scala)
- [library/src/main/scala/scala/scalajs/js/special/package.scala](library/src/main/scala/scala/scalajs/js/special/package.scala)
- [library/src/main/scala/scala/scalajs/runtime/package.scala](library/src/main/scala/scala/scalajs/runtime/package.scala)
- [project/JavaLangObject.scala](project/JavaLangObject.scala)
- [project/JavalibIRCleaner.scala](project/JavalibIRCleaner.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala)

</details>



## Purpose and Scope

The Scala.js Compiler is responsible for transforming Scala Abstract Syntax Trees (ASTs) into Scala.js Intermediate Representation (IR). It operates as a Scala compiler plugin that extends the standard Scala compiler with JavaScript-specific functionality, enabling Scala code to be compiled to JavaScript or WebAssembly.

This document covers the compiler component only. For information about the next stages in the compilation pipeline, see [Linker Frontend](#2.2), [JavaScript Backend](#2.3), and [WebAssembly Backend](#2.4).

## Compiler Architecture

The Scala.js compiler operates as a plugin to the standard Scala compiler, intercepting the compilation process after the Scala AST has been created and type-checked.

```mermaid
flowchart TD
    scalaCompiler["Scala Compiler"] -->|"Typed AST"| scalaJSCompiler["Scala.js Compiler Plugin"]
    scalaJSCompiler -->|"Transformation"| IR["Scala.js IR"]
    
    subgraph "Compiler Components"
        JSPrimitives["JSPrimitives\nDefines JS-specific operations"]
        JSDefinitions["JSDefinitions\nCore JS definitions"]
        JSEncoding["JSEncoding\nSymbol name encoding"]
        GenJSExports["GenJSExports\nJS export generation"]
        PrepJSInterop["PrepJSInterop\nInterop preparation"]
        JavaLangObject["JavaLangObject\nHard-coded IR"]
    end
    
    IR --> linker["Linker"]
    
    style scalaJSCompiler fill:#f5f5f5,stroke:#333,stroke-width:2px
    style IR fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/JSEncoding.scala](), [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala](), [compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala](), [compiler/src/main/scala/org/scalajs/nscplugin/GenJSExports.scala]()

## Key Components

### JSDefinitions

Provides core definitions for Scala.js, including:
- References to JavaScript-specific classes (`js.Any`, `js.Object`, etc.)
- References to annotation classes (`@JSExport`, `@JSName`, etc.)
- Access to special JavaScript operations

```mermaid
classDiagram
    class JSDefinitionsClass {
        +JSAnyClass: Symbol
        +JSDynamicClass: Symbol
        +JSObjectClass: Symbol
        +JSExportAnnotation: Symbol
        +JSNameAnnotation: Symbol
        +Special_strictEquals: Symbol
        +Special_instanceof: Symbol
        +Special_debugger: Symbol
    }
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala]()

### JSPrimitives

Extends the standard Scala primitives with JavaScript-specific operations like:
- Dynamic object instantiation
- JavaScript array creation
- JavaScript type inspection (`typeof`)
- Special operations like `strictEquals`, `instanceof`, etc.

```mermaid
flowchart TD
    JSPrimitives --> ScalaPrimitives
    
    subgraph "JS Primitive Operations"
        DYNNEW["DYNNEW\nJS object instantiation"]
        ARR_CREATE["ARR_CREATE\nArray creation"]
        TYPEOF["TYPEOF\nJS typeof operator"]
        INSTANCEOF["INSTANCEOF\nJS instanceof operator"]
        DELETE["DELETE\nJS delete operator"]
        JS_ASYNC["JS_ASYNC\njs.async blocks"]
        JS_AWAIT["JS_AWAIT\njs.await calls"]
    end
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala]()

### JSEncoding

Handles encoding of symbol names for the Intermediate Representation:
- Encodes class, method, and field names
- Manages local name scopes
- Provides fresh name generation for local variables

```mermaid
flowchart TD
    JSEncoding -->|"encodes"| ClassSymbols["Class Symbols"]
    JSEncoding -->|"encodes"| MethodSymbols["Method Symbols"]
    JSEncoding -->|"encodes"| FieldSymbols["Field Symbols"]
    JSEncoding -->|"encodes"| LocalSymbols["Local Symbols"]
    
    ClassSymbols -->|"becomes"| ClassName["ClassName"]
    MethodSymbols -->|"becomes"| MethodName["MethodName"]
    FieldSymbols -->|"becomes"| FieldName["FieldName"]
    LocalSymbols -->|"becomes"| LocalName["LocalName"]
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/JSEncoding.scala]()

### GenJSExports

Responsible for generating exports that make Scala methods and properties accessible from JavaScript:
- Processes `@JSExport` and `@JSExportAll` annotations
- Handles method overloading resolution
- Generates export code for methods, fields, and properties

```mermaid
flowchart TD
    GenJSExports -->|"processes"| JSExportAnnotation["@JSExport\nannotations"]
    GenJSExports -->|"processes"| JSExportAllAnnotation["@JSExportAll\nannotations"]
    
    JSExportAnnotation -->|"generates"| ExportedMethods["Exported Methods"]
    JSExportAnnotation -->|"generates"| ExportedProperties["Exported Properties"]
    JSExportAllAnnotation -->|"generates"| AllPublicTerms["All Public Term Members"]
    
    ExportedMethods --> JSMethodDef["js.JSMethodDef"]
    ExportedProperties --> JSPropertyDef["js.JSPropertyDef"]
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSExports.scala](), [library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala]()

## Intermediate Representation (IR)

The Scala.js compiler transforms Scala ASTs into a custom Intermediate Representation specifically designed for the JavaScript ecosystem. This IR:

1. Represents Scala constructs in a form suitable for JavaScript or WebAssembly code generation
2. Contains specialized nodes for JavaScript interoperability
3. Enables JavaScript-specific optimizations in the next stages of compilation

### Special Case: java.lang.Object

The compiler includes a hard-coded IR for `java.lang.Object` because it requires special handling:

```mermaid
flowchart TD
    JavaLangObject["JavaLangObject"]
    -->|"hard-codes IR for"| ObjectMethods["java.lang.Object Methods"]
    
    subgraph "Object Methods"
        toString["toString()"]
        hashCode["hashCode()"]
        equals["equals()"]
        getClass["getClass()"]
        clone["clone()"]
    end
```

Sources: [project/JavaLangObject.scala]()

## JavaScript Interoperability

The compiler provides extensive JavaScript interoperability through annotations and special operations:

### Export Annotations

| Annotation | Purpose | Implementation |
|------------|---------|----------------|
| `@JSExport` | Exports a method or property to JavaScript | `GenJSExports.genMemberExport` |
| `@JSExportAll` | Exports all public term members | `GenJSExports.genMemberExports` |
| `@JSExportTopLevel` | Exports to the global scope | `GenJSExports.genTopLevelExports` |
| `@JSExportStatic` | Exports as static member | `GenJSExports.genStaticExports` |

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/GenJSExports.scala]()

### Special Operations

The compiler provides special operations that correspond to JavaScript primitives:

```mermaid
flowchart LR
    JSSpecial["js.special package"]
    -->|"provides"| SpecialOps["JavaScript Operations"]
    
    subgraph "JavaScript Special Operations"
        strictEquals["strictEquals\n(===)"]
        instanceof["instanceof"]
        delete["delete"]
        forin["forin"]
        throw["throw"]
        tryCatch["tryCatch"]
        debugger["debugger"]
    end
```

Sources: [library/src/main/scala/scala/scalajs/js/special/package.scala](), [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala]()

## Async/Await Support

The compiler provides special support for JavaScript's async/await pattern:

```mermaid
flowchart TD
    JSAsync["js.async { ... }"]
    -->|"transforms to"| JSPromise["JavaScript Promise"]
    
    JSAwait["js.await(promise)"]
    -->|"transforms to"| AwaitExpression["JavaScript await expression"]
    
    JSAsync -->|"contains"| JSAwait
    
    subgraph "Validation Rules"
        Rule1["js.await must be inside js.async"]
        Rule2["js.await cannot be in nested methods"]
        Rule3["js.await cannot be in lambdas"]
    end
```

Sources: [library/src/main/scala/scala/scalajs/js/package.scala](), [compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala]()

## Java Standard Library Processing

The compiler includes special processing for the Java standard library to make it compatible with JavaScript:

### JavalibIRCleaner

For the Java standard library components, the compiler performs additional post-processing:
- Removes all references to JS types in the Scala library
- Erases references to JS types to `java.lang.Object`
- Replaces calls to intrinsic methods with their meaning at call site

```mermaid
flowchart TD
    JavalibIRCleaner -->|"cleans"| JavaStdLib["Java Standard Library IR"]
    
    JavalibIRCleaner -->|"erases"| JSTypeRef["JS Type References"]
    JavalibIRCleaner -->|"replaces"| IntrinsicCalls["Intrinsic Method Calls"]
    JavalibIRCleaner -->|"checks"| NoScalaRef["No Scala References"]
    
    JSTypeRef -->|"becomes"| ObjectRef["java.lang.Object References"]
```

Sources: [project/JavalibIRCleaner.scala]()

## Runtime Support

The compiler interacts with several runtime support components:

```mermaid
flowchart TD
    Compiler -->|"uses"| RuntimePackage["scala.scalajs.runtime package"]
    
    subgraph "Runtime Support"
        toScalaVarArgs["toScalaVarArgs"]
        toJSVarArgs["toJSVarArgs"]
        constructorOf["constructorOf"]
        identityHashCode["identityHashCode"]
        dynamicImport["dynamicImport"]
    end
```

Sources: [library/src/main/scala/scala/scalajs/runtime/package.scala]()

## Compilation Process

The overall compilation process for Scala.js is:

```mermaid
flowchart TD
    ScalaSource["Scala Source Code"]
    -->|"Standard Scala Compiler"| TypedAST["Typed Scala AST"]
    
    TypedAST
    -->|"Scala.js Compiler Plugin"| ScalaJSIR["Scala.js IR"]
    
    ScalaJSIR
    -->|"Linker"| ProcessedIR["Processed IR"]
    
    ProcessedIR -->|"JS Backend"| JavaScript["JavaScript Code"]
    ProcessedIR -->|"WebAssembly Backend"| WebAssembly["WebAssembly Code"]
```

The Scala.js compiler plugin intercepts the Scala compilation process after type checking, transforming the typed AST into Scala.js IR. This IR is then processed by the linker before being emitted as JavaScript or WebAssembly code.

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/JSEncoding.scala](), [compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala](), [compiler/src/main/scala/org/scalajs/nscplugin/GenJSExports.scala]()

---

# Page: Linker Frontend

# Linker Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/ESFeatures.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/ESFeatures.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/StandardConfig.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/StandardConfig.scala)
- [linker-interface/shared/src/test/scala/org/scalajs/linker/interface/StandardConfigTest.scala](linker-interface/shared/src/test/scala/org/scalajs/linker/interface/StandardConfigTest.scala)
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala](linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/ClearableLinker.scala](linker/shared/src/main/scala/org/scalajs/linker/ClearableLinker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analysis.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analysis.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/InfoLoader.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/InfoLoader.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Infos.scala](linker/shared/src/main/scala/org/scalajs/linker/analyzer/Infos.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/LinkerBackendImpl.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/LinkerBackendImpl.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkingUnit.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkingUnit.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/modulesplitter/ModuleSplitter.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/modulesplitter/ModuleSplitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/CommonPhaseConfig.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/CommonPhaseConfig.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/CoreSpec.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/CoreSpec.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkedClass.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/LinkedClass.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerFrontend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerFrontend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/ModuleSet.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/ModuleSet.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerFrontend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerFrontend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerImpl.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerImpl.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/AnalyzerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/AnalyzerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/EmitterTest.scala](linker/shared/src/test/scala/org/scalajs/linker/EmitterTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/IRCheckerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/IRCheckerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/OptimizerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/OptimizerTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/testutils/LinkingUtils.scala](linker/shared/src/test/scala/org/scalajs/linker/testutils/LinkingUtils.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/testutils/TestIRBuilder.scala](linker/shared/src/test/scala/org/scalajs/linker/testutils/TestIRBuilder.scala)

</details>



The Linker Frontend is a critical phase in the Scala.js compilation pipeline that processes Intermediate Representation (IR) files generated by the Scala.js Compiler. Its primary responsibility is to analyze the code for reachability, perform optimizations, and organize the code into modules before it's sent to the Backend phase for final JavaScript or WebAssembly code generation. This document explains the components and workflow of the Linker Frontend.

For information about the JavaScript Backend specifically, see [JavaScript Backend](#2.3). For information about the WebAssembly Backend, see [WebAssembly Backend](#2.4).

## Overall Position in the Scala.js Compilation Pipeline

```mermaid
flowchart LR
    scalaCode["Scala Source Code"] --> compiler["Scala.js Compiler"]
    compiler --> IR["Intermediate Representation (IR)"]
    IR --> linkerFrontend["Linker Frontend"]
    
    subgraph "Frontend"
        linkerFrontend --> analyzer["Analyzer"]
        analyzer --> baseLinker["BaseLinker"]
        baseLinker --> optimizer["Optimizer"]
        optimizer --> refiner["Refiner"]
        refiner --> moduleSplitter["ModuleSplitter"]
    end
    
    moduleSplitter --> moduleSet["ModuleSet"]
    moduleSet --> jsBackend["JavaScript Backend"]
    moduleSet --> wasmBackend["WebAssembly Backend"]
    
    jsBackend --> jsOutput["JavaScript Output"]
    wasmBackend --> wasmOutput["WebAssembly Output"]
```

Sources: 
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:33-102](). 
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerImpl.scala:25-65]().

## Components and Responsibilities

The Linker Frontend consists of several key components that work together to transform IR files into an optimized, modularized form:

| Component | Responsibility |
| --- | --- |
| Analyzer | Determines code reachability starting from module initializers and symbol requirements |
| BaseLinker | Links reachable IR files into LinkedClasses with initial dead code elimination |
| Desugarer | Simplifies complex IR constructs into simpler ones |
| Optimizer | Performs various code optimizations (optional) |
| Refiner | Performs a second dead code elimination pass after optimization |
| ModuleSplitter | Splits the code into modules according to configured style |

Sources: 
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:33-103]().
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala:47-99]().
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala:34-113]().
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala:30-99]().

## Detailed Architecture and Workflow

```mermaid
flowchart TD
    irFiles["IR Files"] --> analyzer
    moduleInitializers["Module Initializers"] --> analyzer
    symbolRequirements["Symbol Requirements"] --> analyzer
    
    subgraph "Linker Frontend"
        analyzer["Analyzer"] --> analysis["Analysis"]
        analysis --> baseLinker["BaseLinker"]
        baseLinker --> linkingUnit1["LinkingUnit"]
        linkingUnit1 --> desugarer["Desugarer"]
        desugarer --> linkingUnit2["Desugared LinkingUnit"]
        
        subgraph "Optional"
            linkingUnit2 --> optimizer["Optimizer"]
            optimizer --> optimizedClasses["Optimized ClassDefs"]
            optimizedClasses --> refiner["Refiner"]
            refiner --> linkingUnit3["Refined LinkingUnit"]
        end
        
        linkingUnit3 --> moduleSplitter["ModuleSplitter"]
        moduleSplitter --> moduleSet["ModuleSet"]
    end
    
    moduleSet --> linkerBackend["Linker Backend"]
```

The workflow of the Linker Frontend follows these sequential steps:

1. **Analysis**: The Analyzer computes reachability starting from module initializers and symbol requirements
2. **Linking**: The BaseLinker links reachable IR files into LinkedClasses
3. **Desugaring**: The Desugarer simplifies complex IR constructs
4. **Optimization** (optional): The Optimizer performs code optimizations
5. **Refinement**: The Refiner performs another pass of dead code elimination
6. **Module Splitting**: The ModuleSplitter splits the code into modules

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:61-101]().

## Key Components

### Analyzer

The Analyzer is the first component in the Linker Frontend pipeline. It determines which parts of the code are reachable starting from module initializers and symbol requirements.

```mermaid
flowchart TD
    irFiles["IR Files"] --> infoLoader["InfoLoader"]
    infoLoader --> analyzer["Analyzer"]
    moduleInitializers["ModuleInitializers"] --> analyzer
    symbolRequirements["SymbolRequirement"] --> analyzer
    
    subgraph "Analyzer"
        direction LR
        analyzerRun["AnalyzerRun"] --> workTracker["WorkTracker"]
        analyzerRun --> classLoader["ClassLoader"]
        classLoader --> lookupClass["lookupClass()"]
        analyzerRun --> reachabilityComputation["computeReachability()"]
    end
    
    analyzer --> analysis["Analysis"]
    analysis --> classInfos["Map[ClassName, ClassInfo]"]
    analysis --> errors["List[Error]"]
    analysis --> topLevelExportInfos["Map[(ModuleID, String), TopLevelExportInfo]"]
```

The Analyzer uses the `InfoLoader` to load information about classes from IR files. It then creates an `AnalyzerRun` that computes reachability through a graph traversal starting from module initializers and symbol requirements. The analysis results are represented by the `Analysis` trait, which provides information about reachable classes, methods, and fields.

Key methods:
- `computeReachability`: Takes module initializers and symbol requirements, returns an Analysis object

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala:47-99]().
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala:101-480]() (AnalyzerRun).
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/InfoLoader.scala:32-57]().
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analysis.scala:36-337]().

### BaseLinker

The BaseLinker takes the IR files and the reachability information from the Analyzer to link the reachable IR files into LinkedClasses, performing the initial dead code elimination.

```mermaid
flowchart TD
    irInput["IR Files"] --> irLoader["FileIRLoader"]
    moduleInitializers["ModuleInitializers"] --> baseLinker["BaseLinker"]
    symbolRequirements["SymbolRequirement"] --> baseLinker
    
    subgraph "BaseLinker"
        irLoader --> analyzer["Analyzer"]
        analyzer --> analysis["Analysis"]
        analysis --> assemble["assemble()"]
        irLoader --> methodSynthesizer["MethodSynthesizer"]
        methodSynthesizer --> assemble
    end
    
    baseLinker --> linkingUnit["LinkingUnit"]
    linkingUnit --> linkedClasses["LinkedClasses"]
    linkingUnit --> linkedTopLevelExports["LinkedTopLevelExports"]
    linkingUnit --> moduleInitializersOut["ModuleInitializers"]
```

The BaseLinker uses the `Analyzer` to compute reachability and then assembles the LinkedClasses based on the analysis results. It also uses the `MethodSynthesizer` to synthesize methods that are required by the reachability analysis but not present in the original IR files.

Key methods:
- `link`: Takes IR files, module initializers, and symbol requirements, returns a LinkingUnit
- `assemble`: Takes module initializers and analysis results, returns a LinkingUnit

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/BaseLinker.scala:34-113]().
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkedClass.scala:38-94]().

### Optimizer

The Optimizer (optional) performs various optimizations on the code, such as:
- Method inlining
- Constant folding
- Dead code elimination
- Capture elimination for closures
- Tracking all global references

The Optimizer is implemented by the `IncOptimizer` class, which provides incremental optimization capabilities to avoid redundant work in subsequent runs.

Sources:
- [linker/shared/src/test/scala/org/scalajs/linker/OptimizerTest.scala:42-305]() (showing optimizer capabilities).
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:45-46]().

### Refiner

The Refiner performs another pass of dead code elimination after optimization, ensuring that only the necessary code is included in the final output.

```mermaid
flowchart TD
    classDefs["ClassDefs"] --> irLoader["ClassDefIRLoader"]
    moduleInitializers["ModuleInitializers"] --> refiner["Refiner"]
    symbolRequirements["SymbolRequirement"] --> refiner
    
    subgraph "Refiner"
        irLoader --> analyzer["Analyzer"]
        analyzer --> analysis["Analysis"]
        analysis --> assembleLinkedClasses["Assemble LinkedClasses"]
    end
    
    refiner --> linkingUnit["LinkingUnit"]
```

The Refiner uses the `Analyzer` again to recompute reachability after optimization, ensuring that all optimizations don't introduce code that refers to non-existent entities. It then assembles the LinkedClasses based on the new analysis results.

Key methods:
- `refine`: Takes ClassDefs, module initializers, and symbol requirements, returns a LinkingUnit

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/Refiner.scala:30-99]().

### ModuleSplitter

The ModuleSplitter splits the code into modules according to the configured ModuleSplitStyle. It is responsible for creating a ModuleSet from a LinkingUnit.

```mermaid
flowchart TD
    linkingUnit["LinkingUnit"] --> dependencyInfo["DependencyInfo"]
    
    subgraph "ModuleSplitter"
        dependencyInfo --> moduleAnalyzer["ModuleAnalyzer"]
        moduleAnalyzer --> moduleBuilder["ModuleBuilder"]
        moduleBuilder --> modules["Modules"]
    end
    
    modules --> moduleSet["ModuleSet"]
```

The ModuleSplitter calculates dependency information from the LinkingUnit and then uses a ModuleAnalyzer to determine how to split the code into modules. The actual splitting strategy depends on the configured ModuleSplitStyle:

- `FewestModules`: Puts all code in a single module
- `SmallestModules`: Creates many small modules
- `SmallModulesFor(packages)`: Creates small modules for specified packages and a single module for the rest

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/modulesplitter/ModuleSplitter.scala:30-63]().
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:51-56]().

## Configuration Options

The Linker Frontend can be configured using the StandardConfig class. Key configuration options include:

| Option | Description | Default Value |
| --- | --- | --- |
| moduleKind | Output module format (NoModule, CommonJSModule, ESModule) | ModuleKind.NoModule |
| moduleSplitStyle | How to split modules | ModuleSplitStyle.FewestModules |
| esFeatures | ECMAScript features to use | Default ESFeatures |
| checkIR | Whether to perform expensive checks of the IR | false |
| optimizer | Whether to use the Scala.js optimizer | true |
| semantics | Scala.js semantics | Default semantics |

The configuration is applied through the `LinkerFrontendImpl.Config` class, which is created by the `StandardLinkerFrontend` object.

Sources:
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/StandardConfig.scala:24-517]().
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:110-152]().
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerFrontend.scala:18-26]().

## Error Handling

The Linker Frontend reports errors through exceptions and the provided logger. Common errors include:

| Error | Description |
| --- | --- |
| CycleInInheritanceChain | Cycle detected in inheritance chain |
| MissingClass | Referenced class not found |
| InvalidSuperClass | Invalid super class |
| InvalidImplementedInterface | Invalid implemented interface |
| NotAModule | Trying to access a non-module as a module |
| MissingMethod | Referenced method not found |
| ConflictingDefaultMethods | Conflicting default methods |
| MultiplePublicModulesWithoutModuleSupport | Multiple public modules with ModuleKind.NoModule |

These errors are defined in the `Analysis` object and processed by the Analyzer. If the `failOnError` flag is set to true, the Analyzer will throw a `LinkingException` when errors are detected.

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analysis.scala:177-226]() (Error definitions).
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/Analyzer.scala:72-97]() (Error reporting).
- [linker/shared/src/test/scala/org/scalajs/linker/AnalyzerTest.scala:42-876]() (Tests showing various error scenarios).

## Example Implementation Flow

```mermaid
sequenceDiagram
    participant Frontend as LinkerFrontendImpl
    participant Linker as BaseLinker
    participant Analyzer
    participant Desugarer
    participant Optimizer
    participant Refiner
    participant ModuleSplitter
    
    Frontend->>Linker: link(irFiles, moduleInitializers, symbolRequirements)
    Linker->>Analyzer: computeReachability(moduleInitializers, symbolRequirements)
    Analyzer-->>Linker: Analysis
    Linker->>Linker: assemble(moduleInitializers, analysis)
    Linker-->>Frontend: LinkingUnit
    
    Frontend->>Desugarer: desugar(linkingUnit)
    Desugarer-->>Frontend: LinkingUnit
    
    alt optimizer enabled
        Frontend->>Optimizer: update(linkingUnit)
        Optimizer-->>Frontend: optimized ClassDefs
        Frontend->>Refiner: refine(classDefs, moduleInitializers, symbolRequirements)
        Refiner->>Analyzer: computeReachability(moduleInitializers, symbolRequirements)
        Analyzer-->>Refiner: Analysis
        Refiner-->>Frontend: LinkingUnit
    end
    
    Frontend->>ModuleSplitter: split(linkingUnit)
    ModuleSplitter-->>Frontend: ModuleSet
```

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkerFrontendImpl.scala:61-101]().

## Relationship with Backends

After the Linker Frontend completes its work, it passes a ModuleSet to the appropriate Backend based on configuration:

1. **JavaScript Backend**: Generates JavaScript code from the ModuleSet
2. **WebAssembly Backend**: Generates WebAssembly code from the ModuleSet

The Backend selection happens in the StandardLinker, which connects the Frontend to the appropriate Backend.

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerImpl.scala:25-65]().
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala:36-177]().
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala:44-307]().

## Performance Considerations

The Linker Frontend is designed to be incremental, meaning it can reuse results from previous runs when possible. This is particularly useful for development workflows where small changes are made frequently.

Several components maintain caches to speed up subsequent compilations:
- The Analyzer caches class information
- The Optimizer maintains a cache of previously optimized methods
- The InfoLoader caches class information

The batchMode configuration option can be set to true to disable these caches when they're not needed, such as in production builds.

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/analyzer/InfoLoader.scala:32-169]() (caching implementation).
- [linker/shared/src/main/scala/org/scalajs/linker/ClearableLinker.scala:32-75]() (batch mode handling).
- [linker/shared/src/test/scala/org/scalajs/linker/EmitterTest.scala:132-195]() (cache statistics testing).

---

# Page: JavaScript Backend

# JavaScript Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/ESFeatures.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/ESFeatures.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/StandardConfig.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/StandardConfig.scala)
- [linker-interface/shared/src/test/scala/org/scalajs/linker/interface/StandardConfigTest.scala](linker-interface/shared/src/test/scala/org/scalajs/linker/interface/StandardConfigTest.scala)
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureAstTransformer.scala](linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureAstTransformer.scala)
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala](linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/ClearableLinker.scala](linker/shared/src/main/scala/org/scalajs/linker/ClearableLinker.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/LinkerBackendImpl.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/LinkerBackendImpl.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/EmitterNames.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/EmitterNames.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/GlobalKnowledge.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/GlobalKnowledge.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/JSGen.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/JSGen.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/KnowledgeGuardian.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/KnowledgeGuardian.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/SJSGen.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/SJSGen.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarGen.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarGen.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Printers.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Printers.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Trees.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Trees.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkingUnit.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/LinkingUnit.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/frontend/modulesplitter/ModuleSplitter.scala](linker/shared/src/main/scala/org/scalajs/linker/frontend/modulesplitter/ModuleSplitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/CommonPhaseConfig.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/CommonPhaseConfig.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/CoreSpec.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/CoreSpec.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerFrontend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/LinkerFrontend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/ModuleSet.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/ModuleSet.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerFrontend.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerFrontend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerImpl.scala](linker/shared/src/main/scala/org/scalajs/linker/standard/StandardLinkerImpl.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/EmitterTest.scala](linker/shared/src/test/scala/org/scalajs/linker/EmitterTest.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/backend/javascript/PrintersTest.scala](linker/shared/src/test/scala/org/scalajs/linker/backend/javascript/PrintersTest.scala)

</details>



The JavaScript Backend is the core component of Scala.js responsible for transforming Scala.js Intermediate Representation (IR) into optimized JavaScript code. This page covers the architecture, code generation process, and optimization techniques used by the JavaScript Backend. For information about the WebAssembly alternative, see [WebAssembly Backend](#2.4).

## JavaScript Backend Architecture

The JavaScript Backend consists of several interrelated components that work together to transform IR into JavaScript. At its core is the `Emitter` class, which orchestrates the overall code generation process.

```mermaid
flowchart TB
    subgraph "JavaScript Backend Components"
        direction TB
        emitter["Emitter"]
        classEmitter["ClassEmitter"]
        coreJSLib["CoreJSLib"]
        jsGen["JSGen"]
        sjsGen["SJSGen"]
        varGen["VarGen"]
        knowledge["KnowledgeGuardian"]
        printers["Printers"]
        
        emitter --> classEmitter
        emitter --> coreJSLib
        emitter --> knowledge
        
        classEmitter --> sjsGen
        sjsGen --> jsGen
        sjsGen --> varGen
        
        backend["LinkerBackendImpl"]
        basicBackend["BasicLinkerBackend"]
        closureBackend["ClosureLinkerBackend"]
        
        backend --> basicBackend
        backend --> closureBackend
        
        basicBackend --> emitter
        closureBackend --> emitter
        
        basicBackend --> printers
        closureBackend --> closureCompiler["Closure Compiler"]
    end
```

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:37-139]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala:35-45]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala:34-60]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/JSGen.scala:26-32]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/SJSGen.scala:33-47]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala:36-42]()
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala:44-57]()

## Code Generation Pipeline

The JavaScript Backend fits into the overall Scala.js compilation pipeline. It receives the output of the Linker Frontend (a `ModuleSet`) and transforms it into JavaScript code.

```mermaid
flowchart LR
    irFiles["IR Files"] --> frontend["Linker Frontend"]
    frontend --> moduleSet["ModuleSet"]
    moduleSet --> jsBackend["JavaScript Backend"]
    
    subgraph "JavaScript Backend Pipeline"
        direction TB
        jsBackend --> emitter["Emitter"]
        
        emitter --> preObjectDefs["1. Pre-Object Definitions"]
        emitter --> classes["2. Class Definitions"]
        emitter --> postObjectDefs["3. Post-Object Definitions"]
        emitter --> fields["4. Static Fields"]
        emitter --> init["5. Static Initialization"]
        emitter --> exports["6. Top-Level Exports"]
        emitter --> moduleInit["7. Module Initializers"]
        
        subgraph "Backend Options"
            direction TB
            backend1["BasicLinkerBackend"]
            backend2["ClosureLinkerBackend"]
        end
        
        emitter --> backend1
        emitter --> backend2
        backend1 --> jsOutput1["JavaScript Output"]
        backend2 --> jsOutput2["Optimized JavaScript"]
    end
```

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:98-139]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:219-367]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala:122-157]()

## Key Components

### Emitter

The `Emitter` is the central component that coordinates the entire JavaScript code generation process. It:

1. Takes a `ModuleSet` as input and produces JavaScript code
2. Manages caching for performance optimization
3. Handles global references and name conflicts
4. Orchestrates the generation of classes, static fields, and initializers
5. Supports different module kinds (NoModule, CommonJSModule, ESModule)

```
emit(moduleSet, logger) → process modules → JSTree generation → Output
```

The Emitter uses a carefully ordered process to generate the JavaScript code, ensuring dependencies are properly resolved:

```
1. Pre-object definitions (CoreJSLib)
2. Definition of java.lang.Object
3. Post-object definitions (CoreJSLib)
4. Class definitions
5. CoreJSLib initialization
6. Static field definitions
7. Static initializers
8. Top-level exports
9. Module initializers
```

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:98-139]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:294-362]()

### ClassEmitter

The `ClassEmitter` generates JavaScript code for Scala classes, including:

1. Class constructors
2. Methods (instance and static)
3. Fields
4. Type tests and casts
5. JavaScript exports and interoperability

The ClassEmitter supports two primary code generation modes:
- ES5-style classes using constructor functions and prototypes
- ES6-style classes using the `class` keyword

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala:51-153]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala:157-204]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala:682-789]()

### CoreJSLib

The `CoreJSLib` provides the essential runtime library functions needed by Scala.js-generated code. It is organized into three main sections:

1. **Pre-Object Definitions**: Code that doesn't depend on any generated classes
   - Runtime functions (type tests, error handling, etc.)
   - Arithmetic operations
   - JavaScript interoperability helpers

2. **Post-Object Definitions**: Code that depends on `j.l.Object` being defined
   - Array classes
   - Type data structures
   - TypeData class for reflection support

3. **Initialization**: Code that needs all classes to be defined
   - Initialization of cached values
   - Linking of the type system

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala:123-157]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala:131-145]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/CoreJSLib.scala:147-156]()

### JSGen, SJSGen, and VarGen

These components provide utilities for JavaScript code generation:

- **JSGen**: Low-level JavaScript AST construction
- **SJSGen**: Scala.js-specific code generation utilities
- **VarGen**: Variable name generation and management

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/JSGen.scala:26-32]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/SJSGen.scala:33-47]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarGen.scala:38-47]()

### Knowledge Management

The `KnowledgeGuardian` maintains global knowledge about the program being compiled, tracking:

1. Class hierarchies
2. Field definitions
3. Method implementations
4. Interrelationships between classes

This information is used to make optimized code generation decisions and implement caching effectively.

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/KnowledgeGuardian.scala:31-124]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/GlobalKnowledge.scala:21-122]()

## Backend Implementations

### BasicLinkerBackend

The `BasicLinkerBackend` is a straightforward implementation that emits JavaScript code without advanced optimizations. It features:

- Fast compilation speed
- Source map support
- Incremental compilation (only rewriting changed modules)
- Support for all module kinds (NoModule, CommonJSModule, ESModule)

This backend is ideal for development and debugging.

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala:36-42]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala:95-169]()

### ClosureLinkerBackend

The `ClosureLinkerBackend` uses Google's Closure Compiler to perform advanced JavaScript optimizations. It:

- Produces highly optimized and minified code
- Applies dead code elimination and property renaming
- Has some restrictions (no ESModule output, no BigInt for Longs)
- Generates specially crafted externs to prevent name collisions

This backend is intended for production builds to maximize performance and minimize code size.

Sources:
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala:44-57]()
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureLinkerBackend.scala:151-204]()
- [linker/jvm/src/main/scala/org/scalajs/linker/backend/closure/ClosureAstTransformer.scala:32-38]()

## Code Generation Process

```mermaid
sequenceDiagram
    participant LinkerFrontend as "Linker Frontend"
    participant Emitter as "Emitter"
    participant ClassEmitter as "ClassEmitter"
    participant CoreJSLib as "CoreJSLib"
    participant PrintedOutput as "JS Output"
    
    LinkerFrontend->>Emitter: ModuleSet
    Emitter->>CoreJSLib: Build pre-object definitions
    CoreJSLib->>Emitter: Pre-object JS trees
    
    loop For each class
        Emitter->>ClassEmitter: Generate class code
        ClassEmitter->>Emitter: Class trees
    end
    
    Emitter->>CoreJSLib: Build post-object definitions
    CoreJSLib->>Emitter: Post-object JS trees
    
    Emitter->>Emitter: Generate static fields
    Emitter->>Emitter: Generate static initializers
    Emitter->>Emitter: Generate top-level exports
    Emitter->>Emitter: Generate module initializers
    
    Emitter->>PrintedOutput: Emit JavaScript code
```

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:98-139]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:219-368]()

## Configuration Options

The JavaScript Backend can be configured through `StandardConfig` with multiple options:

| Option | Description | Impact |
|--------|-------------|--------|
| `moduleKind` | NoModule, CommonJSModule, ESModule | Determines module wrapping format |
| `esFeatures` | ES version and features to use | Controls use of modern JS features |
| `minify` | Whether to apply minification | Reduces code size at cost of readability |
| `sourceMap` | Whether to generate source maps | Aids debugging at cost of file size |
| `closureCompiler` | Whether to use Closure Compiler | Enables advanced optimization |

Sources:
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/StandardConfig.scala:24-64]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/JSGen.scala:45-69]()

### Module Kinds

The JavaScript Backend supports three module kinds:

1. **NoModule**: A single self-contained file, wrapped in an IIFE
2. **CommonJSModule**: Uses `require()` and `module.exports` for Node.js/CommonJS
3. **ESModule**: Uses `import` and `export` statements for ES6 modules

```javascript
// NoModule example
(function() {
  // All code here
}).call(this);

// CommonJSModule example
var dep = require("dependency");
module.exports = { exportedFunction: function() {...} };

// ESModule example
import * as dep from "dependency";
export function exportedFunction() {...}
```

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:101-124]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarGen.scala:364-393]()

### ECMAScript Features

The `ESFeatures` configuration controls which JavaScript language features are used in the generated code:

- **ES5_1**: Legacy compatibility mode
- **ES2015+**: Modern JavaScript with classes, arrow functions, etc.
- Feature flags like `useECMAScript2015Semantics`, `avoidClasses`, etc.

These features affect how classes, methods, and variables are generated.

Sources:
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/ESFeatures.scala:17-27]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/JSGen.scala:31-58]()

## JavaScript Code Generation Examples

The table below shows examples of how different Scala.js constructs are translated to JavaScript:

| Scala.js Construct | JavaScript Output (ES5) | JavaScript Output (ES6) |
|--------------------|------------------------|------------------------|
| Class definition | `function $c_MyClass() {...}` | `class $c_MyClass {...}` |
| Instance method | `$c_MyClass.prototype.method = function() {...}` | `method() {...}` |
| Static method | `$c_MyClass.staticMethod = function() {...}` | `static staticMethod() {...}` |
| Field access | `this.field` | `this.field` |
| Constructor | `function() { $c_Object.call(this); this.field = null; }` | `constructor() { super(); this.field = null; }` |

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala:157-222]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/ClassEmitter.scala:484-551]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Printers.scala:439-626]()

## Printing JavaScript

The final step in the JavaScript Backend is printing the JavaScript AST to text. This is handled by the `Printers` subsystem, which:

1. Converts the JavaScript AST to text
2. Handles proper indentation and formatting
3. Generates source maps (if enabled)
4. Implements minification (if enabled)

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Printers.scala:33-79]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/javascript/Printers.scala:122-185]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/BasicLinkerBackend.scala:103-115]()

## Performance Optimizations

The JavaScript Backend includes several performance optimizations:

1. **Caching**: Extensive caching of generated code to avoid regenerating unchanged classes and methods
2. **Global Reference Tracking**: Carefully manages global references to avoid name collisions
3. **Method Specialization**: Generates optimized code for common operations
4. **Global Knowledge**: Uses global program knowledge to make optimized code generation decisions

These optimizations make the JavaScript Backend both efficient at compile time and capable of generating high-performance JavaScript code.

Sources:
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:77-91]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/Emitter.scala:819-971]()
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/KnowledgeGuardian.scala:31-124]()

---

# Page: WebAssembly Backend

# WebAssembly Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linker/shared/src/main/scala/org/scalajs/linker/backend/WebAssemblyLinkerBackend.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/WebAssemblyLinkerBackend.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/ClassEmitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/ClassEmitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/CoreWasmLib.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/CoreWasmLib.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/EmbeddedConstants.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/EmbeddedConstants.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Emitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Emitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/FunctionEmitter.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/FunctionEmitter.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/LoaderContent.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/LoaderContent.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Preprocessor.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Preprocessor.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/README.md](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/README.md)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/SWasmGen.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/SWasmGen.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/SpecialNames.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/SpecialNames.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/StringPool.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/StringPool.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/TypeTransformer.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/TypeTransformer.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/VarGen.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/VarGen.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmContext.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmContext.scala)

</details>



This page documents the WebAssembly backend for Scala.js, which compiles Scala.js Intermediate Representation (IR) to WebAssembly instead of JavaScript. The WebAssembly backend is an experimental alternative to the JavaScript backend (described in [JavaScript Backend](#2.3)) that aims to provide potentially better performance for Scala.js applications by leveraging the efficiency of WebAssembly.

## Architecture Overview

The WebAssembly backend integrates into the Scala.js compilation pipeline as an alternative backend that processes the IR produced by the Scala.js compiler. It operates as part of the linker stage, after the frontend has analyzed and optimized the code.

```mermaid
flowchart TD
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;

    IR[Intermediate Representation] --> linker["Scala.js Linker"]
    linker --> backends["Linker Backends"]
    
    subgraph "Backends"
        backends --> jsBackend["JavaScript Backend"]
        backends --> wasmBackend["WebAssembly Backend"]
        
        wasmBackend --> emitter["Emitter"]
        emitter --> moduleBuilder["ModuleBuilder"]
        moduleBuilder --> wasmModule["WebAssembly Module"]
        
        emitter --> jsContent["JavaScript Support Files"]
    end
    
    wasmModule --> output["WebAssembly Binary (.wasm)"]
    jsContent --> jsLoader["JavaScript Loader (.js)"]
    
    class wasmBackend,emitter primary;
```

**Diagram: WebAssembly Backend Architecture**

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/WebAssemblyLinkerBackend.scala:32-164](), [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Emitter.scala:1-469]()

The entry point for the WebAssembly backend is the `WebAssemblyLinkerBackend` class, which implements the `LinkerBackendImpl` interface. The `Emitter` class is responsible for generating the WebAssembly module and the necessary JavaScript support code.

## WebAssembly Features and Requirements

The WebAssembly backend relies on several WebAssembly features that may not be available in all browsers or JavaScript runtimes:

```mermaid
flowchart LR
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;

    wasm["WebAssembly Core"]
    
    gc["GC Extension"] --> wasm
    exceptions["Exception Handling"] --> wasm
    strings["JS String Builtins"] --> wasm
    
    wasm --> jsembedding["JavaScript Embedding"]
    
    class gc,exceptions,strings primary;
```

**Diagram: WebAssembly Feature Dependencies**

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/README.md:10-18]()

1. **GC Extension**: Used for memory management and object model implementation
2. **Exception Handling Proposal**: Used for implementing Scala exception handling
3. **JS String Builtins Proposal**: Used for efficiently working with JavaScript strings (can fall back to polyfills)

Unlike typical WebAssembly modules, the Scala.js WebAssembly backend does not use linear memory at all. All heap values are allocated as GC data structures.

## Compilation Process

The WebAssembly backend compiles Scala.js IR to WebAssembly through a series of transformations:

```mermaid
flowchart TD
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;
    
    scalajs["Scala.js IR"] --> preprocessor["Preprocessor"]
    preprocessor --> context["WasmContext"]
    
    context --> coreLib["CoreWasmLib.genPreClasses()"]
    coreLib --> classEmitter["ClassEmitter.genClassDef()"]
    classEmitter --> topLevelExports["ClassEmitter.genTopLevelExport()"]
    topLevelExports --> postClasses["CoreWasmLib.genPostClasses()"]
    
    postClasses --> startFn["Generate Start Function"]
    startFn --> stringPool["StringPool.genPool()"]
    
    stringPool --> wasmModule["WebAssembly Module"]
    
    context --> funcEmitter["FunctionEmitter"]
    
    class preprocessor,classEmitter,funcEmitter primary;
```

**Diagram: WebAssembly Compilation Process**

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Emitter.scala:59-111](), [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Preprocessor.scala:1-338]()

1. **Preprocessing**: The `Preprocessor` analyzes the input classes to collect information about virtual method calls, interface method calls, and other elements needed for code generation.

2. **Core Library Generation**: The `CoreWasmLib` generates the core types and functions needed by the Scala.js runtime.

3. **Class Emission**: The `ClassEmitter` generates WebAssembly code for each class, including:
   - Structure types for class instances
   - vtables for virtual method dispatch
   - itables for interface method dispatch
   - Type metadata

4. **Function Emission**: The `FunctionEmitter` generates WebAssembly code for each method, implementing the method bodies.

5. **String Pool Generation**: The `StringPool` manages string constants and generates the necessary imports for them.

6. **Module Generation**: All the generated code is combined into a WebAssembly module.

## Type System

One of the key aspects of the WebAssembly backend is the mapping between Scala.js types and WebAssembly types. The `TypeTransformer` component is responsible for this mapping.

| Scala.js Type | WebAssembly Type | Comments |
|---------------|------------------|----------|
| `void` | no type | No value on the stack |
| `boolean` | `i32` | 0 for `false`, 1 for `true` |
| `byte`, `short` | `i32` | Sign-extended value |
| `char` | `i32` | Zero-extended value |
| `int` | `i32` | |
| `long` | `i64` | |
| `float` | `f32` | |
| `double` | `f64` | |
| `string` | `(ref extern)` | JavaScript string |
| Scala class `C` | `(ref null $c.C)` | Reference to class instance |
| Scala interface `I` | `(ref null $c.jl.Object)` | Reference to Object type |
| Array type | `(ref null $Array)` | Reference to array instance |
| `any` | `(ref null any)` | Reference to any value |

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/TypeTransformer.scala:1-148](), [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/README.md:34-74]()

The type transformation preserves subtyping relations in most cases, but there are special cases for `void`, primitives, and specific type casts.

## Object Model

The WebAssembly backend uses a sophisticated object model to represent Scala classes and interfaces:

```mermaid
flowchart TB
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;

    subgraph "Class Instance Structure"
        instance["Class Instance (struct)"]
        instance --> vtable["vtable (ref)"]
        instance --> field1["field1 (type1)"]
        instance --> field2["field2 (type2)"]
        instance --> fieldN["fieldN (typeN)"]
    end
    
    subgraph "VTable Structure"
        vtable --> typeData["typeData (fields)"]
        vtable --> itableSlots["itable Slots (refs)"]
        vtable --> methodRefs["Method References (funcrefs)"]
    end
    
    subgraph "ITable Structure"
        itableSlots --> itable1["Interface1 Table"]
        itableSlots --> itable2["Interface2 Table"]
        itable1 --> ifmethod1["Interface Method1 Ref"]
        itable1 --> ifmethod2["Interface Method2 Ref"]
    end
    
    class instance,vtable,itableSlots primary;
```

**Diagram: WebAssembly Object Model**

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/ClassEmitter.scala:1-343](), [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/README.md:76-317]()

1. **Class Instances**: Represented as WebAssembly structs with fields for:
   - A reference to the vtable
   - All instance fields of the class and its ancestors

2. **VTables**: Contain:
   - Type metadata (class name, kind, etc.)
   - Slots for interface tables
   - Function references for virtual methods

3. **ITables**: Used for interface method dispatch, containing function references for interface methods.

4. **Type Data**: Contains metadata about classes and is used for reflection and type tests.

The object model supports:
- Class inheritance (via struct subtyping)
- Virtual method dispatch (via vtable lookup)
- Interface method dispatch (via itable lookup)
- Type tests and casts

## Function Emission

The `FunctionEmitter` is responsible for translating Scala.js method bodies to WebAssembly instructions:

```mermaid
flowchart TD
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;

    tree["Scala.js IR Tree"] --> genTree["FunctionEmitter.genTree()"]
    
    genTree --> literals["genLiteral()"]
    genTree --> operators["genUnaryOp(), genBinaryOp()"]
    genTree --> varRefs["genVarRef()"]
    genTree --> methods["genApply(), genApplyStatic()"]
    genTree --> control["genIf(), genWhile(), etc."]
    genTree --> objects["genNew(), genSelect()"]
    
    methods --> dispatch["genTableDispatch()"]
    dispatch --> checks["genNPE(), genBoundsCheck()"]
    
    genTree --> wasmInstrs["WebAssembly Instructions"]
    
    class genTree,dispatch primary;
```

**Diagram: Function Emission Process**

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/FunctionEmitter.scala:1-343]()

The function emitter:
1. Translates Scala.js expressions to WebAssembly instructions
2. Handles method dispatch (virtual, static, interface)
3. Implements null checks, array bounds checks, and other runtime checks
4. Handles exception handling
5. Manages local variables and stack values

## JavaScript Integration

The WebAssembly backend requires JavaScript support code to run, which is provided in the form of:

1. **Loader Module**: A JavaScript module that loads and instantiates the WebAssembly module
2. **JS Support Functions**: Helper functions for JavaScript interoperability

```mermaid
flowchart TD
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;

    scalaCode["Scala Code"] --> wasmModule["WebAssembly Module (.wasm)"]
    
    jsLoader["JavaScript Loader"] --> import["ES Module Import"]
    import --> fetchWasm["Fetch WebAssembly File"]
    fetchWasm --> instantiate["WebAssembly.instantiate()"]
    instantiate --> helperImports["Register Helper Functions"]
    
    wasmModule --> instantiate
    
    helperImports --> helpers["JavaScript Helper Functions"]
    helpers --> boxingFuncs["Boxing/Unboxing Functions"]
    helpers --> stringFuncs["String Operations"]
    helpers --> jsFuncs["JS Interop Functions"]
    
    class jsLoader,helperImports primary;
```

**Diagram: JavaScript Integration**

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/LoaderContent.scala:1-224](), [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Emitter.scala:259-337]()

The JavaScript code:
1. Loads the WebAssembly module
2. Provides helper functions that are imported by the WebAssembly module
3. Handles JavaScript interoperability
4. Manages top-level exports from the Scala.js program

## Core WebAssembly Library

The `CoreWasmLib` provides essential functionality for the Scala.js runtime:

| Component | Purpose |
|-----------|---------|
| Type Definitions | Define types for classes, arrays, and functions |
| Helper Functions | Implement common operations like string conversion, type tests, etc. |
| Exception Handling | Implement throw and catch functionality |
| Reflection Support | Functions for reflection and type introspection |
| Array Operations | Functions for array access and manipulation |
| Boxing/Unboxing | Handle conversion between primitives and objects |

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/CoreWasmLib.scala:1-340]()

The core library is essential for implementing the Scala.js semantics in WebAssembly and bridging the gap between the two type systems.

## Limitations and Status

The WebAssembly backend is experimental and has several limitations:

1. It requires cutting-edge WebAssembly features that may not be available in all environments.
2. It supports only ES modules, not CommonJS or other module systems.
3. It currently supports only single-module compilation.
4. Performance may vary depending on the WebAssembly implementation in the browser.

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/WebAssemblyLinkerBackend.scala:32-46]()

## Implementation Details

### String Handling

The backend uses two approaches for string handling:

1. **JS String Builtins**: When available, uses the WebAssembly JS string builtins proposal
2. **WTF-16 Strings**: For strings that cannot use the JS string builtins

The `StringPool` manages string constants and generates the necessary imports:

```kotlin
// Example of how strings are handled
string literal -> StringPool.getConstantStringInstr() -> Import from JS environment
```

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/StringPool.scala:1-99]()

### Type Data and Reflection

Each class has associated type data containing:
- Class name and kind
- Information about ancestors
- Array component type (for arrays)
- Special instance types (for JS interop)
- References to method implementations

This type data is used for reflection, type tests, and other runtime operations.

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/VarGen.scala:222-334]()

### Preprocessor

The preprocessor analyzes the input classes to collect information needed for code generation:

1. Static field mirrors for top-level exports
2. Special instance types for hijacked classes
3. Abstract method calls to determine vtable and itable entries
4. Interface tables assignments

This information is used to generate efficient code for method dispatch and type tests.

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/Preprocessor.scala:28-111]()

## Conclusion

The WebAssembly backend offers an alternative compilation path for Scala.js programs that leverages WebAssembly for potentially better performance. It implements the complete Scala.js semantics, including class inheritance, virtual method dispatch, and JavaScript interoperability.

While still experimental, it demonstrates the flexibility of the Scala.js architecture and the potential for improving Scala.js performance through WebAssembly.

---

# Page: JavaScript Interoperability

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

# Page: JS Export Annotations

# JS Export Annotations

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



This page explains the annotations used in Scala.js to expose Scala code to JavaScript. These annotations allow JavaScript code to access methods, properties, classes, and objects written in Scala. For information about accessing JavaScript code from Scala, see [JS Import Annotations](#3.2).

## Overview

JS Export annotations provide a mechanism for exposing Scala code to JavaScript, allowing seamless interoperability between the two languages. There are four primary export annotations:

```mermaid
flowchart LR
    A["@JSExport"] --> B["Export members so they can be\ncalled from JavaScript"]
    C["@JSExportAll"] --> D["Export all public members\nof a class/object"]
    E["@JSExportTopLevel"] --> F["Export to JavaScript\nglobal scope"]
    G["@JSExportStatic"] --> H["Export as static member\nof companion class"]
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:131-232](), [library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala]()

## Export Annotations Processing Flow

The Scala.js compiler processes these annotations during compilation to generate the appropriate JavaScript code:

```mermaid
flowchart TD
    A["Scala Code with\nJSExport Annotations"] --> B["PrepJSInterop Plugin"]
    B --> C{"Export Destination?"}
    C -- "Normal" --> D["Generate Exporter\nMethods"]
    C -- "TopLevel" --> E["Register TopLevel\nExports"]
    C -- "Static" --> F["Register Static\nExports"]
    D --> G["Add to Class Template"]
    E --> H["Process in Backend"]
    F --> H
    H --> I["JavaScript\nOutput"]
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:62-104](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:328-331]()

## Basic Export Annotations

### @JSExport

The `@JSExport` annotation marks a method, field, or class to be accessible from JavaScript code:

```scala
class Foo {
  @JSExport
  def bar(): Int = 42  // Can be called as foo.bar() from JS
  
  @JSExport("theAnswer")
  def baz(): Int = 42  // Can be called as foo.theAnswer() from JS
}
```

You can specify an explicit name for the exported member by providing a string argument to the annotation.

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:30-57]()

### @JSExportAll

The `@JSExportAll` annotation exports all public term members of a class or object:

```scala
@JSExportAll
class Foo {
  def bar(): Int = 42    // Exported
  val baz: String = "hello"  // Exported
  private def qux(): Unit = {}  // Not exported (private)
}
```

This is equivalent to putting `@JSExport` on every public term member.

Sources: [library/src/main/scala/scala/scalajs/js/annotation/JSExportAll.scala:15-25](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:153-166]()

### @JSExportTopLevel

The `@JSExportTopLevel` annotation exports members to the JavaScript global scope:

```scala
object Math {
  @JSExportTopLevel("square")
  def square(x: Int): Int = x * x
}
// Can be called as square(4) from JS
```

This annotation requires an explicit name and must be used on static members (in objects).

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:211-302]()

### @JSExportStatic

The `@JSExportStatic` annotation exports members of a Scala object as static members of its companion JavaScript class:

```scala
class Foo extends js.Object
object Foo {
  @JSExportStatic
  def create(): Foo = new Foo()
}
// Can be called as Foo.create() from JS
```

This annotation must be used on members of an object that has a non-native JS companion class.

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:304-314]()

## Exporting Different Types of Members

Different Scala members are exported to JavaScript in specific ways:

```mermaid
flowchart LR
    subgraph "Scala"
        A["Methods"] 
        B["Properties\n(val/var)"]
        C["Classes"]
        D["Objects"]
        E["Nested Classes\nand Objects"]
    end
    
    subgraph "JavaScript"
        A1["Methods"]
        B1["Properties"]
        C1["Constructor\nFunctions"]
        D1["Objects"]
        E1["Nested\nConstructors"]
    end
    
    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala]()

### Exporting Methods

Methods are exported as JavaScript methods or properties, depending on their signature:

```scala
class Foo {
  @JSExport
  def bar(): Int = 42  // Exported as foo.bar()
  
  @JSExport
  def double(x: Int): Int = x*2  // Exported as foo.double(3)
  
  @JSExport
  def +(x: Int): Int = x  // Not allowed without @JSName
}
```

Methods with special names (like operators) require an explicit `@JSName` annotation.

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:30-57](), [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala:207-246]()

### Exporting Properties

Fields (vals and vars) and property-like methods are exported as JavaScript properties:

```scala
class Foo {
  @JSExport
  val answer: Int = 42  // Exported as foo.answer (read-only)
  
  @JSExport
  var x: Int = 3  // Exported as foo.x (read/write)
  
  private var myY: String = "hello"
  @JSExport
  def y: String = myY + " get"  // Getter
  @JSExport
  def y_=(v: String): Unit = myY = v + " set"  // Setter
  // Exported as property foo.y with getter/setter
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:417-473]()

### Exporting Classes and Objects

Classes and objects can be exported using `@JSExportTopLevel`:

```scala
@JSExportTopLevel("MyClass")
class MyClass {
  @JSExport
  def foo(): Int = 42
}
// Can be instantiated as new MyClass() from JS

@JSExportTopLevel("MyObject")
object MyObject {
  @JSExport
  def bar(): Int = 42
}
// Can be accessed as MyObject.bar() from JS
```

Direct use of `@JSExport` on top-level classes and objects is not allowed - use `@JSExportTopLevel` instead.

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala:114-149]()

### Exporting Nested Classes and Objects

Nested classes and objects can be exported with `@JSExport`:

```scala
class A(x: Int) {
  @JSExport
  class Nested(y: Int) {
    @JSExport
    def witness = x + y
  }
  
  @JSExport
  object obj {
    @JSExport
    def witness = x + 1
  }
}
// Can be accessed as new a.Nested(3) and a.obj from JS
```

Each instance of the outer class has its own exported nested classes and objects.

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:110-414]()

## Advanced Features

### Handling Overloaded Methods

Scala.js supports exporting overloaded methods:

```scala
class Foo {
  @JSExport("foobar")
  def foo(): Int = 42
  @JSExport("foobar")
  def bar(x: Int): Int = x*2
}
// Can be called as foo.foobar() and foo.foobar(3) from JS
```

Overloaded methods must be distinguishable after erasure.

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:626-638](), [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala:194-296]()

### Default Parameters and Varargs

Exported methods can have default parameters and varargs:

```scala
class A {
  @JSExport
  def foo(x: Int = 1): Int = x
  
  @JSExport
  def bar(args: String*): String = args.mkString("|")
}
// Can be called as a.foo(), a.foo(5), a.bar(), a.bar("a", "b", "c")
```

Default parameters are optional in JavaScript calls, and varargs parameters accept any number of arguments.

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala:785-987]()

## Restrictions and Rules

Several important rules apply to JS exports:

1. **No exports on traits**:
   ```scala
   @JSExport  // Error: cannot export a trait
   trait Test
   ```

2. **No exports with double underscores in names**:
   ```scala
   @JSExport("__name")  // Error: exported name cannot have double underscore
   def foo = 1
   ```

3. **No exports on local definitions**:
   ```scala
   def method = {
     @JSExport  // Error: cannot export local definition
     def foo = 1
   }
   ```

4. **No exports on abstract classes**:
   ```scala
   @JSExport  // Error: cannot export abstract class
   abstract class A
   ```

5. **Must use @JSExportTopLevel for top-level exports**:
   ```scala
   @JSExport  // Error: must use @JSExportTopLevel instead
   class A
   ```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala:112-595]()

## Implementation Details

Internally, the Scala.js compiler processes export annotations in several steps:

1. In the `PrepJSInterop` phase, the compiler collects all export annotations.
2. For each annotated symbol, it determines the export destination (normal, top-level, or static).
3. It validates the exports according to the rules.
4. For normal exports, it generates exporter methods that are added to the class template.
5. For top-level and static exports, it registers them for processing in the backend.

The generated JavaScript code makes the exported members accessible according to their export type.

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala:27-104](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:14-37]()

## Summary

JS Export annotations provide a powerful way to expose Scala code to JavaScript. By using these annotations appropriately, you can create Scala.js libraries that are easily consumable from JavaScript code, enabling seamless interoperability between the two languages.

---

# Page: JS Import Annotations

# JS Import Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/main/scala/org/scalajs/nscplugin/CompatComponent.scala](compiler/src/main/scala/org/scalajs/nscplugin/CompatComponent.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSGlobalAddons.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSGlobalAddons.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala](compiler/src/main/scala/org/scalajs/nscplugin/JSPrimitives.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala](compiler/src/main/scala/org/scalajs/nscplugin/PrepJSExports.scala)
- [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala](compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSAsyncAwaitTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSExportTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/NonNativeJSTypeTest.scala)
- [compiler/src/test/scala/org/scalajs/nscplugin/test/StaticForwardersWarningsTopLevelOnlyTest.scala](compiler/src/test/scala/org/scalajs/nscplugin/test/StaticForwardersWarningsTopLevelOnlyTest.scala)
- [library/src/main/scala/scala/scalajs/js/package.scala](library/src/main/scala/scala/scalajs/js/package.scala)
- [library/src/main/scala/scala/scalajs/js/special/package.scala](library/src/main/scala/scala/scalajs/js/special/package.scala)
- [library/src/main/scala/scala/scalajs/runtime/package.scala](library/src/main/scala/scala/scalajs/runtime/package.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/ExportsTest.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/JSNativeInPackage.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/JSNativeInPackage.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/jsinterop/SpecialTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/compiler/RegressionTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/compiler/RegressionTest.scala)

</details>



This page documents the JS Import annotation system in Scala.js, which enables accessing JavaScript code and libraries from Scala code. These annotations allow you to define native JavaScript interfaces for use in your Scala.js applications. For information about exporting Scala methods to JavaScript, see [JS Export Annotations](#3.1).

## Overview

JS Import annotations provide a type-safe way to access JavaScript code from Scala.js. They are part of Scala.js's JavaScript interoperability system and work in conjunction with the `@js.native` annotation.

```mermaid
flowchart TD
    subgraph "JavaScript Interoperability System"
        JSImport["@JSImport"] --> JavaScript["JavaScript Modules"]
        JSGlobal["@JSGlobal"] --> GlobalVars["Global JavaScript Variables"]
        JSGlobalScope["@JSGlobalScope"] --> GlobalObj["Global JavaScript Scope"]
        
        JavaScript --> ScalaCode["Scala.js Code"]
        GlobalVars --> ScalaCode
        GlobalObj --> ScalaCode
    end
```

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:162-169](), [library/src/main/scala/scala/scalajs/js/package.scala:116-142]()

## Types of JS Import Annotations

Scala.js provides three main annotations for importing JavaScript code:

| Annotation | Purpose | Use When |
|------------|---------|----------|
| `@JSImport` | Import from JavaScript modules | Using modular JS libraries (ES modules, CommonJS) |
| `@JSGlobal` | Access global JavaScript variables | Using globally available JS objects |
| `@JSGlobalScope` | Access the JavaScript global scope | Accessing multiple global variables |

Each of these annotations must be used in conjunction with `@js.native` to indicate that the implementation comes from JavaScript.

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala:73-76](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:163-169]()

### @JSImport

The `@JSImport` annotation imports values from JavaScript modules. It has two required parameters:
- The module name (a string literal)
- The import name within the module

It also has an optional parameter:
- `globalFallback`: A global fallback name to use when the module system is not available

```mermaid
classDiagram
    class JSImport {
        +String moduleName
        +String importName
        +String globalFallback (optional)
    }
    
    class ScalaInterface {
        <<js.native>>
    }
    
    JSImport --> ScalaInterface : "annotates"
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:267-269](), [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:329-351]()

#### @JSImport Usage Examples

**Importing a Namespace**:

```scala
@js.native
@JSImport("lodash", JSImport.Namespace)
object Lodash extends js.Object {
  def map[A, B](array: js.Array[A], iteratee: js.Function1[A, B]): js.Array[B] = js.native
}
```

**Importing a Named Export**:

```scala
@js.native
@JSImport("react", "Component")
class ReactComponent extends js.Object
```

**With Global Fallback**:

```scala
@js.native
@JSImport("jquery", JSImport.Namespace, globalFallback = "jQuery")
object jQuery extends js.Object
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:343-351](), [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:407-415]()

### @JSGlobal

The `@JSGlobal` annotation accesses global JavaScript variables. It can be used without parameters (using the name of the annotated definition) or with a string parameter for a different name.

```scala
// Using the same name as in JavaScript
@js.native
@JSGlobal
object console extends js.Object {
  def log(message: String): Unit = js.native
}

// Using a different name
@js.native
@JSGlobal("window.document")
object doc extends js.Object
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:183-221](), [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:367-393]()

### @JSGlobalScope

The `@JSGlobalScope` annotation accesses the global JavaScript scope itself. This is particularly useful for accessing multiple global variables and functions.

```scala
@js.native
@JSGlobalScope
object global extends js.Object {
  val document: Document = js.native
  def parseInt(s: String): Int = js.native
}
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSGlobalScopeTest.scala:28-66](), [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:376-393]()

## Implementation Details

The JS Import annotations are processed by the Scala.js compiler through several components:

```mermaid
flowchart TD
    ScalaSource["Scala Source Code"] --> ScalaCompiler["Scala Compiler"]
    ScalaCompiler --> PrepJSInterop["PrepJSInterop Phase"]
    PrepJSInterop --> JSNativeLoadSpec["Generate JS Native Load Spec"]
    JSNativeLoadSpec --> IRGeneration["IR Generation"]
    IRGeneration --> JSCode["JavaScript Code"]
    
    subgraph "JSImport Processing"
        PrepJSInterop
        JSNativeLoadSpec
    end
```

The `PrepJSInterop` phase specifically checks:
1. JS Import annotations are only used on `@js.native` members
2. The annotations have correct parameters
3. The correct JavaScript load specification is generated

Sources: [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:157-169](), [compiler/src/main/scala/org/scalajs/nscplugin/JSGlobalAddons.scala:95-101]()

## Best Practices and Limitations

### Best Practices

1. **Use the most specific annotation** for your use case:
   - `@JSImport` for modular JavaScript code
   - `@JSGlobal` for simple global variables
   - `@JSGlobalScope` for accessing multiple global variables

2. **Provide type definitions** that match the JavaScript API you're importing.

3. **Use `globalFallback`** with `@JSImport` when your code might run in environments where the module system is unavailable.

### Limitations

1. **Only for Native JS**: These annotations can only be used with `@js.native` definitions.

2. **Compile-time constants**: The annotation arguments must be compile-time constants.

3. **Type safety**: While the annotations provide a type-safe interface, the actual JavaScript code might not match the declared types at runtime.

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:261-324](), [compiler/src/main/scala/org/scalajs/nscplugin/PrepJSInterop.scala:163-169]()

## Integration with JavaScript Ecosystem

JS Import annotations integrate with different JavaScript environments:

```mermaid
flowchart LR
    subgraph "Scala.js Module Import System"
        JSImport["@JSImport"]
        JSGlobal["@JSGlobal"]
        JSGlobalScope["@JSGlobalScope"]
    end
    
    subgraph "JavaScript Ecosystem"
        ESModules["ES Modules"]
        CommonJS["CommonJS (Node.js)"]
        GlobalVars["Browser Globals"]
    end
    
    JSImport --> ESModules
    JSImport --> CommonJS
    JSGlobal --> GlobalVars
    JSGlobalScope --> GlobalVars
```

Sources: [compiler/src/test/scala/org/scalajs/nscplugin/test/JSInteropTest.scala:267-269](), [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:367-418]()

## Practical Examples

### Example 1: Importing from NPM Modules

```scala
// Import React
@js.native
@JSImport("react", JSImport.Default)
object React extends js.Object {
  def createElement(tag: js.Any, props: js.Object, children: js.Any*): js.Object = js.native
}

// Import a named export
@js.native
@JSImport("react", "Component")
class Component extends js.Object
```

### Example 2: Accessing Browser APIs

```scala
// Access the document global variable
@js.native
@JSGlobal
object document extends js.Object {
  def getElementById(id: String): js.Object = js.native
}

// Access multiple globals through the global scope
@js.native
@JSGlobalScope
object global extends js.Object {
  val console: Console = js.native
  val localStorage: Storage = js.native
}
```

Sources: [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:140-146](), [test-suite/js/src/test/scala/org/scalajs/testsuite/compiler/InteroperabilityTest.scala:367-393]()

## Related JS Interoperability Features

JS Import annotations are part of a larger JavaScript interoperability ecosystem in Scala.js:

- **JS Export annotations** (`@JSExport`, `@JSExportTopLevel`) expose Scala functions to JavaScript ([JS Export Annotations](#3.1))
- **JS Name annotation** (`@JSName`) customizes JavaScript property and method names
- **JavaScript special operations** (`js.special.in`, `js.special.instanceof`, etc.) access JavaScript-specific functionality

Together, these features provide comprehensive interoperability between Scala.js and JavaScript.

Sources: [library/src/main/scala/scala/scalajs/js/special/package.scala:30-196](), [compiler/src/main/scala/org/scalajs/nscplugin/JSDefinitions.scala:67-77]()

---

# Page: Standard Library Implementation

# Standard Library Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/io/PrintStream.scala](javalib/src/main/scala/java/io/PrintStream.scala)
- [javalib/src/main/scala/java/io/PrintWriter.scala](javalib/src/main/scala/java/io/PrintWriter.scala)
- [javalib/src/main/scala/java/io/StringWriter.scala](javalib/src/main/scala/java/io/StringWriter.scala)
- [javalib/src/main/scala/java/io/Writer.scala](javalib/src/main/scala/java/io/Writer.scala)
- [javalib/src/main/scala/java/lang/Character.scala](javalib/src/main/scala/java/lang/Character.scala)
- [javalib/src/main/scala/java/lang/ClassValue.scala](javalib/src/main/scala/java/lang/ClassValue.scala)
- [javalib/src/main/scala/java/lang/StackTrace.scala](javalib/src/main/scala/java/lang/StackTrace.scala)
- [javalib/src/main/scala/java/lang/System.scala](javalib/src/main/scala/java/lang/System.scala)
- [javalib/src/main/scala/java/lang/Utils.scala](javalib/src/main/scala/java/lang/Utils.scala)
- [javalib/src/main/scala/java/lang/_String.scala](javalib/src/main/scala/java/lang/_String.scala)
- [javalib/src/main/scala/java/math/BigInteger.scala](javalib/src/main/scala/java/math/BigInteger.scala)
- [javalib/src/main/scala/java/nio/charset/Charset.scala](javalib/src/main/scala/java/nio/charset/Charset.scala)
- [javalib/src/main/scala/java/nio/charset/CoderResult.scala](javalib/src/main/scala/java/nio/charset/CoderResult.scala)
- [javalib/src/main/scala/java/util/Formatter.scala](javalib/src/main/scala/java/util/Formatter.scala)
- [javalib/src/main/scala/java/util/Timer.scala](javalib/src/main/scala/java/util/Timer.scala)
- [javalib/src/main/scala/java/util/TimerTask.scala](javalib/src/main/scala/java/util/TimerTask.scala)
- [javalib/src/main/scala/java/util/regex/IndicesBuilder.scala](javalib/src/main/scala/java/util/regex/IndicesBuilder.scala)
- [javalib/src/main/scala/java/util/regex/Matcher.scala](javalib/src/main/scala/java/util/regex/Matcher.scala)
- [javalib/src/main/scala/java/util/regex/Pattern.scala](javalib/src/main/scala/java/util/regex/Pattern.scala)
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala](javalib/src/main/scala/java/util/regex/PatternCompiler.scala)
- [javalib/src/main/scala/java/util/regex/README.md](javalib/src/main/scala/java/util/regex/README.md)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarField.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarField.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala](linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexPatternTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexPatternTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala)

</details>



This document describes how Scala.js implements the Java and Scala standard libraries to make them work in JavaScript environments. It covers the core design principles, implementation approaches, and specific details for key libraries like Regular Expressions and Formatting.

For information about how Scala.js interacts with JavaScript libraries, see [JavaScript Interoperability](#3).

## Overview

Scala.js provides implementations of essential Java and Scala standard library classes that run in JavaScript environments. These implementations are written in Scala and compiled to JavaScript along with user code. The implementations are designed to:

1. Maintain API compatibility with JVM implementations
2. Leverage JavaScript native capabilities when possible
3. Work around JavaScript limitations with efficient polyfills
4. Optimize for code size without sacrificing correctness

```mermaid
flowchart TD
    subgraph "Scala.js Standard Library Structure"
        CoreClasses["Core Java Classes
        (String, Character, etc.)"]
        Collections["Collections & Data Structures"]
        RegEx["Regular Expressions
        (Pattern, Matcher)"]
        IO["I/O & Formatting
        (PrintWriter, Formatter)"]
        Numerics["Numeric Classes
        (BigInteger)"]
        Charsets["Character Encodings
        (Charset)"]
        Utilities["Utilities
        (Timer, StackTrace)"]
    end

    CoreClasses --> JavaScript["JavaScript Runtime"]
    Collections --> JavaScript
    RegEx --> JavaScript
    IO --> JavaScript
    Numerics --> JavaScript
    Charsets --> JavaScript
    Utilities --> JavaScript
```

Sources: 
- [javalib/src/main/scala/java/lang/_String.scala:32-51](javalib/src/main/scala/java/lang/_String.scala:32-51)
- [javalib/src/main/scala/java/util/regex/Pattern.scala:13-30](javalib/src/main/scala/java/util/regex/Pattern.scala:13-30)
- [javalib/src/main/scala/java/util/Formatter.scala:13-27](javalib/src/main/scala/java/util/Formatter.scala:13-27)

## Hijacked Classes

Some Java classes are "hijacked," meaning their instances are represented directly by JavaScript primitive values. These include:

- `java.lang.String`: Represented as JavaScript strings
- `java.lang.Character`: Represented as JavaScript numbers (characters are encoded as 16-bit unsigned integers)

For hijacked classes, the Scala.js compiler applies special transformations to replace standard JVM implementations with optimized JavaScript equivalents.

```mermaid
flowchart TD
    subgraph "Scala Code"
        ScalaString["String operations"]
        ScalaChar["Character operations"]
    end

    subgraph "Scala.js Compiler"
        Hijacker["Class Hijacker"]
    end

    subgraph "JavaScript Output"
        JsString["JavaScript String"]
        JsNumber["JavaScript Number"]
    end

    ScalaString --> Hijacker
    ScalaChar --> Hijacker
    Hijacker --> JsString
    Hijacker --> JsNumber
```

Sources:
- [javalib/src/main/scala/java/lang/_String.scala:32-50](javalib/src/main/scala/java/lang/_String.scala:32-50)
- [javalib/src/main/scala/java/lang/Character.scala:25-36](javalib/src/main/scala/java/lang/Character.scala:25-36)

## Regular Expressions

The Java regular expression API (`java.util.regex`) is implemented by translating Java's regex patterns to JavaScript's RegExp. This includes handling differences between Java and JavaScript regex syntax and behavior.

### Key Components

- **PatternCompiler**: Converts Java regex patterns to JavaScript regex patterns
- **Pattern**: Main API class that compiles patterns and creates matchers
- **Matcher**: Provides methods to match patterns against strings and retrieve results
- **IndicesBuilder**: Creates position information for capture groups when not available natively

```mermaid
flowchart TD
    subgraph "Java Regex API"
        JavaPattern["Pattern"]
        JavaMatcher["Matcher"]
    end

    subgraph "Scala.js Implementation"
        PatternCompiler["PatternCompiler"]
        IndicesBuilder["IndicesBuilder (Group Positions)"]
    end

    subgraph "JavaScript"
        JSRegExp["JavaScript RegExp"]
        JSExec["RegExp.exec()"]
    end

    JavaPattern -->|"compile()"| PatternCompiler
    PatternCompiler -->|"creates"| JSRegExp
    JavaPattern -->|"matcher()"| JavaMatcher
    JavaMatcher -->|"execMatches()\nexecFind()"| JSExec
    JSExec -->|"capture groups"| IndicesBuilder
    IndicesBuilder -->|"provides group\npositions"| JavaMatcher
```

Sources:
- [javalib/src/main/scala/java/util/regex/Pattern.scala:13-62](javalib/src/main/scala/java/util/regex/Pattern.scala:13-62)
- [javalib/src/main/scala/java/util/regex/Matcher.scala:13-60](javalib/src/main/scala/java/util/regex/Matcher.scala:13-60)
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala:36-50](javalib/src/main/scala/java/util/regex/PatternCompiler.scala:36-50)
- [javalib/src/main/scala/java/util/regex/IndicesBuilder.scala:24-37](javalib/src/main/scala/java/util/regex/IndicesBuilder.scala:24-37)

### JavaScript RegExp Support

The implementation adapts to different JavaScript environments by feature-detecting support for:

- Unicode flag ('u')
- Sticky flag ('y')
- DotAll flag ('s')
- Indices flag ('d')

RegExp features not supported in older JavaScript engines (like look-behind assertions, \p{} Unicode character classes) are polyfilled or have fallback implementations.

```
// Example translation:
// Java: "\\b[a-z]+\\b"
// JavaScript: "\\b[a-z]+\\b"

// Java: "(?<=A)B"  (look-behind)
// JavaScript: Only works in ECMAScript 2018+ environments
```

Sources:
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146](javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:187-199](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:187-199)

## String Implementation

The `java.lang.String` class is implemented as a hijacked class where instances are JavaScript strings. The implementation provides Java-compatible methods while leveraging JavaScript's native string operations where possible.

```mermaid
flowchart TD
    subgraph "java.lang.String API"
        charAt["charAt()"]
        substring["substring()"]
        compareTo["compareTo()"]
        indexOf["indexOf()"]
        regex["regex methods"]
    end

    subgraph "JavaScript Implementation"
        jsString["JavaScript String methods"]
        jsRegExp["JavaScript RegExp"]
        patternMatcher["Pattern.matches()"]
    end

    charAt --> jsString
    substring --> jsString
    compareTo --> jsString
    indexOf --> jsString
    regex --> patternMatcher
    patternMatcher --> jsRegExp
```

The implementation optimizes for newer JavaScript environments with feature detection:

```javascript
// Example for startsWith optimization (from _String.scala)
if (LinkingInfo.esVersion >= ESVersion.ES2015) {
  prefix.getClass() // null check
  thisString.asInstanceOf[js.Dynamic].startsWith(prefix)
} else {
  thisString.jsSubstring(0, prefix.length()) == prefix
}
```

Sources:
- [javalib/src/main/scala/java/lang/_String.scala:40-90](javalib/src/main/scala/java/lang/_String.scala:40-90)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60)

## Character Support

Scala.js implements `java.lang.Character` to handle Unicode characters and surrogate pairs, which is essential for correct string processing. It provides methods for:

- Character classification (isDigit, isLetter, etc.)
- Character conversion
- Unicode surrogate pair handling
- Code point operations

```mermaid
flowchart TD
    subgraph "Character Operations"
        classifier["Character Classification"]
        codePoints["Code Point Operations"]
        surrogates["Surrogate Pair Handling"]
        charConversion["Character Conversion"]
    end

    subgraph "Implementation Approaches"
        jsImpl["Direct JavaScript Methods"]
        custom["Custom Scala.js Logic"]
        cached["Cached Tables & Constants"]
    end

    classifier --> cached
    classifier --> custom
    codePoints --> custom
    codePoints --> jsImpl
    surrogates --> custom
    charConversion --> jsImpl
```

Sources:
- [javalib/src/main/scala/java/lang/Character.scala:32-65](javalib/src/main/scala/java/lang/Character.scala:32-65)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50)

## Formatter Implementation

`java.util.Formatter` is implemented to support string formatting operations (like `printf` in C). The implementation handles:

- Format specifiers (%s, %d, %f, etc.)
- Flags and modifiers
- Width and precision
- Argument indexing
- Localization

The implementation is substantial (over 900 lines) to handle all the formatting options and edge cases correctly.

```mermaid
flowchart LR
    subgraph "Formatter API"
        formatMethod["format(String, Args)"]
    end

    subgraph "Format Processing"
        parseSpecs["Parse Format Specifiers"]
        extractArgs["Extract Arguments"]
        formatArgs["Format Arguments"]
        assemble["Assemble Result"]
    end

    formatMethod --> parseSpecs
    parseSpecs --> extractArgs
    extractArgs --> formatArgs
    formatArgs --> assemble
    assemble --> Result["Formatted String"]
```

Sources:
- [javalib/src/main/scala/java/util/Formatter.scala:23-75](javalib/src/main/scala/java/util/Formatter.scala:23-75)
- [javalib/src/main/scala/java/util/Formatter.scala:347-374](javalib/src/main/scala/java/util/Formatter.scala:347-374)

## I/O Classes

Scala.js implements simplified versions of Java's I/O classes suitable for JavaScript environments:

- **PrintWriter**: For text output with formatting support
- **StringWriter**: Writer implementation that collects output in a string
- **PrintStream**: Output stream that implements System.out and System.err

These classes maintain API compatibility with Java but are adapted to work in JavaScript's single-threaded environment.

Sources:
- [javalib/src/main/scala/java/io/PrintWriter.scala:17-40](javalib/src/main/scala/java/io/PrintWriter.scala:17-40)
- [javalib/src/main/scala/java/io/StringWriter.scala:15-35](javalib/src/main/scala/java/io/StringWriter.scala:15-35)
- [javalib/src/main/scala/java/io/PrintStream.scala:18-25](javalib/src/main/scala/java/io/PrintStream.scala:18-25)

## Numeric Classes

Scala.js implements large numeric types like `java.math.BigInteger` to handle numbers beyond JavaScript's native number range. These implementations:

- Maintain precision and correctness
- Support all Java arithmetic operations
- Optimize for JavaScript where possible

Sources:
- [javalib/src/main/scala/java/math/BigInteger.scala:42-76](javalib/src/main/scala/java/math/BigInteger.scala:42-76)

## Character Encodings (Charsets)

Scala.js provides charset implementations to handle character encoding/decoding:

- Standard charsets (UTF-8, UTF-16, ISO-8859-1, etc.)
- Charset lookup by name
- Character encoding/decoding operations

```mermaid
flowchart TD
    subgraph "Charset API"
        forName["forName(String)"]
        decode["decode(ByteBuffer)"]
        encode["encode(CharBuffer)"]
    end

    subgraph "Standard Charsets"
        UTF8["UTF_8"]
        UTF16["UTF_16"]
        ISO8859["ISO_8859_1"]
        ASCII["US_ASCII"]
    end

    forName --> CharsetMap["Charset Name Map"]
    CharsetMap --> UTF8
    CharsetMap --> UTF16
    CharsetMap --> ISO8859
    CharsetMap --> ASCII
    
    decode --> Implementation["Charset-specific implementation"]
    encode --> Implementation
```

Sources:
- [javalib/src/main/scala/java/nio/charset/Charset.scala:22-45](javalib/src/main/scala/java/nio/charset/Charset.scala:22-45)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala:38-90](test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala:38-90)

## Utilities

### Timer Implementation

Scala.js implements `java.util.Timer` and `java.util.TimerTask` using JavaScript's timing functions:

- `setTimeout` for one-time scheduled tasks
- Custom scheduling for periodic tasks
- Task cancellation support

Sources:
- [javalib/src/main/scala/java/util/Timer.scala:15-45](javalib/src/main/scala/java/util/Timer.scala:15-45)
- [javalib/src/main/scala/java/util/TimerTask.scala:19-40](javalib/src/main/scala/java/util/TimerTask.scala:19-40)

### Stack Trace Handling

Scala.js implements stack trace collection and formatting to provide Java-like exception stack traces in JavaScript environments:

- Captures JavaScript stack traces
- Formats them as Java stack traces
- Extracts class and method names from JavaScript function names

Sources:
- [javalib/src/main/scala/java/lang/StackTrace.scala:24-50](javalib/src/main/scala/java/lang/StackTrace.scala:24-50)

## Size Optimization

The standard library implementation is carefully optimized for size while maintaining correctness:

```scala
// Size test example from LibrarySizeTest.scala
@Test
def juRegexSize(): AsyncResult = await {
  val PatternClass = ClassName("java.util.regex.Pattern")
  val MatcherClass = ClassName("java.util.regex.Matcher")

  /* ... */

  testLinkedSizes(
    expectedFastLinkSize = 147046,
    expectedFullLinkSizeWithoutClosure = 85355,
    expectedFullLinkSizeWithClosure = 21492,
    classDefs,
    moduleInitializers = MainTestModuleInitializers
  )
}
```

The implementation is tested to ensure it meets size targets when linked with different optimization levels.

Sources:
- [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala:36-50](linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala:36-50)

## Implementation Challenges and Workarounds

The standard library implementation handles several challenges:

1. **JavaScript Feature Detection**: Code adapts to different JavaScript environments
2. **Surrogate Pair Handling**: Special handling for Unicode characters outside the BMP
3. **Regular Expression Differences**: Handling differences between Java and JavaScript regex
4. **Performance Optimization**: Balancing performance with correctness

Many implementation details use feature detection to provide optimal implementations on newer platforms while maintaining compatibility with older environments.

Sources:
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146](javalib/src/main/scala/java/util/regex/PatternCompiler.scala:79-146)
- [javalib/src/main/scala/java/lang/_String.scala:317-338](javalib/src/main/scala/java/lang/_String.scala:317-338)

## Testing Approach

The standard library implementation includes extensive test suites to ensure compatibility with JVM behavior:

- Regular expression tests with complex patterns
- String manipulation and character handling tests
- Formatting tests with various format specifiers
- Unicode character handling tests

Tests are designed to verify both normal operation and edge cases, ensuring the JavaScript implementation behaves like the JVM as much as possible.

Sources:
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:24-60](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala:24-60)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:25-60)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-50)

---

# Page: java.lang Implementation

# java.lang Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Character.scala](javalib/src/main/scala/java/lang/Character.scala)
- [javalib/src/main/scala/java/lang/_String.scala](javalib/src/main/scala/java/lang/_String.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarField.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/emitter/VarField.scala)
- [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala](linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala)

</details>



## Purpose and Scope

This page documents how Scala.js implements the core Java language classes from the `java.lang` package. These implementations enable Java standard library compatibility in JavaScript environments. This specifically covers how fundamental classes like `String`, `Character`, and others are implemented to behave like their JVM counterparts while running on JavaScript runtimes.

For information about JavaScript interoperability with these classes, see [JavaScript Interoperability](#3).

## Hijacked Classes in Scala.js

Scala.js uses a technique called "class hijacking" for certain fundamental types. Hijacked classes are Scala classes whose instances are represented as JavaScript primitives rather than JavaScript objects. This approach optimizes performance and interoperability with JavaScript.

```mermaid
flowchart TD
    subgraph "Hijacked Classes"
        jString["java.lang.String"]
        jBoolean["java.lang.Boolean"]
        jNumber["java.lang.Number"]
        jCharacter["java.lang.Character"]
    end

    subgraph "JavaScript Primitives"
        jsString["JavaScript String"]
        jsBoolean["JavaScript Boolean"]
        jsNumber["JavaScript Number"]
        jsNumber2["JavaScript Number"]
    end

    jString --> jsString
    jBoolean --> jsBoolean
    jNumber --> jsNumber
    jCharacter --> jsNumber2
```

In this implementation technique:
- The Scala.js compiler specializes code that interacts with these types
- Method calls on these types are transformed into appropriate JavaScript operations
- Each class has special implementation details to maintain Java semantics

Sources: [javalib/src/main/scala/java/lang/_String.scala:32-44](), [javalib/src/main/scala/java/lang/Character.scala:24-36]()

## String Implementation

The `java.lang.String` class is implemented as a hijacked class that directly represents JavaScript strings.

```mermaid
flowchart TD
    subgraph "String Implementation"
        direction LR
        StringClass["_String class"]
        StringCompBackend["Compiler Backend"]
        JSString["JavaScript String"]
        StringMethods["Java String Methods"]
        
        StringClass -- "renamed to" --> String["String"]
        String -- "transformed by" --> StringCompBackend
        StringCompBackend -- "instances are" --> JSString
        String -- "implements" --> StringMethods
    end
    
    subgraph "Key Methods"
        charAt["charAt()"]
        substring["substring()"]
        compareTo["compareTo()"]
        toLowerCase["toLowerCase()"]
        toUpperCase["toUpperCase()"]
        codePointAt["codePointAt()"]
    end
    
    StringMethods --- Key["Key Methods"]
    Key --- charAt & substring & compareTo & toLowerCase & toUpperCase & codePointAt
```

Key implementation details:
- The class is called `_String` in the source but renamed to `String` by the compiler backend
- String methods are implemented by delegating to JavaScript string methods where possible
- Complex operations like case conversion with specific locales are handled specially
- Special care is taken for operations involving Unicode and surrogate pairs

### Special String Method Implementations

Several methods have special implementations to handle language-specific behaviors:

1. **Case Conversion Methods**:
   - `toLowerCase()` and `toUpperCase()` have locale-specific implementations for Lithuanian, Turkish, and Azeri
   - These implementations handle special Unicode case folding rules

2. **Unicode and Code Point Handling**:
   - Methods like `codePointAt()` and `offsetByCodePoints()` handle surrogate pairs correctly
   - Proper UTF-16 surrogate pair handling matches Java's behavior

3. **Compiler Optimizations**:
   - Certain methods like `charAt()`, `substring()`, and `codePointAt()` are marked as Wasm intrinsics for optimized WebAssembly output

Sources: [javalib/src/main/scala/java/lang/_String.scala:40-922](), [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala:213-314]()

## Character Implementation

The `java.lang.Character` class works around JavaScript's lack of a primitive character type by implementing `char` as a 16-bit integer (JavaScript number).

```mermaid
flowchart TD
    subgraph "Character Implementation"
        CharacterClass["Character class"]
        CharStaticMethods["Static Methods"]
        CharCodePoints["Code Point Operations"]
        CharUnicode["Unicode Database"]
        
        CharacterClass --- CharStaticMethods
        CharStaticMethods --- CharCodePoints
        CharCodePoints --- CharUnicode
    end
    
    subgraph "Code Point Categories"
        IsValidCP["isValidCodePoint()"]
        IsBMPCP["isBmpCodePoint()"]
        IsSupplementaryCP["isSupplementaryCodePoint()"]
        IsHighSurrogate["isHighSurrogate()"]
        IsLowSurrogate["isLowSurrogate()"]
    end
    
    CharCodePoints --- Code["Code Point Categories"]
    Code --- IsValidCP & IsBMPCP & IsSupplementaryCP & IsHighSurrogate & IsLowSurrogate
```

### Surrogate Pair Handling

Scala.js implements proper surrogate pair handling to match Java's behavior:

```mermaid
flowchart LR
    subgraph "Surrogate Pair Management"
        CP["Code Point Operations"]
        ToCodePoint["toCodePoint(high, low)"]
        HighSurrogate["highSurrogate(codePoint)"]
        LowSurrogate["lowSurrogate(codePoint)"]
        CPAt["codePointAt(seq, index)"]
        CPBefore["codePointBefore(seq, index)"]
        CPCount["codePointCount(seq, begin, end)"]
    end
    
    CP --- ToCodePoint & HighSurrogate & LowSurrogate & CPAt & CPBefore & CPCount
```

Key Character implementation details:
- Character constants like `MIN_VALUE`, `MAX_VALUE` match Java's
- Unicode character database functions for character classification
- Efficient code point and surrogate pair manipulation
- Proper implementation of case conversion methods

Sources: [javalib/src/main/scala/java/lang/Character.scala:32-1836](), [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-803]()

## WebAssembly Intrinsics

Scala.js uses special WebAssembly intrinsics for improved performance of certain operations in the `java.lang` implementation:

```mermaid
flowchart TD
    subgraph "WebAssembly Intrinsics"
        WasmCP["WasmStringFromCodePoint"]
        WasmCPA["WasmCodePointAt"]
        WasmSS["WasmSubstring"]
    end
    
    subgraph "Java Method Implementations"
        CharToString["Character.toString(int)"]
        StringCPA["String.codePointAt(int)"]
        StringSS["String.substring()"]
    end
    
    CharToString --- WasmCP
    StringCPA --- WasmCPA
    StringSS --- WasmSS
```

These intrinsics are used to optimize character and string operations when targeting WebAssembly:

1. `WasmStringFromCodePoint`: Optimizes `Character.toString(int codePoint)`
2. `WasmCodePointAt`: Optimizes `String.codePointAt(int index)`
3. `WasmSubstring`: Optimizes `String.substring(int beginIndex)` and `String.substring(int beginIndex, int endIndex)`

Sources: [linker/shared/src/main/scala/org/scalajs/linker/backend/wasmemitter/WasmTransients.scala:213-314]()

## JavaScript Interoperability

Scala.js's `java.lang` implementation uses JavaScript interoperability features when appropriate to leverage the JavaScript runtime environment:

```mermaid
flowchart TD
    subgraph "JavaScript Interoperability"
        ESFeatures["ES Version Detection"]
        JSString["JavaScript String Methods"]
        JSDynamic["JavaScript Dynamic Access"]
    end
    
    subgraph "String Methods Using JS"
        ToLower["toLowerCase()"]
        ToUpper["toUpperCase()"]
        StartsWith["startsWith()"]
        EndsWith["endsWith()"]
        Repeat["repeat()"]
    end
    
    ESFeatures --- LinkingInfo["LinkingInfo.esVersion"]
    JSString --- ToLower & ToUpper & StartsWith & EndsWith & Repeat
    JSDynamic --- FromCP["String.fromCodePoint()"]
```

The implementation:
- Detects ES version support at runtime
- Uses native JavaScript methods when available
- Falls back to manual implementations for older JavaScript engines
- Leverages JavaScript's string handling capabilities

Sources: [javalib/src/main/scala/java/lang/_String.scala:167-174](), [javalib/src/main/scala/java/lang/_String.scala:271-294](), [javalib/src/main/scala/java/lang/_String.scala:544-629](), [javalib/src/main/scala/java/lang/Character.scala:127-144]()

## Implementation Challenges

Implementing Java's `java.lang` package in JavaScript presents several challenges that Scala.js addresses:

1. **Primitive Types**: JavaScript lacks Java's primitive types like `char`. Scala.js represents them as JavaScript numbers.

2. **Unicode Support**: Ensuring proper Unicode handling when JavaScript's string encoding differs from Java's.

3. **Locale-Specific Behavior**: Implementing locale-specific behaviors for methods like `toLowerCase()` and `toUpperCase()`.

4. **Performance Optimization**: Balancing correctness with performance, especially for string operations.

5. **Character Set Operations**: Implementing character classification and conversion functions that match Java's behavior.

Sources: [javalib/src/main/scala/java/lang/_String.scala:379-455](), [javalib/src/main/scala/java/lang/Character.scala:383-607]()

## Testing Strategy

The implementations are thoroughly tested to ensure they match Java's behavior:

```mermaid
flowchart LR
    subgraph "Testing Approach"
        TestSuite["Test Suite"]
        Assumptions["Assumptions"]
        Verification["Behavior Verification"]
        EdgeCases["Edge Cases"]
    end
    
    TestSuite --- CharTests["Character Tests"] & StringTests["String Tests"]
    CharTests --- CodePoints["Code Point Tests"] & CharClass["Classification Tests"] & CaseConv["Case Conversion Tests"]
    StringTests --- Locale["Locale Tests"] & Comparison["Comparison Tests"] & CP["Code Point Tests"]
```

Key testing strategies:
- Extensive test coverage for corner cases
- Platform-specific tests that skip when not applicable
- Tests for locale-specific behaviors
- Verification of correct surrogate pair handling
- Tests that confirm compatibility with JVM behavior

Sources: [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/CharacterTest.scala:22-803](), [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTest.scala:24-627]()

---

# Page: Regular Expressions and Formatting

# Regular Expressions and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib-ext-dummies/src/main/scala/java/text/DecimalFormat.scala](javalib-ext-dummies/src/main/scala/java/text/DecimalFormat.scala)
- [javalib-ext-dummies/src/main/scala/java/text/DecimalFormatSymbols.scala](javalib-ext-dummies/src/main/scala/java/text/DecimalFormatSymbols.scala)
- [javalib-ext-dummies/src/main/scala/java/text/Format.scala](javalib-ext-dummies/src/main/scala/java/text/Format.scala)
- [javalib-ext-dummies/src/main/scala/java/text/NumberFormat.scala](javalib-ext-dummies/src/main/scala/java/text/NumberFormat.scala)
- [javalib-ext-dummies/src/main/scala/java/util/Locale.scala](javalib-ext-dummies/src/main/scala/java/util/Locale.scala)
- [javalib/src/main/scala/java/io/PrintStream.scala](javalib/src/main/scala/java/io/PrintStream.scala)
- [javalib/src/main/scala/java/io/PrintWriter.scala](javalib/src/main/scala/java/io/PrintWriter.scala)
- [javalib/src/main/scala/java/io/StringWriter.scala](javalib/src/main/scala/java/io/StringWriter.scala)
- [javalib/src/main/scala/java/io/Writer.scala](javalib/src/main/scala/java/io/Writer.scala)
- [javalib/src/main/scala/java/lang/ClassValue.scala](javalib/src/main/scala/java/lang/ClassValue.scala)
- [javalib/src/main/scala/java/lang/StackTrace.scala](javalib/src/main/scala/java/lang/StackTrace.scala)
- [javalib/src/main/scala/java/lang/System.scala](javalib/src/main/scala/java/lang/System.scala)
- [javalib/src/main/scala/java/lang/Utils.scala](javalib/src/main/scala/java/lang/Utils.scala)
- [javalib/src/main/scala/java/math/BigInteger.scala](javalib/src/main/scala/java/math/BigInteger.scala)
- [javalib/src/main/scala/java/net/URI.scala](javalib/src/main/scala/java/net/URI.scala)
- [javalib/src/main/scala/java/net/URLDecoder.scala](javalib/src/main/scala/java/net/URLDecoder.scala)
- [javalib/src/main/scala/java/nio/charset/Charset.scala](javalib/src/main/scala/java/nio/charset/Charset.scala)
- [javalib/src/main/scala/java/nio/charset/CoderResult.scala](javalib/src/main/scala/java/nio/charset/CoderResult.scala)
- [javalib/src/main/scala/java/util/Formatter.scala](javalib/src/main/scala/java/util/Formatter.scala)
- [javalib/src/main/scala/java/util/Throwables.scala](javalib/src/main/scala/java/util/Throwables.scala)
- [javalib/src/main/scala/java/util/Timer.scala](javalib/src/main/scala/java/util/Timer.scala)
- [javalib/src/main/scala/java/util/TimerTask.scala](javalib/src/main/scala/java/util/TimerTask.scala)
- [javalib/src/main/scala/java/util/regex/IndicesBuilder.scala](javalib/src/main/scala/java/util/regex/IndicesBuilder.scala)
- [javalib/src/main/scala/java/util/regex/Matcher.scala](javalib/src/main/scala/java/util/regex/Matcher.scala)
- [javalib/src/main/scala/java/util/regex/Pattern.scala](javalib/src/main/scala/java/util/regex/Pattern.scala)
- [javalib/src/main/scala/java/util/regex/PatternCompiler.scala](javalib/src/main/scala/java/util/regex/PatternCompiler.scala)
- [javalib/src/main/scala/java/util/regex/README.md](javalib/src/main/scala/java/util/regex/README.md)
- [junit-runtime/src/main/scala/org/junit/internal/ArrayComparisonFailure.scala](junit-runtime/src/main/scala/org/junit/internal/ArrayComparisonFailure.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/Semantics.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/Semantics.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala](linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala)
- [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTestEx.scala](test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTestEx.scala)
- [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTestEx.scala](test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTestEx.scala)
- [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/LocaleTest.scala](test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/LocaleTest.scala)
- [test-suite/js/src/main/scala-ide-stubs/org/scalajs/testsuite/utils/BuildInfo.scala](test-suite/js/src/main/scala-ide-stubs/org/scalajs/testsuite/utils/BuildInfo.scala)
- [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala](test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala)
- [test-suite/jvm/src/main/scala/org/scalajs/testsuite/utils/Platform.scala](test-suite/jvm/src/main/scala/org/scalajs/testsuite/utils/Platform.scala)
- [test-suite/shared/src/test/require-jdk11/org/scalajs/testsuite/javalib/net/URLDecoderTestOnJDK11.scala](test-suite/shared/src/test/require-jdk11/org/scalajs/testsuite/javalib/net/URLDecoderTestOnJDK11.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URITest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URITest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URLDecoderTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URLDecoderTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/concurrent/ThreadLocalRandomTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/concurrent/ThreadLocalRandomTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexEngineTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexEngineTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexPatternTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexPatternTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BaseBufferTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BaseBufferTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferAdapter.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferAdapter.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferFactory.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferFactory.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/ByteBufferTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/ByteBufferTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niocharset/CharsetTest.scala)

</details>



This page explains the implementation of regular expressions (`java.util.regex`) and string formatting (`java.util.Formatter`) in Scala.js. These implementations aim to provide behavior consistent with the Java standard library while leveraging JavaScript's native functionality where appropriate.

## Regular Expressions Implementation

The regular expressions implementation in Scala.js provides classes that match the JVM's behavior while using JavaScript's native RegExp capabilities under the hood.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Client Code"
        A["Pattern.compile(regex, flags)"]
        B["pattern.matcher(input)"]
        C["matcher.find()/matches()"]
        D["matcher.group(n)"]
    end
    
    subgraph "RegEx Engine"
        E["PatternCompiler"]
        F["Pattern"]
        G["Matcher"]
        H["IndicesBuilder"]
    end
    
    subgraph "JavaScript Runtime"
        I["js.RegExp"]
        J["regexp.exec()"]
        K["match.index/input"]
    end
    
    A --> E
    E --> F
    B --> G
    C --> G
    G --> J
    J --> K
    G --> H
    D --> G
    F --> I
```

Sources: [javalib/src/main/scala/java/util/regex/Pattern.scala](), [javalib/src/main/scala/java/util/regex/Matcher.scala](), [javalib/src/main/scala/java/util/regex/PatternCompiler.scala]()

### Pattern Class

The `Pattern` class represents a compiled regular expression. It's implemented as a wrapper around JavaScript's RegExp object with additional functionality to match Java's behavior.

Key components in the `Pattern` class:

- Compilation of Java regex syntax to JavaScript regex
- Storage of group count and group mapping information
- Support for Java-specific regex flags

```mermaid
classDiagram
    class Pattern {
        -String jsPattern
        -String jsFlags
        -boolean sticky
        -int groupCount
        -Array~int~ groupNumberMap
        -Dictionary~int~ namedGroups
        +matcher(CharSequence): Matcher
        +split(CharSequence): Array~String~
        +split(CharSequence, int): Array~String~
        +static compile(String): Pattern
        +static compile(String, int): Pattern
        +static matches(String, CharSequence): boolean
        +static quote(String): String
    }
    
    class Matcher {
        -Pattern pattern
        -String input
        -RegExp.ExecResult lastMatch
        +find(): boolean
        +matches(): boolean
        +group(int): String
        +start(int): int
        +end(int): int
    }
    
    Pattern --> Matcher : creates
```

Sources: [javalib/src/main/scala/java/util/regex/Pattern.scala]()

The `Pattern` class stores the JavaScript-compatible version of the regular expression, along with metadata about capturing groups and named groups. It supports the same flags as JVM's Pattern, like `CASE_INSENSITIVE` and `MULTILINE`.

### Matcher Implementation

The `Matcher` class is responsible for performing match operations against an input string:

- `find()`: Finds the next match in the input
- `matches()`: Determines if the entire input matches the pattern
- `group(n)`: Returns the captured group from the last match
- `start(n)/end(n)`: Returns the start and end positions of captured groups

```mermaid
flowchart TD
    A["matcher.find()"] --> B{"Pattern.execFind()"}
    B --> C["jsRegExpForFind.exec()"]
    C --> D{"match found?"}
    D -->|"Yes"| E["update lastMatch"]
    D -->|"No"| F["return false"]
    
    G["matcher.group(n)"] --> H{"getIndices()"}
    H --> I["lookup group boundaries"]
    I --> J["extract string"]
```

Sources: [javalib/src/main/scala/java/util/regex/Matcher.scala]()

When a `Matcher` object is created, it doesn't immediately perform any matching. Instead, it stores the input string and the pattern reference. The actual matching occurs when methods like `find()` or `matches()` are called, which use JavaScript's RegExp methods under the hood.

### Pattern Compilation Process

The `PatternCompiler` translates Java-style regular expressions to JavaScript-compatible ones:

```mermaid
flowchart LR
    A["Java Pattern"] --> B["PatternCompiler"]
    B --> C["Parse Embedded Flags"]
    C --> D["Process Escapes"]
    D --> E["Handle Unicode"]
    E --> F["Handle Look-behinds"]
    F --> G["Handle Named Groups"]
    G --> H["JavaScript RegExp"]
    
    I["Feature Detection"] --> B
```

Sources: [javalib/src/main/scala/java/util/regex/PatternCompiler.scala]()

This compilation process handles differences between Java and JavaScript regex syntax, including:

1. Java's embedded flag syntax like `(?i)`
2. Character class handling
3. Unicode property escapes
4. Look-behind assertions
5. Named capturing groups

The compiler also performs feature detection for JavaScript RegExp capabilities like the `u` flag (Unicode mode) and `y` flag (sticky mode).

### Unicode and Special Cases

Java's regex implementation has more extensive Unicode support than JavaScript's native RegExp. The `PatternCompiler` handles these differences:

- Unicode categories and blocks via polyfills when needed
- Proper handling of surrogate pairs
- Case-insensitive matching with Unicode considerations

The `IndicesBuilder` helps calculate correct character positions when JavaScript's native indices don't meet Java's requirements, particularly for multi-byte Unicode characters.

Sources: [javalib/src/main/scala/java/util/regex/IndicesBuilder.scala](), [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexMatcherTest.scala]()

## Formatting Implementation

The `java.util.Formatter` class provides string formatting capabilities similar to C's `printf`. The implementation mirrors Java's behavior while accommodating JavaScript's numerical and string handling.

### Formatter Architecture

```mermaid
flowchart TD
    subgraph "Client Code"
        A["new Formatter()"]
        B["formatter.format(format, args)"]
    end
    
    subgraph "Formatter Components"
        C["Parse Format Specifiers"]
        D["Extract Conversion Type"]
        E["Extract Flags/Width/Precision"]
        F["Format Different Types"]
        G["Format Numbers"]
        H["Format Strings"]
        I["Format Dates"]
    end
    
    subgraph "Output"
        J["Appendable destination"]
        K["StringBuilder (default)"]
    end
    
    A --> K
    B --> C
    C --> D
    C --> E
    D --> F
    F --> G
    F --> H
    F --> I
    G --> J
    H --> J
    I --> J
    K --> J
```

Sources: [javalib/src/main/scala/java/util/Formatter.scala]()

### Formatter Class Structure

The `Formatter` class handles string formatting with various format specifiers:

```mermaid
classDiagram
    class Formatter {
        -Appendable dest
        -LocaleInfo formatterLocaleInfo
        -String stringOutput
        -boolean closed
        +format(String, Object[]): Formatter
        +format(Locale, String, Object[]): Formatter
        +close(): void
        +flush(): void
        +toString(): String
        -formatArg(LocaleInfo, Object, char, Flags, int, int): void
        -formatNumericString(LocaleInfo, Flags, int, String): void
        -computerizedScientificNotation(Decimal, int, boolean): String
        -decimalNotation(Decimal, int, boolean): String
    }
    
    class Flags {
        +int bits
        +boolean leftAlign
        +boolean altFormat
        +boolean positivePlus
        +boolean positiveSpace
        +boolean zeroPad
        +boolean useGroupingSeps
        +boolean negativeParen
        +boolean useLastIndex
        +boolean upperCase
    }
    
    class LocaleInfo {
        +Locale locale
        +String localizeNumber(String): String
        +String toUpperCase(String): String
        +String zeroDigitString: String
        +int groupingSize: int
    }
    
    Formatter --> Flags : uses
    Formatter --> LocaleInfo : uses
```

Sources: [javalib/src/main/scala/java/util/Formatter.scala]()

The formatter maintains a destination (`Appendable`), or uses an internal `StringBuilder` if no destination is provided. It processes format strings by parsing format specifiers and applying them to the provided arguments.

### Format String Processing

The key parts of format string processing include:

1. Parsing format specifiers with a regular expression
2. Extracting flags, width, precision, and conversion type
3. Processing arguments according to the conversion type

```mermaid
flowchart TD
    A["Input Format String"] --> B["Extract Format Specifiers"]
    B --> C{"Conversion Type"}
    
    C -->|"b (boolean)"| D["Format as boolean"]
    C -->|"s (string)"| E["Format as string"]
    C -->|"c (character)"| F["Format as character"]
    C -->|"d (integer)"| G["Format as decimal"]
    C -->|"f (floating-point)"| H["Format as decimal notation"]
    C -->|"e (scientific)"| I["Format as scientific notation"]
    C -->|"g (general)"| J["Choose notation based on value"]
    C -->|"x (hex)"| K["Format as hexadecimal"]
    C -->|"o (octal)"| L["Format as octal"]
    C -->|"a (hex float)"| M["Format as hex floating point"]
    
    D --> N["Apply width/flags/precision"]
    E --> N
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Send to destination"]
```

Sources: [javalib/src/main/scala/java/util/Formatter.scala:126-299]()

### Numeric Formatting

The formatter implements complex number formatting logic:

1. Different notations (decimal, scientific, general, hexadecimal)
2. Precision handling
3. Rounding behavior
4. Sign handling
5. Zero padding
6. Locale-specific formatting (decimal separator, grouping)

```mermaid
flowchart LR
    A["formatNumericString()"] --> B["Apply number flags"]
    B --> C["Apply prefix"]
    C --> D["Insert grouping separators"]
    D --> E["Apply locale-specific formatting"]
    E --> F["Apply uppercase"]
    F --> G["Apply padding"]
```

Sources: [javalib/src/main/scala/java/util/Formatter.scala:773-886]()

The formatter handles various numeric types including:
- Primitive types (int, long, float, double)
- BigInteger and BigDecimal
- Special cases like NaN and Infinity

### Locale Support

The formatter implements locale-specific formatting:

- Decimal separators (e.g., period in US, comma in Europe)
- Grouping separators (e.g., comma in US, space in France)
- Uppercase behavior (e.g., special case for Turkish "i" → "İ")
- Digit representation (e.g., Devanagari digits in Hindi)

Sources: [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTestEx.scala]()

## Implementation Challenges and Solutions

### Regular Expressions Compatibility Challenges

1. **Differences in Regex Engines**:
   - Java regex has more extensive Unicode support
   - JavaScript RegExp has different group handling

2. **Solutions**:
   - Feature detection for JavaScript capabilities
   - IndicesBuilder for correct character positions
   - Polyfills for unsupported features
   - Special handling for surrogate pairs

### Formatter Compatibility Challenges

1. **Formatting Precision**:
   - Maintaining exact rounding behavior
   - Handling special cases for scientific notation

2. **Locale Support**:
   - Implementing locale-specific formatting with JavaScript
   - Handling non-ASCII digits
   - Proper case conversion in different locales

3. **Solutions**:
   - Custom decimal arithmetic for precise control
   - Locale-specific formatting functions
   - Special case handling for edge cases

Sources: [javalib/src/main/scala/java/util/Formatter.scala:527-610](), [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala]()

## Optimizations

Both the regex and formatter implementations include optimizations for performance and bundle size:

1. **Regex Optimizations**:
   - Reuse of compiled JavaScript RegExp objects
   - Lazy initialization of indices
   - Feature detection to use native capabilities when available

2. **Formatter Optimizations**:
   - Fast paths for common formatting scenarios
   - Lazy initialization of internal buffers
   - Avoiding unnecessary string allocations

3. **Bundle Size Considerations**:
   - Optional features based on feature detection
   - Reduced output size for optimized builds

Sources: [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala:46-78]()

## Usage Examples

### Regular Expressions

```
// Compile a pattern with flags
Pattern pattern = Pattern.compile("[a-z]+", Pattern.CASE_INSENSITIVE);

// Create a matcher for an input
Matcher matcher = pattern.matcher("Hello World");

// Find matches
while (matcher.find()) {
    System.out.println(matcher.group());
}

// Check if entire input matches
boolean matches = Pattern.matches("[A-Za-z\\s]+", "Hello World");

// Split text by pattern
String[] parts = pattern.split("Hello,World", 2);
```

### Formatter

```
// Create a formatter
Formatter fmt = new Formatter();

// Format strings
fmt.format("Name: %s, Age: %d", "John", 25);

// Format with flags, width, and precision
fmt.format("Balance: $%,10.2f", 12345.678);

// Format with locale
fmt.format(Locale.FRANCE, "Nombre: %,d", 12345);

// Get the result
String result = fmt.toString();
fmt.close();
```

## Performance and Size Considerations

The implementation of regular expressions can significantly impact bundle size:

- Basic regex usage adds approximately 85KB to the output in full linking mode
- With closure compiler, the size is reduced to approximately 21KB

Sources: [linker/shared/src/test/scala/org/scalajs/linker/LibrarySizeTest.scala:73-75]()

For applications that need smaller bundle sizes, it's recommended to:

1. Use regex functionality sparingly
2. Use the full linking mode with closure compiler
3. Consider alternative string processing approaches for simple cases

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPING.md](DEVELOPING.md)
- [JAVALIB.md](JAVALIB.md)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRContainerImpl.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRContainerImpl.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRFileImpl.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRFileImpl.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/LinkerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/LinkerTest.scala)
- [partest/src/main/scala/scala/tools/nsc/MainGenericRunner.scala](partest/src/main/scala/scala/tools/nsc/MainGenericRunner.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/NoIDEExport.scala](project/NoIDEExport.scala)
- [project/build.properties](project/build.properties)
- [project/build.sbt](project/build.sbt)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala)
- [sbt-plugin/src/sbt-test/cross-version/2.13/build.sbt](sbt-plugin/src/sbt-test/cross-version/2.13/build.sbt)
- [scala-test-suite/src/test/resources/2.13.5/BlacklistedTests.txt](scala-test-suite/src/test/resources/2.13.5/BlacklistedTests.txt)
- [scripts/publish.sh](scripts/publish.sh)
- [test-suite-linker/src/main/scala/org/scalajs/bootstrap/TestSuiteLinker.scala](test-suite-linker/src/main/scala/org/scalajs/bootstrap/TestSuiteLinker.scala)

</details>



This document explains the build system for Scala.js projects, centered on the sbt plugin that enables compiling, linking, running, and testing Scala.js applications. The build system bridges Scala and JavaScript development by providing tasks and configuration options for the full compilation pipeline.

For information about the Scala.js compiler itself, see [Compiler](#2.1). For details on the linker, see [Linker Frontend](#2.2).

## Plugin Architecture

The Scala.js build system is implemented as an sbt plugin that integrates with sbt's task system. It provides specialized tasks for producing JavaScript output from Scala code and running or testing the resulting JavaScript code.

```mermaid
flowchart TD
    subgraph "ScalaJSPlugin Architecture"
        plugin["ScalaJSPlugin"]
        internal["ScalaJSPluginInternal"]
        autoImport["ScalaJSPlugin.autoImport"]
        
        plugin -->|"implements"| internal
        plugin -->|"exposes"| autoImport
        
        autoImport -->|"defines"| keys["Settings & Task Keys"]
        
        plugin -->|"provides"| globalSettings["Global Settings"]
        plugin -->|"provides"| projectSettings["Project Settings"]
        
        projectSettings -->|"includes"| compileSettings["Compile Settings"]
        projectSettings -->|"includes"| testSettings["Test Settings"]
    end
    
    sbt["sbt"] -->|"loads"| plugin
    
    projectSettings -->|"applied to"| userProject["User Project"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala]()

The main components of the plugin architecture are:

1. **ScalaJSPlugin**: The main entry point for the plugin, extending sbt's `AutoPlugin`.
2. **ScalaJSPluginInternal**: Contains the implementation details of the plugin.
3. **AutoImport**: Defines all settings and task keys that users interact with.

When the Scala.js sbt plugin is added to a project, it automatically applies a set of project settings that configure tasks like compilation, linking, running, and testing.

## Key Settings and Tasks

The plugin provides numerous settings and tasks for configuring and working with Scala.js projects.

### Core Tasks

| Task | Description | Source |
|------|-------------|--------|
| `fastLinkJS` | Quickly link all compiled JavaScript with minimal optimizations | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:179-180]() |
| `fullLinkJS` | Link all compiled JavaScript with full optimizations | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:182-183]() |
| `run` | Run the Scala.js application | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:563-628]() |
| `test` | Run tests using the Scala.js testing infrastructure | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:672-713]() |
| `testHtml` | Create an HTML test runner | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:735-766]() |

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala]()

### Important Settings

| Setting | Description | Default | Source |
|---------|-------------|---------|--------|
| `scalaJSLinkerConfig` | Configuration of the Scala.js linker | `StandardConfig()` | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:219-222]() |
| `scalaJSStage` | Optimization stage at which run and test execute | `Stage.FastOpt` | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:228-229]() |
| `scalaJSUseMainModuleInitializer` | Whether to add the main class as a module initializer | `false` | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:205-207]() |
| `scalaJSUseTestModuleInitializer` | Whether to add the test module initializer | `true` (in Test) | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:648]() |
| `jsEnv` | The JavaScript environment for running code | `NodeJSEnv()` | [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:360]() |

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala]()

## Build Process Flow

The Scala.js build process consists of multiple steps that transform Scala code into executable JavaScript.

```mermaid
flowchart TB
    scalaCode["Scala Source Code"]
    scalaCompiler["Scala Compiler with Scala.js Plugin"]
    irFiles["IR Files (.sjsir)"]
    fastLink["fastLinkJS Task"]
    fullLink["fullLinkJS Task"]
    jsFast["Fast-optimized JS"]
    jsOpt["Fully-optimized JS"]
    run["run Task"]
    test["test Task"]
    jsEnv["JavaScript Environment"]
    
    scalaCode --> scalaCompiler
    scalaCompiler --> irFiles
    irFiles --> fastLink
    irFiles --> fullLink
    fastLink --> jsFast
    fullLink --> jsOpt
    jsFast --> run
    jsFast --> test
    jsOpt --> run
    jsOpt --> test
    run --> jsEnv
    test --> jsEnv
    
    classDef task fill:#eee,stroke:#333;
    class fastLink,fullLink,run,test task;
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:147-339](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:563-628]()

The build process starts with Scala source code that is compiled by the Scala compiler with the Scala.js compiler plugin. This produces intermediate representation (IR) files with the `.sjsir` extension. These IR files are then linked by either the `fastLinkJS` or `fullLinkJS` task, which produces JavaScript code. The `run` and `test` tasks execute this JavaScript code in a JavaScript environment.

## Linking Process

The linking process is a key part of the Scala.js build system, transforming the IR files into executable JavaScript.

```mermaid
flowchart TD
    irFiles["IR Files"]
    irCache["IR Cache"]
    linkerBox["scalaJSLinkerBox"]
    linker["Scala.js Linker"]
    linkerConfig["scalaJSLinkerConfig"]
    moduleInit["scalaJSModuleInitializers"]
    jsList["jsEnvInput (Script/Module List)"]
    
    irFiles -->|"cached"| irCache
    linkerBox -->|"provides"| linker
    linkerConfig -->|"configures"| linker
    irCache -->|"input to"| linker
    moduleInit -->|"input to"| linker
    linker -->|"produces"| jsOutput["JavaScript Output"]
    jsOutput -->|"added to"| jsList
    
    subgraph "fastLinkJS / fullLinkJS Tasks"
        linker
        jsOutput
    end
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:152-167](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:199-279]()

The linking process begins with IR files that are cached for performance. The `scalaJSLinker` task provides a configured linker that processes these IR files along with module initializers to produce JavaScript output. The JavaScript output is then added to the `jsEnvInput` for running or testing.

## Linker Configuration

The linker can be configured through the `scalaJSLinkerConfig` setting, which accepts a `StandardConfig` object.

```mermaid
flowchart LR
    config["scalaJSLinkerConfig"]
    
    subgraph "StandardConfig Options"
        moduleKind["moduleKind"]
        esFeatures["esFeatures"]
        semantics["semantics"]
        minify["minify"]
        sourceMap["sourceMap"]
        checkIR["checkIR"]
        batchMode["batchMode"]
        closureCompiler["closureCompiler"]
    end
    
    config --> moduleKind
    config --> esFeatures
    config --> semantics
    config --> minify
    config --> sourceMap
    config --> checkIR
    config --> batchMode
    config --> closureCompiler
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:219-222](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:468-475]()

The `scalaJSLinkerConfig` setting is particularly important as it controls various aspects of the JavaScript output. For example, in the `fullOptJS` task, the linker config is modified to use optimized semantics, enable the Closure Compiler (for non-ESModule output), and enable minification:

```scala
scalaJSLinkerConfig in fullOptJS ~= { prevConfig =>
  val useClosure = prevConfig.moduleKind != ModuleKind.ESModule
  prevConfig
    .withSemantics(_.optimized)
    .withClosureCompiler(useClosure)
    .withMinify(true) // ignored if we actually use Closure
    .withCheckIR(true)  // for safety, fullOpt is slow anyways.
}
```

Source: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:468-475]()

## JavaScript Environments

The Scala.js build system supports various JavaScript environments for running and testing code through the `jsEnv` setting.

```mermaid
flowchart TD
    jsEnvSetting["jsEnv Setting"]
    
    subgraph "JavaScript Environments"
        nodeJSEnv["NodeJSEnv"]
        jsdomEnv["JSDOMEnv"]
        phantomJSEnv["PhantomJSEnv"]
    end
    
    jsEnvSetting --> nodeJSEnv
    jsEnvSetting --> jsdomEnv
    jsEnvSetting --> phantomJSEnv
    
    nodeJSEnv -->|"used by"| runTask["run Task"]
    nodeJSEnv -->|"used by"| testTask["test Task"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:360](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:569-575]()

The default JavaScript environment is `NodeJSEnv`, but users can configure others like `JSDOMEnv` or `PhantomJSEnv`. The JavaScript environment is used by the `run` and `test` tasks to execute the generated JavaScript code.

## Cross-Versioning

Scala.js provides special cross-versioning support through the `ScalaJSCrossVersion` object.

```mermaid
flowchart TD
    crossVersioning["Cross-Versioning"]
    
    subgraph "ScalaJSCrossVersion"
        binary["binary (CrossVersion)"]
        full["full (CrossVersion)"]
    end
    
    crossVersioning --> binary
    crossVersioning --> full
    
    binary -->|"used by"| platformDepsCrossVersion["platformDepsCrossVersion"]
    binary -->|"used by"| crossVersion["crossVersion"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:773-774]()

Scala.js uses a special cross-version format that includes the Scala.js binary version, allowing dependencies to be resolved correctly for different Scala and Scala.js versions. The settings `platformDepsCrossVersion` and `crossVersion` are automatically set to `ScalaJSCrossVersion.binary` in Scala.js projects.

## Module Initializers

Module initializers are an important concept in Scala.js builds. They specify entry points for the Scala.js application.

```mermaid
flowchart TD
    moduleInitializers["scalaJSModuleInitializers"]
    
    subgraph "Module Initializer Sources"
        mainModuleInit["scalaJSMainModuleInitializer"]
        testModuleInit["Test Module Initializer"]
        customModuleInit["Custom Module Initializers"]
    end
    
    subgraph "Control Settings"
        useMainModuleInit["scalaJSUseMainModuleInitializer"]
        useTestModuleInit["scalaJSUseTestModuleInitializer"]
    end
    
    useMainModuleInit -->|"controls"| mainModuleInit
    useTestModuleInit -->|"controls"| testModuleInit
    
    mainModuleInit -->|"added to"| moduleInitializers
    testModuleInit -->|"added to"| moduleInitializers
    customModuleInit -->|"added to"| moduleInitializers
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:525-561](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:650-670]()

Module initializers define the entry points for a Scala.js application. The `scalaJSModuleInitializers` setting contains a sequence of module initializers that will be called when the application starts. There are special settings to control the addition of specific initializers:

- `scalaJSUseMainModuleInitializer`: If true, adds the main class as a module initializer
- `scalaJSUseTestModuleInitializer`: If true (default in Test), adds the test adapter initializer

## Testing Infrastructure

The Scala.js build system provides specialized support for testing Scala.js applications.

```mermaid
flowchart TD
    testTask["test Task"]
    testHtmlTask["testHtml Task"]
    
    subgraph "Testing Components"
        loadedTestFrameworks["loadedTestFrameworks"]
        jsEnv["jsEnv"]
        testAdapter["TestAdapter"]
        htmlRunnerBuilder["HTMLRunnerBuilder"]
    end
    
    testTask -->|"uses"| loadedTestFrameworks
    loadedTestFrameworks -->|"loaded via"| testAdapter
    testAdapter -->|"runs in"| jsEnv
    
    testHtmlTask -->|"uses"| htmlRunnerBuilder
    htmlRunnerBuilder -->|"generates"| htmlOutput["HTML Test Runner"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:672-713](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:735-766]()

The Scala.js testing infrastructure bridges the gap between sbt's testing interface and JavaScript environments. The `test` task loads test frameworks through a `TestAdapter` that runs in the configured JavaScript environment. The `testHtml` task generates an HTML page that can run tests in a browser.

## Library Dependencies Setup

The Scala.js plugin automatically adds the core Scala.js libraries as dependencies to your project.

```mermaid
flowchart TD
    scalaJSProject["Scala.js Project"]
    
    subgraph "Core Dependencies"
        scalaJSLibrary["scalajs-library"]
        scalaJSScalalib["scalajs-scalalib"]
        scalaJSTestBridge["scalajs-test-bridge"]
    end
    
    subgraph "Scala 2.x Only"
        scalaJSCompilerPlugin["scalajs-compiler (plugin)"]
    end
    
    subgraph "Scala 3.x Only"
        scala3Library["scala3-library_sjs1"]
    end
    
    scalaJSProject -->|"depends on"| scalaJSLibrary
    scalaJSProject -->|"depends on"| scalaJSScalalib
    scalaJSProject -->|"depends on (test)"| scalaJSTestBridge
    
    scalaJSProject -->|"if Scala 2.x"| scalaJSCompilerPlugin
    scalaJSProject -->|"if Scala 3.x"| scala3Library
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:780-830]()

The plugin adds different dependencies depending on the Scala version:

- For Scala 2.x: Adds the Scala.js compiler plugin, scalajs-library, and scalajs-scalalib
- For Scala 3.x: Adds scala3-library_sjs1 and scalajs-library_2.13
- For both: Adds scalajs-test-bridge for testing

## Automatic Project Configuration

The Scala.js plugin automatically applies settings to your project based on its configuration.

```mermaid
flowchart TD
    plugin["ScalaJSPlugin"]
    
    subgraph "Configuration Scopes"
        compile["Compile"]
        test["Test"]
    end
    
    subgraph "Applied Settings"
        compileSettings["scalaJSCompileSettings"]
        testSettings["scalaJSTestSettings"]
        projectBaseSettings["scalaJSProjectBaseSettings"]
    end
    
    plugin -->|"applies"| projectBaseSettings
    plugin -->|"applies to"| compile
    plugin -->|"applies to"| test
    
    compile -->|"receives"| compileSettings
    test -->|"receives"| testSettings
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:833-837](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:394-428]()

When you enable the ScalaJSPlugin in your project, it applies:

1. Base settings to the project level
2. Compile-specific settings to the Compile configuration
3. Test-specific settings to the Test configuration

This automatic configuration ensures that both your main code and tests work correctly with Scala.js.

## Summary

The Scala.js build system provides a comprehensive set of tools for compiling, linking, running, and testing Scala.js applications. It integrates seamlessly with sbt and offers extensive configurability through settings and tasks. The build system handles the entire process from Scala source code to executable JavaScript, with support for different optimization levels, module formats, and JavaScript environments.

---

# Page: sbt Plugin

# sbt Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRContainerImpl.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRContainerImpl.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRFileImpl.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRFileImpl.scala)
- [linker/shared/src/test/scala/org/scalajs/linker/LinkerTest.scala](linker/shared/src/test/scala/org/scalajs/linker/LinkerTest.scala)
- [partest/src/main/scala/scala/tools/nsc/MainGenericRunner.scala](partest/src/main/scala/scala/tools/nsc/MainGenericRunner.scala)
- [project/build.properties](project/build.properties)
- [project/build.sbt](project/build.sbt)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala)
- [test-suite-linker/src/main/scala/org/scalajs/bootstrap/TestSuiteLinker.scala](test-suite-linker/src/main/scala/org/scalajs/bootstrap/TestSuiteLinker.scala)

</details>



The Scala.js sbt plugin provides the necessary build system integration to compile, optimize, and run Scala.js projects using sbt (Scala Build Tool). This page documents the plugin's architecture, configuration settings, and tasks for building and testing Scala.js applications.

## Plugin Architecture

The Scala.js sbt plugin is implemented as an AutoPlugin that integrates with sbt's plugin system. It adds Scala.js-specific tasks and settings to sbt projects, enabling the compilation of Scala code to JavaScript.

```mermaid
flowchart TD
    sbt["sbt"] --> scalaJSPlugin["ScalaJSPlugin"]
    
    subgraph "Plugin Structure"
        scalaJSPlugin --> autoImport["autoImport"]
        scalaJSPlugin --> globalSettings["globalSettings"]
        scalaJSPlugin --> projectSettings["projectSettings"]
        
        autoImport --> keys["Tasks & Settings"]
        keys --> fastLinkJS["fastLinkJS"]
        keys --> fullLinkJS["fullLinkJS"]
        keys --> jsEnv["jsEnv"]
        keys --> scalaJSLinkerConfig["scalaJSLinkerConfig"]
    end
    
    subgraph "Internal Implementation"
        scalaJSPluginInternal["ScalaJSPluginInternal"]
        scalaJSPluginInternal --> stageSettings["scalaJSStageSettings"]
        scalaJSPluginInternal --> configSettings["scalaJSConfigSettings"]
        scalaJSPluginInternal --> compileSettings["scalaJSCompileSettings"]
        scalaJSPluginInternal --> testSettings["scalaJSTestSettings"]
        scalaJSPluginInternal --> projectBaseSettings["scalaJSProjectBaseSettings"]
    end
    
    projectSettings --> scalaJSPluginInternal
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:29-429](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:46-838]()

The plugin consists of two main classes:
- `ScalaJSPlugin`: The main plugin class that defines the public API
- `ScalaJSPluginInternal`: Contains the implementation details and internal configuration

The plugin automatically adds the necessary Scala.js dependencies, compiler plugins, and tasks to your project when enabled.

## Enabling the Plugin

To use Scala.js in an sbt project, you need to enable the `ScalaJSPlugin` in your build definition:

```scala
// In build.sbt
enablePlugins(ScalaJSPlugin)
```

When enabled, the plugin applies cross-versioning for Scala.js and adds the core Scala.js libraries as dependencies.

```mermaid
flowchart TD
    enablePlugin["enablePlugins(ScalaJSPlugin)"] --> projectSettings["projectSettings"]
    projectSettings --> baseSettings["scalaJSProjectBaseSettings"]
    projectSettings --> compileConf["Compile configuration"]
    projectSettings --> testConf["Test configuration"]
    
    baseSettings --> crossVersion["CrossVersion.binary"]
    baseSettings --> moduleInits["scalaJSModuleInitializers"]
    baseSettings --> libraries["Core libraries"]
    
    libraries --> scalajs_library["scalajs-library"]
    libraries --> scalajs_compiler["scalajs-compiler plugin"]
    libraries --> scalajs_test_bridge["scalajs-test-bridge"]
    
    compileConf --> compileSettings["scalaJSCompileSettings"]
    testConf --> testSettings["scalaJSTestSettings"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:772-836](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:394-396]()

## Key Tasks and Settings

The Scala.js sbt plugin provides several key tasks and settings to compile, optimize, and run Scala.js code.

### Compilation Tasks

| Task | Description |
|------|-------------|
| `fastLinkJS` | Quickly links all compiled JavaScript with minimal optimizations |
| `fullLinkJS` | Links all compiled JavaScript with full optimizations |
| `fastLinkJSOutput` | Returns the output directory of the fast linking process |
| `fullLinkJSOutput` | Returns the output directory of the full linking process |

The plugin also provides deprecated aliases:
- `fastOptJS` (deprecated, use `fastLinkJS` instead)
- `fullOptJS` (deprecated, use `fullLinkJS` instead)

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:173-189](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:147-339]()

### Running and Testing Tasks

| Task | Description |
|------|-------------|
| `run` | Runs the Scala.js application in a JavaScript environment |
| `test` | Runs tests using the Scala.js test adapter |
| `testHtml` | Creates an HTML test runner that can run tests in a browser |

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:563-766]()

### Important Settings

| Setting | Description |
|---------|-------------|
| `scalaJSUseMainModuleInitializer` | If true, adds the `mainClass` as a module initializer |
| `scalaJSUseTestModuleInitializer` | If true, adds the module initializer required for testing |
| `scalaJSLinkerConfig` | Configuration of the Scala.js linker |
| `scalaJSStage` | The optimization stage at which run and test are executed |
| `jsEnv` | The JavaScript environment in which to run and test Scala.js applications |

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:205-240]()

## Linking Process

The linking process is one of the core features of the Scala.js sbt plugin. It takes the compiled IR (Intermediate Representation) files and produces executable JavaScript.

```mermaid
flowchart TD
    scalaJSIR["scalaJSIR (IR Files)"] --> linking["Linking Process"]
    moduleInitializers["scalaJSModuleInitializers"] --> linking
    
    subgraph "Linking Process"
        linkerConfig["scalaJSLinkerConfig"]
        linker["scalaJSLinker"]
        
        linkTask["fastLinkJS/fullLinkJS"] --> linkerConfig
        linkTask --> linker
        linkTask --> linkerBox["scalaJSLinkerBox"]
        linkTask --> cacheDir["Cache Directory"]
    end
    
    linking --> outputDir["Output Directory"]
    outputDir --> jsFile["JavaScript Output"]
    outputDir --> sourceMap["Source Map"]
    
    jsFile --> run["run task"]
    jsFile --> test["test task"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:147-339](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:120-158]()

The linking process consists of several stages:
1. Collecting IR files from the classpath
2. Analyzing the IR and determining reachable code
3. Optimizing the code (level depends on whether using `fastLinkJS` or `fullLinkJS`)
4. Generating JavaScript code
5. Optionally applying the Closure Compiler (for `fullLinkJS`)

The plugin manages caching to avoid unnecessary recompilation and relinking.

## JavaScript Environments

The Scala.js sbt plugin supports different JavaScript environments for running and testing Scala.js code.

```mermaid
flowchart TD
    jsEnv["jsEnv setting"] --> nodeJSEnv["NodeJSEnv"]
    jsEnv --> jsdomEnv["JSDOMEnv"]
    jsEnv --> phantomJSEnv["PhantomJSEnv"]
    
    subgraph "Tasks Using jsEnv"
        run["run"]
        test["test"]
        testHtml["testHtml"]
    end
    
    nodeJSEnv --> run
    nodeJSEnv --> test
    
    jsdomEnv --> test
    phantomJSEnv --> test
    
    test --> testAdapter["TestAdapter"]
    testAdapter --> testFrameworks["Test Frameworks"]
    testFrameworks --> junitFramework["JUnitFramework"]
    testFrameworks --> specs2Framework["Specs2Framework"]
    testFrameworks --> scalaTestFramework["ScalaTestFramework"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:238-240](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:563-766]()

By default, the plugin uses `NodeJSEnv` (Node.js) as the JavaScript environment. You can configure this setting to use other environments:

```scala
// In build.sbt
jsEnv := new org.scalajs.jsenv.jsdomnodejs.JSDOMNodeJSEnv()
```

## Module Configuration

Scala.js can generate JavaScript code in different module formats. The module kind is configured through the `scalaJSLinkerConfig` setting.

```mermaid
flowchart TD
    scalaJSLinkerConfig["scalaJSLinkerConfig"] --> moduleKind["moduleKind"]
    
    moduleKind --> noModule["ModuleKind.NoModule"]
    moduleKind --> commonJS["ModuleKind.CommonJSModule"]
    moduleKind --> esModule["ModuleKind.ESModule"]
    
    subgraph "Impact on Output"
        noModule --> globalNamespace["Code in global namespace"]
        commonJS --> nodeModules["Node.js compatible modules"]
        esModule --> esModules["ECMAScript modules"]
    end
    
    moduleKind --> jsEnvInput["jsEnvInput"]
    jsEnvInput --> run["run task"]
    jsEnvInput --> test["test task"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:218-226](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:518-523]()

The module configuration affects how the generated JavaScript code is structured and how it can be used:

- `ModuleKind.NoModule`: Code is in the global namespace (traditional JavaScript)
- `ModuleKind.CommonJSModule`: Code is packaged as CommonJS modules (compatible with Node.js)
- `ModuleKind.ESModule`: Code is packaged as ECMAScript modules (modern JavaScript)

## Module Initializers

Module initializers define entry points for your Scala.js application. They specify which methods should be called when your application starts.

```scala
// In build.sbt
scalaJSUseMainModuleInitializer := true
```

This setting adds the `main` method of your `mainClass` as a module initializer. For more control, you can manually specify module initializers:

```scala
// In build.sbt
scalaJSModuleInitializers := Seq(
  ModuleInitializer.mainMethod("com.example.Main", "main")
)
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:525-561](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:197-217]()

## Testing

The Scala.js sbt plugin provides integration with Scala testing frameworks such as JUnit, ScalaTest, and Specs2.

```mermaid
flowchart TD
    test["test task"] --> useTestModuleInit["scalaJSUseTestModuleInitializer"]
    useTestModuleInit --> testAdapter["TestAdapter"]
    
    testAdapter --> loadFrameworks["loadedTestFrameworks"]
    loadFrameworks --> runTests["Run tests"]
    
    testHtml["testHtml task"] --> htmlOutput["HTML test runner"]
    htmlOutput --> browser["Browser execution"]
    
    subgraph "Testing Infrastructure"
        testAdapter --> jsEnv["jsEnv"]
        testAdapter --> jsEnvInput["jsEnvInput"]
        testAdapter --> testConfig["TestAdapter.Config"]
    end
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:642-766]()

To enable testing in a Scala.js project:

1. Make sure `scalaJSUseTestModuleInitializer := true` is set (default in Test configuration)
2. Add test framework dependencies (e.g., ScalaTest, Specs2)
3. Run tests with the `test` task
4. Optionally, use `testHtml` to create an HTML test runner for browser testing

## Cross-Versioning

Scala.js uses a special cross-versioning scheme to manage dependencies properly across different versions of Scala and Scala.js.

```mermaid
flowchart LR
    crossVersion["crossVersion"] --> binary["ScalaJSCrossVersion.binary"]
    platformDepsCrossVersion["platformDepsCrossVersion"] --> binary
    
    binary --> suffix["sjs1_2.13"]
    
    subgraph "Dependency Resolution"
        artifactID["artifact ID"] --> crossVersioned["crossVersioned artifact ID"]
        crossVersioned --> resolution["dependency resolution"]
    end
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala:1-28](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:773-774]()

The plugin sets up the appropriate cross-versioning for Scala.js projects:

```scala
// Applied by the plugin
platformDepsCrossVersion := ScalaJSCrossVersion.binary
crossVersion := ScalaJSCrossVersion.binary
```

This ensures that dependencies are resolved with the correct Scala.js-specific classifier, such as `_sjs1_2.13` for Scala.js 1.x and Scala 2.13.

## Full Configuration Example

Here's an example of a comprehensive Scala.js project configuration:

```scala
// In build.sbt
lazy val myProject = project.in(file("."))
  .enablePlugins(ScalaJSPlugin)
  .settings(
    name := "my-scalajs-project",
    scalaVersion := "2.13.8",
    
    // Use main module initializer
    scalaJSUseMainModuleInitializer := true,
    
    // Configure the linker
    scalaJSLinkerConfig ~= { _.withModuleKind(ModuleKind.ESModule)
      .withSourceMap(true)
      .withModuleSplitStyle(ModuleSplitStyle.SmallModulesFor(List("my.app")))
    },
    
    // Choose optimization level for run/test
    scalaJSStage := FullOptStage,
    
    // Use JSDOM for tests
    jsEnv := new org.scalajs.jsenv.jsdomnodejs.JSDOMNodeJSEnv(),
    
    // Add custom module initializers
    scalaJSModuleInitializers ++= Seq(
      ModuleInitializer.mainMethod("my.app.App", "init")
    ),
    
    // Add Scala.js dependencies
    libraryDependencies ++= Seq(
      "org.scala-js" %%% "scalajs-dom" % "2.0.0",
      "com.lihaoyi" %%% "utest" % "0.7.10" % Test
    )
  )
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:32-285](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:342-561]()

## Performance Considerations

The Scala.js sbt plugin implements several optimizations to improve build performance:

1. **IR File Caching**: The plugin caches intermediate representation files to avoid reprocessing
2. **Incremental Linking**: Changes to only a subset of files will result in partial relinking
3. **Concurrent Restrictions**: The plugin protects against concurrent linker usage that could cause conflicts

```mermaid
flowchart TD
    irCache["scalaJSIRCacheBox"] --> globalCache["scalaJSGlobalIRCache"]
    globalCache --> cachedIR["Cached IR files"]
    
    linkerBox["scalaJSLinkerBox"] --> linker["ClearableLinker"]
    linker --> concurrentRestrictions["concurrentRestrictions"]
    
    cachedIR --> linking["Linking process"]
    linker --> linking
    
    linking --> outputDir["Output directory"]
```

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPluginInternal.scala:152-188](), [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSPlugin.scala:357-390]()

The plugin also cleans up resources properly when the build is unloaded, ensuring that memory usage doesn't grow indefinitely when repeatedly reloading a project.

---

# Page: Cross-Versioning

# Cross-Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPING.md](DEVELOPING.md)
- [JAVALIB.md](JAVALIB.md)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRContainerImpl.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRContainerImpl.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRFileImpl.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/unstable/IRFileImpl.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/NoIDEExport.scala](project/NoIDEExport.scala)
- [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala](sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala)
- [sbt-plugin/src/sbt-test/cross-version/2.13/build.sbt](sbt-plugin/src/sbt-test/cross-version/2.13/build.sbt)
- [scala-test-suite/src/test/resources/2.13.5/BlacklistedTests.txt](scala-test-suite/src/test/resources/2.13.5/BlacklistedTests.txt)
- [scripts/publish.sh](scripts/publish.sh)

</details>



This document explains how Scala.js manages cross-versioning - the support for multiple Scala versions within the same codebase. Cross-versioning allows Scala.js to be compatible with different Scala compiler versions, ensuring that users can adopt Scala.js regardless of which supported Scala version they use. For information about the sbt plugin configuration, see [sbt Plugin](#5.1).

## Overview of Cross-Versioning in Scala.js

Scala.js supports multiple Scala versions, primarily 2.12 and 2.13, through a comprehensive cross-versioning system. This system enables the codebase to be built, tested, and published for each supported Scala version while maintaining a single source tree.

The cross-versioning approach in Scala.js has several key components:

1. **MultiScalaProject structure**: A project organization that builds the same source code against multiple Scala versions
2. **Binary and full cross-versioning strategies**: Methods to handle version compatibility in published artifacts
3. **Unified test suite**: Tests that run against all supported Scala versions
4. **Cross-publishing process**: Tools to publish artifacts for all supported Scala versions

Sources: [DEVELOPING.md:20-40](), [project/MultiScalaProject.scala](), [scripts/publish.sh:10-11]()

## Project Structure for Cross-Versioning

Scala.js uses a custom `MultiScalaProject` class to manage projects that need to be built against multiple Scala versions.

```mermaid
classDiagram
    class "MultiScalaProject" {
        -projects: Map[String, Project]
        +v2_12: Project
        +v2_13: Project
        +settings(ss: SettingsDefinition*): MultiScalaProject
        +enablePlugins(ns: Plugins*): MultiScalaProject
        +dependsOn(deps: ScopedMultiScalaProject*): MultiScalaProject
        +configs(cs: Configuration*): MultiScalaProject
        +zippedSettings(that: MultiScalaProject)(ss: Project => SettingsDefinition): MultiScalaProject
    }
    class "Project" {
        +settings(ss: SettingsDefinition*): Project
        +enablePlugins(ns: Plugins*): Project
        +dependsOn(deps: ClasspathDependency*): Project
    }
    class "ScopedMultiScalaProject" {
        -project: MultiScalaProject
        -configuration: Option[String]
    }
    
    MultiScalaProject "1" --* "n" Project : contains
    ScopedMultiScalaProject "1" --* "1" MultiScalaProject : references
```

The `MultiScalaProject` provides a unified way to define settings, dependencies, and configurations that apply to all Scala versions while allowing for version-specific customizations.

Key points:
- Each `MultiScalaProject` contains a map of Scala version strings to sbt `Project` instances
- Currently supports Scala 2.12 and 2.13 as shown in the `v2_12` and `v2_13` accessor methods
- Projects use a consistent naming convention with suffixes like `_2_12` and `_2_13`
- Shared source directories with version-specific compiler settings

Sources: [project/MultiScalaProject.scala:1-112](), [DEVELOPING.md:29-34]()

## Cross-Versioning Implementation

The Scala.js sbt plugin provides specific cross-versioning mechanisms through the `ScalaJSCrossVersion` object.

```mermaid
flowchart LR
    subgraph "ScalaJSCrossVersion"
        sjsPrefix["sjsPrefix = sjs{binaryVersion}_"]
        binary["binary: CrossVersion"]
        full["full: CrossVersion"]
    end
    
    subgraph "Artifact Names"
        dep["`scalajs-library_2.13`"]
        crossDep["`scalajs-library_sjs1_2.13`"]
    end
    
    sjsPrefix --> binary
    sjsPrefix --> full
    binary --> crossDep
    
    style dep fill:white,stroke:black
    style crossDep fill:white,stroke:black
    style sjsPrefix fill:white,stroke:black
    style binary fill:white,stroke:black
    style full fill:white,stroke:black
```

The cross-versioning system uses both the Scala binary version and the Scala.js binary version to ensure compatibility:

1. **Binary cross-versioning**: Uses binary compatibility rules with the `sjs{version}_` prefix 
2. **Full cross-versioning**: Uses full version for libraries that require exact version matching

This approach ensures that dependencies can correctly resolve the appropriate version of Scala.js libraries based on both the Scala version and Scala.js version being used.

Sources: [sbt-plugin/src/main/scala/org/scalajs/sbtplugin/ScalaJSCrossVersion.scala:1-27]()

## Building and Testing Cross-Versioned Projects

When working with the Scala.js codebase, you need to specify which Scala version you're targeting using the appropriate project suffix.

```
> testSuite2_12/test        # Run tests with Scala 2.12
> testSuite2_13/test        # Run tests with Scala 2.13
```

For testing across the JVM/JS boundary:

```
> testSuiteJVM2_12/test     # Run cross-compiler tests on JVM with Scala 2.12
```

### Project Types and Cross-Versioning

Scala.js divides its components into different categories based on how they relate to Scala versions:

```mermaid
flowchart TD
    subgraph "Library Projects by Versioning Type"
        javaLibs["Java Libraries<br>(version independent)<br>javalibintf, javalib"]
        fullScalaLibs["Full Scala Version Libs<br>(compile with exact Scala version)<br>compiler, jUnitPlugin, scalalib"]
        scalaLibs["Scala Libraries<br>(Scala binary version)<br>library, ir, linker, testAdapter, etc."]
    end
    
    subgraph "Published Artifacts"
        javaArtifacts["Java Artifacts<br>(no Scala version suffix)"]
        fullScalaArtifacts["Full Scala Version Artifacts<br>(with full Scala version)"]
        scalaArtifacts["Scala Binary Version Artifacts<br>(with Scala binary version)"]
    end
    
    javaLibs --> javaArtifacts
    fullScalaLibs --> fullScalaArtifacts
    scalaLibs --> scalaArtifacts
    
    style javaLibs fill:white,stroke:black
    style fullScalaLibs fill:white,stroke:black
    style scalaLibs fill:white,stroke:black
    style javaArtifacts fill:white,stroke:black
    style fullScalaArtifacts fill:white,stroke:black
    style scalaArtifacts fill:white,stroke:black
```

Sources: [scripts/publish.sh:10-16](), [DEVELOPING.md:29-69]()

## Publishing Cross-Versioned Artifacts

The publishing process in Scala.js is designed to handle the complexity of cross-versioning. The `publish.sh` script orchestrates the publication of different types of libraries:

1. **Java libraries**: Published without any Scala version suffix
2. **Full Scala libraries**: Published with the full Scala version
3. **Scala libraries**: Published with the Scala binary version

The script handles each category appropriately:

```
# Java libraries (no Scala version)
$ sbt javalibintf/publishSigned javalib/publishSigned

# Full Scala libraries (full version)
$ sbt +compiler2_12/publishSigned +jUnitPlugin2_12/publishSigned +scalalib2_12/publishSigned
$ sbt +compiler2_13/publishSigned +jUnitPlugin2_13/publishSigned +scalalib2_13/publishSigned

# Scala libraries (binary version)
$ sbt library2_12/publishSigned ir2_12/publishSigned linker2_12/publishSigned [etc.]
$ sbt library2_13/publishSigned ir2_13/publishSigned linker2_13/publishSigned [etc.]
```

This detailed publication process ensures that all components are available for the supported Scala versions.

Sources: [scripts/publish.sh:1-45](), [DEVELOPING.md:167-177]()

## Working with Cross-Versioned Dependencies

When developing applications or libraries that depend on Scala.js, you need to understand how cross-versioning affects dependency management.

### Cross-Version Identifiers

Scala.js uses a specialized naming convention for cross-versioned artifacts:

| Component Type | Example Artifact ID | Explanation |
|----------------|---------------------|-------------|
| Java Library | `scalajs-javalib` | No Scala version in name |
| Scala Binary Version Library | `scalajs-library_2.13` | Includes Scala binary version |
| Scala.js Library | `scalajs-library_sjs1_2.13` | Includes both Scala.js version (`sjs1`) and Scala version |

### Local Development with Cross-Versioned Projects

When working on projects that depend on a locally modified version of Scala.js, you need to publish the appropriate cross-versioned artifacts locally:

```
# For Scala 2.12
> ;ir2_12/publishLocal;linkerInterface2_12/publishLocal;linker2_12/publishLocal;testAdapter2_12/publishLocal;sbtPlugin/publishLocal;javalib/publishLocal;javalibintf/publishLocal
> ;library2_12/publishLocal;testInterface2_12/publishLocal;testBridge2_12/publishLocal;jUnitRuntime2_12/publishLocal;jUnitPlugin2_12/publishLocal;scalalib2_12/publishLocal
> ++2.12.x compiler2_12/publishLocal

# For Scala 2.13 (similar commands but with 2_13 suffix)
```

Note that some components like `javalib` and `javalibintf` don't have a version suffix since they don't depend on Scala versions.

Sources: [DEVELOPING.md:167-177]()

## IDE Support for Cross-Versioned Projects

Scala.js provides special handling for IDE integration with cross-versioned projects:

- By default, only the Scala 2.12 version of projects is exported to IDEs
- The `NoIDEExport` settings prevent non-2.12 projects from being exported to avoid confusion
- When using Metals-based IDEs, the default 2.12 version is used for code editing, but you can still build and test other versions from sbt

This approach simplifies IDE integration while maintaining the ability to build and test against multiple Scala versions.

Sources: [project/NoIDEExport.scala:1-42](), [DEVELOPING.md:73-81]()

## Conclusion

Cross-versioning is a fundamental aspect of Scala.js that enables compatibility with multiple Scala versions. The system is built into the project structure, build process, and publishing mechanism to ensure that Scala.js can be used with any supported Scala version.

Understanding cross-versioning is essential for both contributors to the Scala.js codebase and users who need to integrate Scala.js into their own projects.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING.md](TESTING.md)
- [ir/shared/src/main/scala/org/scalajs/ir/UTF8String.scala](ir/shared/src/main/scala/org/scalajs/ir/UTF8String.scala)
- [junit-plugin/src/main/resources/scalac-plugin.xml](junit-plugin/src/main/resources/scalac-plugin.xml)
- [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala](junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala](junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala](junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala](junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [project/NodeJSEnvForcePolyfills.scala](project/NodeJSEnvForcePolyfills.scala)
- [scripts/test-html.js](scripts/test-html.js)
- [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala](test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala)
- [test-adapter/src/test/scala/org/scalajs/testing/adapter/HTMLRunnerBuilderTest.scala](test-adapter/src/test/scala/org/scalajs/testing/adapter/HTMLRunnerBuilderTest.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala)

</details>



The Scala.js Testing Framework provides infrastructure for executing tests written in Scala across different JavaScript environments. This page documents the architecture and components of the testing system that allows Scala.js code to be tested in Node.js, browsers, or JSDOM environments.

## Overview

Scala.js includes a comprehensive testing infrastructure that supports multiple testing libraries (JUnit, TestNG, Specs2, ScalaTest) and various JavaScript environments. The framework handles test discovery, execution, and reporting, allowing developers to write tests in familiar Scala testing libraries while running them in JavaScript environments.

### Testing Framework Architecture

```mermaid
flowchart TD
    subgraph "Test Frameworks"
        junitFramework["JUnitFramework"]
        testNGFramework["TestNGFramework"]
        specs2Framework["Specs2Framework"]
        scalaTestFramework["ScalaTestFramework"]
    end
    
    subgraph "Test Execution"
        testAdapter["TestAdapter"]
        junitRunner["JUnitRunner"]
        junitTask["JUnitTask"]
        bootstrapper["Bootstrapper"]
        reporter["Reporter"]
    end
    
    subgraph "JavaScript Environments"
        jsEnv["JavaScript Environment"]
        nodeJSEnv["NodeJSEnv"]
        jsdomEnv["JSDOMEnv"]
        nodeJSEnvForcePolyfills["NodeJSEnvForcePolyfills"]
    end
    
    subgraph "HTML Runner"
        htmlRunnerBuilder["HTMLRunnerBuilder"]
        htmlTestRunner["HTML Test Runner"]
    end
    
    junitFramework --> junitRunner
    junitRunner --> junitTask
    junitTask --> bootstrapper
    junitTask --> reporter
    
    testAdapter --> htmlRunnerBuilder
    htmlRunnerBuilder --> htmlTestRunner
    
    junitTask --> jsEnv
    jsEnv --> nodeJSEnv
    jsEnv --> jsdomEnv
    nodeJSEnv --> nodeJSEnvForcePolyfills
```

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](), [project/NodeJSEnvForcePolyfills.scala](), [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala]()

## JUnit Support

Scala.js provides full support for JUnit tests through a custom implementation that integrates with sbt's testing interface. The main components involved in JUnit testing are:

### JUnit Test Execution Flow

```mermaid
sequenceDiagram
    participant SBT as "SBT/Test Runner"
    participant Framework as "JUnitFramework"
    participant Runner as "JUnitRunner"
    participant Task as "JUnitTask"
    participant Bootstrapper as "Bootstrapper"
    participant Reporter as "Reporter"
    
    SBT->>Framework: Create runner
    Framework->>Runner: Create
    SBT->>Runner: tasks(taskDefs)
    Runner->>Task: Create for each taskDef
    SBT->>Task: execute
    Task->>Bootstrapper: loadBootstrapper
    Task->>Reporter: Create
    Task->>Reporter: reportRunStarted
    Task->>Bootstrapper: beforeClass
    Task->>Bootstrapper: tests
    loop For each test
        Task->>Reporter: reportTestStarted
        Task->>Bootstrapper: newInstance
        Task->>Bootstrapper: before
        Task->>Bootstrapper: invokeTest
        Task->>Bootstrapper: after
        Task->>Reporter: reportTestFinished
    end
    Task->>Bootstrapper: afterClass
    Task->>Reporter: reportRunFinished
```

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala](), [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala]()

### Key Components

1. **JUnitFramework**: Implements sbt's `Framework` interface for JUnit tests
   - Located in `com.novocode.junit.JUnitFramework` (forwards to `org.scalajs.junit.JUnitFramework`)
   - Handles test discovery through fingerprinting

2. **JUnitRunner**: Implements sbt's `Runner` interface
   - Creates tasks for each test class
   - Provides methods for task serialization and deserialization

3. **JUnitTask**: The core class responsible for executing JUnit tests
   - Loads a bootstrapper for the test class
   - Orchestrates the test lifecycle (beforeClass, before, test execution, after, afterClass)
   - Handles exceptions and test reporting

4. **Bootstrapper**: Generated for each test class by the Scala.js JUnit compiler plugin
   - Provides methods to instantiate the test class
   - Accesses test methods and handles test lifecycle methods
   - Marked with `@EnableReflectiveInstantiation` annotation to allow runtime reflection

5. **Reporter**: Reports test results
   - Formats test results with appropriate colors
   - Handles output to loggers
   - Creates events for the sbt test framework

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:37-245](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala:17-34](), [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala:19-246](), [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala:28-51](), [junit-plugin/src/main/resources/scalac-plugin.xml]()

## JavaScript Test Environments

Tests can be executed in various JavaScript environments, each with different capabilities and tradeoffs:

### Available Environments

1. **NodeJSEnv**: Executes tests in Node.js
   - Fast execution time
   - No browser-specific APIs by default

2. **JSDOMEnv**: Uses jsdom to simulate a browser environment in Node.js
   - Provides DOM APIs for tests
   - Useful for testing UI components without a browser

3. **NodeJSEnvForcePolyfills**: A special Node.js environment that forces the use of polyfills
   - Disables native implementations of modern JavaScript features
   - Useful for testing compatibility with older JavaScript environments

```mermaid
flowchart TD
    jsEnv["JSEnv (Interface)"]
    nodeJSEnv["NodeJSEnv"]
    jsdomEnv["JSDOMEnv"]
    nodeJSEnvForcePolyfills["NodeJSEnvForcePolyfills"]
    
    jsEnv --> nodeJSEnv
    jsEnv --> jsdomEnv
    nodeJSEnv --> nodeJSEnvForcePolyfills
    
    subgraph "Execution Modes"
        startMode["start()"]
        comMode["startWithCom()"]
    end
    
    jsEnv --> startMode
    jsEnv --> comMode
```

Sources: [project/NodeJSEnvForcePolyfills.scala:13-129](), [test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala]()

## HTML Test Runners

HTML Test Runners allow tests to be executed directly in a web browser, which is essential for:
- Testing browser-specific features
- Testing ES modules (which require browser support)
- Debugging tests using browser developer tools
- Testing WebAssembly functionality

### HTML Runner Generation

```mermaid
flowchart TD
    frameworkImpl["Framework Implementation Classes"]
    taskDefs["TaskDef definitions"]
    inputs["JavaScript Inputs"]
    
    htmlRunnerBuilder["HTMLRunnerBuilder"]
    isolatedTestSet["IsolatedTestSet"]
    testBridgeMode["TestBridgeMode.HTMLRunner"]
    
    htmlFile["Generated HTML File"]
    cssFile["test-runner.css"]
    jsFiles["JavaScript Files"]
    
    frameworkImpl --> htmlRunnerBuilder
    taskDefs --> htmlRunnerBuilder
    inputs --> htmlRunnerBuilder
    
    htmlRunnerBuilder --> isolatedTestSet
    isolatedTestSet --> testBridgeMode
    
    htmlRunnerBuilder --> htmlFile
    htmlRunnerBuilder --> cssFile
    htmlRunnerBuilder --> jsFiles
```

The `HTMLRunnerBuilder` is responsible for generating an HTML file that:
1. Loads necessary JavaScript files (compiled tests and dependencies)
2. Sets up the test bridge mode
3. Provides a UI for viewing test results

HTML runners can be generated using the `testHtml` task in sbt.

Sources: [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala:28-158](), [scripts/test-html.js:1-84](), [TESTING.md:1-67]()

### Special Considerations

#### ES Modules Testing

ES Modules require:
- A web server (direct file URLs don't work with modules)
- Browser support for ES modules
- Configuration in build settings:
  ```scala
  scalaJSLinkerConfig ~= (_.withModuleKind(ModuleKind.ESModule))
  ```

#### WebAssembly Testing

WebAssembly requires:
- ES module support
- Special browser flags for experimental features
- Configuration in build settings:
  ```scala
  set Global/enableWasmEverywhere := true
  ```

Sources: [TESTING.md:10-45]()

## Running Tests

### Using sbt

Tests can be run using standard sbt commands:

```
> test                       # Run all tests
> testOnly org.example.Test  # Run specific test
> testHtml                   # Generate HTML test runner
```

### Using Node.js with JSDOM

The framework includes a script (`scripts/test-html.js`) that uses Node.js with JSDOM to execute HTML test runners programmatically:

1. Starts a local Express server
2. Loads the HTML test runner in JSDOM
3. Waits for test completion
4. Reports test results

This approach is used internally for testing ES modules and other browser-specific features.

Sources: [scripts/test-html.js:1-84]()

## Handling Test Results

Test results are reported through:

1. **Console output**: Formatted with colors when supported
2. **SBT test events**: For integration with build tools
3. **HTML interface**: For tests run in browsers

The `Reporter` class is responsible for formatting and displaying test results with appropriate coloring, indentation, and error details.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala:19-246](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala:17-26](), [junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala:15-50]()

## Conclusion

The Scala.js Testing Framework provides a robust system for testing Scala.js applications across different JavaScript environments. It integrates with common testing libraries and supports both headless and browser-based testing. The architecture is designed to be extensible, allowing support for different test frameworks and JavaScript environments.

For information about the build system that drives the test execution, see [Build System](#5).

---

# Page: JUnit Support

# JUnit Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [junit-plugin/src/main/resources/scalac-plugin.xml](junit-plugin/src/main/resources/scalac-plugin.xml)
- [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala](junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala](junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala](junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala](junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala)

</details>



This document describes the JUnit testing support in Scala.js. It covers how JUnit tests are executed within the Scala.js environment, the architecture of the testing framework integration, and the special considerations for running JUnit tests in JavaScript environments. For information about JavaScript test environments used for running these tests, see [JavaScript Test Environments](#6.2).

## Overview

Scala.js provides JUnit support to allow developers to write and execute JUnit tests that run in JavaScript environments. The implementation bridges the gap between JUnit's Java-based testing paradigm and JavaScript execution environments, handling test discovery, lifecycle management, asynchronous test execution, and proper reporting of test results.

```mermaid
flowchart TD
    subgraph "SBT Testing Interface"
        framework["JUnitFramework"]
        runner["JUnitRunner"]
        task["JUnitTask"]
    end

    subgraph "Test Lifecycle"
        bootstrapper["Bootstrapper"]
        testMetadata["TestMetadata"]
    end

    subgraph "Reporting"
        reporter["Reporter"]
        event["JUnitEvent"]
    end

    framework --> runner
    runner --> task
    task --> bootstrapper
    bootstrapper --> testMetadata
    task --> reporter
    reporter --> event

    classDef default fill:#f5f5f5,stroke:#333,stroke-width:1px;
```

Sources: [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala]()

## Architecture

The JUnit support in Scala.js is implemented as a bridge between the SBT testing framework and JUnit. It consists of several key components that work together to discover, execute, and report test results.

### Core Components

```mermaid
classDiagram
    class JUnitFramework {
        +name(): String
        +fingerprints(): Array[Fingerprint]
        +runner(): Runner
    }
    
    class JUnitRunner {
        -args: Array[String]
        -remoteArgs: Array[String]
        -runSettings: RunSettings
        +tasks(taskDefs: Array[TaskDef]): Array[Task]
        +done(): String
    }
    
    class JUnitTask {
        -taskDef: TaskDef
        -runSettings: RunSettings
        +execute(eventHandler, loggers, continuation)
        -loadBootstrapper(reporter): Option[Bootstrapper]
        -executeTests(bootstrapper, reporter): Future[Unit]
        -executeTestMethod(bootstrapper, test, reporter): Future[Int]
    }
    
    class Bootstrapper {
        +beforeClass(): Unit
        +afterClass(): Unit
        +before(instance): Unit
        +after(instance): Unit
        +tests(): Array[TestMetadata]
        +invokeTest(instance, name): Future[Try[Unit]]
        +newInstance(): AnyRef
    }
    
    class TestMetadata {
        +name: String
        +ignored: Boolean
        +annotation: org.junit.Test
    }
    
    class Reporter {
        +reportRunStarted()
        +reportRunFinished(failed, ignored, total, timeInSeconds)
        +reportTestStarted(method)
        +reportTestFinished(method, succeeded, timeInSeconds)
        +reportErrors(prefix, method, timeInSeconds, errors)
    }
    
    JUnitFramework --> JUnitRunner : creates
    JUnitRunner --> JUnitTask : creates
    JUnitTask --> Bootstrapper : uses
    Bootstrapper --> TestMetadata : provides
    JUnitTask --> Reporter : reports through
```

Sources: [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala]()

### Component Descriptions

#### JUnitFramework

The entry point for the SBT testing framework. This class implements the SBT `Framework` interface and delegates to the actual Scala.js JUnit implementation. There are two implementations:

1. `com.novocode.junit.JUnitFramework` - A forwarder class for compatibility with the JVM JUnit framework name
2. `org.scalajs.junit.JUnitFramework` - The actual implementation

The framework creates runners that execute JUnit tests in JavaScript environments.

Sources: [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala]()

#### JUnitRunner

The runner implements the SBT `Runner` interface and creates a `JUnitTask` for each test class. It takes configuration through `RunSettings` and provides methods for serializing and deserializing tasks for distributed execution.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala]()

#### JUnitTask

This is the core class that handles the actual execution of JUnit tests. It:

1. Loads the test class bootstrapper using reflection
2. Executes the test lifecycle (beforeClass, before, test, after, afterClass)
3. Handles test failures, expected exceptions, and timeouts
4. Reports results through the `Reporter`

The task uses `Future[Try[Unit]]` for asynchronous execution of tests, which is a key difference from JVM JUnit. This allows tests to complete asynchronously, which is essential in a JavaScript environment.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala]()

#### Bootstrapper

The `Bootstrapper` trait defines methods for test lifecycle management and execution. It is generated by the Scala.js JUnit compiler plugin for each test class. The bootstrapper:

1. Provides methods for test lifecycle: beforeClass, afterClass, before, after
2. Returns metadata about available tests
3. Creates test instances
4. Invokes test methods

The bootstrapper is loaded at runtime through reflection and is specific to each test class.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala]()

#### TestMetadata

Contains metadata about a test method, including:
- The method name
- Whether the test is ignored
- The `@Test` annotation with configuration like timeout and expected exception

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala]()

#### Reporter

Handles reporting test results to the SBT testing framework and logging test output. It formats test names, exceptions, and stack traces for display and emits SBT test events.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant SBT as "SBT Test Framework"
    participant Framework as "JUnitFramework"
    participant Runner as "JUnitRunner"
    participant Task as "JUnitTask"
    participant Bootstrapper as "Bootstrapper"
    participant Reporter as "Reporter"
    
    SBT->>Framework: execute tests
    Framework->>Runner: create runner
    Runner->>Task: create task for each test class
    
    SBT->>Task: execute task
    Task->>Task: loadBootstrapper
    Task->>Bootstrapper: load via reflection
    
    Task->>Reporter: reportRunStarted
    
    Task->>Bootstrapper: beforeClass()
    
    loop For each test method
        Task->>Bootstrapper: newInstance()
        Task->>Bootstrapper: before(instance)
        Task->>Reporter: reportTestStarted
        
        Task->>Bootstrapper: invokeTest(instance, name)
        Bootstrapper-->>Task: Future[Try[Unit]]
        
        Task->>Bootstrapper: after(instance)
        Task->>Reporter: reportTestFinished/reportErrors
    end
    
    Task->>Bootstrapper: afterClass()
    Task->>Reporter: reportRunFinished
    
    Task-->>SBT: test results
```

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:42-52](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:55-97](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:99-133]()

## Asynchronous Test Execution

A significant difference between Scala.js JUnit and JVM JUnit is the asynchronous nature of test execution. The `invokeTest` method returns a `Future[Try[Unit]]`, allowing tests to complete asynchronously. This is essential for JavaScript environments where operations are often asynchronous.

The `JUnitTask` uses a combination of `Future` and `Try` to handle both asynchronous execution and proper propagation of exceptions:

```
Future[Try[Unit]]
```

This approach prevents Scala's Future implementation from wrapping exceptions (particularly `AssertionError`) in `ExecutionException`, which would hide the actual test failure.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:31-36](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:99-113]()

## JUnit Features Support

### Test Annotations

The Scala.js JUnit implementation supports standard JUnit annotations:

| Annotation | Support Level | Description |
|------------|---------------|-------------|
| `@Test` | Full | Marks a method as a test |
| `@Test(expected=...)` | Full | Specifies an expected exception |
| `@Test(timeout=...)` | Warning only | Timeouts are reported as warnings after test completion |
| `@Ignore` | Full | Marks a test to be skipped |
| `@Before` | Full | Method to run before each test |
| `@After` | Full | Method to run after each test |
| `@BeforeClass` | Full | Method to run once before all tests in a class |
| `@AfterClass` | Full | Method to run once after all tests in a class |

Note that timeouts work differently than in JVM JUnit due to JavaScript's single-threaded nature. Instead of forcibly terminating a test, they are reported as warnings after the test completes.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala:47-51](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:125-129](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:185-206]()

### Assumptions

The JUnit assumptions mechanism is supported through `AssumptionViolatedException`. When an assumption fails, it's reported as a skipped test rather than a failure.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:135-159]()

## Compiler Plugin Integration

Scala.js includes a compiler plugin that generates bootstrapper classes for JUnit test classes. The plugin is registered in the `scalac-plugin.xml` file and is automatically loaded when compiling Scala.js projects with JUnit support.

The bootstrapper class for a test class follows a naming convention:
```
[test class name]$scalajs$junit$bootstrapper$
```

This class is loaded at runtime via reflection and provides the bridge between the JUnit test framework and the actual test class.

Sources: [junit-plugin/src/main/resources/scalac-plugin.xml](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:162-183]()

## Reporting and Output

The `Reporter` class handles formatting and outputting test results. It provides:

1. Test progress reporting (started, finished, ignored)
2. Test failure reporting with stack traces
3. Colorized output (when supported)
4. SBT event emission for test reporting tools

Stack traces are processed to be more readable, hiding irrelevant JUnit implementation details and highlighting the actual test class.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala]()

## Configuration

Test execution can be configured through `RunSettings`, which provides options for:

- Color output
- Scala name decoding
- Verbosity level
- Assertion error logging
- Exception class logging

These settings affect how test results are reported but not how tests are executed.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala]()

## Usage Example

To use JUnit with Scala.js, add the following to your `build.sbt`:

```scala
libraryDependencies += "org.scala-js" %% "scalajs-junit-test-runtime" % scalaJSVersion % Test
testFrameworks += new TestFramework("com.novocode.junit.JUnitFramework")
```

Then write JUnit tests normally:

```scala
class MyTest {
  @Test
  def testSomething(): Unit = {
    assertEquals(2, 1 + 1)
  }
}
```

The tests will be executed in the JavaScript environment configured for your project.

## Limitations and Differences from JVM JUnit

1. Timeouts are reported as warnings after test completion instead of forcibly terminating tests
2. Asynchronous test execution means tests may complete in a different order than in JVM JUnit
3. All Scala.js limitations apply (no reflection, no threads, etc.)
4. Some JUnit extensions may not work due to the different execution environment

Despite these limitations, most standard JUnit test patterns work correctly in Scala.js.

---

# Page: JavaScript Test Environments

# JavaScript Test Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING.md](TESTING.md)
- [ir/shared/src/main/scala/org/scalajs/ir/UTF8String.scala](ir/shared/src/main/scala/org/scalajs/ir/UTF8String.scala)
- [javalib-ext-dummies/src/main/scala/java/text/DecimalFormat.scala](javalib-ext-dummies/src/main/scala/java/text/DecimalFormat.scala)
- [javalib-ext-dummies/src/main/scala/java/text/DecimalFormatSymbols.scala](javalib-ext-dummies/src/main/scala/java/text/DecimalFormatSymbols.scala)
- [javalib-ext-dummies/src/main/scala/java/text/Format.scala](javalib-ext-dummies/src/main/scala/java/text/Format.scala)
- [javalib-ext-dummies/src/main/scala/java/text/NumberFormat.scala](javalib-ext-dummies/src/main/scala/java/text/NumberFormat.scala)
- [javalib-ext-dummies/src/main/scala/java/util/Locale.scala](javalib-ext-dummies/src/main/scala/java/util/Locale.scala)
- [javalib/src/main/scala/java/net/URI.scala](javalib/src/main/scala/java/net/URI.scala)
- [javalib/src/main/scala/java/net/URLDecoder.scala](javalib/src/main/scala/java/net/URLDecoder.scala)
- [javalib/src/main/scala/java/util/Throwables.scala](javalib/src/main/scala/java/util/Throwables.scala)
- [junit-runtime/src/main/scala/org/junit/internal/ArrayComparisonFailure.scala](junit-runtime/src/main/scala/org/junit/internal/ArrayComparisonFailure.scala)
- [linker-interface/shared/src/main/scala/org/scalajs/linker/interface/Semantics.scala](linker-interface/shared/src/main/scala/org/scalajs/linker/interface/Semantics.scala)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [project/NodeJSEnvForcePolyfills.scala](project/NodeJSEnvForcePolyfills.scala)
- [scripts/test-html.js](scripts/test-html.js)
- [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala](test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala)
- [test-adapter/src/test/scala/org/scalajs/testing/adapter/HTMLRunnerBuilderTest.scala](test-adapter/src/test/scala/org/scalajs/testing/adapter/HTMLRunnerBuilderTest.scala)
- [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTestEx.scala](test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/lang/StringTestEx.scala)
- [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTestEx.scala](test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTestEx.scala)
- [test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/LocaleTest.scala](test-suite-ex/shared/src/test/scala/org/scalajs/testsuite/javalib/util/LocaleTest.scala)
- [test-suite/js/src/main/scala-ide-stubs/org/scalajs/testsuite/utils/BuildInfo.scala](test-suite/js/src/main/scala-ide-stubs/org/scalajs/testsuite/utils/BuildInfo.scala)
- [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala](test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala)
- [test-suite/jvm/src/main/scala/org/scalajs/testsuite/utils/Platform.scala](test-suite/jvm/src/main/scala/org/scalajs/testsuite/utils/Platform.scala)
- [test-suite/shared/src/test/require-jdk11/org/scalajs/testsuite/javalib/net/URLDecoderTestOnJDK11.scala](test-suite/shared/src/test/require-jdk11/org/scalajs/testsuite/javalib/net/URLDecoderTestOnJDK11.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URITest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URITest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URLDecoderTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/net/URLDecoderTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/FormatterTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/concurrent/ThreadLocalRandomTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/concurrent/ThreadLocalRandomTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexEngineTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/javalib/util/regex/RegexEngineTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BaseBufferTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BaseBufferTest.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferAdapter.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferAdapter.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferFactory.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/BufferFactory.scala)
- [test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/ByteBufferTest.scala](test-suite/shared/src/test/scala/org/scalajs/testsuite/niobuffer/ByteBufferTest.scala)

</details>



This page documents the JavaScript test environments used in Scala.js, which provide the runtime contexts for executing Scala.js tests. These environments simulate different JavaScript platforms and are essential for verifying that Scala.js code works correctly across various JavaScript execution contexts.

For information about the overall testing framework support, see [Testing Framework](#6).

## Overview of JavaScript Environments

JavaScript environments in Scala.js provide abstracted execution contexts that allow tests to run in different JavaScript engines. These environments handle the loading, execution, and result collection of tests.

```mermaid
flowchart TD
    jsEnv["JavaScript Environment (jsEnv)"]
    jsEnv --> nodeJSEnv["NodeJSEnv"]
    jsEnv --> jsdomEnv["JSDOMEnv"]
    jsEnv --> phantomEnv["PhantomJSEnv"]
    
    subgraph "Test Execution"
        testCode["Scala.js Test Code"]
        testCode --> testFramework["Test Framework"]
        testFramework --> jsEnv
        jsEnv --> testRunner["Test Runner"]
        testRunner --> testResults["Test Results"]
    end

    subgraph "Environment Features"
        nodeJSEnv -.- nodeFeatures["- Server-side JavaScript\n- Fast execution\n- Direct file system access"]
        jsdomEnv -.- jsdomFeatures["- Simulated browser API\n- DOM support\n- No visual rendering"]
        phantomEnv -.- phantomFeatures["- Legacy headless browser\n- Full browser environment\n- Visual output capabilities"]
    end
```

Sources: [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala](), [package.json]()

## Environment Types

Scala.js supports three main JavaScript environments for running tests:

| Environment | Description | Primary Use Cases | Dependencies |
|-------------|-------------|-------------------|--------------|
| NodeJSEnv | Server-side JavaScript environment | Unit tests, library testing | Node.js |
| JSDOMEnv | Browser-like environment with DOM API | DOM interaction testing | jsdom |
| PhantomJSEnv | Legacy headless browser environment | Legacy browser compatibility | PhantomJS |

### NodeJSEnv

NodeJSEnv runs tests in Node.js, providing a server-side JavaScript environment. It's the fastest environment and is used by default for most tests.

```mermaid
flowchart TD
    NodeJSEnv["NodeJSEnv"] --> NodeJS["Node.js Runtime"]
    NodeJS --> executionEngine["V8 JavaScript Engine"]
    NodeJSEnv --> runConfig["RunConfig"]
    NodeJSEnv --> inputFiles["Input Files"]
    
    inputFiles --> JSFiles["JavaScript Files"]
    inputFiles --> ESModules["ES Modules"]
    
    subgraph "Special Variants"
        direction LR
        NodeJSEnv --> NodeJSEnvForcePolyfills["NodeJSEnvForcePolyfills"]
        NodeJSEnvForcePolyfills -.- ESVersion["Specific ES Version Testing"]
    end
```

Sources: [project/NodeJSEnvForcePolyfills.scala](), [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala]()

The `NodeJSEnvForcePolyfills` variant forces the use of polyfills by deliberately disabling native implementations of certain ECMAScript features, which is useful for testing cross-browser compatibility and ensuring polyfills work correctly.

Key features of NodeJSEnv:
- Fastest test execution among the environments
- Direct file system access
- Support for ES modules (when configured)
- Source map support for better debugging

### JSDOMEnv

JSDOMEnv provides a simulated browser environment using jsdom, which implements web standards like the DOM, HTML, and CSS for use with Node.js.

```mermaid
flowchart TD
    JSDOMEnv["JSDOMEnv"] --> JSDOM["jsdom Library"]
    JSDOM --> virtualDOM["Virtual DOM Implementation"]
    JSDOM --> browserAPIs["Browser APIs"]
    JSDOMEnv --> config["Configuration"]
    
    browserAPIs --> DOM["DOM API"]
    browserAPIs --> window["window Object"]
    browserAPIs --> document["document Object"]
    
    subgraph "Limitations"
        direction LR
        JSDOM -.- noModules["No ES Module Support"]
        JSDOM -.- noCanvas["Limited Canvas Support"]
        JSDOM -.- noWebGL["No WebGL"]
    end
```

Sources: [package.json](), [scripts/test-html.js]()

JSDOMEnv is used for:
- Testing DOM interactions without a real browser
- Verifying browser API compatibility
- Running HTML-based tests in a CI environment

As noted in `TESTING.md`, jsdom doesn't yet support ES modules, requiring manual testing for module-based applications:

> HTML-Test Runner with Modules - Still manual, because jsdom does not support modules yet [jsdom/jsdom#2475](https://github.com/jsdom/jsdom/issues/2475).

### PhantomJSEnv

PhantomJSEnv uses PhantomJS, a headless WebKit browser that provides a full browser environment. While still supported, it's considered legacy as headless versions of modern browsers have largely replaced it.

## Platform Detection

Scala.js provides utilities for detecting the JavaScript environment and its capabilities in `Platform.scala`:

```scala
// Detect if running in Node.js
def executingInNodeJS: Boolean = {
  js.typeOf(js.Dynamic.global.process) != "undefined" &&
  !js.isUndefined(js.Dynamic.global.process.release) &&
  (js.Dynamic.global.process.release.name: Any) == "node"
}

// Check ECMAScript feature support
def jsSymbols: Boolean =
  assumeES2015 || js.typeOf(js.Dynamic.global.Symbol) != "undefined"

def typedArrays: Boolean =
  assumeES2015 || js.typeOf(js.Dynamic.global.Int32Array) != "undefined"
```

Sources: [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala:33-37](), [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala:48-55]()

## HTML Test Runner

The HTML Test Runner creates HTML files that can execute tests in a browser environment. This is particularly useful for:

1. Visual debugging of tests
2. Testing browser-specific features
3. Manual verification of WebAssembly or ES module tests

```mermaid
flowchart TD
    HTMLRunnerBuilder["HTMLRunnerBuilder"] --> createHTML["Create HTML file"]
    createHTML --> embedJS["Embed JavaScript files"]
    createHTML --> embedCSS["Embed CSS"]
    createHTML --> configureBridge["Configure Test Bridge"]
    
    embedJS --> scripts["JavaScript Scripts"]
    embedJS --> modules["ES Modules"]
    
    subgraph "Execution"
        htmlFile["HTML Test File"] --> browser["Web Browser"]
        htmlFile --> testServer["HTTP Server"]
        testServer --> remoteTest["Remote Testing"]
    end
```

Sources: [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala](), [TESTING.md]()

The HTML Test Runner is generated using `HTMLRunnerBuilder`, which:
1. Takes JavaScript files as input
2. Creates an HTML wrapper with test infrastructure
3. Embeds a test bridge for communication with test frameworks
4. Outputs a self-contained HTML file that can be opened in a browser

As noted in `TESTING.md`, certain tests require manual execution with the HTML Test Runner:
- Tests with ES modules
- Tests with WebAssembly

## JavaScript Environment Configuration

JavaScript environments are typically configured in sbt:

```scala
// Example configuration in build.sbt
jsEnv := new JSDOMEnv()

// With options
jsEnv := new NodeJSEnv(NodeJSEnv.Config()
  .withSourceMap(true)
  .withArgs(List("--max-old-space-size=4096")))

// Testing with forced polyfills for ES5
jsEnv := new NodeJSEnvForcePolyfills(ESVersion.ES5)
```

Common configuration options include:

| Option | Description | Applicable Environments |
|--------|-------------|-------------------------|
| sourceMap | Enable source map support | All |
| env | Environment variables | NodeJSEnv |
| args | Command-line arguments | NodeJSEnv |
| moduleName | Module name for CommonJS modules | NodeJSEnv, JSDOMEnv |
| vmArgs | JVM arguments (for Rhino) | - |

## Special Test Considerations

### ES Version Testing

The `NodeJSEnvForcePolyfills` environment can force polyfills for specific ECMAScript versions by deliberately disabling native implementations:

```scala
// Disable native ES2015 features
if (esVersion < ES2015) {
  script += """
    |delete Object.is;
    |delete Reflect.ownKeys;
    |delete Math.fround;
    |delete Math.imul;
    |...
    |delete global.Map;
    |delete global.Promise;
    |delete global.Set;
    |delete global.Symbol;
    |...
  """.stripMargin
}
```

Sources: [project/NodeJSEnvForcePolyfills.scala:46-80]()

### RegExp Feature Testing

Platform detection for RegExp features is performed with feature testing:

```scala
def regexFeatureTest(pattern: String, flags: String): Boolean = {
  try {
    new js.RegExp(pattern, flags)
    true
  } catch {
    case _: js.JavaScriptException => false
  }
}
```

Sources: [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala:118-125]()

## Integration with Test Frameworks

JavaScript environments integrate with testing frameworks through adapters that:
1. Execute test code in the JavaScript environment
2. Capture test results
3. Report results back to the build tool

The HTML Test Runner also provides a visual interface for test results when running in a browser.

Sources: [scripts/test-html.js](), [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala]()

## Environment-Specific Test Utilities

The `Platform` object provides utilities to adapt tests based on the current environment:

```scala
// Check if executing in JVM or JavaScript
final val executingInJVM = false

// Check for WebAssembly execution
def executingInWebAssembly: Boolean = BuildInfo.isWebAssembly

// Check for module type
def isNoModule: Boolean = BuildInfo.isNoModule
def isESModule: Boolean = BuildInfo.isESModule
def isCommonJSModule: Boolean = BuildInfo.isCommonJSModule
```

These utilities allow tests to adapt their behavior based on the runtime environment, making it possible to write tests that work across different platforms and JavaScript environments.

Sources: [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala:25-28](), [test-suite/js/src/main/scala/org/scalajs/testsuite/utils/Platform.scala:31-102]()