<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 3 Mobile Application Patching · fetched 2026-11-16 -->

# Mobile Application Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/utils/patchers/__init__.py](objection/utils/patchers/__init__.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [objection/utils/patchers/github.py](objection/utils/patchers/github.py)
- [tests/commands/test_mobile_packages.py](tests/commands/test_mobile_packages.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)
- [tests/utils/patchers/test_github.py](tests/utils/patchers/test_github.py)

</details>



## Purpose and Scope

This document provides a high-level overview of how `objection` patches Android APKs and iOS IPAs with the Frida Gadget (`libfrida-gadget.so` and `FridaGadget.dylib`) for runtime instrumentation without requiring a rooted or jailbroken device. The patching framework orchestrates binary extraction, architecture mapping, code/library injection, configuration injection, and package rebuilding/signing.

This is a parent page. For deep technical details on the toolchains, lifecycles, and step-by-step injection procedures, see the child pages:
- [Android APK Patching](#3.1)
- [iOS IPA Patching](#3.2)

Sources: [objection/commands/mobile_packages.py:13-96](), [objection/commands/mobile_packages.py:99-235]()

## Patching Pipeline Overview

The high-level patching pipeline abstracts platform differences by downloading the appropriate Frida Gadget binary via `Github` API clients (`AndroidGadget` and `IosGadget`), extracting the application bundle, injecting initialization vectors or load commands, and repacking the binary for deployment.

```mermaid
flowchart TD
    Start["User Input\n(Source APK/IPA)"] --> Detect["Determine Platform\n& Architecture"]
    Detect --> Android["Android APK Pipeline"]
    Detect --> iOS["iOS IPA Pipeline"]
    
    Android --> GetAGadget["Download AndroidGadget\n(AndroidGadget.download)"]
    GetAGadget --> RunAPatcher["AndroidPatcher Lifecycle\n(apktool, smali inject, sign)"]
    RunAPatcher --> FinalAndroid["Patched APK"]
    
    iOS --> GetIGadget["Download IosGadget\n(IosGadget.download)"]
    GetIGadget --> RunIPatcher["IosPatcher Lifecycle\n(extract, insert_dylib, codesign)"]
    RunIPatcher --> FinaliOS["Patched IPA"]
```

Sources: [objection/commands/mobile_packages.py:13-96](), [objection/commands/mobile_packages.py:99-235](), [objection/utils/patchers/android.py:19-180](), [objection/utils/patchers/ios.py:17-134]()

## Android APK Patching

Android APK patching is managed by `AndroidPatcher` and `AndroidGadget` inside `objection/utils/patchers/android.py`. The process involves resolving external tool dependencies (`apktool`, `aapt`, `apksigner`, `zipalign`, `adb`), decoding the package, injecting `System.loadLibrary("frida-gadget")` into the application's smali startup path, inserting optional security configurations, rebuilding via `apktool`, and signing the resulting package with objection's internal keystore (`objection.jks`).

For comprehensive step-by-step details, tool requirements, and smali injection workflows, see [Android APK Patching](#3.1).

Sources: [objection/utils/patchers/android.py:18-262](), [objection/commands/mobile_packages.py:99-235]()

## iOS IPA Patching

iOS IPA patching is coordinated by `IosPatcher` and `IosGadget` in `objection/utils/patchers/ios.py`. Because of platform restrictions, iOS patching requires macOS along with specific tool dependencies (`insert_dylib`, `applesign`, `codesign`, `security`). The process verifies provisioning profiles, extracts the IPA, locates the target Mach-O binary via `Info.plist`, injects the `FridaGadget.dylib` load command into the binary, re-signs all dylibs and executables, and repackages the archive.

For complete details on provisioning resolution, binary targeting, and re-signing workflows, see [iOS IPA Patching](#3.2).

Sources: [objection/utils/patchers/ios.py:17-268](), [objection/commands/mobile_packages.py:13-96]()

---

