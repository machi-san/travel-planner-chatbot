# Travel Planner Chatbot

A local travel-planning expert chatbot with a simple web chat UI, powered by FastAPI and Azure AI Foundry via the OpenAI-compatible API.

Note: Requires your own Azure AI Foundry endpoint and key.

## Setup

1. Create a virtual environment:
   ```powershell
   python -m venv .venv
   ```
2. Install dependencies:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Copy the sample environment file and fill in your Azure values:
   ```powershell
   Copy-Item .env.example .env
   ```
   Update [.env](.env) with your real Azure endpoint, deployment name, and API key.
4. Start the server:
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app:app --reload --port 8000
   ```
5. Open http://localhost:8000

## Troubleshooting

1. `uvicorn --reload` watches Python files, not `.env`.
   After changing [.env](.env), fully stop the server with Ctrl+C and restart the `uvicorn` command.
2. A 401 error such as "Access denied due to invalid subscription key or wrong API endpoint" means Azure rejected the request.
   Check the terminal logs for the real exception, then verify that the endpoint and API key match the deployment page exactly.
3. Quick backend test from PowerShell:
   ```powershell
   Invoke-RestMethod -Uri http://localhost:8000/chat -Method Post -ContentType 'application/json' -Body '{"messages":[{"role":"user","content":"hi"}]}'
   ```

## Notes

- Do not commit or expose your API key.
- The app expects the Azure variables `AZURE_ENDPOINT`, `AZURE_DEPLOYMENT`, and `AZURE_API_KEY`.
