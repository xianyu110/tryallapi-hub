"""Extract real model -> vendor mapping from the TryAllAPI model plaza."""
import json
import os
import subprocess
import time
import urllib.request

from capture import CHROME, PORT, ROOT, CDP, wait_for_cdp

PROFILE = os.path.join(ROOT, ".chrome-profile-vendors")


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
        page.navigate("https://tryallapi.com/pricing", wait=7)

        mapping = {}
        for p in range(1, 16):
            pairs = page.eval("""(() =>
              [...document.querySelectorAll('h3')].map(h => ({
                name: (h.textContent || '').trim(),
                vendor: ((h.nextElementSibling && h.nextElementSibling.textContent) || '').trim()
              })).filter(x => x.vendor)
            )()""") or []
            new = 0
            for x in pairs:
                if x["name"] not in mapping:
                    mapping[x["name"]] = x["vendor"]
                    new += 1
            print("page", p, "cards", len(pairs), "new", new, "total", len(mapping))
            if p == 1:
                print("pagination:", page.eval("""(() =>
                  [...document.querySelectorAll('.semi-page li, .semi-page button')].map(e => ({
                    cls: e.className, label: e.getAttribute('aria-label'), txt: (e.textContent||'').trim()
                  })).slice(0,20)
                )()"""))
            if new == 0 and p > 1:
                break
            clicked = page.eval("""(() => {
              const cands = [...document.querySelectorAll('.semi-page li, .semi-page button, [aria-label*="下一页"], [aria-label*="Next"]')];
              const next = cands.find(e => (e.getAttribute('aria-label')||'').includes('下一页') || (e.className||'').includes('next'));
              if (!next) return 'NONE';
              next.click();
              return 'OK';
            })()""")
            if clicked != "OK":
                print("no next button:", clicked)
                break
            time.sleep(1.5)

        out = os.path.join(ROOT, "vendor_map.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(mapping, f, ensure_ascii=False, indent=2)
        print("saved", out, len(mapping))
        browser.call("Target.closeTarget", {"targetId": target["targetId"]})
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
