<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 5 UI Customization and Patching · fetched 2026-11-13 -->

# UI Customization and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch)
- [scripts/install-brand-assets.mjs](scripts/install-brand-assets.mjs)
- [test/branding-patch.test.ts](test/branding-patch.test.ts)

</details>



DSH Desktop uses a reproducible patching workflow to customize the upstream `@deepseek-ai/dsh` packages. Instead of maintaining a long-lived fork of the Harness monorepo, the project applies surgical modifications to `node_modules` during the installation phase. This ensures that the desktop shell remains compatible with the official DeepSeek Harness while providing a native-first user experience.

### Patching Workflow

The project utilizes `patch-package` to manage UI changes. These patches are stored in the `patches/` directory and are automatically reapplied during `npm install` [README.md:89-90]().

1.  **Modification**: Changes are made directly to the source code within `node_modules`.
2.  **Capture**: The `patch-package` tool generates a `.patch` file representing the diff.
3.  **Persistence**: The `.patch` files are committed to the repository [README.md:142]().
4.  **Application**: The `postinstall` script ensures these changes are present before the build starts [README.md:89-90]().

### Core Customization Areas

The patching system targets three primary functional areas to transform the Harness web experience into a desktop product:

#### 1. Branding and Sidebar
Customizes the visual identity of the application. This includes replacing the standard Harness logo with the **DSH Desktop** brand, adjusting sidebar widths for macOS "traffic light" window controls, and injecting a native-style drag region [test/branding-patch.test.ts:7-24]().
*   For details, see [Branding and Sidebar Patches](#5.1).

#### 2. Model Provider and Onboarding
Overrides the default provider configuration to support third-party models (e.g., SiliconFlow, DeepSeek API) and introduces a desktop-specific onboarding dialog for first-run users [README.md:23-25]().
*   For details, see [Model Provider and Onboarding Patches](#5.2).

#### 3. Native Integration and Presets
Enables desktop-specific features such as the native directory picker, local path link handling for deliverables, and a secure import flow for `.dshpreset` files with trust warnings [README.md:65-66]().
*   For details, see [Preset Transfer, Local Path Links, and Directory Picker Patches](#5.3).

### System Architecture: Patch Injection

The following diagram illustrates how patches and brand assets are injected into the upstream dependency tree during the setup process.

**Patch and Asset Pipeline**
```mermaid
graph TD
    subgraph "Local Workspace"
        [patches_dir] --> |"patch-package"| [node_modules]
        [build_assets] --> |"install-brand-assets.mjs"| [frontend_dist]
    end

    subgraph "Target Packages (@deepseek-ai)"
        [node_modules] --- [@dsh-client-ui-sidebar]
        [node_modules] --- [@dsh-client-ui-layout]
        [node_modules] --- [@dsh-web-frontend]
    end

    [frontend_dist] --- [@dsh-web-frontend]

    style [patches_dir] stroke-dasharray: 5 5
    style [build_assets] stroke-dasharray: 5 5
```
**Sources:** [README.md:140-146](), [scripts/install-brand-assets.mjs:1-18]()

### Branding Asset Pipeline

In addition to code patches, the `scripts/install-brand-assets.mjs` script handles the physical replacement of static assets (favicons, logos) within the `@deepseek-ai/dsh-web-frontend` distribution folder [scripts/install-brand-assets.mjs:9-20](). This ensures that the `index.html` and `manifest.webmanifest` correctly reference the DSH Desktop icons [scripts/install-brand-assets.mjs:35-55]().

**Branding Entity Mapping**
| Feature | Code Entity / Constant | File Source |
| :--- | :--- | :--- |
| Sidebar Width | `COLLAPSED_SIDEBAR_WIDTH` | [@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:9]() |
| Logo Components | `DshDesktopLogo`, `DshDesktopBrand` | [@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch:32-33]() |
| Drag Region | `dsh-desktop-drag-region` | [test/branding-patch.test.ts:19]() |
| Theme Sync | `data-ds-dark-theme` | [test/branding-patch.test.ts:12]() |
| Asset Script | `install-brand-assets.mjs` | [scripts/install-brand-assets.mjs:1-5]() |

**Sources:** [test/branding-patch.test.ts:32-49](), [scripts/install-brand-assets.mjs:1-61](), [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch:9-18]()

---

