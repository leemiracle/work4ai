<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Package Publishing · fetched 2026-11-19 -->

# Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-cloudflare-auth-ui.yml](.github/workflows/deploy-cloudflare-auth-ui.yml)
- [.github/workflows/deploy-cloudflare-workers-dev-server.yml](.github/workflows/deploy-cloudflare-workers-dev-server.yml)
- [.github/workflows/deploy-cloudflare-workers-preview-deploy.yml](.github/workflows/deploy-cloudflare-workers-preview-deploy.yml)
- [.github/workflows/deploy-cloudflare-workers.yml](.github/workflows/deploy-cloudflare-workers.yml)
- [.github/workflows/deploy-huggingface-spaces.yml](.github/workflows/deploy-huggingface-spaces.yml)
- [.github/workflows/release-pkg.yaml](.github/workflows/release-pkg.yaml)
- [.github/workflows/release-pocket-android.yml](.github/workflows/release-pocket-android.yml)
- [.github/workflows/release-pocket-ios.yml](.github/workflows/release-pocket-ios.yml)
- [.github/workflows/release-tamagotchi-steam.yml](.github/workflows/release-tamagotchi-steam.yml)
- [.github/workflows/release-vsix.yaml](.github/workflows/release-vsix.yaml)
- [integrations/vscode/vscode-airi/package.json](integrations/vscode/vscode-airi/package.json)
- [packages/plugin-protocol/package.json](packages/plugin-protocol/package.json)
- [packages/plugin-sdk/package.json](packages/plugin-sdk/package.json)

</details>



This document covers the automated publishing workflows for distributing AIRI packages to various registries and platforms, including the npm registry, VS Code Marketplace, mobile app stores, and web deployment channels. For desktop application releases, see [5.5.1 Desktop Release Workflow](). For web and Docker deployment, see [5.5.2 Web and Docker Deployment]().

The AIRI monorepo publishes packages and application artifacts to multiple distribution channels:
- **npm Registry**: TypeScript/JavaScript shared packages for the ecosystem [.github/workflows/release-pkg.yaml:1-47]().
- **VS Code Marketplace & Open VSX**: Editor extensions for AIRI integration [.github/workflows/release-vsix.yaml]().
- **Mobile App Stores**: iOS IPA (TestFlight) and Android APK/AAB distribution [.github/workflows/release-pocket-ios.yml:1-157](), [.github/workflows/release-pocket-android.yml:1-136]().
- **Cloudflare Workers/Pages**: Production and preview web deployments [.github/workflows/deploy-cloudflare-workers.yml:1-81](), [.github/workflows/deploy-cloudflare-workers-preview-deploy.yml:1-137](), [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61]().
- **itch.io**: Android distribution for the mobile variant [.github/workflows/release-pocket-android.yml:121-126]().

Sources: [.github/workflows/release-pkg.yaml:1-47](), [.github/workflows/release-pocket-ios.yml:1-157](), [.github/workflows/release-pocket-android.yml:1-136](), [.github/workflows/deploy-cloudflare-workers.yml:1-81](), [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61]()

---

## Publishing Architecture

The publishing architecture maps high-level release intents directly to GitHub Action workflow files and underlying package manager commands executed during CI/CD pipelines.

### Natural Language to Code Entity Space: Publishing Map

```mermaid
graph TB
    subgraph "Publishing_Registries"
        NPM["Publish to npm"]
        VSC["Publish to VS Code Marketplace"]
        HF["Deploy to HuggingFace Spaces"]
        CFW["Deploy to Cloudflare Workers"]
        CFAUTH["Deploy to Cloudflare Pages (Auth UI)"]
        IOS["Deploy to TestFlight (iOS)"]
        AND["Deploy to itch.io (Android)"]
    end

    subgraph "GitHub_Workflows"
        W_NPM[".github/workflows/release-pkg.yaml"]
        W_VSC[".github/workflows/release-vsix.yaml"]
        W_HF[".github/workflows/deploy-huggingface-spaces.yml"]
        W_CFW[".github/workflows/deploy-cloudflare-workers.yml"]
        W_CFAUTH[".github/workflows/deploy-cloudflare-auth-ui.yml"]
        W_IOS[".github/workflows/release-pocket-ios.yml"]
        W_AND[".github/workflows/release-pocket-android.yml"]
    end

    subgraph "Commands"
        C_NPM["pnpm publish -r --access public"]
        C_VSC["tsx ./scripts/publish.ts (vscode-airi)"]
        C_CFW["wrangler deploy -c wrangler.toml"]
        C_CFAUTH["wrangler pages deploy"]
        C_IOS["xcodebuild archive & upload-testflight-build"]
        C_AND["butler push (itch.io CLI)"]
    end

    NPM --> W_NPM --> C_NPM
    VSC --> W_VSC --> C_VSC
    HF --> W_HF
    CFW --> W_CFW --> C_CFW
    CFAUTH --> W_CFAUTH --> C_CFAUTH
    IOS --> W_IOS --> C_IOS
    AND --> W_AND --> C_AND
```

This map bridges the conceptual understanding of publishing targets to the concrete code workflows and commands used by the AIRI CI system.

Sources: [.github/workflows/release-pkg.yaml:1-47](), [.github/workflows/deploy-cloudflare-workers.yml:1-81](), [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61](), [.github/workflows/release-pocket-ios.yml:1-157](), [.github/workflows/release-pocket-android.yml:1-136]()

---

## npm Registry Publishing

### Overview

The AIRI monorepo releases shared packages to the public npm registry. This is automated through the GitHub Actions workflow `.github/workflows/release-pkg.yaml`, which triggers on version tag pushes matching the pattern `v*` [.github/workflows/release-pkg.yaml:4-6]().

### OIDC Trusted Publisher Strategy

Instead of storing static `NPM_TOKEN` secrets, AIRI uses the OpenID Connect (OIDC) trusted publisher mechanism integrated with GitHub Actions and the latest npm client. This approach enhances security by validating the workflow identity without secret leakage risks [.github/workflows/release-pkg.yaml:37-40]().

### Workflow Steps

1.  **Setup Node and npm**: Installs Node.js and upgrades npm to the latest version (required for OIDC support) [.github/workflows/release-pkg.yaml:26-40]().
2.  **Configure npm Registry**: Sets the npm registry URL to `https://registry.npmjs.org` for publishing [.github/workflows/release-pkg.yaml:30-35]().
3.  **Install Dependencies & Build**: Runs `pnpm install --frozen-lockfile` followed by `pnpm run build:packages` to compile all workspace packages [.github/workflows/release-pkg.yaml:42-43]().
4.  **Dry Run Publish**: Executes `pnpm publish -r --access public --no-git-checks --dry-run` to validate the publication payload [.github/workflows/release-pkg.yaml:45]().
5.  **Publish Packages**: Performs the actual publication with `pnpm publish -r --access public --no-git-checks` [.github/workflows/release-pkg.yaml:47]().

This ensures that all workspace packages are built and published together atomically.

Sources: [.github/workflows/release-pkg.yaml:15-47]()

---

## VS Code Marketplace Publishing

### Package Metadata and Config

The VS Code extension `integrations/vscode/vscode-airi` integrates AIRI capabilities within the Visual Studio Code editor. Its `package.json` specifies publisher info (`"publisher": "proj-airi"`), engine compatibility (`"vscode": "^1.116.0"`), activation events (`"onStartupFinished"`), and main entry points (`"main": "./dist/extension.cjs"`) [.github/workflows/release-vsix.yaml:1-40]().

### Publishing Script

The `integrations/vscode/vscode-airi/package.json` defines a `publish` script that executes `tsx ./scripts/publish.ts` [.github/workflows/release-vsix.yaml:36-37](). This script is responsible for packaging and publishing the extension to the Visual Studio Marketplace and Open VSX registry.

### Workflow Automation

Publishing is handled by `.github/workflows/release-vsix.yaml`, which triggers on pushes to tags matching `@proj-airi/airi-plugin-vscode@v*` or `v*` [.github/workflows/release-vsix.yaml:5-7](). The workflow performs the following steps:
1.  Checks out the repository.
2.  Sets up pnpm and Node.js.
3.  Installs dependencies and builds all packages (`pnpm run build:packages`).
4.  Builds the specific VS Code plugin packages (`pnpm run -F @proj-airi/airi-plugin-vscode build` and `pnpm run -F vscode-airi build`).
5.  Executes the `publish` script within the `integrations/vscode/vscode-airi` directory, using `VSCE_TOKEN` and `OVSX_TOKEN` secrets for authentication [.github/workflows/release-vsix.yaml:36-40]().

Sources: [.github/workflows/release-vsix.yaml:1-40](), [integrations/vscode/vscode-airi/package.json:1-81]()

---

## Mobile Publishing

### iOS (TestFlight)

The `.github/workflows/release-pocket-ios.yml` workflow automates iOS app builds and submission for TestFlight distribution:
-   **Certificate and Provisioning Setup**: The runner imports Apple distribution certificates (`APPLE_DISTRIBUTION_CERT_BASE64`) and provisioning profiles (`APPLE_PROVISIONING_PROFILE_BASE64`) into a temporary keychain to enable code signing [.github/workflows/release-pocket-ios.yml:50-82]().
-   **Build Process**: Runs `pnpm run build:packages` and builds the `stage-pocket` iOS app with Vite-based assets followed by Capacitor iOS sync (`pnpm -F @proj-airi/stage-pocket exec cap sync ios`) [.github/workflows/release-pocket-ios.yml:42-48]().
-   **Archive and Export IPA**: Uses `xcodebuild` to archive and export the `.ipa` file for distribution, reading version and build numbers from the Xcode project file (`project.pbxproj`) [.github/workflows/release-pocket-ios.yml:83-108]().
-   **Upload to TestFlight**: Utilizes the `apple-actions/upload-testflight-build` GitHub Action for TestFlight upload, requiring `APPSTORE_CONNECT_API_ISSUER_ID`, `APPSTORE_CONNECT_API_KEY_ID`, and `APPSTORE_CONNECT_API_KEY` secrets [.github/workflows/release-pocket-ios.yml:132-140]().

After build, the IPA artifact is uploaded to GitHub Releases and mirrored to GitCode [.github/workflows/release-pocket-ios.yml:118-180]().

### Android (APK and itch.io)

The `.github/workflows/release-pocket-android.yml` workflow handles Android builds:
-   **Environment Setup**: Installs necessary JDK and Android SDK components, including `build-tools;36.1.0` [.github/workflows/release-pocket-android.yml:37-53]().
-   **Keystore Injection**: Decodes and configures the Android keystore from `CAPACITOR_ANDROID_KEYSTORE_BASE64` secret for signing [.github/workflows/release-pocket-android.yml:70-71]().
-   **Build APK**: Builds the signed APK using Capacitor's Android build commands (`pnpm -F @proj-airi/stage-pocket exec cap build android`) within the `apps/stage-pocket/android` working directory [.github/workflows/release-pocket-android.yml:73-81]().
-   **Rename and Upload**: Renames the APK to include product name and version, then uploads it as an artifact to GitHub Releases [.github/workflows/release-pocket-android.yml:82-116]().
-   **itch.io Upload**: Pushes the APK binary to itch.io using the `butler` CLI, authenticated by `BUTLER_API_KEY` [.github/workflows/release-pocket-android.yml:121-126]().

Additionally, version syncing for Android (`apps/stage-pocket/android/app-version.properties`) and iOS is managed via `bump.config.ts` [bump.config.ts:8-60]().

Sources: [.github/workflows/release-pocket-ios.yml:42-180](), [.github/workflows/release-pocket-android.yml:37-136](), [bump.config.ts:1-74]()

---

## Web Deployment Workflows

### Cloudflare Workers

AIRI web applications are deployed to Cloudflare Workers automatically on pushes to the main branch:

-   **Build and Package**: Uses `pnpm run build:packages`, builds web assets from `@proj-airi/stage-web`, and incorporates documentation and UI storybook assets (`mv ./packages/stage-ui/.histoire/dist ./apps/stage-web/dist/ui`) [.github/workflows/deploy-cloudflare-workers.yml:54-106]().
-   **Deployment**: Deploys the `stage-web` build to Cloudflare Workers using the `wrangler@4` CLI, authenticated by `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` [.github/workflows/deploy-cloudflare-workers.yml:88-117]().
-   **Preview Deployment**: Pull requests trigger a preview deployment workflow (`deploy-cloudflare-workers-preview-deploy.yml`) that requires manual maintainer approval before deployment [.github/workflows/deploy-cloudflare-workers-preview-deploy.yml:11-71]().
-   **Dev Server Deployment**: A separate workflow (`deploy-cloudflare-workers-dev-server.yml`) deploys `stage-web` and `ui-server-auth` to a `server-dev` preview alias, primarily for backend development and testing [.github/workflows/deploy-cloudflare-workers-dev-server.yml:1-129]().

### Cloudflare Pages (Auth UI)

The authentication UI (`apps/ui-server-auth`) is deployed to Cloudflare Pages:
-   The `.github/workflows/deploy-cloudflare-auth-ui.yml` workflow triggers on pushes to the `main` branch or via `workflow_dispatch` [.github/workflows/deploy-cloudflare-auth-ui.yml:4-8]().
-   It builds the `ui-server-auth` application (`pnpm -F @proj-airi/ui-server-auth run build`) [.github/workflows/deploy-cloudflare-auth-ui.yml:49-51]().
-   The `cloudflare/wrangler-action@v4` then deploys the `dist` directory to Cloudflare Pages, targeting the `airi-accounts-ui` project and `main` branch [.github/workflows/deploy-cloudflare-auth-ui.yml:56-61]().

### HuggingFace Spaces

Deployment to HuggingFace Spaces occurs on tagged releases (`v*`):
-   Clones the HuggingFace Space repository (`huggingface.co/spaces/moeru-ai/airi`) into the web app's distribution directory (`apps/stage-web/dist`) using `HF_USERNAME` and `HF_TOKEN` [.github/workflows/deploy-huggingface-spaces.yml:19-24]().
-   Builds assets with environment variables (`TARGET_HUGGINGFACE_SPACE`, `VITE_APP_TARGET_HUGGINGFACE_SPACE`) targeting the HuggingFace space environment [.github/workflows/deploy-huggingface-spaces.yml:33-37]().
-   Uses Git LFS to push updates if changes are detected [.github/workflows/deploy-huggingface-spaces.yml:38-57]().

Sources: [.github/workflows/deploy-cloudflare-workers.yml:1-117](), [.github/workflows/deploy-cloudflare-workers-preview-deploy.yml:1-137](), [.github/workflows/deploy-cloudflare-workers-dev-server.yml:1-129](), [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61](), [.github/workflows/deploy-huggingface-spaces.yml:1-57]()

---

## Build Artifact Data Flow

The following diagram illustrates how source packages and apps are built and transformed into publishable artifacts for various distribution channels in the AIRI stack:

### Artifact Transformation Pipeline

```mermaid
graph LR
    subgraph "Source_Applications"
        WEB["apps/stage-web"]
        POCKET["apps/stage-pocket"]
        AUTH_UI["apps/ui-server-auth"]
    end

    subgraph "Shared_Packages"
        UI["packages/stage-ui"]
        I18N["packages/i18n"]
        DOCS["docs/"]
    end

    subgraph "Build_Process"
        B_PKG["pnpm_run_build_packages"]
        B_WEB["pnpm_stage_web_build"]
        B_DOCS["pnpm_docs_build"]
        B_UI_STORY["pnpm_stage_ui_story_build"]
        B_AUTH_UI["pnpm_ui_server_auth_build"]
        B_CAP_ANDROID["cap_build_android"]
        B_CAP_IOS_SYNC["cap_sync_ios"]
        B_XCODE_ARCHIVE["xcodebuild_archive"]
    end

    subgraph "Built_Artifacts"
        DIST_WEB["apps/stage-web/dist"]
        DIST_AUTH_UI["apps/ui-server-auth/dist"]
        DIST_APK["apps/stage-pocket/android/bundle"]
        DIST_IPA["runner.temp/output"]
    end

    UI --> B_PKG
    I18N --> B_PKG

    B_PKG --> B_WEB
    B_PKG --> B_AUTH_UI
    B_PKG --> B_CAP_ANDROID
    B_PKG --> B_CAP_IOS_SYNC

    WEB --> B_WEB
    DOCS --> B_DOCS
    UI --> B_UI_STORY
    AUTH_UI --> B_AUTH_UI

    B_WEB --> DIST_WEB
    B_DOCS --> DIST_WEB
    B_UI_STORY --> DIST_WEB
    B_AUTH_UI --> DIST_AUTH_UI

    POCKET --> B_CAP_ANDROID
    B_CAP_ANDROID --> DIST_APK

    POCKET --> B_CAP_IOS_SYNC
    B_CAP_IOS_SYNC --> B_XCODE_ARCHIVE
    B_XCODE_ARCHIVE --> DIST_IPA

    DIST_WEB --> CFW["Cloudflare Workers"]
    DIST_WEB --> HF["HuggingFace Spaces"]
    DIST_AUTH_UI --> CFAUTH["Cloudflare Pages (Auth UI)"]
    DIST_APK --> ITCH["itch.io"]
    DIST_IPA --> TF["TestFlight"]
```

This pipeline depicts how the monorepo's various apps and packages produce deployable binaries and bundles for each platform and distribution channel.

Sources: [.github/workflows/deploy-cloudflare-workers.yml:54-106](), [.github/workflows/deploy-cloudflare-auth-ui.yml:49-51](), [.github/workflows/release-pocket-android.yml:73-96](), [.github/workflows/release-pocket-ios.yml:92-117](), [.github/workflows/deploy-huggingface-spaces.yml:19-57]()

---

## Release Mirroring

To enhance regional accessibility and disaster recovery, AIRI mirrors all official GitHub releases to **GitCode**, a mirror repository host.

-   The mirroring is implemented via the script `.github/scripts/publish-gitcode-release.sh`.
-   This script is triggered in post-release steps of mobile release workflows to automatically upload built artifacts to GitCode [.github/workflows/release-pocket-ios.yml:173-180](), [.github/workflows/release-pocket-android.yml:127-136]().

Sources: [.github/workflows/release-pocket-ios.yml:173-180](), [.github/workflows/release-pocket-android.yml:127-136]()

---

# Summary

AIRI's package publishing infrastructure provides a comprehensive, cross-platform multi-channel system integrated with GitHub Actions workflows to build, package, and distribute:
-   Internal packages to npm using OIDC authentication.
-   VS Code extensions via marketplace publishing.
-   iOS and Android mobile apps via automated build, code signing, and upload pipelines.
-   Web frontends via Cloudflare Workers and HuggingFace Spaces.
-   Additional channels like itch.io for Android and GitCode mirrors.

Sources: [.github/workflows/release-pkg.yaml:1-47](), [.github/workflows/release-pocket-ios.yml:1-157](), [.github/workflows/release-pocket-android.yml:1-136](), [.github/workflows/deploy-cloudflare-workers.yml:1-117]()

---

**End of 5.5.3 Package Publishing**

---

