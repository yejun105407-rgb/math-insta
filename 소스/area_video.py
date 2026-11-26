"""홍예준T · 미적분Ⅰ 넓이 공식(6·12·20·30) 세로 릴스 영상 생성기 (v2, 브랜드 스타일).

usage:
  python3 area_video2.py still <scene> <t> <out.png>
  python3 area_video2.py render <outdir> [scene ...]
"""
import sys, os, subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, Ellipse

W, H, FPS = 1080, 1920, 30
SLOW = 1.3   # 애니메이션 속도 배율 (클수록 느림)
HOLD = 1.5   # 장면 끝에 멈춰 있는 시간(초)
DPI = 100

NEON = "#2bff6e"
NEON_D = "#16a34a"
YELLOW = "#ffd23f"
WHITE = "#ffffff"
MUTED = "#9fb5a6"
INK = "#06110a"
RED = "#ff4d2e"
CURVE = "#ffffff"
LINE = "#ffd23f"

plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["axes.unicode_minus"] = False


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def seg(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    return ease((t - a) / (b - a))


# ---------------- background (rendered once) ----------------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([0x10, 0x6b, 0x33], float)
    mid = np.array([0x04, 0x22, 0x10], float)
    bot = np.array([0x01, 0x07, 0x03], float)
    k1 = np.clip(y / 0.45, 0, 1)
    k2 = np.clip((y - 0.45) / 0.55, 0, 1)
    col = np.where(y < 0.45, top * (1 - k1) + mid * k1, mid * (1 - k2) + bot * k2)
    img = np.repeat(col[:, None, :], W, axis=1).reshape(H, W, 3)
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.figimage(img.astype(np.uint8), 0, 0, origin="upper")
    # rings (deco) — top area
    def ring(cx, cy, r, lw, a):
        fig.patches.append(Ellipse((cx, cy), 2 * r, 2 * r * W / H,
                                   transform=fig.transFigure,
                                   fill=False, ec=NEON_D, lw=lw, alpha=a))
    ring(0.80, 0.905, 0.075, 16, 0.30)
    ring(0.93, 0.80, 0.045, 10, 0.22)

    # big soft circle lower-left
    fig.patches.append(Ellipse((0.02, 0.28), 0.60, 0.60 * W / H, transform=fig.transFigure,
                              fc=NEON_D, ec="none", alpha=0.07))
    fig.canvas.draw()
    bg = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
    plt.close(fig)
    return bg


BG = None


def new_fig():
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.figimage(BG, 0, 0, origin="upper")
    return fig


def rich(fig, y, parts, fs, weight="black", x=0.5, ha="center", alpha=1.0):
    """multi-colored one-line text. parts = [(text, color), ...]"""
    r = fig.canvas.get_renderer()
    ts = [fig.text(0, y, s, color=c, fontsize=fs, fontweight=weight, va="center",
                   ha="left", alpha=alpha) for s, c in parts]
    ws = [t.get_window_extent(r).width / W for t in ts]
    total = sum(ws)
    x0 = x - total / 2 if ha == "center" else x
    for t, w in zip(ts, ws):
        t.set_x(x0)
        x0 += w


def logo(fig, alpha=1.0):
    for dx in (0.0, 0.022):
        x = 0.065 + dx
        fig.patches.append(Polygon([(x, 0.950), (x + 0.010, 0.950), (x + 0.022, 0.968),
                                    (x + 0.012, 0.968)], closed=True,
                                   transform=fig.transFigure, fc=NEON, ec="none",
                                   alpha=alpha))
    fig.text(0.118, 0.959, "홍예준T", fontsize=26, fontweight="black", color=NEON,
             va="center", ha="left", alpha=alpha)


def tagline(fig, text, y, alpha=1.0):
    fig.text(0.5, y, "*  " + " ".join(text) + "  *", ha="center", va="center",
             fontsize=19, fontweight="bold", color=WHITE, alpha=0.75 * alpha)


def subject_band(fig, alpha=1.0):
    fig.patches.append(FancyBboxPatch((0.0, 0.028), 1.0, 0.058, boxstyle="square,pad=0",
                                      transform=fig.transFigure, fc=NEON, ec="none",
                                      alpha=alpha))
    fig.text(0.065, 0.057, "과목명", fontsize=30, fontweight="black", color=INK,
             style="italic", va="center", ha="left", alpha=alpha)
    fig.patches.append(FancyBboxPatch((0.245, 0.040), 0.69, 0.034,
                                      boxstyle="square,pad=0", transform=fig.transFigure,
                                      fc=WHITE, ec=INK, lw=3, alpha=alpha))
    fig.text(0.27, 0.057, "미적분Ⅰ  ·  정적분의 활용", fontsize=27, fontweight="black",
             color=RED, va="center", ha="left", alpha=alpha)


def chrome(fig, alpha=1.0):
    logo(fig, alpha)
    subject_band(fig, alpha)


# ---------------- cases ----------------
CASES = [
    dict(no="01", head="이차함수", sub="직선과 두 점에서 만날 때",
         m=1, n=1, den=6, a=0.55, al=-1.0, be=3.0, line=(0.5, 1.2),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{3}}{6}$",
         shape=r"$f-g=a(x-\alpha)(x-\beta)$",
         cap=[("서로 다른 두 근", NEON), ("  →  세제곱 ÷ 6", WHITE)]),
    dict(no="02", head="삼차함수", sub="한 점에서 접하고, 한 점에서 만날 때",
         m=2, n=1, den=12, a=0.35, al=-1.0, be=3.0, line=(0.4, 1.0),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{4}}{12}$",
         shape=r"$f-g=a(x-\alpha)^{2}(x-\beta)$",
         cap=[("중근 + 단순근", NEON), ("  →  네제곱 ÷ 12", WHITE)]),
    dict(no="03", head="사차함수", sub="변곡점에서 접하고, 한 점에서 만날 때",
         m=3, n=1, den=20, a=0.12, al=-1.0, be=3.0, line=(0.3, 1.0),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{5}}{20}$",
         shape=r"$f-g=a(x-\alpha)^{3}(x-\beta)$",
         cap=[("삼중근 + 단순근", NEON), ("  →  다섯제곱 ÷ 20", WHITE)]),
    dict(no="04", head="사차함수", sub="두 점에서 접할 때",
         m=2, n=2, den=30, a=0.18, al=-1.0, be=3.0, line=(0.3, 0.6),
         formula=r"$S=\frac{|a|(\beta-\alpha)^{5}}{30}$",
         shape=r"$f-g=a(x-\alpha)^{2}(x-\beta)^{2}$",
         cap=[("중근 2개", NEON), ("  →  다섯제곱 ÷ 30", WHITE)]),
]

INTRO_LEN = 5.0
CASE_LEN = 8.5
OUTRO_LEN = 7.0


PARTS = {
    "A": dict(idx=[0, 1], ep="1편", name="이차 · 삼차함수 편",
              title=[("이차 · 삼차 ", WHITE), ("넓이 공식", YELLOW)],
              tiles=[("÷6", "이차 · 서로 다른 두 근"), ("÷12", "삼차 · 중근 + 단순근")],
              big="÷6   ÷12", file="01_넓이공식_이차삼차_6-12"),
    "B": dict(idx=[2, 3], ep="2편", name="사차함수 편",
              title=[("사차함수 ", WHITE), ("넓이 공식", YELLOW)],
              tiles=[("÷20", "사차 · 삼중근 + 단순근"), ("÷30", "사차 · 중근 2개")],
              big="÷20   ÷30", file="02_넓이공식_사차_20-30"),
    "C": dict(idx=[], ep="3편", name="삼차함수 세 교점 (등간격) 편",
              title=[("세 교점 ", WHITE), ("등간격", YELLOW), (" 넓이", WHITE)],
              tiles=[("÷4", "한쪽 넓이  |a|d⁴/4"), (r"$S_1=S_2$", "두 넓이는 항상 같다")],
              big="÷4", file="03_넓이공식_삼차등간격"),
}
PART = PARTS["A"]


def draw_intro(fig, t):
    P = PART
    chrome(fig)
    p = seg(t, 0.0, 0.6)
    tagline(fig, "탄탄한 내신대비 자료", 0.875, p)
    fig.text(0.07, 0.80, "미적분Ⅰ", fontsize=78, fontweight="black", color=NEON,
             va="center", ha="left", alpha=p)
    fig.text(0.93, 0.80, P["ep"], fontsize=30, fontweight="black", color=INK,
             va="center", ha="right", alpha=p,
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=YELLOW,
                       ec="none", alpha=p))
    p2 = seg(t, 0.3, 0.9)
    rich(fig, 0.73, P["title"], 66, x=0.07, ha="left", alpha=p2)
    for i, (s_, lab) in enumerate(P["tiles"]):
        p = seg(t, 1.0 + 0.4 * i, 1.5 + 0.4 * i)
        if p <= 0:
            continue
        cx = 0.29 if i == 0 else 0.71
        cy = 0.47 - 0.015 * (1 - p)
        fig.patches.append(FancyBboxPatch((cx - 0.19, cy - 0.11), 0.38, 0.22,
                                          boxstyle="round,pad=0,rounding_size=0.03",
                                          transform=fig.transFigure, fc="#03140a",
                                          ec=NEON, lw=3, alpha=0.9 * p))
        fig.text(cx, cy + 0.03, s_, fontsize=104 if len(s_) <= 3 else 66, fontweight="black", color=NEON,
                 ha="center", va="center", alpha=p)
        fig.text(cx, cy - 0.07, lab, fontsize=23, fontweight="bold", color=WHITE,
                 ha="center", va="center", alpha=p)
    p = seg(t, 2.4, 3.0)
    rich(fig, 0.27, [("이 숫자만 알면 ", WHITE), ("적분 계산 없이", YELLOW),
                     (" 바로 답", WHITE)], 34, alpha=p)
    p = seg(t, 3.0, 3.6)
    fig.text(0.5, 0.215, "공식 → 예제 순서로 바로 연습해요", fontsize=26,
             fontweight="bold", color=MUTED, ha="center", va="center", alpha=p)


def draw_cover(fig, t=0):
    P = PART
    chrome(fig)
    tagline(fig, "탄탄한 내신대비 자료", 0.845)
    fig.text(0.5, 0.775, P["ep"], fontsize=34, fontweight="black", color=INK,
             ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=YELLOW, ec="none"))
    fig.text(0.5, 0.69, "미적분Ⅰ 넓이 공식", fontsize=72, fontweight="black",
             color=WHITE, ha="center", va="center")
    fig.text(0.5, 0.545, P["big"], fontsize=125, fontweight="black", color=NEON,
             ha="center", va="center")
    fig.text(0.5, 0.425, P["name"], fontsize=40, fontweight="black", color=INK,
             ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.5,rounding_size=1.0", fc=NEON, ec="none"))
    rich(fig, 0.33, [("적분 계산 없이 ", WHITE), ("10초 컷", YELLOW)], 46)
    fig.text(0.5, 0.265, "공식 + 예제 풀이까지", fontsize=30, fontweight="bold",
             color=MUTED, ha="center", va="center")


def draw_case(fig, t, c):
    chrome(fig)
    pa = seg(t, 0.0, 0.5)
    # number chip + heading (left aligned)
    fig.text(0.07, 0.885, f"TYPE {c['no']}", fontsize=24, fontweight="black", color=INK,
             ha="left", va="center", alpha=pa,
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=NEON,
                       ec="none", alpha=pa))
    fig.text(0.07, 0.832, c["head"], fontsize=64, fontweight="black", color=WHITE,
             ha="left", va="center", alpha=pa)
    fig.text(0.07, 0.781, c["sub"], fontsize=30, fontweight="bold", color=YELLOW,
             ha="left", va="center", alpha=pa)

    # graph card
    pc0 = seg(t, 0.2, 0.7)
    fig.patches.append(FancyBboxPatch((0.05, 0.395), 0.90, 0.345,
                                      boxstyle="round,pad=0,rounding_size=0.03",
                                      transform=fig.transFigure, fc="#020c05",
                                      ec=NEON_D, lw=2, alpha=0.8 * pc0))
    ax = fig.add_axes([0.08, 0.41, 0.84, 0.315])
    ax.set_zorder(5)
    ax.set_facecolor("none")
    ax.patch.set_alpha(0)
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
    yin = np.concatenate([f(np.linspace(al - 0.8, be + 0.8, 200)), g(xs)])
    ylo = min(yin.min() - 1.0, -0.8)
    yhi = min(yin.max() + 1.0, ylo + 12)
    ax.set_xlim(x0, x1); ax.set_ylim(ylo, yhi)
    ax.axhline(0, color="#1f4a2c", lw=2, zorder=1, alpha=pc0)
    ax.axvline(0, color="#1f4a2c", lw=2, zorder=1, alpha=pc0)

    pcv = seg(t, 0.8, 2.3)
    if pcv > 0:
        nn = max(2, int(len(xs) * pcv))
        ax.plot(xs[:nn], f(xs[:nn]), color=CURVE, lw=6, zorder=4, solid_capstyle="round")
    pl = seg(t, 2.1, 3.0)
    if pl > 0:
        nn = max(2, int(len(xs) * pl))
        ax.plot(xs[:nn], g(xs[:nn]), color=LINE, lw=5, zorder=3, solid_capstyle="round")
    pm = seg(t, 3.0, 3.5)
    if pm > 0:
        for xv, lab in ((al, r"$\alpha$"), (be, r"$\beta$")):
            ax.plot([xv, xv], [ylo, g(xv)], ls=(0, (4, 4)), color=MUTED, lw=2,
                    alpha=pm, zorder=1)
            ax.plot([xv], [g(xv)], "o", ms=17, color=NEON, alpha=pm, zorder=6,
                    mec=INK, mew=3)
            ax.text(xv, ylo + 0.2, lab, ha="center", va="bottom", fontsize=40,
                    color=WHITE, alpha=pm)
    pf = seg(t, 3.4, 5.2)
    if pf > 0:
        xr = np.linspace(al, al + (be - al) * pf, 300)
        ax.fill_between(xr, f(xr), g(xr), color=NEON, alpha=0.42, zorder=2, lw=0,
                        hatch="//", edgecolor=NEON)

    # formula card (white) appears after the area
    pF = seg(t, 5.2, 5.8)
    if pF > 0:
        yy = 0.30 - 0.01 * (1 - pF)
        fig.patches.append(FancyBboxPatch((0.05, yy - 0.065), 0.90, 0.13,
                                          boxstyle="round,pad=0,rounding_size=0.03",
                                          transform=fig.transFigure, fc=WHITE,
                                          ec="none", alpha=pF))
        fig.text(0.40, yy + 0.008, c["formula"], fontsize=58, color=INK,
                 ha="center", va="center", alpha=pF)
        fig.text(0.80, yy, f"÷{c['den']}", fontsize=50, fontweight="black", color=INK,
                 ha="center", va="center", alpha=pF,
                 bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.6", fc=NEON,
                           ec="none", alpha=pF))
    pS = seg(t, 5.9, 6.5)
    if pS > 0:
        fig.text(0.5, 0.195, c["shape"], fontsize=32, color=MUTED, ha="center",
                 va="center", alpha=pS)
        rich(fig, 0.145, c["cap"], 32, alpha=pS)
    fig.text(0.5, 0.105, "a : f − g 의 최고차항 계수", ha="center", va="center",
             fontsize=22, color=MUTED, alpha=seg(t, 6.4, 7.0))


def draw_outro(fig, t):
    chrome(fig)
    p = seg(t, 0.0, 0.5)
    fig.text(0.07, 0.885, "SUMMARY", fontsize=24, fontweight="black", color=INK,
             ha="left", va="center", alpha=p,
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=NEON,
                       ec="none", alpha=p))
    rich(fig, 0.83, [("한 장으로 ", WHITE), ("끝", YELLOW)], 64, x=0.07, ha="left", alpha=p)
    rows = [
        (r"$a(x-\alpha)(x-\beta)$", r"$(\beta-\alpha)^{3}$", "6"),
        (r"$a(x-\alpha)^{2}(x-\beta)$", r"$(\beta-\alpha)^{4}$", "12"),
        (r"$a(x-\alpha)^{3}(x-\beta)$", r"$(\beta-\alpha)^{5}$", "20"),
        (r"$a(x-\alpha)^{2}(x-\beta)^{2}$", r"$(\beta-\alpha)^{5}$", "30"),
    ]
    rows = [rows[k] for k in PART["idx"]]
    for i, (sh, pw, dn) in enumerate(rows):
        p = seg(t, 0.5 + 0.35 * i, 1.0 + 0.35 * i)
        if p <= 0:
            continue
        y = 0.71 - 0.095 * i
        fig.patches.append(FancyBboxPatch((0.05, y - 0.038), 0.90, 0.076,
                                          boxstyle="round,pad=0,rounding_size=0.02",
                                          transform=fig.transFigure, fc="#03140a",
                                          ec=NEON_D, lw=2, alpha=0.9 * p))
        fig.patches.append(FancyBboxPatch((0.78, y - 0.038), 0.17, 0.076,
                                          boxstyle="round,pad=0,rounding_size=0.02",
                                          transform=fig.transFigure, fc=NEON,
                                          ec="none", alpha=p))
        fig.text(0.08, y, sh, ha="left", va="center", fontsize=31, color=WHITE, alpha=p)
        fig.text(0.63, y, pw, ha="center", va="center", fontsize=31, color=YELLOW, alpha=p)
        fig.text(0.865, y, "÷" + dn, ha="center", va="center", fontsize=40,
                 fontweight="black", color=INK, alpha=p)
    p = seg(t, 1.6, 2.2)
    fig.text(0.5, 0.45, "같은 a, α, β 만 찾으면 대입 한 번", ha="center", va="center",
             fontsize=30, fontweight="bold", color=WHITE, alpha=p)
    p = seg(t, 2.4, 3.0)
    rich(fig, 0.385, [("⚠ 서술형", YELLOW), ("은 정적분 풀이 과정을 꼭 쓰기", WHITE)], 27,
         weight="bold", alpha=p)
    p = seg(t, 3.2, 3.8)
    rich(fig, 0.30, [("저장", NEON), ("해두고 시험 전날 다시 보기", WHITE)], 30, alpha=p)


EXAMPLE_LEN = 9.5

EXAMPLES = [
    dict(no="01", den=6,
         prob=[r"곡선 $y=x^{2}-2x$ 와 직선 $y=x+4$ 로", "둘러싸인 부분의 넓이는?"],
         f=lambda x: x ** 2 - 2 * x, g=lambda x: x + 4, al=-1, be=4,
         xr=(-2.3, 5.3), xlim=(-2.6, 5.6), ylim=(-2.2, 11),
         eq=r"$x^{2}-2x=x+4\ \Rightarrow\ (x+1)(x-4)=0$",
         res=r"→  $\alpha=-1,\ \beta=4$   (서로 다른 두 근)",
         formula=r"$S=\frac{|1|\cdot\{4-(-1)\}^{3}}{6}$", ans=r"$=\frac{125}{6}$",
         chk="125/6"),
    dict(no="02", den=12,
         prob=[r"곡선 $y=x^{3}$ 과 직선 $y=3x-2$ 로", "둘러싸인 부분의 넓이는?"],
         f=lambda x: x ** 3, g=lambda x: 3 * x - 2, al=-2, be=1,
         xr=(-2.45, 2.0), xlim=(-2.8, 2.4), ylim=(-11, 6),
         eq=r"$x^{3}-3x+2=(x-1)^{2}(x+2)=0$",
         res=r"→  $\alpha=-2,\ \beta=1$   ($x=1$ 중근 → 접점)",
         formula=r"$S=\frac{|1|\cdot\{1-(-2)\}^{4}}{12}$", ans=r"$=\frac{27}{4}$",
         chk="27/4"),
    dict(no="03", den=20,
         prob=[r"곡선 $y=x^{4}-2x^{3}$ 과 $x$축으로", "둘러싸인 부분의 넓이는?"],
         f=lambda x: x ** 4 - 2 * x ** 3, g=lambda x: 0 * x, al=0, be=2,
         xr=(-0.75, 2.45), xlim=(-1.0, 2.7), ylim=(-2.6, 3.2),
         eq=r"$x^{4}-2x^{3}=x^{3}(x-2)=0$",
         res=r"→  $\alpha=0,\ \beta=2$   ($x=0$ 삼중근)",
         formula=r"$S=\frac{|1|\cdot(2-0)^{5}}{20}$", ans=r"$=\frac{8}{5}$",
         chk="8/5"),
    dict(no="04", den=30,
         prob=[r"곡선 $y=x^{4}-2x^{2}$ 과 직선 $y=-1$ 로", "둘러싸인 부분의 넓이는?"],
         f=lambda x: x ** 4 - 2 * x ** 2, g=lambda x: -1 + 0 * x, al=-1, be=1,
         xr=(-1.65, 1.65), xlim=(-1.9, 1.9), ylim=(-1.7, 2.4),
         eq=r"$x^{4}-2x^{2}+1=(x+1)^{2}(x-1)^{2}=0$",
         res=r"→  $\alpha=-1,\ \beta=1$   (중근 2개 → 접점 2개)",
         formula=r"$S=\frac{|1|\cdot\{1-(-1)\}^{5}}{30}$", ans=r"$=\frac{16}{15}$",
         chk="16/15"),
]


def draw_example(fig, t, e):
    chrome(fig)
    pa = seg(t, 0.0, 0.5)
    fig.text(0.07, 0.885, e.get("chip", f"TYPE {e['no']}  ·  ÷{e['den']}"), fontsize=24,
             fontweight="black", color=INK, ha="left", va="center", alpha=pa,
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=NEON,
                       ec="none", alpha=pa))
    fig.text(0.07, 0.832, "예제", fontsize=64, fontweight="black", color=WHITE,
             ha="left", va="center", alpha=pa)
    fig.text(0.07, 0.781, "공식으로 바로 풀기", fontsize=30, fontweight="bold",
             color=YELLOW, ha="left", va="center", alpha=pa)
    pp = seg(t, 0.3, 0.9)
    fig.patches.append(FancyBboxPatch((0.05, 0.665), 0.90, 0.085,
                                      boxstyle="round,pad=0,rounding_size=0.025",
                                      transform=fig.transFigure, fc=WHITE, ec="none",
                                      alpha=pp))
    fig.text(0.5, 0.722, e["prob"][0], fontsize=30, fontweight="bold", color=INK,
             ha="center", va="center", alpha=pp)
    fig.text(0.5, 0.688, e["prob"][1], fontsize=30, fontweight="bold", color=INK,
             ha="center", va="center", alpha=pp)

    pc0 = seg(t, 0.8, 1.3)
    fig.patches.append(FancyBboxPatch((0.05, 0.43), 0.90, 0.215,
                                      boxstyle="round,pad=0,rounding_size=0.03",
                                      transform=fig.transFigure, fc="#020c05",
                                      ec=NEON_D, lw=2, alpha=0.8 * pc0))
    ax = fig.add_axes([0.08, 0.44, 0.84, 0.195])
    ax.set_zorder(5); ax.set_facecolor("none")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    f, g, al, be = e["f"], e["g"], e["al"], e["be"]
    roots = e.get("roots", [(al, r"$\alpha$"), (be, r"$\beta$")])
    xs = np.linspace(*e["xr"], 500)
    ax.set_xlim(*e["xlim"]); ax.set_ylim(*e["ylim"])
    ax.axhline(0, color="#1f4a2c", lw=2, alpha=pc0)
    ax.axvline(0, color="#1f4a2c", lw=2, alpha=pc0)
    pcv = seg(t, 1.0, 2.2)
    if pcv > 0:
        nn = max(2, int(len(xs) * pcv))
        ax.plot(xs[:nn], f(xs[:nn]), color=CURVE, lw=5, zorder=4, solid_capstyle="round")
    pl = seg(t, 1.8, 2.6)
    if pl > 0:
        xl = np.linspace(*e["xlim"], 300)
        nn = max(2, int(len(xl) * pl))
        ax.plot(xl[:nn], g(xl[:nn]), color=LINE, lw=4, zorder=3, solid_capstyle="round")
    pf = seg(t, 2.6, 3.6)
    if pf > 0:
        xr = np.linspace(al, al + (be - al) * pf, 200)
        ax.fill_between(xr, f(xr), g(xr), color=NEON, alpha=0.42, zorder=2, lw=0,
                        hatch="//", edgecolor=NEON)

    # ① 교점 찾기
    p = seg(t, 3.5, 4.0)
    if p > 0:
        fig.text(0.07, 0.400, "①  교점 찾기", fontsize=30, fontweight="black",
                 color=NEON, ha="left", va="center", alpha=p)
    p = seg(t, 4.0, 4.5)
    if p > 0:
        fig.text(0.11, 0.360, e["eq"], fontsize=30, color=WHITE, ha="left",
                 va="center", alpha=p)
    p = seg(t, 4.7, 5.2)
    if p > 0:
        fig.text(0.11, 0.322, e["res"], fontsize=28, fontweight="bold", color=YELLOW,
                 ha="left", va="center", alpha=p)
        dy = (e["ylim"][1] - e["ylim"][0]) * 0.06
        for xv, lab in roots:
            ax.plot([xv], [g(xv)], "o", ms=15, color=NEON, mec=INK, mew=3,
                    zorder=6, alpha=p)
            ax.text(xv + e.get("lab_dx", 0), g(xv) - dy, lab, fontsize=34, color=WHITE, ha="center",
                    va="top", alpha=p, zorder=7)
    # ② 넓이 공식
    p = seg(t, 5.5, 6.0)
    if p > 0:
        fig.text(0.07, 0.275, e.get("step2", f"②  넓이 공식  (÷{e['den']})"), fontsize=30,
                 fontweight="black", color=NEON, ha="left", va="center", alpha=p)
    pF = seg(t, 6.0, 6.6)
    if pF > 0:
        yy = 0.19
        fig.patches.append(FancyBboxPatch((0.05, yy - 0.055), 0.90, 0.11,
                                          boxstyle="round,pad=0,rounding_size=0.03",
                                          transform=fig.transFigure, fc=WHITE,
                                          ec="none", alpha=pF))
        fig.text(0.37, yy, e["formula"], fontsize=44, color=INK, ha="center",
                 va="center", alpha=pF)
        q = seg(t, 6.9, 7.4)
        if q > 0:
            fig.text(0.80, yy, e["ans"], fontsize=48, color=INK, ha="center",
                     va="center", alpha=q,
                     bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.6", fc=NEON,
                               ec="none", alpha=q))
    p = seg(t, 7.7, 8.2)
    rich(fig, 0.107, [("✓ 정적분으로 계산해도 ", WHITE), ("똑같이 " + e["chk"], NEON)],
         24, weight="bold", alpha=p)



EQ_EX = dict(no="05", den=4, chip="등간격  ·  ÷4",
             prob=[r"곡선 $y=x^{3}-3x$ 와 직선 $y=x$ 로", "둘러싸인 부분의 넓이는?"],
             f=lambda x: x ** 3 - 3 * x, g=lambda x: x, al=-2, be=2,
             roots=[(-2, r"$\alpha$"), (0, r"$\beta$"), (2, r"$\gamma$")], lab_dx=0.25,
             xr=(-2.35, 2.35), xlim=(-2.7, 2.7), ylim=(-6.5, 6.5),
             eq=r"$x^{3}-3x=x\ \Rightarrow\ x(x+2)(x-2)=0$",
             res=r"→  $x=-2,\ 0,\ 2$   (간격 $d=2$, 등간격)",
             step2="②  넓이 공식  (한쪽 ÷4, 두 배)",
             formula=r"$S=2\times\frac{|1|\cdot 2^{4}}{4}$", ans=r"$=8$", chk="8")


def draw_case_eq(fig, t):
    chrome(fig)
    pa = seg(t, 0.0, 0.5)
    fig.text(0.07, 0.885, "TYPE 05  ·  등간격", fontsize=24, fontweight="black",
             color=INK, ha="left", va="center", alpha=pa,
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=NEON,
                       ec="none", alpha=pa))
    fig.text(0.07, 0.832, "삼차함수", fontsize=64, fontweight="black", color=WHITE,
             ha="left", va="center", alpha=pa)
    fig.text(0.07, 0.781, "직선과 세 점에서 같은 간격으로 만날 때", fontsize=30,
             fontweight="bold", color=YELLOW, ha="left", va="center", alpha=pa)
    pc0 = seg(t, 0.2, 0.7)
    fig.patches.append(FancyBboxPatch((0.05, 0.395), 0.90, 0.345,
                                      boxstyle="round,pad=0,rounding_size=0.03",
                                      transform=fig.transFigure, fc="#020c05",
                                      ec=NEON_D, lw=2, alpha=0.8 * pc0))
    ax = fig.add_axes([0.08, 0.41, 0.84, 0.315])
    ax.set_zorder(5); ax.set_facecolor("none")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    d0 = 2.0
    g = lambda x: 0.4 * x + 0.6
    f = lambda x: g(x) + 0.45 * (x + d0) * x * (x - d0)
    xs = np.linspace(-2.75, 2.75, 600)
    ax.set_xlim(-3.3, 3.3); ax.set_ylim(-3.6, 4.8)
    ax.axhline(0, color="#1f4a2c", lw=2, alpha=pc0)
    ax.axvline(0, color="#1f4a2c", lw=2, alpha=pc0)
    pcv = seg(t, 0.8, 2.3)
    if pcv > 0:
        nn = max(2, int(len(xs) * pcv))
        ax.plot(xs[:nn], f(xs[:nn]), color=CURVE, lw=6, zorder=4, solid_capstyle="round")
    pl = seg(t, 2.1, 3.0)
    if pl > 0:
        xl = np.linspace(-3.3, 3.3, 300)
        nn = max(2, int(len(xl) * pl))
        ax.plot(xl[:nn], g(xl[:nn]), color=LINE, lw=5, zorder=3, solid_capstyle="round")
    pm = seg(t, 3.0, 3.5)
    if pm > 0:
        for xv, lab in ((-d0, r"$\alpha$"), (0, r"$\beta$"), (d0, r"$\gamma$")):
            ax.plot([xv], [g(xv)], "o", ms=17, color=NEON, mec=INK, mew=3, zorder=6,
                    alpha=pm)
            ax.text(xv + 0.28, g(xv) - 0.25, lab, fontsize=38, color=WHITE, ha="center",
                    va="top", alpha=pm, zorder=7)
        # d arrows
        yb = -3.0
        for xa, xb in ((-d0, 0), (0, d0)):
            ax.annotate("", xy=(xb, yb), xytext=(xa, yb), alpha=pm,
                        arrowprops=dict(arrowstyle="<->", color=MUTED, lw=2.5))
            ax.text((xa + xb) / 2, yb + 0.15, r"$d$", fontsize=34, color=MUTED,
                    ha="center", va="bottom", alpha=pm)
    p1 = seg(t, 3.5, 4.5)
    if p1 > 0:
        xr = np.linspace(-d0, -d0 + d0 * p1, 200)
        ax.fill_between(xr, f(xr), g(xr), color=NEON, alpha=0.42, zorder=2, lw=0,
                        hatch="//", edgecolor=NEON)
    p2 = seg(t, 4.5, 5.5)
    if p2 > 0:
        xr = np.linspace(0, d0 * p2, 200)
        ax.fill_between(xr, f(xr), g(xr), color=YELLOW, alpha=0.40, zorder=2, lw=0,
                        hatch="\\\\", edgecolor=YELLOW)
    pS = seg(t, 5.5, 6.0)
    if pS > 0:
        ax.text(-1.0, g(-1.0) + 0.55, r"$S_1$", fontsize=40, color=WHITE, ha="center",
                va="center", alpha=pS, zorder=8)
        ax.text(1.0, g(1.0) - 0.55, r"$S_2$", fontsize=40, color=WHITE, ha="center",
                va="center", alpha=pS, zorder=8)
    pF = seg(t, 6.0, 6.6)
    if pF > 0:
        yy = 0.30 - 0.01 * (1 - pF)
        fig.patches.append(FancyBboxPatch((0.05, yy - 0.065), 0.90, 0.13,
                                          boxstyle="round,pad=0,rounding_size=0.03",
                                          transform=fig.transFigure, fc=WHITE,
                                          ec="none", alpha=pF))
        fig.text(0.40, yy + 0.008, r"$S_1=S_2=\frac{|a|\,d^{4}}{4}$", fontsize=56,
                 color=INK, ha="center", va="center", alpha=pF)
        fig.text(0.82, yy, "÷4", fontsize=50, fontweight="black", color=INK,
                 ha="center", va="center", alpha=pF,
                 bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.6", fc=NEON,
                           ec="none", alpha=pF))
    pS = seg(t, 6.7, 7.3)
    if pS > 0:
        fig.text(0.5, 0.195, r"$\beta-\alpha=\gamma-\beta=d$ ,   전체 넓이 $=|a|\,d^{4}/2$",
                 fontsize=30, color=MUTED, ha="center", va="center", alpha=pS)
        rich(fig, 0.145, [("가운데 교점 = 변곡점", NEON), ("  →  두 넓이가 같음", WHITE)], 30,
             alpha=pS)
    fig.text(0.5, 0.105, "a : f − g 의 최고차항 계수", ha="center", va="center",
             fontsize=22, color=MUTED, alpha=seg(t, 7.3, 7.9))


def draw_outro_eq(fig, t):
    chrome(fig)
    p = seg(t, 0.0, 0.5)
    fig.text(0.07, 0.885, "SUMMARY", fontsize=24, fontweight="black", color=INK,
             ha="left", va="center", alpha=p,
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=NEON,
                       ec="none", alpha=p))
    rich(fig, 0.83, [("한 장으로 ", WHITE), ("끝", YELLOW)], 64, x=0.07, ha="left", alpha=p)
    rows = [("세 교점 등간격 (간격 d)", r"$S_1=S_2$"),
            ("한쪽 넓이", r"$\frac{|a|\,d^{4}}{4}$"),
            ("전체 넓이", r"$\frac{|a|\,d^{4}}{2}$"),
            ("가운데 교점", "변곡점")]
    for i, (lab, val) in enumerate(rows):
        p = seg(t, 0.5 + 0.35 * i, 1.0 + 0.35 * i)
        if p <= 0:
            continue
        y = 0.71 - 0.085 * i
        fig.patches.append(FancyBboxPatch((0.05, y - 0.034), 0.90, 0.068,
                                          boxstyle="round,pad=0,rounding_size=0.02",
                                          transform=fig.transFigure, fc="#03140a",
                                          ec=NEON_D, lw=2, alpha=0.9 * p))
        fig.patches.append(FancyBboxPatch((0.62, y - 0.034), 0.33, 0.068,
                                          boxstyle="round,pad=0,rounding_size=0.02",
                                          transform=fig.transFigure, fc=NEON,
                                          ec="none", alpha=p))
        fig.text(0.08, y, lab, ha="left", va="center", fontsize=28, fontweight="bold",
                 color=WHITE, alpha=p)
        fig.text(0.785, y, val, ha="center", va="center",
                 fontsize=50 if "frac" in val else 38,
                 fontweight="black", color=INK, alpha=p)
    p = seg(t, 2.2, 2.8)
    fig.text(0.5, 0.39, "두 부분 넓이가 같다 → 직선이 변곡점을 지난다", ha="center",
             va="center", fontsize=28, fontweight="bold", color=WHITE, alpha=p)
    p = seg(t, 2.8, 3.4)
    rich(fig, 0.33, [("⚠ 서술형", YELLOW), ("은 정적분 풀이 과정을 꼭 쓰기", WHITE)], 27,
         weight="bold", alpha=p)
    p = seg(t, 3.4, 4.0)
    rich(fig, 0.255, [("저장", NEON), ("해두고 시험 전날 다시 보기", WHITE)], 30, alpha=p)




def mini_graph(fig, rect, f, g, al, be, xlim, ylim, fills=None, lw=6):
    x0, y0, w, h = rect
    fig.patches.append(FancyBboxPatch((x0, y0), w, h,
                                      boxstyle="round,pad=0,rounding_size=0.03",
                                      transform=fig.transFigure, fc="#020c05",
                                      ec=NEON, lw=3))
    ax = fig.add_axes([x0 + 0.02, y0 + 0.012, w - 0.04, h - 0.024])
    ax.set_zorder(5); ax.set_facecolor("none")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    xs = np.linspace(*xlim, 400)
    for (a, b, col) in (fills or [(al, be, NEON)]):
        xr = np.linspace(a, b, 200)
        ax.fill_between(xr, f(xr), g(xr), color=col, alpha=0.55, lw=0, zorder=2)
    ax.plot(xs, g(xs), color=LINE, lw=lw - 1, zorder=3)
    ax.plot(xs, f(xs), color=CURVE, lw=lw, zorder=4)
    return ax


def case_fg(c):
    k, b0 = c["line"]
    g = lambda x: k * x + b0
    f = lambda x: g(x) + c["a"] * (x - c["al"]) ** c["m"] * (x - c["be"]) ** c["n"]
    xs = np.linspace(c["al"] - 0.8, c["be"] + 0.8, 200)
    ys = np.concatenate([f(xs), g(xs)])
    return f, g, (c["al"] - 1.2, c["be"] + 1.2), (ys.min() - 0.6, min(ys.max(), ys.min() + 10) + 0.6)


def draw_cover2(fig, t=0):
    P = PART
    chrome(fig)
    fig.text(0.93, 0.955, P["ep"], fontsize=30, fontweight="black", color=INK,
             ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.3", fc=YELLOW, ec="none"))
    # hook
    head = {"A": "이차 · 삼차", "B": "사차함수", "C": "삼차 등간격"}[[k for k, v in PARTS.items() if v is P][0]]
    fig.text(0.5, 0.790, head, fontsize=104, fontweight="black", color=YELLOW,
             ha="center", va="center")
    fig.text(0.5, 0.705, "넓이 공식", fontsize=90, fontweight="black", color=WHITE,
             ha="center", va="center")
    if P is PARTS["C"]:
        d0 = 2.0
        g = lambda x: 0.4 * x + 0.6
        f = lambda x: g(x) + 0.45 * (x + d0) * x * (x - d0)
        ax = mini_graph(fig, (0.10, 0.425, 0.80, 0.22), f, g, -2, 2, (-3.0, 3.0), (-3.3, 4.6),
                        fills=[(-2, 0, NEON), (0, 2, YELLOW)], lw=7)
        ax.text(-1.0, g(-1.0) + 0.6, r"$S_1$", fontsize=54, color=WHITE, ha="center",
                va="center", zorder=8)
        ax.text(1.0, g(1.0) - 0.6, r"$S_2$", fontsize=54, color=WHITE, ha="center",
                va="center", zorder=8)
        fig.text(0.5, 0.375, r"$S_1=S_2$", fontsize=70, color=NEON, ha="center", va="center")
        fig.text(0.5, 0.318, "세 교점 등간격이면 한쪽 ÷4", fontsize=38, fontweight="black",
                 color=WHITE, ha="center", va="center")
    else:
        labels = {0: "이차함수", 1: "삼차함수", 2: "사차 · 삼중근", 3: "사차 · 중근 2개"}
        for j, k in enumerate(P["idx"]):
            c = CASES[k]
            f, g, xl, yl = case_fg(c)
            x0 = 0.06 if j == 0 else 0.53
            mini_graph(fig, (x0 + 0.02, 0.45, 0.37, 0.19), f, g, c["al"], c["be"], xl, yl)
            fig.text(x0 + 0.205, 0.383, f"÷{c['den']}", fontsize=100, fontweight="black",
                     color=NEON, ha="center", va="center")
            fig.text(x0 + 0.205, 0.322, labels[k], fontsize=32, fontweight="black",
                     color=WHITE, ha="center", va="center")
    fig.text(0.5, 0.25, "적분 계산 없이 10초 컷  ·  예제 포함", fontsize=30, fontweight="black",
             color=INK, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.5,rounding_size=1.0", fc=NEON, ec="none"))


def build_scenes():
    sc = [("intro", INTRO_LEN, draw_intro)]
    for k in PART["idx"]:
        c, e = CASES[k], EXAMPLES[k]
        sc.append((f"case{c['no']}", CASE_LEN, (lambda cc: (lambda fig, t: draw_case(fig, t, cc)))(c)))
        sc.append((f"ex{e['no']}", EXAMPLE_LEN, (lambda ee: (lambda fig, t: draw_example(fig, t, ee)))(e)))
    if PART is PARTS["C"]:
        sc.append(("case05", CASE_LEN, draw_case_eq))
        sc.append(("ex05", EXAMPLE_LEN, (lambda fig, t: draw_example(fig, t, EQ_EX))))
        sc.append(("outro", OUTRO_LEN, draw_outro_eq))
    else:
        sc.append(("outro", OUTRO_LEN, draw_outro))
    sc.append(("cover", 1, draw_cover))
    sc.append(("cover2", 1, draw_cover2))
    return sc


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
    return (img.astype(np.float32) * k + BG.astype(np.float32) * (1 - k)).astype(np.uint8)


def render_scene(name, length, fn, outdir, slow=None, hold=None):
    global SLOW, HOLD
    if slow is not None:
        SLOW, HOLD = slow, hold
    tmp = os.path.join(outdir, f"{name}.tmp.mp4")
    final = os.path.join(outdir, f"{name}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = length * SLOW + HOLD
    for i in range(int(round(total * FPS))):
        rt = i / FPS
        p.stdin.write(fade(render_frame(fn, rt / SLOW), rt, total).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)


if __name__ == "__main__":
    BG = make_bg()
    mode, part = sys.argv[1], sys.argv[2]
    PART = PARTS[part]
    SCENES = build_scenes()
    from PIL import Image
    if mode == "still":
        name, t, out = sys.argv[3], float(sys.argv[4]), sys.argv[5]
        Image.fromarray(render_frame({n: f for n, _, f in SCENES}[name], t)).save(out)
    elif mode == "fit":
        # fit <part> <outdir> name=voice_seconds ...  (voice starts at 0.3s, 1.0s tail)
        outdir = sys.argv[3]
        os.makedirs(outdir, exist_ok=True)
        want = dict(a.split("=") for a in sys.argv[4:])
        for n, L, f in SCENES:
            if n in want:
                v = float(want[n])
                print("fit", n, v, flush=True)
                render_scene(n, L, f, outdir, slow=(v + 0.3) / L, hold=1.0)
    elif mode == "render":
        outdir = sys.argv[3]
        os.makedirs(outdir, exist_ok=True)
        only = sys.argv[4:] or [n for n, _, _ in SCENES if n != "cover"]
        for n, L, f in SCENES:
            if n in only:
                print("render", n, flush=True)
                render_scene(n, L, f, outdir)
