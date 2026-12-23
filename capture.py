"""Capture real Chrome headless screenshots of TryAllAPI pages via CDP."""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request

import websocket

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9229
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
PROFILE = os.path.join(ROOT, ".chrome-profile")
os.makedirs(ASSETS, exist_ok=True)


def wait_for_cdp():
    for _ in range(60):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=1) as r:
                return json.load(r)
        except Exception:
            time.sleep(0.25)
    raise RuntimeError("CDP not ready")


class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=30, max_size=None)
        self.id = 0

    def call(self, method, params=None):
        self.id += 1
        cid = self.id
        self.ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def eval(self, expr):
        res = self.call("Runtime.evaluate", {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": True,
        })
        return res.get("result", {}).get("value")

    def navigate(self, url, wait=6):
        self.call("Page.navigate", {"url": url})
        time.sleep(wait)
        for _ in range(40):
            if self.eval("document.readyState") == "complete":
                break
            time.sleep(0.25)
        time.sleep(1.5)

    def shot(self, name, full=False):
        params = {"format": "png"}
        if full:
            params["captureBeyondViewport"] = True
        data = self.call("Page.captureScreenshot", params)["data"]
        path = os.path.join(ASSETS, name)
        with open(path, "wb") as f:
            f.write(base64.b64decode(data))
        print("saved", path, os.path.getsize(path))


def main():
    proc = subprocess.Popen([
        CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
        f"--remote-debugging-port={PORT}", f"--user-data-dir={PROFILE}",
        "--window-size=1440,1000", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ver = wait_for_cdp()
        browser = CDP(ver["webSocketDebuggerUrl"])
        target = browser.call("Target.createTarget", {"url": "about:blank"})
        page = CDP(f"ws://127.0.0.1:{PORT}/devtools/page/{target['targetId']}")
        page.call("Page.enable")
        page.call("Runtime.enable")
        page.call("Emulation.setDeviceMetricsOverride", {
            "width": 1440, "height": 1000, "deviceScaleFactor": 1, "mobile": False,
        })

        page.navigate("https://tryallapi.com/pricing", wait=7)
        page.shot("pricing-home.png")

        # Search key models using the real search box (React-compatible input event)
        searches = [
            ("gpt-6.3-astra", "search-gpt-6-3-astra.png"),
            ("claude-opus-5-6", "search-claude-opus-5-6.png"),
            ("claude-sonnet-5-6", "search-claude-sonnet-5-6.png"),
            ("claude-opus-5-5", "search-claude-opus-5-5.png"),
        ]
        for query, fname in searches:
            expr = """(() => {
              const el = document.querySelector('input[placeholder="搜索模型名称、厂商或支持能力"]');
              if (!el) return 'NO_INPUT';
              const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
              setter.call(el, %s);
              el.dispatchEvent(new Event('input', {bubbles: true}));
              return el.value;
            })()""" % json.dumps(query)
            print("search", query, "->", page.eval(expr))
            time.sleep(1.8)
            page.shot(fname)
            # Count visible model cards that mention the query
            cnt = page.eval("""(() => {
              const t = document.body.innerText;
              return (t.match(/%s/gi) || []).length;
            })()""" % query.replace("-", "\\-"))
            print("  visible mentions:", cnt)

        # Clear search, then click the first "立即体验" button to capture real try flow
        page.eval("""(() => {
          const el = document.querySelector('input[placeholder="搜索模型名称、厂商或支持能力"]');
          const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
          setter.call(el, '');
          el.dispatchEvent(new Event('input', {bubbles: true}));
        })()""")
        time.sleep(1.5)
        clicked = page.eval("""(() => {
          const btns = [...document.querySelectorAll('button')].filter(b => b.innerText.includes('立即体验'));
          if (!btns.length) return 'NO_BTN';
          btns[0].click();
          return 'CLICKED:' + btns.length;
        })()""")
        print("try button:", clicked)
        time.sleep(3)
        print("url after click:", page.eval("location.href"))
        page.shot("try-experience.png")

        # Docs & homepage
        page.navigate("https://docs.tryallapi.com/", wait=6)
        page.shot("docs-home.png")
        page.navigate("https://tryallapi.com/", wait=6)
        page.shot("site-home.png")

        browser.call("Target.closeTarget", {"targetId": target["targetId"]})
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
