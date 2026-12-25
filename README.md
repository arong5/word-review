# 今日单词 · 三步复习

> 把一张英语作业照片，变成三关单词复习；不用账号、不上传词表，记录留在本机。

<sub>Photo → three-stage vocabulary review · local-first · single-file web app</sub>

**作者**：[@arong5](https://github.com/arong5)

**在线演示**：https://arong5.github.io/word-review/?daily=1&list=1（静态版不保存记录） ｜ **产品定义**：[PRODUCT.md](PRODUCT.md) ｜ **形态**：单文件 + 一个 Python 小服务

<p align="center">
  <img src="docs/screenshot-home.png" alt="今日单词首页" width="880">
</p>

## 为什么做

每天晚上做完英语作业，我都想把当天那一页生词再过一遍。市面上的背单词 App 要么让我从头建词库，要么把数据传到云端；我只想「拍一张作业照片 → 当场练三关 → 明天先复习错词」。

这个工具就是按这个动作做的。从 2026-10-09 到 12-11，累计 32 天有真实做题记录。

## 它怎么工作

1. **导入**：拍照 / 拖图片，Tesseract.js 本地 OCR；也可以粘贴文字、载入示例或 `today-words.txt`。
2. **整理**：自动补全释义（dictionaryapi.dev）、按 Group 分组、清洗、打乱。
3. **三关**：单词连线 → 选词填空 → 阅读理解，做完立刻判对错。
4. **错词本**：三关错词跨天累积，第二天先复习它。
5. **记录**：每天一份 JSON + 一行 CSV，可打印错题本。

## 三道关

| 关卡 | 练什么 | 判定 |
|---|---|---|
| 单词连线 | 形义对应 | 左右点选配对，连错立刻标红 |
| 选词填空 | 语境用法 | 从词表抽词挖空，提交后逐题判定 |
| 阅读理解 | 篇章理解 | 生成 / 粘贴短文 + 选择题，提交后给分 |

## 功能清单

- OCR 导入（多图 / 截图）、手动粘贴、示例词表、今日词单
- 词表编辑、自动查词、分组、清洗、打乱
- 三关练习与即时判定
- 阅读理解：本地模板生成，或调用 OpenAI 兼容接口生成更自然的短文
- 错词本（累计 / 按关卡筛选 / 清空）、历史记录、CSV
- 打印、朗读、移动端适配
- 设置里可填 `baseURL` / `apiKey` / `model`，直接对接兼容 OpenAI 的服务

## 技术栈

- 前端：单文件 `index.html`（约 2,630 行、146 KB），原生 JS + CSS，无框架、无构建
- OCR：Tesseract.js 5（CDN）
- 存储：`localStorage`（`wordreview.*` 键）
- 本地服务：Python `http.server`，`POST /api/record` 落盘
- 静态部署：GitHub Pages / Netlify（在线版不保存记录）

## 运行

```bash
python server.py
# 打开 http://127.0.0.1:8765/index.html
```

或双击 `启动应用.cmd`：先探测服务，没起就 `python server.py`，再用 Edge 的 `--app` 模式打开。

## 数据与接口

- `localStorage`：词表、配置、错词本、每日记录
- `POST /api/record`：写入 `records/YYYY-MM-DD.json`，并汇总 `records/all-records.csv`
- `today-words.txt`：当天词表；`更新词单.py 新词.txt` 会同时更新词表、内置默认词和 `词单/` 归档

> API Key 只存在本机 `localStorage`，请求直接发往你填的 `baseURL`，不经过我的服务器。

## 设计决策

- **单文件**：双击就能用，没有 npm、没有构建；代价是可维护性，后面会拆模块。
- **本地优先**：没有账号、没有上传，核心练习不依赖后端。OCR 首次需要加载 CDN 资源；页面已加载后，CDN 不可用也能继续练。
- **数据契约**：`wordreview.*` 键、`api/record` 接口、`today-words.txt` 解析规则保持稳定，换 UI 不破坏历史记录。
- **能打印**：错题本和文章都能打印，和纸面错题本的习惯接上。

## 我的角色 / 开发方式

产品定义、约束、真实使用与迭代由我负责；编码使用 AI 工具辅助。32 天的记录里，哪一步卡手就改哪一步——比如换词单时加确认弹窗，避免误覆盖当天词表。

## 已知限制 / 下一步

- 单文件已经 2,100+ 行，准备拆模块并加单测；
- OCR 对手写体识别一般，准备加「识别后逐词确认」；
- 没有多用户 / 同步，换设备要手动导出；
- 阅读理解本地生成的题目偏模板化，AI 生成依赖外部接口。

## 目录

```text
.
├── index.html          # 单文件应用（约 2,630 行）
├── server.py           # 静态服务 + /api/record
├── 启动应用.cmd
├── 更新词单.py
├── today-words.txt
├── 词单/               # 历史词单
├── records/            # 每日记录（个人数据，不提交）
├── PRODUCT.md          # 产品定义与约束
└── docs/               # 截图
```

## 数据与许可

- Tesseract.js（Apache-2.0）、dictionaryapi.dev（免费词典 API）。
- 词表与做题记录属于个人学习数据，仓库里不放全量记录；如需示例，放脱敏后的 `records/sample.json`。
- 代码建议以 MIT 发布。
