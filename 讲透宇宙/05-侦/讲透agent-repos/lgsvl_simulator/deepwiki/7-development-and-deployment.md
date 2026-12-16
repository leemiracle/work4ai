<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 7 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Database/Providers/UnityDatabaseProvider.cs](Assets/Scripts/Database/Providers/UnityDatabaseProvider.cs)
- [Assets/Scripts/Editor/Apollo.cs](Assets/Scripts/Editor/Apollo.cs)
- [Assets/Scripts/Editor/Autoware.cs](Assets/Scripts/Editor/Autoware.cs)
- [Assets/Scripts/Editor/Autoware.cs.meta](Assets/Scripts/Editor/Autoware.cs.meta)
- [Assets/Scripts/Editor/AutowareMapTool.cs](Assets/Scripts/Editor/AutowareMapTool.cs)
- [Assets/Scripts/Editor/AutowareMapTool.cs.meta](Assets/Scripts/Editor/AutowareMapTool.cs.meta)
- [Assets/Scripts/Editor/Check.cs](Assets/Scripts/Editor/Check.cs)
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs.meta](Assets/Scripts/Editor/OpenDriveMapExporter.cs.meta)
- [Assets/Scripts/Editor/PointCloudExport.cs.meta](Assets/Scripts/Editor/PointCloudExport.cs.meta)
- [Assets/Scripts/Editor/SimulatorManagerEditor.cs](Assets/Scripts/Editor/SimulatorManagerEditor.cs)
- [Assets/Scripts/Editor/SpatialIndex.cs](Assets/Scripts/Editor/SpatialIndex.cs)
- [Assets/Scripts/Editor/SpatialIndex.cs.meta](Assets/Scripts/Editor/SpatialIndex.cs.meta)
- [Assets/Scripts/Map/MapAnnotationTool.cs](Assets/Scripts/Map/MapAnnotationTool.cs)
- [Jenkins/Dockerfile](Jenkins/Dockerfile)
- [Jenkins/Jenkinsfile](Jenkins/Jenkinsfile)
- [Jenkins/Jenkinsfile-Bundles](Jenkins/Jenkinsfile-Bundles)
- [Jenkins/Jenkinsfile-Bundles-Release](Jenkins/Jenkinsfile-Bundles-Release)
- [Jenkins/Jenkinsfile-Release](Jenkins/Jenkinsfile-Release)
- [Jenkins/README.md](Jenkins/README.md)
- [Jenkins/build-bundles.sh](Jenkins/build-bundles.sh)
- [Jenkins/build-simulator.sh](Jenkins/build-simulator.sh)
- [Jenkins/docker-compose.yml](Jenkins/docker-compose.yml)
- [Jenkins/upload-bundles-wise.sh](Jenkins/upload-bundles-wise.sh)
- [Jenkins/upload-bundles.sh](Jenkins/upload-bundles.sh)
- [config.yml.template](config.yml.template)

</details>



This document describes the development and deployment infrastructure used for building, testing, and releasing the SVL Simulator. It covers the CI/CD pipeline architecture, build processes for different platforms, quality assurance procedures, and deployment workflows. For information about specific asset management systems, see [Asset Management](#6).

## CI/CD Pipeline Architecture

The SVL Simulator uses Jenkins for continuous integration and deployment, with Docker containers to ensure consistent build environments. The pipeline automates building, testing, and deploying the simulator across multiple platforms.

### Workflow Overview

```mermaid
flowchart TD
    subgraph "Source Control"
        Git["Git Repository"]
    end

    subgraph "Jenkins Pipeline"
        Checkout["Repository Checkout"]
        ExternalAssets["External Assets Checkout"]
        DockerBuild["Docker Image Build"]
        Check["Code Quality Check"]
        Test["Unit Tests"]
        BuildWin["Windows Build"]
        BuildLinux["Linux Build"]
        BuildMac["macOS Build"]
        BuildBundles["Asset Bundles Build"]
        UploadS3["S3 Upload"]
        UploadECR["ECR Upload"]
    end

    subgraph "Artifacts"
        SimulatorZip["Simulator Zip Files"]
        AssetBundles["Asset Bundles"]
        DockerImages["Docker Images"]
    end

    Git --> Checkout
    Checkout --> ExternalAssets
    ExternalAssets --> DockerBuild
    DockerBuild --> Check
    Check --> Test
    Test --> BuildWin
    Test --> BuildLinux
    Test --> BuildMac
    BuildWin --> SimulatorZip
    BuildLinux --> SimulatorZip
    BuildMac --> SimulatorZip
    BuildLinux --> DockerImages
    DockerBuild --> BuildBundles
    BuildBundles --> AssetBundles
    AssetBundles --> UploadS3
    SimulatorZip --> UploadECR
```

Sources: [Jenkins/Jenkinsfile:44-392](), [Jenkins/Jenkinsfile-Release:44-314]()

### Jenkins Job Types

The CI/CD system includes multiple Jenkins job types for different purposes:

| Job Type | Description | Primary Jenkinsfile |
|----------|-------------|---------------------|
| Regular Build | Builds simulator for testing branches | Jenkinsfile |
| Release Build | Builds official releases from tags | Jenkinsfile-Release |
| Asset Bundles | Builds environment and vehicle bundles | Jenkinsfile-Bundles |
| Release Bundles | Builds bundles for official releases | Jenkinsfile-Bundles-Release |

Sources: [Jenkins/Jenkinsfile:44-392](), [Jenkins/Jenkinsfile-Release:44-314](), [Jenkins/Jenkinsfile-Bundles:3-427](), [Jenkins/Jenkinsfile-Bundles-Release:3-429]()

## Build Environment

The build environment is defined using Docker, ensuring consistency across different build machines and developers.

### Docker Container Configuration

```mermaid
flowchart TD
    subgraph "Docker Image Layers"
        Unity["Unity Base Image<br>unityci/editor"]
        Dependencies["Dependencies Layer<br>Vulkan, Tools, Utilities"]
        Simulator["Simulator Build Image<br>with Unity and Tools"]
    end

    subgraph "Docker Compose Services"
        BuildSimulator["build-simulator<br>Simulator builds"]
        BuildBundles["build-bundles<br>Asset bundles"]
        UploadBundles["upload-bundles<br>S3 upload"]
        UploadBundlesWise["upload-bundles-wise<br>WISE upload"]
        AwsCli["aws-cli<br>AWS operations"]
    end

    Unity --> Dependencies
    Dependencies --> Simulator
    Simulator --> BuildSimulator
    Simulator --> BuildBundles
    AwsCli --> UploadBundles
    AwsCli --> UploadBundlesWise
```

The build uses a custom Docker image extending the Unity CI editor image with additional dependencies required for building the simulator. The Docker image includes:

- Unity Editor (specified version, currently 2020.3.19f1)
- Vulkan libraries and drivers for graphics rendering
- Code signing tools
- AWS CLI for uploading artifacts

Sources: [Jenkins/Dockerfile:1-76](), [Jenkins/docker-compose.yml:1-110]()

## Build Process

### Platform Builds

The build system supports generating simulator builds for multiple platforms:

```mermaid
sequenceDiagram
    participant Jenkins
    participant Docker as "Docker Container"
    participant Unity as "Unity Editor"
    participant Storage

    Jenkins->>Docker: Run build-simulator container
    Docker->>Unity: Fetch Unity license
    Docker->>Unity: Execute build script
    Unity->>Unity: Build player for platform
    Note over Unity: Windows, Linux, or macOS
    Unity->>Storage: Save build artifacts
    Docker->>Storage: Package as ZIP
    Docker->>Jenkins: Archive artifacts
```

For each supported platform, the build system:

1. Sets up the Docker container with necessary environment
2. Fetches a Unity license
3. Builds the simulator for the target platform
4. Signs the executable (for Windows builds)
5. Packages the build into a ZIP file
6. Archives the artifact in Jenkins

Sources: [Jenkins/build-simulator.sh:1-298](), [Jenkins/Jenkinsfile:255-312]()

### Asset Bundle Building

Asset bundles (environments, vehicles, sensors, and bridges) are built separately from the main simulator:

```mermaid
flowchart TD
    subgraph "Asset Repository Checkouts"
        EnvRepos["Environment Repositories"]
        VehicleRepos["Vehicle Repositories"]
        SensorRepos["Sensor Repositories"]
        BridgeRepos["Bridge Repositories"]
    end

    subgraph "Build Process"
        PrepAssets["Prepare Asset Sources"]
        BuildAssetBundle["Build Individual Bundles"]
        PackageBundles["Package Asset Bundles"]
    end

    subgraph "Deployment"
        S3Upload["Upload to S3"]
        WiseUpload["Upload to WISE Platform"]
    end

    EnvRepos --> PrepAssets
    VehicleRepos --> PrepAssets
    SensorRepos --> PrepAssets
    BridgeRepos --> PrepAssets
    
    PrepAssets --> BuildAssetBundle
    BuildAssetBundle --> PackageBundles
    PackageBundles --> S3Upload
    PackageBundles --> WiseUpload
```

The asset building process:
1. Checks out external repositories containing asset source files
2. Processes each asset individually through Unity
3. Creates asset bundles that can be loaded dynamically by the simulator
4. Uploads bundles to S3 and/or the WISE platform

Sources: [Jenkins/build-bundles.sh:1-229](), [Jenkins/Jenkinsfile-Bundles:70-227](), [Jenkins/upload-bundles.sh:1-42](), [Jenkins/upload-bundles-wise.sh:1-97]()

## Quality Assurance

### Code Quality Checks

The simulator uses automated checks to ensure code quality and proper organization:

```mermaid
flowchart LR
    subgraph "Quality Checks"
        FolderStructure["Folder Structure Validation"]
        FileNaming["File Naming Conventions"]
        MetaFiles["Unity Meta Files Check"]
        CodeHeaders["License Headers Check"]
        PluginChecks["Plugin Organization"]
        AssetDependencies["Asset Dependencies"]
    end

    Code["Source Code"] --> FolderStructure
    Code --> FileNaming
    Code --> MetaFiles
    Code --> CodeHeaders
    Code --> PluginChecks
    Code --> AssetDependencies
    
    FolderStructure --> Report["HTML Report"]
    FileNaming --> Report
    MetaFiles --> Report
    CodeHeaders --> Report
    PluginChecks --> Report
    AssetDependencies --> Report
```

The automated checks verify:
- Proper folder structure according to Unity conventions
- File naming (no spaces, proper extensions)
- Copyright headers in code files
- Meta file consistency
- Plugin organization and licensing
- Dependencies between components

Sources: [Assets/Scripts/Editor/Check.cs:1-995](), [Jenkins/Jenkinsfile:215-233]()

### Automated Testing

The system includes Unity Editor tests that are run as part of the CI pipeline:

```mermaid
flowchart TD
    UnitTests["Unit Tests"] --> TestResults["NUnit XML Results"]
    TestResults --> Jenkins["Jenkins Test Report"]
```

Test results are exported in NUnit format and processed by Jenkins to provide test reports and failure notifications.

Sources: [Jenkins/Jenkinsfile:235-253](), [Jenkins/build-simulator.sh:158-173]()

## Deployment Process

### Container Image Publication

For Linux builds, the system creates Docker container images:

```mermaid
sequenceDiagram
    participant Build as "Build Process"
    participant Docker as "Docker"
    participant ECR as "AWS ECR"
    
    Build->>Build: Create Linux build
    Build->>Docker: Build container image
    Docker->>Docker: Package simulator in container
    Docker->>ECR: Push to ECR repository
    Note over ECR: Tagged with build ID or release version
```

The container images:
1. Are based on a minimal Linux image
2. Include the simulator Linux build
3. Are tagged with build IDs for development builds or version numbers for releases
4. Are pushed to Amazon ECR for cloud deployment

Sources: [Jenkins/Jenkinsfile:314-364](), [Jenkins/Jenkinsfile-Release:260-298]()

### Artifact Publication

Artifacts from the build process are published to multiple destinations:

| Artifact Type | Destination | Use Case |
|---------------|-------------|----------|
| Simulator Builds | Jenkins artifacts | Manual downloads |
| Simulator Builds | AWS ECR (as containers) | Cloud deployments |
| Asset Bundles | S3 | Runtime downloading by simulator |
| Asset Bundles | WISE platform | Content management |

Sources: [Jenkins/upload-bundles.sh:1-42](), [Jenkins/upload-bundles-wise.sh:1-97](), [Jenkins/Jenkinsfile:368-388]()

## Local Development Setup

To run builds locally, developers can use the same Docker-based infrastructure:

```mermaid
flowchart LR
    subgraph "Local Environment"
        Docker["Docker + Compose"]
        GitRepo["SVL Simulator Repository"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Build Commands"
        Check["docker-compose run build-simulator check"]
        Test["docker-compose run build-simulator test"]
        BuildWin["docker-compose run build-simulator windows"]
        BuildLinux["docker-compose run build-simulator linux"]
        BuildMac["docker-compose run build-simulator macos"]
        Bundles["docker-compose run build-bundles"]
    end
    
    Docker --> Check
    Docker --> Test
    Docker --> BuildWin
    Docker --> BuildLinux
    Docker --> BuildMac
    Docker --> Bundles
    
    GitRepo --> Check
    GitRepo --> Test
    GitRepo --> BuildWin
    GitRepo --> BuildLinux
    GitRepo --> BuildMac
    GitRepo --> Bundles
    
    EnvVars --> Check
    EnvVars --> Test
    EnvVars --> BuildWin
    EnvVars --> BuildLinux
    EnvVars --> BuildMac
    EnvVars --> Bundles
```

The required environment variables for local development include:
- `UNITY_USERNAME`, `UNITY_PASSWORD`, `UNITY_SERIAL` - Unity licensing information
- `UNITY_VERSION` - Version of Unity to use
- `UNITY_DOCKER_IMAGE` and `UNITY_DOCKER_IMAGE_TAG` - Docker image information
- `UID` - Current user ID for file permissions
- `CODE_SIGNING_FILE` - Optional code signing certificate

Sources: [Jenkins/README.md:1-103](), [Jenkins/build-simulator.sh:1-298]()

## Configuration Management

The simulator supports configuration management through a YAML template system. The `config.yml.template` file provides default configuration which can be customized during the build process.

```yaml
headless: false
read_only: false
api_hostname: "localhost"
api_port: 8181
cloud_url: "https://wise.preview.svlsimulator.com"
```

The CI/CD process can modify this configuration (particularly the `cloud_url` parameter) to target different environments based on the build type (development vs. release).

Sources: [config.yml.template:1-6](), [Jenkins/build-simulator.sh:265-275]()

---

