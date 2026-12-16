<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 4 Model Gallery System · fetched 2026-11-19 -->

# Model Gallery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bump_strata.sh](.github/bump_strata.sh)
- [backend/go/strata/Makefile](backend/go/strata/Makefile)
- [backend/go/strata/README.md](backend/go/strata/README.md)
- [backend/go/strata/deepseek_helper_test.go](backend/go/strata/deepseek_helper_test.go)
- [backend/go/strata/deepseek_test.go](backend/go/strata/deepseek_test.go)
- [backend/go/strata/options.go](backend/go/strata/options.go)
- [backend/go/strata/pack.go](backend/go/strata/pack.go)
- [backend/go/strata/package.sh](backend/go/strata/package.sh)
- [backend/go/strata/run.sh](backend/go/strata/run.sh)
- [backend/go/strata/strata-engine](backend/go/strata/strata-engine)
- [backend/go/strata/strata.go](backend/go/strata/strata.go)
- [backend/go/strata/tokenizer_helper.py](backend/go/strata/tokenizer_helper.py)
- [core/cli/models.go](core/cli/models.go)
- [core/gallery/models.go](core/gallery/models.go)
- [core/gallery/models_test.go](core/gallery/models_test.go)
- [core/gallery/reinstall_after_delete_test.go](core/gallery/reinstall_after_delete_test.go)
- [core/gallery/strata_entries_test.go](core/gallery/strata_entries_test.go)
- [core/gallery/variants_install_test.go](core/gallery/variants_install_test.go)
- [core/http/react-ui/src/components/OperationCard.jsx](core/http/react-ui/src/components/OperationCard.jsx)
- [core/http/react-ui/src/contexts/OperationsContext.jsx](core/http/react-ui/src/contexts/OperationsContext.jsx)
- [core/http/react-ui/src/hooks/useOperations.js](core/http/react-ui/src/hooks/useOperations.js)
- [core/http/react-ui/src/utils/transferRate.js](core/http/react-ui/src/utils/transferRate.js)
- [core/http/react-ui/src/utils/transferRate.test.js](core/http/react-ui/src/utils/transferRate.test.js)
- [core/services/galleryop/artifact_progress_coalescer.go](core/services/galleryop/artifact_progress_coalescer.go)
- [core/services/galleryop/artifact_progress_coalescer_test.go](core/services/galleryop/artifact_progress_coalescer_test.go)
- [core/services/galleryop/models.go](core/services/galleryop/models.go)
- [core/services/galleryop/models_preload_test.go](core/services/galleryop/models_preload_test.go)
- [core/services/galleryop/reinstall_after_delete_test.go](core/services/galleryop/reinstall_after_delete_test.go)
- [gallery/index.yaml](gallery/index.yaml)
- [gallery/models/index.yaml](gallery/models/index.yaml)
- [scripts/build/strata-bump_test.sh](scripts/build/strata-bump_test.sh)

</details>



## Purpose and scope

The Model Gallery System connects catalog entries to LocalAI’s model and backend installation workflows. The model catalog includes metadata, downloadable files and SHA-256 values, and configuration overrides; `core/gallery` provides model discovery and resolution, while `core/services/galleryop` handles model management operations. [gallery/models/index.yaml:7-56]()[core/gallery/models.go:55-85]()[core/services/galleryop/models.go:31-40]()

The catalog files have different roles: `gallery/index.yaml` is a generated compatibility copy of `gallery/models/index.yaml`, and the repository documents the generation and stale-file checks. For details on catalog formats, backend registration, model configuration, installation, importers, and add-on packaging, see the child pages below. [gallery/index.yaml:1-5]()[gallery/models/index.yaml:1-6]()

Sources: [gallery/index.yaml:1-5](), [gallery/models/index.yaml:1-6](), [core/gallery/models.go:55-85](), [core/services/galleryop/models.go:31-40]()

---

## Gallery System Architecture

The model gallery path runs from catalog configuration through `AvailableGalleryModels` and model selection to installation. The CLI wires `galleryop.NewGalleryService` and calls `startup.InstallModelsWithOptions`; the service’s model handler delegates installation to its model manager and publishes operation status updates. [core/cli/models.go:96-108]()[core/cli/models.go:139-165]()[core/services/galleryop/models.go:91-120]()[core/services/galleryop/models.go:153-158]()

### Diagram: Model catalog to installation code

```mermaid
flowchart LR
    Catalog["gallery/models/index.yaml"] -->|"catalog entries"| Discovery["gallery.AvailableGalleryModels"]
    Discovery -->|"model selection"| CLI["core/cli/models.go:ModelsInstall.Run"]
    CLI -->|"service setup"| Service["galleryop.NewGalleryService"]
    CLI -->|"install request"| Startup["startup.InstallModelsWithOptions"]
    Service -->|"management operation"| Handler["GalleryService.modelHandlerLocked"]
    Handler -->|"install model"| Manager["g.modelManager.InstallModel"]
    Handler -->|"operation status"| Status["g.UpdateStatus"]
```

Sources: [gallery/models/index.yaml:1-10](), [core/cli/models.go:83-108](), [core/cli/models.go:139-165](), [core/services/galleryop/models.go:31-40](), [core/services/galleryop/models.go:91-120](), [core/services/galleryop/models.go:153-158]()

### Catalog and resolution

The model library entry shape includes fields such as `kind`, `id`, `version`, `description`, `license`, `tags`, and nested model data. In the runtime gallery package, `ModelConfig` represents model details used for download and installation, including files and prompt templates. For the full index schema and configuration behavior, see [Gallery Index Structure](#4.1) and [Model Configuration Files](#4.3). [gallery/models/index.yaml:7-10]()[core/gallery/models.go:55-85]()

A catalog entry can declare variants. `variantOptions` resolves each referenced entry, obtains its backend and tags, and includes the base entry as an option; `ResolveVariant` selects an entry for the host. For the resolution rules and index format, see [Gallery Index Structure](#4.1). [core/gallery/models.go:87-130]()[core/gallery/models.go:181-185]()

Sources: [gallery/models/index.yaml:7-10](), [core/gallery/models.go:55-85](), [core/gallery/models.go:87-130](), [core/gallery/models.go:181-185]()

### Installation and management

The CLI accepts model and backend gallery configuration, constructs a gallery service, and invokes `startup.InstallModelsWithOptions`. The service tracks operation status and download progress, and its model handler calls `InstallModel` for installs. The CLI also exposes controls for pre-download scanning, backend integrity requirements, backend-gallery autoloading, and variant selection. For details, see [Installation and Update Process](#4.4). [core/cli/models.go:23-48]()[core/cli/models.go:96-108]()[core/cli/models.go:153-165]()[core/services/galleryop/models.go:91-120]()[core/services/galleryop/models.go:153-158]()

Sources: [core/cli/models.go:23-48](), [core/cli/models.go:96-108](), [core/cli/models.go:153-165](), [core/services/galleryop/models.go:91-120](), [core/services/galleryop/models.go:153-158]()

## Sub-Topics and Child Pages

### 4.1 Gallery Index Structure

The model catalog’s entries carry identifiers, versions, descriptive metadata, policy, and model payload data. The legacy `gallery/index.yaml` describes itself as generated from the model library; see [Gallery Index Structure](#4.1) for the schema and generation details. [gallery/models/index.yaml:1-10]()[gallery/models/index.yaml:32-59]()[gallery/index.yaml:1-5]()

Sources: [gallery/models/index.yaml:1-10](), [gallery/models/index.yaml:32-59](), [gallery/index.yaml:1-5]()

### 4.2 Backend Registry

The CLI accepts backend-gallery configuration alongside model galleries and passes it into the installation workflow. See [Backend Registry](#4.2) for the backend catalog structure and hardware target resolution. [core/cli/models.go:23-27]()[core/cli/models.go:113-120]()[core/cli/models.go:159-165]()

Sources: [core/cli/models.go:23-27](), [core/cli/models.go:113-120](), [core/cli/models.go:159-165]()

### 4.3 Model Configuration Files

`ModelConfig` holds model details such as description, license, URLs, files, and prompt templates; catalog entries can also include configuration overrides such as backend, parameters, and templates. See [Model Configuration Files](#4.3) for the YAML format and field behavior. [core/gallery/models.go:55-85]()[gallery/models/index.yaml:63-90]()

Sources: [core/gallery/models.go:55-85](), [gallery/models/index.yaml:63-90]()

### 4.4 Installation and Update Process

The CLI creates a `GalleryService` and invokes the startup installation workflow. During model management, the service updates operation status, bridges download progress, and calls the model manager to install the selected model. See [Installation and Update Process](#4.4) for asynchronous operations and integrity checks. [core/cli/models.go:96-108]()[core/cli/models.go:159-165]()[core/services/galleryop/models.go:91-120]()[core/services/galleryop/models.go:153-158]()

Sources: [core/cli/models.go:96-108](), [core/cli/models.go:159-165](), [core/services/galleryop/models.go:91-120](), [core/services/galleryop/models.go:153-158]()

### 4.5 Model Importers

Model importers are covered in [Model Importers](#4.5), including supported source ecosystems and how to extend importer behavior.

Sources: [core/cli/models.go:144-157]()

### 4.6 Add-on Gallery and Packaging

Add-on catalog and packaging details are covered in [Add-on Gallery and Packaging](#4.6).

Sources: [core/cli/models.go:23-27]()

---

## Linking Natural and Code Entity Spaces

The following diagrams map the system concepts to the code entities and files named in the available sources.

### Diagram: Catalog concepts and model-management entities

```mermaid
flowchart LR
    ModelCatalog["Model catalog"] -->|"stored as"| IndexFile["gallery/models/index.yaml"]
    CompatibilityCopy["Generated compatibility index"] -->|"stored as"| LegacyIndex["gallery/index.yaml"]
    ModelDiscovery["Model discovery"] -->|"implemented by"| AvailableModels["gallery.AvailableGalleryModels"]
    ModelEntry["Model entry details"] -->|"represented by"| ModelConfig["gallery.ModelConfig"]
    ModelInstallation["Model installation"] -->|"invoked by"| InstallWorkflow["startup.InstallModelsWithOptions"]
    InstallWorkflow -->|"managed by"| GalleryService["galleryop.NewGalleryService"]
    GalleryService -->|"handles operation in"| ModelHandler["GalleryService.modelHandlerLocked"]
```

Sources: [gallery/models/index.yaml:1-10](), [gallery/index.yaml:1-5](), [core/cli/models.go:139-165](), [core/cli/models.go:96-108](), [core/gallery/models.go:55-85](), [core/services/galleryop/models.go:31-40]()

### Diagram: Installation request and progress entities

```mermaid
flowchart TB
    CLICommand["ModelsInstall.Run"] -->|"builds"| Service["galleryop.NewGalleryService"]
    CLICommand -->|"starts"| Workflow["startup.InstallModelsWithOptions"]
    Workflow -->|"drives"| Handler["GalleryService.modelHandlerLocked"]
    Handler -->|"installs through"| Manager["g.modelManager.InstallModel"]
    Handler -->|"emits"| ProgressBridge["newArtifactProgressBridge"]
    ProgressBridge -->|"updates"| OperationStatus["g.UpdateStatus"]
    CLICommand -->|"reports CLI progress"| ProgressCallback["progressCallback"]
```

Sources: [core/cli/models.go:83-108](), [core/cli/models.go:123-165](), [core/services/galleryop/models.go:40-40](), [core/services/galleryop/models.go:99-120](), [core/services/galleryop/models.go:153-158]()

---

## Child Pages

- [Gallery Index Structure](#4.1) — Format and schema of the model catalog, including metadata, overrides, and configuration.
- [Backend Registry](#4.2) — Backend catalog structure, capability mappings, and hardware target resolution.
- [Model Configuration Files](#4.3) — YAML model configuration, including templates, parameters, and backend-specific options.
- [Installation and Update Process](#4.4) — Installation workflow, progress tracking, and integrity checks.
- [Model Importers](#4.5) — Model detection and import from HuggingFace, OCI, and Ollama, plus importer extension points.
- [Add-on Gallery and Packaging](#4.6) — Add-on catalog, package format, verification, and CI workflow.

---

