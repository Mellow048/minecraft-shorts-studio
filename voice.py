import os,json,asyncio,edge_tts,inspect
from pathlib import Path
DEFAULT_VOICE="en-US-BrianNeural"
async def narrate(name):
    script=Path(name+".txt").read_text().strip().replace("\n"," ")
    for i in range(3):
        try:
            stream=edge_tts.Communicate(script,DEFAULT_VOICE,rate="+24%",boundary="WordBoundary")
            timing=[]
            buf=bytearray()
            async for chunk in stream.stream():
                if chunk["type"]=="audio":
                    buf.extend(chunk["data"])
                elif chunk["type"]=="WordBoundary":
                    timing.append(chunk)
            if len(timing)<.85*len(script.split()) or len(buf)<3000:
                raise ValueError("Incomplete narration")
            Path(name+".mp3").write_bytes(buf)
            Path(name+".json").write_text(json.dumps(timing))
            print(name,DEFAULT_VOICE,len(timing),timing[-1]["offset"]/1e7,flush=True)
            return
        except Exception as exc:
            print(type(exc).__name__,str(exc)[:100],flush=True)
            if i==2:raise
            await asyncio.sleep(3)
custom=os.getenv('CUSTOM_TEXT','').strip()
if custom:
    Path('short.txt').write_text(custom)
    asyncio.run(narrate('short'))
else:
    for name in ('a','b'):
        asyncio.run(narrate(name))
