# 🎓 Final Project: 배워voca (Baewo-Voca)

## 1. Project Information

| Item | Description |
|---|---|
| Group | Group [Number] |
| Members | [Names] |
| Selected textbook lesson | Lesson 3 |
| Lesson topic | [Topic] |
| Target learners | [School level and grade] |
| Lesson duration | [e.g., 45 minutes] |
| Learning Focus 1 | [Language learning area] |
| Learning Focus 2 | [Language learning area] |
| Streamlit website | [Website link] |
| Video tour | [Video link] |

## 2. Lesson Overview

[Briefly introduce the lesson topic, target learners, and the overall purpose of your lesson.]

### Learning Objectives

By the end of the lesson, students will be able to:

- [Learning objective related to Focus 1]
- [Learning objective related to Focus 2]

## 3. Lesson Plan

| Stage | Time | Teacher Activities | Learner Activities | Digital Resources |
|---|---:|---|---|---|
| Introduction | [ ] min | | | |
| Learning Activity 1 | [ ] min | | | |
| Learning Activity 2 | [ ] min | | | |
| Review and Assessment | [ ] min | | | |
| **Total** | **[ ] min** | | | |

## 4. Learning Activities

### 4.1. Learning Focus 1: [Language Learning Area]

- **Activity title:** [ ]
- **Teacher:** [ ]
- **Learners:** [ ]
- **Digital resources:** [page of the website and how it supports learning]
- **Assessment:** Learners — [ ] · Teacher — [ ]

### 4.2. Learning Focus 2: [Language Learning Area]

- **Activity title:** [ ]
- **Teacher:** [ ]
- **Learners:** [ ]
- **Digital resources:** [ ]
- **Assessment:** Learners — [ ] · Teacher — [ ]

## 5. Website Structure

A multipage Streamlit app (`st.navigation`). Students and teachers see different menus.
Each level page follows the same learning route: **① Words → ② Reading → ③ Grammar**, with a progress bar for each step and a "next step" tip.

| Page | Who | Main content and function |
|---|---|---|
| 로그인 | Everyone | 로그인 · 새로 가입 (student with optional class code / teacher) · 게스트 |
| 초등 · 중학교 · 고등학교 | Students (teachers can use too) | **① 단어**: Lesson 3 key words (15 / 15 / 20) — flip flashcards with the example sentence from the passage + Korean translation, quiz (영→뜻 · 뜻→영 · 철자 쓰기, hints, retry, XP), word list with filters. **② 지문 읽기**: before-reading question, scene-by-scene reading with key words underlined (meaning on hover), optional grammar highlighting, listening, line-by-line Korean translation on demand, one comprehension check per scene with evidence-based feedback, final activities (match each country to its greeting, main idea). **③ 문법**: 초등 3인칭 단수 · 의문문(what, how) / 중학교 현재완료 · 수동태 / 고등학교 관계대명사 · 분사구문 — find it in the passage → rule table → practice (choose → fill in → sentence order), hint after a miss, answer and explanation after two misses, "only questions I missed" review |
| ★ 내 단어 | Students | Saved / missed / known words; study them right there with cards or a quiz |
| 출석 | Students | Automatic attendance, calendar, streaks, achievement badges |
| 리포트 | Students | Word-quiz, reading and grammar first-try accuracy, 14-day chart, progress by level (words · reading · grammar), items missed on the first try, .md / .csv download |
| 편지함 | Students | Cheer-up letters after each finished round |
| 학급 단어장 | Students in a class | Extra teacher-made word lists with the same cards / quiz / list |
| 학급 순위 | Students & teachers | Weekly / all-time class XP ranking (teacher can hide it) |
| 내 학급 | Teachers | Class overview, create classes, 6-letter class codes, class settings |
| 학생 관리 | Teachers | Roster with **class numbers**, search by number / name / ID, change numbers (auto swap), rename, reset passwords, remove, **create many student accounts at once**, renumber, CSV |
| 학급 단어장 관리 | Teachers | Paste `word \| 뜻 \| 예문` lines to make extra word lists |
| 학급 리포트 | Teachers | Whole-class table (status, XP, attendance, words, word-quiz / reading / grammar accuracy), reading & grammar items the class missed most, most-missed words → one-click review list, and each student's **individual report** |
| 설정 | Everyone | Font, examples, synonym panel, voice, join a class, password, reset records |

### Learning design (why this order)
- **Words first (pre-reading):** knowing the 15–20 key words lowers the reading load. Every word card shows the word's sentence from the passage, so words are learned in context.
- **Reading in small chunks:** read one scene, then answer one question right away. Translation is hidden until needed so students try first. Feedback points to the evidence sentence.
- **Grammar from the passage (noticing → rule → practice):** students first see the target form inside sentences they have just read, then a short rule table, then practice that moves from recognition (choose) to production (fill in, sentence order).
- **Retrieval and feedback:** a miss gives a hint and another try; two misses show the answer and explanation. First-try results are saved for the student's and teacher's reports.

## 6. Video Tour

- **Video title:** [Title]
- **Duration:** [3–5 minutes]
- **Language:** English
- **Video link:** [Insert link] — also paste it into `VIDEO_URL` in `core/config.py` so the button appears in the app.

## 7. Design Rationale

[Explain the educational reasons behind your lesson and website design.]

## 8. Group Reflection

[Reflect on your experience of designing a lesson and developing digital learning resources.]

## 9. Resources and AI Use

### Learning Materials and References

- [Textbook information]
- Lesson 3 passages (elementary / middle / high versions) and key word lists
- Korean translations, comprehension questions and grammar practice written for this project

### Digital Tools

- Streamlit · GitHub · Supabase

### Generative AI

- AI tools used: [Names of AI tools]
- Conversation share link(s): [Insert link(s)]
- Conversation log PDF(s): [Filename(s) or link(s)]

## 10. Final Project Checklist

- [ ] Selected a textbook lesson
- [ ] Identified two complementary learning focuses
- [ ] Defined clear learning objectives
- [ ] Developed a lesson plan
- [x] Built a multipage Streamlit app
- [ ] Integrated digital learning activities
- [ ] Tested page navigation and external links
- [ ] Tested all learning activities and functions
- [ ] Checked classroom usability
- [ ] Deployed the app to Streamlit Cloud
- [ ] Created a 3–5 minute video tour in English
- [ ] Added the video link to the website
- [ ] Prepared two representative activity demonstrations
- [ ] Prepared the group presentation
- [ ] Prepared AI conversation share links and PDFs for submission
- [ ] Submit Final project link and files online

---

## 🛠️ Setup and Deployment

### Files

```
app.py                    entry point (Main file path on Streamlit Cloud)
app_pages/                one file per page
core/lesson.py            ★ Lesson 3 content: words, passages + translations, questions, grammar (edit here)
core/                     shared code (Supabase, records, UI, words / reading / grammar engines, reports)
supabase_schema.sql       run once in Supabase
requirements.txt
.streamlit/config.toml
.streamlit/secrets.toml.example
```

### 1. Supabase
1. Create a project at supabase.com.
2. **SQL Editor → New query** → paste all of `supabase_schema.sql` → **Run**.
3. **Project Settings → API Keys**: copy the **Project URL** and the **service_role** key (or a `sb_secret_…` key).

> The key stays on the Streamlit server; students' browsers never see it. RLS is on with no policies, so the public anon key can't read the tables. **Never put the key in GitHub.**

### 2. GitHub
Upload all files and folders above, keeping the folder structure. Do not upload a real `secrets.toml`.

### 3. Streamlit Cloud
1. **Create app** → choose the repository → Main file path: `app.py`.
2. **Advanced settings → Secrets**: paste `.streamlit/secrets.toml.example` and fill in the URL and key.
3. Deploy. A teacher signs up (새로 가입 → 선생님), creates a class in **내 학급**, and shares the class code.

### Run locally (optional)
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then edit it
streamlit run app.py
```
Without Supabase secrets the app still opens in guest mode.

---

*Designed by Group [Number]*

*Digital Literacy and English Education | Fall 2026*
