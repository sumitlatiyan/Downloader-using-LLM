FILE DOWNLOADER USING LANGCHAIN
===============================

FileDownloader is an AI-powered automation tool that understands user
prompts and automatically downloads files from URLs stored inside
Excel (.xlsx) files or responds to general queries.

The application intelligently routes user requests using an LLM and
performs file discovery, link extraction, and downloading with minimal
manual input.


WHAT THIS APPLICATION DOES
--------------------------
- Accepts natural-language user prompts
- Detects whether a prompt is:
  - a general question, or
  - a file download task
- Searches predefined system folders for Excel files
- Extracts URLs from selected Excel files
- Downloads files automatically to the Desktop
- Supports chat-style interaction for general queries


STEPS TO USE
------------
1. Open the hosted web application
   OR run locally using:
      streamlit run FileDownloader.py

2. Enter a prompt describing what you want to do, for example:
   - "Download all PDFs from the Excel file with report links"
   - "What is LangChain?"

3. Click the "Run" button

4. If the task involves downloads, check your Desktop for a folder named:
      Downloaded_Files


HIGH-LEVEL FLOW
---------------
1. User enters a prompt

2. Prompt is first evaluated by an LLM-based router
   - Determines if the input is:
     - general_chat
     - file_task

3. If the prompt is a general query:
   - Input is passed directly to the LLM
   - Response is displayed in chat UI

4. If the prompt is a file-related task:
   - System searches Desktop, Downloads, and Documents folders
   - All `.xlsx` files are discovered
   - LLM selects the most relevant Excel file and column
   - URLs are extracted from the selected file
   - Files are downloaded automatically


ARCHITECTURE OVERVIEW
---------------------
User Prompt
   |
   v
LLM Router
   |
   +--> General Chat → LLM Response
   |
   +--> File Task
          |
          v
    Excel File Discovery
          |
          v
    URL Extraction
          |
          v
    File Download Engine
          |
          v
    Files Saved to Desktop


TECH STACK
----------
- Language: Python
- UI Framework: Streamlit
- LLM:
  - Groq (LLaMA 3.1 8B Instant)
- Data Processing:
  - Pandas
- File Handling:
  - glob, os, requests
- Prompt Routing:
  - LangChain ChatPromptTemplate


KEY FEATURES
------------
- AI-based task classification (router pattern)
- Automatic Excel file discovery
- LLM-driven file selection and column detection
- Safe filename handling
- Streaming file downloads with error handling
- Chat-style user interface


DOWNLOAD LOCATION
-----------------
All downloaded files are saved at:

Desktop/Downloaded_Files

If the folder does not exist, it is created automatically.


PREREQUISITES
-------------
- Python 3.9+
- Streamlit installed
- Groq API key
- Internet connectivity for file downloads


ENVIRONMENT SETUP
-----------------
Create a file named Constants.py:

GROQ_API_KEY = "your_groq_api_key"

This key is loaded as an environment variable at runtime.


INSTALLATION
------------
pip install streamlit langchain langchain-groq pandas requests openpyxl


HOW TO RUN
----------
streamlit run FileDownloader.py


LIMITATIONS
-----------
- Supports only Excel (.xlsx) files
- URLs must be valid and publicly accessible
- Files are stored locally only
- No authentication-based downloads supported
- No persistent history beyond the session


FUTURE IMPROVEMENTS
-------------------
- Support for more file formats (CSV, TXT, DOCX)
- Persistent task history
- Multi-file batch selection
- Progress indicators per file
- Authentication-aware downloads
- Cloud storage integration


WHY THIS PROJECT MATTERS
------------------------
- Demonstrates intelligent LLM routing
- Combines automation with natural language input
- Practical real-world utility
- Strong example of LangChain orchestration
- Portfolio-ready AI automation project


AUTHOR
------
Built by Sumit Latiyan