from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()

html = """
<!DOCTYPE html>
<html>
    <body>
        <textarea id="log" rows="10" cols="50" readonly></textarea><br>
        <input id="msg" type="text">
        <button onclick="sendMsg()">Send</button>

        <script>
            const ws = new WebSocket("ws://localhost:8000/ws");

            ws.onmessage = (event) => {
                document.getElementById("log").value += event.data + "\\n";
            };

            function sendMsg() {
                const msg = document.getElementById("msg").value;
                ws.send(msg);
                document.getElementById("msg").value = "";
            }
        </script>
    </body>
</html>
"""

@app.get("/")
async def get():
    return HTMLResponse(html)


# This class keeps track of all connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(websocket.client, "connected.=========")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Someone says: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast("A user left the chat 💨")
