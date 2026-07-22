import os
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

# 初始化 DeepSeek 客户端（兼容 OpenAI API）
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)


def chat_stream(message, history):
    """
    流式聊天函数，接收用户消息和对话历史，逐步返回模型回复。
    """
    try:
        # 将 history 清洗为纯 role + content(string) 格式
        # Gradio 6.x 的 NormalizedMessageDict 中 content 是 list 格式
        messages = []
        for item in history:
            content = item.get("content", "")
            if isinstance(content, list):
                parts = []
                for c in content:
                    if isinstance(c, str):
                        parts.append(c)
                    elif isinstance(c, dict):
                        # TextMessageDict: {"text": "...", "type": "text"}
                        # FileMessageDict: {"file": {...}, "type": "file"}
                        parts.append(c.get("text") or "")
                content = " ".join(parts)
            elif not isinstance(content, str):
                content = str(content)
            messages.append({"role": item.get("role", "user"), "content": content})

        # 确保 message 是字符串
        user_content = message if isinstance(message, str) else str(message)
        messages.append({"role": "user", "content": user_content})

        # 调用 DeepSeek API，启用流式输出
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            stream=True,
            temperature=0.7,
            max_tokens=4096,
        )

        # 逐步流式输出
        partial = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                partial += chunk.choices[0].delta.content
                yield partial
    except Exception as e:
        yield f"❌ 错误: {type(e).__name__}: {e}"


# 创建 Gradio 聊天界面
demo = gr.ChatInterface(
    fn=chat_stream,
    title="AI 聊天框",
    description="基于大模型的交互式聊天助手",
    examples=["用Python写一个快速排序算法", "请解释什么是机器学习", "帮我写一封英文求职邮件"],
    cache_examples=False,
)

if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
    )
