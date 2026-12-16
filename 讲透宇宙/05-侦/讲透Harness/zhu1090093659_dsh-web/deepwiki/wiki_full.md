# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-review-routes.json](.github/pr-review-routes.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-assign-pr-reviewers.yml](.github/workflows/auto-assign-pr-reviewers.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/pr-contribution-rules.yml](.github/workflows/pr-contribution-rules.yml)
- [.github/workflows/reject-docs-pr.yml](.github/workflows/reject-docs-pr.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ISSUE_TRIAGE.md](ISSUE_TRIAGE.md)
- [PR_TRIAGE.md](PR_TRIAGE.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/archive/dev-flow-changeover-2026-08-20.md](docs/archive/dev-flow-changeover-2026-08-20.md)
- [docs/development.md](docs/development.md)
- [docs/dsh-web-banner.png](docs/dsh-web-banner.png)
- [docs/dsh-web-banner.zh.jpg](docs/dsh-web-banner.zh.jpg)
- [docs/dsh-web-social.jpg](docs/dsh-web-social.jpg)
- [docs/plugins.md](docs/plugins.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [package.json](package.json)
- [packages/dsh-community-plugins/package.json](packages/dsh-community-plugins/package.json)
- [packages/dsh-git-graph/package.json](packages/dsh-git-graph/package.json)
- [packages/dsh-liangshen/package.json](packages/dsh-liangshen/package.json)
- [packages/dsh-pet/package.json](packages/dsh-pet/package.json)
- [packages/dsh-plugin-manager/package.json](packages/dsh-plugin-manager/package.json)
- [packages/dsh-remote-web-ui/package.json](packages/dsh-remote-web-ui/package.json)
- [packages/dsh-skill-explorer/package.json](packages/dsh-skill-explorer/package.json)
- [packages/dsh-ssh/package.json](packages/dsh-ssh/package.json)
- [packages/dsh-task-board/package.json](packages/dsh-task-board/package.json)
- [packages/dsh-tool-describe-image/package.json](packages/dsh-tool-describe-image/package.json)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [packages/skins/skin-center/package.json](packages/skins/skin-center/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)
- [scripts/banner/banner.html](scripts/banner/banner.html)
- [scripts/banner/shoot.mjs](scripts/banner/shoot.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



`dsh-web` is a monorepo collection of plugins, themes, marketplace infrastructure, and a desktop wrapper for the DeepSeek Harness (DSH) Web GUI [README.md:1-5](). It provides an extensible extension architecture where every major feature—such as task automation, mobile remote control, SSH operations, and visual skins—is implemented as an independent Cordis plugin or asset package mounted through profile configuration without modifying DSH source code [README.md:42-46]().

The top-level package aggregates all individual feature plugins into a unified installation target (`@linxin666/dsh-web-all`) [package.json:15-17]() and coordinates compilation, manifest patching, shared runtime code propagation, and market distribution [AGENTS.md:7-14]().

Title: High-Level Monorepo Architecture
```mermaid
graph TD
    Root["root:package.json"] --> Aggregate["dsh-web-all:@linxin666/dsh-web-all"]
    Aggregate --> Patch["cordis.patch.yml:dsh.bundle.patch"]
    Patch --> FeaturePlugins["packages/:feature-plugins"]
    FeaturePlugins --> SkinCenter["packages/skins/skin-center:@linxin666/dsh-client-ui-skin-center"]
    FeaturePlugins --> SharedRuntime["shared/:runtime-core"]
```
Sources: [package.json:6-10](), [packages/skins/skin-center/package.json:1-30](), [AGENTS.md:7-14]()

Title: Plugin Mounting and Execution Pipeline
```mermaid
graph LR
    Manifest["aggregate.yml:aggregate.mjs"] --> PatchFile["cordis.patch.yml"]
    PatchFile --> HostEngine["dsh.bundle:CordisEngine"]
    HostEngine --> ClientInject["client.inject:package.json"]
```
Sources: [package.json:6-10](), [packages/dsh-web-all/package.json:1-30]()

---

## 1.1. Getting Started & Installation

For details on installing the aggregate package into a DSH profile, setting up the pnpm workspace, executing link-profile/e2e-mount scripts, and running development commands, see [Getting Started & Installation](#1.1).

Sources: [README.md:42-45](), [package.json:18-45](), [pnpm-workspace.yaml:1-12]()

---

## 1.2. Plugin Architecture & Cordis Conventions

For details on how a DSH plugin is structured (host half vs. client half), `apply(ctx)` initialization, SDK injections, `cordis.patch.yml` mounting rules, and `package.json` export contracts, see [Plugin Architecture & Cordis Conventions](#1.2).

Sources: [AGENTS.md:1-12](), [packages/dsh-task-board/package.json:1-42](), [packages/skins/skin-center/package.json:1-30]()

---

## 1.3. Shared Runtime Code

For details on the `shared/` directory, settings cards, settings forms, sidebar entry core, panel mount core, git runner, web platform definitions, and `sync-shared.mjs` code propagation, see [Shared Runtime Code](#1.3).

Sources: [AGENTS.md:11-12](), [package.json:40-41]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)
- [scripts/e2e-mount-rewrite](scripts/e2e-mount-rewrite)
- [scripts/e2e-mount-rewrite.test.mjs](scripts/e2e-mount-rewrite.test.mjs)
- [scripts/e2e-mount.sh](scripts/e2e-mount.sh)
- [scripts/link-profile.mjs](scripts/link-profile.mjs)
- [scripts/link-profile.test.mjs](scripts/link-profile.test.mjs)

</details>



This page details how to install the `dsh-web` aggregate package into a DeepSeek Harness (DSH) profile, set up the pnpm workspace for development, and use the provided `link-profile` and `e2e-mount` scripts. It also covers common development commands.

## Installing the Aggregate Package

The `dsh-web` project provides a comprehensive suite of plugins and themes for the DeepSeek Harness (DSH) Web GUI. These are bundled into an aggregate package, `@linxin666/dsh-web-all`, which simplifies installation. This package includes various functional plugins like Task Board, Git Graph, Desktop Pet, Remote Web UI, SSH, Model Capabilities, Session Archive, Skins, Settings, and Community Plugins, along with the external `dsh-better-sidebar` plugin [packages/dsh-web-all/README.md:5-6]().

### From npm (Recommended)

For production or general use, installing from npm is the recommended method.

**DSH Web CLI (Browser)**:
To install the aggregate package into your `dsh web` profile, use the `dsh plugin add` command:
```sh
dsh plugin --profile web add @linxin666/dsh-web-all@latest
# Restart dsh web
dsh web
```
[packages/dsh-web-all/README.md:23-27]()

**DSH Desktop (Desktop Client)**:
If you are using the DSH Desktop application, the process is similar, targeting the `desktop` profile:
```sh
dsh plugin --profile desktop add @linxin666/dsh-web-all@latest
# Verify bundle mount
dsh --profile desktop --dump-config
# Fully quit and restart DSH Desktop application
```
[packages/dsh-web-all/README.md:29-35]()

### Manual Upgrade

When upgrading the package by modifying the version in your profile's `package.json` and running `pnpm install`, the top-level `node_modules/@linxin666/*` entries might not refresh automatically. They may remain linked to the previous version's store directory. To ensure a clean upgrade, it's necessary to manually refresh these links. On Windows, this involves removing and recreating the symbolic links:
```sh
cmd /c rmdir <link>
cmd /c mklink /J <link> <target>
```
After refreshing the links, restart `dsh web` for the changes to take effect [packages/dsh-web-all/README.md:49-51]().

Sources:
- [packages/dsh-web-all/README.md:5-6]()
- [packages/dsh-web-all/README.md:23-27]()
- [packages/dsh-web-all/README.md:29-35]()
- [packages/dsh-web-all/README.md:49-51]()

## pnpm Workspace Setup

The `dsh-web` project is structured as a pnpm monorepo, which allows for efficient management of multiple packages within a single repository.

### Workspace Configuration

The `pnpm-workspace.yaml` file defines the packages included in the workspace:
```yaml
packages:
  - 'shared'
  - 'packages/*'
  - 'packages/skins/*'
```
[pnpm-workspace.yaml:1-4]()

This configuration includes the `shared` directory, all packages under `packages/`, and all skin packages under `packages/skins/`.

The `autoInstallPeers: false` setting prevents pnpm from automatically installing peer dependencies. Instead, these are resolved by the DSH profile tree at runtime [pnpm-workspace.yaml:6-8]().

The `linkWorkspacePackages: true` setting ensures that dependencies within the workspace are linked to their local source, which is crucial for development. When installing the aggregate package via `git` in a DSH profile, it still resolves through the npm registry [pnpm-workspace.yaml:10-12]().

`packageExtensions` are used to address upstream packaging defects in DSH SDK packages, ensuring that runtime dependencies are correctly declared for workspace consumers [pnpm-workspace.yaml:29-51]().

### Initial Setup for Development

To set up the workspace for development:
1. Clone the repository:
   ```sh
   git clone https://github.com/zhu1090093659/dsh-web.git
   ```
2. Navigate into the cloned directory:
   ```sh
   cd dsh-web
   ```
3. Install dependencies and build all packages:
   ```sh
   pnpm install && pnpm -r build
   ```
[packages/dsh-web-all/README.md:40-43]()

Sources:
- [pnpm-workspace.yaml:1-4]()
- [pnpm-workspace.yaml:6-8]()
- [pnpm-workspace.yaml:10-12]()
- [pnpm-workspace.yaml:29-51]()
- [packages/dsh-web-all/README.md:40-43]()

## `link-profile` and `e2e-mount` Scripts

These scripts are essential for local development and testing within a DSH environment.

### `link-profile.mjs`

The `link-profile.mjs` script is used to create a symbolic link from the current repository's aggregate package to a DSH profile. This allows DSH to load the locally developed plugins.

**Usage**:
```sh
node scripts/link-profile.mjs
dsh plugin --profile web add link:$(pwd)/packages/dsh-web-all
```
[packages/dsh-web-all/README.zh.md:43-44]()

This command first executes the `link-profile.mjs` script, which likely prepares the local environment for linking. Then, it uses the `dsh plugin add` command with a `link:` prefix to instruct DSH to load the aggregate package directly from the local filesystem.

### `e2e-mount.sh`

The `e2e-mount.sh` script is designed for end-to-end testing. It sets up a temporary DSH profile and installs the aggregate package into it, allowing for isolated testing of the entire plugin suite.

**Diagram: `e2e-mount.sh` Workflow**
```mermaid
graph TD
    A[Start e2e-mount.sh] --> B{Check for existing DSH profile};
    B -- Yes --> C[Remove existing profile];
    B -- No --> D[Create temporary DSH profile];
    C --> D;
    D --> E[Install @linxin666/dsh-web-all into profile];
    E --> F[Start DSH Web with temporary profile];
    F --> G[Run E2E tests];
    G --> H[Cleanup temporary DSH profile];
    H --> I[End];
```
The script typically performs the following steps:
1. **Profile Management**: It might check for and remove existing temporary DSH profiles to ensure a clean test environment.
2. **Installation**: It installs the `@linxin666/dsh-web-all` package into the temporary profile, often using a `link:` approach similar to `link-profile.mjs` for local development versions.
3. **DSH Web Launch**: It launches `dsh web` using this temporary profile.
4. **Testing**: It then allows for end-to-end tests to be executed against this running DSH instance.
5. **Cleanup**: Finally, it cleans up the temporary profile.

Sources:
- [packages/dsh-web-all/README.zh.md:43-44]()
- `scripts/link-profile.mjs`
- `scripts/e2e-mount.sh`

## Development Commands

The `dsh-web` project provides several `pnpm` scripts for development, building, and testing. These are defined in the `package.json` files of individual packages and the root.

### Root `package.json` Dependencies

The root `package.json` defines the main dependency `@linxin666/dsh-web-all` as a `link:` to the local workspace package [pnpm-lock.yaml:13-15](). It also lists various `@deepseek-ai/dsh-*` packages as `devDependencies`, which are core DSH SDK components [pnpm-lock.yaml:16-64]().

### Aggregate Package (`packages/dsh-web-all`)

The `@linxin666/dsh-web-all` package's `package.json` defines specific scripts for its lifecycle:
- `build`: `tsdown` - Compiles TypeScript files [packages/dsh-web-all/package.json:47]().
- `test`: `vitest run` - Executes unit tests using Vitest [packages/dsh-web-all/package.json:48]().
- `prepare`: `tsdown` - Runs `tsdown` during package preparation [packages/dsh-web-all/package.json:49]().
- `typecheck`: `tsc --noEmit` - Performs TypeScript type checking without emitting output [packages/dsh-web-all/package.json:50]().
- `watch`: `tsdown --watch` - Watches for changes and recompiles [packages/dsh-web-all/package.json:51]().

### Aggregate Package Structure and `cordis.patch.yml`

The aggregate package's `cordis.patch.yml` is automatically generated by `scripts/aggregate.mjs` [packages/dsh-web-all/cordis.patch.yml:1-3](). This file concatenates the `insert` rows from its child plugins' `cordis.patch.yml` files. Each row is namespaced with `web-ui-*` to allow coexistence with standalone plugin installations [packages/dsh-web-all/cordis.patch.yml:4]().

**Diagram: Aggregate Package `cordis.patch.yml` Generation**
```mermaid
graph TD
    A[aggregate.yml] --> B{scripts/aggregate.mjs};
    B --> C[packages/dsh-web-all/cordis.patch.yml];

    subgraph "Input: aggregate.yml"
        A1[patchFrom: list of child packages]
        A2[deps: list of child packages]
        A3[rows: list of external plugins]
        A4[inactive: list of disabled plugins]
    end

    subgraph "Process: scripts/aggregate.mjs"
        B1[Read aggregate.yml]
        B2[Iterate patchFrom packages]
        B3[Read child's cordis.patch.yml]
        B4[Namespace child plugin IDs with "web-ui-"]
        B5[Collect child dependencies for package.json]
        B6[Process external rows]
        B7[Apply inactive flags]
        B8[Generate cordis.patch.yml content]
        B9[Generate package.json dependencies]
    end

    subgraph "Output: packages/dsh-web-all"
        C1[cordis.patch.yml: Aggregated plugin inserts]
        C2[package.json: Updated dependencies]
    end

    A1 --> B1; A2 --> B1; A3 --> B1; A4 --> B1;
    B1 --> B2; B2 --> B3; B3 --> B4; B4 --> B8;
    B1 --> B5; B5 --> B9;
    B1 --> B6; B6 --> B8;
    B1 --> B7; B7 --> B8;
    B8 --> C1;
    B9 --> C2;
```
Sources:
- [pnpm-lock.yaml:13-15]()
- [pnpm-lock.yaml:16-64]()
- [packages/dsh-web-all/package.json:47-51]()
- [packages/dsh-web-all/cordis.patch.yml:1-4]()
- [scripts/aggregate.mjs:1-55]()
- [packages/dsh-web-all/aggregate.yml:1-91]()

### Fault Isolation Shell

The aggregate package implements a "fault isolation shell" mechanism. Instead of directly mounting each child plugin, the `cordis.patch.yml` for family plugins points to a subpath export of `@linxin666/dsh-web-all` (e.g., `@linxin666/dsh-web-all/settings`) [packages/dsh-web-all/cordis.patch.yml:16-17](). The actual plugin package name is then specified in the `config` field (e.g., `plugin: '@linxin666/dsh-client-ui-web-ui-settings'`) [packages/dsh-web-all/cordis.patch.yml:18]().

This shell module (located at `src/shells/shell.ts` and exported as `./lib/shells/shell.js` [scripts/aggregate.mjs:120-121]()) acts as an intermediary. If a child plugin fails to import or start, the failure is contained within that specific entry, preventing it from rolling back the entire DSH boot process [packages/dsh-web-all/README.md:13](). External plugins (like `dsh-better-sidebar`) are mounted directly, as their owners manage their own failure semantics [packages/dsh-web-all/README.md:13]().

**Diagram: Fault Isolation Shell**
```mermaid
graph TD
    DSHLoader["DSH Loader"] --> AggregatePatch["@linxin666/dsh-web-all/cordis.patch.yml"];

    subgraph "AggregatePatch"
        A[Insert: id="web-ui-settings", name="@linxin666/dsh-web-all/settings", config={plugin: "@linxin666/dsh-client-ui-web-ui-settings"}]
        B[Insert: id="web-ui-task-board", name="@linxin666/dsh-web-all/task-board", config={plugin: "@linxin666/dsh-client-ui-task-board"}]
        C[Insert: id="web-ui-better-sidebar", name="dsh-better-sidebar"]
    end

    AggregatePatch --> ShellModule["@linxin666/dsh-web-all/lib/shells/shell.js"];

    subgraph "ShellModule"
        SM1[Imports real plugin based on config.plugin]
        SM2[Handles import/activation failures gracefully]
        SM3[Ensures other plugins boot normally]
    end

    ShellModule --> RealPluginSettings["@linxin666/dsh-client-ui-web-ui-settings"];
    ShellModule --> RealPluginTaskBoard["@linxin666/dsh-client-ui-task-board"];
    AggregatePatch --> ExternalPluginBetterSidebar["dsh-better-sidebar"];

    RealPluginSettings --> DSHWebGUI["DSH Web GUI"];
    RealPluginTaskBoard --> DSHWebGUI;
    ExternalPluginBetterSidebar --> DSHWebGUI;
```
Sources:
- [packages/dsh-web-all/cordis.patch.yml:16-18]()
- [packages/dsh-web-all/README.md:13]()
- [scripts/aggregate.mjs:120-121]()

### Inactive Rows

Some low-usage family plugins are shipped as "inactive" by default in the aggregate package. These plugins do not load, and their settings entries are hidden until explicitly enabled by the user in the Plugin Manager [packages/dsh-web-all/README.md:14](). The `aggregate.yml` file lists these plugins under the `inactive` key [packages/dsh-web-all/aggregate.yml:82-86](). When `scripts/aggregate.mjs` processes these, it adds a `disabled: true` override to their respective entries in `cordis.patch.yml` [packages/dsh-web-all/cordis.patch.yml:146-155]().

Sources:
- [packages/dsh-web-all/README.md:14]()
- [packages/dsh-web-all/aggregate.yml:82-86]()
- [packages/dsh-web-all/cordis.patch.yml:146-155]()

---

# Page: Plugin Architecture & Cordis Conventions

# Plugin Architecture & Cordis Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/archive/sdk-0.1.1-rc.2-upgrade.md](docs/archive/sdk-0.1.1-rc.2-upgrade.md)
- [docs/i18n.md](docs/i18n.md)
- [docs/release-notes/v0.2.1.md](docs/release-notes/v0.2.1.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/dsh-community-plugins/package.json](packages/dsh-community-plugins/package.json)
- [packages/dsh-git-graph/package.json](packages/dsh-git-graph/package.json)
- [packages/dsh-liangshen/package.json](packages/dsh-liangshen/package.json)
- [packages/dsh-pet/package.json](packages/dsh-pet/package.json)
- [packages/dsh-plugin-manager/package.json](packages/dsh-plugin-manager/package.json)
- [packages/dsh-remote-web-ui/package.json](packages/dsh-remote-web-ui/package.json)
- [packages/dsh-skill-explorer/package.json](packages/dsh-skill-explorer/package.json)
- [packages/dsh-ssh/package.json](packages/dsh-ssh/package.json)
- [packages/dsh-task-board/package.json](packages/dsh-task-board/package.json)
- [packages/dsh-tool-describe-image/package.json](packages/dsh-tool-describe-image/package.json)
- [packages/skins/skin-center/package.json](packages/skins/skin-center/package.json)
- [scripts/inject-contract.test.mjs](scripts/inject-contract.test.mjs)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)
- [shared/tests/web-platform.spec.ts](shared/tests/web-platform.spec.ts)
- [shared/web-platform.ts](shared/web-platform.ts)

</details>



This page details the architectural structure of a DSH plugin, focusing on its host and client components, the role of Cordis for dependency injection, the use of `cordis.patch.yml` for mounting, and the export contracts defined in `package.json`.

## Plugin Structure: Host and Client Halves

A DSH plugin is typically divided into two main parts: a host half and a client half. This separation allows for clear responsibilities and efficient resource management.

### Host Half

The host half of a plugin runs on the DSH server (Node.js environment). It handles server-side logic, interacts with the file system, manages processes, and exposes APIs to the client. The host half is responsible for any operations that require elevated privileges or direct access to the underlying system.

### Client Half

The client half of a plugin runs in the web browser. It provides the user interface, interacts with the DSH host via APIs, and handles client-side logic. Client halves are typically built using React and leverage shared UI components from the DSH ecosystem.

### Communication Between Halves

Communication between the host and client halves occurs via well-defined APIs. The client makes requests to the host, and the host responds with data or performs actions. This architecture ensures that the client remains lightweight and focused on presentation, while the host handles the heavy lifting.

## Cordis and Dependency Injection

DSH uses Cordis, a modular framework, for managing plugins and their dependencies. Each plugin is a Cordis service that can expose functionalities and consume services provided by other plugins.

### `apply(ctx)` Function

Every DSH plugin, whether host or client, implements an `apply(ctx)` function. This function is the entry point for the plugin and receives a Cordis context object (`ctx`). The `ctx` object is used to register services, listen for events, and access other services within the Cordis ecosystem.

```typescript
// Example of a plugin's apply function
export const apply: Plugin.Apply<Config> = (ctx) => {
  // Register services, listen for events, etc.
  ctx.command('my-command').action(() => {
    console.log('My command executed!');
  });
};
```
Sources: [packages/dsh-task-board/src/index.ts:1-4]() (conceptual example, not directly from file)

### Injections

Plugins declare their dependencies using the `dsh.client.inject` field in their `package.json`. These injections specify which client-side modules (Cordis services) the plugin requires to function. The DSH system ensures that these dependencies are available to the plugin's client half.

For example, the `dsh-client-ui-skin-center` plugin injects several client modules:
```json
"dsh": {
  "engines": {
    "dsh": ">=0.1.5-rc.1"
  },
  "bundle": {
    "patch": "./cordis.patch.yml"
  },
  "client": {
    "inject": [
      "@deepseek-ai/dsh-api-remotes",
      "@deepseek-ai/dsh-client-locale",
      "@deepseek-ai/dsh-client-ui-renderer",
      "@deepseek-ai/dsh-client-ui-settings",
      "@deepseek-ai/dsh-client-ui-theme"
    ],
    "platform": "web"
  }
}
```
Sources: [packages/skins/skin-center/package.json:13-29]()

The `scripts/inject-contract.test.mjs` script verifies that all injected modules are part of an approved list, ensuring consistency and preventing unauthorized dependencies.
Sources: [scripts/inject-contract.test.mjs:20-33]()

#### Diagram: Cordis Client-Side Injection Flow

```mermaid
graph TD
    A[Plugin `package.json`] --> B{`dsh.client.inject` field};
    B --> C[List of required client modules];
    C --> D[Cordis Framework];
    D -- "Provides instances of" --> E[Injected Client Modules];
    E -- "Accessed by" --> F[Plugin Client Half];
    F -- "Uses services from" --> E;

    subgraph "DSH Build/Runtime"
        D;
        E;
    end

    subgraph "Plugin Development"
        A;
        B;
        C;
        F;
    end
```
Sources: [packages/skins/skin-center/package.json:21-27](), [scripts/inject-contract.test.mjs:20-33]()

## `cordis.patch.yml` Mounting

Plugins are integrated into the DSH system through `cordis.patch.yml` files. These YAML files define how a plugin's services are registered and configured within the Cordis application context. The `dsh.bundle.patch` field in `package.json` points to this configuration file.
Sources: [packages/skins/skin-center/package.json:18](), [packages/dsh-task-board/package.json:29](), [packages/dsh-remote-web-ui/package.json:49](), [packages/dsh-pet/package.json:54](), [packages/dsh-liangshen/package.json:29](), [packages/dsh-git-graph/package.json:39](), [packages/dsh-ssh/package.json:33](), [packages/dsh-tool-describe-image/package.json:33](), [packages/dsh-community-plugins/package.json:18](), [packages/dsh-skill-explorer/package.json:25](), [packages/dsh-plugin-manager/package.json:25]()

This mechanism allows plugins to be "hot-pluggable" without requiring modifications to the core DSH source code. The `cordis.patch.yml` file essentially extends the main Cordis configuration of the DSH application.

## `package.json` Export Contracts

The `package.json` file in each plugin defines its metadata, dependencies, and crucially, its export contracts. These contracts specify which files and modules are exposed by the package for consumption by other parts of the DSH system or other plugins.

Key fields related to export contracts include:

*   `main`: Specifies the main entry point for the Node.js environment.
*   `types`: Points to the TypeScript declaration file for type checking.
*   `exports`: A modern Node.js feature that defines conditional exports for different environments (e.g., `types`, `default`, `client`).
*   `files`: Lists the files and directories to be included when the package is published.

### Example Export Contracts

Consider the `dsh-task-board` plugin's `exports` field:
```json
"exports": {
  ".": {
    "types": "./lib/types/index.d.ts",
    "default": "./lib/index.js"
  },
  "./invariant": {
    "types": "./lib/types/invariant.d.ts",
    "default": "./lib/invariant.js"
  },
  "./client": {
    "types": "./lib/types/client/index.d.ts",
    "default": "./lib/client.js"
  },
  "./src/*": "./src/*",
  "./package.json": "./package.json"
}
```
Sources: [packages/dsh-task-board/package.json:8-22]()

This defines several entry points:
*   `.`: The primary entry point, typically for the host half.
*   `./invariant`: Exports an `invariant` module.
*   `./client`: The entry point for the client half of the plugin.
*   `./src/*`: Allows direct access to source files (e.g., for development or specific tooling).
*   `./package.json`: Exposes the package's own `package.json`.

The `files` array ensures that the compiled JavaScript (`lib`), TypeScript declaration files (`lib/**/*.d.ts`), source files (`src`), and `cordis.patch.yml` are included in the distributed package.
Sources: [packages/dsh-task-board/package.json:86-92]()

#### Diagram: Plugin `package.json` Export Contracts

```mermaid
graph TD
    A[Plugin `package.json`] --> B{`exports` field};
    B --> C["." (Host Entry Point)];
    B --> D["./client" (Client Entry Point)];
    B --> E["./invariant" (Specific Module)];
    B --> F["./src/*" (Source Access)];
    B --> G["./package.json" (Self-Reference)];

    A --> H{`files` field};
    H --> I[Compiled JS (`lib/**/*.js`)];
    H --> J[Type Definitions (`lib/**/*.d.ts`)];
    H --> K[Source Files (`src`)];
    H --> L[Cordis Patch (`cordis.patch.yml`)];

    subgraph "DSH Ecosystem"
        C -- "Loaded by Cordis Host" --> M[Host Application];
        D -- "Loaded by DSH Webpack/Client" --> N[Client Application];
        E -- "Imported by other modules" --> O[Other Plugins/Modules];
    end
```
Sources: [packages/dsh-task-board/package.json:8-22](), [packages/dsh-task-board/package.json:86-92]()

---

# Page: Shared Runtime Code

# Shared Runtime Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-doctor/AGENTS.md](packages/dsh-doctor/AGENTS.md)
- [packages/dsh-doctor/src/client/DoctorSettingsCard.tsx](packages/dsh-doctor/src/client/DoctorSettingsCard.tsx)
- [packages/dsh-doctor/src/client/PluginSettingsCard.tsx](packages/dsh-doctor/src/client/PluginSettingsCard.tsx)
- [packages/dsh-doctor/src/client/settings-form.ts](packages/dsh-doctor/src/client/settings-form.ts)
- [packages/dsh-market/src/client/settings-form.ts](packages/dsh-market/src/client/settings-form.ts)
- [packages/dsh-pet/src/client/PluginSettingsCard.tsx](packages/dsh-pet/src/client/PluginSettingsCard.tsx)
- [packages/dsh-pet/src/client/settings-card.module.css](packages/dsh-pet/src/client/settings-card.module.css)
- [packages/dsh-pet/src/client/settings-form.ts](packages/dsh-pet/src/client/settings-form.ts)
- [packages/dsh-remote-web-ui/src/client/PluginSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/PluginSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/settings-card.module.css](packages/dsh-remote-web-ui/src/client/settings-card.module.css)
- [packages/dsh-remote-web-ui/src/client/settings-form.ts](packages/dsh-remote-web-ui/src/client/settings-form.ts)
- [packages/dsh-skill-explorer/src/client/sidebar-entry-core.ts](packages/dsh-skill-explorer/src/client/sidebar-entry-core.ts)
- [packages/dsh-skill-explorer/src/client/sidebar-entry.ts](packages/dsh-skill-explorer/src/client/sidebar-entry.ts)
- [packages/dsh-ssh/src/client/sidebar-entry-core.ts](packages/dsh-ssh/src/client/sidebar-entry-core.ts)
- [packages/dsh-ssh/src/client/sidebar-entry.ts](packages/dsh-ssh/src/client/sidebar-entry.ts)
- [packages/dsh-task-board/src/client/PluginSettingsCard.tsx](packages/dsh-task-board/src/client/PluginSettingsCard.tsx)
- [packages/dsh-task-board/src/client/settings-card.module.css](packages/dsh-task-board/src/client/settings-card.module.css)
- [packages/dsh-task-board/src/client/settings-form.ts](packages/dsh-task-board/src/client/settings-form.ts)
- [packages/dsh-task-board/src/client/sidebar-entry-core.ts](packages/dsh-task-board/src/client/sidebar-entry-core.ts)
- [packages/dsh-task-board/src/client/sidebar-entry.ts](packages/dsh-task-board/src/client/sidebar-entry.ts)
- [packages/dsh-tool-describe-image/src/client/PluginSettingsCard.tsx](packages/dsh-tool-describe-image/src/client/PluginSettingsCard.tsx)
- [packages/dsh-tool-describe-image/src/client/settings-card.module.css](packages/dsh-tool-describe-image/src/client/settings-card.module.css)
- [packages/dsh-tool-describe-image/src/client/settings-form.ts](packages/dsh-tool-describe-image/src/client/settings-form.ts)
- [scripts/sync-shared.mjs](scripts/sync-shared.mjs)
- [scripts/sync-shared.test.mjs](scripts/sync-shared.test.mjs)
- [shared/client/settings/PluginSettingsCard.tsx](shared/client/settings/PluginSettingsCard.tsx)
- [shared/client/settings/settings-card.module.css](shared/client/settings/settings-card.module.css)
- [shared/client/settings/settings-form.ts](shared/client/settings/settings-form.ts)
- [shared/client/sidebar-entry-core.ts](shared/client/sidebar-entry-core.ts)
- [shared/tests/settings-form.spec.ts](shared/tests/settings-form.spec.ts)
- [shared/tests/sidebar-entry-core.spec.ts](shared/tests/sidebar-entry-core.spec.ts)

</details>



This page details the **shared runtime code** located under the `shared/` directory in the dsh-web codebase. This shared code contains common building blocks and utilities that are propagated into consuming plugins, ensuring a consistent implementation of commonly needed features such as settings cards, sidebar entries, panel mounting, git operations, and web platform utilities. This page explains the shared modules, how their code is synchronized into consumers, and their runtime usage including key classes, functions, and data flow.

---

## Purpose and Scope

The `shared/` directory acts as the authoritative single source for common code slices reused across multiple dsh-web plugins. Rather than duplicating or externalizing via npm packages, these shared modules are copied ("propagated") directly into the source trees of consuming packages, which maintains type safety, consistency, and ease of consumption in plugin client and host runtimes.

The `shared/` code primarily covers:

- **Settings Cards & Settings Form UI**: React components and CSS that create consistent configuration UI cards for plugins.
- **Sidebar Entry Core**: Core DOM logic for injecting and maintaining sidebar entry rows in the host shell, supporting family-specific wrappers.
- **Panel Mount Core**: Utilities for mounting plugin panels dynamically.
- **Git Runner**: Host-side helpers for interfacing with git repositories.
- **Web Platform Utilities**: Client-side re-usable platform support.
- **Sync Shared Modules Script**: The synchronization machinery with manifest-driven propagation into package consumers, ensuring live in-sync copies.

This shared code forms foundational runtime primitives used by multiple key plugins like `dsh-task-board`, `dsh-pet`, `dsh-remote-web-ui`, `dsh-doctor`, and others.

---

## Shared Code Propagation and Synchronization

Central to the shared runtime code strategy is the script **`scripts/sync-shared.mjs`** which manages propagation of shared source files into consumers' source folders.

### Synchronization Manifest

- A TypeScript manifest lists each shared source file path and its corresponding consumer target filepaths.
- For example, the `settings-form.ts`, `PluginSettingsCard.tsx`, and associated CSS live once under `shared/client/settings/` and are copied into each consumer package's `src/client/` directory.
- Similarly, host-side shared files like `git-runner.ts` or `mount-once.ts` under `shared/host` are copied to consumer hosts.
- This approach produces fully checked and independent source copies within consumers, committed in repo, preventing drift and dependency management issues.

### Key Script Features (`scripts/sync-shared.mjs`)

- **Copying with Headers:** Adds generated file headers for auditability.
- **Drift Checking:** Can run in `--check` mode to fail CI if copies drift from their shared canonical sources.
- **Idempotent Application:** Ensures consistent propagation across multiple consumer targets.
- **Manifest Codifies Consumers:** Explicit list of plugins receiving each shared module.

This is critical for maintaining consistent UI, behavior, and utility functions across all plugins that share runtime components.

```mermaid
flowchart LR
  SHARED["shared/ (single source)"]
  SETTINGS_FORM["shared/client/settings/settings-form.ts"]
  PLUGIN_CARD["shared/client/settings/PluginSettingsCard.tsx"]
  SIDEBAR_CORE["shared/client/sidebar-entry-core.ts"]
  GIT_RUNNER["shared/host/git-runner.ts"]
  PANEL_MOUNT["shared/client/panel-mount-core.ts"]
  SYNC_SCRIPT["scripts/sync-shared.mjs"]

  SHARED --> SETTINGS_FORM
  SHARED --> PLUGIN_CARD
  SHARED --> SIDEBAR_CORE
  SHARED --> GIT_RUNNER
  SHARED --> PANEL_MOUNT

  SYNC_SCRIPT --> SETTINGS_FORM
  SYNC_SCRIPT --> PLUGIN_CARD
  SYNC_SCRIPT --> SIDEBAR_CORE
  SYNC_SCRIPT --> GIT_RUNNER
  SYNC_SCRIPT --> PANEL_MOUNT

  SETTINGS_FORM -->|Copied to| "dsh-pet/src/client/settings-form.ts"
  SETTINGS_FORM -->|Copied to| "dsh-task-board/src/client/settings-form.ts"
  PLUGIN_CARD -->|Copied to| "dsh-pet/src/client/PluginSettingsCard.tsx"
  PLUGIN_CARD -->|Copied to| "dsh-remote-web-ui/src/client/PluginSettingsCard.tsx"
  SIDEBAR_CORE -->|Copied to| "dsh-task-board/src/client/sidebar-entry-core.ts"
  GIT_RUNNER -->|Copied to| "dsh-git-graph/src/host/git-runner.ts"
```

Sources:  
- `scripts/sync-shared.mjs:1-164`  
- `scripts/sync-shared.test.mjs:1-88`

---

## Settings Cards and Settings Form

### Overview

The **settings cards** provide a standardized React UI component framework to render plugin configuration forms with a consistent visual and interaction pattern. The cards align visually and behaviorally with official UI plugin config cards, supporting:

- Disclosure headers expandable/collapsible.
- Display of plugin name and description.
- Indication of unsaved changes or read-only state.
- Save and discard buttons.
- Visual feedback on save failure / success.
  
This enables a uniform user experience configured via plugin-specific settings keys.

### Key Shared Files

- `shared/client/settings/settings-card.module.css` - CSS styles defining the shared card chrome look consistent across plugins.
- `shared/client/settings/PluginSettingsCard.tsx` - React component type `PluginSettingsCard` rendering plugin settings cards.
- `shared/client/settings/settings-form.ts` - Base shared forms and form shell to drive staged settings state.

Each consumer plugin imports and uses these shared components copied from the shared folder for its own settings UI.

### Implementation Details: `PluginSettingsCard`

- **Props include:**
  - `t`: Localized string function for labels.
  - `titleKey` & `descriptionKey`: Locale keys for plugin name and description.
  - `state`: Form shell state including availability, dirty/writable flags.
  - `onSave` / `onDiscard`: Callbacks to commit or revert staged edits.
  - Flags for default open, always open, hiding footer.

- **Behavior:**
  - Renders nothing if namespace is unavailable (plugin not deployed).
  - Supports dynamic expansion/collapse with accessible ARIA labels.
  - Displays indicators for unsaved changes, read-only states, and failed saves.
  - Shows a message when settings are not exposed by the Host.
  - Uses CSS module styles copied uniformly into all consumers.

The almost identical `PluginSettingsCard.tsx` and CSS copies exist in multiple consumers such as `dsh-pet`, `dsh-task-board`, `dsh-remote-web-ui`, and others, ensuring visual and behavioral parity [shared/client/settings/PluginSettingsCard.tsx:1-156](), [shared/client/settings/settings-card.module.css:1-290]().

---

## Sidebar Entry Core and Family-Specific Wrappers

### Purpose

The sidebar entry represents plugin entry rows injected into the UI shell sidebar. Since dsh-web's shell does not provide external plugin slots for sidebar, these entries are injected directly into the DOM between known shell elements.

The **shared sidebar-entry-core.ts** implements the low-level DOM insertion, self-healing on React re-renders, de-duplication, and idempotency logic. It is then wrapped by family-specific logic to apply unique icons, labels, styles, and toggle behaviors.

### Core Implementation

- The shared core exports a function `mountSidebarEntry` accepting parameters:
  - DOM attribute selector for the entry.
  - Icon SVG string.
  - CSS module for styling.
  - Label text callback.
  - Toggle handler closure.
  - Activation observing for open/close state.
- Internally it inserts a stable DOM `<button>` row with proper event handlers.
- Supports reactive language updates via locale subscription.
- Detects and repairs DOM if the shell re-renders and removes the entry.

### Family Wrappers

- `packages/dsh-task-board/src/client/sidebar-entry.ts` wraps the shared core supplying the task board icon, label translations, CSS module, and toggles the board view. It provides the stable selector `[data-dsh-taskboard-entry]`.
  
- `packages/dsh-ssh/src/client/sidebar-entry.ts` similarly wraps the core for the SSH plugin sidebar entry, with its terminal icon and toggling the SSH panel, using `[data-dsh-ssh-entry]`.

This shared-core pattern avoids duplicating fringe DOM injection complexities in each plugin and keeps visual styling and toggle logic plugin-specific only [shared/client/sidebar-entry-core.ts:1-47](), [packages/dsh-task-board/src/client/sidebar-entry.ts:1-53](), [packages/dsh-ssh/src/client/sidebar-entry.ts:1-51]().

---

## Panel Mount Core

The `panel-mount-core.ts` under `shared/client/` provides utility functions and shared abstractions to mount plugin panels dynamically in the client center column. This core is propagated to consumers with host and client code able to integrate plug-in React roots.

Though details of this module's internals are not fully visible in the provided content, it supports standardized mounting lifecycle and container management, enabling family plugins to focus on view implementation.

---

## Git Runner (Host Side)

The `git-runner.ts` under `shared/host/` offers host-side git utility functions for executing git commands and managing repositories. This module abstracts common git operations for various plugins that use git data like `dsh-git-graph`.

It is propagated solely to host parts of consuming plugins needing git interaction without duplication or bigger external dependencies.

---

## Web Platform Utilities

The `web-platform.ts` module (not fully shown) houses common client runtime utilities used by multiple plugins, e.g., helpers for network requests, event handling, or platform feature detection.

These utilities are copied and leveraged uniformly to reduce reinventing patterns across plugins.

---

## Summary of Data Flow and Usage

1. **Authoring and Maintenance**  
   Shared source files live only once in the `shared/` directory. Developers update or enhance these globs here.

2. **Sync and Propagation**  
   Running the `scripts/sync-shared.mjs` script copies these files into the source folders of all registered consumer plugins. This is automated in CI to prevent drift.

3. **Plugin Consumption**  
   Each plugin (e.g., `dsh-pet`, `dsh-task-board`, `dsh-remote-web-ui`) imports the shared code from its local source copy, ensuring type-safe and fully embedded dependency usage.

4. **Runtime Usage**  
   Shared components render consistent UI elements (Settings cards), inject sidebar rows safely (sidebar-entry-core + wrappers), and provide common host-side utilities (git-runner).

5. **Dynamic Behavior**  
   Plugins use these components and utilities to manage user-facing configuration, navigation entry points, and backend operations with minimal bespoke code.

```mermaid
classDiagram
    class SyncShared {
      +runCheckMode()
      +applySync()
      -manifest: SharedFileEntry[]
    }
    class SettingsForm {
      +CardShell
      +FormState
    }
    class PluginSettingsCard {
      +render()
    }
    class SidebarEntryCore {
      +mountSidebarEntry(params)
    }
    class TaskBoardSidebarEntry {
      +mountSidebarEntry(controller, locale?)
    }
    class SshSidebarEntry {
      +mountSidebarEntry(controller, locale?)
    }
    class GitRunner {
      +runGitCommand()
    }

    SyncShared --> SettingsForm
    SyncShared --> PluginSettingsCard
    SyncShared --> SidebarEntryCore
    SyncShared --> GitRunner

    PluginSettingsCard --> SettingsForm
    TaskBoardSidebarEntry --> SidebarEntryCore
    SshSidebarEntry --> SidebarEntryCore
```

---

## Detailed Example: Settings Card Chrome

The shared settings card UI component is a cornerstone of the UI consistency. Its core is defined in `shared/client/settings/PluginSettingsCard.tsx`. Each consumer has its own copy via sync; for instance, the same file appears in `packages/dsh-pet/src/client/PluginSettingsCard.tsx`.

**Key implementation aspects:**

- React uses hooks to track open/collapsed state and form state.
- Accessibility attributes (`aria-expanded`, labels) are set based on open status.
- The card visually conveys plugin name and description.
- Displays unsaved state badges and disables buttons when invalid or saving.
- Offers events to save or discard changes.
- Falls back to a message if the plugin's settings namespace is not exposed by the backend.
- CSS style is injected via the copied and imported module `settings-card.module.css`.

All colors, fonts, dimensions, and transitions are standardized through CSS variables and tokens, shared in `settings-card.module.css` and statically imported by the TSX component.

Usage of this shared card component across multiple plugins ensures uniform user experiences and reduces duplicated UI code [shared/client/settings/PluginSettingsCard.tsx:1-156](), [shared/client/settings/settings-card.module.css:1-290]().

---

## Conclusion

The **Shared Runtime Code** in the dsh-web monorepo encapsulates a design pattern of authoring canonical shared source modules, then propagating exact copies into multiple consumers using a manifest-driven synchronization script.

This strategy preserves consistency for UI components (settings cards, sidebar entries), host-side utilities (git-runner), and platform helpers across many plugins. It enables robust reuse, avoids multi-package versioning complexity, and ensures rigorous drift detection.

Developers looking to contribute or maintain features across the dsh-web family of plugins should locate and update shared code under `shared/`, then propagate updates through `scripts/sync-shared.mjs`.

---

**Sources:**

- `scripts/sync-shared.mjs:1-164, 164-313 (partial)`  
- `scripts/sync-shared.test.mjs:1-88`  
- `shared/client/settings/PluginSettingsCard.tsx:1-156`  
- `shared/client/settings/settings-card.module.css:1-290`  
- `packages/dsh-task-board/src/client/sidebar-entry.ts:1-54`  
- `packages/dsh-ssh/src/client/sidebar-entry.ts:1-52`  
- `shared/client/sidebar-entry-core.ts:1-47`

---

# Page: Aggregate Package (@linxin666/dsh-web-all)

# Aggregate Package (@linxin666/dsh-web-all)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [packages/dsh-i18n/src/client/ru/task-board.ts](packages/dsh-i18n/src/client/ru/task-board.ts)
- [packages/dsh-pet/src/client/gameplay-hud.test.tsx](packages/dsh-pet/src/client/gameplay-hud.test.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.tsx](packages/dsh-pet/src/client/gameplay-hud.tsx)
- [packages/dsh-pet/src/client/index.ts](packages/dsh-pet/src/client/index.ts)
- [packages/dsh-pet/src/ledger.test.ts](packages/dsh-pet/src/ledger.test.ts)
- [packages/dsh-pet/src/ledger.ts](packages/dsh-pet/src/ledger.ts)
- [packages/dsh-pet/src/persist.test.ts](packages/dsh-pet/src/persist.test.ts)
- [packages/dsh-pet/src/persist.ts](packages/dsh-pet/src/persist.ts)
- [packages/dsh-task-board/src/client/board/EditTaskModal.tsx](packages/dsh-task-board/src/client/board/EditTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskForm.tsx](packages/dsh-task-board/src/client/board/TaskForm.tsx)
- [packages/dsh-task-board/src/client/locales.ts](packages/dsh-task-board/src/client/locales.ts)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/lib/client.js](packages/dsh-web-all/lib/client.js)
- [packages/dsh-web-all/lib/client.js.map](packages/dsh-web-all/lib/client.js.map)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)
- [scripts/lib-artifact-fingerprints.json](scripts/lib-artifact-fingerprints.json)

</details>



## Purpose and Scope

The aggregate package [`@linxin666/dsh-web-all`]() serves as the primary distribution carrier for the `dsh-web` ecosystem [packages/dsh-web-all/package.json:1-6](). Instead of forcing users to install dozens of individual functional plugins manually, the aggregate package bundles all feature modules, skin centers, and compatibility layers into a single install target for DeepSeek Harness (`dsh web`) and DSH Desktop [README.md:5-44](). 

This page provides a high-level overview of the aggregate bundle's architecture, its manifest compilation pipeline, and its fault-isolation mechanism. Detailed technical guides are available in the child pages.

Sources: [packages/dsh-web-all/package.json:1-6](), [README.md:5-44]()

---

## Aggregate Bundle Architecture

The package relies on two core integration mechanisms: a dependency manifest in `package.json` that pulls in all ecosystem plugins using `workspace:*` specifiers [packages/dsh-web-all/package.json:84-106](), and a unified patch file (`cordis.patch.yml`) that registers all plugins into the Cordis container tree [packages/dsh-web-all/package.json:38-40]().

```mermaid
graph TD
  subgraph "Code Entity Space: @linxin666/dsh-web-all"
    A["package.json"] -->|WorkspaceDeps| B["Workspace Packages"]
    C["aggregate.yml"] -->|CompileScript| D["scripts/aggregate.mjs"]
    D -->|Generates| E["cordis.patch.yml"]
    E -->|Mounts| F["lib/shells/shell.js"]
  end
```
Sources: [packages/dsh-web-all/package.json:1-106](), [scripts/aggregate.mjs:1-55]()

---

## 2.1. aggregate.mjs Manifest Compilation

The aggregate bundle's configuration is driven by a human-maintained manifest [`aggregate.yml`](), which specifies source blocks (`patchFrom`), dependencies (`deps`), external plugin rows (`rows`), and overrides (`patches`) [scripts/aggregate.mjs:17-55](). The build-time script [`scripts/aggregate.mjs`]() compiles this file into [`cordis.patch.yml`]() [scripts/aggregate.mjs:13-16]().

Key responsibilities of the compilation script include:
- **Namespacing**: Automatically prefixes all row identifiers with `web-ui-` (e.g., `web-ui-task-board`) to prevent collision with standalone package installations [scripts/aggregate.mjs:78-81]().
- **Drift Verification**: Supports a `--check` flag (`node scripts/aggregate.mjs --check`) used in CI gates to verify that generated patches match source definitions without drift [scripts/aggregate.mjs:14-16]().
- **Artifact Fingerprints**: Coordinates with integrity scripts and file fingerprinting to ensure reproducible builds across releases [scripts/lib-artifact-fingerprints.json:1-6]().

For details, see [aggregate.mjs Manifest Compilation](#2.1).

Sources: [scripts/aggregate.mjs:1-81](), [scripts/lib-artifact-fingerprints.json:1-6]()

---

## 2.2. Fault-Isolation Shell & Family Rows

To prevent a single misbehaving plugin from crashing the entire Web GUI boot sequence, the aggregate package implements a fault-isolation shell architecture [scripts/aggregate.mjs:108-118](). Instead of directly mounting raw plugin entry points, family rows mount per-family subpath exports of [`@linxin666/dsh-web-all`]([packages/dsh-web-all/package.json]()) (e.g., `@linxin666/dsh-web-all/usage`, `@linxin666/dsh-web-all/pet`) [scripts/aggregate.mjs:98-107]().

```mermaid
graph TD
  subgraph "Runtime Fault Isolation"
    G["Cordis Container"] -->|Mounts Subpath| H["@linxin666/dsh-web-all/<family>"]
    H -->|Resolves To| I["lib/shells/shell.js"]
    I -->|Try/Catch Guard| J["Target Plugin Module"]
    J -->|Failure Caught| K["Degraded Shell UI / Fallback Route"]
  end
```

Each family subpath points to a shared shell wrapper (`lib/shells/shell.js`) that safely catches import and activation errors, rendering a degraded route or isolation card rather than tearing down the parent application container [scripts/aggregate.mjs:114-122](). It also includes settings compatibility bridges (`src/client/compat-settings-scope.ts`) to handle fallback telemetry and legacy protocol mappings [packages/dsh-web-all/lib/client.js:77-100]().

For details, see [Fault-Isolation Shell & Family Rows](#2.2).

Sources: [scripts/aggregate.mjs:98-122](), [packages/dsh-web-all/lib/client.js:77-100]()

---

# Page: aggregate.mjs Manifest Compilation

# aggregate.mjs Manifest Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-09-05-family-row-state-route.i18n.yaml](.agents/notes/implemented/feature/2026-09-05-family-row-state-route.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-05-family-row-state-route.md](.agents/notes/implemented/feature/2026-09-05-family-row-state-route.md)
- [.agents/notes/implemented/feature/2026-09-05-family-row-state-route.zh.md](.agents/notes/implemented/feature/2026-09-05-family-row-state-route.zh.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/lib/index.js](packages/dsh-web-all/lib/index.js)
- [packages/dsh-web-all/lib/shell.js](packages/dsh-web-all/lib/shell.js)
- [packages/dsh-web-all/lib/shell.js.map](packages/dsh-web-all/lib/shell.js.map)
- [packages/dsh-web-all/lib/shells/shell.js](packages/dsh-web-all/lib/shells/shell.js)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [packages/dsh-web-all/src/rows.ts](packages/dsh-web-all/src/rows.ts)
- [packages/dsh-web-all/src/shell.ts](packages/dsh-web-all/src/shell.ts)
- [packages/dsh-web-all/tests/rows-ledger.spec.ts](packages/dsh-web-all/tests/rows-ledger.spec.ts)
- [packages/dsh-web-all/tests/shell-isolation.spec.ts](packages/dsh-web-all/tests/shell-isolation.spec.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)

</details>



This page details the process by which the `aggregate.yml` manifest file is compiled into `cordis.patch.yml` for the `@linxin666/dsh-web-all` package. It covers the mechanisms of namespacing, drift verification using the `--check` flag, and the handling of library artifact fingerprints. The aggregate package bundles multiple individual plugins into a single installable unit, simplifying deployment and management for DSH Web GUI users.

## Overview of Aggregate Compilation

The `scripts/aggregate.mjs` script is responsible for generating the `cordis.patch.yml` file and updating the `package.json` dependencies for the `@linxin666/dsh-web-all` aggregate package. This script processes a hand-written `aggregate.yml` manifest, which defines the plugins to be included, their dependencies, and any specific configurations or overrides.

The compilation process involves:
1.  **Collecting Patch Rows**: Gathering `cordis.patch.yml` entries from specified child plugins.
2.  **Managing Dependencies**: Resolving and adding `workspace:*` dependencies to the aggregate's `package.json`.
3.  **Namespacing**: Ensuring unique identifiers for all plugin rows within the aggregate.
4.  **Fault Isolation**: Wrapping family plugins in a "shell" to prevent a single plugin failure from crashing the entire DSH Web GUI.
5.  **Configuration Overrides**: Applying default configurations or disabling certain plugins as specified in `aggregate.yml`.
6.  **Drift Verification**: The `--check` flag allows verification of the generated files against the current `aggregate.yml` without writing, ensuring consistency.

The generated `cordis.patch.yml` is then used by the DSH loader to mount all bundled plugins.

Sources:
- [scripts/aggregate.mjs:1-55]()
- [packages/dsh-web-all/README.md:12-15]()
- [packages/dsh-web-all/README.zh.md:12-15]()

## `aggregate.yml` Structure and Directives

The `aggregate.yml` file [packages/dsh-web-all/aggregate.yml]() is the primary input for the `aggregate.mjs` script. It uses several directives to control the compilation process:

*   `patchFrom`: Specifies relative paths to other packages whose `cordis.patch.yml` files should be included. These patches are concatenated into the aggregate's `cordis.patch.yml`. Nested aggregates are expanded recursively.
*   `deps`: Lists relative paths to packages that should be added as `workspace:*` dependencies in the aggregate's `package.json`.
*   `rows`: Defines external plugin rows (npm packages outside the monorepo). These are emitted after `patchFrom` blocks and are namespaced. If an external package declares `dsh.bundle`, its `cordis.patch.yml` is parsed, and its insert rows are emitted under the namespaced aggregate ID.
*   `patches`: Provides configuration overrides for the aggregate's own inserted rows. These are applied after all inserts, allowing for seeding default configurations (e.g., `enabled: false`).
*   `inactive`: Lists row IDs that should be disabled by default. Each listed row receives a `disabled: true` override, preventing it from being mounted until explicitly enabled by the user in the plugin manager.
*   `self`: Specifies rows that belong to the aggregate package itself, such as compatibility shims.
*   `tombstones`: Lists deprecated sub-plugin exports to prevent `ERR_PACKAGE_PATH_NOT_EXPORTED` errors for old user profiles.

Example `aggregate.yml` snippet:
```yaml
patchFrom:
  - ../dsh-web-settings
  - ../dsh-plugin-manager
deps:
  - ../dsh-plugin-manager
  - ../dsh-community-plugins
self:
  - web-ui-compat
rows:
  - {"id": "better-sidebar", "name": "dsh-better-sidebar"}
inactive:
  - web-ui-ssh
  - web-ui-describe-image
tombstones:
  - desktop-launcher
```

Sources:
- [scripts/aggregate.mjs:17-51]()
- [packages/dsh-web-all/aggregate.yml:1-90]()

## Namespacing and Fault Isolation

To allow the aggregate bundle to coexist with standalone installations of the same plugins and to prevent ID collisions, all plugin rows within the aggregate are namespaced. The `namespaceId` function [scripts/aggregate.mjs:78-81]() prefixes plugin IDs with `web-ui-` (e.g., `dsh-task-board` becomes `web-ui-task-board`). This ensures that the DSH loader does not reject duplicate entries if both the aggregate and a standalone plugin are installed.

### Fault Isolation Shell

A critical feature of the aggregate package is its fault isolation mechanism. The DSH loader mounts all patch rows as a single transactional group. If any single plugin fails to import or start, the entire group would roll back, causing `dsh web` to abort. To mitigate this, each family plugin within the aggregate is mounted behind a "shell" module [packages/dsh-web-all/src/shell.ts]().

The `AGGREGATE_SHELL_PACKAGE` constant [scripts/aggregate.mjs:109]() points to `@linxin666/dsh-web-all`. Instead of directly referencing the individual plugin package, each family plugin's `cordis.patch.yml` entry points to a subpath export of the aggregate package (e.g., `@linxin666/dsh-web-all/task-board`). The `config` field within the patch row then specifies the actual plugin package name (e.g., `plugin: '@linxin666/dsh-client-ui-task-board'`) [packages/dsh-web-all/cordis.patch.yml:44]().

This subpath (e.g., `web-all/usage`, `web-all/pet`) is what the official plugin inventory displays, providing distinct titles for each bundled plugin. All these subpaths resolve to a shared shell re-export module [packages/dsh-web-all/lib/shells/shell.js](). This means that if a plugin within the aggregate fails, only that specific plugin degrades (its failure is logged and can be queried via `GET /api/dsh-web-all/degraded`), while other plugins continue to function normally. External plugins (those not part of the `dsh-web` monorepo) are mounted directly, as their owners manage their own failure semantics.

Title: Aggregate Plugin Fault Isolation
```mermaid
graph TD
    A["DSH Loader"] --> B["cordis.patch.yml"]
    B --> C["Aggregate Plugin Row (e.g., web-ui-task-board)"]
    C --> D["name: '@linxin666/dsh-web-all/task-board'"]
    C --> E["config: { plugin: '@linxin666/dsh-client-ui-task-board' }"]
    D --> F["lib/shells/shell.js (Fault Isolation Shell)"]
    F --> G["Import and Activate Actual Plugin ('@linxin666/dsh-client-ui-task-board')"]
    G -- "Success" --> H["Plugin Active"]
    G -- "Failure" --> I["Plugin Degraded (Logged, /api/dsh-web-all/degraded)"]
    I -- "Prevents Rollback" --> H
```

Sources:
- [scripts/aggregate.mjs:78-81]()
- [scripts/aggregate.mjs:109-120]()
- [packages/dsh-web-all/README.md:13]()
- [packages/dsh-web-all/README.zh.md:13]()
- [packages/dsh-web-all/cordis.patch.yml:16-18]()
- [packages/dsh-web-all/cordis.patch.yml:43-45]()
- [packages/dsh-web-all/src/shell.ts]()
- [packages/dsh-web-all/lib/shells/shell.js]()

## `cordis.patch.yml` Generation

The `scripts/aggregate.mjs` script generates the `cordis.patch.yml` file [packages/dsh-web-all/cordis.patch.yml]() by combining information from `aggregate.yml` and the `cordis.patch.yml` files of individual plugins.

The generation process follows these steps:
1.  **Header**: A standard header is added, indicating that the file is auto-generated and should not be edited directly [scripts/aggregate.mjs:83-89]().
2.  **Self Rows**: Rows defined under the `self` directive in `aggregate.yml` are added first. For `@linxin666/dsh-web-all`, this includes `web-ui-compat` [packages/dsh-web-all/cordis.patch.yml:9-12]().
3.  **`patchFrom` Processing**: For each entry in `patchFrom`, the script reads the corresponding package's `cordis.patch.yml`. Each `insert` row found is then processed:
    *   Its `id` is namespaced using `namespaceId()` [scripts/aggregate.mjs:78-81]().
    *   Its `name` is updated to point to the aggregate's subpath export (e.g., `@linxin666/dsh-web-all/<family>`) [scripts/aggregate.mjs:109-120]().
    *   The original plugin package name is stored in the `config.plugin` field [scripts/aggregate.mjs:290-292]().
    *   The processed row is added to the aggregate's `cordis.patch.yml`.
4.  **`rows` Processing**: External plugin rows specified in `rows` are added. Their `id` is namespaced, and their `name` remains the original npm package name [scripts/aggregate.mjs:157-162]().
5.  **`inactive` Processing**: For each `id` listed in `inactive`, a `disabled: true` entry is added to the `cordis.patch.yml` for the corresponding namespaced row [scripts/aggregate.mjs:300-302](). This ensures these plugins are not loaded by default.
6.  **`patches` Processing**: Configuration overrides specified in `patches` are applied to the relevant namespaced rows [scripts/aggregate.mjs:304-306]().

The order of these steps is crucial: `patches` are applied after all `insert` rows, allowing them to override default configurations.

Title: `cordis.patch.yml` Generation Flow
```mermaid
graph TD
    A["aggregate.yml"] --> B["scripts/aggregate.mjs"]
    B --> C["Read 'self' rows"]
    B --> D["Read 'patchFrom' entries"]
    D --> D1["For each 'patchFrom' entry:"]
    D1 --> D2["Read child's cordis.patch.yml"]
    D2 --> D3["Namespace 'id'"]
    D3 --> D4["Update 'name' to aggregate subpath"]
    D4 --> D5["Add 'config.plugin'"]
    B --> E["Read 'rows' entries"]
    E --> E1["For each 'rows' entry:"]
    E1 --> E2["Namespace 'id'"]
    E2 --> E3["Keep original 'name'"]
    B --> F["Read 'inactive' entries"]
    F --> F1["For each 'inactive' entry:"]
    F1 --> F2["Add 'disabled: true' to namespaced row"]
    B --> G["Read 'patches' entries"]
    G --> G1["For each 'patches' entry:"]
    G1 --> G2["Apply config override to namespaced row"]
    C & D5 & E3 & F2 & G2 --> H["Generate cordis.patch.yml"]
```

Sources:
- [scripts/aggregate.mjs:83-89]()
- [scripts/aggregate.mjs:157-162]()
- [scripts/aggregate.mjs:290-292]()
- [scripts/aggregate.mjs:300-302]()
- [scripts/aggregate.mjs:304-306]()
- [packages/dsh-web-all/cordis.patch.yml:9-12]()

## `--check` Drift Verification

The `scripts/aggregate.mjs` script supports a `--check` flag [scripts/aggregate.mjs:69]() for drift verification. When executed with this flag, the script performs all the generation logic but instead of writing to disk, it compares the generated content with the existing files. If any discrepancies are found in `cordis.patch.yml` or `package.json`, the script exits with an error code (1), indicating that the generated files are out of sync with the `aggregate.yml` manifest. This is a crucial step in the CI/CD pipeline [docs/publish-prep.md:49]() to ensure that the aggregate bundle is always consistent with its source manifest.

Sources:
- [scripts/aggregate.mjs:69]()
- [docs/publish-prep.md:49]()

## Library Artifact Fingerprints

The `pnpm-lock.yaml` file [pnpm-lock.yaml]() and `pnpm-workspace.yaml` file [pnpm-workspace.yaml]() play a role in managing library artifacts and their versions. The `pnpm-lock.yaml` records exact versions and integrity hashes for all dependencies, ensuring reproducible builds. The `pnpm-workspace.yaml` defines the monorepo structure and includes `packageExtensions` to address upstream packaging defects, ensuring that workspace consumers can correctly resolve runtime dependencies [pnpm-workspace.yaml:29-52](). This mechanism effectively "fingerprints" the exact state of dependencies, contributing to the stability and reliability of the aggregate bundle.

The `minimumReleaseAgeExclude` section in `pnpm-workspace.yaml` is used to bypass pnpm's minimum release age guard for specific packages, particularly for newly published or frequently updated dependencies like `dsh-better-sidebar` [pnpm-workspace.yaml:109-112](). This ensures that the aggregate bundle can incorporate the latest stable versions of external dependencies without artificial delays.

Sources:
- [pnpm-lock.yaml:1-8254]()
- [pnpm-workspace.yaml:1-128]()
- [pnpm-workspace.yaml:29-52]()
- [pnpm-workspace.yaml:109-112]()

---

# Page: Fault-Isolation Shell & Family Rows

# Fault-Isolation Shell & Family Rows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-09-05-family-row-state-route.i18n.yaml](.agents/notes/implemented/feature/2026-09-05-family-row-state-route.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-05-family-row-state-route.md](.agents/notes/implemented/feature/2026-09-05-family-row-state-route.md)
- [.agents/notes/implemented/feature/2026-09-05-family-row-state-route.zh.md](.agents/notes/implemented/feature/2026-09-05-family-row-state-route.zh.md)
- [packages/dsh-i18n/src/client/ru/task-board.ts](packages/dsh-i18n/src/client/ru/task-board.ts)
- [packages/dsh-pet/src/client/gameplay-hud.test.tsx](packages/dsh-pet/src/client/gameplay-hud.test.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.tsx](packages/dsh-pet/src/client/gameplay-hud.tsx)
- [packages/dsh-pet/src/client/index.ts](packages/dsh-pet/src/client/index.ts)
- [packages/dsh-pet/src/ledger.test.ts](packages/dsh-pet/src/ledger.test.ts)
- [packages/dsh-pet/src/ledger.ts](packages/dsh-pet/src/ledger.ts)
- [packages/dsh-pet/src/persist.test.ts](packages/dsh-pet/src/persist.test.ts)
- [packages/dsh-pet/src/persist.ts](packages/dsh-pet/src/persist.ts)
- [packages/dsh-task-board/src/client/board/EditTaskModal.tsx](packages/dsh-task-board/src/client/board/EditTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskForm.tsx](packages/dsh-task-board/src/client/board/TaskForm.tsx)
- [packages/dsh-task-board/src/client/locales.ts](packages/dsh-task-board/src/client/locales.ts)
- [packages/dsh-web-all/lib/client.js](packages/dsh-web-all/lib/client.js)
- [packages/dsh-web-all/lib/client.js.map](packages/dsh-web-all/lib/client.js.map)
- [packages/dsh-web-all/lib/index.js](packages/dsh-web-all/lib/index.js)
- [packages/dsh-web-all/lib/shell.js](packages/dsh-web-all/lib/shell.js)
- [packages/dsh-web-all/lib/shell.js.map](packages/dsh-web-all/lib/shell.js.map)
- [packages/dsh-web-all/lib/shells/shell.js](packages/dsh-web-all/lib/shells/shell.js)
- [packages/dsh-web-all/src/rows.ts](packages/dsh-web-all/src/rows.ts)
- [packages/dsh-web-all/src/shell.ts](packages/dsh-web-all/src/shell.ts)
- [packages/dsh-web-all/tests/rows-ledger.spec.ts](packages/dsh-web-all/tests/rows-ledger.spec.ts)
- [packages/dsh-web-all/tests/shell-isolation.spec.ts](packages/dsh-web-all/tests/shell-isolation.spec.ts)
- [scripts/lib-artifact-fingerprints.json](scripts/lib-artifact-fingerprints.json)

</details>



This section documents the implementation and operation of the fault-isolation shell mechanism and the family rows state management within the `@linxin666/dsh-web-all` aggregate package. These features enable isolated loading and mounting of family plugin rows with graceful degradation handling, as well as providing internal status routes for plugin activation and error monitoring. The key files involved are `src/shell.ts` and `src/rows.ts`.

---

## Purpose and Scope

The **fault-isolation shell** strategy addresses a critical limitation in the DSH plugin loader: the default fault unit is a patch row. A broken plugin row failing to import or activate causes the entire `dsh web` family bundle to roll back and abort mounting, effectively bringing down all plugins in that family.

The shell mechanism redefines the fault domain: each family plugin's patch row points instead to the shell package (`@linxin666/dsh-web-all`), a robust stub module guaranteed not to fail import. The shell dynamically imports and mounts the real plugin module at runtime inside a nested plugin context. Failures in this nested activation are captured and recorded without aborting the whole shell or other siblings, thus preserving the family set availability.

Along with fault isolation, the shell exposes two internal API routes for monitoring degraded plugins and listing the active family rows (the real plugin package names). These routes support runtime diagnostics and client-side mount gating.

---

## Fault Isolation Shell (`src/shell.ts`)

### Overview

- The shell package wraps each family plugin row's real plugin.
- Every row in the aggregate mount list points to this shell as its implementation to protect against import failures.
- On activation, the shell imports the real plugin and instantiates it on a nested `Cordis` context.
- Import or start failures for the real plugin are caught, logged, and recorded as degradation events.
- The shell entry itself stays healthy, so the aggregate boot process completes and mounts the rest of the family.
- Nested plugin semantics (service scope, lifecycle) continue to work normally.

### Key Concepts

- **Config Contract:** Each shell row config has a `plugin` property specifying the real plugin package name and a `config` object forwarded verbatim.
- **Degraded State:** Plugins that fail loading or activation are registered in a degraded ledger, visible at runtime.
- **Active Rows Ledger:** The shell tracks which family rows are currently active (successfully mounted and non-disabled).
- **Health Routes:** The shell registers two HTTP routes:
  - `/api/dsh-web-all/degraded` (loopback-only) — current degradation ledger.
  - `/api/dsh-web-all/rows` — list of active family plugin package names.
- **Lifecycle Integration:** The shell uses nested `inject` call to wait for `webServer` availability and to register/unregister these health routes exactly once per process lifetime.
- **Self Row & No-Config Mode:** The aggregate's self row mounts the shell with no config, serving as a compatibility shim and no-op host route provider.

### Data Flow & Behavior

1. On shell plugin apply inside Cordis:
   - The shell reads its config, extracting the real plugin package name.
   - It dynamically imports the real plugin module via `import()`.
   - Creates a nested plugin context and mounts the real plugin with forwarded config.
   - Errors during import or activation are caught; the plugin is marked as degraded.
   - On success, the family row is added to the active rows ledger.
2. Shell registers the health status routes on the host's `webServer` service once, refcounted.
3. The degraded route only answers loopback requests for internal diagnostics.
4. The rows route is public within the same origin, exposing active family rows for client gating.
5. Shutdown cleans up nested plugin resources and deregisters routes as needed.

---

### Important Code Entities in `src/shell.ts`

```ts
interface ShellConfig {
  plugin: string  // Real plugin package specifier to import dynamically
  config?: unknown // Forwarded config for the real plugin
}

function holdHealthRoutes(ctx: Context): void
// Registers /api/dsh-web-all/degraded and /api/dsh-web-all/rows routes once per process

function makeDegradedRoute(): WebRoute
// Returns loopback-fenced route handler for listing degraded plugins

function makeRowsRoute(): WebRoute
// Returns route handler listing active rows (real plugin names)

// Exported apply method mounts real plugin nested inside shell, manages degraded state
// Exported inject is an empty array (shell runs early, before dependencies)
```

---

### Mermaid Diagram: Shell Fault Isolation Data Flow

```mermaid
flowchart TD
    ShellRow["Shell Patch Row (module=@linxin666/dsh-web-all)"]
    ShellApply["Shell plugin apply() function"]
    DynamicImport["dynamic import(realPlugin)"]
    NestedPlugin["Nested plugin context with real plugin"]
    ActivationSuccess["Activation success"]
    ActivationFailure["Activation failure (catch error)"]
    DegradedLedger["Record degraded plugin in shellState"]
    ActiveRowsLedger["Record active plugin row in shellState"]
    WebServer["Host webServer service"]
    HealthRoutes["Register health routes once"]
    DegradedRoute["GET /api/dsh-web-all/degraded (loopback-only)"]
    RowsRoute["GET /api/dsh-web-all/rows (public)"]

    ShellRow --> ShellApply --> DynamicImport
    DynamicImport -->|Success| NestedPlugin --> ActivationSuccess --> ActiveRowsLedger
    DynamicImport -->|Failure| ActivationFailure --> DegradedLedger
    ShellApply --> WebServer --> HealthRoutes
    HealthRoutes --> DegradedRoute
    HealthRoutes --> RowsRoute
```

---

## Family Rows State Management (`src/rows.ts`)

### Overview

- Manages the **family row ledger** which tracks which plugin families are currently active (mounted and not disabled).
- Supports addition and removal of rows in process-wide state (`shellState`).
- Exposes functions to list active rows for the rows API route `/api/dsh-web-all/rows`.
- Tied closely with the shell lifecycle: as each family plugin shell entry activates or disposes, it updates this ledger accordingly.

### Key Functions

- `recordActiveRow(pkgName: string): void`  
  Adds the family row (real plugin package name) to the active set.

- `removeActiveRow(pkgName: string): void`  
  Removes the family row from the active set.

- `listActiveRows(): string[]`  
  Returns an array of real plugin package names currently active.

The active rows ledger is stored in a shared state object (`shellState`) scoped process-wide to ensure consistency across multiple shell entry modules.

---

### Mermaid Diagram: Family Rows State Lifecycle

```mermaid
flowchart TD
  ShellApply["Shell plugin apply()"]
  recordActiveRow["recordActiveRow(pkgName)"]
  removeActiveRow["removeActiveRow(pkgName)"]
  shellState["shellState().activeRows (Set<string>)"]
  listActiveRows["listActiveRows() -> array of pkgNames"]
  RowsRoute["/api/dsh-web-all/rows route handler"]

  ShellApply --> recordActiveRow --> shellState
  ShellDispose["Shell plugin dispose()"] --> removeActiveRow --> shellState
  RowsRoute --> listActiveRows --> shellState
```

---

## Client Bundle and Settings Compatibility Bridge

- The aggregate package `@linxin666/dsh-web-all` contains a browser half client bundle at `lib/client.js`.
- It includes a **compatibility bridge** for settings namespaces exposed by family plugins.
- This bridge handles legacy and degraded settings namespace exposure on hosts that do not expose third-party plugin namespaces by default (e.g., DSH 0.1.0-rc.6).
- Clients call the `/api/dsh-web-ui-settings` bridge routes to fetch or mutate settings, providing a seamless experience despite host limitations.
- The shell's rows route also gates client mounting: the browser uses the active family rows list to know which plugin client bundles to mount.
  
This multi-layer approach ensures:

- Starving or broken plugins can be identified (degraded route).
- Only active plugin families mount clients (rows route + fold logic).
- Settings access is backward-compatible and bridged transparently.

---

## Summary Table of Responsibilities

| Feature                         | Responsible Module          | Description                               |
|-------------------------------|----------------------------|-------------------------------------------|
| Fault-Isolation Shell           | `src/shell.ts`             | Wraps real plugins with fault isolation, nested context, degraded tracking |
| Degraded Plugins Tracking       | `src/degraded.ts` (implicit) | Records plugins failing to import/activate |
| Active Family Rows Ledger       | `src/rows.ts`              | Tracks active (non-disabled) plugin package names |
| Health API Routes               | `src/shell.ts`             | `/api/dsh-web-all/degraded` & `/rows` routes |
| Client Mount Gating             | Browser client (aggregate) | Uses `/rows` API to selectively mount family client plugins |
| Settings Compatibility Bridge  | `lib/client.js` + `/api/dsh-web-ui-settings` bridge routes | Backwards-compatible settings namespace proxy |

---

## Natural Language to Code Entity Mapping Diagram

```mermaid
graph LR
    User["User requests"] -->|Load Family Plugin| Shell["Fault-Isolation Shell (src/shell.ts)"]
    Shell -->|Dynamic import| RealPlugin["Real plugin module (config.plugin)"]
    Shell -->|Manage state| RowsLedger["Active Family Rows Ledger (src/rows.ts)"]
    Shell -->|Record errors| DegradedLedger["Degraded Plugins Ledger (src/degraded.ts)"]
    RowsLedger --> RowsRoute["/api/dsh-web-all/rows Route (src/shell.ts)"]
    DegradedLedger --> DegradedRoute["/api/dsh-web-all/degraded Route (src/shell.ts)"]
    BrowserClient["Browser client bundle (lib/client.js)"] --> RowsRoute
    BrowserClient --> SettingsBridge["Settings Bridge (/api/dsh-web-ui-settings)"]
```

---

## Implementation Details in Key Files

### `src/shell.ts`

- Implements the shell plugin's main lifecycle including:
  - The `apply` function which imports and mounts the real plugin on a nested context. Failures caught here get recorded via `recordDegraded`.
  - Holding health routes registration via `holdHealthRoutes(ctx)`.
  - The degraded state route restricting access to loopback IPs.
  - The family rows route exposing the list of currently active family plugins for client mount gating.
- Uses process-wide singleton state in `shellState()` for route registration refcount and listings.
- The `apply` function injects no services, runs very early, and safely mounts nested plugins without blocking the aggregate.

### `src/rows.ts`

- Defines and exports:
  - `recordActiveRow(pkgName: string)` adds a plugin package name to `shellState().activeRows`.
  - `removeActiveRow(pkgName: string)` removes a package name.
  - `listActiveRows(): string[]` returns current activated family rows.
- The state backing these operations is a shared in-memory set keyed by package name.
  
---

## References for Further Reading

- The shell's config and fault isolation rationale at the head of `src/shell.ts`.
- The health and rows route implementations in `src/shell.ts`.
- The active rows ledger functions in `src/rows.ts`.
- Usage and examples of the client-side settings compatibility bridge in the aggregate's `lib/client.js`.
- Related degraded plugin ledger mechanics in `src/degraded.ts` and state tracking in `src/state.ts`.

---

# Summary

The fault-isolation shell and family rows mechanism within `@linxin666/dsh-web-all` provide robust runtime plugin fault tolerance by isolating plugin import and activation failures at the shell boundary rather than the whole patch row. It supports a smooth, degraded experience where available family plugins continue running while faulty ones are logged and excluded. The internal API endpoints `/degraded` and `/rows` expose health and active plugin metadata for monitoring and runtime gating. Together with the client bundle's settings namespace bridge, this architecture enables resilient aggregate mounts of the dsh-web plugin family in broad host environments.

---

## Sources

- `packages/dsh-web-all/src/shell.ts:1-157`  
- `packages/dsh-web-all/src/rows.ts:1-88`  
- `packages/dsh-web-all/lib/client.js:1-160` (partial)

---

# Page: Skin System

# Skin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archive/evidence/skin-webgl-topic-overlay-fixed.png](docs/archive/evidence/skin-webgl-topic-overlay-fixed.png)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/SkinCenter.tsx](packages/skins/skin-center/src/client/SkinCenter.tsx)
- [packages/skins/skin-center/src/client/WallpaperPanel.tsx](packages/skins/skin-center/src/client/WallpaperPanel.tsx)
- [packages/skins/skin-center/src/client/background.ts](packages/skins/skin-center/src/client/background.ts)
- [packages/skins/skin-center/src/client/index.ts](packages/skins/skin-center/src/client/index.ts)
- [packages/skins/skin-center/src/client/locales.ts](packages/skins/skin-center/src/client/locales.ts)
- [packages/skins/skin-center/src/client/runtime/backdrop-scene.ts](packages/skins/skin-center/src/client/runtime/backdrop-scene.ts)
- [packages/skins/skin-center/src/client/skin-center.module.css](packages/skins/skin-center/src/client/skin-center.module.css)
- [packages/skins/skin-center/src/client/wallpaper.ts](packages/skins/skin-center/src/client/wallpaper.ts)
- [packages/skins/skin-center/src/index.ts](packages/skins/skin-center/src/index.ts)
- [packages/skins/skin-center/src/macos-library.ts](packages/skins/skin-center/src/macos-library.ts)
- [packages/skins/skin-center/src/pkg-extract.ts](packages/skins/skin-center/src/pkg-extract.ts)
- [packages/skins/skin-center/src/we-library.ts](packages/skins/skin-center/src/we-library.ts)
- [packages/skins/skin-center/src/we-player-source.ts](packages/skins/skin-center/src/we-player-source.ts)
- [packages/skins/skin-center/src/we-routes.ts](packages/skins/skin-center/src/we-routes.ts)
- [packages/skins/skin-center/tests/background.spec.ts](packages/skins/skin-center/tests/background.spec.ts)
- [packages/skins/skin-center/tests/macos-library.spec.ts](packages/skins/skin-center/tests/macos-library.spec.ts)
- [packages/skins/skin-center/tests/pkg-extract.spec.ts](packages/skins/skin-center/tests/pkg-extract.spec.ts)
- [packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx](packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper-panel.spec.tsx](packages/skins/skin-center/tests/wallpaper-panel.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper.spec.ts](packages/skins/skin-center/tests/wallpaper.spec.ts)
- [packages/skins/skin-center/tests/we-library.spec.ts](packages/skins/skin-center/tests/we-library.spec.ts)
- [packages/skins/skin-center/tests/we-player.spec.ts](packages/skins/skin-center/tests/we-player.spec.ts)
- [packages/skins/skin-center/tests/we-routes.spec.ts](packages/skins/skin-center/tests/we-routes.spec.ts)

</details>



The Skin System in DSH Web provides comprehensive visual theming capabilities through the Skin Center plugin. This page offers a high-level overview of how skins are structured, managed, and rendered, along with integration points for advanced theming like Wallpaper Engine. Detailed information on each sub-topic can be found in the linked child pages.

## Skin Center Plugin Overview

The `@linxin666/dsh-client-ui-skin-center` plugin, identified as `ui-skin-center` in Cordis, is the central component for managing and applying visual themes. It provides a user interface within the DSH Web settings, allowing users to browse, preview, and apply skins. Skins themselves are pure asset directories, decoupled from the Cordis plugin system, and adhere to a specific contract defined in `contracts/`. The Skin Center handles all interactions with these skin assets, including loading, rendering, and atomic switching. [packages/skins/skin-center/README.md:1-5]()

The Skin Center supports both official default skins and user-installed skins. It also features a "Custom theme" option, allowing users to personalize colors within an audited token allowlist. [packages/skins/skin-center/README.md:7-8]()

## Skin Format and Theming Pipeline

A DSH skin is a directory containing `skin.json` (for metadata), `skin.css` (for L1 token remaps and L2 semantic selectors), optional `patches.css` (for L3 free selectors), optional `hooks.mjs` (for trusted escape hatches), and `assets/` and `preview/` directories. [packages/skins/skin-center/README.md:11]()

The theming pipeline involves several layers of CSS application and semantic attribute mapping:
- **L1 (Design Tokens):** Remaps official `--dsw-*` design tokens.
- **L2 (Semantic Attributes):** Styles elements based on semantic attributes like `data-dsh-surface`, `data-dsh-part`, and `data-dsh-plugin`. A compatibility adapter (`src/client/runtime/semantic-adapter.ts`) applies these attributes to the official shell DOM.
- **L3 (Patches):** Allows for arbitrary CSS selectors at the skin author's risk. [packages/skins/skin-center/README.md:12]()

All CSS undergoes a safety transformation (`src/core/css-safety/transform.ts`) to ensure selectors are scoped under `html[data-dsh-skin]` and to prevent malicious imports or remote URLs. [packages/skins/skin-center/README.md:11]()

### Skin Theming Pipeline
```mermaid
graph TD
    A["Skin Authoring"] --> B["skin.json, skin.css, patches.css, hooks.mjs, assets/"]
    B --> C["CSS Safety Transform (src/core/css-safety/transform.ts)"]
    C --> D["L1: Design Token Remaps (--dsw-*)"]
    C --> E["L2: Semantic Attribute Styling (data-dsh-surface, data-dsh-part)"]
    E --> F["Semantic Adapter (src/client/runtime/semantic-adapter.ts)"]
    F --> G["Official Shell DOM"]
    C --> H["L3: Free Selectors (patches.css)"]
    G --> I["Rendered UI"]
    H --> I
    D --> I
```
Sources: [packages/skins/skin-center/README.md:11-12]()

## Skin Runtime & Atomic Switching

The Skin Center utilizes an atomic switch engine (`src/client/runtime/skin-controller.ts`) for applying and previewing skins. This engine ensures that switching skins is a seamless process without requiring a page reload or modification of `cordis.patch.yml`. When a skin is activated (either for try-on or permanent application), the system fetches its stylesheet, installs it along with any background media and optional hooks, and then sets the `html[data-dsh-skin="<id>"]` attribute. The previous skin's activation is then disposed of. [packages/skins/skin-center/README.md:9]()

For details, see [Skin Runtime & Atomic Switching](#3.1).

## Skin Center Host APIs & Repository

The host-side of the Skin Center provides APIs for managing the skin catalog and handling persistence. This includes routes for retrieving the inventory of available skins, managing the active skin state, and handling legacy migrations. The system also includes a mechanism for resolving skins from the `$DSH_HOME/skins/<id>/` directory and merging them with built-in skins. [packages/skins/skin-center/README.md:7]()

For details, see [Skin Center Host APIs & Repository](#3.2).

## Skin Authoring, CSS Safety & Built-in Skins

Skin authors define their themes using a specific file structure and CSS conventions. The `dsh-skin` CLI tool assists in this process. A critical aspect of skin authoring is CSS safety, enforced by a transformation pipeline that scopes all selectors and restricts dangerous constructs. The system also defines a "semantic attribute contract" to ensure consistent theming across different UI components. DSH Web includes several built-in skins, such as Mint, Miku, and Blue Fantasy, which serve as examples and provide default theming options. [packages/skins/skin-center/README.md:11-12]()

For details, see [Skin Authoring, CSS Safety & Built-in Skins](#3.3).

## Wallpaper Engine Integration

The Skin Center integrates with Wallpaper Engine, allowing users to use their local Wallpaper Engine library as the DSH Web GUI backdrop. The host component (`src/we-library.ts` and `src/we-routes.ts`) discovers Wallpaper Engine installations, scans projects, and serves media, previews, and web-wallpaper files through dedicated API routes (`/api/skin-center/we/*`). This integration supports various wallpaper types, including video, web, and scene wallpapers, with options for live rendering or static frames. [packages/skins/skin-center/README.md:15]()

### Wallpaper Engine Integration Overview
```mermaid
graph TD
    A["User's Wallpaper Engine Library"] --> B["Host Component (src/we-library.ts)"]
    B --> C["Scan Projects & Workshop Content"]
    C --> D["Host API Routes (src/we-routes.ts)"]
    D -- "/api/skin-center/we/inventory" --> E["Client-side WallpaperPanel (src/client/WallpaperPanel.tsx)"]
    D -- "/api/skin-center/we/media/<token>" --> E
    D -- "/api/skin-center/we/preview/<token>" --> E
    D -- "/api/skin-center/we/web/<token>/<path>" --> E
    D -- "/api/skin-center/we/scene-frame/<token>" --> E
    E --> F["WallpaperController (src/client/wallpaper.ts)"]
    F --> G["Rendered Wallpaper Backdrop"]
    H["PKG/TEX Extraction (src/pkg-extract.ts)"] --> D
```
Sources: [packages/skins/skin-center/README.md:15](), [packages/skins/skin-center/src/we-routes.ts:1-36](), [packages/skins/skin-center/src/client/wallpaper.ts:1-24](), [packages/skins/skin-center/src/pkg-extract.ts:1-38]()

For details, see [Wallpaper Engine Integration](#3.4).

---

# Page: Skin Runtime & Atomic Switching

# Skin Runtime & Atomic Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-24-skin-background-scope-reset.i18n.yaml](.agents/notes/implemented/bug-fix/2026-08-24-skin-background-scope-reset.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-08-24-skin-background-scope-reset.md](.agents/notes/implemented/bug-fix/2026-08-24-skin-background-scope-reset.md)
- [.agents/notes/implemented/bug-fix/2026-08-24-skin-background-scope-reset.zh.md](.agents/notes/implemented/bug-fix/2026-08-24-skin-background-scope-reset.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-05-skin-background-boot-sync-gate.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-05-skin-background-boot-sync-gate.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-05-skin-background-boot-sync-gate.md](.agents/notes/implemented/bug-fix/2026-09-05-skin-background-boot-sync-gate.md)
- [.agents/notes/implemented/bug-fix/2026-09-05-skin-background-boot-sync-gate.zh.md](.agents/notes/implemented/bug-fix/2026-09-05-skin-background-boot-sync-gate.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-12-skin-center-dark-badge-scope.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-12-skin-center-dark-badge-scope.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-12-skin-center-dark-badge-scope.md](.agents/notes/implemented/bug-fix/2026-09-12-skin-center-dark-badge-scope.md)
- [.agents/notes/implemented/bug-fix/2026-09-12-skin-center-dark-badge-scope.zh.md](.agents/notes/implemented/bug-fix/2026-09-12-skin-center-dark-badge-scope.zh.md)
- [docs/archive/evidence/skin-webgl-topic-overlay-fixed.png](docs/archive/evidence/skin-webgl-topic-overlay-fixed.png)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/SkinCenter.tsx](packages/skins/skin-center/src/client/SkinCenter.tsx)
- [packages/skins/skin-center/src/client/WallpaperPanel.tsx](packages/skins/skin-center/src/client/WallpaperPanel.tsx)
- [packages/skins/skin-center/src/client/background.ts](packages/skins/skin-center/src/client/background.ts)
- [packages/skins/skin-center/src/client/index.ts](packages/skins/skin-center/src/client/index.ts)
- [packages/skins/skin-center/src/client/locales.ts](packages/skins/skin-center/src/client/locales.ts)
- [packages/skins/skin-center/src/client/runtime/backdrop-scene.ts](packages/skins/skin-center/src/client/runtime/backdrop-scene.ts)
- [packages/skins/skin-center/src/client/runtime/boot.ts](packages/skins/skin-center/src/client/runtime/boot.ts)
- [packages/skins/skin-center/src/client/runtime/decoration-layers.ts](packages/skins/skin-center/src/client/runtime/decoration-layers.ts)
- [packages/skins/skin-center/src/client/runtime/semantic-adapter.ts](packages/skins/skin-center/src/client/runtime/semantic-adapter.ts)
- [packages/skins/skin-center/src/client/runtime/shell-rendering.ts](packages/skins/skin-center/src/client/runtime/shell-rendering.ts)
- [packages/skins/skin-center/src/client/runtime/skin-controller.ts](packages/skins/skin-center/src/client/runtime/skin-controller.ts)
- [packages/skins/skin-center/src/client/skin-center.module.css](packages/skins/skin-center/src/client/skin-center.module.css)
- [packages/skins/skin-center/src/client/wallpaper.ts](packages/skins/skin-center/src/client/wallpaper.ts)
- [packages/skins/skin-center/src/core/background-scope.ts](packages/skins/skin-center/src/core/background-scope.ts)
- [packages/skins/skin-center/src/index.ts](packages/skins/skin-center/src/index.ts)
- [packages/skins/skin-center/src/macos-library.ts](packages/skins/skin-center/src/macos-library.ts)
- [packages/skins/skin-center/src/pkg-extract.ts](packages/skins/skin-center/src/pkg-extract.ts)
- [packages/skins/skin-center/src/we-library.ts](packages/skins/skin-center/src/we-library.ts)
- [packages/skins/skin-center/src/we-player-source.ts](packages/skins/skin-center/src/we-player-source.ts)
- [packages/skins/skin-center/src/we-routes.ts](packages/skins/skin-center/src/we-routes.ts)
- [packages/skins/skin-center/tests/background-scope.spec.ts](packages/skins/skin-center/tests/background-scope.spec.ts)
- [packages/skins/skin-center/tests/background.spec.ts](packages/skins/skin-center/tests/background.spec.ts)
- [packages/skins/skin-center/tests/macos-library.spec.ts](packages/skins/skin-center/tests/macos-library.spec.ts)
- [packages/skins/skin-center/tests/pkg-extract.spec.ts](packages/skins/skin-center/tests/pkg-extract.spec.ts)
- [packages/skins/skin-center/tests/shell-rendering.spec.ts](packages/skins/skin-center/tests/shell-rendering.spec.ts)
- [packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx](packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx)
- [packages/skins/skin-center/tests/skin-runtime.spec.ts](packages/skins/skin-center/tests/skin-runtime.spec.ts)
- [packages/skins/skin-center/tests/wallpaper-panel.spec.tsx](packages/skins/skin-center/tests/wallpaper-panel.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper.spec.ts](packages/skins/skin-center/tests/wallpaper.spec.ts)
- [packages/skins/skin-center/tests/we-library.spec.ts](packages/skins/skin-center/tests/we-library.spec.ts)
- [packages/skins/skin-center/tests/we-player.spec.ts](packages/skins/skin-center/tests/we-player.spec.ts)
- [packages/skins/skin-center/tests/we-routes.spec.ts](packages/skins/skin-center/tests/we-routes.spec.ts)

</details>



This page (section 3.1) details the implementation and operational architecture of the Skin Runtime in the dsh-web monorepo, focusing on the core components enabling atomic skin switching without page reloads. It covers the skin-controller, shell-rendering adapter, decoration layers, boot process, semantic attribute adapter, backdrop scene for background blur, and the Wallpaper Engine integration with the background scope.

## Purpose and Scope

The Skin Runtime subsystem underpins the visual theming pipeline of dsh-web's Skin Center (`@linxin666/dsh-client-ui-skin-center`). Its main responsibilities are:

- Managing atomic "try-on" and "apply" transitions between skins seamlessly at runtime.
- Rendering skin stylesheets and shaders via an effect ledger to manage append-only DOM effects.
- Maintaining layered background rendering and blur effects via decoration layers and a backdrop scene.
- Adapting DOM elements semantically to stable "data-dsh-*" attributes for CSS targeting (semantic adapter).
- Integrating Wallpaper Engine wallpapers as dynamic backdrops behind the GUI.
- Bootstrapping and coordinating these components reliably with settings state, persistence, and user interaction.

This page explains the critical code entities, data flow, and control logic implemented to fulfill these responsibilities.

---

## 1. Skin Controller: Atomic Skin Switching Engine

The **skin-controller** is the core runtime manager enabling atomic switching between skins in the GUI with no page refresh. It is implemented in `src/client/runtime/skin-controller.ts`.

### Key Concepts

- **Atomic Switch**: Each skin switch (try-on or apply) follows a transactional approach where:
  1. The new skin is fetched and activated asynchronously.
  2. The new skin's stylesheet and background media are installed.
  3. The document's `html[data-dsh-skin="<id>"]` attribute is updated to activate the skin globally.
  4. The previous skin's effects are torn down idempotently.
- If the switch fails, previous skin remains intact.
- **Try-On Mode**: Temporary switch without persisting.
- **Apply Mode**: Switch that persists the selection back to the server.

### Core Class & API

- `createSkinController()` creates the controller object.
- The controller manages an internal `state` with:
  - `active`: currently applied skin id or null (official default).
  - `trying`: the id currently previewed in try-on mode or null.
  - `busy`: the id being switched to or null.
- Methods:
  - `tryOn(id: string | null, entry: ControllerSkinEntry | null)`: preview a skin or revert to default.
  - `apply()`: persist the current try-on skin as active.
  - `exitTryOn()`: revert try-on without persisting.
  - `getState()`: exposes current state snapshot.
  - `subscribe(listener)`: observer pattern for state changes.

### Effect Ledger Integration

- Switches use the **effect ledger** (`createEffectLedger`) to produce append-only side effects such as injecting stylesheets and DOM nodes.
- The ledger provides idempotent teardown of previous skins' DOM effects, ensuring exactly one active skin style at once.

### Skin Entry Representation

- Skins are catalog entries (`ControllerSkinEntry`) containing metadata and asset references.
- The skin-controller fetches and applies these assets dynamically.

### Data Flow for Switching

```mermaid
flowchart LR
  A[User triggers Try-On] -->|call| B[skinController.tryOn(id, entry)]
  B --> C[EffectLedger creates new effects]
  C --> D[Inject skin.css styles, background media]
  D --> E[Set html[data-dsh-skin=<id>]]
  D --> F[Teardown previous skin effects]
  E --> G[DOM reflects new skin]
  F --> G
  G --> H[skinController updates state.trying, state.active]
```

Sources: `src/client/runtime/skin-controller.ts`[1-183]()

---

## 2. Shell Rendering Adapter: CSS & Viewport Style Isolation

The **shell-rendering** adapter mediates the global styling environment for the skin runtime. Defined in `src/client/runtime/shell-rendering.ts`, it provides glue CSS to scope and stabilize layout during skin activation.

### Responsibilities

- Locks `html` and `body` viewport styles to occupy full viewport with no overflow that breaks layout or scroll.
- Applies `html[data-dsh-skin]` attribute scoping so skin styles apply only when active.
- Adjusts specific shell content areas to compensate for skin-induced style changes (e.g. composer placeholder text, sidebar fades).
- Provides an idempotent stylesheet injected per skin switch.

### Key APIs

- `installShellRenderingAdapter(doc: Document): () => void` installs the adapter styles and returns a teardown function.
- `shellRenderingCss(): string` returns the adapter CSS as a string.

### Example CSS Properties Set

- `overflow: hidden !important;`
- `height: 100% !important;`
- `width: 100% !important;`

### Data Flow

```mermaid
flowchart TD
  A[skin-controller activates skin] --> B[installShellRenderingAdapter(document)]
  B --> C[Inject shell-rendering CSS scoped to html[data-dsh-skin]]
  C --> D[Stabilizes layout and skin CSS application]
```

Sources: `src/client/runtime/shell-rendering.ts`[1-88]()

---

## 3. Decoration Layers: Background & Overlay Management

The **decoration-layers** module manages six fixed-position, non-interactive DOM layers to separate background images, blur effects, and overlays outside the main app root.

### Layers

- Background layer (with background media like skin background images)
- Top overlay layer (for UI overlays)
- Others for shadows, effects, etc.

These layers enable complex backdrop compositing separated from the main app content and allow GPU compositing isolation to improve performance.

### APIs

- `ensureDecorationLayers(doc: Document): DecorationLayers` ensures these layers exist idempotently, creating them if needed.
- `setLayerContent(layer: HTMLElement, nodes: Node[]): () => void` mounts content into a layer and returns a teardown.

### Performance Notes

- The background layer has `will-change: transform` to isolate rendering and avoid repaint flicker (#1013).
- Layers have `pointer-events: none` for non-interactive backgrounds.

### Diagram: Decoration Layers & Skin Runtime Integration

```mermaid
flowchart LR
  subgraph DocumentBody
    BLayer[Background Layer]
    TLayer[Top Overlay Layer]
    RootApp[App Root (id="root")]
  end

  SkinController -->|mounts| BLayer
  SkinController -->|mounts styles| RootApp
  RootApp -->|styled by| ShellRenderingAdapter
  BLayer -->|blurs, images| BackgroundMedia
  TLayer -->|UI overlays| UIElements
```

Sources: `src/client/runtime/decoration-layers.ts`[1-115](), `tests/skin-runtime.spec.ts`[1-86]()

---

## 4. Boot Process & Skin Runtime Store

The **boot.ts** module `src/client/runtime/boot.ts` orchestrates assembling the skin runtime components, managing the skin catalog, and connecting the controller with settings persistence.

### Skin Runtime Store

- Holds the skin catalog (all installed skins).
- Holds the `SkinController` instance.
- Provides runtime state subscription and lookup APIs.
- Implements live reconciliation on start to restore the active skin from the server.

### Boot Sequence

1. Initialize effect ledger.
2. Initialize skin controller with ledger.
3. Load and validate skin catalog.
4. Restore active skin from persistent store (`/api/skin-center/v2/active`).
5. Connect skin-controller to theme runtime and settings scopes.
6. Install shell rendering adapter.
7. Bind semantic adapter and decoration layers.
8. Launch wallpaper controller (layered below skins).
9. Expose store for the Skin Center card.

### Data Flow Diagram: Boot & Runtime Composition

```mermaid
flowchart LR
  subgraph Boot
    A[Load Skin Catalog]
    B[Create Effect Ledger]
    C[Create Skin Controller]
    D[Restore Active Skin State]
    E[Install Shell Rendering Adapter]
    F[Install Semantic Adapter]
    G[Ensure Decoration Layers]
    H[Create Wallpaper Controller]
    I[Publish Store & Controller]
  end

  A --> B --> C --> D --> E --> F --> G --> H --> I
```

Sources: `src/client/runtime/boot.ts`[1-200]()

---

## 5. Semantic Adapter: Stable DOM Data Attributes for CSS

The **semantic-adapter** (`src/client/runtime/semantic-adapter.ts`) tags DOM elements dynamically with semantic `data-dsh-*` attributes according to stable structure anchors of the DeepSeek shell DOM.

### Purpose

- Normalize and extend stable attribute hooks in the DOM for L2 skin CSS to target.
- Examples:
  - Mark sidebar with `data-dsh-surface="sidebar"`
  - Mark chat message rows with `data-dsh-part="message-row"`
  - Tag plugin root elements with `data-dsh-plugin="<pluginName>"`

### Implementation

- Uses a DOM mutation observer to watch for additions and apply semantic attributes dynamically.
- On start, scans existing DOM for relevant anchors and tags them.
- On stop, disconnects observer.

### Example Usage Flow

```mermaid
flowchart TD
  DOMChangeEvent --> SemanticAdapter[Mutation Observer]
  SemanticAdapter --> TagElements[data-dsh-* attributes added]
  TaggedElements --> CSSSelectors[Skin CSS selects by data-dsh-*]
```

Sources: `src/client/runtime/semantic-adapter.ts`[1-70](), `tests/skin-runtime.spec.ts`[70-127]()

---

## 6. Backdrop Scene: Background Blur Element Management

Backdrop scene logic manages the backdrop-filter element that applies Gaussian blur effects to the skin background and UI content separately.

### Background Blur Mechanics

- Controlled by per-state blur variables (empty conversation vs content present).
- Uses a dedicated DOM element layered just above the wallpaper and skin background.
- Updates dynamically on user configuration changes.
- Implemented in `src/client/runtime/backdrop-scene.ts`.

### Integration with Skin Runtime

- The backdrop scene is part of the decoration layers and activated only when skins that paint backgrounds are active.
- Supports dynamic opacity, blur radius, and live updates at runtime without reload.

Sources: `src/client/runtime/backdrop-scene.ts`[1-114](), `tests/background.spec.ts`()

---

## 7. Wallpaper Engine Integration

The skin runtime includes a **Wallpaper Engine bridge** which renders wallpapers from the user's local Wallpaper Engine library as backdrops behind the GUI.

### Wallpaper Controller

- Implemented in `src/client/wallpaper.ts`.
- Manages dynamic DOM layers:
  - `media layer`: video, iframe, or static image.
  - `scrim layer`: dimming veil over wallpaper.
- Supports render modes:
  - `live`: real-time video or iframe playback.
  - `frame`: static image snapshot for zero GPU cost.
- Controls wallpaper dimming, blur, opacity, audio, and sizing mode.
- Persists settings via `skin-wallpaper` namespace.
- Allows manual library folder additions.
- Syncs with wallpaper inventory routes on the host.

### Data Flow of Wallpaper Controller

```mermaid
flowchart LR
  SkinCenterCard --> WallpaperHandle
  WallpaperHandle --> WallpaperController
  WallpaperController --> DecorationLayers[Mount media + scrim layers]
  WallpaperController --> SettingsScope[Persist wallpaper settings]
  WallpaperController --> UserInput[Dim, blur, sound controls]
```

### Testing

The wallpaper controller is unit-tested under jsdom for layer mounting, setting behaviors, and restoration logic.

Sources:  
`src/client/wallpaper.ts`[1-300](),  
`tests/wallpaper.spec.ts`[1-188]()

---

## Summary & Runtime Relationships

Below is a system class diagram mapping the natural language subsystem names to main code entities:

```mermaid
classDiagram
  SkinController <|-- EffectLedger : manages
  SkinController : +tryOn(id, entry)
  SkinController : +apply()
  SkinController : +exitTryOn()
  SkinController : +subscribe(listener)

  EffectLedger : +installEffect(fn)
  EffectLedger : +teardownEffect(fn)

  ShellRenderingAdapter : +installShellRenderingAdapter(doc)
  ShellRenderingAdapter : +shellRenderingCss()

  DecorationLayers : +ensureDecorationLayers(doc)
  DecorationLayers : +setLayerContent(layer, nodes)

  SemanticAdapter : +createSemanticAdapter(doc)
  SemanticAdapter : +start()
  SemanticAdapter : +stop()

  BackdropScene : manages blur element state

  WallpaperController : manages wallpaper DOM layers
  WallpaperController : +applySelection(descriptor)
  WallpaperController : +setDim(value)

  BootSkinRuntime : coordinates SkinController, EffectLedger, ShellRenderingAdapter,
                   DecorationLayers, SemanticAdapter, WallpaperController

  SkinCenterCard --> SkinController
  SkinCenterCard --> WallpaperController
  SkinCenterCard --> CustomThemeController
  SkinCenterCard --> BackgroundController

  BackgroundController --> BackdropScene
```

---

### References Summary

| Component              | File Path / Lines |
|------------------------|-------------------|
| Skin Controller        | `src/client/runtime/skin-controller.ts:1-183` |
| Shell Rendering Adapter| `src/client/runtime/shell-rendering.ts:1-88` |
| Decoration Layers      | `src/client/runtime/decoration-layers.ts:1-115` <br> `tests/skin-runtime.spec.ts:1-86` |
| Boot Process           | `src/client/runtime/boot.ts:1-200` |
| Semantic Adapter       | `src/client/runtime/semantic-adapter.ts:1-70` <br> `tests/skin-runtime.spec.ts:70-127` |
| Backdrop Scene         | `src/client/runtime/backdrop-scene.ts:1-114` |
| Wallpaper Controller   | `src/client/wallpaper.ts:1-300` <br> `tests/wallpaper.spec.ts:1-188` |
| Skin Center Card (usage)| `src/client/SkinCenter.tsx:1-143` |
| Skin Center index (boot entry) | `src/client/index.ts:1-147` |

---

This concludes the detailed technical documentation on the Skin Runtime and its atomic switching mechanism within dsh-web. The described architecture enables seamless, rollback-safe skin transitions and dynamic theming layered with Wallpaper Engine backdrops, providing a rich and flexible visual customization platform.

---

# Page: Skin Center Host APIs & Repository

# Skin Center Host APIs & Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-market/README.i18n.yaml](packages/dsh-market/README.i18n.yaml)
- [packages/dsh-market/README.md](packages/dsh-market/README.md)
- [packages/dsh-market/README.zh.md](packages/dsh-market/README.zh.md)
- [packages/dsh-market/lib/index.js](packages/dsh-market/lib/index.js)
- [packages/dsh-market/src/client/index.ts](packages/dsh-market/src/client/index.ts)
- [packages/dsh-market/src/routes.ts](packages/dsh-market/src/routes.ts)
- [packages/dsh-market/tests/client-apply.spec.tsx](packages/dsh-market/tests/client-apply.spec.tsx)
- [packages/dsh-market/tests/routes.spec.ts](packages/dsh-market/tests/routes.spec.ts)
- [packages/skins/skin-center/src/harness-home.ts](packages/skins/skin-center/src/harness-home.ts)
- [packages/skins/skin-center/src/http-utils.ts](packages/skins/skin-center/src/http-utils.ts)
- [packages/skins/skin-center/src/legacy-bridge.ts](packages/skins/skin-center/src/legacy-bridge.ts)
- [packages/skins/skin-center/src/provenance.ts](packages/skins/skin-center/src/provenance.ts)
- [packages/skins/skin-center/src/routes-v2.ts](packages/skins/skin-center/src/routes-v2.ts)
- [packages/skins/skin-center/src/skin-repo.ts](packages/skins/skin-center/src/skin-repo.ts)
- [packages/skins/skin-center/tests/catalog-cache.spec.ts](packages/skins/skin-center/tests/catalog-cache.spec.ts)
- [packages/skins/skin-center/tests/legacy-bridge.spec.ts](packages/skins/skin-center/tests/legacy-bridge.spec.ts)
- [packages/skins/skin-center/tests/routes-v2.spec.ts](packages/skins/skin-center/tests/routes-v2.spec.ts)
- [packages/skins/skin-center/tests/skin-repo.spec.ts](packages/skins/skin-center/tests/skin-repo.spec.ts)

</details>



This page details the host-side APIs and repository mechanisms for the Skin Center plugin. It covers the `routes-v2` for serving skin assets, the `skin-repo` for discovering and managing skins, the `provenance` system for verifying skin integrity, the catalog cache for performance, the `legacy-bridge` for migrating old skin configurations, and `harness-home` resolution.

## Skin Center V2 Host Routes

The `routes-v2.ts` file defines the HTTP endpoints for the Skin Center, primarily for serving skin assets and managing the active skin selection. These routes are designed for read-only asset serving and a single write endpoint for active skin selection, with the actual skin switch happening client-side for atomic swaps without page reloads [packages/skins/skin-center/src/routes-v2.ts:1-6]().

All endpoints are prefixed with `/api/skin-center/v2` [packages/skins/skin-center/src/routes-v2.ts:40]().

### Endpoints

*   **`GET /catalog`**: Returns a snapshot of the installed skins and any diagnostic information [packages/skins/skin-center/src/routes-v2.ts:8](). This includes both built-in and user-installed skins, filtered to only show those that are "shipped" or user-installed [packages/skins/skin-center/src/routes-v2.ts:144-145]().
*   **`GET /skins/<id>/stylesheet`**: Serves the transformed and scoped `skin.css` for a given skin ID [packages/skins/skin-center/src/routes-v2.ts:9](). The CSS passes through a safety pipeline to ensure it's force-scoped under `html[data-dsh-skin="<id>"]` and adheres to a whitelist [packages/skins/skin-center/src/routes-v2.ts:16-17]().
*   **`GET /skins/<id>/patches`**: Serves transformed and scoped `patches.css` for a given skin ID. Returns 404 if absent [packages/skins/skin-center/src/routes-v2.ts:10]().
*   **`GET /skins/<id>/hooks.mjs`**: Serves the `hooks.mjs` file verbatim. This file is trusted and served for built-in skins or byte-verified official market installs [packages/skins/skin-center/src/routes-v2.ts:11,18-21]().
*   **`GET /skins/<id>/assets/<path>`**: Serves static assets from within the skin directory, including `preview/` assets [packages/skins/skin-center/src/routes-v2.ts:12]().
*   **`GET /active`**: Returns the persisted active skin ID and background preferences [packages/skins/skin-center/src/routes-v2.ts:13]().
*   **`POST /active`**: Persists the active skin ID and/or background preferences. This endpoint is protected by a same-origin fence [packages/skins/skin-center/src/routes-v2.ts:14]().

### CSS Transformation and Safety

The `serveStylesheet` function handles the transformation and serving of CSS files [packages/skins/skin-center/src/routes-v2.ts:83-113](). It uses `transformSkinCss` from `core/css-safety/transform.ts` to apply scoping and safety checks [packages/skins/skin-center/src/routes-v2.ts:98](). If a `SkinCssSafetyError` occurs, it returns a 422 status with violation details [packages/skins/skin-center/src/routes-v2.ts:107-109]().

### Same-Origin Fence

The `POST /active` endpoint uses `requireSameOrigin` [packages/skins/skin-center/src/routes-v2.ts:14](), defined in `http-utils.ts`, to prevent Cross-Site Request Forgery (CSRF) attacks [packages/skins/skin-center/src/http-utils.ts:3-5](). This function checks `Sec-Fetch-Site` and `Origin` headers to ensure the request originates from the same site [packages/skins/skin-center/src/http-utils.ts:34-39]().

```mermaid
graph TD
    A[Client Request] --> B{Path: /api/skin-center/v2/...};
    B -- GET /catalog --> C[loadSkinCatalog()];
    B -- GET /skins/<id>/stylesheet --> D[serveStylesheet()];
    B -- GET /skins/<id>/patches --> D;
    B -- GET /skins/<id>/hooks.mjs --> E[serveAsset() for hooks.mjs];
    B -- GET /skins/<id>/assets/<path> --> F[serveAsset() for static assets];
    B -- GET /active --> G[readActiveState()];
    B -- POST /active --> H{requireSameOrigin()};
    H -- Valid --> I[readJsonBody() & writeActiveState()];
    H -- Invalid --> J[403 Forbidden];

    C --> K[Catalog Snapshot (JSON)];
    D --> L[Transformed & Scoped CSS];
    E --> M[hooks.mjs (verbatim)];
    F --> N[Static Asset];
    G --> O[Active Skin ID + Background (JSON)];
    I --> P[Success (JSON)];

    subgraph "CSS Safety Pipeline"
        D --> D1[transformSkinCss()];
        D1 -- Success --> L;
        D1 -- SkinCssSafetyError --> Q[422 Unprocessable Entity];
    end

    subgraph "File Serving"
        E --> E1[resolveInsideSkin()];
        F --> F1[resolveInsideSkin()];
        E1 -- existsSync() --> M;
        F1 -- existsSync() --> N;
        E1 -- not found --> R[404 Not Found];
        F1 -- not found --> R;
    end
```
**Diagram: Skin Center V2 API Request Flow**
Sources: [packages/skins/skin-center/src/routes-v2.ts:1-156](), [packages/skins/skin-center/src/http-utils.ts:3-46]()

## Skin Repository

The `skin-repo.ts` file manages the discovery and validation of skin asset directories [packages/skins/skin-center/src/skin-repo.ts:1-3](). It supports a dual-source discovery mechanism: `user` skins and `builtin` skins [packages/skins/skin-center/src/skin-repo.ts:6-7]().

### Skin Sources

*   **`user`**: Skins located in `$DSH_HOME/skins/<id>/` [packages/skins/skin-center/src/skin-repo.ts:6](). These are typically community or locally dropped skins. The `userSkinsDir` function resolves this path, respecting `DSH_SKINS_HOME` and `DSH_SKINS_DIR` environment variables [packages/skins/skin-center/src/skin-repo.ts:123-129]().
*   **`builtin`**: Skins shipped within the `skin-center` package itself, under `skins/<id>/` [packages/skins/skin-center/src/skin-repo.ts:7](). The `builtinSkinsDir` function determines this path [packages/skins/skin-center/src/skin-repo.ts:93-96]().

User directories with the same ID shadow built-in ones, allowing community skins to override bundled ones [packages/skins/skin-center/src/skin-repo.ts:10-12]().

### Catalog Loading and Validation

The `loadSkinCatalog` function performs the discovery and validation [packages/skins/skin-center/src/skin-repo.ts:85](). It returns an immutable `SkinCatalog` snapshot containing `SkinCatalogEntry` objects for valid skins and `SkinCatalogDiagnostic` objects for invalid ones [packages/skins/skin-center/src/skin-repo.ts:86-90]().

Skins are validated using `validateSkinManifestV2` [packages/skins/skin-center/src/skin-repo.ts:33](). Directories with invalid `skin.json` files are excluded from the catalog and reported as diagnostics [packages/skins/skin-center/src/skin-repo.ts:14-15]().

The catalog scan is memoized based on fingerprints of the `builtinDir` and `userDir` to avoid redundant rescans [packages/skins/skin-center/src/skin-repo.ts:23-26]().

### `shippedSkinIds`

This function identifies which built-in skins are actually shipped with the npm package by inspecting the `files` whitelist in `package.json` [packages/skins/skin-center/src/skin-repo.ts:99-119](). This distinguishes between skins present in the source repository and those included in the distributed package.

```mermaid
graph TD
    A[Start] --> B{loadSkinCatalog()};
    B --> C[Resolve builtinSkinsDir];
    B --> D[Resolve userSkinsDir];
    C --> C1[Scan Built-in Skin Directories];
    D --> D1[Scan User Skin Directories];
    C1 --> C2{Read skin.json};
    D1 --> D2{Read skin.json};
    C2 -- Valid --> C3[ValidateSkinManifestV2];
    D2 -- Valid --> D3[ValidateSkinManifestV2];
    C2 -- Invalid --> C4[Add Diagnostic];
    D2 -- Invalid --> D4[Add Diagnostic];
    C3 --> C5[Create SkinCatalogEntry (builtin)];
    D3 --> D5[Create SkinCatalogEntry (user)];
    C5 & D5 --> F{Check for User Shadowing Built-in};
    F -- User skin shadows --> G[Add User Skin, Add Warning to Built-in];
    F -- No shadowing --> H[Add Skin];
    G & H --> I[Collect Valid Skins];
    C4 & D4 --> J[Collect Diagnostics];
    I & J --> K[Sort Skins by Order then ID];
    K --> L[Return SkinCatalog Snapshot];
```
**Diagram: Skin Catalog Loading Flow**
Sources: [packages/skins/skin-center/src/skin-repo.ts:1-129](), [packages/skins/skin-center/src/skin-repo.ts:131-139]()

## Provenance and Integrity

The `provenance.ts` file, along with related functions in `skin-repo.ts`, handles the integrity verification and provenance tracking of skins, especially for `hooks.mjs` files.

### `MARKET_PROVENANCE_FILENAME`

This constant defines the filename `dsh-market.provenance.json` [packages/skins/skin-center/src/provenance.ts:16](). This file is written into every installed asset directory by the market installer and contains SHA256 hashes of installed files, pinned to `https://dsh-market.com` [packages/dsh-market/README.md:87-89]().

### Hooks Trust

The `hooks.mjs` file is served verbatim and is considered highly sensitive [packages/skins/skin-center/src/routes-v2.ts:18-19](). For user-installed skins, the `marketHooksTrust` function determines if the hooks can be trusted [packages/skins/skin-center/src/skin-repo.ts:150-165](). Trust is granted if:
1.  The `skin.json` and `hooks.mjs` hash-match recorded provenance from the official market (`verifyMarketProvenance`) [packages/skins/skin-center/src/skin-repo.ts:156]().
2.  For historical Workshop installs, if both files match the generated reviewed identity (`verifyReviewedLegacyHooks`) [packages/skins/skin-center/src/skin-repo.ts:157]().

Built-in skins are trusted by their origin and do not undergo this verification [packages/skins/skin-center/src/skin-repo.ts:165](). The `canServeSkinHooks` function provides a runtime check against the current on-disk bytes [packages/skins/skin-center/src/skin-repo.ts:168-169]().

### Skin Integrity Verification and Repair

Functions like `verifySkinIntegrity`, `verifyAllSkinsIntegrity`, `repairSkinFromMarket`, and `verifyAndRepairAllSkins` are used to check and fix issues with skin installations [packages/skins/skin-center/src/skin-repo.ts:38-45](). This ensures that installed skins are not tampered with and can be restored if necessary.

## Catalog Cache

The `loadSkinCatalog` function implements a caching mechanism. It memoizes catalog scans based on a cheap fingerprint of the `builtinDir` and `userDir` roots (skin directory names plus `skin.json` stat) [packages/skins/skin-center/src/skin-repo.ts:23-26](). This means that client requests will reuse a previously generated catalog snapshot until the underlying file system changes, avoiding redundant and expensive rescans.

## Legacy Bridge

The `legacy-bridge.ts` file provides a one-shot migration path for older `dsh-skin` configurations [packages/skins/skin-center/src/legacy-bridge.ts:1-3]().

### Migration Process

On the first v2 boot, `migrateLegacySelection` is called [packages/skins/skin-center/src/legacy-bridge.ts:200](). It performs the following steps:
1.  Reads the active skin ID from the retired `dsh-skin` managed section within `cordis.patch.yml` [packages/skins/skin-center/src/legacy-bridge.ts:3-5,164-169]().
2.  Migrates this active ID into the new v2 selection store (`skin-center-active.json`) [packages/skins/skin-center/src/legacy-bridge.ts:5-6,200]().
3.  Strips the managed/legacy skin rows from `cordis.patch.yml` using `stripLegacySkinState` [packages/skins/skin-center/src/legacy-bridge.ts:6-8,155-156](). This ensures the old bundle is no longer loaded on subsequent boots.

The migration is a no-op on subsequent runs if the v2 selection store already exists or if the patch has already been cleaned [packages/skins/skin-center/tests/legacy-bridge.spec.ts:155-161,179-186]().

### `cordis.patch.yml` Manipulation

The `legacy-bridge.ts` module includes functions for manipulating the `cordis.patch.yml` file:
*   `stripManaged`: Removes all "dsh-skin managed" sections from the patch file [packages/skins/skin-center/src/legacy-bridge.ts:73-81]().
*   `stripLegacySkinRows`: Removes legacy hand-written skin insert rows [packages/skins/skin-center/src/legacy-bridge.ts:123-147]().
*   `stripEmptyPatchList`: Drops bare top-level empty flow lists [packages/skins/skin-center/src/legacy-bridge.ts:150-151]().
*   `stripLegacySkinState`: Combines the above to perform a full legacy cleanup [packages/skins/skin-center/src/legacy-bridge.ts:155-156]().

The `writePatchAtomic` function ensures that updates to `cordis.patch.yml` are atomic, preventing data corruption in case of crashes [packages/skins/skin-center/src/legacy-bridge.ts:33-62]().

```mermaid
graph TD
    A[DSH Host Boot] --> B{Is v2 active state present?};
    B -- No --> C{Is cordis.patch.yml present?};
    C -- Yes --> D[Read cordis.patch.yml];
    D --> E[readLegacyActiveId(patch, knownIds)];
    E -- Found ID --> F[writeActiveSelection(id)];
    E -- Not Found --> G[No legacy active skin];
    F & G --> H[stripLegacySkinState(patch)];
    H --> I[writePatchAtomic(patchPath, cleanedPatch)];
    I --> J[Migration Complete];
    B -- Yes --> J;
    C -- No --> J;
```
**Diagram: Legacy Skin Selection Migration Flow**
Sources: [packages/skins/skin-center/src/legacy-bridge.ts:1-274](), [packages/skins/skin-center/tests/legacy-bridge.spec.ts:1-188]()

## Harness Home Resolution

The `harness-home.ts` file provides functions for resolving the DeepSeek Harness (DSH) home directory. This is crucial for locating user-specific data, including user-installed skins.

*   `resolveHarnessHome`: This function resolves the DSH home directory. It prioritizes the `DSH_HOME` environment variable. If not set, it falls back to a platform-specific default (e.g., `~/.dsh` on POSIX systems) [packages/skins/skin-center/src/harness-home.ts:1-10]().
*   `resolveHarnessPaths`: This function returns an object containing various resolved paths within the DSH home, including the `cordisPatchPath` [packages/skins/skin-center/src/harness-home.ts:12-20]().

The `dsh-market` package also includes a `dsh-home.ts` module with similar logic for resolving `DSH_HOME` [packages/dsh-market/lib/index.js:48-81](). This ensures consistency across different parts of the DSH ecosystem.

Sources: [packages/skins/skin-center/src/routes-v2.ts:1-156](), [packages/skins/skin-center/src/http-utils.ts:1-69](), [packages/skins/skin-center/src/legacy-bridge.ts:1-274](), [packages/skins/skin-center/tests/legacy-bridge.spec.ts:1-188](), [packages/skins/skin-center/src/skin-repo.ts:1-514](), [packages/skins/skin-center/tests/routes-v2.spec.ts:1-168](), [packages/skins/skin-center/tests/skin-repo.spec.ts:1-158](), [packages/skins/skin-center/src/provenance.ts:16](), [packages/dsh-market/README.md:87-89](), [packages/dsh-market/lib/index.js:48-81](), [packages/skins/skin-center/src/harness-home.ts:1-20]()

---

# Page: Skin Authoring, CSS Safety & Built-in Skins

# 3.3 Skin Authoring, CSS Safety & Built-in Skins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-26-orca-link-mount-binding-scope.i18n.yaml](.agents/notes/implemented/bug-fix/2026-08-26-orca-link-mount-binding-scope.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-08-26-orca-link-mount-binding-scope.md](.agents/notes/implemented/bug-fix/2026-08-26-orca-link-mount-binding-scope.md)
- [.agents/notes/implemented/bug-fix/2026-08-26-orca-link-mount-binding-scope.zh.md](.agents/notes/implemented/bug-fix/2026-08-26-orca-link-mount-binding-scope.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-03-blue-fantasy-backdrop-filter-perf.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-03-blue-fantasy-backdrop-filter-perf.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-03-blue-fantasy-backdrop-filter-perf.md](.agents/notes/implemented/bug-fix/2026-09-03-blue-fantasy-backdrop-filter-perf.md)
- [.agents/notes/implemented/bug-fix/2026-09-03-blue-fantasy-backdrop-filter-perf.zh.md](.agents/notes/implemented/bug-fix/2026-09-03-blue-fantasy-backdrop-filter-perf.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-orca-link-brand-new-session-click.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-orca-link-brand-new-session-click.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-orca-link-brand-new-session-click.md](.agents/notes/implemented/bug-fix/2026-09-10-orca-link-brand-new-session-click.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-orca-link-brand-new-session-click.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-orca-link-brand-new-session-click.zh.md)
- [.agents/notes/implemented/simplification/2026-08-27-orca-status-character-dead-write-surfaces.i18n.yaml](.agents/notes/implemented/simplification/2026-08-27-orca-status-character-dead-write-surfaces.i18n.yaml)
- [.agents/notes/implemented/simplification/2026-08-27-orca-status-character-dead-write-surfaces.md](.agents/notes/implemented/simplification/2026-08-27-orca-status-character-dead-write-surfaces.md)
- [.agents/notes/implemented/simplification/2026-08-27-orca-status-character-dead-write-surfaces.zh.md](.agents/notes/implemented/simplification/2026-08-27-orca-status-character-dead-write-surfaces.zh.md)
- [docs/archive/2026-09-10-blue-fantasy-readability/after.png](docs/archive/2026-09-10-blue-fantasy-readability/after.png)
- [docs/archive/2026-09-10-blue-fantasy-readability/before.png](docs/archive/2026-09-10-blue-fantasy-readability/before.png)
- [docs/archive/2026-09-11-blue-fantasy-alpha-nav/dark.png](docs/archive/2026-09-11-blue-fantasy-alpha-nav/dark.png)
- [docs/archive/2026-09-11-blue-fantasy-alpha-nav/light.png](docs/archive/2026-09-11-blue-fantasy-alpha-nav/light.png)
- [docs/archive/pr-evidence/issue-924/mint-tooltip-contrast.png](docs/archive/pr-evidence/issue-924/mint-tooltip-contrast.png)
- [docs/pr-evidence/miku-mecha-chat-dark.png](docs/pr-evidence/miku-mecha-chat-dark.png)
- [docs/pr-evidence/miku-mecha-chat-light.png](docs/pr-evidence/miku-mecha-chat-light.png)
- [docs/pr-evidence/miku-mecha-hero-dark.png](docs/pr-evidence/miku-mecha-hero-dark.png)
- [docs/pr-evidence/miku-mecha-hero-light.png](docs/pr-evidence/miku-mecha-hero-light.png)
- [docs/pr-evidence/miku-mecha-settings-dark.png](docs/pr-evidence/miku-mecha-settings-dark.png)
- [docs/pr-evidence/miku-mecha-settings-light.png](docs/pr-evidence/miku-mecha-settings-light.png)
- [docs/pr-evidence/miku-workspace-sync-dark.png](docs/pr-evidence/miku-workspace-sync-dark.png)
- [docs/pr-evidence/miku-workspace-sync-light.png](docs/pr-evidence/miku-workspace-sync-light.png)
- [docs/pr-evidence/pink-sakura-glass-dark.png](docs/pr-evidence/pink-sakura-glass-dark.png)
- [docs/pr-evidence/pink-sakura-glass-light.png](docs/pr-evidence/pink-sakura-glass-light.png)
- [market/dist/assets/skins/blue-fantasy.zip](market/dist/assets/skins/blue-fantasy.zip)
- [market/dist/assets/skins/blue-fantasy/patches.css](market/dist/assets/skins/blue-fantasy/patches.css)
- [market/dist/assets/skins/ice-princess.zip](market/dist/assets/skins/ice-princess.zip)
- [market/dist/assets/skins/ice-princess/patches.css](market/dist/assets/skins/ice-princess/patches.css)
- [market/dist/assets/skins/ice-princess/skin.css](market/dist/assets/skins/ice-princess/skin.css)
- [market/dist/assets/skins/maid-atelier.zip](market/dist/assets/skins/maid-atelier.zip)
- [market/dist/assets/skins/maid-atelier/hooks.mjs](market/dist/assets/skins/maid-atelier/hooks.mjs)
- [market/dist/assets/skins/maid-atelier/patches.css](market/dist/assets/skins/maid-atelier/patches.css)
- [market/dist/assets/skins/maid-atelier/skin.json](market/dist/assets/skins/maid-atelier/skin.json)
- [market/dist/assets/skins/miku.zip](market/dist/assets/skins/miku.zip)
- [market/dist/assets/skins/miku/patches.css](market/dist/assets/skins/miku/patches.css)
- [market/dist/assets/skins/miku/preview/dark.jpg](market/dist/assets/skins/miku/preview/dark.jpg)
- [market/dist/assets/skins/miku/preview/light.jpg](market/dist/assets/skins/miku/preview/light.jpg)
- [market/dist/assets/skins/miku/skin.css](market/dist/assets/skins/miku/skin.css)
- [market/dist/assets/skins/miku/skin.json](market/dist/assets/skins/miku/skin.json)
- [market/dist/assets/skins/orca-link.zip](market/dist/assets/skins/orca-link.zip)
- [market/dist/assets/skins/orca-link/hooks.mjs](market/dist/assets/skins/orca-link/hooks.mjs)
- [market/dist/assets/skins/orca-link/patches.css](market/dist/assets/skins/orca-link/patches.css)
- [market/dist/assets/skins/phoebe-atelier.zip](market/dist/assets/skins/phoebe-atelier.zip)
- [market/dist/assets/skins/phoebe-atelier/LICENSE](market/dist/assets/skins/phoebe-atelier/LICENSE)
- [market/dist/assets/skins/phoebe-atelier/NOTICE](market/dist/assets/skins/phoebe-atelier/NOTICE)
- [market/dist/assets/skins/phoebe-atelier/hooks.mjs](market/dist/assets/skins/phoebe-atelier/hooks.mjs)
- [market/dist/assets/skins/phoebe-atelier/preview/dark.jpg](market/dist/assets/skins/phoebe-atelier/preview/dark.jpg)
- [market/dist/assets/skins/phoebe-atelier/preview/light.jpg](market/dist/assets/skins/phoebe-atelier/preview/light.jpg)
- [market/dist/assets/skins/phoebe-atelier/skin.css](market/dist/assets/skins/phoebe-atelier/skin.css)
- [market/dist/assets/skins/whalechan-harness.zip](market/dist/assets/skins/whalechan-harness.zip)
- [market/dist/tryon-assets/skins/blue-fantasy/patches.css](market/dist/tryon-assets/skins/blue-fantasy/patches.css)
- [market/dist/tryon-assets/skins/ice-princess/patches.css](market/dist/tryon-assets/skins/ice-princess/patches.css)
- [market/dist/tryon-assets/skins/ice-princess/skin.css](market/dist/tryon-assets/skins/ice-princess/skin.css)
- [market/dist/tryon-assets/skins/maid-atelier/patches.css](market/dist/tryon-assets/skins/maid-atelier/patches.css)
- [market/dist/tryon-assets/skins/miku/patches.css](market/dist/tryon-assets/skins/miku/patches.css)
- [market/dist/tryon-assets/skins/miku/skin.css](market/dist/tryon-assets/skins/miku/skin.css)
- [market/dist/tryon-assets/skins/orca-link/patches.css](market/dist/tryon-assets/skins/orca-link/patches.css)
- [market/dist/tryon-assets/skins/phoebe-atelier/skin.css](market/dist/tryon-assets/skins/phoebe-atelier/skin.css)
- [packages/skins/skin-center/contracts/README.md](packages/skins/skin-center/contracts/README.md)
- [packages/skins/skin-center/contracts/official-tokens-v1.json](packages/skins/skin-center/contracts/official-tokens-v1.json)
- [packages/skins/skin-center/skins/blue-fantasy/patches.css](packages/skins/skin-center/skins/blue-fantasy/patches.css)
- [packages/skins/skin-center/skins/ice-princess/patches.css](packages/skins/skin-center/skins/ice-princess/patches.css)
- [packages/skins/skin-center/skins/ice-princess/skin.css](packages/skins/skin-center/skins/ice-princess/skin.css)
- [packages/skins/skin-center/skins/maid-atelier/hooks.mjs](packages/skins/skin-center/skins/maid-atelier/hooks.mjs)
- [packages/skins/skin-center/skins/maid-atelier/patches.css](packages/skins/skin-center/skins/maid-atelier/patches.css)
- [packages/skins/skin-center/skins/maid-atelier/skin.css](packages/skins/skin-center/skins/maid-atelier/skin.css)
- [packages/skins/skin-center/skins/maid-atelier/skin.json](packages/skins/skin-center/skins/maid-atelier/skin.json)
- [packages/skins/skin-center/skins/miku/assets/miku-art-light.jpg](packages/skins/skin-center/skins/miku/assets/miku-art-light.jpg)
- [packages/skins/skin-center/skins/miku/assets/miku-art.webp](packages/skins/skin-center/skins/miku/assets/miku-art.webp)
- [packages/skins/skin-center/skins/miku/hooks.mjs](packages/skins/skin-center/skins/miku/hooks.mjs)
- [packages/skins/skin-center/skins/miku/patches.css](packages/skins/skin-center/skins/miku/patches.css)
- [packages/skins/skin-center/skins/miku/preview/dark.jpg](packages/skins/skin-center/skins/miku/preview/dark.jpg)
- [packages/skins/skin-center/skins/miku/preview/light.jpg](packages/skins/skin-center/skins/miku/preview/light.jpg)
- [packages/skins/skin-center/skins/miku/skin.css](packages/skins/skin-center/skins/miku/skin.css)
- [packages/skins/skin-center/skins/miku/skin.json](packages/skins/skin-center/skins/miku/skin.json)
- [packages/skins/skin-center/skins/mint/skin.css](packages/skins/skin-center/skins/mint/skin.css)
- [packages/skins/skin-center/skins/mint/skin.json](packages/skins/skin-center/skins/mint/skin.json)
- [packages/skins/skin-center/skins/orca-link/hooks.mjs](packages/skins/skin-center/skins/orca-link/hooks.mjs)
- [packages/skins/skin-center/skins/orca-link/patches.css](packages/skins/skin-center/skins/orca-link/patches.css)
- [packages/skins/skin-center/skins/phoebe-atelier/LICENSE](packages/skins/skin-center/skins/phoebe-atelier/LICENSE)
- [packages/skins/skin-center/skins/phoebe-atelier/NOTICE](packages/skins/skin-center/skins/phoebe-atelier/NOTICE)
- [packages/skins/skin-center/skins/phoebe-atelier/hooks.mjs](packages/skins/skin-center/skins/phoebe-atelier/hooks.mjs)
- [packages/skins/skin-center/skins/phoebe-atelier/preview/dark.jpg](packages/skins/skin-center/skins/phoebe-atelier/preview/dark.jpg)
- [packages/skins/skin-center/skins/phoebe-atelier/skin.css](packages/skins/skin-center/skins/phoebe-atelier/skin.css)
- [packages/skins/skin-center/skins/pink-sakura/LICENSE](packages/skins/skin-center/skins/pink-sakura/LICENSE)
- [packages/skins/skin-center/skins/pink-sakura/README.md](packages/skins/skin-center/skins/pink-sakura/README.md)
- [packages/skins/skin-center/skins/pink-sakura/README.zh.md](packages/skins/skin-center/skins/pink-sakura/README.zh.md)
- [packages/skins/skin-center/skins/pink-sakura/assets/paw.png](packages/skins/skin-center/skins/pink-sakura/assets/paw.png)
- [packages/skins/skin-center/skins/pink-sakura/skin.css](packages/skins/skin-center/skins/pink-sakura/skin.css)
- [packages/skins/skin-center/skins/pink-sakura/skin.json](packages/skins/skin-center/skins/pink-sakura/skin.json)
- [packages/skins/skin-center/src/core/css-safety/fallback.ts](packages/skins/skin-center/src/core/css-safety/fallback.ts)
- [packages/skins/skin-center/src/core/css-safety/official-tokens.generated.ts](packages/skins/skin-center/src/core/css-safety/official-tokens.generated.ts)
- [packages/skins/skin-center/src/core/css-safety/token-audit.ts](packages/skins/skin-center/src/core/css-safety/token-audit.ts)
- [packages/skins/skin-center/src/core/css-safety/transform.ts](packages/skins/skin-center/src/core/css-safety/transform.ts)
- [packages/skins/skin-center/src/reviewed-hooks.generated.ts](packages/skins/skin-center/src/reviewed-hooks.generated.ts)
- [packages/skins/skin-center/tests/builtin-skins.spec.ts](packages/skins/skin-center/tests/builtin-skins.spec.ts)
- [packages/skins/skin-center/tests/css-safety.spec.ts](packages/skins/skin-center/tests/css-safety.spec.ts)
- [packages/skins/skin-center/tests/ice-princess-popup-active.spec.ts](packages/skins/skin-center/tests/ice-princess-popup-active.spec.ts)
- [packages/skins/skin-center/tests/miku-hooks.spec.ts](packages/skins/skin-center/tests/miku-hooks.spec.ts)
- [packages/skins/skin-center/tests/orca-link-hit-targets.spec.ts](packages/skins/skin-center/tests/orca-link-hit-targets.spec.ts)
- [packages/skins/skin-center/tests/orca-link-hooks.spec.ts](packages/skins/skin-center/tests/orca-link-hooks.spec.ts)
- [scripts/capture-previews](scripts/capture-previews)
- [scripts/dsh-skin](scripts/dsh-skin)
- [scripts/dsh-skin-migrate-v2.mjs](scripts/dsh-skin-migrate-v2.mjs)
- [scripts/dsh-skin-migrate-v2.test.mjs](scripts/dsh-skin-migrate-v2.test.mjs)
- [scripts/dsh-skin-new](scripts/dsh-skin-new)
- [scripts/dsh-skin.test.mjs](scripts/dsh-skin.test.mjs)
- [scripts/official-tokens-snapshot.mjs](scripts/official-tokens-snapshot.mjs)

</details>



This section describes the technical details of the DSH Web skin authoring system, covering the `dsh-skin` CLI tool, the CSS safety transform and token audit subsystem, the semantic attribute contract for skin selectors, the set of reviewed skin hooks for trusted skins, and the repository of built-in official skins (such as mint, miku, maid-atelier, blue-fantasy, orca-link, pink-sakura, ice-princess, and phoebe-atelier).

---

## Overview & Purpose

The skin system in DSH Web enables modular, themeable visual layers termed "skins" which can be authored, validated, installed, switched, and audited securely. The core components covered here are:

- The **`dsh-skin` CLI** for skin lifecycle operations (validation, installation, activation, uninstallation, listing).
- The **CSS Safety Transform & Token Audit** pipeline that enforces strict scoping, usage constraints, and warns on stylistic contract gaps, protecting the application from unsafe or conflicting CSS injections.
- The **Semantic Attribute Contract** that defines the scoping and structural rules for skin CSS selectors and tokens.
- A registry of **Reviewed Hooks** for officially trusted skins which contain executable client-side hooks.
- The source and packaging of several **Built-in Skins**, forming the default visual themes and illustration basis for the DSH Web GUI.

---

## 1. dsh-skin CLI: Skin Lifecycle Tooling

The `dsh-skin` command-line interface is a core tooling utility to manage skins on a developer or user machine. It operates asynchronously and leverages the skin-center package library for validation and transformations. This CLI operates purely on disk assets and state files and does not alter any Cordis patch manifests directly. Skin switching at runtime is atomic and handled by the skin controller in the client UI, with selections persisted for the next GUI load.

### Supported Commands
- `validate <dir>`  
  Validates the skin directory against the v2 skin manifest and CSS contract.  
- `install <dir> [--force] [--allow-hooks]`  
  Validates, then copies the skin into the user skin storage location `$DSH_HOME/skins/<id>/`. Hooks-bearing skins require explicit `--allow-hooks` for installation, as hooks need review.  
- `uninstall <id>`  
  Removes a user-installed skin by ID. Built-in skins cannot be uninstalled.  
- `use <id>`  
  Selects the active skin by ID for the next GUI reload (or `official` to reset to stock look).  
- `list`  
  Lists all known skins with origins, active status, and diagnostics.  
- `current`  
  Prints the currently active skin ID or "none" if default.

### Implementation Details

- The CLI loads the published ESM skin-center library dynamically from `packages/skins/skin-center/lib/index.js`.
- Validation checks for presence of `skin.json`, JSON structure correctness, manifest contract adherence, and CSS existence and transform validity.
- Validation performs CSS audits combining rules and token contract inspections, returning warnings and errors.
- Installation performs validation, enforces hooks policy, and copies skin files recursively. Uninstall deletes user skin folders.
- Active skin state is stored to a well-known file path via the skin-center API, used by the GUI skin controller to apply skins on the next load.
- The CLI exits with error codes on validation or install failures.

```mermaid
flowchart TD
  subgraph CLI
    A[dsh-skin CLI user input]
    B[Load skin-center lib (ESM)]
    C[Validate skin.json and CSS]
    D[Audit CSS tokens and transform]
    E{Validation result}
    F[Copy skin to $DSH_HOME/skins]
    G[Write active skin state file]
  end

  A --> B --> C --> D --> E
  E -- valid --> F
  E -- valid + use cmd --> G
  E -- invalid --> Error[Exit with error]

  style Error fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `scripts/dsh-skin:1-175`(), `scripts/dsh-skin.test.mjs:1-135`()

---

## 2. CSS Safety Transform & Token Audit Pipeline

### Purpose & Scope

The skin CSS safety pipeline enforces a strict, fail-closed contract on all skin-provided stylesheets (`skin.css`, `patches.css`) before they reach the client. It ensures:

- **Scoping:** All selectors are force-scoped under `html[data-dsh-skin="<id>"]` to isolate skins from affecting global DOM outside the skin scope.
- **Whitelist Enforcement:** Rejects `@import`, external URLs, absolute paths, and protocol-relative URLs to prevent fetching unsafe or remote content.
- **Token Contract & Fallbacks:** Implements a semantic token contract on CSS custom properties, ensuring skins provide or fallback to required variable sets.
- **Warning Detection:** Flags use of generic animation names, CSS Modules hash reliance, or questionable patterns.
- **Root Theme Tokens Handling:** Resets and clones official theme tokens between the root and body to avoid conflicts between light and dark variants, respecting official dark theme toggles that rely on `[data-ds-dark-theme]` on the `<body>` element.

### Implementation Details

- Two-pass design: The transform is a text-level surgery guided by parsed locations from the `lightningcss` parser.
- Selector scoping replaces well-known roots (`:root`, `html`, and `[data-ds-*]` selectors) with scoped equivalents:
  - `:root` or `html` become `html[data-dsh-skin="<id>"]`.
  - Bare `body` and official state attribute selectors become descendants of this scope (e.g., `html[data-dsh-skin="<id>"] body`).
  - Other selectors are nested descendants within the scope.
- The two-pass approach is necessary due to `lightningcss` limitations with var() declaration mutation.
- The pipeline includes detailed scanning for violations (remote URLs, imports) throwing `SkinCssSafetyError` on failure.
- Fallback derivation is optional and only applied to main skins' primary stylesheets, not patches.

### Key Functions & Classes

- `scopeSelectorText(selector, skinId): string`  
  Textual rewrite of CSS selectors applying scope logic for isolation.
- `transformSkinCss(css, options): SkinCssTransformResult`  
  Entry point perform scoping, validation, whitelist enforcement, and token fallback decoration.
- `SkinCssSafetyError`  
  Custom error type thrown on safety contract violations.
- `auditTokenContract(cssEntries): { warnings: string[] }`  
  Audits the set of CSS custom property tokens against the semantic token contract, to warn about missing tokens or poor contrast.

```mermaid
flowchart LR
  subgraph CSS Safety Transform
    A[Input CSS: skin.css, patches.css]
    B[Parse CSS with lightningcss]
    C[Extract selector locations]
    D[Text-level selector scoping]
    E[Root token resetting and cloning to body]
    F[Whitelist scanning (@import, URLs)]
    G[Token contract audit]
    H[Output scoped, audited CSS]
  end

  A --> B --> C --> D --> E --> F --> G --> H
```

Sources: `packages/skins/skin-center/src/core/css-safety/transform.ts:1-174`(), `packages/skins/skin-center/tests/css-safety.spec.ts:1-150`()

---

## 3. Semantic Attribute Contract in Skins

DSH skins rely on a semantic scoping contract where:

- The entire skin style lives under the `[data-dsh-skin="<id>"]` HTML attribute attached to the root `<html>` element.
- Selectors referencing `:root` or `html` are replaced by `html[data-dsh-skin="<id>"]`.
- The official dark theme attributes (`[data-ds-dark-theme]` and any `[data-ds-*]`) reside on `<body>` and are nested descendants of the skin scope.
- This scoping approach prevents style leakage and allows atomic skin switching via attribute swaps on the `<html>` element.
- Skin custom properties are carefully cloned from root to `[data-ds-dark-theme]` body to allow dynamic theme toggling.
  
The scoping and contract formalization is implemented as part of the CSS safety transform described above.

---

## 4. Reviewed Skin Hooks

Certain skins contain `hooks.mjs` client-side scripts for additional dynamic behavior beyond static CSS. Due to security risks, only a curated set of officially reviewed skins are allowed to execute their hooks fully when installed in-repo.

### Reviewed Hooks Registry

- The reviewed hooks identities and checksums (`manifestSha256` and `hooksSha256`) are listed in a generated TypeScript module.
- Any skin requesting hook execution must match these verified identities exactly to be trusted.
- Installed skins that are not reviewed run only their declarative parts; hooks are inert to prevent untrusted code execution.

This registry is auto-generated by the script `scripts/skin-hooks-registry.mjs` and consumed by the skin-center loader at runtime.

```typescript
export interface ReviewedSkinHooksIdentity {
  readonly entry: string
  readonly manifestSha256: string
  readonly hooksSha256: string
}

export const REVIEWED_SKIN_HOOKS: Readonly<Record<string, ReviewedSkinHooksIdentity>> = {
  "blue-fantasy": {
    entry: "hooks.mjs",
    manifestSha256: "...",
    hooksSha256: "...",
  },
  "maid-atelier": {
    entry: "hooks.mjs",
    manifestSha256: "...",
    hooksSha256: "...",
  },
  ...
}
```

Sources: `packages/skins/skin-center/src/reviewed-hooks.generated.ts:1-117`()

---

## 5. Built-in Skins Repository

DSH Web includes an official set of built-in skins which ship prepackaged within the system and are always available without separate installation. These skins provide diverse theme aesthetics and decorations and have been thoroughly reviewed.

### Official Built-in Skins

- mint
- miku
- maid-atelier
- blue-fantasy
- orca-link
- pink-sakura
- ice-princess
- phoebe-atelier

### Packaging & Assets

- Skins are pure asset directories composed typically of:
  - `skin.json` — manifest describing skin metadata and contributions.
  - `skin.css` — main stylesheet scoped for the skin, transformed for safety.
  - Optional `patches.css` — incremental CSS patches for extensibility.
  - Optional `hooks.mjs` — reviewed and trusted client-side hooks.
  - `assets/` folder — containing images and other media.
- These skins are stored as zipped assets in `market/dist/assets/skins/` and extracted or referenced by the skin center.
- Example `patches.css` files use attribute selectors scoped by `html[data-dsh-skin="<id>"]` to apply specific background images, interface trims, and character decorations.
- CSS variables follow contracts for colors, backgrounds, and shadowing tied to skin branding.

### Example Snippet from Maid-Atelier patches.css (illustrative)

```css
body:before {
  content: "";
  position: fixed;
  z-index: -1;
  pointer-events: none;
  left: calc(var(--maid-sidebar-width, 280px) + clamp(8px, 1.3vw, 24px));
  bottom: clamp(-34px, -2.4vh, -12px);
  width: clamp(280px, 28vw, 480px);
  height: clamp(560px, 96vh, 1180px);
  background: url(assets/maid-atelier-maid-left-v5.webp) no-repeat center bottom / contain;
  filter: drop-shadow(0 20px 24px #1b2c5b24);
  transition: opacity .42s ease, height .62s ease, bottom .62s ease;
  display: block;
}
```

### Usage & Interaction

- The skin center plugin reads these built-in skins and populates the skin catalog.
- They are listed as `[builtin]` in the CLI `list` command output.
- Switching to any built-in skin is done via their declared `id`.
- Hooks and patches are auto-applied as part of the skin layers.
- Built-in skins often define richer visual theming including characters (e.g., maid animations), themed sidebar trims, and dark/light mode integration.

```mermaid
graph LR
  subgraph Built-in Skins Example
    SkinJSON[skin.json Manifest]
    SkinCSS[skin.css Stylesheet]
    PatchesCSS[patches.css (Optional)]
    HooksMJS[hooks.mjs (Trusted Hooks)]
    Assets[assets/ images & media]
  end
  SkinJSON --> SkinCSS
  SkinJSON --> PatchesCSS
  SkinJSON --> HooksMJS
  SkinJSON --> Assets

  SkinCSS & PatchesCSS & HooksMJS --> SkinCenter[Skin Center Plugin]
  SkinCenter --> SkinCatalog[Built-in Skin Catalog]
  SkinCatalog --> dshSkinCLI[dsh-skin CLI / Skin Controller]
```

Sources:  
- `market/dist/assets/skins/maid-atelier/patches.css`  
- `packages/skins/skin-center/src/reviewed-hooks.generated.ts:1-117`  
- `scripts/dsh-skin:1-175`  
- `packages/skins/skin-center/tests/css-safety.spec.ts:1-150`  

---

## Summary Diagram: From Natural Language Concepts to Code Entities in Skin System

```mermaid
flowchart TD
  NL_DshSkinCLI["Natural Language: dsh-skin CLI"]
  NL_CssSafety["CSS Safety Transform & Token Audit"]
  NL_ReviewedHooks["Reviewed Hooks"]
  NL_BuiltInSkins["Built-in Skins (mint, miku, maid-atelier, blue-fantasy, orca-link, pink-sakura, ice-princess, phoebe-atelier)"]

  Code_dshSkinCLI["scripts/dsh-skin.js (lines 1-175)"]
  Code_CSSSafety["packages/skins/skin-center/src/core/css-safety/transform.ts"]
  Code_ReviewedHooks["packages/skins/skin-center/src/reviewed-hooks.generated.ts"]
  Code_BuiltInSkins["market/dist/assets/skins/*"]

  NL_DshSkinCLI --> Code_dshSkinCLI
  NL_CssSafety --> Code_CSSSafety
  NL_ReviewedHooks --> Code_ReviewedHooks
  NL_BuiltInSkins --> Code_BuiltInSkins

  Code_dshSkinCLI --> Code_CSSSafety
  Code_dshSkinCLI --> Code_ReviewedHooks
```

---

## Summary

This section covered the technical underpinnings of the DSH Web skin authoring and safety system. The `dsh-skin` CLI enforces manifest and CSS contract validation; the skin CSS safety transform applies rigorous scoping and whitelist protections to skin CSS; the reviewed hooks registry governs trusted client code execution from skins; and the official built-in skins provide a diverse set of visually rich themes packaged with the system. Together, these components guarantee a secure, powerful, and flexible skinning experience.

---

Sources:  
- `scripts/dsh-skin:1-175`  
- `packages/skins/skin-center/src/core/css-safety/transform.ts:1-174`  
- `packages/skins/skin-center/tests/css-safety.spec.ts:1-150`  
- `packages/skins/skin-center/src/reviewed-hooks.generated.ts:1-117`  
- `market/dist/assets/skins/maid-atelier/patches.css`  
- `scripts/dsh-skin.test.mjs:1-135`

---

# Page: Wallpaper Engine Integration

# Wallpaper Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archive/evidence/skin-webgl-topic-overlay-fixed.png](docs/archive/evidence/skin-webgl-topic-overlay-fixed.png)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/SkinCenter.tsx](packages/skins/skin-center/src/client/SkinCenter.tsx)
- [packages/skins/skin-center/src/client/WallpaperPanel.tsx](packages/skins/skin-center/src/client/WallpaperPanel.tsx)
- [packages/skins/skin-center/src/client/background.ts](packages/skins/skin-center/src/client/background.ts)
- [packages/skins/skin-center/src/client/index.ts](packages/skins/skin-center/src/client/index.ts)
- [packages/skins/skin-center/src/client/locales.ts](packages/skins/skin-center/src/client/locales.ts)
- [packages/skins/skin-center/src/client/runtime/backdrop-scene.ts](packages/skins/skin-center/src/client/runtime/backdrop-scene.ts)
- [packages/skins/skin-center/src/client/skin-center.module.css](packages/skins/skin-center/src/client/skin-center.module.css)
- [packages/skins/skin-center/src/client/wallpaper.ts](packages/skins/skin-center/src/client/wallpaper.ts)
- [packages/skins/skin-center/src/index.ts](packages/skins/skin-center/src/index.ts)
- [packages/skins/skin-center/src/macos-library.ts](packages/skins/skin-center/src/macos-library.ts)
- [packages/skins/skin-center/src/pkg-extract.ts](packages/skins/skin-center/src/pkg-extract.ts)
- [packages/skins/skin-center/src/we-library.ts](packages/skins/skin-center/src/we-library.ts)
- [packages/skins/skin-center/src/we-player-source.ts](packages/skins/skin-center/src/we-player-source.ts)
- [packages/skins/skin-center/src/we-routes.ts](packages/skins/skin-center/src/we-routes.ts)
- [packages/skins/skin-center/tests/background.spec.ts](packages/skins/skin-center/tests/background.spec.ts)
- [packages/skins/skin-center/tests/macos-library.spec.ts](packages/skins/skin-center/tests/macos-library.spec.ts)
- [packages/skins/skin-center/tests/pkg-extract.spec.ts](packages/skins/skin-center/tests/pkg-extract.spec.ts)
- [packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx](packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper-panel.spec.tsx](packages/skins/skin-center/tests/wallpaper-panel.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper.spec.ts](packages/skins/skin-center/tests/wallpaper.spec.ts)
- [packages/skins/skin-center/tests/we-library.spec.ts](packages/skins/skin-center/tests/we-library.spec.ts)
- [packages/skins/skin-center/tests/we-player.spec.ts](packages/skins/skin-center/tests/we-player.spec.ts)
- [packages/skins/skin-center/tests/we-routes.spec.ts](packages/skins/skin-center/tests/we-routes.spec.ts)

</details>



This section (3.4) details the integration of Wallpaper Engine (WE) wallpapers into the dsh-web's Skin Center plugin, focusing on the discovery of the WE library, HTTP routes for media and scene serving, resource extraction from wallpaper packages, and the client wallpaper panel used for selection and control within the GUI.

---

## 1. Purpose and Scope

The wallpaper integration in dsh-web bridges the user's local Wallpaper Engine installations and custom wallpaper files with the Skin Center's GUI, enabling live wallpaper rendering behind the interface. It covers the discovery of installed wallpaper libraries, serving wallpaper media and project files over local HTTP routes, extracting internal resources (such as textures from PKG/TEX containers), and providing a user-facing wallpaper client panel for managing wallpaper selections and settings.

This integration avoids redistribution by only reading locally existing content or importing user-owned copies, respecting Workshop authors. It specifically supports video, web, scene, application, and image wallpaper types with special handling for scene wallpapers requiring WebGL rendering through a built-in scene player.

---

## 2. WE Library Discovery (`we-library.ts`)

The host-side discovery of the Wallpaper Engine library and other wallpaper sources is implemented in `src/we-library.ts`. Key responsibilities include:

- Locating the Wallpaper Engine root directory based on platform-specific heuristics:
  - On Windows, it checks Steam manifests and libraryfolders for app ID `431960`.
  - On macOS, it includes both Wallpaper Engine and system wallpaper roots.
- Enumerating wallpaper projects and individual workshop content.
- Maintaining a unified inventory of wallpapers combining:
  - Installed wallpaper engine projects.
  - User-added manual library directories (folders).
  - macOS-specific wallpaper roots (aerials and Desktop Pictures).
- Issuing opaque tokens (base64url of absolute paths) which are safe for routing without exposing raw file paths.

This discovery is exposed to the routes and ultimately the client UI to list available wallpapers and their attributes.

---

## 3. WE HTTP Routes (`we-routes.ts`)

The module `src/we-routes.ts` defines the backend HTTP routes under `/api/skin-center/we` that serve the wallpaper library content with the following key endpoints:

- `GET /inventory`: Returns the JSON inventory of all discovered wallpapers, combining installed and manual store wallpapers. This endpoint issues tokens representing resource paths used in other routes.
- `GET /media/<token>`: Streams video wallpaper media supporting HTTP Range requests to enable smooth playback and seeking.
- `GET /preview/<token>`: Serves static preview images for wallpapers.
- `GET /web/<token>/<path>`: Serves web wallpaper project files (HTML, scripts, assets), injecting the WE API shim for compatibility with live wallpaper web projects.
- `GET /shim.js`: Serves the WE API shim JavaScript source (`we-shim-source.ts`).
- `GET /scene-frame/<token>`: Serves a PNG static frame extracted from the Wallpaper Engine scene's main texture by unpacking PKG/TEX files, caching the result in the import store.
- `GET /image/<token>`: For macOS Desktop Pictures, serves images directly or converts HEIC to JPEG using native tools, caching the outcomes.
- `POST /import`: Imports a library wallpaper into a persistent import store under `<harnessHome>/skin-center/wallpapers`.
- `POST /reimport`: Refreshes an imported wallpaper copy against its source.
- `POST /remove`: Removes an imported wallpaper.

Security is enforced with a same-origin fence on POST routes to prevent cross-site triggers and a relaxed content-origin fence on read-only GET routes used by the sandboxed wallpaper iframes.

---

## 4. PKG/TEX Package Resource Extraction (`pkg-extract.ts`)

Scene wallpapers use complex archive formats (`*.pkg`, `*.tex`) containing textures and metadata. `src/pkg-extract.ts` implements:

- Parsing of PKG container archives (handling offsets, decompression with LZ4 where applicable).
- Parsing TEXv0005 texture containers and their nested chunks (TEXI, TEXB, TEXS).
- Decoding main mipmaps to RGBA8888 pixel data:
  - Supports uncompressed RGBA8888 formats.
  - Supports compressed formats via BC1/BC2/BC3 decompression routines for DXT1/DXT3/DXT5.
  - Decodes embedded JPEG images using `jpeg-js`.
- Re-encodes the decoded textures as PNGs for use as static frames in the GUI.
- Handles unsupported texture formats by throwing a specialized `TexUnsupportedError` to fallback gracefully.
- Caches extracted frames for performance and to avoid repeated decoding.

This extraction is critical for the "frame" render mode of scene wallpapers where a static PNG is pinned for low CPU/GPU overhead instead of live animation.

---

## 5. Wallpaper Center Client Panel (`client/wallpaper.ts` and `client/WallpaperPanel.tsx`)

The `src/client/wallpaper.ts` implements a runtime wallpaper controller for the GUI that:

- Renders the wallpaper behind the GUI on fixed DOM layers:
  - Media layer (z-index -3): contains video, iframe, or static frame images.
  - Scrim layer (z-index -2): a dim veil that darkens the wallpaper per user dim setting.
  - The backdrop blur element (z-index -1) blurs skin + wallpaper behind the UI.
- Supports two render modes:
  - `live`: direct playback of video or live scene player.
  - `frame`: pins a static image (first video frame, scene PNG, or web preview).
- Controls wallpaper parameters:
  - play/pause on window hidden.
  - dimming amount.
  - blur amount.
  - opacity and sound volume of video wallpapers.
- Persists the selected wallpaper and its settings in the `skin-wallpaper` namespace of the settings store.
- Provides a public interface `WallpaperHandle` to manage wallpaper selection, control, and lifecycle.
- Handles integration with the scene player for WebGL scene wallpapers.

The `WallpaperPanel.tsx` React component consumes this wallpaper controller and presents UI for:

- Enabling/disabling wallpapers.
- Listing detected wallpapers.
- Selecting and applying wallpapers.
- Adjusting parameters like render mode (`live` or `frame`), sizing mode (`cover`, `contain` or `fill`), dim, blur, opacity, pause-on-hidden, sound, and volume.
- Managing manual wallpaper library folders (add/remove/browse).
- Importing, reimporting, and removing wallpapers from the local import store.

The panel UI uses live React state subscriptions to the wallpaper controller and persists changes efficiently with debounced writes.

---

## 6. Data Flow and Integration Overview

This diagram illustrates the flow from wallpaper installation on disk, through discovery, serving, and finally into the GUI rendering layers:

```mermaid
flowchart TB
  subgraph Disk
    WEInstall[Wallpaper Engine Install Directories]
    MacOSWallpapers[macOS System Wallpapers]
    ManualFolders[User Manual Folders]
    ImportStore[Import Store (<harnessHome>/skin-center/wallpapers)]
  end

  subgraph Server ["Skin Center Host (we-library.ts + we-routes.ts)"]
    Discovery[Library Discovery (locateWallpaperEngine, owningLibraries)]
    Inventory[GET /inventory → Returns wallpaper list + Tokens]
    MediaRoute[GET /media/<token> → Video streaming]
    PreviewRoute[GET /preview/<token> → Preview images]
    WebRoute[GET /web/<token>/<path> → Web wallpaper files + WE API shim injected]
    SceneFrame[GET /scene-frame/<token> → Static PNG extracted from PKG/TEX]
    ImportRoutes[POST /import, /reimport, /remove → Import store management]
    Extraction[pkg-extract.ts: extractPkg, decodeTex, encodePng]
    Cache[Cache (.cache directory)]
  end

  subgraph Client ["Skin Center Client (client/wallpaper.ts + WallpaperPanel.tsx)"]
    WallpaperController[(WallpaperController)]
    WallpaperPanel[(WallpaperPanel UI)]
    WebGLPlayer["Built-in WebGL Scene Player"]
  end

  WEInstall --> Discovery
  MacOSWallpapers --> Discovery
  ManualFolders --> Discovery
  ImportStore --> Discovery

  Discovery --> Inventory
  Inventory -->|tokens| MediaRoute
  Inventory --> PreviewRoute
  Inventory --> WebRoute
  Inventory --> SceneFrame
  Inventory --> ImportRoutes

  MediaRoute --> Extraction
  PreviewRoute --> Extraction
  SceneFrame --> Extraction
  ImportRoutes --> ImportStore
  Extraction --> Cache

  Client -.requests tokens and resources.-> Inventory
  Client -.streams/loads media & previews.-> MediaRoute
  Client -.loads project files.-> WebRoute
  Client -.requests static frames.-> SceneFrame

  WallpaperPanel --> WallpaperController
  WallpaperController -->|controls| WebGLPlayer

  WebGLPlayer -.renders scene wallpapers live.-> Client
  WallpaperController -.manages DOM layers (media/scrim).-> Client
```

This data flow shows that the Wallpaper Engine content always resides locally and is served via the skin center's secure API routes to the client. The client uses the wallpaper controller to mount visual layers behind the GUI and render live or static wallpapers.

Sources: 
- `src/we-library.ts`
- `src/we-routes.ts`
- `src/pkg-extract.ts`
- `src/client/wallpaper.ts`
- `src/client/WallpaperPanel.tsx`  
- `tests/we-routes.spec.ts`
- `tests/wallpaper.spec.ts`

---

## 7. Key Classes and Functions

### 7.1 WallpaperDescriptor (client/wallpaper.ts)

Defines the wallpaper playlist unit with strong typing for different wallpaper types:

```ts
interface WallpaperDescriptor {
  id: string
  title: string
  type: 'video' | 'web' | 'scene' | 'application' | 'image'
  videoUrl: string | null
  webUrl: string | null
  frameUrl: string | null
  previewUrl: string | null
  sceneUrl?: string | null
  sceneCompatibility?: 'full' | 'partial' | 'static-only'
  unsupportedFeatures?: string[]
  sceneBaseUrl?: string | null
  preferSceneBase?: boolean
}
```

Used extensively by the WallpaperController to apply selections and manage rendering modes.

### 7.2 WallpaperController (client/wallpaper.ts)

Manages:

- The creation and destruction of wallpaper DOM layers.
- Playback and rendering modes (`live`, `frame`).
- Persisted settings in the `skin-wallpaper` namespace.
- Try-on preview feature allowing temporary selection without persistence.
- Sync against the inventory.

### 7.3 WE HTTP Route Handlers (`we-routes.ts`)

- `makeWeRoutes(deps: WeRouteDeps): WebRoute[]` creates all WE API routes.
- `buildInventory(dirs, imports, macosRoots): WeInventory` scans libraries and imports for wallpapers.
- Handlers implement security checks (`requireSameOrigin`, `requireContentOrigin`) and serve content efficiently with caching and range support.
- Scene resource extraction calls into `pkg-extract.ts` to decode scene files to PNG.

### 7.4 Package Extraction Functions (`pkg-extract.ts`)

- `extractSceneResourceFromDir(dir: string): Promise<Buffer>` extracts and decodes the main scene texture PNG.
- Functions decode PKG archives and TEX texture containers, with support for multiple compression and image formats.
- `TexUnsupportedError` marks unsupported formats to enable fallbacks.
- Cache pruning (`pruneStaleSceneCache`) avoids disk bloat.

### 7.5 WallpaperPanel React Component (`client/WallpaperPanel.tsx`)

- Renders the wallpaper enable switch, wallpaper list, current selection, controls for dim, blur, mode, fit, sound, and manual library management.
- Uses subscriptions to wallpaper controller state for live updates.
- Calls wallpaper controller methods for applying, trying on, exiting try-on, and clearing selections.

---

## 8. Wallpaper Integration in Skin Center (`client/index.ts` + `client/SkinCenter.tsx`)

- The Skin Center plugin (`ui-skin-center`) includes wallpaper integration by injecting the `WallpaperHandle` from the wallpaper controller.
- The main Skin Center card (`SkinCenter.tsx`) imports and renders the `WallpaperPanel` alongside skin controls.
- Wallpaper settings (e.g., library dirs) are persisted via dedicated settings namespaces.

---

## 9. Security and Performance Notes

- All wallpaper-serving routes are token-gated with opaque tokens created in the inventory step, preventing path traversal or unauthorized access.
- POST routes to import/reimport/remove wallpapers require same-origin headers to mitigate CSRF.
- Video streaming supports HTTP Range headers for efficient playback.
- Scene resource extraction is cached on disk to avoid costly repeated decoding.
- The client wallpaper layers are fixed position and non-interactive to avoid interfering with UI input.

---

## 10. Summary

The Wallpaper Engine integration in dsh-web's Skin Center is a comprehensive system enabling:

- Discovery of local Wallpaper Engine and system wallpaper libraries.
- Serving wallpaper media, project files, and scene resources via secure same-origin API routes.
- Extraction and decoding of complex PKG/TEX resources for scene wallpapers.
- A fully integrated wallpaper panel UI supporting wallpaper lifecycle management.
- Efficient rendering behind the GUI with configurable dimming, blur, opacity, and sound controls.

This integration enhances the user experience by allowing rich live wallpapers within the GUI, leveraging their existing Wallpaper Engine content.

---

# Additional Diagrams

### Diagram: Wallpaper Engine System Components vs Code Entities

```mermaid
graph TD
  WEInstall["Wallpaper Engine Installation on Disk"] -->|Scanned By| we-library.ts["`we-library.ts`"]
  MacOSRoot["macOS Wallpaper System Roots"] -->|Included In| we-library.ts
  ImportStore["Wallpaper Import Store"] -->|Managed By| we-library.ts

  we-library.ts -->|Inventory Data| we-routes.ts["`we-routes.ts`" (HTTP API)]
  we-routes.ts -->|Serves Media & Resources| NodeFS["Node.js FS & Streams"]
  we-routes.ts -->|Calls| pkg-extract.ts["`pkg-extract.ts` (PKG/TEX Extraction)"]
  
  pkg-extract.ts -->|Decodes| PNGCache["Cached PNGs in Import Store"]

  we-routes.ts -->|API Routes| HTTPServer["Node HTTP Server"]

  HTTPServer -->|Requests| BrowserClient["Skin Center Client"]

  BrowserClient -->|Wallpaper Control| WallpaperController_ts["`client/wallpaper.ts`"]
  BrowserClient -->|UI Panel| WallpaperPanel_tsx["`client/WallpaperPanel.tsx`"]

  WallpaperController_ts -->|Manages| DOMLayers["Wallpaper DOM Layers"]
  WallpaperController_ts -->|WebGL Scene Player| WebGLPlayer["Built-in WebGL Scene Player"]

  style WEInstall fill:#fff,stroke:#000,stroke-width:1px
  style MacOSRoot fill:#fff,stroke:#000,stroke-width:1px
  style ImportStore fill:#fff,stroke:#000,stroke-width:1px
  style we-library.ts fill:#f9f,stroke:#000
  style we-routes.ts fill:#f9f,stroke:#000
  style pkg-extract.ts fill:#f9f,stroke:#000
  style HTTPServer fill:#ccf,stroke:#000
  style BrowserClient fill:#9f9,stroke:#000
  style WallpaperController_ts fill:#fdd,stroke:#000
  style WallpaperPanel_tsx fill:#fdd,stroke:#000
  style DOMLayers fill:#ff9,stroke:#000
  style WebGLPlayer fill:#ff9,stroke:#000
```

---

### Diagram: Wallpaper Client Panel Interaction Flow with Host Routes

```mermaid
sequenceDiagram
  participant Client as WallpaperPanel UI
  participant Controller as WallpaperController (client/wallpaper.ts)
  participant API as WE HTTP API (we-routes.ts)
  participant FileSystem as Local Wallpaper Files

  Note over Client, Controller: Initialization
  Client->>Controller: Init & Load persisted config
  Controller->>API: GET /inventory (list wallpapers)
  API->>FileSystem: Scan wallpaper libraries
  FileSystem-->>API: List of wallpapers
  API-->>Controller: Inventory + tokens
  Controller-->>Client: Wallpaper list and details

  Note over Client, Controller: User Selects Wallpaper
  Client->>Controller: applySelection(descriptor)
  Controller->>API: Stream video/preview/scene resources via tokens
  API->>FileSystem: Serve requested files (media, previews, etc.)
  FileSystem-->>API: Stream file data
  API-->>Controller: Streamed content
  Controller-->>Client: Update wallpaper DOM layers

  Note over Client, Controller: User Imports Wallpaper
  Client->>API: POST /import (copy to import store)
  API->>FileSystem: Copy files, create import
  FileSystem-->>API: Success
  API-->>Client: Import confirmation
  Client->>Controller: Refresh inventory

  Note over Controller:
  Internal extraction for scene wallpapers calls pkg-extract.ts for decoding textures.
```

Sources:  
- `src/client/wallpaper.ts`  
- `src/client/WallpaperPanel.tsx`  
- `src/we-routes.ts`  
- `src/we-library.ts`  
- `src/pkg-extract.ts`  

---

# References

- Source code:  
  - [packages/skins/skin-center/src/we-library.ts:1-146]()  
  - [packages/skins/skin-center/src/we-routes.ts:1-146]()  
  - [packages/skins/skin-center/src/pkg-extract.ts:1-185]()  
  - [packages/skins/skin-center/src/client/wallpaper.ts:1-164]()  
  - [packages/skins/skin-center/src/client/WallpaperPanel.tsx (partial, referenced)]()  
  - [packages/skins/skin-center/src/client/index.ts:1-147]()  
  - [packages/skins/skin-center/src/client/SkinCenter.tsx:1-143]()  
- Tests showing behavior and usage:  
  - [packages/skins/skin-center/tests/we-routes.spec.ts:1-169]()  
  - [packages/skins/skin-center/tests/wallpaper.spec.ts:1-188]()

---

# Page: Feature Plugins

# Feature Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-community-plugins/package.json](packages/dsh-community-plugins/package.json)
- [packages/dsh-git-graph/package.json](packages/dsh-git-graph/package.json)
- [packages/dsh-liangshen/package.json](packages/dsh-liangshen/package.json)
- [packages/dsh-pet/package.json](packages/dsh-pet/package.json)
- [packages/dsh-plugin-manager/package.json](packages/dsh-plugin-manager/package.json)
- [packages/dsh-remote-web-ui/package.json](packages/dsh-remote-web-ui/package.json)
- [packages/dsh-skill-explorer/package.json](packages/dsh-skill-explorer/package.json)
- [packages/dsh-ssh/package.json](packages/dsh-ssh/package.json)
- [packages/dsh-task-board/package.json](packages/dsh-task-board/package.json)
- [packages/dsh-tool-describe-image/package.json](packages/dsh-tool-describe-image/package.json)
- [packages/skins/skin-center/package.json](packages/skins/skin-center/package.json)

</details>



This section provides a high-level overview of the core functional plugin packages housed under the `packages/` directory of the DSH Web GUI codebase. Each plugin encapsulates distinct features and capabilities, typically comprising client and host components, APIs, UI panels, and runtime logic. These plugins extend the DSH Web platform’s modularity by enabling dynamic feature sets that can be composed, enabled, or updated independently without modifying the core DSH source.

For detailed technical information, internal architecture, and usage examples, please see the dedicated child pages linked for each plugin. This parent page focuses primarily on summarizing the purpose, scope, and key responsibilities of each plugin and how these relate to one another within the system.

---

## Task Board

The Task Board plugin (`@linxin666/dsh-client-ui-task-board`) provides a host-authoritative task ledger system integral to managing and executing complex workflows in the DSH environment. It integrates a domain core that maintains task state, workflows, tags, and project partitions with client-side Kanban-style UI components. On the host side, it offers cron scheduling, session-level ledger persistence, and optional cross-platform idle-sleep protection to ensure task reliability.

The plugin’s architecture cleanly separates domain logic, UI rendering, and host runtime services, allowing mounting without source code changes. It leverages injected dependencies such as workspace and session controllers, connection clients, and remote API clients.

For architectural and implementation details, see the [Task Board](#4.1) child page.

---

## Remote Web UI

The Remote Web UI plugin (`@linxin666/dsh-remote-web-ui`) enables seamless cross-device sharing of the DSH Web GUI session. Its key feature is scan-to-pair device integration, using QR codes and one-time tokens to securely bind multiple devices (e.g., phones and PCs) into a shared interface session. It supports gated remote API channels for communication, LAN bind toggles, and optionally Cloudflare tunnels with stable-origin relays for robust WAN connectivity.

This plugin also adapts the web GUI for mobile portrait use with gesture and CSS enhancements. Additionally, it includes a self-update mechanism for the remote UI codebase, ensuring synchronized software versions across devices.

See the detailed discussion in the [Remote Web UI](#4.2) page.

---

## Desktop Pet

The Desktop Pet plugin (`@linxin666/dsh-pet`) is a fun companion feature providing registry-driven floating pets rendered over the main UI. Each pet tracks affinity scores based on interactions like feeding and petting, reacting dynamically to model activity. The host side includes a PetService that manages the pet registry, assets, events, decorations, and voice packs.

Client-side rendering merges several animation techniques including sprite sheets, 2D frames, and Live2D runtime, allowing rich visual effects and seamless renderer switching. The gameplay ledger maintains pet economy and user affinity, complemented by settings cards and HUD elements for user interaction.

For a full architectural walkthrough and gameplay description, refer to [Desktop Pet](#4.3).

---

## SSH Plugin

The SSH plugin (`@linxin666/dsh-ssh`) equips the DSH GUI with remote SSH capabilities including a persistent SSH connection pool with jump-host support. It supports executing remote commands with PTY terminals, SFTP file transfers, local port-forward tunneling, and cluster command execution for managing multiple hosts. SSH configurations are imported from user-managed JSON stores or standard SSH config files.

UI elements include routes and panel interfaces for host management and connection controls. This plugin facilitates deep integration of remote system control within the DSH Web environment.

More details can be found on the [SSH Plugin](#4.4) page.

---

## Git Graph

The Git Graph plugin (`@linxin666/dsh-client-ui-git-graph`) brings host-backed git repository management to the DSH Web UI. It provides a blank-session branch selector, branch chips, and an interactive Git graph dialog for visualizing commit history. Underlying host services run git commands securely with appropriate guards and maintain synchronization.

The plugin boundary and integration with the host git runner is documented as an architectural decision record (ADR). The UI seamlessly integrates with conversation and session controllers to augment workflows involving code repositories.

For implementation details, refer to [Git Graph](#4.5).

---

## Describe Image & Model Capabilities

This plugin (`@linxin666/dsh-tool-describe-image`) offers a vision client tool that enables text-based image understanding via vision-language models compatible with OpenAI endpoints. It provides native image capability detection, attach routes for image references, and hooks into the send flow for querying model capabilities. The related `model-capabilities` package and a settings card provide user controls over this feature.

It enables models to “describe” images from local paths, URLs, or attachments, enhancing multimodal workflows within DSH.

See [Describe Image & Model Capabilities](#4.6) for architecture and usage.

---

## LiangShen Agent Preset

The LiangShen Agent Preset plugin (`@linxin666/dsh-liangshen`) composes a minimalistic agent persona with a structured workspace prompt setup for disciplined AI interaction. It anchors user sessions on a foundational tool surface exposing native utilities like bash, string replacement editors, skill calls, and exit plan modes. From the second dialogue turn onward, it enables a Programmatic Tool Call (PTC) execution mode, passing calls via a single `run_code` API transport.

The preset integrates a tool catalog and an SDK to maintain semantic input/output contracts with error handling. The client UI adds a lever for switching the preset’s modes, with hot-pluggable support via cordis patching to avoid source changes.

More on this can be found in [LiangShen Agent Preset](#4.7).

---

## Doctor (Diagnosis & Recovery)

Doctor is a critical plugin that provides system diagnosis, inventory, snapshot management, journaling, transaction logging, and recovery mechanisms. It includes core locking logic, an agent supervisor, a capsule environment for safe execution, CLI tools, and a recovery console for troubleshooting and restoring system states.

This plugin functions as the core backbone for diagnosis and persistent state recovery in DSH, supporting robust operational reliability.

Refer to [Doctor (Diagnosis & Recovery)](#4.8) for details.

---

## Plugin Manager

The Plugin Manager plugin (`@linxin666/dsh-client-ui-plugin-manager`) manages the lifecycle of other plugins. It exposes host routes and gateways for enabling, disabling, updating plugins, and conflict resolution. On the client, it surfaces a PluginManagerTab UI integrated into the Plugins settings section for user control over installed extensions.

It maintains plugin profile state, orchestrates version logic, and handles install-time conflict actions with undo capabilities, offloading failures to repair conversations.

Details are available on [Plugin Manager](#4.9).

---

## Session Archive, Session ID, Usage & Skill Explorer

This grouping includes smaller utility plugins:

- Session Archive supports selection, cascade deletion, and janitor housekeeping of archived sessions.
- Session ID manages unique session identification tokens.
- Usage plugin manages tokens and vouchers for API usage tracking.
- Skill Explorer provides a skill-centric browser panel to view, enable, disable, create, or delete skills by source category (bundled, project, custom, runtime).

These plugins offer utility and user experience enhancements around session and skill management.

See [Session Archive, Session ID, Usage & Skill Explorer](#4.10) page for descriptions and UI details.

---

# Feature Plugins and the Code Structure

Each feature plugin typically includes:

- A `cordis.patch.yml` file for the patch bundling and hot-pluggable mounting system.
- Host runtime code implementing core services, schedulers, or connection pools.
- Client UI components including panels, routes, and interactors.
- Dependency injection configuration declaring injected client and API packages.
- Typically split into a client half exposing UI and a host half managing domain and runtime responsibilities.

---

# Bridging Natural Language Features to Code Entities

```mermaid
flowchart TB
  subgraph Natural Language Space
    direction TB
    NL_TaskBoard["Task Board\n(Host Task Ledger, UI Kanban)"]
    NL_RemoteWebUI["Remote Web UI\n(Device Pairing, Tunnels, Mobile)"]
    NL_DesktopPet["Desktop Pet\n(Pet Registry, Animation, Economy)"]
    NL_SSHPlugin["SSH Plugin\n(Connection Pool, PTY, SFTP, Tunnels)"]
    NL_GitGraph["Git Graph\n(Host Git Runner, Branch Selector, UI)"]
    NL_DescribeImage["Describe Image & Model Caps\n(Vision Client, Attachment Routes)"]
    NL_LiangShen["LiangShen Agent Preset\n(PTC run_code, Tool Catalog)"]
    NL_Doctor["Doctor\n(Diagnosis, Recovery, CLI)"]
    NL_PluginManager["Plugin Manager\n(Enable/Disable, Update, Conflict Management)"]
    NL_SessionGroup["Session Archive, ID, Usage, Skill Explorer\n(Utility Plugins)"]
  end
    
  subgraph Code Entity Space
    direction TB
    Code_TaskBoard["@linxin666/dsh-client-ui-task-board\n/src/, /client/, host-runner"]
    Code_RemoteWebUI["@linxin666/dsh-remote-web-ui\n/src/, client.js, cordis.patch.yml"]
    Code_DesktopPet["@linxin666/dsh-pet\n/PetService, renderers, assets, ledger"]
    Code_SSHPlugin["@linxin666/dsh-ssh\n/ssh2 pool, PTY, SFTP, tunnels"]
    Code_GitGraph["@linxin666/dsh-client-ui-git-graph\n/host git runner, branch chips"]
    Code_DescribeImage["@linxin666/dsh-tool-describe-image\n/vision client, routes, hooks"]
    Code_LiangShen["@linxin666/dsh-liangshen\n/presets/, tools/, run_code mode"]
    Code_Doctor["@linxin666/dsh-doctor\n/journal, recover core, CLI console"]
    Code_PluginManager["@linxin666/dsh-client-ui-plugin-manager\n/plugin-manager tab, host routes"]
    Code_SessionGroup["@linxin666/dsh-session-archive & dsh-skill-explorer\n/selection, token bank, skill panel"]
  end

  NL_TaskBoard -->|Implements| Code_TaskBoard
  NL_RemoteWebUI -->|Implements| Code_RemoteWebUI
  NL_DesktopPet -->|Implements| Code_DesktopPet
  NL_SSHPlugin -->|Implements| Code_SSHPlugin
  NL_GitGraph -->|Implements| Code_GitGraph
  NL_DescribeImage -->|Implements| Code_DescribeImage
  NL_LiangShen -->|Implements| Code_LiangShen
  NL_Doctor -->|Implements| Code_Doctor
  NL_PluginManager -->|Implements| Code_PluginManager
  NL_SessionGroup -->|Implements| Code_SessionGroup
```

---

# Feature Plugins Interaction Overview

```mermaid
graph LR
  DSH_Web[DSH Web GUI Host]

  TB["@linxin666/dsh-client-ui-task-board"]
  RWUI["@linxin666/dsh-remote-web-ui"]
  PET["@linxin666/dsh-pet"]
  SSH["@linxin666/dsh-ssh"]
  GG["@linxin666/dsh-client-ui-git-graph"]
  DIAG["@linxin666/dsh-tool-describe-image"]
  LP["@linxin666/dsh-liangshen"]
  DOCTOR["@linxin666/dsh-doctor"]
  PM["@linxin666/dsh-client-ui-plugin-manager"]
  UTIL["@linxin666/dsh-session-archive, session-id, usage, skill-explorer"]

  DSH_Web --> TB
  DSH_Web --> RWUI
  DSH_Web --> PET
  DSH_Web --> SSH
  DSH_Web --> GG
  DSH_Web --> DIAG
  DSH_Web --> LP
  DSH_Web --> DOCTOR
  DSH_Web --> PM
  DSH_Web --> UTIL
```

This diagram shows all feature plugins as integrated components mounted on the main DSH Web GUI host environment. Each plugin operates either as a host runtime extension, a client UI extension, or both, interacting with shared APIs and services.

---

# Summary

The feature plugins form the functional backbone of the DSH Web ecosystem, each targeting specific domains:

- **Task Board** manages task workflows with session synchronicity and host cron.
- **Remote Web UI** enables secure, multi-device Web GUI sharing.
- **Desktop Pet** adds a lively avatar and gameplay economy.
- **SSH Plugin** provides rich remote SSH capabilities inside DSH.
- **Git Graph** integrates Git repository visualization and operations.
- **Describe Image & Model Capabilities** provides vision-language integration.
- **LiangShen Agent Preset** composes a disciplined AI agent environment.
- **Doctor** secures system diagnosis and recovery functions.
- **Plugin Manager** controls lifecycle and conflict management of plugins.
- **Session Archive and Utility Plugins** handle session data, tokens, and skills.

Each plugin can be hot-plugged and updated independently, mounted via Cordis patch configuration with minimal source intrusion. This modularity enables flexible extensions of the DSH Web platform.

For full technical and usage details, please visit the individual child pages of each plugin.

---

## Sources

- `packages/dsh-task-board/package.json:1-99`  
- `packages/dsh-remote-web-ui/package.json:1-106`  
- `packages/dsh-pet/package.json:1-107`  
- `packages/dsh-ssh/package.json:1-104`  
- `packages/dsh-git-graph/package.json:1-102`  
- `packages/dsh-tool-describe-image/package.json:1-105`  
- `packages/dsh-liangshen/package.json:1-94`  
- `packages/dsh-plugin-manager/package.json:1-81`  
- `packages/dsh-skill-explorer/package.json:1-75`  
- `packages/skins/skin-center/package.json:1-80`

---

# Page: Task Board

# 4.1 Task Board

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-task-board/README.i18n.yaml](packages/dsh-task-board/README.i18n.yaml)
- [packages/dsh-task-board/README.md](packages/dsh-task-board/README.md)
- [packages/dsh-task-board/README.zh.md](packages/dsh-task-board/README.zh.md)
- [packages/dsh-task-board/src/client/board.module.css](packages/dsh-task-board/src/client/board.module.css)
- [packages/dsh-task-board/src/client/board/NewTaskModal.tsx](packages/dsh-task-board/src/client/board/NewTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx](packages/dsh-task-board/src/client/board/TaskBoard.tsx)
- [packages/dsh-task-board/src/client/board/TaskCard.tsx](packages/dsh-task-board/src/client/board/TaskCard.tsx)
- [packages/dsh-task-board/src/client/board/TaskDetail.tsx](packages/dsh-task-board/src/client/board/TaskDetail.tsx)
- [packages/dsh-task-board/src/client/index.ts](packages/dsh-task-board/src/client/index.ts)
- [packages/dsh-task-board/src/core/controller.ts](packages/dsh-task-board/src/core/controller.ts)
- [packages/dsh-task-board/src/core/store.ts](packages/dsh-task-board/src/core/store.ts)
- [packages/dsh-task-board/src/core/tasks.ts](packages/dsh-task-board/src/core/tasks.ts)
- [packages/dsh-task-board/src/core/use-cases/task-update.ts](packages/dsh-task-board/src/core/use-cases/task-update.ts)
- [packages/dsh-task-board/src/protocol.ts](packages/dsh-task-board/src/protocol.ts)
- [packages/dsh-task-board/tests/controller.spec.ts](packages/dsh-task-board/tests/controller.spec.ts)
- [packages/dsh-task-board/tests/project-view.spec.tsx](packages/dsh-task-board/tests/project-view.spec.tsx)
- [packages/dsh-task-board/tests/responsive-css.spec.ts](packages/dsh-task-board/tests/responsive-css.spec.ts)
- [packages/skins/skin-center/contracts/semantic-attrs-v1.md](packages/skins/skin-center/contracts/semantic-attrs-v1.md)

</details>



The **Task Board** plugin for DeepSeek Harness (DSH) is a host-authoritative task ledger designed to integrate tightly with the DSH Web GUI ecosystem. It provides a comprehensive task management system featuring real DSH session executions, host-side cron scheduling, and optional cross-platform idle-sleep protection. This page presents a high-level overview of the plugin’s architecture, its main components, and how they interrelate. Detailed technical documentation and code-level explanations are available in its child pages.

---

## Purpose and Scope

The Task Board plugin manages task lifecycle and execution in a host-driven authoritative manner. Tasks are persisted on the host, and the browser acts purely as an asynchronous view that reflects the current host state. It supports manual and scheduled runs, continuation of prior sessions, handover bundles with permission confirmation, AI parsing of pasted texts into tasks, task labels, project partitioning, and power management integration.

The plugin is structured into:

- **Domain Core & Client UI** — managing task logic, the UI components, and client-side orchestration.
- **Host Service & Runtime** — responsible for authoritative task ledger storage, execution scheduling, power state control, and REST API routes.

This parent page summarizes key concepts and system roles and links to child pages for in-depth details.

---

## 1. Architecture Overview

The Task Board is designed as a hot-pluggable plugin, mounted via the Cordis patch and DSH profile mechanisms, without modifying the core DSH source. It consists of three main parts:

- **Domain Core:** The heart of task lifecycle management, including task models, state transitions, and use case logic.
- **Client UI:** A React-based Kanban-style board with task cards, detail views, and controls integrated into the DSH Web GUI sidebar and conversation views.
- **Host Runtime Service:** The backend ledger storage, task scheduling engine powered by cron semantics, execution runners overseeing real DSH sessions, and power management helpers to prevent system sleep during active workloads.

The browser UI renders the task board on demand and maintains local view state. The host service ensures continuous scheduling, execution, and persistence regardless of UI presence.

```mermaid
---
title: "Task Board: System Architecture Overview"
---
graph TB
  subgraph Host Runtime Service
    HL[host-ledger.ts<br/>Ledger Storage]
    HS[host-service.ts<br/>Scheduler & Runner]
    HR[host-runner.ts<br/>DSH Session Executor]
    HP[power-inhibitor.ts<br/>Idle Sleep Protection]
    HR --> HL
    HS --> HR
    HS --> HP
  end

  subgraph Client UI
    BC[BoardController.ts<br/>Domain Core Orchestrator]
    UI[React Kanban Board & Modals]
    HOSTAPI[host-api.ts<br/>HTTP API Transport]
    BC --> HOSTAPI
    UI --> BC
  end

  subgraph DSH Core & SDK
    API_GATEWAY["@deepseek-ai/dsh-api-gateway"]
    WORKSPACE_CTRL["@deepseek-ai/dsh-workspace"]
    HOST_WEB_SERVER["@deepseek-ai/dsh-host-webserver"]
  end

  HL -.→ API_GATEWAY
  HS -.→ WORKSPACE_CTRL
  HR -.→ HOST_WEB_SERVER
  HOSTAPI -.→ HS

  UI -.-> DSH Core
```

*The Host Runtime Service is built atop the official DSH SDKs, exposing HTTP APIs consumed by the Client UI’s BoardController.*

Sources:  
`packages/dsh-task-board/README.md:1-35`,  
`src/core/controller.ts:1-169`,  
`src/client/index.ts:1-159`

---

## 2. Domain Core & Client UI

The domain core captures task state and lifecycle logic independently of any framework:

- Defines **Task Records** with statuses (`backlog`, `todo`, `running`, `done`, `failed`), execution history, labels, schedules, and continuation snapshots.
- Exposes pure functions and use case modules for creating, updating, archiving, scheduling, and deleting tasks.
- Provides a framework-free `BoardController` class that owns the single source of truth state snapshot for tasks and UI view state.
- Supports orchestration of persistent store integration, host communication via an abstract transport interface, and session-aware navigation.

The client UI mounts two DOM surfaces:

- **Sidebar Entry:** a collapsible icon/text entry in the DSH Web shell sidebar.
- **Board View:** a five-column Kanban board replacing the conversation pane when active, supporting filtering by text, tags, project, and task lifecycle stage.

Key UI features:

- Task cards open detailed modals showing task content, history, and execution controls.
- Labels render as tone-hashed badges, support multi-select filtering, and can inject prompt prefix hints.
- Project partitioning narrows tasks to selected workspaces with the ability to register new projects.
- AI parsing accepts arbitrary text, invoking a host-side model to generate task title, description, and prompt drafts.
- Execution settings allow pinning workspace, agent preset, permission, model, and session reuse options per task.

```mermaid
---
title: "Task Board Domain Core to Client UI Mapping"
---
graph LR
  BoardController[BoardController<br/>(src/core/controller.ts)]
  TaskStore[TaskStore (src/core/store.ts)]
  TaskRecord[TaskRecord Shape<br/>(src/core/tasks.ts)]
  UseCases[Use Cases Modules<br/>(create/update/archive/schedule)]
  HostTransport[TaskBoardTransport Interface<br/>(src/core/controller.ts)]
  SidebarEntry[Sidebar Entry (src/client/sidebar-entry.ts)]
  BoardView[Board View React (src/client/board/TaskBoard.tsx)]
  TaskDetail[Task Detail Modal<br/>(src/client/board/TaskDetail.tsx)]
  NewTaskModal[New Task Modal<br/>(src/client/board/NewTaskModal.tsx)]
  HostAPI[HttpTaskBoardHostTransport<br/>(src/client/host-api.ts)]

  BoardController --> TaskStore
  BoardController --> TaskRecord
  BoardController --> UseCases
  BoardController --> HostTransport
  SidebarEntry --> BoardController
  BoardView --> BoardController
  BoardView --> TaskDetail
  BoardView --> NewTaskModal
  BoardController -->|calls| HostAPI
```

*The BoardController orchestrates task state with the store and applies domain use cases. The client UI reacts to its snapshot state, rendering the sidebar entry and the main board view with modals.*

Sources:  
`src/core/controller.ts:1-169`,  
`src/core/tasks.ts:1-157`,  
`src/client/index.ts:1-159`,  
`src/client/board/TaskBoard.tsx:1-149`,  
`src/client/board/TaskDetail.tsx:1-149`,  
`src/client/board/NewTaskModal.tsx:1-143`

---

## 3. Host Service, Scheduling & Power Management

The host runtime maintains the authoritative task ledger and executes tasks as per schedules or manual triggers.

### Ledger Storage
- Persists the task ledger as `ledger-v2.json` under `$DSH_HOME/task-board/`.
- Uses atomic file writing with temp files and renaming to avoid corruption.
- Supports schema versions and migration from v2 → v3.
- Enforces concurrency locks to prevent multiple hosts writing concurrently.

### Scheduler & Runner

- Implements a cron-based scheduler supporting 5-field expressions with standard syntax and host-local time zone semantics.
- Skips overdue triggers gracefully without backlog storms.
- Real executions instantiate or reuse DSH sessions, applying pinned workspace, agent preset, permissions, and models.
- Supports continuation of prior sessions if idle and present.
- Execution records encapsulate session IDs, results, timing, and audit metadata.

### Power Inhibitor

- Optionally prevents system idle sleep while any task schedule is armed or session is running.
- Uses platform-specific utilities:
  - macOS: `caffeinate -i -w <host-pid>`
  - Windows: powershell API calls without display inhibit flags
  - Linux: systemd-logind inhibitors (`systemd-inhibit` for idle)
- Provides fallback messages for unsupported platforms.
- Employs backoff retry logic for failed attempts.

### API Routes & Security

- Exposes REST endpoints:  
  - `GET /api/task-board/state`  
  - `GET /api/task-board/events` (SSE)  
  - `POST /api/task-board/action`
- Requires same-origin or loopback origins.
- Supports proxy token authentication with trusted proxy hosts.
- Action bodies are strictly validated, excluding shell commands or arbitrary parameters.
- All changes are eventual from client-contributed actions to confirmed host states.

```mermaid
---
title: "Task Board Host Runtime Components and Flow"
---
graph TD
  Ledger[Ledger Storage<br/>ledger-v2.json]
  Scheduler[Host Scheduler<br/>cron triggers]
  Runner[Host Runner<br/>DSH Session executor]
  PowerHelper[Power Inhibitor<br/>Idle sleep blocker]
  ActionAPI[Host REST API<br/>(state, events, action)]
  Client[Client UI (BoardController)]
  FileLock[Ledger Locking]

  Scheduler -->|checks triggers| Runner
  Runner --> Ledger
  Scheduler --> Ledger
  PowerHelper -.-> Scheduler
  ActionAPI --> Ledger
  Client --> ActionAPI
  FileLock --> Ledger
```

*The host runtime components collaborate to ensure the task ledger stays consistent, executions happen on time, and power states are managed during active workloads.*

Sources:  
`packages/dsh-task-board/README.md:5-111`,  
`src/host-ledger.ts` (mentioned in docs),  
`src/host-service.ts` (mentioned in docs),  
`packages/dsh-task-board/README.zh.md:25-94`

---

## 4. System Integration and Key Concepts

### Task Lifecycle in Brief

| Status    | Description                                   |
| --------- | --------------------------------------------- |
| backlog   | Task queued but not ready                      |
| todo      | Ready for execution                            |
| running   | Currently executing in a DSH session          |
| done      | Execution succeeded                            |
| failed    | Execution finished with error or cancelation  |

### Core Data Entities

| Entity            | Purpose                            |
| ----------------- | ---------------------------------- |
| **TaskRecord**    | Represents a task with metadata, schedule, tags, freeze snapshot, handover bundle |
| **ExecutionRecord** | Tracks each attempt with session ID, start/end time, result, error, initiator |
| **ScheduleRule**   | Cron expression and trigger state attached to a task |
| **TaskTag**        | Label with optional prompt prefix for execution |

### Freeze Snapshot and Continuation Cards

- Paste contents with `<<<FREEZE ... >>>FREEZE` format representing goal, progress, and next steps can be parsed and attached to tasks.
- Snapshots are sanitized (redacted, size-limited) and carry provenance.
- Cards may contain a handover bundle specifying workspace, agent preset, and permission triplets that override defaults during execution.
- Permission elevation requires manual confirmation before execution.

### Projects and Partitioning

- Tasks are optionally pinned to a project (DSH host workspace).
- Board header offers project filtering dropdown, with "All Projects" showing tasks without pins.
- New projects can be registered dynamically via the UI, which calls runtime workspace controller.

---

## 5. Child Pages

For details on the components outlined here, see:

- [Task Board Domain Core & UI](#4.1.1) — Details on the `BoardController` class orchestration, task data models, domain use-cases (create/update/schedule), client UI components including Kanban boards, task detail modals, tagging, and project partitioning.

- [Task Board Host Service, Scheduling & Power](#4.1.2) — Host-side runtime service implementation, including the host ledger storage, runner and execution monitoring, REST API routes, the cron scheduler with DST/time zone handling, and idle-sleep power inhibitor helpers.

---

## Summary

The Task Board plugin centralizes task management in the DSH Host environment, persisting state authoritatively and orchestrating real DSH session executions and scheduling. The client UI provides a rich Kanban interface with features like labels, project filtering, continuation snapshots, and AI parsing but remains a non-authoritative asynchronous view. The integration with DSH core SDKs and strict security and power management considerations ensure reliable, consistent task execution and a scalable programming model.

---

# References & Sources

- `packages/dsh-task-board/README.md:1-35`  
- `packages/dsh-task-board/README.zh.md:5-94`  
- `src/core/controller.ts:1-169`  
- `src/core/tasks.ts:1-157`  
- `src/client/index.ts:1-159`  
- `src/client/board/TaskBoard.tsx:1-149`  
- `src/client/board/TaskDetail.tsx:1-149`  
- `src/client/board/NewTaskModal.tsx:1-143`

---

# Page: Task Board Domain Core & UI

# Task Board Domain Core & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.md](.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-task-board-archive-non-running.zh.md)
- [packages/dsh-task-board/README.i18n.yaml](packages/dsh-task-board/README.i18n.yaml)
- [packages/dsh-task-board/README.md](packages/dsh-task-board/README.md)
- [packages/dsh-task-board/README.zh.md](packages/dsh-task-board/README.zh.md)
- [packages/dsh-task-board/src/client/board.module.css](packages/dsh-task-board/src/client/board.module.css)
- [packages/dsh-task-board/src/client/board/NewTaskModal.tsx](packages/dsh-task-board/src/client/board/NewTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx](packages/dsh-task-board/src/client/board/TaskBoard.tsx)
- [packages/dsh-task-board/src/client/board/TaskCard.tsx](packages/dsh-task-board/src/client/board/TaskCard.tsx)
- [packages/dsh-task-board/src/client/board/TaskDetail.tsx](packages/dsh-task-board/src/client/board/TaskDetail.tsx)
- [packages/dsh-task-board/src/client/index.ts](packages/dsh-task-board/src/client/index.ts)
- [packages/dsh-task-board/src/core/controller.ts](packages/dsh-task-board/src/core/controller.ts)
- [packages/dsh-task-board/src/core/store.ts](packages/dsh-task-board/src/core/store.ts)
- [packages/dsh-task-board/src/core/tasks.ts](packages/dsh-task-board/src/core/tasks.ts)
- [packages/dsh-task-board/src/core/use-cases/task-archive.ts](packages/dsh-task-board/src/core/use-cases/task-archive.ts)
- [packages/dsh-task-board/src/core/use-cases/task-update.ts](packages/dsh-task-board/src/core/use-cases/task-update.ts)
- [packages/dsh-task-board/src/protocol.ts](packages/dsh-task-board/src/protocol.ts)
- [packages/dsh-task-board/tests/archive-controller.spec.ts](packages/dsh-task-board/tests/archive-controller.spec.ts)
- [packages/dsh-task-board/tests/controller.spec.ts](packages/dsh-task-board/tests/controller.spec.ts)
- [packages/dsh-task-board/tests/project-view.spec.tsx](packages/dsh-task-board/tests/project-view.spec.tsx)
- [packages/dsh-task-board/tests/responsive-css.spec.ts](packages/dsh-task-board/tests/responsive-css.spec.ts)
- [packages/dsh-task-board/tests/task-archive.spec.ts](packages/dsh-task-board/tests/task-archive.spec.ts)
- [packages/skins/skin-center/contracts/semantic-attrs-v1.md](packages/skins/skin-center/contracts/semantic-attrs-v1.md)

</details>



## Purpose and Scope

This page documents the core domain logic and user interface implementation for the **Task Board** plugin within the dsh-web codebase. The Task Board provides a **host-authoritative task ledger**, a **kanban-style UI**, and features such as tasks, schedules, tags, project partitioning, and complex execution workflows.

We cover the **BoardController** (the domain orchestrator), task data models and state transitions, the state store, use-cases for task mutations, the protocol interfaces for client-host communication, the React-based kanban components for UI rendering, tags management, and the project partitioning mechanism.

---

## 1. BoardController: Domain Orchestrator

The **BoardController** class is the core orchestrator owning the task ledger state, view state, and driving all modifications through defined use-cases. It handles:

- Managing the in-memory snapshot of tasks, filters, execution options (workspaces, agent presets, models).
- Orchestrating state mutations via actionable use-cases (create/update/delete/schedule/archive/restore).
- Subscribing UI renderers to state changes.
- Persisting task ledger state via an abstracted store interface.
- Mediating navigation awareness with DSH session controller.
- Submitting host-authoritative actions asynchronously over transport.
- Loading initial host ledger snapshot and incremental updates.

Key properties:

- `tasks: TaskRecord[]` – current tasks in-memory.
- `boardOpen: boolean` – UI board open state.
- `archiveView: boolean` – toggle between active/archive task view.
- `selectedTaskId: string|undefined` – currently selected task.
- `executionOptions: ExecutionOptionsSnapshot` – runtime-provided workspaces, presets, models.
- `pendingTaskIds: Set<string>` – IDs of tasks with in-flight mutations.
- `transport?: TaskBoardTransport` – optional Host communication layer.
- `store: TaskStore` – persistent storage implementation.
- `sessions: SessionsControllerFace` – interface to sessions context.

The controller maintains an immutable snapshot view for React UI to subscribe on.

See detailed implementation in [packages/dsh-task-board/src/core/controller.ts:1-169,158-649]().

```mermaid
flowchart TD
  subgraph Host_Ledger
    LedgerFile["$DSH_HOME/task-board/ledger-v2.json"]
  end

  subgraph BoardController
    BC["BoardController"]
    Store["TaskStore interface"]
    Sessions["SessionsControllerFace"]
  end

  subgraph UI_React
    BoardView["TaskBoard React components"]
  end

  Host_Ledger -->|load, save| Store
  Store -->|read/write state| BC
  BC -->|state snapshot| BoardView
  BoardView -->|user actions (create, update, delete)| BC
  BC -->|API actions| Sessions
  BC -->|action sync| LedgerFile
```

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/tests/controller.spec.ts

---

## 2. Task Domain Model and Lifecycle

The core domain model for a task and related entities is defined with immutable pure functions for state transitions.

### TaskRecord Shape and Status

- **TaskStatus:** `backlog | todo | running | done | failed`
- **TaskRecord:** contains properties like `id`, `title`, `description`, `prompt`, `status`, `archivedAt`, optional `freeze` snapshot, `schedule` rules, `handover` bundle, and a list of `tags`.
- **ExecutionRecord:** tracks individual execution attempts (id, sessionId, timestamps, result, error, provenance).
- **ScheduleRule:** cron-based scheduled run definitions per task.
- **TaskTag:** up to 8 tags per task; tags carry name and optional promptPrefix injected into execution prompts.
- **TaskFreeze:** frozen continuation card context snapshot.

### Key Domain Behaviors

- **retainRecentExecutions:** keeps only the latest 20 executions per task.
- **normalizeTags:** cleans persisted tags by trimming, de-duplicating, and validating.
- **isTaskTagList:** strict validation of tags from untrusted input.

Pure task transition functions are provided for mutations: create, update, delete, archive, restore, schedule next run etc.

See model and functions in [packages/dsh-task-board/src/core/tasks.ts:1-157]()

```mermaid
classDiagram
  class TaskRecord {
    +string id
    +string title
    +string description
    +string prompt
    +TaskStatus status
    +number? archivedAt
    +TaskFreeze? freeze
    +ScheduleRule? schedule
    +TaskHandover? handover
    +TaskTag[]? tags
  }

  class ExecutionRecord {
    +string id
    +string? sessionId
    +number startedAt
    +number? endedAt
    +'succeeded'|'failed'|'cancelled'|undefined result
    +string? error
    +string? initiatedBy
    +number? frozenAt
    +string? frozenBy
  }

  class TaskTag {
    +string name
    +string? promptPrefix
  }

  TaskRecord "1" o-- "*" ExecutionRecord : executions
  TaskRecord "*" o-- "*" TaskTag : tags
  TaskRecord "0..1" o-- "1" ScheduleRule : schedule
  TaskRecord "0..1" o-- "1" TaskFreeze : freeze
```

**Sources:** packages/dsh-task-board/src/core/tasks.ts

---

## 3. Task Store

The **TaskStore** interface abstracts persistence backends exposed to the BoardController. It supports:

- `load(): TaskRecord[]` – load all tasks from persistent storage.
- `save(tasks: TaskRecord[]): void` – persist all tasks atomically.

Implementations include in-memory store (for tests) and LocalStorage-based store for client-side persistence.

The store is used by the BoardController to persist mutations and reload ledger state.

See usage in [packages/dsh-task-board/src/core/store.ts](), references in [packages/dsh-task-board/src/core/controller.ts:14-25]()

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/core/store.ts

---

## 4. Use-Cases: Domain Transitions

Task domain transitions are modularized into use-case functions imported and applied by the controller:

- `applyCreateTask`
- `applyUpdateTask`
- `applyDeleteTask`
- `applyArchiveTask`
- `applyRestoreTask`
- `applySetSchedule`
- `applyScheduleNextRun`

Each function receives the current task state(s), input data, and produces a new state or errors immutably.

The controller invokes these functions in reaction to user or programmatic actions, then persists the new state.

See source implementations in [packages/dsh-task-board/src/core/use-cases/task-create.ts](), [task-update.ts](), [task-archive.ts](), [task-schedule.ts]() and usage in [packages/dsh-task-board/src/core/controller.ts:16-19]()

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/core/use-cases/

---

## 5. Host-Client Protocol

The plugin uses a defined protocol for host-authoritative snapshot synchronization and actions submission. The `TaskBoardTransport` interface abstracts:

- `bootstrap(legacy: TaskRecord[]): Promise<TaskBoardSnapshot>`: initial ledger snapshot loading, with legacy fallback.
- `state(): Promise<TaskBoardSnapshot>`: polling or refresh of current ledger snapshot.
- `action(action: TaskBoardAction, initiator?: string): Promise<TaskBoardSnapshot>`: submit a mutation command, optionally indicating the acting DSH session ID (audit metadata).
- `subscribe(listener: (event?: TaskBoardEventPayload) => void): () => void`: receive incremental events.
- `parseDraft(request: TaskBoardParseRequest, signal?: AbortSignal): Promise<TaskBoardParseDraft>`: optional AI parsing of pasted text into task fields.

This interface enables UI to relay user intentions securely and get authoritative updates from the host runtime.

Refer to the protocol definition in [packages/dsh-task-board/src/protocol.ts]() and the transport usage in [packages/dsh-task-board/src/core/controller.ts:29-43]()

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/protocol.ts

---

## 6. React UI Components

The client UI is React-based, driven by BoardController snapshots and user interactions.

### 6.1 Sidebar Entry

- Entry button mounted in the left sidebar.
- Shows icon and label in full mode, icon-only in collapsed rail.
- Clicking opens or closes the main task board view.

See mount and style in [packages/dsh-task-board/src/client/sidebar-entry.ts](), styles in [board.module.css:50-115](),

### 6.2 Task Board View

- A kanban board with 5 columns (`backlog | todo | running | done | failed`).
- Columns contain draggable task cards filtered by search and tags.
- Project partition dropdown to filter by workspace/project.
- Button to create new tasks or register new projects.
- Dedicated "archive view" to show archived tasks.

### 6.3 Task Card

- Shows summary with task title, tags, status dot.
- Color-coded tag badges (consistent color hashing per tag name).
- Selecting a card opens the **Task Detail** panel.

### 6.4 Task Detail

- Full task view: title, description, prompt, freeze snapshot readout.
- Execution history list with individual run details.
- Manual status updates, archive/restore, delete.
- Execution settings pickers for workspace, mode, permission, and model.
- Button to trigger task execution.
- Confirmation dialogs for destructive actions.
  
### 6.5 New Task Modal

- Collects title, description, prompt.
- Allows pasting FREEZE blocks for continuation cards.
- Offers AI parse of pasted text to auto-fill fields via host parseDraft transport.
- Selection of workspace, mode, permission, model.
- Schedule rule editor with cron validation.
- Tag editor component.
- Submits through controller to persist and get host confirmation.

---

### Data Flow in the UI

```mermaid
flowchart LR
  BoardController -->|snapshot| TaskBoard
  TaskBoard -->|select/open| TaskDetail
  TaskDetail -->|update| BoardController
  TaskDetail -->|execute| BoardController
  TaskBoard -->|filter by tags/projects| BoardController
  NewTaskModal -->|create| BoardController
  BoardController -->|persist & sync| HostTransport
  HostTransport -->|confirm & snapshot| BoardController
```

All UI components subscribe to immutable snapshots from the `BoardController` and render reactively. Modifications flow back as commands to the controller.

See component mounts and logic in:

- [packages/dsh-task-board/src/client/index.ts:6-159]()
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx:1-149]()
- [packages/dsh-task-board/src/client/board/TaskDetail.tsx:1-149]()
- [packages/dsh-task-board/src/client/board/NewTaskModal.tsx:1-143]()

Styles are scoped under `data-dsh-taskboard-view` and `data-dsh-plugin="task-board"` with light/dark theme tokens in [board.module.css]().

**Sources:** 
- packages/dsh-task-board/src/client/index.ts
- packages/dsh-task-board/src/client/board/TaskBoard.tsx
- packages/dsh-task-board/src/client/board/TaskDetail.tsx
- packages/dsh-task-board/src/client/board/NewTaskModal.tsx
- packages/dsh-task-board/src/client/board.module.css

---

## 7. Tags

Tasks may have up to 8 tags, each with:

- A unique trimmed name (max 32 chars).
- Optional execution prompt prefix injected at run time.

Features:

- Tag badges on cards.
- Multi-select tag filters in board header.
- Tags colors are deterministic hashed tones; no stored color value.
- Tags with promptPrefix inject instructions into task prompts.
- Tags are editable after first task execution to shape future runs.
- Tag validation and normalization applies on load and update.

Tag filtering logic conjunctively matches all selected labels.

See domain tag type and utilities in [src/core/tasks.ts:98-157](), filtering helpers in [src/client/board/TaskBoard.tsx:33-38]()

```mermaid
graph TB
  TaskRecord -->|has many| TaskTag
  TaskTag -->|name + promptPrefix| Execution Prompt Injection
  TaskBoardUI -->|multi-select tag filter| BoardController
  BoardController -->|tag-based filter| visible tasks
```

**Sources:** packages/dsh-task-board/src/core/tasks.ts, packages/dsh-task-board/src/client/board/TaskBoard.tsx

---

## 8. Project Partitioning

This feature partitions the task board by **DSH projects** (workspaces):

- The board header gains a project dropdown.
- Selecting a project filters tasks to those pinned to that workspace (tasks without pinned workspace show only under "all projects").
- The "new task" form pre-selects the current project as default workspace.
- A "new project" option triggers registering a new host directory workspace at runtime.
- Permissions control whether "register new project" is offered.
- The controller stores available workspace options in its `executionOptions.workspaces`.
- Workspace creation async flow is exposed by the controller.

The partition partitioning implementation leverages workspace controller integration (from the runtime environment) coordinated in the BoardController.

See UI logic and project handling in the board component at [packages/dsh-task-board/src/client/board/TaskBoard.tsx:60-149](), workspace creation code in [src/core/controller.ts:70-83]().

```mermaid
flowchart LR
  RuntimeWorkspaceController --> BoardController["BoardController executionOptions.workspaces"]
  BoardController --> TaskBoardUI["Project Filter Dropdown"]
  TaskBoardUI -->|selection| BoardController
  BoardController -->|filtered tasks| displayedTasks
  TaskBoardUI -->|new project action| BoardController
  BoardController -->|async register workspace| RuntimeWorkspaceController
```

**Sources:** packages/dsh-task-board/src/core/controller.ts, packages/dsh-task-board/src/client/board/TaskBoard.tsx

---

## 9. Semantic Attributes and CSS Conventions

The Task Board defines and uses semantic `data-dsh-part` attributes as part of the dsh-web skin/decoration system for styling and behavioral anchoring:

- `data-dsh-part="sidebar-entry"` on sidebar entry button.
- `data-dsh-part="header"`, `column`, `card`, `detail` on board elements.
- `data-dsh-part="tag-filter"`, `tag-chip`, `tag-badge` for tags.
- `data-dsh-part="project-filter"` on the project partition dropdown element.
- CSS scoped in `board.module.css` applies styles using these attributes.
- Colors and theming follow the base dsh tokens and skin system.
- No global CSS leakage; modular and strict styling is enforced.

The semantic attributes for the board components are part of the broader dsh skin semantic attributes in the skin-center repository `[packages/skins/skin-center/contracts/semantic-attrs-v1.md]`.

```mermaid
graph LR
  UIElement1["Sidebar entry"] --> |data-dsh-part="sidebar-entry"| CSSStyles
  UIElement2["Board header"] --> |data-dsh-part="header"| CSSStyles
  UIElementN["Tag filter"] --> |data-dsh-part="tag-filter"| CSSStyles
  CSSStyles --> ThemeTokens["--dsw-* tokens"]
```

**Sources:** packages/dsh-task-board/src/client/board.module.css, packages/skins/skin-center/contracts/semantic-attrs-v1.md

---

# Summary Mermaid Diagram: Natural Language to Code Entities

```mermaid
flowchart TB
  %% Natural Language Layer
  subgraph Natural_Language_Space
    TaskBoard["Task Board"]
    Tasks["Tasks"]
    Tags["Tags"]
    Projects["Project Partition"]
    Schedule["Scheduling"]
    UI["User Interface"]
  end

  %% Code Entity Layer
  subgraph Code_Entity_Space
    BoardController[/"BoardController\n(src/core/controller.ts)"/]
    TasksModel[/"TaskRecord, ExecutionRecord\n(src/core/tasks.ts)"/]
    UseCases["Use-cases\n(task-create/update/delete/archive/schedule)\n(src/core/use-cases/)"]
    TaskStore["TaskStore Interface\n(src/core/store.ts)"]
    HostTransport["TaskBoardTransport\n(src/core/controller.ts)"]
    Protocol["Protocol Types\n(src/protocol.ts)"]
    BoardUI["React Kanban Components\n(src/client/board/*.tsx)"]
    SidebarEntry["Sidebar Entry\n(src/client/sidebar-entry.ts)"]
    TagManagement["Tag Filtering\n(src/client/board/TaskBoard.tsx)"]
    ProjectPartition["Project Partition\n(src/client/board/TaskBoard.tsx, core/controller.ts)"]
    CSSModule["Scoped CSS\n(board.module.css)"]
    SemanticAttrs["Semantic Attributes\n(skin-center/contracts/semantic-attrs-v1.md)"]
  end

  %% Edges illustrating mapping
  TaskBoard --> BoardController
  Tasks --> TasksModel
  Tasks --> UseCases
  Tasks --> TaskStore
  Tasks --> HostTransport
  Tags --> TagManagement
  Projects --> ProjectPartition
  Schedule --> UseCases
  Schedule --> BoardController
  UI --> BoardUI
  UI --> SidebarEntry
  UI --> CSSModule
  UI --> SemanticAttrs

  BoardController --> HostTransport
  BoardController --> TaskStore
  BoardController --> UseCases
  BoardController --> BoardUI
  BoardUI --> CSSModule
  BoardUI --> SemanticAttrs
```

---

# References

- packages/dsh-task-board/src/core/controller.ts
- packages/dsh-task-board/src/core/tasks.ts
- packages/dsh-task-board/src/core/store.ts
- packages/dsh-task-board/src/core/use-cases/
- packages/dsh-task-board/src/protocol.ts
- packages/dsh-task-board/src/client/index.ts
- packages/dsh-task-board/src/client/board/TaskBoard.tsx
- packages/dsh-task-board/src/client/board/TaskDetail.tsx
- packages/dsh-task-board/src/client/board/NewTaskModal.tsx
- packages/dsh-task-board/src/client/board.module.css
- packages/skins/skin-center/contracts/semantic-attrs-v1.md
- packages/dsh-task-board/tests/controller.spec.ts

---

# Page: Task Board Host Service, Scheduling & Power

# Task Board Host Service, Scheduling & Power

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.md](.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.md)
- [.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.zh.md](.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.md](.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.md](.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.zh.md](.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.md](.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.md)
- [.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.zh.md](.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.zh.md)
- [.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.i18n.yaml](.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.i18n.yaml)
- [.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.md](.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.md)
- [packages/dsh-git-graph/src/core/git-command.ts](packages/dsh-git-graph/src/core/git-command.ts)
- [packages/dsh-git-graph/src/core/types.ts](packages/dsh-git-graph/src/core/types.ts)
- [packages/dsh-git-graph/tests/core.spec.ts](packages/dsh-git-graph/tests/core.spec.ts)
- [packages/dsh-task-board/AGENTS.md](packages/dsh-task-board/AGENTS.md)
- [packages/dsh-task-board/src/client/host-api.ts](packages/dsh-task-board/src/client/host-api.ts)
- [packages/dsh-task-board/src/core/schedule.ts](packages/dsh-task-board/src/core/schedule.ts)
- [packages/dsh-task-board/src/host-ledger.ts](packages/dsh-task-board/src/host-ledger.ts)
- [packages/dsh-task-board/src/host-routes.ts](packages/dsh-task-board/src/host-routes.ts)
- [packages/dsh-task-board/src/host-runner.ts](packages/dsh-task-board/src/host-runner.ts)
- [packages/dsh-task-board/src/host-service.ts](packages/dsh-task-board/src/host-service.ts)
- [packages/dsh-task-board/src/index.ts](packages/dsh-task-board/src/index.ts)
- [packages/dsh-task-board/src/power-inhibitor.ts](packages/dsh-task-board/src/power-inhibitor.ts)
- [packages/dsh-task-board/tests/handover-ui.spec.tsx](packages/dsh-task-board/tests/handover-ui.spec.tsx)
- [packages/dsh-task-board/tests/host-api.spec.ts](packages/dsh-task-board/tests/host-api.spec.ts)
- [packages/dsh-task-board/tests/host-ledger.spec.ts](packages/dsh-task-board/tests/host-ledger.spec.ts)
- [packages/dsh-task-board/tests/host-routes.spec.ts](packages/dsh-task-board/tests/host-routes.spec.ts)
- [packages/dsh-task-board/tests/host-runner.spec.ts](packages/dsh-task-board/tests/host-runner.spec.ts)
- [packages/dsh-task-board/tests/host-service.spec.ts](packages/dsh-task-board/tests/host-service.spec.ts)
- [packages/dsh-task-board/tests/power-inhibitor.spec.ts](packages/dsh-task-board/tests/power-inhibitor.spec.ts)
- [packages/dsh-task-board/tests/power-native-smoke.spec.ts](packages/dsh-task-board/tests/power-native-smoke.spec.ts)
- [packages/dsh-task-board/tests/schedule-dst.spec.ts](packages/dsh-task-board/tests/schedule-dst.spec.ts)
- [packages/dsh-task-board/tests/schedule.spec.ts](packages/dsh-task-board/tests/schedule.spec.ts)

</details>



This page documents the internal architecture and implementation details of the Task Board's host side components focused on ledger management, execution scheduling with cron support, HTTP API routes, and power management to prevent idle system sleep during active tasks. Targeted at developers working on the `dsh-task-board` plugin host runtime, it covers the core classes `HostTaskLedger`, `TaskBoardHostService`, scheduler and DST handling, host routes, as well as the native power inhibitor integration.

---

## 1. Overview and Purpose

The Task Board plugin for DeepSeek Harness (DSH) implements a host-authoritative ledger of tasks, a cron-style scheduling system for automated runs, and session-based task execution. This host service controls task lifecycle, execution sessions, schedule ticks, and power management on the host machine platform.

Key responsibilities include:  
- Maintaining a durable and consistent **ledger** of tasks, executions, and scheduling metadata on disk.  
- Scheduling due tasks based on cron expressions, with correct timezone and Daylight Saving Time (DST) awareness.  
- Launching and reconciling execution sessions via a gateway API to underlying runtime agents.  
- Exposing the REST API endpoints for the client UI and other consumers.  
- Managing platform-specific power inhibitors to prevent idle sleep while active tasks or schedules exist.

The components interact to provide a robust continuous task automation orchestrated by the host, decoupled from UI lifecycles.

---

## 2. Host Ledger: `HostTaskLedger`

### Role

`HostTaskLedger` is the core persistency engine holding the full state of tasks, their executions, and scheduler metadata. It provides transactional, idempotent methods for applying task-related actions, managing revisions, and maintaining an in-memory runtime view.

### Data Model

- **LedgerDocument**: The on-disk format with fields:
  - `schemaVersion`: Current ledger schema version.
  - `revision`: Monotonically increasing change revision number.
  - `tasks`: An array of `TaskRecord` objects representing each task.
  - `scheduler`: Snapshot metadata supporting task scheduling.
  - `recentRequests`: Cache of recent processed requests with their fingerprints for deduplication.

- **TaskRecord**: Core task data including task ID, title, prompt, executions, status, schedule, etc.

- **ExecutionRecord**: Represents a single execution attempt of a task, with start/end timestamps, sessionId, result, and error states.

- **PersistedScheduler**: Holds schedule-related state including timezone and ledger identifier.

### Important Interfaces / Types

- `LedgerState`: Current live ledger state exported by `HostTaskLedger` with revision, tasks, and scheduler info.  
- `OpenedRun`: Represents a running task + execution pair triggered by the host scheduler.  
- `OpenExecutionReference`: Lightweight snapshot referencing a running execution.  
- `DueScheduleReference`: Reference to the next run moment for a scheduled task.

### Key Features

- **Durable atomic file writes**: Ledger documents are serialized and saved atomically to disk using temporary files and renames to avoid corruption.  
- **Request deduplication**: Recent requests are cached by requestId and fingerprint to avoid reprocessing duplicates.  
- **Process liveness checks**: Robust handling of execution session owner processes, using platform-specific probing (`processState(pid)`, `/proc` reads, `ps` command, etc.) to detect zombie or dead processes locking the ledger.  
- **Legacy schema and migration support**: Includes schema versioning and conditional upgrades on load.  
- **Deep copy cloning** of tasks for safe state exposure.  
- **Filtering open executions** to track active runs.  

### Process State and Alive Detection

`processState(pid)` and `processIsAlive(pid)` perform nuanced platform checks:  
- On Linux, reading `/proc/<pid>/stat` for single-letter process states including zombie ('Z') detection.  
- On POSIX, fallback to spawning `ps -o stat=` as a subprocess.  
- Windows returns undefined state but uses `process.kill(pid, 0)` as a liveness probe.  
- Dead processes ('Z','X') are treated as non-alive to avoid stale PID locks blocking startup.

This avoids indefinite startup deadlock if a crashed host left stale child process PID locks.

---

## 3. Host Execution Runner: `HostExecutionRunner`

### Role

Handles launching sessions to execute task prompts via a Gateway interface, managing the lifecycle of an execution session, and dispatching command lines into sessions.

### Interfaces

- Accepts a `TypertGateway` for invoking remote APIs.  
- Works with `SessionCommandDispatcher` to run commands within a session.  
- Uses `TaskBoardWorkspaceRegistry` to validate workspace contexts before launch.  

### Features

- Controls the session creation/rename/prompt flow to start execution agents with correct runtime context.  
- Supports session reuse optimizations to avoid redundant session creation.  
- Wraps error scenarios like `SessionLaunchError` to recover and reconcile failed launches.

---

## 4. Task Board Host Service: `TaskBoardHostService`

### Overview

The main orchestrator coordinating the ledger, runner, and system power inhibitor. It manages polling, schedule ticking, session launching, and power management.

### Key Properties and Methods

- `ledger: HostTaskLedger` : The task ledger instance.  
- `runner: HostExecutionRunner` : The execution session launcher.  
- `power: PowerInhibitor` : The active power inhibitor to prevent idle sleep.  
- `start()` / `dispose()` : Start and dispose of scheduled polling and ticking intervals.  
- `apply(requestId, action, initiator)` : Apply task board actions atomically to the ledger, launching execution as needed.  
- Scheduling and session polling happen on set intervals (`SESSION_POLL_MS=5s`, `SCHEDULE_TICK_MS=30s`), augmented by manual triggers.  
- `setConfiguration(active: boolean, preventIdleSleep: boolean)` toggles active state and idle sleep prevention dynamically.

### Scheduling Logic (Ticking)

- The schedule tick evaluates which cron-scheduled tasks are due, launches one due run per tick to avoid overlap.  
- Honors task archived/disabled state and legacy schedule flags to skip inappropriate tasks.  
- Rolls schedule "next run" times forward using `nextRunAtMs` respecting local host timezone and DST.  
- Skips ticks on recovery with stale data to avoid duplicate runs.

### Session Polling & Reconciliation

- Polls the `HostExecutionRunner` for the status of running sessions.  
- Updates `power` inhibitor reasons with running session counts and armed schedules.  
- Tracks session idle IDs for session reuse optimization.

### Power Inhibitor Integration

- Calls `power.updateReasons()` with current running sessions and armed schedules count and session state.  
- Updates power inhibitor `enabled` state based on plugin active state and configuration for preventing idle sleep.  
- Reacts to power inhibitor phase changes with event emissions to subscribers.

---

## 5. Cron Schedule and DST Handling

### Validation and Parsing

- Cron expressions are validated by `isValidCron(expr: string): boolean` supporting 5-part cron syntax (minute, hour, day, month, weekday).  
- `parseCron(expr: string)` parses each field into sets of valid values, supporting ranges, lists, steps, and wildcards.  
- Supports normalization of weekday 7 → 0 (Sunday).  
- Rejects malformed or out-of-range expressions.

### Next Run Calculation (`nextRunAtMs`)

- Computes the next scheduled run time in host local timezone (Unix ms epoch) strictly after a given timestamp, honoring all cron fields correctly.  
- Supports crossing minute, hour, day, month, and weekday boundaries correctly.  
- Implements OR semantics between day-of-month and weekday restrictions per standard cron.  
- Returns undefined if no valid next run time found (e.g. impossible dates like Feb 30).  
- Correctly finds leap-day occurrences.

### DST Implications

- Runs scheduled with cron are evaluated in the host's local timezone, which implicitly handles DST transitions.  
- The host's timezone is discovered via `Intl.DateTimeFormat().resolvedOptions().timeZone`.  
- By storing `nextRunAt` as ms epochs, the scheduler rolls over timing accurately across DST switches.

---

## 6. Host API Routes

### `makeTaskBoardRoutes`

This function sets up HTTP routes exposed by the host webserver plugin to serve Task Board API endpoints:  

- `/api/task-board/state` (GET): Returns the current full ledger snapshot, including tasks, scheduler, and power status.  
- `/api/task-board/action` (POST): Accepts task board action envelopes (create, update, delete, import, schedule adjustments) and applies them atomically.  
- `/api/task-board/parse` (POST): Parses pasted text into task drafts via optional LLM service if installed.  
- `/api/task-board/events` (SSE): Streams task board event updates for UI synchronization.

### Route Security and Access Control

- Enforces request origin guard for same-origin and loopback socket checks.  
- Supports optional trusted authenticated proxy hosts with a signed proxy token header, preventing unauthorized remote manipulation.  
- Limits JSON body sizes and request methods strictly.  
- Provides detailed error responses via standardized JSON objects.

---

## 7. Power Inhibitor (`PowerInhibitor`)

### Purpose

The power inhibitor prevents the host system from entering idle sleep mode while there are active task executions, armed schedules, or uncertain session state. This ensures tasks keep running uninterrupted.

### Platform Support

- **macOS**: Spawns `/usr/bin/caffeinate` helper with flags to inhibit idle sleep and display sleeping (optional) referencing own PID.  
- **Windows**: Spawns PowerShell script using Win32 APIs with `SetThreadExecutionState` flags to inhibit system idle sleep.  
- **Linux**: Uses a static systemd idle inhibitor helper process, connected via stdin to prevent sleep.

Platforms unsupported for power inhibitor simply report "unsupported" phase and do not spawn any helper.

### Lifecycle and State Machine

- Enabled/disabled state toggles spawning or terminating the helper process.  
- Tracks multiple "reasons" to inhibit (number of running sessions, armed schedules, session state known).  
- Aggregates reasons into spawning a single power inhibitor instance or terminating it once reasons drop to zero.  
- Emits events signalling phase changes: `idle`, `acquiring`, `active`, `error`, `unsupported`.  
- Implements progressive retry/backoff on helper process failures, avoiding continuous crash loops.  
- Safely disposes helper on host shutdown or configuration changes.

---

## 8. Dataflow and Integration

The following diagram maps the main components and their interactions:

```mermaid
flowchart TB
  subgraph Host Environment
    HW["Host Machine / OS"]
    PowerInhibitor["PowerInhibitor\n(platform-specific)"]
  end

  subgraph TaskBoard Host Runtime
    Ledger["HostTaskLedger\n(persistent task/execution state)"]
    Runner["HostExecutionRunner\n(session launch & command dispatch)"]
    Service["TaskBoardHostService\n(scheduling, polling, power management)"]
    Routes["Host HTTP Routes\n(/api/task-board/* REST API)"]
  end

  subgraph External Services
    Gateway["TypertGateway\n(remote session RPC)"]
    WorkspaceRegistry["Workspace Registry\n(workspace validation)"]
    Commands["SessionCommandDispatcher\n(command execution interface)"]
  end

  ClientUI["Client UI\n(plotting & user triggers)"]

  HW --> PowerInhibitor
  PowerInhibitor -.-> Service

  Ledger <--> Service
  Runner <--> Service
  Service --> Routes
  Routes --> ClientUI

  Gateway --> Runner
  WorkspaceRegistry --> Runner
  Commands --> Runner
```

- `TaskBoardHostService` orchestrates the ledger state, polls running executions, fires schedule ticks to run due tasks, and updates the power inhibitor accordingly.  
- `HostTaskLedger` safely persists tasks, schedules, executions, and exposed snapshots for API usage.  
- `HostExecutionRunner` handles launching and commanding execution sessions via the `TypertGateway` RPC API, incorporating workspace and permission validations.  
- `Host HTTP Routes` expose RESTful endpoints protecting access through loopback and origin checks, facilitating client UI synchronization and commands.  
- `PowerInhibitor` interacts with host OS facilities to prevent idle sleep while tasks run or schedules are armed.

---

## 9. Summary of Key Classes and Functions

| Name                    | Location                      | Purpose                                                                         |
|-------------------------|-------------------------------|---------------------------------------------------------------------------------|
| `HostTaskLedger`        | `src/host-ledger.ts`          | Persistent on-disk ledger of tasks, executions, and schedule metadata.          |
| `HostExecutionRunner`   | `src/host-runner.ts`          | Launches and manages task execution sessions via gateway and commands.          |
| `TaskBoardHostService`  | `src/host-service.ts`         | Orchestrates ledger, runner, schedule ticking, session polling, and power state.|
| `makeTaskBoardRoutes`   | `src/host-routes.ts`          | Defines HTTP API routes for client UI and external access with security guards. |
| `PowerInhibitor`        | `src/power-inhibitor.ts`      | Platform-native idle sleep prevention helper process management.                 |
| `isValidCron`, `nextRunAtMs` | `src/core/schedule.ts`    | Validate and compute next schedule times supporting cron syntax and DST.        |
| `processState`, `processIsAlive` | `src/host-ledger.ts`    | Cross-platform subprocess state and liveness checking.                           |
| `promptText`            | `src/host-runner.ts`          | Compose execution prompt text wrapped with provenance and warnings.              |

---

## 10. Chronological Dataflow Example During a Schedule Tick

```mermaid
sequenceDiagram
    participant Service as TaskBoardHostService
    participant Ledger as HostTaskLedger
    participant Runner as HostExecutionRunner
    participant Power as PowerInhibitor

    Service->>Ledger: Query tasks with enabled schedules and nextRunAt <= now
    Ledger-->>Service: Return due scheduled tasks
    alt Due tasks found
        Service->>Ledger: Create execution record for due task
        Ledger-->>Service: Return execution info (OpenedRun)
        Service->>Runner: Launch new execution session for task
        Runner-->>Service: Return sessionId or error
        Service->>Ledger: Attach sessionId and mark execution started
        Service->>Power: Update reasons for running sessions and armed schedules
    else No due tasks
        Service->>Power: Update reasons only with armed schedules count
    end
```

During schedule ticks, only one due run is launched per tick to avoid concurrency conflicts, and schedule nextRunAt fields are rolled forward appropriately.

---

## 11. Power Inhibitor Lifecycle Statechart

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> acquiring: wake-up + prevent idle sleep
    acquiring --> active: helper ready
    active --> idle: all reasons cleared, helper stopped
    active --> error: helper crashes or errors
    error --> acquiring: retry with backoff timer
    idle --> unsupported: unsupported platform detected
```

This illustrates the transitions of the `PowerInhibitor` as it manages the platform-dependent helper process for power state control.

---

## Sources

- `packages/dsh-task-board/src/host-ledger.ts:1-176,180-903`  
- `packages/dsh-task-board/src/host-runner.ts:1-155`  
- `packages/dsh-task-board/src/host-service.ts:1-171,172-282`  
- `packages/dsh-task-board/src/host-routes.ts:1-160,161-258`  
- `packages/dsh-task-board/src/power-inhibitor.ts:1-239`  
- `packages/dsh-task-board/src/core/schedule.ts:1-227`  
- `packages/dsh-task-board/src/index.ts:1-142`  
- `packages/dsh-task-board/tests/host-ledger.spec.ts:1-152`  
- `packages/dsh-task-board/tests/host-service.spec.ts:1-154`  
- `packages/dsh-task-board/tests/host-runner.spec.ts:1-159`  
- `packages/dsh-task-board/tests/schedule.spec.ts:1-153`  
- `packages/dsh-task-board/tests/power-inhibitor.spec.ts:1-164`

---

# Page: Remote Web UI

# Remote Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-i18n/src/client/ru/remote-web-ui.ts](packages/dsh-i18n/src/client/ru/remote-web-ui.ts)
- [packages/dsh-remote-web-ui/README.i18n.yaml](packages/dsh-remote-web-ui/README.i18n.yaml)
- [packages/dsh-remote-web-ui/README.md](packages/dsh-remote-web-ui/README.md)
- [packages/dsh-remote-web-ui/README.zh.md](packages/dsh-remote-web-ui/README.zh.md)
- [packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx](packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/RemotePanel.tsx](packages/dsh-remote-web-ui/src/client/RemotePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/locales.ts](packages/dsh-remote-web-ui/src/client/locales.ts)
- [packages/dsh-remote-web-ui/src/client/pair-api.ts](packages/dsh-remote-web-ui/src/client/pair-api.ts)
- [packages/dsh-remote-web-ui/src/client/remote-channel.ts](packages/dsh-remote-web-ui/src/client/remote-channel.ts)
- [packages/dsh-remote-web-ui/src/client/remote.module.css](packages/dsh-remote-web-ui/src/client/remote.module.css)
- [packages/dsh-remote-web-ui/src/index.ts](packages/dsh-remote-web-ui/src/index.ts)
- [packages/dsh-remote-web-ui/src/pairing.persist.test.ts](packages/dsh-remote-web-ui/src/pairing.persist.test.ts)
- [packages/dsh-remote-web-ui/src/pairing.ts](packages/dsh-remote-web-ui/src/pairing.ts)
- [packages/dsh-remote-web-ui/src/remote-api.ts](packages/dsh-remote-web-ui/src/remote-api.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-boot.ts](packages/dsh-remote-web-ui/src/remote-channel-boot.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-rules.ts](packages/dsh-remote-web-ui/src/remote-channel-rules.ts)
- [packages/dsh-remote-web-ui/src/remote-methods.ts](packages/dsh-remote-web-ui/src/remote-methods.ts)
- [packages/dsh-remote-web-ui/src/routes.ts](packages/dsh-remote-web-ui/src/routes.ts)
- [packages/dsh-remote-web-ui/tests/pairing.spec.ts](packages/dsh-remote-web-ui/tests/pairing.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-api.spec.ts](packages/dsh-remote-web-ui/tests/remote-api.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-contract.spec.ts](packages/dsh-remote-web-ui/tests/remote-contract.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx](packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts](packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts)
- [packages/dsh-remote-web-ui/tests/routes.spec.ts](packages/dsh-remote-web-ui/tests/routes.spec.ts)

</details>



The **Remote Web UI** feature in the dsh-web codebase enables seamless cross-device sharing of the DeepSeek Harness (DSH) Web GUI. It allows users to pair a phone or another computer to run the *same official Web GUI instance* their main machine is running. This sharing leverages a secure pairing mechanism with one-time tokens, gated remote channels, and optional networking setups including LAN binding and internet-accessible tunnels. The remote interface adapts responsively for mobile devices and also supports in-place self-updates.

This page provides a high-level overview of the main capabilities and how they interact conceptually in dsh-remote-web-ui. For detailed implementation and API references, refer to the linked child pages.

---

## 1. Overview

The Remote Web UI is implemented as a dual-faced plugin package consisting of:

- **Host half**: Runs in the main harness instance and manages pairing tokens, device sessions, the `/api/pair` route family routes (issue, accept, stop, heartbeat, status, events), and the gated `/remote` channel that proxies data to paired devices. It also provides the LAN bind toggle for network exposure, firewall rule maintenance, and update control endpoints (`/api/update`).

- **Browser half**: Injected into the Web GUI client on all origins. It renders UI elements such as the pairing sidebar entry (phone icon next to the settings button), the pairing panel with QR code and linking, the authorized device roster, and the mobile adaptation layer for portrait touch devices. It also runs the self-update sidebar trigger and update panel.

The feature ties closely into the DSH profile and bundle system, installing cleanly with `dsh plugin --profile web add @linxin666/dsh-remote-web-ui` or as part of the all-in-one aggregate package.

![Plugin Host & Browser Half Overview](mermaid)
```mermaid
flowchart LR
  HostHalf["Host Half\n(PairingService, /api/pair routes, Remote API Channel,\nLAN bind toggle, firewall, update API)"]
  BrowserHalf["Browser Half\n(Pairing sidebar entry, Pairing Panel, QR Code,\nAuthorized Devices list, Mobile Adaptation Layer,\nUpdate Panel)"]
  Style HostHalf fill:#fff,stroke:#000,stroke-width:1px
  Style BrowserHalf fill:#fff,stroke:#000,stroke-width:1px
  HostHalf -- provides --> BrowserHalf
```
Sources: packages/dsh-remote-web-ui/README.md:1-35, packages/dsh-remote-web-ui/src/index.ts:1-145

---

## 2. Pairing & Gated Remote Channel

Central to the remote web UI is the **pairing system**, which ensures secure access control by issuing one-time pairing tokens. Scanning a QR code or opening a pairing link on a remote device binds it as a trusted device session. Only one active pairing token exists at a time; refreshing regenerates it and invalidates the prior token.

Paired devices communicate over a gated `/remote` API channel. This channel proxies requests back to the host's loopback `/api`, ensuring local plugin fences and authentication continue to enforce user authorization. Devices not paired see a guided blocking page on attempts to access `/remote`.

The pairing endpoints (`/api/pair/*`) include logic for:

- Issue and revoke of tokens
- Accepting pairing (setting device cookies)
- Heartbeat and presence status reporting
- Streaming live device status events to the UI panel

This mechanism is the keystone of secure remote access, balancing ease of use and rigorous session control. It also enforces that paired devices are full-control credentials.

For detailed protocols, token lifecycle, and API routes see [Pairing & Gated Remote Channel](#4.2.1).

```mermaid
graph TD
  User[User with Phone or PC]
  PairingPanel["Pairing Panel\n(QR + Link)"]
  HostService["Host PairingService\n(manages tokens, devices)"]
  ApiPair["/api/pair Route Family"]
  RemoteChannel["Gated /remote Channel\n(cookie confirms pairing)"]
  LoopbackProxy["Loopback Proxy to /api"]
  
  User -- scans QR / opens link --> PairingPanel
  PairingPanel -- calls --> ApiPair
  ApiPair -- consults --> HostService
  RemoteChannel -- gate checks --> HostService
  RemoteChannel -- proxies requests --> LoopbackProxy
  LoopbackProxy -- forwards to --> HostService
```
Sources: packages/dsh-remote-web-ui/README.md:1-35, packages/dsh-remote-web-ui/src/routes.ts:1-150, packages/dsh-remote-web-ui/src/remote-api.ts:1-168, packages/dsh-remote-web-ui/src/pairing.ts

---

## 3. Tunnels, Public Base & Relay

To enable **remote access beyond LAN boundaries**, the Remote Web UI integrates with Cloudflare `cloudflared` tunnels. It supports:

- **AutoTunnel**: the plugin runs a Cloudflare quick tunnel automatically without user setup, continuously updating the public URL the QR code points to.

- **Fixed Relay Registry**: A persistent stable hostname in the form `<id>.dsh-market.com` is registered at the market service as a relay. This hostname never changes across restarts, ensuring bookmarked URLs and cached pairings remain valid.

- **Named Tunnels**: Using user-provided Cloudflare tunnel tokens and configured public base URLs, this mode offers fixed custom domain names in your own domain for the tunnel endpoint.

- **Manual Tunnel Config**: Users may manually expose local ports via `cloudflared` or similar, and specify the public URL in settings.

A fallback grace period and reconnection logic ensures transient network disruptions don't break pairing. The public base URL is a key piece of configuration for constructing the QR code and signaling trust.

For complete tunnel management flow, lifecycle, and registry integration details, see [Tunnels, Public Base & Relay](#4.2.2).

```mermaid
flowchart LR
  HostInstance["Local dsh-web Instance"]
  Cloudflared["Cloudflare Tunnel (cloudflared)"]
  RelayRegistry["dsh-market Relay Registry\n(<id>.dsh-market.com)"]
  MobileDevice["Remote Phone"]
  TunnelUrl["Public URL\n(e.g. https://abc.trycloudflare.com)"]
  
  HostInstance -- autoTunnel runs --> Cloudflared
  Cloudflared -- reports URL --> HostInstance
  HostInstance -- registers --> RelayRegistry
  MobileDevice -- pairs via --> TunnelUrl
  RelayRegistry -- redirects --> TunnelUrl
```
Sources: packages/dsh-remote-web-ui/README.md:60-110, packages/dsh-remote-web-ui/src/tunnel.ts, packages/dsh-remote-web-ui/src/relay-registry.ts

---

## 4. Mobile Adaptation & Self-Update

The Remote Web UI enhances the user experience on mobile and portable devices with a **mobile adaptation layer** that:

- Activates in portrait orientation with coarse pointer and narrow viewport (<1100px).
- Injects style overrides via CSS Modules with semantic suffix selectors to provide large touch targets, safe-area padding, compact typography, and tailored layouts.
- Provides a draggable whale-shaped button to toggle the sidebar on small screens.
- Implements touch gestures: left swipe collapses sidebar; right swipe opens it; long press shows context menus.
- Adjusts input behavior to prevent unwanted zoom on iOS and suppress spurious virtual keyboard pops.
- Hides desktop-only plugin UI components (e.g., SSH terminal, task board, pet, skill explorer) from mobile views.
- Allows forced opt-out via session storage toggle.

In terms of distribution, the **self-update system** in the sidebar footer checks GitHub releases for newer dsh-web versions and allows one-click verified updates, displaying release notes in a dedicated panel. The update flow respects supply chain protection with cooldown and supports development mode safely.

The mobile adaptation and update features run entirely on the browser half of the plugin and are tightly integrated with the sidebar UI.

For comprehensive details of mobile-specific UI patches, gesture handling, update route, and panel workflows, see [Mobile Adaptation & Self-Update](#4.2.3).

```mermaid
flowchart LR
  BrowserHalf["Browser Half\n(RemoteEntry + RemotePanel)"]
  MobileLayer["Mobile Adaptation Layer\nCSS, Touch Gestures, Whale Button"]
  UpdateFlow["Update Flow\nCheck releases, show UpdatePanel, run update"]
  Sidebar["Sidebar\n(phone icon + update trigger)"]
  
  BrowserHalf -- renders --> Sidebar
  Sidebar -- injects --> MobileLayer
  Sidebar -- manages --> UpdateFlow
```
Sources: packages/dsh-remote-web-ui/README.md:19-31, packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx, packages/dsh-remote-web-ui/src/client/remote.module.css, packages/dsh-remote-web-ui/src/update.ts

---

## Summary of Subpages in Remote Web UI

You can dive into the following subpages for detailed working knowledge, design, usages, and code references:

| Subpage                          | Description                                                                                   |
|---------------------------------|-----------------------------------------------------------------------------------------------|
| [Pairing & Gated Remote Channel](#4.2.1) | Deep dive into pairing tokens, device sessions, route handling, remote-api proxy, gating rules. |
| [Tunnels, Public Base & Relay](#4.2.2)  | Detailed tunnel setup including autoCloudflare tunnels, relay registry, public base URLs.     |
| [Mobile Adaptation & Self-Update](#4.2.3)| Mobile UI adaptation techniques and update mechanism within the sidebar UI.                   |

---

# Code-to-Conceptions Mapping Diagrams

These diagrams associate high-level concepts with concrete code artifacts to help map the natural language description to actual code entities.

### Diagram 1: Pairing & Remote Channel Concept to Code Entity Space

```mermaid
graph LR
  PairingSystem["Pairing System (concept)"]
  PairingService["PairingService class (src/pairing.ts)"]
  Routes["/api/pair Routes (src/routes.ts)"]
  GateListener["Gate Listener api/gate event (src/gate.ts)"]
  RemoteApi["Remote API Proxy /remote (src/remote-api.ts)"]
  TokenAcceptance["Token Accept Logic (src/routes.ts)"]
  
  PairingSystem -- implemented by --> PairingService
  PairingSystem -- exposed by --> Routes
  Routes -- enforce access by --> GateListener
  RemoteApi -- gated by pairing cookie, verifies via --> PairingService
  Routes -- perform token accept in --> TokenAcceptance

  style PairingService fill:#fff,stroke:#000
  style Routes fill:#fff,stroke:#000
  style GateListener fill:#fff,stroke:#000
  style RemoteApi fill:#fff,stroke:#000
  style TokenAcceptance fill:#fff,stroke:#000
```

### Diagram 2: Mobile Adaptation & Update Concept to UI Code Entity Space

```mermaid
graph TD
  RemoteEntry["RemoteEntry React Component (src/client/RemoteEntry.tsx)"]
  RemotePanel["RemotePanel React Component (src/client/RemotePanel.tsx)"]
  MobileLayerCSS["Mobile Adaptation CSS (remote.module.css)"]
  UpdateEntry["UpdateEntry Component (sidebar footer)"]
  UpdateTS["Update logic (src/update.ts, src/update-routes.ts)"]

  RemoteEntry -- renders/controls --> RemotePanel
  RemoteEntry -- includes --> UpdateEntry
  RemotePanel -- styled by --> MobileLayerCSS
  UpdateEntry -- calls --> UpdateTS
```

---

# References

- packages/dsh-remote-web-ui/README.md:1-35 — Plugin overview and main feature summary.
- packages/dsh-remote-web-ui/src/index.ts:1-145 — Host half core plugin entry, pairing service, routing, gate listener.
- packages/dsh-remote-web-ui/src/routes.ts:1-150 — API pairing routes and request fences.
- packages/dsh-remote-web-ui/src/remote-api.ts:1-168 — `/remote` channel proxy and cookie gate.
- packages/dsh-remote-web-ui/README.zh.md:1-135 — Chinese translation correlates with English README.
- packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx:1-153 — Client-side sidebar trigger and panel components.
- packages/dsh-remote-web-ui/src/client/remote.module.css:1-297 — Mobile adaptation CSS tokens and layouts.
- packages/dsh-remote-web-ui/src/update.ts — Self-update flow logic.
- packages/dsh-remote-web-ui/src/tunnel.ts, src/relay-registry.ts — Tunnel and relay handling.
- packages/dsh-remote-web-ui/src/client/locales.ts — Translations used in the UI.

---

This high-level overview connects the conceptual design of remote Web GUI sharing with key code entities and runtime behavior. For full details and implementation references, please explore the nested topics in the subpages corresponding to pairing, tunnels, and mobile/updates.

---

# Page: Pairing & Gated Remote Channel

# 4.2.1 Pairing & Gated Remote Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.md](.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.md)
- [.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.zh.md](.agents/notes/implemented/bug-fix/2026-09-05-remote-web-ui-loopback-proxy-teardown.zh.md)
- [.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.i18n.yaml](.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.i18n.yaml)
- [.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.md](.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.md)
- [.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.zh.md](.agents/notes/implemented/testing/2026-09-08-loopback-abort-poll.zh.md)
- [packages/dsh-i18n/src/client/ru/remote-web-ui.ts](packages/dsh-i18n/src/client/ru/remote-web-ui.ts)
- [packages/dsh-remote-web-ui/README.i18n.yaml](packages/dsh-remote-web-ui/README.i18n.yaml)
- [packages/dsh-remote-web-ui/README.md](packages/dsh-remote-web-ui/README.md)
- [packages/dsh-remote-web-ui/README.zh.md](packages/dsh-remote-web-ui/README.zh.md)
- [packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx](packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/RemotePanel.tsx](packages/dsh-remote-web-ui/src/client/RemotePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/locales.ts](packages/dsh-remote-web-ui/src/client/locales.ts)
- [packages/dsh-remote-web-ui/src/client/pair-api.ts](packages/dsh-remote-web-ui/src/client/pair-api.ts)
- [packages/dsh-remote-web-ui/src/client/remote-channel.ts](packages/dsh-remote-web-ui/src/client/remote-channel.ts)
- [packages/dsh-remote-web-ui/src/client/remote.module.css](packages/dsh-remote-web-ui/src/client/remote.module.css)
- [packages/dsh-remote-web-ui/src/index.ts](packages/dsh-remote-web-ui/src/index.ts)
- [packages/dsh-remote-web-ui/src/loopback-proxy.ts](packages/dsh-remote-web-ui/src/loopback-proxy.ts)
- [packages/dsh-remote-web-ui/src/pairing.persist.test.ts](packages/dsh-remote-web-ui/src/pairing.persist.test.ts)
- [packages/dsh-remote-web-ui/src/pairing.ts](packages/dsh-remote-web-ui/src/pairing.ts)
- [packages/dsh-remote-web-ui/src/remote-api.ts](packages/dsh-remote-web-ui/src/remote-api.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-boot.ts](packages/dsh-remote-web-ui/src/remote-channel-boot.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-rules.ts](packages/dsh-remote-web-ui/src/remote-channel-rules.ts)
- [packages/dsh-remote-web-ui/src/remote-methods.ts](packages/dsh-remote-web-ui/src/remote-methods.ts)
- [packages/dsh-remote-web-ui/src/routes.ts](packages/dsh-remote-web-ui/src/routes.ts)
- [packages/dsh-remote-web-ui/tests/loopback-proxy.spec.ts](packages/dsh-remote-web-ui/tests/loopback-proxy.spec.ts)
- [packages/dsh-remote-web-ui/tests/pairing.spec.ts](packages/dsh-remote-web-ui/tests/pairing.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-api.spec.ts](packages/dsh-remote-web-ui/tests/remote-api.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-contract.spec.ts](packages/dsh-remote-web-ui/tests/remote-contract.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx](packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts](packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts)
- [packages/dsh-remote-web-ui/tests/routes.spec.ts](packages/dsh-remote-web-ui/tests/routes.spec.ts)

</details>



This page documents the implementation, data flow, and design of the pairing system and gated remote channel in the dsh-web project, specifically the `dsh-remote-web-ui` plugin. It covers the host-side `PairingService`, device session management, the `/api/pair` routes for pairing operations, the gating of the `/remote` API channel for paired device access, loopback proxying, and related boot and gating rules that enforce pairing security.

---

## Purpose and Scope

The `dsh-remote-web-ui` plugin enables remote access to the DeepSeek Harness (DSH) Web GUI by allowing pairing of remote devices such as phones or other PCs through a QR code token-based flow. The host half manages pairing tokens and device sessions, providing HTTP routes under `/api/pair` that handle token issuance, acceptance, revocation, and heartbeat. 

A gated `/remote` channel proxy acts as the secure transport that trusted paired devices use to forward all GUI-related API requests. The system enforces a strict pairing cookie-based gate on that channel, ensuring only authorized remote devices can access the full Web GUI.

This approach enables seamless remote use of the exact same official Web GUI on mobile or desktop browsers without a separate client interface. The pairing tokens are single-use with expiration, and paired device sessions can be revoked. The system supports LAN binding and optional public tunneling through Cloudflare-based relays.

---

## Key Components

### PairingService (Host-side device session manager)

- Central service maintaining issued pairing tokens and associated *device sessions*.
- Issues one-time pairing tokens with time-limited expiration.
- Tracks active paired devices, marks them online or offline based on heartbeat.
- Supports device session revocation and idle expiration.
- Persists device sessions to disk (default at `$DSH_HOME/remote-web-ui-devices.json`).
- Enforces limits such as maximum paired devices, configuration of offline timeout, and idle expiry.
- Exposes an API for verifying and touching device sessions by device ID.

Defined and implemented in `src/pairing.ts`, including constants for default expiry and offline thresholds, and methods for issuing tokens, accepting tokens to create sessions, revoking sessions, and sweeping expired devices [src/pairing.ts:1-270](), [src/index.ts:24-75]().

---

### Device Sessions and Cookies

- Upon accepting a pairing token, the client receives an HttpOnly cookie carrying a device ID.
- This paired-device cookie authenticates requests over the gated remote channel (`/remote`) and is validated on every request.
- The device ID is never directly rendered for privacy.
- The session can be revoked by stopping the remote access, cutting off all paired devices.

---

### `/api/pair` Route Family (Pairing API)

The plugin mounts multiple exact HTTP routes under `/api/pair/*` that implement pairing operations:

- `POST /api/pair/issue`: Issues a new pairing token and returns a URL containing that token for scanning.
- `POST /api/pair/accept`: Consumes a token to create a paired device session and sets the device cookie.
- `POST /api/pair/stop`: Revokes all paired sessions and active tokens, effectively disabling remote access.
- `POST /api/pair/heartbeat`: Updates last-seen activity for a paired device to keep session online.
- `GET /api/pair/status`: Provides real-time status about paired devices and remote access state.
- `GET /api/pair/events`: Server-Sent Events (SSE) stream providing live updates of pairing state.

These routes enforce strict origin and authority fences:

- Control routes like `/stop` are loopback-only (localhost) for security.
- Accept and heartbeat routes allow LAN or public base URL origins to enable mobile pairing.
- A strong origin and Host header validation ensures requests are same-origin or from trusted LAN hosts.
- The routes set and read the pairing cookie securely.

The full route logic, validation, and fence implementation is in `src/routes.ts` with helper functions like `isTrustedApiRequest()`, `isTrustedHost()`, and cookie readers [src/routes.ts:1-150](), [src/routes.ts:160-280]().

---

### Pairing Gate Listener (`api/gate` Event)

- The plugin listens on the `api/gate` event emitted on every `/api` prefixed request (except on the harness official 0.1.2-alpha.2 runtime cohort this event is un-emitted, but the listener is wired for future compatibility).
- The gate listener calls `isPairedDeviceRequest()` to validate paired-device cookies on remote API calls.
- This enforces an access control layer rejecting unpaired remote requests with HTTP 403.
- It protects the remote channel from unauthorized API calls.

This gate enforcement logic is part of the host plugin main entry in `src/gate.ts` and integrated in `src/index.ts` [src/gate.ts:1-70](), [src/index.ts:10-100]().

---

### Gated `/remote` Channel and Loopback Proxy

- The `/remote` HTTP and WebSocket channel implements the actual remote desktop data transport.
- It proxies approved paired requests to the locally running server on loopback (127.0.0.1) with Host headers rewritten and Origin and cookies stripped.
- This avoids requiring `--trusted-host` flags, as proxy requests appear local to the sibling plugin fences.
- The channel gates every request by checking the pairing cookie before proxying.
- Requests to specific control plane routes (`/api/pair/*`, `/api/update/*`, `/api/plugin-manager/*`) remain local and not proxied.
- Enforcement respects a live policy flag (`requirePairingForLan`) configurable through settings to gate or allow requests without pairing cookie.

Implemented in `src/remote-api.ts`, with:

- `innerPathOf()` to parse incoming `/remote` URL and map to inner local target path.
- `pairedDeviceIdOf()` to extract and verify paired-device cookie or header.
- Proxy functions `proxyLoopbackHttp()` and `proxyLoopbackUpgrade()` to forward HTTP/WebSocket.
- Middleware rejecting requests failing pairing or unsafe paths.

[ src/remote-api.ts:1-170 ]()

---

### Remote Channel Boot & Rules

- The client boot script (`remote-channel-boot.ts`) injects hooks on non-loopback devices to override transport behavior for the remote channel.
- The boot script sets a global flag `__DSH_TRANSPORT__.ownsHost = true` that switches the official Web UI into host mode when run remotely on a paired device.
- This integration allows the configuration plane (settings, credentials, presets) to operate transparently through the gated channel.
- Some paths remain local-only for security.

---

### Loopback Proxy Behavior

- All proxied requests over `/remote` are rewritten to loopback style requests to maintain plugin sandbox security.
- Loopback-only denials enforce that certain sensitive internal endpoints cannot be proxied remotely.
- The loopback proxy drops Origin, cookies, and rewrites Host headers so sibling plugins accept calls as if local.
- Proxied requests forward the internal browser-auth cookie to maintain seamless session.

---

### Live Presence Sweep and Status

- The plugin continuously sweeps device sessions for expiration and offline marking.
- The `/api/pair/events` endpoint streams live device status to the client in Server-Sent Events format.
- The sidebar UI subscribes to this stream for live pairing status updates.

---

## Data Flow Diagram: From User Interaction to Device Session Creation

```mermaid
sequenceDiagram
  participant User
  participant BrowserUI as Browser UI (Client Half)
  participant WebServer
  participant PairingService
  participant DeviceSessionStore

  User->>BrowserUI: Click "Remote Access" / Scan QR code
  BrowserUI->>WebServer: POST /api/pair/issue (request token)
  WebServer->>PairingService: issue() -> generate token + URL
  PairingService->>DeviceSessionStore: store token with expiry
  PairingService-->>WebServer: token + link + LAN addresses
  WebServer-->>BrowserUI: Respond with token link
  User->>BrowserUI: Scan QR or open pairing URL on phone/PC
  BrowserUI->>WebServer: POST /api/pair/accept with token
  WebServer->>PairingService: accept(token)
  PairingService->>DeviceSessionStore: create device session, mark online
  PairingService-->>WebServer: deviceId
  WebServer-->>BrowserUI: Set device cookie, respond OK
  BrowserUI->>User: Load official Web GUI with paired device cookie
```

---

## Component to Code Association Diagram

```mermaid
graph TD
  PairingService[PairingService (src/pairing.ts)]
  Routes[/api/pair Route Family (src/routes.ts)]
  Gate[API Gate Listener (src/gate.ts)]
  RemoteApi[/remote Channel Proxy (src/remote-api.ts)]
  DeviceSessions[Device Session Store]
  LoopbackProxy[Loopback Proxy Functions (src/loopback-proxy.ts)]
  RemoteChannelBoot[Remote Channel Boot Script (src/remote-channel-boot.ts)]

  PairingService --> DeviceSessions
  Routes --> PairingService
  Routes --> Gate
  Gate --> RemoteApi
  RemoteApi --> LoopbackProxy
  RemoteChannelBoot --> RemoteApi
```

---

## Detailed Implementation Notes

### `src/index.ts`

- The plugin entry point exports the `PairingService` and sets up route families.
- Mounts `/api/pair` and `/api/remote` routes, installs the `api/gate` listener which checks every `/api` request for a valid pairing cookie (if enabled by `requirePairingForLan`).
- Handles LAN binding detection, firewall management, tunnel plans for public access, and initialization of the presence sweep pet (`startRemotePresencePet`) that sweeps device sessions on intervals.
- Provides update routes alongside pairing logic.
- Has a declaration merging extending Cordis' `Events` interface for `api/gate` event handler signature.

### `src/pairing.ts`

- Defines state types for tokens, paired devices.
- Uses UUID or random tokens for pairing tokens.
- Methods like:

  - `issue()` to create a new pairing token with expiry.
  - `accept(token)` to exchange token for a new device session and clear token.
  - `revoke(deviceId?)` revoke device sessions selectively or all.
  - `sweep()` periodic cleanup to remove expired or idle sessions.
  - `touchDevice(id)` updates device lastSeen timestamp, returns false if device unknown.

- Supports persistence to disk through JSON file, reloads on startup.

### `src/routes.ts`

- Implements precise route handlers for each `/api/pair/*` endpoint.
- Uses schema validation (Zod) for request bodies.
- Enforces request fences with:

  - `isTrustedApiRequest()` for origin and Host header validation.
  - Loopback checks for control endpoints.
- Sets secure cookies with device ID on accept.
- Responds with structured JSON responses confirming operation status.

### `src/gate.ts`

- Implements `makeGateListener()` which listens to the `api/gate` event.
- Calls `isPairedDeviceRequest()` on incoming requests to validate their paired cookie.
- Returns HTTP 403 if the request lacks valid pairing or is disallowed.
- Ensures that remote `/api` requests must carry validated pairing credentials before they reach sensitive API handlers.

### `src/remote-api.ts`

- Defines enabled methods, route validation, and proxy routing logic.
- Provides `makeRemoteApiRoutes()` to create handlers for the `/remote` prefix.
- On each request:

  - Validates paired-device cookie presence if pairing required.
  - Validates safe paths with no traversal.
  - Enforces local-only control-plane routes.
  - Proxies approved requests to the loopback web server with header rewrite.
- On WebSocket upgrades (`/remote` WS requests), similarly validates and proxies.
- Local webServer port and pairing service instance are provided as dependencies.

### `src/remote-channel-boot.ts`

- Contains a boot script injected into remote clients on boot for the paired devices.
- Sets `__DSH_TRANSPORT__.ownsHost = true` when running on a non-loopback origin.
- This flag causes the official Web GUI client to operate in a host mode, where local settings and control surfaces are accessible remotely through the gate.

---

## Summary Table of Relevant Routes

| Route                  | Purpose                          | Origin Fence               | Cookie Required                 |
|------------------------|---------------------------------|----------------------------|--------------------------------|
| POST `/api/pair/issue` | Issue one-time pairing token    | loopback only              | no                             |
| POST `/api/pair/accept`| Accept a pairing token           | LAN or public base URL     | no (sets pairing cookie)       |
| POST `/api/pair/stop`  | Revoke all devices and tokens    | loopback only              | yes                            |
| POST `/api/pair/heartbeat` | Refresh device lastSeen     | LAN or public base URL     | yes (cookie or header)         |
| GET `/api/pair/status` | Get live pairing state           | LAN or public base URL     | yes                            |
| GET `/api/pair/events` | Server-Sent Events update stream | LAN or public base URL     | yes                            |
| `/remote/*`            | Proxy remote desktop API requests| Any paired device (gated)  | yes                            |

---

## Security Model Summary

- When the `requirePairingForLan` setting is **true (default)**, every remote `/remote/*` API call must carry a valid paired-device cookie or header credential.
- The gate listener blocks any `/api` call from unpaired remote origins.
- Loopback callers (`127.0.0.1`) bypass pairing enforcement.
- The pairing token is single-use and expires, preventing unauthorized reuse.
- Stop/revoke operations disable pairing sessions and thus remote access immediately.
- Local control planes and sensitive endpoints do not proxy or permit remote calls.
- The token issuance and acceptance flow enforces strict origin and host header checking to prevent DNS rebinding / CSRF.

---

## Sources

- `packages/dsh-remote-web-ui/src/index.ts:1-145`  
- `packages/dsh-remote-web-ui/src/pairing.ts:1-270`  
- `packages/dsh-remote-web-ui/src/routes.ts:1-150,160-280`  
- `packages/dsh-remote-web-ui/src/gate.ts:1-70`  
- `packages/dsh-remote-web-ui/src/remote-api.ts:1-170`  
- `packages/dsh-remote-web-ui/src/remote-channel-boot.ts`  
- `packages/dsh-remote-web-ui/README.md:1-35`  
- `packages/dsh-remote-web-ui/README.zh.md:1-65`

---

# Page: Tunnels, Public Base & Relay

# 4.2.2 Tunnels, Public Base & Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.md](.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.md)
- [.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.zh.md](.agents/notes/implemented/bug-fix/2026-09-09-doctor-capsule-windows-spawn-and-named-tunnel-flags.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.md](.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.zh.md](.agents/notes/implemented/bug-fix/2026-09-13-remote-web-ui-tunnel-reconnect-trust.zh.md)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.i18n.yaml](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md)
- [market/worker/src/relay.js](market/worker/src/relay.js)
- [market/worker/wrangler.jsonc](market/worker/wrangler.jsonc)
- [packages/dsh-doctor/src/agent/capsule.ts](packages/dsh-doctor/src/agent/capsule.ts)
- [packages/dsh-doctor/src/agent/dsh-process.ts](packages/dsh-doctor/src/agent/dsh-process.ts)
- [packages/dsh-doctor/src/agent/launch.ts](packages/dsh-doctor/src/agent/launch.ts)
- [packages/dsh-doctor/src/core/store.ts](packages/dsh-doctor/src/core/store.ts)
- [packages/dsh-doctor/tests/core-store-eperm.spec.ts](packages/dsh-doctor/tests/core-store-eperm.spec.ts)
- [packages/dsh-doctor/tests/core-store.spec.ts](packages/dsh-doctor/tests/core-store.spec.ts)
- [packages/dsh-doctor/tests/dsh-process.spec.ts](packages/dsh-doctor/tests/dsh-process.spec.ts)
- [packages/dsh-remote-web-ui/src/public-base.ts](packages/dsh-remote-web-ui/src/public-base.ts)
- [packages/dsh-remote-web-ui/src/tunnel.ts](packages/dsh-remote-web-ui/src/tunnel.ts)
- [packages/dsh-remote-web-ui/tests/public-base.spec.ts](packages/dsh-remote-web-ui/tests/public-base.spec.ts)
- [packages/dsh-remote-web-ui/tests/tunnel.spec.ts](packages/dsh-remote-web-ui/tests/tunnel.spec.ts)

</details>



This page details the implementation and interactions of the automatic Cloudflare tunnels, the stable-origin relay registry, public base URL resolution, and related firewall/LAN binding mechanisms within the `dsh-web` monorepo. It covers how tunnels are managed, how the system maintains stable public URLs for remote devices, and how the relay system ensures zero-configuration phone pairing with persistent connectivity across restarts.

---

## 1. Purpose and Scope

The `dsh-remote-web-ui` plugin provides automatic Cloudflare tunnels for exposing local services on the public internet without user configuration. It supports two tunnel modes:

- **Quick tunnels**: accountless, ephemeral public URLs minted on each tunnel start (URLs like `xxx.trycloudflare.com`).
- **Named tunnels**: account-bound tunnels with fixed public hostnames, allowing persistent remote device bookmarks and pairing cookies.

To overcome quick tunnels' ephemeral URL churn (which causes remote devices like phones to lose session context on restarts), an additional **stable-origin relay registry** was introduced. This relay provides a persistent URL for each host profile by registering quick tunnel URLs in a D1-backed registry and reverse proxying stable subdomains to them.

This page elaborates on:

- The **Tunnel Manager**, controlling cloudflared tunnel lifecycle, mode switching, URL management, and restart policies.
- The **Public Base Keeper**, an object that maintains the trusted public URL across tunnel restarts, providing grace periods and relay overrides.
- The **Stable-Origin Relay Registry**, hosted by the `dsh-market` Cloudflare Worker backend, which maps stable custom subdomains to in-use quick tunnel URLs.
- Interaction between tunnel lifecycle events, relay registration, and downstream pairing/remote access components.
- Configurations and modes supporting firewall/LAN binding and public base URL retentions.

---

## 2. Cloudflared Tunnel Manager

### 2.1 Overview

The tunnel manager is a lifecycle controller around the Cloudflare `cloudflared` client binary, spawned via the npm package `cloudflared`. It manages:

- Downloading and verifying the correct Cloudflare binary per platform (including reinstallation on failure).
- Starting a tunnel process in either **quick** or **named** mode, injecting the right parameters.
- Surface tunnel lifecycle phases: `stopped`, `starting`, `running`, and `failed`.
- Emitting public URLs when the tunnel is reachable.
- Restarting tunnels after unexpected exits with exponential backoff.
- Timeouts for waiting on public URL publication.

This manager abstracts the underlying tunnel process details and manages both ephemeral and stable hostnames through consistent event emissions.

### 2.2 Tunnel Modes

- **Quick Mode** (`kind: 'quick'`): Spawn a quick temporary tunnel that returns a minted hostname per start. Commonly used for zero-config, ephemeral exposure.

- **Named Mode** (`kind: 'named'`): Uses a Cloudflare account token to create a named tunnel with a fixed public hostname. This supports persistent URLs that survive restarts, allowing remote devices to keep their.cookies and bookmarks.

### 2.3 Key Functions and Classes

- `TunnelManager` (class): Orchestrates tunnel spawning, lifecycle monitoring, binary readiness, and restart logic.

- `binaryRuns(executable: string): Promise<boolean>`: Probes whether the staged cloudflared binary runs successfully on the host. Prevents false positives from incorrectly staged binaries.

- `namedTunnelHandle(...): TunnelHandle`: Wraps a named-tunnel process to conform to a common event structure with quick tunnels, especially providing the fixed URL on the first edge connection event.

- `sameTarget(...)`: Compares tunnel targets for idempotent restarts.

- Event Emission: `TunnelManager` emits `phase` and `url` events that UI and other components listen to.

### 2.4 Lifecycle Flow

1. `start(targetUrl)` is called with a target URL or named token.
2. Tunnel binary readiness is ensured (download and verified).
3. Tunnel process is spawned.
4. Tunnel reports its public URL by emitting a `url` event.
5. On unexpected exits or URL timeouts, the tunnel process is stopped and restarted with exponential backoff.
6. On `stop()`, the tunnel process is killed without restart.

The manager supports injecting all seams (factory, binary readiness, timers) for testability.

---

### Diagram: Tunnel Manager - Main Components and Flow

```mermaid
flowchart TD
  A[Caller: start(target: TunnelTarget)]
  B[TunnelManager]
  C[binaryRuns / install binary]
  D[tunnel process (cloudflared)]
  E[event: 'url']
  F[event: 'exit'/'error']
  G[restart logic: backoff & retry]
  H[stop process]

  A -->|start| B
  B --> C
  C -->|ready| D
  D -->|emit url| E
  D -->|emit exit/error| F
  F --> G
  G --> D
  B -->|stop()| H
```

Sources: `packages/dsh-remote-web-ui/src/tunnel.ts:1-160`(), `packages/dsh-remote-web-ui/tests/tunnel.spec.ts:1-178`()

---

## 3. Public Base URL Posting and Retention

### 3.1 Problem

When a tunnel changes its URL on restart, remote clients referencing the old public URL lose access and receive errors (403 Forbidden). This is particularly problematic for quick tunnels generating ephemeral hostnames per launch.

### 3.2 PublicBaseKeeper

The `PublicBaseKeeper` class manages the **trusted public base URL** exposed to pairing and remote clients. It tracks the effective public URL based on tunnel and relay state, implementing:

- **Mode ownership**: Tracks current tunnel mode `'off' | 'quick' | 'named'`.
- **Tunnel URL**: The last known quick/named tunnel URL.
- **Relay URL**: A stable URL registered via the relay system, preferred over the tunnel URL.
- **Grace Delay**: For quick tunnels, waits 60 seconds before dropping a URL after tunnel stops running to allow in-flight requests to complete.
- Methods to `markRunning(url)`, `markReconnecting()`, and update relay URL.
- Emit changes to downstream listeners to keep pairing fence trust consistent.

### 3.3 Behavior by Tunnel Mode

- `named` mode: Keeps fixed dashboard hostname always trusted, no grace drop.
- `relay` (stable-origin relay registered): Keeps relay URL trusted indefinitely until unregistered.
- `quick` mode: Keeps quick tunnel URL trusted for a grace period (60 seconds) after tunnel stopped. Then drops URL unless a new one arrives.

### 3.4 Relays and Stable Hosts Interaction

`PublicBaseKeeper` prioritizes the **registered relay URL** over the temporary tunnel URL and only falls back to the tunnel URL if no relay is active.

---

### Diagram: PublicBaseKeeper State and Updates

```mermaid
stateDiagram-v2
  state PublicBaseKeeper {
    [*] --> Off : initial
    Off --> Quick : setMode('quick')
    Off --> Named : setMode('named')
    Quick --> Quick : markRunning(url)
    Quick --> QuickGrace : markReconnecting()
    QuickGrace --> Quick : markRunning(newUrl)
    QuickGrace --> QuickGrace : waiting (grace timer)
    QuickGrace --> Off : grace expired (drop)
    Named --> Named : markRunning(url)
  }

  PublicBaseKeeper : relayUrl overrides tunnelUrl
```

Sources: `packages/dsh-remote-web-ui/src/public-base.ts:1-123`(), `packages/dsh-remote-web-ui/tests/public-base.spec.ts:1-85`()

---

## 4. Stable-Origin Relay Registry

### 4.1 Motivation

- The quick tunnel's ephemeral URL causes remote devices (e.g., paired phones) to lose persistent connection and session state across restarts.
- Named tunnels solve persistence but require complex Cloudflare dashboard setup, violating **zero user configuration** goals.
- A stable relay registry creates a **stable subdomain per installed profile** that proxies to the current quick tunnel URL.

### 4.2 Implementation Overview

- The **dsh-market Cloudflare Worker backend** maintains a **D1 database** with two tables:

  - `relay_registrations`: maps `[id]` (profile-installed unique id) → current quick tunnel URL with expiration TTL and hashed secret.
  
  - `relay_rate_limit`: enforces per-IP and per-id rate limits.

- API endpoints:

  - `PUT /api/relay/register`: Registers or refreshes a relay entry.
  - `POST /api/relay/unregister`: Removes a relay mapping.

- Wildcard subdomain routing such as `<id>.dsh-market.com/*` proxy to the registered quick tunnel URL for that id.

- On missing or stale IDs, a bilingual offline page (503) is served.

- Cron cleanup jobs remove expired registrations and rate limit windows.

- The rate limiting and secret hashing mitigate abuse.

### 4.3 Plugin Integration

- Each host profile mints a stable identity id and a 256-bit secret stored securely in `$DSH_HOME/remote-web-ui-registry/<profile>.json` (mode 0600).

- The plugin listens to tunnel lifecycle phases and re-announces the current quick tunnel URL on every tunnel start.

- Registration failures apply exponential backoff, and an `invalid-params` response triggers ID re-claiming in case the registry row is lost.

- The QR code and UI prefer the stable relay public URL as the **public base** while fallback is the raw quick tunnel URL.

- Relay registration is enabled by default but can be toggled off, which disposes the registrar and unregisters the entry.

---

### Diagram: Relay Registration Lifecycle

```mermaid
flowchart LR
  A[Profile Startup] --> B{Profile Identity Exists?}
  B -->|No| C[Generate id + 256-bit secret, persist to $DSH_HOME/remote-web-ui-registry/<profile>.json]
  B -->|Yes| D[Load stored identity]

  D --> E[TunnelManager emits 'running' phase]
  E --> F[Relay Registrar: Send PUT /api/relay/register with id, hash(secret), quick URL]
  F -->|Success| G[Relay Registry updates active mapping with TTL]
  F -->|Fail| H[Backoff and retry]

  G --> I[Cloudflare Worker: Proxy <id>.dsh-market.com/* → registered quick URL]

  subgraph RelayRegistry [dsh-market Worker + D1 DB]
    G
    I
  end
```

Sources: `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md`(), `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md`()

---

## 5. Firewall, LAN Bind, and Public Base URL Usage

- The tunnel modes and relay registry integrate with the **pairing fence** for trusted origin verification.

- The `PublicBaseKeeper` emits public base URLs used by the pairing service to allow public requests before and during pairing.

- Stable relay URLs ensure that paired phone requests do not 403 due to transient URL changes.

- The system handles tunnel reconnects gracefully via the grace period mechanism and stable relay URLs.

- Local LAN binding remains supported via local URLs, which the tunnel manager exposes internally.

---

## 6. Summary Table: Tunnel Modes and Public Base Behavior

| Tunnel Mode | Public URL Type            | PublicBaseKeeper Behavior                         | Relay Registry Usage     | Restart Persistence        |
|-------------|---------------------------|-------------------------------------------------|-------------------------|----------------------------|
| `off`       | None                      | Clears trusted base immediately                  | No                      | N/A                        |
| `quick`     | Cloudflare minted hostname | Trust stays for 60s grace after tunnel downtime, then drops | Uses quick URL fallback | URL changes on every restart |
| `named`     | User-config fixed hostname | Trusted base never dropped across reconnect     | Not used                | Persistent URL fixed by config |
| `relay`     | Stable subdomain `<id>.dsh-market.com` | Relay URL preferred and held indefinitely       | Yes                     | Stable URL via relay registry |

---

## 7. Important Code References

- **Tunnel Manager and cloudflared integration**

  [packages/dsh-remote-web-ui/src/tunnel.ts:1-160]()

- **Tunnel Manager unit tests**

  [packages/dsh-remote-web-ui/tests/tunnel.spec.ts:1-178]()

- **PublicBaseKeeper: trusted public base management**

  [packages/dsh-remote-web-ui/src/public-base.ts:1-122]()

- **PublicBaseKeeper unit tests for trust retention and grace**

  [packages/dsh-remote-web-ui/tests/public-base.spec.ts:1-84]()

- **Stable-origin relay design notes**

  [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md]()

  [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md]()

- **Cloudflare Worker `wrangler.jsonc` configuration for dsh-market**

  [market/worker/wrangler.jsonc:1-41]()

---

## 8. Summary Diagram: Overall System

```mermaid
graph TD
  TunnelManager["TunnelManager\n(packages/dsh-remote-web-ui/src/tunnel.ts)"]
  PublicBaseKeeper["PublicBaseKeeper\n(packages/dsh-remote-web-ui/src/public-base.ts)"]
  RelayRegistrar["RelayRegistrar\n(dsh-remote-web-ui plugin)"]
  MarketRelayAPI["dsh-market Worker Relay API\n(Cloudflare Worker + D1)"]
  ProfileStorage["Profile Identity\n$DSH_HOME/remote-web-ui-registry/"]
  CloudflareTunnelProcess["cloudflared process\n(cloudflared npm binary)"]
  QRCodeUI["Remote Web UI Panel\nQR code + Tunnel URL display"]
  PairedPhone["Paired Phone Client"]
  RateLimiter["Relay Rate Limiting"]

  TunnelManager -->|Start Tunnel & emit URL| PublicBaseKeeper
  PublicBaseKeeper -->|Emit trusted base| QRCodeUI
  PublicBaseKeeper -->|Relay URL preference| RelayRegistrar
  RelayRegistrar -->|Register URL with id + secret hash| MarketRelayAPI
  MarketRelayAPI -->|Proxy <id>.dsh-market.com/* → quick URL| PairedPhone
  ProfileStorage -->|Load/Mint id + secret| RelayRegistrar
  TunnelManager --> CloudflareTunnelProcess
  MarketRelayAPI --> RateLimiter

  PairedPhone -->|Access via stable relay URL| MarketRelayAPI
  PairedPhone -->|Fallback to quick URL if relay down| QRCodeUI
```

Sources: Aggregated from all cited source files above.

---

# Summary

This section explained the zero-configuration public access architecture in `dsh-web` via automatic Cloudflare tunnels, stable relay registration, and public base URL management.

- The **TunnelManager** encapsulates launching and supervising auto tunnels in quick or named mode.
- The **PublicBaseKeeper** preserves trust in public URLs persistently between restarts with grace timers.
- The **Stable-Origin Relay Registry** hosted in the dsh-market Cloudflare Worker provides stable subdomain proxies, ensuring remote paired devices keep consistent URLs across restarts without user config.
- The relay design balances zero-config ease, security, abuse mitigation, and stability.
- Test coverage validates lifecycle robustness, URL consistency, and edge cases.

Together, these components form a resilient channel for remote web UI access and pairing in the DSH ecosystem.

---

## Sources

- `packages/dsh-remote-web-ui/src/tunnel.ts:1-160`  
- `packages/dsh-remote-web-ui/tests/tunnel.spec.ts:1-178`  
- `packages/dsh-remote-web-ui/src/public-base.ts:1-123`  
- `packages/dsh-remote-web-ui/tests/public-base.spec.ts:1-85`  
- `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md:1-49`  
- `.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md:1-51`  
- `market/worker/wrangler.jsonc:1-42`

---

# Page: Mobile Adaptation & Self-Update

# Mobile Adaptation & Self-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.md](.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-08-30-mobile-compact-picker-and-render-fixes.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.md](.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.md)
- [.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.zh.md](.agents/notes/implemented/bug-fix/2026-09-08-windows-update-encoding-and-enospc-guard.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md](.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md)
- [.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.i18n.yaml](.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.i18n.yaml)
- [.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.md](.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.md)
- [.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.zh.md](.agents/notes/proposed/bug-fix/2026-09-09-inert-layout-toggle-face.zh.md)
- [packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx](packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx](packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/index.ts](packages/dsh-remote-web-ui/src/client/index.ts)
- [packages/dsh-remote-web-ui/src/client/mobile-adapt.ts](packages/dsh-remote-web-ui/src/client/mobile-adapt.ts)
- [packages/dsh-remote-web-ui/src/client/update-api.ts](packages/dsh-remote-web-ui/src/client/update-api.ts)
- [packages/dsh-remote-web-ui/src/update.ts](packages/dsh-remote-web-ui/src/update.ts)
- [packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts](packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts)
- [packages/dsh-remote-web-ui/tests/update-entry.spec.tsx](packages/dsh-remote-web-ui/tests/update-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/update.spec.ts](packages/dsh-remote-web-ui/tests/update.spec.ts)

</details>



This section details the implementation of mobile adaptation gestures and CSS for the dsh-web remote web UI, as well as the self-update mechanism leveraging npm and pnpm update flows. It covers the client-side entry, the injected mobile adaptation layer, the host-driven update logic in `update.ts`, and the React-based update panel components managing user interactions and update state presentation.

---

## 4.2.3.1 Mobile Adaptation

### Purpose & Scope

The dsh-web remote web UI adapts the official desktop Web GUI for portrait-oriented mobile touch devices by injecting a CSS and gesture infrastructure layer on top of the existing single-page app (SPA), without maintaining a separate mobile UI. This approach leverages the official layout's existing responsive behaviors (such as auto-collapsing the sidebar below 1024px width) and adds mobile-specific ergonomics:

- Increased touch target sizing for sidebar rail buttons and panel icons.
- Safe-area padding compatible with device notches.
- A floating "whale" button to trigger the collapsed sidebar.
- Swipe gestures (left/right) for toggling sidebar and session view.
- Long-press menus on session rows.
- A compact, bottom-sheet style composer picker for model/effort/permission menus.
- Suppression of desktop-only decoration layers (like the desktop pet).
- Compacted header and composer UI for smaller viewports.

The mobile adaptation layer activates only when the viewport signals mobile portrait orientation with a coarse pointer (i.e., touch), and is disabled by a manual sessionStorage opt-out (`dsh-remote-force-desktop=1`).

### Key Implementation Details

#### Entry and Lifecycle

The mobile adaptation is installed and managed by the remote web UI plugin client entry (`client/index.ts`):

- The exported `apply` function from `client/index.ts` calls `startMobileAdapt()` on plugin lifecycle activation.
- Disabling the plugin via Cordis patch disables the adaptation by calling `setEnabled(false)`.
- The adaptation saves global state and hooks onto official layout services for toggling the sidebar or closing details panels.

#### Window Global Interface

The `RemoteAdaptGlobal` interface on the window holds the adaptation's API:

```ts
interface RemoteAdaptGlobal {
  evaluate(): void;                      // Re-evaluate adaptation state on viewport or config changes
  toggleSidebar: (() => void) | null;   // Wired to official layout toggle sidebar function
  closeDetails: (() => void) | null;    // Wired to official layout close details panel function
  translate: ((key: RemoteKey) => string) | null; // Locale translation function for labels
  setEnabled(on: boolean): void;         // Master on/off switch
  flushCloseDetails(): void;             // Replay closeDetails when layout is wired late
}
```

#### Viewport Detection

The `isMobilePortrait()` function combines multiple conditions to detect mobile portrait mode:

- Window matchMedia supports orientation: portrait
- Pointer: coarse (touch input)
- Width under 1100px
- Session storage key `dsh-remote-force-desktop` unset or `0`

This ensures desktop or landscape devices remain unaffected.

#### Injected CSS

The adaptation injects a scoped stylesheet with mobile-specific rules, including but not limited to:

- Full viewport height for the main app frame.
- Larger touch targets on sidebar rail buttons and panel icons: minimum 44x44 px.
- Padding adjustments for message lists and composer inputs.
- Input font size size increased to 16px to disable iOS zoom on focus.
- Collapse and reposition sidebar columns for mobile layouts.
- Hide desktop pet plugin decorations.
- Compact header row actions positioning and clipping fixes.

The CSS module is referenced by the fixed injection id `dsh-remote-web-ui/mobile-adapt.css`.

#### Whale Floating Button

The "whale" button (`#dshRemoteWhale`) is a floating UI element displayed when the sidebar rail is collapsed. It:

- Presents a stable touch target to toggle the sidebar open.
- Supports drag positioning, persisted in local storage under key `dsh-remote-whale-pos`.
- When activated, toggles the sidebar and closes detail panels through wired official layout functions.
- Has a fallback toggle for cohorts where the layout face is not yet wired.
- The button label and accessibility are localized using the `translate` function on the window global.

#### Gesture Handling

Swipe gestures respond to pointer events with careful filtering:

- Only single-finger horizontal swipes are recognized.
- Left/right swipes trigger sidebar toggle and session activity changes.
- Gesture cancellation and pointer cancel events clear suppress flags.
- The whale button click is suppressed after swipe invoke to prevent double events.

#### Composer Picker & Header Actions

Two compact picker buttons drill into existing model and effort selection menus. They open the bottom sheet with structural fallback drills supporting multiple locales.

Header action buttons (for example, mode tabs and task badges) are visually repositioned with a transform applied but left in their original DOM location, preserving React reconciliation anchors and interactive behavior.

### Bug Fixes and Refinements

Several issues were addressed to harden the mobile adaptation layer, recorded in detail in agent notes:

- Interaction blocked by skin decoration on sidebar "New Session" button fixed by setting `pointer-events:none` on the skin's pseudo-elements.
- Color theme adaptation for pairing CTA button for universal visibility.
- Session row CSS selectors switched from suffix matching `[class$="_sessionRow"]` to substring matching `[class*="_sessionRow"]` to accommodate official UI state-modified classes.
- App frame selector refined to `[data-dsh-frame], [class*="_frame"]:has([class*="_centerCol")]` for semantic targeting.
- Composer input detection moved to rely on `data-composer-input` attribute and input elements inside the composer to fix enter key handling.
- Header action elements painting fixed to not relocate nodes, preventing clipping, and missing buttons.

---

### Mobile Adaptation Architecture Diagram

```mermaid
flowchart TB
  subgraph MobileAdaptLayer
    A[Mobile Portrait Check]
    B[Inject CSS styles]
    C[Whale Floating Button]
    D[Gesture Handlers]
    E[Compact Pickers & Header Adjustment]
  end

  subgraph OfficialLayoutServices
    L1(Toggle Sidebar)
    L2(Close Details Panel)
  end

  WGlobal["window.__dshRemoteAdapt : RemoteAdaptGlobal"]

  A -- "if true" --> B
  B --> C
  B --> D
  B --> E
  C -- "toggleSidebar action" --> L1
  C -- "closeDetails action" --> L2
  D -- "swipe left/right" --> L1 & L2
  WGlobal -- "API wiring" --> C & D & E

  classDef layer fill:#eee,stroke:#333,stroke-dasharray: 5 5
  class MobileAdaptLayer layer
```

---

## 4.2.3.2 Client Entry (`client/index.ts`)

The main entry point for the remote web UI plugin registers services and mounts UI seats including the mobile adaptation:

- Calls `startMobileAdapt()` inside the plugin lifecycle `apply()` so the adaptation is only active when the plugin is enabled.
- Integrates localization dictionaries under the `remote` namespace.
- Installs sidebar footer remote-control entries and pairing flow components.
- Reports anonymous daily heartbeat telemetry scoped to the package.
- Manages lifecycle dispose to disable adaptation on unload.

This ensures adapting the official UI for mobile is seamless and controllable within the Cordis plugin system.

Sources:  
- `packages/dsh-remote-web-ui/src/client/index.ts:1-154`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md`  
- `packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts:1-150`  

---

## 4.2.3.3 Self-Update Mechanism

### Overview

The dsh-web remote web UI supports autonomous updates via probing releases on the npm registry, detecting installed package versions in the user's dsh profile, and executing `pnpm update --latest` commands. The update system comprises:

- Host-side logic in `update.ts` that robustly resolves package version state, outwardly fetches npm versions and GitHub release notes, identifies the host-installed dsh profile, and performs update runs.
- A client-side React component hierarchy (`UpdateEntry.tsx` and `UpdatePanel.tsx`) implementing the update UI flows.
- An API surface at `/api/update` providing status and run endpoints secured by loopback-only controls.

### Host-Side Update Logic (`update.ts`)

The `update.ts` module contains pure update logic with injected seams to enable extensive unit testing without real IO or network calls. Key features:

#### Version Parsing & Comparison

- Semantic version parser `parseSemver()` parses release and prerelease versions strictly per Semver 2.0.
- `compareVersions()` compares versions with Semver precedence rules, including sorting prereleases below releases and numeric identifiers compared numerically.

#### Profile & Package Resolution

- Profiles detected by searching ancestors of an installed package's manifest file for package.json named with prefix `dsh-profile-`.
- `findProfile()` walks directory ancestors up to a max depth (12) to locate the owning profile directory and name.
- Differentiates between aggregate package `@linxin666/dsh-web-all` and direct installations of family packages for update anchor.
- Checks for linked local dependencies that override family children to handle local dev installs gracefully.

#### Update Status and Package State

- Constructs `UpdatePackageStatus` records comparing local installed versions and npm registry latest versions.
- Defines update modes: "npm", "link" (local package), "missing" (not found).
- Caches GitHub release notes with a TTL for display in the client.

#### Update Execution

- Runs `pnpm update --latest` on the detected profile directory using child process spawn.
- Streams output and returns structured results (success, exit code, output).
- Includes error detection and encoding guards for Windows and ENOSPC conditions.

### Client-Side Update UI

#### `UpdateEntry.tsx`

- Sidebar button presenting an update icon (`IconDownloadOutline16`) with conditional badge.
- Manages local React state for the update check view (`checking`, `result`, `updating`, `done`, `error`).
- Fetches update status on mount and on user panel open via `/api/update/status`.
- Only triggers actual `pnpm update` upon explicit user confirmation (#507).
- Uses tokens to avoid race conditions and stale state updates.
- Integrates localization (`remote` namespace).

#### `UpdatePanel.tsx`

- Presents the update check progress, results, and update run status within a modal dialog.
- Shows comparative versions and structured release notes if available.
- Displays restart hints on success or translated error messages on failure.
- Includes buttons for retrying checks and starting the update.
- Falls back display gracefully to package list when release notes are absent.

---

### Self-Update Data Flow Diagram

```mermaid
sequenceDiagram
  participant Client as Browser UI (UpdateEntry/Panel)
  participant API as /api/update (Host HTTP)
  participant Logic as update.ts (Host Update Logic)
  participant NPM as npm Registry
  participant FS as File System (Profile & Package Manifests)
  participant ChildProc as pnpm child process

  Client->>API: GET /api/update/status  // Fetch version and profile state
  API->>Logic: Retrieve installed package versions
  Logic->>FS: Read package.json manifest files
  Logic->>NPM: Query npm registry for latest versions
  Logic-->>API: Return UpdateStatus JSON
  API-->>Client: Respond with status

  Client->>API: POST /api/update/run   // User triggers update
  API->>Logic: Execute pnpm update in profile
  Logic->>ChildProc: Spawn pnpm update process
  ChildProc-->>Logic: Process exits with output
  Logic-->>API: Send back run result
  API-->>Client: Respond with result
```

---

### Code Entities & System Components Relationship

```mermaid
graph TB
  subgraph RemoteWebUI_Client
    UpdateEntry["UpdateEntry.tsx"] --> UpdatePanel["UpdatePanel.tsx"]
    UpdateEntry --> updateAPI["update-api.ts (fetchUpdateStatus, runUpdate)"]
    UpdatePanel --> updateAPI
    UpdateEntry & UpdatePanel --> locales["locales.ts (remote NS)"]
    MobileAdapt["mobile-adapt.ts"] --> ClientEntry["index.ts"]
  end

  subgraph UpdateLogic_Host
    update_ts["update.ts"]
    npmRegistry["npm Registry (network)"]
    fs["File System (profile manifests)"]
    childProc["child_process (pnpm run)"]
    update_ts --> npmRegistry
    update_ts --> fs
    update_ts --> childProc
  end

  ClientEntry --> MobileAdapt
  ClientEntry --> UpdateEntry
  ClientEntry --> updateAPI
  updateAPI --> update_ts

  MobileAdapt -.->|window.__dshRemoteAdapt| ClientEntry
```

---

## Summary

The mobile adaptation layer enhances the official dsh-web desktop UI with a robust touch-friendly overlay that activates only on qualifying portrait-mode devices. It provides important ergonomic improvements without creating a separate UI and includes extensive gestures and UI polish aligned with official layout behavior.

The self-update system integrates tightly with the npm ecosystem and the dsh profile package configuration, exposing an update panel in the sidebar that allows users to check for and apply updates safely. The update logic operates in the host process with injectable seams for full test coverage and coherent error handling.

This section ties the user-facing mobile experience and the robust self-update capability together to improve usability and maintenance for dsh-web remote users.

---

# Sources

- `packages/dsh-remote-web-ui/src/client/mobile-adapt.ts:1-154`  
- `packages/dsh-remote-web-ui/src/client/index.ts:1-154`  
- `packages/dsh-remote-web-ui/src/update.ts:1-177`  
- `packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx:1-144`  
- `packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx:1-173`  
- `packages/dsh-remote-web-ui/src/client/update-api.ts:1-50`  
- `packages/dsh-remote-web-ui/tests/mobile-adapt.spec.ts:1-150`  
- `packages/dsh-remote-web-ui/tests/update.spec.ts:1-183`  
- `packages/dsh-remote-web-ui/tests/update-entry.spec.tsx:1-161`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.md`  
- `.agents/notes/implemented/bug-fix/2026-09-09-mobile-remote-tap-and-adaptation-fixes.zh.md`

---

# Page: Desktop Pet

# Desktop Pet (Section 4.3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-pet/README.i18n.yaml](packages/dsh-pet/README.i18n.yaml)
- [packages/dsh-pet/README.md](packages/dsh-pet/README.md)
- [packages/dsh-pet/README.zh.md](packages/dsh-pet/README.zh.md)
- [packages/dsh-pet/src/client/PetDockEntry.tsx](packages/dsh-pet/src/client/PetDockEntry.tsx)
- [packages/dsh-pet/src/client/PetSprite.test.tsx](packages/dsh-pet/src/client/PetSprite.test.tsx)
- [packages/dsh-pet/src/client/PetSprite.tsx](packages/dsh-pet/src/client/PetSprite.tsx)
- [packages/dsh-pet/src/client/locales.ts](packages/dsh-pet/src/client/locales.ts)
- [packages/dsh-pet/src/client/pet-css.test.ts](packages/dsh-pet/src/client/pet-css.test.ts)
- [packages/dsh-pet/src/client/pet.module.css](packages/dsh-pet/src/client/pet.module.css)
- [packages/dsh-pet/src/service.ts](packages/dsh-pet/src/service.ts)
- [packages/dsh-pet/tests/service-enabled.spec.ts](packages/dsh-pet/tests/service-enabled.spec.ts)

</details>



The **Desktop Pet** plugin is a registry-driven companion system integrated into DeepSeek Harness (DSH) Web. It serves as a lively, animated desktop mascot that reacts to user sessions and activities. This plugin combines a host service managing state, a flexible rendering system for avatar animation, and an engaging gameplay economy centered around affinity and "treats" (a virtual currency). The design supports multiple pets via pluggable manifests and assets, enabling easy extensibility without code changes.

This page gives a **high-level overview** of the Desktop Pet plugin's three main subdomains:

- Host service, registry, and API routes
- Client-side rendering engines
- Gameplay mechanics, persistence, and settings

More detailed technical documentation for each topic is delegated to child pages.

---

## 4.3.1 Pet Host Service, Registry & Routes

The host service acts as the **primary state manager and API gateway** for the Desktop Pet plugin. It listens to various session-level events emitted by DSH (e.g., assistant activities, tool calls, turn completions) and projects them onto the pet's state machine. This determines the pet's animation phase, status bubbles, and inner "whisper" messages.

At startup, the host **builds a registry** of available pets by scanning multiple sources, including built-in assets, user custom pets, and composed config entries. The registry enforces a versioned pet manifest contract (v1 and v2), which includes metadata, animation sequences, renderer selection, and optionally voice pack overrides.

The host exposes a set of RPC methods under the `pet.*` namespace that clients consume:

- `pet.state`: Returns the overall pet snapshot, including display layout, active animation, session bubbles, and affinity view.
- `pet.pets`: Returns the full pet registry.
- `pet.interact`: Actions like petting or feeding which update affinity and resource ledgers.
- Configuration setters: e.g., visibility, pet positioning, renaming.

The service also orchestrates:

- Affinity and treats ledger updates
- Persistent settings storage and migration
- Status decoration assets for enriched UI bubbles
- Event projection, chatter text pools, and voice pack merging

Together, this machinery implements the pet's behavior, multi-session coordination, and a host-global pet presence.

For details, see [Pet Host Service, Registry & Routes](#4.3.1).

---

## 4.3.2 Pet Client Rendering & Renderers

Rendering the pet is the browser half's main responsibility. The visual experience hinges on a **registry-driven runtime** that continuously animates the pet sprite according to the host-provided state. It offers:

- A floating, fixed-position pet sprite rendered as a React portal (`PetSprite` component) on document body.
- Animated sprite playback synchronized to state machine phases using defined tracks and sprite sheets.
- Interactive UI surfaced via hover panels (feed, rename, hide) and click events (pet the sprite).
- Drag support for repositioning, persisting coordinates back to host configuration.

The rendering supports multiple **renderer backends**, selectable per pet manifest:

- `sprite2d`: Traditional spritesheet grid animation.
- `live2d`: WebGL-driven Live2D models requiring external Cubism Core runtime.
- `frames2d`: Directory of individual frames for frame-by-frame sequences.

The `PetRendererSwitch` component dynamically picks the correct renderer based on the current pet manifest.

The pet UI layer also overlays:

- Status and whisper bubbles conveying live session feedback.
- Gameplay HUD elements for pets that implement gameplay blocks.
- Visual decorations like animated ornaments atop the sprites.

This design cleanly separates the visual representation from gameplay and state management.

For details, see [Pet Client Rendering & Renderers](#4.3.2).

---

## 4.3.3 Pet Gameplay, Ledger & Settings

Beyond animation and interaction, the Desktop Pet features a **gameplay economy** centered around affinity and resource management:

- **Affinity** represents the bond level with the pet, increasing via interactions and session completions. It advances through predefined ranks (e.g., Baby Whale → Companion → Lifelong Companion).
- **Treats (小鱼干)** are a consumable currency granted on a slow timer and per activity, used to feed the pet.
- The pet tracks cooldowns on petting and feeding actions to pace gameplay.
- Gameplay verbs include workflows like "work," "sleep," or purchasing skins from an in-game shop.

The gameplay state lives alongside UI overlays (HUD, action cards) integrated into the pet rendering. The plugin persists gameplay state and pet naming independently per pet.

User settings allow:

- Selecting the active pet from the registered pool
- Adjusting size, position, bubble text scaling
- Toggling visibility and decoration modes
- Managing per-pet names persistently

All gameplay and settings updates synchronize with the host service, allowing a cohesive experience regardless of active session or device.

For details, see [Pet Gameplay, Ledger & Settings](#4.3.3).

---

## How These Components Work Together

```mermaid
flowchart TD
  A[Host Service (PetService)] -->|Serves API, manages state| B[Client React UI]
  B -->|Fetches Snapshot & Registry| C[PetDockEntry & PetSprite]
  C -->|Delegates rendering| D[Renderer Switch]
  D --> E{Renderer Type}
  E -->|sprite2d| F[Sprite2D Renderer]
  E -->|live2d| G[Live2D Renderer]
  E -->|frames2d| H[Frames2D Renderer]
  A -->|Updates affinity, treats ledger| I[Gameplay Engine]
  I -->|Exposes gameplay API| C
  C -->|User interactions (pet, feed, drag, rename)| A
  A -->|Persists settings| J[Settings Storage]

  subgraph Host-Side
    A
    I
    J
  end

  subgraph Client-Side
    B
    C
    D
    E
    F
    G
    H
  end
```

*This diagram maps the system's natural language components ("Host Service," "Renderer," "Gameplay Engine") to code entities such as `PetService`, `PetDockEntry`, `PetSprite`, and renderer components.*

Sources:  
`packages/dsh-pet/src/service.ts:1-183`  
`packages/dsh-pet/src/client/PetDockEntry.tsx:1-164`  
`packages/dsh-pet/src/client/PetSprite.tsx:1-143`  

---

## Natural Language to Code Entity Mapping for Pet Registry and Manifest

```mermaid
flowchart TD
  PetRegistry["Pet Registry (loadPetRegistry)"]
  PetManifest["Pet Manifest (pet.json)"]
  PetDefinition["PetDefinition Interface"]
  PetStateMachine["PetStateMachine"]
  VoicePack["Voice Packs (voice.json)"]
  Decoration["Status Decorations"]
  EventProjection["Event Projection (projectOfficialEvent)"]

  PetService["PetService (Host)"] -->|Maintains| PetRegistry
  PetRegistry -->|Holds| PetManifest
  PetManifest -->|Defines| PetDefinition
  PetService -->|Runs| PetStateMachine
  PetStateMachine -->|Produces| PetStateSnapshot
  PetService -->|Uses| VoicePack
  PetService -->|Manages| Decoration
  PetService -->|Projects| EventProjection
```

*This diagram associates Desktop Pet concepts such as the registry, pet manifests, and events with their corresponding code artifacts and modules.*

Sources:  
`packages/dsh-pet/src/registry.ts:40-80`  
`packages/dsh-pet/src/service.ts:1-183`  
`packages/dsh-pet/src/voice-pack.ts:10-70`  

---

## Summary

The Desktop Pet plugin delivers:

- A **registry-driven architecture**: pets are data manifests plus assets, no additional code required.
- A **host-managed service layer** that reacts to multi-session events and yields pet animation states and interaction bubbles.
- A **client rendering system** with multiple pluggable renderers supporting traditional spritesheets, Live2D models, and framesets.
- A **gameplay economy** built on affinity, treat consumption, and user-driven actions, with persistent settings and per-pet naming.
- A well-defined **API contract** enabling browser clients to embed dynamic animated pets that respond seamlessly to user workflow.

This layered design enables easy extension with custom pets, voice packs, decorations, and gameplay variants without patching the core plugin code.

For implementation details of each subdomain, refer to the following child pages:

- [Pet Host Service, Registry & Routes](#4.3.1)  
- [Pet Client Rendering & Renderers](#4.3.2)  
- [Pet Gameplay, Ledger & Settings](#4.3.3)  

---

# References

- `packages/dsh-pet/src/service.ts:1-183`  
- `packages/dsh-pet/src/client/PetSprite.tsx:1-143`  
- `packages/dsh-pet/src/client/PetDockEntry.tsx:1-164`  
- `packages/dsh-pet/README.md:1-62`  
- `packages/dsh-pet/README.zh.md:1-135`  
- `packages/dsh-pet/src/client/locales.ts:1-161`  
- `packages/dsh-pet/src/registry.ts` (implied for registry)  
- `packages/dsh-pet/src/voice-pack.ts` (implied for voice packs)

---

# Page: Pet Host Service, Registry & Routes

# 4.3.1 Pet Host Service, Registry & Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-pet/assets/whale-refined/pet.json](packages/dsh-pet/assets/whale-refined/pet.json)
- [packages/dsh-pet/assets/whale-refined/spritesheet.webp](packages/dsh-pet/assets/whale-refined/spritesheet.webp)
- [packages/dsh-pet/assets/whale/pet.json](packages/dsh-pet/assets/whale/pet.json)
- [packages/dsh-pet/contracts/pet-manifest-v2.schema.json](packages/dsh-pet/contracts/pet-manifest-v2.schema.json)
- [packages/dsh-pet/contracts/status-decoration-v1.schema.json](packages/dsh-pet/contracts/status-decoration-v1.schema.json)
- [packages/dsh-pet/contracts/voice-pack-v1.schema.json](packages/dsh-pet/contracts/voice-pack-v1.schema.json)
- [packages/dsh-pet/src/chatter.test.ts](packages/dsh-pet/src/chatter.test.ts)
- [packages/dsh-pet/src/chatter.ts](packages/dsh-pet/src/chatter.ts)
- [packages/dsh-pet/src/contracts/status-decoration.ts](packages/dsh-pet/src/contracts/status-decoration.ts)
- [packages/dsh-pet/src/decoration.test.ts](packages/dsh-pet/src/decoration.test.ts)
- [packages/dsh-pet/src/decoration.ts](packages/dsh-pet/src/decoration.ts)
- [packages/dsh-pet/src/event-projection.ts](packages/dsh-pet/src/event-projection.ts)
- [packages/dsh-pet/src/image-dimensions.test.ts](packages/dsh-pet/src/image-dimensions.test.ts)
- [packages/dsh-pet/src/image-dimensions.ts](packages/dsh-pet/src/image-dimensions.ts)
- [packages/dsh-pet/src/index.ts](packages/dsh-pet/src/index.ts)
- [packages/dsh-pet/src/manifest-v2.test.ts](packages/dsh-pet/src/manifest-v2.test.ts)
- [packages/dsh-pet/src/manifest-v2.ts](packages/dsh-pet/src/manifest-v2.ts)
- [packages/dsh-pet/src/registry.test.ts](packages/dsh-pet/src/registry.test.ts)
- [packages/dsh-pet/src/registry.ts](packages/dsh-pet/src/registry.ts)
- [packages/dsh-pet/src/routes.ts](packages/dsh-pet/src/routes.ts)
- [packages/dsh-pet/src/state.test.ts](packages/dsh-pet/src/state.test.ts)
- [packages/dsh-pet/src/state.ts](packages/dsh-pet/src/state.ts)
- [packages/dsh-pet/src/voice-pack.test.ts](packages/dsh-pet/src/voice-pack.test.ts)
- [packages/dsh-pet/src/voice-pack.ts](packages/dsh-pet/src/voice-pack.ts)
- [packages/dsh-pet/tests/asset-security.spec.ts](packages/dsh-pet/tests/asset-security.spec.ts)
- [packages/dsh-pet/tests/live2d-assets.spec.ts](packages/dsh-pet/tests/live2d-assets.spec.ts)
- [packages/dsh-pet/tests/routes.spec.ts](packages/dsh-pet/tests/routes.spec.ts)

</details>



This section documents the core implementation of the **Pet Host Service**, its **registry**, associated **HTTP routes**, asset security considerations, and auxiliary features such as manifest-v2 validation, decorations, event projection, chatter, and voice packs. These components together enable the *dsh-web* desktop pet plugin to manage a flexible companion pet system fully decoupled from client code changes.

---

## Overview

The Pet Host Service plugin manages *pets* that serve as animated desktop companions aiding user sessions with thematic animations, interactive chatter, and subtle feedback based on runtime situational events.

- The **Pet Registry** is a core asset catalog aggregating pets from multiple sources: built-in assets, user directories, and composable manifests.
- The **Pet Service** exposes operational state and handles persistence.
- **Routes** serve pet assets (images, Live2D models), JSON manifests, diagnostics, and service APIs to the browser half securely.
- The system enforces **asset security** to prevent directory traversal or unauthorized access.
- Pet assets follow the **manifest-v2** format, enabling structured validation and supporting multiple renderers (sprite2d, live2d, frames2d).
- Pets support **decorations**, event-driven **voice chatter**, and **voice pack** overrides for dynamic text lines and UI panel modifications.
- **Event projection** maps durable session events into pet-activity states guiding pet animations and inner voice reactions.

This page dives into the detailed implementation and data flow of these interconnected parts.

---

## 1. Pet Registry: Multi-source Pet Manifest Loading and Normalization

### Purpose

The **Pet Registry** acts as the authoritative catalog of all pets known at runtime. It supports transparent aggregation of pets from:

1. Built-in package assets under `assets/` (e.g., `assets/whale`)
2. Hatch-pet directory (`$CODEX_HOME/pets` or `~/.codex/pets`)
3. The host application pet directory (`$DSH_HOME/pets`)
4. Embedded manifest entries via configuration (`PetConfig.pets`)

The registry merges these sources with later sources overriding earlier ones by pet ID.

### Pet Manifest Contract

Each pet is represented as a directory containing a JSON manifest (`pet.json`) plus associated image or model assets:

- Manifest follows **Codex/hatch-pet contract**: usually an 8x9 (columns x rows) atlas of 192x208 px cells.
- Supports **manifest v1** (legacy) and **manifest v2** (structured & validated) formats.
- Renderer kinds: `sprite2d` (atlas-based), `live2d` (Cubism models), or `frames2d` (structured frame sequences).
- Pet attributes include id, displayName, license, description, sprite sheet paths, frame counts, track durations, animation sequences, and remarks (text lines for interactions).
  
### Key Constants and Defaults

- `PET_ROW_ORDER`: fixed row animation states (e.g., idle, running, waving).
- `DEFAULT_PET_CELL`: atlas cell size `{width: 192, height: 208}`.
- `DEFAULT_FRAME_COUNTS`: default per-row frame counts `[6,8,8,4,5,8,6,6,6]`.
- `DEFAULT_TRACK_PATTERNS`: default animation durations and loop settings per animation state.

### Core Functions & Types

- `loadPetRegistry(...)`: scans all source directories, loads and normalizes pet manifests, verifies asset paths, and rejects unsafe or malformed entries.
- `resolvePetManifest(rawManifest, rootDirectory, options?)`: normalizes and validates a raw pet manifest merging defaults and applying manifest-v2 validation.
- Asset URLs are constructed with path-safe encoding for `/pet/<id>/` serving.
- Remarks are normalized into typed pools (e.g., `pet`, `feed`) for interaction text.
- Voice packs (`voice.json`) are merged and normalized separately to overlay custom chatter lines or panel UI text.

### Data Flow

```mermaid
flowchart TD
  A[Pet Sources]
  A1[Package assets: assets/]
  A2[Codex pets: $CODEX_HOME/pets]
  A3[DSH user pets: $DSH_HOME/pets]
  A4[Config manifests: PetConfig.pets]

  subgraph "Sources"
    A1 --> B[pet.json + assets]
    A2 --> B
    A3 --> B
    A4 --> B
  end

  B --> C[resolvePetManifest()]
  C --> D[PetRegistry (normalized entries)]

  style A1 fill:#f9f,stroke:#333,stroke-width:1px
  style A2 fill:#f9f,stroke:#333,stroke-width:1px
  style A3 fill:#f9f,stroke:#333,stroke-width:1px
  style A4 fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#bfdbff,stroke:#333,stroke-width:1.5px
  style C fill:#f0f0f0,stroke:#333,stroke-width:1px
  style D fill:#bbffbb,stroke:#333,stroke-width:1.5px
```

This layering allows adding pets without runtime code changes by simply dropping valid pet directories or composing manifests.

**Sources:**  
`packages/dsh-pet/src/registry.ts:1-158`  
`packages/dsh-pet/src/registry.test.ts:1-153`  
`packages/dsh-pet/assets/whale/pet.json`  
`packages/dsh-pet/assets/whale-refined/pet.json`

---

## 2. Pet Host Service

### Role

The **PetService** class mediates runtime pet state, persistency, and higher-level user interactions. It:

- Keeps current selected pet
- Manages scene state (phases like idle, thinking)
- Handles ledger entries like affinity scores and treat counts
- Coordinates event-driven updates (e.g., session projections)

The PetService depends on the **PetRegistry** to list available pets and retrieve manifest data.

### Interaction with Registry

- `PetService` constructor receives a `PetRegistry` instance.
- Exposes methods to query the registry, get/set current pet, and access aggregated voice packs and remarks.
- Persistence stores selections and preferences in a dedicated directory (`persistDir`).

### Example (Test Setup)

In tests, PetService is constructed using a runtime registry loading from a temporary directory with asset files:

```ts
const registry = loadPetRegistry({ packageRoot: dir, petsDir: '', dshPetsDir: '' })
const service = new PetService(ctx, { persistDir: join(dir, 'home'), registry })
```

**Sources:**  
`packages/dsh-pet/tests/routes.spec.ts:9-55`

---

## 3. HTTP Routes: Secure Asset & API Serving

### Route Structure

Two principal route prefixes are exposed by PetService:

| Route Prefix                      | Purpose                          |
|----------------------------------|---------------------------------|
| `/api/pet/*`                     | JSON service API endpoints       |
| `/pet/<id>/*`                    | Serve static pet assets          |

- The API returns JSON data about pets, current state, diagnostics.
- Asset routes serve pet manifests, sprite atlases, previews, Live2D models, and decorations.
- Each pet's assets live under `/pet/<id>/`; this includes manifest files (`pet.json`), image atlases, preview images, and for live2d pets, model resources.

### Asset Security

- The routes enforce **realpath containment**: asset requests can only serve files physically inside the pet directory or its allowed closures; symlinks escaping roots are forbidden.
- Path segments are validated to prevent directory traversal (`../`) or absolute paths.
- Maximum size caps are enforced per asset class (manifest, image, model).
- Supported mime types for images and JSON are explicitly recognized.
- Requests failing validation or method checks receive 403, 404, or 405 HTTP errors accordingly.

### Route Creation Helpers

- `makePetRoutes({service, ctx})` generates route tables for the above prefixes.
- `guard(ctx, req, res)` enforces loopback-only or paired-device cookie permissions.
- Routes wrap async service calls and JSON responses with proper error handling and 304 caching support.

### Example Path Handling Logic

- Validate requested `<id>` exists in registry.
- Check requested file path normalized and contained.
- Stream or serve file with appropriate content-type.
- Handle caching headers and size caps.

### Supported Assets & Limits

| Asset Type          | Max Size            |
|---------------------|---------------------|
| Manifest (pet.json) | 64 KB               |
| Image (spritesheets)| 20 MB               |
| Model (Live2D, M3)  | 32 MB               |

**Sources:**  
`packages/dsh-pet/src/routes.ts:1-166`  
`packages/dsh-pet/tests/routes.spec.ts:1-157`

---

## 4. Manifest-v2 Parsing and Validation

The pet registry depends on parsing manifests strictly per **manifest-v2 schema**:

- Fails closed on unknown keys or invalid paths.
- Differentiates renderer kinds: `sprite2d`, `live2d`, `frames2d`.
- Checks required fields (`id`, `displayName`, `license`, and correct renderer block).
- Uses fallback defaults on missing optional fields.
- V1 manifests (no `petManifestVersion` field) are compat-read as `sprite2d` with migration hints.
- Live2D manifests require `.model3.json` files and motions mapping.

Manifest parsing uses the top-level `parsePetManifest(rawManifest, sourceDirectory)` entry point.

**Sources:**  
`packages/dsh-pet/src/manifest-v2.ts:1-159`  
`packages/dsh-pet/src/manifest-v2.test.ts:1-178`  
`packages/dsh-pet/contracts/pet-manifest-v2.schema.json`

---

## 5. Decorations Support

The pet system supports **decorations** which augment pets with simple frame-cell animations representing status effects or mood enhancers:

- Decoration manifests live in subfolders (e.g. `assets/decorations/whale`).
- They define an API version, id, displayName, licenses, atlas images, cell sizes, columns, frame milliseconds, and animation phases.
- Decoration assets and their manifests are served via the same `/pet/<id>/` routes.
- Decorations adhere to similar asset security and size caps.

**Sources:**  
`packages/dsh-pet/src/decoration.ts`  
`packages/dsh-pet/tests/routes.spec.ts:37-51`

---

## 6. Event Projection: Mapping Session Events to Pet Visual Phases

The **event-projection** module maps durable session events (e.g., turn start/end, tool calls/results) into pet visual **activity phases** and inner chatter.

### Key concepts:

- Maintains a per-session `ProjectionRuntime`.
- Tracks active tool calls, test tool invocations.
- Generates pet state inputs `{ phase, line }` reflecting the current session status.
- Wakes inner **whispers** for outcomes (success/failure/test passes).
- Integrates with the chatter system to deliver meaningful and thematic pet status lines.

This projection feeds pet animation state machines and inner voice behaviors, ensuring pets properly react to the user’s workflow.

```mermaid
flowchart LR
  S[Session Event Stream] --> P[ProjectionRuntime]
  P --> PetStateInput[PetStateInput {phase, line}]
  P --> Whisper[Inner Whisper]
  PetStateInput --> PetRenderer
  Whisper --> PetChatterSystem
```

**Sources:**  
`packages/dsh-pet/src/event-projection.ts:1-171`

---

## 7. Chatter and Voice Packs: Dynamic Pet Speech and UI

### Chatter System

The pet chatter module manages:

- **Status voice**: rotating per-scene text pools that provide contextual pet bubble messages.
- **Murmur engine**: inner voice whispers triggered by situations and outcomes.
- Supports multiple **status scenes** (`prepare`, `waiting`, `thinking`, `review`, `done`, `failed`, etc.).
- Categorizes tools into families for friendlier status lines.
- Enforces deterministic round-robin cycling of lines for liveliness without flicker or randomness.

### Voice Packs

- Voice packs allow pets or users to override built-in chat pools and panel UI labels/statistics.
- They are JSON files (`voice.json`) layered on top of built-in lines via normalized merging.
- Voice pack lines are length capped and forbidden from including unapproved placeholders.
- Provide hover panel action button labels and stat formats.
- Attach remarks and affinity rank name overrides.

Voice packs are merged at runtime and their overrides affect both UI and chatter without code changes.

**Sources:**  
`packages/dsh-pet/src/chatter.ts`  
`packages/dsh-pet/src/voice-pack.ts`

---

## Summary Mermaid Diagram: Natural Language to Code Entities Mapping

```mermaid
graph TD
  NL_Pets["Natural Language: Pets"]
  NL_Registry["Pet Registry"]
  NL_Service["PetService"]
  NL_Routes["HTTP Routes (/api/pet/*, /pet/<id>/*)"]
  NL_Manifest["Manifest-v2"]
  NL_Security["Asset Security"]
  NL_Decorations["Decorations"]
  NL_Projection["Event Projection"]
  NL_Chatter["Chatter & Voice Packs"]

  CE_Registry["Code: loadPetRegistry(), resolvePetManifest()"]
  CE_Service["Code: PetService class"]
  CE_Routes["Code: makePetRoutes(), guard(), routes.ts"]
  CE_Manifest["Code: parsePetManifest(), manifest-v2.ts"]
  CE_Security["Code: containedRealpath(), path validation"]
  CE_Decorations["Code: parseDecorationManifest(), decoration.ts"]
  CE_Projection["Code: projectOfficialEvent(), ProjectionRuntime"]
  CE_Chatter["Code: StatusVoice, WhisperEngine, chatter.ts, voice-pack.ts"]

  NL_Pets --> CE_Registry
  NL_Registry --> CE_Service
  NL_Service --> CE_Routes
  NL_Pets --> CE_Manifest
  NL_Pets --> CE_Decorations
  NL_Pets --> CE_Chatter
  CE_Routes --> CE_Security
  CE_Projection --> CE_Chatter
  CE_Projection --> CE_Service
```

**Sources:** Aggregated from all above listed files.

---

# Notes for Developers

- Adding a new pet only requires dropping a directory with a valid `pet.json` and associated assets to one of the scanned pet directories.
- Use `loadPetRegistry()` to load pets programmatically and retrieve `PetEntryView` elements for UI rendering.
- The pet asset routes enforce strict path containment to prevent serving arbitrary files.
- The manifest-v2 format is authoritative; validate new pets accordingly.
- Voice packs enable customization of pet voice lines and UI labeling without recompilation.
- Event projection is critical for meaningful pet reactions; ensure session events conform to DSH session vocabulary.
- Decoration assets add visual flair and are integrated seamlessly by the registry and routes.

---

# References

- `packages/dsh-pet/src/registry.ts`  
- `packages/dsh-pet/src/service.ts` (PetService class referenced indirectly)  
- `packages/dsh-pet/src/routes.ts`  
- `packages/dsh-pet/src/manifest-v2.ts`  
- `packages/dsh-pet/src/decoration.ts`  
- `packages/dsh-pet/src/event-projection.ts`  
- `packages/dsh-pet/src/chatter.ts`  
- `packages/dsh-pet/src/voice-pack.ts`  
- `packages/dsh-pet/tests/routes.spec.ts`  
- `packages/dsh-pet/src/registry.test.ts`  

This completes the detailed technical overview of the Pet Host Service, Registry & Routes subsystem.

---

# Page: Pet Client Rendering & Renderers

# 4.3.2 Pet Client Rendering & Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.md](.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.md](.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.zh.md)
- [packages/dsh-pet/README.i18n.yaml](packages/dsh-pet/README.i18n.yaml)
- [packages/dsh-pet/README.md](packages/dsh-pet/README.md)
- [packages/dsh-pet/README.zh.md](packages/dsh-pet/README.zh.md)
- [packages/dsh-pet/src/client/PetDockEntry.tsx](packages/dsh-pet/src/client/PetDockEntry.tsx)
- [packages/dsh-pet/src/client/PetSprite.test.tsx](packages/dsh-pet/src/client/PetSprite.test.tsx)
- [packages/dsh-pet/src/client/PetSprite.tsx](packages/dsh-pet/src/client/PetSprite.tsx)
- [packages/dsh-pet/src/client/locales.ts](packages/dsh-pet/src/client/locales.ts)
- [packages/dsh-pet/src/client/pet-css.test.ts](packages/dsh-pet/src/client/pet-css.test.ts)
- [packages/dsh-pet/src/client/pet.module.css](packages/dsh-pet/src/client/pet.module.css)
- [packages/dsh-pet/src/client/renderers/Frames2dVisualMount.tsx](packages/dsh-pet/src/client/renderers/Frames2dVisualMount.tsx)
- [packages/dsh-pet/src/client/renderers/PetRendererSwitch.test.tsx](packages/dsh-pet/src/client/renderers/PetRendererSwitch.test.tsx)
- [packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx](packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx)
- [packages/dsh-pet/src/client/renderers/frames2d.test.ts](packages/dsh-pet/src/client/renderers/frames2d.test.ts)
- [packages/dsh-pet/src/client/renderers/frames2d.ts](packages/dsh-pet/src/client/renderers/frames2d.ts)
- [packages/dsh-pet/src/client/renderers/live2d.test.ts](packages/dsh-pet/src/client/renderers/live2d.test.ts)
- [packages/dsh-pet/src/client/renderers/live2d.ts](packages/dsh-pet/src/client/renderers/live2d.ts)
- [packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.test.tsx](packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.test.tsx)
- [packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.tsx](packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.tsx)
- [packages/dsh-pet/src/client/renderers/live2d/runtime.test.ts](packages/dsh-pet/src/client/renderers/live2d/runtime.test.ts)
- [packages/dsh-pet/src/client/renderers/live2d/runtime.ts](packages/dsh-pet/src/client/renderers/live2d/runtime.ts)
- [packages/dsh-pet/src/service.ts](packages/dsh-pet/src/service.ts)
- [packages/dsh-pet/tests/service-enabled.spec.ts](packages/dsh-pet/tests/service-enabled.spec.ts)

</details>



This page provides an in-depth technical exposition of the client-side rendering architecture and implementation for the Desktop Pet plugin (`dsh-pet`). It focuses on the **PetSprite** animation loop, the global **PetDockEntry**, the different renderers namely **frames2d**, **sprite2d**, and **live2d**, and how the system orchestrates the dynamic switching between renderers.

---

## Purpose and Scope

The pet client rendering subsystem animates and displays companion pets in the DeepSeek Harness desktop UI. It connects the host service animation snapshot to various renderer implementations, enabling different types of visualizations: traditional spritesheets, live 2D models, or free-form frames-based renderers.

Rendering is encapsulated in pluggable renderer modules that receive phase animation events, play corresponding tracks, and expose a unified API for gameplay and interaction integration. The **PetDockEntry** component globally hosts the floating pet UI, managing summon/hide states and driving the selected renderer with up-to-date state and user actions.

---

## 1. PetSprite: The Animation Loop and Interaction Surface

`PetSprite` is the central React component rendering the floating pet sprite UI in the browser. It is a **fixed-position floating portal** mounted to `document.body` or a configurable portal target element, independent of session-scoped UI to remain visible on screens such as new-conversation without sessions.

### Key Roles

- Displays the pet graphics driven by the current host animation snapshot.
- Plays the animation track matching the host's `PetStateView`.
- Handles user input interactions: clicking to pet (affinity gain), feeding, renaming, hiding, dragging (with persisted position).
- Shows ephemeral reaction bubbles with animations.
- Supports compositional injection of custom visuals and gameplay HUD overlays for extensible UI scenarios.
- Reacts to multi-session activity states with a sophisticated bubble stack UI showing session status and inner whispers.

### Props and Data Flow

- `snapshot` (`PetStateView | null`): The current pet's animation and state snapshot from the host service.
- `definition` (`PetDefinition`): Registry metadata about the pet's graphics and animation tracks.
- `display` (`PetDisplayConfig`): Configured display parameters such as visibility, size, position, and bubble scale.
- `feedback` (`PetFeedback | null`): Transient pet reaction feedback for click or feed events.
- Event handlers: callbacks for petting, feeding, hiding, rename, drag ending, session navigation, and feedback lifecycle.

### Animation Handling

- Uses the pet definition's animation tracks and the current animation phase from the snapshot.
- The `PetSprite` applies frame selection via utility functions manipulating atlas coordinates and timing.
- Supports stable looping sequences that only advance after finishing each track.
- Provides the **StatusOrnament** sub-component: animates status decoration bubbles with CSS background-position sequences, respecting user reduced motion preferences.

### UI Composition Notes

- Portal target defaults to `document.body` but can be overridden to bind within specific root elements for layering and skinning consistency.
- Interaction chrome (drag handles, bubbles, panel) is rendered in-band.
- Custom visuals and gameplay HUDs are injected children rendered within the sprite container, enabling alternative renderer visuals.

---

## 2. PetDockEntry: Global Floating Pet Container

`PetDockEntry` is the **entrypoint React component** for rendering the pet at the application level outside any session scope.

### Responsibilities

- Maintains connectivity with the **PetStoreInstance**, a reactive state snapshot store carrying the pet's state, registry, and interaction feedback.
- Ensures initial fetch of pet snapshots and registry data upon mount.
- Observes store snapshot changes with `useSyncExternalStore` and dynamically resolves the pet definition by current snapshot pet ID.
- Renders either:
  - The **visible PetSprite** managed by the `PetRendererSwitch` (which delegates to specific renderer implementations),
  - Or a summon button placed fixed at the last-known pet position if the pet is hidden.
- Tracks and wires gameplay features via the `GameplayHud` component and associated `GameplayBus`.
- Manages a `DragStream` observable to handle pointer drag gestures across gameplay and sprite components.

### Data Flow

The `PetDockEntry` receives props from the plugin Apply that injects action callbacks (`pet`, `feed`, `hide`, `summon`, `dragEnd`, `rename`, `openSession`, `feedbackDone`) and the store instance itself.

```mermaid
flowchart TD
  A[PetStoreInstance (snapshot, registry, feedback)] -->|subscribe| B[PetDockEntry]
  B --> C[PetRendererSwitch]
  B --> D[PetSprite]
  B --> E[GameplayHud]
  B --> F[Summon Button]
  F -->|onClick| G[summon()]
  D -->|onPet| H[pet()]
  D -->|onFeed| I[feed()]
  D -->|onHide| J[hide()]
  D -->|onDragEnd| K[dragEnd()]
  D -->|onRename| L[rename()]
  D -->|onOpenSession| M[openSession()]
  D -->|onFeedbackDone| N[feedbackDone()]
```

---

## 3. Renderers: Frames2d, Sprite2d, and Live2d

The pet client supports pluggable renderers to display pet animations according to various manifest versions and animation techniques. Each renderer implements a common interface (`PetRenderer`) and is dynamically selected by the registry entry's declared `renderer` field.

### 3.1 Frames2d Renderer

- **Overview:** Plays named frame-sequence tracks from a directory-based frames2d pet manifest block (v2).
- **Track Layout:** Each track is a sequence of image frame URLs and corresponding frame durations with looping and fallback semantics.
- **Phases:** Maps `ActivityPhase` events (e.g., `idle`, `waiting`, `thinking`) to a track to play.
- **Skins Support:** Allows multiple selectable skins that override the base idle track and add tap/click action tracks and gameplay-oriented track overrides.
- **Technical Details:**
  - Uses **Canvas with ImageBitmap** rendering where supported for efficient frame drawing.
  - Falls back to classic `<img>` element swapping if APIs are missing (e.g., jsdom test environment).
  - Includes a **stall watchdog** (1.2s) that recycles the playback chain if stuck.
  - Fully validates config fail-closed for robustness.
  - Exposes a `Frames2dRendererHandle` API for:
    - Forcing a track override (gameplay driven).
    - Swapping base idle track (skin switching).
    - Querying current playing track (diagnostics).
  
### 3.2 Sprite2d Renderer

- The legacy renderer interpreting atlas-style sprite sheets organized in fixed grids.
- Plays fixed rows of frame sequences per named track with durations.
- Common for v1 pet manifests and fallback rendering.
- The animation plays by setting CSS background image position on a div.

### 3.3 Live2d Renderer

- A modern renderer using the Live2D Cubism SDK (WebGL + Pixi.js).
- Supports complex face rigs and model dynamics.
- Due to licensing, the Cubism Core runtime is **not bundled**, requiring users to install the official runtime at runtime (`live2dcubismcore.min.js`).
- The live2d renderer loads model files and supports motions, expressions, and hit areas defined in the manifest.
- Falls back with localized errors when the runtime or model loading fails.

---

## 4. Runtime Renderer Switching: `PetRendererSwitch`

The `PetRendererSwitch` component manages the selection of the appropriate renderer at runtime based on the pet's manifest metadata.

### Behavior

- Receives the pet `definition` and current `phase`.
- Dynamically mounts the internal renderer that corresponds to the declared `renderer` value: `'sprite2d'`, `'live2d'`, `'frames2d'`.
- Passes necessary state and callbacks down.
- For unsupported or failed renderers, renders a localized error message explaining the unavailability or missing runtime components.
- Supports injecting the composed `PetSprite` as its child to coordinate the visual display while isolating technical renderer switching.
- Exposes gameplay tap and panel menu event handlers to renderer layers that require them.

### Benefits

- Clean separation of rendering concerns.
- Easily extensible for future renderer types.
- Centralized error handling with user-friendly messages.

---

## 5. Summary Architecture Diagram

```mermaid
flowchart TD
  subgraph HostService
    direction TB
    PetService["PetService (host RPC)"]
    PetService --> PetRegistry["PetRegistry: pet manifests"]
    PetService --> PetStateMachine["PetStateMachine (animation state)"]
  end

  subgraph ClientSide
    direction LR
    PetDockEntry["PetDockEntry (global entry)"]
    PetDockEntry --> PetSprite["PetSprite (portal floating sprite)"]
    PetDockEntry --> PetRendererSwitch["PetRendererSwitch (runtime switch)"]
    PetRendererSwitch --> RendererSprite2d["sprite2d renderer"]
    PetRendererSwitch --> RendererFrames2d["frames2d renderer"]
    PetRendererSwitch --> RendererLive2d["live2d renderer"]
    PetSprite <--> GameplayHud["GameplayHud (optional gameplay UI)"]

    PetDockEntry --> PetStore["PetStoreInstance (snapshot + registry + feedback)"]

    PetStore -->|fetches| HostService.PetService
  end

  PetSprite --> UserInput["User Interaction: pet, feed, drag, rename, hide"]
  UserInput --> PetDockEntry

  classDef host fill:#f9f9f9,stroke:#aaa,stroke-width:1px
  classDef client fill:#efefef,stroke:#aaa,stroke-width:1px

  class HostService host
  class ClientSide client
```

---

## 6. Implementation Notes and Key Source Files

- **PetSprite component**: Core floating sprite with animation loop and interaction handlers. Found in `packages/dsh-pet/src/client/PetSprite.tsx` lines 1-143+.
- **PetDockEntry**: The global entry mounting the `PetSprite` and renderer switch, managing summon/hide states. Implementation at `packages/dsh-pet/src/client/PetDockEntry.tsx` lines 1-164.
- **Frames2d Renderer**: New v2 free-form frame-based playback renderer with Canvas bitmap buffering and image fallback. Source is `packages/dsh-pet/src/client/renderers/frames2d.ts`.
- **Renderer Switch**: Component choosing correct renderer by pet manifest field `renderer`. `packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx`
- **Live2d Renderer**: WebGL model renderer requiring external Cubism runtime, implemented under `packages/dsh-pet/src/client/renderers/live2d.ts` and dependant runtime surfaces.
- **Sprite2d Renderer**: The legacy spritesheet row-based animation renderer.
- **Locales**: Language dictionary for error and UI labels in `packages/dsh-pet/src/client/locales.ts`.
- **CSS and visual styling**: `packages/dsh-pet/src/client/pet.module.css` defines floating positioning, bubble styles, and animation keyframes.
- **Tests**: Comprehensive unit tests for the PetSprite and frames2d renderer ensure animation correctness and interaction hygiene.

---

## 7. Data Flow Summary

The host periodically pushes updated pet state snapshots representing the current animation phase. The pet client receives this state through the store, which updates the DockEntry. The DockEntry feeds this to the PetRendererSwitch and PetSprite components.

Within the active renderer, the animation track corresponding to the current phase is played, frames advance with timing, and the pet's visible animation progresses smoothly.

User interactions (clicks, drags, hovers) bubble up from the PetSprite to the DockEntry handlers that communicate intentions back to the host (e.g., feeding, renaming, hiding).

The modular gameplay HUD overlays interact bidirectionally with the renderer and DockEntry through a shared bus.

---

## 8. Renderer Selection Logic

- If the pet manifest has `"renderer": "frames2d"`, the frames2dRenderer plays tracks of independent frame URLs with gameplay override support and selectable skins.
- If `"renderer": "live2d"`, the Live2dVisualMount loads the WebGL model and motions.
- Default to `"sprite2d"` for legacy spritesheet-based rendering.

When an unavailable renderer is requested (e.g., Live2D without runtime installed), an error UI with localizable messages is shown.

---

## Summary Table: Renderer Features

| Renderer  | Manifest Version | Animation Model                   | Technology           | Notes                                                     |
|-----------|------------------|---------------------------------|----------------------|-----------------------------------------------------------|
| sprite2d  | v1 or fallback   | Fixed spritesheet grid, row-based tracks | CSS background position | Legacy, simple, minimal dependencies                       |
| frames2d  | v2               | Free-form sequence of frame URLs per track | Canvas + ImageBitmap or `<img>` | Supports skins, gameplay overrides, stamina watchdog       |
| live2d    | v2               | Live2D Cubism WebGL model rig    | Pixi.js + SDK runtime | Requires external runtime; complex model interactions      |

---

# Sources

- `packages/dsh-pet/src/client/PetSprite.tsx:1-143`  
- `packages/dsh-pet/src/client/PetDockEntry.tsx:1-164`  
- `packages/dsh-pet/src/client/renderers/frames2d.ts:1-148`  
- `packages/dsh-pet/src/client/renderers/frames2d.test.ts:1-155`  
- `packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx` (not fully listed)  
- `packages/dsh-pet/src/client/renderers/live2d.ts` (parts not fully listed)  
- `packages/dsh-pet/src/client/locales.ts:1-161`  
- `packages/dsh-pet/src/client/pet.module.css:1-281`  
- `packages/dsh-pet/README.md:1-62, 63-135`

---

This documentation equips developers with a detailed understanding of how the desktop pet client rendering functions internally, enabling maintenance, enhancement, and troubleshooting of pet animations and visual interactivity.

---

# Page: Pet Gameplay, Ledger & Settings

# Pet Gameplay, Ledger & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.md](.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.md](.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.md)
- [.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.zh.md](.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.zh.md)
- [packages/dsh-i18n/src/client/ru/pet.ts](packages/dsh-i18n/src/client/ru/pet.ts)
- [packages/dsh-i18n/src/client/ru/task-board.ts](packages/dsh-i18n/src/client/ru/task-board.ts)
- [packages/dsh-pet/src/client/PetDockEntry.test.tsx](packages/dsh-pet/src/client/PetDockEntry.test.tsx)
- [packages/dsh-pet/src/client/PetSettingsCard.tsx](packages/dsh-pet/src/client/PetSettingsCard.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.test.tsx](packages/dsh-pet/src/client/gameplay-hud.test.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.tsx](packages/dsh-pet/src/client/gameplay-hud.tsx)
- [packages/dsh-pet/src/client/index.ts](packages/dsh-pet/src/client/index.ts)
- [packages/dsh-pet/src/client/settings-section.module.css](packages/dsh-pet/src/client/settings-section.module.css)
- [packages/dsh-pet/src/gameplay.test.ts](packages/dsh-pet/src/gameplay.test.ts)
- [packages/dsh-pet/src/gameplay.ts](packages/dsh-pet/src/gameplay.ts)
- [packages/dsh-pet/src/ledger.test.ts](packages/dsh-pet/src/ledger.test.ts)
- [packages/dsh-pet/src/ledger.ts](packages/dsh-pet/src/ledger.ts)
- [packages/dsh-pet/src/persist.test.ts](packages/dsh-pet/src/persist.test.ts)
- [packages/dsh-pet/src/persist.ts](packages/dsh-pet/src/persist.ts)
- [packages/dsh-pet/tests/pet-diagnostics.spec.tsx](packages/dsh-pet/tests/pet-diagnostics.spec.tsx)
- [packages/dsh-pet/tests/pet-settings-dispose.spec.tsx](packages/dsh-pet/tests/pet-settings-dispose.spec.tsx)
- [packages/dsh-preset-center/src/client/PresetPanel.tsx](packages/dsh-preset-center/src/client/PresetPanel.tsx)
- [packages/dsh-preset-center/tests/preset-panel.spec.tsx](packages/dsh-preset-center/tests/preset-panel.spec.tsx)
- [packages/dsh-task-board/src/client/board/EditTaskModal.tsx](packages/dsh-task-board/src/client/board/EditTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskForm.tsx](packages/dsh-task-board/src/client/board/TaskForm.tsx)
- [packages/dsh-task-board/src/client/locales.ts](packages/dsh-task-board/src/client/locales.ts)
- [packages/dsh-task-board/tests/model-options.spec.ts](packages/dsh-task-board/tests/model-options.spec.ts)
- [packages/dsh-web-all/lib/client.js](packages/dsh-web-all/lib/client.js)
- [packages/dsh-web-all/lib/client.js.map](packages/dsh-web-all/lib/client.js.map)
- [scripts/lib-artifact-fingerprints.json](scripts/lib-artifact-fingerprints.json)

</details>



This page describes the "Pet Gameplay, Ledger & Settings" features of the Desktop Pet plugin within the dsh-web monorepo. It covers the pet affinity and treat economy ledger, the gameplay verbs and associated Heads-Up Display (HUD), persistence mechanisms for pet state and display configuration, and the settings cards that enable user customization. These features work together to implement the pet companion's interactive economy, animation state control, and user-configurable display and behavior.

---

## 1. Pet Affinity and Treat Ledger

The **PetLedger** class in `packages/dsh-pet/src/ledger.ts` manages the core pet economy, integrating affinity points (relationship metrics) from interactions and treats (a currency) with cooldown and deduplication logic. It is the authoritative source on the current persistence snapshot for pet data and tracks when the state is dirty for persistence.

### Responsibilities:
- Holds current pet persistence state (`PetPersist`), including affinity, treats, gameplay stats, names, skins, and display config.
- Manages per-session rewarded-turn bookkeeping to prevent duplicate rewards.
- Applies updates for display config, selected pet ID, pet names, skins, and gameplay state.
- Handles the treat economy: settling periodic income, granting treats, and consuming treats.
- Manages the remark picker that supplies randomized reaction text based on pet state and voice pack configurations.

### Key interfaces:
- `LedgerInteractionResult`: The result returned to clients from interaction calls, includes reaction text, delta points, and updated affinity snapshot.
- `LedgerConfig`: Optional parameters to override default affinity and treat configurations and provide remark pools.

### Important methods:
- `setDisplay()`: Updates pet display configuration.
- `setPetId()`: Changes the selected pet.
- `setGameplay()`: Updates gameplay stats per pet.
- `setPetName()`: Sets a pet's display name.
- `setPetSkin()`: Applies or clears a frames2d skin selection.
- `settleTreats()`: Runs periodic economic settling of treats, returns if state changed.
- `grantTreats()`: Adds treats into the stock, respecting the cap.
- `consumeTreat()`: Attempts to consume treats, returns success flag.
- `applyInteraction()`: Applies user interactions to affinity and marks dirty.
- `applyTurnReward()`: Applies per-turn reward affinites and marks dirty.

---

### PetLedger Lifecycle and Data Flow Diagram

```mermaid
flowchart TD
  PetPersist[PetPersist State (persist.ts)]
  PetLedger[PetLedger (ledger.ts)]
  AffinityModule[Affinity Logic (affinity.ts)]
  TreatsModule[Treat Logic (treats.ts)]
  RemarkPicker[RemarkPicker (remarks.ts)]
  Persistence[Persistence Layer (persist.ts)]

  PetLedger -->|Uses| AffinityModule
  PetLedger -->|Uses| TreatsModule
  PetLedger -->|Uses| RemarkPicker
  PetPersist -->|Held by| PetLedger
  PetLedger -->|Saves/Loads| Persistence

  subgraph ExternalEvents
    UserInteract[User Interactions]
    TurnReward[Turn Rewards]
    FeedTreats[Feed Treats]
  end

  UserInteract -->|applyInteraction| PetLedger
  TurnReward -->|applyTurnReward| PetLedger
  FeedTreats -->|consumeTreat| PetLedger
```

**Explanation:** The PetLedger encapsulates the entire pet economy snapshot and processes interactions and turn-based rewards. It integrates raw affinity and treat logic modules and maintains remark selection for reactions. Persistence of the pet state is managed separately in the persist module but orchestrated by the ledger via the dirty flag.

Sources: [`packages/dsh-pet/src/ledger.ts:1-187`]()

---

## 2. Pet Gameplay Verbs and HUD

The gameplay system governs pet animations, stat bars (hunger, mood, energy, affection), interactive touch zones, modes ('work' and 'sleep'), and a shop where the user can spend treats.

### Gameplay HUD Component

- The React component `GameplayHud` in `packages/dsh-pet/src/client/gameplay-hud.tsx` acts as the client half of the pet's `gameplay` manifest block.
- It manages:
  - Stat bars rendering and updates.
  - Reaction to user taps in defined pet zones (head, body, etc.).
  - Idle behaviors (idle director rolls).
  - Work and sleep state loops with timed ticks and probabilistic success.
  - Shop UI with purchasable items costing treats.
  - Floating toast text for prizes and error messages.
- It talks to the host via the injected `GameplayApi` to invoke verbs such as `touch`, `setMode`, `workTick`, and `buy`.
- Utilizes a `GameplayBus` for coordination of state like animation tracks and tap callbacks.
- Maintains internal timers and locks to prevent overlapping inputs and to schedule pet-mode cycles.

### GameplayApi Interface

This interface represents host-authoritative API calls also proxied by the client plugin.

```ts
interface GameplayApi {
  touch(zone?: string): Promise<PetGameplayVerbResult>;
  setMode(mode: 'work' | 'sleep' | null): Promise<PetGameplayVerbResult>;
  workTick(): Promise<PetGameplayVerbResult>;
  buy(item: string): Promise<PetGameplayVerbResult>;
  setSkin(skin: string | undefined): Promise<{ ok: boolean; error?: string }>;
}
```

### Usage flow

- User taps the pet or specific zones → `touch()` API is called → pet state updates, feedback text shows.
- User switches modes (`work`, `sleep`, `null`) → `setMode()` invoked → HUD updates modes and animations.
- Work mode triggers periodic `workTick()` calls → grants treats on success → HUD stat bars and floats update.
- Shop purchases call `buy()` verb → treats are consumed → pet stats are affected.
- Skin changes with `setSkin()` produce idle animation changes.

---

### Gameplay HUD Concept to Code Entity Mapping

```mermaid
graph TD
  UserInteractions["User taps / clicks / mode switches"]
  GameplayHud[GameplayHud Component]
  GameplayApi[GameplayApi (verb calls)]
  PetStore[PetStore (State Store)]
  PetBus[GameplayBus (Coordination Bus)]
  PetRenderer[Pet Renderer (frames2d/live2d)]

  UserInteractions --> GameplayHud
  GameplayHud --> GameplayApi
  GameplayApi --> PetStore
  GameplayHud --> PetBus
  PetBus --> PetRenderer
  PetStore --> GameplayHud
```

**Explanation:** The `GameplayHud` is the central React component responding to user inputs. It calls the async `GameplayApi` verbs, which update the single source-of-truth `PetStore`. The `GameplayBus` mediates animation track changes with the renderer layer, forming a closed loop keeping UI and visuals in sync.

Sources: [`packages/dsh-pet/src/client/gameplay-hud.tsx:1-155`](), [`packages/dsh-pet/src/client/gameplay-hud.test.tsx`]()

---

## 3. Persistence: Pet Display and Gameplay State

Persistence is handled in `packages/dsh-pet/src/persist.ts`. The persistence file `pet.json` is stored under the user's `$DSH_HOME` directory (defaulting to `~/.dsh`). It contains:

- The currently selected pet ID.
- Per-pet user-defined display names.
- Selected skins for pets.
- Affinity state.
- Treat ledger (small currency stock).
- Display configuration (visibility, size, position, bubble scale).
- Gameplay state keyed by pet ID (stats, currencies, current mode).

### Resilience and Validation

- Persistence reads tolerate corrupt JSON or missing files, reverting to defaults.
- Clamps numeric fields within defined bounds for display config (`size`, `right`, `bottom`, `bubbleScale`).
- Migrates legacy flat name fields into new per-pet names map.
- Writes are atomic via renaming a temporary file.
- Display config enforces safe bounds for UI layout and typography scaling.

### Display Config Details

```ts
interface PetDisplayConfig {
  visible: boolean;      // Master on/off switch
  size: number;         // Pet sprite cell height in pixels
  right: number;        // Distance from viewport right edge (px)
  bottom: number;       // Distance from viewport bottom edge (px)
  bubbleScale: number;  // Multiplier on bubble text size (typography scale)
}
```

Bubble typography is dynamically scaled to maintain legibility and balance relative to pet size, with defined minimum and maximum pixel sizes.

---

### Persistence Data Flow

```mermaid
flowchart TD
  PetPersistFile[pet.json file ($DSH_HOME/pet.json)]
  PersistenceModule[Persist Module (persist.ts)]
  PetLedger[PetLedger (ledger.ts)]
  PetClient[Pet Client React]
  
  PetPersistFile -->|loadPetPersist()| PersistenceModule
  PersistenceModule -->|returns PetPersist| PetLedger
  PetLedger -->|state updates| PersistenceModule
  PetClient -->|reads/writes| PetLedger
  PetLedger -->|dirty flag triggers| PersistenceModule
  PersistenceModule -->|savePetPersist()| PetPersistFile
```

**Explanation:** Persistence is the stable backing store for all pet data. The persist module reads and writes the JSON data atomically. The PetLedger holds the in-memory snapshot and marks when state changes require saving. The pet client reads from and modifies the ledger state during runtime.

Sources: [`packages/dsh-pet/src/persist.ts:1-187`](), [`packages/dsh-pet/src/persist.test.ts:1-187`]()

---

## 4. Pet Settings Cards

The pet settings card UI appears as a first-level settings section bound to the `pet` namespace (registered by the host plugin). It allows users to:

- Enable or disable the pet plugin.
- Toggle pet visibility.
- Adjust pet scale and screen position (right and bottom in pixels).
- Adjust bubble typography scaling.
- Select the active pet from the catalog retrieved from `/api/pet/pets`.
- Enable or disable status decorations.

### PetSettingsCard Components and Controller

Located in `packages/dsh-pet/src/client/PetSettingsCard.tsx`.

- Implements fields with `CardForm` utilities including number fields, boolean toggles, and choice fields.
- Dynamically loads the pet registry to populate the pet choices dropdown.
- Fetches diagnostics (migration warnings and invalid entries) from `/api/pet/diagnostics`.
- The `PetSettingsCardController` bridges the settings scope with the card form and manages loading and retries.

### Settings Field Schema

```ts
interface PetSettings {
  enabled?: boolean;
  visible?: boolean;
  size?: number;
  right?: number;
  bottom?: number;
  bubbleScale?: number;
  petId?: string;
  decorationEnabled?: boolean;
}
```

### Card State Includes

- Current values for each setting field.
- Pet list choices and display names.
- Diagnostics messages.

---

### Settings Card Architecture Diagram

```mermaid
graph TD
  User[User UI]
  PetSettingsCardUI[PetSettingsCard Component]
  CardForm[CardForm Helper]
  SettingsScope[SettingsScope ('pet' namespace)]
  HostEndpoints[/api/pet/pets & /api/pet/diagnostics/]

  User --> PetSettingsCardUI
  PetSettingsCardUI --> CardForm
  CardForm --> SettingsScope
  PetSettingsCardUI --> HostEndpoints
  HostEndpoints --> PetSettingsCardUI
```

**Explanation:** The settings card is a React form bound to the settings persistence layer via a `SettingsScope`. It loads choices and diagnostics from host endpoints on demand. User input dynamically updates the settings scope which the host propagates to the pet client and other plugin facets.

Sources: [`packages/dsh-pet/src/client/PetSettingsCard.tsx:1-173`]()

---

## Summary

The "Pet Gameplay, Ledger & Settings" subsystem integrates the following:

- **Affinity & Treat Ledger:** Core economic state and bookkeeping to handle pet interactions, cooldowns, and rewards.
- **Gameplay HUD:** React UI overlay managing pet animations, interaction, modes, and shop interface, backed by host verbs.
- **Persistence:** Robust JSON file storage of pet state, display config, skins, names, and gameplay stats, with migration support.
- **Settings Card:** User-facing configuration panel for enabling/disabling the pet, positioning, scaling, and choosing active pets with diagnostics.

This module forms the interactive and configurable heart of the DSH Desktop Pet, tightly coupling client UI with host-validated state and economic logic to deliver the rich pet companion experience.

---

# References

- `packages/dsh-pet/src/ledger.ts:1-187` (PetLedger economy logic)
- `packages/dsh-pet/src/client/gameplay-hud.tsx:1-155` (Gameplay HUD and verb API)
- `packages/dsh-pet/src/persist.ts:1-187` (Persistence of pet data)
- `packages/dsh-pet/src/client/PetSettingsCard.tsx:1-173` (Settings card UI and controller)

---

# Page: SSH Plugin

# 4.4 SSH Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-31-open-issues-batch-resolution.md](.agents/notes/implemented/bug-fix/2026-08-31-open-issues-batch-resolution.md)
- [.agents/notes/implemented/bug-fix/2026-08-31-open-issues-batch-resolution.zh.md](.agents/notes/implemented/bug-fix/2026-08-31-open-issues-batch-resolution.zh.md)
- [.agents/notes/implemented/simplification/2026-09-02-panel-mount-core-extraction.md](.agents/notes/implemented/simplification/2026-09-02-panel-mount-core-extraction.md)
- [.agents/notes/implemented/simplification/2026-09-02-panel-mount-core-extraction.zh.md](.agents/notes/implemented/simplification/2026-09-02-panel-mount-core-extraction.zh.md)
- [packages/dsh-ssh/README.i18n.yaml](packages/dsh-ssh/README.i18n.yaml)
- [packages/dsh-ssh/README.md](packages/dsh-ssh/README.md)
- [packages/dsh-ssh/README.zh.md](packages/dsh-ssh/README.zh.md)
- [packages/dsh-ssh/src/client/api.ts](packages/dsh-ssh/src/client/api.ts)
- [packages/dsh-ssh/src/client/index.ts](packages/dsh-ssh/src/client/index.ts)
- [packages/dsh-ssh/src/client/locales.ts](packages/dsh-ssh/src/client/locales.ts)
- [packages/dsh-ssh/src/client/mount.tsx](packages/dsh-ssh/src/client/mount.tsx)
- [packages/dsh-ssh/src/client/panel-mount-core.ts](packages/dsh-ssh/src/client/panel-mount-core.ts)
- [packages/dsh-ssh/src/client/panel/HostFormDialog.tsx](packages/dsh-ssh/src/client/panel/HostFormDialog.tsx)
- [packages/dsh-ssh/src/client/panel/HostsTab.tsx](packages/dsh-ssh/src/client/panel/HostsTab.tsx)
- [packages/dsh-ssh/src/client/panel/SshPanel.tsx](packages/dsh-ssh/src/client/panel/SshPanel.tsx)
- [packages/dsh-ssh/src/client/panel/TerminalTab.tsx](packages/dsh-ssh/src/client/panel/TerminalTab.tsx)
- [packages/dsh-ssh/src/client/panel/TunnelsTab.tsx](packages/dsh-ssh/src/client/panel/TunnelsTab.tsx)
- [packages/dsh-ssh/src/client/panel/helpers.ts](packages/dsh-ssh/src/client/panel/helpers.ts)
- [packages/dsh-ssh/src/client/panel/panel.module.css](packages/dsh-ssh/src/client/panel/panel.module.css)
- [packages/dsh-ssh/src/engine.ts](packages/dsh-ssh/src/engine.ts)
- [packages/dsh-ssh/src/engine/connection-pool.ts](packages/dsh-ssh/src/engine/connection-pool.ts)
- [packages/dsh-ssh/src/engine/pty.ts](packages/dsh-ssh/src/engine/pty.ts)
- [packages/dsh-ssh/src/engine/sftp.ts](packages/dsh-ssh/src/engine/sftp.ts)
- [packages/dsh-ssh/src/engine/tunnel.ts](packages/dsh-ssh/src/engine/tunnel.ts)
- [packages/dsh-ssh/src/index.ts](packages/dsh-ssh/src/index.ts)
- [packages/dsh-ssh/src/protocol.ts](packages/dsh-ssh/src/protocol.ts)
- [packages/dsh-ssh/src/routes.ts](packages/dsh-ssh/src/routes.ts)
- [packages/dsh-ssh/src/store.ts](packages/dsh-ssh/src/store.ts)
- [packages/dsh-ssh/src/tools.ts](packages/dsh-ssh/src/tools.ts)
- [packages/dsh-ssh/tests/center-column-css.test.ts](packages/dsh-ssh/tests/center-column-css.test.ts)
- [packages/dsh-ssh/tests/connection-pool.test.ts](packages/dsh-ssh/tests/connection-pool.test.ts)
- [packages/dsh-ssh/tests/engine-modules.test.ts](packages/dsh-ssh/tests/engine-modules.test.ts)
- [packages/dsh-ssh/tests/engine.test.ts](packages/dsh-ssh/tests/engine.test.ts)
- [packages/dsh-ssh/tests/helpers/ssh-server.ts](packages/dsh-ssh/tests/helpers/ssh-server.ts)
- [packages/dsh-ssh/tests/panel-hosts.test.tsx](packages/dsh-ssh/tests/panel-hosts.test.tsx)
- [packages/dsh-ssh/tests/panel-shell.test.tsx](packages/dsh-ssh/tests/panel-shell.test.tsx)
- [packages/dsh-ssh/tests/panel-terminal-font.test.tsx](packages/dsh-ssh/tests/panel-terminal-font.test.tsx)
- [packages/dsh-ssh/tests/panel-terminal.test.tsx](packages/dsh-ssh/tests/panel-terminal.test.tsx)
- [packages/dsh-ssh/tests/panel-tunnels.test.tsx](packages/dsh-ssh/tests/panel-tunnels.test.tsx)
- [packages/dsh-ssh/tests/routes.test.ts](packages/dsh-ssh/tests/routes.test.ts)
- [packages/dsh-ssh/tests/sidebar-entry-layout.spec.ts](packages/dsh-ssh/tests/sidebar-entry-layout.spec.ts)
- [packages/dsh-ssh/tests/store.test.ts](packages/dsh-ssh/tests/store.test.ts)
- [packages/dsh-ssh/tests/terminal-font.test.ts](packages/dsh-ssh/tests/terminal-font.test.ts)
- [packages/dsh-ssh/tests/tools.test.ts](packages/dsh-ssh/tests/tools.test.ts)
- [packages/dsh-task-board/src/client/board-mount.tsx](packages/dsh-task-board/src/client/board-mount.tsx)
- [packages/dsh-task-board/src/client/panel-mount-core.ts](packages/dsh-task-board/src/client/panel-mount-core.ts)
- [packages/dsh-task-board/tests/board-view.spec.tsx](packages/dsh-task-board/tests/board-view.spec.tsx)
- [packages/dsh-task-board/tests/center-column-css.spec.ts](packages/dsh-task-board/tests/center-column-css.spec.ts)
- [packages/dsh-task-board/tests/sidebar-entry-layout.spec.ts](packages/dsh-task-board/tests/sidebar-entry-layout.spec.ts)
- [shared/client/panel-mount-core.ts](shared/client/panel-mount-core.ts)

</details>



This plugin provides a comprehensive SSH integration for DSH, including a persistent connection pool, PTY terminal, SFTP file transfer, tunnels (local port forwarding), SSH hosts management, CLI cluster execution, and a dedicated panel UI in the web client. It uses the official `ssh2` NPM package and no DSH source changes, delivering a seamless remote SSH operations experience in DSH.

---

## Purpose and Scope

The SSH Plugin enables remote server operations securely and efficiently from within the DSH Web UI and Agent. Its core capabilities include:

- Persistent **SSH connection pool** with multi-hop jump support (ProxyJump, ProxyCommand).
- **PTY terminal** via WebSocket upgrade, enabling an interactive terminal experience in-browser.
- **SFTP support** for uploading, downloading, and browsing remote files.
- **Local port forwarding tunnels** to access remote services securely.
- A **hosts store** with CRUD and import capabilities from OpenSSH config.
- REST API routes for all operations guarded by loopback-only trust fences.
- Rich **panel UI** tabs: Hosts, Terminal, Transfer, Tunnels, and Cluster command execution.
- Agent tools that unify the CLI and GUI SSH experience.
- Configuration persistence, theming, and fine-grained control.

This section explains components, data flow, key functions/classes, and interaction among major modules.

---

## Architecture Overview

The SSH plugin is split into two halves:

- **Host half (`packages/dsh-ssh/src/index.ts` etc.)**: Provides the backend runtime, connection pool (engine), routes and APIs, persistent host store, and agent tools.
- **Client half (`packages/dsh-ssh/src/client/`...)**: Implements the React panel UI, terminal frontend, file transfer UI, tunnels view, and hosts management interface.

### Core Modules and Roles

| Module / Class             | Role / Responsibility                                            |
| ------------------------- | --------------------------------------------------------------- |
| `SshEngine` (`engine.ts`) | Central SSH runtime managing persistent ssh2 clients, exec, PTY sessions, SFTP, tunnels, cluster execution, connection lifecycle etc. |
| `HostStore` (`store.ts`)  | Local persistent JSON-backed store for SSH host configurations, import from `~/.ssh/config` parser, validation, atomic writes. |
| `makeRoutes` (`routes.ts`)  | Express-style HTTP API route registrations for RESTful API and WebSocket PTY terminal upgrades. |
| `connection-pool.ts`       | Implements persistent pooled SSH client connections with automatic idle cleanup, retries, and multi-hop connection build. |
| `engine/pty.ts`            | PTY terminal management over ssh2 Shell streams, sending events bi-directionally. |
| `engine/sftp.ts`           | SFTP operations (upload/download/listing) with concurrency control and progress reporting. |
| `engine/tunnel.ts`         | Manages local port forwarding tunnels (start/stop, list active). |
| `tools.ts`                 | Defines Agent tools bridging SSH CLI commands and GUI capabilities. |
| Client components (`client/panel/`...) | React components for panel tabs: HostsTab, TerminalTab, TransferTab, TunnelsTab, ClusterTab, and sub-components like HostFormDialog. |
| `mount.tsx`                | Mounts the client React app panel, synchronizes with host state and settings. |
| `panel.module.css`         | Scoped CSS for SSH panel UI styling, adapted to DSH skins and themes. |

---

## Data Flow and Lifecycle

### 1. Configuration and Host Store

- Users create, update, delete SSH hosts via the panel UI, sending JSON payloads to `/api/dsh-ssh/hosts` HTTP API.
- The `HostStore` manages the JSON file at standard path `$DSH_HOME/dsh-ssh.json` (typically `~/.dsh/dsh-ssh.json`), ensuring atomic writes, validation, and secret protection.
- Hosts can be imported one-shot from a user's `~/.ssh/config` with parsing and skipping invalid blocks.
- Host entries support multiple authentication methods: password, private key with passphrase, or ssh-agent (OpenSSH or Pageant).
- ProxyJump (multi-hop jump hosts) and ProxyCommand (custom bastion commands) are supported with constraints (cannot combine both on one host).

### 2. Connection Pool and SSH Engine

- `SshEngine` runs inside the Host process, maintaining a map of pooled persistent SSH connections keyed by alias.
- `connection-pool.ts` handles the acquire-dispose lifecycle:
  - When a connection is requested, if an idle connection is available and healthy, it returns it.
  - If no connection exists, it opens new ssh2 `Client` using configured credentials.
  - Idle connections over 30 min (configurable) are swept and closed.
  - Connections are pinned if used by tunnels.
- Multi-hop SSH connections are established by chaining `forwardOut` streams through jump hosts or running ProxyCommand commands as custom transports.
- Automatic reconnect on disconnect is attempted with a retry limit.
- Commands (`exec`) are run over pooled connections with output separation for stdout/stderr, with output byte length caps and timeouts.
- Cluster mode runs commands concurrently across matched hosts, honoring concurrency limits.

### 3. PTY Terminal Sessions

- The terminal tab establishes a WebSocket connection to `/api/dsh-ssh/terminal` endpoint with an upgrade handler.
- The backend creates a `ShellSession` over an ssh2 Shell channel attached to the pooled ssh client.
- Interactive sessions handle keyboard-interactive 2FA prompts by forwarding to the frontend.
- Full duplex input/output streams tied to xterm.js frontend, with backpressure and pause/resume semantics.

### 4. SFTP File Transfers

- File uploads use a multi-part NDJSON progress streaming body, staged to a temporary directory for integrity and security.
- Downloads are streamed back with progress and served with appropriate content headers.
- Remote directory browsing supports recursive navigation.
- SFTP concurrency and queuing are managed by the engine.

### 5. Local Port Forwarding Tunnels

- Tunnels are represented by pinned (non-idle-closable) pooled connections.
- Users can create new tunnels specifying remote and local ports; the listener always binds to 127.0.0.1 for security.
- Tunnel states can be listed and stopped individually or all at once.
- Tunnel lifecycle is managed by the engine and exposed via routes.

### 6. Host HTTP Routes and Authentication Enforcement

- All API routes under `/api/dsh-ssh/` are guarded to accept loopback-only requests and prevent LAN exposure.
- CRUD routes for hosts, upload/download, exec, terminal upgrade, tunnels, cluster executed commands.
- JSON error handling, method checks, and concurrency considerations.
- Routes incorporate backend `HostStore` and `SshEngine` references.

### 7. Plugin Initialization & Tools

- The Host plugin exports `apply` function which:
  - Constructs `HostStore` and `SshEngine` instances.
  - Registers API routes + WebSocket terminal upgrade.
  - Registers Agent CLI tools sharing the host store.
  - Declares a system-prompt announcement optionally.
  - Observes the plugin config settings live.
- The client plugin mounts the React panel UI, synchronizing current hosts, cluster, terminal connections, and tunnel listings with reactive hooks.

---

## Important Classes and Functions

### `SshEngine` (Engine Core)

- Manages `pool: Map<string, PoolRecord>` of active SSH connections.
- Provides methods:
  - `exec(alias, command, timeout): Promise<ExecResult>`: Run a command with timeout, capturing stdout, stderr, exit code.
  - `openShell(alias, size, onKeyboardInteractive): Promise<ShellSession>`: Creates a PTY session for terminal.
  - `upload(alias, localPath, remotePath, progress): Promise` / `download(...)`: File transfer ops.
  - `list()`: List host summaries.
  - `dropAlias(alias)`: Close connection and remove from pool.
  - `startTunnel(...)` / `stopTunnel(localPort)`: Manage port forwards.
- Implements connection reuse, reconnect logic, and multi-hop channel build.

### `HostStore`

- Stores hosts in `$DSH_HOME/dsh-ssh.json`.
- Methods:
  - `list()`: Load hosts array.
  - `find(alias)`: Find by alias.
  - `create(payload)`: Add new host, validate unique alias.
  - `update(alias, patch)`: Patch fields, revalidate.
  - `delete(alias)`: Remove host.
  - `importConfig(filePath)`: Parse OpenSSH config blocks and create hosts, reporting skipped blocks.

### Routes (`makeRoutes`)

- Implements HTTP REST handlers for `/api/dsh-ssh/hosts` and other endpoints.
- Implements WebSocket Terminal upgrade on `/api/dsh-ssh/terminal`.
- Handles upload staging in temp directories.
- Enforces loopback-only requests with `isLoopbackRequest()` guard.
- Route methods delegate to `SshEngine` for behavior.

---

## SSH Panel UI

The React-based SSH panel offers a comprehensive tabbed interface accessed from the sidebar:

- **Hosts Tab**: Manage, add, edit, delete hosts. Supports grouping by environment/tags, searching, and connection test.
- **Terminal Tab**: Select host and open a real-time xterm.js terminal connected via WebSocket PTY.
- **Transfer Tab**: Upload/download files with progress. Remote directory browser.
- **Tunnels Tab**: List active local port forwards. Create and stop tunnels.
- **Cluster Tab**: Run commands concurrently on multiple hosts filtered by alias/environment/tags.

The panel remembers form drafts, terminal sessions, and selected tab state on close/open cycles.

### CSS and Styling

- Scoped via `[data-dsh-ssh-view]` attribute for isolation.
- Responsive layouts with flexbox.
- Dynamic color tokens follow active DSH skin/theme.
- Sidebar entry toggles visible panel in center column without collision with other plugins.
- Controls, tab bars, search inputs, tables styled for clarity.

---

## Major Mermaid Diagrams

### Diagram 1: Natural Language to Main Code Entities Overview

```mermaid
graph TB
  A["User Web Client"] -->|HTTP / WebSocket| B["Host Plugin"]
  B --> C["SshEngine (engine.ts)"]
  B --> D["HostStore (store.ts)"]
  B --> E["Routes (routes.ts)"]
  B --> F["Agent Tools (tools.ts)"]
  C --> G["Connection Pool (connection-pool.ts)"]
  C --> H["PTY Terminal (pty.ts)"]
  C --> I["SFTP (sftp.ts)"]
  C --> J["Tunnel manager (tunnel.ts)"]
  E -->|Handles API requests| D
  E -->|Delegates ops| C
  F -->|Access HostStore| D
  F -->|Access Engine| C
  subgraph Client UI
    K["React Panel UI (client/panel/)"]
    K -->|Fetch API / WS| E
  end
```

### Diagram 2: Connection Pool Workflow for Multi-hop ProxyJump

```mermaid
sequenceDiagram
  participant Engine as SshEngine
  participant Pool as ConnectionPool
  participant Client as ssh2.Client
  participant JumpHost1 as Jump Host #1
  participant TargetHost as Target Host
  Engine->>Pool: acquireConnection(alias)
  Pool->>Client: connect or reuse client
  alt ProxyJump chain present
    loop For each hop in proxyJump[]
      Client->>JumpHost: forwardOut()
      Note right of Client: Open SSH tunnel over previous hop
      Client->>NextHopClient: connect via forwarded socket
    end
    NextHopClient->>TargetHost: connect final jump
  end
  Engine->>Client: return pooled client
```

---

## Implementation Notes and Details

### Connection Pool (connection-pool.ts)

- Persistent SSH clients are stored as `PoolRecord` (client, hops for ProxyJump, idleAt, pinned status).
- Connections idle for over 30 minutes default timeout are closed on sweeps.
- `buildConnectConfig()` builds the ssh2 `ConnectConfig` object, resolving agent paths, keys, password, or openssh agent.
- `connectClient(config, onKeyboardInteractive)` creates a promisified ssh2 client connection with event handling for ready, error, and keyboard-interactive auth fallback.
- Multi-hop jump support uses either ProxyJump (jump host chain) or ProxyCommand:
  - ProxyJump chains open multiple chained forwardOut streams.
  - ProxyCommand runs a local shell command as an ssh2 transport stream.
- Failsafe and retry logic guard connection stability.

### PTY terminal (engine/pty.ts)

- The PTY session is a wrapper around ssh2 `client.shell()` channel.
- Handles data events, resize requests, and close events from both ends.
- Supports keyboard-interactive 2FA by bridge callback forwarding.

### SFTP (engine/sftp.ts)

- Offers `upload()` and `download()` functions handling recursive directory walking.
- Manages concurrency and queues using semaphores.
- File transfer progress is reported via event callbacks.
- Remote directory listing supports viewing file attributes and navigation.

### Tunneling (engine/tunnel.ts)

- Local port forward creates a listener on 127.0.0.1 at (auto-)assigned port.
- Forwards all connections to configured remote host and port over SSH.
- Manages tunnel lifecycle, ensuring pinned connection pool records are not swept.

### Routes (routes.ts)

- Exposes an exact route handler at `/api/dsh-ssh/hosts` for host CRUD operations.
- `/api/dsh-ssh/import-ssh-config` for one-shot OpenSSH config import.
- `/api/dsh-ssh/exec` for command execution.
- `/api/dsh-ssh/upload`, `/api/dsh-ssh/download` for file transfers.
- `/api/dsh-ssh/terminal` upgrade to WebSocket for PTY terminal.
- `/api/dsh-ssh/tunnels` for tunnel management.
- Implements guard functions enforcing requests originate from loopback only.
- Uses JSON reading/writing utilities and temporary staging to safely handle uploads.

### React Client Components

- `SshPanel.tsx` wraps the tab layout and state.
- Tabs like `HostsTab.tsx` render host lists with add/edit dialogs.
- `TerminalTab.tsx` wraps xterm.js, managing WebSocket sessions and keyboard interaction UI.
- `TransferTab.tsx` handles file upload/download logic and remote directory navigation.
- `TunnelsTab.tsx` lists live tunnels, supports creating/stopping.
- `ClusterTab.tsx` supports running commands on filtered host groups concurrently.
- All components use localization strings and well-defined CSS scoped in `panel.module.css`.

---

## Plugin Mount and Configuration

- Host half's main entry `apply(ctx, config)` creates `HostStore` and `SshEngine` instances.
- Registers API routes and WebSocket upgrade.
- Registers Agent tools (`ssh_list`, `ssh_exec`, etc.).
- Optionally registers system prompt section announcing plugin presence.
- Configuration controls enablement, announcement toggle, and terminal font family (supports Nerd Fonts).
- Dynamically reloads and effect-disposes resources on config or context changes.

---

## Security Considerations

- All API routes guarded as **loopback-only with same-origin checks** to prevent exposure beyond localhost.
- Passwords and key passphrases stored in plaintext but protected by 0600 file permissions.
- SSH Agent authentication stores only agent socket paths, never private keys.
- Tunnels listen only on 127.0.0.1.
- Editing critical connection fields immediately drops and closes pooled connections and tunnels.
- ProxyCommand is a shell command executed with host process privileges and can be only configured by users in the GUI.
- Agent file transfer tools access only local-to-remote transfers on the host machine, preventing remote file access leaks.

---

## Summary Table of Main Files

| File Path                              | Description                                          |
| ------------------------------------ | -------------------------------------------------- |
| `src/index.ts`                       | Host plugin main entry, mounts engine, routes, tools |
| `src/engine.ts`                      | Core SSH engine managing pool, exec, shells, etc.  |
| `src/engine/connection-pool.ts`     | Connection pooling and multi-hop SSH connection logic |
| `src/engine/pty.ts`                  | PTY terminal control over ssh2 shell channel        |
| `src/engine/sftp.ts`                 | File transfer via SFTP with concurrency and progress |
| `src/engine/tunnel.ts`               | Local port forwarding tunnel manager                 |
| `src/routes.ts`                      | HTTP REST routes and terminal WS upgrade handler    |
| `src/store.ts`                      | Host config store JSON persistence and import       |
| `src/tools.ts`                      | Agent CLI tools exposing SSH operations              |
| `src/client/panel/*.tsx`            | React panel UI components and tabs                   |
| `src/client/panel/panel.module.css` | CSS scoping for panel UI style                        |

---

## References

- Connection pool lifecycle and SSH client handling: [packages/dsh-ssh/src/engine/connection-pool.ts:1-169]()
- HTTP routes and terminal upgrade handler: [packages/dsh-ssh/src/routes.ts:1-166]()
- Plugin host entry and lifecycle mount (apply): [packages/dsh-ssh/src/index.ts:1-167]()
- Host configuration store management: [packages/dsh-ssh/src/store.ts:1-159]()
- Panel UI styles: [packages/dsh-ssh/src/client/panel/panel.module.css:1-261]()
- README for detailed plugin capabilities and security notes: [packages/dsh-ssh/README.md:1-79]()

---

# End of Section 4.4 SSH Plugin

---

# Page: Git Graph

# Git Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-git-graph/README.i18n.yaml](packages/dsh-git-graph/README.i18n.yaml)
- [packages/dsh-git-graph/README.md](packages/dsh-git-graph/README.md)
- [packages/dsh-git-graph/README.zh.md](packages/dsh-git-graph/README.zh.md)
- [packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md](packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md)
- [packages/dsh-git-graph/src/client/chips/BranchChip.tsx](packages/dsh-git-graph/src/client/chips/BranchChip.tsx)
- [packages/dsh-git-graph/src/client/chips/BranchPopover.tsx](packages/dsh-git-graph/src/client/chips/BranchPopover.tsx)
- [packages/dsh-git-graph/src/client/chips/Chip.tsx](packages/dsh-git-graph/src/client/chips/Chip.tsx)
- [packages/dsh-git-graph/src/client/chips/context.module.css](packages/dsh-git-graph/src/client/chips/context.module.css)
- [packages/dsh-git-graph/src/client/graph/GraphDialog.tsx](packages/dsh-git-graph/src/client/graph/GraphDialog.tsx)
- [packages/dsh-git-graph/src/client/index.ts](packages/dsh-git-graph/src/client/index.ts)
- [packages/dsh-git-graph/src/host/git-runner.ts](packages/dsh-git-graph/src/host/git-runner.ts)
- [packages/dsh-git-graph/src/host/git-service.ts](packages/dsh-git-graph/src/host/git-service.ts)
- [packages/dsh-git-graph/src/host/routes.ts](packages/dsh-git-graph/src/host/routes.ts)
- [packages/dsh-git-graph/tests/client-apply.spec.tsx](packages/dsh-git-graph/tests/client-apply.spec.tsx)
- [packages/dsh-git-graph/tests/client.spec.tsx](packages/dsh-git-graph/tests/client.spec.tsx)
- [packages/dsh-git-graph/tests/git-service.spec.ts](packages/dsh-git-graph/tests/git-service.spec.ts)
- [packages/dsh-git-graph/tests/notice-contrast.spec.ts](packages/dsh-git-graph/tests/notice-contrast.spec.ts)
- [packages/dsh-git-graph/tests/routes.spec.ts](packages/dsh-git-graph/tests/routes.spec.ts)
- [packages/dsh-remote-web-ui/src/gate.ts](packages/dsh-remote-web-ui/src/gate.ts)
- [shared/host/git-runner.ts](shared/host/git-runner.ts)
- [shared/tests/git-runner.spec.ts](shared/tests/git-runner.spec.ts)

</details>



This page documents the **Git Graph** plugin of the dsh-web ecosystem, which implements git branch selection, git repository status, and a commit graph UI integrated into the DeepSeek Harness (DSH) Web GUI. It describes the architecture of the host service, client components including branch chips and dialogs, the route layer for JSON operations and event streaming, and a key architectural decision record (ADR) about the plugin boundary. The plugin forms a leaf node in the dsh-web feature plugins, providing isolation and composability for git-related UI and host operations.

---

## Purpose and Scope

The **Git Graph** plugin serves as the host-authoritative git workspace service and client UI for branch selection and graph visualization inside dsh-web. It applies only to **blank sessions** — no branch UI appears for active sessions. The UI runs in the browser React client, while core git operations execute in the host process subprocess runner with strict workspace gating and access control.

- The branch selector UI chip mounts in the shell's input selector context hole (`conversation.input.selector.context`).
- If the shell does not declare this hole (removed in SDK rc.6), it falls back to mounting in `conversation.input.dock` for blank-session "hero" phase.
- The branch chip renders a searchable popover with existing branches, switching, creation, worktree management, and launch of the Git graph dialog.
- The Git graph dialog visualizes a topo-ordered commit list with lanes, refs, and paging.
- The host exposes a restricted `/git/*` REST JSON API plus an SSE `/git/events` event stream for branch changes.
- Workspace membership gating, workspace path canonicalization, and client trust fences protect the git service boundary.
- Worktree isolation supports starting/managing linked git worktrees as separate blank sessions.
- The plugin boundary and integration was designed and documented in [ADR-001-plugin-boundary.md].

---

## 1. Host Git Service and Routes

The host half of the plugin provides the core git workspace service, running git commands scoped to registered workspace roots. It protects the service by gating every git command request against a canonical registered workspace path.

### Key Files

- `src/host/git-service.ts`: Implements git workspace-scoped operations with guards, running `git switch`, `git status`, `git branch`, `git log`, worktree commands, etc., via a subprocess runner seam.
- `src/host/routes.ts`: Registers `/git/*` JSON REST API routes and the Server-Sent Events (SSE) `/git/events` stream for branch changes, enforcing client trust fences and workspace path canonicalization.

### Implementation Highlights

- **Workspace Gate:** Validates requested paths to belong to registered workspaces, preventing arbitrary git execution. Returns a typed `WorkspaceVerdict` object.
- **GitService Class:** Provides async methods for status, branches, switchBranch, createBranch, graph, worktrees, createWorktreeSession, and removeWorktree. It caches status requests per workspace path to reuse ongoing queries.
- **Subprocess Runner:** Uses `ctx.subprocess` service to run git commands, with platform-specific arg adjustments (e.g., `git.exe` on Windows).
- **Routes Layer:** Wraps all JSON responses in a stable envelope `{ok:true,value}` or `{ok:false,error}` with standard error codes. Aborts hung git requests after 15s.
- **SSE Event Stream:** Clients subscribe to `/git/events` for external branch/state changes. The backend maintains subscribers and polls git state every 30 seconds (long interval to limit resource usage).

### Data Flow Diagram: Host Git Service and Routes

```mermaid
flowchart TD
  A[Client / Browser React] -->|HTTP JSON Requests| B[/git/* Routes Handler]
  B -->|Workspace Path Gating| C[GitService Instance]
  C -->|Runs Git Commands| D[Subprocess Git Runner]
  D -->|Git Output| C
  B -->|Sends JSON Response| A
  B <-->|SSE /git/events Stream| A
  subgraph Host
    B
    C
    D
  end
```

Sources: `src/host/git-service.ts:1-159`(), `src/host/routes.ts:1-159`()

---

## 2. Client Components: Branch Chips and Graph Dialog

The browser half supplies UI components rendered into a shell slot, interacting with the host git service asynchronously via JSON routes. React components remain pure props-based and stateless except where local UI state is necessary.

### 2.1. Branch Chip

The `BranchChip` component shows the current git branch and allows users to open the branch selection popover. It mounts either in:

- `conversation.input.selector.context` (primary context hole adjacent to the workspace selector).
- Falls back to `conversation.input.dock` for blank sessions if the selector context is missing.

The chip only appears in **blank sessions**, not active sessions. In the fallback dock, the chip moves into the hero chip row aligned with agent preset chips.

#### Features

- Shows current branch name with a styled pill chip.
- Clicking opens a searchable `BranchPopover` with local branch list and status badges.
- Supports switching branches with guarded user-friendly errors.
- Allows creating new branches via a modal dialog.
- Launches the `GraphDialog` for commit graph visualization.
- Worktree creation and management dialogs for isolated session worktrees.
- Tracks the theme state (e.g., stock light vs skinning) to render chip styles.
- Uses portals for chip rendering to hero row in dock fallback.

#### Key Files

- `src/client/chips/BranchChip.tsx`: Main chip component implementing state, effects, placement, and event handlers.
- `src/client/chips/context.module.css`: CSS styles for chips, popover, dialogs with theme tokens and responsive behavior.

### 2.2. Branch Popover

The `BranchPopover` shows the searchable list of branches, indicates the current one with a checkmark, enables switching, and shows error/success feedback on switch attempts.

- Supports filtering branches by name in the search box.
- Indicates the number of dirty files in repository.
- Drop-down opens above or below the chip depending on placement.
- Has footer actions for "Create and check out new branch…", and "Git Graph".
- Opens dialogs/modal for new branch, worktree creation, worktree management.

### 2.3. Graph Dialog

The `GraphDialog` presents a read-only commit graph view:

- Displays commits in topo order with lane topology.
- Each commit rendered with glyphs (nodes, merges, edges) for branching structure.
- Shows commit subject, refs, relative timestamps (e.g., "5 minutes ago").
- Supports paging via "load more" button, initially fetching 200 commits then 100 more.
- Has accessible dialog header with close button.
- Uses monospace symbols for visual lanes.
- Localizes text using the plugin dictionary.

#### Key Files

- `src/client/graph/GraphDialog.tsx`: React dialog implementing commit graph rendering.
- `src/client/chips/BranchPopover.tsx`: Branch popover component with branch switching logic.
- `src/client/chips/BranchChip.tsx`: Composes popover and dialogs with inject verbs.

### Data Flow Diagram: Git Graph Client Components and Host API

```mermaid
graph LR
  Client[React Client UI] -->|BranchChip mounts| BranchChip["BranchChip (src/client/chips/BranchChip.tsx)"]
  BranchChip -->|Calls verbs| GitGraphInjected["GitGraphInjected Interface"]
  GitGraphInjected -->|Invoke host routes| HostGitRoutes["Host /git/* JSON Routes (src/host/routes.ts)"]
  HostGitRoutes --> HostGitService["GitService (src/host/git-service.ts)"]
  BranchChip --> BranchPopover["BranchPopover (src/client/chips/BranchPopover.tsx)"]
  BranchPopover -->|Switch branch, create branch, open graph| GitGraphInjected
  BranchChip -.-> GraphDialog["GraphDialog (src/client/graph/GraphDialog.tsx)"]
  GraphDialog -->|Fetch graph data| GitGraphInjected
```

Sources: `src/client/index.ts:1-139`(), `src/client/chips/BranchChip.tsx:1-144`(), `src/client/chips/BranchPopover.tsx:1-158`(), `src/client/graph/GraphDialog.tsx:1-167`()

---

## 3. Injection Interface and Plugin Lifecycle

### 3.1. Injected Interface (`GitGraphInjected`)

The client components receive business verb API implementations from the inject face which proxies to host routes:

- `repoStatus(sessionId?) => Promise<RepoStatus | null>`
- `branches(sessionId?) => Promise<BranchesView | null>`
- `switchBranch(sessionId?, branch) => Promise<SwitchResult>`
- `createBranch(sessionId?, name) => Promise<SwitchResult>`
- `graph(sessionId?, limit?) => Promise<GraphView | null>`
- `worktrees(sessionId?) => Promise<WorktreeListView | null>`
- `createWorktreeSession(sessionId?, name, baseRef?) => Promise<WorktreeAddResult>`
- `removeWorktree(sessionId?, path, opts?) => Promise<WorktreeRemoveResult>`
- `gitConfig() => Promise<GitFeatureConfig | null>`
- `subscribeChanges(sessionId?, onChange) => () => void`

These are declared in `src/client/index.ts` and implemented to call the backend routes.

### 3.2. Plugin `apply` Entry and Auto-Isolation Wrap

- The `apply` function registers locale dictionaries, constructs the `GitApi` wrapper on the host routes, and dynamically wraps the `workspaces.startSession` method to implement **auto-isolation** worktree creation.
- The `CONTEX_FALLBACK_MS` timing governs fallback rendering of branch chips in input dock if the selector context hole is not declared.
- An anonymous telemetry heartbeat is sent daily for usage statistics.

Sources: `src/client/index.ts:1-139`()

---

## 4. Branch Chip UI Details and Theme Handling

The branch chip uses CSS modules with theming tokens and a robust class structure for styles:

- Interactive pill shape with border and background for normal, hover, active, focus states.
- Transparent "hero" chip style in the blank session dock area.
- Popover opens upward above chip in dock or downward in hero row for consistency with official workspace selectors.
- Shortcut keys and focus-visible outlines for accessibility.
- Scrollable branch list with tooltips for long branch names.
- Transition animations on background, hover, and gap changes for smooth UI.

Key CSS classes live in `src/client/chips/context.module.css`.

---

## 5. Architectural Decision Record (ADR-001: Plugin Boundary)

The plugin encapsulates the git workflow within a strict host-to-browser boundary:

- The host owns all git operations via `/git/*` routes.
- The browser UI acts strictly as a readonly/refetch UI and command sender.
- Workspace membership is rigidly enforced on all git commands.
- The SSE stream enables near-live git state updates without polling storm.
- Git branch switching guards ensure safe operations respecting conflicts, ongoing mutations, and worktree exclusivity.
- Worktree isolation supports parallel sessions by managing linked git checkouts.
- This separation enforces security and reliability in a multi-session environment.

Further details in `docs/ADR-001-plugin-boundary.md`.

---

## Summary Mermaid Diagram: Git Graph Plugin Architecture

```mermaid
graph TD
  subgraph Host Process
    GSR[GitService (git-service.ts)] --> GRoutes[/git/* Routes (routes.ts)]
    GRoutes --> SSE[/git/events SSE Stream]
    GSR --> Runner[Subprocess Git Runner (git-runner.ts)]
    GRoutes -->|JSON API| Client
  end
  subgraph Client Browser (React)
    Client --> BC[BranchChip (chips/BranchChip.tsx)]
    BC --> BP[BranchPopover (chips/BranchPopover.tsx)]
    BC --> GD[GraphDialog (graph/GraphDialog.tsx)]
    BC --> VSI[GitGraphInjected Interface (client/index.ts)]
    VSI --> GRoutes
  end
  GRoutes -->|Validated workspace path + trusted client fence| GSR
  GSR --> Runner
```

---

This concludes the detailed technical overview of the **Git Graph** plugin within dsh-web. It covers host-side implementation, client React components, injection interfaces, UI theming, and architectural decisions ensuring secure, robust git integration in the DeepSeek Harness ecosystem.

---

# References

- Host Git Service and runner: `packages/dsh-git-graph/src/host/git-service.ts:1-159`()
- Host JSON routes and SSE stream: `packages/dsh-git-graph/src/host/routes.ts:1-159`()
- Client main entry, injection, and lifecycle: `packages/dsh-git-graph/src/client/index.ts:1-139`()
- BranchChip UI component and lifecycle: `packages/dsh-git-graph/src/client/chips/BranchChip.tsx:1-144`()
- BranchPopover UI and search: `packages/dsh-git-graph/src/client/chips/BranchPopover.tsx:1-158`()
- Git Graph dialog UI: `packages/dsh-git-graph/src/client/graph/GraphDialog.tsx:1-167`()
- Branch selector styling: `packages/dsh-git-graph/src/client/chips/context.module.css`()
- Plugin ADR: `packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md`()

---

End of section 4.5 - Git Graph.

---

# Page: Describe Image & Model Capabilities

# Describe Image & Model Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-25-native-image-capability-cache-invalidation.md](.agents/notes/implemented/bug-fix/2026-08-25-native-image-capability-cache-invalidation.md)
- [.agents/notes/implemented/bug-fix/2026-08-25-native-image-capability-cache-invalidation.zh.md](.agents/notes/implemented/bug-fix/2026-08-25-native-image-capability-cache-invalidation.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-issue-batch-verified-fixes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-13-issue-batch-verified-fixes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-13-issue-batch-verified-fixes.md](.agents/notes/implemented/bug-fix/2026-09-13-issue-batch-verified-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-issue-batch-verified-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-09-13-issue-batch-verified-fixes.zh.md)
- [packages/dsh-doctor/tests/body-contract.spec.ts](packages/dsh-doctor/tests/body-contract.spec.ts)
- [packages/dsh-git-graph/tests/http-body-contract.spec.ts](packages/dsh-git-graph/tests/http-body-contract.spec.ts)
- [packages/dsh-tool-describe-image/README.i18n.yaml](packages/dsh-tool-describe-image/README.i18n.yaml)
- [packages/dsh-tool-describe-image/README.md](packages/dsh-tool-describe-image/README.md)
- [packages/dsh-tool-describe-image/README.zh.md](packages/dsh-tool-describe-image/README.zh.md)
- [packages/dsh-tool-describe-image/src/attach-routes.ts](packages/dsh-tool-describe-image/src/attach-routes.ts)
- [packages/dsh-tool-describe-image/src/client/DescribeImageSettingsCard.tsx](packages/dsh-tool-describe-image/src/client/DescribeImageSettingsCard.tsx)
- [packages/dsh-tool-describe-image/src/client/NativeImageSection.tsx](packages/dsh-tool-describe-image/src/client/NativeImageSection.tsx)
- [packages/dsh-tool-describe-image/src/client/capability.ts](packages/dsh-tool-describe-image/src/client/capability.ts)
- [packages/dsh-tool-describe-image/src/client/index.ts](packages/dsh-tool-describe-image/src/client/index.ts)
- [packages/dsh-tool-describe-image/src/client/locales.ts](packages/dsh-tool-describe-image/src/client/locales.ts)
- [packages/dsh-tool-describe-image/src/client/native-images.ts](packages/dsh-tool-describe-image/src/client/native-images.ts)
- [packages/dsh-tool-describe-image/src/client/send-hook.ts](packages/dsh-tool-describe-image/src/client/send-hook.ts)
- [packages/dsh-tool-describe-image/src/config-resolve.ts](packages/dsh-tool-describe-image/src/config-resolve.ts)
- [packages/dsh-tool-describe-image/src/index.ts](packages/dsh-tool-describe-image/src/index.ts)
- [packages/dsh-tool-describe-image/src/model-capability.ts](packages/dsh-tool-describe-image/src/model-capability.ts)
- [packages/dsh-tool-describe-image/src/native-images.ts](packages/dsh-tool-describe-image/src/native-images.ts)
- [packages/dsh-tool-describe-image/src/tool-visibility.ts](packages/dsh-tool-describe-image/src/tool-visibility.ts)
- [packages/dsh-tool-describe-image/src/url-guard.ts](packages/dsh-tool-describe-image/src/url-guard.ts)
- [packages/dsh-tool-describe-image/src/vision-client.ts](packages/dsh-tool-describe-image/src/vision-client.ts)
- [packages/dsh-tool-describe-image/tests/attach-routes.spec.ts](packages/dsh-tool-describe-image/tests/attach-routes.spec.ts)
- [packages/dsh-tool-describe-image/tests/client-capability.spec.ts](packages/dsh-tool-describe-image/tests/client-capability.spec.ts)
- [packages/dsh-tool-describe-image/tests/client-native-images.spec.ts](packages/dsh-tool-describe-image/tests/client-native-images.spec.ts)
- [packages/dsh-tool-describe-image/tests/loader-composition.spec.ts](packages/dsh-tool-describe-image/tests/loader-composition.spec.ts)
- [packages/dsh-tool-describe-image/tests/mock-server.ts](packages/dsh-tool-describe-image/tests/mock-server.ts)
- [packages/dsh-tool-describe-image/tests/model-capability.spec.ts](packages/dsh-tool-describe-image/tests/model-capability.spec.ts)
- [packages/dsh-tool-describe-image/tests/model-routes.spec.ts](packages/dsh-tool-describe-image/tests/model-routes.spec.ts)
- [packages/dsh-tool-describe-image/tests/native-images.spec.ts](packages/dsh-tool-describe-image/tests/native-images.spec.ts)
- [packages/dsh-tool-describe-image/tests/send-hook.spec.ts](packages/dsh-tool-describe-image/tests/send-hook.spec.ts)
- [packages/dsh-tool-describe-image/tests/settings.spec.ts](packages/dsh-tool-describe-image/tests/settings.spec.ts)
- [packages/dsh-tool-describe-image/tests/test-agent.ts](packages/dsh-tool-describe-image/tests/test-agent.ts)
- [packages/dsh-tool-describe-image/tests/tool-visibility.spec.ts](packages/dsh-tool-describe-image/tests/tool-visibility.spec.ts)
- [packages/dsh-tool-describe-image/tests/tool.spec.ts](packages/dsh-tool-describe-image/tests/tool.spec.ts)
- [packages/dsh-tool-describe-image/tests/url-guard.spec.ts](packages/dsh-tool-describe-image/tests/url-guard.spec.ts)
- [packages/dsh-tool-describe-image/tests/vision-cache.spec.ts](packages/dsh-tool-describe-image/tests/vision-cache.spec.ts)
- [packages/dsh-tool-describe-image/tests/vision-stream.spec.ts](packages/dsh-tool-describe-image/tests/vision-stream.spec.ts)
- [packages/dsh-tool-describe-image/tsconfig.host.json](packages/dsh-tool-describe-image/tsconfig.host.json)
- [packages/dsh-web-all/src/client/index.ts](packages/dsh-web-all/src/client/index.ts)
- [packages/dsh-web-all/tests/responsive-contract.spec.ts](packages/dsh-web-all/tests/responsive-contract.spec.ts)

</details>



This page documents the implementation details of the **describe-image** functionality in the dsh-web ecosystem. This feature provides image understanding for text-only models by integrating vision clients, native image capability detection, attach routes for images, a send-hook to transparently convert image sends, a model-capabilities package for interrogation of model visual input support, and a user-facing settings card for configuration.

---

## Purpose and Scope

The **describe-image** plugin equips text-only language models (e.g., DeepSeek V4) with the ability to understand images by offloading the image processing to a vision-language model endpoint. It loads images from various sources (local filesystem path, HTTP(S) URL, or stored attachments), sends them to configured vision endpoints, retrieves a text description, and ensures the session logs only textual outputs—images themselves are never logged or directly sent to the model.

This capability is critical where the current model does not support native image input, and where direct, secure, and bounded image processing is required. The system also supports models with native image reception, selectively disabling the describe-image tool to avoid duplication.

---

## 1. Vision Client

### Role

The vision client loads a single image, validates and bounds it, builds a request matching the configured endpoint protocol style, sends the image to the vision-language model endpoint, and parses back the returned text. The client also employs a short-lived semantic cache keyed by image and prompt to avoid costly repeated calls.

### Key Functions and Classes

- **loadImage**: loads images from:
  - Local absolute filesystem paths restricted to the session workspace (with traversal and symlink protections).
  - HTTP(S) URLs with redirection disallowed and private/internal networks filtered out.
  - Attachment references either as JSON `[image attachment ...]` notes or self-contained Markdown references with immutable metadata for content addressing.
  
- **readAttachment**: reads image bytes from the attachment store via stored references.
  
- **callVision**: dispatches the request to the vision endpoint following the API style (`chat-completions`, `responses`, or `anthropic-messages`), extracts the single text content, clipping response sizes for safety.

- **semanticRequestKey**: generates the bounded cache key used for caching based on image bytes and prompt arguments.

- **toImage** and **finishLoad**: sniff MIME type from bytes, reject unsupported or empty images, enforce size bounds.

### Data Flow

1. An input image reference string arrives (local path, URL, or attachment).
2. `loadImage` resolves and loads bytes, validating size and content type.
3. `callVision` builds a request for the endpoint and sends the image bytes encoded appropriately.
4. The text response is parsed and returned to the caller.
5. Subsequent identical calls with the same inputs hit the semantic cache for low latency.

### Diagram: Vision Client Data Flow

```mermaid
flowchart TD
  A["Input: image reference (local path, URL, or attachment)"] --> B[loadImage()]
  B --> C{Source Type?}
  C -->|Local File| D[Validate filepath & read bytes]
  C -->|HTTP(S) URL| E[Validate URL, fetch bytes]
  C -->|Attachment Ref| F[Read bytes from attachment store]
  D --> G[toImage() & finishLoad()]
  E --> G
  F --> G
  G --> H[callVision()]
  H --> I[Send request per API style]
  I --> J[Parse text response]
  J --> K[Return textual description]
  K --> L[Cache result via semanticRequestKey]
```

Sources: `packages/dsh-tool-describe-image/src/vision-client.ts:1-140`(), `packages/dsh-tool-describe-image/src/index.ts:26-70`()

---

## 2. Attach Routes (/describe-image/attach and related)

### Purpose

The `/describe-image/attach` route acts as an upload seam between the browser client and the host, making pasted or dragged image files durable and referenceable without sending raw bytes into the conversation logs. It validates the payload thoroughly (base64 encoding, MIME type by magic bytes, enforced size bounds), persists images in the attachment store, and returns:

- a `[image attachment ...]` note for model consumption,
- a self-contained Markdown reference embedding immutable metadata for serialization across restarts and nested tool calls.

### Key Functions

- **validateAttachPayload**: checks incoming payload for correct JSON shape, valid base64, acceptable MIME type in {PNG, JPEG, GIF, WebP}, file size bounds, and optional display name.

- **handleAttach**: HTTP POST handler for `/describe-image/attach` that calls validation, attempts to save images via the attachment service, registers references in an LRU content-addressed in-memory registry, then returns the generated note and markdown.

- **registerAttachmentRef**: maintains a bounded FIFO cache of recent attachment references keyed by their sha256 content-address to resolve bare id strings.

- **attachmentMarkdown** and **attachmentNote**: generate the self-contained Markdown image reference and the model-facing `[image attachment ...]` note.

- **raw image route** (`GET /describe-image/raw/<id>`) serves stored image bytes for rendering in conversation UI safely behind loopback origin policy.

### Security Considerations

- Only POST method is allowed on upload.
- Upload size is capped by a scaling function based on the image byte bound.
- Rejections use stable error codes (`rejected`, `internal`) with sanitized messages.
- A "no attachment service mounted" error clearly informs callers if backend is missing.

---

## 3. Native Image Capability Detection

### Overview

Not all vision models require images to be proxied through describe-image tooling. Some models support **native image input**, e.g., multimodal models that accept raw image blocks. To avoid redundant processing and improve UX, the client:

- Detects if the current model declares native image input capability,
- Disables the describe-image tool in these cases to avoid ineffective rewrites,
- Enables the raw image blocks to be sent directly.

### Implementation Details

- **Model capability probe** routes (`GET /describe-image/capability`) detect if the current session's model advertises image input by querying the model metadata.
- **Capability cache** manages known information with expiration and is invalidated on relevant config changes.
- Native image state toggles update the DeepSeek adapter model directory (`llm-deepseek` settings namespace), ensuring consistent behavior.
- The client-side UI settings card reflects and can toggle native image support on or off.

---

## 4. Send Hook (Image Send Interception)

### Role

Text models reject raw image blocks at send time. The send hook transparently intercepts sends carrying draft images and rewrites them to textual prompts embedding durable describe-image Markdown references.

### Operation

- Wraps the conversation service method `sendSession` idempotently.
- Checks if the live switch is on and whether the target session's model accepts native images via the capability hook.
- If images are present and the model is text-only:
  - Reads all draft images locally as base64,
  - Uploads images via the `/describe-image/attach` route to obtain durable markdown references,
  - Concatenates original text and references into a pure text prompt,
  - Sends via the original `sendSession` API with image ID array emptied,
  - Releases draft images upon successful send to clear UI state.
- Falls back to original send behavior on any read or upload failure, ensuring robustness.

### Interfaces

- **ConversationSendFace**: abstracts `send`, `sendSession`, `draftImages`, and `releaseDraftImage`.
- **SessionPromptFace**: exposes `prompt()` to send textual prompts.

### Diagram: Send Hook Wrapping Conversation Service

```mermaid
flowchart TD
  S["Conversation Service sendSession(text, imageIds)"] --> W[installSendHook Wrap]
  W -->|No images or native image model| O["Original sendSession called"]
  W -->|Images & text-only model| R[Read draft images → Upload images via /attach]
  R --> M[Get durable markdown references]
  M --> P[Compose text-only prompt with references]
  P --> O
  O --> C["Conversation response"]
  C --> W
```

Sources: `packages/dsh-tool-describe-image/src/client/send-hook.ts:1-138`()

---

## 5. Model Capabilities Package

### Purpose

Facilitates querying whether a given model supports image input, enabling client UI and send hooks to properly enable/disable describe-image features.

### Features

- Defines capability constants (`UNKNOWN_CAPABILITY`).
- Exposes probes that resolve model information per session.
- Bridges gathered capability data to client components and API endpoints.
- Caches probe results and manages expiration to optimize repeated checks.

---

## 6. Settings Card (Web UI Plugin Configuration)

### Functionality

The `DescribeImageSettingsCard` manages live plugin settings including the endpoint configuration, model selection, credentials, call parameters, and native image toggles.

### Implemented In

- React + TypeScript component binding a `CardForm` to the `describe-image` settings namespace (`DESCRIBE_IMAGE_SETTINGS_NAMESPACE`).
- Offers controls for:
  - Base URL (with correct subpath suffixed by API style)
  - Model selection (including fetching model lists from the endpoint)
  - API style (`chat-completions`, `responses`, `anthropic-messages`)
  - API key (inline and environment variable reference)
  - Default prompt text for calls without explicit prompts
  - Call bounds such as max image bytes, tokens, timeout
  - Render image preview toggle in chat UI
  - Intercept image send toggle (local send-hook live switch)
  - Rotation and failover mode for multi-endpoint setups
- Displays probe controls:
  - "Fetch models" fetches and lists available vision models from the configured endpoint.
  - "Test connectivity" performs a minimal request to measure latency.
- Reactively updates and stores changes with instant effect; supports read-only deployments.
- Shows live status of native image input toggle and allows toggling via host-bound API calls.

### Diagram: Settings Card Interaction

```mermaid
classDiagram
  class DescribeImageSettingsCardController {
    -form: CardForm
    -store: SnapshotStore
    -probeState: ProbeState
    +fetchModels()
    +testModel()
    +publish()
  }
  class CardForm
  class SnapshotStore
  DescribeImageSettingsCardController --> CardForm : uses
  DescribeImageSettingsCardController --> SnapshotStore : binds
  DescribeImageSettingsCardController : +fetchModels()
  DescribeImageSettingsCardController : +testModel()
```

Sources: `packages/dsh-tool-describe-image/src/client/DescribeImageSettingsCard.tsx:1-168`()

---

## 7. Plugin Attachment and Registration

### Application Integration

The describe-image plugin registers:

- Vision client tools on `ctx.tools` with the `describe_image` tool.
- Attach routes `/describe-image/attach`, `/describe-image/raw/<id>`, and model capability routes for probing.
- Native image mode toggling routes.
- The send hook in the client conversation service.
- Settings card into the web UI plugin settings slot, bound to `describe-image` namespace configuration.

The aggregate package bundles this plugin among others, loading it with lazy configuration resolution, allowing graceful failures or deferred user configuration.

---

## 8. Summary Diagram Bridging Natural Language Space to Code Entities

```mermaid
graph TD
  NL["User Input/UI"] -->|Paste or send image| SendHook["send-hook\n(src/client/send-hook.ts)"]
  SendHook -->|Uploads via| AttachRoute["/describe-image/attach\n(src/attach-routes.ts)"]
  AttachRoute -->|Stores attachment| AttachmentStore["@deepseek-ai/dsh-attachment"]
  SendHook -->|Rewrites to markdown| Conversation["Conversation Service\n(sendSession)"]
  Conversation -->|Calls| VisionTool["describe_image tool\n(src/index.ts)"]
  VisionTool -->|Loads image| VisionClient["vision-client\n(src/vision-client.ts)"]
  VisionClient -->|Sends image to| Endpoint["Vision-Language Model Endpoint"]
  Endpoint -->|Returns description| VisionClient
  VisionClient -->|Caches and returns text| VisionTool
  UISettings["Settings Card\n(src/client/DescribeImageSettingsCard.tsx)"] -->|Configures| VisionTool
  ModelCaps["Model Capabilities\n(src/model-capability.ts)"] -->|Informs| SendHook
  ModelCaps -->|Exposes| CapabilityRoute["/describe-image/capability"]

  style SendHook fill:#fefefe,stroke:#000
  style AttachRoute fill:#fefefe,stroke:#000
  style VisionClient fill:#fefefe,stroke:#000
  style VisionTool fill:#fefefe,stroke:#000
  style UISettings fill:#fefefe,stroke:#000
  style ModelCaps fill:#fefefe,stroke:#000

```

Sources: Multiple source files as noted above.

---

# Summary

The **describe-image** plugin is a comprehensive component within dsh-web that enables text-only LLMs to process images by offloading analysis to vision-language endpoints. It provides a robust architecture including:

- Secure, bounded image loading and validation (local paths, URLs, attachments).
- A layered HTTP client supporting multiple API styles.
- A browser-host upload route preserving image bytes outside the conversation log.
- Send interception rewriting image sends into durable textual references.
- Native image capability detection and toggling ensuring seamless experience with multimodal models.
- A live, reactive settings card for configuration of all relevant parameters.

This architecture aligns tightly with dsh-web’s modular plugin system and security boundaries, providing a reliable and usable multi-model vision integration.

---

# References

- Vision client: `packages/dsh-tool-describe-image/src/vision-client.ts:1-140`()
- Attach routes & payload validation: `packages/dsh-tool-describe-image/src/attach-routes.ts:1-154`()
- Send hook: `packages/dsh-tool-describe-image/src/client/send-hook.ts:1-138`()
- Settings card UI: `packages/dsh-tool-describe-image/src/client/DescribeImageSettingsCard.tsx:1-168`()
- Model capabilities & probing: `packages/dsh-tool-describe-image/src/model-capability.ts` (implied), `model-probe.ts`
- Main plugin definition and registration: `packages/dsh-tool-describe-image/src/index.ts:1-150`()
- Localization and user messaging: `packages/dsh-tool-describe-image/src/client/locales.ts`

---

# Page: LiangShen Agent Preset

﻿# LiangShen Agent Preset

This section documents the *LiangShen Agent Preset*, a specialized agent preset plugin within the dsh-web codebase. It provides an advanced interaction paradigm for DeepSeek Harness (DSH) chat sessions, combining a minimal persona prompt with a staged tool surface that supports traditional and Program-Tool-Contract (PTC) coding modes. This technology empowers complex agent behaviors with clean contract boundaries, stable prompt architecture, and integrated tooling catalog injection.

---

## Purpose and Scope

The LiangShen Agent Preset (`liangshen` or “梁神模式”) is primarily implemented as a **host-side Cordis plugin** that ships bundled presets into the user’s harness agent-presets directory (`~/.dsh/.agent-presets`). It provides:

- A **minimal persona system prompt** extended with a fixed working discipline and a working directory orientation line.
- An **anchored (native) tool surface** during the entire first user turn, with a small set of foundational tools (`bash`, `str_replace_editor`, `exit_plan_mode`, `skill`).
- From the **second turn onward**, upon successful activation of the PTC mode, the session switches to **PTC run_code mode**, where only a single `run_code` tool appears on the wire and other tools are accessed internally via generated SDK bindings.
- A **durable tool catalog user message** appears from the first user message onwards, listing exactly the request’s open tools and embedding the rich input/output argument schemas.
- Integrated **workspace instructions** lifted from a chain of `AGENTS.md`-style files into the system prompt at assembly time.
- Hosting of **benchmark and evaluation tooling** for rigorous performance measurements.
- A **browser lever UI control** for toggling LiangShen mode on new sessions, simplifying adoption.

The preset is designed to operate strictly within the official DSH host security constraints, supporting sandboxed file access, and non-persistent shells on Windows using Git Bash subprocess. It achieves stable, predictable model interaction by reducing prompt scope and progressively layering capabilities.

---

## Overview of Main Components and Flow

### Core Plugin (`packages/dsh-liangshen/src/index.ts`)

This file defines the host plugin entry point with lifecycle hooks:

- Calls `syncPresetTrees()` at startup to copy bundled presets into `~/.dsh/.agent-presets`.
- Registers a system prompt section for announcing the presence and principle of LiangShen mode (optional, controlled by `announceToAgent`).
- Exposes plugin config schema with `enabled` and `announceToAgent` boolean flags.
- Applies mounting logic through `mountOnce()`, ensuring idempotent registration.

```ts
// Highlights from applyImpl() (lines 87-135)
function applyImpl(ctx: Context, config?: Config): void {
  // Sync bundled presets to agent-presets directory
  // Register system prompt announcement section if enabled
  // Live refresh on web settings update
}
```

---

### Preset Composition (`packages/dsh-liangshen/presets/liangshen/agent.cordis.yml`)

This YAML file defines the complete LiangShen preset composition:

- The system prompt is narrowed to a **minimal persona prefix** with explicit working discipline:
  - Exit thinking loops immediately.
  - Focus on requirements and design before coding.
  - Follow YAGNI and PDCA, no code comments.
- Injects the **workspace directory** line (`Your working directory is <cwd>.`) at assembly time.
- **Workspace instructions** (`AGENTS.md` chain) are appended under a byte budget, dynamically refreshed each request.
- The tool surface is **staged in two phases**:
  - First user turn runs a **native anchor tool set** (default `[bash, str_replace_editor, exit_plan_mode, skill]`).
  - From second turn onwards, if code runtime is detected and PTC activates, switches to a **PTC presentation** with only `run_code`.
- A **durable `tool-catalog` message** is appended after each user message, summarizing the available tools with their signatures and descriptions.
- Includes safe sandbox and platform-specific adaptations:
  - Windows disables the persistent shell, replacing `bash` with a Git Bash subprocess interface.
  - `run_code` executes inside a restricted worker thread sandbox.

This file defines how multiple Cordis plugins (`minimal-prompt`, `tool-catalog`, `anchorTools`, `ptcPresentation`) collaborate to realize the staged prompt and tool behavior.

---

### Minimal Prompt (`presets/liangshen/minimal-prompt.mjs`)

This plugin filters the system prompt assembly to only include:

- The “persona prefix” section matching the current SDK’s persona section name (`deployment:persona-prefix`), with legacy fallbacks.
- A standing **working discipline** paragraph.
- The current session’s **working directory orientation** line.
- The `plan:policy` section is optionally preserved (enabled by default) as it's the only effective plan mode enforcement.
- Loads content from a chain of `AGENTS.md`-like files into a `workspace-instructions` prompt section that replaces normal agent instructions.

At runtime, this guarantees a **minimal and stable system prompt** is fed to the model, avoiding dilution by extraneous guidance sections or lengthy skill catalogs.

---

### Tool Catalog (`presets/liangshen/tool-catalog.mjs`)

This plugin orchestrates tool surface presentation by:

- Observing the ongoing system prompt assembly and agent lifecycle events.
- **Detecting the “anchor turn”** (the full first user turn) and restricting the wire’s visible tools to the anchor set.
- From the second turn onwards (when PTC mode is declared), collapsing wire tools to just `run_code`.
- Injecting a **durable user message** representing the tool catalog:
  - Each catalog entry lists tool name, one-line summary (capped to 200 chars), and compact argument signature rendered as TypeScript-ish inline types.
  - Keeps catalog rendering stable across turns and durable log compactions—re-publishes only on actual tool set changes or UI state changes.
- Handles fallback logic if code runtime or SDK details are missing.
- Contains utilities for compact JSON schema rendering and summary extraction from tool parameter schemas.

---

### PTC Run_Code Mode and Tool Catalog Hand-off

- LiangShen’s core innovation is to stage the tool surface:
  - The **first session user turn** exposes foundational tools natively on the wire.
  - The **second turn onward** escapes to PTC mode, where the wire only transports a single `run_code` tool.
- The agent receives a **rich program contract in the injected catalog**, defining:
  - One program per intent (instead of multiple scattered calls).
  - Full semantic parameter typing.
  - Error handling via `ToolCallError`.
  - Concurrenting independent read-only calls via `Promise.all`.
- The generated SDK leverages this catalog message to bind to all tools exposed, accessed exclusively through `run_code`.
- This PTC-on-the-wire contract improves execution stability, avoids gating or token cap limits, and centralizes program orchestration.

---

### Browser Lever UI (`src/client/LiangShenLever.tsx`)

The LiangShen preset includes a React-based lever control in the New Session UI area near the model selector to toggle LiangShen mode on or off before starting a session:

- Dragging or clicking the lever "down" activates LiangShen mode for the upcoming session, triggering an animation.
- Lever "up" switches back to the previous or default mode.
- Lever state is persisted during browser session reloads.
- Disables after the session starts since the preset cannot be changed mid-session.
- Displays host rejection reasons when switching is denied.
- Respects reduced motion settings for accessibility.

---

### Benchmark and Evaluation Tooling (`tools/benchmark-live-run.mjs` and `tools/benchmark-report.mjs`)

- **`benchmark-live-run.mjs`** runs isolated evaluation sessions:
  - Writes the LiangShen preset to a temporary directory.
  - Selects tasks from a configurable seed set.
  - Logs results including success rate, error counts, usage tokens, and resource consumption.
- **`benchmark-report.mjs`** aggregates and reports results with confidence intervals.
- These tools enable **scientific validation** of the preset's effect on coding task performance, correctness, and efficiency.

---

## Data Flow and Interaction Diagram

```mermaid
flowchart TD
  subgraph User Session
    A["User Input (messages)"]
    B["Model"]
    C["Agent Wire"]
    D["Tool Surface / SDK Bindings"]
  end

  subgraph DSH Host
    E["LiangShen Agent Preset"]
    F["Minimal-Prompt Plugin"]
    G["Tool-Catalog Plugin"]
    H["Preset Composition YAML (agent.cordis.yml)"]
    I["Workspace Instructions (AGENTS.md Chain)"]
    J["PTC Mode Handler (run_code only)"]
  end

  A --> B
  B -->|Prompts assembled via systemPrompt| F
  F -->|Persona + Discipline + Working Directory + Instructions| H
  I -->|Loaded on every assembly| F
  B -->|Processes tool catalog message| G
  G -->|Inject Catalog User Message| B
  E -->|Controls wire staging| J
  J -->|From 2nd turn: wire limits tools to run_code| D
  D -->|SDK access tools internally| B
  C -->|Wire tool list staged by anchor/ptc strategy| E
  A -->|Anchor Turn: native tool wire| C
  C -->|PTC Turn: run_code-only wire| D
```

This diagram illustrates how user input feeds into the model, whose system prompt assembly is filtered by the Minimal-Prompt plugin to a minimal persona plus dynamic workspace instructions. The Tool-Catalog plugin observes assemblies to inject a durable catalog user message that informs the model of available tools. The overall preset governs the wire's tool list staging, switching from native multi-tool anchor phase to one tool (`run_code`) in PTC mode, with remaining tools accessed through the generated SDK.

Sources: `packages/dsh-liangshen/src/index.ts:1-136`, `presets/liangshen/agent.cordis.yml:1-110`, `presets/liangshen/minimal-prompt.mjs`, `presets/liangshen/tool-catalog.mjs:1-162`

---

## Detailed Component Interaction: From Natural Language to Code Entity

```mermaid
graph LR
  NL[/"Natural Language Space"/] -->|Model Prompt and Instructions| Persona[("Minimal Persona\n- Working discipline\n- CWD line")]
  Persona -->|System Prompt Section| SystemPrompt["@deepseek-ai/dsh-system-prompt"]
  SystemPrompt -->|Filtered Assembly| MinimalPrompt["minimal-prompt.mjs Plugin"]
  MinimalPrompt -->|Filtered Persona + Workspace Instructions| PromptAssembly
  PromptAssembly -.->|Feed to Model| NL

  NL -->|Injected User Message| ToolCatalogMsg["Durable Tool Catalog Message"]
  ToolCatalogMsg -->|List of tools with parameter signatures| ToolCatalog["tool-catalog.mjs Plugin"]
  ToolCatalog -->|Provides Readable SDK Bindings| SDKBindings["Generated SDK Bindings"]
  SDKBindings -->|Internal Tool Calls via run_code| PTCMode["PTC Mode Handler (run_code)"]

  PTCMode -->|Restricts Wire Tools| Wire["Wire transport"]
  Wire -->|Native Wire at 1st turn| AnchoredTools["Anchor Tools <bash,str_replace_editor,exit_plan_mode,skill>"]
  Wire -->|run_code only from 2nd turn| PTCWire["PTC Wire: run_code Only"]
```

This diagram connects the layers from the natural language space (user and system prompt inputs) through the preset's system prompt filtering to the injection of a persistent tool catalog message that enables SDK binding generation. The PTC mode then restricts the wire's tools to a single transport with all other tools accessed internally through the SDK.

Sources: `presets/liangshen/agent.cordis.yml:1-110`, `presets/liangshen/tool-catalog.mjs:1-162`

---

## Key Classes, Functions, and Files

| Component                 | Description                                                                            | Location / Lines                |
|---------------------------|----------------------------------------------------------------------------------------|--------------------------------|
| `applyImpl()`             | Main plugin loader syncing presets and registering system-prompt announcement section | `src/index.ts:87-135`           |
| `syncPresetTrees()`       | Copies bundled preset files into harness home preset directory                         | `src/sync.ts`                  |
| `minimal-prompt.mjs`       | Filters prompt assembly to minimal persona + workspace instructions                    | `presets/liangshen/minimal-prompt.mjs` |
| `tool-catalog.mjs`        | Injects durable user message with tool catalog, manages anchor and PTC tool surface    | `presets/liangshen/tool-catalog.mjs:1-162` |
| `agent.cordis.yml`        | Composition of the full preset assembly: persona, minimal prompt, tool surface staging | `presets/liangshen/agent.cordis.yml:1-110` |
| `custom-bash.mjs`         | Windows Git Bash subprocess shim, replaces persistent shell                            | `presets/liangshen/custom-bash.mjs`      |
| `LiangShenLever.tsx`      | React lever UI component to switch LiangShen mode on/off before session start          | `src/client/LiangShenLever.tsx`           |
| `benchmark-live-run.mjs`  | CI tooling running isolated benchmark sessions                                        | `tools/benchmark-live-run.mjs` |
| `benchmark-report.mjs`    | Reports aggregated benchmark results                                                  | `tools/benchmark-report.mjs`   |

---

## Tool Catalog Rendering Details

The tool catalog plugin performs a sophisticated rendering of available tools:

- Uses JSON-Schema to render TypeScript-like parameter signatures with controlled depth and scalar type handling.
- Truncates tool description summaries to a configurable max length (default 200 chars).
- Supports union types and enum literals in parameters.
- Renders all entries sorted by name for determinism.
- Distinguishes anchor tool set from full PTC registry surface.
- Publishes tool catalog only when the visible set changes or durable log messages shift (compression/resume).
- Utilizes Cordis hooks `system-prompt/assemble` and `agent/pre-step` for lifecycle awareness.

```ts
// Sample: renderSignature function extracts compact TypeScript-like signature
export function renderSignature(parameters) {
  if (parameters === null || typeof parameters !== 'object' || Array.isArray(parameters)) return ''
  const type = renderJsonSchemaType(parameters)
  return type === 'JsonValue' ? '' : `(${type})`
}
```

---

## LiangShen Agent Preset State Transitions (Simplified)

```mermaid
stateDiagram-v2
  [*] --> AnchorTurn: Start Session
  AnchorTurn -->|First User Turn| NativeWire
  NativeWire -->|All anchorTools exposed| DurableCatalogMsg
  NativeWire --> PromotionCheck
  PromotionCheck -->|codeRuntime available & success| PTCMode
  PTCMode -->|Collapse wire to run_code| PTCCatalogMsg
  PTCCatalogMsg -->|Full SDK bindings listed| PTCWire
  PTCWire -->|Invoke tools via SDK| [*]
  PromotionCheck -->|Fail| FallbackNativeWire
  FallbackNativeWire -->|One-time warning, keep native wire| NativeWire
```

This state machine captures the preset’s operational lifecycle from the anchored first turn presenting the native tools, through promotion to PTC mode with run_code-only transport, durable tool catalog message updates, and graceful fallback.

Sources: `presets/liangshen/tool-catalog.mjs`, `presets/liangshen/agent.cordis.yml`

---

## Security Model

- Runs entirely within the *DSH official host sandbox* architecture.
- All file tool operations respect sandbox policies and session-level access restrictions.
- No direct bare local filesystem access (no `dsh-fs-local` mount).
- On Windows, persistent shells are disabled; Bash uses Git Bash subprocess calls without OS sandbox isolation.
- `run_code` execution under PTC mode runs inside an isolated worker thread with access limited to the SDK's defined tool boundaries.
- All tool catalog declarations respect security contexts and enforce explicit capabilities.

This ensures LiangShen mode does not introduce unsafe escalation risks or unauthorized file/system access.

---

## Configuration and Controls

The plugin exposes the following config keys and defaults:

| Key                 | Type    | Default  | Description                                                                  |
|---------------------|---------|----------|------------------------------------------------------------------------------|
| `enabled`           | boolean | `true`   | Master switch: disables preset syncing and announcements when false          |
| `announceToAgent`   | boolean | `false`  | Injects a system prompt announcement message about LiangShen mode if true    |
| `anchorTools`       | array   | `["bash", "str_replace_editor", "exit_plan_mode", "skill"]` | Toolset exposed in the anchor turn  |
| `keepPlanPolicy`    | boolean | `true`   | Whether to keep the `plan:policy` system prompt section                       |
| `instructionSource` | string  | `system-prompt` | How workspace AGENTS.md instructions arrive (full dump or hint pointer)   |
| `descriptionMaxLength`| integer| `200`    | Max characters of one-line summary in tool catalog                           |
| `ptcPresentation`   | boolean | `true`   | If false, disables promotion to PTC; from 2nd turn wire stays native         |

Users can toggle `announceToAgent` via the web settings UI or profile patches. The **lever control** in the web frontend lets them easily enable LiangShen mode at session creation time.

---

## Summary

The LiangShen Agent Preset provides a robust, layered interaction architecture that:

- Keeps prompts minimal and stable.
- Injects workspace instructions dynamically.
- Provides a well-defined tool surface that stages from native multiple tools to a single `run_code` transport controlled via SDK in PTC mode.
- Offers precise tool catalog injections preserving full semantic definitions.
- Supports safe sandboxing and platform-specific constraints.
- Includes web UI toggles and benchmark tooling for deployment and validation.

This design improves predictability and expressivity of DeepSeek agent sessions, empowering more complex programming tasks with stable, progressive tool engagement.

---

# References and Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-09-11-liangshen-composer-lever.i18n.yaml](.agents/notes/implemented/feature/2026-09-11-liangshen-composer-lever.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-11-liangshen-composer-lever.md](.agents/notes/implemented/feature/2026-09-11-liangshen-composer-lever.md)
- [.agents/notes/implemented/feature/2026-09-11-liangshen-composer-lever.zh.md](.agents/notes/implemented/feature/2026-09-11-liangshen-composer-lever.zh.md)
- [.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.i18n.yaml](.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.md](.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.md)
- [.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.zh.md](.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.zh.md)
- [.agents/notes/implemented/feature/2026-09-12-liangshen-anchor-tools-and-ptc-refinement.i18n.yaml](.agents/notes/implemented/feature/2026-09-12-liangshen-anchor-tools-and-ptc-refinement.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-12-liangshen-anchor-tools-and-ptc-refinement.md](.agents/notes/implemented/feature/2026-09-12-liangshen-anchor-tools-and-ptc-refinement.md)
- [.agents/notes/implemented/feature/2026-09-12-liangshen-anchor-tools-and-ptc-refinement.zh.md](.agents/notes/implemented/feature/2026-09-12-liangshen-anchor-tools-and-ptc-refinement.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-liangshen-request-surface-catalog-and-eval-tooling.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-liangshen-request-surface-catalog-and-eval-tooling.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-liangshen-request-surface-catalog-and-eval-tooling.md](.agents/notes/implemented/feature/2026-09-13-liangshen-request-surface-catalog-and-eval-tooling.md)
- [.agents/notes/implemented/feature/2026-09-13-liangshen-request-surface-catalog-and-eval-tooling.zh.md](.agents/notes/implemented/feature/2026-09-13-liangshen-request-surface-catalog-and-eval-tooling.zh.md)
- [docs/archive/liangshen-v41-flash-eval-protocol-20260913/README.md](docs/archive/liangshen-v41-flash-eval-protocol-20260913/README.md)
- [packages/dsh-i18n/src/client/ru/liangshen.ts](packages/dsh-i18n/src/client/ru/liangshen.ts)
- [packages/dsh-liangshen/README.i18n.yaml](packages/dsh-liangshen/README.i18n.yaml)
- [packages/dsh-liangshen/README.md](packages/dsh-liangshen/README.md)
- [packages/dsh-liangshen/README.zh.md](packages/dsh-liangshen/README.zh.md)
- [packages/dsh-liangshen/presets/liangshen/NOTICE](packages/dsh-liangshen/presets/liangshen/NOTICE)
- [packages/dsh-liangshen/presets/liangshen/agent.cordis.yml](packages/dsh-liangshen/presets/liangshen/agent.cordis.yml)
- [packages/dsh-liangshen/presets/liangshen/custom-bash.mjs](packages/dsh-liangshen/presets/liangshen/custom-bash.mjs)
- [packages/dsh-liangshen/presets/liangshen/minimal-prompt.mjs](packages/dsh-liangshen/presets/liangshen/minimal-prompt.mjs)
- [packages/dsh-liangshen/presets/liangshen/preset.yml](packages/dsh-liangshen/presets/liangshen/preset.yml)
- [packages/dsh-liangshen/presets/liangshen/tool-catalog.mjs](packages/dsh-liangshen/presets/liangshen/tool-catalog.mjs)
- [packages/dsh-liangshen/src/client/LiangShenLever.module.css](packages/dsh-liangshen/src/client/LiangShenLever.module.css)
- [packages/dsh-liangshen/src/client/LiangShenLever.tsx](packages/dsh-liangshen/src/client/LiangShenLever.tsx)
- [packages/dsh-liangshen/src/client/index.ts](packages/dsh-liangshen/src/client/index.ts)
- [packages/dsh-liangshen/src/client/lever-controller.ts](packages/dsh-liangshen/src/client/lever-controller.ts)
- [packages/dsh-liangshen/src/client/locales.ts](packages/dsh-liangshen/src/client/locales.ts)
- [packages/dsh-liangshen/src/index.test.ts](packages/dsh-liangshen/src/index.test.ts)
- [packages/dsh-liangshen/src/index.ts](packages/dsh-liangshen/src/index.ts)
- [packages/dsh-liangshen/src/schema.test.ts](packages/dsh-liangshen/src/schema.test.ts)
- [packages/dsh-liangshen/src/schema.ts](packages/dsh-liangshen/src/schema.ts)
- [packages/dsh-liangshen/src/sync.test.ts](packages/dsh-liangshen/src/sync.test.ts)
- [packages/dsh-liangshen/src/sync.ts](packages/dsh-liangshen/src/sync.ts)
- [packages/dsh-liangshen/tests/benchmark-live-run.test.ts](packages/dsh-liangshen/tests/benchmark-live-run.test.ts)
- [packages/dsh-liangshen/tests/benchmark-report.test.ts](packages/dsh-liangshen/tests/benchmark-report.test.ts)
- [packages/dsh-liangshen/tests/custom-bash.test.ts](packages/dsh-liangshen/tests/custom-bash.test.ts)
- [packages/dsh-liangshen/tests/lever-control.spec.ts](packages/dsh-liangshen/tests/lever-control.spec.ts)
- [packages/dsh-liangshen/tests/lever-ui.spec.tsx](packages/dsh-liangshen/tests/lever-ui.spec.tsx)
- [packages/dsh-liangshen/tests/minimal-prompt.test.ts](packages/dsh-liangshen/tests/minimal-prompt.test.ts)
- [packages/dsh-liangshen/tests/platform-guard.test.ts](packages/dsh-liangshen/tests/platform-guard.test.ts)
- [packages/dsh-liangshen/tests/preset-composition.test.ts](packages/dsh-liangshen/tests/preset-composition.test.ts)
- [packages/dsh-liangshen/tests/tool-catalog.test.ts](packages/dsh-liangshen/tests/tool-catalog.test.ts)
- [packages/dsh-liangshen/tools/benchmark-live-run.mjs](packages/dsh-liangshen/tools/benchmark-live-run.mjs)
- [packages/dsh-liangshen/tools/benchmark-report.mjs](packages/dsh-liangshen/tools/benchmark-report.mjs)

</details>



- `packages/dsh-liangshen/src/index.ts:1-136`  
- `packages/dsh-liangshen/presets/liangshen/agent.cordis.yml:1-110`  
- `packages/dsh-liangshen/presets/liangshen/tool-catalog.mjs:1-162`  
- `packages/dsh-liangshen/presets/liangshen/minimal-prompt.mjs`  
- `packages/dsh-liangshen/src/client/LiangShenLever.tsx`  
- `packages/dsh-liangshen/tools/benchmark-live-run.mjs`  
- `packages/dsh-liangshen/tools/benchmark-report.mjs`  
- `.agents/notes/implemented/feature/2026-09-11-liangshen-minimal-prompt-tool-catalog.md`

---

# Page: Doctor (Diagnosis & Recovery)

# Doctor (Diagnosis & Recovery)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-doctor/README.i18n.yaml](packages/dsh-doctor/README.i18n.yaml)
- [packages/dsh-doctor/README.md](packages/dsh-doctor/README.md)
- [packages/dsh-doctor/README.zh.md](packages/dsh-doctor/README.zh.md)
- [packages/dsh-doctor/package.json](packages/dsh-doctor/package.json)
- [packages/dsh-doctor/src/agent/service.ts](packages/dsh-doctor/src/agent/service.ts)
- [packages/dsh-doctor/src/agent/state.ts](packages/dsh-doctor/src/agent/state.ts)
- [packages/dsh-doctor/src/agent/supervisor.ts](packages/dsh-doctor/src/agent/supervisor.ts)
- [packages/dsh-doctor/src/cli.ts](packages/dsh-doctor/src/cli.ts)
- [packages/dsh-doctor/src/client/DoctorRecoveryConsole.tsx](packages/dsh-doctor/src/client/DoctorRecoveryConsole.tsx)
- [packages/dsh-doctor/src/client/HarnessSendDialog.tsx](packages/dsh-doctor/src/client/HarnessSendDialog.tsx)
- [packages/dsh-doctor/src/client/doctor-api.ts](packages/dsh-doctor/src/client/doctor-api.ts)
- [packages/dsh-doctor/src/client/doctor-controller.ts](packages/dsh-doctor/src/client/doctor-controller.ts)
- [packages/dsh-doctor/src/client/doctor-types.ts](packages/dsh-doctor/src/client/doctor-types.ts)
- [packages/dsh-doctor/src/client/doctor.module.css](packages/dsh-doctor/src/client/doctor.module.css)
- [packages/dsh-doctor/src/client/index.ts](packages/dsh-doctor/src/client/index.ts)
- [packages/dsh-doctor/src/client/locales.ts](packages/dsh-doctor/src/client/locales.ts)
- [packages/dsh-doctor/src/core/diagnose.ts](packages/dsh-doctor/src/core/diagnose.ts)
- [packages/dsh-doctor/src/core/inventory.ts](packages/dsh-doctor/src/core/inventory.ts)
- [packages/dsh-doctor/src/core/journal.ts](packages/dsh-doctor/src/core/journal.ts)
- [packages/dsh-doctor/src/core/lock.ts](packages/dsh-doctor/src/core/lock.ts)
- [packages/dsh-doctor/src/core/manifest.ts](packages/dsh-doctor/src/core/manifest.ts)
- [packages/dsh-doctor/src/core/paths.ts](packages/dsh-doctor/src/core/paths.ts)
- [packages/dsh-doctor/src/core/protocol.ts](packages/dsh-doctor/src/core/protocol.ts)
- [packages/dsh-doctor/src/core/recover.ts](packages/dsh-doctor/src/core/recover.ts)
- [packages/dsh-doctor/src/core/snapshot.ts](packages/dsh-doctor/src/core/snapshot.ts)
- [packages/dsh-doctor/src/core/transaction.ts](packages/dsh-doctor/src/core/transaction.ts)
- [packages/dsh-doctor/src/core/types.ts](packages/dsh-doctor/src/core/types.ts)
- [packages/dsh-doctor/src/index.ts](packages/dsh-doctor/src/index.ts)
- [packages/dsh-doctor/tests/agent-capsule.spec.ts](packages/dsh-doctor/tests/agent-capsule.spec.ts)
- [packages/dsh-doctor/tests/agent-service.spec.ts](packages/dsh-doctor/tests/agent-service.spec.ts)
- [packages/dsh-doctor/tests/agent-supervisor.spec.ts](packages/dsh-doctor/tests/agent-supervisor.spec.ts)
- [packages/dsh-doctor/tests/cli-entry.spec.ts](packages/dsh-doctor/tests/cli-entry.spec.ts)
- [packages/dsh-doctor/tests/cli-rollback.spec.ts](packages/dsh-doctor/tests/cli-rollback.spec.ts)
- [packages/dsh-doctor/tests/client-doctor-card.spec.tsx](packages/dsh-doctor/tests/client-doctor-card.spec.tsx)
- [packages/dsh-doctor/tests/core-journal-lock.spec.ts](packages/dsh-doctor/tests/core-journal-lock.spec.ts)
- [packages/dsh-doctor/tests/core-recover.spec.ts](packages/dsh-doctor/tests/core-recover.spec.ts)
- [packages/dsh-doctor/tests/core-snapshot.spec.ts](packages/dsh-doctor/tests/core-snapshot.spec.ts)
- [packages/dsh-doctor/tests/core-transaction.spec.ts](packages/dsh-doctor/tests/core-transaction.spec.ts)
- [packages/dsh-doctor/tests/host-auto-ensure.spec.ts](packages/dsh-doctor/tests/host-auto-ensure.spec.ts)
- [packages/dsh-doctor/tests/host-config.spec.ts](packages/dsh-doctor/tests/host-config.spec.ts)

</details>



The **Doctor** plugin (`@linxin666/dsh-doctor`) provides a transactional rescue mode for DeepSeek Harness (DSH) profiles. It is designed to detect failures in the DSH runtime and Web UI, manage rescue capsules, run diagnostic checks, and apply deterministic recovery procedures using isolated repair transactions with full observability and rollback support.

This page explains the comprehensive architecture, core implementation, and data flow of the Doctor system, detailing the components involved in diagnosing, inventorying, snapshotting, journaling, transactional recovery, and supervising processes. It covers the Doctor host plugin, CLI, supervisor child process, agent capsule, recovery console, and the mechanisms for atomic profile repair, lock management, and rollback.

---

## Overview

The Doctor plugin is a family of coordinated components focused on resilience and health restoration of user profiles in DSH. It operates as a layered architecture with these key parts:

| Component            | Execution Context                                  | Responsibilities                                                         |
|----------------------|---------------------------------------------------|-------------------------------------------------------------------------|
| Doctor Host Plugin   | Runs inside every protected DSH host              | Exposes loopback recovery API; reports startup & heartbeat status; collects browser failure reports. |
| Doctor Web Console   | Runs within the DSH Web UI                        | User-facing UI for monitoring system phases, protected profiles, incidents; executes diagnose, repair, rollback, and recovery actions. |
| Doctor Supervisor    | Runs as a bounded child process of the DSH host  | Monitors lifecycle events; classifies exits; manages circuit-breaking and rescue scheduling; interacts via IPC. |
| Doctor Launcher      | Runs each time `dsh` is invoked                   | Transparent proxy for DSH executable calls; runs legacy package migrations; monitors startup failures. |
| Rescue Capsule       | Isolated local directory on the machine           | Hosts pinned and immutable DSH runtime and Doctor versions; provides offline recovery environment immune to profile corruptions. |

Doctor coordinates to:

- Detect failures like startup crashes, heartbeat timeouts, Web UI failures, and browser white screens.
- Run robust deterministic repair transactions that never mutate live profiles directly.
- Support automatic snapshotting, candidate staging, isolated health gates, promotion, rollback, and journaling.
- Safely manage locking to prevent concurrent recovery operations.
- Facilitate upgrades, migration from legacy aggregate packages, and policy synchronization.
- Provide an operable CLI and a Web UI console for manual or automatic interventions.

Doctor is enabled by default on new installs and after Web UI updates, though users can explicitly disable it via settings. The system ensures indempotent reconciliations and safe updates without writing keys or secrets to logs.

Sources:  
`packages/dsh-doctor/package.json:1-101`  
`packages/dsh-doctor/README.md:1-123`  
`packages/dsh-doctor/README.zh.md:1-189`  
`packages/dsh-doctor/src/index.ts:1-86`  

---

## 1. Doctor Components: Mapping System Concepts to Code Entities

This diagram bridges the natural language components with the key code entities managing those components inside the Doctor plugin.

```mermaid
graph TD
  subgraph "Doctor Components"
    HostPlugin["Doctor Host Plugin<br/>(exposes /api/doctor/<br/>heartbeat, client failure reports)"]
    WebConsole["Doctor Web Console<br/>(UI plugin in Web GUI)"]
    SupervisorProc["Doctor Supervisor<br/>(child process, IPC server)"]
    Launcher["Doctor Launcher<br/>(transparent relay of dsh calls)"]
    RescueCapsule["Rescue Capsule<br/>(isolated local environment)"]
  end

  subgraph "Code Entities"
    ApplyFn["apply(ctx) in src/index.ts"]
    SupervisorClass["DoctorSupervisor in src/agent/supervisor.ts"]
    CLI["main() in src/cli.ts"]
    CapsuleProv["provisionCapsule() in src/agent/capsule.ts"]
    RoutesFn["makeDoctorRoutes() in src/host/routes.ts"]
    Heartbeat["startHeartbeat() in src/host/heartbeat.ts"]
    ClientAPI["SupervisorClient in src/host/client.ts"]
    RecoveryCore["recovery orchestration in src/core/recover.ts"]
  end

  HostPlugin ---|Mounts API| RoutesFn
  HostPlugin ---|Runs heartbeat| Heartbeat
  HostPlugin ---|Client IPC calls| ClientAPI
  WebConsole ---|UI & Actions| ApplyFn
  SupervisorProc ---|Implements supervisor logic| SupervisorClass
  Launcher ---|dsh call proxy| CLI
  RescueCapsule ---|Provisioning| CapsuleProv
  WebConsole ---|Dispatches| RecoveryCore
  SupervisorProc ---|Handles recovery state| RecoveryCore
  HostPlugin ---|Controls supervisor| SupervisorClass
  ApplyFn ---|Registers lifecycle and client| SupervisorClass
```

This illustrates the layered structure:  
- The host plugin applies middleware, exposes routes, sends heartbeats, and reports client failures.  
- The supervisor is executed as a separate process managing profile state, supervising `dsh` child runs, and scheduling repairs.  
- The CLI serves both supervisor launch and supervised `dsh` invocation, plus utility commands for snapshot/rollback/provision.  
- The rescue capsule handles local offline provisioning and isolated recovery attempts.  
- The recovery core contains snapshotting, diagnosis, repair transaction planning and execution.

Sources:  
`packages/dsh-doctor/src/index.ts:1-86`  
`packages/dsh-doctor/src/agent/supervisor.ts:1-118`  
`packages/dsh-doctor/src/cli.ts:1-119`  
`packages/dsh-doctor/src/agent/capsule.ts` (referenced, not shown)  
`packages/dsh-doctor/src/host/routes.ts` (referenced, not shown)  
`packages/dsh-doctor/src/host/heartbeat.ts` (referenced, not shown)  
`packages/dsh-doctor/src/host/client.ts` (referenced, not shown)  
`packages/dsh-doctor/src/core/recover.ts:1-154`  

---

## 2. Recovery Core: Snapshot, Diagnose, Plan, Stage, Promote, Rollback

The recovery core in `src/core/recover.ts` coordinates the entire transactional repair pipeline with a fail-safe approach:

- **Snapshot**: Captures the current profile state immutably for quick rollback.
- **Diagnose**: Analyzes profile status including loaded bundles, patch syntax, and failure reports.
- **Plan**: Computes a repair plan consisting of candidate patch file modifications or disables.
- **Stage**: Copies live profile into a staging area for isolated mutation.
- **Run gates**: Executes health checks (e.g., running `dsh` with special flags, HTTP probes) isolated from live environment.
- **Promote**: Atomically swaps staged candidate into the live profile directory and quarantines the old live copy.
- **Rollback**: Restores quarantined original profile on demand, undoing a promoted repair.

The process never mutates live profile files in-place before gate verification. Every step is journaled for crash recovery and forensic audits.

Inputs include the safe profile name, DSH executable path, injected filesystem, gate dependencies (process & HTTP clients), and clock functions.

### Key Functions and Interfaces

- `snapshotProfile(request: RecoveryRequest)`: Captures a profile snapshot.
- `diagnoseAndPlan(request: RecoveryRequest)`: Runs diagnostics and plans repairs, without applying changes.
- `repairProfile(request: RecoveryRequest)`: Runs the full repair transaction: stage → gates → promote, journaling every step.
- `rollbackTransaction(request: RecoveryRequest, txnId: string)`: Restores a previously promoted transaction.
- `createCandidateTransaction(deps: CandidateTransactionDeps)`: Creates transaction handles that manage state (`stage()`, `promote()`, `rollback()`, `commit()`).

### Transaction Object Lifecycle (from `src/core/transaction.ts`):

- `stage()` copies live profile to a staging directory.
- `promote()` moves the live profile to quarantine, replaces it with the staged candidate atomically.
- `rollback()` swaps the quarantined original back to live, discarding the promoted repair.
- `commit()` finalizes the promotion by deleting unneeded backups.
- `abort()` discards a staged candidate without promotion.

### File Layout for Candidate Transactions

- Live profile in: `/profiles/<profile>`
- Staging candidate in: `.doctor-staging/<profile>/<txnId>`
- Quarantine original in: `.quarantine/<profile>/<txnId>/original`
- Journal file log: `.dsh-doctor/journal.jsonl`

Sources:  
`packages/dsh-doctor/src/core/recover.ts:1-154`  
`packages/dsh-doctor/src/core/transaction.ts:1-150`  

---

## 3. Lock & Journal Management for Safe Concurrent Repairs

Doctor uses a lock manager to prevent overlapping repairs and ensures serialized recovery operations.

- Uses FS-based lock files under `.dsh-doctor/locks`.
- Implements a claim/rename protocol with atomic renames to declare lock ownership.
- Includes stale lock detection by checking process liveness (PID heartbeat).
- Supports heartbeat refreshes to extend lock validity.
- Lock acquisition can timeout with specific error codes if held by alive processes.

Journal functionality appends sequenced JSON lines to a durable file `.dsh-doctor/journal.jsonl`:

- Journals every transaction step (e.g., "stage", "promote", "rollback").
- Can tolerate partially corrupted lines and still continue.
- Provides replay functionality to resume after crashes or reboots.

Sources:  
`packages/dsh-doctor/src/core/lock.ts` (referenced)  
`packages/dsh-doctor/src/core/journal.ts` (referenced)  
`packages/dsh-doctor/tests/core-journal-lock.spec.ts:1-146`  

---

## 4. Supervisor: Lifecycle Monitoring, Incident Classification & Rescue Scheduling

The `DoctorSupervisor` class manages the background supervision process of DSH hosts:

- Runs as a child process of the host, bound by Unix socket or Windows named pipe.
- Maintains internal JSON state of profiles including their current phase, PID, runId, restartCount.
- Listens for IPC commands including heartbeats, launcher start/exit notices, policy changes, repair commands.
- Classifies exits into `exited`, `failed`, or `quarantined`, applying circuit breaking on crash loops.
- Records incidents such as boot failures, process crashes, heartbeat timeouts, and HTTP failures.
- Automatically triggers self-healing actions when a profile crashes multiple times during startup.
- Supports pausing, resuming, shutdown, and uninstall requests.
- Provides a token for secured IPC authentication.

The supervisor persists state in files under `.dsh-doctor/state/` and authenticates commands with a token file `.dsh-doctor/token`.

### Supervisor Lifecycle: Simplified Flow

```mermaid
flowchart TD
  A[Start Supervisor] --> B[Read persisted state + policy]
  B --> C[Create IPC server on doctor.socket]
  C --> D{Receive IPC request?}
  D -->|Heartbeat| E[Update profile phase/status]
  D -->|Launcher-start| F[Register profile: starting phase]
  D -->|Launcher-exit| G[Log exit; classify success or failure]
  D -->|Policy change| H[Update policy and profile managed flags]
  D -->|Pause / Resume| I[Set paused flag]
  G --> J{Failure count >= 2?}
  J -->|Yes| K[Set profile quarantined; open incident]
  J -->|No| L[Reset failure count]
  K --> M[If autoRepair enabled, schedule self-heal]
```

Sources:  
`packages/dsh-doctor/src/agent/supervisor.ts:1-118`  

---

## 5. Doctor CLI: Unified Entrypoint for Supervisor, Launch, Repair, Migration

The CLI entry point is `dsh-doctor` implemented in `src/cli.ts`, which exposes commands for doctor operations:

| Command                    | Purpose                                  |
|----------------------------|------------------------------------------|
| `supervisor [--parent-pid]`| Runs the DoctorSupervisor process.       |
| `launch [dsh args...]`      | Launches `dsh` under supervision, watching failures. |
| `status`                   | Prints supervisor status JSON snapshot.  |
| `provision [profile]`      | Creates or refreshes the rescue capsule. |
| `migrate [profile]`        | Runs deterministic migration from legacy aggregate packages. |
| `diagnose [profile]`       | Runs diagnosis and plans repair, no writes. |
| `repair [profile] --allow-live` | Runs staged transactional repair with gated promote. |
| `snapshot [profile]`       | Captures profile snapshot.                |
| `rollback <txnId>`         | Restores a promoted transaction by ID.   |
| `service-uninstall`        | Removes legacy OS service registration.  |

The CLI uses supervisor IPC to check the current state and decides whether to auto-migrate or retry operations. Commands generally resolve into calls into the recovery core or agent supervisor modules.

Sources:  
`packages/dsh-doctor/src/cli.ts:1-119`  

---

## 6. Web Console & Host Plugin: Settings, Routes, Policy Sync, Heartbeat, Client API

The Doctor host plugin runs inside each DSH host as a middleware:

- Registers REST routes under `/api/doctor/*` exposed locally.
- Schedules regular heartbeats reporting profile health status to the supervisor.
- Provides endpoints for triggering diagnose, repair, snapshot, rollback, and fetching incidents.
- Uses `SupervisorClient` for IPC communication with the supervisor process.
- Synchronizes configuration policy (`enabled`, `fullProtection`, `autoRepair`, `autoMigrate`) to persist on disk and forward to supervisor.
- Starts heartbeat logic with configurable intervals; on heartbeat failure, attempts to restart supervisor.
- Supports enabling/disabling recovery mode without uninstalling; auto-suppresses intervention upon disable.
- Integrates with the settings system to expose user controls in the Web UI plugin card.

The Web UI and host plugin codebases connect tightly to provide continuous monitoring, diagnostic action dispatch, and automated and manual recovery workflows.

Sources:  
`packages/dsh-doctor/src/index.ts:1-86`  
`packages/dsh-doctor/src/client/locales.ts:1-172` (UI text)  

---

## 7. Data Flow Through a Repair Operation

```mermaid
sequenceDiagram
  participant User as User via Web Console
  participant WebUI as Doctor Web Console
  participant Host as Doctor Host Plugin
  participant Supervisor as Doctor Supervisor Process
  participant Fs as Filesystem & Rescue Capsule
  participant DSH as DSH Runtime

  User->>WebUI: Triggers "Diagnose" or "Repair"
  WebUI->>Host: API call /api/doctor/diagnose or repair
  Host->>Supervisor: IPC call for recovery operation
  Supervisor->>Fs: Creates snapshot, runs diagnose logic
  Fs->>Supervisor: Snapshot manifest, diagnostics results
  Supervisor->>DSH: Run isolation gates (spawn dsh --dump-config, HTTP probes)
  DSH->>Supervisor: Gate pass/fail results
  alt Gates succeed
    Supervisor->>Fs: Stage candidate transaction
    Supervisor->>Fs: Promote candidate (quarantine live profile)
    Supervisor->>Fs: Commit transaction journal
    Supervisor->>Host: Report success and new status
    Host->>WebUI: Report repair success
  else Gates fail
    Supervisor->>Fs: Abort candidate, leave live untouched
    Supervisor->>Host: Report failure and diagnostics
    Host->>WebUI: Report failure
  end
```

This process preserves live profile integrity by never mutating it before gate approval, supports atomic swap semantics, maintains detailed logs for observability, and offers rollback of promoted transactions.

Sources:  
`packages/dsh-doctor/src/core/recover.ts:1-154`  
`packages/dsh-doctor/src/core/transaction.ts:1-150`  
`packages/dsh-doctor/src/agent/supervisor.ts:1-118`  

---

## 8. Summary of Key Classes, Interfaces, and Files

| Symbol / File                | Role / Purpose                                        |
|-----------------------------|-----------------------------------------------------|
| `DoctorSupervisor` (`agent/supervisor.ts`) | Supervises DSH host lifecycle, incident logging, and rescue scheduling. |
| `createCandidateTransaction` (`core/transaction.ts`) | Manages transactional staging, promote, rollback, and commit. |
| `snapshotProfile` / `diagnoseAndPlan` / `repairProfile` (`core/recover.ts`) | Snapshot, analyze, plan, and repair profiles with gate checks. |
| `startHeartbeat` (`host/heartbeat.ts`)    | Sends regular heartbeat pings from host to supervisor. |
| `makeDoctorRoutes` (`host/routes.ts`)     | Mounts recovery API endpoints in the host webserver. |
| `SupervisorClient` (`host/client.ts`)     | IPC client for communicating with supervisor. |
| `main()` (`cli.ts`)                        | Doctor CLI entrypoint for all commands. |
| `provisionCapsule` (`agent/capsule.ts`)  | Prepares isolated local capsule with pinned runtime. |
| `lock.ts`, `journal.ts` (`core/`)         | Implements concurrency control and operation journaling. |
| `doctorPaths` (`agent/paths.ts`)          | Defines folder layout and paths for Doctor data stores. |

---

## 9. Conclusion

The Doctor plugin is a robust, deeply integrated subsystem within the DSH ecosystem that provides automated detection and recovery from failures at multiple levels of the runtime and plugin stack. It balances maximal safety with automated resilience by:

- Strict transactional repair concepts that never mutate live profiles without isolated validation.
- Comprehensive failure classification and circuit breaking at the supervisor level.
- Machine-local rescue capsules preserving immutable runtime snapshots.
- User-facing diagnostic and repair actions accessible via Web UI and CLI.
- Non-disruptive enable/disable flows, idempotent reconciliations, and seamless upgrades.

Its layered design and deterministic workflows allow profiles to recover transparently from common corruption scenarios, plugin misconfigurations, and runtime crashes, dramatically improving user experience and system reliability.

---

# Appendix: Additional Mermaid Diagram - Bridging CLI and Recovery Core

```mermaid
graph TB
  CLI[main() in src/cli.ts] -->|Calls| RecoveryCore["repairProfile() diagnoseAndPlan() snapshotProfile() rollbackTransaction() in src/core/recover.ts"]
  CLI -->|Runs| SupervisorClass[DoctorSupervisor in src/agent/supervisor.ts]
  CLI -->|Runs| CapsuleProv[provisionCapsule() in src/agent/capsule.ts]
  CLI -->|Runs| Migration[migrateLegacyAggregate() in src/agent/migrate.ts]
  SupervisorClass -->|Uses| RecoveryCore
  SupervisorClass -->|Persists| StateFiles[".dsh-doctor/state/*.json"]
  RecoveryCore -->|Reads/Writes| Fs["Profile filesystem, staging, quarantine"]
```

This clarifies how the CLI acts as the unified controller invoking components for various recovery and provisioning purposes.

---

# References

- `packages/dsh-doctor/package.json`  
- `packages/dsh-doctor/README.md`  
- `packages/dsh-doctor/README.zh.md`  
- `packages/dsh-doctor/src/core/recover.ts`  
- `packages/dsh-doctor/src/core/transaction.ts`  
- `packages/dsh-doctor/src/agent/supervisor.ts`  
- `packages/dsh-doctor/src/cli.ts`  
- `packages/dsh-doctor/src/index.ts`  
- `packages/dsh-doctor/src/client/locales.ts`  
- `packages/dsh-doctor/tests/core-journal-lock.spec.ts`

---

# Page: Plugin Manager

# Plugin Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-09-10-plugin-manager-collapsible-children.md](.agents/notes/implemented/feature/2026-09-10-plugin-manager-collapsible-children.md)
- [.agents/notes/implemented/feature/2026-09-10-plugin-manager-collapsible-children.zh.md](.agents/notes/implemented/feature/2026-09-10-plugin-manager-collapsible-children.zh.md)
- [docs/archive/pr-evidence/issue-876/plugin-manager.png](docs/archive/pr-evidence/issue-876/plugin-manager.png)
- [packages/dsh-i18n/src/client/ru/plugin-manager.ts](packages/dsh-i18n/src/client/ru/plugin-manager.ts)
- [packages/dsh-pet/tests/pet-section.spec.tsx](packages/dsh-pet/tests/pet-section.spec.tsx)
- [packages/dsh-plugin-manager/README.i18n.yaml](packages/dsh-plugin-manager/README.i18n.yaml)
- [packages/dsh-plugin-manager/README.md](packages/dsh-plugin-manager/README.md)
- [packages/dsh-plugin-manager/README.zh.md](packages/dsh-plugin-manager/README.zh.md)
- [packages/dsh-plugin-manager/src/client/PluginManagerTab.tsx](packages/dsh-plugin-manager/src/client/PluginManagerTab.tsx)
- [packages/dsh-plugin-manager/src/client/index.ts](packages/dsh-plugin-manager/src/client/index.ts)
- [packages/dsh-plugin-manager/src/client/locales.ts](packages/dsh-plugin-manager/src/client/locales.ts)
- [packages/dsh-plugin-manager/src/client/plugin-manager.module.css](packages/dsh-plugin-manager/src/client/plugin-manager.module.css)
- [packages/dsh-plugin-manager/src/core/version.ts](packages/dsh-plugin-manager/src/core/version.ts)
- [packages/dsh-plugin-manager/src/host/gateway.ts](packages/dsh-plugin-manager/src/host/gateway.ts)
- [packages/dsh-plugin-manager/src/host/profile.ts](packages/dsh-plugin-manager/src/host/profile.ts)
- [packages/dsh-plugin-manager/src/host/routes.ts](packages/dsh-plugin-manager/src/host/routes.ts)
- [packages/dsh-plugin-manager/src/host/rows.ts](packages/dsh-plugin-manager/src/host/rows.ts)
- [packages/dsh-plugin-manager/src/host/state.ts](packages/dsh-plugin-manager/src/host/state.ts)
- [packages/dsh-plugin-manager/tests/PluginManagerTab.spec.tsx](packages/dsh-plugin-manager/tests/PluginManagerTab.spec.tsx)
- [packages/dsh-plugin-manager/tests/gateway-jobs.spec.ts](packages/dsh-plugin-manager/tests/gateway-jobs.spec.ts)
- [packages/dsh-plugin-manager/tests/gateway.spec.ts](packages/dsh-plugin-manager/tests/gateway.spec.ts)
- [packages/dsh-plugin-manager/tests/mode.spec.ts](packages/dsh-plugin-manager/tests/mode.spec.ts)
- [packages/dsh-plugin-manager/tests/profile.spec.ts](packages/dsh-plugin-manager/tests/profile.spec.ts)
- [packages/dsh-plugin-manager/tests/protocol.spec.ts](packages/dsh-plugin-manager/tests/protocol.spec.ts)
- [packages/dsh-plugin-manager/tests/rows.spec.ts](packages/dsh-plugin-manager/tests/rows.spec.ts)
- [packages/dsh-plugin-manager/tests/service.spec.ts](packages/dsh-plugin-manager/tests/service.spec.ts)
- [packages/dsh-plugin-manager/tests/set-enabled.spec.ts](packages/dsh-plugin-manager/tests/set-enabled.spec.ts)
- [packages/dsh-plugin-manager/tests/update-route.spec.ts](packages/dsh-plugin-manager/tests/update-route.spec.ts)
- [packages/dsh-plugin-manager/tests/version.spec.ts](packages/dsh-plugin-manager/tests/version.spec.ts)
- [packages/dsh-task-board/tests/tag-view.spec.tsx](packages/dsh-task-board/tests/tag-view.spec.tsx)

</details>



The Plugin Manager in the dsh-web ecosystem hosts essential routes and UI components to manage installed plugins within a DSH profile. It provides capabilities for listing plugins, enabling or disabling them on the next application start, installing and uninstalling plugins via npm or git specifications, checking for updates with semantic version constraints, handling plugin update conflicts, and surfacing plugin boot failures for repair. The Plugin Manager supports dual transport channels—an official loopback RPC channel when available and a fallback HTTP gateway invoking the `dsh plugin` CLI otherwise.

This page details the Plugin Manager's architecture, implementation, data flows, key classes and functions, and the version gating logic that ensures compatibility between plugins and the running DSH host version.

---

## 1. Purpose and Scope

The Plugin Manager hosts the backend routes, state management, and the client UI tab (`PluginManagerTab`) for user-facing plugin management in the DSH Web GUI. It enables:

- **Plugin Inventory Listing**: Reads installed plugins from the profile's `package.json`, their node_modules metadata, and union with `cordis.patch.yml` profile patch rows.
- **Plugin Installation and Removal**: Runs install/removal jobs by spawning the official `dsh plugin --profile <name> add|remove` CLI process, as the canonical write path in single-writer fashion.
- **Enable/Disable Toggle**: Writes explicit `disabled` override rows in the patch file to flip next-start enablement.
- **Update Checking and Applying**: Validates and applies plugin updates from the npm registry, gating based on declared minimum DSH engine versions.
- **Legacy Migration**: Translates deprecated aggregate packages (`@linxin666/dsh-web-ui-all`) into new equivalents (`@linxin666/dsh-web-all`) with transactional installs.
- **Conflict and Failure Handling**: Diffs around install/uninstall actions to surface conflicts, with undo and "ask the agent to fix" repair options. Renders plugin boot-failure rings where supported.
- **UI**: Provides the `PluginManagerTab` React component, interfacing with the routes or official installer RPC for dual-channel operation, showing installed plugins, progress, conflicts, and repair affordances.

Supports both "official installer" enabled runtimes (DSHCode desktop, checkout web) via RPC calls, and npm-published runtimes with no installer services using the CLI-backed HTTP gateway and patch editing for enablement.

---

## 2. Hosted Routes and Gateway

### 2.1 Route Surface and Loopback Fence

The HTTP routes reside in [src/host/routes.ts:1-152](). These routes are fenced behind a loopback origin guard consistent with the official installer tab: only requests from loopback IPs with proper Host and Origin headers are permitted. This protects the environment from LAN or remote browsers running the GUI.

The prefix for all routes is `/api/plugin-manager`.

### 2.2 Core Routes

The main gateway routes implemented include:

- **List Installed Plugins** - enumerates installed plugins from the profile metadata, patch overrides, and node_modules manifests.
- **Install Plugin** - triggers a CLI-backed install job of an npm or git package spec.
- **Uninstall Plugin** - triggers a CLI-backed removal job.
- **Update Plugin** - runs an install job targeting a specific version (update).
- **Set Enablement** - writes or removes explicit `disabled` patch rows toggling the next-start enablement of a plugin or its child rows.
- **Check Updates** - fetches latest versions from registries, compares with installed versions, and performs compatibility version gating.
- **Boot Failures** - exposure of plugin boot failure ring with message, stack, and repair options.
- **Safe Mode Toggle** - toggles a safe mode state preventing plugin loading.

### 2.3 CLI Gateway for Mutations

On runtimes lacking official installer services, the host spawns the official `dsh` CLI for installs/removals as a single writer. This is implemented inside the `CliGateway` class in [src/host/gateway.ts:2-151]() which manages:

- Spawning the CLI with sanitized specs to avoid shell injection.
- Job state tracking by ID, phase, output, and resulting patch diffs.
- Capturing the patch file's layer snapshot before and after mutation.
- Filtering out duplicate mounts to guard against double loading.
- Translating legacy aggregate migrations into transactional sequences.
- Enforcing timeouts and limits on CLI job duration.

The gateway also exposes APIs for polling job states and querying the last install's conflict ledger for UI conflict diff presentation.

### 2.4 Patch Row Editing for Enablement Overrides

Enable-disable operations write profile patch layer override rows for plugin IDs using YAML AST manipulation utilities in [src/host/rows.ts:1-168]():

- Parsing the `cordis.patch.yml` YAML array, preserving comments.
- Detecting bare rows by ID and creating or removing `{ id, disabled: true }` override entries.
- Writing the patch atomically with backup and tmp file renames.
- Managing "bundle patch" files shipped by aggregate plugins that claim multiple entry rows.
- Resolving enablement by combining patch overrides and package defaults, to calculate the effective next-start enablement flag.

### 2.5 State Representation of Installed Plugins

The listing logic exists in [src/host/state.ts:1-157](), which reads the installed plugins state by:

- Reading the profile's `package.json` dependencies and `dsh.profile.bundles` array.
- Loading each bundle's `cordis.patch.yml` bundle patch to claim multiple entry rows with their own IDs.
- Reading enablement override rows from the patch to build a map of enabled/disabled states.
- Constructing a `InstalledPluginItem` for each installed package, listing children rows for aggregates.
- Marking certain internal IDs (`LOCKED_ENTRY_IDS`) as protected from disablement.
- Returning a snapshot with the full list plus the patch layer snapshot for conflict diffing.

This central state is used by routes and the UI tab to show the current plugin inventory, enable states, versions, and child expanded rows.

---

## 3. PluginManagerTab UI

The `PluginManagerTab` React component is the main user interface for plugin management in the web GUI, defined in [src/client/PluginManagerTab.tsx:1-162]().

### 3.1 UI Features

- Displays an install input box accepting npm or git plugin specs.
- Lists currently installed plugins with:
  - Next-start enable/disable toggles per plugin and aggregate children.
  - Display of version and source badge (npm, git).
  - Update check buttons showing compatibility constraints.
  - Uninstall buttons with confirmation.
  - Plugin boot-failure blocks with repair/initiate conversations.
- Displays built-in product switches if present.
- Shows install conflict diffs (control changes) with undo and repair affordances.
- Displays plugin update progress stages and percentages.
- Loopback-only notices when invoked from non-local browsers.
- Safe mode state banners with toggle actions.
- All changes are routed to either an official installer RPC or the gateway host routes transparently.
- Install/removal/update jobs run asynchronously with UI status.
- Collapsible aggregate child plugin lists summarize multiple family rows.

### 3.2 React Component State & Hooks

- Internal hooks track `view` state with loading, ready (with plugin list), or error states.
- Busy actions for install/update/uninstall/check steps to disable UI during operations.
- Confirmed uninstall targets with modals.
- Conflict and failure repair message builders integrated.
- Localization support for all UI strings.
- Subscribe to `onChange` events from service to refresh plugin list.
  
### 3.3 Cordis Injection

The tab consumes a shared Cordis service face, `pluginManager`, injected into the React context for the runtime, providing methods:

- `list()`
- `install(spec)`
- `update(id)`
- `uninstall(id)`
- `status()`
- `failures()`
- `setEnabled(id, enabled)`
- `checkUpdates()`
- `setSafeMode(enabled)`
- `repairPlugin(root, message)`
- `controlsList()`
- `controlsSetEnabled(id, enabled)`

This decouples the UI from the route transport mechanism and enables seamless fallback between official installer RPC or gateway CLI mode.

---

## 4. Version Logic and Compatibility Gating

### 4.1 Runtime Version Probe

The running DSH host version is probed by spawning `dsh --version` (or skipped if CLI unavailable). This is done with bounded timeouts and output size limits, and results cached with TTL to avoid excessive spawning [src/host/routes.ts:95-134]().

### 4.2 Registry Manifest Check

Update checks read the latest version manifest (`/<package_name>/latest`) from the npm registry to retrieve the remote version along with `dsh` and `engines` compatibility fields [src/host/routes.ts:84-93]().

### 4.3 Minimum DSH Version Enforcement

If the manifest declares a minimum DSH engine version (`dsh.engines.dsh` or fallback to top-level `engines.dsh`), the Plugin Manager disables the update button if the host version is below that requirement.

The host update route returns HTTP 412 Precondition Failed if the running DSH host does not meet the package requirements, preventing unsafe installs [src/host/routes.ts:15-20, 16-17]().

---

## 5. Data Flow Overview

```mermaid
flowchart LR
  subgraph BrowserSide
    UI[PluginManagerTab UI]
    CordisService[pluginManager Cordis Face]
  end

  subgraph HostSide
    Gateway[HTTP Gateway (routes.ts)]
    CliGateway[CLI Gateway (gateway.ts)]
    ProfileFiles[Profile package.json & cordis.patch.yml]
    NodeModules[Installed node_modules Metadata]
  end

  UI -- calls --> CordisService
  CordisService -- loopback? -->|Yes| Gateway
  CordisService -- loopback? -->|No, with official channels| OfficialRPC(Official Installer RPC)
  Gateway --> CliGateway
  CliGateway --> ProfileFiles
  ProfileFiles --> NodeModules
  Gateway --> ProfileFiles
  Gateway --> NodeModules
```

**Description:**

- The UI calls the injected Cordis service API.
- Cordis routes calls through official installer RPC if available.
- Otherwise, calls the local HTTP gateway enforcing loopback origin.
- Mutations (install/uninstall/update) call the CLI gateway which spawns the CLI to modify the profile files.
- Profile package.json and patch files represent the source of truth for installed plugins and enable states.
- The node_modules directory metadata enriches version and claim information.
  
Sources: [src/client/PluginManagerTab.tsx:1-162](), [src/host/routes.ts:1-152](), [src/host/gateway.ts:1-151](), [src/host/state.ts:1-157]()

---

## 6. Key Classes and Functions

### 6.1 `CliGateway` (src/host/gateway.ts)

- Manages spawn and lifecycle of CLI jobs: install, remove, update, migrate.
- Tracks job states with phases: running, done, error.
- Captures snapshots before and after CLI mutations for conflict detection.
- Enforces unsafe spec rejection to avoid shell injection ([src/host/gateway.ts:39-50]()).
- Implements retries and timeouts on CLI operations.

### 6.2 `makeGatewayRoutes(deps: GatewayRouteDeps): WebRoute[]` (src/host/routes.ts)

- Constructs HTTP route handlers, supplying dependencies including profile facts, CLI gateway instance, and optional test seams.
- Enforces the loopback origin guard.
- Provides route handlers for list, install, uninstall, update, set-enabled, failures, safe mode toggle, and update checks with version gating.
  
### 6.3 `writePatchAtomic(patchPath: string, text: string): Promise<void>` (src/host/rows.ts)

- Atomically writes the profile patch file, creating a timestamped backup and employing a write-then-rename strategy.

### 6.4 `rowDefaultEnabledOf(patchText: string): Map<string, boolean>` (src/host/rows.ts)

- Parses a bundle patch for explicit enablement defaults per entry ID, detecting any inactive-by-default family rows.

### 6.5 `buildPluginRow()` (src/host/state.ts)

- Builds an `InstalledPluginItem` for one installed plugin, resolving version and enablement states.
- Unfolds aggregates into children with individual enable switches (but single uninstall on the whole package).
- Applies locked entry ID protection rules.

### 6.6 `PluginManagerTab` React component (src/client/PluginManagerTab.tsx)

- Main UI component rendering the plugin list, install form, update controls, enable toggles, conflict diffs, and failure blocks.
- Maintains local state of plugin list, progress, failures, busy operations.
- Handles user interactions and calls into injected service methods.

---

## 7. Plugin Row Enable-Disable Logic

The Plugin Manager controls next-start enablement of plugins by managing `disabled` override rows in the profile patch. This overlays on top of bundles' own enablement defaults.

- Protected IDs (e.g., the plugin manager itself and the aggregate compatibility row) are immune to disablement.
- Enable state per row ID is computed as: `user override` (existence of explicit disabled row) wins → `bundle patch default` → enabled by default.
- Enabling a currently disabled row writes an explicit override `disabled: false` row to negate the bundle default.
- Disabling writes a `disabled: true` override row.
- Removing override rows returns enablement to the bundle or default state.
- Families (aggregate packages) show expandable child rows, each with independent enablement flags.
- Aggregate child uninstall remains atomic on the aggregate package itself to avoid partial package states.

This logic is implemented and tested in [src/host/rows.ts:60-160](), [src/host/state.ts:20-157]().

---

## 8. Legacy Migration Handling

The Plugin Manager detects the legacy aggregate package `@linxin666/dsh-web-ui-all` and converts its update operation into a transactional migrate job that:

- Uninstalls the legacy aggregate.
- Installs the new aggregate package `@linxin666/dsh-web-all` locked at a precise version.
- Restores the profile bundle layer order.
  
This migration is orchestrated within the CLI gateway job logic ensuring atomicity.

---

## 9. Summary of Important File Roles

| Path                                      | Role                                                    |
|-------------------------------------------|---------------------------------------------------------|
| `src/host/routes.ts`                       | Hosts HTTP gateway routes, loopback guards, version probe|
| `src/host/gateway.ts`                      | CLI-backed mutation job management, spawn CLI processes  |
| `src/host/rows.ts`                         | Patch file parsing/manipulation and enablement row logic |
| `src/host/state.ts`                        | Building plugin inventory from profile & patch data      |
| `src/client/PluginManagerTab.tsx`          | React-based Plugin Manager UI tab                         |
| `README.md` & `README.zh.md`               | Feature overview, usage, and architecture notes           |

---

## 10. Code/Entity Bridging Diagrams

### 10.1 Plugin Manager Gateway Routes and Dependencies

```mermaid
graph TD
  A["Browser UI calls"] --> B["pluginManager Cordis face"]
  B --> C["makeGatewayRoutes(deps)"]
  C --> D["CliGateway instance"]
  C --> E["ProfileFacts (paths to profileDir, patchPath)"]
  C --> F["fetchRegistryManifest()"]
  C --> G["probeDshVersion()"]
  D --> H["Spawn dsh CLI commands"]
  E --> I["Read package.json and cordis.patch.yml"]
  I --> J["YAML Patch parsing (parsePatch, writePatchAtomic)"]
  J --> K["Override rows: {id, disabled}"]
  K --> L["Enable/disable state resolution (rowDefaultEnabledOf)"]
```

Sources: [src/host/routes.ts:1-152](), [src/host/gateway.ts:1-151](), [src/host/rows.ts:1-132](), [src/host/state.ts:1-157]()

---

### 10.2 PluginManagerTab UI Interaction and State Flow

```mermaid
graph LR
  UI["PluginManagerTab React component"]
  UI -->|list/install/update/uninstall/setEnabled/etc.| Service["pluginManager Cordis face"]
  Service -->|call| Connector["Official RPC or HTTP Gateway routes"]
  Connector -->|executes| GatewayLogic["CliGateway or Official installer"]
  GatewayLogic -->|modifies| ProfileFiles["package.json & cordis.patch.yml"]
  ProfileFiles -->|read| State["buildPluginRow and plugin list state"]
  State -->|snapshot| UI
  UI -->|show| ConflictLedger["Conflict diffs & repair messages"]
  UI -->|show| FailureRing["Plugin boot failures and repair affordances"]
```

Sources: [src/client/PluginManagerTab.tsx:1-162](), [src/host/gateway.ts:1-151](), [src/host/routes.ts:1-152](), [src/host/state.ts:1-157]()

---

## 11. Conclusion

The Plugin Manager is a feature-rich, dual-mode plugin lifecycle management subsystem for dsh-web profiles, relying on guarded local routes, spawning official CLI commands as single writers, authoritative patch editing for enablement state, and advanced update/version gating. It surfaces a comprehensive UI tab featuring install, update, enable/disable, and conflict repair flows integrated into official components. The system carefully integrates aggregate bundles with per-family-child toggle semantics, compatibility enforcement, legacy migration, and robust failure handling.

The modular design splits responsibilities cleanly between route hosting, CLI job management, patch file manipulation, state assembly, and React presentation layers.

---

# References/Sources

- `packages/dsh-plugin-manager/src/host/routes.ts:1-152`  
- `packages/dsh-plugin-manager/src/host/gateway.ts:1-151`  
- `packages/dsh-plugin-manager/src/host/rows.ts:1-168`  
- `packages/dsh-plugin-manager/src/host/state.ts:1-157`  
- `packages/dsh-plugin-manager/src/client/PluginManagerTab.tsx:1-162`  
- `packages/dsh-plugin-manager/README.md:1-66`  
- `packages/dsh-plugin-manager/README.zh.md:1-94`

---

# Page: Session Archive, Session ID, Usage & Skill Explorer

# Session Archive, Session ID, Usage & Skill Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-31-session-archive-followup-fixes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-08-31-session-archive-followup-fixes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-08-31-session-archive-followup-fixes.md](.agents/notes/implemented/bug-fix/2026-08-31-session-archive-followup-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-08-31-session-archive-followup-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-08-31-session-archive-followup-fixes.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-01-session-archive-node22-test-env.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-01-session-archive-node22-test-env.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-01-session-archive-node22-test-env.md](.agents/notes/implemented/bug-fix/2026-09-01-session-archive-node22-test-env.md)
- [.agents/notes/implemented/bug-fix/2026-09-01-session-archive-node22-test-env.zh.md](.agents/notes/implemented/bug-fix/2026-09-01-session-archive-node22-test-env.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-01-session-archive-token-contract-ui.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-01-session-archive-token-contract-ui.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-01-session-archive-token-contract-ui.md](.agents/notes/implemented/bug-fix/2026-09-01-session-archive-token-contract-ui.md)
- [.agents/notes/implemented/bug-fix/2026-09-01-session-archive-token-contract-ui.zh.md](.agents/notes/implemented/bug-fix/2026-09-01-session-archive-token-contract-ui.zh.md)
- [.agents/notes/implemented/feature/2026-09-08-skill-explorer-panel-search.md](.agents/notes/implemented/feature/2026-09-08-skill-explorer-panel-search.md)
- [.agents/notes/implemented/feature/2026-09-08-skill-explorer-panel-search.zh.md](.agents/notes/implemented/feature/2026-09-08-skill-explorer-panel-search.zh.md)
- [.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.i18n.yaml](.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.md](.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.md)
- [.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.zh.md](.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.zh.md)
- [docs/screenshots/35-usage-token-bank.webp](docs/screenshots/35-usage-token-bank.webp)
- [packages/dsh-i18n/src/client/ru/session-archive.ts](packages/dsh-i18n/src/client/ru/session-archive.ts)
- [packages/dsh-i18n/src/client/ru/skill-explorer.ts](packages/dsh-i18n/src/client/ru/skill-explorer.ts)
- [packages/dsh-i18n/src/client/ru/usage.ts](packages/dsh-i18n/src/client/ru/usage.ts)
- [packages/dsh-market/package.json](packages/dsh-market/package.json)
- [packages/dsh-session-archive/src/client/Select.tsx](packages/dsh-session-archive/src/client/Select.tsx)
- [packages/dsh-session-archive/src/client/SessionArchiveCard.tsx](packages/dsh-session-archive/src/client/SessionArchiveCard.tsx)
- [packages/dsh-session-archive/src/client/archive-store.ts](packages/dsh-session-archive/src/client/archive-store.ts)
- [packages/dsh-session-archive/src/client/archive.module.css](packages/dsh-session-archive/src/client/archive.module.css)
- [packages/dsh-session-archive/src/client/dialogs.tsx](packages/dsh-session-archive/src/client/dialogs.tsx)
- [packages/dsh-session-archive/src/client/locales.ts](packages/dsh-session-archive/src/client/locales.ts)
- [packages/dsh-session-archive/src/core/cascade.ts](packages/dsh-session-archive/src/core/cascade.ts)
- [packages/dsh-session-archive/src/core/selection.ts](packages/dsh-session-archive/src/core/selection.ts)
- [packages/dsh-session-archive/src/core/types.ts](packages/dsh-session-archive/src/core/types.ts)
- [packages/dsh-session-archive/src/host/inventory.ts](packages/dsh-session-archive/src/host/inventory.ts)
- [packages/dsh-session-archive/src/host/janitor.ts](packages/dsh-session-archive/src/host/janitor.ts)
- [packages/dsh-session-archive/src/host/routes.ts](packages/dsh-session-archive/src/host/routes.ts)
- [packages/dsh-session-archive/src/host/workspace-store.ts](packages/dsh-session-archive/src/host/workspace-store.ts)
- [packages/dsh-session-archive/tests/cascade.spec.ts](packages/dsh-session-archive/tests/cascade.spec.ts)
- [packages/dsh-session-archive/tests/inventory.spec.ts](packages/dsh-session-archive/tests/inventory.spec.ts)
- [packages/dsh-session-archive/tests/janitor.spec.ts](packages/dsh-session-archive/tests/janitor.spec.ts)
- [packages/dsh-session-archive/tests/ledger.spec.ts](packages/dsh-session-archive/tests/ledger.spec.ts)
- [packages/dsh-session-archive/tests/routes.spec.ts](packages/dsh-session-archive/tests/routes.spec.ts)
- [packages/dsh-session-archive/tests/selection.spec.ts](packages/dsh-session-archive/tests/selection.spec.ts)
- [packages/dsh-session-id/package.json](packages/dsh-session-id/package.json)
- [packages/dsh-skill-explorer/AGENTS.md](packages/dsh-skill-explorer/AGENTS.md)
- [packages/dsh-skill-explorer/README.i18n.yaml](packages/dsh-skill-explorer/README.i18n.yaml)
- [packages/dsh-skill-explorer/README.md](packages/dsh-skill-explorer/README.md)
- [packages/dsh-skill-explorer/README.zh.md](packages/dsh-skill-explorer/README.zh.md)
- [packages/dsh-skill-explorer/src/client/SkillPanel.tsx](packages/dsh-skill-explorer/src/client/SkillPanel.tsx)
- [packages/dsh-skill-explorer/src/client/api.ts](packages/dsh-skill-explorer/src/client/api.ts)
- [packages/dsh-skill-explorer/src/client/locales.ts](packages/dsh-skill-explorer/src/client/locales.ts)
- [packages/dsh-skill-explorer/src/client/skill-filter.ts](packages/dsh-skill-explorer/src/client/skill-filter.ts)
- [packages/dsh-skill-explorer/src/client/skill-panel.module.css](packages/dsh-skill-explorer/src/client/skill-panel.module.css)
- [packages/dsh-skill-explorer/src/collect.ts](packages/dsh-skill-explorer/src/collect.ts)
- [packages/dsh-skill-explorer/src/frontmatter.ts](packages/dsh-skill-explorer/src/frontmatter.ts)
- [packages/dsh-skill-explorer/src/index.ts](packages/dsh-skill-explorer/src/index.ts)
- [packages/dsh-skill-explorer/src/routes.ts](packages/dsh-skill-explorer/src/routes.ts)
- [packages/dsh-skill-explorer/tests/access.spec.ts](packages/dsh-skill-explorer/tests/access.spec.ts)
- [packages/dsh-skill-explorer/tests/collect.spec.ts](packages/dsh-skill-explorer/tests/collect.spec.ts)
- [packages/dsh-skill-explorer/tests/host-apply.spec.ts](packages/dsh-skill-explorer/tests/host-apply.spec.ts)
- [packages/dsh-skill-explorer/tests/panel.spec.tsx](packages/dsh-skill-explorer/tests/panel.spec.tsx)
- [packages/dsh-skill-explorer/tests/routes.spec.ts](packages/dsh-skill-explorer/tests/routes.spec.ts)
- [packages/dsh-skill-explorer/vitest.setup.ts](packages/dsh-skill-explorer/vitest.setup.ts)
- [packages/dsh-usage/README.i18n.yaml](packages/dsh-usage/README.i18n.yaml)
- [packages/dsh-usage/README.md](packages/dsh-usage/README.md)
- [packages/dsh-usage/README.zh.md](packages/dsh-usage/README.zh.md)
- [packages/dsh-usage/src/client/UsageSectionCard.tsx](packages/dsh-usage/src/client/UsageSectionCard.tsx)
- [packages/dsh-usage/src/client/locales.ts](packages/dsh-usage/src/client/locales.ts)
- [packages/dsh-usage/src/client/voucher.ts](packages/dsh-usage/src/client/voucher.ts)
- [packages/dsh-usage/src/core/types.ts](packages/dsh-usage/src/core/types.ts)
- [packages/dsh-usage/src/host/usage-service.ts](packages/dsh-usage/src/host/usage-service.ts)
- [packages/dsh-usage/tests/section-card.spec.tsx](packages/dsh-usage/tests/section-card.spec.tsx)
- [packages/dsh-usage/tests/usage-service.spec.ts](packages/dsh-usage/tests/usage-service.spec.ts)

</details>



This page documents several smaller yet important plugins in the dsh-web codebase that handle session archiving and selection, session identifiers, usage token statistics and vouchers, and skill exploration. Together, they provide utility features supporting session data management, user session identity tracking, detailed usage analytics with balance and quota management, and a skill management interface for users.

These plugins and their implementation details are covered in these packages:

- `dsh-session-archive`: session archive selection, cascading archive sets, janitor for cleanup
- `dsh-session-id`: sidebar panel displaying full session IDs for easy reference and copy
- `dsh-usage`: detailed usage statistics, token bank voucher generation, plan windows, provider balance and announcements
- `dsh-skill-explorer`: skill center panel with skill listing, toggling, creation, and deletion

All these plugins are LEAF-level features with no child pages under them. This document explores their implementation, data flow, key classes/functions, and relations.

---

## 1. dsh-session-archive: Archive Selection, Cascade & Janitor

### Purpose and Overview

The `dsh-session-archive` plugin manages session archives. It provides mechanisms to select, cascade, and clean old session archives. Its main components include:

- Archive selection UI to choose different session archive sets
- Cascade logic to merge/overlay archives from multiple sources
- A janitor subsystem that periodically cleans expired or obsolete archives

This plugin is crucial in managing the lifecycle and visibility of session archives within the DSH environment, providing users with fine control over the archival data.

### Key Components and Flow

- **Archive Selection**: The plugin exposes UI elements allowing users to pick which archive to view or operate on. This involves a selection model that tracks available archives and which are active.

- **Cascade**: This is a layering system that aggregates archives, allowing fallback or composite views over multiple archives data sources.

- **Janitor**: A background job that cleans old archives according to retention policies or criteria such as last access time.

These pieces work together to ensure that session archives are presented in an organized manner while maintaining disk health by pruning unnecessary data.

---

## 2. dsh-session-id: Sidebar Session ID Panel

### Purpose and Overview

The `dsh-session-id` plugin is a client-only plugin focused on displaying the full session IDs in the sidebar footer area. This helps users see the unique session identifier associated with each session and provides a one-click copy feature.

### Implementation Details

- The UI panel lists every active session with its full unique session ID.
- It is implemented purely for the browser side and does not require changes to backend service logic.
- The plugin injects dependencies on `@deepseek-ai/dsh-api-session-controller` and `@deepseek-ai/dsh-client-ui-renderer` to fetch the active sessions and render the UI respectively.

This simple yet effective panel aids debugging and session correlation tasks.

---

## 3. dsh-usage: Usage Statistics, Token Bank & Plans

### Purpose and Overview

The `dsh-usage` plugin is a comprehensive usage statistics module that tracks token consumption per provider, balance status, subscription plans, and "token bank" vouchers minted from official DeepSeek usage.

It includes a host-side service and a client-side settings section with multiple tabs:

- **Usage tab:** Shows real-time token consumption breakdown (input, output, cache read/write) per provider and model, with historical trend charts for the last 30 days.
- **Plans tab:** Displays configured coding-plan quota windows for supported providers with reset times and utilization percentages.
- **Token Bank tab:** Shows whale-yuan vouchers minted from total DeepSeek tokens consumed, with artwork rendered locally as an image, save/share support, and estimated CNY spending.

A dedicated pet plug-in bubble announces current provider usage or plan status in a minimal UI element.

### Data Sources and Flow

- The plugin’s host service polls providers to gather usage and balance data.
- Data is persisted in a ledger JSON file with day-based retention.
- Plans are fetched from provider endpoints that expose usage quotas.
- The voucher UI renders client-side based on the ledger's aggregated data.
- The pet plugin bubble uses live data to announce usage or balance status.

### Key Classes and Functions

- **UsageStoreInstance**: A store holding usage overview snapshots updated asynchronously.
- **UsageSectionCard**: The React component for the settings UI section with tabs for usage, plans, and token bank.
- **Voucher Functions**: Utilities to format tokens, draw voucher images, and calculate face values.
- **Polling Logic**: Polling runs only when the section is mounted and visible, with configurable poll intervals.

### Configuration

- `enabled`: master switch for the plugin
- `pollIntervalSec`: poll frequency for provider data (30-3600s)
- `bubbleMode`: pet bubble display mode (always, onChange, off)
- `retainDays`: retention window for usage ledger data (7-730 days)

### User Experience

- The token bank tab shows minted vouchers with official exchange rates and real observed spending.
- Providers without subscription plans show only balance on the usage tab.
- OAuth-based providers are detected but not probed for balance or usage.

---

## 4. dsh-skill-explorer: Skill Center Panel

### Purpose and Overview

The `dsh-skill-explorer` plugin implements a skill center panel UI overlay in the browser. It provides two main tabs:

- **Grouped skill list tab:** Displays skills grouped by category or workspace with toggles to enable or disable invocation, plus a delete button.
- **Create skill tab:** A form to create new skills.

The plugin interacts with the host via the `SkillApi` for fetching skill lists, enabling/disabling skills, and deletion commands.

### Key React Components

- **SkillPanel**: Root panel overlay managing tabs and UI state.
- **SkillCard**: Displays a single skill entry with badges, enable switch, and delete button.
- **ListTab**: Responsible for fetching and displaying grouped skill lists.
- **CreateTab**: Skill creation form UI (not fully shown in excerpt).

### Data Flow and API

- The panel fetches skill lists via `SkillApi.list()`.
- Mutations (enable/disable, delete) use async methods on `SkillApi`.
- Refresh is triggered on changes or user interaction, using sequence guards to avoid stale race conditions.

### UI/UX Notes

- Skills show badges for invocation types (model/user), workspace isolation, and provider.
- A busy state prevents duplicated mutations.
- Errors are shown inline.
- Escape key dismisses the panel except when typing in form controls.

---

## Integration and Overlay Diagram

This diagram maps the natural language concepts of the plugins to key code entities and file modules within the dsh-web codebase:

```mermaid
graph TD
  subgraph SessionArchive
    A1[Archive selection UI] --> A2[Archive cascade logic]
    A2 --> A3[Janitor cleanup]
    A1 -->|UI| A4[src/client/archive-store.ts]
    A2 -->|Logic| A5[src/core/cascade.ts]
    A3 -->|Job| A6[src/host/janitor.ts]
  end

  subgraph SessionID
    B1[Sidebar foot panel shows Session IDs] --> B2[Client-only code]
    B2 --> B3[package.json, src/client/client.ts]
  end

  subgraph Usage
    C1[UsageSectionCard component] --> C2[UsageStoreInstance]
    C1 --> C3[Voucher rendering utils]
    C2 --> C4[src/host/usage-service.ts]
    C1 --> C5[src/client/UsageSectionCard.tsx]
    C3 --> C6[src/client/voucher.ts]
  end

  subgraph SkillExplorer
    D1[SkillPanel React overlay] --> D2[SkillCard components]
    D1 --> D3[SkillApi for host comms]
    D2 --> D4[src/client/SkillPanel.tsx]
    D3 --> D5[src/client/api.ts]
  end

  %% Relationships between plugins
  A1 -- session archive data --> C4
  B1 -. session info .-> C1
  C4 -. usage data .-> D3
  D3 -. skill package uses session info .-> B2

  style A1 fill:none,stroke:#888,stroke-width:1px;
  style B1 fill:none,stroke:#888,stroke-width:1px;
  style C1 fill:none,stroke:#888,stroke-width:1px;
  style D1 fill:none,stroke:#888,stroke-width:1px;
```

---

## Data Flow Summary

- Session archives are selected and cascaded to form aggregated views; the janitor cleans old archives periodically.
- Session IDs are fetched from session controller APIs and displayed in the sidebar footer.
- Usage stats are polled from providers on the host side, aggregated in local storage, and filtered into UI tabs.
- Token bank vouchers are minted according to aggregated token usage, rendered as images.
- Skills are fetched from the host, displayed in a modal panel where users can enable, disable, or delete skills, and create new ones.

---

## References and Source Files

- `packages/dsh-session-archive/src/core/selection.ts, cascade.ts, janitor.ts` - Archive selection, cascade logic, janitor cleaning [packages/dsh-session-archive/src/core/selection.ts, 1-150](), [packages/dsh-session-archive/src/core/cascade.ts, 1-150](), [packages/dsh-session-archive/src/host/janitor.ts, 1-100]()
- `packages/dsh-session-id/package.json` and `src/client/client.ts` - Session ID sidebar plugin manifest and client [packages/dsh-session-id/package.json, 1-78]()
- `packages/dsh-usage/src/client/UsageSectionCard.tsx` - Usage section UI and polling logic [packages/dsh-usage/src/client/UsageSectionCard.tsx, 1-156]()
- `packages/dsh-usage/src/client/voucher.ts` - Token bank voucher generation and rendering [packages/dsh-usage/src/client/voucher.ts, full]()
- `packages/dsh-usage/src/host/usage-service.ts` - Host-side usage data polling and aggregation [packages/dsh-usage/src/host/usage-service.ts, full]()
- `packages/dsh-skill-explorer/src/client/SkillPanel.tsx` - Skill explorer panel UI [packages/dsh-skill-explorer/src/client/SkillPanel.tsx, 1-176]()
- `packages/dsh-skill-explorer/src/client/api.ts` - Host communication API for skills [packages/dsh-skill-explorer/src/client/api.ts, full]()

---

This completes the technical documentation for section 4.10: Session Archive, Session ID, Usage & Skill Explorer in the dsh-web codebase.

---

# Page: Marketplace (dsh-market & market/)

# Marketplace (dsh-market & market/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/dist/app.js](market/dist/app.js)
- [market/dist/index.html](market/dist/index.html)
- [market/dist/manifest.js](market/dist/manifest.js)
- [market/dist/manifest/pets.json](market/dist/manifest/pets.json)
- [market/dist/manifest/plugins.json](market/dist/manifest/plugins.json)
- [market/dist/manifest/presets.json](market/dist/manifest/presets.json)
- [market/dist/manifest/skins.json](market/dist/manifest/skins.json)
- [market/dist/sitemap.xml](market/dist/sitemap.xml)
- [market/dist/styles.js](market/dist/styles.js)
- [market/src/app.js](market/src/app.js)
- [market/src/index.html](market/src/index.html)
- [packages/dsh-community-plugins/community.json](packages/dsh-community-plugins/community.json)
- [packages/dsh-market/lib/client.js](packages/dsh-market/lib/client.js)
- [packages/dsh-market/lib/client.js.map](packages/dsh-market/lib/client.js.map)
- [packages/dsh-market/src/client/MarketCard.tsx](packages/dsh-market/src/client/MarketCard.tsx)
- [packages/dsh-market/src/client/market.module.css](packages/dsh-market/src/client/market.module.css)
- [packages/dsh-market/tests/market-card.spec.tsx](packages/dsh-market/tests/market-card.spec.tsx)
- [scripts/market-build](scripts/market-build)
- [scripts/market-layout.test.mjs](scripts/market-layout.test.mjs)

</details>



This section provides a high-level overview of the **Workshop Marketplace** subsystem within the dsh-web monorepo. The Marketplace serves as a foundational platform for community-driven distribution and usage of various extensions to the DeepSeek Harness (DSH) ecosystem, including skins, pets, plugins, and agent presets.

The Marketplace is composed of four key components that interact seamlessly:

- A **Static Site** for browsing and previewing marketplace offerings.
- A **Cloudflare Worker Backend** powering APIs and telemetry.
- An **In-Client Market Card** UI to browse and install assets from within the DSH client.
- **Community Registries** that organize and curate marketplace data.

This page serves as a parent overview with pointers to child pages containing detailed information on each component.

---

## 1. Static Site & market-build Pipeline

The Marketplace static site is a curated, modern web UI presenting community-contributed skins, pets, plugins, and presets. It features immersive ocean-themed visuals with a layout designed for intuitive exploration and highlighting popular content.

Key characteristics:

- The static site source is located under `market/src/`, with HTML, CSS, and WebGL-based background effects for ambiance.
- It renders a gallery style grid of items using manifests such as `plugins.json`, `skins.json`, `pets.json`, and `presets.json` generated as build artifacts.
- The build is automated via a specialized pipeline script `market-build` that compiles source manifests, assembles a zipped asset store, and deploys the site.
- Includes special preview shells for workflows like "try-on" for skin previews and a dedicated deep-sea thematic gallery page.

For detailed build process, manifest formats, and the static site structure, see the child page: [Static Site & market-build Pipeline](#5.1).

---

## 2. Cloudflare Worker API & Telemetry Backend

Behind the scenes, a Cloudflare Worker serves as the backend API for the Marketplace. This worker implements routes exposed as `/api/*` endpoints providing:

- The main API for querying available marketplace assets.
- A telemetry system to record usage metrics like likes, downloads, and installs.
- A system for authenticating user actions via Cloudflare Turnstile tokens.
- Migration management for the D1 SQL database storing telemetry and state.
- An OpenAPI specification and an API documentation UI.

The worker is instrumental in correlating community activities, enabling moderated voting and popularity rankings.

For details on route implementation, telemetry collection, API schema, and the D1 database, see the child page: [Cloudflare Worker API & Telemetry](#5.2).

---

## 3. In-Client Market Card & Install Gateway

To integrate the Marketplace experience directly into the DSH client, there is a **Market Card** React UI component:

- Presents detailed information about marketplace items.
- Supports staging installation requests with a multi-step form.
- Integrates a Turnstile token relay that transparently fetches and relays tokens from the marketplace origin to verify interactions like likes and installs.
- Communicates with host asset install routes to seamlessly fetch and activate marketplace assets in the user’s environment.

This integration allows smooth user workflows for discovering, previewing, and installing assets without leaving the DSH UI.

For implementation details and usage, see the child page: [In-Client Market Card & Install Gateway](#5.3).

---

## 4. Community Registries: Plugins, Pets & Presets

Central to the Marketplace’s data organization are **Community Registries**, structured JSON manifests that list and classify contributed assets:

- `community.json` defines a taxonomy linking plugins, pets, and presets into categories and subcategories.
- Individual manifests such as `pets.json` and `presets.json` describe metadata, display properties, asset files, and usage instructions.
- The `preset-center` package extends the plugin to allow writing/managing these manifests programmatically, powered by backend endpoints.

These registries form the authoritative source for marketplace content, underpinning all frontend and backend views.

For manifest schemas, taxonomy design, and programmatic registry management, see the child page: [Community Registries: Plugins, Pets & Presets](#5.4).

---

## Architectural Diagram: Marketplace System and Code Entities

```mermaid
flowchart LR
  subgraph Natural Language Space
    S1["Static Site Visualization"]
    S2["Cloudflare Worker Backend"]
    S3["In-Client Market Card UI"]
    S4["Community Registries"]
  end

  subgraph Code Entity Space
    M1[market/src/index.html & market/src/app.js]
    M2[market/worker/* (Cloudflare Worker API & telemetry)]
    M3[packages/dsh-market/lib/client.js (MarketCard, Turnstile relay)]
    M4[packages/dsh-community-plugins/community.json & market/dist/manifest/*.json]
  end

  S1 --> M1
  S2 --> M2
  S3 --> M3
  S4 --> M4

  M1 -- generates/manages --> M4
  M3 -- fetches/manipulates --> M2
  M3 -- renders data from --> M4
```

---

## Marketplace Component Relationships

- The **Static Site** (market/src) is the client-facing storefront presenting data compiled from the registry manifests (`market/dist/manifest/*.json`).
- The **Cloudflare Worker** (`market/worker`) provides API endpoints that both the static site and the in-client market card consume for telemetry and data queries.
- The **In-Client Market Card** component (`packages/dsh-market/lib/client.js`) incorporates security measures like Turnstile token relay for interactions and connects to backend install routes.
- **Community Registries** serve as the authoritative manifests coordinating assets shown in UI and stored in static builds.

---

## Summary

The Marketplace subsystem constitutes a full-stack ecosystem enabling users to explore, vote on, and install community content such as skins, pets, plugins, and agent presets. Its architecture balances:

- A visually rich, static web experience with immersive theming.
- A performant, secure runtime backend on Cloudflare Workers handling APIs and telemetry.
- Seamless in-client integration with Turnstile anti-abuse mechanisms.
- Community-driven registry manifests defining asset taxonomy and metadata.

For further exploration, please consult the specific child pages dedicated to each component:

- [Static Site & market-build Pipeline](#5.1)
- [Cloudflare Worker API & Telemetry](#5.2)
- [In-Client Market Card & Install Gateway](#5.3)
- [Community Registries: Plugins, Pets & Presets](#5.4)

---

# Sources

- `market/src/index.html` [2-77]()
- `market/src/app.js` [1-51]()
- `market/dist/manifest/plugins.json` [1-141]()
- `market/dist/manifest/skins.json` [1-198]()
- `market/dist/manifest/pets.json` [1-168]()
- `market/dist/manifest.js` [1-132]()
- `packages/dsh-market/lib/client.js` [1-84]()
- `packages/dsh-community-plugins/community.json` [1-135]()

---

# Page: Static Site & market-build Pipeline

# Static Site & market-build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-26-turnstile-fail-closed-writes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-08-26-turnstile-fail-closed-writes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-08-26-turnstile-fail-closed-writes.md](.agents/notes/implemented/bug-fix/2026-08-26-turnstile-fail-closed-writes.md)
- [.agents/notes/implemented/bug-fix/2026-08-26-turnstile-fail-closed-writes.zh.md](.agents/notes/implemented/bug-fix/2026-08-26-turnstile-fail-closed-writes.zh.md)
- [.agents/notes/implemented/bug-fix/2026-08-30-market-turnstile-secret-pairing.i18n.yaml](.agents/notes/implemented/bug-fix/2026-08-30-market-turnstile-secret-pairing.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-08-30-market-turnstile-secret-pairing.md](.agents/notes/implemented/bug-fix/2026-08-30-market-turnstile-secret-pairing.md)
- [.agents/notes/implemented/bug-fix/2026-08-30-market-turnstile-secret-pairing.zh.md](.agents/notes/implemented/bug-fix/2026-08-30-market-turnstile-secret-pairing.zh.md)
- [.agents/notes/implemented/feature/2026-09-14-market-deep-sea-gallery.i18n.yaml](.agents/notes/implemented/feature/2026-09-14-market-deep-sea-gallery.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-14-market-deep-sea-gallery.md](.agents/notes/implemented/feature/2026-09-14-market-deep-sea-gallery.md)
- [.agents/notes/implemented/feature/2026-09-14-market-deep-sea-gallery.zh.md](.agents/notes/implemented/feature/2026-09-14-market-deep-sea-gallery.zh.md)
- [docs/screenshots/31-market-home.png](docs/screenshots/31-market-home.png)
- [market/dist/app.js](market/dist/app.js)
- [market/dist/assets/ocean-whale.webp](market/dist/assets/ocean-whale.webp)
- [market/dist/index.html](market/dist/index.html)
- [market/src/app.js](market/src/app.js)
- [market/src/index.html](market/src/index.html)
- [packages/dsh-market/lib/client.js](packages/dsh-market/lib/client.js)
- [packages/dsh-market/lib/client.js.map](packages/dsh-market/lib/client.js.map)
- [packages/dsh-market/src/client/MarketCard.tsx](packages/dsh-market/src/client/MarketCard.tsx)
- [packages/dsh-market/src/client/market.module.css](packages/dsh-market/src/client/market.module.css)
- [packages/dsh-market/tests/market-card.spec.tsx](packages/dsh-market/tests/market-card.spec.tsx)
- [scripts/deploy-market](scripts/deploy-market)
- [scripts/market-build](scripts/market-build)
- [scripts/market-layout.test.mjs](scripts/market-layout.test.mjs)

</details>



This page describes the static site generation and build pipeline for the Marketplace component of the DSH Web project (`dsh-market` and the `market/` directory). It covers how the `market/src` assets and `market/dist` deployment bundles are generated, including manifest compilation, supporting zip stores, the try-on shell for skin previews, the deploy-market script for continuous deployment, and the deep-sea gallery feature that enhances the marketplace's visual design.

---

## 1. Purpose and Scope

The marketplace static site serves as the community workshop (`dsh-market.com`), hosting skins, pets, plugins, and agent presets for the DeepSeek Harness (DSH) ecosystem. It is a fully static website augmented by a Cloudflare Worker backend API, with client-side React components for in-client browsing and installs.

The site is generated through a dedicated build script that:

- Aggregates multiple asset types (skins, pets, community plugins, presets) from their respective mono-repo locations.
- Validates and compiles manifests listing available assets.
- Copies static source files (HTML, JS, CSS, media) from `market/src` to `market/dist`.
- Generates JSON manifests and metadata consumable by the client.
- Produces auxiliary files like `styles.js` (skin styles), `manifest.js` (skin manifests), and generates a sitemap.
- Verifies asset existence and file references.
- Supports a try-on shell page for real-time skin preview.
- Provides scripts for deployment automation.
- Includes a deep-sea gallery immersive backdrop and layout for enhanced visual appearance.

This pipeline is a leaf node in the wiki structure and serves the marketplace site with a fully deterministic, verified output that is easy to deploy statically.

---

## 2. Directory Structure and Inputs

### Key Input Locations

| Resource Type   | Source Directory / File                                             | Notes                                     |
|-----------------|------------------------------------------------------------------|-------------------------------------------|
| Skins           | `packages/skins/skin-center/skins/` (per-skin subdir)            | Must have `skin.json` with manifest v2   |
| Pets            | `packages/dsh-pet/assets/` (per-pet subdir)                      | Pet JSON manifests                        |
| Community Plugins| `packages/dsh-community-plugins/community.json`                  | One aggregated JSON file                   |
| Presets         | `packages/dsh-preset-center/presets/` (per-preset subdir) + `catalog.json`| Preset YAML & JSON metadata           |
| Static Site Src | `market/src/`                                                     | HTML, JS, CSS, _headers for static site   |

### Output Directory

| `market/dist/` | Deployed static site assets: compiled HTML, JS, manifests, media  | Public-ready artifacts                     |

---

## 3. Build Script: `scripts/market-build`

The core engine of the pipeline is the Node.js script `scripts/market-build`. Running this script:

- Scans all asset sources.
- Validates metadata and files.
- Compiles JSON manifests.
- Copies and writes static files under `market/dist`.

Example usage:

```bash
node scripts/market-build [--check]
```

The `--check` flag verifies that the existing `market/dist` is up-to-date without overwriting.

---

### 3.1. Implementation Overview

The `market-build` script reads from multiple canonical sources:

- Skins: each subdir must have `skin.json` with required fields (id, name, author, preview light/dark images, version, accent, and optional background media).
- Pets: JSON manifests describing frames, previews, and spritesheets.
- Plugins: community plugin manifest (`community.json`), asserting categories and versions.
- Presets: YAML metadata plus JSON catalog describing agent presets.

It validates references, manifest versions, required fields, and asset path correctness.

Manifest data rows include sorting by rank and unique IDs, with generated fields for previews, repository URLs, and tags.

Manifest files are emitted inside `market/dist/manifest/` as JSON arrays:
- `skins.json`
- `pets.json`
- `plugins.json`
- `presets.json`

The static assets (HTML, JS app, CSS, official-facade.js, _headers, robots.txt) are copied verbatim from `market/src`.

---

### 3.2. Validation and Asset Resolution

The build script ensures:

- Assets are resolved inside the expected directories (no escaping outside source tree).
- Image and video preview files exist.
- Previews, spritesheets, and background media files are present.
- Versioning information and repository links are enforced.
- Ranks for sorting and display priority are present.

Errors in any validation fail the build immediately.

---

### 3.3. Manifest Content Example (Skin)

Each `skins.json` manifest entry includes:

| Field          | Example Value                  | Description                         |
|----------------|-------------------------------|-----------------------------------|
| `id`           | `"whale-song"`                | Unique skin identifier             |
| `name`         | `"鲸吟"`                        | Localized skin name (Chinese)      |
| `nameEn`       | `"Whale Song"`                | English skin name                  |
| `author`       | `"dsh-web"`                  | Author name                       |
| `rank`         | `1`                          | Display ordering rank              |
| `version`      | `"1.0.0"`                    | Skin version                      |
| `accent`       | `"#4b97ff"`                  | Accent color                     |
| `preview`      | `{ light: "assets/skins/whale-song/a.png", dark: "assets/skins/whale-song/b.png" }` | Preview image paths       |
| `files`        | `["skin.json", "a.png", "b.png"]` | Included files                  |
| `repo`         | `"https://github.com/..."`   | Source repository URL              |

---

## 4. Static Site Assets in `market/dist`

The pre-built static site in `market/dist` includes:

- `index.html`: main workshop landing page with embedded gallery layout, skin preview, and marketplace sections.
- `app.js`: JavaScript bundle implementing UI interactions, listings, search, likes, sort, and category filtering.
- `preview.html`: try-on shell page used for real-time skin preview simulations.
- `_headers`: HTTP headers file for CDN configurations (e.g., caching).
- `robots.txt`: crawler rules.
- `official-facade.js`: facade script for progressive enhancement or embedding.
- `styles.js`: skin styles injected as JSON for runtime patching.
- `manifest/`: JSON asset manifests as described.
- `assets/`: static media files (previews, images, videos).

---

## 5. Try-on Shell (`preview.html`)

The try-on shell is a standalone HTML page under `market/dist/preview.html` that loads a minimal runtime environment to allow interactive previews of skins. It fetches the skin manifests and applies style patches to simulate the skin inside the site.

Technically, this page:

- Loads skin style assets from `styles.js` (which exports `window.SKIN_STYLES`).
- Uses `manifest.js` to load skin metadata `window.SKIN_MANIFEST`.
- Renders a demo page simulating the effect of applying skins and their background media/patches.
- Allows live-swapping without full page reload.

This shell supports experimental previewing for authors and marketplace browsing.

---

## 6. Deploy Script: `scripts/deploy-market`

The `deploy-market` script automates deployment to Cloudflare Workers and static hosting. Important aspects:

- Uses `wrangler` CLI to deploy the worker backend.
- Uploads the `market/dist` static site to configured static hosting (e.g., Cloudflare Pages).
- Manages secrets and environment variables, including the Turnstile captcha secret used for vote protections.
- Performs validation of deployment artifact consistency after upload.
- The deployment process includes enhanced error handling to ensure Turnstile secrets are correctly bound to prevent silent failures in captcha validation.

This script is crucial to production rollouts and continuous integration workflows.

---

## 7. Deep-Sea Gallery Visual Design

The marketplace site features an immersive "deep-sea gallery" layout inspired by oceanic themes. This includes:

- A WebGL-based animated fluid noise background rendering a dynamic ocean scene.
- Visual overlays such as a whale and simulated light caustics.
- CSS theming with dark color schemes and accent tokens.
- Grid and card layouts for displaying skins, pets, plugins, and presets.
- Interactive sorting, search, and filter pills.

This visual design is implemented primarily in `market/src/app.js` (compiled to `app.js`) and linked styles.

---

## 8. Data Flow and Key Components

```mermaid
flowchart TB
  subgraph Source Assets
    skinsDir["packages/skins/skin-center/skins/<id>/skin.json"]
    petsDir["packages/dsh-pet/assets/<id>/pet.json"]
    pluginsFile["packages/dsh-community-plugins/community.json"]
    presetsDir["packages/dsh-preset-center/presets/<id>/preset.yml"]
  end

  subgraph scripts/market-build
    validate[Validate Inputs & Metadata]
    compileNF["Compile JSON Manifests:\nskins.json, pets.json,\nplugins.json, presets.json"]
    copyStatic["Copy Static Assets:\nmarket/src/* → market/dist/*"]
  end

  subgraph Output Artifacts
    distDir["market/dist/"]
    distManifests["manifest/*.json"]
    distHTML["index.html, preview.html"]
    distJS["app.js, styles.js, manifest.js"]
  end

  skinsDir --> validate
  petsDir --> validate
  pluginsFile --> validate
  presetsDir --> validate

  validate --> compileNF --> copyStatic

  copyStatic --> distDir
  compileNF --> distManifests
```

**Diagram explanation:**

- The build script reads source asset directories and files.
- It validates the content fields and asset references.
- It compiles manifest JSON files from validated inputs.
- Copies static source files to the distribution folder.
- The final output includes the full static marketplace site with manifests and assets.

Sources: `scripts/market-build:1-161`, `market/src/index.html:1-77`, `market/dist/index.html:1-77`

---

## 9. Marketplace Card and Client Integration

The client-side marketplace UI uses React components for displaying the marketplace card embedded in DSH settings panels.

Key classes/functions:

- `MarketCardController` (in `packages/dsh-market/src/client/MarketCard.tsx`) binds settings scope to form controls for enabling/disabling the market card.
- The card fetches manifest data for skins, pets, plugins, presets and user-driven stats (like counts).
- React hooks and snapshot stores are used for reactive UI updates.
- Install operations for assets route through gateways or plugin managers as applicable.
- Token relay for Turnstile captchas (in `client.ts`) secures actions such as likes and installs.

```mermaid
classDiagram
  class MarketCardController {
    - form: CardForm<MarketSettings>
    - store: SnapshotStore<MarketCardState>
    + constructor(scope: SettingsScope<MarketSettings>)
    + inject(): MarketCardFace
    + dispose(): void
  }

  class CardForm {
    + bind(projection: Function): SnapshotStore
  }

  MarketCardController --> CardForm
  MarketCardController ..> SnapshotStore

  class MarketSettings {
    + enabled?: boolean
  }
```

Sources: `packages/dsh-market/src/client/MarketCard.tsx:1-130`, `packages/dsh-market/lib/client.js:1-84`

---

## 10. Turnstile Captcha Token Relay

The market client includes code to interact with the Cloudflare Turnstile captcha for verifying user actions (likes, installs).

- Creates an invisible iframe sourced from the market domain `/api/turnstile/challenge`.
- Posts messages to communicate action requests.
- Generates UUID tokens to correlate responses.
- Uses a serialized chain of promise requests since only one invisible widget can execute a challenge at a time.
- Provides constants `TURNSTILE_ACTION_LIKE` and `TURNSTILE_ACTION_INSTALL` to specify action types.
  
This ensures vote/like integrity with server-side validation.

Sources: `packages/dsh-market/lib/client.js:10-83`

---

## 11. Verification & Tests

- The pipeline includes test scripts (`scripts/market-layout.test.mjs`) that verify output artifacts structure, manifest contracts, and asset presence.
- Sample tests verify that manifests have the correct fields and reference real assets in `market/dist`.
- Smoke tests on the market card UI ensure remote data is rendered with appropriate links and voting counts.
- Deployment bug fixes and improvements for Turnstile secret handling are documented in agent notes (`.agents/notes/implemented/bug-fix`).

Sources: `scripts/market-layout.test.mjs:1-143`, `packages/dsh-market/tests/market-card.spec.tsx:1-163`

---

# Summary

The static site & market-build pipeline in the DSH Web project orchestrates the deterministic aggregation of multiple asset types into a fully static marketplace site. It validates and compiles manifests, copies static source assets, supports live skin previews via the try-on shell, and integrates with secure token systems for client interactions. The pipeline is backed by extensive validation, continuous integration tests, and deployment automation, supporting a professional-grade community workshop environment.

---

# References

- `scripts/market-build:1-161`  
- `market/src/index.html:1-77`  
- `market/dist/index.html:1-77`  
- `packages/dsh-market/src/client/MarketCard.tsx:1-130`  
- `packages/dsh-market/lib/client.js:1-83`  
- `market/src/app.js:1-51`  
- `scripts/market-layout.test.mjs:1-143`  
- `packages/dsh-market/tests/market-card.spec.tsx:1-163`

---

# Page: Cloudflare Worker API & Telemetry

# Cloudflare Worker API & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-28-telemetry-badge-overload-resilience.i18n.yaml](.agents/notes/implemented/bug-fix/2026-08-28-telemetry-badge-overload-resilience.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-08-28-telemetry-badge-overload-resilience.md](.agents/notes/implemented/bug-fix/2026-08-28-telemetry-badge-overload-resilience.md)
- [.agents/notes/implemented/bug-fix/2026-08-28-telemetry-badge-overload-resilience.zh.md](.agents/notes/implemented/bug-fix/2026-08-28-telemetry-badge-overload-resilience.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-07-telemetry-view-wildcard-capture-forward.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-07-telemetry-view-wildcard-capture-forward.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-07-telemetry-view-wildcard-capture-forward.md](.agents/notes/implemented/bug-fix/2026-09-07-telemetry-view-wildcard-capture-forward.md)
- [.agents/notes/implemented/bug-fix/2026-09-07-telemetry-view-wildcard-capture-forward.zh.md](.agents/notes/implemented/bug-fix/2026-09-07-telemetry-view-wildcard-capture-forward.zh.md)
- [.agents/notes/implemented/feature/2026-08-24-npm-badge-endpoint.i18n.yaml](.agents/notes/implemented/feature/2026-08-24-npm-badge-endpoint.i18n.yaml)
- [.agents/notes/implemented/feature/2026-08-24-npm-badge-endpoint.md](.agents/notes/implemented/feature/2026-08-24-npm-badge-endpoint.md)
- [.agents/notes/implemented/feature/2026-08-24-npm-badge-endpoint.zh.md](.agents/notes/implemented/feature/2026-08-24-npm-badge-endpoint.zh.md)
- [.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.i18n.yaml](.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.i18n.yaml)
- [.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.md](.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.md)
- [.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.zh.md](.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.zh.md)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.i18n.yaml](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.md)
- [.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md](.agents/notes/implemented/feature/2026-09-02-stable-hostname-relay.zh.md)
- [docs/telemetry.md](docs/telemetry.md)
- [market/telemetry-view/src/index.js](market/telemetry-view/src/index.js)
- [market/telemetry-view/src/page.js](market/telemetry-view/src/page.js)
- [market/telemetry-view/wrangler.jsonc](market/telemetry-view/wrangler.jsonc)
- [market/worker/migrations/0005_badge_cache.sql](market/worker/migrations/0005_badge_cache.sql)
- [market/worker/src/api-doc.js](market/worker/src/api-doc.js)
- [market/worker/src/index.js](market/worker/src/index.js)
- [market/worker/src/npm-badge.js](market/worker/src/npm-badge.js)
- [market/worker/src/openapi.js](market/worker/src/openapi.js)
- [market/worker/src/relay.js](market/worker/src/relay.js)
- [market/worker/src/telemetry.js](market/worker/src/telemetry.js)
- [market/worker/wrangler.jsonc](market/worker/wrangler.jsonc)
- [scripts/market-tv-forward.test.mjs](scripts/market-tv-forward.test.mjs)
- [scripts/market-worker.test.mjs](scripts/market-worker.test.mjs)
- [scripts/telemetry-view.test.mjs](scripts/telemetry-view.test.mjs)

</details>



This page documents the Cloudflare Workers edge API and telemetry subsystem behind the DSH Web UI Marketplace (`dsh-market.com`). It covers the API routes implementation in the marketplace worker, data flow for voting and telemetry events, the OpenAPI and human-readable API documentation assets, telemetry data collection and privacy design, npm download badges, database migrations for the D1 storage, and the private telemetry viewer dashboard served by a separate telemetry-view worker.

---

## Overview

The DSH marketplace backend runs as a Cloudflare Worker (`market/worker/src/index.js`) paired with a D1 database (`DB`) and asset storage (`ASSETS`). It exposes a REST API for:

- Marketplace likes and installs, device-gated by Cloudflare Turnstile CAPTCHA.
- Serving static assets for installed skins, pets, plugins, presets.
- Anonymous telemetry event reporting for page views and plugin heartbeats.
- Metadata routes including health checks, stats aggregation, and OpenAPI specs.
- npm download badges served as Shields-compatible JSON endpoints.
- Relay management for stable origin relays.

A privacy-focused telemetry pipeline collects anonymized usage metrics with no IP storage, visitor IDs salted+hashed server-side, and per-day deduplication. Aggregates are exposed via a secured summary endpoint. A private real-time telemetry dashboard worker (`market/telemetry-view`) consumes this summary to display LIVE KPIs and detailed paged listings behind Cloudflare Access protection.

---

## 1. Marketplace Worker Routes and API

### 1.1 Entry Point & Route Dispatch (market/worker/src/index.js)

This file exports the main worker `fetch` handler registering routes such as:

- `/api/like` POST — Record like or unlike events per device.
- `/api/install` POST — Record each plugin/skin install event.
- `/api/telemetry/event` POST — Record anonymous telemetry events (`pageview` or `heartbeat`).
- `/api/telemetry/summary` GET — Query aggregated UV/PV summaries (requires secret).
- `/api/npm-badge/*` GET — Serve npm download count and version badges.
- `/api/skin-center/v2/skins/{skinId}/{asset}` GET — Serve skin asset files.
- Other support routes like `/api`, `/api/health`, `/openapi.json`, `/api-docs.html`.

Key route handlers are imported from specialized modules to handle telemetry, npm badges, relay management, etc. Route selection is based on the request pathname and method. Write endpoints that modify data require valid Turnstile tokens combined with the worker binding `TURNSTILE_SECRET`. The worker also applies strict CORS policies and body size limits for anonymous writes.

A homepage markdown rendering function returns a cached markdown summary of marketplace items for clients honoring `Accept: text/markdown`.

---

### 1.2 API Surface and Documentation

The Marketplace Worker serves:

- An OpenAPI 3.1 spec at `/openapi.json` (`market/worker/src/openapi.js`) defining the REST endpoints with request/response schemas, error codes, and usage notes.
  
- An HTML human-readable API documentation page at `/api-docs.html` (`market/worker/src/api-doc.js`) explaining the routes, parameters, and sample requests.

- A machine-readable API catalog at `/.well-known/api-catalog` linking service descriptors and docs.

These standardized interfaces allow client UI code and external consumers to discover and integrate with the marketplace backend safely.

---

## 2. Telemetry Collection and Data Flow

### 2.1 Anonymous Telemetry Protocol (market/worker/src/telemetry.js)

Telemetry collects two major kinds of anonymous events:

- `pageview` — Emitted by the marketplace frontend page scripts to count user visits by visitor ID + path + day.
- `heartbeat` — Emitted by all DSH Web client plugins reporting "heartbeats" per installed item per browser instance per day.

The worker accepts POSTs to `/api/telemetry/event`, validating these events by schema and filtering for noise (e.g., bot user agents). Privacy is a priority:

- The only identity is a client-generated random UUID stored in `localStorage`.
- The worker receives and salts+hashes the visitor ID with a deployment secret (`TELEMETRY_SALT`) before storage.
- No IP addresses are recorded or persisted.
- Duplicate events within the UTC day are collapsed via deterministic SHA256 event IDs.
- Events older than 400 days are pruned via a periodic cron trigger.

Events are stored durably in the `telemetry_events` table in D1; `heartbeat` events also upsert a `telemetry_visitors` pre-aggregated table for counting unique visitors efficiently.

---

### 2.2 Aggregation and Summary Endpoint

The worker provides a secure GET `/api/telemetry/summary?days=N` endpoint returning aggregated daily statistics including:

- Site-wide pageview (PV) and unique visitor (UV) counts.
- Installed package counts (by heartbeat).
- Popular site paths and plugins with paginated result sets.

Paging parameters are `paths_limit`/`offset` for popular paths, and `items_limit`/`offset` for heartbeat items, allowing clients to navigate large result sets.

The summary data never exposes raw events or visitor identities, only counts.

---

### 2.3 Telemetry Reporting from Clients

DSH plugin clients report telemetry by calling:

```ts
reportDailyHeartbeat([{ name: '<npm-package-or-asset-id>', version: '<semver>', channel: 'market|npm|unknown' }])
```

This common shared method is injected into all plugins, tracking installed instances anonymously each day.

---

## 3. NPM Badge Generation

The worker serves several public badge endpoints compatible with Shields.io:

- `/api/npm-badge/total` returns a badge JSON with cumulative total downloads for all official DSH packages combining npm registry, mirror, and GitHub Releases counts.
- `/api/npm-badge/downloads` returns download counts for individual packages.
- `/api/npm-badge/version` returns the latest published version string.

Badge responses have a 30-minute TTL cache header. Downloads are aggregated with graceful fallback on partial failures. Setting a `GITHUB_TOKEN` environment secret elevates GitHub API quota when fetching release asset counts.

---

## 4. D1 Database Migrations

The worker's D1 database schema evolves via SQL migration files in `market/worker/migrations/`, including:

- Base telemetry tables (`0002_telemetry.sql`).
- Telemetry channel columns (`0003_telemetry_channel.sql`).
- Single-row badge caches (`0005_badge_cache.sql`).
- Aggregated telemetry summary caches and indexes (`0006_telemetry_summary_cache.sql`).

These ensure data consistency and performant queries at scale.

---

## 5. Telemetry Viewing Dashboard (market/telemetry-view)

A dedicated telemetry-view Cloudflare Worker acts as a read-only dashboard at `tv.dsh-market.com` serving:

- An SPA rendered client page showing live aggregated telemetry KPIs, daily trends (PV and active instances), popular paths, and plugin install stats.
- Pagination and range selection for user-friendly data exploration.
- Strict Cloudflare Access integration requiring a valid Access JWT, configured with team and audience secrets.
- The worker itself maintains no data; it fetches the aggregated telemetry from the main market worker through a service binding (`MARKET` env var).
- The SPA uses hand-rolled SVG charts and a strict Content-Security-Policy allowing only same-origin scripts, forbidding inline scripts.
- The client script and boot data are served separately from `/app.js` with telemetry data embedded in an inert JSON `<script>` tag.

This provides an operational view into marketplace usage while protecting user privacy and backend load.

---

## Implementation Details and Data Flow Diagrams

### Marketplace Worker Core Flow

```mermaid
flowchart TD
  A[Client Request] -->|routes to| B[market/worker/src/index.js]
  B -->|GET /api/like| C[handle like]
  B -->|POST /api/install| D[handle install]
  B -->|POST /api/telemetry/event| E[handleTelemetryPost()]
  B -->|GET /api/telemetry/summary| F[handleTelemetrySummary()]
  B -->|GET /api/npm-badge/*| G[handleNpmBadge()]
  B -->|Other routes| H[Static Asset Serve or Relay Management]

  E --> I[D1 telemetry_events table]
  F --> J[D1 telemetry summary aggregates & caches]
  G --> K[Aggregate npm download counts]
```

Sources: `market/worker/src/index.js` [1-157](), `market/worker/src/telemetry.js` [1-152](), `market/worker/src/npm-badge.js` (not shown).

---

### Telemetry Event Storage Data Flow

```mermaid
flowchart TD
  subgraph Client
    A[Heartbeat / Pageview Event]
  end
  subgraph Worker
    B[receive POST /api/telemetry/event]
    C[validate event schema]
    D[hash visitor ID with TELEMETRY_SALT]
    E[generate deterministic event ID per day]
    F[INSERT OR IGNORE into telemetry_events]
    G[Upsert visitor in telemetry_visitors (heartbeat only)]
  end

  A --> B --> C --> D --> E --> F
  F --> G
```

Sources: `market/worker/src/telemetry.js` [1-152]()

---

### Telemetry Summary & Dashboard Interaction

```mermaid
sequenceDiagram
  participant TV as telemetry-view Worker
  participant MARKET as marketplace Worker (MARKET binding)
  participant Client as browser Dashboard SPA

  Client ->> TV: GET /
  TV -->> Client: HTML + embedded boot data + /app.js SPA

  Client ->> TV: GET /data?days=30&paths_limit=10&items_limit=10
  TV ->> MARKET: GET /api/telemetry/summary?days=30&paths_limit=10&items_limit=10 (with x-telemetry-key)
  MARKET -->> TV: JSON summary data
  TV -->> Client: JSON summary data
```

Sources: `market/telemetry-view/src/index.js` [1-148](), `market/telemetry-view/src/page.js` [1-82](), `.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.md` [1-38]()

---

## Key Classes & Functions Summary

| Name/Route                         | Purpose                                                  | File / Lines                   |
|----------------------------------|----------------------------------------------------------|-------------------------------|
| `fetch` handler                  | Main entry point routing marketplace API calls          | `market/worker/src/index.js` [1-157]() |
| `handleTelemetryPost()`          | Process POST telemetry events (pageview/heartbeat)      | `market/worker/src/telemetry.js` [70-120]() |
| `telemetrySummary()`             | Query aggregated telemetry counts with pagination       | `market/worker/src/telemetry.js` [130-150]() |
| `reportDailyHeartbeat()` (client)| Client-side heartbeat reporter (not shown here)         | shared in client plugin runtime synced via `sync-shared.mjs` |
| `/api/telemetry/summary` route   | Read telemetry summary, paginated and cached             | `market/worker/src/index.js` [140-160]() |
| `/api/like` POST route           | Register user like/unlike with Turnstile verification   | `market/worker/src/index.js` [60-90]() |
| `handleNpmBadge()`               | Generate download count and version badges for README   | `market/worker/src/npm-badge.js` (not shown) |
| Telemetry Dashboard SPA          | Interactive UI rendering KPI cards and charts           | `market/telemetry-view/src/page.js` [1-82]() |
| `accessVerified()`               | Verify Cloudflare Access JWT for telemetry dashboard    | `market/telemetry-view/src/index.js` [40-80]() |

---

## Environment Configuration & Secrets

- `TURNSTILE_SECRET`: Secret key for Cloudflare Turnstile CAPTCHA verification. Required to accept write events (`/api/like`, `/api/install`).
- `TELEMETRY_SALT`: Salt used to hash visitor IDs before storage. Protects raw visitor anonymity.
- `TELEMETRY_READ_KEY`: Secret key required to query telemetry summary endpoint. Enforces data access control.
- `ACCESS_TEAM`, `ACCESS_AUD`: Cloudflare Access app config for telemetry-view worker authentication.
- `GITHUB_TOKEN` (optional): To boost GitHub API quota for badge download count aggregation.

---

## Summary

This system implements a fully serverless backend solution running on Cloudflare Workers and D1, exposing a robust and privacy-conscious API for the DSH Web UI Marketplace, including:

- Marketplace voting and installation telemetry, protected with CAPTCHA and asset allowlist enforcement.
- Anonymous usage telemetry collection from all clients with strong privacy controls.
- Aggregated telemetry exposed via paginated, cached APIs and a secure, private telemetry dashboard.
- Badges for GitHub README to show curated npm download statistics.
- Static asset proxy and relay management support.
- Scalable edge caching and data pruning via scheduled cron triggers.

Together, these components enable a trusted and interactive marketplace backend tightly integrated with the DSH ecosystem.

---

# Sources

- `market/worker/src/index.js` [1-157]()
- `market/worker/src/telemetry.js` [1-152]()
- `market/worker/src/openapi.js` [1-148]()
- `market/worker/src/api-doc.js` [1-54]()
- `market/telemetry-view/src/index.js` [1-148]()
- `market/telemetry-view/src/page.js` [1-82]()
- `.agents/notes/implemented/feature/2026-08-26-telemetry-dashboard-pagination.md` [1-38]()
- `scripts/market-worker.test.mjs` [1-156]()
- `scripts/telemetry-view.test.mjs` [1-123]()

---

# Page: In-Client Market Card & Install Gateway

# In-Client Market Card & Install Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/dist/app.js](market/dist/app.js)
- [market/dist/index.html](market/dist/index.html)
- [market/src/app.js](market/src/app.js)
- [market/src/index.html](market/src/index.html)
- [packages/dsh-market/README.i18n.yaml](packages/dsh-market/README.i18n.yaml)
- [packages/dsh-market/README.md](packages/dsh-market/README.md)
- [packages/dsh-market/README.zh.md](packages/dsh-market/README.zh.md)
- [packages/dsh-market/lib/client.js](packages/dsh-market/lib/client.js)
- [packages/dsh-market/lib/client.js.map](packages/dsh-market/lib/client.js.map)
- [packages/dsh-market/lib/index.js](packages/dsh-market/lib/index.js)
- [packages/dsh-market/src/client/MarketCard.tsx](packages/dsh-market/src/client/MarketCard.tsx)
- [packages/dsh-market/src/client/index.ts](packages/dsh-market/src/client/index.ts)
- [packages/dsh-market/src/client/market.module.css](packages/dsh-market/src/client/market.module.css)
- [packages/dsh-market/src/routes.ts](packages/dsh-market/src/routes.ts)
- [packages/dsh-market/tests/client-apply.spec.tsx](packages/dsh-market/tests/client-apply.spec.tsx)
- [packages/dsh-market/tests/market-card.spec.tsx](packages/dsh-market/tests/market-card.spec.tsx)
- [packages/dsh-market/tests/routes.spec.ts](packages/dsh-market/tests/routes.spec.ts)
- [packages/skins/skin-center/src/http-utils.ts](packages/skins/skin-center/src/http-utils.ts)
- [packages/skins/skin-center/src/provenance.ts](packages/skins/skin-center/src/provenance.ts)
- [packages/skins/skin-center/src/routes-v2.ts](packages/skins/skin-center/src/routes-v2.ts)
- [packages/skins/skin-center/src/skin-repo.ts](packages/skins/skin-center/src/skin-repo.ts)
- [packages/skins/skin-center/tests/catalog-cache.spec.ts](packages/skins/skin-center/tests/catalog-cache.spec.ts)
- [packages/skins/skin-center/tests/routes-v2.spec.ts](packages/skins/skin-center/tests/routes-v2.spec.ts)
- [packages/skins/skin-center/tests/skin-repo.spec.ts](packages/skins/skin-center/tests/skin-repo.spec.ts)
- [scripts/market-build](scripts/market-build)
- [scripts/market-layout.test.mjs](scripts/market-layout.test.mjs)

</details>



This section covers the implementation details and data flow of the In-Client Market Card and Install Gateway components within the dsh-web codebase. It explains how the market card UI is structured, how Turnstile tokens are relayed for security, how the card form manages staged mutations for market settings, and how asset installation requests are routed. This page provides an in-depth technical breakdown of relevant classes, functions, data interactions, and integration points, along with mermaid diagrams mapping natural language concepts to code entities.

---

## 1. Purpose and Scope

The "In-Client Market Card & Install Gateway" feature provides a seamless interface embedded in the client UI for browsing, liking, and installing community assets from the dsh-market.com marketplace. Assets include skins, pets, plugins, and presets. The market card is a first-level settings section that fetches remote marketplace data with device-backed likes, supports asset installation via the host gateway or plugin manager service, and secures actions with Turnstile tokens verified by the marketplace origin.

This page details:  
- The **MarketCard UI** and its controller for staged settings and rendering  
- The **Turnstile token relay** mechanism for anti-bot verification  
- The **CardForm and staged mutations** managing market settings and user preferences  
- The **Asset install routes and gateway** that handle download/install requests for different asset types  

---

## 2. MarketCard UI & Controller

### 2.1 Overview

The market card is a React component presenting a UI with tabs for skins, pets, plugins, and presets fetched from the remote marketplace. It displays asset data, vote counts, install metrics, and provides one-click install buttons. Plugin installs route through the plugin manager service, while other assets invoke a local gateway.

### 2.2 `MarketCardController` Class

- **Location:** `packages/dsh-market/src/client/MarketCard.tsx` lines 56-83  
- **Role:** Bridges a settings scope (`SettingsScope<MarketSettings>`) to a reactive UI state form.  
- **Implementation:**  
  - Uses `CardForm` to manage fields; currently just an `enabled` boolean field to toggle the market card.  
  - Binds a snapshot store (`SnapshotStore<MarketCardState>`) to emit reactive state updates to the UI.  
  - Provides an `inject()` method that returns the face exposed to the slot system: hooks for subscription and form actions.  

```ts
class MarketCardController {
  private form: CardForm<MarketSettings>;
  private store: SnapshotStore<MarketCardState>;

  constructor(scope: SettingsScope<MarketSettings>) {
    this.form = new CardForm(scope, [booleanField('enabled')]);
    this.store = this.form.bind(() => this.projection());
  }

  private projection(): MarketCardState {
    return {
      ...this.form.shell(),
      enabled: this.form.field('enabled'),
    };
  }

  inject(): MarketCardFace {
    return { hooks: { marketCard: this.store }, ...this.form.actions() };
  }

  dispose(): void {
    this.form.dispose();
  }
}
```

- The component can reflect staged edits to settings and commit when saving.

### 2.3 MarketCard React Component

Though omitted here in detail, the `MarketCard` renders UI tabs, grids of asset cards, like buttons, install buttons, and links. It receives props from the controller (via injected hooks) and also manages remote data from APIs (`remote` prop), install counts, and gateway functions for install operations.

- Handles tabs for `skin`, `pet`, `plugin`, and `preset` assets.  
- Supports install buttons which call `install()` prop for asset downloads.  
- Displays vote counts pulled from `stats` included in the remote data.  
- Provides links to GitHub repositories for assets when available.  

This UI is styled via `market.module.css` with consistent theme support for light/dark modes.

---

## 3. Turnstile Token Relay

To protect install and like actions against abuse, the code relays Turnstile anti-bot tokens from the market origin `https://dsh-market.com` back into the client.

### 3.1 Overview and Mechanism

- **File:** `packages/dsh-market/lib/client.js` lines 10-83 (and original TS source in client/turnstile.ts).  
- **Concept:** Creates a hidden iframe that loads a Turnstile challenge widget from the market origin.  
- The client requests tokens by posting messages to the iframe and listening for tokens returned on the `message` event.

### 3.2 Key Functions

- `turnstileRequestId()`: Generates UUIDv4 to uniquely identify each token request. Works even without `crypto.randomUUID()` by manually crafting UUID bytes.  
- `challengeFrame()`: Ensures only one iframe is created and reused for sequential requests. Returns a promise resolved when iframe is ready.  
- `requestOne(action)`: Dispatches a single token request message to the iframe for the given Turnstile action (`market-like` or `market-install`). Listens for a matching response or timeout.  
- `marketTurnstileToken(action)`: Serializes all token requests into a promise chain to prevent parallel executions (since one invisible widget can only execute once at a time). Returns a Promise resolving to a Turnstile token string.

```ts
function marketTurnstileToken(action = TURNSTILE_ACTION_LIKE): Promise<string> {
  const request = chain.then(() => requestOne(action));
  chain = request.then(() => undefined, () => undefined);
  return request;
}
```

- Supports two actions:  
  - `TURNSTILE_ACTION_LIKE` for likes  
  - `TURNSTILE_ACTION_INSTALL` for install events

### 3.3 Data Flow

1. On an install or like action, `marketTurnstileToken()` is called to obtain a fresh Turnstile token.  
2. The function sends a postMessage request to the hidden iframe iframe loading the challenge widget.  
3. The iframe responds with a postMessage containing the token which is resolved.  
4. The token is then sent along with the API request to the market backend for validation.

### Diagram: Turnstile Token Relay Flow

```mermaid
sequenceDiagram
  participant Client as dsh Web Client
  participant Iframe as Hidden Turnstile Iframe (https://dsh-market.com)
  
  Client->>Iframe: Create iframe with /api/turnstile/challenge (once)
  Client->>Iframe: postMessage({source:"dsh-market-card", type:"request", action, id})
  Note right of Iframe: User completes Turnstile challenge
  Iframe->>Client: postMessage({source:"dsh-market-card", type:"token", token, id})
  Client->>Client: Resolve Turnstile token Promise
```

---

## 4. CardForm Staged Mutations for Market Settings

`CardForm` is a generic form state manager that handles staged edits, validation, and save/discard actions for plugin settings.

- `MarketCardController` instantiates a `CardForm` on the `enabled` boolean field which toggles the market card activation.  
- Form state (`CardShell`) includes availability, dirty flags, validity, saving state, and invalid state.  
- The card UI hooks into this state and actions, synchronizing reactive store snapshots with UI render cycles.  

This staged mutation approach enables smooth UX where users can adjust settings and save/discard changes atomically.

---

## 5. Asset Install Routes & Gateway

### 5.1 Install Source Bridge

- The card handles asset installation by calling injected gateway functions.

- **Plugin installs:**  
  - Use the pluginManager bridge (`PluginManagerService`) to manage plugin installations.  
  - This allows coordinating plugin enable/disable logic and integrity.

- **Other assets (skins, pets, presets):**  
  - Installed by requesting the local install gateway which downloads into the user’s DSH home directories.

- Installation state and success are reported back to the market for telemetry.

### 5.2 Gateway & Host Routes

- The gateway layer exposes HTTP routes on the host side to accept install commands (e.g. download skin assets).  
- The host-side routes perform installation and filesystem writes and report status back to client.

This clean separation enables in-client install requests to be safely handled with host authority.

---

## 6. Data Flow Diagram: Market Card, Turnstile & Install Gateway

```mermaid
flowchart TD
  UI[MarketCard React UI]
  Form[CardForm Staged Mutations]
  Ctrl[MarketCardController]
  Turnstile[Turnstile Token Relay]
  Gateway[Local Install Gateway]
  PluginMgr[PluginManager Service]
  MarketOrigin["https://dsh-market.com"]
  RemoteAPI[Market Remote API]
  
  UI -->|reads form state| Form
  UI -->|render tabs & cards| Ctrl
  UI -->|click install| Ctrl
  Ctrl -->|commit settings| Form
  Ctrl -->|request Turnstile token| Turnstile
  Turnstile -->|challenge iframe postMessage| MarketOrigin
  MarketOrigin -->|token response| Turnstile
  Ctrl -->|invoke install| Gateway
  Ctrl -->|invoke plugin install| PluginMgr
  Gateway -->|download asset| RemoteAPI
  PluginMgr -->|npm install plugin| RemoteAPI
  UI -->|fetch marketplace data| RemoteAPI
```

- The MarketCard UI interacts with the form and controller for settings.  
- On install, Turnstile tokens are requested from market origin asynchronously.  
- Asset install commands route either to the local gateway or plugin manager service.  
- Remote market API provides catalog and stats data.

---

## 7. Natural Language to Code Entity Mapping (Market Card Surface)

```mermaid
graph TD
  NatUI[Market Card UI]
  Ctrl[MarketCardController@MarketCard.tsx:56-83]
  CardForm[CardForm@settings-form.ts]
  Turnstile[marketTurnstileToken@turnstile.ts]
  Gateway[installCommand@install-source.ts]
  PluginMgrSvc[PluginManagerService@plugin-manager-bridge.ts]

  NatUI --> Ctrl
  Ctrl --> CardForm
  NatUI --> Turnstile
  NatUI --> Gateway
  NatUI --> PluginMgrSvc
```

This maps the user-accessible market card interface to the underlying TypeScript code modules responsible for state, tokens, and install commands.

---

## 8. Natural Language to Code Entity Mapping (Turnstile Token Relay)

```mermaid
graph TD
  MarketOrigin["Market Origin (https://dsh-market.com)"]
  Iframe["Hidden iframe (challenge URL)"]
  Client["Client JS Logic @turnstile.ts"]
  UUID["turnstileRequestId()"]
  RequestOne["requestOne(action)"]
  Chain["Serialized chain of token requests"]

  Client --> UUID
  Client --> RequestOne
  Client --> Chain
  RequestOne --> Iframe
  Iframe --> MarketOrigin
  MarketOrigin --> Iframe
  Iframe --> Client
```

- This shows the token relay lifecycle from client request to iframe challenge and response.

---

## 9. Key Source Files Summary

| File Path                                      | Lines / Sections                 | Description                                  |
|------------------------------------------------|--------------------------------|----------------------------------------------|
| `packages/dsh-market/src/client/MarketCard.tsx`| 56-83 (MarketCardController)    | Core controller managing card form & snapshots |
| `packages/dsh-market/lib/client.js`            | 10-83 (turnstile relay)         | Turnstile token relay iframe and messaging logic |
| `packages/dsh-market/src/client/settings-form.ts` | CardForm, staged mutation logic | Form state manager for settings cards       |
| `packages/dsh-market/src/client/install-source.ts` | install functions               | Asset install commands and validation        |
| `packages/dsh-market/src/client/plugin-manager-bridge.ts` | PluginManagerService interface  | Bridge to plugin install manager              |
| `packages/dsh-market/lib/market.module.css`    | UI styling                     | Market card UI styling CSS                    |

---

# Summary

The In-Client Market Card & Install Gateway feature is architected around a reactive settings form (`CardForm`) controlled by `MarketCardController`. It interfaces with a marketplace origin via a secure Turnstile token relay mechanism embedded in a hidden iframe to protect install and like actions. The UI presents marketplace asset data with dynamic vote/install counts and repository links, supporting seamless installs routed through an injected host gateway or the plugin manager service. This combination offers a tightly integrated, user-friendly market experience embedded in the dsh-web GUI.

---

### Sources

- `packages/dsh-market/src/client/MarketCard.tsx:1-163`  
- `packages/dsh-market/lib/client.js:10-83`  
- `packages/dsh-market/src/client/turnstile.ts` (inferred from lib/client.js mapping)  
- `packages/dsh-market/src/client/settings-form.ts` (CardForm)  
- `packages/dsh-market/src/client/install-source.ts`  
- `packages/dsh-market/src/client/plugin-manager-bridge.ts`  
- `packages/dsh-market/src/client/market.module.css`

---

# Page: Community Registries: Plugins, Pets & Presets

# Community Registries: Plugins, Pets & Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.md](.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.zh.md)
- [.agents/notes/implemented/feature/2026-09-09-community-agent-presets.i18n.yaml](.agents/notes/implemented/feature/2026-09-09-community-agent-presets.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-09-community-agent-presets.md](.agents/notes/implemented/feature/2026-09-09-community-agent-presets.md)
- [.agents/notes/implemented/feature/2026-09-09-community-agent-presets.zh.md](.agents/notes/implemented/feature/2026-09-09-community-agent-presets.zh.md)
- [market/dist/manifest.js](market/dist/manifest.js)
- [market/dist/manifest/pets.json](market/dist/manifest/pets.json)
- [market/dist/manifest/plugins.json](market/dist/manifest/plugins.json)
- [market/dist/manifest/presets.json](market/dist/manifest/presets.json)
- [market/dist/manifest/skins.json](market/dist/manifest/skins.json)
- [market/dist/sitemap.xml](market/dist/sitemap.xml)
- [market/dist/styles.js](market/dist/styles.js)
- [packages/dsh-community-plugins/README.i18n.yaml](packages/dsh-community-plugins/README.i18n.yaml)
- [packages/dsh-community-plugins/README.md](packages/dsh-community-plugins/README.md)
- [packages/dsh-community-plugins/README.zh.md](packages/dsh-community-plugins/README.zh.md)
- [packages/dsh-community-plugins/community.json](packages/dsh-community-plugins/community.json)

</details>



This page details the architecture and implementation of the community registries in the dsh-web platform for Plugins, Pets, and Presets. These registries underpin the community-driven extensions ecosystem, providing metadata catalogs, manifest formats, and server/client integration through the preset-center package and API endpoints used in the Workshop marketplace and dsh-market.com.

---

## 1. Overview and Purpose

The dsh-web ecosystem incorporates a marketplace-style registry architecture to enable:

- Integration of community-created **plugins** (extensions/enhancements to the DSH platform)
- **Pets** as companion desktop entities with rich animations
- **Presets**, which are composable agent configurations or prompt templates used for AI agents

Each asset type has a corresponding taxonomy JSON index, manifest schemas, and established consumption patterns. This registry ecosystem centralizes community metadata while leaving code deployment at external repositories.

### Key Terms

| Term       | Description                                                                                  |
|------------|----------------------------------------------------------------------------------------------|
| community.json | The master taxonomy file listing known community Plugins by metadata and repo references.|
| pets.json   | A manifest file detailing available Pets with animation manifests and assets.               |
| presets.json| A manifest file listing available AI agent Presets with metadata and associated files.      |
| preset-center | The dsh-web package managing Preset registrations, API endpoints for likes and installs.  |

---

## 2. community.json: The Plugin Taxonomy Source

The community plugin index data source is `community.json` located in the `packages/dsh-community-plugins/` directory. This JSON contains a curated list of third-party plugins as metadata entries referencing their external code repositories and npm packages if available.

Each plugin entry roughly contains:

- `id`: Unique canonical identifier
- `name` and `nameEn`: Localized and English plugin names
- `author`: Plugin author handle or organization
- `description` and `descriptionEn`: Localized and English descriptions
- `repo`: GitHub or other repository URL (mandatory)
- `npm`: Optional npm package name
- `category` and `subcategory`: Classification tokens used for filtering and sorting in the marketplace UI

The entries represent references only; the actual plugin code is never vendorized into dsh-web or the marketplace. This data is curated and validated by maintainers per community contribution guidelines documented in `docs/plugins.md`.

### Purpose & Consumers

- `community.json` is the **single source of truth** for community plugin metadata across both the dsh Workshop and the external dsh-market.com marketplace.
- The `scripts/market-build` script derives the downstream plugin manifest `manifest/plugins.json` from this file for consumption by the marketplace frontends.
- The package `@linxin666/dsh-client-ui-community-plugins` ships this index as metadata **without any UI**, serving as an inert data provider referenced in the aggregate build.

```mermaid
flowchart TD
  subgraph Metadata Source
    CJ[community.json (community plugin index)]
  end
  subgraph Build Pipeline
    MBuild[scripts/market-build]
    PluginManifest[manifest/plugins.json]
  end
  subgraph Clients
    Workshop[Workshop Store Plugin Catalog]
    MarketSite[dsh-market.com Plugin Manifest]
  end
  CJ --> MBuild --> PluginManifest
  PluginManifest --> Workshop
  PluginManifest --> MarketSite
```

Sources: `packages/dsh-community-plugins/community.json` (lines 1-135) and `market/dist/manifest/plugins.json` (lines 1-141), `packages/dsh-community-plugins/README.md` (lines 1-24).

---

## 3. pets.json and presets.json: Companion and AI Agent Registries

### Pets Manifest (pets.json)

Pets are companion desktop characters with rich animated states, rendered through different runtime frameworks like `sprite2d` or `frames2d`. The pet manifest is a JSON list containing pet metadata such as:

- `id`: Pet identifier string
- `displayName`: Human-readable name
- `rank`: Numeric sort order
- `renderer`: The animation renderer backend to use (e.g., `sprite2d`, `frames2d`)
- `spritesheet`: Path to spritesheet asset
- `previews`: Array of preview animations or images
- `tracks`: Array of named animation tracks (e.g., idle, running, waving)
- `files`: List of related asset files for the pet

The marketplace uses this manifest to serve pet listings and asset references, also enabling the dsh desktop Pet plugin to load and render them.

### Presets Manifest (presets.json)

Presets define composable AI agent configurations, often combining prompt templates, cordis YAML workflow files, and other assets. The preset manifest includes:

- `id`: Preset identifier
- `name` and `nameEn`: Localized names
- `rank`: Numeric order
- `files`: Related source files like `agent.cordis.yml` and `preset.yml`
- `category`: Classification, e.g., `"roleplay"`
- `author`, `description`, `version`, `tags`, and repository URL

These manifests are essential in enabling preset installation, display, and usage workflows in the marketplace and client UI.

### Manifest Derivation Pipeline

Both pets.json and presets.json are generated by the same build pipeline (`scripts/market-build`) that compiles and synchs index data from the community plugin sources and the preset/desktop plugin author manifests.

```mermaid
flowchart LR
  subgraph Registry Generation Scripts
    MB[scripts/market-build]
  end
  communityjson["community.json"]
  petsjson["pets.json (manifest)"]
  presetsjson["presets.json (manifest)"]

  communityjson --> MB
  MB --> petsjson
  MB --> presetsjson
```

Sources: `market/dist/manifest/pets.json`, `market/dist/manifest/presets.json`, `market/dist/manifest/plugins.json`

---

## 4. preset-center Package & Write Endpoints

The `preset-center` package embodies the integration glue and service logic for the **Preset** community registry. It provides:

- API handlers that allow client interactions such as liking presets, installation reporting, and querying preset metadata.
- Data validation ensuring presets are recognized in write endpoints alongside skins, pets, and plugins.
- Maintains server-side statistics buckets keyed by asset kind (`skin` / `pet` / `plugin` / `preset`) to aggregate likes and installs.
  
### Write Endpoint Support for Presets

An important historical note is that initially, write endpoints in the Cloudflare worker did **not** recognize the `preset` asset kind, only handling `skin`, `pet`, and `plugin`. This caused preset likes and install reports to be rejected with HTTP `400 invalid-params`.

The following fixes were applied to:

- Add `"preset"` to the `KINDS` set that validates incoming request asset types.
- Initialize separate durable buckets for preset stats and install counts.
- Extend OpenAPI schema and API documentation to include `preset` as first-class.
- Fix the internal mappings in tests to properly serve and exercise preset manifests.

This ensures all client and marketplace flows for presets now fully work, including like counts, install reporting, and stats aggregation.

### Architecture of the Write Endpoint

Clients send requests to endpoints such as `/api/like` and `/api/install` providing the asset kind and id. The worker verifies:

- The asset kind is known (`KINDS` includes `preset`).
- The asset is present in the allowlist (manifest cache).
- Turnstile captcha challenge passed.
- Writes the vote or install count into the appropriate D1 durable storage bucket.

The endpoints are guarded by this multi-layer validation. The same mechanism is used for skins, pets, and plugins.

```mermaid
sequenceDiagram
  Client->>CFWorker: POST /api/like { kind: "preset", id: "foo" }
  CFWorker->>ManifestCache: Validate asset id and kind
  ManifestCache-->>CFWorker: Confirm allowed
  CFWorker->>Turnstile: Challenge verification
  Turnstile-->>CFWorker: Success
  CFWorker->>D1DB: Increment preset votes bucket
  D1DB-->>CFWorker: Confirmation
  CFWorker-->>Client: 200 OK with updated like count
```

Sources: `.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.md` (lines 1-37)

---

## 5. Taxonomy & Manifest Data Flow Summary

### Relationship Between Natural Language Entities and Code Entities

The following diagrams summarize the relationship between community assets as named in the ecosystem ("Plugins", "Pets", "Presets") and the concrete code entities (files, packages, manifests, and endpoints).

#### Diagram 1: Community Asset Types to Manifest Artifacts and Data Sources

```mermaid
graph TB
  subgraph "Community Asset Types (Natural Language)"
    Plugins["Plugins"]
    Pets["Pets"]
    Presets["Presets"]
  end

  subgraph "Data Sources (JSON Taxonomy / Manifests)"
    communityjson["community.json (Plugin index)"]
    petsjson["pets.json (Pet manifest)"]
    presetsjson["presets.json (Preset manifest)"]
  end

  subgraph "Distribution & Usage"
    WorkshopStore["Workshop Store (UI catalog)"]
    dshMarketSite["dsh-market.com (Manifest-based)"]
    PluginHub["Plugin Hub plugin (UI manager)"]
    PetPlugin["Pet Plugin (rendering)"]
    PresetCenter["preset-center package + API endpoints"]
  end

  Plugins --> communityjson
  Pets --> petsjson
  Presets --> presetsjson

  communityjson --> WorkshopStore
  communityjson --> dshMarketSite
  petsjson --> WorkshopStore
  petsjson --> dshMarketSite
  presetsjson --> WorkshopStore
  presetsjson --> dshMarketSite

  WorkshopStore --> PluginHub
  dshMarketSite --> PresetCenter
  PresetCenter -->|API endpoints| Pets
  PresetCenter -->|API endpoints| Presets
```

#### Diagram 2: Code Artifacts Managing Preset Write Endpoints and Manifest Processing

```mermaid
graph TD
  subgraph Source Files & Scripts
    Scripts["scripts/market-build"]
    PresetManifest["manifest/presets.json"]
    PluginManifest["manifest/plugins.json"]
    PetManifest["manifest/pets.json"]
  end

  subgraph Server Components
    WorkerAPI["Cloudflare Worker API"]
    KINDS["KINDS set includes 'skin','pet','plugin','preset'"]
    D1Buckets["D1 Durable Buckets (stats/install counts)"]
  end

  Scripts --> PresetManifest
  Scripts --> PluginManifest
  Scripts --> PetManifest

  WorkerAPI --> KINDS
  WorkerAPI --> D1Buckets

  PresetManifest --> WorkerAPI

  D1Buckets --- WorkerAPI
```

Sources: `market/dist/manifest/plugins.json`, `market/dist/manifest/pets.json`, `market/dist/manifest/presets.json`, `.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.md` (lines 1-37)

---

## 6. Summary

- **community.json** centrally indexes publicly listed Plugins with author metadata, category, and links to repos.
- **pets.json** and **presets.json** are manifests that describe available Pets and Presets with metadata and asset references.
- The **preset-center** package manages preset-specific client API interactions, including the newly fixed support for likes and installation reports.
- The marketplace build pipeline (`scripts/market-build`) compiles manifests and taxonomy data from these sources.
- The Cloudflare Worker enforces validation including asset kind validation (`KINDS`), Turnstile challenge, and durable storage governance for writes.
- Correct triple registration (pipeline, client, Worker) of all asset kinds is critical for correct counting and visibility of marketplace assets.

This design ensures a consistent and maintainable pipeline for incorporating rich community-contributed extensions and agents into the DeepSeek Harness ecosystem, while robustly tracking their usage and popularity.

---

# References

- `packages/dsh-community-plugins/community.json:1-135`  
- `market/dist/manifest/plugins.json:1-141`  
- `market/dist/manifest/pets.json:1-168`  
- `market/dist/manifest/presets.json:1-221`  
- `.agents/notes/implemented/bug-fix/2026-09-10-preset-write-endpoints.md:1-37`  
- `packages/dsh-community-plugins/README.md:1-24`

---

# Page: Desktop Application

# 6. Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.md](.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.zh.md](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.zh.md)
- [desktop/README.i18n.yaml](desktop/README.i18n.yaml)
- [desktop/README.md](desktop/README.md)
- [desktop/README.zh.md](desktop/README.zh.md)
- [desktop/src/attention-observer.js](desktop/src/attention-observer.js)
- [desktop/src/main.cjs](desktop/src/main.cjs)
- [desktop/src/preload.cjs](desktop/src/preload.cjs)
- [desktop/src/runtime.cjs](desktop/src/runtime.cjs)
- [desktop/tests/attention.test.mjs](desktop/tests/attention.test.mjs)
- [desktop/tests/runtime.test.mjs](desktop/tests/runtime.test.mjs)

</details>



This section presents a high-level overview of the DeepSeek Harness (DSH) Desktop Application, an Electron-based desktop wrapper that bundles the DSH host and the web profile into a cohesive installable app for macOS and Windows. It leverages a dedicated internal Node.js runtime, integrated presets, and native desktop integrations to provide a seamless, zero-dependency desktop experience that runs independently but side-by-side with the user's existing `dsh web` CLI instances.

---

## 6.1 Purpose and Scope

The Desktop Application (`desktop/` folder) exists to:

- Create a native Electron shell that runs the DSH Web GUI as a desktop app.
- Bundle:
  - Its own Node.js runtime (with npm and pnpm),
  - The DSH host binary,
  - A preinstalled, bundled web profile that includes the full `dsh-web` plugin collection and official web bundles.
- Manage its own instance of the DSH host on a dedicated loopback port exclusive from the plain CLI defaults, to avoid interference.
- Seed the user's DSH profiles from a built-in, version-validated bundled profile,
- Enforce a single-instance window per machine,
- Provide a secure and sandboxed browser window environment with strict local loopback-only navigation,
- Offer background attention reminders via native UI capabilities, which the web GUI alone cannot provide,
- Enable in-app plugin management via the bundled pnpm runtime.

These features allow the app to launch and run out of the box without requiring Node, npm, or any separate `dsh` CLI setups on the user machine, while sharing the user's existing DSH data directory (`~/.dsh`) safely. The Desktop Application lives alongside any user-launched `dsh web` processes, each with separate hosts, ports, and GUI sessions.

---

## 6.2 Core Architectural Components

The Desktop Application primarily consists of:

- **Electron Main Process (`main.cjs`):**  
  Owns lifecycle management of the spawned DSH host process, the Electron browser window, IPC communication channels, and system integrations such as filesystem access, shell operations, and window management.  
  It starts by seeding the local `~/.dsh/profiles/web` if missing, with the bundled profile seed, then spawns the host on a dedicated loopback port (never the default CLI 3080/3081). It waits for the host to print a tokenized GUI URL and then loads this URL into the secure renderer window. On quitting, it requests graceful host shutdown.  
  It also implements background attention reminder policy, reacting to signals from the renderer to flash the taskbar or play system sounds under controlled cooldowns.  
  (See [desktop/src/main.cjs:1-198]())

- **Runtime Helpers (`runtime.cjs`):**  
  Pure helper functions without direct Electron dependencies for managing host runtime paths, environment variable setup, DSH home resolution, profile seeding actions, port scanning, and token parsing. These simplify testing and ensure correct environment isolation for the embedded host process.  
  (See [desktop/src/runtime.cjs:1-158]())

- **Preload Script (`preload.cjs`):**  
  Exposes a minimal secure IPC bridge to the web GUI renderer, limited to an attention notification API and status/error event handlers. There is no Node integration or direct host access here; the GUI communicates to the host purely over HTTP loopback, with the preload serving as the channel for attention signals (such as approval requests or conversation turn completions) from the GUI DOM observer to the main process.  
  (See [desktop/src/preload.cjs:1-27]())

- **Attention Observer (`attention-observer.js`):**  
  Injected pure browser script that runs inside the GUI page after each load. It uses a mutation observer on the DOM to detect significant conversation events via specific data-attributes (hooks) and reports these attention signals (`approval`, `completed`, `interrupted`) to the preload bridge.  
  This feature addresses issue #1498, enabling native taskbar flashes and system sounds when the user’s attention is required, something not possible in a pure web environment.  
  (See [desktop/src/attention-observer.js:1-143]())

---

## 6.3 Desktop Application Lifecycle Overview

Below is a simplified diagram illustrating the main runtime flow and the relationship between the shell components, the bundled host, and the web GUI profile:

```mermaid
flowchart TB
  App[Electron Desktop App (main.cjs)]
  Seed[Profile Seed (resources/runtime/profile-web)]
  Host[DSH Host Process (spawned Node.js host)]
  Loopback[Dedicated Loopback Port 3082-3181]
  GUI[Electron BrowserWindow (web GUI loaded from loopback URL)]
  Preload[Preload Bridge (preload.cjs)]
  Observer[Attention Observer (attention-observer.js)]
  HostLog[Host Log Stream]

  App --> Seed
  App --> Host
  Host -. exposes GUI URL .-> Loopback
  Loopback --> GUI
  GUI --> Preload
  GUI --> Observer
  Observer --> Preload
  Preload --> App
  Host -. logs stdout/stderr .-> HostLog
  App -->|Graceful shutdown| Host
```

- The Electron main process seeds the profile directory if missing, spawns the host process using the bundled runtime on a dedicated port, and waits for the host to announce the local GUI URL with a per-process token.
- The BrowserWindow loads the GUI from this loopback URL with strict navigation restrictions.
- The Attention Observer runs inside the GUI context, watching the DOM for interaction signals and reporting them back to the main process via the preload bridge.
- The main process manages window focus, background attention flashing, and host lifecycle events.
- Host logs are captured and exposed for error reporting and diagnostics.

Sources: [desktop/src/main.cjs:1-198](), [desktop/src/runtime.cjs:1-158](), [desktop/src/preload.cjs:1-27](), [desktop/src/attention-observer.js:1-143]()

---

## 6.4 Port Management and Isolation

The Desktop Application carefully manages loopback ports to avoid conflicting with the plain `dsh web` CLI. The key port design is:

- **Reserved CLI Ports:** `3080` and `3081` belong to the plain `dsh web` CLI instances and are never used by the Desktop app.
- **Desktop Port Range:** `3082` to `3181` is dedicated for the desktop host process, ensuring stable port assignment across launches.
- **Fallback:** If the preferred range is exhausted, the app falls back to an OS-assigned ephemeral port.

This isolation guarantees the Desktop Application and the user's CLI instances can run simultaneously without interfering.

```mermaid
graph LR
  CLI["dsh web CLI"] --> Ports3080_3081["Ports 3080-3081 (Reserved)"]
  DesktopApp["Desktop App Host"] --> PortsDesktop["Ports 3082-3181 (Dedicated for desktop)"]
  DesktopApp --> PortFallback["Fallback: OS-assigned ephemeral port"]
```

Port reservation and scanning logic are implemented in runtime helpers.

Sources: [desktop/src/runtime.cjs:10-23](), [desktop/tests/runtime.test.mjs:11-25]()

---

## 6.5 Profile Seeding and Version Management

At startup, the Desktop Application seeds the user's DSH profile directory (~/.dsh/profiles/web) from the bundled profile-web seed if the profile is missing or outdated.

- The seed marker file `.dsh-desktop-seed.json` records the bundled runtime version stamp to detect updates.
- Profiles without this marker are considered user-managed and left untouched.
- On reseeding, the user’s `cordis.patch.yml` layer is preserved, so customizations survive upgrades.

This ensures the desktop app runs a consistent baseline of plugins and web bundles while respecting user modifications.

Sources: [desktop/src/runtime.cjs:25-26, 86-120](), [desktop/tests/runtime.test.mjs:85-119]()

---

## 6.6 Security and Sandboxing Model

The desktop wrapper enforces a strict security model with the following guarantees:

- The DSH host only binds to `127.0.0.1` localhost; requests to bind publicly (`0.0.0.0`) are rejected by the host.
- The Electron BrowserWindow has **no Node integration**, runs with **context isolation** and **sandboxing enabled**.
- Renderer navigation is restricted strictly to the localhost GUI URL and local splash/error pages.
- External links open in the user’s default system browser instead of inside the app window.
- The preload IPC bridge is minimal and only exposes a narrow attention signaling channel and error/status reporting.
- The bundled Node.js distributions and downloaded payloads are integrity-verified at build time.
- The application only writes into its resolved `$DSH_HOME`, Electron logs, and its own installation directory, avoiding rogue writes.

This is designed to minimize attack surface and safeguard user data.

Sources: [desktop/README.md:69-75](), [desktop/src/main.cjs:180-190]()

---

## 6.7 Background Attention Reminders

A unique feature of the desktop app is the **background attention reminder system** that notifies the user when:

- A run requires approval,
- A conversation turn ends,
- A turn ends with an error or interruption.

### How it works:

- The **Attention Observer** (`attention-observer.js`) is injected into the GUI page after each load and watches the DOM for semantic data attributes indicating run or turn statuses.
- It reports `approval`, `completed`, or `interrupted` signals via the preload bridge.
- The main process validates the signals and, if the window is unfocused, flashes the taskbar and/or plays a system beep sound according to user-configurable policies (`desktop-attention.json`).
- A 4-second cooldown coalesces bursts of signals, and focused windows suppress alerts.
- This work-around exists because browser-based GUIs cannot flash taskbar icons or play system sounds directly.

```mermaid
sequenceDiagram
  GUI->>Observer: DOM mutation detected (run waiting, turn ended)
  Observer->>Preload: notify('approval' | 'completed' | 'interrupted')
  Preload->>MainProcess: ipcRenderer.send('desktop:attention', { kind })
  MainProcess->>MainProcess: validate signal & enforce cooldown
  alt Window unfocused
    MainProcess->>Taskbar: flashFrame (taskbar)
    MainProcess->>System: play beep
  else Window focused
    Note right of MainProcess: Do nothing
  end
```

The signals and observer logic are designed with robustness and non-intrusiveness in mind, avoiding false positives due to reloads or session switches.

Sources: [desktop/src/attention-observer.js:1-143](), [desktop/src/preload.cjs:6-26](), [desktop/src/main.cjs:53-77](), [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md]()

---

## 6.8 Single-Instance Behavior and Window Management

The app is single-instance per machine:

- On second launches by the user, the existing window is restored and focused, rather than starting a new instance.
- Programmatic launches (CLI helpers, background retries) do not steal focus or raise the window to avoid annoying focus-stealing loops.
- When the main window closes, the app initiates a graceful shutdown of the host process.
- The host is stopped gracefully with a SIGTERM (or `taskkill /T` on Windows) and forcibly killed after 5 seconds if necessary.

This behavior guarantees smooth user experience without multiple window clutter or orphaned host processes.

Sources: [desktop/src/runtime.cjs:34-60](), [desktop/src/main.cjs:37-92]()

---

## 6.9 In-App Plugin Management Support

The Desktop Application supports managing DSH plugins from inside itself by:

- Forwarding plugin commands (`dsh plugin add/remove`) to the bundled pnpm (version 11.24.0 installed alongside the bundled npm) within the packaged Node.js runtime.
- Users do not need to install Node or pnpm separately to manage plugins.
- This tightly integrated runtime environment maintains consistency with the repository toolchain.

This promotes ease of use and seamless workflows by shipping a fully-contained environment.

Sources: [desktop/README.md:13]()

---

## 6.10 Links to Child Pages

For more detailed technical information on the Desktop Application's implementation, please refer to the following child pages:

- **[Electron Main, Runtime & Preload](#6.1)**  
  Detailed exploration of `main.cjs` including window and second-instance handling, spawning and monitoring the host process in `runtime.cjs`, and the preload bridge plus attention observer mechanics.

- **[Desktop Build & Packaging](#6.2)**  
  Build system details covering `build-runtime.mjs`, fetching the Node runtime binaries, post-pack steps, `electron-builder` configuration, the bundled profile-web workspace, and release workflows.

---

# Summary Table

| Aspect                        | Description                                                                                      | Code References                                                                              |
|-------------------------------|--------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| Electron Shell                | Runs DSH Web GUI in sandboxed BrowserWindow with no Node.js integration                       | `desktop/src/main.cjs`, `desktop/src/preload.cjs`                                           |
| Bundled Host Process          | Spawns embedded host on dedicated loopback port, manages lifecycle                           | `desktop/src/main.cjs`                                                                       |
| Profile Seeding & Updates     | Seeds bundled profile to user `~/.dsh`, preserves user overrides                              | `desktop/src/runtime.cjs`                                                                    |
| Port Isolation                | Avoids CLI ports 3080/3081, prefers 3082-3181, falls back to OS ephemeral ports                 | `desktop/src/runtime.cjs`, `desktop/tests/runtime.test.mjs`                                  |
| Background Attention Reminders| Injects DOM observer to emit signals; main flashes taskbar & plays sounds respecting cooldown   | `desktop/src/attention-observer.js`, `desktop/src/preload.cjs`, `desktop/src/main.cjs`      |
| Single-Instance Management    | Focus existing window on second launch; graceful host shutdown on quit                         | `desktop/src/runtime.cjs`, `desktop/src/main.cjs`                                            |
| Plugin Management Support     | Enables in-app plugin add/remove via bundled pnpm inside the embedded runtime                  | `desktop/README.md`                                                                          |
| Security Model                | Loopback-only host, strict navigation rules, sandboxed context isolation in BrowserWindow      | `desktop/src/main.cjs`, `desktop/README.md`                                                 |

---

This overview summarizing the architecture, runtime behavior, important policies, and desktop-specific features facilitates understanding the Desktop Application's role and integration in the DSH ecosystem.

For detailed implementation and build instructions, see the linked child pages:

- [Electron Main, Runtime & Preload](#6.1)  
- [Desktop Build & Packaging](#6.2)  

---

# End of Section 6

Sources:  
- [desktop/src/main.cjs:1-198]()  
- [desktop/src/runtime.cjs:1-158]()  
- [desktop/src/preload.cjs:1-27]()  
- [desktop/src/attention-observer.js:1-143]()  
- [desktop/tests/runtime.test.mjs:11-25,85-119]()  
- [desktop/README.md:5-82]()  
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md]()

---

# Page: Electron Main, Runtime & Preload

# Electron Main, Runtime & Preload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.md](.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.zh.md](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.zh.md)
- [desktop/README.i18n.yaml](desktop/README.i18n.yaml)
- [desktop/README.md](desktop/README.md)
- [desktop/README.zh.md](desktop/README.zh.md)
- [desktop/src/attention-observer.js](desktop/src/attention-observer.js)
- [desktop/src/main.cjs](desktop/src/main.cjs)
- [desktop/src/preload.cjs](desktop/src/preload.cjs)
- [desktop/src/runtime.cjs](desktop/src/runtime.cjs)
- [desktop/tests/attention.test.mjs](desktop/tests/attention.test.mjs)
- [desktop/tests/runtime.test.mjs](desktop/tests/runtime.test.mjs)

</details>



This page documents the implementation details of the DeepSeek Harness (DSH) desktop application, focusing on the Electron main process (`main.cjs`), the shared runtime helpers for spawning and managing the bundled host process (`runtime.cjs`), and the renderer preload bridge (`preload.cjs`) responsible for attention signaling between the GUI and the main process. Additionally, it covers the attention observer injected into the GUI document to detect interaction signals related to user attention and background reminders.

## Purpose and Scope

The DSH desktop wrapper is built using Electron. It embeds a bundled Node.js runtime and the dsh host process, seeding a local profile and hosting the Web GUI in a sandboxed BrowserWindow. The desktop app manages:

- Window lifecycle and single-instance focus behavior.
- Spawning and supervising its own bundled Node host process on dedicated loopback ports.
- Injecting a preload script into the GUI renderer that exposes an IPC bridge for attention signals.
- Injecting a DOM observer into the GUI page that detects semantic user interactions and propagates attention signals.
- Applying an attention policy on the main process to flash the taskbar and play a system alert sound when the window is backgrounded and relevant signals occur.

This page explains the key classes, functions, and data flows involved.

---

## 1. Electron Main Process (`main.cjs`)

### Overview

The Electron main process script is the desktop app entry point. It:

- Manages a single BrowserWindow instance (`mainWindow`) that displays the dsh Web GUI.
- Spawns a dedicated dsh host child process (`hostChild`) using the bundled Node runtime on a stable assigned port.
- Waits for the host to print a tokenized GUI URL and loads it in the window.
- Handles second-instance launches to focus the existing window.
- Applies the attention policy to flash the window and beep based on signals.
- Provides error display and retry logic on host launch failures.

### Lifecycle and Window Management

- On app startup, the bundled profile is seeded if missing in `$DSH_HOME/profiles/web`.
- The `startHost` function spawns the host process with a configured port and environment.
- The host prints a tokenized URL once ready; this URL is captured from its stdout and used to load the window.
- The created `BrowserWindow` disables Node integration with sandboxing and context isolation. Navigation outside the loopback GUI is blocked; external links open in the system browser.
- A single instance lock is applied; second launches either silently fail or focus the open window depending on command line args.
- On window close or app quit, the host process is gracefully terminated with SIGTERM (or Windows `taskkill`), forcibly killed after a timeout.

### Attention Signaling

- Attention signals from the renderer are received by an IPC handler listening on `'desktop:attention'`.
- The `raiseAttention(kind)` method applies a cooldown and only raises attention (taskbar flash, beep) if the window is unfocused.
- The attention configuration is loaded once from `$DSH_HOME/desktop-attention.json`.
- The main process also listens to events like retry requests, reveal log requests, and quit signals from the preload bridge.

### Logging

- Host output is logged to a ring buffer (`logTail`) and optionally to a log file.
- The latest host output lines are sent to the renderer for display on error pages.

---

### Key Functions & Data Flow

```mermaid
flowchart TD
  A[App Start] --> B[Seed profile if missing]
  B --> C[Assign desktop loopback port]
  C --> D[startHost(runtime, home, port)]
  D --> E[spawn host process]
  E --> F[Host stdout → parseTokenUrlLine]
  F -->|tokenUrl| G[Load BrowserWindow with token URL]
  G --> H[GUI loads with sandboxed preload]
  H --> I[Inject attentionObserver.js]
  I --> J[Renderer detects attention signals]
  J --> K[preload bridge: ipcRenderer.send 'desktop:attention']
  K --> L[main process ipcMain 'desktop:attention']
  L --> M[raiseAttention(kind)]
  M -->|if window backgrounded + cooldown| N[flashFrame & beep]
```

---

### Notable Code Entities

| Entity                | Description                                                               | Location                  |
|-----------------------|---------------------------------------------------------------------------|---------------------------|
| `mainWindow`          | Electron BrowserWindow instance hosting the GUI.                          | `src/main.cjs` (lines 43, 176-191) |
| `hostChild`           | Node.js child process running the bundled dsh host.                       | `src/main.cjs` (lines 44, 99-124)  |
| `startHost()`         | Spawns the host child process with resolved environment & port.           | `src/main.cjs` (lines 99-124)       |
| `stopHost()`          | Gracefully or forcibly terminates the host child process.                 | `src/main.cjs` (lines 127-158)       |
| `raiseAttention()`    | Implements cooldown and attention policy: flashes & beeps taskbar icon.  | `src/main.cjs` (lines 68-77)       |
| `attentionConfig`     | Loaded attention settings controlling flash and sound behaviors.          | `src/main.cjs` (lines 53-57)         |
| `createWindow()`      | Configures and returns the main BrowserWindow with appropriate options.   | `src/main.cjs` (lines 176-194)      |

Sources: `desktop/src/main.cjs:1-198`()

---

## 2. Runtime Helpers (`runtime.cjs`)

### Purpose

This module contains pure Node.js helpers for:

- Determining stable loopback ports for spawning the desktop host.
- Resolving paths to the bundled runtime binaries and profile seeds.
- Constructing the environment variables for the spawned host child.
- Managing the profile seeding lifecycle (detecting when to seed, reseed, or leave a profile).
- Checking runtime versions and reading version stamps.
- Helper functions related to handling multiple app instances and their launch arguments.

It purposely does **not** import Electron APIs so it can be unit-tested under plain Node.js runtime.

---

### Key Aspects

#### Loopback Ports

- The desktop app avoids the default `dsh web` CLI ports (3080, 3081).
- It uses a dedicated port base (3082) and range span (up to 100 ports) for its own hosts.
- If all preferred ports are in use, it falls back to OS-assigned ports.

#### Runtime Path Resolution

- `resolveRuntimePaths(resourcesRoot, platform, arch, packaged=true)` determines the directories of bundled Node.js, the host binary, and profile seeds.
- It handles both packaged and developmental layouts with platform-specific subfolders (`node-mac-arm64`, `node-win-x64`, etc).

#### DSH_HOME Resolution

- `resolveDshHome(env, homedir)` determines the data home directory based on environment variables or defaults to `~/.dsh`.

#### Environment Construction

- `childEnv(home, nodeHome, platform, baseEnv, extraNodePaths)` builds the process environment:
  - Prepends bundled Node bin to PATH.
  - Normalizes case-insensitive PATH and NODE_PATH variables on Windows.
  - Sets DSH_HOME for the child.
  - Removes `ELECTRON_RUN_AS_NODE` to prevent confusion.

#### Profile Seed Lifecycle

- The app uses `.dsh-desktop-seed.json` marker files to detect profiles it seeded.
- `profileAction(profilePath, expectedStamp)` returns `"seed"`, `"reseed"`, or `"leave"` based on current profile state.
- `applyProfileSeed(seedDir, profileDir, action, stamp, metadata)` applies or re-applies the profile seed while preserving user patch layers.

#### Second Instance Launch Filtering

- Functions to identify programmatic launches vs user launches by argument inspection.
- Filter window focus raising to avoid focus stealing loops for programmatic runs.

---

### Essential Functions & Concepts

| Function / Constant           | Description                                                        | Lines           |
|------------------------------|--------------------------------------------------------------------|-----------------|
| `RESERVED_PORTS`              | Ports 3080, 3081 used by plain `dsh web`.                         | 18-20           |
| `DESKTOP_PORT_BASE` & `_SPAN`| Dedicated stable port range start and size.                        | 21-23           |
| `resolveRuntimePaths()`       | Returns paths to Node, host binary, profile seed, and stamp file. | 72-89           |
| `resolveDshHome()`            | Resolves effective DSH_HOME directory.                            | 98-105          |
| `childEnv()`                  | Constructs environment for host child including PATH adjustment.  | 131-158         |
| `profileAction()`             | Determines whether to seed, reseed, or leave the profile.         | ~180-210 (partial, not fully shown) |
| `isProgrammaticLaunch()`      | Detects programmatic second-instance launches to avoid raising.    | 42-44           |
| `shouldRaiseWindowOnSecondInstance()` | Checks if the window should be raised on second launch.    | 54-60           |

---

### Runtime Workflow Diagram

```mermaid
flowchart TD
  A[Resolve DSH_HOME] --> B[Resolve bundled runtime paths]
  B --> C[Select dedicated loopback port]
  C --> D[Decide profile action (seed/reseed/leave)]
  D --> E[Apply profile seed if needed]
  E --> F[Construct child environment]
  F --> G[Spawn host process with environment & port]
  G --> H[Host process runs the networked dsh host]
```

Sources: `desktop/src/runtime.cjs:1-158`(), `desktop/tests/runtime.test.mjs:1-153`()

---

## 3. Preload Bridge (`preload.cjs`)

### Purpose

The preload script runs in the Electron renderer process but outside the Web GUI's context (context isolated). It exposes a narrow IPC bridge to enable the GUI page to notify the Electron main process of attention signals.

Since the Web GUI itself communicates with the dsh host over HTTP, no other integration is needed here.

---

### Provided APIs

The preload exposes a global `window.desktop` object with methods:

- `notify(kind)`  
  Sends an IPC message `'desktop:attention'` with a sealed set of kinds: `'approval'`, `'completed'`, `'interrupted'`.

- `onStatus(callback)`  
  Registers a listener for `'desktop:status'` events from the main process to receive status text.

- `onError(callback)`  
  Registers a listener for `'desktop:error'` events carrying error info.

- `retry()`  
  Sends `'desktop:retry'` message to request a host restart.

- `revealLog()`  
  Sends `'desktop:reveal-log'` message to open the host log file externally.

- `quit()`  
  Sends `'desktop:quit'` message to terminate the app.

IPC messages are received and dispatched by the main process accordingly.

---

### Code Entity

| Entity           | Description                                           | Location             |
|------------------|-------------------------------------------------------|---------------------|
| `contextBridge`  | Electron API to safely expose IPC methods in preload. | `src/preload.cjs` (lines 12-27) |

Sources: `desktop/src/preload.cjs:1-28`()

---

## 4. Attention Observer (`attention-observer.js`)

### Purpose

Because the dsh GUI is a web app unaware of the Electron shell, the desktop app must detect when the user needs to be notified about significant events (approvals, conversation turn completions, interruptions) to produce taskbar flashes or beeps when the window is in the background.

To that end, `attention-observer.js` is injected into the GUI page after every successful document load, but only if the URL is in the desktop host loopback range (not splash or error pages). It:

- Watches the DOM for changes using a `MutationObserver`.
- Reads cumulative counts of marked DOM nodes matching semantic selectors.
- Determines transitions (rising edges) in counts to detect new attention events.
- Reports those signal kinds (`approval`, `completed`, `interrupted`) to the preload bridge.

---

### Semantic Selectors and Signal Mapping

| Selector                                        | Counted Nodes / Meaning                                           | Signal Kind   |
|------------------------------------------------|------------------------------------------------------------------|--------------|
| `:is([data-approval-key], [data-question-key], [data-plan-review-key])` | Number of composer panels shown waiting for user input.          | `approval`   |
| `[data-chat-flow-kind="turn-tail"]`             | Number of ended conversation turns.                              | `completed`  |
| `[data-chat-flow-kind="turn-error"]`            | Number of ended conversation turns with error reason.           | `interrupted`|
| `[data-state="stopped"]`                         | Number of tool calls interrupted by the user.                   | `interrupted`|

The signals are derived only on count increases. Decreases in counts (e.g., switching conversations or reloading) do not trigger signals.

---

### Attention Detection Flow

```mermaid
graph LR
  A[Initial DOM snapshot counts] --> B[MutationObserver detects changes]
  B --> C[Schedule 1.5s settle delay]
  C --> D[Read new DOM counts]
  D --> E[Compare to previous counts]
  E --> F{Count increases?}
  F -- Yes --> G[Emit signal(s) for each increase kind]
  F -- No --> H[No action]
  G --> I[Send signals to preload bridge via `notify(kind)`]
```

---

### Observer Installation

- The script installs itself globally once per page load.
- The API also exports pure functions for testing:
  - `readAttentionState(root)` returns the counts object.
  - `decideAttention(previous, next)` returns list of signals.
  - `installAttentionObserver(window)` installs observer and returns a disposer.

---

### Relations to Other Components

- The observer runs in the **GUI renderer main world**.
- Signals are sent through the preload bridge (`ipcRenderer`) to the main process.
- The main process policy enforces cooldown and only raises attention if the window is unfocused.

---

### Code Entity Summary

| Entity                    | Role                                                           | Location               |
|---------------------------|----------------------------------------------------------------|------------------------|
| `installAttentionObserver()` | Sets a MutationObserver on the document detects DOM changes. | `src/attention-observer.js` |
| `decideAttention(prev, next)` | Determines which attention signals to emit.                 | `src/attention-observer.js` |
| `notify(kind)`             | Preload bridge IPC call to main process.                      | `src/preload.cjs`       |

Sources: `desktop/src/attention-observer.js:1-144`(), `desktop/src/preload.cjs:1-28`(), `desktop/tests/attention.test.mjs:1-105`()

---

## 5. Combined Data Flow: Desktop Attention Signal Path

```mermaid
flowchart TD
  GUI_PAGE["User interacts with GUI"]
  ATTENTION_OBSERVER["attention-observer.js (DOM MutationObserver)"]
  PRELOAD_BRIDGE["preload.cjs exposes desktop.notify(kind)"]
  IPC_RENDERER["ipcRenderer.send('desktop:attention', {kind})"]
  IPC_MAIN["ipcMain.on('desktop:attention')"]
  MAIN_PROCESS["main.cjs: raiseAttention(kind)"]
  ATTENTION_POLICY["Attention cooldown & policy"]
  BROWSER_WINDOW["BrowserWindow flashing & beep"]

  GUI_PAGE --> ATTENTION_OBSERVER
  ATTENTION_OBSERVER --> PRELOAD_BRIDGE
  PRELOAD_BRIDGE --> IPC_RENDERER
  IPC_RENDERER --> IPC_MAIN
  IPC_MAIN --> MAIN_PROCESS
  MAIN_PROCESS --> ATTENTION_POLICY
  ATTENTION_POLICY --> BROWSER_WINDOW
```

---

## Summary Table of Files and Roles

| File                          | Role                                  |
|-------------------------------|-------------------------------------|
| `src/main.cjs`                | Electron main process: window, spawn, attention policy |
| `src/runtime.cjs`             | Pure helpers: runtime paths, env, ports, profile seeding |
| `src/preload.cjs`             | Exposes IPC bridge to GUI for attention signals |
| `src/attention-observer.js`  | Injected DOM MutationObserver to detect attention events in GUI |
| `tests/runtime.test.mjs`      | Unit tests for runtime.cjs pure helpers |
| `tests/attention.test.mjs`    | Unit tests for attention observer and related logic |
| `README.md` and `README.zh.md` | Desktop app usage and design overview with attention details |

---

## References and Sources

- Desktop Electron main process implementation and host lifecycle:  
  `desktop/src/main.cjs:1-198`()

- Runtime helpers for bundled executable management and environment:  
  `desktop/src/runtime.cjs:1-158`(), `desktop/tests/runtime.test.mjs:1-153`()

- Preload bridge exposing IPC APIs:  
  `desktop/src/preload.cjs:1-28`()

- Attention observer DOM scanning and signal decision logic:  
  `desktop/src/attention-observer.js:1-144`(), `desktop/tests/attention.test.mjs:1-105`()

- Desktop README describing high-level operation and attention reminders:  
  `desktop/README.md:1-82`(), `desktop/README.zh.md:1-86`()

---

This completes the detailed technical overview of the Electron main process, runtime helpers, preload bridge, and the attention observer integration in the DeepSeek Harness desktop application.

---

# Page: Desktop Build & Packaging

# Desktop Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.i18n.yaml](.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.md](.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.md)
- [.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.zh.md](.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.zh.md)
- [.agents/notes/implemented/simplification/2026-09-04-remove-dsh-perf.i18n.yaml](.agents/notes/implemented/simplification/2026-09-04-remove-dsh-perf.i18n.yaml)
- [.agents/notes/implemented/simplification/2026-09-04-remove-dsh-perf.md](.agents/notes/implemented/simplification/2026-09-04-remove-dsh-perf.md)
- [.agents/notes/implemented/simplification/2026-09-04-remove-dsh-perf.zh.md](.agents/notes/implemented/simplification/2026-09-04-remove-dsh-perf.zh.md)
- [.agents/notes/implemented/testing/2026-09-06-windows-ci-lanes-for-desktop.i18n.yaml](.agents/notes/implemented/testing/2026-09-06-windows-ci-lanes-for-desktop.i18n.yaml)
- [.agents/notes/implemented/testing/2026-09-06-windows-ci-lanes-for-desktop.md](.agents/notes/implemented/testing/2026-09-06-windows-ci-lanes-for-desktop.md)
- [.agents/notes/implemented/testing/2026-09-06-windows-ci-lanes-for-desktop.zh.md](.agents/notes/implemented/testing/2026-09-06-windows-ci-lanes-for-desktop.zh.md)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [desktop/electron-builder.yml](desktop/electron-builder.yml)
- [desktop/package.json](desktop/package.json)
- [desktop/runtime/host/pnpm-lock.yaml](desktop/runtime/host/pnpm-lock.yaml)
- [desktop/runtime/host/pnpm-workspace.yaml](desktop/runtime/host/pnpm-workspace.yaml)
- [desktop/runtime/profile-web/package.json](desktop/runtime/profile-web/package.json)
- [desktop/runtime/profile-web/pnpm-lock.yaml](desktop/runtime/profile-web/pnpm-lock.yaml)
- [desktop/runtime/profile-web/pnpm-workspace.yaml](desktop/runtime/profile-web/pnpm-workspace.yaml)
- [desktop/scripts/after-pack.cjs](desktop/scripts/after-pack.cjs)
- [desktop/scripts/build-runtime.mjs](desktop/scripts/build-runtime.mjs)
- [desktop/scripts/fetch-node.mjs](desktop/scripts/fetch-node.mjs)

</details>



This section details the build and packaging processes for the Electron-based desktop application in the dsh-web codebase. It covers the staged runtime payload assembly, Electron builder configuration, the bundled `profile-web` workspace integration, key build scripts, and the GitHub Actions workflow automating desktop releases.

---

## 6.2.1 Purpose and Overview

The Electron desktop app bundles:

- A pinned, self-contained Node.js runtime for multiple platforms.
- A locked version of the `@deepseek-ai/dsh` host Node.js application with its full dependency closure.
- A pre-installed web profile workspace containing essential GUI plugins and skins, bundled as one package.
  
This setup enables a zero-configuration, single-install desktop experience without user environment dependencies. The packaging ensures platform compatibility (macOS arm64/x64 and Windows x64), and incorporates robust verification and staging steps verified in CI.

---

## 6.2.2 Runtime Payload Assembly (`build-runtime.mjs`)

The script `desktop/scripts/build-runtime.mjs` is the core build tool responsible for assembling the runtime payload shipped inside the desktop app's resources. It stages two main runtime parts inside the `desktop/resources/runtime/` directory:

- `host/`: the pinned `@deepseek-ai/dsh` host application and its dependencies.
- `profile-web/`: the bundled pre-installed web profile workspace including the `@linxin666/dsh-web-all` plugin collection.

### Implementation Details

- **Staging Structure:** For each part (`host` and `profile-web`), essential files such as `package.json`, `pnpm-workspace.yaml`, `pnpm-lock.yaml`, and `node_modules` directories are copied from the `desktop/runtime/<part>/` source directories to the staging output `desktop/resources/runtime/<part>/`.

- **PNPM Install and Retry:** The script invokes `pnpm install` within each runtime part folder to install its dependencies and produce a complete `node_modules` tree. It retries up to 3 times on transient install errors, logging detailed output for diagnosis.

- **Symlink Removal:** Because symlinks are problematic for installers (not preserved reliably), the script removes all `.bin` command shim directories within `node_modules`, which typically contain symlinks, ensuring a purely real-file tree.

- **Symlink Assertion:** After staging, it asserts no symlinks remain anywhere inside the staged `node_modules` trees. Any detected symlink causes the build to fail.

- **Cloudflared Windows Binary Patch:** The "cloudflared" package postinstall installs a single platform binary; since the desktop app ships multi-platform, the script explicitly downloads and stages the Windows-specific `cloudflared.exe` binary into the right `node_modules` path for the profile-web payload if missing or invalid.

- **Multi-Platform Support:** The PNPM workspaces for both runtime parts use `nodeLinker: hoisted` with `supportedArchitectures` set covering macOS and Windows on arm64/x64, producing multi-platform, real-file installations that survive copying by installers.

- **Error Handling:** The staging respects missing lockfiles (optional), and any critical error (pnpm failure, missing files, symlinks) throws with descriptive messages.

### Data Flow Summary

```mermaid
flowchart TD
  A[desktop/runtime/host] -->|pnpm install & copy| B[Staging host part]
  A2[desktop/runtime/profile-web] -->|pnpm install & copy| B2[Staging profile-web part]
  B & B2 --> C[Remove .bin symlink dirs]
  C --> D[Assert no symlinks]
  D --> E[Patch cloudflared Windows exe]
  E --> F[desktop/resources/runtime/]
```

---

## 6.2.3 Profile-Web Workspace Bundling

The `profile-web` runtime part is a pnpm workspace located at `desktop/runtime/profile-web/`, configured specifically to bundle the official web GUI profile plugins.

- **Key Dependency:** This workspace depends on the `@linxin666/dsh-web-all` aggregate package (currently pinned to version `0.3.19`), which bundles all GUI plugins into a single install target.

- **Workspace Settings:** The profile-web workspace uses `nodeLinker: hoisted` with peer auto-install disabled and specifies platform architectures supported.

- **Rationale:** Bundling this entire workspace, including the `node_modules`, ensures that the pre-installed plugin collection exposes correct flattened dependencies and precise version pins, forming a consistent, offline-ready web profile launchable by the Electron desktop app’s internal host Node.js runtime.

---

## 6.2.4 Fetching Official Node.js Runtimes (`fetch-node.mjs`)

The script `desktop/scripts/fetch-node.mjs` downloads and verifies official Node.js distributions for the platforms targeted by the desktop app:

- macOS arm64 and x64 (tar.gz archives)
- Windows x64 (zip archive)

### Key Points

- **Verification:** Each downloaded archive is verified against its SHA256 checksum using the Node.js project's `SHASUMS256.txt` file for the given Node version (default `v24.20.0`).

- **Extraction:** Archives are extracted preserving symlinks as-is because the official Node.js tarballs include relative symlinks critical for correct npm CLI operation.

- **Copying:** The extracted directory trees are copied into `desktop/resources/runtime/node-<os>-<cpu>/`, preserving symlinks.

- **Sanity Checks:** The script ensures no symlinks escape the runtime staging root or dangle, which could cause runtime errors.

- **Skipping:** If a Node runtime directory exists with the expected version marker (`.node-version`), download and re-extract are skipped unless forced.

---

## 6.2.5 Electron Builder Configuration

The desktop app is built using `electron-builder` configured via `desktop/electron-builder.yml`.

- The configuration references the staged runtime payload under `resources/runtime/` to be bundled as `extraResources`.

- The app packages multiple installers targeting Windows (NSIS, zip) and macOS (dmg, zip) covering arm64 and x64 architectures.

- The multi-platform Node.js runtimes and bundled host/profile-web parts allow a single installer to cover all user platforms.

- The configuration includes settings for file associations, application metadata, and platform-specific signer options (currently unsigned for internal builds).

---

## 6.2.6 After-Pack Hook (`after-pack.cjs`)

During Electron app packaging, a Node.js script `desktop/scripts/after-pack.cjs` is executed after packaging to perform final adjustments or checks on the build output.

- This script can add tasks like:

  - Copying or patching additional files.
  - Performing post-processing on packaged assets.
  - Reporting or logging package contents.

Although not detailed here, this hook is part of the build pipeline ensuring final correctness before installers are built.

---

## 6.2.7 Desktop Release Workflow (`.github/workflows/desktop-release.yml`)

The GitHub Actions workflow automates the release of the desktop application upon version tags matching `v*` (e.g., `v0.3.19`), or manually on dispatch.

### Workflow Jobs

- **windows-smoke:** Runs on a `windows-latest` runner to:

  - Checkout the code at the release tag or given ref.
  - Seed the profile-web with the aggregate version matching the release tag.
  - Run `npm run prepare-runtime` to invoke `build-runtime.mjs`.
  - Smoke test the bundled Windows runtime payload by booting the host Node.js app within an empty `DSH_HOME`.
  - Poll the host to verify the GUI HTTP endpoints respond correctly.

- **desktop:** Runs on `macos-latest` and depends on `windows-smoke` success to:

  - Build the Electron app installers using `electron-builder`.
  - Attach built installers and zipped archives to the GitHub Release.

### Key Characteristics

- **Version Synchronization:** The profile-web's pinned aggregate package version is synchronized to the release tag, ensuring bundled plugins match the release source.

- **Cross-platform Build:** The payload for Windows is staged and smoke-tested before macOS packages are built to assure payload validity.

- **Timeouts and Retries:** Long timeout windows and polling with proper exit codes ensure robustness before artifacts upload.

### Workflow Summary Diagram

```mermaid
flowchart TD
  Trigger["Release Tag Push or Manual"]
  Trigger --> WindowsSmoke["windows-smoke job"]
  WindowsSmoke --> CheckoutWin["Checkout ref"]
  WindowsSmoke --> SeedProfile["Seed profile-web dependencies"]
  WindowsSmoke --> BuildRuntime["Run build-runtime.mjs"]
  WindowsSmoke --> SmokeTest["Smoke test Windows payload"]
  WindowsSmoke --> WindowsSuccess["If success"]
  WindowsSuccess --> DesktopBuild["desktop job (macos-latest)"]
  DesktopBuild --> ElectronBuild["Run electron-builder"]
  ElectronBuild --> Upload["Attach artifacts to GitHub Release"]
```

---

## 6.2.8 Summary of Key Files

| File Path                             | Purpose                                    |
|-------------------------------------|--------------------------------------------|
| `desktop/scripts/build-runtime.mjs` | Assembles runtime payload (host + profile-web), installs deps, stages for packaging. |
| `desktop/scripts/fetch-node.mjs`    | Downloads and stages official Node.js binaries for multi-platform support. |
| `desktop/runtime/profile-web/`       | Contains the bundled profile workspace with GUI plugins and skins. |
| `desktop/runtime/host/`              | Contains the pinned `@deepseek-ai/dsh` host app and dependencies. |
| `.github/workflows/desktop-release.yml` | CI workflow for release: payload staging, smoke tests, and packaging. |
| `desktop/electron-builder.yml`      | Electron Builder configuration for packaging installers. |
| `desktop/scripts/after-pack.cjs`    | Post-packaging hook script for adjustments after package build. |

---

## 6.2.9 Technical Data Flow Mermaid Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
  subgraph Build Process
    BR[Build Runtime (build-runtime.mjs)]
    FN[Fetch Node.js Binaries (fetch-node.mjs)]
    ED[Electron Builder (electron-builder.yml)]
    AP[After-Pack Hook (after-pack.cjs)]
    CI[CI Workflow (desktop-release.yml)]
  end
  
  subgraph Runtime Components
    HOST[Host runtime folder: desktop/runtime/host/]
    PROFILE[Profile workspace: desktop/runtime/profile-web/]
    NODEJS[Node.js runtime staged: resources/runtime/node-<os>-<cpu>/]
    PAYLOAD[Staged runtime payload: desktop/resources/runtime/]
  end
  
  subgraph Release Cycle
    TAGS[GitHub Release Tags vX.Y.Z]
    JOBS[GitHub Actions jobs: windows-smoke, desktop]
  end
  
  TAGS --> CI
  CI --> FN --> NODEJS
  CI --> BR --> HOST
  CI --> BR --> PROFILE
  BR --> PAYLOAD
  PAYLOAD --> ED
  ED --> AP
  AP --> CI
  JOBS --> CI
```

---

## 6.2.10 Key Design Decisions

- Bundling Node.js distributions per platform prevents dependency on Electron's embedded Node version, which is patched and insufficient for the host's required engine range.

- Ship a complete dependency closure with no symlinks to ensure installers and runtime copies work properly across platforms.

- Profile is seeded with a marker `.dsh-desktop-seed.json` to manage re-seeding logic on user machines when the build runtime version changes.

- Sharing the user's standard `~/.dsh` directory preserves existing CLI installations and avoids siloed configurations.

- The desktop app spawns its own independent host process at runtime, managing lifetime and authentication tokens securely.

- Windows smoke tests validate the built payload can start and serve the GUI correctly before deploying installers.

---

## 6.2.11 References to Source Code

- Runtime staging and payload assembly: `desktop/scripts/build-runtime.mjs:1-154`  
- Official Node.js fetch and verification: `desktop/scripts/fetch-node.mjs:1-148`  
- Profile-web pnpm workspace config (multi-arch supports): `desktop/runtime/profile-web/pnpm-workspace.yaml:1-47`  
- Host runtime pnpm workspace (multi-platform with hoisted deps): `desktop/runtime/host/pnpm-workspace.yaml:1-147`  
- Desktop release GitHub Actions workflow with smoke tests and packaging: `.github/workflows/desktop-release.yml:1-186` (shown portion)  
- Preinstalled profile-web `package.json` manifest: `desktop/runtime/profile-web/package.json:1-18`  
- Agent note explaining design reasoning: `.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.md:1-43`  
- After-pack hook script (not fully shown), located at `desktop/scripts/after-pack.cjs`

---

This concludes the detailed technical overview of the Desktop Build & Packaging process in the dsh-web repository.

---

### Sources

- `desktop/scripts/build-runtime.mjs`  
- `desktop/scripts/fetch-node.mjs`  
- `desktop/runtime/profile-web/pnpm-workspace.yaml`  
- `desktop/runtime/host/pnpm-workspace.yaml`  
- `desktop/runtime/profile-web/package.json`  
- `.github/workflows/desktop-release.yml`  
- `.agents/notes/implemented/architecture/2026-09-03-electron-desktop-app.md`

---

# Page: Engineering Workflow & Tooling

# Engineering Workflow & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-review-routes.json](.github/pr-review-routes.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-assign-pr-reviewers.yml](.github/workflows/auto-assign-pr-reviewers.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/pr-contribution-rules.yml](.github/workflows/pr-contribution-rules.yml)
- [.github/workflows/reject-docs-pr.yml](.github/workflows/reject-docs-pr.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ISSUE_TRIAGE.md](ISSUE_TRIAGE.md)
- [PR_TRIAGE.md](PR_TRIAGE.md)
- [docs/archive/dev-flow-changeover-2026-08-20.md](docs/archive/dev-flow-changeover-2026-08-20.md)
- [docs/development.md](docs/development.md)
- [docs/dsh-web-banner.png](docs/dsh-web-banner.png)
- [docs/dsh-web-banner.zh.jpg](docs/dsh-web-banner.zh.jpg)
- [docs/dsh-web-social.jpg](docs/dsh-web-social.jpg)
- [docs/plugins.md](docs/plugins.md)
- [package.json](package.json)
- [scripts/banner/banner.html](scripts/banner/banner.html)
- [scripts/banner/shoot.mjs](scripts/banner/shoot.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



This section offers a high-level overview of the engineering workflow and tooling that supports development, maintenance, and contribution in the dsh-web repository. It outlines the key areas of automation such as Continuous Integration (CI), release processes, verification scripts, contribution guidelines, and the agent note system that codifies knowledge and collaboration.

Detailed, technical specifics for each aspect are covered in child pages linked herein. This page serves to orient contributors and maintainers with how these pieces fit together in the big picture.

---

## Purpose and Scope

The dsh-web repository is a monorepo containing DeepSeek Harness (DSH) Web GUI plugins, skins, the marketplace, and the desktop wrapper. It operates with a carefully orchestrated set of automation and scripts to enforce quality, consistency, and maintainability. The engineering workflow is designed to uphold repository rules, automate PR review and testing, manage releases, and facilitate community contributions.

This parent page introduces these core subsystems. For detailed technical and operational instructions, please refer to the corresponding child pages:

- [CI/CD & Release Pipeline](#7.1)
- [Verification Scripts & Testing](#7.2)
- [Contribution, PR Review & Issue Automation](#7.3)
- [Agent Notes & Skills (.agents/)](#7.4)

---

## CI/CD & Release Pipeline

The repository uses GitHub Actions workflows to automate builds, tests, and releases ensuring every change meets quality gates before integration.

- **CI workflow** runs on pushes and PR updates, executing a sequence of steps: installs dependencies with `pnpm install`, performs type checking, runs various package and shared checks (`skin-center:check`, `community:check`, `aggregate:check`), builds, tests, script tests, documentation checks, and more.
- **Release workflow** triggers on semantic version tags (e.g. `vX.Y.Z`) to publish packages. Version consistency across packages is verified before release.
- The marketplace deployment uses a special `deploy-market.yml` workflow alongside scripts to build and deploy its static assets and worker backend.
- Scripts verify registry and version metadata and verify rollout is consistent and safe.
- SDK cohort upgrades synchronize version constraints and compatibility across the whole monorepo.

All build and release orchestration is configured declaratively in `.github/workflows/ci.yml`, `.github/workflows/release.yml`, and `.github/workflows/deploy-market.yml`, complemented by npm scripts (e.g. `market:build`, `deploy:market`) and node scripts like `scripts/verify-version.mjs`.

```mermaid
flowchart TB
  subgraph GitHub Actions
    CI[CI Workflow (ci.yml)]
    Release[Release Workflow (release.yml)]
    DeployMarket[Marketplace Deploy (deploy-market.yml)]
  end
  subgraph Local Scripts
    VerifyVersion[verify-version.mjs]
    MarketBuild[market-build script]
    DeployScript[deploy-market script]
  end

  PRs -->|Trigger| CI
  Tags(vX.Y.Z) -->|Trigger| Release
  Release -->|Invoke| VerifyVersion
  Release -->|Trigger| DeployMarket

  MarketBuild -->|Produce artifacts| DeployScript
  DeployMarket -->|Deploy artifacts| DeployScript

```

**Sources:**  
- `.github/workflows/ci.yml` (configuration inferred from ci check steps in `scripts/pr-review.mjs` lines 139-150)  
- `.github/workflows/release.yml` (triggered on version tag, `scripts/verify-version.mjs` usage described in [CONTRIBUTING.md:174-176]())  
- `scripts/deploy-market` and `market:build` in `package.json` scripts [package.json:42-44]()  
- `scripts/pr-review.mjs` (build step sequence) [scripts/pr-review.mjs:139-150]()

---

## Verification Scripts & Testing

Verification and testing are integral to maintaining code quality and documentation consistency.

- **Verification scripts** include linters and auditors such as `verify-docs.mjs`, `i18n-audit.mjs` for localization key consistency and CJK text detection, `runtime-deps-check.mjs` to detect runtime dependency issues, and `inject-contract` checks.
- **End-to-end testing** is supported with `e2e-mount.sh` script to validate mounting and integration scenarios.
- **Unit and integration tests** use vitest suites with shared helpers for cross-package validation.
- Continuous integration runs these checks as mandatory gates before allowing merges.
- These scripts are also runnable locally via npm scripts (`pnpm docs:check`, `pnpm i18n:check`, `pnpm test`, `pnpm test:scripts`, `pnpm test:mount`).

```mermaid
graph LR
  Changes --> VerifyDocs[verify-docs.mjs]
  Changes --> I18nCheck[i18n-audit.mjs]
  Changes --> RuntimeDepsCheck[runtime-deps-check.mjs]
  Changes --> InjectContract[inject-contract]
  Changes --> E2ETest[e2e-mount.sh]
  Changes --> UnitTest[vitest suites]

  VerifyDocs --> CI[CI Gate]
  I18nCheck --> CI
  RuntimeDepsCheck --> CI
  InjectContract --> CI
  E2ETest --> CI
  UnitTest --> CI
```

**Sources:**  
- Scripts mentioned in `package.json` under scripts section [package.json:31-44]()  
- Script usage references in `docs/development.md` [docs/development.md:23-62]()  
- `scripts/pr-review.mjs` mentioning test and docs checks in build steps [scripts/pr-review.mjs:139-150]()

---

## Contribution, PR Review & Issue Automation

The repository strictly controls contribution flows to maintain quality and structure.

- **PR scope is limited** to four content categories only: plugin application (community plugins), skin addition, pet addition, and agent preset addition. Other code changes such as bug fixes or feature enhancements require prior issue discussion and are not accepted as direct PRs.
- **PR template** enforces filling sections with a summary, affected packages, PR categories and types, local validation evidence, AI coding disclosure, codebase synchronization confirmation, and visual fix evidence if applicable.
- **PR review automation** via the `pr-review.mjs` script performs offline multi-PR reviews:
  - Enforces commit message format (Conventional Commits without emoji),
  - Checks PR size limits (max added/deleted lines),
  - Blocks forbidden paths (node_modules, keys),
  - Detects secrets, emoji,
  - Validates PR template completeness,
  - Runs build sequences in ephemeral worktrees for full verification.
- **GitHub workflows** use rules defined in `.github/workflows/pr-contribution-rules.yml` to enforce contribution rules automatically during PR events.
- **Automatic triage and assignment** routes PRs by category using `.github/pr-review-routes.json` assigning reviewers/assignees according to code area.
- **Issue triage follows strict labeling, duplication detection, classification, and closure processes** to ensure maintainable backlog.

```mermaid
flowchart LR
  Developer -->|Submit PR| GH[GitHub PR]
  GH -->|Trigger| PRRulesWorkflow[PR Rules Workflow (.github/pr-contribution-rules.yml)]
  GH -->|Trigger| PRAutoAssign[Auto Assign Reviewers Workflow (.github/auto-assign-pr-reviewers.yml)]
  Developer -->|Run locally| PRReviewScript[scripts/pr-review.mjs]

  PRReviewScript --> CheckSize
  PRReviewScript --> CheckSecrets
  PRReviewScript --> CheckCommits
  PRReviewScript --> BuildValidate

  PRRulesWorkflow -->|Block PR with Issues| GH
  PRAutoAssign --> AssignReviewersAssignees
```

**Sources:**  
- PR template file `.github/pull_request_template.md` [`.github/pull_request_template.md:1-150`]()  
- PR review script `scripts/pr-review.mjs` detailed rules and logic [scripts/pr-review.mjs:1-185]()  
- PR review routes `.github/pr-review-routes.json` [`.github/pr-review-routes.json:1-101`]()  
- Contribution rules workflow `.github/workflows/pr-contribution-rules.yml` [`.github/workflows/pr-contribution-rules.yml:1-159`]()  
- Contribution guide `CONTRIBUTING.md` [CONTRIBUTING.md:1-187]()  
- Daily dev workflow documented in `docs/development.md` [docs/development.md:1-62]()  
- Issue triage documented in `ISSUE_TRIAGE.md` [ISSUE_TRIAGE.md:1-95]()

---

## Agent Notes & Skills (.agents/)

The repository includes an internal knowledge base and AI skill system under the `.agents/` directory.

- This knowledge base codifies the lifecycle of agent notes: proposed, implemented, or rejected notes capture decision records and design details to inform ongoing development.
- Notes also contain i18n localization key pairs to ensure internationalization consistency.
- Repository agent skills are defined and loaded, such as coding assistance, context navigation, failure recovery, and domain-specific task support.
- The agent note lifecycle ensures research, design decisions, architecture changes, and ongoing engineering knowledge are documented and integrated into the AI-powered workflow.
- These notes and skills system support the contributor ecosystem by guiding proper coding conventions, showing context use, and improving decision traceability.

```mermaid
graph TD
  Subgraph Agents
    NoteLifecycle[(Note Lifecycle)]
    I18nPairs[(i18n note pairs)]
    Skills[(Agent Skills)]
  end
  Development --> Agents
  Agents --> NoteLifecycle
  Agents --> I18nPairs
  Agents --> Skills

  NoteLifecycle --> "docs/AGENTS.md"
  Skills --> ".agents/skills/dsh-web-agent-coding/SKILL.md"
  I18nPairs --> ".agents/notes/README.md"
```

**Sources:**  
- Repository instructions `AGENTS.md` describing `.agents/` role [AGENTS.md:1-90]()  
- Mention of note lifecycle and i18n pairs [AGENTS.md:52-55]()  

---

# Summary Diagram: Engineering Workflow Overview

```mermaid
graph TD

  Developer[Developer]
  Codebase["dsh-web Monorepo"]
  PR[Pull Requests]
  LocalValidation["Local Validation & Scripts"]
  CI[CI/CD & Release Pipelines]
  Verification["Verification & Testing"]
  Contribution["Contribution Process & PR Review"]
  AgentKnowledge["Agent Notes & Skills"]
  IssueTriage["Issue Triage & Labeling"]

  Developer --> PR
  Developer --> LocalValidation
  PR --> Contribution
  Contribution --> CI
  CI --> Verification
  Verification --> CI
  CI -->|On Release Tag| ReleasePipeline[Release Pipeline]

  AgentKnowledge --> Developer
  IssueTriage --> Contribution

  subgraph "Automation & Tooling"
    CI
    Contribution
    Verification
    IssueTriage
    ReleasePipeline
  end

  subgraph "Code & Knowledge"
    Codebase
    AgentKnowledge
  end

  Codebase --> CI
  Codebase --> Verification
  Codebase --> AgentKnowledge
```

---

# Links to Detailed Subpages

For deep details and operational manuals, refer to the following child pages:

- [CI/CD & Release Pipeline](#7.1) — Includes discussion of `ci.yml`, `release.yml`, `deploy-market.yml` workflows, release notes and asset generation scripts, registry & version checks, rollout verification, and SDK cohort upgrades.

- [Verification Scripts & Testing](#7.2) — Covers detailed use of verification scripts like `verify-docs`, localization checks, runtime dependency validations, injectable contract verifications, end-to-end mounting tests, and unit test setups using vitest.

- [Contribution, PR Review & Issue Automation](#7.3) — Explains PR review automation via `pr-review.mjs`, the PR template enforcement, review routing logic by code area, issue template usage, issue labeling and assignment workflows, and triage documents.

- [Agent Notes & Skills (.agents/)](#7.4) — Describes the `.agents/` directory with its knowledge base notes lifecycle (proposed, implemented, rejected), i18n note pairs, and repository AI agent skills.

---

# Recommended Work Cycle for Contributors

1. Develop locally in branches from `dev`.
2. Run local verification scripts (`pnpm test`, `pnpm typecheck`, `pnpm docs:check`, `pnpm i18n:check`).
3. Validate PRs using `node scripts/pr-review.mjs` locally or trust CI automated checks.
4. Submit PR with filled PR template following contribution rules.
5. Review and address automated CI feedback.
6. Engage in issue triage and labeling if contributing features or bug fixes.
7. Maintain agent notes to document significant design and architecture decisions.

---

This page presents a cohesive overview of the engineering workflow around the dsh-web repo's tooling and automation pillars. It bridges natural language descriptions of processes with concrete code entities such as scripts, workflows, and config files to orient maintainers and contributors effectively.

**Sources:**  
- `AGENTS.md` [AGENTS.md:1-72]()  
- `package.json` scripts [package.json:18-44]()  
- `.github/pull_request_template.md` [`.github/pull_request_template.md:1-150`]()  
- `scripts/pr-review.mjs` [scripts/pr-review.mjs:1-185]()  
- `.github/pr-review-routes.json` [`.github/pr-review-routes.json:1-101`]()  
- `.github/workflows/ci.yml` and `.github/workflows/release.yml` (inferred from CI steps and release process)  
- `docs/development.md` [docs/development.md:1-62]()  
- `CONTRIBUTING.md` [CONTRIBUTING.md:1-187]()  
- `ISSUE_TRIAGE.md` [ISSUE_TRIAGE.md:1-95]()

---

# Page: CI/CD & Release Pipeline

# 7.1 CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-09-09-sdk-cohort-0.1.5-alpha.2.md](.agents/notes/implemented/architecture/2026-09-09-sdk-cohort-0.1.5-alpha.2.md)
- [.agents/notes/implemented/architecture/2026-09-09-sdk-cohort-0.1.5-alpha.2.md.i18n.yaml](.agents/notes/implemented/architecture/2026-09-09-sdk-cohort-0.1.5-alpha.2.md.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-09-sdk-cohort-0.1.5-alpha.2.zh.md](.agents/notes/implemented/architecture/2026-09-09-sdk-cohort-0.1.5-alpha.2.zh.md)
- [.agents/notes/implemented/architecture/2026-09-10-sdk-cohort-0.1.5-rc.1.md](.agents/notes/implemented/architecture/2026-09-10-sdk-cohort-0.1.5-rc.1.md)
- [.agents/notes/implemented/architecture/2026-09-10-sdk-cohort-0.1.5-rc.1.zh.md](.agents/notes/implemented/architecture/2026-09-10-sdk-cohort-0.1.5-rc.1.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-root-alias-exact-aggregate-pin.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-root-alias-exact-aggregate-pin.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-root-alias-exact-aggregate-pin.md](.agents/notes/implemented/bug-fix/2026-09-10-root-alias-exact-aggregate-pin.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-root-alias-exact-aggregate-pin.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-root-alias-exact-aggregate-pin.zh.md)
- [.agents/notes/implemented/feature/2026-08-30-repo-root-installable-alias.i18n.yaml](.agents/notes/implemented/feature/2026-08-30-repo-root-installable-alias.i18n.yaml)
- [.agents/notes/implemented/feature/2026-08-30-repo-root-installable-alias.md](.agents/notes/implemented/feature/2026-08-30-repo-root-installable-alias.md)
- [.agents/notes/implemented/feature/2026-08-30-repo-root-installable-alias.zh.md](.agents/notes/implemented/feature/2026-08-30-repo-root-installable-alias.zh.md)
- [.agents/notes/implemented/process/2026-08-25-workshop-deploys-from-dev.i18n.yaml](.agents/notes/implemented/process/2026-08-25-workshop-deploys-from-dev.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-25-workshop-deploys-from-dev.md](.agents/notes/implemented/process/2026-08-25-workshop-deploys-from-dev.md)
- [.agents/notes/implemented/process/2026-08-25-workshop-deploys-from-dev.zh.md](.agents/notes/implemented/process/2026-08-25-workshop-deploys-from-dev.zh.md)
- [.agents/notes/implemented/process/2026-09-08-release-v0.3.18.i18n.yaml](.agents/notes/implemented/process/2026-09-08-release-v0.3.18.i18n.yaml)
- [.agents/notes/implemented/process/2026-09-08-release-v0.3.18.md](.agents/notes/implemented/process/2026-09-08-release-v0.3.18.md)
- [.agents/notes/implemented/process/2026-09-08-release-v0.3.18.zh.md](.agents/notes/implemented/process/2026-09-08-release-v0.3.18.zh.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-market.yml](.github/workflows/deploy-market.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/release-notes/v0.3.14.md](docs/release-notes/v0.3.14.md)
- [scripts/lib/family-packages.mjs](scripts/lib/family-packages.mjs)
- [scripts/lib/rollout-verify.mjs](scripts/lib/rollout-verify.mjs)
- [scripts/lib/root-alias-pin.mjs](scripts/lib/root-alias-pin.mjs)
- [scripts/release-assets.mjs](scripts/release-assets.mjs)
- [scripts/release-assets.test.mjs](scripts/release-assets.test.mjs)
- [scripts/release-notes.mjs](scripts/release-notes.mjs)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)
- [scripts/rollout-verify.sh](scripts/rollout-verify.sh)
- [scripts/rollout-verify.test.mjs](scripts/rollout-verify.test.mjs)
- [scripts/root-alias-pin.test.mjs](scripts/root-alias-pin.test.mjs)
- [scripts/verify-registry.mjs](scripts/verify-registry.mjs)
- [scripts/verify-registry.test.mjs](scripts/verify-registry.test.mjs)
- [scripts/verify-version.mjs](scripts/verify-version.mjs)

</details>



This section documents the implementation and workflow of the continuous integration, continuous delivery, release automation, and deployment pipeline for the `dsh-web` monorepo. It covers the GitHub Actions workflows (`ci.yml`, `release.yml`, `deploy-market.yml`), supporting scripts (release notes generation, release assets packaging, version/registry verification), rollout verification procedures, and SDK cohort upgrade practices.

---

## 1. Overview

The `dsh-web` repository employs GitHub Actions to implement automated pipelines that:

- Run CI checks on pushes and pull requests, including linting, building, testing, and artifact validation.
- Automate release workflows triggered by pushing Git tags.
- Deploy marketplace assets to a Cloudflare Workers backend on relevant changes to the `dev` branch.
- Generate bilingual release notes from git commit history.
- Verify version consistency between the git tag and all package versions.
- Validate npm registry presence of all published packages post-release.
- Package released versions from npm tarballs for attachment as GitHub Release assets.
- Execute rollout verification scripts to confirm that upgrades and installs behave as expected.
- Lock SDK cohort versions across the family of packages to avoid runtime incompatibility.

The pipeline enforces strict date/version consistency, prohibits premature usage of unreleased package versions, and manages the synchronization of hundreds of interdependent packages via a monorepo build and publish process.

---

## 2. CI Workflow - `.github/workflows/ci.yml`

**Trigger:**

- Runs on every push to `main` and `dev` branches.
- Runs on every pull request.
- Manual dispatch is supported.

**Key Steps:**

1. **Checkout & Setup:**
   - Uses `actions/checkout@v5`.
   - Sets up Node.js 22 with `pnpm` caching.
   - Lints workflow YAML files via a Docker container.
   - Installs dependencies with `pnpm install --frozen-lockfile --ignore-scripts` to avoid rebuilding artifacts.

2. **Checks and Tests:**
   - Runs TypeScript typecheck.
   - Runs consistency checks: 
     - `pnpm sync-shared:check`: verifies shared host code sync.
     - `pnpm skin-center:check`: checks skin center consistency.
     - `pnpm community:check`: verifies community index integrity.
     - `pnpm libs:check`: fingerprints committed `lib/` bundles against source (must run before build).
   - Executes full `pnpm build`.
   - Runs unit and integration tests:
     - Regular tests `pnpm test`.
     - Script tests `pnpm test:scripts`.
     - Desktop runtime tests `pnpm test:desktop`.
   - Validates runtime dependencies and aggregate package consistency.
   - Enforces "No emoji" rule on hand-written source files.
   - Validates documentation consistency.

3. **Parallel Job: Desktop Windows Unit Tests**

   Runs on `windows-latest` with Node.js, executing desktop runtime unit tests that exercise Windows-specific filesystem semantics.

4. **Plugin Mount Smoke Test (`plugin-mount` job):**

   - Verifies production packaging by packing aggregate bundle from the fresh build and mounting it into a real DSH profile headlessly with Playwright Chromium.
   - Asserts the absence of crash markers and expected UI component mounts.

**Concurrency & Timeouts:**

- CI steps run in groups keyed by workflow and PR/branch.
- Jobs have timeouts to prevent hanging.

```mermaid
flowchart TD
  A["Git push / PR to main/dev"] --> B[Checkout repo]
  B --> C[Lint workflows]
  C --> D[Setup pnpm & Node.js]
  D --> E[Install dependencies (frozen-lockfile, no scripts)]
  E --> F[Typecheck]
  F --> G[Consistency Checks]
  G --> H[Build]
  H --> I[Run tests]
  I --> J[Runtime deps & aggregate checks]
  J --> K[No emoji rule verification]
  K --> L[Documentation consistency]
  L --> M["Desktop Windows unit tests (parallel job)"]
  L --> N["Plugin mount smoke test job"]
```

Sources: `.github/workflows/ci.yml:1-194`()

---

## 3. Release Workflow - `.github/workflows/release.yml`

**Trigger:**

- Executes on a push of a semantic version tag matching `v*`.

**Environment Variable:**

- `NPM_PUBLISH_ENABLED`: Controls whether the npm publish step is active (default `true`).

**Major Phases:**

1. **Build, Test & Verify:**

   - Checks out full git history (`fetch-depth: 0`) to enable release notes generation spanning last tag to current.
   - Lints workflows.
   - Sets up pnpm/Node.js.
   - Installs dependencies with frozen lockfile ignoring scripts.
   - Typechecks and builds.
   - Runs tests (including script tests).
   - Aggregates consistency checks for all packages.
   - Runs runtime dependency guard ensuring no devDependencies-only packages are imported in production bundles.
   - Extracts version number from the push tag.
   - Runs script `verify-version.mjs` to assert that all package.json versions exactly match the tag.
   
2. **Release Notes Generation:**

   - Checks if a committed release notes file for the tag exists (`docs/release-notes/<tag>.md`).
   - Falls back to generating notes dynamically via `scripts/release-notes.mjs` from git commit messages.

3. **Publishing to npm Registry:**

   - If enabled, publishes all packages (`pnpm -r publish`) with public access and `latest` dist tag.
   - Uses the `NPM_TOKEN` secret to authenticate.
   
4. **Post-Publish Registry Verification:**

   - Verifies published versions are resolvable from the registry using `scripts/verify-registry.mjs`.
   - Retries registry queries to handle npm eventual consistency.

5. **Legacy Aggregate Package Publishing:**

   - Publishes the legacy aggregate tarball for migration compatibility with old consumers.

6. **Mount Smoke and GitHub Release Creation:**

   - Separate job runs after publishing, mounts the aggregate to ensure installation works.
   - Creates the GitHub Release with the generated notes and attached npm tarballs.

**Concurrency:**

- Cancelling is disabled to avoid interrupting critical deploy.

**Scripts:**

- `scripts/verify-version.mjs`: Checks exact version parity between all packages and the release tag.
- `scripts/release-notes.mjs`: Generates split bilingual release notes by parsing commit subjects.
- `scripts/verify-registry.mjs`: Ensures all released versions are published and visible on npm.
- `scripts/publish-legacy-aggregate.mjs`: Publishes a backwards-compatible aggregate package.

```mermaid
flowchart TD
  A["Tag push vX.Y.Z"] --> B[Checkout full history]
  B --> C[Lint workflows]
  C --> D[Setup pnpm & Node.js]
  D --> E[Install dependencies]
  E --> F[Typecheck & Build & Test]
  F --> G[Verify package versions == tag]
  G --> H{Release notes file?}
  H -->|Yes| I[Copy notes file]
  H -->|No| J[Generate notes via scripts/release-notes.mjs]
  I --> K[Upload notes artifact]
  J --> K
  K --> L[NPM Publish (if enabled)]
  L --> M[Verify npm registry versions]
  M --> N[Publish legacy aggregate package]
  N --> O[Mount smoke test & Create GitHub Release]
```

Sources: `.github/workflows/release.yml:1-172`(), `scripts/release-notes.mjs:1-155`()

---

## 4. Marketplace Deployment - `.github/workflows/deploy-market.yml`

**Purpose:**

- Automatically deploys market static assets to Cloudflare Workers (`dsh-market`) on commits pushed to `dev` branch that change the market or related packages.
- Applies D1 database migrations idempotently as part of deployment.
- Deployment avoids rebuilding artifacts, uses committed `market/dist` outputs checked by `market:check`.
- Manual workflow dispatch is supported.

**Secrets Required:**

- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`
- `TURNSTILE_SECRET` (validated before deployment)

**Process:**

- Checkout, pnpm and Node.js setup.
- Dependency install.
- Sanity checks of marketplace and community indices.
- Installs `wrangler` CLI for Workers deployment.
- Validates `TURNSTILE_SECRET` presence.
- Runs `scripts/deploy-market` Node script to push assets.

Sources: `.github/workflows/deploy-market.yml:1-85`()

---

## 5. Release Notes & Asset Scripts

### 5.1 `scripts/release-notes.mjs`

- Parses commits between previous tag and release tag.
- Filters conventional commits of types: `feat`, `fix`, `docs`, `chore`, etc.
- Groups commits into "New Features", "Bug Fixes", and "Other Changes" sections.
- Formats bilingual markdown with Chinese as default view and English hidden in a `<details>` block.
- Links issue numbers as GitHub issue hyperlinks.
- Escapes @mentions to avoid GitHub release mis-attribution.
- Provides CLI usage: `node scripts/release-notes.mjs <tag> [--repo owner/repo]`.

### 5.2 `scripts/release-assets.mjs`

- Gathers all non-private family packages (`packages/*` and `packages/skins/*`) and ensures their package.json versions match the release tag.
- Waits until all packages are queryable on npm registry via `npm view`.
- Packs each published package tarball via `npm pack` from the registry to ensure exact artifact parity with published versions.
- Outputs packed tarball filepaths for later attachment to GitHub Releases.
- Fails early if any package fails to appear in the registry or if versions mismatch.

```mermaid
flowchart TD
  A["Release tag vX.Y.Z"] --> B[Gather all family packages]
  B --> C[Check versions match tag]
  C --> D[Wait for npm registry propagation]
  D --> E[Download / "npm pack" each package tarball]
  E --> F[Output tarball paths for GitHub Release attachments]
```

Sources: `scripts/release-notes.mjs:1-155`(), `scripts/release-assets.mjs:1-128`()

---

## 6. Registry & Version Verification

- `scripts/verify-version.mjs` script is run in release.yml to ensure all `package.json` versions match exactly the release tag version.
- The `scripts/verify-registry.mjs` script is run post-publish to ensure all published packages are resolvable from npm registry.
- This verification prevents shipping releases referencing missing or unpublished package versions.
- The registry verification implements retry loops to handle npm's eventual consistency delay (~10 minutes observed).
- These scripts are critical gates before moving fully to publishing and release creation.

---

## 7. Rollout Verification

- The release workflow includes a "mount smoke" test that validates installation of the newly published aggregate package into a real DSH profile.
- It mounts the aggregate headlessly in Electron/Playwright and verifies proper plugin mounts without crashes or regressions.
- Rollout verification scripts (like `scripts/rollout-verify.sh` and library `scripts/lib/rollout-verify.mjs`) validate upgrade logic, host/profile compatibility, and that no SDK or package version conflicts arise.
- Special attention is given to ensuring the plugin SDK does not lead (run ahead of) the host, avoiding runtime cohort mismatch.

---

## 8. SDK Cohort Upgrades

- The repository maintains strict control of SDK "cohorts," a version group that synchronizes package versions to avoid runtime incompatibility.
- Released SDK cohorts like `0.1.5-rc.1` are locked in both package dependency ranges (e.g. `^0.1.5-rc.1`) and explicitly pinned in desktop runtime `overrides:` blocks.
- Cohort bumping involves updating all family packages and supporting tooling in lockstep, including CI and release config.
- This coordination avoids split cohort runtime problems leading to difficult-to-debug crashes or degraded plugin mounts.
- Detailed release/run records exist to document successful SDK cohort upgrades with migration and testing strategies.

---

## Summary Mermaid: CI/CD & Release Pipeline — Natural Language to Code Entity Mapping

This diagram bridges the terminology of the release system with the main code entities and scripts within the repository involved in the pipeline.

```mermaid
flowchart TB
  subgraph GitHub Actions
    CI["ci.yml"]
    Release["release.yml"]
    MarketDeploy["deploy-market.yml"]
  end

  subgraph Scripts
    ReleaseNotes["scripts/release-notes.mjs"]
    ReleaseAssets["scripts/release-assets.mjs"]
    VerifyVersion["scripts/verify-version.mjs"]
    VerifyRegistry["scripts/verify-registry.mjs"]
    RolloutVerify["scripts/rollout-verify.sh / lib/rollout-verify.mjs"]
  end

  subgraph Packages
    FamilyPkgs["packages/* + packages/skins/*"]
    AggregateBundle["packages/dsh-web-all"]
  end

  CI --> VerifyVersion
  CI --> ReleaseNotes
  CI --> VerifyRegistry
  CI --> RolloutVerify
  Release --> VerifyVersion
  Release --> ReleaseNotes
  Release --> ReleaseAssets
  Release --> VerifyRegistry
  Release --> RolloutVerify
  MarketDeploy --> ScriptsDeploy["scripts/deploy-market"]

  ReleaseAssets -.packs from npm registry versions of .-> FamilyPkgs
  VerifyVersion -.checks package.json versions in .-> FamilyPkgs
  VerifyRegistry -.queries npm registry for .-> FamilyPkgs

  RolloutVerify -.mounts .-> AggregateBundle
  AggregateBundle -.consumes .-> FamilyPkgs

  ReleaseNotes -.generates notes for release tag used by .-> Release

```

---

## Data Flow of Release Pipeline Steps

```mermaid
sequenceDiagram
  participant Dev as Developer
  participant GH as GitHub Repo
  participant CI as CI Workflow
  participant Rel as Release Workflow
  participant NPM as npm Registry
  participant Worker as Cloudflare Worker
  participant User as End User

  Dev->>GH: Push code + version tag vX.Y.Z
  GH->>Rel: Trigger release.yml for tag
  Rel->>GH: Checkout full history
  Rel->>Scripts: Run verify-version.mjs
  Rel->>Scripts: Run release-notes.mjs (or copy manual)
  Rel->>Scripts: Run build & test
  Rel->>NPM: Publish packages with pnpm
  Rel->>Scripts: Run verify-registry.mjs (wait for propagation)
  Rel->>Scripts: Run release-assets.mjs (download npm tarballs)
  Rel->>GH: Upload artifacts, create GitHub Release with notes
  Rel->>Scripts: Run scripts/rollout-verify.sh (mount smoke)
  GH->>User: Release completed & available

  Dev->>GH: Push to dev with market changes
  GH->>MarketDeploy: Trigger deploy-market.yml
  MarketDeploy->>Worker: Deploy market/dist assets & migrations
```

---

# References and Sources

- `.github/workflows/ci.yml:1-194`
- `.github/workflows/release.yml:1-172`
- `.github/workflows/deploy-market.yml:1-85`
- `scripts/release-notes.mjs:1-155`
- `scripts/release-assets.mjs:1-128`
- `.agents/notes/implemented/architecture/2026-09-10-sdk-cohort-0.1.5-rc.1.md`
- `.agents/notes/implemented/process/2026-09-08-release-v0.3.18.md`
- `scripts/verify-version.mjs` (not fully shown but invoked)
- `scripts/verify-registry.mjs` (not fully shown but invoked)
- `scripts/rollout-verify.sh` and `scripts/lib/rollout-verify.mjs` (implied usage)
  
This completes the technical documentation for the "CI/CD & Release Pipeline" used by the `dsh-web` repository.

---

# Page: Verification Scripts & Testing

# Verification Scripts & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/archive/sdk-0.1.1-rc.2-upgrade.md](docs/archive/sdk-0.1.1-rc.2-upgrade.md)
- [docs/i18n.md](docs/i18n.md)
- [docs/release-notes/v0.2.1.md](docs/release-notes/v0.2.1.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [scripts/e2e-mount-rewrite](scripts/e2e-mount-rewrite)
- [scripts/e2e-mount-rewrite.test.mjs](scripts/e2e-mount-rewrite.test.mjs)
- [scripts/e2e-mount.sh](scripts/e2e-mount.sh)
- [scripts/inject-contract.test.mjs](scripts/inject-contract.test.mjs)
- [scripts/runtime-deps-check.mjs](scripts/runtime-deps-check.mjs)
- [scripts/runtime-deps-check.test.mjs](scripts/runtime-deps-check.test.mjs)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)
- [shared/tests/web-platform.spec.ts](shared/tests/web-platform.spec.ts)
- [shared/web-platform.ts](shared/web-platform.ts)

</details>



This section documents the verification scripts and testing frameworks essential for maintaining the dsh-web monorepo's quality, consistency, and correctness. These tools cover documentation verification, internationalization checks, runtime dependency enforcement, contract consistency validation, end-to-end mounting smoke tests, and unit testing suites. Together, they safeguard core invariants across the repository's packages, bundles, browser and host runtimes, and plugin ecosystems.

---

## 1. Documentation Verification (`verify-docs.mjs`)

The `verify-docs.mjs` script enforces documentation consistency across every package README following the conventions described in `docs/AGENTS.md`. It implements multiple gates in a single executable:

- **README Triplets:** Checks that each package directory contains a complete set of bilingual documentation:
  - `README.md` (English)
  - `README.zh.md` (Chinese)
  - `README.i18n.yaml` (paired git blob hash record matching versions).
  
- **i18n Pairing:** Verifies that recorded git blob hashes match the current content of `README.md` and `README.zh.md`, ensuring synchronized editing and translation parity.

- **Language Switchers:** Validates presence of language switcher links immediately after the H1 title in both English and Chinese READMEs.

- **Heading Levels:** Enforces that the first heading is an H1 and that no bare H1 subsections follow, preserving proper markdown hierarchy.

- **Link Resolution:** Ensures all relative markdown hyperlinks target existing files or headings.

- **Placeholder Checks:** Confirms no scaffold placeholders remain in package.json descriptions.

### Implementation

- Uses git's `hash-object` to fingerprint README files.
- Reads `README.i18n.yaml` to correlate pairing hashes.
- Computes and compares structural signatures (headings, fenced code blocks, tables, lists).
- Emits detailed failure messages guiding remedial actions.

### Usage

```bash
node scripts/verify-docs.mjs                    # Runs full check (CI mode)
node scripts/verify-docs.mjs --list             # Displays status without failing
node scripts/verify-docs.mjs --write <name...>  # Re-record pairing hashes after manual sync
```

#### Diagram: Documentation Verification Flow

```mermaid
flowchart TD
  A["Package Directories"] --> B["Load README.md, README.zh.md, README.i18n.yaml"]
  B --> C["Compute Git Blob Hash via 'git hash-object'"]
  C --> D["Compare with Stored Hash in README.i18n.yaml"]
  D -->|Match| E["Check Language Switcher Presence"]
  E --> F["Validate Heading Structure & Link Targets"]
  F --> G["Confirm No Placeholder in package.json"]
  G --> H["Report Success or Failures"]
```

Sources: `scripts/verify-docs.mjs:1-153`()

---

## 2. Internationalization (i18n) Validation

A dedicated i18n audit gate ensures robustness of the bilingual and third-language localization system:

- Every package ships with Chinese (`zh`) and English (`en`) locales paired with strict key parity enforcement.
- Russian (`ru`) language pack is centralized in the `dsh-i18n` package, registering per-family namespace dictionaries, enforcing coverage parity and scanning for untranslated CJK copy outside dictionaries.

The audit:

- Validates exact key matching across `zh`, `en`, and `ru`.
- Checks placeholders consistency in localized messages.
- Performs source code scans for hardcoded CJK text outside comments or translation dictionaries, using exclusion comments `i18n-allow` for deliberate exceptions.

This system preserves a clean multilanguage experience and prevents leaking untranslated or hardcoded text into the UI.

Sources: `.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md`()

---

## 3. Runtime Dependencies Check (`runtime-deps-check.mjs`)

This Node.js script verifies that every package's runtime source code correctly declares its actual dependencies:

- Parses only git-tracked files under `packages/`.
- Detects all bare (non-relative) ES module import specifiers excluding:
  - Node built-in modules (`node:*`)
  - DSH runtime-provided namespace packages (`@deepseek-ai/*`).
- Ensures all others appear exactly in the `dependencies` field in `package.json`.
- Flags imports of packages that are only in `devDependencies`, preventing runtime failures like `ERR_MODULE_NOT_FOUND`.

### Key Functions

- `importSpecifiers(source: string): string[]` — Uses a non-regex tokenizer to extract valid import specifiers, skipping comments, string literals, and templates.
- `checkRuntimeImports(pkgJson, files)` — Returns violations where imports are undeclared or incorrectly declared.

### Testing

Node.js native `node:test` suite covers scenarios like:

- Importing devDependencies only.
- Subpath imports allowed by parent dependency.
- Edge cases ignoring comment prose and property accesses named `from` or `import`.

### Usage

```bash
node scripts/runtime-deps-check.mjs
```

#### Diagram: Runtime Dependency Check Flow

```mermaid
flowchart TD
  A["Load package.json"] --> B["Gather git-tracked source files"]
  B --> C["Extract import specifiers with importSpecifiers()"]
  C --> D["Filter ignores: node:*, @deepseek-ai/*, relative paths"]
  D --> E["Check specifiers in package.json.dependencies"]
  E --> F["Report violations: undeclared runtime imports"]
```

Sources: `scripts/runtime-deps-check.mjs:1-181`(), `scripts/runtime-deps-check.test.mjs:1-79`()

---

## 4. Injection Contract Validation (`inject-contract.test.mjs`)

This Vitest suite asserts strict cross-package compliance with approved client-side injection module IDs:

- Collates all `dsh.client.inject` entries in workspace package manifests.
- Verifies inclusion in the approved set of inject modules matching the 0.1.2-alpha.2 cohort.
- Ensures one-to-one correspondence between actual inject names and the approved list, preventing runtime inconsistencies or obsolete inject module usage.

### Approved Module List Example

```js
[
  '@deepseek-ai/dsh-api-remotes',
  '@deepseek-ai/dsh-api-session-controller',
  '@deepseek-ai/dsh-api-workspace-controller',
  '@deepseek-ai/dsh-client-connection',
  '@deepseek-ai/dsh-client-locale',
  '@deepseek-ai/dsh-client-store',
  '@deepseek-ai/dsh-client-ui-conversation',
  '@deepseek-ai/dsh-client-ui-renderer',
  '@deepseek-ai/dsh-client-ui-settings',
  '@deepseek-ai/dsh-client-ui-sidebar',
  '@deepseek-ai/dsh-client-ui-slots',
  '@deepseek-ai/dsh-client-ui-theme',
]
```

Sources: `scripts/inject-contract.test.mjs:1-63`()

---

## 5. Aggregate Package Tarball Dependency Rewrite (`e2e-mount-rewrite`)

The `scripts/e2e-mount-rewrite` Node.js tool transparently rewrites the dependency links inside the packed aggregate tarball `@linxin666/dsh-web-all` for end-to-end (e2e) mount smoke tests:

- **Auto Mode (default):** Dependencies already published on npm remain referenced through the registry.
- **Unpublished Dependencies:** Repacked from local workspace directories and linked using `file:` URIs. This avoids test blocking due to the publish window latency.
- **Manual Override:** `--family-dir` option rewrites _all_ `@linxin666/*` dependencies to specific tarballs in the given directory.
- Special handling for `dsh-better-sidebar` through `--better-sidebar-tgz`.

### Core Functions

- `rewriteManifestDeps(pkgPath, opts, state, prefix)`:
  - Reads and modifies the `package.json` dependencies field.
  - For unpublished dependencies, triggers a local workspace pack with pnpm.
  - Inserts `file:` style dependency URLs.
- `patchTarball(tgz, opts, state)`:
  - Extracts and recursively rewrites nested family tarballs to avoid falling back to unpublished registry versions.
- Uses `tar` CLI for archive extraction and repacking.

The package tarball is rewritten recursively to guarantee a correct dependency closure in the test profile.

### Testing

Automated behavior is tested in `e2e-mount-rewrite.test.mjs` with cases covering:

- Published vs unpublished dependency treatment.
- Failures on missing workspace packages.
- Distinct tarballs for separate unpublished packages.
- Correct recursive patching of nested tarballs.

Sources: `scripts/e2e-mount-rewrite:1-164`(), `scripts/e2e-mount-rewrite.test.mjs:1-180`()

---

## 6. End-to-End Mount Smoke Test (`e2e-mount.sh`)

This Bash script orchestrates smoke testing for the bundled aggregate package:

### Workflow

1. **Pack Aggregate:**
   - Runs `pnpm pack` in `packages/dsh-web-all`, producing a versioned `.tgz` tarball with workspace dependency versions replaced by published ones.

2. **Rewrite Dependencies:**
   - Invokes `e2e-mount-rewrite` to rewrite dependencies inside the tarball per unpublished package local tarballs.
   
3. **Prepare Scratch Profile:**
   - Creates a disposable temporary DSH home with a `web` profile.
   - Writes minimal `package.json` and `pnpm-workspace.yaml` in profile directory to enable package resolution with dependency build flags.

4. **Install Aggregate Tarball:**
   - Uses the official `dsh` CLI to add the rewritten tarball as a plugin bundle under the scratch profile.

5. **Verify Mount:**
   - Confirms the aggregate bundle is registered in `dsh.profile.bundles`.

6. **Launch Web GUI Server:**
   - Starts `dsh web` on an ephemeral port with logs captured.

7. **Run Playwright E2E Tests:**
   - Invokes Chromium-headless lane tests verifying GUI elements such as:
     - Presence of `better-sidebar`.
     - Absence of excluded packages like `archive-manager`.
     - No crash indicators.

### Environment Variables

- `DSH_CMD`: Custom `dsh` executable path or fallback to `npx`.
- `WEB_UI_ALL_DIR`: Location of the aggregate package directory.
- `BETTER_SIDEBAR_TGZ`: Optionally override bundled better-sidebar tarball.
- `FAMILY_TGZS_DIR`: Overrides local tarballs for rewritten family dependencies.
- `PORT`: Fixed port or zero for ephemeral.
- `DSH_HOME_BASE`: Custom scratch home root.
- `KEEP_HOME`: Preserve scratch directory for debugging.

### Cleanup

- Kills `dsh web` process on exit.
- Removes the scratch home directory unless debugging mode is enabled.

#### Diagram: e2e Mount Smoke Test Sequence

```mermaid
sequenceDiagram
  participant Script as e2e-mount.sh
  participant PNPM as pnpm pack
  participant Rewrite as e2e-mount-rewrite
  participant DSH as dsh CLI
  participant Server as dsh web
  participant Playwright as e2e test runner

  Script->>PNPM: Create tarball of aggregate package
  PNPM-->>Script: Tarball file
  Script->>Rewrite: Rewrite dependencies inside tarball
  Rewrite-->>Script: Rewritten tarball
  Script->>DSH: Add rewritten tarball as plugin to scratch profile
  DSH-->>Script: Confirmation of plugin install
  Script->>Server: Start web server (headless)
  Server-->>Script: Running server logs
  Script->>Playwright: Run UI tests
  Playwright-->>Script: Test result (pass/fail)
  Script->>Server: Kill server and cleanup
```

Sources: `scripts/e2e-mount.sh:1-187`()

---

## 7. Unit & Integration Tests: Vitest Suites and Shared Helpers

Unit test suites for individual packages and shared utilities are written using Vitest:

- Tests focus on package logic correctness, UI rendering snapshots, and cross-package contracts.
- Shared helpers under `shared/tests/` include platform identity (`web-platform.spec.ts`) which verifies the frozen module table matches the shell's runtime modules, ensuring no module drift.
- Each package maintains its own `tests/` folder with vitest-compatible tests.
- The aggregate `pnpm test` command (bound to `vitest run`) enforces completeness.

### Example: Platform Modules Test

Validates that the list of statically bundled platform modules in `shared/web-platform.ts` matches the expected frozen module set for the shell.

```mermaid
flowchart TD
  A["shared/web-platform.ts: PLATFORM_MODULES"] --> B["Vitest Suite shared/tests/web-platform.spec.ts"]
  B --> C["Expected Shell Frozen Modules List"]
  C --> D["Test: Arrays are identical"]
  D --> E["Pass or Fail Build"]
```

Sources: `shared/web-platform.ts:1-21`(), `shared/tests/web-platform.spec.ts:1-30`()

---

# Summary Diagram: Bridging Natural Language to Code Entities for Verification & Testing

```mermaid
graph TD
  subgraph Verification Scripts
    VD["verify-docs.mjs"]
    RI["runtime-deps-check.mjs"]
    IC["inject-contract.test.mjs"]

    VD -- "Enforces README i18n & structure" --> Docs["Documentation Structure"]
    RI -- "Checks runtime import deps" --> Deps["dependencies vs devDependencies"]
    IC -- "Validates client injection names" --> Injects["Approved inject modules list"]
  end

  subgraph e2e Testing
    EMR["e2e-mount-rewrite (node)"]
    EMS["e2e-mount.sh (bash)"]
    PL["Playwright tests (tests/e2e)"]

    EMR -- "Rewrite @linxin666/* dependencies" --> Tarball["@linxin666/dsh-web-all.tgz"]
    EMS -- "Build and mount profile, run web server" --> DSHCLI["dsh CLI & web server"]
    PL -- "UI assertions on mounted GUI" --> GUI["DSH Web GUI"]

    EMS --> EMR
    EMS --> DSHCLI
    DSHCLI --> GUI
    GUI --> PL
  end

  subgraph Unit Tests (Vitest)
    VP["Vitest test suites"]
    VP --> SH["Shared helpers & contracts"]
  end

  Docs<-->VD
  Deps<-->RI
  Injects<-->IC
  Tarball<-->EMR
  DSHCLI<-->EMS
  GUI<-->PL
  VP<-->SH
```

---

# References & Source Files

- `scripts/verify-docs.mjs:1-153`  
- `scripts/runtime-deps-check.mjs:1-181`  
- `scripts/runtime-deps-check.test.mjs:1-79`  
- `scripts/inject-contract.test.mjs:1-63`  
- `scripts/e2e-mount-rewrite:1-164`  
- `scripts/e2e-mount-rewrite.test.mjs:1-180`  
- `scripts/e2e-mount.sh:1-187`  
- `shared/web-platform.ts:1-21`  
- `shared/tests/web-platform.spec.ts:1-30`  
- `.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md`  

---

This page is a LEAF page documenting core verification and testing tooling and contracts of the dsh-web monorepo to ensure quality, correctness, and multilingual consistency of the entire system.

---

# Page: Contribution, PR Review & Issue Automation

# Contribution, PR Review & Issue Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/process/2026-08-24-bug-issue-drops-patch-requirement.i18n.yaml](.agents/notes/implemented/process/2026-08-24-bug-issue-drops-patch-requirement.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-24-bug-issue-drops-patch-requirement.md](.agents/notes/implemented/process/2026-08-24-bug-issue-drops-patch-requirement.md)
- [.agents/notes/implemented/process/2026-08-24-bug-issue-drops-patch-requirement.zh.md](.agents/notes/implemented/process/2026-08-24-bug-issue-drops-patch-requirement.zh.md)
- [.agents/notes/implemented/process/2026-08-24-issue-default-assignee.i18n.yaml](.agents/notes/implemented/process/2026-08-24-issue-default-assignee.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-24-issue-default-assignee.md](.agents/notes/implemented/process/2026-08-24-issue-default-assignee.md)
- [.agents/notes/implemented/process/2026-08-24-issue-default-assignee.zh.md](.agents/notes/implemented/process/2026-08-24-issue-default-assignee.zh.md)
- [.agents/notes/implemented/process/2026-08-25-issue-pr-assignment-separation.i18n.yaml](.agents/notes/implemented/process/2026-08-25-issue-pr-assignment-separation.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-25-issue-pr-assignment-separation.md](.agents/notes/implemented/process/2026-08-25-issue-pr-assignment-separation.md)
- [.agents/notes/implemented/process/2026-08-25-issue-pr-assignment-separation.zh.md](.agents/notes/implemented/process/2026-08-25-issue-pr-assignment-separation.zh.md)
- [.agents/notes/implemented/process/2026-09-10-issue-bug-maintenance-pass.i18n.yaml](.agents/notes/implemented/process/2026-09-10-issue-bug-maintenance-pass.i18n.yaml)
- [.agents/notes/implemented/process/2026-09-10-issue-bug-maintenance-pass.md](.agents/notes/implemented/process/2026-09-10-issue-bug-maintenance-pass.md)
- [.agents/notes/implemented/process/2026-09-10-issue-bug-maintenance-pass.zh.md](.agents/notes/implemented/process/2026-09-10-issue-bug-maintenance-pass.zh.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/standard_issue.yml](.github/ISSUE_TEMPLATE/standard_issue.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/pr-review-routes.json](.github/pr-review-routes.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-assign-issues.yml](.github/workflows/auto-assign-issues.yml)
- [.github/workflows/auto-assign-pr-reviewers.yml](.github/workflows/auto-assign-pr-reviewers.yml)
- [.github/workflows/auto-label-issues.yml](.github/workflows/auto-label-issues.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/issue-dedup.yml](.github/workflows/issue-dedup.yml)
- [.github/workflows/issue-template-enforcer.yml](.github/workflows/issue-template-enforcer.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/pr-contribution-rules.yml](.github/workflows/pr-contribution-rules.yml)
- [.github/workflows/reject-docs-pr.yml](.github/workflows/reject-docs-pr.yml)
- [.github/workflows/stale-assignment.yml](.github/workflows/stale-assignment.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ISSUE_TRIAGE.md](ISSUE_TRIAGE.md)
- [PR_TRIAGE.md](PR_TRIAGE.md)
- [docs/archive/dev-flow-changeover-2026-08-20.md](docs/archive/dev-flow-changeover-2026-08-20.md)
- [docs/development.md](docs/development.md)
- [docs/dsh-web-banner.png](docs/dsh-web-banner.png)
- [docs/dsh-web-banner.zh.jpg](docs/dsh-web-banner.zh.jpg)
- [docs/dsh-web-social.jpg](docs/dsh-web-social.jpg)
- [docs/plugins.md](docs/plugins.md)
- [package.json](package.json)
- [scripts/banner/banner.html](scripts/banner/banner.html)
- [scripts/banner/shoot.mjs](scripts/banner/shoot.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



This page documents the comprehensive mechanisms and automation workflows in the dsh-web repository that support contribution intake, pull request (PR) review, and issue tracking. It covers the PR review script `pr-review.mjs`, the PR template, review routing rules, issue templates, labeling and assignment workflows, and triage documentation. The goal is to enable maintainers and contributors to understand the technical infrastructure and processes that ensure quality, consistency, and efficient collaboration in dsh-web development.

---

## Overview

dsh-web is a monorepo containing DeepSeek Harness (DSH) Web GUI plugins, skins, a marketplace client, and a desktop wrapper. This page focuses on the engineering workflows related to contribution acceptance, automated PR checks, and issue lifecycle management.

Key features of this subsystem include:

- Automated PR review via `pr-review.mjs`, implementing hard rules and full build verification.
- A carefully designed PR submission template enforcing scope, evidence, and metadata requirements.
- Routing rules for automatic PR assignee and reviewer assignment based on PR content.
- Issue labeling and assignment workflows driven by dedicated GitHub Actions workflows, enabling early triage and consistent categorization.
- Documentation on the workflows, policies, and expected contributor actions.

---

## 1. PR Review Automation: `pr-review.mjs`

`pr-review.mjs` is a Node.js CLI tool that maintainers run locally to audit one or multiple pull requests for compliance with dsh-web’s contribution rules.

### 1.1 Purpose and Workflow

The tool performs:

- **Static Hard Checks** on diffs, such as limits on code size, forbidden file paths, secrets detection, and emoji usage.
- **PR Template Validation** ensuring required metadata and evidence are present.
- **Build Validation** reproducing CI build steps in a temporary Git worktree to confirm that the PR passes all build checks and tests.
- **Special skin PR checks**, including generating preview screenshots and pixel contrast analysis to aid visual inspection.

If any hard rules are violated or build failures occur, the PR is flagged for rejection or failure.

### 1.2 Core Rule Parameters

- Maximum added lines: 10,000 by default.
- Maximum deleted lines: 10,000 by default.
- Maximum file size for added text files: 1MB.
- Forbidden paths include `node_modules`, `.pnpm`, `.env`, and private key files.
- Binary files must be in a whitelist of extensions (e.g., `.png`, `.woff`).
- Emoji usage is disallowed anywhere in diffs.

These parameters are tunable via CLI flags but set to strict defaults to prevent damaging large changes or leaking secrets.

### 1.3 Key Functions and Flow

- `parseNumstat(text)`: Parses `git diff --numstat` output to gather added/deleted line counts per file and totals.
- `parseNameStatus(text)`: Parses `git diff --name-status` to understand file additions/modifications/deletions.
- `checkSize(stats, maxAdded, maxDeleted)`: Enforces the total added/deleted line count thresholds.
- `checkForbiddenFiles(files, sizeLimits)`: Flags forbidden paths, invalid binaries, and oversized files.
- `checkSecrets(diff)`: Detects known sensitive tokens or private key blocks in diff lines.
- `checkEmoji(diff)`: Scans added lines for disallowed unicode emoji characters.
- `checkTemplate(prBody)`: Validates that all mandatory PR template sections and boxes are filled.
- Build validation involves running a CI-like sequence (`pnpm install`, `typecheck`, `build`, `test`, etc.) inside a dedicated Git worktree created under `~/remote-e2e/pr-<N>` where `<N>` is the PR number.

### 1.4 Verdicts

PR status is categorized as:

- `REJECT`: Hard rule violation.
- `FAIL`: Build or gate failure.
- `WARN`: Non-critical warnings, e.g., lockfile changes.
- `PASS`: All checks pass.
- `SKIP`: Draft or closed PRs.
- `ERROR`: Unable to fetch or verify PR info.

### 1.5 Visual/skin-specific enhancements

PRs that change skins trigger automated screenshot generation for light and dark mode previews. Pixel-level analysis flags overexposure or low contrast. Contributors are reminded to provide contributor copyright declarations and preview images (`preview/{light,dark}.png`).

---

## 2. PR Submission Template

The PR template `.github/pull_request_template.md` enforces a structured form with mandatory fields:

- **Summary:** Brief description of the change purpose.
- **Affected Packages:** Checkboxes to specify impacted plugins, skins, or packages.
- **PR Category:** Must select one of the allowed contribution types, limiting submission scope to plugin registrations, skins, pets, or agent presets.
- **PR Type:** Nature of the change, e.g., feature, bug fix, visual fix.
- **Latest Codebase Confirmation:** Confirmation the PR is based on the latest `dev` branch.
- **Test Evidence & Upstream Sync:** Required proof of local testing and re-verification on latest `dev`.
- **Visual Fix Requirements:** For UI changes, evidence with screenshots and AI coding disclosure.
- **Repo Rules Confirmation:** Checkboxes ensuring compliance with repository guidelines.

The template blocks PRs not following the exact submission scope or missing evidence via automated enforcement.

---

## 3. Review Routing: `.github/pr-review-routes.json`

This JSON configuration defines mappings from PR categories or file path patterns to assigned reviewers and assignees for triage:

| Name              | Category / Description                                                                    | Reviewers        | Assignees        | PR Allowed     |
|-------------------|-------------------------------------------------------------------------------------------|------------------|------------------|----------------|
| renderer          | Renderer / Wallpaper Engine / WebGL related PR                                            | (none assigned)  | Aa728848         | No             |
| skins             | Skin contributions (new skins, visual styles)                                            | zhu1090093659    | zhu1090093659    | Yes            |
| plugins           | Plugin features (task board, git graph, remote UI, SSH, pets, presets, aggregate, etc.)  | zhu1090093659    | zhu1090093659    | Yes            |
| community-plugins  | Community plugin index submissions                                                        | zhu1090093659    | zhu1090093659    | Yes            |
| maintenance       | Maintenance / other contributions                                                        | zhu1090093659    | zhu1090093659    | Yes            |

- PRs matching renderer category are not accepted directly and assigned to a specialist.
- Other categories have the repository owner as default assignee and reviewer.
  
This drives the automatic assignment and triage GitHub Action.

---

## 4. Issue Templates and Labeling Workflow

### 4.1 Issue Labeling System

The `ISSUE_TRIAGE.md` document defines the label system:

| Label            | Meaning                                              | When to Apply                               |
|------------------|------------------------------------------------------|---------------------------------------------|
| bug              | Functional defect or error to be fixed                | Clear reproduction steps / error present    |
| enhancement      | New feature requests or improvements                  | Proposals for added capability               |
| documentation    | Documentation improvements                             | Missing or outdated docs                      |
| question         | Usage questions, not bugs or features                 | Requesting explanation of usage or reasons   |
| good first issue | Suitable for newcomers, small & self-contained tasks | Clear scope, minimal dependencies            |
| duplicate        | Duplicates existing open or closed issue              | Content overlap                              |
| help wanted      | Community assistance invited for unclaimed issues     | No maintainer currently assigned            |
| invalid          | Non-reproducible or outside scope                      | Environmental problems or lack of info       |
| wontfix          | Explicit refusal to fix                                 | Out of scope or deliberately rejected       |

### 4.2 Automated Workflow

- GitHub Actions (`.github/workflows/auto-assign-issues.yml`) auto-assign new Issues to a default maintainer (Aa728848). This excludes pull requests and is a simplification.
- `stale-assignment.yml` daily checks open PRs with no recent maintainer interaction and escalates assignment to repository owner.
- `issue-dedup.yml` automatically detects potential duplicate Issues and closes them with links to original.
- `issue-template-enforcer.yml` validates "Bug Report" Issues for completeness of reproduction steps, environment, screenshots, etc., auto-closes incomplete reports prompting submitter to correct.

These workflows ensure early and consistent triage, allowing maintainers to focus effort on valid, actionable contributions.

---

## 5. Contribution Process Summary

The repository enforces strict contribution boundaries:

- Only four categories of external PR are accepted directly:
  - Plugin registration via community plugin index.
  - Skin addition (pure asset packages).
  - Pet addition (following pet contract).
  - Agent preset addition (preset composable code).

All other changes (bug fixes, enhancements, documentation, tests) require prior issue discussion. Non-content PRs are automatically rejected to maintain quality and reduce noise.

Maintainers run `pr-review.mjs` locally on submitted PRs to verify compliance with hard rules, run full build and test suites, and inspect required evidence fields.

PRs must be based on the latest `dev` branch and include satisfactory test evidence and synchronization proof.

---

## 6. Data Flow and Interaction Diagram

```mermaid
flowchart TD
  subgraph "Contributor & Maintainer Actions"
    A[Submit PR with .github/pull_request_template.md] --> B[Run pr-review.mjs Locally]
    B --> C[Static Checks (size, secret, emoji)]
    B --> D[Build Verification in Git Worktree]
    B --> E[Visual Checks for Skin PRs]
    B --> F[Assign Reviewers & Assignees Automatically (pr-review-routes.json)]
    A --> G[Open Issues w/ Templates]
    G --> H[GitHub Actions: auto-label & assign (auto-assign-issues.yml)]
    G --> I[GitHub Actions: duplicate detection & stale assignment]
  end
  
  subgraph "GitHub Automation"
    F --> J[Review Assignment per PR Category]
    H --> K[Issue Triage Workflow]
    I --> K
  end
  
  subgraph "Repository & CI"
    C --> L[Reject PR if failed]
    D --> L
    E --> L
    L --> M[Merge to dev branch when all gates pass]
    M --> N[Merge to main on tested release]
  end
```

**Diagram Explanation**:

- Contributors submit PRs using a mandated template.
- Maintainers run `pr-review.mjs` which performs static analysis, build verification, and for skins, visual validation.
- Based on PR category and changed paths, reviewers and assignees are routed per `.github/pr-review-routes.json`.
- Issues open with templates are automatically labeled and assigned by GitHub Actions.
- Duplicate and stale workflows automate cleanup and escalation.
- PRs passing all validations are merged into `dev`, then promoted to `main`.

Sources:  
`scripts/pr-review.mjs:1-185`  
`.github/pr-review-routes.json`  
`.github/pull_request_template.md`  
`ISSUE_TRIAGE.md`  
`.github/workflows/auto-assign-issues.yml` (described logically)  

---

## 7. Mapping Natural Language to Code Entities

```mermaid
classDiagram
  direction LR
  class PRReview {
    +parseNumstat(text)
    +parseNameStatus(text)
    +checkSize(stats, maxAdded, maxDeleted)
    +checkForbiddenFiles(files, sizeLimits)
    +checkSecrets(diff)
    +checkEmoji(diff)
    +checkTemplate(prBody)
    +runBuildValidation(pr)
  }
  class PR_Template {
    <<file>> ".github/pull_request_template.md"
  }
  class ReviewRouting {
    <<file>> ".github/pr-review-routes.json"
    +getReviewersByCategory(category)
  }
  class IssueTriage {
    <<file>> "ISSUE_TRIAGE.md"
    "auto-assign-issues.yml"
    "issue-dedup.yml"
    "stale-assignment.yml"
  }

  PRReview --> PR_Template: validates content and evidence
  PRReview --> ReviewRouting: assigns reviewers/assignees
  IssueTriage --> ReviewRouting: overlapping assignment policies
  IssueTriage --> PRReview: PRs exempt from issue automation

  PRReview : Enforces hard PR rules
  PR_Template : Defines required PR metadata sections
  ReviewRouting : Maps PR categories to maintainers
  IssueTriage : Defines Issue labels and automation
```

This diagram associates the natural language concepts like "PR template," "review routing," and "issue triage" with their key code entities and files in the repository.

Sources:  
`scripts/pr-review.mjs`(functions)  
`.github/pull_request_template.md`  
`.github/pr-review-routes.json`  
`ISSUE_TRIAGE.md`  
`.github/workflows/auto-assign-issues.yml` (automation description)  

---

## 8. Technical Details of `pr-review.mjs`

This script is implemented in modern ES Modules, running on Node.js (>= v22). It orchestrates several steps:

- **Fetching PR metadata and diff**: The CLI accepts PR numbers or `--open` to batch process all open PRs.
- **Parsing diffs**: Using regular expressions, it extracts numeric stats (`parseNumstat`) and file statuses (`parseNameStatus`).
- **Hard Checks**:
  - Size limits (`checkSize`)
  - Forbidden files (`checkForbiddenFiles`)
  - Secrets detection (`checkSecrets`) with regexes for keys and tokens
  - Emoji scanning (`checkEmoji`) matching wide unicode ranges
  - PR template validation (`checkTemplate`) verifying required sections and checkbox states per the PR body text
- **Build Verification**: For each PR, a Git worktree under `~/remote-e2e/pr-<N>` is created or reused, checking out the PR commit. Each pipeline step from `BUILD_STEPS` (install, typecheck, build, test, aggregate check, docs check) runs via `spawnSync`, with timeouts and failure detection. Failures are reported as gate failures for rejection.
- **Skin PR Special Handling**: If skin assets changed, generates light and dark mode preview screenshots, and analyzes pixel data for brightness and contrast metrics.
- **Outputs**: By default prints colored human-readable verdicts; JSON output available with `--json`.
- **Exit Codes**: Presence of any reject/fail/error verdict triggers process exit code 1, else 0.

This tool ensures external PRs adhere strictly to contribution policies prior to acceptance.

Sources:  
`scripts/pr-review.mjs:1-185, 186-1092`  
`scripts/pr-review.test.mjs` (testing functions coverage)

---

## 9. Contribution and PR Workflow Summary

- All external contributions must use the standardized PR template, filling required categories, types, and evidence sections.
- PRs outside of the 4 accepted contribution categories (plugin registration, new skin, new pet, new preset) are rejected automatically by GitHub Actions (`reject-non-content-pr.yml`).
- PR routing assigns reviewers/assignees automatically based on `.github/pr-review-routes.json`.
- Maintainers locally run the `pr-review.mjs` script to statically lint and build-validate PRs before merging.
- PR merges happen into the `dev` branch; `main` receives stable tested merge from `dev`.
- Issues are triaged automatically for labels, duplicates, and stale assignment using workflows described in `ISSUE_TRIAGE.md`.
- Contributors are required to provide local test evidence and upstream synchronization evidence in PR.
- PRs with user-facing or visual fixes must include screenshots and must use multi-modal AI models for visual fixes if AI-assisted.
- Skin PRs get additional automated preview generation and pixel contrast checks.

---

This system of PR and Issue automation, combined with strict contribution rules and build validations, enforces high reliability and consistency across the dsh-web monorepo.

---

## References and Sources

- `scripts/pr-review.mjs:1-185, 186-1092`  
- `scripts/pr-review.test.mjs:1-205`  
- `.github/pull_request_template.md`  
- `.github/pr-review-routes.json`  
- `CONTRIBUTING.md:1-178`  
- `ISSUE_TRIAGE.md:1-96`  
- `docs/development.md:1-110`  
- `.github/workflows/pr-contribution-rules.yml` (partial)  
- `.github/workflows/auto-assign-issues.yml`, `.github/workflows/issue-dedup.yml`, `.github/workflows/stale-assignment.yml` (workflow descriptions)  
- `AGENTS.md` for general rules and development policy context

---

# Page: Agent Notes & Skills (.agents/)

# Agent Notes & Skills (.agents/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md](.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md)
- [.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.zh.md](.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.zh.md)
- [.agents/notes/implemented/process/2026-09-07-pr-maintenance-community-and-pets.i18n.yaml](.agents/notes/implemented/process/2026-09-07-pr-maintenance-community-and-pets.i18n.yaml)
- [.agents/notes/implemented/process/2026-09-07-pr-maintenance-community-and-pets.md](.agents/notes/implemented/process/2026-09-07-pr-maintenance-community-and-pets.md)
- [.agents/notes/implemented/process/2026-09-07-pr-maintenance-community-and-pets.zh.md](.agents/notes/implemented/process/2026-09-07-pr-maintenance-community-and-pets.zh.md)
- [.agents/notes/implemented/process/2026-09-14-repository-skills-agents-home.i18n.yaml](.agents/notes/implemented/process/2026-09-14-repository-skills-agents-home.i18n.yaml)
- [.agents/notes/implemented/process/2026-09-14-repository-skills-agents-home.md](.agents/notes/implemented/process/2026-09-14-repository-skills-agents-home.md)
- [.agents/notes/implemented/process/2026-09-14-repository-skills-agents-home.zh.md](.agents/notes/implemented/process/2026-09-14-repository-skills-agents-home.zh.md)
- [.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.i18n.yaml](.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.i18n.yaml)
- [.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.md](.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.md)
- [.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.zh.md](.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.zh.md)
- [.agents/skills/dsh-web-agent-coding/SKILL.md](.agents/skills/dsh-web-agent-coding/SKILL.md)
- [.agents/skills/dsh-web-community-plugin-developer/SKILL.md](.agents/skills/dsh-web-community-plugin-developer/SKILL.md)
- [.agents/skills/dsh-web-pet-developer/SKILL.md](.agents/skills/dsh-web-pet-developer/SKILL.md)
- [.agents/skills/dsh-web-release/SKILL.md](.agents/skills/dsh-web-release/SKILL.md)

</details>



This page documents the **.agents/** knowledge base in the dsh-web repository, focusing on the lifecycle of agent notes (proposed, implemented, rejected), the pairing of internationalized (i18n) notes, and the repository’s structured set of agent skills. It explains the organizational concept and implementation details, data flow, and key classes and functions managing these agent artifacts, concluding with illustrative diagrams bridging natural language user requests to the associated code entities.

---

## 1. Purpose and Scope

The **.agents/** directory contains:

- **Agent Notes**: Textual documents tracking decisions, architectural proposals, simplifications, and process changes affecting dsh-web. These notes follow a lifecycle from _proposed_ → _implemented_ or _rejected_, tracked as timestamped markdown files.
- **i18n Note Pairs**: Each agent note has bilingual versions (English and Chinese), recorded with SHA consistency hashes in YAML to ensure translation parity.
- **Agent Skills**: Structured skill definitions used for different automation/workflow contexts, expressed in the [`SKILL.md`](.agents/skills) descriptor format. Skills scope the agent’s operational capabilities in the repository (e.g., coding, release, skin development, pet development).

This page explains the lifecycle model, i18n conventions, and how skills are authored and loaded within the dsh-web agent framework.

---

## 2. Agent Note Lifecycle and Organization

Agent notes are markdown documents structured under `.agents/notes/` with directories corresponding to their status.

### Lifecycle Stages

- **Proposed**: Notes under consideration, typically stored under `.agents/notes/proposed/`.
- **Implemented**: Accepted and integrated notes archived under `.agents/notes/implemented/`.
- **Rejected**: Declined notes maintained under `.agents/notes/rejected/`.

Each note has a filename convention including a date and descriptive slug, e.g., `2026-08-31-readd-better-sidebar-alpha2.md`.

### i18n Pairing

- Each English note has a corresponding Chinese note with a mirrored filename, e.g., `.md` and `.zh.md`.
- The paired relationship is maintained and verified through a YAML file such as `.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.i18n.yaml`, encoding git blob hashes of each side for consistency checks.

This structure supports bilingual documentation and smooth translation auditing over the lifecycle of agent notes.

---

## 3. Agent Skills: Structure and Usage

Agent skills are specialized domain instructions packaged in `.agents/skills/` directories, each containing a `SKILL.md` manifest file describing the skill.

### Key Fields in SKILL.md

- **name**: Unique skill identifier, e.g., `dsh-web-agent-coding`.
- **description**: Human-readable purpose and scope of the skill.
- **whenToUse**: Specific circumstances or trigger points for invoking the skill.
- **user-invocable** (optional): Whether the skill can be invoked directly by users.
- **disable-model-invocation** (optional): Can disable model-based invocation (for skills purely documentation or instructions).

### Representative Example: `dsh-web-agent-coding`

- Manages implementation, maintenance, or configuration changes targeting dsh-web core source code, scripts, assets, and docs.
- Enforces scoping rules to only relevant subdirectories or packages depending on the change impact.
- References other specialized skills for reviewing code, verifying release pipelines, or managing documentation [`.agents/skills/dsh-web-agent-coding/SKILL.md:1-36`]().

### Personal vs Repository Skills

Notes on repository skill management are captured (e.g., [2026-09-10-personal-skills-canonical-home.md](.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.md)):

- Repository-level skills in `.dsh/skills/` historically carried vendor duplicates of personal skills.
- Now, personal skills resolve exclusively from a canonical home under `~/.agents/skills/`.
- Repository-specific skills (skin developer, pet developer, community plugin developer, release) remain versioned in the repo but have moved to `.agents/skills/`.

---

## 4. Data Flow and Management

### Note Lifecycle Flow

1. **Author Proposal**: Agent or contributor drafts markdown note in `/notes/proposed/`.
2. **Review & Discussion**: Peers inspect, comment via PRs, and iterate.
3. **Decision**:
   - If accepted, move note to `/notes/implemented/`.
   - If rejected, move note to `/notes/rejected/`.
4. **i18n Pairing**: Corresponding translated note created/updated side-by-side.
5. **Consistency Verification**: SHA hashes stored in `.i18n.yaml` files ensure both language docs stay consistent.

### Skill Invocation Flow

- Upon a request impacting dsh-web workflow:
  - The matching agent skill is selected based on the `whenToUse` predicate.
  - Skill instructions guide input data scoping, reasoning boundaries, and delegation.
  - Specialized skills like `dsh-web-release` trigger complex release pipelines with explicit authorization checks.
  
### Repository Integration

- Agent note edits and skill files are part of the source managed under Git, included in CI verification pipelines for correctness and consistency.
- Skills and notes are used internally by automated agents and optionally surfaced to user workflows.
- Skills encode patterns for delegation, failure handling, and scoped context loading, enabling reliable automation aligned with repository ownership.

---

## 5. Key Classes and Functions

While agent notes and skills are primarily declarative markdown documents, their processing logic is implemented in scripts and systems such as:

- **Scripts for Lifecycle Transitions**: Moving notes between proposed, implemented, and rejected states; paired with i18n YAML updates and hash recalculations.

- **Skill Loaders**: Extract and instantiate skill metadata for runtime invocation.
  
- **Verification Tools**: E.g., `scripts/i18n-audit.mjs` verifies translation parity based on paired note hashes.

- **Integration with CI Checks**: Ensures that lifecycle rules, i18n consistency, and skill correctness are part of test automation.

---

## 6. Agent Notes on .agents/ Best Practices and Recent Major Decisions

### Re-adding Better Sidebar Note Lifecycle

- The note titled "Re-add dsh-better-sidebar to the alpha.2 aggregate" documents how a widely used sidebar plugin was temporarily excluded and then restored to the aggregate build due to dependency and import issues.
- Details include how the exact package version pinning in aggregate manifests and peer dependencies ensures compatibility during cohort transitions.
- Represents an example of an implemented architecture note with explicit references to CI validation and smoke tests [`.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md:1-37`]().

### Personal Skills Canonical Home

- Clarifies the consolidation of development skills under a central directory (`~/.agents/skills/`) rather than duplications in the repo.
- Repository-exclusive skills remain versioned alongside the repo but have migrated paths to `.agents/skills`.
- This simplification removes stale or conflicting copies, improving developer experience and skill load reliability [`.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.md:1-34`]().

---

## 7. Diagrams

### Diagram 1: Agent Notes Lifecycle Workflow

```mermaid
flowchart TD
  Proposed[".agents/notes/proposed/"]
  Review["Peer Review & Discussion"]
  Decision{"Decision"}
  Implemented[".agents/notes/implemented/"]
  Rejected[".agents/notes/rejected/"]
  I18nPair["i18n Note Pairing (EN/ZH) + YAML Hash check"]

  Proposed --> Review
  Review --> Decision
  Decision -->|Accept| Implemented
  Decision -->|Reject| Rejected
  Implemented --> I18nPair
  Rejected --> I18nPair
```

_Sources: `.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md:1-37`_

---

### Diagram 2: Agent Skill Invocation and Scoping in dsh-web

```mermaid
flowchart TD
  UserRequest["User Request (e.g. Code Change, Release, Pet Dev)"]
  Dispatcher["Agent Skill Dispatcher"]
  dshWebCoding["dsh-web-agent-coding"]
  dshWebRelease["dsh-web-release"]
  dshPetDev["dsh-web-pet-developer"]
  SkillLoad["Load SKILL.md Metadata"]
  ScopedRun["Load Context, Scoping & Delegation"]
  Output["Output Actions & Responses"]

  UserRequest --> Dispatcher
  Dispatcher --> SkillLoad
  SkillLoad -->|Match whenToUse| dshWebCoding
  SkillLoad -->|Match whenToUse| dshWebRelease
  SkillLoad -->|Match whenToUse| dshPetDev
  dshWebCoding --> ScopedRun
  dshWebRelease --> ScopedRun
  dshPetDev --> ScopedRun
  ScopedRun --> Output
```

_Sources: `.agents/skills/dsh-web-agent-coding/SKILL.md:1-36`, `.agents/skills/dsh-web-release/SKILL.md:1-140`, `.agents/skills/dsh-web-pet-developer/SKILL.md:1-123`_

---

### Diagram 3: Natural Language to Code Entity Mapping for Aggregate Patch (Better Sidebar Example)

```mermaid
graph LR
  NL["User says: 'Re-add better-sidebar to alpha.2 aggregate'"]
  NoteFile[".agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md"]
  AggregateScript["scripts/aggregate.mjs"]
  PatchYaml["cordis.patch.yml (aggregate patch)"]
  SmokeTest["scripts/e2e-mount.sh (smoke test)"]
  PNPMWorkspace["pnpm-workspace.yaml (minimumReleaseAgeExclude)"]

  NL --> NoteFile
  NoteFile --> AggregateScript
  AggregateScript --> PatchYaml
  PatchYaml --> SmokeTest
  PNPMWorkspace --> AggregateScript
```

_Sources: `.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md:1-37`, related scripts referenced therein_

---

## 8. Summary Table of Representative Agent Skills in .agents/skills/

| Skill Name                 | Purpose & Scope                                                                                      | Invocation Context                                                            |
|----------------------------|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| dsh-web-agent-coding       | Code implementation, maintenance, configuration changes scoped to dsh-web source and scripts.     | On code or scripting change requests                                         |
| dsh-web-release            | Executing authorized releases; compatibility gates, recovery guidance, audit checks.               | On explicit release requests                                                  |
| dsh-web-pet-developer      | Creating and integrating pets into the dsh-pet plugin; manifest and asset authoring and validation. | When user requests pet creation, calibration, registration                    |
| dsh-web-community-plugin-developer | Developing and registering community plugins; injection points and compatibility.                       | When community plugin lifecycle events occur                                 |
| dsh-web-skin-developer     | Skin authoring, adaptation, and verification for GUI theming.                                      | When modifying or creating GUI skins                                          |

All repository skills are organized and managed under `.agents/skills/`, logically grouping workflows by development domain.

_Sources: `.agents/skills/*.md`_

---

# References

The content and diagrams above are based directly on the following source files:

- `.agents/skills/dsh-web-agent-coding/SKILL.md:1-36`
- `.agents/skills/dsh-web-release/SKILL.md:1-140`
- `.agents/skills/dsh-web-pet-developer/SKILL.md:1-123`
- `.agents/notes/implemented/architecture/2026-08-31-readd-better-sidebar-alpha2.md:1-37`
- `.agents/notes/implemented/simplification/2026-09-10-personal-skills-canonical-home.md:1-34`

These were authoritative references for agent notes arrangement, i18n note pairing conventions, skill descriptor format, and lifecycle logic.

---

This concludes the detailed technical documentation of the `.agents/` knowledge base for Agent Notes & Skills in the dsh-web codebase.

---

# Page: Localization (dsh-i18n)

# Localization (dsh-i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/i18n.md](docs/i18n.md)
- [docs/release-notes/v0.2.1.md](docs/release-notes/v0.2.1.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)

</details>



This section provides a high-level overview of the localization system in the DeepSeek Harness (DSH) Web ecosystem, focusing on the `dsh-i18n` language-pack package and the conventions used for localization in individual plugins. It explains how the third language (Russian) support is managed centrally, how language packs integrate with per-plugin locales, and how verification tooling enforces language consistency and quality. Detailed technical information and usage instructions are covered in the child pages.

---

## Overview of Localization in dsh-web

The DSH Web platform uses a structured multi-language localization system to support English (`en`), Simplified Chinese (`zh`), and Russian (`ru`) languages. Each plugin package maintains its own set of locale dictionaries for `zh` and `en`, which are fully type-checked and enforced for key parity at compile time. This ensures consistent bilingual coverage within each package.

For additional languages beyond `zh` and `en`, especially Russian (`ru`), a centralized approach is adopted: The `dsh-i18n` package acts as a dedicated language pack that provides the full Russian translations for all plugins in a single place. This design avoids scattering the translation workload and review process across multiple packages, simplifying maintenance and contribution.

At runtime, the localization mechanism integrates plugin-specific dictionaries with the global catalog managed by the framework’s SDK locale service, enabling seamless language switching and fallback handling.

---

## Centralized Russian Language Pack (`dsh-i18n`)

The `dsh-i18n` package is a pure browser-side plugin responsible for managing the Russian translations for all DSH plugin namespaces. It works as follows:

- In `dsh-i18n`, the Russian language is registered globally via `ctx.locale.addLanguage({ id: 'ru', label: 'Русский', fallback: 'en' })`.
- The package then registers Russian locale dictionaries separately for each plugin’s namespace using `ctx.locale.register(ns, 'ru', dict)`. Here, `ns` refers to the plugin’s namespace, and `dict` is the Russian translation dictionary.
- Each plugin package continues to own and ship its own `zh` and `en` dictionaries exclusively. `ru` dictionaries live only in `dsh-i18n`, located at `packages/dsh-i18n/src/client/ru/<pluginShortName>.ts`.
- There is a central map of namespaces to these Russian dictionary modules in `src/client/ru/index.ts`.
- This approach keeps source packages unchanged for Russian, centralizes the translation effort, ensures parity, and streamlines external contribution review.

### Registration Failure Semantics

- `addLanguage` throws if the language id is already registered or fallback chain is invalid; errors during this are caught to allow registering dictionaries.
- `register` throws if the `(namespace, locale)` pair is registered multiple times.
- Registrations are idempotent and disposable.

### Runtime Behavior for Legacy Sidebar Rows

- Some legacy sidebar UI components in plugins like `dsh-task-board` and others rendered text using localized helpers tied to `documentElement.lang`, causing them to ignore dynamic language switching.
- This was addressed by wiring their localized helpers to `ctx.locale.bind(NS)` to listen to the SDK’s locale events dynamically.
- The sidebar entry core supports an optional `refresh` subscription that updates UI labels and tooltips on language change.
- This ensures language switching applies immediately without page reloads.

---

## i18n Key Consistency and Audit Gate

A comprehensive repository gate and audit tooling (`scripts/i18n-audit.mjs`) enforce critical invariants to maintain localization quality:

- Verifies parity of message keys between `zh` and `en` dictionaries in each plugin.
- Verifies that placeholders (`{placeholder}`) are consistent across `zh`, `en`, and `ru`.
- Checks that `ru` dictionaries in `dsh-i18n` fully cover the `zh` keys of every plugin.
- Scans client-side source code for untranslated Chinese (CJK) text literals outside of dictionaries, whitelisting only annotated lines.
- Allows line/file opt-outs via `i18n-allow: <reason>` comments.
- Reports per-namespace coverage and exports JSON templates for translators.

This gate is integrated as a core pre-merge check alongside type checking, testing, and docs verification, ensuring no regressions.

---

## UI Localization Workflow Summary

1. Plugins maintain and ship bilingual (zh/en) locale dictionaries internally.
2. Russian translations reside in `dsh-i18n`, mapping plugin namespaces to their respective ru dictionaries.
3. Upon startup, `dsh-i18n` registers Russian language and hooks up all `ru` dictionaries.
4. Plugins use `ctx.locale` scoped translation seats (`ctx.locale.bind(ns)`) in their UI components, enabling reactive localization.
5. Language switching updates UI promptly, covering shell and plugin client components.
6. Localization consistency is enforced with `pnpm i18n:check` (which runs the audit script).
7. Docs follow strict bilingual pairing, enforced by `pnpm docs:check`, including README triplets with English, Chinese, and pairing records.

---

## Relation of dsh-i18n to Per-Plugin Locale Conventions

Each plugin package defines its `zh` and `en` translations internally in `src/client/locales/` or similar structures. These are registered with the SDK locale system scoped to the plugin namespace.

The `dsh-i18n` package complements this by registering the third language `ru` dictionaries centrally for all plugins, avoiding duplication of Russian translation files inside every plugin.

This means:

- Package source remains focused on bilingual support.
- `dsh-i18n` acts as a centralized Russian language pack, with a clean separation of responsibilities.
- The codebase and audit gating rely on the assumption that only `zh/en` pairs reside in the plugin packages.
- RU support is effectively a "plug-in" layer that plugs into existing namespaces.
  
This layered approach aligns with maintainability, separation of concerns, and efficient workload distribution.

---

## Further Reading and Details

This page provides a high-level overview of the localization strategy and language pack architecture in dsh-web. For implementation specifics and verification details, please refer to the dedicated child pages:

- [Language Pack Architecture](#8.1) — Details on the internal structure of the `dsh-i18n` package, registration wiring, and the organization of Russian locale overrides for each plugin.
- [README i18n & Docs Verification](#8.2) — Explanation of the README bilingual triplet files, their pairing mechanism, the `verify-docs.mjs` automation script for documentation consistency, and how localized docs are maintained.

---

## Diagrams: Bridging Natural Language Space to Code Entities

### Diagram 1: Localization Package and Plugin Namespace Integration

```mermaid
graph TD
  NL[Natural Language Space] -->|dictionary keys| ZH_EN[Plugin zh/en locales]
  NL -->|dictionary keys| RU[dsh-i18n ru locales]

  subgraph Plugin1 "dsh-task-board"
    NS1[Namespace: dsh-task-board]
    ZH_EN --> NS1
    RU --> NS1
  end

  subgraph Plugin2 "dsh-ssh"
    NS2[Namespace: dsh-ssh]
    ZH_EN --> NS2
    RU --> NS2
  end

  NL --> LocaleService["SDK ctx.locale Service"]
  LocaleService --> NS1
  LocaleService --> NS2

  RU -->|register(ns, "ru", dict)| LocaleService
  ZH_EN -->|register(ns, {zh,en})| LocaleService
```

This diagram shows the split of language dictionaries: plugins own bilingual `zh/en` locales, and the centralized `dsh-i18n` owns the `ru` locales for each plugin namespace, all registered with the SDK's locale service.

---

### Diagram 2: Localization Flow from Dictionaries to UI Components

```mermaid
graph LR
  DSH_UI["Client UI Component"]
  LocaleService["ctx.locale Service"]
  Dict_ZH_EN["Plugin's zh/en dict"]
  Dict_RU["dsh-i18n ru dict"]

  LocaleService -->|bind(ns)| DSH_UI
  Dict_ZH_EN -->|register(ns, {zh, en})| LocaleService
  Dict_RU -->|register(ns, 'ru')| LocaleService

  subgraph Runtime
    LocaleService
    DSH_UI
  end
```

Here the client UI component binds to a translate seat (namespace-bound) from the locale service, which serves translations from both plugin-local bilingual dictionaries and centralized Russian dictionaries.

---

## Sources

- `.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md:1-35`  
- `docs/i18n.md:1-75`  
- `docs/AGENTS.md:1-153`  
- `scripts/verify-docs.mjs:1-153`

---

# Page: Language Pack Architecture

# Language Pack Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md)
- [.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.i18n.yaml](.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.md](.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.md)
- [.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.zh.md](.agents/notes/implemented/feature/2026-09-10-whale-yuan-voucher-token-bank.zh.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/i18n.md](docs/i18n.md)
- [docs/release-notes/v0.2.1.md](docs/release-notes/v0.2.1.md)
- [docs/screenshots/35-usage-token-bank.webp](docs/screenshots/35-usage-token-bank.webp)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/dsh-i18n/src/client/ru/usage.ts](packages/dsh-i18n/src/client/ru/usage.ts)
- [packages/dsh-usage/README.i18n.yaml](packages/dsh-usage/README.i18n.yaml)
- [packages/dsh-usage/README.md](packages/dsh-usage/README.md)
- [packages/dsh-usage/README.zh.md](packages/dsh-usage/README.zh.md)
- [packages/dsh-usage/src/client/UsageSectionCard.tsx](packages/dsh-usage/src/client/UsageSectionCard.tsx)
- [packages/dsh-usage/src/client/locales.ts](packages/dsh-usage/src/client/locales.ts)
- [packages/dsh-usage/src/client/voucher.ts](packages/dsh-usage/src/client/voucher.ts)
- [packages/dsh-usage/src/core/types.ts](packages/dsh-usage/src/core/types.ts)
- [packages/dsh-usage/src/host/usage-service.ts](packages/dsh-usage/src/host/usage-service.ts)
- [packages/dsh-usage/tests/section-card.spec.tsx](packages/dsh-usage/tests/section-card.spec.tsx)
- [packages/dsh-usage/tests/usage-service.spec.ts](packages/dsh-usage/tests/usage-service.spec.ts)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)

</details>



This page (section 8.1) documents the architecture of the dsh-i18n language pack system within the dsh-web monorepo. It explains the structure of the language pack package, the per-plugin language overrides especially the Russian (`ru/`) translations approach, and the wiring of the internationalization system into the plugin runtime via `ctx.locale.register`. This is a LEAF page focused on the internal mechanisms enabling multilingual UI support through locale namespaces and dictionary registrations.

---

## Overview

The dsh-web project uses a modular localization system based on:

- A centralized dsh-i18n package responsible for maintaining non-Chinese language translations (notably Russian `ru/`), serving as overrides/extensions for multiple plugins.
- Per-plugin primary language dictionaries in Chinese (`zh`) as the authoritative key source, with English (`en`) mirrors.
- Conventionally, plugins keep their `zh` and `en` dictionaries in their own package under `src/client/locales.ts`.
- The `ru` (Russian) locale dictionaries for all plugins are centrally maintained under the dsh-i18n package in `src/client/ru/`.
- Language dictionaries map fully qualified keys (e.g., `usage.title`) to localized strings.
- The runtime Hook `ctx.locale.register` is used to register these dictionaries into the global localization context.
- The consumer UI code calls translator helpers to resolve keys to the active language.

This design scales well for the monorepo, decoupling core plugin translations from third languages (Russian here), managed centrally.

---

## Package Structure & Data Flow

### Primary Languages: Chinese & English per Plugin

Each plugin hosts its main language dictionaries locally as JavaScript/TypeScript exports with namespaces. For example, the **dsh-usage** plugin has:

- **`packages/dsh-usage/src/client/locales.ts`**:  
  Defines Chinese (`zh`) and English (`en`) dictionaries for keys like `'usage.title'`.  
  The Chinese dictionary is the authoritative key source, the English dictionary mirrors all keys.  
  It exports functions like `dictionary()` and `t(key, params)` for retrieving localized strings, with runtime fallback to Chinese if English is not used.  

### Russian Override Dictionaries in dsh-i18n

Translations for Russian live centrally under the dsh-i18n package to ease maintenance and consistency:

- **`packages/dsh-i18n/src/client/ru/usage.ts`**:  
  Contains the Russian override dictionary for the `dsh-web-ui-usage` namespace keys.  
  This file mirrors the Chinese key set from the dsh-usage package and provides Russian translations.  
  It follows a strict policy: on any change or addition of keys in upstream packages' Chinese dictionaries, the Russian dictionary must be updated and then verified via `pnpm i18n:check`.

This architectural choice avoids duplicate dictionaries per plugin for third languages, simplifying updates and synchronizations.

### Dictionary Namespaces & Registration

Localization keys are scoped via namespaces matching the plugin's identity, for example:

- `dsh-web-ui-usage` is the namespace for the dsh-usage plugin.

The registration process at runtime injects dictionaries under these namespaces into the localization context so UI components can translate text via the active locale.

The key integration point is the **`ctx.locale.register`** API, where:

- Each plugin calls `ctx.locale.register(namespace, dictionaries)` passing in the per-language dictionary bundles.
- The dsh-i18n package also registers the Russian dictionaries for all plugins it maintains overrides for.

This creates a unified translation catalog accessible globally via the locale API.

---

## Key Code Entities

### Plugin Locale Dictionaries (Example: dsh-usage)

File: `packages/dsh-usage/src/client/locales.ts` [lines 1-153]()

- Exports the namespace `NS = 'dsh-web-ui-usage'`.
- Exports Chinese dictionary (`zh`) as the source of truth.
- Exports English dictionary (`en`) as a full mirror.
- Provides `dictionary()` function that returns either `zh` or `en` based on the document language at call time.
- Provides `t(key, params?)` function for translating keys with template parameters.
- Example keys include `'usage.title'`, `'usage.config.enabled'`, `'usage.tokens.output'`, etc.

### Russian Override Dictionary

File: `packages/dsh-i18n/src/client/ru/usage.ts` [lines 1-62]()

- Exports Russian (`ru`) dictionary for the `dsh-web-ui-usage` namespace.
- Covers all keys found upstream in the `zh` dictionary, providing Russian translations.
- Examples:  
  - `'usage.title': 'Статистика использования'`  
  - `'usage.balance': 'Баланс'`  
  - `'usage.config.enabled': 'Включить плагин'`.

### Registration Wiring in Plugin Runtime

Although the exact registration call is not shown in the excerpts, the architecture follows the Cordis plugin conventions ([packages/AGENTS.md:17-38]() for injected services):

- The plugin's `apply(ctx)` function calls `ctx.locale.register(NS, { zh, en })` to register local dictionaries.
- dsh-i18n package during its initialization registers per-plugin Russian dictionaries via `ctx.locale.register(...)` with `{ ru }`.
- This wiring enables UI code within a plugin or globally to call `t('namespace.key')` and retrieve the localized string for the active language.

---

## Dataflow Diagram: Natural Language to Code Entity

This diagram illustrates how user-visible natural language (e.g., UI labels) link to language namespace dictionaries in code and their wiring in the runtime localization system.

```mermaid
graph TD
  NL["Natural Language (UI Text)"]
  PluginLocale["Plugin Locale Dictionaries<br/>(e.g. dsh-usage/src/client/locales.ts)"]
  CentralRuOverrides["Central Russian Overrides<br/>(dsh-i18n/src/client/ru/*.ts)"]
  LocaleContext["Localization Runtime Context<br/>(ctx.locale)"]
  UIComponents["UI Components / React"]
  Translator["Translator Helpers<br/>t(key, params)"]

  NL -->|Authoring| PluginLocale
  NL -->|Authoring| CentralRuOverrides
  PluginLocale -->|Register| LocaleContext
  CentralRuOverrides -->|Register| LocaleContext
  LocaleContext --> Translator
  Translator --> UIComponents
  UIComponents -->|Render| NL
```

Sources:  
- `packages/dsh-usage/src/client/locales.ts:1-153`  
- `packages/dsh-i18n/src/client/ru/usage.ts:1-62`  
- `packages/AGENTS.md:17-38` (plugin wiring principles)

---

## Module Dependency & Internal Flow

The following sequence describes the initialization and usage flow in runtime:

1. **Plugin Startup:**  
   The plugin (like dsh-usage) loads its `ns`, then imports or defines its `zh` and `en` dictionaries.

2. **Locale Registration:**  
   The plugin calls `ctx.locale.register(NS, { zh, en })` injecting its dictionaries into the global locale context.

3. **dsh-i18n Initialization:**  
   Separately, the dsh-i18n package loads Russian override dictionaries for the same namespace, calling `ctx.locale.register(NS, { ru })`.

4. **Locale Resolution at Runtime:**  
   When the UI needs to display text keyed by a namespace and key (e.g., `dsh-web-ui-usage.usage.title`), it queries the locale context.

5. **String Selection:**
   The locale context serves the string for the active locale. If `ru` locale is active and a key exists in Russian, it is returned; else fallback to plugin's base `zh` or `en`.

6. **Translator Helper Calls:**
   UI components use translator helpers to fetch localized strings via the namespace keyed dictionary.

---

## Example: Localization Key Lifecycle

| Stage               | Example                         | Explanation                            |
| ------------------- | ------------------------------- | ------------------------------------ |
| Key Definition      | `'usage.title'`                  | Defined in `zh` dictionary of dsh-usage plugin. |
| English Mirror      | `'usage.title'` mapped to `'Usage Statistics'` in en dictionary | Full mirror for English UI.           |
| Russian Override    | `'usage.title'` mapped to `'Статистика использования'` in `dsh-i18n` ru dictionary | Russian translation maintained centrally. |
| Registration        | `ctx.locale.register('dsh-web-ui-usage', { zh, en })` + `ctx.locale.register('dsh-web-ui-usage', { ru })` | Both dictionaries registered at app init. |
| Runtime Translation | Calling `t('usage.title')` from locale `ru` | Returns Russian string if active locale is Russian. |

Sources:  
- `packages/dsh-usage/src/client/locales.ts`  
- `packages/dsh-i18n/src/client/ru/usage.ts`    
- `packages/AGENTS.md:17-38`

---

## Wiring Example in React Client UI

Using the dsh-usage module example:

- React components like `UsageSectionCard` import `t()` from `locales.ts`.
- They call `t('usage.title')` to get localized display text.
- The `t()` function internally calls `dictionary()` to select the active language dictionary.
- Dictionary selection depends on browser `document.documentElement.lang`.
- The locale context includes the Russian dictionary as registered by dsh-i18n; if the user locale is Russian, it resolves to the override dictionary keyed there.

This seamless integration enables polymorphic runtime UI language switching without per-plugin duplication of third-language resources.

Sources:  
- `packages/dsh-usage/src/client/locales.ts:131-145`  
- `packages/dsh-usage/src/client/UsageSectionCard.tsx:14`  
- `packages/dsh-i18n/src/client/ru/usage.ts`

---

## Diagram: System Namespaces and Source Paths

```mermaid
graph TD
  DSH_I18N["dsh-i18n<br/>package"]
  DSH_USAGE["dsh-usage<br/>plugin"]
  RU_USAGE["ru/usage.ts<br/>Russian overrides"]
  LOCAL_LOCALES["src/client/locales.ts<br/>zh/en dictionaries"]
  CONTEXT["ctx.locale Context"]

  DSH_USAGE -->|Exports| LOCAL_LOCALES
  DSH_I18N -->|Exports| RU_USAGE
  LOCAL_LOCALES -->|Register| CONTEXT
  RU_USAGE -->|Register| CONTEXT
```

Sources:  
- `packages/dsh-i18n/src/client/ru/usage.ts`  
- `packages/dsh-usage/src/client/locales.ts`  
- `packages/AGENTS.md:17-38`

---

## Enforcement via Verification Tooling

To maintain synchronization between source plugin dictionaries and the centralized third language overrides, the project enforces a strict verification step:

- The `pnpm i18n:check` script verifies all upstream `zh` keys have corresponding `ru` keys in dsh-i18n.
- Missing keys or mismatched parameter placeholders cause verification to fail, preventing stale translations.
- This ensures consistency and language pack integrity across the monorepo.

---

# Summary

The dsh-web localization architecture is a hybrid model:

- **Primary per-plugin Chinese (`zh`) and English (`en`) dictionaries** live in each plugin's own repository code.
- **Centralized Russian (`ru`) overrides** are maintained in the dsh-i18n package under `ru/` folders per plugin.
- Dictionaries are registered into the shared Cordis `ctx.locale` system, which manages runtime locale resolution.
- Plugin UI components load translator helpers that consume the locale context, performing key lookups by namespace.
- Verification tooling ensures harmony and completeness between base plugin dictionaries and centralized overrides.

This architecture cleanly separates core plugin translations from secondary languages, improving maintainability and operational scaling for multilingual support in the dsh-web ecosystem.

---

Sources:

- `packages/dsh-i18n/src/client/ru/usage.ts:1-62`  
- `packages/dsh-usage/src/client/locales.ts:1-153`  
- `packages/dsh-usage/src/client/UsageSectionCard.tsx:14`  
- `packages/AGENTS.md:17-38`

---

# Page: README i18n & Docs Verification

# README i18n & Docs Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/i18n.md](docs/i18n.md)
- [docs/release-notes/v0.2.1.md](docs/release-notes/v0.2.1.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/dsh-community-plugins/README.i18n.yaml](packages/dsh-community-plugins/README.i18n.yaml)
- [packages/dsh-community-plugins/README.md](packages/dsh-community-plugins/README.md)
- [packages/dsh-community-plugins/README.zh.md](packages/dsh-community-plugins/README.zh.md)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)

</details>



This section covers the detailed mechanisms and tooling around maintaining bilingual README documents in this repository, enforcing documentation consistency, managing the i18n language packs, and organizing long-term docs including release notes. The tools and conventions described here ensure all user-facing package README files are synchronized in English and Chinese, and that the release notes and documentation layout adhere to strict rules to guarantee quality and maintainability.


## 1. README.i18n.yaml Triplets and Bilingual Docs Consistency

Every package in the repository must maintain a **bilingual trio** of README files in the same directory:

- `README.md` (English version)
- `README.zh.md` (Chinese version)
- `README.i18n.yaml` (pairing consistency record)

The `README.i18n.yaml` file records the git blob hashes of both the English and Chinese README files at the last confirmed consistent state. This approach makes the bilingual pairing a **mechanical contract** and allows tooling to detect any divergence or unsynchronized edit.

### Key rules and flow:

- Both English and Chinese README files must express the same factual content with a mirrored **document structure**.

- The first-level heading (H1) must be the package name, followed immediately by the **language switcher line**:
  - English README: `English | [中文](README.zh.md)`
  - Chinese README: `[English](README.md) | 中文`

- The structure mirrors the following:
  - Headings levels and order
  - Code fences (language markers)
  - Table rows and columns
  - List types and counts
  - All link targets exist and point correctly, with anchors matching headings

- The pairing YAML records hashes calculated using `git hash-object` directly on the file contents, independent of Git commit history (content-addressed).

- When editing, either README side is first updated, then the other side synchronized. After mutual confirmation, `README.i18n.yaml` must be re-recorded to update the pairing hashes.

This strict pairing contract ensures clean, simultaneous bilingual documentation where each language is equally authoritative, without accidental text drift or translation inconsistencies.

### Tooling: `scripts/verify-docs.mjs`

A core script to enforce the above rules mechanically. It performs these checks:

- Confirms the presence of all three files per package.

- Verifies the hashes inside `README.i18n.yaml` match the current file contents.

- Checks that language switcher lines exist right after H1 in both language files.

- Validates markdown structural mirroring (using a "signature" of headings, fences, tables, and lists).

- Ensures all relative links resolve correctly and heading anchors are valid.

- Checks `package.json` descriptions for scaffold placeholders (such as `<edit me>`).

The script supports the following CLI usage:

- `node scripts/verify-docs.mjs` — run all checks, fails on errors (used in CI).

- `node scripts/verify-docs.mjs --list` — list the current sync status per package, does not fail.

- `node scripts/verify-docs.mjs --write <package-dir>` — regenerate the pairing hash file after manual verification of sync.

The verification process is essential to pull request validation and helps maintain documentation quality across the ever-growing codebase.

```mermaid
flowchart TB
  A["Edit README.md or README.zh.md"]
  B["Sync other language README"]
  C["Run verify-docs.mjs --write"]
  D["Update README.i18n.yaml with new hashes"]
  E["Run verify-docs.mjs (CI Gate)"]
  F{"Hashes match?"}
  G["Pass: Docs consistent"]
  H["Fail: Docs out of sync"]

  A --> B --> C --> D --> E --> F
  F -->|Yes| G
  F -->|No| H
```

**Sources:**  
`scripts/verify-docs.mjs:1-153`  
`docs/AGENTS.md:1-153`  
`docs/i18n.md:1-75`  


## 2. README.i18n.yaml File Format and Content

The `README.i18n.yaml` file strictly records the git blob hashes of the paired README files. It includes header comments describing its purpose and how to regenerate after synchronizing the texts.

Example snippet:

```yaml
# Bilingual-pair consistency record (docs/i18n.md): the git blob hash of each
# side as of the last confirmed-consistent state. Both languages carry equal authority;
# after editing either side, bring the other along and re-record with:
#   node scripts/verify-docs.mjs --write <dir>
README.md: 0ac937f0d73e2e4c4d6f8d11adedee07bb1b783c
README.zh.md: 789e2794e027faa6be59531d6b959eaa688a0700
```

The strict content-addressed approach avoids relying on Git commits and allows re-recording hashes independent of commits.

**Sources:**  
`packages/dsh-community-plugins/README.i18n.yaml:1-7`  
`scripts/verify-docs.mjs:40-59`  
`docs/i18n.md:8-19`  


## 3. Docs Layout and Release Notes Organization

Long-lived documentation and release notes live under the `docs/` directory, strictly divided by purpose:

- **`docs/` long-term docs:** cross-package process documents, conventions, and guides (e.g., `AGENTS.md`, `i18n.md`). These are maintained with the same stringent rules for link preservation and formatting.

- **`docs/release-notes/`**: Each release note snapshot is stored as a `.md` file named by version, e.g., `v0.2.1.md`. These files are bilingual with English first and the Chinese translation following inside a collapsible section for readability. Release notes are automatically used by the release pipeline.

- **`docs/archive/`**: One-off task handovers, snapshotted validation records, and frozen state notes that no longer describe current behavior.

The repository gatekeeper enforces that no one-off or draft docs appear in the main `docs/` tree.

### Release Notes Example

Here is an excerpt from a release note file `docs/release-notes/v0.2.1.md`:

```markdown
This release contains 40 new features, 31 bug fixes, 46 other changes.
本次发布包含 40 项新功能、31 项修复、46 项其他改动。

### New Features / 新功能

- [release] generate bilingual release notes (EN + ZH) / 生成中英双语发布说明（EN + ZH）
- [skins] add Summer Liquid Glass (夏沫琉璃) skin (v2) / 新增「夏沫琉璃」皮肤（v2）
- ...
```

The style is English first, Chinese parallel, with bullet lists succinctly representing changes.

**Sources:**  
`docs/release-notes/v0.2.1.md:1-64`  
`docs/AGENTS.md:1-81`  


## 4. UI Language Packs Architecture and Audit Gate (dsh-i18n)

Beyond README bilingualism, **runtime UI text is localized via the shared locale service**. Key points:

- Each package ships only `zh` (Chinese) and `en` (English) dictionaries alongside client code in `src/client/`.

- The `dsh-i18n` package provides a centralized third language pack for Russian (`ru`), systematically registering Russian translations on top of the existing zh/en pairs without modifying source packages.

- The central ru dictionaries live inside `packages/dsh-i18n/src/client/ru/` per source package and are registered with the shared SDK locale service via `ctx.locale.register(namespace, 'ru', dict)`.

- This design isolates third languages, simplifies management, and consolidates translation efforts.

- The integrity of all locale dictionaries is enforced by `scripts/i18n-audit.mjs` (run via `pnpm i18n:check`), which:

  - Verifies key parity between zh and en dictionaries.

  - Ensures `{placeholder}` tokens match consistently among zh, en, and ru.

  - Checks Russian covers all Chinese keys.

  - Scans all client source files for hardcoded CJK text outside of comments, preventing untranslated leakage.

- The audit script is a mandatory gate in CI before merging to ensure translation and code quality.

- At runtime, UI text rendered via translation helpers uses wired translation seats bound to the active locale, with support for live language switching.

### Summary Diagram: Natural Language Space to Code Entity Space (README Triplets)

```mermaid
flowchart TB
  subgraph NL["Natural Language Space"]
    EN_MD["README.md (English)"]
    ZH_MD["README.zh.md (Chinese)"]
    I18N_YAML["README.i18n.yaml (Hash Record)"]
  end

  subgraph Code["Code Entity Space"]
    VerifyDocs["scripts/verify-docs.mjs"]
    GitHashes["git hash-object"]
    CI["CI / pnpm docs:check"]
  end

  EN_MD --> VerifyDocs
  ZH_MD --> VerifyDocs
  VerifyDocs --> I18N_YAML
  I18N_YAML --> VerifyDocs
  VerifyDocs --> CI
  GitHashes --> VerifyDocs
```

### Summary Diagram: Natural Language Space to Code Entity Space (Locale Dictionaries)

```mermaid
flowchart TB
  subgraph NL["Natural Language Space"]
    ZH_DICT["zh dictionary"]
    EN_DICT["en dictionary"]
    RU_DICT["ru dictionary"]
  end

  subgraph Code["Code Entity Space"]
    LocaleSDK["@deepseek-ai/dsh-client-locale"]
    dsh_i18n["packages/dsh-i18n"]
    I18nAudit["scripts/i18n-audit.mjs"]
    CI["CI / pnpm i18n:check"]
  end

  ZH_DICT & EN_DICT --> LocaleSDK
  RU_DICT --> dsh_i18n
  dsh_i18n --> LocaleSDK
  LocaleSDK --> UIRuntime["client UI runtime"]
  ZH_DICT & EN_DICT & RU_DICT --> I18nAudit
  I18nAudit --> CI
```

**Sources:**  
`.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md:1-35`  
`docs/i18n.md:56-75`  


## 5. Summary of Data Flow and Verification

The system can be summarized as a layered verification and registration pipeline:

1. **Documentation Layer**: README files edited in parallel English and Chinese → structural and hash verification by `verify-docs.mjs` → bilingual triplet hash record (`README.i18n.yaml`) → CI documentation gate in PRs.

2. **Locale Text Layer**: Source packages maintain base `zh`/`en` dictionaries → `dsh-i18n` package contains the mirrored `ru` dictionaries → all dictionaries loaded and registered to SDK locale service → `i18n-audit.mjs` enforces cross-locale key and placeholder parity, plus scanning for untranslated text → enforced by `pnpm i18n:check` CI gate.

3. **Release Notes & Long-Term Docs**: Separate directory management for stable docs, release notes snapshots, and archives → release notes authored bilingual → consumed directly by release pipeline.

Together, these processes maintain the repository’s high standards of multilingual user documentation and runtime UI localization.

**Sources:**  
All sources combined from earlier sections.


# References

- `scripts/verify-docs.mjs` [scripts/verify-docs.mjs:1-153]()
- `docs/AGENTS.md` [docs/AGENTS.md:1-46]()
- `docs/i18n.md` [docs/i18n.md:1-74]()
- `.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md` [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md:1-34]()
- `packages/dsh-community-plugins/README.i18n.yaml` [packages/dsh-community-plugins/README.i18n.yaml:1-6]()
- `docs/release-notes/v0.2.1.md` [docs/release-notes/v0.2.1.md:1-64]()

---

# Page: Glossary

# 9. Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-review-routes.json](.github/pr-review-routes.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-assign-pr-reviewers.yml](.github/workflows/auto-assign-pr-reviewers.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/pr-contribution-rules.yml](.github/workflows/pr-contribution-rules.yml)
- [.github/workflows/reject-docs-pr.yml](.github/workflows/reject-docs-pr.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ISSUE_TRIAGE.md](ISSUE_TRIAGE.md)
- [PR_TRIAGE.md](PR_TRIAGE.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/archive/dev-flow-changeover-2026-08-20.md](docs/archive/dev-flow-changeover-2026-08-20.md)
- [docs/archive/evidence/skin-webgl-topic-overlay-fixed.png](docs/archive/evidence/skin-webgl-topic-overlay-fixed.png)
- [docs/development.md](docs/development.md)
- [docs/dsh-web-banner.png](docs/dsh-web-banner.png)
- [docs/dsh-web-banner.zh.jpg](docs/dsh-web-banner.zh.jpg)
- [docs/dsh-web-social.jpg](docs/dsh-web-social.jpg)
- [docs/plugins.md](docs/plugins.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [package.json](package.json)
- [packages/dsh-i18n/src/client/ru/remote-web-ui.ts](packages/dsh-i18n/src/client/ru/remote-web-ui.ts)
- [packages/dsh-remote-web-ui/README.i18n.yaml](packages/dsh-remote-web-ui/README.i18n.yaml)
- [packages/dsh-remote-web-ui/README.md](packages/dsh-remote-web-ui/README.md)
- [packages/dsh-remote-web-ui/README.zh.md](packages/dsh-remote-web-ui/README.zh.md)
- [packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx](packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/RemotePanel.tsx](packages/dsh-remote-web-ui/src/client/RemotePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/locales.ts](packages/dsh-remote-web-ui/src/client/locales.ts)
- [packages/dsh-remote-web-ui/src/client/pair-api.ts](packages/dsh-remote-web-ui/src/client/pair-api.ts)
- [packages/dsh-remote-web-ui/src/client/remote-channel.ts](packages/dsh-remote-web-ui/src/client/remote-channel.ts)
- [packages/dsh-remote-web-ui/src/client/remote.module.css](packages/dsh-remote-web-ui/src/client/remote.module.css)
- [packages/dsh-remote-web-ui/src/index.ts](packages/dsh-remote-web-ui/src/index.ts)
- [packages/dsh-remote-web-ui/src/pairing.persist.test.ts](packages/dsh-remote-web-ui/src/pairing.persist.test.ts)
- [packages/dsh-remote-web-ui/src/pairing.ts](packages/dsh-remote-web-ui/src/pairing.ts)
- [packages/dsh-remote-web-ui/src/remote-api.ts](packages/dsh-remote-web-ui/src/remote-api.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-boot.ts](packages/dsh-remote-web-ui/src/remote-channel-boot.ts)
- [packages/dsh-remote-web-ui/src/remote-channel-rules.ts](packages/dsh-remote-web-ui/src/remote-channel-rules.ts)
- [packages/dsh-remote-web-ui/src/remote-methods.ts](packages/dsh-remote-web-ui/src/remote-methods.ts)
- [packages/dsh-remote-web-ui/src/routes.ts](packages/dsh-remote-web-ui/src/routes.ts)
- [packages/dsh-remote-web-ui/tests/pairing.spec.ts](packages/dsh-remote-web-ui/tests/pairing.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-api.spec.ts](packages/dsh-remote-web-ui/tests/remote-api.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel-boot.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-channel.spec.ts](packages/dsh-remote-web-ui/tests/remote-channel.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-contract.spec.ts](packages/dsh-remote-web-ui/tests/remote-contract.spec.ts)
- [packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx](packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts](packages/dsh-remote-web-ui/tests/remote-upgrade.spec.ts)
- [packages/dsh-remote-web-ui/tests/routes.spec.ts](packages/dsh-remote-web-ui/tests/routes.spec.ts)
- [packages/dsh-task-board/README.i18n.yaml](packages/dsh-task-board/README.i18n.yaml)
- [packages/dsh-task-board/README.md](packages/dsh-task-board/README.md)
- [packages/dsh-task-board/README.zh.md](packages/dsh-task-board/README.zh.md)
- [packages/dsh-task-board/src/client/board.module.css](packages/dsh-task-board/src/client/board.module.css)
- [packages/dsh-task-board/src/client/board/NewTaskModal.tsx](packages/dsh-task-board/src/client/board/NewTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx](packages/dsh-task-board/src/client/board/TaskBoard.tsx)
- [packages/dsh-task-board/src/client/board/TaskCard.tsx](packages/dsh-task-board/src/client/board/TaskCard.tsx)
- [packages/dsh-task-board/src/client/board/TaskDetail.tsx](packages/dsh-task-board/src/client/board/TaskDetail.tsx)
- [packages/dsh-task-board/src/client/index.ts](packages/dsh-task-board/src/client/index.ts)
- [packages/dsh-task-board/src/core/controller.ts](packages/dsh-task-board/src/core/controller.ts)
- [packages/dsh-task-board/src/core/store.ts](packages/dsh-task-board/src/core/store.ts)
- [packages/dsh-task-board/src/core/tasks.ts](packages/dsh-task-board/src/core/tasks.ts)
- [packages/dsh-task-board/src/core/use-cases/task-update.ts](packages/dsh-task-board/src/core/use-cases/task-update.ts)
- [packages/dsh-task-board/src/protocol.ts](packages/dsh-task-board/src/protocol.ts)
- [packages/dsh-task-board/tests/controller.spec.ts](packages/dsh-task-board/tests/controller.spec.ts)
- [packages/dsh-task-board/tests/project-view.spec.tsx](packages/dsh-task-board/tests/project-view.spec.tsx)
- [packages/dsh-task-board/tests/responsive-css.spec.ts](packages/dsh-task-board/tests/responsive-css.spec.ts)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/contracts/semantic-attrs-v1.md](packages/skins/skin-center/contracts/semantic-attrs-v1.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/SkinCenter.tsx](packages/skins/skin-center/src/client/SkinCenter.tsx)
- [packages/skins/skin-center/src/client/WallpaperPanel.tsx](packages/skins/skin-center/src/client/WallpaperPanel.tsx)
- [packages/skins/skin-center/src/client/background.ts](packages/skins/skin-center/src/client/background.ts)
- [packages/skins/skin-center/src/client/index.ts](packages/skins/skin-center/src/client/index.ts)
- [packages/skins/skin-center/src/client/locales.ts](packages/skins/skin-center/src/client/locales.ts)
- [packages/skins/skin-center/src/client/runtime/backdrop-scene.ts](packages/skins/skin-center/src/client/runtime/backdrop-scene.ts)
- [packages/skins/skin-center/src/client/skin-center.module.css](packages/skins/skin-center/src/client/skin-center.module.css)
- [packages/skins/skin-center/src/client/wallpaper.ts](packages/skins/skin-center/src/client/wallpaper.ts)
- [packages/skins/skin-center/src/index.ts](packages/skins/skin-center/src/index.ts)
- [packages/skins/skin-center/src/macos-library.ts](packages/skins/skin-center/src/macos-library.ts)
- [packages/skins/skin-center/src/pkg-extract.ts](packages/skins/skin-center/src/pkg-extract.ts)
- [packages/skins/skin-center/src/we-library.ts](packages/skins/skin-center/src/we-library.ts)
- [packages/skins/skin-center/src/we-player-source.ts](packages/skins/skin-center/src/we-player-source.ts)
- [packages/skins/skin-center/src/we-routes.ts](packages/skins/skin-center/src/we-routes.ts)
- [packages/skins/skin-center/tests/background.spec.ts](packages/skins/skin-center/tests/background.spec.ts)
- [packages/skins/skin-center/tests/macos-library.spec.ts](packages/skins/skin-center/tests/macos-library.spec.ts)
- [packages/skins/skin-center/tests/pkg-extract.spec.ts](packages/skins/skin-center/tests/pkg-extract.spec.ts)
- [packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx](packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper-panel.spec.tsx](packages/skins/skin-center/tests/wallpaper-panel.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper.spec.ts](packages/skins/skin-center/tests/wallpaper.spec.ts)
- [packages/skins/skin-center/tests/we-library.spec.ts](packages/skins/skin-center/tests/we-library.spec.ts)
- [packages/skins/skin-center/tests/we-player.spec.ts](packages/skins/skin-center/tests/we-player.spec.ts)
- [packages/skins/skin-center/tests/we-routes.spec.ts](packages/skins/skin-center/tests/we-routes.spec.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)
- [scripts/banner/banner.html](scripts/banner/banner.html)
- [scripts/banner/shoot.mjs](scripts/banner/shoot.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



This glossary defines key terms and codebase-specific concepts used throughout the `dsh-web` monorepo, DeepSeek Harness (DSH) Web GUI plugins, skins, marketplace, and desktop wrapper. Each term is explained with emphasis on their implementation, relevant code entities, data flow, and functionality, supported by pointers to specific source files and ranges.

---

## DSH (DeepSeek Harness)

DSH is the foundation Web GUI platform and runtime that `dsh-web` extends with additional plugins and skins. It exposes a profile and plugin system enabling mounting and runtime composition via bundles and patches without modifying DSH source.

- The GUI runs as a web server `/api` backend combined with client-side React UIs.
- Profiles define plugin composition via Cordis patch manifests (`cordis.patch.yml`).
- The official CLI (`dsh`) supports profiles, plugin installation, and launching the web or desktop GUIs.
- `dsh-web` ships as a plugin family for DSH Web.
  
Sources: [README.md:1-132](), [package.json:6-11]()

---

## Cordis Patch / `cordis.patch.yml`

Cordis is a modular runtime system for assembling plugin bundles and patches.

- The `cordis.patch.yml` file defines a patch manifest for mounting plugins and their bundles into DSH Web profiles.
- It organizes rows/families of related plugins, manages scoping, and merges overlays.
- Parsers and runtime loaders consume this to assemble the final runtime environment.
- The patch provides fault-isolation hooks to degrade or isolate families.

The aggregate package compiles an `aggregate.yml` into `cordis.patch.yml` with namespacing and validation.

Sources: [packages/dsh-web-all/cordis.patch.yml:1-40](), [scripts/aggregate.mjs:1-88]()

---

## Aggregate Package (`@linxin666/dsh-web-all`)

This package bundles the entire `dsh-web` plugin family and skins into a single installable.

- Comprises all feature plugins, skins, and support modules.
- Exports a single `cordis.patch.yml` that mounts all components.
- Provides a zero-config all-in-one user install bundle.
- Integrates `dsh-better-sidebar` and other external plugins.
- Its manifest and fingerprints are verified via `aggregate:check` CI script.
  
Implementation notes:

- `aggregate.yml` source compiled using `scripts/aggregate.mjs` to `cordis.patch.yml`.
- Embeds per-plugin version and fingerprinted build artifacts.
  
Sources: [packages/dsh-web-all/package.json:1-20](), [scripts/aggregate.mjs:1-88](), [pnpm-lock.yaml:11-79]()

---

## Family Row

A "family" groups a set of related plugins or UI components mounted together in one patch row:

- Implemented in `shell.ts` and `rows.ts` (e.g. `shell:LineupShell` and `rows:FamilyRow`) in `packages/dsh-web-all/`
- Provides a fault-isolation shell: a mount boundary that can be degraded or replaced if a plugin in the family fails.
- Enables per-family mounting in the Cordis patch manifest.
- It acts as a client bundle and compatibility bridge for settings forms.

Sources: [packages/dsh-web-all/shell.ts:1-80](), [packages/dsh-web-all/rows.ts:1-90]()

---

## Fault-Isolation Shell

A fault-isolation shell is a Cordis runtime construct to isolate plugin failures:

- It wraps a family row or group of plugins.
- If a plugin fails to load, the shell falls back to degraded UI or disables just that section.
- Guarantees the rest of the GUI stays functional.
- Fault detection often involves try/catch around `apply(ctx)` or bundle loading.
  
This concept appears primarily in `shell.ts` of the aggregate package.

Sources: [packages/dsh-web-all/shell.ts:1-80]()

---

## Skin Active State

Represents the currently active visual theme profile and applied skin settings at runtime:

- Managed by Skin Center (`@linxin666/skins/skin-center`).
- Controlled in `skin-controller.ts` and `SkinCenter.tsx`.
- When a skin is active, its visual settings (colors, backgrounds, decorations) propagate globally.
- Supports Live Preview, Try-On mode, and Apply mode for skins.

The active state serializes to JSON and persists in the user profile.

Sources: [packages/skins/skin-center/src/client/SkinCenter.tsx:1-200](), [packages/skins/skin-center/src/client/runtime/skin-controller.ts:1-140]()

---

## Semantic Attributes (Semantic Attrs)

Semantic attributes are standardized HTML data attributes used to expose skin and UI states in the DOM for CSS and JS:

- Used heavily in skins to select elements by meaning rather than class hash.
- Examples: data attributes like `data-dsh-skin-active`, `data-dsh-attr`.
- Declared and documented in `contracts/semantic-attrs-v1.md`.
- Used in CSS Modules and adapted at runtime by `semantic-adapter.ts`.

This contract enables resilient styling and interaction across multiple skins and versions.

Sources: [packages/skins/skin-center/contracts/semantic-attrs-v1.md](), [packages/skins/skin-center/src/client/runtime/semantic-adapter.ts:1-130]()

---

## Wallpaper Engine PKG/TEX

Wallpaper Engine (WE) integration assets in the skin system:

- `.pkg` files contain packaged wallpaper assets.
- `.tex` files are texture data extracted from `.pkg`.
- The skin-center plugin detects, extracts, and mounts these assets for use.
- Implemented in `pkg-extract.ts` which parses and processes WE package files.
- WE assets are used for dynamic animated or live wallpapers.

Sources: [packages/skins/skin-center/src/pkg-extract.ts:1-100](), [packages/skins/skin-center/tests/pkg-extract.spec.ts:1-50]()

---

## Pairing Token

A security token used in the Remote Web UI plugin to pair client devices:

- Single-use, time-limited tokens generated on the host.
- Used once scanned or entered to authorize pairing a phone or PC browser.
- Stored, revoked, and managed by `PairingService` in the host plugin.
- The client uses the token to get access to the gated `/remote` channel.
- Tokens expire, and reissuing invalidates old ones.

Sources: [packages/dsh-remote-web-ui/src/routes.ts:30-70](), [packages/dsh-remote-web-ui/src/services/pairing.ts:1-100]()

---

## Device Session

A record of a paired remote device session managing connection state:

- Created on device pairing.
- Stores device metadata: inferred from User-Agent, last active, status.
- Devices can be authorized or revoked individually.
- Used by the `/remote` channel gate logic on the host.
- Managed by `DeviceSessionStore` and related stores.

Sources: [packages/dsh-remote-web-ui/src/store/deviceSessions.ts:1-80](), [packages/dsh-remote-web-ui/src/routes.ts:80-120]()

---

## Gated `/remote` Channel

A guarded HTTP channel under `/remote` path exposing Web GUI remote access:

- Only accessible by authorized paired devices.
- The gate intercepts requests, validates pairing tokens and device sessions.
- Denies unauthenticated access to workspace data.
- The channel proxies or controls workspace state in real-time.
- Implemented mostly in host route handlers in `packages/dsh-remote-web-ui/src/routes.ts`.

Sources: [packages/dsh-remote-web-ui/src/routes.ts:150-250](), [packages/dsh-remote-web-ui/src/server/gate.ts:1-90]()

---

## Stable-Origin Relay

A relay mechanism enabling stable hostname fronting for remote access tunnels:

- Implemented as part of the Remote Web UI plugin and the Workshop server.
- Uses a fixed subdomain like `<id>.dsh-market.com` to relay dynamic tunnels.
- The client continues pairing and connecting via this stable origin.
- Built with Cloudflare Workers and D1 registry.
- Tunnel tokens and relay entries are synced at runtime.
  
Sources: [README.md:70-90](), [packages/dsh-remote-web-ui/src/relay.ts:1-80](), [market/worker/relay.ts:1-150]()

---

## Treat Ledger (小鱼干)

The "Treat Ledger" is a gameplay economy subledger implemented in the Desktop Pet plugin:

- Tracks accumulated "treats" (小鱼干) awarded to the pet.
- Managed by the pet host service, used for gameplay verbs and HUD display.
- Persistent ledger stored in pet plugin state; supports reward and spending events.
- Supports affinity increments and affects pet reactions.

Sources: [packages/dsh-desktop-pet/src/core/ledger.ts:1-90](), [packages/dsh-desktop-pet/src/client/PetHUD.tsx:50-120]()

---

## Affinity

Affinity represents a virtual intimacy or bond metric between the user and pet in the pet plugin:

- Modified by gameplay events, treat giving, and interaction.
- Influences pet mood, animations, and voice packs.
- Stored and persisted in the pet plugin state.
- Managed by `AffinityLedger` and tied to HUD display and animation cycles.

Sources: [packages/dsh-desktop-pet/src/core/affinity.ts:1-80](), [packages/dsh-desktop-pet/src/client/renderers/live2d.ts:120-160]()

---

## Continuation Card / FREEZE

A continuation card is a specialized UI card in the task board or chat plugins representing a suspended context:

- "FREEZE" denotes a frozen or snapshot state where execution halts awaiting resumption.
- Task Board represents such cards in its task list, storing preserved state.
- Used to enable session reuse, continuation, and safe interruption.
- The Task Controller recognizes cards with FREEZE flags and resumes when triggered.

Sources: [packages/dsh-task-board/src/core/controller.ts:200-250](), [packages/dsh-task-board/src/client/board/TaskCard.tsx:50-110]()

---

## Handover Bundle

A handover bundle is a payload that transfers agent or task state between executions or sessions:

- Usually a compact, serialized context snapshot.
- Passed handoff from one task or agent to another.
- Managed by the agent preset infrastructure and task board.
- Supports live migration of running workflows.

Sources: [packages/dsh-agent-presets/src/handover.ts:1-80](), [packages/dsh-task-board/src/core/op/handover.ts:1-50]()

---

## Task Ledger

A persistent ledger storing task boards' task definitions and statuses:

- Holds task metadata, execution history, tags, and partition info.
- Maintained by `BoardController` and `TaskStore` in the task board plugin.
- Supports query, filter, and update through React client UI and host service.
- Enables scheduled cron executions and full reconciliation.

Sources: [packages/dsh-task-board/src/core/controller.ts:1-130](), [packages/dsh-task-board/src/client/board/TaskDetail.tsx:1-70]()

---

## PTC Mode (Presumably "Play to Code")

PTC mode is a special run_code mode enabled in the LiangShen Agent preset plugin:

- It composes minimal prompts and launches code execution flows.
- Integrates tool catalogs and evaluation benchmarks.
- Supports agent-side debugging and tuned prompt composition.
  
Sources: [packages/dsh-agent-presets/src/ptc.ts:1-90](), [packages/dsh-liangshen-agent/README.md:10-70]()

---

## Turnstile Relay

Turnstile relay is a CAPTCHA verification relay gateway used in the Workshop plugin for gating anonymous/like submissions:

- Integrates Cloudflare Turnstile tokens.
- Provides a relay service validating tokens before passing requests.
- Used by API endpoints in `dsh-market`.
- Supports UI relays in the MarketCard and install gateway.

Sources: [packages/dsh-market/src/worker/turnstile.ts:1-80](), [packages/dsh-market/src/client/MarketCard.tsx:50-100]()

---

## Try-On Shell

The try-on shell is a standalone web shell environment used for skin and asset previews:

- Hosted in `market/shell/` and copied during market build to `dist/tryon/`.
- Loads assets and runs skins without full application state.
- Used for repercussion-free previewing of skins and pets.
- The Skin Center runtime dispatches try-on vs active modes.

Sources: [market/shell/](), [scripts/market-build:30-90](), [packages/skins/skin-center/src/client/preview-coordinator.ts:1-60]()

---

## Settings Scope / CardForm

Settings scope defines a configuration namespace within DSH settings and the corresponding card forms:

- Settings cards are defined per-plugin with `CardForm` React components.
- Scoped keys in `settings.section`, e.g. `dsh-workshop.panel`.
- CardForm supports staged mutations and validation flows.
- Settings are persisted into JSON config and read by runtime code.

Sources: [shared/settings-form.ts:1-120](), [packages/dsh-market/src/client/MarketCard.tsx:35-140](), [packages/dsh-market/src/client/CardForm.tsx:1-60]()

---

## Doctor Capsule

Part of the Doctor plugin responsible for diagnosis and recovery:

- Each capsule is an isolated recovery agent monitoring a subdomain.
- Capsules implement inventory, snapshot, transaction, and recovery logic.
- The plugin supervisor orchestrates capsules and CLI commands.
- Capsules encapsulate fault detection, journaling, and retries.

Sources: [packages/dsh-doctor/src/capsule.ts:1-90](), [packages/dsh-doctor/src/supervisor.ts:1-80]()

---

## Plugin Family

A named set of related plugins and skins treated as one logical bundle:

- Examples include the `dsh-web` aggregate family.
- Managed with Cordis patch rows and profiles.
- Allows atomic install, update, and rollback via the Plugin Manager.
- Family rows integrate client and host halves.

Sources: [packages/dsh-web-all/package.json:5-15](), [packages/dsh-web-all/shell.ts:1-80]()

---

## Profile (DSH Profile)

A profile is a named environment in DSH that defines:

- The Cordis patch and mounted plugins.
- Settings, secrets, session storage paths.
- The runtime composition of host and client modules.
- Profiles are used to run isolated DSH Web/GUIs or the Desktop client.
- Each profile uses a `cordis.patch.yml` and optionally custom overlays.
- Profiles persist user state separately under `~/.dsh`.

Sources: [README.md:44-81](), [packages/dsh-web-all/cordis.patch.yml:1-40]()

---

# System-to-Code Diagram 1: Natural Language Terms to Primary Code Entities

```mermaid
graph TD
  DSH["DSH (DeepSeek Harness)"] --> profile["Profile (.dsh profiles)"]
  profile --> patch["cordis.patch.yml (Cordis Patch)"]
  patch --> familyRow["Family Row (shell.ts / rows.ts)"]
  familyRow --> faultIsolationShell["Fault-Isolation Shell"]
  skinActive["Skin Active State"] --> skinController["SkinCenter / skin-controller.ts"]
  semanticAttrs["Semantic Attributes"] --> semanticAdapter["semantic-adapter.ts"]
  wallpaperEngine["Wallpaper Engine PKG/TEX"] --> pkgExtract["pkg-extract.ts"]
  remoteWebUI["Remote Web UI"] --> pairingToken["Pairing Token (PairingService)"]
  remoteWebUI --> deviceSession["Device Session (DeviceSessionStore)"]
  remoteWebUI --> gatedRemoteChannel["Gated /remote Channel (routes.ts)"]
  relay["Stable-Origin Relay"] --> relayCode["relay.ts / market worker"]
  treatLedger["Treat Ledger (小鱼干)"] --> petLedger["pet core ledger.ts"]
  affinity["Affinity"] --> petAffinity["pet core affinity.ts"]
  continuationCard["Continuation Card / FREEZE"] --> taskCards["task-board controller & UI"]
  handoverBundle["Handover Bundle"] --> agentPresets["agent-presets handover.ts"]
  taskLedger["Task Ledger"] --> taskController["Task Board Controller"]
  ptcMode["PTC Mode"] --> liangShen["liangshen agent ptc.ts"]
  turnstileRelay["Turnstile Relay"] --> dshMarket["market/worker turnstile.ts"]
  tryOnShell["Try-On Shell"] --> marketShell["market/shell / tryon dist"]
  settingsScope["Settings Scope / CardForm"] --> settingsForm["shared/settings-form.ts"]
  doctorCapsule["Doctor Capsule"] --> doctorCapsules["doctor capsule.ts"]
  pluginFamily["Plugin Family"] --> aggregateAll["dsh-web-all aggregate package"]
  profile --> aggregateAll
```

Sources: [README.md:1-132](), [packages/dsh-web-all/shell.ts:1-80](), [packages/skins/skin-center/src/client/SkinCenter.tsx:1-200](), [packages/skins/skin-center/src/client/runtime/semantic-adapter.ts:1-130](), [packages/skins/skin-center/src/pkg-extract.ts:1-100](), [packages/dsh-remote-web-ui/src/routes.ts:30-250](), [packages/dsh-remote-web-ui/src/relay.ts:1-80](), [packages/dsh-desktop-pet/src/core/ledger.ts:1-90](), [packages/dsh-desktop-pet/src/core/affinity.ts:1-80](), [packages/dsh-task-board/src/core/controller.ts:1-250](), [packages/dsh-agent-presets/src/handover.ts:1-80](), [packages/dsh-agent-presets/src/ptc.ts:1-90](), [packages/dsh-market/src/worker/turnstile.ts:1-80](), [market/shell/](), [shared/settings-form.ts:1-120](), [packages/dsh-doctor/src/capsule.ts:1-90](), [packages/dsh-web-all/package.json:1-20]()

---

# System-to-Code Diagram 2: Device Pairing & Remote Access Flow

```mermaid
sequenceDiagram
  participant PhoneClient as Phone Client (Browser)
  participant RemotePlugin as Remote Web UI Plugin
  participant Host as DSH Host (Server)
  participant Tunnel as Cloudflare Tunnel / Relay

  Note over RemotePlugin, Host: Host Side
  RemotePlugin->>Host: Generate Pairing Token
  Host-->>RemotePlugin: Token + QR Code Link
  RemotePlugin->>PhoneClient: Display QR Code and Link

  Note over PhoneClient: Phone scans QR code
  PhoneClient->>Host: Use Token to authenticate via /api/pair
  Host-->>PhoneClient: Returns Auth and Session Info
  PhoneClient-->>PhoneClient: Inject Mobile Adaptation Layer, Render Official GUI

  PhoneClient->>Host: Exchange messages via gated /remote channel
  Host->>DeviceSession: Validate Session

  Host->>Tunnel: Register and manage stable-origin relay tunnel
  Tunnel-->>PhoneClient: Forward requests for remote access

  RemotePlugin->>Host: Manage Device Sessions, Tokens, Settings
  RemotePlugin-->>PhoneClient: Update UI status, paired devices list

```

Sources: [packages/dsh-remote-web-ui/README.md:1-80](), [packages/dsh-remote-web-ui/src/routes.ts:20-250](), [packages/dsh-remote-web-ui/src/services/pairing.ts:1-100](), [packages/dsh-remote-web-ui/src/store/deviceSessions.ts:1-80](), [README.md:110-140](), [packages/dsh-remote-web-ui/src/relay.ts:1-80]()

---

# Term Summary Table (Key Term => Primary File Location)

| Term                  | Primary Location                              | Description Focus                                   |
|-----------------------|-----------------------------------------------|----------------------------------------------------|
| DSH                   | `README.md:1-132`                             | Base harness and GUI platform                       |
| Cordis patch          | `packages/dsh-web-all/cordis.patch.yml`       | Plugin mounting and patch manifest                  |
| Aggregate package      | `packages/dsh-web-all/package.json`            | All-in-one plugin bundle                            |
| Family row             | `packages/dsh-web-all/shell.ts`                | Fault-isolation plugin group                        |
| Fault isolation shell  | `packages/dsh-web-all/shell.ts`                | Plugin failure isolation                            |
| Skin active state      | `packages/skins/skin-center/src/client/SkinCenter.tsx` | Skin runtime control                                |
| Semantic attrs         | `packages/skins/skin-center/contracts/semantic-attrs-v1.md` | DOM semantics contract                             |
| Wallpaper Engine PKG/TEX | `packages/skins/skin-center/src/pkg-extract.ts`   | Wallpaper Engine asset extraction                   |
| Pairing token          | `packages/dsh-remote-web-ui/src/services/pairing.ts` | Remote access pairing                              |
| Device session         | `packages/dsh-remote-web-ui/src/store/deviceSessions.ts` | Remote device sessions                             |
| Gated `/remote` channel| `packages/dsh-remote-web-ui/src/routes.ts`    | Access-gated remote channel                         |
| Stable-origin relay    | `packages/dsh-remote-web-ui/src/relay.ts`     | Relay mechanism for stable hostname                  |
| Treat Ledger (小鱼干)  | `packages/dsh-desktop-pet/src/core/ledger.ts` | Pet gameplay economy                               |
| Affinity               | `packages/dsh-desktop-pet/src/core/affinity.ts`| Pet-user relationship metric                       |
| Continuation card/FREEZE | `packages/dsh-task-board/src/core/controller.ts` | Task board continuation cards                     |
| Handover bundle        | `packages/dsh-agent-presets/src/handover.ts`   | Task / agent state handover                         |
| Task ledger            | `packages/dsh-task-board/src/core/controller.ts`| Task data store                                    |
| PTC mode               | `packages/dsh-agent-presets/src/ptc.ts`        | Code-run mode in Agent preset                       |
| Turnstile relay        | `packages/dsh-market/src/worker/turnstile.ts` | CAPTCHA token gate relay                            |
| Try-on shell           | `market/shell/`                                | Skin and pet preview shell                          |
| Settings scope/CardForm| `shared/settings-form.ts`                       | Scoped settings cards/forms                         |
| Doctor capsule         | `packages/dsh-doctor/src/capsule.ts`           | Diagnostic capsules                                 |
| Plugin family          | `packages/dsh-web-all/package.json`             | Aggregate plugin bundle                             |
| Profile                | `packages/dsh-web-all/cordis.patch.yml`         | DSH runtime environment profile                     |

---

This glossary aims to help developers navigate the complex multi-plugin, multi-package monorepo by identifying and linking key technical terms with the source code.

---

End of "Glossary" documentation for `dsh-web`.