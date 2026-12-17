from datetime import datetime
import hashlib
import pandas as pd
import plotly.express as px
import streamlit as st

SITE_TITLE = "Учет школьного оборудования"

st.set_page_config(
    page_title=SITE_TITLE,
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Вставьте сюда CSV-ссылки всех 5 таблиц/листов (по одной на каждую школу)
SCHOOL_CSV_URLS = [
    "https://docs.google.com/spreadsheets/d/e/2PACX-1vR2nE_fxZPQFUOD35nafGfvuEMLjwLz2hxPJ_f4xLecJ_LDKT-J6KZkQRpBcyePmjVKN5yh8g7e_5lP/pub?gid=0&single=true&output=csv",
    "https://docs.google.com/spreadsheets/d/e/2PACX-1vR2nE_fxZPQFUOD35nafGfvuEMLjwLz2hxPJ_f4xLecJ_LDKT-J6KZkQRpBcyePmjVKN5yh8g7e_5lP/pub?gid=1265193918&single=true&output=csv",
    "https://docs.google.com/spreadsheets/d/e/2PACX-1vR2nE_fxZPQFUOD35nafGfvuEMLjwLz2hxPJ_f4xLecJ_LDKT-J6KZkQRpBcyePmjVKN5yh8g7e_5lP/pub?gid=1376592434&single=true&output=csv",
    "https://docs.google.com/spreadsheets/d/e/2PACX-1vR2nE_fxZPQFUOD35nafGfvuEMLjwLz2hxPJ_f4xLecJ_LDKT-J6KZkQRpBcyePmjVKN5yh8g7e_5lP/pub?gid=981654092&single=true&output=csv",
    "https://docs.google.com/spreadsheets/d/e/2PACX-1vR2nE_fxZPQFUOD35nafGfvuEMLjwLz2hxPJ_f4xLecJ_LDKT-J6KZkQRpBcyePmjVKN5yh8g7e_5lP/pub?gid=559461962&single=true&output=csv",
]

COLUMN_MAPPING = {
    "id школы": "school_id",
    "id": "school_id",
    "school_id": "school_id",
    "область": "region",
    "region": "region",
    "район": "district",
    "district": "district",
    "населенный пункт": "settlement",
    "населённый пункт": "settlement",
    "settlement": "settlement",
    "форма собственности": "ownership_type",
    "ownership_type": "ownership_type",
    "наименование школы": "school_name",
    "школа": "school_name",
    "school_name": "school_name",
    "контингент учащихся": "student_count",
    "контингент": "student_count",
    "student_count": "student_count",
    "категория": "category",
    "category": "category",
    "статус": "status",
    "состояние": "status",
    "status": "status",
    "год приобретения": "year_of_purchase",
    "год приобретение": "year_of_purchase",
    "год": "year_of_purchase",
    "year_of_purchase": "year_of_purchase",
}

REQUIRED_COLS = [
    "school_id",
    "region",
    "district",
    "settlement",
    "ownership_type",
    "school_name",
    "student_count",
    "category",
    "status",
    "year_of_purchase",
]

COMPUTER_KEYWORDS = ("компьютер", "пк", "ноутбук", "нетбук", "планшет")
INTERACTIVE_KEYWORDS = ("интерактивн", "панел", "доск", "проектор")

PAGES = ["Данные и статистика по школам", "Общая статистика"]

DEFAULT_MODEL_PARAMS = {
    "norm_comp": 5.0,
    "norm_inter": 2.0,
    "norm_other": 3.0,
    "w_comp": 0.40,
    "w_inter": 0.30,
    "w_other": 0.30,
    "lambda_u": 0.40,
    "lambda_f": 0.30,
    "lambda_t": 0.30,
    "service_life_years": 5,
}

PASSWORD_SALT = "school_inventory_auth_2026"

MODERN_PALETTE = [
    "#2563EB",  # Royal Blue
    "#0EA5E9",  # Sky
    "#10B981",  # Emerald
    "#F59E0B",  # Amber
    "#8B5CF6",  # Violet
    "#EC4899",  # Rose
]


def inject_modern_theme():
    st.markdown(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
        <style>
            :root {
                --brand-primary: #2563EB;
                --brand-accent: #0EA5E9;
                --brand-dark: #0F172A;
                --brand-muted: #64748B;
                --surface: #FFFFFF;
                --surface-alt: #F8FAFC;
                --border-light: rgba(15, 23, 42, 0.08);
                --shadow-sm: 0 2px 10px rgba(15, 23, 42, 0.04);
                --shadow-md: 0 12px 32px rgba(15, 23, 42, 0.08);
                --radius-lg: 20px;
                --radius-md: 14px;
            }

            html, body, [class*="css"] {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            .stApp {
                background:
                    radial-gradient(circle at 8% 0%, rgba(37, 99, 235, 0.08) 0%, transparent 40%),
                    radial-gradient(circle at 92% 4%, rgba(14, 165, 233, 0.09) 0%, transparent 38%),
                    linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
                color: var(--brand-dark);
            }

            h1, h2, h3, .hero-title, .section-title {
                font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
                letter-spacing: -0.025em;
            }

            .block-container {
                padding-top: 1.5rem;
                padding-bottom: 3rem;
                max-width: 1380px;
            }

            /* Sidebar styling */
            section[data-testid="stSidebar"] {
                background: rgba(255, 255, 255, 0.88);
                backdrop-filter: blur(16px);
                border-right: 1px solid var(--border-light);
            }

            /* Hero splash banner (home gate) */
            .hero-splash {
                position: relative;
                overflow: hidden;
                border-radius: 26px;
                padding: 2.75rem 2.5rem;
                background:
                    radial-gradient(circle at 85% 20%, rgba(56, 189, 248, 0.35) 0%, transparent 45%),
                    radial-gradient(circle at 15% 85%, rgba(99, 102, 241, 0.32) 0%, transparent 48%),
                    linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #1D4ED8 100%);
                color: #FFFFFF;
                box-shadow: 0 24px 60px rgba(15, 23, 42, 0.22);
                margin-bottom: 1.5rem;
            }

            .hero-badge {
                display: inline-flex;
                align-items: center;
                gap: 0.45rem;
                padding: 0.38rem 0.9rem;
                border-radius: 999px;
                background: rgba(255, 255, 255, 0.14);
                border: 1px solid rgba(255, 255, 255, 0.22);
                font-size: 0.8rem;
                font-weight: 600;
                letter-spacing: 0.02em;
                margin-bottom: 1.15rem;
                backdrop-filter: blur(8px);
            }

            .hero-title {
                font-size: clamp(2rem, 3.6vw, 3rem);
                font-weight: 800;
                line-height: 1.12;
                margin: 0 0 0.85rem 0;
                color: #FFFFFF;
            }

            .hero-subtitle {
                font-size: 1.05rem;
                line-height: 1.6;
                color: rgba(241, 245, 249, 0.86);
                max-width: 600px;
                margin-bottom: 1.75rem;
            }

            .hero-features {
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 0.85rem;
            }

            .hero-feature-item {
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 14px;
                padding: 0.85rem 1rem;
                backdrop-filter: blur(8px);
            }

            .hero-feature-item i {
                font-size: 1.15rem;
                color: #7DD3FC;
                display: inline-block;
                margin-bottom: 0.35rem;
            }

            .hero-feature-title {
                font-size: 0.88rem;
                font-weight: 700;
                color: #FFFFFF;
                margin-bottom: 0.15rem;
            }

            .hero-feature-desc {
                font-size: 0.78rem;
                color: rgba(226, 232, 240, 0.82);
            }

            /* Dashboard compact header banner */
            .page-hero {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 1rem;
                padding: 1.5rem 1.75rem;
                border-radius: var(--radius-lg);
                background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 65%, #2563EB 100%);
                color: #FFFFFF;
                box-shadow: var(--shadow-md);
                margin-bottom: 1.25rem;
            }

            .page-hero-left {
                display: flex;
                align-items: center;
                gap: 1rem;
            }

            .page-hero-icon {
                width: 52px;
                height: 52px;
                border-radius: 15px;
                background: rgba(255, 255, 255, 0.16);
                border: 1px solid rgba(255, 255, 255, 0.25);
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.5rem;
                color: #FFFFFF;
                flex-shrink: 0;
            }

            .page-hero-title {
                font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
                font-size: 1.55rem;
                font-weight: 800;
                margin: 0;
                line-height: 1.2;
                color: #FFFFFF;
            }

            .page-hero-sub {
                font-size: 0.88rem;
                color: rgba(226, 232, 240, 0.88);
                margin: 0.2rem 0 0 0;
            }

            .page-hero-pill {
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                padding: 0.42rem 0.9rem;
                border-radius: 999px;
                background: rgba(255, 255, 255, 0.14);
                border: 1px solid rgba(255, 255, 255, 0.22);
                font-size: 0.8rem;
                font-weight: 600;
                color: #F8FAFC;
                white-space: nowrap;
            }

            /* Section header with icon */
            .section-heading {
                display: flex;
                align-items: center;
                gap: 0.55rem;
                font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
                font-size: 1.18rem;
                font-weight: 700;
                color: #0F172A;
                margin: 1.25rem 0 0.7rem 0;
            }

            .section-heading i {
                color: #2563EB;
                font-size: 1.15rem;
            }

            /* Metric cards */
            div[data-testid="stMetric"] {
                background: rgba(255, 255, 255, 0.94);
                border: 1px solid var(--border-light);
                border-radius: var(--radius-md);
                padding: 0.9rem 1.05rem;
                box-shadow: var(--shadow-sm);
                transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
            }

            div[data-testid="stMetric"]:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
                border-color: rgba(37, 99, 235, 0.28);
            }

            div[data-testid="stMetric"] label {
                font-size: 0.76rem !important;
                font-weight: 600 !important;
                text-transform: uppercase;
                letter-spacing: 0.03em;
                color: #64748B !important;
            }

            div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
                font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
                font-size: 1.45rem !important;
                font-weight: 800 !important;
                color: #0F172A !important;
            }

            /* Glass containers (school cards / auth card) */
            div[data-testid="stVerticalBlockBorderWrapper"] {
                background: rgba(255, 255, 255, 0.92);
                border: 1px solid rgba(15, 23, 42, 0.08) !important;
                border-radius: var(--radius-lg) !important;
                padding: 0.25rem 0.35rem;
                box-shadow: var(--shadow-md);
                backdrop-filter: blur(12px);
            }

            /* Buttons */
            div.stButton > button,
            div[data-testid="stFormSubmitButton"] > button {
                border-radius: 12px !important;
                font-weight: 600 !important;
                font-size: 0.9rem !important;
                padding: 0.55rem 1.1rem !important;
                border: 1px solid rgba(15, 23, 42, 0.1) !important;
                transition: all 0.18s ease !important;
            }

            div.stButton > button[kind="primary"],
            div[data-testid="stFormSubmitButton"] > button {
                background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
                color: #FFFFFF !important;
                border: none !important;
                box-shadow: 0 6px 16px rgba(37, 99, 235, 0.28) !important;
            }

            div.stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 8px 20px rgba(15, 23, 42, 0.1) !important;
            }

            /* Tabs */
            button[data-baseweb="tab"] {
                font-family: 'Inter', sans-serif !important;
                font-weight: 600 !important;
                font-size: 0.9rem !important;
                padding: 0.6rem 1rem !important;
            }

            /* Dataframes */
            div[data-testid="stDataFrame"] {
                border-radius: var(--radius-md);
                overflow: hidden;
                border: 1px solid var(--border-light);
                box-shadow: var(--shadow-sm);
            }

            /* Status pill badge for index level */
            .index-pill {
                display: inline-flex;
                align-items: center;
                gap: 0.35rem;
                padding: 0.28rem 0.72rem;
                border-radius: 999px;
                font-size: 0.78rem;
                font-weight: 700;
            }
            .pill-high { background: #DCFCE7; color: #166534; }
            .pill-good { background: #DBEAFE; color: #1E40AF; }
            .pill-low  { background: #FEF3C7; color: #92400E; }
            .pill-crit { background: #FEE2E2; color: #991B1B; }

            @media (max-width: 900px) {
                .hero-features { grid-template-columns: 1fr; }
                .page-hero { flex-direction: column; align-items: flex-start; }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig, title: str | None = None):
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Inter, sans-serif", size=12, color="#334155"),
        title=dict(
            text=title if title is not None else fig.layout.title.text,
            font=dict(family="Plus Jakarta Sans, Inter, sans-serif", size=15, color="#0F172A"),
            x=0.0,
        ),
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        margin=dict(l=16, r=16, t=48, b=24),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_family="Inter, sans-serif"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            title=None,
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(15,23,42,0.12)")
    fig.update_yaxes(gridcolor="rgba(15,23,42,0.06)", zeroline=False)
    return fig


def level_pill_html(level: str) -> str:
    low = level.lower()
    if "высок" in low:
        cls, icon = "pill-high", "bi-shield-check"
    elif "удовлетв" in low:
        cls, icon = "pill-good", "bi-check-circle"
    elif "недостаточ" in low:
        cls, icon = "pill-low", "bi-exclamation-triangle"
    else:
        cls, icon = "pill-crit", "bi-exclamation-octagon"
    return f'<span class="index-pill {cls}"><i class="bi {icon}"></i> {level}</span>'


def render_page_hero(icon_cls: str, title: str, subtitle: str, badge_text: str):
    st.markdown(
        f"""
        <div class="page-hero">
            <div class="page-hero-left">
                <div class="page-hero-icon"><i class="bi {icon_cls}"></i></div>
                <div>
                    <div class="page-hero-title">{title}</div>
                    <div class="page-hero-sub">{subtitle}</div>
                </div>
            </div>
            <div class="page-hero-pill"><i class="bi bi-broadcast"></i> {badge_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_heading(icon_cls: str, text: str):
    st.markdown(
        f'<div class="section-heading"><i class="bi {icon_cls}"></i><span>{text}</span></div>',
        unsafe_allow_html=True,
    )


def hash_password(password: str) -> str:
    return hashlib.sha256(f"{PASSWORD_SALT}:{password}".encode("utf-8")).hexdigest()


def init_auth_state():
    if "users_db" not in st.session_state:
        users = {}
        try:
            if "auth" in st.secrets:
                admin_login = str(st.secrets["auth"].get("admin_login", "")).strip()
                admin_pass = str(st.secrets["auth"].get("admin_password", ""))
                if admin_login and admin_pass:
                    users[admin_login] = {
                        "full_name": "Администратор системы",
                        "role": "admin",
                        "password_hash": hash_password(admin_pass),
                    }
        except Exception:
            pass

        st.session_state["users_db"] = users

    if "auth_user" not in st.session_state:
        st.session_state["auth_user"] = None
    if "auth_role" not in st.session_state:
        st.session_state["auth_role"] = "guest"
    if "last_registered_creds" not in st.session_state:
        st.session_state["last_registered_creds"] = None


def is_admin() -> bool:
    return st.session_state.get("auth_role") == "admin" and bool(
        st.session_state.get("auth_user")
    )


def is_logged_in() -> bool:
    return bool(st.session_state.get("auth_user")) and st.session_state.get(
        "auth_role"
    ) in ("user", "admin")


def render_account_forms(prefix: str):
    tab_login, tab_register = st.tabs(["Вход в систему", "Регистрация"])

    with tab_login:
        with st.form(f"{prefix}_form_login", clear_on_submit=False):
            login_input = st.text_input(
                "Логин", placeholder="Введите ваш логин", key=f"{prefix}_login_input"
            ).strip()
            pass_input = st.text_input(
                "Пароль",
                type="password",
                placeholder="Введите пароль",
                key=f"{prefix}_pass_input",
            )
            submitted_login = st.form_submit_button("Войти", use_container_width=True)

        if submitted_login:
            users = st.session_state["users_db"]
            rec = users.get(login_input)
            if rec and rec["password_hash"] == hash_password(pass_input):
                st.session_state["auth_user"] = login_input
                st.session_state["auth_role"] = rec["role"]
                st.rerun()
            else:
                st.error("Неверный логин или пароль.")

    with tab_register:
        with st.form(f"{prefix}_form_register", clear_on_submit=True):
            reg_name = st.text_input(
                "ФИО / организация",
                placeholder="Например, КГУ СОШ №1",
                key=f"{prefix}_reg_name",
            ).strip()
            reg_login = st.text_input(
                "Придумайте логин (без пробелов)",
                placeholder="school_user",
                key=f"{prefix}_reg_login",
            ).strip()
            reg_pass = st.text_input(
                "Придумайте пароль (от 4 символов)",
                type="password",
                key=f"{prefix}_reg_pass",
            )
            reg_pass2 = st.text_input(
                "Повторите пароль", type="password", key=f"{prefix}_reg_pass2"
            )
            submitted_reg = st.form_submit_button(
                "Создать аккаунт", use_container_width=True
            )

        if submitted_reg:
            users = st.session_state["users_db"]
            if not reg_login:
                st.error("Укажите логин.")
            elif " " in reg_login:
                st.error("Логин не должен содержать пробелов.")
            elif reg_login in users:
                st.error("Такой логин уже занят. Выберите другой.")
            elif len(reg_pass) < 4:
                st.error("Пароль должен содержать не менее 4 символов.")
            elif reg_pass != reg_pass2:
                st.error("Пароли не совпадают.")
            else:
                users[reg_login] = {
                    "full_name": reg_name or f"Пользователь {reg_login}",
                    "role": "user",
                    "password_hash": hash_password(reg_pass),
                }
                st.session_state["auth_user"] = reg_login
                st.session_state["auth_role"] = "user"
                st.session_state["last_registered_creds"] = {
                    "login": reg_login,
                    "password": reg_pass,
                    "role": "Пользователь",
                }
                st.rerun()

    if st.session_state.get("last_registered_creds"):
        creds = st.session_state["last_registered_creds"]
        st.info(
            f"Регистрация выполнена. Логин: `{creds['login']}`, пароль: `{creds['password']}` ({creds['role']})."
        )


def render_gate_home_page():
    col_hero, col_auth = st.columns([1.35, 1], gap="large")

    with col_hero:
        st.markdown(
            f"""
            <div class="hero-splash">
                <div class="hero-badge"><i class="bi bi-stars"></i> Аналитическая платформа мониторинга</div>
                <div class="hero-title">{SITE_TITLE}</div>
                <div class="hero-subtitle">
                    Единое цифровое пространство для учёта компьютерного и интерактивного оборудования,
                    оценки эксплуатационных рисков и расчёта иерархических индексов обеспеченности
                    на уровне школы, района и региона.
                </div>
                <div class="hero-features">
                    <div class="hero-feature-item">
                        <i class="bi bi-cpu"></i>
                        <div class="hero-feature-title">Живой реестр</div>
                        <div class="hero-feature-desc">Синхронизация данных напрямую из Google Таблиц</div>
                    </div>
                    <div class="hero-feature-item">
                        <i class="bi bi-graph-up-arrow"></i>
                        <div class="hero-feature-title">Индексы I_s / I_m / I_r</div>
                        <div class="hero-feature-desc">Риск-ориентированная оценка обеспеченности</div>
                    </div>
                    <div class="hero-feature-item">
                        <i class="bi bi-shield-lock"></i>
                        <div class="hero-feature-title">Контроль доступа</div>
                        <div class="hero-feature-desc">Раздельные кабинеты пользователя и администратора</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_auth:
        with st.container(border=True):
            render_section_heading("bi-person-badge", "Учетная запись")
            st.caption(
                "Для просмотра страниц «Данные и статистика по школам» и «Общая статистика» войдите или зарегистрируйтесь."
            )
            render_account_forms("home_gate")


def render_auth_sidebar():
    init_auth_state()
    st.sidebar.divider()
    st.sidebar.markdown(
        '<div class="section-heading" style="margin-top:0.2rem;font-size:1rem;">'
        '<i class="bi bi-person-circle"></i><span>Учетная запись</span></div>',
        unsafe_allow_html=True,
    )

    if is_logged_in():
        login = st.session_state["auth_user"]
        role = st.session_state["auth_role"]
        user_info = st.session_state["users_db"].get(login, {})
        role_label = "Администратор" if role == "admin" else "Пользователь"
        st.sidebar.success(f"Вход выполнен: **{login}** ({role_label})")
        if user_info.get("full_name"):
            st.sidebar.caption(user_info["full_name"])
        if role != "admin":
            st.sidebar.info(
                "Пользовательский режим: просмотр данных и индексов открыт, "
                "изменение параметров модели недоступно."
            )
        if st.sidebar.button("Выйти из аккаунта", key="btn_logout", use_container_width=True):
            st.session_state["auth_user"] = None
            st.session_state["auth_role"] = "guest"
            st.rerun()
        return

    render_account_forms("sidebar_gate")


def is_computer_equipment(category: str) -> bool:
    val = str(category).strip().lower()
    return any(k in val for k in COMPUTER_KEYWORDS)


def is_interactive_equipment(category: str) -> bool:
    val = str(category).strip().lower()
    return any(k in val for k in INTERACTIVE_KEYWORDS)


def classify_equipment_group(category: str) -> str:
    if is_computer_equipment(category):
        return "Компьютерное оборудование"
    if is_interactive_equipment(category):
        return "Интерактивное оборудование"
    return "Прочее оборудование"


def extract_year_label(val: str) -> str:
    s = str(val).strip()
    if not s:
        return "Не указан"
    s_clean = s.replace(".0", "")
    digits = "".join(ch for ch in s_clean if ch.isdigit())
    if len(digits) >= 4:
        for i in range(len(digits) - 3):
            y = digits[i : i + 4]
            if 1990 <= int(y) <= 2035:
                return y
    return s


def extract_year_int(val: str) -> int | None:
    label = extract_year_label(val)
    if label.isdigit() and len(label) == 4:
        return int(label)
    return None


def interpret_sufficiency_index(idx_val: float) -> str:
    if idx_val > 0.8:
        return "Высокий уровень"
    if idx_val > 0.6:
        return "Удовлетворительный уровень"
    if idx_val > 0.4:
        return "Недостаточный уровень"
    return "Критический уровень"


def calc_group_metrics(sub_df: pd.DataFrame, contingent: int) -> dict:
    total = len(sub_df)
    status_series = sub_df["status"].astype(str).str.lower()
    healthy = int(status_series.str.contains("исправ", na=False).sum())
    repair = int(status_series.str.contains("рем", na=False).sum())
    writeoff = int(status_series.str.contains("спис", na=False).sum())
    k_isp = (healthy / total * 100) if total > 0 else 0.0

    comp_mask = sub_df["category"].astype(str).apply(is_computer_equipment)
    inter_mask = sub_df["category"].astype(str).apply(is_interactive_equipment)

    comp_total = int(comp_mask.sum())
    inter_total = int(inter_mask.sum())
    healthy_comp = int((comp_mask & status_series.str.contains("исправ", na=False)).sum())

    students_per_healthy_comp = (
        round(contingent / healthy_comp, 1) if healthy_comp > 0 else None
    )

    return {
        "total": total,
        "healthy": healthy,
        "repair": repair,
        "writeoff": writeoff,
        "k_isp": k_isp,
        "comp_total": comp_total,
        "inter_total": inter_total,
        "healthy_comp": healthy_comp,
        "students_per_healthy_comp": students_per_healthy_comp,
    }


def calc_model_indices(sub_df: pd.DataFrame, contingent: int, params: dict) -> dict:
    current_year = datetime.now().year
    service_life = max(1, int(params.get("service_life_years", 5)))

    w_sum = (
        float(params.get("w_comp", 0.4))
        + float(params.get("w_inter", 0.3))
        + float(params.get("w_other", 0.3))
    )
    if w_sum <= 0:
        w_comp, w_inter, w_other = 0.4, 0.3, 0.3
    else:
        w_comp = float(params.get("w_comp", 0.4)) / w_sum
        w_inter = float(params.get("w_inter", 0.3)) / w_sum
        w_other = float(params.get("w_other", 0.3)) / w_sum

    lam_sum = (
        float(params.get("lambda_u", 0.4))
        + float(params.get("lambda_f", 0.3))
        + float(params.get("lambda_t", 0.3))
    )
    if lam_sum <= 0:
        lam_u, lam_f, lam_t = 0.4, 0.3, 0.3
    else:
        lam_u = float(params.get("lambda_u", 0.4)) / lam_sum
        lam_f = float(params.get("lambda_f", 0.3)) / lam_sum
        lam_t = float(params.get("lambda_t", 0.3)) / lam_sum

    groups_spec = [
        ("comp", "Компьютерное оборудование", float(params.get("norm_comp", 5.0)), w_comp),
        ("inter", "Интерактивное оборудование", float(params.get("norm_inter", 2.0)), w_inter),
        ("other", "Прочее оборудование", float(params.get("norm_other", 3.0)), w_other),
    ]

    cat_series = sub_df["category"].astype(str).apply(classify_equipment_group)
    status_series = sub_df["status"].astype(str).str.lower()
    years_series = sub_df["year_of_purchase"].astype(str).apply(extract_year_int)

    i_s = 0.0
    avg_rho = 0.0
    total_norm_r = 0.0
    group_details = {}

    for key, g_label, norm_per_100, w_c in groups_spec:
        g_df = sub_df[cat_series == g_label]
        actual_a = float(len(g_df))
        norm_r = (norm_per_100 * contingent / 100.0) if contingent > 0 else 0.0
        total_norm_r += norm_r

        if norm_r > 0:
            k_sc = min(actual_a / norm_r, 1.0)
        else:
            k_sc = 1.0 if actual_a > 0 else 0.0

        if len(g_df) > 0:
            g_status = status_series.loc[g_df.index]
            g_years = years_series.loc[g_df.index]
            n_items = float(len(g_df))

            non_healthy = float((~g_status.str.contains("исправ", na=False)).sum())
            repair_or_writeoff = float(
                g_status.str.contains("рем|спис|неисправ|авар", na=False).sum()
            )
            aged_items = float(
                g_years.dropna().apply(lambda y: (current_year - y) > service_life).sum()
            )

            u_sc = min(max(non_healthy / n_items, 0.0), 1.0)
            f_sc = min(max(repair_or_writeoff / n_items, 0.0), 1.0)
            t_sc = min(max(aged_items / n_items, 0.0), 1.0)
        else:
            u_sc = 0.25
            f_sc = 0.15
            t_sc = 0.20

        rho_sc = min(max(lam_u * u_sc + lam_f * f_sc + lam_t * t_sc, 0.0), 0.95)
        k_tilde_sc = max(k_sc * (1.0 - rho_sc), 0.0)

        i_s += w_c * k_tilde_sc
        avg_rho += w_c * rho_sc
        group_details[key] = {
            "actual_a": actual_a,
            "norm_r": round(norm_r, 2),
            "k_sc": round(k_sc, 3),
            "rho_sc": round(rho_sc, 3),
            "k_tilde_sc": round(k_tilde_sc, 3),
        }

    i_s = min(max(i_s, 0.0), 1.0)
    return {
        "I_s": round(i_s, 3),
        "level": interpret_sufficiency_index(i_s),
        "rho_avg": round(avg_rho, 3),
        "norm_total": round(total_norm_r, 1),
        "groups": group_details,
    }


def normalize_sheet_df(raw_df: pd.DataFrame, source_index: int) -> pd.DataFrame:
    df = raw_df.copy().fillna("")
    df.columns = [str(col).strip().lower() for col in df.columns]
    df = df.rename(columns=COLUMN_MAPPING)
    df = df.drop(
        columns=[
            "room",
            "кабинет",
            "inv_number",
            "инвентарный номер",
            "инв. номер",
            "name",
            "наименование",
            "модель",
            "responsible",
            "ответственный",
        ],
        errors="ignore",
    )

    for col in REQUIRED_COLS:
        if col not in df.columns:
            df[col] = ""

    df["school_name"] = df["school_name"].apply(
        lambda v: str(v).strip() if str(v).strip() else f"Школа {source_index}"
    )

    df = df[
        (df["category"].astype(str).str.strip() != "")
        | (df["status"].astype(str).str.strip() != "")
        | (df["year_of_purchase"].astype(str).str.strip() != "")
    ].copy()
    return df


@st.cache_data(ttl=15)
def load_five_schools(urls: list[str]) -> tuple[pd.DataFrame, list[str]]:
    frames = []
    errors = []
    for idx, url in enumerate(urls, start=1):
        clean_url = (url or "").strip()
        if not clean_url or ("ШКОЛА_" in clean_url and "_ID" in clean_url):
            continue
        try:
            raw = pd.read_csv(clean_url, dtype=str)
            norm = normalize_sheet_df(raw, idx)
            if not norm.empty:
                frames.append(norm)
        except Exception as exc:
            errors.append(f"Таблица {idx}: {exc}")

    if not frames:
        return pd.DataFrame(columns=REQUIRED_COLS), errors

    return pd.concat(frames, ignore_index=True), errors


def apply_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.divider()
    st.sidebar.markdown(
        '<div class="section-heading" style="margin-top:0.2rem;font-size:1rem;">'
        '<i class="bi bi-funnel"></i><span>Фильтры</span></div>',
        unsafe_allow_html=True,
    )

    regions = sorted([x for x in df["region"].unique() if str(x).strip()])
    districts = sorted([x for x in df["district"].unique() if str(x).strip()])
    settlements = sorted([x for x in df["settlement"].unique() if str(x).strip()])
    ownerships = sorted([x for x in df["ownership_type"].unique() if str(x).strip()])
    schools = sorted([x for x in df["school_name"].unique() if str(x).strip()])
    categories = sorted([x for x in df["category"].unique() if str(x).strip()])
    statuses = sorted([x for x in df["status"].unique() if str(x).strip()])
    years = sorted([x for x in df["year_of_purchase"].unique() if str(x).strip()])

    selected_regions = st.sidebar.multiselect("Область", options=regions, default=regions)
    selected_districts = st.sidebar.multiselect("Район", options=districts, default=districts)
    selected_settlements = st.sidebar.multiselect(
        "Населенный пункт", options=settlements, default=settlements
    )
    selected_ownerships = st.sidebar.multiselect(
        "Форма собственности", options=ownerships, default=ownerships
    )
    selected_schools = st.sidebar.multiselect("Школа", options=schools, default=schools)
    selected_categories = st.sidebar.multiselect(
        "Категория оборудования", options=categories, default=categories
    )
    selected_statuses = st.sidebar.multiselect("Статус", options=statuses, default=statuses)
    selected_years = st.sidebar.multiselect(
        "Год приобретения", options=years, default=years
    )

    filtered_df = df.copy()
    if selected_regions:
        filtered_df = filtered_df[filtered_df["region"].isin(selected_regions)]
    if selected_districts:
        filtered_df = filtered_df[filtered_df["district"].isin(selected_districts)]
    if selected_settlements:
        filtered_df = filtered_df[filtered_df["settlement"].isin(selected_settlements)]
    if selected_ownerships:
        filtered_df = filtered_df[filtered_df["ownership_type"].isin(selected_ownerships)]
    if selected_schools:
        filtered_df = filtered_df[filtered_df["school_name"].isin(selected_schools)]
    if selected_categories:
        filtered_df = filtered_df[filtered_df["category"].isin(selected_categories)]
    if selected_statuses:
        filtered_df = filtered_df[filtered_df["status"].isin(selected_statuses)]
    if selected_years:
        filtered_df = filtered_df[filtered_df["year_of_purchase"].isin(selected_years)]

    return filtered_df


def get_school_contingent(s_df: pd.DataFrame) -> int:
    s_contingent_num = pd.to_numeric(
        s_df["student_count"].astype(str).str.replace(" ", "", regex=False),
        errors="coerce",
    ).dropna()
    return int(s_contingent_num.max()) if not s_contingent_num.empty else 0


def get_model_params() -> dict:
    if "model_params" not in st.session_state:
        st.session_state["model_params"] = dict(DEFAULT_MODEL_PARAMS)
    return st.session_state["model_params"]


def render_admin_model_panel(params: dict) -> dict:
    with st.expander(
        "Панель администратора: параметры модели оценки обеспеченности (нормативы и веса рисков)",
        expanded=False,
    ):
        st.caption(
            "Регулировка доступна только администратору. В обычном пользовательском режиме блок скрыт."
        )
        p1, p2, p3 = st.columns(3)
        with p1:
            norm_comp = st.number_input(
                "Норматив ПК/ноут./планшетов на 100 уч. (v_c1)",
                min_value=0.0,
                max_value=200.0,
                value=float(params["norm_comp"]),
                step=0.5,
                key="admin_norm_comp",
            )
            norm_inter = st.number_input(
                "Норматив интерактива на 100 уч. (v_c2)",
                min_value=0.0,
                max_value=200.0,
                value=float(params["norm_inter"]),
                step=0.5,
                key="admin_norm_inter",
            )
            norm_other = st.number_input(
                "Норматив прочего оборудования на 100 уч. (v_c3)",
                min_value=0.0,
                max_value=200.0,
                value=float(params["norm_other"]),
                step=0.5,
                key="admin_norm_other",
            )
        with p2:
            w_comp = st.number_input(
                "Вес группы ПК/ноут./планшет (w_c1)",
                min_value=0.0,
                max_value=1.0,
                value=float(params["w_comp"]),
                step=0.05,
                key="admin_w_comp",
            )
            w_inter = st.number_input(
                "Вес группы интерактива (w_c2)",
                min_value=0.0,
                max_value=1.0,
                value=float(params["w_inter"]),
                step=0.05,
                key="admin_w_inter",
            )
            w_other = st.number_input(
                "Вес прочего оборудования (w_c3)",
                min_value=0.0,
                max_value=1.0,
                value=float(params["w_other"]),
                step=0.05,
                key="admin_w_other",
            )
        with p3:
            lambda_u = st.number_input(
                "Вес фактора износа (λ_u)",
                min_value=0.0,
                max_value=1.0,
                value=float(params["lambda_u"]),
                step=0.05,
                key="admin_lambda_u",
            )
            lambda_f = st.number_input(
                "Вес вероятности отказа (λ_f)",
                min_value=0.0,
                max_value=1.0,
                value=float(params["lambda_f"]),
                step=0.05,
                key="admin_lambda_f",
            )
            lambda_t = st.number_input(
                "Вес превышения срока службы (λ_t)",
                min_value=0.0,
                max_value=1.0,
                value=float(params["lambda_t"]),
                step=0.05,
                key="admin_lambda_t",
            )
            service_life = st.number_input(
                "Нормативный срок службы (лет)",
                min_value=1,
                max_value=30,
                value=int(params["service_life_years"]),
                step=1,
                key="admin_service_life",
            )

        updated = {
            "norm_comp": norm_comp,
            "norm_inter": norm_inter,
            "norm_other": norm_other,
            "w_comp": w_comp,
            "w_inter": w_inter,
            "w_other": w_other,
            "lambda_u": lambda_u,
            "lambda_f": lambda_f,
            "lambda_t": lambda_t,
            "service_life_years": int(service_life),
        }
        st.session_state["model_params"] = updated

        if st.button("Сбросить параметры по умолчанию", key="admin_reset_params"):
            st.session_state["model_params"] = dict(DEFAULT_MODEL_PARAMS)
            st.rerun()

        users_rows = [
            {
                "Логин": u_login,
                "ФИО / организация": u_data.get("full_name", "—"),
                "Роль": "Администратор" if u_data.get("role") == "admin" else "Пользователь",
            }
            for u_login, u_data in st.session_state.get("users_db", {}).items()
        ]
        if users_rows:
            st.markdown("**Зарегистрированные учетные записи**")
            st.dataframe(pd.DataFrame(users_rows), use_container_width=True, hide_index=True)

        return updated


def build_schools_summary_df(filtered_df: pd.DataFrame, params: dict) -> pd.DataFrame:
    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )
    rows = []
    for (s_id, s_name), s_df in grouped_schools:
        s_own = next((x.strip() for x in s_df["ownership_type"] if str(x).strip()), "—")
        s_cont = get_school_contingent(s_df)
        gm = calc_group_metrics(s_df, s_cont)
        idx_info = calc_model_indices(s_df, s_cont, params)
        rows.append(
            {
                "ID школы": s_id,
                "Наименование школы": s_name,
                "Форма собственности": s_own,
                "Контингент учащихся": s_cont,
                "Всего единиц": gm["total"],
                "Компьютерное оборудование": gm["comp_total"],
                "Интерактивное оборудование": gm["inter_total"],
                "Исправно": gm["healthy"],
                "Требуют ремонта": gm["repair"],
                "Списание": gm["writeoff"],
                "Учащихся на 1 исправный ПК/ноут./планшет": (
                    gm["students_per_healthy_comp"]
                    if gm["students_per_healthy_comp"] is not None
                    else "—"
                ),
                "Коэф. исправности (%)": round(gm["k_isp"], 1),
                "Композитный риск ρ_s": idx_info["rho_avg"],
                "Индекс обеспеченности I_s": idx_info["I_s"],
                "Уровень по I_s": idx_info["level"],
            }
        )
    return pd.DataFrame(rows)


def build_municipal_indices_df(
    filtered_df: pd.DataFrame, params: dict
) -> tuple[pd.DataFrame, float]:
    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )
    school_records = []
    for (s_id, s_name), s_df in grouped_schools:
        dist = next((x.strip() for x in s_df["district"] if str(x).strip()), "")
        sett = next((x.strip() for x in s_df["settlement"] if str(x).strip()), "")
        muni_label = dist or sett or "Не указан"
        s_cont = get_school_contingent(s_df)
        idx_info = calc_model_indices(s_df, s_cont, params)
        school_records.append(
            {
                "muni": muni_label,
                "school_name": s_name,
                "students": s_cont,
                "I_s": idx_info["I_s"],
            }
        )

    total_students_r = sum(r["students"] for r in school_records)
    muni_groups: dict[str, list[dict]] = {}
    for rec in school_records:
        muni_groups.setdefault(rec["muni"], []).append(rec)

    rows = []
    i_r_weighted = 0.0
    fallback_i_r = 0.0

    for muni, recs in muni_groups.items():
        n_m = sum(r["students"] for r in recs)
        if n_m > 0:
            i_m = sum((r["students"] / n_m) * r["I_s"] for r in recs)
        else:
            i_m = sum(r["I_s"] for r in recs) / len(recs)

        if total_students_r > 0:
            beta_m = n_m / total_students_r
            contrib_m = beta_m * i_m
            i_r_weighted += contrib_m
        else:
            beta_m = 1.0 / len(muni_groups)
            contrib_m = beta_m * i_m
            fallback_i_r += contrib_m

        rows.append(
            {
                "Территория (район/н.п.)": muni,
                "Школ": len(recs),
                "Контингент N_m": n_m,
                "Доля контингента β_m": round(beta_m, 3),
                "Индекс I_m": round(i_m, 3),
                "Вклад в индекс β_m·I_m": round(contrib_m, 3),
                "Уровень по I_m": interpret_sufficiency_index(i_m),
            }
        )

    i_r = round(i_r_weighted if total_students_r > 0 else fallback_i_r, 3)
    return pd.DataFrame(rows), i_r


def render_top_nav_buttons():
    active = st.session_state.get("active_page", PAGES[0])
    b1, b2 = st.columns(2)
    with b1:
        if st.button(
            "Данные и статистика по школам",
            key="top_btn_schools_all",
            type="primary" if active == PAGES[0] else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_page"] = PAGES[0]
            st.rerun()
    with b2:
        if st.button(
            "Общая статистика",
            key="top_btn_overall",
            type="primary" if active == PAGES[1] else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_page"] = PAGES[1]
            st.rerun()


def render_single_school_charts(s_df: pd.DataFrame, school_key: str):
    c1, c2 = st.columns(2)

    with c1:
        cat_clean = s_df["category"].astype(str).str.strip()
        cat_clean = cat_clean[cat_clean != ""]
        if not cat_clean.empty:
            cat_counts = cat_clean.value_counts().reset_index()
            cat_counts.columns = ["Категория", "Количество"]
            fig_cat = px.bar(
                cat_counts,
                x="Категория",
                y="Количество",
                color_discrete_sequence=[MODERN_PALETTE[0]],
            )
            fig_cat.update_traces(marker_line_width=0, opacity=0.92)
            style_plotly_fig(fig_cat, "Оборудование по категориям")
            st.plotly_chart(fig_cat, use_container_width=True, key=f"cat_{school_key}")
        else:
            st.info("Нет данных по категориям.")

    with c2:
        year_series = s_df["year_of_purchase"].astype(str).apply(extract_year_label)
        year_counts = (
            year_series.groupby(year_series)
            .size()
            .reset_index(name="Количество")
            .rename(columns={"year_of_purchase": "Год приобретения"})
        )
        if not year_counts.empty:
            fig_yr = px.bar(
                year_counts,
                x="Год приобретения",
                y="Количество",
                color_discrete_sequence=[MODERN_PALETTE[1]],
            )
            fig_yr.update_traces(marker_line_width=0, opacity=0.92)
            fig_yr.update_xaxes(type="category")
            style_plotly_fig(fig_yr, "Закуп по годам")
            st.plotly_chart(fig_yr, use_container_width=True, key=f"yr_{school_key}")
        else:
            st.info("Нет данных по годам приобретения.")


def page_schools_and_stats(filtered_df: pd.DataFrame, params: dict):
    render_page_hero(
        "bi-building-check",
        SITE_TITLE,
        "Данные и статистика по каждой школе: оснащённость, состояние техники и индексы риска",
        "Онлайн-мониторинг",
    )
    render_top_nav_buttons()

    if filtered_df.empty:
        st.warning("Нет данных по выбранным фильтрам.")
        return

    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )

    render_section_heading("bi-grid-1x2", "Карточки и графики по каждой школе")
    for idx, ((s_id, s_name), s_df) in enumerate(grouped_schools):
        s_region = next((x.strip() for x in s_df["region"] if str(x).strip()), "—")
        s_district = next((x.strip() for x in s_df["district"] if str(x).strip()), "—")
        s_settlement = next((x.strip() for x in s_df["settlement"] if str(x).strip()), "—")
        s_ownership = next((x.strip() for x in s_df["ownership_type"] if str(x).strip()), "—")
        s_contingent = get_school_contingent(s_df)
        m = calc_group_metrics(s_df, s_contingent)
        idx_info = calc_model_indices(s_df, s_contingent, params)

        ratio_str = (
            f"{m['students_per_healthy_comp']} уч."
            if m["students_per_healthy_comp"] is not None
            else "—"
        )

        with st.container(border=True):
            h_left, h_right = st.columns([3, 1])
            with h_left:
                st.markdown(
                    f'<div style="font-family:Plus Jakarta Sans,sans-serif;font-size:1.25rem;font-weight:800;color:#0F172A;">'
                    f'<i class="bi bi-mortarboard-fill" style="color:#2563EB;margin-right:0.45rem;"></i>'
                    f'{s_name} <span style="font-weight:500;font-size:0.9rem;color:#64748B;">(ID: {s_id or "—"})</span></div>',
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"Область: {s_region} · Район: {s_district} · Нас. пункт: {s_settlement} · "
                    f"Форма собственности: {s_ownership}"
                )
            with h_right:
                st.markdown(
                    f'<div style="text-align:right;padding-top:0.2rem;">{level_pill_html(idx_info["level"])}</div>',
                    unsafe_allow_html=True,
                )

            r1_1, r1_2, r1_3, r1_4 = st.columns(4)
            r1_1.metric("Контингент учащихся", f"{s_contingent} чел.")
            r1_2.metric("Компьютерное оборудование", m["comp_total"])
            r1_3.metric("Интерактивное оборудование", m["inter_total"])
            r1_4.metric("Уч. на 1 исправный ПК", ratio_str)

            r2_1, r2_2, r2_3, r2_4, r2_5 = st.columns(5)
            r2_1.metric("Всего единиц", m["total"])
            r2_2.metric("Исправно", m["healthy"])
            r2_3.metric("Ремонт", m["repair"])
            r2_4.metric("Списание", m["writeoff"])
            r2_5.metric("Коэф. исправности", f"{m['k_isp']:.1f}%")

            r3_1, r3_2, r3_3 = st.columns(3)
            r3_1.metric("Индекс обеспеченности I_s", f"{idx_info['I_s']:.3f}")
            r3_2.metric("Композитный риск ρ_s", f"{idx_info['rho_avg']:.3f}")
            r3_3.metric("Нормативная потребность R", f"{idx_info['norm_total']}")

            render_single_school_charts(s_df, f"{idx}_{s_id}_{s_name}")


def page_overall_stats(filtered_df: pd.DataFrame, params: dict):
    render_page_hero(
        "bi-bar-chart-line",
        f"{SITE_TITLE} — Общая статистика",
        "Сводные показатели, территориальные индексы I_m и I_r, динамика закупок и общий реестр",
        "Региональный срез",
    )
    render_top_nav_buttons()

    if filtered_df.empty:
        st.warning("Нет данных по выбранным фильтрам.")
        return

    if is_admin():
        params = render_admin_model_panel(params)

    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )
    summary_df = build_schools_summary_df(filtered_df, params)
    muni_df, i_r = build_municipal_indices_df(filtered_df, params)

    contingent_sum_all = 0
    healthy_comp_sum_all = 0

    for _, s_df in grouped_schools:
        s_cont = get_school_contingent(s_df)
        contingent_sum_all += s_cont
        gm = calc_group_metrics(s_df, s_cont)
        healthy_comp_sum_all += gm["healthy_comp"]

    all_m = calc_group_metrics(filtered_df, contingent_sum_all)
    overall_ratio = (
        round(contingent_sum_all / healthy_comp_sum_all, 1)
        if healthy_comp_sum_all > 0
        else None
    )
    overall_ratio_str = f"{overall_ratio} уч." if overall_ratio is not None else "—"

    render_section_heading("bi-speedometer2", "Ключевые показатели")
    o1_1, o1_2, o1_3, o1_4 = st.columns(4)
    o1_1.metric("Школ в отчете", len(grouped_schools))
    o1_2.metric("Общий контингент", f"{contingent_sum_all} чел.")
    o1_3.metric("Компьютерное оборудование", all_m["comp_total"])
    o1_4.metric("Интерактивное оборудование", all_m["inter_total"])

    o2_1, o2_2, o2_3, o2_4, o2_5 = st.columns(5)
    o2_1.metric("Всего единиц", all_m["total"])
    o2_2.metric("Исправно", all_m["healthy"])
    o2_3.metric("Ремонт / Списание", f"{all_m['repair']} / {all_m['writeoff']}")
    o2_4.metric("Общий коэф. исправности", f"{all_m['k_isp']:.1f}%")
    o2_5.metric("Уч. на 1 исправный ПК", overall_ratio_str)

    m_idx1, m_idx2, m_idx3 = st.columns(3)
    m_idx1.metric("Агрегированный индекс I_r", f"{i_r:.3f}")
    m_idx2.metric("Уровень по I_r", interpret_sufficiency_index(i_r))
    avg_is_val = (
        round(summary_df["Индекс обеспеченности I_s"].mean(), 3)
        if not summary_df.empty
        else 0.0
    )
    m_idx3.metric("Средний индекс школ (I_s)", f"{avg_is_val:.3f}")

    render_section_heading("bi-table", "Сводная статистика и индексы по школам")
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    render_section_heading("bi-geo-alt", "Муниципальные индексы I_m и вклад территорий в индекс I_r")
    st.dataframe(muni_df, use_container_width=True, hide_index=True)

    if not muni_df.empty:
        fig_muni = px.bar(
            muni_df,
            x="Территория (район/н.п.)",
            y=["Доля контингента β_m", "Вклад в индекс β_m·I_m"],
            barmode="group",
            color_discrete_sequence=[MODERN_PALETTE[0], MODERN_PALETTE[2]],
        )
        style_plotly_fig(fig_muni, "Доля контингента и вклад территорий в региональный индекс")
        st.plotly_chart(fig_muni, use_container_width=True)

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        render_section_heading("bi-pc-display", "Компьютерное и интерактивное оборудование")
        group_chart_rows = []
        for (_, s_name), s_df in grouped_schools:
            gm = calc_group_metrics(s_df, 0)
            group_chart_rows.append(
                {
                    "Школа": s_name,
                    "Группа": "Компьютерное оборудование",
                    "Количество": gm["comp_total"],
                }
            )
            group_chart_rows.append(
                {
                    "Школа": s_name,
                    "Группа": "Интерактивное оборудование",
                    "Количество": gm["inter_total"],
                }
            )
        fig_groups = px.bar(
            pd.DataFrame(group_chart_rows),
            x="Школа",
            y="Количество",
            color="Группа",
            barmode="group",
            color_discrete_sequence=[MODERN_PALETTE[0], MODERN_PALETTE[4]],
        )
        style_plotly_fig(fig_groups, "Оснащённость по школам")
        st.plotly_chart(fig_groups, use_container_width=True)

    with col_s2:
        render_section_heading("bi-award", "Индекс обеспеченности I_s по школам")
        if not summary_df.empty:
            fig_isp = px.bar(
                summary_df,
                x="Наименование школы",
                y="Индекс обеспеченности I_s",
                color_discrete_sequence=[MODERN_PALETTE[2]],
            )
            style_plotly_fig(fig_isp, "Сравнение индекса I_s")
            st.plotly_chart(fig_isp, use_container_width=True)

    render_section_heading("bi-calendar3", "Закуп оборудования по годам")
    year_df = filtered_df.copy()
    year_df["Год закупки"] = year_df["year_of_purchase"].astype(str).apply(extract_year_label)
    year_df["Группа оборудования"] = (
        year_df["category"].astype(str).apply(classify_equipment_group)
    )
    by_year_group = (
        year_df.groupby(["Год закупки", "Группа оборудования"], as_index=False)
        .size()
        .rename(columns={"size": "Количество"})
    )
    if not by_year_group.empty:
        fig_years = px.bar(
            by_year_group,
            x="Год закупки",
            y="Количество",
            color="Группа оборудования",
            barmode="stack",
            labels={"Год закупки": "Год приобретения", "Количество": "Количество единиц"},
            color_discrete_sequence=[MODERN_PALETTE[0], MODERN_PALETTE[1], MODERN_PALETTE[3]],
        )
        fig_years.update_xaxes(type="category")
        style_plotly_fig(fig_years, "Динамика закупок по группам оборудования")
        st.plotly_chart(fig_years, use_container_width=True)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        render_section_heading("bi-pie-chart", "Технический статус")
        status_clean = filtered_df["status"].astype(str).str.strip()
        status_clean = status_clean[status_clean != ""]
        if not status_clean.empty:
            st_counts = status_clean.value_counts().reset_index()
            st_counts.columns = ["Статус", "Количество"]
            fig_status = px.pie(
                st_counts,
                names="Статус",
                values="Количество",
                hole=0.52,
                color_discrete_sequence=[MODERN_PALETTE[2], MODERN_PALETTE[3], MODERN_PALETTE[5], MODERN_PALETTE[0]],
            )
            style_plotly_fig(fig_status, "Распределение по статусам")
            st.plotly_chart(fig_status, use_container_width=True)
        else:
            st.info("Нет данных по статусам.")

    with col_g2:
        render_section_heading("bi-layers", "Категории оборудования")
        if filtered_df["category"].astype(str).str.strip().any():
            cat_counts = filtered_df["category"].value_counts().reset_index()
            cat_counts.columns = ["category", "count"]
            fig_cat = px.bar(
                cat_counts,
                x="category",
                y="count",
                labels={"category": "Категория", "count": "Количество"},
                color_discrete_sequence=[MODERN_PALETTE[4]],
            )
            style_plotly_fig(fig_cat, "Распределение по категориям")
            st.plotly_chart(fig_cat, use_container_width=True)
        else:
            st.info("Нет данных по категориям.")

    display_columns = [
        "school_id",
        "region",
        "district",
        "settlement",
        "ownership_type",
        "school_name",
        "student_count",
        "category",
        "status",
        "year_of_purchase",
    ]
    column_labels = {
        "school_id": "ID школы",
        "region": "Область",
        "district": "Район",
        "settlement": "Населенный пункт",
        "ownership_type": "Форма собственности",
        "school_name": "Наименование школы",
        "student_count": "Контингент учащихся",
        "category": "Категория",
        "status": "Статус",
        "year_of_purchase": "Год приобретения",
    }

    render_section_heading("bi-journal-text", "Общий реестр оборудования")
    st.dataframe(
        filtered_df[display_columns].rename(columns=column_labels),
        use_container_width=True,
        hide_index=True,
    )


inject_modern_theme()
init_auth_state()

if not is_logged_in():
    st.sidebar.markdown(
        f'<div style="font-family:Plus Jakarta Sans,sans-serif;font-size:1.15rem;font-weight:800;color:#0F172A;margin-bottom:0.25rem;">'
        f'<i class="bi bi-building" style="color:#2563EB;margin-right:0.4rem;"></i>{SITE_TITLE}</div>',
        unsafe_allow_html=True,
    )
    render_auth_sidebar()
    render_gate_home_page()
    st.stop()

if st.session_state.get("active_page") not in PAGES:
    st.session_state["active_page"] = PAGES[0]

st.sidebar.markdown(
    f'<div style="font-family:Plus Jakarta Sans,sans-serif;font-size:1.15rem;font-weight:800;color:#0F172A;margin-bottom:0.25rem;">'
    f'<i class="bi bi-compass" style="color:#2563EB;margin-right:0.4rem;"></i>Навигация</div>',
    unsafe_allow_html=True,
)
selected_page = st.sidebar.radio(
    "Раздел",
    options=PAGES,
    index=PAGES.index(st.session_state["active_page"]),
)
st.session_state["active_page"] = selected_page

render_auth_sidebar()

try:
    raw_df, load_errors = load_five_schools(SCHOOL_CSV_URLS)
    model_params = get_model_params()

    for err in load_errors:
        st.sidebar.warning(err)

    if raw_df.empty:
        render_page_hero(
            "bi-cloud-arrow-up",
            SITE_TITLE,
            "Подключите CSV-ссылки таблиц школ, чтобы отобразить данные и графики",
            "Ожидание данных",
        )
        render_top_nav_buttons()
        st.warning(
            "Данные по школам еще не загружены. "
            "Добавьте ссылки на CSV в `SCHOOL_CSV_URLS` и убедитесь, что листы опубликованы в формате CSV."
        )
    else:
        filtered = apply_sidebar_filters(raw_df)
        if st.session_state["active_page"] == "Общая статистика":
            page_overall_stats(filtered, model_params)
        else:
            page_schools_and_stats(filtered, model_params)
except Exception as exc:
    render_page_hero(
        "bi-exclamation-triangle",
        f"{SITE_TITLE} — Ошибка отображения",
        "Проверьте формат исходных таблиц или попробуйте обновить страницу",
        "Ошибка",
    )
    render_top_nav_buttons()
    st.error(f"Произошла ошибка при формировании страницы: {exc}")
