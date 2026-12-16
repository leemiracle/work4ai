<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 6 Gitspace Development Environments · fetched 2026-11-13 -->

# Gitspace Development Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/action.go](app/api/controller/gitspace/action.go)
- [app/api/controller/gitspace/controller.go](app/api/controller/gitspace/controller.go)
- [app/api/controller/gitspace/create.go](app/api/controller/gitspace/create.go)
- [app/api/controller/gitspace/delete.go](app/api/controller/gitspace/delete.go)
- [app/api/controller/gitspace/find.go](app/api/controller/gitspace/find.go)
- [app/api/controller/gitspace/wire.go](app/api/controller/gitspace/wire.go)
- [app/api/controller/infraprovider/controller.go](app/api/controller/infraprovider/controller.go)
- [app/api/controller/infraprovider/wire.go](app/api/controller/infraprovider/wire.go)
- [app/api/controller/space/list_gitspaces.go](app/api/controller/space/list_gitspaces.go)
- [app/services/gitspace/find.go](app/services/gitspace/find.go)
- [app/services/gitspace/gitspace.go](app/services/gitspace/gitspace.go)
- [app/services/gitspacedeleteevent/handler.go](app/services/gitspacedeleteevent/handler.go)
- [app/services/gitspaceinfraevent/handler.go](app/services/gitspaceinfraevent/handler.go)
- [app/services/infraprovider/find.go](app/services/infraprovider/find.go)
- [app/services/infraprovider/infraprovider.go](app/services/infraprovider/infraprovider.go)
- [app/services/infraprovider/list.go](app/services/infraprovider/list.go)
- [app/store/database/gitspace_config.go](app/store/database/gitspace_config.go)
- [app/store/database/gitspace_instance.go](app/store/database/gitspace_instance.go)
- [app/store/database/infra_provider_config.go](app/store/database/infra_provider_config.go)
- [app/store/database/infra_provider_resource.go](app/store/database/infra_provider_resource.go)
- [types/enum/gitspace_state_type.go](types/enum/gitspace_state_type.go)
- [types/gitspace.go](types/gitspace.go)
- [types/infra_provider.go](types/infra_provider.go)
- [web/src/cde-gitness/assests/codeSandboxLogo.svg](web/src/cde-gitness/assests/codeSandboxLogo.svg)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx](web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEUnknownSCM.tsx](web/src/cde-gitness/components/CDEAnyGitImport/CDEUnknownSCM.tsx)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss.d.ts](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss.d.ts)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx)
- [web/src/cde-gitness/components/ContainerLogs/ContainerLogs.module.scss](web/src/cde-gitness/components/ContainerLogs/ContainerLogs.module.scss)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss](web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss.d.ts](web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss.d.ts)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx](web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss.d.ts](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss.d.ts)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss.d.ts](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss.d.ts)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx)
- [web/src/cde-gitness/constants/index.ts](web/src/cde-gitness/constants/index.ts)
- [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx](web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitnessCreateGitspace.tsx](web/src/cde-gitness/pages/GitspaceCreate/GitnessCreateGitspace.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss.d.ts)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.utils.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.utils.ts)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss.d.ts)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx)
- [web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.module.scss](web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.module.scss)
- [web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx](web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx)
- [web/src/cde-gitness/strings/strings.en.yaml](web/src/cde-gitness/strings/strings.en.yaml)
- [web/src/cde-gitness/utils/SelectRepository.utils.tsx](web/src/cde-gitness/utils/SelectRepository.utils.tsx)
- [web/src/cde-gitness/utils/nameGenerator.utils.ts](web/src/cde-gitness/utils/nameGenerator.utils.ts)
- [web/src/services/cde/index.tsx](web/src/services/cde/index.tsx)
- [web/src/services/cde/swagger.yaml](web/src/services/cde/swagger.yaml)

</details>



## Overview

Gitspace is a Cloud Development Environment (CDE) system that provisions and manages remote, containerized development workspaces. Each gitspace provides an isolated environment connected to a Git repository with a user-selected IDE (VS Code, JetBrains IDEs, or AI-native editors). The system handles infrastructure provisioning, container orchestration, IDE setup, and lifecycle management.

**Key Components:**
- **Configuration Layer**: `GitspaceConfig` stores workspace templates with repository, IDE, and infrastructure settings.
- **Runtime Layer**: `GitspaceInstance` represents running workspace instances with state tracking.
- **Infrastructure Layer**: Pluggable providers (Docker, GCP, AWS) for compute resources.
- **Orchestration Layer**: Container management, IDE installation, SSH server setup.
- **Access Layer**: Multiple access methods (browser, SSH, IDE extensions) with authentication.

For deep technical details, see the following child pages:
- [Gitspace Architecture and Orchestration](#6.1)
- [Gitspace Data Model and State Management](#6.2)
- [Gitspace UI and User Workflows](#6.3)
- [Infrastructure Provisioning System](#6.4)
- [IDE Integration and Setup](#6.5)
- [Event-Driven Gitspace Operations](#6.6)

**Sources**: [types/gitspace.go:1-136](), [web/src/services/cde/index.tsx:80-104]()

## Core Data Model

The gitspace data model separates configuration (template) from runtime state (instance). A `types.GitspaceConfig` defines the workspace specification, while `types.GitspaceInstance` tracks the running state.

**Gitspace Configuration and Instance Relationship**

```mermaid
erDiagram
    GitspaceConfig ||--o{ GitspaceInstance : "instance"
    GitspaceConfig ||--|| "InfraProviderResource" : "resource"
    GitspaceConfig ||--|| "CodeRepo" : "embedded"
    GitspaceConfig ||--|| "GitspaceUser" : "embedded"
    
    GitspaceConfig {
        int64 ID "Internal DB ID"
        string Identifier "gconf_uid"
        string Name "gconf_display_name"
        enum_IDEType IDE "gconf_ide"
        int64 SpaceID "gconf_space_id"
        string SSHTokenIdentifier "gconf_ssh_token_identifier"
        bool IsMarkedForReset "gconf_is_marked_for_reset"
        string LogKey "Log stream key"
    }
    
    GitspaceInstance {
        int64 ID "gits_id"
        string Identifier "gits_uid"
        string URL "gits_url"
        string SSHCommand "gits_ssh_command"
        enum_GitspaceInstanceStateType State "gits_state"
        string ResourceUsage "gits_resource_usage"
        int64 TotalTimeUsed "gits_total_time_used"
        int64 LastUsed "gits_last_used"
        bool HasGitChanges "gits_has_git_changes"
    }
    
    "CodeRepo" {
        string URL "gconf_code_repo_url"
        string Ref "gconf_code_repo_ref"
        enum_GitspaceCodeRepoType Type "gconf_code_repo_type"
        string Branch "gconf_branch"
        string DevcontainerPath "gconf_devcontainer_path"
    }
```

**State Enums:**
- `enum.IDEType`: `vs_code`, `vs_code_web`, `cursor`, `windsurf`, `intellij`, `pycharm`, `goland`, `webstorm`, `clion`, `phpstorm`, `rubymine`, `rider` [web/src/services/cde/index.tsx:106-119]()
- `enum.GitspaceStateType`: `running`, `stopped`, `error`, `uninitialized`, `starting`, `stopping`, `cleaning` [web/src/services/cde/index.tsx:97-104]()
- `enum.GitspaceCodeRepoType`: `github`, `gitlab`, `harness_code`, `bitbucket`, `unknown`, `gitness`, `gitlab_on_prem`, `bitbucket_server`, `github_enterprise` [web/src/services/cde/index.tsx:25-34]()

For details, see [Gitspace Data Model and State Management](#6.2).

**Sources**: [types/gitspace.go:25-95](), [app/store/database/gitspace_config.go:65-91](), [app/store/database/gitspace_instance.go:64-87](), [web/src/services/cde/index.tsx:80-104]()

## System Architecture

The gitspace system uses a layered architecture. Components are organized into API controllers, services, orchestration, and data stores.

**Component Dependency Graph**

```mermaid
graph TB
    subgraph "Frontend Components"
        [ListGitspaces.tsx]
        [GitspaceDetails.tsx]
        [CDECreateGitspace.tsx]
    end
    
    subgraph "API Controllers"
        [gitspace_Controller]
        [Create_Action]
        [Action_Handler]
    end
    
    subgraph "Service Layer"
        [gitspace_Service]
        [infraprovider_Service]
    end
    
    subgraph "Data Persistence"
        [gitspaceConfigStore]
        [gitspaceInstanceStore]
    end
    
    [ListGitspaces.tsx] -- "Calls Action API" --> [Action_Handler]
    [GitspaceDetails.tsx] -- "Fetches Logs/State" --> [gitspace_Controller]
    [CDECreateGitspace.tsx] -- "Calls Create API" --> [Create_Action]
    
    [Create_Action] -- "Orchestrates creation" --> [gitspace_Service]
    [Action_Handler] -- "Triggers lifecycle actions" --> [gitspace_Service]
    
    [gitspace_Service] -- "CRUD Operations" --> [gitspaceConfigStore]
    [gitspace_Service] -- "Instance tracking" --> [gitspaceInstanceStore]
    [gitspace_Service] -- "Resource provisioning" --> [infraprovider_Service]
```

For details, see [Gitspace Architecture and Orchestration](#6.1).

**Sources**: [app/api/controller/gitspace/controller.go:29-60](), [app/api/controller/gitspace/create.go:71-75](), [app/api/controller/gitspace/action.go:37-41](), [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:112-160]()

## Gitspace Lifecycle and State Management

Gitspaces transition through states managed by `gitspace.Service` and tracked in `GitspaceInstance`. State transitions trigger events and orchestration operations.

**State Transition Flow:**
1. **Action Handler** ([app/api/controller/gitspace/action.go:80-107]()): Receives `start`, `stop`, or `reset` actions via `enum.GitspaceActionType`.
2. **Service Layer**: `gitspace.Service` methods like `StartGitspaceAction` or `StopGitspaceAction` trigger the underlying orchestration and emit events like `enum.GitspaceEventTypeGitspaceActionStart` [app/api/controller/gitspace/action.go:87]().
3. **State Mapping**: The `GetGitspaceState` function in [types/gitspace.go:129-158]() maps internal `GitspaceInstanceStateType` (e.g., `starting`, `running`, `cleaning`) to high-level `GitspaceStateType`.

For details, see [Gitspace Data Model and State Management](#6.2) and [Event-Driven Gitspace Operations](#6.6).

**Sources**: [app/api/controller/gitspace/action.go:80-107](), [types/gitspace.go:129-158](), [web/src/services/cde/index.tsx:38-77]()

## Infrastructure Provisioning System

The infrastructure layer provides compute resources. The system supports multiple provider types including `docker`, `harness_gcp`, and `harness_cloud` [web/src/services/cde/index.tsx:120]().

- **Resource Selection**: Handled via `SelectInfraProvider` components during creation [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:48]().
- **Provisioning**: The `createOrFindInfraProviderResource` method in the controller ensures compute resources are available before gitspace initialization [app/api/controller/gitspace/create.go:143-147]().
- **Monitoring**: Usage is tracked via `ResourceUsage` and `TotalTimeUsed` in the `GitspaceInstance` model [types/gitspace.go:79-81]().

For details, see [Infrastructure Provisioning System](#6.4).

**Sources**: [app/api/controller/gitspace/create.go:143-152](), [types/gitspace.go:70-95](), [web/src/services/cde/index.tsx:120-120]()

## IDE Integration and Access

Gitspace supports a wide variety of IDEs, including browser-based and desktop-based editors.

- **VS Code Web**: Accessed via a direct URL with a JWT token generated by the service [app/services/gitspace/find.go:165-177]().
- **Desktop IDEs**: Accessed via SSH commands stored in the instance [types/gitspace.go:75]().
- **AI-Native Editors**: Native support for `cursor` and `windsurf` via `enum.IDEType` [web/src/services/cde/index.tsx:109-110]().

For details, see [IDE Integration and Setup](#6.5).

**Sources**: [app/services/gitspace/find.go:154-177](), [web/src/services/cde/index.tsx:106-119](), [web/src/cde-gitness/constants/index.ts:76-100]()

## UI and User Workflows

The frontend provides a comprehensive interface for managing the Gitspace lifecycle:
- **Listing**: `ListGitspaces` displays status, resource usage, and action menus. It uses `getStatusColor` and `getStatusText` to represent the environment state [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:67-104]().
- **Creation**: `CDECreateGitspace` handles SCM selection (Harness Code, GitHub, GitLab, etc.), IDE choice, and automated name generation [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:75-160]().
- **Monitoring**: `GitspaceDetails` provides an `EventTimelineAccordion` and a `Logger` component for viewing live container logs [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:46-68]().

For details, see [Gitspace UI and User Workflows](#6.3).

**Sources**: [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:67-104](), [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:71-110](), [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:75-97]()

---

