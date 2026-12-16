<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 4 Authentication and Authorization · fetched 2026-11-17 -->

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/controllers/auth/verification.js](console/app/controllers/auth/verification.js)
- [console/app/controllers/onboard/index.js](console/app/controllers/onboard/index.js)
- [console/app/controllers/onboard/verify-email.js](console/app/controllers/onboard/verify-email.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/routes/auth/verification.js](console/app/routes/auth/verification.js)
- [console/app/routes/onboard/verify-email.js](console/app/routes/onboard/verify-email.js)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/templates/auth/verification.hbs](console/app/templates/auth/verification.hbs)
- [console/app/templates/onboard/verify-email.hbs](console/app/templates/onboard/verify-email.hbs)
- [console/tests/unit/controllers/auth/verification-test.js](console/tests/unit/controllers/auth/verification-test.js)
- [console/tests/unit/routes/auth/verification-test.js](console/tests/unit/routes/auth/verification-test.js)

</details>



This document describes Fleetbase's authentication and authorization system, covering user login flows, session management, two-factor authentication (2FA), and the Identity and Access Management (IAM) framework. This page focuses on the technical implementation of authentication mechanisms and permission models.

For detailed information about specific authentication flows (login, 2FA verification, password reset), see [Authentication Flows](#4.1). For detailed 2FA implementation, see [Two-Factor Authentication](#4.2). For user management, roles, and permissions configuration, see [User Model and Permissions](#4.3).

## System Architecture Overview

The authentication system in Fleetbase is built as a multi-layered architecture with frontend (Ember.js) and backend (Laravel) components. The frontend uses Ember Simple Auth with a custom `authenticator:fleetbase`, while the backend provides RESTful authentication endpoints.

### Authentication System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer - Ember.js Console"
        AuthLoginController["AuthLoginController<br/>controllers/auth/login.js"]
        AuthTwoFaController["AuthTwoFaController<br/>controllers/auth/two-fa.js"]
        AuthTwoFaRoute["AuthTwoFaRoute<br/>routes/auth/two-fa.js"]
        AuthVerificationController["AuthVerificationController<br/>controllers/auth/verification.js"]
        SessionService["session (Service)<br/>from @fleetbase/ember-core"]
        FetchService["fetch (Service)<br/>HTTP Client"]
    end
    
    subgraph "API Endpoints"
        AuthLogin["POST /auth/login"]
        TwoFaCheck["POST /two-fa/check"]
        TwoFaValidate["POST /two-fa/validate"]
        TwoFaVerify["POST /two-fa/verify"]
        TwoFaResend["POST /two-fa/resend"]
        AuthVerifyEmail["POST /auth/verify-email"]
        AuthCreateSession["POST /auth/create-verification-session"]
    end
    
    subgraph "Data Models - Frontend"
        UserModel["UserModel<br/>models/user.js"]
        CompanyModel["CompanyModel<br/>models/company.js"]
    end
    
    subgraph "Storage"
        SessionStore["Session Store<br/>localStorage/sessionStorage"]
        MySQL["MySQL Database<br/>users, roles, permissions"]
    end
    
    AuthLoginController --> SessionService
    AuthLoginController --> FetchService
    AuthTwoFaController --> SessionService
    AuthTwoFaController --> FetchService
    AuthTwoFaRoute --> FetchService
    AuthVerificationController --> FetchService
    
    SessionService --> SessionStore
    
    AuthLoginController --> TwoFaCheck
    AuthLoginController --> AuthLogin
    AuthTwoFaRoute --> TwoFaValidate
    AuthTwoFaController --> TwoFaVerify
    AuthVerificationController --> AuthVerifyEmail
    AuthLoginController --> AuthCreateSession
    
    UserModel --> MySQL
    CompanyModel --> MySQL
    
    AuthLogin -.->|authToken| SessionService
    TwoFaVerify -.->|authToken| SessionService
    AuthVerifyEmail -.->|token| SessionService
```

**Sources:** [console/app/router.js:15-22](), [console/app/controllers/auth/login.js:7-151](), [console/app/controllers/auth/two-fa.js:11-162](), [console/app/routes/auth/two-fa.js:4-85](), [console/app/controllers/auth/verification.js:8-78]()

## Authentication Components

### Frontend Components

| Component | File Path | Key Methods/Properties |
|-----------|-----------|------------------------|
| **AuthLoginController** | `console/app/controllers/auth/login.js` | `login()`, `sendUserForEmailVerification()`, `identity`, `password`, `rememberMe` |
| **AuthTwoFaController** | `console/app/controllers/auth/two-fa.js` | `verifyCode()`, `resendCode()`, `cancelTwoFactor()`, `token`, `clientToken` |
| **AuthVerificationController** | `console/app/controllers/auth/verification.js` | `verifyCode()`, `resendEmail()`, `resendBySms()`, `code`, `token` |
| **OnboardVerifyEmailController** | `console/app/controllers/onboard/verify-email.js` | Extends `AuthVerificationController`, overrides `verifyCode()` for onboarding |
| **AuthTwoFaRoute** | `console/app/routes/auth/two-fa.js` | `beforeModel()`, `setupController()`, validates 2FA session |
| **session (Service)** | From `@fleetbase/ember-core` | `authenticate()`, `checkForTwoFactor()`, `manuallyAuthenticate()`, `store.persist()` |

### Route Structure

The authentication routes are defined in the router:

```javascript
// console/app/router.js
this.route('auth', function () {
    this.route('login', { path: '/' });
    this.route('forgot-password');
    this.route('reset-password', { path: '/reset-password/:id' });
    this.route('two-fa');
    this.route('verification');
});
this.route('onboard', function () {
    this.route('verify-email');
});
```

**Sources:** [console/app/router.js:15-22](), [console/app/router.js:12-14](), [console/app/controllers/auth/login.js:1-250](), [console/app/controllers/auth/two-fa.js:1-240](), [console/app/controllers/auth/verification.js:1-127]()

## Standard Authentication Flow

The standard login process authenticates users through an identity (email/username) and password combination, with conditional 2FA verification. For more details, see [Authentication Flows](#4.1).

### Login Flow with 2FA Check

```mermaid
sequenceDiagram
    participant User
    participant AuthLoginController
    participant session
    participant API
    
    User->>AuthLoginController: Enter identity & password
    AuthLoginController->>session: checkForTwoFactor(identity)
    session->>API: POST /two-fa/check
    API-->>session: {twoFaSession, isTwoFaEnabled}
    
    alt isTwoFaEnabled === true
        AuthLoginController->>session: store.persist({identity})
        AuthLoginController->>Router: transitionTo('auth.two-fa', {token: twoFaSession})
    else isTwoFaEnabled === false
        AuthLoginController->>session: authenticate('authenticator:fleetbase', {identity, password})
        session->>API: POST /auth/login
        API-->>session: {authToken}
    end
```

**Sources:** [console/app/controllers/auth/login.js:86-151](), [console/app/controllers/auth/two-fa.js:126-162]()

## Two-Factor Authentication

The 2FA system provides an additional security layer using time-based verification codes. The system uses a `clientToken` to track session expiration client-side. For details, see [Two-Factor Authentication](#4.2).

**Key Features:**
- **OTP Input:** Uses the `OtpInput` component for code entry [console/app/templates/auth/two-fa.hbs:22-22]().
- **Countdown Timer:** Displays a real-time countdown until the 2FA session expires [console/app/templates/auth/two-fa.hbs:25-28]().
- **Resend Logic:** Allows users to request a new code if the previous one expired or was not received [console/app/controllers/auth/two-fa.js:171-195]().

**Sources:** [console/app/controllers/auth/two-fa.js:1-240](), [console/app/templates/auth/two-fa.hbs:1-49]()

## User Model and Permissions

Fleetbase implements a hierarchical permission resolution system that aggregates permissions from direct assignments, roles, and policies. For details, see [User Model and Permissions](#4.3).

**Authorization Concepts:**
- **Permissions:** Granular access rights to specific actions or resources.
- **Roles:** Collections of permissions assigned to users.
- **Policies:** Dynamic rules that can be attached to users or roles to grant/deny permissions.
- **Multi-Tenancy:** Users are scoped to organizations (companies), and access is restricted based on organization membership [console/app/models/company.js:1-106]().

**Sources:** [console/app/controllers/console/admin/organizations/index/users.js:127-143](), [console/app/models/company.js:1-106]()

## Security Features

### Failed Login Tracking
The system tracks failed login attempts and displays a warning banner after 3 attempts, suggesting the user reset their password [console/app/controllers/auth/login.js:133-134](), [console/app/templates/auth/login.hbs:10-30]().

### Email Verification
New accounts or unverified logins are redirected to verification flows.
- **Standard Verification:** Handled by `AuthVerificationController` [console/app/controllers/auth/verification.js:60-78]().
- **Onboarding Verification:** Handled by `OnboardVerifyEmailController` [console/app/controllers/onboard/verify-email.js:21-39]().

**Sources:** [console/app/controllers/auth/login.js:136-138](), [console/app/controllers/auth/verification.js:1-127](), [console/app/templates/auth/login.hbs:10-30]()

---

