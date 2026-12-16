<!-- source: DeepWiki mcp.deepwiki.com · repo code4craft/webmagic · page 3 Extension Features · fetched 2026-11-17 -->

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

