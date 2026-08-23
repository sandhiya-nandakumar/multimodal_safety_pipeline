import websocket
import json

url = "ws://localhost:8000/ws/threat-stream"

ws = websocket.create_connection(url)

print("Connected to threat stream!")
print("Waiting for threat assessments...\n")

try:
    while True:
        message = ws.recv()
        data = json.loads(message)
        print(json.dumps(data, indent=2))

except KeyboardInterrupt:
    print("\nStopped.")

finally:
    ws.close()