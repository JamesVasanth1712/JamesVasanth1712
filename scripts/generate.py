"""Generate the btop-style profile dashboard SVGs for the GitHub profile README.

Runs with the standard library only. Uses GITHUB_TOKEN (GraphQL) when present,
otherwise falls back to the public contributions page.
Edit the PROFILE section below to change any text.
"""
import datetime as dt
import html
import json
import os
import re
import urllib.request

LOGIN = "JamesVasanth1712"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

# ----------------------------- PROFILE ---------------------------------
NODE = "jamesvasanth1712@chennai"
ROLE = "DATA ANALYST"

SKILLS = [  # (name, proficiency %, colour)
    ("SQL", 92, "#22d3ee"),
    ("Python", 90, "#f59e0b"),
    ("Power BI", 90, "#facc15"),
    ("Excel / DAX", 88, "#34d399"),
    ("ETL / EDA", 88, "#60a5fa"),
    ("Tableau", 82, "#c084fc"),
    ("Google Analytics", 85, "#fb923c"),
    ("Zoho Analytics", 85, "#f472b6"),
    ("RAG Build", 82, "#2dd4bf"),
    ("Data Modeling", 82, "#a3e635"),
]

PROJECTS = [  # (user, pid, stack, command, args)
    ("genai", 1712, "Python·SQL·RAG·PowerBI", "cag-auditor-bot", "--build & eval RAG pipeline"),
    ("logs", 2025, "Python·SQL·Grafana·Kibana", "sambove-logmon", "--detect errors anomalies rca"),
    ("speech", 3141, "Python·SQL·SpeechAI", "asr-tts-analyzer", "--benchmark stt/tts accuracy"),
    ("events", 4096, "Python·SQL·PowerBI", "gdelt-events", "--eda global event trends"),
]

CAREER = [  # (service, running?, role · dates)
    ("iitm-pravartak.service", True, "Data Analyst | BI Analyst · Sep 2025 – present"),
    ("zudio-trent.service", False, "Junior Data Analyst Intern · Nov – Dec 2024"),
    ("afame-tech.service", False, "Data Analyst Intern · Oct – Nov 2024"),
]

STACK = ["Pandas", "NumPy", "MySQL", "Oracle SQL", "Snowflake", "AWS", "Azure",
         "ETL Pipelines", "Power Query", "Data Cleaning", "Grafana", "Kibana",
         "RAG", "NLP", "ASR/TTS"]

LINKEDIN = "jamesvasanth-s"
EMAIL = "jamesvasanth1712@gmail.com"
# -----------------------------------------------------------------------

FONT = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
BG, CARD, PANEL, LINE = "#0b0f17", "#0d1117", "#0f1520", "#263041"
DIM, TXT, WHITE = "#7d8590", "#c9d1d9", "#f0f6fc"
CYAN, ORANGE, GREEN = "#22d3ee", "#f59e0b", "#34d399"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def esc(s):
    return html.escape(str(s), quote=True)


# ----------------------------- DATA ------------------------------------
def fetch_graphql(token):
    q = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-dashboard"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]


def fetch_public():
    req = urllib.request.Request(
        f"https://github.com/users/{LOGIN}/contributions",
        headers={"User-Agent": "profile-dashboard"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        n = re.match(r"\s*(\d+) contribution", m.group(2))
        tips[m.group(1)] = int(n.group(1)) if n else 0
    days = []
    for m in re.finditer(r"<td[^>]*>", page):
        td = m.group(0)
        d = re.search(r'data-date="([\d-]+)"', td)
        i = re.search(r'id="([^"]+)"', td)
        if d and i:
            days.append((d.group(1), tips.get(i.group(1), 0)))
    days.sort()
    return days


def load_days():
    token = os.environ.get("GITHUB_TOKEN")
    try:
        if token:
            return fetch_graphql(token)
        return fetch_public()
    except Exception as e:  # keep the build green even if GitHub is slow
        print("warning: could not fetch contributions:", e)
        today = dt.datetime.now(IST).date()
        return [((today - dt.timedelta(days=i)).isoformat(), 0) for i in range(364, -1, -1)]


def streaks(days):
    counts = [c for _, c in days]
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # today not counted yet
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, best


# ----------------------------- SVG BITS --------------------------------
def text(x, y, s, fill=TXT, size=13, weight="normal", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


def panel(x, y, w, h, title, color, delay=0.0):
    t = f"┌ {title} ┐"
    tw = len(t) * 7.6 + 18
    return (f'<g class="fade" style="animation-delay:{delay}s">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="{x + 16}" y="{y - 9}" width="{tw}" height="18" fill="{PANEL}"/>'
            + text(x + 25, y + 4, esc(t), color, 12.5, "bold") + "</g>")


def dashboard(days):
    W, H = 1000, 955
    total = sum(c for _, c in days)
    cur, best = streaks(days)
    week = sum(c for _, c in days[-7:])
    now = dt.datetime.now(IST)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{FONT}">',
         "<style>"
         ".fade{}"
         "@keyframes fi{to{opacity:1}}"
         ".blink{animation:bl 1.2s steps(2,start) infinite}@keyframes bl{to{visibility:hidden}}"
         ".pulse{animation:pu 2s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}"
         "</style><defs>"]
    for i, (_, _, col) in enumerate(SKILLS):
        o.append(f'<pattern id="h{i}" width="4" height="4" patternUnits="userSpaceOnUse">'
                 f'<rect width="4" height="4" fill="{col}" fill-opacity=".10"/>'
                 f'<circle cx="1" cy="1" r=".7" fill="{col}" fill-opacity=".55"/></pattern>')
    o.append("</defs>")
    o.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    o.append(text(20, 26, f'<tspan fill="{WHITE}">{LOGIN.lower()}</tspan> / README<tspan fill="{DIM}">.md</tspan>',
                  TXT, 13))
    o.append(f'<rect x="20" y="42" width="960" height="825" rx="12" fill="{CARD}" stroke="{LINE}"/>')

    # header
    o.append(text(48, 76, f'<tspan fill="{CYAN}" font-weight="bold">btop++</tspan>'
                          f'<tspan fill="{DIM}">   node: </tspan><tspan fill="{WHITE}" font-weight="bold">{NODE}</tspan>'))
    o.append(f'<circle class="pulse" cx="560" cy="71" r="4" fill="{GREEN}"/>')
    o.append(text(572, 76, ROLE, GREEN, 12.5, "bold"))
    o.append(text(700, 76, f"STREAK: {cur}d", ORANGE, 12.5, "bold"))
    o.append(text(952, 76, f'<tspan fill="{DIM}">IST</tspan> {now:%d %b %H:%M}', TXT, 12.5, anchor="end"))
    o.append(f'<line x1="48" y1="92" x2="952" y2="92" stroke="{LINE}"/>')

    # skills panel
    px, py, pw, ph = 48, 118, 440, 310
    o.append(panel(px, py, pw, ph, "TOP SKILLS", CYAN, .1))
    bx, bw = px + 175, 175
    for i, (name, pct, col) in enumerate(SKILLS):
        y = py + 42 + i * 27
        fw = bw * pct / 100
        o.append(f'<g class="fade" style="animation-delay:{.2 + i * .08}s">')
        o.append(text(px + 25, y + 5, esc(name), col, 13, "bold"))
        o.append(text(bx - 12, y + 5, "[", col, 14, "bold"))
        o.append(f'<rect x="{bx}" y="{y - 7}" width="{bw}" height="14" fill="url(#h{i})" stroke="{col}" stroke-opacity=".35"/>')
        o.append(f'<rect x="{bx}" y="{y - 7}" width="{fw:.1f}" height="14" fill="{col}">'
                 f'<animate attributeName="width" from="0" to="{fw:.1f}" dur="1.2s" begin="{.3 + i * .1}s" fill="freeze"/></rect>')
        o.append(text(bx + bw + 4, y + 5, "]", col, 14, "bold"))
        o.append(text(px + pw - 22, y + 5, f"{pct}%", TXT, 13, anchor="end"))
        o.append("</g>")

    # activity panel
    ax, ay, aw, ah = 512, 118, 440, 310
    o.append(panel(ax, ay, aw, ah, "WEEKLY ACTIVITY & STREAK", GREEN, .2))
    o.append(text(ax + 22, ay + 40, "Commits / 28d (Braille Telemetry)", DIM, 12.5))
    o.append(text(ax + aw - 22, ay + 40, f"+{week} this week", GREEN, 12.5, "bold", "end"))
    gx, gy, gw, gh = ax + 22, ay + 56, aw - 44, 110
    o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="6" fill="#0b1019" stroke="{LINE}"/>')
    last = days[-28:]
    mx = max([c for _, c in last] + [1])
    step = (gw - 24) / len(last)
    for j, (_, c) in enumerate(last):
        cx = gx + 14 + j * step
        rows = 1 + round(6 * c / mx) if c else 0
        color = CYAN if c else "#1f4b5c"
        o.append(f'<g class="fade" style="animation-delay:{.4 + j * .03}s">')
        for r in range(max(rows, 1)):
            cyy = gy + gh - 12 - r * 10
            for dx in (0, 5):
                o.append(f'<circle cx="{cx + dx:.1f}" cy="{cyy}" r="1.9" fill="{color}"/>')
        o.append("</g>")
    boxes = [("TOTAL", str(total), WHITE, False), ("STREAK", f"{cur}d", ORANGE, True), ("BEST", f"{best}d", GREEN, False)]
    bwid = (aw - 44 - 20) / 3
    for k, (lab, val, col, hot) in enumerate(boxes):
        x = ax + 22 + k * (bwid + 10)
        y = ay + 190
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{bwid:.1f}" height="88" rx="6" '
                 f'fill="{"#1a1408" if hot else "#0b1019"}" stroke="{"#8a5a12" if hot else LINE}"/>')
        o.append(text(x + bwid / 2, y + 42, val, col, 19, "bold", "middle"))
        o.append(text(x + bwid / 2, y + 68, lab, DIM if not hot else ORANGE, 11, anchor="middle",
                      extra='letter-spacing="1.5"'))

    # projects panel
    qx, qy, qw, qh = 48, 458, 904, 205
    o.append(panel(qx, qy, qw, qh, "ps aux | grep projects", ORANGE, .3))
    cols = [(qx + 25, "USER"), (qx + 120, "PID"), (qx + 185, "STAT"), (qx + 250, "STACK"), (qx + 490, "COMMAND")]
    for x, h in cols:
        o.append(text(x, qy + 42, h, DIM, 12, "bold"))
    o.append(f'<line x1="{qx + 22}" y1="{qy + 54}" x2="{qx + qw - 22}" y2="{qy + 54}" stroke="{LINE}"/>')
    ucol = [CYAN, ORANGE, "#c084fc", "#60a5fa"]
    for i, (user, pid, stack, cmd, args) in enumerate(PROJECTS):
        y = qy + 80 + i * 32
        o.append(f'<g class="fade" style="animation-delay:{.5 + i * .12}s">')
        o.append(text(qx + 25, y, user, ucol[i % 4], 13, "bold"))
        o.append(text(qx + 120, y, pid, DIM, 13))
        o.append(text(qx + 185, y, "R+", GREEN, 13))
        o.append(text(qx + 250, y, esc(stack), TXT, 12.5))
        o.append(text(qx + 490, y, f'<tspan fill="{WHITE}" font-weight="bold">{esc(cmd)}</tspan> '
                                   f'<tspan fill="{DIM}">{esc(args)}</tspan>', TXT, 13))
        if i < len(PROJECTS) - 1:
            o.append(f'<line x1="{qx + 22}" y1="{y + 12}" x2="{qx + qw - 22}" y2="{y + 12}" stroke="{LINE}" stroke-opacity=".5"/>')
        o.append("</g>")

    # career panel
    cx0, cy0, cw, ch = 48, 693, 500, 150
    o.append(panel(cx0, cy0, cw, ch, "systemctl status career", "#c084fc", .4))
    for i, (svc, on, role) in enumerate(CAREER):
        y = cy0 + 40 + i * 33
        dot = f'<circle class="pulse" cx="{cx0 + 29}" cy="{y - 4}" r="4" fill="{GREEN}"/>' if on else \
              f'<circle cx="{cx0 + 29}" cy="{y - 4}" r="3.5" fill="none" stroke="{DIM}"/>'
        o.append(f'<g class="fade" style="animation-delay:{.7 + i * .12}s">{dot}')
        o.append(text(cx0 + 42, y, esc(svc), WHITE if on else TXT, 12.5, "bold"))
        o.append(text(cx0 + cw - 22, y, "active (running)" if on else "exited (done)",
                      GREEN if on else DIM, 11.5, anchor="end"))
        o.append(text(cx0 + 42, y + 14, esc(role), DIM, 11))
        o.append("</g>")

    # stack panel
    sx, sy, sw, sh = 568, 693, 384, 150
    o.append(panel(sx, sy, sw, sh, "lsmod | grep stack", CYAN, .5))
    x, y = sx + 20, sy + 26
    for i, tag in enumerate(STACK):
        tw = len(tag) * 7.2 + 14
        if x + tw > sx + sw - 18:
            x, y = sx + 20, y + 28
        o.append(f'<g class="fade" style="animation-delay:{.8 + i * .04}s">'
                 f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="20" rx="4" fill="#0b1019" stroke="{LINE}"/>'
                 + text(x + tw / 2, y + 14, esc(tag), TXT, 11.5, anchor="middle") + "</g>")
        x += tw + 7

    # footer
    o.append(f'<rect x="20" y="885" width="960" height="46" rx="10" fill="{CARD}" stroke="{LINE}"/>')
    o.append(text(48, 913, f'<tspan fill="{DIM}">└ [q]uit [l]inkedin: </tspan>'
                           f'<tspan fill="{CYAN}" text-decoration="underline">{LINKEDIN}</tspan>'
                           f'<tspan fill="{WHITE}" class="blink"> █</tspan>', TXT, 13))
    o.append(text(952, 913, f'<tspan fill="{DIM}">[m]ail: </tspan>'
                            f'<tspan fill="{CYAN}" text-decoration="underline">{EMAIL}</tspan>'
                            f'<tspan fill="{DIM}"> ┘</tspan>', TXT, 13, anchor="end"))
    o.append("</svg>")
    return "".join(o)


def calendar(days):
    W, H = 1000, 210
    cell, gap = 11, 3
    step = cell + gap
    first = dt.date.fromisoformat(days[0][0])
    lead = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    grid = [None] * lead + days
    weeks = (len(grid) + 6) // 7
    gw = weeks * step
    x0, y0 = (W - gw) / 2, 50
    total = sum(c for _, c in days)
    mx = max([c for _, c in days] + [1])
    levels = ["#161b26", "#0e4429", "#006d32", "#26a641", "#39d353"]

    def lvl(c):
        if not c:
            return 0
        return min(4, 1 + int(3 * c / mx)) if mx > 1 else 4

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
         "<style>.c{}</style>",
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<rect x="20" y="8" width="960" height="194" rx="12" fill="{CARD}" stroke="{LINE}"/>']
    seen = None
    for wk in range(weeks):
        for d in range(7):
            k = wk * 7 + d
            if k >= len(grid) or grid[k] is None:
                continue
            date, c = grid[k]
            day = dt.date.fromisoformat(date)
            if d == 0 and day.month != seen and day.day <= 7:
                seen = day.month
                o.append(text(x0 + wk * step, y0 - 10, day.strftime("%b"), "#6b7a99", 11))
            fill = CYAN if k == len(grid) - 1 and c else levels[lvl(c)]
            o.append(f'<rect class="c" style="animation-delay:{wk * .015:.3f}s" x="{x0 + wk * step:.1f}" '
                     f'y="{y0 + d * step}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}">'
                     f'<title>{c} on {date}</title></rect>')
    yb = y0 + 7 * step + 22
    o.append(text(x0, yb, f"{total} contributions in the last year", "#6b7a99", 11.5))
    lx = x0 + gw - 5 * 14 - 40
    o.append(text(lx - 8, yb, "less", "#6b7a99", 11.5, anchor="end"))
    for i, c in enumerate(levels):
        o.append(f'<rect x="{lx + i * 14}" y="{yb - 10}" width="11" height="11" rx="2.5" fill="{c}"/>')
    o.append(text(lx + 5 * 14 + 4, yb, "more", "#6b7a99", 11.5))
    o.append("</svg>")
    return "".join(o)


def main():
    days = load_days()
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "dashboard.svg"), "w", encoding="utf-8") as f:
        f.write(dashboard(days))
    with open(os.path.join(OUT, "contributions.svg"), "w", encoding="utf-8") as f:
        f.write(calendar(days))
    print(f"ok: {len(days)} days, {sum(c for _, c in days)} contributions, streak {streaks(days)}")


if __name__ == "__main__":
    main()
