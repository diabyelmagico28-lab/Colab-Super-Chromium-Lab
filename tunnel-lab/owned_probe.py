"""Actual one-shot notebook entry point, synthetic GPU inventory, public HTTPS/WSS, private grant."""
import ast, asyncio, contextlib, html, io, os, pathlib, re, tempfile
from unittest.mock import patch
from urllib.parse import urlparse, parse_qs
import aiohttp, nbformat

async def main():
    notebook=nbformat.read("SelfHosted_QuickConnect.ipynb",4)
    source=notebook.cells[1].source
    # The mock GPU probe is explicit, while the actual signed transport,
    # cloudflared, notebook entry point and grant redemption are live.
    with tempfile.TemporaryDirectory(prefix="owned-lab-") as d:
        exe=pathlib.Path(d)/"nvidia-smi"
        exe.write_text('#!/bin/sh\necho "0, GPU-fixture-test, Synthetic, 15360, 12000"\n')
        exe.chmod(0o700)
        env={"PATH":d+":"+os.environ["PATH"],"COLAB_OWNED_TUNNEL_ALLOWED":"1",
             "COLAB_PAIRING_PRIVATE":"1","COLAB_CLOUDFLARED_BIN":str(pathlib.Path("cloudflared-linux-amd64").resolve())}
        g={"input":lambda *_:(_ for _ in ()).throw(AssertionError("Manual input unexpectedly requested"))}
        links=[]
        class View:
            def update(self,*a,**kw):pass
        def render(obj,**kwargs):
            data=getattr(obj,"data","")
            if isinstance(data,str) and "colabsuper://pair#" in data:
                links.append(html.unescape(re.search(r'href="([^"]+)"',data)[1]))
            return View()
        buffer=io.StringIO()
        with patch.dict(os.environ,env), patch("IPython.display.display",side_effect=render):
            try:
                with contextlib.redirect_stdout(buffer):
                    await eval(compile(source,"owned-entry", "exec",flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT),g)
                assert len(links)==1, "one-tap grant was not displayed"
                parsed=urlparse(links[0]);assert parsed.scheme=="colabsuper" and parsed.netloc=="pair" and parsed.query==""
                raw={k:v[0] for k,v in parse_qs(parsed.fragment).items()}
                assert set(raw)=={"api","base","source","origin","hostGroupId","epoch","code"}
                assert g["S"]["token"] not in links[0]
                raw["api"]=int(raw["api"])
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as client:
                    async with client.get(raw["origin"]+"/v1/sessions",allow_redirects=False) as r:
                        assert r.status==401, f"unauthenticated status {r.status}"
                    async with client.post(raw["origin"]+"/v1/notebook/pair/redeem",json=raw,allow_redirects=False) as r:
                        assert r.status==200, f"redeem status {r.status}"
                        redeemed=await r.json()
                    assert redeemed["token"]==g["S"]["token"]
                    async with client.post(raw["origin"]+"/v1/notebook/pair/redeem",json=raw,allow_redirects=False) as r:
                        assert r.status==410,f"replay status {r.status}"
                with contextlib.redirect_stdout(buffer):
                    assert await g["check"](raw["origin"],redeemed["token"],g["S"]["epoch"])==g["S"]["epoch"]
                print("ACTUAL: one Run, automatic HTTPS, signed GPU inventory+WSS+HTTP, exactly one private button, 401 unauthorized, redeem 200, replay 410; no manual input. Synthetic GPU inventory, actual tunnel/backend.")
            except BaseException as e:
                # No full URL or secrets in CI diagnostic.
                print("FAIL:",type(e).__name__,re.sub(r"[a-z0-9-]+\.trycloudflare\.com","[HOST]",re.sub(r"https?://[^\s]+","[URL]",str(e)))[:180])
                raise SystemExit(1) from None
            finally:
                if "stop_owned_tunnel" in g:await g["stop_owned_tunnel"]()
                if "stop" in g:g["stop"]()
                print("Cleanup: stopped public tunnel and local backend.")
if __name__=="__main__":asyncio.run(main())
