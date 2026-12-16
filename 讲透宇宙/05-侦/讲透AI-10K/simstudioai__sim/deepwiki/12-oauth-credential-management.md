<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 12 OAuth & Credential Management · fetched 2026-11-19 -->

# OAuth & Credential Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/app/api/auth/oauth/utils.test.ts](apps/sim/app/api/auth/oauth/utils.test.ts)
- [apps/sim/app/api/workflows/[id]/execute/route.test.ts](apps/sim/app/api/workflows/[id]/execute/route.test.ts)
- [apps/sim/app/api/workflows/[id]/log/route.ts](apps/sim/app/api/workflows/[id]/log/route.ts)
- [apps/sim/app/oauth-error/page.tsx](apps/sim/app/oauth-error/page.tsx)
- [apps/sim/blocks/blocks/salesforce.ts](apps/sim/blocks/blocks/salesforce.ts)
- [apps/sim/lib/auth/auth.ts](apps/sim/lib/auth/auth.ts)
- [apps/sim/lib/auth/connectors/providers.ts](apps/sim/lib/auth/connectors/providers.ts)
- [apps/sim/lib/auth/constants.test.ts](apps/sim/lib/auth/constants.test.ts)
- [apps/sim/lib/auth/constants.ts](apps/sim/lib/auth/constants.ts)
- [apps/sim/lib/logs/execution/completion-ledger-order.integration.ts](apps/sim/lib/logs/execution/completion-ledger-order.integration.ts)
- [apps/sim/lib/logs/execution/logger.test.ts](apps/sim/lib/logs/execution/logger.test.ts)
- [apps/sim/lib/logs/execution/logger.ts](apps/sim/lib/logs/execution/logger.ts)
- [apps/sim/lib/logs/execution/logging-session.test.ts](apps/sim/lib/logs/execution/logging-session.test.ts)
- [apps/sim/lib/logs/execution/logging-session.ts](apps/sim/lib/logs/execution/logging-session.ts)
- [apps/sim/lib/logs/types.ts](apps/sim/lib/logs/types.ts)
- [apps/sim/lib/oauth/credential-service.test.ts](apps/sim/lib/oauth/credential-service.test.ts)
- [apps/sim/lib/oauth/credential-service.ts](apps/sim/lib/oauth/credential-service.ts)
- [apps/sim/lib/oauth/microsoft.test.ts](apps/sim/lib/oauth/microsoft.test.ts)
- [apps/sim/lib/oauth/microsoft.ts](apps/sim/lib/oauth/microsoft.ts)
- [apps/sim/lib/oauth/oauth.test.ts](apps/sim/lib/oauth/oauth.test.ts)
- [apps/sim/lib/oauth/oauth.ts](apps/sim/lib/oauth/oauth.ts)
- [apps/sim/lib/oauth/terminal-errors.ts](apps/sim/lib/oauth/terminal-errors.ts)
- [apps/sim/lib/oauth/types.ts](apps/sim/lib/oauth/types.ts)
- [apps/sim/lib/oauth/utils.ts](apps/sim/lib/oauth/utils.ts)
- [apps/sim/tools/salesforce/create_account.ts](apps/sim/tools/salesforce/create_account.ts)
- [apps/sim/tools/salesforce/create_custom_field.ts](apps/sim/tools/salesforce/create_custom_field.ts)
- [apps/sim/tools/salesforce/create_custom_object.ts](apps/sim/tools/salesforce/create_custom_object.ts)
- [apps/sim/tools/salesforce/delete_account.ts](apps/sim/tools/salesforce/delete_account.ts)
- [apps/sim/tools/salesforce/delete_custom_field.ts](apps/sim/tools/salesforce/delete_custom_field.ts)
- [apps/sim/tools/salesforce/get_accounts.ts](apps/sim/tools/salesforce/get_accounts.ts)
- [apps/sim/tools/salesforce/index.ts](apps/sim/tools/salesforce/index.ts)
- [apps/sim/tools/salesforce/list_dashboards.ts](apps/sim/tools/salesforce/list_dashboards.ts)
- [apps/sim/tools/salesforce/list_reports.ts](apps/sim/tools/salesforce/list_reports.ts)
- [apps/sim/tools/salesforce/query.ts](apps/sim/tools/salesforce/query.ts)
- [apps/sim/tools/salesforce/run_report.ts](apps/sim/tools/salesforce/run_report.ts)
- [apps/sim/tools/salesforce/types.ts](apps/sim/tools/salesforce/types.ts)
- [apps/sim/tools/salesforce/update_account.ts](apps/sim/tools/salesforce/update_account.ts)
- [apps/sim/tools/salesforce/utils.ts](apps/sim/tools/salesforce/utils.ts)
- [packages/db/migrations/meta/_journal.json](packages/db/migrations/meta/_journal.json)
- [packages/db/schema.ts](packages/db/schema.ts)
- [packages/testing/src/mocks/auth-oauth-utils.mock.ts](packages/testing/src/mocks/auth-oauth-utils.mock.ts)
- [packages/testing/src/mocks/schema.mock.ts](packages/testing/src/mocks/schema.mock.ts)
- [scripts/check-api-validation-contracts.ts](scripts/check-api-validation-contracts.ts)

</details>





This page provides a comprehensive high-level guide to the OAuth integration and credential handling subsystem in Sim. It explains how external service connections are established, stored, and managed across the platform.

The OAuth system provides a hierarchical provider structure supporting 30+ services across multiple base providers (Google, Microsoft, Slack, etc.). Credentials are created from OAuth accounts and linked to workspaces, enabling tools and blocks to access external APIs on behalf of users.

For execution-time credential consumption, see [Tool Integration & Execution](#4.6). For user session management, see [Authentication & Authorization](#2.6).

---

## OAuth Provider System

Sim employs a **hierarchical OAuth provider system** where broad base providers (e.g., Google, Microsoft) encompass multiple granular services (e.g., Gmail, Google Drive, Outlook). This structure supports fine-grained scope management per service and allows credential reuse or distinction when necessary.

The central provider configuration is the `OAUTH_PROVIDERS` record defined in [apps/sim/lib/oauth/oauth.ts:100-215](). Each provider entry specifies a base identity, React icons for UI branding, and a nested `services` map enumerating individual OAuth services.

### OAuth Provider Hierarchy Diagram

```mermaid
graph LR
    subgraph "Code Entity Space: apps/sim/lib/oauth/oauth.ts"
        OAUTH_PROVIDERS["OAUTH_PROVIDERS Record"]
        Google["google (Base Provider)"]
        Microsoft["microsoft (Base Provider)"]
        Slack["slack (Base Provider)"]
        
        Gmail["gmail (Service)"]
        GDrive["google-drive (Service)"]
        GSheets["google-sheets (Service)"]
        Outlook["outlook (Service)"]
        Teams["microsoft-teams (Service)"]
        OneDrive["onedrive (Service)"]
        SlackSvc["slack (Service)"]
    end

    OAUTH_PROVIDERS --> Google
    OAUTH_PROVIDERS --> Microsoft
    OAUTH_PROVIDERS --> Slack
    
    Google --> Gmail
    Google --> GDrive
    Google --> GSheets
    Microsoft --> Outlook
    Microsoft --> Teams
    Microsoft --> OneDrive
    Slack --> SlackSvc
    
    Gmail -.-> ScopesGmail["scopes: [gmail.send, gmail.modify, ...]"]
    GDrive -.-> ScopesGDrive["scopes: [drive.file, drive, ...]"]
    GSheets -.-> ScopesGSheets["scopes: [drive.file, drive, ...]"]
    Teams -.-> ScopesTeams["scopes: [...]"]
    SlackSvc -.-> ScopesSlack["scopes: [channels:read, chat:write, ...]"]
```

This configuration defines each OAuth service’s permissions and specific provider identifiers, enabling detailed scope control and user consent management.

**Sources**: [apps/sim/lib/oauth/oauth.ts:100-215](), [apps/sim/lib/oauth/utils.ts:14-100]()

For detailed configuration and scope management, see [OAuth Provider System](#12.1).

---

## OAuth Connection Flow

Sim differentiates between **accounts** and **credentials** to manage OAuth integrations efficiently:

- **Accounts**: User-level OAuth tokens managed by Better Auth; stored in the `account` table in the database schema [packages/db/schema.ts:155-182]().
- **Credentials**: Workspace-scoped entities referencing OAuth accounts, stored in the `credential` table, used by workflows and blocks.

### Connections UI Entry Points

- **Integration Detail Page**: Allows workspace members to add OAuth or Service Account connections to Sim via integration UI components.
- **Credential Selector Component**: UI widget used inside workflow editors (`credential-selector.tsx`) to select or link a credential for a block or tool. This component manages authorization states, requested scopes, and triggers connection flows when needed.

### Connection Flow Mechanics

Connecting a new OAuth credential involves associating the credential draft created during OAuth authorization with the correct workspace and service. This process handles bridging the stateless OAuth redirect lifecycle with Sim’s stateful workspace credential management.

#### OAuth Credential Connection Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "CredentialSelector (Client UI)"
    participant API as "/api/auth/oauth/connections"
    participant Auth as "Better Auth (OAuth Callback)"
    participant Processor as "Credential Draft Processor"

    User->>UI: Click "Connect" button
    UI->>API: POST create OAuth credential draft
    API-->>UI: Returns draft ID
    UI->>User: Redirects to OAuth provider authorization page
    User->>Auth: Completes OAuth authorization
    Auth->>Processor: captureOAuthCredentialDraftBinding (bind draft to account)
    Processor->>Processor: processCredentialDraft (finalize credential linking)
    Processor-->>UI: New workspace credential created
```

The `pendingCredentialDraft` acts as a transient state to link the external OAuth account token to the workspace-scoped credential. This pattern allows seamless credential creation and reconnection workflows.

**Sources**:  
- [apps/sim/lib/auth/auth.ts:90-105]()  
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/credential-selector/credential-selector.tsx:44-61]()  
- [packages/db/schema.ts:155-182]()

For authorization flow details, pending credential drafts, and post-connection hooks, see [OAuth Connection Flow](#12.2).

---

## Credential Sets, Groups & Fan-out

Credentials control access to third-party APIs on behalf of users and tools in Sim. The system supports complex cases such as multiple credentials per workspace, credential grouping, and managed enrollment for synchronized fan-out of identity contexts.

- Credentials are **workspace-scoped** entities stored in the `credential` table [packages/db/schema.ts:155-182]().
- **Fan-out** scenarios allow multiple credentials per provider in a workspace, enabling workflow blocks to operate with different identities or scopes.
- **Credential Groups and Managed Enrollment** enable synchronization of credentials across users (e.g., managing Slack user tokens within an organizational credential group).
- Billing attribution is tracked per credential to assign consumption costs accurately.

### Service Accounts vs OAuth Tokens

- Service accounts authenticate via non-interactive key material, without OAuth flows. They have dedicated service account provider IDs.
- Examples include Google service accounts and the Claude platform’s service account integration [apps/sim/lib/oauth/oauth.ts:132-146]().

### Knowledge Base Connectors

The knowledge base functionality uses credential sets to connect external data sources (Gmail, Slack, Google Drive, etc.) for document syncing. Credentials manage sync state, error handling, and minimize repeated user OAuth prompts.

#### Credential and Knowledge Connector Architecture Diagram

```mermaid
graph TD
    subgraph "Code Entities"
        CredentialTable["credential table (workspace-scoped credentials)"]
        AccountTable["account table (Better Auth accounts)"]
        CredentialGroups["credentialGroup and credentialGroupEnrollment tables"]

        KBConnectors["Knowledge Base ConnectorsSection UI"]
        WorkflowCS["Workflow CredentialSelector UI"]
    end

    AccountTable -->|OAuth tokens| CredentialTable
    CredentialTable --> WorkflowCS
    CredentialTable --> KBConnectors
    CredentialTable --> CredentialGroups
```

This diagram illustrates the relationships linking OAuth accounts, workspace credentials, credential groups, and UIs that expose or consume these credentials.

**Sources**:  
- [packages/db/schema.ts:155-182]()  
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connectors-section/connectors-section.tsx:170-199]()  
- [apps/sim/hooks/queries/credentials.ts:1-180]()

For organized credential management, webhook fan-out sets, and related billing, see [Credential Sets, Groups & Fan-out](#12.3).

---

## Provider-Specific Handling

Special handling logic is implemented for some OAuth providers or services that require non-standard flow or token lifecycle management:

- **Microsoft**: Tracks 90-day refresh token expiry and integrates proactive refresh strategies. It also handles specialized Microsoft ID token parsing for user information [apps/sim/lib/oauth/microsoft.ts:1-135]().
- **Salesforce**: Supports multiple Salesforce authorization hosts (production/sandbox) and unifies multiple related provider IDs under a consistent interface [apps/sim/lib/auth/connectors/providers.ts:120-180]().
- **Monday.com**: Uses OAuth 2.1 with custom token exchanges and expiration parsing, handled explicitly in [apps/sim/lib/oauth/monday.ts:1-50]().
- **Slack**: Managed credentials can have token fan-out chains (e.g., bot tokens, user tokens) and special hooks to fan out refresh tokens via credential groups [apps/sim/lib/oauth/types.ts:25-32]().

Sim maintains a comprehensive, centralized map of OAuth scope strings to clear human-readable descriptions (`SCOPE_DESCRIPTIONS`) for UI display and consent introspection [apps/sim/lib/oauth/utils.ts:14-119]().

**Sources**:  
- [apps/sim/lib/oauth/utils.ts:14-119]()  
- [apps/sim/lib/oauth/microsoft.ts:1-135]()  
- [apps/sim/lib/auth/connectors/providers.ts:120-180]()  
- [apps/sim/lib/oauth/oauth.ts:90-211]()

For these special provider cases, refresh token expiry, instance URL handling, and token service account nuances, see [Provider-Specific Handling](#12.4).

---

# References to Child Pages

This parent page introduces core concepts and relationships of OAuth and credential management within Sim. Detailed documentation of each subsystem is maintained in its respective child page:

- [OAuth Provider System](#12.1) — Document `OAUTH_PROVIDERS` configuration, hierarchical service structure, and scope management.
- [OAuth Connection Flow](#12.2) — Explain the authorization flow, credential drafts, account hooks, and credential creation/reconnection.
- [Credential Sets, Groups & Fan-out](#12.3) — Document credential sets for webhooks, credential groups, managed enrollment/invites, and per-credential billing.
- [Provider-Specific Handling](#12.4) — Explain special cases: Microsoft refresh token expiry, Monday, Salesforce instance URLs, token service accounts, and provider metadata.

---

# Summary Diagram: OAuth Integration in Sim Studio

```mermaid
graph TD
    subgraph "Natural Language Space"
      User["User"]
      Workspace["Workspace"]
      Workflow["WorkflowEditor"]
      IntegrationSettings["IntegrationSettingsUI"]
      OAuthProvider["OAuthProvider"]
      Credential["WorkspaceCredential"]
      ServiceAccount["ServiceAccountCredentials"]
      Tool["ToolBlocks"]
      KnowledgeBase["KnowledgeBaseConnectors"]
    end

    subgraph "Code Entity Space"
      OAUTH_PROVIDERS["OAUTH_PROVIDERS (lib/oauth/oauth.ts)"]
      OAuthConnectionAPI["/api/auth/oauth/connections (route)"]
      CredentialDraftProcessor["draft-processor.ts"]
      CredentialHooks["hooks/queries/credentials.ts"]
      CredentialTable["credential table (DB)"]
      AccountTable["account table (DB)"]
      ServiceAccountHandlers["credential-create.ts"]
      WorkspaceEnvAPI["workspace environment API"]
      KnowledgeSection["ConnectorsSection Component"]
    end

    User -->|Starts OAuth Flow| Workflow
    Workflow -->|Opens CredentialSelector| CredentialHooks
    CredentialHooks -->|Creates draft & initiates OAuth| OAuthConnectionAPI
    OAuthProvider -->|Authorizes & Redirects| OAuthConnectionAPI
    OAuthConnectionAPI --> CredentialDraftProcessor
    CredentialDraftProcessor --> CredentialTable
    CredentialTable --> Workflow
    CredentialTable --> Tool
    ServiceAccount --> ServiceAccountHandlers
    KnowledgeBase --> KnowledgeSection
    KnowledgeSection --> CredentialTable
    Workspace --> WorkspaceEnvAPI
```

This diagram bridges high-level concepts of user interaction and system components with the core code entities managing OAuth and credential lifecycle.

**Sources:**  
- [apps/sim/lib/oauth/oauth.ts:100-215]()  
- [apps/sim/lib/oauth/utils.ts:14-120]()  
- [apps/sim/lib/oauth/microsoft.ts:1-135]()  
- [apps/sim/lib/auth/connectors/providers.ts:120-180]()  
- [apps/sim/hooks/queries/credentials.ts:1-180]()  
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/credential-selector/credential-selector.tsx:44-61]()  
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connectors-section/connectors-section.tsx:170-199]()  
- [packages/db/schema.ts:155-182]()

---

# Summary

This page has provided a structured overview of Sim’s OAuth and credential management subsystem, emphasizing:

- The hierarchical and extensible provider configuration.
- Separation of user-level OAuth accounts and workspace-scoped credentials.
- The OAuth connection flow using credential drafts.
- Complex credential grouping and fan-out strategies.
- Provider-specific token handling and refresh considerations.

Each topic is expanded with links to its dedicated child page for in-depth technical details.

---

# Next Steps

Explore detailed child pages for implementation and usage:

- [OAuth Provider System](#12.1)  
- [OAuth Connection Flow](#12.2)  
- [Credential Sets, Groups & Fan-out](#12.3)  
- [Provider-Specific Handling](#12.4)

---

