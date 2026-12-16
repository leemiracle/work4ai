<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Building for iOS · fetched 2026-11-25 -->

# Building Examples for iOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-ios.sh](examples/build-and-deploy-ios.sh)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document describes the process of building and deploying the TEN VAD example application (`ten_vad_demo`) on iOS devices. It covers Xcode project generation using CMake, framework configuration, code signing setup, and device deployment. For building examples on other Apple platforms, see [Building Examples for macOS](#7.2.2).

**Note:** The iOS build is designed for physical devices only. The prebuilt framework at `lib/iOS/ten_vad.framework` targets ARM64 architecture and does not support the iOS Simulator or iPad devices.

---

## Prerequisites

The following tools must be installed on your development machine:

| Tool | Verified Version | Purpose |
|------|------------------|---------|
| **Xcode** | 15.2 | iOS SDK, compiler toolchain, and IDE |
| **CMake** | 3.19.2 | Xcode project generation |
| **macOS** | - | Required host platform for iOS development |

**Sources:** [README.md:665-668]()

---

## Build Process Overview

The iOS build process follows these stages:

```mermaid
flowchart TD
    Start["Developer invokes<br/>build-and-deploy-ios.sh"]
    CMake["CMake generates<br/>ten_vad_demo.xcodeproj"]
    Xcode["Open project in Xcode IDE"]
    Framework["Drag ten_vad.framework<br/>to project configuration"]
    Signing["Configure code signing:<br/>- Bundle Identifier<br/>- Provisioning Profile<br/>- Development Team"]
    Select["Select ten_vad_demo target<br/>and physical iOS device"]
    Build["Build project in Xcode"]
    Deploy["Deploy to device"]
    
    Start --> CMake
    CMake --> Xcode
    Xcode --> Framework
    Framework --> Signing
    Signing --> Select
    Select --> Build
    Build --> Deploy
    
    style CMake fill:#f9f9f9
    style Framework fill:#f9f9f9
    style Signing fill:#f9f9f9
    style Build fill:#f9f9f9
```

**Sources:** [README.md:671-715](), [examples/CMakeLists.txt:32-42]()

---

## Generating the Xcode Project

### Executing the Build Script

Navigate to the `examples` directory and run the iOS build script:

```bash
cd ./examples
./build-and-deploy-ios.sh
```

This script invokes CMake with iOS-specific toolchain settings to generate an Xcode project file at `examples/build-ios/ten_vad_demo.xcodeproj`.

**Sources:** [README.md:671-682]()

### CMake Configuration for iOS

The CMake configuration in [examples/CMakeLists.txt:32-42]() defines iOS-specific build settings:

```mermaid
graph TB
    subgraph CMake["CMakeLists.txt iOS Configuration"]
        Target["ten_vad_demo executable"]
        Framework["ten_vad.framework linkage"]
        Props["Xcode target properties"]
    end
    
    subgraph Props_Detail["Xcode Attributes"]
        FRAMEWORK_SEARCH["FRAMEWORK_SEARCH_PATHS<br/>${ROOT}/lib/iOS"]
        RUNPATH["LD_RUNPATH_SEARCH_PATHS<br/>@executable_path/Frameworks"]
        SIGN_STYLE["CODE_SIGN_STYLE: Manual"]
        TEAM["DEVELOPMENT_TEAM<br/>(user-provided)"]
        BUNDLE["PRODUCT_BUNDLE_IDENTIFIER<br/>com.yourcompany.ten_vad_demo"]
        PLATFORM["SUPPORTED_PLATFORMS: iphoneos"]
        ARCH["ARCHS: arm64"]
    end
    
    Target --> Framework
    Target --> Props
    Props --> Props_Detail
    
    style Framework fill:#f9f9f9
    style Props_Detail fill:#f9f9f9
```

Key CMake directives:

| Property | Value | Purpose |
|----------|-------|---------|
| `XCODE_ATTRIBUTE_FRAMEWORK_SEARCH_PATHS` | `${ROOT}/lib/iOS` | Framework discovery path |
| `XCODE_ATTRIBUTE_LD_RUNPATH_SEARCH_PATHS` | `@executable_path/Frameworks` | Runtime framework loading |
| `XCODE_ATTRIBUTE_CODE_SIGN_STYLE` | `Manual` | User controls code signing |
| `XCODE_ATTRIBUTE_SUPPORTED_PLATFORMS` | `iphoneos` | Physical device only |
| `XCODE_ATTRIBUTE_ARCHS` | `arm64` | 64-bit ARM architecture |

**Sources:** [examples/CMakeLists.txt:32-42]()

---

## Xcode Project Configuration

### Opening the Project

After CMake generation, open the Xcode project:

```bash
cd ./build-ios
open ./ten_vad_demo.xcodeproj
```

Alternatively, launch Xcode and open the project file manually.

**Sources:** [README.md:686]()

### Target Selection and Scheme Configuration

1. Select the **ten_vad_demo** target from the target dropdown
2. Configure the run scheme: **Product → Scheme → Edit Scheme**
3. Under the **Run** action, set the **Build Configuration** to **Release**
4. Select your physical iOS device from the device dropdown (not "Simulator")

![Target Selection](https://github.com/TEN-framework/ten-vad/raw/main/examples/images/ios_image_1.jpg)

**Sources:** [README.md:688-690]()

### Framework Integration

The `ten_vad.framework` must be embedded in the application bundle:

```mermaid
graph LR
    Src["lib/iOS/ten_vad.framework"]
    Target["TARGETS → ten_vad_demo"]
    General["General tab"]
    Section["Frameworks, Libraries,<br/>and Embedded Content"]
    Action["Drag framework or<br/>use '+' button"]
    Embed["Set to 'Embed & Sign'"]
    
    Src --> Action
    Target --> General
    General --> Section
    Section --> Action
    Action --> Embed
    
    style Src fill:#f9f9f9
    style Embed fill:#f9f9f9
```

**Steps:**

1. Navigate to **TARGETS → ten_vad_demo → General**
2. Locate the **Frameworks, Libraries, and Embedded Content** section
3. Drag `lib/iOS/ten_vad.framework` into this section, **OR**
   - Click the **+** button
   - Select **Add Other... → Add Files...**
   - Navigate to `lib/iOS/ten_vad.framework` and add it
4. Set the embedding mode to **Embed & Sign**

**Critical Note:** If this step is omitted, the application will crash at launch with the error:

```
dyld: Library not loaded: @rpath/ten_vad.framework/ten_vad
```

![Framework Integration](https://github.com/TEN-framework/ten-vad/raw/main/examples/images/ios_image_2.png)

**Sources:** [README.md:692-700]()

---

## Code Signing Configuration

iOS requires proper code signing for deployment to physical devices. Configure the following settings:

### Bundle Identifier

**Location:** **TARGETS → ten_vad_demo → Signing & Capabilities → Signing**

1. Modify the **Bundle Identifier** from `com.yourcompany.ten_vad_demo` to your organization's identifier
2. This must match your Apple Developer account's registered App ID

**Sources:** [README.md:702-706](), [examples/CMakeLists.txt:39]()

### Provisioning Profile

**Location:** **TARGETS → ten_vad_demo → Signing & Capabilities → Signing**

1. Select an appropriate **Provisioning Profile** from the dropdown
2. The profile must include the Bundle Identifier and target device UDID
3. Ensure **Signing Certificate** matches the profile

**Sources:** [README.md:702-708]()

### Code Signing Identity

**Location:** **TARGETS → ten_vad_demo → Build Settings → Signing → Code Signing Identity**

1. Set the **Code Signing Identity** to your developer certificate
2. Common values:
   - `iPhone Developer` (for development)
   - `iPhone Distribution` (for App Store/Enterprise)

```mermaid
graph TB
    subgraph Signing["Code Signing Configuration"]
        Bundle["Bundle Identifier<br/>com.yourcompany.ten_vad_demo"]
        Profile["Provisioning Profile<br/>(includes device UDID)"]
        Cert["Code Signing Identity<br/>(developer certificate)"]
    end
    
    subgraph CMake_Set["CMake Defaults"]
        CMake_Bundle["PRODUCT_BUNDLE_IDENTIFIER"]
        CMake_Style["CODE_SIGN_STYLE: Manual"]
        CMake_Team["DEVELOPMENT_TEAM"]
    end
    
    CMake_Bundle --> Bundle
    CMake_Style --> Profile
    CMake_Team --> Cert
    
    Bundle --> Valid["Valid Configuration"]
    Profile --> Valid
    Cert --> Valid
    
    style Valid fill:#f9f9f9
```

**Sources:** [README.md:702-712](), [examples/CMakeLists.txt:37-39]()

---

## Building and Running

### Device Build

1. Ensure your iOS device is connected via USB
2. Select the device from the device dropdown in Xcode
3. Press **⌘R** (Command+R) or click the **Run** button
4. Xcode will build the project, code sign the binary, and deploy to the device
5. The application will launch automatically on the device

**Sources:** [README.md:714]()

### Build Artifacts

Upon successful build, the following artifacts are generated:

| Artifact | Location | Description |
|----------|----------|-------------|
| **ten_vad_demo.app** | `build-ios/Release-iphoneos/` | Application bundle |
| **ten_vad_demo** | `build-ios/Release-iphoneos/ten_vad_demo.app/` | Executable binary |
| **ten_vad.framework** | `build-ios/Release-iphoneos/ten_vad_demo.app/Frameworks/` | Embedded framework |

### Output Execution

The demo application processes the audio file [examples/main.c]() references and executes the VAD processing loop. On iOS, output is written to the application's documents directory or can be viewed via Xcode console logs.

**Sources:** [examples/CMakeLists.txt:17]()

---

## Architecture and Platform Constraints

### Supported Architecture

The iOS framework is built exclusively for ARM64:

| Architecture | Support | Framework Slice |
|--------------|---------|-----------------|
| **arm64** (iPhone 5s+) | ✅ Supported | `lib/iOS/ten_vad.framework` |
| **armv7** (iPhone 5c and earlier) | ❌ Not supported | - |
| **x86_64** (Simulator) | ❌ Not supported | - |

**Sources:** [examples/CMakeLists.txt:41](), [README.md:298]()

### Device-Only Limitation

The prebuilt framework **does not support the iOS Simulator**. The CMakeLists.txt explicitly sets:

```cmake
XCODE_ATTRIBUTE_SUPPORTED_PLATFORMS "iphoneos"
```

This restricts builds to physical devices. To build for the simulator, you would need to cross-compile the TEN VAD core library for x86_64 or arm64 simulator architectures (not covered in this distribution).

**Sources:** [examples/CMakeLists.txt:40](), [README.md:298]()

---

## Framework Search Path Resolution

The runtime framework loading mechanism:

```mermaid
graph LR
    Executable["ten_vad_demo<br/>executable"]
    RPATH["@executable_path/Frameworks<br/>(LD_RUNPATH_SEARCH_PATHS)"]
    Bundle["ten_vad_demo.app/Frameworks/<br/>ten_vad.framework"]
    Dylib["ten_vad.framework/ten_vad<br/>(dynamic library)"]
    
    Executable -->|"Load framework"| RPATH
    RPATH -->|"Resolve path"| Bundle
    Bundle -->|"Load binary"| Dylib
    
    style RPATH fill:#f9f9f9
    style Bundle fill:#f9f9f9
```

The `XCODE_ATTRIBUTE_LD_RUNPATH_SEARCH_PATHS` property set to `@executable_path/Frameworks` ensures the framework is discovered at runtime within the application bundle.

**Sources:** [examples/CMakeLists.txt:36]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **dyld: Library not loaded** | Framework not embedded | Add framework to "Embed & Sign" |
| **Code signing failed** | Invalid certificate/profile | Verify Bundle ID, provisioning profile |
| **Unsupported architecture** | Building for simulator | Select physical device only |
| **Build configuration error** | Scheme set to Debug | Use Release configuration |
| **Framework not found at runtime** | Incorrect RPATH | Verify framework is in `Frameworks/` directory |

### Verification Steps

After Xcode project generation, verify:

1. **Framework linkage:** [examples/CMakeLists.txt:33]() links `lib/iOS/ten_vad.framework`
2. **Framework search path:** Check that `FRAMEWORK_SEARCH_PATHS` includes `lib/iOS`
3. **Runpath search:** Confirm `LD_RUNPATH_SEARCH_PATHS` is `@executable_path/Frameworks`
4. **Code signing:** All three signing elements (Bundle ID, Profile, Identity) are configured

**Sources:** [README.md:692-714](), [examples/CMakeLists.txt:32-42]()

---

## Source Code References

The iOS example is built from:

- **Main source:** [examples/main.c]() - C implementation that calls TEN VAD API
- **C API header:** [include/ten_vad.h]() - Function declarations for `ten_vad_create`, `ten_vad_process`, `ten_vad_destroy`
- **CMake configuration:** [examples/CMakeLists.txt:32-42]() - iOS-specific build settings
- **Build script:** `examples/build-and-deploy-ios.sh` - CMake invocation wrapper

**Sources:** [examples/CMakeLists.txt:17-18](), [README.md:671-715]()

---

## Related Documentation

- For macOS framework builds: See [Building Examples for macOS](#7.2.2)
- For Android shared library builds: See [Building Examples for Android](#7.2.4)
- For C API reference: See [C API Reference](#4.1)
- For build prerequisites: See [Build Prerequisites](#7.1)

---

