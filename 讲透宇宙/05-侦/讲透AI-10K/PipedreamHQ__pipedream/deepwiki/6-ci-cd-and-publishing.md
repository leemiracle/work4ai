<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 6 CI/CD and Publishing · fetched 2026-11-19 -->

# CI/CD & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
- [scripts/generate-package-report.js](scripts/generate-package-report.js)

</details>



This document describes the automated CI/CD pipeline that validates pull requests and publishes components and packages to production registries. The system ensures code quality through automated checks and manages the publication of both components (to the Pipedream Registry) and npm packages (to the npm Registry).

For information about the structure of components themselves, see [Component System](#3). For details about development environment setup, see [Development Environment](#6).

## Overview

The CI/CD system orchestrates three main workflows:

1. **Pull Request Validation** - Runs automated checks on every PR to master
2. **Component Publishing** - Publishes components to Pipedream Registry on merge
3. **Package Publishing** - Publishes npm packages to npm Registry on merge

All workflows are defined in `.github/workflows/` and execute on GitHub Actions infrastructure. The system handles both JavaScript and TypeScript components, with separate compilation and publishing logic for each.

**Sources:** [.github/workflows/pull-request-checks.yaml:1-107](), [.github/workflows/publish-components.yaml:1-255](), [.github/workflows/publish-packages.yaml:1-58]()

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Developer Actions"
        DevCommit["Developer commits to PR"]
        DevMerge["PR merged to master"]
    end
    
    subgraph "Pull Request Validation"
        PRTrigger["on: pull_request<br/>branches: master"]
        SpellcheckJob["spellcheck job<br/>rojopolis/spellcheck-github-actions"]
        LintJob["lint job<br/>pnpm exec eslint"]
        ComponentsJob["check_version job<br/>.github/actions/git-diff-on-components"]
        VerifyTSJob["verify-typescript-components job<br/>pnpm run build"]
    end
    
    subgraph "Publishing Workflows"
        PushTrigger["on: push<br/>branches: master"]
        
        JSPublish["publish-components job<br/>Filter *.js files<br/>pd publish"]
        TSPublish["publish-typescript-components job<br/>Compile .ts to .mjs<br/>pd publish"]
        NPMPublish["pnpm publish job<br/>pnpm publish -r"]
        MarketplaceJob["Marketplace content job<br/>updateMarketplaceReadme.mts"]
    end
    
    subgraph "Target Registries"
        PipedreamRegistry["Pipedream Registry<br/>GraphQL API: setComponentRegistry"]
        NPMRegistry["npm Registry<br/>registry.npmjs.org"]
    end
    
    DevCommit --> PRTrigger
    PRTrigger --> SpellcheckJob
    PRTrigger --> LintJob
    PRTrigger --> ComponentsJob
    PRTrigger --> VerifyTSJob
    
    DevMerge --> PushTrigger
    PushTrigger --> JSPublish
    PushTrigger --> TSPublish
    PushTrigger --> NPMPublish
    PushTrigger --> MarketplaceJob
    
    JSPublish --> PipedreamRegistry
    TSPublish --> PipedreamRegistry
    NPMPublish --> NPMRegistry
```

**Sources:** [.github/workflows/pull-request-checks.yaml:8-12](), [.github/workflows/publish-components.yaml:1-7](), [.github/workflows/publish-packages.yaml:1-13]()

## Pull Request Validation Workflow

The `pull-request-checks.yaml` workflow runs three parallel jobs on every pull request to master:

### Spellcheck Job

```mermaid
graph LR
    GetFiles["Ana06/get-changed-files@v2.3.0<br/>Get .md and .mdx files"]
    Filter["Filter for .md or .mdx extensions"]
    Spellcheck["rojopolis/spellcheck-github-actions@0.42.0<br/>Check against .wordlist.txt"]
    
    GetFiles --> Filter
    Filter --> Spellcheck
```

The spellcheck job uses PySpelling with a custom wordlist containing technical terms.

**Sources:** [.github/workflows/pull-request-checks.yaml:14-44]()

### Lint Job

The lint job performs multiple validation steps:

| Step | Tool | Purpose |
|------|------|---------|
| ESLint | `pnpm exec eslint` | Validates code style and component structure |
| TypeScript Build | `pnpm build` | Compiles TypeScript components to verify syntax |
| Component Keys | `scripts/findBadKeys.js` | Validates component key format |
| App Prop Check | `scripts/checkComponentAppProp.js` | Ensures components reference correct app |
| Duplicate Keys | `scripts/findDuplicateKeys.js` | Detects duplicate component keys |

**Key Implementation Details:**

```mermaid
graph TB
    Checkout["actions/checkout@v4.1.7<br/>fetch-depth: 0<br/>(Full git history)"]
    SetupPNPM["pnpm/action-setup@v4.0.0<br/>version: 9.14.2"]
    InstallDeps["pnpm install -r"]
    GetChanged["Ana06/get-changed-files@v2.3.0<br/>format: space-delimited"]
    ESLint["pnpm exec eslint $changed_files"]
    TSBuild["pnpm build"]
    ComponentChecks["Node scripts:<br/>findBadKeys.js<br/>checkComponentAppProp.js<br/>findDuplicateKeys.js"]
    
    Checkout --> SetupPNPM
    SetupPNPM --> InstallDeps
    InstallDeps --> GetChanged
    GetChanged --> ESLint
    ESLint --> TSBuild
    TSBuild --> ComponentChecks
```

**Note:** `fetch-depth: 0` is critical for version checking, as it ensures the full git history is available for diffing.

**Sources:** [.github/workflows/pull-request-checks.yaml:45-107]()

## Component-Specific PR Checks

The `components-pr.yaml` workflow runs when changes are made to the `components/` directory:

```mermaid
graph TB
    subgraph "check_version Job"
        CheckoutFull["actions/checkout@v4.1.7<br/>fetch-depth: 0"]
        GetChangedFiles["Ana06/get-changed-files@v2.3.0<br/>format: json"]
        VersionCheck[".github/actions/git-diff-on-components<br/>Validates version increments"]
    end
    
    subgraph "verify-typescript-components Job"
        SetupNode["Setup Node + pnpm"]
        CompileTS["pnpm run build > files.txt"]
        VerifyOutputFiles["Check .ts files have .mjs output"]
    end
    
    subgraph "publish-typescript-components-dry-run Job"
        DryRunCompile["pnpm run build"]
        ShowPublishList["Echo files to be published"]
    end
    
    CheckoutFull --> GetChangedFiles
    GetChangedFiles --> VersionCheck
    
    SetupNode --> CompileTS
    CompileTS --> VerifyOutputFiles
    
    DryRunCompile --> ShowPublishList
```

**Sources:** [.github/workflows/components-pr.yaml:1-201]()

## Publishing Pipeline

### JavaScript Component Publishing

The `publish-components.yaml` workflow handles JavaScript component publication:

```mermaid
graph TB
    Trigger["Push to master<br/>paths: components/**"]
    Setup["Setup:<br/>- pnpm install -r<br/>- pnpm run build<br/>- Install pd CLI"]
    GetChanged["Ana06/get-changed-files@v2.3.0"]
    Filter["Filter files matching:<br/>- components/*.*js<br/>- NOT *.app.*js<br/>- NOT */common*.*js<br/>- NOT */common/*"]
    
    subgraph "For Each Component"
        GetPrevVersion["curl to PD_URL/$KEY<br/>Extract previous version"]
        Publish["./pd publish $file --json"]
        UpdateRegistry["GraphQL mutation:<br/>setComponentRegistry<br/>(key, gitPath, registry=true)"]
    end
    
    Trigger --> Setup
    Setup --> GetChanged
    GetChanged --> Filter
    Filter --> GetPrevVersion
    GetPrevVersion --> Publish
    Publish --> UpdateRegistry
```

**Key Logic** (from lines 69-96):

1. Files are filtered to include only publishable components (not app files, not common files)
2. Previous version is fetched from `https://api.pipedream.com/v1/components/registry/$KEY`
3. `pd publish` uploads the component
4. GraphQL mutation registers the component with its git path

**Sources:** [.github/workflows/publish-components.yaml:54-111]()

### TypeScript Component Publishing

TypeScript components follow a different path:

```mermaid
graph TB
    CompileStep["pnpm run build > files.txt<br/>TypeScript → .mjs compilation"]
    FilterChanged["Get changed .ts files<br/>Exclude *.app.ts, */common*"]
    
    subgraph "File Matching Logic"
        SourceFile["Source: components/app/actions/file.ts"]
        OutputFile["Compiled: components/app/dist/actions/file.mjs"]
        SedTransform["sed transformation:<br/>s/\/dist\///  s/.mjs/\.ts/"]
    end
    
    SourceFile --> SedTransform
    SedTransform --> OutputFile
    
    CompileStep --> FilterChanged
    FilterChanged --> SourceFile
    OutputFile --> PublishMJS["./pd publish $mjs_file"]
    PublishMJS --> GraphQL["setComponentRegistry mutation"]
```

**File Path Transformation Logic** (lines 192-206):

The workflow maps TypeScript source files to their compiled output:
- Input: `components/app/sources/new-event.ts`
- Transform pattern: Replace `/dist/` and `.mjs` with source equivalents
- Output: `components/app/dist/sources/new-event.mjs`

**Sources:** [.github/workflows/publish-components.yaml:116-254]()

### NPM Package Publishing

The `publish-packages.yaml` workflow publishes packages to npm:

```mermaid
graph LR
    Trigger["Push to master<br/>OR Pull Request"]
    Build["pnpm install -r<br/>pnpm run build"]
    DryRun["PR: pnpm publish -r --dry-run"]
    Publish["Master: pnpm publish -r --no-git-checks"]
    
    Trigger --> Build
    Build --> DryRun
    Build --> Publish
```

**Key Details:**

- Uses `pnpm publish -r` for recursive monorepo publishing
- Requires `NPM_TOKEN` secret
- Pull requests run `--dry-run` to validate without publishing
- Master branch publishes to `registry.npmjs.org`

**Sources:** [.github/workflows/publish-packages.yaml:15-58]()

### Marketplace Content Publishing

The `publish-marketplace-content.yaml` workflow updates component README files:

**Sources:** [.github/workflows/publish-marketplace-content.yaml:1-51]()

## Version Management System

The version management system ensures that modified components have their versions incremented. This is handled by a custom GitHub Action.

### git-diff-on-components Action

```mermaid
graph TB
    Input["Inputs:<br/>- base_commit (PR base SHA)<br/>- head_commit (PR head SHA)<br/>- all_files (JSON array)"]
    
    subgraph "Main Processing Flow"
        FilterFiles["getFilteredFilePaths()<br/>Filter for components/*/sources|actions/*.*js"]
        ProcessDirect["processFiles()<br/>Check direct changes for version diffs"]
        
        subgraph "Dependency Analysis"
            FilterOther["Get common/*.js and other files"]
            BuildDepTree["dependencyTree.toList()<br/>Build dependency graph"]
            GetAffected["getComponentsThatNeedToBeModified()<br/>Find affected components"]
        end
        
        CheckVersions["checkVersionModification()<br/>Verify version increments"]
    end
    
    subgraph "Output"
        GenerateSedCommands["Generate sed commands<br/>for version fixes"]
        FailJob["core.setFailed()<br/>Exit with error"]
    end
    
    Input --> FilterFiles
    FilterFiles --> ProcessDirect
    FilterFiles --> FilterOther
    FilterOther --> BuildDepTree
    BuildDepTree --> GetAffected
    GetAffected --> CheckVersions
    CheckVersions --> GenerateSedCommands
    GenerateSedCommands --> FailJob
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:329-393](), [.github/actions/git-diff-on-components/action.yml:1-15]()

### Version Detection Logic

The action uses several key functions to detect version changes:

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `includesVersion()` | Detects version strings | Regex: `/version: "\d+\.\d+\.\d+"/g` or `/"version": "\d+\.\d+\.\d+"/g` |
| `getVersion()` | Extracts version number | Captures `(\d+\.){2}\d+` pattern |
| `increaseVersion()` | Increments patch version | Splits on `.`, increments `versions[2]`, rejoins |
| `execGitDiffContents()` | Gets git diff for file | `git diff --unified=0 $base...$head $file` |

**Version Check Process:**

```mermaid
graph TB
    DirectChange["File directly modified<br/>(in sources/ or actions/)"]
    GetDiff["execGitDiffContents()<br/>Get unified diff"]
    CheckVersion["includesVersion()<br/>Check if diff contains version change"]
    
    CommonChange["Common file modified<br/>(common/*.js)"]
    BuildGraph["dependencyTree.toList()<br/>Find all dependents"]
    CheckDependents["For each dependent:<br/>Check if version incremented"]
    
    DirectChange --> GetDiff
    GetDiff --> CheckVersion
    
    CommonChange --> BuildGraph
    BuildGraph --> CheckDependents
    CheckDependents --> CheckVersion
    
    CheckVersion -->|"No version change"| Error["Add to errors list"]
    CheckVersion -->|"Version changed"| Pass["Continue"]
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:94-160]()

### Dependency Tree Analysis

The action uses the `dependency-tree` npm package to analyze component dependencies:

```javascript
// Key logic from index.js:228-234
const dependencies = dependencyTree.toList({
  directory,
  filename,
  filter: path => path.indexOf("node_modules") === -1
})
.filter(path => path.indexOf(filename) === -1);
```

**Dependency Resolution Flow:**

```mermaid
graph LR
    Component["Component File"]
    DependencyTree["dependency-tree package"]
    FilterNodeModules["Filter out node_modules"]
    FilterSelf["Filter out self-reference"]
    Dependencies["List of dependency paths"]
    
    Component --> DependencyTree
    DependencyTree --> FilterNodeModules
    FilterNodeModules --> FilterSelf
    FilterSelf --> Dependencies
```

When a common file (e.g., `components/slack/common/utils.mjs`) is modified:

1. The action scans all components to build a dependency graph
2. For each component that imports the modified file, it checks if the component's version was incremented
3. If not, it generates a `sed` command to fix the version

**Sources:** [.github/actions/git-diff-on-components/src/index.js:210-241]()

### Error Reporting and Remediation

When version checks fail, the action provides actionable error messages:

```mermaid
graph TB
    Errors["Version errors detected"]
    GenerateLinuxCmd["Generate Linux sed command:<br/>sed -i 0,/$oldVersion/{s/$oldVersion/$newVersion/} $file"]
    GenerateMacCmd["Generate macOS sed command:<br/>sed -i '' 's/$oldVersion/$newVersion/' $file"]
    Output["Console output with commands<br/>for Linux and macOS"]
    Fail["core.setFailed()<br/>Exit code 1"]
    
    Errors --> GenerateLinuxCmd
    Errors --> GenerateMacCmd
    GenerateLinuxCmd --> Output
    GenerateMacCmd --> Output
    Output --> Fail
```

**Example output** (lines 370-375):

```
# Linux
sed -i 0,/0.0.1/{s/0.0.1/0.0.2/} components/slack/actions/send-message.mjs

# MacOS
sed -i '' 's/0.0.1/0.0.2/' components/slack/actions/send-message.mjs
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:350-376]()

## Build System Integration

The CI/CD system integrates with the monorepo build configuration:

**Build Command** (`package.json:32`):
```json
"build": "npx tsc --build | node scripts/tsPostBuild.mjs"
```

This command:
1. Runs TypeScript compiler across all project references in `tsconfig.json`
2. Post-processes the output with `tsPostBuild.mjs`
3. Produces `.mjs` files in `dist/` directories for each component

**TypeScript Project References:**

The repository uses TypeScript project references to enable incremental builds. Each component with TypeScript files is referenced in the root `tsconfig.json`, allowing the build system to:
- Compile only changed components
- Maintain type information across component boundaries
- Support parallel compilation

**Sources:** [package.json:30-32](), [.github/workflows/pull-request-checks.yaml:99-100]()

## Secrets and Configuration

The workflows require several secrets to be configured in GitHub:

| Secret | Used By | Purpose |
|--------|---------|---------|
| `PD_API_KEY` | Component publishing | Authenticates with Pipedream API |
| `PD_ORG_ID` | Component publishing | Identifies organization in registry |
| `NPM_TOKEN` | Package publishing | Authenticates with npm Registry |
| `ENDPOINT` | Component publishing | Webhook endpoint for notifications |

The `pd` CLI is configured at runtime:

```bash
# From publish-components.yaml:43-48
mkdir -p $HOME/.config/pipedream
echo "api_key = $PD_API_KEY" > $HOME/.config/pipedream/config
echo "org_id = $PD_ORG_ID" >> $HOME/.config/pipedream/config
```

**Sources:** [.github/workflows/publish-components.yaml:39-48](), [.github/workflows/publish-packages.yaml:51]()

## GraphQL Registry Integration

Components are registered in Pipedream's registry via GraphQL:

```graphql
mutation setComponentRegistry(
  $key: String!,
  $registry: Boolean!,
  $gitPath: String,
  $orgId: String
) {
  setComponentRegistry(
    key: $key,
    registry: $registry,
    gitPath: $gitPath,
    orgId: $orgId
  ) {
    savedComponent {
      id
      key
      gitPath
    }
  }
}
```

**Variables:**
- `key`: Component key (e.g., `"slack-send-message"`)
- `registry`: Always `true` to mark as public
- `gitPath`: Source file path in repo (e.g., `"components/slack/actions/send-message.mjs"`)
- `orgId`: Organization ID from `PD_ORG_ID` secret

**Sources:** [.github/workflows/publish-components.yaml:87](), [.github/workflows/publish-components.yaml:225]()

---

