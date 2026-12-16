<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page API Authentication and Rate Limiting · fetched 2026-11-12 -->

# API Authentication and Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/exchanges/binance.py](rotkehlchen/exchanges/binance.py)
- [rotkehlchen/exchanges/bitcoinde.py](rotkehlchen/exchanges/bitcoinde.py)
- [rotkehlchen/exchanges/bitfinex.py](rotkehlchen/exchanges/bitfinex.py)
- [rotkehlchen/exchanges/bitmex.py](rotkehlchen/exchanges/bitmex.py)
- [rotkehlchen/exchanges/bitpanda.py](rotkehlchen/exchanges/bitpanda.py)
- [rotkehlchen/exchanges/bitstamp.py](rotkehlchen/exchanges/bitstamp.py)
- [rotkehlchen/exchanges/bybit.py](rotkehlchen/exchanges/bybit.py)
- [rotkehlchen/exchanges/coinbase.py](rotkehlchen/exchanges/coinbase.py)
- [rotkehlchen/exchanges/exchange.py](rotkehlchen/exchanges/exchange.py)
- [rotkehlchen/exchanges/gemini.py](rotkehlchen/exchanges/gemini.py)
- [rotkehlchen/exchanges/iconomi.py](rotkehlchen/exchanges/iconomi.py)
- [rotkehlchen/exchanges/independentreserve.py](rotkehlchen/exchanges/independentreserve.py)
- [rotkehlchen/exchanges/kraken.py](rotkehlchen/exchanges/kraken.py)
- [rotkehlchen/exchanges/kucoin.py](rotkehlchen/exchanges/kucoin.py)
- [rotkehlchen/exchanges/manager.py](rotkehlchen/exchanges/manager.py)
- [rotkehlchen/exchanges/okx.py](rotkehlchen/exchanges/okx.py)
- [rotkehlchen/exchanges/poloniex.py](rotkehlchen/exchanges/poloniex.py)
- [rotkehlchen/exchanges/woo.py](rotkehlchen/exchanges/woo.py)
- [rotkehlchen/tests/api/test_exchanges.py](rotkehlchen/tests/api/test_exchanges.py)
- [rotkehlchen/tests/api/test_history.py](rotkehlchen/tests/api/test_history.py)
- [rotkehlchen/tests/exchanges/test_binance.py](rotkehlchen/tests/exchanges/test_binance.py)
- [rotkehlchen/tests/exchanges/test_binance_us.py](rotkehlchen/tests/exchanges/test_binance_us.py)
- [rotkehlchen/tests/exchanges/test_bitcoinde.py](rotkehlchen/tests/exchanges/test_bitcoinde.py)
- [rotkehlchen/tests/exchanges/test_bitfinex.py](rotkehlchen/tests/exchanges/test_bitfinex.py)
- [rotkehlchen/tests/exchanges/test_bitmex.py](rotkehlchen/tests/exchanges/test_bitmex.py)
- [rotkehlchen/tests/exchanges/test_bitstamp.py](rotkehlchen/tests/exchanges/test_bitstamp.py)
- [rotkehlchen/tests/exchanges/test_bybit.py](rotkehlchen/tests/exchanges/test_bybit.py)
- [rotkehlchen/tests/exchanges/test_coinbase.py](rotkehlchen/tests/exchanges/test_coinbase.py)
- [rotkehlchen/tests/exchanges/test_gemini.py](rotkehlchen/tests/exchanges/test_gemini.py)
- [rotkehlchen/tests/exchanges/test_iconomi.py](rotkehlchen/tests/exchanges/test_iconomi.py)
- [rotkehlchen/tests/exchanges/test_independentreserve.py](rotkehlchen/tests/exchanges/test_independentreserve.py)
- [rotkehlchen/tests/exchanges/test_kraken.py](rotkehlchen/tests/exchanges/test_kraken.py)
- [rotkehlchen/tests/exchanges/test_kucoin.py](rotkehlchen/tests/exchanges/test_kucoin.py)
- [rotkehlchen/tests/exchanges/test_okx.py](rotkehlchen/tests/exchanges/test_okx.py)
- [rotkehlchen/tests/exchanges/test_poloniex.py](rotkehlchen/tests/exchanges/test_poloniex.py)
- [rotkehlchen/tests/exchanges/test_woo.py](rotkehlchen/tests/exchanges/test_woo.py)
- [rotkehlchen/tests/fixtures/__init__.py](rotkehlchen/tests/fixtures/__init__.py)
- [rotkehlchen/tests/fixtures/exchanges/kucoin.py](rotkehlchen/tests/fixtures/exchanges/kucoin.py)
- [rotkehlchen/tests/pylint/conftest.py](rotkehlchen/tests/pylint/conftest.py)
- [rotkehlchen/tests/unit/accounting/test_exchanges.py](rotkehlchen/tests/unit/accounting/test_exchanges.py)
- [rotkehlchen/tests/utils/constants.py](rotkehlchen/tests/utils/constants.py)
- [rotkehlchen/tests/utils/exchanges.py](rotkehlchen/tests/utils/exchanges.py)
- [rotkehlchen/tests/utils/history.py](rotkehlchen/tests/utils/history.py)

</details>



## Purpose and Scope

This document describes the authentication mechanisms and rate limiting strategies used by Rotki when communicating with cryptocurrency exchange APIs. It covers signature generation algorithms, API credential management, rate limit detection, and error handling for over 20 supported exchanges.

For information about the overall exchange integration architecture, see [Exchange Integration System (4.1)]. For details on balance and history queries, see [Balance and History Queries (4.1.2)].

---

## Authentication Architecture Overview

Rotki implements a modular authentication framework where each exchange inherits from a common base and/or mixin classes to handle signing logic. Each exchange customizes the signature generation algorithm, header format, and required request parameters according to the exchange's API rules.

### Authentication Flow Across Exchange Integrations

```mermaid
graph TB
    ExchangeInterface["ExchangeInterface<br/>(rotkehlchen/exchanges/exchange.py)"]
    SignatureMixin["SignatureGeneratorMixin<br/>(rotkehlchen/exchanges/utils.py)"]

    Kraken["Kraken<br/>HMAC-SHA512<br/>base64 secret"]
    Binance["Binance<br/>HMAC-SHA256<br/>recvWindow param"]
    Coinbase["Coinbase<br/>JWT (ES256/EdDSA)<br/>Private key"]
    Poloniex["Poloniex<br/>HMAC-SHA256<br/>base64 signature"]
    Bitstamp["Bitstamp<br/>HMAC-SHA256<br/>UUID nonce"]
    Gemini["Gemini<br/>HMAC-SHA384<br/>base64 payload"]

    ExchangeInterface --> Kraken
    ExchangeInterface --> Binance
    ExchangeInterface --> Coinbase
    ExchangeInterface --> Poloniex
    ExchangeInterface --> Bitstamp
    ExchangeInterface --> Gemini

    SignatureMixin -.->|provides| Kraken
    SignatureMixin -.->|provides| Binance
    SignatureMixin -.->|provides| Poloniex
    SignatureMixin -.->|provides| Bitstamp
    SignatureMixin -.->|provides| Gemini

    Kraken --> KrakenAPI["Kraken API<br/>api.kraken.com"]
    Binance --> BinanceAPI["Binance API<br/>api.binance.com"]
    Coinbase --> CoinbaseAPI["Coinbase API<br/>api.coinbase.com"]
```

Sources: [rotkehlchen/exchanges/exchange.py:69-123](), [rotkehlchen/exchanges/kraken.py:172-196](), [rotkehlchen/exchanges/binance.py:184-225](), [rotkehlchen/exchanges/coinbase.py:130-160]()

---

## Signature Generation Mechanisms

Authentication is centered on generating cryptographic signatures to prove possession of API secrets while making authenticated API calls. Rotki uses different signature algorithms depending on the exchange.

### SignatureGeneratorMixin

Most exchanges that use HMAC-based signatures extend the `SignatureGeneratorMixin`, which provides reusable methods for generating HMAC signatures using various digest algorithms.

#### Core Signature Methods

```mermaid
classDiagram
    class SignatureGeneratorMixin {
        +secret: ApiSecret
        +generate_hmac_signature(message: str) str
        +generate_hmac_b64_signature(message: bytes, digest_algorithm) str
        +generate_hmac_digest(message: str) bytes
    }

    class Kraken {
        +secret: ApiSecret
        +_query_private(method, req) dict
        -_manage_call_counter(method)
    }

    class Binance {
        +secret: ApiSecret
        +api_query(api_type, method, options) dict
        +offset_ms: int
    }

    class Poloniex {
        +secret: ApiSecret
        -_create_sign(timestamp, params, method, path) str
        -_single_query(path, req) Response
    }

    SignatureGeneratorMixin <|-- Kraken
    SignatureGeneratorMixin <|-- Binance
    SignatureGeneratorMixin <|-- Poloniex
```

Sources: [rotkehlchen/exchanges/utils.py](), [rotkehlchen/exchanges/kraken.py:172](), [rotkehlchen/exchanges/binance.py:184](), [rotkehlchen/exchanges/poloniex.py:121]()

---

### HMAC-Based Authentication (Standard Pattern)

Most exchanges (Kraken, Binance, Poloniex, Bitstamp, Gemini) utilize HMAC signatures but with exchange-specific nuances.

#### Kraken HMAC-SHA512 Signature

Kraken’s signing involves:
- A **nonce**: current millisecond timestamp as integer (`int(1000 * time.time())`)
- Message constructed as `urlpath + SHA256(nonce + urlencoded_params)`
- The secret key is base64 decoded first.
- Final signature is HMAC-SHA512 over the message, base64 encoded.
- Signature sent in `API-Sign` header.

```python
# excerpt from Kraken _query_private()
req['nonce'] = int(1000 * time.time())
hashable = str(req['nonce']) + urlencode(req)
message = urlpath.encode() + hashlib.sha256(hashable.encode()).digest()
signature = hmac.new(secret, message, hashlib.sha512).digest()
headers['API-Sign'] = base64.b64encode(signature).decode()
```

Sources: [rotkehlchen/exchanges/kraken.py:345-379](), [rotkehlchen/exchanges/kraken.py:191-198]()

#### Binance HMAC-SHA256 Signature

Binance:
- Requires a `recvWindow` parameter (default 10000 ms).
- Computes signature by HMAC-SHA256 over a query string of the request parameters.
- Adds the signature as a query parameter.
- Includes API key in `X-MBX-APIKEY` header.
- Uses an internal clock offset to adjust timestamps for requests.

```python
# snippet from Binance api_query()
params = urlencode(request_parameters)
signature = hmac.new(secret, params.encode(), hashlib.sha256).hexdigest()
params = params + '&signature=' + signature
headers['X-MBX-APIKEY'] = self.api_key
```

Sources: [rotkehlchen/exchanges/binance.py:306-360](), [rotkehlchen/exchanges/binance.py:244-251]()

#### Poloniex Signature

Poloniex signature highlights:
- A timestamp `signTimestamp` required inside params.
- Parameters sorted alphabetically prior to encoding.
- The signature format combines HTTP method, path, and query string separated by newlines.
- Signature is HMAC-SHA256, base64 encoded.
- The `key` header is set to the API key.

```python
# In Poloniex _create_sign()
params['signTimestamp'] = timestamp
sorted_params = sorted(params.items())
encoded_params = urlencode(sorted_params)
message = f'{method}\n{path}\n{encoded_params}'
signature = base64.b64encode(hmac.new(secret, message.encode(), hashlib.sha256).digest()).decode()
```

Sources: [rotkehlchen/exchanges/poloniex.py:186-208]()

---

### JWT-Based Authentication (Coinbase)

Coinbase uses a distinctly different approach with JSON Web Tokens (JWT) signed by either ECDSA (ES256) or EdDSA keys.

#### JWT Token Generation Flow

```mermaid
sequenceDiagram
    participant Exchange as "Coinbase Exchange"
    participant KeyDetect as "CoinbaseKeyType.detect_type()"
    participant KeyLoad as "Cryptography Key Load"
    participant JWT as "jwt.encode()"
    participant API as "Coinbase API"

    Exchange->>KeyDetect: Detect API key format (ECDSA/ED25519)
    alt ECDSA Key
        Exchange->>KeyLoad: load_pem_private_key()
        KeyLoad-->>Exchange: ECDSA Private Key
    else ED25519 Key
        Exchange->>KeyLoad: from_private_bytes()
        KeyLoad-->>Exchange: Ed25519 Private Key
    end
    Exchange->>JWT: Generate JWT token (ES256/EdDSA)
    Note over JWT: Payload claims:\nsub, iss, nbf, exp, uri\nHeaders: kid, nonce
    JWT-->>Exchange: Signed JWT token
    Exchange->>API: Request with Authorization: Bearer <token>
    API-->>Exchange: Response
```

Sources: [rotkehlchen/exchanges/coinbase.py:88-124](), [rotkehlchen/exchanges/coinbase.py:164-209]()

#### Key Type Detection and Validation

Rotki detects key type based on API key format:
- **ECDSA**: API key matches regex `organizations/.../apiKeys/...`, secret is PEM EC private key, algorithm ES256.
- **ED25519**: API key is UUID-like string (36 characters, 4 hyphens), secret is 32 or 64 byte base64, algorithm EdDSA.

Secret validation methods confirm proper PEM or key length.

| Key Type | API Key Pattern | Secret Format | Algorithm |
|----------|-----------------|---------------|-----------|
| ECDSA    | org/apiKeys/... | PEM EC key    | ES256     |
| ED25519  | UUID format     | Base64 bytes  | EdDSA     |

Sources: [rotkehlchen/exchanges/coinbase.py:88-124]()

---

### API Key Management and Validation

Each exchange implements `validate_api_key()` to verify that the provided credentials are valid and have the required permissions before enabling the integration.

```mermaid
stateDiagram-v2
    [*] --> ValidateFormat
    ValidateFormat --> TestQuery: Format OK
    ValidateFormat --> RejectKey: Invalid Format

    TestQuery --> CheckPermissions: Query Success
    TestQuery --> RejectKey: Auth Failed

    CheckPermissions --> AcceptKey: Permissions OK
    CheckPermissions --> RejectKey: Insufficient Permissions

    AcceptKey --> [*]
    RejectKey --> [*]
```

---

#### Kraken API Key Validation Procedure

Kraken validates credentials by making calls to three endpoints:

- `Balance` query
- `TradesHistory` query with empty params
- `Ledgers` query

It maps known errors to clear messages about invalid credentials or missing permissions.

Sources: [rotkehlchen/exchanges/kraken.py:232-255]()

---

#### Binance API Key Validation

Binance’s validation checks for string error messages returned on permission problems:

- Invalid API key format
- Signature invalid
- Invalid permissions or IP
- Timestamp issues (clock skew)

Sources: [rotkehlchen/exchanges/binance.py:284-304]()

---

## Rate Limiting Strategies

Rotki implements exchange-specific rate limiting mechanisms to avoid ban or denial of service.

---

### Kraken Call Counter System

Kraken enforces a rate limit based on a "call counter" that increments on each API call and reduces over time. The limits depend on the user's account type (Starter, Intermediate, Pro).

| Account Type | Call Limit | Counter Reduction Interval | Counter Decay Rate |
|--------------|------------|----------------------------|--------------------|
| Starter      | 15         | Every 3 seconds            | 5 calls per min    |
| Intermediate | 20         | Every 2 seconds            | 10 calls per min   |
| Pro          | 20         | Every 1 second             | 20 calls per min   |

**Call Counter Logic**

```python
secs_since_last_call = ts_now() - self.last_query_ts
new_counter = max(0, self.call_counter - int(secs_since_last_call / self.reduction_every_secs))
if new_counter + call_weight > limit:
    # sleep before retry
self.call_counter = new_counter + call_weight
self.last_query_ts = ts_now()
```

The system retries queries up to 8 times with exponential backoff.

Sources: [rotkehlchen/exchanges/kraken.py:79-81](), [rotkehlchen/exchanges/kraken.py:198-212](), [rotkehlchen/exchanges/kraken.py:290-318]()

---

### Binance Retry Logic with Exponential Backoff

Binance handles HTTP 418 and 429 status codes as rate-limiting signals, retrying the query with exponentially increasing backoff.

**Status Code Logic**

| Status Code | Meaning         | Action           |
|-------------|-----------------|------------------|
| 418         | IP temporarily banned | Retry after delay |
| 429         | Too many requests | Retry after delay |
| 200         | Success          | Process response  |
| Others      | Errors           | Raise exception   |

**Retry Algorithm**

```mermaid
graph TD
    Request["Make API Request"]
    CheckStatus{"Status Code?"}
    Success["200: Process Response"]
    RateLimit["418/429: Rate Limited"]
    CheckRetries{"Retries Left?"}
    Backoff["Sleep: 10 / retries_left seconds"]
    Error["Raise RemoteError"]

    Request --> CheckStatus
    CheckStatus -->|200| Success
    CheckStatus -->|418/429| RateLimit
    CheckStatus -->|Other| Error
    RateLimit --> CheckRetries
    CheckRetries -->|Yes| Backoff
    CheckRetries -->|No| Error
    Backoff --> Request
```

Sources: [rotkehlchen/exchanges/binance.py:366-421]()

---

### Poloniex Incremental Backoff Strategy

Poloniex retries transient request errors such as HTTP 504 with incremental backoff sleep intervals.

```python
tries = CachedSettings().get_query_retry_limit()
while tries >= 0:
    response = self._single_query(command, req)
    if response is None and tries > 0:
        gevent.sleep(20 / tries)  # backoff intervals 4x5s, 2x10s, 1x20s
        tries -= 1
    else:
        break
```

Sources: [rotkehlchen/exchanges/poloniex.py:210-286]()

---

### Bitstamp Nonce Management

Bitstamp uses a UUID v4 nonce for requests (not timestamp) to avoid clock sync issues causing nonce errors.

- Nonce header: `X-Auth-Nonce: <uuid>`
- Timestamp: milliseconds precision in header
- Signature computed with HMAC-SHA256 over concatenated data

Common error: `API0017` nonce too low, usually due to clock skew.

Sources: [rotkehlchen/exchanges/bitstamp.py:186-208](), [rotkehlchen/exchanges/bitstamp.py:71-85]()

---

## Error Detection and Recovery

### Common API Error Patterns

| Exchange | Error Code / Message                 | Cause                           | Recovery Strategy               |
|---------|------------------------------------|--------------------------------|--------------------------------|
| Kraken  | `"Rate limit exceeded"`             | Too many requests              | Exponential backoff, adjust counter |
| Kraken  | `"EAPI:Invalid key"`                | Bad API key                    | Reject credentials             |
| Binance | HTTP 418 or 429                    | Rate limiting                  | Retry after backoff            |
| Binance | `REJECTED_MBX_KEY (-2015)`         | API key permission issue       | Raise `BinancePermissionError`|
| Coinbase| HTTP 401 or 429                   | Auth/rate limit                | Single retry after 0.5s        |
| Coinbase| HTTP 403                         | Permission denied              | Raise `CoinbasePermissionError`|
| Poloniex| HTTP 504                        | Server timeout                 | Retry with incremental backoff|
| Bitstamp| `API0017`                        | Nonce too low                  | Clock sync message             |

Sources: [rotkehlchen/exchanges/kraken.py:121-161](), [rotkehlchen/exchanges/binance.py:366-418](), [rotkehlchen/exchanges/coinbase.py:306-319](), [rotkehlchen/exchanges/poloniex.py:237-247](), [rotkehlchen/exchanges/bitstamp.py:71-85]()

---

### Kraken Error Response Handling

Kraken processes and interprets API error responses to detect recoverable or fatal errors:

- HTTP 520, 525, 504 status codes indicate transient issues → treated as recoverable.
- If `error` field in JSON is non-empty list, inspect the first error string.
- Rate limit exceeded leads to a recoverable error string returned.
- Other errors cause a `RemoteError` exception to be raised.

```python
if response.status_code in {520, 525, 504}:
    return 'Usual kraken 5xx shenanigans'

error = decoded_json.get('error', None)
if error and isinstance(error, list) and len(error) != 0:
    error = error[0]
    if 'Rate limit exceeded' in error:
        return 'Rate limited exceeded'
    raise RemoteError(error)
```

Sources: [rotkehlchen/exchanges/kraken.py:121-161]()

---

### Binance Permission Error Handling

Binance raises a specific exception `BinancePermissionError` when the account has insufficient permissions or lacking futures/dapi access, identified with error code `-2015` (REJECTED_MBX_KEY).

Sources: [rotkehlchen/exchanges/binance.py:120-124](), [rotkehlchen/exchanges/binance.py:384-393]()

---

### Coinbase Single Retry Strategy

Coinbase API requests retry once for HTTP 401 or 429 responses with a 0.5 second backoff, then raise errors if the issue persists.

- 401/429: Single retry after short sleep.
- 403: Immediate permission error raised without retry.

```python
had_4xx = False
while True:
    response = self.session.get(full_url, timeout=timeout)
    if response.status_code in (401, 429) and not had_4xx:
        had_4xx = True
        gevent.sleep(0.5)
        continue
    if response.status_code == 403:
        raise CoinbasePermissionError(...)
    break
```

Sources: [rotkehlchen/exchanges/coinbase.py:276-319]()

---

## Summary of Authentication and Rate Limiting Patterns

```mermaid
graph LR
    subgraph "HMAC-Based"
        Kraken["Kraken<br/>SHA512<br/>Call Counter<br/>Account Tiers"]
        Binance["Binance<br/>SHA256<br/>Retry w/ Backoff<br/>Clock Sync Offset"]
        Poloniex["Poloniex<br/>SHA256<br/>Incremental Backoff<br/>504 Handling"]
        Bitstamp["Bitstamp<br/>SHA256<br/>UUID Nonce<br/>Error Codes"]
        Gemini["Gemini<br/>SHA384<br/>Standard Retry"]
    end

    subgraph "JWT-Based"
        Coinbase["Coinbase<br/>ES256/EdDSA<br/>Single Retry<br/>Key Type Detection"]
    end

    subgraph "Common Patterns"
        Nonce["Nonce Generation<br/>(Timestamp or UUID)"]
        Signature["Signature Encoding<br/>(Hex/Base64)"]
        Headers["Header Management<br/>API-Key + Signature"]
        Retry["Retry Logic with<br/>Backoff Strategies"]
    end

    Kraken --> Nonce
    Binance --> Nonce
    Poloniex --> Nonce
    Coinbase --> Nonce

    Kraken --> Signature
    Binance --> Signature
    Poloniex --> Signature

    Kraken --> Headers
    Binance --> Headers
    Coinbase --> Headers

    Kraken --> Retry
    Binance --> Retry
    Poloniex --> Retry
    Coinbase --> Retry
```

**Key Takeaways:**

1. Authentication schemes differ across exchanges (HMAC vs JWT).
2. Rate limiting requires tailored tracking and retry mechanisms.
3. Robust error detection and recovery prevents integration failures.
4. Many exchanges require precise nonce/timestamp handling to prevent authentication errors.
5. Rotki's modular exchange classes encapsulate signatures and rate limit management for maintainability.

---

Sources:  
[rotkehlchen/exchanges/exchange.py:69-123](),  
[rotkehlchen/exchanges/kraken.py:79-81, 121-161, 172-196, 198-212, 232-255, 290-318, 345-379](),  
[rotkehlchen/exchanges/binance.py:120-124, 184-225, 244-251, 284-304, 306-360, 366-421](),  
[rotkehlchen/exchanges/coinbase.py:88-124, 130-160, 164-209, 276-319](),  
[rotkehlchen/exchanges/poloniex.py:121-150, 186-208, 210-286](),  
[rotkehlchen/exchanges/bitstamp.py:71-85, 186-208]()

---

