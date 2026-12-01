# -*- coding: utf-8 -*-
"""
ВКБООН България — Нереализираният потенциал на бежанците в България
Интерактивен симулатор към доклада (BG / EN).

Всички константи са взети от модела (UNHCR_Model4.ipynb, merged_model_v4.xlsx)
и съвпадат с публикуваните в доклада стойности. Езикът се избира от страничната
лента или с параметър в адреса: ?lang=en / ?lang=bg
"""
import streamlit as st

st.set_page_config(page_title="UNHCR Bulgaria — Scenario simulator", layout="wide",
                   initial_sidebar_state="expanded")

# =============================================================================
# 1. КАЛИБРИРАНИ КОНСТАНТИ (от модела)
# =============================================================================
TOTAL_POPULATION_15_64 = 42183          # трудоспособно население (15–64 г.)
TOTAL_ALL_AGES         = 85965          # генерална съвкупност
BASE_WORKERS           = 14951          # реално работещи (калибрирани към ИА ГИТ)
BASE_FORMAL_WORKERS    = 11458          # регистрирани трудови договори (ИА ГИТ)
BASE_GDP               = 496_250_116    # текущ принос към БВП (Стъпка В, сценарий „Максимум“ – база)
BASE_TAXES             = 24_302_797     # преки данъци и осигуровки
BASE_VAT               = 121_261_996    # ДДС от потреблението на общността
TAX_WEDGE              = 0.346          # данъчно-осигурителна тежест
MAX_GDP                = 1_188_942_254  # сценарий „Максимум“
NATIONAL_GAP           = 692_692_139    # нереализиран потенциал
IDEAL_EMP_RATE         = 0.66           # целево равнище на заетост
PSI_CURRENT            = 0.88           # среднопретеглен коефициент на производителност ψ

# Сценарий 2 „Само количество“ (клетка „Ефектът на количеството спрямо качеството“):
# всеки нов работещ добавя по 31 544.70 € (= 471 624 775 € / 14 951 души) при
# запазване на днешната структура на заетостта. При 66% заетост това дава
# +406.6 млн. € и общо 902.9 млн. € – стойностите от доклада.
NEW_WORKER_GDP = 471_624_775 / BASE_WORKERS

# Сценарий 1 „Само качество“: ψ → 1.0 за всички под средното за сектора дава
# +92 585 618 € за днешните 14 951 работещи (= +19.6%).
QUALITY_GAIN_TOTAL      = 92_585_618
QUALITY_GAIN_PER_WORKER = QUALITY_GAIN_TOTAL / BASE_WORKERS
QUALITY_RATIO           = QUALITY_GAIN_TOTAL / 471_624_775   # ръст на доходите от труд при ψ → 1.0

AVG_FORMAL_WAGE  = BASE_TAXES / TAX_WEDGE / BASE_FORMAL_WORKERS
BASE_EMP_RATE    = BASE_WORKERS / TOTAL_POPULATION_15_64 * 100      # 35.4%
BASE_FORMAL_RATE = BASE_FORMAL_WORKERS / BASE_WORKERS * 100         # 76.6%

# Фигура 20 от доклада: текущ принос, пропуснати ползи и трудоспособни по статут
GROUPS = {
    "tp":    {"curr": 449_184_337, "gap": 422_471_448, "pop": 31040, "color": "#0072BC"},
    "asy":   {"curr":  12_686_159, "gap": 142_076_256, "pop":  5890, "color": "#DD6B20"},
    "ip":    {"curr":  34_379_620, "gap":  97_097_872, "pop":  4258, "color": "#38A169"},
    "other": {"curr":           0, "gap":  31_046_563, "pop":   995, "color": "#718096"},
}

# Фигура 21 от доклада: ефект при пълно изпълнение на мярката (100%)
POLICIES = {
    "lang":  {"gdp":  4_184_510, "tax":   970_448, "color": "#0072BC"},
    "form":  {"gdp":          0, "tax": 6_506_871, "color": "#DD6B20"},
    "child": {"gdp": 69_485_236, "tax": 4_834_397, "color": "#38A169"},
}

# =============================================================================
# 2. ТЕКСТОВЕ (терминологията следва българската и английската версия на доклада)
# =============================================================================
T = {
 "bg": {
  "lang_label": "Език / Language",
  "title": "Нереализираният потенциал на бежанците в България",
  "subtitle": "ВКБООН България · Интерактивен симулатор към доклада „Оценка на макроикономическия принос и фискалния ефект от бежанците в България“",
  "tabs": ["1 · Заетост и производителност", "2 · Анализ на чувствителността", "3 · Микрополитики"],
  # Модул 1
  "m1_panel": "Контролен панел — заетост и производителност",
  "m1_emp": "🎯 Равнище на заетост (%)",
  "m1_emp_help": "Днес: 35.4% (14 951 реално работещи). Целево равнище в модела: 66%.",
  "m1_psi": "⚖️ Коефициент на производителност ψ",
  "m1_psi_help": "ψ = 0.88 – днешното равнище (бежанците генерират 88% от добавената стойност на местен работник в същия сектор). ψ = 1.00 – средното за сектора (сценарий „Само качество“).",
  "m1_formal": "☀️ Дял на формалната заетост (%)",
  "m1_formal_help": "Днес: 76.6% (11 458 регистрирани трудови договора).",
  "m1_title": "📈 Заетост и производителност",
  "m1_sub": "Как се променят БВП, преките данъци и приходите от ДДС при по-висока заетост и по-добра производителност.",
  "c_workers": "Реално работещи", "c_workers_d": "+ {n} спрямо днес",
  "c_gdp": "Годишен принос към БВП",
  "c_tax": "Преки данъци и осигуровки",
  "c_vat": "Косвени данъци (ДДС)",
  "m1_note": "При <b>{emp}%</b> заетост и ψ = <b>{psi}</b> приносът достига <b>{share}%</b> от сценарий „Максимум“ ({max}). "
             "Останалите <b>{rest}</b> изискват и пълно работно време и пълноценно използване на образованието и квалификацията – мерки, които този модул не симулира.",
  "m1_anchor": "Ориентири от доклада: сценарий „Само качество“ – заетост 35.4%, ψ = 1.00 → 588.8 млн. €; сценарий „Само количество“ – заетост 66%, ψ = 0.88 → 902.9 млн. €.",
  "m1_vat_note": "ДДС се изчислява при допускане, че потреблението на общността расте пропорционално на приноса ѝ към БВП.",
  # Модул 2
  "m2_panel": "Контролен панел — чувствителност",
  "m2_success": "🎯 Успеваемост на политиките (%)",
  "m2_success_help": "Каква част от разстоянието до сценарий „Максимум“ е изминато – не дял на заетите.",
  "m2_groups": "Групи в обхвата",
  "m2_title": "🎯 Анализ на чувствителността",
  "m2_sub": "Каква част от нереализирания потенциал се превръща в реален БВП при {s}% успеваемост на политиките.",
  "c_curr": "Текущ принос към БВП", "c_curr_d": "калибрирана база",
  "c_rec": "Възвърнати пропуснати ползи", "c_rec_d": "{p}% от {gap} потенциал",
  "c_ach": "Общо достигнат принос към БВП", "c_ach_d": "при {s}% успеваемост",
  "m2_break": "Разбивка на възвърнатите ползи по правен статут",
  "m2_new": "Нов принос към БВП", "m2_full": "Пропуснати ползи (100%)", "m2_people": "души",
  "m2_other_note": "* „Други/неуточнени“ е остатъчна група и стойностите са ориентировъчни.",
  "groups": {"tp": "Временна закрила", "asy": "Търсещи закрила", "ip": "Международна закрила", "other": "Други/неуточнени*"},
  # Модул 3
  "m3_panel": "Контролен панел — микрополитики",
  "m3_title": "🧩 Микрополитики",
  "m3_sub": "Икономически и фискален ефект от три конкретни мерки при различна степен на изпълнение. При 100% стойностите съвпадат с доклада.",
  "c_add_gdp": "Допълнителен принос към БВП", "c_add_gdp_d": "{p}% ръст спрямо текущия принос",
  "c_add_tax": "Допълнителни приходи в бюджета", "c_add_tax_d": "преки данъци и осигуровки",
  "th": ["Мярка", "Изпълнение", "Ефект върху БВП", "Фискален ефект"],
  "pol": {
    "lang":  ("🗣️ Езиково обучение (%)", "Езиково обучение",
              "Работещите с доходи под медианата повишават производителността си с 15% чрез владеене на български език, без паралелно признаване на квалификации."),
    "form":  ("☀️ Формализиране (%)", "Формализиране на неформалната заетост",
              "Неформално заетите (близо 3 500 души) преминават към трудов договор. Приносът към БВП не се променя – променят се данъчно-осигурителните приходи."),
    "child": ("👶 Достъп до детски заведения (%)", "Достъп до детски заведения",
              "Равнището на заетост при жените се изравнява с това при мъжете – до 1 826 нови работещи жени."),
  },
  "footer": "Източник: модел на ЕСТАТ за ВКБООН България по данни от SEIS 2025, НСИ, ИА ГИТ и ДАБ. Методологията е описана в Приложение 1 към доклада.",
  "mln": "{v} млн. €",
 },
 "en": {
  "lang_label": "Език / Language",
  "title": "The Untapped Potential of Refugees in Bulgaria",
  "subtitle": "UNHCR Bulgaria · Interactive simulator accompanying the report “Assessment of the Macroeconomic Contribution and Fiscal Impact of Refugees in Bulgaria”",
  "tabs": ["1 · Employment and productivity", "2 · Sensitivity analysis", "3 · Micro-policies"],
  "m1_panel": "Control panel — employment and productivity",
  "m1_emp": "🎯 Employment rate (%)",
  "m1_emp_help": "Today: 35.4% (14,951 refugees actually in work). Target rate in the model: 66%.",
  "m1_psi": "⚖️ Productivity coefficient ψ",
  "m1_psi_help": "ψ = 0.88 – today's level (refugees generate 88% of the value added of a local worker in the same sector). ψ = 1.00 – the sector average (the “Quality only” scenario).",
  "m1_formal": "☀️ Share of formal employment (%)",
  "m1_formal_help": "Today: 76.6% (11,458 registered employment contracts).",
  "m1_title": "📈 Employment and productivity",
  "m1_sub": "How GDP, direct taxes and VAT revenue change with higher employment and better productivity.",
  "c_workers": "Refugees actually in work", "c_workers_d": "+ {n} compared with today",
  "c_gdp": "Annual contribution to GDP",
  "c_tax": "Direct taxes and social security contributions",
  "c_vat": "Indirect taxes (VAT)",
  "m1_note": "At an employment rate of <b>{emp}%</b> and ψ = <b>{psi}</b>, the contribution reaches <b>{share}%</b> of the “Maximum” scenario ({max}). "
             "The remaining <b>{rest}</b> also require full-time work and full use of education and qualifications – measures this module does not simulate.",
  "m1_anchor": "Reference points from the report: “Quality only” scenario – employment 35.4%, ψ = 1.00 → €588.8 million; “Quantity only” scenario – employment 66%, ψ = 0.88 → €902.9 million.",
  "m1_vat_note": "VAT is calculated on the assumption that the community's consumption grows in proportion to its contribution to GDP.",
  "m2_panel": "Control panel — sensitivity",
  "m2_success": "🎯 Policy success rate (%)",
  "m2_success_help": "The share of the distance to the “Maximum” scenario that is closed – not the share of people employed.",
  "m2_groups": "Groups covered",
  "m2_title": "🎯 Sensitivity analysis",
  "m2_sub": "What share of the untapped potential turns into actual GDP at a {s}% policy success rate.",
  "c_curr": "Current contribution to GDP", "c_curr_d": "calibrated baseline",
  "c_rec": "Benefits recovered", "c_rec_d": "{p}% of {gap} potential",
  "c_ach": "Total contribution to GDP achieved", "c_ach_d": "at {s}% success",
  "m2_break": "Benefits recovered by legal status",
  "m2_new": "New contribution to GDP", "m2_full": "Forgone benefits (100%)", "m2_people": "people",
  "m2_other_note": "* “Other/unspecified” is a residual group and the values are indicative.",
  "groups": {"tp": "Temporary protection", "asy": "Asylum-seekers", "ip": "International protection", "other": "Other/unspecified*"},
  "m3_panel": "Control panel — micro-policies",
  "m3_title": "🧩 Micro-policies",
  "m3_sub": "The economic and fiscal effect of three specific measures at different levels of implementation. At 100%, the values match the report.",
  "c_add_gdp": "Additional contribution to GDP", "c_add_gdp_d": "{p}% growth on the current contribution",
  "c_add_tax": "Additional budget revenue", "c_add_tax_d": "direct taxes and social security contributions",
  "th": ["Measure", "Implementation", "Effect on GDP", "Fiscal effect"],
  "pol": {
    "lang":  ("🗣️ Language training (%)", "Language training",
              "Workers earning below the median raise their productivity by 15% through proficiency in Bulgarian, without parallel recognition of qualifications."),
    "form":  ("☀️ Formalisation (%)", "Formalising informal employment",
              "Informally employed people (nearly 3,500) move to an employment contract. The contribution to GDP does not change – tax and social security revenue does."),
    "child": ("👶 Access to childcare (%)", "Access to childcare facilities",
              "Women's employment rate is brought into line with men's – up to 1,826 additional women in work."),
  },
  "footer": "Source: ESTAT model for UNHCR Bulgaria based on SEIS 2025, NSI, General Labour Inspectorate and State Agency for Refugees data. The methodology is described in Annex 1 to the report.",
  "mln": "€{v} million",
 },
}

# =============================================================================
# 3. ЕЗИК
# =============================================================================
qp = st.query_params.get("lang", "bg")
default_idx = 1 if str(qp).lower().startswith("en") else 0
lang_choice = st.sidebar.radio("Език / Language", ["Български", "English"], index=default_idx)
L = "en" if lang_choice == "English" else "bg"
st.query_params["lang"] = L
t = T[L]

def num(x):
    s = f"{x:,.0f}"
    return s.replace(",", " ") if L == "bg" else s

def dec(x, d=1):
    return f"{x:.{d}f}"

def mln(x, signed=False):
    v = f"{abs(x) / 1e6:,.1f}"
    if L == "bg":
        v = v.replace(",", " ")
    s = t["mln"].format(v=v)
    if signed:
        s = ("+ " if x >= 0 else "− ") + s
    return s

# =============================================================================
# 4. HTML ЕЛЕМЕНТИ
# =============================================================================
def card(title, value, delta, accent, delta_color="#38A169"):
    return f"""
    <div style="flex:1; min-width:210px; text-align:center; background:#fff; padding:20px 14px;
                border-radius:10px; box-shadow:0 4px 10px rgba(0,0,0,.06); border-top:5px solid {accent}; margin:5px;">
        <h4 style="color:#718096; margin:0 0 10px 0; font-weight:500; font-size:12.5px;
                   text-transform:uppercase; letter-spacing:.4px;">{title}</h4>
        <div style="font-size:27px; font-weight:700; color:{accent};">{value}</div>
        <div style="color:{delta_color}; font-size:14px; margin-top:8px; font-weight:600;">{delta}</div>
    </div>"""

def shell(title, subtitle, body, bg="#f4f6f9"):
    return f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif; padding:24px; background:{bg};
                border-radius:12px; border:1px solid #e2e8f0; margin-top:15px;">
        <h2 style="color:#1a202c; text-align:center; margin:0 0 6px 0; font-weight:600;">{title}</h2>
        <p style="text-align:center; color:#4a5568; margin:0 0 18px 0; font-size:14px;">{subtitle}</p>
        <hr style="border:0; border-top:1px solid #cbd5e0; margin-bottom:22px;">
        {body}
    </div>"""

def note(html, color="#0072BC"):
    return f"""<div style="margin-top:18px; background:#fff; border-left:5px solid {color}; padding:14px 18px;
                border-radius:8px; color:#2d3748; font-size:13.5px; line-height:1.6;
                box-shadow:0 2px 5px rgba(0,0,0,.05);">{html}</div>"""

# =============================================================================
# 5. ИНТЕРФЕЙС
# =============================================================================
st.title(t["title"])
st.caption(t["subtitle"])
tab1, tab2, tab3 = st.tabs(t["tabs"])

# ---------------------------------------------------------------- Модул 1
with tab1:
    st.markdown(f"#### {t['m1_panel']}")
    c1, c2, c3 = st.columns(3)
    with c1:
        emp_rate = st.slider(t["m1_emp"], min_value=round(BASE_EMP_RATE, 1), max_value=66.0,
                             value=round(BASE_EMP_RATE, 1), step=0.1, format="%.1f", help=t["m1_emp_help"])
    with c2:
        psi = st.slider(t["m1_psi"], min_value=PSI_CURRENT, max_value=1.00, value=PSI_CURRENT,
                        step=0.01, format="%.2f", help=t["m1_psi_help"])
    with c3:
        formal_rate = st.slider(t["m1_formal"], min_value=round(BASE_FORMAL_RATE, 1), max_value=100.0,
                                value=round(BASE_FORMAL_RATE, 1), step=0.5, format="%.1f", help=t["m1_formal_help"])

    closure = (psi - PSI_CURRENT) / (1.0 - PSI_CURRENT)          # 0 = днес, 1 = ψ → 1.0
    workers = max(BASE_WORKERS, round(TOTAL_POPULATION_15_64 * emp_rate / 100.0))
    new_workers = workers - BASE_WORKERS
    gdp = BASE_GDP + new_workers * NEW_WORKER_GDP + closure * workers * QUALITY_GAIN_PER_WORKER
    gdp_gain = gdp - BASE_GDP
    formal_workers = max(BASE_FORMAL_WORKERS, round(workers * formal_rate / 100.0))
    taxes = formal_workers * AVG_FORMAL_WAGE * (1 + closure * QUALITY_RATIO) * TAX_WEDGE
    tax_gain = taxes - BASE_TAXES
    vat = BASE_VAT * gdp / BASE_GDP
    vat_gain = vat - BASE_VAT
    share_of_max = gdp / MAX_GDP * 100

    body1 = f"""
    <div style="display:flex; gap:16px; flex-wrap:wrap; justify-content:center;">
        {card(t["c_workers"], num(workers), t["c_workers_d"].format(n=num(new_workers)), "#0072BC")}
        {card(t["c_gdp"], mln(gdp), mln(gdp_gain, True), "#2F855A")}
        {card(t["c_tax"], mln(taxes), mln(tax_gain, True), "#C05621", "#DD6B20")}
        {card(t["c_vat"], mln(vat), mln(vat_gain, True), "#6B46C1", "#805AD5")}
    </div>
    {note(t["m1_note"].format(emp=dec(emp_rate), psi=f"{psi:.2f}", share=dec(share_of_max),
                              max=mln(MAX_GDP), rest=mln(MAX_GDP - gdp)))}
    <p style="color:#718096; font-size:12px; margin:12px 4px 0 4px;">{t["m1_anchor"]}<br>{t["m1_vat_note"]}</p>"""
    st.markdown(shell(t["m1_title"], t["m1_sub"], body1), unsafe_allow_html=True)

# ---------------------------------------------------------------- Модул 2
with tab2:
    st.markdown(f"#### {t['m2_panel']}")
    c1, c2 = st.columns([1, 2])
    with c1:
        success_rate = st.slider(t["m2_success"], 0, 100, 50, 1, help=t["m2_success_help"])
    with c2:
        keys = list(GROUPS.keys())
        selected = st.multiselect(t["m2_groups"], options=keys, default=keys,
                                  format_func=lambda k: t["groups"][k])

    s = success_rate / 100.0
    sel = selected if selected else keys
    curr = sum(GROUPS[g]["curr"] for g in sel)
    gap = sum(GROUPS[g]["gap"] for g in sel)
    recovered = gap * s
    achieved = curr + recovered

    cards2 = "".join([
        card(t["c_curr"], mln(curr), t["c_curr_d"], "#475569", "#94A3B8"),
        card(t["c_rec"], mln(recovered), t["c_rec_d"].format(p=success_rate, gap=mln(gap)), "#059669"),
        card(t["c_ach"], mln(achieved), t["c_ach_d"].format(s=success_rate), "#1D4ED8", "#64748B"),
    ])
    rows = ""
    for g in sel:
        d = GROUPS[g]
        g_rec = d["gap"] * s
        rows += f"""
        <div style="flex:1; min-width:190px; background:#fff; padding:16px 14px; border-radius:8px;
                    border-left:5px solid {d['color']}; box-shadow:0 2px 6px rgba(0,0,0,.05); margin:5px;">
            <div style="font-size:11.5px; color:#64748B; font-weight:700; text-transform:uppercase;
                        margin-bottom:8px;">{t['groups'][g]}</div>
            <div style="font-size:19px; font-weight:800; color:{d['color']};">{mln(g_rec, True)}</div>
            <div style="font-size:11.5px; color:#94A3B8; margin-top:6px;">
                {t['m2_new']}: <span style="color:#475569; font-weight:600;">{mln(d['curr'] + g_rec)}</span><br>
                {t['m2_full']}: {mln(d['gap'])} · ~{num(d['pop'])} {t['m2_people']}
            </div>
        </div>"""
    body2 = f"""
    <div style="display:flex; gap:16px; flex-wrap:wrap; margin-bottom:26px; justify-content:center;">{cards2}</div>
    <h3 style="color:#334155; border-bottom:2px solid #E2E8F0; padding-bottom:8px; font-size:17px; margin-top:20px;">
        {t['m2_break']}</h3>
    <div style="display:flex; gap:14px; flex-wrap:wrap; margin-top:16px;">{rows}</div>
    <p style="color:#718096; font-size:12px; margin:12px 4px 0 4px;">{t['m2_other_note']}</p>"""
    st.markdown(shell(t["m2_title"], t["m2_sub"].format(s=success_rate), body2, bg="#f8fafc"),
                unsafe_allow_html=True)

# ---------------------------------------------------------------- Модул 3
with tab3:
    st.markdown(f"#### {t['m3_panel']}")
    c1, c2, c3 = st.columns(3)
    shares = {}
    for col, key in zip((c1, c2, c3), ("lang", "form", "child")):
        with col:
            shares[key] = st.slider(t["pol"][key][0], 0, 100, 100, 5) / 100.0

    tot_gdp = sum(POLICIES[k]["gdp"] * v for k, v in shares.items())
    tot_tax = sum(POLICIES[k]["tax"] * v for k, v in shares.items())
    cards3 = "".join([
        card(t["c_add_gdp"], mln(tot_gdp), t["c_add_gdp_d"].format(p=dec(tot_gdp / BASE_GDP * 100)), "#2F855A"),
        card(t["c_add_tax"], mln(tot_tax), t["c_add_tax_d"], "#C05621", "#DD6B20"),
    ])
    rows_html = ""
    for key, share in shares.items():
        p = POLICIES[key]
        rows_html += f"""
        <tr style="border-bottom:1px solid #EDF2F7; background:#fff;">
            <td style="padding:11px 15px; border-left:4px solid {p['color']};">
                <b style="color:#2D3748;">{t['pol'][key][1]}</b><br>
                <span style="font-size:11.5px; color:#718096;">{t['pol'][key][2]}</span></td>
            <td style="padding:11px 15px; text-align:center; color:#4A5568; font-weight:600;">{share * 100:.0f}%</td>
            <td style="padding:11px 15px; text-align:right; color:#2F855A; font-weight:700;">{mln(p['gdp'] * share, True)}</td>
            <td style="padding:11px 15px; text-align:right; color:#C05621; font-weight:700;">{mln(p['tax'] * share, True)}</td>
        </tr>"""
    th = t["th"]
    body3 = f"""
    <div style="display:flex; gap:16px; flex-wrap:wrap; margin-bottom:24px; justify-content:center;">{cards3}</div>
    <table style="width:100%; border-collapse:collapse; border-radius:8px; overflow:hidden;
                  box-shadow:0 2px 8px rgba(0,0,0,.05); font-size:13.5px;">
        <thead><tr style="background:#EDF2F7; color:#4A5568; font-size:11.5px; text-transform:uppercase;">
            <th style="padding:11px 15px; text-align:left;">{th[0]}</th>
            <th style="padding:11px 15px; text-align:center;">{th[1]}</th>
            <th style="padding:11px 15px; text-align:right;">{th[2]}</th>
            <th style="padding:11px 15px; text-align:right;">{th[3]}</th>
        </tr></thead>
        <tbody>{rows_html}</tbody>
    </table>"""
    st.markdown(shell(t["m3_title"], t["m3_sub"], body3, bg="#f7fafc"), unsafe_allow_html=True)

st.markdown("---")
st.caption(t["footer"])
