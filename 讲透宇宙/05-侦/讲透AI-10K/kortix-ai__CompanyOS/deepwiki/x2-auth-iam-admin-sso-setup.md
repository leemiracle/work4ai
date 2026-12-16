<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · extra page Auth, IAM Admin & SSO Setup · fetched 2026-11-19 -->

# Auth, IAM Admin & SSO Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/integration-private-channels-http.test.ts](apps/api/src/__tests__/integration-private-channels-http.test.ts)
- [apps/api/src/__tests__/unit-tunnel-auth.test.ts](apps/api/src/__tests__/unit-tunnel-auth.test.ts)
- [apps/api/src/tunnel/core/rate-limiter.ts](apps/api/src/tunnel/core/rate-limiter.ts)
- [apps/api/src/tunnel/index.ts](apps/api/src/tunnel/index.ts)
- [apps/api/src/tunnel/routes/auth.ts](apps/api/src/tunnel/routes/auth.ts)
- [apps/api/src/tunnel/routes/connections.ts](apps/api/src/tunnel/routes/connections.ts)
- [apps/api/src/tunnel/routes/device-auth.ts](apps/api/src/tunnel/routes/device-auth.ts)
- [apps/web/public/sso-setup/google/attribute-mapping-1.png](apps/web/public/sso-setup/google/attribute-mapping-1.png)
- [apps/web/public/sso-setup/google/create-app-2.png](apps/web/public/sso-setup/google/create-app-2.png)
- [apps/web/src/app/(auth)/auth/callback/route.test.ts](apps/web/src/app/(auth)/auth/callback/route.test.ts)
- [apps/web/src/app/(auth)/auth/callback/route.ts](apps/web/src/app/(auth)/auth/callback/route.ts)
- [apps/web/src/app/(auth)/auth/callback/signup-destination.test.ts](apps/web/src/app/(auth)/auth/callback/signup-destination.test.ts)
- [apps/web/src/app/[locale]/(auth)/auth/email-link-step.test.tsx](apps/web/src/app/[locale]/(auth)/auth/email-link-step.test.tsx)
- [apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx](apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx)
- [apps/web/src/app/[locale]/(auth)/auth/entry-link-default.test.tsx](apps/web/src/app/[locale]/(auth)/auth/entry-link-default.test.tsx)
- [apps/web/src/app/[locale]/(auth)/auth/page.tsx](apps/web/src/app/[locale]/(auth)/auth/page.tsx)
- [apps/web/src/app/not-found-messages.test.tsx](apps/web/src/app/not-found-messages.test.tsx)
- [apps/web/src/app/not-found.tsx](apps/web/src/app/not-found.tsx)
- [apps/web/src/components/iam/enterprise-upsell.test.ts](apps/web/src/components/iam/enterprise-upsell.test.ts)
- [apps/web/src/components/iam/enterprise-upsell.tsx](apps/web/src/components/iam/enterprise-upsell.tsx)
- [apps/web/src/components/iam/identity-intro.tsx](apps/web/src/components/iam/identity-intro.tsx)
- [apps/web/src/components/iam/scim-card.tsx](apps/web/src/components/iam/scim-card.tsx)
- [apps/web/src/components/iam/sso-card.tsx](apps/web/src/components/iam/sso-card.tsx)
- [apps/web/src/features/sso-setup/guides.ts](apps/web/src/features/sso-setup/guides.ts)
- [apps/web/src/features/sso-setup/setup-wizard.tsx](apps/web/src/features/sso-setup/setup-wizard.tsx)
- [apps/web/src/features/sso-setup/sso-setup.test.ts](apps/web/src/features/sso-setup/sso-setup.test.ts)
- [apps/web/src/i18n/request.ts](apps/web/src/i18n/request.ts)
- [apps/web/src/lib/auth/return-url.test.mts](apps/web/src/lib/auth/return-url.test.mts)
- [apps/web/src/lib/auth/return-url.test.ts](apps/web/src/lib/auth/return-url.test.ts)
- [apps/web/src/lib/auth/return-url.ts](apps/web/src/lib/auth/return-url.ts)
- [apps/web/src/lib/scim-url.test.ts](apps/web/src/lib/scim-url.test.ts)
- [apps/web/src/lib/scim-url.ts](apps/web/src/lib/scim-url.ts)
- [apps/web/src/middleware-desktop-legacy-paths.test.ts](apps/web/src/middleware-desktop-legacy-paths.test.ts)
- [tests/src/flows/tunnel.flow.ts](tests/src/flows/tunnel.flow.ts)
- [tests/src/flows/workspace-routes.flow.ts](tests/src/flows/workspace-routes.flow.ts)

</details>



## Purpose and Scope
This document details the authentication infrastructure, Identity and Access Management (IAM) administration components, SAML Single Sign-On (SSO) setup wizards, System for Cross-domain Identity Management (SCIM) directory synchronization, and enterprise tier entitlement gates within Kortix CompanyOS (`apps/web` and `apps/api`).

---

## 1. Unified Authentication Pipeline & Callbacks

CompanyOS implements a unified authentication interface via `AuthPage` (`apps/web/src/app/[locale]/(auth)/auth/page.tsx:1-169`), combining login and registration into a single email-first entry flow. Rather than presenting explicit sign-in versus sign-up toggles, typing an email evaluates its existence server-side. Depending on the result, the UI routes the user to password authentication, magic links, or OTP code validation via `EmailLinkStep` (`apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx:1-54`).

Authentication callbacks from external IdPs or Supabase GoTrue are captured by the web callback route handler (`apps/web/src/app/(auth)/auth/callback/route.ts:1-116`). This router handles code/token exchanges, desktop/mobile app session bouncing, and expired token recovery.

```mermaid
graph TD
  User["User Browser"] -->|Submits Email| AuthPage["AuthPage (apps/web/src/app/[locale]/(auth)/auth/page.tsx)"]
  AuthPage -->|Resolves Mode| ResolveAuthMode["resolveAuthMode (apps/web/src/app/[locale]/(auth)/auth/page.tsx)"]
  AuthPage -->|Sends Link/OTP| EmailLinkStep["EmailLinkStep (apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx)"]
  EmailLinkStep -->|User clicks link| AuthCallback["AuthCallback Route (apps/web/src/app/(auth)/auth/callback/route.ts)"]
  AuthCallback -->|Exchanges code/token| SupabaseAuth["Supabase GoTrue Engine"]
  AuthCallback -->|Sanitizes Return URL| Sanitizer["sanitizeAuthReturnUrl (apps/web/src/lib/auth/return-url.ts)"]
  Sanitizer -->|Redirects to target| Dashboard["Dashboard / Workspace Landing"]

  style AuthPage fill:none,stroke:#000,stroke-width:1px
  style AuthCallback fill:none,stroke:#000,stroke-width:1px
  style Sanitizer fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Unified authentication request pipeline bridging client views to server callbacks.*

Sources: 
- `apps/web/src/app/[locale]/(auth)/auth/page.tsx:1-169`
- `apps/web/src/app/[locale]/(auth)/auth/email-link-step.tsx:1-54`
- `apps/web/src/app/(auth)/auth/callback/route.ts:1-116`

---

## 2. Return URL Sanitization & Navigation Security

To prevent open redirect vulnerabilities and post-authentication routing attacks (such as dropping brand-new accounts onto foreign projects), return URLs are strictly processed by `sanitizeAuthReturnUrl` and `resolveNewAccountReturnUrl` (`apps/web/src/lib/auth/return-url.ts:1-146`).

Key validation rules implemented in `apps/web/src/lib/auth/return-url.ts:53-110`:
- **Path Confinement**: URLs must be relative paths starting with a single `/`. Off-origin URLs, protocol-relative strings (`//`), backslashes, and control characters are stripped.
- **Normalization**: Paths are normalized via `new URL()` to evaluate dot segments (`..`) before checking prefixes, preventing path traversal bypasses.
- **Legacy Filtering**: Dangerous endpoints such as `/logout`, `/dashboard`, or raw `/workspaces` are overridden to point to the secure landing path (`PROJECT_LANDING_PATH`).
- **New Account Safety**: `resolveNewAccountReturnUrl` checks `isSignupSafeReturnUrl` to ensure new users are routed to onboarding or allowed invite flows rather than account-scoped resources created prior to their identity.

Sources:
- `apps/web/src/lib/auth/return-url.ts:1-146`

---

## 3. Identity & Access Management (IAM) Admin Cards

Organization administrators manage SAML SSO and SCIM directory integrations directly from account settings using dedicated UI cards (`apps/web/src/components/iam/sso-card.tsx` and `apps/web/src/components/iam/scim-card.tsx`).

### SAML SSO Card (`SsoCard`)
- **SP Details (`SpDetails`)**: Renders copyable Service Provider configuration data (Entity ID and Reply ACS URL) computed from runtime environment configs via `buildSamlSpUrls` (`apps/web/src/components/iam/sso-card.tsx:75-131`).
- **Group Mapping**: Integrates `PrincipalPicker` and group mapping handlers (`createSsoGroupMapping`, `deleteSsoGroupMapping`) to sync IdP groups with CompanyOS organization permissions (`apps/web/src/components/iam/sso-card.tsx:144-179`).

### SCIM Provisioning Card (`ScimCard`)
- **Bearer Tokens**: Generates, lists, and revokes long-lived SCIM bearer tokens (`createScimToken`, `revokeScimToken`). Secrets are displayed exactly once upon creation.
- **Provisioning Health (`ProvisioningHealthPanel`)**: Polls account member and group endpoints (`listAccountMembers`, `listGroups`) to supply real-time synchronization metrics and freshness tracking (`apps/web/src/components/iam/scim-card.tsx:81-171`).

Sources:
- `apps/web/src/components/iam/sso-card.tsx:1-131`
- `apps/web/src/components/iam/scim-card.tsx:1-171`

---

## 4. Guided SSO & Directory Sync (SCIM) Setup Wizard

Complex enterprise IdP onboarding is streamlined via the guided setup wizard (`apps/web/src/features/sso-setup/setup-wizard.tsx:1-177`), driven by structured provider guides (`apps/web/src/features/sso-setup/guides.ts:1-138`).

```mermaid
graph TD
  IAMCard["IAM Settings Card (sso-card.tsx / scim-card.tsx)"] -->|Launches Wizard| SetupWizard["SetupWizard (apps/web/src/features/sso-setup/setup-wizard.tsx)"]
  SetupWizard -->|Loads Metadata & Steps| Guides["ProviderGuides (apps/web/src/features/sso-setup/guides.ts)"]
  SetupWizard -->|Persists Progress| LocalStorage["Window.localStorage (storageKey)"]
  SetupWizard -->|Stashes Metadata XML/URL| MetadataStash["loadMetadataStash / saveMetadataStash"]
  SetupWizard -->|Executes Import/Mint| IamClient["IAM Client API (apps/web/src/lib/iam-client.ts)"]
  IamClient -->|Persists Provider config| ApiService["Bun/Hono Backend (apps/api)"]

  style SetupWizard fill:none,stroke:#000,stroke-width:1px
  style Guides fill:none,stroke:#000,stroke-width:1px
  style IamClient fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Guided SSO/SCIM setup wizard architecture and state management.*

### Wizard Workflow & Implementation Details
- **Provider Selection**: Screen 1 allows admins to pick an IdP (Microsoft Entra, Okta, Google Workspace, Cloudflare, PingOne, Auth0, or Custom). Brand logos are mapped via `PROVIDER_ICONS` (`apps/web/src/features/sso-setup/setup-wizard.tsx:77-87`).
- **Step-by-Step Guides (`PROVIDER_GUIDES` & `SCIM_PROVIDER_GUIDES`)**: Each guide defines ordered `StepBlock` items supporting prose, schematic console mockups (`StepSchematic`), copyable SP values, and claim-mapping tables (`apps/web/src/features/sso-setup/guides.ts:28-72`).
- **Inline Pivotal Steps**: SSO wizard steps capture metadata URLs or XML inputs inline (`metadata-input`), stashing them in `localStorage` via `saveMetadataStash` so the subsequent import step (`importSsoProviderFromMetadata`) requires zero context switching (`apps/web/src/features/sso-setup/setup-wizard.tsx:135-160`).
- **Progress Persistence**: Step completion states are persisted per account, flow, and provider using `storageKey` (`apps/web/src/features/sso-setup/setup-wizard.tsx:108-129`).

Sources:
- `apps/web/src/features/sso-setup/setup-wizard.tsx:1-177`
- `apps/web/src/features/sso-setup/guides.ts:1-138`
- `apps/web/src/features/sso-setup/sso-setup.test.ts:1-101`

---

## 5. Enterprise Upsell & Entitlement Gates

Feature access for advanced IAM controls (SAML SSO, SCIM sync, audit logs) is guarded by entitlement checks. When non-entitled accounts attempt to access identity configurations, the interface replaces management panels with the enterprise upsell component (`apps/web/src/components/iam/enterprise-upsell.tsx`).

The wizard checks account entitlements before rendering, ensuring organizations on standard tiers are guided smoothly toward upgrading their subscription without exposing restricted administrative APIs.

Sources:
- `apps/web/src/features/sso-setup/setup-wizard.tsx:34-118`
- `apps/web/src/components/iam/enterprise-upsell.tsx:1-50`

---

