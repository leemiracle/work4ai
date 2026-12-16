<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 9 Authentication & Session Management · fetched 2026-11-19 -->

# Authentication & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



This parent wiki page provides a comprehensive overview of the authentication and session management systems across the `g4f` framework. The platform interacts with dozens of external AI services, each requiring distinct credentials, cookies, tokens, or anti-bot bypass mechanisms. 

---

## 9.1. Authentication Overview

The system implements a flexible multi-tier authentication architecture designed to handle everything from standard API keys to automated browser sessions. Providers inherit from base classes such as `AsyncAuthedProvider` [g4f/Provider/needs_auth/OpenaiChat.py:164-164](), defining standard interfaces for checking credentials, requesting logins, and returning authentication results. When direct credentials are unavailable, the system cascades through fallback strategies—ranging from local environment variables and cached cookies to programmatic browser automation.

For full details on authentication strategies, priority ordering, and fallback flows, see [Authentication Overview](#9.1).

Sources: [g4f/Provider/needs_auth/OpenaiChat.py:164-164]()

---

## 9.2. Cookie & HAR Management

Many providers require session cookies or captured browser state to authenticate requests. The framework includes robust parsers to extract sessions from HTTP Archive (`.har`) recordings and direct browser storage. Functions like `readHAR()` [g4f/Provider/openai/har_file.py:67-113]() parse recorded entries to extract `access_token`, request headers, cookies, and proof tokens. Additionally, utilities in the request and cookie subsystems coordinate loading stored profiles from standard browser directories.

For more information on HAR parsing, cookie extraction, and caching strategies, see [Cookie & HAR Management](#9.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        HAR["HAR File Recording"]
        BrowserStore["Browser Cookie Storage"]
    end
    
    subgraph "Code Entity Space"
        Parser["readHAR()<br/>har_file.py"]
        Config["RequestConfig<br/>har_file.py"]
        GetArgs["get_args_from_nodriver()<br/>__init__.py"]
    end
    
    HAR --> Parser
    Parser --> Config
    BrowserStore --> GetArgs
```
**HAR & Cookie Processing Architecture**: This diagram bridges the natural concept of session recordings and browser storage to code entities like `readHAR()` [g4f/Provider/openai/har_file.py:67-113]() and `get_args_from_nodriver()` [g4f/requests/__init__.py:129-198]().

Sources: [g4f/Provider/openai/har_file.py:67-113](), [g4f/requests/__init__.py:129-198]()

---

## 9.3. Browser Automation

When static tokens expire or interactive challenges arise, `g4f` leverages browser automation engines. Using integration layers around Chrome DevTools Protocol (`CDPSession`) and `nodriver`, providers can launch controlled browser instances, navigate to target URLs, handle cookie banners, and extract runtime tokens seamlessly.

For details on `CDPSession`, `nodriver` integration, and headless browser control, see [Browser Automation](#9.3).

Sources: [g4f/requests/__init__.py:129-198]()

---

## 9.4. Provider-Specific Auth Patterns

Different AI providers enforce unique authentication standards, including OAuth2 flows (such as PKCE and device codes), custom header signing, token refresh loops, and specialized account rotation managers. Implementations like `OpenaiChat` [g4f/Provider/needs_auth/OpenaiChat.py:164-185]() and other authed services manage their own lifecycle requirements to maintain active connections without manual intervention.

For provider-specific auth workflows and token refresh mechanisms, see [Provider-Specific Auth Patterns](#9.4).

Sources: [g4f/Provider/needs_auth/OpenaiChat.py:164-185]()

---

## 9.5. Proof-of-Work & Anti-Bot Systems

Modern web-based AI endpoints employ sophisticated protection systems such as Cloudflare Turnstile, Arkose Labs FunCaptcha challenges, and computational Proof-of-Work (PoW) nonces. The codebase includes dedicated solvers, such as `generate_proof_token()` [g4f/Provider/openai/proofofwork.py:8-53]() which iterates through SHA-3 hashing challenges, and automated Turnstile injectors (`_get_turnstile_token_async`) [g4f/Provider/DeepInfra.py:11-146]() to bypass bot detection.

For implementation details on captcha solvers, PoW token generation, and bot detection bypass, see [Proof-of-Work & Anti-Bot Systems](#9.5).

```mermaid
graph TD
    subgraph "Natural Language Space"
        PoW["Computational Challenge"]
        Turnstile["Cloudflare Turnstile"]
        Arkose["Arkose / FunCaptcha"]
    end
    
    subgraph "Code Entity Space"
        GenPoW["generate_proof_token()<br/>proofofwork.py"]
        GetTurnstile["_get_turnstile_token_async()<br/>DeepInfra.py"]
        GenArk["genArkReq()<br/>har_file.py"]
    end
    
    PoW --> GenPoW
    Turnstile --> GetTurnstile
    Arkose --> GenArk
```
**Anti-Bot Challenge Resolution**: This diagram associates high-level bot mitigation challenges with their corresponding resolver functions in the codebase (`proofofwork.py` [g4f/Provider/openai/proofofwork.py:8-53](), `DeepInfra.py` [g4f/Provider/DeepInfra.py:11-146](), and `har_file.py` [g4f/Provider/openai/har_file.py:143-152]()).

Sources: [g4f/Provider/openai/proofofwork.py:8-53](), [g4f/Provider/DeepInfra.py:11-146](), [g4f/Provider/openai/har_file.py:143-152]()

---

