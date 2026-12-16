<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · extra page HTTP Client and Server · fetched 2026-11-17 -->

# HTTP Client and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/data/static_file_handler/foo/bar.txt](spec/std/data/static_file_handler/foo/bar.txt)
- [spec/std/data/static_file_handler/test.txt.gz](spec/std/data/static_file_handler/test.txt.gz)
- [spec/std/http/client/client_spec.cr](spec/std/http/client/client_spec.cr)
- [spec/std/http/client/response_spec.cr](spec/std/http/client/response_spec.cr)
- [spec/std/http/cookie_spec.cr](spec/std/http/cookie_spec.cr)
- [spec/std/http/cookies_spec.cr](spec/std/http/cookies_spec.cr)
- [spec/std/http/formdata/builder_spec.cr](spec/std/http/formdata/builder_spec.cr)
- [spec/std/http/formdata/parser_spec.cr](spec/std/http/formdata/parser_spec.cr)
- [spec/std/http/formdata_spec.cr](spec/std/http/formdata_spec.cr)
- [spec/std/http/headers_spec.cr](spec/std/http/headers_spec.cr)
- [spec/std/http/http_spec.cr](spec/std/http/http_spec.cr)
- [spec/std/http/params_spec.cr](spec/std/http/params_spec.cr)
- [spec/std/http/request_spec.cr](spec/std/http/request_spec.cr)
- [spec/std/http/server/handlers/compress_handler_spec.cr](spec/std/http/server/handlers/compress_handler_spec.cr)
- [spec/std/http/server/handlers/error_handler_spec.cr](spec/std/http/server/handlers/error_handler_spec.cr)
- [spec/std/http/server/handlers/handler_spec.cr](spec/std/http/server/handlers/handler_spec.cr)
- [spec/std/http/server/handlers/log_handler_spec.cr](spec/std/http/server/handlers/log_handler_spec.cr)
- [spec/std/http/server/handlers/static_file_handler_spec.cr](spec/std/http/server/handlers/static_file_handler_spec.cr)
- [spec/std/http/server/handlers/websocket_handler_spec.cr](spec/std/http/server/handlers/websocket_handler_spec.cr)
- [spec/std/http/server/request_processor_spec.cr](spec/std/http/server/request_processor_spec.cr)
- [spec/std/http/server/response_spec.cr](spec/std/http/server/response_spec.cr)
- [spec/std/http/server/server_spec.cr](spec/std/http/server/server_spec.cr)
- [spec/std/http/web_socket_spec.cr](spec/std/http/web_socket_spec.cr)
- [spec/std/mime/multipart/builder_spec.cr](spec/std/mime/multipart/builder_spec.cr)
- [spec/std/mime/multipart/parser_spec.cr](spec/std/mime/multipart/parser_spec.cr)
- [spec/std/mime/multipart_spec.cr](spec/std/mime/multipart_spec.cr)
- [spec/std/mime_spec.cr](spec/std/mime_spec.cr)
- [spec/std/uri/params_spec.cr](spec/std/uri/params_spec.cr)
- [spec/std/uri_spec.cr](spec/std/uri_spec.cr)
- [src/compiler/crystal/tools/dependencies.cr](src/compiler/crystal/tools/dependencies.cr)
- [src/http/client.cr](src/http/client.cr)
- [src/http/client/response.cr](src/http/client/response.cr)
- [src/http/common.cr](src/http/common.cr)
- [src/http/cookie.cr](src/http/cookie.cr)
- [src/http/formdata.cr](src/http/formdata.cr)
- [src/http/formdata/builder.cr](src/http/formdata/builder.cr)
- [src/http/formdata/parser.cr](src/http/formdata/parser.cr)
- [src/http/formdata/part.cr](src/http/formdata/part.cr)
- [src/http/headers.cr](src/http/headers.cr)
- [src/http/params.cr](src/http/params.cr)
- [src/http/request.cr](src/http/request.cr)
- [src/http/server.cr](src/http/server.cr)
- [src/http/server/context.cr](src/http/server/context.cr)
- [src/http/server/handler.cr](src/http/server/handler.cr)
- [src/http/server/handlers/compress_handler.cr](src/http/server/handlers/compress_handler.cr)
- [src/http/server/handlers/error_handler.cr](src/http/server/handlers/error_handler.cr)
- [src/http/server/handlers/log_handler.cr](src/http/server/handlers/log_handler.cr)
- [src/http/server/handlers/static_file_handler.cr](src/http/server/handlers/static_file_handler.cr)
- [src/http/server/handlers/static_file_handler.html](src/http/server/handlers/static_file_handler.html)
- [src/http/server/handlers/websocket_handler.cr](src/http/server/handlers/websocket_handler.cr)
- [src/http/server/request_processor.cr](src/http/server/request_processor.cr)
- [src/http/server/response.cr](src/http/server/response.cr)
- [src/http/web_socket.cr](src/http/web_socket.cr)
- [src/http/web_socket/protocol.cr](src/http/web_socket/protocol.cr)
- [src/mime.cr](src/mime.cr)
- [src/mime/media_type.cr](src/mime/media_type.cr)
- [src/mime/multipart.cr](src/mime/multipart.cr)
- [src/mime/multipart/builder.cr](src/mime/multipart/builder.cr)
- [src/mime/multipart/parser.cr](src/mime/multipart/parser.cr)
- [src/mime/multipart/state.cr](src/mime/multipart/state.cr)
- [src/uri.cr](src/uri.cr)
- [src/uri/encoding.cr](src/uri/encoding.cr)
- [src/uri/params.cr](src/uri/params.cr)
- [src/uri/uri_parser.cr](src/uri/uri_parser.cr)

</details>



This page details Crystal's `HTTP::Client` and `HTTP::Server` classes, which provide functionalities for making HTTP requests and building HTTP servers, respectively. It covers the core components, request processing, various built-in handlers, and how to manage cookies, headers, and parameters.

## HTTP::Client

The `HTTP::Client` class [src/http/client.cr:7-76]() allows you to make HTTP requests to a server. It supports various HTTP methods, handles parameters, and can manage connections for reuse.

### Basic Usage

You can use `HTTP::Client` for one-shot requests or create an instance for reusing connections.

**One-shot usage:**
When used without a block, `HTTP::Client.get` [src/http/client.cr:15-20]() returns an `HTTP::Client::Response` object, and the response body is available as a `String` via `response.body`.

```crystal
require "http/client"

response = HTTP::Client.get "http://www.example.com"
response.status_code      # => 200
response.body.lines.first # => "<!doctype html>"
```

**Streaming with a block:**
When a block is provided, the response body is available as an `IO` via `response.body_io`, allowing for streaming processing.

```crystal
require "http/client"

HTTP::Client.get("http://www.example.com") do |response|
  response.status_code  # => 200
  response.body_io.gets # => "<!doctype html>"
end
```
[src/http/client.cr:37-46]()

**Reusing a connection:**
For multiple requests to the same host, you can create an `HTTP::Client` instance to reuse the underlying connection.
```crystal
require "http/client"

client = HTTP::Client.new "www.example.com"
response = client.get "/"
response.status_code      # => 200
response.body.lines.first # => "<!doctype html>"
client.close
```
[src/http/client.cr:54-60]()

**Warning:** A single `HTTP::Client` instance is not safe for concurrent use by multiple fibers [src/http/client.cr:63-63]().

### Parameters

Parameters can be added to requests using `URI::Params.encode` [src/http/client.cr:24-33](), which converts a `Hash` or `NamedTuple` into a URL-encoded HTTP query string.

```crystal
require "http/client"

params = URI::Params.encode({"author" => "John Doe", "offset" => "20"}) # => "author=John+Doe&offset=20"
response = HTTP::Client.get URI.new("http", "www.example.com", query: params)
response.status_code # => 200
```

### Compression

`HTTP::Client` automatically handles compression. If `compress` is not set to `false` and no `Accept-Encoding` header is explicitly provided, the client adds `"Accept-Encoding": "gzip, deflate"` and decompresses the response body automatically [src/http/client.cr:66-69]().

### Encoding

If a response includes a `Content-Type` header with a charset, that charset is used for encoding the `IO` or `String` body. Invalid bytes are silently ignored [src/http/client.cr:71-75]().

### `HTTP::Client` Initialization

`HTTP::Client` can be initialized with a host string, host and port, or a `URI` object.
- `HTTP::Client.new(host : String, port = nil, tls : TLSContext = nil)` [src/http/client.cr:129-149]()
- `HTTP::Client.new(uri : URI, tls : TLSContext = nil)` [src/http/client.cr:200-204]()

The `tls` parameter determines whether TLS is used. If `true`, a new `OpenSSL::SSL::Context::Client` is created. If `false` or `nil`, TLS is not used. The default port is 80 for HTTP and 443 for HTTPS [src/http/client.cr:148-148]().

#### `HTTP::Client` Host Validation
When initializing `HTTP::Client` with a string, it validates that the string is solely a host and not a full URI.
The `check_host_only` method [src/http/client.cr:161-170]() parses the input string as a URI and raises an `ArgumentError` if it contains a scheme, port, query, user, password, or path segments.

```mermaid
graph TD
    ClientInit["HTTP::Client.new(string)"] --> CheckHost{"Is string a valid host only?"};
    CheckHost -- "Yes" --> InitClient["Initialize client with host"];
    CheckHost -- "No" --> RaiseErr["Raise ArgumentError"];
    RaiseErr -- "Example: http://www.example.com" --> ErrMsg["Raises The string passed to create an HTTP::Client must be just a host"];
    RaiseErr -- "Example: www.example.com:8080" --> ErrMsg;
    RaiseErr -- "Example: example.com/path" --> ErrMsg;
    RaiseErr -- "Example: example.com?query" --> ErrMsg;
```
**Diagram: `HTTP::Client` Host Validation**
Sources: [src/http/client.cr:161-174](), [spec/std/http/client/client_spec.cr:85-96]()

### `HTTP::Client::Response`

The `HTTP::Client::Response` class represents the response received from an HTTP server. It provides access to the status code, headers, and body of the response.

```crystal
class HTTP::Client::Response
  getter status_code : Int32
  getter status_message : String
  getter version : String
  getter headers : Headers
  getter body_io : IO
  getter body : String
  # ...
end
```

The `body_io` getter provides an `IO` object for streaming the response body, while `body` reads the entire body into a `String`.

Sources: [src/http/client.cr:7-76](), [src/http/client.cr:129-149](), [src/http/client.cr:200-204](), [src/http/client.cr:161-170](), [spec/std/http/client/client_spec.cr:85-96]()

---

## HTTP::Server

The `HTTP::Server` class [src/http/server.cr]() provides a way to create HTTP servers in Crystal. It handles incoming requests, processes them through a chain of handlers, and sends responses back to clients.

### Server Initialization and Binding

An `HTTP::Server` is initialized with a block that defines the request handling logic. It can bind to TCP or Unix sockets.

```crystal
server = HTTP::Server.new do |context|
  context.response.content_type = "text/plain"
  context.response.print "Hello, world!"
end
server.listen(8080)
```

The `bind_unused_port` method [spec/std/http/server/server_spec.cr:31-32]() finds an available port, while `bind_tcp` [spec/std/http/server/server_spec.cr:38-38]() binds to a specific TCP port. The `bind` method [spec/std/http/server/server_spec.cr:98-98]() can also accept a `URI` or string to specify the binding address.

### Request Processing Flow

When a request arrives, `HTTP::Server` uses an `HTTP::Server::RequestProcessor` to parse the request line and headers. The `parse_headers_and_body` method [src/http/common.cr:29-100]() in `HTTP` namespace is responsible for reading HTTP headers and determining the body type (e.g., chunked, fixed-length).

```mermaid
graph TD
    ClientReq["Client Request"] --> ServerListen["HTTP::Server.listen"];
    ServerListen --> ProcProcess["HTTP::Server::RequestProcessor.process"];
    ProcProcess --> ReadLine["Read Request Line"];
    ReadLine --> CommonParse["HTTP::Common.parse_headers_and_body"];
    CommonParse --> CheckEncoding{"Transfer-Encoding?"};
    CheckEncoding -- "chunked" --> ChunkedBody["ChunkedContent"];
    CheckEncoding -- "Content-Length" --> FixedBody["FixedLengthContent"];
    CheckEncoding -- "None, mandatory body" --> UnknownBody["UnknownLengthContent"];
    CommonParse --> CheckCompression{"Content-Encoding?"};
    CheckCompression -- "gzip/deflate" --> DecompressBody["Decompress Body"];
    CheckCompression -- "None" --> RawBody["Raw Body"];
    DecompressBody --> YieldBlock["Yield headers, body"];
    RawBody --> YieldBlock;
    YieldBlock --> ContextCreated["HTTP::Server::Context created"];
    ContextCreated --> HandlerChain["Handler Chain"];
    HandlerChain --> RespSent["Response sent to client"];
```
**Diagram: HTTP Request Processing Flow**
Sources: [src/http/server.cr](), [src/http/common.cr:29-100]()

### `HTTP::Request`

The `HTTP::Request` class [src/http/request.cr:17-17]() represents an incoming HTTP request. It encapsulates the method, resource, headers, body, and version.

```crystal
class HTTP::Request
  getter method : String
  @resource : String
  property headers : Headers
  getter body : IO?
  getter version : String
  @cookies : Cookies?
  @query_params : URI::Params?
  @form_params : HTTP::Params?
  @uri : URI?
  # ...
end
```
[src/http/request.cr:18-27]()

Key properties:
- `method`: The HTTP method (e.g., "GET", "POST") [src/http/request.cr:18-18]().
- `resource`: The request target URI [src/http/request.cr:19-19]().
- `headers`: An `HTTP::Headers` object containing request headers [src/http/request.cr:20-20]().
- `body`: An `IO` object representing the request body [src/http/request.cr:21-21]().
- `version`: The HTTP version (e.g., "HTTP/1.1") [src/http/request.cr:22-22]().
- `cookies`: A convenience wrapper for accessing request cookies [src/http/request.cr:88-90]().
- `query_params`: A convenience wrapper for accessing URL query parameters [src/http/request.cr:94-96]().
- `form_params`: A convenience wrapper for parsing `application/x-www-form-urlencoded` body parameters [src/http/request.cr:99-113]().

The `HTTP::Request.from_io` method [src/http/request.cr:170-191]() parses an `HTTP::Request` from an `IO` stream, handling the request line, headers, and body. It also sets `remote_address` and `local_address` if the `IO` responds to those methods [src/http/request.cr:178-184]().

### `HTTP::Server::Response`

The `HTTP::Server::Response` class is used by handlers to construct the response sent back to the client.

Key properties:
- `headers`: An `HTTP::Headers` object for response headers.
- `status`: The HTTP status code.
- `output`: The `IO` to which the response body is written.

Sources: [src/http/server.cr](), [spec/std/http/server/server_spec.cr:31-32](), [spec/std/http/server/server_spec.cr:38-38](), [spec/std/http/server/server_spec.cr:98-98](), [src/http/common.cr:29-100](), [src/http/request.cr:17-191]()

---

## HTTP Handlers

`HTTP::Server` uses a chain of `HTTP::Handler` objects to process requests. Each handler can perform specific tasks like logging, serving static files, or handling errors.

```mermaid
graph TD
    IncomingReq["Incoming Request"] --> ServerNode["HTTP::Server"];
    ServerNode --> Handler1["Handler 1 (e.g., LogHandler)"];
    Handler1 --> Handler2["Handler 2 (e.g., StaticFileHandler)"];
    Handler2 --> Handler3["Handler 3 (e.g., ErrorHandler)"];
    Handler3 --> AppLogic["Application Logic Handler"];
    AppLogic --> RespNode["Response"];
```
**Diagram: HTTP Handler Chain**
Sources: [src/http/server.cr]()

### `HTTP::StaticFileHandler`

The `HTTP::StaticFileHandler` [src/http/server/handlers/static_file_handler.cr:13-14]() serves static files and lists directories from a specified public directory. It supports precompressed content (e.g., `.gz` files) and handles caching.

**Initialization:**
```crystal
handler = HTTP::StaticFileHandler.new("./public", fallthrough: true, directory_listing: true)
```
[src/http/server/handlers/static_file_handler.cr:34-36]()

**Key features:**
- **Directory Listing:** Can list directory contents if `directory_listing` is `true` [src/http/server/handlers/static_file_handler.cr:34-34]().
- **Precompressed Content:** Serves `.gz` files if available and the client accepts `gzip` encoding, and the gzipped file is not older than the original [src/http/server/handlers/static_file_handler.cr:126-134]().
- **Caching:** Adds `Last-Modified` and `Cache-Control` headers and responds with `304 Not Modified` if the client's cache is fresh [src/http/server/handlers/static_file_handler.cr:110-116]().
- **Range Requests:** Supports `Range` headers for partial content delivery [src/http/server/handlers/static_file_handler.cr:163-186]().

The `call` method [src/http/server/handlers/static_file_handler.cr:44-69]() is the entry point for processing requests. It performs checks for request method, path validity, and then determines whether to serve a file, list a directory, or call the next handler.

### `HTTP::LogHandler`

The `HTTP::LogHandler` logs incoming HTTP requests and their responses.

### `HTTP::ErrorHandler`

The `HTTP::ErrorHandler` catches exceptions that occur during request processing and generates an appropriate HTTP error response (defaulting to a `500 Internal Server Error`).

### `HTTP::CompressHandler`

The `HTTP::CompressHandler` compresses the response body if the client supports it via the `Accept-Encoding` header, supporting `gzip` and `deflate` encodings.

Sources: [src/http/server/handlers/static_file_handler.cr:13-186]()

---

## Cookies

Crystal provides `HTTP::Cookie` [src/http/cookie.cr:5-6]() and `HTTP::Cookies` classes for managing HTTP cookies.

### `HTTP::Cookie`

The `HTTP::Cookie` class represents a single HTTP cookie with attributes like `name`, `value`, `path`, `expires`, `domain`, `secure`, `http_only`, `samesite`, and `max_age` [src/http/cookie.cr:18-27]().

**Initialization:**
```crystal
cookie = HTTP::Cookie.new("session_id", "abc123", path: "/", http_only: true)
```
[src/http/cookie.cr:38-42]()

**Validation:**
- Cookie names and values are validated against RFC 6265 [src/http/cookie.cr:71-85](), [src/http/cookie.cr:95-103]().
- Security prefixes like `__Secure-` and `__Host-` are handled, automatically setting `secure`, `path`, and `domain` attributes if not explicitly provided [src/http/cookie.cr:49-50]().

**Serialization:**
- `to_set_cookie_header` [src/http/cookie.cr:140-163]() generates the `Set-Cookie` header string for responses.
- `to_cookie_header` generates the `Cookie` header string for requests.

### `HTTP::Cookies`

The `HTTP::Cookies` class is a collection of `HTTP::Cookie` objects, providing methods to add, retrieve, and manage cookies.

- `HTTP::Request#cookies` [src/http/request.cr:88-90]() provides access to cookies sent by the client.

Sources: [src/http/cookie.cr:5-163](), [src/http/request.cr:88-90]()

---

## Headers

HTTP headers are managed by the `HTTP::Headers` class. This class provides a case-insensitive dictionary-like interface for storing and retrieving header fields.

**Key features:**
- **Case-insensitivity:** Header names are treated case-insensitively.
- **Multiple values:** Supports multiple values for the same header field.
- **Convenience methods:** Provides methods like `add`, `get`, `set`, `delete`, and `includes_word?`.

Sources: [src/http/common.cr]()

---

## URI and Parameters

The `URI` class [src/uri.cr:75-75]() represents a Uniform Resource Identifier as defined by RFC 3986. It allows parsing, constructing, and manipulating URIs and their components.

**Key components:**
- `scheme`: The URI scheme (e.g., "http", "https") [src/uri.cr:87-87]().
- `host`: The host component [src/uri.cr:99-99]().
- `port`: The port number [src/uri.cr:113-113]().
- `path`: The path component [src/uri.cr:125-125]().
- `query`: The query string [src/uri.cr:137-137]().
- `user`, `password`: User information for authentication [src/uri.cr:149-149](), [src/uri.cr:161-161]().
- `fragment`: The fragment identifier [src/uri.cr:173-173]().

### `URI::Params`

The `URI::Params` class provides a higher-level API for handling URL-encoded query parameters, allowing parsing query strings into a hash-like structure and encoding parameters back into a string.

Sources: [src/uri.cr:75-173]()

---

