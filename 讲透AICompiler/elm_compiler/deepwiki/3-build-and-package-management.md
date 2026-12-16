<!-- source: DeepWiki mcp.deepwiki.com · repo elm/compiler · page 3 Build and Package Management · fetched 2026-11-17 -->

# Build and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This document explains the build system and package management infrastructure in Elm, covering how Elm projects are configured, built, and how dependencies are managed. For information about the actual compilation pipeline that transforms Elm code to JavaScript, see [Compilation Pipeline](#2).

## Overview

The build and package management system in Elm handles several core responsibilities:

1. Reading and interpreting project configuration (`elm.json`)
2. Resolving and managing dependencies between packages
3. Building projects by compiling Elm modules in the correct order
4. Installing, publishing, and versioning packages

This infrastructure provides the foundation for the `elm make`, `elm install`, `elm publish`, and other CLI commands that developers use to work with Elm projects.

```mermaid
flowchart TD
    elmjson["elm.json"] --> Outline["Outline\n(Project Configuration)"]
    Outline --> Details["Details\n(Validated Project)"]
    Details --> Build["Build Process"]
    
    Registry["Package Registry"] --> Solver["Dependency Solver"]
    Solver --> Details
    
    Build -->|"Produces"| elmi["*.elmi\n(Interfaces)"]
    Build --> |"Produces"| elmo["*.elmo\n(Objects)"]
    Build --> |"Produces"| JS["JavaScript Output"]
    
    Details --> |"Used by"| Make["elm make"]
    Details --> |"Used by"| Install["elm install"]
    Details --> |"Used by"| Publish["elm publish"]
    Details --> |"Used by"| Bump["elm bump"]
    Details --> |"Used by"| REPL["elm repl"]
```

Sources: builder/src/Build.hs, builder/src/Elm/Details.hs, terminal/src/Make.hs, terminal/src/Install.hs, terminal/src/Publish.hs

## Project Configuration

Elm projects are configured via an `elm.json` file that defines the project structure, dependencies, and other metadata. The file is parsed and represented internally by the `Outline` type.

### Application vs Package Projects

Elm supports two types of projects:

```mermaid
classDiagram
    class "Outline" {
        App AppOutline
        Pkg PkgOutline
    }
    
    class "AppOutline" {
        _app_elm_version: Version
        _app_source_dirs: List[SrcDir]
        _app_deps_direct: Map[Name, Version]
        _app_deps_indirect: Map[Name, Version]
        _app_test_direct: Map[Name, Version]
        _app_test_indirect: Map[Name, Version]
    }
    
    class "PkgOutline" {
        _pkg_name: Name
        _pkg_summary: String
        _pkg_license: License
        _pkg_version: Version
        _pkg_exposed: Exposed
        _pkg_deps: Map[Name, Constraint]
        _pkg_test_deps: Map[Name, Constraint]
        _pkg_elm_version: Constraint
    }
    
    Outline --> "1" AppOutline : contains
    Outline --> "1" PkgOutline : contains
```

Sources: builder/src/Elm/Outline.hs:48-74

#### Application Projects

Application projects (`type: "application"`) are meant for Elm applications that will be compiled to JavaScript and run in a browser or Node.js. Key features:

- List dependencies with exact versions
- Distinguish between direct and indirect dependencies
- Store source code in one or more source directories
- Not publishable to the Elm package registry

Example `elm.json` for an application:

```json
{
  "type": "application",
  "source-directories": ["src"],
  "elm-version": "0.19.1",
  "dependencies": {
    "direct": {
      "elm/core": "1.0.5",
      "elm/html": "1.0.0"
    },
    "indirect": {
      "elm/virtual-dom": "1.0.2"
    }
  },
  "test-dependencies": {
    "direct": {},
    "indirect": {}
  }
}
```

Sources: builder/src/Elm/Outline.hs:53-61, builder/src/Elm/Outline.hs:286-294

#### Package Projects

Package projects (`type: "package"`) are meant for reusable libraries that can be published to the Elm package registry. Key features:

- List dependencies with version constraints rather than exact versions
- Expose specific modules for other packages to use
- Require a license, summary, and semantic versioning
- Source code must be in a `src` directory

Example `elm.json` for a package:

```json
{
  "type": "package",
  "name": "author/package",
  "summary": "A useful package for Elm",
  "license": "BSD-3-Clause",
  "version": "1.0.0",
  "exposed-modules": ["Module1", "Module2"],
  "elm-version": "0.19.0 <= v < 0.20.0",
  "dependencies": {
    "elm/core": "1.0.0 <= v < 2.0.0"
  },
  "test-dependencies": {}
}
```

Sources: builder/src/Elm/Outline.hs:64-74, builder/src/Elm/Outline.hs:295-307

## The Build System

The build system is responsible for compiling Elm modules in the correct order, managing dependencies, and producing the final JavaScript output.

### Build Process Flow

```mermaid
flowchart TD
    Start["Start Build"] --> ReadConfig["Read elm.json\n(Outline.read)"]
    ReadConfig --> ValidateConfig["Validate Project\n(Details.load)"]
    ValidateConfig --> Crawling["Module Crawling\n(Build.fromPaths/fromExposed)"]
    Crawling --> CheckCycles["Check for Cycles\n(checkForCycles)"]
    CheckCycles --> CompileModules["Compile Modules\n(compile)"]
    CompileModules --> WriteArtifacts["Write Artifacts\n(writeDetails)"]
    WriteArtifacts --> End["End Build"]
```

Sources: builder/src/Build.hs:137-187, builder/src/Build.hs:612-633, builder/src/Build.hs:702-768

### Key Components

#### The Build Module

The `Build` module (`builder/src/Build.hs`) is the heart of the build system. It provides two main entry points:

- `fromExposed`: Builds a package by compiling its exposed modules
- `fromPaths`: Builds an application by compiling specific entry point modules

Both functions follow a similar process:
1. Crawl the module dependency graph
2. Check for dependency cycles
3. Compile modules in the correct order
4. Write built artifacts to disk

Sources: builder/src/Build.hs:137-164, builder/src/Build.hs:188-220, builder/src/Build.hs:268-334

#### The Module Crawling Process

Module crawling is how the compiler discovers all modules to compile. Starting from entry points (exposed modules for packages, or specific modules for applications), it:

1. Finds each module file on disk
2. Parses the module to extract imports
3. Recursively crawls imported modules
4. Identifies any import cycles or missing modules

```mermaid
flowchart TD
    StartCrawl["Start Crawl"] --> FindFile["Find Module File"]
    FindFile --> ParseFile["Parse Module"]
    ParseFile --> ExtractImports["Extract Imports"]
    ExtractImports --> ForEachImport{For each import}
    ForEachImport --> |"Recurse"| FindFile
    ForEachImport --> |"Done"| BuildGraph["Build Dependency Graph"]
    BuildGraph --> DetectCycles["Detect Cycles"]
    DetectCycles --> EndCrawl["End Crawl"]
```

Sources: builder/src/Build.hs:268-334, builder/src/Build.hs:612-650

#### Compilation Phase

After crawling, the build system compiles modules starting from those with no dependencies, and works up the dependency graph:

1. Check if a module's dependencies are compiled
2. If dependencies have changed, recompile the module
3. Otherwise, use the cached version if available
4. Write compiled artifacts to disk

Sources: builder/src/Build.hs:366-482, builder/src/Build.hs:702-738

#### Build Artifacts

The build process generates several types of files:

| File Extension | Description | Location |
|----------------|-------------|----------|
| `.elmi` | Module interfaces (types, exposed values) | `elm-stuff/{compiler-version}/` |
| `.elmo` | Optimized module objects | `elm-stuff/{compiler-version}/` |
| `d.dat` | Project details | `elm-stuff/{compiler-version}/` |
| `i.dat` | Interface cache | `elm-stuff/{compiler-version}/` |
| `o.dat` | Object cache | `elm-stuff/{compiler-version}/` |

Sources: builder/src/Stuff.hs:38-84

## Dependency Management

Elm has a sophisticated dependency management system that handles package resolution, installation, and version compatibility.

### Dependency Resolution Process

```mermaid
flowchart TD
    Start["Dependency Resolution"] --> ReadElmJson["Read elm.json"]
    ReadElmJson --> GetConstraints["Extract Dependency Constraints"]
    GetConstraints --> CheckRegistry["Query Package Registry"]
    CheckRegistry --> SolveDeps["Solve Dependencies\n(Solver.verify)"]
    SolveDeps --> CheckCache["Check Package Cache"]
    CheckCache --> MissingPkgs{Missing Packages?}
    MissingPkgs --> |"Yes"| DownloadPkgs["Download Packages"]
    MissingPkgs --> |"No"| UpdateElmJson["Update elm.json"]
    DownloadPkgs --> UpdateElmJson
    UpdateElmJson --> End["End Resolution"]
```

Sources: builder/src/Elm/Details.hs:214-296, terminal/src/Install.hs:125-144

### Key Components

#### Details and ValidOutline

The `Details` type represents a fully validated project with its dependencies resolved. It's built from an `Outline` through the validation process in `Details.load`.

```mermaid
classDiagram
    class "Details" {
        _outlineTime: File.Time
        _outline: ValidOutline
        _buildID: BuildID
        _locals: Map[ModuleName, Local]
        _foreigns: Map[ModuleName, Foreign]
        _extras: Extras
    }
    
    class "ValidOutline" {
        ValidApp(NE.List SrcDir)
        ValidPkg(Name, [ModuleName], Map[Name, Version])
    }
    
    Details --> "1" ValidOutline : contains
```

Sources: builder/src/Elm/Details.hs:67-85

#### Package Installation

The `Install` module (`terminal/src/Install.hs`) handles the `elm install` command, which:

1. Parses the package name to install
2. Resolves the package and its dependencies
3. Updates the `elm.json` file with the new dependencies
4. Verifies that the updated project builds correctly

Sources: terminal/src/Install.hs:53-63, terminal/src/Install.hs:125-144

#### Dependency Solver

The dependency solver resolves version constraints to determine compatible sets of packages. For applications, it uses a constraint solver to find a valid set of package versions that satisfies all constraints.

Sources: builder/src/Elm/Details.hs:214-296, terminal/src/Install.hs:188-206

## Package Publishing

Elm has a strict package publication process to maintain quality and compatibility.

### Publication Process

```mermaid
flowchart TD
    Start["elm publish"] --> ReadOutline["Read elm.json"]
    ReadOutline --> ValidatePkg["Validate Package\n(verifyVersion, verifyReadme, etc.)"]
    ValidatePkg --> BuildPkg["Build Package\n(verifyBuild)"]
    BuildPkg --> ComputeVersion["Compute Version\n(getDocs + diff + bump)"]
    ComputeVersion --> VerifyGitTag["Verify Git Tag"]
    VerifyGitTag --> VerifyNoChanges["Verify No Local Changes"]
    VerifyNoChanges --> VerifyDownload["Verify Download & Build"]
    VerifyDownload --> Register["Register Package\n(register)"]
    Register --> End["Success!"]
```

Sources: terminal/src/Publish.hs:87-112, terminal/src/Publish.hs:222-241, terminal/src/Publish.hs:337-382

### Key Components

#### Package Validation

Before publication, a package undergoes extensive validation:

- Has a README.md with at least 300 bytes
- Has a LICENSE file
- Has a valid summary under 80 characters
- Has at least one exposed module
- Builds successfully with no errors
- Has semantic versioning consistent with API changes

Sources: terminal/src/Publish.hs:138-158, terminal/src/Publish.hs:337-354

#### Version Bumping

The `Bump` module (`terminal/src/Bump.hs`) calculates the appropriate version bump (major, minor, or patch) based on API changes:

- MAJOR: Breaking changes to the API
- MINOR: New functionality, no breaking changes
- PATCH: Bug fixes, no API changes

The `Diff` module (`terminal/src/Diff.hs`) compares package versions to detect API changes:

Sources: terminal/src/Bump.hs:119-148, terminal/src/Diff.hs:196-236, builder/src/Deps/Bump.hs:17-37

## Development Tools

The build and package management system supports several development tools:

### REPL (Read-Eval-Print Loop)

The REPL (implemented in `Repl.hs`) provides an interactive environment for evaluating Elm expressions:

1. Maintains a state of imported modules and defined values
2. Compiles user input on-the-fly
3. Executes compiled code through a JavaScript interpreter

Sources: terminal/src/Repl.hs:83-112, terminal/src/Repl.hs:446-534

### Elm Reactor

The development server (`Develop.hs`) provides:

1. A web server for viewing Elm files and projects
2. Automatic compilation of Elm files when viewed
3. A project dashboard showing available modules

Sources: terminal/src/Develop.hs:47-56, terminal/src/Develop.hs:136-166

## Caching System

Elm uses a sophisticated caching system to speed up builds:

### Package Cache

The package cache stores downloaded packages:

```
~/.elm/0.19.1/packages/{author}/{package}/{version}/
```

This allows packages to be reused across projects and avoids repeated downloads.

Sources: builder/src/Stuff.hs:142-154, builder/src/Elm/Details.hs:431-482

### Build Cache

The build cache stores compiled modules and artifacts:

```
{project}/elm-stuff/0.19.1/
```

The build system detects which modules need recompilation based on:
1. File modification times
2. Changes to dependencies
3. Build IDs that track when modules were last compiled or changed

Sources: builder/src/Stuff.hs:38-59, builder/src/Build.hs:97-106, builder/src/Build.hs:366-417

## Conclusion

The build and package management system in Elm is designed to provide a reliable, predictable, and user-friendly development experience. By handling dependency resolution, compilation, and caching in a structured way, it ensures that Elm projects are easy to build, share, and maintain.

---

