<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Godot Stage and Native Integration · fetched 2026-11-19 -->

# Godot Stage and Native Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi-kirie/.gitignore](apps/stage-tamagotchi-kirie/.gitignore)
- [apps/stage-tamagotchi-kirie/README.md](apps/stage-tamagotchi-kirie/README.md)
- [apps/stage-tamagotchi-kirie/StageTamagotchiKirie.csproj](apps/stage-tamagotchi-kirie/StageTamagotchiKirie.csproj)
- [apps/stage-tamagotchi-kirie/docs/host-architecture.md](apps/stage-tamagotchi-kirie/docs/host-architecture.md)
- [apps/stage-tamagotchi-kirie/kirie.config.ts](apps/stage-tamagotchi-kirie/kirie.config.ts)
- [apps/stage-tamagotchi-kirie/package.json](apps/stage-tamagotchi-kirie/package.json)
- [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs](apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs)
- [apps/stage-tamagotchi-kirie/src-web/src/renderer/App.vue](apps/stage-tamagotchi-kirie/src-web/src/renderer/App.vue)
- [apps/stage-tamagotchi/src/main/libs/electron/persistence.test.ts](apps/stage-tamagotchi/src/main/libs/electron/persistence.test.ts)
- [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts](apps/stage-tamagotchi/src/main/libs/electron/persistence.ts)
- [apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.ts](apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/config.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/config.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/debug.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/debug.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/registry.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/registry.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/asset-url.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/asset-url.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/types.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/types.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/app-icon.test.ts](apps/stage-tamagotchi/src/main/windows/shared/app-icon.test.ts)
- [apps/stage-tamagotchi/src/shared/eventa/plugin/host.ts](apps/stage-tamagotchi/src/shared/eventa/plugin/host.ts)

</details>



This page documents the native integration layer of the desktop application variant of AIRI, focusing on the Godot C# runtime (`apps/stage-tamagotchi-kirie/`), native plugins, window persistence (`apps/stage-tamagotchi/src/main/libs/electron/persistence.ts`), audio transcription pipelines, and click-through pass-through logic.

---

## Overview

The desktop host integrates native subsystems via Godot C# services, Kirie WebView IPC adapters, and persistence engines:
- **Godot C# Host Runtime**: Manages native windows, tray integration, WebView lifecycle, and event coordination via `Main.cs` [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:8-35]().
- **Window Persistence and Configuration**: JSON configuration files managed via `createConfig` with `valibot` validation schemas [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:75-80]().
- **Native Audio & Permissions**: Handles microphone permissions (`MicrophonePermissionService`) and IPC event routing [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:61-64]().

Sources: [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:8-35](), [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:75-80]()

---

## Godot Stage Integration and Kirie Host Architecture

### Architecture and Lifecycle

The Kirie host architecture delegates core desktop capabilities across distinct native and web boundaries:
- **AIRI Renderer**: Vue pages, host adapters, routes, and Eventa contracts [apps/stage-tamagotchi-kirie/docs/host-architecture.md:7-9]().
- **Kirie Core & Platform**: WebView lifecycle, IPC transport, window operations, global shortcuts, and app data directory [apps/stage-tamagotchi-kirie/docs/host-architecture.md:10-11]().
- **Godot Services**: Application windows, tray menus, authentication, and microphone policy [apps/stage-tamagotchi-kirie/docs/host-architecture.md:14-14]().

### Godot Stage Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["System Architecture"]
      GodotHost["Godot Host Main Node"]
      EventaBridge["Eventa IPC Context"]
    end

    subgraph CodeEntitySpace["Code Entities"]
      MainNode["Main._Ready"]
      KirieClient["KirieClient.FromNode"]
    end

    GodotHost -->|"Initializes in"| MainNode
    EventaBridge -->|"Connects via"| KirieClient
```

Sources: [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:36-55](), [apps/stage-tamagotchi-kirie/docs/host-architecture.md:7-14]()

---

## Window Persistence and Configuration

### Persistence Engine

Configuration files are managed via `createConfig` in `apps/stage-tamagotchi/src/main/libs/electron/persistence.ts`:
- Validates persisted JSON using `Valibot` schemas [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:45-55]().
- Implements throttled atomic writes using temporary files and atomic `rename` operations [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:99-119]().
- Supports automatic healing for corrupt or missing config documents [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:121-135]().

### Window Management Code Entity Mapping

```mermaid
graph LR
    subgraph NaturalLanguage["Window State Management"]
        ConfigBuilder["Config Factory"]
        AtomicWriter["Atomic File Renamer"]
    end

    subgraph CodeEntities["Code Entities"]
        CreateConfig["createConfig"]
        WriteHealingConfig["writeHealingConfig"]
    end

    ConfigBuilder -->|"Defined by"| CreateConfig
    AtomicWriter -->|"Implemented by"| WriteHealingConfig
```

Sources: [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:75-135]()

---

## Native Audio Pipeline and Permissions

The desktop host integrates platform-native microphone permissions and audio bridging:
- `MicrophonePermissionService` coordinates audio recording permissions across windows [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:61-64]().
- `WebViewPermissionHandler` intercepts CEF permission requests and validates secure audio contexts [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:83-86]().

Sources: [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:61-86]()

---

# References

- [apps/stage-tamagotchi-kirie/src-godot/scripts/Main.cs:8-86]()
- [apps/stage-tamagotchi-kirie/docs/host-architecture.md:7-14]()
- [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts:45-135]()

---

