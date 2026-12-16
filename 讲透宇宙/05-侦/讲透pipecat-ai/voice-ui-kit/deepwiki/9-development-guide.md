<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 9 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [package.json](package.json)

</details>



This guide provides instructions for setting up a development environment, contributing to the voice-ui-kit codebase, and understanding the development workflow. It covers monorepo setup, workspace management, build processes, and code organization conventions.

For information about the monorepo structure and how packages are organized, see [Monorepo Structure](#1.1). For deployment and publishing processes, see [Build & Deploy](#8).

---

## Development Environment Setup

### Prerequisites

The voice-ui-kit requires the following tools:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Node.js | 18.0+ | JavaScript runtime |
| pnpm | 8.0+ | Package manager |
| Git | 2.0+ | Version control |

### Initial Installation

Clone the repository and install all workspace dependencies:

```bash
git clone https://github.com/pipecat-ai/voice-ui-kit.git
cd voice-ui-kit
pnpm install
```

The `pnpm install` command installs dependencies for all workspaces defined in [package.json:6-10](). The monorepo includes:
- Core library (`package/`)
- Documentation site (`docs/`)
- Example applications (`examples/*`)

After installation, build the core library before running examples or documentation:

```bash
pnpm build
```

This executes the build script defined in [package.json:27](), which runs the Vite build process for `@pipecat-ai/voice-ui-kit`.

**Sources**: [package.json:1-31](), [README.md:46-51]()

---

## Monorepo Workspace Structure

The repository uses pnpm workspaces for managing multiple packages. Understanding the workspace structure is essential for development.

### Workspace Architecture

```mermaid
graph TB
    Root["Root Workspace<br/>package.json"]
    
    subgraph "Core Package"
        CorePkg["package/<br/>@pipecat-ai/voice-ui-kit"]
        CoreSrc["package/src/<br/>Source Code"]
        CoreDist["package/dist/<br/>Build Output"]
    end
    
    subgraph "Documentation"
        DocsPkg["docs/<br/>@pipecat-ai/voice-ui-kit-docs"]
        DocsPages["docs/app/<br/>Next.js Pages"]
    end
    
    subgraph "Example Applications"
        Ex01["examples/01-console/<br/>ConsoleTemplate"]
        Ex02["examples/02-components/<br/>Component Composition"]
        Ex03["examples/03-tailwind/<br/>Tailwind Styling"]
        Ex04["examples/04-vite/<br/>Vite Integration"]
        Ex05["examples/05-themes/<br/>Custom Themes"]
    end
    
    Root -->|"workspace:*"| CorePkg
    Root -->|"workspace:*"| DocsPkg
    Root -->|"workspace:*"| Ex01
    Root -->|"workspace:*"| Ex02
    Root -->|"workspace:*"| Ex03
    Root -->|"workspace:*"| Ex04
    Root -->|"workspace:*"| Ex05
    
    CorePkg --> CoreSrc
    CorePkg --> CoreDist
    
    Ex01 -.->|imports| CoreDist
    Ex02 -.->|imports| CoreDist
    Ex03 -.->|imports| CoreDist
    Ex04 -.->|imports| CoreDist
    Ex05 -.->|imports| CoreDist
    DocsPkg -.->|imports| CoreDist
```

The workspace configuration in [package.json:6-10]() defines three workspace categories. Each example and the documentation site reference the core package via `workspace:*` dependency protocol, enabling local development without publishing to npm.

**Sources**: [package.json:1-31](), [README.md:1-20]()

---

## Development Workflow

### Running Development Servers

The monorepo provides multiple development entry points:

#### Core Package Development (Storybook)

```bash
pnpm dev
```

This command, defined in [package.json:28](), starts the Storybook development server for the core package. Storybook provides an isolated environment for developing and testing individual components.

#### Documentation Site

```bash
pnpm dev:docs
```

Runs the Next.js documentation site defined in [package.json:29](). The documentation site includes live examples and API documentation.

#### Example Applications

Navigate to any example directory and run its development server:

```bash
cd examples/01-console
pnpm dev
```

Each example has its own development script defined in its `package.json`. The examples demonstrate different integration patterns:

| Example | Framework | Purpose | Port |
|---------|-----------|---------|------|
| 01-console | Next.js 15 | ConsoleTemplate usage | 3000 |
| 02-components | Next.js 15 | Component composition | 3000 |
| 03-tailwind | Next.js 15 | Tailwind customization | 3000 |
| 04-vite | Vite 7 | Vite integration | 5173 |
| 05-themes | Vite 7 | Custom theming | 5173 |

**Sources**: [package.json:26-30](), [examples/01-console/README.md:14-31](), [examples/04-vite/README.md:14-29]()

### Building the Core Package

Before running examples or documentation, build the core package:

```bash
pnpm build
```

This compiles TypeScript, bundles JavaScript modules, and processes CSS. The build process is documented in detail in [Build Configuration](#8.1).

The build outputs multiple distribution formats:
- ESM modules (`dist/index.js`)
- CommonJS modules (`dist/index.cjs`)
- WebGL modules (`dist/webgl.js`)
- CSS files (`dist/*.css`)
- TypeScript declarations (`dist/*.d.ts`)

**Sources**: [package.json:27](), [README.md:48-51]()

---

## Code Organization

### Directory Structure

The core package follows a consistent directory structure:

```mermaid
graph TB
    Package["package/"]
    Src["src/"]
    Components["src/components/"]
    Hooks["src/hooks/"]
    Stores["src/stores/"]
    Lib["src/lib/"]
    Styles["src/styles/"]
    
    Templates["components/templates/"]
    Elements["components/elements/"]
    UI["components/ui/"]
    Visualizers["components/visualizers/"]
    
    Package --> Src
    Src --> Components
    Src --> Hooks
    Src --> Stores
    Src --> Lib
    Src --> Styles
    
    Components --> Templates
    Components --> Elements
    Components --> UI
    Components --> Visualizers
    
    Templates -.->|"ConsoleTemplate<br/>WidgetTemplate"| TemplateFiles["*.tsx files"]
    Elements -.->|"UserAudioControl<br/>Conversation<br/>TextInput"| ElementFiles["*.tsx files"]
    UI -.->|"Button<br/>Card<br/>Badge"| UIFiles["*.tsx files"]
    Visualizers -.->|"VoiceVisualizer<br/>PlasmaVisualizer"| VisualizerFiles["*.tsx files"]
```

### Component Organization Conventions

Components are organized into four categories:

| Directory | Purpose | Examples |
|-----------|---------|----------|
| `components/templates/` | Complete, pre-configured UIs | `ConsoleTemplate`, `WidgetTemplate` |
| `components/elements/` | Connected UI components | `UserAudioControl`, `Conversation`, `TextInput` |
| `components/ui/` | Primitive UI components | `Button`, `Card`, `Badge`, `Dialog` |
| `components/visualizers/` | Audio visualization components | `VoiceVisualizer`, `PlasmaVisualizer` |

### Component Naming Conventions

The codebase follows these naming patterns:

**Connected Components**: Components that integrate with `PipecatClientProvider` use the base name (e.g., `UserAudioControl`).

**Headless Components**: Framework-agnostic variants that accept state as props append "Component" to the name (e.g., `UserAudioComponent`).

**UI Primitives**: Base UI components use semantic names without prefixes (e.g., `Button`, `Card`).

**Type Exports**: Component props interfaces follow the pattern `[ComponentName]Props` (e.g., `UserAudioControlProps`).

**Sources**: High-level architectural understanding from Diagram 2 and Diagram 4

---

## Working with Workspaces

### Adding Dependencies

#### Root-Level Dependencies

Shared dependencies used across multiple workspaces are installed at the root:

```bash
pnpm add -w <package-name>
```

The `-w` flag installs to the workspace root. Common shared dependencies in [package.json:11-18]() include `react`, `react-dom`, and `tailwindcss`.

#### Workspace-Specific Dependencies

To add a dependency to a specific workspace:

```bash
pnpm add <package-name> --filter @pipecat-ai/voice-ui-kit
```

Or navigate to the workspace directory and install:

```bash
cd package
pnpm add <package-name>
```

#### Cross-Workspace References

Examples and documentation reference the core package using the `workspace:*` protocol. This automatically resolves to the local package during development:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*"
  }
}
```

**Sources**: [package.json:1-31]()

### Workspace Commands

Execute commands for specific workspaces using the `--filter` flag:

```bash
# Build only the core package
pnpm --filter=@pipecat-ai/voice-ui-kit build

# Run dev server for documentation
pnpm --filter=@pipecat-ai/voice-ui-kit-docs dev

# Install dependencies for all workspaces
pnpm install
```

**Sources**: [package.json:27-29]()

---

## Development Best Practices

### Component Development Workflow

When creating a new component:

1. **Create Component File**: Add the component in the appropriate directory (`components/templates/`, `components/elements/`, etc.)

2. **Export from Index**: Add the component export to the package's main index file to make it available to consumers

3. **Create Connected and Headless Variants**: For components that integrate with Pipecat, provide both connected (using hooks) and headless (props-based) variants

4. **Add TypeScript Types**: Export prop types as `[ComponentName]Props` interfaces

5. **Style with Tailwind**: Use Tailwind classes with the `cn()` utility for conditional styling

6. **Test in Storybook**: Run `pnpm dev` to test the component in isolation

7. **Test in Example**: Create or update an example application to demonstrate real-world usage

### CSS and Styling Workflow

The styling system uses Tailwind CSS 4 with CSS variables. When working with styles:

1. **Use CSS Variables**: Define theme-specific values in `src/styles/themes/` using CSS custom properties

2. **Leverage Tailwind Utilities**: Apply Tailwind classes directly in components

3. **Scope Styles When Needed**: For embedded widgets, use scoped CSS variants to avoid conflicts

4. **Test Both Themes**: Verify components work correctly in light and dark themes

For detailed styling architecture, see [CSS Architecture](#6.2) and [Tailwind Integration](#6.3).

**Sources**: High-level architectural understanding from Diagram 2

---

## Testing Strategy

### Manual Testing Approach

The voice-ui-kit currently relies on manual testing through Storybook and example applications. The testing workflow includes:

1. **Component-Level Testing**: Use Storybook to verify component behavior in isolation
2. **Integration Testing**: Run example applications to test component integration
3. **Cross-Browser Testing**: Verify WebRTC functionality across Chrome, Firefox, and Safari
4. **Device Testing**: Test responsive layouts on desktop, tablet, and mobile viewports

### Running Tests

```bash
# Launch Storybook for component testing
pnpm dev

# Run example applications for integration testing
cd examples/01-console
pnpm dev
```

### Example Application Testing Matrix

Each example serves as a test case for different integration patterns:

| Example | Tests | Key Components |
|---------|-------|----------------|
| 01-console | Template integration, Next.js routing | `ConsoleTemplate`, `ThemeProvider` |
| 02-components | Direct client usage, component composition | `PipecatClient`, individual components |
| 03-tailwind | Tailwind customization, styling | Custom CSS, Tailwind utilities |
| 04-vite | Vite build, non-Next.js integration | Vite configuration, ESM imports |
| 05-themes | Custom theming, CSS variables | `ThemeProvider`, custom theme files |

**Sources**: [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

## Build System Integration

### Local Development Build Flow

```mermaid
graph LR
    SourceEdit["Edit Source<br/>src/**/*.tsx"]
    BuildTrigger["Run pnpm build"]
    TypeScriptCompile["TypeScript<br/>Compilation"]
    ViteBuild["Vite Build<br/>Bundle Modules"]
    TailwindProcess["Tailwind CSS<br/>Process Styles"]
    OutputGenerate["Generate dist/"]
    
    ExampleImport["Example Imports<br/>workspace:*"]
    ExampleRun["Run Example<br/>pnpm dev"]
    
    SourceEdit --> BuildTrigger
    BuildTrigger --> TypeScriptCompile
    BuildTrigger --> ViteBuild
    BuildTrigger --> TailwindProcess
    
    TypeScriptCompile --> OutputGenerate
    ViteBuild --> OutputGenerate
    TailwindProcess --> OutputGenerate
    
    OutputGenerate --> ExampleImport
    ExampleImport --> ExampleRun
```

The build system requires rebuilding the core package after source changes before they're reflected in examples:

```bash
# 1. Make changes to package/src/
# 2. Rebuild the package
pnpm build

# 3. Changes are now available to examples
cd examples/01-console
pnpm dev
```

### Watch Mode

For rapid development, use watch mode in the core package:

```bash
cd package
pnpm dev
```

This runs the build in watch mode, automatically rebuilding when source files change.

For detailed build configuration, see [Build Configuration](#8.1).

**Sources**: [package.json:27-28](), [README.md:46-51]()

---

## Contributing Workflow

### Git Workflow

The repository follows a standard Git workflow:

1. **Fork and Clone**: Fork the repository and clone your fork locally
2. **Create Feature Branch**: Create a branch for your changes
3. **Make Changes**: Implement features or fixes in the appropriate workspace
4. **Build and Test**: Run `pnpm build` and test changes in example applications
5. **Commit Changes**: Write clear, descriptive commit messages
6. **Submit Pull Request**: Open a PR against the main branch

### Commit Message Conventions

Follow conventional commit format:

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, no logic changes)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

### Pull Request Guidelines

Pull requests should:
- Include a clear description of changes
- Reference any related issues
- Update documentation if adding new features
- Test changes in relevant example applications
- Ensure the build passes (`pnpm build`)

**Sources**: Common Git workflow conventions

---

## Troubleshooting Common Issues

### Build Failures

**Issue**: TypeScript compilation errors after updating dependencies

**Solution**: Clear build cache and rebuild:
```bash
rm -rf package/dist
pnpm build
```

### Workspace Link Issues

**Issue**: Examples not finding the core package

**Solution**: Reinstall workspace dependencies:
```bash
pnpm install
pnpm build
```

### Example Application Errors

**Issue**: Example fails to start after package changes

**Solution**: Rebuild the core package:
```bash
pnpm --filter=@pipecat-ai/voice-ui-kit build
cd examples/01-console
pnpm dev
```

### CSS Not Loading

**Issue**: Styles not appearing in examples

**Solution**: Ensure CSS is imported in the application:
```typescript
import '@pipecat-ai/voice-ui-kit/styles';
```

And verify the build includes CSS outputs in `package/dist/*.css`.

**Sources**: Common development troubleshooting patterns

---

## Development Tools and Extensions

### Recommended IDE Setup

**Visual Studio Code** with the following extensions:
- ESLint - Code linting
- Prettier - Code formatting
- Tailwind CSS IntelliSense - Tailwind class autocomplete
- TypeScript Vue Plugin (Volar) - Enhanced TypeScript support

### Configuration Files

The repository includes configuration for:
- **TypeScript**: `tsconfig.json` in each workspace
- **ESLint**: Linting configuration
- **Prettier**: Code formatting rules
- **Tailwind**: `tailwind.config.ts` for custom configuration

**Sources**: Standard development tooling

---

## Summary

This development guide covers the essential workflows for contributing to voice-ui-kit:

- **Setup**: Install dependencies with `pnpm install` and build with `pnpm build`
- **Development**: Use `pnpm dev` for Storybook, `pnpm dev:docs` for documentation, or navigate to examples for application testing
- **Workspaces**: Use `--filter` flags to target specific packages, leverage `workspace:*` for cross-workspace references
- **Code Organization**: Follow the established directory structure with templates, elements, UI primitives, and visualizers
- **Testing**: Manually test components in Storybook and example applications
- **Building**: Rebuild the core package after changes before testing in examples

For information about publishing and deployment, see [Build & Deploy](#8). For architecture details, see [Architecture](#3).

**Sources**: [package.json:1-31](), [README.md:1-167](), all example READMEs