# 增量更新流水线

设计说明见 [../docs/04-automation.md](../docs/04-automation.md)。本文件只记仓库侧的机械部分。

## 自动部分（GitHub Actions，每日）

`.github/workflows/update.yml`：

1. `scripts/check_links.py`：扫描 `resources/` 与 `docs/` 中 Markdown 的 http(s) 链接，
   逐个发 HEAD（失败再 GET）请求，输出 `updater/link-report.md`（可达/重定向/失效/超时）。
   只用 Python 标准库；对社交平台链接只做可达性判断，不抓取内容。
2. `scripts/build_index.py`：扫描 `resources/*.md` 的条目表，生成 `resources/INDEX.md`
   （按文件与类别汇总条目数与链接）。
3. 有变更自动提交。权限最小化：`permissions: contents: write`，使用内置 `GITHUB_TOKEN`。
4. 支持 `workflow_dispatch` 手动触发。

本地运行：

```bash
python3 updater/scripts/check_links.py
python3 updater/scripts/build_index.py
```

## 人工/Agent 策展部分（不自动）

发现候选、打开原帖核实、分类评分、决定采用——需要判断力，Actions 替代不了。
产出以提交/PR 形式进入 `resources/`，随后由自动部分维护链接报告与索引。

每条资源的命运：
候选 → 核实 → 分类＋评分 → 登记 → 使用者决定（采用／保留／跳过）
→ 采用才转子 skill／记忆／自动化并实测 → changelog。

## 「实时」的现实边界

- 主流平台没有免费的收藏/关注实时推送；官方 API 读此类数据通常付费且需授权。
- 非官方抓取违反平台规则且易限流/锁号，不做。
- 替代：每日增量 + 手动触发。需要更密的节奏时，先算额度与风险，再决定。

## 入库门

- 只登记公开来源的摘要与链接，不抄全文，不放未核实的安装命令。
- 不放任何个人资料、凭据、私人对话内容；发布前过隐私自检清单。
- 条目格式见 CONTRIBUTING.md。
