<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 3 Application Management · fetched 2026-11-13 -->

# Application Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [object/application.go](object/application.go)
- [object/application_item.go](object/application_item.go)
- [object/organization.go](object/organization.go)
- [object/provider_item.go](object/provider_item.go)

</details>



Application Management in Casdoor handles the configuration and lifecycle of client applications that integrate with the Casdoor identity and access management platform. This system enables administrators to define how applications authenticate users, customize their login/signup interfaces, and configure protocol-specific settings for OAuth, SAML, and other integration methods.

For information about user authentication flows, see [User Authentication System](#2). For details about provider integrations, see [Provider System](#4). For OAuth token management, see [Token and OAuth System](#6).

## Core Application Entity

The `Application` struct serves as the central configuration entity for all client applications in Casdoor. Each application represents a separate client that uses Casdoor for identity services.

```mermaid
graph TB
    subgraph "Application Core Structure [object/application.go]"
        App["Application struct"]
        App --> Basic["Basic Properties<br/>• Owner<br/>• Name<br/>• DisplayName<br/>• Logo<br/>• Organization"]
        App --> Auth["Authentication Config<br/>• SigninMethods<br/>• EnablePassword<br/>• EnableSignUp<br/>• EnableWebAuthn"]
        App --> OAuth["OAuth/OIDC Config<br/>• ClientId<br/>• ClientSecret<br/>• RedirectUris<br/>• TokenFormat<br/>• GrantTypes"]
        App --> SAML["SAML Config<br/>• SamlReplyUrl<br/>• SamlAttributes<br/>• EnableSamlCompress<br/>• EnableSamlPostBinding"]
        App --> UI["UI Customization<br/>• SignupItems<br/>• SigninItems<br/>• HeaderHtml<br/>• PageHtml"]
        App --> Providers["Provider Integration<br/>• Providers array<br/>• ProviderItem configs"]
    end
    
    subgraph "Supporting Structures [object/application.go]"
        SigninMethod["SigninMethod struct<br/>• Name<br/>• DisplayName<br/>• Rule"]
        SignupItem["SignupItem struct<br/>• Name<br/>• Visible<br/>• Required<br/>• Type<br/>• Options"]
        SigninItem["SigninItem struct<br/>• Name<br/>• Visible<br/>• Label<br/>• CustomCss"]
        ProviderItem["ProviderItem struct<br/>• Name<br/>• Provider reference<br/>• Rule"]
        ScopeItem["ScopeItem struct<br/>• Name<br/>• Tools (MCP)"]
    end
    
    Auth --> SigninMethod
    UI --> SignupItem
    UI --> SigninItem
    Providers --> ProviderItem
    App --> ScopeItem
```

Sources: [object/application.go:92-147](), [object/application.go:26-90]()

## Authentication Configuration

Applications define multiple authentication methods through the `SigninMethods` array, which controls how users can authenticate. The system supports various authentication mechanisms that can be enabled independently.

```mermaid
graph TB
    subgraph "Authentication Methods Configuration [object/application.go]"
        App["Application"]
        App --> SM["SigninMethods array"]
        
        SM --> Password["Password Method<br/>Name: 'Password'<br/>Rule: 'All'/'None'"]
        SM --> VerCode["Verification Code<br/>Name: 'Verification code'<br/>Rule: 'All'/'Email only'/'Phone only'"]
        SM --> WebAuthn["WebAuthn Method<br/>Name: 'WebAuthn'<br/>Rule: 'None'"]
        SM --> FaceID["Face ID Method<br/>Name: 'Face ID'<br/>Rule: 'None'"]
    end
    
    subgraph "Frontend Integration"
        ListPage["ApplicationListPage.js"]
        NewApp["newApplication() defaults"]
        NewApp --> DefaultMethods["Default SigninMethods<br/>Password, VerCode, WebAuthn, Face ID"]
    end
    
    SM --> ListPage
```

Sources: [object/application.go:132](), [object/application.go:26-46]()

### Application Configuration Details
For detailed technical specifications of application settings, signin methods, and validation rules, see **[Application Configuration](#3.1)**.

## User Interface Customization

Applications provide extensive UI customization through `SignupItems` and `SigninItems` arrays that define form layouts, styling, and user experience elements.

### Signup and Signin Form Logic
The signup form is dynamically generated based on the `SignupItems` configuration, supporting various field types and validation regexes [object/application.go:49-60](). Similarly, the signin form uses `SigninItems` to control the visibility and labels of UI elements [object/application.go:62-70]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Signup Fields** | `SignupItem` | Defines fields like Username, Email, and Password with visibility/required flags [object/application.go:49-60](). |
| **Signin UI** | `SigninItem` | Controls UI components on the login page, including custom CSS [object/application.go:62-70](). |
| **Header/Page HTML** | `HeaderHtml` / `PageHtml` | Custom HTML content injected into the application's login pages [object/application.go:111-112](). |

Sources: [object/application.go:49-70](), [object/application.go:111-112]()

## Protocol Integration

Applications support multiple authentication protocols through dedicated configuration sections.

### OAuth 2.0 and OpenID Connect
The `Application` entity stores essential OAuth metadata including `ClientId`, `ClientSecret`, and `RedirectUris` [object/application.go:145-147](). It supports multiple token formats such as `JWT` and `JWT-Standard` [object/application.go:135]().

### SAML and CAS Integration
Casdoor acts as an Identity Provider (IdP) for SAML and CAS protocols.
- **SAML**: Configuration includes `SamlReplyUrl`, `SamlAttributes`, and signature settings [object/application.go:130](), [object/application.go:139-141]().
- **CAS**: Supports CAS 2.0 and 3.0 protocols.
- **SCIM**: Provides cross-domain identity management via organization syncers.

For implementation details and protocol discovery, see **[SAML and CAS Integration](#3.2)**.

Sources: [object/application.go:130](), [object/application.go:139-141](), [object/application.go:145-147]()

## Application Lifecycle Management

### Application CRUD Operations

```mermaid
graph TB
    subgraph "Backend API [controllers/application.go]"
        GetApp["GetApplication()"]
        GetApps["GetApplications()"]
        UpdateApp["UpdateApplication()"]
        AddApp["AddApplication()"]
        DeleteApp["DeleteApplication()"]
    end
    
    subgraph "Frontend Services"
        fetchGet["getApplication()"]
        fetchUpdate["updateApplication()"]
        fetchAdd["addApplication()"]
        fetchDelete["deleteApplication()"]
    end
    
    subgraph "React Components"
        EditPage["ApplicationEditPage.js"]
        ListPage["ApplicationListPage.js"]
    end
    
    EditPage --> fetchGet
    EditPage --> fetchUpdate
    ListPage --> fetchAdd
    ListPage --> fetchDelete
    fetchGet --> GetApp
    fetchUpdate --> UpdateApp
    fetchAdd --> AddApp
    fetchDelete --> DeleteApp
```

Sources: [controllers/application.go:34-74](), [controllers/application.go:77-118](), [controllers/application.go:212-220](), [controllers/application.go:223-231](), [controllers/application.go:234-242]()

### Security and Access Control
Applications can be restricted by IP addresses using `IpRestriction` [object/application.go:143](). During retrieval, the system can provide a `certPublicKey` derived from the associated `Cert` to verify application authenticity [object/application.go:137](). The backend controller enforces IP checks during `GetApplication` calls [controllers/application.go:114-115]().

Sources: [object/application.go:137](), [object/application.go:143](), [controllers/application.go:114-115]()

---

