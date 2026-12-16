<!-- source: DeepWiki mcp.deepwiki.com · repo scala-js/scala-js · page 5 Build System · fetched 2026-11-17 -->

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

