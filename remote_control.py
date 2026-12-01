from __future__ import annotations

import asyncio
import base64
import io
import json
import secrets
import threading

from fastapi import APIRouter, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from mss import mss
from PIL import Image
from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Button, Controller as MouseController

router = APIRouter()
CONTROL_ENABLED = threading.Event()
mouse = MouseController()
keyboard = KeyboardController()
KEYS = {
    "Enter": Key.enter, "Backspace": Key.backspace, "Tab": Key.tab,
    "Escape": Key.esc, "ArrowUp": Key.up, "ArrowDown": Key.down,
    "ArrowLeft": Key.left, "ArrowRight": Key.right, "Delete": Key.delete,
    " ": Key.space, "Shift": Key.shift, "Control": Key.ctrl, "Alt": Key.alt,
}

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<meta name="theme-color" content="#080b12"><title>XxKOCMOCxX Remote Beta</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#080b12;color:#f4f6fb;font:15px system-ui}
body{display:flex;flex-direction:column}.bar{display:flex;align-items:center;gap:8px;padding:9px;background:#111827;flex-wrap:wrap}
.brand{font-weight:750;margin-right:auto}.bar button,.panel button{border:0;border-radius:9px;padding:10px 13px;font-weight:700;background:#293449;color:#fff}
button.primary{background:#1db981;color:#06140f}button.danger{background:#b83248}
#status{font-size:12px;color:#aab7ca;flex-basis:100%}#stage{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;background:#000;position:relative;overflow:hidden}
#screen{display:none;width:100%;height:100%;object-fit:contain;touch-action:none}#offline{width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;background:#080b12;padding:12px;text-align:center}#offline iframe{width:100%;height:100%;max-height:100%;border:0;border-radius:12px;background:#000}#offline .note{color:#aab7ca;font-size:12px}#offline.hidden{display:none}
#panel{display:flex;gap:8px;align-items:center;padding:8px;background:#111827;overflow-x:auto}
#pin{width:110px;background:#080d17;color:white;border:1px solid #526078;border-radius:8px;padding:10px}
#keys{display:flex;gap:6px;overflow-x:auto;padding:7px;background:#111827}#keys button{min-width:42px}
#hint{font-size:11px;color:#9aa8bd;padding:3px 10px 8px;background:#111827}
body.full .bar .brand{display:none}body.full .bar{padding:4px;justify-content:flex-end}body.full #keys,body.full #hint{display:none}
@media(orientation:landscape){.bar{padding:5px}#panel{padding:5px}}
</style></head><body>
<div class="bar"><span class="brand">XxKOCMOCxX • Remote Beta</span>
<button id="full">⛶ Полный экран</button><button id="connect" class="primary">Подключиться</button>
<button id="allow">Разрешить управление</button><button id="disable" class="danger">Отключить ввод</button>
<div id="status">Введите PIN и подключитесь</div></div>
<div id="stage"><img id="screen" alt="Экран компьютера"><section id="offline"><strong>Ноутбук не подключён</strong><iframe id="offlineVideo" src="https://drive.google.com/file/d/1PdIvPRf0oIqaX7m7Iwmya9NKY6QJvqFd/preview?autoplay=1" allow="autoplay; encrypted-media" allowfullscreen title="Видео при отсутствии подключения"></iframe><div class="note">Видео показывается, пока нет соединения с ноутбуком</div></section></div>
<div id="panel"><input id="pin" maxlength="6" inputmode="numeric" placeholder="PIN">
<button id="left">ЛКМ</button><button id="right">ПКМ</button><button id="wheelup">Колесо ↑</button><button id="wheeldown">Колесо ↓</button><button id="stop">Разъединить</button></div>
<div id="keys"><button data-key="Escape">Esc</button><button data-key="Tab">Tab</button><button data-key="Enter">Enter</button><button data-key="Backspace">⌫</button><button data-key="ArrowUp">↑</button><button data-key="ArrowDown">↓</button><button data-key="ArrowLeft">←</button><button data-key="ArrowRight">→</button><button data-key=" ">Пробел</button></div>
<div id="hint">Касание — перемещение и клик • удержание — перетаскивание • кнопки ЛКМ/ПКМ доступны снизу</div>
<script>
let ws=null,allowed=false,drag=false,lastTap=0;
const $=s=>document.querySelector(s),img=$('#screen'),offline=$('#offline'),status=$('#status');
const offlineVideo=$('#offlineVideo');
const offlineVideoUrl='https://drive.google.com/file/d/1PdIvPRf0oIqaX7m7Iwmya9NKY6QJvqFd/preview?autoplay=1';
function showOffline(){img.style.display='none';if(offline.classList.contains('hidden'))offlineVideo.src=offlineVideoUrl;offline.classList.remove('hidden')}
function showScreen(){if(!offline.classList.contains('hidden'))offlineVideo.src='about:blank';offline.classList.add('hidden');img.style.display='block'}
showOffline();
const send=o=>{if(ws&&ws.readyState===1)ws.send(JSON.stringify(o))};
async function control(enable){
 if(!ws||ws.readyState!==1){status.textContent='Сначала подключитесь';return}
 const pin=$('#pin').value.trim();
 try{const r=await fetch('/control/'+(enable?'enable':'disable'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pin})});
 const j=await r.json();if(!r.ok)throw Error(j.detail||'Ошибка');allowed=j.enabled;status.textContent=allowed?'Управление разрешено':'Только просмотр';}
 catch(e){status.textContent='Не удалось изменить режим: '+e.message}
}
function stop(){if(ws)ws.close();ws=null;allowed=false;img.removeAttribute('src');showOffline();status.textContent='Ноутбук не подключён • видео'}
$('#stop').onclick=stop;$('#allow').onclick=()=>control(true);$('#disable').onclick=()=>control(false);
$('#connect').onclick=()=>{stop();const p=$('#pin').value.trim();if(!/^\\d{6}$/.test(p)){status.textContent='Введите PIN из 6 цифр';return}
 ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/ws-control?pin='+encodeURIComponent(p));
 ws.onopen=()=>status.textContent='Подключено • проверка экрана…';
 ws.onclose=()=>{allowed=false;img.removeAttribute('src');showOffline();status.textContent='Соединение закрыто • видео'};
 ws.onerror=()=>{allowed=false;showOffline();status.textContent='Ошибка соединения • видео'};
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.type==='frame'){img.src='data:image/jpeg;base64,'+m.data;showScreen()}if(m.type==='state'){allowed=m.enabled;status.textContent=allowed?'Просмотр и управление включены':'Подключено • только просмотр';}}};
$('#full').onclick=async()=>{try{if(!document.fullscreenElement)await document.documentElement.requestFullscreen();else await document.exitFullscreen();}catch(e){}document.body.classList.toggle('full',!!document.fullscreenElement)};
document.addEventListener('fullscreenchange',()=>document.body.classList.toggle('full',!!document.fullscreenElement));
function coords(e){const r=img.getBoundingClientRect();const iw=img.naturalWidth||r.width,ih=img.naturalHeight||r.height;const scale=Math.min(r.width/iw,r.height/ih),w=iw*scale,h=ih*scale;return{x:Math.max(0,Math.min(1,(e.clientX-(r.left+(r.width-w)/2))/w)),y:Math.max(0,Math.min(1,(e.clientY-(r.top+(r.height-h)/2))/h))}}
img.onpointerdown=e=>{if(!allowed)return;img.setPointerCapture(e.pointerId);drag=true;const p=coords(e);send({type:'move',...p});send({type:'button',button:e.button===2?'right':'left',action:'down'});};
img.onpointermove=e=>{if(!allowed||!drag)return;send({type:'move',...coords(e)})};
img.onpointerup=e=>{if(allowed&&drag)send({type:'button',button:e.button===2?'right':'left',action:'up'});drag=false};
img.oncontextmenu=e=>e.preventDefault();
$('#left').onclick=()=>{if(allowed){send({type:'button',button:'left',action:'down'});send({type:'button',button:'left',action:'up'})}};
$('#right').onclick=()=>{if(allowed){send({type:'button',button:'right',action:'down'});send({type:'button',button:'right',action:'up'})}};
$('#wheelup').onclick=()=>send({type:'scroll',dy:3});$('#wheeldown').onclick=()=>send({type:'scroll',dy:-3});
document.querySelectorAll('[data-key]').forEach(b=>b.onclick=()=>{if(allowed){const key=b.dataset.key;send({type:'key',action:'down',key});send({type:'key',action:'up',key})}});
window.onkeydown=e=>{if(!allowed||e.target.tagName==='INPUT')return;e.preventDefault();send({type:'key',action:'down',key:e.key})};
window.onkeyup=e=>{if(allowed)send({type:'key',action:'up',key:e.key})};
</script></body></html>"""

@router.post("/control/{mode}")
async def set_control(mode: str, request: Request):
    if mode not in {"enable", "disable"}:
        raise HTTPException(status_code=404, detail="Unknown control mode")
    try:
        body = await request.json()
    except Exception:
        body = {}
    pin = str(body.get("pin", ""))
    if not secrets.compare_digest(pin, request.app.state.remote_pin):
        raise HTTPException(status_code=401, detail="Неверный PIN")
    if mode == "enable":
        CONTROL_ENABLED.set()
    else:
        CONTROL_ENABLED.clear()
    return {"ok": True, "enabled": CONTROL_ENABLED.is_set()}

@router.get("/remote", response_class=HTMLResponse)
async def remote_page():
    return PAGE

@router.websocket("/ws-control")
async def ws_control(ws: WebSocket):
    pin = ws.query_params.get("pin", "")
    if not secrets.compare_digest(pin, ws.app.state.remote_pin):
        await ws.close(code=1008)
        return
    await ws.accept()
    try:
        with mss() as sct:
            mon = sct.monitors[1]
            while True:
                shot = sct.grab(mon)
                im = Image.frombytes("RGB", shot.size, shot.rgb)
                im.thumbnail((1600, 1000))
                buf = io.BytesIO()
                im.save(buf, format="JPEG", quality=55)
                await ws.send_json({"type": "frame", "data": base64.b64encode(buf.getvalue()).decode("ascii")})
                await ws.send_json({"type": "state", "enabled": CONTROL_ENABLED.is_set()})
                try:
                    raw = await asyncio.wait_for(ws.receive_text(), timeout=0.08)
                except asyncio.TimeoutError:
                    continue
                if not CONTROL_ENABLED.is_set():
                    continue
                try:
                    msg = json.loads(raw)
                except (ValueError, TypeError):
                    continue
                typ = msg.get("type")
                if typ == "move":
                    x = max(0, min(1, float(msg.get("x", 0))))
                    y = max(0, min(1, float(msg.get("y", 0))))
                    mouse.position = (int(mon["left"] + x * mon["width"]), int(mon["top"] + y * mon["height"]))
                elif typ == "button":
                    button = Button.right if msg.get("button") == "right" else Button.left
                    if msg.get("action") == "down":
                        mouse.press(button)
                    else:
                        mouse.release(button)
                elif typ == "scroll":
                    mouse.scroll(0, int(msg.get("dy", 0)))
                elif typ == "key":
                    k = msg.get("key", "")
                    key = KEYS.get(k, k if len(k) == 1 else None)
                    if key is not None:
                        try:
                            if msg.get("action") == "down":
                                keyboard.press(key)
                            else:
                                keyboard.release(key)
                        except (ValueError, KeyError):
                            pass
    except (WebSocketDisconnect, RuntimeError, OSError):
        pass
