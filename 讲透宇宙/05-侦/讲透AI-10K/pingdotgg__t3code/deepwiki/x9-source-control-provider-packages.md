<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Source Control Provider Packages · fetched 2026-11-19 -->

# Source Control Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/preview/Passkeys.test.ts](apps/desktop/src/preview/Passkeys.test.ts)
- [apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts](apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.ts)
- [apps/server/src/pullRequest/PullRequestService.test.ts](apps/server/src/pullRequest/PullRequestService.test.ts)
- [apps/server/src/pullRequest/PullRequestService.ts](apps/server/src/pullRequest/PullRequestService.ts)
- [packages/client-runtime/src/state/pullRequestRouting.ts](packages/client-runtime/src/state/pullRequestRouting.ts)
- [packages/client-runtime/src/state/pullRequests.test.ts](packages/client-runtime/src/state/pullRequests.test.ts)
- [packages/client-runtime/src/state/pullRequests.ts](packages/client-runtime/src/state/pullRequests.ts)
- [packages/contracts/src/pullRequest.ts](packages/contracts/src/pullRequest.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts)
- [packages/source-control-core/src/server/PullRequestProvider.ts](packages/source-control-core/src/server/PullRequestProvider.ts)
- [packages/source-control-core/src/server/pullRequestChecks.test.ts](packages/source-control-core/src/server/pullRequestChecks.test.ts)
- [packages/source-control-core/src/server/pullRequestChecks.ts](packages/source-control-core/src/server/pullRequestChecks.ts)
- [packages/source-control-forgejo/src/server/ForgejoCli.ts](packages/source-control-forgejo/src/server/ForgejoCli.ts)
- [packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.test.ts](packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.test.ts)
- [packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts](packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts)
- [packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts](packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts)
- [packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.ts](packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequestJson.test.ts](packages/source-control-forgejo/src/server/forgejoPullRequestJson.test.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts](packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts)
- [packages/source-control-forgejo/src/server/forgejoPullRequests.ts](packages/source-control-forgejo/src/server/forgejoPullRequests.ts)
- [packages/source-control-forgejo/src/server/forgejoRequiredChecks.ts](packages/source-control-forgejo/src/server/forgejoRequiredChecks.ts)
- [packages/source-control-gitcafe/src/server/GitCafeApi.ts](packages/source-control-gitcafe/src/server/GitCafeApi.ts)
- [packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts](packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts)
- [packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts](packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts)
- [packages/source-control-gitcafe/src/server/gitCafePullRequestJson.test.ts](packages/source-control-gitcafe/src/server/gitCafePullRequestJson.test.ts)
- [packages/source-control-gitcafe/src/server/gitCafePullRequestJson.ts](packages/source-control-gitcafe/src/server/gitCafePullRequestJson.ts)
- [packages/source-control-github/src/server/GitHubPullRequestApi.test.ts](packages/source-control-github/src/server/GitHubPullRequestApi.test.ts)
- [packages/source-control-github/src/server/GitHubPullRequestApi.ts](packages/source-control-github/src/server/GitHubPullRequestApi.ts)
- [packages/source-control-github/src/server/GitHubPullRequestProvider.test.ts](packages/source-control-github/src/server/GitHubPullRequestProvider.test.ts)
- [packages/source-control-github/src/server/GitHubPullRequestProvider.ts](packages/source-control-github/src/server/GitHubPullRequestProvider.ts)
- [packages/source-control-github/src/server/gitHubPullRequestJson.test.ts](packages/source-control-github/src/server/gitHubPullRequestJson.test.ts)
- [packages/source-control-github/src/server/gitHubPullRequestJson.ts](packages/source-control-github/src/server/gitHubPullRequestJson.ts)
- [packages/source-control-github/src/server/pullRequestReads.graphql](packages/source-control-github/src/server/pullRequestReads.graphql)
- [packages/source-control-github/src/server/pullRequestReads.graphql.ts](packages/source-control-github/src/server/pullRequestReads.graphql.ts)
- [packages/source-control-github/src/server/pullRequestReviews.graphql](packages/source-control-github/src/server/pullRequestReviews.graphql)
- [packages/source-control-github/src/server/pullRequestReviews.graphql.ts](packages/source-control-github/src/server/pullRequestReviews.graphql.ts)
- [packages/source-control-gitlab/src/server/GitLabCli.test.ts](packages/source-control-gitlab/src/server/GitLabCli.test.ts)
- [packages/source-control-gitlab/src/server/GitLabCli.ts](packages/source-control-gitlab/src/server/GitLabCli.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestCli.legacy.test.ts](packages/source-control-gitlab/src/server/GitLabPullRequestCli.legacy.test.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestCli.test.ts](packages/source-control-gitlab/src/server/GitLabPullRequestCli.test.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestCli.ts](packages/source-control-gitlab/src/server/GitLabPullRequestCli.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestProvider.test.ts](packages/source-control-gitlab/src/server/GitLabPullRequestProvider.test.ts)
- [packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts](packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts)
- [packages/source-control-gitlab/src/server/GitLabSourceControlProvider.test.ts](packages/source-control-gitlab/src/server/GitLabSourceControlProvider.test.ts)
- [packages/source-control-gitlab/src/server/GitLabSourceControlProvider.ts](packages/source-control-gitlab/src/server/GitLabSourceControlProvider.ts)
- [packages/source-control-gitlab/src/server/gitLabChangeRequestTemplate.ts](packages/source-control-gitlab/src/server/gitLabChangeRequestTemplate.ts)
- [packages/source-control-gitlab/src/server/gitLabMergeRequestJson.test.ts](packages/source-control-gitlab/src/server/gitLabMergeRequestJson.test.ts)
- [packages/source-control-gitlab/src/server/gitLabMergeRequestJson.ts](packages/source-control-gitlab/src/server/gitLabMergeRequestJson.ts)
- [packages/source-control-gitlab/src/server/gitLabMergeRequests.ts](packages/source-control-gitlab/src/server/gitLabMergeRequests.ts)

</details>



The `packages/source-control-*` family provides a unified, Effect-based source control integration layer within T3Code. It defines a protocol abstraction (`source-control-core`) and implements specific drivers for GitHub, GitLab, Bitbucket, Azure DevOps, Forgejo, and GitCafe. This architecture allows server-side pull request services, repository identity resolvers, and synchronization reactors to interact with disparate remote forge APIs using consistent domain types.

---

## 1. Core Abstraction (`source-control-core`)

The `source-control-core` package establishes the uniform contract implemented by all provider packages. At its center is the `PullRequestProviderApi` interface, which defines standard operations for listing, inspecting, creating, reviewing, and mutating pull/merge requests across different hosting providers `[packages/source-control-core/src/server/PullRequestProvider.ts:1-50]()`.

```mermaid
graph TD
    PullRequestService["PullRequestService"] --> PullRequestProviderApi["PullRequestProviderApi"]
    PullRequestProviderApi --> GitHubPullRequestProvider["GitHubPullRequestProvider"]
    PullRequestProviderApi --> GitLabPullRequestProvider["GitLabPullRequestProvider"]
    PullRequestProviderApi --> BitbucketPullRequestProvider["BitbucketPullRequestProvider"]
    PullRequestProviderApi --> AzureDevOpsPullRequestProvider["AzureDevOpsPullRequestProvider"]
    PullRequestProviderApi --> ForgejoPullRequestProvider["ForgejoPullRequestProvider"]
    PullRequestProviderApi --> GitCafePullRequestProvider["GitCafePullRequestProvider"]

    classDef default stroke:#000,fill:none;
```
*Sources: [packages/source-control-core/src/server/PullRequestProvider.ts:1-60](), [packages/shared/src/sourceControl.ts:1-6]() *

Error handling across providers is standardized through `PullRequestProviderError`, which categorizes failures such as rate-limiting (`rate-limited`), credential rejections (`unauthenticated`), and missing tools or resources (`missing-tool`, `not-found`). The core package also includes rate limit tracking utilities to monitor quota exhaustion and compute backoff windows.

Sources: `[packages/source-control-core/src/server/PullRequestProvider.ts:1-100]()`

---

## 2. Provider Implementations and JSON Mapping

Each supported source control platform resides in its own isolated package under `packages/source-control-*`. These packages translate platform-specific REST, GraphQL, or CLI payloads into canonical domain structures defined in `@t3tools/contracts` using dedicated JSON decoding and mapping utilities.

### GitHub (`@t3tools/source-control-github`)
The GitHub package utilizes both REST and GraphQL APIs via `GitHubPullRequestApi` and associated modules. Key modules handle fine-grained scopes, pagination headers, and enterprise data residency URLs `[packages/source-control-github/src/server/GitHubPullRequestApi.ts:1-50]()`.

### Bitbucket (`@t3tools/source-control-bitbucket`)
The Bitbucket package provides `BitbucketPullRequestProvider`, `BitbucketPullRequestApi`, and JSON mapping helpers (`bitbucketPullRequestJson`) to reconcile Bitbucket Cloud and Data Center API semantics with standard pull request workflows `[packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts:1-35]()`. It evaluates permissions using `bitbucketViewerPermissions` and maps API error payloads via `bitbucketProviderFailure` `[packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts:47-84]()`.

### GitLab, Azure DevOps, Forgejo, and GitCafe
- **GitLab**: Powered by `GitLabPullRequestCli` and `GitLabPullRequestProvider`, handling Merge Requests (MRs), discussion notes, pipeline status mapping, and viewer permissions via `gitLabViewerPermissions` `[packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts:1-73]()`.
- **Azure DevOps**: Manages PR APIs and handles non-standard remote URL structures via `AzureDevOpsCli` and `AzureDevOpsPullRequestProvider`.
- **Forgejo / Gitea**: Powered by `ForgejoCli` and `ForgejoPullRequestProvider`, supporting Codeberg and self-hosted instances with API response schemas mapped in `forgejoPullRequestJson.ts` `[packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts:83-114](), [packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts:16-66]()`.
- **GitCafe**: Implements localized change request APIs, JSON mapping in `gitCafePullRequestJson.ts`, and checkout integrations through `GitCafePullRequestProvider.ts` with defined capabilities like diffing, stack actions, and inline review comments `[packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts:25-46]()`.

Sources: `[packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts:1-84]`, `[packages/source-control-gitlab/src/server/GitLabPullRequestProvider.ts:1-73]`, `[packages/source-control-forgejo/src/server/ForgejoPullRequestProvider.ts:83-114]`, `[packages/source-control-forgejo/src/server/forgejoPullRequestJson.ts:16-66]`, `[packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.ts:25-46]`, `[packages/source-control-github/src/server/GitHubPullRequestApi.ts:1-50]`

---

## 3. Registry, Discovery, and Repository Identity Resolution

The server coordinates multi-provider workflows through `SourceControlProviderRegistry` and `RepositoryIdentityResolver`, mapping local git checkouts to remote provider handles and canonical keys.

```mermaid
graph TD
    WorkspaceFolder["cwd"] --> RepositoryIdentityResolver["RepositoryIdentityResolver.resolve"]
    RepositoryIdentityResolver --> VcsDriverRegistry["VcsDriverRegistry.resolve"]
    VcsDriverRegistry --> GitVcsDriver["GitVcsDriver"]
    GitVcsDriver --> RemoteUrl["Remote URLs"]
    RemoteUrl --> SourceControlProviderRegistry["SourceControlProviderRegistry.resolveHandle"]
    SourceControlProviderRegistry --> ProviderMatch["SourceControlProviderService"]

    classDef default stroke:#000,fill:none;
```
*Sources: [apps/server/src/project/RepositoryIdentityResolver.ts:30-38](), [apps/server/src/sourceControl/SourceControlProviderRegistry.ts:47-69]() *

`RepositoryIdentityResolver` inspects local Git remotes (such as `origin` or `upstream`), strips promisor filters or scp-style prefixes, and generates stable `RepositoryIdentity` records containing canonical keys `[apps/server/src/project/RepositoryIdentityResolver.ts:73-133]()`. Meanwhile, `SourceControlProviderRegistry` uses discovery specs and authentication probes to bind each repository to the correct provider implementation `[apps/server/src/sourceControl/SourceControlProviderRegistry.ts:47-69]()`.

Sources: `[apps/server/src/project/RepositoryIdentityResolver.ts:30-133]`, `[apps/server/src/sourceControl/SourceControlProviderRegistry.ts:47-69]`

---

## 4. Terminology and Presentation Mapping

Different providers use distinct nomenclature for code review entities (e.g., Pull Requests vs. Merge Requests). The shared layer normalizes these terms dynamically via `resolveChangeRequestPresentation` and `getChangeRequestTerminologyForKind` `[packages/shared/src/sourceControl.ts:1-18]()`.

| Provider | Short Label | Singular Name | CLI Example |
| :--- | :--- | :--- | :--- |
| **GitHub** | `PR` | `pull request` | `gh pr checkout 123` |
| **GitLab** | `MR` | `merge request` | `glab mr checkout 123` |
| **Forgejo** | `PR` | `pull request` | `tea pr checkout 123` |
| **Azure DevOps** | `PR` | `pull request` | `az repos pr checkout --id 123` |
| **Bitbucket** | `PR` | `pull request` | N/A |
| **GitCafe** | `PR` | `pull request` | `cafe pr checkout 123` |

Additionally, Azure DevOps and other forges present unique challenges due to differing SSH and HTTPS remote representations (`ssh.dev.azure.com` vs. `dev.azure.com`). The normalization layer uses `isSshRemoteUrl` and `userlessScpRemoteHost` to correctly classify remote URLs `[packages/shared/src/sourceControl.ts:1-18]()`.

Sources: `[packages/shared/src/sourceControl.ts:1-19]`

---

## 5. Testing Harness Package (`source-control-testing`)

The `@t3tools/source-control-testing` package provides `TestSourceControlHost`, an in-memory mock server harness used extensively in unit and integration tests (such as `ForgejoSourceControlProvider.test.ts` and `GitCafePullRequestProvider.test.ts`) `[packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts:15-22]()`. It allows test suites to simulate rate limiting, network partitions, PR mutations, and review comments without issuing external network requests.

Sources: `[packages/source-control-forgejo/src/server/ForgejoSourceControlProvider.test.ts:15-91]`, `[packages/source-control-gitcafe/src/server/GitCafePullRequestProvider.test.ts:29-75]`

---

