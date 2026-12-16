<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 4 Provider System · fetched 2026-11-13 -->

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [authz/authz.go](authz/authz.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [object/application_item.go](object/application_item.go)
- [object/provider.go](object/provider.go)
- [object/provider_item.go](object/provider_item.go)
- [routers/router.go](routers/router.go)

</details>



The Provider System is Casdoor's extensible integration framework that enables external service connectivity across multiple categories including identity providers, communication services, storage systems, and log collection. This system abstracts provider-specific implementations behind unified interfaces, allowing organizations to configure and switch between different service providers without code changes.

For information about specific identity provider authentication flows, see [User Authentication System](#2). For organization-level provider configuration, see [Organization Management](#5).

## Architecture Overview

The Provider System follows a layered architecture with frontend configuration, backend management, and specialized provider implementations:

```mermaid
graph TB
    subgraph "Frontend Layer"
        PEP["ProviderEditPage.js<br/>Configuration UI"]
        PS["auth/Provider.js<br/>Auth Metadata & PKCE"]
        S["Setting.js<br/>Provider Helpers"]
    end
    
    subgraph "Backend Core"
        PGO["object/provider.go<br/>Provider CRUD & Management"]
        PINFO["Provider struct<br/>Configuration Data"]
    end
    
    subgraph "Provider Implementations"
        IDP["idp/provider.go<br/>Identity Provider Factory"]
        OAUTH["OAuth Providers<br/>Google, GitHub, etc."]
        SMS["SMS Providers<br/>Twilio, Aliyun, etc."]
        EMAIL["Email Providers<br/>SMTP, SendGrid, etc."]
        STORAGE["Storage Providers<br/>S3, MinIO, etc."]
        LOGS["Log Providers<br/>SystemLog, SELinux, etc."]
    end
    
    PEP --> PGO
    PS --> PGO
    S --> PEP
    PGO --> PINFO
    PGO --> IDP
    IDP --> OAUTH
    IDP --> SMS
    IDP --> EMAIL
    IDP --> STORAGE
    PGO --> LOGS
```

Sources: [routers/router.go:126](), [object/provider.go:35-89]()

## Provider Categories and Types

The system supports various distinct provider categories, each serving specific integration purposes. The UI dynamically renders fields based on the selected category and type.

| Category | Purpose | Example Types |
|----------|---------|---------------|
| OAuth | External identity authentication | Google, GitHub, Facebook, WeChat |
| SMS | Mobile verification and notifications | Twilio, Aliyun SMS, Amazon SNS |
| Email | Email delivery and verification | SMTP, SendGrid, Azure ACS |
| Storage | File and object storage | AWS S3, Aliyun OSS, MinIO |
| SAML | Enterprise identity federation | Keycloak, Aliyun IDaaS |
| Payment | Payment processing | PayPal, Stripe, Alipay |
| Captcha | Bot protection | reCAPTCHA, hCaptcha, Cloudflare Turnstile |
| Web3 | Blockchain wallet integration | MetaMask, Web3Onboard |
| Notification | Real-time messaging | Telegram, Slack, Discord |
| Log | Audit and system log collection | System Log, SELinux Log |

```mermaid
graph LR
    subgraph "Provider Categories"
        OAUTH["OAuth<br/>Identity Auth"]
        SMS["SMS<br/>Mobile Comms"]
        EMAIL["Email<br/>Messaging"]
        STORAGE["Storage<br/>Files"]
        SAML["SAML<br/>Enterprise SSO"]
        PAYMENT["Payment<br/>Transactions"]
        CAPTCHA["Captcha<br/>Security"]
        WEB3["Web3<br/>Blockchain"]
        NOTIFY["Notification<br/>Alerts"]
        LOG["Log<br/>Audit Logs"]
    end
    
    subgraph "Core Provider Management [object/provider.go]"
        PROVIDER_STRUCT["Provider struct"]
        GET_PROVIDERS["GetProviders()"]
        ADD_PROVIDER["AddProvider()"]
    end
    
    OAUTH --> PROVIDER_STRUCT
    SMS --> PROVIDER_STRUCT
    EMAIL --> PROVIDER_STRUCT
    STORAGE --> PROVIDER_STRUCT
    SAML --> PROVIDER_STRUCT
    PAYMENT --> PROVIDER_STRUCT
    CAPTCHA --> PROVIDER_STRUCT
    WEB3 --> PROVIDER_STRUCT
    NOTIFY --> PROVIDER_STRUCT
    LOG --> PROVIDER_STRUCT
    
    PROVIDER_STRUCT --> GET_PROVIDERS
    PROVIDER_STRUCT --> ADD_PROVIDER
```

Sources: [object/provider.go:35-89](), [object/provider.go:134-142](), [object/provider.go:186-200]()

## Provider Data Model

The `Provider` struct defines the core data model for all providers. It includes common fields like `Owner`, `Name`, `Type`, and `Category`, as well as category-specific fields such as `ClientId`, `ClientSecret` for authentication, `Endpoint` for service URLs, and `Metadata` for SAML configurations.

```mermaid
graph TB
    subgraph "Provider Struct [object/provider.go]"
        CORE["Core Identity<br/>Owner, Name, Type, Category"]
        AUTH["Authentication<br/>ClientId, ClientSecret, ClientId2, ClientSecret2"]
        CONFIG["Configuration<br/>Host, Port, Endpoint, Domain"]
        FEATURES["Features<br/>SslMode, Scopes, UserMapping"]
        SAML_FIELDS["SAML Specific<br/>Metadata, IdP, IssuerUrl"]
        SMS_FIELDS["SMS Specific<br/>RegionId, SignName, TemplateCode"]
        STORAGE_FIELDS["Storage Specific<br/>Bucket, PathPrefix"]
    end
    
    subgraph "Provider Operations"
        CREATE["AddProvider()"]
        READ["GetProvider()"]
        MASK["GetMaskedProvider()"]
    end
    
    CORE --> CREATE
    AUTH --> CREATE
    CONFIG --> CREATE
    FEATURES --> CREATE
    
    CREATE --> READ
    READ --> MASK
```

Sources: [object/provider.go:35-89](), [object/provider.go:186-200](), [object/provider.go:91-111]()

## Identity Provider Factory System

The identity system uses a factory pattern in `idp/provider.go` to instantiate different OAuth and authentication providers. It supports direct implementations for major providers and uses the `goth` library for a wide range of secondary providers. The `go.mod` file lists `github.com/markbates/goth` [go.mod:59]() as a dependency, indicating its use for integrating various OAuth providers.

```mermaid
graph TD
    subgraph "Factory: GetIdProvider() [idp/provider.go]"
        INPUT["ProviderInfo input"]
        SWITCH["Type Switch"]
    end
    
    subgraph "Direct Implementations"
        GITHUB["GitHub<br/>NewGithubIdProvider()"]
        GOOGLE["Google<br/>NewGoogleIdProvider()"]
        WECHAT["WeChat<br/>NewWeChatIdProvider()"]
        CUSTOM["Custom<br/>NewCustomIdProvider()"]
        METAMASK["MetaMask<br/>NewMetaMaskIdProvider()"]
    end
    
    subgraph "Goth-based Providers [idp/provider.go]"
        GOTH_CHECK["isGothSupport()"]
        GOTH_PROVIDER["NewGothIdProvider()"]
        APPLE["Apple"]
        AZUREAD["AzureAD"] 
        SLACK["Slack"]
        OTHERS["50+ more"]
    end
    
    INPUT --> SWITCH
    SWITCH --> GITHUB
    SWITCH --> GOOGLE
    SWITCH --> WECHAT
    SWITCH --> CUSTOM
    SWITCH --> METAMASK
    SWITCH --> GOTH_CHECK
    GOTH_CHECK --> GOTH_PROVIDER
    GOTH_PROVIDER --> APPLE
    GOTH_PROVIDER --> AZUREAD
    GOTH_PROVIDER --> SLACK
    GOTH_PROVIDER --> OTHERS
```

Sources: [go.mod:59]()

## Detailed Provider Subsystems

Casdoor's provider architecture is divided into functional areas covered in detail by child pages:

### Identity Providers
Focuses on external authentication protocols including OAuth 2.0, SAML 2.0, LDAP, and Web3 wallet integrations. It handles profile mapping via `UserMapping` configuration and PKCE support for secure mobile/SPA flows. The `object.Provider` struct includes fields like `EnablePkce` [object/provider.go:86]() and `UserMapping` [object/provider.go:56]() to support these features.
For details, see [Identity Providers](#4.1).

### Communication Providers
Handles message delivery via Email and SMS. This includes standard SMTP, specialized APIs like SendGrid or Twilio, and notification channels like Telegram or Discord for system alerts. The `go.mod` file lists `github.com/casdoor/gomail/v2` [go.mod:30]() for email and `github.com/casdoor/go-sms-sender` [go.mod:29]() for SMS, along with `github.com/sendgrid/sendgrid-go` [go.mod:74]() and `github.com/resend/resend-go/v3` [go.mod:70]() for specific services.
For details, see [Communication Providers](#4.2).

### Storage Providers
Manages binary objects such as user avatars and application resources. Supports local filesystem storage and cloud backends like AWS S3, Aliyun OSS, and MinIO. The `go.mod` file shows dependencies like `github.com/aliyun/aliyun-oss-go-sdk` [go.mod:20]() and `github.com/aws/aws-sdk-go` [go.mod:22]() for cloud storage integration.
For details, see [Storage Providers](#4.3).

### Log Providers
Covers the collection and management of system logs. This includes internal Casdoor logs, SELinux logs, and integration with OpenClaw agents for distributed log aggregation. The `authz.InitApi` function [authz/authz.go:95-97]() defines API routes for `/api/v1/traces`, `/api/v1/metrics`, and `/api/v1/logs`, indicating endpoints for log and telemetry collection.
For details, see [Log Providers](#4.4).

## Provider Security and Masking

The system implements credential masking to protect sensitive information. The `GetMaskedProvider` function [object/provider.go:91-111]() ensures that secrets like `ClientSecret` are replaced with `***` when sent to unauthorized contexts or the UI.

```mermaid
graph LR
    subgraph "Credential Protection [object/provider.go]"
        MASK_CHECK["isMaskEnabled flag"]
        SECRET_MASK["ClientSecret = '***'"]
        EMAIL_EXCEPTION["Category != 'Email' exception"]
    end
    
    subgraph "Masking Functions"
        GET_MASKED["GetMaskedProvider()"]
        GET_MASKED_ARRAY["GetMaskedProviders()"]
    end
    
    GET_MASKED --> MASK_CHECK
    MASK_CHECK --> SECRET_MASK
    SECRET_MASK --> EMAIL_EXCEPTION
    GET_MASKED_ARRAY --> GET_MASKED
```

Sources: [object/provider.go:91-122]()

## Provider Integration Points

The Provider System is integrated into the `Application` entity. Applications define which providers are available to their users through the `Providers` field, which contains `ProviderItem` objects defining usage rules (e.g., `canSignIn`, `canSignUp`). The `object.ProviderItem` struct [object/provider_item.go:17-30]() defines these properties.

```mermaid
graph TB
    subgraph "Application Integration [object/application_item.go]"
        APP_STRUCT["Application struct"]
        APP_PROVIDERS["Providers []*ProviderItem"]
    end
    
    subgraph "ProviderItem Details [object/provider_item.go]"
        PI_STRUCT["ProviderItem struct"]
        CAN_SIGN_UP["CanSignUp bool"]
        CAN_SIGN_IN["CanSignIn bool"]
        BINDING_RULE["BindingRule *[]string"]
    end
    
    APP_STRUCT --> APP_PROVIDERS
    APP_PROVIDERS --> PI_STRUCT
    PI_STRUCT --> CAN_SIGN_UP
    PI_STRUCT --> CAN_SIGN_IN
    PI_STRUCT --> BINDING_RULE
```

Sources: [object/provider_item.go:17-30](), [object/application_item.go:38-41]()

---

