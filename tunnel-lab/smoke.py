"""Owned local synthetic fixture only. Never run on Colab/Kaggle free compute."""
import asyncio, os, pathlib, re, secrets, tempfile, contextlib, time
from aiohttp import web, ClientSession, ClientTimeout
async def main():
    token=secrets.token_urlsafe(32)
    def auth(r):return secrets.compare_digest(r.headers.get("Authorization",""),"Bearer "+token)
    async def health(r):
        if not auth(r):raise web.HTTPUnauthorized()
        return web.json_response({"fixture":True})
    async def ws(r):
        if not auth(r):raise web.HTTPUnauthorized()
        out=web.WebSocketResponse()
        await out.prepare(r);await out.send_json({"fixture":True});await out.close();return out
    app=web.Application();app.router.add_get("/health",health);app.router.add_get("/ws",ws)
    runner=web.AppRunner(app,access_log=None);await runner.setup()
    site=web.TCPSite(runner,"127.0.0.1",0);await site.start()
    port=site._server.sockets[0].getsockname()[1]
    bin=str(pathlib.Path("cloudflared-linux-amd64").resolve())
    proc=None; reader=None; origin=None; diagnostics=[]
    found=asyncio.Event()
    try:
        with tempfile.TemporaryDirectory(prefix="cf-independent-") as home:
            env={"PATH":os.environ["PATH"],"HOME":home,"LANG":"C"}
            proc=await asyncio.create_subprocess_exec(bin,"tunnel","--url",f"http://127.0.0.1:{port}","--no-autoupdate",env=env,cwd=home,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.STDOUT)
            async def consume():
                nonlocal origin
                while (line:=await proc.stdout.readline()):
                    s=line.decode(errors="replace")
                    m=re.search(r"https://[a-z0-9-]+\.trycloudflare\.com(?=\s|\||$)",s)
                    if m and not origin:
                        origin=m.group();found.set()
                    if re.search(r"registered tunnel connection",s,re.I):diagnostics.append("registered tunnel connection")
                    if re.search(r"err|warn|failed|denied|timeout|PIN|email",s,re.I):
                        # No hostname, address, or credential is kept in logs.
                        diagnostics.append(re.sub(r"https?://[^\s|]+", "[URL]", re.sub(r"[0-9a-fA-F]{32,}", "[REDACTED]",s)).strip()[:260])
                found.set()
            reader=asyncio.create_task(consume())
            try:await asyncio.wait_for(found.wait(),timeout=50)
            except asyncio.TimeoutError:pass
            if not origin:
                print("SKIPPED: no Quick Tunnel URL issued; process state",proc.returncode,"diagnostics",diagnostics[-6:],flush=True)
                return 2
            print("Actual temporary URL issued (redacted). Testing the public HTTPS route.",flush=True)
            await asyncio.sleep(5)
            async with ClientSession(timeout=ClientTimeout(total=12)) as client:
                async with client.get(origin+"/health",allow_redirects=False) as denied:
                    print("Unauthenticated HTTPS status",denied.status,flush=True)
                headers={"Authorization":"Bearer "+token}
                async with client.get(origin+"/health",headers=headers,allow_redirects=False) as granted:
                    print("Authenticated HTTPS status",granted.status,flush=True)
                    if granted.status!=200:
                        print("FAIL: route did not accept signed fixture HTTP request; no auth bypass attempted.",flush=True);return 3
                    if await granted.json()!={"fixture":True}:print("FAIL: unexpected response");return 4
                if denied.status!=401:
                    print("FAIL: unauthorized route not proven to reach fixture.");return 4
                async with client.ws_connect(origin.replace("https://","wss://",1)+"/ws",headers=headers,timeout=10) as socket:
                    data=await asyncio.wait_for(socket.receive_json(),10)
                    assert data=={"fixture":True}
                    print("Actual WSS authenticated fixture: PASS",flush=True)
                try:
                    async with client.ws_connect(origin.replace("https://","wss://",1)+"/ws",timeout=10):
                        print("FAIL: unauthenticated WSS accepted",flush=True);return 5
                except Exception as e:
                    if getattr(e,"status",None)!=401:print("FAIL: unauth WSS status",getattr(e,"status",None));return 5
                print("Actual HTTPS + WSS and unauthorized rejection verified; synthetic service only.",flush=True)
            return 0
    except Exception as e:
        print("FAIL: external transport",type(e).__name__,getattr(e,"status",None),flush=True);return 6
    finally:
        if proc and proc.returncode is None:
            proc.terminate()
            try: await asyncio.wait_for(proc.wait(),5)
            except asyncio.TimeoutError: proc.kill();await proc.wait()
        if reader:
            with contextlib.suppress(Exception):await reader
        await runner.cleanup()
        print("Cleanup: no fixture/tunnel process retained.",flush=True)
if __name__=="__main__":raise SystemExit(asyncio.run(main()))
