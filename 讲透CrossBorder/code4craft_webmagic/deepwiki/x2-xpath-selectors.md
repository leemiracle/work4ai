<!-- source: DeepWiki mcp.deepwiki.com · repo code4craft/webmagic · extra page XPath Selectors · fetched 2026-11-17 -->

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

