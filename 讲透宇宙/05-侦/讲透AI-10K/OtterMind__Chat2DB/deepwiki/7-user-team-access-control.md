<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 7 User, Team & Access Control · fetched 2026-11-19 -->

# User, Team & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/pages/main/team/datasource-management/index.less](chat2db-client/src/pages/main/team/datasource-management/index.less)
- [chat2db-client/src/pages/main/team/datasource-management/index.tsx](chat2db-client/src/pages/main/team/datasource-management/index.tsx)
- [chat2db-client/src/pages/main/team/index.less](chat2db-client/src/pages/main/team/index.less)
- [chat2db-client/src/pages/main/team/index.tsx](chat2db-client/src/pages/main/team/index.tsx)
- [chat2db-client/src/pages/main/team/team-management/index.less](chat2db-client/src/pages/main/team/team-management/index.less)
- [chat2db-client/src/pages/main/team/team-management/index.tsx](chat2db-client/src/pages/main/team/team-management/index.tsx)
- [chat2db-client/src/pages/main/team/universal-add-modal/index.less](chat2db-client/src/pages/main/team/universal-add-modal/index.less)
- [chat2db-client/src/pages/main/team/universal-add-modal/index.tsx](chat2db-client/src/pages/main/team/universal-add-modal/index.tsx)
- [chat2db-client/src/pages/main/team/universal-drawer/index.less](chat2db-client/src/pages/main/team/universal-drawer/index.less)
- [chat2db-client/src/pages/main/team/universal-drawer/index.tsx](chat2db-client/src/pages/main/team/universal-drawer/index.tsx)
- [chat2db-client/src/pages/main/team/user-management/index.less](chat2db-client/src/pages/main/team/user-management/index.less)
- [chat2db-client/src/pages/main/team/user-management/index.tsx](chat2db-client/src/pages/main/team/user-management/index.tsx)
- [chat2db-client/src/service/team.ts](chat2db-client/src/service/team.ts)
- [chat2db-client/src/typings/team.ts](chat2db-client/src/typings/team.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java)

</details>



Chat2DB provides a comprehensive multi-user management system designed for collaborative environments. It allows administrators to manage users, organize them into teams, and control granular access to database resources (Data Sources). This system ensures that sensitive connection credentials and database operations are restricted to authorized personnel.

## Overview of Access Control

The access control model in Chat2DB is built around three primary entities: **Users**, **Teams**, and **Data Sources**. Permissions can be granted directly to a user or inherited via team membership.

### System Interaction Model

The following diagram illustrates how the frontend management components interact with the backend Admin API and Domain services to manage these relationships.

**Management Flow: UI to Code Entities**
```mermaid
graph TD
    subgraph "Frontend (chat2db-client)"
        UI["Team Management Page"] -- "calls" --> TS["team.ts (Service)"]
        UI --- UD["UniversalDrawer"]
        UI --- UAM["UniversalAddModal"]
    end

    subgraph "Backend Admin API (web-admin-api)"
        TS -- "HTTP GET/POST" --> UAC["UserAdminController"]
        TS -- "HTTP GET/POST" --> TAC["TeamAdminController"]
        TS -- "HTTP GET/POST" --> DSAC["DataSourceAdminController"]
        
        UAC -- "uses" --> UTAC["UserTeamAdminController"]
        UAC -- "uses" --> UDSAC["UserDataSourceAdminController"]
    end

    subgraph "Domain Layer (domain-core)"
        UTAC -- "invokes" --> TUS["TeamUserServiceImpl"]
        UDSAC -- "invokes" --> DAS["DataSourceAccessServiceImpl"]
        DSAC -- "invokes" --> DSS["DataSourceServiceImpl"]
    end

    subgraph "Persistence"
        TUS -- "MyBatis" --> TUM["TeamUserMapper"]
        DAS -- "MyBatis" --> DAM["DataSourceAccessMapper"]
    end
```
**Sources:** [chat2db-client/src/pages/main/team/index.tsx:10-31](), [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java:31-51](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:68-110]()

---

## Authentication & Login

Chat2DB supports standard user authentication and OAuth flows. Upon successful login, a token is generated and persisted in the frontend's `localStorage`. This token is automatically injected into the `Header` of every subsequent API request by the service layer.

The backend uses a `WebMvcConfigurer` interceptor chain to validate the `LoginUser` context before allowing access to protected resources.

For details, see [Authentication & Login](#7.1).

**Sources:** [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ContextUtils.java:1-20](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:97-104]()

---

## Team Management & Data Source Access

The team management module allows administrators to create logical groupings of users and assign data source permissions at scale.

### Key Management Components
*   **User Management**: CRUD operations on user accounts, including setting roles (e.g., `ADMIN`, `USER`) and status (`VALID`, `INVALID`) [chat2db-client/src/pages/main/team/user-management/index.tsx:36-108]().
*   **Team Management**: Creating teams and managing their membership. Users can be batch-added to teams via the `UserTeamAdminController` [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java:60-77]().
*   **Data Source Access**: Granting "Shared" data source access to specific users or teams. The `DataSourceAccessService` manages the `DataSourceAccessDO` entities that link resources to subjects [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java:68-86]().

### Data Source Permission Logic
When a data source is created, its `kind` (Private or Shared) determines its visibility. `SHARED` data sources can only be created by administrators [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:92-100]().

**Entity Relationship Diagram**
```mermaid
erDiagram
    "USER (UserDO)" ||--o{ "TEAM_USER (TeamUserDO)" : belongs_to
    "TEAM (TeamDO)" ||--o{ "TEAM_USER (TeamUserDO)" : contains
    "DATA_SOURCE (DataSourceDO)" ||--o{ "DATA_SOURCE_ACCESS (DataSourceAccessDO)" : has_permissions
    "USER (UserDO)" ||--o{ "DATA_SOURCE_ACCESS (DataSourceAccessDO)" : assigned_to
    "TEAM (TeamDO)" ||--o{ "DATA_SOURCE_ACCESS (DataSourceAccessDO)" : assigned_to
```
**Sources:** [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:154-160](), [chat2db-client/src/typings/team.ts:1-50](), [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java:68-86]()

### UI Implementation
The frontend provides a unified interface for these relations:
*   **`UniversalDrawer`**: A side panel used to view and delete affiliations (e.g., users in a team, or data sources accessible to a user) [chat2db-client/src/pages/main/team/universal-drawer/index.tsx:77-166]().
*   **`UniversalAddModal`**: A searchable modal using `debounce` to fetch and batch-assign users, teams, or data sources [chat2db-client/src/pages/main/team/universal-add-modal/index.tsx:28-61]().

For details, see [Team Management & Data Source Access](#7.2).

**Sources:** [chat2db-client/src/pages/main/team/index.tsx:12-31](), [chat2db-client/src/pages/main/team/datasource-management/index.tsx:34-87](), [chat2db-client/src/pages/main/team/user-management/index.tsx:197-221]()

---

