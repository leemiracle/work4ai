<!-- source: DeepWiki mcp.deepwiki.com · repo code4craft/webmagic · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [src/site/site.xml](src/site/site.xml)
- [webmagic-core/module_webmagic-core.xml](webmagic-core/module_webmagic-core.xml)
- [webmagic-core/pom.xml](webmagic-core/pom.xml)
- [webmagic-coverage/pom.xml](webmagic-coverage/pom.xml)
- [webmagic-extension/pom.xml](webmagic-extension/pom.xml)
- [webmagic-samples/pom.xml](webmagic-samples/pom.xml)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/formatter/StringTemplateFormatter.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/formatter/StringTemplateFormatter.java)
- [webmagic-saxon/pom.xml](webmagic-saxon/pom.xml)
- [webmagic-scripts/pom.xml](webmagic-scripts/pom.xml)
- [webmagic-selenium/pom.xml](webmagic-selenium/pom.xml)

</details>



WebMagic is a scalable Java crawler framework designed to simplify web data extraction. It provides a complete solution that covers the entire lifecycle of a web crawler, including URL management, web page downloading, content extraction, and data persistence. This overview introduces the key components, architecture, and features of WebMagic, providing a foundation for understanding how to use the framework effectively.

## Purpose and Scope

WebMagic aims to reduce the complexity of creating web crawlers by providing a flexible, extensible architecture with simple APIs. The framework allows developers to focus on the specific extraction logic for their use case rather than implementing the underlying crawler infrastructure.

For more detailed information about specific components, refer to the [Core Components](#2) page.

## Key Features

- **Modular Architecture**: Clean separation of concerns with swappable components
- **Simple HTML Extraction API**: Rich selector system for accessing page content
- **Annotation-Based Model**: Define crawlers with POJOs and annotations, no configuration files needed
- **Multi-Threading Support**: Built-in concurrent crawling capabilities
- **Distributed Crawling**: Ability to distribute crawling across multiple machines using Redis
- **JavaScript Support**: Handle dynamic web pages through Selenium integration
- **Extensibility**: Easy to extend or customize any component

Sources: [README.md:10-19](), [pom.xml:52-55]()

## Module Structure

WebMagic is organized into several modules, each with specific responsibilities:

```mermaid
graph TD
    subgraph "WebMagic Framework"
        Core["webmagic-core
        Basic components and core functionality"]
        
        Extension["webmagic-extension
        Additional features and enhancements"]
        
        Selenium["webmagic-selenium
        Dynamic page rendering support"]
        
        Saxon["webmagic-saxon
        Advanced XPath 2.0 support"]
        
        Scripts["webmagic-scripts
        Multi-language scripting support"]
        
        Samples["webmagic-samples
        Example implementations"]
    end
    
    Core --> Extension
    Core --> Selenium
    Core --> Saxon
    Core --> Scripts
    Extension --> Samples
    
    classDef module font-weight:bold;
    class Core,Extension,Selenium,Saxon,Scripts,Samples module;
```

Sources: [pom.xml:82-89](), [webmagic-core/pom.xml:15-16](), [webmagic-extension/pom.xml:15-16](), [webmagic-selenium/pom.xml:15-16](), [webmagic-saxon/pom.xml:15-16](), [webmagic-scripts/pom.xml:15-16](), [webmagic-samples/pom.xml:15-16]()

### Module Descriptions

| Module | Description | Key Dependencies |
|--------|-------------|------------------|
| **webmagic-core** | Core crawler functionality and basic components | HttpClient, XSoup, Commons Lang |
| **webmagic-extension** | Model-driven extraction, monitoring, advanced schedulers | Redis, Guava |
| **webmagic-selenium** | Browser automation for JavaScript-heavy sites | Selenium, PhantomJS |
| **webmagic-saxon** | Support for XPath 2.0 expressions | Saxon-HE, HtmlCleaner |
| **webmagic-scripts** | Integration with scripting languages | JRuby, Jython, Kotlin |
| **webmagic-samples** | Example applications and usage patterns | Jackson |

Sources: [webmagic-core/pom.xml:17-72](), [webmagic-extension/pom.xml:17-43](), [webmagic-selenium/pom.xml:17-31](), [webmagic-saxon/pom.xml:21-35](), [webmagic-scripts/pom.xml:20-61](), [webmagic-samples/pom.xml:17-48]()

## Core Architecture

WebMagic implements a pipeline-based architecture with four main components that work together to perform web crawling tasks:

```mermaid
flowchart TD
    subgraph "WebMagic Core Components"
        Spider["Spider
        Controls crawling process"]
        
        Downloader["Downloader
        Fetches web pages"]
        
        PageProcessor["PageProcessor
        Extracts data & finds URLs"]
        
        Scheduler["Scheduler
        Manages URL queue"]
        
        Pipeline["Pipeline
        Processes extracted data"]
    end
    
    Spider --> Scheduler
    Scheduler --> Spider
    Spider --> Downloader
    Downloader --> Spider
    Spider --> PageProcessor
    PageProcessor --> Spider
    Spider --> Pipeline
    
    subgraph "Data Flow"
        Request["Request"] --> Downloader
        Downloader --> Page["Page"]
        Page --> PageProcessor
        PageProcessor --> ResultItems["ResultItems"]
        ResultItems --> Pipeline
        PageProcessor -.-> NewURLs["New URLs"]
        NewURLs -.-> Scheduler
    end
```

Sources: [pom.xml:52-55](), [README.md:115-117]()

### Component Responsibilities

1. **Spider**: The central coordinator that orchestrates the crawling process. It connects all other components and manages the workflow.

2. **Downloader**: Responsible for fetching web pages. WebMagic provides multiple implementations:
   - HttpClientDownloader (default): Uses Apache HttpClient
   - SeleniumDownloader: For JavaScript-heavy pages
   - PhantomJSDownloader: Headless browser option

3. **Scheduler**: Manages the URL queue and prevents duplicate URL processing. Implementations include:
   - QueueScheduler: In-memory queue
   - FileCacheQueueScheduler: Persistent queue with disk storage
   - RedisScheduler: Distributed queue using Redis

4. **PageProcessor**: Defines extraction logic for processing downloaded pages, extracting data, and discovering new URLs.

5. **Pipeline**: Handles data processing and storage. WebMagic includes several implementations:
   - ConsolePipeline: Outputs results to console
   - FilePipeline: Saves results to files
   - JsonFilePipeline: Saves results as JSON files

Sources: [README.md:52-80](), [README-zh.md:92-129]()

## Programming Models

WebMagic supports two programming models to accommodate different developer preferences:

### 1. Interface-Based Model

Developers implement the `PageProcessor` interface to define custom extraction logic:

```java
public class GithubRepoPageProcessor implements PageProcessor {
    @Override
    public void process(Page page) {
        // Extract links for further crawling
        page.addTargetRequests(page.getHtml().links().regex("(https://github\\.com/\\w+/\\w+)").all());
        
        // Extract and store data
        page.putField("author", page.getUrl().regex("https://github\\.com/(\\w+)/.*").toString());
        page.putField("name", page.getHtml().xpath("//h1[@class='public']/strong/a/text()").toString());
        
        // Run the spider
        Spider.create(new GithubRepoPageProcessor())
            .addUrl("https://github.com/code4craft")
            .thread(5)
            .run();
    }
}
```

### 2. Annotation-Based Model

Using the `OOSpider` with annotated POJOs for a more declarative approach:

```mermaid
classDiagram
    class OOSpider {
        +create(Site, PageModelPipeline, Class...)
        +addUrl(String...)
        +run()
    }
    
    class POJO_Model {
        @TargetUrl
        @HelpUrl
        @ExtractBy
        @ExtractByUrl
        -fields
    }
    
    class PageModelExtractor {
        -extractRules
        +process(Page)
    }
    
    OOSpider --> PageModelExtractor : uses
    PageModelExtractor --> POJO_Model : extracts data into
```

Example POJO with annotations:

```java
@TargetUrl("https://github.com/\\w+/\\w+")
@HelpUrl("https://github.com/\\w+")
public class GithubRepo {
    @ExtractBy("//h1[@class='public']/strong/a/text()")
    private String name;
    
    @ExtractByUrl("https://github\\.com/(\\w+)/.*")
    private String author;
    
    @ExtractBy("//div[@id='readme']/tidyText()")
    private String readme;
}
```

Sources: [README.md:52-107](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java:18-42](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java:15-25]()

## Selector System

WebMagic provides a powerful and flexible selection system for extracting content from web pages:

```mermaid
classDiagram
    class Selectable {
        <<interface>>
        +xpath(String) Selectable
        +$(String) Selectable
        +regex(String) Selectable
        +links() Selectable
        +get() String
        +all() List~String~
    }
    
    class Html {
        +Html(String)
        +getDocument()
    }
    
    class Selector {
        <<interface>>
    }
    
    class XpathSelector
    class CssSelector
    class RegexSelector
    class JsonPathSelector
    
    Selectable <|.. Html
    
    Selector <|.. XpathSelector
    Selector <|.. CssSelector
    Selector <|.. RegexSelector
    Selector <|.. JsonPathSelector
    
    Html --> Selector : uses
```

The selector system supports:

- **XPath**: For structured HTML extraction
- **CSS**: Familiar CSS selector syntax
- **Regular Expressions**: For pattern-based extraction
- **JsonPath**: For extracting from JSON responses

Selectors can be chained together to refine selections and are used in both programming models.

Sources: [webmagic-core/pom.xml:17-72](), [README.md:52-80]()

## Getting Started

To use WebMagic in your project, add the following Maven dependencies:

```xml
<dependency>
    <groupId>us.codecraft</groupId>
    <artifactId>webmagic-core</artifactId>
    <version>${webmagic.version}</version>
</dependency>
<dependency>
    <groupId>us.codecraft</groupId>
    <artifactId>webmagic-extension</artifactId>
    <version>${webmagic.version}</version>
</dependency>
```

For more specific functionality, you may need to include additional modules like `webmagic-selenium` or `webmagic-saxon`.

For practical examples, see the [Sample Applications](#4.3) page or browse the examples in the `webmagic-samples` module.

Sources: [README.md:21-46](), [webmagic-samples/pom.xml:17-48]()

---

