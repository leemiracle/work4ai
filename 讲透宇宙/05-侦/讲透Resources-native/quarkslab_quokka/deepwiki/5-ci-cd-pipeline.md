<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/quokka · page 5 CI/CD Pipeline · fetched 2026-11-16 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)

</details>



This document describes the GitHub Actions CI/CD system that automates building, testing, security scanning, documentation deployment, and releases for the Quokka project. The pipeline handles cross-platform IDA plugin compilation, Python package testing, PyPI publishing, and documentation deployment. For build system details, see page 4.

## Pipeline Overview

The CI/CD system consists of five GitHub Actions workflows located in `.github/workflows/`:

| Workflow | Trigger | Primary Function | Artifacts |
|----------|---------|------------------|-----------|
| `build.yml` | Push to any branch | Compile IDA plugin for 3 OS × 12 SDK versions | `.so`, `.dll`, `.dylib` binaries |
| `python.yml` | Push to main, PRs | Run pytest on Python package | Test results |
| `zizmor.yml` | Push to main, PRs | Security scan workflows | SARIF reports |
| `doc.yml` | Push to main | Build and deploy documentation | GitHub Pages site |
| `release.yml` | Release published | Build and publish to PyPI | Wheels, sdist |

**Workflow Interaction Diagram**

```mermaid
graph TB
    subgraph Triggers["Event Triggers"]
        pushAny["git push<br/>(any branch)"]
        pushMain["git push<br/>(main branch)"]
        pr["Pull Request"]
        tag["Tag/Release"]
    end
    
    subgraph Workflows["GitHub Actions Workflows"]
        buildYml["build.yml<br/>quokka-build"]
        pythonYml["python.yml<br/>Quokka Python Package"]
        zizmorYml["zizmor.yml<br/>Security Analysis"]
        docYml["doc.yml<br/>doc"]
        releaseYml["release.yml<br/>Release"]
    end
    
    subgraph Outputs["Outputs"]
        plugins["quokka_plugin64.so/dll/dylib<br/>quokka_plugin.so/dll (32-bit)"]
        testResults["pytest results"]
        sarif["results.sarif"]
        ghPages["GitHub Pages<br/>quarkslab.github.io/quokka"]
        pypi["PyPI Package<br/>quokka-project"]
    end
    
    pushAny --> buildYml
    pushMain --> pythonYml
    pushMain --> docYml
    pr --> pythonYml
    pr --> zizmorYml
    pushMain --> zizmorYml
    tag --> buildYml
    tag --> releaseYml
    
    buildYml --> plugins
    pythonYml --> testResults
    zizmorYml --> sarif
    docYml --> ghPages
    releaseYml --> pypi
    releaseYml --> plugins
```

Sources: [.github/workflows/build.yml:1-3](), [.github/workflows/python.yml:1-8](), [.github/workflows/zizmor.yml:1-7](), [.github/workflows/doc.yml:1-5](), [.github/workflows/release.yml:1-5]()

### Permissions Model

Each workflow follows the principle of least privilege:

```yaml
# build.yml - no special permissions needed
permissions: {}

# doc.yml - write access for Pages deployment
permissions:
  contents: write
  pages: write
  id-token: write

# release.yml - OIDC for PyPI Trusted Publishing
permissions:
  id-token: write  # PyPI trusted publishing
  contents: write  # GitHub Release attachments

# zizmor.yml - upload security results
permissions:
  security-events: write
  contents: read
  actions: read
```

Sources: [.github/workflows/build.yml:8](), [.github/workflows/doc.yml:12-15](), [.github/workflows/release.yml:49-53](), [.github/workflows/zizmor.yml:15-19]()

## Build Workflow (`build.yml`)

The `quokka-build` workflow is the most complex component, compiling the IDA plugin across 35+ platform/SDK combinations using a matrix strategy.

### Build Matrix Configuration

```yaml
strategy:
  matrix:
    os: [ubuntu-latest, windows-latest, macos-latest]
    ida_sdk: [74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2]
    exclude:
      - os: macos-latest
        ida_sdk: 74  # ARM libraries unavailable
```

**Build Matrix Breakdown**

| Component | Values | Notes |
|-----------|--------|-------|
| Operating Systems | `ubuntu-latest`, `windows-latest`, `macos-latest` | Produces `.so`, `.dll`, `.dylib` respectively |
| IDA SDK Versions | 74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2 | 12 versions spanning IDA 7.4 to 9.2 |
| Architectures | 32-bit, 64-bit | 32-bit only for SDK ≤ 8.4 |
| Total Combinations | 35 builds | (3 OS × 12 SDK) - 1 exclusion |

Sources: [.github/workflows/build.yml:12-26]()

**Build Job Execution Flow**

```mermaid
graph TB
    checkout["actions/checkout@v6.0.1<br/>Checkout repository"]
    setPassword["Set IDA_SDK_PASSWORD<br/>from GitHub secrets"]
    setCMakeParam["Set CMAKE_IDA_PARAM<br/>based on SDK version"]
    setupCMake["jwlawson/actions-setup-cmake<br/>Install CMake"]
    setupNinja["seanmiddleditch/gha-setup-ninja<br/>Install Ninja (Linux/macOS)"]
    
    fetchSDK["Fetch IDA SDK<br/>scripts/fetch_sdk.sh|bat"]
    unzipSDK["Unzip SDK with password<br/>unzip -P $IDA_SDK_PASSWORD"]
    removeRegex["Remove regex.h<br/>rm include/regex.h"]
    
    cmakeConfig["CMake Configure<br/>cmake -B build{sdk} -G Ninja"]
    cmakeBuild["CMake Build<br/>cmake --build --config Release"]
    cmakeInstall["CMake Install<br/>cmake --install"]
    
    renamePlugin["Rename Plugin<br/>{sdk}-quokka_plugin{32|64}.{ext}"]
    uploadArtifact64["actions/upload-artifact<br/>idaplugin-{os}-{sdk}"]
    uploadArtifact32["actions/upload-artifact<br/>idaplugin-{os}-{sdk}-32"]
    
    checkout --> setPassword
    setPassword --> setCMakeParam
    setCMakeParam --> setupCMake
    setupCMake --> setupNinja
    setupNinja --> fetchSDK
    fetchSDK --> unzipSDK
    unzipSDK --> removeRegex
    removeRegex --> cmakeConfig
    cmakeConfig --> cmakeBuild
    cmakeBuild --> cmakeInstall
    cmakeInstall --> renamePlugin
    renamePlugin --> uploadArtifact64
    renamePlugin --> uploadArtifact32
```

Sources: [.github/workflows/build.yml:29-159]()

### SDK Fetching and Password Management

Each IDA SDK version requires a password stored as a GitHub secret. The workflow dynamically selects the appropriate secret:

```bash
case "${{ matrix.ida_sdk }}" in
  74) echo "IDA_SDK_PASSWORD=${{ secrets.IDA_SDK74_PASSWORD }}" >> "$GITHUB_ENV" ;;
  77) echo "IDA_SDK_PASSWORD=${{ secrets.IDA_SDK77_PASSWORD }}" >> "$GITHUB_ENV" ;;
  # ... continues for all SDK versions
esac
```

The SDK files are fetched using platform-specific scripts that download encrypted archives and verify hashes against `scripts/sdk_lockfile`:

- **Linux/macOS**: [scripts/fetch_sdk.sh]()
- **Windows**: [scripts/fetch_sdk.bat]()

Sources: [.github/workflows/build.yml:30-47](), [.github/workflows/build.yml:74-96]()

### CMake Configuration Strategy

The workflow uses different CMake parameters depending on SDK version:

```bash
if [[ "${{ matrix.ida_sdk }}" =~ ^(7|8|90|91) ]]; then
  CMAKE_IDA_PARAM="-DIdaSdk_ROOT_DIR=${GITHUB_WORKSPACE}/third_party/idasdk${{ matrix.ida_sdk }}"
else
  CMAKE_IDA_PARAM="-DIDA_VERSION=${{ matrix.ida_sdk }}"
fi
```

Platform-specific build configurations:

- **Linux**: Uses Ninja generator with default compiler
- **macOS**: Uses Ninja with LLVM 18 from Homebrew (`-DLLVM_ROOT=$(brew --prefix llvm@18)`)
- **Windows**: Uses default Visual Studio generator

Sources: [.github/workflows/build.yml:49-128]()

### Artifact Naming and Upload

Built plugins are renamed following the convention: `{sdk_version}-quokka_plugin{0032|0064}.{ext}`

```bash
mv build${{ matrix.ida_sdk }}/quokka-install/quokka_plugin64.${{ matrix.ext }} \
   ${{ matrix.ida_sdk }}-quokka_plugin0064.${{ matrix.ext }}
```

Artifacts are uploaded using `actions/upload-artifact@v6.0.0` with names:
- 64-bit: `idaplugin-{os}-{sdk}`
- 32-bit: `idaplugin-{os}-{sdk}-32`

Sources: [.github/workflows/build.yml:138-159]()

### Release Upload Job

When a tag is pushed (e.g., `v1.0.0`), a separate `upload` job downloads all artifacts and attaches them to the GitHub Release:

```yaml
upload:
  needs: [build]
  if: startsWith(github.ref, 'refs/tags/')
  strategy:
    matrix:
      os: [ubuntu-latest, windows-latest, macos-latest]
      ida_sdk: [74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2]
      bitness: ["", "-32"]
```

The job uses `softprops/action-gh-release@v2.5.0` to attach all plugin binaries to the release.

Sources: [.github/workflows/build.yml:161-205]()

## Testing and Security Workflows

### Python Testing (`python.yml`)

The `Quokka Python Package` workflow validates the Python library on every push to main and all pull requests:

```mermaid
graph LR
    trigger["Push to main<br/>or Pull Request"]
    checkout["actions/checkout@v6.0.1"]
    setupPy["actions/setup-python@v6.1.0<br/>Python 3.10"]
    install["pip install '.[test]'"]
    pytest["pytest tests/python"]
    
    trigger --> checkout
    checkout --> setupPy
    setupPy --> install
    install --> pytest
```

**Test Execution:**
```bash
pip install '.[test]'  # Installs quokka with pytest, pytest-cov dependencies
pytest tests/python    # Runs all Python unit tests
```

This ensures that changes to the Python API do not break existing functionality. Test fixtures include `.quokka` export files like `qb-crackme.quokka` for integration testing.

Sources: [.github/workflows/python.yml:13-25]()

### Security Scanning (`zizmor.yml`)

The `GitHub Actions Security Analysis with zizmor 🌈` workflow scans all workflow files for security vulnerabilities:

```mermaid
graph LR
    trigger["Push to main<br/>or Pull Request"]
    checkout["actions/checkout@v6.0.1"]
    setupUV["astral-sh/setup-uv@v7.2.0"]
    runZizmor["uvx zizmor --format sarif"]
    uploadSARIF["github/codeql-action/upload-sarif"]
    securityTab["GitHub Security Tab"]
    
    trigger --> checkout
    checkout --> setupUV
    setupUV --> runZizmor
    runZizmor --> uploadSARIF
    uploadSARIF --> securityTab
```

**Zizmor Execution:**
```bash
uvx zizmor --format sarif . > results.sarif
```

The SARIF (Static Analysis Results Interchange Format) output is uploaded to GitHub Security using `github/codeql-action/upload-sarif@v4.31.9`, where it appears in the repository's Security tab. The tool requires `GH_TOKEN` for API access.

Sources: [.github/workflows/zizmor.yml:12-38]()

## Release Process (`release.yml`)

The `Release` workflow is triggered when a GitHub release is published (e.g., creating a new tag via GitHub UI). It builds Python packages and publishes them to PyPI using Trusted Publishing.

**Release Workflow Jobs**

```mermaid
graph TB
    releaseEvent["GitHub Release Published"]
    
    subgraph JobWheel["build_wheels job"]
        checkoutW["actions/checkout@v6.0.1"]
        setupUVW["astral-sh/setup-uv@v7.2.0<br/>Python 3.10"]
        buildWheel["uv build --wheel"]
        uploadWheelArt["actions/upload-artifact<br/>name: wheels"]
    end
    
    subgraph JobSdist["build_sdist job"]
        checkoutS["actions/checkout@v6.0.1"]
        setupUVS["astral-sh/setup-uv@v7.2.0<br/>Python 3.10"]
        buildSdist["uv build --sdist"]
        uploadSdistArt["actions/upload-artifact<br/>name: sdist"]
    end
    
    subgraph JobUpload["upload_pypi job"]
        downloadArt["actions/download-artifact<br/>merge-multiple: true"]
        publishPyPI["pypa/gh-action-pypi-publish<br/>attestations: true"]
        attachRelease["softprops/action-gh-release<br/>files: dist/*"]
    end
    
    releaseEvent --> checkoutW
    releaseEvent --> checkoutS
    checkoutW --> setupUVW
    setupUVW --> buildWheel
    buildWheel --> uploadWheelArt
    checkoutS --> setupUVS
    setupUVS --> buildSdist
    buildSdist --> uploadSdistArt
    
    uploadWheelArt --> downloadArt
    uploadSdistArt --> downloadArt
    downloadArt --> publishPyPI
    downloadArt --> attachRelease
```

Sources: [.github/workflows/release.yml:10-68]()

### Package Building with `uv`

Both wheel and sdist builds use the `uv` package manager from Astral:

```bash
uv build --wheel  # Builds dist/*.whl
uv build --sdist  # Builds dist/*.tar.gz
```

The `uv` tool is faster than traditional `pip` and `setuptools` workflows. Build caching is configured via `cache-dependency-glob: pyproject.toml`.

Sources: [.github/workflows/release.yml:18-40]()

### PyPI Trusted Publishing

The `upload_pypi` job uses OpenID Connect (OIDC) to authenticate with PyPI without API tokens:

```yaml
permissions:
  id-token: write  # Required for OIDC authentication
  contents: write  # Required for GitHub Release attachment
```

Publishing is handled by `pypa/gh-action-pypi-publish@v1.13.0` with attestations enabled:

```yaml
- uses: pypa/gh-action-pypi-publish@ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e
  with:
    attestations: true  # Creates cryptographic attestations
```

The workflow automatically detects PyPI credentials via GitHub's OIDC provider when the repository is configured as a trusted publisher on PyPI.

Sources: [.github/workflows/release.yml:46-63]()

### Release Asset Attachment

After PyPI publication, packages are attached to the GitHub Release:

```yaml
- uses: softprops/action-gh-release@v2.5.0
  with:
    files: dist/*  # Attaches all wheels and sdist
```

This makes packages available both on PyPI (via `pip install quokka-project`) and as GitHub Release assets.

Sources: [.github/workflows/release.yml:65-68]()

## Documentation Deployment (`doc.yml`)

The `doc` workflow builds and deploys documentation to GitHub Pages on every push to the `main` branch.

**Documentation Build Pipeline**

```mermaid
graph TB
    pushMain["Push to main branch"]
    checkout["actions/checkout@v6.0.1<br/>fetch-depth: 0"]
    setupPy["actions/setup-python@v6.1.0<br/>Python 3.10"]
    installDeps["pip install '.[doc]'"]
    installDoxygen["apt-get install doxygen"]
    mkdocsDeploy["mkdocs gh-deploy --force"]
    ghPages["GitHub Pages<br/>quarkslab.github.io/quokka"]
    
    pushMain --> checkout
    checkout --> setupPy
    setupPy --> installDeps
    installDeps --> installDoxygen
    installDoxygen --> mkdocsDeploy
    mkdocsDeploy --> ghPages
```

Sources: [.github/workflows/doc.yml:10-28]()

### Documentation Build Steps

1. **Full History Checkout**: `fetch-depth: 0` ensures complete git history for version tracking in documentation
2. **Dependency Installation**: `pip install '.[doc]'` installs MkDocs, plugins, and Doxygen bindings (see [pyproject.toml]())
3. **Doxygen Installation**: System package for C++ API documentation generation
4. **MkDocs Deployment**: `mkdocs gh-deploy --force` builds and pushes to the `gh-pages` branch

The workflow requires write permissions:
```yaml
permissions:
  contents: write  # Push to gh-pages branch
  pages: write     # Deploy to GitHub Pages
  id-token: write  # GitHub Pages OIDC authentication
```

Documentation is automatically available at `https://quarkslab.github.io/quokka/` after deployment.

Sources: [.github/workflows/doc.yml:12-28]()

## Secret Management

The CI/CD workflows rely on several secrets stored in GitHub Actions:

1. **IDA SDK Passwords**: Used to decrypt the IDA SDK zip files
   - One secret per SDK version (e.g., `IDA_SDK74_PASSWORD`, `IDA_SDK77_PASSWORD`, etc.)
   - Referenced in the build matrix configuration

2. **PyPI Publishing**: Uses GitHub's OIDC (OpenID Connect) trusted publishing to PyPI
   - No PyPI API token needed as it uses the `id-token: write` permission

3. **GitHub Token**: Used for security analysis with minimal required permissions

Sources: [.github/workflows/build.yml:17-36](), [.github/workflows/release.yml:46-53]()

## Workflow Permissions

Each workflow follows the principle of least privilege by explicitly defining the minimum required permissions:

- **build.yml**: No special permissions for building
- **doc.yml**: Write permissions for GitHub Pages deployment
- **release.yml**: ID token write permission for PyPI publishing and contents write for release notes
- **python.yml**: No special permissions
- **zizmor.yml**: Security events write permission for uploading analysis results

Sources: [.github/workflows/build.yml:8](), [.github/workflows/doc.yml:7-15](), [.github/workflows/release.yml:7-53](), [.github/workflows/python.yml:10](), [.github/workflows/zizmor.yml:9-19]()

## Building the Project Locally

To build the project locally without using the CI/CD system, you would need to:

1. Obtain the IDA SDK files and place them in the appropriate location
2. Follow the build instructions in [CMake Configuration](#2.2) and [SDK Fetching](#2.4)
3. Use the provided build scripts or manually invoke CMake with the appropriate options

The CI/CD workflows can serve as a reference for the required steps and environment setup.

---

