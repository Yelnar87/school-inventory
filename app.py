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
st.markdown("Данные загружаются и объединяются из 5 таблиц Google Sheets в формате CSV.")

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

    # Если наименование школы в строках не заполнено, подставим номер таблицы
    df["school_name"] = df["school_name"].apply(
        lambda v: str(v).strip() if str(v).strip() else f"Школа {source_index}"
    )

    df = df[
        (df["category"].str.strip() != "") | (df["inv_number"].str.strip() != "")
    ].copy()
    return df


@st.cache_data(ttl=15)
def load_five_schools(urls: list[str]) -> tuple[pd.DataFrame, list[str]]:
    frames = []
    loaded_sources = []

    for idx, url in enumerate(urls, start=1):
        clean_url = (url or "").strip()
        if not clean_url or "ШКОЛА_" in clean_url and "_ID" in clean_url:
            continue
        try:
            raw = pd.read_csv(clean_url, dtype=str)
            norm = normalize_sheet_df(raw, idx)
            if not norm.empty:
                frames.append(norm)
                loaded_sources.append(f"Таблица {idx}")
        except Exception as exc:
            loaded_sources.append(f"Таблица {idx} (ошибка: {exc})")

    if not frames:
        return pd.DataFrame(columns=REQUIRED_COLS), loaded_sources

    combined = pd.concat(frames, ignore_index=True)
    return combined, loaded_sources


df, loaded_sources = load_five_schools(SCHOOL_CSV_URLS)

if df.empty:
    st.warning(
        "Данные по 5 школам еще не загружены. "
        "Добавьте ссылки на CSV в список `SCHOOL_CSV_URLS` в файле `app.py` и убедитесь, "
        "что таблицы опубликованы в формате CSV."
    )
else:
    # Фильтры на боковой панели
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

    # Сведения об организациях и совокупный контингент
    unique_schools_df = filtered_df.copy()
    unique_schools_df["_contingent_num"] = pd.to_numeric(
        unique_schools_df["student_count"].astype(str).str.replace(" ", "", regex=False),
        errors="coerce",
    ).fillna(0)

    school_contingent_df = (
        unique_schools_df.groupby(["school_id", "school_name", "ownership_type"], dropna=False)[
            "_contingent_num"
        ]
        .max()
        .reset_index()
    )
    contingent_total = int(school_contingent_df["_contingent_num"].sum())
    active_schools_count = len(school_contingent_df)

    school_names = [s.strip() for s in filtered_df["school_name"].unique() if str(s).strip()]
    ownership_list = [
        s.strip() for s in filtered_df["ownership_type"].unique() if str(s).strip()
    ]

    info_col1, info_col2, info_col3 = st.columns([2, 2, 1])
    with info_col1:
        st.info(
            f"**Школ в выборке:** {active_schools_count}\n\n"
            f"**Список школ:** {', '.join(school_names) if school_names else 'Не указано'}"
        )
    with info_col2:
        st.info(
            f"**Формы собственности:** {', '.join(ownership_list) if ownership_list else 'Не указано'}\n\n"
            f"**Подключено источников:** {', '.join(loaded_sources) if loaded_sources else '—'}"
        )
    with info_col3:
        st.metric("Контингент учащихся", f"{contingent_total} чел.")

    # Показатели технического состояния по всем выбранным школам
    total = len(filtered_df)
    status_series = filtered_df["status"].str.lower()
    healthy = int(status_series.str.contains("исправ", na=False).sum())
    repair = int(status_series.str.contains("рем", na=False).sum())
    writeoff = int(status_series.str.contains("спис", na=False).sum())
    k_isp = (healthy / total * 100) if total > 0 else 0.0

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Всего единиц", total)
    col2.metric("Исправно", healthy)
    col3.metric("Требуют ремонта", repair)
    col4.metric("Подлежат списанию", writeoff)
    col5.metric("Коэф. исправности", f"{k_isp:.1f}%")

    st.divider()

    # Графики по 5 школам
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.subheader("Количество техники по школам")
        if not filtered_df.empty and filtered_df["school_name"].str.strip().any():
            school_counts = filtered_df["school_name"].value_counts().reset_index()
            school_counts.columns = ["school_name", "count"]
            fig_schools = px.bar(
                school_counts,
                x="school_name",
                y="count",
                labels={"school_name": "Школа", "count": "Количество единиц"},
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

    st.divider()

    # Сводка по каждой школе
    st.subheader("Сводка по школам")
    summary_rows = []
    for _, s_row in school_contingent_df.iterrows():
        s_name = s_row["school_name"]
        s_df = filtered_df[filtered_df["school_name"] == s_name]
        s_total = len(s_df)
        s_healthy = int(s_df["status"].str.lower().str.contains("исправ", na=False).sum())
        s_k_isp = (s_healthy / s_total * 100) if s_total > 0 else 0.0
        summary_rows.append(
            {
                "ID школы": s_row["school_id"],
                "Наименование школы": s_name,
                "Форма собственности": s_row["ownership_type"],
                "Контингент учащихся": int(s_row["_contingent_num"]),
                "Всего техники": s_total,
                "Исправно": s_healthy,
                "Коэф. исправности (%)": round(s_k_isp, 1),
            }
        )

    if summary_rows:
        st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    st.divider()

    # Общий реестр без наименования оборудования (name)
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

    st.subheader("Общий реестр оборудования (5 школ)")
    st.dataframe(
        filtered_df[display_columns].rename(columns=column_labels),
        use_container_width=True,
        hide_index=True,
    )
