#!/usr/bin/env python3
"""Draw the SVGs for the profile README. Stdlib only.

  python3 generate.py static assets   header and project cards
  python3 generate.py live out        stats, merged PRs, contribution flight (needs GH_TOKEN)
"""
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html import escape

USER = "ARYAMANN7279"
SKIP_OWNERS = ["ARYAMANN7279"]  # solo repos; team projects count
TEAM_OWNER, TEAM_PUBLIC = "aamirepe", "aamirepe/Concord---CS455-Course-Project"
PRIVATE_TEAM_PRS = 2  # merged in a private team repo that the Actions token cannot see
LABELS = {TEAM_PUBLIC: "Concord (team project)"}

THEMES = {
    "dark": dict(bg="#0b1120", panel="#111a2e", line="#23314f", text="#e6edf7", dim="#8b9ab8",
                 a="#38bdf8", b="#f59e0b", c="#34d399",
                 cells=["#16213a", "#0c4a6e", "#0369a1", "#0ea5e9", "#7dd3fc"]),
    "light": dict(bg="#f8fafc", panel="#ffffff", line="#dbe3ef", text="#0f172a", dim="#5b6b88",
                  a="#0284c7", b="#d97706", c="#059669",
                  cells=["#e9eff8", "#bae6fd", "#7dd3fc", "#38bdf8", "#0369a1"]),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def svg(w, h, t, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}{css}'
            '@media (prefers-reduced-motion:reduce){*{animation:none!important}.ln:first-of-type{opacity:1}}</style>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'{body}</svg>')


def txt(x, y, s, size, fill, weight=400, anchor="start", cls=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" class="{cls}">{escape(s)}</text>')


def header(t):
    w, h, cx, cy = 1000, 290, 790, 148
    out = []
    for i in range(11):
        y0 = 38 + i * 21.5
        d = y0 - cy
        pts = []
        for x in range(520, 992, 8):
            bump = 58 * math.exp(-((x - cx) / 105) ** 2) * math.exp(-abs(d) / 85)
            pts.append(f"{x},{y0 + math.copysign(bump, d or 1):.1f}")
        col = t["a"] if d < 0 else t["b"]
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="1.6" '
                   f'stroke-linecap="round" opacity=".75" class="flow" '
                   f'style="animation-duration:{1.1 + abs(d) / 130:.2f}s"/>')
    up, lo = [], []
    for k in range(41):
        u = k / 40
        yt = 5 * 0.12 * (0.2969 * u ** .5 - .126 * u - .3516 * u ** 2 + .2843 * u ** 3 - .1036 * u ** 4) * 190
        up.append(f"{cx - 95 + u * 190:.1f},{cy - yt:.1f}")
        lo.append(f"{cx - 95 + u * 190:.1f},{cy + yt:.1f}")
    out.append(f'<g class="foil"><polygon points="{" ".join(up + lo[::-1])}" fill="{t["panel"]}" '
               f'stroke="{t["text"]}" stroke-width="1.8" transform="rotate(8 {cx} {cy})"/></g>')
    out += [txt(48, 92, "Aryamann Srivastava", 42, t["text"], 700),
            txt(48, 128, "IIT Kanpur · Aerospace Engineering", 19, t["dim"]),
            txt(48, 154, "Minors in Machine Learning and Computer Systems", 19, t["dim"]),
            f'<rect x="48" y="186" width="60" height="3" rx="1.5" fill="{t["a"]}"/>']
    lines = ["$ ex swe intern @ microsoft", "$ neural pde surrogates in jax and pytorch",
             "$ open source fixes in scientific python", "$ codeforces expert"]
    out.append("<g>")
    for i, s in enumerate(lines):
        out.append(f'<g class="ln" style="animation-delay:{i * 3}s">{txt(48, 232, s, 16, t["c"], cls="m")}</g>')
    out.append("</g>")
    css = ('.flow{stroke-dasharray:26 14;animation:f linear infinite}@keyframes f{to{stroke-dashoffset:-40}}'
           '.foil{animation:p 5s ease-in-out infinite}@keyframes p{50%{transform:translateY(-7px)}}'
           '.ln{opacity:0;animation:l 12s infinite}@keyframes l{0%,23%{opacity:1}25%,100%{opacity:0}}')
    return svg(w, h, t, "".join(out), css)


def art_aurora(t):
    o = []
    for i, (x, y, d) in enumerate([(120, 78, 9), (250, 66, 13), (375, 84, 11)]):
        arcs = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{t["a"] if i != 1 else t["b"]}" '
                       f'stroke-width="2" stroke-dasharray="{r * 4} {r * 2.28:.0f}" opacity="{1 - r / 80:.2f}"/>'
                       for r in (16, 31, 47))
        sign = -1 if i == 1 else 1
        o.append(f'<g>{arcs}<animateTransform attributeName="transform" type="rotate" from="0 {x} {y}" '
                 f'to="{360 * sign} {x} {y}" dur="{d}s" repeatCount="indefinite"/></g>')
    return "".join(o), ""


def art_wake(t):
    def path(amp, off):
        return " ".join(f"{x},{78 + off + amp * (x - 90) / 400 * math.sin(x / 26):.1f}" for x in range(130, 466, 6))
    band = path(46, -13) + " " + " ".join(reversed(path(46, 13).split()))
    o = (f'<polygon points="{band}" fill="{t["a"]}" class="band"/>'
         f'<polyline points="{path(46, 0)}" fill="none" stroke="{t["b"]}" stroke-width="2.5" class="dash"/>'
         f'<path d="M35 80 Q60 48 130 76 Q60 94 35 80Z" fill="{t["panel"]}" stroke="{t["text"]}" stroke-width="1.8"/>')
    return o, ('.band{animation:b 3s ease-in-out infinite}@keyframes b{0%,100%{opacity:.12}50%{opacity:.32}}'
               '.dash{stroke-dasharray:18 8;animation:d 1s linear infinite}@keyframes d{to{stroke-dashoffset:-26}}')


def art_darcy(t):
    o = []
    for i in range(20):
        for j in range(5):
            v = (math.sin(i * .55) + math.cos(j * 1.1 + i * .2) + 2) / 4
            o.append(f'<rect x="{30 + i * 22}" y="{24 + j * 22}" width="19" height="19" rx="4" '
                     f'fill="{t["cells"][min(4, int(v * 5))]}" class="px" style="animation-delay:{(i + j) * .09:.2f}s"/>')
    return "".join(o), '.px{animation:x 3.2s ease-in-out infinite}@keyframes x{50%{opacity:.25}}'


def art_halo(t):
    o = []
    for i in range(4):
        for j in range(2):
            x, y = 40 + i * 110, 22 + j * 62
            o.append(f'<rect x="{x}" y="{y}" width="84" height="44" rx="8" fill="{t["panel"]}" stroke="{t["a"]}" stroke-width="1.6"/>')
            o.append(txt(x + 42, y + 28, f"rank {j * 4 + i}", 12, t["dim"], anchor="middle", cls="m"))
            if i < 3:
                o.append(f'<circle cy="{y + 22}" r="4.5" fill="{t["b"]}"><animate attributeName="cx" '
                         f'values="{x + 86};{x + 108};{x + 86}" dur="1.8s" repeatCount="indefinite"/></circle>')
            if j == 0:
                o.append(f'<circle cx="{x + 42}" r="4.5" fill="{t["c"]}"><animate attributeName="cy" '
                         f'values="{y + 46};{y + 60};{y + 46}" dur="1.8s" repeatCount="indefinite"/></circle>')
    return "".join(o), ""


CARDS = [
    ("aurora", art_aurora, "Aurora from scratch", "JAX · neural PDE surrogates",
     "Microsoft's Aurora architecture rebuilt from primitives.", "Pretraining halved the next-step error."),
    ("realpde", art_wake, "RealPDE Track 1", "PyTorch · NeurIPS 2026 challenge",
     "FNO ensemble forecasting a real airfoil wake", "with calibrated uncertainty bounds."),
    ("darcy", art_darcy, "FNO for Darcy flow", "PyTorch · PDEBench · team project",
     "51% lower error than a tuned MLP baseline", "with 10x fewer parameters."),
    ("haloflow", art_halo, "HaloFlow", "C · MPI · SLURM · team project",
     "Distributed 3-D stencil with non-blocking halo exchange", "benchmarked on PARAM Rudra with 32 to 96 processes."),
]


def card(t, art, title, tag, l1, l2):
    body, css = art(t)
    body += (f'<line x1="0" x2="490" y1="152" y2="152" stroke="{t["line"]}"/>'
             + txt(24, 188, title, 22, t["text"], 650) + txt(24, 214, tag, 13.5, t["a"], cls="m")
             + txt(24, 248, l1, 15, t["dim"]) + txt(24, 270, l2, 15, t["dim"]))
    return svg(490, 294, t, body, css)


def api(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                                          "Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors") or out.get("incomplete_results"):
        raise SystemExit(f"bad API answer, keeping the old images: {str(out)[:400]}")
    return out


def fetch():
    q = f"is:pr is:merged is:public author:{USER} " + " ".join(f"-user:{o}" for o in SKIP_OWNERS)
    prs, page = [], 1
    while True:
        r = api("https://api.github.com/search/issues?per_page=100&page=%d&q=%s" % (page, urllib.parse.quote(q)))
        prs += r["items"]
        if len(prs) >= r["total_count"] or not r["items"]:
            break
        page += 1
    repos = Counter(p["repository_url"].split("/repos/")[1] for p in prs)
    # once that repo goes public the search finds it, so stop adding it by hand
    if not any(r.startswith(TEAM_OWNER + "/") and r != TEAM_PUBLIC for r in repos):
        repos["private team project"] = PRIVATE_TEAM_PRS
    g = api("https://api.github.com/graphql", {"query": '''query($u:String!){user(login:$u){contributionsCollection{
      contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}''',
                                               "variables": {"u": USER}})
    cal = g["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return repos, cal


def stats(t, repos, cal):
    items = [(str(sum(repos.values())), "pull requests merged"), (str(len(repos)), "projects"),
             (f'{cal["totalContributions"]:,}', "contributions this year"), ("1630", "Codeforces rating")]
    o = []
    for i, (n, label) in enumerate(items):
        x = 125 + i * 250
        o.append(f'<g class="up" style="animation-delay:{i * .18:.2f}s">'
                 + txt(x, 76, n, 46, [t["a"], t["b"], t["c"], t["a"]][i], 700, "middle")
                 + txt(x, 110, label, 15, t["dim"], anchor="middle") + "</g>")
        if i:
            o.append(f'<line x1="{i * 250}" x2="{i * 250}" y1="34" y2="114" stroke="{t["line"]}"/>')
    return svg(1000, 148, t, "".join(o),
               '.up{animation:u .9s ease-out both}@keyframes u{from{opacity:0;transform:translateY(14px)}}')


def oss(t, repos):
    top = repos.most_common(10)
    more = len(repos) - len(top)
    h = 88 + len(top) * 34 + (26 if more else 0)
    m = max(n for _, n in top)
    o = [txt(30, 42, "Merged", 20, t["text"], 650),
         txt(970, 42, "updated " + datetime.now(timezone.utc).strftime("%d %b %Y"), 13, t["dim"], anchor="end", cls="m")]
    for i, (name, n) in enumerate(top):
        y = 74 + i * 34
        bw = max(14, 590 * n / m)
        o.append(txt(30, y + 14, LABELS.get(name, name), 14.5, t["text"], cls="m"))
        o.append(f'<rect x="330" y="{y}" width="{bw:.0f}" height="19" rx="6" fill="{t["a"] if name.startswith("theochem/") else t["b"]}" '
                 f'class="bar" style="animation-delay:{i * .12:.2f}s"/>')
        o.append(txt(342 + bw, y + 15, str(n), 14, t["dim"], 600))
    if more:
        o.append(txt(30, h - 26, f"and {more} more", 14, t["dim"], cls="m"))
    return svg(1000, h, t, "".join(o),
               '.bar{transform-origin:330px 0;animation:g 1.1s cubic-bezier(.2,.8,.2,1) both}@keyframes g{from{transform:scaleX(0)}}')


def flight(t, cal):
    weeks = cal["weeks"][-53:]
    vals = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    cuts = [vals[int(len(vals) * q)] for q in (.25, .5, .75)] if vals else [1, 2, 3]
    x0, y0, s, dur = 40, 58, 17.4, 16
    o = [txt(30, 36, "A year of contributions at cruising altitude", 20, t["text"], 650)]
    for i, w in enumerate(weeks):
        for j, d in enumerate(w["contributionDays"]):
            c = d["contributionCount"]
            lvl = 0 if not c else 1 + sum(c > k for k in cuts)
            cls = f' class="c" style="animation-delay:{dur * i / 58:.2f}s"' if c else ""
            o.append(f'<rect x="{x0 + i * s:.1f}" y="{y0 + j * s:.1f}" width="13.5" height="13.5" rx="3.5" '
                     f'fill="{t["cells"][lvl]}"{cls}/>')
    py = y0 + 7 * s + 30
    o.append(f'<g><path d="M26 0C26-3 22-4 16-4H4L-8-22H-14L-6-4H-18L-24-12H-28L-25 0L-28 12H-24L-18 4H-6L-14 22H-8L4 4H16C22 4 26 3 26 0Z" fill="{t["b"]}"/>'
             f'<line x1="-32" x2="-130" y1="0" y2="0" stroke="{t["b"]}" stroke-width="2" stroke-dasharray="10 7" opacity=".5"/>'
             f'<animateTransform attributeName="transform" type="translate" values="-40 {py:.0f};1180 {py:.0f}" dur="{dur}s" repeatCount="indefinite"/></g>')
    return svg(1000, int(py + 40), t, "".join(o),
               f'.c{{animation:k {dur}s infinite}}@keyframes k{{0%{{opacity:1}}3%{{opacity:.2}}10%,100%{{opacity:1}}}}')


def main():
    mode, dest = sys.argv[1], sys.argv[2]
    os.makedirs(dest, exist_ok=True)
    files = {}
    if mode == "static":
        for n, t in THEMES.items():
            files[f"header-{n}.svg"] = header(t)
            for slug, *rest in CARDS:
                files[f"{slug}-{n}.svg"] = card(t, *rest)
    else:
        repos, cal = fetch()
        if set(repos) <= {"private team project"}:
            raise SystemExit("no merged PRs returned, keeping the old images")
        for n, t in THEMES.items():
            files[f"stats-{n}.svg"] = stats(t, repos, cal)
            files[f"oss-{n}.svg"] = oss(t, repos)
            files[f"flight-{n}.svg"] = flight(t, cal)
    for name, data in files.items():
        with open(os.path.join(dest, name), "w") as f:
            f.write(data)
    print("wrote", len(files), "files to", dest)


if __name__ == "__main__":
    main()
