<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 9 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/database.go](cmd/database.go)
- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/explorers.go](pkg/api/explorers.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/duplicatechecker/duplicate_checker_type.go](pkg/duplicatechecker/duplicate_checker_type.go)
- [pkg/errs/error.go](pkg/errs/error.go)
- [pkg/models/explorer.go](pkg/models/explorer.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [pkg/uuid/uuid_type.go](pkg/uuid/uuid_type.go)

</details>



ezBookkeeping provides command-line tools for developers and administrators to manage users, automate operations, and interact with the application programmatically.

This page serves as a high-level parent overview of development and administrative tools. For detailed instructions and implementation specifics, refer to the child pages:
- [CLI Tools Overview](#9.1) — Document the CLI architecture using `urfave/cli`, initialization, and available command categories.
- [Administrative CLI Commands](#9.2) — Detail user management commands, data operations, token management, and data integrity checking.

---

## Overview of Tool Types

| Tool Type | Purpose | Execution Context | Implementation Base |
| :--- | :--- | :--- | :--- |
| **ebktools Scripts** | Call REST APIs for transaction management and AI integration | External client / Shell | REST API via `pkg/api` |
| **Administrative Commands** | User management, session control, and database updates | Server-side binary | `pkg/cli`, `cmd/database.go`, & `pkg/services` |
| **System Utilities** | Request ID parsing, mail testing, and UUID generation | Server-side binary | `pkg/log` & `pkg/uuid` |

Sources: [cmd/user_data.go:18-21](), [pkg/cli/user_data.go:22-50](), [cmd/database.go:13-23]()

---

## Development Tools Architecture

The following diagram shows how both types of tools integrate with the ezBookkeeping system, mapping CLI components to the underlying service layer.

### System Integration Map
```mermaid
graph TB
    subgraph "External_Client_Space"
        EbkShell["ebktools.sh"] -->|"REST API (JSON)"| GinServer["Gin_Web_Server"]
        EbkPs["ebktools.ps1"] -->|"REST API (JSON)"| GinServer
    end
    
    subgraph "Server_Binary_Space"
        CliBin["ezbookkeeping_CLI"] --> CmdUserData["cmd/user_data.go"]
        CliBin --> CmdDatabase["cmd/database.go"]
        CmdUserData --> UserDataCli["pkg/cli/UserDataCli"]
    end
    
    subgraph "Code_Entity_Space"
        GinServer --> UsersApi["pkg/api/UsersApi"]
        GinServer --> DataManagementsApi["pkg/api/DataManagementsApi"]
        UsersApi --> UserService["pkg/services/UserService"]
        DataManagementsApi --> UserService
        DataManagementsApi --> TokenService["pkg/services/TokenService"]
        DataManagementsApi --> AccountService["pkg/services/AccountService"]
        DataManagementsApi --> TransactionService["pkg/services/TransactionService"]
        DataManagementsApi --> TransactionCategoryService["pkg/services/TransactionCategoryService"]
        DataManagementsApi --> TransactionTagService["pkg/services/TransactionTagService"]
        
        UserDataCli --> AccountSvc["pkg/services/AccountService"]
        UserDataCli --> TxSvc["pkg/services/TransactionService"]
        UserDataCli --> CatSvc["pkg/services/TransactionCategoryService"]
        UserDataCli --> TagSvc["pkg/services/TransactionTagService"]
        UserDataCli --> UserSvc["pkg/services/UserService"]
        UserDataCli --> TwoFaSvc["pkg/services/TwoFactorAuthorizationService"]
        UserDataCli --> TokenSvc["pkg/services/TokenService"]
        UserDataCli --> ForgetPasswordsSvc["pkg/services/ForgetPasswordService"]
    end

    subgraph "Data_Persistence"
        UserSvc --> XormSess["xorm.Session"]
        XormSess --> UserModel["models.User"]
    end
```

Sources: [cmd/user_data.go:18-21](), [cmd/database.go:13-23](), [pkg/cli/user_data.go:22-50](), [pkg/api/users.go:21-28](), [pkg/api/data_managements.go:23-37](), [pkg/services/users.go:30-56](), [pkg/services/users.go:229-233]()

---

## API Client Tools (ebktools)

The `ebktools` scripts provide a command-line interface for calling ezBookkeeping REST APIs. These tools are designed for task automation, system integration, and supporting AI assistants through the Model Context Protocol (MCP). For complete details and command usage, see [CLI Tools Overview](#9.1).

Sources: [cmd/user_data.go:18-21]()

---

## Administrative CLI Commands

The `ezbookkeeping` binary provides server-side administrative commands defined using the `urfave/cli` framework (`github.com/urfave/cli/v3`) [cmd/user_data.go:7](). These include user data maintenance (`userdata`) [cmd/user_data.go:18-20]() and database maintenance (`database update`) [cmd/database.go:13-23]().

### CLI Command to Code Entity Map
```mermaid
graph LR
    subgraph "Natural_Language_Command"
        CmdStr["CMD: 'ezbookkeeping userdata user-add'"]
    end

    subgraph "CLI_Definition_Layer"
        UserDataCmd["cmd.UserData"]
        UserAddCmd["cmd.UserData.Commands[0]"]
    end

    subgraph "CLI_Implementation_Layer"
        UserDataCliObj["pkg.cli.UserDataCli"]
        AddNewUser["pkg.cli.UserDataCli.AddNewUser"]
    end

    subgraph "Service_Layer"
        UserServiceObj["pkg.services.UserService"]
        CreateUser["pkg.services.UserService.CreateUser"]
    end

    CmdStr --> UserDataCmd
    UserDataCmd --> UserAddCmd
    UserAddCmd --> UserDataCliObj
    UserDataCliObj --> AddNewUser
    AddNewUser --> UserServiceObj
    UserServiceObj --> CreateUser
```

Sources: [cmd/user_data.go:18-25](), [pkg/cli/user_data.go:53-105](), [pkg/services/users.go:186-233]()

### Administrative Capabilities
For detailed coverage of user management, session control, security settings, database structure updates, and data integrity operations, see [Administrative CLI Commands](#9.2).

Sources: [cmd/user_data.go:23-260](), [cmd/database.go:13-23](), [pkg/models/user.go:87-128](), [pkg/cli/user_data.go:53-105]()

---

## Integration with Web Application

Both tool types complement the web-based user interface by providing programmatic access and administrative control over core database models such as `models.User` [pkg/models/user.go:87-128]().

| CLI Command / Tool | Service Method | Web API Handler |
| :--- | :--- | :--- |
| `user-add` | `UserService.CreateUser` [pkg/services/users.go:186]() | `UsersApi.UserRegisterHandler` [pkg/api/users.go:50-86]() |
| `user-session-new` | `TokenService.CreateToken` | `AuthorizationsApi.AuthorizeHandler` |
| `user-set-email-verified` | `UserService.SetUserEmailVerified` | `UsersApi.UserEmailVerifyHandler` [pkg/api/users.go:153-183]() |

Sources: [pkg/cli/user_data.go:95](), [pkg/api/users.go:50-86](), [pkg/api/users.go:153-183](), [pkg/services/users.go:186]()

---

