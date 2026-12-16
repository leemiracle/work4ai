# 01 · agent_reach/cli.py — 命令入口与分发

## 角色定位

cli.py（1743 行）是整个 Agent-Reach 的唯一用户入口：pyproject 注册的 console script `agent-reach` 直接落到这里的 `main()`（cli.py:47）。所有子命令——安装、配置、体检、skill 管理——的参数解析、分发与输出都在此文件完成。它不实现业务逻辑，而是把请求路由到 config/doctor/cookie_extract/channels 等模块，是典型的"薄入口厚服务"结构。

## 内部结构

入口用 **argparse**（cli.py:50 构造 `ArgumentParser`，注意不是 typer/click），`add_parser` 注册 10 个子命令（cli.py:59-117）：setup(交互向导)、install(一键安装)、configure(配置/浏览器提取)、doctor(体检)、uninstall、skill、format、check-update、watch(定时巡检)、version。

每个子命令对应一个 `_cmd_*` 处理器：`_cmd_install`（cli.py:155）、`_cmd_configure`（cli.py:1017）、`_cmd_doctor`（cli.py:1419）等。install 内部又拆出按渠道的依赖安装器 `_install_xiaoyuzhou_deps`/`_install_twitter_deps`/`_install_xhs_deps`/`_install_reddit_deps`/`_install_bili_deps`/`_install_weibo_deps`/`_install_wechat_deps`（cli.py:611-793）与 mcporter 安装器（cli.py:912）。skill 子命令的实现在 `_install_skill`（cli.py:323）与 `_uninstall_skill`（cli.py:421）。文件尾部 `if __name__ == "__main__"`（cli.py:1742）支持 `python -m` 直跑。

## 外部连接

依赖关系几乎全部**延迟 import**：`_cmd_install` 里才 `from agent_reach.config import Config`（cli.py:158）与 `from agent_reach.doctor import check_all, format_report`（cli.py:159）；configure 路径才引 `cookie_extract.configure_from_browser`（cli.py:259、1026）；format 才引 `format_xhs_result`（cli.py:468）。外部系统上它还负责引导 `xpzouying/xiaohongshu-mcp` Docker 容器（cli.py:1248 的 `docker run -p 18060:18060` 提示）。

## 数据流

一次 `agent-reach configure twitter-cookies "..."` 的路径：main() 解析子命令 → `_cmd_configure`（cli.py:1017）→ 延迟加载 Config（cli.py:1020）→ `_parse_twitter_cookie_input`（cli.py:1124）解析输入 → `config.set()` 写 `~/.agent-reach/config.yaml`。`--from-browser` 则转给 `configure_from_browser`（cli.py:1026）。doctor 路径：`_cmd_doctor`（cli.py:1419）→ `check_all(config)` → `format_report` 渲染红绿清单。

## 设计决策

三个值得学的决策：① **函数体内延迟 import** 换冷启动速度——`--help`/version 等轻命令不加载 YAML/网络栈；② **安装器按渠道拆函数**而非一个大 if-else，新渠道接入只加一个 `_install_xxx_deps`；③ **勘误警示**：llms.txt:13 与 test.sh:58-62 仍在调用已删除的 `agent-reach read`/`search-*` 子命令——上一个 API 时代的遗物，真实命令面以 cli.py:59-117 为准（CLAUDE.md:6 的 1.3.0 也落后于 pyproject 的 1.4.0）。

## 新人提示

读这个文件从 cli.py:59-117 的子命令表开始建立全局图，再按需跳转 `_cmd_*`。改命令行为时注意：新增子命令要同时更新 main() 注册与（如果对外）llms.txt——本仓就是没同步才留下历史遗留。测试入口在 tests/test_cli.py 与 test.sh（后者已过期，勿作真相来源）。
