# canopy-dotmatrix

Decoder and renderer for the dot-matrix films on **[davidluft.com](https://www.davidluft.com/)** — the
"window" at the top of the homepage that looks like a live 64×36 dot-matrix camera feed of an
Upper East Side view, with wind / cars / people read out underneath.

It is not video, and not a canvas video texture. It is a **hand-rolled 6-bit temporal-delta image
format** plus a **per-dot physics renderer**: ~2 MB of text per scene, ~300 KB gzipped, decoded in
JavaScript and painted as 2,304 individually jittering dots.

![The reconstruction running: a decoded 64x36 dot field on the left, engine controls on the right](docs/preview.png)

*The reconstruction in `index.html` — one frame of `sunny-morning` at 64×36 dots, with the engine's
parameters exposed: density, dot size, saturation, shake, cursor strength, exposure ("focus"), speed,
twelve shapes and twelve reveal styles.*

This repository reconstructs the format and the renderer from the site's *public* client bundle
(`/_next/static/chunks/8503-*.js`, webpack modules `50331` / `9499` / `74370` / `88503`) and its
*public* payloads (`/canopy/*.json`). Nothing private was accessed; no authorisation was bypassed.

```
node tools/fetch-scenes.mjs                       # pull the public payloads into ./data
node tools/render-frame.mjs data/wild-sunset.json --frame 100 --scale 6 --bg backdrop
python3 -m http.server 8787 && open http://127.0.0.1:8787/   # interactive player
```

---

## The format

One JSON file per scene. Same shape for all five.

| field | meaning |
|---|---|
| `LF`, `playFps` | frame count, frame rate. `playFps` is usually non-integer — it is `LF / sourceDuration`, e.g. `222` frames at `23.9568` ≈ 9.27 s |
| `LC`, `LR` | colour/luma field size — `64 × 36` |
| `MCOLS`, `MROWS` | native mosaic size — `128 × 72` (the dimensions of `CITYC`) |
| `enc` | `"delta1"` — temporal delta encoding |
| `LUMA` | `LF × LC × LR` characters, 6-bit luminance |
| `COLF` | `LF × LC × LR × 3` characters, 6-bit RGB chroma |
| `CITYC` | `MCOLS × MROWS × 3` characters, a static colour field (fallback path; unused while `COLF` is present) |
| `source` | provenance label, e.g. `"footage/sunny-morning.mov"` (the `.mov` is not served) |

**Quantisation.** Every sample is 6 bits (0–63), mapped onto a custom 64-character alphabet:

```
ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/
```

Same character set as base64, different index order, so a generic base64 decoder gives garbage.

**Delta encoding.** `value[i] = (value[i - stride] + digit[i]) mod 64`, where `stride` is exactly one
whole frame — `LR*LC` for `LUMA`, `LR*LC*3` for `COLF`. In other words each sample is the difference
against **the same pixel in the previous frame**; the first frame is absolute. This is why the format
is small: measured mean frame-to-frame difference is 0.57–0.99 per channel out of 255, so almost all
digits are `0` or the single-step neighbours, and gzip collapses them.

**Sampling.** `sx = u*(LC-1)`, `sy = v*(LR-1)`, bilinear — implemented in `luminance()` / `colorAt()`.

Measured, per scene:

| scene | frames | JSON | gzip −9 | mean frame Δ (/255) | loop seam Δ (/255) |
|---|---|---|---|---|---|
| sunny-morning | 204 | 1.79 MB | 317 KB | 0.99 | 27.0 |
| cloudy-afternoon | 219 | 1.95 MB | 313 KB | 0.86 | 16.8 |
| sunny-afternoon | 196 | 1.75 MB | 266 KB | 0.73 | 16.7 |
| wild-sunset | 222 | 1.98 MB | 295 KB | 0.71 | 11.4 |
| warm-sunset | 220 | 1.96 MB | 249 KB | 0.57 | 10.2 |

The clips do **not** loop cleanly (seam difference is 10–27/255), so the engine manufactures
seamlessness: `g = min(0.4*LF, max(12, playFps))`, the playhead wraps at `LF - g`, and the last `g`
frames are cross-dissolved against the first `g` at matched phase (`T` branch in `frame()`).

## The renderer

```
playhead += dt * playFps * speed;  playhead %= LF - g
A = floor(playhead); k = frac;  F = A % LF;  R = (A+1) % LF
if playhead < g:  also fetch the tail frame at the same phase, blend by T = smoothstep(playhead/g)

for each dot (x, y):
    u, v    = crop-normalised coordinate
    luma    = mix(bilinear(LUMA, F), bilinear(LUMA, R), k)
    motion  = |luma - luma(previous frame pair)|        <- brightness *change*, not brightness
    jitter  = 0.45 * clamp(14*(motion - focus)) * D * shake * valueNoise(x, y + 3.1t)
    radius  = 0.5 * D * size * (1 + 0.6 * g * motionSize)
    trail   = cursor proximity, decaying (cursorFalloff: wake)
    colour  = bilinear(COLF), pushed away from its mean by `sat`
then bucket-sort by radius (64 buckets) and fill largest-first
```

Consequences worth noticing on the live site:

- **Motion comes from temporal difference**, so leaves shimmer while buildings stay pinned. `subjectFocus`
  is an adaptive "auto-exposure" threshold on that difference, smoothed into `camLevel`.
- **The cursor is a light source**: `cursorEffect: tint` blends towards 240-grey, or `grow` inflates the
  dot, with a wake that decays at `1 - 3dt`.
- **Reveal** on scene change: ripple / bloom / fade / focus (with a CSS `blur()` pull) / luma / shimmer /
  grow / radial / square / scan / diagonal / random. `prefers-reduced-motion` forces `fade` and quarters
  the jitter.
- **Scene changes** prefetch the next payload, then transition with a canvas-generated mask (600 ms).
- **The readout is not live.** `*.metrics.json` carries `wind.values[]`, `cars[]`, `peds[]` aligned to
  frame numbers, interpolated against the same playhead (`windSmoothing: 0.04`, rounded to 1 mph), and the
  timestamp is a constant per scene (`2026-07-03T20:30` for `wild-sunset`). It is footage annotation
  presented as live telemetry.
- **Battery care**: `IntersectionObserver` + `visibilitychange` stop the RAF loop, DPR capped at 3.

## Files

| path | what |
|---|---|
| `src/canopy.js` | the engine — decode, grid build, per-dot physics, canvas draw. Also runs in Node (guarded `matchMedia` / `requestAnimationFrame`) |
| `index.html` | interactive player: 5 scenes, Backdrop, Pause, plus density / size / sat / shake / cursor / focus / speed, 12 shapes, 12 reveals. `→`/`←` switch scenes, right-click replays the reveal |
| `tools/fetch-scenes.mjs` | downloads the public payloads into `data/` (git-ignored, see *Notice*) |
| `tools/render-frame.mjs` | zero-dependency PNG renderer; renders **through the real engine** with a small software rasterizer, so output matches the browser. `--sheet 8` makes a contact sheet |
| `tools/export-gif.py` | optional: Pillow-based GIF/contact-sheet export of a whole scene |
| `data/` | populated by `fetch-scenes.mjs` — deliberately not committed |

## Verification

- Decoder and renderer were checked against the live page: same frame, same grid, same colours
  (Python decoder, Node renderer, and a screenshot of the site all agree dot for dot).
- All five scenes decode end to end (`tools/export-gif.py` renders every scene; contact sheets are 8
  evenly-spaced frames).
- The loop-blend branch is exercised by seeking near `LF - g`.

### One gotcha, if you re-derive this yourself

The site's own lookup tables are keyed by **ASCII code** (`h[ch.charCodeAt(i)]`), because after decoding
it re-encodes values back into characters. If you keep decoded samples as plain numbers `0..63` and index
that table directly, you silently read the wrong slots: the frame turns into a black field with random
primaries. Either keep the string round-trip or use plain arithmetic (`value / 63`) — this repo does the
latter.

## Not implemented

- `cropRows` / `cropCols` interaction, the fixed-pixel `fit: none` mode, `colfConst` (unused by the
  current payloads), and the mask-based scene transition (the demo replays a `reveal` instead).
- The **authoring** side. The encoder that turned `.mov` footage into these JSONs is not on the server:
  ffmpeg arguments, whether quantisation is dithered, and the language it was written in are unknown.
  How `wind` / `cars` / `peds` were produced (estimation vs. hand annotation) is also unknown.

## Notice

The engine reconstruction, tools and player here are MIT licensed (see `LICENSE`).

The **payloads are not ours**: `/canopy/*.json` encodes footage shot by David Luft, the site design is
his work, and the scene names/palettes/timestamps are his content. `tools/fetch-scenes.mjs` downloads
them for local study and `data/` is git-ignored on purpose — please do not republish the payloads,
the full clips or exported GIFs. The single player screenshot in `docs/preview.png` exists only to
document what this project does, and is credited here to the same author. If you find this useful, credit [David Luft](https://www.davidluft.com/).

This is an independent, unaffiliated study of public client-side code for documentation and learning.
No authentication was bypassed and no non-public endpoint was touched.

## How it was produced

Chrome DevTools Protocol observation of a page load (asset inventory, script capture), static reading of
the exported webpack chunks, then differential testing: a Python decoder, a Node renderer and browser
screenshots compared dot by dot until they agreed.

---

## 中文摘要

`davidluft.com` 首页那块点阵窗景不是视频：每个场景一个 JSON，把素材逐帧降采样成 64×36 的 6-bit
亮度 + 色彩场，按**上一帧同位置像素做差分**，再用自定 64 字符表写成文本（单场景约 2 MB，gzip 后约 300 KB）。
运行时在 canvas 里解码、双线性采样，然后每个点单独算抖动、大小、光标拖尾与自适应曝光，按尺寸桶排序绘制；
素材本身首尾不闭环，靠 `frame()` 里的交叉淡化做出循环感。页面上的风速/车辆/行人是从素材逐帧标注的
`*.metrics.json` 插值出来的，不是实时数据。

本仓库是 MIT 许可的**引擎复现**（`src/canopy.js`）、零依赖渲染器（`tools/render-frame.mjs`）与交互播放器
（`index.html`）。**素材编码产物属于 David Luft，不随仓库分发**（`data/` 已被 git 忽略，用
`tools/fetch-scenes.mjs` 本地拉取，仅供研究）。
