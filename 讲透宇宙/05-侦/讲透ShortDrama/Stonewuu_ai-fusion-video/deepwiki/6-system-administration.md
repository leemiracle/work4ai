<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 6 System Administration · fetched 2026-11-12 -->

# System Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(auth)/register/page.tsx/register/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx/settings/users/page.tsx)
- ai-fusion-video-web/components/dashboard/sidebar-nav.tsx
- ai-fusion-video-web/lib/api/auth.ts
- ai-fusion-video-web/lib/api/system-init.ts
- ai-fusion-video-web/lib/api/types.ts
- ai-fusion-video-web/lib/api/user.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java

</details>



System Administration encompasses the management of the platform's foundational infrastructure, including user identity, multi-tenant team structures, global system configurations, version maintenance, and art style preset management. These features ensure the platform remains secure, up-to-date, and configurable across different deployment environments.

## User & Team Management

The system utilizes a multi-tenant model centered around the `Team` entity and admin roles. Users interact with the platform within the context of an active team, managed via the `OwnerScope` model which facilitates resource isolation by associating entities with either a specific user or a team [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-39](). 

System initialization is handled via `SystemInitController`, which checks initialization status and provides setup workflows for the primary administrator [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62](). User management and administrative controls are exposed via frontend views such as `SettingsUsersPage` [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-74]().

**System Identity & Access Mapping**
| Feature | Code Entity | Responsibility |
|:---|:---|:---|
| User Service | `UserService` | CRUD for users, password management, and role assignment. |
| Team Service | `TeamService` | Manages team membership, team switching, and `OwnerScope` resolution [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-110](). |
| System Init | `SystemInitController` | Handles first-time setup and administrator initialization [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62](). |
| User UI | `SettingsUsersPage` | Next.js administration view for listing and searching users [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-118](). |

For details, see [User & Team Management](#6.1).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-110]()
- [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-118]()

## System Configuration & Version Management

The platform provides a centralized mechanism for managing global settings and monitoring the health and versioning of deployments through dedicated controllers and services.

### System Configuration
Global key-value configurations are managed via `SystemConfigService` and exposed through `SystemConfigController` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java:22-45](). These parameters control critical platform behaviors, including registration toggles, resource base URLs, and external access constraints.

### Initialization & Versioning
- **Initialization Status:** Endpoints under `/api/system/init/status` verify whether the system has been initialized and if user registration is permitted [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-44]().
- **Version Checking:** The system monitors updates by evaluating release tags against runtime versions, supporting update notifications within the administration settings panels.

**System Administration Logic Flow**

```mermaid
graph TD
    subgraph "Backend Services"
        SCS["SystemConfigService"]
        SCC["SystemConfigController"]
        SIC["SystemInitController"]
    end

    subgraph "Frontend UI"
        GSP["GeneralSettingsPage"]
        SUP["SettingsUsersPage"]
    end

    SCC -- "Manage Configs" --> SCS
    SIC -- "Check Status" --> SCS
    GSP -- "Fetch Settings" --> SCC
    SUP -- "Query Users" --> UAPI["userApi"]
    
    SCS -- "Persistence" --> DB[("afv_system_config")]
```

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java:22-45]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-44]()
- [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-74]()

## Art Style Presets

Art style presets dictate the visual tone and stylistic prompts applied during AI image and video generation pipelines. These styles are managed at the system configuration level, ensuring that preset identifiers, thumbnail assets, and underlying diffusion parameters remain consistent across projects.

**Entity Association Diagram**

```mermaid
classDiagram
    class User {
        +Long id
        +String username
        +List~String~ roles
    }
    class Team {
        +Long id
        +String name
    }
    class SystemConfig {
        +String configKey
        +String configValue
    }
    class OwnerScope {
        +Integer ownerType
        +Long ownerId
    }

    User "1" -- "*" Team : Member
    Team "1" -- "*" OwnerScope : Context
    SystemConfig --|> SystemConfigController : Exposed By
    TeamService --|> OwnerScope : Resolves
```

For details, see [System Configuration & Version Management](#6.2).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java:22-45]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-110]()

---

