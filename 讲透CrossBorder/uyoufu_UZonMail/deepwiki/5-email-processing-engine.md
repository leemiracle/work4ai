<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 5 Email Processing Engine · fetched 2026-11-17 -->

# Email Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Models/SendingItemPreview.cs](backend-src/Plugins/UZonMailCorePlugin/Controllers/Emails/Models/SendingItemPreview.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailVariableHelper.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs](backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/Interfaces/IVariableResolver.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs)
- [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs](backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs)
- [ui-src/src/api/emailBox.ts](ui-src/src/api/emailBox.ts)
- [ui-src/src/api/emailGroup.ts](ui-src/src/api/emailGroup.ts)
- [ui-src/src/api/pro/emailVerify.ts](ui-src/src/api/pro/emailVerify.ts)
- [ui-src/src/components/popupDialog/LowCodeForm.vue](ui-src/src/components/popupDialog/LowCodeForm.vue)
- [ui-src/src/components/popupDialog/types.ts](ui-src/src/components/popupDialog/types.ts)
- [ui-src/src/components/statusChip/StatusChip.vue](ui-src/src/components/statusChip/StatusChip.vue)
- [ui-src/src/i18n/locales/en-US.ts](ui-src/src/i18n/locales/en-US.ts)
- [ui-src/src/i18n/locales/zh-CN.ts](ui-src/src/i18n/locales/zh-CN.ts)
- [ui-src/src/pages/emailCrawler/crawlerTask/compositions/useHeaderFunctions.ts](ui-src/src/pages/emailCrawler/crawlerTask/compositions/useHeaderFunctions.ts)
- [ui-src/src/pages/emailManager/inbox/headerFunctions.ts](ui-src/src/pages/emailManager/inbox/headerFunctions.ts)
- [ui-src/src/pages/emailManager/outbox/contextMenu.ts](ui-src/src/pages/emailManager/outbox/contextMenu.ts)
- [ui-src/src/pages/emailManager/outbox/headerFunctions.ts](ui-src/src/pages/emailManager/outbox/headerFunctions.ts)
- [ui-src/src/pages/emailManager/outbox/outboxManager.vue](ui-src/src/pages/emailManager/outbox/outboxManager.vue)
- [ui-src/src/signalR/signalR.ts](ui-src/src/signalR/signalR.ts)
- [ui-src/src/utils/encrypt.ts](ui-src/src/utils/encrypt.ts)

</details>



## Purpose and Scope

The Email Processing Engine is the core system responsible for managing email sending operations in UZonMail. It handles the complete email lifecycle from account management and content preparation to delivery and tracking. The engine processes both individual emails and batch sending campaigns through a sophisticated pipeline that includes template processing, variable resolution, and multi-threaded delivery mechanisms.

This document covers the email processing pipeline, account management, template systems, and delivery mechanisms. For information about the broader system architecture, see [System Architecture](#2). For details about the user interface components, see [Frontend Application](#4).

## Email Processing Architecture

The email processing engine follows a multi-layered architecture with clear separation between management interfaces, processing logic, and delivery mechanisms:

```mermaid
graph TB
    subgraph "Management Layer"
        OutboxManager["OutboxManager<br/>headerFunctions.ts<br/>contextMenu.ts"]
        InboxManager["InboxManager<br/>headerFunctions.ts"]
        TemplateManager["TemplateManager<br/>Content Templates"]
    end
    
    subgraph "API Layer"
        EmailBoxAPI["EmailBoxAPI<br/>/email-box/*<br/>emailBox.ts"]
        EmailGroupAPI["EmailGroupAPI<br/>/email-group/*<br/>emailGroup.ts"]
        ValidationAPI["ValidationAPI<br/>/outlook-authorization/*"]
    end
    
    subgraph "Processing Core"
        SendItemMeta["SendItemMeta<br/>SendCore/WaitList/<br/>SendItemMeta.cs"]
        GroupTask["GroupTask<br/>SendCore/WaitList/<br/>GroupTask.cs"]
        EmailDecorator["EmailContentDecorateService<br/>EmailDecorator/<br/>EmailContentDecorateService.cs"]
    end
    
    subgraph "Delivery Layer"
        SMTPSender["SMTP Sender<br/>Traditional Email"]
        GraphSender["Microsoft Graph<br/>OAuth2 Integration"]
        ProxyManager["ProxyManager<br/>Dynamic Proxy System"]
    end
    
    subgraph "Storage Layer"
        SqlContext["SqlContext<br/>Entity Framework"]
        RedisCache["Redis Cache<br/>SMTP Connections"]
        FileStorage["File Storage<br/>Attachments"]
    end
    
    OutboxManager --> EmailBoxAPI
    InboxManager --> EmailBoxAPI
    TemplateManager --> EmailBoxAPI
    
    EmailBoxAPI --> SendItemMeta
    EmailGroupAPI --> GroupTask
    ValidationAPI --> SMTPSender
    
    SendItemMeta --> EmailDecorator
    GroupTask --> SendItemMeta
    EmailDecorator --> SMTPSender
    EmailDecorator --> GraphSender
    
    SMTPSender --> ProxyManager
    GraphSender --> ProxyManager
    
    SendItemMeta --> SqlContext
    GroupTask --> SqlContext
    ProxyManager --> RedisCache
    SendItemMeta --> FileStorage
```

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:1-403](), [ui-src/src/pages/emailManager/outbox/contextMenu.ts:1-241](), [ui-src/src/api/emailBox.ts:1-255](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:1-365](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:1-555]()

## Email Processing Pipeline

The email processing pipeline transforms raw email data through multiple stages before delivery:

```mermaid
graph LR
    subgraph "Input Stage"
        EmailData["Email Data<br/>SendingItem"]
        Template["Template<br/>Content + Variables"]
        Outbox["Outbox<br/>SMTP Configuration"]
        Inbox["Inbox<br/>Recipients"]
    end
    
    subgraph "Processing Stage"
        SendItemMeta["SendItemMeta<br/>Metadata Container"]
        VariableResolver["FieldsDecorator<br/>Variable Resolution"]
        ContentDecorator["EmailContentDecorateService<br/>Content Processing"]
        AttachmentResolver["ResolveAttachments<br/>File Processing"]
    end
    
    subgraph "Validation Stage"
        DataValidator["Validate()<br/>Data Validation"]
        OutboxValidator["validateOutbox()<br/>SMTP Validation"]
        ProxyValidator["ProxyManager<br/>Proxy Validation"]
    end
    
    subgraph "Delivery Stage"
        SendingEngine["Multi-threaded<br/>Sending Engine"]
        DeliveryMethods["SMTP/Graph<br/>Delivery Methods"]
        StatusTracking["SignalR<br/>Status Updates"]
    end
    
    EmailData --> SendItemMeta
    Template --> SendItemMeta
    Outbox --> SendItemMeta
    Inbox --> SendItemMeta
    
    SendItemMeta --> VariableResolver
    VariableResolver --> ContentDecorator
    ContentDecorator --> AttachmentResolver
    
    AttachmentResolver --> DataValidator
    DataValidator --> OutboxValidator
    OutboxValidator --> ProxyValidator
    
    ProxyValidator --> SendingEngine
    SendingEngine --> DeliveryMethods
    DeliveryMethods --> StatusTracking
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:180-196](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs:1-48](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs:1-42]()

## Key Components

### SendItemMeta Class

The `SendItemMeta` class serves as the central metadata container for email processing operations:

| Property | Type | Description |
|----------|------|-------------|
| `SendingItemId` | `long` | Unique identifier for the sending item |
| `OutboxId` | `long` | Associated outbox identifier |
| `TriedCount` | `int` | Number of delivery attempts |
| `Status` | `SendItemMetaStatus` | Current processing status |
| `HtmlBody` | `string` | Processed HTML content |
| `Subject` | `string` | Email subject with variables resolved |
| `Attachments` | `List<FileInfo>` | File attachments |
| `AvailableProxyIds` | `List<long>` | Available proxy configurations |

The class implements comprehensive validation through the `Validate()` method that checks outbox configuration, recipient data, and content validity.

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/SendItemMeta.cs:22-365]()

### GroupTask Processing

The `GroupTask` class manages batch email sending operations:

```mermaid
graph TD
    subgraph "GroupTask Lifecycle"
        Create["Create(SendingContext)<br/>Static Factory Method"]
        InitSendingGroup["InitSendingGroup()<br/>Load Configuration"]
        InitSendingItems["InitSendingItems()<br/>Load Email Data"]
        GetEmailItem["GetEmailItem()<br/>Process Individual Items"]
        MatchEmailItem["MatchEmailItem()<br/>Route to Outbox"]
    end
    
    subgraph "Dependencies"
        SendingGroup["SendingGroup<br/>Configuration Data"]
        OutboxesPoolList["OutboxesPoolList<br/>Available Outboxes"]
        UsableTemplateList["UsableTemplateList<br/>Template Repository"]
        SendingItemMetaList["SendingItemMetaList<br/>Item Queue"]
    end
    
    Create --> InitSendingGroup
    InitSendingGroup --> InitSendingItems
    InitSendingItems --> GetEmailItem
    GetEmailItem --> MatchEmailItem
    
    InitSendingGroup --> SendingGroup
    InitSendingGroup --> OutboxesPoolList
    InitSendingGroup --> UsableTemplateList
    InitSendingItems --> SendingItemMetaList
```

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:48-57](), [backend-src/Plugins/UZonMailCorePlugin/Services/SendCore/WaitList/GroupTask.cs:116-166]()

### Email Content Decoration

The email content decoration system processes templates and variables:

| Component | Purpose | Order |
|-----------|---------|--------|
| `FieldsDecorator` | Variable substitution using `{{variable}}` syntax | -1 |
| `EmailContentDecorateService` | Orchestrates decoration pipeline | N/A |
| `IVariableResolver` | Interface for variable resolution | Configurable |
| `IContentDecroator` | Interface for content processing | Configurable |

The decoration process follows these steps:
1. Extract variables using `EmailVariableHelper.GetAllVariableNames()`
2. Replace variables with values from `SendingItemExcelData`
3. Apply content decorators in order
4. Return processed content

Sources: [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/FieldsDecorator.cs:1-42](), [backend-src/Plugins/UZonMailCorePlugin/Services/EmailDecorator/EmailContentDecorateService.cs:1-48]()

## Outbox Management Interface

The outbox management system provides comprehensive CRUD operations for email sending accounts:

### Core Functions

| Function | File | Purpose |
|----------|------|---------|
| `onNewOutboxClick()` | headerFunctions.ts:261-303 | Create new outbox with SMTP configuration |
| `onExportOutboxTemplateClick()` | headerFunctions.ts:306-339 | Export Excel template for bulk import |
| `onImportOutboxFromExcelClicked()` | headerFunctions.ts:342-395 | Import outboxes from Excel file |
| `onUpdateOutbox()` | contextMenu.ts:115-178 | Update existing outbox configuration |
| `onValidateOutbox()` | contextMenu.ts:180-207 | Validate SMTP connection |

### Outbox Configuration Fields

The outbox configuration includes these required fields:

```typescript
interface IOutbox {
  email: string;           // SMTP email address
  smtpHost: string;        // SMTP server address
  smtpPort: number;        // SMTP server port
  userName?: string;       // SMTP username
  password: string;        // Encrypted SMTP password
  enableSSL: boolean;      // SSL/TLS encryption
  proxyId?: number;        // Associated proxy ID
  replyToEmails?: string;  // Reply-to addresses
}
```

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:34-130](), [ui-src/src/api/emailBox.ts:37-53]()

### Outlook Integration

The system provides specialized handling for Outlook accounts through OAuth2 delegation:

```mermaid
graph LR
    subgraph "Outlook Authorization Flow"
        DetectOutlook["Detect @outlook.com<br/>Email Address"]
        CheckPassword["Check Password Length<br/>< 80 characters"]
        StartAuth["startOutlookDelegateAuthorization<br/>API Call"]
        PopupWindow["Authorization Popup<br/>OAuth2 Flow"]
        TokenExchange["Token Exchange<br/>RefreshToken Storage"]
    end
    
    DetectOutlook --> CheckPassword
    CheckPassword --> StartAuth
    StartAuth --> PopupWindow
    PopupWindow --> TokenExchange
```

Sources: [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:198-248](), [ui-src/src/api/emailBox.ts:90-93]()

## Inbox Management

The inbox management system handles recipient lists and email targeting:

### Inbox Configuration

| Field | Type | Description |
|-------|------|-------------|
| `email` | `string` | Recipient email address |
| `name` | `string` | Recipient display name |
| `minInboxCooldownHours` | `number` | Minimum hours between emails |
| `description` | `string` | Optional description |

### Management Operations

The inbox management provides these operations:
- `onNewInboxClick()` - Create individual inbox entries
- `onExportInboxTemplateClick()` - Export Excel template
- `onImportInboxClick()` - Bulk import from Excel with validation

Sources: [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:17-42](), [ui-src/src/pages/emailManager/inbox/headerFunctions.ts:83-186]()

## Status Tracking and Validation

The system provides comprehensive status tracking through multiple mechanisms:

### Status Types

| Status | Component | Color | Description |
|--------|-----------|--------|-------------|
| `Unverified` | OutboxStatus | negative | Not tested |
| `Valid` | OutboxStatus | positive | SMTP connection verified |
| `Invalid` | OutboxStatus | negative | SMTP connection failed |
| `Sending` | SendingItemStatus | secondary | Currently processing |
| `Success` | SendingItemStatus | positive | Successfully delivered |
| `Failed` | SendingItemStatus | negative | Delivery failed |

### Real-time Updates

The system uses SignalR for real-time status updates:
- `SendingItemStatusChanged` - Individual email status
- `SendingGroupProgressChanged` - Batch progress updates
- `OutboxValidationResult` - SMTP validation results

Sources: [ui-src/src/components/statusChip/StatusChip.vue:15-45](), [ui-src/src/signalR/signalR.ts:20-74](), [ui-src/src/api/emailBox.ts:17-32]()

## Security and Encryption

The email processing engine implements multiple security measures:

### Password Encryption

SMTP passwords are encrypted using AES encryption:
- Key derivation from user password using MD5
- 16-byte IV generation for encryption
- Storage of encrypted passwords in database
- Decryption only during sending operations

### User Encryption Keys

The system maintains user-specific encryption keys:
- `smtpPasswordSecretKeys` - Array of encryption keys
- `userEncryptKeys` - User-specific key/IV pairs
- Key synchronization through SignalR connections

Sources: [ui-src/src/utils/encrypt.ts:10-32](), [ui-src/src/utils/encrypt.ts:41-60](), [ui-src/src/pages/emailManager/outbox/headerFunctions.ts:25-27]()

---

