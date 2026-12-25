"""Автоматична перевірка колод: налазить текст на текст, вилазить за слайд, слово розірване посередині, дрібний шрифт.

    python3 Tools/slides/perevirka.py "Презентації уроків/7 клас/Урок ІІ-….html" […]     — мовчить, якщо все гаразд"""
import os
import re
import sys
import tempfile

from playwright.sync_api import sync_playwright

JS = r"""() => {
 const S = document.querySelector('.slide'), R = S.getBoundingClientRect(), out = [];
 const top = e => { while (e.parentElement && e.parentElement !== S && !e.parentElement.hasAttribute('data-frame-id')) e = e.parentElement; return e; };
 const items = [];
 for (const p of S.querySelectorAll('p,h2')) {
   const t = p.textContent.trim(); if (!t) continue;
   const rg = document.createRange(); rg.selectNodeContents(p);
   const fs = parseFloat(getComputedStyle(p).fontSize);
   if (fs < 19) out.push('дрібно ' + fs + ': ' + t.slice(0, 40));
   const rs = [...rg.getClientRects()].filter(r => r.width > 2);
   for (const r of rs) {
     if (r.right > R.right - 20 || r.bottom > R.bottom - 12 || r.left < R.left + 20) { out.push('за краєм: ' + t.slice(0, 40)); break; }
   }
   const pr = p.parentElement.getBoundingClientRect();
   if (p.parentElement !== S && pr.width > 40 && rs.some(r => r.right > pr.right + 14 || r.left < pr.left - 3)) out.push('не вміщується: ' + t.slice(0, 40));
   items.push({ p, t, rs, top: top(p) });
   const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
   while (w.nextNode()) {
     const s = w.currentNode.textContent, re = /[\p{L}\d]{3,}/gu; let m;
     while ((m = re.exec(s))) {
       const q = document.createRange(); q.setStart(w.currentNode, m.index); q.setEnd(w.currentNode, m.index + m[0].length);
       const ys = new Set([...q.getClientRects()].map(r => Math.round(r.top)));
       if (ys.size > 1) out.push('розірвано слово: ' + m[0]);
     }
   }
 }
 const hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 6 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 7;
 for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
   if (items[i].top === items[j].top) continue;
   if (items[i].rs.some(a => items[j].rs.some(b => hit(a, b)))) out.push('налазить: «' + items[i].t.slice(0, 30) + '» × «' + items[j].t.slice(0, 30) + '»');
 }
 for (const it of items) {
   for (const r of it.rs) {
     const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
     if (e && e !== S && top(e) !== it.top && !['svg', 'path', 'IMG'].includes(e.tagName) && !e.closest('svg')) {
       const bg = getComputedStyle(e).backgroundColor, im = getComputedStyle(e).backgroundImage;
       const pos = it.top.compareDocumentPosition(top(e));
       if ((pos & 4) && (bg !== 'rgba(0, 0, 0, 0)' || im !== 'none')) { out.push('закрито: ' + it.t.slice(0, 40)); break; }
     }
     if (e && e.tagName === 'IMG' && (it.top.compareDocumentPosition(top(e)) & 4)) { out.push('закрито картинкою: ' + it.t.slice(0, 40)); break; }
   }
 }
 // рамки (таблиці, картки, картинки) частково одна на одній
 const box = [...S.querySelectorAll('*')].filter(e => { const c = getComputedStyle(e); return top(e) === e && c.position === 'absolute' && parseFloat(c.borderTopWidth) > 0 && e.offsetWidth > 90 && e.offsetHeight > 60; }).map(e => ({ e, r: e.getBoundingClientRect() }));
 const inn = (a, b) => a.left >= b.left - 4 && a.right <= b.right + 4 && a.top >= b.top - 4 && a.bottom <= b.bottom + 4;
 for (let i = 0; i < box.length; i++) for (let j = i + 1; j < box.length; j++) {
   const a = box[i].r, b = box[j].r;
   if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 8 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 8 && !inn(a, b) && !inn(b, a)) out.push('рамка на рамці: «' + (box[i].e.textContent.trim().slice(0, 25) || 'картинка') + '» × «' + (box[j].e.textContent.trim().slice(0, 25) || 'картинка') + '»');
 }
 for (const it of items) for (const b of box) {
   if (it.t.length < 3) continue;      // кружечки з номерами
   if (b.e === it.top) continue;
   for (const r of it.rs) { const dy = Math.min(r.bottom, b.r.bottom) - Math.max(r.top, b.r.top), dx = Math.min(r.right, b.r.right) - Math.max(r.left, b.r.left); if (dx > 8 && dy > 6 && dy < r.height - 6) { out.push('текст на краю рамки: ' + it.t.slice(0, 40)); break; } }
 }
 return [...new Set(out)];
}"""


def check(paths):
    bad = 0
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = br.new_page(viewport={"width": 1920, "height": 1080})
        for path in paths:
            src = open(path, encoding="utf-8").read()
            head = re.sub(r"<script\b.*?</script>", "", src[:src.find("<main")], flags=re.S)
            slides = re.findall(r'data-label="([^"]*)".*?(<div class="slide" data-canvas-width.*?)</div></div></section>', src, flags=re.S)
            for i, (lab, sl) in enumerate(slides, 1):
                f = os.path.join(tempfile.gettempdir(), "_perevirka.html")
                open(f, "w", encoding="utf-8").write(head + "<style>html,body{margin:0}[data-frame-id]{opacity:1!important;transform:none!important;visibility:visible!important}</style></head><body>" + sl + "</body></html>")
                pg.goto("file://" + f)
                pg.wait_for_timeout(60)
                for m in pg.evaluate(JS):
                    bad += 1
                    print(f"{os.path.basename(path)[:22]} · {i} «{lab[:40]}» · {m}")
        br.close()
    return bad


if __name__ == "__main__":
    print("зауважень:", check(sys.argv[1:]))
