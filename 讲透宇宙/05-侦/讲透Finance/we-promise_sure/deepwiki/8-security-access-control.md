<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 8 Security & Access Control · fetched 2026-11-12 -->

# Security & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/api/v1/auth_controller.rb](app/controllers/api/v1/auth_controller.rb)
- [app/controllers/concerns/authentication.rb](app/controllers/concerns/authentication.rb)
- [app/controllers/mfa_controller.rb](app/controllers/mfa_controller.rb)
- [app/controllers/oidc_accounts_controller.rb](app/controllers/oidc_accounts_controller.rb)
- [app/controllers/passkey_sessions_controller.rb](app/controllers/passkey_sessions_controller.rb)
- [app/controllers/password_resets_controller.rb](app/controllers/password_resets_controller.rb)
- [app/controllers/passwords_controller.rb](app/controllers/passwords_controller.rb)
- [app/controllers/registrations_controller.rb](app/controllers/registrations_controller.rb)
- [app/controllers/sessions_controller.rb](app/controllers/sessions_controller.rb)
- [app/controllers/settings/webauthn_credentials_controller.rb](app/controllers/settings/webauthn_credentials_controller.rb)
- [app/javascript/controllers/webauthn_authentication_controller.js](app/javascript/controllers/webauthn_authentication_controller.js)
- [app/models/auth_config.rb](app/models/auth_config.rb)
- [app/models/mobile_device.rb](app/models/mobile_device.rb)
- [app/models/user.rb](app/models/user.rb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/layouts/imports.html.erb](app/views/layouts/imports.html.erb)
- [app/views/layouts/wizard.html.erb](app/views/layouts/wizard.html.erb)
- [app/views/mfa/verify.html.erb](app/views/mfa/verify.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [config/auth.yml](config/auth.yml)
- [config/initializers/auth.rb](config/initializers/auth.rb)
- [config/initializers/rack_attack.rb](config/initializers/rack_attack.rb)
- [config/locales/views/password_resets/en.yml](config/locales/views/password_resets/en.yml)
- [config/locales/views/password_resets/nb.yml](config/locales/views/password_resets/nb.yml)
- [config/locales/views/password_resets/tr.yml](config/locales/views/password_resets/tr.yml)
- [config/locales/views/sessions/en.yml](config/locales/views/sessions/en.yml)
- [db/migrate/20260503180000_rehash_plaintext_mfa_backup_codes.rb](db/migrate/20260503180000_rehash_plaintext_mfa_backup_codes.rb)
- [docs/hosting/webauthn.md](docs/hosting/webauthn.md)
- [spec/requests/api/v1/auth_spec.rb](spec/requests/api/v1/auth_spec.rb)
- [test/controllers/api/v1/auth_controller_test.rb](test/controllers/api/v1/auth_controller_test.rb)
- [test/controllers/mfa_controller_test.rb](test/controllers/mfa_controller_test.rb)
- [test/controllers/oidc_accounts_controller_test.rb](test/controllers/oidc_accounts_controller_test.rb)
- [test/controllers/passkey_sessions_controller_test.rb](test/controllers/passkey_sessions_controller_test.rb)
- [test/controllers/password_resets_controller_test.rb](test/controllers/password_resets_controller_test.rb)
- [test/controllers/registrations_controller_test.rb](test/controllers/registrations_controller_test.rb)
- [test/controllers/sessions_controller_test.rb](test/controllers/sessions_controller_test.rb)
- [test/controllers/settings/webauthn_credentials_controller_test.rb](test/controllers/settings/webauthn_credentials_controller_test.rb)
- [test/fixtures/oidc_identities.yml](test/fixtures/oidc_identities.yml)
- [test/models/mobile_device_test.rb](test/models/mobile_device_test.rb)
- [test/models/user_test.rb](test/models/user_test.rb)

</details>



This page provides a high-level overview of how Sure handles authentication, authorization, and data protection. It describes how the security components fit together and points to sub-pages for implementation detail.

- For the specific authentication methods (local login, OIDC/SSO, MFA, Passkeys): see [Authentication Methods](#8.1)
- For role definitions and Pundit policy enforcement: see [Authorization & Roles](#8.2)
- For encryption, rate limiting, and data protection strategies: see [Data Protection & Encryption](#8.3)
- For the REST API, OAuth tokens, and mobile authentication: see [API Access & Authentication](#8.4)
- For invitations, member management, and account sharing: see [Family & Member Management](#8.5)

---

## Architecture Overview

Security concerns in Sure are enforced at three distinct layers.

| Layer | Mechanism | Primary Code Location |
|---|---|---|
| Request authentication | `Authentication` concern, signed session cookie | [app/controllers/concerns/authentication.rb:1-77]() |
| Action authorization | Pundit policies, role checks | [app/models/user.rb:61-61]() |
| Data protection | Active Record Encryption, `Rack::Attack` | [app/models/user.rb:8-20](), [config/initializers/rack_attack.rb:3-110]() |

Every controller inherits from `ApplicationController`, which includes the `Authentication` concern. That concern installs a `before_action :authenticate_user!` that runs on every request unless explicitly skipped with `skip_authentication` [app/controllers/concerns/authentication.rb:4-15]().

Sources: [app/controllers/concerns/authentication.rb:1-16](), [app/models/user.rb:8-20](), [config/initializers/rack_attack.rb:3-110]()

---

## Authentication Flow

Sure supports traditional session-based authentication for web browsers and token-based authentication for mobile clients. For self-hosted instances, the system includes a "first login" detection that redirects to registration if no users exist [app/controllers/concerns/authentication.rb:56-59]().

**Diagram: Web Request Authentication Pipeline**

```mermaid
flowchart TD
    Request["Incoming HTTP Request"]
    AC["Authentication#authenticate_user!"]
    Cookie["cookies.signed[:session_token]"]
    FirstLogin{"User.count.zero? &&\nself_hosted?"}
    SessionRecord["Session.find_by(id: cookie_value)"]
    CurrentSet["Current.session = session_record"]
    RedirectReg["redirect_to new_registration_url"]
    RedirectLogin["redirect_to new_session_url"]

    Request --> AC
    AC --> Cookie
    Cookie -->|"present"| SessionRecord
    SessionRecord -->|"found"| CurrentSet
    SessionRecord -->|"not found"| FirstLogin
    Cookie -->|"blank"| FirstLogin
    
    FirstLogin -->|"true"| RedirectReg
    FirstLogin -->|"false"| RedirectLogin
```

Sources: [app/controllers/concerns/authentication.rb:18-40](), [app/controllers/concerns/authentication.rb:56-59]()

---

## Supported Authentication Methods

The application allows flexible login strategies, including local credentials, single sign-on (SSO), and passwordless passkeys.

| Method | Guard condition | Controller |
|---|---|---|
| Local email/password | `AuthConfig.local_login_enabled?` | [app/controllers/sessions_controller.rb:48-65]() |
| Passkeys (WebAuthn) | `AuthConfig.passkey_login_enabled?` | [app/controllers/passkey_sessions_controller.rb:1-40]() |
| OIDC / SSO | Provider configured in `sso_providers` | [app/controllers/sessions_controller.rb:126-179]() |
| MFA (TOTP/WebAuthn) | `user.otp_required?` | [app/controllers/sessions_controller.rb:68-72]() |

The `SessionsController` manages the web-based login form, which displays configured SSO providers like Google or generic OpenID Connect [app/views/sessions/new.html.erb:84-113](). Passkey support is integrated via the `webauthn-authentication` Stimulus controller [app/views/sessions/new.html.erb:61-81]().

**Diagram: MFA Verification Workflow**

```mermaid
flowchart TD
    Login["SessionsController#create\n(Successful Credentials)"]
    OTPReq{"User#otp_required?"}
    MFASession["session[:mfa_user_id] = user.id"]
    VerifyPage["MfaController#verify"]
    CodeSubmit["MfaController#verify_code"]
    CodeValid{"User#verify_otp?(params[:code])"}
    FinalSession["complete_mfa_sign_in(user)"]

    Login --> OTPReq
    OTPReq -->|"true"| MFASession
    MFASession --> VerifyPage
    VerifyPage --> CodeSubmit
    CodeSubmit --> CodeValid
    CodeValid -->|"true"| FinalSession
    OTPReq -->|"false"| FinalSession
```

Sources: [app/controllers/sessions_controller.rb:68-72](), [app/controllers/mfa_controller.rb:22-40](), [app/models/user.rb:68-72](), [app/views/sessions/new.html.erb:61-113]()

---

## Mobile & API Authentication

Mobile clients interact with the application through specialized SSO flows or direct API login via the `Api::V1::AuthController` [app/controllers/api/v1/auth_controller.rb:73-108](). The desktop application uses a PKCE-bound exchange to bridge system browser authentication back to the app's webview [app/controllers/sessions_controller.rb:157-190]().

**Diagram: Auth Controller Entity Mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        MobileLogin["Mobile SSO Start"]
        PasskeyAuth["Passkey Sign-in"]
        DesktopApp["Desktop App Auth"]
        APISignup["API User Registration"]
    end

    subgraph "Code Entity Space"
        MobileSSO["SessionsController#mobile_sso_start"]
        PasskeySession["PasskeySessionsController#create"]
        DesktopExchange["SessionsController#desktop_exchange"]
        APISignupFn["Api::V1::AuthController#signup"]
        RackAttack["Rack::Attack.throttle('api/requests')"]
    end

    MobileLogin -.-> MobileSSO
    PasskeyAuth -.-> PasskeySession
    DesktopApp -.-> DesktopExchange
    APISignup -.-> APISignupFn
    DesktopApp -.-> RackAttack
```

Sources: [app/controllers/sessions_controller.rb:126-152](), [app/controllers/sessions_controller.rb:157-190](), [app/controllers/passkey_sessions_controller.rb:1-40](), [app/controllers/api/v1/auth_controller.rb:15-71](), [config/initializers/rack_attack.rb:57-69]()

---

## Authorization & Role Management

Sure uses a role-based access control (RBAC) system defined in the `User` model [app/models/user.rb:61-61](). The first user of an instance is automatically granted the `super_admin` role [app/models/user.rb:81-85]().

| Role | Context | Purpose |
|---|---|---|
| `super_admin` | Instance | Full access. Can bypass local login restrictions via override [app/controllers/sessions_controller.rb:53-64](). |
| `admin` | Family | Can manage family settings, members, and invitations. |
| `member` | Family | Standard access to family data. |
| `guest` | Family | Restricted access, typically for view-only scenarios [test/controllers/registrations_controller_test.rb:115-133](). |

Sources: [app/models/user.rb:61-61](), [app/models/user.rb:81-85](), [app/controllers/sessions_controller.rb:53-64](), [test/controllers/registrations_controller_test.rb:30-42]()

---

## Data Protection & Encryption

Sure prioritizes data privacy through multiple layers:

1.  **At-Rest Encryption**: Sensitive data (emails, names, MFA secrets) is protected using Active Record Encryption [app/models/user.rb:8-20]().
2.  **Rate Limiting**: Throttling is applied to login, MFA, and API endpoints via `Rack::Attack` [config/initializers/rack_attack.rb:8-74]().
3.  **Local Login Gating**: Local password login can be disabled entirely in favor of SSO, with an optional emergency override for `super_admin` accounts [app/controllers/sessions_controller.rb:48-65]().
4.  **SSO-Only Users**: Users authenticated via SSO without a local password (JIT provisioning) are handled by skipping password validation during creation [app/models/user.rb:51-53]().
5.  **MFA Support**: Supports TOTP backup codes and WebAuthn (Passkeys) [app/models/user.rb:136-211](), [app/controllers/mfa_controller.rb:1-60]().
6.  **Audit Logging**: SSO events (login, logout, link, JIT creation) are recorded in `SsoAuditLog` [app/controllers/sessions_controller.rb:110-117](), [app/controllers/oidc_accounts_controller.rb:45-49]().

Sources: [app/models/user.rb:8-20](), [config/initializers/rack_attack.rb:1-110](), [app/controllers/sessions_controller.rb:48-65](), [app/controllers/oidc_accounts_controller.rb:45-49](), [app/models/user.rb:136-211]()

---

## Key Code Entities Summary

| Code Entity | File | Role |
|---|---|---|
| `Authentication` (concern) | [app/controllers/concerns/authentication.rb]() | Core logic for session lookup and `authenticate_user!` guard |
| `SessionsController` | [app/controllers/sessions_controller.rb]() | Handles local login, SSO callbacks, and PKCE-based desktop exchange |
| `RegistrationsController` | [app/controllers/registrations_controller.rb]() | Manages user signup, family creation, and invitation claiming |
| `MfaController` | [app/controllers/mfa_controller.rb]() | Manages TOTP and WebAuthn MFA verification and setup |
| `Api::V1::AuthController` | [app/controllers/api/v1/auth_controller.rb]() | Handles mobile-specific signup, login, and SSO token exchange |
| `Rack::Attack` | [config/initializers/rack_attack.rb]() | Enforces rate limits on authentication and API endpoints |

Sources: [app/controllers/concerns/authentication.rb:1-77](), [app/controllers/sessions_controller.rb:1-200](), [app/controllers/registrations_controller.rb:1-118](), [app/controllers/mfa_controller.rb:1-118](), [app/controllers/api/v1/auth_controller.rb:1-200]()

---

