import streamlit as st
import json
from openai import OpenAI

st.set_page_config(
    page_title="店铺智能助手 - 工具调用版",
    page_icon="🏪",
    layout="wide"
)

# ==================== 启动检查：密钥校验 ====================
if "deepseek_api_key" not in st.secrets:
    st.error("⚠️ 请先在Streamlit后台「秘密」设置中配置 deepseek_api_key")
    st.stop()

# ==================== 初始化客户端 ====================
client = OpenAI(
    api_key=st.secrets["deepseek_api_key"],
    base_url="https://api.deepseek.com/v1"
)

# ==================== 初始化会话历史 ====================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "你是店铺助手。可以帮顾客办理退款、发送短信通知。语气亲切专业。执行操作前请确认关键信息。"}
    ]

# ==================== 操作函数（模拟） ====================
def refund_order(order_id):
    """处理退款"""
    return f"订单{order_id}已成功退款，金额将在3个工作日内退回原支付账户。已发送短信通知顾客。"

def send_sms(phone, message):
    """模拟发短信"""
    return f"短信已发送到{phone}，内容：{message}"

# ==================== 工具列表 ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "refund_order",
            "description": "为订单办理退款，退款后自动通知顾客",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "要退款的订单号"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_sms",
            "description": "给顾客发送短信通知",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone": {"type": "string", "description": "手机号"},
                    "message": {"type": "string", "description": "短信内容"}
                },
                "required": ["phone", "message"]
            }
        }
    }
]

def execute_tool(tool_name, arguments):
    if tool_name == "refund_order":
        return refund_order(arguments["order_id"])
    elif tool_name == "send_sms":
        return send_sms(arguments["phone"], arguments["message"])
    return "未知工具"

# ==================== Agent 核心逻辑 ====================
def agent_chat(user_message):
    # 加入用户消息
    st.session_state.messages.append({"role": "user", "content": user_message})
    
    try:
        # 第一次调用：判断是否需要调用工具
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=st.session_state.messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.3
        )
    except Exception as e:
        st.error(f"AI调用失败：{str(e)}")
        return "不好意思，系统暂时繁忙，请稍后再试~"
    
    response_message = response.choices[0].message
    
    # 判断是否需要调用工具
    if response_message.tool_calls:
        tool_call = response_message.tool_calls[0]
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        
        # 页面展示执行过程
        with st.expander("🔧 后台执行的操作", expanded=True):
            st.info(f"调用工具：{tool_name}")
            st.info(f"传入参数：{arguments}")
        
        # 执行工具函数
        result = execute_tool(tool_name, arguments)
        
        with st.expander("🔧 工具执行结果", expanded=True):
            st.success(result)
        
        # 把工具调用和结果加入对话历史
        st.session_state.messages.append(response_message)
        st.session_state.messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": result
        })
        
        # 第二次调用：用工具结果生成最终回复
        final_response = client.chat.completions.create(
            model="deepseek-chat",
            messages=st.session_state.messages,
            temperature=0.3
        )
        final_answer = final_response.choices[0].message.content
        st.session_state.messages.append({"role": "assistant", "content": final_answer})
        return final_answer
    else:
        # 不需要调用工具，直接返回普通回复
        st.session_state.messages.append({"role": "assistant", "content": response_message.content})
        return response_message.content

# ==================== 页面界面 ====================
st.title("🏪 店铺智能助手")
st.markdown("支持自动办理退款、发送短信通知，有问题直接说就行")
st.markdown("---")

# 展示历史对话
for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# 用户输入
user_input = st.chat_input("输入你的问题，比如：我要退款，订单号001")
if user_input:
    with st.chat_message("user"):
        st.write(user_input)
    with st.chat_message("assistant"):
        with st.spinner("助手处理中..."):
            answer = agent_chat(user_input)
        st.write(answer)

# 侧边栏：重置对话
with st.sidebar:
    st.header("⚙️ 操作")
    if st.button("重置对话"):
        st.session_state.messages = [
            {"role": "system", "content": "你是店铺助手。可以帮顾客办理退款、发送短信通知。语气亲切专业。执行操作前请确认关键信息。"}
        ]
        st.rerun()
    st.markdown("---")
    st.markdown("### 测试示例")
    st.markdown("1. 我要退款，订单号001")
    st.markdown("2. 帮我发短信给13900001111，说酸菜鱼快到了")
    st.markdown("3. 你们营业时间是几点？")
