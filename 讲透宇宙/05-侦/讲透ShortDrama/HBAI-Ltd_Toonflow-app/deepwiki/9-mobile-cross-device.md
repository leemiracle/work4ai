<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 9 Mobile & Cross-Device · fetched 2026-11-12 -->

# Mobile & Cross-Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/mobile/src/server.ts
- apps/web/src/components/settings/panels/deviceLink.vue
- apps/web/src/lib/mobile.ts

</details>



## Purpose and Scope

This page provides an overview of the non-desktop runtimes and cross-device features in Toonflow. The codebase supports deploying the backend and UI on mobile operating systems and establishing peer-to-peer or local network device links so that mobile devices and remote computers can access a shared Toonflow backend and workspace. 

The mobile and cross-device architecture spans three main subsystems:
1. **Android Application (`apps/mobile`)**: Packages a Bun ARM64 runtime and web shell inside an APK, featuring fallback capabilities between system WebViews and bundled GeckoView, a lightweight local proxy gateway, and immersive UI scaling. For details, see [Android Application](#9.1).
2. **HarmonyOS (OHOS) Build (`compat/ohos`)**: Provides an ArkTS UIAbility/ArkWeb shell integrated with a C++ NAPI bridge that manages an embedded signed OHOS ARM64 Bun ELF runtime. For details, see [HarmonyOS (OHOS) Build](#9.2).
3. **Device Link & Remote Connections**: Implements secure peer pairing via QR codes and 12-digit codes, enabling remote access, multi-device project synchronization, and shared workspaces. For details, see [Device Link & Remote Connections](#9.3).

```mermaid
graph TD
  sub5["Mobile & Cross-Device Space"]
  sub5 --> MobileApp["Android APK apps/mobile"]
  sub5 --> OhosBuild["HarmonyOS Shell compat/ohos"]
  sub5 --> DeviceLink["Remote Connections remoteConnection.ts"]

  MobileApp -->|Starts| BunServer["apps/mobile/src/server.ts"]
  OhosBuild -->|NAPI Bridge| BunRuntime["OHOS ARM64 Bun ELF"]
  DeviceLink -->|Pairing / Proxy| WebStore["apps/web/src/lib/mobile.ts"]
```
Sources: `apps/mobile/src/server.ts:1-139`, `apps/web/src/lib/mobile.ts:1-84`

---

## 9.1. Android Application

The Android runtime package located under `apps/mobile` embeds a native ARM64 Bun runtime inside an APK shell. It initializes a local Express gateway `[apps/mobile/src/server.ts:1-18]()` that starts an internal server instance, sets up token-based authentication cookies `[apps/mobile/src/server.ts:40-52]()`, handles exports `[apps/mobile/src/server.ts:75-100]`, and delegates API requests to the core `@toonflow/server` package or a remote connection proxy `[apps/mobile/src/server.ts:101-120]()`.

Key components of the Android build include:
- **Browser Capability Precheck**: Evaluates 12 specific browser features via `getMissingBrowserFeatures` to choose between system WebViews and bundled GeckoView fallbacks `[apps/mobile/src/server.ts:6-69]()`.
- **Local Gateway Proxy**: Proxies static assets, plugins, and REST endpoints while enforcing strict Content Security Policy (CSP) and cookie scoping `[apps/mobile/src/server.ts:30-53]()`.
- **UI Scaling & Layout**: Designed for landscape and immersive mobile viewports with specialized touch adjustments.

For deep technical details, build scripts (`prepare.ts`, `build.ts`), and Activity lifecycle management, see [Android Application](#9.1).

```mermaid
graph TD
  subgraph Natural Language Space
    A["Android Web Shell"] -->|Loads local URL| B["Local Express Gateway"]
    B -->|Proxies Requests| C["Toonflow Core Server"]
  end
  subgraph Code Entity Space
    D["apps/mobile/src/server.ts"] -->|express()| E["app.use(toonflow)"]
    E -->|Route Proxy| F["@toonflow/server/app"]
  end
```
Sources: `apps/mobile/src/server.ts:1-139`

---

## 9.2. HarmonyOS (OHOS) Build

The HarmonyOS compatibility layer under `compat/ohos` provides a native application wrapper for HarmonyOS NEXT environments. It uses an ArkTS `UIAbility` and an `ArkWeb` shell to load the embedded Bun runtime server. 

Key architectural components include:
- **C++ NAPI Bridge**: Manages the lifecycle of the embedded Bun executable, handling process startup, signal trapping, and memory reclamation.
- **Pinned Signed ELF**: Integrates a verified, signed OHOS ARM64 Bun binary executable with integrity verification checks during installation.
- **Hvigor Build Pipeline**: Uses setup, prepare, and build scripts to generate a complete Hvigor project structure, handles HAP packaging, applies signing profiles, and supports `hdc` debugging and deployment workflows.

For full implementation details, see [HarmonyOS (OHOS) Build](#9.2).

Sources: `apps/mobile/src/server.ts:1-24`

---

## 9.3. Device Link & Remote Connections

The device link and remote connection subsystem allows mobile devices and separate computers to interoperate by sharing a Toonflow backend instance over local Wi-Fi networks or public HTTPS tunnels. 

Users manage connections through the `deviceLink` settings panel `[apps/web/src/components/settings/panels/deviceLink.vue:1-114]()`, which provides QR codes and 12-digit pairing codes with built-in rate limits. Client-side state and polling logic are maintained in `apps/web/src/lib/mobile.ts` `[apps/web/src/lib/mobile.ts:1-83]()`, handling mode switching (`local` vs `remote`), version mismatch warnings, and gateway connection checks `[apps/web/src/lib/mobile.ts:6-23]`.

```mermaid
graph TD
  subgraph Natural Language Space
    A["Settings Panel UI"] -->|Generates QR Code| B["Pairing & Rate Limits"]
    B -->|Connects Remote| C["Shared Backend Proxy"]
  end
  subgraph Code Entity Space
    D["deviceLink.vue"] -->|refreshMobileConnection()| E["apps/web/src/lib/mobile.ts"]
    E -->|POST /api/connection/connect| F["remoteConnection.ts"]
  end
```
Sources: `apps/web/src/lib/mobile.ts:1-84`, `apps/web/src/components/settings/panels/deviceLink.vue:1-114`

For detailed information on HTTPS reverse-proxy requirements, header forwarding, port switching (default port `43123`), and security scope caveats, see [Device Link & Remote Connections](#9.3).

---

