<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Privileged Background Mode (Do Not Disturb) · fetched 2026-11-13 -->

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

