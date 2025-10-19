from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse

app = FastAPI()

# Simple HTML page to test the WebSocket
html = """
<!DOCTYPE html>
<html>
  <body>
    <h2>FastAPI WebSocket Demo</h2>
    <textarea id="log" cols="50" rows="10" readonly></textarea><br>
    <input id="msg" type="text" placeholder="Type message...">
    <button onclick="sendMessage()">Send</button>
    
    <script>
        var ws= new WebSocket("ws://localhost:8000/ws");
        ws.onmessage = function(event) {
            var Log=document.getElementById("log");
            Log.value+=event.data +'\\n';
        };
        
        function sendMessage() {
            var input=document.getElementById("msg").value;
            var Log=document.getElementById("log");
            ws.send(input);
            Log.value+="You: "+input+"\\n";
            document.getElementById("msg").value="";
        }

    </script>
  </body>
</html>
"""


@app.get("/")
async def home():
    return HTMLResponse(html)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data=await websocket.receive_text()
        print(f"Received message: {data}")
        await websocket.send_text(f"Message text was: {data}")