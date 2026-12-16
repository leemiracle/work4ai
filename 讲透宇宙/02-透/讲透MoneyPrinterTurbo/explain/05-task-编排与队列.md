# 05 · task.py 编排与队列：六阶段流水线、双后端任务管理器与路径安全底座

## 角色定位

这组文件是系统的"中枢神经"：`app/services/task.py`（397 行）把文案→关键词→音频→字幕→素材→成片串成流水线；`app/controllers/manager/` 三件套（base 88 / memory 22 / redis 65 行）提供线程级并发与排队；`app/services/state.py`（168 行）是任务状态内存/Redis 双实现；`app/utils/file_security.py`（35 行）是路径穿越防线。

## 内部结构

task.py 的 `start()`（task.py:250）是显式状态机：每阶段完成即 `sm.state.update_task` 推进进度（5→10→20→30→40→50→100）。六阶段独立可测：generate_script（task.py:16，已传文案跳过 LLM）、generate_terms（task.py:38，字符串按中英文逗号切分 task.py:47）、save_script_data（task.py:63，落 script.json）、generate_audio（task.py:75，custom_audio_file 存在则直用并返回 `sub_maker=None` task.py:119-126）、generate_subtitle（task.py:128，edge 失败 fallback whisper task.py:149-156）、get_video_materials（task.py:166，local 走 preprocess_video，否则按 `audio_duration * video_count` 预算下载 task.py:187）、generate_final_videos（task.py:199，video_count>1 强制 random 拼接 task.py:204-206）。`stop_at` 有五档分支（task.py:262/278/296/310/329），但 API 只暴露三档——v1/video.py 三入口硬编码 `stop_at="video"/"subtitle"/"audio"`（v1/video.py:119/126/133），script/terms/materials 只能进程内直调。

队列是模板方法模式：`TaskManager`（base_manager.py:11）持 `threading.Lock`（L16）、`max_concurrent_tasks`（L13，controller 默认 5）、`max_queued_tasks`（L14，默认 100）。`add_task`（L22-44）锁内判断：并发未满直接起线程（L46-50）；并发满则入队，队列也满抛 `TaskQueueFullError`（L7）——注释点明是防匿名接口堆积任务耗尽内存或打爆第三方 API（L31-32）。`task_done`（L72-75）在 finally 减计数并补位。子类只实现五个队列原语：memory 用 `queue.Queue(maxsize)`（memory_manager.py:9）；redis 把队列实体化为 `task_queue` 列表（redis_manager.py:27），入队 `rpush` JSON（L41）、出队 `lpop`（L44），函数序列化为名字、经 `FUNC_MAP` 白名单还原（L10-13、L48）——跨进程反序列化只放行 `start` 一个入口，干净的防注入设计。

state.py 双实现：`MemoryState` 用 dict 整条覆盖（state.py:46-51）；`RedisState` 逐字段 hset 写 `str(value)`（L111-119）、读回用 `ast.literal_eval` 还原（L135-152），SCAN 分页按批次起始索引切片（L80-85）。file_security 的 `resolve_path_within_directory`（file_security.py:4）：两侧 `realpath`（L17、L22）→ `commonpath` 判归属（L24，Windows 跨盘符 ValueError 也算越界 L25-27）→ 可选 `require_file`（L32）。

## 外部连接

三个 POST 端点汇入 `create_task`（v1/video.py:136-164）：生成 uuid → 先写一条任务状态（L149）→ `task_manager.add_task(tm.start, ...)`（L150）→ 队列满删状态并抛 429（L153-160）。查询侧：GET /tasks 分页（L166-176）、GET /tasks/{task_id} 转产物 URI（L90-112）、DELETE 连目录 `rmtree`（L224）。file_security 的消费方还有 /stream（L337-341）与 /download（L380-390）产物端点（限 tasks 目录）。task.py 末段可选 TikTok/Instagram 发帖（L358-371）。

## 数据流

POST /videos → create_task 出 task_id → add_task（起线程/排队/429）→ 工作线程跑 `tm.start` → 各阶段产物落 `storage/tasks/{task_id}/` → 每阶段 update_task 写进度 → 轮询 GET /tasks/{task_id} 拿 URI → /stream（Range 206 分块 L342-375）或 /download 取片；删任务时状态与文件同清（v1/video.py:221-226）。

## 设计决策

1. **五档 stop_at vs 三档 API**：编排能力与 API 面刻意不对齐，只开放有意义的档位。
2. **进程内 threading 而非 Celery**：单机零外部依赖；扩容时同一套接口切 Redis（v1/video.py:50-60），队列与状态一起换后端。
3. **失败即置 FAILED、不抛出**：每阶段失败 `update_task(state=-1)` 后 return（task.py:31、56、105），线程永不向上抛。
4. **commonpath 而非字符串前缀**：覆盖符号链接与 `..`（file_security.py:10-13），前缀判断天然放行 `/safe-evil` 类路径。
5. **404/403 语义区分**：文件不存在 404、越界 403（v1/video.py:86）。

## 新人提示

WebUI 是例外路径：Main.py:1430 直接同步调 `tm.start`，不经过队列与状态机——并发控制只在 API 侧生效。progress 截断到 100（state.py:43-44）；RedisState 全字段 `str()` 存储，新字段含特殊类型要过 L135 转换。`redis_url` 拼接在密码 None 时会生成 `redis://:None@...` 字面量（v1/video.py:48），配 Redis 务必显式给密码。锁内起线程（base_manager.py:28）但计数在线程内才加（L54-55）。状态枚举仅 -1/1/4（const.py:25-27），没有"排队中"态——入队未开跑的任务在 GET 看来就是 progress=0 的 PROCESSING。

## 本篇锚点清单

task.py:16/31/38/47/56/63/75/105/119-126/128/149-156/166/187/199/204-206/250/262/278/296/310/329/358-371；base_manager.py:7/11/13-14/16/22-44/28/31-32/46-50/54-55/72-75；memory_manager.py:9；redis_manager.py:10-13/27/41/44/48；state.py:43-44/46-51/80-85/111-119/135-152；file_security.py:4/10-13/17/22/24-27/32；v1/video.py:48/50-60/86/90-112/119/126/133/136-164/153-160/166-176/221-226/337-341/342-375/380-390；Main.py:1430；const.py:25-27
