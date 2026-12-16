<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 3 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/build_dependencies_test.go](integration/build_dependencies_test.go)
- [pkg/skaffold/build/build.go](pkg/skaffold/build/build.go)
- [pkg/skaffold/build/cache/cache.go](pkg/skaffold/build/cache/cache.go)
- [pkg/skaffold/build/cache/details.go](pkg/skaffold/build/cache/details.go)
- [pkg/skaffold/build/cache/hash.go](pkg/skaffold/build/cache/hash.go)
- [pkg/skaffold/build/cache/hash_test.go](pkg/skaffold/build/cache/hash_test.go)
- [pkg/skaffold/build/cache/lookup.go](pkg/skaffold/build/cache/lookup.go)
- [pkg/skaffold/build/cache/lookup_test.go](pkg/skaffold/build/cache/lookup_test.go)
- [pkg/skaffold/build/cache/retrieve.go](pkg/skaffold/build/cache/retrieve.go)
- [pkg/skaffold/build/cache/retrieve_test.go](pkg/skaffold/build/cache/retrieve_test.go)
- [pkg/skaffold/build/cluster/cluster.go](pkg/skaffold/build/cluster/cluster.go)
- [pkg/skaffold/build/cluster/types.go](pkg/skaffold/build/cluster/types.go)
- [pkg/skaffold/build/gcb/cloud_build.go](pkg/skaffold/build/gcb/cloud_build.go)
- [pkg/skaffold/build/gcb/types.go](pkg/skaffold/build/gcb/types.go)
- [pkg/skaffold/build/local/local.go](pkg/skaffold/build/local/local.go)
- [pkg/skaffold/build/local/local_test.go](pkg/skaffold/build/local/local_test.go)
- [pkg/skaffold/build/local/types.go](pkg/skaffold/build/local/types.go)
- [pkg/skaffold/docker/image.go](pkg/skaffold/docker/image.go)
- [pkg/skaffold/docker/image_test.go](pkg/skaffold/docker/image_test.go)
- [pkg/skaffold/runner/new.go](pkg/skaffold/runner/new.go)
- [pkg/skaffold/util/platform.go](pkg/skaffold/util/platform.go)
- [testutil/fake_image_api.go](testutil/fake_image_api.go)

</details>



## Purpose and Scope

The Build System is responsible for building container images from source code and making them accessible to the deployment target. It provides a pluggable architecture supporting three build strategies (local Docker daemon, Google Cloud Build, and in-cluster Kaniko) and six artifact types (Docker, Jib, Buildpacks, Ko, Bazel, Custom). This page covers the build pipeline orchestration, builder implementations, artifact-specific builders, and the caching optimization layer.

For information about configuration schema and profiles, see [Configuration System](#2). For deployment of built artifacts, see [Deployment System](#4). For the development loop that triggers builds on file changes, see [Development Loop](#5).

---

## Core Build Interfaces

The build system is organized around three key interface layers that enable pluggability and separation of concerns.

### Interface Hierarchy

```mermaid
graph TB
    Builder["Builder Interface<br/>(build.Builder)"]
    PipelineBuilder["PipelineBuilder Interface<br/>(build.PipelineBuilder)"]
    ArtifactBuilder["ArtifactBuilder Function<br/>(build.ArtifactBuilder)"]
    
    Builder -->|"creates"| PipelineBuilder
    PipelineBuilder -->|"returns"| ArtifactBuilder
    
    Builder -->|"Build(tags, artifacts)"| BuildResult["[]graph.Artifact"]
    PipelineBuilder -->|"Build(artifact)"| ArtifactBuilder
    ArtifactBuilder -->|"build(tag, platforms)"| TaggedImage["string (tagged image)"]
    
    subgraph "Top Level"
        Builder
    end
    
    subgraph "Pipeline Level"
        PipelineBuilder
        Local["local.Builder"]
        GCB["gcb.Builder"]
        Cluster["cluster.Builder"]
        
        PipelineBuilder -.->|"implements"| Local
        PipelineBuilder -.->|"implements"| GCB
        PipelineBuilder -.->|"implements"| Cluster
    end
    
    subgraph "Artifact Level"
        ArtifactBuilder
        Docker["dockerbuilder.Builder"]
        Jib["jib.Builder"]
        Buildpacks["buildpacks.Builder"]
        Ko["ko.Builder"]
        Bazel["bazel.Builder"]
        Custom["custom.Builder"]
        
        ArtifactBuilder -.->|"returns"| Docker
        ArtifactBuilder -.->|"returns"| Jib
        ArtifactBuilder -.->|"returns"| Buildpacks
        ArtifactBuilder -.->|"returns"| Ko
        ArtifactBuilder -.->|"returns"| Bazel
        ArtifactBuilder -.->|"returns"| Custom
    end
```

**Sources:** [pkg/skaffold/build/build.go:29-64](), [pkg/skaffold/build/local/types.go:126-130]()

### Builder Interface

The `Builder` interface is the top-level abstraction exposed to the Skaffold runner. It coordinates builds across multiple pipelines and handles artifact caching.

| Method | Description |
|--------|-------------|
| `Build(ctx, out, tags, platforms, artifacts)` | Builds specified artifacts and returns tagged images |
| `Prune(ctx, out)` | Removes images built by Skaffold |

The main implementation is `BuilderMux` which delegates to multiple `PipelineBuilder` instances based on artifact configuration.

**Sources:** [pkg/skaffold/build/build.go:29-38]()

### PipelineBuilder Interface

The `PipelineBuilder` interface represents a specific build strategy (local, GCB, or cluster). Each implementation determines where and how builds execute.

| Method | Description |
|--------|-------------|
| `PreBuild(ctx, out)` | One-time setup before any builds start |
| `Build(ctx, out, artifact)` | Returns an `ArtifactBuilder` for the given artifact |
| `PostBuild(ctx, out)` | Cleanup after all builds complete |
| `Concurrency()` | Maximum concurrent builds (0 = unlimited) |
| `PushImages()` | Whether images must be pushed to a registry |
| `SupportedPlatforms()` | Platforms this builder can target |
| `Prune(ctx, out)` | Remove images built by this pipeline |

**Sources:** [pkg/skaffold/build/build.go:42-64]()

### ArtifactBuilder Function

`ArtifactBuilder` is a function type that builds a single artifact with the specified tag and platforms. It is returned by `PipelineBuilder.Build()` and executed by the build orchestrator.

```go
type ArtifactBuilder func(ctx context.Context, out io.Writer, 
    artifact *latest.Artifact, tag string, 
    platforms platform.Matcher) (string, error)
```

The function returns the final tagged image reference (with digest or imageID).

**Sources:** [pkg/skaffold/build/local/local.go:33-39]()

---

## Pipeline Builder Implementations

Each `PipelineBuilder` implementation provides a different execution environment for building container images.

### Local Builder

```mermaid
graph TB
    LocalBuilder["local.Builder"]
    LocalDaemon["docker.LocalDaemon<br/>(Docker API client)"]
    PerArtifact["Per-Artifact Builders"]
    
    LocalBuilder -->|"uses"| LocalDaemon
    LocalBuilder -->|"delegates to"| PerArtifact
    
    subgraph "local.Builder Fields"
        local["local: latest.LocalBuild"]
        localDocker["localDocker: docker.LocalDaemon"]
        pushImages["pushImages: bool"]
        prune["prune: bool"]
        artifactStore["artifactStore: build.ArtifactStore"]
    end
    
    subgraph "Build Workflow"
        Build["Build(artifact)"]
        Build --> CheckDocker["Check Docker daemon available"]
        CheckDocker --> SelectBuilder["newPerArtifactBuilder(artifact)"]
        SelectBuilder --> ExecuteBuild["builder.Build(tag, platforms)"]
        ExecuteBuild --> TagOrPush{"pushImages?"}
        TagOrPush -->|"false"| TagWithID["TagWithImageID(imageID)"]
        TagOrPush -->|"true"| Push["Push to registry"]
        Push --> TagWithDigest["TagWithDigest(digest)"]
    end
    
    LocalBuilder -.-> local
    LocalBuilder -.-> localDocker
    LocalBuilder -.-> pushImages
    LocalBuilder -.-> prune
    LocalBuilder -.-> artifactStore
```

**Sources:** [pkg/skaffold/build/local/types.go:42-61](), [pkg/skaffold/build/local/local.go:83-130]()

The `local.Builder` builds images using the local Docker daemon. Key characteristics:

- **Location:** Builds execute on the developer's machine
- **Docker Daemon:** Requires a running Docker daemon (local or remote via `DOCKER_HOST`)
- **Push Decision:** Controlled by `local.push` config or `--push` flag
- **Concurrency:** Configurable via `local.concurrency` (default: 1)
- **Image Tagging:** 
  - Local builds: Tagged with imageID (e.g., `image:sha256:abc123`)
  - Remote builds: Tagged with digest (e.g., `image:tag@sha256:def456`)

**Builder Instantiation:**

[pkg/skaffold/build/local/types.go:83-124]() shows the `NewBuilder` function which:
1. Connects to Docker daemon via `docker.NewAPIClient()`
2. Determines `pushImages` based on flags, config, and cluster settings
3. Initializes pruning and caching components
4. Returns configured `local.Builder` instance

**Build Execution Flow:**

[pkg/skaffold/build/local/local.go:83-130]() implements `buildArtifact`:
1. Check if Docker daemon is available (fail fast)
2. Create per-artifact builder via `newPerArtifactBuilder()`
3. Execute build with target platforms
4. If `pushImages=true`: Push to registry and return digest
5. If `pushImages=false`: Tag with imageID for local use
6. In dev mode: Asynchronously prune previous image versions

### Google Cloud Build (GCB)

```mermaid
graph TB
    GCBBuilder["gcb.Builder"]
    CloudBuild["cloudbuild.Service<br/>(GCP API)"]
    CloudStorage["cstorage.Client<br/>(GCS API)"]
    
    GCBBuilder -->|"uses"| CloudBuild
    GCBBuilder -->|"uses"| CloudStorage
    
    subgraph "gcb.Builder Fields"
        gcbConfig["*latest.GoogleCloudBuild"]
        ProjectID["ProjectID: string"]
        Bucket["Bucket: string"]
        Region["Region: string"]
        WorkerPool["WorkerPool: string"]
    end
    
    subgraph "Build Workflow"
        Start["buildArtifactWithCloudBuild()"]
        Start --> CreateBucket["Create GCS bucket if needed"]
        CreateBucket --> GetDeps["sourceDependencies.SingleArtifactDependencies()"]
        GetDeps --> Upload["Upload source archive to GCS"]
        Upload --> GenBuildSpec["Generate cloudbuild.Build spec"]
        GenBuildSpec --> Submit["Submit build to Cloud Build API"]
        Submit --> Poll["Poll build status<br/>(with exponential backoff)"]
        Poll --> Stream["Stream logs from GCS"]
        Stream --> Complete{"Status?"}
        Complete -->|"SUCCESS"| GetDigest["Extract digest from results"]
        Complete -->|"FAILURE/TIMEOUT/etc"| Error["Return error"]
        GetDigest --> Cleanup["Delete source archive from GCS"]
    end
    
    GCBBuilder -.-> gcbConfig
    GCBBuilder -.-> ProjectID
    GCBBuilder -.-> Bucket
    GCBBuilder -.-> Region
    GCBBuilder -.-> WorkerPool
```

**Sources:** [pkg/skaffold/build/gcb/types.go:81-90](), [pkg/skaffold/build/gcb/cloud_build.go:73-282]()

The `gcb.Builder` executes builds on Google Cloud Build infrastructure. Key characteristics:

- **Location:** Builds execute on GCP infrastructure
- **Source Upload:** Entire workspace uploaded to GCS as tar.gz
- **Build Spec:** Generates `cloudbuild.Build` YAML with steps for each artifact type
- **Concurrency:** Configurable via `googleCloudBuild.concurrency`
- **Regional Builds:** Supports `region` and `workerPool` for private worker pools
- **Always Pushes:** Images are always pushed to a registry (returns digest)

**Build Execution Workflow:**

[pkg/skaffold/build/gcb/cloud_build.go:73-282]() implements `buildArtifactWithCloudBuild`:

1. **Initialize Clients:** Create Cloud Build and Cloud Storage API clients
2. **Project/Bucket Setup:**
   - Extract or determine GCP project ID
   - Create GCS bucket if it doesn't exist (format: `{projectID}_cloudbuild`)
3. **Dependency Collection:** Get all source files via `sourceDependencies`
4. **Source Upload:** Package and upload workspace to `gs://{bucket}/source/{uuid}.tar.gz`
5. **Build Spec Generation:** Create `cloudbuild.Build` with artifact-specific steps
6. **Build Submission:** Call `Projects.Builds.Create` (global) or `Projects.Locations.Builds.Create` (regional)
7. **Status Polling:** Poll build status every 1 second with exponential backoff
8. **Log Streaming:** Stream build logs from GCS object `log-{buildID}.txt`
9. **Result Extraction:** Get image digest from `Build.Results.Images[0].Digest`
10. **Cleanup:** Delete source archive from GCS

**Error Handling:**

[pkg/skaffold/build/gcb/cloud_build.go:234-270]() handles various build states:
- `QUEUED`, `WORKING`, `UNKNOWN`: Continue polling
- `SUCCESS`: Extract digest and complete
- `FAILURE`, `INTERNAL_ERROR`, `TIMEOUT`, `CANCELLED`: Return actionable error

### Cluster Builder

```mermaid
graph TB
    ClusterBuilder["cluster.Builder"]
    Kaniko["Kaniko Pod<br/>(in-cluster executor)"]
    Kubectl["kubectl.CLI"]
    
    ClusterBuilder -->|"creates"| Kaniko
    ClusterBuilder -->|"uses"| Kubectl
    
    subgraph "cluster.Builder Fields"
        clusterDetails["*latest.ClusterDetails"]
        Namespace["Namespace: string"]
        PullSecret["PullSecretName: string"]
        DockerConfig["DockerConfig: *latest.DockerConfig"]
        Timeout["Timeout: time.Duration"]
    end
    
    subgraph "Build Workflow"
        PreBuild["PreBuild()"]
        PreBuild --> SetupPullSecret["setupPullSecret()"]
        SetupPullSecret --> SetupDockerConfig["setupDockerConfigSecret()"]
        
        Build["Build(artifact)"]
        Build --> CheckType{"Artifact<br/>Type?"}
        CheckType -->|"Kaniko"| BuildKaniko["buildWithKaniko()"]
        CheckType -->|"Custom"| BuildCustom["custom.NewArtifactBuilder()"]
        
        BuildKaniko --> CreatePod["Create Kaniko pod spec"]
        CreatePod --> ApplyPod["kubectl apply -f pod.yaml"]
        ApplyPod --> WaitComplete["Wait for pod completion"]
        WaitComplete --> StreamLogs["kubectl logs -f"]
        StreamLogs --> GetDigest["Extract digest from logs"]
        
        PostBuild["PostBuild()"]
        PostBuild --> Teardown["Execute teardownFunc[]<br/>(delete secrets)"]
    end
    
    ClusterBuilder -.-> clusterDetails
    ClusterBuilder -.-> Namespace
    ClusterBuilder -.-> PullSecret
    ClusterBuilder -.-> DockerConfig
    ClusterBuilder -.-> Timeout
```

**Sources:** [pkg/skaffold/build/cluster/types.go:34-44](), [pkg/skaffold/build/cluster/cluster.go:35-96]()

The `cluster.Builder` executes builds inside a Kubernetes cluster using Kaniko or custom builders. Key characteristics:

- **Location:** Builds execute as Kubernetes pods in the target cluster
- **Kaniko:** Uses Google's Kaniko image to build without Docker daemon
- **Secrets Management:** Automatically creates pull secrets and Docker config secrets
- **Namespace:** Builds run in specified namespace (default: `default`)
- **Timeout:** Configurable build timeout (default: 20 minutes)
- **Always Pushes:** Images are pushed to registry (returns digest)

**Secrets Setup:**

[pkg/skaffold/build/cluster/cluster.go:41-56]() in `PreBuild()`:
1. `setupPullSecret()`: Creates secret for pulling base images
2. `setupDockerConfigSecret()`: Creates secret for pushing built images
3. Both are added to `teardownFunc` for cleanup in `PostBuild()`

**Kaniko Build Process:**

The cluster builder primarily supports Kaniko artifacts, which execute builds without requiring a Docker daemon:

1. **Pod Specification:** Generate Kaniko pod YAML with:
   - Init container to copy source files
   - Kaniko container with build arguments
   - Volume mounts for source and secrets
2. **Pod Execution:** Apply pod via kubectl and wait for completion
3. **Log Streaming:** Stream logs from Kaniko container
4. **Digest Extraction:** Parse digest from Kaniko output logs

---

## Per-Artifact Builders

Each artifact type has a specialized builder that understands how to build that specific artifact format. The `PipelineBuilder` delegates to these based on the artifact's configuration.

### Artifact Builder Selection

```mermaid
graph TB
    Artifact["latest.Artifact"]
    
    Artifact --> Type{"Artifact<br/>Type?"}
    
    Type -->|"DockerArtifact"| Docker["dockerbuilder.Builder<br/>Builds from Dockerfile"]
    Type -->|"JibArtifact"| Jib["jib.Builder<br/>Builds Java without Docker"]
    Type -->|"BuildpackArtifact"| Buildpacks["buildpacks.Builder<br/>Cloud Native Buildpacks"]
    Type -->|"KoArtifact"| Ko["ko.Builder<br/>Builds Go apps"]
    Type -->|"BazelArtifact"| Bazel["bazel.Builder<br/>Bazel build system"]
    Type -->|"CustomArtifact"| Custom["custom.Builder<br/>Arbitrary build command"]
    
    subgraph "Docker Builder"
        Docker --> DockerAPI["Uses docker.LocalDaemon"]
        Docker --> Dockerfile["Parses Dockerfile"]
        Docker --> BuildArgs["Evaluates build args"]
        Docker --> BuildContext["Creates tar context"]
    end
    
    subgraph "Jib Builder"
        Jib --> Maven["Maven/Gradle wrapper"]
        Jib --> NoDocker["No Docker daemon needed"]
        Jib --> Registry["Pushes layers directly"]
    end
    
    subgraph "Buildpacks Builder"
        Buildpacks --> Pack["pack CLI"]
        Buildpacks --> Builder["Builder image"]
        Buildpacks --> AutoDetect["Auto-detects app type"]
    end
```

**Sources:** [pkg/skaffold/build/local/types.go:132-158]()

The `newPerArtifactBuilder()` function in [pkg/skaffold/build/local/types.go:132-158]() demonstrates the selection logic:

```go
switch {
case a.DockerArtifact != nil:
    return dockerbuilder.NewArtifactBuilder(...)
case a.BazelArtifact != nil:
    return bazel.NewArtifactBuilder(...)
case a.JibArtifact != nil:
    return jib.NewArtifactBuilder(...)
case a.CustomArtifact != nil:
    return custom.NewArtifactBuilder(...)
case a.BuildpackArtifact != nil:
    return buildpacks.NewArtifactBuilder(...)
case a.KoArtifact != nil:
    return ko.NewArtifactBuilder(...)
}
```

### Docker Artifact Builder

The Docker artifact builder is the most common, building images from a Dockerfile using the Docker daemon.

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `docker.LocalDaemon` | Interface to Docker API ([pkg/skaffold/docker/image.go:82-114]()) |
| `CreateDockerTarContext` | Packages workspace into tar for Docker API |
| `EvalBuildArgsWithEnv` | Expands build args with environment variables |
| `dockerbuilder.Builder` | Orchestrates Docker build process |

**Build Process:**

[pkg/skaffold/docker/image.go:319-403]() implements `LocalDaemon.Build()`:

1. **Validate Compatibility:** Check BuildKit requirements for secrets/ssh
2. **Evaluate Build Args:** Expand template variables in build arguments
3. **Get Auth Configs:** Fetch Docker registry credentials
4. **Create Build Context:** Package source files into tar stream
5. **Execute Build:** Call `ImageBuild` API with options:
   - Tags, Dockerfile path, build args
   - Cache-from images, target stage
   - Network mode, extra hosts
   - NoCache, PullParent flags
6. **Stream Output:** Display build progress and capture imageID
7. **Return Result:** Return imageID for local builds

**Build Options:**

[pkg/skaffold/docker/image.go:116-121]() defines `BuildOptions`:
```go
type BuildOptions struct {
    Tag            string                 // Final image tag
    Mode           config.RunMode         // dev/debug/build/run
    ExtraBuildArgs map[string]*string     // Additional build args
}
```

### Jib Artifact Builder

Jib builds Java applications without Docker, pushing layers directly to registries. This provides faster builds by skipping Docker daemon interaction and optimizing layer caching.

**Advantages:**
- No Docker daemon required
- Better layer caching (separates dependencies from application code)
- Faster incremental builds
- Works with Maven and Gradle

**Build Types:**
- **JVM:** Standard Java application
- **Native:** GraalVM native image

### Buildpacks Artifact Builder

Cloud Native Buildpacks auto-detect application type and build appropriate images using builder images that contain buildpack implementations.

**Key Features:**
- Auto-detection of language/framework
- Standard builder images (e.g., `gcr.io/buildpacks/builder:v1`)
- No Dockerfile required
- Reproducible builds with BOM (Bill of Materials)

### Custom Artifact Builder

The custom artifact builder executes arbitrary shell commands to build images. This provides maximum flexibility for custom build processes.

**Use Cases:**
- Legacy build systems
- Multi-stage builds with external tools
- Complex build orchestration
- Non-containerized build tools

---

## LocalDaemon Interface

The `LocalDaemon` interface provides a comprehensive abstraction over the Docker API, used by local and cluster builders.

### Interface Methods

```mermaid
graph TB
    LocalDaemon["docker.LocalDaemon Interface"]
    
    subgraph "Image Operations"
        Build["Build(workspace, artifact, opts)<br/>Build image from Dockerfile"]
        Push["Push(ref)<br/>Push to registry"]
        Pull["Pull(ref, platform)<br/>Pull from registry"]
        Load["Load(input, ref)<br/>Load from tar"]
        Tag["Tag(image, ref)<br/>Tag existing image"]
        TagWithImageID["TagWithImageID(ref, imageID)<br/>Create unique tag"]
    end
    
    subgraph "Image Inspection"
        ImageID["ImageID(ref)<br/>Get image ID for tag"]
        ImageExists["ImageExists(ref)<br/>Check if image exists"]
        ImageInspect["ImageInspectWithRaw(image)<br/>Get full image details"]
        ConfigFile["ConfigFile(image)<br/>Get image config (cached)"]
    end
    
    subgraph "Container Operations"
        Run["Run(opts)<br/>Create and start container"]
        ContainerLogs["ContainerLogs(id)<br/>Stream container logs"]
        Delete["Delete(id)<br/>Stop and remove container"]
        Stop["Stop(id, timeout)<br/>Stop container"]
    end
    
    subgraph "Maintenance"
        Prune["Prune(images, pruneChildren)<br/>Remove specified images"]
        ImageRemove["ImageRemove(image, opts)<br/>Remove single image"]
        DiskUsage["DiskUsage()<br/>Get layer storage size"]
    end
    
    LocalDaemon --> Build
    LocalDaemon --> Push
    LocalDaemon --> Pull
    LocalDaemon --> Load
    LocalDaemon --> Tag
    LocalDaemon --> TagWithImageID
    LocalDaemon --> ImageID
    LocalDaemon --> ImageExists
    LocalDaemon --> ImageInspect
    LocalDaemon --> ConfigFile
    LocalDaemon --> Run
    LocalDaemon --> ContainerLogs
    LocalDaemon --> Delete
    LocalDaemon --> Stop
    LocalDaemon --> Prune
    LocalDaemon --> ImageRemove
    LocalDaemon --> DiskUsage
```

**Sources:** [pkg/skaffold/docker/image.go:82-114]()

### Implementation: localDaemon

[pkg/skaffold/docker/image.go:123-130]() defines the concrete implementation:

```go
type localDaemon struct {
    cfg            Config
    forceRemove    bool
    apiClient      client.CommonAPIClient  // Docker API client
    extraEnv       []string                // Environment for docker context
    imageCache     map[string]*v1.ConfigFile  // Cached image configs
    imageCacheLock sync.Mutex
}
```

**Key Methods:**

| Method | File Location | Description |
|--------|---------------|-------------|
| `Build` | [pkg/skaffold/docker/image.go:319-403]() | Builds image using Docker API, streams output, returns imageID |
| `Push` | [pkg/skaffold/docker/image.go:412-459]() | Pushes image to registry, checks if already pushed, returns digest |
| `Pull` | [pkg/skaffold/docker/image.go:490-529]() | Pulls image with credentials, falls back to anonymous if unauthorized |
| `TagWithImageID` | [pkg/skaffold/docker/image.go:556-572]() | Creates unique tag from imageID for Kubernetes |
| `ConfigFile` | [pkg/skaffold/docker/image.go:284-310]() | Retrieves and caches image configuration |

### Build Process Details

The `Build()` method in [pkg/skaffold/docker/image.go:319-403]() demonstrates the complete Docker build flow:

1. **Check BuildKit Compatibility:** [pkg/skaffold/docker/image.go:323-325]()
   - Validates secrets and SSH requirements need BuildKit
2. **Evaluate Build Arguments:** [pkg/skaffold/docker/image.go:326-333]()
   - Expands template variables with environment
3. **Get Registry Auth:** [pkg/skaffold/docker/image.go:337]()
   - Fetches all registry authentication configs
4. **Create Build Context:** [pkg/skaffold/docker/image.go:339-348]()
   - Packages workspace into tar stream in goroutine
   - Uses `CreateDockerTarContext` with Dockerfile and build args
5. **Execute Build:** [pkg/skaffold/docker/image.go:353-365]()
   - Calls `apiClient.ImageBuild()` with comprehensive options
6. **Stream Output:** [pkg/skaffold/docker/image.go:385-391]()
   - Parses JSON messages, displays progress, extracts imageID
7. **Fallback ID Lookup:** [pkg/skaffold/docker/image.go:393-400]()
   - If imageID not in response, query via `ImageID(tag)`

---

## Build Orchestration

The build orchestration layer coordinates building multiple artifacts, handling dependencies, parallelization, and error handling.

### Build Execution Flow

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Builder as BuilderMux
    participant Cache as ArtifactCache
    participant Pipeline as PipelineBuilder
    participant Artifact as ArtifactBuilder
    
    Runner->>Builder: Build(tags, platforms, artifacts)
    Builder->>Cache: Build(tags, artifacts, buildAndTest)
    
    Cache->>Cache: lookupArtifacts()<br/>(parallel hash computation)
    
    loop For each artifact
        Cache->>Cache: Check cache with hash
        alt Cache hit
            Cache->>Cache: Tag or push existing image
        else Cache miss
            Cache->>Cache: Add to needToBuild list
        end
    end
    
    Cache->>Builder: Call buildAndTest(needToBuild)
    
    Builder->>Builder: resolveDependencies()<br/>(topological sort)
    Builder->>Builder: Create build graph
    
    loop Build in dependency order
        Builder->>Pipeline: Build(artifact)
        Pipeline->>Artifact: Returns ArtifactBuilder func
        Builder->>Artifact: Execute build(tag, platforms)
        Artifact-->>Builder: Return tagged image
        Builder->>Cache: AddArtifact(result)
    end
    
    Builder-->>Cache: Return built artifacts
    Cache-->>Runner: Return all artifacts (built + cached)
```

**Sources:** [pkg/skaffold/build/cache/retrieve.go:40-161](), [pkg/skaffold/runner/new.go:146-156]()

### Dependency Resolution

Artifacts can depend on other artifacts, requiring builds in topological order. The dependency graph is maintained by `graph.ArtifactGraph`.

**Dependency Declaration:**

```yaml
artifacts:
  - image: base-image
    docker:
      dockerfile: Dockerfile.base
  - image: app-image
    docker:
      dockerfile: Dockerfile
    requires:
      - image: base-image
        alias: BASE
```

**Resolution Process:**

1. **Build Graph:** Create directed acyclic graph (DAG) of artifact dependencies
2. **Topological Sort:** Order artifacts so dependencies build first
3. **Validation:** Detect cycles and missing dependencies
4. **Build Args Injection:** Required artifacts passed as build args/env vars

[pkg/skaffold/build/cache/hash.go:82-89]() shows recursive hash computation that includes dependency hashes:

```go
for _, dep := range sortedDependencies(a, h.artifacts) {
    depHash, err := h.hash(ctx, out, dep, platforms, tag)
    if err != nil {
        return "", err
    }
    hashes = append(hashes, depHash)
}
```

### Parallel Execution

Build concurrency is controlled per `PipelineBuilder`:

| Builder Type | Default Concurrency | Configuration |
|--------------|---------------------|---------------|
| Local | 1 | `local.concurrency` |
| GCB | 0 (unlimited) | `googleCloudBuild.concurrency` |
| Cluster | 0 (unlimited) | `cluster.concurrency` |

When concurrency > 1 or unlimited:
- Independent artifacts build in parallel
- Dependencies enforce ordering constraints
- Shared resources (Docker daemon) are thread-safe

---

## Build Caching

The caching system avoids rebuilding unchanged artifacts by computing content hashes and storing build results.

### Cache Architecture

```mermaid
graph TB
    Cache["cache struct"]
    ArtifactCache["artifactCache: map[hash]ImageDetails"]
    CacheFile["~/.skaffold/cache<br/>(YAML file)"]
    
    Cache -->|"stores"| ArtifactCache
    ArtifactCache -->|"persisted to"| CacheFile
    
    subgraph "Hash Computation"
        Hasher["artifactHasher"]
        DepLister["DependencyLister<br/>(file dependencies)"]
        ArtifactConfig["Artifact configuration"]
        FilesHash["Hash of source files"]
        BuildArgs["Build arguments hash"]
        Platforms["Target platforms"]
        
        Hasher -->|"uses"| DepLister
        Hasher -->|"includes"| ArtifactConfig
        Hasher -->|"includes"| FilesHash
        Hasher -->|"includes"| BuildArgs
        Hasher -->|"includes"| Platforms
    end
    
    subgraph "ImageDetails"
        ID["ID: string<br/>(Docker imageID)"]
        Digest["Digest: string<br/>(Registry digest)"]
    end
    
    ArtifactCache -->|"maps to"| ID
    ArtifactCache -->|"maps to"| Digest
    
    subgraph "Cache Operations"
        Lookup["lookupArtifacts()"]
        Add["AddArtifact()"]
        Save["saveArtifactCache()"]
        
        Lookup -->|"reads"| ArtifactCache
        Add -->|"writes"| ArtifactCache
        Save -->|"persists"| CacheFile
    end
```

**Sources:** [pkg/skaffold/build/cache/cache.go:48-61](), [pkg/skaffold/build/cache/hash.go:49-68]()

### Cache Data Structures

[pkg/skaffold/build/cache/cache.go:39-46]() defines the cache types:

```go
type ImageDetails struct {
    Digest string `yaml:"digest,omitempty"`  // Registry digest
    ID     string `yaml:"id,omitempty"`      // Local Docker imageID
}

type ArtifactCache map[string]ImageDetails  // hash -> details
```

The `cache` struct in [pkg/skaffold/build/cache/cache.go:49-61]():
```go
type cache struct {
    artifactCache      ArtifactCache           // Hash to image mapping
    hashByName         map[string]string       // ImageName to current hash
    artifactGraph      graph.ArtifactGraph     // Dependency graph
    artifactStore      build.ArtifactStore     // Current build results
    cacheMutex         sync.RWMutex            // Thread-safe access
    client             docker.LocalDaemon      // Docker client
    cfg                Config                  // Runtime config
    cacheFile          string                  // Cache persistence file
    isLocalImage       func(string) (bool, error)
    importMissingImage func(string) (bool, error)
    lister             DependencyLister        // Dependency lister
}
```

### Hash Computation

The hash uniquely identifies an artifact's build inputs. Changes to any input invalidate the cache.

**Hash Inputs:** [pkg/skaffold/build/cache/hash.go:105-151]()

1. **Artifact Configuration:** JSON of artifact type (Docker, Jib, etc.) and its settings
2. **Source Files:** SHA256 hash of each file from `DependencyLister`
3. **Build Arguments:** Evaluated build args (with env var expansion)
4. **Target Platforms:** List of target OS/architecture combinations
5. **Dependency Hashes:** Recursively included for required artifacts

**Hash Algorithm:**

[pkg/skaffold/build/cache/hash.go:155-163]():
```go
func encode(inputs []string) (string, error) {
    hasher := sha256.New()
    enc := json.NewEncoder(hasher)
    if err := enc.Encode(inputs); err != nil {
        return "", err
    }
    return hex.EncodeToString(hasher.Sum(nil)), nil
}
```

### Cache Lookup Process

```mermaid
graph TB
    Start["lookupArtifacts()"]
    Start --> Parallel["For each artifact (parallel)"]
    
    Parallel --> Hash["Compute artifact hash"]
    Hash --> CacheLookup{"Hash in<br/>artifactCache?"}
    
    CacheLookup -->|"No"| TryImport{"tryImportMissing?"}
    TryImport -->|"Yes"| Pull["Pull from registry"]
    Pull --> AddCache["Add to cache"]
    TryImport -->|"No"| NeedsBuilding["needsBuilding{hash}"]
    CacheLookup -->|"Yes"| HasDetails["ImageDetails found"]
    
    HasDetails --> LocalOrRemote{"isLocalImage?"}
    
    LocalOrRemote -->|"Local"| CheckLocal["lookupLocal()"]
    CheckLocal --> LocalExists{"ImageID<br/>exists?"}
    LocalExists -->|"Same tag"| Found["found{hash}"]
    LocalExists -->|"Different tag"| NeedsTagging["needsLocalTagging{hash,tag,imageID}"]
    LocalExists -->|"Missing"| NeedsBuilding
    
    LocalOrRemote -->|"Remote"| CheckRemote["lookupRemote()"]
    CheckRemote --> RemoteExists{"Digest<br/>exists?"}
    RemoteExists -->|"Same tag"| Found
    RemoteExists -->|"Different tag"| NeedsPushing["needsRemoteTagging{hash,tag,digest}"]
    RemoteExists -->|"Local only"| NeedsPush["needsPushing{hash,tag,imageID}"]
    RemoteExists -->|"Missing"| NeedsBuilding
    
    Found --> Return["Return cacheDetails"]
    NeedsTagging --> Return
    NeedsPushing --> Return
    NeedsPush --> Return
    NeedsBuilding --> Return
```

**Sources:** [pkg/skaffold/build/cache/lookup.go:37-96](), [pkg/skaffold/build/cache/lookup.go:98-145]()

### Cache Details Types

[pkg/skaffold/build/cache/details.go:29-124]() defines result types from cache lookup:

| Type | Meaning | Action Required |
|------|---------|-----------------|
| `failed{err}` | Cache lookup error | Propagate error |
| `needsBuilding{hash}` | No cached image | Build artifact |
| `found{hash}` | Image cached with correct tag | Use as-is |
| `needsLocalTagging{hash,tag,imageID}` | Local image with wrong tag | Execute `docker.Tag()` |
| `needsRemoteTagging{hash,tag,digest}` | Remote image with wrong tag | Execute `AddRemoteTag()` |
| `needsPushing{hash,tag,imageID}` | Local image needs push | Execute `docker.Push()` |

### Cache Persistence

**File Location:** [pkg/skaffold/build/cache/cache.go:136-146]()
- Default: `~/.skaffold/cache`
- Configurable: `--cache-file` flag or `SKAFFOLD_CACHE_FILE` env var

**Save Operation:** [pkg/skaffold/build/cache/cache.go:160-167]()
- Marshals `ArtifactCache` to YAML
- Writes atomically to cache file
- Called after build completion

**Load Operation:** [pkg/skaffold/build/cache/cache.go:148-158]()
- Reads YAML from cache file
- Unmarshals into `ArtifactCache` map
- Empty cache if file doesn't exist

---

## Build Configuration

Build behavior is controlled through `skaffold.yaml` and runtime flags.

### Configuration Structure

```yaml
build:
  # Local build configuration
  local:
    push: false              # Push to registry (default: cluster.pushImages)
    useBuildkit: true        # Enable Docker BuildKit
    useDockerCLI: false      # Use docker CLI instead of API
    concurrency: 1           # Parallel builds (0 = unlimited)
    tryImportMissing: false  # Import missing images from registry
  
  # Google Cloud Build configuration
  googleCloudBuild:
    projectId: my-project
    bucket: my-bucket        # GCS bucket (default: {projectId}_cloudbuild)
    region: us-central1      # Regional builds
    workerPool: projects/my-project/locations/us-central1/workerPools/my-pool
    timeout: 20m
    concurrency: 0
  
  # Cluster build configuration
  cluster:
    namespace: default
    timeout: 20m
    pullSecretName: pull-secret
    dockerConfig:
      secretName: docker-config
    concurrency: 0
  
  # Artifact definitions
  artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile
        target: production
        buildArgs:
          VERSION: "{{.VERSION}}"
        cacheFrom:
          - my-app:latest
```

### Builder Selection Logic

[pkg/skaffold/runner/new.go:146-152]() shows how the builder is chosen:

```go
builder, err = build.NewBuilderMux(runCtx, store, artifactCache, 
    func(p latest.Pipeline) (build.PipelineBuilder, error) {
        pb, err := GetBuilder(ctx, runCtx, store, sourceDependencies, p)
        if err != nil {
            return nil, err
        }
        return withPipelineBuildHooks(pb, p.Build.Hooks), nil
    })
```

The `GetBuilder` function checks the pipeline configuration:
- If `googleCloudBuild != nil`: Create `gcb.Builder`
- Else if `cluster != nil`: Create `cluster.Builder`
- Else: Create `local.Builder` (default)

### Build Options

Runtime flags override configuration:

| Flag | Effect | Scope |
|------|--------|-------|
| `--push` | Force push images to registry | Local builds only |
| `--cache-artifacts` | Enable/disable artifact caching | All builds |
| `--cache-file` | Specify cache file location | All builds |
| `--platform` | Target platforms for multi-arch | Local/GCB builds |
| `-p, --profile` | Activate configuration profile | All builds |

---

## Summary

The Build System provides a flexible, pluggable architecture for building container images:

**Three-Layer Architecture:**
1. **Builder (Top):** Coordinates multi-pipeline builds with caching
2. **PipelineBuilder (Middle):** Implements build strategies (local/GCB/cluster)
3. **ArtifactBuilder (Bottom):** Handles artifact-specific builds (Docker/Jib/etc)

**Key Design Patterns:**
- **Interface-based pluggability:** Each layer defines clear interfaces
- **Strategy pattern:** Multiple interchangeable implementations
- **Dependency injection:** Builders receive collaborators via constructors
- **Caching optimization:** Content-addressed caching with hash computation

**Build Locations:**
- **Local:** Developer machine with Docker daemon
- **GCB:** Google Cloud Platform infrastructure
- **Cluster:** In-cluster Kubernetes pods (Kaniko)

**Artifact Types Supported:** Docker, Jib, Buildpacks, Ko, Bazel, Custom

**Performance Optimizations:**
- Parallel builds (configurable concurrency)
- Artifact caching with content hashing
- Dependency-aware build ordering
- Incremental rebuilds in dev mode

For more information on triggering builds during development, see [Development Loop](#5). For configuration of build settings, see [Configuration System](#2).

---

