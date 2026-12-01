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
from fastapi.responses import HTMLResponse, JSONResponse, Response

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


if __name__ == "__main__":
    RECEIVED_DIR.mkdir(parents=True, exist_ok=True)
    ip = lan_ipv4()
    print(f"\n{APP_NAME}")
    print(f"Open on Android: http://{ip}:{PORT}")
    print(f"Temporary PIN: {PIN}")
    print(f"Received files: {RECEIVED_DIR}")
    print("Keep both devices on the same trusted Wi-Fi. Stop with Ctrl+C.\n")
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
