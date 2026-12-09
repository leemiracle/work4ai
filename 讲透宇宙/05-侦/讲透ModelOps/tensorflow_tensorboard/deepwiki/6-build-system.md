<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorboard · page 6 Build System · fetched 2026-11-28 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [package.json](package.json)
- [patches/@bazel+concatjs+5.7.0.patch](patches/@bazel+concatjs+5.7.0.patch)
- [patches/BUILD](patches/BUILD)
- [patches/README.md](patches/README.md)
- [tensorboard/defs/defs.bzl](tensorboard/defs/defs.bzl)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This page documents TensorBoard's build system architecture, which is based on Bazel. The build system handles compiling and packaging TensorBoard's components, including Python backend code, TypeScript/JavaScript frontend code, CSS/SASS styles, and HTML templates, into distributable packages.

For information about the web assets pipeline specifically, see [Web Assets Pipeline](#6.1). For details about custom Bazel rules used by TensorBoard, see [Bazel Rules for TensorBoard](#6.2).

## Overview

TensorBoard employs a complex build system to handle its multi-language codebase. The primary technologies used include:

1. **Bazel** - The core build system used to compile and package TensorBoard
2. **TypeScript/JavaScript** - For frontend development, using Angular
3. **Python** - For backend development 
4. **SASS/CSS** - For styling components
5. **Build toolchain integrations** - Including Angular's build tools, ESBuild, and more

The build system is responsible for:
- Compiling TypeScript code to JavaScript
- Processing and bundling web assets (HTML, CSS, JS)
- Building Python packages
- Creating distributable packages (pip package)
- Managing dependencies between components

Sources: [WORKSPACE:1-200](), [package.json:1-137](), [tensorboard/defs/defs.bzl:1-335]()

## Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Inputs"
        PySrc["Python Source\nFiles"]
        TSSrc["TypeScript Source\nFiles"]
        HTMLSrc["HTML Templates"]
        SASSSrc["SASS/CSS Files"]
        Assets["Static Assets"]
    end

    subgraph "Bazel Build System"
        BazelRules["Bazel Rules\n(defs.bzl, web.bzl)"]
        CustomRules["Custom TensorBoard Rules\n(tf_ts_library, tf_web_library, etc.)"]
        NgToolchain["Angular Build Toolchain"]
        ESBuild["ESBuild\n(JS bundling)"]
        BazelPyRules["Python Build Rules"]
    end

    subgraph "Build Outputs"
        WebBundle["Bundled Web Assets\n(webfiles.zip)"]
        PipPackage["Pip Package\n(pip_packages.tar.gz)"]
        JSBundles["JavaScript Bundles"]
    end

    PySrc --> BazelPyRules
    TSSrc --> CustomRules
    TSSrc --> NgToolchain
    HTMLSrc --> CustomRules
    SASSSrc --> CustomRules
    Assets --> CustomRules

    BazelRules --> CustomRules
    BazelRules --> BazelPyRules
    
    CustomRules --> JSBundles
    CustomRules --> WebBundle
    NgToolchain --> JSBundles
    ESBuild --> JSBundles
    BazelPyRules --> PipPackage
    WebBundle --> PipPackage
    JSBundles --> WebBundle
```

Sources: [tensorboard/defs/defs.bzl:1-335](), [WORKSPACE:1-200](), [package.json:1-137]()

## Key Build Rules and Components

TensorBoard defines custom Bazel rules to handle its specific build requirements. These rules are primarily defined in `tensorboard/defs/defs.bzl` and `tensorboard/defs/web.bzl`.

### Core Build Rules

```mermaid
graph TD
    subgraph "Frontend Build Rules"
        tf_ts_library["tf_ts_library\n(TypeScript libraries)"]
        tf_ng_module["tf_ng_module\n(Angular modules)"]
        tf_js_binary["tf_js_binary\n(JavaScript bundles)"]
        tf_ng_prod_js_binary["tf_ng_prod_js_binary\n(Prod-optimized Angular bundles)"]
        tf_sass_binary["tf_sass_binary\n(SASS compilation)"]
        tf_web_library["tf_web_library\n(Web assets)"]
        tb_combine_html["tb_combine_html\n(HTML bundling)"]
    end

    subgraph "Testing Rules"
        tf_ng_web_test_suite["tf_ng_web_test_suite\n(Angular tests)"]
    end

    subgraph "Packaging Rules"
        tensorboard_zip_file["tensorboard_zip_file\n(ZIP packaging)"]
        pip_package["pip_package\n(Python packaging)"]
    end

    tf_ts_library --> tf_ng_module
    tf_ts_library --> tf_js_binary
    tf_ng_module --> tf_ng_prod_js_binary
    tf_ng_module --> tf_ng_web_test_suite
    tf_sass_binary --> tf_web_library
    tf_js_binary --> tf_web_library
    tf_web_library --> tb_combine_html
    tf_web_library --> tensorboard_zip_file
    tb_combine_html --> tensorboard_zip_file
    tensorboard_zip_file --> pip_package
```

Sources: [tensorboard/defs/defs.bzl:29-288](), [tensorboard/defs/web.bzl:269-294](), [tensorboard/defs/zipper.bzl:19-56]()

### Key Build Components Table

| Component | Purpose | Defined In |
|-----------|---------|------------|
| `tf_ts_library` | Compiles TypeScript libraries | `tensorboard/defs/defs.bzl` |
| `tf_ng_module` | Builds Angular modules | `tensorboard/defs/defs.bzl` |
| `tf_js_binary` | Creates JavaScript bundles using ESBuild | `tensorboard/defs/defs.bzl` |
| `tf_ng_prod_js_binary` | Creates production-optimized Angular bundles | `tensorboard/defs/defs.bzl` |
| `tf_sass_binary` | Compiles SASS to CSS | `tensorboard/defs/defs.bzl` |
| `tf_web_library` | Packages web assets | `tensorboard/defs/web.bzl` |
| `tb_combine_html` | Bundles HTML with imported resources | `tensorboard/defs/internal/html.bzl` |
| `tensorboard_zip_file` | Creates ZIP archives of web assets | `tensorboard/defs/zipper.bzl` |
| `Vulcanize` | Java tool for bundling web assets | `tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java` |

Sources: [tensorboard/defs/defs.bzl:29-335](), [tensorboard/defs/web.bzl:269-294](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518]()

## Build Process Workflow

The build process for TensorBoard involves several stages, from compiling source code to creating the final distributable packages.

```mermaid
flowchart TD
    SrcCode["Source Code\n(Python, TypeScript, HTML, CSS)"]
    
    subgraph "TypeScript Build Process"
        TSCompile["TypeScript Compilation\n(tf_ts_library)"]
        NgBuild["Angular Build\n(tf_ng_module)"]
        JsBundle["JavaScript Bundling\n(tf_js_binary, tf_ng_prod_js_binary)"]
    end
    
    subgraph "Web Assets Process"
        SassCompile["SASS Compilation\n(tf_sass_binary)"]
        WebPackage["Web Assets Packaging\n(tf_web_library)"]
        HTMLBundle["HTML Bundling\n(tb_combine_html)"]
        Vulcanize["Vulcanize Process\n(inline imports)"]
        WebZip["Web ZIP Creation\n(tensorboard_zip_file)"]
    end
    
    subgraph "Python Build Process"
        PyBuild["Python Build\n(py_library, py_binary)"]
        PyTest["Python Tests\n(py_test)"]
    end
    
    subgraph "Packaging Process"
        PipPkg["Pip Package Build\n(build_pip_package.sh)"]
        WheelPkg["Wheel Package"]
    end
    
    SrcCode --> TSCompile
    SrcCode --> SassCompile
    SrcCode --> PyBuild
    
    TSCompile --> NgBuild
    NgBuild --> JsBundle
    TSCompile --> JsBundle
    
    SassCompile --> WebPackage
    JsBundle --> WebPackage
    WebPackage --> HTMLBundle
    HTMLBundle --> Vulcanize
    Vulcanize --> WebZip
    
    PyBuild --> PyTest
    PyBuild --> PipPkg
    WebZip --> PipPkg
    PipPkg --> WheelPkg
```

Sources: [tensorboard/pip_package/build_pip_package.sh:1-139](), [tensorboard/defs/defs.bzl:29-335](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518]()

## TypeScript and Angular Build Process

TensorBoard's frontend is built using TypeScript and Angular. The build process for these components is handled by custom Bazel rules.

### TypeScript Compilation

The `tf_ts_library` rule is responsible for compiling TypeScript code into JavaScript. It wraps the `ts_library` rule from `@npm//@bazel/typescript`.

```mermaid
flowchart TD
    TSSrc["TypeScript Source\n(.ts files)"] --> TSConfig["tsconfig.json"]
    TSSrc --> tf_ts_library["tf_ts_library Rule"]
    TSConfig --> tf_ts_library
    tf_ts_library --> ESM["ES Modules\n(.mjs files)"]
    
    subgraph "Angular-specific"
        TSAngular["Angular TypeScript\n(.ts with @Component)"] --> tf_ng_module["tf_ng_module Rule"]
        tf_ng_module --> AngularCompiled["Compiled Angular\n(with metadata)"]
    end
    
    ESM --> JsBundle["JavaScript Bundle\n(tf_js_binary)"]
    AngularCompiled --> NgBundle["Angular Bundle\n(tf_ng_prod_js_binary)"]
    
    JsBundle --> FinalJS["Final JavaScript\n(.js files)"]
    NgBundle --> FinalJS
```

Sources: [tensorboard/defs/defs.bzl:134-180](), [tensorboard/defs/defs.bzl:29-91](), [tensorboard/defs/defs.bzl:93-127](), [tsconfig.json:1-28]()

### Key Points about TypeScript Compilation

- TensorBoard uses `tf_ts_library` for compiling TypeScript code, which is a wrapper around `ts_library` from `@npm//@bazel/typescript`.
- For Angular components, `tf_ng_module` is used, which enables Angular-specific compilation features.
- JavaScript bundling is done using either `tf_js_binary` (for general JS) or `tf_ng_prod_js_binary` (for Angular production builds).
- `tf_js_binary` uses ESBuild for fast bundling, while `tf_ng_prod_js_binary` uses the Angular build toolchain for optimized production bundles.
- TypeScript compilation is configured through `tsconfig.json` at the root of the repository.

Sources: [tensorboard/defs/defs.bzl:134-180](), [tensorboard/defs/defs.bzl:29-91](), [tensorboard/defs/defs.bzl:93-127](), [tsconfig.json:1-28]()

## Web Asset Processing

TensorBoard uses several custom rules to process web assets such as HTML, CSS, and JavaScript.

### Web Asset Build Process

```mermaid
flowchart TD
    HTMLSrc["HTML Source"] --> tf_web_library["tf_web_library"]
    SASSSrc["SASS Source"] --> tf_sass_binary["tf_sass_binary"]
    JSSrc["JavaScript/TypeScript"] --> tf_ts_library["tf_ts_library"]
    
    tf_sass_binary --> CSSOut["Compiled CSS"]
    tf_ts_library --> JSOut["Compiled JS"]
    
    CSSOut --> tf_web_library
    JSOut --> tf_web_library
    
    tf_web_library --> WebfilesInfo["WebfilesInfo\n(Manifest + Files)"]
    
    WebfilesInfo --> tb_combine_html["tb_combine_html"]
    tb_combine_html --> VulcanizeProcess["Vulcanize Process"]
    
    VulcanizeProcess --> FinalHTML["Final HTML\n(with inlined imports)"]
    VulcanizeProcess --> ExtractedJS["Extracted JavaScript"]
    
    WebfilesInfo --> tensorboard_zip_file["tensorboard_zip_file"]
    FinalHTML --> tensorboard_zip_file
    ExtractedJS --> tensorboard_zip_file
    
    tensorboard_zip_file --> WebfilesZip["webfiles.zip"]
```

Sources: [tensorboard/defs/web.bzl:36-291](), [tensorboard/defs/internal/html.bzl:20-137](), [tensorboard/defs/zipper.bzl:19-56](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518]()

### Vulcanize Process

The Vulcanize process is a key part of web asset processing, responsible for inlining HTML imports and extracting JavaScript to create optimized bundles.

```mermaid
flowchart TD
    HtmlInput["HTML Input\n(with imports)"] --> VulcanizeJava["Vulcanize.java"]
    Manifests["WebFiles Manifests"] --> VulcanizeJava
    
    VulcanizeJava --> ParseHTML["Parse HTML"]
    ParseHTML --> ProcessImports["Process HTML Imports"]
    ProcessImports --> InlineStyles["Inline CSS Stylesheets"]
    InlineStyles --> InlineScripts["Process Scripts"]
    
    subgraph "Script Processing"
        InlineScripts --> ExtractJS["Extract JS to Separate File"]
        InlineScripts --> InlineJS["Inline Script Content"]
    end
    
    ExtractJS --> OutputJS["Output JS Bundle"]
    InlineJS --> FlattenHTML["Flatten HTML Structure"]
    FlattenHTML --> OutputHTML["Output HTML File"]
```

Sources: [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518](), [tensorboard/defs/internal/html.bzl:20-137]()

## Python Packaging

TensorBoard's Python components are packaged using a custom build process defined in `tensorboard/pip_package/build_pip_package.sh`.

### Python Package Build Process

```mermaid
flowchart TD
    BazelBuild["Bazel Build\n(//tensorboard:lib, etc.)"] --> BuildPipPkg["build_pip_package.sh"]
    
    subgraph "build_pip_package.sh"
        CopyFiles["Copy Files to Temp Directory"]
        MoveFiles["Move Files to Correct Structure"]
        VendorLibs["Add Vendored Libraries"]
        BuildWheel["Build Wheel Package"]
    end
    
    BuildPipPkg --> CopyFiles
    CopyFiles --> MoveFiles
    MoveFiles --> VendorLibs
    VendorLibs --> BuildWheel
    
    BuildWheel --> WheelFile["Wheel File\n(.whl)"]
    WheelFile --> PipPackage["pip_packages.tar.gz"]
```

Sources: [tensorboard/pip_package/build_pip_package.sh:1-139](), [tensorboard/pip_package/setup.py:1-87](), [tensorboard/pip_package/BUILD:1-120]()

### Key Components in Python Packaging

The Python packaging process includes several important steps:

1. Bazel builds the TensorBoard Python library and other components
2. `build_pip_package.sh` script:
   - Copies necessary files to a temporary directory
   - Restructures the files to match the desired package layout
   - Adds vendored libraries (html5lib, bleach, webencodings)
   - Builds a wheel package using setuptools
3. The result is a Python wheel file that can be installed via pip

Sources: [tensorboard/pip_package/build_pip_package.sh:1-139](), [tensorboard/pip_package/setup.py:1-87](), [tensorboard/pip_package/BUILD:1-120]()

## Dependency Management

TensorBoard manages its dependencies through multiple mechanisms:

### Bazel Dependencies

Bazel dependencies are defined in the `WORKSPACE` file and loaded through various workspaces:

```mermaid
flowchart TD
    WORKSPACE["WORKSPACE file"] --> BazelDeps["Bazel Dependencies\n(http_archive, etc.)"]
    WORKSPACE --> ThirdParty["third_party/workspace.bzl"]
    
    ThirdParty --> TBWorkspace["tensorboard_workspace()"]
    
    TBWorkspace --> FontsWS["tensorboard_fonts_workspace()"]
    TBWorkspace --> PythonWS["tensorboard_python_workspace()"]
    TBWorkspace --> JsWS["tensorboard_js_workspace()"]
    TBWorkspace --> RustWS["tensorboard_rust_workspace()"]
    
    WORKSPACE --> YarnInstall["yarn_install\n(npm dependencies)"]
    YarnInstall --> NodeModules["@npm//node_modules"]
```

Sources: [WORKSPACE:1-200](), [third_party/workspace.bzl:1-141](), [package.json:1-137]()

### NPM/Yarn Dependencies

Frontend dependencies are managed through `package.json` and `yarn.lock`:

1. The `package.json` file defines required NPM packages and their versions
2. The `yarn.lock` file locks the exact versions of all dependencies
3. Bazel's `yarn_install` rule in `WORKSPACE` makes these dependencies available to the build system

Sources: [package.json:1-137](), [WORKSPACE:86-99]()

## Build System Integration with CI/CD

The build system is integrated with CI/CD workflows through GitHub Actions and release processes:

```mermaid
flowchart TD
    GitRepo["GitHub Repository"] --> PREvent["Pull Request Event"]
    GitRepo --> PushEvent["Push to Main Event"]
    
    PREvent --> GHActions["GitHub Actions\nCI/CD Pipeline"]
    PushEvent --> GHActions
    
    GHActions --> BazelBuild["Bazel Build\n(//tensorboard:all)"]
    GHActions --> BazelTest["Bazel Test\n(//tensorboard:all)"]
    
    BazelBuild --> BuildPkg["Build Pip Package"]
    BazelTest --> TestResult["Test Results"]
    
    BuildPkg --> UploadArtifact["Upload Build Artifact"]
    TestResult --> PRStatus["PR Status Check"]
    
    PushEvent --> NightlyRelease["Nightly Release Workflow"]
    NightlyRelease --> BuildNightly["Build Nightly Package"]
    BuildNightly --> PublishPyPI["Publish to PyPI"]
```

Sources: [WORKSPACE:22-25](), [package.json:9-14]()

## Summary

TensorBoard's build system is a sophisticated integration of Bazel, custom build rules, and various toolchains for processing different types of source files. The system is designed to handle the diverse components of TensorBoard, from Python backend code to TypeScript/Angular frontend code, and package them into distributable formats.

Key aspects of the build system include:

1. **Custom Bazel rules** for building TypeScript/JavaScript, bundling web assets, and packaging the application
2. **Integration with Angular build toolchain** for optimized production builds
3. **Vulcanize process** for HTML bundling and optimization
4. **Python packaging** to create pip-installable packages
5. **Dependency management** through Bazel and Yarn

Understanding the build system is essential for contributors who want to make changes to TensorBoard, particularly those working on the frontend components.

Sources: [tensorboard/defs/defs.bzl:1-335](), [WORKSPACE:1-200](), [package.json:1-137](), [tensorboard/pip_package/build_pip_package.sh:1-139]()

---

