<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 3 Backends · fetched 2026-11-16 -->

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/configurators.py](src/dstack/_internal/core/backends/configurators.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/models.py](src/dstack/_internal/core/backends/models.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/models/backends/__init__.py](src/dstack/_internal/core/models/backends/__init__.py)
- [src/dstack/_internal/core/models/backends/base.py](src/dstack/_internal/core/models/backends/base.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/server/routers/backends.py](src/dstack/_internal/server/routers/backends.py)
- [src/dstack/_internal/server/services/backends/__init__.py](src/dstack/_internal/server/services/backends/__init__.py)
- [src/dstack/_internal/server/services/config.py](src/dstack/_internal/server/services/config.py)
- [src/tests/_internal/server/routers/test_backends.py](src/tests/_internal/server/routers/test_backends.py)
- [src/tests/_internal/server/services/test_config.py](src/tests/_internal/server/services/test_config.py)

</details>



The backends system is a core component of dstack that enables provisioning and management of compute resources across different cloud providers, marketplaces, and on-premises infrastructure. Backends provide a unified abstraction layer that allows dstack to work consistently across diverse compute environments while leveraging each platform's specific capabilities.

For information about configuration of backends, see the Server Configuration documentation. For information about the runners that execute within provisioned instances, see [Execution Layer](#4).

## Backend Architecture

The backend system follows a modular architecture with a base `Compute` interface that defines the common methods all backends must implement. This is extended by various capability-specific interfaces that backends can implement based on the features they support.

```mermaid
graph TD
    subgraph "Server Components"
        Services["Services\n(runs, fleets, volumes)"]
        BackgroundTasks["Background Tasks\n(process_instances, process_jobs)"]
    end
    
    subgraph "Backend Abstraction Layer"
        Compute["Compute Interface\n(base/compute.py)"]
        CreateInstance["ComputeWithCreateInstanceSupport"]
        MultiNode["ComputeWithMultinodeSupport"]
        PlacementGroup["ComputeWithPlacementGroupSupport"]
        Gateway["ComputeWithGatewaySupport"]
        Volume["ComputeWithVolumeSupport"]
    end
    
    subgraph "Backend Implementations"
        CloudBackends["Cloud Backends\n(AWS, GCP, Azure, OCI, Nebius)"]
        MarketplaceBackends["GPU Backends\n(Lambda, RunPod, etc.)"]
        OnPremBackends["On-Prem Backends\n(Kubernetes, Slurm)"]
    end
    
    subgraph "Cloud Resources"
        VMs["Virtual Machines"]
        Containers["Containers"]
        Disks["Storage Volumes"]
        Networks["Networks & Gateways"]
    end
    
    Services --> Compute
    BackgroundTasks --> Compute
    
    Compute --> CreateInstance
    Compute --> MultiNode
    Compute --> PlacementGroup
    Compute --> Gateway
    Compute --> Volume
    
    CreateInstance --> CloudBackends
    CreateInstance --> MarketplaceBackends
    MultiNode --> CloudBackends
    PlacementGroup --> CloudBackends
    Gateway --> CloudBackends
    Gateway --> OnPremBackends
    Volume --> CloudBackends
    Volume --> MarketplaceBackends
    
    CloudBackends --> VMs
    CloudBackends --> Disks
    CloudBackends --> Networks
    MarketplaceBackends --> Containers
    OnPremBackends --> Containers
    OnPremBackends --> Networks
```

Sources: [src/dstack/_internal/core/backends/base/compute.py:105-128](), [src/dstack/_internal/core/backends/aws/compute.py:116-128](), [src/dstack/_internal/core/backends/gcp/compute.py:105-117]()

## Backend Interfaces

The backend system is built on a hierarchy of interfaces that define the capabilities each backend can provide. For a deep dive into these interfaces, see [Backend Architecture](#3.1).

### Base Compute Interface

The `Compute` abstract base class defines the minimal functionality all backends must implement:

```mermaid
classDiagram
    class Compute {
        <<abstract>>
        +get_offers(requirements, full_offers, unallocated_resources) Iterator[InstanceOfferWithAvailability]
        +run_job(run, job, instance_offer, ...) JobProvisioningData
        +terminate_instance(instance_id, region, backend_data) void
        +update_provisioning_data(provisioning_data, ...) void
    }
    
    class ComputeWithCreateInstanceSupport {
        <<interface>>
        +create_instance(instance_offer, instance_config, placement_group) JobProvisioningData
    }
    
    class ComputeWithMultinodeSupport {
        <<interface>>
    }
    
    class ComputeWithPlacementGroupSupport {
        <<interface>>
        +create_placement_group(placement_group) PlacementGroupProvisioningData
        +delete_placement_group(placement_group) void
    }
    
    class ComputeWithGatewaySupport {
        <<interface>>
        +create_gateway(configuration) GatewayProvisioningData
        +terminate_gateway(instance_id, configuration) void
    }
    
    class ComputeWithVolumeSupport {
        <<interface>>
        +register_volume(volume) VolumeProvisioningData
        +create_volume(volume) VolumeProvisioningData
        +delete_volume(volume) void
        +attach_volume(volume, instance_id) VolumeAttachmentData
        +detach_volume(volume, instance_id, force) void
    }
    
    Compute <|-- ComputeWithCreateInstanceSupport
    Compute <|-- ComputeWithMultinodeSupport
    Compute <|-- ComputeWithPlacementGroupSupport
    Compute <|-- ComputeWithGatewaySupport
    Compute <|-- ComputeWithVolumeSupport
```

Sources: [src/dstack/_internal/core/backends/base/compute.py:105-190](), [src/dstack/_internal/core/backends/base/compute.py:203-210](), [src/dstack/_internal/core/backends/base/compute.py:220-244](), [src/dstack/_internal/core/backends/base/compute.py:247-273](), [src/dstack/_internal/core/backends/base/compute.py:288-336]()

## Backend Types and Implementations

dstack supports various cloud providers and marketplaces. These are broadly categorized into major cloud providers and specialized GPU providers.

### Major Cloud Providers
These backends typically support the full range of features including multinode placement, VPC integration, and managed volumes.
- **AWS**: Implemented in `AWSCompute` [src/dstack/_internal/core/backends/aws/compute.py:116-128]().
- **GCP**: Implemented in `GCPCompute` [src/dstack/_internal/core/backends/gcp/compute.py:105-117]().
- **Azure**: Implemented in `AzureCompute` [src/dstack/_internal/core/backends/azure/compute.py:85-93]().
- **OCI**: Implemented in `OCICompute` [src/dstack/_internal/core/backends/oci/compute.py:55-62]().

For implementation details, see [Cloud Provider Implementations](#3.2).

### GPU and Marketplace Providers
Specialized backends for GPU-heavy workloads, often container-based or simplified VM provisioning.
- **Nebius**: Implemented in `NebiusCompute` [src/dstack/_internal/core/backends/nebius/compute.py:92-100]().
- **Lambda Labs**: Implemented in `LambdaCompute`.
- **RunPod, VastAI, TensorDock**: Specialized implementations for spot GPU marketplaces.

For details, see [GPU Provider Implementations](#3.3).

## Instance Offering System

dstack uses a unified catalog system called `gpuhunt` to discover and filter instances across all backends.

1. **Catalog Querying**: Backends use `get_catalog_offers` [src/dstack/_internal/core/backends/base/offers.py:45-83]() to retrieve baseline data.
2. **Availability Checks**: Each backend implements `get_all_offers_with_availability` [src/dstack/_internal/core/backends/aws/compute.py:160-184]() to check real-time quotas and capacity.
3. **Offer Modifiers**: The system uses `OfferModifier` [src/dstack/_internal/core/backends/base/offers.py:23]() to adjust offer resources (e.g., configurable disk size) based on requirements.

For details, see [Instance Offering System](#3.4).

## Resource Provisioning

Provisioning involves transforming a `JobSpec` or `InstanceConfiguration` into a running resource.

- **User Data**: Backends generate cloud-init scripts using `get_user_data` [src/dstack/_internal/core/backends/base/compute.py:40]() to bootstrap the `dstack-shim`.
- **Networking**: VPC and subnet selection logic (e.g., `check_vpc` in GCP [src/dstack/_internal/core/backends/gcp/resources.py:67-113]()) ensures connectivity.
- **Provisioning Data**: The transition from `JobProvisioningData` to a fully active instance is managed by `update_provisioning_data` [src/dstack/_internal/core/backends/base/compute.py:174-188]().

For details, see [Resource Provisioning](#3.5).

## Kubernetes Backend

The Kubernetes backend is a specialized implementation that treats a K8s cluster as a compute provider. It supports multi-context configuration and maps dstack jobs to Kubernetes Pods.

For details, see [Kubernetes Backend](#3.6).

## Mapping: Code Entities to System Concepts

The following diagram maps high-level provisioning concepts to their specific class implementations within the backend system.

```mermaid
graph LR
    subgraph "Logic Entities"
        Config["Backend Configuration"]
        Discovery["Offer Discovery"]
        Lifecycle["Instance Lifecycle"]
    end

    subgraph "Code Implementation"
        Configurator["Configurator Class\n(e.g., AWSConfigurator)"]
        ComputeClass["Compute Class\n(e.g., AWSCompute)"]
        ProvisioningData["JobProvisioningData\n(core/models/runs.py)"]
    end

    Config --- Configurator
    Discovery --- ComputeClass
    Lifecycle --- ComputeClass
    ComputeClass -- returns --> ProvisioningData

    style Configurator stroke-dasharray: 5 5
    style ComputeClass stroke-width: 2px
```

Sources: [src/dstack/_internal/core/backends/base/compute.py:105](), [src/dstack/_internal/server/services/backends/__init__.py:15-18](), [src/dstack/_internal/core/models/runs.py:73]()

---

