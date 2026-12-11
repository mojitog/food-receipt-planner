# Food Receipt Planner

A small multi-stage LLM orchestration project that builds priced food receipts, critiques them, and explains why they fit the constraints.

## Requirements
- Python 3.10+
- Ollama installed and running (LLM Model available: hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF)

## Setup
```bash
python -m venv .venv
.\.venv\Scripts\activate    # for windows
#source .venv/bin/activate  # for linux/mac 
pip install -r requirements.txt
```
## Run Application
### Backend
```bash
uvicorn backend.app:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Available APIs
- POST /api/receipt
- GET /api/samples

## Notes
If the model is not pulled yet, run:
```bash
ollama run hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF
```
## Demo Screenshots
![Alt text](imgs/form.png)
![Alt text](imgs/receipt.png)
![Alt text](imgs/critic.png)
![Alt text](imgs/explain.png)