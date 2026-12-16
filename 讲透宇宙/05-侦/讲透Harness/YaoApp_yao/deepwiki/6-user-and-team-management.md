<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 6 User and Team Management · fetched 2026-11-13 -->

# User and Team Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/robot/DESIGN.md](agent/robot/DESIGN.md)
- [agent/robot/TECHNICAL.md](agent/robot/TECHNICAL.md)
- [agent/robot/TODO.md](agent/robot/TODO.md)
- [agent/robot/executor/standard/agent.go](agent/robot/executor/standard/agent.go)
- [agent/robot/executor/standard/run.go](agent/robot/executor/standard/run.go)
- [agent/robot/executor/standard/runner.go](agent/robot/executor/standard/runner.go)
- [agent/robot/executor/standard/tasks_test.go](agent/robot/executor/standard/tasks_test.go)
- [agent/robot/executor/standard/validator.go](agent/robot/executor/standard/validator.go)
- [agent/robot/types/config.go](agent/robot/types/config.go)
- [agent/robot/types/enums.go](agent/robot/types/enums.go)
- [agent/robot/types/enums_test.go](agent/robot/types/enums_test.go)
- [agent/robot/types/errors.go](agent/robot/types/errors.go)
- [agent/robot/types/robot.go](agent/robot/types/robot.go)
- [agent/robot/types/robot_test.go](agent/robot/types/robot_test.go)
- [assert/asserter.go](assert/asserter.go)
- [assert/asserter_test.go](assert/asserter_test.go)
- [assert/helpers.go](assert/helpers.go)
- [openapi/oauth/providers/user/team.go](openapi/oauth/providers/user/team.go)
- [openapi/team/team.go](openapi/team/team.go)
- [openapi/tests/user/member_test.go](openapi/tests/user/member_test.go)
- [openapi/tests/user/team_config_robot_test.go](openapi/tests/user/team_config_robot_test.go)
- [openapi/tests/user/team_config_test.go](openapi/tests/user/team_config_test.go)
- [openapi/user/README.md](openapi/user/README.md)
- [openapi/user/config.go](openapi/user/config.go)
- [openapi/user/entry.go](openapi/user/entry.go)
- [openapi/user/login.go](openapi/user/login.go)
- [openapi/user/member.go](openapi/user/member.go)
- [openapi/user/oauth.go](openapi/user/oauth.go)
- [openapi/user/team.go](openapi/user/team.go)
- [openapi/user/types.go](openapi/user/types.go)
- [openapi/user/user.go](openapi/user/user.go)
- [openapi/user/utils.go](openapi/user/utils.go)

</details>



This document covers the user authentication, team collaboration, and member management systems in Yao. It explains how users authenticate (including OAuth providers), how teams are structured with role-based access control, and the unique integration of AI robot agents as first-class team members.

**Scope**: This page focuses on user/team CRUD operations, authentication flows, and member management. For AI robot agent execution and autonomous behavior, see [Robot Agent System](#5.2). For OAuth provider configuration and token mechanics, see the OAuth integration details in this document.

---

## System Overview

The User and Team Management system provides:

1. **Multi-stage authentication** with temporary scoped tokens for progressive access (entry verification → MFA → team selection → full access)
2. **Multi-tenant team structure** where users can belong to multiple teams with different roles
3. **Unified member model** supporting both human users and AI robot agents as team members
4. **OAuth integration** with automatic user registration from third-party providers
5. **Invitation system** with email-based team member onboarding

The system is built around the `__yao.member` model, which unifies human users and robot agents into a single member table with a `member_type` discriminator.

**Sources**: [openapi/user/types.go:1-450](), [openapi/user/login.go:1-600](), [agent/robot/DESIGN.md:110-145]()

---

## Architecture Overview

**Multi-Stage Authentication Flow**

```mermaid
graph TB
    Entry["Entry Verification<br/>/user/entry/verify"]
    EntryVerify["Verify Email/Mobile<br/>+ Captcha"]
    UserExists{"User<br/>Exists?"}
    
    Register["Entry Register<br/>/user/entry/register<br/>+ OTP Verification"]
    Login["Entry Login<br/>/user/entry/login<br/>+ Password"]
    
    InviteCheck{"Invite<br/>Required?"}
    InviteVerify["Invite Verification<br/>/user/entry/invite/verify<br/>Token: ScopeEntryVerification"]
    
    MFACheck{"MFA<br/>Enabled?"}
    MFAVerify["MFA Verification<br/>/user/mfa/totp/verify<br/>Token: ScopeMFAVerification"]
    
    TeamCheck{"Has<br/>Teams?"}
    TeamSelect["Team Selection<br/>/user/teams/select<br/>Token: ScopeTeamSelection"]
    
    FinalTokens["Issue Final Tokens<br/>ID Token + Access Token<br/>+ Refresh Token"]
    
    Entry --> EntryVerify
    EntryVerify --> UserExists
    UserExists -->|No| Register
    UserExists -->|Yes| Login
    
    Register --> InviteCheck
    Login --> InviteCheck
    
    InviteCheck -->|Yes| InviteVerify
    InviteCheck -->|No| MFACheck
    InviteVerify --> MFACheck
    
    MFACheck -->|Yes| MFAVerify
    MFACheck -->|No| TeamCheck
    MFAVerify --> TeamCheck
    
    TeamCheck -->|Yes| TeamSelect
    TeamCheck -->|No| FinalTokens
    TeamSelect --> FinalTokens
```

**Sources**: [openapi/user/login.go:103-402](), [openapi/user/entry.go:52-300](), [openapi/user/types.go:36-44]()

---

**Team and Member Data Model**

```mermaid
graph TB
    subgraph "Team Structure"
        Team["yao_team<br/>---<br/>id, team_id<br/>name, description<br/>owner_id<br/>status, settings"]
    end
    
    subgraph "Member Unified Model"
        Member["__yao.member<br/>---<br/>id, member_id<br/>team_id, user_id<br/>member_type: 'user' | 'robot'<br/>role_id, is_owner<br/>status"]
        
        UserFields["User Member Fields<br/>---<br/>display_name<br/>bio, avatar<br/>email"]
        
        RobotFields["Robot Member Fields<br/>---<br/>robot_email (globally unique)<br/>system_prompt<br/>autonomous_mode<br/>robot_config (JSON)<br/>robot_status"]
    end
    
    subgraph "Invitation"
        Invitation["yao_team_invitation<br/>---<br/>invitation_id<br/>team_id<br/>invitation_token<br/>invited_email<br/>expires_at"]
    end
    
    subgraph "Robot Execution"
        RobotExec["agent_execution<br/>---<br/>execution_id<br/>member_id<br/>trigger_type<br/>status, phase"]
    end
    
    Team -->|"1:N"| Member
    Team -->|"1:N"| Invitation
    Member -->|"member_type=robot"| RobotFields
    Member -->|"member_type=user"| UserFields
    Member -->|"autonomous_mode=true"| RobotExec
```

**Sources**: [agent/robot/DESIGN.md:110-145](), [openapi/user/types.go:408-434](), [agent/robot/types/robot.go:12-36]()

---

## Authentication System

### Temporary Scoped Tokens

The system uses temporary access tokens with limited scopes to guide users through multi-stage authentication:

| Scope | Purpose | Valid Endpoints | Duration |
|-------|---------|----------------|----------|
| `builtin:entry:verification` | Complete registration/login | `/user/entry/register`<br/>`/user/entry/login`<br/>`/user/entry/invite/verify` | 10 min |
| `builtin:mfa:verification` | Complete MFA challenge | `/user/mfa/totp/verify`<br/>`/user/mfa/sms/verify` | 10 min |
| `builtin:teams:selection` | Select team context | `/user/teams`<br/>`/user/teams/select` | 10 min |
| `builtin:invite:verification` | View invitation details | `/user/teams/invitations/:id` | - |

Each scope grants access only to the specific endpoints needed for that authentication stage. The token includes extra claims to preserve state (e.g., `remember_me` flag).

**Sources**: [openapi/user/types.go:36-44](), [openapi/user/user.go:12-57](), [openapi/user/login.go:176-274]()

---

### Entry Verification Flow

**Unified Entry System** (`/user/entry/verify`)

```mermaid
sequenceDiagram
    participant C as Client
    participant E as /user/entry/verify
    participant DB as __yao.user
    participant M as Messenger
    
    C->>E: POST username + captcha
    E->>E: Validate captcha
    E->>E: Determine type (email/mobile)
    E->>DB: Check user exists
    
    alt User Exists
        DB-->>E: User found
        E->>C: status: "login"<br/>access_token (ScopeEntryVerification)
    else User Not Found
        DB-->>E: User not found
        E->>M: Send OTP code
        M-->>E: otp_id
        E->>C: status: "register"<br/>otp_id<br/>access_token (ScopeEntryVerification)
    end
```

The entry system determines whether to route to login or registration based on username existence. For registration, it sends a verification code via email/SMS using the messenger system.

**Sources**: [openapi/user/entry.go:52-158](), [openapi/user/types.go:280-300]()

---

### OAuth Integration

**Third-Party Provider Flow**

```mermaid
graph LR
    A["Client<br/>/user/oauth/:provider/authorize"] --> B["getOAuthAuthorizationURL()"]
    B --> C["Generate state + cache"]
    C --> D["Return authorization_url"]
    
    D --> E["User authenticates<br/>at provider"]
    E --> F["Provider redirects<br/>/user/oauth/:provider/callback"]
    
    F --> G["authback()"]
    G --> H["Exchange code for token"]
    H --> I["Get user info"]
    I --> J{"Auto-register?"}
    
    J -->|Yes| K["CreateUser()<br/>CreateOAuthAccount()"]
    J -->|No| L["Return error"]
    
    K --> M["LoginThirdParty()"]
    L --> M
    M --> N["Continue auth flow<br/>(MFA/Team Selection)"]
```

Providers are configured in `openapi/user/entry/{locale}.yao` with preset mappings (Google, GitHub, Apple, etc.) or custom field mappings.

**Sources**: [openapi/user/oauth.go:47-217](), [openapi/user/login.go:54-129](), [openapi/user/types.go:145-183]()

---

### Token Issuance

After successful authentication, the system issues three tokens:

**Token Types and Claims**

```mermaid
graph TB
    subgraph "issueTokens()"
        Input["IssueTokensParams<br/>---<br/>UserID, TeamID<br/>Team, Member, User<br/>Subject, Scopes<br/>LoginCtx (RememberMe)"]
        
        Process["Token Generation"]
        
        IDToken["ID Token (JWT)<br/>---<br/>OIDC UserInfo<br/>team_id, team_name<br/>member_id, member_role<br/>expires_in"]
        
        AccessToken["Access Token<br/>---<br/>Subject (sub)<br/>Scopes<br/>team_id, member_id<br/>expires_in"]
        
        RefreshToken["Refresh Token<br/>---<br/>Long-lived<br/>Used to renew access"]
    end
    
    Input --> Process
    Process --> IDToken
    Process --> AccessToken
    Process --> RefreshToken
    
    IDToken --> Response["LoginResponse"]
    AccessToken --> Response
    RefreshToken --> Response
```

The ID token includes OIDC-compliant user info plus Yao-specific claims for team context. Access tokens are validated by the OAuth guard middleware on protected routes.

**Token Duration Configuration**:
- Normal login: Configured in `entry/{locale}.yao` under `token.expires_in` and `token.refresh_token_expires_in`
- Remember Me: Uses `token.remember_me_expires_in` and `token.remember_me_refresh_token_expires_in`

**Sources**: [openapi/user/login.go:404-530](), [openapi/user/types.go:77-83](), [openapi/user/types.go:268-278]()

---

## Team Structure

### Team CRUD Operations

**Team Lifecycle**

| Operation | Endpoint | Handler | Description |
|-----------|----------|---------|-------------|
| List | `GET /user/teams` | `GinTeamList` | List all teams where user is a member |
| Get | `GET /user/teams/:id` | `GinTeamGet` | Get team details |
| Create | `POST /user/teams` | `GinTeamCreate` | Create new team (user becomes owner) |
| Update | `PUT /user/teams/:id` | `GinTeamUpdate` | Update team metadata |
| Delete | `DELETE /user/teams/:id` | `GinTeamDelete` | Delete team (owner only) |
| Select | `POST /user/teams/select` | `GinTeamSelection` | Select team context and issue new tokens |

**Team Creation Flow**:
1. User calls `POST /user/teams` with team data
2. System creates team record with `owner_id = user_id`
3. System creates owner member record: `member_type='user'`, `role_id='owner'`, `is_owner=1`
4. Returns team details with `team_id`

**Sources**: [openapi/user/user.go:128-172](), [openapi/user/team.go:50-225]()

---

### Team Member Management

**Member Endpoints**

```mermaid
graph TB
    subgraph "Human Member Operations"
        ListMember["GET /teams/:id/members<br/>GinMemberList()"]
        GetMember["GET /teams/:id/members/:member_id<br/>GinMemberGet()"]
        UpdateMember["PUT /teams/:id/members/:member_id<br/>GinMemberUpdate()"]
        DeleteMember["DELETE /teams/:id/members/:member_id<br/>GinMemberDelete()"]
    end
    
    subgraph "Robot Member Operations"
        CheckEmail["GET /teams/:id/members/check-robot-email<br/>GinMemberCheckRobotEmail()"]
        CreateRobot["POST /teams/:id/members/robots<br/>GinMemberCreateRobot()"]
        UpdateRobot["PUT /teams/:id/members/robots/:member_id<br/>GinMemberUpdateRobot()"]
    end
    
    subgraph "Member Profile"
        GetProfile["GET /teams/:id/members/:member_id/profile<br/>GinMemberGetProfile()"]
        UpdateProfile["PUT /teams/:id/members/:member_id/profile<br/>GinMemberUpdateProfile()"]
    end
```

**Member List Filtering**: The `GinMemberList` handler supports advanced filtering:
- `member_type`: Filter by "user" or "robot"
- `status`: Filter by member status
- `role`: Filter by role_id
- `keywords`: Search in display_name, email, bio
- `order`: Custom sorting (default: `is_owner desc, status desc, created_at desc`)
- `page`, `pagesize`: Pagination

**Sources**: [openapi/user/user.go:156-165](), [openapi/user/member.go:24-196]()

---

### Team Invitation System

**Invitation Workflow**

```mermaid
sequenceDiagram
    participant A as Admin
    participant API as /teams/:id/invitations
    participant DB as yao_team_invitation
    participant M as Messenger
    participant U as Invited User
    
    A->>API: POST create invitation
    API->>DB: Create invitation record<br/>Generate token
    API->>M: Send invitation email
    M-->>U: Email with invitation link
    
    U->>API: GET /teams/invitations/:id (public)
    API-->>U: Show invitation details<br/>(team, role, inviter)
    
    U->>API: POST /teams/invitations/:id/accept
    Note over API: User must be logged in
    API->>DB: Mark invitation as accepted
    API->>DB: Create member record
    API-->>U: Success + team tokens
```

**Invitation Types**:
1. **User Invitation**: Invite existing user by `user_id`
2. **Email Invitation**: Invite by email (user registers/logs in first)
3. **Batch Invitation**: Create multiple invitations (via `memberInvitationCreateBatch()`)

**Invitation Status**: `pending` → `accepted` / `expired` / `cancelled`

**Sources**: [openapi/user/team.go:417-600](), [openapi/user/types.go:435-461]()

---

## Robot Members

### Robot Member Configuration

Robot members are distinguished by `member_type='robot'` and have unique fields:

**Robot-Specific Fields in `__yao.member`**

| Field | Type | Description |
|-------|------|-------------|
| `robot_email` | string | Globally unique email address (used for triggering and sending emails) |
| `system_prompt` | text | Identity and role definition for the robot |
| `autonomous_mode` | boolean | Enable autonomous execution via robot agent system |
| `robot_status` | enum | `idle` \| `working` \| `paused` \| `error` \| `maintenance` |
| `robot_config` | JSON | Full robot configuration (see below) |
| `agents` | JSON | Accessible assistant agent IDs |
| `mcp_servers` | JSON | Accessible MCP server IDs |

**Robot Config Structure** (`robot_config` JSON field):

```json
{
  "triggers": {
    "clock": { "enabled": true },
    "intervene": { "enabled": true },
    "event": { "enabled": true }
  },
  "clock": {
    "mode": "interval",
    "every": "1h",
    "timezone": "UTC"
  },
  "identity": {
    "role": "Sales Manager",
    "duties": ["Track KPIs", "Generate reports"],
    "rules": ["Always use data from last 7 days"]
  },
  "quota": {
    "max": 3
  },
  "delivery": {
    "preferences": {
      "email": {
        "enabled": true,
        "targets": [
          { "to": ["manager@company.com"] }
        ]
      }
    }
  }
}
```

**Sources**: [agent/robot/DESIGN.md:132-145](), [agent/robot/types/robot.go:12-36](), [agent/robot/types/config.go:8-25]()

---

### Robot Member CRUD

**Creating Robot Members**

```mermaid
sequenceDiagram
    participant A as Admin
    participant API as /teams/:id/members/robots
    participant Check as Email Check
    participant DB as __yao.member
    participant Cache as Robot Cache
    
    A->>API: POST create robot
    Note over API: Request includes:<br/>name, email, prompt, role, config
    
    API->>Check: Check robot_email globally unique
    Check-->>API: Email available
    
    API->>DB: Create member record<br/>member_type='robot'<br/>autonomous_mode=true
    
    DB-->>API: member_id created
    
    API->>Cache: Refresh robot cache
    Note over Cache: Robot added to cache<br/>for autonomous execution
    
    API-->>A: Robot member created
```

**Robot Email Uniqueness**: The `robot_email` field must be globally unique across all teams. This is enforced by the `GinMemberCheckRobotEmail` endpoint and database constraints. The robot email serves two purposes:
1. **Identity**: Globally unique identifier for the robot
2. **Email Sender**: Used as the "From" address when robot sends emails

**Sources**: [openapi/user/member.go:131-197](), [openapi/user/member.go:494-685]()

---

### Robot-Human Interaction

**Human Intervention API**

Robot agents can be triggered manually by team members using the intervention API:

```mermaid
graph LR
    Human["Team Member"] -->|"POST /robot/:id/trigger"| API["Robot API"]
    API --> Validate["Validate member<br/>in same team"]
    Validate --> Submit["Submit to<br/>Robot Manager"]
    Submit --> Queue["Execution Queue"]
    Queue --> Execute["6-Phase Pipeline<br/>P0-P5"]
    Execute --> Deliver["Delivery to<br/>configured channels"]
```

**Intervention Actions** (defined in `types.InterventionAction`):
- `task.add`: Add new task to execution
- `task.cancel`: Cancel pending task
- `goal.adjust`: Modify current goal
- `plan.add`: Schedule task for later
- `instruct`: Direct instruction to robot

**Sources**: [agent/robot/types/enums.go:819-842](), [agent/robot/TECHNICAL.md:269-291]()

---

## API Implementation Details

### Request Context and Authorization

**Authorization Flow**

```mermaid
graph TB
    Request["HTTP Request"] --> Guard["oauth.Guard Middleware"]
    Guard --> ValidateToken["Validate Access Token"]
    ValidateToken --> ExtractClaims["Extract user_id, team_id, scopes"]
    ExtractClaims --> CheckScope["Check endpoint scope"]
    
    CheckScope -->|"Authorized"| SetAuthInfo["authorized.SetInfo(c, authInfo)"]
    CheckScope -->|"Denied"| Return403["Return 403 Forbidden"]
    
    SetAuthInfo --> Handler["Route Handler"]
    Handler --> GetAuthInfo["authInfo := authorized.GetInfo(c)"]
    GetAuthInfo --> BusinessLogic["Business Logic<br/>with user_id, team_id context"]
```

The `authorized.Info` struct provides request context:

```go
type Info struct {
    UserID      string
    TeamID      string
    Subject     string
    Scopes      []string
    Constraints struct {
        OwnerOnly bool
        ReadOnly  bool
    }
}
```

**Sources**: [openapi/user/team.go:50-93](), [openapi/oauth/authorized]()

---

### Team Member Business Logic

**Member List Implementation** (`memberList()`)

```mermaid
graph TB
    Input["MemberListRequest<br/>---<br/>member_type, status, role<br/>keywords, page, pagesize"] --> Verify["Verify user is team member"]
    
    Verify --> BuildQuery["Build query with filters"]
    BuildQuery --> WhereTeam["WHERE team_id = ?"]
    WhereTeam --> WhereMemberType["WHERE member_type = ? (if filter)"]
    WhereMemberType --> WhereStatus["WHERE status IN (filter)"]
    WhereStatus --> WhereRole["WHERE role_id = ? (if filter)"]
    WhereRole --> WhereKeywords["WHERE (name LIKE ? OR email LIKE ?)"]
    
    WhereKeywords --> Order["ORDER BY is_owner DESC, status DESC, created_at DESC"]
    Order --> Paginate["LIMIT pagesize OFFSET (page-1)*pagesize"]
    
    Paginate --> Query["Execute model.Get()"]
    Query --> Transform["Transform to MemberResponse[]"]
    Transform --> Enrich["Enrich invitation links (if pending)"]
    Enrich --> Return["Return MemberListResponse"]
```

**Field Selection**: The member list supports selective field retrieval via `fields` parameter:
- Default: Returns all public fields
- Custom: `?fields=id,display_name,email,role_id` returns only specified fields

**Sources**: [openapi/user/team.go:199-366](), [openapi/user/member.go:24-129]()

---

## Configuration Files

### Entry Configuration

**File**: `openapi/user/entry/{locale}.yao`

```yaml
title: "Sign In"
description: "Sign in to your account"
default: true
success_url: "/"
auto_login: true  # Auto-login after registration
invite_required: false  # Require invitation code

form:
  username:
    placeholder: "Email or Mobile"
    fields: ["email", "mobile"]
  password:
    placeholder: "Password"
  captcha:
    type: "image"

token:
  expires_in: "1h"
  refresh_token_expires_in: "24h"
  remember_me_expires_in: "30d"
  remember_me_refresh_token_expires_in: "60d"

messenger:
  mail:
    channel: "default"
    template: "verification-code"
  sms:
    channel: "default"
    template: "verification-code"

invite:
  title: "Verify Invitation Code"
  description: "Please enter your invitation code to continue"
  placeholder: "Enter invitation code"

third_party:
  providers:
    - id: "google"
      label: "Google"
      client_id: "$ENV.GOOGLE_CLIENT_ID"
      client_secret: "$ENV.GOOGLE_CLIENT_SECRET"
      scopes: ["openid", "profile", "email"]
```

**Sources**: [openapi/user/config.go:36-71](), [openapi/user/types.go:95-116]()

---

### Team Configuration

**File**: `openapi/user/team/{locale}.yao`

```yaml
title: "Teams"
description: "Manage your teams"
create_url: "/teams/create"
invite_url: "/teams/:id/invite"

roles:
  - id: "owner"
    name: "Owner"
    description: "Full control"
    permissions: ["all"]
  
  - id: "admin"
    name: "Administrator"
    description: "Manage members"
    permissions: ["member.create", "member.update", "member.delete"]
  
  - id: "member"
    name: "Member"
    description: "Standard member"
    permissions: ["member.read"]

robot_roles:
  - id: "robot_admin"
    name: "Robot Administrator"
    description: "Manage robot members"
  
  - id: "robot_member"
    name: "Robot Member"
    description: "Standard robot member"

invitation:
  expires_in: "7d"
  resend_cooldown: "1h"
```

**Sources**: [openapi/user/config.go:178-256]()

---

## Database Schema

**Core Tables**

```mermaid
erDiagram
    yao_user ||--o{ yao_team : "owns (owner_id)"
    yao_user ||--o{ __yao_member : "belongs to (user_id)"
    yao_team ||--o{ __yao_member : "has members"
    yao_team ||--o{ yao_team_invitation : "has invitations"
    __yao_member ||--o| agent_execution : "robot executions"
    
    yao_user {
        int id PK
        string user_id UK "Globally unique"
        string email UK
        string mobile UK
        string password_hash
        string status "active, pending, disabled, etc."
        string role_id
        string type_id
        boolean mfa_enabled
        json scopes
        timestamp last_login_at
    }
    
    yao_team {
        int id PK
        string team_id UK "Globally unique"
        string name
        string description
        string logo
        string owner_id FK
        string status "active, disabled"
        json settings
        timestamp created_at
    }
    
    __yao_member {
        int id PK
        string member_id UK "Globally unique"
        string team_id FK
        string user_id FK
        string member_type "user or robot"
        string display_name
        string email
        string robot_email UK "Globally unique (robot only)"
        string role_id
        int is_owner "0 or 1"
        string status "active, pending, inactive"
        text system_prompt "Robot only"
        boolean autonomous_mode "Robot only"
        json robot_config "Robot only"
        json agents "Robot only"
        json mcp_servers "Robot only"
        timestamp joined_at
    }
    
    yao_team_invitation {
        int id PK
        string invitation_id UK
        string team_id FK
        string invitation_token UK
        string invited_email
        string invited_user_id FK
        string invited_by FK
        string role_id
        string status "pending, accepted, expired, cancelled"
        timestamp expires_at
        timestamp created_at
    }
    
    agent_execution {
        int id PK
        string execution_id UK
        string member_id FK "Robot member_id"
        string team_id FK
        string trigger_type "clock, human, event"
        string status "pending, running, completed, failed"
        string phase "inspiration, goals, tasks, run, delivery, learning"
        timestamp start_time
        timestamp end_time
    }
```

**Sources**: [openapi/oauth/providers/user/team.go:12-59](), [agent/robot/types/robot.go:12-152]()

---

## Process Handlers

The system registers Yao processes for programmatic access:

| Process | Parameters | Returns | Description |
|---------|-----------|---------|-------------|
| `user.profile.get` | - | User profile | Get current user profile |
| `user.profile.update` | data | Updated profile | Update user profile |
| `user.team.list` | - | Team[] | List user's teams |
| `user.team.get` | team_id | Team | Get team details |
| `user.team.create` | data | Team | Create new team |
| `user.team.update` | team_id, data | Team | Update team |
| `user.team.delete` | team_id | null | Delete team |
| `user.member.list` | team_id, query | MemberListResponse | List team members |
| `user.member.get` | team_id, member_id | Member | Get member details |
| `user.member.update` | team_id, member_id, data | Member | Update member |
| `user.member.delete` | team_id, member_id | null | Remove member |
| `user.team.invitation.create` | team_id, data | Invitation | Create invitation |
| `user.team.invitation.resend` | team_id, invitation_id | null | Resend invitation |

**Usage Example**:

```javascript
// In Yao scripts
const teams = Process("user.team.list");
const members = Process("user.member.list", "team_xyz", {
  member_type: "robot",
  status: "active"
});
```

**Sources**: [openapi/user/user.go:59-86]()

---

## Summary

The User and Team Management system provides:

1. **Progressive Authentication**: Multi-stage flow with temporary scoped tokens ensuring secure, step-by-step access
2. **Multi-Tenant Architecture**: Teams with flexible role-based member management
3. **Unified Member Model**: Both human users and AI robots as first-class team members via `member_type` discriminator
4. **OAuth Integration**: Seamless third-party authentication with auto-registration
5. **Robot Integration**: AI agents with autonomous execution, configurable triggers, and team collaboration

The system is designed for extensibility, with robot members inheriting the same access control and team structure as human members while adding autonomous execution capabilities through the Robot Agent System (see [#5.2]()).

---

