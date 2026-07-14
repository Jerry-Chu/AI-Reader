<p align="center">
  <img src="app/static/assets/logo.png" width="64" height="64" alt="Logo">
</p>

<h1 align="center">AI 阅读助手</h1>
<p align="center">基于知识库的可靠问答工具 — 让 AI 回答「有据可查」</p>

<p align="center">
  <strong>RAG · PDF解析 · 本地Embedding · 联网搜索</strong>
</p>

---

## 简介

AI 阅读助手是一款面向文字工作者的桌面级智能阅读工具。它基于 **RAG（检索增强生成）** 技术，将你指定的 PDF/Word/TXT 文档作为知识库，回答问题时优先从知识库中检索并精确标注出处，彻底消除 AI 幻觉。

### 核心特性

- 📚 **知识库问答**：导入 PDF/Word/TXT，AI 从知识库检索答案并标注来源页码
- 🔍 **联网搜索**：开启后可获取网络实时信息（免费，无需 API Key）
- 🧠 **思考过程展示**：可折叠展示 AI 的推理步骤
- 🏠 **全本地运行**：Embedding 模型和向量库均在本地，文档不上传云端
- 🔌 **多 API 支持**：DeepSeek / OpenAI / 智谱 GLM / 自定义兼容接口

## 快速开始

### 环境要求

- **操作系统**：Windows 10 / Windows 11（64 位）
- **Python**：3.10 - 3.14
- **内存**：最低 4GB，推荐 8GB 以上
- **网络**：首次使用需联网（下载 Embedding 模型 + LLM API）

### 安装与运行

#### 方式一：双击启动（推荐）

1. 下载项目压缩包并解压
2. 进入 `AI-Reader` 文件夹
3. **双击 `run.bat`**
4. 脚本会自动安装依赖，完毕后浏览器自动打开 `http://localhost:8000`

#### 方式二：命令行启动

```bash
cd AI-Reader
pip install -r requirements.txt
python start.py
```

### 首次使用

1. 浏览器打开 `http://localhost:8000`
2. 点击左侧导航栏 **设置**（⚙️）
3. 填写 **DeepSeek API Key**（或其他支持的 API 提供商）
   - 申请地址：[https://platform.deepseek.com/api_keys](https://platform.deepseek.com/api_keys)
4. 点击 **保存设置**
5. 切换到 **知识库**（📚），点击 **导入文件**，选择你的 PDF 或 Word 文档
6. 切换到 **对话**（💬），开始提问！

---
<img width="1920" height="870" alt="ScreenShot_2026-07-14_163359_459" src="https://github.com/user-attachments/assets/5d3e0315-457b-478f-b3d1-5128b85d59ab" />

## 功能详解

### 知识库管理

| 功能 | 说明 |
|------|------|
| PDF 解析 | 纯文字 PDF 自动提取，支持中文路径 |
| Word / TXT 解析 | 支持 .docx 和 .txt 格式 |
| 格式校验 | 仅接受 .pdf / .docx / .txt |
| 图片 PDF 检测 | 自动识别纯图片 PDF 并提示 |
| 删除 / 清空 | 支持按文件删除或一键清空 |

### 智能对话

- 自动将知识库文件名设为对话标题
- 回答左侧蓝色竖条 = 知识库来源
- 回答左侧灰色虚线竖条 = 联网来源
- 支持连续追问，保持上下文记忆
- 联网搜索开关状态按对话独立记忆

### 联网搜索

- 基于 **DuckDuckGo** 搜索引擎
- **完全免费，无需任何 API Key**
- 开启「联网」开关后，问题自动搜索网络并整合回答
- 搜索失败时自动降级为纯知识库模式

---

## 技术架构

```
用户提问 → Embedding 向量化 → ChromaDB 语义检索
                                ↓
                      知识库匹配? ──有──→ 构建 Prompt + LLM 生成
                                ↓
                               无
                    ┌──联网开启?──→ DuckDuckGo 搜索
                    ↓                           ↓
              返回"未匹配"             联网结果 + LLM 生成
```

**技术栈**：FastAPI + ChromaDB + BGE-small-zh + python-docx + pypdf + DuckDuckGo

## 配置说明

所有设置保存在 `data/settings.json`，支持：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| API 提供商 | DeepSeek | DeepSeek / OpenAI / 智谱 |
| 模型名称 | deepseek-chat | 根据提供商自动填充 |
| Chunk Size | 512 | 文本分块大小 |
| Chunk Overlap | 50 | 分块重叠字符数 |
| Top-K | 5 | 检索返回的相关块数 |
| 相似度阈值 | 0.4 | 低于此值判定为无匹配 |

## 安全说明

- **API Key** 仅保存在本地 `data/settings.json`，不会上传到任何服务器
- 上传的文档仅处理于本地，不会离开你的电脑
- `.gitignore` 已配置排除敏感文件和缓存数据

## 许可证

MIT License
