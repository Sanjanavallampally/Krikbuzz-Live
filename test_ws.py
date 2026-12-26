import asyncio
import websockets

async def test():
    try:
        async with websockets.connect(
            "ws://127.0.0.1:8000/ws/live-score"
        ) as ws:
            print("CONNECTED SUCCESSFULLY!")
            message = await ws.recv()
            print("LIVE SCORE:", message)

    except Exception as e:
        print("CONNECTION FAILED:", repr(e))

asyncio.run(test())