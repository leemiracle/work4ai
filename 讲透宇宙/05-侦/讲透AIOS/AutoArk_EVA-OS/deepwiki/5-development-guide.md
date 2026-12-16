<!-- source: DeepWiki mcp.deepwiki.com · repo AutoArk/EVA-OS · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)
- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)

</details>



This document provides a comprehensive guide for developers working with the EVA-OS codebase. It covers the complete development lifecycle from initial setup through deployment, including environment configuration, authentication flows, build processes, and common development patterns.

**Scope**: This page provides an overview of the development process and architecture patterns. For detailed step-by-step instructions, see:
- Initial setup and API key configuration: [Getting Started](#5.1)
- Platform-specific build instructions: [Building the Mobile App](#5.2)
- Environment variable configuration: [Environment Configuration](#5.3)
- Production release preparation: [Deployment & Release](#5.4)

---

## Development Prerequisites

The EVA-OS mobile client requires the following development environment:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Node.js | Latest LTS version | JavaScript runtime for React Native |
| pnpm | Latest version | Package manager (faster than npm) |
| Xcode | Latest version (macOS only) | iOS development and simulation |
| Android Studio | Latest version | Android development, SDK, and emulator |
| EVA Console Account | [eva.autoarkai.com](https://eva.autoarkai.com) | API Key generation and Solution management |

**Important**: Because this project uses native modules (`@livekit/react-native`, WebRTC, audio/camera APIs), you **must** build Expo Development Builds. Expo Go is not compatible with this codebase.

**Sources**: [eva-mobile/README.md:125-134]()

---

## Development Architecture Overview

The following diagram illustrates the complete development workflow, from code to deployed application:

```mermaid
graph TB
    subgraph "Developer Environment"
        Code["Source Code<br/>(TypeScript/Kotlin)"]
        EnvFile[".env File<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
        PackageJSON["package.json<br/>Dependencies"]
    end
    
    subgraph "Build Pipeline"
        Metro["Metro Bundler<br/>JavaScript Compilation"]
        ExpoCLI["Expo CLI<br/>export:embed command"]
        Gradle["Gradle Build System<br/>app/build.gradle"]
        Hermes["Hermes Engine<br/>JS Bytecode"]
    end
    
    subgraph "Native Compilation"
        Kotlin["Kotlin Compiler<br/>MainActivity.kt<br/>MainApplication.kt"]
        Autolinking["React Native Autolinking<br/>autolinkLibrariesWithApp()"]
        ProGuard["R8/ProGuard<br/>Code Optimization"]
    end
    
    subgraph "Build Variants"
        Debug["Debug Build<br/>debug.keystore<br/>No minification"]
        Release["Release Build<br/>my-upload-key.keystore<br/>Minified & Optimized"]
    end
    
    subgraph "Runtime Environment"
        EVAConsole["EVA Console<br/>Solution Management"]
        EVAAPI["EVA Service API<br/>/api/solution/chat-room"]
        LiveKitServer["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    Code --> Metro
    EnvFile --> Metro
    PackageJSON --> Metro
    
    Metro --> ExpoCLI
    ExpoCLI --> Hermes
    Hermes --> Gradle
    
    Gradle --> Kotlin
    Gradle --> Autolinking
    
    Kotlin --> Debug
    Kotlin --> Release
    Autolinking --> Debug
    Autolinking --> Release
    
    Release --> ProGuard
    
    Debug --> EVAConsole
    Release --> EVAConsole
    
    EVAConsole -->|"API Key"| EVAAPI
    EVAAPI -->|"Room Token"| LiveKitServer
```

**Sources**: [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/android/app/build.gradle:62-63](), [eva-mobile/android/app/build.gradle:116-130]()

---

## Authentication Flow for Developers

Understanding the authentication flow is critical for development. The system uses a two-tier authentication model:

### Authentication Sequence

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Console as "EVA Console<br/>eva.autoarkai.com"
    participant Code as "Mobile App Code<br/>EvaClient"
    participant EVAAPI as "EVA Service API<br/>/api/solution/chat-room"
    participant App as "Running Application"
    participant LiveKit as "LiveKit Server<br/>wss://rtc.autoarkai.com"
    
    rect rgb(245, 245, 245)
        Note over Dev,Console: Phase 1: Developer Setup (One-time)
        Dev->>Console: "Create Solution"
        Dev->>Console: "Configure voice, prompts, tools"
        Console-->>Dev: "API Key (long-lived)"
    end
    
    rect rgb(245, 245, 245)
        Note over Dev,Code: Phase 2: Development Configuration
        Dev->>Code: "Store API Key in .env file"
        Note over Code: EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com<br/>EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
    end
    
    rect rgb(245, 245, 245)
        Note over Code,LiveKit: Phase 3: Runtime Authentication (Per Session)
        App->>Code: "Initialize EvaClient(baseUrl, wssUrl, apiKey)"
        Code->>EVAAPI: "POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}"
        EVAAPI->>EVAAPI: "Validate API Key"
        EVAAPI-->>Code: "{roomId, roomToken (JWT)}"
        Code->>App: "Pass token to LiveKitRoom"
        App->>LiveKit: "Connect WebSocket with roomToken"
        LiveKit->>LiveKit: "Validate Room Token"
        LiveKit-->>App: "WebRTC Connection Established"
    end
```

### Code Implementation

The `EvaClient` class encapsulates the authentication logic:

```typescript
// Located at: lib/eva-client.ts
export class EvaClient {
  constructor(
    public baseUrl: string,    // EXPO_PUBLIC_BASE_URL from .env
    public wssUrl: string,      // EXPO_PUBLIC_WSS_URL from .env
    public apiKey: string       // From EVA Console
  ) {}

  async getRoom() {
    const response = await axios.post(
      `${this.baseUrl}/api/solution/chat-room`,
      {},
      { headers: { 'Authorization': `Bearer ${this.apiKey}` } }
    );
    return response.data.data; // { roomId, roomToken }
  }
}
```

The `LiveKitRoom` component then uses the obtained token:

```tsx
<LiveKitRoom
  serverUrl={client.wssUrl}
  token={token}              // roomToken from EvaClient.getRoom()
  connect={true}
  audio={true}
  video={true}
/>
```

**Sources**: [eva-mobile/README.md:60-81](), [eva-mobile/README-zh.md:49-72]()

---

## Build Configuration Architecture

The build system uses multiple configuration layers that merge during compilation:

### Build Configuration Hierarchy

```mermaid
graph TB
    subgraph "Project Root Configuration"
        RootGradle["build.gradle (root)<br/>Kotlin version<br/>AGP version<br/>NDK version"]
        GradleProps["gradle.properties<br/>android.enableMinifyInReleaseBuilds<br/>expo.gif.enabled<br/>expo.webp.enabled"]
    end
    
    subgraph "Application Configuration"
        AppGradle["app/build.gradle<br/>compileSdk, minSdk, targetSdk<br/>applicationId<br/>versionCode, versionName"]
        ReactPlugin["com.facebook.react plugin<br/>entryFile resolution<br/>bundleCommand: export:embed<br/>autolinkLibrariesWithApp()"]
    end
    
    subgraph "Build Type Configuration"
        SigningConfigs["signingConfigs<br/>debug.keystore<br/>my-upload-key.keystore"]
        BuildTypes["buildTypes<br/>debug: no minification<br/>release: R8 optimization"]
        ProGuardRules["proguard-rules.pro<br/>-keep class com.swmansion.reanimated<br/>-keep class com.facebook.react"]
    end
    
    subgraph "Runtime Configuration"
        EnvFile[".env file<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
        ExpoCLI["Expo CLI<br/>Metro bundler config<br/>JS compilation"]
    end
    
    subgraph "Output Artifacts"
        DebugAPK["Debug APK<br/>No optimization<br/>Debug signing<br/>Cleartext HTTP allowed"]
        ReleaseAPK["Release APK/AAB<br/>R8 minification<br/>Production signing<br/>Resource shrinking"]
    end
    
    RootGradle --> AppGradle
    GradleProps --> AppGradle
    AppGradle --> ReactPlugin
    AppGradle --> BuildTypes
    
    SigningConfigs --> BuildTypes
    BuildTypes --> ProGuardRules
    
    EnvFile --> ExpoCLI
    ExpoCLI --> ReactPlugin
    
    BuildTypes --> DebugAPK
    BuildTypes --> ReleaseAPK
    ProGuardRules --> ReleaseAPK
```

**Sources**: [eva-mobile/android/app/build.gradle:1-63](), [eva-mobile/android/app/build.gradle:84-149](), [eva-mobile/android/app/build.gradle:171-198]()

---

## Development Workflow Phases

The typical development workflow consists of four distinct phases:

### Phase 1: Initial Setup

| Step | Action | Command/Location |
|------|--------|------------------|
| 1 | Clone repository | `git clone https://github.com/AutoArk/EVA-OS.git` |
| 2 | Navigate to mobile directory | `cd eva-mobile` |
| 3 | Install dependencies | `pnpm install` |
| 4 | Create EVA Console account | [eva.autoarkai.com](https://eva.autoarkai.com) |
| 5 | Create Solution and obtain API Key | EVA Console → Solutions → Create |
| 6 | Configure environment variables | Create `.env` file in `eva-mobile/` |

**Sources**: [eva-mobile/README.md:138-155]()

### Phase 2: Environment Configuration

The `.env` file must contain:

```bash
# EVA Service API endpoint
EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com

# LiveKit WebSocket server
EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
```

These variables are accessed at build time by the Expo CLI and become embedded in the compiled application bundle. They are **not** runtime environment variables.

**Important**: Changes to `.env` require a rebuild. Metro bundler does not hot-reload environment variables.

**Sources**: [eva-mobile/README.md:146-155](), [eva-mobile/README-zh.md:135-147]()

### Phase 3: Development Build

For Android development:

```bash
# Generate debug keystore (first time only)
keytool -genkey -v -keystore debug.keystore \
  -storepass android -alias androiddebugkey \
  -keypass android -keyalg RSA -keysize 2048 -validity 10000

# Move keystore to correct location
mv debug.keystore android/app/

# Start Android build
pnpm android
```

For iOS development (macOS only):

```bash
pnpm ios
```

The build process executes:
1. `Metro Bundler` compiles TypeScript/JavaScript → JavaScript bundle
2. `Expo CLI` (`export:embed` command) packages bundle with assets
3. `Hermes Engine` compiles JavaScript → bytecode (optional, configurable)
4. `Gradle` (Android) or `Xcode` (iOS) compiles native code
5. `React Native Autolinking` links native modules automatically

**Sources**: [eva-mobile/README.md:157-174](), [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/android/app/build.gradle:62-63]()

### Phase 4: Testing and Iteration

Development builds support:
- **Hot Reload**: JavaScript changes reload automatically (Cmd+R / Ctrl+R)
- **Fast Refresh**: Component state preserved during reload
- **Chrome DevTools**: Remote debugging via `chrome://inspect`
- **React Native Debugger**: Standalone debugging application
- **Flipper**: Native debugging for iOS/Android

**Note**: Native module changes (Kotlin/Swift) require full rebuild. JavaScript-only changes use Fast Refresh.

---

## Native Module Integration

The project uses several native modules that require special handling:

### Native Dependencies Map

```mermaid
graph TB
    subgraph "React Native Bridge"
        TurboModules["TurboModule System<br/>High-performance native modules"]
        JSI["JavaScript Interface (JSI)<br/>Direct JS-Native communication"]
    end
    
    subgraph "LiveKit Integration"
        LiveKitRN["@livekit/react-native<br/>WebRTC wrapper"]
        WebRTC["WebRTC Native Library<br/>Audio/Video streaming"]
    end
    
    subgraph "Animation & UI"
        Reanimated["react-native-reanimated<br/>Worklet-based animations"]
        ReanimatedWorklet["Reanimated Worklet Runtime<br/>UI thread execution"]
    end
    
    subgraph "Expo Modules"
        ExpoUpdates["expo-updates<br/>OTA updates"]
        ExpoSplash["expo-splash-screen<br/>Launch screen"]
        ExpoCamera["expo-camera<br/>Camera access"]
    end
    
    subgraph "Build System Integration"
        Autolinking["autolinkLibrariesWithApp()<br/>Automatic native linking"]
        ProGuardKeep["ProGuard -keep rules<br/>Prevent optimization"]
    end
    
    TurboModules --> LiveKitRN
    TurboModules --> Reanimated
    JSI --> Reanimated
    
    LiveKitRN --> WebRTC
    Reanimated --> ReanimatedWorklet
    
    Autolinking --> LiveKitRN
    Autolinking --> Reanimated
    Autolinking --> ExpoUpdates
    Autolinking --> ExpoSplash
    Autolinking --> ExpoCamera
    
    ProGuardKeep -.->|"Protects"| Reanimated
    ProGuardKeep -.->|"Protects"| TurboModules
```

**Sources**: [eva-mobile/android/app/build.gradle:62-63]()

### ProGuard Protection Requirements

Native modules that use reflection or dynamic code loading must be protected from R8/ProGuard optimization:

| Module | Reason | ProGuard Rule |
|--------|--------|---------------|
| `react-native-reanimated` | Uses Worklet runtime on UI thread | `-keep class com.swmansion.reanimated.**` |
| TurboModules | Uses JSI for direct native calls | `-keep class com.facebook.react.turbomodule.**` |
| WebRTC | Uses JNI for video encoding | `-keep class org.webrtc.**` |

These rules are defined in `android/app/proguard-rules.pro` and only apply to release builds where `minifyEnabled = true`.

**Sources**: [eva-mobile/android/app/build.gradle:126-127]()

---

## Release Build Process

Release builds differ significantly from debug builds:

### Debug vs Release Build Comparison

| Feature | Debug Build | Release Build |
|---------|-------------|---------------|
| Signing | `debug.keystore` (standard) | `my-upload-key.keystore` (custom) |
| Optimization | None | R8 code minification |
| Resource Shrinking | Disabled | Enabled (removes unused resources) |
| Hermes Bytecode | Optional | Recommended for performance |
| ProGuard Rules | Not applied | Applied from `proguard-rules.pro` |
| APK Size | Larger (unoptimized) | Smaller (optimized) |
| Build Time | Faster (~2-5 min) | Slower (~5-10 min) |
| Debugging | Full debug symbols | Obfuscated symbols |
| Network Security | Cleartext HTTP allowed | HTTPS enforced |

### Generating Release Keystore

For Android release builds, generate a production keystore:

```bash
# macOS/Linux
sudo keytool -genkey -v -keystore my-upload-key.keystore \
  -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000

# Windows
keytool -genkeypair -v -storetype PKCS12 \
  -keystore my-upload-key.keystore -alias my-key-alias \
  -keyalg RSA -keysize 2048 -validity 10000
```

Store keystore credentials in `gradle.properties`:

```properties
MYAPP_UPLOAD_STORE_FILE=my-upload-key.keystore
MYAPP_UPLOAD_KEY_ALIAS=my-key-alias
MYAPP_UPLOAD_STORE_PASSWORD=****
MYAPP_UPLOAD_KEY_PASSWORD=****
```

**Important**: Never commit keystore files or credentials to version control. Add `*.keystore` to `.gitignore`.

**Sources**: [eva-mobile/README.md:176-188](), [eva-mobile/android/app/build.gradle:107-114]()

---

## Common Development Tasks

### Task: Updating API Endpoints

To point the app to a different EVA service instance:

1. Update `.env` file:
   ```bash
   EXPO_PUBLIC_BASE_URL=https://your-eva-instance.com
   EXPO_PUBLIC_WSS_URL=wss://your-livekit-instance.com
   ```

2. Rebuild the application (environment variables are baked into the bundle)

3. Verify connection in logs

**Sources**: [eva-mobile/README.md:146-155]()

### Task: Adding New Native Dependencies

When adding a package with native code:

1. Install package: `pnpm add <package-name>`
2. For iOS: `cd ios && pod install && cd ..`
3. For Android: Dependencies auto-link via `autolinkLibrariesWithApp()`
4. Rebuild the app completely (no Fast Refresh for native changes)

If auto-linking fails, manual linking may be required in [android/app/build.gradle]() and iOS project files.

**Sources**: [eva-mobile/android/app/build.gradle:62-63]()

### Task: Debugging WebRTC Connection Issues

Common issues and diagnostics:

| Issue | Diagnostic | Solution |
|-------|-----------|----------|
| Token expired | Check API response | Refresh token via `EvaClient.getRoom()` |
| Invalid API Key | 401 Unauthorized | Verify API Key in EVA Console |
| WebSocket connection failed | Network logs | Check firewall/proxy settings |
| No audio/video streams | Permission denied | Verify AndroidManifest.xml permissions |

Enable LiveKit debug logging:

```typescript
import { setLogLevel, LogLevel } from '@livekit/react-native';
setLogLevel(LogLevel.debug);
```

**Sources**: [eva-mobile/README.md:60-81]()

### Task: Running on Physical Devices

**Android**:
1. Enable Developer Options and USB Debugging on device
2. Connect device via USB
3. Verify device: `adb devices`
4. Run: `pnpm android` (automatically detects device)

**iOS**:
1. Register device UDID in Apple Developer Portal
2. Connect device via USB
3. Select device in Xcode
4. Run: `pnpm ios --device`

Both require valid signing certificates. Debug builds use development certificates; release builds require distribution certificates.

---

## Development Best Practices

### Code Organization Principles

| Principle | Implementation | Rationale |
|-----------|---------------|-----------|
| Separate business logic from UI | Use custom hooks | Testability and reusability |
| Environment-specific configuration | `.env` files (not committed) | Security and flexibility |
| Type safety | TypeScript strict mode | Catch errors at compile time |
| Native module isolation | Wrapper classes (e.g., `EvaClient`) | Platform independence |

### Version Control Guidelines

Files to **exclude** from version control (add to `.gitignore`):

- `*.keystore` - Signing keys (security risk)
- `.env` - Environment variables (contain secrets)
- `android/app/debug.keystore` - Debug signing key (regenerable)
- `ios/Pods/` - iOS dependencies (regenerable)
- `node_modules/` - JavaScript dependencies (regenerable)

Files to **include** in version control:

- `android/app/build.gradle` - Build configuration
- `package.json` - Dependency manifest
- `app.json` - Expo configuration
- Source code files (`.ts`, `.tsx`, `.kt`)

### Performance Optimization

For production builds:

1. **Enable Hermes**: Set `hermesEnabled=true` in `gradle.properties`
2. **Enable minification**: Set `android.enableMinifyInReleaseBuilds=true`
3. **Enable resource shrinking**: Set `android.enableShrinkResourcesInReleaseBuilds=true`
4. **Optimize bundle size**: Run `pnpm export:embed` to verify bundle size
5. **Test on low-end devices**: Minimum Android 6.0 (API 23)

**Sources**: [eva-mobile/android/app/build.gradle:69](), [eva-mobile/android/app/build.gradle:124-129]()

---

## Troubleshooting

### Build Failures

| Error | Cause | Solution |
|-------|-------|----------|
| `ENOENT: no such file or directory, open 'debug.keystore'` | Missing debug keystore | Generate using `keytool` command |
| `Execution failed for task ':app:mergeDebugResources'` | Resource conflict | Clean build: `cd android && ./gradlew clean` |
| `Unable to resolve module '@livekit/react-native'` | Missing dependencies | Run `pnpm install` |
| `Expo Go is not compatible` | Native module dependency | Use Development Build (`pnpm android`) |

### Runtime Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `Network request failed` | Invalid `EXPO_PUBLIC_BASE_URL` | Check `.env` file and rebuild |
| `WebSocket connection failed` | Invalid `EXPO_PUBLIC_WSS_URL` | Verify WebSocket URL format (`wss://`) |
| `Token validation failed` | Expired or invalid Room Token | Request new token via `EvaClient.getRoom()` |
| `Permission denied: Camera` | Missing Android permissions | Check AndroidManifest.xml |

---

## Summary

This Development Guide covers the complete development lifecycle for EVA-OS:

1. **Setup**: EVA Console account → API Key → environment configuration
2. **Authentication**: API Key → Room Token → LiveKit connection
3. **Build Process**: Source code → Metro/Expo bundling → native compilation → APK/IPA
4. **Native Integration**: React Native Bridge → TurboModules → WebRTC/Audio/Camera
5. **Release Preparation**: Keystore generation → ProGuard optimization → distribution

For detailed instructions on specific tasks:
- Initial setup procedures: [Getting Started](#5.1)
- Platform-specific build steps: [Building the Mobile App](#5.2)
- Environment variable management: [Environment Configuration](#5.3)
- Production release workflows: [Deployment & Release](#5.4)

For architecture details of the underlying systems:
- Mobile app structure: [Mobile Architecture](#3.1)
- Android native layer: [Application Entry Points](#4.1)
- Build configuration: [Build Configuration](#4.2)

**Sources**: [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195](), [eva-mobile/android/app/build.gradle:1-198]()

---

