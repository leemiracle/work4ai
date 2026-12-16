<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 4 Web UI · fetched 2026-11-19 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/static/css/main.css](libretranslate/static/css/main.css)
- [libretranslate/templates/app.js.template](libretranslate/templates/app.js.template)
- [libretranslate/templates/index.html](libretranslate/templates/index.html)

</details>



The LibreTranslate Web UI is a browser-based interface for the translation API, implemented as a single-page application using Vue.js 2.x. It is served from [libretranslate/templates/index.html]() and controlled by the JavaScript application in [libretranslate/templates/app.js.template]().

## Overview

The Web UI provides both text and file translation through a Vue.js application that communicates with the backend REST API. The interface supports theme switching, internationalization, and responsive design.

**Component Architecture**

```mermaid
flowchart TB
    subgraph "index.html"
        HTMLTemplate["HTML Template<br/>(Jinja2)"]
        Nav["nav element<br/>lines 49-120"]
        Main["main#app<br/>lines 122-341"]
        Footer["footer.page-footer<br/>lines 343-358"]
    end
    
    subgraph "app.js.template"
        VueApp["Vue instance<br/>lines 9-466"]
        VueData["data properties<br/>lines 12-45"]
        VueMethods["methods object<br/>lines 191-465"]
        VueComputed["computed properties<br/>lines 132-181"]
    end
    
    subgraph "Backend Endpoints"
        FrontendSettings["/frontend/settings"]
        Languages["/languages"]
        Translate["/translate"]
        TranslateFile["/translate_file"]
        Suggest["/suggest"]
    end
    
    subgraph "Static Assets"
        MainCSS["main.css"]
        MaterializeCSS["materialize.min.css"]
        VueJS["vue@2.js"]
        PrismJS["prism.min.js"]
    end
    
    HTMLTemplate -->|"includes"| Nav
    HTMLTemplate -->|"includes"| Main
    HTMLTemplate -->|"includes"| Footer
    HTMLTemplate -->|"loads"| VueJS
    HTMLTemplate -->|"loads"| MainCSS
    
    VueApp -->|"mounts to"| Main
    VueApp -->|"contains"| VueData
    VueApp -->|"contains"| VueMethods
    VueApp -->|"contains"| VueComputed
    
    VueMethods -->|"XHR to"| FrontendSettings
    VueMethods -->|"XHR to"| Languages
    VueMethods -->|"XHR to"| Translate
    VueMethods -->|"XHR to"| TranslateFile
    VueMethods -->|"XHR to"| Suggest
```

Sources: [libretranslate/templates/index.html:1-370](), [libretranslate/templates/app.js.template:9-466]()

## Technical Architecture

The Web UI consists of three layers:

1. **[index.html]()** - Jinja2 template rendered by Flask, provides static structure and server-side variables
2. **[app.js.template]()** - Vue.js application template compiled at runtime, handles client-side logic
3. **[main.css]()** - CSS with CSS variables for theming support

**Translation Request Flow**

```mermaid
sequenceDiagram
    participant User
    participant textarea1["textarea#textarea1<br/>(input)"]
    participant VueApp["Vue app instance"]
    participant handleInput["handleInput()<br/>lines 227-302"]
    participant XMLHttpRequest["XMLHttpRequest<br/>line 254"]
    participant TranslateAPI["/translate endpoint"]
    participant textarea2["textarea#textarea2<br/>(output)"]
    
    User->>textarea1: "Types text"
    textarea1->>VueApp: "@input event"
    VueApp->>handleInput: "Trigger with 500ms debounce"
    handleInput->>VueApp: "Set loadingTranslation = true"
    handleInput->>XMLHttpRequest: "Create new request"
    XMLHttpRequest->>XMLHttpRequest: "Append FormData:<br/>q, source, target, format, api_key"
    XMLHttpRequest->>TranslateAPI: "POST request"
    TranslateAPI-->>XMLHttpRequest: "JSON response:<br/>{translatedText, detectedLanguage}"
    XMLHttpRequest->>VueApp: "Update translatedText property"
    VueApp->>textarea2: "Reactive update"
    textarea2->>User: "Display translation"
```

Sources: [libretranslate/templates/app.js.template:227-302](), [libretranslate/templates/index.html:222-234]()

## User Interface Components

### Navigation Bar

The navigation element (`<nav>` at [index.html:49-120]()) contains:

| Element | Purpose | Implementation |
|---------|---------|----------------|
| `.sidenav-trigger` | Mobile menu button | Materializes sidenav, line 51 |
| `#logo-container` | Branding link | Contains icon.svg and "LibreTranslate" text, line 52-55 |
| `#nav` | Desktop menu | Right-aligned links, line 56 |
| `#nav-mobile` | Mobile menu | Sidenav instance, line 81 |
| `.change-language` | Locale dropdown toggle | JavaScript click handler, lines 96-106 |
| `.locale-panel` | Locale selector | `<select id="locales">`, lines 70-75 |
| `.change-theme` | Theme toggle button | Calls `toggleColorScheme()`, line 76 |

The navigation uses Materialize CSS framework with custom styling from [main.css:57-190]().

Sources: [libretranslate/templates/index.html:49-120](), [libretranslate/static/css/main.css:57-190]()

### Translation Interface

The main interface is contained in `<main id="app">` at [index.html:122-341](). It has two modes controlled by `translationType` Vue data property:

#### Text Translation Mode (`translationType === 'text'`)

**HTML Structure:**

```mermaid
graph TB
    TranslationForm["form#translation-form<br/>line 192"]
    SourceLangRow["div.row language-select<br/>lines 193-202"]
    TargetLangRow["div.row language-select<br/>lines 204-214"]
    TextareaRow["div.row<br/>lines 217-255"]
    
    TranslationForm --> SourceLangRow
    TranslationForm --> TargetLangRow
    TranslationForm --> TextareaRow
    
    SourceLangRow --> SourceSelect["select v-model='sourceLang'<br/>ref='sourceLangDropdown'"]
    TargetLangRow --> SwapBtn["a.btn-switch-language<br/>@click='swapLangs'"]
    TargetLangRow --> TargetSelect["select v-model='targetLang'<br/>ref='targetLangDropdown'"]
    
    TextareaRow --> InputContainer["div.textarea-container<br/>lines 218-229"]
    TextareaRow --> OutputContainer["div.textarea-container<br/>lines 230-254"]
    
    InputContainer --> InputTextarea["textarea#textarea1<br/>v-model='inputText'<br/>@input='handleInput'"]
    InputContainer --> DeleteBtn["button.btn-delete-text<br/>@click='deleteText'"]
    InputContainer --> CharLimit["div.characters-limit-container"]
    
    OutputContainer --> OutputTextarea["textarea#textarea2<br/>v-model='translatedText'"]
    OutputContainer --> ActionsDiv["div.actions<br/>lines 235-248"]
    
    ActionsDiv --> SuggestBtn["button @click='suggestTranslation'<br/>v-if='suggestions'"]
    ActionsDiv --> CopyBtn["button.btn-copy-translated<br/>@click='copyText'"]
```

**Vue Data Bindings:**

- `sourceLang`: Bound to source language dropdown (computed property `sourceLangs`)
- `targetLang`: Bound to target language dropdown (computed property `targetLangs`)
- `inputText`: Bound to input textarea, triggers `handleInput()` on change
- `translatedText`: Bound to output textarea, updated by API response
- `detectedLangText`: Displays detected language info when `sourceLang === 'auto'`

#### File Translation Mode (`translationType === 'files'`)

Located at [index.html:256-292](). Key elements:

- `<input type="file">` at line 264, triggers `handleInputFile()` method
- `inputFile` Vue data property stores File object
- `translateFile()` method at [app.js.template:398-464]() handles upload
- `translatedFileUrl` property stores download link after translation

Sources: [libretranslate/templates/index.html:192-292](), [libretranslate/templates/app.js.template:227-302, 380-464]()

### API Visualization

The API code demonstration section at [index.html:298-321]() displays live request/response examples:

**Request Code Display:**
- Computed property `requestCode` at [app.js.template:133-148]() generates JavaScript fetch example
- Uses current `inputText`, `sourceLang`, `targetLang` values
- Rendered with Prism.js syntax highlighting via `highlight` filter (line 188)
- Displayed in `<code class="language-javascript">` block at line 307

**Response Display:**
- `output` Vue data property stores JSON.stringify'd API response
- Updated in `handleInput()` method at line 281
- Also syntax-highlighted with Prism.js at line 312

The visualization updates reactively as the user types and receives translations.

Sources: [libretranslate/templates/index.html:298-321](), [libretranslate/templates/app.js.template:133-148, 281]()

## Vue.js Data Model

The Vue instance at [app.js.template:9-466]() manages application state through data properties defined at lines 12-45:

**Core Translation State:**

| Property | Type | Purpose | Updated By |
|----------|------|---------|------------|
| `sourceLang` | String | Source language code | User selection, URL params |
| `targetLang` | String | Target language code | User selection, URL params |
| `inputText` | String | Text to translate | User input, `swapLangs()` |
| `translatedText` | String | Translation result | API response at line 279 |
| `detectedLangText` | String | Language detection info | Computed from API at lines 282-285 |

**UI State:**

| Property | Type | Purpose | Updated By |
|----------|------|---------|------------|
| `loading` | Boolean | Initial load indicator | `mounted()`, lines 478-512 |
| `loadingTranslation` | Boolean | Text translation in progress | `handleInput()` at lines 244, 250, 280 |
| `loadingFileTranslation` | Boolean | File translation in progress | `translateFile()` at lines 414, 424 |
| `error` | String | Error message | API error handlers, `dismissError()` |
| `isSuggesting` | Boolean | Suggestion mode active | `suggestTranslation()`, `closeSuggestTranslation()` |

**File Translation State:**

| Property | Type | Purpose | Updated By |
|----------|------|---------|------------|
| `translationType` | String | "text" or "files" | `switchType()` at line 377-379 |
| `inputFile` | File/Boolean | Selected file object | `handleInputFile()` at line 380-382 |
| `translatedFileUrl` | String/Boolean | Download URL | API response at line 428 |
| `supportedFilesFormat` | Array | Allowed file extensions | `/frontend/settings` response |

**Configuration:**

| Property | Type | Source |
|----------|------|--------|
| `langs` | Array | `/languages` endpoint at line 475 |
| `settings` | Object | `/frontend/settings` endpoint at line 60 |
| `charactersLimit` | Number | `settings.charLimit` at line 63 |
| `apiKey` | String | `localStorage.getItem("api_key")` at line 20 |
| `frontendTimeout` | Number | Debounce delay, default 500ms at line 67 |

**Data Flow for Text Translation:**

```mermaid
sequenceDiagram
    participant User
    participant inputText["inputText property"]
    participant handleInput["handleInput() method"]
    participant timeout["setTimeout(500ms)"]
    participant FormData["FormData object"]
    participant XHR["XMLHttpRequest"]
    participant API["/translate"]
    participant translatedText["translatedText property"]
    
    User->>inputText: "Types in textarea"
    inputText->>handleInput: "@input event"
    handleInput->>timeout: "Clear previous, set new"
    Note over handleInput,timeout: "Debounce at line 235-236"
    handleInput->>handleInput: "Set loadingTranslation = true"
    timeout->>FormData: "After 500ms, create FormData"
    FormData->>FormData: "append('q', inputText)<br/>append('source', sourceLang)<br/>append('target', targetLang)"
    FormData->>XHR: "Pass to request.send()"
    XHR->>API: "POST /translate"
    API-->>XHR: "JSON: {translatedText: '...'}"
    XHR->>translatedText: "Set value (line 279)"
    translatedText->>User: "Vue reactivity updates textarea#textarea2"
```

Sources: [libretranslate/templates/app.js.template:12-45, 227-302]()

## Key Features

### Language Management

Languages are loaded in the `mounted()` lifecycle hook at [app.js.template:55-98]():

**Initialization Process:**

1. XHR to `/languages` endpoint (line 56)
2. Response handled by `handleLangsResponse()` function at lines 473-513
3. Language names capitalized at lines 484-487
4. "Auto Detect" option added at line 489 with targets = all language codes
5. Results stored in `langs` data property

**Computed Properties for Dropdowns:**

- `sourceLangs` (lines 158-166): Sorts languages alphabetically with "auto" first
- `targetLangs` (lines 167-178): Filters based on selected source language's `targets` array

**Auto-Detection Display:**

When `sourceLang === "auto"` and API returns detection:
```javascript
// lines 282-285
if(self.sourceLang == "auto" && res.detectedLanguage !== undefined){
    let lang = self.langs.find(l => l.code === res.detectedLanguage.language)
    self.detectedLangText = ": " + (lang !== undefined ? lang.name : res.detectedLanguage.language) + " (" + res.detectedLanguage.confidence + "%)";
}
```

The `detectedLangText` is displayed in the UI at [index.html:196]().

Sources: [libretranslate/templates/app.js.template:55-98, 158-178, 282-285, 473-513](), [libretranslate/templates/index.html:196]()

### Translation Methods

#### Text Translation via `handleInput()`

The `handleInput()` method at [app.js.template:227-302]() implements debounced translation:

**Key Steps:**

1. Check `disableInput` computed property (line 228) - prevents action if under attack mode and no API key
2. Update URL query params with `updateQueryParam()` (lines 231-233)
3. Clear previous timeout and reset detection text (lines 235-238)
4. If input is empty, clear output and abort request (lines 240-246)
5. Set 500ms timeout via `self.frontendTimeout` (line 251)
6. Build FormData with parameters:
   - `q`: `self.inputText`
   - `source`: `self.sourceLang`
   - `target`: `self.targetLang`
   - `format`: Determined by `isHtml` computed property (line 152-154)
   - `alternatives`: 3
   - `api_key`: `self.apiKey`
7. POST to `BaseUrl + '/translate'` (line 266)
8. Parse JSON response and update `translatedText` (line 279)
9. Update `output` for API visualization (line 281)

**HTML Detection:**

The `isHtml` computed property at lines 152-154 uses regex:
```javascript
var htmlRegex = /<(.*)>.*?|<(.*)\/>/;  // line 4
// ...
isHtml: function(){
    return htmlRegex.test(this.inputText);
}
```

#### File Translation via `translateFile()`

The `translateFile()` method at [app.js.template:398-464]() handles file uploads:

**Implementation:**

1. Create new `XMLHttpRequest` (line 403)
2. Open POST to `BaseUrl + "/translate_file"` (line 405)
3. Build FormData with:
   - `file`: `this.inputFile` (File object)
   - `source`: `this.sourceLang`
   - `target`: `this.targetLang`
   - `api_key`: `this.apiKey`
4. Set `loadingFileTranslation = true` (line 414)
5. On success, parse response for `translatedFileUrl` (line 427)
6. Auto-download via temporary `<a>` element (lines 430-433)
7. Call `handleNotification()` function (lines 519-524) for browser notification

Sources: [libretranslate/templates/app.js.template:4, 152-154, 227-302, 398-464, 519-524]()

### Theming System

The theming system uses CSS custom properties with media queries, controlled by JavaScript functions at [app.js.template:562-639]().

**CSS Variables:**

Defined at [main.css:3-20]() with `@media (prefers-color-scheme: dark)` override at lines 13-45:

| Variable | Light Value | Dark Value |
|----------|-------------|------------|
| `--pri-bg-color` | #fff | #111 |
| `--sec-bg-color` | #f3f3f3 | #222 |
| `--code-bg-color` | #fbfbfb | #222 |
| `--border-color` | #ccc | #444 |
| `--fg-color` | #000 | #fff |
| `--accent-color` | #1565c0 | (same) |

**Theme Control Functions:**

```mermaid
graph TB
    getPreferredColorScheme["getPreferredColorScheme()<br/>lines 562-578"]
    savePreferredColorScheme["savePreferredColorScheme()<br/>lines 582-595"]
    toggleColorScheme["toggleColorScheme()<br/>lines 598-606"]
    applyPreferredColorScheme["applyPreferredColorScheme()<br/>lines 609-636"]
    
    getPreferredColorScheme -->|"checks"| matchMedia["window.matchMedia<br/>'prefers-color-scheme: dark'"]
    getPreferredColorScheme -->|"reads"| localStorage1["localStorage.getItem('scheme')"]
    
    toggleColorScheme -->|"calls"| getPreferredColorScheme
    toggleColorScheme -->|"determines opposite"| newScheme["'light' or 'dark'"]
    toggleColorScheme -->|"calls"| applyPreferredColorScheme
    
    applyPreferredColorScheme -->|"modifies"| cssRules["document.styleSheets[].cssRules[]"]
    applyPreferredColorScheme -->|"manipulates"| mediaText["rule.media.mediaText"]
    applyPreferredColorScheme -->|"calls"| savePreferredColorScheme
    
    savePreferredColorScheme -->|"writes"| localStorage2["localStorage.setItem('scheme', ...)"]
```

**Theme Application Logic (lines 609-636):**

The `applyPreferredColorScheme()` function iterates through all stylesheet rules and manipulates media queries:
- For "light" scheme: Removes `prefers-color-scheme` media queries
- For "dark" scheme: Adds `prefers-color-scheme: dark` and `prefers-color-scheme: light` media
- Called on page load at line 638

Sources: [libretranslate/templates/app.js.template:562-639](), [libretranslate/static/css/main.css:3-45]()

### API Key Management

The `setApiKey()` function at [app.js.template:549-559]() manages API key storage:

**Implementation:**

```javascript
function setApiKey(){
    var prevKey = localStorage.getItem("api_key") || "";
    var newKey = "";
    newKey = window.prompt({{ _e("Type in your API Key...") }}, prevKey);
    if (newKey === null) newKey = "";
    
    localStorage.setItem("api_key", newKey);
    if (window._vueApp){
        window._vueApp.apiKey = newKey;
    }
}
```

**Usage:**

- Triggered by key icon in navigation at [index.html:66](): `<a href="javascript:setApiKey()">`
- Vue instance stores reference in `window._vueApp` at line 49
- `apiKey` data property initialized from localStorage at line 20
- Included in all API requests via FormData: `data.append("api_key", self.apiKey)`

**Under Attack Mode:**

The `disableInput` computed property at [app.js.template:179-181]() prevents translation when:
```javascript
disableInput: function(){
    return {% if under_attack %}true{% else %}false{% endif %} && this.apiKey === "";
}
```

When active, shows warning at [index.html:166-174]().

Sources: [libretranslate/templates/app.js.template:20, 49, 179-181, 549-559](), [libretranslate/templates/index.html:66, 166-174]()

### Translation Suggestions

The suggestion workflow is controlled by three methods and conditional rendering in the template:

**Methods:**

1. `suggestTranslation()` at [app.js.template:317-325]():
   - Saves current translation to `savedTanslatedText`
   - Sets `isSuggesting = true`
   - Focuses the output textarea

2. `closeSuggestTranslation()` at [app.js.template:326-333]():
   - Sets `isSuggesting = false`
   - Called by various input handlers to exit suggestion mode

3. `sendSuggestion()` at [app.js.template:334-371]():
   - Creates FormData with `q`, `s` (suggestion), `source`, `target`, `api_key`
   - POSTs to `BaseUrl + '/suggest'`
   - Shows toast notification on success at line 354
   - Closes suggestion mode

**UI Conditional Rendering:**

At [index.html:236-244](), buttons appear based on Vue conditions:

```html
<button v-if="suggestions && !loadingTranslation && inputText.length && !isSuggesting" 
        @click="suggestTranslation">
    <i class="material-icons">edit</i>
</button>
<button v-if="suggestions && !loadingTranslation && inputText.length && isSuggesting" 
        @click="closeSuggestTranslation">
    <span>{{ _h("Cancel") }}</span>
</button>
<button v-if="suggestions && !loadingTranslation && inputText.length && isSuggesting" 
        :disabled="!canSendSuggestion" 
        @click="sendSuggestion">
    <span>{{ _h("Send") }}</span>
</button>
```

**Computed Property:**

`canSendSuggestion` at lines 155-157 validates that text has changed:
```javascript
canSendSuggestion: function(){
    return this.translatedText.trim() !== "" && this.translatedText !== this.savedTanslatedText;
}
```

Sources: [libretranslate/templates/app.js.template:155-157, 317-371](), [libretranslate/templates/index.html:236-244]()

## Technical Implementation Details

### Vue.js Application Structure

The Vue instance at [app.js.template:9-466]() uses this structure:

**Instance Configuration:**

| Property | Lines | Purpose |
|----------|-------|---------|
| `el` | 10 | Mounts to `#app` element |
| `delimiters` | 11 | Uses `[[ ]]` instead of `{{ }}` to avoid Jinja2 conflicts |
| `data` | 12-45 | Application state properties |
| `mounted` | 47-101 | Lifecycle hook: loads `/frontend/settings` and `/languages` |
| `updated` | 102-131 | Lifecycle hook: updates Materialize selects, textarea heights |
| `computed` | 132-181 | Derived properties: `requestCode`, `sourceLangs`, `targetLangs`, etc. |
| `filters` | 183-190 | `escape()` for JSON.stringify, `highlight()` for Prism.js |
| `methods` | 191-465 | Event handlers and API communication methods |

**Delimiters:**

Vue uses `[[ ]]` delimiters (line 11) because the template is processed by Jinja2 first. This allows:
- Jinja2 to use `{{ }}` for server-side rendering
- Vue to use `[[ ]]` for client-side binding
- Example at [index.html:149](): `<p> [[ error ]]</p>`

Sources: [libretranslate/templates/app.js.template:9-190](), [libretranslate/templates/index.html:149]()

### Initialization Process

The `mounted()` hook at [app.js.template:47-101]() executes this sequence:

**Setup:**

```mermaid
sequenceDiagram
    participant Vue["Vue instance"]
    participant settingsXHR["settingsRequest<br/>XMLHttpRequest"]
    participant langsXHR["langsRequest<br/>XMLHttpRequest"]
    participant SettingsAPI["/frontend/settings"]
    participant LangsAPI["/languages"]
    participant Handler["handleLangsResponse()"]
    
    Note over Vue: "mounted() hook called"
    Vue->>Vue: "Set window._vueApp = self"
    Vue->>settingsXHR: "Create request to /frontend/settings"
    Vue->>langsXHR: "Create request to /languages"
    Vue->>settingsXHR: "send()"
    Vue->>langsXHR: "send()"
    
    SettingsAPI-->>settingsXHR: "Response"
    settingsXHR->>Vue: "Parse JSON (line 60)"
    Vue->>Vue: "Set settings properties:<br/>sourceLang, targetLang,<br/>charactersLimit, etc."
    
    Note over settingsXHR,Handler: "Check if langsRequest<br/>already loaded"
    
    LangsAPI-->>langsXHR: "Response"
    langsXHR->>Handler: "Call handleLangsResponse()"
    Handler->>Vue: "Parse languages array"
    Handler->>Vue: "Capitalize language names"
    Handler->>Vue: "Add 'Auto Detect' option"
    Handler->>Vue: "Check URL params (source, target, q)"
    Handler->>Vue: "Trigger handleInput if q param exists"
    Handler->>Vue: "Set loading = false"
```

**Key Variables Set:**

From `/frontend/settings` response at lines 60-67:
- `self.settings = JSON.parse(this.response)`
- `self.sourceLang = self.settings.language.source.code`
- `self.targetLang = self.settings.language.target.code`
- `self.charactersLimit = self.settings.charLimit`
- `self.suggestions = self.settings.suggestions`
- `self.supportedFilesFormat = self.settings.supportedFilesFormat`
- `self.filesTranslation = self.settings.filesTranslation`

**URL Parameter Processing:**

The `handleLangsResponse()` function at lines 491-506 checks query params:
```javascript
const sourceLanguage = self.langs.find(l => l.code === self.getQueryParam("source"))
const targetLanguage = self.langs.find(l => l.code === self.getQueryParam("target"))
if (sourceLanguage) self.sourceLang = sourceLanguage.code
if (targetLanguage) self.targetLang = targetLanguage.code

const defaultText = self.getQueryParam("q")
if (defaultText) {
    self.inputText = defaultText
    self.handleInput(new Event('none'))
}
```

Sources: [libretranslate/templates/app.js.template:47-101, 473-513]()

### Responsive Design

Responsive behavior is implemented through media queries in [main.css]():

**Breakpoints:**

| Media Query | Lines | Changes |
|-------------|-------|---------|
| `(min-width: 280px)` | 464-468 | Display `.btn-text` inline (was hidden) |
| `(max-width: 760px)` | 470-482 | Center language selects, hide labels, remove dropdown arrows |
| `(min-width: 993px)` | 484-488 | Hide `.sidenav-trigger` button |

**Mobile Navigation:**

- Desktop: `<ul id="nav">` at [index.html:56]()
- Mobile: `<ul id="nav-mobile" class="sidenav">` at line 81
- Initialized by Materialize at [app.js.template:6-7]():
  ```javascript
  var sidenavElems = document.querySelectorAll('.sidenav');
  var sidenavInstances = M.Sidenav.init(sidenavElems);
  ```

**Flexible Layouts:**

- Translation type buttons use flexbox: `display: flex; flex-wrap: wrap` at [main.css:337-340]()
- Code visualization uses flex columns at lines 386-406
- Locale panel positioned absolutely on desktop, inline on mobile at lines 105-178

Sources: [libretranslate/templates/app.js.template:5-7](), [libretranslate/static/css/main.css:105-178, 337-406, 464-488](), [libretranslate/templates/index.html:56, 81]()

### Internationalization

The Web UI is internationalized using Flask-Babel. The template receives translated strings from the backend.

**Jinja2 Translation Functions:**

| Function | Usage | Example |
|----------|-------|---------|
| `_h()` | HTML-safe translation | `{{ _h("Free and Open Source...") }}` at line 9 |
| `_e()` | JSON-escaped translation | `{{ _e("Copy text") }}` in app.js line 32 |

**HTML `lang` Attribute:**

Set dynamically at [index.html:2]():
```html
<html lang="{{ current_locale }}">
```

**Locale Switcher:**

Implemented at [index.html:71-94](). The `<select id="locales">` dropdown:
- Populated with `available_locales` Jinja2 variable (line 72)
- On change, calls `changeLocale(this)` JavaScript function (line 71)
- Function checks `localeLinks` object for alternate URLs (lines 85-94)
- Falls back to `?lang=` query parameter

**Alternate Locale Links:**

For SEO, alternate locales are declared in `<head>` at lines 6-7:
```html
{% for al in alternate_locales %}<link rel="alternate" hreflang="{{ al.lang }}" href="{{ al.link }}" />
{% endfor %}
```

Sources: [libretranslate/templates/index.html:2, 6-7, 9, 71-94](), [libretranslate/templates/app.js.template:32]()

## Error Handling

Errors are stored in the `error` Vue data property and displayed in a dismissible card at [index.html:141-160]().

**Error Sources:**

| Error Type | Set In | Lines |
|------------|--------|-------|
| Settings load failure | `settingsRequest.onload` | 82 |
| Settings network error | `settingsRequest.onerror` | 88 |
| Languages load failure | `langsRequest.onerror` | 93 |
| No languages available | `handleLangsResponse()` | 479 |
| Translation API error | `handleInput()` request.onload | 287-292 |
| Translation network error | `handleInput()` request.onerror | 296 |
| File translation error | `translateFile()` | 440, 447 |
| Suggestion API error | `sendSuggestion()` | 360 |

**Error Display:**

Conditional rendering at [index.html:141-160]():
```html
<div v-else-if="error" class="component">
    <div class="section no-pad-bot">
        <div class="container">
            <div class="row">
                <div class="col s12 m12">
                    <div class="card horizontal">
                        <div class="card-stacked">
                            <div class="card-content">
                                <i class="material-icons">warning</i><p> [[ error ]]</p>
                            </div>
                            <div class="card-action">
                                <a href="#" @click="dismissError">{{ _h("Dismiss") }}</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
```

**Dismiss Method:**

`dismissError()` at [app.js.template:214-216]():
```javascript
dismissError: function(){
    this.error = '';
}
```

Sources: [libretranslate/templates/app.js.template:82, 88, 93, 214-216, 287-292, 296, 360, 440, 447, 479](), [libretranslate/templates/index.html:141-160]()

## Performance Optimizations

**Request Debouncing:**

The `handleInput()` method debounces translation requests using `setTimeout()` at [app.js.template:235-251]():
```javascript
if (this.timeout) clearTimeout(this.timeout);
this.timeout = null;
// ...
var self = this;
self.loadingTranslation = true;
this.timeout = setTimeout(function(){
    // ... make API request
}, self.frontendTimeout);  // default 500ms
```

This prevents excessive API calls while typing.

**Textarea Auto-Resize:**

The `updated()` lifecycle hook at lines 108-119 dynamically adjusts textarea heights:
```javascript
if (this.$refs.inputTextarea){
    this.$refs.inputTextarea.focus()
    
    if (this.inputText === ""){
        this.$refs.inputTextarea.style.height = this.inputTextareaHeight + "px";
        this.$refs.translatedTextarea.style.height = this.inputTextareaHeight + "px";
    } else{
        this.$refs.inputTextarea.style.height = this.$refs.translatedTextarea.style.height = "1px";
        this.$refs.inputTextarea.style.height = Math.max(this.inputTextareaHeight, this.$refs.inputTextarea.scrollHeight + 32) + "px";
        this.$refs.translatedTextarea.style.height = Math.max(this.inputTextareaHeight, this.$refs.translatedTextarea.scrollHeight + 32) + "px";
    }
}
```

**Resource Preloading:**

HTML `<link rel="preload">` tags at [index.html:18-27]() prioritize critical resources:
```html
<link rel="preload" href="{{ url_for('static', filename='icon.svg') }}" as="image" />
<link rel="preload" href="{{ url_for('static', filename='js/vue@2.js') }}" as="script">
<link rel="preload" href="{{ url_for('static', filename='js/materialize.min.js') }}" as="script">
<link rel="preload" href="{{ url_for('static', filename='js/prism.min.js') }}" as="script">
<link rel="preload" href="js/app.js?v={{ version }}" as="script">
```

**Previous Request Abortion:**

The `abortPreviousTransRequest()` method at lines 192-197 cancels in-flight requests:
```javascript
abortPreviousTransRequest: function(){
    if (this.transRequest){
        this.transRequest.abort();
        this.transRequest = null;
    }
}
```

Called before starting new translation at line 252.

Sources: [libretranslate/templates/app.js.template:108-119, 192-197, 235-252](), [libretranslate/templates/index.html:18-27]()

## Security Considerations

**API Key Storage:**

API keys are stored in `localStorage` (not cookies) at [app.js.template:20, 555]():
```javascript
apiKey: localStorage.getItem("api_key") || "",
// ...
localStorage.setItem("api_key", newKey);
```

This prevents transmission in every HTTP request header.

**XSS Protection:**

Vue.js automatically escapes text interpolations. For raw HTML rendering:
- `v-html` directive used only for Prism.js syntax highlighting at [index.html:307, 312]()
- Input is user's own code in `requestCode` computed property, not external data

**Input Validation:**

- Character limit enforced at [index.html:222](): `:maxLength="charactersLimit"`
- File type restrictions at line 264: `:accept="supportedFilesFormatFormatted"`
- HTML detection uses safe regex at [app.js.template:4](): `var htmlRegex = /<(.*)>.*?|<(.*)\/>/;`

**Under Attack Mode:**

When enabled, the `disableInput` computed property (line 179-181) blocks all translation unless valid API key is present. Warning displayed at [index.html:166-174]().

Sources: [libretranslate/templates/app.js.template:4, 20, 179-181, 555](), [libretranslate/templates/index.html:166-174, 222, 264, 307, 312]()

## Related Documentation

For more information about the API that powers the Web UI, see [API Reference](#2). To understand how the Web UI can be deployed along with the backend, refer to [Installation and Deployment](#3).

---

