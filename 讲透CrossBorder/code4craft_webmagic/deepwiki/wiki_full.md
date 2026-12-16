# Page: Overview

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

# Page: Project Structure and Modules

# Project Structure and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [src/site/site.xml](src/site/site.xml)
- [webmagic-core/pom.xml](webmagic-core/pom.xml)
- [webmagic-coverage/pom.xml](webmagic-coverage/pom.xml)
- [webmagic-extension/pom.xml](webmagic-extension/pom.xml)
- [webmagic-samples/pom.xml](webmagic-samples/pom.xml)
- [webmagic-saxon/pom.xml](webmagic-saxon/pom.xml)
- [webmagic-scripts/pom.xml](webmagic-scripts/pom.xml)
- [webmagic-selenium/pom.xml](webmagic-selenium/pom.xml)

</details>



This document provides a detailed overview of WebMagic's module organization and dependencies. WebMagic is structured as a multi-module Maven project, with each module focusing on specific functionality to maintain separation of concerns and enable selective inclusion based on project requirements. For information about the overall architecture and design patterns, see [Core Architecture](#1.2).

## Overview of Modules

WebMagic consists of seven main Maven modules, each with a specific purpose in the crawler framework ecosystem:

```mermaid
graph TD
    subgraph "WebMagic Framework"
        Core["webmagic-core
        (Core Functionality)"]
        
        Extension["webmagic-extension
        (Advanced Features)"]
        
        Scripts["webmagic-scripts
        (Scripting Support)"]
        
        Selenium["webmagic-selenium
        (Browser Rendering)"]
        
        Saxon["webmagic-saxon
        (XPath 2.0 Support)"]
        
        Samples["webmagic-samples
        (Example Implementations)"]
        
        Coverage["webmagic-coverage
        (Test Coverage)"]
    end
    
    Core --> Extension
    Core --> Scripts
    Core --> Selenium
    Core --> Saxon
    Core --> Samples
    
    Extension --> Scripts
    Extension --> Samples
    
    Core -.-> Coverage
    Extension -.-> Coverage
    Scripts -.-> Coverage
    Selenium -.-> Coverage
    Saxon -.-> Coverage
    Samples -.-> Coverage
```

Sources: [pom.xml:82-90](), [webmagic-coverage/pom.xml:25-56]()

## Module Descriptions

### webmagic-core

The foundation module of WebMagic that implements the core crawler functionality. It contains the essential components needed for web crawling:

- **Spider**: The central control component that orchestrates the crawling process
- **Downloader**: Handles downloading pages from the web
- **PageProcessor**: Processes downloaded pages and extracts data
- **Scheduler**: Manages URL queues and prevents duplicate crawling
- **Pipeline**: Processes and stores extracted data
- **Selectors**: Tools for extracting content from pages (XPath, CSS, Regex, etc.)

This module aims to be a minimalist but complete implementation of a web crawler, serving as a reference for understanding crawler architecture.

#### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| httpclient | Handles HTTP requests |
| commons-lang3 | Common utilities |
| xsoup | XPath selector implementation |
| slf4j-api | Logging functionality |
| commons-collections4 | Collection utilities |
| commons-io | IO utilities |
| json-path | JSON parsing and extraction |
| fastjson | Fast JSON processing |

Sources: [webmagic-core/pom.xml:17-72](), [README-zh.md:66-69]()

### webmagic-extension

Builds on the core module to provide enhanced functionality and convenience features:

- **Annotation-based Extraction**: Define crawlers using POJOs and annotations
- **OOSpider**: Object-oriented spider implementation for model-driven extraction
- **Advanced Schedulers**: Includes Redis-based distributed scheduler
- **Monitoring Systems**: JMX-based monitoring
- **Additional Pipelines**: More options for data persistence

This module makes WebMagic more user-friendly and powerful for real-world applications.

#### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| webmagic-core | Core functionality |
| jedis | Redis client for distributed crawling |
| guava | Google's Java utility libraries |
| lombok | Reduces boilerplate code |

Sources: [webmagic-extension/pom.xml:17-43](), [README-zh.md:70-73]()

### webmagic-scripts

Provides support for writing WebMagic crawlers in various scripting languages:

- JavaScript
- Ruby (via JRuby)
- Python (via Jython)
- Kotlin

This module enables non-Java developers to use WebMagic or to create quick prototypes without a full Java project setup.

#### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| jruby | Ruby language support |
| kotlin-stdlib | Kotlin language support |
| jython | Python language support |
| commons-cli | Command-line interface utilities |

Sources: [webmagic-scripts/pom.xml:20-61](), [pom.xml:238-245]()

### webmagic-selenium

Integrates WebMagic with Selenium to handle JavaScript-heavy websites:

- **SeleniumDownloader**: Downloads using a real browser
- **PhantomJSDownloader**: Uses headless PhantomJS browser
- **WebDriverPool**: Manages browser instances

This module is essential for crawling modern web applications that require JavaScript execution.

#### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| selenium-java | Browser automation |
| phantomjsdriver | Headless browser support |

Sources: [webmagic-selenium/pom.xml:17-31](), [README-zh.md:80-82]()

### webmagic-saxon

Provides integration with the Saxon XSLT and XPath processor:

- **Xpath2Selector**: Advanced XPath 2.0 capabilities
- Enables more powerful XML/HTML parsing options

This module is useful when the standard XPath 1.0 capabilities are insufficient.

#### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| Saxon-HE | XPath 2.0 and XSLT processing |
| htmlcleaner | HTML parsing and cleaning |

Sources: [webmagic-saxon/pom.xml:17-35](), [README-zh.md:76-79]()

### webmagic-samples

Contains example implementations of WebMagic crawlers:

- Sample crawlers for various websites
- Demonstrates best practices and common patterns
- Serves as a learning resource

#### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| mapdb | Embedded database engine |
| jackson-* | JSON processing libraries |

Sources: [webmagic-samples/pom.xml:17-48](), [README.md:119]()

### webmagic-coverage

Utility module for measuring test coverage across all modules:

- Aggregates JaCoCo reports
- Not part of the runtime framework

Sources: [webmagic-coverage/pom.xml:1-74]()

## Module Dependencies

The following diagram shows the dependency relationships between the various modules and their external dependencies:

```mermaid
flowchart TD
    subgraph "Core"
        Core["webmagic-core"] --> HttpClient["Apache HttpClient"]
        Core --> XSoup["XSoup"]
        Core --> CommonsLang["Apache Commons Lang"]
        Core --> CommonsIO["Apache Commons IO"]
        Core --> JsonPath["JsonPath"]
        Core --> FastJson["FastJSON"]
        Core --> Slf4j["SLF4J"]
    end
    
    subgraph "Extension"
        Extension["webmagic-extension"] --> Core
        Extension --> Jedis["Jedis (Redis Client)"]
        Extension --> Guava["Google Guava"]
    end
    
    subgraph "Specialized Modules"
        Scripts["webmagic-scripts"] --> Core
        Scripts --> Extension
        Scripts --> JRuby["JRuby"]
        Scripts --> Jython["Jython"]
        Scripts --> Kotlin["Kotlin"]
        
        Selenium["webmagic-selenium"] --> Core
        Selenium --> SeleniumLib["Selenium WebDriver"]
        Selenium --> PhantomJS["PhantomJSDriver"]
        
        Saxon["webmagic-saxon"] --> Core
        Saxon --> SaxonLib["Saxon-HE"]
        Saxon --> HtmlCleaner["HtmlCleaner"]
    end
    
    subgraph "Examples & Utilities"
        Samples["webmagic-samples"] --> Core
        Samples --> Extension
        Samples --> MapDB["MapDB"]
        Samples --> Jackson["Jackson"]
        
        Coverage["webmagic-coverage"] -.-> Core
        Coverage -.-> Extension
        Coverage -.-> Scripts
        Coverage -.-> Selenium
        Coverage -.-> Saxon
        Coverage -.-> Samples
    end
```

Sources: [pom.xml:125-276](), [webmagic-core/pom.xml:17-72](), [webmagic-extension/pom.xml:17-43](), [webmagic-scripts/pom.xml:20-61](), [webmagic-selenium/pom.xml:17-31](), [webmagic-saxon/pom.xml:17-35](), [webmagic-samples/pom.xml:17-48](), [webmagic-coverage/pom.xml:25-56]()

## Module Usage Guidelines

### Minimum Configuration

For basic web crawling with minimal dependencies, include only the core module:

```xml
<dependency>
    <groupId>us.codecraft</groupId>
    <artifactId>webmagic-core</artifactId>
    <version>${webmagic.version}</version>
</dependency>
```

### Standard Configuration

For most applications, including annotation support and advanced features:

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

### Extended Configuration

Add specialized modules as needed:

```xml
<!-- For JavaScript-heavy websites -->
<dependency>
    <groupId>us.codecraft</groupId>
    <artifactId>webmagic-selenium</artifactId>
    <version>${webmagic.version}</version>
</dependency>

<!-- For XPath 2.0 support -->
<dependency>
    <groupId>us.codecraft</groupId>
    <artifactId>webmagic-saxon</artifactId>
    <version>${webmagic.version}</version>
</dependency>

<!-- For scripting support -->
<dependency>
    <groupId>us.codecraft</groupId>
    <artifactId>webmagic-scripts</artifactId>
    <version>${webmagic.version}</version>
</dependency>
```

Sources: [README.md:25-34](), [README-zh.md:39-48]()

## Artifact Information

WebMagic is published to Maven Central under the group ID `us.codecraft`. The current version at the time of this documentation is 1.0.4-SNAPSHOT.

| Property | Value |
|----------|-------|
| Group ID | us.codecraft |
| Artifact ID (parent) | webmagic |
| Version | 1.0.4-SNAPSHOT |
| License | Apache License 2.0 |
| Required Java Version | 11+ |

Sources: [pom.xml:15-22](), [pom.xml:75-80]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java](webmagic-core/src/main/java/us/codecraft/webmagic/Page.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java](webmagic-core/src/main/java/us/codecraft/webmagic/Request.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java](webmagic-core/src/main/java/us/codecraft/webmagic/Site.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java](webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/HttpConstant.java](webmagic-core/src/main/java/us/codecraft/webmagic/utils/HttpConstant.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java](webmagic-extension/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java)

</details>



This document provides a comprehensive overview of WebMagic's core architecture, explaining the fundamental components, their interactions, and the underlying design principles. For information about specific modules such as the Downloader System or Selector System, refer to their dedicated pages in the documentation ([Downloader System](#2.2) and [Page Processing and Selectors](#2.3)).

## Architectural Overview

WebMagic is designed as a modular crawler framework with clearly separated concerns. The architecture is inspired by Python's Scrapy framework and follows the principle of component-based design. This approach provides flexibility and extensibility, allowing users to customize or replace individual components without disrupting the rest of the system.

```mermaid
graph TD
    subgraph "Core Components"
        Spider["Spider\n(Orchestrator)"]
        Downloader["Downloader\n(Web Page Fetcher)"]
        PageProcessor["PageProcessor\n(Content Extractor)"]
        Scheduler["Scheduler\n(URL Manager)"]
        Pipeline["Pipeline\n(Data Persistence)"]
    end
    
    Spider --> Downloader
    Spider --> PageProcessor
    Spider --> Scheduler
    Spider --> Pipeline
    
    subgraph "Data Flow"
        Request[/"Request"/]
        Page[/"Page"/]
        ResultItems[/"ResultItems"/]
    end
    
    Scheduler --> Request
    Request --> Downloader
    Downloader --> Page
    Page --> PageProcessor
    PageProcessor --> ResultItems
    ResultItems --> Pipeline
    PageProcessor -.-> |"Extract new URLs"| Scheduler
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java](), [README.md]()

## Core Components

WebMagic consists of five primary components that handle different aspects of the crawling process:

| Component | Responsibility | Interface/Primary Implementation |
|-----------|----------------|----------------------------------|
| Spider | Central orchestrator that coordinates the crawling process | `Spider` class |
| Downloader | Fetches web content from URLs | `Downloader` interface, `HttpClientDownloader` class |
| PageProcessor | Extracts useful information from pages and finds new URLs | `PageProcessor` interface |
| Scheduler | Manages URLs to be crawled and prevents duplicates | `Scheduler` interface, `QueueScheduler` class |
| Pipeline | Processes and stores extracted data | `Pipeline` interface, various implementations |

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java]()

## Spider: The Central Controller

Spider is the entry point and the main controller of the crawling process. It coordinates all components and manages the execution flow.

```mermaid
classDiagram
    class Spider {
        -Downloader downloader
        -List~Pipeline~ pipelines
        -PageProcessor pageProcessor
        -Scheduler scheduler
        -Site site
        -int threadNum
        -CountableThreadPool threadPool
        +create(PageProcessor) Spider
        +run() void
        +addUrl(String) Spider
        +setScheduler(Scheduler) Spider
        +addPipeline(Pipeline) Spider
        +setDownloader(Downloader) Spider
        +thread(int) Spider
        +start() void
        +stop() void
    }
    
    class Task {
        <<interface>>
        +getUUID() String
        +getSite() Site
    }
    
    Spider ..|> Task: implements
    Spider o-- Downloader: uses
    Spider o-- "1..*" Pipeline: uses
    Spider o-- PageProcessor: uses
    Spider o-- Scheduler: uses
    Spider o-- Site: configures with
```

The Spider class implements a fluent API for configuration:

```java
Spider.create(new GithubRepoPageProcessor())
      .addUrl("https://github.com/code4craft")
      .addPipeline(new ConsolePipeline())
      .thread(5)
      .run();
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:62-785](), [README.md:77-79]()

## Component Interactions and Execution Flow

The typical execution flow in WebMagic follows these steps:

```mermaid
sequenceDiagram
    participant Spider
    participant Scheduler
    participant Downloader
    participant PageProcessor
    participant Pipeline
    
    Spider->>Spider: initComponent()
    Spider->>Scheduler: push(seedRequests)
    
    loop while URLs exist and not stopped
        Spider->>Scheduler: poll(task)
        alt URL available
            Scheduler-->>Spider: Request
            Spider->>Downloader: download(request, task)
            Downloader-->>Spider: Page
            
            alt download success
                Spider->>PageProcessor: process(page)
                PageProcessor->>Page: putField(extractedData)
                PageProcessor->>Page: addTargetRequests(newUrls)
                
                alt !page.isSkip()
                    loop for each pipeline
                        Spider->>Pipeline: process(resultItems, task)
                    end
                end
                
                Spider->>Scheduler: push(newRequests)
            else download failed
                Spider->>Spider: onDownloaderFail(request)
                Spider->>Scheduler: retry(request) if configured
            end
        else no URL available
            Spider->>Spider: wait or exit
        end
    end
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:300-361](), [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:434-470]()

## Key Data Structures

### Request

The Request class represents a URL to be crawled, with associated metadata:

```mermaid
classDiagram
    class Request {
        -String url
        -String method
        -HttpRequestBody requestBody
        -Map~String, Object~ extras
        -Map~String, String~ cookies
        -Map~String, String~ headers
        -long priority
        -boolean binaryContent
        -String charset
        +getUrl() String
        +setUrl(String) Request
        +addCookie(String, String) Request
        +addHeader(String, String) Request
        +setPriority(long) Request
        +getExtras() Map~String, Object~
        +putExtra(String, Object) Request
    }
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java:19-216]()

### Page

The Page class encapsulates a downloaded web page and provides methods for extraction:

```mermaid
classDiagram
    class Page {
        -Request request
        -ResultItems resultItems
        -Html html
        -Json json
        -String rawText
        -Selectable url
        -Map~String, List~String~~ headers
        -int statusCode
        -boolean downloadSuccess
        -byte[] bytes
        -List~Request~ targetRequests
        +getHtml() Html
        +getJson() Json
        +putField(String, Object) void
        +addTargetRequest(String) void
        +addTargetRequests(Iterable~String~) void
        +getUrl() Selectable
        +getResultItems() ResultItems
        +setSkip(boolean) Page
    }
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java:29-339]()

### Site

The Site class maintains configuration for crawling a specific website:

```mermaid
classDiagram
    class Site {
        -String domain
        -String userAgent
        -Map~String, String~ defaultCookies
        -Map~String, String~ headers
        -String charset
        -int sleepTime
        -int retryTimes
        -int cycleRetryTimes
        -int timeOut
        -Set~Integer~ acceptStatCode
        +static me() Site
        +setDomain(String) Site
        +setUserAgent(String) Site
        +addCookie(String, String) Site
        +setCharset(String) Site
        +setSleepTime(int) Site
        +setRetryTimes(int) Site
        +setTimeOut(int) Site
        +toTask() Task
    }
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java:19-433]()

## Design Patterns

WebMagic employs several design patterns to achieve a clean, maintainable architecture:

1. **Component Pattern**: The system is divided into interchangeable components (Downloader, Scheduler, etc.)
2. **Builder Pattern**: Spider uses a fluent API for configuration
3. **Strategy Pattern**: Different implementations of components can be swapped (e.g., different Downloaders)
4. **Factory Method**: Static methods like `Spider.create()` simplify object creation
5. **Chain of Responsibility**: Multiple Pipelines process data sequentially

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:115-118](), [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:222-226]()

## Thread Management

WebMagic supports multi-threaded crawling to improve performance:

```mermaid
graph TD
    subgraph "Threading Model"
        Spider["Spider"] --> ThreadPool["CountableThreadPool"]
        ThreadPool --> Thread1["Thread 1: Process Request"]
        ThreadPool --> Thread2["Thread 2: Process Request"]
        ThreadPool --> ThreadN["Thread N: Process Request"]
        
        Thread1 --> ProcessRequest["processRequest()\n1. Download\n2. Process\n3. Extract data\n4. Add new URLs"]
        Thread2 --> ProcessRequest
        ThreadN --> ProcessRequest
    end
```

The Spider's `thread(int threadNum)` method configures the number of concurrent threads. Each thread independently processes requests from the Scheduler, making WebMagic naturally concurrent.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:339-353](), [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:613-619]()

## Extensibility

WebMagic's architecture is designed for extensibility at every level:

### Downloader Extensions

Users can implement the Downloader interface for custom download behavior, such as handling JavaScript-heavy sites with Selenium.

```mermaid
classDiagram
    class Downloader {
        <<interface>>
        +download(Request, Task) Page
        +setThread(int) void
    }
    
    class AbstractDownloader {
        <<abstract>>
        #onSuccess(Page, Task) void
        #onError(Request, Exception) void
    }
    
    class HttpClientDownloader {
        -HttpClientGenerator httpClientGenerator
        -HttpUriRequestConverter httpUriRequestConverter
        -ProxyProvider proxyProvider
        +download(Request, Task) Page
    }
    
    Downloader <|.. AbstractDownloader
    AbstractDownloader <|-- HttpClientDownloader
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java:15-31](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:32-134]()

### Pipeline Extensions

Users can implement custom Pipelines to process extracted data as needed:

```mermaid
classDiagram
    class Pipeline {
        <<interface>>
        +process(ResultItems, Task) void
    }
    
    class ConsolePipeline {
        +process(ResultItems, Task) void
    }
    
    class FilePipeline {
        -String path
        +process(ResultItems, Task) void
    }
    
    class JsonFilePipeline {
        -String path
        +process(ResultItems, Task) void
    }
    
    Pipeline <|.. ConsolePipeline
    Pipeline <|.. FilePipeline
    Pipeline <|.. JsonFilePipeline
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:222-226]()

## Error Handling and Resilience

WebMagic includes built-in mechanisms for handling errors and ensuring crawler resilience:

1. **Automatic retries**: Configurable via `Site.setRetryTimes()` and `Site.setCycleRetryTimes()`
2. **Error callbacks**: Through `SpiderListener` interface
3. **Download failure handling**: In `Spider.onDownloaderFail()`
4. **Resumable crawling**: Using `FileCacheQueueScheduler`

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:463-484](), [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java:289-311]()

## Summary

WebMagic's core architecture is based on a modular design with five primary components: Spider, Downloader, PageProcessor, Scheduler, and Pipeline. The architecture follows a clear separation of concerns, making it highly extensible and customizable. The Spider component orchestrates the entire crawling process, coordinating the other components to download pages, process content, and store results.

This design allows for easy extension and customization while maintaining a simple API for common crawling tasks. Users can implement their own components or use the built-in implementations for different crawling scenarios.

Sources: [README.md:10-17](), [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:32-61]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java](webmagic-core/src/main/java/us/codecraft/webmagic/Page.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java](webmagic-core/src/main/java/us/codecraft/webmagic/Request.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java](webmagic-core/src/main/java/us/codecraft/webmagic/Site.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java](webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java](webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/SimplePageProcessor.java](webmagic-core/src/main/java/us/codecraft/webmagic/processor/SimplePageProcessor.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/processor/PageProcessorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/processor/PageProcessorTest.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/InfoQMiniBookProcessor.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/InfoQMiniBookProcessor.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/IteyeBlogProcessor.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/IteyeBlogProcessor.java)

</details>



This page describes the main components that form the core of the WebMagic web crawling framework. WebMagic's architecture is built around a set of clearly defined components that work together to perform web crawling tasks. Understanding these components is essential for effectively using and extending the framework.

For information about the project's overall structure and architecture, see [Overview](#1) and [Project Structure and Modules](#1.1).

## Component Architecture

WebMagic follows a modular design pattern that separates the concerns of web crawling into distinct components. This approach makes the framework flexible and extensible.

```mermaid
classDiagram
    direction LR
    class Spider {
        -Downloader downloader
        -List~Pipeline~ pipelines
        -PageProcessor pageProcessor
        -Scheduler scheduler
        -Site site
        +run()
        +addUrl()
        +addRequest()
        +setDownloader()
        +addPipeline()
        +setScheduler()
    }
    
    class Downloader {
        <<interface>>
        +Page download(Request, Task)
        +setThread(int)
    }
    
    class PageProcessor {
        <<interface>>
        +void process(Page)
        +Site getSite()
    }
    
    class Scheduler {
        <<interface>>
        +void push(Request, Task)
        +Request poll(Task)
    }
    
    class Pipeline {
        <<interface>>
        +void process(ResultItems, Task)
    }
    
    Spider --> Downloader : uses
    Spider --> PageProcessor : uses
    Spider --> Scheduler : uses
    Spider --> Pipeline : uses
    
    note for Spider "Orchestrates the crawling process"
    note for Downloader "Downloads web pages"
    note for PageProcessor "Extracts data from pages"
    note for Scheduler "Manages URL queue"
    note for Pipeline "Processes extracted data"
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:62-785]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java:23-42]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java:15-24]()

## Data Flow

The following diagram illustrates how data flows through the WebMagic components during the crawling process:

```mermaid
flowchart TD
    Start([Start]) --> Spider["Spider"]
    Spider --> |1. Gets URL| Scheduler["Scheduler"]
    Scheduler --> |2. Returns Request| Spider
    Spider --> |3. Sends Request| Downloader["Downloader"]
    Downloader --> |4. Returns Page| Spider
    Spider --> |5. Processes Page| PageProcessor["PageProcessor"]
    PageProcessor --> |6a. Adds new URLs| Scheduler
    PageProcessor --> |6b. Puts extracted data| ResultItems["ResultItems"]
    Spider --> |7. Sends ResultItems| Pipeline["Pipeline"]
    Pipeline --> |8. Persists data| Storage[("Storage\n(file, console, etc.)")]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Spider,Scheduler,Downloader,PageProcessor,Pipeline component;
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:302-360]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:434-461]()

## Spider

The Spider class is the central coordinator of the crawling process. It orchestrates all other components and manages the entire crawling lifecycle.

### Key Features

- Creates and initializes all components
- Manages crawler threads
- Handles the crawl lifecycle (start, run, stop)
- Provides fluent API for configuration
- Supports both synchronous and asynchronous execution

### Basic Usage

```java
// Create a spider with a custom page processor
Spider spider = Spider.create(new MyPageProcessor())
    .addUrl("https://example.com")           // Add starting URL
    .addPipeline(new ConsolePipeline())      // Add output pipeline
    .thread(5);                              // Set thread count

// Run the spider
spider.run();  // Synchronous execution
// or
spider.start(); // Asynchronous execution
```

### Key Methods

- `create(PageProcessor)`: Static factory method to create a Spider instance
- `addUrl(String)`: Add a URL to crawl
- `addRequest(Request)`: Add a customized request to crawl
- `setDownloader(Downloader)`: Set the downloader implementation
- `setScheduler(Scheduler)`: Set the scheduler implementation
- `addPipeline(Pipeline)`: Add a data processing pipeline
- `run()`: Run the spider synchronously
- `start()`: Run the spider asynchronously
- `stop()`: Stop the running spider

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:62-785]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:115-117]() (create method)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:528-533]() (addUrl method)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:302-360]() (run method)

## Downloader

The Downloader is responsible for fetching web pages from the internet. The primary implementation is `HttpClientDownloader`, which uses Apache HttpClient to perform HTTP requests.

### HttpClientDownloader

This is the default downloader implementation that:
- Handles HTTP/HTTPS requests
- Manages connection pools for performance
- Supports proxies, cookies, and custom headers
- Detects page encoding/charset
- Creates `Page` objects from HTTP responses

```mermaid
classDiagram
    direction TB
    class Downloader {
        <<interface>>
        +Page download(Request, Task)
        +setThread(int)
    }
    
    class AbstractDownloader {
        <<abstract>>
        #onSuccess(Page, Task)
        #onError(Page, Task, Exception)
    }
    
    class HttpClientDownloader {
        -Map~String, HttpClient~ httpClients
        -HttpClientGenerator httpClientGenerator
        -HttpUriRequestConverter httpUriRequestConverter
        -ProxyProvider proxyProvider
        +Page download(Request, Task)
        +setProxyProvider(ProxyProvider)
        -CloseableHttpClient getHttpClient(Site)
    }
    
    class HttpClientGenerator {
        -PoolingHttpClientConnectionManager connectionManager
        +CloseableHttpClient getClient(Site)
        +setPoolSize(int)
    }
    
    class HttpUriRequestConverter {
        +HttpClientRequestContext convert(Request, Site, Proxy)
    }
    
    Downloader <|.. AbstractDownloader
    AbstractDownloader <|-- HttpClientDownloader
    HttpClientDownloader --> HttpClientGenerator : uses
    HttpClientDownloader --> HttpUriRequestConverter : uses
```

### Download Process

1. The Spider passes a Request object to the Downloader
2. The Downloader converts the Request to an HttpUriRequest using HttpUriRequestConverter
3. It executes the request using an HttpClient from the pool
4. It processes the HTTP response, detects charset, and extracts content
5. It creates and returns a Page object with the content and metadata

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:32-134]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java:32-119]()

## Page

The Page class is a crucial data structure that:
- Holds the downloaded content (HTML, binary data, etc.)
- Provides extraction capabilities through selectors
- Contains metadata about the request and response
- Stores extracted results for pipelines
- Manages new URLs to be added to the scheduler

### Structure

```mermaid
classDiagram
    direction TB
    class Page {
        -Request request
        -ResultItems resultItems
        -Html html
        -String rawText
        -Selectable url
        -Map~String,List~String~~ headers
        -int statusCode
        -boolean downloadSuccess
        -List~Request~ targetRequests
        +getHtml()
        +getUrl()
        +addTargetRequest(String)
        +addTargetRequests(Iterable)
        +putField(String, Object)
        +setSkip(boolean)
    }
    
    class ResultItems {
        -Map~String,Object~ fields
        -Request request
        -boolean skip
        +put(String, Object)
        +get(String)
        +getAll()
    }
    
    class Request {
        -String url
        -String method
        -HttpRequestBody requestBody
        -Map~String,Object~ extras
        -Map~String,String~ cookies
        -Map~String,String~ headers
        -long priority
        -boolean binaryContent
    }
    
    Page --> ResultItems : contains
    Page --> Request : references
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java:29-339]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java:19-216]()

## PageProcessor

The PageProcessor interface defines how to process a downloaded page. It's where you implement your crawling logic, including:
- URL discovery (identifying which links to follow)
- Data extraction (parsing the page to extract structured data)
- Site configuration (setting up crawling parameters)

### Implementation

```java
public interface PageProcessor {
    /**
     * Process the page, extract URLs to fetch, extract data and store
     */
    void process(Page page);
    
    /**
     * Get the site settings
     */
    default Site getSite() {
        return Site.me();
    }
}
```

### Examples

A simple implementation example:

```java
public class SimplePageProcessor implements PageProcessor {
    
    private String urlPattern;
    private Site site;
    
    public SimplePageProcessor(String urlPattern) {
        this.site = Site.me();
        this.urlPattern = "(" + urlPattern.replace(".", "\\.").replace("*", "[^\"'#]*") + ")";
    }
    
    @Override
    public void process(Page page) {
        // Add URLs matching pattern to scheduler
        List<String> requests = page.getHtml().links().regex(urlPattern).all();
        page.addTargetRequests(requests);
        
        // Extract data
        page.putField("title", page.getHtml().xpath("//title"));
        page.putField("html", page.getHtml().toString());
        page.putField("content", page.getHtml().smartContent());
    }
    
    @Override
    public Site getSite() {
        return site;
    }
}
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java:23-42]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/SimplePageProcessor.java:14-44]()

## Site

The Site class contains configuration for a crawling task, including:
- Domain information
- Cookies and headers
- User agent
- Proxy settings
- Retry and timeout settings
- Character encoding

### Key Configuration Options

```java
Site site = Site.me()
    .setDomain("example.com")                      // Set domain
    .setUserAgent("Mozilla/5.0...")                // Set user agent
    .addCookie("name", "value")                    // Add cookie
    .addHeader("Referer", "https://example.com")   // Add header
    .setCharset("UTF-8")                           // Set charset
    .setTimeOut(10000)                             // Set timeout (ms)
    .setRetryTimes(3)                              // Set retry times
    .setSleepTime(1000);                           // Set sleep time between requests (ms)
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java:19-433]()

## Scheduler

The Scheduler manages the queue of URLs to be crawled and handles duplicate removal. WebMagic provides several implementations:

- **QueueScheduler**: Simple in-memory queue
- **PriorityScheduler**: Prioritized queue
- **FileCacheQueueScheduler**: Persistent queue with file backing
- **RedisScheduler**: Distributed queue using Redis (in extension module)

### Interface

```java
public interface Scheduler {
    /**
     * Add a URL to queue
     */
    void push(Request request, Task task);
    
    /**
     * Get a URL to crawl
     */
    Request poll(Task task);
}
```

### Deduplication

Most scheduler implementations extend `DuplicateRemovedScheduler`, which uses a `DuplicateRemover` to avoid crawling the same URL multiple times.

```mermaid
classDiagram
    direction TB
    class Scheduler {
        <<interface>>
        +push(Request, Task)
        +poll(Task)
    }
    
    class DuplicateRemovedScheduler {
        <<abstract>>
        #DuplicateRemover duplicateRemover
        +push(Request, Task)
        +poll(Task)
    }
    
    class QueueScheduler {
        -BlockingQueue~Request~ queue
    }
    
    class PriorityScheduler {
        -PriorityBlockingQueue~Request~ priorityQueue
    }
    
    Scheduler <|.. DuplicateRemovedScheduler
    DuplicateRemovedScheduler <|-- QueueScheduler
    DuplicateRemovedScheduler <|-- PriorityScheduler
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:176-199]() (setScheduler method)

## Pipeline

The Pipeline interface handles the output processing of extracted data. It's where you define how to store or process the data after it's been extracted.

### Interface

```java
public interface Pipeline {
    /**
     * Process extracted results
     */
    void process(ResultItems resultItems, Task task);
}
```

### Built-in Pipelines

1. **ConsolePipeline**: Outputs data to the console (default)
2. **FilePipeline**: Saves data to files
3. **JsonFilePipeline**: Saves data as JSON files (in extension module)

### Example: ConsolePipeline

```java
public class ConsolePipeline implements Pipeline {
    @Override
    public void process(ResultItems resultItems, Task task) {
        System.out.println("get page: " + resultItems.getRequest().getUrl());
        for (Map.Entry<String, Object> entry : resultItems.getAll().entrySet()) {
            System.out.println(entry.getKey() + ":\t" + entry.getValue());
        }
    }
}
```

### Example: FilePipeline

```java
public class FilePipeline extends FilePersistentBase implements Pipeline {
    @Override
    public void process(ResultItems resultItems, Task task) {
        String path = this.path + PATH_SEPERATOR + task.getUUID() + PATH_SEPERATOR;
        try {
            PrintWriter printWriter = new PrintWriter(new OutputStreamWriter(
                new FileOutputStream(getFile(path + DigestUtils.md5Hex(
                    resultItems.getRequest().getUrl()) + ".html")), "UTF-8"));
            
            printWriter.println("url:\t" + resultItems.getRequest().getUrl());
            for (Map.Entry<String, Object> entry : resultItems.getAll().entrySet()) {
                if (entry.getValue() instanceof Iterable) {
                    // Handle iterable values
                } else {
                    printWriter.println(entry.getKey() + ":\t" + entry.getValue());
                }
            }
            printWriter.close();
        } catch (IOException e) {
            logger.warn("write file error", e);
        }
    }
}
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java:15-24]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java:15-24]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java:22-59]()

## Component Interaction

The following sequence diagram illustrates how these components interact during a typical crawling cycle:

```mermaid
sequenceDiagram
    participant Spider
    participant Scheduler
    participant Downloader
    participant PageProcessor
    participant Pipeline
    
    Spider->>Scheduler: poll(task)
    Scheduler-->>Spider: Request
    
    Spider->>Downloader: download(request, task)
    Downloader-->>Spider: Page
    
    Spider->>PageProcessor: process(page)
    PageProcessor->>Page: addTargetRequests(urls)
    PageProcessor->>Page: putField(key, value)
    
    Spider->>Scheduler: push(newRequests, task)
    
    Spider->>Pipeline: process(resultItems, task)
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:302-360]() (run method)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:434-461]() (processRequest method)

## Request and Response Objects

### Request

The Request class encapsulates a URL to be crawled with additional information:

- URL to crawl
- HTTP method (GET, POST, etc.)
- Headers and cookies
- Request body (for POST/PUT)
- Extra parameters
- Priority (for prioritized scheduling)

```java
Request request = new Request("https://example.com")
    .setMethod("POST")                              // Set HTTP method
    .addHeader("Referer", "https://example.com")    // Add header
    .addCookie("name", "value")                     // Add cookie
    .putExtra("key", "value")                       // Add extra parameter
    .setPriority(10);                               // Set priority
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java:19-216]()

### Page

The Page class holds the downloaded web content and provides methods for extracting data:

- Raw HTML content
- Selectable objects for extraction (HTML, XPath, CSS, Regex)
- URL and status information
- Methods for adding new URLs to crawl
- Methods for storing extracted data

```java
// Extract data using XPath
String title = page.getHtml().xpath("//title/text()").get();

// Store extracted data
page.putField("title", title);

// Add new URL to crawl
page.addTargetRequest("https://example.com/newpage");
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java:29-339]()

## Summary

WebMagic's core components work together to provide a flexible, powerful web crawling framework:

1. **Spider**: Orchestrates the crawling process
2. **Downloader**: Fetches web pages
3. **PageProcessor**: Extracts data and identifies new URLs
4. **Scheduler**: Manages the URL queue
5. **Pipeline**: Processes and stores extracted data

Each component is designed to be modular and replaceable, allowing for extensive customization and extension of the framework. Understanding these core components is essential for effectively using WebMagic for web crawling tasks.

For more advanced features and extensions, see [Extension Features](#3).

---

# Page: Spider

# Spider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/HttpConstant.java](webmagic-core/src/main/java/us/codecraft/webmagic/utils/HttpConstant.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java](webmagic-extension/src/test/java/us/codecraft/webmagic/downloader/MockGithubDownloader.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java)
- [webmagic-samples/src/test/java/us/codecraft/webmagic/SpiderTest.java](webmagic-samples/src/test/java/us/codecraft/webmagic/SpiderTest.java)
- [webmagic-samples/src/test/java/us/codecraft/webmagic/processor/SinablogProcessorTest.java](webmagic-samples/src/test/java/us/codecraft/webmagic/processor/SinablogProcessorTest.java)

</details>



The Spider is the central orchestrating component of the WebMagic framework. It coordinates the entire web crawling process by connecting and managing interactions between various components including the Downloader, Scheduler, PageProcessor, and Pipeline.

## Purpose and Responsibility

The Spider component serves as the entry point for using WebMagic. It is responsible for:

1. Initializing and coordinating the web crawling workflow
2. Thread management for concurrent crawling
3. Lifecycle management (start, stop, and run operations)
4. Connecting other core components together

For information about what happens after a page is downloaded, see [Page Processing and Selectors](#2.3).

Sources: [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java]()

## Architecture and Component Relationships

The Spider is the central component that connects and coordinates all other WebMagic components. Below is a diagram illustrating Spider's position in the overall WebMagic architecture:

```mermaid
graph TD
    subgraph "Core Components"
        Spider["Spider"] --> Scheduler["Scheduler"]
        Spider --> Downloader["Downloader"]
        Spider --> PageProcessor["PageProcessor"]
        Spider --> Pipeline["Pipeline"]
    end

    Scheduler -.->|"poll()/push()"| RequestQueue["Request Queue"]
    Downloader -->|"download()"| Page["Page"]
    PageProcessor -->|"process()"| Page
    PageProcessor -->|"addTargetRequests()"| Scheduler
    PageProcessor -->|"putField()"| ResultItems["ResultItems"]
    ResultItems -->|"process()"| Pipeline
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class Spider,Downloader,PageProcessor,Scheduler,Pipeline core;
```

Sources: [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java]()

## Crawling Workflow

The Spider orchestrates the following workflow for crawling web pages:

```mermaid
sequenceDiagram
    participant Spider
    participant Scheduler
    participant Downloader
    participant PageProcessor
    participant Pipeline
    
    loop Until no more requests
        Spider->>Scheduler: poll(task)
        Scheduler-->>Spider: request
        
        alt request exists
            Spider->>Downloader: download(request, task)
            Downloader-->>Spider: page
            Spider->>PageProcessor: process(page)
            
            PageProcessor->>Page: putField(key, value)
            PageProcessor->>Page: addTargetRequests(urls)
            
            Spider->>Scheduler: push(newRequests, task)
            
            Spider->>Pipeline: process(resultItems, task)
        end
    end
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java](), [webmagic-samples/src/test/java/us/codecraft/webmagic/processor/SinablogProcessorTest.java]()

## Creating and Using Spider

The Spider class provides both static factory methods and builder-style API for configuration. Below are the common patterns for creating and using a Spider:

### Basic Usage Pattern

```java
// Create a spider with a page processor
Spider spider = Spider.create(new MyPageProcessor());

// Add initial URLs to crawl
spider.addUrl("https://example.com");

// Add pipelines for handling results
spider.addPipeline(new ConsolePipeline());

// Set thread count for concurrent crawling
spider.thread(5);

// Start the crawling process
spider.run();
```

### Advanced Configuration

Spider also supports more advanced configuration like:

1. Custom downloaders
2. Custom schedulers for URL management
3. Thread count control
4. Start/stop control for the crawling process

Sources: [webmagic-samples/src/test/java/us/codecraft/webmagic/SpiderTest.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java]()

## Spider API

The Spider class offers a rich API for configuring and controlling the crawling process:

| Method | Description |
|--------|-------------|
| `create(PageProcessor)` | Static factory method to create a Spider instance |
| `addUrl(String...)` | Add one or more URLs to crawl |
| `addRequest(Request...)` | Add custom Request objects to crawl |
| `thread(int)` | Set the number of threads for concurrent crawling |
| `addPipeline(Pipeline)` | Add a pipeline for result processing |
| `setScheduler(Scheduler)` | Set a custom scheduler implementation |
| `setDownloader(Downloader)` | Set a custom downloader implementation |
| `run()` | Start the crawling process in blocking mode |
| `start()` | Start the crawling process in non-blocking mode |
| `stop()` | Stop the crawling process |

Sources: [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java]()

## Spider Lifecycle Control

The Spider component supports different execution modes and lifecycle controls:

```mermaid
stateDiagram
    [*] --> Init: create()
    Init --> Running: start()/run()
    Running --> Stopped: stop()
    Stopped --> Running: start()
    Running --> [*]: complete
    
    note right of Init: Configure with URL, \nPipeline, Scheduler, etc.
    note right of Running: Multiple threads \ncrawling concurrently
    note right of Stopped: Can be restarted
```

The Spider's execution can be controlled using:

- `run()`: Starts the spider in blocking mode (current thread)
- `start()`: Starts the spider in non-blocking mode (separate threads)
- `stop()`: Stops the spider's crawling process

Sources: [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java:19-34]()

## Example Usage

Here's a complete example showing how to use Spider with other components:

```java
// Define a page processor
PageProcessor processor = new SimplePageProcessor("http://example.com/*");

// Create a spider with the processor
Spider spider = Spider.create(processor)
    // Add start URL
    .addUrl("http://example.com/")
    // Add pipeline to save results
    .addPipeline(new FilePipeline("/data/webmagic/"))
    // Use file cache scheduler to support resuming
    .scheduler(new FileCacheQueueScheduler("/data/webmagic/cache/"))
    // Set 5 threads for concurrent crawling
    .thread(5);

// Start the spider
spider.run();
```

This example shows how Spider connects all the components to create a complete web crawler.

Sources: [webmagic-samples/src/test/java/us/codecraft/webmagic/processor/SinablogProcessorTest.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java:44-47]()

## Thread Management

Spider manages multiple threads for concurrent crawling:

```mermaid
graph TD
    subgraph "Spider Thread Management"
        Spider["Spider"] --> ThreadPool["Thread Pool"]
        ThreadPool --> Thread1["Crawler Thread 1"]
        ThreadPool --> Thread2["Crawler Thread 2"]
        ThreadPool --> ThreadN["Crawler Thread N..."]
        
        Thread1 --> Workflow1["Crawling Workflow"]
        Thread2 --> Workflow2["Crawling Workflow"]
        ThreadN --> WorkflowN["Crawling Workflow"]
    end
    
    Workflow1 --> Components["Downloader/Processor/Pipeline"]
    Workflow2 --> Components
    WorkflowN --> Components
```

The thread count is configurable via the `thread(int)` method, allowing you to optimize performance based on available resources. Spider also informs other components (e.g., Downloader) about the thread count so they can optimize their internal resources accordingly.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java:26-30]()

## Integration with Other Components

Spider integrates with other core WebMagic components through interfaces:

1. **Downloader**: Spider passes requests to the Downloader which returns Page objects
2. **Scheduler**: Spider gets requests from and adds new requests to the Scheduler
3. **PageProcessor**: Spider gives pages to the PageProcessor for extraction and processing
4. **Pipeline**: Spider passes processed results to Pipelines for persistence

This modular design allows each component to be replaced with custom implementations.

Sources: [webmagic-core/src/test/java/us/codecraft/webmagic/SpiderTest.java:46-92](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/Downloader.java]()

## Summary

The Spider component serves as the central orchestrator of the WebMagic framework, providing:

1. A comprehensive API for configuring and controlling the crawling process
2. Thread management for concurrent crawling
3. Lifecycle control (start/stop/run)
4. Integration of all core components (Downloader, Scheduler, PageProcessor, Pipeline)

By understanding how Spider works and interacts with other components, you can effectively configure and customize WebMagic crawlers for various web scraping tasks.

---

# Page: Downloader System

# Downloader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java](webmagic-core/src/main/java/us/codecraft/webmagic/Page.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java](webmagic-core/src/main/java/us/codecraft/webmagic/Request.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java](webmagic-core/src/main/java/us/codecraft/webmagic/Site.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java](webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientGenerator.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientGenerator.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/model/HttpRequestBody.java](webmagic-core/src/main/java/us/codecraft/webmagic/model/HttpRequestBody.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/HtmlNode.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/HtmlNode.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/configurable/ExtractRule.java](webmagic-extension/src/main/java/us/codecraft/webmagic/configurable/ExtractRule.java)

</details>



The Downloader System is a core component in WebMagic responsible for fetching web pages from the internet. It handles all HTTP communication, converting WebMagic requests into native HTTP requests, executing them, and transforming the responses into Page objects for further processing. This document explains the architecture, components, and usage of the Downloader System.

For information about processing the downloaded pages, see [Page Processing and Selectors](#2.3). For information about proxy configuration specifically, see [Proxy Support](#2.2.1).

## Overview

The Downloader is the second core component in WebMagic's workflow. It sits between the Scheduler (which provides URLs to download) and the PageProcessor (which extracts data from downloaded pages).

```mermaid
flowchart LR
    subgraph "WebMagic Core Components"
        direction LR
        Scheduler["Scheduler"] --> |"provides Request"| Downloader["Downloader"]
        Downloader --> |"returns Page"| PageProcessor["PageProcessor"]
        PageProcessor --> |"extracts data"| Pipeline["Pipeline"]
        PageProcessor --> |"discovers URLs"| Scheduler
    end
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:434-446]()

## Architecture

The Downloader System consists of a simple interface hierarchy with various implementations and supporting components.

```mermaid
classDiagram
    class Downloader {
        <<interface>>
        +download(Request, Task) Page
        +setThread(int)
    }
    
    class AbstractDownloader {
        <<abstract>>
        #onSuccess(Page, Task)
        #onError(Page, Task, Exception)
    }
    
    class HttpClientDownloader {
        -Map~String, HttpClient~ httpClients
        -HttpClientGenerator httpClientGenerator
        -HttpUriRequestConverter httpUriRequestConverter
        -ProxyProvider proxyProvider
        +download(Request, Task) Page
        +setThread(int)
        #handleResponse(...) Page
        -getHttpClient(Site) HttpClient
    }
    
    class HttpClientGenerator {
        -PoolingHttpClientConnectionManager connectionManager
        +getClient(Site) HttpClient
        +setPoolSize(int)
    }
    
    class HttpUriRequestConverter {
        +convert(Request, Site, Proxy) HttpClientRequestContext
    }
    
    class HttpClientRequestContext {
        -HttpUriRequest httpUriRequest
        -HttpClientContext httpClientContext
    }
    
    Downloader <|-- AbstractDownloader
    AbstractDownloader <|-- HttpClientDownloader
    HttpClientDownloader --> HttpClientGenerator: uses
    HttpClientDownloader --> HttpUriRequestConverter: uses
    HttpUriRequestConverter --> HttpClientRequestContext: creates
```

Sources: 
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:32-134]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientGenerator.java:37-161]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java:32-119]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java:12-34]()

## Downloader Interface

The Downloader interface is the main abstraction of the system. It defines two primary methods:

1. `download(Request request, Task task)`: Downloads a web page according to the given request and returns a Page object.
2. `setThread(int thread)`: Sets the thread count for the downloader to control concurrency.

WebMagic provides several implementations with `HttpClientDownloader` being the default.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:278-286]()

## HttpClientDownloader

`HttpClientDownloader` is the default implementation of the Downloader interface. It uses Apache HttpClient to perform HTTP requests.

### Key Features

- HTTP client pooling by domain
- Support for different HTTP methods (GET, POST, etc.)
- Cookie management
- Custom header support
- Proxy support
- Charset detection
- Gzip compression
- Configurable timeouts
- SSL support (with certificate verification bypass)

### Download Process

```mermaid
sequenceDiagram
    participant Spider
    participant HttpClientDownloader
    participant HttpClientGenerator
    participant HttpUriRequestConverter
    participant ApacheHttpClient
    
    Spider->>HttpClientDownloader: download(request, task)
    HttpClientDownloader->>HttpClientDownloader: getHttpClient(task.getSite())
    HttpClientDownloader->>HttpClientGenerator: getClient(site)
    HttpClientGenerator-->>HttpClientDownloader: httpClient
    
    HttpClientDownloader->>HttpUriRequestConverter: convert(request, site, proxy)
    HttpUriRequestConverter-->>HttpClientDownloader: requestContext
    
    HttpClientDownloader->>ApacheHttpClient: execute(httpRequest, httpContext)
    ApacheHttpClient-->>HttpClientDownloader: httpResponse
    
    HttpClientDownloader->>HttpClientDownloader: handleResponse(request, charset, httpResponse, task)
    HttpClientDownloader-->>Spider: page
```

Sources: 
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:70-98]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:434-446]()

### Implementation Details

The `HttpClientDownloader` maintains a pool of HttpClient instances, one for each domain. This improves performance by reusing connections.

The download process follows these steps:

1. Get or create an HttpClient instance for the domain
2. Get a proxy if a ProxyProvider is configured
3. Convert the WebMagic Request to an HttpUriRequest
4. Execute the request and get an HttpResponse
5. Process the response to create a Page object
6. Handle success or error scenarios

```
Page download(Request request, Task task) {
    // Get HttpClient for this domain
    CloseableHttpClient httpClient = getHttpClient(task.getSite());
    
    // Get proxy if available
    Proxy proxy = proxyProvider != null ? proxyProvider.getProxy(request, task) : null;
    
    // Convert request
    HttpClientRequestContext requestContext = httpUriRequestConverter.convert(request, task.getSite(), proxy);
    
    try {
        // Execute request
        CloseableHttpResponse httpResponse = httpClient.execute(
            requestContext.getHttpUriRequest(), 
            requestContext.getHttpClientContext()
        );
        
        // Process response
        Page page = handleResponse(request, charset, httpResponse, task);
        onSuccess(page, task);
        return page;
    } catch (IOException e) {
        // Handle errors
        Page page = Page.ofFailure(request);
        onError(page, task, e);
        return page;
    } finally {
        // Return proxy if used
        if (proxyProvider != null && proxy != null) {
            proxyProvider.returnProxy(proxy, page, task);
        }
    }
}
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:70-98]()

## HttpClientGenerator

The `HttpClientGenerator` is responsible for creating and configuring Apache HttpClient instances. It handles:

1. Connection pooling with `PoolingHttpClientConnectionManager`
2. SSL configuration with certificate verification bypass
3. User-agent configuration
4. Gzip compression support
5. Cookie management
6. Socket configuration including timeouts
7. Retry handling

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientGenerator.java:37-161]()

## HttpUriRequestConverter

The `HttpUriRequestConverter` converts WebMagic's Request objects into Apache HttpClient's HttpUriRequest objects. It handles:

1. Selecting the appropriate HTTP method (GET, POST, etc.)
2. Setting request parameters and form data
3. Setting headers and cookies
4. Configuring proxy settings
5. Setting timeouts
6. Fixing malformed URLs

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java:32-119]()

## Request and Response Handling

### Request Handling

WebMagic's `Request` class provides various settings that affect the download behavior:

- URL to download
- HTTP method (GET, POST, etc.)
- Headers and cookies
- Request body for POST/PUT
- Charset
- Binary content flag
- Priority
- Extra data for custom processing

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java:19-216]()

### Response Processing

After downloading, the response is processed into a `Page` object:

1. The raw bytes are extracted from the response
2. The charset is detected from HTTP headers or content
3. For non-binary content, the raw text is set using the detected charset
4. Status code and headers are copied to the Page object
5. The URL and original request are associated with the Page

The resulting Page object contains:

- Raw text or binary content
- Status code
- URL
- Headers
- Original request
- Success/failure flag

```
Page handleResponse(Request request, String charset, HttpResponse httpResponse, Task task) {
    HttpEntity entity = httpResponse.getEntity();
    byte[] bytes = entity != null ? IOUtils.toByteArray(entity.getContent()) : new byte[0];
    String contentType = entity != null && entity.getContentType() != null ? 
                        entity.getContentType().getValue() : null;
    
    Page page = Page.ofSuccess(request);
    page.setBytes(bytes);
    
    if (!request.isBinaryContent()) {
        if (charset == null) {
            charset = getHtmlCharset(contentType, bytes, task);
        }
        page.setCharset(charset);
        page.setRawText(new String(bytes, charset));
    }
    
    page.setUrl(new PlainText(request.getUrl()));
    page.setRequest(request);
    page.setStatusCode(httpResponse.getStatusLine().getStatusCode());
    page.setHeaders(HttpClientUtils.convertHeaders(httpResponse.getAllHeaders()));
    
    return page;
}
```

Sources: 
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:105-125]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java:29-339]()

## Site Configuration

The `Site` class provides configuration for the Downloader:

```mermaid
classDiagram
    class Site {
        -String domain
        -String userAgent
        -Map~String, String~ cookies
        -String charset
        -int timeOut
        -int sleepTime
        -int retryTimes
        -boolean useGzip
        -Set~Integer~ acceptStatCode
        -Map~String, String~ headers
        +setUserAgent(String) Site
        +addCookie(String, String) Site
        +setTimeOut(int) Site
        +setRetryTimes(int) Site
        +addHeader(String, String) Site
    }
```

Key configuration options:

| Configuration | Description | Default |
|---------------|-------------|---------|
| Domain | Website domain | Auto-detected |
| User-Agent | Browser identifier | Empty string |
| Cookies | Site cookies | Empty |
| Charset | Character encoding | Auto-detected |
| TimeOut | Connection timeout (ms) | 5000 |
| SleepTime | Delay between requests (ms) | 5000 |
| RetryTimes | Number of immediate retries | 0 |
| CycleRetryTimes | Number of requeue retries | 0 |
| UseGzip | Enable gzip compression | true |
| AcceptStatCode | Accepted HTTP status codes | [200] |
| Headers | Custom HTTP headers | Empty |

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java:19-433]()

## Usage Examples

### Basic Usage

The Downloader is typically used through the Spider class:

```java
// Create a Spider with default HttpClientDownloader
Spider spider = Spider.create(new SimplePageProcessor("http://example.com/", "http://example.com/*"));
spider.run();  // Uses default HttpClientDownloader
```

### Custom Downloader

```java
// Create a custom downloader
HttpClientDownloader downloader = new HttpClientDownloader();
downloader.setThread(10);  // Set thread count

// Use it with a Spider
Spider.create(new SimplePageProcessor("http://example.com/", "http://example.com/*"))
    .setDownloader(downloader)
    .run();
```

### Site Configuration

```java
// Configure site settings that affect the downloader
Site site = Site.me()
    .setDomain("example.com")
    .setUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    .setTimeOut(10000)
    .setRetryTimes(3)
    .setCycleRetryTimes(3)
    .addHeader("Referer", "http://example.com");

// Use the site configuration with a Spider
Spider.create(new SimplePageProcessor(site, "http://example.com/", "http://example.com/*"))
    .run();
```

Sources: 
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:265-276]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java:54-58]()

## Conclusion

The Downloader System is a critical component of WebMagic that handles all HTTP communication. The default `HttpClientDownloader` implementation provides a robust solution for most web crawling needs, with support for various HTTP features and customization options. For specialized needs like JavaScript rendering, alternative implementations are available in the extension modules.

---

# Page: Proxy Support

# Proxy Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/Page.java](webmagic-core/src/main/java/us/codecraft/webmagic/Page.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Request.java](webmagic-core/src/main/java/us/codecraft/webmagic/Request.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Site.java](webmagic-core/src/main/java/us/codecraft/webmagic/Site.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java](webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientRequestContext.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/Proxy.java](webmagic-core/src/main/java/us/codecraft/webmagic/proxy/Proxy.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/ProxyUtils.java](webmagic-core/src/main/java/us/codecraft/webmagic/utils/ProxyUtils.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/RequestTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpUriRequestConverterTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/proxy/ProxyTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/proxy/ProxyTest.java)

</details>



This document details WebMagic's proxy support system, which allows web crawlers to route HTTP requests through intermediate proxy servers. Proxy support is essential for distributed crawling, preventing IP blocking, and accessing region-restricted content.

## Overview

WebMagic provides a flexible proxy architecture that integrates with its downloader system. The proxy support allows for:

- Using single or multiple proxy servers
- Authentication with username/password
- Automatic proxy rotation
- Custom proxy selection strategies

```mermaid
graph TD
    subgraph "Proxy System Components"
        Proxy["Proxy Class"] --> ProxyProvider["ProxyProvider Interface"]
        ProxyProvider --> SimpleProxyProvider["SimpleProxyProvider"]
        ProxyProvider --> CustomProvider["Custom ProxyProvider"]
        ProxyUtils["ProxyUtils"] --> Validation["Proxy Validation"]
    end

    subgraph "Integration Points"
        Spider["Spider"] --> Downloader["HttpClientDownloader"]
        Downloader --> ProxyProvider
        Downloader --> HttpUriRequestConverter["HttpUriRequestConverter"]
        HttpUriRequestConverter --> ProxyConfiguration["HTTP Proxy Configuration"]
    end

    style Proxy fill:#f9f9f9
    style ProxyProvider fill:#f9f9f9
    style Downloader fill:#f9f9f9
    style HttpUriRequestConverter fill:#f9f9f9
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/Proxy.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/utils/ProxyUtils.java]()

## Proxy Class

The `Proxy` class is the core entity representing a proxy server in WebMagic. Each proxy is defined by a host, port, and optionally scheme, username, and password for authentication.

### Key Properties

| Property | Description | Default |
|----------|-------------|---------|
| host     | Proxy server hostname or IP | Required |
| port     | Proxy server port | Required |
| scheme   | Protocol scheme (http, https, socks) | null |
| username | Username for authentication | null |
| password | Password for authentication | null |

### Creating Proxy Objects

You can create proxy objects in several ways:

```java
// Basic proxy with host and port
Proxy proxy = new Proxy("127.0.0.1", 8080);

// Proxy with scheme
Proxy proxy = new Proxy("127.0.0.1", 8080, "http");

// Proxy with authentication
Proxy proxy = new Proxy("127.0.0.1", 8080, "username", "password");

// Create from URI
Proxy proxy = Proxy.create(URI.create("http://username:password@127.0.0.1:8080"));
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/Proxy.java:38-95](), [webmagic-core/src/test/java/us/codecraft/webmagic/proxy/ProxyTest.java:50-86]()

## ProxyProvider Interface

The `ProxyProvider` interface is responsible for supplying proxy servers to the downloader during the crawling process. It defines how proxies are selected and managed.

```mermaid
classDiagram
    class ProxyProvider {
        <<interface>>
        +Proxy getProxy(Request, Task)
        +void returnProxy(Proxy, Page, Task)
    }
    
    class SimpleProxyProvider {
        -List~Proxy~ proxies
        -atomic.AtomicInteger pointer
        +from(Proxy...) SimpleProxyProvider
        +getProxy(Request, Task) Proxy
        +returnProxy(Proxy, Page, Task) void
    }
    
    ProxyProvider <|.. SimpleProxyProvider
```

### SimpleProxyProvider

WebMagic includes a basic implementation called `SimpleProxyProvider` that supports round-robin rotation through a list of proxies.

```java
// Create SimpleProxyProvider with one proxy
HttpClientDownloader downloader = new HttpClientDownloader();
downloader.setProxyProvider(SimpleProxyProvider.from(
    new Proxy("127.0.0.1", 8080, "username", "password")
));

// Create SimpleProxyProvider with multiple proxies for rotation
HttpClientDownloader downloader = new HttpClientDownloader();
downloader.setProxyProvider(SimpleProxyProvider.from(
    new Proxy("proxy1.example.com", 8080),
    new Proxy("proxy2.example.com", 8080),
    new Proxy("proxy3.example.com", 8080)
));
```

Sources: [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java:270-283]()

## Custom Proxy Providers

For more advanced proxy management strategies, you can implement your own `ProxyProvider`. Common extensions include:

- Dynamic proxy selection based on URL patterns
- Proxy performance tracking/failover
- Integration with external proxy services

```java
public class MyProxyProvider implements ProxyProvider {
    @Override
    public Proxy getProxy(Request request, Task task) {
        // Custom logic to select a proxy
        return new Proxy("myproxy.example.com", 8080);
    }
    
    @Override
    public void returnProxy(Proxy proxy, Page page, Task task) {
        // Handle proxy after use (e.g., record success/failure)
    }
}
```

## Integration with Downloader

The `HttpClientDownloader` class is responsible for configuring and using proxies during the HTTP request process.

```mermaid
sequenceDiagram
    participant Spider
    participant HttpClientDownloader as "HttpClientDownloader"
    participant ProxyProvider as "ProxyProvider"
    participant HttpUriRequestConverter as "HttpUriRequestConverter"
    participant HttpClient as "HttpClient"
    
    Spider->>HttpClientDownloader: download(request, task)
    HttpClientDownloader->>ProxyProvider: getProxy(request, task)
    ProxyProvider-->>HttpClientDownloader: proxy
    HttpClientDownloader->>HttpUriRequestConverter: convert(request, site, proxy)
    HttpUriRequestConverter-->>HttpClientDownloader: requestContext
    HttpClientDownloader->>HttpClient: execute(httpRequest, httpContext)
    HttpClient-->>HttpClientDownloader: httpResponse
    HttpClientDownloader->>ProxyProvider: returnProxy(proxy, page, task)
    HttpClientDownloader-->>Spider: page
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:70-98](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java:34-60]()

### Key Steps in Proxy Integration

1. **Setting the ProxyProvider**: The `HttpClientDownloader` class accepts a `ProxyProvider` through its `setProxyProvider` method.

2. **Proxy Selection**: During download, the downloader requests a proxy from the provider:
   ```java
   Proxy proxy = proxyProvider != null ? proxyProvider.getProxy(request, task) : null;
   ```

3. **Request Configuration**: The `HttpUriRequestConverter` applies the proxy to the HTTP request:
   ```java
   if (proxy != null) {
       requestConfigBuilder.setProxy(new HttpHost(proxy.getHost(), proxy.getPort(), proxy.getScheme()));
   }
   ```

4. **Authentication Setup**: If the proxy requires authentication, credentials are added to the HTTP context:
   ```java
   if (proxy != null && proxy.getUsername() != null) {
       AuthState authState = new AuthState();
       BasicScheme proxyAuthScheme = new BasicScheme(ChallengeState.PROXY);
       UsernamePasswordCredentials proxyCredentials = new UsernamePasswordCredentials(proxy.getUsername(), proxy.getPassword());
       authState.update(proxyAuthScheme, proxyCredentials);
       httpContext.setAttribute(HttpClientContext.PROXY_AUTH_STATE, authState);
   }
   ```

5. **Proxy Return**: After the request completes, the proxy is returned to the provider:
   ```java
   if (proxyProvider != null && proxy != null) {
       proxyProvider.returnProxy(proxy, page, task);
   }
   ```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpClientDownloader.java:47-97](), [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/HttpUriRequestConverter.java:41-80]()

## Proxy Validation

WebMagic includes the `ProxyUtils` class for validating proxies by testing their connectivity:

```java
// Check if proxy is accessible
boolean isValid = ProxyUtils.validateProxy(proxy);
```

The validation method attempts to establish a socket connection to the proxy:

```java
public static boolean validateProxy(Proxy p) {
    Socket socket = null;
    try {
        socket = new Socket();
        InetSocketAddress endpointSocketAddr = new InetSocketAddress(p.getHost(), p.getPort());
        socket.connect(endpointSocketAddr, 3000);
        return true;
    } catch (IOException e) {
        logger.warn("FAILRE - CAN not connect!  remote: " + p);
        return false;
    } finally {
        if (socket != null) {
            try {
                socket.close();
            } catch (IOException e) {
                logger.warn("Error occurred while closing socket of validating proxy", e);
            }
        }
    }
}
```

This validation can be useful in custom proxy providers to remove non-working proxies from rotation.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/ProxyUtils.java:22-42]()

## Usage Examples

### Basic Usage

The simplest way to use a proxy is to configure the `HttpClientDownloader` with a `SimpleProxyProvider`:

```java
// Create a Spider with a proxy
Spider spider = Spider.create(new MyPageProcessor())
    .setDownloader(createDownloaderWithProxy());
    .addUrl("https://example.com");
    
private HttpClientDownloader createDownloaderWithProxy() {
    HttpClientDownloader downloader = new HttpClientDownloader();
    downloader.setProxyProvider(SimpleProxyProvider.from(
        new Proxy("proxy.example.com", 8080, "username", "password")
    ));
    return downloader;
}
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/Spider.java:272-276](), [webmagic-core/src/test/java/us/codecraft/webmagic/downloader/HttpClientDownloaderTest.java:270-283]()

### Advanced Usage with Multiple Proxies

For more complex scenarios, you can create a custom `ProxyProvider` that implements advanced selection strategies:

```java
public class RotatingProxyProvider implements ProxyProvider {
    private List<Proxy> proxies;
    private AtomicInteger pointer;
    
    public RotatingProxyProvider(List<Proxy> proxies) {
        this.proxies = proxies;
        this.pointer = new AtomicInteger(-1);
    }
    
    @Override
    public Proxy getProxy(Request request, Task task) {
        if (proxies.isEmpty()) {
            return null;
        }
        int index = pointer.incrementAndGet() % proxies.size();
        return proxies.get(index);
    }
    
    @Override
    public void returnProxy(Proxy proxy, Page page, Task task) {
        // Optionally track proxy performance and adjust selection
        if (page != null && !page.isDownloadSuccess()) {
            // Handle proxy failure
        }
    }
}
```

## Conclusion

WebMagic's proxy support provides a flexible and extensible system for routing crawler requests through proxies. By implementing the `ProxyProvider` interface and configuring the `HttpClientDownloader`, you can create sophisticated proxy management strategies for your web crawling needs.

For more information about the downloader system that uses proxies, see [Downloader System](#2.2).

---

# Page: Page Processing and Selectors

# Page Processing and Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/AbstractSelectable.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/AbstractSelectable.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/CssSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/CssSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Html.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/Html.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/PlainText.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/PlainText.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/RegexResult.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/RegexResult.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/RegexSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/RegexSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/ReplaceSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/ReplaceSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectable.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectable.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/SmartContentSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/SmartContentSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/XpathSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/XpathSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/package.html](webmagic-core/src/main/java/us/codecraft/webmagic/selector/package.html)
- [webmagic-core/src/test/java/us/codecraft/webmagic/HtmlTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/HtmlTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/ExtractorsTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/selector/ExtractorsTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/JsonPathSelectorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/selector/JsonPathSelectorTest.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/RegexSelectorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/selector/RegexSelectorTest.java)

</details>



This document explains WebMagic's page processing system and selector mechanisms, which are responsible for extracting structured data from downloaded web pages. The page processing system works with downloaded content, while selectors provide various methods to extract specific data elements from HTML, plain text, and JSON.

For information about downloading web pages, see [Downloader System](#2.2). For details on handling the extracted data, see [Pipeline System](#2.5).

## Core Concepts

Page processing in WebMagic involves parsing HTML documents and extracting targeted information using various selector techniques. The framework provides a flexible and chainable API for data extraction.

```mermaid
flowchart TD
    subgraph "Page Processing Flow"
        Page["Page Object"] --> PageProcessor["Page Processor"]
        PageProcessor --> Selectors["Selector System"]
        Selectors --> ResultItems["Result Items"]
    end
    
    subgraph "Selectable Interface Methods"
        Selectors --> XPath["xpath()"]
        Selectors --> CSS["$() / css()"]
        Selectors --> Regex["regex()"]
        Selectors --> JsonPath["jsonPath()"]
        Selectors --> Links["links()"]
    end
    
    ResultItems --> Pipeline["Pipeline"]
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectable.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selector.java]()

## Selector System Architecture

The selector system is built around two key interfaces: `Selector` and `Selectable`. The former defines the core extraction functionality, while the latter provides a rich, chainable API for content selection.

```mermaid
classDiagram
    class Selector {
        <<interface>>
        +select(String text): String
        +selectList(String text): List~String~
    }
    
    class Selectable {
        <<interface>>
        +xpath(String xpath): Selectable
        +$(String selector): Selectable
        +regex(String regex): Selectable
        +links(): Selectable
        +get(): String
        +all(): List~String~
        +nodes(): List~Selectable~
    }
    
    class AbstractSelectable {
        <<abstract>>
        #getSourceTexts(): List~String~
    }
    
    class Html {
        -Document document
    }
    
    class PlainText {
        -List~String~ sourceTexts
    }
    
    class XpathSelector {
        -XPathEvaluator xPathEvaluator
    }
    
    class CssSelector {
        -String selectorText
        -String attrName
    }
    
    class RegexSelector {
        -Pattern regex
        -int group
    }
    
    class JsonPathSelector
    
    AbstractSelectable --|> Selectable
    Html --|> AbstractSelectable
    PlainText --|> AbstractSelectable
    
    XpathSelector ..|> Selector
    CssSelector ..|> Selector
    RegexSelector ..|> Selector
    JsonPathSelector ..|> Selector
    
    Html --> XpathSelector : uses
    Html --> CssSelector : uses
    AbstractSelectable --> RegexSelector : uses
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selector.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectable.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/AbstractSelectable.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Html.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/XpathSelector.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/CssSelector.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/RegexSelector.java]()

## Selectable Interface

The `Selectable` interface is the primary entry point for data extraction in WebMagic. It provides a rich set of methods for selecting content using different techniques.

### Key Methods

| Method | Description |
|--------|-------------|
| `xpath(String xpath)` | Selects content using XPath expression |
| `$(String selector)` or `css(String selector)` | Selects content using CSS selector |
| `regex(String regex)` | Extracts content using regular expression |
| `jsonPath(String jsonPath)` | Extracts content from JSON using JsonPath |
| `links()` | Extracts all links from the page |
| `get()` | Gets a single string result |
| `all()` | Gets all results as a list |
| `nodes()` | Gets all nodes as a list of Selectable objects |

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectable.java:18-143]()

## HTML Processing

The `Html` class is a central part of WebMagic's selection system. It represents an HTML document and provides methods for extracting data from it using various selector techniques.

```java
// Create an Html object from a string
Html html = new Html("<html><body><h1>Hello World</h1></body></html>");

// Use CSS selector to extract text
String title = html.$("h1").get();

// Use XPath to extract text
String sameTitle = html.xpath("//h1/text()").get();

// Extract links
List<String> links = html.links().all();
```

The `Html` class uses JSoup for HTML parsing and maintains a reference to the parsed document for better performance.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Html.java:18-90]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/HtmlTest.java:15-59]()

## Selector Types

WebMagic provides several selector implementations to extract data using different approaches.

### XPath Selector

XPath selectors use XPath expressions to extract content from HTML documents. WebMagic uses the Xsoup library for XPath processing.

```java
// Extract all h2 headings
List<String> headings = html.xpath("//h2").all();

// Extract an attribute
String imageUrl = html.xpath("//img/@src").get();

// Using absolute URLs (with base URL defined)
String absoluteUrl = html.xpath("//a/@abs:href").get();
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/XpathSelector.java:16-52]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/HtmlTest.java:43-59]()

### CSS Selector

CSS selectors use CSS selector syntax to extract content from HTML documents. The implementation uses JSoup's CSS selector capabilities.

```java
// Extract all links in a div with class "content"
List<String> links = html.$("div.content a").all();

// Extract href attributes from links
List<String> urls = html.$("a", "href").all();

// Extract text only (excluding nested HTML)
String textOnly = html.$("p", "text").get();
```

The CssSelector supports the following attribute types:
- Default (no attribute specified): Returns outer HTML
- `innerHtml`: Returns the inner HTML
- `text`: Returns direct text nodes only
- `allText`: Returns all text, including nested elements
- Any other attribute name: Returns the specified attribute

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/CssSelector.java:18-100]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/ExtractorsTest.java:18-25]()

### Regex Selector

The RegexSelector uses regular expressions to extract content. It can be used on both HTML and plain text.

```java
// Extract content using regex
String email = html.regex("\\w+@\\w+\\.\\w+").get();

// Use capture groups
String domain = html.regex("\\w+@(\\w+\\.\\w+)", 1).get();

// Replace content
String modified = html.regex("(test)").replace("$1", "replaced").toString();
```

The RegexSelector compiles patterns with the `DOTALL` and `CASE_INSENSITIVE` flags, making it more convenient for HTML extraction.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/RegexSelector.java:17-100]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/RegexSelectorTest.java:9-41]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/ReplaceSelector.java:14-48]()

### JsonPath Selector

JsonPath selectors extract content from JSON data using JsonPath expressions. This is useful when processing API responses or JSON-based data.

```java
// Parse JSON and extract author of first book
String json = "{ \"store\": { \"book\": [{ \"author\": \"John Smith\" }] } }";
String author = new JsonPathSelector("$.store.book[0].author").select(json);

// Extract multiple values
List<String> authors = new JsonPathSelector("$.store.book[*].author").selectList(json);

// Filter using a condition
String title = new JsonPathSelector("$.store.book[?(@.category == 'reference')].title").select(json);
```

Sources:
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/JsonPathSelectorTest.java:14-55]()

## Chaining Selectors

One of the powerful features of WebMagic's selector system is the ability to chain selectors together for complex extractions.

```java
// First select a div with class "content", then extract all links within it
List<String> contentLinks = html.$("div.content").links().all();

// First select article elements, then extract all h2 headings from each
List<String> articleHeadings = html.$("article").xpath(".//h2").all();

// Process a list of nodes individually
List<Selectable> paragraphs = html.$("p").nodes();
for (Selectable paragraph : paragraphs) {
    String text = paragraph.get();
    // Process each paragraph
}
```

This chaining capability allows for precise data extraction from complex HTML structures.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/AbstractSelectable.java:13-112]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/HtmlTest.java:43-49]()

## Plain Text Handling

The `PlainText` class handles plain text content that can't be processed using HTML-specific selectors like XPath or CSS. It still supports regex-based extraction.

```java
// Create a PlainText object
PlainText text = new PlainText("Contact us at: support@example.com");

// Extract email using regex
String email = text.regex("\\w+@\\w+\\.\\w+").get();
```

The `PlainText` class is often the result of previous selector operations that have extracted text content.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/PlainText.java:13-63]()

## Integration with Page Processing

Page processing in WebMagic involves implementing the `PageProcessor` interface, which uses selectors to extract data from downloaded pages. The extracted data is then stored in `ResultItems` for further processing by pipelines.

```mermaid
sequenceDiagram
    participant Spider
    participant Downloader
    participant PageProcessor
    participant Selector
    participant Pipeline
    
    Spider->>Downloader: download(Request)
    Downloader->>Spider: return Page
    Spider->>PageProcessor: process(Page)
    PageProcessor->>Selector: select data
    Selector->>PageProcessor: return extracted data
    PageProcessor->>Page: putField(key, value)
    Spider->>Pipeline: process(ResultItems)
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectable.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selector.java]()

## Smart Content Extraction

For cases where you need to automatically extract the main content from a webpage (like the main article text), WebMagic provides a `SmartContentSelector`. This experimental feature uses content density analysis to identify and extract the main content area.

```java
// Create a smart content selector with default threshold
SmartContentSelector selector = new SmartContentSelector();

// Extract main content
String content = selector.select(htmlString);
```

Note that this feature is marked as experimental and may not work perfectly for all websites.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/SmartContentSelector.java:16-96]()

## Best Practices for Page Processing

1. **Use the most specific selector type** for your needs:
   - XPath for complex tree traversal
   - CSS for simple structural selection
   - Regex for pattern matching in text
   - JsonPath for JSON data

2. **Chain selectors** to extract data from complex nested structures

3. **Use the nodes() method** when you need to process multiple elements individually

4. **For link extraction**, use the `links()` method which automatically handles relative URLs when the base URL is provided

5. **Handle missing data** by checking for null or empty results with the `match()` method

Sources:
- [webmagic-core/src/test/java/us/codecraft/webmagic/HtmlTest.java]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/ExtractorsTest.java]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/JsonPathSelectorTest.java]()

## Related Topics

- For more details on the XPath selector capabilities, see [XPath Selectors](#2.3.1)
- For model-driven extraction with annotations, see [Annotation-Based Extraction](#3.1)
- For advanced XPath capabilities with XPath 2.0, see [XPath 2.0 Support](#4.2)

---

# Page: XPath Selectors

# XPath Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/BaseElementSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/BaseElementSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java](webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java)
- [webmagic-samples/src/test/java/us/codecraft/webmagic/SpiderTest.java](webmagic-samples/src/test/java/us/codecraft/webmagic/SpiderTest.java)
- [webmagic-samples/src/test/java/us/codecraft/webmagic/processor/SinablogProcessorTest.java](webmagic-samples/src/test/java/us/codecraft/webmagic/processor/SinablogProcessorTest.java)
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/JaxpSelectorUtils.java](webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/JaxpSelectorUtils.java)
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/NodeSelector.java](webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/NodeSelector.java)
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java](webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java)
- [webmagic-saxon/src/test/java/us/codecraft/webmagic/selector/XpathSelectorTest.java](webmagic-saxon/src/test/java/us/codecraft/webmagic/selector/XpathSelectorTest.java)

</details>



XPath selectors are a core component of WebMagic's data extraction system, providing a powerful way to navigate and extract data from HTML documents using XPath expressions. This page documents the XPath selector implementation in WebMagic, its usage patterns, and advanced features.

For information about other selector types like CSS or RegEx selectors, see [Page Processing and Selectors](#2.3).

## 1. Overview

WebMagic's XPath selectors implement the `Selector` interface and allow you to extract content from HTML pages using standard XPath syntax. The framework provides both basic XPath support and extended XPath 2.0 capabilities through the Saxon integration.

```mermaid
classDiagram
    class Selector {
        <<interface>>
        +select(String text) String
        +selectList(String text) List~String~
    }
    
    class XpathSelector {
        -String xpathStr
        +XpathSelector(String xpathStr)
        +select(String text) String
        +selectList(String text) List~String~
    }
    
    class Xpath2Selector {
        -String xpathStr
        -XPathExpression xPathExpression
        +Xpath2Selector(String xpathStr)
        +select(Node node) String
        +selectList(Node node) List~String~
    }
    
    class NodeSelector {
        <<interface>>
        +select(Node node) String
        +selectList(Node node) List~String~
    }
    
    Selector <|.. XpathSelector
    Selector <|.. Xpath2Selector
    NodeSelector <|.. Xpath2Selector
```

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:35-187](), [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/NodeSelector.java:13-32]()

## 2. Basic XPath Usage

XPath selectors in WebMagic are used to extract data from HTML documents. You can use them through the `Html` class, which provides methods to apply selectors to web page content.

### 2.1 Creating XPath Selectors

XPath selectors are typically accessed through the `Html` class, which implements the `Selectable` interface. The following example demonstrates basic XPath usage:

```java
// Create an Html object from HTML string
Html html = new Html(htmlString);

// Extract a single result using XPath
String title = html.xpath("//div[@class='title']/h1/text()").get();

// Extract multiple results using XPath
List<String> links = html.xpath("//a/@href").all();
```

### 2.2 Common XPath Expressions

| XPath Expression | Description | Example |
|------------------|-------------|---------|
| `//tagname` | Selects all elements with the given tag name | `//a` selects all links |
| `//tagname[@attr='value']` | Selects elements with specific attribute value | `//div[@class='content']` |
| `//*[@id='elementId']` | Selects element with specific ID | `//*[@id='header']` |
| `//tagname/text()` | Selects text content of elements | `//h1/text()` |
| `//tagname/@attr` | Selects attribute values | `//a/@href` |
| `//parent/child` | Selects child elements with specific parent | `//div/p` |
| `//parent//descendant` | Selects all descendants | `//div//span` |

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java:25-37]()

## 3. Implementation Details

The XPath selector implementations parse HTML content and apply XPath expressions to extract the desired data.

```mermaid
sequenceDiagram
    participant "PageProcessor" as PP
    participant "Html" as HTML
    participant "XpathSelector" as XPS
    participant "JSoup" as JSOUP
    
    PP->>HTML: xpath("//div[@class='title']")
    HTML->>XPS: new XpathSelector("//div[@class='title']")
    PP->>XPS: select(htmlString)
    XPS->>JSOUP: parse(htmlString)
    JSOUP-->>XPS: Document
    XPS->>XPS: Apply XPath expression
    XPS-->>PP: Extracted content
```

### 3.1 Base Selector Implementation

All element-based selectors in WebMagic (including XPath) inherit from `BaseElementSelector`, which provides common functionality for parsing HTML and handling element selection.

The base selector handles text parsing through JSoup and delegates the actual element selection to specific implementations:

```java
@Override
public String select(String text) {
    if (text != null) {
        return select(parse(text));
    }
    return null;
}

@Override
public List<String> selectList(String text) {
    if (text != null) {
        return selectList(parse(text));
    } else {
        return new ArrayList<String>();
    }
}
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/selector/BaseElementSelector.java:15-53]()

### 3.2 HTML Parsing

Both standard XPath and XPath 2.0 implementations need to parse the HTML string before applying XPath expressions. This is done using either JSoup (for standard XPath) or HtmlCleaner (for XPath 2.0).

```java
protected static Document parse(String text) throws ParserConfigurationException {
    // HtmlCleaner could not parse <tr></tr> or <td></td> tag directly
    text = BaseSelectorUtils.preParse(text);
    HtmlCleaner htmlCleaner = new HtmlCleaner();
    TagNode tagNode = htmlCleaner.clean(text);
    return new DomSerializer(new CleanerProperties()).createDOM(tagNode);
}
```

To handle parsing edge cases, such as standalone table rows or cells, WebMagic uses `BaseSelectorUtils.preParse()` to ensure the HTML can be properly parsed:

```java
public static String preParse(String text) {
    if (((text.startsWith("<tr>") || text.startsWith("<tr ")) && text.endsWith("</tr>"))
            || ((text.startsWith("<td>") || text.startsWith("<td ")) && text.endsWith("</td>"))) {
        text = "<table>" + text + "</table>";
    }
    return text;
}
```

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:189-195](), [webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java:15-21]()

## 4. XPath 2.0 with Saxon Integration

WebMagic provides extended XPath capabilities through the `Xpath2Selector` class, which integrates with the Saxon library to support XPath 2.0 features.

### 4.1 Xpath2Selector Implementation

The `Xpath2Selector` class implements both the `Selector` and `NodeSelector` interfaces, allowing it to work with both text and DOM nodes:

```java
public class Xpath2Selector implements Selector, NodeSelector {
    private final String xpathStr;
    private XPathExpression xPathExpression;

    public Xpath2Selector(String xpathStr) {
        this.xpathStr = xpathStr;
        try {
            init();
        } catch (XPathExpressionException e) {
            throw new IllegalArgumentException("XPath error!", e);
        }
    }

    private void init() throws XPathExpressionException {
        XPathEvaluator xPathEvaluator = new XPathEvaluator();
        xPathEvaluator.setNamespaceContext(XPath2NamespaceContext.INSTANCE);
        xPathExpression = xPathEvaluator.compile(xpathStr);
    }
}
```

The `Xpath2Selector` compiles the XPath expression during initialization, which improves performance when the same selector is used multiple times.

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:35-104]()

### 4.2 Node Selection and Conversion

The `Xpath2Selector` can select nodes and convert them to strings using utility methods:

```java
@Override
public List<String> selectList(Node node) {
    try {
        NodeList result = (NodeList) xPathExpression.evaluate(node, XPathConstants.NODESET);
        List<Node> nodes = NodeListToArrayList(result);
        return nodesToStrings(nodes);
    } catch (Exception e) {
        logger.error("select text error! " + xpathStr, e);
    }
    return null;
}
```

The `JaxpSelectorUtils` class provides utilities for working with DOM nodes, including converting NodeLists to ArrayLists and nodes to strings:

```java
public static List<String> nodesToStrings(List<Node> nodes) throws TransformerException {
    List<String> results = new ArrayList<>(nodes.size());
    Transformer transformer = TransformerFactory.newInstance().newTransformer();
    StreamResult xmlOutput = new StreamResult();
    transformer.setOutputProperty(OutputKeys.OMIT_XML_DECLARATION, "yes");
    for (Node node : nodes) {
        if (node.getNodeType() == Node.ATTRIBUTE_NODE || node.getNodeType() == Node.TEXT_NODE) {
            results.add(node.getTextContent());
        } else {
            xmlOutput.setWriter(new StringWriter());
            transformer.transform(new DOMSource(node), xmlOutput);
            results.add(xmlOutput.getWriter().toString());
        }
    }
    return results;
}
```

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:139-148](), [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/JaxpSelectorUtils.java:44-59]()

## 5. Real-World Examples

XPath selectors are commonly used in PageProcessor implementations to extract specific content from web pages. Here's a real-world example from the SinaBlogProcessor sample:

```java
@Override
public void process(Page page) {
    //列表页
    if (page.getUrl().regex(URL_LIST).match()) {
        page.addTargetRequests(page.getHtml().xpath("//div[@class=\"articleList\"]").links().regex(URL_POST).all());
        page.addTargetRequests(page.getHtml().links().regex(URL_LIST).all());
        //文章页
    } else {
        page.putField("title", page.getHtml().xpath("//div[@class='articalTitle']/h2"));
        page.putField("content", page.getHtml().xpath("//div[@id='articlebody']//div[@class='articalContent']"));
        page.putField("date",
                page.getHtml().xpath("//div[@id='articlebody']//span[@class='time SG_txtc']").regex("\\((.*)\\)"));
    }
}
```

In this example:
1. On list pages, XPath is used to extract article links from the article list
2. On article pages, XPath selectors extract the title, content, and date information

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java:25-37]()

## 6. Combining XPath with Other Selectors

WebMagic allows chaining different selector types for complex extraction tasks. For example, you can combine XPath with RegEx selectors:

```mermaid
flowchart TD
    subgraph "Selector Chain"
        HTML["HTML Content"]
        XP["XPath Selector: //div[@id='articlebody']//span[@class='time SG_txtc']"]
        RGX["RegEx Selector: \\((.*)\\)"]
        Result["Extracted Date"]
        
        HTML --> XP
        XP --> RGX
        RGX --> Result
    end
```

Example of chained selectors:

```java
// Extract date using XPath followed by RegEx
String date = page.getHtml()
              .xpath("//div[@id='articlebody']//span[@class='time SG_txtc']")
              .regex("\\((.*)\\)")
              .get();
```

This approach lets you use XPath to locate the element and RegEx to extract specific patterns from the element's text.

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/SinaBlogProcessor.java:34-35]()

## 7. Best Practices

### 7.1 XPath Expression Tips

- Use double quotes for attribute values in XPath expressions to avoid conflicts with Java string syntax
- For complex extractors, test your XPath expressions in browser developer tools first
- Use specific paths rather than very generic patterns to improve performance
- Consider using XPath 2.0 for advanced requirements like complex filtering

### 7.2 Error Handling

XPath selectors in WebMagic include error handling to prevent crashes when expressions don't match:

```java
try {
    Document doc = parse(text);
    return select(doc);
} catch (Exception e) {
    logger.error("select text error! " + xpathStr, e);
}
return null;
```

When an XPath expression fails to match, the selector returns null rather than throwing an exception, which makes error handling more convenient.

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:107-115]()

## 8. Performance Considerations

XPath selectors involve parsing the HTML document and evaluating XPath expressions, which can be relatively expensive operations. To optimize performance:

1. Compile XPath expressions once and reuse them (WebMagic does this internally)
2. Use more specific XPath expressions that target smaller portions of the document
3. For repeated similar extractions, parse the HTML document once and reuse the parsed document
4. For XPath 2.0 operations, be aware that Saxon integration adds additional overhead

For advanced XPath 2.0 capabilities, see [XPath 2.0 Support](#4.2) for more details on the Saxon integration.

---

# Page: Scheduler System

# Scheduler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java](webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java)

</details>



The Scheduler is a core component in WebMagic responsible for managing URL queues during the crawling process. It handles URL prioritization, deduplication, and persistence strategies, acting as the request management center of the crawler. This document explains how the Scheduler system works, the available implementations, and how to select the appropriate scheduler for different use cases.

For information about how Scheduler integrates with other core components, see [Core Architecture](#1.2).

## 1. Scheduler Interface and Role

The Scheduler interface defines the contract for URL management within WebMagic. It provides methods to add URLs to the crawling queue and retrieve the next URL to process.

```mermaid
classDiagram
    class Scheduler {
        <<interface>>
        +push(Request, Task) void
        +poll(Task) Request
    }
    
    class MonitorableScheduler {
        <<interface>>
        +getLeftRequestsCount(Task) int
        +getTotalRequestsCount(Task) int
    }
    
    class DuplicateRemovedScheduler {
        <<abstract>>
        #DuplicateRemover duplicateRemover
        +setDuplicateRemover(DuplicateRemover)
        +push(Request, Task)
        #pushWhenNoDuplicate(Request, Task)*
    }
    
    Scheduler <|-- MonitorableScheduler
    Scheduler <|.. DuplicateRemovedScheduler
```

The Scheduler interface has two primary methods:

- `push(Request request, Task task)`: Adds a URL to the queue for future crawling
- `poll(Task task)`: Retrieves the next URL to crawl

Most concrete implementations extend the abstract `DuplicateRemovedScheduler` class, which provides duplicate URL filtering functionality using a pluggable `DuplicateRemover` component.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html]()

## 2. Scheduler Implementations

WebMagic provides several scheduler implementations for different use cases, from simple in-memory queues to distributed Redis-based solutions.

```mermaid
classDiagram
    class Scheduler {
        <<interface>>
        +push(Request, Task)
        +poll(Task) Request
    }
    
    class DuplicateRemovedScheduler {
        <<abstract>>
        #pushWhenNoDuplicate(Request, Task)*
    }
    
    class QueueScheduler {
        -BlockingQueue~Request~ queue
    }
    
    class PriorityScheduler {
        -BlockingQueue~Request~ noPriorityQueue
        -PriorityBlockingQueue~Request~ priorityQueuePlus
        -PriorityBlockingQueue~Request~ priorityQueueMinus
    }
    
    class FileCacheQueueScheduler {
        -String filePath
        -PrintWriter fileUrlWriter
        -PrintWriter fileCursorWriter
        -BlockingQueue~Request~ queue
    }
    
    class RedisScheduler {
        -JedisPool pool
        -String QUEUE_PREFIX
        -String SET_PREFIX
        -String ITEM_PREFIX
    }
    
    class RedisPriorityScheduler {
        -String ZSET_PREFIX
        -String NO_PRIORITY_SUFFIX
        -String PLUS_PRIORITY_SUFFIX
        -String MINUS_PRIORITY_SUFFIX
    }
    
    Scheduler <|.. DuplicateRemovedScheduler
    DuplicateRemovedScheduler <|-- QueueScheduler
    DuplicateRemovedScheduler <|-- PriorityScheduler
    DuplicateRemovedScheduler <|-- FileCacheQueueScheduler
    DuplicateRemovedScheduler <|-- RedisScheduler
    RedisScheduler <|-- RedisPriorityScheduler
```

### 2.1 QueueScheduler

The most basic scheduler implementation that uses an in-memory `LinkedBlockingQueue` to store URLs. It's suitable for small to medium crawl jobs without the need for persistence.

```java
// Basic initialization
Scheduler scheduler = new QueueScheduler();

// With fixed capacity to prevent memory issues
Scheduler scheduler = new QueueScheduler(10000);
```

**Key features:**
- Simple in-memory implementation
- Provides basic FIFO (First-In-First-Out) request processing
- Optional capacity limit to prevent OutOfMemoryErrors

**Limitations:**
- All URLs are lost if the process terminates
- No priority support
- Not suitable for distributed crawling

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java]()

### 2.2 PriorityScheduler

Extends the basic scheduler with priority-based URL processing. URLs with higher priority values are processed first.

```mermaid
flowchart TD
    Request["Request with priority"] --> PriorityCheck{"Check\npriority"}
    PriorityCheck -->|"priority > 0"| PriorityQueuePlus["Priority Queue Plus"]
    PriorityCheck -->|"priority = 0"| NoPriorityQueue["No Priority Queue"]
    PriorityCheck -->|"priority < 0"| PriorityQueueMinus["Priority Queue Minus"]
    
    PollRequest["poll() Request"] --> CheckPlusQueue{"Check Plus\nQueue"}
    CheckPlusQueue -->|"Not Empty"| ReturnPlusRequest["Return Plus Priority Request"]
    CheckPlusQueue -->|"Empty"| CheckNormalQueue{"Check Normal\nQueue"}
    CheckNormalQueue -->|"Not Empty"| ReturnNormalRequest["Return Normal Priority Request"]
    CheckNormalQueue -->|"Empty"| ReturnMinusRequest["Return Minus Priority Request"]
```

**Key features:**
- Manages three separate queues for different priority levels
- Processes requests in order of priority: positive > zero > negative
- Uses `PriorityBlockingQueue` for the priority queues and `LinkedBlockingQueue` for zero-priority requests

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java]()

### 2.3 FileCacheQueueScheduler

This scheduler persists the URL queue and cursor position to disk, enabling crawl jobs to resume after termination.

```mermaid
flowchart TD
    Request["New Request"] --> DuplicateCheck{"Duplicate\nCheck"}
    DuplicateCheck -->|"Duplicate"| Discard["Discard Request"]
    DuplicateCheck -->|"New URL"| Queue["In-Memory Queue"]
    DuplicateCheck -->|"New URL"| FileWrite["Write to URL File"]
    
    Poll["poll() Request"] --> GetFromQueue["Get from Queue"]
    GetFromQueue --> UpdateCursor["Write cursor to file"]
    
    Shutdown["Application Shutdown"] -.-> Files["Persistent Files:\n- URLs\n- Cursor Position"]
    Restart["Application Restart"] --> ReadFiles["Read Files"]
    ReadFiles --> RestoreQueue["Restore Queue State"]
```

**Key features:**
- Persists URLs to disk for crawl job resumption
- Uses Bloom filter for memory-efficient duplicate checking
- Maintains a cursor to track processing progress
- Periodically flushes data to disk

**Implementation details:**
- URLs are stored in a `.urls.txt` file
- Cursor position is stored in a `.cursor.txt` file
- Uses a scheduled executor to flush data every 10 seconds

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java]()

### 2.4 RedisScheduler

Enables distributed crawling by storing the URL queue and duplicate check information in Redis.

```mermaid
flowchart TD
    Request["New Request"] --> DuplicateCheck{"Redis SADD\nCheck"}
    DuplicateCheck -->|"Duplicate\n(Returns 0)"| Discard["Discard Request"]
    DuplicateCheck -->|"New URL\n(Returns 1)"| RedisQueue["Redis List\n(RPUSH)"]
    
    Poll["poll() Request"] --> RedisDequeue["Redis LPOP"]
    RedisDequeue --> CheckAdditionalInfo["Check for Additional Info"]
    CheckAdditionalInfo -->|"Has extras"| GetExtras["Get Request Data\nfrom Redis Hash"]
    CheckAdditionalInfo -->|"Basic URL"| CreateRequest["Create Basic Request"]
    
    subgraph "Redis Data Structures"
        RedisList["List: queue_{taskId}"]
        RedisSet["Set: set_{taskId}"]
        RedisHash["Hash: item_{taskId}"]
    end
```

**Key features:**
- Enables distributed crawling across multiple machines
- Uses Redis data structures for efficient URL management
- Stores additional request information (headers, cookies, etc.) in Redis hashes
- Provides methods to reset duplicate checking

**Redis data structure usage:**
- Lists (`queue_[taskId]`): Store the URL queue
- Sets (`set_[taskId]`): Track processed URLs for duplicate removal
- Hashes (`item_[taskId]`): Store serialized Request objects with extra data

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java]()

### 2.5 RedisPriorityScheduler

Extends RedisScheduler to provide priority-based scheduling in a distributed environment.

**Key features:**
- Combines distributed capabilities of RedisScheduler with priority functionality
- Uses Redis sorted sets (ZSET) for priority management
- Maintains three separate structures for different priority levels

**Redis structures:**
- Sorted set (`zset_[taskId]_plus`): For requests with positive priority
- Sorted set (`zset_[taskId]_minus`): For requests with negative priority
- List (`queue_[taskId]_zore`): For requests with zero priority

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java]()

## 3. Scheduler Selection Guide

The following table provides guidance on selecting the appropriate scheduler for different use cases:

| Scheduler Type | Memory Usage | Persistence | Distributed | Priority Support | Use Case |
|----------------|--------------|-------------|-------------|------------------|----------|
| QueueScheduler | Medium | No | No | No | Small to medium crawl jobs with no need for persistence |
| PriorityScheduler | Medium | No | No | Yes | Jobs where certain URLs need to be processed before others |
| FileCacheQueueScheduler | Low | Yes | No | No | Long-running crawl jobs that need to survive restarts |
| RedisScheduler | Low | Yes | Yes | No | Distributed crawling with multiple crawler instances |
| RedisPriorityScheduler | Low | Yes | Yes | Yes | Distributed crawling with prioritized URL processing |

## 4. Data Flow Within the Scheduler System

The following diagram shows how data flows through the scheduler system and how it interacts with other components:

```mermaid
sequenceDiagram
    participant Spider
    participant PageProcessor
    participant Scheduler
    participant DuplicateRemover
    
    Spider->>Scheduler: push(seedUrl, task)
    Scheduler->>DuplicateRemover: isDuplicate(request)
    DuplicateRemover-->>Scheduler: isDuplicate result
    
    loop While requests remain
        Spider->>Scheduler: poll(task)
        Scheduler-->>Spider: next request
        Spider->>PageProcessor: process(page)
        PageProcessor->>PageProcessor: extract links
        PageProcessor->>Spider: addTargetRequests(newUrls)
        Spider->>Scheduler: push(newUrl, task)
        Scheduler->>DuplicateRemover: isDuplicate(request)
        DuplicateRemover-->>Scheduler: isDuplicate result
    end
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/DuplicateRemovedScheduler.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java]()

## 5. Implementing Custom Schedulers

To implement a custom scheduler, you have two options:

1. Implement the `Scheduler` interface directly:
   - Implement `push(Request, Task)` and `poll(Task)` methods
   - Handle duplicate removal yourself

2. Extend `DuplicateRemovedScheduler` (recommended):
   - Implement only the `pushWhenNoDuplicate(Request, Task)` and `poll(Task)` methods
   - Leverage existing duplicate removal functionality

Example skeleton for a custom scheduler:

```java
public class CustomScheduler extends DuplicateRemovedScheduler {
    
    // Your queue implementation
    private final Queue<Request> customQueue;
    
    public CustomScheduler() {
        // Initialize your queue
        this.customQueue = new CustomQueue();
        // Optionally set a custom duplicate remover
        setDuplicateRemover(new HashSetDuplicateRemover());
    }
    
    @Override
    protected void pushWhenNoDuplicate(Request request, Task task) {
        // Add the request to your queue implementation
        customQueue.add(request);
    }
    
    @Override
    public Request poll(Task task) {
        // Get the next request from your queue implementation
        return customQueue.poll();
    }
    
    // Optionally implement MonitorableScheduler interface
    // to provide monitoring capabilities
}
```

## 6. Monitoring Scheduler State

WebMagic provides the `MonitorableScheduler` interface for monitoring the state of the scheduler:

```mermaid
classDiagram
    class MonitorableScheduler {
        <<interface>>
        +getLeftRequestsCount(Task) int
        +getTotalRequestsCount(Task) int
    }
    
    class QueueScheduler {
        +getLeftRequestsCount(Task) int
        +getTotalRequestsCount(Task) int
    }
    
    class RedisScheduler {
        +getLeftRequestsCount(Task) int
        +getTotalRequestsCount(Task) int
    }
    
    MonitorableScheduler <|.. QueueScheduler
    MonitorableScheduler <|.. RedisScheduler
```

This interface provides two methods:
- `getLeftRequestsCount(Task)`: Returns the number of requests remaining in the queue
- `getTotalRequestsCount(Task)`: Returns the total number of processed and queued requests

All built-in scheduler implementations support this interface, allowing you to monitor the progress of your crawl jobs.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java](), [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java]()

## 7. Request Serialization and Deserialization

When using persistent schedulers like `FileCacheQueueScheduler` and `RedisScheduler`, requests need to be serialized and deserialized. The default implementation stores only the URL for basic requests, but additional information (headers, cookies, extras) is serialized to JSON for more complex requests.

For example, in `RedisScheduler`, additional request information is stored in a Redis hash:

```java
String field = DigestUtils.sha1Hex(request.getUrl());
String value = JSON.toJSONString(request);
jedis.hset((ITEM_PREFIX + task.getUUID()), field, value);
```

This approach ensures that all request metadata is preserved when the crawler is restarted or when requests are shared between distributed crawler instances.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:57-64]()

## Summary

The Scheduler system is a crucial component of WebMagic that manages the URL frontier during the crawling process. WebMagic provides several scheduler implementations to address different requirements:

- Simple in-memory queues for basic crawling
- Priority-based scheduling for controlling crawl order
- File-based persistence for resumable crawling
- Redis-based distributed scheduling for scalable crawling

By selecting the appropriate scheduler implementation and configuring it correctly, you can optimize the crawling process for your specific use case.

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java](webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/processor/SimplePageProcessor.java](webmagic-core/src/main/java/us/codecraft/webmagic/processor/SimplePageProcessor.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/processor/PageProcessorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/processor/PageProcessorTest.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/InfoQMiniBookProcessor.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/InfoQMiniBookProcessor.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/IteyeBlogProcessor.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/IteyeBlogProcessor.java)

</details>



The Pipeline system in WebMagic handles the final stage of the web crawling process: processing and persisting extracted data. Once a page has been downloaded and processed to extract valuable information, the Pipeline component determines what happens to that data - whether it's displayed on the console, saved to files, or stored in a database.

For information about extracting data from web pages, see [Page Processing and Selectors](#2.3). For details on how data is collected before reaching the pipeline, see [Spider](#2.1).

## Pipeline Architecture

The Pipeline system follows a simple, extensible design pattern based around a core interface that defines how extracted data should be processed.

```mermaid
classDiagram
    class Pipeline {
        <<interface>>
        +process(ResultItems, Task)
    }
    
    class ConsolePipeline {
        +process(ResultItems, Task)
    }
    
    class FilePipeline {
        -String path
        +process(ResultItems, Task)
    }
    
    class ResultItems {
        -Request request
        -Map~String, Object~ fields
        +putField(String, Object)
        +getAll() Map~String, Object~
        +get(String) Object
        +isSkip() boolean
    }
    
    Pipeline <|.. ConsolePipeline
    Pipeline <|.. FilePipeline
    Pipeline ..> ResultItems : processes
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java]()

## Data Flow Through the Pipeline System

The following diagram illustrates how data flows from web page extraction to final processing in the Pipeline system:

```mermaid
flowchart LR
    subgraph "Extraction Phase"
        Page["Page"] --> PageProcessor["PageProcessor"]
        PageProcessor --> ResultItems["ResultItems"]
    end
    
    subgraph "Pipeline Phase"
        ResultItems --> Pipeline["Pipeline Interface"]
        Pipeline --> ConsoleP["ConsolePipeline"]
        Pipeline --> FileP["FilePipeline"]
        Pipeline --> CustomP["Custom Pipeline\nImplementations"]
    end
    
    PageProcessor --"page.putField(key, value)"--> ResultItems
    ResultItems --"resultItems.getAll()"--> Pipeline
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/processor/PageProcessor.java](), [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java]()

## Pipeline Interface

The core of the Pipeline system is the `Pipeline` interface, which defines a single method:

```java
void process(ResultItems resultItems, Task task);
```

This method processes the data contained in `ResultItems`, which is populated by the `PageProcessor` during page processing. The `Task` parameter provides context about the crawling task that generated the results.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/Pipeline.java:15-24]()

## Standard Pipeline Implementations

WebMagic provides several built-in Pipeline implementations for common use cases:

### ConsolePipeline

The `ConsolePipeline` is a simple implementation that outputs extracted data to the console. It's primarily used for testing and debugging.

Implementation details:
- Prints the URL of the processed page
- Iterates through all extracted fields and prints each key-value pair

```java
public void process(ResultItems resultItems, Task task) {
    System.out.println("get page: " + resultItems.getRequest().getUrl());
    for (Map.Entry<String, Object> entry : resultItems.getAll().entrySet()) {
        System.out.println(entry.getKey() + ":\t" + entry.getValue());
    }
}
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/ConsolePipeline.java:17-24]()

### FilePipeline

The `FilePipeline` stores extracted data in files. Each processed page results in a file being created with all extracted fields.

Implementation details:
- Extends `FilePersistentBase` to handle file operations
- By default, saves files to `/data/webmagic/` (configurable)
- Creates a directory structure based on the task UUID
- Generates filenames using MD5 hash of the page URL
- Handles both single values and collections (Iterable objects)

```java
public void process(ResultItems resultItems, Task task) {
    String path = this.path + PATH_SEPERATOR + task.getUUID() + PATH_SEPERATOR;
    // Create file with MD5 hash of URL as filename
    // Write URL and all fields to the file
    // Special handling for Iterable values
}
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/FilePipeline.java:22-59]()

## Creating Custom Pipelines

To implement custom data processing logic, you can create your own Pipeline implementation. This is useful for storing results in databases, sending them to APIs, or any other custom processing.

### Custom Pipeline Example

Here's an example of how you would structure a custom Pipeline implementation:

```java
public class MyCustomPipeline implements Pipeline {
    
    @Override
    public void process(ResultItems resultItems, Task task) {
        // Skip processing if the page processor marked it to be skipped
        if (resultItems.isSkip()) {
            return;
        }
        
        // Get the URL of the processed page
        String url = resultItems.getRequest().getUrl();
        
        // Get all extracted data
        Map<String, Object> allResults = resultItems.getAll();
        
        // Process each extracted field
        for (Map.Entry<String, Object> entry : allResults.entrySet()) {
            String fieldName = entry.getKey();
            Object fieldValue = entry.getValue();
            
            // Your custom processing logic here
            // Examples:
            // - Save to database
            // - Send to an API
            // - Transform the data
        }
    }
}
```

## Working with ResultItems

The `ResultItems` class holds the data extracted by the `PageProcessor`. Understanding how to work with it is essential for both creating page processors and implementing custom pipelines.

Key methods in `ResultItems`:
- `putField(String key, Object value)` - Used by PageProcessor to add extracted data
- `getAll()` - Returns a Map of all extracted fields
- `get(String key)` - Gets a specific field by key
- `isSkip()` - Indicates if processing should be skipped (useful to skip pages that don't match criteria)

### Example: Page Processing and Pipeline Integration

This example shows how data flows from a PageProcessor to a Pipeline:

```java
// In a PageProcessor implementation
public void process(Page page) {
    // Extract data
    String title = page.getHtml().xpath("//title").toString();
    String content = page.getHtml().smartContent().toString();
    
    // Add to ResultItems
    page.putField("title", title);
    page.putField("content", content);
    
    // Optionally skip processing if conditions aren't met
    if (title == null) {
        page.getResultItems().setSkip(true);
    }
}

// In a Pipeline implementation
public void process(ResultItems resultItems, Task task) {
    // Skip if marked
    if (resultItems.isSkip()) {
        return;
    }
    
    // Process extracted data
    String title = (String) resultItems.get("title");
    String content = (String) resultItems.get("content");
    
    // Persist data as needed
}
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/IteyeBlogProcessor.java:16-19](), [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/InfoQMiniBookProcessor.java:19-26]()

## Configuring Pipelines in Spider

The Pipeline system integrates with the Spider component, which can be configured to use multiple pipelines simultaneously. This allows you to process the same data in different ways (e.g., display on console while also saving to files).

```mermaid
flowchart TD
    Spider["Spider"] --> Scheduler["Scheduler"]
    Spider --> Downloader["Downloader"]
    Spider --> PageProcessor["PageProcessor"]
    Spider --> Pipeline1["Pipeline 1"]
    Spider --> Pipeline2["Pipeline 2"]
    Spider --> PipelineN["Pipeline N"]
    
    PageProcessor --"ResultItems"--> Pipeline1
    PageProcessor --"ResultItems"--> Pipeline2
    PageProcessor --"ResultItems"--> PipelineN
```

Example of configuring multiple pipelines:

```java
Spider.create(new MyPageProcessor())
      .addUrl("https://example.com")
      .addPipeline(new ConsolePipeline())
      .addPipeline(new FilePipeline("/data/results"))
      .addPipeline(new MyCustomPipeline())
      .run();
```

## Best Practices

1. **Separation of Concerns**: Keep data extraction (PageProcessor) separate from data processing/storage (Pipeline).

2. **Skip Handling**: Use the `setSkip(true)` method on ResultItems when a page doesn't contain the expected data to avoid unnecessary pipeline processing.

3. **Error Handling**: Implement proper error handling in custom pipelines to ensure that failures in processing one page don't affect others.

4. **Type Safety**: Be aware that ResultItems stores objects, so type casting may be necessary when retrieving values in a pipeline.

5. **Multiple Pipelines**: Use multiple pipelines for different processing needs rather than creating complex monolithic pipelines.

---

# Page: URL Processing

# URL Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectors.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectors.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java](webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/utils/UrlUtilsTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/utils/UrlUtilsTest.java)

</details>



This page documents the URL processing utilities in WebMagic, which provide essential functionality for manipulating, normalizing, and extracting components from URLs during the web crawling process. These utilities help ensure proper URL handling throughout the crawling lifecycle, from initial URL discovery to subsequent request generation.

For information about how URLs are managed in the queue, see [Scheduler System](#2.4).

## Overview

URL processing is a critical aspect of any web crawler. WebMagic provides a comprehensive set of utilities to handle various URL-related operations through the `UrlUtils` class. These utilities help with:

1. Converting relative URLs to absolute URLs
2. Extracting components from URLs (domain, host, etc.)
3. Cleaning and normalizing URLs
4. Converting between URL strings and Request objects
5. Detecting character encoding from HTTP headers

```mermaid
graph TD
    subgraph "URL Processing in WebMagic"
        A["URL String"] --> B["URL Canonicalization"]
        A --> C["Component Extraction"]
        A --> D["URL Normalization"]
        A --> E["Charset Detection"]
        
        B --> F["Absolute URL"]
        C --> G["Domain/Host/Path"]
        D --> H["Cleaned URL"]
        E --> I["Character Encoding"]
        
        F --> J["Request Object"]
        G --> J
        H --> J
        I --> J
    end
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java:15-133]()

## URL Canonicalization

URL canonicalization refers to the process of converting relative URLs to absolute URLs, which is essential when extracting links from web pages. The `canonicalizeUrl` method handles this conversion by using a reference URL (typically the URL of the page being processed) to resolve relative paths.

```mermaid
graph LR
    subgraph "URL Canonicalization Process"
        A["Relative URL"] --> B{"Is URL relative?"}
        B -->|"Yes"| C["Create URL with base"]
        B -->|"No"| D["Return as is"]
        
        C --> E["Handle special cases\n(?foo, //path, etc.)"]
        E --> F["Return absolute URL"]
        D --> F
    end
```

### Examples of URL canonicalization:

| Relative URL | Base URL | Result (Absolute URL) |
|--------------|----------|-----------------------|
| `products`   | `http://example.com/store/` | `http://example.com/store/products` |
| `../about`   | `http://example.com/store/items/` | `http://example.com/store/about` |
| `?id=123`    | `http://example.com/page` | `http://example.com/page?id=123` |

The implementation borrows techniques from Jsoup to properly handle various edge cases in URL resolution. The method gracefully handles malformed URLs by returning an empty string when URL parsing fails.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java:32-50](), [webmagic-core/src/test/java/us/codecraft/webmagic/utils/UrlUtilsTest.java:17-36]()

## URL Parsing and Extraction

WebMagic provides several methods to extract different components from a URL:

### Domain Extraction

The `getDomain` method extracts the domain part of a URL without the protocol, path, or port:

```java
String url = "http://www.example.com:8080/path/to/page";
String domain = UrlUtils.getDomain(url); // Returns "www.example.com"
```

### Host Extraction

The `getHost` method extracts the host portion of a URL including the protocol:

```java
String url = "http://www.example.com:8080/path/to/page";
String host = UrlUtils.getHost(url); // Returns "http://www.example.com:8080"
```

### Protocol Removal

The `removeProtocol` method removes the protocol part ("http://", "https://", etc.) from a URL:

```java
String url = "https://www.example.com/path";
String withoutProtocol = UrlUtils.removeProtocol(url); // Returns "www.example.com/path"
```

### Port Removal

The `removePort` method removes the port specification from a domain:

```java
String domain = "www.example.com:8080";
String withoutPort = UrlUtils.removePort(domain); // Returns "www.example.com"
```

```mermaid
graph TD
    subgraph "URL Structure and Extraction"
        URL["http://www.example.com:8080/path?query=value#fragment"]
        
        URL --> Protocol["Protocol\n(http://)"]
        URL --> Domain["Domain\n(www.example.com)"]
        URL --> Port["Port\n(:8080)"]
        URL --> Path["Path\n(/path)"]
        URL --> Query["Query\n(?query=value)"]
        URL --> Fragment["Fragment\n(#fragment)"]
        
        Domain --> GetDomain["getDomain()"]
        Protocol --> GetHost["getHost()"]
        Domain --> GetHost
        Port --> GetHost
        Protocol --> RemoveProtocol["removeProtocol()"]
        Port --> RemovePort["removePort()"]
    end
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java:67-98](), [webmagic-core/src/test/java/us/codecraft/webmagic/utils/UrlUtilsTest.java:38-46]()

## URL Normalization

URL normalization is the process of standardizing URLs to ensure consistent handling throughout the crawling process. WebMagic provides two methods for this purpose:

### Character Encoding in URLs

The `fixIllegalCharacterInUrl` method handles special characters in URLs:
- Replaces spaces with "%20"
- Collapses multiple hash characters (e.g., "##" becomes "#")

```java
String url = "http://example.com/my page##section";
String fixed = UrlUtils.fixIllegalCharacterInUrl(url); // Returns "http://example.com/my%20page#section"
```

The older `encodeIllegalCharacterInUrl` method (now deprecated) only handles space characters.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java:58-65]()

## URL Conversion

WebMagic provides utility methods to convert between URL strings and Request objects, which are the internal representation of URLs within the crawler:

### URL Strings to Request Objects

The `convertToRequests` method converts a collection of URL strings to a list of Request objects:

```java
Collection<String> urls = Arrays.asList("http://example.com", "http://example.org");
List<Request> requests = UrlUtils.convertToRequests(urls);
```

### Request Objects to URL Strings

The `convertToUrls` method performs the reverse operation, converting a collection of Request objects to a list of URL strings:

```java
List<String> urls = UrlUtils.convertToUrls(requests);
```

```mermaid
graph LR
    subgraph "URL Conversion Workflow"
        A["URL Strings"] -->|"convertToRequests()"| B["Request Objects"]
        B -->|"convertToUrls()"| A
        
        C["Spider"] -->|"Extracts URLs"| A
        B -->|"Feed into"| D["Scheduler"]
        D -->|"Poll"| E["Downloader"]
        E -->|"Process"| F["Page Processor"]
        F -->|"Extract new URLs"| A
    end
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java:100-114]()

## Character Set Detection

WebMagic provides a utility method to extract charset information from HTTP Content-Type headers:

```java
String contentType = "text/html; charset=UTF-8";
String charset = UrlUtils.getCharset(contentType); // Returns "UTF-8"
```

The method uses a regular expression to extract the charset value and verifies that it's supported by the Java runtime. If the charset isn't specified or isn't supported, the method returns `null`.

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/utils/UrlUtils.java:116-131](), [webmagic-core/src/test/java/us/codecraft/webmagic/utils/UrlUtilsTest.java:48-51]()

## Integration with Selector System

URL processing is tightly integrated with WebMagic's selector system. After extracting content from HTML using various selectors, links often need to be processed and normalized before being added to the crawler queue.

```mermaid
graph TD
    subgraph "URL Processing in WebMagic Workflow"
        A["Page"] --> B["Selector\n(CSS/XPath/Regex)"]
        B --> C["Extract Links"]
        C --> D["URL Processing"]
        D -->|"canonicalizeUrl()"| E["Normalize URLs"]
        D -->|"fixIllegalCharacterInUrl()"| E
        E --> F["Create Request Objects"]
        F --> G["Add to Scheduler"]
    end
```

WebMagic's `Links` selector can extract all links from an HTML document, after which URL processing utilities help normalize and prepare these URLs for further crawling:

```java
// Example pseudocode showing integration
Page page = download("http://example.com");
List<String> links = page.getHtml().links().all();
for (String link : links) {
    String absoluteUrl = UrlUtils.canonicalizeUrl(link, page.getUrl().toString());
    String normalizedUrl = UrlUtils.fixIllegalCharacterInUrl(absoluteUrl);
    page.addTargetRequest(normalizedUrl);
}
```

Sources: [webmagic-core/src/main/java/us/codecraft/webmagic/selector/Selectors.java:1-56]()

## Summary

URL processing is a foundational component of WebMagic's crawling infrastructure. The utilities provided by the `UrlUtils` class ensure proper handling of URLs throughout the crawling lifecycle:

1. **URL Canonicalization**: Converting relative URLs to absolute URLs
2. **URL Parsing**: Extracting components from URLs (domain, host, etc.)
3. **URL Normalization**: Cleaning and standardizing URLs
4. **URL Conversion**: Converting between string and Request representations
5. **Charset Detection**: Determining character encoding from HTTP headers

These utilities work in conjunction with other WebMagic components such as Selectors, Scheduler, and Downloader to provide a robust URL handling system.

---

# Page: Extension Features

# Extension Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/ResultItems.java](webmagic-core/src/main/java/us/codecraft/webmagic/ResultItems.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/CollectorPipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/CollectorPipeline.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/ResultItemsTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/ResultItemsTest.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/MultiPageModel.java](webmagic-extension/src/main/java/us/codecraft/webmagic/MultiPageModel.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java](webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/AfterExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/AfterExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ConsolePageModelPipeline.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/ConsolePageModelPipeline.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/Extractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/Extractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/FieldExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/FieldExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/HasKey.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/HasKey.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/MultipleField.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/MultipleField.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/PageField.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/PageField.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/SingleField.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/SingleField.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/Source.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/Source.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/SourceTextExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/SourceTextExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java](webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/utils/DoubleKeyMap.java](webmagic-extension/src/main/java/us/codecraft/webmagic/utils/DoubleKeyMap.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/utils/MultiKeyMapBase.java](webmagic-extension/src/main/java/us/codecraft/webmagic/utils/MultiKeyMapBase.java)

</details>



The WebMagic Extension module provides additional features that build upon the core functionality, allowing for more flexible and powerful web crawling solutions. This page documents the extension capabilities that enhance the basic crawling pipeline with annotation-based extraction, multi-page processing, monitoring, and more advanced scheduling mechanisms.

For information about core components like Spider, Downloader, and Scheduler, please refer to [Core Components](#2).

## Overview of Extension Features

WebMagic's extension system enhances the core crawling process with several high-level features:

1. **Annotation-based extraction** - Define data models with annotations to simplify page processing
2. **Multi-page model processing** - Process content spread across multiple pages
3. **Advanced monitoring** - Track and manage spider performance 
4. **Distributed scheduling** - Scale crawling across multiple servers

```mermaid
graph TD
    subgraph "WebMagic Extensions"
        OOSpider["OOSpider"]
        ModelProcessor["ModelPageProcessor"]
        PageModelExtractor["PageModelExtractor"]
        MultiPage["MultiPageModel/Pipeline"]
        Monitor["SpiderMonitor"]
        RedisScheduler["Advanced Schedulers"]
    end
    
    subgraph "Core Components"
        Spider["Spider"]
        PageProcessor["PageProcessor"]
        Pipeline["Pipeline"]
        Scheduler["Scheduler"]
    end
    
    Spider --> OOSpider
    PageProcessor --> ModelProcessor
    Pipeline --> MultiPage
    Scheduler --> RedisScheduler
    
    OOSpider --> ModelProcessor
    ModelProcessor --> PageModelExtractor
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef extension fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Spider,PageProcessor,Pipeline,Scheduler core;
    class OOSpider,ModelProcessor,PageModelExtractor,MultiPage,Monitor,RedisScheduler extension;
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java]()

## Annotation-Based Extraction

The most significant extension feature is the model-driven approach to web scraping through annotations. This allows developers to define extraction patterns declaratively rather than imperatively.

### OOSpider

The `OOSpider` class extends the core `Spider` class to provide annotation-based extraction capabilities. It works with POJOs (Plain Old Java Objects) that have been annotated with extraction rules.

```mermaid
classDiagram
    class Spider {
        +addUrl(String...)
        +run()
    }
    
    class OOSpider {
        -ModelPageProcessor modelPageProcessor
        -ModelPipeline modelPipeline
        +create(Site, Class...)
        +create(Site, PageModelPipeline, Class...)
        +addPageModel(PageModelPipeline, Class...)
    }
    
    class ModelPageProcessor {
        -List~PageModelExtractor~ pageModelExtractorList
        +process(Page)
        +addPageModel(Class)
    }
    
    class PageModelExtractor {
        -List~Pattern~ targetUrlPatterns
        -List~FieldExtractor~ fieldExtractors
        +process(Page)
    }
    
    Spider <|-- OOSpider
    OOSpider --> ModelPageProcessor
    ModelPageProcessor --> PageModelExtractor
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java:41-105](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java:20-98](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:34-253]()

### Key Annotations

WebMagic provides several annotations for defining extraction rules:

| Annotation | Purpose | Target |
|------------|---------|--------|
| `@TargetUrl` | Defines URL patterns to match for extraction | Class |
| `@HelpUrl` | Defines additional URLs to be crawled but not processed | Class |
| `@ExtractBy` | Extracts content using XPath, CSS, or regex selectors | Field, Class |
| `@ExtractByUrl` | Extracts content from the URL itself | Field |
| `@ComboExtract` | Combines multiple `ExtractBy` operations | Field |

Example model class with annotations:

```java
@TargetUrl("http://my.example.com/item/\\d+")
public class Product {
    @ExtractBy("//h1[@class='title']")
    private String name;
    
    @ExtractBy(value = "//div[@class='price']/text()", notNull = true)
    private String price;
    
    @ExtractBy(value = "//div[@class='description']//p/text()", multi = true)
    private List<String> description;
    
    // getters and setters
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:174-203]()

### Using OOSpider

To use the annotation-based extraction, create an `OOSpider` instance with your model class:

```java
// Create a spider with a model class
OOSpider spider = OOSpider.create(
    Site.me().setSleepTime(1000),
    new ConsolePageModelPipeline(),
    Product.class
);

// Start crawling
spider.addUrl("http://my.example.com/list").run();

// For single page extraction
Product product = spider.get("http://my.example.com/item/12345");
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java:84-90](), [webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java:30-47]()

### Extraction Process

When an OOSpider processes a page, it follows these steps:

1. Check if the URL matches any of the patterns defined in `@TargetUrl`
2. If it matches, create a new instance of the model class
3. For each field annotated with an extraction annotation, extract the content
4. Apply any formatters to convert the extracted strings to the field type
5. Set the values on the model instance
6. Process the model with the registered pipelines

```mermaid
flowchart TD
    A["URL matches @TargetUrl?"] -->|Yes| B["Create new model instance"]
    A -->|No| Z["Skip processing"]
    B --> C["For each annotated field"]
    C --> D["Extract content using selector"]
    D --> E["Format content if needed"]
    E --> F["Set field value"]
    F --> G["More fields?"]
    G -->|Yes| C
    G -->|No| H["Process extracted model"]
    H --> I["Pass to pipelines"]
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:206-252]()

## Field Extraction

The extension module provides a robust system for extracting and formatting field values from web pages:

### Field Extractor Hierarchy

```mermaid
classDiagram
    class Extractor {
        #Selector selector
        #Source source
        #boolean notNull
        #boolean multi
    }
    
    class FieldExtractor {
        -Field field
        -Method setterMethod
        -ObjectFormatter objectFormatter
    }
    
    class PageField {
        <<abstract>>
        +operation(Object, FieldExtractor, Logger)
        #convert(String, ObjectFormatter, Logger)
        #setField(Object, FieldExtractor, Object)
    }
    
    class SingleField {
        -String fieldName
        +operation(Object, FieldExtractor, Logger)
    }
    
    class MultipleField {
        -List~String~ fieldNames
        +operation(Object, FieldExtractor, Logger)
    }
    
    Extractor <|-- FieldExtractor
    PageField <|-- SingleField
    PageField <|-- MultipleField
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/Extractor.java:14-40](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/FieldExtractor.java:18-33](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/PageField.java:10-31](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/SingleField.java:10-28](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/MultipleField.java:13-42]()

### Source Types

The `Source` interface defines where the content should be extracted from:

| Source Type | Description |
|-------------|-------------|
| `RawHtml` | Extracts from the raw HTML of the page |
| `RawText` | Extracts from the raw text content of the page |
| `SelectedHtml` | Extracts from HTML previously selected by another extractor |
| `Url` | Extracts from the page URL |

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/Source.java:8-67]()

## Multi-Page Processing

WebMagic extension provides functionality to handle content that spans multiple pages, like articles split across pages.

### MultiPageModel Interface

The `MultiPageModel` interface allows defining models that can be combined from multiple pages:

```java
public interface MultiPageModel {
    // Unique identifier for the object
    public String getPageKey();
    
    // Identifier for this specific page
    public String getPage();
    
    // Other pages that need to be extracted
    public Collection<String> getOtherPages();
    
    // Combine with another page
    public MultiPageModel combine(MultiPageModel multiPageModel);
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/MultiPageModel.java:13-46]()

### MultiPagePipeline

The `MultiPagePipeline` processes multi-page models, storing partial results until all related pages have been processed, then combining them:

```mermaid
flowchart TD
    A["MultiPagePipeline receives model"] --> B["Is model a MultiPageModel?"]
    B -->|Yes| C["Record this page as processed"]
    B -->|No| Z["Process normally"]
    C --> D["Have all related pages been processed?"]
    D -->|No| E["Store partial model for later"]
    D -->|Yes| F["Sort all partial models"]
    F --> G["Combine models in order"]
    G --> H["Replace with combined model"]
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java:20-96]()

## Other Extension Features

### Model Lifecycle Hooks

The extension module provides hooks for additional processing:

- **AfterExtractor** - Interface for models to perform post-processing after fields are extracted
  ```java
  public interface AfterExtractor {
      public void afterProcess(Page page);
  }
  ```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/AfterExtractor.java:10-14]()

### HasKey Interface

The `HasKey` interface can be implemented by model classes to provide a unique identifier for the extracted object:

```java
public interface HasKey {
    public String key();
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/HasKey.java:11-20]()

### Advanced Data Structures

WebMagic extension includes utility classes like `DoubleKeyMap` that support some of the more complex features:

```java
// Example of DoubleKeyMap used in MultiPagePipeline
private DoubleKeyMap<String, String, MultiPageModel> objectMap = 
    new DoubleKeyMap<String, String, MultiPageModel>(ConcurrentHashMap.class);

// Later accessing with two keys
MultiPageModel model = objectMap.get(pageKey, pageNumber);
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/utils/DoubleKeyMap.java:8-111](), [webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java:25]()

## Example Usage

Here's a complete example showing the annotation-based extraction in action:

```java
// Define a model with annotations
@TargetUrl("http://baike.baidu.com/search/word?word=*")
public class BaiduBaike {
    @ExtractBy("//h1[@class=title]/div[@class=lemmaTitleH1]/text()")
    private String name;
    
    @ExtractBy("//div[@id='lemmaContent-0']//div[@class='para']/allText()")
    private String description;
    
    // getters and setters
}

// Create and use an OOSpider
OOSpider ooSpider = OOSpider.create(
    Site.me().setSleepTime(1000),
    BaiduBaike.class
);

// Single page extraction
BaiduBaike baike = ooSpider.get("http://baike.baidu.com/search/word?word=httpclient&pic=1&sug=1&enc=utf8");

// Multi-page extraction
List<String> urls = new ArrayList<String>();
urls.add("http://baike.baidu.com/search/word?word=风力发电");
urls.add("http://baike.baidu.com/search/word?word=太阳能");
List<BaiduBaike> results = ooSpider.getAll(urls);
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java:14-57]()

## Summary

The WebMagic extension module significantly enhances the core capabilities with:

1. **Annotation-based extraction** - Simplifies page processing with declarative annotations
2. **Field extraction system** - Provides flexible content extraction from various sources
3. **Multi-page processing** - Handles content spread across multiple pages
4. **Lifecycle hooks** - Allows for custom processing at different stages of extraction

These features make WebMagic an even more powerful tool for web crawling and data extraction tasks, providing a higher-level, more intuitive API while maintaining the flexibility of the core components.

---

# Page: Annotation-Based Extraction

# Annotation-Based Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/module_webmagic-core.xml](webmagic-core/module_webmagic-core.xml)
- [webmagic-core/src/main/java/us/codecraft/webmagic/ResultItems.java](webmagic-core/src/main/java/us/codecraft/webmagic/ResultItems.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/CollectorPipeline.java](webmagic-core/src/main/java/us/codecraft/webmagic/pipeline/CollectorPipeline.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/ResultItemsTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/ResultItemsTest.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/MultiPageModel.java](webmagic-extension/src/main/java/us/codecraft/webmagic/MultiPageModel.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java](webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/AfterExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/AfterExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ConsolePageModelPipeline.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/ConsolePageModelPipeline.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/Extractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/Extractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/FieldExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/FieldExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/HasKey.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/HasKey.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/MultipleField.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/MultipleField.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/PageField.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/PageField.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/SingleField.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/SingleField.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/Source.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/Source.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/SourceTextExtractor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/model/sources/SourceTextExtractor.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java](webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/utils/DoubleKeyMap.java](webmagic-extension/src/main/java/us/codecraft/webmagic/utils/DoubleKeyMap.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/utils/MultiKeyMapBase.java](webmagic-extension/src/main/java/us/codecraft/webmagic/utils/MultiKeyMapBase.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/formatter/StringTemplateFormatter.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/formatter/StringTemplateFormatter.java)

</details>



This page documents WebMagic's annotation-based extraction system, which provides a declarative approach to web scraping using Java annotations. Instead of implementing the traditional `PageProcessor` interface (see [Page Processing and Selectors](#2.3)), this approach allows you to define extraction rules directly on Plain Old Java Objects (POJOs).

## Overview

The annotation-based extraction system is powered by the `OOSpider` class in the extension module. It enables you to:

- Define target URLs using regular expressions
- Extract data using various selectors (XPath, CSS, Regex, JsonPath)
- Map extracted data directly to Java object fields
- Process multiple model classes in a single spider

```mermaid
classDiagram
    class Spider {
        +addUrl(String... urls)
        +run()
    }
    
    class OOSpider {
        -ModelPageProcessor modelPageProcessor
        -ModelPipeline modelPipeline
        +create(Site, PageModelPipeline, Class...)
        +addPageModel(PageModelPipeline, Class...)
    }
    
    class ModelPageProcessor {
        -List~PageModelExtractor~ pageModelExtractorList
        -boolean extractLinks
        +process(Page)
        +addPageModel(Class)
    }
    
    class PageProcessor {
        <<interface>>
        +process(Page)
        +getSite()
    }
    
    Spider <|-- OOSpider
    PageProcessor <|.. ModelPageProcessor
    ModelPageProcessor *-- "1..*" PageModelExtractor : "contains"
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java]()

## Key Components

### OOSpider

`OOSpider` extends the core `Spider` class to support annotation-based extraction. It creates a `ModelPageProcessor` that handles the extraction process.

```java
OOSpider.create(Site.me(), new JsonFilePageModelPipeline(), MyModel.class)
        .addUrl("http://example.com")
        .thread(5)
        .run();
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/OOSpider.java:84-90]()

### PageModelExtractor

`PageModelExtractor` is responsible for parsing annotations on model classes and extracting data according to the rules they define. It handles:

- URL pattern matching
- Object instantiation
- Field extraction and population
- Post-processing

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java]()

## Annotation Types

WebMagic provides several annotations for defining extraction rules:

### Class-Level Annotations

| Annotation | Purpose | Example |
|------------|---------|---------|
| `@TargetUrl` | Defines URLs to extract data from | `@TargetUrl("http://blog.example.com/post/\\d+")` |
| `@HelpUrl` | Defines URLs to follow but not extract from | `@HelpUrl("http://blog.example.com/archive/\\d+")` |
| `@ExtractBy` | Applies to class for extracting multiple objects from a page | `@ExtractBy(value = "//div[@class='post']", multi = true)` |

### Field-Level Annotations

| Annotation | Purpose | Example |
|------------|---------|---------|
| `@ExtractBy` | Extracts content using selectors | `@ExtractBy("//h1")` |
| `@ExtractByUrl` | Extracts content from the URL | `@ExtractByUrl("article/(\\d+)")` |
| `@ComboExtract` | Combines multiple extraction rules | `@ComboExtract({@ExtractBy("//h1"), @ExtractBy("//title")})` |

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/annotation/]()

## @ExtractBy Options

The most commonly used annotation is `@ExtractBy`, which supports the following options:

```mermaid
classDiagram
    class ExtractBy {
        <<annotation>>
        +String value
        +Type type
        +Source source
        +boolean notNull
        +boolean multi
    }
    
    class Type {
        <<enum>>
        XPath
        Regex
        Css
        JsonPath
    }
    
    class Source {
        <<enum>>
        RawHtml
        RawText
        SelectedHtml
    }
    
    ExtractBy --> Type : uses
    ExtractBy --> Source : uses
```

| Option | Description | Default |
|--------|-------------|---------|
| `value` | The selector expression | (Required) |
| `type` | Selector type: XPath, Regex, Css, JsonPath | XPath |
| `source` | Source to extract from: RawHtml, RawText, SelectedHtml | SelectedHtml |
| `notNull` | Skip the page if this extraction fails | false |
| `multi` | Extract multiple values as a list | false |

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:134-161]()

## Extraction Process

When a page is processed, the following steps occur:

```mermaid
sequenceDiagram
    participant Page
    participant ModelPageProcessor
    participant PageModelExtractor
    participant Model
    
    Page->>ModelPageProcessor: process(page)
    
    loop For each PageModelExtractor
        ModelPageProcessor->>PageModelExtractor: process(page)
        PageModelExtractor->>PageModelExtractor: Check URL pattern match
        
        alt URL matches target pattern
            PageModelExtractor->>Model: Create instance
            
            loop For each FieldExtractor
                PageModelExtractor->>PageModelExtractor: Extract field data
                PageModelExtractor->>Model: Set field value
            end
            
            alt Model implements AfterExtractor
                PageModelExtractor->>Model: afterProcess(page)
            end
            
            PageModelExtractor-->>ModelPageProcessor: Return populated object
            ModelPageProcessor->>Page: putField(modelClass.name, object)
        else URL doesn't match
            PageModelExtractor-->>ModelPageProcessor: Return null
        end
    end
    
    ModelPageProcessor->>ModelPageProcessor: Extract target/help links
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:206-252](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/ModelPageProcessor.java:48-64]()

## Basic Example

Here's a simple example of a model class for extracting blog information:

```java
@TargetUrl("http://my.oschina.net/flashsword/blog/\\d+")
public class OschinaBlog {

    @ExtractBy("//title")
    private String title;

    @ExtractBy(value = "div.BlogContent", type = ExtractBy.Type.Css)
    private String content;

    @ExtractBy(value = "//div[@class='BlogTags']/a/text()", multi = true)
    private List<String> tags;
    
    // Getters and setters
}
```

You can then start the spider:

```java
public static void main(String[] args) {
    OOSpider.create(Site.me()
            .setUserAgent("Mozilla/5.0...")
            .setSleepTime(0)
            .setRetryTimes(3),
            new PageModelPipeline() {
                @Override
                public void process(Object o, Task task) {
                    // Process extracted objects
                }
            }, OschinaBlog.class)
            .thread(10)
            .addUrl("http://my.oschina.net/flashsword/blog")
            .run();
}
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java]()

## Advanced Example

This example shows more advanced features:

```java
@TargetUrl("https://github.com/\\w+/\\w+")
@HelpUrl({"https://github.com/\\w+\\?tab=repositories", "https://github.com/\\w+", "https://github.com/explore/*"})
public class GithubRepo implements HasKey {

    @ExtractBy(value = "//h1[@class='entry-title public']/strong/a/text()", notNull = true)
    private String name;

    @ExtractByUrl("https://github\\.com/(\\w+)/.*")
    private String author;

    @ExtractBy("//div[@id='readme']")
    private String readme;

    @ExtractBy(value = "//div[@class='repository-lang-stats']//li//span[@class='lang']", multi = true)
    private List<String> language;
    
    @Override
    public String key() {
        return author + "_" + name;
    }
    
    // Getters and setters
}
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java]()

## Advanced Features

### Single-Request Extraction

You can extract data from a single URL without starting a full crawl:

```java
OOSpider ooSpider = OOSpider.create(Site.me().setSleepTime(0), BaiduBaike.class);
BaiduBaike baike = ooSpider.<BaiduBaike>get("http://baike.baidu.com/...");
```

Or from multiple URLs:

```java
List<String> urls = new ArrayList<String>();
urls.add("http://baike.baidu.com/...");
urls.add("http://baike.baidu.com/...");
List<BaiduBaike> baikeList = ooSpider.<BaiduBaike>getAll(urls);
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/example/BaiduBaike.java:30-47]()

### AfterExtractor Interface

For additional processing after fields are extracted:

```java
public class MyModel implements AfterExtractor {
    
    @ExtractBy("//title")
    private String title;
    
    @Override
    public void afterProcess(Page page) {
        // Additional processing
    }
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/AfterExtractor.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java]()

### HasKey Interface

For providing a unique key for each extracted object:

```java
public class MyModel implements HasKey {
    
    @Override
    public String key() {
        return uniqueIdentifier;
    }
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/HasKey.java]()

### MultiPageModel Interface

For extracting content that spans multiple pages:

```java
public class Article implements MultiPageModel {
    
    @Override
    public String getPageKey() { ... }
    
    @Override
    public String getPage() { ... }
    
    @Override
    public Collection<String> getOtherPages() { ... }
    
    @Override
    public MultiPageModel combine(MultiPageModel multiPageModel) { ... }
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/MultiPageModel.java](), [webmagic-extension/src/main/java/us/codecraft/webmagic/pipeline/MultiPagePipeline.java]()

## Internal Mechanism

The annotation-based extraction system uses reflection to analyze model classes and create extraction rules:

```mermaid
classDiagram
    class PageModelExtractor {
        -List~Pattern~ targetUrlPatterns
        -List~FieldExtractor~ fieldExtractors
        -Class clazz
        +static create(Class)
        -init(Class)
        +process(Page)
    }
    
    class FieldExtractor {
        -Field field
        -Selector selector
        -Source source
        -Method setterMethod
        -boolean notNull
        -boolean multi
        -ObjectFormatter objectFormatter
    }
    
    class PageField {
        <<abstract>>
        +boolean operation(Object, FieldExtractor, Logger)
    }
    
    class SingleField {
        -String fieldName
    }
    
    class MultipleField {
        -List~String~ fieldNames
    }
    
    PageModelExtractor *-- "1..*" FieldExtractor : "contains"
    PageField <|-- SingleField
    PageField <|-- MultipleField
    FieldExtractor --> PageField : "creates"
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:57-87](), [webmagic-extension/src/main/java/us/codecraft/webmagic/model/fields/PageField.java]()

During initialization:
1. The `PageModelExtractor` parses class-level annotations to define URL patterns
2. It creates `FieldExtractor` instances for each annotated field
3. Each `FieldExtractor` is configured with the appropriate selector type

During page processing:
1. URL patterns are checked for matches
2. If matched, a new model instance is created
3. Each field is extracted and populated using the appropriate selector
4. If the model implements `AfterExtractor`, post-processing is performed
5. The populated object is returned and added to the page's `ResultItems`

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/model/PageModelExtractor.java:206-252]()

## Conclusion

Annotation-based extraction provides a clean, declarative approach to web scraping in WebMagic. It significantly reduces boilerplate code and makes extraction rules easy to understand and maintain. This approach is particularly well-suited for websites with consistent structures where extraction patterns are known in advance.

For more complex scenarios requiring conditional logic, you may need to combine this approach with custom processing by implementing the `AfterExtractor` interface or revert to using a traditional `PageProcessor` implementation.

---

# Page: Advanced Downloaders

# Advanced Downloaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/README.md](webmagic-core/README.md)
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/AbstractDownloader.java](webmagic-core/src/main/java/us/codecraft/webmagic/downloader/AbstractDownloader.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/ProxyProvider.java](webmagic-core/src/main/java/us/codecraft/webmagic/proxy/ProxyProvider.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/SimpleProxyProvider.java](webmagic-core/src/main/java/us/codecraft/webmagic/proxy/SimpleProxyProvider.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/proxy/SimpleProxyProviderTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/proxy/SimpleProxyProviderTest.java)
- [webmagic-extension/README.md](webmagic-extension/README.md)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/downloader/PhantomJSDownloader.java](webmagic-extension/src/main/java/us/codecraft/webmagic/downloader/PhantomJSDownloader.java)
- [webmagic-selenium/README.md](webmagic-selenium/README.md)
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloader.java](webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloader.java)
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java](webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/SeleniumTest.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/SeleniumTest.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloaderTest.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloaderTest.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/WebDriverPoolTest.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/WebDriverPoolTest.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java)
- [webmagic-selenium/src/test/resources/config.ini](webmagic-selenium/src/test/resources/config.ini)

</details>



This document describes specialized downloaders in WebMagic designed for handling websites with dynamic content that cannot be processed by the standard `HttpClientDownloader`. These advanced downloaders can render JavaScript and interact with modern web applications, making them essential for crawling complex websites.

For information about the basic downloader system, see [Downloader System](#2.2).

## Introduction to Advanced Downloaders

WebMagic provides two specialized downloaders for handling JavaScript-heavy websites:

1. **PhantomJSDownloader** - A headless browser solution based on PhantomJS
2. **SeleniumDownloader** - A full browser automation solution using Selenium WebDriver

Both implement the same `Downloader` interface as the standard `HttpClientDownloader`, making them interchangeable in the WebMagic architecture.

```mermaid
classDiagram
    class Downloader {
        <<interface>>
        +download(Request, Task) Page
        +setThread(int)
    }
    
    class AbstractDownloader {
        #onSuccess(Page, Task) void
        #onError(Page, Task, Throwable) void
    }
    
    class HttpClientDownloader {
        -HttpClientGenerator httpClientGenerator
        -ProxyProvider proxyProvider
    }
    
    class PhantomJSDownloader {
        -String phantomJsCommand
        -String crawlJsPath
        #getPage(Request) String
    }
    
    class SeleniumDownloader {
        -WebDriverPool webDriverPool
        -int sleepTime
        -int poolSize
    }
    
    Downloader <|.. AbstractDownloader
    AbstractDownloader <|-- HttpClientDownloader
    AbstractDownloader <|-- PhantomJSDownloader
    AbstractDownloader <|-- SeleniumDownloader
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/downloader/AbstractDownloader.java]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/downloader/PhantomJSDownloader.java]()
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloader.java]()

## PhantomJSDownloader

PhantomJSDownloader uses PhantomJS, a headless WebKit browser that can render JavaScript without displaying a graphical interface. This makes it lighter than full browser automation while still being able to process JavaScript-heavy pages.

### How PhantomJSDownloader Works

The PhantomJSDownloader executes PhantomJS as an external process through command-line invocation. It uses a JavaScript file (`crawl.js`) which instructs PhantomJS to load the requested URL, wait for the page to render, and then return the fully-rendered HTML content.

```mermaid
sequenceDiagram
    participant Spider as "Spider"
    participant PhantomJSD as "PhantomJSDownloader"
    participant PhantomJS as "PhantomJS Process"
    participant Website as "Target Website"
    
    Spider->>PhantomJSD: download(request, task)
    PhantomJSD->>PhantomJS: execute command(phantomjs crawl.js URL)
    PhantomJS->>Website: HTTP request
    Website->>PhantomJS: HTML+JavaScript
    Note over PhantomJS: Executes JavaScript
    PhantomJS->>PhantomJSD: Returns rendered HTML
    PhantomJSD->>Spider: Returns Page object
```

Sources:
- [webmagic-extension/src/main/java/us/codecraft/webmagic/downloader/PhantomJSDownloader.java:85-127]()

### Configuration Options

PhantomJSDownloader offers several constructor options:

1. **Default constructor** - Uses "phantomjs" as the command and locates `crawl.js` in the classpath
2. **Custom PhantomJS command** - Allows specifying a custom command, useful for:
   - Windows environments (e.g., "phantomjs.exe")
   - Including command-line options (e.g., "--ignore-ssl-errors=yes")
   - Using absolute paths to avoid environment variable issues
3. **Custom PhantomJS command and script path** - For when you need to use a custom version of `crawl.js`

The `crawl.js` script is a simple JavaScript file that:
- Takes the URL as a command-line argument
- Creates a webpage object with image loading disabled
- Opens the requested URL
- Outputs the rendered content to standard output
- Closes the page and exits PhantomJS

Example usage:

```java
// Basic usage
PhantomJSDownloader downloader = new PhantomJSDownloader();

// With custom PhantomJS command
PhantomJSDownloader downloader = new PhantomJSDownloader("phantomjs --ignore-ssl-errors=yes");

// With custom command and script path
PhantomJSDownloader downloader = new PhantomJSDownloader("/usr/local/bin/phantomjs", "/path/to/custom/crawl.js");

// Using the downloader with a Spider
Spider.create(processor)
      .setDownloader(downloader)
      .addUrl("https://example.com")
      .run();
```

Sources:
- [webmagic-extension/src/main/java/us/codecraft/webmagic/downloader/PhantomJSDownloader.java:24-79]()

## SeleniumDownloader

SeleniumDownloader uses Selenium WebDriver to control a real browser, providing the most complete JavaScript rendering capabilities. It's particularly useful for websites that require complex JavaScript execution or browser interactions.

### Architecture Overview

SeleniumDownloader manages a pool of WebDriver instances through the `WebDriverPool` class. This pooling mechanism allows for efficient reuse of browser instances across multiple requests.

```mermaid
classDiagram
    class SeleniumDownloader {
        -WebDriverPool webDriverPool
        -int sleepTime
        -int poolSize
        +download(Request, Task) Page
        +setSleepTime(int) SeleniumDownloader
        +close() void
    }
    
    class WebDriverPool {
        -List~WebDriver~ webDriverList
        -BlockingDeque~WebDriver~ innerQueue
        -AtomicInteger stat
        -int capacity
        +get() WebDriver
        +returnToPool(WebDriver) void
        +closeAll() void
    }
    
    class WebDriver {
        <<interface>>
    }
    
    class ChromeDriver {
    }
    
    class FirefoxDriver {
    }
    
    class PhantomJSDriver {
    }
    
    SeleniumDownloader --> WebDriverPool: uses
    WebDriverPool --> WebDriver: manages
    WebDriver <|.. ChromeDriver
    WebDriver <|.. FirefoxDriver
    WebDriver <|.. PhantomJSDriver
```

Sources:
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloader.java]()
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java]()

### How SeleniumDownloader Works

When a request is made, SeleniumDownloader:

1. Obtains a WebDriver instance from the pool
2. Navigates to the requested URL
3. Applies any cookies from the site configuration
4. Waits for the page to load (optional sleep time)
5. Extracts the rendered HTML content
6. Returns the WebDriver to the pool
7. Creates and returns a Page object with the rendered content

### Configuration Options

SeleniumDownloader can be configured in several ways:

1. **ChromeDriver Path** - You can specify the path to the ChromeDriver executable
2. **Sleep Time** - Configure a wait time after page load to ensure JavaScript execution completes
3. **Thread Count** - Set the number of concurrent WebDriver instances in the pool

Example usage:

```java
// Initialize with ChromeDriver path
SeleniumDownloader downloader = new SeleniumDownloader("/path/to/chromedriver");

// Configure sleep time (in milliseconds)
downloader.setSleepTime(1000);

// Set pool size when applying to Spider
Spider.create(processor)
      .setDownloader(downloader)
      .thread(5)  // This will set the pool size
      .addUrl("https://example.com")
      .run();
```

Additionally, the `WebDriverPool` can be configured using a properties file (`config.ini`) to specify:
- Which browser driver to use (chrome, firefox, phantomjs)
- Browser-specific options
- Remote WebDriver URLs

Sources:
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloader.java:46-73]()
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java:67-143]()
- [webmagic-selenium/src/test/resources/config.ini]()

### Resource Management

The `SeleniumDownloader` implements `Closeable`, and its `close()` method should be called to properly shut down all browser instances when crawling is complete:

```java
SeleniumDownloader downloader = new SeleniumDownloader("/path/to/chromedriver");
try {
    // Use the downloader...
} finally {
    downloader.close();  // Closes all browser instances
}
```

Alternatively, when used with Spider:

```java
Spider spider = Spider.create(processor)
                      .setDownloader(downloader)
                      .addUrl("https://example.com");
try {
    spider.run();
} finally {
    downloader.close();
}
```

Sources:
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloader.java:142-145]()

## Proxy Support for Advanced Downloaders

Both advanced downloaders can work with proxies. WebMagic provides a `ProxyProvider` interface that allows for dynamic proxy selection.

```mermaid
classDiagram
    class ProxyProvider {
        <<interface>>
        +getProxy(Request, Task) Proxy
        +returnProxy(Proxy, Page, Task) void
    }
    
    class SimpleProxyProvider {
        -List~Proxy~ proxies
        -AtomicInteger pointer
        +getProxy(Request, Task) Proxy
        +from(Proxy...) SimpleProxyProvider
    }
    
    class Proxy {
        -String host
        -int port
        -String username
        -String password
    }
    
    ProxyProvider <|.. SimpleProxyProvider
    SimpleProxyProvider --> Proxy: manages
```

The `SimpleProxyProvider` implementation provides a round-robin selection of proxies from a predefined list.

Example of configuring a `HttpClientDownloader` with proxies (which can be adapted for advanced downloaders):

```java
HttpClientDownloader downloader = new HttpClientDownloader();
downloader.setProxyProvider(
    SimpleProxyProvider.from(
        new Proxy("proxy1.example.com", 8080),
        new Proxy("proxy2.example.com", 8080)
    )
);
```

For `SeleniumDownloader`, proxy configuration is handled through the browser capabilities in the `WebDriverPool`.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/ProxyProvider.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/proxy/SimpleProxyProvider.java]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/proxy/SimpleProxyProviderTest.java]()

## Choosing the Right Downloader

The choice between standard and advanced downloaders depends on your specific needs:

| Downloader Type | Pros | Cons | Best For |
|----------------|------|------|----------|
| HttpClientDownloader | Fast, lightweight, low resource usage | Cannot execute JavaScript | Static websites, API crawling |
| PhantomJSDownloader | Headless, renders JavaScript, moderate resource usage | Less compatibility with modern web features | Sites with basic JavaScript rendering needs |
| SeleniumDownloader | Full browser capabilities, highest compatibility | High resource usage, slower | Complex web applications, sites requiring user interaction |

### Performance Considerations

1. **Memory Usage**: 
   - SeleniumDownloader requires the most memory, as it runs actual browser instances
   - PhantomJSDownloader is more lightweight but still heavier than HttpClientDownloader

2. **CPU Usage**:
   - Browser rendering is CPU-intensive, especially with multiple instances

3. **Speed**:
   - HttpClientDownloader > PhantomJSDownloader > SeleniumDownloader (in terms of speed)
   - Consider using a smaller thread count with advanced downloaders

4. **Concurrency**:
   - For SeleniumDownloader, set an appropriate pool size based on available system resources
   - Default pool size is 1, which can be a bottleneck for concurrent crawling

## Example Use Case

Here's a complete example using SeleniumDownloader to crawl a JavaScript-heavy website (Huaban.com):

```java
public class HuabanProcessor implements PageProcessor {
    @Override
    public void process(Page page) {
        page.addTargetRequests(page.getHtml().links().regex("http://huaban\\.com/.*").all());
        if (page.getUrl().toString().contains("pins")) {
            page.putField("img", page.getHtml().xpath("//div[@class='image-holder']/a/img/@src").toString());
        } else {
            page.getResultItems().setSkip(true);
        }
    }

    @Override
    public Site getSite() {
        return Site.me().setDomain("huaban.com").setSleepTime(0);
    }

    public static void main(String[] args) {
        SeleniumDownloader downloader = new SeleniumDownloader("/path/to/chromedriver");
        Spider.create(new HuabanProcessor())
              .thread(5)
              .addPipeline(new FilePipeline("/data/webmagic/test/"))
              .setDownloader(downloader)
              .addUrl("http://huaban.com/")
              .runAsync();
    }
}
```

Sources:
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java]()

## Conclusion

Advanced downloaders enable WebMagic to handle modern, JavaScript-heavy websites that the standard HttpClientDownloader cannot process. While they require more resources, they significantly expand the range of websites that can be crawled.

Choose PhantomJSDownloader for moderate JavaScript needs with better performance, or SeleniumDownloader for the most complete browser rendering capabilities when dealing with complex web applications.

---

# Page: Monitoring and Management

# Monitoring and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java](webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java](webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/monitor/SeedUrlWithPortTest.java](webmagic-extension/src/test/java/us/codecraft/webmagic/monitor/SeedUrlWithPortTest.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/monitor/SpiderMonitorTest.java](webmagic-extension/src/test/java/us/codecraft/webmagic/monitor/SpiderMonitorTest.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Kr36NewsModel.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Kr36NewsModel.java)

</details>



## Introduction

WebMagic provides a built-in monitoring and management subsystem that allows developers to track spider performance, monitor crawler status, and diagnose issues in real-time. This module is part of the extension package and leverages Java Management Extensions (JMX) to expose crawler metrics for operational visibility.

The monitoring system focuses on providing runtime information about spiders, including success and error counts, processing speed, and error URLs. This documentation covers the monitoring architecture, implementation details, and usage examples.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:1-116]()

## Architecture

WebMagic's monitoring system follows a JMX-based architecture that integrates with the core Spider component through event listeners. The system registers spiders with the JMX MBean server, making their status and metrics available through standard JMX interfaces.

```mermaid
classDiagram
    class Spider {
        +run()
        +addUrl(String)
        +getStatus()
        +getSpiderListeners()
        +setSpiderListeners(List)
    }
    
    class SpiderListener {
        <<interface>>
        +onSuccess(Request)
        +onError(Request, Exception)
    }
    
    class SpiderMonitor {
        -MBeanServer mbeanServer
        -String jmxServerName
        -List~SpiderStatusMXBean~ spiderStatuses
        +register(Spider...)
        +instance()
    }
    
    class MonitorSpiderListener {
        -AtomicInteger successCount
        -AtomicInteger errorCount
        -List~String~ errorUrls
        +onSuccess(Request)
        +onError(Request, Exception)
    }
    
    class SpiderStatusMXBean {
        <<interface>>
        +getName()
        +getStatus()
        +getLeftPageCount()
        +getSuccessPageCount()
        +getErrorPageCount()
        +getErrorPages()
        +start()
        +stop()
    }
    
    class SpiderStatus {
        -Spider spider
        -MonitorSpiderListener monitorSpiderListener
        +getName()
        +getStatus()
        +getLeftPageCount()
        +getSuccessPageCount()
        +getErrorPageCount()
        +getErrorPages()
        +start()
        +stop()
    }
    
    class MBeanServer {
        +registerMBean(Object, ObjectName)
    }
    
    Spider o-- SpiderListener : has
    SpiderListener <|.. MonitorSpiderListener : implements
    SpiderMonitor *-- MonitorSpiderListener : creates
    SpiderMonitor --> Spider : monitors
    SpiderMonitor --> MBeanServer : registers beans with
    SpiderMonitor o-- SpiderStatusMXBean : manages
    SpiderStatusMXBean <|.. SpiderStatus : implements
    SpiderStatus --> Spider : controls
    SpiderStatus --> MonitorSpiderListener : reads metrics from
```

The monitoring architecture consists of the following components:

1. **SpiderMonitor**: Singleton class that manages the registration of spiders with the JMX system
2. **MonitorSpiderListener**: Implements the SpiderListener interface to collect statistics on spider operations
3. **SpiderStatusMXBean**: Interface defining the management operations and attributes available via JMX
4. **SpiderStatus**: Implementation of SpiderStatusMXBean that provides status information for a specific spider

Sources: 
- [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:27-115]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java:12-26]()

## Core Components

### SpiderMonitor

The `SpiderMonitor` is the central component of the monitoring system. It's implemented as a singleton that registers spiders with the JMX MBean server. The class handles:

- Creation and registration of MBeans for each monitored spider
- Attaching a `MonitorSpiderListener` to each spider to collect metrics
- Providing a simple interface to register spiders for monitoring

Key methods include:

- `instance()`: Returns the singleton instance of SpiderMonitor
- `register(Spider...)`: Registers one or more spiders for monitoring
- `registerMBean(SpiderStatusMXBean)`: Registers a spider status MBean with the JMX server

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:27-77]()

### MonitorSpiderListener

The `MonitorSpiderListener` is an inner class of `SpiderMonitor` that implements the `SpiderListener` interface. It tracks:

- Number of successfully processed pages
- Number of pages with errors
- URLs of pages that encountered errors

This listener is automatically attached to any spider registered with the SpiderMonitor.

```mermaid
sequenceDiagram
    participant Client
    participant SpiderMonitor
    participant Spider
    participant MonitorSpiderListener
    participant MBeanServer
    
    Client->>SpiderMonitor: register(spider)
    SpiderMonitor->>MonitorSpiderListener: create()
    SpiderMonitor->>Spider: getSpiderListeners()
    SpiderMonitor->>Spider: setSpiderListeners(listeners + monitorListener)
    SpiderMonitor->>SpiderMonitor: getSpiderStatusMBean(spider, monitorListener)
    SpiderMonitor->>MBeanServer: registerMBean(spiderStatusMBean)
    
    Note over Spider, MonitorSpiderListener: During spider execution
    Spider->>MonitorSpiderListener: onSuccess(request)
    MonitorSpiderListener->>MonitorSpiderListener: successCount.incrementAndGet()
    Spider->>MonitorSpiderListener: onError(request, exception)
    MonitorSpiderListener->>MonitorSpiderListener: errorCount.incrementAndGet()
    MonitorSpiderListener->>MonitorSpiderListener: errorUrls.add(request.getUrl())
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:79-109]()

### SpiderStatusMXBean and SpiderStatus

The `SpiderStatusMXBean` interface defines the operations and attributes that are exposed via JMX. The `SpiderStatus` class implements this interface and provides actual status information for a specific spider.

These components expose the following information through JMX:

- Spider name and status
- Number of pages remaining to be processed
- Number of successfully processed pages
- Number of pages with errors
- List of error page URLs

They also provide operations to start and stop the spider.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:67-69]()

## Using the Monitoring System

### Basic Usage

To use the SpiderMonitor, follow these steps:

1. Create and configure your Spider instance
2. Get the SpiderMonitor singleton instance
3. Register your spider with the monitor
4. Start your spider

```java
Spider spider = Spider.create(new MyPageProcessor())
        .addUrl("https://example.com")
        .thread(5);

SpiderMonitor.instance().register(spider);
spider.start();
```

The monitor will automatically track the spider's progress and make its status available through JMX.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java:14-24]()

### Monitoring Multiple Spiders

You can monitor multiple spiders simultaneously by registering them with the same SpiderMonitor instance:

```java
Spider spider1 = Spider.create(new FirstProcessor())
        .addUrl("https://example1.com");
Spider spider2 = Spider.create(new SecondProcessor())
        .addUrl("https://example2.com");

SpiderMonitor.instance().register(spider1, spider2);
spider1.start();
spider2.start();
```

Each spider will be registered as a separate MBean with a unique name based on its domain.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java:16-24]()

### Using with OOSpider

SpiderMonitor works with both regular spiders and OOSpiders. Here's an example with an OOSpider:

```java
Spider spider = OOSpider.create(Site.me().setSleepTime(1000),
        new ConsolePageModelPipeline(), MyModel.class)
        .addUrl("https://example.com");

SpiderMonitor.instance().register(spider);
spider.start();
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Kr36NewsModel.java:33-43]()

## JMX Integration

### JMX Architecture

WebMagic's monitoring system integrates with Java's built-in JMX (Java Management Extensions) framework. When a spider is registered with the SpiderMonitor, a corresponding MBean is created and registered with the platform MBean server.

```mermaid
flowchart TD
    subgraph "JMX Architecture"
        JMXClient["JMX Client\n(JConsole, VisualVM, etc.)"]
        JMXServer["JMX Server"]
        MBeanServer["Platform MBeanServer"]
        SpiderMonitor["SpiderMonitor"]
        SpiderStatusMBean["SpiderStatusMXBean"]
        Spider["Spider"]
        
        JMXClient <--> JMXServer
        JMXServer <--> MBeanServer
        MBeanServer <--> SpiderStatusMBean
        SpiderMonitor --> MBeanServer: "registers beans"
        SpiderStatusMBean --> Spider: "controls/monitors"
    end
```

The MBean name is formatted as `WebMagic:name=domainName`, where `domainName` is derived from the spider's seed URL with the port removed.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:111-114]()

### Accessing JMX Metrics

To view and manage the exposed metrics, you can use any standard JMX client, such as:

1. **JConsole**: Included with the JDK
2. **VisualVM**: A standalone tool with JMX plugins
3. **Java Mission Control**: Oracle's advanced monitoring tool

To connect with JConsole:

1. Start your application with the SpiderMonitor
2. Launch JConsole (usually in JDK_HOME/bin/jconsole)
3. Connect to your application process
4. Navigate to the MBeans tab
5. Find and expand the "WebMagic" domain
6. Select a spider to view its attributes and operations

### Available Metrics and Operations

Through JMX, the following metrics and operations are available:

| Type | Name | Description |
|------|------|-------------|
| Attribute | Name | The name of the spider (based on domain) |
| Attribute | Status | Current status of the spider |
| Attribute | LeftPageCount | Number of pages in queue waiting to be processed |
| Attribute | SuccessPageCount | Number of pages successfully processed |
| Attribute | ErrorPageCount | Number of pages that encountered errors |
| Attribute | ErrorPages | List of URLs that encountered errors |
| Operation | start | Starts the spider |
| Operation | stop | Stops the spider |

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/monitor/SpiderMonitor.java:61-62]()

## Custom Monitoring

WebMagic allows for extending the monitoring system through inheritance and custom implementations.

### Custom SpiderStatus

You can create a custom SpiderStatus by extending the SpiderMonitor class and overriding the `getSpiderStatusMBean` method:

```java
SpiderMonitor customMonitor = new SpiderMonitor() {
    @Override
    protected SpiderStatusMXBean getSpiderStatusMBean(Spider spider, MonitorSpiderListener monitorSpiderListener) {
        return new CustomSpiderStatus(spider, monitorSpiderListener);
    }
};
```

Your custom SpiderStatus class can provide additional metrics or override the default behavior.

Sources: [webmagic-extension/src/test/java/us/codecraft/webmagic/monitor/SpiderMonitorTest.java:14-30]()

## Examples

### Basic Monitoring Example

This example shows how to set up monitoring for a simple spider:

```java
public class MonitorExample {
    public static void main(String[] args) throws Exception {
        Spider spider = Spider.create(new MyPageProcessor())
                .addUrl("https://example.com");
                
        SpiderMonitor.instance().register(spider);
        spider.start();
    }
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java:12-26]()

### Monitoring Multiple Spiders

This example demonstrates monitoring multiple spiders simultaneously:

```java
public class MultiSpiderMonitorExample {
    public static void main(String[] args) throws Exception {
        Spider spider1 = Spider.create(new MyFirstProcessor())
                .addUrl("https://example1.com");
        Spider spider2 = Spider.create(new MySecondProcessor())
                .addUrl("https://example2.com");
                
        SpiderMonitor.instance().register(spider1, spider2);
        spider1.start();
        spider2.start();
    }
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/example/MonitorExample.java:14-24]()

### Monitoring a Spider with Port in URL

When registering a spider with a URL that includes a port, the SpiderMonitor automatically removes the port from the MBean name to avoid naming issues:

```java
Spider spider = Spider.create(new MyProcessor())
        .addUrl("http://example.com:8080/");
SpiderMonitor.instance().register(spider);
```

The resulting MBean will be registered with name "WebMagic:name=example.com" (port removed).

Sources: [webmagic-extension/src/test/java/us/codecraft/webmagic/monitor/SeedUrlWithPortTest.java:14-21]()

---

# Page: Scripting Support

# Scripting Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/Params.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/Params.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptConsole.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptConsole.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptEnginePool.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptEnginePool.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessorBuilder.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessorBuilder.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/config/CommandLineOption.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/config/CommandLineOption.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/config/ConfigLogger.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/config/ConfigLogger.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/JRuby.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/JRuby.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Javascript.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Javascript.java)
- [webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Jython.java](webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Jython.java)
- [webmagic-scripts/src/test/java/us/codecraft/webmagic/scripts/ScriptProcessorTest.java](webmagic-scripts/src/test/java/us/codecraft/webmagic/scripts/ScriptProcessorTest.java)

</details>



This document details WebMagic's scripting functionality, which allows users to write web crawlers using popular scripting languages instead of Java. The scripting support module provides a lightweight interface for implementing page processors in JavaScript, Ruby, and Python through the Java Scripting API (JSR-223).

## 1. Overview

WebMagic's scripting support enables developers to:
- Write web crawlers in familiar scripting languages
- Develop and modify crawlers without recompiling Java code
- Create quick prototypes and one-off crawlers
- Integrate WebMagic into environments where Java development is not primary

The scripting functionality is provided by the `webmagic-scripts` module, which bridges WebMagic's core crawling capabilities with various scripting engines.

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java:1-70]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Javascript.java:1-16]()

## 2. Architecture

### 2.1 Component Architecture

```mermaid
classDiagram
    class PageProcessor {
        <<interface>>
        +process(Page)
        +getSite()
    }
    
    class ScriptProcessor {
        -ScriptEnginePool enginePool
        -String defines
        -String script
        -Language language
        -Site site
        +process(Page)
        +getSite()
    }
    
    class Language {
        <<abstract>>
        #String engineName
        #String defineFile
        #String result
        +process(ScriptEngine, String, String, Page)
    }
    
    class Javascript {
        +process(ScriptEngine, String, String, Page)
    }
    
    class JRuby {
        +process(ScriptEngine, String, String, Page)
    }
    
    class Jython {
        +process(ScriptEngine, String, String, Page)
    }
    
    class ScriptEnginePool {
        -AtomicInteger availableCount
        -LinkedBlockingQueue~ScriptEngine~ scriptEngines
        +getEngine()
        +release(ScriptEngine)
    }
    
    class ScriptProcessorBuilder {
        -Language language
        -String script
        -int threadNum
        +language(Language)
        +script(String)
        +scriptFromFile(String)
        +scriptFromClassPathFile(String)
        +thread(int)
        +build()
    }
    
    PageProcessor <|.. ScriptProcessor
    ScriptProcessor --> Language
    ScriptProcessor --> ScriptEnginePool
    Language <|-- Javascript
    Language <|-- JRuby
    Language <|-- Jython
    ScriptProcessorBuilder ..> ScriptProcessor : creates
```

The `ScriptProcessor` implements the WebMagic `PageProcessor` interface, allowing it to be used with the standard Spider component. It delegates the actual page processing to scripts written in various languages.

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java:20-70]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Language.java]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptEnginePool.java:15-40]()

### 2.2 Execution Flow

```mermaid
sequenceDiagram
    participant Spider
    participant ScriptProcessor
    participant ScriptEnginePool
    participant ScriptEngine
    participant Language

    Spider->>ScriptProcessor: process(Page)
    ScriptProcessor->>ScriptEnginePool: getEngine()
    ScriptEnginePool-->>ScriptProcessor: engine
    ScriptProcessor->>ScriptEngine: setAttribute("page", page)
    ScriptProcessor->>ScriptEngine: setAttribute("config", site)
    ScriptProcessor->>Language: process(engine, defines, script, page)
    Language->>ScriptEngine: eval(defines + script)
    ScriptEngine-->>Language: result
    Language->>ScriptProcessor: processed data
    ScriptProcessor->>ScriptEnginePool: release(engine)
    ScriptProcessor-->>Spider: processed page
```

When the Spider invokes the `ScriptProcessor`, it acquires a `ScriptEngine` from the pool, sets up the execution context with references to the Page and Site objects, executes the script, and then returns the engine to the pool.

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java:47-62]()

## 3. Supported Languages

WebMagic's scripting module officially supports the following languages:

| Language   | Engine Name | Implementation Class | Definition File       |
|------------|-------------|----------------------|----------------------|
| JavaScript | javascript  | Javascript           | js/defines.js        |
| Ruby       | jruby       | JRuby               | ruby/defines.rb      |
| Python     | jython      | Jython              | python/defines.py    |

Each language implementation extends the abstract `Language` class and provides a specific way to process scripts and extract data from the execution result.

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Javascript.java:8-16]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/JRuby.java:13-26]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Jython.java:13-27]()

## 4. Using the Scripting Module

### 4.1 Creating a Script Processor

The `ScriptProcessorBuilder` class provides a fluent API for creating `ScriptProcessor` instances:

```java
// Create a JavaScript processor
ScriptProcessor processor = ScriptProcessorBuilder.custom()
    .language(new Javascript())
    .scriptFromFile("path/to/script.js")
    .thread(4)
    .build();

// Create a Ruby processor with script content
ScriptProcessor processor = ScriptProcessorBuilder.custom()
    .language(new JRuby())
    .script("# Ruby code here...")
    .build();
```

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessorBuilder.java:18-73]()
[webmagic-scripts/src/test/java/us/codecraft/webmagic/scripts/ScriptProcessorTest.java:18-38]()

### 4.2 Script Structure

Each language has a specific way to interact with the WebMagic framework:

#### JavaScript

In JavaScript, the page object is directly accessible:

```javascript
// Use the page object to access WebMagic functionality
var title = page.getHtml().xpath("//title/text()").get();
page.putField("title", title);

// Add more URLs to crawl
var links = page.getHtml().links().all();
page.addTargetRequests(links);
```

#### Ruby

In Ruby, scripts must return a hash with the extracted data:

```ruby
# Extract data and return as a hash
title = page.getHtml().xpath("//title/text()").get()
links = page.getHtml().links().all()
page.addTargetRequests(links)

# Return results in a hash
{"title" => title, "url" => page.getUrl().toString()}
```

#### Python

In Python, scripts must populate a dictionary named `result`:

```python
# Extract data
title = page.getHtml().xpath("//title/text()").get()
links = page.getHtml().links().all()
page.addTargetRequests(links)

# Populate the result dictionary
result = {"title": title, "url": page.getUrl().toString()}
```

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Javascript.java:13-15]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/JRuby.java:18-25]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Jython.java:18-25]()

### 4.3 Language-Specific Handling

```mermaid
flowchart TD
    subgraph "Script Execution"
        ScriptProcessor["ScriptProcessor"] --> |"JavaScript"| A[Evaluate Script]
        ScriptProcessor --> |"Ruby"| B["Evaluate Script\nExtract Result Hash"]
        ScriptProcessor --> |"Python"| C["Evaluate Script\nExtract result Dict"]
        
        A --> PageProcessing["Page Processing Complete"]
        B --> ResultExtraction["Extract Key-Value Pairs\nfrom Ruby Hash"]
        C --> PyResultExtraction["Extract Key-Value Pairs\nfrom Python Dict"]
        
        ResultExtraction --> ResultItems["Add to Page ResultItems"]
        PyResultExtraction --> ResultItems
    end
```

Different scripting languages have different mechanisms for returning data:

- **JavaScript**: Direct page manipulation through the provided `page` object
- **Ruby**: Returns a Ruby hash which is converted to Java objects
- **Python**: Populates a predefined Python dictionary named `result`

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Javascript.java:13-15]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/JRuby.java:18-25]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/languages/Jython.java:18-25]()

## 5. Command-Line Interface

The `ScriptConsole` class provides a command-line interface for running WebMagic scripts:

```
Usage: java -jar webmagic.jar [-l language] -f script_file [-t thread_num] [-s sleep_time] [-g log_level] url1 [url2 url3]
```

Command-line options:

| Option | Long Name  | Description                                       | Default    |
|--------|------------|---------------------------------------------------|------------|
| -l     | --language | Script language (js, ruby, python)                | JavaScript |
| -f     | --file     | Script file path (required)                       | -          |
| -t     | --thread   | Number of threads                                 | 1          |
| -s     | --sleep    | Sleep time between requests (ms)                  | 1000       |
| -g     | --logger   | Log level (debug, info, warn, trace, off, error)  | -          |

Example command:

```bash
java -jar webmagic.jar -l js -f crawler.js -t 4 -s 500 https://example.com
```

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptConsole.java:18-80]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/config/CommandLineOption.java:1-82]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/Params.java:15-47]()

## 6. Thread Management

The `ScriptEnginePool` provides thread-safe access to script engines. When creating a `ScriptProcessor`, you can specify the number of threads to use. The engine pool will create that many script engine instances and manage their allocation to avoid concurrency issues.

```mermaid
flowchart TD
    Spider["Spider\n(multi-threaded)"] --> |"Thread 1"| Worker1["Worker Thread 1"]
    Spider --> |"Thread 2"| Worker2["Worker Thread 2"]
    Spider --> |"Thread 3"| Worker3["Worker Thread 3"]
    
    Worker1 --> |"getEngine()"| Pool["ScriptEnginePool"]
    Worker2 --> |"getEngine()"| Pool
    Worker3 --> |"getEngine()"| Pool
    
    Pool --> |"Engine 1"| Worker1
    Pool --> |"Engine 2"| Worker2
    Pool --> |"Engine 3"| Worker3
    
    Worker1 --> |"process(page)"| Engine1["ScriptEngine 1"]
    Worker2 --> |"process(page)"| Engine2["ScriptEngine 2"]
    Worker3 --> |"process(page)"| Engine3["ScriptEngine 3"]
    
    Worker1 --> |"release(engine)"| Pool
    Worker2 --> |"release(engine)"| Pool
    Worker3 --> |"release(engine)"| Pool
```

The pool ensures that each thread gets its own script engine, preventing concurrency issues that might arise from sharing engines across threads.

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptEnginePool.java:15-40]()
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java:32-45]()

## 7. Integration with WebMagic Core

The `ScriptProcessor` seamlessly integrates with WebMagic's core components:

```mermaid
flowchart TD
    subgraph "WebMagic Core"
        Spider["Spider"] --> Downloader["Downloader"]
        Downloader --> Page["Page"]
        Page --> PageProcessor["PageProcessor Interface"]
        PageProcessor --> Pipeline["Pipeline"]
    end
    
    subgraph "Scripting Module"
        ScriptProcessor["ScriptProcessor"] -.-> PageProcessor
        ScriptProcessor --> ScriptEnginePool["ScriptEnginePool"]
        ScriptProcessor --> Languages["Language Implementations"]
        Languages --> JavaScript["JavaScript"]
        Languages --> Ruby["Ruby"]
        Languages --> Python["Python"]
        ScriptEnginePool --> JSR223["JSR-223 Script Engines"]
    end
```

By implementing the `PageProcessor` interface, the `ScriptProcessor` can be used with any WebMagic Spider, allowing scripts to be seamlessly integrated into the WebMagic ecosystem.

Sources:
[webmagic-scripts/src/main/java/us/codecraft/webmagic/scripts/ScriptProcessor.java:20-70]()
[webmagic-scripts/src/test/java/us/codecraft/webmagic/scripts/ScriptProcessorTest.java:18-38]()

## 8. Conclusion

WebMagic's scripting support provides a flexible way to write web crawlers in popular scripting languages while leveraging the robust WebMagic framework. This enables quick prototyping, easier maintenance, and integration with non-Java environments.

For more information about other extension features, see:
- [Annotation-Based Extraction](#3.1)
- [Advanced Downloaders](#3.2)
- [Monitoring and Management](#3.3)

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/README.md](webmagic-core/README.md)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java)
- [webmagic-extension/README.md](webmagic-extension/README.md)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java](webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java)
- [webmagic-selenium/README.md](webmagic-selenium/README.md)
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java](webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/SeleniumTest.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/SeleniumTest.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloaderTest.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/SeleniumDownloaderTest.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/WebDriverPoolTest.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/downloader/selenium/WebDriverPoolTest.java)
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java](webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java)
- [webmagic-selenium/src/test/resources/config.ini](webmagic-selenium/src/test/resources/config.ini)

</details>



This page documents advanced features and configurations of WebMagic for complex crawling scenarios. It covers persistent scheduling, distributed crawling, JavaScript page rendering, and other sophisticated use cases. For basic crawling configuration, see [Core Components](#2), and for annotation-based extraction, see [Annotation-Based Extraction](#3.1).

## Advanced Scheduler Implementations

WebMagic provides several specialized schedulers for different crawling requirements beyond the basic `QueueScheduler`. These advanced schedulers enable features like persistence, distributed operation, and priority-based crawling.

```mermaid
classDiagram
    class Scheduler {
        <<interface>>
        +push(Request, Task)
        +poll(Task)
    }
    
    class DuplicateRemovedScheduler {
        <<abstract>>
        #DuplicateRemover duplicateRemover
        +push(Request, Task)
        #pushWhenNoDuplicate(Request, Task)
    }
    
    class QueueScheduler {
        -BlockingQueue~Request~ queue
        +pushWhenNoDuplicate(Request, Task)
        +poll(Task)
    }
    
    class FileCacheQueueScheduler {
        -String filePath
        -PrintWriter fileUrlWriter
        -PrintWriter fileCursorWriter
        -AtomicInteger cursor
        +FileCacheQueueScheduler(String filePath)
        +pushWhenNoDuplicate(Request, Task)
        +poll(Task)
    }
    
    class RedisScheduler {
        -JedisPool pool
        +RedisScheduler(String host)
        +RedisScheduler(JedisPool pool)
        +resetDuplicateCheck(Task)
        +pushWhenNoDuplicate(Request, Task)
        +poll(Task)
    }
    
    class PriorityScheduler {
        -LinkedBlockingQueue~Request~ noPriorityQueue
        -PriorityBlockingQueue~Request~ priorityQueuePlus
        -PriorityBlockingQueue~Request~ priorityQueueMinus
        +pushWhenNoDuplicate(Request, Task)
        +poll(Task)
    }
    
    class RedisPriorityScheduler {
        +RedisPriorityScheduler(String host)
        +RedisPriorityScheduler(JedisPool pool)
        +pushWhenNoDuplicate(Request, Task)
        +poll(Task)
    }
    
    Scheduler <|-- DuplicateRemovedScheduler
    DuplicateRemovedScheduler <|-- QueueScheduler
    DuplicateRemovedScheduler <|-- FileCacheQueueScheduler
    DuplicateRemovedScheduler <|-- RedisScheduler
    RedisScheduler <|-- RedisPriorityScheduler
    DuplicateRemovedScheduler <|-- PriorityScheduler
```

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java]()

### Persistent Crawling with FileCacheQueueScheduler

`FileCacheQueueScheduler` enables crawling to resume from where it left off after a shutdown or crash. It accomplishes this by saving the request queue and crawling state to disk.

```mermaid
flowchart TD
    subgraph "FileCacheQueueScheduler"
        init["init(Task)"] --> readFile["readFile()"]
        readFile --> readCursorFile["readCursorFile()"]
        readFile --> readUrlFile["readUrlFile()"]
        
        push["pushWhenNoDuplicate(Request, Task)"] --> fileUrlWriter["fileUrlWriter.println()"]
        
        poll["poll(Task)"] --> incrementCursor["cursor.incrementAndGet()"]
        incrementCursor --> fileCursorWriter["fileCursorWriter.println()"]
        incrementCursor --> queuePoll["queue.poll()"]
        
        flush["flush()"] --> flushWriter["fileUrlWriter.flush()"]
        flush --> flushCursor["fileCursorWriter.flush()"]
    end
    
    subgraph "File System"
        urlsFile[".urls.txt file"]
        cursorFile[".cursor.txt file"]
    end
    
    fileUrlWriter --> urlsFile
    fileCursorWriter --> cursorFile
    readUrlFile -.-> urlsFile
    readCursorFile -.-> cursorFile
```

To use `FileCacheQueueScheduler`, specify a directory path where the crawling state will be saved:

```java
Spider.create(pageProcessor)
    .setScheduler(new FileCacheQueueScheduler("/path/to/store/state"))
    .addUrl("http://example.com")
    .run();
```

When the spider is restarted, it will automatically resume crawling from where it left off by reading the state files.

Sources:
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java]()

### Priority-based Scheduling with PriorityScheduler

`PriorityScheduler` allows URLs to be crawled based on their priority level, with higher priority requests processed first. This is useful when certain pages are more important than others.

```java
// Create a spider with PriorityScheduler
Spider spider = Spider.create(pageProcessor)
    .setScheduler(new PriorityScheduler())
    .addUrl("http://example.com");

// Set priority for a specific URL (higher number = higher priority)
Request request = new Request("http://example.com/important");
request.setPriority(10);
spider.addRequest(request);

// Set negative priority for lower importance
Request lowPriorityRequest = new Request("http://example.com/less-important");
lowPriorityRequest.setPriority(-5);
spider.addRequest(lowPriorityRequest);
```

The `PriorityScheduler` manages three separate queues:
1. A queue for positive priority requests (processed first)
2. A queue for zero priority requests (processed second)
3. A queue for negative priority requests (processed last)

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java]()

### Distributed Crawling with RedisScheduler

For large-scale crawling projects, `RedisScheduler` enables distributing crawling across multiple machines using Redis as a centralized queue.

```mermaid
flowchart TD
    subgraph "Machine 1"
        spider1["Spider Instance"] --> redisScheduler1["RedisScheduler"]
    end
    
    subgraph "Machine 2"
        spider2["Spider Instance"] --> redisScheduler2["RedisScheduler"]
    end
    
    subgraph "Machine 3"
        spider3["Spider Instance"] --> redisScheduler3["RedisScheduler"]
    end
    
    redisServer["Redis Server"] <--> redisScheduler1
    redisServer <--> redisScheduler2
    redisServer <--> redisScheduler3
    
    subgraph "Redis Data Structures"
        urlSet["SET_UUID (URL Duplication Check)"]
        urlQueue["QUEUE_UUID (Request Queue)"]
        metaHashMap["ITEM_UUID (Request Metadata)"]
    end
    
    redisServer --- urlSet
    redisServer --- urlQueue
    redisServer --- metaHashMap
```

To use `RedisScheduler`, you need a running Redis server:

```java
// Create a spider with RedisScheduler pointing to Redis server
Spider spider = Spider.create(pageProcessor)
    .setScheduler(new RedisScheduler("redis-server-hostname"))
    .addUrl("http://example.com")
    .run();
```

Key features of `RedisScheduler`:
- Uses Redis SET for duplicate URL checking
- Uses Redis LIST for the request queue
- Uses Redis HASH to store request metadata (headers, cookies, etc.)
- All instances of the spider across multiple machines share the same queue

Sources:
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java]()

### Combined Redis and Priority with RedisPriorityScheduler

`RedisPriorityScheduler` combines distributed crawling capabilities with priority-based scheduling:

```java
// Create a spider with RedisPriorityScheduler
Spider spider = Spider.create(pageProcessor)
    .setScheduler(new RedisPriorityScheduler("redis-server-hostname"))
    .addUrl("http://example.com");

// Add requests with different priorities
Request highPriorityRequest = new Request("http://example.com/important");
highPriorityRequest.setPriority(10);
spider.addRequest(highPriorityRequest);
```

This scheduler uses Redis sorted sets (ZSET) to maintain separate priority queues:
- Positive priority requests in one sorted set
- Zero priority requests in a standard list
- Negative priority requests in another sorted set

Sources:
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java]()
- [webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java]()

## JavaScript Rendering with Selenium

WebMagic provides the `webmagic-selenium` module for crawling JavaScript-heavy websites that require a browser to render the content.

```mermaid
flowchart TD
    subgraph "Selenium Integration"
        spider["Spider"] --> seleniumDownloader["SeleniumDownloader"]
        seleniumDownloader --> webDriverPool["WebDriverPool"]
        webDriverPool --> driver["Browser Driver (Chrome/Firefox/PhantomJS)"]
        driver --> renderedPage["Rendered HTML Page"]
        renderedPage --> pageProcessor["PageProcessor"]
    end
    
    subgraph "Configuration"
        configFile["config.ini"] -.-> webDriverPool
        driverPath["Driver Path (chromedriver, etc.)"] -.-> seleniumDownloader
    end
```

### Setting Up Selenium Downloader

To use Selenium for JavaScript rendering:

```java
// Create a new SeleniumDownloader with path to the driver executable
SeleniumDownloader downloader = new SeleniumDownloader("/path/to/chromedriver");

// Configure the spider to use this downloader
Spider.create(pageProcessor)
    .setDownloader(downloader)
    .addUrl("http://example.com")
    .run();
```

### Configuration Options

The Selenium integration can be configured either through code or via a configuration file:

```java
// Set additional options
SeleniumDownloader downloader = new SeleniumDownloader("/path/to/chromedriver");
downloader.setSleepTime(10000); // Wait 10 seconds for JavaScript to execute
```

You can also configure the WebDriver behavior through the `config.ini` file, which should contain:

```
driver=chrome  # or firefox, phantomjs
phantomjs_exec_path=/path/to/phantomjs
```

Sources:
- [webmagic-selenium/src/main/java/us/codecraft/webmagic/downloader/selenium/WebDriverPool.java]()
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java]()
- [webmagic-selenium/src/test/resources/config.ini]()

## Example: Crawling a JavaScript-heavy Website

Here's a complete example of crawling a JavaScript-heavy website (Huaban.com) with Selenium integration:

```java
public class HuabanProcessor implements PageProcessor {
    private Site site = Site.me().setDomain("huaban.com").setSleepTime(0);

    @Override
    public void process(Page page) {
        // Extract links for further crawling
        page.addTargetRequests(page.getHtml().links().regex("http://huaban\\.com/.*").all());
        
        // Extract image data from pages that contain "pins"
        if (page.getUrl().toString().contains("pins")) {
            page.putField("img", page.getHtml().xpath("//div[@class='image-holder']/a/img/@src").toString());
        } else {
            page.getResultItems().setSkip(true);
        }
    }

    @Override
    public Site getSite() {
        return site;
    }

    public static void main(String[] args) {
        Spider.create(new HuabanProcessor())
                .thread(5)
                .addPipeline(new FilePipeline("/path/to/output/"))
                .setDownloader(new SeleniumDownloader("/path/to/chromedriver"))
                .addUrl("http://huaban.com/")
                .runAsync();
    }
}
```

Sources:
- [webmagic-selenium/src/test/java/us/codecraft/webmagic/samples/HuabanProcessor.java]()

## Advanced Link Extraction

WebMagic provides a `LinksSelector` for extracting absolute URLs from a page:

```java
// Extract all links from a page
List<String> links = page.getHtml().links().all();

// Extract links that match a pattern
List<String> specificLinks = page.getHtml().links().regex("http://example\\.com/item/\\d+").all();
```

The `LinksSelector` automatically converts relative URLs to absolute URLs based on the page's base URI.

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java]()
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java]()

## Best Practices for Advanced WebMagic Usage

### Handling Large-scale Crawling

For large-scale crawling projects:

1. **Use Redis-based schedulers** for distributed crawling
   ```java
   Spider.create(processor)
       .setScheduler(new RedisScheduler("redis-host"))
       .thread(10)
       .addUrl("http://example.com")
       .run();
   ```

2. **Implement breadth-first crawling** for more balanced resource usage
   ```java
   // URLs with the same priority will be crawled in breadth-first order
   Spider.create(processor)
       .setScheduler(new QueueScheduler())
       .thread(10)
       .addUrl("http://example.com")
       .run();
   ```

3. **Set appropriate thread count** based on your resources and target site's limitations
   ```java
   // For memory-intensive operations, use fewer threads
   Spider.create(processor)
       .thread(3)
       .addUrl("http://example.com")
       .run();
   ```

### Combining Advanced Features

Multiple advanced features can be combined for sophisticated crawling scenarios:

```java
// Create a distributed, priority-based, persistent crawler
Spider spider = Spider.create(pageProcessor)
    // Use Redis for distributed crawling with priority support
    .setScheduler(new RedisPriorityScheduler("redis-host"))
    // Use Selenium for JavaScript rendering
    .setDownloader(new SeleniumDownloader("/path/to/chromedriver"))
    // Set multiple threads
    .thread(5)
    // Add pipelines for data processing
    .addPipeline(new JsonFilePipeline("/path/to/output"))
    .addUrl("http://example.com");

// Add requests with different priorities
Request highPriorityRequest = new Request("http://example.com/important");
highPriorityRequest.setPriority(10);
spider.addRequest(highPriorityRequest);

// Run asynchronously
spider.runAsync();
```

## Summary

WebMagic provides several advanced features for handling complex crawling scenarios:

| Feature | Implementation | Use Case |
|---------|---------------|----------|
| Persistent Crawling | `FileCacheQueueScheduler` | Crawlers that need to survive restarts or crashes |
| Priority-based Crawling | `PriorityScheduler` | When certain pages are more important than others |
| Distributed Crawling | `RedisScheduler` | Large-scale crawling across multiple machines |
| Combined Priority & Distributed | `RedisPriorityScheduler` | Large-scale crawling with priority handling |
| JavaScript Rendering | `SeleniumDownloader` | Crawling modern websites with dynamic content |
| Advanced Link Extraction | `LinksSelector` | Complex URL parsing and filtering |

These advanced features make WebMagic a powerful tool for building sophisticated web crawling applications that can handle a wide range of scenarios from simple scraping tasks to large-scale distributed crawling operations.

---

# Page: Distributed Crawling

# Distributed Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/Scheduler.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html](webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/package.html)
- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/LinksSelector.java)
- [webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java](webmagic-core/src/test/java/us/codecraft/webmagic/selector/LinksSelectorTest.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java)
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java](webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java](webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisPrioritySchedulerTest.java)

</details>



This document explains how to implement distributed crawling with WebMagic using Redis-based schedulers. Distributed crawling allows multiple crawler instances to work together, distributing the crawling workload across multiple machines while avoiding duplicate URL processing. For information about local scheduling options, see [Scheduler System](#2.4).

## 1. Overview of Distributed Crawling

WebMagic supports distributed crawling by using Redis as a centralized storage for managing URL queues and duplicate URL detection. This allows multiple crawler instances to share the crawling task, significantly improving throughput and efficiency.

```mermaid
flowchart TD
    subgraph "Crawler Instance 1"
        Spider1["Spider"] --> Downloader1["Downloader"]
        Spider1 --> PageProcessor1["PageProcessor"]
        Spider1 --> RedisScheduler1["RedisScheduler"]
        Spider1 --> Pipeline1["Pipeline"]
    end

    subgraph "Crawler Instance 2"
        Spider2["Spider"] --> Downloader2["Downloader"]
        Spider2 --> PageProcessor2["PageProcessor"]
        Spider2 --> RedisScheduler2["RedisScheduler"]
        Spider2 --> Pipeline2["Pipeline"]
    end

    subgraph "Crawler Instance N"
        SpiderN["Spider"] --> DownloaderN["Downloader"]
        SpiderN --> PageProcessorN["PageProcessor"]
        SpiderN --> RedisSchedulerN["RedisScheduler"]
        SpiderN --> PipelineN["Pipeline"]
    end

    subgraph "Redis Server"
        Queue["URL Queue (Lists)"]
        VisitedURLs["Visited URLs (Sets)"]
        RequestDetails["Request Details (Hashes)"]
    end

    RedisScheduler1 <--> Queue
    RedisScheduler1 <--> VisitedURLs
    RedisScheduler1 <--> RequestDetails
    
    RedisScheduler2 <--> Queue
    RedisScheduler2 <--> VisitedURLs
    RedisScheduler2 <--> RequestDetails
    
    RedisSchedulerN <--> Queue
    RedisSchedulerN <--> VisitedURLs
    RedisSchedulerN <--> RequestDetails
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java]()

## 2. Redis-based Schedulers

WebMagic provides two Redis-based schedulers for distributed crawling:

### 2.1 RedisScheduler

The basic Redis-based scheduler that enables distributed crawling. It stores URLs in Redis lists and uses Redis sets for duplicate URL detection.

```java
// Basic usage example
Spider.create(pageProcessor)
      .setScheduler(new RedisScheduler("redis_server_host"))
      .addUrl("https://example.com")
      .run();
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:21-143]()

### 2.2 RedisPriorityScheduler

An extension of `RedisScheduler` that additionally supports URL priorities in a distributed environment.

```java
// Usage with priority
Spider.create(pageProcessor)
      .setScheduler(new RedisPriorityScheduler("redis_server_host"))
      .addUrl("https://example.com") // default priority = 0
      .run();

// Request with custom priority
Request request = new Request("https://example.com/important");
request.setPriority(100); // Higher priority
spider.addRequest(request);
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java:20-121]()

## 3. Redis Data Structures

Redis-based schedulers in WebMagic use different Redis data structures to manage crawling state:

```mermaid
flowchart LR
    subgraph "RedisScheduler Data Structures"
        direction TB
        subgraph "Queue Management"
            QueueList["queue_UUID: List
            - Stores URLs to fetch"]
        end
        
        subgraph "Duplicate Detection"
            SetKey["set_UUID: Set
            - Stores visited URLs"]
        end
        
        subgraph "Request Details"
            ItemKey["item_UUID: Hash
            - field: SHA1(URL)
            - value: JSON(Request)"]
        end
    end
    
    subgraph "RedisPriorityScheduler Additional Structures"
        direction TB
        ZsetPlus["zset_UUID_plus: Sorted Set
        - Stores URLs with positive priority"]
        
        QueueZero["queue_UUID_zore: List
        - Stores URLs with zero priority"]
        
        ZsetMinus["zset_UUID_minus: Sorted Set
        - Stores URLs with negative priority"]
    end
    
    Push["push(Request)"] --> QueueList
    Push --> SetKey
    Push --> ItemKey
    
    Poll["poll()"] --> QueueList
    Poll --> ItemKey
```

Sources: 
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:25-30]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java:22-30]()

### 3.1 RedisScheduler Data Structures

| Redis Key Pattern | Data Type | Purpose |
|-------------------|-----------|---------|
| `queue_<UUID>` | List | Stores URLs to be processed |
| `set_<UUID>` | Set | Stores visited URLs for duplicate detection |
| `item_<UUID>` | Hash | Stores additional request information (headers, cookies, etc.) |

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:25-30]()

### 3.2 RedisPriorityScheduler Additional Data Structures

| Redis Key Pattern | Data Type | Purpose |
|-------------------|-----------|---------|
| `zset_<UUID>_plus` | Sorted Set | Stores URLs with positive priority |
| `queue_<UUID>_zore` | List | Stores URLs with zero priority |
| `zset_<UUID>_minus` | Sorted Set | Stores URLs with negative priority |

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java:22-30]()

## 4. Implementation Details

### 4.1 URL Processing Flow

```mermaid
sequenceDiagram
    participant Spider as "Spider"
    participant RedisScheduler as "RedisScheduler"
    participant Redis as "Redis Server"
    
    Spider->>RedisScheduler: push(Request, Task)
    RedisScheduler->>Redis: SADD set_UUID URL
    Note right of Redis: Check for duplicates
    
    alt Is new URL (not duplicate)
        RedisScheduler->>Redis: RPUSH queue_UUID URL
        
        alt Has additional info
            RedisScheduler->>Redis: HSET item_UUID SHA1(URL) JSON(Request)
        end
    end
    
    Spider->>RedisScheduler: poll(Task)
    RedisScheduler->>Redis: LPOP queue_UUID
    Redis-->>RedisScheduler: URL
    
    alt Has additional info
        RedisScheduler->>Redis: HGET item_UUID SHA1(URL)
        Redis-->>RedisScheduler: JSON(Request)
        RedisScheduler-->>Spider: Complete Request object
    else No additional info
        RedisScheduler-->>Spider: New Request(URL)
    end
```

Sources: 
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:40-114]()

### 4.2 Duplicate URL Detection

The `RedisScheduler` implements duplicate checking using Redis Sets:

```java
public boolean isDuplicate(Request request, Task task) {
    try (Jedis jedis = pool.getResource()) {
        return jedis.sadd(getSetKey(task), request.getUrl()) == 0;
    }
}
```

The Redis `SADD` command returns 0 if the element already exists in the set, indicating that the URL is a duplicate.

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:47-53]()

### 4.3 Request Metadata Handling

WebMagic preserves additional request information (headers, cookies, extras, etc.) by serializing the entire `Request` object to JSON and storing it in a Redis hash:

```java
private boolean checkForAdditionalInfo(Request request) {
    if (request == null) {
        return false;
    }

    if (!request.getHeaders().isEmpty() || !request.getCookies().isEmpty()) {
        return true;
    }

    if (StringUtils.isNotBlank(request.getCharset()) || StringUtils.isNotBlank(request.getMethod())) {
        return true;
    }

    if (request.isBinaryContent() || request.getRequestBody() != null) {
        return true;
    }

    if (!request.getExtras().isEmpty()) {
        return true;
    }
    if (request.getPriority() != 0L) {
        return true;
    }

    return false;
}
```

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:70-95]()

## 5. Setup and Configuration

### 5.1 Basic Setup

To implement distributed crawling with WebMagic:

1. Install and configure a Redis server
2. Configure each crawler instance to use RedisScheduler with the same Redis host

```java
// Basic distributed crawler setup
Spider.create(new YourPageProcessor())
      .addUrl("https://example.com")
      .setScheduler(new RedisScheduler("redis_host"))
      .thread(10)
      .run();
```

### 5.2 Advanced Configuration

For more control, you can configure the Redis connection using a JedisPool:

```java
// Custom Redis connection pool
JedisPoolConfig config = new JedisPoolConfig();
config.setMaxTotal(100);
config.setMaxIdle(20);
JedisPool pool = new JedisPool(config, "redis_host", 6379, 2000, "password");

Spider.create(new YourPageProcessor())
      .addUrl("https://example.com")
      .setScheduler(new RedisScheduler(pool))
      .thread(10)
      .run();
```

### 5.3 Priority-based Distributed Crawling

To implement distributed crawling with priority support:

```java
// Priority-based distributed crawler setup
Spider.create(new YourPageProcessor())
      .addUrl("https://example.com")
      .setScheduler(new RedisPriorityScheduler("redis_host"))
      .thread(10)
      .run();

// Adding prioritized requests
Request highPriority = new Request("https://example.com/important");
highPriority.setPriority(100);
spider.addRequest(highPriority);

Request lowPriority = new Request("https://example.com/less-important");
lowPriority.setPriority(-10);
spider.addRequest(lowPriority);
```

Sources: 
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:31-38]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java:32-38]()

## 6. Comparison with Local Schedulers

WebMagic provides several schedulers with different capabilities:

| Scheduler | Distribution | Persistence | Priority Support | Description |
|-----------|--------------|------------|-----------------|-------------|
| `QueueScheduler` | ❌ | ❌ | ❌ | Simple in-memory queue |
| `PriorityScheduler` | ❌ | ❌ | ✅ | In-memory priority queue |
| `FileCacheQueueScheduler` | ❌ | ✅ | ❌ | File-based persistence for crawler restart |
| `RedisScheduler` | ✅ | ✅ | ❌ | Redis-based distributed scheduler |
| `RedisPriorityScheduler` | ✅ | ✅ | ✅ | Redis-based with priority support |

Sources:
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/QueueScheduler.java:21-65]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/scheduler/PriorityScheduler.java:18-71]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/FileCacheQueueScheduler.java:19-179]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java:21-143]()
- [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisPriorityScheduler.java:20-121]()

## 7. Benefits and Considerations

### 7.1 Benefits of Distributed Crawling

- **Scalability**: Easily scale crawling capacity by adding more instances
- **Performance**: Increased throughput with multiple machines working in parallel
- **Resilience**: If one crawler instance fails, others continue working
- **Resource Distribution**: Distribute network and CPU load across multiple machines

### 7.2 Considerations

- **Redis Dependency**: Requires a Redis server, introducing an additional infrastructure dependency
- **Network Overhead**: Communication with Redis adds some latency compared to local schedulers
- **Monitoring**: More complex system to monitor and debug
- **Resource Usage**: Redis memory usage increases with the number of URLs processed

Sources: [webmagic-extension/src/main/java/us/codecraft/webmagic/scheduler/RedisScheduler.java]()

---

# Page: XPath 2.0 Support

# XPath 2.0 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/src/main/java/us/codecraft/webmagic/selector/BaseElementSelector.java](webmagic-core/src/main/java/us/codecraft/webmagic/selector/BaseElementSelector.java)
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java](webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java)
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/JaxpSelectorUtils.java](webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/JaxpSelectorUtils.java)
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/NodeSelector.java](webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/NodeSelector.java)
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java](webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java)
- [webmagic-saxon/src/test/java/us/codecraft/webmagic/selector/XpathSelectorTest.java](webmagic-saxon/src/test/java/us/codecraft/webmagic/selector/XpathSelectorTest.java)

</details>



## Introduction

WebMagic's XPath 2.0 Support is implemented through the `webmagic-saxon` module, which integrates Saxon HE (Home Edition) to provide advanced XPath 2.0 functionality for web scraping tasks. This enhancement allows developers to use powerful features not available in standard XPath 1.0, such as advanced string manipulation, regular expressions, and more complex conditional expressions.

This document describes how to use XPath 2.0 in WebMagic, its implementation details, and typical use cases. For basic XPath selector usage, see [XPath Selectors](#2.3.1).

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:29-35]()

## Architecture Overview

The XPath 2.0 implementation is built around the `Xpath2Selector` class, which interfaces with the Saxon library to provide XPath 2.0 processing capabilities. This selector works alongside WebMagic's existing selector system but offers enhanced functionality.

### Class Structure Diagram

```mermaid
classDiagram
    Selector <|-- Xpath2Selector : implements
    NodeSelector <|-- Xpath2Selector : implements
    Xpath2Selector --> XPathEvaluator : uses
    XPathEvaluator --> XPathExpression : creates
    Xpath2Selector --> HtmlCleaner : uses for parsing
    HtmlCleaner --> DomSerializer : converts to DOM
    DomSerializer --> Document : produces
    Xpath2Selector --> XPath2NamespaceContext : uses for namespaces
    
    class Selector {
        <<interface>>
        +select(String) String
        +selectList(String) List~String~
    }
    
    class NodeSelector {
        <<interface>>
        +select(Node) String
        +selectList(Node) List~String~
    }
    
    class Xpath2Selector {
        -String xpathStr
        -XPathExpression xPathExpression
        +select(String) String
        +selectList(String) List~String~
        +select(Node) String
        +selectList(Node) List~String~
        +selectNode(String) Node
        +selectNodes(String) List~Node~
    }
    
    class XPath2NamespaceContext {
        <<enum>>
        -Map prefix2NamespaceMap
        -Map namespace2PrefixMap
        +getNamespaceURI(String) String
        +getPrefix(String) String
        +getPrefixes(String) Iterator
    }
```

Sources: 
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:35-37]()
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/NodeSelector.java:13-32]()

### Processing Pipeline

The following diagram shows how HTML content is processed through the Xpath2Selector system:

```mermaid
flowchart TD
    A["HTML String"] --> B["Pre-process HTML (BaseSelectorUtils)"]
    B --> C["Create HtmlCleaner"]
    C --> D["Clean HTML"]
    D --> E["Convert to DOM Document"]
    E --> F["Apply XPath2 Expression"]
    F --> G1["Extract String"]
    F --> G2["Extract Node"]
    F --> G3["Extract NodeList"]
    G1 --> H1["Return String"]
    G2 --> H2["Return Node"]
    G3 --> H3["Return List of Strings"]
    G3 --> H4["Return List of Nodes"]
```

Sources:
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:189-195]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java:8-21]()
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/JaxpSelectorUtils.java:44-59]()

## Implementation Details

### Key Components

1. **Xpath2Selector**: The main class that implements the `Selector` and `NodeSelector` interfaces, providing XPath 2.0 functionality.

2. **Saxon XPathEvaluator**: Supplied by the Saxon HE library, this component performs the actual XPath 2.0 evaluation.

3. **HtmlCleaner and DomSerializer**: Used to parse potentially malformed HTML into a well-formed DOM document that can be processed by the XPath engine.

4. **XPath2NamespaceContext**: An enum implementing the NamespaceContext interface, which provides namespace support for XPath 2.0 expressions.

### HTML Parsing Process

The `Xpath2Selector` uses the following steps to parse HTML:

1. Pre-process the HTML using `BaseSelectorUtils.preParse()` to handle edge cases like standalone `<tr>` or `<td>` tags
2. Create an instance of HtmlCleaner
3. Clean the HTML into a TagNode structure
4. Convert the TagNode to a W3C DOM Document using DomSerializer

Sources: 
- [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:189-195]()
- [webmagic-core/src/main/java/us/codecraft/webmagic/utils/BaseSelectorUtils.java:8-21]()

### XPath Expression Compilation

XPath expressions are compiled once during selector initialization and reused for all subsequent evaluations, improving performance:

```
XPathEvaluator xPathEvaluator = new XPathEvaluator();
xPathEvaluator.setNamespaceContext(XPath2NamespaceContext.INSTANCE);
xPathExpression = xPathEvaluator.compile(xpathStr);
```

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:100-104]()

### Namespace Support

The `Xpath2Selector` comes with built-in namespace support through the `XPath2NamespaceContext` enum. This provides predefined namespaces for common XPath functions:

| Prefix | Namespace URI |
|--------|---------------|
| fn     | Standard XPath functions namespace |
| xslt   | XSLT namespace |
| xhtml  | XHTML namespace |

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:56-98]()

## Usage

### Basic Selection

```java
// Create an XPath 2.0 selector
Selector selector = new Xpath2Selector("//div[@class='content']/upper-case(text())");

// Apply it to HTML
String content = selector.select(html);

// Get multiple results
List<String> contents = selector.selectList(html);
```

### Node-Based Selection

Unlike standard selectors, `Xpath2Selector` can also work directly with DOM Node objects:

```java
// Parse HTML to a DOM Document
Document doc = Xpath2Selector.parse(html);

// Select a specific node
Node headingNode = new Xpath2Selector("//h1").selectNode(doc);

// Extract content from that node
String heading = new Xpath2Selector("text()").select(headingNode);
```

### Integration with Page Processor

```java
public class MyPageProcessor implements PageProcessor {
    @Override
    public void process(Page page) {
        // Use XPath 2.0 in a page processor
        page.putField("title", page.getHtml().selectDocument(
            new Xpath2Selector("//h1[matches(text(), '.*Chapter\\s+\\d+.*')]/text()")
        ));
    }
}
```

## XPath 2.0 Features

XPath 2.0 provides several powerful features beyond what's available in XPath 1.0:

### String Functions

- `upper-case()`, `lower-case()`
- `contains-token()` - Tests if a string contains a specific token
- `normalize-unicode()` - Unicode normalization

### Regular Expression Support

- `matches()` - Tests if a string matches a pattern
- `replace()` - Replaces text matching a pattern
- `tokenize()` - Splits text based on a pattern

### Sequence Manipulation

- `for` expressions - Iterate over sequences
- Sequence operators (`union`, `intersect`, `except`)
- Conditionals (`if`, `then`, `else`)
- Quantified expressions (`some`, `every`)

### Type System

XPath 2.0 has a more sophisticated type system, with support for:

- Atomic types (string, integer, decimal, boolean)
- Date and time types
- Duration

## Comparison with Other Selectors

WebMagic offers several selector types, each with different capabilities:

| Selector Type | Library | XPath Version | DOM-Based | Regex Support | Advanced Functions |
|---------------|---------|--------------|-----------|---------------|-------------------|
| XpathSelector | Jsoup/Xsoup | 1.0 | Yes | No | Limited |
| Xpath2Selector | Saxon HE | 2.0 | Yes | Yes | Extensive |
| CssSelector | Jsoup | N/A | Yes | No | No |
| RegexSelector | Java Regex | N/A | No | Yes | Limited |

## Best Practices

### When to Use XPath 2.0

- When complex string manipulation is needed in the extraction logic
- When regular expressions would simplify your selectors
- When working with dates or numerical data that needs formatting
- When your extraction logic requires advanced conditionals

### Performance Considerations

- XPath 2.0 processing is generally more resource-intensive than XPath 1.0
- For simple extractions, consider using standard XPath or CSS selectors
- Use XPath 2.0 when its advanced features provide significant benefits

### Error Handling

The `Xpath2Selector` implements robust error handling, logging exceptions and returning null instead of throwing exceptions. Always check for null results when using these selectors:

```java
String result = selector.select(html);
if (result != null) {
    // Process result
} else {
    // Handle extraction failure
}
```

Sources: [webmagic-saxon/src/main/java/us/codecraft/webmagic/selector/Xpath2Selector.java:107-115]()

## Conclusion

XPath 2.0 support significantly enhances WebMagic's content extraction capabilities. By leveraging the power of Saxon HE, WebMagic provides advanced string manipulation, regular expression support, and complex conditional logic directly in selectors. While it comes with some performance overhead compared to simpler selectors, XPath 2.0 can greatly simplify extraction logic for complex websites.

For most basic scraping tasks, the standard XPath selectors may be sufficient. However, when dealing with complex data extraction requirements, XPath 2.0 offers powerful tools that can make your code more concise and capable.

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webmagic-core/module_webmagic-core.xml](webmagic-core/module_webmagic-core.xml)
- [webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisSchedulerTest.java](webmagic-extension/src/test/java/us/codecraft/webmagic/scheduler/RedisSchedulerTest.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/main/QuickStarter.java](webmagic-samples/src/main/java/us/codecraft/webmagic/main/QuickStarter.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java)
- [webmagic-samples/src/main/java/us/codecraft/webmagic/samples/formatter/StringTemplateFormatter.java](webmagic-samples/src/main/java/us/codecraft/webmagic/samples/formatter/StringTemplateFormatter.java)

</details>



This page provides detailed examples of WebMagic implementations through real-world sample applications. These examples demonstrate various features of the WebMagic framework and serve as practical references for implementing your own web crawlers. For information about the core architecture and components, see [Core Architecture](#1.2).

## Overview of Sample Applications

WebMagic provides a collection of sample applications that showcase different scraping scenarios and techniques. These samples illustrate how to use WebMagic's annotation-based extraction, multi-page crawling, distributed scheduling, and various pipeline implementations.

```mermaid
graph TD
    subgraph "WebMagic Sample Applications"
        OschinaBlog["OschinaBlog
        (Blog Extraction)"]
        News163["News163
        (Multi-page Articles)"]
        GithubRepo["GithubRepo
        (Repository Info)"]
        IteyeBlog["IteyeBlog
        (Simple Blog)"]
        OschinaAnswer["OschinaAnswer
        (Forum Answers)"]
    end
    
    subgraph "Core Components Used"
        OOSpider["OOSpider"]
        PageModelPipeline["PageModelPipeline"]
        MultiPageModel["MultiPageModel"]
        JsonFilePipeline["JsonFilePageModelPipeline"]
        ConsolePipeline["ConsolePipeline"]
        RedisScheduler["RedisScheduler"]
        FileCacheScheduler["FileCacheQueueScheduler"]
    end
    
    OschinaBlog --> OOSpider
    OschinaBlog --> PageModelPipeline
    
    News163 --> OOSpider
    News163 --> MultiPageModel
    News163 --> RedisScheduler
    News163 --> ConsolePipeline
    
    GithubRepo --> OOSpider
    GithubRepo --> JsonFilePipeline
    GithubRepo --> FileCacheScheduler
    
    IteyeBlog --> OOSpider
    OschinaAnswer --> OOSpider
    
    QuickStarter["QuickStarter
    (Demo Runner)"] --> OschinaBlog
    QuickStarter --> IteyeBlog
    QuickStarter --> News163
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/main/QuickStarter.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java]()

## Sample Application Structure

The sample applications demonstrate WebMagic's annotation-based model for defining extraction rules. This model-driven approach allows developers to define target URLs and extraction rules using annotations.

```mermaid
classDiagram
    class PageModel {
        <<interface>>
    }
    
    class Blog {
        <<interface>>
        +getTitle() String
        +getContent() String
    }
    
    class MultiPageModel {
        <<interface>>
        +getPageKey() String
        +getOtherPages() Collection~String~
        +getPage() String
        +combine(MultiPageModel) MultiPageModel
    }
    
    class HasKey {
        <<interface>>
        +key() String
    }
    
    class AfterExtractor {
        <<interface>>
        +afterProcess(Page)
    }
    
    class OschinaBlog {
        -String title
        -String content
        -List~String~ tags
    }
    
    class News163 {
        -String pageKey
        -String page
        -List~String~ otherPage
        -String title
        -String content
    }
    
    class GithubRepo {
        -String name
        -String author
        -String readme
        -List~String~ language
        -String star
        -String fork
        -String url
    }
    
    class IteyeBlog {
        -String title
        -String content
    }
    
    class OschinaAnswer {
        -String user
        -String content
    }
    
    PageModel <|.. OschinaBlog
    PageModel <|.. News163
    PageModel <|.. GithubRepo
    PageModel <|.. IteyeBlog
    PageModel <|.. OschinaAnswer
    
    Blog <|.. IteyeBlog
    MultiPageModel <|.. News163
    HasKey <|.. GithubRepo
    AfterExtractor <|.. OschinaAnswer
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java]()

## Blog Extraction Examples

### OschinaBlog Sample

The OschinaBlog sample demonstrates how to extract blog posts from OSChina's blog platform using annotation-based extraction.

```java
@TargetUrl("http://my.oschina.net/flashsword/blog/\\d+")
public class OschinaBlog {
    @ExtractBy("//title")
    private String title;
    
    @ExtractBy(value = "div.BlogContent", type = ExtractBy.Type.Css)
    private String content;
    
    @ExtractBy(value = "//div[@class='BlogTags']/a/text()", multi = true)
    private List<String> tags;
    
    // Getters...
}
```

Key features demonstrated:
- `@TargetUrl` annotation defines the URL pattern to match
- `@ExtractBy` annotations define extraction rules:
  - XPath extraction for title and tags
  - CSS selector extraction for content
  - Multi-value extraction for tags list

The sample includes a main method that configures and runs the spider:

```java
OOSpider.create(Site.me()
    .setUserAgent("Mozilla/5.0...")
    .setSleepTime(0)
    .setRetryTimes(3),
    new PageModelPipeline() {
        @Override
        public void process(Object o, Task task) {
            // Process extracted data
        }
    }, OschinaBlog.class)
    .thread(10)
    .addUrl("http://my.oschina.net/flashsword/blog")
    .run();
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java]()

### IteyeBlog Sample

The IteyeBlog sample provides a simpler implementation that extracts blog posts from Iteye.com. It implements the `Blog` interface which defines a common structure for blog data.

```java
@TargetUrl("http://*.iteye.com/blog/*")
public class IteyeBlog implements Blog {
    @ExtractBy("//title")
    private String title;
    
    @ExtractBy(value = "div#blog_content", type = ExtractBy.Type.Css)
    private String content;
    
    // Getters that implement Blog interface
}
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/Blog.java]()

## Multi-Page Article Example

### News163 Sample

The News163 sample demonstrates how to handle multi-page articles by implementing the `MultiPageModel` interface. This allows WebMagic to combine content from multiple pages into a single result.

```java
@TargetUrl("http://news.163.com/\\d+/\\d+/\\d+/\\w+*.html")
public class News163 implements MultiPageModel {
    @ExtractByUrl("http://news\\.163\\.com/\\d+/\\d+/\\d+/([^_]*).*\\.html")
    private String pageKey;
    
    @ExtractByUrl(value = "http://news\\.163\\.com/\\d+/\\d+/\\d+/\\w+_(\\d+)\\.html", notNull = false)
    private String page;
    
    @ExtractBy(value = "//div[@class=\"ep-pages\"]//a/regex('http://news\\.163\\.com/\\d+/\\d+/\\d+/\\w+_(\\d+)\\.html',1)",
            multi = true, notNull = false)
    private List<String> otherPage;
    
    @ExtractBy("//h1[@id=\"h1title\"]/text()")
    private String title;
    
    @ExtractBy("//div[@id=\"epContentLeft\"]")
    private String content;
    
    // MultiPageModel implementation methods...
}
```

Key features demonstrated:
- URL-based extraction with `@ExtractByUrl`
- Regex-based extraction from URLs
- Multi-page handling via `MultiPageModel` interface
- Content combination logic in the `combine()` method
- Redis-based distributed scheduling

The main method shows how to configure the spider with Redis scheduler and pipelines:

```java
OOSpider.create(Site.me(), News163.class)
    .addUrl("http://news.163.com/13/0802/05/958I1E330001124J_2.html")
    .scheduler(new RedisScheduler("localhost"))
    .addPipeline(new MultiPagePipeline())
    .addPipeline(new ConsolePipeline())
    .run();
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java]()

## GitHub Repository Extraction Example

### GithubRepo Sample

The GithubRepo sample demonstrates how to extract repository information from GitHub. It implements the `HasKey` interface to provide a unique identifier for each repository.

```java
@TargetUrl("https://github.com/\\w+/\\w+")
@HelpUrl({"https://github.com/\\w+\\?tab=repositories", "https://github.com/\\w+", "https://github.com/explore/*"})
public class GithubRepo implements HasKey {
    @ExtractBy(value = "//h1[@class='entry-title public']/strong/a/text()", notNull = true)
    private String name;
    
    @ExtractByUrl("https://github\\.com/(\\w+)/.*")
    private String author;
    
    @ExtractBy("//div[@id='readme']")
    private String readme;
    
    @ExtractBy(value = "//div[@class='repository-lang-stats']//li//span[@class='lang']", multi = true)
    private List<String> language;
    
    @ExtractBy("//a[@class='social-count js-social-count']/text()")
    private String star;
    
    @ExtractBy("//a[@class='social-count js-social-count']/text()")
    private String fork;
    
    @ExtractByUrl
    private String url;
    
    // HasKey implementation and getters...
}
```

Key features demonstrated:
- `@HelpUrl` annotation for specifying URLs to follow for finding target pages
- `HasKey` interface implementation for unique identification
- Various XPath extraction patterns
- File-based queue cache for restart capability
- JSON file storage with `JsonFilePageModelPipeline`

The main method configures the spider with file caching and JSON output:

```java
OOSpider.create(Site.me().setSleepTime(0).setRetryTimes(3),
        new JsonFilePageModelPipeline(), GithubRepo.class)
        .addUrl("https://github.com/explore")
        .setScheduler(new FileCacheQueueScheduler("/data/webmagic/cache/"))
        .thread(15)
        .run();
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java]()

## Forum Answer Extraction Example

### OschinaAnswer Sample

The OschinaAnswer sample demonstrates how to extract answers from OSChina's Q&A forum. It implements the `AfterExtractor` interface for custom post-processing.

```java
@TargetUrl("http://www.oschina.net/question/\\d+_\\d+*")
@HelpUrl("http://www.oschina.net/question/*")
@ExtractBy(value = "//ul[@class='list']/li[@class='Answer']", multi = true)
public class OschinaAnswer implements AfterExtractor {
    @ExtractBy("//img/@title")
    private String user;
    
    @ExtractBy("//div[@class='detail']")
    private String content;
    
    // AfterExtractor implementation...
}
```

Key features demonstrated:
- Multiple-level extraction with `@ExtractBy` on class level
- `AfterExtractor` interface for post-processing
- Help URL navigation pattern

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java]()

## Quick Start Demo

The QuickStarter class provides a convenient way to try out the sample applications through a simple command-line interface.

```mermaid
sequenceDiagram
    participant User
    participant QuickStarter
    participant OOSpider
    participant Model
    participant Pipeline
    
    User->>QuickStarter: Run main()
    QuickStarter->>User: Display available samples
    User->>QuickStarter: Select sample (1-3)
    QuickStarter->>OOSpider: create(Site, Class)
    QuickStarter->>OOSpider: addUrl(startUrl)
    QuickStarter->>OOSpider: addPipeline(MultiPagePipeline)
    QuickStarter->>OOSpider: addPipeline(ConsolePipeline)
    QuickStarter->>OOSpider: runAsync()
    OOSpider->>Model: Extract data
    Model->>Pipeline: Process results
    QuickStarter->>User: Show results for 20 seconds
```

The QuickStarter provides these sample options:
1. OschinaBlog - Extracts blog posts from OSChina
2. IteyeBlog - Extracts blog posts from Iteye
3. News163 - Extracts multi-page news articles from 163.com

Usage is simple:
```java
public static void main(String[] args) {
    // Initialize sample options
    init();
    // Get user selection
    String key = readKey(null);
    // Run selected spider for 20 seconds
    OOSpider.create(Site.me(), clazzMap.get(key))
        .addUrl(urlMap.get(key))
        .addPipeline(new MultiPagePipeline())
        .addPipeline(new ConsolePipeline())
        .runAsync();
    // Wait 20 seconds then exit
    Thread.sleep(20000);
}
```

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/main/QuickStarter.java]()

## Sample Application Configurations

The sample applications demonstrate various configuration options for WebMagic spiders. Below is a comparison of the configurations used in each sample:

| Sample | Site Configuration | Scheduler | Pipelines | Thread Count |
|--------|-------------------|-----------|-----------|--------------|
| OschinaBlog | User-Agent, SleepTime (0), RetryTimes (3) | Default (QueueScheduler) | Custom PageModelPipeline | 10 |
| News163 | Default | RedisScheduler | MultiPagePipeline, ConsolePipeline | Default (1) |
| GithubRepo | SleepTime (0), RetryTimes (3) | FileCacheQueueScheduler | JsonFilePageModelPipeline | 15 |
| IteyeBlog | Default | Default (QueueScheduler) | None (Default) | Default (1) |
| OschinaAnswer | Default | Default (QueueScheduler) | None (Default) | Default (1) |

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java]()

## Extraction Annotation Summary

WebMagic's annotation-based extraction is demonstrated throughout the sample applications. Here's a summary of the annotations used:

| Annotation | Purpose | Examples in Samples |
|------------|---------|---------------------|
| `@TargetUrl` | Defines URL pattern for pages to extract | All samples use this to define target patterns |
| `@HelpUrl` | Defines URL patterns to follow but not extract | GithubRepo, OschinaAnswer |
| `@ExtractBy` | Defines extraction rules for fields | All samples use this for content extraction |
| `@ExtractByUrl` | Extracts data from the URL itself | News163, GithubRepo |
| `@Formatter` | Formats extracted data | Not used in samples but available |

Extraction rule types demonstrated:
- XPath expressions (default)
- CSS selectors (OschinaBlog, IteyeBlog)
- Regular expressions (News163)
- Multi-value extraction (OschinaBlog, News163, GithubRepo)

Sources: [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/News163.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/GithubRepo.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/IteyeBlog.java](), [webmagic-samples/src/main/java/us/codecraft/webmagic/model/samples/OschinaAnswer.java]()