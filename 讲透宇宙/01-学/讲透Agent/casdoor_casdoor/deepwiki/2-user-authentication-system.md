<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 2 User Authentication System · fetched 2026-11-13 -->

# User Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/account.go](controllers/account.go)
- [controllers/auth.go](controllers/auth.go)
- [controllers/service.go](controllers/service.go)
- [controllers/user.go](controllers/user.go)
- [controllers/verification.go](controllers/verification.go)
- [object/check.go](object/check.go)
- [object/check_util.go](object/check_util.go)
- [object/sms.go](object/sms.go)
- [object/user.go](object/user.go)
- [object/user_util.go](object/user_util.go)
- [object/verification.go](object/verification.go)

</details>



This document provides a high-level overview of Casdoor's comprehensive user identity management system. It coordinates the data models, lifecycle operations, and security features that handle user registration, login, profile management, and multi-factor authentication.

Casdoor serves as a centralized IAM/SSO platform, managing users across multiple organizations and applications using a unified authentication pipeline.

## Core User Model

The system is built around the `User` entity, which encapsulates identity data, credential metadata, and security settings.

### User Data Structure

```mermaid
classDiagram
    class User {
        +string Owner
        +string Name
        +string Id
        +string Type
        +string Password
        +string PasswordSalt
        +string PasswordType
        +string Email
        +bool EmailVerified
        +string Phone
        +bool IsAdmin
        +bool IsForbidden
        +bool IsDeleted
        +int SigninWrongTimes
        +string LastSigninWrongTime
    }
    class Organization {
        +string Name
        +bool DisableSignin
        +string PasswordType
        +AccountItem[] AccountItems
    }
    class Application {
        +string Name
        +bool EnableSignUp
        +bool DisableSignin
        +string[] Tags
    }
    User "*" --o "1" Organization : belongs to
    Application "*" --o "1" Organization : belongs to
```

Sources: [object/user.go:55-119](), [object/organization.go:51-109](), [controllers/auth.go:79-88]()

## User Lifecycle and Management

Casdoor manages the entire lifecycle of a user, from initial registration to profile updates and account deletion.

*   **Registration**: Handled via the `Signup` controller, which validates input against application-specific `SignupItems` and organization password policies using `CheckUserSignup`. It also handles invitation code verification via `CheckInvitationCode`. For details, see [User Management](#2.1).
*   **Profile Management**: Users and admins can manage attributes, avatars, and social links through the `UserEditPage` in the React frontend. This page dynamically adjusts based on `AccountItem` visibility and modification rules defined in the `Organization`.
*   **Status Control**: Accounts can be globally forbidden (`IsForbidden`) or soft-deleted (`IsDeleted`), preventing login across all applications in an organization. The `HandleLoggedIn` logic explicitly blocks access for such accounts.

Sources: [controllers/account.go:84-251](), [object/check.go:37-190](), [web/src/UserEditPage.js:188-195](), [object/user.go:105-106](), [controllers/auth.go:59-69]()

## Authentication Flows

The authentication system supports a wide variety of flows to accommodate different client types and security requirements.

### Login Pipeline

The `HandleLoggedIn` function in `controllers/auth.go` serves as the primary bottleneck for all successful authentication events, enforcing global security checks (IP filtering, application status, permissions) before issuing tokens or sessions.

```mermaid
sequenceDiagram
    participant UI as "web/src/auth/LoginPage.js"
    participant API as "controllers/auth.go"
    participant Logic as "object/check.go"
    participant DB as "XORM Engine"

    UI->>API: "POST /api/signin (form.AuthForm)"
    API->>Logic: "CheckEntryIp(clientIp, user, application)"
    Logic-->>API: "Allowed"
    API->>Logic: "CheckLoginPermission(userId, application)"
    Logic-->>API: "Allowed"
    
    alt User Type is paid-user
        API->>DB: "GetSubscriptionsByUser(owner, name)"
        Note over API: "Check active subscriptions"
    end

    Note over API: "Handle form.Type (login, code, token, id_token)"
    API->>API: "SetSessionUsername(userId)"
    API-->>UI: "Response (Status: ok, Data: userId)"
```

Sources: [controllers/auth.go:59-150](), [object/check.go:201-220](), [controllers/account.go:31-39]()

For a deep dive into specific flows like OAuth2, SAML, and WebAuthn, see [Authentication Flows](#2.2).

## Security and Multi-Factor Authentication (MFA)

Casdoor prioritizes account security through automated protection mechanisms and extensible MFA.

### Brute Force Protection
The system tracks failed login attempts via `SigninWrongTimes`. If a limit is exceeded, the account is temporarily frozen. Configuration is fetched via `getOrganization` or `GetApplication`, falling back to `DefaultFailedSigninLimit` (5) and `DefaultFailedSigninFrozenTime` (15 minutes).

Sources: [object/check.go:32-35](), [object/check_util.go:69-89](), [object/check_util.go:101-124]()

### Multi-Factor Authentication
Casdoor supports multiple MFA methods including TOTP, SMS, and Email verification. MFA enforcement is evaluated based on `MfaItems` defined in the `Organization`.
*   **Verification Codes**: Dispatched via `SendVerificationCode` for signup, login, and MFA setup. The `SendVerificationCode` API endpoint [controllers/verification.go:148-149]() handles sending verification codes to email or phone. The actual sending logic is implemented in `object.SendVerificationCodeToEmail` [object/verification.go:110-161]() and `object.SendVerificationCodeToPhone` [object/verification.go:163-185]().
*   **MFA Management**: The `UserEditPage` provides components like `MfaTable` and `MfaAccountTable` for managing user credentials.
*   **Advanced Auth**: Includes hardware keys and biometric support (FaceID) tracked in the `User` object.

For implementation details, see [Multi-Factor Authentication](#2.3).

Sources: [object/organization.go:46-49](), [object/user.go:224-225](), [controllers/verification.go:134-149](), [web/src/UserEditPage.js:48-50]()

## Frontend Integration

The React frontend utilizes `UserListPage.js` for administrative overviews and `UserEditPage.js` for granular management. It supports bulk operations, such as importing users from Excel templates via `XLSX` utilities.

Sources: [web/src/UserListPage.js:166-176](), [web/src/UserEditPage.js:60-82](), [web/src/backend/UserBackend.js:18-46]()

---

### Sub-pages
*   [User Management](#2.1) — Detail user CRUD operations, user properties, groups, bulk import capabilities, avatar management, and credential hashing algorithms.
*   [Authentication Flows](#2.2) — Explain login, signup, password reset, OAuth callback handling, and the HandleLoggedIn lifecycle. Covers WebAuthn, Face ID, LDAP, and verification code flows.
*   [Multi-Factor Authentication](#2.3) — Cover the verification code system, MFA setup, TOTP, SMS, Email, RADIUS, and push-based verification methods. Includes MFA enforcement rules and recovery codes.

---

