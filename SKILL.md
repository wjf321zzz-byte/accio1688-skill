---
name: accio1688
description: 通过本机 Accio Desktop 本地代理与 accio-mcp-cli 调用 1688 商家后台第一方数据接口，支持查询流量趋势、流量概览、热销商品榜、单日及多日翻页询盘明细（含买家 Base64 ID 解码）。触发词：1688取数、拉取1688询盘、1688流量趋势、accio1688、1688店铺数据。
---

# accio1688 — 1688 商家数据本地调用技能

本技能支持在 **Codex、Antigravity、Claude Code、Cursor** 等桌面端智能体中直接调用 **Accio 的 1688 第一方数据接口**，通过本机 **Accio Desktop** 本地网关（`localhost:4097`）与官方 `accio-mcp-cli` 批量取数，**无需手填 Cookie/AK，且命令行取数过程不消耗 Accio 积分**。

## 前置条件

1. 本机已安装并正在运行 **Accio Desktop**（Windows 下 `Accio.exe` 运行中，本地代理端口 `4097` 处于监听状态）。
2. 已在 Accio Desktop 中完成 **1688 店铺授权**（`connectors/data/ali1688/state.json` 中存在 `status == "connected"` 的店铺）。
3. 本机已安装 Python 3.8+ 与 Node.js。

## 快速命令

```bash
# 近 7 天流量趋势
python scripts/accio1688.py traffic-trend 7

# 昨日全店流量概览
python scripts/accio1688.py traffic-overview

# 优秀商品榜（uv / payAmt / payNewByrCnt / itemMultiByrCnt）
python scripts/accio1688.py top-offer uv

# 拉取指定日期全部询盘（自动翻页并解码买家名）
python scripts/accio1688.py inquiry 20261207

# 拉取最近 N 天全部询盘并保存为 JSON
python scripts/accio1688.py inquiry-range 7 --out inquiries_7d.json

# 调用任意 ali1688-mcp-server 工具
python scripts/accio1688.py call get_channel_traffic '{"query_date":"2026-12-07"}'

# 搜索可用工具
python scripts/accio1688.py search 流量
```

## 接口特性与注意事项

- `inquiry_data_batch_query` 仅支持按单日（`ds=yyyyMMdd`）查询，最长保留近 **180 天** 数据；拉取多日时需逐日循环并处理 `hasMore` / `nextCursor` 分页。
- 长对话可能分段返回，需按 `idx` 与 `dialogueOffset` 拼接。
- 买家名原始格式为 `LOGINID_<base64>_LOGINID`，脚本的 `inquiry-range` 会自动解码。
- 所有凭证均由本机 Accio Desktop 自身维护，本脚本仅在本机进程环境变量中传递，不会上传或持久化任何敏感信息。
