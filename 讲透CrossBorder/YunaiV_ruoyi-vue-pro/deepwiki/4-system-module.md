<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 4 System Module · fetched 2026-11-17 -->

# System Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/api/message/user/AdminUserProfileUpdateMessage.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/api/message/user/AdminUserProfileUpdateMessage.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/oauth2/OAuth2OpenController.http](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/oauth2/OAuth2OpenController.http)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/oauth2/OAuth2OpenController.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/oauth2/OAuth2OpenController.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/TenantController.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/TenantController.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/TenantPackageController.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/TenantPackageController.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/vo/tenant/TenantRespVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/vo/tenant/TenantRespVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/vo/tenant/TenantSaveReqVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/vo/tenant/TenantSaveReqVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/user/UserController.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/user/UserController.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/user/vo/user/UserSimpleRespVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/user/vo/user/UserSimpleRespVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/app/tenant/AppTenantController.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/app/tenant/AppTenantController.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/app/tenant/vo/AppTenantRespVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/app/tenant/vo/AppTenantRespVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/mysql/oauth2/OAuth2AccessTokenMapper.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/mysql/oauth2/OAuth2AccessTokenMapper.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/mysql/oauth2/OAuth2RefreshTokenMapper.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/mysql/oauth2/OAuth2RefreshTokenMapper.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/job/token/TokenCleanJob.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/job/token/TokenCleanJob.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/mq/producer/user/AdminUserProducer.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/mq/producer/user/AdminUserProducer.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2GrantServiceImpl.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2GrantServiceImpl.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenService.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenService.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImpl.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImpl.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantPackageService.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantPackageService.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantPackageServiceImpl.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantPackageServiceImpl.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantService.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantService.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantServiceImpl.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantServiceImpl.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserService.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserService.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserServiceImpl.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserServiceImpl.java)

</details>



## Purpose and Scope

The System Module (`yudao-module-system`) is the foundational business module responsible for identity and access management, organizational structure, and system configuration. It provides core capabilities that other modules depend on, including user management, role-based access control (RBAC), department hierarchy, and multi-tenancy support.

This module implements the identity layer for administrative users (`AdminUser`), along with social authentication integration for third-party providers. It also manages the system-wide error code constants and notification services.

For infrastructure concerns like file storage and scheduled jobs, see [Infrastructure Module](#5). For the underlying security framework implementation, see [Security Framework and Authentication](#3.3).

---

## Module Architecture

### Maven Module Structure

The System Module follows the API/BIZ separation pattern used throughout the codebase:

```mermaid
graph TB
    subgraph "yudao-module-system"
        API["yudao-module-system-api<br/>Interface Definitions<br/>DTOs, Enums, Constants"]
        BIZ["yudao-module-system-biz<br/>Business Implementation<br/>Controllers, Services, DAL"]
    end
    
    subgraph "Framework Dependencies"
        SEC["yudao-spring-boot-starter-security<br/>OAuth2 + Spring Security"]
        MYB["yudao-spring-boot-starter-mybatis<br/>MyBatis-Plus + Dynamic DS"]
        REDIS["yudao-spring-boot-starter-redis<br/>Cache Management"]
        TENANT["yudao-spring-boot-starter-biz-tenant<br/>Multi-Tenancy Support"]
    end
    
    BIZ --> API
    BIZ --> SEC
    BIZ --> MYB
    BIZ --> REDIS
    BIZ --> TENANT
    
    style API fill:none
    style BIZ fill:none
```

**Sources**: Based on architectural patterns in `yudao-module-system/pom.xml` and module organization.

---

## Core Domain Model

### Entity Relationships

```mermaid
erDiagram
    "AdminUserDO" ||--o{ "UserRole" : "has"
    "AdminUserDO" }o--|| "DeptDO" : "belongs to"
    "AdminUserDO" ||--o{ "UserPostDO" : "assigned"
    
    "RoleDO" ||--o{ "RoleMenu" : "has"
    "RoleMenu" }o--|| "MenuDO" : "references"
    
    "DeptDO" ||--o{ "DeptDO" : "parent-child tree"
    
    "AdminUserDO" }o--|| "TenantDO" : "belongs to"
    "TenantDO" ||--o{ "TenantPackageDO" : "subscribes to"
    
    "AdminUserDO" ||--o{ "OAuth2AccessTokenDO" : "owns"
    "OAuth2AccessTokenDO" }o--|| "OAuth2ClientDO" : "issued by"

    "AdminUserDO" {
        Long id
        String username
        String password
        Long deptId
        Long tenantId
        Integer status
    }
    
    "TenantDO" {
        Long id
        String name
        Long packageId
        Integer accountCount
        LocalDateTime expireTime
    }
```

**Key Code Entities**:
- `AdminUserDO`: Represents a system administrator [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/user/AdminUserDO.java]().
- `TenantDO`: Represents a tenant in the multi-tenancy system [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/tenant/TenantDO.java]().
- `OAuth2AccessTokenDO`: Represents an active session token [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/oauth2/OAuth2AccessTokenDO.java]().

**Sources**: [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/user/AdminUserDO.java](), [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/tenant/TenantDO.java](), [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/oauth2/OAuth2AccessTokenDO.java]().

---

## Authentication and Authorization

The system module provides a complete OAuth 2.0 implementation. It supports multiple grant types including `password`, `authorization_code`, `client_credentials`, and `refresh_token` [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/oauth2/OAuth2OpenController.java:84-106]().

Tokens are managed by `OAuth2TokenService`, which handles creation, validation, and removal [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImpl.java:45-160](). Access tokens are cached in Redis via `OAuth2AccessTokenRedisDAO` for high-performance validation [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImpl.java:104-128]().

For details, see [Authentication and Authorization](#4.1).

**Sources**: [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImpl.java](), [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/oauth2/OAuth2OpenController.java]().

---

## User and Department Management

The `AdminUserService` handles the lifecycle of system users, including creation, status updates, and password management [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserServiceImpl.java:62-200](). It integrates with `TenantService` to enforce account limits per tenant [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserServiceImpl.java:101-106]().

Department hierarchy and post assignments are managed through `DeptService` and `PostService` respectively, which are injected into the user service to maintain relational integrity [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserServiceImpl.java:72-75]().

For details, see [User and Department Management](#4.2).

**Sources**: [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/user/AdminUserServiceImpl.java](), [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/user/UserController.java]().

---

## Multi-Tenancy Management

The system supports multi-tenancy isolation. `TenantService` manages tenant lifecycle, including the creation of a tenant's initial administrator and default roles based on a `TenantPackageDO` [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantServiceImpl.java:100-121]().

Tenants can be identified by name or website domain [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/TenantController.java:44-76](). The `TenantPackageService` controls the menu permissions available to different tenants [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantPackageServiceImpl.java:54-67]().

**Sources**: [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/service/tenant/TenantServiceImpl.java](), [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/tenant/TenantController.java]().

---

## Social Authentication Integration

The system integrates with third-party login providers (WeChat, DingTalk, etc.) using the JustAuth library. This allows users to bind their system accounts to social identities.

For details, see [Social Authentication Integration](#4.3).

---

## Error Code System

The module defines a comprehensive set of error codes in `ErrorCodeConstants` [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/enums/ErrorCodeConstants.java](). These codes follow a standardized format to ensure consistent error reporting across the entire platform.

For details, see [Error Code System](#4.4).

---

## Notification and Messaging Services

This sub-module handles the delivery of SMS, email, and internal notifications. It supports template management and asynchronous delivery to ensure system responsiveness.

For details, see [Notification and Messaging Services](#4.5).

---

## Key Maintenance Jobs

The system includes automated maintenance tasks, such as the `TokenCleanJob`, which physically removes expired access and refresh tokens from the database every 14 days to prevent table bloat [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/job/token/TokenCleanJob.java:18-41]().

**Sources**: [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/job/token/TokenCleanJob.java]().

---

