# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [app/android/gradle.properties](app/android/gradle.properties)
- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/assets/skills/dsh-go-guide/en-10-settings.md](app/assets/skills/dsh-go-guide/en-10-settings.md)
- [app/assets/skills/dsh-go-guide/zh-10-settings.md](app/assets/skills/dsh-go-guide/zh-10-settings.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/assets/qr-wechat-en-dark.webp](docs/assets/qr-wechat-en-dark.webp)
- [docs/assets/qr-wechat-en-light.webp](docs/assets/qr-wechat-en-light.webp)
- [docs/assets/qr-wechat-zh-dark.webp](docs/assets/qr-wechat-zh-dark.webp)
- [docs/assets/qr-wechat-zh-light.webp](docs/assets/qr-wechat-zh-light.webp)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [docs/guide/en/10-settings.md](docs/guide/en/10-settings.md)
- [docs/guide/zh/10-settings.md](docs/guide/zh/10-settings.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)
- [site/home/dist/site-config.js](site/home/dist/site-config.js)
- [tooling/release_assets.py](tooling/release_assets.py)
- [tooling/test_release_assets.py](tooling/test_release_assets.py)

</details>



DSH Go is an unofficial Android client and remote driver for DeepSeek Harness (DSH). It enables users to execute DeepSeek Harness locally on their Android devices via a self-contained proot Linux environment, or to remotely drive a DeepSeek Harness instance running on a computer over encrypted transports. 

Sources: `README.en.md:13-14()`, `README.md:13-14()`

## Repository Topology

The `dsh-go` repository is organized into distinct subdirectories that isolate the Flutter client application, native Android integrations, Linux runtime bundle, SDKs, services, and tooling.

| Directory | Code Entity / Role | Description |
| --- | --- | --- |
| `app/` | `dsh_app` (`app/pubspec.yaml:1-5()`) | The main Flutter application containing the UI, Riverpod state management, local l10n, and Android native Kotlin host code. |
| `packages/` | `dsh_client`, `dsh_remote` (`app/pubspec.yaml:56-59()`) | Reusable Dart libraries for RPC/mux engine communication and encrypted remote host connectivity. |
| `runtime/` | `runtime/build-runtime.sh()` | Build pipeline for the rootfs Linux runtime bundle, engine patches, and boot cache utilities. |
| `services/` | Cloudflare Worker (`services/`) | Backend infrastructure code for hosted encrypted conversation sharing, release feeds, and static assets. |
| `sdk/` | `sdk/plugin-kit` (`app/pubspec.yaml:148-151()`) | Plugin development toolkit providing schemas, UI primitives, and CLI builders for custom plugins. |
| `market/` | Plugin Market (`market/`) | Index definitions, validation scripts, and risk flags for the plugin ecosystem. |
| `site/` | Static Documentation (`site/`) | Documentation site publishing artifacts and configurations (`site/home/dist/site-config.js()`). |
| `tooling/` | `tooling/release_assets.py()`, `tooling/test_release_assets.py()` | Build orchestration,APK delta generation, toolchain setup, and release asset management. |

Sources: `app/pubspec.yaml:1-163()`, `tooling/release_assets.py:39-48()`

## System Integration and Architecture

The following diagram bridges natural language functional concepts to their concrete code entities within the repository topology.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Flutter Client App"]
        Native["Android Native Bridge"]
        Runtime["Linux proot Runtime"]
        Remote["Remote Host Connectivity"]
    end

    subgraph "Code Entity Space"
        DApp["dsh_app (`app/`)"]
        Main["MainActivity (`app/android/...`)"]
        Proc["DshProcess (`runtime/`)"]
        RemotePkg["dsh_remote (`packages/dsh_remote`)"]
    end

    UI --> DApp
    Native --> Main
    Runtime --> Proc
    Remote --> RemotePkg
```
Sources: `app/pubspec.yaml:56-65()`, `tooling/release_assets.py:39-42()`

## Child Pages Overview

For further details on building, setting up, and exploring the architectural internals of DSH Go, consult the child pages:

- [Getting Started and Build Toolchain](#1.1) — Covers setting up JDK, Flutter, and the Android SDK via `tooling/setup-toolchain.sh`, building runtime bundles, compiling APKs, and repository contribution workflows.
- [Application Architecture](#1.2) — Covers the end-to-end execution flow spanning the Flutter/Riverpod UI layer (`app.dart`), Kotlin native plugins over MethodChannels, the proot Linux guest container, and entry points (`MainActivity`).

Sources: `app/pubspec.yaml:20-24()`, `tooling/release_assets.py:2-15()`

---

# Page: Getting Started and Build Toolchain

# Getting Started and Build Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/audit/SKILL.md](.agents/skills/audit/SKILL.md)
- [.agents/skills/bug/SKILL.md](.agents/skills/bug/SKILL.md)
- [.agents/skills/pr/SKILL.md](.agents/skills/pr/SKILL.md)
- [.agents/skills/review/SKILL.md](.agents/skills/review/SKILL.md)
- [.agents/skills/review/references/contract-gates.md](.agents/skills/review/references/contract-gates.md)
- [.agents/skills/review/references/redlines.md](.agents/skills/review/references/redlines.md)
- [.agents/skills/review/references/report-contract.md](.agents/skills/review/references/report-contract.md)
- [.agents/skills/review/references/verification-map.md](.agents/skills/review/references/verification-map.md)
- [.agents/skills/vuln-check/SKILL.md](.agents/skills/vuln-check/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/scripts/pr-intake/allowlist.mjs](.github/scripts/pr-intake/allowlist.mjs)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [app/android/app/build.gradle.kts](app/android/app/build.gradle.kts)
- [app/test/remote/traffic/fake_host.dart](app/test/remote/traffic/fake_host.dart)
- [app/test/remote/traffic/remote_traffic_test.dart](app/test/remote/traffic/remote_traffic_test.dart)
- [app/test/remote/traffic/traffic_meter.dart](app/test/remote/traffic/traffic_meter.dart)
- [docs/assets/qr-wechat-en-dark.webp](docs/assets/qr-wechat-en-dark.webp)
- [docs/assets/qr-wechat-en-light.webp](docs/assets/qr-wechat-en-light.webp)
- [docs/assets/qr-wechat-zh-dark.webp](docs/assets/qr-wechat-zh-dark.webp)
- [docs/assets/qr-wechat-zh-light.webp](docs/assets/qr-wechat-zh-light.webp)
- [docs/roadmap.md](docs/roadmap.md)
- [site/home/dist/site-config.js](site/home/dist/site-config.js)

</details>



## Overview and Scope

This page covers the initial environment setup, developer toolchain configuration, runtime bundle generation, Android APK compilation workflows, and repository contribution conventions for `dsh-Go`. Developers setting up a local workspace or working with CI pipelines will interact directly with the build toolchain, Gradle configurations, and repository-level automation agents.

---

## Toolchain and SDK Setup

Setting up the host development environment requires matching specific JDK, Android SDK, and Flutter SDK versions. The build framework relies on helper tooling scripts to automate environment validation and dependency acquisition.

The toolchain initialization is anchored by `tooling/setup-toolchain.sh`, which provisions required toolchain components, ensures correct NDK and CMake paths are exposed to Gradle, and validates local Flutter doctor diagnostics. 

- **JDK Version**: Java 17 source and target compatibility is enforced across all Android modules (`app/android/app/build.gradle.kts:33-36`).
- **Android SDK / NDK**: Compilation targets `compileSdk` configured via Flutter properties, with native C/C++ build pipelines leveraging the explicit NDK version defined in the Gradle build configuration (`app/android/app/build.gradle.kts:30-31`).

```mermaid
title "Toolchain Initialization Flow"
graph TD
    A["DeveloperWorkspace"] -->|Runs| B["tooling/setup-toolchain.sh"]
    B -->|Provisions| C["Java17JDK"]
    B -->|Configures| D["AndroidSDKAndNDK"]
    B -->|Validates| E["FlutterSDK"]
    C -->|Compiles| F["app/android/app/build.gradle.kts"]
    D -->|BuildsABIs| F
```
Sources: `app/android/app/build.gradle.kts:28-47`

---

## Runtime Bundle and APK Build Pipeline

The Android build architecture is structured around ABI-specific product flavors (`arm64` and `x64`) to accommodate native binaries and `proot` runtime components (`app/android/app/build.gradle.kts:49-60`).

### ABI Flavors and Runtime Assets
Per-ABI runtime bundles are produced by the runtime build infrastructure and placed into `runtime/out`. Gradle's source sets map these compiled assets directly into the APK packaging assets and native library directories (`app/android/app/build.gradle.kts:15-70`):

```kotlin
productFlavors {
    create("arm64") {
        dimension = "abi"
        ndk { abiFilters += "arm64-v8a" }
    }
    create("x64") {
        dimension = "abi"
        ndk { abiFilters += "x86_64" }
    }
}
```[app/android/app/build.gradle.kts:50-59]()

### Version Code Encoding
To ensure correct upgrade paths when building outside of release scripts (such as running `flutter run` in an IDE), `build.gradle.kts` computes a minute-based version code using UTC+8 time encoding (`app/android/app/build.gradle.kts:23-26`):

```kotlin
fun buildMinuteVersionCode(): Int {
    val t = OffsetDateTime.now(ZoneOffset.ofHours(8))
    return (t.year - 2026) * 100_000_000 + t.monthValue * 1_000_000 + t.dayOfMonth * 10_000 + t.hour * 100 + t.minute
}
```[app/android/app/build.gradle.kts:23-26]()

```mermaid
title "APK Build and ABI Packaging Pipeline"
graph TD
    A["runtime/out"] -->|SourceSets Mapping| B["app/android/app/build.gradle.kts"]
    B -->|ProductFlavors| C["arm64-v8a Flavor"]
    B -->|ProductFlavors| D["x86_64 Flavor"]
    C -->|Packs Assets| E["APK Artifact"]
    D -->|Packs Assets| E
    F["buildMinuteVersionCode()"] -->|Assigns versionCode| E
```
Sources: `app/android/app/build.gradle.kts:15-70`

---

## Repository Conventions and Contribution Workflow

Contributions follow standardized templates and agentic code review protocols. 

### Issue and PR Templates
Issue intake channels enforce structured reporting for bugs and feature requests via GitHub workflow configuration templates under `.github/ISSUE_TEMPLATE/`:
- **Bug Reports**: Collected via `.github/ISSUE_TEMPLATE/bug.yml`, capturing version metadata, device specs, replication steps, and logs (`.github/ISSUE_TEMPLATE/bug.yml:1-63`).
- **Feature Requests**: Collected via `.github/ISSUE_TEMPLATE/feature.yml`, emphasizing current bottlenecks and proposed solutions (`.github/ISSUE_TEMPLATE/feature.yml:1-34`).

### Agent Skills Framework
The repository maintains an automated agent evaluation framework inside `.agents/skills/`. Contributor workflows and automated audits utilize specialized skills:
- Code review and verification contracts (`.agents/skills/review/`)
- Bug analysis and triage (`.agents/skills/bug/`)
- Vulnerability checks (`.agents/skills/vuln-check/`)

```mermaid
title "Contribution and Agent Workflow Topology"
graph TD
    A["DeveloperContribution"] -->|Opens Issue| B[".github/ISSUE_TEMPLATE/bug.yml"]
    A -->|Requests Feature| C[".github/ISSUE_TEMPLATE/feature.yml"]
    D["CIWorkflowOrPR"] -->|Triggers Agent Skill| E[".agents/skills/review/SKILL.md"]
    D -->|Security Audit| F[".agents/skills/vuln-check/SKILL.md"]
    D -->|Bug Verification| G[".agents/skills/bug/SKILL.md"]
```
Sources: `.github/ISSUE_TEMPLATE/bug.yml:1-63`, `.github/ISSUE_TEMPLATE/feature.yml:1-34`

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicyTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicyTest.kt)
- [app/android/gradle.properties](app/android/gradle.properties)
- [app/assets/skills/dsh-go-guide/en-10-settings.md](app/assets/skills/dsh-go-guide/en-10-settings.md)
- [app/assets/skills/dsh-go-guide/zh-10-settings.md](app/assets/skills/dsh-go-guide/zh-10-settings.md)
- [app/lib/app.dart](app/lib/app.dart)
- [app/lib/performance/performance_policy.dart](app/lib/performance/performance_policy.dart)
- [app/lib/performance/performance_state.dart](app/lib/performance/performance_state.dart)
- [app/lib/performance/refresh_rate.dart](app/lib/performance/refresh_rate.dart)
- [app/lib/ui/settings/performance_page.dart](app/lib/ui/settings/performance_page.dart)
- [app/lib/ui/web/web_file_chooser.dart](app/lib/ui/web/web_file_chooser.dart)
- [app/lib/ui/web/web_view_page.dart](app/lib/ui/web/web_view_page.dart)
- [app/pubspec.lock](app/pubspec.lock)
- [app/test/performance/goldens/performance_dark_en.png](app/test/performance/goldens/performance_dark_en.png)
- [app/test/performance/goldens/performance_dark_zh.png](app/test/performance/goldens/performance_dark_zh.png)
- [app/test/ui_config/app_theme_test.dart](app/test/ui_config/app_theme_test.dart)
- [app/test/web/web_file_chooser_page_test.dart](app/test/web/web_file_chooser_page_test.dart)
- [app/test/web/web_file_chooser_test.dart](app/test/web/web_file_chooser_test.dart)
- [docs/architecture.md](docs/architecture.md)
- [docs/guide/en/10-settings.md](docs/guide/en/10-settings.md)
- [docs/guide/zh/10-settings.md](docs/guide/zh/10-settings.md)
- [tooling/release_assets.py](tooling/release_assets.py)
- [tooling/test_release_assets.py](tooling/test_release_assets.py)

</details>



## Purpose and Scope

This document specifies the end-to-end architectural design of DSH Go. It covers the system topology from the Flutter/Riverpod client application down through Kotlin native plugins over MethodChannels to the proot Linux runtime and remote host connectors. Entry points (`app/lib/app.dart` and `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt`) and data flows are detailed with implementation references.

---

## 1. End-to-End System Topology

The DSH Go application bridges user-facing Flutter components with underlying native Android services, local sandboxed Linux engines, and remote backends.

```mermaid
graph TD
    UI["Flutter UI Layer\n(DshApp in app.dart)"] -->|Riverpod State| Client["Dart Client API\n(packages/dsh_client)"]
    UI -->|MethodChannels| Native["Android Native Layer\n(MainActivity.kt)"]
    Native -->|proot / Service| Runtime["Linux Runtime\n(Ubuntu rootfs + Node)"]
    Client -->|HTTP/WS with Cookie| Runtime
    Client -->|Remote Transport| Remote["Remote Hosts\n(packages/dsh_remote)"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: End-to-end architecture mapping natural language concepts to system modules.*

Sources: `app/lib/app.dart:23-31`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:31-69`, `docs/architecture.md:5-13`.

---

## 2. Application Entry Points and Startup Flow

Application startup begins in the Android native layer (`MainActivity`), which initializes the `FlutterEngine`, registers platform plugins, and boots background execution before handing off to the Dart entry point (`DshApp`).

```mermaid
sequenceDiagram
    participant OS as Android OS
    participant MA as MainActivity.kt
    participant FE as FlutterEngine
    participant DA as app.dart (DshApp)
    
    OS->>MA: onCreate(savedInstanceState)
    MA->>MA: LaunchStart.onActivityCreate()
    MA->>MA: LaunchScreen.onActivityCreate()
    MA->>FE: provideFlutterEngine()
    Note over FE: Register RuntimePlugin, PhonePlugin, etc.
    MA->>FE: executeDartEntrypoint()
    FE->>DA: runApp(const DshApp())
    DA->>DA: initState(): RefreshRateService.start()
    DA->>DA: build(): materialApp & RootGate
```
*Figure 2: Application startup sequence mapping Android and Flutter initialization.*

### Native Entry Point (`MainActivity`)
`MainActivity` extends `FlutterActivity` and overrides `provideFlutterEngine` to configure and cache a single `FlutterEngine` instance that outlives individual activities `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:31-69]`. It registers core plugins including `RuntimePlugin`, `PhonePlugin`, `NotifyPlugin`, and `FilesPlugin` `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:43-51]`. During `onCreate`, it triggers background service initialization (`LaunchStart`) and splash screen management (`LaunchScreen`) `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:81-85]`.

### Dart Entry Point (`DshApp`)
`DshApp` is a `ConsumerStatefulWidget` defined in `app/lib/app.dart` `[app/lib/app.dart:23-31]`. Its associated state class `_DshAppState` initializes performance monitors (`RefreshRateService`), usage stats, and watches localization and theme providers during `initState` `[app/lib/app.dart:33-66]`. The `build` method constructs the root `MaterialApp`, wraps child trees in `MirroredSideInsets`, manages platform brightness, and injects the `RootGate` widget `[app/lib/app.dart:117-168]`.

Sources: `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:31-105`, `app/lib/app.dart:23-168`.

---

## 3. Flutter Layer and State Management

The client application relies on **Flutter 3.47+** and **Riverpod 3** for reactive state management. State boundaries isolate UI components from transport mechanisms:

- **State Providers (`app/lib/state/`)**: Manage global application configurations, active host endpoints, theme modes, and session transcripts.
- **UI Shell (`app/lib/ui/shell/`)**: Implements primary navigation structures, navigation drawers, and root gates (`RootGate`).
- **Localization (`app/lib/l10n/`)**: Handles dynamic bilingual resolution (Simplified Chinese and English) via generated `L10n` classes.

Sources: `app/lib/app.dart:5-22`, `docs/architecture.md:5-9`.

---

## 4. Kotlin Native Layer and MethodChannels

The Android native layer manages system-level integrations and process lifecycles via Flutter `MethodChannel` and `EventChannel` APIs.

```mermaid
graph TD
    FlutterUI["Flutter Dart Code"] -->|"MethodChannel: dsh/runtime"| RuntimePlugin["RuntimePlugin.kt"]
    FlutterUI -->|"EventChannel: dsh/runtime/events"| RuntimePlugin
    RuntimePlugin -->|Process Execution| Proot["proot Binary"]
    RuntimePlugin -->|Foreground Service| Service["DshService"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 3: Platform channel integration between Dart and Kotlin components.*

### Platform Channel Contract (`dsh/runtime`)
- **`getStatus`**: Returns a `RuntimeStatus` map indicating installation state, ABI, version, and running phase `[docs/architecture.md:44-48]`.
- **`install`**: Extracts and configures the runtime rootfs tarball asynchronously, streaming progress updates `[docs/architecture.md:49]`.
- **`start`**: Launches the background service and proot execution environment with environment variables (`DEEPSEEK_API_KEY`, etc.) `[docs/architecture.md:50]`.
- **`stop`**: Terminates the running proot process and foreground service `[docs/architecture.md:51]`.

Sources: `docs/architecture.md:42-73`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:43`.

---

## 5. Linux Runtime and Engine Bridge

The local engine runs inside a sandboxed Ubuntu 24.04 environment containing Node and the DeepSeek Harness (`@deepseek-ai/dsh`), executed via `proot` without requiring device root access.

1. **Cold Start & Boot**: `RuntimeInstaller` extracts runtime bundles according to the target device ABI (`arm64-v8a` or `x86_64`) into app-private storage.
2. **Process Lifecycle**: `DshProcess` boots the engine server (`dsh web --host 127.0.0.1 --port 3080 --no-open`) and parses the authentication token from standard output (`stdout`) `[docs/architecture.md:84]`.
3. **Loopback Communication**: The Dart client (`packages/dsh_client`) exchanges the boot token for session cookies, routing all subsequent HTTP and WebSocket communications over loopback without exposing an `Origin` header `[docs/architecture.md:85-86]`.

Sources: `docs/architecture.md:11-12, 82-86`.

---

## 6. Remote Hosts Connectivity

When interacting with remote servers instead of the local proot container, connectivity is managed via `packages/dsh_remote`. This package provides dedicated transport carriers, secure channel authentication, cryptographic session establishment, and remote API multiplexing, allowing the Flutter UI to interface seamlessly with distributed backends using uniform data structures.

Sources: `docs/architecture.md:36, 92`.

---

# Page: Flutter Client Application

# Flutter Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/app.dart](app/lib/app.dart)
- [app/lib/performance/performance_policy.dart](app/lib/performance/performance_policy.dart)
- [app/lib/performance/performance_state.dart](app/lib/performance/performance_state.dart)
- [app/lib/performance/refresh_rate.dart](app/lib/performance/refresh_rate.dart)
- [app/lib/ui/settings/performance_page.dart](app/lib/ui/settings/performance_page.dart)
- [app/lib/ui/shell/home_shell.dart](app/lib/ui/shell/home_shell.dart)
- [app/test/chat/goldens/run_finished_open_dark.png](app/test/chat/goldens/run_finished_open_dark.png)
- [app/test/chat/goldens/run_finished_open_light.png](app/test/chat/goldens/run_finished_open_light.png)
- [app/test/performance/goldens/performance_dark_en.png](app/test/performance/goldens/performance_dark_en.png)
- [app/test/performance/goldens/performance_dark_zh.png](app/test/performance/goldens/performance_dark_zh.png)
- [app/test/ui_config/app_theme_test.dart](app/test/ui_config/app_theme_test.dart)

</details>



The `app/` package contains the Flutter-based frontend client for DSH Go [app/lib/app.dart:23-31](). It provides the cross-platform user interface, managing state via Riverpod [app/lib/app.dart:5](), localized assets [app/lib/app.dart:7](), native platform integrations through `MethodChannel` and `EventChannel`, and orchestration of the Linux engine bridge.

This page serves as a high-level parent overview of the Flutter client architecture. Detailed sub-topics are maintained in dedicated child pages.

---

## Architecture and State Management Overview

The application entry point is defined by `DshApp`, a `ConsumerStatefulWidget` that initializes core global services such as tile styling, anonymous usage telemetry, the star prompt gate, and the `RefreshRateService` [app/lib/app.dart:23-66](). It hosts a `MaterialApp` configured with dynamic light/dark themes (`buildLightTheme` and `buildDarkTheme`), localized delegates (`L10n.delegate`), and layout insets ([app/lib/app.dart:135-167]()).

```mermaid
graph TD
    A["DshApp EntryPoint\napp/lib/app.dart:23"] --> B["RefreshRateService\napp/lib/performance/refresh_rate.dart:19"]
    A --> C["RootGate\napp/lib/ui/shell/root_gate.dart:18"]
    C --> D["HomeShell\napp/lib/ui/shell/home_shell.dart:67"]
    D --> E["ChatScreen\napp/lib/ui/chat/chat_screen.dart:20"]
    D --> F["SessionsDrawer\napp/lib/ui/shell/sessions_drawer.dart:49"]
    D --> G["QuickPanel\napp/lib/ui/shell/quick_panel.dart:47"]
```
*Figure 1: Flutter application root orchestration mapping UI navigation nodes to code entities.*

Sources: `app/lib/app.dart:23-169](), app/lib/ui/shell/home_shell.dart:67-126]()`

---

## 2.1 Chat Experience

The chat subsystem governs message composition, inbox pipeline processing, message dispatch modes, markdown/stream rendering, and slash command palettes. 

For complete technical specifications, see [Chat Experience](#2.1).

Sources: `app/lib/ui/chat/chat_screen.dart:1-50]()`

---

## 2.2 Shell, Sessions and Navigation

The main navigation shell (`HomeShell`) manages the sliding sessions drawer (`SessionsDrawer`), swipe-driven quick panels (`QuickPanel`), workspace/file inspection sheets, and the terminal integration layer [app/lib/ui/shell/home_shell.dart:67-175](). It responds dynamically to window size metrics and adaptive layouts (`AdaptiveLayout`) [app/lib/ui/shell/home_shell.dart:43-45]() to switch between compact drawer overlays and multi-column split views.

For complete technical specifications, see [Shell, Sessions and Navigation](#2.2).

```mermaid
graph TD
    HS["HomeShell\napp/lib/ui/shell/home_shell.dart:67"] --> SD["SessionsDrawer\napp/lib/ui/shell/sessions_drawer.dart:49"]
    HS --> QP["QuickPanel\napp/lib/ui/shell/quick_panel.dart:47"]
    HS --> CS["ChatScreen\napp/lib/ui/chat/chat_screen.dart:20"]
    HS --> AL["AdaptiveLayout\napp/lib/ui/shell/adaptive/adaptive_layout.dart:43"]
```
*Figure 2: Navigation shell component relationships and layout control.*

Sources: `app/lib/ui/shell/home_shell.dart:67-175]()`

---

## 2.3 Settings, Theming and Performance

The application settings layer supports multi-tiered performance profiles (`PerformanceMode`, `DeviceTier`), adaptive UI blur toggles, and display refresh rate overrides (`RefreshRateService`) [app/lib/performance/performance_policy.dart:2-64]() backed by `SharedPreferences` via `PerformancePrefsController` [app/lib/performance/performance_state.dart:104-158](). 

```mermaid
graph TD
    PP["PerformancePrefsController\napp/lib/performance/performance_state.dart:104"] --> PF["PerformancePrefs\napp/lib/performance/performance_policy.dart:58"]
    PS["PerformanceController\napp/lib/performance/performance_state.dart:48"] --> SN["PerformanceSnapshot\napp/lib/performance/performance_policy.dart:6"]
    PF --> PD["PerformanceDefaults\napp/lib/performance/performance_policy.dart:89"]
    SN --> PD
    PD --> UI["PerformancePage\napp/lib/ui/settings/performance_page.dart:33"]
```
*Figure 3: Performance state management and policy resolution pipeline.*

For complete technical specifications, see [Settings, Theming and Performance](#2.3).

Sources: `app/lib/performance/performance_policy.dart:2-136](), app/lib/performance/performance_state.dart:48-182](), app/lib/ui/settings/performance_page.dart:33-116]()`

---

## 2.4 Localization (l10n)

The localization system organizes strings into ARB parts, merged using `l10n_merge.py`, and compiled into generated `L10n` classes [app/lib/app.dart:150]() accessed through context extensions (`context.l10n`) [app/lib/ui/settings/performance_page.dart:38](). It maintains bilingual conventions supporting both Chinese and English UI glyph targets [app/lib/app.dart:87-90]().

For complete technical specifications, see [Localization (l10n)](#2.4).

Sources: `app/lib/app.dart:7](), app/lib/ui/settings/performance_page.dart:38]()`

---

## 2.5 Scheduled Tasks and Authorization

Scheduled execution and automated jobs are governed through dedicated interfaces such as `ScheduleEditorPage`. Privileged operations enforce strict challenge-flow authorization via `ScheduleAuthorization` and the `dshGoAuthorize` runtime patch mechanism to prevent auto-approve bypass vulnerabilities.

For complete technical specifications, see [Scheduled Tasks and Authorization](#2.5).

Sources: `app/lib/app.dart:23-31]()`

---

# Page: Chat Experience

# Chat Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt)
- [app/lib/l10n/parts/chat_en.arb](app/lib/l10n/parts/chat_en.arb)
- [app/lib/l10n/parts/chat_zh.arb](app/lib/l10n/parts/chat_zh.arb)
- [app/lib/state/chat_state.dart](app/lib/state/chat_state.dart)
- [app/lib/ui/chat/chat_list.dart](app/lib/ui/chat/chat_list.dart)
- [app/lib/ui/chat/chat_rows_cache.dart](app/lib/ui/chat/chat_rows_cache.dart)
- [app/lib/ui/chat/widgets/turn_failure_text.dart](app/lib/ui/chat/widgets/turn_failure_text.dart)
- [app/test/chat/attachments_test.dart](app/test/chat/attachments_test.dart)
- [app/test/chat/chat_host_approval_test.dart](app/test/chat/chat_host_approval_test.dart)
- [app/test/chat/chat_rows_cache_test.dart](app/test/chat/chat_rows_cache_test.dart)
- [app/test/chat/notice_action_test.dart](app/test/chat/notice_action_test.dart)
- [packages/dsh_client/lib/src/session_api.dart](packages/dsh_client/lib/src/session_api.dart)
- [packages/dsh_client/test/support/fake_dsh.dart](packages/dsh_client/test/support/fake_dsh.dart)

</details>



The chat subsystem manages user interactions, prompt composition, message transmission pipelines, live streaming updates, transcript rendering, and performance optimizations via row caching. It serves as the primary user interface for communicating with DeepSeek Harness (DSH) agents through the `DshClient` and `ChatController` abstractions.

For details on specific subsystems, refer to the child pages:
- Message Send Pipeline and Inbox: See [#2.1.1]()
- Attachments and Compose Intake: See [#2.1.2]()
- Markdown and Transcript Rendering: See [#2.1.3]().
- Commands, Models and Bots: See [#2.1.4]().

---

## Architecture and Data Flow

The chat subsystem coordinates state transitions between local user actions, pending optimistic prompts, and remote stream events emitted by `DshMux` and `DshRpc`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input / Prompt"]
        Composer["Message Composer & Tray"]
        Transcript["Live Chat Transcript"]
    end

    subgraph "Code Entity Space"
        CC["ChatController\n(app/lib/state/chat_state.dart)"]
        CS["ChatState\n(app/lib/state/chat_state.dart)"]
        CRC["ChatRowsCache\n(app/lib/ui/chat/chat_rows_cache.dart)"]
        DC["DshClient\n(packages/dsh_client/lib/src/session_api.dart)"]
    end

    User --> Composer
    Composer -->|"submit"| CC
    CC -->|"RPC prompt"| DC
    DC -->|"watch events"| CC
    CC -->|"updates"| CS
    CS -->|"derives rows"| CRC
    CRC -->|"renders"| Transcript

    style User fill:none,stroke:#000,stroke-width:2px
    style Composer fill:none,stroke:#000,stroke-width:2px
    style Transcript fill:none,stroke:#000,stroke-width:2px
    style CC fill:none,stroke:#000,stroke-width:2px
    style CS fill:none,stroke:#000,stroke-width:2px
    style CRC fill:none,stroke:#000,stroke-width:2px
    style DC fill:none,stroke:#000,stroke-width:2px
```
Sources: [app/lib/state/chat_state.dart:1-2040](), [app/lib/ui/chat/chat_rows_cache.dart:1-92](), [packages/dsh_client/lib/src/session_api.dart:1-195]()

---

## Message Send Modes and Pipeline

When a message is submitted through the composer, it enters a `SendMode` pipeline that determines how the prompt is delivered to a running turn or queued on the agent inbox. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        PromptSubmission["User Submission"]
        ModeSelection["Send Mode Selection"]
    end

    subgraph "Code Entity Space"
        SM["SendMode\n(app/lib/state/chat_state.dart:19-31)"]
        PP["PendingPrompt\n(app/lib/state/chat_state.dart:83-182)"]
        IS["InboxSlot\n(app/lib/state/chat_state.dart:34-40)"]
    end

    PromptSubmission --> ModeSelection
    ModeSelection -->|"now"| SM
    ModeSelection -->|"steer"| SM
    ModeSelection -->|"queue"| SM
    ModeSelection -->|"interrupt"| SM
    
    SM --> PP
    PP -->|"slot assigned"| IS

    style PromptSubmission fill:none,stroke:#000,stroke-width:2px
    style ModeSelection fill:none,stroke:#000,stroke-width:2px
    style SM fill:none,stroke:#000,stroke-width:2px
    style PP fill:none,stroke:#000,stroke-width:2px
    style IS fill:none,stroke:#000,stroke-width:2px
```
Sources: [app/lib/state/chat_state.dart:18-40]()

The `SendMode` enumeration supports four distinct delivery strategies [app/lib/state/chat_state.dart:19-31]():
- `SendMode.now`: Starts an immediate turn on an idle session.
- `SendMode.steer`: Injects the message into the running turn at its next step (`steer`).
- `SendMode.queue`: Waits for the current running turn to finish before sending (`queue`).
- `SendMode.interrupt`: Stops the active turn immediately, then starts a new turn with the prompt.

For detailed information on inbox splicing, request ID idempotency, and retry mechanisms, see [Message Send Pipeline and Inbox](#2.1.1).
Sources: [app/lib/state/chat_state.dart:18-182]()

---

## Attachments and Compose Intake

Draft attachments are managed via `DraftAttachment` models which handle type sniffing, size validations, and byte budgets. Attachments can be ingested from local device storage pickers, camera intents, or external system shares routed through the `SharePlugin` over MethodChannels [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:22-40]().

For detailed workflows regarding type sniffing, inline image limits, and file pickers, see [Attachments and Compose Intake](#2.1.2).
Sources: [app/lib/state/attachments.dart](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:22-164]()

---

## Markdown and Transcript Rendering

The transcript presentation relies on a center-anchored `CustomScrollView` (`ChatList`) designed to keep user reading positions stable during streaming updates and historical page loads [app/lib/ui/chat/chat_list.dart:61-81](). 

Performance during live token streaming is optimized via `ChatRowsCache`, which reuses immutable tail row structures and avoids full transcript re-derivations during text-only deltas [app/lib/ui/chat/chat_rows_cache.dart:8-12]().

For deeper coverage of Markdown rendering pipelines, stream repairs, and collapsible assistant blocks, see [Markdown and Transcript Rendering](#2.1.3).
Sources: [app/lib/ui/chat/chat_list.dart:61-81](), [app/lib/ui/chat/chat_rows_cache.dart:1-92]()

---

## Commands, Models and Bots

Session-level extensions include slash command palettes, model selection sheets, and runtime failure handling via error codes defined in `modelRefusalCodes` [app/lib/ui/chat/widgets/turn_failure_text.dart:8-8](). 

For information regarding command state handling, model defaults, and bot or room chat pages, see [Commands, Models and Bots](#2.1.4).
Sources: [app/lib/state/chat_state.dart:185-202](), [app/lib/ui/chat/widgets/turn_failure_text.dart:1-27]()

---

# Page: Message Send Pipeline and Inbox

# Message Send Pipeline and Inbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt)
- [app/lib/l10n/app_en.arb](app/lib/l10n/app_en.arb)
- [app/lib/l10n/app_zh.arb](app/lib/l10n/app_zh.arb)
- [app/lib/l10n/gen/app_localizations.dart](app/lib/l10n/gen/app_localizations.dart)
- [app/lib/l10n/gen/app_localizations_en.dart](app/lib/l10n/gen/app_localizations_en.dart)
- [app/lib/l10n/gen/app_localizations_zh.dart](app/lib/l10n/gen/app_localizations_zh.dart)
- [app/lib/state/chat_state.dart](app/lib/state/chat_state.dart)
- [app/lib/state/connection_state.dart](app/lib/state/connection_state.dart)
- [app/test/chat/attachments_test.dart](app/test/chat/attachments_test.dart)
- [app/test/chat/chat_host_approval_test.dart](app/test/chat/chat_host_approval_test.dart)
- [app/test/chat/send_controller_test.dart](app/test/chat/send_controller_test.dart)
- [app/test/chat/stop_reconnect_test.dart](app/test/chat/stop_reconnect_test.dart)
- [app/test/remote/local_connection_test.dart](app/test/remote/local_connection_test.dart)
- [app/test/remote/local_http_startup_test.dart](app/test/remote/local_http_startup_test.dart)
- [app/test/remote/support/ready_mux.dart](app/test/remote/support/ready_mux.dart)
- [app/test/state/host_label_l10n_test.dart](app/test/state/host_label_l10n_test.dart)
- [packages/dsh_client/lib/src/session_api.dart](packages/dsh_client/lib/src/session_api.dart)
- [packages/dsh_client/test/support/fake_dsh.dart](packages/dsh_client/test/support/fake_dsh.dart)

</details>



## Purpose and Scope
This page details the message transmission subsystem in DSH Go, governing how user prompts flow from the UI composer through `ChatController.send`, how `SendMode` dictates execution strategies during active agent turns, how `requestId` ensures request idempotency, and how the local agent inbox (`InboxSlot`, `PendingPrompt`) manages queued and incoming messages.

---

## 1. `SendMode` and Core Send Flow (`ChatController.send`)

When a user submits a prompt in the chat interface, the application evaluates the operational state of the current session and dispatches the payload via `ChatClient`. The strategy for injection is determined by `SendMode`, which controls whether a message immediately initiates a turn, steers an ongoing step, waits in a queue, or interrupts the active computation [app/lib/state/chat_state.dart:18-31]().

The available modes are:
- `SendMode.now`: Used on idle sessions to immediately start a new turn.
- `SendMode.steer`: Injects into the running turn at its next execution step using DSH `steer` semantics.
- `SendMode.queue`: Waits for the running turn to finish using DSH `queue` semantics.
- `SendMode.interrupt`: Stops the active turn first, then initiates a new turn with the prompt.

### Mermaid Diagram: Natural Language Space to Code Entity Space — Send Pipeline

```mermaid
graph TD
    "UserComposer" -->|"calls send()"| CC["ChatController.send()"]
    CC -->|inspects state| SM["SendMode (now/steer/queue/interrupt)"]
    SM -->|prepares attachments| DA["DraftAttachment / PromptImage"]
    DA -->|invokes RPC| DC["DshClient.prompt()"]
    DC -->|transmits wire protocol| Wire["DshHttpCarrier / DshMux"]

    subgraph CodeEntitySpace
        CC
        SM
        DA
        DC
    end
```
*Sources: [app/lib/state/chat_state.dart:18-31](), [packages/dsh_client/lib/src/session_api.dart:34-50]()*

---

## 2. Request Idempotency and Optimistic Splicing

To ensure resilience against network disconnections and duplicate transmissions, every outgoing prompt carries a unique identifier (`requestId`). 

- **Optimistic UI Bubbles**: The chat state instantiates a `PendingPrompt` representing the message before DSH writes a corresponding `UserChatItem` to the official session history [app/lib/state/chat_state.dart:79-82]().
- **Idempotency**: DSH tracks messages by `requestId`, preventing duplicate ingestion if a client retry occurs due to transient network failures.

---

## 3. Inbox Splicing and `InboxSlot`

When messages are queued or steered while an agent turn is busy, the Host holds them in an agent inbox. DSH Go models this through `InboxSlot` and `PendingPrompt` structures [app/lib/state/chat_state.dart:33-40]():

- `InboxSlot.nextStep`: Mapped to `next-step`, picked up by the running turn at the next atomic step (steering).
- `InboxSlot.nextTurn`: Mapped to `next-turn`, waiting for the active turn to conclude (queuing).

Additionally, engines populate automatic notes into the agent inbox (such as permission updates, plan mode toggles, working directory changes, or sub-agent events). These are filtered using `engineNoteSources` so they remain hidden from the visual user transcript while remaining tracked by the engine state [app/lib/state/chat_state.dart:49-74]().

### Mermaid Diagram: Natural Language Space to Code Entity Space — Inbox and Queue State

```mermaid
graph TD
    Incoming["Incoming Host Event / Queue Update"] -->|reports status| PP["PendingPrompt"]
    PP -->|assigns slot| Slot["InboxSlot (nextStep / nextTurn)"]
    PP -->|checks source kind| Notes["engineNoteSources (user-approval, plan-mode, etc.)"]
    Slot -->|updates via RPC| Q["ChatController.updateQueue() / session/updateQueue"]

    subgraph CodeEntitySpace
        PP
        Slot
        Notes
        Q
    end
```
*Sources: [app/lib/state/chat_state.dart:33-74](), [app/lib/state/chat_state.dart:83-182]()*

---

## 4. Retries, Fallbacks, and Failure Handling

If a prompt submission fails or is rejected by the backend engine (for example, when a text-only model rejects inline image inputs), the send pipeline executes recovery logic [app/test/chat/send_controller_test.dart:156-172]():

- **Image Fallback**: If an image attachment fails due to model constraints (`MODEL_DOES_NOT_SUPPORT_IMAGES`), the pipeline automatically uploads the file bytes via `uploadFile` and resends the prompt referencing the file receipt IDs instead of inline base64 images [app/test/chat/send_controller_test.dart:156-172]().
- **Failure Tracking**: Unacknowledged submissions or failed claims are marked with a `failureSeq` on the `PendingPrompt`, allowing users to review, edit, or resend their draft text without data loss [app/lib/state/chat_state.dart:122-125]().

Sources:
- [app/lib/state/chat_state.dart]()
- [packages/dsh_client/lib/src/session_api.dart]()
- [app/test/chat/send_controller_test.dart]()

---

# Page: Attachments and Compose Intake

# Attachments and Compose Intake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/l10n/parts/state_en.arb](app/lib/l10n/parts/state_en.arb)
- [app/lib/l10n/parts/state_zh.arb](app/lib/l10n/parts/state_zh.arb)
- [app/lib/state/attachments.dart](app/lib/state/attachments.dart)
- [app/lib/state/compose_inbox.dart](app/lib/state/compose_inbox.dart)
- [app/lib/ui/chat/chat_screen.dart](app/lib/ui/chat/chat_screen.dart)
- [app/lib/ui/shell/system_entry_host.dart](app/lib/ui/shell/system_entry_host.dart)
- [app/lib/ui/web/web_home.dart](app/lib/ui/web/web_home.dart)
- [app/test/chat/attachment_file_budget_test.dart](app/test/chat/attachment_file_budget_test.dart)
- [app/test/chat/attachment_owner_test.dart](app/test/chat/attachment_owner_test.dart)
- [app/test/chat/session_creation_scope_test.dart](app/test/chat/session_creation_scope_test.dart)
- [app/test/chat/support/harness.dart](app/test/chat/support/harness.dart)
- [app/test/remote/ssh_key_callback_lifetime_test.dart](app/test/remote/ssh_key_callback_lifetime_test.dart)
- [app/test/system_entry/launcher_icon_geometry_test.dart](app/test/system_entry/launcher_icon_geometry_test.dart)
- [packages/dsh_client/test/upload_file_test.dart](packages/dsh_client/test/upload_file_test.dart)

</details>



## Purpose and Scope
This document details the attachment management subsystem and system-level compose intake mechanisms in DSH Go. It covers how files and images are modeled via `DraftAttachment` [app/lib/state/attachments.dart:18-36](), subjected to strict byte budgets [app/lib/state/attachments.dart:47-64](), analyzed via binary type sniffing [app/lib/state/attachments.dart:67-85](), picked through system integrations [app/lib/state/attachments.dart:124-134](), and ingested from external platform intents via `SystemEntryHost` [app/lib/ui/shell/system_entry_host.dart:37-167]() and `ComposeInbox` [app/lib/state/compose_inbox.dart:163-176]().

Sources: [app/lib/state/attachments.dart:18-85](), [app/lib/state/compose_inbox.dart:163-176](), [app/lib/ui/shell/system_entry_host.dart:37-167]()

---

## 1. Attachment Representation and Byte Budgets
The client stages media and files in memory prior to transmission. The core class representing an un-sent file or image in the composer tray is `DraftAttachment` [app/lib/state/attachments.dart:18-36]().

```
+-------------------------------------------------------+
|                   "DraftAttachment"                   |
|-------------------------------------------------------|
| - id: int                                             |
| - name: String                                        |
| - bytes: Uint8List                                    |
| - mediaType: String?                                  |
|-------------------------------------------------------|
| + isImage: bool                                       |
| + size: int                                           |
+-------------------------------------------------------+
```

### Key Constants and Limits
To protect the local application heap and prevent protocol overflows with the DSH Engine, several global byte budget ceilings are enforced in `app/lib/state/attachments.dart`:
* `maxImageBytes`: `20 * 1024 * 1024` (20 MB limit for inline images) [app/lib/state/attachments.dart:48]().
* `maxFileBytes`: `200 * 1024 * 1024` (200 MB limit per file streamed via `/api/session/uploadFileBinary`) [app/lib/state/attachments.dart:55]().
* `maxAttachments`: `9` maximum items per message [app/lib/state/attachments.dart:58]().
* `maxMessageBytes`: `400 * 1024 * 1024` (400 MB total aggregate budget across all attachments in a single draft) [app/lib/state/attachments.dart:64]().

Budget violations are caught prior to insertion using `attachmentBudgetProblem()` [app/lib/state/attachments.dart:120-121]() and `attachmentProblem()` [app/lib/state/attachments.dart:96-105]().

Sources: [app/lib/state/attachments.dart:18-121]()

---

## 2. Type Sniffing and Pickers
DSH Go inspects file headers using magic byte signatures rather than relying solely on file extensions or metadata.

```mermaid
graph TD
    A["DeviceAttachmentPicker.pickImages"] -->|Reads Bytes| B["inlineImageType(Uint8List bytes)"]
    C["DeviceAttachmentPicker.pickFiles"] -->|Streams Chunks| B
    B -->|0x89 50 4E 47| D["image/png"]
    B -->|0xFF D8 FF| E["image/jpeg"]
    B -->|0x47 49 46 38| F["image/gif"]
    B -->|RIFF + WEBP| G["image/webp"]
    B -->|No Match| H["null (File)"]
```
Sources: [app/lib/state/attachments.dart:67-182]()

The abstract `AttachmentPicker` interface [app/lib/state/attachments.dart:124-134]() defines methods for image picking, camera capture, file picking, and text file import. `DeviceAttachmentPicker` implements these using the `image_picker` and `file_picker` plugins [app/lib/state/attachments.dart:136-182](). Photos taken via the camera are compressed to `_maxSide = 2560.0` pixels with a quality setting of `88` to optimize bandwidth [app/lib/state/attachments.dart:139-168]().

Sources: [app/lib/state/attachments.dart:124-182]()

---

## 3. System Intake: `ComposeInbox` and `SystemEntryHost`
External shares, files opened directly with the app, launcher shortcuts, and Quick Settings tiles enter the application flow through `SystemEntryHost` [app/lib/ui/shell/system_entry_host.dart:37-167]() and are queued in `ComposeInbox` [app/lib/state/compose_inbox.dart:163-176]().

```mermaid
graph TD
    A["IncomingShare / LauncherEntry / File Intent"] -->|Captured by| B["SystemEntryHost"]
    B -->|Calls fromShare / fromFile| C["ComposeRequest"]
    C -->|Pushed to| D["ComposeInbox"]
    D -->|Consumed by| E["ChatScreen / New Chat Composer"]
```
Sources: [app/lib/state/compose_inbox.dart:30-176](), [app/lib/ui/shell/system_entry_host.dart:53-151]()

### Processing Incoming Shares
`ComposeRequest.fromShare()` parses incoming payload structures, reads cached file paths, validates file size against remaining message budgets (`heldBytes` + `length`), and converts them into `DraftAttachment` objects [app/lib/state/compose_inbox.dart:67-106](). Unreadable or oversized elements are captured in `ComposeRequest.problems` [app/lib/state/compose_inbox.dart:51]().

Sources: [app/lib/state/compose_inbox.dart:67-106]()

---

## 4. Web Interop and Fallback Routing
When running in web/SSH browser-backed sessions (`WebHome`), attachments are transformed into base64 structures constrained by `maxWebComposeBytes` (`16 * 1024 * 1024`) before passing over the JavaScript bridge (`dsh_web_launcher.dart`) [app/lib/ui/web/web_home.dart:52-134]().

Sources: [app/lib/ui/web/web_home.dart:52-134]()

---

# Page: Markdown and Transcript Rendering

# Markdown and Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/en-09-appearance.md](app/assets/skills/dsh-go-guide/en-09-appearance.md)
- [app/assets/skills/dsh-go-guide/zh-09-appearance.md](app/assets/skills/dsh-go-guide/zh-09-appearance.md)
- [app/lib/ui/bots/bot_chat_kit.dart](app/lib/ui/bots/bot_chat_kit.dart)
- [app/lib/ui/chat/chat_header.dart](app/lib/ui/chat/chat_header.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui.dart](app/lib/ui/chat/dsh_ui/dsh_ui.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui_model.dart](app/lib/ui/chat/dsh_ui/dsh_ui_model.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui_reply.dart](app/lib/ui/chat/dsh_ui/dsh_ui_reply.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui_widgets.dart](app/lib/ui/chat/dsh_ui/dsh_ui_widgets.dart)
- [app/lib/ui/chat/render/markdown_body.dart](app/lib/ui/chat/render/markdown_body.dart)
- [app/lib/ui/chat/render/stream_repair.dart](app/lib/ui/chat/render/stream_repair.dart)
- [app/lib/ui/chat/render/table_syntax.dart](app/lib/ui/chat/render/table_syntax.dart)
- [app/lib/ui/chat/widgets/assistant_message.dart](app/lib/ui/chat/widgets/assistant_message.dart)
- [app/lib/ui/chat/widgets/thinking_pill.dart](app/lib/ui/chat/widgets/thinking_pill.dart)
- [app/test/chat/chat_header_measurement_test.dart](app/test/chat/chat_header_measurement_test.dart)
- [app/test/chat/dsh_ui/dsh_ui_chat_test.dart](app/test/chat/dsh_ui/dsh_ui_chat_test.dart)
- [app/test/chat/dsh_ui/dsh_ui_golden_test.dart](app/test/chat/dsh_ui/dsh_ui_golden_test.dart)
- [app/test/chat/dsh_ui/dsh_ui_model_test.dart](app/test/chat/dsh_ui/dsh_ui_model_test.dart)
- [app/test/chat/goldens/components_dark.png](app/test/chat/goldens/components_dark.png)
- [app/test/chat/goldens/components_light.png](app/test/chat/goldens/components_light.png)
- [app/test/chat/markdown_syntax_test.dart](app/test/chat/markdown_syntax_test.dart)
- [app/test/chat/process_geometry_test.dart](app/test/chat/process_geometry_test.dart)
- [app/test/chat/stream_motion_test.dart](app/test/chat/stream_motion_test.dart)
- [app/test/chat/stream_repair_incremental_test.dart](app/test/chat/stream_repair_incremental_test.dart)
- [app/test/chat/thinking_collapse_test.dart](app/test/chat/thinking_collapse_test.dart)
- [docs/guide/en/09-appearance.md](docs/guide/en/09-appearance.md)
- [docs/guide/zh/09-appearance.md](docs/guide/zh/09-appearance.md)

</details>



## Purpose and Scope

This page documents the chat transcript rendering subsystem in DSH Go, centered around the `MarkdownBody` pipeline (`[app/lib/ui/chat/render/markdown_body.dart:53-90]`), streaming text repair (`[app/lib/ui/chat/render/stream_repair.dart:22-55]`), syntax normalization for math and tables (`[app/lib/ui/chat/render/math_syntax.dart:1-81]`, `[app/lib/ui/chat/render/table_syntax.dart:10-101]`), custom `dsh-ui` block embedding, assistant message wrappers (`[app/lib/ui/chat/widgets/assistant_message.dart:31-88]`), and structural folding/caching mechanisms.

---

## 1. MarkdownBody Pipeline and Theming

The `MarkdownBody` widget (`[app/lib/ui/chat/render/markdown_body.dart:53-61]`) serves as the core renderer for assistant messages, secondary reasoning text, and rich output blocks. It relies on the underlying `gpt_markdown` package while enforcing application-specific themes, custom block tags, and performance caches.

### Theme Caching via Expando
To avoid expensive recalculations of `GptMarkdownThemeData` during high-frequency list rebuilds, theme configurations are cached using `Expando` maps partitioned by locale and table tint style (`[app/lib/ui/chat/render/markdown_body.dart:77-90]`):

```dart
static GptMarkdownThemeData _themeFor(ThemeData theme, bool secondary, L10n l10n, TableTint tint) {
  final cache = (secondary ? _secondaryThemes : _themes).putIfAbsent(
    '${l10n.localeName}|${tint.name}',
    () => Expando<GptMarkdownThemeData>('markdownTheme'),
  );
  return cache[theme] ??= _buildTheme(theme, l10n, secondary: secondary, tint: tint);
}
```

### HTML Tag Extensions
Unsupported or custom HTML tags parsed within model outputs are handled via `_htmlTags`, mapping tags like `<details>` to custom block builders such as `MarkdownDisclosure.build` (`[app/lib/ui/chat/render/markdown_body.dart:38-41]`):

```dart
final Map<String, HtmlTag?> _htmlTags = {
  'details': const HtmlTag.block(MarkdownDisclosure.build),
  'summary': const HtmlTag.block(),
};
```

Sources: `[app/lib/ui/chat/render/markdown_body.dart:38-176]()`

---

## 2. Stream Repair and Syntax Normalization

When responses stream in real-time, raw markdown chunks may contain unclosed syntax elements (such as `**bold`, incomplete code fences, or half-written tables) that cause layout jumps or rendering errors.

### Streaming Markdown Repair
The function `repairStreamingMarkdown` (`[app/lib/ui/chat/render/stream_repair.dart:22-25]`) and stateful class `StreamingMarkdownRepair` (`[app/lib/ui/chat/render/stream_repair.dart:34-55]`) inspect only the final block of the active stream. They close open emphasis markers, withhold partial links/images, and hold back incomplete table headers until the delimiter row is completed.

```mermaid
graph TD
    A["RawStreamChunk"] --> B["StreamingMarkdownRepair.repair"]
    B --> C["_BlockScan"]
    C --> D{"Open Code Fence?"}
    D -- Yes --> E["Stream Code As-Is"]
    D -- No --> F["_unfinishedTableAt"]
    F --> G["_dropPartialLastLine"]
    G --> H["_repairInline"]
    H --> I["RenderedMarkdownBlock"]

    subgraph "Code Entity Space"
    B
    C
    _repairWithScan["_repairWithScan"]
    end
```
Sources: `[app/lib/ui/chat/render/stream_repair.dart:22-122]()`, `[app/test/chat/stream_repair_incremental_test.dart:32-55]()`

### Math Normalization and Currency Protection
Mathematical delimiters (`$`, `$$`, `\(`. `\)` ) are normalized via `normalizeMath` (`[app/lib/ui/chat/render/math_syntax.dart:1-81]`). A dedicated currency guard prevents regular prose containing price indicators (e.g., `$5 and $10`) from being incorrectly parsed as inline math equations.

Sources: `[app/test/chat/markdown_syntax_test.dart:10-81]()`

---

## 3. Table and Grid Formatting Enhancements

Pipe tables arriving from model responses require pre-processing to match GitHub-flavored markdown standards and ensure proper cell styling.

### Table Header Boldness
Because `gpt_markdown` inherits body text weight inside table cells, `boldTableHeaders` (`[app/lib/ui/chat/render/table_syntax.dart:10-36]`) scans table blocks and explicitly wraps header cell contents in markdown bold syntax (`**...**`) prior to parsing:

```dart
String boldTableHeaders(String source) {
  if (!source.contains('|') || !source.contains('-')) return source;
  final lines = source.split('\n');
  // ... scans lines, matches delimiter row via _isDelimiterRow, and applies _boldRow
  return changed ? lines.join('\n') : source;
}
```

### Table Paragraph Separation
To prevent tables written flush against preceding paragraphs from being swallowed as plain text lines, `blankLineBeforeTables` (`[app/lib/ui/chat/render/table_syntax.dart:71-101]`) detects glued tables and automatically injects an intervening newline.

Sources: `[app/lib/ui/chat/render/table_syntax.dart:10-145]()`

---

## 4. Assistant Message Widgets & dsh-ui Blocks

Assistant messages are rendered as full-width, borderless blocks without avatars or signatures (Claude-style UI) via the `AssistantMessage` widget (`[app/lib/ui/chat/widgets/assistant_message.dart:31-69]`):

```mermaid
graph TD
    A["AssistantChatItem"] --> B["AssistantMessage.build"]
    B --> C{"ReasoningNotEmpty?"}
    C -- Yes --> D["ThinkingPill"]
    C -- No --> E["_markdown"]
    D --> E
    E --> F["MarkdownBody(repairBareViews: true)"]
    F --> G["ExpandReveal(ReplyActionRow)"]

    subgraph "Code Entity Space"
    B
    _markdown["_AssistantMessageState._markdown"]
    ThinkingPill["ThinkingPill"]
    ReplyActionRow["ReplyActionRow"]
    end
```
Sources: `[app/lib/ui/chat/widgets/assistant_message.dart:31-150]()`

### Markdown Subtree Caching
To optimize performance during high-frequency stream updates (rebuilding every 32ms), `_AssistantMessageState._markdown` caches the constructed `MarkdownBody` widget instance when text and streaming flags remain unchanged (`[app/lib/ui/chat/widgets/assistant_message.dart:78-88]`):

```dart
Widget _markdown(String text, bool streaming) {
  if (_body == null || _bodyText != text || _bodyStreaming != streaming) {
    _body = MarkdownBody(text: text, streaming: streaming, selectable: false, repairBareViews: true);
    _bodyText = text;
    _bodyStreaming = streaming;
  }
  return _body!;
}
```

Sources: `[app/lib/ui/chat/widgets/assistant_message.dart:78-88]()`

---

## 5. Row Folding and State Caches

To keep long execution logs and model thought processes clean, DSH Go implements automatic row folding.

- **Thinking and Reasoning**: When a model streams its internal thoughts, `ThinkingPill` (`[app/lib/ui/chat/widgets/thinking_pill.dart]`) displays a compact fixed-height view showing the latest three lines.
- **Completion Folding**: Upon response completion, reasoning and tool call logs automatically collapse into a single summary line if user settings dictate ("完成后收起过程", `[docs/guide/zh/09-appearance.md:22-22]`), maintaining widget state consistency across list commits (`[app/test/chat/stream_motion_test.dart:60-95]()`).

Sources: `[app/test/chat/stream_motion_test.dart:60-95]()`, `[docs/guide/zh/09-appearance.md:17-23]()`

---

# Page: Commands, Models and Bots

# Commands, Models and Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/en-02-models.md](app/assets/skills/dsh-go-guide/en-02-models.md)
- [app/assets/skills/dsh-go-guide/zh-02-models.md](app/assets/skills/dsh-go-guide/zh-02-models.md)
- [app/lib/l10n/parts/engine_en.arb](app/lib/l10n/parts/engine_en.arb)
- [app/lib/l10n/parts/engine_zh.arb](app/lib/l10n/parts/engine_zh.arb)
- [app/lib/state/commands_state.dart](app/lib/state/commands_state.dart)
- [app/lib/state/model_defaults_state.dart](app/lib/state/model_defaults_state.dart)
- [app/lib/state/models_state.dart](app/lib/state/models_state.dart)
- [app/lib/state/settings_state.dart](app/lib/state/settings_state.dart)
- [app/lib/ui/bots/bot_chat_page.dart](app/lib/ui/bots/bot_chat_page.dart)
- [app/lib/ui/bots/room_chat_page.dart](app/lib/ui/bots/room_chat_page.dart)
- [app/lib/ui/chat/model_sheet.dart](app/lib/ui/chat/model_sheet.dart)
- [app/lib/ui/chat/slash_palette.dart](app/lib/ui/chat/slash_palette.dart)
- [app/test/chat/chat_features_test.dart](app/test/chat/chat_features_test.dart)
- [app/test/chat/usage_commands_test.dart](app/test/chat/usage_commands_test.dart)

</details>



This page provides full technical documentation for the chat subsystem components under section 2.1.4: the slash command palette and commands state, the model selection sheet, model catalogs and new-chat defaults, as well as the specialized Bot and Room chat pages.

---

## 1. Slash Palette and Commands State

The slash command subsystem processes user input starting with `/` inside the chat composer, merging host-provided commands with app-level utilities and plugin-contributed command overrides.

### Command Parsing and Merging Architecture

The command catalog is managed via `mergeSlashCommands` and filtered through prefix, substring, and subsequence matchers (`filterSlashCommands`). Input string inspection is handled by `parseSlashInput` to tokenize the command token and its trailing arguments.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User types '/per read-only'"] --> Matcher["Slash Input Parser"]
    end
    subgraph "Code Entity Space"
        Matcher -->|parseSlashInput| Parsed["ParsedCommand{token: 'permission', rest: ' read-only'}"]
        HostCmds["testHostCommands / Host Registry"] --> Merge["mergeSlashCommands()"]
        Parsed --> Resolve["resolveSlashCommand()"]
        Merge --> Resolve
        Resolve --> Action["Command Execution / UI Notice"]
    end
```
**Sources:** `app/test/chat/usage_commands_test.dart:22-117`

### Palette Display States

The palette state machine uses `PaletteContent` to switch between hidden, suggestion matches (`PaletteMatches`), and argument hints (`PaletteHint`):
- When typing a command prefix (e.g., `/p`), `PaletteMatches` displays all filtered commands.
- When space follows a valid command token (e.g., `/permission `), the state transitions to `PaletteHint` to prompt for required arguments.

Sources: `app/test/chat/usage_commands_test.dart:22-117`

---

## 2. Model Sheet, Catalog, and New Chat Defaults

The model selection sheet (`ModelChip` and `ModelSheet`) provides a glass-morphic bottom sheet fed by `session/modelCatalog` streams from the active host connection.

### Model Selection Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTap["Tap Model Capsule in ChatHeader"] --> OpenSheet["Open Choose Model Sheet"]
    end
    subgraph "Code Entity Space"
        OpenSheet --> ModelChip["ModelChip widget (app/lib/ui/chat/model_sheet.dart)"]
        ModelChip --> CatalogProvider["modelCatalogProvider (app/lib/state/models_state.dart)"]
        CatalogProvider --> ActiveConn["readListLiveConnectionProvider"]
        ActiveConn --> ClientListModels["Client.listModels()"]
        ClientListModels --> ModelSelectionScope["modelSelectionScopeProvider"]
        ModelSelectionScope --> PendingModel["pendingModelProvider"]
    end
```
**Sources:** `app/lib/ui/chat/model_sheet.dart:32-165`, `app/lib/state/models_state.dart:21-115`, `app/assets/skills/dsh-go-guide/en-02-models.md:7-27`

### New Chat Defaults and Persistence

Model defaults for new sessions are retrieved and saved via engine parameters stored under `agent-default-model` (`defaultModelSettingsNs`). 

- **Last Choice vs Fixed Default**: When `rememberLastSelection` is enabled, changes made during active chats automatically update the host default. Fixed defaults lock the preference against transient mid-chat modifications.
- **Validation**: `isValidModelSelection` verifies that the active model and reasoning effort (`reasoningEffort`) exist within the fresh adapter definitions returned by the host catalog.

Sources: `app/lib/state/model_defaults_state.dart:6-47`, `app/lib/state/models_state.dart:70-152`, `app/assets/skills/dsh-go-guide/en-02-models.md:16-28`, `app/lib/l10n/parts/engine_en.arb:1-13`

---

## 3. Bot and Room Chat Pages

The bot ecosystem divides interactions into individual bot chats (`BotChatPage`) and group room sessions (`RoomChatPage`).

### Bot Chat Architecture and Lifecycle

`BotChatPage` manages a bot's dedicated session, rendering its transcript items, active questions, views, and pending tool operations via `botChatProvider`.

- **Viewing Controller**: `DsBotViewingController` tracks which bot or room is currently active in the foreground (`app/lib/ui/bots/bot_chat_page.dart`).
- **Stop Guards**: `BotStopGuard` handles abrupt connection termination or teardown during active streaming turns.

Sources: `app/lib/ui/bots/bot_chat_page.dart:34-170`, `app/lib/state/settings_state.dart:11-107`

### Room Chats and Mentions

`RoomChatPage` implements group interactions where multiple bots collaborate within a single room:
- **Mention Parsing**: `BotMentionController` binds to the chat composer input (`_input`), providing `@` member autocompletion for room participants and admins (`app/lib/ui/bots/room_chat_page.dart`).
- **Continuation Control**: `_continue` handles paused execution rounds by dispatching `continueRoom` requests to the active bot API scope.

Sources: `app/lib/ui/bots/room_chat_page.dart:34-184`

---

# Page: Shell, Sessions and Navigation

# Shell, Sessions and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/state/drawer_view_state.dart](app/lib/state/drawer_view_state.dart)
- [app/lib/state/session_created_state.dart](app/lib/state/session_created_state.dart)
- [app/lib/state/session_deletion_state.dart](app/lib/state/session_deletion_state.dart)
- [app/lib/state/session_search.dart](app/lib/state/session_search.dart)
- [app/lib/state/sessions_state.dart](app/lib/state/sessions_state.dart)
- [app/lib/state/sheet_files.dart](app/lib/state/sheet_files.dart)
- [app/lib/state/terminal_state.dart](app/lib/state/terminal_state.dart)
- [app/lib/state/workspace_state.dart](app/lib/state/workspace_state.dart)
- [app/lib/ui/chat/empty_state.dart](app/lib/ui/chat/empty_state.dart)
- [app/lib/ui/shell/drawer/drawer_actions.dart](app/lib/ui/shell/drawer/drawer_actions.dart)
- [app/lib/ui/shell/drawer/drawer_list.dart](app/lib/ui/shell/drawer/drawer_list.dart)
- [app/lib/ui/shell/drawer/folder_header.dart](app/lib/ui/shell/drawer/folder_header.dart)
- [app/lib/ui/shell/drawer/folder_sheets.dart](app/lib/ui/shell/drawer/folder_sheets.dart)
- [app/lib/ui/shell/drawer/session_deletion.dart](app/lib/ui/shell/drawer/session_deletion.dart)
- [app/lib/ui/shell/session_search_page.dart](app/lib/ui/shell/session_search_page.dart)
- [app/lib/ui/shell/sessions_drawer.dart](app/lib/ui/shell/sessions_drawer.dart)
- [app/test/drawer/drawer_flows_test.dart](app/test/drawer/drawer_flows_test.dart)
- [app/test/drawer/drawer_list_lazy_test.dart](app/test/drawer/drawer_list_lazy_test.dart)
- [app/test/drawer/drawer_state_test.dart](app/test/drawer/drawer_state_test.dart)
- [app/test/files/sheet_files_test.dart](app/test/files/sheet_files_test.dart)
- [app/test/files/workspace_api_test.dart](app/test/files/workspace_api_test.dart)
- [app/test/search/archive_browser_test.dart](app/test/search/archive_browser_test.dart)
- [app/test/search/session_search_logic_test.dart](app/test/search/session_search_logic_test.dart)
- [app/test/search/session_search_widget_test.dart](app/test/search/session_search_widget_test.dart)
- [app/test/state/drawer_delete_test.dart](app/test/state/drawer_delete_test.dart)
- [app/test/state/session_deletion_test.dart](app/test/state/session_deletion_test.dart)
- [app/test/terminal/terminal_state_test.dart](app/test/terminal/terminal_state_test.dart)
- [packages/dsh_client/lib/src/session_deletion_api.dart](packages/dsh_client/lib/src/session_deletion_api.dart)

</details>



### Purpose and Scope
This document covers the technical architecture and implementation details of the DSH Go application shell, the sessions drawer, conversation organization (folders, pinning, sort orders), session search and archival matching, conversation deletion life-cycle, workspace file browsing with file parsing sheets, and the embedded pseudo-terminal subsystem. 

---

### 1. Home Shell and Sessions Drawer Architecture
The home shell orchestrates the main navigation frame of the application, anchoring the `SessionsDrawer` widget which manages conversation lists, filtering, multi-select states, and identity bars. 

The `SessionsDrawer` `[app/lib/ui/shell/sessions_drawer.dart:78-]` listens to workspace changes and connection parameters. It handles block formatting through `drawerBlocks` `[app/test/drawer/drawer_state_test.dart:40-59]` which subdivides sessions into pinned items, active folders, and chronological day-buckets (`SessionDay`).

```mermaid
graph TD
    subgraph "Natural Language Space: Drawer UI Pipeline"
      A["Home Shell Container"] --> B["Sessions Drawer Widget"]
      B --> C["Drawer View State Controller"]
      C --> D["Folder Buckets and Pinned Items"]
      D --> E["Chronological Day Blocks"]
    end

    subgraph "Code Entity Space: Classes & Functions"
      F["SessionsDrawer"]:::code --> G["DrawerViewController"]:::code
      G --> H["drawerBlocks"]:::code
      H --> I["DrawerFolder / PinnedBlock"]:::code
    end

    A --> F
    B --> G
    C --> H
    D --> I

    classDef code font-family:monospace;
```

Sources: `[app/lib/ui/shell/sessions_drawer.dart:78-110]`, `[app/test/drawer/drawer_state_test.dart:40-60]`, `[app/lib/state/drawer_view_state.dart:153-171]`

---

### 2. Folders, Pinning, and Sort Ordering
Conversations can be organized using user-defined folders stored per-host in local storage via `DrawerViewController` `[app/lib/state/drawer_view_state.dart:153-171]`. 

Folders support custom tints (`DrawerFolder.markTints`), emojis, and explicit session ID member lists. The sorting mechanism is managed by `DrawerSort`, supporting `DrawerSort.activity` (using the Host's `updatedAt` timestamp) and `DrawerSort.created` (using the first event timestamp queried via `SessionCreatedController` `[app/lib/state/session_created_state.dart:37-]`).

```mermaid
graph TD
    subgraph "Natural Language Space: Folder & Sort System"
      A["User Folder Management"] --> B["Per-Host SharedPreferences Store"]
      B --> C["Sort Order Dispatcher"]
      C --> D["Activity-based Sorting"]
      C --> E["Creation-based First-Event Query"]
    end

    subgraph "Code Entity Space: Implementation"
      F["DrawerViewController"]:::code --> G["DrawerView.toJson"]:::code
      G --> H["SessionCreatedController"]:::code
      H --> I["sessionCreatedFetcherProvider"]:::code
    end

    A --> F
    B --> G
    C --> H
    E --> I

    classDef code font-family:monospace;
```

Sources: `[app/lib/state/drawer_view_state.dart:32-150]`, `[app/lib/state/drawer_view_state.dart:153-171]`, `[app/lib/state/session_created_state.dart:24-63]`

---

### 3. Session Search, Archive and Matching Pipeline
Session search merges local title matches with ranked remote content hits provided by the Host. The text processing pipeline utilizes `foldForSearch` `[app/lib/state/session_search.dart:28-47]` to normalize full-width characters and case variants while preserving UTF-16 code unit lengths for exact offset indexing.

Matching queries are tokenized via `searchTerms` `[app/lib/state/session_search.dart:50-56]`, and matching ranges are computed using `matchRanges` `[app/lib/state/session_search.dart:60-85]`. Excerpts are formatted with `excerptAround` `[app/lib/state/session_search.dart:91-105]` to fit mobile display bounds.

| Function Name | File Location | Role / Description |
| :--- | :--- | :--- |
| `foldForSearch` | `[app/lib/state/session_search.dart:28-47]()` | Normalizes text width/case while keeping UTF-16 length intact. |
| `searchTerms` | `[app/lib/state/session_search.dart:50-56]()` | Splits queries into unique folded whitespace-separated terms. |
| `matchRanges` | `[app/lib/state/session_search.dart:60-85]()` | Calculates sorted, non-overlapping UTF-16 match slices. |
| `excerptAround` | `[app/lib/state/session_search.dart:91-105]()` | Re-windows content snippets around the primary text match. |

Sources: `[app/lib/state/session_search.dart:28-115]`, `[app/lib/state/session_search.dart:168-180]`

---

### 4. Session Deletion Lifecycle
Session deletion is handled through specialized APIs and state controllers (`session_deletion_state.dart` and `session_deletion_api.dart`). When a session is deleted, associated items are removed from local drawer indexes, pinned storage, folder memberships, and unread caches, before issuing remote termination calls to the active host connection.

Sources: `[packages/dsh_client/lib/src/session_deletion_api.dart:1-50]`, `[app/lib/state/session_deletion_state.dart:1-40]`

---

### 5. Workspace Browsing and File Preview Sheets
The workspace explorer allows navigation of conversation files via `WorkspaceSource` and `ClientWorkspaceSource` `[app/lib/state/workspace_state.dart:38-63]`. Directories are listed, sorted naturally via `compareWorkspaceEntries` `[app/lib/state/workspace_state.dart:115-118]`, and monitored for modifications using `watch` streams.

Table files (CSV/TSV/XLSX) are parsed entirely on the client side using the `sheet_files.dart` engine:
- Delimited texts are parsed via `parseDelimited` `[app/lib/state/sheet_files.dart:57-136]`.
- Excel workbooks (`.xlsx`) are unpacked using a lightweight built-in zip decoder and parsed via `parseXlsx` `[app/lib/state/sheet_files.dart:143-191]`.

Sources: `[app/lib/state/workspace_state.dart:19-69]`, `[app/lib/state/workspace_state.dart:115-155]`, `[app/lib/state/sheet_files.dart:57-191]`

---

### 6. Embedded Terminal Subsystem
The terminal workspace manages conversation-specific pseudo-terminal (PTY) allocations on the Host. The architecture separates UI tab states (`TerminalTab`, `TerminalWorkspaceState`) from remote transport calls through the `TerminalBackend` interface `[app/lib/state/terminal_state.dart:28-44]`.

```mermaid
graph TD
    subgraph "Natural Language Space: Terminal Subsystem"
      A["Terminal Page UI"] --> B["Terminal Workspace Controller"]
      B --> C["Terminal Backend Abstraction"]
      C --> D["Remote Host PTY Stream"]
      D --> E["xterm.js Screen Buffer Model"]
    end

    subgraph "Code Entity Space: Implementation"
      F["TerminalWorkspace"]:::code --> G["TerminalBackend"]:::code
      G --> H["ClientTerminalBackend"]:::code
      H --> I["TerminalTab"]:::code
    end

    A --> F
    B --> G
    C --> H
    D --> I

    classDef code font-family:monospace;
```

`ClientTerminalBackend` `[app/lib/state/terminal_state.dart:45-82]` implements terminal lifecycle actions (`list`, `create`, `rename`, `close`, `retain`, `attach`) using the active `DshClient` session instance.

Sources: `[app/lib/state/terminal_state.dart:28-88]`, `[app/lib/state/terminal_state.dart:116-216]`

---

# Page: Settings, Theming and Performance

# Settings, Theming and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFrames.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFrames.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPack.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPack.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetSprites.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetSprites.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetView.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetView.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFramesTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFramesTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPackTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPackTest.kt)
- [app/lib/l10n/parts/hub_en.arb](app/lib/l10n/parts/hub_en.arb)
- [app/lib/l10n/parts/hub_zh.arb](app/lib/l10n/parts/hub_zh.arb)
- [app/lib/l10n/parts/search_en.arb](app/lib/l10n/parts/search_en.arb)
- [app/lib/l10n/parts/search_zh.arb](app/lib/l10n/parts/search_zh.arb)
- [app/lib/state/engine_settings_state.dart](app/lib/state/engine_settings_state.dart)
- [app/lib/ui/engine_settings/schema_documentation.dart](app/lib/ui/engine_settings/schema_documentation.dart)
- [app/lib/ui/engine_settings/schema_form.dart](app/lib/ui/engine_settings/schema_form.dart)
- [app/lib/ui/pets/pet_sprite.dart](app/lib/ui/pets/pet_sprite.dart)
- [app/lib/ui/pets/pet_stage.dart](app/lib/ui/pets/pet_stage.dart)
- [app/lib/ui/plugins/config/plugin_config_entries.dart](app/lib/ui/plugins/config/plugin_config_entries.dart)
- [app/lib/ui/plugins/config/plugin_config_layout.dart](app/lib/ui/plugins/config/plugin_config_layout.dart)
- [app/lib/ui/plugins/config/plugin_config_page.dart](app/lib/ui/plugins/config/plugin_config_page.dart)
- [app/lib/ui/settings/index/spots.dart](app/lib/ui/settings/index/spots.dart)
- [app/lib/ui/settings/interface_page.dart](app/lib/ui/settings/interface_page.dart)
- [app/test/engine_settings/credential_affinity_test.dart](app/test/engine_settings/credential_affinity_test.dart)
- [app/test/performance/performance_golden_test.dart](app/test/performance/performance_golden_test.dart)
- [app/test/performance/performance_ui_test.dart](app/test/performance/performance_ui_test.dart)
- [app/test/performance/support.dart](app/test/performance/support.dart)
- [app/test/pets/pet_focus_background_test.dart](app/test/pets/pet_focus_background_test.dart)
- [app/test/pets/pet_sprite_pause_test.dart](app/test/pets/pet_sprite_pause_test.dart)
- [app/test/plugin_config/perf_fixture.dart](app/test/plugin_config/perf_fixture.dart)
- [app/test/plugin_config/plugin_config_perf_test.dart](app/test/plugin_config/plugin_config_perf_test.dart)
- [app/test/settings/goldens/interface_dark.png](app/test/settings/goldens/interface_dark.png)
- [app/test/settings/goldens/interface_light.png](app/test/settings/goldens/interface_light.png)
- [app/test/settings/index/index_sync_test.dart](app/test/settings/index/index_sync_test.dart)
- [docs/design/pets.md](docs/design/pets.md)

</details>



## Purpose and Scope
This document specifies the technical architecture and implementation details for Section 2.3 of DSH Go, covering the settings subsystem, indexing and search integration, interface and appearance pages, schemastery-backed engine settings forms, performance policies, refresh rate handling, and the companion pet/whale UI (both in-app and native Android overlay).

Sources: `app/lib/ui/settings/index/spots.dart` [1-236](), `app/lib/ui/settings/interface_page.dart` [1-165](), `app/lib/state/engine_settings_state.dart` [1-190]()

---

## 1. Settings Index, Spots, and Search Integration

The settings navigation and search architecture rely on a centralized index defined in `app/lib/ui/settings/index/spots.dart` [199-236](). This index guarantees that UI pages, search queries, deep links (`dshgo://open/<id>`), and user guide paths remain tightly synchronized without drifting apart.

### Core Components
* **`SettingsPageId`**: An enum representing every distinct settings page in the application, such as `hub`, `models`, `permission`, `appearance`, `interface`, `performance`, and `pets` [app/lib/ui/settings/index/spots.dart:55-90]().
* **`SettingSpot`**: Represents an individual row or interactive section on a settings page. It contains a unique stable ID (e.g., `phone-confirm`, `page:phone`), title label, search frequency (`Freq`), associated deep link, and contextual conditions (`SpotCondition`) [app/lib/ui/settings/index/spots.dart:152-196]().
* **`SettingsPageMeta`**: Metadata describing a settings page, including its parent page in the hub hierarchy, search keywords, allowed deep link aliases, and whether it renders an entry row [app/lib/ui/settings/index/spots.dart:104-149]().
* **`SpotField`**: Binds a settings spot directly to an engine setting schema namespace and key [app/lib/ui/settings/index/spots.dart:94-101]().

Search localization is powered by ARB translation parts (`search_zh.arb` and `search_en.arb`), which map search keywords (e.g., `searchKwTheme`, `searchKwPets`, `searchKwPerformance`) to specific settings spots [app/lib/l10n/parts/search_zh.arb:8-118](). The `index_sync_test.dart` test suite enforces that every settings page renders precisely the rows registered in `SettingsIndex` [app/test/settings/index/index_sync_test.dart:1-6]().

### Diagram: Settings Index and Search Architecture

```mermaid
graph TD
  A["SettingsIndex"] --> B["SettingsPageMeta"]
  A --> C["SettingSpot"]
  B --> D["SettingsPageId.hub"]
  C --> E["SpotField"]
  C --> F["dshgo://open/<id>"]
  G["search_zh.arb / search_en.arb"] --> H["Search Keywords"]
  H --> C
  
  subCode1["app/lib/ui/settings/index/spots.dart"]
  subCode2["app/lib/l10n/parts/search_zh.arb"]
  subCode3["app/test/settings/index/index_sync_test.dart"]
```

Sources: `app/lib/ui/settings/index/spots.dart` [1-236](), `app/lib/l10n/parts/search_zh.arb` [1-118](), `app/test/settings/index/index_sync_test.dart` [1-156]()

---

## 2. Interface, Appearance, and Theming Pages

The interface subsystem manages navigation mode selection (`UiMode`), web application integration, chat display options, quick panel gestures, and table tinting styles [app/lib/ui/settings/interface_page.dart:1-53]().

### Interface Page Implementation
`InterfacePage` is a consumer widget that renders distinct settings sections [app/lib/ui/settings/interface_page.dart:29-53]():
* **Home Mode Selection (`UiMode`)**: Allows switching between native UI mode and web app mode (`UiMode.native`, `UiMode.web`). When switching modes, `InterfacePage.choose` pops the navigation stack to the root and updates `uiModeProvider` [app/lib/ui/settings/interface_page.dart:37-41]().
* **Web App Integration**: Exposes controls for opening the local web screen (`LocalWebScreen`) and toggling phone layouts (`webPhoneLayout`) [app/lib/ui/settings/interface_page.dart:75-93]().
* **Quick Panel & Table Tints**: Manages swipe gestures and zebra-striping/table tinting configurations (`TableTint.follow`, `TableTint.fill`, `TableTint.none`) [app/lib/ui/settings/interface_page.dart:106-163]().
* **Host Engine Namespaces**: Dynamically integrates remote or local engine configuration namespaces (`ui-settings`, `ui-chat`, `ui-conversation`) when served by the active host backend [app/lib/ui/settings/interface_page.dart:33](), [164-165]().

Sources: `app/lib/ui/settings/interface_page.dart` [1-165](), `app/lib/state/engine_settings_state.dart` [1-38]()

---

## 3. Engine Settings Schema Forms

Engine settings are backed by the host's `settings/describe`, `settings/mutate`, and `credentials/*` RPC endpoints [app/lib/state/engine_settings_state.dart:1-11](). Every configuration namespace corresponds to a schemastery schema with a three-layer resolution structure: `base` (deployment/profile beneath), `user` (profile overrides), and the resolved `value`.

### Key Data Structures
* **`FieldRef`**: Identifies a specific field via namespace `ns` and path components `path`, providing a unique string key `ns\u0000path1\u0000path2` [app/lib/state/engine_settings_state.dart:43-61]().
* **`FieldLayer`**: Indicates whether a field's value comes from `inherited`, `user`, or is `locked` via a home patch or command-line overlay [app/lib/state/engine_settings_state.dart:64-74]().
* **`EngineSettings`**: Immutable state container holding namespace views, credential statuses (`CredentialStatus`), active save states (`saving`), validation errors (`errors`), and host accessibility flags [app/lib/state/engine_settings_state.dart:163-190]().

### Schema Resolution Utilities
* **`schemaValueOf(SchemaNode node)`**: Resolves optional wrapper nodes (`union([X, const(undefined)])`) to extract the effective underlying schema node [app/lib/state/engine_settings_state.dart:81-86]().
* **`schemaAt(SchemaNode root, List<String> path)`**: Traverses an object schema tree along `path` to retrieve the target `SchemaNode` [app/lib/state/engine_settings_state.dart:105-123]().
* **`schemaPathDisabled(SchemaNode root, List<String> path)`**: Evaluates inheritance, explicit metadata flags (`meta.disabled`), and ancestral lock states to determine if a schema path is read-only [app/lib/state/engine_settings_state.dart:126-156]().

### Diagram: Engine Settings Schema Form Architecture

```mermaid
graph TD
  A["EngineSettingsProvider"] --> B["EngineSettingsState"]
  B --> C["SettingsNamespaceView"]
  C --> D["SchemaNode (Schemastery)"]
  D --> E["schemaValueOf()"]
  D --> F["schemaAt()"]
  D --> G["schemaPathDisabled()"]
  B --> H["Optimistic Writes / Revision Tracking"]
  
  subCode1["app/lib/state/engine_settings_state.dart"]
```

Sources: `app/lib/state/engine_settings_state.dart` [1-190]()

---

## 4. Performance Policy and Refresh Rate

Performance configurations dictate resource consumption, rendering frame rates, and battery optimization profiles. 

* **Performance Modes**: The settings UI supports distinct performance policies (`performanceAuto`, `performanceFull`, `performanceLight`, `performanceFollowMode`) [app/test/settings/index/index_sync_test.dart:51-57]() which adjust background execution limits and animation fidelity.
* **Refresh Rate & Motion**: Working in tandem with `AppMotion` and `TickerMode` [app/lib/ui/pets/pet_sprite.dart:138-140](), performance settings constrain heavy UI animations and background polling intervals when reduced motion or low-power modes are active.

Sources: `app/test/settings/index/index_sync_test.dart` [51-57](), `app/lib/ui/pets/pet_sprite.dart` [138-140]()

---

## 5. Pets and Whale UI (App and Native Overlay)

The pet subsystem introduces pixel-art mascots (Deepy the whale, whale girl) that act as visual status indicators rather than virtual pets [docs/design/pets.md:1-15]().

### Architectural Specifications
* **Perch & Positioning**: Pets anchor themselves above the uppermost visible UI capsule (input bar, activity banner, or progress strip) using `PetPerch` and `CompositedTransformFollower` to avoid layout lag during keyboard animations [docs/design/pets.md:58-67]().
* **Sprite Rendering (`PetSprite`)**: Renders pixel art by cutting animation cells from sprite sheet grids and scaling them using integer device pixel ratios (`petDevicePixels`, `petScale`) to maintain hard pixel edges [app/lib/ui/pets/pet_sprite.dart:1-36]().
* **Lifecycle & Pause Handling (`PetSpriteState`)**: Freezes timer-based animation playback when the app view is hidden or inactive (`WidgetsBindingObserver`), preventing background battery drain while preserving the current frame upon resume [app/lib/ui/pets/pet_sprite.dart:87-205](), [app/test/pets/pet_sprite_pause_test.dart:80-105]().
* **Android Native Overlay (`PetOverlay.kt`)**: Manages out-of-app floating windows (`TYPE_ACCESSIBILITY_OVERLAY` or `TYPE_APPLICATION_OVERLAY`), bubble interactions, drag-to-dismiss behavior, and quick actions [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt:63-130]().

### Diagram: Pet Sprite Rendering & Lifecycle Data Flow

```mermaid
graph TD
  A["WidgetsBindingObserver"] --> B["PetSpriteState.didChangeAppLifecycleState"]
  B --> C{"_appVisible && _ticking"}
  C -- "True" --> D["_schedule() / Timer Active"]
  C -- "False" --> E["_cancelTimer() / Playback Frozen"]
  F["PetSprite"] --> G["PetSheets.instance.load()"]
  G --> H["ui.Image Decoded"]
  H --> I["CustomPainter / Canvas Draw"]
  
  subCode1["app/lib/ui/pets/pet_sprite.dart"]
  subCode2["app/test/pets/pet_sprite_pause_test.dart"]
  subCode3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt"]
```

Sources: `docs/design/pets.md` [1-152](), `app/lib/ui/pets/pet_sprite.dart` [1-214](), `app/test/pets/pet_sprite_pause_test.dart` [80-105](), `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt` [63-130]()

---

# Page: Localization (l10n)

# Localization (l10n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/l10n/app_en.arb](app/lib/l10n/app_en.arb)
- [app/lib/l10n/app_zh.arb](app/lib/l10n/app_zh.arb)
- [app/lib/l10n/gen/app_localizations.dart](app/lib/l10n/gen/app_localizations.dart)
- [app/lib/l10n/gen/app_localizations_en.dart](app/lib/l10n/gen/app_localizations_en.dart)
- [app/lib/l10n/gen/app_localizations_zh.dart](app/lib/l10n/gen/app_localizations_zh.dart)
- [app/lib/l10n/parts/performance_en.arb](app/lib/l10n/parts/performance_en.arb)
- [app/lib/l10n/parts/performance_zh.arb](app/lib/l10n/parts/performance_zh.arb)
- [app/lib/l10n/parts/update_en.arb](app/lib/l10n/parts/update_en.arb)
- [app/lib/l10n/parts/update_zh.arb](app/lib/l10n/parts/update_zh.arb)
- [app/lib/l10n/parts/view_en.arb](app/lib/l10n/parts/view_en.arb)
- [app/lib/l10n/parts/view_zh.arb](app/lib/l10n/parts/view_zh.arb)
- [app/test/chat/send_controller_test.dart](app/test/chat/send_controller_test.dart)
- [app/test/update/update_golden_test.dart](app/test/update/update_golden_test.dart)
- [app/test/update/update_install_message_test.dart](app/test/update/update_install_message_test.dart)
- [app/tool/guide_sync.py](app/tool/guide_sync.py)
- [app/tool/l10n_merge.py](app/tool/l10n_merge.py)
- [app/tool/test_console_encoding.py](app/tool/test_console_encoding.py)

</details>



## Purpose and Scope
This page details the localization (l10n) architecture of the DSH Go client. It covers the modular per-area ARB (Application Resource Bundle) file organization, the build-time merge pipeline (`app/tool/l10n_merge.py`), the generated Flutter l10n class hierarchy (`app/lib/l10n/gen/app_localizations.dart`), the user guide synchronization and skill validation tooling (`app/tool/guide_sync.py`), and the bilingual terminology and console encoding standards.

---

## 1. ARB Modularization and Directory Architecture
Rather than maintaining monolithic localization files, DSH Go splits localization strings into functional area parts stored under `app/lib/l10n/parts/`. Each area provides corresponding Chinese (`_zh.arb`) and English (`_en.arb`) files (for instance, update messages are defined in `app/lib/l10n/parts/update_zh.arb` [app/lib/l10n/parts/update_zh.arb:1-154]() and `app/lib/l10n/parts/update_en.arb` [app/lib/l10n/parts/update_en.arb:1-81]()). 

During the build process, these part files are merged into the root template files `app/lib/l10n/app_zh.arb` [app/lib/l10n/app_zh.arb:1-208]() and `app/lib/l10n/app_en.arb` [app/lib/l10n/app_en.arb:1-123](), which are then consumed by Flutter's localization generator.

```mermaid
graph TD
    sub-title1["Natural Language Space to Code Entity Space"]
    sub1["Update ARB Parts\napp/lib/l10n/parts/update_zh.arb\napp/lib/l10n/parts/update_en.arb"] -->|Parsed by| tool["l10n_merge.py\napp/tool/l10n_merge.py"]
    sub2["View ARB Parts\napp/lib/l10n/parts/view_zh.arb\napp/lib/l10n/parts/view_en.arb"] -->|Parsed by| tool
    tool -->|Merges into| root["Root ARB Templates\napp/lib/l10n/app_zh.arb\napp/lib/l10n/app_en.arb"]
    root -->|Triggers| flutterGen["flutter gen-l10n"]
    flutterGen -->|Generates Classes| l10nCode["Generated L10n Class\napp/lib/l10n/gen/app_localizations.dart\napp/lib/l10n/gen/app_localizations_zh.dart\napp/lib/l10n/gen/app_localizations_en.dart"]
```
*Sources: `app/lib/l10n/parts/update_en.arb` [app/lib/l10n/parts/update_en.arb:1-81](), `app/lib/l10n/parts/update_zh.arb` [app/lib/l10n/parts/update_zh.arb:1-154](), `app/tool/l10n_merge.py` [app/tool/l10n_merge.py:1-210](), `app/lib/l10n/gen/app_localizations.dart` [app/lib/l10n/gen/app_localizations.dart:1-94]()*

---

## 2. Merge Tooling: `l10n_merge.py`
The script `app/tool/l10n_merge.py` acts as both a pre-flight linter and a deterministic file assembler [app/tool/l10n_merge.py:1-210](). It enforces strict structural and semantic consistency across all translation parts before generating Dart classes.

### Key Validation Checks
* **JSON Validity & Identifiers**: Verifies that every part file is well-formed JSON and that translation keys strictly follow lowerCamelCase conventions (`KEY_RE = re.compile(r'^[a-z][a-zA-Z0-9]*$')`) [app/tool/l10n_merge.py:35-36]().
* **Uniqueness**: Ensures keys are defined in exactly one part file and appear in both the Chinese and English versions of that part [app/tool/l10n_merge.py:147-154]().
* **ICU Message Analysis**: The `parse_message` function scans ICU message strings to extract placeholders, inspect syntax, and ensure that `plural` and `select` blocks contain an explicit `other` case [app/tool/l10n_merge.py:39-106]().
* **Placeholder Synchronization**: Confirms that placeholders extracted from the message strings match the declarations in `@key` metadata blocks [app/tool/l10n_merge.py:168-173]().

```mermaid
graph TD
    sub-title2["Merge Tooling Pipeline & Checks"]
    start["Per-Area ARB Parts"] --> load["load(path)\napp/tool/l10n_merge.py:109-114"]
    load --> keyCheck["Verify lowerCamelCase\napp/tool/l10n_merge.py:145-146"]
    keyCheck --> pairCheck["Verify Dual-Locale Presence\napp/tool/l10n_merge.py:150-154"]
    pairCheck --> icuParse["parse_message(msg)\napp/tool/l10n_merge.py:39-106"]
    icuParse --> icuCheck["Validate Placeholders & 'other' case\napp/tool/l10n_merge.py:73-74,168-173"]
    icuCheck -->|Success| write["Write app_{zh,en}.arb & Run flutter gen-l10n"]
    icuCheck -->|Failure| exit["Exit 1 (Fatal, No Writes)\napp/tool/l10n_merge.py:8-13"]
```
*Sources: `app/tool/l10n_merge.py` [app/tool/l10n_merge.py:1-211]*

---

## 3. Generated L10n Classes
Flutter's `gen-l10n` tool transforms the merged ARB files into strongly-typed Dart classes. The primary entry point is the abstract `L10n` class defined in `app/lib/l10n/gen/app_localizations.dart` [app/lib/l10n/gen/app_localizations.dart:64-94]().

### Core Class Structure
* `L10n.of(BuildContext context)`: Retrieves the active localization instance from the widget tree [app/lib/l10n/gen/app_localizations.dart:69-71]().
* `supportedLocales`: Exposes the list of supported locales (`en`, `zh`) [app/lib/l10n/gen/app_localizations.dart:93]().
* `localizationsDelegates`: Bundles the custom delegate alongside `GlobalMaterialLocalizations`, `GlobalCupertinoLocalizations`, and `GlobalWidgetsLocalizations` [app/lib/l10n/gen/app_localizations.dart:85-90]().
* Concrete implementations `L10nZh` and `L10nEn` provide overridden string getters and formatting functions (e.g., `accessVoiceDownload(int size)`) [app/lib/l10n/gen/app_localizations_zh.dart:9-188](), [app/lib/l10n/gen/app_localizations_en.dart:9-235]().

*Sources: `app/lib/l10n/gen/app_localizations.dart` [app/lib/l10n/gen/app_localizations.dart:1-94](), `app/lib/l10n/gen/app_localizations_zh.dart` [app/lib/l10n/gen/app_localizations_zh.dart:9-188](), `app/lib/l10n/gen/app_localizations_en.dart` [app/lib/l10n/gen/app_localizations_en.dart:9-235]*

---

## 4. Guide Synchronization and Validation (`guide_sync.py`)
User guides located under `docs/guide/` are cross-validated against application assets and ARB keys using `app/tool/guide_sync.py` [app/tool/guide_sync.py:1-271](). This script compiles guides into the on-device `dsh-go-guide` skill package.

```mermaid
graph TD
    sub-title3["Guide Synchronization & ARB Validation Flow"]
    doc["docs/guide/zh/*.md & en/*.md"] -->|Read by| sync["guide_sync.py\napp/tool/guide_sync.py:95-136"]
    arb["ARB Files\napp/lib/l10n/parts/*"] -->|Loaded into Memory| sync
    links["Page Links & Settings Index\npage_links.dart / spots.dart"] -->|Catalog IDs| sync
    sync -->|Validates Nav Annotation| nav["Check <!-- nav: key1,key2 -->\napp/tool/guide_sync.py:104-123"]
    sync -->|Validates Bold UI Strings| bold["Verify **Bold** text in ARB\napp/tool/guide_sync.py:130-132"]
    sync -->|Validates dshgo:// Links| dshLinks["Verify dshgo://open/<id>\napp/tool/guide_sync.py:144-147"]
    sync -->|Export Skill| skill["app/assets/skills/dsh-go-guide/"]
```

### Verification Rules
* **Navigation Annotations**: Lines immediately following `<!-- nav: keyA,keyB -->` must contain a matching code span path (`A › B › C`) [app/tool/guide_sync.py:14-22]().
* **UI Label Boldness**: Every **Bold** term in markdown documentation must correspond to a valid UI label in the locale's ARB or Android XML string resources [app/tool/guide_sync.py:17-18,58-65,130-132]().
* **Deep Links**: Relative `dshgo://open/<id>` links are validated against the app's registered page links (`page_links.dart`) and settings spots index (`spots.dart`) [app/tool/guide_sync.py:19-21,68-85,144-147]().

*Sources: `app/tool/guide_sync.py` [app/tool/guide_sync.py:1-272]*

---

## 5. Bilingual Conventions & Encoding Integrity
DSH Go enforces strict terminological and encoding standards across its localization assets.

### Terminological Rules
* **Chinese Terminology**: In Chinese documentation and ARB parts, the term 对话 (conversation/chat) must be used exclusively. The terms 会话 and 实验 are strictly banned by `guide_sync.py` checks (`BANNED = {'zh': ('会话', '实验'), 'en': ()}`) [app/tool/guide_sync.py:22-23,40]().

### Encoding Robustness
To ensure that CLIs and scripts emit UTF-8 correctly even when piping through legacy Windows code pages (`cp1252`, `cp936`), console encoding behavior is verified via unit tests in `app/test/test_console_encoding.py` [app/tool/test_console_encoding.py:1-66]().

| Test Class / Script | Target File | Verification Focus |
| :--- | :--- | :--- |
| `ConsoleEncodingTest` | `app/tool/test_console_encoding.py` [app/tool/test_console_encoding.py:24-64]() | Validates that Chinese characters and error marks pass through legacy code-page pipes without decoding errors. |
| `l10n_merge.py` | `app/tool/l10n_merge.py` [app/tool/l10n_merge.py:1-210]() | Ensures atomic failures (exits with code 1 and writes nothing) upon encountering missing or mismatched ARB entries. |
| `guide_sync.py` | `app/tool/guide_sync.py` [app/tool/guide_sync.py:1-271]() | Enforces synchronization between markdown guide documentation and runtime app UI text keys. |

*Sources: `app/tool/guide_sync.py` [app/tool/guide_sync.py:1-271](), `app/tool/test_console_encoding.py` [app/tool/test_console_encoding.py:1-66](), `app/tool/l10n_merge.py` [app/tool/l10n_merge.py:1-211]*

---

# Page: Scheduled Tasks and Authorization

# Scheduled Tasks and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/en-01-chat.md](app/assets/skills/dsh-go-guide/en-01-chat.md)
- [app/assets/skills/dsh-go-guide/zh-01-chat.md](app/assets/skills/dsh-go-guide/zh-01-chat.md)
- [app/lib/ui/features/schedule_editor/schedule_authorization.dart](app/lib/ui/features/schedule_editor/schedule_authorization.dart)
- [app/lib/ui/features/schedule_editor/schedule_editor_page.dart](app/lib/ui/features/schedule_editor/schedule_editor_page.dart)
- [app/lib/ui/features/schedule_editor/schedule_pickers.dart](app/lib/ui/features/schedule_editor/schedule_pickers.dart)
- [app/lib/ui/features/schedules_page.dart](app/lib/ui/features/schedules_page.dart)
- [app/test/chat/auto_approve_test.dart](app/test/chat/auto_approve_test.dart)
- [app/test/features/schedule_editor_test.dart](app/test/features/schedule_editor_test.dart)
- [app/test/notify/schedule_authorization_checks.dart](app/test/notify/schedule_authorization_checks.dart)
- [docs/guide/en/01-chat.md](docs/guide/en/01-chat.md)
- [docs/guide/zh/01-chat.md](docs/guide/zh/01-chat.md)
- [runtime/patches/pins.json](runtime/patches/pins.json)
- [runtime/patches/zzzzzzzz-schedule-authorization.diff](runtime/patches/zzzzzzzz-schedule-authorization.diff)
- [runtime/tests/schedule-authorization.test.mjs](runtime/tests/schedule-authorization.test.mjs)

</details>



## Purpose and Scope

This document details the architecture and implementation of scheduled automation tasks and their dedicated authorization protocol within DSH Go. Scheduled tasks allow users to execute recurring or delayed prompt operations on local or remote engines. Because autonomous execution carries systemic risk, DSH Go enforces a strict security model: scheduled task creation and updates cannot be bypassed by chat-wide permission presets, auto-review, or conversational auto-approval. Instead, they require a separate, explicit user challenge flow managed by the Flutter client [app/lib/ui/features/schedule_editor/schedule_authorization.dart:7-129]() and enforced by a runtime Node.js patch in the underlying engine [runtime/patches/zzzzzzzz-schedule-authorization.diff:1-131]().

---

## 1. Schedule Editor UI and State Management

The schedule editor provides a form interface for creating and modifying tasks. It is implemented by `ScheduleEditorPage` and associated state helpers [app/lib/ui/features/schedule_editor/schedule_editor_page.dart:47-110]().

### Form Layout and Draft State

`ScheduleEditorPage` manages three main categories of fields:
- **Metadata**: Task title (`maxScheduleTitle` capped at 120 characters) and prompt instructions [app/lib/ui/features/schedule_editor/schedule_editor_page.dart:43-65]().
- **Timing**: Repeat selector (`RepeatKind`), clock time, month days, interval seconds, advanced cron expressions, and time zone selection [app/lib/ui/features/schedule_editor/schedule_editor_page.dart:151-190]().
- **Target Context (Creation Only)**: Destination conversation session ID (`_sessionId`), workspace identifier (`_workspaceId`), and model selection (`_model`) [app/lib/ui/features/schedule_editor/schedule_editor_page.dart:72-76]().

Changes are maintained within an immutable `ScheduleDraft` model. When saving an existing task, the editor computes differences against the original record and sends an update command containing the expected snapshot and changes [app/lib/ui/features/schedule_editor/schedule_editor_page.dart:1-11]().

```mermaid
graph TD
  A["ScheduleEditorPage"] --> B["ScheduleDraft"]
  B --> C["RepeatKindPicker"]
  B --> D["ClockPicker"]
  B --> E["TimeZonePicker"]
  A --> F["ScheduleAuthorization"]
  F --> G["DshClient.rpc"]
  
  subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Schedule editor UI components and state linkage.*

Sources: `app/lib/ui/features/schedule_editor/schedule_editor_page.dart:47-198`, `app/lib/ui/features/schedule_editor/schedule_authorization.dart:7-21`

---

## 2. Schedule Authorization Challenge Flow

When saving a task, the runtime engine intercepts the operation and issues a waterfall question event with the purpose set to `schedule-authorization`. The Flutter client handles this through the `ScheduleAuthorization` controller [app/lib/ui/features/schedule_editor/schedule_authorization.dart:7-21]().

### Lifecycle and Scoping

The `ScheduleAuthorization` class provides scoped interception with strict security boundaries:
1. **Subscription & Replay**: It listens to `client.hostEvents` and multiplexer connection states, immediately replaying any pending requests buffered by the multiplexer [app/lib/ui/features/schedule_editor/schedule_authorization.dart:22-35]().
2. **Session Binding**: An editor save owns only schedule questions originating from its destination session [app/lib/ui/features/schedule_editor/schedule_authorization.dart:51-56](). Switching sessions or closing the scope automatically rejects pending requests associated with the previous scope [app/lib/ui/features/schedule_editor/schedule_authorization.dart:37-49]().
3. **Strict Validation**: The user must explicitly select the exact option label `授权 / Authorize`. Partial selections, custom strings, rejections, or timeouts fail closed and prevent saving [app/lib/ui/features/schedule_editor/schedule_authorization.dart:89-108]().

```mermaid
sequenceDiagram
  participant U as "User"
  participant P as "ScheduleEditorPage"
  participant A as "ScheduleAuthorization"
  participant C as "DshClient"
  participant R as "NodeEngine"

  P->>C: "schedule/update or create"
  R->>C: "UserQuestionRequestedEvent (purpose: schedule-authorization)"
  C->>A: "_event(HostEvent)"
  A->>P: "onChanged() -> notify listeners"
  P->>U: "Display QuestionCard with instructions & timing"
  U->>P: "Tap '授权 / Authorize' + '提交'"
  P->>A: "answer(request, answers)"
  A->>C: "answerQuestion(request, answers)"
  C->>R: "Submit authorization response"
  R->>P: "Save committed successfully"
```
*Diagram: Sequence flow of the schedule authorization challenge.*

Sources: `app/lib/ui/features/schedule_editor/schedule_authorization.dart:7-129`, `app/test/notify/schedule_authorization_checks.dart:106-190`

---

## 3. Runtime Engine Patch (`dshGoAuthorize`)

In the underlying Node.js runtime environment, scheduled task modules (`@deepseek-ai/dsh-schedule`) are modified via runtime patches located in `runtime/patches/zzzzzzzz-schedule-authorization.diff` [runtime/patches/zzzzzzzz-schedule-authorization.diff:1-131]().

### Key Patch Functions

- **`create` and `update` Interception**: Both methods in `ScheduleService` are patched to clone input requests and invoke `this.dshGoAuthorize(sessionId, record, operation, signal)` prior to committing records to storage [runtime/patches/zzzzzzzz-schedule-authorization.diff:31-48, 63-84]().
- **`dshGoAuthorize`**: Resolves the target session agent, verifies that the system is not stopping, and dispatches a user question request via the `userQuestions` service context [runtime/patches/zzzzzzzz-schedule-authorization.diff:122-131]().
- **`dshGoAssertFuture`**: Validates that the resolved task trigger timestamp has not already passed [runtime/patches/zzzzzzzz-schedule-authorization.diff:118-121]().

Sources: `runtime/patches/zzzzzzzz-schedule-authorization.diff:1-131`, `runtime/tests/schedule-authorization.test.mjs:1-130`

---

## 4. Auto-Approve Bypass Prevention

To prevent privilege escalation where a chat configured with chat-wide auto-approval could silently create or modify recurring autonomous tasks, the client explicitly excludes schedule authorization questions from auto-approval routines [app/test/chat/auto_approve_test.dart:124-156]().

### Verification in Chat State

`ChatController` handles tool approvals and auto-answering (`allowAll`), but unit tests confirm that schedule authorization prompts are strictly segregated:
- Ordinary tool approval requests (e.g., executing shell commands) can be auto-approved when `autoApprove` is enabled [app/test/chat/auto_approve_test.dart:82-105]().
- Requests where `purpose == 'schedule-authorization'` or IDs starting with `dsh-go-schedule-authorization-` are ignored by auto-answer routines, ensuring they remain pending on a visible modal question card awaiting manual user interaction [app/test/chat/auto_approve_test.dart:124-156]().

```mermaid
graph TD
  subgraph ChatController ["ChatController"]
    E["ApprovalRequestedEvent"] --> F{"autoApprove enabled?"}
    F -- Yes --> G["respondApproval(allowOnce)"]
    
    Q["UserQuestionRequestedEvent"] --> H{"Is schedule-authorization?"}
    H -- Yes --> I["Hold in state.questions (Never Auto-Answer)"]
    H -- No --> J["Standard Question Handling"]
  end

  subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Separation of standard tool approvals from schedule authorizations.*

Sources: `app/test/chat/auto_approve_test.dart:74-167`

---

# Page: Android Native Layer

# Android Native Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/AssetSeekableInputStream.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/AssetSeekableInputStream.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStream.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStream.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/TarExtractor.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/TarExtractor.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectUpgradeAliasTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectUpgradeAliasTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ManagedSkillInstallerTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ManagedSkillInstallerTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStreamTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStreamTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeHomeSwapTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeHomeSwapTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicyTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicyTest.kt)
- [app/lib/ui/web/web_file_chooser.dart](app/lib/ui/web/web_file_chooser.dart)
- [app/lib/ui/web/web_view_page.dart](app/lib/ui/web/web_view_page.dart)
- [app/pubspec.lock](app/pubspec.lock)
- [app/test/web/web_file_chooser_page_test.dart](app/test/web/web_file_chooser_page_test.dart)
- [app/test/web/web_file_chooser_test.dart](app/test/web/web_file_chooser_test.dart)

</details>



The Android native layer (`app/android/`) serves as the core hosting environment for the DSH Go application. It bridges the Flutter UI layer with low-level Android system capabilities, manages the lifecycle of the embedded Linux runtime environment via `proot`, handles process-wide state, and exposes various native platform services through standard Flutter `MethodChannel` bindings initialized in `MainActivity` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:39-69]().

This page provides a high-level architectural overview of the Android native layer. For deeper implementation details, refer to the following child pages:
- [Runtime Hosting on Android](#3.1)
- [Phone Control](#3.2)
- [Other Native Plugins](#3.3)

---

## Native Architecture and Plugin Integration

The entry point for the Android application is `MainActivity`, which initializes a persistent `FlutterEngine` instance and registers all native plugins, such as `RuntimePlugin`, `PhonePlugin`, `SharePlugin`, and `WebFilesPlugin` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:39-69](). This architecture ensures that background operations, notifications, and process-wide state survive activity recreation and user navigation.

```mermaid
graph TD
    subgraph "Flutter Layer"
        UI["Flutter UI / Riverpod"]
    end
    subgraph "Native Bridge"
        MC["MethodChannel"]
    end
    subgraph "MainActivity [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt]"
        FE["FlutterEngineCache"]
        RP["RuntimePlugin"]
        PP["PhonePlugin"]
        WP["WebFilesPlugin"]
        SP["SharePlugin"]
    end
    subgraph "Core Subsystems"
        RC["RuntimeController [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt]"]
        RI["RuntimeInstaller [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt]"]
    end

    UI --> MC --> FE
    FE --> RP --> RC
    FE --> PP
    FE --> WP
    FE --> SP
    RC --> RI
```
Sources: `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:31-69`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt:24-54`

---

## 3.1 Runtime Hosting on Android

The runtime hosting subsystem manages the installation, extraction, and execution of the Linux environment (`rootfs`) required to run the DeepSeek Harness engine locally on Android devices. 

`RuntimeController` acts as the process-wide owner of the local runtime, tracking phase changes (`NOT_INSTALLED`, `INSTALLING`, `INSTALLED`, `STARTING`, `RUNNING`, `ERROR`), stream logging, and safe-mode recovery triggers [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt:24-115]. The package extraction pipeline uses `RuntimeInstaller` alongside `TarExtractor` and `ParallelXZInputStream` to unpack compressed archives efficiently while preserving user workspace files and supporting transactional atomic activation [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt:29-133].

For detailed information on rootfs extraction, proot configuration, managed skills, and crash classification, see [Runtime Hosting on Android](#3.1).

```mermaid
graph TD
    subgraph "Runtime Initialization Pipeline"
        Start[Manifest Load] --> Check{Is Current Version?}
        Check -- No --> Unpack[RuntimeInstaller.install]
        Unpack --> Verify[SHA-256 Checksum Verification]
        Verify --> Extract[TarExtractor / ParallelXZInputStream]
        Extract --> Activate[activateRootfs Atomic Swap]
        Check -- Yes --> Run[DshProcess Spawn]
        Activate --> Run
    end
```
Sources: `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt:29-133`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt:24-115`

---

## 3.2 Phone Control

The phone control subsystem provides device automation capabilities, enabling AI models to interact with the Android OS via an accessibility driver. It includes tool schemas, screen capture utilities (`ScreenDigest`, `TreeCapture`), security enforcement through `SafetyGate`, and visual debugging overlays (`OverlayBall`, `ControlOverlay`).

Additionally, it supports privileged background modes (such as Do Not Disturb control via `BackgroundControl`) and multiple execution transports including Shizuku, Sui, Root, and ADB.

For detailed information on screen capture, tool catalogs, safety gates, and privileged transports, see [Phone Control](#3.2).

---

## 3.3 Other Native Plugins

The native layer includes several auxiliary plugins providing specialized platform capabilities:
- **Pet Overlay Plugin**: Manages animated sprite packs and mascot overlays rendered above other applications [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:57]().
- **Web Files Plugin**: Integrates WebView file choosers, download handling, and security policies [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:61]().
- **Diagnostics & Share Plugins**: Collect system health telemetry, export logs, and handle incoming share intents from external applications [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:50,52]().

For detailed information on sprite management, WebView policies, and diagnostic utilities, see [Other Native Plugins](#3.3).

---

# Page: Runtime Hosting on Android

# Runtime Hosting on Android

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/AssetSeekableInputStream.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/AssetSeekableInputStream.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/GuestSetup.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/GuestSetup.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ManagedSkillInstaller.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ManagedSkillInstaller.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStream.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStream.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeInstaller.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/TarExtractor.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/TarExtractor.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunchTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunchTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectUpgradeAliasTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectUpgradeAliasTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/Issue75HeapOomTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/Issue75HeapOomTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ManagedSkillInstallerTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ManagedSkillInstallerTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStreamTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ParallelXZInputStreamTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ProcessLaunchGuardTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ProcessLaunchGuardTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeHomeSwapTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeHomeSwapTest.kt)
- [app/assets/skills/dsh-go-support/SKILL.md](app/assets/skills/dsh-go-support/SKILL.md)
- [app/assets/skills/dsh-go-support/manifest.json](app/assets/skills/dsh-go-support/manifest.json)
- [app/lib/ui_config/ui_skill.dart](app/lib/ui_config/ui_skill.dart)
- [app/test/ui_config/support_skill_test.dart](app/test/ui_config/support_skill_test.dart)
- [runtime/direct/dns.mjs](runtime/direct/dns.mjs)
- [runtime/direct/proot-dns.mjs](runtime/direct/proot-dns.mjs)
- [runtime/tests/direct/dns.test.mjs](runtime/tests/direct/dns.test.mjs)

</details>



## Purpose and Scope
This document covers the technical architecture of the local Linux runtime host layer within the `dsh-app` Android application. It details how the distribution rootfs is installed and extracted, how the `dsh web` process is spawned via PRoot or the direct glibc planner (`DshProcess.kt`, `DirectLaunch.kt`), how network name resolution is handled (`dns.mjs`), how guest environment scripts and managed skills are injected (`GuestSetup.kt`), and how runtime crashes are classified and mitigated via safe mode (`CrashClassifier.kt`, `RuntimeController.kt`).

---

## 1. Runtime Installation, Extraction, and Durability
The local runtime package consists of a compressed rootfs tarball packaged with the application assets. Extraction and installation are managed by the runtime initialization components, which use custom streaming filters to handle parallel decompression and safe directory swapping.

Durability and atomic updates are validated via state barrier tests (`RuntimeDurabilityTest.kt`), ensuring that partial extractions or aborted retirements never leave the active environment in an inconsistent state.

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["Asset Archive"] -->|Read| B["TarExtractor.kt"]
        B -->|Decompress| C["ParallelXZInputStream.kt"]
        C -->|Stage Rootfs| D["RuntimeDurabilityTest.kt"]
        D -->|Atomic Swap| E["RuntimeInstaller.kt"]
    end
```
*Diagram 1: Runtime extraction pipeline bridging archive deployment to durability management.*
Sources: `app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt`

- **Data Barrier & Retirement:** When upgrading or initializing the rootfs, files are staged in a temporary directory (`staging/`) before hitting the durability barriers [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt:20-60]().
- **Rollback Guard:** If a directory sync operation fails during activation, the active rootfs and user configuration files (such as `root/.dsh/dsh-go/ui.json`) remain fully intact [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt:62-75]().

Sources:
- `app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeDurabilityTest.kt`

---

## 2. Process Launch & Management (`DshProcess` & PRoot)
The `DshProcess` class (`DshProcess.kt`) controls the lifecycle of the `dsh web` process. It determines whether to launch via PRoot or direct execution, configures process environment variables, sets up path bindings, and handles stdout/stderr streaming via the `Listener` interface.

```mermaid
graph TD
    subgraph "Process Launch Flow"
        FP["DshProcess.start"] --> SL["DirectLaunch.select"]
        SL -->|Direct Incompatible| PR["PRoot Environment Setup"]
        SL -->|Direct Compatible| DR["Direct Glibc Loader"]
        PR --> PN["Expand Variables & Mounts"]
        PN --> SP["ProcessBuilder.start"]
        DR --> SP
        SP --> RD["Listener.onReady"]
    end
```
*Diagram 2: `DshProcess` launch state machine and execution routing.*
Sources: `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt`

### Key Implementation Details
- **Process Ownership:** `DshProcess` coordinates cleanup state across launcher replacements within the same app process using `RuntimeProcessOwnership` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt:43-47]().
- **Port Allocation:** Dynamic port binding is handled via `pickPort()`, supplying a local loopback listener port passed to the runtime flag arguments [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt:48-96]().
- **Guest Environment Injection:** Environment variables, including `DSH_GO_RUNTIME_ROOT` and optional `NODE_OPTIONS`, are injected into the child execution context [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt:104-106]().

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt`
- `app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/ProcessLaunchGuardTest.kt`

---

## 3. Direct Launch & Custom DNS Shims (`DirectLaunch`, `dns.mjs`)
To bypass PRoot overhead on compatible devices, `DirectLaunch.kt` implements a direct glibc loader planner. Because Android's Bionic libc and containerized glibc handle name resolution differently, custom DNS shims are required.

```mermaid
graph TD
    subgraph "DNS Resolution Architecture"
        N["Node.js Application"] -->|dns.lookup| D["dns.mjs"]
        D -->|Read Resolv & Hosts| RC["/etc/resolv.conf"]
        D -->|Query c-ares| CA["c-ares Resolver Channel"]
        CA -->|UDP Query| NS["Configured Nameserver"]
    end
```
*Diagram 3: Direct execution DNS resolution path using c-ares.*
Sources: `runtime/direct/dns.mjs`, `runtime/direct/proot-dns.mjs`

### Compatibility and Fallback Rules
- **ABI Restrictions:** Direct launch requires `arm64-v8a` or `x86_64` ABIs and verified paths for `ld-linux` and `/opt/node/bin/node` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:76-89]().
- **PRoot Fake Hard Links (`.l2s`):** PRoot maintains fake hard links in `root/.l2s`. Direct launch checks for compatibility; if unmigrated link records are present, launch falls back to PRoot until tidied [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:110-117]().
- **c-ares DNS Resolution (`dns.mjs`):** Node's default glibc getaddrinfo reads host files rather than unpacked guest environments and sends A/AAAA queries on a single socket (which fails if AAAA is refused). `dns.mjs` implements an isolated c-ares channel per address family using `resolv.conf` and `/etc/hosts` [runtime/direct/dns.mjs:1-75]().
- **PRoot DNS Import (`proot-dns.mjs`):** In PRoot execution modes, `NODE_OPTIONS` imports `proot-dns.mjs` to force the same robust resolution behavior [runtime/direct/proot-dns.mjs:1-12]().

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt`
- `runtime/direct/dns.mjs`
- `runtime/direct/proot-dns.mjs`
- `runtime/tests/direct/dns.test.mjs`

---

## 4. Guest Environment & Managed Skills (`GuestSetup`)
The `GuestSetup` object (`GuestSetup.kt`) generates and maintains small configuration files inside the rootfs prior to each engine boot. This includes writing global agent instructions (`root/.dsh/AGENTS.md`), visual reply schemas, and system diagnostics snapshots.

- **Managed AGENTS Marker:** AGENTS generation checks for an explicit user marker (`<!-- dsh-app:managed`). If the user deletes or modifies this marker, automated overrides are bypassed [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/GuestSetup.kt:20-25, 104-106]().
- **Visual UI Prompts (`dsh-ui`):** When enabled, instructions for rendering native UI components via fenced ` ```dsh-ui ` JSON blocks are appended to the guest agent prompt [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/GuestSetup.kt:49-70]().
- **Diagnostics Snapshot Integration:** Environment metrics, version tags, and recent logs are serialized to `root/.dsh/dsh-app/diagnostics.md` for zero-click agent diagnostics [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/GuestSetup.kt:72-94]().

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/GuestSetup.kt`

---

## 5. Crash Classification and Safe Mode (`CrashClassifier`, `RuntimeController`)
When the local runtime terminates unexpectedly, `CrashClassifier.kt` inspects exit codes, runtime uptime, and tail log output to categorize the failure and dictate recovery behavior.

```mermaid
graph TD
    subgraph "Crash Classification Pipeline"
        EX["Process Exit"] --> CK{Exit Code & Tail Logs}
        CK -->|No Space Error| NS["FailureKind.NO_SPACE"]
        CK -->|V8 Heap Limit OOM| HEAP["FailureKind.STARTUP_FAILED"]
        CK -->|Exec / Direct Failure| LF["FailureKind.LAUNCH_FAILED"]
        CK -->|Unmarked Exit| KILLED["FailureKind.KILLED"]
        CK -->|Fatal Marker Before Ready| ST["FailureKind.STARTUP_FAILED"]
        CK -->|Fatal Within 120s| CE["FailureKind.CRASHED_EARLY"]
        CK -->|Fatal After 120s| CL["FailureKind.CRASHED_LATE"]
    end
```
*Diagram 4: Classification routing rules for unexpected runtime terminations.*
Sources: `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt`

### Failure Kinds and Counting Rules
| FailureKind | Description | Counts Toward Safe Mode? |
| :--- | :--- | :--- |
| `LAUNCH_FAILED` | Shell loader or direct preload failed before start. | No |
| `STARTUP_FAILED` | Exited with fatal marker or V8 heap OOM before ready. | **Yes** [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt:28]() |
| `CRASHED_EARLY` | Crashed within 120 seconds (`EARLY_WINDOW_MS`) of ready state. | **Yes** [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt:28, 71]() |
| `CRASHED_LATE` | Crashed after running past the early window. | No |
| `KILLED` | Exited without recognized markers (e.g., OOM killer, signal). | No |
| `NO_SPACE` | Disk space exhausted (`ENOSPC`). | No |

- **V8 Heap OOM Detection:** Explicit V8 JavaScript heap exhaustion errors (`FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory`) are caught and treated as startup failures to prevent infinite silent restart loops [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt:83-86]() & [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/Issue75HeapOomTest.kt:6-20]().
- **Safe Mode Trigger:** Accumulating consecutive counting failures increments strike counters in persistent storage (`RuntimeController.kt`), eventually forcing the runtime to boot into the rescue profile configuration rather than the standard web interface.

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/CrashClassifier.kt`
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt`
- `app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/Issue75HeapOomTest.kt`

---

# Page: Phone Control

# Phone Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneGuest.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneGuest.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SystemActions.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SystemActions.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCorePromptOwnerTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCorePromptOwnerTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolSchemaTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolSchemaTest.kt)
- [app/assets/skills/dsh-go-guide/en-04-phone-control.md](app/assets/skills/dsh-go-guide/en-04-phone-control.md)
- [app/assets/skills/dsh-go-guide/en-11-faq.md](app/assets/skills/dsh-go-guide/en-11-faq.md)
- [app/assets/skills/dsh-go-guide/zh-04-phone-control.md](app/assets/skills/dsh-go-guide/zh-04-phone-control.md)
- [app/assets/skills/dsh-go-guide/zh-11-faq.md](app/assets/skills/dsh-go-guide/zh-11-faq.md)
- [docs/guide/en/04-phone-control.md](docs/guide/en/04-phone-control.md)
- [docs/guide/zh/04-phone-control.md](docs/guide/zh/04-phone-control.md)

</details>



## Purpose and Scope

The **Phone Control** subsystem provides autonomous Android device automation for DSH Go, allowing the AI model to read screens, open applications, simulate taps and gestures, execute intents, and manage notifications. Phone control operates strictly via the local engine and is disabled when Safe mode is active [docs/guide/en/04-phone-control.md:3-3]().

This parent page outlines the high-level architecture of the phone control layer, bridging screen capture, tool execution, safety governance, and privileged execution modes. For deep technical details, refer to the child pages:
- [Accessibility Screen Capture and Tools](#3.2.1) — Screen digestion, element trees, tool implementations, safety gating, and floating overlays.
- [Privileged Background Mode (Do Not Disturb)](#3.2.2) — Background automation, virtual displays, protocol frames, and action gates.
- [Privileged Transports: Shizuku, Sui, Root, ADB](#3.2.3) — Privilege escalation wrappers for automated accessibility recovery and background execution.

---

## Architectural Overview

The phone control stack coordinates between the native Android accessibility layer, the local Python/C++ engine running via proot, and the Flutter user interface. The `PhoneControl` class serves as the process-wide owner managing service lifecycles, configuration preferences, and system actions [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt:37-44]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["User Request / Chat Task"] --> NL2["Model Tool Call (mcp__phone__*)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NL2 --> PC["PhoneCore [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt:36-41]()"]
        PC --> PTC["PhoneToolCatalog [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt:11-25]()"]
        PC --> SG["SafetyGate [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt:8-19]()"]
        PC --> SW["SerialWorker [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt:40-40]()"]
        SW --> DRV["PhoneDriver / Accessibility Service"]
    end

    Sources: app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt, app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt
```

### Core Components

1. **Tool Catalog (`PhoneToolCatalog`)**: Defines the fixed schema set exposed to the MCP server (`mcp__phone__<name>`), including screen observation, app launching, tap/scroll/type gestures, and intents [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt:11-25]().
2. **Execution Engine (`PhoneCore`)**: Routes tool requests, handles serial worker execution budgets, tracks action summaries, and manages interactive user confirmation blocks [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt:36-41]().
3. **Safety Governance (`SafetyGate` & `SafetyRules`)**: Evaluates package permissions, deny lists, write validations, and sensitive field masks to protect against prompt injection and unauthorized modifications [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt:8-19]().
4. **Overlays & UI Feedback**: Manages the floating control capsule, interactive cards, and status bar elements during execution.

Sources: `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt`

---

## Sub-Topics and Child Links

| Topic | Description | Link |
| :--- | :--- | :--- |
| **Accessibility Screen Capture and Tools** | Window content digestion, node tree capture, driver interfaces, MCP tool schemas, safety rules, and overlay components. | [Accessibility Screen Capture and Tools](#3.2.1) |
| **Privileged Background Mode (DND)** | Background automation, virtual displays, protocol frames, path policies, and action gating. | [Privileged Background Mode (Do Not Disturb)](#3.2.2) |
| **Privileged Transports** | Integration with Shizuku, Sui, Root, and ADB for automatic accessibility recovery and elevated execution channels. | [Privileged Transports: Shizuku, Sui, Root, ADB](#3.2.3) |

Sources: `docs/guide/en/04-phone-control.md`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt`

---

# Page: Accessibility Screen Capture and Tools

# Accessibility Screen Capture and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneGuest.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneGuest.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SystemActions.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SystemActions.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCorePromptOwnerTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCorePromptOwnerTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolSchemaTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolSchemaTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/CollectedItemsPageTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/CollectedItemsPageTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigestTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigestTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationFormatTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationFormatTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdictTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdictTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContentTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContentTest.kt)
- [app/lib/l10n/parts/a11y_restore_en.arb](app/lib/l10n/parts/a11y_restore_en.arb)
- [app/lib/l10n/parts/a11y_restore_zh.arb](app/lib/l10n/parts/a11y_restore_zh.arb)
- [app/test/phone/a11y_restore_test.dart](app/test/phone/a11y_restore_test.dart)
- [docs/guide/en/11-faq.md](docs/guide/en/11-faq.md)
- [docs/guide/zh/11-faq.md](docs/guide/zh/11-faq.md)

</details>



## Purpose and Scope
This page documents the Android accessibility automation and screen capture subsystem in `dsh-Go`, located primarily under `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/` and `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/`. This subsystem enables the AI model to observe the device's UI via accessibility trees and screenshots, execute actions with strict safety checks, maintain token-efficient screen digests, and render interactive overlay controls.

---

## 1. Accessibility Tree Capture and Window Analysis
The accessibility capture pipeline queries the system for active windows, filters chrome elements, handles sensitive or unreadable views, and builds a lightweight intermediate representation (`UiNode`, `UiWindow`) used by formatting and driver layers.

### Key Classes and Functions
* `TreeCapture`: Singleton object responsible for scanning accessibility windows via `AccessibilityService.windows`, sorting them by layer, and converting raw nodes into platform-agnostic structures [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:59-137]().
* `Capture`: Represents a single read of windows on the main display, holding native node references (`AccessibilityNodeInfo`), keyboard state, and window meta flags like `hiddenWindowTitle` and `unreadableWindowTitle` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:16-48]().
* `WindowContent`: Utility object that distinguishes between empty layout shells, usable text-poor views, and missing root gaps (such as secure or filtered application dialogs) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt:1-36]().
* `UiNode` / `UiWindow` / `Box`: Plain data classes modeling nodes, windows, and rectangular pixel boundaries without depending on Android UI framework classes directly, enabling JVM unit testing [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:1-85]().
* `CollectedItems`: Manages deduplicated list collection during scroll-and-collect loops, ensuring items are matched by text and order [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:91-126]().

```mermaid
graph TD
    AccessibilityService["AccessibilityService.windows"] --> TreeCapture["TreeCapture.capture()"]
    TreeCapture --> WindowAnalysis["WindowContent.usable() / rootGap()"]
    WindowAnalysis --> CaptureResult["Capture (List<UiWindow>, List<AccessibilityNodeInfo>)"]
    CaptureResult --> ScreenFormat["ScreenFormat.format()"]

    sub5["Sources"]
    sub5 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:59-137"]
    sub5 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt:1-36"]
    sub5 --- f3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:1-85"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:59-137](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt:1-36](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:1-85]()

---

## 2. Screen Formatting, Digestion, and Verdicts
To minimize token usage and prevent models from processing stale or verbose trees, raw accessibility trees are formatted into concise text representations, digested against previous observations, and paired with verifiable action verdicts.

### Key Components
* `ScreenFormat`: Converts `ScreenInput` into a `FormattedScreen` containing numbered interactive elements, zone markers (`顶部`, `中部`, `底部`), and character budget limitations [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt:24-167]().
* `ScreenDigest`: Compares the current formatted screen against the previous screen. If elements match in order and count, unchanged lines are collapsed (e.g., `（与 s7 相同，编号不变）`), saving model tokens [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt:12-48]().
* `ScreenVerdict`: Generates status notes after actions (such as `界面没有明显变化。`, `内容没有变化，可能已经到头了。`, or keyboard state transitions) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt:11-35]().
* `ScreenObservation`: Tracks context stability, package names, window lists, and keyboard visibility across observation steps [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt:4-43]().

```mermaid
graph TD
    FormattedScreen["FormattedScreen"] --> ScreenDigest["ScreenDigest.text()"]
    PreviousScreen["Previous FormattedScreen"] --> ScreenDigest
    ScreenDigest --> OutputText["Concise Delta Text"]
    ActionExecution["PhoneAction execution"] --> ScreenVerdict["ScreenVerdict.note()"]

    sub6["Sources"]
    sub6 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt:24-167"]
    sub6 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt:12-48"]
    sub6 --- f3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt:11-35"]
    sub6 --- f4["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt:4-43"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt:24-167](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt:12-48](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt:11-35](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt:4-43]()

---

## 3. Main Screen Driver and Screen Shooter
`MainScreenDriver` coordinates interaction loops on the primary display, managing timeouts, availability checks, and execution coordination with `ScreenShooter`.

### Implementation Details
* `MainScreenDriver`: Implements `PhoneDriver` for `PhoneScreen.MAIN`. Blocks bridge worker threads within strict time budgets (observe < 5s, actions < 15s, collection < 100s). Re-reads trees and verifies element fingerprints before executing any action [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt:42-139]().
* `ScreenShooter`: Captures window or display bitmaps (API 30+), hides overlays during capture if necessary, greys out sensitive word bounding boxes, draws element number markers, and compresses JPEGs with dimension scaling [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:40-130]().
* `ImageGeometry`: Maps image pixel coordinates back to physical screen coordinates (`screen = origin + image / scale`) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:27-32]().

```mermaid
graph TD
    MainDriver["MainScreenDriver.observe()"] --> CheckAvailability["availability()"]
    CheckAvailability --> CaptureTree["TreeCapture.capture()"]
    CaptureTree --> PublishSnap["publish()"]
    PublishSnap --> MaybeShoot{image requested?}
    MaybeShoot -- Yes --> Shooter["ScreenShooter.shoot()"]
    Shooter --> GeometryMapping["ImageGeometry.toScreen()"]
    MaybeShoot -- No --> ReturnSnapshot["Return ScreenSnapshot"]

    sub7["Sources"]
    sub7 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt:42-139"]
    sub7 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:27-130"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt:42-139](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:27-130]()

---

## 4. Phone Core Tool Schemas and Safety Gates
The phone automation subsystem exposes tool schemas to the engine and enforces safety policies via `SafetyGate`.

### Key Components
* `PhoneCore` / `PhoneToolCatalog`: Defines tool definitions (such as `observe`, `tap`, `input_text`, `scroll`, `collect`) exposed to the execution harness.
* `SafetyGate`: Inspects actions and screen content against safety rules, flagging sensitive fields or triggering confirmation gates when risky keywords or protected package interactions are encountered.

```mermaid
graph TD
    ModelRequest["Model Tool Call"] --> PhoneCore["PhoneCore / PhoneToolCatalog"]
    PhoneCore --> SafetyGate["SafetyGate.validate()"]
    SafetyGate -- Approved --> Actuator["Actuator / MainScreenDriver"]
    SafetyGate -- Restricted --> Blocked["Return Safety Error"]

    sub8["Sources"]
    sub8 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt"]
    sub8 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt"]
    sub8 --- f3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt]()

---

## 5. UI Overlays
Visual feedback and control interfaces are rendered directly over other apps using system overlays.

### Key Components
* `ControlOverlay`: Manages the overall floating overlay hierarchy on the screen.
* `OverlayBall`: Floating pill or ball widget providing quick touch access, agent status indicators, and collapsible menu interactions.

```mermaid
graph TD
    AccessibilityService["PhoneA11yService"] --> ControlOverlay["ControlOverlay"]
    ControlOverlay --> OverlayBall["OverlayBall"]
    ControlOverlay --> ScreenShooterHide["hideForCapture()"]

    sub9["Sources"]
    sub9 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt"]
    sub9 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt]()

---

# Page: Privileged Background Mode (Do Not Disturb)

# Privileged Background Mode (Do Not Disturb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhonePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhonePlugin.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSession.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSession.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbPairingNotification.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbPairingNotification.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundTree.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundTree.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGate.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGate.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedChannel.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedChannel.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedDisplayCore.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedDisplayCore.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicy.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicy.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedProtocol.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedProtocol.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/SecureSettingsGrant.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/SecureSettingsGrant.kt)
- [app/android/app/src/main/res/values-zh/i18n_strings.xml](app/android/app/src/main/res/values-zh/i18n_strings.xml)
- [app/android/app/src/main/res/values/i18n_strings.xml](app/android/app/src/main/res/values/i18n_strings.xml)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplayTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplayTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundWindowSelectionTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundWindowSelectionTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGateTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGateTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedInputReasonTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedInputReasonTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicyTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicyTest.kt)
- [app/lib/l10n/parts/phone_background_en.arb](app/lib/l10n/parts/phone_background_en.arb)
- [app/lib/l10n/parts/phone_background_zh.arb](app/lib/l10n/parts/phone_background_zh.arb)
- [app/lib/phone/phone_channel.dart](app/lib/phone/phone_channel.dart)
- [app/lib/state/phone_state.dart](app/lib/state/phone_state.dart)
- [app/test/phone/dnd_mode_golden_test.dart](app/test/phone/dnd_mode_golden_test.dart)
- [app/test/phone/goldens/dnd_root_lost_320_dark.png](app/test/phone/goldens/dnd_root_lost_320_dark.png)
- [app/test/phone/goldens/dnd_root_lost_320_light.png](app/test/phone/goldens/dnd_root_lost_320_light.png)
- [app/test/phone/goldens/dnd_root_lost_dark.png](app/test/phone/goldens/dnd_root_lost_dark.png)
- [app/test/phone/goldens/dnd_root_lost_light.png](app/test/phone/goldens/dnd_root_lost_light.png)
- [app/test/phone/goldens/dnd_root_waiting_dark.png](app/test/phone/goldens/dnd_root_waiting_dark.png)
- [app/test/phone/goldens/dnd_root_waiting_light.png](app/test/phone/goldens/dnd_root_waiting_light.png)
- [app/test/phone/goldens/dnd_sui_in_use_320_dark.png](app/test/phone/goldens/dnd_sui_in_use_320_dark.png)
- [app/test/phone/goldens/dnd_sui_in_use_320_light.png](app/test/phone/goldens/dnd_sui_in_use_320_light.png)
- [app/test/phone/goldens/dnd_sui_in_use_dark.png](app/test/phone/goldens/dnd_sui_in_use_dark.png)
- [app/test/phone/goldens/dnd_sui_in_use_light.png](app/test/phone/goldens/dnd_sui_in_use_light.png)
- [docs/design/privileged-paths.md](docs/design/privileged-paths.md)

</details>



## Purpose and Scope

Privileged Background Mode (commonly referred to as "不打扰模式" or Do Not Disturb mode) allows DSH Go to execute automated phone control tasks inside a trusted, independent virtual display (`VirtualDisplay`). By running target applications off-screen under privileged UIDs (such as `SHELL_UID` via Shizuku/Sui/ADB or `ROOT_UID` via root services), the agent can observe UI states, tap elements, and input text without stealing user focus or interrupting device usage. 

This section details the architecture of `BackgroundControl`, the execution mechanics of `PrivilegedDisplayCore`, the protocol frame contracts, path policies, safety action gates, and the integration of virtual display drivers within the Android native layer.

---

## 1. Control and Orchestration (`BackgroundControl`)

`BackgroundControl` acts as the central coordinator for all privileged modes (`off`, `shizuku`, `sui`, `root`, and `adb`). It manages persistent preferences (`phone-privileged-keep`), initializes individual channel starters (`ShizukuStarter`, `AdbStarter`, and `RootStarter`), and compiles comprehensive status dictionaries for the Dart layer via `PhonePlugin`.

```mermaid
graph TD
    sub5["PhonePlugin"] -->|"status()"| BC["BackgroundControl"]
    BC --> SS["ShizukuStarter"]
    BC --> AS["AdbStarter"]
    BC --> RS["RootStarter"]
    BC --> BD["BackgroundDisplay"]
    BC --> PDC["PrivilegedDisplayCore"]
    
    style BC fill:#fff,stroke:#333,stroke-width:2px
    style PDC fill:#fff,stroke:#333,stroke-width:2px
    style BD fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Background Control Architecture and Component Relationship*

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt:31-109]()`

The `BackgroundControl.status()` method aggregates readiness flags, error reasons, platform API compatibility (`Build.VERSION.SDK_INT >= 34`), and privilege subsystem states. It evaluates whether a trusted virtual display and input injection are supported on the host device.

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt:74-109]()`

---

## 2. Privileged Execution Core (`PrivilegedDisplayCore`)

`PrivilegedDisplayCore` executes with shell or root privileges inside dedicated worker threads or binder service hooks. It owns at most one active virtual display and dispatches strict action verbs packed inside Android `Bundle` structures.

```mermaid
sequenceDiagram
    participant Flutter as PhonePlugin (Dart)
    participant Core as PrivilegedDisplayCore
    participant Disp as VirtualDisplay

    Flutter->>Core: handle(Bundle request [OP_LAUNCH, PKG])
    Note over Core: Verify Owner, Keyguard, and Package
    Core->>Disp: createVirtualDisplay() & launchPackage()
    Core-->>Flutter: Bundle response [OK=true, DISPLAY_ID]
    
    Flutter->>Core: handle(Bundle request [OP_TAP])
    Core->>Disp: injectInputEvent()
    Core-->>Flutter: Bundle response [OK=true, READBACK]
```
*Diagram 2: Privileged Display Protocol Command Lifecycle*

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedDisplayCore.kt:49-112]()`

The core enforces a strict verb set defined in `Proto`:
- `probe`: Verifies UID and protocol revision (`dsh-vdisplay-1`).
- `create` / `launch`: Allocates virtual display surfaces and brings target packages to the foreground.
- `observe`: Collects accessibility hierarchies and optional JPEGs.
- `tap`, `scroll`, `key`, `text`: Injects validated input events.
- `gate`: Probes underlying injection and display trust.

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedProtocol.kt:15-55]()`

---

## 3. Path Policy, Action Gate, and Safety

`PrivilegedPathPolicy` and `PrivilegedActionGate` govern channel selection, fallback rules, and action authorization. A path recommendation never executes commands or requests permissions proactively; it merely evaluates system health.

- **Canonical Modes**: Maps legacy `shizuku` selections to `sui` if the active provider is Sui.
- **Recommended Mode Calculation**: Computes the optimal path based on active connections, root selection persistence, and wireless debugging status.
- **Secret & Password Protection**: Restricts raw input on password fields unless explicitly unlocked via `PhoneRegistry.unlocks().secretFields`.

```mermaid
graph TD
    REQ["User Request / Recovery"] --> PP["PrivilegedPathPolicy.canonicalMode()"]
    PP --> Check{"Mode Valid?"}
    Check -->|Yes| Eval["recommended() & readiness()"]
    Check -->|No| Fallback["Default to 'off'"]
    Eval --> Gate["PrivilegedActionGate / SafetyRules"]
    Gate --> Exec["Dispatch to PrivilegedChannel"]

    style PP fill:#fff,stroke:#333,stroke-width:2px
    style Gate fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 3: Policy Evaluation and Action Gate Pipeline*

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicy.kt:4-59]()`, `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt:111-151]()`

---

## 4. Virtual Display Driver (`BackgroundDisplay`)

`BackgroundDisplay` implements the `PhoneDriver` interface for background screens (`b<n>`). All driver operations are serialized through the underlying privileged channel (`PrivilegedChannel`).

- **Screen ID**: Assigned under `PhoneScreen.BACKGROUND`.
- **Key Restrictions**: Restricts system keys to `PhoneAction.GlobalKey.BACK`. Other global keys return execution errors to prevent window manager pollution.
- **Text Injection**: Verifies container states and handles secret field masking (`BackgroundTree.redact`).

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt:21-61]()`, `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundTree.kt:42-158]()`

---

## 5. UI, Pairing, and Localization

Background mode includes dedicated pairing notifications and localization string resources supporting both English and Chinese environments.

- `AdbPairingNotification`: Implements a heads-up notification with a `RemoteInput` box enabling users to enter 6-digit wireless debugging pairing codes directly from the notification shade.
- **Localization**: Native string definitions reside in `app/android/app/src/main/res/values/i18n_strings.xml` and `values-zh/i18n_strings.xml`, synchronized with Flutter ARB parts (`phone_background_en.arb`, `phone_background_zh.arb`).
- **Golden Tests**: Validates UI states across different resolutions and themes using `dnd_mode_golden_test.dart`.

Sources: `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbPairingNotification.kt:23-49]()`, `[app/android/app/src/main/res/values/i18n_strings.xml:5-23]()`

---

# Page: Privileged Transports: Shizuku, Sui, Root, ADB

# Privileged Transports: Shizuku, Sui, Root, ADB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSession.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSession.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedChannel.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedChannel.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootStarter.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootStarter.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStatus.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStatus.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplayTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplayTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootBackendTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootBackendTest.kt)
- [app/lib/l10n/parts/phone_en.arb](app/lib/l10n/parts/phone_en.arb)
- [app/lib/l10n/parts/phone_zh.arb](app/lib/l10n/parts/phone_zh.arb)
- [app/lib/ui/phone/dnd_mode_page.dart](app/lib/ui/phone/dnd_mode_page.dart)
- [app/test/phone/dnd_channels_test.dart](app/test/phone/dnd_channels_test.dart)
- [app/test/phone/phone_pages_test.dart](app/test/phone/phone_pages_test.dart)
- [app/test/phone/support.dart](app/test/phone/support.dart)

</details>



## Purpose and Scope
This page details the privileged transport subsystems in DSH Go that back "Do Not Disturb" (不打扰模式) background execution [app/lib/ui/phone/dnd_mode_page.dart:54-57](). The application agent operates on a trusted virtual display through one of four privileged channels: **Shizuku**, **Sui**, **Root**, or self-managed **ADB Wireless Debugging**. This documentation covers the initialization managers (`ShizukuStarter`, `RootStarter`, `AdbStarter`), status resolution (`ShizukuStatus`, `AdbStatus`), process lifecycles (`RootProcess`), and framed session communication (`AdbFramedSession`).

---

## 1. Shizuku and Sui Integration
Shizuku and Sui provide unprivileged applications access to system APIs via binder user services. DSH Go manages this lifecycle using `ShizukuStarter` and evaluates environment status through `ShizukuStatus`.

### ShizukuStatus and State Detection
`ShizukuStatus` encapsulates whether the Shizuku manager app is installed, whether the binder is running, whether permissions are granted, and the underlying provider implementation (`shizuku` or `sui`) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStatus.kt:4-37](). 
- `ShizukuStarter.status()` checks package visibility via `PackageManager`, binder liveness via `Shizuku.pingBinder()`, and privilege via `Shizuku.checkSelfPermission()` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:48-59]().
- `Sui.isSui()` indicates if the system service is pre-initialized by Sui without needing the standalone Shizuku manager app [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:57]().

### UserService Binding Pipeline
When connecting via Shizuku, `ShizukuStarter.connect()` requests a binder user service using `Shizuku.bindUserService()` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:44-46,143]().
1. Checks that permissions are granted via `granted()` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:114]().
2. Posts a bind request for `PrivilegedDisplayService` tagged with `dsh.vdisplay` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:44-46,139-146]().
3. Awaits the `ServiceConnection` latch for up to 15 seconds [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:126-138,148]().
4. Wraps the resulting `IBinder` into an `IPrivilegedDisplay` stub and executes a probe command (`Proto.OP_PROBE`) to verify operational readiness [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:153-154]().

```mermaid
title "ShizukuStarter Code Entity Connection Flow"
graph TD
    A["ShizukuStarter.connect"] --> B["ShizukuStarter.granted"]
    B -->|Granted| C["Shizuku.bindUserService"]
    C --> D["ServiceConnection.onServiceConnected"]
    D --> E["IPrivilegedDisplay.Stub.asInterface"]
    E --> F["IPrivilegedDisplay.execute(Proto.OP_PROBE)"]
    F -->|Success| G["ShizukuChannel"]
    B -->|Not Granted| H[ReturnNull]
    C -->|Timeout| H
```
*Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:113-154](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStatus.kt:4-37]()*

---

## 2. Root Process and Privileged Commands
Root execution is driven by `RootStarter` and managed through `RootProcess`, invoking shell commands generated by `RootCommands` and `PrivilegedCommands`.

### Command Construction and app_process Execution
`RootCommands.appProcess()` formats a single `su -c` execution command pointing to `PrivilegedDisplayMain` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt:14-18]().
- `PrivilegedCommands.appProcess()` builds a safe `CLASSPATH` string using APK source directories obtained from `ApplicationInfo`, properly quoting arguments to prevent shell injection [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt:4-12]().
- It executes `/system/bin/app_process` under the root UID [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt:8]().

### RootProcess Pipe Management
`RootProcess` maintains private I/O pipes with the spawned root process [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt:12-24]().
- **Stderr Drainer**: A dedicated daemon thread continuously reads `process.errorStream` to prevent pipe buffer saturation during authorization prompts or runtime logs [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt:18-24]().
- **Framed Exchange**: `RootProcess.exchange()` synchronizes binary framing via `Frames.syncToMagic()`, writes length-prefixed request payloads, and blocks for responses within a specified timeout [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt:28-35]().

```mermaid
title "Root Execution Code Entity Space"
graph TD
    A["RootStarter.start"] --> B["RootState.beginIfAllowed"]
    B --> C["RootCommands.appProcess"]
    C --> D["RootProcess.launch"]
    D --> E["ProcessBuilder(su -c app_process)"]
    E --> F["RootProcess.exchange(Proto.OP_PROBE)"]
    F --> G["RootProbe.accepted"]
    G -->|Valid UID & Revision| H["RootChannel"]
    G -->|Mismatch| I["Close Process"]
```
*Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootStarter.kt:36-83](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt:12-69](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt:4-18]()*

---

## 3. Self-ADB Wireless Debugging and Pairing
When Shizuku and Root are unavailable, `AdbStarter` implements a standalone wireless debugging connection without requiring external binaries [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:1-43]().

### AbsAdbConnectionManager Integration
`AdbStarter` extends `AbsAdbConnectionManager` from `libadb-android` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:35-43]().
- **Key Store**: Retrieves private keys and certificates from `AdbKeyStore` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:32,40-41]().
- **mDNS Discovery**: Uses `AdbMdns` to discover TLS pairing (`SERVICE_TYPE_TLS_PAIRING`) and connection (`SERVICE_TYPE_TLS_CONNECT`) endpoints on the local network [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:45-48,80-85]().
- **Pairing Flow**: `AdbStarter.pair()` validates a 6-digit numeric pairing code against regular expressions (`\d{6}`), establishes a secure TLS connection via `manager.pair()`, and writes a local `.paired` flag upon success [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:90-99]().

```mermaid
title "AdbStarter and Connection Lifecycle"
graph TD
    A["AdbStarter.startPairing"] --> B["AdbMdns (TLS Pairing)"]
    B --> C["AdbEndpoint Discovered"]
    C --> D["AdbStarter.pair(code, port)"]
    D --> E["AbsAdbConnectionManager.pair"]
    E -->|Success| F["Write pairedFlag File"]
    F --> G["AdbStarter.connect"]
    G --> H["AbsAdbConnectionManager.connect"]
    H -->|Connected| I["AdbChannel"]
```
*Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:30-106,109-142]()*

---

## 4. Framed Sessions and IPC Protocol
Communication across ADB sockets and root pipes relies on length-prefixed binary framing managed by `AdbFramedSession` and helper utilities [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt:19-24]().

### Protocol Mechanics
- **Magic Bytes**: Streams are synchronized by searching for a fixed magic byte sequence (`Frames.MAGIC`) [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt:60]().
- **Data Exchange**: `AdbFramedSession.exchange()` serializes requests, writes them to the underlying output stream under a synchronization monitor, and blocks reading the corresponding length-prefixed response [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt:61-63,71-105]().
- **Thread Safety**: Concurrent requests are queued sequentially using synchronized monitors, ensuring that half-written frames or interleaved responses never corrupt the channel [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt:71-105]().

```mermaid
title "AdbFramedSession IPC Data Flow"
graph TD
    A["Flutter UI / BackgroundDisplay"] -->|Bundle Payload| B["AdbFramedSession.exchange"]
    B --> C["Synchronized Monitor"]
    C --> D["Frames.write(OutputStream)"]
    D --> E["Target Process / ADB Socket"]
    E --> F["Frames.read(InputStream)"]
    F -->|Unmarshaled Response| G["Return Bundle to Caller"]
```
*Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt:58,72](), [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt:58-69,71-105]()*

---

## 5. UI Configuration and State Management
The Flutter client manages privileged transport selection through `PhoneDndPage` and `PhoneController` [app/lib/ui/phone/dnd_mode_page.dart:62-77]().

### User Interaction and Safety Confirmation
- **Channel Selection**: The user selects between Shizuku, Sui, Root, and self-ADB via `PhoneDndPage._use()` [app/lib/ui/phone/dnd_mode_page.dart:114-121]().
- **Root Risk Warning**: Selecting `PhonePrivilegedMode.root` triggers an explicit risk confirmation dialog (`RiskNotices.rootChannel`) before attempting connection [app/lib/ui/phone/dnd_mode_page.dart:115]().
- **Status Synchronization**: App lifecycle events (`AppLifecycleListener`) trigger automatic background status refreshes via `phoneProvider` to reflect external daemon terminations or permission revocations [app/lib/ui/phone/dnd_mode_page.dart:75,82]().

```mermaid
title "Flutter UI to Privileged State Architecture"
graph TD
    A["PhoneDndPage (UI)"] -->|User Selects Mode| B["PhoneController.setPrivilegedMode"]
    B --> C["Platform MethodChannel"]
    C --> D["BackgroundDisplay / Starters"]
    D -->|Shizuku| E["ShizukuStarter"]
    D -->|Root| F["RootStarter"]
    D -->|ADB| G["AdbStarter"]
    E & F & G --> H["PrivilegedChannel"]
```
*Sources: [app/lib/ui/phone/dnd_mode_page.dart:62-121](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt:21-24]()*

---
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundDisplay.kt:21-73](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStarter.kt:19-154](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootStarter.kt:14-83](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/RootProcess.kt:12-69](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedCommands.kt:4-18](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbStarter.kt:30-106](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/ShizukuStatus.kt:4-37](), [app/lib/ui/phone/dnd_mode_page.dart:62-121](), [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/AdbFramedSessionTest.kt:58-105]()

---

# Page: Other Native Plugins

# Other Native Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/diagnostics/DiagnosticsPlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/diagnostics/DiagnosticsPlugin.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFrames.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFrames.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPack.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPack.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetSprites.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetSprites.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetView.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetView.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetBubbleTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetBubbleTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFramesTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetFramesTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPackTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetPackTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicyTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicyTest.kt)
- [app/assets/web/dsh_web_open.js](app/assets/web/dsh_web_open.js)
- [app/lib/diagnostics/diagnostics_channel.dart](app/lib/diagnostics/diagnostics_channel.dart)
- [app/lib/diagnostics/diagnostics_markdown.dart](app/lib/diagnostics/diagnostics_markdown.dart)
- [app/lib/state/chat_state.dart](app/lib/state/chat_state.dart)
- [app/lib/ui/pets/pet_stage.dart](app/lib/ui/pets/pet_stage.dart)
- [app/lib/ui/web/dsh_web_launcher.dart](app/lib/ui/web/dsh_web_launcher.dart)
- [app/lib/ui/web/web_file_chooser.dart](app/lib/ui/web/web_file_chooser.dart)
- [app/lib/ui/web/web_target.dart](app/lib/ui/web/web_target.dart)
- [app/lib/ui/web/web_view_page.dart](app/lib/ui/web/web_view_page.dart)
- [app/pubspec.lock](app/pubspec.lock)
- [app/test/chat/attachments_test.dart](app/test/chat/attachments_test.dart)
- [app/test/chat/chat_host_approval_test.dart](app/test/chat/chat_host_approval_test.dart)
- [app/test/diagnostics/diagnostics_markdown_test.dart](app/test/diagnostics/diagnostics_markdown_test.dart)
- [app/test/pets/pet_focus_background_test.dart](app/test/pets/pet_focus_background_test.dart)
- [app/test/pets/pet_pixel_test.dart](app/test/pets/pet_pixel_test.dart)
- [app/test/plugin_config/plugin_config_web_jump_test.dart](app/test/plugin_config/plugin_config_web_jump_test.dart)
- [app/test/web/support/fake_webview.dart](app/test/web/support/fake_webview.dart)
- [app/test/web/support/open_bridge_harness.mjs](app/test/web/support/open_bridge_harness.mjs)
- [app/test/web/support/plugins_page_harness.mjs](app/test/web/support/plugins_page_harness.mjs)
- [app/test/web/web_file_chooser_page_test.dart](app/test/web/web_file_chooser_page_test.dart)
- [app/test/web/web_file_chooser_test.dart](app/test/web/web_file_chooser_test.dart)
- [app/test/web/web_open_plugins_test.dart](app/test/web/web_open_plugins_test.dart)
- [app/test/web/web_open_target_test.dart](app/test/web/web_open_target_test.dart)
- [docs/design/pets.md](docs/design/pets.md)
- [packages/dsh_client/lib/src/session_api.dart](packages/dsh_client/lib/src/session_api.dart)
- [packages/dsh_client/test/support/fake_dsh.dart](packages/dsh_client/test/support/fake_dsh.dart)

</details>



## Purpose and Scope

This page documents the secondary native Android plugins and their associated Dart layers in `dsh-Go`. These subsystems handle specialized platform interactions outside core runtime execution or direct phone control, including floating desktop pet overlays, secure WebView file policies and choosers, local device diagnostics reporting, incoming share intent ingestion, and background APK installation/updates.

---

## 1. Pet Overlay Sprites and Packs

The desktop pet subsystem brings persistent mascot sprites (such as Deepy the whale or whale-girl frames) into the background or foreground overlay layer. It is implemented as a process-wide Kotlin object `PetOverlay` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt:78-78]() coupled with sprite decoders and asset pack managers.

### Architecture and Data Flow

Sprite assets, frame descriptors, and hit-box layouts are packaged into JSON and raw sprite sheets parsed by `PetSprites` and `PetPack`. The rendering loop uses `Choreographer` ticks inside `PetView` to advance animation frames without pinning CPU cycles.

```mermaid
graph TD
    subgraph "Dart Client Layer"
        A["ChatController / NotifyState"] -->|"push(status)"| B["MethodChannel: dsh-pet"]
    end

    subgraph "Kotlin Native Layer"
        B --> C["PetOverlay"]
        C --> D["PetSprites / PetPack"]
        D --> E["PetFrames"]
        C --> F["PetView (Choreographer)"]
        F --> G["WindowManager (Overlay / A11y Window)"]
    end

    Sources: app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt:63-77, app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetSprites.kt:1-50
```

### Key Components

- **`PetOverlay`**: Manages floating window creation, window types (`TYPE_ACCESSIBILITY_OVERLAY` via accessibility services or fallback `TYPE_APPLICATION_OVERLAY`), touch redirection, snooze logic, and edge snapping (`EdgeSnap`). [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt:63-160]()
- **`PetSprites` & `PetPack`**: Locates and decodes pack assets, mapping states (such as working, sleeping, or alerting) to frame sequences and hit-box bounding polygons.
- **`PetFrames`**: Validates animation frame durations, grid dimensions, and scaling parameters.

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/pet/PetOverlay.kt:63-160`
- `docs/design/pets.md:1-44`

---

## 2. WebView File Policy and Chooser

The WebView integration allows hosted DSH web interfaces or extension panels to run securely inside the app container while enforcing strict file access boundaries.

### Implementation Details

- **`WebFilesPlugin`**: Bridges WebView file system interactions with native storage APIs. [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt:1-65]()
- **`WebFilePolicy`**: Intercepts URL loading and file requests, ensuring external URIs do not expose private app data or unauthorized content providers. [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt:1-24]()
- **`WebFileChooser`**: Manages file picking dialogs and MIME-type matching when web content requests file uploads. [app/lib/ui/web/web_file_chooser.dart:1-60]()

```mermaid
graph TD
    subgraph "Dart UI Layer"
        A["WebViewPage"] --> B["WebFileChooser"]
    end

    subgraph "Native Android Bridge"
        B --> C["WebFilesPlugin"]
        C --> D["WebFilePolicy"]
        D -->|"Sanitize URI & Mime"| E["ContentResolver / Storage"]
    end

    Sources: app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt:1-40, app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt:1-30
```

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilesPlugin.kt:1-65`
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/web/WebFilePolicy.kt:1-50`
- `app/lib/ui/web/web_file_chooser.dart:1-60`

---

## 3. Diagnostics Plugin and Markdown Support

The diagnostics subsystem captures native runtime conditions, device metadata, performance metrics, and application error logs, formatting them into a concise Markdown report for user support or agent inspection.

### Data Flow and Formatting

`DiagnosticsPlugin` gathers hardware stats (memory, storage, display density, SDK version) and runtime states [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/diagnostics/DiagnosticsPlugin.kt:1-60](). `diagnosticsMarkdown` serializes this snapshot into `$DSH_HOME/dsh-app/diagnostics.md` while stripping secrets (such as API keys and tokens via `redactDiagnostics`). [app/lib/diagnostics/diagnostics_markdown.dart:1-35]()

```mermaid
graph TD
    subgraph "Native Diagnostics Collection"
        A["DiagnosticsPlugin"] -->|"Gather System/Device Info"| B["DiagnosticsSnapshot"]
    end

    subgraph "Dart Formatting & Sanitization"
        B --> C["diagnosticsMarkdown"]
        C -->|"redactDiagnostics"| D["diagnostics.md (RootFS)"]
    end

    Sources: app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/diagnostics/DiagnosticsPlugin.kt:1-50, app/lib/diagnostics/diagnostics_markdown.dart:1-35
```

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/diagnostics/DiagnosticsPlugin.kt:1-60`
- `app/lib/diagnostics/diagnostics_markdown.dart:1-35`
- `app/test/diagnostics/diagnostics_markdown.dart:1-50`

---

## 4. Share Plugin and Intent Intake

The share plugin processes incoming `ACTION_SEND` and `ACTION_SEND_MULTIPLE` intents from other Android applications, enabling direct file and text attachments into chat conversations.

### Processing Pipeline

1. **Intent Interception**: `SharePlugin` receives shares via cold-start launch intents or `onNewIntent` callbacks [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:77-120]().
2. **Background Staging**: A single-threaded worker copies valid `content:` URIs into `cache/share/<slot>/`, scaling images and enforcing total byte budgets (`MAX_TOTAL_BYTES`) and item counts (`MAX_ITEMS`). [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:125-160]()
3. **Channel Delivery**: Once Dart invokes the `ready` method channel hook, queued payloads are dispatched as structured maps containing text, subjects, readable file paths, MIME types, and rejection reasons for skipped items. [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:64-75]()

```mermaid
graph TD
    A["External App (ACTION_SEND)"] --> B["ShareActivity / MainActivity"]
    B --> C["SharePlugin.take()"]
    C -->|"Background Worker"| D["Read & Staging (cache/share/)"]
    D --> E{ {"Valid & Within Budget?"} }
    E -->|Yes| F["Build File Payload (Path, Mime, Size)"]
    E -->|No| G["Record Skipped Item Reason"]
    F --> H["MethodChannel: dsh/share"]
    G --> H
    H --> I["Dart Share Handler"]

    Sources: app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:97-158
```

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt:41-158`

---

## 5. APK Installer & Update Integration

Managed by `UpdatePlugin` (registered alongside other platform plugins in `MainActivity`) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:48-48](), the update subsystem handles downloading delta or full APK update packages and triggering native package installation.

### Key Mechanisms

- **File Provider Security**: Generated APK files are exposed to the system package installer via `FileProvider` URIs with `FLAG_GRANT_READ_URI_PERMISSION`.
- **Installation Intent**: Fires `Intent.ACTION_VIEW` with MIME type `application/vnd.android.package-archive` to prompt the user through the system installation flow.

Sources:
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/MainActivity.kt:39-69`

---

# Page: Dart Packages: Client and Remote

# Dart Packages: Client and Remote

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/state/connection_state.dart](app/lib/state/connection_state.dart)
- [app/test/chat/stop_reconnect_test.dart](app/test/chat/stop_reconnect_test.dart)
- [app/test/remote/local_connection_test.dart](app/test/remote/local_connection_test.dart)
- [app/test/remote/local_http_startup_test.dart](app/test/remote/local_http_startup_test.dart)
- [app/test/remote/support/ready_mux.dart](app/test/remote/support/ready_mux.dart)
- [app/test/state/host_label_l10n_test.dart](app/test/state/host_label_l10n_test.dart)
- [packages/dsh_client/lib/src/providers_api.dart](packages/dsh_client/lib/src/providers_api.dart)
- [packages/dsh_client/test/providers_api_test.dart](packages/dsh_client/test/providers_api_test.dart)

</details>



## Purpose and Scope

The `packages/dsh_client` and `packages/dsh_remote` packages form the core communication layer connecting the DSH Go Flutter application to local or remote DeepSeek Harness (DSH) engine instances. This page provides a high-level architectural overview of how the client application interacts with engines over RPC, multiplexed WebSocket streams, and secure transport layers. 

For granular technical specifications, see the child pages:
- [dsh_client API Surface](#4.1)
- [dsh_remote Transport](#4.2)

---

## Client Architecture and Engine Bridge

The DSH client architecture abstracts whether an engine runs locally inside the Android application sandbox (via a managed proot runtime) or remotely over SSH or relay links. The UI layer communicates exclusively through `HostConnection` and `DshClient` wrappers [app/lib/state/connection_state.dart:21-50]().

```mermaid
graph TD
  subgraph "UI Layer"
    UI["Flutter Riverpod UI"]
  end
  subgraph "Connection State"
    HC["HostConnection\napp/lib/state/connection_state.dart"]
  end
  subgraph "Client Package"
    DC["DshClient\npackages/dsh_client"]
    MUX["DshMux\npackages/dsh_client"]
  end
  subgraph "Transport Layer"
    CAR["DshCarrier / DshHttpCarrier\npackages/dsh_remote"]
  end
  
  UI --> HC
  HC --> DC
  DC --> MUX
  MUX --> CAR
```
*Diagram 1: Natural Language to Code Entity Space mapping the connection stack.*

Sources: [app/lib/state/connection_state.dart:21-50](), [app/test/chat/stop_reconnect_test.dart:38-79]()

---

## Local and Remote Engine Lifecycles

The application manages connections differently depending on the host kind. Local connections initialize once the native local runtime reports a running phase and provides a base URI and auth token [app/lib/state/connection_state.dart:62-83](). Remote connections establish links over SSH transports or relays.

```mermaid
graph TD
  subgraph "Initialization"
    LR["LocalRuntimeController\napp/lib/runtime/runtime_bridge.dart"]
    LCC["LocalConnectionController\napp/lib/state/connection_state.dart"]
  end
  subgraph "Client Connection"
    CON["LocalClientConnector\napp/lib/state/connection_state.dart"]
    CLI["DshClient.connect\npackages/dsh_client"]
  end
  subgraph "Mux Verification"
    MX["DshMux.ready\npackages/dsh_client"]
  end
  
  LR -->|BaseUri & Token| LCC
  LCC --> CON
  CON --> CLI
  CLI --> MX
```
*Diagram 2: Local engine connection lifecycle mapping natural events to controllers.*

Sources: [app/lib/state/connection_state.dart:62-123](), [app/test/remote/local_http_startup_test.dart:141-173]()

---

## Child Pages Overview

For complete technical documentation on each subsystem, refer to the dedicated child pages:

- **[dsh_client API Surface](#4.1)**: Covers the RPC/mux/connection layer, session APIs, files, workspace, plugins, model provider configurations (such as `llm-pi-ai` custom gateways), scheduled tasks, and incremental transcript streaming.
- **[dsh_remote Transport](#4.2)**: Covers remote host connectivity, carriers, channels, transport crypto, account and server protocols, local HTTP startup sequences, and application reconnection behavior.

---

# Page: dsh_client API Surface

# dsh_client API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/SharePlugin.kt)
- [app/lib/state/chat_state.dart](app/lib/state/chat_state.dart)
- [app/test/chat/attachments_test.dart](app/test/chat/attachments_test.dart)
- [app/test/chat/chat_host_approval_test.dart](app/test/chat/chat_host_approval_test.dart)
- [packages/dsh_client/benchmark/transcript_5000.dart](packages/dsh_client/benchmark/transcript_5000.dart)
- [packages/dsh_client/lib/src/connection.dart](packages/dsh_client/lib/src/connection.dart)
- [packages/dsh_client/lib/src/providers_api.dart](packages/dsh_client/lib/src/providers_api.dart)
- [packages/dsh_client/lib/src/session_api.dart](packages/dsh_client/lib/src/session_api.dart)
- [packages/dsh_client/lib/src/transcript.dart](packages/dsh_client/lib/src/transcript.dart)
- [packages/dsh_client/test/providers_api_test.dart](packages/dsh_client/test/providers_api_test.dart)
- [packages/dsh_client/test/support/fake_dsh.dart](packages/dsh_client/test/support/fake_dsh.dart)
- [packages/dsh_client/test/support/transcript_full_build_oracle.dart](packages/dsh_client/test/support/transcript_full_build_oracle.dart)
- [packages/dsh_client/test/transcript_incremental_test.dart](packages/dsh_client/test/transcript_incremental_test.dart)
- [packages/dsh_client/test/websocket_ownership_test.dart](packages/dsh_client/test/websocket_ownership_test.dart)

</details>



The `packages/dsh_client` library acts as the core Dart client interface for interacting with `dsh web` (the DeepSeek Harness engine host). It handles low-level physical connection mechanics, JSON-RPC protocol framing, stream multiplexing (`mux`), high-level session management, file operations, model provider configurations, and transcript event folding.

---

## 1. RPC, Mux, and Connection Layer

The connection layer establishes physical transport to the DeepSeek Harness backend, handling authentication via signed browser cookies and managing multiplexed WebSocket communication.

### Physical Carrier and Authentication (`connection.dart`)
*   `DshConnection`: Manages the base URI, request/connect timeouts, and HTTP/WebSocket client lifecycle [packages/dsh_client/lib/src/connection.dart:150-170()].
*   `DshCookie`: Handles the browser-session cookie minted by `GET /?token=...`, bound to an authority (`host:port`) and persisting across process restarts [packages/dsh_client/lib/src/connection.dart:23-56()].
*   `DshLaunchUrl`: Parses launch URLs printed on stdout by the engine host (`dsh web: http://...?token=...`) [packages/dsh_client/lib/src/connection.dart:60-80()].

### Multiplexing and RPC Framing
*   `DshClient`: Serves as the primary entry point, orchestrating underlying `DshRpc` and `DshMux` instances [packages/dsh_client/lib/src/session_api.dart:169-190()].
*   The multiplexer (`DshMux`) multiplexes logical streams over a single WebSocket connection (`/api/remote.mux`), routing waterfall events, approval requests, and assistant streams.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DshConnection"] -->|manages| B["DshCookie"]
        A -->|carries| C["DshHttpCarrier"]
        C -->|routes via| D["DshRpc"]
        C -->|muxes via| E["DshMux"]
        E -->|exposes| F["DshClient"]
    end
```
*Sources: packages/dsh_client/lib/src/connection.dart:150-170(), packages/dsh_client/lib/src/session_api.dart:169-190()*

---

## 2. High-Level Session API (`session_api.dart`)

The session API provides high-level abstractions for managing conversation sessions, sending prompts, uploading attachments, and observing real-time updates.

### Core Session Operations
*   `DshClient.connect()`: Initializes a connection, executes token or cookie-based login, and waits for the initial ready mux generation [packages/dsh_client/lib/src/session_api.dart:156-190()].
*   `PromptMode`: Defines interaction styles for prompts (`PromptMode.queue` waits for the next turn, `PromptMode.steer` injects into the running turn's next step) [packages/dsh_client/lib/src/session_api.dart:23-29()].
*   `PromptImage`: Encodes inline images (PNG, JPEG, WEBP, GIF) with media type and Base64 payloads for `session/prompt` [packages/dsh_client/lib/src/session_api.dart:34-50()].

### Watch Options and State Observation
The `WatchOptions` class configures the behavior of `DshClient.watch(sessionId)` streams:
*   `assistantStream`: Enables live token delta streams (`AssistantStreamEvent`) [packages/dsh_client/lib/src/session_api.dart:61-63()].
*   `turnWindow`: Configures history window minima (`minMessages`, `minTurns`) [packages/dsh_client/lib/src/session_api.dart:53-59(), 67].
*   `maxMessages`: Sets hard caps on initial history windows (default `500`) [packages/dsh_client/lib/src/session_api.dart:68, 95-99()].
*   `includeHostEvents`: Forwards session approvals, questions, status, and errors [packages/dsh_client/lib/src/session_api.dart:102-104()].

| RPC Method / Primitive | Description |
| :--- | :--- |
| `session/create` | Instantiates a new workspace conversation session (`cwd`). |
| `session/prompt` | Submits user text, images, and file references to the agent. |
| `session/follow` | Subscribes to session logs, historical events, and control projections. |
| `session/control` | Transmits per-session projection updates (titles, models, permissions). |

*Sources: packages/dsh_client/lib/src/session_api.dart:23-113(), packages/dsh_client/lib/src/session_api.dart:156-190()*

---

## 3. Files, Workspace, Plugins, Providers, and Schedule APIs

Beyond chat sessions, `dsh_client` manages external integrations, workspace utilities, and dynamic plugin settings.

### Custom Model Providers (`llm-pi-ai`)
The built-in `llm-pi-ai` adapter mounts a runtime-editable settings section supporting custom OpenAI- and Anthropic-compatible endpoints:
*   `ProviderApi`: Enumerates supported wire protocols (`openai-completions`, `openai-responses`, `anthropic-messages`) [packages/dsh_client/lib/src/providers_api.dart:31-46()].
*   `ProviderModelSpec`: Decodes model specifications, context windows, max tokens, and reasoning efforts (`piAiThinkingLevels`) [packages/dsh_client/lib/src/providers_api.dart:76-135()].
*   `deriveProviderKeyRef`: Maps route names to environment key references (e.g., `custom-my-gw` $\rightarrow$ `CUSTOM_MY_GW_API_KEY`) [packages/dsh_client/lib/src/providers_api.dart:48-55()].

### File Receipts and Directory Listings
*   `FileReceipt`: Links server-side receipt identifiers with uploaded file attachments [packages/dsh_client/lib/src/session_api.dart:115-119()].
*   `DirectoryListing`: Represents remote workspace paths, home directories, and truncated entry collections [packages/dsh_client/lib/src/session_api.dart:121-127()].

*Sources: packages/dsh_client/lib/src/providers_api.dart:31-135(), packages/dsh_client/lib/src/session_api.dart:115-127()*

---

## 4. Transcript Building and Incremental Updates

The transcript engine folds raw event streams from `DshClient.watch` into structured, renderable chat elements.

### The `ChatTranscript` Fold Engine
`ChatTranscript` manages state synchronization, incoming log events (`SplayTreeMap<int, SessionLogEvent>`), approvals, questions, and inbox queues [packages/dsh_client/lib/src/transcript.dart:155-180()]. Durable log events are merged by sequence number (`seq`), ensuring resync snapshots and historical page loads remain idempotent.

### Chat Item Hierarchies
Renderable elements inherit from the sealed `ChatItem` class:
*   `UserChatItem`: Represents human input messages containing text, image attachments, and file descriptors [packages/dsh_client/lib/src/transcript.dart:24-47()].
*   `AssistantChatItem`: Represents assistant text output and reasoning steps, supporting live streaming drafts and committed messages (`rowKey`) [packages/dsh_client/lib/src/transcript.dart:50-84()].
*   `ToolChatItem`: Tracks tool dispatch states (`ToolStatus`), raw arguments, execution results, and pending approval prompts [packages/dsh_client/lib/src/transcript.dart:105-138()].
*   `NoticeChatItem`: Encapsulates turn-level notices such as errors, interruptions, retries, and token limits [packages/dsh_client/lib/src/transcript.dart:141-153()].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DshClient.watch"] -->|streams events| B["ChatTranscript.apply"]
        B -->|folds log seq| C["SessionLogEvent"]
        C -->|transforms to| D["ChatItem"]
        D --> E["UserChatItem"]
        D --> F["AssistantChatItem"]
        D --> G["ToolChatItem"]
        D --> H["NoticeChatItem"]
    end
```
*Sources: packages/dsh_client/lib/src/transcript.dart:1-153(), packages/dsh_client/lib/src/transcript.dart:155-217()*

---

# Page: dsh_remote Transport

# dsh_remote Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [app/android/app/build.gradle.kts](app/android/app/build.gradle.kts)
- [app/lib/state/connection_state.dart](app/lib/state/connection_state.dart)
- [app/test/chat/stop_reconnect_test.dart](app/test/chat/stop_reconnect_test.dart)
- [app/test/remote/local_connection_test.dart](app/test/remote/local_connection_test.dart)
- [app/test/remote/local_http_startup_test.dart](app/test/remote/local_http_startup_test.dart)
- [app/test/remote/support/ready_mux.dart](app/test/remote/support/ready_mux.dart)
- [app/test/remote/traffic/fake_host.dart](app/test/remote/traffic/fake_host.dart)
- [app/test/remote/traffic/remote_traffic_test.dart](app/test/remote/traffic/remote_traffic_test.dart)
- [app/test/remote/traffic/traffic_meter.dart](app/test/remote/traffic/traffic_meter.dart)
- [app/test/state/host_label_l10n_test.dart](app/test/state/host_label_l10n_test.dart)

</details>



## Purpose and Scope
This page documents the remote host connectivity layer and local runtime integration in DSH Go. It covers how the application manages connections to either the on-device local engine (via local HTTP and token authentication) or remote hosts (via the `dsh_remote` transport stack, including carriers, encrypted channels, Noise IK crypto, account management, and server protocols). It details the implementation of `LocalConnectionController`, local HTTP startup sequencing, and network reconnection behavior.

---

## 1. Host Connection State and Local Startup Architecture

The application abstracts connections through the `HostConnection` class, which wraps a `DshClient` and maintains metadata regarding whether the host is local (`isLocal`) or remote (`kind`, `hostId`, `name`) [app/lib/state/connection_state.dart:21-50](). 

The `LocalConnectionController` manages the lifecycle of connecting to the local `dsh web` runtime instance once the native process signals it is running [app/lib/state/connection_state.dart:62-146]().

### Connection Initialization Flow

```mermaid
graph TD
    subgraph "Runtime Bridge"
      A["LocalRuntimeController"] -->|Phase running / baseUrl / token| B["LocalConnectionController"]
    end
    subgraph "Connection State Space"
      B -->|localClientConnectorProvider| C["DshClient.connect"]
      C -->|Push API Key| D["setProviderKey"]
      C -->|Wait for Mux Ready| E["mux.ready"]
      E -->|Success| F["AsyncData HostConnection"]
      E -->|Failure| G["AsyncData null / Retry"]
    end

    style B fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Local HTTP startup sequence bridging `LocalConnectionController` and `DshClient` initialization.*

Sources: `app/lib/state/connection_state.dart`

---

## 2. Remote Transport Stack (`dsh_remote`)

Remote host communication relies on the `packages/dsh_remote` package (derived from `ds-harness-remote`) [THIRD_PARTY_NOTICES.md:120-128](). It provides secure multiplexed framing over relays, direct connections (WebRTC), and SSH transports.

### Transport Layers and Protocol Components

The remote architecture comprises several distinct modules responsible for transport abstraction, framing, and cryptographic verification:
- **Tunnel Carrier (`TunnelCarrier`)**: Manages remote gateway connections, enforcing terminal policies and allowlists [THIRD_PARTY_NOTICES.md:136]().
- **Account & Session Management (`RemoteAccount`)**: Handles server session managers, device directories, and failover mechanics from direct connections to pure Relay connections [THIRD_PARTY_NOTICES.md:135]().
- **Server API (`RemoteServerApi`)**: Interfacing with remote endpoints, including TURN credentials handling and protocol handshakes [THIRD_PARTY_NOTICES.md:134]().

### Remote Tunnel and Framing Architecture

```mermaid
graph TD
    subgraph "Dart Client Layer"
      A["HostConnection"] -->|DshClient| B["DshCarrier / MeteredCarrier"]
      B -->|TunnelCarrier| C["Noise IK Crypto Channel"]
    end
    subgraph "Transport & Protocol"
      C -->|RemoteServerApi| D["Relay / Direct Connection"]
      D -->|Remote Host Protocol| E["Remote DSH Host Daemon"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Component architecture of the `dsh_remote` transport stack and carrier encapsulation.*

Sources: `THIRD_PARTY_NOTICES.md`, `app/test/remote/traffic/traffic_meter.dart`

---

## 3. Local HTTP Startup & Reconnection Behavior

When running locally, `LocalConnectionController` listens to network state changes (`networkKicksProvider`) and runtime status updates to handle connection drops or app resumes [app/lib/state/connection_state.dart:70-73]().

### Reconnection and Network Watch Mechanics

1. **Network Kicks**: When network connectivity changes or the application resumes, `networkKicksProvider` emits an event that invalidates or re-triggers failed connection states [app/lib/state/connection_state.dart:70-73]().
2. **Mux Readiness**: After establishing an HTTP connection with the local base URI and token, the client awaits `client.mux.ready()` with a timeout [app/lib/state/connection_state.dart:90-104]().
3. **Credential Sync**: Provider API keys configured in app settings are automatically synchronized via `_pushKey()` when the client connects or settings change [app/lib/state/connection_state.dart:106-116]().

Sources: `app/lib/state/connection_state.dart`, `app/test/remote/local_connection_test.dart`

---

# Page: Linux Runtime and Engine Bridge

# Linux Runtime and Engine Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)

</details>



The `runtime/` directory houses the rootfs build infrastructure, engine patches, bridge plugins, cold start optimization scripts, and test harnesses [runtime/build-runtime.sh:1-24](). It packages Ubuntu Base, Node.js, CPython, and DeepSeek Harness (DSH) to run inside Termux `proot` on Android, bridging the host Android system with the backend engine.

For details on each sub-topic, refer to the respective child pages:
- [Runtime Build Pipeline](#5.1)
- [Engine Patches and Bridge Plugin](#5.2)
- [Cold Start and Direct Launch](#5.3)

---

## Architecture Overview

The Linux runtime operates as a self-contained containerized environment executed via `proot` binaries (`libproot.so`) packaged within native JNI libraries [runtime/build-runtime.sh:17-21](). The host application interacts with the engine via local HTTP endpoints and IPC bridges handled by `dsh-go-bridge` [runtime/build-runtime.sh:11-16]().

```mermaid
graph TD
    subgraph "Android Native Layer"
      RuntimeInstaller["RuntimeInstaller.kt"]
      DshProcess["DshProcess.kt"]
    end
    subgraph "Runtime RootFS"
      RootfsTar["rootfs-<abi>.tar.xz"]
      BridgePlugin["dsh-go-bridge"]
      DshEngine["DeepSeek Harness (dsh)"]
    end
    RuntimeInstaller -->|Extracts| RootfsTar
    DshProcess -->|Launches proot| RootfsTar
    BridgePlugin -->|Intercepts Routes| DshEngine
```
*Sources: [runtime/build-runtime.sh:1-24]*

---

## 5.1 Runtime Build Pipeline

The runtime build pipeline is orchestrated by `runtime/build-runtime.sh` and python helper scripts located in `runtime/lib/rtbuild.py` [runtime/build-runtime.sh:31-36](). It fetches pinned versions of Ubuntu Base, Node.js, CPython, and Termux `proot` binaries, applies ELF auditing, manages dependency locks, and packages everything into ABI-specific archives (`rootfs-<abi>.tar.xz`) consumed by Gradle during APK compilation [runtime/build-runtime.sh:17-58]().

For details, see [Runtime Build Pipeline](#5.1).

```mermaid
graph TD
    BuildScript["build-runtime.sh"] -->|Invokes| RtBuildPy["rtbuild.py"]
    RtBuildPy -->|Downloads Pinned| CacheDir[".cache/"]
    RtBuildPy -->|Applies Patches| PatchesDir["runtime/patches/"]
    RtBuildPy -->|Generates Manifest| ManifestJson["manifest.json"]
    ManifestJson -->|Consumed By| GradleBuild["app/android/app/build.gradle.kts"]
```
*Sources: [runtime/build-runtime.sh:1-58]*

---

## 5.2 Engine Patches and Bridge Plugin

To integrate DeepSeek Harness smoothly with mobile workflows, `runtime/patches/` applies critical diffs covering schedule authorization, session deletion mechanics, title caching, and file upload resolvers [runtime/build-runtime.sh:11-13](). Simultaneously, the native `dsh-go-bridge` plugin is installed into `/opt/dsh-go/dsh-go-bridge` to handle custom routing, native file pickers, and media processing extensions [runtime/build-runtime.sh:12-16]().

For details, see [Engine Patches and Bridge Plugin](#5.2).

---

## 5.3 Cold Start and Direct Launch

Startup performance is accelerated via boot caching logic implemented in `boot-cache.mjs` and related runtime cold-start routines [docs/changelog.md:30](). The architecture supports both traditional `proot` execution and direct (non-proot) launch configurations paired with dedicated DNS shims to minimize initialization overhead on supported devices.

For details, see [Cold Start and Direct Launch](#5.3).

---

# Page: Runtime Build Pipeline

# Runtime Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/assets/skills/dsh-go-guide/en-01-chat.md](app/assets/skills/dsh-go-guide/en-01-chat.md)
- [app/assets/skills/dsh-go-guide/zh-01-chat.md](app/assets/skills/dsh-go-guide/zh-01-chat.md)
- [app/lib/ui/features/schedule_editor/schedule_authorization.dart](app/lib/ui/features/schedule_editor/schedule_authorization.dart)
- [app/lib/ui/features/schedule_editor/schedule_editor_page.dart](app/lib/ui/features/schedule_editor/schedule_editor_page.dart)
- [app/pubspec.yaml](app/pubspec.yaml)
- [app/test/chat/auto_approve_test.dart](app/test/chat/auto_approve_test.dart)
- [app/test/features/schedule_editor_test.dart](app/test/features/schedule_editor_test.dart)
- [app/test/notify/schedule_authorization_checks.dart](app/test/notify/schedule_authorization_checks.dart)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [docs/guide/en/01-chat.md](docs/guide/en/01-chat.md)
- [docs/guide/zh/01-chat.md](docs/guide/zh/01-chat.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)
- [runtime/patches/pins.json](runtime/patches/pins.json)
- [runtime/patches/zzzzzzzz-schedule-authorization.diff](runtime/patches/zzzzzzzz-schedule-authorization.diff)

</details>



## Overview and Scope

The Runtime Build Pipeline is responsible for assembling, patching, packaging, and verifying the Linux runtime environment (`runtime/`) embedded within the DSH Go Android application. This pipeline operates during development and release compilation (invoked via Gradle tasks) to construct a self-contained Node.js-based execution root (rootfs) capable of running inside an Android `proot` container or via direct execution modes (`zz-direct-runtime.diff`). 

The pipeline ensures deterministic builds through pinned dependency tracking (`runtime/patches/pins.json`), cryptographic hash verification of binary patches, ELF interpreter patching for Android's linker constraints, and ABI manifest generation consumed by the Android Gradle build system.

---

## Pipeline Execution Stages

The build process orchestrated by `runtime/build-runtime.sh` executes in strict sequential stages to transition from upstream dependencies to a validated, packaged asset bundle ready for inclusion in the Android APK.

```mermaid
graph TD
    sub5_1_1[""Runtime Build Pipeline Stages""]
    A[""Start: build-runtime.sh""] --> B[""Stage 1: Pinned Download & Verification""]
    B --> C[""Stage 2: RootFS & Node Modules Extraction""]
    C --> D[""Stage 3: ELF Interpreter Patching""]
    D --> E[""Stage 4: Application of Patches (pins.json)""]
    E --> F[""Stage 5: ABI Manifest & Lock Generation""]
    F --> G[""End: Gradle Asset Integration""]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Sources: [runtime/patches/pins.json:1-132]()*

### Stage Details

1. **Pinned Downloads**: Fetches specific versions of Node.js runtimes, core packages, and toolchain dependencies defined in configuration maps.
2. **Extraction & Staging**: Unpacks archives into the staging directory structure, establishing standard filesystem hierarchies (`/root`, `/usr`, `/lib`).
3. **ELF Patching**: Scans native binaries and shared libraries (`.so`) inside the rootfs, rewriting dynamic linkers (`PT_INTERP`) to match Android's execution constraints under `proot` or direct bindings.
4. **Patch Application**: Applies version-locked unified diffs from `runtime/patches/` based on checksum expectations recorded in `runtime/patches/pins.json`.
5. **Manifest Generation**: Emits ABI compatibility manifests and build locks consumed by the Android Gradle plugin to verify architecture alignment (`arm64-v8a`, `armeabi-v7a`, `x86_64`) prior to packaging.

---

## Pinned Downloads and Integrity Verification

To prevent supply chain drift and ensure cryptographic repeatability, all patches and upstream modules target explicit file hashes before and after application. The mapping configuration in `runtime/patches/pins.json` binds diff files to exact target files and SHA-256 digests [runtime/patches/pins.json:1-132]().

```mermaid
graph TD
    sub5_1_2[""Dependency Verification Flow""]
    P[""pins.json""] -->|Read Hash Before| B[""Before SHA-256 Check""]
    P -->|Read Hash After| A[""After SHA-256 Check""]
    F[""Target File (node_modules/lib/index.js)""] --> B
    F -->|Apply Unified Diff| D[""Patch Execution""]
    D --> A
    B -->|Match?| V[""Verification Success""]
    A -->|Match?| V

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Sources: [runtime/patches/pins.json:1-132]()*

The pinned configuration specifies precise before and after states for critical subsystems, such as file upload resolvers, local filesystem operations, and active run guards [runtime/patches/pins.json:1-32]():

- `file-upload-resolver-dispose.diff`: Manages resource cleanup for multipart uploads [runtime/patches/pins.json:3-10]().
- `fs-create-exclusive.diff`: Enforces atomic exclusive file creation flags (`O_EXCL`) across differing Linux kernel versions [runtime/patches/pins.json:11-24]().
- `plugin-manager-active-run-guard.diff`: Guards plugin execution states during lifecycle transitions [runtime/patches/pins.json:25-32]().
- `route-guard.diff`: Secures internal webserver routing endpoints against unauthorized traversal [runtime/patches/pins.json:33-46]().
- `zz-direct-runtime.diff`: Adjusts working directories, home paths, and app boot sequences for direct non-proot execution modes [runtime/patches/pins.json:47-85]().

---

## ELF Patching and Interpreter Rewriting

Binaries compiled for standard GNU/Linux distributions reference a hardcoded dynamic linker path (interpreter), such as `/lib/ld-linux-x86-64.so.2` or `/lib/ld-linux-aarch64.so.1`. Because Android executes processes within a constrained sandbox namespace and utilizes a specialized linker (`/system/bin/linker64`), raw Linux binaries fail to execute directly without intervention.

The runtime build pipeline performs ELF patching to inspect the `PT_INTERP` program header of every ELF shared library and executable bundled into the rootfs. When discrepancies are detected, the ELF patcher rewrites the interpreter string to point to the designated runtime loader path, ensuring compatibility with the underlying Android hosting environment.

*Sources: [runtime/patches/pins.json:1-132]()*

---

## Locks and ABI Manifests for Gradle

The output of `runtime/build-runtime.sh` includes generated ABI manifests and build lock files. These artifacts serve as the bridge between the Linux runtime build tree and the Android build system (`app/build.gradle`):

1. **ABI Selection**: The manifest details supported CPU architectures (`arm64-v8a` is primary; legacy 32-bit and x86 emulators are restricted where unsupported by native modules or runtime dependencies).
2. **Gradle Integration**: Gradle reads the runtime manifest during the pre-build phase to verify that all required runtime assets, native libraries, and dependency trees are present and unmodified.
3. **Caching & Rebuild Triggers**: Lock files track hash states of patch files and dependency manifests, skipping redundant rootfs rebuilds unless `pins.json` or patch diffs change.

*Sources: [runtime/patches/pins.json:1-132]()*

---

# Page: Engine Patches and Bridge Plugin

# Engine Patches and Bridge Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/bridge/dsh-go-bridge/lib/native/file-picker-runtime.js](runtime/bridge/dsh-go-bridge/lib/native/file-picker-runtime.js)
- [runtime/bridge/dsh-go-bridge/lib/native/routes.js](runtime/bridge/dsh-go-bridge/lib/native/routes.js)
- [runtime/patches/file-upload-resolver-dispose.diff](runtime/patches/file-upload-resolver-dispose.diff)
- [runtime/patches/zzz-title-cache-refresh.diff](runtime/patches/zzz-title-cache-refresh.diff)
- [runtime/patches/zzzzzz-session-deletion.diff](runtime/patches/zzzzzz-session-deletion.diff)
- [runtime/session-deletion/core.mjs](runtime/session-deletion/core.mjs)
- [runtime/session-deletion/generate.py](runtime/session-deletion/generate.py)
- [runtime/tests/file-upload-resolver-observer.mjs](runtime/tests/file-upload-resolver-observer.mjs)
- [runtime/tests/file-upload-resolver.test.mjs](runtime/tests/file-upload-resolver.test.mjs)
- [runtime/tests/fixtures/session-deletion-observer.mjs](runtime/tests/fixtures/session-deletion-observer.mjs)
- [runtime/tests/native-files.test.mjs](runtime/tests/native-files.test.mjs)
- [runtime/tests/native-invoke-generation.test.mjs](runtime/tests/native-invoke-generation.test.mjs)
- [runtime/tests/plugin-config-b1-boundary.test.mjs](runtime/tests/plugin-config-b1-boundary.test.mjs)
- [runtime/tests/run-guard-tests.sh](runtime/tests/run-guard-tests.sh)
- [runtime/tests/session-deletion-core.test.mjs](runtime/tests/session-deletion-core.test.mjs)
- [runtime/tests/session-deletion-live.py](runtime/tests/session-deletion-live.py)
- [runtime/tests/title-cache-regression.mjs](runtime/tests/title-cache-regression.mjs)
- [runtime/tests/title-cache-scale.mjs](runtime/tests/title-cache-scale.mjs)
- [runtime/tests/title-cache-stat-regression.mjs](runtime/tests/title-cache-stat-regression.mjs)

</details>



## Purpose and Scope
This page details the runtime patches applied to DeepSeek Harness (DSH) upstream packages (`runtime/patches/`) and the internal implementation of the native `dsh-go-bridge` plugin (`runtime/bridge/dsh-go-bridge/`). It covers critical lifecycle adjustments including safe session deletion, public file upload resolver disposal guarantees, title cache refresh policies, schedule authorizations, and the native protocol routes used by the client application to interact with the engine.

---

## 1. Engine Runtime Patches (`runtime/patches/`)

The runtime environment applies a set of functional patches to locked upstream Node.js packages before building the final prefix bundle. These patches fix memory leaks, add durable safety controls, and adapt CLI behaviors for mobile runtime embedding.

### 1.1 File Upload Resolver Disposer Fix
Upstream `dsh-client-file-upload` exposed an `registerAgentResolver` mechanism that lacked disposal idempotency. Multiple rapid registrations or out-of-order disposals could cause an older disposer to clear a newly registered replacement resolver. 

The patch modifies `node_modules/@deepseek-ai/dsh-client-file-upload/lib/index.js` to wrap the returned cleanup function with a `disposed` flag, ensuring each registration is torn down precisely once and preventing stale disposers from overwriting active resolvers [runtime/patches/file-upload-resolver-dispose.diff:1-18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentResolverRegistration"]
        B["StaleDisposerCall"]
        C["ActiveReplacementResolver"]
    end
    subgraph "CodeEntitySpace"
        D["registerAgentResolver()"] --> E["let disposed = false"]
        E --> F["if (disposed) return"]
        F --> G["this.agentResolver = void 0"]
    end
    B -.->|GuardedBy| F
    C -.->|PreservedBy| G
```
*Figure 1: File upload resolver disposal safety guard.*

**Sources:** `runtime/patches/file-upload-resolver-dispose.diff:1-18]`, `[runtime/tests/file-upload-resolver.test.mjs:1-65]`, `[runtime/tests/file-upload-resolver-observer.mjs:1-56]()`

### 1.2 Safe Session Deletion and Durable Lifecycle
Standard DSH sessions lack persistent deletion semantics, leaving behind orphaned projection logs, active handles, and subagent tree references. The `zzzzzz-session-deletion.diff` patch introduces a bundled deletion seam [runtime/patches/zzzzzz-session-deletion.diff:1-146]() implemented in `runtime/session-deletion/core.mjs` [runtime/session-deletion/core.mjs:1-196]().

Key mechanisms include:
* **Durable Tombstones**: When a session is deleted, a permanent marker file is written inside `.dsh-go-lifecycle/` using atomic file descriptors, fsync, and hard-links [runtime/session-deletion/core.mjs:65-80]().
* **Cross-Process Mutexes**: Global mutation locks (`_mutations`) coordinate concurrent deletions [runtime/session-deletion/core.mjs:37-60]().
* **Derived State Cleanups**: Purges projection caches, unlinks all generated generation logs (`.jsonl`, `.zstd`), and rejects operations on deleted IDs via `assertAdmit(id)` [runtime/session-deletion/core.mjs:25-27]() and `assertPersist(id, header)` [runtime/session-deletion/core.mjs:29-33]().

**Sources:** `[runtime/patches/zzzzzz-session-deletion.diff:1-146]`, `[runtime/session-deletion/core.mjs:1-197]`, `[runtime/tests/session-deletion-core.test.mjs:1-173]()`

### 1.3 Title Cache Refresh and Scale Patches
Upstream session title generation features can block or stall under large session corpuses. The `zzz-title-cache-refresh.diff` patch ensures that incremental transcript rows update projection caches safely without triggering full tree rescans or race conditions on stat queries.

**Sources:** `[runtime/patches/zzz-title-cache-refresh.diff]`, `[runtime/tests/title-cache-regression.mjs]`, `[runtime/tests/title-cache-scale.mjs]()`

---

## 2. Native Engine Bridge Plugin (`dsh-go-bridge`)

The `dsh-go-bridge` package is loaded directly into the DSH host runtime as an internal plugin. It exposes local HTTP endpoints and a WebSocket multiplexer stream (`/dsh-go/v1/stream`) for native Android integration (such as the app UI, file picker, and phone control tools) [runtime/bridge/dsh-go-bridge/lib/native/routes.js:1-16]().

### 2.1 Architecture and Request Dispatch
The bridge initializes core routing tables via `createNativeRoutes(core)`, handling capability negotiation, version matching (`PROTOCOL = 1`), scope parsing, and authorization guards [runtime/bridge/dsh-go-bridge/lib/native/routes.js:44-116]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingNativeRequest"]
        B["CapabilityNegotiation"]
        C["WebSocketMultiplexer"]
    end
    subgraph "CodeEntitySpace"
        D["createNativeRoutes()"] --> E["parseCaps()"]
        E --> F["CapabilityRuntime"]
        E --> G["FilePickerRuntime"]
        D --> H["acceptUpgrade()"] --> I["STREAM_PATH"]
    end
    A --> D
    B -.->|Validates| E
    C -.->|Upgrades| H
```
*Figure 2: Native bridge request dispatch architecture.*

**Sources:** `[runtime/bridge/dsh-go-bridge/lib/native/routes.js:1-170]`, `[runtime/bridge/dsh-go-bridge/lib/native/capability-runtime.js]`, `[runtime/bridge/dsh-go-bridge/lib/native/ws.js]()`

### 2.2 File Picker Runtime and Authenticated Uploads
`FilePickerRuntime` manages temporary, authenticated file uploads scoped to a single tapped user action (`pickFile`) [runtime/bridge/dsh-go-bridge/lib/native/file-picker-runtime.js:1-32](). 

It enforces strict limits on payload sizes (`L.bytes`, `L.totalBytes`), checks token validity, and ensures that files cannot be read after the selection request is completed, revoked, or expired [runtime/bridge/dsh-go-bridge/lib/native/file-picker-runtime.js:52-123]().

**Sources:** `[runtime/bridge/dsh-go-bridge/lib/native/file-picker-runtime.js:1-133]`, `[runtime/tests/native-files.test.mjs:1-85]()`

### 2.3 Invocation Generation and Registration Lifetime Contracts
Native actions invoked from the UI are tied to specific plugin instance generations (`uid` and `stamp`). If a plugin is reloaded, replaced, or disposed while an asynchronous action handler is running, `NativeCore` drops any pending effects or state patches to prevent stale callbacks from corrupting newer plugin instances [runtime/tests/native-invoke-generation.test.mjs:45-76]().

**Sources:** `[runtime/tests/native-invoke-generation.test.mjs:1-76]`, `[runtime/bridge/dsh-go-bridge/lib/native/core.js]()`

---

## 3. Media Plugin Configuration and Schema Boundaries

The bridge integrates JSON schema validation (`SchemaSet`) and configuration editors to manage plugin-specific settings and secret redaction [runtime/tests/plugin-config-b1-boundary.test.mjs:4-31]().

### 3.1 Plugin Config Boundaries and Secret Redaction
When plugins (such as media extensions) expose configuration schemas containing sensitive tokens or credentials (`role: 'secret'`), `plugin-config` guarantees that:
* Secrets are redacted from plain text responses while maintaining inherited structure [runtime/tests/plugin-config-b1-boundary.test.mjs:46-52]().
* Unset operations correctly restore inherited default values [runtime/tests/plugin-config-b1-boundary.test.mjs:53-56]().
* Writes to unvalidated or unknown types (such as `any`, `tuple`, `lazy`) are rejected [runtime/tests/plugin-config-b1-boundary.test.mjs:63-67]().

**Sources:** `[runtime/tests/plugin-config-b1-boundary.test.mjs:1-74]`, `[runtime/bridge/dsh-go-bridge/lib/plugin-config.js]()`

---

# Page: Cold Start and Direct Launch

# Cold Start and Direct Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunchTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunchTest.kt)
- [docs/design/runtime-cold-start.md](docs/design/runtime-cold-start.md)
- [runtime/boot/boot-cache.mjs](runtime/boot/boot-cache.mjs)
- [runtime/direct/dns.mjs](runtime/direct/dns.mjs)
- [runtime/direct/proot-dns.mjs](runtime/direct/proot-dns.mjs)
- [runtime/tests/boot-cache.test.mjs](runtime/tests/boot-cache.test.mjs)
- [runtime/tests/direct/dns.test.mjs](runtime/tests/direct/dns.test.mjs)

</details>



This page details the implementation of the DeepSeek Harness (DSH) Linux runtime cold start pipeline on Android. It covers the performance diagnosis of PRoot overhead, the startup path caching subsystem (`boot-cache.mjs`), the experimental direct (non-PRoot) execution planner (`DirectLaunch.kt`), and custom c-ares DNS shims designed to bridge glibc network resolution within the Android guest filesystem (`dns.mjs`).

---

## 1. Cold-Start Bottlenecks and Runtime Design

Profiling cold-start behavior reveals that a significant portion of startup latency stems from path-based system calls executed during Node.js bootstrap and plugin loading under PRoot `[docs/design/runtime-cold-start.md:7-17]()`. When `dsh web` launches, the runtime issues approximately 28,100 path-related system calls (`statx`, `openat`, `readlink`, `access`) to probe hoisted packages, metadata files, and module trees under read-only directories `[docs/design/runtime-cold-start.md:70-79]()`. PRoot intercepts every traversal to translate guest paths to host paths via `ptrace`/`seccomp`, introducing a substantial translation penalty `[docs/design/runtime-cold-start.md:70-81]()`.

To mitigate this, the engine employs a dual-strategy approach:
1. **Parallelized Native Initialization**: Launching the process in `MainActivity` immediately upon app startup rather than waiting for the Flutter widget tree `[docs/design/runtime-cold-start.md:102-104]()`.
2. **Startup Path Caching (`boot-cache.mjs`)**: Intercepting filesystem metadata queries during boot to avoid redundant path-tracing operations `[docs/design/runtime-cold-start.md:108-117]()`.
3. **Direct Launch (`DirectLaunch.kt`)**: Bypassing PRoot entirely by executing binaries through the guest rootfs's own glibc dynamic loader, where system restrictions permit `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:11-12]()`.

```mermaid
graph TD
    subgraph "Android Native Layer"
        A["MainActivity.onCreate"] --> B["RuntimeController.start"]
        B --> C["DshProcess.start"]
        C --> D{"DirectLaunch.select"}
    end
    subgraph "Execution Pathways"
        D -->|"Direct Mode Enabled"| E["Glibc Dynamic Loader"]
        D -->|"PRoot Mode (Default)"| F["PRoot Sandbox Tracer"]
    end
    subgraph "Runtime Initialization"
        F --> G["boot-cache.mjs (--import)"]
        G --> H["Read-Only Roots /opt/dsh/"]
        E --> I["proot-dns.mjs / direct/dns.mjs"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Sources: [docs/design/runtime-cold-start.md:1-132](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DshProcess.kt:23-132](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:11-70]()*.

---

## 2. Startup Path Caching (`boot-cache.mjs`)

To reduce PRoot trap volume during Node initialization, `boot-cache.mjs` is injected into `dsh web` via Node's `--import` flag in the `/usr/local/bin/dsh` shim `[docs/design/runtime-cold-start.md:108-111](), [runtime/boot/boot-cache.mjs:1-13]()`.

### Implementation Details
* **Target Roots**: The cache restricts its activity to three static, read-only directories where no writes occur while DSH is running: `/opt/dsh/`, `/opt/node/`, and `/opt/dsh-go/` `[runtime/boot/boot-cache.mjs:19-35]()`.
* **Intercepted Functions**: It patches `realpathSync`, `realpathSync.native`, `existsSync`, and `readFileSync` (specifically for `package.json` reads) on the `node:fs` module implementation `[runtime/boot/boot-cache.mjs:120-162]()`.
* **Component-Level Caching**: Paths are split into individual components, caching `lstat` results and negative lookups (missing directories) so that repetitive `node_modules` probing is resolved in-memory `[runtime/boot/boot-cache.mjs:28-78]()`.
* **Automatic Uninstallation**: The patch automatically uninstalls itself once the server prints its readiness URL line to `stdout` or after a 120-second timeout failsafe `[runtime/boot/boot-cache.mjs:120-172]()`.

```mermaid
graph TD
    subgraph "boot-cache.mjs Interception"
        A["Node.js Filesystem Call"] --> B{Eligible Path in ROOTS?}
        B -->|No| C["Pass-through to node:fs"]
        B -->|Yes| D{Cached Component / Miss?}
        D -->|Hit| E["Return Cached Resolved Path or ENOENT"]
        D -->|Miss| F["Perform Single lstatSync / Record Miss"]
        F --> G["Store in Map Components"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Sources: [runtime/boot/boot-cache.mjs:1-172](), [docs/design/runtime-cold-start.md:108-117]()*.

---

## 3. Direct Launch and Glibc Planner (`DirectLaunch.kt`)

Because PRoot translation overhead degrades runtime performance, `DirectLaunch.kt` provides an architecture to execute the DSH engine directly on the CPU via the guest rootfs's dynamic loader, circumventing the sandbox tracer `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:11-12]()`.

### Compatibility and Migration Checks
* **PRoot Artifacts (`.l2s`)**: PRoot emulates hard links via fake tracking directories (`root/.l2s`). Direct launch requires converting these into real files or confirming absence. `DirectLaunch.compatibilityReason` inspects the backing store to ensure compatibility `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:110-116]()`.
* **Dynamic Loader Resolution**: Depending on the device architecture (`x86_64` or `arm64-v8a`), `DirectLaunch.loaderPath` selects the correct guest interpreter path (e.g., `usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2`) `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:76-80]()`.
* **Opt-In Policy**: Due to platform `seccomp` variations on certain newer Android builds, Direct Launch remains opt-in and checks user preference flags alongside runtime integrity validation `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:33-41]()`.

| Validation Check | Code Entity | Failure Reason Code |
| :--- | :--- | :--- |
| **ABI Support** | `DirectLaunch.unavailable()` | `unsupportedAbi` |
| **Required Preloads** | `DirectLaunch.unavailable()` | `runtimeUpdateRequired` |
| **Executables Present** | `DirectLaunch.unavailable()` | `runtimeIncomplete` |
| **Fake Hard Links** | `DirectLaunch.compatibilityReason()` | `incompatibleFiles` |

*Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunch.kt:11-116](), [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/DirectLaunchTest.kt:35-121]()*.

---

## 4. DNS Shims and c-ares Integration (`dns.mjs`)

Node's built-in glibc `getaddrinfo` relies on host system resolvers that may fail or misbehave when executing inside an unpacked Android guest rootfs `[runtime/direct/dns.mjs:1-3]()`. Furthermore, modern glibc implementations issue simultaneous `A` and `AAA` queries over a single socket, causing strict or misconfigured networks to drop both `[runtime/direct/proot-dns.mjs:1-6]()`.

### Implementation Details (`dns.mjs`)
* **c-ares Channel Isolation**: `createLookup` initializes separate independent `dns.Resolver` channels for IPv4 and IPv6 (`family=4` and `family=6`), ensuring an unreachable IPv6 network does not cause IPv4 name resolution failures `[runtime/direct/dns.mjs:54-68]()`.
* **Resolv and Hosts Parsing**: `readDnsConfig` parses the guest's `/etc/resolv.conf` nameservers and local `/etc/hosts` aliases to mirror standard Unix name resolution semantics without relying on host Name Service Switch (NSS) fallbacks `[runtime/direct/dns.mjs:18-38]()`.
* **PRoot Integration**: PRoot instances import this resolver via `NODE_OPTIONS` through `runtime/direct/proot-dns.mjs` to bypass broken host loopback behaviors `[runtime/direct/proot-dns.mjs:1-12]()`.

```mermaid
graph TD
    subgraph "DNS Resolution Pipeline"
        A["Node.js dns.lookup / resolve"] --> B{"Is Hostname IP Literal?"}
        B -->|Yes| C["Delegate to nativeLookup"]
        B -->|No| D["Read /etc/resolv.conf & hosts"]
        D --> E["Query Family 4 c-ares Channel"]
        D --> F["Query Family 6 c-ares Channel"]
        E --> G["Aggregate & Order Results"]
        F --> G
        G --> H["Return Addr Info to Caller"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Sources: [runtime/direct/dns.mjs:1-149](), [runtime/direct/proot-dns.mjs:1-12](), [runtime/tests/direct/dns.test.mjs:1-118]()*.

---

# Page: Plugins Ecosystem

# Plugins Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-plugin/SKILL.md](app/assets/skills/dsh-go-plugin/SKILL.md)
- [app/lib/state/plugins_state.dart](app/lib/state/plugins_state.dart)
- [app/test/plugins/market_official_cache_test.dart](app/test/plugins/market_official_cache_test.dart)
- [app/test/plugins/market_official_test.dart](app/test/plugins/market_official_test.dart)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/checklist.md](docs/plugins/checklist.md)
- [docs/plugins/design-rules.md](docs/plugins/design-rules.md)
- [docs/plugins/en/README.md](docs/plugins/en/README.md)
- [docs/plugins/en/checklist.md](docs/plugins/en/checklist.md)
- [sdk/plugin-kit/skill/SKILL.md](sdk/plugin-kit/skill/SKILL.md)

</details>



This page provides an overview of the plugins ecosystem in DSH Go [app/lib/state/plugins_state.dart:27-32](), detailing native UI plugins in the app [app/assets/skills/dsh-go-plugin/SKILL.md:4-10](), the plugin-kit SDK [docs/plugins/en/README.md:27-31](), reference implementations [docs/plugins/en/README.md:29-30](), and the market index [app/test/plugins/market_official_test.dart:1-5]().

## Overview of Plugin Support

DSH Go allows extending the phone app's native interface through local DSH plugins [app/assets/skills/dsh-go-plugin/SKILL.md:4-10](). Plugins are ordinary npm packages whose logic runs in the host engine while the Flutter application renders declarations and JSON views securely [app/assets/skills/dsh-go-plugin/SKILL.md:10-10](), [docs/plugins/en/README.md:7-8](). 

```
+------------------------------------------+
|            Engine / Host                 |
|  - Logic & state processing              |
|  - Tool execution (presentationMeta)     |
|  - Plugin manifests & ctx.dshGo handlers |
+------------------------------------------+
                     |
                     | dsh-go bridge / RPC
                     v
+------------------------------------------+
|          Flutter Application             |
|  - Native UI capsules & panels           |
|  - Tool result cards                     |
|  - Declarative view rendering            |
+------------------------------------------+
```

Sources: [app/assets/skills/dsh-go-plugin/SKILL.md:10-10](), [docs/plugins/en/README.md:33-41]()

---

## Child Pages

- **6.1 [In-App Plugin UI and Configuration](#6.1)** — Covers native plugin sheets and capsules, the `ui_config` schema and management skills, plugin configuration pages, engine settings schema fields, and namespace copies.
- **6.2 [Plugin Kit SDK and Examples](#6.2)** — Covers the `sdk/plugin-kit` library (card, view, effects, checks, schemas, CLI bin, skill docs) and reference implementations in `examples/plugins/`.
- **6.3 [Plugin Market](#6.3)** — Covers the `market/` index, candidate intake, check/build/ci-entry scripts, risk flags, and market serving within the Cloudflare share worker.

Sources: [app/assets/skills/dsh-go-plugin/SKILL.md:4-11](), [docs/plugins/en/README.md:23-32]()

---

# Page: In-App Plugin UI and Configuration

# In-App Plugin UI and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-ui/SKILL.md](app/assets/skills/dsh-go-ui/SKILL.md)
- [app/assets/skills/dsh-go-ui/schema.json](app/assets/skills/dsh-go-ui/schema.json)
- [app/lib/plugins/native/native_state.dart](app/lib/plugins/native/native_state.dart)
- [app/lib/ui/engine_settings/field_sheets.dart](app/lib/ui/engine_settings/field_sheets.dart)
- [app/lib/ui/engine_settings/namespace_copy.dart](app/lib/ui/engine_settings/namespace_copy.dart)
- [app/lib/ui/engine_settings/plugin_namespace_copy_zh.dart](app/lib/ui/engine_settings/plugin_namespace_copy_zh.dart)
- [app/lib/ui/engine_settings/schema_fields.dart](app/lib/ui/engine_settings/schema_fields.dart)
- [app/lib/ui/plugins/native/chat_plugins_sheet.dart](app/lib/ui/plugins/native/chat_plugins_sheet.dart)
- [app/lib/ui/plugins/native/composer_capsules.dart](app/lib/ui/plugins/native/composer_capsules.dart)
- [app/lib/ui_config/ui_config_labels.dart](app/lib/ui_config/ui_config_labels.dart)
- [app/lib/ui_config/ui_config_model.dart](app/lib/ui_config/ui_config_model.dart)
- [app/lib/ui_config/ui_config_schema.dart](app/lib/ui_config/ui_config_schema.dart)
- [app/test/engine_settings/schema_documentation_test.dart](app/test/engine_settings/schema_documentation_test.dart)
- [app/test/plugin_config/fixtures/schemas/ccch1mneyyy-dsh-media-0.2.1.json](app/test/plugin_config/fixtures/schemas/ccch1mneyyy-dsh-media-0.2.1.json)
- [app/test/plugin_config/fixtures/schemas/cocofhu-anime-find-0.1.12.json](app/test/plugin_config/fixtures/schemas/cocofhu-anime-find-0.1.12.json)
- [app/test/plugin_config/fixtures/schemas/dickpy-dsh-imagegen-1.10.0.json](app/test/plugin_config/fixtures/schemas/dickpy-dsh-imagegen-1.10.0.json)
- [app/test/plugin_config/fixtures/schemas/dsh-auto-review-0.15.0.json](app/test/plugin_config/fixtures/schemas/dsh-auto-review-0.15.0.json)
- [app/test/plugin_config/fixtures/schemas/dsh-context-0.78.2.json](app/test/plugin_config/fixtures/schemas/dsh-context-0.78.2.json)
- [app/test/plugin_config/fixtures/schemas/dsh-mobile-0.7.0.json](app/test/plugin_config/fixtures/schemas/dsh-mobile-0.7.0.json)
- [app/test/plugin_config/goldens/plugin_config_advanced_dark.png](app/test/plugin_config/goldens/plugin_config_advanced_dark.png)
- [app/test/plugin_config/goldens/plugin_config_advanced_light.png](app/test/plugin_config/goldens/plugin_config_advanced_light.png)
- [app/test/plugin_config/goldens/plugin_config_fixed_dark.png](app/test/plugin_config/goldens/plugin_config_fixed_dark.png)
- [app/test/plugin_config/goldens/plugin_config_fixed_light.png](app/test/plugin_config/goldens/plugin_config_fixed_light.png)
- [app/test/plugin_config/goldens/plugin_config_voice_dark.png](app/test/plugin_config/goldens/plugin_config_voice_dark.png)
- [app/test/plugin_config/goldens/plugin_config_voice_light.png](app/test/plugin_config/goldens/plugin_config_voice_light.png)
- [app/test/plugin_config/plugin_namespace_copy_test.dart](app/test/plugin_config/plugin_namespace_copy_test.dart)
- [app/test/plugins/native/chat_plugins_sheet_test.dart](app/test/plugins/native/chat_plugins_sheet_test.dart)
- [app/test/plugins/native/native_locale_test.dart](app/test/plugins/native/native_locale_test.dart)
- [app/test/ui_config/fixtures/errors-mixed.expected.json](app/test/ui_config/fixtures/errors-mixed.expected.json)
- [app/test/ui_config/fixtures/hide-plugin-capsule.expected.json](app/test/ui_config/fixtures/hide-plugin-capsule.expected.json)
- [app/test/ui_config/fixtures/hide-plugin-capsule.json](app/test/ui_config/fixtures/hide-plugin-capsule.json)
- [app/test/ui_config/state_test.dart](app/test/ui_config/state_test.dart)

</details>



## Purpose and Scope
This section covers the native plugin user interface infrastructure and configuration subsystems within the DSH Go Flutter client. It details how native plugin sheets, capsules, and conversation panels are rendered, how the `ui_config` schema (`ui.json`) and assistant skills drive runtime configuration, and how engine settings schema fields utilize localized namespace copy mappings (`pluginNamespaceCopyZh` and `namespaceCopy`).

Sources:
- `app/lib/ui/engine_settings/plugin_namespace_copy_zh.dart:1-173`
- `app/lib/ui/engine_settings/namespace_copy.dart:1-157`
- `app/lib/ui/plugins/native/chat_plugins_sheet.dart:1-150`
- `app/lib/ui/plugins/native/composer_capsules.dart:1-147`
- `app/assets/skills/dsh-go-ui/SKILL.md:1-88`

---

## 1. Native Plugin Sheets, Capsules, and Panels

The chat interface integrates native plugins via contextual capsules and sheet overlays. The composer bar hosts `ComposerCapsuleRow`, which renders user-defined quick actions from `ui.json` alongside dynamic plugin actions up to an eight-item limit [app/lib/ui/plugins/native/composer_capsules.dart:1-10]. At the tail of this row, a dedicated "Plugin" capsule opens `ChatPluginsSheet` if active panels are available [app/lib/ui/plugins/native/chat_plugins_sheet.dart:132-136].

Chat-page native panels are filtered and ordered via `chatNativePanelsProvider`, which checks `nativePanelsProvider` for items matching `DshGoPanel.chatPanel`, sorting alphabetically by localized plugin name [app/lib/ui/plugins/native/chat_plugins_sheet.dart:72-83]. Web plugins mapped across the seven chat slots (`chatSheetSlots`) are grouped into a unified `ChatWebPlugins` structure, spawning a panel island if the `islandBudgetProvider` permits [app/lib/ui/plugins/native/chat_plugins_sheet.dart:85-130].

```mermaid
graph TD
    UserAction[""User Taps Plugin Sheet""] -->|Calls| ShowSheet[""showChatPluginsSheet()""]
    ShowSheet -->|Reads| NativeProv[""chatNativePanelsProvider""]
    ShowSheet -->|Reads| WebProv[""chatWebPluginsProvider""]
    NativeProv -->|Filters| Panels[""DshGoPanel.chatPanel items""]
    WebProv -->|Evaluates| Budget[""islandBudgetProvider.canOpen()""]
    Budget -->|Allowed| Island[""IslandSpec (Panel Form)""]
    Budget -->|Denied| WebFallback[""Web Opener Fallback""]

    subgraph CodeEntitySpace
        ShowSheet
        NativeProv
        WebProv
        Panels
        Budget
        Island
    end

    subgraph NaturalLanguageSpace
        UserAction
        WebFallback
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for plugin sheet activation and panel resolution.*

Sources:
- `app/lib/ui/plugins/native/chat_plugins_sheet.dart:61-155`
- `app/lib/ui/plugins/native/composer_capsules.dart:1-147`
- `app/lib/plugins/native/native_state.dart:38-76`

---

## 2. The `ui_config` Schema and In-App Skills

The `dsh-go-ui` skill allows dynamic customization of the app's native layout by writing to `$DSH_HOME/dsh-go/ui.json` [app/assets/skills/dsh-go-ui/SKILL.md:10-12]. The schema configuration governs header actions, composer quick actions, empty state suggestions, drawer grouping/sorting, element visibility (`hide`), and theme presets [app/assets/skills/dsh-go-ui/SKILL.md:39-56].

Actions defined in `ui.json` support four strict execution types:
- `send`: Places text into the composer input without auto-submitting [app/assets/skills/dsh-go-ui/SKILL.md:84].
- `open`: Directs navigation to internal app routes (e.g., `settings`, `search`, `plugins`, `terminal`) [app/assets/skills/dsh-go-ui/SKILL.md:85].
- `command`: Triggers slash commands directly within the active session [app/assets/skills/dsh-go-ui/SKILL.md:86].
- `link`: Opens external URLs in an external browser after confirmation [app/assets/skills/dsh-go-ui/SKILL.md:87].

Elements such as the aggregate chat page plugin capsule can be hidden globally by supplying `{"hide": ["pluginCapsule"]}` within the configuration [app/assets/skills/dsh-go-ui/SKILL.md:78].

```mermaid
graph TD
    JsonFile[""ui.json Configuration File""] -->|Parsed By| SchemaValidator[""Schema Validation Script""]
    SchemaValidator -->|Updates State| UIState[""ui_config State Providers""]
    UIState -->|Renders| Header[""Header Actions""]
    UIState -->|Renders| Composer[""Composer Quick Actions""]
    UIState -->|Hides Elements| HideList[""hide Array Controls""]

    subgraph CodeEntitySpace
        SchemaValidator
        UIState
        HideList
    end

    subgraph NaturalLanguageSpace
        JsonFile
        Header
        Composer
    end
```
*Diagram 2: Mapping of user configuration file inputs to runtime interface state entities.*

Sources:
- `app/assets/skills/dsh-go-ui/SKILL.md:1-88`

---

## 3. Engine Settings Schema Fields and Namespace Copy

Plugin and engine configurations are exposed dynamically through schema-driven settings pages. Localization and human-readable field labels are maintained via `pluginNamespaceCopyZh` for Chinese localizations and `namespaceCopy` for core engine namespaces [app/lib/ui/engine_settings/plugin_namespace_copy_zh.dart:6-173, app/lib/ui/engine_settings/namespace_copy.dart:49-157].

Each configuration parameter maps to a `FieldCopy` structure containing labels, hints, enumeration choices, and unit modifiers [app/lib/ui/engine_settings/schema_fields.dart] (e.g., handling millisecond-typed durations as seconds to prevent scaling errors) [app/test/plugin_config/plugin_namespace_copy_test.dart:74-86].

```
┌──────────────────────────┐     ┌──────────────────────────┐     ┌──────────────────────────┐
│  Plugin Schema JSON      │     │  pluginNamespaceCopyZh   │     │  Engine Settings UI      │
│  (e.g. dsh-context)      │ --> │  (FieldCopy mappings)    │ --> │  (Generated Forms)       │
└──────────────────────────┘     └──────────────────────────┘     └──────────────────────────┘
```

Sources:
- `app/lib/ui/engine_settings/plugin_namespace_copy_zh.dart:1-173`
- `app/lib/ui/engine_settings/namespace_copy.dart:1-157`
- `app/test/plugin_config/plugin_namespace_copy_test.dart:1-109`

---

# Page: Plugin Kit SDK and Examples

# Plugin Kit SDK and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-plugin/SKILL.md](app/assets/skills/dsh-go-plugin/SKILL.md)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/checklist.md](docs/plugins/checklist.md)
- [docs/plugins/design-rules.md](docs/plugins/design-rules.md)
- [docs/plugins/en/README.md](docs/plugins/en/README.md)
- [docs/plugins/en/checklist.md](docs/plugins/en/checklist.md)
- [sdk/plugin-kit/skill/SKILL.md](sdk/plugin-kit/skill/SKILL.md)

</details>



This page documents section 6.2 of the DSH Go codebase: the **Plugin Kit SDK and Examples**, found under `sdk/plugin-kit/` and `examples/plugins/`.

## Purpose and Scope

The `sdk/plugin-kit` library provides the types, component builders, tool card wrappers, and CLI validation tools (`check.mjs`) required to build native UI plugins for the DSH Go Android client. DSH Go plugins are standard DSH plugins (npm packages running inside the guest engine) that provide static declarations (`package.json`) and JSON view structures. The mobile application renders these native user interfaces without executing untrusted plugin code directly in the Flutter shell.

---

## 1. Plugin Kit SDK Architecture

The SDK is written as a zero-runtime-dependency TypeScript library (`sdk/plugin-kit/`) that offers helpers to construct valid JSON views, wrap tool results, and validate package structure.

```
+----------------------------------------------------+
|                Plugin Package                      |
|  - package.json (dshGo Manifest & Slots Decl)      |
|  - lib/index.js (Engine Host Logic / ctx.dshGo)    |
+-------------------------+--------------------------+
                          |
                          v
+----------------------------------------------------+
|               sdk/plugin-kit                       |
|  - check.mjs (CLI Validation / Manifest & Load)    |
|  - builders (Component & ToolCard Construction)    |
+-------------------------+--------------------------+
                          |
                          v
+----------------------------------------------------+
|               DSH Go Mobile Client                 |
|  - Flutter Renderer (Cards, Capsules, Strips)      |
+----------------------------------------------------+
```

Sources: `docs/plugins/en/README.md:27-31` [docs/plugins/en/README.md:27-31]

---

## 2. CLI Validation and Check Tool

The plugin kit includes a validation script (`sdk/plugin-kit/bin/check.mjs`) which validates both the static manifest and the host-side runtime registrations [docs/plugins/en/checklist.md:5-10].

### Validation Stages
1. **Manifest Validation (`--lang`)**: Verifies version fields (`dshGo.v === 1`), slot limits (`composer.actions` ≤ 2, `message.actions` ≤ 2, `composer.strip` ≤ 1, `panels` ≤ 4), unique identifier constraints across all slots, string length constraints (capsules ≤ 10 chars, menu items ≤ 12 chars, strip ≤ 24 chars, panel titles ≤ 16 chars, plugin name ≤ 24 chars in both Chinese and English), and valid static effect names (`insert`, `command`, `open`, `link`, `toast`, `copy`) [docs/plugins/en/checklist.md:18-27].
2. **Host-Side Validation (`--load`)**: Loads the package in an isolated environment to verify that `ctx.inject(['dshGo'], ...)` is used correctly, that every non-static capsule/menu item has an associated `on(id)` handler, that all panels have corresponding `panel(id)` definitions, and that registered IDs match the manifest declarations [docs/plugins/en/checklist.md:32-35].

```
+--------------------------+
|  Plugin Dir Path Input   |
+-------------+------------+
              |
              v
+--------------------------+
|  sdk/plugin-kit/bin/     |
|  check.mjs               |
+-------------+------------+
              |
        +-----+-----+
        |           |
        v           v
+---------------+ +------------------+
| Manifest Check| | Host Load Check  |
| (--lang)      | | (--load)         |
+---------------+ +------------------+
```

Sources: `app/assets/skills/dsh-go-plugin/SKILL.md:50-54` [app/assets/skills/dsh-go-plugin/SKILL.md:50-54], `docs/plugins/en/checklist.md:5-10` [docs/plugins/en/checklist.md:5-10]

---

## 3. Reference Implementations and Examples

The `examples/plugins/` directory provides reference implementations illustrating various capabilities:

- **Weather**: Renders tool results as native UI cards via `toolCard()` wrappers and `presentationMeta` [docs/plugins/en/README.md:30].
- **Usage**: Implements status strips (`composer.strip`) combined with full native panels (`panels`) [docs/plugins/en/README.md:30].
- **Quick**: Combines input composer capsules (`composer.actions`), long-press reply menus (`message.actions`), and deferred execution handlers [docs/plugins/en/README.md:30].
- **Read-Aloud**: Integrates audio capabilities (`capabilities` + `media` / `micro` / `overlays`) for text-to-speech, speech interruption, and live streaming captions [docs/plugins/en/README.md:30].

Sources: `docs/plugins/en/README.md:27-31` [docs/plugins/en/README.md:27-31]

---

## 4. Manifest and Protocol Specifications

Plugin declarations are embedded in `package.json` under the `dshGo` namespace [app/assets/skills/dsh-go-plugin/SKILL.md:10]. The specification governs data exchanges between the engine and the DSH Go mobile app bridge:

- **Wants Declarations**: Plugins must explicitly state required capabilities in `wants` (e.g., `clipboard`, `draft`, `message`) [app/assets/skills/dsh-go-plugin/SKILL.md:72,94].
- **Placements**: Panels can be targeted to specific scopes such as `session.tab` (session details view), `features` (all features list), or `chat.panel` (composer popup) [app/assets/skills/dsh-go-plugin/SKILL.md:95].
- **Security Boundaries**: Handlers must respond within 3 seconds, network calls require deferred responses with `signal` support, and data-emitting functions must return a cleanup/cancel function [docs/plugins/en/checklist.md:36-37].

Sources: `app/assets/skills/dsh-go-plugin/SKILL.md:65-98` [app/assets/skills/dsh-go-plugin/SKILL.md:65-98], `docs/plugins/en/checklist.md:36-39` [docs/plugins/en/checklist.md:36-39]

---

# Page: Plugin Market

# Plugin Market

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/state/plugins_state.dart](app/lib/state/plugins_state.dart)
- [app/test/plugins/market_official_cache_test.dart](app/test/plugins/market_official_cache_test.dart)
- [app/test/plugins/market_official_test.dart](app/test/plugins/market_official_test.dart)
- [docs/design/delta-update.md](docs/design/delta-update.md)
- [docs/design/plugin-market.md](docs/design/plugin-market.md)
- [docs/design/share-links.md](docs/design/share-links.md)
- [docs/release.md](docs/release.md)
- [services/share-worker/scripts/build-site.mjs](services/share-worker/scripts/build-site.mjs)
- [services/share-worker/src/env.ts](services/share-worker/src/env.ts)
- [services/share-worker/src/index.ts](services/share-worker/src/index.ts)
- [services/share-worker/src/market.ts](services/share-worker/src/market.ts)
- [services/share-worker/src/routes.ts](services/share-worker/src/routes.ts)
- [services/share-worker/src/site.ts](services/share-worker/src/site.ts)
- [services/share-worker/test/beta.test.ts](services/share-worker/test/beta.test.ts)
- [services/share-worker/test/fakes.ts](services/share-worker/test/fakes.ts)
- [services/share-worker/test/market.test.ts](services/share-worker/test/market.test.ts)
- [services/share-worker/test/worker.test.ts](services/share-worker/test/worker.test.ts)
- [services/share-worker/wrangler.jsonc](services/share-worker/wrangler.jsonc)
- [site/home/README.md](site/home/README.md)
- [site/home/dist/index.html](site/home/dist/index.html)
- [site/home/dist/refinements.css](site/home/dist/refinements.css)

</details>



## Purpose and Scope
This document details the DSH Go Plugin Market architecture, covering the dual-file catalog format (`index.json` and `dsh-go.json`), candidate intake workflows via GitHub repositories, automated CI risk assessment pipelines, Worker-based publishing sync (`publishMarket`), and client-side retrieval (`fetchOfficialMarket`) with offline caching and integrity verification.

Sources: `docs/design/plugin-market.md:1-46`

---

## 1. Market Architecture and Data Contracts

The plugin market operates using two primary metadata files generated by the market repository's CI and served via Cloudflare Workers and public R2 storage:
1. `index.json`: Format-1 index compatible with official DSH market validators (`dsh-plugin-market-index`), pinning a single version per plugin [docs/design/plugin-market.md:42-43] (`docs/design/plugin-market.md:42-43`).
2. `dsh-go.json`: Sidecar metadata containing DSH Go specific extensions such as rich titles, summaries, screenshots, risk flags, minApp versions, and integrity checksums [docs/design/plugin-market.md:43-73] (`docs/design/plugin-market.md:43-73`).

Plugins are segmented into three logical sections:
- **Official (`MarketSection.official`)**: Core features maintained under the `@dsh-go` scope [docs/design/plugin-market.md:19] (`docs/design/plugin-market.md:19`).
- **Adapted (`MarketSection.adapted`)**: Community plugins adhering to the DSH Go native protocol (`dshGo.adapted: true`) [docs/design/plugin-market.md:19-20] (`docs/design/plugin-market.md:19-20`).
- **All**: Full `dshfind` catalog list including unadapted entries [docs/design/plugin-market.md:20-21] (`docs/design/plugin-market.md:20-21`).

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
    A["GitHub Repository ccch1mneyyy/dsh-go-market"] -->|CI Actions| B["scripts/build.mjs"]
    B -->|Generates| C["index.json (Format-1)"]
    B -->|Generates| D["dsh-go.json (Sidecar)"]
    C -->|Fetched By| E["services/share-worker src/market.ts publishMarket"]
    D -->|Fetched By| E
    E -->|Stored to R2| F["Bucket dshgo-dl market/"]
    F -->|Read via App| G["app/lib/state/plugins_state.dart fetchOfficialMarket"]
    G -->|Parsed By| H["parseMarketSidecar"]
    end
```
*Figure 1: Market data distribution pipeline bridging build tooling, worker publishing, and client state retrieval.*

Sources: `docs/design/plugin-market.md:15-73`, `app/lib/state/plugins_state.dart:60-116`

---

## 2. Candidate Intake and CI Pipeline

Community and official plugin submissions occur via pull requests against the `ccch1mneyyy/dsh-go-market` repository under `plugins/<package-name>.json` [docs/design/plugin-market.md:75-87] (`docs/design/plugin-market.md:75-87`). 

### Automated Validation and Risk Flags
The check script (`scripts/check.mjs`) validates package metadata against `schema/plugin.schema.json`, ensuring correct npm publication, OSI-compliant licensing, and structural integrity [docs/design/plugin-market.md:105-108] (`docs/design/plugin-market.md:105-108`). Heuristic analyzers scan plugin payloads to assign `risk.flags` and calculate `risk.level`:
- `install-scripts`: Presence of `preinstall`, `install`, or `postinstall` hooks (`high`) [docs/design/plugin-market.md:111-112] (`docs/design/plugin-market.md:111-112`).
- `native-code`: Inclusion of `.node`, `binding.gyp`, or binary distributions (`high`) [docs/design/plugin-market.md:112-113] (`docs/design/plugin-market.md:112-113`).
- `shell`: Invocations of `child_process` or command execution (`medium`) [docs/design/plugin-market.md:114-115] (`docs/design/plugin-market.md:114-115`).
- `network`: Outbound network primitives (`low`) [docs/design/plugin-market.md:115-116] (`docs/design/plugin-market.md:115-116`).
- `filesystem`: Access outside approved workspace paths (`medium`) [docs/design/plugin-market.md:116-117] (`docs/design/plugin-market.md:116-117`).
- `obfuscated`: Large obfuscated bundle detection (`medium`) [docs/design/plugin-market.md:117-118] (`docs/design/plugin-market.md:117-118`).
- `not-adapted`: Absence of native protocol declarations (`low`) [docs/design/plugin-market.md:118-119] (`docs/design/plugin-market.md:118-119`).

```mermaid
graph TD
    subgraph "Intake & Code Pipeline"
    I["Author PR plugins/*.json"] -->|Triggers| J[".github/workflows/check.yml"]
    J -->|Runs| K["scripts/check.mjs"]
    K -->|Validates Metadata & Schema| L{"Validation Pass?"}
    L -->|Yes| M["Auto-Merge to Main"]
    L -->|No| N["Reject PR"]
    M -->|Triggers| O[".github/workflows/publish.yml"]
    O -->|Runs| P["scripts/build.mjs"]
    P -->|Evaluates Risk Flags| Q["MarketRisk (low/medium/high)"]
    end
```
*Figure 2: Automated intake, validation, and risk assignment workflow.*

Sources: `docs/design/plugin-market.md:75-122`

---

## 3. Market Serving and Worker Synchronization

The Cloudflare Worker manages catalog aggregation via a cron trigger (`*/10 * * * *`) specified in `services/share-worker/wrangler.jsonc` [services/share-worker/wrangler.jsonc:39-40] (`services/share-worker/wrangler.jsonc:39-40`). 

The function `publishMarket` (`src/market.ts`) fetches catalog source files, verifies schema compliance, and updates `market/index.json` and `market/dsh-go.json` within the public R2 bucket (`dshgo-dl`), maintaining atomic synchronization so stale or mismatched index/sidecar pairings are rejected [docs/design/plugin-market.md:25-45] (`docs/design/plugin-market.md:25-45`).

Sources: `services/share-worker/wrangler.jsonc:39-47`, `docs/design/plugin-market.md:25-45`

---

## 4. Client-Side Integration and Caching

The Flutter client retrieves official market metadata via `fetchOfficialMarket` (`app/lib/state/plugins_state.dart`), checking the primary bucket (`dl.dshtui.com`) first, with a fallback to the Worker (`go.dshtui.com`) [docs/design/plugin-market.md:126] (`docs/design/plugin-market.md:126`).

### Caching and Revalidation Policy
- Local persistence uses `SharedPreferences` under the key `market.official` [docs/design/plugin-market.md:126] (`docs/design/plugin-market.md:126`).
- Cached responses remain valid for 6 hours without network requests [docs/design/plugin-market.md:126] (`docs/design/plugin-market.md:126`).
- Stale requests transmit `If-None-Match` ETags; a `304 Not Modified` response renews the cache duration [docs/design/plugin-market.md:126] (`docs/design/plugin-market.md:126`).
- User-initiated pull-to-refresh or retry operations bypass age checks and force revalidation [docs/design/plugin-market.md:126] (`docs/design/plugin-market.md:126`).
- Integrity validation fetches npm `dist.integrity` records via `ShareNet.npmFacts` prior to bundle installation [docs/design/plugin-market.md:135-139] (`docs/design/plugin-market.md:135-139`).

Sources: `app/lib/state/plugins_state.dart:60-175`, `docs/design/plugin-market.md:123-142`

---

# Page: Distribution, Updates and Services

# Distribution, Updates and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/gradle.properties](app/android/gradle.properties)
- [app/assets/skills/dsh-go-guide/en-10-settings.md](app/assets/skills/dsh-go-guide/en-10-settings.md)
- [app/assets/skills/dsh-go-guide/zh-10-settings.md](app/assets/skills/dsh-go-guide/zh-10-settings.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/design/delta-update.md](docs/design/delta-update.md)
- [docs/design/plugin-market.md](docs/design/plugin-market.md)
- [docs/design/share-links.md](docs/design/share-links.md)
- [docs/guide/en/10-settings.md](docs/guide/en/10-settings.md)
- [docs/guide/zh/10-settings.md](docs/guide/zh/10-settings.md)
- [docs/release.md](docs/release.md)
- [services/share-worker/src/routes.ts](services/share-worker/src/routes.ts)
- [site/home/README.md](site/home/README.md)
- [tooling/release_assets.py](tooling/release_assets.py)
- [tooling/test_release_assets.py](tooling/test_release_assets.py)

</details>



This page provides a high-level overview of release engineering, binary distribution channels, in-app update workflows, and the server-side Cloudflare Worker infrastructure supporting hosted conversation sharing, plugin catalogs, and update feeds for DSH Go [docs/release.md:1-11] [docs/design/share-links.md:1-25]. 

DSH Go is distributed primarily as sideloaded APKs rather than through traditional app stores, relying on automated tooling, manifest-driven update feeds, and multi-region mirrors [docs/release.md:3-11].

---

## 7.1. Release Tooling

Binary construction and release packaging are governed by dedicated scripts in the `tooling/` directory [docs/release.md:53-102]. The build pipeline enforces strict alignment between the Flutter pubspec version, native Android manifest version codes, and cryptographic checksums [tooling/release_assets.py:61-123].

Builds are generated via `tooling/build-apk.sh`, which encodes build timestamps into the Android `versionCode` using a UTC+8 formula to guarantee monotonic version progression across development and production builds [docs/release.md:62-73]. Asset compilation and delta patch generation are handled by `tooling/release_assets.py`, producing standardized `SHA256SUMS` manifests, `update.json` schemas, and compressed binary deltas (`.dshdelta`) for bandwidth-efficient updates [docs/release.md:11-45, 96-102].

```mermaid
graph TD
    subgraph ToolingNamespace ["tooling/ Namespace"]
        A["build-apk.sh"] -->|Produces| B["APK Binaries"]
        C["release_assets.py"] -->|Inspects via aapt2| B
        C -->|Generates| D["update.json"]
        C -->|Generates| E["SHA256SUMS"]
        F["apk_delta.py"] -->|Computes Delta| G["*.dshdelta"]
    end
    
    subgraph ReleaseOutputs ["dist/ Output"]
        D
        E
        G
    end

    C --> ReleaseOutputs
    F --> ReleaseOutputs

    classDef default stroke:#000,fill:none;
```
*Figure 7.1: Release asset generation pipeline translating raw APK artifacts into signed checksums and update manifests.*

For deep dives into release scripts, version code constraints, delta compression thresholds, and signing requirements, see [Release Tooling](#7.1).

Sources: `docs/release.md:1-48`, `tooling/release_assets.py:70-123`, `tooling/test_release_assets.py:64-106`.

---

## 7.2. In-App Update Client

The client-side update subsystem monitors remote update feeds, manages background check pacing, handles cryptographic verification of downloaded packages, and orchestrates installation via the system `PackageInstaller` [docs/release.md:3-11, 63-68]. 

When an update is detected via `update.json`, the client app evaluates semantic version constraints, checks beta channel authorization tokens, and presents an interactive update sheet UI [docs/release.md:49-50, 111-122]. If delta patches are available and valid, the client reconstructs the target APK locally before triggering the installation flow [docs/release.md:11].

For details on check throttling, beta token injection, download mirrors, and delta reconstruction logic, see [In-App Update Client](#7.2).

Sources: `docs/release.md:3-11`, `docs/guide/en/10-settings.md:63-68`, `docs/architecture.md:46-55`.

---

## 7.3. Share Worker Service

Server-side operations are hosted on a Cloudflare Worker located under `services/share-worker/` [docs/design/share-links.md:1-3]. The service manages multiple distinct routes and responsibilities, including end-to-end encrypted conversation sharing (storing raw gzip payloads secured via AES-256-GCM in Cloudflare R2), beta download endpoints, dynamic rate limiting, plugin market indices, and GitHub star count caching [docs/design/share-links.md:1-76].

The Worker leverages request inspection routines (`countryOf()`, `pickRoute()`, and `routesFor()`) to optimize download paths across geographic mirrors, selecting between regional buckets and GitHub releases based on client location and availability [services/share-worker/src/routes.ts:51-95].

```mermaid
graph TD
    subgraph WorkerNamespace ["services/share-worker/src/"]
        A["Request /api/v1/c"] -->|AES-256-GCM Encrypted Payload| B["Cloudflare R2 Bucket"]
        C["Request /download/..."] -->|countryOf & pickRoute| D["routesFor()"]
        D -->|RouteId: cn| E["CN_BASE_URL (Hong Kong Bucket)"]
        D -->|RouteId: global| F["DL_BASE_URL (Public Bucket)"]
        D -->|RouteId: github| G["GitHub Releases"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 7.2: Cloudflare Worker route resolution and storage distribution model.*

For comprehensive details on Worker routing rules, R2 prefix lifecycle policies, IP-based rate-limiting tiers, provisioning scripts, and static site generation (`services/share-worker/scripts/build-site.mjs`), see [Share Worker Service](#7.3).

Sources: `docs/design/share-links.md:1-75`, `services/share-worker/src/routes.ts:1-96`.

---

# Page: Release Tooling

# Release Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/gradle.properties](app/android/gradle.properties)
- [app/assets/skills/dsh-go-guide/en-10-settings.md](app/assets/skills/dsh-go-guide/en-10-settings.md)
- [app/assets/skills/dsh-go-guide/zh-10-settings.md](app/assets/skills/dsh-go-guide/zh-10-settings.md)
- [app/lib/update/checker.dart](app/lib/update/checker.dart)
- [app/lib/update/update_config.dart](app/lib/update/update_config.dart)
- [app/test/update/beta_channel_test.dart](app/test/update/beta_channel_test.dart)
- [app/test/update/checker_test.dart](app/test/update/checker_test.dart)
- [app/test/update/mirror_config_test.dart](app/test/update/mirror_config_test.dart)
- [app/test/update/update_state_test.dart](app/test/update/update_state_test.dart)
- [docs/architecture.md](docs/architecture.md)
- [docs/guide/en/10-settings.md](docs/guide/en/10-settings.md)
- [docs/guide/zh/10-settings.md](docs/guide/zh/10-settings.md)
- [tooling/apk_delta.py](tooling/apk_delta.py)
- [tooling/build-apk.sh](tooling/build-apk.sh)
- [tooling/release_assets.py](tooling/release_assets.py)
- [tooling/test_apk_delta.py](tooling/test_apk_delta.py)
- [tooling/test_release_assets.py](tooling/test_release_assets.py)

</details>



The release tooling subsystem handles building Android APKs across CPU architectures, validating binary manifests, packaging release artifacts, generating cryptographic checksums (`SHA256SUMS`), building update feeds (`update.json`), and computing binary delta patches (`.dshdelta`) for efficient in-app updates.

---

## Build Pipeline and Product Flavors

The build architecture utilizes Gradle product flavors to separate native runtime assets and native libraries (`jniLibs`) by ABI (`arm64-v8a` and `x86_64`) [docs/architecture.md:76-80](). Because Flutter's default build rules inject all available ABIs into multi-architecture APKs, the build configuration explicitly disables default ABI filtering in `app/android/gradle.properties:1-12` to ensure that architecture-specific flavors contain exclusively their target binaries [docs/architecture.md:76-80]().

```mermaid
graph TD
    A["ToolingShell"] -->|"Invokes"| B["tooling/build-apk.sh"]
    B -->|"Builds Flavor"| C["GradleBuild"]
    C -->|"Reads Config"| D["app/android/gradle.properties"]
    C -->|"Produces APK"| E["DistArtifacts"]

    subgraph "Code Entities"
    D
    end

    Sources: app/android/gradle.properties:1-12, docs/architecture.md:76-80
```

Sources: app/android/gradle.properties:1-12, docs/architecture.md:76-80

---

## Release Asset Preparation (`release_assets.py`)

The script `tooling/release_assets.py` orchestrates the packaging of build outputs for distribution [tooling/release_assets.py:1-22](). It verifies version alignment between `app/pubspec.yaml` [tooling/release_assets.py:61-67](), queries APK metadata using `aapt2` [tooling/release_assets.py:70-96](), and validates native library ABIs [tooling/release_assets.py:54-59]().

### Key Functions

*   `pubspec_version()`: Reads and parses the version string from `app/pubspec.yaml` [tooling/release_assets.py:61-67]().
*   `find_aapt2()`: Locates `aapt2` via the system `PATH` or searches within the local Android SDK `build-tools` directory [tooling/release_assets.py:69-87]().
*   `apk_version(aapt2, path)`: Extracts the `versionName` and `versionCode` from an APK manifest using `aapt2 dump badging` [tooling/release_assets.py:90-96]().
*   `release_build(...)`: Validates that multi-flavor builds share matching build numbers and version names before publishing [tooling/release_assets.py:99-114]().

```mermaid
graph TD
    A["ReleaseScript"] -->|"Calls pubspec_version"| B["pubspec.yaml"]
    A -->|"Calls find_aapt2"| C["aapt2 Binary"]
    C -->|"Executes apk_version"| D["APK Manifest"]
    D -->|"Validates via release_build"| E["Dist Output Directory"]

    subgraph "Code Entities"
    A["tooling/release_assets.py"]
    B["app/pubspec.yaml"]
    C["aapt2"]
    D["apk_version"]
    E["release_build"]
    end

    Sources: tooling/release_assets.py:54-114
```

Sources: tooling/release_assets.py:54-114

---

## Delta Updates and Binary Patching (`apk_delta.py`)

To minimize bandwidth during over-the-air updates, `tooling/apk_delta.py` computes binary delta patches between previous release APKs and the newly built APK [tooling/release_assets.py:10-14](). Patches use the custom `DSHDLT01` big-endian wire format [tooling/apk_delta.py:7-19]().

### Patch Wire Format (`DSHDLT01`)

A patch file consists of an 80-byte header followed by a sequence of operations that reconstruct the target APK [tooling/apk_delta.py:7-12]().

1.  **Header (80 bytes)**:
    *   `MAGIC`: `b"DSHDLT01"` (8 bytes) [tooling/apk_delta.py:27]()
    *   `base_sha256`: SHA-256 digest of the base APK (32 bytes) [tooling/apk_delta.py:9]()
    *   `new_sha256`: SHA-256 digest of the new target APK (32 bytes) [tooling/apk_delta.py:9]()
    *   `target_length`: Unsigned 64-bit integer (`u64`) representing the size of the new APK (8 bytes) [tooling/apk_delta.py:9]()
2.  **Operations**:
    *   `COPY` (`0x01`): Copies an identical block from the base APK. Encoded with a `u64` offset in the base file and a `u64` length [tooling/apk_delta.py:10]().
    *   `DATA` (`0x02`): Injects literal bytes. Encoded with a `u64` length followed by raw payload bytes [tooling/apk_delta.py:11]().
    *   `END` (`0x00`): Terminates the operation stream [tooling/apk_delta.py:12]().

### Core Plan and Execution Functions

*   `plan(base, new)`: Compares ZIP entries between `base` and `new` by matching names, CRCs, compression methods, and compressed data blocks to generate a sequence of `COPY` and `DATA` operations [tooling/apk_delta.py:77-105]().
*   `make(base, new, out)`: Builds a patch file at `out`, validates it by applying it in a round-trip test, and replaces the destination atomically [tooling/apk_delta.py:146-167]().
*   `apply(base, patch, out)`: Verifies base hash compatibility, executes stream operations, validates target file size and SHA-256 checksum, and writes the output APK [tooling/apk_delta.py:108-143]().

```mermaid
graph TD
    A["DeltaController"] -->|"Invokes plan"| B["apk_delta.plan"]
    B -->|"Analyzsz Zip Entries"| C["Zip File Structures"]
    A -->|"Invokes make"| D["apk_delta.make"]
    D -->|"Writes DSHDLT01"| E["Patch File .dshdelta"]
    A -->|"Invokes apply"| F["apk_delta.apply"]
    F -->|"Validates Hashes"| G["Reconstructed APK"]

    subgraph "Code Entities"
    B["apk_delta.plan"]
    D["apk_delta.make"]
    F["apk_delta.apply"]
    end

    Sources: tooling/apk_delta.py:77-167
```

Sources: tooling/apk_delta.py:77-167

---

## Version Codes and Manifest Generation

Release metadata is serialized into `update.json`, which contains structural references to architecture-specific assets, file sizes, SHA-256 checksums, and applicable delta patches [tooling/release_assets.py:6-14](). Version codes are computed deterministically during builds using date-encoded numeric progressions managed by `build_number.py` [tooling/release_assets.py:37]().

The client-side update machinery (`UpdateChecker`, `AppUpdateController`) consumes `update.json` feeds using fallback mirror configurations [app/test/update/checker_test.dart:21-62](). If primary endpoints fail, the client steps through registered mirrors before falling back to the GitHub releases API [app/test/update/checker_test.dart:64-106]().

Sources: tooling/release_assets.py:37, app/test/update/checker_test.dart:21-106

---

# Page: In-App Update Client

# In-App Update Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt)
- [app/lib/l10n/parts/update_en.arb](app/lib/l10n/parts/update_en.arb)
- [app/lib/l10n/parts/update_zh.arb](app/lib/l10n/parts/update_zh.arb)
- [app/lib/state/update_state.dart](app/lib/state/update_state.dart)
- [app/lib/ui/update/update_sheet.dart](app/lib/ui/update/update_sheet.dart)
- [app/lib/update/delta.dart](app/lib/update/delta.dart)
- [app/lib/update/downloader.dart](app/lib/update/downloader.dart)
- [app/lib/update/installer.dart](app/lib/update/installer.dart)
- [app/lib/update/release.dart](app/lib/update/release.dart)
- [app/test/update/delta_test.dart](app/test/update/delta_test.dart)
- [app/test/update/downloader_test.dart](app/test/update/downloader_test.dart)
- [app/test/update/release_test.dart](app/test/update/release_test.dart)
- [app/test/update/support.dart](app/test/update/support.dart)
- [app/test/update/update_delta_test.dart](app/test/update/update_delta_test.dart)
- [app/test/update/update_golden_test.dart](app/test/update/update_golden_test.dart)
- [app/test/update/update_install_message_test.dart](app/test/update/update_install_message_test.dart)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of the DSH Go in-app update client. The subsystem handles release discovery, multi-mirror configuration, beta channel token management, resumable chunked downloads, `DSHDLT01` binary delta patch reconstruction, native Android `PackageInstaller` session management, and the `UpdateSheet` user interface (`app/lib/ui/update/update_sheet.dart` [app/lib/ui/update/update_sheet.dart:1-25]()).

---

## 1. Release Metadata and Manifest Parsing
Update metadata is acquired either through the GitHub Releases API (`releases/latest`) or via self-hosted JSON update manifests (`update.json`). The core domain models are defined in `app/lib/update/release.dart` [app/lib/update/release.dart:1-181]() and configured via `app/lib/update/update_config.dart` [app/lib/update/update_config.dart:1-50]().

The APK distribution relies on the Gradle `abi` dimension, represented by the `ApkFlavor` enum (`arm64-v8a` and `x86_64`) [app/lib/update/release.dart:5-23](). Asset names follow a strict naming convention omitting build numbers to avoid symbol corruption in asset paths: `dsh-go-{version}-{flavor}.apk` [app/lib/update/release.dart:25-27]().

```
┌────────────────────────────────────────────────────────┐
│ Update Source (GitHub Releases / update.json manifest) │
└───────────────────────────┬────────────────────────────┘
                            │ parses payload
                            ▼
┌────────────────────────────────────────────────────────┐
│ parseGithubRelease() / parseUpdateManifest()           │
│ [app/lib/update/release.dart:194-320]()                │
└───────────────────────────┬────────────────────────────┘
                            │ builds
                            ▼
┌────────────────────────────────────────────────────────┐
│ ReleaseInfo model [app/lib/update/release.dart:101-181]│
├──────────────────────────┬─────────────────────────────┤
│ • version: AppVersion    │ • apks: Map<ApkFlavor, ...> │
│ • tag: String            │ • patches: Map<Flavor, List>│
└──────────────────────────┴─────────────────────────────┘
```

Sources: `app/lib/update/release.dart:1-181()`, `app/lib/update/update_config.dart:1-50()`

---

## 2. Check Throttling and Update State Architecture
Automatic update checks are governed by time-based constraints implemented in `app/lib/state/update_state.dart` [app/lib/state/update_state.dart:44-53](). The function `isAutoCheckDue()` ensures checks run at most once every 24 hours after a successful check, and throttles retry attempts to every 4 hours following network failures.

The application update state machine transitions through distinct phases defined in `UpdateCheckPhase` and `UpdateTaskPhase` [app/lib/state/update_state.dart:57-59]():
- **Check Phases**: `idle`, `checking`, `upToDate`, `available`, `unavailable` [app/lib/state/update_state.dart:57]().
- **Task Phases**: `idle`, `downloading`, `verifying`, `ready`, `needsPermission`, `installing`, `failed` [app/lib/state/update_state.dart:59]().

```
Diagram 1: End-to-End Update & Installation State Machine

[AppUpdateController.check] ──► [UpdateCheckPhase.available]
                                           │
                                           ▼
                               [UpdateSheet / startDownload()]
                                           │
                                           ▼
                               [UpdateTaskPhase.downloading]
                                           │
                                           ▼
                               [UpdateTaskPhase.verifying]
                                           │
                                           ▼
                               [UpdateTaskPhase.ready]
                                           │
                                           ▼
                       [ApkInstaller.install() / ApkInstaller.kt]
```

Sources: `app/lib/state/update_state.dart:1-191()`

---

## 3. Downloader and Mirror Fallback System
The download subsystem (`app/lib/update/downloader.dart` [app/lib/update/downloader.dart:1-100]()) coordinates fetching large APK binaries or delta patches over HTTP. It integrates with network abstractions (`IoUpdateHttp` in `app/lib/update/update_http.dart` [app/lib/update/update_http.dart:1-80]()) supporting HTTP `Range` headers for resumable downloads. 

When official GitHub download endpoints experience connectivity issues or latency, the downloader iterates through configured mirror endpoints (e.g., `ghfast.top`) specified in `updateSourcesProvider` [app/lib/state/update_state.dart:27](). Downloaded files are stored in the application's temporary cache directory (`getTemporaryDirectory()/updates`) [app/lib/state/update_state.dart:34-37]() so the system can safely reclaim storage if necessary.

Sources: `app/lib/update/downloader.dart:1-100()`, `app/lib/update/update_http.dart:1-80()`, `app/lib/state/update_state.dart:27-37()`

---

## 4. Delta Patch Reconstruction (`DSHDLT01`)
To minimize bandwidth usage, the client supports binary delta updates via the custom `DSHDLT01` protocol (`app/lib/update/delta.dart` [app/lib/update/delta.dart:1-188]()). Instead of downloading a full APK, a patch file constructs the target APK from the currently installed `base.apk`.

### Protocol Layout
The patch file format is big-endian and structured as follows:
- **Header**: Magic bytes `"DSHDLT01"` (8 bytes) · Base APK SHA-256 digest (32 bytes) · Target APK SHA-256 digest (32 bytes) · Target file length (`u64`, 8 bytes) [app/lib/update/delta.dart:8-16]().
- **Operations**:
  - `0x01 COPY`: Base offset (`u64`) · Length (`u64`) — copies bytes directly from the installed base APK [app/lib/update/delta.dart:13]().
  - `0x02 DATA`: Length (`u64`) · Literal bytes — embeds new bytes directly into the stream [app/lib/update/delta.dart:14]().
  - `0x00 END`: Terminates parsing [app/lib/update/delta.dart:15]().

```
Diagram 2: Delta Reconstruction Pipeline in delta.dart

[File: base.apk] ─────┐
                      ▼
[File: p.dshdlt] ──► [DeltaPatch.apply()] ──► [Isolate.run()] ──► [File: out.apk]
                      ▲
[Buffered 64KiB] ─────┘
```

### Execution & Safety Checks
`DeltaPatch.apply()` reads the base APK and patch file through 64 KiB buffers, hashing output bytes on-the-fly to guarantee constant memory usage regardless of APK size [app/lib/update/delta.dart:18-20](). To prevent corruption or mismatched base states, the implementation aborts and deletes output files if:
- The base APK SHA-256 does not match the patch header specification [app/lib/update/delta.dart:71]().
- Reconstructed output length or target SHA-256 fails validation [app/lib/update/delta.dart:90-92]().
- Operation offsets exceed base or target bounds [app/lib/update/delta.dart:100]().

Heavy file reading and binary patching are offloaded from the UI isolate using Flutter's `Isolate.run()` wrapper (`applyDeltaPatch`) [app/lib/update/delta.dart:168-188]().

Sources: `app/lib/update/delta.dart:1-189()`, `app/test/update/delta_test.dart:1-124()`

---

## 5. Native Android Installation (`ApkInstaller`)
Once an APK (or successfully reconstructed delta output) is verified via SHA-256 checksum matching, installation is handed off to the native Android layer via `UpdateInstaller` (`app/lib/update/installer.dart` [app/lib/update/installer.dart:126-140]()) and implemented in Kotlin (`ApkInstaller.kt` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:23-238]()).

### PackageInstaller Session API
The app avoids using legacy `FileProvider` and `content://` intents for self-updates, instead leveraging the modern `PackageInstaller` session API [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:17-22]():
1. A full install session is created via `PackageInstaller.SessionParams(MODE_FULL_INSTALL)` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:87-92]().
2. The APK binary stream is written into the session using `session.openWrite("base.apk", 0, apk.length())` and committed with `fsync()` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:99-104]().
3. A dynamic `BroadcastReceiver` listens for session status intents (`UPDATE_INSTALL_STATUS.<sessionId>`) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:106]().
4. When the system requests user confirmation (`STATUS_PENDING_USER_ACTION`), the package manager intent prompts the user with the standard installation sheet [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:131-133]().
5. Upon successful installation, the system automatically replaces the running application process [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:17-22]().

Sources: `app/lib/update/installer.dart:1-169()`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:1-239()`

---

## 6. Update Sheet UI and Error Handling
The presentation layer is anchored by `UpdateSheet` in `app/lib/ui/update/update_sheet.dart` [app/lib/ui/update/update_sheet.dart:91-498](). It displays version comparisons, size metrics, release notes formatted via `MarkdownBody`, and interactive action triggers ("Update Now", "Skip this version", "Download in background") [app/lib/l10n/parts/update_en.arb:67-74]().

### Error Mapping and Problem Resolution
When downloads or installations fail, problem codes (`UpdateProblem`) are translated into human-readable titles and messages via `describeUpdateProblem()` [app/lib/ui/update/update_sheet.dart:50-70](). Common handled failure modes include:
- `UpdateProblem.network`: Connection interruptions with resume support prompts [app/lib/l10n/parts/update_en.arb:16-17]().
- `UpdateProblem.checksum`: SHA-256 verification mismatch (triggers automatic file deletion) [app/lib/l10n/parts/update_en.arb:20-21]().
- `UpdateProblem.signature`: Key mismatch errors requiring manual uninstallation of test builds [app/lib/l10n/parts/update_en.arb:34-35]().
- `UpdateProblem.permissionUnavailable`: Directs users to enable "Install unknown apps" permission settings (`ACTION_MANAGE_UNKNOWN_APP_SOURCES`) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/update/ApkInstaller.kt:49-50](), [app/lib/l10n/parts/update_en.arb:28-29]().

Sources: `app/lib/ui/update/update_sheet.dart:1-499()`, `app/lib/l10n/parts/update_en.arb:1-81()`, `app/lib/l10n/parts/update_zh.arb:1-155()`

---

# Page: Share Worker Service

# Share Worker Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/share_code/conversation_redact.dart](app/lib/share_code/conversation_redact.dart)
- [app/test/share_code/conversation_authorization_test.dart](app/test/share_code/conversation_authorization_test.dart)
- [services/share-worker/.gitignore](services/share-worker/.gitignore)
- [services/share-worker/scripts/beta-keys.sh](services/share-worker/scripts/beta-keys.sh)
- [services/share-worker/scripts/build-site.mjs](services/share-worker/scripts/build-site.mjs)
- [services/share-worker/scripts/cloudflare.sh](services/share-worker/scripts/cloudflare.sh)
- [services/share-worker/scripts/provision.sh](services/share-worker/scripts/provision.sh)
- [services/share-worker/scripts/publish-release.sh](services/share-worker/scripts/publish-release.sh)
- [services/share-worker/scripts/publish-smoke.mjs](services/share-worker/scripts/publish-smoke.mjs)
- [services/share-worker/scripts/smoke.mjs](services/share-worker/scripts/smoke.mjs)
- [services/share-worker/scripts/stats.sh](services/share-worker/scripts/stats.sh)
- [services/share-worker/src/beta.ts](services/share-worker/src/beta.ts)
- [services/share-worker/src/download.ts](services/share-worker/src/download.ts)
- [services/share-worker/src/env.ts](services/share-worker/src/env.ts)
- [services/share-worker/src/index.ts](services/share-worker/src/index.ts)
- [services/share-worker/src/market.ts](services/share-worker/src/market.ts)
- [services/share-worker/src/site.ts](services/share-worker/src/site.ts)
- [services/share-worker/test/beta.test.ts](services/share-worker/test/beta.test.ts)
- [services/share-worker/test/download.test.ts](services/share-worker/test/download.test.ts)
- [services/share-worker/test/fakes.ts](services/share-worker/test/fakes.ts)
- [services/share-worker/test/market.test.ts](services/share-worker/test/market.test.ts)
- [services/share-worker/test/stats-script.test.ts](services/share-worker/test/stats-script.test.ts)
- [services/share-worker/test/stats.test.ts](services/share-worker/test/stats.test.ts)
- [services/share-worker/test/worker.test.ts](services/share-worker/test/worker.test.ts)
- [services/share-worker/wrangler.jsonc](services/share-worker/wrangler.jsonc)
- [site/home/dist/index.html](site/home/dist/index.html)
- [site/home/dist/refinements.css](site/home/dist/refinements.css)

</details>



## Purpose and Scope

The Share Worker Service (`services/share-worker`) is a Cloudflare Worker implementation designed to support the DSH Go ecosystem. It manages hosted encrypted conversation sharing (`/api/v1/c`), private beta distribution (`/beta`), public downloads (`/download`), the official plugin market (`/market`), anonymous usage and telemetry reporting (`/api/usage/v1`), and repository star tracking (`/api/github/stars`). It operates via a combination of Cloudflare Workers, R2 object storage buckets (`dshgo-share`, `dshgo-dl`), KV namespaces (`QUOTA`), Durable Objects (`BetaGuard`, `StatsSalt`), and Analytics Engine datasets.

Sources:
- `services/share-worker/wrangler.jsonc:1-94`
- `services/share-worker/src/env.ts:1-50`
- `services/share-worker/src/index.ts:1-90`

---

## Architecture and Routing Engine

The Worker entry point handles HTTP dispatch and cron triggers [services/share-worker/src/index.ts:78-90] via `fetch()` and `scheduled()`. The routing layer (`route()` in `services/share-worker/src/index.ts:46-76`) intercepts incoming requests and splits traffic between API routes, static site assets, beta guards, and market indices.

```mermaid
graph TD
    Client["Client Request"] --> Worker["index.ts:fetch()"]
    Worker --> RouteDecision{"Path Match"}
    RouteDecision -- "/api/v1/c" --> API["api.ts:upload() / fetchBlob() / remove()"]
    RouteDecision -- "/api/usage/v1" --> Usage["usage.ts:usage()"]
    RouteDecision -- "/market/*" --> Market["market.ts:market()"]
    RouteDecision -- "/beta/*" --> Beta["beta.ts:beta()"]
    RouteDecision -- "/download/*" --> Download["download.ts:download()"]
    RouteDecision -- "/c/:id" --> Viewer["site.ts:viewer()"]
    RouteDecision -- "Static Assets" --> Assets["ASSETS.fetch()"]

    sub: "Code Entity Space"
    classDef code font-family:monospace;
    class Worker,API,Usage,Market,Beta,Download,Viewer code
```
*Figure 1: Request routing architecture bridging natural language ingress to `src/` handler modules.*

Sources:
- `services/share-worker/src/index.ts:46-90`
- `services/share-worker/src/env.ts:1-50`

---

## Encrypted Conversation Sharing and Storage

The core sharing mechanism stores client-encrypted conversation blobs (`DSG1` format header validation) in R2 storage under specific retention tiers (`7d`, `30d`, `forever`). 

### ID Generation and Tiering
Identifiers are generated via `newId()` in `services/share-worker/src/ids.ts`, encoding the retention tier in the first character across a custom alphabet (`ALPHABET`). Objects are saved into R2 using prefixes derived from `objectKey()` [services/share-worker/test/worker.test.ts:37-71].

```mermaid
graph LR
    Post["POST /api/v1/c?ttl=30d"] --> Validate["api.ts:upload()"]
    Validate --> CheckDSG1["DSG1 Header Check"]
    CheckDSG1 --> GenID["ids.ts:newId()"]
    GenID --> StoreR2["BUCKET.put()"]
    StoreR2 --> ReturnJSON["JSON Response {id, deleteToken, expiresAt}"]

    sub: "Code Entity Space"
    classDef code font-family:monospace;
    class Validate,CheckDSG1,GenID,StoreR2,ReturnJSON code
```
*Figure 2: Conversation upload pipeline and storage allocation flow.*

Sources:
- `services/share-worker/src/index.ts:54-63`
- `services/share-worker/test/worker.test.ts:37-122`

---

## Beta and Download Distribution Pipelines

The service controls software distribution through two mechanisms: `DOWNLOAD_ACCESS=key` (requiring access keys validated via KV and `BetaGuard` Durable Objects) and `DOWNLOAD_ACCESS=public` (direct access via `/download`) [services/share-worker/src/env.ts:26-35].

| Route Path | Handler Module | Authorization Mechanism | Purpose |
| :--- | :--- | :--- | :--- |
| `/beta/*` | `src/beta.ts` | Access Key / Channel Token (`Bearer`) | Prerelease channel builds |
| `/download/*` | `src/download.ts` | Public (when `DOWNLOAD_ACCESS=public`) | Public release distribution |
| `/api/v1/c/*` | `src/api.ts` | Delete Token / Admin Key | Conversation sharing CRUD |

Sources:
- `services/share-worker/src/env.ts:26-35`
- `services/share-worker/src/index.ts:67-69`
- `services/share-worker/test/download.test.ts:143-156`

---

## Analytics and Usage Telemetry

The service records telemetry events using Cloudflare Analytics Engine datasets (`dshgo_downloads`, `dshgo_checks`, `dshgo_usage`) without logging raw client IP addresses [services/share-worker/wrangler.jsonc:66-70]. The script `services/share-worker/scripts/stats.sh` queries the Analytics Engine SQL API to aggregate daily active installs, retention metrics, and feature distribution [services/share-worker/scripts/stats.sh:53-71].

Sources:
- `services/share-worker/wrangler.jsonc:66-70`
- `services/share-worker/scripts/stats.sh:1-93`

---

## Provisioning and Deployment Automation

Provisioning scripts configure R2 buckets, KV namespaces, and custom domains [services/share-worker/scripts/provision.sh:1-16]. The script `services/share-worker/scripts/publish-release.sh` handles multi-route build distribution (R2, public DL bucket, China OSS/COS buckets, and GitHub releases) with checksum verification [services/share-worker/scripts/publish-release.sh:1-63].

Sources:
- `services/share-worker/scripts/provision.sh:1-54`
- `services/share-worker/scripts/publish-release.sh:1-63`
- `services/share-worker/scripts/cloudflare.sh:1-60`

---

# Page: Documentation, Testing and Infra

# Documentation, Testing and Infra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt)
- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [docs/guide/en/11-faq.md](docs/guide/en/11-faq.md)
- [docs/guide/zh/11-faq.md](docs/guide/zh/11-faq.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)

</details>



## Purpose and Scope

This page provides a high-level parent overview of the documentation pipelines, testing frameworks, release engineering scripts, and infrastructure configurations that support the `dsh-Go` ecosystem [docs/guide/README.md:1-34] [runtime/build-runtime.sh:1-30]. The repository maintains a comprehensive bilingual user guide, extensive test suites across Flutter, Kotlin, and Node.js environments, and community/infrastructure tooling. 

For granular technical specifications, refer to the child pages:
- [User Guides and In-App Skills](#8.1)
- [Testing Strategy](#8.2)
- [Infra and Community](#8.3)

```mermaid
graph TD
  subgraph "Documentation Space"
    A["User Guides & FAQ\ndocs/guide/"] --> B["In-App Skill Mirrors\napp/assets/skills/dsh-go-guide/"]
    C["Release Changelog\ndocs/changelog.md"] --> A
  end

  subgraph "Testing & Validation Space"
    D["Flutter Widget & Golden Tests\napp/test/"] --> E["Kotlin Unit Tests\nio.github.ccch1mneyyy.dsh_app.phone.a11y.FoldClockTest"]
    F["Runtime Node & Build Tests\nruntime/build-runtime.sh"] --> D
  end

  subgraph "Infrastructure Space"
    G["Forum & Containers\ninfra/forum/"] --> H["Static Site Publishing\nsite/"]
    I["Release Workflows\n.github/workflows/"] --> G
  end

  A -.->|Mirrored via sync script| B
  E -.->|Validates state machine| D
  F -.->|Builds ABI assets| E
  
  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [docs/guide/README.md:1-34] [app/assets/skills/dsh-go-guide/README.md:1-34] [docs/changelog.md:1-56] [runtime/build-runtime.sh:1-30] [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-30]*

---

## 8.1 User Guides and In-App Skills

The `docs/` directory houses the official user manuals, troubleshooting guides, and version changelogs in both Simplified Chinese (`zh/`) and English (`en/`) [docs/guide/README.md:1-34]. These documents mirror directly into the application assets under `app/assets/skills/dsh-go-guide/` via synchronization tooling (`tool/guide_sync.py`), allowing embedded agents to consult the manual dynamically.

- **Guide Structure**: Covers core chat mechanics, model switching, engine host configurations, phone control accessibility permissions, and plugin management [docs/guide/README.md:5-18].
- **Changelog & Release Notes**: Maintained in `docs/changelog.md` to track feature deprecations, platform updates (e.g., Android 17 compatibility notes), and bug fixes [docs/changelog.md:1-56].
- **Troubleshooting FAQ**: Comprehensive diagnostics procedures for connectivity failures, background process termination, and runtime recovery [docs/guide/zh/11-faq.md:1-76].

For details, see [User Guides and In-App Skills](#8.1).
*Sources: [docs/guide/README.md:1-34] [app/assets/skills/dsh-go-guide/README.md:1-34] [docs/changelog.md:1-56] [docs/guide/zh/11-faq.md:1-76]*

---

## 8.2 Testing Strategy

The repository implements a multi-tier testing strategy spanning the Flutter client, Android native layer, Linux runtime environment, and Cloudflare Worker services.

```mermaid
graph TD
  subgraph "Test Execution Tiers"
    T1["Flutter Widget & Golden Tests\napp/test/"] --> T2["Kotlin Unit Tests\nio.github.ccch1mneyyy.dsh_app.phone.a11y.FoldClockTest"]
    T2 --> T3["Runtime Node & Guard Tests\nruntime/tests/run-guard-tests.sh"]
    T3 --> T4["Cloudflare Worker Vitest\nservices/worker/"]
  end
  
  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-30] [runtime/build-runtime.sh:1-16]*

- **Flutter Layer (`app/test`)**: Validates widget rendering, state management flows via `flutter_riverpod`, and visual regressions using golden image comparisons.
- **Android Native Layer (`app/android/app/src/test`)**: Exercises critical state machines such as accessibility overlays, gesture bounds, and the `FoldClock` timer logic [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-40].
- **Linux Runtime & Bridge (`runtime/tests`)**: Verifies proot process isolation, binary patch integrity, and bridge plugin communication routes [runtime/build-runtime.sh:1-16].
- **Worker & Service Layer (`services/`)**: Utilizes Vitest suites for validating Cloudflare Worker routing, encryption schemas, and sharing endpoints.

For details, see [Testing Strategy](#8.2).
*Sources: [app/pubspec.yaml:87-90] [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-40] [runtime/build-runtime.sh:1-16]*

---

## 8.3 Infra and Community

Infrastructure configurations, container setups, and publishing workflows are managed under the `infra/`, `site/`, and `.github/` directories.

- **Forum Infrastructure (`infra/forum/`)**: Docker and container definitions providing a community discussion forum themed to match the application aesthetic.
- **Site Publishing (`site/`)**: Static documentation and landing page builds hosted via Cloudflare Pages.
- **CI/CD Workflows (`.github/workflows/`)**: Automated build checks, APK distribution asset generation, static analysis, and agent review skill pipelines.

For details, see [Infra and Community](#8.3).
*Sources: [runtime/build-runtime.sh:1-30] [app/pubspec.yaml:1-25]*

---

# Page: User Guides and In-App Skills

# User Guides and In-App Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt)
- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/assets/skills/dsh-go-guide/en-04-phone-control.md](app/assets/skills/dsh-go-guide/en-04-phone-control.md)
- [app/assets/skills/dsh-go-guide/en-11-faq.md](app/assets/skills/dsh-go-guide/en-11-faq.md)
- [app/assets/skills/dsh-go-guide/zh-04-phone-control.md](app/assets/skills/dsh-go-guide/zh-04-phone-control.md)
- [app/assets/skills/dsh-go-guide/zh-11-faq.md](app/assets/skills/dsh-go-guide/zh-11-faq.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [app/tool/guide_sync.py](app/tool/guide_sync.py)
- [app/tool/l10n_merge.py](app/tool/l10n_merge.py)
- [app/tool/test_console_encoding.py](app/tool/test_console_encoding.py)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [docs/guide/en/04-phone-control.md](docs/guide/en/04-phone-control.md)
- [docs/guide/en/11-faq.md](docs/guide/en/11-faq.md)
- [docs/guide/zh/04-phone-control.md](docs/guide/zh/04-phone-control.md)
- [docs/guide/zh/11-faq.md](docs/guide/zh/11-faq.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)

</details>



This wiki page details the architecture, file organization, validation tooling, and release integration for DSH Go user guides and in-app skills. It covers the dual-language documentation structure under `docs/guide/`, the synchronization mechanism with on-device skills (`app/assets/skills/dsh-go-guide/`), and the static analysis pipeline enforced by `app/tool/guide_sync.py`.

---

## Guide Structure and Dual-Language Layout (`docs/guide/`)

The DSH Go user documentation is maintained in parallel Chinese (`zh/`) and English (`en/`) editions [docs/guide/README.md:1-33](). The central entry point is `docs/guide/README.md`, which specifies the active version tag (matching `app/pubspec.yaml`) and lists all thematic chapters [docs/guide/README.md:1-33](). 

Each chapter uses navigation annotations (`<!-- nav: ... -->`) followed by UI code spans that map human-readable instructions directly to Flutter localization keys and application routes [app/tool/guide_sync.py:14-22]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["GuideMarkdownFiles"] -->| "Chapters" | B["DocsGuideREADME"]
        C["PhoneControlGuide"] -->| "Navigation" | D["NavAnnotations"]
    end

    subgraph "Code_Entity_Space"
        E["app/lib/links/page_links.dart"] -->| "CatalogLinks" | F["PageLinksCatalog"]
        G["app/lib/ui/settings/index/spots.dart"] -->| "SettingsIndex" | H["SettingsSpots"]
        I["app/lib/l10n/parts/"] -->| "ARBFiles" | J["LocalizationLabels"]
    end

    D -->| "ValidatesAgainst" | F
    D -->| "ValidatesAgainst" | H
    D -->| "ReferencesKeys" | J

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Bridging Natural Language Space (User Guides) to Code Entity Space (App Routes and ARB Keys).*

**Sources:** `docs/guide/README.md`, `app/tool/guide_sync.py`, `app/pubspec.yaml`

---

## In-App Skill Mirroring (`app/assets/skills/dsh-go-guide/`)

User guides are not just static documentation; they are bundled into the application as an operational skill (`dsh-go-guide`) [app/tool/guide_sync.py:7-10](). 

- **Asset Registration**: The skill files reside flatly under `app/assets/skills/dsh-go-guide/` and are declared as Flutter assets in `app/pubspec.yaml` [app/pubspec.yaml:148-150]() alongside other agent skills (`dsh-go-ui`, `dsh-go-plugin`, `dsh-go-support`).
- **Engine Deployment**: At runtime, the application installs the skill into the local on-device engine (`lib/ui_config/ui_skill.dart`), allowing the local harness to reference user documentation, FAQs, and operational procedures directly [app/tool/guide_sync.py:7-10]().
- **Manifest Mapping**: A `manifest.json` file in the skill directory maps each flat file back to its hierarchical source structure [app/tool/guide_sync.py:7-10]().

**Sources:** `app/pubspec.yaml`, `app/tool/guide_sync.py`

---

## Validation and Synchronization Tooling (`app/tool/guide_sync.py`)

To prevent drift between the user guide and the Flutter client implementation, DSH Go provides a static validation script, `app/tool/guide_sync.py` [app/tool/guide_sync.py:1-271](). This tool checks guide markdown files against application source code before building the in-app skill package [app/tool/guide_sync.py:4-6]().

### Validation Rules and Checks

1. **Version Synchrony**: The header of `README.md` must match the version name defined in `app/pubspec.yaml` (excluding build suffixes) [app/tool/guide_sync.py:12-13]().
2. **Navigation Annotations**: Every `<!-- nav: key1,key2 -->` comment must be immediately followed by a code span `A › B › C` representing valid localized labels retrieved from ARB parts (`app/lib/l10n/parts/*_<locale>.arb`) [app/tool/guide_sync.py:14-16]() or Android string resources [app/tool/guide_sync.py:58-65]().
3. **UI Code Spans and Bold Text**: Bold text elements (`**UI Label**`) are strictly validated against active locale UI labels [app/tool/guide_sync.py:17-18]().
4. **Link Integrity**: Relative links and scheme links (`dshgo://open/<id>`) are verified against registered page IDs in `page_links.dart` and settings index spots (`app/lib/ui/settings/index/spots.dart`) [app/tool/guide_sync.py:18-21]().
5. **Terminology Guardrails**: The tool enforces stylistic rules, such as prohibiting banned vocabulary (`BANNED` dictionary checks for terms like `会话` or `实验` in Chinese chapters) [app/tool/guide_sync.py:22-23]().

```mermaid
graph TD
    subgraph "Execution_Pipeline"
        A["app/tool/guide_sync.py"] -->| "ReadPubspec" | B["app/pubspec.yaml"]
        A -->| "ReadArb" | C["app/lib/l10n/parts/"]
        A -->| "ReadPageIds" | D["app/lib/links/page_links.dart"]
        A -->| "ReadSpots" | E["app/lib/ui/settings/index/spots.dart"]
        
        F["docs/guide/"] -->| "InputFiles" | A
        A -->| "ValidateRules" | G{"ErrorsFound?"}
        G -->| "Yes" | H["ExitCode1AndStderr"]
        G -->| "No" | I["WriteAppAssetsSkillsDshGoGuide"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data flow and validation sequence of `guide_sync.py` ensuring consistency between documentation and codebase entities.*

**Sources:** `app/tool/guide_sync.py`, `app/pubspec.yaml`, `app/tool/test_console_encoding.py`

---

## FAQ, Changelog, and Release Synchrony

- **FAQ Chapters**: Comprehensive troubleshooting and frequently asked questions are maintained under `docs/guide/zh/11-faq.md` and `docs/guide/en/11-faq.md` [docs/guide/README.md:17,32](). They cover connectivity issues, background execution constraints, engine start behaviors, and privacy/data handling.
- **Changelog Management**: Version updates are documented in `docs/changelog.md`, adhering to a bilingual format (Chinese first, followed by English) [docs/changelog.md:1-5](). Release scripts automatically extract the relevant release notes body during packaging [docs/changelog.md:3-4]().

**Sources:** `docs/guide/README.md`, `docs/changelog.md`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/l10n/parts/state_en.arb](app/lib/l10n/parts/state_en.arb)
- [app/lib/l10n/parts/state_zh.arb](app/lib/l10n/parts/state_zh.arb)
- [app/lib/state/attachments.dart](app/lib/state/attachments.dart)
- [app/lib/state/compose_inbox.dart](app/lib/state/compose_inbox.dart)
- [app/lib/ui/chat/chat_screen.dart](app/lib/ui/chat/chat_screen.dart)
- [app/lib/ui/shell/system_entry_host.dart](app/lib/ui/shell/system_entry_host.dart)
- [app/lib/ui/web/web_home.dart](app/lib/ui/web/web_home.dart)
- [app/test/chat/attachment_file_budget_test.dart](app/test/chat/attachment_file_budget_test.dart)
- [app/test/chat/attachment_owner_test.dart](app/test/chat/attachment_owner_test.dart)
- [app/test/chat/session_creation_scope_test.dart](app/test/chat/session_creation_scope_test.dart)
- [app/test/chat/support/harness.dart](app/test/chat/support/harness.dart)
- [app/test/drawer/drawer_geometry_test.dart](app/test/drawer/drawer_geometry_test.dart)
- [app/test/landscape/goldens/phone_drawer_light.png](app/test/landscape/goldens/phone_drawer_light.png)
- [app/test/performance/performance_golden_test.dart](app/test/performance/performance_golden_test.dart)
- [app/test/performance/performance_ui_test.dart](app/test/performance/performance_ui_test.dart)
- [app/test/performance/support.dart](app/test/performance/support.dart)
- [app/test/remote/ssh_key_callback_lifetime_test.dart](app/test/remote/ssh_key_callback_lifetime_test.dart)
- [app/test/system_entry/launcher_icon_geometry_test.dart](app/test/system_entry/launcher_icon_geometry_test.dart)
- [runtime/patches/zzz-title-cache-refresh.diff](runtime/patches/zzz-title-cache-refresh.diff)
- [runtime/tests/run-guard-tests.sh](runtime/tests/run-guard-tests.sh)
- [runtime/tests/title-cache-regression.mjs](runtime/tests/title-cache-regression.mjs)
- [runtime/tests/title-cache-scale.mjs](runtime/tests/title-cache-scale.mjs)
- [runtime/tests/title-cache-stat-regression.mjs](runtime/tests/title-cache-stat-regression.mjs)

</details>



## Purpose and Scope
This page details the multi-tier testing architecture of DSH Go, covering Flutter widget and golden test layouts under `app/test/`, Kotlin native unit tests, Linux runtime Node.js test suites under `runtime/tests/`, Cloudflare worker validation, and the harnesses and fakes used to isolate components.

---

## 1. Flutter Test Architecture and Directory Layout (`app/test`)
The Flutter client codebase organizes its verification suite under `app/test/`, dividing tests into chat interactions, state container behaviors, system entry integration, golden layout checks, and remote host handling. 

Test execution relies on specialized harnesses that configure a `ProviderScope` with predetermined overrides, localized contexts, and mocked device metrics (such as viewport size and pixel density). For example, `usePhoneView` sets up a standardized mobile viewport (`390x844` logical pixels at a DPR of 2) for widget tests [app/test/chat/support/harness.dart:39-45]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    TS["Test Suite Root app/test/"] --> Chat["app/test/chat/"]
    TS --> Remote["app/test/remote/"]
    TS --> Shell["app/test/system_entry/"]
    
    Chat --> H["harness.dart: testApp() & FakeChatController"]
    Chat --> ABB["attachment_file_budget_test.dart"]
    Remote --> SKL["ssh_key_callback_lifetime_test.dart"]
    
    H --> DS["ProviderScope Overrides"]
    ABB --> DP["DeviceAttachmentPicker"]
    SKL --> SS["MemorySecretStore"]
```
*Diagram 1: Flutter test suite architecture mapping test directories to their primary harness and mock components.*

**Sources:**
- `app/test/chat/support/harness.dart:39-63` [app/test/chat/support/harness.dart:39-63]()
- `app/test/chat/attachment_file_budget_test.dart:88-102` [app/test/chat/attachment_file_budget_test.dart:88-102]()
- `app/test/remote/ssh_key_callback_lifetime_test.dart:47-74` [app/test/remote/ssh_key_callback_lifetime_test.dart:47-74]()

---

## 2. Test Harnesses, Fakes, and Mocks
To test complex asynchronous workflows—such as streaming chat responses, attachment byte limits, and session creation states—the test suite substitutes real system services with specialized fakes and harnesses.

### Chat and Session Fakes
* `FakeChatController`: Extends `ChatController` to serve a fixed `ChatState` while recording prompts, attachments, steer commands, withdrawals, and approvals [app/test/chat/support/harness.dart:109-199]().
* `AttachmentPicker` Fakes: Implementations such as `_PendingPicker` allow controlled injection of file picker results, simulating delayed reads, format exceptions, and large file streaming behavior without touching host platform channels [app/test/remote/ssh_key_callback_lifetime_test.dart:23-39](), [app/test/chat/attachment_owner_test.dart:29-48]().
* Network and RPC Carriers: `FakeRpcCarrier` and `_HistoryCarrier` simulate multiplexed wire protocols (`DshMuxLink`), testing reconnection caps and frame handlers without requiring a live runtime backend [app/test/chat/attachment_owner_test.dart:52-90]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    FC["ChatController"] --> FCC["FakeChatController app/test/chat/support/harness.dart"]
    AP["AttachmentPicker"] --> PP["_PendingPicker ssh_key_callback_lifetime_test.dart"]
    RC["DshCarrier"] --> FRC["FakeRpcCarrier attachment_owner_test.dart"]
    
    FCC --> REC["Records sent[], sentAttachments[], steered[]"]
    PP --> COM["Completer<List<DraftAttachment>> result"]
    FRC --> MUX["Simulated DshMuxLink Handshake"]
```
*Diagram 2: Relationship between production controller/picker interfaces and their corresponding test fakes.*

**Sources:**
- `app/test/chat/support/harness.dart:109-199` [app/test/chat/support/harness.dart:109-199]()
- `app/test/remote/ssh_key_callback_lifetime_test.dart:23-39` [app/test/remote/ssh_key_callback_lifetime_test.dart:23-39]()
- `app/test/chat/attachment_owner_test.dart:29-90` [app/test/chat/attachment_owner_test.dart:29-90]()

---

## 3. Golden and Widget Test Implementation
Widget and integration tests under `app/test/` validate UI rendering, gesture handling, and component lifetimes under edge conditions. 

### Callback Lifetime and Disposal Safety
Widget tests explicitly verify that asynchronous callbacks completing *after* a widget is unmounted (such as clipboard reads or file picker futures during page transitions) do not trigger state mutations or leaked snackbars. For example, `ssh_key_callback_lifetime_test.dart` ensures that resolving a clipboard completer after disposing of `SshHostFormPage` safely ignores the result without throwing framework exceptions [app/test/remote/ssh_key_callback_lifetime_test.dart:99-109]().

### Attachment Budget and Stream Tests
Stream-based attachments enforce rigid byte limits (`maxFileBytes`, `maxMessageBytes`) to prevent out-of-memory errors on mobile devices [app/lib/state/attachments.dart:47-64](). The test suite validates chunked streaming limits through custom file stream mock fixtures [app/test/chat/attachment_file_budget_test.dart:23-63](). These tests assert that:
* Oversized files are rejected based on metadata headers before streams open [app/test/chat/attachment_file_budget_test.dart:124-134]().
* Unknown or stale file lengths still trigger immediate stream aborts once an accumulated chunk exceeds `maxFileBytes` [app/test/chat/attachment_file_budget_test.dart:136-147]().
* Multi-file selections halt processing the moment cumulative sizes breach `maxMessageBytes` [app/test/chat/attachment_file_budget_test.dart:158-168]().

**Sources:**
- `app/test/remote/ssh_key_callback_lifetime_test.dart:99-163` [app/test/remote/ssh_key_callback_lifetime_test.dart:99-163]()
- `app/test/chat/attachment_file_budget_test.dart:23-194` [app/test/chat/attachment_file_budget_test.dart:23-194]()
- `app/lib/state/attachments.dart:47-64` [app/lib/state/attachments.dart:47-64]()

---

## 4. Runtime Node Tests, Kotlin, and Worker Suites
Beyond the Flutter client layer, DSH Go incorporates targeted test suites across its native and backend runtimes:

* **Runtime Node Tests (`runtime/tests/`)**: JavaScript/Node.js scripts validate core engine patches, title cache regressions, scale handling, and process guard behavior [runtime/tests/title-cache-regression.mjs](), [runtime/tests/run-guard-tests.sh](). These scripts execute assertions against compiled runtime build artifacts and patch diffs.
* **Android Kotlin Unit Tests**: Located under the Android native source tree, these tests verify MethodChannel bindings, accessibility drivers (`MainScreenDriver`), and privilege escalation flows (Shizuku/Root starters).
* **Worker Vitest**: Cloudflare worker services and share distribution endpoints utilize Vitest configurations to verify conversation encryption sharing, route parsing, and static site generation integrity.

**Sources:**
- `runtime/tests/title-cache-regression.mjs` [runtime/tests/title-cache-regression.mjs]()
- `runtime/tests/run-guard-tests.sh` [runtime/tests/run-guard-tests.sh]()

---

# Page: Infra and Community

# Infra and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/audit/SKILL.md](.agents/skills/audit/SKILL.md)
- [.agents/skills/bug/SKILL.md](.agents/skills/bug/SKILL.md)
- [.agents/skills/pr/SKILL.md](.agents/skills/pr/SKILL.md)
- [.agents/skills/review/SKILL.md](.agents/skills/review/SKILL.md)
- [.agents/skills/review/references/contract-gates.md](.agents/skills/review/references/contract-gates.md)
- [.agents/skills/review/references/redlines.md](.agents/skills/review/references/redlines.md)
- [.agents/skills/review/references/report-contract.md](.agents/skills/review/references/report-contract.md)
- [.agents/skills/review/references/verification-map.md](.agents/skills/review/references/verification-map.md)
- [.agents/skills/vuln-check/SKILL.md](.agents/skills/vuln-check/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/scripts/pr-intake/allowlist.mjs](.github/scripts/pr-intake/allowlist.mjs)
- [.gitignore](.gitignore)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/assets/qr-wechat-en-dark.webp](docs/assets/qr-wechat-en-dark.webp)
- [docs/assets/qr-wechat-en-light.webp](docs/assets/qr-wechat-en-light.webp)
- [docs/assets/qr-wechat-zh-dark.webp](docs/assets/qr-wechat-zh-dark.webp)
- [docs/assets/qr-wechat-zh-light.webp](docs/assets/qr-wechat-zh-light.webp)
- [site/home/dist/site-config.js](site/home/dist/site-config.js)

</details>



## Purpose and Scope
This page details the infrastructure, publishing pipelines, repository automation, issue templates, and AI agent review frameworks that power the development and community operations of DSH Go (`https://github.com/ccch1mneyyy/dsh-Go`). It covers the site configuration for home publishing (`site/home`), GitHub issue templates (`.github/ISSUE_TEMPLATE`), and the agent review skill contracts (`.agents/skills/review/references/report-contract.md`).

---

## 1. Site Home Publishing and Configuration
The public landing page and download hub (`go.dshtui.com`) are driven by a static site configuration file that injects metadata, author details, download links, and contributor grids into the published HTML.

### Configuration Schema
The global configuration object `window.DSH_GO_CONFIG` defines all dynamic properties for the static site build.

```javascript
window.DSH_GO_CONFIG = {
  metadata: {
    title: "DSH Go · 万物皆插件，随身而行",
    description: "DSH Go，由 DSH-TUI 作者 ccchimneyyy 精心打造...",
    siteUrl: "https://go.dshtui.com/",
    shareImage: "",
    shareImageAlt: "DSH Go，万物皆插件，随身而行"
  },
  // ... author, download, repository, and contributors arrays
};
```
*Sources: [site/home/dist/site-config.js:1-54]()*

### Site Publishing Pipeline
```mermaid
graph TD
  A["SiteConfigSource (\"site/home/dist/site-config.js\")"] --> B["BuildScript (\"npm run prepare:publish\")"]
  B --> C["StaticHtmlOutput (\"site/build/\")"]
  C --> D["CloudflareWorkerHost (\"services/share-worker\")"]

  subgraph "Natural Language Space"
    A
  end

  subgraph "Code Entity Space"
    B
    C
    D
  end
```
*Sources: [site/home/dist/site-config.js:1-54](), [.gitignore:32-32]()*

---

## 2. GitHub Issue Templates and Workflows
Repository maintenance relies on structured issue templates to standardize bug reports and feature requests from the community.

### Bug Report Template
The bug report template enforces fields for versioning, device metadata, steps to reproduce, and logs.
*Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-62]()*

### Feature Request Template
The feature request template captures problem statements, proposed solutions, and device information.
*Sources: [.github/ISSUE_TEMPLATE/feature.yml:1-33]()*

### Issue Template Configuration
Global configuration for issue routing and documentation links.
```yaml
blank_issues_enabled: true
contact_links:
  - name: 先翻一眼 README
    url: https://github.com/ccch1mneyyy/dsh-Go#readme
    about: 安装、本机引擎、手机操控、远程主机这几块...
```
*Sources: [.github/ISSUE_TEMPLATE/config.yml:1-5]()*

---

## 3. Agent Review Skills and Governance
Automated agent review skills govern pull requests and code quality checks using strict reporting contracts.

### Review Report Structure
Review outputs must adhere to a standardized markdown contract containing verdicts, findings, clarification questions, validation records, and residual risk assessments.

```markdown
# Review verdict
**结论**：Request changes | Merge with conditions | No blocking findings
**模式**：Review | Deslop report | Deslop apply；**对象**：PR/branch/range/绝对路径
```
*Sources: [.agents/skills/review/references/report-contract.md:1-51]()*

### Agent Review Architecture
```mermaid
graph TD
  A["PullRequestInput (\"GitHub PR / Branch\")"] --> B["ReportContract (\"report-contract.md\")"]
  B --> C["FindingValidator (\"contract-gates.md\")"]
  C --> D["ReviewVerdictOutput (\"Request changes / Merge\")"]

  subgraph "Natural Language Space"
    A
  end

  subgraph "Code Entity Space"
    B
    C
    D
  end
```
*Sources: [.agents/skills/review/references/report-contract.md:1-36]()*

---

## 4. Infrastructure and Forum Containers
Community interaction points, such as the discussion forum (`forum.dshtui.com`) and the QQ community group, provide support channels backed by containerized deployments.
*Sources: [README.en.md:19-21](), [README.md:19-21]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhonePlugin.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhonePlugin.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGate.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGate.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicy.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicy.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/SecureSettingsGrant.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/SecureSettingsGrant.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGateTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedActionGateTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicyTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/PrivilegedPathPolicyTest.kt)
- [app/lib/l10n/app_en.arb](app/lib/l10n/app_en.arb)
- [app/lib/l10n/app_zh.arb](app/lib/l10n/app_zh.arb)
- [app/lib/l10n/gen/app_localizations.dart](app/lib/l10n/gen/app_localizations.dart)
- [app/lib/l10n/gen/app_localizations_en.dart](app/lib/l10n/gen/app_localizations_en.dart)
- [app/lib/l10n/gen/app_localizations_zh.dart](app/lib/l10n/gen/app_localizations_zh.dart)
- [app/lib/phone/phone_channel.dart](app/lib/phone/phone_channel.dart)
- [app/lib/state/phone_state.dart](app/lib/state/phone_state.dart)
- [app/test/chat/send_controller_test.dart](app/test/chat/send_controller_test.dart)
- [docs/assets/qr-wechat-en-dark.webp](docs/assets/qr-wechat-en-dark.webp)
- [docs/assets/qr-wechat-en-light.webp](docs/assets/qr-wechat-en-light.webp)
- [docs/assets/qr-wechat-zh-dark.webp](docs/assets/qr-wechat-zh-dark.webp)
- [docs/assets/qr-wechat-zh-light.webp](docs/assets/qr-wechat-zh-light.webp)
- [docs/design/delta-update.md](docs/design/delta-update.md)
- [docs/design/plugin-market.md](docs/design/plugin-market.md)
- [docs/design/privileged-paths.md](docs/design/privileged-paths.md)
- [docs/design/share-links.md](docs/design/share-links.md)
- [docs/release.md](docs/release.md)
- [services/share-worker/src/routes.ts](services/share-worker/src/routes.ts)
- [site/home/README.md](site/home/README.md)
- [site/home/dist/site-config.js](site/home/dist/site-config.js)

</details>



## Purpose and Scope
This page defines core technical terminology, architectural jargon, and domain-specific acronyms used across the DSH Go codebase. It bridges natural language descriptions with exact code entities, classes, and protocol specifications across the Flutter client (`app/`), Android native layer (`app/android/`), remote connection packages (`packages/dsh_remote`), and backend services (`services/share-worker/`).

---

## 1. Runtime and Privilege Jargon

*   **DSH (DeepSeek Harness)**: The underlying AI harness and engine environment that DSH Go interfaces with either locally or remotely [README.en.md:1-14]().
*   **proot / rootfs**: The containerized Linux user-space environment executed locally on Android without requiring device root privileges [docs/design/privileged-paths.md:1-15]().
*   **Shizuku / Sui**: Privileged API sharing mechanisms utilizing Android's Binder IPC to grant system-level permissions and execute privileged commands without a full root partition. Managed by `ShizukuStarter` in `[app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt:31-54]()`.
*   **Privileged Mode / DND (Do Not Disturb)**: The background automation state allowing autonomous screen capture, input injection, and virtual display management. Controlled via `BackgroundControl` and validated by `PrivilegedPathPolicy` `[docs/design/privileged-paths.md:1-16]()`.
*   **Safe Mode**: A fallback execution state triggered after unhandled native crashes or initialization failures, disabling vulnerable plugins and background services [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt:31-66]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL1["Shizuku / Sui Provider"]
        NL2["Privileged Mode (DND)"]
    end

    subgraph Code_Entity_Space
        CE1["ShizukuStarter app/android/.../phone/background/ShizukuStarter.kt"]
        CE2["BackgroundControl app/android/.../phone/background/BackgroundControl.kt:31-54"]
        CE3["PrivilegedPathPolicy app/android/.../phone/background/PrivilegedPathPolicy.kt"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE2 --> CE3
```
*Sources: `docs/design/privileged-paths.md:1-16()`, `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/background/BackgroundControl.kt:31-66()`*

---

## 2. Chat, Messaging and Intake Jargon

*   **DraftAttachment**: Data structure representing files, images, or documents selected in the compose intake pipeline before transmission [docs/release.md:1-10]().
*   **SendMode**: The execution strategy for message submission supporting queue, steer, or interrupt semantics [README.en.md:76-85]().
*   **Inbox Slots**: Queued message slots handling asynchronous request sequencing and idempotency tokens [README.en.md:76-85]().
*   **Transcript**: The hierarchical, stream-rendered message and tool-execution history view displayed inside chat sessions [README.en.md:76-85]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        NLC1["Send Pipeline & SendMode"]
        NLC2["DraftAttachment Intake"]
    end

    subgraph Code_Entity_Space
        CEC1["ChatController app/lib/state/"]
        CEC2["SystemEntryHost app/lib/ui/"]
    end

    NLC1 --> CEC1
    NLC2 --> CEC2
```
*Sources: `README.en.md:76-85()`, `docs/release.md:1-10()`*

---

## 3. Networking, Transport and Distribution Jargon

*   **DSHDLT01 Delta**: A custom binary patch format used for generating incremental APK updates, saving bandwidth over full binary downloads [docs/release.md:11-23]().
*   **Channel Token**: Authentication credentials (`dshc_...`) embedded during compilation to target specific beta or release update channels [docs/release.md:113-124]().
*   **Route IDs**: Endpoint identifiers registered in the Cloudflare Share Worker for routing conversation replays and API calls [docs/design/share-links.md:45-51]().
*   **Mux / Carrier**: The multiplexing transport abstraction handling encrypted framing, remote host socket communication, and session state synchronization [docs/design/share-links.md:1-20]().

*Sources: `docs/release.md:11-124()`, `docs/design/share-links.md:1-51()`*

---

## 4. UI, Customization and Ecosystem Jargon

*   **dsh-ui**: The native Flutter design system providing standard layout widgets, chat cards, and settings schema forms [README.md:115-138]().
*   **plugin-kit**: The SDK package (`sdk/plugin-kit`) supplying base classes, view models, and CLI bindings for third-party extensions [docs/design/plugin-market.md:1-15]().
*   **Skills**: Executable markdown instructions and guide mirrors used by agents and embedded user documentation [docs/release.md:78-80]().
*   **Deepy / Whale Girl**: Animated mascot UI companion sprites (`pet-deepy`, `pet-girl`) providing visual feedback during task execution and notifications [README.md:25-35]().

*Sources: `README.md:25-138()`, `docs/design/plugin-market.md:1-15()`, `docs/release.md:78-80()`*