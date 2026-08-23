import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from pipeline.fusion_engine import MultimodalSafetyFusion
from pipeline.vision_worker import VisionWorker
from pipeline.audio_worker import AudioWorker

fusion_engine = MultimodalSafetyFusion(time_window_seconds=2.0)

@asynccontextmanager
async def lifecycle(app: FastAPI):
    print("[System] Initializing Multimodal Workers...")

    vision_thread = VisionWorker(fusion_engine)
    audio_thread = AudioWorker(fusion_engine)

    vision_thread.start()
    audio_thread.start()

    yield

    print("[System] Shutting down Multimodal Workers...")
    vision_thread.stop()
    audio_thread.stop()

app = FastAPI(
    title="Multimodal Safety Pipeline Engine",
    lifespan=lifecycle
)

@app.get("/health")
async def health_check():
    return {
        "status": "active",
        "engine": "Multimodal Safety Pipeline"
    }

@app.websocket("/ws/threat-stream")
async def websocket_threat_stream(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            assessment = fusion_engine.evaluate_threat()
            await websocket.send_json(assessment)
            await asyncio.sleep(0.1)

    except WebSocketDisconnect:
        print("[Server] WebSocket client disconnected.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
