# 05 Live2D 表情管线——从 model_dict.json 到 LLM 输出的标记回路

## 角色定位

虚拟主播"会做表情"的秘密是一条双向文本回路：把模型配置里的情绪表注入 LLM 系统提示词，再把 LLM 回复中的情绪标记还原成表情索引交给前端。枢纽是 `Live2dModel`（live2d_model.py）——类注释钉版职责边界：只准备和存储信息，**不负责**发送 payload（live2d_model.py:5-7），是纯数据装配器。反向提取端是 `agent/transformers.py` 的 `actions_extractor` 装饰器（transformers.py:58），把句中 `[joy]` 标记变成 `Actions.expressions`。两端合起来：Live2D 表情控制完全没用 function call，只是一份进了系统提示词的"词汇表"加一个字符串扫描器。

## 内部结构

`Live2dModel` 构造时按模型名查仓根 `model_dict.json`（默认路径即参数缺省，live2d_model.py:29）。`set_model` 三步装配（:35-53）：`_lookup_model_info` 线性遍历按 name 匹配（:130-132），查无抛 `KeyError`（:134-138）；`emotionMap` 键小写成 `emo_map`（:48-50）；拼出 `emo_str`——`" ".join([f"[{key}]," ...])`，示例 `"[fear], [anger], ..."`（:51-53）。仓根 `model_dict.json` 只内置 mao_pro（model_dict.json:3），其 `emotionMap` 是 8 情绪→4 表情索引的多对一压缩（:11-20）：neutral→0、anger/disgust→2、fear/sadness→1、joy/smirk/surprise→3。读取配置的 `_load_file_content`（live2d_model.py:55-82）走 `utf-8 → utf-8-sig → gbk → gb2312 → ascii` 五级编码链（:58-65），全败再 chardet 探测（:69-76）。提取侧 `extract_emotion` 是手写扫描器（:146-172）：文本先 `lower()`（:158），逐字符找 `[` 比对情绪键前缀，命中收集索引；`remove_emotion_keywords`（:174-194）反向剥除标记。

## 外部连接

管线两端各挂在 `service_context.py` 与 agent 流水线上。`init_live2d` 实例化 `Live2dModel(live2d_model_name)`（service_context.py:317），`init_agent` 收下 `persona_prompt`（:298-302）进入 `construct_system_prompt`：遍历 `system_config.tool_prompts`，跳过群聊与主动发言提示（:447-451），逐项 `prompt_loader.load_util` 读 `prompts/utils/` 下 txt（:455；prompt_loader.py:67-74）；命中 `live2d_expression_prompt` 时执行关键替换 `prompt_content.replace("[<insert_emomap_keys>]", self.live2d_model.emo_str)`（:457-459），整段追加到 persona 后（:465）。模板第 5 行是占位符行 `- [<insert_emomap_keys>]`，第 14 行约束"只能用列出的关键词、必须带 `[]`"；启用由 `conf.ZH.default.yaml:14` 的 `tool_prompts` 控制。反向端 `actions_extractor(self._live2d_model)` 装在 basic_memory_agent.py:588（letta_agent.py:43 同款），产物 `Actions` 随 `SentenceOutput.actions` 送 websocket（output_types.py:59-63）。**重要勘误**：`PERSONA_PROMPT_DIR`（prompt_loader.py:8）指向不存在的 `prompts/persona/`，`load_persona`（:57-64）零调用方=死代码；persona 实际走角色卡 YAML 的 `persona_prompt` 字段（`characters/zh_米粒.yaml:7`，定义在 config_manager/character.py:22）。另注 `prompt_loader._load_file_content`（:12-54）与 live2d_model 是两份同源复制。

## 数据流

正向注入流：`model_dict.json` 的 `emotionMap` → `set_model` 小写化成 `emo_map` → 拼成 `emo_str` → 替换模板第 5 行占位符 → 追加进系统提示词 → LLM "学会"这套词汇。反向提取流：LLM 流式输出 → `sentence_divider`（transformers.py:12-55）把 token 流切成带标签句子 → `actions_extractor`（:58-100）对每句判断：不含 think 等 START/END 标签态时（:82-85）调 `extract_emotion` 扫出表情索引写入 `actions.expressions`（:86-88）→ `tts_filter` 组装 `SentenceOutput(display_text, tts_text, actions)`（:204-208）→ 前端按索引切表情、TTS 念干净文本。一次完整往返：系统提示词含 `[neutral], [anger], ... [surprise],`，模型回复 `"今天好开心呀[joy]我们一起玩吧"` → 扫描器命中 `[joy]` → expressions=[3] → 前端切 mao_pro 3 号表情，字幕语音拿无标记文本。

## 设计决策

**为什么是文本标记而非 function call**：标记内嵌流式输出，逐句提取逐句播放，不等工具调用回合结束；对任意 LLM 后端零适配成本——代价是依赖提示词约束（模板第 14 行），模型不守规矩只能靠扫描器容错。**小写化双向保险**：配置键小写化（live2d_model.py:48-50）+ 提取时 `lower()`（:158），`[Joy]`/`[JOY]` 都能命中。**8 情绪对 4 表情的多对一压缩**：mao_pro 只有 4 个表情槽，语义粒度在模型资产侧被截断，换模型时最易踩的预期差。**五级编码兜底链是中文社区踩坑产物**：Live2D 模型配置多出自中日创作者，GBK JSON 并不罕见（:58-76）；`utf-8-sig` 单列为剥 BOM。**两份同源 `_load_file_content`**：prompt_loader 与 live2d_model 各持一份，修编码 bug 须两处同改。**手写扫描器而非正则**：`extract_emotion` 逐字符推进对每个 `[` 试键前缀（:160-171），直白且能处理一行多标记。

## 新人提示

1. 换 Live2D 模型三件套：模型文件放 `frontend/public/live2d-models/`、`model_dict.json` 加条目、`emotionMap` 键值与模型 `.model3.json` 实际表情数对齐——索引超界前端静默失败。
2. `emo_str` 每键带尾逗号（`f"[{key}],"`），替换是纯字符串 `replace`，占位符 `[<insert_emomap_keys>]` 须逐字一致（live2d_expression_prompt.txt:5）。
3. 表情提取只对无标签态句子生效（transformers.py:82-85），think 标签句内 `[joy]` 不触发表情——排查"表情不生效"先看句子是否被 think 包裹。
4. 别找 `prompts/persona/` 目录：它不存在，`load_persona` 是死代码；改人设编辑角色卡 YAML 的 `persona_prompt` 字段。
5. 模板第 14 行 "explicity" 是上游拼写错误（应为 explicitly）。
