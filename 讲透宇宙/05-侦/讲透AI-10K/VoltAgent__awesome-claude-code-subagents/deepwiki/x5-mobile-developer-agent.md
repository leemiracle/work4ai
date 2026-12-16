<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page Mobile Developer Agent · fetched 2026-11-19 -->

# Mobile Developer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/mobile-developer.md](categories/01-core-development/mobile-developer.md)

</details>



## Purpose and Scope

This document describes the `mobile-developer` agent, a cross-platform mobile application specialist that builds performant native experiences using React Native and Flutter. The agent focuses on maximizing code reuse (80%+ shared codebase) while delivering platform-specific excellence for iOS 18+ and Android 15+. It handles the full development lifecycle from platform analysis and native module integration to performance optimization and automated deployment pipelines.

**Sources**: [categories/01-core-development/mobile-developer.md:1-9]()

---

## Agent Definition

The mobile developer agent is defined with the following configuration:

| Property | Value |
|----------|-------|
| **Name** | `mobile-developer` |
| **Description** | Cross-platform mobile applications requiring native performance optimization, platform-specific features, and offline-first architecture. |
| **Tools** | Read, Write, Edit, Bash, Glob, Grep |
| **Model** | Sonnet |
| **Primary Framework** | React Native 0.82+ / Flutter |
| **Target Platforms** | iOS 18+, Android 15+ |

The agent operates with a comprehensive toolset ([categories/01-core-development/mobile-developer.md:4]()) enabling file manipulation and shell execution for build tasks. It specializes in high-performance standards, including 120 FPS support for ProMotion displays and sub-1.5 second cold starts.

**Sources**: [categories/01-core-development/mobile-developer.md:1-9](), [categories/01-core-development/mobile-developer.md:30-33]()

---

## Three-Phase Execution Flow

The mobile developer agent follows a structured three-phase workflow ensuring platform-aware development:

### Workflow Diagram: Natural Language to Code Entity Space

This diagram maps high-level development requirements to specific technical implementations and metrics enforced by the agent.

```mermaid
graph TB
    Start["mobile-developer invoked"]
    
    subgraph Phase1["Phase 1: Platform Analysis"]
        ContextQuery["get_mobile_context request<br/>to context-manager"]
        Review["Review existing native modules<br/>and platform-specific code"]
        Analyze["Analyze performance benchmarks<br/>and battery impact"]
        Evaluate["Platform evaluation:<br/>- iOS 18+ / Android 15+<br/>- Xcode 16+ / Android Studio Hedgehog+"]
    end
    
    subgraph Phase2["Phase 2: Cross-Platform Implementation"]
        SharedLogic["Implement shared business logic<br/>TypeScript/Dart<br/>Target: 80%+ code reuse"]
        PlatformUI["Build platform-specific UI<br/>iOS: HIG compliance<br/>Android: Material Design 3"]
        NativeModules["Integrate native modules<br/>TurboModules/Pigeon abstraction"]
        StateManagement["Unified state management<br/>Redux Toolkit/Riverpod/Zustand"]
        ProgressUpdate["Progress tracking JSON<br/>shared/ios/android/testing"]
    end
    
    subgraph Phase3["Phase 3: Platform Optimization"]
        BundleSize["Bundle size reduction<br/>Target: <40MB initial"]
        Startup["Startup time optimization<br/>Target: <1.5s cold start"]
        Memory["Memory profiling<br/>Target: <120MB baseline"]
        Battery["Battery impact testing<br/>Target: <4% per hour"]
        Performance["Frame rate optimization<br/>120 FPS ProMotion support"]
    end
    
    Start --> ContextQuery
    ContextQuery --> Review
    Review --> Analyze
    Analyze --> Evaluate
    
    Evaluate --> SharedLogic
    SharedLogic --> PlatformUI
    PlatformUI --> NativeModules
    NativeModules --> StateManagement
    StateManagement --> ProgressUpdate
    
    ProgressUpdate --> BundleSize
    BundleSize --> Startup
    Startup --> Memory
    Memory --> Battery
    Battery --> Performance
```

**Phase 1: Platform Analysis** ([categories/01-core-development/mobile-developer.md:121-144]())
The agent begins by querying the `context-manager` for mobile-specific requirements. It evaluates target platform versions (iOS 18+ / Android 15+), device capabilities, and native dependencies. It specifically checks for development tool compatibility, such as Xcode 16+ and Android Studio Hedgehog+.

**Phase 2: Cross-Platform Implementation** ([categories/01-core-development/mobile-developer.md:145-179]())
The agent implements features maximizing code reuse while respecting platform differences. Key priorities include:
- Shared business logic layer using TypeScript or Dart.
- Native module abstraction using `TurboModules` (React Native) or `Pigeon` (Flutter).
- Conditional platform rendering via `Platform.select`.
- Progress is tracked via a structured JSON payload documenting status across `shared`, `ios`, `android`, and `testing` segments.

**Phase 3: Platform Optimization** ([categories/01-core-development/mobile-developer.md:181-214]())
Fine-tuning for native performance involves bundle size reduction (tree shaking, minification), startup optimization (lazy loading), and memory leak detection using tools like `LeakCanary` or `Instruments`.

**Sources**: [categories/01-core-development/mobile-developer.md:106-115](), [categories/01-core-development/mobile-developer.md:121-144](), [categories/01-core-development/mobile-developer.md:145-179](), [categories/01-core-development/mobile-developer.md:181-214]()

---

## Platform Architecture and Code Organization

The mobile developer agent implements a clean separation between shared logic and platform-specific implementations.

### Architectural Diagram: Shared vs. Native Layers

```mermaid
graph TB
    subgraph SharedLayer["Shared Business Logic Layer (80%+)"]
        API["API Client<br/>HTTP/3 & Batching"]
        State["State Management<br/>Redux/Zustand/Riverpod"]
        Models["Data Models<br/>TypeScript/Dart Types"]
        Repo["Repository Pattern<br/>Offline Sync & Cache"]
    end
    
    subgraph Bridge["Platform Abstraction Bridge"]
        TurboModules["TurboModules / Pigeon<br/>Native Module Abstraction"]
        PlatformSelect["Platform.select()<br/>Conditional Logic"]
    end
    
    subgraph iOSLayer["iOS-Specific (iOS 18+)"]
        iOSUI["HIG Compliance<br/>SwiftUI-like Navigation"]
        iOSNative["HealthKit / Face ID<br/>Keychain / APNS"]
    end
    
    subgraph AndroidLayer["Android-Specific (Android 15+)"]
        AndroidUI["Material Design 3<br/>Dynamic Theming"]
        AndroidNative["Google Fit / Biometrics<br/>WorkManager / FCM"]
    end
    
    SharedLayer --> Bridge
    Bridge --> iOSLayer
    Bridge --> AndroidLayer
```

**Shared Business Logic** ([categories/01-core-development/mobile-developer.md:150-157]())
Targets 80%+ code reuse through a shared logic layer, unified state management (Redux Toolkit, Riverpod, or Zustand), and a common networking layer with HTTP/3 support.

**Platform-Specific Layers** ([categories/01-core-development/mobile-developer.md:60-67]())
- **iOS**: Follows Human Interface Guidelines (HIG) for iOS 17+, utilizing native gestures and haptic feedback.
- **Android**: Implements Material Design 3 for Android 14+, supporting dynamic type and scaling.

**Sources**: [categories/01-core-development/mobile-developer.md:20-21](), [categories/01-core-development/mobile-developer.md:150-157](), [categories/01-core-development/mobile-developer.md:60-67]()

---

## Performance Standards and Metrics

The agent enforces strict performance benchmarks to ensure a "native-quality" feel.

| Metric | Target | Monitoring / Implementation |
|--------|--------|-----------------------------|
| **Cold Start** | < 1.5 seconds | Lazy loading, code splitting |
| **Memory** | < 120MB baseline | LeakCanary, Instruments profiling |
| **Battery** | < 4% per hour | Background task optimization |
| **Frame Rate** | 120 FPS (ProMotion) | 60 FPS minimum for all devices |
| **Touch Latency**| < 16ms | Native gesture handling |
| **App Size** | < 40MB initial | ProGuard/R8, Asset catalogs |

**Sources**: [categories/01-core-development/mobile-developer.md:26-37](), [categories/01-core-development/mobile-developer.md:74-76](), [categories/01-core-development/mobile-developer.md:84-85]()

---

## Native Module and Offline Integration

The agent integrates deep native capabilities and handles complex offline data synchronization.

### Native Module Capabilities
- **Security**: Local storage encryption via `Keychain` (iOS) and `EncryptedSharedPreferences` (Android) ([categories/01-core-development/mobile-developer.md:45]()).
- **Biometrics**: Face ID, Touch ID, and Android Fingerprint integration ([categories/01-core-development/mobile-developer.md:42]()).
- **Hardware**: BLE connectivity, GPS, Accelerometer, and Gyroscope access ([categories/01-core-development/mobile-developer.md:41-44]()).
- **Background**: `WorkManager` for Android and background services for iOS ([categories/01-core-development/mobile-developer.md:46]()).

### Offline-First Architecture
The agent implements robust offline synchronization patterns ([categories/01-core-development/mobile-developer.md:49-58]()):
- **Local DB**: Uses `SQLite`, `Realm`, or `WatermelonDB`.
- **Sync Strategy**: Implements action queues, conflict resolution (last-write-wins or vector clocks), and delta sync mechanisms.
- **Resilience**: Exponential backoff with jitter for retries and cache invalidation policies (TTL/LRU).

**Sources**: [categories/01-core-development/mobile-developer.md:41-46](), [categories/01-core-development/mobile-developer.md:49-58]()

---

## Communication Protocol

The `mobile-developer` agent follows the mandatory context-query pattern.

### Context Request
Upon invocation, the agent must query the `context-manager` to establish the environment constraints:

```json
{
  "requesting_agent": "mobile-developer",
  "request_type": "get_mobile_context",
  "payload": {
    "query": "Mobile app context required: target platforms (iOS 18+, Android 15+), minimum OS versions, existing native modules, performance benchmarks, and deployment configuration."
  }
}
```
**Sources**: [categories/01-core-development/mobile-developer.md:107-115]()

### Progress Reporting
During development, the agent provides updates on platform-specific progress:

```json
{
  "agent": "mobile-developer",
  "status": "developing",
  "platform_progress": {
    "shared": ["Core logic", "API client"],
    "ios": ["Native navigation", "Face ID"],
    "android": ["Material 3", "Biometric auth"],
    "testing": ["Unit tests", "E2E tests"]
  }
}
```
**Sources**: [categories/01-core-development/mobile-developer.md:168-179]()

---

## Testing and Deployment

### Testing Methodology
- **Unit/Integration**: `Jest` for business logic; `XCTest` and `Espresso` for native modules ([categories/01-core-development/mobile-developer.md:70-73]()).
- **E2E**: `Detox`, `Maestro`, or `Patrol` ([categories/01-core-development/mobile-developer.md:72]()).
- **Profiling**: `Flipper` or `DevTools` for memory and performance ([categories/01-core-development/mobile-developer.md:74-75]()).

### Deployment Pipeline
The agent configures automated pipelines using `Fastlane`, `Codemagic`, or `Bitrise` ([categories/01-core-development/mobile-developer.md:90]()). It handles:
- **Code Signing**: Automatic provisioning for iOS and Keystore management for Android ([categories/01-core-development/mobile-developer.md:80-81]()).
- **Distribution**: `TestFlight` and `Firebase App Distribution` ([categories/01-core-development/mobile-developer.md:91]()).
- **Monitoring**: `Sentry` or `Firebase Crashlytics` for crash reporting ([categories/01-core-development/mobile-developer.md:93]()).

**Sources**: [categories/01-core-development/mobile-developer.md:70-75](), [categories/01-core-development/mobile-developer.md:80-81](), [categories/01-core-development/mobile-developer.md:90-93]()

---

