"""단계별 학습 페이지 (초등 / 중학교 / 고등학교) — ① 단어 → ② 지문 읽기 → ③ 문법 순서로 공부해요."""
import html

import streamlit as st

from core import data, grammar, reading, store, study, ui
from core.config import STAGES
from core.lesson import PASSAGES

ss = st.session_state
STEPS = {"words": "① 단어", "reading": "② 지문 읽기", "grammar": "③ 문법"}


def stage_page(key):
    ui.guard()
    info = STAGES[key]
    ents = data.STAGE_ENTRIES[key]
    known = store.marks("known")
    w_done = sum(e["w"] in known for e in ents)
    r_ids = reading.read_ids(key)
    r_done = reading.read_done(key)
    g_ids = grammar.gram_ids(key)
    g_done = grammar.gram_done(key)

    st.markdown(f"#### {info['name']} · Lesson 3 <small style='color:var(--sub)'>{html.escape(PASSAGES[key]['title'])}"
                f" · 문법: {html.escape(info['grammar'])}</small>", unsafe_allow_html=True)
    c = st.columns(3)
    c[0].markdown(ui.px_bar(w_done / len(ents) * 100, f"① 단어 {w_done}/{len(ents)}"), unsafe_allow_html=True)
    c[1].markdown(ui.px_bar(r_done / len(r_ids) * 100, f"② 지문 {r_done}/{len(r_ids)}"), unsafe_allow_html=True)
    c[2].markdown(ui.px_bar(g_done / len(g_ids) * 100, f"③ 문법 {g_done}/{len(g_ids)}"), unsafe_allow_html=True)

    # 다음에 할 일을 알려 줘요 (단어 → 지문 → 문법)
    if w_done < len(ents) * 0.6:
        tip, nxt = "먼저 ① 단어에서 카드로 핵심 단어를 익히고 퀴즈로 확인해요. 단어를 알면 지문이 훨씬 쉬워져요.", "words"
    elif r_done < len(r_ids):
        tip, nxt = "단어가 준비됐어요! ② 지문 읽기에서 장면마다 읽고 이해 확인 문제를 풀어요.", "reading"
    elif g_done < len(g_ids):
        tip, nxt = "지문을 다 읽었어요! ③ 문법에서 지문 속 표현의 규칙을 익혀요.", "grammar"
    else:
        tip, nxt = "이 단계를 모두 마쳤어요! ★ 내 단어에서 틀린 단어를 복습하거나 다른 단계에 도전해 보세요.", None
    if f"stg:{key}:step" not in ss and nxt:
        ss[f"stg:{key}:step"] = nxt
    ui.banner(html.escape(tip), "ok" if nxt is None else "info", "cheer" if nxt is None else "idle")

    step = ui.sticky_radio("학습 단계", list(STEPS), f"stg:{key}:step", horizontal=True, label_visibility="collapsed",
                           format_func=STEPS.get)
    st.divider()
    if step == "words":
        star, miss = store.marks("star"), store.marks("missed")
        sources = {f"{info['name']} 핵심 단어": ents,
                   "★ 저장한 단어": [e for e in ents if e["w"] in star],
                   "✕ 틀린 단어": [e for e in ents if e["w"] in miss]}
        study.study_area(f"st_{key}", sources)
    elif step == "reading":
        reading.reading_page(key)
    else:
        grammar.grammar_page(key)
