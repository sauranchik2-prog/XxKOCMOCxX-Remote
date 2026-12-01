from __future__ import annotations

import ipaddress
import secrets
import socket
import string
import threading
from pathlib import Path
from typing import Annotated

import uvicorn
from remote_control import router as remote_router, CONTROL_ENABLED
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, Response, Response

APP_NAME = "XxKOCMOCxX Remote Beta"
PORT = 8765
MAX_FILE_BYTES = 100 * 1024 * 1024
RECEIVED_DIR = Path.home() / "XxKOCMOCxX-Received"
PIN = "".join(secrets.choice(string.digits) for _ in range(6))
app = FastAPI(title=APP_NAME, docs_url=None, redoc_url=None)
app.state.remote_pin = PIN
app.include_router(remote_router)


def lan_ipv4() -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))
        candidate = sock.getsockname()[0]
        ipaddress.ip_address(candidate)
        return candidate
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def safe_name(name: str | None) -> str:
    raw = (name or "upload.bin").replace("\\", "/").split("/")[-1]
    cleaned = "".join(ch for ch in raw if ch.isalnum() or ch in " .-_()")
    cleaned = cleaned.strip(" .")
    return (cleaned or "upload.bin")[:120]


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    return """<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>XxKOCMOCxX Remote Beta</title>
<style>
body{font:16px system-ui;max-width:620px;margin:40px auto;padding:0 18px;background:#101827;color:#eef2ff}
main{background:#1d293b;padding:24px;border-radius:18px}input,button{font:inherit;padding:12px;margin:8px 0;width:100%;box-sizing:border-box}
button{background:#65d6a6;border:0;border-radius:10px;font-weight:700}small{color:#b8c4d8}
</style><main><h1>XxKOCMOCxX Remote Beta</h1>
<p>Передача файлов по вашей локальной Wi-Fi сети.</p><p><a href="/remote" style="color:#65d6a6;font-weight:700">Открыть просмотр экрана и управление Windows →</a></p>
<form id="f"><label>Временный PIN</label><input name="pin" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" required>
<label>Файлы</label><input name="files" type="file" multiple required>
<button>Отправить на Windows</button></form><p id="status" role="status"></p>
<small>Передавайте файлы только на устройства с разрешения владельца. Не используйте публичные Wi-Fi сети.</small></main>
<script>
document.querySelector('#f').addEventListener('submit',async e=>{
 e.preventDefault();const form=e.currentTarget,fd=new FormData();
 fd.append('pin',form.pin.value);
 for(const file of form.files.files)fd.append('files',file,file.name);
 const s=document.querySelector('#status');s.textContent='Отправка…';
 try{const r=await fetch('/upload',{method:'POST',body:fd});const j=await r.json();
 if(!r.ok)throw new Error(j.detail||'Ошибка');s.textContent='Готово: '+j.saved.join(', ');
 }catch(err){s.textContent='Не удалось отправить: '+err.message;}
});
</script></html>"""


@app.post("/upload")
async def upload(
    pin: Annotated[str, Form()],
    files: Annotated[list[UploadFile], File()],
):
    if not secrets.compare_digest(pin, PIN):
        raise HTTPException(status_code=401, detail="Неверный PIN")
    if not files:
        raise HTTPException(status_code=400, detail="Файлы не выбраны")
    RECEIVED_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for item in files:
        name = safe_name(item.filename)
        target = RECEIVED_DIR / name
        if target.exists():
            target = RECEIVED_DIR / f"{target.stem}_{secrets.token_hex(3)}{target.suffix}"
        size = 0
        try:
            with target.open("xb") as out:
                while chunk := await item.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_FILE_BYTES:
                        out.close()
                        target.unlink(missing_ok=True)
                        raise HTTPException(status_code=413, detail=f"Файл больше 100 МБ: {name}")
                    out.write(chunk)
        finally:
            await item.close()
        saved.append(target.name)
    return JSONResponse({"ok": True, "saved": saved})


@app.get("/app", response_class=HTMLResponse)
async def pwa_app() -> str:
    return "<!doctype html><html lang=\"ru\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\"><meta name=\"theme-color\" content=\"#080b12\"><meta name=\"apple-mobile-web-app-capable\" content=\"yes\"><link rel=\"manifest\" href=\"/app/manifest.webmanifest\"><title>XxKOCMOCxX</title><style>:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#080b12;color:#f3f6ff;font:16px system-ui;min-height:100vh}main{max-width:620px;margin:auto;padding:24px 18px}header{padding:24px 4px 18px}h1{font-size:27px;margin:0 0 6px}.sub,.hint,#status{color:#9eacc1;font-size:14px;line-height:1.5}.tabs{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}button{font:inherit;border:0;border-radius:13px;padding:14px;background:#202b3d;color:#fff;font-weight:700;width:100%;margin-top:12px}.tab[aria-selected=true],.primary{background:#23c58b;color:#04150f}.card{background:#131d2c;border:1px solid #29364b;border-radius:18px;padding:18px;margin:12px 0}label{display:block;color:#c4cede;font-size:14px;margin:12px 0 6px}input{width:100%;font:inherit;color:#fff;background:#080f1b;border:1px solid #46536a;border-radius:11px;padding:13px}.hidden{display:none!important}.warning{color:#f2c77b}</style></head><body><main><header><h1>XxKOCMOCxX</h1><div class=\"sub\">Личная панель • Send и Control</div></header><div class=\"tabs\"><button class=\"tab\" id=\"sendTab\" aria-selected=\"true\">Send · Файлы</button><button class=\"tab\" id=\"controlTab\" aria-selected=\"false\">Control · Экран ПК</button></div><section id=\"sendPanel\" class=\"card\"><h2>Отправить файлы на Windows</h2><label for=\"pin\">Временный PIN с окна Windows</label><input id=\"pin\" inputmode=\"numeric\" autocomplete=\"one-time-code\" maxlength=\"6\" placeholder=\"6 цифр\"><label for=\"files\">Выбрать файлы</label><input id=\"files\" type=\"file\" multiple><button class=\"primary\" id=\"send\">Отправить файлы</button><p id=\"status\" role=\"status\" aria-live=\"polite\"></p></section><section id=\"controlPanel\" class=\"card hidden\"><h2>Удалённый экран Windows</h2><p class=\"hint\">Откроется отдельная страница просмотра. PIN вводится там. Включайте управление только с разрешения владельца ПК.</p><button class=\"primary\" id=\"openControl\">Открыть Control</button></section><p class=\"hint\">Используйте только на своих устройствах или с явного разрешения владельца. Не публикуйте адрес сервера и не открывайте порт 8765 в интернет. Для удалённого доступа используйте приватную сеть Tailscale.</p><p class=\"hint warning\">Бета-версия: сервер пока не имеет индивидуального подтверждения владельцем для каждой сессии.</p></main><script>const $=s=>document.querySelector(s);function tab(w){const a=w==='send';$('#sendPanel').classList.toggle('hidden',!a);$('#controlPanel').classList.toggle('hidden',a);$('#sendTab').setAttribute('aria-selected',String(a));$('#controlTab').setAttribute('aria-selected',String(!a))}$('#sendTab').onclick=()=>tab('send');$('#controlTab').onclick=()=>tab('control');$('#openControl').onclick=()=>location.href='/remote';$('#send').onclick=async()=>{const pin=$('#pin').value.trim(),files=$('#files').files;if(!/^\\\\d{6}$/.test(pin)){$('#status').textContent='Введите шестизначный PIN.';return}if(!files.length){$('#status').textContent='Сначала выберите файлы.';return}const data=new FormData();data.append('pin',pin);for(const f of files)data.append('files',f,f.name);$('#send').disabled=true;$('#status').textContent='Отправка…';try{const r=await fetch('/upload',{method:'POST',body:data});const j=await r.json();if(!r.ok)throw Error(j.detail||'Ошибка отправки');$('#status').textContent='Готово: '+j.saved.join(', ')}catch(e){$('#status').textContent='Не удалось отправить: '+e.message}finally{$('#send').disabled=false}};if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('/app/sw.js').catch(()=>{});</script></body></html>"


@app.get("/app/manifest.webmanifest")
async def pwa_manifest():
    return Response("{\"name\":\"XxKOCMOCxX\",\"short_name\":\"KOCMOC\",\"start_url\":\"/app\",\"scope\":\"/\",\"display\":\"standalone\",\"background_color\":\"#080b12\",\"theme_color\":\"#080b12\",\"icons\":[{\"src\":\"/app/icon.svg\",\"sizes\":\"any\",\"type\":\"image/svg+xml\",\"purpose\":\"any\"}]}", media_type="application/manifest+json")


@app.get("/app/sw.js")
async def pwa_service_worker():
    return Response("const C='xxkocmocx-pwa-v1',F=['/app','/app/manifest.webmanifest','/app/icon.svg'];self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F))));self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(a=>Promise.all(a.filter(k=>k!==C).map(k=>caches.delete(k))))));self.addEventListener('fetch',e=>{if(e.request.method==='GET'&&new URL(e.request.url).origin===location.origin)e.respondWith(caches.match(e.request).then(c=>c||fetch(e.request)))})", media_type="application/javascript", headers={"Service-Worker-Allowed": "/"})


@app.get("/app/icon.svg")
async def pwa_icon():
    return Response("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 512 512\"><rect width=\"512\" height=\"512\" rx=\"112\" fill=\"#080b12\"/><circle cx=\"256\" cy=\"256\" r=\"158\" fill=\"none\" stroke=\"#23c58b\" stroke-width=\"22\"/><path d=\"M140 300l74-92 42 54 44-68 72 106\" fill=\"none\" stroke=\"#f3f6ff\" stroke-width=\"24\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>", media_type="image/svg+xml")


if __name__ == "__main__":
    RECEIVED_DIR.mkdir(parents=True, exist_ok=True)
    ip = lan_ipv4()
    print(f"\n{APP_NAME}")
    print(f"Open on Android: http://{ip}:{PORT}")
    print(f"Temporary PIN: {PIN}")
    print(f"Received files: {RECEIVED_DIR}")
    print("Keep both devices on the same trusted Wi-Fi. Stop with Ctrl+C.\n")
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
