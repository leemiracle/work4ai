<!-- source: DeepWiki mcp.deepwiki.com · repo code4craft/webmagic · page 2 Core Components · fetched 2026-11-17 -->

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

