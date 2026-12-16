<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 16 Web UI System · fetched 2026-11-19 -->

# Web UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/app/jobs/new/SimpleJob.tsx](ui/src/app/jobs/new/SimpleJob.tsx)
- [ui/src/app/jobs/new/jobConfig.ts](ui/src/app/jobs/new/jobConfig.ts)
- [ui/src/app/layout.tsx](ui/src/app/layout.tsx)
- [ui/src/components/SampleControlImage.tsx](ui/src/components/SampleControlImage.tsx)
- [ui/src/components/SampleImageCard.tsx](ui/src/components/SampleImageCard.tsx)
- [ui/src/components/SampleImageViewer.tsx](ui/src/components/SampleImageViewer.tsx)
- [ui/src/components/SampleImages.tsx](ui/src/components/SampleImages.tsx)
- [ui/src/components/formInputs.tsx](ui/src/components/formInputs.tsx)
- [ui/src/docs.tsx](ui/src/docs.tsx)
- [ui/src/types.ts](ui/src/types.ts)
- [version.py](version.py)

</details>



The Web UI system provides a browser-based interface for configuring and managing diffusion model training jobs, datasets, and viewing results. This system translates user interactions into structured `JobConfig` objects that are serialized to YAML format and passed to the job execution framework.

For information about the underlying job execution system, see [Job Execution Framework](#3). For details on the YAML configuration structure, see [YAML Configuration Files](#2.2).

## System Architecture

The Web UI is a Next.js application [ui/package.json:18]() built with TypeScript, Tailwind CSS, and Headless UI. The configuration interface centers around the `SimpleJob` component, which dynamically adapts based on model architecture selection. The UI communicates with a backend worker and file server [ui/package.json:6-8]() that interact with an SQLite database via Prisma [ui/package.json:13]().

### UI Component to Code Entity Mapping
The following diagram bridges the visual UI elements to their corresponding code entities and state management.

```mermaid
graph TB
    subgraph "React Components [ui/src/components]"
        SimpleJob["SimpleJob.tsx [ui/src/app/jobs/new/SimpleJob.tsx]<br/>Main Configuration Form"]
        FormInputs["formInputs.tsx [ui/src/components/formInputs.tsx]<br/>TextInput, NumberInput<br/>SelectInput, Checkbox"]
        Card["Card.tsx [ui/src/components/Card.tsx]<br/>Section Container"]
        DocModal["DocModal [ui/src/components/DocModal.tsx]<br/>Help Documentation"]
        Sidebar["Sidebar.tsx [ui/src/components/Sidebar.tsx]<br/>Navigation & Status"]
        SampleImages["SampleImages.tsx [ui/src/components/SampleImages.tsx]<br/>Sample Gallery"]
        SampleImageCard["SampleImageCard.tsx [ui/src/components/SampleImageCard.tsx]<br/>Individual Sample Display"]
        SampleImageViewer["SampleImageViewer.tsx [ui/src/components/SampleImageViewer.tsx]<br/>Full-screen Sample Viewer"]
        AudioPlayer["AudioPlayer.tsx [ui/src/components/AudioPlayer.tsx]<br/>Audio Playback"]
        SampleControlImage["SampleControlImage.tsx [ui/src/components/SampleControlImage.tsx]<br/>Control Image Display"]
    end
    
    subgraph "Configuration System [ui/src/app/jobs/new]"
        JobConfig_T["JobConfig Interface<br/>ui/src/types.ts:315"]
        ModelArch_I["ModelArch Interface<br/>options.ts"]
        Options_L["modelArchs List<br/>options.ts"]
        Defaults_O["defaultJobConfig<br/>jobConfig.ts:38"]
        Migration_F["migrateJobConfig()<br/>jobConfig.ts:127"]
    end
    
    subgraph "Backend Integration"
        API["/api/jobs<br/>REST Endpoints"]
        PrismaClient["Prisma Client<br/>ui/cron/prisma.ts"]
        DB["aitk_db.db<br/>SQLite Database"]
        FileServer["fileServer.ts<br/>/api/img, /api/files"]
    end
    
    SimpleJob --> FormInputs
    SimpleJob --> Card
    FormInputs --> DocModal
    
    SimpleJob --> JobConfig_T
    
    Options_L --> ModelArch_I
    ModelArch_I --> SimpleJob
    Defaults_O --> JobConfig_T
    JobConfig_T --> Migration_F
    
    API --> PrismaClient
    PrismaClient --> DB
    SampleImages --> SampleImageCard
    SampleImageCard --> SampleImageViewer
    SampleImageViewer --> AudioPlayer
    SampleImageViewer --> SampleControlImage
    SampleImageCard --> FileServer
    SampleImageViewer --> FileServer
```

**Sources:** [ui/src/app/jobs/new/SimpleJob.tsx:52-63](), [ui/src/types.ts:315-321](), [ui/src/app/jobs/new/jobConfig.ts:38-125](), [ui/src/components/formInputs.tsx:34-102](), [ui/package.json:13-19](), [ui/src/components/SampleImages.tsx:1-5](), [ui/src/components/SampleImageCard.tsx:1-18](), [ui/src/components/SampleImageViewer.tsx:1-32](), [ui/src/components/AudioPlayer.tsx](), [ui/src/components/SampleControlImage.tsx]()

### Navigation and Routing

The UI is organized into functional areas via the `Sidebar` navigation [ui/src/app/layout.tsx:57]().

| Route | Purpose | Key Components |
|-------|---------|----------------|
| `/dashboard` | High-level overview of system status. | `Dashboard` |
| `/jobs/new` | Create/edit training jobs via `SimpleJob`. | `SimpleJob`, `jobConfig.ts` |
| `/jobs` | View job queue and history. | `JobsTable`, `ActiveJobWidget` |
| `/datasets` | Manage training images, captions, and folders. | `DatasetsPage`, `CaptionDatasetModal` |
| `/settings` | Configure global paths like `TRAINING_FOLDER`. | `SettingsPage` |

**Sources:** [ui/src/app/layout.tsx:56-69](), [ui/src/app/jobs/new/SimpleJob.tsx:52-63]()

## JobConfig Type System

The configuration state is represented by the `JobConfig` TypeScript interface, providing compile-time type safety and structure validation that mirrors the Python backend's dataclasses.

### Data Structure Hierarchy
The following diagram maps the `JobConfig` hierarchy to the specific interfaces defined in the codebase.

```mermaid
graph TB
    JobConfig["JobConfig [ui/src/types.ts:315]"]
    ConfigObject["ConfigObject [ui/src/types.ts:305]"]
    ProcessConfig["ProcessConfig [ui/src/types.ts:271]"]
    
    ModelConfig["ModelConfig [ui/src/types.ts:199]<br/>name_or_path, arch, quantize"]
    TrainConfig["TrainConfig [ui/src/types.ts:156]<br/>batch_size, steps, lr, optimizer"]
    NetworkConfig["NetworkConfig [ui/src/types.ts:86]<br/>type, linear, conv, lokr"]
    DatasetConfig["DatasetConfig [ui/src/types.ts:108]<br/>folder_path, resolution, controls"]
    SaveConfig["SaveConfig [ui/src/types.ts:100]<br/>dtype, save_every, format"]
    SampleConfig["SampleConfig [ui/src/types.ts:240]<br/>sampler, samples[]"]
    
    JobConfig --> ConfigObject
    ConfigObject --> ProcessConfig
    
    ProcessConfig --> ModelConfig
    ProcessConfig --> TrainConfig
    ProcessConfig --> NetworkConfig
    ProcessConfig --> DatasetConfig
    ProcessConfig --> SaveConfig
    ProcessConfig --> SampleConfig
```

**Sources:** [ui/src/types.ts:86-321]()

### Job Configuration Interface
The `SimpleJob` component manages the primary job creation interface. It utilizes `defaultJobConfig` [ui/src/app/jobs/new/jobConfig.ts:38-125]() as a baseline and applies `migrateJobConfig` [ui/src/app/jobs/new/jobConfig.ts:127-168]() to ensure backward compatibility, such as upgrading `ui_trainer` to `diffusion_trainer` [ui/src/app/jobs/new/jobConfig.ts:146-148]().

For details, see [Job Configuration Interface](#16.1).

**Sources:** [ui/src/app/jobs/new/SimpleJob.tsx:52-63](), [ui/src/app/jobs/new/jobConfig.ts:38-168]()

## Model Architecture Adaptation

The Web UI dynamically adapts its form fields based on the selected `ModelArch`.

- **Disable Sections**: Prevents configuration of irrelevant features based on `modelArch.disableSections` [ui/src/app/jobs/new/SimpleJob.tsx:72-81]().
- **Additional Sections**: Enables specialized features like `model.multistage` or `model.low_vram` [ui/src/app/jobs/new/SimpleJob.tsx:123-135]().
- **Accuracy Recovery Adapters**: Provides grouped quantization options that combine `qtype` with specific LoRA/LoKr adapters to mitigate quality loss [ui/src/app/jobs/new/SimpleJob.tsx:160-199]().

For details, see [Model Architecture Adaptation](#16.2).

**Sources:** [ui/src/app/jobs/new/SimpleJob.tsx:72-199]()

## Sample Visualization System

The UI includes a system for viewing training progress through generated samples.

- **Sample Tagging**: Architectures can define `sampleTags` to provide structured prompt editing [ui/src/app/jobs/new/SimpleJob.tsx:86-121]().
- **Control Images**: Supports configuring `ctrl_img` for models that require spatial conditioning [ui/src/types.ts:232]().
- **Lazy Loading**: `SampleImageCard` uses `IntersectionObserver` to lazy load images, videos, and text samples, optimizing performance for large sample sets [ui/src/components/SampleImageCard.tsx:65-139]().
- **Multimedia Support**: `SampleImageCard` and `SampleImageViewer` handle various media types including images, videos (`isVideo`), audio (`isAudio`), and text (`isText`) [ui/src/components/SampleImageCard.tsx:40-42](), [ui/src/components/SampleImageViewer.tsx:11]().
- **ZIP Download**: Users can download all samples for a job as a ZIP archive via the `/api/zip` endpoint [ui/src/components/SampleImages.tsx:29-49]().

For details, see [Sample Visualization System](#16.3).

**Sources:** [ui/src/app/jobs/new/SimpleJob.tsx:86-121](), [ui/src/types.ts:222-238](), [ui/src/components/SampleImageCard.tsx:40-139](), [ui/src/components/SampleImageViewer.tsx:11](), [ui/src/components/SampleImages.tsx:29-49]()

## Job Management and Queuing

Jobs are managed through the database and monitored via the UI.

- **Hardware Monitoring**: The UI monitors GPU and CPU utilization via `MonitorSample` and `GpuInfo` [ui/src/types.ts:30-76]().
- **GPU Selection**: The UI allows targeting specific GPUs for training [ui/src/docs.tsx:16-24]().

For details, see [Job Management and Queuing](#16.4).

**Sources:** [ui/src/types.ts:30-76](), [ui/src/docs.tsx:16-24]()

## Dataset Management Interface

The dataset management system allows users to prepare data and configure how it is ingested during training.

- **Dataset Configuration**: Managed via `DatasetConfig`, including paths, resolution, and augmentation settings like `flip_x` and `flip_y` [ui/src/types.ts:108-137]().
- **Multimedia Support**: Specific options for video (`num_frames`, `shrink_video_to_frames`) and audio (`do_audio`, `audio_normalize`) are available [ui/src/types.ts:122-131]().
- **Trigger Words**: The UI supports automatic trigger word insertion via the `[trigger]` placeholder [ui/src/docs.tsx:25-44]().

For details, see [Dataset Management Interface](#16.5).

**Sources:** [ui/src/types.ts:108-137](), [ui/src/docs.tsx:25-44](), [ui/src/app/layout.tsx:66]()

## Form Input Components

The Web UI uses a set of reusable form components in `formInputs.tsx` that provide consistent styling and integrated help documentation.

- **TextInput / TextAreaInput**: Standard text entry with optional `suffix` and integrated `openDoc` help links [ui/src/components/formInputs.tsx:34-148]().
- **NumberInput**: Handles constraints (`min`, `max`) and maintains internal string state to allow partial numeric inputs [ui/src/components/formInputs.tsx:159-212]().
- **Documentation Integration**: Components use a `docKey` to look up help text in `docs.tsx` [ui/src/components/formInputs.tsx:48-50]().

**Sources:** [ui/src/components/formInputs.tsx:34-212](), [ui/src/docs.tsx:5-156]()

---

