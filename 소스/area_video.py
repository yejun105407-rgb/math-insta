"""미적분Ⅰ 넓이 공식(6·12·20·30) 세로 릴스 영상 생성기.

usage:
  python3 area_video.py still <scene> <t> <out.png>
  python3 area_video.py render <outdir>
"""
import sys, os, subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

W, H, FPS = 1080, 1920, 30
DPI = 100

BG = "#0e1628"
PANEL = "#16223a"
WHITE = "#f4f6fb"
MUTED = "#8a97b4"
YELLOW = "#ffcf3f"
CURVE = "#ff6b81"
LINE = "#49c6f0"
FILLC = "#ffcf3f"

KR = "Noto Sans CJK KR"
plt.rcParams["font.family"] = KR
plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["axes.unicode_minus"] = False


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def seg(t, a, b):
    """progress of t in [a,b] with easing"""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return ease((t - a) / (b - a))


# ---------------- cases ----------------
# f(x) - g(x) = a (x-α)^m (x-β)^n  , region between α and β
CASES = [
    dict(tag="CASE 1", head="이차함수 · 직선과 두 점에서 만날 때",
         m=1, n=1, den=6, a=0.55, al=-1.0, be=3.0, line=(0.5, 1.2),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{3}}{6}$",
         shape=r"$f-g=a(x-\alpha)(x-\beta)$",
         cap="교점 2개 → 세제곱 ÷ 6"),
    dict(tag="CASE 2", head="삼차함수 · 한 점에서 접하고 한 점에서 만날 때",
         m=2, n=1, den=12, a=0.35, al=-1.0, be=3.0, line=(0.4, 1.0),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{4}}{12}$",
         shape=r"$f-g=a(x-\alpha)^{2}(x-\beta)$",
         cap="접점 + 교점 → 네제곱 ÷ 12"),
    dict(tag="CASE 3", head="사차함수 · 변곡점에서 접하고 한 점에서 만날 때",
         m=3, n=1, den=20, a=0.12, al=-1.0, be=3.0, line=(0.3, 1.0),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{5}}{20}$",
         shape=r"$f-g=a(x-\alpha)^{3}(x-\beta)$",
         cap="세 겹 접점 + 교점 → 다섯제곱 ÷ 20"),
    dict(tag="CASE 4", head="사차함수 · 두 점에서 접할 때",
         m=2, n=2, den=30, a=0.18, al=-1.0, be=3.0, line=(0.3, 0.6),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{5}}{30}$",
         shape=r"$f-g=a(x-\alpha)^{2}(x-\beta)^{2}$",
         cap="접점 2개 → 다섯제곱 ÷ 30"),
]

INTRO_LEN = 4.5
CASE_LEN = 8.5
OUTRO_LEN = 7.0


def new_fig():
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    return fig


def header(fig, alpha=1.0):
    fig.text(0.5, 0.935, "적분 안 하고 넓이 구하기", ha="center", va="center",
             fontsize=46, fontweight="black", color=WHITE, alpha=alpha)
    pill(fig, 0.5, 0.888, "미적분Ⅰ · 넓이 공식 6 · 12 · 20 · 30", alpha)


def pill(fig, x, y, text, alpha=1.0, fs=24, fc=YELLOW, tc=BG):
    fig.text(x, y, text, ha="center", va="center", fontsize=fs,
             fontweight="bold", color=tc, alpha=alpha,
             bbox=dict(boxstyle="round,pad=0.55,rounding_size=1.1",
                       fc=fc, ec="none", alpha=alpha))


def footer(fig, alpha=1.0):
    fig.text(0.5, 0.045, "저장해두고 시험 전에 다시 보기 📌".replace(" 📌", ""),
             ha="center", va="center", fontsize=22, color=MUTED, alpha=alpha)


# ---------------- scenes ----------------
def draw_intro(fig, t):
    header(fig, seg(t, 0.0, 0.6))
    nums = ["6", "12", "20", "30"]
    for i, s in enumerate(nums):
        p = seg(t, 0.8 + 0.35 * i, 1.3 + 0.35 * i)
        if p <= 0:
            continue
        x = [0.128, 0.336, 0.584, 0.832][i]
        y = 0.56 - 0.03 * (1 - p)
        fig.text(x, y, s, ha="center", va="center", fontsize=100 * (0.7 + 0.3 * p),
                 fontweight="black", color=YELLOW, alpha=p)
        if i > 0:
            fig.text([0, 0.212, 0.46, 0.708][i], 0.56, "·", ha="center",
                     va="center", fontsize=60, color=MUTED, alpha=p)
    p = seg(t, 2.4, 3.0)
    fig.text(0.5, 0.45, "이 네 숫자만 기억하면", ha="center", va="center",
             fontsize=40, fontweight="bold", color=WHITE, alpha=p)
    fig.text(0.5, 0.405, "넓이 문제가 10초 컷", ha="center", va="center",
             fontsize=40, fontweight="bold", color=WHITE, alpha=p)
    p = seg(t, 3.2, 3.7)
    fig.text(0.5, 0.30, r"$\int_{\alpha}^{\beta}$  계산 대신  공식 한 줄", ha="center",
             va="center", fontsize=30, color=MUTED, alpha=p)
    footer(fig, seg(t, 0.0, 0.6))


def draw_case(fig, t, c):
    header(fig)
    # tag + heading
    pa = seg(t, 0.0, 0.5)
    fig.text(0.5, 0.828, c["tag"], ha="center", va="center", fontsize=24,
             fontweight="bold", color=YELLOW, alpha=pa)
    fig.text(0.5, 0.795, c["head"], ha="center", va="center", fontsize=33,
             fontweight="black", color=WHITE, alpha=pa)
    # formula
    pf = seg(t, 0.4, 1.0)
    fig.text(0.5, 0.715, c["formula"], ha="center", va="center", fontsize=62,
             color=WHITE, alpha=pf)
    fig.text(0.5, 0.645, c["shape"], ha="center", va="center", fontsize=34,
             color=MUTED, alpha=pf)

    # graph
    ax = fig.add_axes([0.06, 0.25, 0.88, 0.36])
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    al, be, a, m, n = c["al"], c["be"], c["a"], c["m"], c["n"]
    k, b0 = c["line"]
    g = lambda x: k * x + b0
    d = lambda x: a * (x - al) ** m * (x - be) ** n
    f = lambda x: g(x) + d(x)
    x0, x1 = -2.6, 4.6
    xs = np.linspace(x0, x1, 600)
    ys = f(xs)
    # y-range
    yin = np.concatenate([f(np.linspace(al - 0.8, be + 0.8, 200)), g(xs)])
    ylo, yhi = yin.min() - 1.0, yin.max() + 1.0
    ylo = min(ylo, -0.8)
    ax.set_xlim(x0, x1)
    ax.set_ylim(ylo, min(yhi, ylo + 12))
    # axes lines
    ax.axhline(0, color="#3a4866", lw=2, zorder=1)
    ax.axvline(0, color="#3a4866", lw=2, zorder=1)

    pc = seg(t, 1.0, 2.6)
    if pc > 0:
        nshow = max(2, int(len(xs) * pc))
        ax.plot(xs[:nshow], ys[:nshow], color=CURVE, lw=6, zorder=4,
                solid_capstyle="round")
    pl = seg(t, 2.4, 3.3)
    if pl > 0:
        nshow = max(2, int(len(xs) * pl))
        ax.plot(xs[:nshow], g(xs[:nshow]), color=LINE, lw=5, zorder=3,
                solid_capstyle="round")
    pfill = seg(t, 3.4, 5.4)
    if pfill > 0:
        xr = np.linspace(al, al + (be - al) * pfill, 300)
        ax.fill_between(xr, f(xr), g(xr), color=FILLC, alpha=0.85, zorder=2, lw=0)
    pm = seg(t, 3.3, 3.8)
    if pm > 0:
        for xv, lab in ((al, r"$\alpha$"), (be, r"$\beta$")):
            ax.plot([xv, xv], [ylo, g(xv)], ls=(0, (4, 4)), color=MUTED, lw=2,
                    alpha=pm, zorder=1)
            ax.plot([xv], [g(xv)], "o", ms=16, color=WHITE, alpha=pm, zorder=6,
                    mec=BG, mew=3)
            ax.text(xv, ylo + 0.25, lab, ha="center", va="bottom", fontsize=40,
                    color=WHITE, alpha=pm)
    # caption + badge
    pcap = seg(t, 5.6, 6.2)
    if pcap > 0:
        pill(fig, 0.5, 0.185, c["cap"], pcap, fs=30, fc=PANEL, tc=WHITE)
    pb = seg(t, 5.4, 5.9)
    if pb > 0:
        fig.text(0.86, 0.715, f"÷{c['den']}", ha="center", va="center",
                 fontsize=44 * (0.6 + 0.4 * pb), fontweight="black", color=BG,
                 alpha=pb,
                 bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.8",
                           fc=YELLOW, ec="none", alpha=pb))
    fig.text(0.5, 0.125, "a: 두 함수 차 f−g 의 최고차항 계수", ha="center",
             va="center", fontsize=24, color=MUTED, alpha=seg(t, 6.2, 6.8))
    footer(fig)


def draw_outro(fig, t):
    header(fig)
    fig.text(0.5, 0.80, "한 장 요약", ha="center", va="center", fontsize=40,
             fontweight="black", color=WHITE, alpha=seg(t, 0, 0.5))
    rows = [
        (r"$a(x-\alpha)(x-\beta)$", r"$(\beta-\alpha)^{3}$", "6"),
        (r"$a(x-\alpha)^{2}(x-\beta)$", r"$(\beta-\alpha)^{4}$", "12"),
        (r"$a(x-\alpha)^{3}(x-\beta)$", r"$(\beta-\alpha)^{5}$", "20"),
        (r"$a(x-\alpha)^{2}(x-\beta)^{2}$", r"$(\beta-\alpha)^{5}$", "30"),
    ]
    p = seg(t, 0.2, 0.7)
    fig.text(0.08, 0.735, "f − g 의 꼴", ha="left", va="center", fontsize=24,
             color=MUTED, alpha=p)
    fig.text(0.63, 0.735, "거듭제곱", ha="center", va="center", fontsize=24,
             color=MUTED, alpha=p)
    fig.text(0.87, 0.735, "÷", ha="center", va="center", fontsize=28,
             color=MUTED, alpha=p)
    for i, (sh, pw, dn) in enumerate(rows):
        p = seg(t, 0.6 + 0.4 * i, 1.1 + 0.4 * i)
        if p <= 0:
            continue
        y = 0.665 - 0.095 * i
        box = FancyBboxPatch((0.05, y - 0.037), 0.90, 0.074,
                             boxstyle="round,pad=0,rounding_size=0.02",
                             transform=fig.transFigure, fc=PANEL, ec="none",
                             alpha=p)
        fig.patches.append(box)
        fig.text(0.08, y, sh, ha="left", va="center", fontsize=32, color=WHITE, alpha=p)
        fig.text(0.63, y, pw, ha="center", va="center", fontsize=32, color=WHITE, alpha=p)
        fig.text(0.87, y, dn, ha="center", va="center", fontsize=50,
                 fontweight="black", color=YELLOW, alpha=p)
    p = seg(t, 2.6, 3.2)
    fig.text(0.5, 0.27, r"$S=\frac{|a|\,(\beta-\alpha)^{\,n+1}}{k}$",
             ha="center", va="center", fontsize=50, color=WHITE, alpha=p)
    fig.text(0.5, 0.205, "n: f−g 의 차수   k: 6 · 12 · 20 · 30", ha="center",
             va="center", fontsize=24, color=MUTED, alpha=p)
    fig.text(0.5, 0.13, "객관식·단답형에서 시간 아끼는 용도!\n서술형은 정적분 풀이를 꼭 쓰기",
             ha="center", va="center", fontsize=27, color=MUTED, alpha=seg(t, 3.4, 4.0),
             linespacing=1.6)
    footer(fig)


SCENES = [("intro", INTRO_LEN, draw_intro)]
for i, c in enumerate(CASES):
    SCENES.append((f"case{i+1}", CASE_LEN, (lambda cc: (lambda fig, t: draw_case(fig, t, cc)))(c)))
SCENES.append(("outro", OUTRO_LEN, draw_outro))


def render_frame(fn, t):
    fig = new_fig()
    fn(fig, t)
    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
    plt.close(fig)
    return buf


def fade(img, t, length):
    k = min(1.0, t / 0.3, (length - t) / 0.3)
    if k >= 1:
        return img
    bg = np.array([0x0e, 0x16, 0x28], dtype=np.float32)
    return (img.astype(np.float32) * k + bg * (1 - k)).astype(np.uint8)


def render_scene(name, length, fn, outdir):
    tmp = os.path.join(outdir, f"{name}.tmp.mp4")
    final = os.path.join(outdir, f"{name}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nfr = int(round(length * FPS))
    for i in range(nfr):
        t = i / FPS
        img = fade(render_frame(fn, t), t, length)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)
    return final


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        name, t, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
        fn = {n: f for n, _, f in SCENES}[name]
        from PIL import Image
        Image.fromarray(render_frame(fn, t)).save(out)
    elif mode == "render":
        outdir = sys.argv[2]
        os.makedirs(outdir, exist_ok=True)
        only = sys.argv[3:] or [n for n, _, _ in SCENES]
        for n, L, f in SCENES:
            if n in only:
                print("render", n, flush=True)
                render_scene(n, L, f, outdir)
