<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 4 SUI Framework · fetched 2026-11-13 -->

# SUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bindata.go](data/bindata.go)
- [sui/api/api.go](sui/api/api.go)
- [sui/api/process.go](sui/api/process.go)
- [sui/api/process_test.go](sui/api/process_test.go)
- [sui/api/render.go](sui/api/render.go)
- [sui/api/request.go](sui/api/request.go)
- [sui/api/request_test.go](sui/api/request_test.go)
- [sui/api/sui_test.go](sui/api/sui_test.go)
- [sui/core/block.go](sui/core/block.go)
- [sui/core/build.go](sui/core/build.go)
- [sui/core/cache.go](sui/core/cache.go)
- [sui/core/compile.go](sui/core/compile.go)
- [sui/core/component.go](sui/core/component.go)
- [sui/core/context.go](sui/core/context.go)
- [sui/core/data.go](sui/core/data.go)
- [sui/core/editor.go](sui/core/editor.go)
- [sui/core/event.go](sui/core/event.go)
- [sui/core/injections.go](sui/core/injections.go)
- [sui/core/interfaces.go](sui/core/interfaces.go)
- [sui/core/jit.go](sui/core/jit.go)
- [sui/core/page.go](sui/core/page.go)
- [sui/core/page_test.go](sui/core/page_test.go)
- [sui/core/parser.go](sui/core/parser.go)
- [sui/core/parser_test.go](sui/core/parser_test.go)
- [sui/core/preview.go](sui/core/preview.go)
- [sui/core/request.go](sui/core/request.go)
- [sui/core/script.go](sui/core/script.go)
- [sui/core/sui.go](sui/core/sui.go)
- [sui/core/sui_test.go](sui/core/sui_test.go)
- [sui/core/token.go](sui/core/token.go)
- [sui/core/token_test.go](sui/core/token_test.go)
- [sui/core/translate.go](sui/core/translate.go)
- [sui/core/types.go](sui/core/types.go)
- [sui/core/utils.go](sui/core/utils.go)
- [sui/libsui/index.ts](sui/libsui/index.ts)
- [sui/libsui/utils.ts](sui/libsui/utils.ts)
- [sui/storages/azure/azure.go](sui/storages/azure/azure.go)
- [sui/storages/local/block.go](sui/storages/local/block.go)
- [sui/storages/local/block_test.go](sui/storages/local/block_test.go)
- [sui/storages/local/build.go](sui/storages/local/build.go)
- [sui/storages/local/build_test.go](sui/storages/local/build_test.go)
- [sui/storages/local/component.go](sui/storages/local/component.go)
- [sui/storages/local/component_test.go](sui/storages/local/component_test.go)
- [sui/storages/local/local.go](sui/storages/local/local.go)
- [sui/storages/local/local_test.go](sui/storages/local/local_test.go)
- [sui/storages/local/page.go](sui/storages/local/page.go)
- [sui/storages/local/page_render_test.go](sui/storages/local/page_render_test.go)
- [sui/storages/local/page_test.go](sui/storages/local/page_test.go)
- [sui/storages/local/template.go](sui/storages/local/template.go)
- [sui/storages/local/template_test.go](sui/storages/local/template_test.go)
- [sui/storages/local/types.go](sui/storages/local/types.go)

</details>



The SUI (Server UI) Framework is the most important subsystem in Yao for building and rendering web pages with server-side compilation. It provides a comprehensive system for creating, compiling, and serving web pages with component-based architecture, three-tier caching, data binding, event handling, localization, and Just-In-Time (JIT) component loading.

## Architecture Overview

The SUI Framework implements a sophisticated server-rendered architecture with three execution modes (production SSR, editor, preview) and a multi-layer caching strategy for optimal performance.

**SUI Request Flow and Architecture**

```mermaid
graph TB
    HTTPRequest["HTTP Request<br/>/render/route"] --> NewRequestContext["NewRequestContext()<br/>sui/api/request.go"]
    ProcessAPI["Process API<br/>sui.page.*, sui.template.*"] --> ProcessHandlers["Process Handlers<br/>sui/api/process.go"]
    
    NewRequestContext --> GetCache["GetCache(file)<br/>core.Cache lookup"]
    ProcessHandlers --> GetCache
    
    GetCache -->|"Cache Hit"| Guard["Guard(cache)<br/>Security Check"]
    GetCache -->|"Cache Miss"| MakeCache["MakeCache()<br/>Compile Page"]
    
    MakeCache --> ParseDocument["Parse Document<br/>goquery.Document"]
    ParseDocument --> ExtractConfig["Extract Config<br/>script[name=config]"]
    ExtractConfig --> LoadScript["LoadScript()<br/>Backend Script"]
    LoadScript --> SetCache["SetCache(file, cache)<br/>Store Cache"]
    SetCache --> Guard
    
    Guard --> DataCacheCheck{{"DataCache<br/>Check"}}
    DataCacheCheck -->|"Hit"| RenderWithData["Render with<br/>Cached Data"]
    DataCacheCheck -->|"Miss"| ExecData["ExecString(data)<br/>Execute Backend Script"]
    
    ExecData --> SetDataCache["SetData(key, data)<br/>Cache Data"]
    SetDataCache --> HTMLCacheCheck{{"HTML Cache<br/>Check"}}
    RenderWithData --> HTMLCacheCheck
    
    HTMLCacheCheck -->|"Hit"| ReturnHTML["Return Cached HTML"]
    HTMLCacheCheck -->|"Miss"| TemplateParser["TemplateParser.Render()<br/>sui/core/parser.go"]
    
    TemplateParser --> ParseNode["parseNode()<br/>Recursive Parsing"]
    ParseNode --> DataBinding["Data.Replace()<br/>Token Replacement"]
    ParseNode --> ComponentParsing["Parse Components<br/>Static & JIT"]
    
    ComponentParsing --> SetHTMLCache["SetHTML(key, html)<br/>Cache HTML"]
    SetHTMLCache --> ReturnHTML
    
    ReturnHTML --> Client["Client Browser"]
    
    style GetCache fill:#e8f5e9
    style Guard fill:#fff3e0
    style TemplateParser fill:#e1f5ff
```

**Three-Tier Cache Architecture**

| Cache Level | Key Format | Purpose | TTL Source |
|-------------|-----------|---------|------------|
| **Page Cache** | `file` path | Stores compiled page structure, config, scripts | Persistent |
| **Data Cache** | `data:{requestHash}` | Caches backend script execution results | `PageConfig.DataCache` |
| **HTML Cache** | `page:{requestHash}:{dataHash}` | Caches final rendered HTML | `PageConfig.Cache` |

Sources: [sui/api/request.go:30-195](), [sui/core/parser.go:102-200](), [data/bindata.go:1-2991]()

## Core Data Structures

### Page Structure

The `Page` struct represents a complete SUI page with all its associated code and configuration.

```mermaid
classDiagram
    class Page {
        +Route string
        +Name string
        +CacheStore string
        +TemplateID string
        +SuiID string
        +Config *PageConfig
        +Path string
        +Root string
        +Codes SourceCodes
        +Script *Script
        +Document []byte
        +GlobalData []byte
        +namespace string
        +transCtx *TranslateContext
        +Build(ctx, option) (doc, warnings, error)
        +Compile(ctx, option) (html, config, warnings, error)
        +BuildAsComponent(sel, ctx, option) (source, error)
    }
    
    class SourceCodes {
        +HTML Source
        +CSS Source
        +JS Source
        +TS Source
        +LESS Source
        +DATA Source
        +CONF Source
    }
    
    class Source {
        +File string
        +Code string
    }
    
    class PageConfig {
        +Title string
        +Guard string
        +CacheStore string
        +Cache int
        +DataCache int
        +Root string
        +Mock *PageMock
        +API *PageAPI
        +SEO *PageSEO
    }
    
    class Script {
        +File string
        +Constants map~string~any
        +Helpers map~string~any
        +BeforeRender(request, props) (Data, error)
        +ExecString(code) (any, error)
    }
    
    Page *-- SourceCodes
    Page *-- PageConfig
    Page *-- Script
    SourceCodes *-- Source
```

**File Organization**

A typical page consists of multiple files in the storage system:

- `{route}.sui` or `{route}.html` - Main HTML template
- `{route}.css` or `{route}.less` - Styles
- `{route}.js` or `{route}.ts` - Client-side script
- `{route}.json` - Data configuration
- `{route}.backend.js` or `{route}.backend.ts` - Server-side script
- `{route}.cfg` - Page configuration

Sources: [sui/core/types.go:30-50](), [sui/core/page.go:1-149](), [sui/storages/local/page.go:15-140]()

## Build System and Compilation Pipeline

The build system transforms page source files into optimized, renderable HTML with compiled scripts, styles, and components. The process is executed through `Page.Build()` and `Page.Compile()`.

**Build Pipeline Flow**

```mermaid
flowchart TD
    PageBuild["Page.Build(ctx, option)<br/>sui/core/build.go:21"] --> BuildHTML["BuildHTML(option)<br/>Load & parse HTML"]
    
    BuildHTML --> NewDocument["NewDocumentString(source)<br/>goquery.Document"]
    NewDocument --> ParseImports["parseImports(doc)<br/>Handle <import> tags"]
    ParseImports --> ParseDynamics["parseDynamics(ctx, doc)<br/>Extract <dynamic> routes"]
    
    ParseDynamics --> BindEvent["BindEvent(ctx, doc, '__page')<br/>sui/core/event.go:12"]
    BindEvent --> BuildComponents["buildComponents(doc, ctx, option)<br/>Recursive component processing"]
    
    BuildComponents --> ComponentLoop["For each [is] element"]
    ComponentLoop --> IsJIT{"s:jit='true'?"}
    
    IsJIT -->|Yes| MarkJIT["Mark as JIT<br/>Add to ctx.jitComponents"]
    IsJIT -->|No| LoadComponent["ipage.Load()<br/>Component page load"]
    
    LoadComponent --> BuildAsComponent["BuildAsComponent(sel, ctx, option)<br/>sui/core/build.go:140"]
    BuildAsComponent --> ComponentNS["Generate namespace<br/>Namespace(name, seq, minify)"]
    ComponentNS --> ComponentBuild["component.Build(ctx, option)<br/>Recursive build"]
    
    ComponentBuild --> PassProps["parseProps(sel, first)<br/>Pass component props"]
    PassProps --> CopySlots["copySlots(sel, first)<br/>Inject named slots"]
    CopySlots --> ReplaceProps["replaceProps(first)<br/>Replace prop tokens"]
    
    MarkJIT --> BuildScripts["BuildScripts(ctx, option)<br/>Compile scripts"]
    ReplaceProps --> BuildScripts
    
    BuildScripts --> CompileTS["CompileTS(source, minify)<br/>TypeScript → JavaScript"]
    CompileTS --> BuildStyles["BuildStyles(ctx, option)<br/>Compile styles"]
    
    BuildStyles --> CompileCSS["CompileCSS(source, minify)<br/>CSS optimization"]
    CompileCSS --> TranslateDoc["TranslateDocument(doc)<br/>Add translation marks"]
    
    TranslateDoc --> AppendScripts["Append scripts to ctx"]
    AppendScripts --> AppendStyles["Append styles to ctx"]
    AppendStyles --> ReturnDoc["Return doc, warnings"]
    
    ReturnDoc --> Compile["Compile(ctx, option)<br/>sui/core/compile.go:23"]
    Compile --> InjectScripts["Inject ScriptNode to head/body"]
    InjectScripts --> InjectStyles["Inject StyleNode to head/body"]
    InjectStyles --> InjectData["Inject data/config/imports<br/>as <script name='...' type='json'>"]
    InjectData --> GenerateHTML["doc.Html()<br/>Final HTML output"]
```

**Script and Style Compilation**

| Source Type | Compilation Function | Output | Minification |
|-------------|---------------------|--------|--------------|
| TypeScript | `CompileTS(source, minify)` | ES2015 JavaScript | esbuild with `MinifyWhitespace`, `MinifyIdentifiers`, `MinifySyntax` |
| JavaScript | `CompileJS(source, minify)` | ES2015 JavaScript | esbuild |
| CSS/LESS | `CompileCSS(source, minify)` | Optimized CSS | Custom minifier |

**Component Namespace and Initialization**

Each component receives a unique namespace during build:
```
namespace = "s_" + hash(route + sequence) + "_" + componentName
componentName = ComponentName(route, minify)  // e.g., "comp_index_card"
```

The component script is wrapped:
```javascript
function comp_index_card(component) {
  this.root = component;
  this.store = new __sui_store(this.root);
  this.state = new __sui_state(this);
  this.props = new __sui_props(this.root);
  // ... user code ...
}
```

Sources: [sui/core/build.go:20-880](), [sui/core/compile.go:1-273](), [sui/core/injections.go:119-164](), [sui/storages/local/build.go:21-293]()

## Template System and Data Binding

### Template Structure

Templates in SUI organize pages, blocks, components, and assets into a cohesive system.

```mermaid
graph TB
    Template["Template<br/>Version, ID, Name"] --> Pages["Pages<br/>*.sui, *.html"]
    Template --> Blocks["Blocks<br/>__blocks/*"]
    Template --> Components["Components<br/>__components/*"]
    Template --> Assets["Assets<br/>__assets/*"]
    Template --> Locales["Locales<br/>__locales/{lang}/*.yml"]
    Template --> Document["Document<br/>__document.html"]
    Template --> GlobalData["Global Data<br/>__data.json"]
    Template --> BuildScript["Build Script<br/>__build.backend.ts"]
    Template --> GlobalScript["Global Script<br/>__global.backend.ts"]
    
    Pages --> PageFiles["index.sui<br/>index.css<br/>index.ts<br/>index.json<br/>index.backend.ts"]
    
    Blocks --> BlockFiles["hero.block<br/>footer.block"]
    
    Components --> CompFiles["card.component<br/>button.component"]
```

**Template Configuration**

| Property | Type | Description |
|----------|------|-------------|
| `ID` | string | Unique identifier for the template |
| `Name` | string | Human-readable name |
| `Version` | int | Yao Builder version compatibility |
| `Themes` | []SelectOption | Available theme options |
| `Locales` | []SelectOption | Supported locales |
| `Document` | []byte | Default HTML wrapper (with `{{ __page }}` placeholder) |
| `GlobalData` | []byte | Template-wide data accessible to all pages |
| `BuildScript` | *Script | Pre/post build hook scripts |
| `GlobalScript` | *Script | Runtime global script available to all pages |

**Default Document Structure**

The template document provides the HTML wrapper for all pages:

```html
<!DOCTYPE html>
<html locale="{{ $locale ?? 'en-us' }}" class="{{ $theme }}">
  <head>
    <meta charset="UTF-8" />
    <title>{{ $global.title ?? 'Untitled' }}</title>
    <!-- ... meta tags ... -->
  </head>
  <body>
    {{ __page }}
  </body>
</html>
```

The `{{ __page }}` token is replaced with the page content during build.

### Data Binding Engine

SUI implements a powerful expression-based data binding system using the `expr` library for evaluating expressions.

**Data Binding Syntax**

| Syntax | Purpose | Example |
|--------|---------|---------|
| `{{ expression }}` | Text interpolation | `{{ user.name }}` |
| `prop:attr="{{ expr }}"` | Component prop binding | `prop:title="{{ page.title }}"` |
| `s:if="{{ expr }}"` | Conditional rendering | `s:if="{{ user.isAdmin }}"` |
| `s:for="{{ expr }}"` | List rendering | `s:for="{{ items }}"` |
| `s:bind="{{ expr }}"` | Two-way binding | `s:bind="{{ form.email }}"` |

**Data.Replace() Token Processing**

```mermaid
flowchart TD
    Input["Input: 'Hello {{ user.name }}'"] --> FindTokens["dataTokens.FindAllStringSubmatch()<br/>Extract {{ ... }} tokens"]
    FindTokens --> Loop["For each token"]
    
    Loop --> ParseExpr["data.New(stmt)<br/>Parse expression with expr library"]
    ParseExpr --> CompileExpr["expr.Compile(stmt, options)<br/>Build AST"]
    CompileExpr --> RunExpr["expr.Run(program, data)<br/>Execute with data context"]
    
    RunExpr --> CheckType{"Is JSON type?"}
    CheckType -->|Yes| SerializeJSON["jsoniter.MarshalToString(val)"]
    CheckType -->|No| FormatString["fmt.Sprintf('%v', val)"]
    
    SerializeJSON --> ReplaceToken["strings.ReplaceAll(input, token, value)"]
    FormatString --> ReplaceToken
    
    ReplaceToken --> NextToken{"More tokens?"}
    NextToken -->|Yes| Loop
    NextToken -->|No| Output["Output: 'Hello John'"]
```

**Built-in Functions**

The data binding engine provides helper functions accessible in expressions:

| Function | Purpose | Example |
|----------|---------|---------|
| `P_("process.name", args...)` | Call Yao process | `{{ P_("models.user.Find", userId) }}` |
| `True()` | Always returns true | `{{ True() }}` |
| `False()` | Always returns false | `{{ False() }}` |
| `Empty()` | Returns empty string | `{{ Empty() }}` |

Sources: [sui/core/types.go:175-190](), [sui/core/data.go:1-385](), [sui/core/parser.go:102-880]()

## Component System

### Component Types

SUI supports three types of components with different lifecycles and use cases:

**Component Type Comparison**

| Type | Definition | Build Time | Runtime | Use Case |
|------|-----------|------------|---------|----------|
| **Static** | `<div is="/components/card">` | Compiled into page | No loading | Known at build time |
| **Import** | `<import s:as="MyCard" s:from="/components/card">` | Pre-compiled | Reusable reference | Multiple uses of same component |
| **JIT** | `<div is="{{ dynamicComponent }}" s:jit="true">` | On-demand | Loaded dynamically | Variable/conditional components |

**Static Component Flow**

```mermaid
sequenceDiagram
    participant Build as Build Process
    participant Page as Page HTML
    participant Comp as Component Page
    participant Output as Final HTML
    
    Build->>Page: Find elements with [is] attribute
    Page->>Build: <div is="/components/card">
    Build->>Comp: tmpl.Page("/components/card")
    Comp->>Comp: Load() sources
    Comp->>Build: BuildAsComponent(sel, ctx, option)
    Build->>Build: parseProps(sel, first)<br/>Copy attributes to component
    Build->>Build: copySlots(sel, first)<br/>Inject slot content
    Build->>Build: replaceProps(first)<br/>Replace {{% prop %}} tokens
    Build->>Output: Replace <div is> with component HTML
```

**Import Component Flow**

```mermaid
flowchart TD
    ImportTag["<import s:as='Card' s:from='/components/card'><br/><slot name='header'>...</slot><br/></import>"] --> ParseImports["parseImports(doc)<br/>sui/core/build.go:298"]
    
    ParseImports --> CreateMapping["mapping['Card'] = {<br/>is: '/components/card',<br/>selection: clone,<br/>slots: {'header': ...}<br/>}"]
    
    CreateMapping --> FindUsage["Find all <Card> elements in doc"]
    FindUsage --> ApplyImport["For each <Card>"]
    
    ApplyImport --> SetIs["Set is='/components/card'"]
    SetIs --> CopyAttrs["Copy import default attributes"]
    CopyAttrs --> MergeSlots["Merge slot content"]
    MergeSlots --> ProcessAsStatic["Process as static component"]
```

**JIT Component Caching**

JIT components are compiled once and cached in `core.Components` map:

```mermaid
flowchart LR
    Request["Page references<br/>{{ componentRoute }}"] --> IsJIT["Element marked<br/>s:jit='true'"]
    IsJIT --> AddToCtx["ctx.addJitComponent(route)<br/>sui/core/context.go:38"]
    
    AddToCtx --> BuildAll["Build All Pages"]
    BuildAll --> GlobRoutes["GlobRoutes(jitComponents)<br/>Find matching pages"]
    GlobRoutes --> BuildAsComp["BuildAsComponent(ctx, option)<br/>Compile to .sui.lib file"]
    
    BuildAsComp --> StoreLib["Write to public/{route}.sui.lib"]
    
    Request2["Runtime request"] --> LoadLib["Load {route}.sui.lib"]
    LoadLib --> ParseLib["Parse embedded JSON:<br/>scripts, styles, option, imports"]
    ParseLib --> JitComponent["new JitComponent(route, html,<br/>scripts, styles, imports)"]
    JitComponent --> CacheComp["Components[route] = comp"]
```

Sources: [sui/core/build.go:140-664](), [sui/core/jit.go:16-493](), [sui/core/build.go:276-385]()

## Template Parser and Runtime Rendering

### Parser Architecture

The `TemplateParser` handles runtime rendering of compiled pages with data binding and control flow.

**Parser Flow**

```mermaid
flowchart TD
    Render["TemplateParser.Render(html)<br/>sui/core/parser.go:121"] --> ParseDoc["NewDocumentString(html)<br/>Create goquery.Document"]
    
    ParseDoc --> SetLocale["Set parser.locale<br/>From option.Locale"]
    SetLocale --> RenderSelection["RenderSelection(doc.Selection)<br/>Recursive node processing"]
    
    RenderSelection --> ParseNode["parseNode(node)<br/>sui/core/parser.go:232"]
    
    ParseNode --> CheckType{"node.Type?"}
    CheckType -->|ElementNode| ParseElement["parseElementNode(sel)"]
    CheckType -->|TextNode| ParseText["parseTextNode(node)"]
    
    ParseElement --> TransElement["transElementNode(sel)<br/>Translate attributes"]
    TransElement --> CheckFor{"Has s:for?"}
    
    CheckFor -->|Yes| ForStatement["forStatementNode(sel)<br/>Loop rendering"]
    CheckFor -->|No| CheckIf{"Has s:if?"}
    
    ForStatement --> ForExec["data.Exec(forAttr)<br/>Evaluate loop expression"]
    ForExec --> ForLoop["For each item:<br/>Clone node, set itemVar, indexVar"]
    ForLoop --> ForParse["parseNode(cloned)<br/>Recursive parse"]
    ForParse --> ReplaceNode["parser.replace[sel] = itemNodes"]
    
    CheckIf -->|Yes| IfStatement["ifStatementNode(sel)"]
    CheckIf -->|No| CheckSet{"Has s:set or <set>?"}
    
    IfStatement --> IfExec["data.Exec(ifAttr)"]
    IfExec --> CheckResult{"Result?"}
    CheckResult -->|true| ShowNode["parser.show(sel)"]
    CheckResult -->|false| CheckElif["Check s:elif nodes"]
    CheckElif --> CheckElse["Check s:else node"]
    
    CheckSet -->|Yes| SetStatement["setStatementNode(sel)<br/>data[name] = value"]
    CheckSet -->|No| CheckComponent{"IsElementComponent?"}
    
    CheckComponent -->|Yes| ParseComponent["parseElementComponent(sel)"]
    CheckComponent -->|No| CheckJIT{"IsJitComponent?"}
    
    ParseComponent --> LoadComp["Load component .sui.lib"]
    LoadComp --> GetJIT["getJitComponent(sel)"]
    GetJIT --> NewCompSel["newJitComponentSel(sel, comp)"]
    NewCompSel --> RecurseComp["parseElementComponent(compSel)"]
    
    CheckJIT -->|Yes| ParseJIT["parseJitComponent(sel)"]
    CheckJIT -->|No| ParseAttrs["parseElementAttrs(sel)"]
    
    ParseAttrs --> ReplaceAttrs["data.Replace(attr.Val)<br/>Replace {{ }} in attributes"]
    
    ParseText --> TransText["transTextNode(node)<br/>Translate text"]
    TransText --> ReplaceText["data.Replace(node.Data)<br/>Replace {{ }} in text"]
    
    ReplaceNode --> AppendScripts["Append scripts/styles to head/body"]
    AppendScripts --> FinalHTML["doc.Html()<br/>Return rendered HTML"]
```

**Control Flow Directives**

| Directive | Attribute | Description | Example |
|-----------|-----------|-------------|---------|
| **Loop** | `s:for="{{ expr }}"` | Iterates over array/map | `s:for="{{ users }}" s:for-item="user" s:for-index="i"` |
| **Conditional** | `s:if="{{ expr }}"` | Shows element if true | `s:if="{{ user.isAdmin }}"` |
| **Else If** | `s:elif="{{ expr }}"` | Alternative condition | `s:elif="{{ user.isModerator }}"` |
| **Else** | `s:else` | Default case | `s:else` |
| **Set** | `s:set name="var" value="{{ expr }}"` | Define variable | `<set name="userName" value="{{ user.name }}">` |

Sources: [sui/core/parser.go:18-1149](), [sui/core/data.go:82-222]()

## Event Handling System

### Event Binding Process

SUI supports declarative event handling with automatic data binding and context management.

**Event Processing Flow**

```mermaid
flowchart TD
    Template["<button s:on-click='handleClick'<br/>data:userId='{{user.id}}'>"] --> BindEvent["BindEvent(ctx, doc, component)<br/>sui/core/event.go:12"]
    
    BindEvent --> FindEvents["Find all [s:on-*] attributes"]
    FindEvents --> ParseEvent["For each event attribute"]
    
    ParseEvent --> ExtractInfo["eventName = 'click'<br/>handler = 'handleClick'<br/>eventID = hash(component + seq)"]
    
    ExtractInfo --> CollectData["Collect data: and json: attrs<br/>dataKeys = ['userId']<br/>jsonKeys = []"]
    
    CollectData --> IsPageEvent{"component == '__page'?"}
    
    IsPageEvent -->|Yes| PageEventScript["pageEventInjectScript(eventID, eventName,<br/>dataKeys, jsonKeys, handler)<br/>sui/core/injections.go:193"]
    IsPageEvent -->|No| CompEventScript["compEventInjectScript(eventID, eventName,<br/>component, dataKeys, jsonKeys, handler)<br/>sui/core/injections.go:197"]
    
    PageEventScript --> AddToCtx["ctx.scripts.append(ScriptNode)"]
    CompEventScript --> AddToCtx
    
    AddToCtx --> SetAttrs["Set element attributes:<br/>s:event='eventID'<br/>data:userId='123'"]
```

**Event Script Generation**

For page-level events:
```javascript
if (document.querySelector("[s\\:event=evt_123]")) {
  let elms = document.querySelectorAll("[s\\:event=evt_123]");
  elms.forEach(function (element) {
    element.addEventListener("click", function (event) {
      const dataKeys = ["userId"];
      const jsonKeys = [];
      const root = document.body;
      __sui_event_handler(event, dataKeys, jsonKeys, element, root, window.handleClick);
    });
  });
}
```

For component events:
```javascript
if (document.querySelector("[s\\:event=evt_456]")) {
  let elms = document.querySelectorAll("[s\\:event=evt_456]");
  elms.forEach(function (element) {
    element.addEventListener("click", function (event) {
      const dataKeys = ["userId"];
      const jsonKeys = [];
      const root = __sui_component_root(element, "comp_card");
      handler = new comp_card(root).handleClick;
      __sui_event_handler(event, dataKeys, jsonKeys, element, root, handler);
    });
  });
}
```

**Event Handler Execution**

The `__sui_event_handler` function in libsui:
1. Extracts data attributes from element
2. Parses JSON attributes if present
3. Creates event context object
4. Calls handler with (event, data, context)
5. Updates bound data if handler modifies values

Sources: [sui/core/event.go:12-172](), [sui/core/injections.go:90-203](), [sui/libsui/index.ts:64-120]()

## Page Rendering and Request Handling

### Request Context and Caching

The rendering process implements a sophisticated three-tier caching strategy for optimal performance.

**Request Processing Pipeline**

```mermaid
flowchart TD
    HTTPReq["HTTP POST /render/route<br/>gin.Context"] --> NewReqCtx["NewRequestContext(c)<br/>sui/api/request.go:30"]
    
    NewReqCtx --> ParserPath["parserPath(c)<br/>Extract file path, params"]
    ParserPath --> Payload["payload(c)<br/>Parse request body"]
    Payload --> CreateReq["Create Request struct<br/>Method, Query, Body, Headers, URL"]
    
    CreateReq --> RenderMethod["Request.Render()<br/>sui/api/request.go:86"]
    
    RenderMethod --> CacheCheck["GetCache(r.File)<br/>Check compiled page cache"]
    
    CacheCheck -->|"Not Found"| MakeCache["r.MakeCache()<br/>sui/api/request.go:198"]
    
    MakeCache --> ReadFile["application.App.Read(r.File)<br/>Read .sui file"]
    ReadFile --> ParseHTML["core.NewDocument(content)<br/>Parse HTML"]
    ParseHTML --> ExtractScripts["Extract <script> tags:<br/>name='config', 'data', 'global', 'imports'"]
    ExtractScripts --> LoadBackend["core.LoadScript(r.File)<br/>Load .backend.ts/js"]
    LoadBackend --> CreateCache["cache = &core.Cache{<br/>HTML, Data, Global, Guard,<br/>CacheTime, DataCacheTime, Script}"]
    CreateCache --> SaveCache["core.SetCache(r.File, cache)"]
    
    SaveCache --> GuardCheck["r.Guard(cache)<br/>sui/api/request.go:304"]
    CacheCheck -->|Found| GuardCheck
    
    GuardCheck --> CheckGuard{"cache.Guard != ''?"}
    CheckGuard -->|Yes| RunGuard["Execute guard function<br/>Guards[guard](r)"]
    CheckGuard -->|No| RequestHash["r.Hash()<br/>Hash of query+params+body"]
    RunGuard -->|Authorized| RequestHash
    RunGuard -->|Denied| ReturnError["Return 403/302"]
    
    RequestHash --> DataCacheKey["dataCacheKey = 'data:' + requestHash"]
    DataCacheKey --> DataCacheCheck{"DataCacheTime > 0?"}
    
    DataCacheCheck -->|Yes| GetDataCache["cache.GetData(dataCacheKey)"]
    GetDataCache -->|Hit| ExtractTheme["Extract $locale, $theme from data"]
    GetDataCache -->|Miss| ExecDataScript["r.Request.NewData()<br/>r.Request.ExecStringMerge(data, c.Data)"]
    DataCacheCheck -->|No| ExecDataScript
    
    ExecDataScript --> ExecGlobal["r.Request.ExecString(c.Global)<br/>data['$global'] = result"]
    ExecGlobal --> SaveDataCache["cache.SetData(dataCacheKey, data)"]
    
    SaveDataCache --> HTMLCacheKey["key = 'page:' + requestHash + ':' + data.Hash()"]
    ExtractTheme --> HTMLCacheKey
    
    HTMLCacheKey --> HTMLCacheCheck{"CacheTime > 0?"}
    HTMLCacheCheck -->|Yes| GetHTMLCache["cache.GetHTML(key)"]
    GetHTMLCache -->|Hit| ReturnHTML["Return cached HTML"]
    
    GetHTMLCache -->|Miss| RenderPage["core.NewTemplateParser(data, option)<br/>parser.Render(c.HTML)"]
    HTMLCacheCheck -->|No| RenderPage
    
    RenderPage --> SaveHTMLCache["cache.SetHTML(key, html)"]
    SaveHTMLCache --> ReturnHTML
```

**Cache Structure**

```mermaid
classDiagram
    class Cache {
        +HTML string
        +Data string
        +Global string
        +Config string
        +Guard string
        +GuardRedirect string
        +CacheStore string
        +Root string
        +CacheTime time.Duration
        +DataCacheTime time.Duration
        +Script *Script
        +Imports map~string~string
        +GetData(key) (Data, bool)
        +SetData(key, data, ttl)
        +GetHTML(key) (string, bool)
        +SetHTML(key, html, ttl)
    }
    
    class Request {
        +File string
        +Sid string
        +Method string
        +Query url.Values
        +Body interface{}
        +Payload map~string~interface{}
        +Params map~string~string
        +Headers url.Values
        +URL ReqeustURL
        +Theme any
        +Locale any
        +Script *Script
        +Render() (string, int, error)
        +MakeCache() (*Cache, int, error)
        +Guard(cache) (int, error)
        +Hash() string
    }
    
    Request --> Cache : uses
```

**Guard System**

Guards control access to pages. Configuration format:
- `"guard": "cookie-jwt"` - Checks authentication, returns 403 if unauthorized
- `"guard": "cookie-jwt:/login"` - Redirects to /login if unauthorized

Built-in guards are registered in `api.Guards` map.

Sources: [sui/api/request.go:20-442](), [sui/core/types.go:11-21](), [sui/api/guards.go:1-100]()

## API and Storage Layer

### Process API

SUI exposes functionality through Yao's process system, enabling programmatic access from scripts and flows.

**Core Process Handlers**

| Process Name | Handler Function | Purpose |
|-------------|------------------|---------|
| `sui.setting` | `Setting()` | Get SUI configuration |
| `sui.template.get` | `TemplateGet()` | List all templates |
| `sui.template.find` | `TemplateFind()` | Get specific template |
| `sui.template.asset` | `TemplateAsset()` | Retrieve template asset |
| `sui.template.assetupload` | `TemplateAssetUpload()` | Upload asset to template |
| `sui.page.tree` | `PageTree()` | Get page hierarchy |
| `sui.page.get` | `PageGet()` | Get page configuration |
| `sui.page.save` | `PageSave()` | Save page changes |
| `sui.page.create` | `PageCreate()` | Create new page |
| `sui.editor.render` | `EditorRender()` | Render page in editor mode |
| `sui.preview.render` | `PreviewRender()` | Render page in preview mode |
| `sui.build.all` | `BuildAll()` | Build all pages in template |
| `sui.build.page` | `BuildPage()` | Build specific page |
| `sui.media.search` | `MediaSearch()` | Search media assets |

**Render and Run Endpoints**

The SUI API provides two critical HTTP endpoints:

```
POST /render/*route  → sui.Render() → Request.Render() → HTML response
POST /run/*route     → sui.Run() → Execute backend script API method
```

The `/run` endpoint enables calling page backend scripts with the `Api` object:
```typescript
// In page.backend.ts
const Api = {
  getData: function(id: number) {
    return Process("models.user.Find", id, {});
  }
}
```

Called via: `POST /run/mypage/getData` with payload `{"id": 123}`

### Storage Abstraction

SUI implements a storage abstraction layer supporting multiple backends.

**Storage Interface**

```mermaid
classDiagram
    class ITemplate {
        <<interface>>
        +Pages() ([]IPage, error)
        +Page(route) (IPage, error)
        +PageExist(route) bool
        +Blocks() ([]IBlock, error)
        +Components() ([]IComponent, error)
        +Asset(file, width, height) (*Asset, error)
        +Build(option) ([]string, error)
        +SyncAssets(option) error
    }
    
    class LocalTemplate {
        +ID string
        +Root string
        +local *Local
        +Pages() ([]IPage, error)
        +Build(option) ([]string, error)
    }
    
    class AzureTemplate {
        +ID string
        +Container string
        +azure *Azure
        +Pages() ([]IPage, error)
        +Build(option) ([]string, error)
    }
    
    ITemplate <|.. LocalTemplate : implements
    ITemplate <|.. AzureTemplate : implements
```

**Local Storage (Filesystem)**

The local storage driver (`storages/local`) manages templates and pages on the filesystem:

| Directory | Purpose | Example |
|-----------|---------|---------|
| `{root}/` | Template root | `data/templates/default/` |
| `{root}/__assets/` | Static assets | `css/`, `js/`, `images/` |
| `{root}/__blocks/` | Block components | `hero.block`, `footer.block` |
| `{root}/__components/` | Shared components | `button.component`, `card.component` |
| `{root}/__locales/` | Translation files | `en-us/*.yml`, `zh-cn/*.yml` |
| `{root}/*.sui` | Page files | `index.sui`, `about.sui` |

**Azure Storage (Cloud)**

The Azure storage driver (`storages/azure`) stores templates in Azure Blob Storage with similar structure.

### Asset Management

**Embedded Assets (go-bindata)**

Critical assets are embedded directly into the binary using go-bindata:

```go
// data/bindata.go (generated)
func Asset(name string) ([]byte, error)
func AssetDir(name string) ([]string, error)
func AssetInfo(name string) (os.FileInfo, error)
```

Embedded assets include:
- CUI frontend builds (`data/cui/v1.0/`)
- Default application template (`data/init/`)
- LibSUI library sources (`data/libsui/*.ts`)
- Default templates and locales (`data/yao/`)

**Public Root and Asset Deployment**

During build, assets are synced to the public directory:
```
{template_root}/__assets/*  →  public/{publicRoot}/assets/*
```

The `publicRoot` can be dynamic based on request context (e.g., multi-tenant SID).

Sources: [sui/api/process.go:19-1007](), [sui/api/api.go:1-348](), [sui/storages/local/local.go:12-138](), [sui/core/interfaces.go:1-131](), [data/bindata.go:1-2991]()

## Translation System

### Translation Architecture

SUI implements a dual-layer translation system operating at build time and runtime.

**Build-Time Translation Marking**

```mermaid
flowchart TD
    PageBuild["Page.Build()"] --> TranslateDoc["TranslateDocument(doc)<br/>sui/core/translate.go:16"]
    
    TranslateDoc --> FindText["Find all text nodes<br/>Non-empty, non-whitespace"]
    FindText --> CheckText{"Contains '::'?"}
    
    CheckText -->|Yes| ExtractKeys["Extract '::key' patterns<br/>transStmtReSingle, transStmtReDouble"]
    CheckText -->|No| NextNode["Process next node"]
    
    ExtractKeys --> AddTransNode["parent.Attr['s:trans-node'] = uniqueKey"]
    AddTransNode --> AddTransText["parent.Attr['s:trans-text'] = 'key1,key2'"]
    AddTransText --> RecordTrans["page.transCtx.translations.append({<br/>Key: uniqueKey,<br/>Message: extractedText,<br/>Type: 'text'<br/>})"]
    
    RecordTrans --> ProcessAttrs["Process element attributes"]
    ProcessAttrs --> FindAttrText["Find {{ '::key' }} in attributes"]
    FindAttrText --> AddTransAttr["elem.Attr['s:trans-attr-attrname'] = 'key'"]
    AddTransAttr --> TranslateScripts["translateScript(source)<br/>Find __m('message') calls"]
    
    TranslateScripts --> AddScriptAttr["script.Attr['s:trans-script'] = 'key1,key2'"]
    AddScriptAttr --> SaveLocale["Write locale files<br/>writeLocaleFiles(ctx, data)"]
```

**Runtime Translation Replacement**

```mermaid
flowchart TD
    Render["TemplateParser.Render()"] --> SetLocale["parser.locale = Locale<br/>Load from YAML"]
    SetLocale --> ParseNodes["parseNode() traversal"]
    
    ParseNodes --> TransText["transTextNode(node)<br/>sui/core/parser.go:387"]
    TransText --> CheckTransNode{"Has 's:trans-node'?"}
    
    CheckTransNode -->|Yes| LookupNode["locale.Keys[key]<br/>or locale.Messages[message]"]
    LookupNode --> ReplaceNode["Replace text with translated"]
    
    CheckTransNode -->|No| CheckTransText{"Has 's:trans-text'?"}
    CheckTransText -->|Yes| ParseKeys["Split 's:trans-text' by ','"]
    ParseKeys --> MatchTokens["Match '::key' in text<br/>transStmtReSingle/Double"]
    MatchTokens --> LookupKeys["For each key:<br/>locale.Keys[key] or locale.Messages[msg]"]
    LookupKeys --> ReplaceTokens["Replace '::key' with translation"]
    
    CheckTransText -->|No| TransAttrs["transElementNode(sel)<br/>sui/core/parser.go:414"]
    TransAttrs --> ProcessTransAttrs["For 's:trans-attr-*' attributes"]
    ProcessTransAttrs --> ReplaceAttrText["Replace '::key' in attribute value"]
```

**Locale File Structure**

```yaml
# __locales/en-us/index.yml
name: "English (US)"
keys:
  # Unique translation keys
  "trans_page_1_text_1": "Welcome to our site"
  "trans_page_1_text_2": "Learn more"
messages:
  # Direct message translations
  "欢迎": "Welcome"
  "了解更多": "Learn more"
script_messages:
  # JavaScript string translations
  "确认删除": "Confirm deletion"
formatter: "en-US"
direction: "ltr"
timezone: "America/New_York"
```

**Translation Syntax**

| Context | Syntax | Example | Replacement |
|---------|--------|---------|-------------|
| HTML Text | `::message` | `<p>{{'::'Welcome'}}</p>` | `<p s:trans-text="...">Welcome</p>` |
| Attributes | `::message` | `<img alt="{{'::'Logo'}}">` | `<img alt="Logo" s:trans-attr-alt="...">` |
| JavaScript | `__m("message")` | `alert(__m("Hello"))` | Client-side lookup in `__sui_locale` |

**Escape Syntax**

To prevent translation of a message, use triple colons:
```html
{{ ':::message' }}  →  ::message (not translated)
```

Sources: [sui/core/translate.go:1-328](), [sui/core/parser.go:387-522](), [sui/storages/local/build.go:294-378]()

## Client-Side Library (LibSUI)

### LibSUI Runtime

The LibSUI library (`data/libsui/*.ts`) provides the client-side runtime for SUI pages, handling component lifecycle, data binding, and event management.

**LibSUI Core Classes**

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `__sui_store` | Component data storage | `Get(key)`, `Set(key, value)`, `Del(key)`, `All()` |
| `__sui_state` | State management with watchers | `Set(key, value, target)`, `handlers` map |
| `__sui_props` | Component props access | `Get(key)`, `All()` |
| `__sui_component` | Component wrapper | `emit(name, data)`, `on(name, handler)` |
| `__Query` | jQuery-like DOM manipulation | `find(selector)`, `on(event, handler)`, `html()`, `addClass()` |
| `__Render` | Dynamic component rendering | `Exec(name, data)` for JIT components |

**Component Lifecycle**

```mermaid
sequenceDiagram
    participant DOM as Document
    participant LibSUI as LibSUI Runtime
    participant Comp as Component Instance
    participant Handler as Component Methods
    
    DOM->>LibSUI: DOMContentLoaded event
    LibSUI->>LibSUI: Find all [s:ready] elements
    LibSUI->>Comp: new window[componentName](element)
    
    Comp->>Comp: Initialize:<br/>this.root = element<br/>this.store = __sui_store<br/>this.state = __sui_state<br/>this.props = __sui_props
    
    Comp->>Comp: Check initialized != 'true'
    Comp->>Handler: Call this.once() if defined
    Comp->>Comp: Set initialized='true'
    
    Comp->>Comp: Setup state:change listener
    
    Note over Comp,Handler: User interaction
    Handler->>Comp: this.state.Set('counter', 5)
    Comp->>DOM: Dispatch state:change event
    DOM->>Comp: Trigger state:change listener
    Comp->>Handler: Call watch.counter(newValue)
```

**Event Handler System**

```javascript
// Generated by build system
element.addEventListener("click", function (event) {
  const dataKeys = ["userId"];
  const jsonKeys = [];
  const root = __sui_component_root(element, "comp_card");
  handler = new comp_card(root).handleClick;
  __sui_event_handler(event, dataKeys, jsonKeys, element, root, handler);
});
```

The `__sui_event_handler` function:
1. Extracts data from `data:*` attributes using `dataKeys`
2. Parses JSON from `json-attr-*` attributes using `jsonKeys`
3. Calls handler with `(event, extractedData, context)`
4. Updates store if handler returns modified data

**Client-Side Translation**

```javascript
// Injected in head
let __sui_locale = { "Hello": "你好", "Goodbye": "再见" };

function __m(message, fmt) {
  if (fmt && typeof fmt === "function") {
    return fmt(message, __sui_locale);
  }
  return __sui_locale[message] || message;
}

// Usage in component scripts
alert(__m("Hello"));  // → "你好"
```

**JIT Component Loading**

```javascript
// __Render class enables dynamic component loading
const render = new __Render(component, option);
const html = render.Exec("/components/card", { title: "Hello" });

// Internally:
// 1. Fetch /components/card.sui.lib
// 2. Parse embedded JSON (scripts, styles, imports)
// 3. Create JitComponent and cache in Components map
// 4. Inject scripts/styles into document
// 5. Render component with props
```

Sources: [sui/libsui/index.ts:1-502](), [sui/libsui/utils.ts:1-294](), [sui/libsui/yao.ts:1-125](), [sui/core/injections.go:11-209]()

## Execution Modes

SUI supports three execution modes for different use cases during development and production.

**Mode Comparison**

| Mode | Trigger | Use Case | Features |
|------|---------|----------|----------|
| **SSR (Production)** | `POST /render/route` | End-user requests | Full caching, optimized assets, security guards |
| **Editor Mode** | `sui.editor.render` | Visual page editor | Separated HTML/CSS/JS, no caching, generated elements marked |
| **Preview Mode** | `sui.preview.render` | Preview before publish | Full render with mock data, no caching |

**SSR (Server-Side Render) Mode**

Standard production rendering with three-tier caching:

```mermaid
flowchart LR
    Request["Client Request"] --> CheckPageCache["Page Cache<br/>(compiled)"]
    CheckPageCache -->|Hit| CheckDataCache["Data Cache<br/>(backend execution)"]
    CheckDataCache -->|Hit| CheckHTMLCache["HTML Cache<br/>(final render)"]
    CheckHTMLCache -->|Hit| Return["Return HTML"]
    CheckHTMLCache -->|Miss| Render["Render with<br/>TemplateParser"]
    CheckDataCache -->|Miss| ExecBackend["Execute<br/>Backend Script"]
    CheckPageCache -->|Miss| Compile["Compile Page<br/>MakeCache()"]
    Render --> Return
    ExecBackend --> Render
    Compile --> ExecBackend
```

**Editor Mode**

Renders page components separately for visual editing:

```go
// sui/core/editor.go
func (page *Page) EditorRender() (*ResponseEditorRender, error) {
    // Build with Editor option
    ctx := NewBuildContext(nil)
    doc, warnings, err := page.Build(ctx, &BuildOption{
        SSR: true,
        IgnoreAssetRoot: true,
        IgnoreDocument: true,
        IgnoreLibSUI: true,
        ComponentName: componentName,
        ScriptMinify: false,
        StyleMinify: false,
        ExecScripts: false,
    })
    
    // Return separate HTML, CSS, script paths
    return &ResponseEditorRender{
        HTML: bodyHTML,
        CSS: page.Codes.CSS.Code,
        Scripts: scripts,  // ["@assets/__render.js", ...]
        Styles: styles,    // ["@assets/__render.css", ...]
        Warnings: warnings,
        Config: page.Config,
    }
}
```

Editor mode features:
- HTML, CSS, and JS returned separately
- Loop-generated elements marked with `generate="true"`
- No script execution or minification
- No libsui.min.js injection
- Assets referenced via `@assets` paths for live editing

**Preview Mode**

Full page render with mock data for testing:

```go
// sui/core/editor.go
func (page *Page) PreviewRender(referer string) (string, error) {
    request := NewRequestMock(page.Config.Mock)
    request.Referer = referer
    
    // Render with Preview option
    parser := NewTemplateParser(data, &ParserOption{
        Preview: true,
        Theme: request.Theme,
        Locale: request.Locale,
        Request: request,
    })
    
    html, err := parser.Render(c.HTML)
    // Remove sui-hide elements, tidy output
    return html, err
}
```

Preview mode features:
- Uses mock data from `PageConfig.Mock`
- Full component rendering
- Removes `[sui-hide]` elements (hidden during editing)
- Tidy HTML output
- No caching

Sources: [sui/core/editor.go:1-182](), [sui/core/parser.go:102-200](), [sui/api/request.go:86-195]()

## Integration with Yao Application Engine

The SUI Framework is tightly integrated with the Yao Application Engine, providing server-rendered UI capabilities within the broader application ecosystem.

```mermaid
graph TB
    subgraph "Yao Application Engine"
        API["API Layer"]
        DB["Database Layer"]
        Process["Process Engine"]
        SUI["SUI Framework"]
    end
    
    Client["Client Browser"] --> API
    API --> SUI
    SUI --> Process
    Process --> DB
    
    SUI --> Templates["SUI Templates"]
    Templates --> Pages["Pages"]
    Pages --> Components["Components"]
    
    SUI --> Renderer["SUI Renderer"]
    Renderer --> Client
```

The SUI Framework can access other Yao systems through the Process engine, allowing for seamless integration of UI components with backend functionality.

Sources: [sui/api/process.go:19-75](), [sui/api/render.go:14-176]()

## Conclusion

The SUI Framework provides a powerful, flexible system for building dynamic web interfaces with server-side rendering and component-based architecture. Its integration with the Yao Application Engine enables seamless development of modern web applications with efficient server-client communication.

Key strengths of the SUI Framework include:

1. Component-based architecture with reusable UI elements
2. Strong data binding system for dynamic content
3. Built-in localization support for multilingual applications
4. Just-In-Time component loading for flexible interfaces
5. Comprehensive build system with optimization for production

Developers can leverage these capabilities to create responsive, maintainable web applications with server-rendered UI components.

---

