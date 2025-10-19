from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import HTMLResponse

app = FastAPI()

html = """
<!DOCTYPE html> 
<html>
    <body>
    <div>
        <input id="username" type="text" placeholder="Enter your username"><br>
        <button onclick="joinChat()">Join Chat</button>
    </div>
    <textarea id="log" rows="10" cols="50" readonly></textarea><br>
    <input id="msg" type="text">
    <button onclick="sendMsg()">Send</button>
    
    <script>
        let ws;
        function joinChat(){    
            const username=document.getElementById("username").value;
            ws = new WebSocket(`ws://localhost:8000/ws?username=${username}`);
            ws.onopen = () => {
                document.getElementById("log").value += username + " Connected to the chat server.\\n";
            };      
            ws.onmessage = (event) => {
                document.getElementById("log").value += event.data + "\\n";
            };
            ws.onclose = () => {
                document.getElementById("log").value += username + " Disconnected from the chat server.\\n";
            };
    }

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


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, username: str):
        await websocket.accept()
        self.active_connections[username] = websocket
        print(self.active_connections, "================")
        print(f"{username} connected.=========")

    def disconnect(self, username: str):
        if username in self.active_connections:
            del self.active_connections[username]
            print(f"{username} disconnected.=========")

    async def broadcast(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)


manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, username: str = Query(...)):
    await manager.connect(websocket, username)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"{username}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(username)
        await manager.broadcast(f"{username} left the chat.")
