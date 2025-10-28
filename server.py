#!/usr/bin/env python3
"""
Hybrid HTTP + WebSocket Server on 0.0.0.0:2283
- Serves HTTP files on regular routes
- Upgrades to WebSocket on /ws
"""

import asyncio
import json
from datetime import datetime
from aiohttp import web

# Set to track active WebSocket connections
connected_clients = set()

async def http_handler(request):
    """Handles regular HTTP requests"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] HTTP GET {request.path} from {request.remote}")
    
    if request.path == "/":
        # Serve HTML with embedded WebSocket client
        html = """<!DOCTYPE html>
<html>
<head>
    <title>WebSocket Server</title>
    <style>
        body { font-family: Arial; margin: 40px; background-color: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #333; }
        #status { 
            display: inline-block; 
            padding: 5px 10px; 
            border-radius: 4px; 
            font-weight: bold; 
            color: white;
        }
        #messages { 
            border: 1px solid #ddd; 
            height: 300px; 
            overflow-y: auto; 
            padding: 10px; 
            margin-bottom: 10px; 
            background-color: #fafafa;
            border-radius: 4px;
        }
        .message { 
            padding: 8px; 
            border-bottom: 1px solid #eee; 
            margin-bottom: 5px;
            border-left: 4px solid #999;
        }
        .message.server { 
            border-left-color: #4CAF50;
            background-color: #f1f8f4;
        }
        .message.client { 
            border-left-color: #2196F3;
            background-color: #f3f7fc;
        }
        .message.error { 
            border-left-color: #f44336;
            background-color: #fef3f1;
        }
        .message strong { display: block; margin-bottom: 5px; }
        .message pre { 
            margin: 0; 
            font-size: 12px; 
            white-space: pre-wrap; 
            word-wrap: break-word;
        }
        .input-group {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        input { 
            flex: 1;
            padding: 10px; 
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }
        button { 
            padding: 10px 20px; 
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover { background-color: #45a049; }
        button.disconnect { background-color: #f44336; }
        button.disconnect:hover { background-color: #da190b; }
        hr { margin: 30px 0; border: none; border-top: 1px solid #ddd; }
        .info { background-color: #e3f2fd; padding: 10px; border-radius: 4px; margin-top: 20px; }
        .info code { background-color: #fff; padding: 2px 6px; border-radius: 3px; font-family: monospace; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔗 WebSocket Server</h1>
        <p>Status: <span id="status" style="background-color: red;">Disconnected</span></p>
        
        <div id="messages"></div>
        
        <div class="input-group">
            <input type="text" id="messageInput" placeholder="Type a message..." />
            <button onclick="sendMessage()">Send</button>
            <button class="disconnect" onclick="closeConnection()">Disconnect</button>
        </div>
        
        <hr>
        <div class="info">
            <h3>📡 Server Information:</h3>
            <p>Server listening on: <code>0.0.0.0:2283</code></p>
            <p>HTTP Endpoint: <code>http://localhost:2283/</code></p>
            <p>REST API: <code>http://localhost:2283/api/status</code></p>
            <p>WebSocket Endpoint: <code>ws://localhost:2283/ws</code></p>
            <p><strong>Note:</strong> WebSocket connection happens via HTTP Upgrade (101 Switching Protocols)</p>
        </div>
    </div>
    
    <script>
        let ws = null;
        
        function connect() {
            // Establish WebSocket connection
            ws = new WebSocket('ws://' + window.location.host + '/ws');
            
            ws.onopen = function(event) {
                console.log('✓ Connected to WebSocket');
                const statusEl = document.getElementById('status');
                statusEl.textContent = '✓ Connected';
                statusEl.style.backgroundColor = 'green';
                addMessage('Server', 'Connected to server', 'server');
            };
            
            ws.onmessage = function(event) {
                // Receive and display message from server
                try {
                    const data = JSON.parse(event.data);
                    addMessage('Server', JSON.stringify(data, null, 2), 'server');
                } catch(e) {
                    addMessage('Server', event.data, 'server');
                }
            };
            
            ws.onerror = function(event) {
                console.error('Error:', event);
                addMessage('Error', 'WebSocket error occurred', 'error');
            };
            
            ws.onclose = function(event) {
                console.log('✗ Disconnected');
                const statusEl = document.getElementById('status');
                statusEl.textContent = '✗ Disconnected';
                statusEl.style.backgroundColor = 'red';
                addMessage('Server', 'Disconnected from server', 'server');
            };
        }
        
        function sendMessage() {
            // Send message to server via WebSocket
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (message && ws && ws.readyState === WebSocket.OPEN) {
                ws.send(message);
                addMessage('You', message, 'client');
                input.value = '';
            } else if (!ws || ws.readyState !== WebSocket.OPEN) {
                addMessage('Error', 'Not connected to server', 'error');
            }
        }
        
        function closeConnection() {
            // Close WebSocket connection
            if (ws) {
                ws.close();
            }
        }
        
        function addMessage(sender, message, type) {
            // Add message to chat display
            const messagesDiv = document.getElementById('messages');
            const messageElement = document.createElement('div');
            messageElement.className = 'message ' + type;
            messageElement.innerHTML = '<strong>' + sender + ':</strong> <pre>' + escapeHtml(message) + '</pre>';
            messagesDiv.appendChild(messageElement);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
        
        function escapeHtml(text) {
            // Escape HTML special characters for safety
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // Connect when page loads
        window.onload = connect;
        
        // Allow sending message with Enter key
        document.getElementById('messageInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    </script>
</body>
</html>"""
        return web.Response(text=html, content_type='text/html')
    
    elif request.path == "/api/status":
        # REST API endpoint - returns server status as JSON
        status = {
            "server": "Hybrid WebSocket Server",
            "port": 2283,
            "listen_address": "0.0.0.0",
            "connected_clients": len(connected_clients),
            "timestamp": datetime.now().isoformat(),
            "endpoints": {
                "http": "http://localhost:2283/",
                "api": "http://localhost:2283/api/status",
                "websocket": "ws://localhost:2283/ws"
            }
        }
        return web.json_response(status)
    
    else:
        # Return 404 for unknown paths
        return web.Response(text="404 - Not Found", status=404)

async def websocket_handler(request):
    """
    Handles WebSocket connections with HTTP upgrade.
    This function manages the HTTP 101 Upgrade from HTTP to WebSocket protocol.
    """
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🔄 WebSocket Upgrade Request from {request.remote}")
    print(f"   Headers: {dict(request.headers)}")
    
    # Create WebSocket response object
    ws = web.WebSocketResponse()
    
    # Check if upgrade can be performed
    if not ws.can_prepare(request):
        return web.Response(text="WebSocket upgrade failed", status=400)
    
    # Prepare response - THIS IS WHERE HTTP UPGRADE HAPPENS
    # Server sends: HTTP/1.1 101 Switching Protocols
    await ws.prepare(request)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] ✓ WebSocket upgrade successful from {request.remote}")
    
    # Add client to connected clients set for tracking
    connected_clients.add(ws)
    
    try:
        # Listen for incoming messages from this client
        # Now the connection is bidirectional (not HTTP request/response anymore)
        async for msg in ws:
            if msg.type == web.WSMsgType.TEXT:
                # Text message received from client
                client_addr = request.remote
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Message from {client_addr}: {msg.data}")
                
                # Prepare response with message echo and server information
                response = {
                    "type": "response",
                    "original_message": msg.data,
                    "timestamp": datetime.now().isoformat(),
                    "server": "Hybrid WebSocket Server 0.0.0.0:2283",
                    "client_address": str(client_addr),
                    "protocol": "WebSocket (HTTP Upgrade)"
                }
                
                # Send JSON response back to client
                await ws.send_json(response)
                
            elif msg.type == web.WSMsgType.ERROR:
                # Handle WebSocket errors
                print(f"WebSocket error: {ws.exception()}")
    
    except Exception as e:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ✗ Error: {e}")
    
    finally:
        # Clean up when client disconnects
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ✗ Client disconnected: {request.remote}")
        connected_clients.discard(ws)
    
    return ws

async def main():
    """Initialize and start the hybrid HTTP + WebSocket server"""
    print("🚀 Starting Hybrid HTTP + WebSocket Server...")
    print("📍 Listening on: 0.0.0.0:2283\n")
    
    # Create aiohttp application
    app = web.Application()
    
    # Define routes
    # GET / : Serves HTML interface
    # GET /api/status : Returns JSON server status
    # GET /ws : WebSocket endpoint (HTTP upgrade happens here)
    app.router.add_get("/", http_handler)
    app.router.add_get("/api/status", http_handler)
    app.router.add_get("/ws", websocket_handler)
    
    # Create and start server
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", 2283)
    await site.start()
    
    print("✓ Server ready for connections:")
    print("  - HTTP:      http://localhost:2283/")
    print("  - REST API:  http://localhost:2283/api/status")
    print("  - WebSocket: ws://localhost:2283/ws")
    print("\nPress Ctrl+C to stop\n")
    
    try:
        # Run forever until interrupted
        await asyncio.Future()
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down server...")
        await runner.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
