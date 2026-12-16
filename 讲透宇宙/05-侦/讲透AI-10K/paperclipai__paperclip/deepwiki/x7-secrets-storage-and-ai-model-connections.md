<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page Secrets Storage and AI Model Connections · fetched 2026-11-19 -->

# Secrets Storage and AI Model Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/connections/AI-CONNECTIONS.md](doc/connections/AI-CONNECTIONS.md)
- [packages/db/src/company-secret-proposals-migration.test.ts](packages/db/src/company-secret-proposals-migration.test.ts)
- [packages/db/src/migrations/0452_secret_proposal_secret_cascade.sql](packages/db/src/migrations/0452_secret_proposal_secret_cascade.sql)
- [packages/db/src/schema/company_secret_proposals.ts](packages/db/src/schema/company_secret_proposals.ts)
- [packages/db/src/status-card-migrations.test.ts](packages/db/src/status-card-migrations.test.ts)
- [server/src/__tests__/agent-hire-ai-connections.test.ts](server/src/__tests__/agent-hire-ai-connections.test.ts)
- [server/src/__tests__/ai-connections.test.ts](server/src/__tests__/ai-connections.test.ts)
- [server/src/__tests__/antigravity-ai-connections.integration.test.ts](server/src/__tests__/antigravity-ai-connections.integration.test.ts)
- [server/src/__tests__/antigravity-ai-runtime.test.ts](server/src/__tests__/antigravity-ai-runtime.test.ts)
- [server/src/__tests__/antigravity-connection-models.test.ts](server/src/__tests__/antigravity-connection-models.test.ts)
- [server/src/__tests__/antigravity-managed-subscription.test.ts](server/src/__tests__/antigravity-managed-subscription.test.ts)
- [server/src/__tests__/aws-secrets-manager-provider.test.ts](server/src/__tests__/aws-secrets-manager-provider.test.ts)
- [server/src/__tests__/connection-intents-service.test.ts](server/src/__tests__/connection-intents-service.test.ts)
- [server/src/__tests__/connection-management.integration.test.ts](server/src/__tests__/connection-management.integration.test.ts)
- [server/src/__tests__/decision-models.test.ts](server/src/__tests__/decision-models.test.ts)
- [server/src/__tests__/invite-rate-limit-route.test.ts](server/src/__tests__/invite-rate-limit-route.test.ts)
- [server/src/__tests__/invite-rate-limit.test.ts](server/src/__tests__/invite-rate-limit.test.ts)
- [server/src/__tests__/invite-token-entropy.test.ts](server/src/__tests__/invite-token-entropy.test.ts)
- [server/src/__tests__/secret-proposals-routes.test.ts](server/src/__tests__/secret-proposals-routes.test.ts)
- [server/src/__tests__/secrets-routes.test.ts](server/src/__tests__/secrets-routes.test.ts)
- [server/src/__tests__/secrets-service.test.ts](server/src/__tests__/secrets-service.test.ts)
- [server/src/errors.ts](server/src/errors.ts)
- [server/src/routes/secrets.ts](server/src/routes/secrets.ts)
- [server/src/secrets/aws-secrets-manager-provider.ts](server/src/secrets/aws-secrets-manager-provider.ts)
- [server/src/secrets/types.ts](server/src/secrets/types.ts)
- [server/src/services/ai-connection-runtime.ts](server/src/services/ai-connection-runtime.ts)
- [server/src/services/ai-connections.ts](server/src/services/ai-connections.ts)
- [server/src/services/antigravity-connection-models.ts](server/src/services/antigravity-connection-models.ts)
- [server/src/services/chat-github-management.ts](server/src/services/chat-github-management.ts)
- [server/src/services/chat-github-sponsor.test.ts](server/src/services/chat-github-sponsor.test.ts)
- [server/src/services/connection-intents.ts](server/src/services/connection-intents.ts)
- [server/src/services/invite-rate-limit.ts](server/src/services/invite-rate-limit.ts)
- [server/src/services/native-runtime/antigravity-runner-credentials.test.ts](server/src/services/native-runtime/antigravity-runner-credentials.test.ts)
- [server/src/services/retained-ai-credential-cleanup.ts](server/src/services/retained-ai-credential-cleanup.ts)
- [server/src/services/retained-google-credential-cleanup.test.ts](server/src/services/retained-google-credential-cleanup.test.ts)
- [server/src/services/secret-proposals.ts](server/src/services/secret-proposals.ts)
- [server/src/services/secrets.ts](server/src/services/secrets.ts)
- [server/src/services/tool-access/actor.ts](server/src/services/tool-access/actor.ts)
- [server/src/services/tool-access/applications/projection.ts](server/src/services/tool-access/applications/projection.ts)
- [server/src/services/tool-access/catalog/action-summary.ts](server/src/services/tool-access/catalog/action-summary.ts)
- [server/src/services/tool-access/catalog/contracts.ts](server/src/services/tool-access/catalog/contracts.ts)
- [server/src/services/tool-access/connections/organization-grant.ts](server/src/services/tool-access/connections/organization-grant.ts)
- [server/src/services/tool-access/connections/personal-identity.ts](server/src/services/tool-access/connections/personal-identity.ts)
- [server/src/services/tool-access/connections/setup-policy.ts](server/src/services/tool-access/connections/setup-policy.ts)
- [server/src/services/tool-access/oauth/access-finalization.ts](server/src/services/tool-access/oauth/access-finalization.ts)
- [server/src/services/tool-access/oauth/authorization-constraints.ts](server/src/services/tool-access/oauth/authorization-constraints.ts)
- [server/src/services/tool-access/oauth/authorization-start.ts](server/src/services/tool-access/oauth/authorization-start.ts)
- [server/src/services/tool-access/oauth/catalog-completion.ts](server/src/services/tool-access/oauth/catalog-completion.ts)
- [server/src/services/tool-access/oauth/cloud-callback.ts](server/src/services/tool-access/oauth/cloud-callback.ts)
- [server/src/services/tool-access/oauth/direct-callback.ts](server/src/services/tool-access/oauth/direct-callback.ts)
- [server/src/services/tool-access/oauth/state.ts](server/src/services/tool-access/oauth/state.ts)
- [server/src/services/tool-access/oauth/vercel-callback.ts](server/src/services/tool-access/oauth/vercel-callback.ts)
- [ui/src/pages/apps/chat/GitHubBotConfiguration.tsx](ui/src/pages/apps/chat/GitHubBotConfiguration.tsx)
- [ui/src/pages/apps/chat/GitHubBotManagement.test.tsx](ui/src/pages/apps/chat/GitHubBotManagement.test.tsx)
- [ui/src/pages/apps/chat/GitHubSponsorSelect.test.tsx](ui/src/pages/apps/chat/GitHubSponsorSelect.test.tsx)
- [ui/src/pages/apps/chat/GitHubSponsorSelect.tsx](ui/src/pages/apps/chat/GitHubSponsorSelect.tsx)

</details>



This page explains how Paperclip stores and manages secure credentials, how secret proposals coordinate human-in-the-loop secret provisioning, and how AI model connections are configured and resolved at runtime. This subsystem is architecturally distinct from generic tool connections, ensuring that model provider keys and subscription tokens are securely isolated from standard tool integrations and never leak into logs or transcripts.

---

## Secret Storage Architecture and Backing Providers

The secret storage engine is owned by `secretService` in `server/src/services/secrets.ts` [server/src/services/secrets.ts:38-68] and backed by encrypted persistence models in the database (`companySecrets`, `companySecretVersions`, and `companySecretProviderConfigs`) [server/src/services/secrets.ts:4-20]. 

Paperclip supports pluggable secret provider modules. The default provider is `local_encrypted`, which encrypts payloads using a configured master key file (such as `PAPERCLIP_SECRETS_MASTER_KEY_FILE`). Alternative provider integrations include AWS Secrets Manager (`server/src/secrets/aws-secrets-manager-provider.ts`) and HashiCorp Vault.

Every secret mutation enforces strict concurrency controls and version selectors. For example, secret rotation checks version consistency against `COMPANY_SECRET_VERSION_UNIQUE_CONSTRAINT` to prevent race conditions during concurrent updates [server/src/services/secrets.ts:121-125].

```mermaid
graph TD
    sub5["SecretRoutesAPI"] -->|Calls| secServ["SecretService"]
    secServ -->|Reads/Writes| dbSecrets["CompanySecretsTable"]
    secServ -->|Delegates Encryption| prov["SecretProviderModule"]
    prov -->|Persists Securely| localProv["LocalEncryptedProvider"]
    prov -->|Persists Securely| awsProv["AwsSecretsManagerProvider"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Secret Storage Control Architecture mapping API endpoints to persistence layers and pluggable providers.*

Sources: `server/src/services/secrets.ts`, `server/src/secrets/local-encrypted-provider.ts`, `server/src/secrets/aws-secrets-manager-provider.ts`

---

## Secret Proposals and Agent Boundaries

Agents frequently require credentials during task execution but are strictly prohibited from directly committing raw secret values [server/src/__tests__/secrets-routes.test.ts:158-170]. When an agent encounters a missing credential, it triggers a secret proposal flow (`server/src/services/secret-proposals.ts`) and requests human input via status cards or confirmation interactions [server/src/__tests__/secrets-routes.test.ts:172-185].

If an agent attempts to POST a raw secret value directly to `/api/companies/:companyId/secrets`, the server rejects the request with a `403 Forbidden` error, instructing the agent to direct the human user to **Settings → Secrets** [server/src/__tests__/secrets-routes.test.ts:158-170]. This guarantees that credentials originate solely from authenticated human actors.

Sources: `server/src/services/secret-proposals.ts`, `server/src/routes/secrets.ts`, `server/src/__tests__/secrets-routes.test.ts`

---

## AI Model Connections vs. Tool Connections

AI model connections are managed by `aiConnectionService` in `server/src/services/ai-connections.ts` [server/src/services/ai-connections.ts:67]. While they share the underlying `toolConnections` table schema, they are explicitly distinguished by setting `connectionPurpose = "ai"` [server/src/services/ai-connections.ts:102].

### Resolution Modes
The resolver examines `runtimeConfig.aiConnection` to determine how provider credentials are bound to an execution run:
1. **`responsible_user`**: Resolves the responsible user's personal provider default (either a subscription token or an API key) [doc/connections/AI-CONNECTIONS.md:100-102].
2. **`shared`**: Uses a named organization-level `connectionId` and `grantId` subject to role and agent access checks [doc/connections/AI-CONNECTIONS.md:103-105].
3. **`delegated`**: An explicit personal account selection bound to the task or agent profile.

Supported providers include Anthropic (Claude), OpenAI (Codex), Google (Gemini), OpenRouter, and xAI (Grok) [doc/connections/AI-CONNECTIONS.md:60-69].

```mermaid
graph TD
    taskRun["HeartbeatRunInvocation"] -->|Inspects RuntimeConfig| aiRouter["AiConnectionRouterService"]
    aiRouter -->|Evaluates Mode| modeCheck{BindingMode}
    modeCheck -->|responsible_user| userDef["AiProviderDefaultsTable"]
    modeCheck -->|shared| sharedGrant["ConnectionGrantsTable"]
    modeCheck -->|delegated| personalAcct["ToolConnectionsTable"]
    userDef --> resolvedCred["ResolvedCredentialBuffer"]
    sharedGrant --> resolvedCred
    personalAcct --> resolvedCred

    classDef default stroke:#000,fill:none;
```
*Diagram 2: AI Model Connection Resolution Routing Flow mapping execution configuration to credential sources.*

Sources: `server/src/services/ai-connections.ts`, `server/src/services/ai-connection-router.ts`, `doc/connections/AI-CONNECTIONS.md`

---

## Runtime Resolution and Credential Delivery

When a heartbeat run starts, `prepareManagedAiRuntime` in `server/src/services/ai-connection-runtime.ts` securely provisions the environment [server/src/services/ai-connection-runtime.ts:1-33]. 

To prevent credentials from leaking into logs or telemetry:
- Sensitive environment variables (defined in `AI_AUTH_ENV_KEYS`, such as `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`) are filtered and injected dynamically into the isolated child process or runner container [server/src/services/ai-connection-runtime.ts:53-84].
- Command payloads and audit logs pass through scrubbers like `redactRunnerApiPayloads` (`server/src/__tests__/connection-management.integration.test.ts:13`), substituting sensitive tokens with redaction sentinels before writing to `heartbeat_run_events` or activity logs.

Sources: `server/src/services/ai-connection-runtime.ts`, `server/src/services/native-runtime/runner-api-log-redaction.ts`

---

## Where to Change It & Investigation Map

| Responsibility | Source Location | Key Functions / Classes | Regression Test Suite |
| :--- | :--- | :--- | :--- |
| **Secret Storage & Encryption** | `server/src/services/secrets.ts` [server/src/services/secrets.ts:1-68] | `secretService`, `localEncryptedProvider` | `server/src/__tests__/secrets-service.test.ts` [server/src/__tests__/secrets-service.test.ts:148-150] |
| **Secret Proposals & Gating** | `server/src/services/secret-proposals.ts` | `secretProposalService` | `server/src/__tests__/secrets-routes.test.ts` [server/src/__tests__/secrets-routes.test.ts:133-185] |
| **AI Connection Resolution** | `server/src/services/ai-connections.ts` [server/src/services/ai-connections.ts:67-110] | `aiConnectionService`, `list`, `setDefault` | `server/src/__tests__/ai-connections.test.ts` [server/src/__tests__/ai-connections.test.ts:80-90] |
| **Runtime Credential Injection** | `server/src/services/ai-connection-runtime.ts` [server/src/services/ai-connection-runtime.ts:1-33] | `prepareManagedAiRuntime`, `AI_AUTH_ENV_KEYS` | `server/src/__tests__/connection-management.integration.test.ts` [server/src/__tests__/connection-management.integration.test.ts:44-65] |

### Investigation Steps for Characteristic Failures
1. **Agent Credential Rejection**: If an agent fails with a `403 Forbidden` when attempting to store a key, verify that the request originated from an authenticated board session rather than an agent JWT [server/src/__tests__/secrets-routes.test.ts:158-170].
2. **AI Connection Incompatibility**: If `isAiConnectionIncompatible` throws a `422` during agent startup, check project-level configuration files (e.g., `.claude/settings.json` or `.codex/config.toml`) for conflicting inline API keys or `apiKeyHelper` declarations [server/src/services/ai-connection-runtime.ts:39-50].
3. **Missing Provider Defaults**: If a `responsible_user` binding fails to resolve, confirm that the user has established a personal provider default via `/:company/apps` [doc/connections/AI-CONNECTIONS.md:3-4, 100-102].

Sources: `server/src/services/secrets.ts`, `server/src/services/ai-connections.ts`, `server/src/services/ai-connection-runtime.ts`, `doc/connections/AI-CONNECTIONS.md`

---

