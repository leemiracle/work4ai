<!-- source: DeepWiki mcp.deepwiki.com · repo nesrak1/UABEA · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/dotnet-desktop.yml](.github/workflows/dotnet-desktop.yml)
- [.github/workflows/dotnet-ubuntu.yml](.github/workflows/dotnet-ubuntu.yml)
- [AudioClipPlugin/AudioClipPlugin.csproj](AudioClipPlugin/AudioClipPlugin.csproj)
- [FontPlugin/FontPlugin.csproj](FontPlugin/FontPlugin.csproj)
- [UABEAvalonia.sln](UABEAvalonia.sln)

</details>



## Purpose and Scope

This guide is intended for developers who want to build, modify, or contribute to UABEA (Unity Asset Bundle Extractor Avalonia). It covers environment setup, building the application, plugin development, and contribution guidelines. For information about the overall architecture and design of UABEA, see [Architecture](#2).

## Project Structure

UABEA is a multi-project solution with a main application and several plugin projects. Understanding this structure is essential for development.

```mermaid
graph TD
    subgraph "Solution Structure"
        UABEAvalonia["UABEAvalonia<br>(Main Application)"]
        TexturePlugin["TexturePlugin<br>(Texture handling)"]
        TexturePluginPreview["TexturePluginPreview<br>(Texture preview)"]
        TexToolWrap["TexToolWrap<br>(C++ Texture libraries)"]
        TextAssetPlugin["TextAssetPlugin<br>(Text asset handling)"]
        AudioClipPlugin["AudioClipPlugin<br>(Audio clip handling)"]
        FontPlugin["FontPlugin<br>(Font handling)"]
    end

    UABEAvalonia --- TexturePlugin
    UABEAvalonia --- TexturePluginPreview
    UABEAvalonia --- TextAssetPlugin
    UABEAvalonia --- AudioClipPlugin
    UABEAvalonia --- FontPlugin
    TexturePlugin --- TexToolWrap
```

Sources: [UABEAvalonia.sln:6-18]()

## Development Environment Setup

### Prerequisites

To develop UABEA, you need the following tools:

- **Visual Studio 2022** or **Visual Studio Code**
- **.NET 6.0 SDK**
- **MSBuild** (included with Visual Studio)
- **C++ build tools** (for TexToolWrap project)

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/nesrak1/UABEA.git
   cd UABEA
   ```

2. Open the solution in Visual Studio:
   ```bash
   devenv UABEAvalonia.sln
   ```

3. Restore NuGet packages:
   - In Visual Studio: Right-click on the solution > Restore NuGet Packages
   - From command line: `dotnet restore`

## Building UABEA

UABEA can be built for different platforms, with Windows providing the most complete feature set due to native C++ components.

### Building for Windows

Build the solution with all components, including the native TexToolWrap library:

```bash
msbuild UABEAvalonia.sln /restore /p:Configuration=Release
```

This builds the full Windows version with all plugins and native texture processing capabilities.

Sources: [.github/workflows/dotnet-desktop.yml:27-28]()

### Building for Linux

Linux builds exclude the TexToolWrap project, which is Windows-specific:

```bash
dotnet sln UABEAvalonia.sln remove TexToolWrap/TexToolWrap.vcxproj
dotnet restore
dotnet build --configuration Release
```

The Linux build requires an additional step to fix the libonigwrap library path:

```bash
cp UABEAvalonia/bin/Release/net6.0/runtimes/linux/native/libonigwrap.so \
   UABEAvalonia/bin/Release/net6.0/runtimes/linux-x64/native/libonigwrap.so
```

Sources: [.github/workflows/dotnet-ubuntu.yml:24-34]()

### Build and Deployment Flow

```mermaid
flowchart TD
    subgraph "Windows Build"
        WinCheckout["Checkout repository"]
        WinSetupDotNet["Setup .NET 6.0"]
        WinSetupMSBuild["Setup MSBuild"]
        WinBuild["Build with MSBuild"]
        WinCleanup["Remove unused platforms"]
        WinArtifact["Upload Windows artifact"]
    end

    subgraph "Linux Build"
        LinCheckout["Checkout repository"]
        LinSetupDotNet["Setup .NET 6.0"]
        LinRemoveTexTool["Remove TexToolWrap project"]
        LinRestore["dotnet restore"]
        LinBuild["dotnet build"]
        LinFixOnig["Fix libonigwrap directory"]
        LinCleanup["Remove unused platforms"]
        LinArtifact["Upload Linux artifact"]
    end

    WinCheckout --> WinSetupDotNet --> WinSetupMSBuild --> WinBuild --> WinCleanup --> WinArtifact
    LinCheckout --> LinSetupDotNet --> LinRemoveTexTool --> LinRestore --> LinBuild --> LinFixOnig --> LinCleanup --> LinArtifact
```

Sources: [.github/workflows/dotnet-desktop.yml:10-37](), [.github/workflows/dotnet-ubuntu.yml:10-43]()

## Plugin Development

UABEA uses a plugin system to extend functionality. Plugins are loaded dynamically at runtime from the `plugins` directory.

### Plugin Project Structure

A typical plugin project references:
- UABEAvalonia project
- AssetsTools.NET library
- Avalonia UI framework packages

```mermaid
graph TD
    subgraph "Plugin Project Structure"
        PluginProject["Plugin Project<br>(e.g., AudioClipPlugin)"]
        UABEAReference["Reference to UABEAvalonia"]
        AssetsToolsReference["Reference to AssetsTools.NET"]
        AvaloniaPackages["Avalonia UI Packages"]
        BuildTargets["Build/Publish Targets"]
    end

    PluginProject --> UABEAReference
    PluginProject --> AssetsToolsReference
    PluginProject --> AvaloniaPackages
    PluginProject --> BuildTargets
```

### Plugin Integration

Plugins are automatically copied to the main application's `plugins` directory during build and publish operations through MSBuild targets:

```xml
<Target Name="CopyLibrariesBuild" AfterTargets="AfterBuild">
  <PropertyGroup>
    <UABEABinDir>$(SolutionDir)UABEAvalonia\$(OutputPath)</UABEABinDir>
  </PropertyGroup>
  <Copy SourceFiles="$(OutputPath)PluginName.dll" 
        DestinationFolder="$(UABEABinDir)plugins" 
        ContinueOnError="true" />
</Target>
```

Sources: [AudioClipPlugin/AudioClipPlugin.csproj:11-18](), [FontPlugin/FontPlugin.csproj:30-38]()

### Creating a New Plugin

To create a new plugin:

1. Create a new .NET 6.0 class library project
2. Add references to UABEAvalonia and AssetsTools.NET
3. Implement the `UABEAPlugin` interface
4. Add build targets to copy the plugin DLL to the main application's plugins directory
5. Create import/export options that implement the appropriate interfaces

Plugin implementation example:

```
namespace YourPluginNamespace
{
    public class YourPlugin : UABEAPlugin
    {
        public PluginInfo Init()
        {
            // Initialize plugin and return info
        }

        public List<IUABEAPluginOption> GetPluginOptions(AssetsManager am, 
                                                       AssetWorkspace workspace,
                                                       AssetsFileInstance file, 
                                                       AssetTypeValueField baseField,
                                                       List<AssetContainer> selection)
        {
            // Return list of options for this plugin
        }
    }
}
```

## Automated Builds and CI/CD

UABEA uses GitHub Actions for automated builds on Windows and Ubuntu platforms.

### GitHub Actions Workflows

Two main workflows are defined:
- `dotnet-desktop.yml` - Builds the Windows version
- `dotnet-ubuntu.yml` - Builds the Linux version

These workflows are triggered on push and pull request events to the master branch.

```mermaid
flowchart TD
    subgraph "GitHub Actions CI/CD"
        Push["Push to master or<br>Pull Request"]
        WinWorkflow["Windows Build Workflow"]
        LinuxWorkflow["Ubuntu Build Workflow"]
        WinArtifact["Windows Artifact<br>(uabea-windows)"]
        LinuxArtifact["Linux Artifact<br>(uabea-ubuntu)"]
    end

    Push --> WinWorkflow
    Push --> LinuxWorkflow
    WinWorkflow --> WinArtifact
    LinuxWorkflow --> LinuxArtifact
```

Sources: [.github/workflows/dotnet-desktop.yml:3-7](), [.github/workflows/dotnet-ubuntu.yml:3-7]()

### Nightly Builds

Nightly builds are available from the GitHub Actions artifacts and can be accessed at:
`https://nightly.link/nesrak1/UABEA/workflows/dotnet-desktop/master/uabea-windows.zip`

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-11]()

## Contributing Guidelines

### Issue Reporting

When reporting bugs:

1. **Use the latest nightly build** before reporting
2. Provide clear steps to reproduce the issue
3. Include screenshots if applicable
4. Describe expected vs. actual behavior

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-32]()

### Feature Requests

When requesting features:

1. Describe the problem your feature would solve
2. Explain your proposed solution
3. Provide context and potential use cases

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-17]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Run the build process to ensure compatibility
5. Submit a pull request to the master branch
6. Reference any related issues

### Code Style and Standards

- Use consistent naming conventions
- Add comments for complex operations
- Keep functions small and focused
- Write unit tests for new functionality when possible

## Troubleshooting Common Issues

### Build Issues

- **MSBuild errors**: Ensure you have the correct Visual Studio components installed
- **TexToolWrap build failures**: Verify C++ build tools are installed
- **Missing references**: Restore NuGet packages before building

### Runtime Issues

- **Missing plugins**: Check that plugin DLLs are correctly copied to the plugins directory
- **Platform-specific errors**: Ensure native libraries for your platform are included
- **AssetsTools.NET errors**: Verify you're using the correct version from the Libs directory

## Additional Resources

- The core architecture and functionality is documented in [Architecture](#2)
- For specific information on the plugin system, refer to [Plugin System](#5)
- Details on texture processing are available in [Texture Plugin](#5.2)

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-11](), [.github/ISSUE_TEMPLATE/feature_request.md:10-17](), [.github/workflows/dotnet-desktop.yml:3-37](), [.github/workflows/dotnet-ubuntu.yml:3-43](), [UABEAvalonia.sln:6-18](), [AudioClipPlugin/AudioClipPlugin.csproj:11-18](), [FontPlugin/FontPlugin.csproj:30-38]()

---

