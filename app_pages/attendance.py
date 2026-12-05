"""출석 — 달력 · 연속 출석 · 업적 배지"""
import calendar
import html

import streamlit as st

from core import store, ui
from core.config import XP
from core.ui import BTN

ss = st.session_state
ui.guard()
frag = getattr(st, "fragment", lambda f: f)  # Streamlit 1.37+ : 달력만 부분 새로고침


def cal_move(d):
    ss.cal_off = min(0, ss.cal_off + d)


@frag
def calendar_widget():
    days = store.att_days()
    base = store.today().replace(day=1)
    m = base.month - 1 + ss.cal_off
    y, mo = base.year + m // 12, m % 12 + 1
    c1, c2, c3 = st.columns([1, 3, 1])
    c1.button("◀", key="cal_prev", on_click=cal_move, args=(-1,), **BTN)
    c2.markdown(f"<div class='cal-t pxt'>{y}.{mo:02d}</div>", unsafe_allow_html=True)
    c3.button("▶", key="cal_next", on_click=cal_move, args=(1,), disabled=ss.cal_off >= 0, **BTN)
    t = store.today()
    cells = [f"<div class='h'>{h}</div>" for h in "일월화수목금토"]
    month_att = 0
    for d in calendar.Calendar(firstweekday=6).itermonthdates(y, mo):
        cls = "d"
        if d.month != mo:
            cls += " x"
        else:
            if d.isoformat() in days:
                cls += " a"
                month_att += 1
            if d > t:
                cls += " f"
        if d == t:
            cls += " t"
        cells.append(f"<div class='{cls}'>{d.day}</div>")
    st.markdown("<div class='cal'>" + "".join(cells) + "</div>", unsafe_allow_html=True)
    span = calendar.monthrange(y, mo)[1] if (y, mo) != (t.year, t.month) else t.day
    st.markdown(ui.px_bar(month_att / span * 100, f"이번 달 출석 {month_att} / {span}일", "var(--acc)"),
                unsafe_allow_html=True)


s = store.compute_stats()
stamped = store.today().isoformat() in s["days"]
st.markdown(f"<div class='hero'>{ui.sprite_html('cheer' if stamped else 'idle', 6)}<div>"
            f"<div class='hero-t pxt'>ATTENDANCE</div>"
            f"<div class='hero-k'>{s['streak']}일 연속</div>"
            f"<div class='hero-p'>{'오늘 출석 완료! 내일도 만나요.' if stamped else '오늘 도장을 아직 안 찍었어요.'}</div>"
            f"</div></div>", unsafe_allow_html=True)
if st.button("■ 오늘 출석 완료" if stamped else "오늘 출석 도장 찍기", type="primary", disabled=stamped, **BTN):
    if store.stamp():
        store.flash(f"출석 완료!  +{XP['attend']} XP")
        ss.balloons = True
    st.rerun()
st.caption("퀴즈를 풀거나 카드를 외운 처리하면 출석이 자동으로 찍혀요. (한국 시간 기준)")
m = st.columns(3)
m[0].metric("총 출석", f"{s['att']}일")
m[1].metric("최장 연속", f"{s['best']}일")
m[2].metric("현재 연속", f"{s['streak']}일")
calendar_widget()
st.markdown("#### 업적 배지")
st.markdown("<div class='badges'>" + "".join(
    f"<div class='bd{'' if ok else ' off'}'><div class='i'>{ic}</div>{html.escape(nm)}</div>"
    for ic, nm, ok in store.badge_list(s)) + "</div>", unsafe_allow_html=True)
