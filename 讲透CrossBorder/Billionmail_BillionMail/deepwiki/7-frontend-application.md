<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 7 Frontend Application · fetched 2026-11-17 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/frontend/src/i18n/lang/en.json](core/frontend/src/i18n/lang/en.json)
- [core/frontend/src/i18n/lang/ja.json](core/frontend/src/i18n/lang/ja.json)
- [core/frontend/src/i18n/lang/zh.json](core/frontend/src/i18n/lang/zh.json)
- [core/frontend/src/views/api/components/ApiForm.vue](core/frontend/src/views/api/components/ApiForm.vue)
- [core/frontend/src/views/api/index.vue](core/frontend/src/views/api/index.vue)
- [core/frontend/src/views/market/task/edit.vue](core/frontend/src/views/market/task/edit.vue)
- [core/public/dist/index.html](core/public/dist/index.html)

</details>



## Purpose and Scope

This document describes the Vue.js 3 single-page application (SPA) that provides the web-based management interface for BillionMail. The frontend application handles all user interactions for campaign management, contact organization, domain configuration, and system administration.

For information about the backend API endpoints that this application consumes, see [API Reference](#8). For details on authentication mechanisms, see [Authentication & Security](#3.4). For the overall system architecture context, see [System Architecture](#3).

## Application Architecture

The frontend is built as a Vue.js 3 SPA using the Composition API with TypeScript. The application is served as a static build from [core/public/dist/]() and communicates with the backend GoFrame server via REST APIs.

### Technology Stack and Build Structure

```mermaid
graph TB
    subgraph "Build Output"
        IndexHTML["index.html<br/>Main entry point"]
        VendorLibs["Vendor Libraries"]
        AppCode["Application Code"]
        I18nData["i18n Language Files"]
        StaticAssets["Static Assets"]
    end
    
    subgraph "Vendor Libraries /static/js/"
        LibAxios["lib-axios.a492ca1d.js<br/>HTTP client"]
        LibVue["lib-vue.1514baec.js<br/>Vue 3 framework"]
        LibRouter["lib-router.1d9495fc.js<br/>Vue Router"]
        Chunk7445["7445.eedfb53a.js<br/>Shared chunk"]
    end
    
    subgraph "Application Code /static/"
        IndexJS["js/index.36850275.js<br/>Main application"]
        IndexCSS["css/index.bf8a188f.css<br/>Styles"]
    end
    
    subgraph "Runtime Dependencies"
        NaiveUI["Naive UI<br/>Component library"]
        VueI18n["Vue I18n<br/>Internationalization"]
        Pinia["Pinia<br/>State management"]
    end
    
    IndexHTML --> LibVue
    IndexHTML --> LibAxios
    IndexHTML --> LibRouter
    IndexHTML --> Chunk7445
    IndexHTML --> IndexJS
    IndexHTML --> IndexCSS
    
    IndexJS --> NaiveUI
    IndexJS --> VueI18n
    IndexJS --> Pinia
    
    style IndexHTML fill:#e1f5ff,stroke:#333,stroke-width:2px
    style IndexJS fill:#fff4e1,stroke:#333,stroke-width:2px
```

The application uses code-splitting to separate vendor libraries from application code. The main entry point at [core/public/dist/index.html:1-15]() loads deferred JavaScript bundles for optimal performance.

**Sources:** [core/public/dist/index.html]()

### Application Module Structure

```mermaid
graph LR
    subgraph "View Modules /views/"
        Overview["overview/<br/>Dashboard & Stats"]
        Market["market/<br/>Campaign Management"]
        Contacts["contacts/<br/>Subscriber Management"]
        Domain["domain/<br/>Domain Configuration"]
        Mailbox["mailbox/<br/>Mailbox Management"]
        SMTP["smtp/<br/>SMTP Relay Config"]
        Settings["settings/<br/>System Settings"]
        API["api/<br/>API Configuration"]
        Template["template/<br/>Template Management"]
        Logs["logs/<br/>System Logs"]
    end
    
    subgraph "Shared Components /components/"
        BtTable["BtTable<br/>Data table wrapper"]
        BtForm["BtForm<br/>Form wrapper"]
        BtTime["BtTime<br/>Time range picker"]
        BtPreview["BtPreview<br/>Email preview"]
        BtUpload["BtUpload<br/>File upload"]
    end
    
    subgraph "Core Services /api/"
        APIModules["API Modules<br/>HTTP request handlers"]
        Interceptors["Interceptors<br/>Auth & error handling"]
    end
    
    subgraph "State /store/"
        GlobalStore["useGlobalStore<br/>App-wide state"]
        UserStore["useUserStore<br/>User session"]
    end
    
    Market --> BtTable
    Market --> BtForm
    Contacts --> BtTable
    Domain --> BtForm
    
    Overview --> APIModules
    Market --> APIModules
    Contacts --> APIModules
    
    APIModules --> Interceptors
    
    GlobalStore --> UserStore
    
    style Market fill:#e1f5ff,stroke:#333,stroke-width:2px
    style APIModules fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [core/frontend/src/views/market/task/edit.vue](), [core/frontend/src/views/api/index.vue]()

## Core Views and Components

### Campaign Management Interface

The campaign/task management system is one of the most complex modules in the frontend, handling email campaign creation, scheduling, and monitoring.

**Component: TaskEdit** ([core/frontend/src/views/market/task/edit.vue]())

This view implements the campaign creation and editing interface with a dual-pane layout:

```mermaid
graph TB
    subgraph "TaskEdit Component"
        FormPane["Left Pane: Form Editor"]
        PreviewPane["Right Pane: Live Preview"]
    end
    
    subgraph "Form Components"
        FromSelect["FromSelect<br/>Sender selection"]
        GroupSelect["GroupSelect<br/>Recipient groups"]
        TagSelect["TagSelect<br/>Tag filtering"]
        TemplateSelect["TemplateSelect<br/>Email template"]
    end
    
    subgraph "Form State"
        FormModel["Reactive Form Model"]
        ValidationRules["FormRules validation"]
    end
    
    subgraph "Preview System"
        PreviewHeader["Email headers display"]
        BtPreview["BtPreview component<br/>HTML renderer"]
        TemplateContent["Template content binding"]
    end
    
    FormPane --> FromSelect
    FormPane --> GroupSelect
    FormPane --> TagSelect
    FormPane --> TemplateSelect
    
    FormPane --> FormModel
    FormModel --> ValidationRules
    
    PreviewPane --> PreviewHeader
    PreviewPane --> BtPreview
    TemplateSelect --> TemplateContent
    TemplateContent --> BtPreview
    
    style FormPane fill:#e1f5ff,stroke:#333,stroke-width:2px
    style PreviewPane fill:#fff4e1,stroke:#333,stroke-width:2px
```

The form model at [core/frontend/src/views/market/task/edit.vue:199-215]() maintains the campaign configuration state:

| Field | Type | Purpose |
|-------|------|---------|
| `addresser` | `string \| null` | Sender email address |
| `full_name` | `string` | Display name for sender |
| `subject` | `string` | Email subject line |
| `group_id` | `number \| null` | Target recipient group |
| `template_id` | `number \| null` | Selected email template |
| `tag_ids` | `number[]` | Tag-based filtering |
| `tag_logic` | `'OR' \| 'AND' \| 'NOT'` | Tag combination logic |
| `track_open` | `0 \| 1` | Enable open tracking |
| `track_click` | `0 \| 1` | Enable click tracking |
| `unsubscribe` | `0 \| 1` | Include unsubscribe link |
| `warmup` | `0 \| 1` | Enable IP warmup limiting |
| `threads` | `number` | Concurrent sending threads |
| `start_time` | `number \| null` | Scheduled send time (Unix) |

The component implements real-time recipient counting at [core/frontend/src/views/market/task/edit.vue:355-369]() by calling `getContactTagCount` whenever group or tag filters change.

**Sources:** [core/frontend/src/views/market/task/edit.vue:1-456]()

### API Configuration Interface

The API configuration module ([core/frontend/src/views/api/index.vue]()) allows users to create and manage external API access for programmatic email sending.

```mermaid
graph TB
    subgraph "API Index View"
        Filters["Filter Controls"]
        Overview["ApiOverview<br/>Statistics display"]
        DataTable["NDataTable<br/>API list"]
    end
    
    subgraph "Table Columns"
        APIName["api_name<br/>Clickable name"]
        APIKey["ApiKey component<br/>Masked key display"]
        SendCount["send_count<br/>Total emails sent"]
        OpenRate["open_rate<br/>Percentage"]
        ClickRate["click_rate<br/>Percentage"]
        BounceRate["bounce_rate<br/>Percentage"]
        Status["active<br/>NTag component"]
        Actions["Edit/Test/Delete actions"]
    end
    
    subgraph "Modal Components"
        ApiForm["ApiForm<br/>Create/edit API"]
        ApiTest["ApiTest<br/>Test API connection"]
    end
    
    Filters --> DataTable
    Overview --> DataTable
    DataTable --> APIName
    DataTable --> APIKey
    DataTable --> SendCount
    DataTable --> OpenRate
    DataTable --> ClickRate
    DataTable --> BounceRate
    DataTable --> Status
    DataTable --> Actions
    
    Actions --> ApiForm
    Actions --> ApiTest
    
    style DataTable fill:#e1f5ff,stroke:#333,stroke-width:2px
    style ApiForm fill:#fff4e1,stroke:#333,stroke-width:2px
```

The table columns are defined using JSX rendering at [core/frontend/src/views/api/index.vue:83-184]() for dynamic content like masked API keys and action buttons.

**API Form Component** ([core/frontend/src/views/api/components/ApiForm.vue]())

The form at [core/frontend/src/views/api/components/ApiForm.vue:108-123]() configures:

- API name and authentication key
- Default sender configuration
- Email template selection
- IP whitelist restrictions
- Auto-assignment to contact groups
- Tracking and unsubscribe settings

**Sources:** [core/frontend/src/views/api/index.vue:1-264](), [core/frontend/src/views/api/components/ApiForm.vue:1-254]()

## Internationalization System

BillionMail supports four languages (English, Chinese, Japanese, Turkish) through Vue I18n with JSON-based translation files.

### Translation File Structure

```mermaid
graph TB
    subgraph "Language Files /i18n/lang/"
        EN["en.json<br/>English translations"]
        ZH["zh.json<br/>Chinese translations"]
        JA["ja.json<br/>Japanese translations"]
        TR["tr.json<br/>Turkish translations"]
    end
    
    subgraph "Translation Structure"
        Common["common<br/>Shared strings"]
        Components["components<br/>Reusable components"]
        Layout["layout<br/>Navigation & header"]
        Views["View-specific<br/>market, contacts, domain, etc"]
    end
    
    subgraph "Key Categories"
        Actions["actions<br/>Button labels"]
        Validation["validation<br/>Error messages"]
        Columns["columns<br/>Table headers"]
        Status["status<br/>State labels"]
        Loading["loading<br/>Progress messages"]
    end
    
    EN --> Common
    EN --> Components
    EN --> Layout
    EN --> Views
    
    Common --> Actions
    Views --> Validation
    Views --> Columns
    Views --> Status
    Views --> Loading
    
    style EN fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Views fill:#fff4e1,stroke:#333,stroke-width:2px
```

### Translation Key Patterns

The translation files follow a hierarchical namespacing pattern. For example, the campaign task editing interface uses keys like:

| Translation Key | Example Value (EN) | Usage Context |
|----------------|-------------------|---------------|
| `market.task.edit.addTitle` | "Add Task" | Page title when creating |
| `market.task.edit.editTitle` | "Edit Task" | Page title when editing |
| `market.task.edit.displayName` | "Display Name" | Form field label |
| `market.task.edit.validation.subjectRequired` | "Please enter mail subject" | Validation error |
| `market.task.loading.creating` | "Creating task, please wait..." | Loading message |

Components access translations using the `$t()` helper:

```typescript
// Template usage
<n-button>{{ $t('common.actions.save') }}</n-button>

// Script usage
const { t } = useI18n()
const message = t('market.task.edit.validation.displayNameRequired')
```

**Parameterized Translations**

The system supports parameter interpolation for dynamic content:

```json
{
  "market.task.edit.recipientsCount": "Send emails ({count} recipients)"
}
```

Used in templates with `i18n-t` component at [core/frontend/src/views/market/task/edit.vue:34-38]():

```vue
<i18n-t keypath="market.task.edit.recipientsCount">
  <template #count>
    <b>{{ recipientsCount }}</b>
  </template>
</i18n-t>
```

**Sources:** [core/frontend/src/i18n/lang/zh.json:1-100](), [core/frontend/src/i18n/lang/en.json:1-100](), [core/frontend/src/i18n/lang/ja.json:1-100](), [core/frontend/src/views/market/task/edit.vue:34-38]()

## State Management and Data Flow

### Global Store Pattern

The application uses Pinia for state management, with a global store referenced in components at [core/frontend/src/views/market/task/edit.vue:186]():

```typescript
const globalStore = useGlobalStore()
```

### Data Table Pattern

Most list views use the `useDataTable` composable for standardized data fetching and pagination:

```mermaid
graph LR
    subgraph "useDataTable Composable"
        TableParams["tableParams<br/>Reactive parameters"]
        TableProps["tableProps<br/>Table bindings"]
        PageProps["pageProps<br/>Pagination bindings"]
        FetchTable["fetchTable()<br/>Fetch function"]
    end
    
    subgraph "Component Usage"
        ViewComponent["View Component"]
        Filters["Filter Controls"]
        NDataTable["NDataTable component"]
        Pagination["Pagination controls"]
    end
    
    subgraph "API Layer"
        APIFunction["API function<br/>e.g. getApiList"]
        HTTPRequest["Axios request"]
    end
    
    ViewComponent --> TableParams
    Filters --> TableParams
    TableParams --> FetchTable
    FetchTable --> APIFunction
    APIFunction --> HTTPRequest
    
    TableProps --> NDataTable
    PageProps --> Pagination
    
    style FetchTable fill:#e1f5ff,stroke:#333,stroke-width:2px
    style APIFunction fill:#fff4e1,stroke:#333,stroke-width:2px
```

Example from [core/frontend/src/views/api/index.vue:186-206]():

```typescript
const { tableParams, tableProps, pageProps, fetchTable } = useDataTable<Api, ApiParams>({
  params: {
    page: 1,
    page_size: 10,
    keyword: '',
    active: -1,
    time_range: [0, 0],
  },
  immediate: false,
  fetchFn: getApiList,
  useParams: params => {
    return {
      page: params.page,
      page_size: params.page_size,
      keyword: params.keyword,
      active: params.active,
      start_time: Math.floor(params.time_range[0] / 1000),
      end_time: Math.floor(params.time_range[1] / 1000),
    }
  },
})
```

**Sources:** [core/frontend/src/views/api/index.vue:186-206](), [core/frontend/src/views/market/task/edit.vue:186]()

### Modal Management Pattern

The application uses a custom `useModal` composable for managing modal dialogs with state:

```mermaid
graph TB
    subgraph "Modal Pattern"
        UseModal["useModal composable"]
        Component["Modal Component"]
        API["Modal API"]
    end
    
    subgraph "Modal API Methods"
        Open["modalApi.open()<br/>Show modal"]
        Close["modalApi.close()<br/>Hide modal"]
        SetState["modalApi.setState()<br/>Update state"]
        GetState["modalApi.getState()<br/>Read state"]
    end
    
    subgraph "Lifecycle Hooks"
        OnChangeState["onChangeState<br/>State change handler"]
        OnConfirm["onConfirm<br/>Confirm button handler"]
    end
    
    UseModal --> Component
    UseModal --> API
    
    API --> Open
    API --> Close
    API --> SetState
    API --> GetState
    
    Component --> OnChangeState
    Component --> OnConfirm
    
    style UseModal fill:#e1f5ff,stroke:#333,stroke-width:2px
    style API fill:#fff4e1,stroke:#333,stroke-width:2px
```

Example usage from [core/frontend/src/views/api/index.vue:213-227]():

```typescript
const [FormModal, formModalApi] = useModal({
  component: ApiForm,
  state: {
    isEdit: false,
    refresh: fetchTable,
  },
})

const handleAdd = () => {
  formModalApi.setState({
    row: null,
    isEdit: false,
  })
  formModalApi.open()
}
```

The modal component accesses state through callbacks at [core/frontend/src/views/api/components/ApiForm.vue:218-241]():

```typescript
const [Modal, modalApi] = useModal({
  onChangeState: isOpen => {
    if (isOpen) {
      const state = modalApi.getState<{ isEdit: boolean; row: Api }>()
      // Populate form with row data
    } else {
      resetForm()
    }
  },
  onConfirm: async () => {
    await formRef.value?.validate()
    // Submit form
  },
})
```

**Sources:** [core/frontend/src/views/api/index.vue:213-227](), [core/frontend/src/views/api/components/ApiForm.vue:217-253]()

## API Communication Layer

### Request Architecture

```mermaid
graph TB
    subgraph "Component Layer"
        ViewComponent["Vue Component"]
        APICall["API function call"]
    end
    
    subgraph "API Module Layer /api/modules/"
        MarketAPI["market/task.ts"]
        ContactsAPI["contacts/group.ts"]
        DomainAPI["domain.ts"]
        APIAPI["api.ts"]
    end
    
    subgraph "HTTP Client Layer"
        AxiosInstance["Axios instance"]
        Interceptors["Request/Response interceptors"]
    end
    
    subgraph "Backend Server"
        HTTPServer["GoFrame HTTP Server<br/>Port 443/80"]
        Controllers["API Controllers"]
    end
    
    ViewComponent --> APICall
    APICall --> MarketAPI
    APICall --> ContactsAPI
    APICall --> DomainAPI
    APICall --> APIAPI
    
    MarketAPI --> AxiosInstance
    ContactsAPI --> AxiosInstance
    DomainAPI --> AxiosInstance
    APIAPI --> AxiosInstance
    
    AxiosInstance --> Interceptors
    Interceptors --> HTTPServer
    HTTPServer --> Controllers
    
    style ViewComponent fill:#e1f5ff,stroke:#333,stroke-width:2px
    style AxiosInstance fill:#fff4e1,stroke:#333,stroke-width:2px
    style HTTPServer fill:#ffe1e1,stroke:#333,stroke-width:2px
```

### Example API Functions

Campaign management API calls from [core/frontend/src/views/market/task/edit.vue:172]():

```typescript
import { 
  addTask, 
  getTaskDetails, 
  sendTestEmail, 
  updateTask 
} from '@/api/modules/market/task'

// Create new task
await addTask({
  addresser: form.addresser || '',
  subject: form.subject,
  group_id: form.group_id || 0,
  template_id: form.template_id || 0,
  start_time: startTime / 1000,
  // ... other parameters
})

// Fetch task details
const res = await getTaskDetails({ id: Number(id) })

// Send test email
await sendTestEmail({
  addresser: form.addresser || '',
  subject: form.subject,
  recipient: testEmail.value,
  template_id: form.template_id || 0,
})
```

API configuration calls from [core/frontend/src/views/api/index.vue:65]():

```typescript
import { deleteApi, getApiList } from '@/api/modules/api'

// Fetch API list with filters
const data = await getApiList({
  page: 1,
  page_size: 10,
  keyword: 'search term',
  active: 1,
  start_time: Math.floor(startTimestamp / 1000),
  end_time: Math.floor(endTimestamp / 1000),
})

// Delete API configuration
await deleteApi({ id: apiId })
```

**Sources:** [core/frontend/src/views/market/task/edit.vue:172](), [core/frontend/src/views/api/index.vue:65]()

## Form Validation System

### Validation Rules Definition

Forms use Naive UI's `FormRules` type for declarative validation. Example from [core/frontend/src/views/market/task/edit.vue:232-277]():

```typescript
const rules: FormRules = {
  full_name: {
    trigger: ['blur', 'input'],
    validator: () => {
      if (form.full_name === '') {
        return new Error(t('market.task.edit.validation.displayNameRequired'))
      }
      return true
    },
  },
  subject: {
    trigger: ['blur', 'input'],
    validator: () => {
      if (form.subject === '') {
        return new Error(t('market.task.edit.validation.subjectRequired'))
      }
      return true
    },
  },
  group_ids: {
    trigger: 'change',
    validator: () => {
      if (!form.group_id) {
        return new Error(t('market.task.edit.validation.recipientsRequired'))
      }
      return true
    },
  },
}
```

### Form Submission Pattern

Validation is triggered before submission at [core/frontend/src/views/market/task/edit.vue:395-406]():

```typescript
const handleSubmit = async () => {
  await formRef.value?.validate()  // Throws if validation fails
  if (!isEdit.value) {
    await addTask(getParams())
  } else {
    await updateTask({
      task_id: taskId.value,
      ...getParams(),
    })
  }
  router.push('/market/task')
}
```

**Sources:** [core/frontend/src/views/market/task/edit.vue:232-277](), [core/frontend/src/views/market/task/edit.vue:395-406]()

## Key UI Patterns and Components

### Reusable Select Components

The application includes specialized select components for domain-specific entities:

| Component | Purpose | Used In |
|-----------|---------|---------|
| `FromSelect` | Select sender email address from available mailboxes | Task editing, API config |
| `GroupSelect` | Select contact groups | Task editing, API config, subscriber import |
| `TagSelect` | Select tags for filtering | Task editing, bulk operations |
| `TemplateSelect` | Select email templates | Task editing, API config |

These components encapsulate the logic for fetching options and managing selection state.

### Time Range Picker

The `BtTime` component provides standardized time range selection with presets:

```typescript
<bt-time 
  v-model:value="tableParams.time_range" 
  default-type="last7days" 
  @change="handleRefreshData">
</bt-time>
```

Supports presets from [core/frontend/src/i18n/lang/en.json:7-11]():
- Today
- Yesterday  
- Last 7 Days
- Custom range

**Sources:** [core/frontend/src/views/market/task/edit.vue:176-179](), [core/frontend/src/views/api/components/ApiForm.vue:92-94](), [core/frontend/src/views/api/index.vue:8]()

## Responsive Layout and Styling

### Task Edit Dual-Pane Layout

The task editor uses flexbox for a responsive side-by-side layout at [core/frontend/src/views/market/task/edit.vue:459-518]():

```scss
.task-edit-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;

  .task-edit-box {
    flex: 1;
    display: flex;
    gap: 24px;
    min-height: 0;
  }

  .task-edit-form {
    flex: 1;  // Left pane
  }

  .task-preview {
    flex: 1;  // Right pane
    overflow: hidden;
  }
}
```

The preview pane dynamically adjusts height using `useElementBounding` from VueUse at [core/frontend/src/views/market/task/edit.vue:190-192]():

```typescript
const formContentRef = useTemplateRef('formContentRef')
const { height } = useElementBounding(formContentRef)
```

Applied to preview container: `:style="{ minHeight: height + 'px' }"`

**Sources:** [core/frontend/src/views/market/task/edit.vue:459-518](), [core/frontend/src/views/market/task/edit.vue:190-192]()

## Navigation and Routing

### Route Parameters

The application uses route query parameters for navigation state. Example from [core/frontend/src/views/market/task/edit.vue:422-453]():

```typescript
const route = useRoute()
const router = useRouter()

const initForm = async () => {
  const { task_id: id, type } = route.query
  if (type === 'edit') {
    taskId.value = Number(id)
    isEdit.value = true
  }
  
  // Fetch task details if editing
  if (id) {
    const res = await getTaskDetails({ id: Number(id) })
    // Populate form...
  }
}
```

### Template Creation Flow

Templates created via AI can pass parameters back to task creation at [core/frontend/src/views/market/task/edit.vue:411-420]():

```typescript
function findTemplateId(list: Template[]) {
  if (route.query.chat_id) {
    const findRes = list.find(item => item.chat_id == route.query.chat_id)
    if (findRes) {
      form.template_id = findRes.id
      form.subject = globalStore.temp_subject
      templateContent.value = findRes.html_content
    }
  }
}
```

This allows seamless flow from AI template generation to campaign creation with pre-populated subject and content.

**Sources:** [core/frontend/src/views/market/task/edit.vue:411-453]()

## Security and Authentication

### JWT Token Handling

The frontend manages JWT authentication tokens through HTTP interceptors. When users log in, access and refresh tokens are stored and automatically attached to API requests.

### SafePath Entry Point

Access to the management interface requires visiting a hidden "SafePath" URL first, after which the JWT token allows access to protected routes. This adds an additional security layer beyond standard authentication. See [Authentication & Security](#3.4) for backend implementation details.

### IP Whitelist UI

Administrators can configure IP whitelisting through the settings interface, restricting console access to specific IP addresses. The API configuration module also supports per-API IP whitelisting at [core/frontend/src/views/api/components/ApiForm.vue:51-54]():

```vue
<n-form-item :label="$t('api.form.ipWhitelist')">
  <n-input 
    v-model:value="form.ip_whitelist" 
    :placeholder="$t('api.form.ipWhitelistPlaceholder')">
  </n-input>
</n-form-item>
```

The comma-separated IP list is converted to an array before submission at [core/frontend/src/views/api/components/ApiForm.vue:210]():

```typescript
ip_whitelist: form.ip_whitelist.split(',')
```

**Sources:** [core/frontend/src/views/api/components/ApiForm.vue:51-54](), [core/frontend/src/views/api/components/ApiForm.vue:210]()

---

