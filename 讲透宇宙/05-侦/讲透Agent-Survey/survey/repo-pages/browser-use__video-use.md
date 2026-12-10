# browser-use/video-use（仓一页）

> ★ 30114 · 深度 B · 图谱 84 节点／128 边 · 知识层 18 页 · 克隆 full
> **一句话定位**：browser-use 组织的对话式视频剪辑技能——素材丢进文件夹，与 Claude Code（或任何 shell agent）对话拿回 final.mp4；仓库只提供注入 agent 的方法论提示词（SKILL.md）与六个执行脚本（helpers/），核心洞察「LLM 从不看视频，它读视频」：常驻词级转录+按需视觉合成图，约 12KB 文本替代朴素抽帧的 45M token 噪音（onboarding/ONBOARDING.md L7-L11）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **「感知表示是 agent 瓶颈」命题的视频侧移植**：browser-use 给 LLM 结构化 DOM 而非截图来操控浏览器，video-use 把同一思想移植到视频（README.md:92）——两个仓共同论证「先设计表示再谈智能」（onboarding/ONBOARDING.md L11）。
- **提示词为主体、代码是执行器**：全仓 Python 约 2250 行，文档体量更大；SKILL.md 7 条原则+12 条硬规则+EDL 契约+反模式预先钉死失败模式——「品味进提示词、正确性进代码」（onboarding/ONBOARDING.md L57）。
- **token 经济学驱动一切表示设计**：pack 的 0.5s 阈值与 timeline_view 的决策点禁令是同一预算约束的产物（README.md:79-90）（onboarding/ONBOARDING.md L61）。
- **软依赖降级样板**：render.py 对 grade.py 的导入包 try/except，失败回落内联 stub（恰是 subtle 预设值）——grade.py 丢失只损失自动调色不阻断渲染（onboarding/ONBOARDING.md L58）。
- **全链只烧一次外部 API**（ElevenLabs Scribe），其余全本地 ffmpeg/Python（onboarding/ONBOARDING.md L17、L33）。

## 2 · 关键机制
- **六段核心链路**：transcribe_batch.py 扫描+4 worker 并发+逐文件缓存跳过→transcribe.py（ffmpeg 抽 mono 16kHz WAV→峰值预检低于 -60 dBFS 拒传→Scribe 上传 diarize+词级时间戳）→pack_transcripts.py 按 ≥0.5s 静音或说话人切换切短语产出 takes_packed.md（token 约为原始 JSON 十分之一）→对话提案等确认→edl.json（契约 SKILL.md:288-305）→render.py 四步固定顺序（onboarding/ONBOARDING.md L24-L31）。
- **render.py 四步（802 行，全仓最重）**：逐段提取（调色+30ms 淡入淡出）→-c copy 无损 concat→单滤镜图合成、字幕殿后→两遍 loudnorm 到 -14 LUFS；四类边界处理：HDR→SDR tone mapping/旋转判定只认 side_data/fps 用 Fraction 归一失败回退 24/多源 EDL 统一取第一源 fps（onboarding/ONBOARDING.md L30、L43）。
- **自评环**：对渲染输出在每个切点 ±1.5s 跑 timeline_view 查跳变/爆音/字幕被盖（SKILL.md:91-97），上限 3 轮（SKILL.md:103）（onboarding/ONBOARDING.md L31）。
- **timeline_view.py（393 行）**：胶片条（帧高 180）+波形带+词标+静音阴影；compute_envelope 用 stdlib wave 手动读 PCM（注释明言避免 librosa 硬依赖）；定位为决策点工具、禁止扫描循环调用（onboarding/ONBOARDING.md L41）。
- **制品幂等性**：transcripts/*.json 是不可变缓存（源不变永不重转写）；takes_packed.md 由 transcripts 幂等派生；edl.json 是剪辑决策单一事实源；其余可由 edl.json+transcripts 重建（onboarding/ONBOARDING.md L51-L53）。
- **manim 技能线**：skills/manim-video/ 是独立 3B1B 风格动画管线，入口 SKILL.md 含 12 主节+7 模式路由表；创意标准=几何先于代数、不透明度三层 1.0/0.4/0.15、每动画后 self.wait() 呼吸感（onboarding/ONBOARDING.md L20、L47）。
- **不打包容**：pyproject.toml `py-modules = []`——脚本按 python helpers/<name>.py 裸调用，注册方式是符号链接整个仓库目录（onboarding/ONBOARDING.md L17、L60）。

## 3 · 已知问题与边界
- **SKILL.md 字幕示例与代码不符**：示例写 MarginV=35，render.py:56 实际 SUB_FORCE_STYLE 为 MarginV=90——代码已升级为平台安全区规则（竖屏平台 UI 盖住底部约 25-30%），文档未同步，以代码为准（onboarding/ONBOARDING.md L62、L82）。
- **manim README 引用已迁移旧路径**：写 skills/creative/manim-video/...，多出 creative/ 一级，照抄必报文件不存在（onboarding/ONBOARDING.md L83）。
- **timeline_view 两处坑**：注释说词标「≥120ms」实际 50ms；--edl 是未实现占位，传入即 sys.exit（onboarding/ONBOARDING.md L84）。
- **工作流实为 8 步非 6 步**：README 流水线图六段，但 SKILL.md:83-104 列了 8 个编号步骤——「六步」是 README 口径（onboarding/ONBOARDING.md L85）。
- **依赖清单含零消费项**：librosa/matplotlib 声明于 pyproject.toml 但零 import，最小安装只需 requests/pillow/numpy+ffmpeg（onboarding/ONBOARDING.md L59）。
- **「约 12KB」是 README 宣传值**（一小时素材量级）非脚本常量；图谱曾称 manim SKILL.md「29 节」，实测 12 主节+16 子节（onboarding/ONBOARDING.md L91-L92）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透browser-use/video-use/onboarding/ONBOARDING.md（8 节，12 层/13 步 tour@43cfc56） |
| 宪法（全仓最重要） | 仓内 SKILL.md（7 原则/12 硬规则/EDL 格式/反模式） |
| 转录/渲染/调色 | 同目录 explain/transcribe.md、render.md、grade.md、pack_transcripts.md |
| 视觉下钻 | 同目录 explain/timeline_view.md |
| manim 线 | 同目录 explain/skill-manim-video.md |
| 章节全貌 | 同目录 deepwiki/（2 Architecture and Pipeline/3 LLM Editing Workflow/4 manim…） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透browser-use/video-use/onboarding/ONBOARDING.md；deepwiki/1-overview.md（头节）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `render.py:56`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
