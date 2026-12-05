"""② 지문 읽기 — 읽기 전 → 장면별 읽기(핵심 단어 · 문법 표시 · 듣기 · 해석) + 이해 확인 → 마무리 활동.

학습 효과를 위한 구성
  · 읽기 전: 주제를 떠올리는 질문과 핵심 단어로 배경지식을 깨워요.
  · 한 장면씩 읽고 바로 확인 문제를 풀어요 (짧게 읽고 바로 확인).
  · 해석은 처음에 숨겨 두고 필요할 때만 열어요 (스스로 읽기를 먼저).
  · 문법 표시를 켜면 ③ 문법에서 배울 표현이 지문 속에서 어떻게 쓰였는지 보여요.
  · 마무리 활동(짝짓기 · 주제 고르기)으로 전체 내용을 정리해요.
"""
import html
import re

import streamlit as st

from core import data, practice, store, ui
from core.config import XP
from core.lesson import GRAMMAR, PASSAGES

ss = st.session_state


def read_ids(stage):
    p = PASSAGES[stage]
    return [f"R:{stage}:{i}" for i in range(len(p["scenes"]))] + [f"R:{stage}:f{j}" for j in range(len(p["final"]))]


def read_done(stage):
    return sum(store.has_event(i, "r_ok") for i in read_ids(stage))


# ───────────────────────── 지문 표시 (핵심 단어 · 문법) ─────────────────────────
def _vocab_re(stage):
    ents = data.STAGE_ENTRIES[stage]
    stems = sorted({data.stem(e["w"]): e for e in ents}.items(), key=lambda kv: -len(kv[0]))
    rx = re.compile(r"\b(" + "|".join(re.escape(s) for s, _ in stems) + r")\w*", re.I)
    return rx, dict(stems)


def _mark_vocab(seg, rx, by_stem):
    def rep(m):
        word = m.group(0)
        e = next((e for s, e in by_stem.items() if word.lower().startswith(s.lower())), None)
        return f"<abbr class='vw' title='{html.escape(e['w'])} · {html.escape(e['k'])}'>{word}</abbr>" if e else word
    return rx.sub(rep, seg)


def highlight(text, stage, vocab=True, grams=None):
    """지문 한 줄 → HTML (핵심 단어 밑줄 + 뜻 말풍선, 목표 문법 노란 형광펜)"""
    rx, by_stem = _vocab_re(stage)
    esc = html.escape(text, quote=False)
    vmark = (lambda s: _mark_vocab(s, rx, by_stem)) if vocab else (lambda s: s)
    if not grams:
        return vmark(esc)
    pats = sorted({html.escape(g, quote=False) for g in grams}, key=len, reverse=True)
    grx = re.compile("|".join(re.escape(g) for g in pats))
    out, pos = [], 0
    for m in grx.finditer(esc):
        out.append(vmark(esc[pos:m.start()]))
        out.append(f"<span class='gm'>{vmark(m.group(0))}</span>")
        pos = m.end()
    out.append(vmark(esc[pos:]))
    return "".join(out)


def grammar_phrases(stage):
    return [h for u in GRAMMAR[stage] for h in u["hl"]]


# ───────────────────────── 화면 ─────────────────────────
def reading_page(stage):
    p = PASSAGES[stage]
    scenes = p["scenes"]
    ids = read_ids(stage)
    done = read_done(stage)
    st.markdown(f"<div class='setcard'><div class='t pxt'>READING</div><div class='hero-k' style='font-size:1.3rem'>"
                f"{html.escape(p['title'])}</div><div class='s'>{html.escape(p['intro'])}</div>"
                f"{ui.px_bar(done / len(ids) * 100, f'이해 확인 {done} / {len(ids)}')}</div>", unsafe_allow_html=True)

    labels = [f"Scene {i + 1}" for i in range(len(scenes))] + ["마무리"]
    marks_ = ["✓ " if store.has_event(f"R:{stage}:{i}", "r_ok") else "" for i in range(len(scenes))]
    marks_.append("✓ " if all(store.has_event(f"R:{stage}:f{j}", "r_ok") for j in range(len(p["final"]))) else "")
    cur = ui.sticky_radio("장면", list(range(len(labels))), f"rd:{stage}:scene", horizontal=True,
                          label_visibility="collapsed", format_func=lambda i: marks_[i] + labels[i])
    c1, c2, c3 = st.columns(3)
    show_v = c1.toggle("핵심 단어 표시", value=True, key=f"rd:{stage}:v")
    show_g = c2.toggle("문법 표시", value=False, key=f"rd:{stage}:g",
                       help="③ 문법에서 배울 표현을 노란색으로 보여 줘요.")
    show_k = c3.toggle("해석 함께 보기", value=False, key=f"rd:{stage}:k",
                       help="먼저 스스로 읽어 보고, 어려울 때 켜세요.")
    grams = grammar_phrases(stage) if show_g else None
    if show_v or show_g:
        st.caption(("밑줄 = 핵심 단어 (마우스를 올리면 뜻)" if show_v else "") + (" · " if show_v and show_g else "")
                   + ("노란색 = 목표 문법" if show_g else ""))

    if cur < len(scenes):
        sc = scenes[cur]
        if cur == 0:
            ui.banner(f"<b>읽기 전에</b> · {html.escape(p['before'])}", "info", "idle")
        st.markdown(f"#### {html.escape(sc['title'])}")
        ui.speak_bar([("장면 듣기", " ".join(sc["en"]))])
        body = []
        for en, ko in zip(sc["en"], sc["ko"]):
            body.append(f"<p class='rl'>{highlight(en, stage, show_v, grams)}</p>"
                        + (f"<p class='rk'>{html.escape(ko)}</p>" if show_k else ""))
        st.markdown(f"<div class='reading'>{''.join(body)}</div>", unsafe_allow_html=True)
        if not show_k:
            with st.expander("한국어 해석 보기"):
                for ko in sc["ko"]:
                    st.write(ko)
        text = " ".join(sc["en"]).lower()
        here = [e for e in data.STAGE_ENTRIES[stage] if re.search(rf"\b{re.escape(data.stem(e['w']).lower())}", text)]
        if here:
            st.markdown("<div class='chips'>" + "".join(
                f"<span class='chip'>{html.escape(e['w'])}<small>{html.escape(e['k'])}</small></span>" for e in here)
                + "</div>", unsafe_allow_html=True)
        st.markdown("##### 이해 확인")
        q = sc["q"]
        iid = f"R:{stage}:{cur}"
        with st.container(border=True):
            if practice.done_before(iid, "r") and not practice.state(iid)["tries"]:
                st.caption("✓ 이미 맞힌 문제예요. 다시 풀어 봐도 좋아요.")
            practice.mc(iid, "r", q["q"], q["opts"], q["a"], q["why"], "지문을 다시 읽고 근거가 되는 문장을 찾아보세요.",
                        q["evidence"], (XP["read"], XP["read_retry"]))
        if practice.state(iid)["ok"] or practice.done_before(iid, "r"):
            nxt = "마무리 활동 ▶" if cur == len(scenes) - 1 else "다음 장면 ▶"
            if st.button(nxt, key=f"rd:{stage}:next{cur}", type="primary", **ui.BTN):
                ui.set_sticky(f"rd:{stage}:scene", cur + 1)
                st.rerun()
    else:
        final_activity(stage, p)
    _clear_bonus(stage, ids)


def final_activity(stage, p):
    st.markdown("#### 마무리 활동")
    for j, f in enumerate(p["final"]):
        iid = f"R:{stage}:f{j}"
        with st.container(border=True):
            if practice.done_before(iid, "r") and not practice.state(iid)["tries"]:
                st.caption("✓ 이미 맞힌 문제예요.")
            if f["type"] == "match":
                _match(iid, f)
            else:
                practice.mc(iid, "r", f["q"], f["opts"], f["a"], f["why"], "이야기의 마지막 부분을 다시 읽어 보세요.",
                            None, (XP["read"], XP["read_retry"]))
    with st.expander("전체 지문 다시 읽기"):
        for sc in p["scenes"]:
            st.markdown(f"**{html.escape(sc['title'])}**")
            st.markdown("<div class='reading'>" + "".join(f"<p class='rl'>{highlight(en, stage)}</p>" for en in sc["en"])
                        + "</div>", unsafe_allow_html=True)


def _match(iid, f):
    st.markdown(f["q"])
    s = practice.state(iid)
    picks = []
    for k, row in enumerate(f["rows"]):
        a, b = st.columns([2, 3])
        a.markdown(f"**{html.escape(row)}**")
        picks.append(b.selectbox(row, ["선택하세요", *practice.shuffled(iid, f["opts"])], key=f"{iid}:m{k}",
                                 label_visibility="collapsed", disabled=s["ok"]))
    ready = all(x != "선택하세요" for x in picks)
    if not s["ok"] and st.button("확인", key=f"{iid}:go", disabled=not ready, **ui.BTN):
        practice.submit(iid, "r", picks == list(f["answer"]), XP["read"], XP["read_retry"])
        st.rerun()
    if s["last"] is not None and not s["ok"]:
        wrong = [f["rows"][k] for k, (x, y) in enumerate(zip(picks, f["answer"])) if x != y]
        if wrong:
            st.caption("다시 볼 나라: " + ", ".join(wrong))
    practice.feedback(iid, f["why"], "틀린 나라의 장면을 다시 읽어 보세요.", " / ".join(
        f"{r} → {a}" for r, a in zip(f["rows"], f["answer"])))


def _clear_bonus(stage, ids):
    if all(store.has_event(i, "r_ok") for i in ids) and not store.has_event(f"R:{stage}", "r_clear"):
        store.log_event(f"R:{stage}", "r_clear", XP["unit_clear"])
        store.flash(f"지문 학습 완료!  +{XP['unit_clear']} XP")
        ss.balloons = True
