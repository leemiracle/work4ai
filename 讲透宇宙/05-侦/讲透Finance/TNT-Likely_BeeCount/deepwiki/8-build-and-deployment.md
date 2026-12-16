<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 8 Build and Deployment · fetched 2026-11-12 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [ios/.gitignore](ios/.gitignore)
- [ios/ExportOptions.plist.template](ios/ExportOptions.plist.template)
- [ios/Podfile](ios/Podfile)
- [lib/pages/settings/about_page.dart](lib/pages/settings/about_page.dart)

</details>



## Purpose and Scope

This document provides an overview of BeeCount's build and deployment infrastructure, covering the CI/CD pipeline, build variants, signing strategies, and artifact generation. The build system supports both Android and iOS platforms with parallel build jobs, automated release creation, and flexible configuration injection. For detailed information about specific components, see:
- Native platform integration: [Native Platform Integration](#6)
- Cloud configuration: [Cloud Synchronization](#5)

The build system is designed to support multiple deployment scenarios:
- **Automated releases** via Git tag pushes to `main` branch
- **Manual test builds** via GitHub Actions workflow dispatch
- **Development builds** with debug flavors for local testing
- **Production builds** with release signing and code optimization

## Build Architecture Overview

BeeCount's build system is orchestrated through GitHub Actions workflows defined in [.github/workflows/release.yml:1-479](). The architecture follows a multi-stage pipeline with parallel Android and iOS builds, environment-specific configuration injection, and conditional release creation.

| Component | Technology | Purpose |
|-----------|-----------|---------|
| CI/CD Platform | GitHub Actions | Automates build, test, and release processes |
| Android Build | Gradle 8.x + Flutter 3.27.3 | Produces APK and AAB artifacts |
| iOS Build | Xcode + Flutter 3.27.3 | Produces unsigned .ipa and .app.zip artifacts |
| Code Obfuscation | ProGuard/R8 | Optimizes and protects Android release builds |
| Configuration Injection | `--dart-define` flags | Injects environment variables at compile time |

**Sources:** [.github/workflows/release.yml:1-479]()

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        GitTag["Git Tag Push<br/>(refs/tags/*)"]
        ManualDispatch["workflow_dispatch<br/>(Manual Trigger)"]
    end
    
    subgraph "Workflow Inputs (Manual Only)"
        TagInput["tag_name<br/>default: manual-&lt;sha&gt;"]
        ReleaseNameInput["release_name<br/>default: tag_name"]
        PrereleaseFlag["prerelease<br/>default: false"]
        CreateReleaseFlag["create_release<br/>default: true"]
    end
    
    subgraph "Safety Gate"
        CheckBranch["check-branch job<br/>github.ref_name == 'main'"]
    end
    
    subgraph "Parallel Build Jobs"
        AndroidJob["android job<br/>ubuntu-latest"]
        iOSJob["ios job<br/>macos-latest"]
    end
    
    subgraph "Android Build Steps"
        AndroidSetup["Setup:<br/>Java 17, Android SDK<br/>Flutter 3.27.3"]
        AndroidSigning["Signing Setup:<br/>key.properties or<br/>CI fallback keystore"]
        AndroidBuildAPK["flutter build apk<br/>--release --flavor prod"]
        AndroidBuildAAB["flutter build appbundle<br/>--release --flavor prod"]
        AndroidArtifacts["Upload Artifacts:<br/>beecount-VERSION.apk<br/>beecount-VERSION.aab"]
    end
    
    subgraph "iOS Build Steps"
        iOSSetup["Setup:<br/>Flutter 3.27.3"]
        iOSBuildRelease["flutter build ios<br/>--release --no-codesign"]
        iOSBuildSimulator["flutter build ios<br/>--debug --simulator"]
        iOSPackage["Package:<br/>.app → .app.zip<br/>.app → .ipa"]
        iOSArtifacts["Upload Artifacts:<br/>beecount-VERSION-iphoneos.app.zip<br/>beecount-VERSION-unsigned.ipa<br/>beecount-VERSION-iphonesimulator.app.zip"]
    end
    
    subgraph "Release Job"
        DownloadArtifacts["Download all artifacts"]
        GenerateNotes["Generate release notes<br/>git log PREV_TAG..HEAD"]
        CheckCreateRelease{"create_release<br/>== true?"}
        PublishRelease["softprops/action-gh-release<br/>Attach APK/AAB/IPA<br/>Set prerelease flag"]
        SkipRelease["Skip release<br/>Artifacts only"]
    end
    
    GitTag --> CheckBranch
    ManualDispatch --> TagInput
    ManualDispatch --> ReleaseNameInput
    ManualDispatch --> PrereleaseFlag
    ManualDispatch --> CreateReleaseFlag
    ManualDispatch --> CheckBranch
    
    CheckBranch -->|Pass| AndroidJob
    CheckBranch -->|Pass| iOSJob
    
    AndroidJob --> AndroidSetup
    AndroidSetup --> AndroidSigning
    AndroidSigning --> AndroidBuildAPK
    AndroidBuildAPK --> AndroidBuildAAB
    AndroidBuildAAB --> AndroidArtifacts
    
    iOSJob --> iOSSetup
    iOSSetup --> iOSBuildRelease
    iOSBuildRelease --> iOSBuildSimulator
    iOSBuildSimulator --> iOSPackage
    iOSPackage --> iOSArtifacts
    
    AndroidArtifacts --> DownloadArtifacts
    iOSArtifacts --> DownloadArtifacts
    
    DownloadArtifacts --> GenerateNotes
    GenerateNotes --> CheckCreateRelease
    CheckCreateRelease -->|true| PublishRelease
    CheckCreateRelease -->|false| SkipRelease
```

**Diagram 1: CI/CD Pipeline Flow**

The workflow supports dual trigger modes: automatic tag-based releases and manual test builds. The `check-branch` job [.github/workflows/release.yml:33-45]() enforces that releases only occur from the `main` branch, preventing accidental releases from feature branches. Manual dispatches accept four configuration inputs to control tag naming, release naming, prerelease status, and whether to create a GitHub Release at all [.github/workflows/release.yml:8-24]().

**Sources:** [.github/workflows/release.yml:1-479]()

## Build Variants and Flavors

BeeCount uses Gradle product flavors to support multiple build variants with different application IDs and display names:

```mermaid
graph LR
    subgraph "Flavor Dimension: env"
        Dev["dev flavor<br/>applicationIdSuffix: .dev<br/>app_name: 蜜蜂记账测试版"]
        Prod["prod flavor<br/>no suffix<br/>app_name: 蜜蜂记账"]
    end
    
    subgraph "Build Types"
        Debug["debug<br/>applicationIdSuffix: .debug<br/>minifyEnabled: false"]
        Release["release<br/>signingConfig: release<br/>minifyEnabled: true<br/>shrinkResources: true"]
    end
    
    subgraph "Build Variants (Generated)"
        DevDebug["devDebug<br/>com.example.beecount.dev.debug"]
        DevRelease["devRelease<br/>com.example.beecount.dev"]
        ProdDebug["prodDebug<br/>(ignored by variantFilter)"]
        ProdRelease["prodRelease<br/>com.example.beecount"]
    end
    
    Dev --> DevDebug
    Dev --> DevRelease
    Prod --> ProdDebug
    Prod --> ProdRelease
    
    Debug --> DevDebug
    Debug --> ProdDebug
    Release --> DevRelease
    Release --> ProdRelease
```

**Diagram 2: Build Variant Matrix**

The flavor configuration is defined in [android/app/build.gradle:42-53](). The `dev` flavor appends `.dev` to the application ID, allowing side-by-side installation with production builds. The build system uses a `variantFilter` [android/app/build.gradle:131-136]() to ignore `prodDebug` variants, ensuring that `flutter run` without explicit flavor arguments defaults to `devDebug`.

### Default Flavor Strategy

The `missingDimensionStrategy` [android/app/build.gradle:39]() sets `dev` as the default flavor when no `--flavor` argument is specified. This ensures that Flutter tooling can locate the APK output path without ambiguity during development.

**Sources:** [android/app/build.gradle:29-53](), [android/app/build.gradle:131-136]()

## Signing Configuration

The Android build system implements a three-tier signing fallback strategy to prevent build failures while maintaining security:

```mermaid
graph TD
    LoadKeyProperties["Load key.properties"]
    CheckKeystore{"keystoreProperties['storeFile']<br/>exists?"}
    
    UseProvidedKeystore["Use provided keystore:<br/>storeFile, storePassword<br/>keyAlias, keyPassword"]
    
    GenerateCIKeystore["Generate CI debug keystore:<br/>ci-debug.keystore<br/>keytool -genkey"]
    
    CheckCIKeystoreExists{"ci-debug.keystore<br/>exists?"}
    
    UseCIKeystore["Use CI keystore:<br/>storeFile: ci-debug.keystore<br/>storePassword: android<br/>keyAlias: androiddebugkey"]
    
    CheckHomeDebugKeystore{"~/.android/debug.keystore<br/>exists?"}
    
    UseHomeKeystore["Use home debug keystore:<br/>storeFile: ~/.android/debug.keystore<br/>storePassword: android"]
    
    UnsignedAPK["Unsigned APK<br/>(build succeeds, warning logged)"]
    
    LoadKeyProperties --> CheckKeystore
    CheckKeystore -->|Yes| UseProvidedKeystore
    CheckKeystore -->|No| GenerateCIKeystore
    GenerateCIKeystore --> CheckCIKeystoreExists
    CheckCIKeystoreExists -->|Yes| UseCIKeystore
    CheckCIKeystoreExists -->|No| CheckHomeDebugKeystore
    CheckHomeDebugKeystore -->|Yes| UseHomeKeystore
    CheckHomeDebugKeystore -->|No| UnsignedAPK
```

**Diagram 3: Android Signing Fallback Chain**

### Signing Configuration Tiers

1. **Production Signing (Tier 1):** Uses `key.properties` file with base64-encoded keystore from GitHub Secrets [.github/workflows/release.yml:104-125]()
2. **CI Fallback (Tier 2):** Generates temporary `ci-debug.keystore` using `keytool` if `key.properties` is absent [android/app/build.gradle:66-88]()
3. **Home Debug Fallback (Tier 3):** Uses `~/.android/debug.keystore` if present [android/app/build.gradle:96-102]()
4. **Unsigned Output (Tier 4):** Produces unsigned APK with logged warning [android/app/build.gradle:104]()

The GitHub Actions workflow decodes the `ANDROID_KEYSTORE_BASE64` secret and creates `key.properties` at build time [.github/workflows/release.yml:112-122](). If secrets are missing, the build continues with fallback signing and logs: `"No Android signing secrets provided; will use fallback CI keystore in Gradle"` [.github/workflows/release.yml:124]().

**Sources:** [android/app/build.gradle:55-109](), [.github/workflows/release.yml:104-125]()

## Build-Time Configuration Injection

BeeCount injects environment-specific configuration at compile time using Flutter's `--dart-define` mechanism. This allows different Supabase backends, version tracking, and build metadata without hardcoding values.

### Injected Configuration Variables

| Variable | Source | Purpose | Example |
|----------|--------|---------|---------|
| `SUPABASE_URL` | GitHub Secret | Backend API endpoint | `https://xxx.supabase.co` |
| `SUPABASE_ANON_KEY` | GitHub Secret | Supabase anonymous key | `eyJhbGc...` |
| `CI_VERSION` | Workflow metadata | Display version in app | `v1.2.3` or `manual-a1b2c3d` |
| `GIT_COMMIT` | `${{ github.sha }}` | Full commit SHA for traceability | `a1b2c3d4e5f6...` |
| `BUILD_TIME` | `${{ github.run_id }}` | Build timestamp reference | `1234567890` |

These variables are passed to both `flutter build apk` and `flutter build appbundle` commands:

```bash
flutter build apk --release --flavor prod \
  --dart-define=SUPABASE_URL="$SUPABASE_URL" \
  --dart-define=SUPABASE_ANON_KEY="$SUPABASE_ANON_KEY" \
  --dart-define=CI_VERSION="$CI_VERSION" \
  --dart-define=GIT_COMMIT="$GIT_COMMIT" \
  --dart-define=BUILD_TIME="$BUILD_TIME"
```

The workflow validates Supabase secrets before building [.github/workflows/release.yml:127-130]() and logs their lengths (without exposing values) for debugging [.github/workflows/release.yml:132-137]().

**Sources:** [.github/workflows/release.yml:155-169](), [.github/workflows/release.yml:171-183]()

## Version Management and Artifact Naming

The build system dynamically updates `pubspec.yaml` version before building to embed the release tag in compiled artifacts:

```bash
VERSION='v1.2.3'
CLEAN_VERSION=${VERSION#v}  # Remove 'v' prefix → '1.2.3'
BUILD_NUMBER=${{ github.run_number }}  # Monotonically increasing
sed -i "s/^version: .*/version: ${CLEAN_VERSION}+${BUILD_NUMBER}/" pubspec.yaml
```

This is performed in both Android [.github/workflows/release.yml:139-153]() and iOS [.github/workflows/release.yml:276-290]() jobs, ensuring consistent versioning across platforms.

### Artifact Naming Convention

After building, artifacts are renamed to include version information:

```bash
# Android
mv app-prod-release.apk beecount-${VERSION}.apk
mv app-prod-release.aab beecount-${VERSION}.aab

# iOS
ditto -c -k --sequesterRsrc --keepParent Runner.app beecount-${VERSION}-iphoneos.app.zip
zip -qry beecount-${VERSION}-unsigned.ipa Payload
ditto -c -k --sequesterRsrc --keepParent Runner.app beecount-${VERSION}-iphonesimulator.app.zip
```

The resulting artifacts follow the pattern:
- Android: `beecount-v1.2.3.apk`, `beecount-v1.2.3.aab`
- iOS: `beecount-v1.2.3-iphoneos.app.zip`, `beecount-v1.2.3-unsigned.ipa`, `beecount-v1.2.3-iphonesimulator.app.zip`

**Sources:** [.github/workflows/release.yml:194-209](), [.github/workflows/release.yml:320-349]()

## ProGuard Configuration for Release Builds

Release builds enable code shrinking and obfuscation via ProGuard/R8 [android/app/build.gradle:122-124](). The configuration file [android/app/proguard-rules.pro:1-116]() contains defensive rules to prevent critical runtime components from being obfuscated or removed:

### Protected Components

| Component Category | Classes Protected | Reason |
|-------------------|------------------|---------|
| BroadcastReceivers | `NotificationReceiver`, `NotificationClickReceiver` | AlarmManager notifications [android/app/proguard-rules.pro:1-7]() |
| FileProvider | `androidx.core.content.FileProvider` | APK installation via Intent [android/app/proguard-rules.pro:56-77]() |
| XML Parsers | `android.content.res.XmlBlock`, `org.xmlpull.v1.*` | FileProvider path resolution [android/app/proguard-rules.pro:79-100]() |
| Flutter Plugins | `io.flutter.plugin.common.*`, `com.dexterous.flutterlocalnotifications.*` | MethodChannel communication [android/app/proguard-rules.pro:14-48]() |
| Notification System | `NotificationManager`, `AlarmManager`, `PendingIntent` | Scheduled notification delivery [android/app/proguard-rules.pro:38-45]() |

### Critical Rules for APK Installation

The ProGuard configuration includes extensive protection for APK installation functionality to prevent `IncompatibleClassChangeError` crashes:

```proguard
# Keep XML parser interfaces (critical for FileProvider)
-keep interface android.content.res.XmlResourceParser { *; }
-keep interface org.xmlpull.v1.XmlPullParser { *; }
-keep class android.content.res.XmlBlock { *; }
-keep class android.content.res.XmlBlock$Parser { *; }

# Protect FileProvider authority string resolution
-keep class androidx.core.content.FileProvider { *; }
-keep class androidx.core.content.FileProvider$** { *; }
-keepattributes *Annotation*
```

These rules are documented with comments explaining the rationale, such as `# 防止APK安装器闪退` (Prevent APK installer crashes) and `# 修复IncompatibleClassChangeError` (Fix IncompatibleClassChangeError).

**Sources:** [android/app/proguard-rules.pro:1-116](), [android/app/build.gradle:122-124]()

## Build Output Structure

The build system produces the following artifacts uploaded to GitHub Actions:

```
dist/
├── android/
│   ├── beecount-v1.2.3.apk          # Installable APK for direct distribution
│   └── beecount-v1.2.3.aab          # App Bundle for Google Play upload
└── ios/
    ├── beecount-v1.2.3-iphoneos.app.zip       # Release build (requires manual signing)
    ├── beecount-v1.2.3-unsigned.ipa           # IPA package (unsigned)
    └── beecount-v1.2.3-iphonesimulator.app.zip # Debug simulator build
```

The `release` job [.github/workflows/release.yml:360-479]() downloads all artifacts, generates release notes from git history [.github/workflows/release.yml:441-463](), and conditionally publishes a GitHub Release with attached binaries using `softprops/action-gh-release` [.github/workflows/release.yml:465-478]().

**Sources:** [.github/workflows/release.yml:211-218](), [.github/workflows/release.yml:351-358](), [.github/workflows/release.yml:424-478]()

## Manual Build Workflow

For testing builds without creating releases, the workflow supports manual dispatch with `create_release: false`:

```yaml
workflow_dispatch:
  inputs:
    tag_name: "test-build"
    release_name: "Test Build"
    prerelease: "true"
    create_release: "false"  # Produces artifacts only, no GitHub Release
```

This configuration triggers the full build pipeline but skips the `softprops/action-gh-release` step [.github/workflows/release.yml:466](), allowing developers to download artifacts from the Actions tab without polluting the releases page.

**Sources:** [.github/workflows/release.yml:7-24](), [.github/workflows/release.yml:399-412]()

---

