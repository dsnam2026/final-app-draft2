"""화면 공통 요소: 픽셀 스타일 · 마스코트 · HUD · 발음 · 뒤집는 카드 · 예문 상자 · 유의어 패널 · 사이드바."""
import html
import inspect
import json
import re

import streamlit as st

from core import auth, data, store
from core.config import APP_NAME, VIDEO_URL, XP_PER_LEVEL

ss = st.session_state

DEFAULTS = dict(accent="US", rate=1.0, font="gothic", show_lex=True, lex_open=False, show_ex=True,
                flash=[], mail_seen=[], cal_off=0)


def init_state():
    for k, v in DEFAULTS.items():
        if k not in ss:
            ss[k] = type(v)(v) if isinstance(v, (list, set)) else v


def _kw(fn):
    """Streamlit 버전에 따라 use_container_width / width='stretch' 중 맞는 쪽을 고름"""
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return {}
    if "width" in params:
        return {"width": "stretch"}
    return {"use_container_width": True} if "use_container_width" in params else {}


BTN, FSB, DLB, DF = _kw(st.button), _kw(st.form_submit_button), _kw(st.download_button), _kw(st.dataframe)


def embed(src, height):
    """HTML+JS 위젯 (발음 버튼, 뒤집는 카드). 최신 Streamlit에서는 st.iframe으로 대신 보여 줌."""
    try:
        import streamlit.components.v1 as components
        components.html(src, height=height)
    except Exception:
        st.iframe(src, height=height)


# ───────────────────────── 픽셀 마스코트 / 위젯 ─────────────────────────
SPRITE = [
    ".......GG.......",
    ".....KKKKKK.....",
    "...KKCCCCCCKK...",
    "..KCCCCCCCCCCK..",
    ".KCCCCCCCCCCCCK.",
    ".KCCKKCCCCKKCCK.",
    ".KCCKWCCCCKWCCK.",
    ".KCCCCCCCCCCCCK.",
    ".KCCPPCCCCPPCCK.",
    ".KCCCCKKKKCCCCK.",
    ".KCCCCCCCCCCCCK.",
    "..KDDDDDDDDDDK..",
    "...KKKKKKKKKK...",
    "................",
]
SPRITE_PAL = dict(K="#2b2b2b", C="#c9c9c9", D="#9a9a9a", W="#ffffff", P="#c62828", G="#c62828")
MOODS = {
    "cheer": {5: ".KCCCKCCCCKCCCK.", 6: ".KCCKCKCCKCKCCK."},
    "sad": {9: ".KCCCCCKKCCCCCK.", 10: ".KCCCCKCCKCCCCK."},
}

# 글꼴 (설정에서 바꿀 수 있어요): 이름, CSS font-family, Google Fonts 이름(없으면 None)
FONTS = {
    "gothic": ("고딕 (기본)", "'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo','Segoe UI',sans-serif",
               "Noto+Sans+KR:wght@400;500;700"),
    "nanum": ("나눔고딕", "'Nanum Gothic','Malgun Gothic','Apple SD Gothic Neo',sans-serif", "Nanum+Gothic:wght@400;700"),
    "system": ("시스템 기본", "system-ui,'Malgun Gothic','Apple SD Gothic Neo','Segoe UI',sans-serif", None),
    "serif": ("명조", "'Noto Serif KR','Batang','AppleMyungjo',serif", "Noto+Serif+KR:wght@400;700"),
}


def font_css():
    name, stack, gf = FONTS.get(ss.get("font"), FONTS["gothic"])
    return stack, (f"@import url('https://fonts.googleapis.com/css2?family={gf}&display=swap');" if gf else "")


def sprite_html(mood="idle", px=4):
    rows = list(SPRITE)
    for i, r in MOODS.get(mood, {}).items():
        rows[i] = r
    shadows = ",".join(f"{x * px}px {y * px}px 0 {SPRITE_PAL[ch]}"
                       for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != ".")
    size = len(SPRITE[0]) * px
    return (f"<span class='spr' style='width:{size}px;height:{len(rows) * px}px'>"
            f"<i style='width:{px}px;height:{px}px;box-shadow:{shadows}'></i></span>")


def px_bar(pct, label="", color="var(--acc)"):
    pct = max(0, min(100, pct))
    return (f"<div class='pxbar'><div class='fill' style='width:{pct:.0f}%;background-color:{color}'></div>"
            f"<span>{html.escape(label)}</span></div>")


def banner(text_html, kind="ok", mood="cheer"):
    st.markdown(f"<div class='msg {kind}'>{sprite_html(mood, 3)}<div>{text_html}</div></div>",
                unsafe_allow_html=True)


def hero(tag, big, sub="", mood="cheer"):
    """화면 맨 위 큰 제목 상자 (마스코트 + 작은 영문 제목 + 큰 글씨 + 설명)"""
    st.markdown(f"<div class='hero'>{sprite_html(mood, 6)}<div><div class='hero-t pxt'>{html.escape(tag)}</div>"
                f"<div class='hero-k'>{html.escape(big)}</div><div class='hero-p'>{sub}</div></div></div>",
                unsafe_allow_html=True)


_CSS = """<style>
@@IMPORT@@
:root{color-scheme:light;--ink:#262626;--bg:#f3f3f3;--face:#ececec;--line:#d6d6d6;--mid:#8c8c8c;--sub:#666;
--acc:#c62828;--accD:#a31f1f;--accL:#fdecec;--f:@@FONT@@}
.stApp{background:var(--bg)}
html,body,.stApp,.stApp *:not([data-testid='stIconMaterial']){font-family:var(--f) !important}
.stApp,.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp p,.stApp li,.stApp label,.stApp summary,.stApp span{color:var(--ink)}
.stApp [data-testid="stCaptionContainer"],.stApp small{color:var(--sub)}
#MainMenu,footer,.stDeployButton{visibility:hidden}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:820px;padding-top:1.6rem;padding-bottom:5rem}
section[data-testid="stSidebar"]{background:#fafafa;border-right:1px solid var(--line)}
.pxt{letter-spacing:.06em;text-transform:uppercase}
/* 버튼: 흰 바탕 + 가는 회색 테두리, 주요 버튼만 빨강 */
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{background:#fff;color:var(--ink);border:1px solid var(--line);
 border-radius:6px;font-weight:500;min-height:2.6rem;box-shadow:none;transition:background .12s,border-color .12s}
.stButton>button p,.stFormSubmitButton>button p,.stDownloadButton>button p{color:inherit}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover{background:#f6f6f6;color:var(--ink);border-color:var(--mid)}
.stButton>button:active,.stFormSubmitButton>button:active{background:var(--face)}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primaryFormSubmit"],
.stButton>button[data-testid="stBaseButton-primary"],.stFormSubmitButton>button[data-testid="stBaseButton-primaryFormSubmit"]{background:var(--acc);color:#fff;border-color:var(--acc)}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{background:var(--accD);border-color:var(--accD);color:#fff}
.stButton>button:disabled{opacity:.45}
/* 라디오 → 알약 탭, 선택하면 빨간 테두리 */
div[role="radiogroup"]{gap:.4rem;flex-wrap:wrap}
div[role="radiogroup"]>label{background:#fff;border:1px solid var(--line);border-radius:999px;padding:.15rem .85rem;margin:1px;cursor:pointer}
div[role="radiogroup"]>label>div:nth-of-type(1){display:none}
div[role="radiogroup"]>label:hover{background:#f6f6f6}
div[role="radiogroup"]>label:has(input:checked){background:var(--accL);border-color:var(--acc)}
div[role="radiogroup"]>label:has(input:checked) *{color:var(--accD) !important;font-weight:700}
/* 입력 · 알림 · 표 · 확장 */
div[data-baseweb="input"],div[data-baseweb="select"]>div,div[data-baseweb="textarea"]{background:#fff !important;border:1px solid var(--line) !important;border-radius:6px !important}
.stApp input,.stApp textarea{color:var(--ink) !important;background:transparent !important}
[data-testid="stAlert"]{border:1px solid var(--line);border-radius:6px}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:6px;background:#fff}
[data-testid="stExpander"] details{background:#fff;border:1px solid var(--line) !important;border-radius:6px}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:6px;padding:.5rem .8rem}
.stTabs [data-baseweb="tab-list"]{gap:.3rem;border:0}
.stTabs button[data-baseweb="tab"]{background:#fff;border:1px solid var(--line);border-radius:6px;padding:.1rem .9rem;margin:1px}
.stTabs button[data-baseweb="tab"][aria-selected="true"]{background:var(--accL);border-color:var(--acc)}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
/* 마스코트 · 패널 */
.spr{position:relative;display:inline-block;flex:none;vertical-align:middle}
.spr i{display:block;position:absolute;left:0;top:0}
.hud,.hero{display:flex;gap:16px;align-items:center;flex-wrap:wrap;background:#fff;border:1px solid var(--line);
 border-radius:8px;padding:14px 18px;margin:0 0 1rem 0}
.hud-m{flex:1;min-width:200px}
.hud .ttl,.hero-t{display:block;color:var(--acc) !important;font-size:.62rem;font-weight:700;margin-bottom:4px}
.hud .nm{font-size:1.1rem;font-weight:700;margin:0 0 .45rem}
.hud .lv{background:var(--acc);color:#fff !important;padding:1px 8px;font-size:.62rem;margin-left:8px;vertical-align:middle;border-radius:3px}
.hud-r{text-align:right;font-size:.88rem;line-height:1.7;color:var(--sub)}
.hero-k{font-size:2rem;font-weight:700;margin:.1rem 0}
.hero-p{font-size:.92rem;color:var(--sub)}
.pxbar{position:relative;height:18px;background:var(--face);border:1px solid var(--line);border-radius:3px;margin:.35rem 0;overflow:hidden}
.pxbar .fill{height:100%}
.pxbar span{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:rgba(255,255,255,.92);border-radius:3px;color:var(--ink) !important;padding:0 8px;font-size:.66rem;font-weight:700;white-space:nowrap;line-height:1.5;max-width:96%;overflow:hidden;text-overflow:ellipsis}
/* 카드 · 세트 · 칩 */
.qcard{background:#fff;border:1px solid var(--line);border-radius:8px;padding:2rem 1rem 1.6rem;text-align:center;margin:.6rem 0 1rem}
.bigw{font-size:2.8rem;font-weight:700;line-height:1.2}
.bigk{font-size:2rem;font-weight:700;line-height:1.35}
.tag{display:inline-block;background:var(--face);border-radius:3px;padding:0 .6rem;font-size:.82rem;font-weight:500;margin:.6rem .2rem 0}
.tag.lv{background:var(--accL);color:var(--accD)}
.center{text-align:center}
.setcard{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.9rem 1.1rem;margin:.8rem 0 .6rem}
.setcard .t{font-size:.7rem;color:var(--acc);font-weight:700}
.setcard .s{color:var(--sub);font-size:.85rem;margin:.4rem 0 .6rem}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:1px solid var(--line);border-radius:4px;background:#fff;padding:2px 8px;font-size:.85rem}
.chip.k{background:var(--face);border-color:var(--face)}.chip.m{background:var(--accL);border-color:#f0b9b9}
.chip small{display:block;font-size:.66rem;color:var(--sub);line-height:1.1}
.legend{font-size:.72rem;color:var(--sub);margin-top:.6rem}
.msg{display:flex;gap:12px;align-items:center;border:1px solid var(--line);border-radius:6px;padding:.6rem .9rem;margin:.5rem 0 .8rem}
.msg.ok{background:var(--face)}.msg.bad{background:var(--accL);border-color:#f0b9b9}.msg.info{background:#fff}
.wd{background:#fff;border:1px solid var(--line);border-radius:8px;padding:1rem 1.2rem;margin:.8rem 0 .6rem}
.wd-h{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.wd-w{font-size:2rem;font-weight:700}
.wd-k{font-size:1.4rem;font-weight:700;margin:.3rem 0}
.wd-v{font-size:.85rem;color:var(--sub)}
/* 예문 상자: 영어 문장을 크게, 번역은 그 아래에 */
.exbox{background:#fff;border:1px solid var(--line);border-left:4px solid var(--acc);border-radius:4px;padding:.75rem 1rem;margin:.6rem 0}
.exbox .en{font-size:1.12rem;font-weight:500;line-height:1.6}
.exbox mark{background:var(--accL);color:var(--accD);font-weight:700;padding:0 3px;border-radius:2px}
.exbox .ko{margin-top:.35rem;color:#555;font-size:.97rem;line-height:1.55}
.exbox .src{margin-top:.4rem;font-size:.7rem;color:#9a9a9a}
/* 출석 달력 · 배지 */
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin:.6rem 0}
.cal .h{text-align:center;font-size:.75rem;font-weight:700;color:var(--sub)}
.cal .d{aspect-ratio:1;border:1px solid var(--line);border-radius:4px;background:#fff;font-size:.75rem;padding:2px 5px;position:relative}
.cal .d.x{opacity:.3;background:transparent;border-color:transparent}.cal .d.f{background:var(--face);color:#999}
.cal .d.a{background:var(--acc);border-color:var(--acc);color:#fff}
.cal .d.a::after{content:'✓';position:absolute;right:5px;bottom:1px;font-size:1rem;line-height:1.3;color:#fff}
.cal .d.t{outline:2px solid var(--ink);outline-offset:1px}
.cal-t{text-align:center;font-size:.95rem;font-weight:700;padding-top:.7rem}
.badges{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin:.6rem 0}
.bd{border:1px solid var(--line);border-radius:6px;background:#fff;padding:.6rem;text-align:center;font-size:.8rem}
.bd .i{font-size:1.4rem;font-weight:700;color:var(--acc)}.bd.off{filter:grayscale(1);opacity:.4}
.mailbody{white-space:pre-wrap;line-height:1.7}
.mailbody .big{font-size:1.15rem;font-weight:700;margin:.2rem 0 .3rem}
@media(max-width:640px){.block-container{padding:1rem .7rem 5rem}.bigw{font-size:2.1rem}.hero-k{font-size:1.6rem}.hud-r{text-align:left}}
/* 선생님 화면 · 학급 */
.code{font-family:ui-monospace,Menlo,Consolas,monospace !important;font-size:1.6rem;font-weight:700;letter-spacing:.25em;color:var(--acc) !important}
.cls{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.9rem 1.1rem;margin:.6rem 0}
.cls .t{font-size:1.1rem;font-weight:700}.cls .s{color:var(--sub);font-size:.85rem}
.rank{display:flex;gap:10px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:6px;padding:.45rem .8rem;margin:.3rem 0}
.rank.me{border-color:var(--acc);background:var(--accL)}
.rank .no{width:2.2rem;font-weight:700;color:var(--acc) !important;text-align:center}
.rank .nm{flex:1;font-weight:500}.rank .xp{font-weight:700}
/* 지문 · 문법 */
.reading{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.6rem 1.1rem;margin:.4rem 0 .8rem}
.reading .rl{font-size:1.08rem;line-height:1.85;margin:.45rem 0}
.reading .rk{font-size:.92rem;color:#666;margin:-.3rem 0 .7rem;padding-left:.6rem;border-left:3px solid var(--line)}
.reading .tag{margin:0 .3rem 0 0;font-size:.7rem}
abbr.vw{text-decoration:none;border-bottom:2px solid var(--acc);font-weight:700;cursor:help}
.gm{background:#fff3b0;border-radius:3px;padding:0 2px}
</style>"""



def apply_style():
    stack, imp = font_css()
    st.markdown(_CSS.replace("@@IMPORT@@", imp).replace("@@FONT@@", stack), unsafe_allow_html=True)


# ───────────────────────── 음성 ─────────────────────────
def _tts_js():
    lang = "en-GB" if ss.accent == "GB" else "en-US"
    return ("const L=%s,R=%s;function say(t){try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);"
            "u.lang=L;u.rate=R;const v=speechSynthesis.getVoices().find(v=>v.lang.replace('_','-')===L);"
            "if(v)u.voice=v;speechSynthesis.speak(u)}catch(e){}}" % (json.dumps(lang), float(ss.rate)))


def speak_bar(items, height=48):
    payload = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    page = ("<style>body{margin:0;text-align:left;font-family:@@FONT@@}"
            "button{font-family:inherit;font-size:14px;font-weight:500;padding:6px 16px;margin:4px 6px 4px 0;color:#262626;"
            "border:1px solid #d6d6d6;border-radius:6px;background:#fff;cursor:pointer}"
            "button:hover{background:#f6f6f6;border-color:#8c8c8c}</style><div id=b></div>"
            "<script>@@TTS@@const I=@@DATA@@;I.forEach(([l,t])=>{const b=document.createElement('button');"
            "b.textContent=l;b.onclick=()=>say(t);document.getElementById('b').appendChild(b)});</script>")
    embed(page.replace("@@FONT@@", font_css()[0]).replace("@@TTS@@", _tts_js()).replace("@@DATA@@", payload),
          height=height)


_CARD = """<style>
html,body{margin:0;background:transparent;font-family:@@FONT@@;color:#262626}
.scene{perspective:1200px;height:@@H@@px;cursor:pointer;-webkit-tap-highlight-color:transparent;padding:2px}
.card{position:relative;width:100%;height:100%;transition:transform .4s;transform-style:preserve-3d}
.card.f{transform:rotateY(180deg)}
.face{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden;border:1px solid #d6d6d6;border-radius:10px;
display:flex;overflow:auto;box-sizing:border-box;padding:38px 18px 18px;text-align:center;background:#fff}
.back{transform:rotateY(180deg);background:#fff}
.lab{position:absolute;top:12px;left:16px;color:#c62828;font-size:11px;font-weight:700;letter-spacing:.1em}
.in{margin:auto;width:100%}
.w{font-size:52px;font-weight:700;line-height:1.15;word-break:break-word}
.w2{font-size:17px;color:#666;font-weight:700}
.pos{display:inline-block;background:#ececec;border-radius:3px;padding:1px 10px;font-size:13px;margin:8px 0}
.k{font-size:30px;font-weight:700;margin:2px 0 8px;word-break:keep-all}
.var{font-size:13px;color:#666;margin-bottom:8px}
.ex{text-align:left;margin:8px auto;max-width:560px;background:#fff;border:1px solid #d6d6d6;border-left:4px solid #c62828;border-radius:4px;padding:9px 12px}
.ex .en{font-size:17px;font-weight:500;line-height:1.55}
.ex .en mark{background:#fdecec;color:#a31f1f;font-weight:700;padding:0 2px;border-radius:2px}
.ex .ko{margin-top:5px;font-size:14.5px;color:#555;line-height:1.5}
.none{font-size:13px;color:#999}
.tip{font-size:12px;color:#8c8c8c;margin-top:16px}
button{font-family:inherit;font-size:13px;border:1px solid #d6d6d6;border-radius:6px;background:#fff;color:#262626;cursor:pointer;padding:3px 12px;margin-left:8px}
button:hover{background:#f6f6f6;border-color:#8c8c8c}
</style>
<div class=scene id=s><div class=card id=c>
<div class="face front"><span class=lab>WORD</span><div class=in><div class=w id=fw></div><div style="margin-top:12px"><button id=fs>듣기</button></div>
<div class=tip>카드를 누르면 뒤집혀요</div></div></div>
<div class="face back"><span class=lab>MEANING</span><div class=in><div class=w2><span id=bw></span><button id=bs>듣기</button></div>
<div class=pos id=pos></div><div class=k id=k></div><div class=var id=var></div><div id=ex></div></div></div>
</div></div>
<script>
const D=@@DATA@@;const $=id=>document.getElementById(id);@@TTS@@
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
$('fw').textContent=D.w;$('bw').textContent=D.w;$('pos').textContent=D.pos;$('k').textContent=D.k;
if(D.var)$('var').textContent='관련 형태: '+D.var;
D.ex.forEach(([en,ko])=>{const p=document.createElement('div');p.className='ex';
let h=esc(en);if(D.hl){h=h.replace(new RegExp('\\\\b'+D.hl+'\\\\w*','i'),m=>'<mark>'+m+'</mark>')}
p.innerHTML='<div class=en>'+h+'</div>'+(ko?'<div class=ko>'+esc(ko)+'</div>':(D.noko?'':'<div class=ko style="color:#aaa">한국어 번역이 아직 없어요.</div>'));
const b=document.createElement('button');b.textContent='듣기';b.style.margin='6px 0 0';b.onclick=e=>{e.stopPropagation();say(en)};p.appendChild(b);$('ex').appendChild(p)});
if(!D.ex.length){const p=document.createElement('div');p.className='none';p.textContent='예문 없음';$('ex').appendChild(p)}
$('fs').onclick=e=>{e.stopPropagation();say(D.w)};$('bs').onclick=e=>{e.stopPropagation();say(D.w)};
$('s').onclick=()=>$('c').classList.toggle('f');
</script>"""


def show_card(e):
    exs = [[s, data.ko_for(e, s)] for s in data.examples_for(e)] if ss.show_ex else []
    payload = json.dumps(dict(w=e["w"], k=e["k"], var=e.get("var") or "", pos=data.pos_label(e), ex=exs,
                              hl=re.escape(data.stem(e["w"])), noko=not e.get("ko")),
                         ensure_ascii=False).replace("</", "<\\/")
    page = (_CARD.replace("@@DATA@@", payload).replace("@@TTS@@", _tts_js()).replace("@@FONT@@", font_css()[0])
            .replace("@@H@@", "400" if exs else "330"))
    embed(page, height=430 if exs else 360)


def show_examples(e, limit=1):
    """예문을 눈에 띄는 상자로: 영어 문장(단어 강조) + 바로 아래 한국어 해석"""
    if not ss.show_ex:
        return
    w = e["w"]
    stem = data.stem(w)
    for s in data.examples_for(e)[:limit]:
        en = html.escape(s)
        en = re.sub(rf"\b({re.escape(html.escape(stem))}\w*)", r"<mark>\1</mark>", en, count=1, flags=re.I)
        ko = data.ko_for(e, s)
        ko_html = f"<div class='ko'>{html.escape(ko)}</div>" if ko else ""
        st.markdown(f"<div class='exbox'><div class='en'>{en}</div>{ko_html}"
                    f"<div class='src'>{html.escape(data.example_source(e))}</div></div>", unsafe_allow_html=True)


# ───────────────────────── 유의어 · 반의어 · 관련 어휘 ─────────────────────────
def show_lexical(e, expanded=None):
    if not ss.show_lex:
        return
    if not (e.get("syn") or e.get("ant") or e.get("var")):
        return
    with st.expander("유의어 · 반의어 · 관련 어휘", expanded=ss.lex_open if expanded is None else expanded):
        t1, t2, t3 = st.tabs(["유의어", "반의어", "관련 어휘"])
        with t1:
            st.write(e["syn"] if e.get("syn") else "정리된 유의어가 없어요.")
        with t2:
            st.write(e["ant"] if e.get("ant") else "정리된 반의어가 없어요.")
        with t3:
            st.write(e["var"] if e.get("var") else "정리된 관련 형태가 없어요.")
        st.caption("유의어·반의어는 이 단원의 뜻에 맞춰 정리했어요. 문맥에 따라 바꿔 쓸 수 없는 경우도 있어요.")


# ───────────────────────── HUD / 사이드바 / 공통 ─────────────────────────
def render_hud():
    xp = store.total_xp()
    lv, cur = store.level_of(xp), xp % XP_PER_LEVEL
    days = store.att_days()
    stamped = store.today().isoformat() in days
    st.markdown(
        f"<div class='hud'>{sprite_html('cheer' if stamped else 'idle', 4)}"
        f"<div class='hud-m'><div class='ttl pxt'>BAEWO-VOCA</div>"
        f"<div class='nm'>{html.escape(store.display_name())}<span class='lv pxt'>LV {lv}</span></div>"
        f"{px_bar(cur / XP_PER_LEVEL * 100, f'XP {cur} / {XP_PER_LEVEL}')}</div>"
        f"<div class='hud-r'>{store.streak(days)}일 연속<br>{'■ 오늘 출석 완료' if stamped else '□ 오늘 출석 전'}</div></div>",
        unsafe_allow_html=True)


def video_button():
    if VIDEO_URL:
        st.link_button("▶ 사이트 소개 영상 보기", VIDEO_URL, **BTN)


def sidebar(u):
    """사이드바: 사용자 · 로그아웃 · 영상 링크"""
    with st.sidebar:
        role = " · 선생님" if u["role"] == "teacher" else ""
        uname = "" if u.get("guest") else f" <small>({html.escape(u['username'])})</small>"
        st.markdown(f"<div style='display:flex;gap:10px;align-items:center'>{sprite_html('idle', 3)}"
                    f"<b>{html.escape(store.display_name())}</b>{uname}{role}</div>", unsafe_allow_html=True)
        if st.button("로그아웃", **BTN):
            auth.logout()
            st.rerun()
        if u.get("guest"):
            st.caption("게스트 모드: 새로고침하면 기록이 사라져요.")
        video_button()


def show_flash():
    msgs, ss.flash = ss.get("flash", []), []
    for m in msgs:
        st.toast(m)
    if ss.pop("balloons", False):
        st.balloons()


def guard(role=None, allow_guest=True):
    u = auth.current_user()
    if not u:
        st.stop()
    if role and u.get("role") != role:
        st.error("선생님만 볼 수 있는 화면이에요.")
        st.stop()
    if not allow_guest and u.get("guest"):
        st.info("계정이 있어야 쓸 수 있어요. 로그아웃한 뒤 '새로 가입'에서 학급 코드로 가입해 주세요.")
        st.stop()
    return u


# ───────────────────────── 다른 페이지에 다녀와도 값이 유지되는 위젯 ─────────────────────────
def set_sticky(state_key, value):
    ss[state_key] = value
    ss.pop("_w_" + state_key, None)


def _sticky(widget, label, options, state_key, **kw):
    options = list(options)
    if not options:
        return None
    wkey = "_w_" + state_key
    cur = ss.get(state_key)
    if cur not in options:
        cur = options[0]
        ss.pop(wkey, None)
    if wkey in ss and ss[wkey] not in options:
        del ss[wkey]
    val = widget(label, options, index=options.index(cur), key=wkey, **kw)
    ss[state_key] = val
    return val


def sticky_radio(label, options, state_key, **kw):
    return _sticky(st.radio, label, options, state_key, **kw)


def sticky_select(label, options, state_key, **kw):
    return _sticky(st.selectbox, label, options, state_key, **kw)
