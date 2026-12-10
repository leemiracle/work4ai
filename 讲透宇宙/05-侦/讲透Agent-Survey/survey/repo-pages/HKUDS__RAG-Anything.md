# HKUDS/RAG-Anything（仓一页）

> ★ 24507 · 深度 B · 图谱 751 节点／1332 边 · 知识层 66 页 · 克隆 symlink
> **一句话定位**：HKUDS 开源的多模态文档 RAG 框架（v1.4.5，「基于 LightRAG 的 All-in-One 多模态 RAG」）——补齐 LightRAG 前半段：任意格式文档（PDF/Office/图片/HTML/音频/视频）→多模态内容块→VLM 描述→LightRAG 知识图谱，实现模态感知检索。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **与 LightRAG 的分工关系清晰可学**：LightRAG 是检索与图谱引擎，RAG-Anything 是多模态摄入层，依赖严格单向并锁定 `lightrag-hku<1.5`——「LightRAG 的多模态前置放大器」，图谱与检索全复用只补文档理解一段（onboarding/ONBOARDING.md L83）
- **五阶段主线一图流**：文档解析→多模态内容处理→分析引擎→知识图谱索引→模态感知检索（onboarding/ONBOARDING.md L7）
- **重依赖仓的工程护栏完整**：核心依赖仅 4 项+七组可选依赖 try/except ImportError 特性门控，`globals()` 检查动态扩展 `__all__`——轻量安装也能跑通主链路（onboarding/ONBOARDING.md L9、L51-52）
- **三层并发模型显式相乘**：解析 worker × `max_parallel_insert` × `llm_model_max_async` 独立且相乘，视频场景达 `max_parallel_insert²`——调参须三层一起看（onboarding/ONBOARDING.md L58）

## 2 · 关键机制
- **三 Mixin 组合主类**：`@dataclass class RAGAnything(QueryMixin, ProcessorMixin, BatchMixin)`（`raganything.py:63-64`）——查询/处理/批处理三能力线拼进一具躯壳；初始化全程 `asyncio.Lock` 串行化，并发调用者只见「全没初始化/全部就绪」两种快照（explain/01-raganything.md L7、L20）
- **内容指纹缓存**：以内容 SHA-256 指纹+配置键为身份，内容指纹优先于 mtime（`processor.py:73,116`）（onboarding/ONBOARDING.md L30）
- **页码回放**：`replay_chunk_spans`（`utils.py:459`）按 LightRAG 同款 chunk 几何参数回放分块位置映射回源页——几何推导而非文本搜索（onboarding/ONBOARDING.md L33）
- **MinerU 版本门控**：`mineru[core]>=3.4.1,<4`+首不支持主版本 4+最后支持 Python (3,13)，MinerU 4.0 改子命令式 CLI 且只产 Markdown，诊断链由 43 用例钉死（onboarding/ONBOARDING.md L41）
- **模态处理器六继承**：Image/Table/Equation/Generic+Audio（faster-whisper 转写+token 分窗）+Video（双通道：SceneDetect 关键帧交 VLM+音轨 whisper）；video 显式复用 audio 的 whisper——全进程只加载一份 faster-whisper（onboarding/ONBOARDING.md L43；explain/01-raganything.md L18）
- **resilience 熔断用 generation 代数检查**丢弃迟到旧恢复周期结果，动机是 issue #172 网络瞬时故障卡死主流程（onboarding/ONBOARDING.md L47）
- **import 时序红线**：`load_dotenv(".env", override=False)` 在 import lightrag 之前执行——「整理」掉这段顺序会直接弄坏离线部署（explain/01-raganything.md L9）
- **检索白名单**：`aquery_with_multimodal` 对图像路径正则捕获后须过 working_dir/parser_output_dir 白名单校验再 base64 送 VLM；缓存键以文件 sha256 区分同名文件（onboarding/ONBOARDING.md L37）

## 3 · 已知问题与边界
- **omml_extractor 零生产消费者**：573 行单测全绿的 OMML→LaTeX 转换器，包内仅 docstring 自引用（onboarding/ONBOARDING.md L62）
- **issue 模板 LightRAG 残留**：bug_report.yml 仍用「LightRAG Config Used / LightRAG Version」字段，系姊妹仓移植后未改名（onboarding/ONBOARDING.md L63）
- **公网 URL 映射仅 MinerU 路径生效**：`attach_public_media_urls` 全仓唯一调用点在 MineruParser 类内，Docling/PaddleOCR 条目不享受（onboarding/ONBOARDING.md L64）
- **README 中文版缺三节**：缺英文版「Troubleshooting」「Public media URLs」两 H3 与「PaddleOCR Parser」H4，中文用户排障需回看英文版（onboarding/ONBOARDING.md L65）
- **排队语义历史回归点**：旧版提前写状态把 PENDING 文档踢出队列致文本永不分块（已由 test_queued_text_insert 钉死）；离线陷阱=tiktoken 首次联网下载（onboarding/ONBOARDING.md L32、L66-67）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（14 层堆栈+八步数据流） | onboarding/ONBOARDING.md |
| 主类三 Mixin 与装配中枢 | explain/01-raganything.md |
| 解析中枢 parser.py（版本门控） | explain/02-parser.md |
| 韧性与熔断（generation 代数） | explain/05-resilience.md |
| 与 LightRAG 分工关系 | onboarding/ONBOARDING.md 第 8 节 |
| 章节全貌（66 页 wiki） | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/01-raganything.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/HKUDS/RAG-Anything/.understand-anything/meta.json`（145 文件@2cd2b332）。本仓深资产目录无 README.md。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
