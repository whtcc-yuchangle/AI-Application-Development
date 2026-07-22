# AI Chat - Gradio 交互式聊天应用

基于 Gradio 快速构建与大模型（DeepSeek-V4）交互式的 Web 页面，支持流式输出。

## 环境要求

- Python 解释器：`D:\miniconda3\envs\PyTorch`（Python 3.11）
- 依赖包：`gradio`、`openai`、`python-dotenv`

## 快速开始

### 1. 配置 API Key

在项目目录下创建 `.env` 文件：

```
DEEPSEEK_API_KEY=your-api-key-here
```

### 2. 安装依赖

```bash
D:\miniconda3\envs\PyTorch\python.exe -m pip install gradio openai python-dotenv
```

### 3. 启动应用

```bash
cd 01_gradio
D:\miniconda3\envs\PyTorch\python.exe app.py
```

### 4. 访问页面

浏览器打开 `http://127.0.0.1:7860`

## 项目结构

```
01_gradio/
├── .env            # API Key 配置文件（不入版本控制）
├── app.py          # 主程序
└── README.md       # 本说明文档
```

## 技术要点

### 流式输出

调用 DeepSeek API 时设置 `stream=True`，函数为 Python Generator，每收到一个 token 就 `yield` 当前累积的完整文本，Gradio 自动在页面上逐步渲染。

```python
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=messages,
    stream=True,  # 启用流式
    ...
)

partial = ""
for chunk in response:
    if chunk.choices[0].delta.content:
        partial += chunk.choices[0].delta.content
        yield partial  # 逐步返回，前端实时显示
```

### 多轮对话

Gradio 6.x 的 `ChatInterface` 将对话历史以 `list[NormalizedMessageDict]` 格式传入回调函数，其中 `content` 字段为列表结构（如 `[{"text": "...", "type": "text"}]`）。代码对其做清洗转换，提取纯文本后再发给 API，确保多轮对话上下文正确。

### API 兼容

DeepSeek API 与 OpenAI API 接口兼容，通过 `openai` 库调用，只需指定 `base_url`：

```python
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)
```

## 常见问题

### Q: 端口被占用？

修改 `app.py` 中 `server_port` 参数，或设置环境变量 `GRADIO_SERVER_PORT`。

### Q: 对话历史丢失？

确保 `chat_stream` 函数正确将 `history` 参数与当前 `message` 拼接后一起发给 API。

### Q: 流式输出中断？

检查网络连接，DeepSeek API 的超时和频率限制。
