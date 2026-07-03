import streamlit as st
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI
import json

# ==================== 初始化 ====================
st.set_page_config(page_title="店小秘AI · 全能店长", page_icon="🤖", layout="wide")

   # 从后台读取密钥，绝对不写明文
os.environ["OPENAI_API_KEY"] = st.secrets["deepseek_api_key"]
os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com/v1"
client = OpenAI()


# ==================== 模拟数据库 ====================
orders_db = {
    "001": {"customer": "张三", "item": "酸菜鱼", "status": "配送中", "phone": "13900001111"},
    "002": {"customer": "李四", "item": "麻辣香锅", "status": "已签收", "phone": "13900002222"},
    "003": {"customer": "王五", "item": "蒜蓉小龙虾", "status": "待发货", "phone": "13900003333"},
}

# ==================== 工具函数 ====================
def query_order(order_id):
    if order_id in orders_db:
        o = orders_db[order_id]
        return f"订单{order_id}：顾客{o['customer']}，商品{o['item']}，状态：{o['status']}"
    return "未找到该订单"

def refund_order(order_id):
    if order_id in orders_db:
        orders_db[order_id]["status"] = "已退款"
        return f"订单{order_id}已退款成功"
    return "退款失败，订单不存在"

# ==================== 标题 ====================
st.title("🤖 店小秘AI · 全能店长助手")
st.markdown("知识问答 + 订单查询 + 退款处理，一个工具全搞定")

# ==================== 标签页 ====================
tab1, tab2, tab3 = st.tabs(["💬 智能问答", "📦 订单管理", "⚙️ 自动操作"])

with tab1:
    st.subheader("上传知识库，自动回答顾客问题")
    # 这里复用你第10天的RAG代码，简化版
    uploaded = st.file_uploader("上传知识文件", type="txt", key="kb")
    user_q = st.text_input("顾客问题：")
    if st.button("智能回答"):
        if user_q:
            # 简化：直接调DeepSeek回答
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "你是店铺客服助手，亲切回答顾客问题。"},
                    {"role": "user", "content": user_q}
                ]
            )
            st.success(response.choices[0].message.content)

with tab2:
    st.subheader("订单查询")
    order_id = st.text_input("输入订单号（001/002/003）：")
    if st.button("查询订单"):
        if order_id:
            result = query_order(order_id)
            st.info(result)

with tab3:
    st.subheader("自动操作")
    action = st.selectbox("选择操作", ["查询订单", "办理退款"])
    
    if action == "查询订单":
        oid = st.text_input("订单号：", key="q_order")
        if st.button("查询"):
            st.info(query_order(oid))
    
    if action == "办理退款":
        oid2 = st.text_input("退款订单号：", key="r_order")
        if st.button("确认退款"):
            result = refund_order(oid2)
            if "成功" in result:
                st.success(result)
            else:
                st.error(result)