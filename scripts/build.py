"""Draws the profile images in assets/. Standard library only.

With GITHUB_TOKEN set it pulls live data from GitHub, otherwise it uses scripts/data.json.
Edit PROJECTS below to change the cards.
"""
import json, os, re, urllib.request
from html import escape
from pathlib import Path

USER = "pramathsherlekar2"
NAME = "PRAMATH SHERLEKAR"
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "data.json"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
LANG = {"TypeScript": "#3b82f6", "Python": "#facc15", "C++": "#ec4899", "JavaScript": "#fde047",
        "CSS": "#a78bfa", "HTML": "#f97316", "Java": "#ef4444", "C": "#94a3b8"}

PROJECTS = [
    ("unprocrastinate", "Unprocrastinate", "TypeScript", "check",
     ["Student productivity app: Eisenhower", "to-do list, habit tracker, event", "calendar and an AI sidekick."]),
    ("reposentinel", "RepoSentinel", "Python", "shield",
     ["Repo health checker. Ranks risks,", "catches leaked secrets, suggests", "fixes and scores a repo 0 to 100."]),
]

FONT = {
 "A": "01110 10001 10001 11111 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111",
 "H": "10001 10001 10001 11111 10001 10001 10001", "K": "10001 10010 10100 11000 10100 10010 10001",
 "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
 "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
 "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
 "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
 "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
 "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
 "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
 "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
}


def bitmap(rows, x, y, s, colors):
    """Rows of characters -> rects; each character is a key in colors, others are blank."""
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            k = i
            while k < len(row) and row[k] == row[i]:
                k += 1
            if row[i] in colors:
                out.append(f'<rect x="{x+i*s:g}" y="{y+j*s:g}" width="{(k-i)*s:g}" height="{s:g}" fill="{colors[row[i]]}"/>')
            i = k
    return "".join(out)


def pixels(text, x, y, s, color):
    out = ""
    for ch in text:
        if ch in FONT:
            out += bitmap(FONT[ch].split(), x, y, s, {"1": color})
        x += 6 * s
    return out


def fetch(token):
    q = """query($u:String!){user(login:$u){
      contributionsCollection{totalCommitContributions totalPullRequestContributions
        contributionCalendar{weeks{contributionDays{contributionCount}}}}
      repositories(first:50,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
        totalCount nodes{name primaryLanguage{name}
          defaultBranchRef{target{... on Commit{history(first:15){nodes{messageHeadline committedDate author{name}}}}}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": USER})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"):
        raise SystemExit(res["errors"])
    u = res["data"]["user"]
    c, r = u["contributionsCollection"], u["repositories"]
    best = run = 0
    for w in c["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            run = run + 1 if d["contributionCount"] else 0
            best = max(best, run)
    langs, commits = [], []
    for n in r["nodes"]:
        lang = (n["primaryLanguage"] or {}).get("name")
        if lang and lang not in langs:
            langs.append(lang)
        if n["name"] == USER or not n["defaultBranchRef"]:
            continue
        for h in n["defaultBranchRef"]["target"]["history"]["nodes"]:
            if not h["messageHeadline"].startswith("Merge ") and "[bot]" not in (h["author"]["name"] or ""):
                commits.append((h["committedDate"], n["name"], h["messageHeadline"]))
    commits.sort(reverse=True)
    return {"commits": c["totalCommitContributions"], "prs": c["totalPullRequestContributions"],
            "repos": r["totalCount"], "streak": best, "languages": langs[:6],
            "log": [[a, b] for _, a, b in commits[:12]]}


def room(d):
    o = []
    def p(x, y, w, h, c, extra=""):  # 1 unit = 4px
        o.append(f'<rect x="{x*4:g}" y="{y*4:g}" width="{w*4:g}" height="{h*4:g}" fill="{c}"{extra}/>')
    p(0, 0, 200, 105, "#231942")
    for x in range(0, 200, 10):
        p(x, 0, 5, 84, "#271d49")
    p(0, 82, 200, 2, "#120c26"); p(0, 84, 200, 21, "#4a2c3f")
    for y in (90, 97):
        p(0, y, 200, .5, "#3a2133")
    for x, y in ((30, 84), (95, 84), (160, 84), (62, 90.5), (128, 90.5), (20, 97.5), (110, 97.5), (175, 97.5)):
        p(x, y, .5, 6.2, "#3a2133")
    # window: night sky, moon, skyline
    p(7, 20, 42, 36, "#7a5560"); p(9, 22, 38, 32, "#0f1b4c"); p(9, 40, 38, 14, "#1d2f6f")
    for i, (x, y) in enumerate(((13, 26), (20, 31), (26, 25), (31, 34), (16, 37), (43, 38))):
        p(x, y, 1, 1, "#fff7d6", f' class="tw" style="animation-delay:{i*.6}s"')
    o.append(bitmap([".###.", "#####", "#####", "#####", ".###."], 148, 100, 6, {"#": "#ffe9a8"}))
    for x, y, w in ((9, 46, 6), (15, 42, 7), (22, 48, 6), (28, 44, 7), (35, 47, 5), (40, 41, 7)):
        p(x, y, w, 54-y, "#0a1033")
        p(x+1.5, y+2, 1, 1, "#ffcf5c"); p(x+3.5, y+4, 1, 1, "#ffcf5c")
    p(27.5, 22, 1, 32, "#7a5560"); p(9, 38, 38, 1, "#7a5560"); p(5, 56, 46, 2, "#9a6d74")
    # string lights and name
    for i in range(20):
        x, dip = 5 + i*10, (0, 1, 2, 1)[i % 4]
        p(x-5, 2+dip, 10, .5, "#120c26")
        p(x, 2.5+dip, 1.5, 2, ("#ff7aa2", "#ffcf5c", "#7ee7c7", "#8fb8ff")[i % 4], f' class="tw" style="animation-delay:{i%4*.5}s"')
    s, w = 3.5, (len(NAME)*6-1)*3.5
    o.append(f'<rect x="{400-w/2-14}" y="32" width="{w+28}" height="45" fill="#120c26"/><rect x="{400-w/2-10}" y="36" width="{w+20}" height="37" fill="#fff1d6"/>')
    o.append(pixels(NAME, 400-w/2, 42, s, "#3b1f4a"))
    # desk, monitor
    p(52, 72, 98, 3, "#c97b4a"); p(52, 75, 98, 1.5, "#8f4f34")
    for x in (55, 143):
        p(x, 76.5, 4, 14, "#8f4f34")
    p(124, 76.5, 19, 10, "#a55f3b"); p(131, 80, 5, 1, "#ffcf5c")
    p(94, 64, 12, 6, "#3d3560"); p(86, 70, 28, 2, "#51477c")
    p(62, 23, 76, 42, "#51477c"); p(64, 25, 72, 37, "#0b1020")
    p(133, 63, 2, 1, "#7ee7c7")
    rows = [(n, m) for n, m in d["log"]] or [("git", "no commits yet")]
    lines = []
    for n, m in rows:
        m = re.sub(r"^\w+(\([^)]*\))?!?: ", "", m)  # drop "feat(x): " prefixes
        room_left = max(8, 37 - len(n))
        m = m if len(m) <= room_left else m[:room_left-1] + "…"
        lines.append(f'<tspan fill="#ffcf5c">{escape(n)}</tspan><tspan fill="#7ee7c7"> {escape(m)}</tspan>')
    H = 17 * len(lines)
    text = "".join(f'<text x="264" y="{133+17*i}" xml:space="preserve">{l}</text>' for i, l in enumerate(lines*2 + lines[:7]))
    o.append(f'<text x="264" y="115" font-family="{MONO}" font-size="12" fill="#8fb8ff">$ git log --oneline<tspan class="cur"> ▌</tspan></text>')
    o.append(f'<svg x="256" y="121" width="288" height="123" viewBox="256 121 288 123"><g class="scroll" font-family="{MONO}" font-size="12">{text}</g></svg>')
    # lamp, mug
    o.append('<path class="glow" d="M208 248 L244 248 L262 288 L190 288Z" fill="#ffcf5c" opacity=".22"/>')
    p(53, 70, 7, 2, "#8f7fc4"); p(55.75, 62, 1.5, 9, "#8f7fc4"); p(51, 57, 11, 5, "#ff7aa2")
    p(141, 67, 5, 5, "#7ee7c7"); p(146, 68, 2, 1, "#7ee7c7"); p(147, 69, 1, 2, "#7ee7c7"); p(146, 70.5, 1, 1, "#7ee7c7")
    for i, x in enumerate((142, 144)):
        p(x, 62-i, .75, 3, "#ffffff", f' class="steam" style="animation-delay:{i}s"')
    # clock and shelves
    o.append(bitmap(["..####..", ".######.", "########", "########", "########", "########", ".######.", "..####.."], 660, 84, 6, {"#": "#fff1d6"}))
    p(170.5, 23, 1, 4.5, "#3b1f4a"); p(170.5, 27, 4, 1, "#3b1f4a")
    p(153, 52, 40, 2, "#c97b4a"); p(153, 69, 40, 2, "#c97b4a")
    x = 155
    for i, l in enumerate(d["languages"]):
        h = (11, 9, 12, 10, 8, 11)[i % 6]
        p(x, 52-h, 4, h, LANG.get(l, "#7ee7c7"))
        p(x, 52-h+2, 4, 1, "#fff1d6"); x += 4.5
    p(184, 47, 6, 5, "#c0567a")
    o.append(bitmap(["..g..", "g.g.g", ".ggg.", "..g.."], 734, 172, 4, {"g": "#5fd38d"}))
    p(157, 59, 9, 10, "#51477c"); p(158, 60, 7, 8, "#0f1b4c"); p(160, 62, 3, 3, "#ffcf5c")
    p(171, 64, 14, 5, "#8fb8ff"); p(171, 66, 14, 1, "#fff1d6")
    # floor plant
    o.append(bitmap(["....g....", ".g..g..g.", ".gg.g.gg.", "..ggggg..", "g...g...g", "ggg.g.ggg", "..ggggg..", "....g...."], 60, 268, 8, {"g": "#4fbf7b"}))
    p(17, 83, 14, 3, "#e0795a"); p(18, 86, 12, 9, "#c4603f")
    # rug and sleeping cat
    p(150, 96, 44, 5, "#c0567a"); p(153, 97.5, 38, 1, "#ffcf5c")
    cat = ["..................o...o.", "..................oo.oo.", "......oooooooooo..ooooo.", "....ooddooddoodooooooooo",
           "...ooooooooooooooodoodoo", "...ooooooooooooooooopooo", "ooooooooooooooooooowwww.", "dddooooooooooooowwoooo.."]
    o.append('<g class="cat">' + bitmap(cat, 640, 354, 4.5, {"o": "#f59e4b", "d": "#8f4f34", "p": "#ff7aa2", "w": "#fff1d6"}) + '</g>')
    for i, (x, y, f) in enumerate(((752, 346, 14), (764, 330, 18), (778, 312, 22))):
        o.append(f'<text class="z" style="animation-delay:{i*.7}s" x="{x}" y="{y}" font-family="{MONO}" font-weight="700" font-size="{f}" fill="#c9b8ff">z</text>')
    css = f"""@keyframes s{{to{{transform:translateY(-{H}px)}}}}@keyframes t{{50%{{opacity:.35}}}}@keyframes c{{50%{{opacity:0}}}}
@keyframes b{{50%{{transform:scaleY(1.05)}}}}@keyframes u{{0%{{opacity:0;transform:translateY(5px)}}50%{{opacity:.6}}100%{{opacity:0;transform:translateY(-5px)}}}}
@keyframes z{{0%,100%{{opacity:.1}}50%{{opacity:1}}}}
.scroll{{animation:s {len(lines)*2.2:g}s linear infinite}}.tw{{animation:t 3s ease-in-out infinite}}.cur{{animation:c 1s steps(1) infinite}}
.cat{{transform-origin:700px 390px;animation:b 3.5s ease-in-out infinite}}.steam{{animation:u 3s ease-in-out infinite}}.z{{animation:z 2.8s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 420" width="800" height="420" role="img" aria-label="Pixel art room at night; the monitor scrolls recent commits">'
            f'<style>{css}</style><clipPath id="r"><rect width="800" height="420" rx="14"/></clipPath><g clip-path="url(#r)" shape-rendering="crispEdges">{"".join(o)}</g></svg>')


def stats(d):
    o = ""
    cells = [(d["commits"], "commits, past year"), (d["prs"], "pull requests"), (d["repos"], "public repos"), (d["streak"], "day best streak")]
    for i, (v, label) in enumerate(cells):
        x = 28 + i*195
        o += pixels(str(v), x, 24, 5, ("#ff7aa2", "#ffcf5c", "#7ee7c7", "#8fb8ff")[i])
        o += f'<text x="{x}" y="86" font-family="{MONO}" font-size="14" fill="#d8cff5">{label}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 106" width="800" height="106" role="img" aria-label="{escape(", ".join(f"{v} {l}" for v, l in cells))}"><rect width="800" height="106" rx="14" fill="#231942"/><g>{o}</g></svg>'


ICONS = {
 "check": ["pppppppppp", "p........p", "p.......wp", "p......wwp", "pw....ww.p", "pww..ww..p", "p.wwww...p", "p..ww....p", "p........p", "pppppppppp"],
 "shield": ["ppppwwpppp", "pp......pp", "p...ww...p", "p..w..w..p", "p..w..w..p", "p.wwwwww.p", "p.wwwwww.p", ".p.wwww.p.", "..p....p..", "...pppp..."],
}


def card(slug, title, lang, icon, desc):
    c = LANG.get(lang, "#7ee7c7")
    body = "".join(f'<text x="22" y="{98+21*i}" font-size="15.5" fill="#d8cff5">{escape(l)}</text>' for i, l in enumerate(desc))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 190" width="390" height="190" role="img" aria-label="{escape(title)}: {escape(" ".join(desc))}">'
            f'<rect width="390" height="190" rx="14" fill="#231942"/><g shape-rendering="crispEdges">{bitmap(ICONS[icon], 22, 20, 5, {"p": c, "w": "#fff1d6"})}</g>'
            f'<g font-family="{SANS}"><text x="88" y="52" font-size="22" font-weight="700" fill="#fff1d6">{escape(title)}</text>{body}'
            f'<rect x="22" y="157" width="11" height="11" fill="{c}"/><text x="41" y="167" font-size="13.5" fill="#d8cff5">{escape(lang)}</text></g></svg>')


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        DATA.write_text(json.dumps(fetch(token), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    d = json.loads(DATA.read_text(encoding="utf-8"))
    out = {"room": room(d), "stats": stats(d), **{p[0]: card(*p) for p in PROJECTS}}
    (ROOT / "assets").mkdir(exist_ok=True)
    for name, svg in out.items():
        (ROOT / "assets" / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
