import tkinter as tk
from tkinter import simpledialog, messagebox
import threading, time, json, base64, socket
import websocket
import mss
from PIL import Image

APP = "KRASH WEBWIN"
def ask_settings():
    root=tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
    server=simpledialog.askstring(APP,"Адрес сервера (например https://your-app.onrender.com):",parent=root)
    if not server: root.destroy(); return None
    token=simpledialog.askstring(APP,"Секрет AGENT_TOKEN:",show="*",parent=root)
    if not token: root.destroy(); return None
    ok=messagebox.askyesno(APP,"РАЗРЕШИТЬ ТРАНСЛЯЦИЮ ЭКРАНА ЭТОГО ПК?\n\nБудет передаваться только изображение экрана. Управление мышью/клавиатурой, команды, скрытый режим и автозапуск отсутствуют.\n\nОстановить можно закрытием этого окна.",parent=root)
    root.destroy()
    if not ok: return None
    return server.rstrip("/"), token

def main():
    settings=ask_settings()
    if not settings:
        print("Отменено владельцем."); return
    server,token=settings
    ws_url=server.replace("https://","wss://").replace("http://","ws://")+"/ws/agent?token="+token
    stop=threading.Event()
    def on_message(ws,msg): print("Сервер:",msg[:200])
    def run():
        sock=websocket.WebSocket()
        try:
            sock.connect(ws_url,timeout=15)
            sock.send(json.dumps({"type":"status","name":socket.gethostname()}))
            with mss.mss() as capture:
                monitor=capture.monitors[1]
                while not stop.is_set():
                    shot=capture.grab(monitor)
                    image=Image.frombytes("RGB",shot.size,shot.rgb)
                    image.thumbnail((1280,720))
                    from io import BytesIO
                    buff=BytesIO(); image.save(buff,format="JPEG",quality=55,optimize=True)
                    sock.send(json.dumps({"type":"frame","image":base64.b64encode(buff.getvalue()).decode("ascii")}))
                    time.sleep(0.35)
        except Exception as exc:
            print("Соединение остановлено:",exc)
        finally:
            try: sock.close()
            except Exception: pass
    print(APP+" запущен. Для остановки закрой это окно.")
    try: run()
    except KeyboardInterrupt: pass
    stop.set()

if __name__=="__main__":
    main()
