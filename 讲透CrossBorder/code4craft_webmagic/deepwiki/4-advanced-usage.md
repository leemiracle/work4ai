<!-- source: DeepWiki mcp.deepwiki.com · repo code4craft/webmagic · page 4 Advanced Usage · fetched 2026-11-17 -->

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

