<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Privileged Transports: Shizuku, Sui, Root, ADB · fetched 2026-11-13 -->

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

