<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · page 3 Platform Guides · fetched 2026-11-13 -->

# Platform Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/android/GUIDE.md](platforms/android/GUIDE.md)
- [platforms/ios/GUIDE.md](platforms/ios/GUIDE.md)

</details>



## Purpose and Scope

The Platform Guides section provides a high-level overview of the Android and iOS device subtrees supported by `mobilerun_core`. It outlines the connection backends available for each operating system—spanning cloud infrastructure, local device bridges, and direct HTTP portal interfaces—and routes agents and operators to the granular platform-specific and recovery documentation.

For deep technical specifications, API parameters, and step-by-step troubleshooting, refer to the child pages:
- Android Platform: `platforms/android/GUIDE.md`
- iOS Platform: `platforms/ios/GUIDE.md`

Sources: `platforms/android/GUIDE.md:1-19`[], `platforms/ios/GUIDE.md:1-21`[]

---

## 3.1 Android Platform

The Android mobile harness enables AI agents to control physical or virtual Android devices through `mobilerun_core` [platforms/android/GUIDE.md:6-9](). Depending on the environment, the harness classifies connections into four primary backends: **Cloud**, **ADB + Portal**, **ADB-only**, and **Portal HTTP-only** [platforms/android/GUIDE.md:112-120](). 

Cloud devices operate remotely via API keys and device IDs [platforms/android/GUIDE.md:122-124](). Local environments utilize Android Debug Bridge (ADB) to communicate with the device, automatically leveraging the public Portal app (`com.mobilerun.portal`) when installed to enhance accessibility tree reads and interaction fidelity [platforms/android/GUIDE.md:16-17, 116-117](). When the Portal app is absent or unreachable, the harness falls back gracefully to ADB-native commands [platforms/android/GUIDE.md:118](). For direct network-based control without ADB, the Portal HTTP-only backend communicates via specific HTTP endpoints and bearer tokens [platforms/android/GUIDE.md:119]().

For detailed endpoint contracts, JSON payloads, port forwarding instructions, failure taxonomies, and accessibility service recovery, see the Android platform subtree (`platforms/android/GUIDE.md`).

Sources: `platforms/android/GUIDE.md:6-121`[]

---

## 3.2 iOS Platform

The iOS mobile harness provides device and simulator control for Apple platforms through `mobilerun_core` [platforms/ios/GUIDE.md:2-9](). Similar to Android, it supports remote execution via Mobilerun Cloud (`backend="cloud"`) as well as local execution via the `local-ios-http` backend communicating with the `ios-portal` application contract [platforms/ios/GUIDE.md:15-18]().

Local iOS workflows must navigate distinct port ranges (such as `6643-6652` for the iOS Portal app vs. `8080-8089` for host-side servers like `mobilerun-ios`) and manage tooling such as `iproxy` and Xcode project destinations [platforms/ios/GUIDE.md:84-140](). 

For comprehensive port probing instructions, simulator versus physical device setup, XCTest session management, and app-blocked handling, see the iOS platform subtree (`platforms/ios/GUIDE.md`).

Sources: `platforms/ios/GUIDE.md:2-140`[]

---

## Platform Backend Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Cloud["Cloud Device"]
        AndroidDevice["Android Device"]
        IOSDevice["iOS Device"]
    end

    subgraph "Code Entity Space"
        MR["Mobilerun() [mobilerun_core]"]
        CloudBackend["backend='cloud'"]
        AndroidAdb["backend='local-android-adb'"]
        AndroidHttp["backend='local-android-http'"]
        IOSHttp["backend='local-ios-http'"]
        
        AndroidGuide["platforms/android/GUIDE.md"]
        IOSGuide["platforms/ios/GUIDE.md"]
    end

    Cloud --> MR --> CloudBackend
    AndroidDevice --> MR --> AndroidAdb
    AndroidDevice --> MR --> AndroidHttp
    IOSDevice --> MR --> IOSHttp

    AndroidAdb -.-> AndroidGuide
    AndroidHttp -.-> AndroidGuide
    IOSHttp -.-> IOSGuide
```
*Figure 1: Relationship between high-level platform targets, the `mobilerun_core.Mobilerun` connection methods, backends, and their respective documentation guides.*

Sources: `platforms/android/GUIDE.md:20-40`[], `platforms/ios/GUIDE.md:22-38`[]

---

