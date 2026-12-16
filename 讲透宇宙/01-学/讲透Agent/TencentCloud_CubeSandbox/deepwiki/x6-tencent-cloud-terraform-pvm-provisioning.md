<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page Tencent Cloud Terraform & PVM Provisioning · fetched 2026-11-13 -->

# Tencent Cloud Terraform & PVM Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeEgress/Dockerfile](CubeEgress/Dockerfile)
- [CubeEgress/lua/admin.lua](CubeEgress/lua/admin.lua)
- [CubeEgress/openresty/Dockerfile](CubeEgress/openresty/Dockerfile)
- [CubeEgress/openresty/Makefile](CubeEgress/openresty/Makefile)
- [Cubelet/pkg/cubelet/versioninfo/collector.go](Cubelet/pkg/cubelet/versioninfo/collector.go)
- [Cubelet/pkg/cubelet/versioninfo/collector_test.go](Cubelet/pkg/cubelet/versioninfo/collector_test.go)
- [configs/kernel-oc9.aarch64.config](configs/kernel-oc9.aarch64.config)
- [configs/kernel-oc9.x86_64.config](configs/kernel-oc9.x86_64.config)
- [deploy/kubernetes/chart/scripts/test-service-nodeport.sh](deploy/kubernetes/chart/scripts/test-service-nodeport.sh)
- [deploy/kubernetes/chart/templates/api.yaml](deploy/kubernetes/chart/templates/api.yaml)
- [deploy/kubernetes/chart/templates/node-installer-daemonset.yaml](deploy/kubernetes/chart/templates/node-installer-daemonset.yaml)
- [deploy/kubernetes/chart/templates/proxy-service.yaml](deploy/kubernetes/chart/templates/proxy-service.yaml)
- [deploy/kubernetes/images/scripts/test-stage-kernel-select.sh](deploy/kubernetes/images/scripts/test-stage-kernel-select.sh)
- [deploy/one-click/terraform/tencentcloud/destroy.sh](deploy/one-click/terraform/tencentcloud/destroy.sh)
- [deploy/one-click/terraform/tencentcloud/main.tf](deploy/one-click/terraform/tencentcloud/main.tf)
- [deploy/one-click/terraform/tencentcloud/tke-addons.tf](deploy/one-click/terraform/tencentcloud/tke-addons.tf)
- [deploy/one-click/tests/test_release_manifest_contract.sh](deploy/one-click/tests/test_release_manifest_contract.sh)
- [deploy/pvm/build-pvm-guest-vmlinux.sh](deploy/pvm/build-pvm-guest-vmlinux.sh)
- [deploy/pvm/build-pvm-host-kernel-pkg.sh](deploy/pvm/build-pvm-host-kernel-pkg.sh)
- [deploy/pvm/common.sh](deploy/pvm/common.sh)
- [deploy/pvm/configs/README.md](deploy/pvm/configs/README.md)
- [deploy/pvm/configs/pvm_guest](deploy/pvm/configs/pvm_guest)
- [deploy/pvm/configs/pvm_host](deploy/pvm/configs/pvm_host)
- [deploy/pvm/grub/host_grub_config.sh](deploy/pvm/grub/host_grub_config.sh)
- [deploy/pvm/pvm_setup.sh](deploy/pvm/pvm_setup.sh)
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md](docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md)
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md](docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md)
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md](docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md)
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md](docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md)
- [examples/snapshot-rollback-clone/bench_clone_concurrency.py](examples/snapshot-rollback-clone/bench_clone_concurrency.py)
- [examples/snapshot-rollback-clone/bench_create_concurrency.py](examples/snapshot-rollback-clone/bench_create_concurrency.py)
- [examples/snapshot-rollback-clone/bench_pause_resume_concurrency.py](examples/snapshot-rollback-clone/bench_pause_resume_concurrency.py)
- [examples/snapshot-rollback-clone/bench_rollback_concurrency.py](examples/snapshot-rollback-clone/bench_rollback_concurrency.py)
- [examples/snapshot-rollback-clone/bench_snapshot_concurrency.py](examples/snapshot-rollback-clone/bench_snapshot_concurrency.py)
- [examples/snapshot-rollback-clone/bench_snapshot_dirty.py](examples/snapshot-rollback-clone/bench_snapshot_dirty.py)

</details>



This page details the CubeSandbox deployment on Tencent Cloud using Terraform. It covers the provisioning of a Kubernetes cluster (TKE) for the control plane and CVM instances for compute nodes, including state synchronization and phased application. It also describes optional configurations for Tencent Cloud Load Balancer (CLB), Tencent Container Registry (TCR), and Cloud File Storage (CFS). Furthermore, this page delves into the PVM (Parallel Virtual Machine) host and guest kernel packaging, located in `deploy/pvm/`, and references performance benchmarks conducted on Tencent Cloud infrastructure.

Sources:
- [deploy/one-click/terraform/tencentcloud/tke-addons.tf]()
- [deploy/pvm/build-pvm-host-kernel-pkg.sh]()
- [deploy/pvm/build-pvm-guest-vmlinux.sh]()
- [deploy/pvm/configs/pvm_guest]()
- [configs/kernel-oc9.x86_64.config]()
- [configs/kernel-oc9.aarch64.config]()
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]()
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]()
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]()
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]()

## Tencent Cloud Terraform Deployer

The `deploy/one-click/terraform/tencentcloud/` directory contains the Terraform configuration for deploying CubeSandbox on Tencent Cloud. This setup provisions a Tencent Kubernetes Engine (TKE) cluster for the CubeSandbox control plane components and Tencent Cloud Virtual Machine (CVM) instances to act as compute nodes.

### Architecture Overview

The deployment leverages Terraform to manage the lifecycle of Tencent Cloud resources. The control plane services like `CubeMaster`, `CubeAPI`, `CubeOps`, `CubeProxy`, `CubeWebUI`, `CubeLifecycleManager`, and `CubeTemplateCenter` are deployed as Kubernetes resources within the TKE cluster. Compute nodes, where sandboxes actually run, are provisioned as CVM instances.

Optional services like Tencent Container Registry (TCR) for image storage, Cloud Load Balancer (CLB) for external access, and Cloud File Storage (CFS) for shared storage are also configurable.

#### Terraform Configuration (`tke-addons.tf`)

The `tke-addons.tf` file [deploy/one-click/terraform/tencentcloud/tke-addons.tf]() defines the Kubernetes resources that are deployed into the TKE cluster. It uses `locals` to manage image registries, namespaces, and various CubeSandbox component images.

- **Image Registry Configuration**: The `image_registry` and `image_namespace` locals are dynamically set based on the `use_tcr` variable. If `use_tcr` is true, images are pulled from a Tencent Container Registry instance created specifically for the deployment; otherwise, public images are used [deploy/one-click/terraform/tencentcloud/tke-addons.tf:7-14]().
- **CubeSandbox Component Images**: Each CubeSandbox component (e.g., `cube_master_image`, `cube_api_image`) has its image path constructed using the determined `image_registry` and `image_namespace` [deploy/one-click/terraform/tencentcloud/tke-addons.tf:15-21]().
- **Database and User Configuration**: `cube_db`, `cube_user`, and `cube_password` are wired through Terraform variables, ensuring consistency across the MySQL account, the `cube-master` configuration secret, and health checks [deploy/one-click/terraform/tencentcloud/tke-addons.tf:29-31]().
- **CubeMaster and CubeOps URLs**: Internal Kubernetes service DNS names are used for inter-service communication within the cluster, such as `http://cubemaster.cubesandbox.svc.cluster.local:8089` for CubeMaster [deploy/one-click/terraform/tencentcloud/tke-addons.tf:35-36]().
- **CubeMaster High Availability**: `cubemaster_replicas` determines the number of `CubeMaster` instances, which are backed by a shared CFS store. The `cubemaster_priority_select_num` ensures multi-node scheduling by picking from top-scored compute nodes [deploy/one-click/terraform/tencentcloud/tke-addons.tf:43-53]().
- **Artifact Store**: When CFS is not used (`use_cfs=false`), a fixed host directory `/data/cube-sandbox/cubemaster-artifact-store` is used as the artifact store for `CubeMaster` and `CubeTemplateCenter` [deploy/one-click/terraform/tencentcloud/tke-addons.tf:49]().
- **Nginx Configuration**: The `webui_nginx_conf` and `cubeproxy_nginx_conf` locals define the Nginx configurations for the WebUI and CubeProxy, respectively. These configurations handle routing, proxying, and SSL termination [deploy/one-click/terraform/tencentcloud/tke-addons.tf:61-133]().

#### Diagram: Tencent Cloud Terraform Deployment Flow
```mermaid
graph TD
    A[Terraform Apply] --> B{Tencent Cloud Provider}
    B --> C[TKE Cluster Provisioning]
    B --> D[CVM Compute Nodes Provisioning]
    C --> E[Kubernetes Addons Deployment]
    E --> F[CubeMaster Deployment]
    E --> G[CubeAPI Deployment]
    E --> H[CubeOps Deployment]
    E --> I[CubeProxy Deployment]
    E --> J[CubeWebUI Deployment]
    E --> K[CubeLifecycleManager Deployment]
    E --> L[CubeTemplateCenter Deployment]
    D --> M[Cubelet Installation on CVMs]
    F --> N[MySQL Database]
    F --> O[Redis Cache]
    G --> F
    H --> F
    I --> G
    J --> H
    K --> O
    L --> N
    subgraph Optional Services
        P[TCR Instance]
        Q[CLB for External Access]
        R[CFS for Shared Storage]
    end
    B --> P
    B --> Q
    B --> R
    P --> E
    R --> F
    R --> L
    Q --> I
```
Sources:
- [deploy/one-click/terraform/tencentcloud/tke-addons.tf:7-133]()

### State Sync and Phased Apply

The deployment process includes mechanisms for state synchronization and phased application, particularly important during `terraform destroy` operations.

The `destroy.sh` script [deploy/one-click/terraform/tencentcloud/destroy.sh]() ensures that the local Terraform state is reconciled with the actual cloud environment before destruction. This is crucial for adopting and tearing down any out-of-band stateful resources (resources existing in the cloud but not in the local state), preventing orphaned resources that could incur costs [deploy/one-click/terraform/tencentcloud/destroy.sh:26-30]().

The script loads saved environment variables from `.env` to ensure that the destroy operation uses the exact same configuration as the deployment, preventing plan drift [deploy/one-click/terraform/tencentcloud/destroy.sh:35-40](). It also re-exports critical Terraform variables like `TF_VAR_compute_node_count` and `TF_VAR_tke_node_count` to match the deployed topology, ensuring that all compute nodes are accounted for during destruction [deploy/one-click/terraform/tencentcloud/destroy.sh:69-72]().

Before destroying the TKE cluster, the script ensures that Kubernetes addons are deleted first by writing the latest kubeconfig to a local file, allowing Terraform to connect to the cluster and manage its resources [deploy/one-click/terraform/tencentcloud/destroy.sh:109-113]().

#### Diagram: Terraform State Sync and Destroy
```mermaid
graph TD
    A[Start Destroy.sh] --> B[Set Umask 077]
    B --> C[Load Saved Environment Variables from .env]
    C --> D{Tencent Cloud Credentials Set?}
    D -- No --> E[Error: Credentials Missing]
    D -- Yes --> F[Export TF_VARs for SSH, MySQL, Redis, Node Counts]
    F --> G[Create .kube Directory]
    G --> H{Terraform .terraform Directory Exists?}
    H -- No --> I[terraform init]
    H -- Yes --> J[Skip terraform init]
    I --> K[Call ss_sync_state with SS_MODE=destroy]
    J --> K
    K --> L{TKE Cluster Exists in State?}
    L -- Yes --> M[Get TKE Kubeconfig]
    L -- Yes --> N[Write Kubeconfig to .kube/config]
    N --> O[terraform destroy -target=kubernetes_addons]
    O --> P[terraform destroy -target=tke_cluster]
    L -- No --> Q[Skip TKE Cluster Destroy]
    P --> R[terraform destroy -target=all_other_resources]
    Q --> R
    R --> S[Final Cleanup and Summary]
    E --> T[Exit 1]
```
Sources:
- [deploy/one-click/terraform/tencentcloud/destroy.sh:1-113]()

## PVM Host/Guest Kernel Packaging

CubeSandbox utilizes custom-built Linux kernels for both the host and guest environments to optimize performance and enable specific features like nested virtualization. These kernels are referred to as PVM (Parallel Virtual Machine) kernels. The `deploy/pvm/` directory contains the scripts and configurations for building these kernels.

### PVM Host Kernel

The PVM host kernel is designed to run on the physical or virtual machine hosting CubeSandbox. It includes necessary configurations for virtualization and performance.

The `build-pvm-host-kernel-pkg.sh` script [deploy/pvm/build-pvm-host-kernel-pkg.sh]() is responsible for building the PVM host kernel installation package.
- It clones the `OpenCloudOS-Kernel.git` repository at a specific tag (e.g., `6.6.69-1.2.cubesandbox`) [deploy/pvm/build-pvm-host-kernel-pkg.sh:37]().
- It applies a custom kernel `.config` file, which can be either fetched from a URL or provided locally [deploy/pvm/build-pvm-host-kernel-pkg.sh:38-44](). The default local config file is `deploy/pvm/configs/pvm_host`.
- It then builds an RPM or DEB package based on the host distribution family [deploy/pvm/build-pvm-host-kernel-pkg.sh:58-111]().
- The script ensures all necessary build dependencies are installed before compilation [deploy/pvm/build-pvm-host-kernel-pkg.sh:128-144]().

The `deploy/pvm/configs/pvm_host` file contains the kernel configuration for the PVM host. This configuration is optimized for running virtual machines and includes features like `CONFIG_PREEMPT_NONE=y` for reduced preemption latency and `CONFIG_BPF=y` for eBPF support.

Sources:
- [deploy/pvm/build-pvm-host-kernel-pkg.sh:1-160]()
- [deploy/pvm/configs/pvm_host]()

### PVM Guest Kernel

The PVM guest kernel is a highly optimized kernel that runs inside the CubeSandbox MicroVMs. It is stripped down to include only essential drivers and features required for the sandbox environment, contributing to the fast boot times and low overhead.

The `build-pvm-guest-vmlinux.sh` script [deploy/pvm/build-pvm-guest-vmlinux.sh]() builds the `vmlinux` image for the PVM guest kernel.
- Similar to the host kernel script, it clones the `OpenCloudOS-Kernel.git` repository [deploy/pvm/build-pvm-guest-vmlinux.sh:36]().
- It applies a specific `.config` file for the guest kernel, `deploy/pvm/configs/pvm_guest` [deploy/pvm/build-pvm-guest-vmlinux.sh:44-45]().
- Instead of packaging, it builds only the `vmlinux` target, which is the uncompressed Linux kernel executable [deploy/pvm/build-pvm-guest-vmlinux.sh:54-61]().
- The `objcopy -S vmlinux.full vmlinux` command is used to strip symbols from the `vmlinux` image, reducing its size [deploy/pvm/build-pvm-guest-vmlinux.sh:60]().

The `deploy/pvm/configs/pvm_guest` file [deploy/pvm/configs/pvm_guest]() defines the configuration for the guest kernel. Key aspects include:
- **Minimalism**: Many non-essential modules and features are disabled to reduce kernel size and boot time.
- **Virtualization Support**: Configurations relevant to running as a guest in a virtualized environment are enabled.
- **Tencent Compiler**: The kernel is compiled with `gcc (Tencent Compiler 12.3.1.4) 12.3.1 20230912 (TencentOS 12.3.1.4-2)` [deploy/pvm/configs/pvm_guest:5]().
- **Local Version**: The `CONFIG_LOCALVERSION` is set to `"-opencloudos9.cubesandbox.pvm.guest"` [deploy/pvm/configs/pvm_guest:33](), indicating its specific use case.
- **BPF Support**: `CONFIG_BPF=y` and `CONFIG_BPF_JIT=y` are enabled for eBPF functionality within the guest [deploy/pvm/configs/pvm_guest:110-118]().
- **Preemption**: `CONFIG_PREEMPT_NONE=y` is configured, indicating a non-preemptible kernel, which can be beneficial for certain real-time or low-latency workloads by reducing context switching overhead [deploy/pvm/configs/pvm_guest:128]().

Sources:
- [deploy/pvm/build-pvm-guest-vmlinux.sh:1-111]()
- [deploy/pvm/configs/pvm_guest:1-258]()

## Performance Benchmarks

CubeSandbox's performance, particularly cold-start latency and concurrency, is a critical metric. Benchmarks are conducted on Tencent Cloud infrastructure, including bare-metal and CVM instances with PVM kernels.

### Bare-Metal Benchmarks

The `docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md` [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]() and its Chinese counterpart `docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md` [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]() detail performance benchmarks on Tencent Cloud Memory-optimized Bare Metal Instance BMI5.

- **Hardware**: Tencent Cloud BMI5 with Intel Xeon Platinum 8255C (96 logical cores, 375 GiB memory) running OpenCloudOS (TencentOS Server 4) kernel 6.6.119 x86_64 [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:29-37]().
- **Sandbox Spec**: 2 vCPU / 2 GiB memory, using `cube-sandbox-cn.tencentcloudcr.com/cube-sandbox/sandbox-code:latest` image, CoW reflink storage, and soft-dirty memory tracking [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:47-52]().
- **Cold-Start Latency**: Single-concurrent sandbox creation latency is approximately 48 ms (min 43.5 ms / p95 57.4 ms) [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:169]().
- **Concurrency Scaling**: At 20 concurrent requests, throughput reaches 180.9 sandboxes/second, with an amortized per-sandbox time of 5.5 ms [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:160-166]().
- **Single-Host Density**: The memory overhead per sandbox is measured by incrementally launching sandboxes and observing memory usage.

### PVM Cloud Server Benchmarks

The `docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md` [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]() and its Chinese version `docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md` [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]() provide benchmarks on a Tencent Cloud Standard CVM SA9.4XLARGE32 running a PVM kernel.

- **Hardware**: Tencent Cloud SA9.4XLARGE32 with AMD EPYC 9K65 (16 logical cores, 32 GiB memory) running OpenCloudOS 9.4 with kernel `6.6.69-opencloudos9.cubesandbox.pvm.host` [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:30-41](). This setup supports nested virtualization, allowing CubeSandbox to run on a standard cloud server [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:43]().
- **Sandbox Spec**: Same as bare-metal benchmarks: 2 vCPU / 2 GiB memory, `cube-sandbox-cn.tencentcloudcr.com/cube-sandbox/sandbox-code:latest` image, CoW reflink storage, and soft-dirty memory tracking [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:47-52]().
- **Cold-Start Latency**: Single-concurrent sandbox creation latency is approximately 67 ms (min 55.9 ms / P95 78.2 ms) [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:173]().
- **Concurrency Scaling**: At 10 concurrent requests, the amortized per-sandbox time is 17.1 ms [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:174]().
- **Single-Host Density**: The memory overhead per sandbox is approximately 27-34 MB [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:223-231]().

These benchmarks demonstrate CubeSandbox's ability to achieve low cold-start latencies and high concurrency on both bare-metal and virtualized Tencent Cloud environments.

Sources:
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:1-233]()
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:1-233]()
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:1-159]()
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:1-232]()

---

