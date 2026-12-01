from __future__ import annotations
import asyncio, base64, io, json, secrets, threading
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from mss import mss
from PIL import Image
from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Button, Controller as MouseController

router = APIRouter()
CONTROL_ENABLED = threading.Event()
mouse = MouseController()
keyboard = KeyboardController()
KEYS = {"Enter":Key.enter,"Backspace":Key.backspace,"Tab":Key.tab,"Escape":Key.esc,
        "ArrowUp":Key.up,"ArrowDown":Key.down,"ArrowLeft":Key.left,"ArrowRight":Key.right,
        "Delete":Key.delete," ":Key.space,"Shift":Key.shift,"Control":Key.ctrl,"Alt":Key.alt}

@router.get("/remote", response_class=HTMLResponse)
async def remote_page():
    return """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>XxKOCMOCxX Remote Control</title><style>
    body{font:16px system-ui;max-width:900px;margin:20px auto;padding:0 14px;background:#101827;color:#eef2ff}
    main{background:#1d293b;padding:18px;border-radius:16px}input,button{font:inherit;padding:11px;margin:6px 0;border-radius:9px}
    input{background:#0d1726;color:white;border:1px solid #526078}button{background:#65d6a6;border:0;font-weight:700}
    img{width:100%;background:#080d15;min-height:160px;object-fit:contain;touch-action:none;border-radius:10px}
    #status{color:#c2cee0}</style><main><h2>Просмотр и управление Windows</h2>
    <input id="pin" maxlength="6" inputmode="numeric" placeholder="Временный PIN">
    <button id="go">Подключиться</button><button id="stop">Отключиться</button>
    <p id="status">Не подключено</p><img id="screen" alt="Экран Windows">
    <p>Просмотр доступен по PIN. Мышь и клавиатура работают только после команды <b>control on</b> в консоли Windows.
    Для немедленного запрета ввода введите <b>control off</b> на Windows.</p></main><script>
    let ws=null,allowed=false;const img=document.querySelector('#screen'),s=document.querySelector('#status');
    const send=x=>{if(ws&&ws.readyState===1)ws.send(JSON.stringify(x))};
    function stop(){if(ws)ws.close();ws=null;img.removeAttribute('src');s.textContent='Отключено'}
    document.querySelector('#stop').onclick=stop;
    document.querySelector('#go').onclick=()=>{stop();const p=document.querySelector('#pin').value.trim();
    if(!/^\\d{6}$/.test(p)){s.textContent='Нужен PIN из 6 цифр';return}
    ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/ws-control?pin='+encodeURIComponent(p));
    ws.onopen=()=>s.textContent='Подключено…';ws.onclose=()=>s.textContent='Соединение закрыто';
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.type==='frame')img.src='data:image/jpeg;base64,'+m.data;
    if(m.type==='state'){allowed=m.enabled;s.textContent=allowed?'Просмотр + управление разрешены на Windows':'Только просмотр. Управление выключено на Windows';}}};
    img.onpointerdown=e=>{if(!allowed)return;img.setPointerCapture(e.pointerId);const r=img.getBoundingClientRect();
    send({type:'move',x:(e.clientX-r.left)/r.width,y:(e.clientY-r.top)/r.height});send({type:'button',action:'down'});};
    img.onpointermove=e=>{if(!allowed||!e.buttons)return;const r=img.getBoundingClientRect();send({type:'move',x:(e.clientX-r.left)/r.width,y:(e.clientY-r.top)/r.height});};
    img.onpointerup=()=>{if(allowed)send({type:'button',action:'up'});};
    window.onkeydown=e=>{if(!allowed||e.target.tagName==='INPUT')return;e.preventDefault();send({type:'key',action:'down',key:e.key});};
    window.onkeyup=e=>{if(allowed)send({type:'key',action:'up',key:e.key});};
    </script></html>"""

@router.websocket("/ws-control")
async def ws_control(ws: WebSocket):
    pin = ws.query_params.get("pin", "")
    if not secrets.compare_digest(pin, ws.app.state.remote_pin):
        await ws.close(code=1008); return
    await ws.accept()
    try:
        with mss() as sct:
            mon=sct.monitors[1]
            while True:
                shot=sct.grab(mon)
                im=Image.frombytes("RGB",shot.size,shot.rgb); im.thumbnail((1280,800))
                buf=io.BytesIO(); im.save(buf,format="JPEG",quality=48)
                await ws.send_json({"type":"frame","data":base64.b64encode(buf.getvalue()).decode("ascii")})
                await ws.send_json({"type":"state","enabled":CONTROL_ENABLED.is_set()})
                try: raw=await asyncio.wait_for(ws.receive_text(),timeout=0.12)
                except asyncio.TimeoutError: continue
                if not CONTROL_ENABLED.is_set(): continue
                try: msg=json.loads(raw)
                except (ValueError,TypeError): continue
                typ=msg.get("type")
                if typ=="move":
                    x=max(0,min(1,float(msg.get("x",0)))); y=max(0,min(1,float(msg.get("y",0))))
                    mouse.position=(int(mon["left"]+x*mon["width"]),int(mon["top"]+y*mon["height"]))
                elif typ=="button":
                    if msg.get("action")=="down": mouse.press(Button.left)
                    else: mouse.release(Button.left)
                elif typ=="key":
                    k=msg.get("key",""); key=KEYS.get(k,k if len(k)==1 else None)
                    if key is not None:
                        try:
                            if msg.get("action")=="down": keyboard.press(key)
                            else: keyboard.release(key)
                        except (ValueError,KeyError): pass
    except (WebSocketDisconnect,RuntimeError,OSError): pass
