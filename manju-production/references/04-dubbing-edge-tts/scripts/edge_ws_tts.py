#!/usr/bin/env python3
"""Edge TTS via the `websockets` library (aiohttp path is blocked by this VM's
egress proxy stripping the Connection header on the 101 response).
Reuses edge-tts's own DRM/SSML helpers; only the transport differs.
Usage: edge_ws_tts.py <voice> <text> <out.mp3> [rate] [pitch]
"""
import asyncio, os, ssl, sys
sys.path.insert(0, "/home/hatch/workspace/tools/venv-edge-tts/lib/python3.12/site-packages")
from websockets.asyncio.client import connect
from edge_tts.constants import WSS_URL, WSS_HEADERS, SEC_MS_GEC_VERSION
from edge_tts.drm import DRM
from edge_tts.protocol import connect_id, date_to_string, mkssml, ssml_headers_plus_data
from edge_tts.config import TTSConfig

async def synth(voice, text, out, rate="+0%", pitch="+0Hz"):
    cfg = TTSConfig(voice, rate, "+0%", pitch, "SentenceBoundary")
    url = (f"{WSS_URL}&ConnectionId={connect_id()}"
           f"&Sec-MS-GEC={DRM.generate_sec_ms_gec()}"
           f"&Sec-MS-GEC-Version={SEC_MS_GEC_VERSION}")
    ctx = ssl.create_default_context(cafile="/etc/ssl/certs/ca-certificates.crt")
    headers = dict(DRM.headers_with_muid(WSS_HEADERS))
    ua = headers.pop("User-Agent", None)  # pass via user_agent_header; duplicates -> 400
    headers.pop("Sec-WebSocket-Version", None)  # lib sets it
    audio = bytearray()
    async with connect(url, proxy=os.environ.get("https_proxy"),
                       additional_headers=headers, ssl=ctx,
                       user_agent_header=ua,
                       open_timeout=20, close_timeout=10) as ws:
        await ws.send(
            f"X-Timestamp:{date_to_string()}\r\n"
            "Content-Type:application/json; charset=utf-8\r\n"
            "Path:speech.config\r\n\r\n"
            '{"context":{"synthesis":{"audio":{"metadataoptions":{'
            '"sentenceBoundaryEnabled":"true","wordBoundaryEnabled":"false"'
            '},"outputFormat":"audio-24khz-48kbitrate-mono-mp3"}}}}\r\n'
        )
        await ws.send(ssml_headers_plus_data(connect_id(), date_to_string(),
            mkssml(cfg, text.encode("utf-8")) if not text.startswith("<speak")
            else text))
        async for msg in ws:
            if isinstance(msg, bytes):
                # Binary audio frame: 2-byte prefix + headers ending with
                # "Path:audio\r\n" then raw mp3 (NO blank line after headers).
                marker = b"Path:audio\r\n"
                idx = msg.find(marker)
                if idx != -1:
                    audio.extend(msg[idx + len(marker):])
            else:
                if "Path:turn.end" in msg:
                    break
    if not audio:
        raise RuntimeError("no audio received")
    with open(out, "wb") as f:
        f.write(bytes(audio))
    print(f"wrote {out} ({len(audio)} bytes)")

if __name__ == "__main__":
    voice, text, out = sys.argv[1], sys.argv[2], sys.argv[3]
    rate = sys.argv[4] if len(sys.argv) > 4 else "+0%"
    pitch = sys.argv[5] if len(sys.argv) > 5 else "+0Hz"
    asyncio.run(synth(voice, text, out, rate, pitch))
