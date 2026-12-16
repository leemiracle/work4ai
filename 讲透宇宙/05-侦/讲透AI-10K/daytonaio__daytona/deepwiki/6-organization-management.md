<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 6 Organization Management · fetched 2026-11-19 -->

# Organization Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/assets/templates/organization-invitation.template.ejs](apps/api/src/assets/templates/organization-invitation.template.ejs)
- [apps/api/src/common/utils/email.util.ts](apps/api/src/common/utils/email.util.ts)
- [apps/api/src/email/services/email.service.ts](apps/api/src/email/services/email.service.ts)
- [apps/api/src/migrations/1750751712412-migration.ts](apps/api/src/migrations/1750751712412-migration.ts)
- [apps/api/src/migrations/pre-deploy/1777973463276-migration.ts](apps/api/src/migrations/pre-deploy/1777973463276-migration.ts)
- [apps/api/src/organization/controllers/organization-invitation.controller.ts](apps/api/src/organization/controllers/organization-invitation.controller.ts)
- [apps/api/src/organization/controllers/organization.controller.ts](apps/api/src/organization/controllers/organization.controller.ts)
- [apps/api/src/organization/dto/organization.dto.ts](apps/api/src/organization/dto/organization.dto.ts)
- [apps/api/src/organization/dto/update-organization-quota.dto.ts](apps/api/src/organization/dto/update-organization-quota.dto.ts)
- [apps/api/src/organization/entities/organization.entity.ts](apps/api/src/organization/entities/organization.entity.ts)
- [apps/api/src/organization/services/organization-invitation.service.ts](apps/api/src/organization/services/organization-invitation.service.ts)
- [apps/api/src/organization/services/organization-role.service.ts](apps/api/src/organization/services/organization-role.service.ts)
- [apps/api/src/user/events/user-created.event.ts](apps/api/src/user/events/user-created.event.ts)
- [apps/api/src/user/user.service.ts](apps/api/src/user/user.service.ts)
- [libs/api-client-go/api_organizations.go](libs/api-client-go/api_organizations.go)
- [libs/api-client-go/model_organization.go](libs/api-client-go/model_organization.go)
- [libs/api-client-go/model_update_organization_quota.go](libs/api-client-go/model_update_organization_quota.go)
- [libs/api-client-python-async/daytona_api_client_async/api/organizations_api.py](libs/api-client-python-async/daytona_api_client_async/api/organizations_api.py)
- [libs/api-client-python-async/daytona_api_client_async/models/organization.py](libs/api-client-python-async/daytona_api_client_async/models/organization.py)
- [libs/api-client-python-async/daytona_api_client_async/models/update_organization_quota.py](libs/api-client-python-async/daytona_api_client_async/models/update_organization_quota.py)
- [libs/api-client-python/daytona_api_client/api/organizations_api.py](libs/api-client-python/daytona_api_client/api/organizations_api.py)
- [libs/api-client-python/daytona_api_client/models/organization.py](libs/api-client-python/daytona_api_client/models/organization.py)
- [libs/api-client-python/daytona_api_client/models/update_organization_quota.py](libs/api-client-python/daytona_api_client/models/update_organization_quota.py)
- [libs/api-client-ruby/lib/daytona_api_client/models/organization.rb](libs/api-client-ruby/lib/daytona_api_client/models/organization.rb)
- [libs/api-client/src/api/organizations-api.ts](libs/api-client/src/api/organizations-api.ts)
- [libs/api-client/src/models/organization.ts](libs/api-client/src/models/organization.ts)
- [libs/api-client/src/models/update-organization-quota.ts](libs/api-client/src/models/update-organization-quota.ts)

</details>



This page describes the organization management system in Daytona, which provides multi-tenancy capabilities. Organizations are the top-level resource ownership entity, with all sandboxes, snapshots, volumes, and other resources scoped to an organization. Each organization has members with specific roles and permissions, resource quotas, and suspension capabilities.

For details on managing membership and invitations, see [Organizations and Members](#6.1). For role-based access control, see [Roles and Permissions](#6.2). For resource quota enforcement, see [Resource Quotas and Limits](#6.3). For administrative control, see [Organization Suspension](#6.4).

## Organizations in Daytona

Daytona uses organizations as the fundamental unit of resource isolation. Every user belongs to at least one organization, and all resources created in the system are owned by an organization.

### Organization Entity Structure

The `Organization` entity defined in [apps/api/src/organization/entities/organization.entity.ts:13-222]() contains properties that define its behavior, limits, and configuration.

| Property | Description |
|----------|-------------|
| `id` | Unique organization identifier (UUID) [apps/api/src/organization/entities/organization.entity.ts:15]() |
| `personal` | Flag indicating if this is a user's private organization [apps/api/src/organization/entities/organization.entity.ts:26]() |
| `suspended` | Boolean status for administrative suspension [apps/api/src/organization/entities/organization.entity.ts:147]() |
| `defaultRegionId` | The preferred runner region for new resources [apps/api/src/organization/entities/organization.entity.ts:34]() |
| `maxCpuPerSandbox` | Per-sandbox CPU allocation limit (Default: 4) [apps/api/src/organization/entities/organization.entity.ts:41]() |
| `snapshotQuota` | Maximum number of snapshots allowed (Default: 30) [apps/api/src/organization/entities/organization.entity.ts:69]() |
| `otelConfig` | OpenTelemetry collection configuration for the organization [apps/api/src/organization/entities/organization.entity.ts:207]() |

**Sources:** [apps/api/src/organization/entities/organization.entity.ts:13-222](), [apps/api/src/migrations/pre-deploy/1777973463276-migration.ts:12]()

### Personal vs Team Organizations

The system distinguishes between two primary organization types during user onboarding via `UserService.create` [apps/api/src/user/user.service.ts:29-60]().

- **Personal Organizations**: Automatically created for every new user. They are intended for individual use, and the system explicitly forbids inviting other users to a personal organization [apps/api/src/organization/services/organization-invitation.service.ts:53-55]().
- **Team Organizations**: Created for collaboration. These support the full invitation lifecycle and role-based access control for multiple members [apps/api/src/organization/services/organization-invitation.service.ts:44-48]().

### Organization Management Architecture

The following diagram maps the relationship between users, organizations, and the backend services that manage them.

**Diagram: Organization Management Architecture**
```mermaid
graph TD
    User["User Entity"]
    Org["Organization Entity"]
    OrgUser["OrganizationUser Membership"]
    OrgInv["OrganizationInvitation"]
    
    OC["OrganizationController"]
    OS["OrganizationService"]
    OIS["OrganizationInvitationService"]
    OUS["OrganizationUserService"]
    
    User -- "1:N" --> OrgUser
    Org -- "1:N" --> OrgUser
    Org -- "1:N" --> OrgInv
    
    OC -- "calls" --> OS
    OC -- "calls" --> OIS
    OC -- "calls" --> OUS
    
    OIS -- "emits" --> Event["OrganizationEvents.INVITATION_CREATED"]
    Event -- "triggers" --> EmailSvc["EmailService.handleOrganizationInvitationCreated"]
    
    subgraph "Natural Language Space"
        "Membership"
        "Invitations"
        "Quotas"
    end
    
    subgraph "Code Entity Space"
        OrgUserEntity["OrganizationUser Entity"]
        OrgInvEntity["OrganizationInvitation Entity"]
        OIS_Svc["OrganizationInvitationService"]
        OS_Svc["OrganizationService"]
    end
```
**Sources:** [apps/api/src/organization/controllers/organization.controller.ts:63-70](), [apps/api/src/organization/services/organization-invitation.service.ts:31-42](), [apps/api/src/email/services/email.service.ts:38-41](), [apps/api/src/organization/entities/organization.entity.ts:120-142]()

## Membership and Invitations

Organization access is managed through an invitation-based membership model.

- **Invitation Creation**: Handled by `OrganizationInvitationService.create` [apps/api/src/organization/services/organization-invitation.service.ts:44-107](). Emails are normalized to lowercase to prevent duplicates [apps/api/src/common/utils/email.util.ts:7-9]().
- **Email Delivery**: When an invitation is saved, the `INVITATION_CREATED` event is emitted [apps/api/src/organization/services/organization-invitation.service.ts:95-104](). The `EmailService` listens for this event and renders the `organization-invitation.template.ejs` template to send the notification [apps/api/src/email/services/email.service.ts:38-67]().
- **Acceptance Flow**: Users can list their pending invitations [apps/api/src/organization/controllers/organization.controller.ts:72-86]() and accept them via the `acceptInvitation` endpoint [apps/api/src/organization/controllers/organization.controller.ts:103-139]().

For details on the invitation lifecycle and member management, see [Organizations and Members](#6.1).

**Sources:** [apps/api/src/organization/services/organization-invitation.service.ts:44-107](), [apps/api/src/email/services/email.service.ts:38-67](), [apps/api/src/organization/controllers/organization.controller.ts:103-139](), [apps/api/src/common/utils/email.util.ts:7-13]()

## Resource Quotas and Limits

Organizations are subject to various constraints to ensure system stability and cost control. These are defined in the `Organization` entity and exposed via `OrganizationDto` [apps/api/src/organization/dto/organization.dto.ts:11-205]().

- **Sandbox Resource Limits**: Organizations define `maxCpuPerSandbox`, `maxMemoryPerSandbox`, and `maxDiskPerSandbox` [apps/api/src/organization/entities/organization.entity.ts:36-56]().
- **Storage Quotas**: Includes `snapshotQuota` and `volumeQuota` [apps/api/src/organization/entities/organization.entity.ts:64-76]().
- **Rate Limiting**: Configurable per-minute limits for API authentication, sandbox creation, and lifecycle operations [apps/api/src/organization/entities/organization.entity.ts:78-118]().
- **Network Egress**: The `sandboxLimitedNetworkEgress` flag allows organizations to enforce a "block all" default network policy for sandboxes [apps/api/src/organization/entities/organization.entity.ts:182]().

For detailed configuration of these limits, see [Resource Quotas and Limits](#6.3).

**Sources:** [apps/api/src/organization/entities/organization.entity.ts:36-118](), [apps/api/src/organization/dto/organization.dto.ts:68-115]()

## Organization Suspension

Administrators can suspend organizations to immediately halt activity and resource consumption.

- **Suspension State**: When `suspended` is set to true, the `suspendedAt` and `suspensionReason` fields are populated [apps/api/src/organization/entities/organization.entity.ts:144-159]().
- **Cleanup Policy**: The `suspensionCleanupGracePeriodHours` defines the window before resources associated with a suspended organization are eligible for automated cleanup [apps/api/src/organization/entities/organization.entity.ts:160-165]().
- **Temporal Suspension**: The `suspendedUntil` field allows for scheduled unsuspension [apps/api/src/organization/entities/organization.entity.ts:166-171]().

For administrative workflows regarding suspension, see [Organization Suspension](#6.4).

**Sources:** [apps/api/src/organization/entities/organization.entity.ts:144-171](), [apps/api/src/organization/controllers/organization.controller.ts:38]()

## Multi-Language Client Support

The organization model is exported to all Daytona SDKs and API clients to allow programmatic management.

**Diagram: Organization Model Propagation**
```mermaid
graph LR
    Entity["Organization Entity TypeORM"] --> DTO["OrganizationDto NestJS"]
    DTO --> OpenAPI["OpenAPI Spec"]
    
    OpenAPI --> GoClient["apiclient.Organization Go"]
    OpenAPI --> PyClient["models.Organization Python"]
    OpenAPI --> TSClient["models.Organization TypeScript"]
    
    subgraph "Backend"
        Entity
        DTO
    end
    
    subgraph "Generated Clients"
        GoClient
        PyClient
        TSClient
    end
```
**Sources:** [libs/api-client-go/model_organization.go:24-76](), [libs/api-client-python/daytona_api_client/models/organization.py:31-61](), [apps/api/src/organization/dto/organization.dto.ts:11-146]()

---

