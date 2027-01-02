import base64
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

JST = timezone(timedelta(hours=9))


def now_jst_str() -> str:
    return datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S (JST)")

st.set_page_config(
    page_title="第9回 創作的アクティビティと日本の季節行事 演習・確認テスト",
    page_icon="🎋",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# 強制ライトモード＆上方ルビ・高コントラストCSS
# ==============================================================================
st.markdown(
    """
    <style>
    :root {
        color-scheme: light !important;
    }
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"], .stApp {
        background-color: #ffffff !important;
        color: #111827 !important;
    }
    [data-testid="stSidebar"] {
        background-color: #f8fafc !important;
        color: #111827 !important;
    }
    h1, h2, h3, h4, p, li, span, div, label {
        color: #111827;
    }
    /* 入力欄・セレクトボックスのライト固定 */
    .stTextInput input, .stTextArea textarea {
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1.5px solid #94a3b8 !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1.5px solid #94a3b8 !important;
    }
    div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li {
        background-color: #ffffff !important;
        color: #111827 !important;
    }
    /* ラジオボタン・チェックボックスの高コントラスト */
    div[role="radiogroup"] label, .stCheckbox label {
        background-color: #f8fafc !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        padding: 0.45rem 0.85rem !important;
        margin: 0.2rem 0.3rem 0.2rem 0 !important;
        color: #111827 !important;
    }
    div[role="radiogroup"] label p, .stCheckbox label p {
        color: #111827 !important;
        font-weight: 500 !important;
    }
    /* ボタン基本設定 */
    .stButton > button, .stDownloadButton > button, .stLinkButton > a {
        border-radius: 8px !important;
        font-weight: 700 !important;
    }
    /* 選択状態（primary）ボタン：濃い青背景＋白文字 */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"],
    button[kind="primary"] {
        background-color: #1d4ed8 !important;
        color: #ffffff !important;
        border: 1.5px solid #1e40af !important;
    }
    .stButton > button[kind="primary"] *,
    .stButton > button[data-testid="stBaseButton-primary"] *,
    button[kind="primary"] * {
        color: #ffffff !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover,
    button[kind="primary"]:hover {
        background-color: #1e40af !important;
        color: #ffffff !important;
    }
    /* 非選択（secondary）・ダウンロード・リンクボタン */
    .stButton > button[kind="secondary"],
    .stButton > button[data-testid="stBaseButton-secondary"],
    .stDownloadButton > button,
    .stLinkButton > a {
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
        border: 1.5px solid #64748b !important;
    }
    .stButton > button[kind="secondary"] *,
    .stButton > button[data-testid="stBaseButton-secondary"] *,
    .stDownloadButton > button *,
    .stLinkButton > a * {
        color: #0f172a !important;
    }
    /* カード類 */
    .hero-card {
        background: linear-gradient(135deg, #fffbeb 0%, #f0fdf4 100%);
        border: 1px solid #fde68a;
        border-left: 6px solid #d97706;
        border-radius: 10px;
        padding: 1.1rem 1.4rem;
        margin-bottom: 1rem;
        line-height: 2.25;
    }
    .section-card {
        background-color: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 5px solid #0284c7;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.9rem;
        line-height: 2.25;
    }
    .opt-item {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 0.45rem 0.85rem;
        margin-bottom: 0.4rem;
        line-height: 2.2;
        color: #111827 !important;
    }
    .error-box {
        background-color: #fef2f2 !important;
        border: 2.5px solid #dc2626 !important;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin: 0.8rem 0;
        line-height: 2.2;
        color: #7f1d1d !important;
    }
    .error-box * {
        color: #7f1d1d !important;
    }
    .success-box {
        background-color: #f0fdf4 !important;
        border: 1.5px solid #86efac !important;
        border-left: 6px solid #16a34a !important;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin: 0.8rem 0;
        line-height: 2.2;
        color: #14532d !important;
    }
    .gloss-card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-left: 5px solid #0f766e;
        border-radius: 8px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 0.65rem;
        line-height: 2.2;
    }
    /* 上方ルビ */
    ruby {
        ruby-position: over;
        -webkit-ruby-position: before;
    }
    ruby rt {
        font-size: 0.62em;
        color: #334155 !important;
        font-weight: 500;
    }
    code {
        background-color: #e2e8f0 !important;
        color: #0f172a !important;
        padding: 0.1rem 0.35rem;
        border-radius: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# 定数・自動保存ディレクトリ
# ==============================================================================
AUTOSAVE_DIR = Path("/tmp/session9_autosave")
LS_LATEST_KEY = "session9_draft_latest"
LS_PREFIX = "session9_draft_"
AUTOSAVE_DIR.mkdir(parents=True, exist_ok=True)

CLASS_OPTIONS = ["26A", "26B", "27A", "27B", "その他"]
GROUP_OPTIONS = ["個人ワーク", "1班", "2班", "3班", "4班", "5班", "6班", "7班", "8班", "その他"]
SAFETY_OPTIONS = [
    "ハサミなどの どうぐを つかうときは てもとを みまもる",
    "てさきや たいちょう（つかれ）に あわせて じかんを ちょうせいする",
    "おなじ グループで やくわりぶんたんして たすけあう",
    "ラマダンなどの ぶんかや たいちょうに はいりょする",
]


def sanitize_id(sid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "", sid.strip())


def get_autosave_path(sid: str) -> Path | None:
    clean = sanitize_id(sid)
    if not clean:
        return None
    return AUTOSAVE_DIR / f"{clean}.json"


def save_draft(sid: str, payload: dict) -> None:
    path = get_autosave_path(sid)
    if path is None:
        return
    payload["saved_at"] = now_jst_str()
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_draft(sid: str) -> dict | None:
    path = get_autosave_path(sid)
    if path is None or not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


# ==============================================================================
# 問題データ（第9回：創作的アクティビティと日本の季節行事 10問・難易度：中程度・全漢字上方ルビ）
# ==============================================================================
QUESTIONS = [
    {
        "id": "Q1",
        "type": "single",
        "question_html": (
            "<ruby>介護<rt>かいご</rt></ruby><ruby>現場<rt>げんば</rt></ruby>で「<ruby>手先<rt>てさき</rt></ruby>を<ruby>使<rt>つか</rt></ruby>う<ruby>創作的<rt>そうさくてき</rt></ruby>アクティビティ（<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>・ちぎり<ruby>絵<rt>え</rt></ruby>など）」を"
            "<ruby>行<rt>おこな</rt></ruby>う<ruby>主<rt>おも</rt></ruby>な<ruby>目的<rt>もくてき</rt></ruby>として、<ruby>最<rt>もっと</rt></ruby>も<ruby>適切<rt>てきせつ</rt></ruby>なものはどれですか？"
        ),
        "question_plain": "介護現場で「手先を使う創作的アクティビティ（折り紙・ちぎり絵など）」を行う主な目的として、最も適切なものはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "<ruby>指先<rt>ゆびさき</rt></ruby>の<ruby>運動<rt>うんどう</rt></ruby>による<ruby>脳<rt>のう</rt></ruby>の<ruby>活性化<rt>かっせいか</rt></ruby>や<ruby>集中力<rt>しゅうちゅうりょく</rt></ruby>の<ruby>向上<rt>こうじょう</rt></ruby>、<ruby>達成感<rt>たっせいかん</rt></ruby>・<ruby>自己肯定感<rt>じここうていかん</rt></ruby>を<ruby>得<rt>え</rt></ruby>ること。",
                "plain": "指先の運動による脳の活性化や集中力の向上、達成感・自己肯定感を得ること。",
            },
            {
                "key": "B",
                "html": "<ruby>プロ<rt>ぷろ</rt></ruby>の<ruby>職人<rt>しょくにん</rt></ruby>のように、<ruby>一<rt>いっ</rt></ruby><ruby>分<rt>ぷん</rt></ruby>でも<ruby>早<rt>はや</rt></ruby>く<ruby>正確<rt>せいかく</rt></ruby>に<ruby>商品<rt>しょうひん</rt></ruby>レベルの<ruby>作品<rt>さくひん</rt></ruby>を<ruby>量産<rt>りょうさん</rt></ruby>すること。",
                "plain": "プロの職人のように、一分でも早く正確に商品レベルの作品を量産すること。",
            },
            {
                "key": "C",
                "html": "<ruby>職員<rt>しょくいん</rt></ruby>が<ruby>休憩<rt>きゅうけい</rt></ruby>する<ruby>間<rt>あいだ</rt></ruby>、<ruby>利用者<rt>りようしゃ</rt></ruby>に<ruby>一人<rt>ひとり</rt></ruby>で<ruby>黙<rt>だま</rt></ruby>って<ruby>時間<rt>じかん</rt></ruby>をつぶしてもらうこと。",
                "plain": "職員が休憩する間、利用者に一人で黙って時間をつぶしてもらうこと。",
            },
            {
                "key": "D",
                "html": "<ruby>手先<rt>てさき</rt></ruby>が<ruby>動<rt>うご</rt></ruby>かない<ruby>人<rt>ひと</rt></ruby>を<ruby>見分<rt>みわ</rt></ruby>けて、アクティビティから<ruby>除外<rt>じょがい</rt></ruby>すること。",
                "plain": "手先が動かない人を見分けて、アクティビティから除外すること。",
            },
        ],
        "answer": ["A"],
        "explanation_html": "<ruby>創作的<rt>そうさくてき</rt></ruby>アクティビティは、<ruby>指先<rt>ゆびさき</rt></ruby>の<ruby>刺激<rt>しげき</rt></ruby>による<ruby>脳<rt>のう</rt></ruby>の<ruby>活性化<rt>かっせいか</rt></ruby>だけでなく、<ruby>達成感<rt>たっせいかん</rt></ruby>や<ruby>自己肯定感<rt>じここうていかん</rt></ruby>・<ruby>交流<rt>こうりゅう</rt></ruby>を<ruby>育<rt>はぐく</rt></ruby>むケアです。",
    },
    {
        "id": "Q2",
        "type": "single",
        "question_html": (
            "<ruby>日本<rt>にほん</rt></ruby>の<ruby>季節<rt>きせつ</rt></ruby><ruby>行事<rt>ぎょうじ</rt></ruby>と、その<ruby>内容<rt>ないよう</rt></ruby>・<ruby>時期<rt>じき</rt></ruby>の<ruby>組<rt>く</rt></ruby>み<ruby>合<rt>あ</rt></ruby>わせとして、"
            "<ruby>正<rt>ただ</rt></ruby>しいものはどれですか？"
        ),
        "question_plain": "日本の季節行事と、その内容・時期の組み合わせとして、正しいものはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "お<ruby>正月<rt>しょうがつ</rt></ruby>（1<ruby>月<rt>がつ</rt></ruby>）：<ruby>笹<rt>ささ</rt></ruby>の<ruby>葉<rt>は</rt></ruby>に<ruby>願<rt>ねが</rt></ruby>い<ruby>事<rt>ごと</rt></ruby>を<ruby>書<rt>か</rt></ruby>いた<ruby>短冊<rt>たんざく</rt></ruby>を<ruby>飾<rt>かざ</rt></ruby>る。",
                "plain": "お正月（1月）：笹の葉に願い事を書いた短冊を飾る。",
            },
            {
                "key": "B",
                "html": "<ruby>七夕<rt>たなばた</rt></ruby>（7<ruby>月<rt>がつ</rt></ruby>）：<ruby>年賀状<rt>ねんがじょう</rt></ruby>や<ruby>門松<rt>かどまつ</rt></ruby>で<ruby>新年<rt>しんねん</rt></ruby>を<ruby>祝<rt>いわ</rt></ruby>う。",
                "plain": "七夕（7月）：年賀状や門松で新年を祝う。",
            },
            {
                "key": "C",
                "html": "<ruby>敬老<rt>けいろう</rt></ruby>の<ruby>日<rt>ひ</rt></ruby>（9<ruby>月<rt>がつ</rt></ruby>）：<ruby>高齢者<rt>こうれいしゃ</rt></ruby>を<ruby>敬<rt>うやま</rt></ruby>い、<ruby>長寿<rt>ちょうじゅ</rt></ruby>を<ruby>祝<rt>いわ</rt></ruby>う。",
                "plain": "敬老の日（9月）：高齢者を敬い、長寿を祝う。",
            },
            {
                "key": "D",
                "html": "<ruby>お盆<rt>ぼん</rt></ruby>（12<ruby>月<rt>がつ</rt></ruby>）：<ruby>桜<rt>さくら</rt></ruby>の<ruby>木<rt>き</rt></ruby>の<ruby>下<rt>した</rt></ruby>で<ruby>花見<rt>はなみ</rt></ruby>をする。",
                "plain": "お盆（12月）：桜の木の下で花見をする。",
            },
        ],
        "answer": ["C"],
        "explanation_html": "<ruby>敬老<rt>けいろう</rt></ruby>の<ruby>日<rt>ひ</rt></ruby>は9<ruby>月<rt>がつ</rt></ruby>（<ruby>第<rt>だい</rt></ruby>3<ruby>月曜日<rt>げつようび</rt></ruby>）で、<ruby>高齢者<rt>こうれいしゃ</rt></ruby>への<ruby>感謝<rt>かんしゃ</rt></ruby>と<ruby>長寿<rt>ちょうじゅ</rt></ruby>を<ruby>祝<rt>いわ</rt></ruby>います。<ruby>短冊<rt>たんざく</rt></ruby>は<ruby>七夕<rt>たなばた</rt></ruby>（7<ruby>月<rt>がつ</rt></ruby>）、<ruby>門松<rt>かどまつ</rt></ruby>はお<ruby>正月<rt>しょうがつ</rt></ruby>（1<ruby>月<rt>がつ</rt></ruby>）です。",
    },
    {
        "id": "Q3",
        "type": "multi",
        "question_html": (
            "<ruby>完成<rt>かんせい</rt></ruby>した<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>や<ruby>季節<rt>きせつ</rt></ruby>の<ruby>壁面<rt>へきめん</rt></ruby><ruby>装飾<rt>そうしょく</rt></ruby>を<ruby>施設<rt>しせつ</rt></ruby>に<ruby>飾<rt>かざ</rt></ruby>ったり、"
            "<ruby>家族<rt>かぞく</rt></ruby>にプレゼントしたりすることで<ruby>期待<rt>きたい</rt></ruby>できる<ruby>効果<rt>こうか</rt></ruby>をすべて<ruby>選<rt>えら</rt></ruby>びなさい。"
        ),
        "question_plain": "完成した折り紙や季節の壁面装飾を施設に飾ったり、家族にプレゼントしたりすることで期待できる効果をすべて選びなさい。",
        "options": [
            {
                "key": "A",
                "html": "「<ruby>自分<rt>じぶん</rt></ruby>にもできた」「<ruby>誰<rt>だれ</rt></ruby>かの<ruby>役<rt>やく</rt></ruby>に<ruby>立<rt>た</rt></ruby>った」という<ruby>自己肯定感<rt>じここうていかん</rt></ruby>や<ruby>充足感<rt>じゅうそくかん</rt></ruby>が<ruby>高<rt>たか</rt></ruby>まる。",
                "plain": "「自分にもできた」「誰かの役に立った」という自己肯定感や充足感が高まる。",
            },
            {
                "key": "B",
                "html": "<ruby>施設<rt>しせつ</rt></ruby>の<ruby>中<rt>なか</rt></ruby>でも<ruby>季節<rt>きせつ</rt></ruby>の<ruby>移<rt>うつ</rt></ruby>り<ruby>変<rt>か</rt></ruby>わり（<ruby>時間<rt>じかん</rt></ruby>・<ruby>季節感<rt>きせつかん</rt></ruby>）を<ruby>感<rt>かん</rt></ruby>じやすくなる。",
                "plain": "施設の中でも季節の移り変わり（時間・季節感）を感じやすくなる。",
            },
            {
                "key": "C",
                "html": "<ruby>作品<rt>さくひん</rt></ruby>を<ruby>見<rt>み</rt></ruby>て「きれいですね」と<ruby>会話<rt>かいわ</rt></ruby>やコミュニケーションが<ruby>自然<rt>しぜん</rt></ruby>に<ruby>増<rt>ふ</rt></ruby>える。",
                "plain": "作品を見て「きれいですね」と会話やコミュニケーションが自然に増える。",
            },
            {
                "key": "D",
                "html": "<ruby>他<rt>ほか</rt></ruby>の<ruby>利用者<rt>りようしゃ</rt></ruby>と<ruby>点数<rt>てんすう</rt></ruby>を<ruby>競<rt>きそ</rt></ruby>わせて<ruby>優劣<rt>ゆうれつ</rt></ruby>をはっきりさせる。",
                "plain": "他の利用者と点数を競わせて優劣をはっきりさせる。",
            },
        ],
        "answer": ["A", "B", "C"],
        "explanation_html": "<ruby>飾<rt>かざ</rt></ruby>ったり<ruby>贈<rt>おく</rt></ruby>ったりすることで<ruby>自己肯定感<rt>じここうていかん</rt></ruby>・<ruby>季節感<rt>きせつかん</rt></ruby>・<ruby>会話<rt>かいわ</rt></ruby>が<ruby>広<rt>ひろ</rt></ruby>がります。",
    },
    {
        "id": "Q4",
        "type": "single",
        "question_html": (
            "<ruby>ラマダン<rt>らまだん</rt></ruby>（<ruby>断食月<rt>だんじきづき</rt></ruby>）など、<ruby>介護<rt>かいご</rt></ruby><ruby>スタッフ<rt>すたっふ</rt></ruby>や<ruby>学生<rt>がくせい</rt></ruby><ruby>自身<rt>じしん</rt></ruby>の<ruby>文化的<rt>ぶんかてき</rt></ruby><ruby>背景<rt>はいけい</rt></ruby>や<ruby>体調<rt>たいちょう</rt></ruby>に"
            "<ruby>配慮<rt>はいりょ</rt></ruby>しながらアクティビティを<ruby>実施<rt>じっし</rt></ruby>する<ruby>際<rt>さい</rt></ruby>の<ruby>考<rt>かんが</rt></ruby>え<ruby>方<rt>かた</rt></ruby>として、<ruby>最<rt>もっと</rt></ruby>も<ruby>適切<rt>てきせつ</rt></ruby>なものはどれですか？"
        ),
        "question_plain": "ラマダン（断食月）など、介護スタッフや学生自身の文化的背景や体調に配慮しながらアクティビティを実施する際の考え方として、最も適切なものはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "<ruby>文化的<rt>ぶんかてき</rt></ruby><ruby>習慣<rt>しゅうかん</rt></ruby>は<ruby>一切<rt>いっさい</rt></ruby><ruby>関係<rt>かんけい</rt></ruby>ないので、<ruby>体調<rt>たいちょう</rt></ruby>が<ruby>悪<rt>わる</rt></ruby>くても<ruby>全力<rt>ぜんりょく</rt></ruby>で<ruby>動<rt>うご</rt></ruby>くべきだ。",
                "plain": "文化的習慣は一切関係ないので、体調が悪くても全力で動くべきだ。",
            },
            {
                "key": "B",
                "html": "<ruby>断食中<rt>だんじきちゅう</rt></ruby>は<ruby>水分<rt>すいぶん</rt></ruby>や<ruby>体力<rt>たいりょく</rt></ruby>に<ruby>配慮<rt>はいりょ</rt></ruby>し、<ruby>座<rt>すわ</rt></ruby>ってできる<ruby>創作<rt>そうさく</rt></ruby><ruby>活動<rt>かつどう</rt></ruby>にするなど<ruby>活動量<rt>かつどうりょう</rt></ruby>を<ruby>調整<rt>ちょうせい</rt></ruby>する。",
                "plain": "断食中は水分や体力に配慮し、座ってできる創作活動にするなど活動量を調整する。",
            },
            {
                "key": "C",
                "html": "<ruby>宗教的<rt>しゅうきょうてき</rt></ruby>な<ruby>配慮<rt>はいりょ</rt></ruby>が<ruby>必要<rt>ひつよう</rt></ruby>な<ruby>人<rt>ひと</rt></ruby>は、すべての<ruby>授業<rt>じゅぎょう</rt></ruby>や<ruby>行事<rt>ぎょうじ</rt></ruby>に<ruby>参加<rt>さんか</rt></ruby>しないほうがよい。",
                "plain": "宗教的な配慮が必要な人は、すべての授業や行事に参加しないほうがよい。",
            },
            {
                "key": "D",
                "html": "<ruby>日本<rt>にほん</rt></ruby>の<ruby>季節<rt>きせつ</rt></ruby><ruby>行事<rt>ぎょうじ</rt></ruby>を<ruby>教<rt>おし</rt></ruby>えるときは、<ruby>相手<rt>あいて</rt></ruby>の<ruby>文化<rt>ぶんか</rt></ruby>を<ruby>否定<rt>ひてい</rt></ruby>してから<ruby>説明<rt>せつめい</rt></ruby>する。",
                "plain": "日本の季節行事を教えるときは、相手の文化を否定してから説明する。",
            },
        ],
        "answer": ["B"],
        "explanation_html": "<ruby>ラマダン<rt>らまだん</rt></ruby>などの<ruby>文化的<rt>ぶんかてき</rt></ruby><ruby>背景<rt>はいけい</rt></ruby>や<ruby>体調<rt>たいちょう</rt></ruby>を<ruby>尊重<rt>そんちょう</rt></ruby>し、<ruby>無理<rt>むり</rt></ruby>のない<ruby>活動量<rt>かつどうりょう</rt></ruby>に<ruby>調整<rt>ちょうせい</rt></ruby>することが<ruby>大切<rt>たいせつ</rt></ruby>です。",
    },
    {
        "id": "Q5",
        "type": "single",
        "question_html": (
            "<ruby>壁面<rt>へきめん</rt></ruby><ruby>装飾<rt>そうしょく</rt></ruby>（ちぎり<ruby>絵<rt>え</rt></ruby>など）を<ruby>グループ<rt>ぐるーぷ</rt></ruby>で<ruby>作<rt>つく</rt></ruby>る<ruby>際<rt>さい</rt></ruby>、"
            "<ruby>手先<rt>てさき</rt></ruby>の<ruby>動<rt>うご</rt></ruby>きが<ruby>不自由<rt>ふじゆう</rt></ruby>な<ruby>方<rt>かた</rt></ruby>も<ruby>一緒<rt>いっしょ</rt></ruby>に<ruby>参加<rt>さんか</rt></ruby>できる<ruby>工夫<rt>くふう</rt></ruby>として、<ruby>最<rt>もっと</rt></ruby>も<ruby>適切<rt>てきせつ</rt></ruby>なものはどれですか？"
        ),
        "question_plain": "壁面装飾（ちぎり絵など）をグループで作る際、手先の動きが不自由な方も一緒に参加できる工夫として、最も適切なものはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "<ruby>細<rt>こま</rt></ruby>かいハサミ<ruby>作業<rt>さぎょう</rt></ruby>だけを<ruby>強制<rt>きょうせい</rt></ruby>し、できなければ<ruby>見学<rt>けんがく</rt></ruby>してもらう。",
                "plain": "細かいハサミ作業だけを強制し、できなければ見学してもらう。",
            },
            {
                "key": "B",
                "html": "<ruby>紙<rt>かみ</rt></ruby>をちぎる、<ruby>色<rt>いろ</rt></ruby>を<ruby>選<rt>えら</rt></ruby>ぶ、<ruby>貼<rt>は</rt></ruby>るなど<ruby>役割<rt>やくわり</rt></ruby>を<ruby>分担<rt>ぶんたん</rt></ruby>し、できることに<ruby>合<rt>あ</rt></ruby>わせて<ruby>参加<rt>さんか</rt></ruby>してもらう。",
                "plain": "紙をちぎる、色を選ぶ、貼るなど役割を分担し、できることに合わせて参加してもらう。",
            },
            {
                "key": "C",
                "html": "<ruby>職員<rt>しょくいん</rt></ruby>が<ruby>全部<rt>ぜんぶ</rt></ruby><ruby>代<rt>か</rt></ruby>わりに<ruby>作<rt>つく</rt></ruby>り、<ruby>利用者<rt>りようしゃ</rt></ruby>には<ruby>完成品<rt>かんせいひん</rt></ruby>だけ<ruby>見<rt>み</rt></ruby>せる。",
                "plain": "職員が全部代わりに作り、利用者には完成品だけ見せる。",
            },
            {
                "key": "D",
                "html": "<ruby>一<rt>ひと</rt></ruby><ruby>人<rt>り</rt></ruby>で<ruby>全<rt>すべ</rt></ruby>ての<ruby>工程<rt>こうてい</rt></ruby>を<ruby>担当<rt>たんとう</rt></ruby>させ、<ruby>手伝<rt>てつだ</rt></ruby>いは<ruby>一切<rt>いっさい</rt></ruby>しない。",
                "plain": "一人で全ての工程を担当させ、手伝いは一切しない。",
            },
        ],
        "answer": ["B"],
        "explanation_html": "<ruby>役割<rt>やくわり</rt></ruby>を<ruby>分担<rt>ぶんたん</rt></ruby>することで、<ruby>個別性<rt>こべつせい</rt></ruby>に<ruby>合<rt>あ</rt></ruby>わせながら<ruby>自然<rt>しぜん</rt></ruby>な<ruby>会話<rt>かいわ</rt></ruby>と<ruby>助<rt>たす</rt></ruby>け<ruby>合<rt>あ</rt></ruby>いが<ruby>生<rt>う</rt></ruby>まれます。",
    },
    {
        "id": "Q6",
        "type": "multi",
        "question_html": (
            "<ruby>創作的<rt>そうさくてき</rt></ruby>アクティビティ（<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>・<ruby>工作<rt>こうさく</rt></ruby>）の<ruby>安全<rt>あんぜん</rt></ruby><ruby>管理<rt>かんり</rt></ruby>として、"
            "<ruby>正<rt>ただ</rt></ruby>しいものをすべて<ruby>選<rt>えら</rt></ruby>びなさい。"
        ),
        "question_plain": "創作的アクティビティ（折り紙・工作）の安全管理として、正しいものをすべて選びなさい。",
        "options": [
            {
                "key": "A",
                "html": "ハサミやカッターなど<ruby>危険<rt>きけん</rt></ruby>な<ruby>道具<rt>どうぐ</rt></ruby>は、<ruby>事前<rt>じぜん</rt></ruby>に<ruby>数<rt>かず</rt></ruby>を<ruby>確認<rt>かくにん</rt></ruby>し、<ruby>使<rt>つか</rt></ruby>うときは<ruby>手元<rt>てもと</rt></ruby>を<ruby>見守<rt>みまも</rt></ruby>る。",
                "plain": "ハサミやカッターなど危険な道具は、事前に数を確認し、使うときは手元を見守る。",
            },
            {
                "key": "B",
                "html": "<ruby>認知症<rt>にんちしょう</rt></ruby>の<ruby>方<rt>かた</rt></ruby>が<ruby>小<rt>ちい</rt></ruby>さな<ruby>部品<rt>ぶひん</rt></ruby>やのり・<ruby>粘土<rt>ねんど</rt></ruby>を<ruby>誤飲<rt>ごいん</rt></ruby>（<ruby>口<rt>くち</rt></ruby>に<ruby>入<rt>い</rt></ruby>れる）しないよう<ruby>注意<rt>ちゅうい</rt></ruby>する。",
                "plain": "認知症の方が小さな部品やのり・粘土を誤飲（口に入れる）しないよう注意する。",
            },
            {
                "key": "C",
                "html": "<ruby>作業<rt>さぎょう</rt></ruby>に<ruby>集中<rt>しゅうちゅう</rt></ruby>しすぎて<ruby>疲<rt>つか</rt></ruby>れないよう、<ruby>姿勢<rt>しせい</rt></ruby>や<ruby>休憩<rt>きゅうけい</rt></ruby>に<ruby>声<rt>こえ</rt></ruby>をかける。",
                "plain": "作業に集中しすぎて疲れないよう、姿勢や休憩に声をかける。",
            },
            {
                "key": "D",
                "html": "<ruby>ハサミ<rt>はさみ</rt></ruby>を<ruby>使<rt>つか</rt></ruby>った<ruby>後<rt>あと</rt></ruby>は、テーブルの<ruby>端<rt>はし</rt></ruby>に<ruby>開<rt>ひら</rt></ruby>いたまま<ruby>置<rt>お</rt></ruby>いておく。",
                "plain": "ハサミを使った後は、テーブルの端に開いたまま置いておく。",
            },
        ],
        "answer": ["A", "B", "C"],
        "explanation_html": "<ruby>刃物<rt>はもの</rt></ruby>の<ruby>管理<rt>かんり</rt></ruby>・<ruby>誤飲<rt>ごいん</rt></ruby><ruby>防止<rt>ぼうし</rt></ruby>・<ruby>姿勢<rt>しせい</rt></ruby>と<ruby>疲労<rt>ひろう</rt></ruby>の<ruby>確認<rt>かくにん</rt></ruby>が<ruby>重要<rt>じゅうよう</rt></ruby>です。",
    },
    {
        "id": "Q7",
        "type": "single",
        "question_html": (
            "<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>が<ruby>途中<rt>とちゅう</rt></ruby>で<ruby>難<rt>むずか</rt></ruby>しくなり、<ruby>手<rt>て</rt></ruby>が<ruby>止<rt>と</rt></ruby>まってしまった<ruby>利用者<rt>りようしゃ</rt></ruby>への"
            "「やさしい<ruby>日本語<rt>にほんご</rt></ruby>」での<ruby>声<rt>こえ</rt></ruby>かけとして、<ruby>最<rt>もっと</rt></ruby>も<ruby>適切<rt>てきせつ</rt></ruby>なものはどれですか？"
        ),
        "question_plain": "折り紙が途中で難しくなり、手が止まってしまった利用者への「やさしい日本語」での声かけとして、最も適切なものはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "「どうしてこんな<ruby>簡単<rt>かんたん</rt></ruby>なこともできないんですか？」",
                "plain": "「どうしてこんな簡単なこともできないんですか？」",
            },
            {
                "key": "B",
                "html": "「<ruby>次<rt>つぎ</rt></ruby>は<ruby>三角<rt>さんかく</rt></ruby>に<ruby>折<rt>お</rt></ruby>りますよ。<ruby>一緒<rt>いっしょ</rt></ruby>にやってみましょうか！」",
                "plain": "「次は三角に折りますよ。一緒にやってみましょうか！」",
            },
            {
                "key": "C",
                "html": "「<ruby>時間<rt>じかん</rt></ruby>がないので、<ruby>私<rt>わたし</rt></ruby>が<ruby>全部<rt>ぜんぶ</rt></ruby>やってしまいますね」と<ruby>取<rt>と</rt></ruby>り<ruby>上<rt>あ</rt></ruby>げる。",
                "plain": "「時間がないので、私が全部やってしまいますね」と取り上げる。",
            },
            {
                "key": "D",
                "html": "「<ruby>見本<rt>みほん</rt></ruby>のとおりに<ruby>角<rt>かど</rt></ruby>を<ruby>揃<rt>そろ</rt></ruby>えないと<ruby>失敗<rt>しっぱい</rt></ruby>ですよ」",
                "plain": "「見本のとおりに角を揃えないと失敗ですよ」",
            },
        ],
        "answer": ["B"],
        "explanation_html": "<ruby>短<rt>みじか</rt></ruby>く<ruby>具体的<rt>ぐたいてき</rt></ruby>な<ruby>指示<rt>しじ</rt></ruby>と、<ruby>一緒<rt>いっしょ</rt></ruby>に<ruby>寄<rt>よ</rt></ruby>り<ruby>添<rt>そ</rt></ruby>う<ruby>肯定的<rt>こうていてき</rt></ruby>な<ruby>声<rt>こえ</rt></ruby>かけが<ruby>安心感<rt>あんしんかん</rt></ruby>につながります。",
    },
    {
        "id": "Q8",
        "type": "single",
        "question_html": (
            "<ruby>創作<rt>そうさく</rt></ruby>アクティビティでは、<ruby>利用者<rt>りようしゃ</rt></ruby>の「<ruby>個別性<rt>こべつせい</rt></ruby>」に<ruby>合<rt>あ</rt></ruby>わせることが<ruby>重要<rt>じゅうよう</rt></ruby>です。"
            "<ruby>次<rt>つぎ</rt></ruby>のうち、<ruby>個別性<rt>こべつせい</rt></ruby>に<ruby>配慮<rt>はいりょ</rt></ruby>した<ruby>計画<rt>けいかく</rt></ruby>（アセスメント）はどれですか？"
        ),
        "question_plain": "創作アクティビティでは、利用者の「個別性」に合わせることが重要です。次のうち、個別性に配慮した計画（アセスメント）はどれですか？",
        "options": [
            {
                "key": "A",
                "html": "<ruby>全員<rt>ぜんいん</rt></ruby>に<ruby>全<rt>まった</rt></ruby>く<ruby>同<rt>おな</rt></ruby>じ<ruby>難易度<rt>なんいど</rt></ruby>の<ruby>細<rt>こま</rt></ruby>かい<ruby>折<rt>お</rt></ruby>り<ruby>鶴<rt>づる</rt></ruby>を<ruby>折<rt>お</rt></ruby>ってもらう。",
                "plain": "全員に全く同じ難易度の細かい折り鶴を折ってもらう。",
            },
            {
                "key": "B",
                "html": "<ruby>昔<rt>むかし</rt></ruby><ruby>裁縫<rt>さいほう</rt></ruby>や<ruby>手芸<rt>しゅげい</rt></ruby>が<ruby>好<rt>す</rt></ruby>きだった<ruby>方<rt>かた</rt></ruby>や、<ruby>得意<rt>とくい</rt></ruby>・<ruby>不得意<rt>ふとくい</rt></ruby>を<ruby>把握<rt>はあく</rt></ruby>して<ruby>内容<rt>ないよう</rt></ruby>や<ruby>難易<rt>なんい</rt></ruby><ruby>度<rt>ど</rt></ruby>を<ruby>調整<rt>ちょうせい</rt></ruby>する。",
                "plain": "昔裁縫や手芸が好きだった方や、得意・不得意を把握して内容や難易度を調整する。",
            },
            {
                "key": "C",
                "html": "<ruby>本人<rt>ほんにん</rt></ruby>の<ruby>興味<rt>きょうみ</rt></ruby>は<ruby>聞<rt>き</rt></ruby>かず、<ruby>職員<rt>しょくいん</rt></ruby>が<ruby>作<rt>つく</rt></ruby>りたいものだけ<ruby>用意<rt>ようい</rt></ruby>する。",
                "plain": "本人の興味は聞かず、職員が作りたいものだけ用意する。",
            },
            {
                "key": "D",
                "html": "<ruby>視力<rt>しりょく</rt></ruby>が<ruby>低下<rt>ていか</rt></ruby>している<ruby>方<rt>かた</rt></ruby>にも、あえて<ruby>極小<rt>ごくしょう</rt></ruby>サイズの<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>を<ruby>配<rt>くば</rt></ruby>る。",
                "plain": "視力が低下している方にも、あえて極小サイズの折り紙を配る。",
            },
        ],
        "answer": ["B"],
        "explanation_html": "<ruby>過去<rt>かこ</rt></ruby>の<ruby>趣味<rt>しゅみ</rt></ruby>や<ruby>得意<rt>とくい</rt></ruby>・<ruby>不得意<rt>ふとくい</rt></ruby>を<ruby>事前<rt>じぜん</rt></ruby>に<ruby>把握<rt>はあく</rt></ruby>し、その<ruby>人<rt>ひと</rt></ruby>に<ruby>合<rt>あ</rt></ruby>わせて<ruby>調整<rt>ちょうせい</rt></ruby>することが<ruby>大切<rt>たいせつ</rt></ruby>です。",
    },
    {
        "id": "Q9",
        "type": "single",
        "question_html": (
            "<ruby>日本<rt>にほん</rt></ruby>の<ruby>季節<rt>きせつ</rt></ruby><ruby>行事<rt>ぎょうじ</rt></ruby>を<ruby>テーマ<rt>てーま</rt></ruby>に<ruby>介護<rt>かいご</rt></ruby><ruby>現場<rt>げんば</rt></ruby>で<ruby>創作<rt>そうさく</rt></ruby>を<ruby>行<rt>おこな</rt></ruby>うとき、"
            "<ruby>留学生<rt>りゅうがくせい</rt></ruby>の<ruby>視点<rt>してん</rt></ruby>を<ruby>活<rt>い</rt></ruby>かした<ruby>良<rt>よ</rt></ruby>いコミュニケーションはどれですか？"
        ),
        "question_plain": "日本の季節行事をテーマに介護現場で創作を行うとき、留学生の視点を活かした良いコミュニケーションはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "「<ruby>日本<rt>にほん</rt></ruby>の<ruby>行事<rt>ぎょうじ</rt></ruby>は<ruby>難<rt>むずか</rt></ruby>しいですね。<ruby>私<rt>わたし</rt></ruby>の<ruby>国<rt>くに</rt></ruby>にも<ruby>似<rt>に</rt></ruby>たお<ruby>祝<rt>いわ</rt></ruby>いがあります。お<ruby>正月<rt>しょうがつ</rt></ruby>はどんなことをしていましたか？」と<ruby>質問<rt>しつもん</rt></ruby>する。",
                "plain": "「日本の行事は難しいですね。私の国にも似たお祝いがあります。お正月はどんなことをしていましたか？」と質問する。",
            },
            {
                "key": "B",
                "html": "<ruby>日本<rt>にほん</rt></ruby>の<ruby>行事<rt>ぎょうじ</rt></ruby>を<ruby>覚<rt>おぼ</rt></ruby>えていないので、<ruby>話<rt>はなし</rt></ruby>しかけずに<ruby>黙<rt>だま</rt></ruby>っている。",
                "plain": "日本の行事を覚えていないので、話しかけずに黙っている。",
            },
            {
                "key": "C",
                "html": "「<ruby>日本<rt>にほん</rt></ruby>の<ruby>昔<rt>むかし</rt></ruby>の<ruby>行事<rt>ぎょうじ</rt></ruby>より、<ruby>私<rt>わたし</rt></ruby>の<ruby>国<rt>くに</rt></ruby>のほうが<ruby>良<rt>よ</rt></ruby>いです」と<ruby>伝<rt>つた</rt></ruby>える。",
                "plain": "「日本の昔の行事より、私の国のほうが良いです」と伝える。",
            },
            {
                "key": "D",
                "html": "<ruby>高齢<rt>こうれい</rt></ruby><ruby>者<rt>しゃ</rt></ruby>に<ruby>専門<rt>せんもん</rt></ruby><ruby>用語<rt>ようご</rt></ruby>だけで<ruby>長<rt>なが</rt></ruby>い<ruby>歴史<rt>れきし</rt></ruby>の<ruby>テスト<rt>てすと</rt></ruby>を<ruby>出<rt>だ</rt></ruby>す。",
                "plain": "高齢者に専門用語だけで長い歴史のテストを出す。",
            },
        ],
        "answer": ["A"],
        "explanation_html": "<ruby>日本<rt>にほん</rt></ruby>の<ruby>行事<rt>ぎょうじ</rt></ruby>への<ruby>関心<rt>かんしん</rt></ruby>と<ruby>母国<rt>ぼこく</rt></ruby>との<ruby>共通点<rt>きょうつうてん</rt></ruby>を<ruby>話題<rt>わだい</rt></ruby>にすることで、<ruby>高齢者<rt>こうれいしゃ</rt></ruby>も<ruby>喜<rt>よろこ</rt></ruby>んで<ruby>教<rt>おし</rt></ruby>えてくれます。",
    },
    {
        "id": "Q10",
        "type": "single",
        "question_html": (
            "<ruby>創作<rt>そうさく</rt></ruby>アクティビティを<ruby>終<rt>お</rt></ruby>えた<ruby>後<rt>あと</rt></ruby>の<ruby>振<rt>ふ</rt></ruby>り<ruby>返<rt>かえ</rt></ruby>り（PDCAサイクル）として、"
            "<ruby>最<rt>もっと</rt></ruby>も<ruby>適切<rt>てきせつ</rt></ruby>なものはどれですか？"
        ),
        "question_plain": "創作アクティビティを終えた後の振り返り（PDCAサイクル）として、最も適切なものはどれですか？",
        "options": [
            {
                "key": "A",
                "html": "<ruby>作品<rt>さくひん</rt></ruby>が<ruby>完成<rt>かんせい</rt></ruby>したら<ruby>記録<rt>きろく</rt></ruby>は<ruby>書<rt>か</rt></ruby>かず、<ruby>片付<rt>かたづ</rt></ruby>けだけして<ruby>終<rt>お</rt></ruby>わる。",
                "plain": "作品が完成したら記録は書かず、片付けだけして終わる。",
            },
            {
                "key": "B",
                "html": "<ruby>利用者<rt>りようしゃ</rt></ruby>の<ruby>表情<rt>ひょうじょう</rt></ruby>や「<ruby>難<rt>むずか</rt></ruby>しかった<ruby>工程<rt>こうてい</rt></ruby>」を<ruby>記録<rt>きろく</rt></ruby>し、<ruby>次回<rt>じかい</rt></ruby>は<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>のサイズや<ruby>手順<rt>てじゅん</rt></ruby>を<ruby>改善<rt>かいぜん</rt></ruby>する。",
                "plain": "利用者の表情や「難しかった工程」を記録し、次回は折り紙のサイズや手順を改善する。",
            },
            {
                "key": "C",
                "html": "うまく<ruby>折<rt>お</rt></ruby>れなかった<ruby>利用者<rt>りようしゃ</rt></ruby>の<ruby>名前<rt>なまえ</rt></ruby>だけを<ruby>壁<rt>かべ</rt></ruby>に<ruby>貼<rt>は</rt></ruby>り<ruby>出<rt>だ</rt></ruby>す。",
                "plain": "うまく折れなかった利用者の名前だけを壁に貼り出す。",
            },
            {
                "key": "D",
                "html": "<ruby>次回<rt>じかい</rt></ruby>も<ruby>同<rt>おな</rt></ruby>じ<ruby>失敗<rt>しっぱい</rt></ruby>を<ruby>繰<rt>く</rt></ruby>り<ruby>返<rt>かえ</rt></ruby>しても<ruby>計画<rt>けいかく</rt></ruby>は<ruby>変<rt>か</rt></ruby>えない。",
                "plain": "次回も同じ失敗を繰り返しても計画は変えない。",
            },
        ],
        "answer": ["B"],
        "explanation_html": "<ruby>実施後<rt>じっしご</rt></ruby>の<ruby>反応<rt>はんのう</rt></ruby>や<ruby>課題<rt>かだい</rt></ruby>を<ruby>記録<rt>きろく</rt></ruby>し、<ruby>次回<rt>じかい</rt></ruby>の<ruby>材料<rt>ざいりょう</rt></ruby>や<ruby>手順<rt>てじゅん</rt></ruby>に<ruby>活<rt>い</rt></ruby>かすのがPDCAサイクルです。",
    },
]

# ==============================================================================
# 留学生向け「やさしい日本語」用語集（全漢字上方ルビ）
# ==============================================================================
GLOSSARY = [
    {
        "keyword": "お正月 しょうがつ 1月 門松 年賀状 おせち",
        "term_html": "お<ruby>正月<rt>しょうがつ</rt></ruby>（1<ruby>月<rt>がつ</rt></ruby>）",
        "easy_html": "<ruby>新<rt>あたら</rt></ruby>しい<ruby>年<rt>とし</rt></ruby>を<ruby>祝<rt>いわ</rt></ruby>う<ruby>日本<rt>にほん</rt></ruby>の<ruby>大切<rt>たいせつ</rt></ruby>な<ruby>行事<rt>ぎょうじ</rt></ruby>。<ruby>門松<rt>かどまつ</rt></ruby>や<ruby>年賀状<rt>ねんがじょう</rt></ruby>、おせち<ruby>料理<rt>りょうり</rt></ruby>があります。",
        "care_html": "<ruby>干支<rt>えと</rt></ruby>の<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>や<ruby>書<rt>か</rt></ruby>き<ruby>初<rt>ぞ</rt></ruby>め（<ruby>習字<rt>しゅうじ</rt></ruby>）などが<ruby>人気<rt>にんき</rt></ruby>です。",
    },
    {
        "keyword": "七夕 たなばた 7月 笹 短冊 願い事",
        "term_html": "<ruby>七夕<rt>たなばた</rt></ruby>（7<ruby>月<rt>がつ</rt></ruby>7<ruby>日<rt>にち</rt></ruby>）",
        "easy_html": "<ruby>星<rt>ほし</rt></ruby>に<ruby>願<rt>ねが</rt></ruby>い<ruby>事<rt>ごと</rt></ruby>をする<ruby>夏<rt>なつ</rt></ruby>の<ruby>行事<rt>ぎょうじ</rt></ruby>。<ruby>短冊<rt>たんざく</rt></ruby>（<ruby>細長<rt>ほそなが</rt></ruby>い<ruby>紙<rt>かみ</rt></ruby>）に<ruby>願<rt>ねが</rt></ruby>いを<ruby>書<rt>か</rt></ruby>いて<ruby>笹<rt>ささ</rt></ruby>に<ruby>飾<rt>かざ</rt></ruby>ります。",
        "care_html": "<ruby>天<rt>あま</rt></ruby>の<ruby>川<rt>がわ</rt></ruby>の<ruby>壁面<rt>へきめん</rt></ruby><ruby>装飾<rt>そうしょく</rt></ruby>や、<ruby>短冊<rt>たんざく</rt></ruby>づくりが<ruby>定番<rt>ていばん</rt></ruby>です。",
    },
    {
        "keyword": "敬老の日 けいろうのひ 9月 長寿 お祝い",
        "term_html": "<ruby>敬老<rt>けいろう</rt></ruby>の<ruby>日<rt>ひ</rt></ruby>（9<ruby>月<rt>がつ</rt></ruby>）",
        "easy_html": "<ruby>お年寄<rt>としよ</rt></ruby>りに「ありがとう」「これからも<ruby>元気<rt>げんき</rt></ruby>でいてください」と<ruby>伝<rt>つた</rt></ruby>える<ruby>日<rt>ひ</rt></ruby>。",
        "care_html": "<ruby>メッセージカード<rt>めっせーじかーど</rt></ruby>や<ruby>花<rt>はな</rt></ruby>の<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>をプレゼントすると<ruby>喜<rt>よろこ</rt></ruby>ばれます。",
    },
    {
        "keyword": "ラマダン だんじき 断食月 文化的背景 配慮",
        "term_html": "ラマダン（<ruby>断食月<rt>だんじきづき</rt></ruby>）への<ruby>配慮<rt>はいりょ</rt></ruby>",
        "easy_html": "<ruby>日中<rt>にっちゅう</rt></ruby>に<ruby>食<rt>た</rt></ruby>べたり<ruby>飲<rt>の</rt></ruby>んだりしない<ruby>大切<rt>たいせつ</rt></ruby>な<ruby>宗教<rt>しゅうきょう</rt></ruby><ruby>行事<rt>ぎょうじ</rt></ruby>の<ruby>期間<rt>きかん</rt></ruby>。",
        "care_html": "<ruby>体調<rt>たいちょう</rt></ruby>や<ruby>体力<rt>たいりょく</rt></ruby>に<ruby>配慮<rt>はいりょ</rt></ruby>し、<ruby>座<rt>すわ</rt></ruby>ってできる<ruby>活動<rt>かつどう</rt></ruby>にするなど<ruby>活動量<rt>かつどうりょう</rt></ruby>を<ruby>調整<rt>ちょうせい</rt></ruby>します。",
    },
    {
        "keyword": "自己肯定感 じここうていかん 達成感 たっせいかん 役割",
        "term_html": "<ruby>自己肯定感<rt>じここうていかん</rt></ruby>・<ruby>達成感<rt>たっせいかん</rt></ruby>",
        "easy_html": "「<ruby>自分<rt>じぶん</rt></ruby>にもできる！」「<ruby>役<rt>やく</rt></ruby>に<ruby>立<rt>た</rt></ruby>ててうれしい！」と<ruby>思<rt>おも</rt></ruby>える<ruby>気持<rt>きも</rt></ruby>ち。",
        "care_html": "<ruby>作品<rt>さくひん</rt></ruby>を<ruby>壁<rt>かべ</rt></ruby>に<ruby>飾<rt>かざ</rt></ruby>ったり<ruby>褒<rt>ほ</rt></ruby>めたりすることで、<ruby>生<rt>い</rt></ruby>きる<ruby>意欲<rt>いよく</rt></ruby>につながります。",
    },
    {
        "keyword": "壁面装飾 へきめんそうしょく ちぎり絵 役割分担",
        "term_html": "<ruby>壁面<rt>へきめん</rt></ruby><ruby>装飾<rt>そうしょく</rt></ruby>・ちぎり<ruby>絵<rt>え</rt></ruby>",
        "easy_html": "<ruby>季節<rt>きせつ</rt></ruby>の<ruby>絵<rt>え</rt></ruby>や<ruby>飾<rt>かざ</rt></ruby>りを<ruby>作<rt>つく</rt></ruby>って、<ruby>部屋<rt>へや</rt></ruby>の<ruby>壁<rt>かべ</rt></ruby>をきれいにすること。",
        "care_html": "<ruby>紙<rt>かみ</rt></ruby>をちぎる・<ruby>貼<rt>は</rt></ruby>るなど<ruby>役割<rt>やくわり</rt></ruby>を<ruby>分担<rt>ぶんたん</rt></ruby>すると、<ruby>自然<rt>しぜん</rt></ruby>な<ruby>交流<rt>こうりゅう</rt></ruby>が<ruby>生<rt>う</rt></ruby>まれます。",
    },
]

# ==============================================================================
# セッション状態初期化（ページ間移動で絶対リセットされない永続ストア）
# ==============================================================================
PERSISTENT_DEFAULTS = {
    "saved_class_choice": None,
    "saved_other_class": "",
    "saved_group_no": "個人ワーク",
    "saved_student_id": "",
    "saved_student_name": "",
    "saved_ws_season": "",
    "saved_ws_craft": "",
    "saved_ws_safety_checks": [],
    "saved_ws_voice": "",
    "saved_refl_good": "",
    "saved_refl_next": "",
    "saved_glossary_kw": "",
}
for q in QUESTIONS:
    if q["type"] == "single":
        PERSISTENT_DEFAULTS[f"saved_ans_{q['id']}"] = None
    else:
        for opt_k in ["A", "B", "C", "D"]:
            PERSISTENT_DEFAULTS[f"saved_ans_{q['id']}_{opt_k}"] = False

for sk, dv in PERSISTENT_DEFAULTS.items():
    if sk not in st.session_state:
        st.session_state[sk] = dv

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "tab1"

if "restore_msg" not in st.session_state:
    st.session_state.restore_msg = None


def sync_back(widget_key: str, saved_key: str) -> None:
    if widget_key in st.session_state:
        st.session_state[saved_key] = st.session_state[widget_key]


def snapshot_all_visible() -> None:
    """現在画面に表示されているウィジェット値を永続ストアへ即時退避"""
    pairs = [
        ("class_choice", "saved_class_choice"),
        ("other_class", "saved_other_class"),
        ("group_no", "saved_group_no"),
        ("student_id", "saved_student_id"),
        ("student_name", "saved_student_name"),
        ("ws_season", "saved_ws_season"),
        ("ws_craft", "saved_ws_craft"),
        ("ws_safety_checks", "saved_ws_safety_checks"),
        ("ws_voice", "saved_ws_voice"),
        ("refl_good", "saved_refl_good"),
        ("refl_next", "saved_refl_next"),
        ("glossary_kw", "saved_glossary_kw"),
    ]
    for q in QUESTIONS:
        if q["type"] == "single":
            pairs.append((f"ans_{q['id']}", f"saved_ans_{q['id']}"))
        else:
            for opt_k in ["A", "B", "C", "D"]:
                pairs.append((f"ans_{q['id']}_{opt_k}", f"saved_ans_{q['id']}_{opt_k}"))
    for wk, sk in pairs:
        if wk in st.session_state:
            st.session_state[sk] = st.session_state[wk]


def switch_tab(target_tab: str) -> None:
    snapshot_all_visible()
    st.session_state.active_tab = target_tab


def ensure_widget_state(widget_key: str, saved_key: str) -> None:
    """非表示だったウィジェットが再生成される直前のみ永続ストアから復元"""
    if widget_key not in st.session_state:
        st.session_state[widget_key] = st.session_state[saved_key]


def apply_draft_to_state(draft: dict) -> None:
    if not isinstance(draft, dict):
        return
    if draft.get("class_choice") in CLASS_OPTIONS:
        st.session_state["saved_class_choice"] = draft["class_choice"]
        st.session_state["class_choice"] = draft["class_choice"]
    if draft.get("other_class") is not None:
        st.session_state["saved_other_class"] = draft["other_class"]
        if "other_class" in st.session_state:
            st.session_state["other_class"] = draft["other_class"]
    if draft.get("group_no") in GROUP_OPTIONS:
        st.session_state["saved_group_no"] = draft["group_no"]
        st.session_state["group_no"] = draft["group_no"]
    if draft.get("student_id") is not None:
        st.session_state["saved_student_id"] = draft["student_id"]
        st.session_state["student_id"] = draft["student_id"]
    if draft.get("student_name") is not None:
        st.session_state["saved_student_name"] = draft["student_name"]
        st.session_state["student_name"] = draft["student_name"]

    for k in ["ws_season", "ws_craft", "ws_safety_checks", "ws_voice", "refl_good", "refl_next"]:
        if k in draft:
            st.session_state[f"saved_{k}"] = draft[k]
            if k in st.session_state:
                st.session_state[k] = draft[k]

    for q in QUESTIONS:
        qk = f"ans_{q['id']}"
        if q["type"] == "single" and qk in draft:
            st.session_state[f"saved_{qk}"] = draft[qk]
            if qk in st.session_state:
                st.session_state[qk] = draft[qk]
        elif q["type"] == "multi":
            for opt_k in ["A", "B", "C", "D"]:
                mk = f"ans_{q['id']}_{opt_k}"
                if mk in draft:
                    st.session_state[f"saved_{mk}"] = draft[mk]
                    if mk in st.session_state:
                        st.session_state[mk] = draft[mk]


def decode_ls_payload(b64_str: str) -> dict | None:
    try:
        padded = b64_str + "=" * (-len(b64_str) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8")
        return json.loads(raw)
    except Exception:
        return None


if "ls_restore" in st.query_params:
    _ls_val = st.query_params.get("ls_restore", "")
    _ls_draft = decode_ls_payload(_ls_val) if _ls_val else None
    if _ls_draft:
        apply_draft_to_state(_ls_draft)
        _saved_at = _ls_draft.get("saved_at", "")
        st.session_state.restore_msg = (
            "success",
            f"ブラウザの ほぞんデータから じどうふくげん しました（ほぞん じこく：{_saved_at}）",
        )
    st.session_state["ls_checked"] = True
    try:
        del st.query_params["ls_restore"]
    except Exception:
        pass
elif "ls_checked" not in st.session_state:
    st.session_state["ls_checked"] = True
    components.html(
        f"""
        <script>
        try {{
            const raw = window.parent.localStorage.getItem({json.dumps(LS_LATEST_KEY)});
            if (raw && raw.length > 2) {{
                const b64 = btoa(unescape(encodeURIComponent(raw)))
                    .replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
                if (b64.length < 3800) {{
                    const url = new URL(window.parent.location.href);
                    if (!url.searchParams.has('ls_restore')) {{
                        url.searchParams.set('ls_restore', b64);
                        window.parent.location.replace(url.toString());
                    }}
                }}
            }}
        }} catch (e) {{}}
        </script>
        """,
        height=0,
    )


def restore_draft_callback() -> None:
    """ウィジェット生成前のコールバックで安全にデータ復元（エラー防止）"""
    snapshot_all_visible()
    sid = st.session_state.get("saved_student_id", "")
    draft = load_draft(sid)
    if not draft:
        clean_sid = sanitize_id(sid)
        if clean_sid:
            st.session_state["ls_manual_restore_sid"] = clean_sid
            st.session_state.restore_msg = ("warning", "サーバーに ほぞんデータが ないため、ブラウザ（このたんまつ）の データを かくにんしています。")
        else:
            st.session_state.restore_msg = ("warning", "学籍番号（がくせきばんごう）を にゅうりょく してから おしてください。")
        return

    apply_draft_to_state(draft)
    st.session_state.restore_msg = (
        "success",
        f"ふくげん しました（ほぞん じこく：{draft.get('saved_at', '')}）",
    )


# ==============================================================================
# タイトルヘッダー
# ==============================================================================
st.markdown(
    """
    <div class="hero-card">
        <h2 style="margin:0;">🎋 <ruby>第<rt>だい</rt></ruby>9<ruby>回<rt>かい</rt></ruby> <ruby>創作的<rt>そうさくてき</rt></ruby>アクティビティと<ruby>日本<rt>にほん</rt></ruby>の<ruby>季節<rt>きせつ</rt></ruby><ruby>行事<rt>ぎょうじ</rt></ruby></h2>
        <p style="margin:0.35rem 0 0 0;">
            <ruby>介護福祉士<rt>かいごふくしし</rt></ruby><ruby>養成<rt>ようせい</rt></ruby><ruby>課程<rt>かてい</rt></ruby> 1<ruby>年次<rt>ねんじ</rt></ruby> ｜
            お<ruby>正月<rt>しょうがつ</rt></ruby>・<ruby>七夕<rt>たなばた</rt></ruby>・<ruby>敬老<rt>けいろう</rt></ruby>の<ruby>日<rt>ひ</rt></ruby> ＆ <ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>・<ruby>壁面<rt>へきめん</rt></ruby><ruby>装飾<rt>そうしょく</rt></ruby> ワーク・<ruby>確認<rt>かくにん</rt></ruby>テスト
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# 学生基本情報＆データ保護（自動保存・復元）
# ==============================================================================
st.markdown(
    "### 👤 <ruby>学生<rt>がくせい</rt></ruby><ruby>基本<rt>きほん</rt></ruby><ruby>情報<rt>じょうほう</rt></ruby>（<ruby>自動<rt>じどう</rt></ruby><ruby>保存<rt>ほぞん</rt></ruby>・<ruby>復元<rt>ふくげん</rt></ruby>）",
    unsafe_allow_html=True,
)

col_s1, col_s2, col_s3, col_s4 = st.columns([1.2, 1.1, 1.2, 1.2])

with col_s1:
    st.markdown("**<ruby>クラス<rt>くらす</rt></ruby><ruby>名<rt>めい</rt></ruby>（<ruby>必須<rt>ひっす</rt></ruby>）**", unsafe_allow_html=True)
    ensure_widget_state("class_choice", "saved_class_choice")
    class_choice = st.selectbox(
        "くらすめい",
        CLASS_OPTIONS,
        placeholder="えらんでください",
        key="class_choice",
        on_change=sync_back,
        args=("class_choice", "saved_class_choice"),
        label_visibility="collapsed",
    )
    other_class = ""
    if class_choice == "その他":
        ensure_widget_state("other_class", "saved_other_class")
        other_class = st.text_input(
            "そのた くらすめい",
            placeholder="例：26C",
            key="other_class",
            on_change=sync_back,
            args=("other_class", "saved_other_class"),
            label_visibility="collapsed",
        )
    class_name = other_class.strip() if class_choice == "その他" else (class_choice or "")

with col_s2:
    st.markdown(
        "**グループ<ruby>番号<rt>ばんごう</rt></ruby>**（<ruby>個人<rt>こじん</rt></ruby>／1〜8<ruby>班<rt>はん</rt></ruby>・その<ruby>他<rt>た</rt></ruby>）",
        unsafe_allow_html=True,
    )
    ensure_widget_state("group_no", "saved_group_no")
    group_no = st.selectbox(
        "ぐるーぷばんごう",
        GROUP_OPTIONS,
        key="group_no",
        on_change=sync_back,
        args=("group_no", "saved_group_no"),
        label_visibility="collapsed",
    )

with col_s3:
    st.markdown("**<ruby>学籍番号<rt>がくせきばんごう</rt></ruby>（<ruby>必須<rt>ひっす</rt></ruby>）**", unsafe_allow_html=True)
    ensure_widget_state("student_id", "saved_student_id")
    student_id = st.text_input(
        "がくせきばんごう",
        placeholder="9269xxxx",
        key="student_id",
        on_change=sync_back,
        args=("student_id", "saved_student_id"),
        label_visibility="collapsed",
    )

with col_s4:
    st.markdown("**<ruby>氏名<rt>しめい</rt></ruby>（<ruby>必須<rt>ひっす</rt></ruby>）**", unsafe_allow_html=True)
    ensure_widget_state("student_name", "saved_student_name")
    student_name = st.text_input(
        "しめい",
        placeholder="ニックネーム",
        key="student_name",
        on_change=sync_back,
        args=("student_name", "saved_student_name"),
        label_visibility="collapsed",
    )

# 復元ボタン＆自動保存ステータス
col_r1, col_r2 = st.columns([1.4, 2.6])
with col_r1:
    st.button(
        "🔄 ほぞんした データを ふくげんする",
        use_container_width=True,
        on_click=restore_draft_callback,
    )
    if st.session_state.restore_msg:
        m_type, m_text = st.session_state.restore_msg
        if m_type == "success":
            st.success(m_text)
        else:
            st.warning(m_text)
        st.session_state.restore_msg = None

    if st.session_state.get("ls_manual_restore_sid"):
        _m_sid = st.session_state.pop("ls_manual_restore_sid")
        components.html(
            f"""
            <script>
            try {{
                const raw = window.parent.localStorage.getItem({json.dumps(LS_PREFIX)} + {json.dumps(_m_sid)});
                if (raw && raw.length > 2) {{
                    const b64 = btoa(unescape(encodeURIComponent(raw)))
                        .replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
                    if (b64.length < 3800) {{
                        const url = new URL(window.parent.location.href);
                        url.searchParams.set('ls_restore', b64);
                        window.parent.location.replace(url.toString());
                    }}
                }}
            }} catch (e) {{}}
            </script>
            """,
            height=0,
        )

with col_r2:
    if sanitize_id(student_id):
        st.markdown(
            f"<div style='padding-top:0.45rem; line-height:2.0;'>💾 <ruby>学籍番号<rt>がくせきばんごう</rt></ruby> <code>{sanitize_id(student_id)}</code> で<ruby>入力<rt>にゅうりょく</rt></ruby><ruby>内容<rt>ないよう</rt></ruby>を<ruby>自動<rt>じどう</rt></ruby><ruby>保存<rt>ほぞん</rt></ruby>します。</div>",
            unsafe_allow_html=True,
        )

st.divider()

# ==============================================================================
# 4つのセクション切り替えナビゲーション
# ==============================================================================
nav1, nav2, nav3, nav4 = st.columns(4)
with nav1:
    st.button(
        "① こうぎ・ワークシート",
        use_container_width=True,
        type="primary" if st.session_state.active_tab == "tab1" else "secondary",
        on_click=switch_tab,
        args=("tab1",),
    )
with nav2:
    st.button(
        "② かくにんテスト（10もん）",
        use_container_width=True,
        type="primary" if st.session_state.active_tab == "tab2" else "secondary",
        on_click=switch_tab,
        args=("tab2",),
    )
with nav3:
    st.button(
        "③ ふりかえり・ていしゅつ",
        use_container_width=True,
        type="primary" if st.session_state.active_tab == "tab3" else "secondary",
        on_click=switch_tab,
        args=("tab3",),
    )
with nav4:
    st.button(
        "④ やさしいにほんご ようごしゅう",
        use_container_width=True,
        type="primary" if st.session_state.active_tab == "tab4" else "secondary",
        on_click=switch_tab,
        args=("tab4",),
    )

st.write("")

# ==============================================================================
# ① 講義・ワークシート
# ==============================================================================
if st.session_state.active_tab == "tab1":
    st.markdown(
        "### 📖 ① <ruby>講義<rt>こうぎ</rt></ruby>・<ruby>演習<rt>えんしゅう</rt></ruby>ワークシート",
        unsafe_allow_html=True,
    )

    c_w1, c_w2 = st.columns(2)
    with c_w1:
        st.markdown(
            "**1. <ruby>日本<rt>にほん</rt></ruby>の<ruby>季節<rt>きせつ</rt></ruby><ruby>行事<rt>ぎょうじ</rt></ruby>・<ruby>母国<rt>ぼこく</rt></ruby>との<ruby>共通点<rt>きょうつうてん</rt></ruby>メモ（<ruby>必須<rt>ひっす</rt></ruby>）**",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<small>お<ruby>正月<rt>しょうがつ</rt></ruby>・<ruby>七夕<rt>たなばた</rt></ruby>・<ruby>敬老<rt>けいろう</rt></ruby>の<ruby>日<rt>ひ</rt></ruby>などで<ruby>学<rt>まな</rt></ruby>んだことや、<ruby>母国<rt>ぼこく</rt></ruby>の<ruby>行事<rt>ぎょうじ</rt></ruby>との<ruby>共通点<rt>きょうつうてん</rt></ruby>を<ruby>書<rt>か</rt></ruby>きましょう。</small>",
            unsafe_allow_html=True,
        )
        ensure_widget_state("ws_season", "saved_ws_season")
        st.text_area(
            "きせつぎょうじめも",
            height=100,
            key="ws_season",
            on_change=sync_back,
            args=("ws_season", "saved_ws_season"),
            label_visibility="collapsed",
        )

        st.markdown(
            "**2. <ruby>創作<rt>そうさく</rt></ruby><ruby>作品<rt>さくひん</rt></ruby>（<ruby>折<rt>お</rt></ruby>り<ruby>紙<rt>がみ</rt></ruby>・<ruby>壁面<rt>へきめん</rt></ruby><ruby>装飾<rt>そうしょく</rt></ruby>）と<ruby>役割<rt>やくわり</rt></ruby><ruby>分担<rt>ぶんたん</rt></ruby>の<ruby>工夫<rt>くふう</rt></ruby>（<ruby>必須<rt>ひっす</rt></ruby>）**",
            unsafe_allow_html=True,
        )
        ensure_widget_state("ws_craft", "saved_ws_craft")
        st.text_area(
            "そうさくくふう",
            height=95,
            key="ws_craft",
            on_change=sync_back,
            args=("ws_craft", "saved_ws_craft"),
            label_visibility="collapsed",
        )

    with c_w2:
        st.markdown(
            "**3. <ruby>安全<rt>あんぜん</rt></ruby>・<ruby>文化<rt>ぶんか</rt></ruby>・<ruby>体調<rt>たいちょう</rt></ruby>への<ruby>配慮<rt>はいりょ</rt></ruby>チェック（<ruby>複数<rt>ふくすう</rt></ruby><ruby>選択<rt>せんたく</rt></ruby>）**",
            unsafe_allow_html=True,
        )
        ensure_widget_state("ws_safety_checks", "saved_ws_safety_checks")
        st.multiselect(
            "あんぜんちぇっく",
            SAFETY_OPTIONS,
            key="ws_safety_checks",
            on_change=sync_back,
            args=("ws_safety_checks", "saved_ws_safety_checks"),
            label_visibility="collapsed",
        )

        st.markdown(
            "**4. やさしい<ruby>日本語<rt>にほんご</rt></ruby>での<ruby>声<rt>こえ</rt></ruby>かけフレーズ（<ruby>必須<rt>ひっす</rt></ruby>）**",
            unsafe_allow_html=True,
        )
        ensure_widget_state("ws_voice", "saved_ws_voice")
        st.text_area(
            "こえかけふれーず",
            height=100,
            key="ws_voice",
            on_change=sync_back,
            args=("ws_voice", "saved_ws_voice"),
            label_visibility="collapsed",
        )

# ==============================================================================
# ② 確認テスト（10問）
# ==============================================================================
elif st.session_state.active_tab == "tab2":
    st.markdown(
        "### 📋 ② <ruby>確認<rt>かくにん</rt></ruby>テスト（<ruby>全<rt>ぜん</rt></ruby>10<ruby>問<rt>もん</rt></ruby>）",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='line-height:2.1;'>すべての<ruby>問題<rt>もんだい</rt></ruby>に<ruby>答<rt>こた</rt></ruby>えたら、<strong>「③ ふりかえり・ていしゅつ」</strong>へ<ruby>進<rt>すす</rt></ruby>んでください。</p>",
        unsafe_allow_html=True,
    )

    for q in QUESTIONS:
        options_html = "".join(
            f'<div class="opt-item"><strong>{opt["key"]}.</strong> {opt["html"]}</div>'
            for opt in q["options"]
        )
        st.markdown(
            f"""
            <div class="section-card">
                <strong>【{q['id']}】</strong> {q['question_html']}
                <div style="margin-top:0.5rem;">{options_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if q["type"] == "single":
            st.markdown(
                f"<small>▼ <strong>{q['id']}</strong> の<ruby>答<rt>こた</rt></ruby>えを<strong>1つ</strong><ruby>選<rt>えら</rt></ruby>んでください</small>",
                unsafe_allow_html=True,
            )
            wk = f"ans_{q['id']}"
            sk = f"saved_ans_{q['id']}"
            ensure_widget_state(wk, sk)
            st.radio(
                f"{q['id']}_radio",
                ["A", "B", "C", "D"],
                horizontal=True,
                key=wk,
                on_change=sync_back,
                args=(wk, sk),
                label_visibility="collapsed",
            )
        else:
            st.markdown(
                f"<small>▼ <strong>{q['id']}</strong> の<ruby>答<rt>こた</rt></ruby>えを<strong>すべて</strong><ruby>選<rt>えら</rt></ruby>んでください</small>",
                unsafe_allow_html=True,
            )
            cols = st.columns(4)
            for c_idx, opt_key in enumerate(["A", "B", "C", "D"]):
                with cols[c_idx]:
                    wk = f"ans_{q['id']}_{opt_key}"
                    sk = f"saved_ans_{q['id']}_{opt_key}"
                    ensure_widget_state(wk, sk)
                    st.checkbox(
                        opt_key,
                        key=wk,
                        on_change=sync_back,
                        args=(wk, sk),
                    )

# ==============================================================================
# ③ 振り返り問題・提出
# ==============================================================================
elif st.session_state.active_tab == "tab3":
    st.markdown(
        "### ✍️ ③ <ruby>振<rt>ふ</rt></ruby>り<ruby>返<rt>かえ</rt></ruby>り<ruby>問題<rt>もんだい</rt></ruby>・<ruby>提出<rt>ていしゅつ</rt></ruby>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "**1. <ruby>今日<rt>きょう</rt></ruby>の<ruby>創作<rt>そうさく</rt></ruby><ruby>演習<rt>えんしゅう</rt></ruby>で「よくできた点」や「<ruby>自己肯定感<rt>じここうていかん</rt></ruby>を<ruby>高<rt>たか</rt></ruby>めるコツ」（<ruby>必須<rt>ひっす</rt></ruby>）**",
        unsafe_allow_html=True,
    )
    ensure_widget_state("refl_good", "saved_refl_good")
    st.text_area(
        "ふりかえり1",
        height=100,
        key="refl_good",
        on_change=sync_back,
        args=("refl_good", "saved_refl_good"),
        label_visibility="collapsed",
    )

    st.markdown(
        "**2. <ruby>文化的<rt>ぶんかてき</rt></ruby><ruby>配慮<rt>はいりょ</rt></ruby>（ラマダン<ruby>等<rt>とう</rt></ruby>）や<ruby>次回<rt>じかい</rt></ruby>（PDCA）に<ruby>向<rt>む</rt></ruby>けた<ruby>改善点<rt>かいぜんてん</rt></ruby>（<ruby>必須<rt>ひっす</rt></ruby>）**",
        unsafe_allow_html=True,
    )
    ensure_widget_state("refl_next", "saved_refl_next")
    st.text_area(
        "ふりかえり2",
        height=100,
        key="refl_next",
        on_change=sync_back,
        args=("refl_next", "saved_refl_next"),
        label_visibility="collapsed",
    )

    st.divider()

    # 未入力項目の厳格チェック
    missing_items = []
    if not class_name:
        missing_items.append("<ruby>クラス<rt>くらす</rt></ruby><ruby>名<rt>めい</rt></ruby>")
    if not st.session_state.get("saved_student_id", "").strip():
        missing_items.append("<ruby>学籍番号<rt>がくせきばんごう</rt></ruby>")
    if not st.session_state.get("saved_student_name", "").strip():
        missing_items.append("<ruby>氏名<rt>しめい</rt></ruby>")

    ws_season_val = st.session_state.get("saved_ws_season", "").strip()
    ws_craft_val = st.session_state.get("saved_ws_craft", "").strip()
    ws_voice_val = st.session_state.get("saved_ws_voice", "").strip()
    if not (ws_season_val and ws_craft_val and ws_voice_val):
        missing_items.append("① ワークシート（<ruby>行事<rt>ぎょうじ</rt></ruby>メモ・<ruby>創作<rt>そうさく</rt></ruby><ruby>工夫<rt>くふう</rt></ruby>・<ruby>声<rt>こえ</rt></ruby>かけ）")

    unanswered_qs = []
    current_answers = {}
    for q in QUESTIONS:
        if q["type"] == "single":
            v = st.session_state.get(f"saved_ans_{q['id']}")
            current_answers[q["id"]] = [v] if v else []
        else:
            current_answers[q["id"]] = [
                k for k in ["A", "B", "C", "D"] if st.session_state.get(f"saved_ans_{q['id']}_{k}", False)
            ]
        if not current_answers[q["id"]]:
            unanswered_qs.append(q["id"])
    if unanswered_qs:
        missing_items.append(f"② <ruby>確認<rt>かくにん</rt></ruby>テスト<ruby>未解答<rt>みかいとう</rt></ruby>（{', '.join(unanswered_qs)}）")

    refl_good_val = st.session_state.get("saved_refl_good", "").strip()
    refl_next_val = st.session_state.get("saved_refl_next", "").strip()
    if not (refl_good_val and refl_next_val):
        missing_items.append("③ <ruby>振<rt>ふ</rt></ruby>り<ruby>返<rt>かえ</rt></ruby>り<ruby>問題<rt>もんだい</rt></ruby>")

    if missing_items:
        bullets = "".join(f"<li>{item}</li>" for item in missing_items)
        st.markdown(
            f"""
            <div class="error-box">
                <strong>⚠️ <ruby>未入力<rt>みにゅうりょく</rt></ruby>の<ruby>項目<rt>こうもく</rt></ruby>があります（<ruby>赤枠<rt>あかわく</rt></ruby><ruby>警告<rt>けいこく</rt></ruby>）</strong>
                <p style="margin:0.3rem 0;">すべて<ruby>入力<rt>にゅうりょく</rt></ruby>すると、<ruby>提出用<rt>ていしゅつよう</rt></ruby>テキストとダウンロードボタンが<ruby>有効<rt>ゆうこう</rt></ruby>になります。</p>
                <ul style="margin:0.2rem 0 0 1.2rem;">{bullets}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        score = 0
        test_lines = []
        results_detail = []
        for q in QUESTIONS:
            u_ans = sorted(current_answers[q["id"]])
            c_ans = sorted(q["answer"])
            is_ok = u_ans == c_ans
            if is_ok:
                score += 10
            results_detail.append((q, u_ans, c_ans, is_ok))
            opt_map = {o["key"]: o["plain"] for o in q["options"]}
            chosen = " / ".join(f"{k}:{opt_map[k]}" for k in u_ans)
            test_lines.append(f"[{q['id']}] {'○ 正解' if is_ok else '× 不正解'} | 選択: {', '.join(u_ans)} ({chosen})")

        safety_list = st.session_state.get("saved_ws_safety_checks", [])
        _now_jst = datetime.now(JST)
        submit_dt_str = _now_jst.strftime("%Y-%m-%d %H:%M:%S (JST)")
        submit_ts = _now_jst.strftime("%Y%m%d_%H%M%S")
        report_lines = [
            "==================================================",
            "第9回 創作的アクティビティと日本の季節行事 演習・確認テスト提出",
            "==================================================",
            f"提出日時: {submit_dt_str}",
            f"クラス名: {class_name}",
            f"グループ番号: {st.session_state.get('saved_group_no', '個人ワーク')}",
            f"学籍番号: {st.session_state.get('saved_student_id', '').strip()}",
            f"氏名: {st.session_state.get('saved_student_name', '').strip()}",
            f"確認テストスコア: {score} / 100 点",
            "",
            "【1. ワークシート記録】",
            f"・季節行事・母国との共通点メモ: {ws_season_val}",
            f"・創作作品と役割分担の工夫: {ws_craft_val}",
            f"・安全・文化配慮チェック: {', '.join(safety_list) if safety_list else '未選択'}",
            f"・やさしい日本語の声かけ: {ws_voice_val}",
            "",
            "【2. 確認テスト結果】",
            *test_lines,
            "",
            "【3. 振り返り】",
            f"・よくできた点/コツ: {refl_good_val}",
            f"・文化的配慮/次回(PDCA)への改善点: {refl_next_val}",
            "==================================================",
        ]
        report_text = "\n".join(report_lines)

        st.markdown(
            f"""
            <div class="success-box">
                <h4 style="margin:0;">🎉 <ruby>提出<rt>ていしゅつ</rt></ruby><ruby>準備<rt>じゅんび</rt></ruby><ruby>完了<rt>かんりょう</rt></ruby>！（<ruby>確認<rt>かくにん</rt></ruby>テスト：{score} / 100 <ruby>点<rt>てん</rt></ruby>）</h4>
                <p style="margin:0.3rem 0 0 0;">
                    <ruby>下<rt>した</rt></ruby>のボタンからテキストをコピー、または TXT ダウンロードして Google Classroom に<ruby>提出<rt>ていしゅつ</rt></ruby>してください。
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b1, b2, b3 = st.columns(3)
        with b1:
            escaped_js = json.dumps(report_text).replace("</", "<\\/")
            components.html(
                f"""
                <button id="copyBtn" onclick="copyReport()" style="
                    width: 100%;
                    padding: 0.6rem 1rem;
                    background-color: #1d4ed8;
                    color: #ffffff;
                    border: none;
                    border-radius: 8px;
                    font-size: 0.95rem;
                    font-weight: 700;
                    cursor: pointer;
                ">📋 ていしゅつよう テキストを コピー</button>
                <script>
                const reportText = {escaped_js};
                function copyReport() {{
                    const btn = document.getElementById('copyBtn');
                    if (navigator.clipboard && navigator.clipboard.writeText) {{
                        navigator.clipboard.writeText(reportText).then(() => {{
                            btn.innerText = '✅ コピーしました！';
                            btn.style.backgroundColor = '#16a34a';
                        }}).catch(() => fallbackCopy(btn));
                    }} else {{
                        fallbackCopy(btn);
                    }}
                }}
                function fallbackCopy(btn) {{
                    const ta = document.createElement('textarea');
                    ta.value = reportText;
                    ta.style.position = 'fixed';
                    ta.style.left = '-9999px';
                    document.body.appendChild(ta);
                    ta.select();
                    try {{
                        document.execCommand('copy');
                        btn.innerText = '✅ コピーしました！';
                        btn.style.backgroundColor = '#16a34a';
                    }} catch (e) {{}}
                    document.body.removeChild(ta);
                }}
                </script>
                """,
                height=52,
            )
        with b2:
            safe_id_fn = sanitize_id(st.session_state.get("saved_student_id", "")) or "student"
            raw_name = st.session_state.get("saved_student_name", "").strip()
            safe_name_fn = re.sub(r'[\\/:*?"<>|\s]+', '_', raw_name).strip('_') or "noname"
            st.download_button(
                label="💾TXTダウンロード",
                data=report_text.encode("utf-8"),
                file_name=f"session9_{submit_ts}_{safe_id_fn}_{safe_name_fn}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with b3:
            st.link_button(
                label="🏫Google Classroomを ひらく",
                url="https://classroom.google.com/",
                use_container_width=True,
            )

        st.markdown(
            "<p style='line-height:2.0;'><small>※ コピーできない<ruby>場合<rt>ばあい</rt></ruby>は、<ruby>下<rt>した</rt></ruby>の<ruby>枠<rt>わく</rt></ruby>の<ruby>右上<rt>みぎうえ</rt></ruby>にあるコピーアイコンからもコピーできます。</small></p>",
            unsafe_allow_html=True,
        )
        st.code(report_text, language=None)

        with st.expander("📖 かくにんテストの かいとう・かいせつ を みる"):
            for q, u_ans, c_ans, is_ok in results_detail:
                bg = "#f0fdf4" if is_ok else "#fef2f2"
                bd = "#16a34a" if is_ok else "#dc2626"
                mark = "⭕ <ruby>正解<rt>せいかい</rt></ruby>" if is_ok else "❌ <ruby>不正解<rt>ふせいかい</rt></ruby>"
                st.markdown(
                    f"""
                    <div style="background-color:{bg}; border-left:5px solid {bd}; padding:0.7rem 1rem; border-radius:6px; margin-bottom:0.5rem; line-height:2.15;">
                        <strong>{q['id']}：{mark}</strong>（あなたの<ruby>回答<rt>かいとう</rt></ruby>：{', '.join(u_ans)} ／ <ruby>正答<rt>せいとう</rt></ruby>：{', '.join(c_ans)}）<br>
                        {q['explanation_html']}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

# ==============================================================================
# ④ 留学生向け「やさしい日本語」用語集（キーワード検索機能付き）
# ==============================================================================
elif st.session_state.active_tab == "tab4":
    st.markdown(
        "### 📚 ④ <ruby>留学生<rt>りゅうがくせい</rt></ruby><ruby>向<rt>む</rt></ruby>け「やさしい<ruby>日本語<rt>にほんご</rt></ruby>」<ruby>用語集<rt>ようごしゅう</rt></ruby>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**キーワード<ruby>検索<rt>けんさく</rt></ruby>**（<ruby>例<rt>れい</rt></ruby>：<code>七夕</code>、<code>ラマダン</code>、<code>自己肯定感</code>）",
        unsafe_allow_html=True,
    )
    ensure_widget_state("glossary_kw", "saved_glossary_kw")
    kw = st.text_input(
        "ようごけんさく",
        placeholder="けんさくしたい ことば を にゅうりょく",
        key="glossary_kw",
        on_change=sync_back,
        args=("glossary_kw", "saved_glossary_kw"),
        label_visibility="collapsed",
    )

    filtered = [
        g for g in GLOSSARY
        if not kw.strip() or kw.strip().lower() in (g["keyword"] + g["term_html"] + g["easy_html"] + g["care_html"]).lower()
    ]

    if not filtered:
        st.info("あてはまる ことば が みつかりませんでした。")
    else:
        for g in filtered:
            st.markdown(
                f"""
                <div class="gloss-card">
                    <div style="font-size:1.1rem; font-weight:700; color:#0f766e;">📌 {g['term_html']}</div>
                    <div><strong>【やさしい<ruby>意味<rt>いみ</rt></ruby>】</strong> {g['easy_html']}</div>
                    <div><strong>【<ruby>介護<rt>かいご</rt></ruby><ruby>現場<rt>げんば</rt></ruby>のポイント】</strong> {g['care_html']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ==============================================================================
# 学籍番号キー＋ブラウザ（localStorage）での自動保存実行
# ==============================================================================
snapshot_all_visible()
current_sid = st.session_state.get("saved_student_id", "")
draft_data = {
    "class_choice": st.session_state.get("saved_class_choice"),
    "other_class": st.session_state.get("saved_other_class", ""),
    "group_no": st.session_state.get("saved_group_no", "個人ワーク"),
    "student_id": current_sid,
    "student_name": st.session_state.get("saved_student_name", ""),
    "ws_season": st.session_state.get("saved_ws_season", ""),
    "ws_craft": st.session_state.get("saved_ws_craft", ""),
    "ws_safety_checks": st.session_state.get("saved_ws_safety_checks", []),
    "ws_voice": st.session_state.get("saved_ws_voice", ""),
    "refl_good": st.session_state.get("saved_refl_good", ""),
    "refl_next": st.session_state.get("saved_refl_next", ""),
    "saved_at": now_jst_str(),
}
for q in QUESTIONS:
    if q["type"] == "single":
        draft_data[f"ans_{q['id']}"] = st.session_state.get(f"saved_ans_{q['id']}")
    else:
        for opt_k in ["A", "B", "C", "D"]:
            draft_data[f"ans_{q['id']}_{opt_k}"] = st.session_state.get(f"saved_ans_{q['id']}_{opt_k}", False)

if sanitize_id(current_sid):
    save_draft(current_sid, draft_data)

_ls_json = json.dumps(json.dumps(draft_data, ensure_ascii=False))
_clean_sid_js = json.dumps(sanitize_id(current_sid))
components.html(
    f"""
    <script>
    try {{
        const dataStr = {_ls_json};
        window.parent.localStorage.setItem({json.dumps(LS_LATEST_KEY)}, dataStr);
        const sid = {_clean_sid_js};
        if (sid) {{
            window.parent.localStorage.setItem({json.dumps(LS_PREFIX)} + sid, dataStr);
        }}
    }} catch (e) {{}}
    </script>
    """,
    height=0,
)
