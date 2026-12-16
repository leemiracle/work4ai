<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 4 Authentication & Authorization · fetched 2026-11-13 -->

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/__tests__/auth-sign-in-page.clienttest.tsx](web/src/__tests__/auth-sign-in-page.clienttest.tsx)
- [web/src/__tests__/server/cloud-signup-event.servertest.ts](web/src/__tests__/server/cloud-signup-event.servertest.ts)
- [web/src/__tests__/server/unit/next-auth-route-malformed-input.servertest.ts](web/src/__tests__/server/unit/next-auth-route-malformed-input.servertest.ts)
- [web/src/__tests__/server/unit/nextauth-invalid-callback-url.servertest.ts](web/src/__tests__/server/unit/nextauth-invalid-callback-url.servertest.ts)
- [web/src/__tests__/server/unit/signupAttribution.servertest.ts](web/src/__tests__/server/unit/signupAttribution.servertest.ts)
- [web/src/components/error-page.clienttest.tsx](web/src/components/error-page.clienttest.tsx)
- [web/src/components/layouts/app-layout/utils/pathClassification.ts](web/src/components/layouts/app-layout/utils/pathClassification.ts)
- [web/src/components/layouts/utilities/routes.ts](web/src/components/layouts/utilities/routes.ts)
- [web/src/features/auth-credentials/components/ResetPasswordPage.clienttest.tsx](web/src/features/auth-credentials/components/ResetPasswordPage.clienttest.tsx)
- [web/src/features/auth-credentials/components/ResetPasswordPage.tsx](web/src/features/auth-credentials/components/ResetPasswordPage.tsx)
- [web/src/features/auth-credentials/lib/credentialsServerUtils.ts](web/src/features/auth-credentials/lib/credentialsServerUtils.ts)
- [web/src/features/auth-credentials/server/credentialsRouter.ts](web/src/features/auth-credentials/server/credentialsRouter.ts)
- [web/src/features/auth-credentials/server/signupApiHandler.ts](web/src/features/auth-credentials/server/signupApiHandler.ts)
- [web/src/features/auth/EnterpriseSsoRequiredPage.tsx](web/src/features/auth/EnterpriseSsoRequiredPage.tsx)
- [web/src/features/auth/SignInPage.tsx](web/src/features/auth/SignInPage.tsx)
- [web/src/features/auth/SignUpPage.tsx](web/src/features/auth/SignUpPage.tsx)
- [web/src/features/auth/constants.ts](web/src/features/auth/constants.ts)
- [web/src/features/auth/lib/createProjectMembershipsOnSignup.ts](web/src/features/auth/lib/createProjectMembershipsOnSignup.ts)
- [web/src/features/auth/lib/expectedAuthErrors.clienttest.ts](web/src/features/auth/lib/expectedAuthErrors.clienttest.ts)
- [web/src/features/auth/lib/expectedAuthErrors.ts](web/src/features/auth/lib/expectedAuthErrors.ts)
- [web/src/features/auth/lib/signupAttribution.ts](web/src/features/auth/lib/signupAttribution.ts)
- [web/src/features/auth/lib/signupSteps.ts](web/src/features/auth/lib/signupSteps.ts)
- [web/src/features/auth/server/getSignInPageServerSideProps.ts](web/src/features/auth/server/getSignInPageServerSideProps.ts)
- [web/src/features/onboarding/components/NewsletterOptIn.tsx](web/src/features/onboarding/components/NewsletterOptIn.tsx)
- [web/src/features/posthog-analytics/ServerPosthog.ts](web/src/features/posthog-analytics/ServerPosthog.ts)
- [web/src/pages/api/auth/[...nextauth].ts](web/src/pages/api/auth/[...nextauth].ts)
- [web/src/pages/api/auth/signup-verify.ts](web/src/pages/api/auth/signup-verify.ts)
- [web/src/pages/auth/enterprise-sso-required.tsx](web/src/pages/auth/enterprise-sso-required.tsx)

</details>



## Purpose and Scope

Langfuse authentication covers browser sign-in and account flows, including email/password signup, email verification, and enterprise SSO detection. Authorization is the secondary layer: it determines what an authenticated user or API client may access across organizations and projects. This parent page maps those concerns to their core code entry points and links to detailed child pages. [web/src/pages/api/auth/[...nextauth].ts:1-9](), [web/src/features/auth-credentials/server/signupApiHandler.ts:31-60]()

Sources: [web/src/pages/api/auth/[...nextauth].ts:1-9](), [web/src/features/auth-credentials/server/signupApiHandler.ts:31-60]()

## System Scope and Components

The web authentication entry point is the NextAuth catch-all route, `web/src/pages/api/auth/[...nextauth].ts`. Signup processes are split between direct email/password registration (`signupApiHandler`) and email-verification registration (`signup-verify.ts`); both apply signup eligibility checks (`validateSignupEligibility`), which enforce configuration-based restrictions and domain-based SSO requirements. [web/src/pages/api/auth/[...nextauth].ts:66-80](), [web/src/features/auth-credentials/server/signupApiHandler.ts:31-60](), [web/src/pages/api/auth/signup-verify.ts:28-44]()

For details on API-key lifecycle, permission scopes, and role-based access control, see [API Key Management](#4.3) and [RBAC & Permissions](#4.4).

Sources: [web/src/pages/api/auth/[...nextauth].ts:66-80](), [web/src/features/auth-credentials/server/signupApiHandler.ts:31-60](), [web/src/pages/api/auth/signup-verify.ts:28-44]()

## High-Level Architecture

The diagram below connects the user-facing browser authentication flow to the named route and handler entities in the codebase. The SSO lookup is shared by the signup eligibility validator and related endpoints. [web/src/pages/api/auth/[...nextauth].ts:66-80](), [web/src/features/auth-credentials/server/signupApiHandler.ts:31-60]()

Title: Browser Authentication Flow and Code Entities

```mermaid
flowchart TD
    Browser["Browser"]
    AuthRoute["web/src/pages/api/auth/[...nextauth].ts"]
    SignupHandler["signupApiHandler"]
    VerifyHandler["web/src/pages/api/auth/signup-verify.ts"]
    Eligibility["validateSignupEligibility"]
    SsoLookup["getSsoAuthProviderIdForDomain"]

    Browser -->|"NextAuth requests"| AuthRoute
    Browser -->|"Email/password signup"| SignupHandler
    Browser -->|"Verification signup"| VerifyHandler
    SignupHandler --> Eligibility
    VerifyHandler --> Eligibility
    Eligibility --> SsoLookup
```

Sources: [web/src/pages/api/auth/[...nextauth].ts:66-80](), [web/src/features/auth-credentials/server/signupApiHandler.ts:31-60](), [web/src/pages/api/auth/signup-verify.ts:28-44]()

The code-level view below details the handoff from signup handling to account creation and project-membership initialization. [web/src/features/auth-credentials/server/signupApiHandler.ts:104-120](), [web/src/features/auth-credentials/lib/credentialsServerUtils.ts:40-78]()

Title: Email and Password Signup Code Path

```mermaid
flowchart LR
    SignupRoute["signupApiHandler"]
    Eligibility["validateSignupEligibility"]
    CreateUser["createUserEmailPassword"]
    PasswordHash["hashPassword"]
    UserRecord["prisma.user.create"]
    Memberships["createProjectMembershipsOnSignup"]

    SignupRoute --> Eligibility
    SignupRoute --> CreateUser
    CreateUser --> PasswordHash
    CreateUser --> UserRecord
    CreateUser --> Memberships
```

Sources: [web/src/features/auth-credentials/server/signupApiHandler.ts:104-120](), [web/src/features/auth-credentials/lib/credentialsServerUtils.ts:40-78]()

## Authentication System

The NextAuth catch-all route acts as the primary web authentication request handler. It executes request-level guards prior to passing control to NextAuth, including handling `HEAD` requests, restricting non-`POST` requests to the credentials callback, and validating `callbackUrl` parameters against open-redirect vectors. [web/src/pages/api/auth/[...nextauth].ts:66-109]()

Account creation for email/password users is managed by `signupApiHandler` and `createUserEmailPassword`, which validate eligibility, hash passwords using `hashPassword`, create user records via Prisma, and initialize default memberships. [web/src/features/auth-credentials/server/signupApiHandler.ts:104-120](), [web/src/features/auth-credentials/lib/credentialsServerUtils.ts:40-78]()

For details on NextAuth configuration, provider setup, session callbacks, sign-in/sign-up pages, and credential reset workflows, see [Authentication System](#4.1).

Sources: [web/src/pages/api/auth/[...nextauth].ts:66-109](), [web/src/features/auth-credentials/server/signupApiHandler.ts:104-120](), [web/src/features/auth-credentials/lib/credentialsServerUtils.ts:40-78]()

## Multi-tenant SSO

Instance sign-up routines evaluate whether an email domain is bound to SSO enforcement rules or custom identity providers via `getSsoAuthProviderIdForDomain`. [web/src/features/auth-credentials/server/signupApiHandler.ts:20-62]()

For domain-based SSO provider detection, the `SsoConfig` database schema, credential encryption, and verified domain management, see [Multi-tenant SSO](#4.2).

Sources: [web/src/features/auth-credentials/server/signupApiHandler.ts:20-62]()

## API Key Management

External integrations and SDK clients authenticate via scoped API keys. Creation, secret hashing, scope enforcement, and verification are handled through dedicated service layers.

For complete documentation on API key creation, hashed secret storage, and verification mechanics, see [API Key Management](#4.3).

Sources: [web/src/pages/api/auth/[...nextauth].ts:1-9]()

## RBAC & Permissions

Authentication establishes identity, while authorization governs resource access. Default organization roles and project memberships are provisioned during user sign-up via `createProjectMembershipsOnSignup`. [web/src/features/auth/lib/createProjectMembershipsOnSignup.ts:15-88]()

For details on role resolution, scope-based permissions, membership/invite administration, and audit logs, see [RBAC & Permissions](#4.4).

Sources: [web/src/features/auth/lib/createProjectMembershipsOnSignup.ts:15-88]()

---

