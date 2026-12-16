<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 3 Android Native Layer · fetched 2026-11-13 -->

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

