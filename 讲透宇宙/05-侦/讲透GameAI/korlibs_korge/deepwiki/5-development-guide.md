<!-- source: DeepWiki mcp.deepwiki.com · repo korlibs/korge · page 5 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- README.md
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt

</details>



This guide explains how to set up and maintain a development environment for contributing to or customizing the KorGE game engine. For information about using KorGE to develop games, see the other documentation sections.

## Setting Up the Development Environment

This section covers how to set up your environment for developing KorGE itself.

### Prerequisites

To work with the KorGE codebase, you'll need:

| Requirement | Version | Notes |
|-------------|---------|-------|
| JDK | 21+ | Zulu JDK recommended |
| Gradle | 8.6+ | Included with the project wrapper |
| Git | Latest | For source control |
| IntelliJ IDEA | Latest | Recommended IDE |
| Android SDK | Latest | For Android target development |
| Xcode | Latest | For iOS target development (macOS only) |
| Node.js | 20.x+ | For JavaScript target |
| Deno | 1.44+ | For JS/Deno testing |

Sources: [.github/workflows/TEST.yml:18-19](), [.github/workflows/DEPLOY.yml:20-21]()

### Getting the Source Code

Clone the KorGE repository:

```bash
git clone https://github.com/korlibs/korge.git
cd korge
```

### Building the Project

After cloning, run the following command to build the project:

```bash
./gradlew
```

To publish KorGE to your local Maven repository for testing in other projects:

```bash
./gradlew publishToMavenLocal
```

When using locally published versions, reference version `999.0.0.999` in your projects.

Sources: [README.md:57-59]()

## Development Workflow

This section explains the typical workflow for developing KorGE features and fixing issues.

### Project Structure

```mermaid
flowchart TD
    subgraph "KorGE Repository"
        A["korge-core"] --- B["Core Engine"]
        C["buildSrc"] --- D["Gradle Plugins"]
        E["korge-sandbox"] --- F["Testing Environment"]
        G["e2e"] --- H["End-to-End Tests"]
        I["korio"] --- J["I/O Library"]
        K["korim"] --- L["Image Library"]
        M["korau"] --- N["Audio Library"]
        O["korma"] --- P["Math Library"]
    end
```

Sources: [README.md:20-41]()

### Sandbox Development

KorGE includes a sandbox module for rapid experimentation and testing:

```bash
# Run on JVM
./gradlew :korge-sandbox:runJvm

# Run on JavaScript
./gradlew :korge-sandbox:runJs

# Run on Android
./gradlew :korge-sandbox:runAndroidRelease

# Run on iOS (macOS only)
./gradlew :korge-sandbox:runIosDeviceRelease
```

The sandbox uses the `Main.kt` file in `korge-sandbox/src/commonMain/kotlin/` as the entry point.

Sources: [README.md:64-71]()

### Hot Reloading

KorGE features a powerful hot reloading mechanism that allows you to see changes immediately without restarting the application.

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant IDE as "IDE/Editor"
    participant GW as "Gradle Watcher"
    participant RA as "Reload Agent"
    participant KE as "KorGE Engine"
    
    D->>IDE: Modifies source code
    IDE->>GW: Saves file
    GW->>GW: Detects file change
    GW->>GW: Recompiles Kotlin code
    GW->>RA: Notifies of new classes
    RA->>KE: Redefines classes
    KE->>D: Updates UI/game
```

The hot reloading system works by:
1. Running a Gradle task in watch mode to detect changes
2. Using a Java agent to reload modified classes
3. Applying changes to the running application

Key components:
- `KorgeJavaExecWithAutoreload` - Java exec task with hot reloading capabilities
- `korge-reload-agent` - Java agent for class redefinition
- Gradle configuration cache for faster incremental builds

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-119](), [e2e/e2e-test-multi/gradle.properties:1-2]()

### Running in Headless Mode

For CI/CD environments or automated testing, you can run KorGE in headless mode by setting the `KORGE_HEADLESS` environment variable:

```bash
KORGE_HEADLESS=true ./gradlew :korge-sandbox:runJvm
```

This uses the `AwtOffscreenGameWindow` implementation instead of the standard window.

Sources: [korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt:6-8]()

## Testing

KorGE has a comprehensive testing system covering multiple platforms.

### End-to-End Testing

The `e2e` directory contains end-to-end tests that verify KorGE works correctly across various scenarios.

```mermaid
flowchart LR
    subgraph "Testing Framework"
        A["TEST.yml"] --> B["Platform Tests"]
        B --> C["iOS Tests"]
        B --> D["JS/Wasm Tests"]
        B --> E["Android Tests"]
        B --> F["JVM Tests"]
        
        G["e2e-test"] --> H["Reference Tests"]
        I["e2e-test-multi"] --> J["Multi-module Tests"]
        J --> K["Hot Reload Tests"]
        J --> L["Fat JAR Tests"]
    end
```

The testing workflow ensures KorGE works consistently across:
- JVM (Windows, macOS, Linux)
- JavaScript and WebAssembly
- Android
- iOS

Sources: [.github/workflows/TEST.yml:22-70](), [e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt:1-17]()

### Running Tests

To run tests for specific platforms:

```bash
# Run JVM tests
./gradlew jvmTest

# Run JS tests
./gradlew jsTest

# Run WebAssembly tests
./gradlew wasmJsTest

# Run Android tests (requires emulator or device)
./gradlew connectedCheck
```

Sources: [.github/workflows/TEST.yml:53]()

## Contributing to KorGE

### CI/CD Pipeline

KorGE uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["Push to Repository"] --> B["TEST.yml"]
        C["Tag Release"] --> D["DEPLOY.yml"]
        
        B --> E["Run Tests"]
        B --> F["Compile Classes"]
        B --> G["Check E2E Tests"]
        
        D --> H["Publish to Maven Local"]
        D --> I["Generate Artifacts"]
        D --> J["Publish to Maven Central"]
        D --> K["Create GitHub Release"]
    end
```

Key workflows:
- `TEST.yml` - Runs tests on all platforms
- `DEPLOY.yml` - Publishes releases to Maven Central and GitHub

Sources: [.github/workflows/TEST.yml:1-71](), [.github/workflows/DEPLOY.yml:1-45]()

### Release Process

Releases are triggered by pushing a tag with format `vX.Y.Z`, which activates the deployment workflow. The workflow:

1. Builds the project
2. Publishes to Maven Local for verification
3. Creates a Maven Central staging repository
4. Publishes all artifacts
5. Releases the staged repository
6. Creates a GitHub release with archived artifacts

Sources: [.github/workflows/DEPLOY.yml:3-45]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Gradle build fails | Run `./gradlew --stacktrace` for more information |
| Hot reload not working | Check that your IDE is saving files and the Gradle watcher is running |
| Android build issues | Ensure Android SDK is properly installed and configured |
| iOS build issues | Verify Xcode is installed (macOS only) |
| OpenGL errors | Check graphics drivers and consider using software rendering with `LIBGL_ALWAYS_SOFTWARE=true` |

Sources: [.github/workflows/TEST.yml:52-53]()

### Temporary Files & Directories

The build process generates several temporary files and directories that are ignored by Git:

```
.idea            - IntelliJ IDEA project files
.gradle          - Gradle cache and temporary files
build/           - Build output directory
*.iml, *.ipr, *.iws - IntelliJ project files
local.properties - Local configuration properties
```

Sources: [.gitignore:1-26]()

## Recommended Development Setup

For the most productive development experience:

1. Use IntelliJ IDEA with the Kotlin plugin
2. Enable Gradle configuration cache for faster builds
3. Use the sandbox module for feature experimentation
4. Run tests on JVM first, then expand to other platforms
5. Utilize hot reloading for rapid iteration

Sources: [e2e/e2e-test-multi/gradle.properties:1-2](), [README.md:64-71]()

---

