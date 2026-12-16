<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · extra page JVM Language Servers · fetched 2026-11-19 -->

# JVM Language Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/050_configuration.md](docs/02-usage/050_configuration.md)
- [docs/03-special-guides/scala_setup_guide_for_serena.md](docs/03-special-guides/scala_setup_guide_for_serena.md)
- [scripts/update_downloaded_dependency_hashes.py](scripts/update_downloaded_dependency_hashes.py)
- [src/serena/jetbrains/jetbrains_backend.py](src/serena/jetbrains/jetbrains_backend.py)
- [src/serena/jetbrains/launch_coordinator.py](src/serena/jetbrains/launch_coordinator.py)
- [src/serena/language_backend.py](src/serena/language_backend.py)
- [src/serena/lsp/lsp_backend.py](src/serena/lsp/lsp_backend.py)
- [src/serena/olb/olb_jvm_backend.py](src/serena/olb/olb_jvm_backend.py)
- [src/solidlsp/language_servers/eclipse_jdtls.py](src/solidlsp/language_servers/eclipse_jdtls.py)
- [src/solidlsp/language_servers/groovy_language_server.py](src/solidlsp/language_servers/groovy_language_server.py)
- [src/solidlsp/language_servers/kotlin_language_server.py](src/solidlsp/language_servers/kotlin_language_server.py)
- [src/solidlsp/language_servers/scala_language_server.py](src/solidlsp/language_servers/scala_language_server.py)
- [src/solidlsp/resources/downloaded_dependency_hashes.json](src/solidlsp/resources/downloaded_dependency_hashes.json)
- [test/solidlsp/java/test_jdtls_path_resolution.py](test/solidlsp/java/test_jdtls_path_resolution.py)
- [test/solidlsp/kotlin/test_kotlin_basic.py](test/solidlsp/kotlin/test_kotlin_basic.py)
- [test/solidlsp/kotlin/test_kotlin_dependency_provider.py](test/solidlsp/kotlin/test_kotlin_dependency_provider.py)
- [test/solidlsp/kotlin/test_kotlin_diagnostics.py](test/solidlsp/kotlin/test_kotlin_diagnostics.py)
- [test/solidlsp/kotlin/test_kotlin_startup.py](test/solidlsp/kotlin/test_kotlin_startup.py)
- [test/solidlsp/scala/test_scala_build_roots.py](test/solidlsp/scala/test_scala_build_roots.py)
- [test/solidlsp/scala/test_scala_indexing_progress.py](test/solidlsp/scala/test_scala_indexing_progress.py)
- [test/solidlsp/scala/test_scala_show_message_request.py](test/solidlsp/scala/test_scala_show_message_request.py)
- [test/solidlsp/test_scala_bloop_cleanup.py](test/solidlsp/test_scala_bloop_cleanup.py)

</details>



## Purpose and Scope
This page details the integration of Java, Kotlin, Scala, Groovy, and the OLB JVM language backends within Serena's `solidlsp` framework and language server management layer. It covers concrete server implementations, installation modes, JDK discovery mechanisms, build server coordination (such as Bloop for Scala), and IntelliJ system directory isolation.

Sources: `src/solidlsp/language_servers/eclipse_jdtls.py:1-150`, `src/solidlsp/language_servers/kotlin_language_server.py:1-150`, `src/solidlsp/language_servers/scala_language_server.py:1-169`, `src/serena/olb/olb_jvm_backend.py:1-72`

---

## 1. Eclipse JDTLS Integration
The Eclipse Java Development Tools Language Server (`EclipseJDTLS`) provides code intelligence for Java projects. It supports two distinct operational modes determined by configuration parameters in `ls_specific_settings`.

### Managed VSIX vs. Upstream Mode
1. **Default vscode-java VSIX Mode**: Serena automatically downloads a platform-specific `vscode-java` VSIX bundle containing JDTLS, a bundled JDK 21+, and Lombok, along with a Gradle distribution.
2. **Upstream JDTLS Mode**: Activated when both `jdtls_path` and `lombok_path` are specified in `ls_specific_settings`. Serena bypasses downloads and uses an external JDTLS root and system-provided JDK. Maven projects leverage the bundled `m2e` extension, while Gradle projects utilize `./gradlew` or Buildship discovery.

### JDK Discovery and Runtime Paths
`EclipseJDTLS` enforces a minimum JDK version (`JDTLS_MIN_JDK_VERSION = 21`) to execute the server JVM. Runtime parameters are structured via `RuntimeDependencyPaths`:
- `jre_path` / `jre_home_path`: Points to the resolved JDK 21+ binary and home.
- `lombok_jar_path`: Injects Lombok bytecode transformations into the JDTLS launch arguments via `-javaagent`.
- `gradle_java_home`: Manages separate JDK configurations for Gradle build imports vs. the server JVM itself, respecting `use_system_java_home` and environment overrides.

```mermaid
graph TD
    Start["EclipseJDTLS.start_server"] --> ModeCheck{"Upstream Path Set?"}
    ModeCheck -- "Yes" --> Upstream["Configure Upstream JDTLS & System JDK"]
    ModeCheck -- "No" --> Managed["Download vscode-java VSIX & Bundled JRE"]
    Upstream --> Runtime["Initialize RuntimeDependencyPaths"]
    Managed --> Runtime
    Runtime --> Launch["Spawn JDTLS JVM with Lombok Agent & Heap Limits"]

    sub: "Code Entities"
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Start,Upstream,Managed,Runtime,Launch code;
```
*Figure 1: Eclipse JDTLS configuration routing and runtime path initialization.*

Sources: `src/solidlsp/language_servers/eclipse_jdtls.py:41-150`, `test/solidlsp/java/test_jdtls_path_resolution.py:1-120`

---

## 2. Kotlin Language Server (`KotlinLanguageServer`)
The Kotlin Language Server (`KotlinLanguageServer`) is built on IntelliJ's platform and coordinates indexing and diagnostics through a dedicated lifecycle manager.

### Version Pinning and Artifacts
Kotlin LSP versions are pinned via `INITIAL_KOTLIN_LSP_VERSION` and `DEFAULT_KOTLIN_LSP_VERSION`. Modern releases bundle a JetBrains Runtime (JBR) and launch via `intellij-server` with `--stdio`.

### IntelliJ System Directory Isolation
Because Kotlin LSP runs on the IntelliJ platform, each instance normally creates a temporary `idea-system` directory under `/tmp` that is never reclaimed, risking RAM exhaustion. `KotlinLanguageServer.DependencyProvider` solves this via `_claim_storage_dir`:
1. It attempts to acquire a non-blocking file lock on a deterministic per-project cache directory (`kotlin-lsp-system`).
2. If another concurrent Serena instance holds the lock, it falls back to a unique instance-specific storage directory (`-instance-...`) to prevent index contention.
3. Fallback directories are automatically cleaned up when the lock is released.

```mermaid
graph TD
    Claim["DependencyProvider._claim_storage_dir"] --> TryLock{"Acquire FileLock on project-cache"}
    TryLock -- "Success" --> Reuse["Use Deterministic Storage Dir"]
    TryLock -- "Locked" --> Fallback["Create Unique Instance Storage Dir"]
    Fallback --> SystemDir["Set idea.system.path to kotlin-lsp-system"]
    Reuse --> SystemDir

    sub: "Code Entities"
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Claim,TryLock,Reuse,Fallback,SystemDir code;
```
*Figure 2: Kotlin LSP storage directory locking and instance isolation.*

Sources: `src/solidlsp/language_servers/kotlin_language_server.py:1-150`, `test/solidlsp/kotlin/test_kotlin_dependency_provider.py:1-169`

---

## 3. Scala Language Server (`scala_language_server.py`)
Scala support is provided by the Metals language server, which coordinates with a Build Server Protocol (BSP) server such as Bloop.

### Build Root Detection and Prompt Automation
Metals operates on build roots rather than raw repository roots. Serena scans for build marker files (`BUILD_ROOT_MARKER_FILES` like `build.sbt`, `pom.xml`, `build.sc`, `MODULE.bazel`) up to `project_root_scan_depth = 3`. 

To prevent un-imported workspaces from locking up the agent, `MetalsProgressTracker` and prompt handlers intercept `window/showMessageRequest` requests, automatically approving trusted build actions (`BUILD_IMPORT_PROMPT_ACTIONS`: `"Import build"`, `"Import changes"`, `"Connect"`).

### H2 Database and Stale Locks
When running alongside other IDE instances (e.g., VS Code with the Metals extension), Metals shares a Bloop build server and coordinates database access via H2 `AUTO_SERVER` mode (`.metals/metals.mv.db`). If a previous instance crashes, stale lock files (`.metals/metals.mv.db.lock.db`) are automatically cleaned up according to `on_stale_lock` (`"auto-clean"`).

```mermaid
graph TD
    Init["MetalsLanguageServer.initialize"] --> Scan["Scan for Build Root Markers"]
    Scan --> StartServer["Spawn Metals Process via Coursier"]
    StartServer --> Prompt["Intercept window/showMessageRequest"]
    Prompt --> CheckAction{"Matches BUILD_IMPORT_PROMPT_ACTIONS?"}
    CheckAction -- "Yes" --> AutoApprove["Send Affirmative Response"]
    CheckAction -- "No" --> Dismiss["Log and Dismiss Prompt"]
    AutoApprove --> Tracker["MetalsProgressTracker Awaits SemanticDB"]

    sub: "Code Entities"
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Init,Scan,StartServer,Prompt,CheckAction,AutoApprove,Dismiss,Tracker code;
```
*Figure 3: Scala Metals server initialization, prompt interception, and progress tracking.*

Sources: `src/solidlsp/language_servers/scala_language_server.py:1-169`, `docs/03-special-guides/scala_setup_guide_for_serena.md:1-135`

---

## 4. Groovy Language Server
Groovy integration is handled via `groovy_language_server.py`, wrapping standard Groovy LSP distributions to deliver AST-based completions, formatting, and symbol navigation across Groovy source trees and Gradle build scripts.

Sources: `src/solidlsp/language_servers/groovy_language_server.py:1-50`

---

## 5. Oraios JVM Language Backend (`olb_jvm_backend.py`)
The Oraios Language Backend (`OraiosJVMLanguageBackend`) provides an alternative backend for JVM languages (Java, Kotlin, Groovy) that interfaces directly with the `olb` CLI tool as a drop-in replacement for the JetBrains backend.

### Key Components and Lifecycle
- `_check_olb_installed()`: Verifies that the `olb` executable is available on `PATH`, instructing users to install it via `uv tool install olb-cli` and `olb install jvm`.
- `_init_project_ide_launch(agent)`: Executes `olb start jvm` and coordinates with `launch_coordinator` to attach to the running IDE server.
- `shutdown_active_project(project, timeout)`: Terminates the project's IDE instance by issuing `olb stop --lb jvm <project_root>` with subprocess timeout constraints.

Sources: `src/serena/olb/olb_jvm_backend.py:1-72`, `src/serena/jetbrains/jetbrains_backend.py:1-92`, `src/serena/language_backend.py:1-170`

---

