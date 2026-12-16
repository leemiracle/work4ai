# 精讲 cloakbrowser/human/__init__.py —— 拟人层与 #110 隐身修复

## 角色定位

本文件（2658 行，Python 侧最大）是 humanize=True 时的行为拟人层总线：把 Bezier 鼠标轨迹、拟人键入、平滑滚动注入 Playwright 对象，并承载 issue #110 隐身修复——DOM 判定改走 CDP 隔离世界，shift 符号键入改走 `Input.dispatchKeyEvent`（docstring __init__.py:6-9）。入口 `patch_page` __init__.py:829、`patch_context` __init__.py:1706、`patch_browser` __init__.py:1723（async 版 1752/2620/2637），由 browser.py:149 的 humanize 接线调用。

## 内部结构

- `_SyncIsolatedWorld` __init__.py:60（异步孪生 __init__.py:130）：`_create_world` __init__.py:80 先 `Page.getFrameTree` 取 frame id 再 `Page.createIsolatedWorld`；参数名 `grantUniveralAccess` __init__.py:87 少个 s——CDP 协议本身的著名拼写，照抄才有效。`evaluate` __init__.py:92 以 `Runtime.evaluate`+contextId 求值，重试一次自愈过期上下文；`invalidate` __init__.py:121 标脏。
- `_CursorState` __init__.py:202：`__slots__` 存 x/y/initialized，维持跨动作光标轨迹。
- 隐身 DOM 判定四件套：`_is_input_element` __init__.py:215、`_is_selector_focused` __init__.py:284（async 版 __init__.py:250/313）——先取 `page._stealth_world` __init__.py:217 走隔离世界，CDP 不可用才回落 `page.evaluate`（__init__.py:234 注释明言 detectable）。
- Locator 类级补丁 `_patch_locator_class_sync` __init__.py:349（async __init__.py:585）：从 `playwright.sync_api._generated` 导入 Locator __init__.py:356，缓存 15 个原方法整体替换 __init__.py:560-575；以 `hasattr(self.page,'_original')` __init__.py:377 区分拟人页，非拟人页回落原生；模块旗标保证只打一次。
- `patch_page` __init__.py:829：`originals` 容器存 17 个原生方法 __init__.py:831-849；page 挂 `_original`/`_human_cfg`/`_human_cursor` __init__.py:851；try/except 建隔离世界 __init__.py:856-864（失败仅 debug 降级）；替换 click/hover/type/fill/press 等 __init__.py:1107-1119；子帧补丁 __init__.py:1121、ElementHandle 补丁 __init__.py:1124；结尾初始化光标 __init__.py:1126 防可见跳变。

## 外部连接

上游同包：`.config`（HumanConfig/merge_config/rand/sleep_ms）__init__.py:22-23、`.mouse`/`.keyboard`/`.scroll` 两侧 __init__.py:24-29、`.actionability` 异常+检查表 __init__.py:30-41。下游：browser.py:145-149 humanize 接线。keyboard.py 是 shift 修复执行者：`SHIFT_SYMBOLS` keyboard.py:23、物理键码表 keyboard.py:37、`human_type` 按 cdp_session 分流 keyboard.py:99、`_type_shift_symbol` 双路径 keyboard.py:123。测试守护：tests/test_stealth_reproduction_110.py 用 issue 原始检测脚本回归（zero detections，:15）、tests/test_stealth_unit.py 单测隐身件、test_humanize_unit/test_human_visual 双版本。

## 数据流

以 `_human_click` __init__.py:896 为例：非 force 先 `ensure_actionable` __init__.py:908 → 可配置 idle 微动 → `scroll_to_element` 滚入视野并更新光标 → `_is_input_element` 隔离世界判定 → 滚动过则 `ensure_stable` → `click_target` 选点 → `check_pointer_events` → `human_move`+`human_click` 贝塞尔落点。键入链：`_human_fill` __init__.py:1007 全选+退格清场 __init__.py:1021 后 `human_type(..., cdp_session=...)` __init__.py:1025——shift 符号走 CDP keyDown/keyUp（modifiers:8=Shift，keyboard.py:146）。导航后 `_human_goto` __init__.py:889-894 作废隔离世界。传播链 patch_browser→patch_context→patch_page；新建对象由包装过的 new_context/new_page 与事件钩 __init__.py:1710 自动补，已有页共享一个 cursor、后开页各自新建 __init__.py:1707-1717。

## 设计决策

1. **隔离世界为何必要**：`page.evaluate` 在主世界执行，留下 `eval at evaluate :302:` 栈帧并触发反检测站预埋的 querySelector 猴子补丁（#110 检测向量）；`Page.createIsolatedWorld` 开独立上下文，判定对页面不可见且栈干净。导航作废 contextId，故 goto 后 invalidate+下次自动重建，省 CDP 往返。
2. **shift 符号为何走 Input.dispatchKeyEvent**：回落路径 `insertText`+合成 KeyboardEvent（keyboard.py:166-181）`isTrusted=false` 且带 evaluate 栈帧，一眼假；CDP 事件浏览器级注入、isTrusted=true，还带真实物理键语义（`!`→Digit1，keyboard.py:38）。
3. **类级 Locator 补丁而非实例级**：Locator 由用户随手创建无法枚举，打类上一次全覆盖；`page._original` 存在性让同进程混用拟人/原生浏览器不串扰。
4. **分层防御**：page 实例、子 Frame、ElementHandle、Locator 四层全打，绕过任一层仍走拟人路径。
5. 失败降级不崩溃：CDP 建不起来时 stealth=None、判定回落 evaluate __init__.py:860-864，功能保住只损失隐身性。

## 新人提示

- `grantUniveralAccess` 不是本仓笔误，是 CDP 协议字段名，改"对"反而静默失效。
- 隔离世界求值重试一次后返回 None（__init__.py:104-118），调用方拿 False 走 fallback，别期望抛异常。
- cursor 语义：同 context 已存在页共享轨迹，新开页独立——多点交互统计时注意。
- 任务书行号核实全命中；一处补充：任务书只说判定"对猴子补丁不可见"，源码注释还给了第二层理由——`Error.stack` 栈帧也干净（__init__.py:62-66），合起来才是 #110 修复全貌。

<!-- chars: 3500 -->
