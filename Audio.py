# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import numpy as np
import io

# =============================================================================
# НАСТРОЙКА НА СТРАНИЦАТА
# =============================================================================
st.set_page_config(page_title="UNHCR България — Симулатор", layout="wide", initial_sidebar_state="expanded")

# =============================================================================
# 1. КАЛИБРИРАНИ КОНСТАНТИ
# =============================================================================
TOTAL_POPULATION_15_64 = 42183
TOTAL_ALL_AGES = 85965
BASE_WORKERS = 14951
BASE_FORMAL_WORKERS = 11458
BASE_GDP = 496250116
BASE_TAXES = 24302797
BASE_VAT = 121261996
MACRO_GVA = 44774.84
TAX_WEDGE = 0.346
MAX_GDP = 1188942254
NATIONAL_GAP = 692692139
IDEAL_EMP_RATE = 0.66

GDP_PER_WORKER = BASE_GDP / BASE_WORKERS
POT_PER_WORKER = MAX_GDP / (TOTAL_POPULATION_15_64 * IDEAL_EMP_RATE)
AVG_FORMAL_WAGE = BASE_TAXES / TAX_WEDGE / BASE_FORMAL_WORKERS
BASE_EMP_RATE = float(BASE_WORKERS / TOTAL_POPULATION_15_64 * 100)
BASE_FORMAL_RATE = float(BASE_FORMAL_WORKERS / BASE_WORKERS * 100)

GROUPS = {
    "Временна закрила": {"curr": 449184337, "gap": 422471448, "pop": 31040, "color": "#3182CE"},
    "Международна закрила": {"curr": 34379620, "gap": 97097872, "pop": 4258, "color": "#38A169"},
    "Търсещи закрила": {"curr": 12686159, "gap": 142076256, "pop": 5890, "color": "#DD6B20"},
    "Други": {"curr": 0, "gap": 31046563, "pop": 995, "color": "#805AD5"},
}

POLICIES = {
    "Езиков дивидент": {"gdp": 4184510, "tax": 970448, "workers": 0, "color": "#3182CE",
                        "desc": "Работещите под медианата вдигат производителност с 15% чрез владеене на български."},
    "Изсветляване на сивия сектор": {"gdp": 0, "tax": 6506871, "workers": 0, "color": "#DD6B20",
                                     "desc": "Всички работещи 'на черно' подписват договор. БВП не се мени — мени се фискалният улов."},
    "Детски градини (женски труд)": {"gdp": 69485236, "tax": 4834397, "workers": 1826, "color": "#38A169",
                                     "desc": "Заетостта при жените (23.6%) достига тази при мъжете (31.8%)."},
}

EUR = lambda x: f"€ {x:,.0f}".replace(",", " ")
NUM = lambda x: f"{x:,.0f}".replace(",", " ")


# =============================================================================
# ПОМОЩНИ ФУНКЦИИ ЗА HTML КАРТИ (Стиловете са запазени)
# =============================================================================
def card(title, value, delta, accent, delta_color="#38A169"):
    return f"""
    <div style="flex:1; min-width:210px; text-align:center; background:#fff; padding:20px 14px;
                border-radius:10px; box-shadow:0 4px 10px rgba(0,0,0,.06); border-top:5px solid {accent}; margin: 5px;">
        <h4 style="color:#718096; margin:0 0 10px 0; font-weight:500; font-size:12.5px;
                   text-transform:uppercase; letter-spacing:.4px;">{title}</h4>
        <div style="font-size:29px; font-weight:700; color:{accent};">{value}</div>
        <div style="color:{delta_color}; font-size:14px; margin-top:8px; font-weight:600;">{delta}</div>
    </div>"""


def shell(title, subtitle, body, bg="#f4f6f9"):
    return f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif; padding:24px; background:{bg};
                border-radius:12px; border:1px solid #e2e8f0; margin-top: 15px;">
        <h2 style="color:#1a202c; text-align:center; margin:0 0 6px 0; font-weight:600;">{title}</h2>
        <p style="text-align:center; color:#4a5568; margin:0 0 18px 0; font-size:14px;">{subtitle}</p>
        <hr style="border:0; border-top:1px solid #cbd5e0; margin-bottom:22px;">
        {body}
    </div>"""


# =============================================================================
# ЕКСПОРТ КЪМ POWER BI (В ПАМЕТТА)
# =============================================================================
@st.cache_data
def get_powerbi_excel():
    output = io.BytesIO()

    params = pd.DataFrame([
        ("TOTAL_POP_15_64", TOTAL_POPULATION_15_64), ("TOTAL_ALL_AGES", TOTAL_ALL_AGES),
        ("BASE_WORKERS", BASE_WORKERS), ("BASE_FORMAL_WORKERS", BASE_FORMAL_WORKERS),
        ("BASE_GDP", BASE_GDP), ("BASE_DIRECT_TAXES", BASE_TAXES), ("BASE_VAT", BASE_VAT),
        ("MACRO_GVA", MACRO_GVA), ("TAX_WEDGE", TAX_WEDGE), ("MAX_GDP", MAX_GDP),
        ("NATIONAL_GAP", NATIONAL_GAP), ("IDEAL_EMP_RATE", IDEAL_EMP_RATE),
        ("GDP_PER_WORKER", round(GDP_PER_WORKER, 2)), ("POT_PER_WORKER", round(POT_PER_WORKER, 2)),
        ("AVG_FORMAL_WAGE", round(AVG_FORMAL_WAGE, 2)),
        ("BASE_EMP_RATE", round(BASE_EMP_RATE / 100, 6)),
        ("BASE_FORMAL_RATE", round(BASE_FORMAL_RATE / 100, 6)),
    ], columns=["Параметър", "Стойност"])

    groups_df = pd.DataFrame([
        {"Група": g, "БВП_текущ": d["curr"], "Пропуснати_ползи_GAP": d["gap"],
         "Население_15_64": d["pop"], "Цвят": d["color"]} for g, d in GROUPS.items()])

    micro_df = pd.DataFrame([
        {"Политика": k, "Ефект_БВП_100": v["gdp"], "Ефект_Данъци_100": v["tax"],
         "Нови_работници_100": v["workers"], "Описание": v["desc"]} for k, v in POLICIES.items()])

    curve = []
    r = BASE_EMP_RATE
    while r <= 66.0001:
        w = max(BASE_WORKERS, round(TOTAL_POPULATION_15_64 * r / 100))
        curve.append({"Равнище_заетост_%": round(r, 1), "Работещи": w,
                      "Нови_работници": w - BASE_WORKERS,
                      "БВП": round(w * GDP_PER_WORKER),
                      "БВП_при_пълно_качество": round(w * POT_PER_WORKER),
                      "Преки_данъци": round(w * (BASE_FORMAL_RATE / 100) * AVG_FORMAL_WAGE * TAX_WEDGE)})
        r += 0.2
    curve = pd.DataFrame(curve)

    sens = pd.DataFrame([
        {"Успеваемост_%": s, "Група": g, "БВП_текущ": d["curr"],
         "Възвърнати_ползи": round(d["gap"] * s / 100),
         "Достигнат_БВП": round(d["curr"] + d["gap"] * s / 100)}
        for s in range(0, 101, 5) for g, d in GROUPS.items()])

    fiscal = pd.DataFrame([
        ("Приходи", "Преки данъци и осигуровки", BASE_TAXES, 1),
        ("Приходи", "Косвени данъци (ДДС)", BASE_VAT, 1),
        ("Разходи", "Директни социални помощи", 341301, -1),
        ("Разходи", "Субсидии за настаняване", 476298, -1),
        ("Разходи", "Публични услуги", 134535225, -1),
    ], columns=["Тип", "Категория", "Сума", "Знак"])

    with pd.ExcelWriter(output, engine="openpyxl") as w:
        params.to_excel(w, "PARAM_Параметри", index=False)
        groups_df.to_excel(w, "DIM_Групи", index=False)
        micro_df.to_excel(w, "FACT_Микрополитики", index=False)
        curve.to_excel(w, "FACT_Крива_заетост", index=False)
        sens.to_excel(w, "FACT_Чувствителност", index=False)
        fiscal.to_excel(w, "FACT_Фискален_баланс", index=False)
        pd.DataFrame({"Стойност": range(0, 101)}).to_excel(w, "HELP_Скала_0_100", index=False)

    return output.getvalue()


# =============================================================================
# ГЛАВЕН ИНТЕРФЕЙС НА ПРИЛОЖЕНИЕТО
# =============================================================================

st.title("UNHCR България — Оценка на макроикономическия принос и фискалния ефект от бежанците в България.")
st.markdown("### ИНТЕРАКТИВЕН СИМУЛАТОР")

# Създаване на табовете
tab1, tab2, tab3 = st.tabs(["1 · Само количество", "2 · Чувствителност", "3 · Микро-политики"])

# =============================================================================
# МОДУЛ 1 — КОЛИЧЕСТВЕН СЦЕНАРИЙ
# =============================================================================
with tab1:
    st.markdown("#### Контролен панел — количество")
    col1, col2, col3 = st.columns(3)
    with col1:
        emp_rate = st.slider("🎯 Равнище на заетост (%):", min_value=float(round(BASE_EMP_RATE, 1)), max_value=66.0,
                             value=float(round(BASE_EMP_RATE, 1)), step=0.1)
    with col2:
        marginal = st.slider("⚖️ Маргинална производителност:", min_value=0.70, max_value=1.20, value=1.00, step=0.05)
    with col3:
        formal_rate = st.slider("☀️ Дял формална заетост (%):", min_value=float(round(BASE_FORMAL_RATE, 1)),
                                max_value=100.0, value=float(round(BASE_FORMAL_RATE, 1)), step=0.5)

    # Изчисления
    workers = max(BASE_WORKERS, round(TOTAL_POPULATION_15_64 * emp_rate / 100.0))
    new_workers = workers - BASE_WORKERS
    gdp = BASE_GDP + new_workers * GDP_PER_WORKER * marginal
    gdp_gain = gdp - BASE_GDP
    formal_workers = max(BASE_FORMAL_WORKERS, round(workers * formal_rate / 100.0))
    taxes = formal_workers * AVG_FORMAL_WAGE * TAX_WEDGE
    tax_gain = taxes - BASE_TAXES
    vat = BASE_VAT * (workers / BASE_WORKERS)
    vat_gain = vat - BASE_VAT
    share_of_max = gdp / MAX_GDP * 100

    # Визуализация
    body1 = f"""
    <div style="display:flex; gap:16px; flex-wrap:wrap; justify-content:center;">
        {card("Реално работещи", NUM(workers), f"📈 + {NUM(new_workers)} нови работни места", "#2B6CB0")}
        {card("Годишен принос към БВП", EUR(gdp), f"📈 + {EUR(gdp_gain)}", "#2F855A")}
        {card("Преки данъци и осигуровки", EUR(taxes), f"💰 + {EUR(tax_gain)}", "#C05621", "#DD6B20")}
        {card("Косвени данъци (ДДС)", EUR(vat), f"🛒 + {EUR(vat_gain)}", "#6B46C1", "#805AD5")}
    </div>
    <div style="margin-top:18px; background:#fff; border-left:5px solid #2B6CB0; padding:14px 18px;
                border-radius:8px; color:#2d3748; font-size:13.5px; line-height:1.6; box-shadow:0 2px 5px rgba(0,0,0,.05);">
        При <b>{emp_rate:.1f}%</b> заетост и непроменени условия на пазара на труда 
        приносът достига <b>{share_of_max:.1f}%</b> от Сценарий Максимум ({EUR(MAX_GDP)}).
        Остатъкът от <b>{EUR(MAX_GDP - gdp)}</b> може да се отключи само чрез мерки за 
        качеството на заетостта, не чрез броя работещи.
    </div>"""

    st.markdown(shell("📈 Сценарий „само количество“",
                      "Какво печели икономиката, ако единственото, което се променя, е броят работещи бежанци.", body1),
                unsafe_allow_html=True)

# =============================================================================
# МОДУЛ 2 — АНАЛИЗ НА ЧУВСТВИТЕЛНОСТТА
# =============================================================================
with tab2:
    st.markdown("#### Контролен панел — чувствителност")
    col1, col2 = st.columns([1, 2])
    with col1:
        success_rate = st.slider("🎯 Успеваемост на политиките (%):", min_value=0, max_value=100, value=50, step=1)
    with col2:
        selected = st.multiselect("Групи в обхвата:", options=list(GROUPS.keys()), default=list(GROUPS.keys()))

    # Изчисления
    s = success_rate / 100.0
    sel = selected if selected else list(GROUPS.keys())
    curr = sum(GROUPS[g]["curr"] for g in sel)
    gap = sum(GROUPS[g]["gap"] for g in sel)
    recovered = gap * s
    achieved = curr + recovered
    roi = recovered / gap * 100 if gap else 0

    # Визуализация
    cards2 = "".join([
        card("Гарантиран текущ БВП", EUR(curr), "калибрирана база", "#475569", "#94A3B8"),
        card("Възвърнати пропуснати ползи", EUR(recovered), f"🔓 {roi:.0f}% от {EUR(gap)} потенциал", "#059669"),
        card("Общо достигнат БВП", EUR(achieved), f"при {success_rate}% успеваемост", "#1D4ED8", "#64748B"),
    ])

    rows = ""
    for g in sel:
        d = GROUPS[g]
        g_rec = d["gap"] * s
        rows += f"""
        <div style="flex:1; min-width:190px; background:#fff; padding:16px 14px; border-radius:8px;
                    border-left:5px solid {d['color']}; box-shadow:0 2px 6px rgba(0,0,0,.05); margin: 5px;">
            <div style="font-size:11.5px; color:#64748B; font-weight:700; text-transform:uppercase;
                        margin-bottom:8px;">{g}</div>
            <div style="font-size:19px; font-weight:800; color:{d['color']};">+ {EUR(g_rec)}</div>
            <div style="font-size:11.5px; color:#94A3B8; margin-top:6px;">
                Нов БВП: <span style="color:#475569; font-weight:600;">{EUR(d['curr'] + g_rec)}</span><br>
                Пълен GAP: {EUR(d['gap'])} · ~{NUM(d['pop'])} души
            </div>
        </div>"""

    body2 = f"""
    <div style="display:flex; gap:16px; flex-wrap:wrap; margin-bottom:26px; justify-content:center;">{cards2}</div>
    <h3 style="color:#334155; border-bottom:2px solid #E2E8F0; padding-bottom:8px; font-size:17px; margin-top:20px;">
        Разбивка на възвърнатите ползи по правен статут</h3>
    <div style="display:flex; gap:14px; flex-wrap:wrap; margin-top:16px;">{rows}</div>"""

    st.markdown(shell("🎯 Анализ на чувствителността",
                      f"Каква част от неизползвания потенциал се отключва при {success_rate}% успеваемост на политиките.",
                      body2, bg="#f8fafc"), unsafe_allow_html=True)

# =============================================================================
# МОДУЛ 3 — СИМУЛАТОР НА МИКРО-ПОЛИТИКИ
# =============================================================================
with tab3:
    st.markdown("#### Контролен панел — микро-политики")
    col1, col2, col3 = st.columns(3)
    with col1:
        p_lang = st.slider("🗣️ Езикови курсове (%):", 0, 100, 100, 5)
    with col2:
        p_form = st.slider("☀️ Изсветляване (%):", 0, 100, 100, 5)
    with col3:
        p_child = st.slider("👶 Детски градини (%):", 0, 100, 100, 5)

    # Изчисления
    shares = {"Езиков дивидент": p_lang / 100.0,
              "Изсветляване на сивия сектор": p_form / 100.0,
              "Детски градини (женски труд)": p_child / 100.0}

    tot_gdp = sum(POLICIES[k]["gdp"] * v for k, v in shares.items())
    tot_tax = sum(POLICIES[k]["tax"] * v for k, v in shares.items())
    tot_wrk = sum(POLICIES[k]["workers"] * v for k, v in shares.items())

    # Визуализация
    cards3 = "".join([
        card("Нови работници", NUM(tot_wrk), "активирани неактивни", "#2B6CB0"),
        card("Допълнителен БВП", EUR(tot_gdp), f"📈 {tot_gdp / BASE_GDP * 100:.1f}% ръст спрямо базата", "#2F855A"),
        card("Нови приходи в бюджета", EUR(tot_tax), "💰 преки данъци и осигуровки", "#C05621", "#DD6B20"),
    ])

    rows_html = ""
    for name, share in shares.items():
        p = POLICIES[name]
        rows_html += f"""
        <tr style="border-bottom:1px solid #EDF2F7; background:#fff;">
            <td style="padding:11px 15px; border-left:4px solid {p['color']};">
                <b style="color:#2D3748;">{name}</b><br>
                <span style="font-size:11.5px; color:#718096;">{p['desc']}</span></td>
            <td style="padding:11px 15px; text-align:center; color:#4A5568; font-weight:600;">{share * 100:.0f}%</td>
            <td style="padding:11px 15px; text-align:right; color:#2F855A; font-weight:700;">{EUR(p['gdp'] * share)}</td>
            <td style="padding:11px 15px; text-align:right; color:#C05621; font-weight:700;">{EUR(p['tax'] * share)}</td>
        </tr>"""

    body3 = f"""
    <div style="display:flex; gap:16px; flex-wrap:wrap; margin-bottom:24px; justify-content:center;">{cards3}</div>
    <table style="width:100%; border-collapse:collapse; border-radius:8px; overflow:hidden; box-shadow:0 2px 8px rgba(0,0,0,.05); font-size:13.5px;">
        <thead><tr style="background:#EDF2F7; color:#4A5568; font-size:11.5px; text-transform:uppercase;">
            <th style="padding:11px 15px; text-align:left;">Политика</th>
            <th style="padding:11px 15px; text-align:center;">Изпълнение</th>
            <th style="padding:11px 15px; text-align:right;">Ефект върху БВП</th>
            <th style="padding:11px 15px; text-align:right;">Ефект върху бюджета</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table>
    <div style="margin-top:16px; background:#FFFBEB; border-left:5px solid #D97706; padding:13px 17px;
                border-radius:8px; color:#78350F; font-size:12.5px; line-height:1.6; box-shadow:0 2px 5px rgba(0,0,0,.05);">
        <b>Внимание при сумиране:</b> политиката „Детски градини“ добавя работници и частично
        се припокрива със сценария „само количество“. Не събирайте двата резултата без корекция.
    </div>"""

    st.markdown(shell("🧩 Симулатор на микро-политики",
                      "Възвръщаемост на конкретни държавни програми при различна степен на изпълнение.", body3,
                      bg="#f7fafc"), unsafe_allow_html=True)