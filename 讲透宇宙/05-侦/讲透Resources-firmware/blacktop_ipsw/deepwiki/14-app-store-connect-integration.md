<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 14 App Store Connect Integration · fetched 2026-11-16 -->

# App Store Connect Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/appstore/appstore_profile.go](cmd/ipsw/cmd/appstore/appstore_profile.go)
- [cmd/ipsw/cmd/appstore/appstore_provision.go](cmd/ipsw/cmd/appstore/appstore_provision.go)
- [cmd/ipsw/cmd/appstore/appstore_provision_gen.go](cmd/ipsw/cmd/appstore/appstore_provision_gen.go)
- [cmd/ipsw/cmd/appstore/appstore_provision_install.go](cmd/ipsw/cmd/appstore/appstore_provision_install.go)
- [cmd/ipsw/cmd/appstore/appstore_review_list.go](cmd/ipsw/cmd/appstore/appstore_review_list.go)
- [pkg/appstore/app.go](pkg/appstore/app.go)
- [pkg/appstore/appstore.go](pkg/appstore/appstore.go)
- [pkg/appstore/auth.go](pkg/appstore/auth.go)
- [pkg/appstore/bundle.go](pkg/appstore/bundle.go)
- [pkg/appstore/cert.go](pkg/appstore/cert.go)
- [pkg/appstore/device.go](pkg/appstore/device.go)
- [pkg/appstore/profile.go](pkg/appstore/profile.go)
- [pkg/appstore/provision.go](pkg/appstore/provision.go)
- [pkg/appstore/review.go](pkg/appstore/review.go)

</details>



The `appstore` command group provides a comprehensive interface for interacting with the App Store Connect API. It allows developers and researchers to manage their Apple Developer account assets directly from the CLI, including certificates, provisioning profiles, registered devices, and bundle identifiers.

### Overview

The integration is built on top of the `AppStore` struct, which encapsulates authentication credentials and provides methods for API interaction [pkg/appstore/appstore.go:86-96](). The system supports both direct JWT token usage and automatic token generation using `.p8` API keys [pkg/appstore/auth.go:13-43](). Beyond core asset management, the integration also includes specialized features like retrieving App Store reviews [cmd/ipsw/cmd/appstore/appstore_review_list.go:48-151](), managing device registrations [pkg/appstore/device.go:1-224](), and high-level provisioning automation [pkg/appstore/provision.go:43-184]().

#### System Entity Mapping

The following diagram maps the natural language concepts of the App Store Connect portal to their corresponding implementations within the `ipsw` codebase.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "App_Store_Connect_API"
        API["API Endpoints"]
    end

    subgraph "Code_Entity_Space_(pkg/appstore)"
        AS["AppStore Struct"]
        CERT["Certificate Struct"]
        PROF["Profile Struct"]
        DEV["Device Struct"]
        BID["BundleID Struct"]
        APP["App Struct"]
    end

    subgraph "CLI_Space_(cmd/ipsw/cmd/appstore)"
        CC["appstore cert"]
        PC["appstore profile"]
        DC["appstore device"]
        BC["appstore bundle"]
        PRV["appstore provision"]
        REV["appstore review-list"]
    end

    API --> AS
    AS --> CERT
    AS --> PROF
    AS --> DEV
    AS --> BID
    AS --> APP

    CC -.-> CERT
    PC -.-> PROF
    DC -.-> DEV
    BC -.-> BID
    PRV -.-> CERT
    PRV -.-> PROF
    REV -.-> APP
```
Sources: [pkg/appstore/appstore.go:86-96](), [pkg/appstore/cert.go:73-87](), [pkg/appstore/profile.go:58-117](), [pkg/appstore/device.go:14-27](), [pkg/appstore/bundle.go:22-50](), [pkg/appstore/app.go:36-42](), [pkg/appstore/provision.go:29-39]()

---

### Authentication and Token Management

All interactions with App Store Connect require JSON Web Token (JWT) authentication. `ipsw` can handle this in two ways:
1. **Manual**: Providing a pre-generated JWT via the `--jwt` flag [pkg/appstore/appstore.go:95]().
2. **Automatic**: Providing an Issuer ID (`--iss`), Key ID (`--kid`), and a private key file (`--p8`) [pkg/appstore/appstore.go:87-89]().

When using the automatic method, `ipsw` generates a short-lived ES256 signed token (default 1 minute) for each request sequence using `createToken` [pkg/appstore/auth.go:11-25]().

For details, see [Authentication and Token Management](#14.1).

Sources: [pkg/appstore/auth.go:1-56](), [pkg/appstore/appstore.go:86-96]()

---

### Certificate and Profile Management

The tool supports the full lifecycle of development and distribution assets. This includes:
* **Certificates**: Listing via `GetCertificates` [pkg/appstore/cert.go:115-165](), creating from a CSR via `CreateCertificate` [pkg/appstore/cert.go:168-198](), and revoking via `RevokeCertificate` [pkg/appstore/cert.go:230-263]().
* **Provisioning Profiles**: Creating new profiles, listing existing profiles [pkg/appstore/profile.go:164-207](), and downloading profile content [pkg/appstore/profile.go:58-117]().
* **Bundle IDs**: Managing application identifiers [pkg/appstore/bundle.go:78-120]() and their associated capabilities [pkg/appstore/bundle.go:31-40]().
* **Automated Provisioning**: The `ProvisionSigningFiles` function provides a high-level "all-in-one" workflow to ensure a valid certificate and profile exist, optionally installing them into the local Keychain [pkg/appstore/provision.go:43-184]().

**Provisioning Generation Workflow**
```mermaid
sequenceDiagram
    participant CLI as "appstore provision gen"
    participant AS as "pkg/appstore"
    participant API as "App Store Connect API"
    participant KC as "macOS Keychain"

    CLI->>AS: ProvisionSigningFiles(config)
    AS->>API: ensureCertificate(type)
    API-->>AS: Certificate Content
    AS->>AS: bundlePKCS12(cert, key)
    AS->>KC: installP12(p12)
    AS->>API: ensureProvisioningProfile(bundleID, certID)
    API-->>AS: Profile Content
    AS->>CLI: Save .mobileprovision & .p12
```
Sources: [pkg/appstore/provision.go:43-184](), [cmd/ipsw/cmd/appstore/appstore_provision_gen.go:60-158](), [pkg/appstore/provision.go:125-155]()

For details, see [Certificate and Profile Management](#14.2).

---

### Device and App Management

`ipsw` allows for the registration and modification of testing devices and the inspection of App metadata within the developer portal.

| Feature | Implementation | CLI Command |
| :--- | :--- | :--- |
| **List Devices** | `GetDevices()` [pkg/appstore/device.go:54-97]() | `ipsw appstore device ls` |
| **Register Device** | `RegisterDevice()` [pkg/appstore/device.go:100-155]() | `ipsw appstore device reg` |
| **Modify Device** | `ModifyDevice()` [pkg/appstore/device.go:169-224]() | `ipsw appstore device mod` |
| **List Apps** | `GetApps()` [pkg/appstore/app.go:56-98]() | `ipsw appstore app ls` |
| **List Reviews** | `GetReviews()` [cmd/ipsw/cmd/appstore/appstore_review_list.go:90-130]() | `ipsw appstore review-list` |
| **Install Assets** | `InstallCertificateAndKey()` [cmd/ipsw/cmd/appstore/appstore_provision_install.go:44-46]() | `ipsw appstore provision install` |

Sources: [pkg/appstore/device.go:1-224](), [pkg/appstore/app.go:1-98](), [cmd/ipsw/cmd/appstore/appstore_review_list.go:90-130](), [cmd/ipsw/cmd/appstore/appstore_provision_install.go:37-55]()

---

