<!-- source: DeepWiki mcp.deepwiki.com · repo code4craft/webmagic · extra page Proxy Support · fetched 2026-11-17 -->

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

