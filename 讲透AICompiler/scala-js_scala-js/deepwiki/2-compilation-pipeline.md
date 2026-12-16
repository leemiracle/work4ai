<!-- source: DeepWiki mcp.deepwiki.com · repo scala-js/scala-js · page 2 Compilation Pipeline · fetched 2026-11-17 -->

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

