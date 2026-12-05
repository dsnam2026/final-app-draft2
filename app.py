
import streamlit as st
from supabase import create_client, Client

# Supabase 연결
@st.cache_resource
def init_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]

    return create_client(url, key)

supabase = init_supabase()

st.success("Supabase 연결 성공!")


"""배워voca (Baewo-Voca) – 픽셀 게임풍 영어 단어 학습 앱 (Streamlit 멀티페이지 · Supabase)

  · Lesson 3 단계별 페이지(초등 / 중학교 / 고등학교): ① 단어(카드·퀴즈·단어장) → ② 지문 읽기 → ③ 문법
  · ★ 내 단어 · 출석(달력·배지) · 리포트 · 편지함(응원 편지) · 설정
  · 학급: 학급 코드로 가입 · 학급 단어장(예: Lesson 3) · 학급 순위
  · 선생님: 내 학급 · 학생 관리(번호·검색·비밀번호 초기화·한꺼번에 등록) · 학급 단어장 관리 · 학급 리포트(개인 리포트)

실행:  streamlit run app.py      (준비 방법은 README.md)
"""
import streamlit as st

from core import auth, classroom, store, ui
from core.config import STAGES

ss = st.session_state

st.set_page_config(page_title="배워voca · Baewo-Voca", page_icon="▣", layout="centered")
ui.init_state()
if ss.get("w_font") in ui.FONTS:  # 설정에서 바꾼 글꼴을 바로 반영
    ss.font = ss.w_font
ui.apply_style()


def page(path, title, default=False):
    return st.Page(f"app_pages/{path}", title=title, default=default)


user = auth.current_user()

if not user:
    nav = st.navigation([page("login.py", "로그인", default=True)], position="hidden")
else:
    teacher, guest = user["role"] == "teacher", user.get("guest")
    # 학생은 자기 학급의 단계 페이지에서 시작해요
    first_stage = next((c.get("stage") for c in classroom.my_classes() if c.get("stage") in STAGES), "elementary")
    stage_pages = [page(f"stage_{k}.py", v["name"], default=(not teacher and k == first_stage))
                   for k, v in STAGES.items()]
    unread = store.mail_unread()
    mine = [page("my_words.py", "★ 내 단어"), page("attendance.py", "출석"), page("report.py", "리포트"),
            page("mail.py", f"편지함 ({unread})" if unread else "편지함")]
    sections = {}
    if teacher:
        sections["선생님"] = [page("teacher_classes.py", "내 학급", default=True),
                           page("teacher_students.py", "학생 관리"),
                           page("teacher_lists.py", "학급 단어장 관리"),
                           page("teacher_reports.py", "학급 리포트")]
    sections["단계별 학습"] = stage_pages
    sections["내 학습"] = mine
    if not guest:
        sections["우리 학급"] = [page("class_lists.py", "학급 단어장"), page("class_rank.py", "학급 순위")]
    sections["설정"] = [page("settings.py", "설정")]
    nav = st.navigation(sections)
    ui.sidebar(user)
    ui.render_hud()
    ui.show_flash()

nav.run()
