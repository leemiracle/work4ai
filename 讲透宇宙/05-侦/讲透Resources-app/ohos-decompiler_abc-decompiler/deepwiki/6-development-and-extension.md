<!-- source: DeepWiki mcp.deepwiki.com · repo ohos-decompiler/abc-decompiler · page 6 Development and Extension · fetched 2026-11-16 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/jadx-java.gradle.kts](buildSrc/src/main/kotlin/jadx-java.gradle.kts)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jadx-cli/build.gradle.kts](jadx-cli/build.gradle.kts)
- [jadx-core/build.gradle.kts](jadx-core/build.gradle.kts)
- [jadx-gui/build.gradle.kts](jadx-gui/build.gradle.kts)
- [jadx-plugins/jadx-dex-input/build.gradle.kts](jadx-plugins/jadx-dex-input/build.gradle.kts)
- [jadx-plugins/jadx-java-convert/build.gradle.kts](jadx-plugins/jadx-java-convert/build.gradle.kts)
- [jadx-plugins/jadx-kotlin-metadata/build.gradle.kts](jadx-plugins/jadx-kotlin-metadata/build.gradle.kts)
- [jadx-plugins/jadx-script/examples/build.gradle.kts](jadx-plugins/jadx-script/examples/build.gradle.kts)
- [jadx-plugins/jadx-script/jadx-script-ide/build.gradle.kts](jadx-plugins/jadx-script/jadx-script-ide/build.gradle.kts)
- [jadx-plugins/jadx-script/jadx-script-plugin/build.gradle.kts](jadx-plugins/jadx-script/jadx-script-plugin/build.gradle.kts)
- [jadx-plugins/jadx-script/jadx-script-runtime/build.gradle.kts](jadx-plugins/jadx-script/jadx-script-runtime/build.gradle.kts)
- [jadx-plugins/jadx-smali-input/build.gradle.kts](jadx-plugins/jadx-smali-input/build.gradle.kts)

</details>



This document provides resources and guidance for developers who want to extend or contribute to the ABC Decompiler project. It covers the project architecture, build system, extension mechanisms, and development workflow.

For information about the build system configuration in detail, see [Build System](#6.1). For information about the testing framework, see [Testing Framework](#6.2).

## Project Architecture

ABC Decompiler extends the Jadx decompiler framework to support Ark Bytecode (ABC) files used by HarmonyOS. The project follows a modular architecture that makes it extensible through plugins.

**Project Module Structure**

```mermaid
graph TD
    CoreEngine["Core Decompilation Engine<br>jadx-core"]
    CliInterface["Command Line Interface<br>jadx-cli"]
    GuiInterface["Graphical Interface<br>jadx-gui"]
    PluginSystem["Plugin System<br>jadx-plugins-tools"]

    CoreEngine --> CliInterface
    CoreEngine --> GuiInterface
    PluginSystem --> CoreEngine

    ABCSupport["ABC Support<br>abcde-jvm"]
    InputPlugins["Input Plugins<br>(dex, java, smali, etc.)"]
    ScriptingSupport["Scripting Support<br>jadx-script"]
    
    CoreEngine --> ABCSupport
    InputPlugins --> CoreEngine
    ScriptingSupport --> PluginSystem
```

Sources: [jadx-core/build.gradle.kts:1-31](), [jadx-cli/build.gradle.kts:1-48](), [jadx-gui/build.gradle.kts:1-145]()

### Module Structure

The project is organized into multiple modules, each with specific responsibilities:

| Module | Description |
|--------|-------------|
| jadx-core | Core decompilation engine including ABC support |
| jadx-cli | Command-line interface |
| jadx-gui | Graphical user interface |
| jadx-plugins | Extension modules (inputs, analysis, etc.) |
| jadx-commons | Shared utilities |
| buildSrc | Build system customization |

**Plugin Modules**

```mermaid
graph TD
    Plugins["jadx-plugins"]
    DexInput["jadx-dex-input<br>DEX format support"]
    JavaInput["jadx-java-input<br>Java class support"]
    SmaliInput["jadx-smali-input<br>Smali format support"]
    JavaConvert["jadx-java-convert<br>Java conversion"]
    KotlinMD["jadx-kotlin-metadata<br>Kotlin support"]
    Script["jadx-script<br>Scripting support"]
    
    Plugins --> DexInput
    Plugins --> JavaInput
    Plugins --> SmaliInput
    Plugins --> JavaConvert
    Plugins --> KotlinMD
    Plugins --> Script
    
    Script --> ScriptRuntime["jadx-script-runtime<br>Script API"]
    Script --> ScriptPlugin["jadx-script-plugin<br>Integration"]
    Script --> ScriptIDE["jadx-script-ide<br>Editor support"]
```

Sources: [jadx-plugins/jadx-dex-input/build.gradle.kts:1-20](), [jadx-plugins/jadx-smali-input/build.gradle.kts:1-15](), [jadx-plugins/jadx-java-convert/build.gradle.kts:1-14](), [jadx-plugins/jadx-kotlin-metadata/build.gradle.kts:1-16](), [jadx-plugins/jadx-script/jadx-script-runtime/build.gradle.kts:1-26](), [jadx-plugins/jadx-script/jadx-script-plugin/build.gradle.kts:1-18](), [jadx-plugins/jadx-script/jadx-script-ide/build.gradle.kts:1-17]()

## Build System

ABC Decompiler uses Gradle with Kotlin DSL (`.kts` files) for its build system. This section explains how to set up the development environment and build the project.

### Requirements

- Java Development Kit (JDK) 11 or newer
- Gradle (the wrapper is included in the repository)

Sources: [buildSrc/src/main/kotlin/jadx-java.gradle.kts:35-38]()

### Custom Gradle Plugins

The project uses custom Gradle plugins defined in the `buildSrc` directory to standardize build configurations:

```mermaid
graph TD
    BuildPlugins["Custom Build Plugins"]
    JavaPlugin["jadx-java<br>Base Java configuration"]
    LibraryPlugin["jadx-library<br>Library modules"]
    KotlinPlugin["jadx-kotlin<br>Kotlin support"]
    RewritePlugin["jadx-rewrite<br>Code generation"]
    
    BuildPlugins --> JavaPlugin
    JavaPlugin --> LibraryPlugin
    JavaPlugin --> KotlinPlugin
    JavaPlugin --> RewritePlugin
    
    LibraryPlugin --> CoreModule["jadx-core module"]
    LibraryPlugin --> PluginModules["Plugin modules"]
    KotlinPlugin --> ScriptModules["Script modules"]
    KotlinPlugin --> GuiModule["jadx-gui module"]
```

Sources: [buildSrc/build.gradle.kts:1-14](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:1-59]()

### Building the Project

To build the project from source:

```bash
# Clone the repository
git clone https://github.com/ohos-decompiler/abc-decompiler.git
cd abc-decompiler

# Build with Gradle wrapper
./gradlew build

# Build and run the GUI
./gradlew jadx-gui:run

# Create distribution packages
./gradlew dist
```

Sources: [gradlew:1-253](), [gradlew.bat:1-95](), [gradle/wrapper/gradle-wrapper.properties:1-9]()

## Extension Mechanisms

ABC Decompiler provides multiple ways to extend its functionality without modifying the core codebase.

### Plugin System

The plugin system is the primary extension mechanism, allowing you to add:

- Input format handlers (DEX, Smali, Java, ABC)
- Code transformations
- Analysis tools
- UI extensions

New plugins should follow the existing plugin structure, implementing the appropriate interfaces and registering with Java's ServiceLoader mechanism.

### Scripting Support

The jadx-script modules provide a powerful way to automate tasks or extend functionality using Kotlin scripts:

```mermaid
graph LR
    Script["User Script<br>.jadx.kts"]
    Runtime["ScriptRuntime<br>jadx-script-runtime"]
    Plugin["ScriptPlugin<br>jadx-script-plugin"]
    JadxAPI["Jadx API<br>jadx-core"]
    
    Script --> Runtime
    Runtime --> JadxAPI
    Plugin --> Runtime
    JadxAPI --> CoreEngine["Core Engine"]
```

The scripting environment includes:

- **jadx-script-runtime**: Core API for script execution
- **jadx-script-plugin**: Integration with the Jadx application
- **jadx-script-ide**: Editor support with auto-completion
- **Examples**: Sample scripts demonstrating common tasks

Sources: [jadx-plugins/jadx-script/jadx-script-runtime/build.gradle.kts:1-26](), [jadx-plugins/jadx-script/jadx-script-plugin/build.gradle.kts:1-18](), [jadx-plugins/jadx-script/jadx-script-ide/build.gradle.kts:1-17](), [jadx-plugins/jadx-script/examples/build.gradle.kts:1-31]()

## Developing Extensions

This section covers how to develop extensions for ABC Decompiler.

### Creating a Plugin

To create a new plugin:

1. Create a new Gradle module in the jadx-plugins directory
2. Apply the jadx-library plugin in your build file
3. Add dependencies on jadx-core and other required modules
4. Implement the appropriate plugin interfaces
5. Register your plugin using Java's ServiceLoader mechanism

Example of a minimal plugin build file:

```kotlin
plugins {
    id("jadx-library")
}

dependencies {
    api(project(":jadx-core"))
    // Additional dependencies as needed
}
```

### Writing Scripts

Scripts provide a lightweight way to extend functionality without creating a full plugin:

1. Create a Kotlin script file (`.jadx.kts`)
2. Use the Jadx API to manipulate code or automate tasks
3. Run the script through the GUI or CLI

Example script structure:

```kotlin
// Example.jadx.kts
@file:DependsOn("com.example:library:1.0.0")

import jadx.api.*
import jadx.core.dex.nodes.*

jadx {
    // Script implementation using Jadx API
}
```

Sources: [jadx-plugins/jadx-script/examples/build.gradle.kts:1-31]()

## GUI Extension Points

The jadx-gui module provides several extension points for enhancing the user interface:

1. **Custom views**: Add new panels or tabs to the GUI
2. **Context menu actions**: Add custom actions to the context menus
3. **Keyboard shortcuts**: Define new keyboard shortcuts for actions
4. **Theming**: Customize the application appearance

GUI extensions are typically implemented as plugins that register with the application at runtime.

Sources: [jadx-gui/build.gradle.kts:1-145]()

## Development Best Practices

When developing extensions for ABC Decompiler:

1. **Reuse existing code**: Look for similar functionality to build upon
2. **Respect the architecture**: Follow the established patterns and interfaces
3. **Write tests**: Ensure your extension works correctly with test cases
4. **Document your code**: Include JavaDoc comments and user documentation
5. **Maintain compatibility**: Consider the impact on existing functionality

### Project Structure Conventions

```
your-plugin/
├── build.gradle.kts       # Build configuration
├── src/
│   ├── main/
│   │   ├── java/          # Java source code
│   │   ├── kotlin/        # Kotlin source code (if applicable)
│   │   └── resources/     # Resource files
│   │       └── META-INF/services/  # ServiceLoader configuration
│   └── test/
│       ├── java/          # Test code
│       └── resources/     # Test resources
```

## Key Dependencies

ABC Decompiler leverages several key external dependencies:

| Dependency | Purpose |
|------------|---------|
| abcde-jvm | Ark Bytecode (ABC) parser and analyzer |
| smali-baksmali | Smali/DEX handling |
| kotlinx-metadata-jvm | Kotlin metadata processing |
| rsyntaxtextarea | Syntax highlighting in GUI |
| flatlaf | Modern UI look and feel |

Sources: [jadx-core/build.gradle.kts:8-10](), [jadx-plugins/jadx-dex-input/build.gradle.kts:8-13](), [jadx-gui/build.gradle.kts:31-37]()

## Version Compatibility

When extending ABC Decompiler, consider compatibility with:

1. **Java versions**: The project requires Java 11+ but aims to be compatible with newer versions
2. **HarmonyOS versions**: Different versions may use different ABC formats
3. **Upstream Jadx changes**: Keep track of changes in the upstream Jadx project

Sources: [buildSrc/src/main/kotlin/jadx-java.gradle.kts:35-38]()

## Contributing Guidelines

When contributing to the ABC Decompiler project:

1. Fork the repository
2. Create a feature branch for your changes
3. Follow the existing code style and conventions
4. Add tests for new functionality
5. Update documentation as needed
6. Submit a pull request with a clear description of the changes

The `.gitignore` file indicates which files should not be committed to the repository (build artifacts, IDE files, temporary files, etc.).

Sources: [.gitignore:1-40]()

## Resources for Developers

- [Architecture Overview](#1.1) - Understand the high-level system design
- [Build System](#6.1) - Learn about build configuration
- [Testing Framework](#6.2) - Understand the testing framework

---

