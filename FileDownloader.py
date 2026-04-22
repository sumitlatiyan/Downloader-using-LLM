# streamlit run FileDownloader.py --server.port 8502

import os
import re
import json
import glob
import requests
import pandas as pd
import streamlit as st
from urllib.parse import urlparse
import mimetypes
from Constants import GROQ_API_KEY
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

# =========================
# API KEY
# =========================
os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# =========================
# LLM
# =========================
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.0,
    max_retries=2,
)

# =========================
# PATHS
# =========================
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")
DOCUMENTS = os.path.join(os.path.expanduser("~"), "Documents")

DOWNLOAD_FOLDER = os.path.join(DESKTOP, "Downloaded_Files")
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# =========================
# ROUTER PROMPT (FIXED)
# =========================
router_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are a router.\n"
     "Classify input into ONE:\n"
     "- file_task (Excel / files / download)\n"
     "- general_chat (questions)\n\n"
     "Return ONLY JSON:\n"
     "{{ \"type\": \"file_task\" or \"general_chat\" }}"
    ),
    ("user", "{input}")
])

router_chain = router_prompt | llm

# =========================
# FILE SELECTOR PROMPT (FIXED)
# =========================
file_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You select correct Excel file from list.\n"
     "Return ONLY JSON.\n\n"
     "{{\n"
     '  "file_index": number,\n'
     '  "column": string\n'
     "}}\n"
     "Default column = URL"
    ),
    ("user",
     "User request:\n{input}\n\n"
     "Available Excel files:\n{files}")
])

file_chain = file_prompt | llm

# =========================
# 🛠 HELPERS
# =========================
#Fetch Json from result if something bad happens return empty
def safe_json(result, fallback=None):
    try:
        content = result.content
        if isinstance(content, list):
            content = content[0].get("text", "")
        return json.loads(content)
    except:
        return fallback or {}

#this function first collects all paths and then stores them in set to remove duplicates at last
def get_excel_files():
    paths = [
        os.path.join(DESKTOP, "*.xlsx"),
        os.path.join(DOWNLOADS, "*.xlsx"),
        os.path.join(DOCUMENTS, "*.xlsx"),
        os.path.join(DESKTOP, "**", "*.xlsx"),
        os.path.join(DOWNLOADS, "**", "*.xlsx"),
        os.path.join(DOCUMENTS, "**", "*.xlsx"),
    ]

    files = []
    for p in paths:
        files.extend(glob.glob(p, recursive=True))

    return list(set(files))

#The name by which file is saved just removes illegal charater replace them with _
def clean_filename(name):
    return re.sub(r'[<>:"/\\|?*]', "_", name)

#get file name from url if not then give default name
def get_filename(url, index):
    parsed = urlparse(url)
    name = os.path.basename(parsed.path)
    if not name:
        name = f"file_{index}"
    return clean_filename(name)

#get extension of return type from header
def get_extension(response):
    ctype = response.headers.get("content-type", "").split(";")[0]
    return mimetypes.guess_extension(ctype) or ""


# =========================
# ⬇️ DOWNLOAD ENGINE
# =========================
def download_file(url, index):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}

        with requests.get(url, headers=headers, stream=True, timeout=30) as r:
            r.raise_for_status()

            filename = get_filename(url, index)
            ext = get_extension(r)

            file_path = os.path.join(DOWNLOAD_FOLDER, f"{index}_{filename}{ext}")

            with open(file_path, "wb") as f:
                for chunk in r.iter_content(8192):
                    if chunk:
                        f.write(chunk)

        return f"✅ {file_path}"

    except Exception as e:
        return f"❌ {url} | {e}"

#find a file from excel and send url to above function
def run_downloader(file_path, column):
    df = pd.read_excel(file_path)

    if column not in df.columns:
        raise Exception(f"Column '{column}' not found")

    urls = df[column].dropna().tolist()

    results = []
    for i, url in enumerate(urls):
        results.append(download_file(url, i))

    return results


# =========================
# 🧠 ROUTER
# =========================
def route_task(user_input):
    result = router_chain.invoke({"input": user_input})
    data = safe_json(result, {"type": "general_chat"})
    return data.get("type", "general_chat")


# =========================
# 📂 FILE AGENT
# =========================
def file_agent(user_input):
    files = get_excel_files()

    if not files:
        return ["❌ No Excel files found"]

    file_list = "\n".join([
        f"{i}: {os.path.basename(f)} → {f}"
        for i, f in enumerate(files)
    ])

    result = file_chain.invoke({
        "input": user_input,
        "files": file_list
    })

    config = safe_json(result, {"file_index": 0, "column": "URL"})

    file_index = config.get("file_index", 0)
    column = config.get("column", "URL")

    if file_index < 0 or file_index >= len(files):
        return ["❌ Invalid file selected"]

    file_path = files[file_index]

    try:
        results = run_downloader(file_path, column)
        return [f"📂 File: {file_path}"] + results
    except Exception as e:
        return [f"❌ Error: {str(e)}"]


# =========================
# CHAT AGENT
# =========================
def chat_agent(user_input):
    result = llm.invoke(user_input)
    return result.content


# =========================
# STREAMLIT UI
# =========================
st.set_page_config(page_title="AI Router", layout="wide")

st.markdown("""
<style>
body {background-color: #0f172a;}
.card {
    background-color: #1e293b;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 10px;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Task Router")
st.caption("Chat OR Download files automatically")

# Sidebar
st.sidebar.header("📂 Excel Files")
files = get_excel_files()

if files:
    selected = st.sidebar.selectbox("Preview", files)
    df = pd.read_excel(selected)
    st.sidebar.dataframe(df.head())
else:
    st.sidebar.warning("No Excel files found")

# Session state
if "history" not in st.session_state:
    st.session_state.history = []

# Input
user_input = st.text_input("💬 Enter your request")

if st.button("🚀 Run") and user_input:

    with st.spinner("🧠 Thinking..."):
        task = route_task(user_input)

    st.success(f"Detected: {task}")

    st.session_state.history.append(("You", user_input))

    if task == "general_chat":
        response = chat_agent(user_input)
        st.session_state.history.append(("AI", response))

    else:
        results = file_agent(user_input)
        for r in results:
            st.session_state.history.append(("AI", r))

# Chat display
st.subheader("💬 Conversation")

for role, msg in st.session_state.history:
    if role == "You":
        st.markdown(f'<div class="card">🧑 {msg}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="card">🤖 {msg}</div>', unsafe_allow_html=True)