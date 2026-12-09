<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 8 Developer Guide · fetched 2026-11-28 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-publish-images.yaml](.github/workflows/build-and-publish-images.yaml)
- [.github/workflows/e2e-test-darts-cifar10.yaml](.github/workflows/e2e-test-darts-cifar10.yaml)
- [.github/workflows/e2e-test-enas-cifar10.yaml](.github/workflows/e2e-test-enas-cifar10.yaml)
- [.github/workflows/e2e-test-pytorch-mnist.yaml](.github/workflows/e2e-test-pytorch-mnist.yaml)
- [.github/workflows/e2e-test-simple-pbt.yaml](.github/workflows/e2e-test-simple-pbt.yaml)
- [.github/workflows/e2e-test-tf-mnist-with-summaries.yaml](.github/workflows/e2e-test-tf-mnist-with-summaries.yaml)
- [.github/workflows/e2e-test-ui-random-search-postgres.yaml](.github/workflows/e2e-test-ui-random-search-postgres.yaml)
- [.github/workflows/template-publish-image/action.yaml](.github/workflows/template-publish-image/action.yaml)
- [.github/workflows/template-setup-e2e-test/action.yaml](.github/workflows/template-setup-e2e-test/action.yaml)
- [.github/workflows/test-go.yaml](.github/workflows/test-go.yaml)
- [.github/workflows/test-lint.yaml](.github/workflows/test-lint.yaml)
- [.github/workflows/test-node.yaml](.github/workflows/test-node.yaml)
- [.github/workflows/test-python.yaml](.github/workflows/test-python.yaml)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/Dockerfile](cmd/metricscollector/v1beta1/tfevent-metricscollector/Dockerfile)
- [docs/release/README.md](docs/release/README.md)
- [examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu](examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu)
- [examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu](examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu)
- [examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile](examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile)
- [scripts/v1beta1/build.sh](scripts/v1beta1/build.sh)
- [scripts/v1beta1/push.sh](scripts/v1beta1/push.sh)
- [test/e2e/v1beta1/hack/aws/argo_workflow.py](test/e2e/v1beta1/hack/aws/argo_workflow.py)

</details>



This guide is intended for developers who want to contribute to the Katib project. It covers development environment setup, codebase structure, building and testing Katib components, and the release process. For an overview of Katib and its architecture, see [Katib Overview](#1) and [System Architecture](#2).

## Development Environment Setup

To contribute to Katib, you'll need the following tools and dependencies:

- **Go**: Katib is primarily written in Go
- **Docker**: Docker Desktop should have containerd image store enabled to build multi-arch images
- **Kubernetes cluster**: For local testing (Minikube, Kind, etc.)
- **Python**: Various versions are needed for different components
- **Node.js**: Version 16+ for UI frontend development
- **Make**: For automation of build and test processes

## Codebase Structure

```mermaid
graph TD
    subgraph "Katib Repository"
        cmd["cmd/ - Main component entrypoints"]
        pkg["pkg/ - Core libraries and implementation"]
        examples["examples/ - Sample configurations"]
        test["test/ - Test suites"]
        scripts["scripts/ - Build and release utilities"]
        sdk["sdk/ - Python SDK"]
    end
    
    subgraph "Main Components"
        controller["katib-controller - Main controller"]
        db["db-manager - Database operations"]
        ui["ui - Web interface"]
        metrics["metricscollector - Metrics collection"]
        suggestion["suggestion - Parameter generation algorithms"]
        earlyStop["earlystopping - Trial termination algorithms"]
    end
    
    cmd --> controller
    cmd --> db
    cmd --> ui
    cmd --> metrics
    cmd --> suggestion
    cmd --> earlyStop
```

Sources: `.github/workflows/build-and-publish-images.yaml`, `test/e2e/v1beta1/hack/aws/argo_workflow.py`

## Development Workflow

The development process for Katib follows standard open source workflow:

```mermaid
graph LR
    fork["Fork Repository"] --> clone["Clone Locally"]
    clone --> setup["Setup Environment"]
    setup --> branch["Create Branch"]
    branch --> code["Make Changes"]
    code --> test["Run Tests"]
    test --> pr["Submit Pull Request"]
    pr --> review["Code Review"]
    review --> merge["Merge"]
```

Sources: `.github/workflows/test-go.yaml`, `.github/workflows/test-lint.yaml`

## Building Katib

Katib consists of multiple container images. You can build all images with:

```bash
make build REGISTRY=<registry> TAG=<tag> ARCH=<architecture>
```

Where:
- `<registry>` is your container registry
- `<tag>` is the image tag
- `<architecture>` is the CPU architecture (e.g., linux/amd64,linux/arm64)

You can also use the underlying script directly:

```bash
./scripts/v1beta1/build.sh <registry> <tag> <architecture>
```

The build process creates the following image categories:

```mermaid
graph TD
    subgraph "Katib Images"
        core["Core Images"]
        suggestion["Suggestion Images"]
        earlyStop["Early Stopping Images"]
        examples["Example Training Images"]
    end
    
    core --> controller["katib-controller"]
    core --> dbManager["katib-db-manager"]
    core --> ui["katib-ui"]
    core --> fileMetrics["file-metrics-collector"]
    core --> tfMetrics["tfevent-metrics-collector"]
    
    suggestion --> hyperopt["suggestion-hyperopt"]
    suggestion --> hyperband["suggestion-hyperband"]
    suggestion --> skopt["suggestion-skopt"]
    suggestion --> goptuna["suggestion-goptuna"]
    suggestion --> optuna["suggestion-optuna"]
    suggestion --> enas["suggestion-enas"]
    suggestion --> darts["suggestion-darts"]
    suggestion --> pbt["suggestion-pbt"]
    
    earlyStop --> median["earlystopping-medianstop"]
    
    examples --> pytorch["pytorch-mnist"]
    examples --> tf["tf-mnist-with-summaries"]
    examples --> enasCifar["enas-cnn-cifar10"]
    examples --> dartsCifar["darts-cnn-cifar10"]
    examples --> simplePbt["simple-pbt"]
```

Sources: `scripts/v1beta1/build.sh:19-142`, `scripts/v1beta1/push.sh:20-113`

## Testing Katib

### Unit Tests

Unit tests verify functionality of individual components:

```bash
# Run all Go unit tests
make test

# Run Python tests
make pytest

# Run skopt tests with Python 3.9
make pytest-skopt

# Format check
make check

# Frontend checks (only for UI changes)
make prettier-check
make lint-check
```

Unit tests are automatically run on pull requests with GitHub Actions against multiple Kubernetes versions.

Sources: `.github/workflows/test-go.yaml:12-80`, `.github/workflows/test-python.yaml:12-47`, `.github/workflows/test-node.yaml:12-102`

### End-to-End Tests

E2E tests deploy Katib components to a Kubernetes cluster and run actual experiments to verify integration:

```mermaid
graph TD
    subgraph "E2E Test Framework"
        setup["Setup Test Environment"]
        buildImages["Build Test Images"]
        deploy["Deploy Katib Components"]
        run["Run Test Experiments"]
        validate["Validate Results"]
        cleanup["Cleanup"]
    end
    
    setup --> buildImages
    buildImages --> deploy
    deploy --> run
    run --> validate
    validate --> cleanup
```

The CI system runs multiple E2E test workflows with different configurations:

| Test Configuration | Description |
|-------------------|-------------|
| pytorch-mnist | Tests with PyTorch MNIST examples |
| tf-mnist-with-summaries | Tests with TensorFlow MNIST examples |
| enas-cifar10 | Tests with ENAS CNN CIFAR10 examples |
| darts-cifar10 | Tests with DARTS CNN CIFAR10 examples |
| simple-pbt | Tests with Population Based Training |
| ui-random-search-postgres | Tests UI with Postgres database |

Each test runs against multiple Kubernetes versions to ensure compatibility.

Sources: `.github/workflows/e2e-test-pytorch-mnist.yaml`, `.github/workflows/e2e-test-tf-mnist-with-summaries.yaml`, `.github/workflows/e2e-test-enas-cifar10.yaml`, `.github/workflows/e2e-test-darts-cifar10.yaml`, `.github/workflows/e2e-test-simple-pbt.yaml`, `.github/workflows/e2e-test-ui-random-search-postgres.yaml`

## Release Process

Katib follows [Semantic Versioning](https://semver.org/) with format `vX.Y.Z`, where:
- `X` is the major version
- `Y` is the minor version
- `Z` is the patch version

### Release Workflow

```mermaid
graph TD
    setup["Setup Requirements"] --> prepare["Verify Build"]
    prepare --> release["Create Release"]
    release --> publish["Publish Images & SDK"]
    publish --> update["Update Documentation"]
    update --> changelog["Generate Changelog"]
    changelog --> github["Create GitHub Release"]
    
    subgraph "Release Command"
        makeRelease["make release BRANCH=release-X.Y TAG=vX.Y.Z"]
    end
    
    release --> makeRelease
```

Sources: `docs/release/README.md:32-128`

### Prerequisites for Release

- Tools defined in the Contributing Guide
- Write permission for the Katib repository
- Maintainer access to the Katib SDK
- Owner access to the Katib Dockerhub
- GitHub Token for generating changelog
- PyPI Token for publishing SDK

### Versioning Policy

- Release branches are named `release-X.Y` (e.g., `release-0.11`)
- Release tags are named `vX.Y.Z` (e.g., `v0.11.1`)
- Pre-releases are named `vX.Y.Z-rc.N` where N is the release candidate number

Sources: `docs/release/README.md:34-56`

### Release Commands

```bash
# Clone repository
git clone git@github.com:kubeflow/katib.git $GOPATH/src/github.com/kubeflow/katib

# Verify you can build images
make build REGISTRY=private-registry TAG=latest

# Create release
make release BRANCH=release-X.Y TAG=vX.Y.Z

# Update changelog
python docs/release/changelog.py --token=<github-token> --range=<previous-release>..<current-release>
```

The release process will:
1. Create the release branch if it doesn't exist
2. Create a tag from the release branch
3. Build and publish Katib images with the specified tag
4. Publish the Python SDK
5. Push changes to the upstream branch

Sources: `docs/release/README.md:73-105`

## Developing Katib Trial Images

Katib trial images contain the training code that will be executed during hyperparameter tuning. Example trial images are provided in the repository for reference:

| Trial Image | Purpose |
|-------------|---------|
| pytorch-mnist | PyTorch MNIST example (CPU & GPU) |
| tf-mnist-with-summaries | TensorFlow MNIST with metrics outputs |
| enas-cnn-cifar10 | ENAS CNN for CIFAR-10 (CPU & GPU) |
| darts-cnn-cifar10 | DARTS CNN for CIFAR-10 (CPU & GPU) |
| simple-pbt | Simple example for Population Based Training |

When developing new trial images, follow these examples for proper metrics collection and integration with Katib.

Sources: `examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu`, `examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu`, `examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile`

## Contributing Guidelines

1. Fork and clone the repository
2. Set up your development environment
3. Make your changes in a new branch
4. Run tests to verify your changes
5. Submit a pull request
6. Address review comments

All pull requests go through automated checks:
- Code formatting and linting
- Unit tests with multiple Kubernetes versions
- End-to-end tests for affected components

Code quality is maintained through:
- Shell script checks (`make shellcheck`)
- Pre-commit hooks (`pre-commit run --all-files`)
- Go tests (`make test`)
- Python tests (`make pytest`)
- Frontend tests for UI changes

Sources: `.github/workflows/test-lint.yaml`, `.github/workflows/test-go.yaml`, `.github/workflows/test-python.yaml`, `.github/workflows/test-node.yaml`

---

