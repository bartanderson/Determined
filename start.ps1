$env:DETERMINED_LLM_PROFILE = "agent"
.\.venv\Scripts\python.exe -c "from determined.agent import llm_client; print(llm_client.start_server())"
