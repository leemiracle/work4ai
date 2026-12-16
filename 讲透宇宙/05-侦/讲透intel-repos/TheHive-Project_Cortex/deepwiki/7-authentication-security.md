<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 7 Authentication & Security · fetched 2026-11-19 -->

# Authentication & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/org/thp/cortex/controllers/AuthenticationCtrl.scala](app/org/thp/cortex/controllers/AuthenticationCtrl.scala)
- [app/org/thp/cortex/controllers/StatusCtrl.scala](app/org/thp/cortex/controllers/StatusCtrl.scala)
- [app/org/thp/cortex/controllers/UserCtrl.scala](app/org/thp/cortex/controllers/UserCtrl.scala)
- [app/org/thp/cortex/models/Migration.scala](app/org/thp/cortex/models/Migration.scala)
- [app/org/thp/cortex/models/package.scala](app/org/thp/cortex/models/package.scala)
- [app/org/thp/cortex/services/AccessLogFilter.scala](app/org/thp/cortex/services/AccessLogFilter.scala)
- [app/org/thp/cortex/services/CustomWSAPI.scala](app/org/thp/cortex/services/CustomWSAPI.scala)
- [app/org/thp/cortex/services/UserSrv.scala](app/org/thp/cortex/services/UserSrv.scala)
- [app/org/thp/cortex/services/mappers/GroupUserMapper.scala](app/org/thp/cortex/services/mappers/GroupUserMapper.scala)
- [app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala](app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala)
- [app/org/thp/cortex/services/mappers/SimpleUserMapper.scala](app/org/thp/cortex/services/mappers/SimpleUserMapper.scala)
- [app/org/thp/cortex/services/mappers/UserMapper.scala](app/org/thp/cortex/services/mappers/UserMapper.scala)
- [app/org/thp/cortex/util/docker/DockerClient.scala](app/org/thp/cortex/util/docker/DockerClient.scala)
- [app/org/thp/cortex/util/docker/DockerLogsStringBuilder.scala](app/org/thp/cortex/util/docker/DockerLogsStringBuilder.scala)
- [conf/application.sample](conf/application.sample)

</details>



This page describes Cortex's comprehensive authentication and authorization system, including the five supported authentication methods, role-based access control, multi-tenant security model, and user management capabilities.

For information about API endpoint authentication and usage, see [API Reference](#8). For organization management, see [Organizations & Multi-tenancy](#4.5).

---

## Overview of Authentication Architecture

Cortex implements a flexible authentication system supporting multiple providers and a hierarchical role-based authorization model. The system is designed for multi-tenant environments with complete organization-level isolation.

**Authentication Flow**

```mermaid
graph TB
    subgraph "Client Layer"
        WebUI["Web UI"]
        APIClient["API Client"]
        TheHive["TheHive Integration"]
    end
    
    subgraph "Authentication Layer"
        AuthCtrl["AuthenticationCtrl<br/>/api/login<br/>/api/ssoLogin"]
        AuthSrv["AuthSrv<br/>elastic4play"]
        MultiAuthSrv["MultiAuthSrv<br/>combines providers"]
    end
    
    subgraph "Authentication Providers"
        LocalAuth["LocalAuthSrv<br/>password in ES"]
        LDAPAuth["LdapAuthProvider<br/>LDAP bind"]
        ADAuth["AdAuthProvider<br/>Active Directory"]
        OAuth2Auth["OAuth2Provider<br/>OAuth2/OIDC"]
        APIKeyAuth["KeyAuthSrv<br/>API key validation"]
    end
    
    subgraph "User Mapping (SSO)"
        UserMapper["UserMapper interface"]
        SimpleMapper["SimpleUserMapper"]
        GroupMapper["GroupUserMapper"]
    end
    
    subgraph "Authorization Layer"
        UserSrv["UserSrv<br/>getFromId/getFromUser"]
        Authenticated["Authenticated<br/>controller helper"]
        AuthContext["AuthContext<br/>userId, roles, requestId"]
    end
    
    subgraph "Data Layer"
        UserModel["User model<br/>Elasticsearch"]
        OrgModel["Organization model<br/>Elasticsearch"]
    end
    
    WebUI --> AuthCtrl
    APIClient --> APIKeyAuth
    TheHive --> APIKeyAuth
    
    AuthCtrl --> AuthSrv
    AuthSrv --> MultiAuthSrv
    
    MultiAuthSrv --> LocalAuth
    MultiAuthSrv --> LDAPAuth
    MultiAuthSrv --> ADAuth
    MultiAuthSrv --> OAuth2Auth
    
    OAuth2Auth --> UserMapper
    UserMapper --> SimpleMapper
    UserMapper --> GroupMapper
    
    LocalAuth --> UserSrv
    LDAPAuth --> UserSrv
    ADAuth --> UserSrv
    OAuth2Auth --> UserSrv
    APIKeyAuth --> UserSrv
    
    UserSrv --> AuthContext
    Authenticated --> AuthContext
    
    UserSrv --> UserModel
    UserSrv --> OrgModel
    
    AuthContext --> Authenticated
```

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:1-67](), [app/org/thp/cortex/services/UserSrv.scala:1-170](), [app/org/thp/cortex/services/mappers/UserMapper.scala:1-17]()

---

## Authentication Methods

Cortex supports five authentication methods that can be used individually or in combination. The `auth.provider` configuration parameter accepts an array, allowing authentication to fall through multiple providers during migration scenarios.

### Configuration Structure

```mermaid
graph LR
    subgraph "application.conf"
        AuthBlock["auth { }"]
        Provider["provider = [local, ldap, ad, oauth2]"]
        LocalBlock["No config needed"]
        LDAPBlock["ldap { serverName, bindDN, bindPW, baseDN, filter }"]
        ADBlock["ad { domainFQDN, domainName, useSSL }"]
        OAuth2Block["oauth2 { clientId, clientSecret, authorizationUrl, tokenUrl, userUrl }"]
        SSOBlock["sso { autocreate, autoupdate, mapper, attributes }"]
    end
    
    AuthBlock --> Provider
    Provider --> LocalBlock
    Provider --> LDAPBlock
    Provider --> ADBlock
    Provider --> OAuth2Block
    OAuth2Block --> SSOBlock
```

**Sources:** [conf/application.sample:58-171]()

### Local Authentication

Local authentication stores user credentials directly in Elasticsearch. Passwords are hashed and stored within the user entity.

| Feature | Implementation |
|---------|----------------|
| Storage | Elasticsearch user document |
| Password Hashing | Handled by `AuthSrv` |
| Provider Name | `services.LocalAuthSrv` |
| Configuration | None required (default) |

**Configuration:**
```
auth {
  provider = [local]
}
```

**Password Management Endpoints:**
- `POST /api/user/:userId/password/set` - Admin sets user password
- `POST /api/user/:userId/password/change` - User changes own password with current password verification

**Sources:** [conf/application.sample:58-70](), [app/org/thp/cortex/controllers/UserCtrl.scala:130-159]()

---

### LDAP Authentication

LDAP authentication binds to an LDAP directory server to validate credentials.

| Parameter | Purpose | Required |
|-----------|---------|----------|
| `serverName` | LDAP server address (host:port) | Yes |
| `serverNames` | Multiple LDAP servers (failover) | Alternative to `serverName` |
| `bindDN` | Service account DN for binding | Yes |
| `bindPW` | Service account password | Yes |
| `baseDN` | Base DN to search users | Yes |
| `filter` | LDAP filter with `{0}` placeholder for username | Yes |
| `useSSL` | Enable LDAPS | No |

**Configuration Example:**
```
auth {
  provider = [ldap]
  
  ldap {
    serverName = "ldap.example.com:389"
    bindDN = "cn=cortex,ou=services,dc=example,dc=com"
    bindPW = "password"
    baseDN = "ou=users,dc=example,dc=com"
    filter = "(cn={0})"
    useSSL = true
  }
}
```

**Authentication Flow:**
1. User submits username/password to `/api/login`
2. `LdapAuthProvider` searches for user in LDAP using `filter`
3. If found, attempts bind with user's DN and provided password
4. On success, creates/updates user in Cortex database
5. Returns `AuthContext` with user roles from database

**Sources:** [conf/application.sample:87-110]()

---

### Active Directory Authentication

Active Directory authentication is similar to LDAP but optimized for Windows AD environments.

| Parameter | Purpose | Required |
|-----------|---------|----------|
| `domainFQDN` | Full domain name (e.g., `mydomain.local`) | Yes or `serverNames` |
| `serverNames` | Explicit domain controller hosts | Alternative to `domainFQDN` |
| `domainName` | Short domain name (e.g., `MYDOMAIN`) | Yes |
| `useSSL` | Enable LDAPS | No |

**Configuration Example:**
```
auth {
  provider = [ad]
  
  ad {
    domainFQDN = "corp.example.com"
    domainName = "CORP"
    useSSL = true
  }
}
```

**Sources:** [conf/application.sample:71-85]()

---

### OAuth2/SSO Authentication

OAuth2/OIDC authentication delegates authentication to external identity providers and maps user attributes to Cortex users.

**OAuth2 Configuration Parameters:**

| Parameter | Purpose |
|-----------|---------|
| `clientId` | OAuth2 application client ID |
| `clientSecret` | OAuth2 application secret |
| `redirectUri` | Callback URL (e.g., `https://cortex.example.com/api/ssoLogin`) |
| `responseType` | OAuth2 response type (usually `code`) |
| `grantType` | OAuth2 grant type (usually `authorization_code`) |
| `authorizationUrl` | Authorization endpoint |
| `tokenUrl` | Token exchange endpoint |
| `userUrl` | User info endpoint |
| `scope` | OAuth2 scopes (e.g., `openid profile`) |

**SSO Configuration Parameters:**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `autocreate` | Auto-create user on first SSO login | `false` |
| `autoupdate` | Update user profile/roles on each login | `false` |
| `autologin` | Automatically redirect to SSO login | `false` |
| `mapper` | User mapper type: `simple` or `group` | `simple` |
| `defaultRoles` | Fallback roles if mapping fails | `[]` |
| `defaultOrganization` | Fallback organization | Required |

**Configuration Example:**
```
auth {
  provider = [oauth2]
  
  oauth2 {
    clientId = "cortex-client-id"
    clientSecret = "secret"
    redirectUri = "https://cortex.example.com/api/ssoLogin"
    responseType = "code"
    grantType = "authorization_code"
    authorizationUrl = "https://auth.example.com/oauth/authorize"
    tokenUrl = "https://auth.example.com/oauth/token"
    userUrl = "https://auth.example.com/api/user"
    scope = "openid profile email"
  }
  
  sso {
    autocreate = true
    autoupdate = true
    autologin = false
    mapper = "group"
    defaultOrganization = "demo"
  }
}
```

**Authentication Flow:**
1. User accesses `/api/ssoLogin` (or auto-redirected if `autologin = true`)
2. Redirected to authorization URL
3. After user consent, callback to `redirectUri` with authorization code
4. Exchange code for access token at `tokenUrl`
5. Fetch user info from `userUrl` using access token
6. Map user attributes to Cortex user via `UserMapper`
7. Create user if `autocreate = true`, update if `autoupdate = true`
8. Establish session and redirect to UI

**Sources:** [conf/application.sample:112-171](), [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:42-60]()

---

### API Key Authentication

API keys provide programmatic access without sessions. Each user can have one API key at a time.

**API Key Management Endpoints:**

| Endpoint | Method | Role Required | Description |
|----------|--------|---------------|-------------|
| `/api/user/:userId/key` | GET | Self, orgAdmin, superAdmin | Retrieve user's API key |
| `/api/user/:userId/key/renew` | POST | Self, orgAdmin, superAdmin | Generate new API key |
| `/api/user/:userId/key` | DELETE | orgAdmin, superAdmin | Remove API key |
| `/api/user/:userId/key` | POST | orgAdmin, superAdmin | Set specific API key |

**Usage:**
```bash
# Using API key in header
curl -H "Authorization: Bearer <api-key>" https://cortex.example.com/api/job

# Using API key in query parameter
curl "https://cortex.example.com/api/job?api_key=<api-key>"
```

**Key Properties:**
- Keys are stored in Elasticsearch user document
- One key per user (renewing invalidates previous key)
- Keys do not expire
- Subject to same role/organization restrictions as session-based auth

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:222-257]()

---

## SSO User Mapping

When using OAuth2/SSO authentication, Cortex must map attributes from the identity provider to local user fields. Two mapper implementations are provided.

### Mapper Selection

```mermaid
graph TD
    SSOLogin["SSO Login Flow"]
    UserInfo["Fetch User Info<br/>from userUrl"]
    MapperSelect{"auth.sso.mapper"}
    
    SimpleMapper["SimpleUserMapper<br/>Direct attribute mapping"]
    GroupMapper["GroupUserMapper<br/>Group-based role mapping"]
    
    SimpleAttrs["Extract attributes:<br/>login, name, roles, organization"]
    GroupFlow["Extract groups<br/>from user info or groups endpoint"]
    GroupMapping["Map groups to roles<br/>using mappings config"]
    
    CreateUser["Create/Update User<br/>UserSrv.create"]
    
    SSOLogin --> UserInfo
    UserInfo --> MapperSelect
    
    MapperSelect -->|"simple"| SimpleMapper
    MapperSelect -->|"group"| GroupMapper
    
    SimpleMapper --> SimpleAttrs
    GroupMapper --> GroupFlow
    GroupFlow --> GroupMapping
    
    SimpleAttrs --> CreateUser
    GroupMapping --> CreateUser
```

**Sources:** [app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala:1-31]()

---

### Simple Mapper

The simple mapper directly extracts user attributes from the user info JSON response.

**Configuration:**
```
auth.sso {
  mapper = "simple"
  attributes {
    login = "email"           # JSON path to login/username
    name = "displayName"      # JSON path to full name
    roles = "cortexRoles"     # JSON path to roles array (optional)
    organization = "org"      # JSON path to organization (optional)
  }
  defaultRoles = ["read", "analyze"]
  defaultOrganization = "demo"
}
```

**Attribute Mapping Logic:**

| Cortex Field | Source | Fallback |
|--------------|--------|----------|
| `login` | `attributes.login` path in user info | Error if missing |
| `name` | `attributes.name` path in user info | Error if missing |
| `roles` | `attributes.roles` path in user info | `defaultRoles` |
| `organization` | `attributes.organization` path in user info | `defaultOrganization` |

**Implementation:** [app/org/thp/cortex/services/mappers/SimpleUserMapper.scala:36-50]()

**Example User Info JSON:**
```json
{
  "email": "john.doe@example.com",
  "displayName": "John Doe",
  "cortexRoles": ["analyze"],
  "org": "security-team"
}
```

**Sources:** [app/org/thp/cortex/services/mappers/SimpleUserMapper.scala:1-52](), [conf/application.sample:161-169]()

---

### Group Mapper

The group mapper fetches user groups and maps them to Cortex roles using a configuration-defined mapping table.

**Configuration:**
```
auth.sso {
  mapper = "group"
  attributes {
    login = "email"
    name = "displayName"
    groups = "groups"         # JSON path to groups array
    organization = "org"      # Optional
  }
  defaultRoles = ["read"]
  defaultOrganization = "demo"
  
  groups {
    # Optional: separate endpoint to fetch groups
    url = "https://auth.example.com/api/user/groups"
    
    # Group to role mappings
    mappings {
      "Cortex Admins" = ["orgAdmin", "analyze", "read"]
      "Security Analysts" = ["analyze", "read"]
      "Viewers" = ["read"]
    }
  }
}
```

**Group Extraction Flow:**

```mermaid
graph TD
    UserInfo["User Info Response"]
    GroupsURLCheck{"groups.url<br/>configured?"}
    
    ExtractFromUser["Extract groups from<br/>attributes.groups path<br/>in user info"]
    FetchGroups["Fetch groups from<br/>groups.url endpoint"]
    
    ParseGroups["Parse groups<br/>Supports: JSON array, string, bracketed string"]
    MapGroups["Map groups to roles<br/>using groups.mappings"]
    
    CheckRoles{"Any roles<br/>mapped?"}
    UseDefault["Use defaultRoles"]
    UseMapping["Use mapped roles"]
    
    BuildFields["Build Fields object<br/>login, name, roles, organization"]
    
    UserInfo --> GroupsURLCheck
    
    GroupsURLCheck -->|"No"| ExtractFromUser
    GroupsURLCheck -->|"Yes"| FetchGroups
    
    ExtractFromUser --> ParseGroups
    FetchGroups --> ParseGroups
    
    ParseGroups --> MapGroups
    MapGroups --> CheckRoles
    
    CheckRoles -->|"No"| UseDefault
    CheckRoles -->|"Yes"| UseMapping
    
    UseDefault --> BuildFields
    UseMapping --> BuildFields
```

**Sources:** [app/org/thp/cortex/services/mappers/GroupUserMapper.scala:1-125]()

**Group Parsing:**

The group mapper handles multiple group format variations from identity providers:

1. **JSON Array:** `["Group1", "Group2"]`
2. **String:** `"Group1"` (single group)
3. **Bracketed String:** `"['Group 1', Group2, 'Group_3']"` (parsed using custom parser)

Implementation: [app/org/thp/cortex/services/mappers/GroupUserMapper.scala:46-97]()

**Role Merging:**

If a user belongs to multiple groups, all mapped roles are merged:
- User in "Cortex Admins" → `["orgAdmin", "analyze", "read"]`
- User also in "Security Analysts" → Final roles: `["orgAdmin", "analyze", "read"]` (deduplicated)

**Sources:** [app/org/thp/cortex/services/mappers/GroupUserMapper.scala:99-123](), [conf/application.sample:141-159]()

---

## Authorization & Role-Based Access Control

Cortex implements a hierarchical role system with four distinct roles and organization-scoped permissions.

### Role Hierarchy

```mermaid
graph TD
    SuperAdmin["superAdmin<br/>Full system access"]
    OrgAdmin["orgAdmin<br/>Organization management"]
    Analyze["analyze<br/>Run jobs, manage workers"]
    Read["read<br/>View jobs and reports"]
    
    SuperAdmin -->|"implies"| OrgAdmin
    OrgAdmin -->|"implies"| Analyze
    Analyze -->|"implies"| Read
    
    SuperAdmin -.->|"only role in"| CortexOrg["cortex organization"]
    OrgAdmin -.->|"manages"| OtherOrgs["other organizations"]
```

**Sources:** [app/org/thp/cortex/models/Roles.scala]() (referenced in code)

### Role Capabilities

| Role | Capabilities | Code Reference |
|------|-------------|----------------|
| **superAdmin** | - Access all organizations<br/>- Create/delete organizations<br/>- Manage all users<br/>- Global system configuration<br/>- Must be in "cortex" organization | [app/org/thp/cortex/controllers/UserCtrl.scala:38-53]() |
| **orgAdmin** | - Manage users in own organization<br/>- Enable/configure workers<br/>- View all jobs in organization<br/>- Cannot grant superAdmin role | [app/org/thp/cortex/controllers/UserCtrl.scala:92-105]() |
| **analyze** | - Submit jobs<br/>- View jobs they created<br/>- Manage own API key<br/>- View worker catalog | [app/org/thp/cortex/controllers/UserCtrl.scala:56-66]() |
| **read** | - View jobs (limited by organization)<br/>- View reports<br/>- Read-only access to UI | [app/org/thp/cortex/controllers/StatusCtrl.scala:60]() |

---

### Role Enforcement in Controllers

Controllers use the `Authenticated` helper to enforce role requirements on endpoints.

**Authorization Check Pattern:**

```mermaid
graph LR
    Request["HTTP Request"]
    Authenticated["Authenticated.apply<br/>with required roles"]
    ExtractAuth["Extract AuthContext<br/>from session or API key"]
    CheckRole{"User has<br/>required role?"}
    CheckOrg{"Organization<br/>check passes?"}
    Execute["Execute controller action"]
    Error["Return 403 Forbidden"]
    
    Request --> Authenticated
    Authenticated --> ExtractAuth
    ExtractAuth --> CheckRole
    
    CheckRole -->|"No"| Error
    CheckRole -->|"Yes"| CheckOrg
    
    CheckOrg -->|"No"| Error
    CheckOrg -->|"Yes"| Execute
```

**Example: User Creation Endpoint**

[app/org/thp/cortex/controllers/UserCtrl.scala:38-53]()

```scala
def create: Action[Fields] = 
  authenticated(Roles.orgAdmin, Roles.superAdmin).async(fieldsBodyParser) { 
    implicit request =>
      // Only orgAdmin or superAdmin can create users
      // Additional checks:
      // 1. Organization must be Active
      // 2. orgAdmin can only create in their own org
      // 3. orgAdmin cannot grant superAdmin role
      // 4. superAdmin can create in any org
  }
```

**Example: User Viewing Endpoint**

[app/org/thp/cortex/controllers/UserCtrl.scala:56-66]()

```scala
def get(userId: String): Action[AnyContent] = 
  authenticated(Roles.read, Roles.superAdmin).async { implicit request =>
    // Users with 'read' role can view users in their org
    // superAdmin can view users in any org
    val isSuperAdmin = request.authContext.roles.contains(Roles.superAdmin)
    // ... organization check
  }
```

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:38-66]()

---

### AuthContext Structure

Every authenticated request carries an `AuthContext` containing user identity and permissions.

**AuthContext Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `userId` | String | Unique user ID |
| `userName` | String | Display name |
| `requestId` | String | Unique request tracking ID |
| `roles` | Seq[Role] | User's assigned roles |
| `authMethod` | String | Authentication method used (local, ldap, key, etc.) |

**Implementation:** [app/org/thp/cortex/services/UserSrv.scala:70-96]()

```scala
private case class AuthContextImpl(
  userId: String, 
  userName: String, 
  requestId: String, 
  roles: Seq[Role], 
  authMethod: String
) extends AuthContext
```

**Sources:** [app/org/thp/cortex/services/UserSrv.scala:70-91]()

---

## User Management

### User Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Creation
    Creation --> Active: User created with status=Ok
    Creation --> Locked: User created with status=Locked
    
    Active --> Locked: Admin locks user
    Locked --> Active: Admin unlocks user
    
    Active --> PasswordSet: setPassword() called
    PasswordSet --> Active
    
    Active --> KeyRenewed: renewKey() called
    KeyRenewed --> Active
    
    Active --> Updated: update() called
    Updated --> Active
    
    Active --> Deleted: delete() called
    Deleted --> [*]
    
    Locked --> Deleted: delete() called
    Deleted --> [*]
```

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:38-257](), [app/org/thp/cortex/services/UserSrv.scala:107-143]()

---

### User Creation

**Endpoint:** `POST /api/user`

**Required Roles:** `orgAdmin`, `superAdmin`

**Authorization Rules:**

1. **Organization Admin:**
   - Can create users only in their own organization
   - Cannot assign `superAdmin` role
   - Target organization must be Active

2. **Super Admin:**
   - Can create users in any organization
   - Can assign any role
   - Special rule: Only superAdmin can create users in "cortex" organization

**Request Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `login` | Yes | Unique username (lowercase) |
| `name` | Yes | Display name |
| `organization` | No | Organization ID (defaults to creator's org) |
| `roles` | No | Array of role names |
| `status` | No | `Ok` or `Locked` (default: `Ok`) |
| `password` | No | Initial password |

**Implementation Details:**

[app/org/thp/cortex/controllers/UserCtrl.scala:38-53]()

```scala
def create: Action[Fields] = authenticated(Roles.orgAdmin, Roles.superAdmin).async(fieldsBodyParser) { 
  implicit request =>
    for {
      userOrganizationId <- userSrv.getOrganizationId(request.userId)
      organizationId = request.body.getString("organization").getOrElse(userOrganizationId)
      organization <- organizationSrv.get(organizationId)
      // Validation checks
      if organization.status() == OrganizationStatus.Active &&
        (request.roles.contains(Roles.superAdmin) ||
          (userOrganizationId == organizationId &&
            !request.body.getStrings("roles").contains(Roles.superAdmin.name)))
      user <- userSrv.create(request.body.set("organization", organizationId))
    } yield renderer.toOutput(CREATED, user)
}
```

**Password Handling:**

If `password` field is provided during creation:
1. User is created without the password field [app/org/thp/cortex/services/UserSrv.scala:107-114]()
2. Password is set separately via `authSrv.setPassword()`
3. Password is hashed and stored

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:38-53](), [app/org/thp/cortex/services/UserSrv.scala:107-114]()

---

### User Update

**Endpoint:** `PUT /api/user/:userId`

**Required Roles:** Depends on scope

**Authorization Matrix:**

| Operation | Self | orgAdmin | superAdmin |
|-----------|------|----------|------------|
| Update own profile (name, preferences) | ✓ | ✓ | ✓ |
| Change own password | ✓ (via changePassword) | ✗ | ✗ |
| Update other user in same org | ✗ | ✓ | ✓ |
| Change organization | ✗ | ✗ | ✓ |
| Change roles | ✗ | ✓* | ✓ |
| Change status | ✗ | ✓* | ✓ |

*orgAdmin cannot grant `superAdmin` role or move users between organizations

**Validation Rules:**

[app/org/thp/cortex/controllers/UserCtrl.scala:69-127]()

1. **Super Admin Checks:**
   - Target organization must be Active
   - Users in "cortex" org must have only `superAdmin` role
   - Non-cortex orgs cannot have `superAdmin` users
   - Cannot modify own status

2. **Org Admin Checks:**
   - Can only modify users in same organization
   - Cannot grant `superAdmin` role
   - Cannot change user's organization

3. **User Checks (self-update):**
   - Cannot change own organization
   - Cannot change own roles
   - Cannot change own status

4. **Authentication Checks:**
   - Password must be changed via dedicated endpoints
   - API key must be managed via dedicated endpoints

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:69-127]()

---

### Password Management

**Set Password (Admin):**

**Endpoint:** `POST /api/user/:userId/password/set`

**Required Roles:** `orgAdmin` (same org), `superAdmin`

**Request Body:**
```json
{
  "password": "newSecurePassword123"
}
```

[app/org/thp/cortex/controllers/UserCtrl.scala:130-144]()

---

**Change Password (Self):**

**Endpoint:** `POST /api/user/:userId/password/change`

**Required Roles:** Self only

**Request Body:**
```json
{
  "currentPassword": "oldPassword123",
  "password": "newPassword456"
}
```

**Validation:**
- Must be changing own password (`userId == request.userId`)
- Current password must be verified
- Implemented in [app/org/thp/cortex/controllers/UserCtrl.scala:147-159]()

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:130-159]()

---

### API Key Management

**API Key Operations:**

| Endpoint | Method | Purpose | Roles |
|----------|--------|---------|-------|
| `/api/user/:userId/key` | GET | Retrieve API key | Self, orgAdmin, superAdmin |
| `/api/user/:userId/key/renew` | POST | Generate new key | Self, orgAdmin, superAdmin |
| `/api/user/:userId/key` | POST | Set specific key | orgAdmin, superAdmin |
| `/api/user/:userId/key` | DELETE | Remove key | orgAdmin, superAdmin |

**Get API Key:**

[app/org/thp/cortex/controllers/UserCtrl.scala:222-229]()

```scala
def getKey(userId: String): Action[AnyContent] = authenticated().async { 
  implicit request =>
    for {
      _ <- checkUserOrganization(userId)  // Same org or superAdmin
      _ <- if (userId == request.userId || 
               request.roles.contains(Roles.orgAdmin) || 
               request.roles.contains(Roles.superAdmin)) 
           Future.successful(())
           else Future.failed(AuthorizationError(...))
      key <- authSrv.getKey(userId)
    } yield Ok(key)
}
```

**Renew API Key:**

[app/org/thp/cortex/controllers/UserCtrl.scala:240-247]()

- Generates new random API key
- Invalidates previous key
- Returns new key in response

**Set API Key:**

[app/org/thp/cortex/controllers/UserCtrl.scala:250-256]()

- Admin can set specific API key value
- Useful for migrations or known key values

**Organization Check:**

[app/org/thp/cortex/controllers/UserCtrl.scala:211-220]()

```scala
private def checkUserOrganization(userId: String)(implicit authContext: AuthContext): Future[Unit] =
  if (authContext.roles.contains(Roles.superAdmin)) Future.successful(())
  else
    for {
      userOrganization1 <- userSrv.getOrganizationId(authContext.userId)
      userOrganization2 <- userSrv.getOrganizationId(userId)
      if userOrganization1 == userOrganization2
    } yield ()
```

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:211-257]()

---

### User Deletion

**Endpoint:** `DELETE /api/user/:userId`

**Required Roles:** `orgAdmin` (same org), `superAdmin`

**Business Rules:**

1. Must be in same organization (or be superAdmin)
2. Cannot delete self
3. Soft delete: sets user status to inactive

[app/org/thp/cortex/controllers/UserCtrl.scala:162-172]()

```scala
def delete(userId: String): Action[AnyContent] = 
  authenticated(Roles.orgAdmin, Roles.superAdmin).async { implicit request =>
    for {
      targetOrganization <- userSrv.getOrganizationId(userId)
      userOrganization <- userSrv.getOrganizationId(request.userId)
      _ <- if (targetOrganization == userOrganization || isSuperAdmin) 
           Future.successful(())
           else Future.failed(NotFoundError(s"user $userId not found"))
      _ <- if (userId != request.userId) Future.successful(()) 
           else Future.failed(BadRequestError("You cannot disable your own account"))
      _ <- userSrv.delete(userId)
    } yield NoContent
}
```

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:162-172]()

---

## Multi-Tenancy & Organization Security

Cortex implements complete organization-level isolation for all resources.

### Organization-Based Isolation

```mermaid
graph TB
    subgraph "Organization: security-team"
        Users1["Users<br/>alice, bob"]
        Workers1["Workers<br/>VirusTotal, AbuseIPDB"]
        Jobs1["Jobs<br/>Job-001, Job-002"]
        Config1["Configurations<br/>API keys, settings"]
    end
    
    subgraph "Organization: incident-response"
        Users2["Users<br/>charlie, diana"]
        Workers2["Workers<br/>VirusTotal, MISP"]
        Jobs2["Jobs<br/>Job-100, Job-101"]
        Config2["Configurations<br/>Different API keys"]
    end
    
    subgraph "Organization: cortex (Special)"
        SuperAdmins["superAdmin users only"]
        GlobalAccess["Access to all organizations"]
        SystemConfig["System-wide configuration"]
    end
    
    Users1 -.->|"isolated from"| Users2
    Workers1 -.->|"isolated from"| Workers2
    Jobs1 -.->|"isolated from"| Jobs2
    Config1 -.->|"isolated from"| Config2
    
    SuperAdmins -->|"can access"| Users1
    SuperAdmins -->|"can access"| Users2
```

**Sources:** Derived from architecture diagrams and [app/org/thp/cortex/models/Migration.scala:24-29]()

---

### The "cortex" Organization

The "cortex" organization is a special reserved organization with unique constraints.

**Special Properties:**

| Property | Constraint | Enforcement |
|----------|-----------|-------------|
| Name | Must be "cortex" | Reserved during migration [app/org/thp/cortex/models/Migration.scala:27]() |
| Users | Only `superAdmin` role allowed | [app/org/thp/cortex/controllers/UserCtrl.scala:80-83]() |
| Creation | Auto-created on first run | [app/org/thp/cortex/models/Migration.scala:24-29]() |
| Purpose | Container for system administrators | - |

**Validation Rules:**

[app/org/thp/cortex/controllers/UserCtrl.scala:79-84]()

```scala
// During user update, check roles and organization
fields.getStrings("roles").map(_.flatMap(Roles.withName)).fold(Future.successful(())) {
  case roles if userOrganizationId == "cortex" && roles == Seq(Roles.superAdmin) => 
    Future.successful(())
  case roles if userOrganizationId != "cortex" && !roles.contains(Roles.superAdmin) => 
    Future.successful(())
  case _ if userOrganizationId == "cortex" => 
    Future.failed(BadRequestError("The organization \"cortex\" can contain only superadmin users"))
  case _ => 
    Future.failed(BadRequestError("The organization \"cortex\" alone can contain superadmin users"))
}
```

**Migration Setup:**

The "cortex" organization is automatically created during database initialization:

[app/org/thp/cortex/models/Migration.scala:24-29]()

```scala
def endMigration(version: Int): Future[Unit] =
  userSrv.inInitAuthContext { implicit authContext =>
    organizationSrv
      .create(Fields(Json.obj(
        "name" -> "cortex", 
        "description" -> "Default organization", 
        "status" -> "Active"
      )))
      .transform(_ => Success(())) // ignore errors (already exist)
  }
```

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:79-84](), [app/org/thp/cortex/models/Migration.scala:24-29]()

---

### Organization-Scoped Queries

All database queries are scoped to the user's organization unless the user is a superAdmin.

**User Query Pattern:**

[app/org/thp/cortex/controllers/UserCtrl.scala:198-209]()

```scala
def findForOrganization(organizationId: String): Action[Fields] = 
  authenticated(Roles.orgAdmin, Roles.superAdmin).async(fieldsBodyParser) { 
    implicit request =>
      val isSuperAdmin = request.roles.contains(Roles.superAdmin)
      val query = request.body.getValue("query").fold[QueryDef](QueryDSL.any)(_.as[QueryDef])
      val (users, total) =
        if (isSuperAdmin) 
          userSrv.findForOrganization(organizationId, query, range, sort)
        else 
          userSrv.findForUser(request.userId, 
                              and("organization" ~= organizationId, query), 
                              range, sort)
      renderer.toOutput(OK, users, total)
  }
```

**UserSrv Implementation:**

[app/org/thp/cortex/services/UserSrv.scala:148-168]()

```scala
def findForOrganization(
  organizationId: String,
  queryDef: QueryDef,
  range: Option[String],
  sortBy: Seq[String]
): (Source[User, NotUsed], Future[Long]) = {
  import org.elastic4play.services.QueryDSL._
  find(and("organization" ~= organizationId, queryDef), range, sortBy)
}

def findForUser(
  userId: String, 
  queryDef: QueryDef, 
  range: Option[String], 
  sortBy: Seq[String]
): (Source[User, NotUsed], Future[Long]) = {
  val users = for {
    user <- get(userId)
    organizationId = user.organization()
  } yield findForOrganization(organizationId, queryDef, range, sortBy)
  // ...
}
```

**Sources:** [app/org/thp/cortex/controllers/UserCtrl.scala:198-209](), [app/org/thp/cortex/services/UserSrv.scala:148-168]()

---

## Security Configuration

### Secret Key Configuration

The Play Framework secret key is used for cryptographic functions including session management.

**Configuration:**

```
play.http.secret.key = "***CHANGEME***"
```

**Requirements:**
- Must be changed from default in production
- Must be same across all instances in a cluster
- Used for signing session cookies
- Used for CSRF token generation

**Location:** [conf/application.sample:3-9]()

**Best Practices:**
- Generate with: `head -c 32 /dev/urandom | base64`
- Store in environment variable: `play.http.secret.key=${?APPLICATION_SECRET}`
- Rotate periodically (invalidates all sessions)

**Sources:** [conf/application.sample:3-9]()

---

### Session Management

**Session Configuration:**

Sessions are implemented using Play Framework's built-in session cookies.

**Session Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> Login: User authenticates
    Login --> SessionCreated: setSessingUser() called
    SessionCreated --> Active: Session cookie sent
    
    Active --> Authenticated: Each request
    Authenticated --> Active: Valid session
    
    Active --> Logout: User logs out
    Logout --> SessionDestroyed: withNewSession
    SessionDestroyed --> [*]
    
    Active --> Expired: Timeout or invalid
    Expired --> [*]
```

**Session Creation:**

[app/org/thp/cortex/controllers/AuthenticationCtrl.scala:38]()

```scala
def login: Action[Fields] = Action.async(fieldsBodyParser) { implicit request =>
  for {
    user <- request.body.getString("user")...
    password <- request.body.getString("password")...
    authContext <- authSrv.authenticate(user, password)
  } yield authenticated.setSessingUser(renderer.toOutput(OK, authContext), authContext)
}
```

**Session Termination:**

[app/org/thp/cortex/controllers/AuthenticationCtrl.scala:63-65]()

```scala
def logout: Action[AnyContent] = Action {
  Ok.withNewSession
}
```

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:29-65]()

---

### SSL/TLS Configuration

Cortex supports custom CA certificates and SSL configuration for external integrations.

**Custom CA Certificates:**

```
play.ws.ssl {
  trustManager = {
    stores = [
      { type = "PEM", path = "/path/to/cacert.crt" },
      { type = "JKS", path = "/path/to/truststore.jks" }
    ]
  }
}
```

**Legacy Configuration (Deprecated):**

[app/org/thp/cortex/services/CustomWSAPI.scala:37-48]()

```
play.cert = "/path/to/cacert.crt"
```

The `CustomWSAPI` class handles custom SSL configuration for HTTPS requests:

[app/org/thp/cortex/services/CustomWSAPI.scala:35-73]()

- Parses WS client configuration
- Adds custom trust stores
- Supports PEM and JKS formats
- Used for analyzer catalog downloads and SSO integrations

**Elasticsearch SSL:**

```
search {
  uri = "https://elasticsearch:9200"
  
  keyStore {
    path = "/path/to/keystore"
    type = "JKS"  # or PKCS12
    password = "keystore-password"
  }
  
  trustStore {
    path = "/path/to/trustStore"
    type = "JKS"  # or PKCS12
    password = "trustStore-password"
  }
}
```

**LDAP/AD SSL:**

```
auth.ldap {
  useSSL = true
  # ... other config
}

auth.ad {
  useSSL = true
  # ... other config
}
```

**Sources:** [conf/application.sample:38-48](), [conf/application.sample:84](), [conf/application.sample:109](), [app/org/thp/cortex/services/CustomWSAPI.scala:35-73]()

---

### HTTP Proxy Configuration

Cortex supports HTTP proxy for outbound connections (catalog downloads, SSO).

**Configuration:**

```
play.ws.proxy {
  host = "proxy.example.com"
  port = 3128
  protocol = "http"           # optional
  user = "proxyuser"          # optional
  password = "proxypass"      # optional
  ntlmDomain = "DOMAIN"       # optional (for NTLM auth)
  encoding = "UTF-8"          # optional
  nonProxyHosts = ["localhost", "*.internal.com"]  # optional
}
```

**Proxy Parsing:**

[app/org/thp/cortex/services/CustomWSAPI.scala:21-33]()

```scala
def parseProxyConfig(config: Configuration): Option[WSProxyServer] =
  config.getOptional[Configuration]("play.ws.proxy").map { proxyConfig =>
    DefaultWSProxyServer(
      proxyConfig.get[String]("host"),
      proxyConfig.get[Int]("port"),
      proxyConfig.getOptional[String]("protocol"),
      proxyConfig.getOptional[String]("user"),
      proxyConfig.getOptional[String]("password"),
      proxyConfig.getOptional[String]("ntlmDomain"),
      proxyConfig.getOptional[String]("encoding"),
      proxyConfig.getOptional[Seq[String]]("nonProxyHosts")
    )
  }
```

**Usage:**

The proxy is automatically applied to all WS (Web Service) HTTP requests:

[app/org/thp/cortex/services/CustomWSAPI.scala:101-104]()

```scala
override def url(url: String): WSRequest = {
  val req = ws.url(url)
  proxy.fold(req)(req.withProxyServer)
}
```

**Sources:** [conf/application.sample:216-220](), [app/org/thp/cortex/services/CustomWSAPI.scala:21-104]()

---

## Initial Setup & Bootstrap

### Initial Admin User

On first startup, Cortex allows creation of the initial user without authentication.

**Initial User Authorization:**

[app/org/thp/cortex/services/UserSrv.scala:93-97]()

```scala
override def getInitialUser(request: RequestHeader): Future[AuthContext] =
  dbIndex.getSize(userModel.modelName).map {
    case size if size > 0 => 
      throw AuthenticationError("Use of initial user is forbidden because users exist in database")
    case _ => 
      AuthContextImpl("init", "", Instance.getRequestId(request), Roles.roles, "init")
  }
```

**Flow:**

1. First request to Cortex with no users in database
2. Special `userId = "init"` with all roles
3. Used to create first superAdmin user in "cortex" organization
4. Once any user exists, initial user is disabled

**Implementation in UserCtrl:**

[app/org/thp/cortex/controllers/UserCtrl.scala:40]()

```scala
def create: Action[Fields] = authenticated(Roles.orgAdmin, Roles.superAdmin).async(fieldsBodyParser) { 
  implicit request =>
    for {
      userOrganizationId <- 
        if (request.userId == "init") Future.successful("cortex") 
        else userSrv.getOrganizationId(request.userId)
      // ... rest of user creation
    }
}
```

**Sources:** [app/org/thp/cortex/services/UserSrv.scala:93-97](), [app/org/thp/cortex/controllers/UserCtrl.scala:40-53]()

---

### Database Migration & Security Setup

Database migrations include security-related schema changes and organization setup.

**Migration System:**

[app/org/thp/cortex/models/Migration.scala:31-89]()

Key security migrations:

1. **DatabaseState(1)** - Added analyzer/worker type fields
2. **DatabaseState(2)** - Worker definition security metadata
3. **DatabaseState(3)** - Sequence ID changes
4. **Version 6** - Current model version [app/org/thp/cortex/models/package.scala:4]()

**Organization Creation:**

[app/org/thp/cortex/models/Migration.scala:24-29]()

After each migration, the "cortex" organization is created if it doesn't exist:

```scala
def endMigration(version: Int): Future[Unit] =
  userSrv.inInitAuthContext { implicit authContext =>
    organizationSrv
      .create(Fields(Json.obj(
        "name" -> "cortex", 
        "description" -> "Default organization", 
        "status" -> "Active"
      )))
      .transform(_ => Success(())) // ignore errors if already exists
  }
```

**Initial Auth Context:**

[app/org/thp/cortex/services/UserSrv.scala:99-105]()

```scala
override def inInitAuthContext[A](block: AuthContext => Future[A]): Future[A] = {
  val authContext = AuthContextImpl("init", "", Instance.getInternalId, Roles.roles, "init")
  eventSrv.publish(StreamActor.Initialize(authContext.requestId))
  block(authContext).andThen {
    case _ => eventSrv.publish(StreamActor.Commit(authContext.requestId))
  }
}
```

**Sources:** [app/org/thp/cortex/models/Migration.scala:18-90](), [app/org/thp/cortex/models/package.scala:1-5](), [app/org/thp/cortex/services/UserSrv.scala:99-105]()

---

## Security Best Practices

### Authentication Configuration

| Practice | Recommendation |
|----------|----------------|
| **Secret Key** | Change default, use 32+ random bytes, store in environment variable |
| **Multi-provider** | Use array notation to support migration: `provider = [local, ldap]` |
| **LDAP/AD** | Always use SSL (`useSSL = true`), use dedicated service account |
| **OAuth2** | Validate redirect URIs, use HTTPS for all endpoints |
| **SSO Autocreate** | Disable in production unless required, use group mapper for role control |

### User Management

| Practice | Recommendation |
|----------|----------------|
| **Passwords** | Enforce strong passwords (not in Cortex code - use external provider) |
| **API Keys** | Rotate periodically, one key per user (renewing invalidates old key) |
| **superAdmin** | Minimize number of superAdmin users, keep in "cortex" organization |
| **Account Lockout** | Use `status: Locked` for disabled accounts |
| **Organization Separation** | Create separate orgs for different teams/purposes |

### Network Security

| Practice | Recommendation |
|----------|----------------|
| **TLS** | Use HTTPS for all external access (reverse proxy) |
| **Elasticsearch** | Use authentication and TLS for ES connections |
| **Docker Registry** | Use private registry with authentication for worker images |
| **Proxy** | Configure proxy for outbound analyzer traffic if required |

**Sources:** [conf/application.sample:1-262]()

---

