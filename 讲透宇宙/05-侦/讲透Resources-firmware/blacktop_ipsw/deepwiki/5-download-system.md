<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 5 Download System · fetched 2026-11-16 -->

# Download System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/download/download_appledb.go](cmd/ipsw/cmd/download/download_appledb.go)
- [cmd/ipsw/cmd/download/download_appledb_test.go](cmd/ipsw/cmd/download/download_appledb_test.go)
- [internal/download/appledb.go](internal/download/appledb.go)
- [internal/download/appledb_test.go](internal/download/appledb_test.go)
- [internal/download/remote.go](internal/download/remote.go)
- [internal/download/remote_test.go](internal/download/remote_test.go)
- [www/docs/cli/ipsw/comp.md](www/docs/cli/ipsw/comp.md)
- [www/docs/cli/ipsw/decomp.md](www/docs/cli/ipsw/decomp.md)
- [www/docs/cli/ipsw/download/appledb.md](www/docs/cli/ipsw/download/appledb.md)
- [www/docs/cli/ipsw/download/dev.md](www/docs/cli/ipsw/download/dev.md)
- [www/docs/cli/ipsw/download/download.md](www/docs/cli/ipsw/download/download.md)
- [www/docs/cli/ipsw/download/git.md](www/docs/cli/ipsw/download/git.md)
- [www/docs/cli/ipsw/download/ipa.md](www/docs/cli/ipsw/download/ipa.md)
- [www/docs/cli/ipsw/download/ipsw.md](www/docs/cli/ipsw/download/ipsw.md)
- [www/docs/cli/ipsw/download/kdk.md](www/docs/cli/ipsw/download/kdk.md)
- [www/docs/cli/ipsw/download/keys.md](www/docs/cli/ipsw/download/keys.md)
- [www/docs/cli/ipsw/download/macos.md](www/docs/cli/ipsw/download/macos.md)
- [www/docs/cli/ipsw/download/ota.md](www/docs/cli/ipsw/download/ota.md)
- [www/docs/cli/ipsw/download/pcc.md](www/docs/cli/ipsw/download/pcc.md)
- [www/docs/cli/ipsw/download/tss.md](www/docs/cli/ipsw/download/tss.md)
- [www/docs/cli/ipsw/download/wiki.md](www/docs/cli/ipsw/download/wiki.md)
- [www/docs/cli/ipsw/pbzx.md](www/docs/cli/ipsw/pbzx.md)

</details>



The Download System is a multi-source firmware and software download infrastructure designed to discover, query, and retrieve Apple software assets. It supports a wide range of targets including IPSWs, OTA updates, RSRs (Rapid Security Response), KDKs (Kernel Development Kits), and App Store IPAs. The system features a robust download engine with resume capabilities, multi-stream concurrency, and advanced remote extraction technology that leverages HTTP range requests to pull specific components (like kernelcaches or `dyld_shared_cache`s) without downloading entire multi-gigabyte archives.

The system is primarily exposed through the `download` (alias `dl`) subcommand group [cmd/ipsw/cmd/download/download.go:1-27]() (see [www/docs/cli/ipsw/download/download.md:9-16]()).

For details on the underlying engine and authentication, see [Download Infrastructure and Authentication](#5.1).

---

## Download Infrastructure and Authentication

The core of the system is the `Download` object which manages the lifecycle of a network request, including progress bars, SHA1/MD5/SHA256 verification, and retry logic [internal/download/downloader.go:38-63](). It handles complex authentication flows for the Apple Developer Portal and App Store, including SRP (Secure Remote Password) protocol, Two-Factor Authentication (2FA), and session management via a secure credential vault [internal/download/dev_portal.go:87-90](). The system uses a keyring-backed vault for storing credentials and sessions securely [internal/download/dev_portal.go:122-124](). 

The engine supports advanced concurrency features like `--enable-node-selection`, which spreads a multipart download's streams across multiple resolved CDN addresses to optimize throughput [www/docs/cli/ipsw/download/download.md:18-24]().

### Authentication and Session Entity Map

Title: "Authentication and Session Entity Map"
```mermaid
graph TD
    subgraph "CodeEntities[Code Entity Space]"
        DevPortal["DevPortal struct (internal/download/dev_portal.go)"]
        AppStore["AppStore struct (internal/download/appstore.go)"]
        Vault["keyring.Keyring (internal/download/dev_portal.go:123)"]
        AppleAccountAuth["AppleAccountAuth struct (internal/download/dev_portal.go:153)"]
        DevConfig["DevConfig struct (internal/download/dev_portal.go:93)"]
    end

    subgraph "NaturalLanguage[Natural Language / System Space]"
        AuthSystem["Authentication System"]
        DevPortalLogin["Developer Portal Login"]
        AppStoreLogin["AppStore / iTunes Login"]
        MFA["Two-Factor Auth (SMS/Trusted Device)"]
        CredStorage["Secure Credential Storage"]
    end

    AuthSystem --- DevPortal
    AuthSystem --- AppStore
    DevPortalLogin --- DevPortal
    AppStoreLogin --- AppStore
    CredStorage --- Vault
    MFA --- DevPortal
    AppleAccountAuth --- DevPortal
    DevConfig --- DevPortal
```
Sources: [internal/download/downloader.go:38-86](), [internal/download/dev_portal.go:86-135](), [internal/download/appstore.go:92-106]()

For details, see [Download Infrastructure and Authentication](#5.1).

---

## IPSW Downloads

IPSW (iPhone Software) downloads are facilitated through multiple providers. The system queries production releases via the `ipsw.me` API [www/docs/guides/download.md:13](), parses iTunes Version Master XML feeds for the latest signed builds [internal/download/macos.go:32-58](), and integrates with AppleDB via structs like `AppleDbOsFile` and `OsFileSource` for a comprehensive community-driven database [internal/download/appledb.go:156-168](). It supports specific filters for device, model, version, and build [cmd/ipsw/cmd/download/download_appledb.go:90-92]().

| Feature | Description | Source |
| :--- | :--- | :--- |
| **iTunes Feed** | Queries software update catalogs for macOS/iBridge | [internal/download/macos.go:32-58]() |
| **AppleDB** | Community-driven firmware database integration | [internal/download/appledb.go:156-168]() |
| **Verification** | Validates downloads against SHA1/SHA256/MD5 hashes | [internal/download/downloader_test.go:213-237]() |
| **IPSW.me API** | Queries production release lists and download URLs | [www/docs/guides/download.md:11-14]() |

For details, see [IPSW Downloads](#5.2).

Sources: [internal/download/macos.go:1-58](), [internal/download/appledb.go:156-168](), [www/docs/guides/download.md:11-30]()

---

## OTA Asset Discovery and Download

OTA (Over-The-Air) updates are discovered using Apple's Pallas API (`gdmf.apple.com/v2/assets`) and asset-set services (`gdmf.apple.com/v2/pmv`) [www/docs/cli/ipsw/download/ota.md:15-16](). The system supports multiple platforms including iOS, watchOS, tvOS, audioOS, macOS, and visionOS [cmd/ipsw/cmd/download/download_ota.go:1-100](). It utilizes audience IDs and metadata tags to target beta, release candidate, or production streams [www/docs/cli/ipsw/download/ota.md:31-38]().

### OTA Discovery Logic

Title: "OTA Discovery Logic"
```mermaid
graph LR
    subgraph "DiscoveryFlow[Discovery Flow]"
        OtaCmd["downloadOtaCmd<br/>(cmd/ipsw/cmd/download/download_ota.go)"] --> Pallas["Pallas API<br/>(gdmf.apple.com)"]
        Pallas --> Assets["OTA Assets"]
    end

    subgraph "TargetingParameters[Targeting Parameters]"
        Beta["--beta flag"]
        Platform["--platform flag"]
        Device["--device flag"]
        RSR["--rsr flag"]
        Delta["--delta flag"]
    end

    Beta -.-> OtaCmd
    Platform -.-> OtaCmd
    Device -.-> OtaCmd
    RSR -.-> OtaCmd
    Delta -.-> OtaCmd
```
Sources: [cmd/ipsw/cmd/download/download_ota.go:1-100](), [www/docs/cli/ipsw/download/ota.md:15-16]()

For details, see [OTA Asset Discovery and Download](#5.3).

---

## Developer Portal and App Store Downloads

The system provides authenticated access to the Apple Developer Portal to download restricted assets like KDKs (Kernel Debug Kits) and OS images [cmd/ipsw/cmd/download/download_dev.go:102-120](). Specialized handling is provided for Xcode and Simulator Runtimes via the DVT Downloadable Index [internal/download/xcode.go:74-96](). App Store interaction handles IPA package retrieval [www/docs/cli/ipsw/download/download.md:61]().

- **Developer Portal**: Accessible via `ipsw download dev` [cmd/ipsw/cmd/download/download_dev.go:102-120]().
- **App Store**: Handled via `ipsw download ipa` [www/docs/cli/ipsw/download/download.md:61]().
- **Xcode**: Downloads Xcode and installs Simulator Runtimes [cmd/ipsw/cmd/download/download_xcode.go:66-83]().

For details, see [Developer Portal and App Store Downloads](#5.4).

Sources: [cmd/ipsw/cmd/download/download_dev.go:102-120](), [internal/download/appstore.go:92-106](), [internal/download/xcode.go:74-96]()

---

## Remote Extraction Capabilities

A standout feature is Remote Extraction. Instead of downloading a multi-gigabyte IPSW to get a smaller component, the system uses HTTP range requests via `ranger.Reader` and `NewRemoteZipReader` to fetch only specific bytes required [internal/download/remote.go:113-152](). This is supported for kernelcaches, `dyld_shared_cache`s, and arbitrary files matching a regex pattern [www/docs/guides/download.md:15-30]().

### Remote Extraction Entity Map

Title: "Remote Extraction Entity Map"
```mermaid
graph TD
    subgraph "CodeEntities[Code Entities]"
        RemoteReader["NewRemoteZipReader (internal/download/remote.go:113)"]
        RangerReader["ranger.Reader (internal/download/remote.go:129)"]
        RemoteConfig["RemoteConfig struct (internal/download/remote.go:24)"]
        DownloadIpswCmd["downloadIpswCmd (cmd/ipsw/cmd/download/download_ipsw.go)"]
    end

    subgraph "SystemCapabilities[System Capabilities]"
        RangeReq["HTTP Range Requests"]
        PartialZip["Partial ZIP Parsing"]
        PatternMatch["Regex Pattern Matching"]
    end

    RemoteReader --- RangerReader
    RemoteConfig --- RemoteReader
    RangerReader --- RangeReq
    RangeReq --- PartialZip
    DownloadIpswCmd --- PartialZip
```
Sources: [internal/download/remote.go:24-152](), [internal/download/downloader.go:38-78]()

For details, see [Remote Extraction Capabilities](#5.5).

---

## Additional Download Sources

The system covers several other specialized sources:

- **AppleDB**: Community-driven database with API and local checkout support [www/docs/cli/ipsw/download/download.md:58]().
- **The iPhone Wiki**: Scrapes firmware links for older/legacy devices [www/docs/cli/ipsw/download/download.md:70]().
- **PCC (Private Cloud Compute)**: Downloads assets and VM files for Apple's PCC infrastructure [www/docs/cli/ipsw/download/pcc.md:7-15]().
- **TSS Signing**: Checks signing status and downloads SHSH blobs [www/docs/cli/ipsw/download/tss.md:7-10]().
- **Git Repositories**: Downloads tarballs from `apple-oss-distributions` [www/docs/cli/ipsw/download/download.md:60]().

For details, see [Additional Download Sources](#5.6).

Sources: [www/docs/cli/ipsw/download/download.md:55-71](), [www/docs/cli/ipsw/download/pcc.md:7-15](), [www/docs/cli/ipsw/download/tss.md:7-10]()

---

