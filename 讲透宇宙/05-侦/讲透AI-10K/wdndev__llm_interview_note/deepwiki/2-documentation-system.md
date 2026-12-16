<!-- source: DeepWiki mcp.deepwiki.com · repo wdndev/llm_interview_note · page 2 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_navbar.md](_navbar.md)
- [_sidebar.md](_sidebar.md)
- [index.html](index.html)

</details>



## Purpose and Scope

This document describes the documentation system used in the LLM Interview Note repository. It covers the technical implementation of the Docsify-based framework, content organization, navigation structures, and feature configurations. For information about the actual content of the LLM knowledge base, see [Overview](#1).

Sources: [index.html:15-65]()

## Documentation System Architecture

The LLM Interview Note repository uses Docsify as its documentation framework to present a comprehensive knowledge base of LLM concepts. Docsify is a lightweight, Vue.js-powered documentation generator that renders Markdown files on-the-fly without building static HTML files.

```mermaid
flowchart TD
    subgraph "Core Documentation Components"
        index["index.html\n(Docsify Configuration)"]
        sidebar["_sidebar.md\n(Navigation Hierarchy)"]
        navbar["_navbar.md\n(Top Navigation)"]
        content["Markdown Content Files\n(Organized by Topics)"]
    end

    subgraph "Docsify Features"
        search["Search Plugin\n($docsify.search)"]
        latex["LaTeX Support\n(KaTeX Integration)"]
        highlight["Code Highlighting\n(Prism.js)"]
        pagination["Pagination\n($docsify.pagination)"]
        count["Word Count\n($docsify.count)"]
        scrollTop["Scroll To Top\n($docsify.scrollToTop)"]
        footer["Page Footer\n($docsify.footer)"]
        zoom["Image Zoom"]
    end

    User(["User"]) --> index
    index --> sidebar
    index --> navbar
    index --> content
    sidebar --> content
    
    index --> search
    index --> latex
    index --> highlight
    index --> pagination
    index --> count
    index --> scrollTop
    index --> footer
    index --> zoom
```

Sources: [index.html:1-122](), [_sidebar.md:1-130](), [_navbar.md:1-5]()

## Docsify Framework Configuration

The Docsify framework is configured in the [index.html]() file. This configuration establishes the behavior, appearance, and functionality of the documentation system.

### Core Configuration

The main Docsify configuration is defined in the `window.$docsify` object:

```javascript
window.$docsify = {
  name: 'LLMs相关知识及面试题',
  repo: 'https://github.com/wdndev/llm_interview_note',
  loadSidebar: true,
  auto2top: true,
  loadNavbar: true,
  subMaxLevel: 2,
  alias: {
      '/.*/_sidebar.md': '/_sidebar.md'
  },
  // Other configurations...
}
```

Sources: [index.html:15-65]()

### Plugin Configurations

The documentation system incorporates numerous Docsify plugins to enhance functionality:

| Plugin | Purpose | Configuration |
|--------|---------|---------------|
| Search | Full-text search functionality | `search: { placeholder: '搜索', noData: '找不到结果！' }` |
| Pagination | Navigate between pages | `pagination: { previousText: '上一章节', nextText: '下一章节', crossChapter: true }` |
| Word Count | Display word statistics | `count: { countable: true, position: 'top', margin: '10px' }` |
| Scroll to Top | Return to page top | `scrollToTop: { auto: true, text: '🔼', right: 12 }` |
| Footer | Standard page footer | `footer: { copy: '<span>Copyright &copy; 2024...</span>' }` |

Sources: [index.html:35-64]()

### Included Scripts

The documentation system loads various JavaScript libraries to support its functionality:

```mermaid
flowchart TD
    subgraph "Core Docsify"
        docsify["docsify.js\nCore Library"]
    end
    
    subgraph "Mathematical Support"
        katex["KaTeX\nLaTeX Rendering"]
        docsifyKatex["docsify-katex.js\nDocsify KaTeX Plugin"]
    end
    
    subgraph "Syntax Highlighting"
        prism["Prism.js\nBase Highlighting"]
        langSupport{{"Language Support"}}
    end
    
    subgraph "Feature Plugins"
        pagination["docsify-pagination.min.js\nPage Navigation"]
        copyCode["docsify-copy-code.min.js\nCode Copying"]
        search["search.min.js\nSearch Functionality"]
        count["countable.js\nWord Counting"]
        sidebarCollapse["docsify-sidebar-collapse.min.js\nCollapsible Sidebar"]
        scrollToTop["docsify-scroll-to-top.min.js\nScroll Button"]
        zoomImage["zoom-image.min.js\nImage Zooming"]
        externalScript["external-script.js\nExternal Script Support"]
        footer["docsify-footer-enh.min.js\nEnhanced Footer"]
    end
    
    docsify --> katex
    docsify --> prism
    docsify --> pagination
    docsify --> copyCode
    docsify --> search
    docsify --> count
    docsify --> sidebarCollapse
    docsify --> scrollToTop
    docsify --> zoomImage
    docsify --> externalScript
    docsify --> footer
    
    katex --> docsifyKatex
    
    prism --> langSupport
    
    langSupport --> c["Prism-c.js"]
    langSupport --> cpp["Prism-cpp.js"]
    langSupport --> bash["Prism-bash.min.js"]
    langSupport --> java["Prism-java.min.js"]
    langSupport --> python["Prism-python.min.js"]
    langSupport --> javascript["Prism-javascript.min.js"]
    langSupport --> others["Other Language Support"]
```

Sources: [index.html:70-119]()

## Content Structure and Organization

The content in this documentation system is organized hierarchically into chapters and topics, with a standardized file structure.

### Directory Structure

The content is organized into numbered directories representing main chapters (e.g., `01.大语言模型基础`, `02.大语言模型架构`), with subdirectories for specific topics within each chapter.

```mermaid
graph TD
    root["Repository Root"]
    ch1["ch1 (真实面试题)"]
    ch01["01.大语言模型基础"]
    ch02["02.大语言模型架构"]
    ch03["03.训练数据集"]
    ch04["04.分布式训练"]
    ch05["05.有监督微调"]
    ch06["06.推理"]
    ch07["07.强化学习"]
    ch08["08.检索增强rag"]
    ch09["09.大语言模型评估"]
    ch10["10.大语言模型应用"]
    ch98["98.相关课程"]
    ch99["99.参考资料"]
    
    root --> ch1
    root --> ch01
    root --> ch02
    root --> ch03
    root --> ch04
    root --> ch05
    root --> ch06
    root --> ch07
    root --> ch08
    root --> ch09
    root --> ch10
    root --> ch98
    root --> ch99
    
    subgraph "Example Chapter Structure"
        ch02 --> transformer["2.1 Transformer模型"]
        ch02 --> attention["2.2 注意力"]
        ch02 --> decoding["2.3 解码部分"]
        ch02 --> bert["2.4 BERT"]
        ch02 --> models["2.5 常见大模型"]
        ch02 --> moe["2.6 MoE"]
        
        transformer --> attentionMd["1.attention.md"]
        transformer --> layerNormMd["2.layer_normalization.md"]
        transformer --> posEncMd["3.位置编码.md"]
        transformer --> tokenizeMd["4.tokenize分词.md"]
        transformer --> tokenParamsMd["5.token及模型参数.md"]
        transformer --> activationMd["6.激活函数.md"]
    end
```

Sources: [_sidebar.md:1-130]()

### Content File Naming

Content files follow a standardized naming pattern:
- Chapter directories use a numbered prefix (e.g., `01.`, `02.`)
- Topic subdirectories typically use a numbered prefix followed by the topic name
- Markdown files are named according to their topic, often with the same prefix as their containing directory

This consistent naming structure helps maintain organization as the knowledge base grows.

Sources: [_sidebar.md:3-130]()

## Navigation System

The documentation system employs two primary navigation components: the sidebar for hierarchical content navigation and the navbar for quick access links.

### Sidebar Navigation

The sidebar (`_sidebar.md`) provides the main navigation structure for the documentation. It is configured in the Docsify settings with:

```javascript
loadSidebar: true,
subMaxLevel: 2,
alias: {
    '/.*/_sidebar.md': '/_sidebar.md'
}
```

This configuration:
- Enables the sidebar navigation
- Sets automatic sub-headings to display up to level 2
- Uses a single sidebar file for all pages through the alias setting

The sidebar content defines a nested hierarchical structure with main categories and subcategories:

```
* [首页](/)
* [真实面试题](/ch1)
* [01.大语言模型基础](/01.大语言模型基础/)
  * [1.1 大模型发展历程](/01.大语言模型基础/)
    * [1.语言模型](/01.大语言模型基础/1.语言模型/1.语言模型.md "1.语言模型")
  * [1.2 分词与词向量](/01.大语言模型基础/)
    * [1.分词](/01.大语言模型基础/1.分词/1.分词.md)
    ...
```

Sources: [index.html:19-26](), [_sidebar.md:1-130]()

### Navbar

The top navigation bar (`_navbar.md`) provides quick links to related resources:

```
* 快捷链接
  - [Tiny LLM zh](https://github.com/wdndev/tiny-llm-zh)
  - [体验Tiny LLM](https://www.modelscope.cn/studios/wdndev/tiny_llm_92m_demo/summary)
```

It is enabled in the Docsify configuration with `loadNavbar: true`.

Sources: [index.html:21](), [_navbar.md:1-5]()

## Enhanced Features

The documentation system includes several enhanced features to improve usability and functionality.

### Mathematics Support

LaTeX mathematical expressions are supported through the KaTeX integration:

```mermaid
flowchart TD
    latex["LaTeX Expression in Markdown"]
    katexLib["KaTeX Library\nkatex.min.js"]
    docsifyKatex["Docsify-KaTeX Plugin\ndocsify-katex.js"]
    rendered["Rendered Mathematical Expression"]
    
    latex --> docsifyKatex
    katexLib --> docsifyKatex
    docsifyKatex --> rendered
```

Sources: [index.html:74-78]()

### Code Highlighting

The system supports syntax highlighting for multiple programming languages through Prism.js:

```mermaid
flowchart TD
    codeBlock["Code Block in Markdown"]
    prismCore["Prism.js Core"]
    langPlugins["Language-Specific Plugins\nPython, C++, Java, etc."]
    highlightedCode["Syntax-Highlighted Code"]
    
    codeBlock --> prismCore
    prismCore --> langPlugins
    langPlugins --> highlightedCode
```

Supported languages include:
- C and C++
- Bash
- Java
- Python
- JavaScript
- CSS
- PowerShell
- SQL
- YAML
- JSON
- And others

Sources: [index.html:82-94]()

### Search Functionality

The full-text search capability is implemented through the Docsify search plugin:

```mermaid
flowchart TD
    searchInput["Search Input\n($docsify.search.placeholder)"]
    searchPlugin["Search Plugin\nsearch.min.js"]
    contentFiles["Markdown Content Files"]
    searchIndex["Search Index\n(Generated On-the-fly)"]
    searchResults["Search Results\n(Or $docsify.search.noData)"]
    
    searchInput --> searchPlugin
    contentFiles --> searchIndex
    searchPlugin --> searchIndex
    searchIndex --> searchResults
```

Sources: [index.html:35-38](), [index.html:102]()

### Additional Features

The documentation system includes several other features for an enhanced user experience:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Pagination | docsify-pagination.min.js | Navigate between pages with "previous" and "next" buttons |
| Copy Code | docsify-copy-code.min.js | One-click copying of code blocks |
| Word Count | countable.js | Display word count statistics for each page |
| Sidebar Collapse | docsify-sidebar-collapse.min.js | Collapsible sections in the sidebar |
| Scroll to Top | docsify-scroll-to-top.min.js | Button to quickly return to the top of the page |
| Image Zoom | zoom-image.min.js | Click to zoom images for better viewing |
| Page Footer | docsify-footer-enh.min.js | Standardized footer with copyright information |

Sources: [index.html:96-116]()

## Content Workflow

The documentation system is designed to facilitate a smooth workflow for content creation and consumption:

```mermaid
flowchart TD
    createMd["Create/Edit Markdown File"]
    commitRepo["Commit to Repository"]
    browsePage["Browse to Page URL"]
    docsifyLoad["Docsify Loads Configuration"]
    renderMarkdown["Render Markdown to HTML"]
    displayPage["Display Formatted Page"]
    
    createMd --> commitRepo
    browsePage --> docsifyLoad
    commitRepo --> browsePage
    docsifyLoad --> renderMarkdown
    renderMarkdown --> displayPage
```

Since Docsify renders Markdown files dynamically, there is no build step required. Changes to content are immediately available once the files are updated in the repository.

Sources: [index.html:15-65]()

## Summary

The documentation system in the LLM Interview Note repository leverages Docsify to create a feature-rich, navigable knowledge base for LLM concepts and interview preparation. The system's key strengths include:

1. **Dynamic rendering** of Markdown files without a build step
2. **Hierarchical organization** of content with intuitive navigation
3. **Rich feature set** including search, LaTeX support, and code highlighting
4. **Responsive design** for both desktop and mobile viewing
5. **Extensibility** through Docsify plugins

These capabilities combine to provide a comprehensive, user-friendly experience for accessing and studying LLM-related knowledge.

Sources: [index.html:1-122](), [_sidebar.md:1-130](), [_navbar.md:1-5]()

---

