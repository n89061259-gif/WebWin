import os, json, time, asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="KRASH WEBWIN Relay")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
AGENT_TOKEN = os.environ.get("AGENT_TOKEN", "")
VIEWER_TOKEN = os.environ.get("VIEWER_TOKEN", "")
agents = {}
viewers = set()
latest = {}

def authorized(token, expected):
    return bool(expected) and token and __import__("hmac").compare_digest(token, expected)

@app.get("/")
async def root():
    return {"service":"KRASH WEBWIN Relay","status":"online","mode":"view-only","consent_required":True}

@app.get("/health")
async def health():
    return {"ok":True,"agents":len(agents)}

@app.websocket("/ws/agent")
async def agent_socket(ws: WebSocket):
    if not authorized(ws.query_params.get("token",""), AGENT_TOKEN):
        await ws.close(code=1008); return
    await ws.accept()
    device_id = "windows-pc"
    agents[device_id] = {"ws":ws,"connected":time.time(),"name":"Windows PC"}
    try:
        await ws.send_text(json.dumps({"type":"registered","device":device_id}))
        while True:
            raw = await ws.receive_text()
            try: msg = json.loads(raw)
            except Exception: continue
            if msg.get("type") == "frame" and isinstance(msg.get("image"),str):
                packet = json.dumps({"type":"frame","device":device_id,"image":msg["image"],"time":time.time()})
                latest[device_id] = packet
                dead=[]
                for viewer in list(viewers):
                    try: await viewer.send_text(packet)
                    except Exception: dead.append(viewer)
                for viewer in dead: viewers.discard(viewer)
            elif msg.get("type") == "status":
                agents[device_id]["name"] = str(msg.get("name","Windows PC"))[:48]
    except WebSocketDisconnect:
        pass
    finally:
        if agents.get(device_id,{}).get("ws") is ws: agents.pop(device_id,None)

@app.websocket("/ws/view")
async def viewer_socket(ws: WebSocket):
    if not authorized(ws.query_params.get("token",""), VIEWER_TOKEN):
        await ws.close(code=1008); return
    await ws.accept(); viewers.add(ws)
    try:
        await ws.send_text(json.dumps({"type":"devices","devices":[{"id":k,"name":v["name"],"connected":True} for k,v in agents.items()]}))
        for packet in latest.values(): await ws.send_text(packet)
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        viewers.discard(ws)
