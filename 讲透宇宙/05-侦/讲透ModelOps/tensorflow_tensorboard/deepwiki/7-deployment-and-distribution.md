<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorboard · page 7 Deployment and Distribution · fetched 2026-11-28 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD](tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java](tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java)
- [tensorboard/pip_package/BUILD](tensorboard/pip_package/BUILD)
- [tensorboard/pip_package/build_pip_package.sh](tensorboard/pip_package/build_pip_package.sh)
- [tensorboard/pip_package/setup.py](tensorboard/pip_package/setup.py)
- [tensorboard/pip_package/test_pip_package.sh](tensorboard/pip_package/test_pip_package.sh)
- [third_party/BUILD](third_party/BUILD)
- [third_party/bh_tsne.LICENSE](third_party/bh_tsne.LICENSE)
- [third_party/bleach.BUILD](third_party/bleach.BUILD)
- [third_party/python.bzl](third_party/python.bzl)
- [third_party/webencodings.BUILD](third_party/webencodings.BUILD)
- [third_party/webencodings_license.patch](third_party/webencodings_license.patch)
- [third_party/workspace.bzl](third_party/workspace.bzl)

</details>



This document covers TensorBoard's deployment and distribution pipeline, including pip package creation, web asset bundling, and the multi-language build system infrastructure. The deployment process transforms source code and web assets into distributable Python packages that can be installed via pip.

For information about the build system itself, see [Build System](#6). For CI/CD pipeline details, see [CI/CD Pipeline](#7.2).

## Deployment Pipeline Overview

TensorBoard's deployment pipeline consists of several interconnected stages that transform source code into distributable packages:

```mermaid
graph TB
    subgraph "Source Code"
        PythonSrc["Python Source"]
        WebSrc["Web Assets (HTML/CSS/JS)"]
        RustSrc["Rust Source"]
        JavaSrc["Java Source"]
    end
    
    subgraph "Asset Processing"
        Vulcanize["Vulcanize.java"]
        WebBundle["webfiles.zip"]
        AssetPipeline["Web Asset Pipeline"]
    end
    
    subgraph "Build System"
        BazelBuild["Bazel Build"]
        YarnBuild["Yarn Build"]
        PythonBuild["Python Build"]
    end
    
    subgraph "Package Creation"
        BuildPipPackage["build_pip_package.sh"]
        SetupPy["setup.py"]
        Wheel["Python Wheel"]
    end
    
    subgraph "Testing & Validation"
        TestPipPackage["test_pip_package.sh"]
        SmokeTests["Smoke Tests"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Distribution"]
        TarGz["pip_packages.tar.gz"]
    end
    
    WebSrc --> Vulcanize
    Vulcanize --> WebBundle
    WebBundle --> AssetPipeline
    
    PythonSrc --> BazelBuild
    RustSrc --> BazelBuild
    JavaSrc --> BazelBuild
    WebSrc --> YarnBuild
    
    BazelBuild --> BuildPipPackage
    YarnBuild --> BuildPipPackage
    AssetPipeline --> BuildPipPackage
    
    BuildPipPackage --> SetupPy
    SetupPy --> Wheel
    Wheel --> TarGz
    
    TarGz --> TestPipPackage
    TestPipPackage --> SmokeTests
    SmokeTests --> PyPI
```

**Sources:** [tensorboard/pip_package/BUILD:1-119](), [tensorboard/pip_package/build_pip_package.sh:1-136](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:1-516]()

## Web Asset Processing with Vulcanize

The `Vulcanize` Java tool processes web assets by inlining imports, bundling stylesheets, and preparing the frontend for distribution:

```mermaid
graph TB
    subgraph "Input Assets"
        HtmlFiles["HTML Files"]
        CssFiles["CSS Files"]
        JsFiles["JavaScript Files"]
        WebfilesPbtxt["*.pbtxt Manifests"]
    end
    
    subgraph "Vulcanize Processing"
        VulcanizeMain["Vulcanize.main()"]
        DocumentParse["parse()"]
        Transform["transform()"]
        InlineScript["inlineScript()"]
        VisitStylesheet["visitStylesheet()"]
        VisitHtmlImport["visitHtmlImport()"]
        ExtractJs["extractAndTransformJavaScript()"]
        FlattenDoc["getFlattenedHTML5Document()"]
    end
    
    subgraph "Output"
        BundledHtml["Bundled HTML"]
        ExtractedJs["Extracted JavaScript"]
        WebfilesZip["webfiles.zip"]
    end
    
    HtmlFiles --> VulcanizeMain
    CssFiles --> VulcanizeMain
    JsFiles --> VulcanizeMain
    WebfilesPbtxt --> VulcanizeMain
    
    VulcanizeMain --> DocumentParse
    DocumentParse --> Transform
    Transform --> InlineScript
    Transform --> VisitStylesheet
    Transform --> VisitHtmlImport
    Transform --> ExtractJs
    Transform --> FlattenDoc
    
    InlineScript --> BundledHtml
    VisitStylesheet --> BundledHtml
    VisitHtmlImport --> BundledHtml
    ExtractJs --> ExtractedJs
    FlattenDoc --> BundledHtml
    
    BundledHtml --> WebfilesZip
    ExtractedJs --> WebfilesZip
```

The `Vulcanize` class performs several key transformations:

- **HTML Import Inlining**: The `visitHtmlImport()` method processes `<link rel="import">` tags and inlines the referenced HTML documents
- **Stylesheet Inlining**: The `visitStylesheet()` method converts external CSS references to inline `<style>` tags
- **Script Processing**: The `inlineScript()` method handles JavaScript inlining and the `extractAndTransformJavaScript()` method can optionally extract scripts to separate files
- **Document Flattening**: The `getFlattenedHTML5Document()` method normalizes nested documents into a single HTML5 document

**Sources:** [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:58-516](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD:1-34]()

## Pip Package Construction

The pip package construction process is orchestrated by `build_pip_package.sh` and configured through `setup.py`:

```mermaid
graph TB
    subgraph "Build Script Components"
        BuildPipPackage["build_pip_package.sh"]
        MainFunction["main()"]
        BuildFunction["build()"]
        Cleanup["cleanup()"]
    end
    
    subgraph "Source Assembly"
        Runfiles["${RUNFILES}"]
        CopyTensorboard["cp -LR tensorboard/"]
        MovePipFiles["mv pip_package files"]
        VendorDeps["mkdir tensorboard/_vendor"]
        BleachVendor["cp bleach/"]
        WebencodingsVendor["cp webencodings/"]
    end
    
    subgraph "Package Configuration"
        SetupPy["setup.py"]
        GetRequiredPackages["get_required_packages()"]
        GetReadme["get_readme()"]
        RequirementsTxt["requirements.txt"]
        ManifestIn["MANIFEST.in"]
        SetupCfg["setup.cfg"]
    end
    
    subgraph "Build Process"
        Virtualenv["virtualenv venv"]
        PipInstall["pip install wheel setuptools"]
        BdistWheel["python setup.py bdist_wheel"]
        SourceDateEpoch["SOURCE_DATE_EPOCH=1577836800"]
    end
    
    subgraph "Output"
        WheelFile["*.whl"]
        TarGzOutput["pip_packages.tar.gz"]
    end
    
    BuildPipPackage --> MainFunction
    MainFunction --> BuildFunction
    BuildFunction --> Runfiles
    
    Runfiles --> CopyTensorboard
    CopyTensorboard --> MovePipFiles
    MovePipFiles --> VendorDeps
    VendorDeps --> BleachVendor
    VendorDeps --> WebencodingsVendor
    
    SetupPy --> GetRequiredPackages
    GetRequiredPackages --> RequirementsTxt
    SetupPy --> GetReadme
    
    BleachVendor --> Virtualenv
    WebencodingsVendor --> Virtualenv
    Virtualenv --> PipInstall
    PipInstall --> BdistWheel
    SourceDateEpoch --> BdistWheel
    
    BdistWheel --> WheelFile
    WheelFile --> TarGzOutput
    
    BuildFunction --> Cleanup
```

The build process follows these key steps:

1. **Source Assembly**: Copies TensorBoard source files from Bazel runfiles and reorganizes the directory structure
2. **Dependency Vendoring**: Creates a `_vendor` directory containing `bleach` and `webencodings` dependencies to avoid version conflicts
3. **Virtual Environment**: Creates an isolated Python environment for building the package
4. **Wheel Creation**: Uses `setup.py bdist_wheel` to create the distributable wheel file
5. **Reproducible Builds**: Sets `SOURCE_DATE_EPOCH` for deterministic timestamps

**Sources:** [tensorboard/pip_package/build_pip_package.sh:63-133](), [tensorboard/pip_package/setup.py:17-86]()

## Package Configuration and Metadata

The `setup.py` file defines the package structure and metadata:

| Configuration | Value | Source |
|---------------|-------|--------|
| Package Name | `tensorboard` | [setup.py:39]() |
| Version | `tensorboard.version.VERSION` | [setup.py:40]() |
| Entry Points | `tensorboard = tensorboard.main:run_main` | [setup.py:35]() |
| Python Requirement | `>=3.9` | [setup.py:67]() |
| Package Data | `webfiles.zip`, projector assets | [setup.py:54-64]() |

The setup configuration includes:

- **Console Scripts**: The `tensorboard` command maps to `tensorboard.main:run_main`
- **Plugin Entry Points**: The projector plugin is registered as `tensorboard.plugins.projector.projector_plugin:ProjectorPlugin`
- **Package Data**: Web assets are bundled as `webfiles.zip` and projector-specific assets are included
- **Dependencies**: Runtime dependencies are read from `requirements.txt` via `get_required_packages()`

**Sources:** [tensorboard/pip_package/setup.py:22-86]()

## Build System Integration

The Bazel build system orchestrates the multi-language build process:

```mermaid
graph TB
    subgraph "Bazel Workspace"
        WorkspaceFile["WORKSPACE"]
        WorkspaceBzl["workspace.bzl"]
        BazelVersions["versions.check()"]
    end
    
    subgraph "Language-Specific Rules"
        RulesPython["rules_python"]
        RulesNodejs["rules_nodejs"]
        RulesRust["rules_rust"]
        RulesClosure["rules_closure"]
        RulesSass["rules_sass"]
    end
    
    subgraph "Third-Party Dependencies"
        TensorboardWorkspace["tensorboard_workspace()"]
        PythonWorkspace["tensorboard_python_workspace()"]
        JsWorkspace["tensorboard_js_workspace()"]
        RustWorkspace["tensorboard_rust_workspace()"]
        FontsWorkspace["tensorboard_fonts_workspace()"]
    end
    
    subgraph "External Dependencies"
        Protobuf["com_google_protobuf"]
        Grpc["com_github_grpc_grpc"]
        YarnInstall["yarn_install()"]
        BrowserRepos["browser_repositories()"]
    end
    
    subgraph "Build Targets"
        PipPackageTarget[":pip_package"]
        BuildPipPackageTarget[":build_pip_package"]
        TestPipPackageTarget[":test_pip_package"]
    end
    
    WorkspaceFile --> BazelVersions
    WorkspaceFile --> RulesPython
    WorkspaceFile --> RulesNodejs
    WorkspaceFile --> RulesRust
    WorkspaceFile --> RulesClosure
    WorkspaceFile --> RulesSass
    
    WorkspaceBzl --> TensorboardWorkspace
    TensorboardWorkspace --> PythonWorkspace
    TensorboardWorkspace --> JsWorkspace
    TensorboardWorkspace --> RustWorkspace
    TensorboardWorkspace --> FontsWorkspace
    
    WorkspaceFile --> Protobuf
    WorkspaceFile --> Grpc
    WorkspaceFile --> YarnInstall
    TensorboardWorkspace --> BrowserRepos
    
    RulesPython --> PipPackageTarget
    PipPackageTarget --> BuildPipPackageTarget
    BuildPipPackageTarget --> TestPipPackageTarget
```

The build system enforces version constraints and manages dependencies:

- **Bazel Version**: Minimum version `6.5.0`, maximum `6.999.0` ([WORKSPACE:17-25]())
- **Protobuf**: Pinned to version `3.19.6` for TensorFlow compatibility ([WORKSPACE:147-155]())
- **gRPC**: Version `1.48.2` for protobuf compatibility ([WORKSPACE:162-170]())
- **Node.js**: Uses `yarn_install` for frontend dependencies ([WORKSPACE:86-99]())

**Sources:** [WORKSPACE:1-200](), [third_party/workspace.bzl:27-146]()

## Testing and Validation

The `test_pip_package.sh` script validates the built package through comprehensive smoke tests:

```mermaid
graph TB
    subgraph "Test Setup"
        TestPipPackage["test_pip_package.sh"]
        ParseArgs["parse_args()"]
        InitializeWorkdir["initialize_workdir()"]
        ExtractWheels["extract_wheels()"]
    end
    
    subgraph "Test Environment"
        TfVersion["--tf-version"]
        CreateVirtualenv["virtualenv venv"]
        InstallTensorflow["pip install tensorflow"]
        InstallTensorboard["pip install tensorboard"]
        PipFreeze["pip freeze"]
    end
    
    subgraph "Application Tests"
        TensorboardBinary["tensorboard --port=0"]
        HttpEndpoints["curl /"]
        IndexHtml["grep tb-webapp"]
        LogdirJson["curl /data/logdir"]
        ProjectorRuns["curl /data/plugin/projector/runs"]
        ProjectorBinary["curl projector_binary.html"]
    end
    
    subgraph "API Tests"
        TensorboardApi["import tensorboard as tb"]
        VersionCheck["tb.__version__"]
        ErrorClasses["tb.errors.NotFoundError"]
        ProjectorApi["visualize_embeddings"]
        NotebookApi["tb.notebook.start"]
        HparamsApi["hp.hparams_pb()"]
    end
    
    subgraph "TensorFlow Integration"
        TfSummaryTest["test_tf_summary()"]
        ScalarPb["tb.summary.v1.scalar_pb()"]
        ScalarV2["tb.summary.scalar()"]
        MeshSummary["mesh.summary"]
        ImportSequences["import tensorflow.summary"]
    end
    
    TestPipPackage --> ParseArgs
    ParseArgs --> InitializeWorkdir
    InitializeWorkdir --> ExtractWheels
    
    ExtractWheels --> CreateVirtualenv
    CreateVirtualenv --> InstallTensorflow
    InstallTensorflow --> InstallTensorboard
    InstallTensorboard --> PipFreeze
    
    PipFreeze --> TensorboardBinary
    TensorboardBinary --> HttpEndpoints
    HttpEndpoints --> IndexHtml
    HttpEndpoints --> LogdirJson
    HttpEndpoints --> ProjectorRuns
    HttpEndpoints --> ProjectorBinary
    
    ProjectorBinary --> TensorboardApi
    TensorboardApi --> VersionCheck
    TensorboardApi --> ErrorClasses
    TensorboardApi --> ProjectorApi
    TensorboardApi --> NotebookApi
    TensorboardApi --> HparamsApi
    
    HparamsApi --> TfSummaryTest
    TfSummaryTest --> ScalarPb
    TfSummaryTest --> ScalarV2
    TfSummaryTest --> MeshSummary
    TfSummaryTest --> ImportSequences
```

The test suite covers:

- **Server Functionality**: Starts TensorBoard server and validates HTTP endpoints
- **API Coverage**: Tests Python API imports and functionality
- **TensorFlow Integration**: Validates `tf.summary` compatibility across versions
- **Plugin System**: Verifies projector and hparams plugins work correctly

**Sources:** [tensorboard/pip_package/test_pip_package.sh:32-197]()

## Distribution Mechanisms

The final distribution process creates multiple output formats:

| Output Type | File | Purpose |
|-------------|------|---------|
| Python Wheel | `*.whl` | Standard pip installable package |
| Tar Archive | `pip_packages.tar.gz` | Compressed distribution for CI/CD |
| Deterministic Archive | `deterministic_tar_gz.py` | Reproducible builds |

The distribution process uses:

- **Deterministic Timestamps**: `SOURCE_DATE_EPOCH=1577836800` ensures reproducible builds
- **Wheel Format**: Standard Python wheel format for pip installation
- **Tar Compression**: For CI/CD pipeline integration and storage

**Sources:** [tensorboard/pip_package/build_pip_package.sh:114-132](), [tensorboard/pip_package/BUILD:11-23]()

---

