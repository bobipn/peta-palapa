"""Halaman animasi logo C-Ring (lockup vertikal, 3 detik) dengan fungsi render(t).

Pemakaian: python3 tools/brand/anim_logo.py 1080 1080 /path/anim.html
          node tools/brand/anim_frames.js /path/anim.html /path/frames 60 3 1080 1080
          ffmpeg -framerate 60 -i frames/f%04d.png -c:v libx264 -crf 15 -pix_fmt yuv420p out.mp4
"""
import sys, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import build_brand as b
from build_brand import f, Glyphs, build_word, orbit_for, text_path

W, H = int(sys.argv[1]), int(sys.argv[2])
OUT = sys.argv[3]
WHITE = '#FFFFFF'

# ---------- simbol (koordinat unit huruf)
MW, HALO, TMAX = 14.0, 5.0, 7.2
mg = Glyphs(W=MW, uid='m')
ccx = mg.C()
c_d = mg.c_arc(ccx)
word_w = build_word('tmp')[0].x
X0, X1 = -40, 162
arc = orbit_for(word_w)(X0, X1)
orbit_d = arc.taper(TMAX)
halo_d = arc.taper(TMAX, extra=HALO)
pts = []
for i in range(121):
    th = arc.t0 + (arc.t1 - arc.t0) * i / 120
    pts.append((arc.ux + arc.r * math.cos(th), arc.uy + arc.r * math.sin(th)))
center_d = 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts)
ytop = arc.y(X1) - TMAX
vcx = (ccx + (X0 + X1) / 2) / 2
vcy = (50 + (ytop + 100) / 2) / 2
mark_h = 100 - ytop

# panjang busur C (elips) untuk animasi stroke
a, bb = mg.a, 50 - mg.h
L_c = 0.0
prev = None
for i in range(721):
    th = math.radians(36 + (360 - 72) * i / 720)
    p = (ccx + a * math.cos(th), 50 - bb * math.sin(th))
    if prev: L_c += math.dist(p, prev)
    prev = p

# ---------- wordmark polos (tanpa orbit), dibungkus per huruf
wg, _ = build_word('w')
letters = [[0], [1], [2], [3], [4], [5, 6]]          # C, -, R, I, N, G(busur+palang)
def word_svg(ink, idp):
    gs = ''.join(f'<g id="{idp}{k}">' + ''.join(wg.els[j] for j in idx) + '</g>' for k, idx in enumerate(letters))
    return f'<g fill="none" stroke="{ink}" color="{ink}" stroke-width="{f(wg.W)}" stroke-linecap="butt">{gs}</g>'
TAG_CAP = 21 * (min(W, H) / 1080)
SW0 = 0.84 * (min(W, H) / 1080)
# jarak antarhuruf dijaga lega (0,24 em); ukuran huruf diperkecil sampai lebar tagline <= 1,12x wordmark
trk = 0.24
while True:
    tag_path, tag_w = text_path(b.TAGLINE, TAG_CAP, trk, '#C9D6EA')
    if tag_w <= word_w * SW0 * 1.12 or TAG_CAP < 12: break
    TAG_CAP -= 0.25

# ---------- tata letak
SM = 2.05 * (min(W, H) / 1080)          # skala simbol: lebar huruf C ~50% lebar wordmark
SW = SW0          # skala wordmark & tagline
gap1, gap2 = 58 * SW / 0.9, 46 * SW / 0.9
stack = mark_h * SM + gap1 + 100 * SW + gap2 + TAG_CAP
top = (H - stack) / 2
mark_cy = top + (vcy - ytop) * SM
word_y = top + mark_h * SM + gap1
tag_y = word_y + 100 * SW + gap2 + TAG_CAP
word_x = W / 2 - word_w * SW / 2
tag_x = W / 2 - tag_w / 2
mcx = W / 2

big = 'x="-3000" y="-3000" width="7000" height="7000"'
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#050B1A}}svg{{display:block}}</style></head><body>
<svg id="s" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <radialGradient id="bg" cx="50%" cy="42%" r="75%"><stop offset="0" stop-color="#0F2654"/><stop offset=".55" stop-color="#081633"/><stop offset="1" stop-color="#030812"/></radialGradient>
  <radialGradient id="pulse"><stop offset="0" stop-color="#4FB6FF" stop-opacity=".55"/><stop offset="1" stop-color="#4FB6FF" stop-opacity="0"/></radialGradient>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3.2"/></filter>
  <filter id="wblur" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur id="wbs" stdDeviation="0"/></filter>
  <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#BFE6FF" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  {''.join(mg.clips)}{''.join(wg.clips)}
  <clipPath id="lo"><rect x="-2000" y="34" width="2100" height="2000"/></clipPath>
  <clipPath id="hi"><rect x="-2000" y="-2000" width="5000" height="2034"/></clipPath>
  <mask id="rev" maskUnits="userSpaceOnUse" {big}><rect {big} fill="#000"/>
    <path id="revp" d="{center_d}" fill="none" stroke="#fff" stroke-width="34" stroke-linecap="round"/></mask>
  <mask id="kL" maskUnits="userSpaceOnUse" {big}><rect {big} fill="#fff"/>
    <g mask="url(#rev)"><path d="{halo_d}" fill="#000" clip-path="url(#lo)"/></g></mask>
  <mask id="kO" maskUnits="userSpaceOnUse" {big}><rect {big} fill="#fff"/>
    <path d="{c_d}" fill="none" stroke="#000" stroke-width="{f(MW + 2 * HALO)}" clip-path="url(#hi)"/></mask>
  <mask id="wm" maskUnits="userSpaceOnUse" {big}>{word_svg('#fff', 'mw')}</mask>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<circle id="ring" cx="{f(mcx)}" cy="{f(mark_cy)}" r="{f(min(W, H) * 0.39)}" fill="none" stroke="#fff" stroke-opacity=".07" stroke-width="1.5"/>
<circle id="pl" cx="{f(mcx)}" cy="{f(mark_cy)}" r="10" fill="url(#pulse)" opacity="0"/>
<g transform="translate({f(mcx)} {f(mark_cy)}) scale({f(SM)}) translate({f(-vcx)} {f(-vcy)})">
  <g mask="url(#kL)"><path id="cp" d="{c_d}" fill="none" stroke="{WHITE}" stroke-width="{f(MW)}" stroke-linecap="butt"/></g>
  <g mask="url(#rev)"><path d="{orbit_d}" fill="{WHITE}" mask="url(#kO)"/></g>
  <g id="gl" opacity="0"><circle r="7" fill="#9FDcFF" filter="url(#glow)"/><circle r="2.6" fill="#fff"/></g>
</g>
<g transform="translate({f(word_x)} {f(word_y)}) scale({f(SW)})">
  <g id="word" filter="url(#wblur)">{word_svg(WHITE, 'L')}</g>
  <g mask="url(#wm)"><rect id="sw" x="-300" y="-20" width="260" height="140" fill="url(#sweep)" opacity="0"/></g>
</g>
<g id="tag" opacity="0"><g transform="translate({f(tag_x)} {f(tag_y)})">{tag_path}</g></g>
</svg>
<script>
const LC = {L_c:.3f}, WW = {word_w:.2f};
const cl = (x)=>Math.max(0,Math.min(1,x));
const seg = (t,a,b)=>cl((t-a)/(b-a));
const io = (x)=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const oc = (x)=>1-Math.pow(1-x,3);
const oq = (x)=>1-Math.pow(1-x,5);
const cp = document.getElementById('cp'), rp = document.getElementById('revp');
const RL = rp.getTotalLength();
cp.setAttribute('stroke-dasharray', LC+' '+LC);
rp.setAttribute('stroke-dasharray', RL+' '+RL);
function render(t){{
  // garis lingkar samar
  const ring = document.getElementById('ring');
  const rg = oc(seg(t,0,1.1)); ring.setAttribute('stroke-opacity', (.07*rg).toFixed(3));
  ring.setAttribute('transform', `rotate(${{-30+30*rg}} ${{ring.getAttribute('cx')}} ${{ring.getAttribute('cy')}})`);
  // 1) huruf C tergambar
  cp.setAttribute('stroke-dashoffset', (LC*(1-io(seg(t,.12,1.0)))).toFixed(2));
  // 2) orbit menyapu masuk, dengan titik cahaya di ujungnya
  const o = oc(seg(t,.55,1.4));
  rp.setAttribute('stroke-dashoffset', (RL*(1-o)).toFixed(2));
  rp.setAttribute('visibility', o>0?'visible':'hidden');
  const head = rp.getPointAtLength(Math.max(.1, RL*o));
  const gl = document.getElementById('gl');
  gl.setAttribute('transform', `translate(${{head.x}} ${{head.y}})`);
  gl.setAttribute('opacity', (seg(t,.55,.7)*(1-seg(t,1.35,1.65))).toFixed(3));
  // 3) denyut cahaya lembut saat orbit tuntas
  const p = seg(t,1.3,2.1), pl = document.getElementById('pl');
  pl.setAttribute('r', (60+340*oc(p)).toFixed(1)); pl.setAttribute('opacity', (p>0?.5*(1-p):0).toFixed(3));
  // 4) wordmark naik per huruf
  for (let k=0;k<6;k++){{
    const e = oq(seg(t,1.15+k*.06,1.8+k*.06)), g = document.getElementById('L'+k);
    g.setAttribute('opacity', e.toFixed(3)); g.setAttribute('transform', `translate(0 ${{(26*(1-e)).toFixed(2)}})`);
  }}
  document.getElementById('wbs').setAttribute('stdDeviation', (5*(1-oq(seg(t,1.15,1.9)))).toFixed(2));
  // 5) tagline
  const tg = oc(seg(t,1.7,2.3)), tag = document.getElementById('tag');
  tag.setAttribute('opacity', tg.toFixed(3));
  tag.setAttribute('transform', `translate(0 ${{(10*(1-tg)).toFixed(2)}})`);
  // 6) kilau tipis melintas di wordmark
  const s = io(seg(t,2.1,2.75)), sw = document.getElementById('sw');
  sw.setAttribute('x', (-300+(WW+340)*s).toFixed(1)); sw.setAttribute('opacity', (s>0&&s<1)?'.85':'0');
}}
render(0);
</script></body></html>'''
open(OUT, 'w').write(html)
print('ok', W, H, 'trk', round(trk,2), 'mark_cy', round(mark_cy), 'word_y', round(word_y), 'tag_y', round(tag_y))
