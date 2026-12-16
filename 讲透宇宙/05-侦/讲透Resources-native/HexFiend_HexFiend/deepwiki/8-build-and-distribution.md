<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 8 Build and Distribution · fetched 2026-11-16 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + CodeSign.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + CodeSign.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Documentation Generation.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Documentation Generation.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework Tests.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework Tests.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework_iOS.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework_iOS.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiendling.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiendling.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme)
- [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme](HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme)
- [app/Notarization.entitlements](app/Notarization.entitlements)
- [app/tcl/build.sh](app/tcl/build.sh)
- [dist.sh](dist.sh)

</details>



This document provides technical details about the build system and distribution mechanisms for Hex Fiend. It covers the Xcode project configuration, build schemes, codesigning, notarization, and distribution processes for both direct distribution and Mac App Store deployment.

## Build Configuration

Hex Fiend uses a standard Xcode project with multiple build configurations and schemes for different development and distribution scenarios.

### Build Schemes

The Hex Fiend project includes several shared Xcode schemes for different purposes:

| Scheme | Purpose | Configuration | Debug Menu | Code Signing |
|--------|---------|---------------|------------|--------------|
| Debug | Development | Debug | Enabled | Not required |
| Debug + CodeSign | Development with signing | Debug+CodeSign | Enabled | Required |
| Debug + UnitTests | Testing | Debug+UnitTests | Enabled | Not required |
| Release | Standard release | Release | Disabled | Not required |
| Release + CodeSign | Distributable release | Release+CodeSign | Disabled | Required |
| Release + MAS | Mac App Store release | Release+MAS | Disabled | Required |
| Framework Only (Debug) | Framework development | Debug | N/A | Not required |
| Framework Only (Release) | Framework distribution | Release | N/A | Not required |
| HexFiendling | Sample app development | Debug/Release | N/A | Not required |
| Documentation Generation | Generate documentation | Debug | N/A | Not required |

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + CodeSign.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiendling.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Documentation Generation.xcscheme]()

### Build Configuration Relationships

```mermaid
flowchart TD
    subgraph "Development Configurations"
        direction LR
        Debug["Debug"]
        DebugCodeSign["Debug+CodeSign"]
        DebugUnitTests["Debug+UnitTests"]
    end

    subgraph "Distribution Configurations"
        direction LR
        Release["Release"] 
        ReleaseCodeSign["Release+CodeSign"]
        ReleaseMAS["Release+MAS"]
    end

    subgraph "Framework Configurations"
        direction LR
        FrameworkDebug["Framework-Only Debug"]
        FrameworkRelease["Framework-Only Release"]
        FrameworkiOS["Framework iOS"]
    end

    Debug --> Release
    DebugCodeSign --> ReleaseCodeSign
    DebugUnitTests --"After Testing"--> Release
    Release --> ReleaseCodeSign
    ReleaseCodeSign --"Direct Distribution"--> DMG["DMG Package"]
    ReleaseMAS --"App Store Distribution"--> MAS["Mac App Store"]
    
    FrameworkDebug --> FrameworkRelease
    FrameworkRelease --"Integration"--> OtherApps["Third-Party Apps"]
```

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release + CodeSign.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Release+MAS.xcscheme]()

## Dependencies and Build Process

Hex Fiend depends on a few key components that are either built during the build process or included as part of the project.

### TCL Framework

Hex Fiend uses TCL (Tool Command Language) for its binary template system. The TCL framework is built using a custom build script.

```mermaid
flowchart LR
    subgraph "TCL Build Process"
        Download["Download TCL 8.6.13"] --> Extract["Extract Source"]
        Extract --> Configure["Configure Build"]
        Configure --> BuildUniversal["Build Universal Binary\n(arm64 + x86_64)"]
        BuildUniversal --> FixInstallName["Fix Framework Install Name"]
        FixInstallName --> CleanupFiles["Remove Problematic Files"]
    end
    
    CleanupFiles --> Framework["Tcl.framework"]
    Framework --> AppBundle["Hex Fiend.app Bundle"]
```

Sources: [app/tcl/build.sh]()

### Key Build Components

```mermaid
flowchart TD
    subgraph "Hex Fiend Components"
        App["Hex Fiend.app"]
        Framework["HexFiend.framework"]
        SparkleFramework["Sparkle.framework"]
        TclFramework["Tcl.framework"]
        BinaryTemplates["Binary Template Scripts"]
        AutoupdateApp["Autoupdate.app"]
        Resources["Resources\n(Icons, XIBs, etc.)"]
    end
    
    App --> Framework
    App --> SparkleFramework
    App --> TclFramework
    App --> BinaryTemplates
    App --> Resources
    SparkleFramework --> AutoupdateApp
```

Sources: [dist.sh:61-65]()

## Distribution Process

Hex Fiend uses a distribution script (`dist.sh`) to create signed, notarized packages for distribution outside the Mac App Store. The Mac App Store version is built using the Release+MAS scheme and submitted through App Store Connect.

### Direct Distribution Process

```mermaid
flowchart TD
    subgraph "Build"
        BuildApp["Build With Release+CodeSign Scheme"] --> CodeSignFrameworks["Sign Frameworks\n(Sparkle, TCL, etc.)"]
        CodeSignFrameworks --> CodeSignApp["Sign Application Bundle"]
    end
    
    subgraph "Package"
        CreateFolder["Create Version Folder"] --> CopyFiles["Copy App, Release Notes, License"]
        CopyFiles --> CreateDMG["Create DMG Package"]
        CreateDMG --> SignDMG["Sign DMG Package"]
    end
    
    subgraph "Notarization"
        SubmitNotarization["Submit to Apple Notary Service"] --> WaitApproval["Wait for Approval"]
        WaitApproval --> StapleDMG["Staple Notarization Ticket to DMG"]
    end
    
    BuildApp --> CreateFolder
    SignDMG --> SubmitNotarization
    StapleDMG --> DistributeDMG["Distribute DMG"]
```

Sources: [dist.sh]()

### Distribution Requirements

To build a distributable version of Hex Fiend, you need:

1. Xcode 13 or greater
2. A Developer ID certificate for code signing
3. An App Store Connect account for notarization
4. An app-specific password for notarization (stored in the keychain)

To set up notarization credentials:

```
xcrun notarytool store-credentials HexFiendNotarization --apple-id [APPLEID] --team-id [TEAMID] --password [PASSWORD]
```

Then run the distribution script with your Developer ID certificate name:

```
./dist.sh "Developer ID Application: My Cool Company"
```

Sources: [dist.sh:1-16]()

## Code Signing

Code signing is a critical part of the distribution process. The application must be properly signed to run on modern macOS systems and pass Apple's notarization requirements.

### Signing Components

During the distribution process, several components need to be signed:

1. The main application bundle
2. The Sparkle framework for auto-updates
3. The Autoupdate.app helper inside Sparkle
4. The TCL framework
5. The DMG package itself

The signing process includes timestamps and runtime hardening options to ensure compatibility and security.

```
codesign --timestamp --options runtime -f -s "${CODESIGN}" --deep "${AUTOUPDATEAPP}"
codesign --timestamp --options runtime -f -s "${CODESIGN}" "${SPARKLE}"
codesign --timestamp --options runtime -f -s "${CODESIGN}" "${APP}"
```

Sources: [dist.sh:62-65]()

### Notarization

Notarization is Apple's process for verifying that software distributed outside the Mac App Store doesn't contain malware. The distribution script handles notarization by:

1. Submitting the signed DMG to Apple's notary service
2. Waiting for approval
3. Stapling the notarization ticket to the DMG

```
xcrun notarytool submit "${DMG}" --wait --keychain-profile HexFiendNotarization
xcrun stapler staple "${DMG}"
```

Sources: [dist.sh:77-78]()

## Framework Distribution

Hex Fiend also provides its core functionality as a framework that can be integrated into other applications. The framework is built using the Framework Only schemes.

The framework is available for both macOS and iOS, allowing for integration in different types of applications.

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Debug).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Framework Only (Release).xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework_iOS.xcscheme]()

## Testing

Unit tests are incorporated into the build process through the Debug + UnitTests scheme. This allows developers to validate changes before committing or distributing the application.

Sources: [HexFiend_2.xcodeproj/xcshareddata/xcschemes/Debug + UnitTests.xcscheme](), [HexFiend_2.xcodeproj/xcshareddata/xcschemes/HexFiend_Framework Tests.xcscheme]()

## Ignored Files

The project includes a `.gitignore` file that specifies which files should not be tracked by version control:

- macOS metadata (.DS_Store)
- Xcode user-specific files
- Build outputs (DerivedData)
- TCL build artifacts

These files are typically generated during the build process or are user-specific and should not be committed to the repository.

Sources: [.gitignore]()

---

