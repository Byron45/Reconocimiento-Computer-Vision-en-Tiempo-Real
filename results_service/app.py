import asyncio
import json
import logging
import redis.asyncio as redis
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app_state = {}

async def redis_listener():
    """Se ejecuta en segundo plano, escuchando mensajes de Redis y retransmitiéndolos."""
    logger.info("[Redis Listener] Iniciando...")
    app_state["redis_listener_running"] = True
    
    while app_state.get("redis_listener_running", False):
        try:
            r = await redis.from_url("redis://redis")
            pubsub = r.pubsub()
            await pubsub.subscribe("attention_results")
            logger.info("[Redis Listener] ¡Conectado y suscrito a Redis! Escuchando mensajes...")
            
            while app_state.get("redis_listener_running", False):
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message.get("type") == "message":
                    data = message.get('data')
                    if not data: continue
                    
                    try:
                        if isinstance(data, bytes):
                            data = data.decode('utf-8')
                        
                        payload = json.loads(data)
                        session_id = payload.get("session_id")
                        
                        if session_id in app_state.get("connections", {}):
                            await app_state["connections"][session_id].send_text(data)
                            logger.info(f"-> Mensaje reenviado a la sesión {session_id}")
                        
                    except (json.JSONDecodeError, KeyError) as e:
                        logger.error(f"Error procesando mensaje de Redis: {e} | Datos: {data}")

        except asyncio.CancelledError:
            logger.info("[Redis Listener] Tarea cancelada.")
            break
        except Exception as e:
            logger.error(f"[Redis Listener] ERROR CRÍTICO: {e}. Reintentando en 5 segundos...")
            await asyncio.sleep(5)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Maneja el inicio y fin de la vida de la aplicación."""
    logger.info("[Lifespan] Iniciando aplicación...")
    app_state["connections"] = {}
    task = asyncio.create_task(redis_listener())
    app_state["redis_task"] = task
    
    yield 
    
    logger.info("[Lifespan] Apagando aplicación...")
    app_state["redis_listener_running"] = False
    task.cancel()
    try:
        await task 
    except asyncio.CancelledError:
        logger.info("[Lifespan] Tarea de Redis cancelada con éxito.")

app = FastAPI(lifespan=lifespan)

@app.websocket("/ws/results/{session_id}")
async def results_websocket(websocket: WebSocket, session_id: str):
    await websocket.accept()
    app_state["connections"][session_id] = websocket
    logger.info(f"[WebSocket] Cliente conectado: {session_id}")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info(f"[WebSocket] Cliente desconectado: {session_id}")
        if session_id in app_state["connections"]:
            del app_state["connections"][session_id]