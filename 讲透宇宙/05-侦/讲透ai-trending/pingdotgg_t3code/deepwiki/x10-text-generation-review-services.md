<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Text Generation & Review Services · fetched 2026-11-19 -->

# Text Generation & Review Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/preview/Passkeys.test.ts](apps/desktop/src/preview/Passkeys.test.ts)
- [apps/desktop/src/settings/DesktopClientSettings.test.ts](apps/desktop/src/settings/DesktopClientSettings.test.ts)
- [apps/server/src/htmlRender/HtmlRender.test.ts](apps/server/src/htmlRender/HtmlRender.test.ts)
- [apps/server/src/htmlRender/HtmlRender.ts](apps/server/src/htmlRender/HtmlRender.ts)
- [apps/server/src/htmlRender/headlessChrome.ts](apps/server/src/htmlRender/headlessChrome.ts)
- [apps/server/src/htmlRender/publicProxy.test.ts](apps/server/src/htmlRender/publicProxy.test.ts)
- [apps/server/src/htmlRender/publicProxy.ts](apps/server/src/htmlRender/publicProxy.ts)
- [apps/server/src/mcp/toolkits/html/handlers.ts](apps/server/src/mcp/toolkits/html/handlers.ts)
- [apps/server/src/mcp/toolkits/html/tools.ts](apps/server/src/mcp/toolkits/html/tools.ts)
- [apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts](apps/server/src/orchestration-v2/legacy/LegacyV1Cutover.integration.test.ts)
- [apps/server/src/provider/codexLaunchArgs.test.ts](apps/server/src/provider/codexLaunchArgs.test.ts)
- [apps/server/src/provider/codexLaunchArgs.ts](apps/server/src/provider/codexLaunchArgs.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts)
- [apps/server/src/pullRequest/PullRequestReviewGuideService.ts](apps/server/src/pullRequest/PullRequestReviewGuideService.ts)
- [apps/server/src/serverSettings.test.ts](apps/server/src/serverSettings.test.ts)
- [apps/server/src/serverSettings.ts](apps/server/src/serverSettings.ts)
- [apps/server/src/settingsSecrets.ts](apps/server/src/settingsSecrets.ts)
- [apps/server/src/textGeneration/CodexTextGeneration.test.ts](apps/server/src/textGeneration/CodexTextGeneration.test.ts)
- [apps/server/src/textGeneration/CodexTextGeneration.ts](apps/server/src/textGeneration/CodexTextGeneration.ts)
- [apps/server/src/textGeneration/TextGeneration.ts](apps/server/src/textGeneration/TextGeneration.ts)
- [apps/web/src/components/ComposerPromptEditorTiptap.citationDraft.browser.test.tsx](apps/web/src/components/ComposerPromptEditorTiptap.citationDraft.browser.test.tsx)
- [apps/web/src/components/chat/HtmlRenderDialog.browser.test.tsx](apps/web/src/components/chat/HtmlRenderDialog.browser.test.tsx)
- [apps/web/src/components/chat/HtmlRenderDialog.tsx](apps/web/src/components/chat/HtmlRenderDialog.tsx)
- [apps/web/src/components/chat/HtmlRenderFrame.tsx](apps/web/src/components/chat/HtmlRenderFrame.tsx)
- [apps/web/src/components/files/BrowserDocumentFrame.browser.test.tsx](apps/web/src/components/files/BrowserDocumentFrame.browser.test.tsx)
- [apps/web/src/components/files/BrowserDocumentFrame.tsx](apps/web/src/components/files/BrowserDocumentFrame.tsx)
- [apps/web/src/components/settings/SettingsPanels.logic.test.ts](apps/web/src/components/settings/SettingsPanels.logic.test.ts)
- [apps/web/src/components/settings/SettingsPanels.logic.ts](apps/web/src/components/settings/SettingsPanels.logic.ts)
- [apps/web/src/components/settings/SettingsPanels.tsx](apps/web/src/components/settings/SettingsPanels.tsx)
- [apps/web/src/components/settings/StorageSettings.browser.test.tsx](apps/web/src/components/settings/StorageSettings.browser.test.tsx)
- [apps/web/src/components/settings/StorageSettings.tsx](apps/web/src/components/settings/StorageSettings.tsx)
- [apps/web/src/components/settings/settingsSearch.test.ts](apps/web/src/components/settings/settingsSearch.test.ts)
- [apps/web/src/components/settings/settingsSearch.ts](apps/web/src/components/settings/settingsSearch.ts)
- [docs/user/html-renders.md](docs/user/html-renders.md)
- [packages/contracts/src/settings.test.ts](packages/contracts/src/settings.test.ts)
- [packages/contracts/src/settings.ts](packages/contracts/src/settings.ts)
- [packages/provider-core/src/server/McpProviderSessions.ts](packages/provider-core/src/server/McpProviderSessions.ts)
- [packages/shared/src/htmlRender.test.ts](packages/shared/src/htmlRender.test.ts)
- [packages/shared/src/htmlRender.ts](packages/shared/src/htmlRender.ts)
- [packages/shared/src/keybindingMatching.ts](packages/shared/src/keybindingMatching.ts)
- [packages/shared/src/projectSettings.test.ts](packages/shared/src/projectSettings.test.ts)
- [packages/shared/src/projectSettings.ts](packages/shared/src/projectSettings.ts)
- [packages/shared/src/serverSettings.test.ts](packages/shared/src/serverSettings.test.ts)
- [packages/shared/src/serverSettings.ts](packages/shared/src/serverSettings.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestApi.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.listing.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.test.ts)
- [packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts](packages/source-control-bitbucket/src/server/BitbucketPullRequestProvider.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.test.ts)
- [packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts](packages/source-control-bitbucket/src/server/bitbucketPullRequestJson.ts)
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

</details>



## Purpose and Scope
This page provides a technical overview of the text generation integrations and review services within the T3Code backend. These capabilities handle background automated tasks—such as thread naming, commit message generation, pull request (PR) descriptions, branch naming, and VCS-backed code review guides—alongside HTML rendering pipelines used to safely render rich documents and markdown views.

Sources:
[apps/server/src/textGeneration/TextGeneration.ts]()  
[apps/server/src/textGeneration/ClaudeTextGeneration.ts]()  
[apps/server/src/textGeneration/CodexTextGeneration.ts]()  
[apps/server/src/pullRequest/PullRequestReviewGuideService.ts]()  
[packages/shared/src/htmlRender.ts]()  

---

## 1. Text Generation Architecture & Provider Layers

The text generation subsystem utilizes an Effect-based service architecture that decouples prompt compilation, model configuration, and output schema decoding from concrete AI runtime drivers. Providers such as Claude and Codex expose structured JSON execution layers operating on shared contracts (`packages/contracts/src/provider.ts`) and model selections (`packages/contracts/src/model.ts`).

### Text Generation Routing & Execution

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL["RequestMetadataGeneration"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["TextGeneration.ts: textGeneratorForSelection"] --> CE2["ClaudeTextGeneration.ts: makeClaudeTextGeneration"]
        CE1 --> CE3["CodexTextGeneration.ts: makeCodexTextGeneration"]
        CE2 --> CE4["ClaudeTextGeneration.ts: runClaudeJson"]
        CE3 --> CE5["CodexTextGeneration.ts: runCodexJson"]
        CE4 --> CE6["ClaudeDriver.ts: ClaudeDriver"]
        CE5 --> CE7["CodexDriver.ts: CodexDriver"]
    end

    NL --> CE1
```

- **Natural Language Space:** High-level user or system requests for metadata generation (commit summaries, PR briefs, thread titles).
- **Code Entity Space:** Connects metadata generation dispatchers (`TextGeneration.ts`, `TextGenerators.ts`) to specific provider factories (`makeClaudeTextGeneration`, `makeCodexTextGeneration`) [apps/server/src/textGeneration/TextGeneration.ts:1-50]().

Sources:  
[apps/server/src/textGeneration/TextGeneration.ts:1-75]()  
[apps/server/src/textGeneration/ClaudeTextGeneration.ts:80-180]()  
[apps/server/src/textGeneration/CodexTextGeneration.ts:51-125]()  

---

## 2. Model Selection, Fallbacks & Review Guide Resolvers

Model assignments for secondary operations are resolved using helper routines defined in `packages/shared/src/serverSettings.ts`. These handle automatic fallbacks and project-scoped overrides.

- **`resolveSourceControlWriterModelSelection`:** Resolves the model selection used for generating commit messages and PR descriptions, falling back to the global text generation model if the designated writer is disabled or unavailable [packages/shared/src/serverSettings.ts:136-147]().
- **`resolveReviewGuideModelSelection`:** Determines the model selection for review guides. Because text generators cannot inspect checkouts directly, text-only generator models are excluded, ensuring code review actions target fully capable provider instances [packages/shared/src/serverSettings.ts:149-162]().
- **`fallbackTextGenerationModelSelection`:** Computes an ordered sequence of fallback drivers (`codex`, `claudeAgent`, `cursor`, `grok`, etc.) when primary selections fail or quotas are exhausted [packages/shared/src/serverSettings.ts:64-110]().

Sources:  
[packages/shared/src/serverSettings.ts:64-162]()  

---

## 3. HTML Renders & Document Surfacing

HTML rendering services support secure sandboxing and theme synchronization for rich markup outputs, previews, and document frames.

- **Shared HTML Render Utilities (`packages/shared/src/htmlRender.ts`):** Manages theme fragments, message serialization, size reporting, and security boundaries for embedded renders [packages/shared/src/htmlRender.ts:1-60]().
- **Backend HTML Render Integration (`apps/server/src/htmlRender/HtmlRender.ts`):** Coordinates headless rendering operations and toolkits for HTML generation [apps/server/src/htmlRender/HtmlRender.ts:1-80]().
- **Frontend Document Frame (`apps/web/src/components/files/BrowserDocumentFrame.tsx`):** Implements `HtmlRenderDocument`, which wraps sandboxed iframes (`sandbox="allow-scripts allow-forms allow-popups allow-downloads"`) and posts theme updates dynamically [apps/web/src/components/files/BrowserDocumentFrame.tsx:132-195]().

Sources:  
[packages/shared/src/htmlRender.ts:1-50]()  
[apps/server/src/htmlRender/HtmlRender.ts:1-40]()  
[apps/web/src/components/files/BrowserDocumentFrame.tsx:132-195]()  

---

## 4. PullRequestReviewGuideService & Automated Review Flows

### Review Guide Orchestration

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL2["GeneratePullRequestReviewGuide"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE8["PullRequestReviewGuideService.ts: PullRequestReviewGuideService"] --> CE9["serverSettings.ts: resolveReviewGuideModelSelection"]
        CE9 --> CE10["TextGeneration.ts: runTextGeneration"]
        CE10 --> CE11["HtmlRender.ts: renderHtmlReviewSummary"]
        CE11 --> CE12["PullRequestReviewGuideRepository: persistGuide"]
    end

    NL2 --> CE8
```

- **`PullRequestReviewGuideService` (`apps/server/src/pullRequest/PullRequestReviewGuideService.ts`):** Coordinates AI-driven code reviews, repository checkouts, and review instruction compilation. It relies on resolved model selections and persists review outputs via repository stores.

Sources:  
[apps/server/src/pullRequest/PullRequestReviewGuideService.ts:1-90]()  
[packages/shared/src/serverSettings.ts:149-162]()  

---

## 5. Testing & Error Handling

- **Error Normalization:** Subprocess executions and JSON decoding mismatches are normalized into typed errors with diagnostic details [apps/server/src/textGeneration/ClaudeTextGeneration.ts:92-121]().
- **Test Harnesses:** Unit tests such as `CodexTextGeneration.test.ts` and `PullRequestReviewGuideService.test.ts` validate subprocess arguments, environment flags, and deterministic generation pipelines under isolated Effect runtime layers [apps/server/src/textGeneration/CodexTextGeneration.test.ts:35-85]() [apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts:150-190]().

Sources:  
[apps/server/src/textGeneration/ClaudeTextGeneration.ts:92-121]()  
[apps/server/src/textGeneration/CodexTextGeneration.test.ts:35-85]()  
[apps/server/src/pullRequest/PullRequestReviewGuideService.test.ts:150-190]()

---

