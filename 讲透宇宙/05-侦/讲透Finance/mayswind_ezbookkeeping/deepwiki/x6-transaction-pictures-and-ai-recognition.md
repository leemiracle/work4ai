<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Pictures and AI Recognition · fetched 2026-11-12 -->

# Transaction Pictures and AI Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/llm/large_language_model_provider_container.go](pkg/llm/large_language_model_provider_container.go)
- [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter.go](pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter.go)
- [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go](pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go)
- [pkg/llm/provider/anthropic/anthropic_compatible_messages_api_provider.go](pkg/llm/provider/anthropic/anthropic_compatible_messages_api_provider.go)
- [pkg/llm/provider/anthropic/anthropic_messages_api_provider.go](pkg/llm/provider/anthropic/anthropic_messages_api_provider.go)
- [pkg/llm/provider/googleai/google_ai_large_language_model_adapter.go](pkg/llm/provider/googleai/google_ai_large_language_model_adapter.go)
- [pkg/llm/provider/googleai/google_ai_large_language_model_adapter_test.go](pkg/llm/provider/googleai/google_ai_large_language_model_adapter_test.go)
- [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go](pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go)
- [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter_test.go](pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter_test.go)
- [pkg/llm/provider/ollama/ollama_large_language_model_adapter.go](pkg/llm/provider/ollama/ollama_large_language_model_adapter.go)
- [pkg/llm/provider/ollama/ollama_large_language_model_adapter_test.go](pkg/llm/provider/ollama/ollama_large_language_model_adapter_test.go)
- [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go](pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go)
- [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter_test.go](pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter_test.go)
- [pkg/llm/provider/openai/openai_compatible_chat_completions_api_provider.go](pkg/llm/provider/openai/openai_compatible_chat_completions_api_provider.go)
- [pkg/llm/provider/openai/openrouter_chat_completions_api_provider.go](pkg/llm/provider/openai/openrouter_chat_completions_api_provider.go)
- [src/components/desktop/CodeEditor.vue](src/components/desktop/CodeEditor.vue)
- [src/components/desktop/JsonExportDialog.vue](src/components/desktop/JsonExportDialog.vue)
- [src/components/desktop/JsonImportDialog.vue](src/components/desktop/JsonImportDialog.vue)
- [src/components/desktop/RenameDialog.vue](src/components/desktop/RenameDialog.vue)
- [src/components/mobile/AIImageRecognitionSheet.vue](src/components/mobile/AIImageRecognitionSheet.vue)
- [src/components/mobile/AITextRecognitionSheet.vue](src/components/mobile/AITextRecognitionSheet.vue)
- [src/views/desktop/accounts/list/dialogs/MoveAllTransactionsDialog.vue](src/views/desktop/accounts/list/dialogs/MoveAllTransactionsDialog.vue)
- [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue](src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue)
- [templates/prompt/batch_receipt_image_recognition.tmpl](templates/prompt/batch_receipt_image_recognition.tmpl)
- [templates/prompt/batch_transaction_text_recognition.tmpl](templates/prompt/batch_transaction_text_recognition.tmpl)
- [templates/prompt/receipt_image_recognition.tmpl](templates/prompt/receipt_image_recognition.tmpl)
- [templates/prompt/transaction_text_recognition.tmpl](templates/prompt/transaction_text_recognition.tmpl)

</details>



## Purpose and Scope

This document describes the transaction picture attachment system and the AI-powered recognition features in ezBookkeeping. The system allows users to attach visual documentation (receipts, invoices, or vouchers) to transactions for record-keeping. Furthermore, it leverages Large Language Models (LLMs) to automatically extract transaction details from both receipt images and unstructured transaction text (e.g., payment SMS or notifications), mapping them to the user's existing financial structure including accounts, categories, and tags.

Sources: [pkg/api/large_language_models.go:45-48](), [pkg/api/large_language_models.go:151-154]()

---

## Feature Configuration

### Transaction Pictures Configuration

The transaction pictures feature is controlled by parameters in the application settings and utilizes the object storage subsystem. The main config keys include:

| Configuration Key | Type | Default | Description |
|---|---|---|---|
| `EnableTransactionPictures` | boolean | `true` | Enables or disables the transaction pictures feature |
| `MaxTransactionPictureFileSize` | integer | `10485760` (10MB) | Maximum allowed file size for uploaded pictures |

These configurations are defined and used in the API and service layers managing transaction pictures.

Sources: [pkg/api/transaction_pictures.go:61-64](), [pkg/services/transaction_pictures.go:20-38]()

### AI Recognition Configuration

AI-powered recognition for both text and images requires configuring an LLM provider. The system supports multiple LLM providers such as OpenAI, Anthropic, Google AI, Ollama, LMStudio, and compatible providers, which are initialized based on the server configuration.

Key configuration entries for AI recognition:

| Configuration Key | Type | Description |
|---|---|---|
| `TransactionFromAITextRecognition` | boolean | Enables AI transcription from transaction text |
| `TransactionFromAIImageRecognition` | boolean | Enables AI transcription from receipt images |
| `TextRecognitionLLMConfig` | struct | Configuration specifying LLM provider for text recognition |
| `ReceiptImageRecognitionLLMConfig` | struct | Configuration specifying LLM provider for image recognition |

The container `LargeLanguageModelProviderContainer` handles provider initialization and response management based on the configured LLM [pkg/llm/large_language_model_provider_container.go:16-21]().

Sources: [pkg/api/large_language_models.go:46-48](), [pkg/llm/large_language_model_provider_container.go:16-92]()

---

## Storage Architecture

Transaction pictures are stored using the unified object storage interface of ezBookkeeping, which supports various backend implementations (local filesystem, MinIO, WebDAV, etc.) transparently. The `StorageContainer` abstracts these details.

### Transaction Picture Storage Flow

- Users upload transaction pictures through REST API multipart file uploads (`TransactionPicturesApi.TransactionPictureUploadHandler`) [pkg/api/transaction_pictures.go:39-40]().
- The service generates a unique UUID for the picture (`TransactionPictureService.UploadPicture`) and persists the file in the configured object storage backend (`StorageContainer.SaveTransactionPicture`) [pkg/services/transaction_pictures.go:201-215]().
- Metadata about the picture, including transaction ID and file info, is stored in the database (`models.TransactionPictureInfo`) [pkg/models/transaction_picture_info.go:6-16]().
- Retrieval and deletion operations read or delete files from the storage backend accordingly via `TransactionPictureService` [pkg/services/transaction_pictures.go:153-198]().

### Storage and AI Interaction Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MobileUI["AIImageRecognitionSheet.vue"]
        DesktopUI["AIImageRecognitionDialog.vue"]
        EBKTools["ebktools shell scripts"]
    end

    subgraph "CodeEntitySpace"
        UploadAPI["TransactionPicturesApi.TransactionPictureUploadHandler"]
        PictureService["TransactionPictureService"]
        StorageContainer["StorageContainer"]
        LLMAPI["LargeLanguageModelsApi.RecognizeReceiptImageHandler"]
        LLMTextAPI["LargeLanguageModelsApi.RecognizeTransactionTextHandler"]
    end
    
    subgraph "PersistenceSpace"
        DB["User Transaction Database Xorm Models"]
        LocalStorage["LocalFileSystemObjectStorage"]
        CloudStorage["MinIO / WebDAV ObjectStorage"]
    end
    
    MobileUI -->|"POST /api/v1/pictures/upload.json"| UploadAPI
    DesktopUI -->|"POST /api/v1/pictures/upload.json"| UploadAPI
    UploadAPI -->|"UploadPicture()"| PictureService
    PictureService -->|"SaveTransactionPicture()"| StorageContainer
    StorageContainer --> LocalStorage
    StorageContainer --> CloudStorage
    PictureService -->|"Insert metadata record"| DB
    
    MobileUI -->|"POST /api/v1/llm/recognition/receipt.json"| LLMAPI
    DesktopUI -->|"POST /api/v1/llm/recognition/receipt.json"| LLMAPI
    DesktopUI -->|"POST /api/v1/llm/recognition/text.json"| LLMTextAPI
    EBKTools -->|"API Request to LLM Text Recognition"| LLMTextAPI
```

**Diagram: Transaction Picture and AI Recognition Data Flow**  
Sources: [src/components/mobile/AIImageRecognitionSheet.vue:133-142](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:167-176](), [pkg/api/large_language_models.go:45-148](), [pkg/api/large_language_models.go:151-240]()

---

## AI-Powered Recognition Logic

### Recognition Workflow

The AI recognition system integrates the frontend UI, Pinia store, backend API, prompt templating, and the LLM invocation pipeline as follows:

```mermaid
sequenceDiagram
    participant UI as "AIImageRecognitionSheet.vue / AIImageRecognitionDialog.vue"
    participant Store as "useTransactionsStore Pinia"
    participant API as "LargeLanguageModelsApi"
    participant Service as "TransactionCategoryService / AccountService"
    participant LLMProvider as "LargeLanguageModelProviderContainer"

    UI->>UI: "Compress image compressJpgImageByQuality"
    UI->>Store: "recognizeReceiptImage(imageFile)"
    Store->>API: "POST /api/v1/llm/recognition/receipt.json"
    API->>Service: "getUserEssentialData accounts, categories, tags"
    API->>LLMProvider: "GetJsonResponseByReceiptImageRecognitionModel()"
    LLMProvider-->>API: "LLM Textual Response"
    API-->>UI: "LLM returns RecognizedTransactionResponse JSON"
```

**Diagram: AI Recognition Sequence**  
Sources: [src/components/mobile/AIImageRecognitionSheet.vue:81-96](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:100-116](), [pkg/api/large_language_models.go:45-240](), [pkg/llm/large_language_model_provider_container.go:85-92]()

### Implementation Details

1. **Frontend Image Processing**

   Both mobile (`AIImageRecognitionSheet.vue`) and desktop (`AIImageRecognitionDialog.vue`) UIs perform client-side compression of receipt images to optimize upload size and processing efficiency [src/components/mobile/AIImageRecognitionSheet.vue:86-90](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:105-108](). They use the function `compressJpgImageByQuality` with `ImageUploadQualityType.HD720P` (1280x720) to convert images before sending.

   - This ensures efficient bandwidth usage without sacrificing critical image detail for recognition.
   - The compressed image is wrapped into a file of known MIME type for upload via `KnownFileType.JPG.createFileFromBlob` [src/components/mobile/AIImageRecognitionSheet.vue:87](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:106]().

   Sources: [src/components/mobile/AIImageRecognitionSheet.vue:81-96](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:100-116]()

2. **Contextual Prompt Construction in Backend**

   The backend API (`LargeLanguageModelsApi`) gathers the current user's financial data necessary to contextualize the recognition:

   - Retrieves all account names, categories (income, expense, transfer), and tags for the user via underlying services.
   - Injects these sets as explicit enumerations in the system prompt template (`templates/prompt/receipt_image_recognition.tmpl`, `templates/prompt/transaction_text_recognition.tmpl`, `templates/prompt/batch_transaction_text_recognition.tmpl`, `templates/prompt/batch_receipt_image_recognition.tmpl`).
   - Instructs the LLM to respect the user's existing financial structure, easing category/account disambiguation for the AI.

   Sources: [templates/prompt/receipt_image_recognition.tmpl:1-48](), [templates/prompt/transaction_text_recognition.tmpl:1-48](), [templates/prompt/batch_transaction_text_recognition.tmpl:1-55]()

3. **LLM Interaction for Recognition**

   The backend sends the prepared system prompt and user input (image for receipt recognition or text for transaction text recognition) to the configured LLM provider, via the unified LLM provider container `llm.Container` [pkg/llm/large_language_model_provider_container.go:23-26]().

   - The `llm.Container` initializes the appropriate LLM provider (e.g., OpenAI, Anthropic, Google AI, Ollama, LMStudio) based on `settings.LLMConfig` [pkg/llm/large_language_model_provider_container.go:59-83]().
   - Each provider adapter (`LMStudioLargeLanguageModelAdapter`, `CommonOpenAIChatCompletionsAPILargeLanguageModelAdapter`, `CommonAnthropicMessagesAPILargeLanguageModelAdapter`, `GoogleAILargeLanguageModelAdapter`, `OllamaLargeLanguageModelAdapter`) builds the specific JSON request body for its respective LLM API, including encoding image data as base64 if necessary [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go:110-153](), [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go:114-131](), [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go:1-80]().
   - The system expects the LLM to produce structured JSON consistent with defined schemas.
   - Supports both single transaction recognition and batch recognition.

   Sources: [pkg/api/large_language_models.go:45-148](), [pkg/llm/large_language_model_provider_container.go:59-83](), [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go:110-153](), [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go:114-131]()

4. **Safety and User Consent**

   - Users are informed in the UI that uploading images involves sending personal data to a third-party AI model (LLM), which may entail privacy risks [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:28](), [src/components/mobile/AIImageRecognitionSheet.vue:24]().
   - The prompt strictly instructs the LLM to omit any uncertain fields and to return an empty JSON if no meaningful transaction data is identified [templates/prompt/receipt_image_recognition.tmpl:24-29]().
   - Feature flags and user feature restrictions can disable AI recognition functionalities.

   Sources: [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:27-28](), [src/components/mobile/AIImageRecognitionSheet.vue:24](), [templates/prompt/receipt_image_recognition.tmpl:24-29]()

---

## Data Model and API Reference

### Recognized Transaction Models

- `RecognizedTransactionResult` — Represents the parsed transaction data extracted from LLM JSON responses, including fields such as type, time, amount, account, category, tags, description, and transfer destination fields.
- `TransactionTextRecognitionRequest` — Request body for AI text recognition API, containing raw input text from the user.
- `RecognizedTransactionResponse` — Response model with recognized transaction information, including mapped internal account/category IDs.

Sources: [src/models/large_language_model.ts:1-11]()

### API Handlers for AI Recognition and Pictures

| Handler Name | Description | API Endpoint |
|---|---|---|
| `RecognizeTransactionTextHandler` | Processes free-form text to extract transaction data using LLM | `POST /api/v1/llm/recognition/text.json` |
| `RecognizeReceiptImageHandler` | Processes receipt images using LLM to extract transaction data | `POST /api/v1/llm/recognition/receipt.json` |
| `TransactionPictureUploadHandler` | Handles user upload of transaction pictures and persists them | `POST /api/v1/pictures/upload.json` |

Sources: [pkg/api/large_language_models.go:45-48](), [pkg/api/large_language_models.go:151-154]()

---

## Transaction Picture Service Logic

The `TransactionPictureService` manages the persistence and lifecycle of transaction picture attachments [pkg/services/transaction_pictures.go:19-24]().

- **Upload Workflow:**
  - Generate a new UUID for the picture (`TransactionPictureService.UploadPicture`) [pkg/services/transaction_pictures.go:201-215]().
  - Save the file to object storage via the `StorageContainer`.
  - Insert metadata into the database (`models.TransactionPictureInfo`) [pkg/models/transaction_picture_info.go:6-16]().
- **Retrieval Workflow:**
  - Query metadata from database via `TransactionPictureService.GetPictureInfoByPictureId` [pkg/services/transaction_pictures.go:53-71]().
  - Read the file content from the corresponding storage backend via `TransactionPictureService.GetPictureByPictureId` [pkg/services/transaction_pictures.go:153-198]().
- **Deletion Workflow:**
  - Mark picture records as deleted in the database.
  - Delete the physical files from storage via `StorageContainer.DeleteTransactionPicture`.

This service abstracts the persistence mechanism to support various storage backends configured for the environment.

Sources: [pkg/services/transaction_pictures.go:20-38](), [pkg/services/transaction_pictures.go:153-198](), [pkg/services/transaction_pictures.go:201-215]()

---

# Summary

The transaction pictures and AI recognition system in ezBookkeeping provides users with advanced visual and text-based input capabilities for transaction entry. By integrating with configurable LLM providers, the system leverages AI to convert images and texts into structured financial data matching the user's personalized accounts, categories, and tags. This synergy improves transaction entry efficiency while maintaining a flexible storage backend for picture attachments.

Sources:  
[pkg/api/large_language_models.go:45-148](), [pkg/api/large_language_models.go:151-240](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:1-167](), [src/components/mobile/AIImageRecognitionSheet.vue:1-157](), [pkg/services/transaction_pictures.go:1-215](), [pkg/llm/large_language_model_provider_container.go:1-92](), [src/models/large_language_model.ts:1-11](), [templates/prompt/receipt_image_recognition.tmpl:1-48](), [templates/prompt/transaction_text_recognition.tmpl:1-48](), [templates/prompt/batch_transaction_text_recognition.tmpl:1-55](), [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go:110-153](), [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go:114-131]()

---

