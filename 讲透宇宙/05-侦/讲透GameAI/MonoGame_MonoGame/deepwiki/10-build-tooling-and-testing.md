<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 10 Build, Tooling and Testing · fetched 2026-11-12 -->

# Build, Tooling and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- build/Build.csproj
- build/BuildContext.cs
- build/BuildToolsTasks/BuildContentPipelineTask.cs
- build/BuildToolsTasks/BuildMGCBEditorTask.cs
- build/DeployTasks/DeployNuGetsToGitHubTask.cs
- build/DeployTasks/DeployNuGetsToNuGetOrgTask.cs
- build/DeployTasks/DownloadArtifactsTask.cs
- build/DeployTasks/RepackForDeployTask.cs
- build/DeployTasks/UploadArtifactsTask.cs
- build/Program.cs

</details>



This section covers the automation infrastructure that powers MonoGame's continuous integration, build orchestration, project templating, packaging, and testing suites. MonoGame relies on a cross-platform GitHub Actions pipeline combined with a Cake Frosting build system (`build/Build.csproj`) to compile frameworks, native binaries, content tools, and publish artifacts across Windows, macOS, and Linux.

For detailed information on the specific child topics, refer to:
- [Build System and CI/CD](#10.1) — Continuous integration workflows and Cake Frosting task automation.
- [Project Templates and NuGet Packages](#10.2) — Visual Studio extensions, .NET templates, and NuGet packaging definitions.
- [Test Suites](#10.3) — NUnit tests, tool verification, and visual regression test runners.

---

## 10.1. Build System and CI/CD

MonoGame uses GitHub Actions (`.github/workflows/main.yml`) as its primary CI orchestrator [.github/workflows/main.yml:1-10]. The workflow executes matrix builds across multiple host operating systems (`windows-2022`, `macos-26`, `ubuntu-24.04`, and `ubuntu-22.04-arm`) [.github/workflows/main.yml:17-31]. It installs necessary prerequisites such as the .NET SDK, Android workloads, Xcode, Java, Vulkan SDK, Wine (for cross-compiling HLSL shaders on non-Windows platforms), and platform-specific audio/graphics development headers [.github/workflows/main.yml:57-148].

Build tasks are orchestrated via **Cake Frosting**, a .NET-based build system written in C# located in the `build/` directory (`build/Build.csproj`) [build/Build.csproj:1-42]. The `BuildContext` class (`build/BuildContext.cs`) establishes configuration options, output paths, and MSBuild/dotnet settings for targets such as frameworks, extensions, and tools [build/BuildContext.cs:22-114]. Specialized tasks handle building native runtime dependencies, the Content Pipeline (`BuildContentPipelineTask.cs`), the MGCB Editor (`BuildMGCBEditorTask.cs`), artifact uploading (`UploadArtifactsTask.cs`), and NuGet deployment (`DeployNuGetsToNuGetOrgTask.cs`) [build/BuildToolsTasks/BuildContentPipelineTask.cs:5-7, build/BuildToolsTasks/BuildMGCBEditorTask.cs:5-7, build/DeployTasks/UploadArtifactsTask.cs:6-7, build/DeployTasks/DeployNuGetsToNuGetOrgTask.cs:4-6].

```mermaid
title "CI/CD and Cake Frosting Architecture"
graph TD
    GH["GitHub Actions Workflow (.github/workflows/main.yml)"] -->|Runs| BuildProj["Cake Frosting Build (build/Build.csproj)"]
    BuildProj --> Ctx["BuildContext (build/BuildContext.cs)"]
    Ctx --> Task1["BuildContentPipelineTask (build/BuildToolsTasks/BuildContentPipelineTask.cs)"]
    Ctx --> Task2["BuildMGCBEditorTask (build/BuildToolsTasks/BuildMGCBEditorTask.cs)"]
    Ctx --> Task3["UploadArtifactsTask (build/DeployTasks/UploadArtifactsTask.cs)"]
    Task3 --> Art["Artifact Storage / NuGet Packages"]
```

Sources: [.github/workflows/main.yml:1-185](), [build/BuildContext.cs:1-182](), [build/Build.csproj:1-42](), [build/BuildToolsTasks/BuildContentPipelineTask.cs:1-36](), [build/BuildToolsTasks/BuildMGCBEditorTask.cs:1-35](), [build/DeployTasks/UploadArtifactsTask.cs:1-116]()

For details, see [Build System and CI/CD](#10.1).

---

## 10.2. Project Templates and NuGet Packages

MonoGame provides developer tooling via project templates and pre-built NuGet packages. Templates are structured to support both the `dotnet new` command-line workflow and Visual Studio extension templates (`Templates/MonoGame.Templates.VSExtension`), allowing developers to bootstrap cross-platform games quickly.

Package definitions under `src/NuGetPackages/` and development helper tools such as `src/MonoGame.Framework.DevTools/MonoGame.Framework.DevTools.csproj` package the framework assemblies, pipeline tools, and native binaries into cohesive NuGet distributions [build/BuildContext.cs:167]. These packages are automatically packed and published during the CI release phase by Cake Frosting tasks like `RepackForDeployTask.cs` [build/DeployTasks/RepackForDeployTask.cs:4-29].

```mermaid
title "Project Templates and NuGet Packaging"
graph LR
    Templates["Templates (Templates/ / dotnet new)"] --> VSExt["Visual Studio Extension"]
    Templates --> DotNetTpl["DotNet CLI Templates"]
    Source["Source Code & Framework Assemblies"] --> Pkg["NuGet Packages (src/NuGetPackages/)"]
    Pkg --> DevTools["MonoGame.Framework.DevTools (src/MonoGame.Framework.DevTools/MonoGame.Framework.DevTools.csproj)"]
```

Sources: [build/BuildContext.cs:1-182](), [build/DeployTasks/RepackForDeployTask.cs:1-29]()

For details, see [Project Templates and NuGet Packages](#10.2).

---

## 10.3. Test Suites

The repository contains extensive testing infrastructure to validate framework APIs, content tool functions, and rendering backends. Unit tests utilize the **NUnit** framework and cover core math, input, content serialization, and audio systems.

Tool-specific tests, such as those located in `Tools/MonoGame.Tools.Tests/`, verify content building behaviors and tool integrations [.github/workflows/main.yml:177]. Additionally, interactive test runners and visual/reference-image tests validate output across various graphics backends (WindowsDX, DesktopGL, DesktopVK) [.github/workflows/main.yml:176-182].

```mermaid
title "Testing Infrastructure Overview"
graph TD
    CI["CI Pipeline"] --> ToolTests["Tools Tests (Tools/MonoGame.Tools.Tests/)"]
    CI --> FrameworkTests["Framework NUnit Test Suites"]
    CI --> BackendRunners["Backend Interactive Test Runners (WindowsDX, DesktopGL, DesktopVK)"]
    BackendRunners --> VisualTests["Visual & Reference-Image Regression Checks"]
```

Sources: [.github/workflows/main.yml:1-185]()

For details, see [Test Suites](#10.3).

---

