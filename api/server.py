from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from brain.core import SoryCore
import uvicorn
import threading

app = FastAPI(title="Sory Backend API Bridge")
sory = None

class QueryModel(BaseModel):
    message: str

@app.on_event("startup")
def startup_event():
    global sory
    sory = SoryCore()

@app.post("/ask")
async def ask_sory(query: QueryModel):
    if not sory:
        raise HTTPException(status_code=503, detail="Core não inicializado.")
    response = sory.ask(query.message)
    return {"response": response}

@app.get("/system/status")
async def get_status():
    if not sory:
        return {"status": "offline"}
    return sory.os_engine.get_system_intelligence()

@app.get("/iot/devices")
async def get_iot_devices():
    if not sory:
        return {"error": "offline"}
    return sory.iot.list_devices()

def run_server():
    uvicorn.run(app, host="0.0.0.0", port=8000)

def start_api_async():
    """Inicia o servidor FastAPI em uma thread separada para não travar o terminal."""
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
    return thread
