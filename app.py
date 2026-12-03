import json
import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Учет оборудования 5 школ",
    page_icon="🏫",
    layout="wide",
)

st.title("🏫 Дэшборд учета оборудования по 5 школам")
st.markdown("Сверху — показатели по каждой школе отдельно, ниже — общая статистика и реестр.")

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
    "инвентарный номер": "inv_number",
    "инв. номер": "inv_number",
    "inv_number": "inv_number",
    "статус": "status",
    "состояние": "status",
    "status": "status",
    "кабинет": "room",
    "room": "room",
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
    "inv_number",
    "status",
    "room",
    "year_of_purchase",
]


def normalize_sheet_df(raw_df: pd.DataFrame, source_index: int) -> pd.DataFrame:
    df = raw_df.copy().fillna("")
    df.columns = [str(col).strip().lower() for col in df.columns]
    df = df.rename(columns=COLUMN_MAPPING)
    df = df.drop(
        columns=["name", "наименование", "модель", "responsible", "ответственный"],
        errors="ignore",
    )

    for col in REQUIRED_COLS:
        if col not in df.columns:
            df[col] = ""

    df["school_name"] = df["school_name"].apply(
        lambda v: str(v).strip() if str(v).strip() else f"Школа {source_index}"
    )

    df = df[
        (df["category"].str.strip() != "") | (df["inv_number"].str.strip() != "")
    ].copy()
    return df


@st.cache_data(ttl=15)
def load_five_schools(urls: list[str]) -> pd.DataFrame:
    frames = []
    for idx, url in enumerate(urls, start=1):
        clean_url = (url or "").strip()
        if not clean_url or ("ШКОЛА_" in clean_url and "_ID" in clean_url):
            continue
        try:
            raw = pd.read_csv(clean_url, dtype=str)
            norm = normalize_sheet_df(raw, idx)
            if not norm.empty:
                frames.append(norm)
        except Exception:
            continue

    if not frames:
        return pd.DataFrame(columns=REQUIRED_COLS)

    return pd.concat(frames, ignore_index=True)


df = load_five_schools(SCHOOL_CSV_URLS)

if df.empty:
    st.warning(
        "Данные по школам еще не загружены. "
        "Проверьте ссылки в `SCHOOL_CSV_URLS` и публикацию листов в формате CSV."
    )
else:
    # Боковая панель фильтров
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

    # ==========================================
    # БЛОК 1 (СВЕРХУ): КАЖДАЯ ШКОЛА ОТДЕЛЬНО
    # ==========================================
    st.header("Данные по каждой школе")

    grouped_schools = list(
        filtered_df.groupby(["school_id", "school_name"], sort=False, dropna=False)
    )

    contingent_sum_all = 0

    for (s_id, s_name), s_df in grouped_schools:
        s_region = next((x.strip() for x in s_df["region"] if str(x).strip()), "—")
        s_district = next((x.strip() for x in s_df["district"] if str(x).strip()), "—")
        s_settlement = next((x.strip() for x in s_df["settlement"] if str(x).strip()), "—")
        s_ownership = next((x.strip() for x in s_df["ownership_type"] if str(x).strip()), "—")

        s_contingent_num = pd.to_numeric(
            s_df["student_count"].astype(str).str.replace(" ", "", regex=False),
            errors="coerce",
        ).dropna()
        s_contingent = int(s_contingent_num.max()) if not s_contingent_num.empty else 0
        contingent_sum_all += s_contingent

        s_total = len(s_df)
        s_status = s_df["status"].str.lower()
        s_healthy = int(s_status.str.contains("исправ", na=False).sum())
        s_repair = int(s_status.str.contains("рем", na=False).sum())
        s_writeoff = int(s_status.str.contains("спис", na=False).sum())
        s_k_isp = (s_healthy / s_total * 100) if s_total > 0 else 0.0

        with st.container(border=True):
            st.subheader(f"{s_name} (ID: {s_id or '—'})")
            st.caption(
                f"Область: {s_region} | Район: {s_district} | Населенный пункт: {s_settlement} | "
                f"Форма собственности: {s_ownership}"
            )
            m1, m2, m3, m4, m5, m6 = st.columns(6)
            m1.metric("Контингент", f"{s_contingent} чел.")
            m2.metric("Всего техники", s_total)
            m3.metric("Исправно", s_healthy)
            m4.metric("Ремонт", s_repair)
            m5.metric("Списание", s_writeoff)
            m6.metric("Коэф. исправности", f"{s_k_isp:.1f}%")

    st.divider()

    # ==========================================
    # БЛОК 2 (ВНИЗУ): ОБЩАЯ СТАТИСТИКА И РЕЕСТР
    # ==========================================
    st.header("Общая статистика по всем школам")

    total_all = len(filtered_df)
    status_all = filtered_df["status"].str.lower()
    healthy_all = int(status_all.str.contains("исправ", na=False).sum())
    repair_all = int(status_all.str.contains("рем", na=False).sum())
    writeoff_all = int(status_all.str.contains("спис", na=False).sum())
    k_isp_all = (healthy_all / total_all * 100) if total_all > 0 else 0.0

    o1, o2, o3, o4, o5, o6 = st.columns(6)
    o1.metric("Школ в отчете", len(grouped_schools))
    o2.metric("Общий контингент", f"{contingent_sum_all} чел.")
    o3.metric("Всего единиц", total_all)
    o4.metric("Исправно", healthy_all)
    o5.metric("Требуют ремонта", repair_all)
    o6.metric("Общий коэф. исправности", f"{k_isp_all:.1f}%")

    st.caption(f"Подлежит списанию всего: {writeoff_all} ед.")

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.subheader("Всего техники по школам")
        if not filtered_df.empty and filtered_df["school_name"].str.strip().any():
            school_counts = filtered_df["school_name"].value_counts().reset_index()
            school_counts.columns = ["school_name", "count"]
            fig_schools = px.bar(
                school_counts,
                x="school_name",
                y="count",
                labels={"school_name": "Школа", "count": "Количество"},
                template="plotly_white",
            )
            st.plotly_chart(fig_schools, use_container_width=True)
        else:
            st.info("Нет данных по школам.")

    with col_g2:
        st.subheader("Распределение по категориям")
        if not filtered_df.empty and filtered_df["category"].str.strip().any():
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
        "inv_number",
        "status",
        "room",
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
        "inv_number": "Инвентарный номер",
        "status": "Статус",
        "room": "Кабинет",
        "year_of_purchase": "Год приобретения",
    }

    st.subheader("Общий реестр оборудования")
    st.dataframe(
        filtered_df[display_columns].rename(columns=column_labels),
        use_container_width=True,
        hide_index=True,
    )
