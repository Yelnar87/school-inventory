import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Учет оборудования 5 школ",
    page_icon="🏫",
    layout="wide",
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
    st.sidebar.header("Фильтры")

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


def build_schools_summary_df(filtered_df: pd.DataFrame) -> pd.DataFrame:
    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )
    rows = []
    for (s_id, s_name), s_df in grouped_schools:
        s_own = next((x.strip() for x in s_df["ownership_type"] if str(x).strip()), "—")
        s_cont = get_school_contingent(s_df)
        gm = calc_group_metrics(s_df, s_cont)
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
            }
        )
    return pd.DataFrame(rows)


def render_top_nav_buttons():
    b1, b2 = st.columns(2)
    with b1:
        if st.button(
            "Данные и статистика по школам",
            key="top_btn_schools_all",
            use_container_width=True,
        ):
            st.session_state["active_page"] = "Данные и статистика по школам"
            st.rerun()
    with b2:
        if st.button("Общая статистика", key="top_btn_overall", use_container_width=True):
            st.session_state["active_page"] = "Общая статистика"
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
                title="Оборудование по категориям",
                template="plotly_white",
            )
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
                title="Закуп по годам",
                template="plotly_white",
            )
            fig_yr.update_xaxes(type="category")
            st.plotly_chart(fig_yr, use_container_width=True, key=f"yr_{school_key}")
        else:
            st.info("Нет данных по годам приобретения.")


def page_schools_and_stats(filtered_df: pd.DataFrame):
    st.title("🏫 Данные и статистика по школам")
    render_top_nav_buttons()

    if filtered_df.empty:
        st.warning("Нет данных по выбранным фильтрам.")
        return

    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )

    st.subheader("Карточки и графики по каждой школе")
    for idx, ((s_id, s_name), s_df) in enumerate(grouped_schools):
        s_region = next((x.strip() for x in s_df["region"] if str(x).strip()), "—")
        s_district = next((x.strip() for x in s_df["district"] if str(x).strip()), "—")
        s_settlement = next((x.strip() for x in s_df["settlement"] if str(x).strip()), "—")
        s_ownership = next((x.strip() for x in s_df["ownership_type"] if str(x).strip()), "—")
        s_contingent = get_school_contingent(s_df)
        m = calc_group_metrics(s_df, s_contingent)

        ratio_str = (
            f"{m['students_per_healthy_comp']} уч."
            if m["students_per_healthy_comp"] is not None
            else "—"
        )

        with st.container(border=True):
            st.subheader(f"{s_name} (ID: {s_id or '—'})")
            st.caption(
                f"Область: {s_region} | Район: {s_district} | Населенный пункт: {s_settlement} | "
                f"Форма собственности: {s_ownership}"
            )
            r1_1, r1_2, r1_3, r1_4 = st.columns(4)
            r1_1.metric("Контингент учащихся", f"{s_contingent} чел.")
            r1_2.metric("Компьютерное оборудование", m["comp_total"])
            r1_3.metric("Интерактивное оборудование", m["inter_total"])
            r1_4.metric("Уч. на 1 исправный ПК/ноут./планшет", ratio_str)

            r2_1, r2_2, r2_3, r2_4, r2_5 = st.columns(5)
            r2_1.metric("Всего единиц", m["total"])
            r2_2.metric("Исправно", m["healthy"])
            r2_3.metric("Ремонт", m["repair"])
            r2_4.metric("Списание", m["writeoff"])
            r2_5.metric("Коэф. исправности", f"{m['k_isp']:.1f}%")

            render_single_school_charts(s_df, f"{idx}_{s_id}_{s_name}")

    st.divider()

    summary_df = build_schools_summary_df(filtered_df)
    st.subheader("Сводная статистика по школам")
    st.dataframe(summary_df, use_container_width=True, hide_index=True)


def page_overall_stats(filtered_df: pd.DataFrame):
    st.title("Общая статистика")
    render_top_nav_buttons()

    if filtered_df.empty:
        st.warning("Нет данных по выбранным фильтрам.")
        return

    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )
    summary_df = build_schools_summary_df(filtered_df)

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
    o2_5.metric("Уч. на 1 исправный ПК/ноут./планшет", overall_ratio_str)

    st.divider()

    # Графики по школам (перенесены в Общую статистику)
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.subheader("Компьютерное и интерактивное оборудование по школам")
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
            template="plotly_white",
        )
        st.plotly_chart(fig_groups, use_container_width=True)

    with col_s2:
        st.subheader("Коэффициент исправности по школам (%)")
        if not summary_df.empty:
            fig_isp = px.bar(
                summary_df,
                x="Наименование школы",
                y="Коэф. исправности (%)",
                template="plotly_white",
            )
            st.plotly_chart(fig_isp, use_container_width=True)

    st.divider()

    # Закуп оборудования по годам
    st.subheader("Закуп оборудования по годам")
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
            template="plotly_white",
        )
        fig_years.update_xaxes(type="category")
        st.plotly_chart(fig_years, use_container_width=True)

    # Статусы и категории
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.subheader("Распределение по техническому статусу")
        status_clean = filtered_df["status"].astype(str).str.strip()
        status_clean = status_clean[status_clean != ""]
        if not status_clean.empty:
            st_counts = status_clean.value_counts().reset_index()
            st_counts.columns = ["Статус", "Количество"]
            fig_status = px.pie(
                st_counts,
                names="Статус",
                values="Количество",
                hole=0.35,
                template="plotly_white",
            )
            st.plotly_chart(fig_status, use_container_width=True)
        else:
            st.info("Нет данных по статусам.")

    with col_g2:
        st.subheader("Распределение по категориям")
        if filtered_df["category"].astype(str).str.strip().any():
            cat_counts = filtered_df["category"].value_counts().reset_index()
            cat_counts.columns = ["category", "count"]
            fig_cat = px.bar(
                cat_counts,
                x="category",
                y="count",
                labels={"category": "Категория", "count": "Количество"},
                template="plotly_white",
            )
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

    st.subheader("Общий реестр оборудования")
    st.dataframe(
        filtered_df[display_columns].rename(columns=column_labels),
        use_container_width=True,
        hide_index=True,
    )


if st.session_state.get("active_page") not in PAGES:
    st.session_state["active_page"] = "Данные и статистика по школам"

st.sidebar.title("Навигация")
selected_page = st.sidebar.radio(
    "Раздел",
    options=PAGES,
    index=PAGES.index(st.session_state["active_page"]),
)
st.session_state["active_page"] = selected_page

try:
    raw_df, load_errors = load_five_schools(SCHOOL_CSV_URLS)

    for err in load_errors:
        st.sidebar.warning(err)

    if raw_df.empty:
        st.title("🏫 Учет оборудования школ")
        render_top_nav_buttons()
        st.warning(
            "Данные по школам еще не загружены. "
            "Добавьте ссылки на CSV в `SCHOOL_CSV_URLS` и убедитесь, что листы опубликованы в формате CSV."
        )
    else:
        filtered = apply_sidebar_filters(raw_df)
        if st.session_state["active_page"] == "Общая статистика":
            page_overall_stats(filtered)
        else:
            page_schools_and_stats(filtered)
except Exception as exc:
    st.title("🏫 Ошибка отображения")
    render_top_nav_buttons()
    st.error(f"Произошла ошибка при формировании страницы: {exc}")
