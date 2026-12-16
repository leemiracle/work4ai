<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 9 Settings & Application Configuration · fetched 2026-11-19 -->

# Settings & Application Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Setting/About/index.less](chat2db-client/src/blocks/Setting/About/index.less)
- [chat2db-client/src/blocks/Setting/About/index.tsx](chat2db-client/src/blocks/Setting/About/index.tsx)
- [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx](chat2db-client/src/blocks/Setting/BaseSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx](chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx)
- [chat2db-client/src/components/BrandLogo/index.tsx](chat2db-client/src/components/BrandLogo/index.tsx)
- [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.less](chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.less)
- [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx](chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx)
- [chat2db-client/src/components/CreateDatabase/index.tsx](chat2db-client/src/components/CreateDatabase/index.tsx)
- [chat2db-client/src/components/MonacoEditor/monacoEditorConfig.ts](chat2db-client/src/components/MonacoEditor/monacoEditorConfig.ts)
- [chat2db-client/src/constants/theme.ts](chat2db-client/src/constants/theme.ts)
- [chat2db-client/src/hooks/useTheme.ts](chat2db-client/src/hooks/useTheme.ts)
- [chat2db-client/src/i18n/en-us/setting.ts](chat2db-client/src/i18n/en-us/setting.ts)
- [chat2db-client/src/i18n/index.tsx](chat2db-client/src/i18n/index.tsx)
- [chat2db-client/src/i18n/ja-jp/chat.ts](chat2db-client/src/i18n/ja-jp/chat.ts)
- [chat2db-client/src/i18n/ja-jp/common.ts](chat2db-client/src/i18n/ja-jp/common.ts)
- [chat2db-client/src/i18n/ja-jp/connection.ts](chat2db-client/src/i18n/ja-jp/connection.ts)
- [chat2db-client/src/i18n/ja-jp/dashboard.ts](chat2db-client/src/i18n/ja-jp/dashboard.ts)
- [chat2db-client/src/i18n/ja-jp/editTable.ts](chat2db-client/src/i18n/ja-jp/editTable.ts)
- [chat2db-client/src/i18n/ja-jp/editTableData.ts](chat2db-client/src/i18n/ja-jp/editTableData.ts)
- [chat2db-client/src/i18n/zh-cn/setting.ts](chat2db-client/src/i18n/zh-cn/setting.ts)
- [chat2db-client/src/pages/main/workspace/components/OperationLine/index.tsx](chat2db-client/src/pages/main/workspace/components/OperationLine/index.tsx)
- [chat2db-client/src/service/config.ts](chat2db-client/src/service/config.ts)
- [chat2db-client/src/theme/custom/darkDimmed.less](chat2db-client/src/theme/custom/darkDimmed.less)
- [chat2db-client/src/utils/localStorage.ts](chat2db-client/src/utils/localStorage.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Team.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Team.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/UserServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/UserServiceImpl.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/log/EasyLogSink.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/log/EasyLogSink.java)
- [chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml](chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-release.yml](chat2db-server/chat2db-server-start/src/main/resources/application-release.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-test.yml](chat2db-server/chat2db-server-start/src/main/resources/application-test.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application.yml](chat2db-server/chat2db-server-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest2.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest2.java)
- [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java](chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/LogUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/LogUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/request/TeamCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/request/TeamCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java)

</details>



Chat2DB provides a comprehensive configuration system spanning the React frontend and Spring Boot backend. This system handles UI personalization (theming, language), AI provider credentials, application-level environment profiles, and internationalization.

## Frontend Configuration & Persistence

The frontend manages user preferences through the `Setting` modal and persists them using `localStorage` for immediate client-side application upon reload.

### Theme and Language Management
Themes (`Light`, `Dark`, `Dark2`) and Languages (`en-us`, `zh-cn`, etc.) are managed via utility functions in `localStorage.ts`. When a user updates these in the `BaseSetting` block, the changes are written to `localStorage` and applied globally via CSS variables or the i18n provider.

| Preference | Key | Types / Options |
| :--- | :--- | :--- |
| Language | `lang` | `en-us`, `zh-cn`, `tr-tr`, `ja-jp` |
| Theme | `theme` | `light`, `dark`, `darkDimmed` |
| Primary Color | `primary-color` | `blue`, `green`, `violet` |

**Key Entities:**
- **`getLang` / `setLang`**: Retrieves or updates the application language [chat2db-client/src/utils/localStorage.ts:5-11]().
- **`getTheme` / `setTheme`**: Manages the visual theme mode [chat2db-client/src/utils/localStorage.ts:13-25]().
- **`BaseSetting`**: The UI component for toggling these values [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx]().

### AI Provider Configuration
The `AISetting` block allows users to configure multiple AI sources. The frontend communicates with the backend `ConfigController` to persist these credentials (API Keys, Hosts) into the system database.

**AI Configuration Flow:**
1. User selects an `AiSqlSourceEnum` (e.g., OPENAI, CHAT2DBAI).
2. User enters credentials in the provider-specific form.
3. Frontend calls `configService.addChatGptSystemConfig` [chat2db-client/src/service/config.ts]().
4. Backend `ConfigController` routes the request based on the provider type to specific save methods like `saveOpenAIConfig` or `saveChat2dbAIConfig` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:64-108]().

### Configuration Data Flow
The following diagram illustrates how configuration moves from the UI to the backend persistence layer.

**UI to Persistence Mapping**
```mermaid
graph TD
    subgraph "Frontend (chat2db-client)"
        A["BaseSetting.tsx"] -- "setLang()" --> B["localStorage"]
        C["AISetting.tsx"] -- "configService.addChatGptSystemConfig()" --> D["ConfigService.ts"]
    end

    subgraph "Backend (chat2db-server)"
        D -- "POST /api/config/system_config/ai" --> E["ConfigController.java"]
        E -- "createOrUpdate()" --> F["ConfigService (Domain)"]
        F -- "MyBatis Mapper" --> G[("H2/Meta Database")]
    end

    subgraph "AI Clients"
        E -- "OpenAIClient.refresh()" --> H["OpenAIClient.java"]
        E -- "Chat2dbAIClient.refresh()" --> I["Chat2dbAIClient.java"]
    end
```
**Sources:** [chat2db-client/src/utils/localStorage.ts:5-25](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:64-108](), [chat2db-client/src/service/config.ts]().

---

## Backend Application Configuration

The backend uses Spring Boot profiles and standard `.yml` files to manage environment-specific settings.

### Application Profiles
Chat2DB defines three primary profiles:
- **`dev`**: Used for local development, typically points to local H2 instances and enables debug logging [chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml]().
- **`test`**: Configured for integration testing environments [chat2db-server/chat2db-server-start/src/main/resources/application-test.yml]().
- **`release`**: Optimized for production deployment [chat2db-server/chat2db-server-start/src/main/resources/application-release.yml]().

The active profile is controlled in the main `application.yml` via `spring.profiles.active` [chat2db-server/chat2db-server-start/src/main/resources/application.yml:4]().

### Global Properties
The `Chat2dbProperties` class maps configurations from the `chat2db` prefix in YAML files, such as gateway URLs for AI services [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java]().

---

## Internationalization (i18n)

Chat2DB implements a dual-layer i18n system for the frontend UI and backend error messages.

### Frontend i18n
The frontend uses a key-based system defined in `chat2db-client/src/i18n/`.
- **Definition**: Files like `en-us/setting.ts` map keys like `setting.title.aiSource` to localized strings [chat2db-client/src/i18n/en-us/setting.ts:18]().
- **Usage**: The `i18n()` function is used within React components to retrieve strings based on the current `localStorage` language setting [chat2db-client/src/blocks/Setting/About/index.tsx:3]().

### Backend i18n
The backend uses Spring's `MessageSource` mechanism with properties files located in `src/main/resources/i18n/`.
- **Files**: `messages.properties` (default), `messages_zh_CN.properties`, `messages_en_US.properties`.
- **Utility**: `I18nUtils.getMessage(key)` is used to fetch localized strings for exceptions and logs [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java]().
- **Configuration**: The basename is set to `i18n/messages` with UTF-8 encoding in the main YAML [chat2db-server/chat2db-server-start/src/main/resources/application.yml:8-11]().

**Backend i18n Key Examples:**
| Key | English Value | Chinese Value |
| :--- | :--- | :--- |
| `common.systemError` | An exception occurs... | 系统发生异常... |
| `connection.error` | Connection failed... | 数据库链接异常... |
| `settings.permissionDeniedForAiConfig` | Please contact admin... | 请联系管理员... |

**Sources:** [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties](), [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties](), [chat2db-client/src/i18n/en-us/setting.ts]().

---

## Update Detection & About Modal

The `About` and `UpdateDetection` components manage application versioning and lifecycle.

### Versioning Logic
- **Current Version**: Stored in the `__APP_VERSION__` global constant.
- **Check Update**: The `UpdateDetection` component calls `configService.getLatestVersion` to compare the local version with the remote version using `compareVersion` [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx:51-71]().
- **Persistence**: The last acknowledged version is stored in `localStorage` under `last-latest-version` to prevent redundant notifications [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx:74-80]().

### Update States
The system tracks the update lifecycle via `UpdatedStatusEnum`:
- `NOT_UPDATED`: Initial state.
- `UPDATING`: Download in progress.
- `UPDATED`: Download complete, pending restart.
- `TIMEOUT` / `UPDATE_FAILED`: Error states.

**Update Management Flow**
```mermaid
graph LR
    subgraph "UpdateDetection.tsx"
        V1["checkUpdate()"] -- "compareVersion" --> V2{"needUpdate?"}
        V2 -- "Yes" --> V3["openNotificationManual()"]
        V2 -- "Auto" --> V4["openDownload()"]
    end

    subgraph "About/index.tsx"
        V5["restartApp()"] -- "electronApi.quitApp()" --> V6["Electron Main Process"]
    end

    V4 -- "Poll Status" --> V7["isUpdateSuccess()"]
    V7 -- "Success" --> V5
```
**Sources:** [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx:10-21](), [chat2db-client/src/blocks/Setting/About/index.tsx:46-48]().

---

## ConfigService (Backend Service)

The `ConfigService` is the central domain service for managing system-wide settings stored in the database.

- **`createOrUpdate`**: Takes a `SystemConfigParam` (code and content) and persists it. This is used for everything from AI keys to proxy settings [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:48-56]().
- **AI Specific Logic**: When AI configurations are updated, the service triggers a `refresh()` on the corresponding AI client (e.g., `OpenAIClient.refresh()`) to re-initialize the HTTP clients with new credentials [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:146]().

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:42-165]().

---

