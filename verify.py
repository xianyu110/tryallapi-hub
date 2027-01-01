"""Validate generated site links and render screenshots via local HTTP + Chrome CDP."""
import functools
import http.server
import json
import os
import re
import subprocess
import threading
import time
import urllib.request

import capture

capture.PORT = 9230
ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = 8765


def check_links():
    htmls = [os.path.join(ROOT, "index.html"), os.path.join(ROOT, "guide.html")]
    for f in os.listdir(os.path.join(ROOT, "models")):
        if f.endswith(".html"):
            htmls.append(os.path.join(ROOT, "models", f))
    for sub in ("blog", os.path.join("en", "blog")):
        blog_dir = os.path.join(ROOT, sub)
        if os.path.isdir(blog_dir):
            for f in os.listdir(blog_dir):
                if f.endswith(".html"):
                    htmls.append(os.path.join(blog_dir, f))
    missing = []
    for p in htmls:
        s = open(p, encoding="utf-8").read()
        for ref in re.findall(r'(?:href|src)="([^"]+)"', s):
            if ref.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = ref.split("#")[0]
            if not rel:
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(p), rel))
            if not os.path.exists(target):
                missing.append((os.path.basename(p), ref))
    print("HTML files:", len(htmls), "missing refs:", len(missing))
    for m in missing[:20]:
        print("  MISSING", m)
    return not missing


def main():
    ok = check_links()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    print("local server http://127.0.0.1:%d" % PORT)

    proc = subprocess.Popen([
        capture.CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
        "--remote-debugging-port=9230",
        "--user-data-dir=" + os.path.join(ROOT, ".chrome-profile-verify"),
        "--window-size=1440,1000", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ver = capture.wait_for_cdp()
        browser = capture.CDP(ver["webSocketDebuggerUrl"])
        target = browser.call("Target.createTarget", {"url": "about:blank"})
        page = capture.CDP("ws://127.0.0.1:9230/devtools/page/" + target["targetId"])
        page.call("Page.enable")
        page.call("Runtime.enable")
        page.call("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 1000, "deviceScaleFactor": 1, "mobile": False})

        page.navigate("http://127.0.0.1:%d/index.html" % PORT, wait=3)
        print("home cards rendered:", page.eval("document.querySelectorAll('#model-grid .mcard').length"))
        print("home count text:", page.eval("document.getElementById('f-count').textContent"))
        print("home imgs broken:", page.eval("[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length"))
        page.shot("preview-home.png")
        page.eval("document.getElementById('gallery').scrollIntoView()")
        time.sleep(0.8)
        page.shot("preview-gallery.png")

        # Test search filter
        page.eval("""(() => {
          const el = document.getElementById('f-search');
          const s = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
          s.call(el,'claude-opus-5-6'); el.dispatchEvent(new Event('input',{bubbles:true}));
        })()""")
        time.sleep(0.5)
        print("filter 'claude-opus-5-6' cards:", page.eval("document.querySelectorAll('#model-grid .mcard').length"))

        page.navigate("http://127.0.0.1:%d/models/gpt-6.3-astra.html" % PORT, wait=2)
        print("model page imgs broken:", page.eval("[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length"))
        print("model quick answer:", page.eval("(document.getElementById('answer')||{}).innerText ? document.getElementById('answer').innerText.slice(0,60) : 'MISSING'"))
        page.shot("preview-model.png")

        page.navigate("http://127.0.0.1:%d/guide.html" % PORT, wait=2)
        print("guide tables:", page.eval("document.querySelectorAll('main table').length"),
              "faq:", page.eval("document.querySelectorAll('details.faq').length"),
              "imgs broken:", page.eval("[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length"))
        page.shot("preview-guide.png")

        browser.call("Target.closeTarget", {"targetId": target["targetId"]})
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        httpd.shutdown()
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
