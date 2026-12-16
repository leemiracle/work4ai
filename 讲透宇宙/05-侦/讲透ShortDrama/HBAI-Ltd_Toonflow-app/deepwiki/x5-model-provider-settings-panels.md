<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · extra page Model & Provider Settings Panels · fetched 2026-11-12 -->

# Model & Provider Settings Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/app.ts
- apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue
- apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue
- apps/web/src/components/settings/panels/languageModel/index.vue
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue
- packages/providers/src/media/compshare.ts
- packages/tools/browser/src/host.ts

</details>



This page details the implementation and data flow of the Language Model (`languageModel`) and Media Model (`mediaModel`) settings panels within the Toonflow web frontend (`apps/web`). These panels enable users to manage built-in and custom AI service providers, configure API keys, fetch and test available models, define context/token parameters, and import custom provider implementations via file upload or prompt-assisted generation.

---

## 1. Panels Overview & Architecture

The settings panels decouple provider definitions (packaged in `@toonflow/providers`) from user-specific runtime configurations stored in the persistent configuration store (`apps/web/src/stores/settings.ts`) [apps/web/src/components/settings/panels/languageModel/index.vue:46](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:67]().

- **Language Model Panel (`languageModel/index.vue`)**: Manages LLM providers like `tfRouter` and custom OpenAI/Anthropic-compatible endpoints. It supports dynamic model discovery and API key mutations [apps/web/src/components/settings/panels/languageModel/index.vue:4-131]().
- **Media Model Panel (`mediaModel/index.vue`)**: Manages file-backed or built-in media providers (e.g., `tfRouter`, `apiMart`, `metaso`, `compshare`), handling image, video, and audio generation models with specialized reference modes (`singleImage`, `startEndRequired`, etc.) [packages/providers/src/media/compshare.ts:1-89](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:85-90]().

```mermaid
graph TD
    User["UserClickAction"] --> LangIndex["LanguageModelIndex [apps/web/src/components/settings/panels/languageModel/index.vue]"]
    User --> MediaIndex["MediaModelIndex [apps/web/src/components/settings/panels/mediaModel/index.vue]"]
    LangIndex --> AddLangDlg["AddProviderDialog [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue]"]
    LangIndex --> CustomLangDlg["AddCustomProviderDialog [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue]"]
    MediaIndex --> AddMediaDlg["AddCustomMediaDialog [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue]"]
    MediaIndex --> EditMediaDlg["EditProviderDialog [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue]"]
    AddLangDlg --> ServerApi["ServerEndpoints [/api/providers/models]"]
    CustomLangDlg --> ServerApi
```

**Sources:** [apps/web/src/components/settings/panels/languageModel/index.vue:1-131](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:1-55](), [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:1-97]()

---

## 2. Provider Lists & Configuration Management

Both panels render installed providers using card layouts (`el-card`), distinguishing official providers (e.g., `tfRouter`) with dedicated branding and account status components (`tfAccount.vue`) [apps/web/src/components/settings/panels/languageModel/index.vue:4-31]().

### Key Data Structures & Operations

| Operation | Language Model Component | Media Model Component | Code Reference |
|-----------|----------------|----------------|----------------|
| **Listing Providers** | `customProviders` from settings store | `mediaProviderConfigs` and built-ins | [apps/web/src/components/settings/panels/languageModel/index.vue:46](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:96]() |
| **Saving API Key** | `saveSettings` persistence hook | `saveSettings` under `mediaProviderConfigs` | [apps/web/src/components/settings/panels/languageModel/index.vue:92](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:67]() |
| **Model Refresh** | POST `/api/providers/models` | POST `/api/providers/media/models` | [apps/web/src/components/settings/panels/languageModel/index.vue:113](), [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:39-42]() |

**Sources:** [apps/web/src/components/settings/panels/languageModel/index.vue:46-130](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:60-146]()

---

## 3. Add & Edit Provider Dialogs

Adding or editing providers is managed through specialized dialog components (`addProviderDialog.vue`, `addCustomProviderDialog.vue`, and `editProviderDialog.vue`).

### Built-in vs. Custom Provider Flow

```mermaid
sequenceDiagram
    participant UI as "SettingsPanel [index.vue]"
    participant Dialog as "AddProviderDialog [addProviderDialog.vue]"
    participant Server as "ExpressBackend [/api/providers/models]"
    
    UI->>Dialog: openProvider()
    Dialog->>Dialog: Select Builtin Provider (e.g., OpenAI)
    Dialog->>Dialog: User types API Key (with 500ms debounce)
    Dialog->>Server: POST /api/providers/models {apiUrl, protocol, apiKey}
    Server-->>Dialog: { code: 200, data: ModelList }
    Dialog->>UI: Save customProviders / mediaProviderConfigs
```

**Sources:** [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:93-132](), [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:1-134]()

- **Debounced Model Fetching**: In `addProviderDialog.vue`, changes to `apiKey` trigger a debounced `setTimeout` (500ms) with an `AbortController` signal to prevent race conditions and redundant requests during typing [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:107-129]().
- **Protocol Configuration**: Custom language providers support multiple protocol layers including `openai-completions`, `openai-responses`, and `anthropic-messages` [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue:136]().
- **Token and Window Settings**: Individual models allow tuning `contextWindow` and `maxOutputTokens` via numeric input controls [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue:50-70]().
- **Media Model Editing**: `editProviderDialog.vue` allows configuring model types (`image`, `video`, `audio`, `text`) and reference capabilities (`singleImage`, `multiReference`, `startEndRequired`, etc.) [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:24-42](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:85-90]().

**Sources:** [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:93-132](), [apps/web/src/components/settings/panels/languageModel/addCustomProviderDialog.vue:19-74](), [apps/web/src/components/settings/panels/mediaModel/editProviderDialog.vue:24-42]()

---

## 4. Custom Providers & AI-Assisted Generation

For custom media providers where users lack a predefined `.ts` configuration file, Toonflow provides an AI prompt assistant and dynamic loader integration [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:75-87]().

```mermaid
graph TD
    subgraph "CustomProviderCreation [addCustomProviderDialog.vue]"
        TabSelect["SelectInputMethod [file/code]"]
        FileImport["FileImport [.ts max 1MB readSourceFile]"]
        CodePaste["TextareaCodeInput [code]"]
        AgentDlg["ProviderAgentDialog [providerAgentDialog]"]
    end

    TabSelect -- "file" --> FileImport
    TabSelect -- "code" --> CodePaste
    AgentDlg --> CodePaste
```

**Sources:** [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:50-96]()

- **AI-Assisted Provider Generation**: Users can invoke `providerAgentDialog` to instruct an LLM to read documentation and generate a valid `.ts` provider file [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:75-96]().
- **File Import Handling**: Custom provider files can be loaded via standard file inputs or pasted directly into the `code` textarea (with size limitations capped at 1 MB) [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:60-73]() [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:68]().

**Sources:** [apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue:47-97]()

---

## 5. Connectivity Tests & Model Selection

Connectivity verification and model discovery occur through explicit routes exposed by the Express backend:
1. **Request Validation**: Protocol handlers validate required headers, endpoints, and credentials prior to outbound execution [packages/providers/src/media/compshare.ts:180-195]().
2. **Timeout Handling**: Model discovery and testing enforce strict timeouts (e.g., 35,000ms) via Axios configuration [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:113](), [apps/web/src/components/settings/panels/languageModel/index.vue:113]().
3. **Error Boundary**: Network or authentication failures populate `modelError` or `formError` reactively, presenting retry buttons or detailed diagnostic strings [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:30-32](), [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:118-120]().

**Sources:** [apps/web/src/components/settings/panels/languageModel/addProviderDialog.vue:107-130](), [apps/web/src/components/settings/panels/languageModel/index.vue:108-130]()

---

