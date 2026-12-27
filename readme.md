chat loop, local volatile memory, ssytem prompt, tool calling, chained tool calling, response streaming

## MCP servers

Run the web search server with:

```powershell
.\.venv\Scripts\python.exe .\mcp_servers\web_search.py
```

The client connects to all four MCP servers and lists their tools:

```powershell
.\.venv\Scripts\python.exe .\mcp_servers\mcp_client.py
```

`MCPToolsClient` exposes their tools as OpenAI-compatible function
definitions and routes calls to the corresponding MCP server.

The knowledge-base search server exposes the existing RAG search tool:

```powershell
.\.venv\Scripts\python.exe .\mcp_servers\knowledgebase\server.py
```

The standalone server reads `KB_FOLDER` and `VECTOR_STORE_PATH` from `.env`.
Searching also requires `OPENAI_API_KEY` and `EMBEDDING_MODEL`.
The client discovers its tool as `knowledge_base__search_knowledge_base`.

The calculation server provides safe arithmetic, unit conversion, and date
difference tools:

```powershell
.\.venv\Scripts\python.exe .\mcp_servers\calculation_server.py
```

## Run the assistant

Start the launcher to choose between the existing terminal assistant and the
React browser interface:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
python .\start.py
```

Choose **1** for terminal mode or **2** for browser mode. Browser mode runs the
FastAPI backend and React development server locally, then opens
`http://127.0.0.1:5173`. Node.js/npm and the Python dependencies in
`requirements.txt` are required. The first browser launch installs the React
dependencies with `npm install`.

The browser UI uses the same `.env` model settings as the terminal assistant.
Keep the model endpoint and API key in `.env`; do not put credentials in the
React app.
