<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 8 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- messages/en.json
- messages/ja.json
- messages/ko.json
- messages/zh.json
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/components/editor/script-editor.tsx
- src/lib/pipeline/script-outline.ts
- src/proxy.ts

</details>



The AI Comic Builder utilizes a robust internationalization (i18n) framework to support multiple languages across the user interface and AI generation pipelines. The system is built on `next-intl`, providing localized routing, server-side message resolution, and client-side hooks.

## i18n System Architecture

The application implements a localized routing strategy where the locale is a required segment of the URL path (e.g., `/en/dashboard`, `/zh/project/123`).

### Core Integration

The integration involves several layers of the Next.js stack:
1.  **Middleware**: `src/proxy.ts` uses `next-intl/middleware` to handle locale detection and redirection [src/proxy.ts:7-10]().
2.  **Configuration**: `next.config.ts` is wrapped with `createNextIntlPlugin` to enable the i18n build-time features [next.config.ts:5-15]().
3.  **Layout**: The root `LocaleLayout` wraps the application in a `NextIntlClientProvider`, injecting the messages for the active locale [src/app/[locale]/layout.tsx:58-61]().

### Data Flow Diagram

The following diagram illustrates how a request is localized and how translations are served to the components.

**i18n Request & Message Resolution**
```mermaid
graph TD
    subgraph "Request Layer"
        A["HTTP Request"] --> B["proxy.ts (Middleware)"]
        B --> C["intlMiddleware(routing)"]
    end

    subgraph "Next.js App Router"
        C --> D["[locale] Layout"]
        D --> E["getMessages()"]
        E --> F["src/i18n/request.ts"]
    end

    subgraph "Message Files"
        F --> G["messages/en.json"]
        F --> H["messages/zh.json"]
        F --> I["messages/ja.json"]
        F --> J["messages/ko.json"]
    end

    subgraph "Component Layer"
        D --> K["NextIntlClientProvider"]
        K --> L["Client Components (useTranslations)"]
        D --> M["Server Components (getTranslations)"]
    end
```
**Sources:** [src/proxy.ts:7-10](), [src/app/[locale]/layout.tsx:33-65](), [next.config.ts:5-15]()

---

## Locale Resource Files

The system supports four primary languages. Each language is defined in a JSON file within the `/messages` directory.

| Locale | Language | File Path | Key Features |
| :--- | :--- | :--- | :--- |
| `en` | English | `messages/en.json` | Primary development language. |
| `zh` | Chinese (Simplified) | `messages/zh.json` | Native support for CJK characters in UI and subtitles. |
| `ja` | Japanese | `messages/ja.json` | Localized terminology for "Storyboards" and "Turnarounds". |
| `ko` | Korean | `messages/ko.json` | Full translation of project and character management. |

### Nested Key Schema

The message files follow a strictly nested schema to organize UI strings by domain:
*   `common`: Global actions (`save`, `delete`, `loading`) [messages/en.json:2-22]().
*   `dashboard`: Project listing and creation [messages/en.json:23-34]().
*   `project`: Script editor, workflow steps, and generation modes [messages/en.json:35-100]().
*   `character`: Character extraction, turnaround generation, and relations [messages/en.json:101-128]().
*   `shot`: Storyboard details, camera directions, and optimization [messages/en.json:130-189]().
*   `episode`: Episode management and video merging [messages/en.json:199-231]().

**Sources:** [messages/en.json:1-231](), [messages/zh.json:1-231](), [messages/ja.json:1-231](), [messages/ko.json:1-231]()

---

## Language Rules in AI Prompts

Beyond the UI, the system manages language in the AI generation pipeline. This ensures that even if the UI is in English, the AI can be instructed to generate content (like scripts or image prompts) in specific languages or formats.

### Prompt Resolution and i18n

The `resolvePrompt` utility is used in pipeline handlers (e.g., `handleScriptOutline`) to fetch the appropriate prompt template [src/lib/pipeline/script-outline.ts:20-23](). While the system prompts themselves are often stored in English or Chinese to maintain model performance, the `languageRules` within the `PROMPT_REGISTRY` slots allow for dynamic language constraints.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["User Locale: 'ja'"]
        L2["UI Label: 'Generate Script'"]
        L3["AI Instruction: 'Write in Japanese'"]
    end

    subgraph "Code Entity Space"
        L1 --> R1["routing.locales"]
        L2 --> R2["messages/ja.json: project.generateScript"]
        L3 --> R3["PROMPT_REGISTRY: script_generate"]
    end

    R1 --> S1["src/i18n/routing.ts"]
    R2 --> S2["useTranslations() Hook"]
    R3 --> S3["resolvePrompt() Function"]
```
**Sources:** [src/lib/pipeline/script-outline.ts:20-26](), [src/components/editor/script-editor.tsx:18-19](), [messages/ja.json:45]()

---

## Implementation Details

### Client-Side Usage
In React components, the `useTranslations` hook is used to access localized strings. For example, in the `ScriptEditor`, it is used for button labels and toast notifications [src/components/editor/script-editor.tsx:18-135]().

### Server-Side Usage
In API routes or Server Components, `getMessages` and `getTranslations` are used to retrieve locale-specific data [src/app/[locale]/layout.tsx:2-46]().

### Language-Specific Assets
During the video assembly stage, the system ensures that CJK (Chinese, Japanese, Korean) fonts are correctly mapped for burning subtitles into the final MP4 file, preventing "tofu" characters in the output.

---

## Adding a New Locale

To add support for a new language (e.g., French - `fr`):

1.  **Register Locale**: Add `fr` to the `locales` array in `src/i18n/routing.ts`.
2.  **Create Message File**: Create `messages/fr.json` by copying `messages/en.json` and translating the values.
3.  **Update Type Definitions**: If using TypeScript strict mode for locales, ensure the `locale` parameter in `LocaleLayout` includes the new string [src/app/[locale]/layout.tsx:42]().
4.  **Font Support**: If the language requires specific glyphs not covered by standard sans-serif fonts, update the Dockerfile or the FFmpeg assembly logic to include the necessary `.ttf` files.

**Sources:** [src/i18n/routing.ts:3](), [src/app/[locale]/layout.tsx:42](), [messages/en.json:1-20]()

---

