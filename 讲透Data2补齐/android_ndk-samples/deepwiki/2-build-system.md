<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 2 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitmap-plasma/app/build.gradle](bitmap-plasma/app/build.gradle)
- [endless-tunnel/app/build.gradle](endless-tunnel/app/build.gradle)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [hello-gl2/app/build.gradle](hello-gl2/app/build.gradle)
- [hello-jni/app/build.gradle](hello-jni/app/build.gradle)
- [hello-vulkan/app/build.gradle](hello-vulkan/app/build.gradle)
- [native-activity/app/build.gradle](native-activity/app/build.gradle)
- [native-audio/app/build.gradle](native-audio/app/build.gradle)
- [native-codec/app/build.gradle](native-codec/app/build.gradle)
- [settings.gradle](settings.gradle)

</details>



The Build System provides a unified Gradle and CMake infrastructure across all sample applications in the repository. It standardizes dependency resolution, build configurations, and native compilation flags.

For comprehensive technical details, refer to the child pages:
- [Dependency Management](#2.1)
- [Convention Plugins](#2.2)
- [CMake Integration](#2.3)
- [CI/CD and Code Quality](#2.4)

Sources: [settings.gradle:1-49](), [gradle/libs.versions.toml:1-63]()

## 2.1 Dependency Management

Dependency and version management across all modules is centralized through Gradle's version catalog feature (`libs.versions.toml`) and repository resolution policies defined in `settings.gradle`. Native dependencies (such as `googletest`, `curl`, and `jsoncpp`) are integrated using Prefab.

For detailed documentation on version catalogs, module inclusion, repository resolution, and Prefab integration, see [Dependency Management](#2.1).

```mermaid
graph TD
    subgraph "Dependency Resolution Space"
        SG["settings.gradle:1-21"] -->|Configures| DRM["dependencyResolutionManagement"]
        VT["gradle/libs.versions.toml:1-64"] -->|Defines versions| LIBS["libs libraries"]
        BDG["hello-jni/app/build.gradle:30-34"] -->|Consumes| LIBS
    end
```
Sources: [settings.gradle:1-21](), [gradle/libs.versions.toml:1-63](), [hello-jni/app/build.gradle:30-34]()

## 2.2 Convention Plugins

To eliminate boilerplate across multiple sample applications, custom convention plugins are housed under `build-logic`. These plugins automatically configure the Android application and library modules, setting up compile SDK versions, NDK toolchain versions, ABI filters, and debug symbol preservation.

For full details on convention plugin implementations, `Versions.kt` constants, and ABI configurations, see [Convention Plugins](#2.2).

```mermaid
graph TD
    subgraph "Convention Plugin Mapping Space"
        CP["ndksamples.android.application"] -->|Applied in| APP["hello-jni/app/build.gradle:1-4"]
        CP -->|Applied in| NACT["native-activity/app/build.gradle:1-3"]
        CP -->|Applied in| NAUD["native-audio/app/build.gradle:1-3"]
    end
```
Sources: [hello-jni/app/build.gradle:1-4](), [native-activity/app/build.gradle:1-3](), [native-audio/app/build.gradle:1-3]()

## 2.3 CMake Integration

Native C/C++ code compilation for each sample is driven by `externalNativeBuild` blocks pointing to per-sample `CMakeLists.txt` files. Common build arguments, such as `ANDROID_STL` configurations (`c++_static` or `c++_shared`), are passed directly into the CMake invocation.

For deep dives into `externalNativeBuild`, `cmake/AppLibrary.cmake`, whole-archive linking, and STL choices, see [CMake Integration](#2.3).

```mermaid
graph TD
    subgraph "CMake Integration Space"
        ENB["hello-vulkan/app/build.gradle:29-34"] -->|Passes arguments| CMA["-DANDROID_STL=c++_shared"]
        ENB2["native-activity/app/build.gradle:17-21"] -->|Passes arguments| CMA2["-DANDROID_STL=c++_static"]
        PATH["hello-jni/app/build.gradle:15-19"] -->|Locates| CML["src/main/cpp/CMakeLists.txt"]
    end
```
Sources: [hello-vulkan/app/build.gradle:29-34](), [native-activity/app/build.gradle:17-21](), [hello-jni/app/build.gradle:15-19]()

## 2.4 CI/CD and Code Quality

Continuous integration workflows and code quality standards (such as formatting via clang-format and pre-commit hooks) ensure that all samples remain buildable and consistent across updates.

For instructions on CI workflows, contribution guidelines, and the complete Gradle DSL reference, see [CI/CD and Code Quality](#2.4).

```mermaid
graph TD
    subgraph "Quality and CI Space"
        SG2["settings.gradle:24-50"] -->|Includes modules| MODS["All Sample Modules"]
        MODS -->|Validated by| GH["GitHub Actions Workflow"]
    end
```
Sources: [settings.gradle:24-49]()

---

