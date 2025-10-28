#!/usr/bin/env python3
"""
Hybrid Client for HTTP + WebSocket Server
Tests both HTTP endpoints and WebSocket connection
"""

import asyncio
import websockets
import json
import sys
import aiohttp
from datetime import datetime

async def test_http(ip: str, port: int):
    """
    Tests the HTTP endpoints of the server.
    Makes REST API calls to verify server is responding to HTTP requests.
    """
    print("\n" + "="*50)
    print("  Testing HTTP Endpoints")
    print("="*50)
    
    url_status = f"http://{ip}:{port}/api/status"
    
    async with aiohttp.ClientSession() as session:
        try:
            # Make GET request to /api/status endpoint
            async with session.get(url_status) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    print(f"\n✓ GET /api/status")
                    print(json.dumps(data, indent=2))
                else:
                    print(f"✗ HTTP Error {resp.status}")
        except Exception as e:
            print(f"✗ Error connecting to HTTP: {e}")

async def connect_and_test(ip: str, port: int):
    """
    Connects to the WebSocket server and establishes bidirectional communication.
    Handles message sending and receiving from the server.
    """
    uri = f"ws://{ip}:{port}/ws"
    
    print("\n" + "="*50)
    print("  Testing WebSocket Connection")
    print("="*50)
    print(f"\n🔌 Attempting to connect to: {uri}")
    
    try:
        # Establish WebSocket connection
        # The connection will automatically perform HTTP Upgrade (101 Switching Protocols)
        async with websockets.connect(uri) as websocket:
            print(f"✓ Successfully connected to {uri}\n")
            print("📝 Note: HTTP Upgrade headers were sent during connection\n")
            print("Type messages to send to server (type 'quit' to exit)\n")
            
            # Coroutine to receive messages from server
            async def receive_messages():
                """
                Continuously listens for messages from the server.
                Displays received messages in formatted JSON.
                """
                try:
                    async for message in websocket:
                        print(f"[{datetime.now().strftime('%H:%M:%S')}] 📨 Response from server:")
                        try:
                            # Parse and pretty-print JSON response
                            response = json.loads(message)
                            print(json.dumps(response, indent=2, ensure_ascii=False))
                        except json.JSONDecodeError:
                            # If not JSON, display raw message
                            print(f"  {message}")
                        print()
                except websockets.exceptions.ConnectionClosed:
                    print("\n⚠️  Connection closed by server")
            
            # Coroutine to send messages to server
            async def send_messages():
                """
                Waits for user input and sends messages to the server.
                Runs in executor to avoid blocking the event loop.
                """
                loop = asyncio.get_event_loop()
                while True:
                    try:
                        # Run input() in executor to prevent blocking async operations
                        message = await loop.run_in_executor(None, input, "→ Message: ")
                        
                        # Check for exit command
                        if message.lower() in ('quit', 'exit', 'salir'):
                            print("👋 Disconnecting...")
                            await websocket.close()
                            break
                        
                        # Send message if not empty
                        if message.strip():
                            await websocket.send(message)
                            print(f"[{datetime.now().strftime('%H:%M:%S')}] ✓ Message sent\n")
                    except EOFError:
                        # Handle EOF (Ctrl+D)
                        break
            
            # Run both tasks concurrently
            # receive_messages: listens for incoming data from server
            # send_messages: gets user input and sends to server
            try:
                await asyncio.gather(
                    receive_messages(),
                    send_messages()
                )
            except websockets.exceptions.ConnectionClosed:
                pass
                
    except ConnectionRefusedError:
        # Server is not running or not accepting connections
        print(f"❌ Error: Could not connect to {uri}")
        print("   - Verify server is running")
        print("   - Check IP address and port")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

async def main():
    """
    Main entry point.
    Parses command line arguments and orchestrates testing.
    """
    # Default values
    ip = "localhost"
    port = 2283
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        ip = sys.argv[1]
    if len(sys.argv) > 2:
        try:
            port = int(sys.argv[2])
        except ValueError:
            print(f"❌ Error: Port must be a number. Received: {sys.argv[2]}")
            sys.exit(1)
    
    print("=" * 50)
    print("  Hybrid WebSocket Client (HTTP + WS)")
    print("=" * 50)
    print(f"Server IP: {ip}")
    print(f"Port: {port}\n")
    
    # First, test HTTP endpoints
    await test_http(ip, port)
    
    # Then, connect to WebSocket
    await connect_and_test(ip, port)

if __name__ == "__main__":
    asyncio.run(main())
