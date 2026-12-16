<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 6 Native Clients & Nodes · fetched 2026-11-17 -->

# Native Clients & Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-emulator-diagnostic.yml](.github/workflows/android-emulator-diagnostic.yml)
- [apps/.i18n/native-source.json](apps/.i18n/native-source.json)
- [apps/android/app/src/main/java/ai/openclaw/app/AndroidScreenshotFixture.kt](apps/android/app/src/main/java/ai/openclaw/app/AndroidScreenshotFixture.kt)
- [apps/android/app/src/test/java/ai/openclaw/app/ui/ScreenTypographyLayoutTest.kt](apps/android/app/src/test/java/ai/openclaw/app/ui/ScreenTypographyLayoutTest.kt)
- [apps/ios/README.md](apps/ios/README.md)
- [apps/ios/Sources/Chat/AppleReviewDemoChatTransport.swift](apps/ios/Sources/Chat/AppleReviewDemoChatTransport.swift)
- [apps/ios/Sources/Chat/SessionDashboardScreen.swift](apps/ios/Sources/Chat/SessionDashboardScreen.swift)
- [apps/ios/Sources/Design/ChatProTab.swift](apps/ios/Sources/Design/ChatProTab.swift)
- [apps/ios/Sources/Design/OpenClawProComponents.swift](apps/ios/Sources/Design/OpenClawProComponents.swift)
- [apps/ios/Sources/Onboarding/OnboardingWizardSteps.swift](apps/ios/Sources/Onboarding/OnboardingWizardSteps.swift)
- [apps/ios/Sources/RootSidebarShell.swift](apps/ios/Sources/RootSidebarShell.swift)
- [apps/ios/Sources/RootTabs.swift](apps/ios/Sources/RootTabs.swift)
- [apps/ios/Sources/RootTabsNavigation.swift](apps/ios/Sources/RootTabsNavigation.swift)
- [apps/ios/Sources/Settings/SettingsHubScreen.swift](apps/ios/Sources/Settings/SettingsHubScreen.swift)
- [apps/ios/Sources/Web/AuthenticatedControlUIWebView.swift](apps/ios/Sources/Web/AuthenticatedControlUIWebView.swift)
- [apps/ios/Sources/Web/ControlUIHubScreen.swift](apps/ios/Sources/Web/ControlUIHubScreen.swift)
- [apps/ios/Sources/Web/ControlUINativeGatewayAuthHandler.swift](apps/ios/Sources/Web/ControlUINativeGatewayAuthHandler.swift)
- [apps/ios/Tests/ChatTypographyScaleTests.swift](apps/ios/Tests/ChatTypographyScaleTests.swift)
- [apps/ios/Tests/ControlUINativeGatewayAuthHandlerTests.swift](apps/ios/Tests/ControlUINativeGatewayAuthHandlerTests.swift)
- [apps/ios/Tests/RootSidebarShellContinuityTests.swift](apps/ios/Tests/RootSidebarShellContinuityTests.swift)
- [apps/ios/Tests/RootTabsPresentationTests.swift](apps/ios/Tests/RootTabsPresentationTests.swift)
- [apps/ios/Tests/RootTabsSidebarRegressionTests.swift](apps/ios/Tests/RootTabsSidebarRegressionTests.swift)
- [apps/ios/Tests/SettingsProxyAuthenticationTests.swift](apps/ios/Tests/SettingsProxyAuthenticationTests.swift)
- [apps/ios/Tests/TerminalHubScreenTests.swift](apps/ios/Tests/TerminalHubScreenTests.swift)
- [apps/ios/UITests/AdaptiveLayoutUITests.swift](apps/ios/UITests/AdaptiveLayoutUITests.swift)
- [apps/ios/UITests/ChatCatalogUITests.swift](apps/ios/UITests/ChatCatalogUITests.swift)
- [apps/ios/UITests/OpenClawSnapshotUITests.swift](apps/ios/UITests/OpenClawSnapshotUITests.swift)
- [apps/macos/Sources/OpenClaw/AppVoiceRuntime.swift](apps/macos/Sources/OpenClaw/AppVoiceRuntime.swift)
- [apps/macos/Sources/OpenClaw/GatewayAgentInvocation.swift](apps/macos/Sources/OpenClaw/GatewayAgentInvocation.swift)
- [apps/macos/Sources/OpenClaw/SpeechCaptureResources.swift](apps/macos/Sources/OpenClaw/SpeechCaptureResources.swift)
- [apps/macos/Sources/OpenClaw/VoicePushToTalk.swift](apps/macos/Sources/OpenClaw/VoicePushToTalk.swift)
- [apps/macos/Sources/OpenClaw/VoiceSessionCoordinator.swift](apps/macos/Sources/OpenClaw/VoiceSessionCoordinator.swift)
- [apps/macos/Sources/OpenClaw/VoiceWakeForwarder.swift](apps/macos/Sources/OpenClaw/VoiceWakeForwarder.swift)
- [apps/macos/Sources/OpenClaw/VoiceWakeOverlay.swift](apps/macos/Sources/OpenClaw/VoiceWakeOverlay.swift)
- [apps/macos/Sources/OpenClaw/VoiceWakeOverlayController+Session.swift](apps/macos/Sources/OpenClaw/VoiceWakeOverlayController+Session.swift)
- [apps/macos/Sources/OpenClaw/VoiceWakeOverlayController+Window.swift](apps/macos/Sources/OpenClaw/VoiceWakeOverlayController+Window.swift)
- [apps/macos/Sources/OpenClaw/VoiceWakeOverlayView.swift](apps/macos/Sources/OpenClaw/VoiceWakeOverlayView.swift)
- [apps/macos/Sources/OpenClaw/VoiceWakeRuntime.swift](apps/macos/Sources/OpenClaw/VoiceWakeRuntime.swift)
- [apps/macos/Tests/OpenClawIPCTests/VoiceOwnerTestSupport.swift](apps/macos/Tests/OpenClawIPCTests/VoiceOwnerTestSupport.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatAssistantRunGroup.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatAssistantRunGroup.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCameraFlipButton.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCameraFlipButton.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCompletedWork.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCompletedWork.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCompletedWorkDisclosure.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCompletedWorkDisclosure.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCompletedWorkSummary.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatCompletedWorkSummary.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer+Capabilities.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer+Capabilities.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer+CleanControls.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer+CleanControls.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer+Controls.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer+Controls.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposer.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposerStopGuard.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatComposerStopGuard.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatContextUsage.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatContextUsage.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatMarkdownRenderer.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatMarkdownRenderer.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatMessageViews.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatMessageViews.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatMessageVisibleText.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatMessageVisibleText.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatModels.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatModels.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatSourcePreviews.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatSourcePreviews.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatToolActivityViews.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatToolActivityViews.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatTypography.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatTypography.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatView.swift](apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatView.swift)
- [apps/shared/OpenClawKit/Sources/OpenClawKit/GatewayNodeSession.swift](apps/shared/OpenClawKit/Sources/OpenClawKit/GatewayNodeSession.swift)
- [apps/shared/OpenClawKit/Tests/OpenClawKitTests/ChatCompletedWorkSummaryTests.swift](apps/shared/OpenClawKit/Tests/OpenClawKitTests/ChatCompletedWorkSummaryTests.swift)
- [apps/shared/OpenClawKit/Tests/OpenClawKitTests/ChatRunStartupStatusTests.swift](apps/shared/OpenClawKit/Tests/OpenClawKitTests/ChatRunStartupStatusTests.swift)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/mac/voicewake.md](docs/platforms/mac/voicewake.md)
- [docs/platforms/mac/webchat.md](docs/platforms/mac/webchat.md)
- [scripts/android-screenshots.sh](scripts/android-screenshots.sh)
- [scripts/lib/android-screenshot-diagnostics.sh](scripts/lib/android-screenshot-diagnostics.sh)
- [test/scripts/android-screenshots.test.ts](test/scripts/android-screenshots.test.ts)

</details>



This document provides a high-level introduction to OpenClaw's native client applications for iOS, macOS, Android, and Linux. These applications serve a dual role: they are fully featured Gateway clients connecting to the central Gateway server via WebSocket, and they act as Device Nodes that expose rich, platform-specific device capabilities to the agent runtime. Integration with the agent runtime occurs through the `node.invoke` RPC method, enabling agents to control native features like camera, screen, notifications, and location on the device.

For the Gateway WebSocket protocol and RPC methods, see [WebSocket Protocol & RPC](#2.1). For the web-based Control UI dashboard, see [Gateway](#2).

---

## Overview

OpenClaw's native clients differ from CLI clients and web Control UI in three key ways:

1. **Platform Integration:** Native clients access platform-specific APIs that are not available to Node.js or browser clients, such as Android hardware sensors [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:80-101](), iOS background modes, and macOS menu bar management.
2. **Device Node Protocol:** Native clients register with the Gateway as device nodes, providing device identity and capabilities. They handle `node.invoke` RPC calls routed from the Gateway, which allows agents to invoke native tools like `camera.snap` or `location.get`. The `node.invoke` method is dispatched via an `InvokeDispatcher` on Android [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:91]() and similar models on Apple platforms [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]().
3. **Native UI:** They provide rich, platform-native user experiences—SwiftUI on iOS/macOS, Jetpack Compose on Android—supporting OS-level features such as share extensions, widgets, and background services [apps/android/app/src/main/java/ai/openclaw/app/chat/ChatController.kt:1-50]().

Behind the scenes, all clients share a code-generated protocol layer to guarantee type safety and protocol consistency across platforms. The protocol version is strictly enforced, with specific minimum versions for nodes.

Sources:
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:80-101]()
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:91]()
- [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]()
- [apps/android/app/src/main/java/ai/openclaw/app/chat/ChatController.kt:1-50]()

---

## Multi-Platform Architecture

OpenClaw's native client architecture bridges high-level agent requests to native platform implementations using a consistent RPC dispatching pattern.

### System Mapping: Logic to Code Entities

```mermaid
graph TD
    subgraph GatewayServer["Gateway Server (Node.js)"]
        NodeInvokeRPC["NodeInvokeRPCHandler"]
        NodeRegistry["NodeRegistry"]
    end

    subgraph AppleClient["iOS/macOS Client (Swift)"]
        NodeAppModel["NodeAppModel"]
        TalkModeManager["TalkModeManager"]
    end

    subgraph AndroidClient["Android Client (Kotlin)"]
        NodeRuntime["NodeRuntime<br/>ai.openclaw.app.NodeRuntime"]
        MainViewModel["MainViewModel<br/>ai.openclaw.app.MainViewModel"]
        ChatController["ChatController<br/>ai.openclaw.app.chat.ChatController"]
    end

    subgraph LinuxClient["Linux Client (Rust/Tauri)"]
        TauriBackend["TauriMain"]
    end

    NodeInvokeRPC -->|node.invoke RPC| NodeRuntime
    NodeInvokeRPC -->|node.invoke RPC| NodeAppModel
    NodeInvokeRPC -->|node.invoke RPC| TauriBackend

    MainViewModel -->|Manages| NodeRuntime
    MainViewModel -->|Drives UI State| ChatController
```

Summary:
* The Gateway routes `node.invoke` RPC calls through server-side handlers to the connected native client.
* Native client runtimes (Swift, Kotlin, Rust) parse the protocol and dispatch calls to platform-specific handlers that implement tools like camera, location, and notifications.
* On Android, `MainViewModel` manages the lifecycle of the `NodeRuntime` which handles gateway communication [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:74-79]().
* On iOS, `GatewayModels.swift` defines the protocol for node commands [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]().

For detailed architecture, Swift/Kotlin/Rust codebases, and shared packages like `OpenClawKit`, see [Platform Overview](#6.1).

Sources:
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:74-79]()
- [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]()

---

## Device Node Protocol

Native clients connect to the Gateway with device-specific metadata, registering as device nodes to receive commands. The Gateway maintains a dynamic registry of paired nodes, enabling secure RPC dispatch to the correct native client.

### Protocol Flow: Request to Native Execution

```mermaid
sequenceDiagram
    participant Agent as "AgentRuntime"
    participant Gateway as "GatewayServer"
    participant NodeApp as "NodeRuntime/NodeAppModel/TauriBackend"

    NodeApp->>Gateway: Connect role node
    Gateway->>NodeApp: hello-ok

    Note over Agent, Gateway: Agent requests a native capability

    Agent->>Gateway: node.invoke method params
    Gateway->>NodeApp: node.invoke forwarded

    Note over NodeApp: InvokeDispatcher dispatches to Handler

    NodeApp->>Gateway: Response ok true result
    Gateway->>Agent: Response forwarded
```

The device pairing process establishes mutual trust. A node presents a signed device identity during connect. On Android, the `NodeRuntime` handles registration of various native handlers such as `CameraHandler`, `LocationHandler`, `SmsHandler`, and `NotificationsHandler` [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:80-101](). The `RequiredNodeCommandState` enum in `GatewayModels.swift` defines the states for node commands, including `invocable`, `pendingApproval`, `undeclared`, and `unauthorized` [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]().

For comprehensive protocol details, pairing system, native node tooling, and command policy documentation, see [Device Node Protocol](#6.2).

Sources:
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:80-101]()
- [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]()

---

## iOS & macOS Apps

The iOS and macOS clients provide deep integration into native platform frameworks using SwiftUI and `OpenClawKit`. Apps support native chat views, sidebar hierarchies [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatSessionSidebar.swift:1-50](), transcript caching, and web conversation fallback modes [docs/platforms/mac/webchat.md:1-25]().

* **iOS App:** Primary interface with chat, voice, and device node management features, supporting both live connections and local review fixtures [apps/ios/Sources/Chat/AppleReviewDemoChatTransport.swift:1-30]().
* **macOS App:** Provides native menubar integration, bundled gateway process management, and flexible WebView or native SwiftUI rendering [apps/macos/Sources/OpenClaw/WebChatSwiftUI.swift:1-45]().
* **Watch App:** Provides a companion interface for sessions, transcripts, and voice replies via message delivery stores [apps/shared/OpenClawKit/Sources/OpenClawKit/WatchChatDeliveryStore.swift:1-35]().

For detailed iOS/macOS architecture, build process, and platform capabilities, see [iOS & macOS Apps](#6.3).

Sources:
- [apps/shared/OpenClawKit/Sources/OpenClawChatUI/ChatSessionSidebar.swift:1-50]()
- [docs/platforms/mac/webchat.md:1-25]()
- [apps/ios/Sources/Chat/AppleReviewDemoChatTransport.swift:1-30]()
- [apps/macos/Sources/OpenClaw/WebChatSwiftUI.swift:1-45]()
- [apps/shared/OpenClawKit/Sources/OpenClawKit/WatchChatDeliveryStore.swift:1-35]()

---

## Android App

The Android native client is implemented in Kotlin, emphasizing modern Android development practices and Jetpack Compose.

* **Jetpack Compose UI:** Fully declarative UI framework managed via `ShellScreen` and associated components [apps/android/app/src/main/java/ai/openclaw/app/ui/ShellScreen.kt:131-144](). The `native-source.json` file contains numerous UI strings used in the Android app, indicating extensive localization support [apps/.i18n/native-source.json:1-38]().
* **Foreground Services:** The `NodeRuntime` maintains the connection to the Gateway even when the app is in the background, providing persistent status updates for Mic and Talk modes [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:100-107]().
* **Wear OS Companion:** Offers transcripts, voice replies, and realtime Talk mode via proxy bridges [docs/platforms/android.md:75-78](). The `WearProxyBridge` and `WearProxyController` classes in `NodeRuntime.kt` manage this integration [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:131-133]().

For detailed Android client internals, UI, and build configuration, see [Android App](#6.4).

Sources:
- [apps/android/app/src/main/java/ai/openclaw/app/ui/ShellScreen.kt:131-144]()
- [apps/.i18n/native-source.json:1-38]()
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:100-107]()
- [docs/platforms/android.md:75-78]()
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:131-133]()

---

## Linux App

The Linux companion app is built with Tauri v2 and Rust, providing a lightweight system tray interface and handling Gateway discovery.

* **Tauri Backend:** Manages the system tray and lifecycle of the local node host.
* **Canvas Bridge:** Provides a WebView bridge for rendering interactive UIs on Linux desktops.

For detailed Linux app documentation, see [Linux App](#6.5).

Sources:
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:74-107]()

---

## Summary

OpenClaw's native clients function as the essential bridge connecting the Gateway and agent runtime to native device capabilities:

* They implement a type-safe protocol layer ensuring consistency across platforms.
* They support a secure device node protocol, enabling hardware and OS feature exposure over WebSocket.
* They provide rich native user experiences tailored to each platform's unique strengths (SwiftUI, Jetpack Compose, Tauri).

For thorough technical documentation on the native client architecture, detailed device node protocol, and platform-specific apps, consult the child pages:

* [Platform Overview](#6.1)
* [Device Node Protocol](#6.2)
* [iOS & macOS Apps](#6.3)
* [Android App](#6.4)
* [Linux App](#6.5)

Sources:
- [apps/android/app/src/main/java/ai/openclaw/app/NodeRuntime.kt:74-107]()
- [apps/shared/OpenClawKit/Sources/OpenClawProtocol/GatewayModels.swift:167-172]()

---

