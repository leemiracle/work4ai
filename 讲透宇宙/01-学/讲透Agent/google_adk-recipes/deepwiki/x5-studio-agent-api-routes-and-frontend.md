<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Studio Agent, API Routes and Frontend · fetched 2026-11-13 -->

# Studio Agent, API Routes and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/frontend/src/api/studio.ts](core/python/genmedia-for-commerce/frontend/src/api/studio.ts)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/StudioResults.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/StudioResults.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts](core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/useStudio.test.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/useStudio.test.tsx)
- [core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts](core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts)
- [core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py](core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py](core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/core/types.py](core/python/genmedia-for-commerce/genmedia4commerce/core/types.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py](core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py](core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/studio/jobs.py](core/python/genmedia-for-commerce/genmedia4commerce/studio/jobs.py)
- [core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py](core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py)

</details>



This page covers the architecture, implementation, and testing of the GenMedia for Commerce interactive studio stack. It details the studio agent specifications, backend tools, job management, FastAPI REST and Server-Sent Events (SSE) streaming routes, request mapping logic (`requests.py`), and the React/Vite single-page application frontend, state model, and testing harness.

---

## 1. Studio Agent Specification, Tools, Jobs, and State

The studio agent maintains interactive multi-modal sessions where user intent translates into state modifications, patch generation, and background job execution. State is owned by the server via `studio/patches.py` rules, while the client renders updates and dispatches actions `[core/python/genmedia-for-commerce/frontend/src/api/studio.ts:15-16]()`.

The agent exposes tools such as `update_settings` defined in `genmedia4commerce/studio/agent_settings.py` [core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:15-17](). This tool edits the current turn's working state (`studio.turn.current().st`) and records structured `settings` patches `[core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:15-17]()`.

```python
def update_settings(
    scenario: str = "",
    style_guidelines: str = "",
    aspect_ratio: str = "",
    motion: str = "",
    motion_prompt: str = "",
    num_variations: int = 0,
    complete_look: str = "",
    upscale_crops: str = "",
    check_images: str = "",
    check_videos: str = "",
) -> dict[str, Any]:
    ...
```
*(Cited from `core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:55-66`)*

The agent processes parameters like `scenario`, `style_guidelines`, `aspect_ratio`, `motion`, `motion_prompt`, `num_variations`, and boolean toggles (`complete_look`, `upscale_crops`, `check_images`, `check_videos`) mapping "on" or "off" string inputs to boolean flags `[core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:34-36]`, `[core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:46-52]()`.

```mermaid
graph TD
    UserQuery["User Natural Language Request"] --> AgentTurn["agent_turn() in api/studio.ts"]
    AgentTurn --> AgentCore["GenAI Studio Agent Execution"]
    AgentCore --> ToolExec["update_settings() in agent_settings.py"]
    ToolExec --> TurnState["studio.turn.current().st"]
    TurnState --> PatchGen["studio.patch() / patches.py"]
    PatchGen --> SavedState["SavedStudio StateDoc"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Title: Studio Agent State and Tool Execution Flow*
*Sources: core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:15-115, core/python/genmedia-for-commerce/frontend/src/api/studio.ts:139-145*

---

## 2. FastAPI API Routes and Server-Sent Events (SSE) Streaming

The serving layer exposes REST and streaming endpoints using FastAPI. Key media generation endpoints include `POST /api/tryon` and `POST /api/video-tryon`.

The `POST /api/tryon` route (`genmedia4commerce/api/tryon.py`) parses multipart form inputs and uploaded files or URIs via dependency injection (`_images`), executing the try-on pipeline and returning a `StreamingResponse` with SSE content types `[core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py:32-109]()`.

```python
@router.post("/tryon")
async def tryon(
    request: Request,
    run: Annotated[RunForm, Depends()],
    images: Annotated[dict, Depends(_images)],
    style_guidelines: str = Form(""),
    scenario: str = Form(""),
    generate_back: bool = Form(True),
    complete_look: bool = Form(True),
    upscale_crops: bool = Form(False),
    look_conflict: str = Form(""),
    num_variations: int | None = Form(None),
    mode: str = Form(""),
    aspect_ratio: str = Form("3:4"),
    image_size: str = Form("2K"),
    check_images: bool = Form(True),
) -> StreamingResponse:
    ...
```
*(Cited from `core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py:61-77`)*

Similarly, `POST /api/video-tryon` (`genmedia4commerce/api/video_tryon.py`) handles image try-on followed by video generation (or animation of an existing try-on image), parsing classifications and streaming progress events (`run`, `classified`, `progress`, `variation`, `complete`) `[core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py:90-151]()`.

```mermaid
graph TD
    ClientReq["HTTP POST /api/tryon or /api-video-tryon"] --> FastAPIApp["fast_api_app.py / api/app.py"]
    FastAPIApp --> DepImages["_images() dependency reader"]
    DepImages --> RequestBuilder["tryon_request() / video_tryon_request()"]
    RequestBuilder --> PipelineExec["run_tryon() / run_video_tryon()"]
    PipelineExec --> SSEStream["start() / StreamingResponse (text/event-stream)"]
    SSEStream --> ClientStream["Client Event Stream (SSE)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Title: FastAPI Streaming Route and SSE Pipeline Architecture*
*Sources: core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py:61-110, core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py:90-151*

Streaming tests verify headers and frame emission sequences `[core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py:55-70]()`:
```python
def test_tryon_streams_events_with_sse_headers(client, run_tryon):
    response = client.post(
        "/api/tryon",
        files=files("product_images", 2) + files("person_image", 1),
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "no-cache"
    assert response.headers["x-accel-buffering"] == "no"
    events = frames(response.text)
    assert [e["type"] for e in events] == ["progress", "variation", "complete"]
```
*(Cited from `core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py:55-69`)*

---

## 3. React/Vite Frontend Architecture and Testing

The frontend is built with React and Vite, located under `frontend/src/`. It communicates with the backend via typed client functions in `frontend/src/api/studio.ts` `[core/python/genmedia-for-commerce/frontend/src/api/studio.ts:15-23]()`.

### Frontend Data Models and Capabilities
The studio view state and default settings are defined in `frontend/src/pages/Studio/model.ts` `[core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:34-79]()`. Capabilities span `tryon`, `video_tryon`, and `spin` `[core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:50-54]()`.

```typescript
export type StudioCapability = "tryon" | "video_tryon" | "spin";

export type StudioView = {
  capability: StudioCapability;
  person: StudioItem | null;
  reference_model: StudioItem | null;
  products: StudioItem[];
  spin: StudioItem[];
  settings: Record<StudioCapability, Settings>;
  results: Record<StudioCapability, StudioResult[]>;
  images: StudioResult[];
  job: StudioJob | null;
};
```
*(Cited from `core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:19-23`, `core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:34-45`)*

### Testing Framework and MSW Mocks
Tests rely on Vitest, React Testing Library, and Mock Service Worker (MSW) fixtures defined in `frontend/src/test/studioMock.ts` `[core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx:15-34]()`. The mock backend simulates studios in memory, keyword agents, and progressive job variations `[core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts:15-22]()`.

```typescript
describe("Studio page", () => {
  it("opens a new studio on Photo Try-On with suggestions in the chat", async () => {
    await renderStudio();

    expect(tab("Photo Try-On").getAttribute("aria-selected")).toBe("true");
    expect(
      await within(chat()).findByRole("button", {
        name: "Make a 360 spin of a sneaker",
      }),
    ).toBeTruthy();
    expect(screen.getByText("Choose a person first.")).toBeTruthy();
  });
});
```
*(Cited from `core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx:81-92`)*

---
Sources:
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx`
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/useStudio.test.tsx`
- `core/python/genmedia-for-commerce/frontend/src/api/studio.ts`
- `core/python/genmedia-for-commerce/genmedia4commerce/core/types.py`
- `core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py`
- `core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts`
- `core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py`
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/StudioResults.tsx`
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts`
- `core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py`
- `core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py`
- `core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py`

---

