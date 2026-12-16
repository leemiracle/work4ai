<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 6 Image and Cache Management · fetched 2026-11-19 -->

# Image and Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



This document explains how Minikube manages container images and caches various resources to improve performance and enable offline operation. Minikube's caching system is designed to reduce startup time and network usage by locally storing container images, Kubernetes binaries, and preload tarballs.

For information specifically about preloading and download-only mode, see [Preloading and Download-Only Mode](#6.1).

## Cache Directory Structure

Minikube uses a structured directory hierarchy to organize cached resources by type and architecture.

```mermaid
flowchart TD
    MiniPath["~/.minikube/"] --> Cache["cache/"]
    Cache --> ImageCache["images/\nContainer images"]
    Cache --> KICCache["kic/\nKubernetes-in-Container images"]
    Cache --> BinaryCache["Binary caches\nOS/ARCH/VERSION/"]
    Cache --> PreloadCache["preloaded-tarball/\nK8s image bundles"]
    
    ImageCache --> AMD64Images["amd64/"]
    ImageCache --> ARM64Images["arm64/"]
    
    KICCache --> AMD64KIC["amd64/"]
    KICCache --> ARM64KIC["arm64/"]
    
    AMD64Images --> CachedImage1["registry.k8s.io/kube-apiserver:v1.x.y"]
    AMD64Images --> CachedImage2["registry.k8s.io/coredns/coredns:v1.x.y"]
    
    BinaryCache --> K8sVersionDir["v1.x.y/"]
    K8sVersionDir --> Kubelet["kubelet"]
    K8sVersionDir --> Kubeadm["kubeadm"]
    
    PreloadCache --> PreloadTarball["preloaded-images-k8s-v18-v1.x.y-docker-overlay2-amd64.tar.lz4"]
```

Sources:
- [pkg/minikube/detect/detect.go:114-127]()
- [pkg/minikube/download/preload.go:75-77]()
- [pkg/minikube/image/image.go:198-203]()

## Image Handling System

Minikube's image handling system consists of multiple components that together manage the lifecycle of container images from downloading to loading into container runtimes.

```mermaid
flowchart TD
    subgraph "Image System Architecture"
        Download["Download System\npkg/minikube/download"]
        ImageOps["Image Operations\npkg/minikube/image"]
        NodeCache["Node Cache System\npkg/minikube/node/cache"] 
        KubeImages["Kubernetes Images\npkg/minikube/bootstrapper/images"]
    end

    Download --> |"Downloads images"| ImageOps
    ImageOps --> |"Caches images"| NodeCache
    KubeImages --> |"Provides image names"| Download
    
    Download -->|"Functions"| DownloadFuncs["ImageToCache\nCacheToDaemon\nPreload\nBinary"]
    ImageOps -->|"Functions"| ImageFuncs["SaveToDir\nDeleteFromCacheDir\nUploadCachedImage\nTag"]
    NodeCache -->|"Functions"| CacheFuncs["CacheAndLoadImagesInConfig\nbeginCacheKubernetesImages\nhandleDownloadOnly"]
    KubeImages -->|"Functions"| KubeFuncs["Kubeadm\nessentials\ncoreDNS\netcd"]
```

Sources:
- [pkg/minikube/image/image.go:18-346]()
- [pkg/minikube/download/image.go:18-321]()
- [pkg/minikube/download/preload.go:18-311]()
- [pkg/minikube/bootstrapper/images/images.go:17-211]()
- [pkg/minikube/node/cache.go:18-294]()

## Image Caching Workflow

The image caching process follows a specific workflow to efficiently manage container images.

```mermaid
sequenceDiagram
    participant User
    participant Minikube as "Minikube CLI"
    participant ImageSystem as "Image System"
    participant LocalCache as "Local Cache"
    participant Registry as "Container Registry"
    participant Runtime as "Container Runtime"
    
    User->>Minikube: Start cluster or cache images
    Minikube->>ImageSystem: Request images

    alt Preload exists
        ImageSystem->>LocalCache: Check for preloaded tarball
        LocalCache->>ImageSystem: Return preloaded tarball
        ImageSystem->>Runtime: Load all images at once
    else No preload
        ImageSystem->>LocalCache: Check for cached images
        alt Image in cache
            LocalCache->>ImageSystem: Return cached image
        else Image not in cache
            ImageSystem->>Registry: Pull image
            Registry->>ImageSystem: Return image
            ImageSystem->>LocalCache: Cache image
        end
        ImageSystem->>Runtime: Load individual images
    end
    
    Runtime->>Minikube: Images loaded
    Minikube->>User: Operation complete
```

Sources:
- [pkg/minikube/node/cache.go:52-72]()
- [pkg/minikube/download/image.go:123-227]()
- [pkg/minikube/download/preload.go:158-218]()

## Image Cache Components

### 1. Preloaded Tarballs

Preloaded tarballs are compressed archives containing all required Kubernetes images for a specific version. They significantly speed up cluster startup time by avoiding individual image downloads.

The file naming convention follows this pattern:
```
preloaded-images-k8s-[preload-version]-[k8s-version]-[runtime]-[storage-driver]-[arch].tar.lz4
```

Example:
```
preloaded-images-k8s-v18-v1.25.0-docker-overlay2-amd64.tar.lz4
```

Minikube maintains a version for preloaded tarballs (`PreloadVersion`) which is incremented when there are changes to the included images.

Sources:
- [pkg/minikube/download/preload.go:44-68]()
- [pkg/minikube/download/preload.go:290-311]()

### 2. Image Caching

Individual images are cached as tar files in the image cache directory. The `ImageToCache` function handles downloading images from registries and saving them locally:

```mermaid
flowchart TD
    Start["ImageToCache()"] --> CheckCache["Check if image exists in cache"]
    CheckCache -->|"Yes"| ExistEnd["Return - already cached"]
    CheckCache -->|"No"| CreateDir["Create cache directory"]
    
    CreateDir --> ParseRef["Parse image reference"]
    ParseRef --> PullImage["Pull image from registry"]
    PullImage --> WriteCache["Write image to cache as tarball"]
    
    WriteCache --> End["Return - image cached"]
```

Sources:
- [pkg/minikube/download/image.go:54-227]()
- [pkg/minikube/image/cache.go:61-89]()

### 3. Binary Caching

Kubernetes binaries (kubelet, kubeadm, kubectl) are cached to enable faster startup and offline operation:

```mermaid
flowchart TD
    Start["Binary()"] --> ConstructURL["Construct binary URL with checksum"]
    ConstructURL --> LockFile["Acquire lock on target file"]
    LockFile --> CheckCache["Check if binary exists in cache"]
    
    CheckCache -->|"Yes"| ExistingEnd["Return cached binary path"]
    CheckCache -->|"No"| Download["Download binary from URL"]
    
    Download --> MakeExecutable["Make binary executable"]
    MakeExecutable --> End["Return binary path"]
```

Sources:
- [pkg/minikube/download/binary.go:35-88]()
- [pkg/minikube/machine/cache_binaries.go:32-64]()
- [cmd/minikube/cmd/kubectl.go:154-166]()

## Download-Only Mode

Minikube supports a "download-only" mode that downloads and caches all resources without starting a cluster, useful for preparing an environment for offline operation.

```mermaid
flowchart TD
    Start["handleDownloadOnly()"] --> CheckMode["Check if download-only flag is set"]
    
    CheckMode -->|"No"| Exit["Return - continue normal startup"]
    CheckMode -->|"Yes"| CacheBinaries["Cache Kubernetes binaries"]
    
    CacheBinaries --> CacheKubectl["Cache kubectl binary"]
    CacheKubectl --> WaitImageCache["Wait for image caching to complete"]
    
    WaitImageCache --> CheckKIC["Check if using KIC driver"]
    CheckKIC -->|"Yes"| DownloadKIC["Download KIC base image"]
    DownloadKIC --> SaveImages["Save images to tar files"]
    
    CheckKIC -->|"No"| SaveImages
    SaveImages --> ExitMessage["Print success message and exit"]
```

When running in download-only mode, Minikube:
1. Caches Kubernetes binaries
2. Caches the kubectl binary
3. Caches required container images
4. Downloads the KIC base image if using a KIC driver
5. Exits with a success message

Sources:
- [pkg/minikube/node/cache.go:74-97]()
- [pkg/minikube/node/cache.go:234-242]()
- [pkg/minikube/node/cache.go:243-282]()

## Kubernetes Image Management

Minikube includes functions to determine the correct image names for Kubernetes components based on version and mirror configuration.

### Image Repository Configuration

Minikube allows configuring custom image repositories and supports mirrors like Aliyun for users in China.

Table of Kubernetes component images for various versions:

| Component | k8s v1.25 | k8s v1.26 | k8s v1.27 |
|-----------|-----------|-----------|-----------|
| kube-apiserver | registry.k8s.io/kube-apiserver:v1.25.x | registry.k8s.io/kube-apiserver:v1.26.x | registry.k8s.io/kube-apiserver:v1.27.x |
| kube-controller-manager | registry.k8s.io/kube-controller-manager:v1.25.x | registry.k8s.io/kube-controller-manager:v1.26.x | registry.k8s.io/kube-controller-manager:v1.27.x |
| kube-scheduler | registry.k8s.io/kube-scheduler:v1.25.x | registry.k8s.io/kube-scheduler:v1.26.x | registry.k8s.io/kube-scheduler:v1.27.x |
| kube-proxy | registry.k8s.io/kube-proxy:v1.25.x | registry.k8s.io/kube-proxy:v1.26.x | registry.k8s.io/kube-proxy:v1.27.x |
| coredns | registry.k8s.io/coredns/coredns:v1.9.3 | registry.k8s.io/coredns/coredns:v1.9.3 | registry.k8s.io/coredns/coredns:v1.10.1 |
| etcd | registry.k8s.io/etcd:3.5.4-0 | registry.k8s.io/etcd:3.5.6-0 | registry.k8s.io/etcd:3.5.7-0 |
| pause | registry.k8s.io/pause:3.8 | registry.k8s.io/pause:3.9 | registry.k8s.io/pause:3.9 |

Sources:
- [pkg/minikube/bootstrapper/images/images.go:35-141]()
- [pkg/minikube/bootstrapper/images/repo.go:19-28]()
- [pkg/minikube/constants/constants_kubeadm_images.go:20-1446]()

## Cache Commands and APIs

Minikube provides commands to manage the cache:

```
minikube cache add <image1> [<image2> ...]    # Add images to local cache
minikube cache delete <image1> [<image2> ...] # Delete images from local cache
minikube cache reload                         # Reload cached images
```

The cache add command stores image references in the Minikube config file and caches the images to disk. The reload command loads images from cache into the container runtime.

Sources:
- [cmd/minikube/cmd/cache.go:39-118]()
- [pkg/minikube/node/cache.go:256-282]()

## Container Runtime Integration

Minikube's image management system integrates with various container runtimes to load and manage images.

```mermaid
flowchart TD
    subgraph "Image Management"
        ImageCache["Image Cache"]
        PreloadCache["Preload Cache"]
    end
    
    subgraph "Container Runtimes"
        Docker["Docker"]
        Containerd["Containerd"]
        CRIO["CRI-O"]
    end
    
    ImageCache -->|"CacheToDaemon()"| Docker
    ImageCache -->|"containerd.Import"| Containerd
    ImageCache -->|"crictl.ImagePull"| CRIO
    
    PreloadCache -->|"Load tarball"| Docker
    PreloadCache -->|"ctr images import"| Containerd
    PreloadCache -->|"crictl.ImageLoad"| CRIO
```

The integration varies by runtime:
- Docker: Uses `docker load` command
- containerd: Uses `ctr images import` command
- CRI-O: Uses `crictl image load` command

Sources:
- [pkg/minikube/download/image.go:283-320]()
- [pkg/minikube/download/image.go:78-122]()
- [pkg/minikube/cruntime/containerd_test.go:25-40]()

## Optimization Techniques

Minikube employs several techniques to optimize image management:

1. **Parallel Image Downloading**: Uses error groups to download images in parallel
2. **Locking Mechanisms**: Prevents multiple instances from downloading the same resource simultaneously
3. **Checksum Verification**: Ensures downloaded resources have not been corrupted or tampered with
4. **Image Version Mapping**: Maps Kubernetes versions to specific image versions and tags
5. **Cache Cleanup**: Periodically cleans up outdated cache entries

Sources:
- [pkg/minikube/image/cache.go:35-191]()
- [pkg/minikube/download/download.go:125-155]()
- [pkg/minikube/download/preload.go:234-285]()
- [pkg/minikube/download/preload.go:290-311]()

## Error Handling and Recovery

Minikube implements robust error handling for download failures:

1. **Retry Mechanisms**: Uses exponential backoff for retry attempts
2. **Fallback Images**: Tries alternative images if preferred ones aren't available
3. **Alternative Sources**: Attempts to download from GitHub releases if registry access fails
4. **Helpful Error Messages**: Provides clear diagnostics when image operations fail

Sources:
- [pkg/minikube/node/cache.go:119-206]()
- [pkg/util/retry/retry.go:34-51]()
- [pkg/minikube/download/image.go:170-196]()

---

