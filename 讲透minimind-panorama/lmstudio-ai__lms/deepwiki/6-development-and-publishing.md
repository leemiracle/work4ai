<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 6 Development and Publishing · fetched 2026-11-26 -->

# Development and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cliPref.ts](src/cliPref.ts)
- [src/findProjectFolder.ts](src/findProjectFolder.ts)
- [src/lmstudioPaths.ts](src/lmstudioPaths.ts)
- [src/subcommands/create.ts](src/subcommands/create.ts)
- [src/subcommands/dev/DenoPluginProcess.ts](src/subcommands/dev/DenoPluginProcess.ts)
- [src/subcommands/dev/NodePluginProcess.ts](src/subcommands/dev/NodePluginProcess.ts)
- [src/subcommands/dev/PluginProcess.ts](src/subcommands/dev/PluginProcess.ts)
- [src/subcommands/dev/index.ts](src/subcommands/dev/index.ts)
- [src/subcommands/importCmd.ts](src/subcommands/importCmd.ts)
- [src/subcommands/push.ts](src/subcommands/push.ts)

</details>



The LM Studio development and publishing system provides a complete workflow for creating, validating, and distributing artifacts to LM Studio Hub. Artifacts include plugins, virtual models, and other extensions that enhance LM Studio functionality. The workflow is built around four core commands: `lms create`, `lms push`, `lms clone`, and `lms login`.

The system supports multiple artifact types with manifest-based validation and dependency resolution. For detailed information on specific commands, see the child pages of this section.

## Development and Publishing Workflow

The artifact development and publishing workflow consists of project creation, local development, authentication, and distribution. Each phase is managed by dedicated CLI commands that interact with external systems.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Project Creation"
        CreateCmd["lms create"]
        CreateCmd --> GetScaffolds["getScaffolds()"]
        GetScaffolds --> ScaffoldsManifest["scaffolds-manifest.lmstudio.ai"]
        CreateCmd --> CreateWithScaffold["createWithScaffold()"]
        CreateWithScaffold --> LocalFiles["Local Project Files"]
    end
    
    subgraph "Local Development"
        LocalFiles --> DevLoop["Edit manifest.json<br/>or model.yaml"]
        DevLoop --> DevCmd["lms dev"]
        DevCmd --> PluginRunner["Node/Deno RunnerWatcher"]
    end
    
    subgraph "Authentication"
        LoginCmd["lms login"]
        LoginCmd --> EnsureAuthenticated["ensureAuthenticated()"]
        LoginCmd --> PreAuthKeys["loginWithPreAuthenticatedKeys()"]
        EnsureAuthenticated --> AuthURL["Open browser for OAuth"]
        PreAuthKeys --> StoreKeys["Store credentials"]
    end
    
    subgraph "Publishing"
        PushCmd["lms push"]
        PushCmd --> MaybeGenerateManifest["maybeGenerateManifestJson()"]
        MaybeGenerateManifest --> ValidateManifest["artifactManifestSchema.parse()"]
        ValidateManifest --> GetFileList["getLocalArtifactFileList()"]
        GetFileList --> PushArtifact["client.repository.pushArtifact()"]
        PushArtifact --> HubRegistry["LM Studio Hub Registry"]
    end
    
    subgraph "Distribution"
        CloneCmd["lms clone"]
        CloneCmd --> ParseIdentifier["artifactIdentifierParser()"]
        ParseIdentifier --> DownloadArtifact["client.repository.downloadArtifact()"]
        HubRegistry --> DownloadArtifact
        DownloadArtifact --> ClonedProject["Cloned Project"]
    end
```

Sources: [src/subcommands/create.ts:85-141](), [src/subcommands/push.ts:84-132](), [src/subcommands/dev/index.ts:53-76]()

## Artifact Manifest System

All artifacts require a `manifest.json` file validated against `artifactManifestSchema` from `@lmstudio/lms-shared-types` [src/subcommands/push.ts:100](). The manifest defines artifact metadata, dependencies, and type-specific configuration.

### Manifest Schema Types

```mermaid
graph TB
    ArtifactManifest["artifactManifestSchema"]
    
    subgraph "Plugin Manifest"
        PluginType["type: 'plugin'"]
        PluginRunner["runner: 'ecmascript' | 'node' | 'deno'"]
        PluginOwner["owner: string"]
        PluginName["name: string"]
    end
    
    subgraph "Model Manifest"
        ModelType["type: 'model'"]
        ModelOwner["owner: string"]
        ModelName["name: string"]
        ModelDeps["dependencies: ArtifactDependency[]"]
    end
    
    subgraph "Generation from YAML"
        ModelYaml["model.yaml"]
        VirtualModelDef["virtualModelDefinitionSchema"]
        GenerateManifest["generateManifestJsonFromModelYaml()"]
    end
    
    ArtifactManifest --> PluginType
    ArtifactManifest --> ModelType
    
    ModelYaml --> VirtualModelDef
    VirtualModelDef --> GenerateManifest
    GenerateManifest --> ArtifactManifest
```

### Manifest Validation Process

The `push` command validates manifests before uploading:

1.  **YAML Conversion**: Checks for `model.yaml` and generates `manifest.json` if found [src/subcommands/push.ts:161-167]().
2.  **Schema Validation**: Parses `manifest.json` using `artifactManifestSchema` [src/subcommands/push.ts:100]().
3.  **Owner Check**: Ensures the `owner` field is not set to "local" [src/subcommands/push.ts:104-110]().
4.  **File Collection**: Gathers local files via `client.repository.getLocalArtifactFileList(projectPath)` [src/subcommands/push.ts:114]().

| Artifact Type | Manifest Source | Key Code Entity |
| :--- | :--- | :--- |
| **Plugin** | `manifest.json` | `pluginManifestSchema` [src/subcommands/dev/index.ts:6]() |
| **Virtual Model** | `model.yaml` | `virtualModelDefinitionSchema` [src/subcommands/push.ts:16]() |

Sources: [src/subcommands/push.ts:95-115](), [src/subcommands/push.ts:161-167](), [src/subcommands/push.ts:192-200]()

## Core Development Workflows

### Project Creation
The `lms create` command [src/subcommands/create.ts:78-81]() scaffolds new projects by fetching templates from a remote manifest [src/subcommands/create.ts:68](). It uses an interactive prompt system [src/subcommands/create.ts:143-178]() to collect user arguments and a `Replacer` class [src/subcommands/create.ts:180-194]() to perform variable substitution in template files.
For details, see [Project Creation](#6.1).

### Plugin Development
The `lms dev` command [src/subcommands/dev/index.ts:26-28]() manages the lifecycle of a plugin during development. It supports both Node.js and Deno runtimes via `NodePluginProcess` [src/subcommands/dev/NodePluginProcess.ts:7]() and `DenoPluginProcess` [src/subcommands/dev/DenoPluginProcess.ts:7](). The command establishes a hot-reload loop using `RunnerWatcher` classes such as `NodePluginRunnerWatcher` and `DenoPluginRunnerWatcher` [src/subcommands/dev/index.ts:157-175]().
For details, see [Plugin Development](#6.4).

### Publishing and Distribution
Publishing is handled by `lms push` [src/subcommands/push.ts:49-51](), which uploads artifacts to the LM Studio Hub after ensuring the user is authenticated [src/subcommands/push.ts:112](). Conversely, `lms clone` allows users to download existing artifacts from the Hub to a local directory. The CLI also provides `lms import` [src/subcommands/importCmd.ts:68-70]() to bring external model files (e.g., `.gguf`) into the LM Studio models directory [src/lmstudioPaths.ts:18]().
For details, see [Publishing Artifacts](#6.2) and [Cloning and Authentication](#6.3).

## Authentication System

Authentication is a prerequisite for publishing and accessing private artifacts. The `lms login` command manages this state by interacting with the Hub.

### Authentication State and Paths

The CLI stores and retrieves credentials and preferences from internal paths within the LM Studio home directory:

| Path Constant | Purpose | File Path |
| :--- | :--- | :--- |
| `lmsKey2Path` | Authentication keys | `~/.lmstudio/.internal/lms-key-2` [src/lmstudioPaths.ts:6]() |
| `cliPrefPath` | CLI preferences | `~/.lmstudio/.internal/cli-pref.json` [src/lmstudioPaths.ts:7]() |
| `pluginsFolderPath` | Local plugin storage | `~/.lmstudio/extensions/plugins` [src/lmstudioPaths.ts:5]() |

The `getCliPref` function [src/cliPref.ts:16]() initializes the `SimpleFileData` [src/cliPref.ts:24]() used to manage these persistent settings.

Sources: [src/lmstudioPaths.ts:1-20](), [src/cliPref.ts:6-32]()

---

