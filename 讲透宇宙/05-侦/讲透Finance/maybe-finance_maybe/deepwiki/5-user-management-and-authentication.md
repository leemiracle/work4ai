<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 5 User Management and Authentication · fetched 2026-11-12 -->

# User Management and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/images/icn-check.svg](app/assets/images/icn-check.svg)
- [app/controllers/settings/billings_controller.rb](app/controllers/settings/billings_controller.rb)
- [app/controllers/settings/profiles_controller.rb](app/controllers/settings/profiles_controller.rb)
- [app/models/user.rb](app/models/user.rb)
- [app/views/layouts/auth.html.erb](app/views/layouts/auth.html.erb)
- [app/views/password_resets/edit.html.erb](app/views/password_resets/edit.html.erb)
- [app/views/password_resets/new.html.erb](app/views/password_resets/new.html.erb)
- [app/views/passwords/edit.html.erb](app/views/passwords/edit.html.erb)
- [app/views/registrations/new.html.erb](app/views/registrations/new.html.erb)
- [app/views/sessions/new.html.erb](app/views/sessions/new.html.erb)
- [app/views/settings/billings/show.html.erb](app/views/settings/billings/show.html.erb)
- [app/views/settings/profiles/show.html.erb](app/views/settings/profiles/show.html.erb)
- [config/locales/models/user/en.yml](config/locales/models/user/en.yml)
- [config/locales/views/settings/en.yml](config/locales/views/settings/en.yml)
- [test/controllers/settings/profiles_controller_test.rb](test/controllers/settings/profiles_controller_test.rb)

</details>



This document covers the user authentication system, user profile management, role-based access control, and multi-factor authentication within the Maybe finance application. It focuses on the core `User` model, authentication flows, and user settings interfaces.

For information about family and household management features, see [User Settings and Preferences](#5.2). For details about external authentication integrations, see [External Services and Integrations](#7).

## User Model Architecture

The `User` model serves as the central entity for authentication and profile management in the application. It implements a comprehensive user management system with role-based permissions, MFA support, and family-based organization.

```mermaid
graph TB
    subgraph "User Model Structure"
        User["User"]
        Family["Family"]
        Session["Session"]
        ApiKey["ApiKey"]
        MobileDevice["MobileDevice"]
        Invitation["Invitation"]
        ImpersonationSession["ImpersonationSession"]
        Chat["Chat"]
    end
    
    subgraph "Authentication Features"
        SecurePassword["has_secure_password"]
        EmailValidation["email validation"]
        PasswordTokens["password reset tokens"]
        EmailConfirmation["email confirmation tokens"]
    end
    
    subgraph "Profile Features"
        ProfileImage["profile_image attachment"]
        DisplayName["display_name method"]
        UserRoles["role enum"]
        UserPreferences["preferences"]
    end
    
    subgraph "MFA Features"
        OtpSecret["otp_secret"]
        BackupCodes["otp_backup_codes"]
        TotpVerification["verify_otp? method"]
        MfaSetup["setup_mfa! method"]
    end
    
    User --> Family
    User --> Session
    User --> ApiKey
    User --> MobileDevice
    User --> Invitation
    User --> ImpersonationSession
    User --> Chat
    
    User --> SecurePassword
    User --> EmailValidation
    User --> PasswordTokens
    User --> EmailConfirmation
    
    User --> ProfileImage
    User --> DisplayName
    User --> UserRoles
    User --> UserPreferences
    
    User --> OtpSecret
    User --> BackupCodes
    User --> TotpVerification
    User --> MfaSetup
```

**Sources:** [app/models/user.rb:1-211]()

The `User` model implements several key features:

| Feature | Implementation | Purpose |
|---------|---------------|----------|
| Authentication | `has_secure_password` | Password-based authentication |
| Email Management | `initiate_email_change`, `unconfirmed_email` | Email change workflow with confirmation |
| Role System | `enum :role` with member/admin/super_admin | Permission-based access control |
| MFA Support | TOTP with backup codes | Two-factor authentication |
| Profile Management | `profile_image` attachment, display methods | User profile customization |
| Family Association | `belongs_to :family` | Multi-user household organization |

**Sources:** [app/models/user.rb:1-23](), [app/models/user.rb:65-67](), [app/models/user.rb:124-156]()

## Authentication Flow

The authentication system provides login, registration, and password management capabilities through a dedicated auth layout and controller structure.

```mermaid
graph TB
    subgraph "Authentication Routes"
        LoginPage["/sessions/new"]
        RegisterPage["/registrations/new"]
        PasswordResetPage["/password_resets/new"]
        PasswordEditPage["/password_resets/:token/edit"]
    end
    
    subgraph "Authentication Controllers"
        SessionsController["SessionsController"]
        RegistrationsController["RegistrationsController"]
        PasswordResetsController["PasswordResetsController"]
    end
    
    subgraph "Authentication Views"
        AuthLayout["layouts/auth.html.erb"]
        SessionsNew["sessions/new.html.erb"]
        RegistrationsNew["registrations/new.html.erb"]
        PasswordResetsNew["password_resets/new.html.erb"]
        PasswordResetsEdit["password_resets/edit.html.erb"]
    end
    
    subgraph "User Model Methods"
        GeneratesTokenFor["generates_token_for :password_reset"]
        EmailConfirmationToken["generates_token_for :email_confirmation"]
        HasSecurePassword["has_secure_password"]
    end
    
    LoginPage --> SessionsController
    RegisterPage --> RegistrationsController
    PasswordResetPage --> PasswordResetsController
    PasswordEditPage --> PasswordResetsController
    
    SessionsController --> AuthLayout
    RegistrationsController --> AuthLayout
    PasswordResetsController --> AuthLayout
    
    AuthLayout --> SessionsNew
    AuthLayout --> RegistrationsNew
    AuthLayout --> PasswordResetsNew
    AuthLayout --> PasswordResetsEdit
    
    SessionsController --> HasSecurePassword
    PasswordResetsController --> GeneratesTokenFor
    RegistrationsController --> EmailConfirmationToken
```

**Sources:** [app/views/layouts/auth.html.erb:1-47](), [app/views/sessions/new.html.erb:1-16](), [app/views/registrations/new.html.erb:1-96](), [app/views/password_resets/new.html.erb:1-12](), [app/views/password_resets/edit.html.erb:1-11]()

### Registration Process

The registration system supports both standard user registration and invitation-based family member registration. The form includes password validation with visual feedback for security requirements.

```mermaid
graph LR
    subgraph "Registration Flow"
        EmailInput["email field"]
        InviteCode["invite_code field"]
        PasswordInput["password field with validation"]
        PasswordValidator["password-validator controller"]
        PasswordVisibility["password-visibility controller"]
        Submit["form submission"]
    end
    
    subgraph "Password Requirements"
        Length["8+ characters"]
        Case["upper/lowercase letters"]
        Number["numeric character"]
        Special["special character"]
    end
    
    subgraph "Registration States"
        StandardReg["standard registration"]
        InvitationReg["invitation-based registration"]
        FirstLogin["self-hosted first login"]
    end
    
    EmailInput --> PasswordInput
    PasswordInput --> PasswordValidator
    PasswordValidator --> Length
    PasswordValidator --> Case
    PasswordValidator --> Number
    PasswordValidator --> Special
    PasswordInput --> PasswordVisibility
    PasswordValidator --> Submit
    
    Submit --> StandardReg
    Submit --> InvitationReg
    Submit --> FirstLogin
```

**Sources:** [app/views/registrations/new.html.erb:27-95](), [app/views/registrations/new.html.erb:5-18]()

### Password Reset Flow

Password resets use secure token generation with expiration handling:

- Tokens expire in 15 minutes: [app/models/user.rb:32-34]()
- Token validation uses password salt: [app/models/user.rb:32-34]()
- Email confirmation tokens expire in 1 day: [app/models/user.rb:36-38]()

**Sources:** [app/models/user.rb:32-38]()

## User Roles and Permissions

The application implements a three-tier role system with hierarchical permissions:

| Role | Access Level | Key Permissions |
|------|-------------|-----------------|
| `member` | Basic access | View family data, manage own profile |
| `admin` | Family management | Invite/remove members, manage family settings, reset account data |
| `super_admin` | System administration | Impersonation, system-wide access |

```mermaid
graph TB
    subgraph "Role Hierarchy"
        SuperAdmin["super_admin"]
        Admin["admin"]
        Member["member"]
    end
    
    subgraph "Admin Permissions"
        InviteMembers["invite family members"]
        RemoveMembers["remove family members"]
        ManageFamily["manage family settings"]
        ResetAccount["reset account data"]
    end
    
    subgraph "Super Admin Permissions"
        Impersonation["user impersonation"]
        SystemAccess["system-wide access"]
    end
    
    subgraph "Member Permissions"
        ViewData["view family financial data"]
        ManageProfile["manage own profile"]
        CreateTransactions["create transactions"]
    end
    
    SuperAdmin --> Admin
    Admin --> Member
    
    SuperAdmin --> Impersonation
    SuperAdmin --> SystemAccess
    
    Admin --> InviteMembers
    Admin --> RemoveMembers
    Admin --> ManageFamily
    Admin --> ResetAccount
    
    Member --> ViewData
    Member --> ManageProfile
    Member --> CreateTransactions
```

**Sources:** [app/models/user.rb:23](), [app/models/user.rb:65-67]()

The `admin?` method provides convenience access checking: [app/models/user.rb:65-67](). Admin users cannot deactivate their account if other family members exist: [app/models/user.rb:105-109]().

## Multi-Factor Authentication

The MFA system uses Time-based One-Time Passwords (TOTP) with backup codes for account security.

```mermaid
graph TB
    subgraph "MFA Setup Flow"
        SetupMfa["setup_mfa!"]
        GenerateSecret["generate otp_secret"]
        DisableMfa["otp_required = false"]
        EmptyBackupCodes["otp_backup_codes = []"]
    end
    
    subgraph "MFA Enable Flow"
        EnableMfa["enable_mfa!"]
        EnableRequired["otp_required = true"]
        GenerateBackupCodes["generate_backup_codes"]
    end
    
    subgraph "MFA Verification"
        VerifyOtp["verify_otp?"]
        CheckTotp["totp.verify(code)"]
        CheckBackupCode["verify_backup_code?"]
        ProvisioningUri["provisioning_uri"]
    end
    
    subgraph "MFA Disable Flow"
        DisableMfaMethod["disable_mfa!"]
        ClearSecret["otp_secret = nil"]
        DisableRequired["otp_required = false"]
        ClearBackupCodes["otp_backup_codes = []"]
    end
    
    SetupMfa --> GenerateSecret
    SetupMfa --> DisableMfa
    SetupMfa --> EmptyBackupCodes
    
    EnableMfa --> EnableRequired
    EnableMfa --> GenerateBackupCodes
    
    VerifyOtp --> CheckTotp
    VerifyOtp --> CheckBackupCode
    VerifyOtp --> ProvisioningUri
    
    DisableMfaMethod --> ClearSecret
    DisableMfaMethod --> DisableRequired
    DisableMfaMethod --> ClearBackupCodes
```

**Sources:** [app/models/user.rb:124-156](), [app/models/user.rb:190-210]()

### MFA Implementation Details

- **TOTP Library**: Uses `ROTP::TOTP` with "Maybe Finance" as issuer: [app/models/user.rb:190-192]()
- **Backup Codes**: 8 hex codes generated, single-use: [app/models/user.rb:208-210]()
- **Verification**: 15-second drift tolerance for time sync issues: [app/models/user.rb:150]()
- **Backup Code Consumption**: Codes are removed after use: [app/models/user.rb:194-206]()

## Profile Management

User profile management is handled through the Settings interface, providing control over personal information, family settings, and account lifecycle.

```mermaid
graph TB
    subgraph "Profile Settings Controller"
        ProfilesController["Settings::ProfilesController"]
        ShowAction["show action"]
        DestroyAction["destroy action"]
    end
    
    subgraph "Profile Data"
        UserProfile["@user = Current.user"]
        FamilyUsers["@users = family.users"]
        PendingInvitations["@pending_invitations"]
    end
    
    subgraph "Profile Form Fields"
        ProfileImage["profile_image upload"]
        EmailField["email field with confirmation"]
        NameFields["first_name, last_name"]
        FamilyNameField["family.name field"]
    end
    
    subgraph "Household Management"
        UserList["family users list"]
        InvitationList["pending invitations"]
        RemoveMembers["remove member buttons"]
        InviteLink["invite member link"]
    end
    
    subgraph "Danger Zone Actions"
        ResetAccount["reset account data"]
        DeleteAccount["delete account"]
    end
    
    ProfilesController --> ShowAction
    ProfilesController --> DestroyAction
    
    ShowAction --> UserProfile
    ShowAction --> FamilyUsers
    ShowAction --> PendingInvitations
    
    UserProfile --> ProfileImage
    UserProfile --> EmailField
    UserProfile --> NameFields
    UserProfile --> FamilyNameField
    
    FamilyUsers --> UserList
    PendingInvitations --> InvitationList
    UserList --> RemoveMembers
    InvitationList --> InviteLink
    
    ShowAction --> ResetAccount
    ShowAction --> DeleteAccount
```

**Sources:** [app/controllers/settings/profiles_controller.rb:1-35](), [app/views/settings/profiles/show.html.erb:1-164]()

### Profile Image Management

The profile image system supports JPEG and PNG uploads with size validation and automatic variant generation:

- **File Validation**: JPEG/PNG only, 10MB max: [app/models/user.rb:167-188]()
- **Variants**: Thumbnail (300x300) and small (72x72) with WebP conversion: [app/models/user.rb:25-28]()
- **Display Methods**: `display_name`, `initial`, `initials` for UI rendering: [app/models/user.rb:69-83]()

**Sources:** [app/models/user.rb:25-30](), [app/models/user.rb:167-188](), [app/models/user.rb:69-83]()

### Email Change Workflow

Email changes require confirmation in hosted environments but can be immediate in self-hosted mode:

```mermaid
graph LR
    subgraph "Email Change Process"
        InitiateChange["initiate_email_change(new_email)"]
        CheckDuplicate["check if email already used"]
        SelfHostedCheck["check if self-hosted mode"]
        DirectUpdate["update email directly"]
        ConfirmationFlow["set unconfirmed_email"]
        SendEmail["send confirmation email"]
    end
    
    InitiateChange --> CheckDuplicate
    CheckDuplicate --> SelfHostedCheck
    SelfHostedCheck --> DirectUpdate
    SelfHostedCheck --> ConfirmationFlow
    ConfirmationFlow --> SendEmail
```

**Sources:** [app/models/user.rb:44-58](), [app/views/settings/profiles/show.html.erb:10-14]()

## Account Lifecycle Management

The application provides comprehensive account lifecycle management including deactivation and deletion with appropriate safeguards.

### Deactivation Process

User deactivation includes validation rules and cleanup procedures:

- **Admin Validation**: Admins cannot deactivate if other users exist: [app/models/user.rb:105-109]()
- **Email Anonymization**: Email is prefixed with deactivated UUID: [app/models/user.rb:180-182]()
- **Async Cleanup**: `UserPurgeJob` handles data cleanup: [app/models/user.rb:111-113]()

```mermaid
graph TB
    subgraph "Deactivation Flow"
        DeactivateCall["deactivate method"]
        UpdateActive["active = false"]
        AnonymizeEmail["email = deactivated_email"]
        PurgeLater["purge_later callback"]
        UserPurgeJob["UserPurgeJob.perform_later"]
    end
    
    subgraph "Purge Process"
        PurgeMethod["purge method"]
        CheckLastUser["last_user_in_family?"]
        DestroyFamily["family.destroy"]
        DestroyUser["destroy user"]
    end
    
    DeactivateCall --> UpdateActive
    DeactivateCall --> AnonymizeEmail
    UpdateActive --> PurgeLater
    PurgeLater --> UserPurgeJob
    
    UserPurgeJob --> PurgeMethod
    PurgeMethod --> CheckLastUser
    CheckLastUser --> DestroyFamily
    CheckLastUser --> DestroyUser
```

**Sources:** [app/models/user.rb:101-121](), [app/models/user.rb:176-182]()

### Member Removal

Family admins can remove other members through the profile settings interface:

- **Authorization**: Only admins can remove members: [app/controllers/settings/profiles_controller.rb:11-15]()
- **Self-Protection**: Users cannot remove themselves: [app/controllers/settings/profiles_controller.rb:19-23]()
- **Cleanup**: Associated invitations are also destroyed: [app/controllers/settings/profiles_controller.rb:26-27]()

**Sources:** [app/controllers/settings/profiles_controller.rb:10-34](), [test/controllers/settings/profiles_controller_test.rb:15-66]()

---

