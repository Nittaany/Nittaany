# Regenerates every SVG, README.md, resume.json and llms.txt. Edit OUT and the output paths below to match your machine.
import json
import os, glob
from xml.sax.saxutils import escape as e

OUT = "/mnt/user-data/outputs/profile-readme/assets/profile"
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(OUT + "/*.svg"):
    os.remove(f)
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
# Palette (colour theory): neutrals tinted toward blue (complement of the amber brand accent), 60-30-10 usage:
# 60% graphite/paper surfaces, 30% ivory/ink text, 10% accent (amber = brand, shared with the hero; blue = secondary + "good").
# Coral marks problems. Blue vs coral is colour-blind safe (unlike green vs red). All text pairs checked against WCAG AA below.
P = {
 "dark": dict(card="#14171c", c2="#1b1f26", line="#2b313c", text="#eceae4", muted="#a3a9b5", a1="#86b6ff", a2="#f2b84b", warm="#f2b84b", coral="#ff8a73", sky="#6fd0c0", ink="#14171c"),
 "light": dict(card="#f7f5f0", c2="#edeae2", line="#d9d5ca", text="#1b1d22", muted="#5a606c", a1="#2556c4", a2="#8f5600", warm="#9d5900", coral="#ae3d23", sky="#0a6f62", ink="#fffdf8"),
}

def svg(w, h, b, t):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(t)}"><title>{e(t)}</title>{b}</svg>'

def sweep(c, w, y, h, dur, x=0, rx=0, i=""):
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c['line']}" rx="{rx}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#sw{i})" rx="{rx}"/>
<linearGradient id="sw{i}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{c['warm']}" stop-opacity="0"/><stop offset=".5" stop-color="{c['warm']}" stop-opacity=".9"/><stop offset="1" stop-color="{c['warm']}" stop-opacity="0"/><animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="1 0" dur="{dur}s" repeatCount="indefinite"/></linearGradient>'''

def T(x, y, s, size, fill, w=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" font-family="{F}" {extra}>{e(s)}</text>'

def bg(W, H, c, fill=None):
    return f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="{fill or c["card"]}" stroke="{c["line"]}"/>'

def vis(a, b, d=6):
    kt, v = (f"0;{b/d}", "1;0") if a <= 0 else ((f"0;{a/d}", "0;1") if b >= d else (f"0;{a/d};{b/d}", "0;1;0"))
    return f'<animate attributeName="opacity" calcMode="discrete" keyTimes="{kt}" values="{v}" dur="{d}s" repeatCount="indefinite"/>'

def o0(a):
    return "1" if a <= 0 else "0"

# ---------- project cards ----------
def card(t, title, tag, lines, metrics, stack, nodes, dur):
    c, W, H = P[t], 840, 250
    b = bg(W, H, c) + f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="16"/></clipPath><g clip-path="url(#cp)">{sweep(c, W, 0, 3, dur)}</g>'
    b += T(24, 46, title, 22, c["text"], 700) + T(24, 68, tag, 12.5, c["a2"], 600)
    b += "".join(T(24, 98 + i * 20, l, 14, c["muted"]) for i, l in enumerate(lines))
    for i, (big, small) in enumerate(metrics):
        b += T(24 + i * 132, 180, big, 25, c["a1"], 700)
        b += "".join(T(24 + i * 132, 198 + j * 13, s, 11.5, c["muted"]) for j, s in enumerate(small.split("|")))
    b += T(24, H - 18, stack, 12, c["muted"]) + f'<line x1="440" y1="26" x2="440" y2="{H-26}" stroke="{c["line"]}"/>'
    cx, y0, yn, n = 640, 42, H - 42, len(nodes)
    ys = [y0 + i * (yn - y0) / (n - 1) for i in range(n)]
    b += f'<line x1="{cx}" y1="{y0}" x2="{cx}" y2="{yn}" stroke="{c["line"]}" stroke-width="2"/>'
    for begin in (0, -dur / 2):
        b += f'<circle r="4.5" fill="{c["warm"]}"><animateMotion path="M{cx} {y0} L{cx} {yn}" dur="{dur-1}s" begin="{begin}s" repeatCount="indefinite"/></circle>'
    for y, lab in zip(ys, nodes):
        b += f'<rect x="{cx-125}" y="{y-14}" width="250" height="28" rx="9" fill="{c["c2"]}" stroke="{c["line"]}"/>' + T(cx, y + 4.5, lab, 12.5, c["text"], 500, "middle")
    return svg(W, H, b, f"{title}. {' '.join(lines)} Flow: {', '.join(nodes)}.")

# ---------- system-design scenes ----------
def Tv(x, y, s, size, fill, w, anchor, a, b, d=6):
    return T(x, y, s, size, fill, w, anchor, f'opacity="{o0(a)}"').replace("</text>", vis(a, b, d) + "</text>")

def triptych(t, scenes, alt):
    c, W, H = P[t], 840, 290
    b = bg(W, H, c)
    for k, (fn, title, lines) in enumerate(scenes):
        x = [20, 292, 564][k]
        b += f'<rect x="{x}" y="20" width="256" height="250" rx="12" fill="{c["c2"]}" stroke="{c["line"]}"/><g transform="translate({x},20)">{fn(c)}'
        b += T(16, 164, title, 15, c["text"], 700) + "".join(T(16, 186 + j * 18, l, 12.5, c["muted"]) for j, l in enumerate(lines)) + "</g>"
    return svg(W, H, b, alt)

def sc_wallet(c):
    b = f'<g transform="translate(0,14)"><rect x="150" y="24" width="84" height="70" rx="10" fill="{c["card"]}" stroke="{c["a1"]}"/>' + T(192, 42, "wallet", 10.5, c["muted"], 400, "middle")
    acc = [0, 2, 4, 6, 8]
    wins = [0] + [i * .3 + 1.8 for i in acc] + [6]
    for s in range(6):
        b += Tv(192, 76, str(500 - 100 * s), 22, c["a1"], 700, "middle", wins[s], wins[s + 1])
    for i in range(10):
        y = 16 + i * 10
        if i in acc:
            b += f'<circle cx="30" cy="{y}" r="3.5" fill="{c["a1"]}"><animateTransform attributeName="transform" type="translate" values="0 0;160 {66-y};160 {66-y};0 0" keyTimes="0;.3;.4;1" dur="6s" begin="{i*.3}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.3;.35;1" dur="6s" begin="{i*.3}s" repeatCount="indefinite"/></circle>'
        else:
            b += f'<circle cx="30" cy="{y}" r="3.5" fill="{c["coral"]}"><animateTransform attributeName="transform" type="translate" values="0 0;116 0;0 0;0 0" keyTimes="0;.3;.5;1" dur="6s" begin="{i*.3}s" repeatCount="indefinite"/></circle>'
    return b + Tv(128, 122, "5 in, 5 turned away", 11.5, c["muted"], 400, "middle", 4.6, 6) + "</g>"

def sc_split(c):
    b = f'<g transform="translate(16,14)"><rect x="0" y="8" width="224" height="22" rx="6" fill="{c["card"]}" stroke="{c["a1"]}"/>' + T(112, 24, "100.00", 12, c["text"], 700, "middle") + T(112, 52, "split three ways", 11, c["muted"], 400, "middle")
    for j, (sx, sw, col, lab) in enumerate([(0, 74.68, c["a1"], "33.34"), (74.68, 74.66, c["a2"], "33.33"), (149.34, 74.66, c["sky"], "33.33")]):
        b += f'<rect x="{sx}" y="64" width="0" height="30" fill="{col}"><animate attributeName="width" values="0;{sw};{sw};0" keyTimes="0;.15;.9;1" dur="5s" begin="{j*.5}s" repeatCount="indefinite"/></rect>'
        b += T(sx + sw / 2, 84, lab, 11.5, c["ink"], 700, "middle", 'opacity="0"').replace("</text>", f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.2;.9;1" dur="5s" begin="{j*.5}s" repeatCount="indefinite"/></text>')
    return b + T(112, 118, "33.34 + 33.33 + 33.33 = 100.00", 11.5, c["text"], 600, "middle", 'opacity="0"').replace("</text>", '<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.3;.45;.9;1" dur="5s" begin="1s" repeatCount="indefinite"/></text>') + "</g>"

def sc_token(c):
    b = f'<g transform="translate(0,14)"><rect x="88" y="0" width="80" height="20" rx="10" fill="{c["card"]}" stroke="{c["line"]}"/>' + T(128, 14, "10:00:01", 11, c["muted"], 400, "middle")
    for y in (48, 92):
        b += f'<circle cx="34" cy="{y}" r="9" fill="none" stroke="{c["muted"]}"/><line x1="48" y1="{y}" x2="146" y2="{y}" stroke="{c["line"]}" stroke-dasharray="3 3"/>'
    for ty in (34, 78):
        b += f'<rect x="150" y="{ty}" width="84" height="28" rx="8" fill="{c["card"]}" stroke="{c["line"]}"/>'
    for (a, z, col, t1, t2, sym, lab) in [(0, 3, c["coral"], "A7F3", "A7F3", "=", "Same token, clash"), (3, 6, c["a1"], "A7F3", "K92D", "≠", "Random ID each")]:
        b += f'<g opacity="{o0(a)}">{vis(a, z)}' + T(192, 53, t1, 13, col, 700, "middle") + T(192, 97, t2, 13, col, 700, "middle") + T(192, 76, sym, 14, col, 700, "middle") + T(128, 124, lab, 11.5, col, 600, "middle") + "</g>"
    return b + "</g>"

def person(c, cx, cy, s):
    sh, w = 12 * s, 9 * s
    return (f'<g fill="none" stroke="{c["a1"]}" stroke-width="1.5" stroke-linejoin="round"><circle cx="{cx}" cy="{cy-14*s}" r="{6*s}"/><path d="M{cx-sh} {cy} L{cx-w} {cy+28*s} L{cx+w} {cy+28*s} L{cx+sh} {cy} Z"/>'
            f'<line x1="{cx+sh}" y1="{cy}" x2="{cx+sh+10*s}" y2="{cy+16*s}"/><line x1="{cx-sh}" y1="{cy}" x2="{cx+sh}" y2="{cy}" stroke="{c["a2"]}" stroke-width="2.5"/></g><circle cx="{cx+sh+10*s}" cy="{cy+16*s}" r="{3}" fill="{c["warm"]}"/>')

def sc_freeze(c):
    b = '<g transform="translate(0,12)">' + T(16, 14, "One program", 10.5, c["muted"]) + f'<line x1="16" y1="28" x2="240" y2="28" stroke="{c["line"]}" stroke-width="2"/>'
    b += f'<circle cx="16" cy="28" r="5" fill="{c["warm"]}"><animate attributeName="cx" values="16;70;70;140;140;240" keyTimes="0;.25;.4;.6;.7;1" dur="5s" repeatCount="indefinite"/></circle>'
    b += T(128, 52, "frozen", 11, c["coral"], 600, "middle", 'opacity="0"').replace("</text>", '<animate attributeName="opacity" calcMode="discrete" keyTimes="0;.25;.4;.6;.7" values="0;1;0;1;0" dur="5s" repeatCount="indefinite"/></text>')
    b += T(16, 80, "Separate programs", 10.5, c["muted"]) + T(16, 98, "mouse", 10, c["muted"]) + f'<line x1="16" y1="104" x2="240" y2="104" stroke="{c["line"]}" stroke-width="2"/><circle cy="104" r="5" fill="{c["warm"]}"><animate attributeName="cx" values="16;240" dur="3s" repeatCount="indefinite"/></circle>'
    b += T(16, 124, "AI", 10, c["muted"]) + f'<rect x="16" y="129" width="0" height="9" rx="4.5" fill="{c["sky"]}"><animate attributeName="width" values="0;110;110;0" dur="4s" repeatCount="indefinite"/></rect>'
    return b + "</g>"

def sc_distance(c):
    b = '<g transform="translate(0,6)">' + person(c, 64, 56, 1.5) + person(c, 180, 70, .75)
    b += Tv(64, 122, "0.4", 16, c["coral"], 700, "middle", 0, 3) + Tv(180, 122, "0.2", 16, c["coral"], 700, "middle", 0, 3) + Tv(122, 142, "raw wrist to shoulder distance", 10.5, c["muted"], 400, "middle", 0, 3)
    b += Tv(64, 122, "1.0", 16, c["a1"], 700, "middle", 3, 6) + Tv(180, 122, "1.0", 16, c["a1"], 700, "middle", 3, 6) + Tv(122, 142, "divided by shoulder width", 10.5, c["a1"], 600, "middle", 3, 6)
    return b + "</g>"

def sc_idle(c):
    b = '<g transform="translate(0,6)">' + T(128, 16, "Scratching your nose...", 11, c["muted"], 400, "middle")
    for a, z, bars, res, col in [(0, 3, [("Hello", 90, c["coral"]), ("Help", 24, c["line"]), ("Time", 16, c["line"])], "Predicts: Hello", c["coral"]), (3, 6, [("Idle", 90, c["a1"]), ("Hello", 10, c["line"]), ("Help", 8, c["line"])], "Predicts: Idle", c["a1"])]:
        g = f'<g opacity="{o0(a)}">{vis(a, z)}'
        for i, (lab, h, bc) in enumerate(bars):
            x = 36 + i * 72
            g += f'<rect x="{x}" y="{112-h}" width="40" height="{h}" rx="5" fill="{bc}"/>' + T(x + 20, 126, lab, 11, c["muted"], 400, "middle")
        b += g + T(128, 144, res, 12, col, 700, "middle") + "</g>"
    return b + "</g>"

def sc_sentence(c):
    b = '<g transform="translate(0,10)">' + T(16, 24, "buffer", 11, c["muted"])
    for x, w, lab, a in [(60, 30, "I", .6), (96, 80, "TEACHER", 1.8)]:
        b += f'<g opacity="{o0(a)}">{vis(a, 6)}<rect x="{x}" y="8" width="{w}" height="24" rx="8" fill="{c["card"]}" stroke="{c["a1"]}"/>' + T(x + w / 2, 24, lab, 12, c["text"], 700, "middle") + "</g>"
    b += f'<g opacity="0">{vis(3.0, 6)}<circle cx="198" cy="20" r="4" fill="{c["coral"]}"/>' + T(208, 24, "hands drop", 11, c["coral"], 600) + "</g>"
    b += f'<g opacity="0">{vis(3.6, 6)}<line x1="128" y1="38" x2="128" y2="60" stroke="{c["line"]}" stroke-dasharray="3 3"/><rect x="24" y="64" width="208" height="40" rx="12" fill="{c["card"]}" stroke="{c["a1"]}"/>' + T(128, 89, "I am a teacher.", 15, c["a1"], 700, "middle") + T(128, 124, "about 0.4 s of rest ends a sentence", 11, c["muted"], 400, "middle") + "</g>"
    return b + "</g>"

def sc_fallback(c):
    b = '<g transform="translate(0,8)">' + f'<line x1="22" y1="18" x2="22" y2="108" stroke="{c["line"]}" stroke-width="2"/>'
    for i, lab in enumerate(["Rules: simple phrases", "Local AI on the laptop", "Cloud AI as a backup", "Plain words, never blank"]):
        b += f'<rect x="40" y="{6+i*30}" width="190" height="24" rx="9" fill="{c["card"]}" stroke="{c["line"]}"/>' + T(135, 22 + i * 30, lab, 11.5, c["text"], 500, "middle")
    b += f'<circle cx="22" cy="18" r="5" fill="{c["warm"]}"><animate attributeName="cy" values="18;48;48;78;78;18" keyTimes="0;.2;.5;.7;.9;1" dur="6s" repeatCount="indefinite"/><animate attributeName="fill" calcMode="discrete" keyTimes="0;.2;.5" values="{c["warm"]};{c["coral"]};{c["a1"]}" dur="6s" repeatCount="indefinite"/></circle>'
    return b + T(128, 134, "5 second limit, then move on", 10.5, c["muted"], 400, "middle") + "</g>"

def sc_wake(c):
    b = '<g transform="translate(0,6)">' + f'<g transform="translate(52,56)" fill="none" stroke="{c["muted"]}" stroke-width="1.8" stroke-linecap="round"><rect x="-6" y="-18" width="12" height="22" rx="6"/><path d="M-11 -4 a11 11 0 0 0 22 0"/><line x1="0" y1="8" x2="0" y2="16"/><line x1="-8" y1="16" x2="8" y2="16"/><line x1="-18" y1="-22" x2="18" y2="20" stroke="{c["coral"]}" stroke-width="2.6"/></g>'
    b += T(52, 108, "voice only?", 11, c["coral"], 600, "middle")
    b += f'<circle cx="176" cy="60" r="34" fill="none" stroke="{c["line"]}" stroke-width="3"/><circle cx="176" cy="60" r="34" fill="none" stroke="{c["a2"]}" stroke-width="3" stroke-linecap="round" stroke-dasharray="213.6" stroke-dashoffset="213.6" transform="rotate(-90 176 60)"><animate attributeName="stroke-dashoffset" values="213.6;0;0;213.6" keyTimes="0;.5;.95;1" dur="6s" repeatCount="indefinite"/></circle>'
    b += f'<g transform="translate(176,60)" fill="none" stroke="{c["a1"]}" stroke-width="1.8" stroke-linejoin="round"><rect x="-13" y="-2" width="26" height="20" rx="6"/><rect x="-13" y="-18" width="10" height="20" rx="5"><animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="1.6s" repeatCount="indefinite"/></rect></g>'
    b += Tv(176, 118, "hold to wake", 11, c["muted"], 400, "middle", 0, 3.2) + Tv(176, 118, "Camera on", 12, c["a1"], 700, "middle", 3.2, 6)
    return b + "</g>"

def notes(t):
    return triptych(t, [(sc_wallet, "Ten spends, one wallet", ["Ten 100 spends hit a 500 wallet", "at the same moment. The database", "admits exactly five and turns the", "rest away, every single run."]),
                        (sc_split, "Splitting 100 three ways", ["Money is counted in whole smallest", "units, so shares come out 33.34,", "33.33 and 33.33, and always add", "back to exactly 100."]),
                        (sc_token, "Two logins, one second", ["My first login tokens carried the", "time to the second, so two in the", "same second came out identical.", "Each token now has a random ID."])],
                    "How CashDash stays correct: ten simultaneous spends against one wallet, splitting 100 three ways, and two logins in the same second.")

def jarvis_a(t):
    return triptych(t, [(sc_freeze, "A cursor that never freezes", ["One script did everything, so the", "mouse froze while the AI thought.", "Separate programs sharing camera", "frames keep the cursor smooth."]),
                        (sc_distance, "The same sign at any distance", ["Stand close or far and the raw", "numbers change, so the model got", "lost. Dividing by shoulder width", "makes both look identical."]),
                        (sc_idle, "Learning to do nothing", ["A model must always pick an answer", "so it saw words in idle moments.", "I added 101 clips of typing and", "fidgeting as its own Idle class."])],
                    "Jarvis-EcoSign design: separate programs keep the cursor smooth, shoulder-width normalisation makes signs distance-proof, and an Idle class stops false words.")

def jarvis_b(t):
    return triptych(t, [(sc_sentence, "Where does a sentence end?", ["Signs arrive one by one. A small", "memory keeps recent words, and", "dropping your hands for about", "half a second ends the sentence."]),
                        (sc_fallback, "When the AI stalls", ["Simple phrases use instant rules.", "Longer ones go to an AI. If it", "hangs or Wi-Fi drops, a 5 second", "limit returns the plain words."]),
                        (sc_wake, "Starting without a voice", ["A voice wake word shuts out the", "very people a sign tool is for.", "A held thumbs-up wakes the", "camera instead."])],
                    "Jarvis-EcoSign design: a rest pose ends sentences, a timeout falls back from local AI to cloud AI to plain words, and a thumbs-up wakes the system without a voice.")

# ---------- stack ----------
STACK = [("Languages", [("Python", 1), ("JavaScript", 1), ("TypeScript", 1), ("C/C++", 1), ("SQL", 1), ("Bash", 1)]),
         ("AI and vision", [("TensorFlow", 1), ("Keras", 1), ("TFLite", 1), ("OpenCV", 1), ("MediaPipe", 1), ("Apple MLX", 1), ("LiteLLM", 1), ("NumPy", 1), ("scikit-learn", 0), ("Pandas", 0)]),
         ("Backend and data", [("Node.js", 1), ("Express", 1), ("REST APIs", 1), ("JWT", 1), ("Zod", 1), ("MongoDB Atlas", 1), ("MySQL", 1), ("PHP", 1), ("Laravel", 1)]),
         ("Frontend", [("React", 1), ("Vite", 1), ("Tailwind CSS", 1), ("Next.js", 1), ("HTML and CSS", 1)]),
         ("Cloud and delivery", [("Docker", 1), ("Docker Compose", 1), ("GitHub Actions", 1), ("AWS EC2, S3, CloudFront, IAM", 0), ("Jenkins", 0), ("Terraform", 0), ("Ansible", 0)]),
         ("Testing and tools", [("pytest", 1), ("Vitest", 1), ("Supertest", 1), ("gitleaks", 1), ("Git and GitHub", 1), ("Linux", 1), ("Postman", 0)])]

def stack(t):
    c, W = P[t], 840
    b = f'<circle cx="34" cy="26" r="6" fill="{c["c2"]}" stroke="{c["a1"]}"/>' + T(48, 30, "Shipped in a project", 12.5, c["muted"]) + f'<circle cx="214" cy="26" r="6" fill="none" stroke="{c["muted"]}" stroke-dasharray="2.5 2.5"/>' + T(228, 30, "Coursework, internships and training", 12.5, c["muted"])
    y = 54
    for g, items in STACK:
        x, row, out = 176, 0, ""
        for s, used in items:
            cw = int(len(s) * 7 + 22)
            if x + cw > W - 20:
                x, row = 176, row + 1
            yy = y + row * 34
            out += (f'<rect x="{x}" y="{yy}" width="{cw}" height="26" rx="13" fill="{c["c2"]}" stroke="{c["a1"]}"/>' + T(x + cw / 2, yy + 17.5, s, 12.5, c["text"], 500, "middle")) if used else (f'<rect x="{x}" y="{yy}" width="{cw}" height="26" rx="13" fill="none" stroke="{c["muted"]}" stroke-dasharray="3 3"/>' + T(x + cw / 2, yy + 17.5, s, 12.5, c["muted"], 400, "middle"))
            x += cw + 8
        b += T(24, y + 18, g, 13, c["a2"], 600) + out
        y += (row + 1) * 34 + 8
    H = y + 12
    return svg(W, H, bg(W, H, c) + b, "Stack. Shipped in projects: " + "; ".join(g + ": " + ", ".join(s for s, u in i if u) for g, i in STACK) + ". Coursework and training: " + ", ".join(s for g, i in STACK for s, u in i if not u) + ".")

# ---------- animated icons (centred, about +/-14) ----------
def ic(n, c):
    s = f'fill="none" stroke="{c["a1"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if n == "college":
        o = f'<g {s}><polygon points="-13,-3 0,-11 13,-3"/><line x1="-12" y1="11" x2="12" y2="11"/><line x1="0" y1="-11" x2="0" y2="-18"/>'
        for k, x in enumerate((-7, -2.5, 2.5, 7)):
            o += f'<line x1="{x}" y1="-1" x2="{x}" y2="9"><animate attributeName="stroke" values="{c["a1"]};{c["warm"]};{c["a1"]}" dur="3s" begin="{k*.4}s" repeatCount="indefinite"/></line>'
        return o + f'<g transform="translate(0,-18)"><g><animateTransform attributeName="transform" type="scale" values="1 1;0.55 1;1 1" dur="1.6s" repeatCount="indefinite"/><polygon points="0,0 8,2.5 0,5" fill="{c["warm"]}" stroke="none"/></g></g></g>'
    if n == "work":
        o = f'<g {s}><rect x="-11" y="-10" width="22" height="15" rx="2"/><line x1="-14" y1="9" x2="14" y2="9"/>'
        for k, (y, L) in enumerate(((-5, 5), (-1, 8), (3, 1))):
            o += f'<line x1="-7" y1="{y}" x2="-7" y2="{y}" stroke="{c["warm"]}"><animate attributeName="x2" values="-7;{L};{L};-7" keyTimes="0;.4;.85;1" dur="3.2s" begin="{k*.5}s" repeatCount="indefinite"/></line>'
        return o + f'<rect x="3" y="1" width="2" height="4" fill="{c["a1"]}" stroke="none"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect></g>'
    if n == "tyre":
        return f'<g {s}><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="5s" repeatCount="indefinite"/><circle r="10" stroke-width="6" stroke-dasharray="3.2 2.1"/><circle r="3.5" fill="{c["warm"]}" stroke="none"/></g><g stroke="{c["warm"]}"><animateTransform attributeName="transform" type="translate" values="0 0;-2 -2;0 0" dur="2s" repeatCount="indefinite"/><circle cx="8" cy="8" r="4.5" fill="{c["card"]}"/><line x1="11.5" y1="11.5" x2="15" y2="15"/></g></g>'
    if n == "cap":
        return f'<g {s}><polygon points="0,-9 14,-3 0,3 -14,-3"/><path d="M-7,0 v5 q7,4 14,0 v-5"/><g transform="translate(12,-2)"><g><animateTransform attributeName="transform" type="rotate" values="-12;12;-12" dur="2s" repeatCount="indefinite"/><line x1="0" y1="0" x2="0" y2="9" stroke="{c["warm"]}"/><circle cy="10" r="1.8" fill="{c["warm"]}" stroke="none"/></g></g></g>'
    if n == "paper":
        o = f'<g {s}><path d="M-8,-11 h10 l7,7 v15 h-17 z"/><path d="M2,-11 v7 h7"/>'
        for k, y in enumerate((0, 4, 8)):
            o += f'<line x1="-4" y1="{y}" x2="5" y2="{y}" stroke="{c["warm"]}" stroke-dasharray="10"><animate attributeName="stroke-dashoffset" values="10;0;0;10" keyTimes="0;.3;.8;1" dur="3.4s" begin="{k*.5}s" repeatCount="indefinite"/></line>'
        return o + f'<polygon points="10,-14 11.4,-11 14.5,-10.6 12.2,-8.4 12.8,-5.3 10,-6.8 7.2,-5.3 7.8,-8.4 5.5,-10.6 8.6,-11" fill="{c["warm"]}" stroke="none"><animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/></polygon></g>'
    if n == "graph":
        pts = [(-11, -7), (9, -10), (13, 4), (-6, 11), (-14, 5)]
        o = f'<g stroke="{c["a1"]}" stroke-width="1" fill="none">'
        for k, (x, y) in enumerate(pts):
            nx, ny = pts[(k + 1) % 5]
            o += f'<line x1="0" y1="0" x2="{x}" y2="{y}"/><line x1="{x}" y1="{y}" x2="{nx}" y2="{ny}" opacity=".5"/>'
        o += "</g>"
        for k, (x, y) in enumerate(pts):
            o += f'<circle cx="{x}" cy="{y}" r="2.2" fill="{c["a2"]}"><animate attributeName="r" values="2.2;3.6;2.2" dur="2.4s" begin="{k*.45}s" repeatCount="indefinite"/></circle><circle r="1.5" fill="{c["warm"]}"><animateMotion path="M0 0 L{x} {y}" dur="2.4s" begin="{k*.45}s" repeatCount="indefinite"/></circle>'
        return o + f'<circle r="3.6" fill="{c["a1"]}"><animate attributeName="r" values="3.6;4.6;3.6" dur="1.6s" repeatCount="indefinite"/></circle>'
    o = f'<circle r="3.2" fill="{c["warm"]}"/>'
    for k in range(3):
        o += f'<circle r="3" fill="none" stroke="{c["warm"]}"><animate attributeName="r" values="3;20" dur="2.4s" begin="{k*.8}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2.4s" begin="{k*.8}s" repeatCount="indefinite"/></circle>'
    return o

# ---------- path ----------
def path(t):
    c, W, H, y = P[t], 900, 205, 106
    pts = [("Jun 2022", ["Starts B.Tech", "at SRMIST"], "college"), ("Oct 2024", ["Backend intern", "at 1Stop.ai"], "work"), ("Mar 2025", ["Project intern at", "Apollo Tyres R&D"], "tyre"),
           ("May 2026", ["Graduates, First Class", "with Distinction"], "cap"), ("Jun 2026", ["Presents first-author", "paper, AdComSys"], "paper"), ("Jul 2026", ["Starts knowpiler,", "still building it"], "graph"), ("Now", ["Looking for", "my first team"], "beacon")]
    b = sweep(c, 780, y - 1, 3, 5, x=60, rx=1.5)
    for i, (d, ls, ico) in enumerate(pts):
        x, up, last = 60 + i * 130, i % 2 == 0, i == 6
        b += f'<circle cx="{x}" cy="{y}" r="25" fill="{c["card"]}" stroke="{c["warm"] if last else c["a1"]}" stroke-width="1.5"/><g transform="translate({x},{y})">{ic(ico, c)}</g>'
        dy = [-70, -54, -38] if up else [48, 64, 80]
        b += T(x, y + dy[0], d, 12.5, c["a2"], 600, "middle") + T(x, y + dy[1], ls[0], 13, c["text"], 500, "middle") + T(x, y + dy[2], ls[1], 13, c["muted"], 400, "middle")
    return svg(W, H, b, "Path: " + "; ".join(d + " " + " ".join(l) for d, l, _ in pts))

# ---------- experience ----------
def exp(t, ico, title, sub, lines, stack_, dur):
    c, W, H = P[t], 840, 196
    b = bg(W, H, c) + f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="16"/></clipPath><g clip-path="url(#cp)">{sweep(c, W, 0, 3, dur)}</g>'
    b += f'<circle cx="68" cy="98" r="40" fill="{c["c2"]}" stroke="{c["line"]}"/><g transform="translate(68,98) scale(1.8)">{ic(ico, c)}</g>'
    b += T(130, 44, title, 21, c["text"], 700) + T(130, 66, sub, 13, c["a2"], 600) + "".join(T(130, 98 + i * 20, l, 14, c["muted"]) for i, l in enumerate(lines)) + T(130, H - 18, stack_, 12, c["muted"])
    return svg(W, H, b, f"{title}. {sub}. {' '.join(lines)}")

# ---------- credentials ----------
def cred(t, issuer, l1, l2, acc, dur):
    c = P[t]
    b = bg(160, 92, c) + f'<rect x="1" y="14" width="3" height="64" rx="1.5" fill="{c[acc]}"/><clipPath id="cp"><rect width="160" height="92" rx="16"/></clipPath>'
    b += f'<g clip-path="url(#cp)"><rect x="-80" y="0" width="50" height="92" fill="{c[acc]}" opacity=".13" transform="skewX(-20)"><animate attributeName="x" values="-80;260" dur="{dur}s" repeatCount="indefinite"/></rect></g>'
    b += T(18, 28, issuer, 12, c[acc], 700) + T(18, 54, l1, 14, c["text"], 700) + T(18, 72, l2, 14, c["text"], 700)
    b += f'<circle cx="138" cy="24" r="8" fill="none" stroke="{c[acc]}"/><path d="M134.5 24.3 l2.4 2.4 l4.6 -5" fill="none" stroke="{c[acc]}" stroke-width="1.8" stroke-linecap="round"/><circle cx="138" cy="24" r="8" fill="none" stroke="{c[acc]}"><animate attributeName="r" values="8;15" dur="2.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0" dur="2.6s" repeatCount="indefinite"/></circle>'
    return svg(160, 92, b, f"{issuer} {l1} {l2}")

# ---------- leadership ----------
def lead(t):
    c, W, H = P[t], 840, 200
    b = bg(W, H, c) + T(28, 40, "Vice Secretary, Futurix", 19, c["text"], 700) + T(28, 62, "C.Tech Association, SRMIST. Directed events and led their social media.", 13, c["muted"])
    for k, (big, l1, l2, col) in enumerate([("2,500+", "people at the", "ULTRON 8.0 hackathon", "a1"), ("5+", "technical events", "directed", "warm"), ("40%+", "growth in reach", "and engagement", "coral")]):
        x = 28 + k * 168
        b += f'<rect x="{x}" y="84" width="152" height="92" rx="12" fill="{c["c2"]}" stroke="{c["line"]}"/>' + T(x + 16, 124, big, 32, c[col], 700) + T(x + 16, 145, l1, 11.5, c["muted"]) + T(x + 16, 159, l2, 11.5, c["muted"])
        b += sweep(c, 120, 166, 3, 3 + k, x=x + 16, rx=1.5, i=str(k))
    b += f'<line x1="540" y1="28" x2="540" y2="{H-28}" stroke="{c["line"]}"/>' + T(566, 40, "Technical Member", 19, c["text"], 700) + T(566, 62, "CSI SRM and Aaruush, Team Envision", 12.5, c["a2"], 600)
    b += "".join(T(566, 98 + i * 20, l, 14, c["muted"]) for i, l in enumerate(["Helped run technical hackathons", "and workshops, and mentored", "juniors in frontend and UI/UX."]))
    return svg(W, H, b, "Leadership. Vice Secretary at Futurix: 2,500+ hackathon participants, 5+ events, 40%+ growth in reach. Technical Member at CSI SRM and Aaruush.")

# ---------- closing call ----------
def cta(t):
    c, W, H = P[t], 840, 170
    g = f'<linearGradient id="bgc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["c2"]}"/><stop offset="1" stop-color="{c["card"]}"/></linearGradient>'
    b = g + bg(W, H, c, "url(#bgc)") + f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="16"/></clipPath><g clip-path="url(#cp)">{sweep(c, W, 0, 3, 6)}</g>'
    b += f'<g transform="translate(76,85)">{ic("beacon", c)}</g>'
    b += T(140, 68, "Hiring a junior developer or an AI intern?", 28, c["text"], 700) + T(140, 98, "I would like to hear about it. I am a computer science graduate in Kathmandu,", 14.5, c["muted"]) + T(140, 120, "ready to join a first team and keep learning fast.", 14.5, c["muted"])
    return svg(W, H, b, "Hiring a junior developer or an AI intern? I would like to hear about it.")

def pill(t, label, w, primary):
    c = P[t]
    fill = c["warm"] if primary else c["c2"]
    b = f'<rect x=".5" y=".5" width="{w-1}" height="43" rx="22" fill="{fill}" stroke="{c["warm"] if primary else c["line"]}"/>' + f'<clipPath id="cp"><rect width="{w}" height="44" rx="22"/></clipPath><g clip-path="url(#cp)"><rect x="-40" y="0" width="30" height="44" fill="#fff" opacity="{.28 if primary else .08}" transform="skewX(-20)"><animate attributeName="x" values="-40;{w+40}" dur="3.4s" repeatCount="indefinite"/></rect></g>'
    b += T(w / 2, 28, label, 14.5, c["ink"] if primary else c["text"], 700, "middle")
    return svg(w, 44, b, label)


def sc_scans(c):
    b = '<g transform="translate(0,12)">'
    for i in range(8):
        x, y = 28 + (i % 4) * 52, 8 + (i // 4) * 56
        ok = i in (0, 2, 5)
        b += f'<rect x="{x}" y="{y}" width="30" height="40" rx="4" fill="{c["card"]}" stroke="{c["line"]}"/>' + "".join(f'<line x1="{x+6}" y1="{y+12+j*8}" x2="{x+24}" y2="{y+12+j*8}" stroke="{c["line"]}" stroke-width="1.5"/>' for j in range(3))
        col = c["a1"] if ok else c["coral"]
        mark = f'<path d="M{x+9} {y+22} l5 5 l9 -10" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>' if ok else f'<path d="M{x+9} {y+14} l12 16 M{x+21} {y+14} l-12 16" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>'
        a = .4 + .45 * i
        b += f'<g opacity="{o0(a)}">{vis(a, 6)}<rect x="{x}" y="{y}" width="30" height="40" rx="4" fill="none" stroke="{col}" stroke-width="1.8"/>{mark}</g>'
    return b + Tv(128, 128, "3 read, 5 flagged for you", 12, c["text"], 700, "middle", 4.6, 6) + "</g>"

def sc_drift(c):
    b = '<g transform="translate(0,10)">' + f'<rect x="20" y="14" width="76" height="74" rx="8" fill="{c["card"]}" stroke="{c["line"]}"/>'
    b += "".join(f'<line x1="32" y1="{30+j*12}" x2="84" y2="{30+j*12}" stroke="{c["line"]}" stroke-width="3" stroke-linecap="round"/>' for j in range(4))
    b += f'<g opacity="0">{vis(3, 6)}<line x1="32" y1="54" x2="84" y2="54" stroke="{c["warm"]}" stroke-width="3" stroke-linecap="round"/></g>' + Tv(58, 106, "edited", 10.5, c["warm"], 600, "middle", 3, 6)
    b += T(122, 24, "saved fingerprint", 10.5, c["muted"]) + f'<rect x="118" y="30" width="118" height="26" rx="7" fill="{c["card"]}" stroke="{c["line"]}"/>' + T(177, 48, "a41f 09c2", 13, c["text"], 700, "middle")
    b += T(122, 74, "fingerprint now", 10.5, c["muted"]) + f'<rect x="118" y="80" width="118" height="26" rx="7" fill="{c["card"]}" stroke="{c["line"]}"/>'
    b += Tv(177, 98, "a41f 09c2", 13, c["a1"], 700, "middle", 0, 3) + Tv(177, 98, "7be0 3d18", 13, c["coral"], 700, "middle", 3, 6)
    b += Tv(128, 124, "unchanged", 12, c["a1"], 700, "middle", 0, 3) + Tv(128, 124, "changed since you added it", 12, c["coral"], 700, "middle", 3, 6)
    return b + "</g>"

def sc_claim(c):
    b = '<g transform="translate(0,10)">'
    for i in range(3):
        a = .3 + .6 * i
        b += f'<g opacity="{o0(a)}">{vis(a, 6)}<rect x="16" y="{8+i*34}" width="104" height="26" rx="13" fill="{c["card"]}" stroke="{c["coral"]}"/>' + T(68, 25 + i * 34, f"review {i+1}: unsafe", 10.5, c["coral"], 600, "middle") + "</g>"
    b += f'<g opacity="0">{vis(3, 6)}<rect x="132" y="14" width="108" height="78" rx="12" fill="{c["card"]}" stroke="{c["a1"]}"/>' + T(186, 34, "5-line test", 10.5, c["muted"], 400, "middle") + T(186, 62, "0600", 22, c["a1"], 700, "middle") + T(186, 77, "private from", 10, c["muted"], 400, "middle") + T(186, 88, "the start", 10, c["muted"], 400, "middle") + "</g>"
    return b + Tv(128, 120, "claim withdrawn", 12, c["warm"], 700, "middle", 4.2, 6) + "</g>"

def jarvis_k(t):
    return triptych(t, [(sc_scans, "Blank pages don't vanish", ["The PDF reader quietly returns", "nothing for scanned pages. In a", "real sample, 5 of 8 were scans.", "Now each one is flagged, not lost."]),
                        (sc_drift, "Notes that notice changes", ["Every source file gets a short", "fingerprint when it is added. If", "the file changes later, the", "match breaks and it is flagged."]),
                        (sc_claim, "Three reviewers, one test", ["Three reviews claimed a flaw in", "how secret keys were saved. A", "five-line test showed the file was", "private from the start."])],
                    "knowpiler design: scanned PDFs are flagged instead of silently dropped, file fingerprints reveal changed sources, and a short test overturned three reviews' security claim.")

def glance(t):
    c, W, H = P[t], 840, 104
    tiles = [(240, "Looking for", "Junior full-stack developer", "or AI/ML intern", "warm"), (170, "Based in", "Kathmandu, Nepal", "Available now", "a1"),
             (228, "Education", "B.Tech CSE, SRMIST", "First Class with Distinction", "sky"), (170, "Proof", "First-author paper", "AdComSys 2026", "coral")]
    b, x = "", 5
    for w, lab, l1, l2, acc in tiles:
        b += f'<rect x="{x}" y="2" width="{w}" height="98" rx="14" fill="{c["card"]}" stroke="{c["line"]}"/><rect x="{x+16}" y="16" width="22" height="3" rx="1.5" fill="{c[acc]}"/>'
        b += T(x + 16, 40, lab, 11.5, c["muted"]) + T(x + 16, 62, l1, 13.5, c["text"], 700)
        if lab == "Based in":
            b += f'<circle cx="{x+20}" cy="76" r="3.5" fill="{c["warm"]}"/><circle cx="{x+20}" cy="76" r="3.5" fill="none" stroke="{c["warm"]}"><animate attributeName="r" values="3.5;10" dur="2.2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2.2s" repeatCount="indefinite"/></circle>' + T(x + 32, 81, l2, 12.5, c["muted"])
        else:
            b += T(x + 16, 81, l2, 12.5, c["muted"])
        x += w + 10
    return svg(W, H, b, "At a glance. Looking for: junior full-stack developer or AI/ML intern. Based in Kathmandu, Nepal, available now. Education: B.Tech CSE, SRMIST, First Class with Distinction. Proof: first-author paper, AdComSys 2026.")

# ---------- contrast report (WCAG) ----------
def _lum(h):
    r, g, b = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)

def cr(a, b):
    la, lb = sorted([_lum(a), _lum(b)], reverse=True)
    return (la + .05) / (lb + .05)

def report():
    pairs = [("text", "card"), ("text", "c2"), ("muted", "card"), ("muted", "c2"), ("a1", "card"), ("a1", "c2"), ("a2", "card"), ("a2", "c2"), ("coral", "card"), ("coral", "c2"), ("sky", "card"), ("sky", "c2"), ("warm", "card"), ("ink", "a1"), ("ink", "warm"), ("ink", "sky")]
    for t in P:
        low = [(x, y, round(cr(P[t][x], P[t][y]), 1)) for x, y in pairs if cr(P[t][x], P[t][y]) < 4.5]
        print(t, "min", min(round(cr(P[t][x], P[t][y]), 1) for x, y in pairs), "below 4.5:", low)


def write(n, s):
    open(f"{OUT}/{n}", "w").write(s)
   # reuse palette, helpers, icons, scenes, cred/pill (also clears old SVGs)

# ---------------- new scenes (knowpiler) ----------------
def sc_ladder(c):
    b = '<g transform="translate(0,6)">'
    labels = ["1  mentioned in the docs", "2  listed in dependencies", "3  imported in code", "4  used in a central code path"]
    ys = [100, 74, 48, 22]
    for i, (lab, y) in enumerate(zip(labels, ys)):
        a = .8 + 1.0 * i
        b += f'<rect x="30" y="{y}" width="214" height="24" rx="9" fill="{c["card"]}" stroke="{c["line"]}"/>' + T(42, y + 16, lab, 11, c["text"], 500)
        b += f'<g opacity="{o0(a)}">{vis(a, 6)}<rect x="30" y="{y}" width="214" height="24" rx="9" fill="none" stroke="{c["warm"] if i < 3 else c["a1"]}" stroke-width="1.8"/></g>'
    b += f'<circle cx="16" cy="112" r="5" fill="{c["warm"]}"><animate attributeName="cy" values="112;112;86;86;60;60;34;34" keyTimes="0;.1;.25;.35;.5;.6;.75;1" dur="6s" repeatCount="indefinite"/></circle>'
    return b + Tv(128, 138, "only rung 4 may go on a CV", 11.5, c["a1"], 700, "middle", 4.2, 6) + "</g>"

def sc_baseurl(c):
    b = '<g transform="translate(0,8)">' + f'<circle cx="34" cy="62" r="18" fill="{c["card"]}" stroke="{c["warm"]}"/>' + T(34, 66, "key", 11, c["text"], 700, "middle")
    b += f'<rect x="158" y="14" width="84" height="26" rx="9" fill="{c["card"]}" stroke="{c["line"]}"/>' + T(200, 31, "paid cloud", 11, c["text"], 500, "middle")
    b += f'<rect x="158" y="84" width="84" height="26" rx="9" fill="{c["card"]}" stroke="{c["line"]}"/>' + T(200, 101, "local server", 11, c["text"], 500, "middle")
    for a, z, y2, col, txt, tc in [(0, 3, 97, c["coral"], "stale setting: wrong destination", c["coral"]), (3, 6, 27, c["a1"], "old setting cleared: right place", c["a1"])]:
        b += f'<g opacity="{o0(a)}">{vis(a, z)}<circle r="5" fill="{col}"><animateMotion path="M52 62 L154 {y2}" dur="3s" begin="{a}s" repeatCount="indefinite"/></circle></g>' + Tv(128, 134, txt, 11, tc, 600, "middle", a, z)
    return b + "</g>"

def sc_gate(c):
    b = '<g transform="translate(0,8)">' + f'<g opacity="1">{vis(0, 3.1)}<rect x="148" y="14" width="8" height="90" rx="3" fill="{c["coral"]}"/></g><g opacity="0">{vis(3.1, 6)}<rect x="148" y="14" width="8" height="26" rx="3" fill="{c["a1"]}"/></g>'
    b += T(152, 10, "you", 11, c["muted"], 600, "middle") + f'<g opacity="0">{vis(3.1, 6)}<path d="M143 -2 l5 5 l9 -10" transform="translate(0,6)" fill="none" stroke="{c["a1"]}" stroke-width="2.4" stroke-linecap="round"/></g>'
    b += f'<g><animateTransform attributeName="transform" type="translate" values="0 0;92 0;92 0;196 0;196 0;0 0" keyTimes="0;.25;.52;.75;.92;1" dur="6s" repeatCount="indefinite"/><rect x="18" y="46" width="30" height="40" rx="4" fill="{c["card"]}" stroke="{c["warm"]}" stroke-width="1.6"/>' + "".join(f'<line x1="24" y1="{58+j*9}" x2="42" y2="{58+j*9}" stroke="{c["line"]}" stroke-width="1.5"/>' for j in range(3)) + '</g>'
    return b + Tv(128, 128, "waiting for your approval", 11.5, c["coral"], 600, "middle", 0, 3.1) + Tv(128, 128, "sent only after you approve", 11.5, c["a1"], 600, "middle", 3.1, 6) + "</g>"

# ---------------- tiles ----------------
def panel(t, fn, title, lines):
    c = P[t]
    b = f'<rect x=".5" y=".5" width="255" height="249" rx="12" fill="{c["c2"]}" stroke="{c["line"]}"/>' + fn(c)
    b += T(16, 164, title, 15, c["text"], 700) + "".join(T(16, 186 + j * 18, l, 12.5, c["muted"]) for j, l in enumerate(lines))
    return svg(256, 250, b, f"{title}. {' '.join(lines)}")

def cinfo(t, title, tag, lines, metrics, foot, dur):
    c, W, H = P[t], 410, 250
    b = bg(W, H, c) + f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="16"/></clipPath><g clip-path="url(#cp)">{sweep(c, W, 0, 3, dur)}</g>'
    b += T(24, 44, title, 20, c["text"], 700) + T(24, 64, tag, 12.5, c["a2"], 600) + "".join(T(24, 92 + i * 18, l, 13.5, c["muted"]) for i, l in enumerate(lines))
    for i, (big, small) in enumerate(metrics):
        x = 24 + i * 126
        b += T(x, 184, big, 24, c["a1"], 700) + "".join(T(x, 201 + j * 13, s, 11.5, c["muted"]) for j, s in enumerate(small.split("|")))
    return svg(W, H, b + T(24, H - 14, foot, 12, c["muted"]), f"{title}. {tag}. {' '.join(lines)} " + " ".join(f"{a} {s.replace('|', ' ')}." for a, s in metrics))

def pill_node(c, cx, y, w, lab, size=12):
    return f'<rect x="{cx-w/2}" y="{y-11}" width="{w}" height="22" rx="8" fill="{c["c2"]}" stroke="{c["line"]}"/>' + T(cx, y + 4, lab, size, c["text"], 500, "middle")

def cflow(t, nodes, dur, status=None):
    c, W, H = P[t], 370, 250
    cx, y0, yn, n = 185, 34, H - 40, len(nodes)
    ys = [y0 + i * (yn - y0) / (n - 1) for i in range(n)]
    b = bg(W, H, c) + f'<line x1="{cx}" y1="{y0}" x2="{cx}" y2="{yn}" stroke="{c["line"]}" stroke-width="2"/>'
    for begin in (0, -dur / 2):
        b += f'<circle r="4.5" fill="{c["warm"]}"><animateMotion path="M{cx} {y0} L{cx} {yn}" dur="{dur-1}s" begin="{begin}s" repeatCount="indefinite"/></circle>'
    for i, (y, lab) in enumerate(zip(ys, nodes)):
        b += pill_node(c, cx, y, 250, lab, 12.5)
        if status:
            b += f'<circle cx="{cx-125+14}" cy="{y}" r="3.5" fill="{c["a1"] if status[i] else c["warm"]}"/>'
    if status:
        b += f'<circle cx="112" cy="{H-16}" r="3.5" fill="{c["a1"]}"/>' + T(122, H - 12, "built", 11, c["muted"]) + f'<circle cx="182" cy="{H-16}" r="3.5" fill="{c["warm"]}"/>' + T(192, H - 12, "in development", 11, c["muted"])
    return svg(W, H, b, "Flow: " + " then ".join(nodes) + ".")

def fflow(t, dur):
    c, W, H = P[t], 370, 250
    trunk = ["Webcam, 30 frames a second", "One pass finds hands and body", "Shared memory, no copying"]
    left = ["Pinch and V-sign gestures", "Smoothing against jitter", "Mouse moves and clicks"]
    right = ["Upper body, shoulder-scaled", "One-second window", "Neural net with Idle class", "Gate, sentence and voice"]
    ly, ry = [138, 164, 190], [138, 164, 190, 216]
    lx, rx = 96, 274
    b = bg(W, H, c) + f'<line x1="185" y1="24" x2="185" y2="86" stroke="{c["line"]}" stroke-width="2"/><path d="M185 86 L{lx} 108 M185 86 L{rx} 108" stroke="{c["line"]}" stroke-width="2" fill="none"/>'
    b += f'<line x1="{lx}" y1="108" x2="{lx}" y2="{ly[-1]}" stroke="{c["line"]}" stroke-width="2"/><line x1="{rx}" y1="108" x2="{rx}" y2="{ry[-1]}" stroke="{c["line"]}" stroke-width="2"/>'
    for x, yl, col in ((lx, ly[-1], 0), (rx, ry[-1], 1)):
        for begin in (0, -dur / 2):
            b += f'<circle r="4.2" fill="{c["warm"]}"><animateMotion path="M185 24 L185 86 L{x} 108 L{x} {yl}" dur="{dur-1}s" begin="{begin}s" repeatCount="indefinite"/></circle>'
    for i, lab in enumerate(trunk):
        b += pill_node(c, 185, 26 + i * 25, 244, lab, 12)
    b += T(lx, 124, "Mouse path", 11, c["a2"], 700, "middle") + T(rx, 124, "Sign path", 11, c["a1"], 700, "middle")
    for y, lab in zip(ly, left):
        b += pill_node(c, lx, y, 164, lab, 11)
    for y, lab in zip(ry, right):
        b += pill_node(c, rx, y, 164, lab, 11)
    return svg(W, H, b, "Flow: webcam, one pass finds hands and body, shared memory. Then two separate programs. Mouse path: " + ", ".join(left) + ". Sign path: " + ", ".join(right) + ".")

def gtile(t, w, lab, l1, l2, acc):
    c = P[t]
    b = f'<rect x=".5" y=".5" width="{w-1}" height="97" rx="14" fill="{c["card"]}" stroke="{c["line"]}"/><rect x="16" y="16" width="22" height="3" rx="1.5" fill="{c[acc]}"/>' + T(16, 40, lab, 11.5, c["muted"]) + T(16, 62, l1, 13.5, c["text"], 700) + T(16, 81, l2, 12.5, c["muted"])
    return svg(w, 98, b, f"{lab}: {l1}, {l2}")

PATH = [("Jun 2022", ["Starts B.Tech", "at SRMIST"], "college"), ("Oct 2024", ["Backend intern", "at 1Stop.ai"], "work"), ("Mar 2025", ["Project intern at", "Apollo Tyres R&D"], "tyre"), ("May 2026", ["Graduates with", "Distinction"], "cap"),
        ("Jun 2026", ["Presents paper at", "AdComSys 2026"], "paper"), ("Jul 2026", ["Starts building", "knowpiler"], "graph"), ("Now", ["Building knowpiler,", "open to roles"], "beacon")]

def ptile(t, i):
    c = P[t]
    d, ls, ico = PATH[i]
    last = i == len(PATH) - 1
    b = bg(152, 150, c) + f'<circle cx="40" cy="46" r="27" fill="{c["c2"]}" stroke="{c["warm"] if last else c["a1"]}" stroke-width="1.5"/><g transform="translate(40,46)">{ic(ico, c)}</g>'
    b += T(16, 104, d, 12.5, c["a2"], 700) + T(16, 123, ls[0], 12.5, c["text"], 500) + T(16, 139, ls[1], 12.5, c["muted"])
    return svg(152, 150, b, f"{d}: {' '.join(ls)}")

def eicon(t, ico):
    c = P[t]
    return svg(64, 64, f'<circle cx="32" cy="32" r="30" fill="{c["c2"]}" stroke="{c["line"]}"/><g transform="translate(32,32) scale(1.5)">{ic(ico, c)}</g>', ico + " icon")

def ltile(t, big, l1, l2, col, i):
    c = P[t]
    b = bg(152, 92, c) + T(16, 44, big, 30, c[col], 700) + T(16, 64, l1, 11.5, c["muted"]) + T(16, 78, l2, 11.5, c["muted"]) + sweep(c, 120, 84, 3, 3 + i, x=16, rx=1.5, i=str(i))
    return svg(152, 92, b, f"{big} {l1} {l2}")

# ---------------- write all assets ----------------
for t in P:
    # project cards: info + flow
    write(f"card-jarvis-info-{t}.svg", cinfo(t, "Gesture and sign language interface", "First author, AdComSys 2026, proceedings to appear",
          ["Control a computer with hand gestures, or sign in", "Indian Sign Language and get a sentence back. Runs", "on an ordinary laptop with a normal webcam,", "no graphics card needed."],
          [("14 to 30", "frames per second|after a rewrite"), ("72.7%", "right on 10 signs|(5-fold test)"), ("52", "automated tests")], "Python, MediaPipe, TensorFlow Lite, Apple MLX, Groq", 5))
    write(f"card-jarvis-flow-{t}.svg", fflow(t, 5))
    write(f"card-cashdash-info-{t}.svg", cinfo(t, "CashDash", "Money tracker and group expense splitter, live demo",
          ["Track your own money and split bills with friends", "so everyone owes exactly the right amount. Rebuilt", "after I audited the first version and found 24", "weak spots."],
          [("5 of 10", "simultaneous 100|spends fit a 500 wallet"), ("24", "weak spots found|in version one"), ("Live", "free hosting,|may start slowly")], "React, Node, Express, MongoDB Atlas, Docker, GitHub Actions", 6))
    write(f"card-cashdash-flow-{t}.svg", cflow(t, ["Web app (React)", "Same-site gateway", "API server (Express)", "Safe updates (transactions)", "Database (MongoDB)"], 6))
    write(f"card-knowpiler-info-{t}.svg", cinfo(t, "knowpiler", "Developer tooling in Python, in development",
          ["Checks the claims on your CV against your real code.", "It reads repositories and reports, builds a verified", "knowledge base, and drafts applications you approve."],
          [("80", "automated tests"), ("SHA-256", "fingerprints catch|changed sources"), ("Human", "approves every|application")], "Python, Typer, Pydantic, LiteLLM, MarkItDown, Graphify", 7))
    write(f"card-knowpiler-flow-{t}.svg", cflow(t, ["Your code, reports, diagrams", "Convert and map them", "Check each claim against code", "One verified knowledge base", "Draft CV and letters, you approve"], 7, [1, 1, 0, 0, 0]))
    # glance
    for n, (w, lab, l1, l2, acc) in enumerate([(196, "Focus", "Full-stack developer", "AI/ML, computer vision", "warm"), (176, "Based in", "Kathmandu, Nepal", "Studied in Chennai", "a1"), (226, "Education", "B.Tech CSE, SRMIST", "First Class with Distinction", "sky"), (170, "Research", "First-author paper", "AdComSys 2026", "coral")]):
        write(f"glance-{n+1}-{t}.svg", gtile(t, w, lab, l1, l2, acc))
    # scenes
    S = {
     "j-freeze": (sc_freeze, "A cursor that never freezes", ["One script did everything, so the", "mouse froze while the AI thought.", "Separate programs sharing camera", "frames keep the cursor smooth."]),
     "j-distance": (sc_distance, "Same sign at any distance", ["Stand close or far and the raw", "numbers change, so the model got", "lost. Dividing by shoulder width", "makes both look identical."]),
     "j-idle": (sc_idle, "Learning to do nothing", ["A model must always pick an answer", "so it saw words in idle moments.", "I added 101 clips of typing and", "fidgeting as its own Idle class."]),
     "j-sentence": (sc_sentence, "Where does a sentence end?", ["Signs arrive one by one. A small", "memory keeps recent words, and", "dropping your hands for about", "half a second ends the sentence."]),
     "j-fallback": (sc_fallback, "When the AI stalls", ["Simple phrases use instant rules.", "Longer ones go to an AI. If it", "hangs or Wi-Fi drops, a 5 second", "limit returns the plain words."]),
     "j-wake": (sc_wake, "Starting without a voice", ["A voice wake word shuts out the", "very people a sign tool is for.", "A held thumbs-up wakes the", "camera instead."]),
     "c-wallet": (sc_wallet, "Ten spends, one wallet", ["Ten 100 spends hit a 500 wallet", "at the same moment. The database", "admits exactly five and turns the", "rest away, every single run."]),
     "c-split": (sc_split, "Splitting 100 three ways", ["Money is counted in whole smallest", "units, so shares come out 33.34,", "33.33 and 33.33, and always add", "back to exactly 100."]),
     "c-token": (sc_token, "Two logins, one second", ["My first login tokens carried the", "time to the second, so two in the", "same second came out identical.", "Each token now has a random ID."]),
     "k-ladder": (sc_ladder, "Claims need proof", ["A skill reaches a CV only after", "climbing four rungs, from a", "mention in the docs to real use", "in the code. That is the rule."]),
     "k-scans": (sc_scans, "Blank pages don't vanish", ["The PDF reader quietly returns", "nothing for scanned pages. In a", "real sample, 5 of 8 were scans.", "Now each one is flagged, not lost."]),
     "k-drift": (sc_drift, "Notes that notice changes", ["Every source file gets a short", "fingerprint when it is added. If", "the file changes later, the", "match breaks and it is flagged."]),
     "k-baseurl": (sc_baseurl, "Right key, wrong server", ["A leftover local-model address", "could send a real, billed call", "to the wrong place. Pasting a real", "key now clears it first."]),
     "k-claim": (sc_claim, "Three reviewers, one test", ["Three reviews claimed a flaw in", "how secret keys were saved. A", "five-line test showed the file was", "private from the start."]),
     "k-gate": (sc_gate, "Prepare, never auto-submit", ["Job sites restrict bots, so it", "prepares the CV and cover letter", "and stops. A person approves", "every send."]),
    }
    for k, (fn, title, lines) in S.items():
        write(f"scene-{k}-{t}.svg", panel(t, fn, title, lines))
    for i in range(len(PATH)):
        write(f"path-{i+1}-{t}.svg", ptile(t, i))
    write(f"icon-tyre-{t}.svg", eicon(t, "tyre")); write(f"icon-work-{t}.svg", eicon(t, "work"))
    for n, (iss, l1, l2, acc) in {"aws": ("AWS Academy", "Machine Learning", "Foundations", "warm"), "oracle": ("Oracle", "Foundations", "Associate", "coral"), "cisco-eh": ("Cisco", "Ethical", "Hacker", "sky"),
                                  "cisco-nb": ("Cisco", "Networking", "Basics", "sky"), "nptel": ("NPTEL", "Communication", "Networks", "a1")}.items():
        write(f"cred-{n}-{t}.svg", cred(t, iss, l1, l2, acc, 5 + len(n) % 3))
    for i, (big, l1, l2, col) in enumerate([("2,500+", "people at the", "ULTRON 8.0 hackathon", "a1"), ("5+", "technical events", "directed", "warm"), ("40%+", "growth in reach", "and engagement", "coral")]):
        write(f"lead-{i+1}-{t}.svg", ltile(t, big, l1, l2, col, i))
    for n, lab, w, pr in [("email", "Email me", 150, 1), ("linkedin", "LinkedIn", 130, 0), ("portfolio", "Portfolio", 130, 0), ("github", "GitHub", 120, 0)]:
        write(f"btn-{n}-{t}.svg", pill(t, lab, w, pr))

# ---------------- README (text-first) ----------------
def pic(name, alt, w=None, h=None):
    dim = (f' width="{w}"' if w else "") + (f' height="{h}"' if h else "")
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile/{name}-dark.svg"><img src="assets/profile/{name}-light.svg" alt="{alt}"{dim}></picture>'
def link(u, inner): return f'<a href="{u}">{inner}</a>'

REPO = {"j": "https://github.com/Nittaany/dual-mode-gesture-isl", "c": "https://github.com/Nittaany/CashDash", "k": "https://github.com/Nittaany/knowpiler"}
def card_block(key, name, alt, line):
    return f'''<p align="center">
  {link(REPO[key[0]], pic(f"card-{name}-info", alt + " (summary)", 410))}
  {link(REPO[key[0]], pic(f"card-{name}-flow", alt + " (how it works)", 370))}
  <br>
  {line}
</p>
'''
def scene_row(ids, alts):
    return '<p align="center">\n  ' + "\n  ".join(pic(f"scene-{i}", a, 256) for i, a in zip(ids, alts)) + "\n</p>\n"

header = open('/mnt/user-data/outputs/profile-readme/README.md').read().split('<hr>')[0] + '<hr>\n'
header = header.replace("Springer LNCS. AI/ML, Full-Stack, Cloud and DevOps, Computer Vision, LLM.", "Springer proceedings. AI/ML, full-stack, computer vision, LLM.")
creds = [("aws", "AWS Academy Machine Learning Foundations", "https://www.credly.com/badges/7f79acd9-cd98-43e3-9dda-be64dde688da/public_url"),
         ("oracle", "Oracle Certified Foundations Associate", "https://catalog-education.oracle.com/ords/certview/sharebadge?id=DC20044A811377F383050F00CFD2B25E83908AC5DD1EF0C1F9FB4406C4824495"),
         ("cisco-eh", "Cisco Ethical Hacker", "https://www.credly.com/badges/53ab07f5-eeff-4c01-95b2-80448aca61c1/public_url"),
         ("cisco-nb", "Cisco Networking Basics", "https://www.credly.com/badges/e1db1d55-0387-4127-b04e-896718586e8f/public_url"),
         ("nptel", "NPTEL Communication Networks", "https://archive.nptel.ac.in/content/noc/NOC25/SEM1/Ecertificates/117/noc25-ee12/Course/NPTEL25EE12S24330345804507064.pdf")]
btns = [("email", "Email me", "mailto:nitantsatyam123@gmail.com", 150), ("linkedin", "LinkedIn", "https://linkedin.com/in/SATYAM-c", 130), ("portfolio", "Portfolio", "https://www.satyamchaudhary.com.np/", 130), ("github", "GitHub", "https://github.com/Nittaany", 120)]
gl = [(196, "Focus: Full-stack developer, AI/ML, computer vision"), (176, "Based in Kathmandu, Nepal, studied in Chennai"), (226, "Education: B.Tech CSE, SRMIST, First Class with Distinction"), (170, "Research: first-author paper, AdComSys 2026")]
JL = {
 "@context": "https://schema.org", "@type": "Person", "name": "Satyam Chaudhary", "jobTitle": "Full-stack developer; AI/ML and computer vision", "email": "mailto:nitantsatyam123@gmail.com",
 "url": "https://www.satyamchaudhary.com.np/", "sameAs": ["https://github.com/Nittaany", "https://linkedin.com/in/SATYAM-c"], "address": {"@type": "PostalAddress", "addressLocality": "Kathmandu", "addressCountry": "NP"},
 "alumniOf": {"@type": "CollegeOrUniversity", "name": "SRM Institute of Science and Technology, Chennai"},
 "knowsAbout": ["Python", "JavaScript", "TypeScript", "React", "Node.js", "Express", "MongoDB", "MySQL", "Computer vision", "Machine learning", "Docker", "GitHub Actions"],
 "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": n} for _, n, _ in creds]}

body = f'''
<p align="center">
  Computer science graduate from SRM Institute of Science and Technology in Chennai, now back in Kathmandu.<br>
  My final-year project is a webcam system that moves a mouse with hand gestures and recognises Indian Sign Language, and I presented the paper at AdComSys 2026.<br>
  I work on full-stack web apps and on applied AI/ML, mostly computer vision.<br>
  <sub><i>You can't become the best without first being the worst.</i></sub>
</p>

<p align="center">
  {chr(10).join("  " + pic(f"glance-{i+1}", a, w) for i, (w, a) in enumerate(gl)).strip()}
</p>

## Selected work

{card_block("j", "jarvis", "Gesture and sign language interface", "<b>Gesture and sign language interface</b>: computer vision and machine learning, Python. <a href=\"https://github.com/Nittaany/dual-mode-gesture-isl\">Code</a> | <a href=\"https://youtu.be/6OAXb4nhgCM\">Demo video</a>")}
{card_block("c", "cashdash", "CashDash", "<b>CashDash</b>: full-stack web app, React, Node, MongoDB. <a href=\"https://github.com/Nittaany/CashDash\">Code</a> | <a href=\"https://cash-dash-one.vercel.app\">Live demo</a> (free hosting, the first load can take about a minute)")}
{card_block("k", "knowpiler", "knowpiler", "<b>knowpiler</b>: developer tooling, Python, in development. <a href=\"https://github.com/Nittaany/knowpiler\">Code</a>")}
## Experience

### {pic("icon-tyre", "Tyre icon", None, 32).replace("<img ", '<img align="absmiddle" ')} Apollo Tyres: Project Intern, Pre-Development, Global R&D

Mar 2025 to Jul 2025, remote

- Built an automated labelling prototype using digital image processing filters and vision model selection, to detect and segment four core tyre tread features from unlabelled images.
- Prepared first-stage, feature-labelled image datasets across tyre types for downstream generative AI models.
- Collaborated with the AutoCAD track in a 4-month R&D project.

### {pic("icon-work", "Laptop icon", None, 32).replace("<img ", '<img align="absmiddle" ')} 1Stop.ai: Backend Web Development Intern

Oct 2024 to Dec 2024, remote

- Built three server-side web apps in PHP and Laravel on MySQL: a to-do list, a task manager and a hotel management system.
- Implemented user authentication and a modular MVC structure.
- Worked on REST API improvements.

## Skills

- **Languages:** `Python` `JavaScript` `TypeScript` `C/C++` `SQL` `Bash` `PHP`
- **AI, computer vision and LLMs:** `TensorFlow` `Keras` `TensorFlow Lite` `OpenCV` `MediaPipe` `scikit-learn` `NumPy` `Pandas` `LiteLLM` `Apple MLX`
- **Backend and data:** `Node.js` `Express` `REST APIs` `JWT` `Zod` `Laravel` `MongoDB Atlas` `MySQL`
- **Frontend:** `React` `Next.js` `Vite` `Tailwind CSS` `HTML` `CSS`
- **Cloud and DevOps:** `AWS (EC2, S3, CloudFront, IAM)` `Docker` `Docker Compose` `GitHub Actions` `Jenkins` `Terraform` `Ansible`
- **Testing and tools:** `pytest` `Vitest` `Supertest` `Postman` `gitleaks` `Git` `GitHub` `Linux`

## Education and credentials

**B.Tech in Computer Science and Engineering**, SRM Institute of Science and Technology, Chennai. Jun 2022 to May 2026. CGPA 8.79/10, First Class with Distinction.

<p align="center">
  {chr(10).join("  " + link(u, pic("cred-" + n, a, 160)) for n, a, u in creds).strip()}
</p>

## Leadership

- **Vice Secretary, Futurix (C.Tech Association, SRMIST):** directed 5+ technical events, including the ULTRON 8.0 hackathon with 2,500+ participants, and led social media, growing event reach and engagement by 40%+.
- **Technical Member, CSI SRM and Aaruush (Team Envision):** supported technical hackathons and mentored juniors in frontend UI/UX.

<p align="center">
  {chr(10).join("  " + pic(f"lead-{i}", a, 152) for i, a in [(1, "2,500+ people at the ULTRON 8.0 hackathon"), (2, "5+ technical events directed"), (3, "40%+ growth in reach and engagement")]).strip()}
</p>

## Path

<p align="center">
  {chr(10).join("  " + pic(f"path-{i+1}", f"{d}: {' '.join(l)}", 152) for i, (d, l, _) in enumerate(PATH)).strip()}
</p>

## Engineering notes

Optional reading. Real systems fail in physical, boring ways, so these are the problems I designed around.

<details>
<summary><b>Gesture and sign language interface</b>: six design decisions</summary>

{scene_row(["j-freeze", "j-distance", "j-idle"], ["A cursor that never freezes", "Same sign at any distance", "Learning to do nothing"])}
{scene_row(["j-sentence", "j-fallback", "j-wake"], ["Where does a sentence end", "When the AI stalls", "Starting without a voice"])}
</details>

<details>
<summary><b>CashDash</b>: three correctness problems</summary>

{scene_row(["c-wallet", "c-split", "c-token"], ["Ten spends, one wallet", "Splitting 100 three ways", "Two logins, one second"])}
</details>

<details>
<summary><b>knowpiler</b>: six design decisions</summary>

{scene_row(["k-ladder", "k-scans", "k-drift"], ["Claims need proof", "Blank pages do not vanish", "Notes that notice changes"])}
{scene_row(["k-baseurl", "k-claim", "k-gate"], ["Right key, wrong server", "Three reviewers, one test", "Prepare, never auto-submit"])}
</details>

## Contact

Open to full-stack developer and AI/ML roles. Email is the quickest way to reach me.

<p align="center">
  {chr(10).join("  " + link(u, pic("btn-" + n, l, None, 44)) for n, l, u, w in btns).strip()}
</p>

<details>
<summary>Profile data for crawlers and ATS (JSON-LD)</summary>

```json
{json.dumps(JL, indent=2)}
```

</details>

<p align="center"><sub>© 2026 Satyam Chaudhary</sub></p>
'''
open('/mnt/user-data/outputs/profile-readme/README.md', 'w').write(header + body)

# ---------------- machine-readable companions ----------------
resume = {"basics": {"name": "Satyam Chaudhary", "label": "Full-stack developer; AI/ML and computer vision", "email": "nitantsatyam123@gmail.com", "url": "https://www.satyamchaudhary.com.np/",
          "location": {"city": "Kathmandu", "countryCode": "NP"}, "profiles": [{"network": "GitHub", "username": "Nittaany", "url": "https://github.com/Nittaany"}, {"network": "LinkedIn", "username": "SATYAM-c", "url": "https://linkedin.com/in/SATYAM-c"}]},
 "work": [{"name": "Apollo Tyres", "position": "Project Intern, Pre-Development, Global R&D", "startDate": "2025-03", "endDate": "2025-07", "summary": "Built an automated labelling prototype using digital image processing filters and vision model selection to detect and segment four core tyre tread features from unlabelled images. Prepared first-stage, feature-labelled image datasets across tyre types for downstream generative AI models. Collaborated with the AutoCAD track in a 4-month R&D project."},
          {"name": "1Stop.ai", "position": "Backend Web Development Intern", "startDate": "2024-10", "endDate": "2024-12", "summary": "Built three server-side web apps in PHP and Laravel on MySQL (to-do list, task manager, hotel management system) with authentication and a modular MVC structure; worked on REST API improvements."}],
 "education": [{"institution": "SRM Institute of Science and Technology, Chennai", "studyType": "B.Tech", "area": "Computer Science and Engineering", "startDate": "2022-06", "endDate": "2026-05", "score": "8.79/10 CGPA, First Class with Distinction"}],
 "projects": [{"name": "Gesture and sign language interface", "url": REPO["j"], "description": "CPU-only webcam system: touchless virtual mouse plus isolated Indian Sign Language recognition. 5-fold cross-validation accuracy 72.7% +/- 4.1% on 10 signs plus Idle (532 clips); 52 automated tests; throughput 14 to 30 FPS. First author, AdComSys 2026."},
              {"name": "CashDash", "url": REPO["c"], "description": "Full-stack money tracker and group expense splitter (React, Node, Express, MongoDB Atlas, Docker, GitHub Actions). Live demo: https://cash-dash-one.vercel.app"},
              {"name": "knowpiler", "url": REPO["k"], "description": "Python developer tooling that checks CV claims against real code and drafts applications a human approves. In development; collection layer built, 80 automated tests."}],
 "publications": [{"name": "Webcam-Based Dual-Mode Hand Gesture Interface for Computer Control and Indian Sign Language", "publisher": "AdComSys 2026 (proceedings to appear)", "releaseDate": "2026-06"}],
 "skills": [{"name": "Languages", "keywords": ["Python", "JavaScript", "TypeScript", "C/C++", "SQL", "Bash", "PHP"]}, {"name": "AI, computer vision and LLMs", "keywords": ["TensorFlow", "Keras", "TensorFlow Lite", "OpenCV", "MediaPipe", "scikit-learn", "NumPy", "Pandas", "LiteLLM", "Apple MLX"]},
            {"name": "Backend and data", "keywords": ["Node.js", "Express", "REST APIs", "JWT", "Zod", "Laravel", "MongoDB Atlas", "MySQL"]}, {"name": "Frontend", "keywords": ["React", "Next.js", "Vite", "Tailwind CSS", "HTML", "CSS"]},
            {"name": "Cloud and DevOps", "keywords": ["AWS", "Docker", "Docker Compose", "GitHub Actions", "Jenkins", "Terraform", "Ansible"]}, {"name": "Testing and tools", "keywords": ["pytest", "Vitest", "Supertest", "Postman", "gitleaks", "Git", "GitHub", "Linux"]}],
 "certificates": [{"name": n, "url": u} for _, n, u in creds]}
open('/mnt/user-data/outputs/profile-readme/resume.json', 'w').write(json.dumps(resume, indent=2))
open('/mnt/user-data/outputs/profile-readme/llms.txt', 'w').write("""# Satyam Chaudhary

> Full-stack developer and AI/ML (computer vision) graduate based in Kathmandu, Nepal. B.Tech CSE, SRM Institute of Science and Technology, First Class with Distinction (CGPA 8.79). First author of a paper presented at AdComSys 2026.

## Projects
- [Gesture and sign language interface](https://github.com/Nittaany/dual-mode-gesture-isl): CPU-only webcam mouse control and Indian Sign Language recognition (Python, MediaPipe, TensorFlow Lite).
- [CashDash](https://github.com/Nittaany/CashDash): full-stack money tracker and group expense splitter (React, Node, Express, MongoDB). Live demo: https://cash-dash-one.vercel.app
- [knowpiler](https://github.com/Nittaany/knowpiler): Python developer tooling that checks CV claims against real code (in development).

## Contact
- Email: nitantsatyam123@gmail.com
- LinkedIn: https://linkedin.com/in/SATYAM-c
- Portfolio: https://www.satyamchaudhary.com.np/

## Machine-readable
- [resume.json](resume.json): JSON Resume format
""")
print(len(os.listdir(OUT)), "svgs"); report()
