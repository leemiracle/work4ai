<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 5 Packaging and Deployment · fetched 2026-11-16 -->

# Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/settings/SettingsView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/settings/SettingsView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt)

</details>



The Packaging and Deployment system handles the final stages of APK modification and distribution, providing cryptographic signing capabilities and device deployment functionality. This system enables users to sign modified APKs with custom keystores and deploy them directly to connected Android devices through ADB integration.

For information about APK parsing and modification, see [APK Processing Engine](#4). For configuration of signing and deployment tools, see [Configuration and Settings](#6).

## System Overview

The packaging and deployment system consists of three main components: the APK signing subsystem that handles cryptographic operations, the ADB deployment subsystem that manages device communication, and the packaging UI that provides user interaction interfaces.

### Packaging System Architecture

```mermaid
graph TB
    subgraph "Packaging UI Layer"
        PackagingView["PackagingView<br/>Main Interface"]
        SignatureStatus["SignatureStatus<br/>Certificate Display"]
        SignatureSchemeSection["SignatureSchemeSection<br/>Cert Details"]
        PasswordField["PasswordField<br/>Keystore Password"]
    end
    
    subgraph "Business Logic Layer"
        PackagingViewModel["PackagingViewModel<br/>Operations Controller"]
        ApkSigner["ApkSigner<br/>Signing Operations"]
        AdbDeployer["AdbDeployer<br/>Device Deployment"]
        Keytool["Keytool<br/>Keystore Management"]
    end
    
    subgraph "External Tools Integration"
        ApkVerifier["ApkVerifier<br/>Signature Validation"]
        AndroidSDK["Android SDK<br/>zipalign + tools"]
        ADB["ADB<br/>Device Bridge"]
        Keystore["Keystore Files<br/>.jks/.p12"]
    end
    
    subgraph "Data Sources"
        ApkNode["ApkNode<br/>Target APK Files"]
        DalvikusSettings["DalvikusSettings<br/>Tool Configuration"]
        ZipFile["ZipFile<br/>APK Archive"]
    end
    
    %% UI to Business Logic
    PackagingView --> PackagingViewModel
    SignatureStatus --> ApkSigner
    PasswordField --> Keytool
    
    %% Business Logic Internal
    PackagingViewModel --> ApkSigner
    PackagingViewModel --> AdbDeployer
    PackagingViewModel --> Keytool
    
    %% External Tool Integration
    ApkSigner --> ApkVerifier
    ApkSigner --> AndroidSDK
    ApkSigner --> Keystore
    AdbDeployer --> ADB
    Keytool --> Keystore
    
    %% Data Flow
    ApkNode --> PackagingView
    DalvikusSettings --> PackagingViewModel
    ZipFile --> ApkSigner
    ZipFile --> AdbDeployer
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:1-325]()

## APK Signing System

The APK signing system provides cryptographic signing capabilities using Android's APK signature schemes. The system supports multiple signature versions (V1 through V4) and handles keystore management through the `ApkSigner` and `Keytool` classes.

### Signature Verification Pipeline

```mermaid
flowchart LR
    subgraph "Signature Verification Flow"
        ZipFile["ZipFile<br/>APK Input"]
        ApkVerifier["ApkVerifier.Result<br/>Signature Analysis"]
        SignatureSchemes["Signature Schemes<br/>V1/V2/V3/V3.1/V4/SourceStamp"]
        CertificateInfo["X509Certificate<br/>Signer Details"]
    end
    
    subgraph "UI Display Components"
        SignatureStatus["SignatureStatus<br/>Verification UI"]
        FilterChip["FilterChip<br/>Scheme Status"]
        SignatureSchemeSection["SignatureSchemeSection<br/>Certificate Details"]
    end
    
    ZipFile --> ApkVerifier
    ApkVerifier --> SignatureSchemes
    SignatureSchemes --> CertificateInfo
    
    ApkVerifier --> SignatureStatus
    SignatureSchemes --> FilterChip
    CertificateInfo --> SignatureSchemeSection
```

The signature verification process is implemented in the `SignatureStatus` composable, which uses `ApkVerifier.Result` to analyze APK signatures. The system displays verification status for each signature scheme through `FilterChip` components and presents detailed certificate information via `SignatureSchemeSection`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:201-286](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:288-325]()

### Keystore Management

| Component | Function | Implementation |
|-----------|----------|----------------|
| `keystorePasswordField` | Secure password input | CharArray-based storage for security |
| `getKeystoreInfo()` | Keystore validation | Checks file path and alias configuration |
| `Keytool.createKeystore()` | New keystore creation | Generates signing certificates |
| `PasswordField` | UI password component | Toggleable visibility with validation |

The keystore system manages signing credentials through settings integration. Users configure keystore files and aliases through the settings system, while passwords are handled through secure `CharArray` storage to prevent memory exposure.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:72-112](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt:94-132]()

## ADB Deployment

The ADB deployment system enables direct installation of signed APKs to connected Android devices. The `AdbDeployer` class handles device communication and package management operations.

### Deployment Process

```mermaid
sequenceDiagram
    participant UI as "PackagingView"
    participant VM as "PackagingViewModel"
    participant ADB as "AdbDeployer"
    participant Device as "Android Device"
    
    UI->>VM: Deploy Button Click
    UI->>UI: Set loadingApk state
    VM->>ADB: deployApk(apk, packageName)
    ADB->>Device: ADB install command
    Device-->>ADB: Installation result
    ADB-->>VM: Success/failure callback
    VM-->>UI: Update loading state
    VM-->>UI: Show success snackbar
```

The deployment process begins when users click the deploy button in the `PackagingView`. The system extracts the package name from the `ApkNode` through `getAndroidPackageName()` and passes both the APK file and package identifier to the `AdbDeployer`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:161-179]()

## Packaging User Interface

The packaging UI is organized around collapsible cards that group related functionality. The main interface displays signature settings and individual APK management sections.

### UI Component Structure

```mermaid
graph TB
    subgraph "Main Layout - PackagingView"
        LazyVerticalGrid["LazyVerticalGrid<br/>Adaptive Grid Layout"]
        SignatureCard["CollapseCard<br/>Signature Settings"]
        ApkCards["CollapseCard[]<br/>Per-APK Management"]
    end
    
    subgraph "Signature Settings Card"
        KeystoreFile["SettingRow<br/>keystore_file"]
        KeyAlias["SettingRow<br/>key_alias"]
        PasswordInput["PasswordField<br/>keystorePasswordField"]
        CreateButton["TextButton<br/>Create Keystore"]
    end
    
    subgraph "APK Management Cards"
        SignatureStatusComp["SignatureStatus<br/>Verification Display"]
        SignButton["TextButton<br/>Sign APK"]
        DeployButton["TextButton<br/>Deploy APK"]
        LoadingIndicator["CircularProgressIndicator<br/>Operation Status"]
    end
    
    LazyVerticalGrid --> SignatureCard
    LazyVerticalGrid --> ApkCards
    
    SignatureCard --> KeystoreFile
    SignatureCard --> KeyAlias
    SignatureCard --> PasswordInput
    SignatureCard --> CreateButton
    
    ApkCards --> SignatureStatusComp
    ApkCards --> SignButton
    ApkCards --> DeployButton
    ApkCards --> LoadingIndicator
```

The interface uses `CollapseCard` components to organize functionality into expandable sections. Each APK loaded in the application gets its own management card with signing and deployment controls.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:36-198](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt:32-79]()

### Certificate Information Display

The certificate display system presents detailed cryptographic information about APK signers. The `SignatureSchemeSection` component renders certificate subjects, issuers, and SHA-256 fingerprints in selectable text containers.

| Display Element | Data Source | Format |
|----------------|-------------|---------|
| Signer Index | Certificate array position | "Signer #N" |
| Subject DN | `X509Certificate.subjectX500Principal` | Distinguished Name string |
| Issuer DN | `X509Certificate.issuerX500Principal` | Distinguished Name string |
| SHA-256 Fingerprint | `cert.encoded.sha256Fingerprint()` | Hexadecimal hash |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:288-325]()

## Integration with External Tools

The packaging system integrates with several external Android development tools through wrapper classes and configuration settings.

### Tool Dependencies

```mermaid
graph LR
    subgraph "Dalvikus Components"
        ApkSigner["ApkSigner<br/>Signing Wrapper"]
        AdbDeployer["AdbDeployer<br/>Deployment Wrapper"]
        AndroidSDKIntegration["Tool Locator<br/>Path Resolution"]
    end
    
    subgraph "Android SDK Tools"
        zipalign["zipalign<br/>Archive Alignment"]
        adb["adb<br/>Device Bridge"]
        apksigner["apksigner<br/>Official Signer"]
    end
    
    subgraph "Java Cryptography"
        ApkVerifierLib["apksig Library<br/>Google's APK Verifier"]
        KeystoreAPI["Java Keystore API<br/>Certificate Management"]
    end
    
    ApkSigner --> zipalign
    ApkSigner --> apksigner
    ApkSigner --> ApkVerifierLib
    
    AdbDeployer --> adb
    
    AndroidSDKIntegration --> zipalign
    AndroidSDKIntegration --> adb
    AndroidSDKIntegration --> apksigner
    
    ApkSigner --> KeystoreAPI
```

The system locates Android SDK tools through the settings system and provides fallback mechanisms for tool discovery. Configuration paths are managed through `DalvikusSettings` with automatic tool location capabilities.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:18-35]()

---

