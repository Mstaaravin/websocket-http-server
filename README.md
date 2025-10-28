# Simple python WebSocket Server with HTTP Upgrade

## Create virtual environment, activate and install packages (both hosts)

```shell
python3 -m venv websocket_env

source websocket_env/bin/activate

pip install websockets aiohttp
```

### Start Server
```shell
source websocket_env/bin/activate
python3 server.py
```
Output example

```shell
(websocket_env) root@lhome-ws01:~# python server.py 
🚀 Starting Hybrid HTTP + WebSocket Server...
📍 Listening on: 0.0.0.0:2283

✓ Server ready for connections:
  - HTTP:      http://localhost:2283/
  - REST API:  http://localhost:2283/api/status
  - WebSocket: ws://localhost:2283/ws

Press Ctrl+C to stop
```


### Start client
```shell
source websocket_env/bin/activate
python3 client.py localhost 2283
```

Output example:

```shell
(websocket_env) root@lhome-ws02:~# python3 client.py 172.16.250.49 2283
==================================================
  Hybrid WebSocket Client (HTTP + WS)
==================================================
Server IP: 172.16.250.49
Port: 2283


==================================================
  Testing HTTP Endpoints
==================================================

✓ GET /api/status
{
  "server": "Hybrid WebSocket Server",
  "port": 2283,
  "listen_address": "0.0.0.0",
  "connected_clients": 0,
  "timestamp": "2025-10-27T22:38:11.611153",
  "endpoints": {
    "http": "http://localhost:2283/",
    "api": "http://localhost:2283/api/status",
    "websocket": "ws://localhost:2283/ws"
  }
}

==================================================
  Testing WebSocket Connection
==================================================

🔌 Attempting to connect to: ws://172.16.250.49:2283/ws
✓ Successfully connected to ws://172.16.250.49:2283/ws

📝 Note: HTTP Upgrade headers were sent during connection

Type messages to send to server (type 'quit' to exit)

→ Message: this is a test message
[22:38:24] ✓ Message sent

→ Message: [22:38:24] 📨 Response from server:
{
  "type": "response",
  "original_message": "this is a test message",
  "timestamp": "2025-10-27T22:38:24.893565",
  "server": "Hybrid WebSocket Server 0.0.0.0:2283",
  "client_address": "172.16.254.98",
  "protocol": "WebSocket (HTTP Upgrade)"
}
```