import argparse
import socket
import subprocess
import threading
import time
from pynput import mouse, keyboard

class LocalControl:
    def __init__(self, adb, device, helper):
        self.adb = adb
        self.device = device
        host, port = helper.rsplit(":", 1)
        self.helper_host, self.helper_port = host, int(port)
        self.mode = "windows"
        self.sock = None
        self.lock = threading.Lock()
        self.screen_w = 1080
        self.screen_h = 2400
        self.x = self.screen_w // 2
        self.y = self.screen_h // 2
        self.last_send = 0.0
        self.running = True

    def adb_cmd(self, *args):
        return subprocess.run([self.adb, "-s", self.device, *args],
                              capture_output=True, text=True, timeout=5)

    def connect(self):
        r = self.adb_cmd("shell", "wm", "size")
        import re
        m = re.search(r"(\d+)x(\d+)", r.stdout)
        if m:
            self.screen_w, self.screen_h = map(int, m.groups())
        self.x, self.y = self.screen_w // 2, self.screen_h // 2
        self.sock = socket.create_connection((self.helper_host, self.helper_port), timeout=5)
        self.sock.settimeout(0.15)
        threading.Thread(target=self.reader, daemon=True).start()
        print(f"Helper connected. Android logical size: {self.screen_w}x{self.screen_h}")
        print("Move pointer to the RIGHT edge of Windows to enter Android. ESC exits.")

    def reader(self):
        buf = b""
        while self.running and self.sock:
            try:
                data = self.sock.recv(128)
                if not data:
                    break
                buf += data
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if line.strip() == b"EDGE_LEFT":
                        self.mode = "windows"
                        print("Switched back to Windows")
            except socket.timeout:
                continue
            except OSError:
                break

    def send_pos(self):
        if self.sock:
            try:
                self.sock.sendall(f"P {self.x} {self.y} {self.screen_w} {self.screen_h}\n".encode())
            except OSError:
                pass

    def inject(self, *args):
        try:
            self.adb_cmd("shell", "input", *args)
        except Exception as e:
            print("ADB input error:", e)

    def on_move(self, x, y):
        if self.mode == "windows":
            if x >= self.desktop_width() - 2:
                self.mode = "android"
                self.x, self.y = self.screen_w // 2, self.screen_h // 2
                self.send_pos()
                print("Switched to Android")
            return
        # Use relative mouse movement while Android is active.
        if not hasattr(self, "last_mouse"):
            self.last_mouse = (x, y)
            return
        lx, ly = self.last_mouse
        self.last_mouse = (x, y)
        self.x = max(2, min(self.screen_w - 3, self.x + int((x-lx) * 2)))
        self.y = max(2, min(self.screen_h - 3, self.y + int((y-ly) * 2)))
        self.send_pos()
        now = time.monotonic()
        if now - self.last_send > 0.035:
            self.last_send = now
            # Prototype approximation; replaced by scrcpy input transport in next stage.
            self.inject("swipe", str(self.x), str(self.y), str(self.x+1), str(self.y+1), "1")

    def desktop_width(self):
        try:
            import ctypes
            return ctypes.windll.user32.GetSystemMetrics(0)
        except Exception:
            return 1920

    def on_click(self, x, y, button, pressed):
        if self.mode == "android" and pressed and button == mouse.Button.left:
            self.inject("tap", str(self.x), str(self.y))

    def on_scroll(self, x, y, dx, dy):
        if self.mode == "android":
            ny = max(2, min(self.screen_h-3, self.y - int(dy * 180)))
            self.inject("swipe", str(self.x), str(self.y), str(self.x), str(ny), "250")
            self.y = ny
            self.send_pos()

    def on_key(self, key):
        if key == keyboard.Key.esc:
            self.running = False
            return False
        if self.mode != "android":
            return
        # Basic text support. ADB input text has escaping limitations.
        try:
            if hasattr(key, "char") and key.char and key.char.isprintable():
                value = key.char.replace(" ", "%s")
                self.inject("text", value)
            else:
                mapping = {
                    keyboard.Key.enter: "66", keyboard.Key.backspace: "67",
                    keyboard.Key.tab: "61", keyboard.Key.space: "62",
                    keyboard.Key.delete: "112", keyboard.Key.esc: "111",
                    keyboard.Key.up: "19", keyboard.Key.down: "20",
                    keyboard.Key.left: "21", keyboard.Key.right: "22",
                }
                if key in mapping:
                    self.inject("keyevent", mapping[key])
        except Exception:
            pass

    def run(self):
        self.connect()
        with mouse.Listener(on_move=self.on_move, on_click=self.on_click,
                            on_scroll=self.on_scroll) as ml, \
             keyboard.Listener(on_press=self.on_key) as kl:
            while self.running and ml.is_alive() and kl.is_alive():
                time.sleep(0.1)
        self.running = False
        if self.sock:
            self.sock.close()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--adb", required=True)
    p.add_argument("--device", required=True, help="ADB connect serial, e.g. 192.168.x.x:port")
    p.add_argument("--helper", required=True, help="Android helper IP:27184")
    a = p.parse_args()
    app = LocalControl(a.adb, a.device, a.helper)
    app.run()

if __name__ == "__main__":
    main()
