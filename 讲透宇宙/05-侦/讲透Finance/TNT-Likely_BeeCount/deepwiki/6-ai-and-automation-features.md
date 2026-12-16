<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 6 AI and Automation Features · fetched 2026-11-12 -->

# AI and Automation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/pages/ai/ai_model_selection_page.dart](lib/pages/ai/ai_model_selection_page.dart)
- [lib/pages/ai/ai_settings_page.dart](lib/pages/ai/ai_settings_page.dart)
- [lib/services/ai/ai_bill_service.dart](lib/services/ai/ai_bill_service.dart)
- [lib/services/ai/ai_chat_service.dart](lib/services/ai/ai_chat_service.dart)
- [lib/services/automation/auto_billing_service.dart](lib/services/automation/auto_billing_service.dart)
- [lib/services/billing/bill_creation_service.dart](lib/services/billing/bill_creation_service.dart)
- [lib/services/billing/ocr_service.dart](lib/services/billing/ocr_service.dart)
- [lib/services/billing/voice_billing_service.dart](lib/services/billing/voice_billing_service.dart)
- [lib/utils/image_billing_helper.dart](lib/utils/image_billing_helper.dart)
- [lib/utils/voice_billing_helper.dart](lib/utils/voice_billing_helper.dart)

</details>



## Purpose and Scope

This document describes BeeCount's comprehensive AI-powered billing system, which automates transaction creation through multiple input methods: OCR (Optical Character Recognition) from payment screenshots, voice recognition, conversational AI chat, and automatic screenshot monitoring. The system uses Zhipu GLM cloud models for intelligent bill extraction and supports configurable execution strategies to balance accuracy, speed, and cost.

For manual transaction input interfaces, see [Transaction Input System](#5.2). For data model details, see [Database Schema and Models](#4.1).

---

## System Architecture

### AI Processing Pipeline

```mermaid
graph TB
    subgraph "Input Methods"
        Screenshot["Screenshot Monitor<br/>(AutoBillingService)"]
        Camera["Camera Capture<br/>(ImageBillingHelper)"]
        Gallery["Gallery Selection<br/>(ImageBillingHelper)"]
        Voice["Voice Recording<br/>(VoiceBillingHelper)"]
        Chat["Text Chat<br/>(AIChatService)"]
    end
    
    subgraph "Recognition Layer"
        OCR["OcrService<br/>MLKit + Rule-based"]
        STT["SpeechToTextGLMProvider<br/>GLM-4V-Audio"]
    end
    
    subgraph "AI Enhancement (AIBillService)"
        Strategy["Execution Strategy<br/>local_first|cloud_first|local_only|cloud_only"]
        GLMProvider["BillExtractionGLMProvider<br/>glm-4.6|glm-4-flash"]
        GLMVisionProvider["BillExtractionGLMVisionProvider<br/>glm-4.6v|glm-4v-flash"]
        TFLiteProvider["BillExtractionTFLiteProvider<br/>(in training)"]
    end
    
    subgraph "Bill Creation"
        Matcher["CategoryMatcher<br/>AI-first, fallback to rules"]
        AccountMatcher["Account Matcher<br/>Name + Currency"]
        BillCreation["BillCreationService<br/>createBillTransaction()"]
    end
    
    subgraph "Data Layer"
        Repo["BaseRepository<br/>addTransaction()"]
        Tags["TagSeedService<br/>billingTypeImage|Voice|AI"]
    end
    
    Screenshot --> OCR
    Camera --> OCR
    Gallery --> OCR
    Voice --> STT
    Chat --> GLMProvider
    
    OCR --> Strategy
    STT --> GLMProvider
    
    Strategy --> GLMProvider
    Strategy --> GLMVisionProvider
    Strategy --> TFLiteProvider
    
    GLMProvider --> Matcher
    GLMVisionProvider --> Matcher
    TFLiteProvider --> Matcher
    
    Matcher --> AccountMatcher
    AccountMatcher --> BillCreation
    
    BillCreation --> Repo
    BillCreation --> Tags
    
    style Strategy fill:#f9f9f9
    style BillCreation fill:#f9f9f9
```

**Sources:** [lib/services/automation/auto_billing_service.dart:89-340](), [lib/utils/image_billing_helper.dart:40-171](), [lib/utils/voice_billing_helper.dart:23-122](), [lib/services/ai/ai_chat_service.dart:36-125](), [lib/services/billing/ocr_service.dart:74-263](), [lib/services/ai/ai_bill_service.dart:15-163](), [lib/services/billing/bill_creation_service.dart:219-371]()

---

## AI Settings and Configuration

### Configuration Page Structure

The AI settings system is managed through `AISettingsPage`, which provides a hierarchical configuration interface for all AI features.

```mermaid
graph TD
    AISettingsPage["AISettingsPage<br/>Main Configuration"]
    
    subgraph "Enable Section"
        EnableToggle["AI Enhancement Toggle<br/>keyAiBillExtractionEnabled"]
        VisionToggle["Vision Model Toggle<br/>keyAiUseVision"]
    end
    
    subgraph "Strategy Section"
        StrategySelector["Execution Strategy Selector<br/>keyAiStrategy"]
        LocalFirst["local_first<br/>(disabled)"]
        CloudFirst["cloud_first<br/>(default)"]
        LocalOnly["local_only<br/>(disabled)"]
        CloudOnly["cloud_only"]
    end
    
    subgraph "Cloud API Section"
        APIKeyField["GLM API Key Input<br/>keyGlmApiKey"]
        TestButton["validateApiKey()<br/>glm-4-flash"]
        GetKeyLink["open.bigmodel.cn"]
    end
    
    subgraph "Advanced Section"
        PromptEdit["AIPromptEditPage<br/>Custom Prompt Template"]
        ModelSelect["AIModelSelectionPage<br/>Model Selection"]
    end
    
    AISettingsPage --> EnableToggle
    AISettingsPage --> VisionToggle
    AISettingsPage --> StrategySelector
    AISettingsPage --> APIKeyField
    AISettingsPage --> PromptEdit
    AISettingsPage --> ModelSelect
    
    StrategySelector --> LocalFirst
    StrategySelector --> CloudFirst
    StrategySelector --> LocalOnly
    StrategySelector --> CloudOnly
    
    APIKeyField --> TestButton
    APIKeyField --> GetKeyLink
```

**Sources:** [lib/pages/ai/ai_settings_page.dart:19-655](), [lib/services/ai/ai_constants.dart:1-50]()

### Execution Strategies

BeeCount implements five execution strategies through the `flutter_ai_kit` framework:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `local_first` | Try local TFLite model first, fallback to cloud GLM | Privacy-focused, offline support (disabled - model in training) |
| `cloud_first` | Try cloud GLM first, fallback to local | **Default**, best accuracy |
| `local_only` | Only use local TFLite model | Complete offline mode (disabled - model in training) |
| `cloud_only` | Only use cloud GLM, no fallback | Requires network, guaranteed cloud accuracy |
| `cost_optimized` | Balance cost and accuracy | Advanced users (not exposed in UI) |

**Sources:** [lib/pages/ai/ai_settings_page.dart:248-323](), [lib/services/ai/ai_bill_service.dart:129-145]()

### Model Selection

Users can configure separate models for text-based and vision-based AI processing:

**Text Models** (for chat and voice)
- `glm-4.6` - Most accurate, slower, higher cost
- `glm-4-flash` - Fast, lower cost

**Vision Models** (for OCR enhancement)
- `glm-4.6v` - Most accurate for image analysis
- `glm-4v-flash` - Fast vision model

**Sources:** [lib/pages/ai/ai_model_selection_page.dart:13-306](), [lib/services/ai/ai_constants.dart:17-24]()

### API Key Validation

The system validates GLM API keys using a lightweight test request:

```mermaid
sequenceDiagram
    participant User
    participant AISettingsPage
    participant AIChatService
    participant ZhipuGLMProvider
    participant GLM_API
    
    User->>AISettingsPage: Enter API Key
    User->>AISettingsPage: Click "Test"
    AISettingsPage->>AIChatService: validateApiKey()
    AIChatService->>ZhipuGLMProvider: new(model: glm-4-flash)
    AIChatService->>GLM_API: execute(_SimpleChatTask("hi"))
    GLM_API-->>AIChatService: Success/Failure
    AIChatService-->>AISettingsPage: AIConfigValidationResult
    AISettingsPage-->>User: Show Toast
```

**Sources:** [lib/services/ai/ai_chat_service.dart:47-92](), [lib/pages/ai/ai_settings_page.dart:80-108]()

---

## OCR and Image Billing

### Recognition Pipeline

The OCR system uses a two-stage approach: rule-based extraction with Google MLKit, followed by optional AI enhancement.

```mermaid
graph LR
    subgraph "Stage 1: Rule-based OCR"
        ImageFile["Image File"]
        MLKit["TextRecognizer<br/>Chinese Script"]
        RawText["Raw OCR Text"]
        RuleExtract["Rule-based Extraction<br/>_extractAmount()<br/>_extractNote()<br/>_extractTime()"]
        BaseResult["OcrResult<br/>(base)"]
    end
    
    subgraph "Stage 2: AI Enhancement"
        CheckEnabled["Check keyAiBillExtractionEnabled"]
        GetCategories["repo.getUsableCategories()"]
        GetAccounts["repo.getAllAccounts()"]
        AIService["AIBillService.extractBillInfo()"]
        EnhancedResult["OcrResult<br/>(AI-enhanced)"]
    end
    
    ImageFile --> MLKit
    MLKit --> RawText
    RawText --> RuleExtract
    RuleExtract --> BaseResult
    
    BaseResult --> CheckEnabled
    CheckEnabled -->|enabled| GetCategories
    GetCategories --> GetAccounts
    GetAccounts --> AIService
    AIService --> EnhancedResult
    
    CheckEnabled -->|disabled| Return["Return base result"]
```

**Sources:** [lib/services/billing/ocr_service.dart:74-263]()

### Rule-based Extraction

The `OcrService` implements sophisticated pattern matching for Chinese payment platforms (Alipay, WeChat):

**Amount Extraction Priority:**
1. Plus sign amounts (`+9.04`) - explicit income indicator
2. Platform-specific patterns (付款 ¥123.45, 实付 ¥123.45)
3. Currency symbols (¥123.45, ￥123.45)
4. Negative amounts (-14.00) - expense indicator
5. General patterns (123.45元)

**Note Extraction Patterns:**
- 收款方全称: [company name]
- 向 [name] 付款
- Company name patterns (含"公司"、"店"等)

**Time Extraction:**
- `YYYY-MM-DD HH:mm:ss`
- `YYYY年MM月DD日 HH:mm:ss`
- `MM-DD HH:mm` (uses current year)

**Sources:** [lib/services/billing/ocr_service.dart:289-519]()

### AI Enhancement Layer

When AI is enabled, the system enhances OCR results through `AIBillService`:

```mermaid
graph TB
    OcrResult["Base OcrResult<br/>amount, note, time, rawText"]
    
    subgraph "AI Enhancement (_enhanceWithAI)"
        CheckEnabled["Check keyAiBillExtractionEnabled"]
        LoadCategories["Load User Categories<br/>expense/income"]
        LoadAccounts["Load User Accounts<br/>(if enabled)"]
        InitAI["AIBillService.initialize()"]
        Extract["extractBillInfo()"]
        Merge["Merge Strategy<br/>AI priority, rules fallback"]
    end
    
    OcrResult --> CheckEnabled
    CheckEnabled -->|enabled| LoadCategories
    LoadCategories --> LoadAccounts
    LoadAccounts --> InitAI
    InitAI --> Extract
    Extract --> Merge
    
    Merge --> Enhanced["OcrResult<br/>+aiCategoryName<br/>+aiType<br/>+aiAccountName<br/>+aiEnhanced=true"]
    
    CheckEnabled -->|disabled| Return["Return base result"]
```

The AI enhancement adds:
- **Category classification** (`aiCategoryName`) matched against user's category list
- **Transaction type** (`aiType`: income/expense)
- **Account identification** (`aiAccountName`) matched against user's accounts
- **Provider tracking** (`aiProvider`: 'AI') for logging

**Sources:** [lib/services/billing/ocr_service.dart:164-263]()

### Vision Model Support

When `keyAiUseVision` is enabled, the system uses GLM Vision models to analyze the image directly:

```mermaid
graph LR
    ImageFile["Image File"]
    
    subgraph "Vision Path"
        CheckVision["Check keyAiUseVision"]
        VisionProvider["BillExtractionGLMVisionProvider<br/>glm-4.6v or glm-4v-flash"]
        VisionResult["BillInfo with image context"]
    end
    
    subgraph "Text-only Path"
        TextProvider["BillExtractionGLMProvider<br/>glm-4.6 or glm-4-flash"]
        TextResult["BillInfo from OCR text"]
    end
    
    ImageFile --> CheckVision
    CheckVision -->|enabled + imageFile| VisionProvider
    CheckVision -->|disabled| TextProvider
    
    VisionProvider --> VisionResult
    TextProvider --> TextResult
```

**Sources:** [lib/services/ai/ai_bill_service.dart:40-70](), [lib/ai/providers/bill_extraction_glm_vision_provider.dart:1-100]()

### Image Billing User Flow

```mermaid
sequenceDiagram
    participant User
    participant ImageBillingHelper
    participant ImagePicker
    participant OcrService
    participant AIBillService
    participant BillCreationService
    participant Repository
    
    User->>ImageBillingHelper: pickImageForBilling() or openCameraForBilling()
    ImageBillingHelper->>ImagePicker: pickImage(source, maxWidth: 1920)
    ImagePicker-->>ImageBillingHelper: pickedFile
    ImageBillingHelper->>OcrService: recognizePaymentImage(imageFile)
    OcrService->>OcrService: MLKit text recognition
    OcrService->>OcrService: Rule-based extraction
    OcrService->>AIBillService: extractBillInfo() [if enabled]
    AIBillService-->>OcrService: BillInfo (category, type, account)
    OcrService-->>ImageBillingHelper: OcrResult
    ImageBillingHelper->>BillCreationService: createBillTransaction()
    BillCreationService->>Repository: addTransaction()
    Repository-->>BillCreationService: transactionId
    BillCreationService-->>ImageBillingHelper: transactionId
    ImageBillingHelper-->>User: Show success toast
```

**Sources:** [lib/utils/image_billing_helper.dart:40-171]()

---

## Voice Billing

### Recording System

The voice billing system uses the `record` package to capture audio with real-time amplitude monitoring for silence detection.

```mermaid
graph TB
    subgraph "Permission Check"
        CheckPermission["Permission.microphone.status"]
        RequestPermission["Permission.microphone.request()"]
        OpenSettings["openAppSettings()"]
    end
    
    subgraph "Recording Dialog (_VoiceRecordingDialog)"
        StartRecording["recorder.start()<br/>AudioEncoder.aacLc"]
        AmplitudeMonitor["Timer.periodic(100ms)<br/>getAmplitude()"]
        SilenceDetector["Timer.periodic(100ms)<br/>Check _lastSoundTime"]
        StopRecording["recorder.stop()"]
    end
    
    subgraph "Silence Detection Logic"
        NoSpeech["No speech for 3s<br/>→ Cancel"]
        SpeechDetected["Sound > threshold<br/>→ _hasSpoken = true"]
        SilenceAfterSpeech["Silence 800ms after speech<br/>→ Auto stop"]
    end
    
    CheckPermission -->|granted| StartRecording
    CheckPermission -->|denied| RequestPermission
    CheckPermission -->|permanentlyDenied| OpenSettings
    
    StartRecording --> AmplitudeMonitor
    StartRecording --> SilenceDetector
    
    AmplitudeMonitor --> SpeechDetected
    SilenceDetector --> NoSpeech
    SilenceDetector --> SilenceAfterSpeech
    
    NoSpeech --> Cancel["Navigator.pop()"]
    SilenceAfterSpeech --> StopRecording
```

**Amplitude Normalization:**
- Raw dB range: -60 to 0
- Normalized: `(current + 60) / 60` → 0.0 to 1.0
- Sound threshold: 0.58 (≈ -25dB)
- Consecutive sounds required: 5 samples (500ms)

**Sources:** [lib/utils/voice_billing_helper.dart:138-283]()

### Speech-to-Text Pipeline

The voice billing process is split into two stages for optimal user experience:

**Stage 1: Voice to Text (Fast)**
Uses `SpeechToTextGLMProvider` with GLM-4V-Audio model to convert audio to text quickly. Results display immediately in the UI.

**Stage 2: Text to Bill (Slower)**
Uses `BillExtractionGLMProvider` with the configured text model to extract structured bill information.

```mermaid
sequenceDiagram
    participant User
    participant Dialog as _VoiceRecordingDialog
    participant Helper as VoiceBillingHelper
    participant VoiceService as VoiceBillingService
    participant STT as SpeechToTextGLMProvider
    participant BillExtract as BillExtractionGLMProvider
    participant Creation as BillCreationService
    
    User->>Helper: Click voice button
    Helper->>Dialog: Show recording dialog
    Dialog->>Dialog: Start recording with silence detection
    User->>Dialog: Speak
    Dialog->>Dialog: Detect silence (800ms)
    Dialog->>VoiceService: convertVoiceToText(audioFile)
    VoiceService->>STT: SpeechToTextTask(audioFile)
    STT-->>VoiceService: Recognized text
    VoiceService-->>Dialog: Recognized text
    Dialog->>User: Display recognized text
    Dialog->>VoiceService: extractBillFromText(text)
    VoiceService->>BillExtract: BillExtractionTask(text)
    BillExtract-->>VoiceService: BillInfo
    VoiceService-->>Dialog: BillInfo
    Dialog->>Creation: createBillTransaction()
    Creation-->>Dialog: transactionId
    Dialog->>User: Close with success toast
```

**Sources:** [lib/utils/voice_billing_helper.dart:285-396](), [lib/services/billing/voice_billing_service.dart:23-150]()

### Bill Extraction from Voice

The `VoiceBillingService` extracts structured bill information using the configured GLM text model:

```mermaid
graph LR
    RecognizedText["Recognized Text<br/>e.g., '买了杯奶茶28块'"]
    
    subgraph "extractBillFromText"
        LoadCats["Load expense/income categories<br/>getUsableCategories()"]
        LoadAccounts["Load accounts by ledger currency"]
        InitProvider["BillExtractionGLMProvider<br/>(glm-4.6 or glm-4-flash)"]
        Task["BillExtractionTask(text)"]
        Execute["FlutterAIKit.execute()"]
    end
    
    RecognizedText --> LoadCats
    LoadCats --> LoadAccounts
    LoadAccounts --> InitProvider
    InitProvider --> Task
    Task --> Execute
    
    Execute --> BillInfo["BillInfo<br/>amount: 28<br/>category: '餐饮'<br/>type: expense<br/>note: '奶茶'"]
```

**Sources:** [lib/services/billing/voice_billing_service.dart:54-110]()

---

## AI Chat Assistant

### Intent Detection

The `AIChatService` implements a simple but effective intent detection system to route messages appropriately:

```mermaid
graph TD
    UserInput["User Input Message"]
    
    CheckForce{"forceChat flag?"}
    IntentCheck["_isTransactionIntent()"]
    
    subgraph "Intent Detection Logic"
        HasAmount["RegExp: \\d+(?:\\.\\d+)?"]
        HasKeyword["Keywords: 买花消费支付付收入赚工资"]
        Result["hasAmount OR hasKeyword"]
    end
    
    TransactionPath["_handleTransaction()<br/>AIBillService.extractBillInfo()"]
    ChatPath["_handleFreeChat()<br/>ZhipuGLMProvider"]
    
    UserInput --> CheckForce
    CheckForce -->|true| ChatPath
    CheckForce -->|false| IntentCheck
    IntentCheck --> HasAmount
    IntentCheck --> HasKeyword
    HasAmount --> Result
    HasKeyword --> Result
    
    Result -->|true| TransactionPath
    Result -->|false| ChatPath
```

**Sources:** [lib/services/ai/ai_chat_service.dart:94-125](), [lib/services/ai/ai_chat_service.dart:127-137]()

### Transaction Processing via Chat

When a transaction intent is detected, the chat service delegates to `AIBillService`:

```mermaid
sequenceDiagram
    participant User
    participant AIChatService
    participant AIBillService
    participant BillCreationService
    participant Repository
    
    User->>AIChatService: "买了杯奶茶28块"
    AIChatService->>AIChatService: _isTransactionIntent() → true
    AIChatService->>AIBillService: extractBillInfo()
    AIBillService-->>AIChatService: BillInfo (amount: 28, category: '餐饮')
    AIChatService->>AIChatService: Attach ledgerId to BillInfo
    AIChatService->>BillCreationService: createBillTransaction()
    BillCreationService->>Repository: addTransaction()
    Repository-->>BillCreationService: transactionId
    BillCreationService-->>AIChatService: (transactionId, actualCategory, actualAccount)
    AIChatService-->>User: AIResponse.billCard(BillInfo, transactionId)
```

The system returns actual database category and account names (not AI-suggested names) for accurate display in the chat UI.

**Sources:** [lib/services/ai/ai_chat_service.dart:139-202]()

### Free Chat Mode

For non-transaction messages, the service uses GLM models directly:

```mermaid
graph LR
    UserMessage["User Message<br/>(no transaction intent)"]
    
    subgraph "_handleFreeChat"
        CheckAPIKey["Check keyGlmApiKey"]
        LoadModel["Load keyGlmModel<br/>(default: glm-4.6v)"]
        BuildPrompt["Build System Prompt<br/>(based on locale)"]
        Execute["ZhipuGLMProvider.execute()"]
    end
    
    UserMessage --> CheckAPIKey
    CheckAPIKey -->|missing| ErrorResponse["AIResponse.error<br/>'需要配置API Key'"]
    CheckAPIKey -->|present| LoadModel
    LoadModel --> BuildPrompt
    BuildPrompt --> Execute
    Execute --> TextResponse["AIResponse.text<br/>(conversation result)"]
```

**System Prompts:**
- **Chinese**: "你是蜜蜂记账的AI助手,主要帮助用户记账。如果用户询问统计、查询等功能,请告知暂不支持,引导用户使用记账功能。请用中文回复。"
- **English**: "You are BeeCount's AI assistant, mainly helping users with bookkeeping. If users ask about statistics, queries and other functions, please inform them that they are not supported yet and guide them to use the bookkeeping function. Please respond in English."

**Sources:** [lib/services/ai/ai_chat_service.dart:204-267]()

### Response Types

The `AIResponse` class supports three response types:

| Type | Usage | Properties |
|------|-------|------------|
| `text` | Free chat, errors | `text: String` |
| `bill_card` | Transaction success | `text, billInfo: BillInfo, transactionId: int` |
| `error` | Failures, validation | `text: String` |

**Sources:** [lib/services/ai/ai_chat_service.dart:367-397]()

---

## Auto-Screenshot Monitoring

### Service Architecture

The `AutoBillingService` provides platform-agnostic core logic for automatic screenshot processing. Platform-specific implementations (Android AccessibilityService, iOS Shortcuts) feed screenshots into this service.

```mermaid
graph TB
    subgraph "Platform Detection"
        Android["Android<br/>AccessibilityService"]
        iOS["iOS<br/>Shortcuts URL Scheme"]
    end
    
    subgraph "AutoBillingService Core"
        ProcessScreenshot["processScreenshot(imagePath)"]
        ProcessText["processText(text)"]
        
        subgraph "Duplicate Detection"
            CheckProcessed["_isProcessed(path)"]
            CheckWindow["duplicateCheckWindow: 3000ms"]
            MarkProcessed["_markAsProcessed(path)"]
        end
        
        subgraph "File Handling"
            WaitFile["Wait up to fileWaitTimeout: 2000ms"]
            CheckFile["file.exists() && file.length() > 0"]
        end
        
        subgraph "Processing"
            OCR["OcrService.recognizePaymentImage()"]
            CreateTx["_createTransaction()"]
            SaveAttachment["AttachmentService.saveAttachment()"]
        end
        
        Notify["FlutterLocalNotificationsPlugin"]
    end
    
    Android --> ProcessScreenshot
    iOS --> ProcessScreenshot
    iOS --> ProcessText
    
    ProcessScreenshot --> CheckProcessed
    CheckProcessed --> CheckWindow
    CheckWindow --> WaitFile
    WaitFile --> CheckFile
    CheckFile --> OCR
    OCR --> CreateTx
    CreateTx --> SaveAttachment
    CreateTx --> MarkProcessed
    SaveAttachment --> Notify
```

**Sources:** [lib/services/automation/auto_billing_service.dart:19-580]()

### Duplicate Prevention Strategy

The service implements multi-layer duplicate detection:

1. **Processed Screenshot Cache**: Maintains a set of processed paths in SharedPreferences, limited to 100 entries
2. **Time Window Check**: Rejects duplicate paths within 3000ms
3. **Screenshot-specific Tracking**: Uses `_processedScreenshotsKey` for persistence

**Sources:** [lib/services/automation/auto_billing_service.dart:54-82](), [lib/services/automation/auto_billing_service.dart:102-119]()

### Processing Pipeline Detail

```mermaid
sequenceDiagram
    participant Platform
    participant AutoBilling as AutoBillingService
    participant OCR as OcrService
    participant BillCreation as BillCreationService
    participant Notification
    
    Platform->>AutoBilling: processScreenshot(imagePath)
    AutoBilling->>AutoBilling: Check if already processed
    AutoBilling->>AutoBilling: Wait for file (up to 2000ms)
    AutoBilling->>Notification: Show "正在识别截图..."
    AutoBilling->>OCR: recognizePaymentImage(file, repo)
    OCR-->>AutoBilling: OcrResult (with AI enhancement)
    
    alt Amount found
        AutoBilling->>BillCreation: createBillTransaction()
        BillCreation-->>AutoBilling: transactionId
        AutoBilling->>AutoBilling: Save attachment (if enabled)
        AutoBilling->>Notification: Show "✅ 自动记账成功 ¥X.XX"
    else No amount
        AutoBilling->>Notification: Show "❌ 未识别到支付信息"
    else Numbers found but uncertain
        AutoBilling->>Notification: Show "⚠️ 识别到金额候选: [X, Y, Z]"
    end
    
    AutoBilling->>AutoBilling: Mark as processed
```

**Sources:** [lib/services/automation/auto_billing_service.dart:89-340]()

### Notification System

The service uses `flutter_local_notifications` to provide real-time feedback:

**Notification Stages:**
1. "✅ 检测到截图" → "正在等待文件写入..."
2. "正在识别截图..." → "正在分析支付信息,请稍候"
3. Success: "✅ 自动记账成功 ¥XX.XX"
4. Partial: "⚠️ 识别到金额候选: [X, Y, Z] | 请手动确认"
5. Failure: "❌ 未识别到支付信息"

**Channel Configuration:**
- Channel ID: `screenshot_ocr`
- Channel Name: `截图识别`
- Importance: High
- Priority: High

**Sources:** [lib/services/automation/auto_billing_service.dart:552-574]()

### Text Processing Mode (iOS Shortcuts)

The service supports direct text processing for iOS Shortcuts integration:

```mermaid
graph LR
    Shortcut["iOS Shortcut<br/>OCR Text"]
    ProcessText["processText(text)"]
    ParseText["OcrService.parsePaymentText()"]
    Match["CategoryMatcher.smartMatch()"]
    Create["_createTransaction()"]
    
    Shortcut --> ProcessText
    ProcessText --> ParseText
    ParseText --> Match
    Match --> Create
```

This bypasses the image file requirement and processes pre-recognized text directly.

**Sources:** [lib/services/automation/auto_billing_service.dart:342-461]()

---

## Bill Creation Service

### Unified Transaction Creation

The `BillCreationService` provides a single entry point for all AI-powered billing methods, handling category matching, account matching, and transaction type detection.

```mermaid
graph TB
    OcrResult["OcrResult<br/>(from OCR/Voice/Chat)"]
    
    subgraph "Type Detection Priority"
        AIType["1. aiType field"]
        Keywords["2. Keyword detection<br/>(转入/付款/支付)"]
        Signs["3. Sign detection<br/>(+/-)"]
        Default["4. Default to expense"]
    end
    
    subgraph "Category Matching"
        AICategory["1. AI category exact match"]
        FuzzyMatch["2. Fuzzy match (contains)"]
        RuleMatch["3. CategoryMatcher.smartMatch()"]
        Fallback["4. '其他' or last category"]
    end
    
    subgraph "Account Matching"
        AIAccount["1. AI account name match"]
        TypeMatch["2. Account type match<br/>(余额宝→支付宝)"]
        DefaultAccount["3. Default account by type"]
    end
    
    CreateTx["Repository.addTransaction()"]
    AddTags["_addBillingTypeTags()"]
    
    OcrResult --> AIType
    AIType --> AICategory
    AICategory --> AIAccount
    AIAccount --> CreateTx
    CreateTx --> AddTags
```

**Sources:** [lib/services/billing/bill_creation_service.dart:219-371]()

### Category Matching Logic

The service implements a three-tier matching strategy:

**Tier 1: AI-suggested Category (if available)**
- Exact match: `category.name == aiCategoryName`
- Fuzzy match: Name contains or is contained
- Score-based selection for multiple fuzzy matches

**Tier 2: Rule-based Matching**
- Uses `CategoryMatcher.smartMatch(merchant, fullText, categories)`
- Pattern-based merchant detection

**Tier 3: Fallback**
- Search for categories named "其他", "other", "其它", "杂项", "misc"
- Use last category in list if no "其他" found

**Sources:** [lib/services/billing/bill_creation_service.dart:21-89]()

### Account Matching with Currency Validation

Account matching ensures currency compatibility with the ledger:

```mermaid
graph TD
    CheckEnabled["Check account_feature_enabled"]
    GetLedger["Get ledger by ledgerId"]
    GetAccounts["Get all accounts"]
    FilterCurrency["Filter accounts by<br/>ledger.currency"]
    
    subgraph "Matching Priority"
        Exact["Exact name match<br/>(case-insensitive)"]
        Fuzzy["Name contains match"]
        TypeMap["Type mapping<br/>(余额宝→支付宝)"]
        DefaultAcc["Default account by type"]
    end
    
    CheckEnabled --> GetLedger
    GetLedger --> GetAccounts
    GetAccounts --> FilterCurrency
    
    FilterCurrency --> Exact
    Exact --> Fuzzy
    Fuzzy --> TypeMap
    TypeMap --> DefaultAcc
```

**Account Type Mapping:**
```
余额宝 → ['支付宝', 'alipay']
花呗 → ['支付宝', 'alipay']
微信支付/微信钱包/零钱/零钱通 → ['微信', 'wechat']
```

**Sources:** [lib/services/billing/bill_creation_service.dart:91-217]()

### Transaction Type Detection

Type detection uses a hierarchical approach:

1. **AI Type** (highest priority): `result.aiType` → 'income' or 'expense'
2. **Plus Sign**: `+123.45` → income
3. **Strong Keywords**: 
   - Income: 转入成功, 转入, 收款, 收入, 到账, 退款, 入账, 收益
   - Expense: 付款, 支付, 支出, 消费, 转出
4. **Negative Sign**: `-123.45` → expense
5. **Default**: expense (safer assumption)

**Conflict Resolution**: When both income and expense keywords present, income takes priority.

**Sources:** [lib/services/billing/bill_creation_service.dart:241-297]()

### Billing Type Tags

The service automatically adds tags to track the billing method:

| Tag Type | Constant | Description |
|----------|----------|-------------|
| Image | `billingTypeImage` | Gallery selection |
| Camera | `billingTypeCamera` | Camera capture |
| Voice | `billingTypeVoice` | Voice recording |
| AI | `billingTypeAi` | AI-enhanced recognition |

Tags are localized via `TagSeedService.getBillingTagNames()`.

**Sources:** [lib/services/billing/bill_creation_service.dart:373-403](), [lib/services/data/tag_seed_service.dart:1-150]()

---

## Provider and Strategy Configuration

### AI Constants

All AI-related SharedPreferences keys are defined in `AIConstants`:

```
keyGlmApiKey                    - Cloud API key
keyAiStrategy                   - Execution strategy
keyAiBillExtractionEnabled      - AI enhancement toggle
keyAiUseVision                  - Vision model toggle
keyGlmModel                     - Text model selection
keyGlmVisionModel               - Vision model selection
keyAiCustomPrompt               - Custom prompt template

defaultStrategy = 'cloud_first'
defaultGlmModel = 'glm-4.6'
defaultGlmVisionModel = 'glm-4.6v'
```

**Sources:** [lib/services/ai/ai_constants.dart:1-50]()

### Provider Registration Flow

```mermaid
sequenceDiagram
    participant Client
    participant AIBillService
    participant FlutterAIKit
    participant SharedPrefs
    
    Client->>AIBillService: initialize()
    AIBillService->>SharedPrefs: Load configuration
    SharedPrefs-->>AIBillService: apiKey, model, strategy, customPrompt
    
    alt API Key configured
        AIBillService->>FlutterAIKit: registerProvider(GLMProvider/GLMVisionProvider)
    end
    
    alt Local model ready
        AIBillService->>FlutterAIKit: registerProvider(TFLiteProvider)
    end
    
    AIBillService->>FlutterAIKit: setStrategy(strategy)
    AIBillService-->>Client: Initialized
    
    Client->>AIBillService: extractBillInfo(text)
    AIBillService->>FlutterAIKit: execute(BillExtractionTask)
    FlutterAIKit-->>AIBillService: AIResult<BillInfo>
```

**Sources:** [lib/services/ai/ai_bill_service.dart:18-83]()

---

## Smart Settings Integration

The AI features integrate with smart billing settings from the UI state providers:

| Provider | Key | Default | Effect |
|----------|-----|---------|--------|
| `smartBillingAutoTagsProvider` | `smartBillingAutoTags` | `true` | Auto-add billing method tags |
| `smartBillingAutoAttachmentProvider` | `smartBillingAutoAttachment` | `true` | Auto-save screenshot as attachment |

These settings control whether the system automatically:
1. Tags transactions with billing method (图片记账, AI记账, etc.)
2. Saves the source image/screenshot as a transaction attachment

**Sources:** [lib/services/automation/auto_billing_service.dart:222-256](), [lib/utils/image_billing_helper.dart:111-154](), [lib/utils/voice_billing_helper.dart:359-368]()

---

## Performance Metrics

The system logs detailed performance metrics at each stage:

```
[OCR] 文本识别: XXXms
[OCR] 规则提取: XXXms | 金额:XX 备注:XX
[OCR] AI增强: XXXms | expense 金额:XX 分类:XX 账户:XX
[OCR] 总计: XXXms
```

For auto-billing:
```
[性能] 开始OCR识别
[性能] OCR识别完成, 耗时=XXXms
[性能] 开始创建交易记录
[性能] 交易记录创建完成, 耗时=XXXms
[性能] 整个流程完成, 总耗时=XXXms
```

**Sources:** [lib/services/billing/ocr_service.dart:84-161](), [lib/services/automation/auto_billing_service.dart:97-339]()

---

