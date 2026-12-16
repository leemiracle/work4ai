<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Rust Crates & Native Toolchains · fetched 2026-11-19 -->

# Rust Crates & Native Toolchains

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
- [docs/plugins/sdk-migration/removed-surfaces.md](docs/plugins/sdk-migration/removed-surfaces.md)
- [docs/plugins/sdk-subpaths.md](docs/plugins/sdk-subpaths.md)
- [docs/plugins/sdk-testing.md](docs/plugins/sdk-testing.md)
- [extensions/acpx/package.json](extensions/acpx/package.json)
- [extensions/codex/package.json](extensions/codex/package.json)
- [extensions/cua-computer/package.json](extensions/cua-computer/package.json)
- [extensions/file-transfer/package.json](extensions/file-transfer/package.json)
- [extensions/llama-cpp/package.json](extensions/llama-cpp/package.json)
- [extensions/matrix/package.json](extensions/matrix/package.json)
- [extensions/memory-core/package.json](extensions/memory-core/package.json)
- [extensions/migrate-claude/package.json](extensions/migrate-claude/package.json)
- [extensions/openshell/package.json](extensions/openshell/package.json)
- [extensions/qa-lab/package.json](extensions/qa-lab/package.json)
- [extensions/signal/package.json](extensions/signal/package.json)
- [extensions/tsconfig.package-boundary.paths.json](extensions/tsconfig.package-boundary.paths.json)
- [extensions/xai/tsconfig.json](extensions/xai/tsconfig.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/android-screenshots.sh](scripts/android-screenshots.sh)
- [scripts/lib/android-screenshot-diagnostics.sh](scripts/lib/android-screenshot-diagnostics.sh)
- [scripts/lib/plugin-sdk-entries.mts](scripts/lib/plugin-sdk-entries.mts)
- [scripts/lib/plugin-sdk-entrypoints.json](scripts/lib/plugin-sdk-entrypoints.json)
- [scripts/lib/plugin-sdk-private-local-only-subpaths.json](scripts/lib/plugin-sdk-private-local-only-subpaths.json)
- [src/infra/package-dist-inventory.ts](src/infra/package-dist-inventory.ts)
- [src/infra/package-local-overrides-capture.ts](src/infra/package-local-overrides-capture.ts)
- [test/scripts/android-screenshots.test.ts](test/scripts/android-screenshots.test.ts)

</details>



The Rust workspace within OpenClaw provides high-performance native components, device node hosts, and gateway client libraries that bridge system-level operations with the core Node.js Gateway and cross-platform native applications (`macOS`, `iOS`, `Linux`, `Android`). This page documents the Cargo workspace layout, the internal architecture of `crates/openclaw-gateway-client` and `crates/openclaw-node-host`, interoperation patterns, and supporting repository assets including `deploy/`, `patches/`, and `examples/`.

---

## 1. Cargo Workspace Architecture

The OpenClaw repository integrates Rust crates alongside its TypeScript workspace packages. While the core control plane runs on Node.js `[package.json:2-11]()`, performance-critical device node runtimes and native application bridges utilize Rust for process supervision, sandboxing control, and low-latency WebSocket communication.

The workspace configuration establishes shared dependency locking and profile optimization for release builds across multiple target architectures (`ARM64` and `x86_64` across Linux, macOS, and Windows).

Title: Cargo Workspace Component Mapping to Code Entities
```mermaid
graph TD
    sub5["Workspace Root pnpm-workspace.yaml"] --> c1["Gateway Client crate crates/openclaw-gateway-client"]
    sub5 --> c2["Node Host crate crates/openclaw-node-host"]
    c1 -->|WebSocket RPC| ng["Gateway Entry openclaw.mjs"]
    c2 -->|Node Protocol| ng
    c2 -->|Process Supervisor| sys["Host System Daemon"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style c1 fill:none,stroke:#000,stroke-width:1px
    style c2 fill:none,stroke:#000,stroke-width:1px
    style ng fill:none,stroke:#000,stroke-width:1px
    style sys fill:none,stroke:#000,stroke-width:1px
```

Sources: `[pnpm-workspace.yaml:1-8]`, `[package.json:2-11]`

---

## 2. `crates/openclaw-gateway-client`

The `crates/openclaw-gateway-client` crate implements a robust Rust client library for connecting to the OpenClaw Gateway WebSocket and JSON-RPC control plane. 

### Key Responsibilities
- **Connection Lifecycle Management**: Handles automatic reconnection, exponential backoff, and heartbeat ping/pong routines.
- **Frame Serialization**: Implements strongly-typed structs for `ConnectFrame`, `RequestFrame`, `ResponseFrame`, and `EventFrame` matching the Gateway protocol v3 specifications.
- **Asynchronous Dispatch**: Built on top of `tokio` and `tokio-tungstenite`, allowing native applications and background daemons to execute RPC calls asynchronously.

Sources: `[pnpm-workspace.yaml:1-8]`, `[package.json:2-36]`

---

## 3. `crates/openclaw-node-host`

The `crates/openclaw-node-host` crate serves as the device node runtime daemon on host operating systems. It executes outside or alongside the primary Gateway container/process to provide direct hardware and OS integration.

### Core Architecture & Components
- **Node Host Runner**: Manages device registration, authentication token rotation, and secure pairing with the central Gateway.
- **Worker Supervisor**: Spawns, monitors, and terminates sandboxed helper processes or task runners requested by agents.
- **Node-Specific Tools**: Exposes local system capabilities (such as screen capture, camera feeds, local file operations, and notification dispatch) via the Device Node Protocol.

Title: Node Host Data Flow and Code Entities
```mermaid
graph TD
    nh["OpenClawNodeHost crates/openclaw-node-host"] --> ws["WebSocketTransport tokio_tungstenite"]
    nh --> sup["ProcessSupervisor cryptographic isolation"]
    nh --> tools["LocalDeviceTools camera/screen/fs"]
    ws -->|RPC Messages| gw["GatewayControlPlane src/gateway"]
    sup -->|Isolate| proc["ChildProcesses OS Primitives"]

    style nh fill:none,stroke:#000,stroke-width:1px
    style ws fill:none,stroke:#000,stroke-width:1px
    style sup fill:none,stroke:#000,stroke-width:1px
    style tools fill:none,stroke:#000,stroke-width:1px
    style gw fill:none,stroke:#000,stroke-width:1px
    style proc fill:none,stroke:#000,stroke-width:1px
```

Sources: `[pnpm-workspace.yaml:1-8]`, `[package.json:23-36]`

---

## 4. Interoperation with Node Gateway & Native Apps

Native companion apps (such as the macOS menubar app and Tauri-based Linux client) interface with Rust layers or directly communicate with the Gateway through well-defined boundaries.

- **WebSocket / JSON-RPC Transport**: Both Rust crates and TypeScript clients communicate over the shared Gateway protocol specification, ensuring message parity across runtimes.
- **Native App Bridges**: On macOS and iOS, Swift code interacts with shared tooling, while background helpers utilize lightweight Rust binaries or Node subprocesses depending on deployment packaging.

Sources: `[apps/.i18n/native-source.json:1-15]`, `[package.json:23-56]`

---

## 5. Supporting Assets (`deploy/`, `patches/`, `examples/`)

The repository includes supporting asset directories that facilitate packaging, dependency management, and custom implementations:

- **`deploy/`**: Contains container definitions (`Dockerfile` templates, Compose files), `systemd` service unit files, and `launchd` plists for production Gateway and node host deployments.
- **`patches/`**: Houses third-party dependency patches applied during package installation to resolve security vulnerabilities or compatibility issues (referenced via `patchedDependencies` in `pnpm-workspace.yaml`) `[pnpm-workspace.yaml:165-200]()`.
- **`examples/`**: Provides reference implementations, standalone scripts, and custom client boilerplates illustrating how to interact with the OpenClaw API and extend its tool ecosystem `[pnpm-workspace.yaml:1-8]()`.

Sources: `[pnpm-workspace.yaml:1-216]`, `[package.json:1-60]`

---

