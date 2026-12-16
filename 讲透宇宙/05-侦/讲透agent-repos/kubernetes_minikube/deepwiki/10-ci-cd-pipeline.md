<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 10 CI/CD Pipeline · fetched 2026-11-19 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/leaderboard.yml](.github/workflows/leaderboard.yml)
- [.github/workflows/time-to-k8s-public-chart.yml](.github/workflows/time-to-k8s-public-chart.yml)
- [.github/workflows/time-to-k8s.yml](.github/workflows/time-to-k8s.yml)
- [.github/workflows/translations.yml](.github/workflows/translations.yml)
- [.github/workflows/update-gh-version.yml](.github/workflows/update-gh-version.yml)
- [.github/workflows/update-golang-version.yml](.github/workflows/update-golang-version.yml)
- [.github/workflows/update-golint-version.yml](.github/workflows/update-golint-version.yml)
- [.github/workflows/update-gopogh-version.yml](.github/workflows/update-gopogh-version.yml)
- [.github/workflows/update-gotestsum-version.yml](.github/workflows/update-gotestsum-version.yml)
- [.github/workflows/update-k8s-versions.yml](.github/workflows/update-k8s-versions.yml)
- [.github/workflows/update-kubeadm-constants.yml](.github/workflows/update-kubeadm-constants.yml)
- [.github/workflows/yearly-leaderboard.yml](.github/workflows/yearly-leaderboard.yml)
- [hack/jenkins/common.ps1](hack/jenkins/common.ps1)
- [hack/jenkins/common.sh](hack/jenkins/common.sh)
- [hack/jenkins/installers/check_install_docker.sh](hack/jenkins/installers/check_install_docker.sh)
- [hack/jenkins/installers/check_install_gopogh.sh](hack/jenkins/installers/check_install_gopogh.sh)
- [hack/jenkins/installers/check_install_gotestsum.sh](hack/jenkins/installers/check_install_gotestsum.sh)
- [hack/jenkins/linux_integration_tests_docker_arm64.sh](hack/jenkins/linux_integration_tests_docker_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh](hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_crio_arm64.sh](hack/jenkins/linux_integration_tests_docker_crio_arm64.sh)
- [hack/jenkins/linux_integration_tests_kvm.sh](hack/jenkins/linux_integration_tests_kvm.sh)
- [hack/jenkins/linux_integration_tests_none.sh](hack/jenkins/linux_integration_tests_none.sh)
- [hack/jenkins/linux_integration_tests_virtualbox.sh](hack/jenkins/linux_integration_tests_virtualbox.sh)
- [hack/jenkins/minikube_cross_build_and_upload.sh](hack/jenkins/minikube_cross_build_and_upload.sh)
- [hack/jenkins/minikube_set_pending.sh](hack/jenkins/minikube_set_pending.sh)
- [hack/jenkins/osx_integration_tests_docker.sh](hack/jenkins/osx_integration_tests_docker.sh)
- [hack/jenkins/osx_integration_tests_hyperkit.sh](hack/jenkins/osx_integration_tests_hyperkit.sh)
- [hack/jenkins/osx_integration_tests_virtualbox.sh](hack/jenkins/osx_integration_tests_virtualbox.sh)
- [hack/jenkins/release_build_and_upload.sh](hack/jenkins/release_build_and_upload.sh)
- [hack/jenkins/release_github_page.sh](hack/jenkins/release_github_page.sh)
- [hack/jenkins/setup_docker_desktop_windows.ps1](hack/jenkins/setup_docker_desktop_windows.ps1)
- [hack/jenkins/upload_integration_report.sh](hack/jenkins/upload_integration_report.sh)
- [hack/jenkins/windows_integration_test_docker.ps1](hack/jenkins/windows_integration_test_docker.ps1)
- [hack/jenkins/windows_integration_test_hyperv.ps1](hack/jenkins/windows_integration_test_hyperv.ps1)
- [hack/jenkins/windows_integration_test_virtualbox.ps1](hack/jenkins/windows_integration_test_virtualbox.ps1)

</details>



This document provides a comprehensive overview of the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the minikube project. The CI/CD pipeline ensures code quality, comprehensive test coverage across different environments, and automates routine maintenance tasks.

## Overview

The minikube project employs a dual-system CI/CD approach using GitHub Actions and Jenkins:

1. **GitHub Actions**: Handles pull request validation, master branch integration, and automated maintenance tasks
2. **Jenkins**: Manages extensive platform-specific integration testing across various operating systems and drivers

Together, these systems provide a robust infrastructure for testing minikube across a comprehensive matrix of environments and configurations.

## GitHub Actions Workflows

GitHub Actions serves as the primary CI/CD platform for minikube, with several specialized workflows handling different aspects of the pipeline.

### Primary Workflows Structure

```mermaid
graph TD
    code[Code Changes] --> pr_push["Trigger Event (PR/Push)"]
    pr_push --> build_bins["Build Test Binaries"]
    pr_push --> build_minikube["Build Minikube"]
    pr_push --> lint["Lint Code"]
    pr_push --> unit_test["Unit Tests"]
    
    build_bins --> upload["Upload Artifacts"]
    upload --> functional["Functional Tests"]
    
    functional --> docker_ubuntu["Docker on Ubuntu"]
    functional --> containerd["Docker+Containerd"]
    functional --> rootless["Docker Rootless"]
    functional --> podman["Podman on Ubuntu"]
    functional --> baremetal["Baremetal Ubuntu"]
    
    docker_ubuntu --> generate["Generate Reports"]
    containerd --> generate
    rootless --> generate
    podman --> generate
    baremetal --> generate
    
    generate --> collect["Collect All Reports"]
```

Sources: [.github/workflows/pr.yml](), [.github/workflows/master.yml]()

### Main Workflow Types

#### PR Workflow

The PR workflow is triggered by pull requests that modify Go code, YAML files, or the Makefile. It consists of several jobs:

1. **Build Jobs**:
   - `build_minikube_test_binaries`: Builds the test binaries needed for integration testing
   - `build_minikube`: Performs a cross-platform build of minikube
   
2. **Code Quality Jobs**:
   - `lint`: Runs code linters to ensure code quality
   - `unit_test`: Executes unit tests

3. **Functional Test Jobs**:
   - `functional_docker_ubuntu`: Tests on Ubuntu using Docker driver
   - `functional_docker_containerd_ubuntu`: Tests with Docker driver and containerd runtime
   - `functional_docker_rootless_containerd_ubuntu`: Tests Docker in rootless mode
   - `functional_podman_ubuntu`: Tests with Podman driver
   - `functional_baremetal_ubuntu22_04`: Tests the "none" driver (baremetal)

4. **Report Collection**:
   - `upload_all_reports`: Collects and aggregates all test reports

Sources: [.github/workflows/pr.yml:19-675]()

#### Master Workflow

The Master workflow has identical structure to the PR workflow but is triggered on pushes to the master branch. It ensures that the master branch remains in a stable state.

Sources: [.github/workflows/master.yml:19-675]()

#### Functional Verified Workflow

This workflow runs only on PRs with the `ok-to-test` label and performs additional validation on ARM64 architectures using self-hosted runners.

Sources: [.github/workflows/functional_verified.yml:31-215]()

### Automated Maintenance Workflows

```mermaid
graph TD
    schedule["Scheduled Trigger"] --> updates["Update Tasks"]
    manual["Manual Trigger"] --> updates
    
    updates --> deps["Dependency Updates"]
    updates --> k8s["Kubernetes Updates"]
    updates --> docs["Documentation Updates"]
    updates --> benchmarks["Benchmark Updates"]
    
    deps --> golang["Update Go Version"]
    deps --> golint["Update Golint"]
    deps --> other["Other Tools"]
    
    k8s --> versions["K8s Versions"]
    k8s --> kubeadm["Kubeadm Constants"]
    
    docs --> gen_docs["Generate Docs"]
    docs --> translations["Validate Translations"]
    
    benchmarks --> time_k8s["Time-to-K8s"]
    benchmarks --> leaderboard["Update Leaderboard"]
    
    golang --> create_pr["Create PR"]
    golint --> create_pr
    other --> create_pr
    versions --> create_pr
    kubeadm --> create_pr
    gen_docs --> create_pr
    time_k8s --> create_pr
    leaderboard --> create_pr
```

Sources: [.github/workflows/update-golang-version.yml](), [.github/workflows/update-k8s-versions.yml](), [.github/workflows/docs.yml](), [.github/workflows/time-to-k8s.yml]()

Several maintenance workflows run on a schedule:

1. **Dependency Updates**:
   - Update Go version ([.github/workflows/update-golang-version.yml]())
   - Update golint ([.github/workflows/update-golint-version.yml]())
   - Update gopogh ([.github/workflows/update-gopogh-version.yml]())
   - Update gotestsum ([.github/workflows/update-gotestsum-version.yml]())
   - Update GitHub CLI ([.github/workflows/update-gh-version.yml]())

2. **Kubernetes Updates**:
   - Update K8s versions ([.github/workflows/update-k8s-versions.yml]())
   - Update kubeadm constants ([.github/workflows/update-kubeadm-constants.yml]())

3. **Documentation**:
   - Generate docs ([.github/workflows/docs.yml]())
   - Validate translations ([.github/workflows/translations.yml]())

4. **Benchmarks and Statistics**:
   - Time-to-K8s benchmarks ([.github/workflows/time-to-k8s.yml](), [.github/workflows/time-to-k8s-public-chart.yml]())
   - Contributor leaderboards ([.github/workflows/leaderboard.yml](), [.github/workflows/yearly-leaderboard.yml]())

These workflows automatically create pull requests when updates are detected, using the minikube-bot account.

## Jenkins Integration

Jenkins provides platform-specific integration testing across various operating systems, hypervisors, and container runtimes.

### Jenkins Architecture

```mermaid
graph TD
    trigger["Test Trigger"] --> set_pending["Set Pending Status"]
    set_pending --> os_testing["OS-Specific Testing"]
    
    os_testing --> linux["Linux Tests"]
    os_testing --> macos["macOS Tests"]
    os_testing --> windows["Windows Tests"]
    
    linux --> linux_kvm["KVM Driver"]
    linux --> linux_none["None Driver"]
    linux --> linux_docker["Docker Driver"]
    linux --> linux_vbox["VirtualBox Driver"]
    
    macos --> mac_hyperkit["HyperKit Driver"]
    macos --> mac_docker["Docker Driver"]
    macos --> mac_vbox["VirtualBox Driver"]
    
    windows --> win_hyperv["Hyper-V Driver"]
    windows --> win_docker["Docker Driver"]
    windows --> win_vbox["VirtualBox Driver"]
    
    linux_kvm --> common["Common Test Script"]
    linux_none --> common
    linux_docker --> common
    linux_vbox --> common
    mac_hyperkit --> common
    mac_docker --> common
    mac_vbox --> common
    win_hyperv --> win_common["Windows Common Script"]
    win_docker --> win_common
    win_vbox --> win_common
    
    common --> collect_reports["Collect Reports"]
    win_common --> collect_reports
    
    collect_reports --> upload_reports["Upload Reports"]
    upload_reports --> update_status["Update GitHub Status"]
```

Sources: [hack/jenkins/common.sh](), [hack/jenkins/common.ps1](), [hack/jenkins/minikube_set_pending.sh]()

### Jenkins Job Execution Flow

1. **Initialization**:
   - First, the `minikube_set_pending.sh` script sets GitHub status to "pending" for all test environments
   - Platform-specific scripts initialize the testing environment

2. **Test Execution**:
   - The `common.sh` (Linux/macOS) or `common.ps1` (Windows) handles:
     - Downloading test binaries from Google Cloud Storage
     - Cleaning up stale test environments
     - Running integration tests with the appropriate driver
     - Generating test reports

3. **Reporting**:
   - The `common.sh`/`common.ps1` scripts:
     - Generate HTML test reports using gopogh
     - Upload results to Google Cloud Storage
     - Update GitHub commit status with test results

Sources: [hack/jenkins/common.sh:19-522](), [hack/jenkins/common.ps1:15-139]()

### Platform-Specific Test Scripts

Each platform and driver combination has a dedicated script:

1. **Linux**:
   - KVM: [hack/jenkins/linux_integration_tests_kvm.sh]()
   - None driver: [hack/jenkins/linux_integration_tests_none.sh]()
   - VirtualBox: [hack/jenkins/linux_integration_tests_virtualbox.sh]()

2. **macOS**:
   - HyperKit: [hack/jenkins/osx_integration_tests_hyperkit.sh]()
   - VirtualBox: [hack/jenkins/osx_integration_tests_virtualbox.sh]()
   - Docker: [hack/jenkins/osx_integration_tests_docker.sh]()

3. **Windows**:
   - Docker: [hack/jenkins/windows_integration_test_docker.ps1]()
   - Hyper-V: [hack/jenkins/windows_integration_test_hyperv.ps1]()
   - VirtualBox: [hack/jenkins/windows_integration_test_virtualbox.ps1]()

### Common Script Features

The `common.sh` script (and its Windows equivalent `common.ps1`) provides core functionality:

1. **Environment Setup**: Sets environment variables and paths
   ```bash
   readonly OS_ARCH="${OS}-${ARCH}"
   readonly TEST_ROOT="${HOME}/minikube-integration"
   readonly TEST_HOME="${TEST_ROOT}/${MINIKUBE_LOCATION}-$$"
   ```

2. **GitHub Status Management**: Updates PR status
   ```bash
   function retry_github_status() {
     local commit=$1
     local context=$2
     local state=$3
     local token=$4
     local target=$5
     local desc=$6
     # ... logic to update GitHub status
   }
   ```

3. **Test Execution**: Runs tests with appropriate parameters
   ```bash
   gotestsum --jsonfile "${JSON_OUT}" -f standard-verbose --raw-command -- \
     go tool test2json -t \
     ${E2E_BIN} \
       -minikube-start-args="--driver=${DRIVER} ${EXTRA_START_ARGS}" \
       -test.timeout=${TIMEOUT} -test.v \
       ${EXTRA_TEST_ARGS} \
       -binary="${MINIKUBE_BIN}" 2>&1 \
     | tee "${TEST_OUT}"
   ```

4. **Result Processing**: Generates and uploads test reports
   ```bash
   gopogh -in "${JSON_OUT}" -out_html "${HTML_OUT}" -out_summary "${SUMMARY_OUT}" -name "${JOB_NAME}" -pr "${MINIKUBE_LOCATION}" -repo github.com/kubernetes/minikube/  -details "${COMMIT}:$(date +%Y-%m-%d):${ROOT_JOB_ID}"
   ```

Sources: [hack/jenkins/common.sh:45-521](), [hack/jenkins/common.ps1:16-135]()

## Testing Matrix

Minikube employs a comprehensive testing matrix covering different operating systems, drivers, and container runtimes:

```mermaid
graph TD
    subgraph "Operating Systems"
        linux["Linux"]
        macos["macOS"]
        windows["Windows"]
    end
    
    subgraph "Drivers"
        docker["Docker"]
        kvm["KVM"]
        hyperv["Hyper-V"]
        vbox["VirtualBox"]
        hyperkit["HyperKit"]
        none["None (Baremetal)"]
        podman["Podman"]
    end
    
    subgraph "Container Runtimes"
        docker_rt["Docker"]
        containerd["containerd"]
        crio["CRI-O"]
    end
    
    linux --- docker
    linux --- kvm
    linux --- vbox
    linux --- none
    linux --- podman
    
    macos --- hyperkit
    macos --- docker
    macos --- vbox
    
    windows --- docker
    windows --- hyperv
    windows --- vbox
    
    docker --- docker_rt
    docker --- containerd
    docker --- crio
```

Sources: [.github/workflows/pr.yml:98-642](), [hack/jenkins/minikube_set_pending.sh:29-46]()

### Specific Test Configurations

The CI/CD pipeline tests the following key configurations:

| Operating System | Driver | Container Runtime | Script/Workflow |
|-----------------|--------|-------------------|----------------|
| Linux | Docker | Docker | functional_docker_ubuntu |
| Linux | Docker | containerd | functional_docker_containerd_ubuntu |
| Linux | Docker (rootless) | containerd | functional_docker_rootless_containerd_ubuntu |
| Linux | Podman | - | functional_podman_ubuntu |
| Linux | None | - | functional_baremetal_ubuntu22_04 |
| Linux | KVM | - | linux_integration_tests_kvm.sh |
| Linux | VirtualBox | - | linux_integration_tests_virtualbox.sh |
| macOS | Docker | - | osx_integration_tests_docker.sh |
| macOS | HyperKit | - | osx_integration_tests_hyperkit.sh |
| macOS | VirtualBox | - | osx_integration_tests_virtualbox.sh |
| Windows | Docker | - | windows_integration_test_docker.ps1 |
| Windows | Hyper-V | - | windows_integration_test_hyperv.ps1 |
| Windows | VirtualBox | - | windows_integration_test_virtualbox.ps1 |

Sources: [.github/workflows/pr.yml:98-642](), [hack/jenkins/minikube_set_pending.sh:29-46]()

## Automated Maintenance

The minikube project uses several scheduled workflows for automated maintenance:

### Dependency Updates

Weekly workflows check for updates to various dependencies:

1. **Go Version**: Updates Go in all workflow files and build scripts
   ```yaml
   - name: Bump Golang Versions
     id: bumpGolang
     run: |
       echo "OLD_VERSION=$(DEP=go make get-dependency-version)" >> "$GITHUB_OUTPUT"
       make update-golang-version
       echo "NEW_VERSION=$(DEP=go make get-dependency-version)" >> "$GITHUB_OUTPUT"
   ```

2. **Tool Versions**: Updates linters, test runners, and other development tools
   - golint: [.github/workflows/update-golint-version.yml]()
   - gotestsum: [.github/workflows/update-gotestsum-version.yml]()
   - gopogh: [.github/workflows/update-gopogh-version.yml]()
   - gh (GitHub CLI): [.github/workflows/update-gh-version.yml]()

3. **Kubernetes Components**:
   - K8s versions: [.github/workflows/update-k8s-versions.yml]()
   - kubeadm constants: [.github/workflows/update-kubeadm-constants.yml]()

Sources: [.github/workflows/update-golang-version.yml:14-60](), [.github/workflows/update-k8s-versions.yml:14-51]()

### Documentation and Metrics

Several workflows maintain documentation and project metrics:

1. **Documentation**:
   - Generate documentation: [.github/workflows/docs.yml]()
   - Validate translations: [.github/workflows/translations.yml]()

2. **Performance Benchmarks**:
   - Time-to-K8s benchmarks: [.github/workflows/time-to-k8s.yml](), [.github/workflows/time-to-k8s-public-chart.yml]()

3. **Contributor Metrics**:
   - Release leaderboard: [.github/workflows/leaderboard.yml]()
   - Yearly leaderboard: [.github/workflows/yearly-leaderboard.yml]()

When updates are detected, these workflows automatically create pull requests using the minikube-bot account.

## File Organization

The CI/CD pipeline files are organized as follows:

```mermaid
graph TD
    subgraph ".github/workflows/"
        pr["pr.yml"]
        master["master.yml"]
        func_verified["functional_verified.yml"]
        build["build.yml"]
        docs["docs.yml"]
        update_files["update-*.yml files"]
        benchmark["time-to-k8s.yml"]
        leaderboard["leaderboard.yml"]
    end
    
    subgraph "hack/jenkins/"
        subgraph "Platform Scripts"
            linux_scripts["linux_integration_tests_*.sh"]
            osx_scripts["osx_integration_tests_*.sh"]
            win_scripts["windows_integration_test_*.ps1"]
        end
        
        subgraph "Common Scripts"
            common_sh["common.sh"]
            common_ps1["common.ps1"]
            set_pending["minikube_set_pending.sh"]
        end
        
        subgraph "installers/"
            docker_install["check_install_docker.sh"]
            gopogh_install["check_install_gopogh.sh"]
            golang_install["check_install_golang.sh"]
            gotestsum_install["check_install_gotestsum.sh"]
        end
    end
    
    Platform Scripts --> Common Scripts
    Common Scripts --> installers/
```

Sources: [.github/workflows/](), [hack/jenkins/]()

## Conclusion

The minikube CI/CD pipeline combines GitHub Actions and Jenkins to provide a comprehensive testing and automation infrastructure. This dual-system approach enables:

1. **Complete Environment Coverage**: Testing across all supported operating systems, drivers, and container runtimes
2. **Automated Quality Assurance**: Linting, unit testing, and functional testing for every PR
3. **Dependency Management**: Automated updates of project dependencies
4. **Documentation Maintenance**: Keeping documentation and translations up-to-date
5. **Performance Tracking**: Monitoring benchmark metrics over time

This robust CI/CD infrastructure helps maintain the quality and stability of minikube while reducing manual maintenance overhead.

---

