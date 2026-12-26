"""Print posts to <slug>/paper.pdf, closing the gaps that tall figures leave.

  python make_pdf.py <slug>...      print these posts
  python make_pdf.py --all          print every post in posts.json

A figure that does not fit at the foot of a page moves to the next one and leaves a hole
behind it. For each figure, table or box this tries what a typesetter would: print it a
little smaller (never below MIN_ZOOM), or let the text that follows it come first.
It keeps a change only when the pages come out fuller. Figures stay in order, and the web
page itself is not touched.

Needs Google Chrome, and: pip install pymupdf numpy websocket-client
"""
import base64
import collections
import functools
import http.server
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import numpy as np
import pymupdf
import websocket

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = 88        # a page filled to this share of its height counts as full
MIN_ZOOM = .78   # smaller than this and figure text gets hard to read

SETUP = """(() => {
  document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager');
  const s = document.createElement('style'); s.media = 'print';
  s.textContent = 'article [data-z][data-z] { zoom: var(--z) !important; width: calc(100% * var(--z)) !important; max-width: none !important; margin-left: auto !important; margin-right: auto !important; }' +
    // long boxes and tables may run over a page, a row or a point at a time
    'nav.toc, .findings, table, .s-tw { break-inside: auto !important; } .findings > p:first-child { break-after: avoid; break-inside: avoid; } nav.toc li, .findings li, tr, .audit-grid > * { break-inside: avoid !important; }' +
    'nav.toc .toc-h { padding: 6px 0 !important; break-after: avoid; } nav.toc a { margin: 0 !important; padding: 3px 0 !important; font-size: 13px !important; } nav.toc li.l3 { display: none; }' +
    '.pdf-tight .refs, .pdf-tight .refs li { font-size: 11px !important; line-height: 1.3 !important; } .pdf-tight .refs li { margin: 0 0 3px !important; } .pdf-tight .cite pre { margin: 4px 0 8px !important; padding: 6px 12px !important; }' +
    '.pdf-mark { position: absolute; font: 2px/1 monospace !important; color: #fff; }';
  document.head.append(s);
  const plain = new Set(['P', 'UL', 'OL', 'H2', 'H3', 'HR', 'NAV', 'SPAN']);
  window.blocks = [...document.querySelector('article').children].filter(e => !plain.has(e.tagName) && e.offsetHeight > 120);
  window.home = blocks.map(b => { const a = document.createComment(''); b.after(a); return a; });
  // a tiny label in each block says which page it landed on; taken out before the final print
  window.marks = on => { document.querySelectorAll('.pdf-mark').forEach(m => m.remove());
    if (on) blocks.forEach((b, k) => { const m = document.createElement('span'); m.className = 'pdf-mark'; m.textContent = `<<${k}>>`; b.prepend(m); }); };
  marks(true);
  // lay the article out by plan: each block k at zoom z, with n of the following elements ahead of it
  window.arrange = plan => {
    blocks.forEach((b, k) => home[k].before(b));
    return plan.every(([z, n], k) => {
      const b = blocks[k];
      if (z < 1) { b.dataset.z = ''; b.style.setProperty('--z', z); } else { delete b.dataset.z; b.style.removeProperty('--z'); }
      if (!n) return true;
      if (b.tagName !== 'FIGURE') return false;   // tables and equations belong where they are
      for (let i = 0; i < n; i++) {
        const e = b.nextElementSibling;
        if (!e || ['FIGURE', 'HR'].includes(e.tagName)) return false;
        e.after(b);
      }
      return !/^H/.test(b.previousElementSibling.tagName);   // never between a heading and its text
    });
  };
  return blocks.length;
})()"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Chrome:
    def __init__(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.profile = tempfile.mkdtemp(prefix="make-pdf-")
        self.proc = subprocess.Popen(
            [shutil.which("google-chrome") or shutil.which("chromium") or "chrome", "--headless=new", "--disable-gpu",
             "--no-sandbox", f"--user-data-dir={self.profile}", f"--remote-debugging-port={port}", "--window-size=1440,900", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(150):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
                break
            except OSError:
                time.sleep(.1)
        self.ws = websocket.create_connection(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"], timeout=180)
        self.n = 0

    def call(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == self.n:
                if "error" in m:
                    sys.exit(f"{method}: {m['error']['message']}")
                return m["result"]

    def js(self, expr):
        r = self.call("Runtime.evaluate", expression=expr, returnByValue=True)
        if "exceptionDetails" in r:
            sys.exit(r["exceptionDetails"]["exception"].get("description", expr[:80]))
        return r["result"].get("value")

    def until(self, expr, what):
        for _ in range(120):
            if self.js(expr):
                return
            time.sleep(.5)
        sys.exit(f"gave up waiting for {what}")

    def close(self):
        self.proc.kill()
        shutil.rmtree(self.profile, ignore_errors=True)


def look(pdf):
    """How far down each page the ink goes, in percent, and the page each block starts on."""
    pages, where = [], {}
    for n, page in enumerate(pymupdf.open(stream=pdf, filetype="pdf")):
        pix = page.get_pixmap(dpi=30, colorspace=pymupdf.csGRAY)
        a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width]
        rows = np.where((a[:int(pix.height * .95)] < 215).any(1))[0]
        pages.append(int(100 * rows.max() / pix.height) if len(rows) else 0)
        for k in re.findall(r"<<(\d+)>>", page.get_text()):
            where.setdefault(int(k), n)
    return pages, where


def letters(pdf):
    """Every letter and digit printed, page marks aside, to check that nothing was dropped."""
    text = "".join(p.get_text() for p in pymupdf.open(stream=pdf, filetype="pdf"))
    return collections.Counter(ch for ch in re.sub(r"<<\d+>>", "", text).lower() if ch.isalnum())


def cost(pages, plan, n):
    """Pages up to n are being settled now; the ones after it still get their turn, so they count for less."""
    gaps = sum(max(0, FULL - f) ** 2 * (1 if i <= n else .2) for i, f in enumerate(pages[:-1]))
    return gaps + 30 * len(pages) + sum(900 * (1 - z) + 40 * n for z, n in plan)


def fit(c):
    def show():
        return base64.b64decode(c.call("Page.printToPDF", printBackground=True, preferCSSPageSize=True)["data"])

    before, _ = look(show())
    plan = [(1, 0)] * c.js(SETUP)
    c.until("[...document.images].every(i => i.complete)", "pictures")
    time.sleep(1)
    first = show()
    pages, where = look(first)
    n = 0
    while n < len(pages) - 1:
        if pages[n] >= FULL - 6:
            n += 1
            continue
        # the block that did not fit here, and those already on this page that could make room
        late = [k for k, p in sorted(where.items()) if p == n + 1][:1]
        here = [k for k, p in sorted(where.items()) if p == n]
        tries = [(k, z / 100, m) for k in late for m in range(6) for z in (100, 92, 84, int(MIN_ZOOM * 100))]
        tries += [(k, z / 100, plan[k][1]) for k in here for z in (92, 84)]
        best, pick = cost(pages, plan, n), None
        for k, z, m in tries:
            trial = plan[:k] + [(z, m)] + plan[k + 1:]
            if trial != plan and c.js(f"arrange({json.dumps(trial)})"):
                f, w = look(show())
                if cost(f, trial, n) < best - 20:
                    best, pick = cost(f, trial, n), (trial, f, w)
        if pick:
            plan, pages, where = pick
        n += 1
    c.js(f"arrange({json.dumps(plan)})")
    if pages[-1] < 25:   # a last page with two lines on it: set the references a little tighter
        c.js("document.body.classList.add('pdf-tight')")
        if len(look(show())[0]) == len(pages):
            c.js("document.body.classList.remove('pdf-tight')")
    c.js("marks(false)")
    pdf = show()
    # a table that no longer runs over a page loses its repeated heading, and that is fine
    heads = collections.Counter(ch for ch in c.js("[...document.querySelectorAll('thead')].map(t => t.textContent).join('')").lower() if ch.isalnum())
    lost = letters(first) - letters(pdf) - heads
    assert sum(lost.values()) < 5, f"text went missing while fitting: {lost}"
    return pdf, before, look(pdf)[0], plan


def main(argv):
    slugs = [p["slug"] for p in json.load(open(os.path.join(HERE, "posts.json"), encoding="utf-8"))] if argv == ["--all"] else argv
    if not slugs:
        sys.exit(__doc__)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=HERE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for slug in slugs:
        slug = slug.strip("/")
        c = Chrome()
        try:
            c.call("Page.enable")
            # moving a figure restarts its fade-in, and it would print at the first, empty frame
            c.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
            c.call("Page.navigate", url=f"http://127.0.0.1:{server.server_port}/{slug}/")
            c.until(f"location.pathname === '/{slug}/' && document.readyState === 'complete' && !!document.querySelector('footer')", slug)
            time.sleep(4)   # opening animations settle on their last frame
            pdf, before, after, plan = fit(c)
            with open(os.path.join(HERE, slug, "paper.pdf"), "wb") as f:
                f.write(pdf)
            print(f"{slug}\n  before {len(before)} pages {before}\n  after  {len(after)} pages {after}\n  changed {[(k, *p) for k, p in enumerate(plan) if p != (1, 0)]}", flush=True)
        finally:
            c.close()


if __name__ == "__main__":
    main(sys.argv[1:])
