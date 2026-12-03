# -*- coding: utf-8 -*-
"""
ВКБООН България — Нереализираният потенциал на бежанците в България
Интерактивен симулатор към доклада (BG / EN).

Всички константи са взети от модела (UNHCR_Model4.ipynb, merged_model_v4.xlsx)
и съвпадат с публикуваните в доклада стойности. Езикът се избира с превключвателя горе вдясно
или с параметър в адреса: ?lang=en / ?lang=bg
"""
import streamlit as st

st.set_page_config(page_title="UNHCR Bulgaria — Scenario simulator", layout="wide",
                   initial_sidebar_state="collapsed")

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

# Целеви групи на микрополитиките (за динамичните описания)
INFORMAL_WORKERS = BASE_WORKERS - BASE_FORMAL_WORKERS   # 3 493 неформално заети
CHILD_MAX_WOMEN  = 1826                                 # нови работещи жени при пълно изравняване

# =============================================================================
# 2. ТЕКСТОВЕ (терминологията следва българската и английската версия на доклада)
# =============================================================================
T = {
 "bg": {
  "lang_label": "Език / Language",
  "title": "Нереализираният потенциал на бежанците в България",
  "subtitle": "ВКБООН България · Интерактивен симулатор към доклада „Оценка на макроикономическия принос и фискалния ефект от бежанците в България“",
  "tabs": ["1 · Заетост и производителност", "2 · Анализ на чувствителността", "3 · Микрополитики", "4 · Методология"],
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
             "Останалите <b>{rest}</b> изискват и пълно работно време, и пълноценно използване на образованието и квалификацията – мерки, които този модул не симулира.",
  "m1_anchor": "Ориентири от доклада: сценарий „Само качество“ – заетост 35.4%, ψ = 1.00 → 588.8 млн. €; сценарий „Само количество“ – заетост 66%, ψ = 0.88 → 902.9 млн. €.",
  "m1_vat_note": "ДДС се изчислява при допускане, че потреблението на общността расте пропорционално на приноса ѝ към БВП.",
  # Модул 2
  "m2_panel": "Контролен панел — чувствителност",
  "m2_success": "🎯 Успеваемост на политиките (%)",
  "m2_success_help": "Каква част от разстоянието до сценарий „Максимум“ е изминато – не дял на заетите.",
  "m2_groups": "Групи в обхвата",
  "m2_title": "🎯 Анализ на чувствителността",
  "m2_sub": "Каква част от нереализирания потенциал се превръща в реален БВП при {s}% успеваемост на политиките.",
  "m2_sub_static": "Каква част от нереализирания потенциал се превръща в реален БВП при различна успеваемост на политиките – общо и по правен статут.",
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
  "m3_sub": "Икономически и фискален ефект от три конкретни мерки при различна степен на изпълнение.",
  "c_add_gdp": "Допълнителен принос към БВП", "c_add_gdp_d": "{p}% ръст спрямо текущия принос",
  "c_add_tax": "Допълнителни приходи в бюджета", "c_add_tax_d": "преки данъци и осигуровки",
  "th": ["Мярка", "Изпълнение", "Ефект върху БВП", "Фискален ефект"],
  "pol": {
    "lang":  ("🗣️ Езиково обучение (%)", "Езиково обучение",
              "{p}% от работещите с доходи под медианата преминават езиково обучение. Владеенето на български език повишава производителността на всеки от тях средно с 15%, без паралелно признаване на квалификациите."),
    "form":  ("☀️ Формализиране (%)", "Формализиране на неформалната заетост",
              "{n} от {tot} неформално заети ({p}%) преминават към трудов договор. Приносът към БВП не се променя, тъй като трудът вече се полага, но нарастват данъчно-осигурителните приходи."),
    "child": ("👶 Достъп до детски заведения (%)", "Достъп до детски заведения",
              "{n} допълнителни работещи жени – {p}% от разликата в заетостта между жените и мъжете (при пълно изравняване: {tot} жени)."),
  },
  "footer": "Източник: модел на ЕСТАТ за ВКБООН България по данни от SEIS 2025, НСИ, ИА ГИТ и ДАБ.",
  "mln": "{v} млн. €",
 },
 "en": {
  "lang_label": "Език / Language",
  "title": "The Untapped Potential of Refugees in Bulgaria",
  "subtitle": "UNHCR Bulgaria · Interactive simulator accompanying the report “Assessment of the Macroeconomic Contribution and Fiscal Impact of Refugees in Bulgaria”",
  "tabs": ["1 · Employment and productivity", "2 · Sensitivity analysis", "3 · Micro-policies", "4 · Methodology"],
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
  "m2_sub_static": "What share of the untapped potential turns into actual GDP at different policy success rates – overall and by legal status.",
  "c_curr": "Current contribution to GDP", "c_curr_d": "calibrated baseline",
  "c_rec": "Benefits recovered", "c_rec_d": "{p}% of {gap} potential",
  "c_ach": "Total contribution to GDP achieved", "c_ach_d": "at {s}% success",
  "m2_break": "Benefits recovered by legal status",
  "m2_new": "New contribution to GDP", "m2_full": "Forgone benefits (100%)", "m2_people": "people",
  "m2_other_note": "* “Other/unspecified” is a residual group and the values are indicative.",
  "groups": {"tp": "Temporary protection", "asy": "Asylum-seekers", "ip": "International protection", "other": "Other/unspecified*"},
  "m3_panel": "Control panel — micro-policies",
  "m3_title": "🧩 Micro-policies",
  "m3_sub": "The economic and fiscal effect of three specific measures at different levels of implementation.",
  "c_add_gdp": "Additional contribution to GDP", "c_add_gdp_d": "{p}% growth on the current contribution",
  "c_add_tax": "Additional budget revenue", "c_add_tax_d": "direct taxes and social security contributions",
  "th": ["Measure", "Implementation", "Effect on GDP", "Fiscal effect"],
  "pol": {
    "lang":  ("🗣️ Language training (%)", "Language training",
              "{p}% of workers earning below the median take part in language training. Proficiency in Bulgarian raises the productivity of each of them by 15% on average, without parallel recognition of qualifications."),
    "form":  ("☀️ Formalisation (%)", "Formalising informal employment",
              "{n} of the {tot} informally employed people ({p}%) move to an employment contract. The contribution to GDP does not change, as the work is already being done, but tax and social security revenue rises."),
    "child": ("👶 Access to childcare (%)", "Access to childcare facilities",
              "{n} additional women in work – {p}% of the gap between the employment rates of women and men (full equalisation: {tot} women)."),
  },
  "footer": "Source: ESTAT model for UNHCR Bulgaria based on SEIS 2025, NSI, General Labour Inspectorate and State Agency for Refugees data.",
  "mln": "€{v} million",
 },
}

# Логата (вградени, за да е достатъчен един файл)
LOGO_UNHCR = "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"
LOGO_ESTAT = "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"

# =============================================================================
# 3. ЕЗИК
# =============================================================================
if "lang_sel" not in st.session_state:
    st.session_state["lang_sel"] = "EN" if str(st.query_params.get("lang", "bg")).lower().startswith("en") else "BG"
_logo, _lc = st.columns([5, 1], vertical_alignment="center")
with _logo:
    st.markdown(f'''<div class="logos"><img src="data:image/png;base64,{LOGO_UNHCR}" alt="UNHCR Bulgaria" style="height:44px">
        <span class="sep"></span><img src="data:image/png;base64,{LOGO_ESTAT}" alt="ESTAT" style="height:34px"></div>''',
        unsafe_allow_html=True)
with _lc:
    lang_choice = st.radio("Език / Language", ["BG", "EN"], key="lang_sel", horizontal=True,
                           label_visibility="collapsed")
L = "en" if lang_choice == "EN" else "bg"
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
# 4. ДИЗАЙН (следва визуалната идентичност на доклада)
# =============================================================================
TEAL, BLUE, LTEAL, MAG, DMAG = "#006B8C", "#0088B0", "#66B8D0", "#D6006C", "#AB0057"
INK, DGREY, MGREY, LGREY, TINT = "#201E1D", "#4A4746", "#6B6766", "#E4E2E1", "#E3F1F6"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700;900&family=PT+Sans+Narrow:wght@400;700&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, p, li, label, input, button {{ font-family: 'Lato', sans-serif !important; color: {INK}; }}
.stApp {{ background: #FFFFFF; }}
.block-container {{ padding-top: 1.6rem; max-width: 1180px; }}
header[data-testid="stHeader"] {{ display: none; }}
[data-testid="stToolbar"], [data-testid="stDecoration"] {{ display: none; }}
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {{ display: none; }}
div[role="radiogroup"] {{ justify-content: flex-end; gap: 4px; }}
div[role="radiogroup"] label {{ font-weight: 700; letter-spacing: 1px; }}
/* табове */
.stTabs [data-baseweb="tab-list"] {{ gap: 0; border-bottom: 1px solid {LGREY}; }}
.stTabs [data-baseweb="tab"] {{ height: 46px; padding: 0 22px; font-family: 'PT Sans Narrow', sans-serif !important;
    font-size: 18px; color: {MGREY}; background: transparent; }}
.stTabs [data-baseweb="tab"] p {{ font-family: 'PT Sans Narrow', sans-serif !important; font-size: 18px; }}
.stTabs [aria-selected="true"] {{ color: {TEAL} !important; }}
.stTabs [aria-selected="true"] p {{ color: {TEAL} !important; }}
.stTabs [data-baseweb="tab-highlight"] {{ background-color: {TEAL}; height: 3px; }}
/* плъзгачи */
.stSlider [data-baseweb="slider"] div[role="slider"] {{ background-color: {TEAL}; border-color: {TEAL}; box-shadow: none; }}
.stSlider [data-testid="stThumbValue"], .stSlider [data-testid="stSliderThumbValue"] {{ color: {TEAL}; font-weight: 700; }}
.stSlider label p {{ font-size: 13px; font-weight: 700; color: {DGREY}; }}
.stMultiSelect [data-baseweb="tag"] {{ background-color: {TEAL}; }}
/* собствени елементи */
.logos {{ display:flex; align-items:center; gap:22px; margin: 4px 0 14px 0; }}
.logos .sep {{ width:1px; height:40px; background:{LGREY}; }}
.hero {{ background: {TEAL}; color: #fff; padding: 26px 32px 24px 32px; margin: 0 0 18px 0; }}
.hero .kick {{ font-size: 11px; letter-spacing: 2.5px; text-transform: uppercase; color: #A3D5E4; margin-bottom: 8px; }}
.hero h1 {{ font-family: 'PT Sans Narrow', sans-serif !important; font-weight: 400; font-size: 40px; line-height: 1.1; color: #fff; margin: 0 0 8px 0; padding: 0; }}
.hero p {{ color: #E3F1F6; font-size: 14px; margin: 0; max-width: 820px; }}
.kicker {{ font-size: 11px; letter-spacing: 2px; text-transform: uppercase; color: {MGREY}; margin: 26px 0 4px 0; }}
.mtitle {{ font-family: 'PT Sans Narrow', sans-serif !important; font-size: 28px; color: {INK}; margin: 0 0 4px 0; line-height: 1.15; }}
.msub {{ font-size: 14px; color: {DGREY}; margin: 0 0 18px 0; }}
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 18px; margin: 6px 0 8px 0; }}
.kpi {{ border-top: 3px solid var(--c); padding: 12px 2px 4px 2px; }}
.kpi .lab {{ font-size: 11px; letter-spacing: 1.2px; text-transform: uppercase; color: {MGREY}; min-height: 28px; }}
.kpi .val {{ font-family: 'PT Sans Narrow', sans-serif; font-size: 36px; line-height: 1.1; color: var(--c); margin-top: 4px; }}
.kpi .del {{ font-size: 13px; color: {DGREY}; margin-top: 2px; }}
.bar {{ display: flex; height: 22px; width: 100%; background: {LGREY}; margin: 6px 0 6px 0; }}
.bar span {{ display: block; height: 100%; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 18px; font-size: 12.5px; color: {DGREY}; }}
.legend i {{ display: inline-block; width: 12px; height: 12px; margin-right: 6px; vertical-align: -1px; }}
.callout {{ background: {TINT}; padding: 16px 20px; margin-top: 18px; font-size: 14px; line-height: 1.6; color: {INK}; }}
.src {{ font-size: 12px; color: {MGREY}; margin-top: 10px; line-height: 1.5; }}
.grp {{ border-top: 3px solid var(--c); padding: 10px 0 4px 0; }}
.grp .nm {{ font-size: 11px; letter-spacing: 1.2px; text-transform: uppercase; color: {MGREY}; min-height: 28px; }}
.grp .v {{ font-family: 'PT Sans Narrow', sans-serif; font-size: 28px; color: var(--c); }}
.grp .meta {{ font-size: 12.5px; color: {DGREY}; line-height: 1.55; }}
.minibar {{ height: 6px; background: {LGREY}; margin: 6px 0 8px 0; }}
.minibar span {{ display: block; height: 100%; background: var(--c); }}
table.rt {{ width: 100%; border-collapse: collapse; font-size: 14px; margin-top: 8px; border: none !important; }}
table.rt th, table.rt td {{ border-left: none !important; border-right: none !important; border-top: none !important; }}
table.rt th {{ white-space: nowrap; }}
table.rt th:first-child {{ width: 58%; }}
table.rt th {{ font-size: 11px; letter-spacing: 1.2px; text-transform: uppercase; color: {MGREY}; font-weight: 700;
    text-align: left; padding: 8px 10px; border-bottom: 2px solid {INK}; }}
table.rt td {{ padding: 12px 10px; border-bottom: 1px solid {LGREY}; vertical-align: top; }}
table.rt td.n {{ text-align: right; white-space: nowrap; font-weight: 700; }}
table.rt tr.tot td {{ font-weight: 900; border-bottom: 2px solid {INK}; }}
table.rt .d {{ font-size: 12.5px; color: {MGREY}; margin-top: 3px; }}
.foot {{ border-top: 1px solid {LGREY}; margin-top: 34px; padding-top: 12px; font-size: 12px; color: {MGREY}; }}
/* подсказки, бутони */
.hint {{ font-size: 12.5px; line-height: 1.45; color: {MGREY}; margin: -10px 0 16px 0; }}
.warn {{ font-size: 13px; color: {DMAG}; background: #FBE9F1; padding: 8px 12px; margin-top: 4px; }}
.stButton button {{ border-radius: 0; font-weight: 700; }}
.stButton button[kind="primary"], .stButton button[kind="primary"] p {{ background: {TEAL}; border-color: {TEAL}; color: #fff !important; }}
.stButton button[kind="secondary"] {{ color: {TEAL}; border-color: {LTEAL}; }}
/* методология */
.mstep p {{ font-size: 14.5px; line-height: 1.6; color: {INK}; margin: 6px 0 0 0; max-width: 900px; }}
.facts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 14px; margin: 4px 0 12px 0; }}
.fact {{ border-left: 3px solid {TEAL}; padding: 2px 0 2px 12px; }}
.fact .fv {{ font-family: 'PT Sans Narrow', sans-serif; font-size: 26px; color: {TEAL}; line-height: 1.15; }}
.fact .fl {{ font-size: 12.5px; color: {DGREY}; }}
.where {{ background: {TINT}; padding: 10px 14px; font-size: 13.5px; color: {INK}; margin: 4px 0 18px 0; }}
p.safe {{ font-size: 14px; line-height: 1.55; margin: 0 0 8px 0; }}
.stats .kpi .val {{ font-size: 40px; }}
.stats .kpi .lab {{ text-transform: none; letter-spacing: 0; font-size: 13px; min-height: 0; color: {DGREY}; }}
.stats .kpi .del {{ display: none; }}
.katex {{ font-size: 1.05em; }}
[data-testid="stExpander"] summary p {{ font-weight: 700; color: {INK}; }}
/* телефон */
@media (max-width: 640px) {{
  .block-container {{ padding: 0.8rem 0.9rem 2rem 0.9rem !important; }}
  .logos {{ gap: 12px; margin: 0 0 6px 0; }}
  .logos img:first-child {{ height: 34px !important; }}
  .logos img:last-child {{ height: 26px !important; }}
  .logos .sep {{ height: 30px; }}
  .hero {{ padding: 18px 18px 16px 18px; margin-bottom: 10px; }}
  .hero h1 {{ font-size: 27px; }}
  .hero p {{ font-size: 13px; line-height: 1.5; }}
  .stTabs [data-baseweb="tab-list"] {{ overflow-x: auto; flex-wrap: nowrap; scrollbar-width: none; }}
  .stTabs [data-baseweb="tab"] {{ padding: 0 12px; height: 42px; flex: 0 0 auto; }}
  .stTabs [data-baseweb="tab"] p {{ font-size: 15.5px; white-space: nowrap; }}
  [data-testid="stHorizontalBlock"] {{ gap: 0.4rem !important; }}
  [data-testid="stHorizontalBlock"] [data-testid="stColumn"] {{ min-width: 100% !important; }}
  [data-testid="stColumn"] [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; }}
  [data-testid="stColumn"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] {{ min-width: 0 !important; flex: 1 1 0 !important; }}
  div[role="radiogroup"] {{ justify-content: flex-start; }}
  .kicker {{ margin-top: 16px; }}
  .mtitle {{ font-size: 23px; }}
  .msub {{ font-size: 13.5px; margin-bottom: 10px; }}
  .kpis {{ grid-template-columns: 1fr 1fr; gap: 12px 14px; }}
  .kpi .lab, .grp .nm {{ font-size: 10px; letter-spacing: 0.8px; min-height: 0; }}
  .kpi .val {{ font-size: 25px; }}
  .kpi .del {{ font-size: 12px; }}
  .grp .v {{ font-size: 23px; }}
  .stats .kpi .val {{ font-size: 30px; }}
  .legend {{ gap: 6px 14px; font-size: 11.5px; flex-direction: column; }}
  .callout {{ padding: 12px 14px; font-size: 13.5px; line-height: 1.55; }}
  .mstep p {{ font-size: 13.5px; }}
  .facts {{ grid-template-columns: 1fr 1fr; }}
  .fact .fv {{ font-size: 21px; }}
  .katex-display {{ overflow-x: auto; overflow-y: hidden; padding-bottom: 4px; }}
  .katex {{ font-size: 0.92em; }}
  table.rt, table.rt tbody {{ display: block; }}
  table.rt thead {{ display: none; }}
  table.rt tr {{ display: grid; grid-template-columns: 1fr 1fr 1fr; border-bottom: 1px solid {LGREY}; padding: 8px 0; }}
  table.rt tr.tot {{ border-bottom: 2px solid {INK}; border-top: 2px solid {INK}; }}
  table.rt td {{ display: block; border: none !important; padding: 4px 6px; }}
  table.rt td.m {{ grid-column: 1 / -1; }}
  table.rt td.n {{ text-align: left; font-size: 15px; }}
  table.rt td.n::before {{ content: attr(data-l); display: block; font-size: 9.5px; letter-spacing: 0.8px; text-transform: uppercase;
      color: {MGREY}; font-weight: 700; margin-bottom: 2px; white-space: normal; }}
  table.rt tr.tot td.e {{ display: none; }}
  table.rt tr.tot {{ grid-template-columns: 1fr 1fr; }}
  .foot {{ font-size: 11.5px; }}
}}
</style>
""", unsafe_allow_html=True)

def kpi(label, value, delta, color=TEAL):
    return f'<div class="kpi" style="--c:{color}"><div class="lab">{label}</div><div class="val">{value}</div><div class="del">{delta}</div></div>'

def kpis(items):
    return '<div class="kpis">' + "".join(items) + "</div>"

def header(kicker, title, sub):
    st.markdown(f'<div class="kicker">{kicker}</div><div class="mtitle">{title}</div><div class="msub">{sub}</div>',
                unsafe_allow_html=True)

def stacked_bar(parts, total):
    segs = "".join(f'<span style="width:{max(0, v) / total * 100:.2f}%; background:{c}"></span>' for v, c, _ in parts)
    leg = "".join(f'<span><i style="background:{c}"></i>{lab}</span>' for _, c, lab in parts)
    return f'<div class="bar">{segs}</div><div class="legend">{leg}</div>'

# =============================================================================
# 5. ДОПЪЛНИТЕЛНИ ТЕКСТОВЕ ЗА ОФОРМЛЕНИЕТО
# =============================================================================
EXTRA = {
 "bg": {
  "hero_kick": "ВКБООН България · Интерактивен инструмент",
  "reset": "Върни началните стойности",
  "m2_range": "Реалистичен диапазон според модела: 50–90%. Бързи стойности:",
  "m2_none": "Не е избрана нито една група – резултатите са показани за всички групи.",
  "hero_sub": "Симулатор към доклада „Оценка на макроикономическия принос и фискалния ефект от бежанците в България“. Променете допусканията и вижте как се променят приносът към БВП и приходите в бюджета.",
  "k1": "Модул 1", "k2": "Модул 2", "k3": "Модул 3",
  "bar_curr": "Текущ принос", "bar_add": "Допълнителен принос в сценария", "bar_rest": "Остава до достигане на сценарий „Максимум“",
  "bar2_curr": "Текущ принос", "bar2_rec": "Възвърнати ползи", "bar2_rest": "Невъзвърнати ползи",
  "total": "Общо",
  "side_about": "Сценариите оценяват потенциала при промяна на определени условия и не са прогноза. Как се изчисляват показателите, е обяснено накратко в раздел „Методология“, а пълното описание на модела е в Приложение 1 към доклада.",
 },
 "en": {
  "hero_kick": "UNHCR Bulgaria · Interactive tool",
  "reset": "Reset to initial values",
  "m2_range": "Realistic range according to the model: 50–90%. Quick values:",
  "m2_none": "No group is selected – the results are shown for all groups.",
  "hero_sub": "A simulator accompanying the report “Assessment of the Macroeconomic Contribution and Fiscal Impact of Refugees in Bulgaria”. Change the assumptions and see how the contribution to GDP and budget revenue change.",
  "k1": "Module 1", "k2": "Module 2", "k3": "Module 3",
  "bar_curr": "Current contribution", "bar_add": "Additional contribution in the scenario", "bar_rest": "Remaining to reach the “Maximum” scenario",
  "bar2_curr": "Current contribution", "bar2_rec": "Benefits recovered", "bar2_rest": "Benefits not recovered",
  "total": "Total",
  "side_about": "The scenarios assess the potential if certain conditions change; they are not a forecast. How the indicators are calculated is explained briefly in the “Methodology” tab, and the model is described in full in Annex 1 to the report.",
 },
}
for _l in T:
    T[_l].update(EXTRA[_l])
    for _k in ("m1_emp", "m1_psi", "m1_formal", "m2_success"):
        T[_l][_k] = T[_l][_k].split(" ", 1)[1]
    T[_l]["pol"] = {k: (v[0].split(" ", 1)[1], v[1], v[2]) for k, v in T[_l]["pol"].items()}
    for _k in ("m1_title", "m2_title", "m3_title"):
        T[_l][_k] = T[_l][_k].split(" ", 1)[1]

# =============================================================================
# 6. ИНТЕРФЕЙС
# =============================================================================

# ---- начални стойности и бутони за връщане
DEFAULTS = {
    "m1": {"w_emp": round(BASE_EMP_RATE, 1), "w_psi": PSI_CURRENT, "w_formal": round(BASE_FORMAL_RATE, 1)},
    "m2": {"w_succ": 50, "w_groups": list(GROUPS.keys())},
    "m3": {"w_lang": 50, "w_form": 50, "w_child": 50},
}
for _mod in DEFAULTS.values():
    for _k, _v in _mod.items():
        if _k not in st.session_state:
            st.session_state[_k] = list(_v) if isinstance(_v, list) else _v

def reset(mod):
    for k, v in DEFAULTS[mod].items():
        st.session_state[k] = list(v) if isinstance(v, list) else v

def set_succ(v):
    st.session_state["w_succ"] = v

def reset_button(mod):
    st.button(t["reset"], key=f"reset_{mod}", on_click=reset, args=(mod,), icon=":material/restart_alt:")

def hint(text):
    st.markdown(f'<div class="hint">{text}</div>', unsafe_allow_html=True)

st.markdown(f'''<div class="hero"><div class="kick">{t["hero_kick"]}</div>
<h1>{t["title"]}</h1><p>{t["hero_sub"]}</p></div>''', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(t["tabs"])

# ---------------------------------------------------------------- Модул 1
with tab1:
    header(t["k1"], t["m1_title"], t["m1_sub"])
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        emp_rate = st.slider(t["m1_emp"], min_value=round(BASE_EMP_RATE, 1), max_value=66.0,
                             step=0.1, format="%.1f", key="w_emp")
        hint(t["m1_emp_help"])
    with c2:
        psi = st.slider(t["m1_psi"], min_value=PSI_CURRENT, max_value=1.00,
                        step=0.01, format="%.2f", key="w_psi")
        hint(t["m1_psi_help"])
    with c3:
        formal_rate = st.slider(t["m1_formal"], min_value=round(BASE_FORMAL_RATE, 1), max_value=100.0,
                                step=0.5, format="%.1f", key="w_formal")
        hint(t["m1_formal_help"])
    reset_button("m1")

    closure = (psi - PSI_CURRENT) / (1.0 - PSI_CURRENT)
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

    html = kpis([
        kpi(t["c_workers"], num(workers), t["c_workers_d"].format(n=num(new_workers)), INK),
        kpi(t["c_gdp"], mln(gdp), mln(gdp_gain, True), TEAL),
        kpi(t["c_tax"], mln(taxes), mln(tax_gain, True), BLUE),
        kpi(t["c_vat"], mln(vat), mln(vat_gain, True), DMAG),
    ])
    html += '<div style="height:14px"></div>' + stacked_bar(
        [(BASE_GDP, TEAL, f'{t["bar_curr"]} · {mln(BASE_GDP)}'),
         (gdp_gain, LTEAL, f'{t["bar_add"]} · {mln(gdp_gain)}'),
         (MAX_GDP - gdp, LGREY, f'{t["bar_rest"]} · {mln(MAX_GDP - gdp)}')], MAX_GDP)
    html += '<div class="callout">' + t["m1_note"].format(
        emp=dec(emp_rate), psi=f"{psi:.2f}", share=dec(share_of_max), max=mln(MAX_GDP), rest=mln(MAX_GDP - gdp)) + "</div>"
    st.markdown(html, unsafe_allow_html=True)

# ---------------------------------------------------------------- Модул 2
with tab2:
    header(t["k2"], t["m2_title"], t["m2_sub_static"])
    c1, c2 = st.columns([1, 2], gap="large")
    with c1:
        success_rate = st.slider(t["m2_success"], 0, 100, step=1, key="w_succ")
        hint(t["m2_range"])
        q1, q2, q3 = st.columns(3, gap="small")
        for _c, _v in zip((q1, q2, q3), (50, 70, 90)):
            _c.button(f"{_v}%", key=f"q{_v}", on_click=set_succ, args=(_v,), use_container_width=True,
                      type="primary" if success_rate == _v else "secondary")
    with c2:
        keys = list(GROUPS.keys())
        selected = st.multiselect(t["m2_groups"], options=keys, key="w_groups",
                                  format_func=lambda k: t["groups"][k])
        if not selected:
            st.markdown(f'<div class="warn">{t["m2_none"]}</div>', unsafe_allow_html=True)
    reset_button("m2")
    s = success_rate / 100.0
    sel = selected if selected else keys
    curr = sum(GROUPS[g]["curr"] for g in sel)
    gap = sum(GROUPS[g]["gap"] for g in sel)
    recovered = gap * s
    achieved = curr + recovered

    html = kpis([
        kpi(t["c_curr"], mln(curr), t["c_curr_d"], INK),
        kpi(t["c_rec"], mln(recovered), t["c_rec_d"].format(p=success_rate, gap=mln(gap)), TEAL),
        kpi(t["c_ach"], mln(achieved), t["c_ach_d"].format(s=success_rate), BLUE),
    ])
    html += '<div style="height:14px"></div>' + stacked_bar(
        [(curr, TEAL, f'{t["bar2_curr"]} · {mln(curr)}'),
         (recovered, LTEAL, f'{t["bar2_rec"]} · {mln(recovered)}'),
         (gap - recovered, LGREY, f'{t["bar2_rest"]} · {mln(gap - recovered)}')], curr + gap)
    html += f'<div class="kicker" style="margin-top:30px">{t["m2_break"]}</div>'
    maxgap = max(GROUPS[g]["gap"] for g in keys)
    cards = ""
    for g in sel:
        d = GROUPS[g]
        g_rec = d["gap"] * s
        cards += f'''<div class="grp" style="--c:{d['color']}"><div class="nm">{t['groups'][g]}</div>
            <div class="v">{mln(g_rec, True)}</div>
            <div class="minibar"><span style="width:{g_rec / maxgap * 100:.1f}%"></span></div>
            <div class="meta">{t['m2_new']}: <b>{mln(d['curr'] + g_rec)}</b><br>
            {t['m2_full']}: {mln(d['gap'])}<br>~{num(d['pop'])} {t['m2_people']}</div></div>'''
    html += f'<div class="kpis" style="margin-top:4px">{cards}</div>'
    html += f'<div class="src">{t["m2_other_note"]}</div>'
    st.markdown(html, unsafe_allow_html=True)

# ---------------------------------------------------------------- Модул 3
with tab3:
    header(t["k3"], t["m3_title"], t["m3_sub"])
    c1, c2, c3 = st.columns(3, gap="large")
    shares = {}
    for col, key in zip((c1, c2, c3), ("lang", "form", "child")):
        with col:
            shares[key] = st.slider(t["pol"][key][0], 0, 100, step=5, key=f"w_{key}") / 100.0
    reset_button("m3")
    tot_gdp = sum(POLICIES[k]["gdp"] * v for k, v in shares.items())
    tot_tax = sum(POLICIES[k]["tax"] * v for k, v in shares.items())

    html = kpis([
        kpi(t["c_add_gdp"], mln(tot_gdp), t["c_add_gdp_d"].format(p=dec(tot_gdp / BASE_GDP * 100)), TEAL),
        kpi(t["c_add_tax"], mln(tot_tax), t["c_add_tax_d"], BLUE),
    ])
    rows = ""
    for key, share in shares.items():
        p = POLICIES[key]
        gdp_cell = mln(p["gdp"] * share, True) if p["gdp"] else "–"
        th = t["th"]
        tot_n = {"form": INFORMAL_WORKERS, "child": CHILD_MAX_WOMEN}.get(key, 0)
        desc = t['pol'][key][2].format(p=f"{share * 100:.0f}", n=num(round(tot_n * share)), tot=num(tot_n))
        rows += f'''<tr><td class="m" style="border-left:4px solid {p['color']} !important; padding-left:12px"><b>{t['pol'][key][1]}</b>
            <div class="d">{desc}</div></td>
            <td class="n" data-l="{th[1]}">{share * 100:.0f}%</td><td class="n" data-l="{th[2]}" style="color:{TEAL}">{gdp_cell}</td>
            <td class="n" data-l="{th[3]}" style="color:{BLUE}">{mln(p['tax'] * share, True)}</td></tr>'''
    th = t["th"]
    rows += f'''<tr class="tot"><td class="m">{t["total"]}</td><td class="n e"></td><td class="n" data-l="{th[2]}" style="color:{TEAL}">{mln(tot_gdp, True)}</td>
        <td class="n" data-l="{th[3]}" style="color:{BLUE}">{mln(tot_tax, True)}</td></tr>'''
    html += f'''<table class="rt"><thead><tr><th>{th[0]}</th><th style="text-align:right">{th[1]}</th>
        <th style="text-align:right">{th[2]}</th><th style="text-align:right">{th[3]}</th></tr></thead><tbody>{rows}</tbody></table>'''
    st.markdown(html, unsafe_allow_html=True)


# ---------------------------------------------------------------- Методология
METH = {
 "bg": {
  "kick": "Как работи моделът",
  "title": "Методология",
  "sub": "Кратко представяне на модела, който стои зад оценките в симулатора. Изберете стъпка, за да видите какво измерва, как се изчислява и къде се използва.",
  "approach_h": "Подход „отдолу нагоре“ (bottom-up)",
  "approach": "Отправна точка е изследването на Deloitte за ВКБООН в Полша, изградено върху изчислим модел на общото равновесие (CGE). Такъв модел изисква "
              "подробни административни данни за заетостта и доходите по правен статут, каквито в България няма. Затова моделът директно сумира "
              "добавената стойност, създадена от всеки работещ, и я калибрира към официалните регистри – без да заема параметри от чужда литература.",
  "stats": [("5", "стъпки в изчислителния алгоритъм"), ("10", "формули в пълната спецификация на модела"), ("5", "консервативни допускания, които занижават резултата")],
  "pick": "Стъпка", "steps_h": "Стъпки на модела – изберете една",
  "steps": {
   "A": {
    "label": "А · Ефективен труд",
    "h": "Стъпка А: Измерване на ефективното предлагане на труд",
    "txt": "Броят на хората, които казват, че работят, надценява приноса, ако мнозина работят на непълен работен ден. Затова всеки работещ "
           "се превръща в еквивалент на пълна заетост (FTE) според седмичните си часове. После обемът се калибрира към броя регистрирани "
           "трудови договори в ИА ГИТ: извадката задава само структурата на заетостта, а мащабът идва от регистъра.",
    "f": [r"L_{raw} = \sum_{i=1}^{n} \left(\text{Заето лице}_i \times \text{FTE тегло}_i\right)",
          r"L_{true} = \dfrac{\text{Официален брой регистрирани договори}}{\text{Извадков дял на формалната заетост}}"],
    "facts": [("14 951", "реално работещи"), ("11 458", "с трудов договор"), ("76.6%", "дял на формалната заетост")],
    "where": "Модул 1 – отправна точка за „Реално работещи“ и „Дял на формалната заетост“.",
    "try": True,
   },
   "B": {
    "label": "Б · Производителност ψ",
    "h": "Стъпка Б: Деквалификация и секторна производителност",
    "txt": "Бежанците често работят под квалификацията си – заради езика или непризнати дипломи. Коефициентът ψ сравнява медианната "
           "заплата на общността в даден сектор със средната за България в същия сектор. ψ < 1 означава по-ниска добавена стойност от тази "
           "на местен работник. Горен праг 1.20 и резервна стойност 0.70 при липсващи данни пазят модела от извадкови аномалии.",
    "f": [r"\psi_j = \dfrac{\text{Медианна нетна заплата на общността в сектор } j}{\text{Средна нетна заплата в България за сектор } j}"],
    "facts": [("0.88", "среднопретеглено ψ днес"), ("1.00", "ψ в сценарий „Само качество“"), ("1.20", "горен праг на ψ")],
    "where": "Модул 1 – плъзгачът „Коефициент на производителност ψ“.",
   },
   "C": {
    "label": "В · Принос към БВП",
    "h": "Стъпка В: Принос към БВП и нереализиран потенциал",
    "txt": "Приносът към БВП се изчислява по производствения метод: ефективният труд по сектори се умножава по брутната добавена стойност "
           "на един зает в България и се коригира с ψ. Сценарият „Максимум“ допуска 66% заетост, ψ = 1.00 и образователен мултипликатор, "
           "който отчита реалното образование на хората, а не сегашната им (по-ниска) позиция. Разликата между двата сценария е нереализираният потенциал.",
    "f": [r"GDP_{current} = \sum_{j=1}^{k} \left(L_{eff,j} \times GVA_{bg,j} \times \psi_j\right)",
          r"GDP_{max} = \sum_{j=1}^{k} \left(L_{target,j} \times GVA_{bg,j} \times \psi_{target,j}\right) \times m_{edu}",
          r"GAP = GDP_{max} - GDP_{current}"],
    "facts": [("496.3 млн. €", "текущ принос"), ("1 188.9 млн. €", "сценарий „Максимум“"), ("692.7 млн. €", "нереализиран потенциал")],
    "where": "Модул 1 – лентата до сценарий „Максимум“; Модул 2 – пропуснатите ползи по правен статут.",
   },
   "D": {
    "label": "Г–Д · Фискален баланс",
    "h": "Стъпки Г и Д: Потребление и нетен фискален баланс",
    "txt": "Приходите идват по два канала: ДДС от потреблението на домакинствата и преки данъци и осигуровки от труда. Преките данъци "
           "се изчисляват само за формално заетите, а разходите (обществени услуги, социални помощи и субсидии за хуманитарно настаняване) – "
           "за цялата общност от 85 965 души, включително неактивните. В симулатора ДДС расте пропорционално на приноса към БВП, т.е. при "
           "непроменена структура на потреблението.",
    "f": [r"VAT_{rev} = \sum \left(\text{Нетен доход}_i \times MPC_i \times \text{Ефективна ставка на ДДС}\right)",
          r"Tax_{labour} = L_{formal} \times \text{Среден брутен доход} \times \text{Данъчно-осигурителна тежест}",
          r"\text{Баланс} = \left(VAT_{rev} + Tax_{labour}\right) - \text{Публични разходи}"],
    "facts": [("121.3 млн. €", "ДДС днес"), ("24.3 млн. €", "преки данъци и осигуровки днес"), ("34.6%", "данъчно-осигурителна тежест")],
    "where": "Модул 1 – „Преки данъци и осигуровки“ и „Косвени данъци (ДДС)“; Модул 3 – фискалният ефект на мерките.",
   },
   "E": {
    "label": "Симулации",
    "h": "Симулационен апарат: чувствителност и микрополитики",
    "txt": "Пълната интеграция е теоретичен оптимум. Затова моделът преизчислява приноса при частична успеваемост на политиките s – "
           "делът от нереализирания потенциал, който реално се превръща в БВП. Отделно се оценява ефектът на три конкретни мерки: "
           "езиково обучение (+15% производителност за работещите с доходи под медианата), формализиране на неформалната заетост "
           "(без ефект върху БВП, но с по-високи приходи) и достъп до детски заведения (изравняване на заетостта при жените и мъжете).",
    "f": [r"GDP_{achieved}(s) = GDP_{current} + GAP \times s"],
    "facts": [("50–90%", "реалистичен диапазон на s"), ("3", "изолирани интервенции")],
    "where": "Модул 2 – плъзгачът „Успеваемост на политиките“; Модул 3 – трите микрополитики.",
   },
  },
  "f_h": "Формули", "facts_h": "Ключови стойности", "where_h": "Къде в симулатора",
  "try_h": "Пробвайте: седмични работни часове", "try_res": "FTE тегло: <b>{w}</b>",
  "safe_h": "Пет консервативни допускания",
  "safe": [
   ("Редукция на извадковата заетост", "калибрирането към регистрите занижава заетостта, отчетена в проучването."),
   ("Изолиране на неформалната заетост", "хората без трудов договор не участват в преките данъци, макар да създават добавена стойност."),
   ("Медиани вместо средни стойности", "единични високоплатени специалисти не изкривяват коефициента ψ."),
   ("Таван на производителността", "ψ ≤ 1.20, за да не се надценява приносът в сектори с много извънреден труд."),
   ("Максимална фискална тежест", "пълните публични разходи се начисляват на всеки член на общността."),
  ],
  "safe_note": "Щом нетният фискален баланс остава положителен дори при всички тези ограничения, при по-реалистични допускания въздействието би било още по-голямо.",
  "data_h": "Данни",
  "data": "SEIS 2025 (социално-икономическо проучване на ВКБООН сред принудително разселеното население) · НСИ (брутна добавена стойност и заплати по сектори) · "
          "ИА ГИТ (регистрирани трудови договори) · ДАБ (данни за лицата с международна закрила).",
  "full": "Пълното описание на модела, включително всички формули и допускания, е в Приложение 1 към доклада.",
 },
 "en": {
  "kick": "How the model works",
  "title": "Methodology",
  "sub": "A brief overview of the model behind the simulator's estimates. Choose a step to see what it measures, how it is calculated and where it is used.",
  "approach_h": "A bottom-up approach",
  "approach": "The starting point is the Deloitte study for UNHCR in Poland, which is built on a computable general equilibrium (CGE) model. Such a model "
              "requires detailed administrative data on employment and income by legal status, which do not exist in Bulgaria. The model therefore "
              "directly adds up the value added created by each worker and calibrates it against official registers – without borrowing parameters from foreign literature.",
  "stats": [("5", "steps in the computational algorithm"), ("10", "formulas in the full specification of the model"), ("5", "conservative assumptions that understate the result")],
  "pick": "Step", "steps_h": "Model steps – choose one",
  "steps": {
   "A": {
    "label": "A · Effective labour",
    "h": "Step A: Measuring effective labour supply",
    "txt": "Counting the people who say they work overstates the contribution when many of them work part-time. Each worker is therefore "
           "converted into a full-time equivalent (FTE) based on weekly hours. The volume is then calibrated against the number of registered "
           "employment contracts at the General Labour Inspectorate: the sample sets only the structure of employment, while the scale comes from the register.",
    "f": [r"L_{raw} = \sum_{i=1}^{n} \left(\text{Employed person}_i \times \text{FTE weight}_i\right)",
          r"L_{true} = \dfrac{\text{Official number of registered contracts}}{\text{Sample share of formal employment}}"],
    "facts": [("14,951", "refugees actually in work"), ("11,458", "with an employment contract"), ("76.6%", "share of formal employment")],
    "where": "Module 1 – the starting point for “Refugees actually in work” and “Share of formal employment”.",
    "try": True,
   },
   "B": {
    "label": "B · Productivity ψ",
    "h": "Step B: Deskilling and sectoral productivity",
    "txt": "Refugees often work below their qualifications – because of language or unrecognised diplomas. The coefficient ψ compares the "
           "community's median wage in a sector with the Bulgarian average in the same sector. ψ < 1 means lower value added than that of a local "
           "worker. An upper cap of 1.20 and a fallback value of 0.70 where data are missing protect the model from sample anomalies.",
    "f": [r"\psi_j = \dfrac{\text{Median net wage of the community in sector } j}{\text{Average net wage in Bulgaria in sector } j}"],
    "facts": [("0.88", "weighted average ψ today"), ("1.00", "ψ in the “Quality only” scenario"), ("1.20", "upper cap on ψ")],
    "where": "Module 1 – the “Productivity coefficient ψ” slider.",
   },
   "C": {
    "label": "C · Contribution to GDP",
    "h": "Step C: Contribution to GDP and the untapped potential",
    "txt": "The contribution to GDP is calculated using the production approach: effective labour by sector is multiplied by gross value added "
           "per employed person in Bulgaria and adjusted by ψ. The “Maximum” scenario assumes 66% employment, ψ = 1.00 and an educational "
           "multiplier that reflects people's actual education rather than their current (lower) job. The difference between the two scenarios is the untapped potential.",
    "f": [r"GDP_{current} = \sum_{j=1}^{k} \left(L_{eff,j} \times GVA_{bg,j} \times \psi_j\right)",
          r"GDP_{max} = \sum_{j=1}^{k} \left(L_{target,j} \times GVA_{bg,j} \times \psi_{target,j}\right) \times m_{edu}",
          r"GAP = GDP_{max} - GDP_{current}"],
    "facts": [("€496.3 million", "current contribution"), ("€1,188.9 million", "“Maximum” scenario"), ("€692.7 million", "untapped potential")],
    "where": "Module 1 – the bar towards the “Maximum” scenario; Module 2 – forgone benefits by legal status.",
   },
   "D": {
    "label": "D–E · Fiscal balance",
    "h": "Steps D and E: Consumption and net fiscal balance",
    "txt": "Revenue comes through two channels: VAT on household consumption and direct taxes and social security contributions on labour. "
           "Direct taxes are calculated for formally employed people only, while expenditure (public services, social assistance and subsidies "
           "for humanitarian accommodation) is charged to the whole community of 85,965 people, including the inactive. In the simulator, VAT "
           "grows in proportion to the contribution to GDP, i.e. with an unchanged consumption structure.",
    "f": [r"VAT_{rev} = \sum \left(\text{Net income}_i \times MPC_i \times \text{Effective VAT rate}\right)",
          r"Tax_{labour} = L_{formal} \times \text{Average gross income} \times \text{Tax wedge}",
          r"\text{Balance} = \left(VAT_{rev} + Tax_{labour}\right) - \text{Public expenditure}"],
    "facts": [("€121.3 million", "VAT today"), ("€24.3 million", "direct taxes and contributions today"), ("34.6%", "tax wedge")],
    "where": "Module 1 – “Direct taxes and social security contributions” and “Indirect taxes (VAT)”; Module 3 – the fiscal effect of the measures.",
   },
   "E": {
    "label": "Simulations",
    "h": "Simulation module: sensitivity and micro-policies",
    "txt": "Full integration is a theoretical optimum. The model therefore recalculates the contribution at a partial policy success rate s – "
           "the share of the untapped potential that actually turns into GDP. In addition, it assesses the effect of three specific measures: "
           "language training (+15% productivity for workers earning below the median), formalisation of informal employment (no effect on GDP "
           "but higher revenue) and access to childcare (equal employment rates for women and men).",
    "f": [r"GDP_{achieved}(s) = GDP_{current} + GAP \times s"],
    "facts": [("50–90%", "realistic range of s"), ("3", "isolated interventions")],
    "where": "Module 2 – the “Policy success rate” slider; Module 3 – the three micro-policies.",
   },
  },
  "f_h": "Formulas", "facts_h": "Key values", "where_h": "Where in the simulator",
  "try_h": "Try it: weekly working hours", "try_res": "FTE weight: <b>{w}</b>",
  "safe_h": "Five conservative assumptions",
  "safe": [
   ("Reduction of sample employment", "calibration against the registers lowers the employment rate reported in the survey."),
   ("Isolation of informal employment", "people without an employment contract are excluded from direct taxes, even though they create value added."),
   ("Medians instead of means", "individual highly paid specialists do not distort the ψ coefficient."),
   ("Productivity cap", "ψ ≤ 1.20, so that the contribution is not overstated in sectors with a lot of overtime."),
   ("Maximum fiscal burden", "full public expenditure is charged to every member of the community."),
  ],
  "safe_note": "If the net fiscal balance stays positive even with all these restrictions in place, the impact would be even greater under more realistic assumptions.",
  "data_h": "Data",
  "data": "SEIS 2025 (UNHCR's socio-economic survey of the forcibly displaced population) · NSI (gross value added and wages by sector) · "
          "General Labour Inspectorate (registered employment contracts) · State Agency for Refugees (data on people with international protection).",
  "full": "The model is described in full, including all formulas and assumptions, in Annex 1 to the report.",
 },
}

with tab4:
    m = METH[L]
    header(m["kick"], m["title"], m["sub"])
    st.markdown(f'<div class="callout" style="margin-top:0"><b>{m["approach_h"]}.</b> {m["approach"]}</div>'
                + kpis([kpi(lab, v, "", c) for (v, lab), c in zip(m["stats"], (TEAL, BLUE, DMAG))]).replace('class="kpis"', 'class="kpis stats"'),
                unsafe_allow_html=True)
    keys = list(m["steps"].keys())
    st.markdown(f'<div class="kicker" style="margin-top:22px">{m["steps_h"]}</div>', unsafe_allow_html=True)
    step = st.radio(m["pick"], keys, horizontal=True, format_func=lambda k: m["steps"][k]["label"],
                    key=f"meth_step_{L}", label_visibility="collapsed")
    d = m["steps"][step]
    st.markdown(f'<div class="mstep"><div class="mtitle" style="font-size:24px">{d["h"]}</div><p>{d["txt"]}</p>'
                f'<div class="kicker" style="margin-top:14px">{m["f_h"]}</div></div>', unsafe_allow_html=True)
    for f in d["f"]:
        st.latex(f)
    if d.get("try"):
        hrs = st.slider(m["try_h"], 0, 60, 40, 1, key=f"meth_try_{L}")
        w = 1.0 if hrs >= 35 else 0.5 if hrs >= 15 else 0.3
        st.markdown(f'<div class="src" style="margin-top:-6px">{m["try_res"].format(w=f"{w:.1f}")}</div>', unsafe_allow_html=True)
    facts = "".join(f'<div class="fact"><div class="fv">{v}</div><div class="fl">{lab}</div></div>' for v, lab in d["facts"])
    st.markdown(f'<div class="kicker">{m["facts_h"]}</div><div class="facts">{facts}</div>'
                f'<div class="where"><b>{m["where_h"]}:</b> {d["where"]}</div>', unsafe_allow_html=True)
    with st.expander(m["safe_h"]):
        st.markdown("".join(f'<p class="safe"><b>{a}</b> – {b}</p>' for a, b in m["safe"])
                    + f'<div class="callout" style="margin-top:8px">{m["safe_note"]}</div>', unsafe_allow_html=True)
    with st.expander(m["data_h"]):
        st.markdown(f'<p class="safe">{m["data"]}</p><p class="safe">{m["full"]}</p>', unsafe_allow_html=True)


st.markdown(f'<div class="foot">{t["side_about"]}<br>{t["footer"]}</div>', unsafe_allow_html=True)
