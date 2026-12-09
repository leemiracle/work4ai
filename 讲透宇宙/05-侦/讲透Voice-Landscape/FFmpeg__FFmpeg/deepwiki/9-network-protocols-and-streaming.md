<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · page 9 Network Protocols and Streaming · fetched 2026-12-09 -->

# Network Protocols and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/muxers.texi](doc/muxers.texi)
- [libavformat/hdsenc.c](libavformat/hdsenc.c)
- [libavformat/rtpenc_mpegts.c](libavformat/rtpenc_mpegts.c)
- [libavformat/smoothstreamingenc.c](libavformat/smoothstreamingenc.c)
- [libavformat/tls.c](libavformat/tls.c)
- [libavformat/tls.h](libavformat/tls.h)
- [libavformat/tls_gnutls.c](libavformat/tls_gnutls.c)
- [libavformat/tls_mbedtls.c](libavformat/tls_mbedtls.c)
- [libavformat/tls_openssl.c](libavformat/tls_openssl.c)
- [libavformat/tls_schannel.c](libavformat/tls_schannel.c)
- [libavformat/tls_securetransport.c](libavformat/tls_securetransport.c)
- [libavformat/webm_chunk.c](libavformat/webm_chunk.c)
- [libavformat/whip.c](libavformat/whip.c)

</details>



## Purpose and Scope

This page provides an overview of FFmpeg's network protocol abstraction layer, transport-level I/O, secure transport, and real-time streaming protocol implementations located in `libavformat/`. 

As a parent page, this document outlines the high-level architecture and relationships between core protocol entities, linking to detailed child pages for specific sub-topics:
- **TLS/DTLS Security Layer** ([TLS/DTLS Security Layer](#9.1)) — Unified TLS/DTLS interface supporting OpenSSL, GnuTLS, mbedTLS, SChannel, and SecureTransport.
- **WebRTC and WHIP Protocol** ([WebRTC and WHIP Protocol](#9.2)) — WebRTC-HTTP ingestion protocol (WHIP) muxer, ICE/STUN, DTLS-SRTP, and SDP negotiation.
- **HTTP and Other Network Protocols** ([HTTP and Other Network Protocols](#9.3)) — HTTP, libcurl, shared cache, UDP, TCP, SRT, file protocols, and the `AVIOContext` abstraction.
- **RTSP, RTP and HLS Streaming** ([RTSP, RTP and HLS Streaming](#9.4)) — RTSP client/server, RTP packetizers/depacketizers, SDP, and HLS demuxing/muxing.

---

## Network Protocol Infrastructure

### URLProtocol and URLContext

All I/O operations in `libavformat` interface with network and file backends through the `URLProtocol` and `URLContext` structures [libavformat/url.h:32-130](). Each protocol registers function pointers for opening, reading, writing, seeking, and closing connections. The format-level `AVIOContext` wraps a `URLContext` instance to provide buffered I/O.

All built-in protocol implementations are declared as `extern const URLProtocol ff_*_protocol` in [libavformat/protocols.c:27-84]() and registered into a global iterable list.

```mermaid
graph TD
    AVIOContext["AVIOContext"] --> URLContext["URLContext\n(url.h)"]
    URLContext --> URLProtocol["URLProtocol\n(function table)"]
    URLProtocol --> file_prot["ff_file_protocol\n(file.c)"]
    URLProtocol --> http_prot["ff_http_protocol\n(http.c)"]
    URLProtocol --> https_prot["ff_https_protocol\n(tls.c/http.c)"]
    URLProtocol --> tcp_prot["ff_tcp_protocol\n(tcp.c)"]
    URLProtocol --> udp_prot["ff_udp_protocol\n(udp.c)"]
    URLProtocol --> tls_prot["ff_tls_protocol\n(tls.c)"]
    URLProtocol --> rtp_prot["ff_rtp_protocol\n(rtpproto.c)"]
    URLProtocol --> dtls_prot["ff_dtls_protocol\n(tls.c)"]
    URLProtocol --> srt_prot["ff_libsrt_protocol\n(libsrt.c)"]
    
    http_prot --> tcp_prot
    https_prot --> tls_prot
    tls_prot --> tcp_prot
    dtls_prot --> udp_prot
    rtp_prot --> udp_prot
    srt_prot --> udp_prot
```
Sources: [libavformat/url.h:32-130](), [libavformat/protocols.c:27-84](), [libavformat/http.c:1-50](), [libavformat/tls.c:23-34](), [libavformat/tls.h:23-55](), [libavformat/libsrt.c:1-50]()

### Socket Utilities (`network.c` / `network.h`)

Cross-platform socket initialization, error translation, and polling wrappers are handled by `libavformat/network.c` and `libavformat/network.h`. Functions like `ff_network_init()` manage platform-specific startup (such as `WSAStartup` on Windows), while socket readiness is checked via `ff_network_wait_fd()` [libavformat/network.h:81-99]().

Sources: [libavformat/network.h:60-99]()

---

## TLS/DTLS Security Layer

The TLS abstraction layer offers a unified `tls://` and `dtls://` protocol interface across multiple underlying cryptographic backends. Configuration options and state are shared via the `TLSShared` structure [libavformat/tls.h:56-86]().

```mermaid
graph TD
    URL["tls:// or dtls:// URLContext"] --> TLSShared["TLSShared\n(tls.h)"]
    TLSShared --> ff_tls_open_underlying["ff_tls_open_underlying()\n(tls.c)"]
    TLSShared --> backend{"Compile-time Backend"}
    backend -->|"CONFIG_OPENSSL"| openssl["tls_openssl.c"]
    backend -->|"CONFIG_GNUTLS"| gnutls["tls_gnutls.c"]
    backend -->|"CONFIG_MBEDTLS"| mbedtls["tls_mbedtls.c"]
    backend -->|"CONFIG_SCHANNEL"| schannel["tls_schannel.c"]
    backend -->|"CONFIG_SECURETRANSPORT"| securetransport["tls_securetransport.c"]
```
For detailed information on certificate handling, handshake options, and backend implementations, see [TLS/DTLS Security Layer](#9.1).

Sources: [libavformat/tls.h:56-132](), [libavformat/tls.c:35-123]()

---

## WebRTC and WHIP Protocol

The WebRTC-HTTP ingestion protocol (WHIP) muxer [libavformat/whip.c]() allows streaming live media directly to WebRTC endpoints over HTTP. It coordinates SDP offer/answer exchanges, ICE connectivity checks, and DTLS-SRTP key derivation using functions such as `ff_dtls_export_materials()` [libavformat/tls.h:119-119]().

For detailed state machine logic, STUN handling, and RTP packetization, see [WebRTC and WHIP Protocol](#9.2).

Sources: [libavformat/whip.c:1-211](), [libavformat/tls.h:119-131]()

---

## HTTP and Other Network Protocols

FFmpeg implements numerous transport protocols integrated into the `URLProtocol` framework:
- **HTTP / HTTPS**: Managed via `HTTPContext` in [libavformat/http.c:72-182](), supporting redirection, custom headers, and chunked transfer. An alternative `libcurl` backend is available in [libavformat/libcurl.c:1-179]().
- **UDP / UDPLite**: Datagram sockets with buffering and multicast support managed through `UDPContext` [libavformat/udp.c:88-129]().
- **SRT**: Secure Reliable Transport streams managed via `SRTContext` in [libavformat/libsrt.c:54-100]().
- **File & Shared I/O**: Local files, pipes, and shared memory caching layers (`FileContext` [libavformat/file.c:95-109]() and `shared.c` [libavformat/shared.c:127-137]()).

For detailed implementation specifics, see [HTTP and Other Network Protocols](#9.3).

Sources: [libavformat/http.c:72-195](), [libavformat/udp.c:88-129](), [libavformat/libsrt.c:54-100](), [libavformat/file.c:95-109](), [libavformat/shared.c:127-137]()

---

## RTSP, RTP and HLS Streaming

Streaming protocols are handled by dedicated demuxers, muxers, and protocol handlers in `libavformat/`:
- **RTSP & RTP**: Session control and real-time packet transport via `RTPContext` [libavformat/rtpproto.c:46-65]() and related depacketizers.
- **HLS (HTTP Live Streaming)**: Playlist parsing, segment downloading, and variant stream selection.

For details on RTP payload handling, SDP parsing, and HLS playlist generation, see [RTSP, RTP and HLS Streaming](#9.4).

Sources: [libavformat/rtpproto.c:46-65]()

---

## Protocol Security Controls

To mitigate security vulnerabilities such as Server-Side Request Forgery (SSRF) and arbitrary file disclosure, FFmpeg enforces `protocol_whitelist` and `protocol_blacklist` rules across nested `ffurl_open_whitelist()` calls [doc/protocols.texi:16-20](). This restricts demuxers and parsers from inadvertently opening unauthorized protocols like `file://` or `tcp://`.

Sources: [doc/protocols.texi:16-20]()

---

