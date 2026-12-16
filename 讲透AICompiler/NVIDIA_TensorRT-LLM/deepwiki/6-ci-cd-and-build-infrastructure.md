<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 6 CI/CD and Build Infrastructure · fetched 2026-11-17 -->

# CI/CD and Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.github/scripts/label_community_user.py](.github/scripts/label_community_user.py)
- [.github/scripts/label_component.py](.github/scripts/label_component.py)
- [.github/scripts/stale_pr_feedback.js](.github/scripts/stale_pr_feedback.js)
- [.github/scripts/stale_pr_feedback.test.js](.github/scripts/stale_pr_feedback.test.js)
- [.github/workflows/auto-assign.yml](.github/workflows/auto-assign.yml)
- [.github/workflows/auto-close-inactive-issues.yml](.github/workflows/auto-close-inactive-issues.yml)
- [.github/workflows/blossom-ci.yml](.github/workflows/blossom-ci.yml)
- [.github/workflows/bot-command.yml](.github/workflows/bot-command.yml)
- [.github/workflows/full-premerge-approval-signal.yml](.github/workflows/full-premerge-approval-signal.yml)
- [.github/workflows/full-premerge-approval.yml](.github/workflows/full-premerge-approval.yml)
- [.github/workflows/l0-test.yml](.github/workflows/l0-test.yml)
- [.github/workflows/label_community_pr.yml](.github/workflows/label_community_pr.yml)
- [.github/workflows/label_component_pr.yml](.github/workflows/label_component_pr.yml)
- [.github/workflows/label_issue.yml](.github/workflows/label_issue.yml)
- [.github/workflows/module-owners.json](.github/workflows/module-owners.json)
- [.github/workflows/post-merge-approval.yml](.github/workflows/post-merge-approval.yml)
- [.github/workflows/stale-pr-feedback-tests.yml](.github/workflows/stale-pr-feedback-tests.yml)
- [ATTRIBUTIONS-Python.md](ATTRIBUTIONS-Python.md)
- [CONTAINER_SOURCE.md](CONTAINER_SOURCE.md)
- [constraints.txt](constraints.txt)
- [docker/Dockerfile.multi](docker/Dockerfile.multi)
- [docker/Makefile](docker/Makefile)
- [docker/common/github_auth.sh](docker/common/github_auth.sh)
- [docker/common/install_base.sh](docker/common/install_base.sh)
- [docker/common/install_nixl.sh](docker/common/install_nixl.sh)
- [docker/common/install_pytorch.sh](docker/common/install_pytorch.sh)
- [docker/common/install_ucx.sh](docker/common/install_ucx.sh)
- [docs/source/developer-guide/ci-overview.md](docs/source/developer-guide/ci-overview.md)
- [jenkins/Build.groovy](jenkins/Build.groovy)
- [jenkins/BuildDockerImage.groovy](jenkins/BuildDockerImage.groovy)
- [jenkins/L0_MergeRequest.groovy](jenkins/L0_MergeRequest.groovy)
- [jenkins/L0_Test.groovy](jenkins/L0_Test.groovy)
- [jenkins/controlCCache.groovy](jenkins/controlCCache.groovy)
- [jenkins/current_image_tags.properties](jenkins/current_image_tags.properties)
- [jenkins/scripts/cbts/README.md](jenkins/scripts/cbts/README.md)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/bolt/internal/stage_llvm_bolt.sh](scripts/bolt/internal/stage_llvm_bolt.sh)
- [scripts/dco_check.py](scripts/dco_check.py)
- [scripts/generate_container_oss_attribution.sh](scripts/generate_container_oss_attribution.sh)
- [scripts/get_wheel_from_package.py](scripts/get_wheel_from_package.py)
- [scripts/test_to_stage_mapping.py](scripts/test_to_stage_mapping.py)
- [tests/integration/defs/.test_durations](tests/integration/defs/.test_durations)

</details>



## Purpose and scope

This page provides a high-level map of TensorRT-LLM’s CI/CD and build infrastructure: Jenkins pipelines, GitHub Actions, Docker image builds, distributed test execution, and artifact handling. The Jenkins scripts set build and artifact locations, select container images, and define shared cache paths; Docker build configuration defines image stages and build inputs. [jenkins/L0_Test.groovy:42-50](), [jenkins/L0_Test.groovy:59-72](), [docker/Dockerfile.multi:15-29](), [docker/Makefile:1-10]()

The sections below summarize how these components fit together and link to child pages for implementation details. [jenkins/L0_MergeRequest.groovy:83-101](), [docker/Makefile:85-121](), [.github/workflows/blossom-ci.yml:16-35]()

Sources: [jenkins/L0_Test.groovy:42-72](), [jenkins/L0_MergeRequest.groovy:83-101](), [docker/Dockerfile.multi:15-29](), [docker/Makefile:1-10](), [docker/Makefile:85-121](), [.github/workflows/blossom-ci.yml:16-35]()

## Jenkins Pipeline Architecture

Jenkins is the main orchestration layer represented in the provided pipeline scripts. `L0_MergeRequest.groovy` configures pre-merge and release-check modes, stage choices, and test-reuse options; `Build.groovy` and `BuildDockerImage.groovy` configure build and image-build jobs; `L0_Test.groovy` contains test-pipeline configuration, including artifact paths and infrastructure settings. [jenkins/L0_MergeRequest.groovy:32-52](), [jenkins/L0_MergeRequest.groovy:83-101](), [jenkins/Build.groovy:25-45](), [jenkins/BuildDockerImage.groovy:22-48](), [jenkins/L0_Test.groovy:42-51]()

For details, see [Jenkins Pipeline Architecture](#6.1).

Sources: [jenkins/L0_MergeRequest.groovy:32-52](), [jenkins/L0_MergeRequest.groovy:83-101](), [jenkins/Build.groovy:25-45](), [jenkins/BuildDockerImage.groovy:22-48](), [jenkins/L0_Test.groovy:42-51]()

### Jenkins pipeline: code entities

This diagram maps the pipeline roles described above to the corresponding Groovy scripts and configuration symbols. [jenkins/L0_MergeRequest.groovy:83-101](), [jenkins/Build.groovy:25-45](), [jenkins/BuildDockerImage.groovy:22-48](), [jenkins/L0_Test.groovy:42-51]()

```mermaid
graph TD
    L0MR["L0_MergeRequest.groovy"] -->|"configures stages and mode"| StageChoices["RELEASE_CHECK_CHOICE / BUILD_CHECK_CHOICE / X86_TEST_CHOICE"]
    L0MR -->|"coordinates pipeline inputs"| Reuse["REUSE_TEST / REUSE_STAGE_LIST"]
    Build["Build.groovy"] -->|"configures build job"| BuildConfigs["BUILD_CONFIGS"]
    BuildDocker["BuildDockerImage.groovy"] -->|"configures image build"| ImageName["IMAGE_NAME"]
    L0Test["L0_Test.groovy"] -->|"sets test artifact location"| ArtifactPath["ARTIFACT_PATH / UPLOAD_PATH"]
```

Sources: [jenkins/L0_MergeRequest.groovy:83-101](), [jenkins/L0_MergeRequest.groovy:142-149](), [jenkins/Build.groovy:92-137](), [jenkins/BuildDockerImage.groovy:22-48](), [jenkins/L0_Test.groovy:42-51]()

## Docker Multi-Stage Builds

`docker/Dockerfile.multi` provides the Docker build definition, starting from a PyTorch base image and defining `base` and `devel` stages. The `devel` stage installs developer and CUDA-related components, applies Python constraints, and installs UCX, NIXL, and etcd through helper scripts. [docker/Dockerfile.multi:15-29](), [docker/Dockerfile.multi:57-82](), [docker/Dockerfile.multi:92-122](), [docker/Dockerfile.multi:107-117]()

The `docker/Makefile` passes build arguments to `docker buildx`, supports selecting a target stage and platform, and provides build, push, and pull rules. Jenkins image jobs use image tags and a staging registry path; the exact image-stage and BOLT overlay workflow is covered in the child page. [docker/Makefile:33-65](), [docker/Makefile:94-121](), [docker/Makefile:126-140](), [jenkins/BuildDockerImage.groovy:22-24](), [jenkins/BuildDockerImage.groovy:50-74]()

For details, see [Docker Multi-Stage Builds](#6.2).

Sources: [docker/Dockerfile.multi:15-29](), [docker/Dockerfile.multi:57-82](), [docker/Dockerfile.multi:92-122](), [docker/Makefile:33-65](), [docker/Makefile:94-140](), [jenkins/BuildDockerImage.groovy:22-24](), [jenkins/BuildDockerImage.groovy:50-74]()

### Docker build: code entities

This diagram connects the Docker build concepts to concrete stages, scripts, and Makefile variables. [docker/Dockerfile.multi:15-29](), [docker/Dockerfile.multi:57-82](), [docker/Dockerfile.multi:107-117](), [docker/Makefile:33-65](), [docker/Makefile:94-121]()

```mermaid
graph TD
    Makefile["docker/Makefile"] -->|"passes build arguments"| Buildx["docker buildx build"]
    Buildx -->|"uses definition"| Dockerfile["docker/Dockerfile.multi"]
    Dockerfile --> Base["base"]
    Base --> Devel["devel"]
    Devel -->|"installs dependencies"| InstallUCX["install_ucx.sh"]
    Devel -->|"installs dependencies"| InstallNIXL["install_nixl.sh"]
    Devel -->|"installs dependencies"| InstallEtcd["install_etcd.sh"]
    Makefile -->|"selects target"| Stage["STAGE"]
    Makefile -->|"selects platform"| Platform["PLATFORM"]
```

Sources: [docker/Dockerfile.multi:15-29](), [docker/Dockerfile.multi:57-82](), [docker/Dockerfile.multi:107-117](), [docker/Makefile:33-65](), [docker/Makefile:94-121]()

## Slurm Test Execution

Jenkins test configuration includes SLURM-specific resource and timeout settings, along with a retry limit for SLURM infrastructure failures. The pipeline also defines GPU categories associated with driver requirements. [jenkins/L0_Test.groovy:85-87](), [jenkins/L0_Test.groovy:124-127](), [jenkins/L0_Test.groovy:143-160]()

For details on distributed GPU execution, helper scripts, and multi-node orchestration, see [Slurm Test Execution](#6.3).

Sources: [jenkins/L0_Test.groovy:85-87](), [jenkins/L0_Test.groovy:124-127](), [jenkins/L0_Test.groovy:143-160]()

## Artifact Management and Caching

Jenkins scripts configure artifact and upload paths using job and build identifiers. They also define a persistent `CCACHE_DIR`; the test pipeline separately defines a model-cache directory. Docker image references are maintained in `jenkins/current_image_tags.properties`, which documents compatibility expectations for its property-file format. [jenkins/L0_Test.groovy:48-50](), [jenkins/L0_Test.groovy:135-136](), [jenkins/Build.groovy:31-32](), [jenkins/BuildDockerImage.groovy:33-34](), [jenkins/current_image_tags.properties:1-20]()

GitHub Actions provide a complementary entry point: `Blossom-CI` can be dispatched manually or triggered by pull-request comments, and its authorization job runs on the `blossom` runner. The Docker development stage also invokes `generate_container_oss_attribution.sh`; Python dependency attributions are recorded in `ATTRIBUTIONS-Python.md`. [`.github/workflows/blossom-ci.yml:16-35](), [docker/Dockerfile.multi:136-138](), [ATTRIBUTIONS-Python.md:18-22]()

For details on artifact storage, caching, attribution, and automated checks, see [Artifact Management and Caching](#6.4).

Sources: [jenkins/L0_Test.groovy:48-50](), [jenkins/L0_Test.groovy:135-136](), [jenkins/Build.groovy:31-32](), [jenkins/BuildDockerImage.groovy:33-34](), [jenkins/current_image_tags.properties:1-20](), [.github/workflows/blossom-ci.yml:16-35](), [docker/Dockerfile.multi:136-138](), [ATTRIBUTIONS-Python.md:18-22]()

## Summary of Subpages

- [Jenkins Pipeline Architecture](#6.1) — Jenkins Groovy scripts and pipeline orchestration.
- [Docker Multi-Stage Builds](#6.2) — Docker stages, image creation, build targets, and BOLT profile overlays.
- [Slurm Test Execution](#6.3) — SLURM-based distributed GPU test execution.
- [Artifact Management and Caching](#6.4) — Artifact storage, caching, attribution, and GitHub Actions workflows.

Sources: [jenkins/L0_MergeRequest.groovy:83-101](), [jenkins/L0_Test.groovy:42-51](), [docker/Dockerfile.multi:15-29](), [docker/Makefile:94-140](), [.github/workflows/blossom-ci.yml:16-35]()

---

