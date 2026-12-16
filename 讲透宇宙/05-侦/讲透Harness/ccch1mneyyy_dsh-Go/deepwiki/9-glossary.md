<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 9 Glossary · fetched 2026-11-13 -->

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