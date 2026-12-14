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

PAGES = ["Данные по школам", "Статистика по школам", "Общая статистика"]


def is_computer_equipment(category: str) -> bool:
    val = str(category).strip().lower()
    return any(k in val for k in COMPUTER_KEYWORDS)


def is_interactive_equipment(category: str) -> bool:
    val = str(category).strip().lower()
    return any(k in val for k in INTERACTIVE_KEYWORDS)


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
        round(contingent / healthy_comp, 1) if healthy_comp >
