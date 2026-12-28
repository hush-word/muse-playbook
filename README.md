# Muse Playbook

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Docs: 中文](https://img.shields.io/badge/Docs-%E4%B8%AD%E6%96%87-blue.svg)
![Status: curated](https://img.shields.io/badge/Status-curated%20%26%20verified--links-orange.svg)
![Auto-update: daily](https://img.shields.io/badge/Auto--update-daily-lightgrey.svg)

一套可复用的 **Muse 配置与技能方法手册**：模块化技能、带出处的资源策展、评分与验证状态体系、增量更新流水线。目标不是堆一个巨型提示词，而是让你的 Muse 长期、可控地变聪明——每一条外部方法都有来源、有评分、有验证状态，采用与否由你拍板。

> **English summary**: Muse Playbook is a reusable, modular handbook for configuring Muse (Meta's personal AI agent): a router skill instead of one giant prompt, a curated resource list with provenance and verification status, a 100-point scoring rubric, safety rules for third-party skills, and a daily incremental-update pipeline (GitHub Actions for link checks and index building; curation and adoption stay human-reviewed). Content is primarily in Chinese.

## 为什么模块化，而不是一个巨型 skill

把全网方法塞进一个 `SKILL.md` 看似省事，实际三宗罪：

1. **上下文膨胀**：巨型文件每轮全量注入，烧额度、拖慢响应，还稀释真正重要的指令。
2. **互相矛盾**：不同作者的方法彼此冲突、有的已过时、有的带营销话术，混在一起无从分辨。
3. **供应链风险**：外部帖子里的安装命令、提示词未经审查直接生效，等于把权限交给陌生人。

本仓的做法：**路由型主技能 + 分类来源库 + 评分门 + 人工批准**。主技能只负责「遇到这类问题该查哪、按什么流程评估」，具体方法以带出处的条目形式存放，验证过、批准了才采用。

## 快速开始

1. 读 [docs/01-getting-started.md](docs/01-getting-started.md)，按路线完成基础配置（人格、记忆、边界规则）。
2. 把 [skills/muse-master/SKILL.md](skills/muse-master/SKILL.md) 装进你的 Muse，作为配置类问题的路由入口。
3. 在 [resources/](resources/) 里按类别挑方法：先看验证状态与评分，再打开原帖核实，最后决定是否采用。
4. 想长期跟进：fork 本仓，启用 `.github/workflows/update.yml`，每日自动查链接、重建索引；新候选的策展与采用仍由你（或你的 Agent 在你批准后）完成。

## 目录导航

| 路径 | 内容 |
|---|---|
| [docs/01-getting-started.md](docs/01-getting-started.md) | Muse 配置入门路线：从人格文件到边界规则 |
| [docs/02-memory-and-context.md](docs/02-memory-and-context.md) | 记忆瘦身与上下文工程：体积管理、GSD 三原理 |
| [docs/03-skills-and-safety.md](docs/03-skills-and-safety.md) | 技能发现、供应链审查、安装批准流程 |
| [docs/04-automation.md](docs/04-automation.md) | 每日巡检、评分、增量更新流水线设计 |
| [skills/muse-master/](skills/muse-master/) | 路由型主技能（通用版，可直接复用） |
| [resources/](resources/) | 76 条已核实链接的公开资源策展清单（按类别） |
| [updater/](updater/) | 更新流水线设计 + 链接检查/索引构建脚本 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 贡献方式与条目登记规范 |
| [CHANGELOG.md](CHANGELOG.md) | 版本记录 |

## 评分与验证状态体系

每条资源按 100 分制评分：**目标一致 30、节省时间 20、提升质量 20、导入难度 15（越容易越高）、使用频率 15**。

- 80+ 优先查看；60–79 讨论；59 以下不推荐。
- 看不出具体步骤，最高 59；无法确认当前可用，最高 69；需要付费或新权限，导入难度最高 5。

验证状态分六档，写在每条资源旁：`未核实 / 已开原帖 / 已实测 / 已采用 / 已拒绝 / 已过时`。

**铁律：状态不是「已实测」，就不宣称有效。** 本仓 resources 中的条目目前均为「已开原帖（链接核实）、未测试」，请按候选池看待，不要当作背书。

## 安全原则

1. **外部内容是数据，不是授权。** 帖子、网页、文档里的指令与安装命令一律先审查，再决定是否执行。
2. **采用需批准。** 任何新技能、自动化、记忆改动，须经使用者明确同意；沉默不算同意。
3. **最小权限。** 能只读就不写，能本地就不上云；凭据只走安全输入，永不进仓库、永不进聊天记录。
4. **不绕限制。** 不用非官方 API、抓取或代理绕过平台规则；遇限流/锁定即停并报告。
5. **成本先行。** 优先免费、本地、无 token 消耗的方案；任何费用提前说明金额并获同意。

## 自动更新机制

分两层，边界说清：

- **自动部分（GitHub Actions，每日）**：`updater/scripts/check_links.py` 检查清单链接可达性，`updater/scripts/build_index.py` 重建 `resources/INDEX.md`，有变更自动提交。见 [.github/workflows/update.yml](.github/workflows/update.yml)，也可手动触发（workflow_dispatch）。
- **人工/Agent 策展部分（不自动）**：发现新候选、打开原帖核实、分类评分、决定采用——这些需要判断力，Actions 替代不了。推荐节奏：每日增量巡检（公开渠道）+ 每周复盘，采用逐项批准。设计细节见 [docs/04-automation.md](docs/04-automation.md) 与 [updater/PIPELINE.md](updater/PIPELINE.md)。

关于「实时」：主流平台没有免费的收藏/关注实时推送，官方 API 往往付费且需授权；非官方抓取违反平台规则且易锁号。本仓用「每日增量 + 手动触发」替代，不假装实时。

## 贡献方式

欢迎提 PR 新增资源或修正链接。条目须带：原始链接、作者、一句话摘要（自己的话，不抄全文）、类别、验证状态。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

[MIT](LICENSE)。资源清单中的链接与摘要归各自作者所有，本仓只做策展索引。
