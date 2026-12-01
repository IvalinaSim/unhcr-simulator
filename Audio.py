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
if "lang_sel" not in st.session_state:
    st.session_state["lang_sel"] = "EN" if str(st.query_params.get("lang", "bg")).lower().startswith("en") else "BG"
_sp, _lc = st.columns([5, 1])
with _lc:
    lang_choice = st.radio("Език / Language", ["BG", "EN"], key="lang_sel", horizontal=True,
                           label_visibility="collapsed")
L = "en" if lang_choice == "EN" else "bg"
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
# 4. ДИЗАЙН (следва визуалната идентичност на доклада)
# =============================================================================
TEAL, BLUE, LTEAL, MAG, DMAG = "#006B8C", "#0088B0", "#66B8D0", "#D6006C", "#AB0057"
INK, DGREY, MGREY, LGREY, TINT = "#201E1D", "#4A4746", "#6B6766", "#E4E2E1", "#E3F1F6"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700;900&family=PT+Sans+Narrow:wght@400;700&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, p, li, label, input, button {{ font-family: 'Lato', sans-serif !important; color: {INK}; }}
.stApp {{ background: #FFFFFF; }}
.block-container {{ padding-top: 1.2rem; max-width: 1180px; }}
header[data-testid="stHeader"] {{ background: transparent; }}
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
  "hero_sub": "Симулатор към доклада „Оценка на макроикономическия принос и фискалния ефект от бежанците в България“. Променете допусканията и вижте как се променят приносът към БВП и приходите в бюджета.",
  "k1": "Модул 1", "k2": "Модул 2", "k3": "Модул 3",
  "bar_curr": "Текущ принос", "bar_add": "Допълнителен принос в сценария", "bar_rest": "Остава до сценарий „Максимум“",
  "bar2_curr": "Текущ принос", "bar2_rec": "Възвърнати ползи", "bar2_rest": "Невъзвърнати ползи",
  "total": "Общо",
  "side_about": "Симулаторът използва калибрираните стойности от модела в доклада. Сценариите оценяват потенциала при промяна на определени условия и не са прогноза.",
 },
 "en": {
  "hero_kick": "UNHCR Bulgaria · Interactive tool",
  "hero_sub": "A simulator accompanying the report “Assessment of the Macroeconomic Contribution and Fiscal Impact of Refugees in Bulgaria”. Change the assumptions and see how the contribution to GDP and budget revenue change.",
  "k1": "Module 1", "k2": "Module 2", "k3": "Module 3",
  "bar_curr": "Current contribution", "bar_add": "Additional contribution in the scenario", "bar_rest": "Remaining to the “Maximum” scenario",
  "bar2_curr": "Current contribution", "bar2_rec": "Benefits recovered", "bar2_rest": "Benefits not recovered",
  "total": "Total",
  "side_about": "The simulator uses the calibrated values of the model presented in the report. The scenarios assess the potential if certain conditions change; they are not a forecast.",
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

st.markdown(f'''<div class="hero"><div class="kick">{t["hero_kick"]}</div>
<h1>{t["title"]}</h1><p>{t["hero_sub"]}</p></div>''', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(t["tabs"])

# ---------------------------------------------------------------- Модул 1
with tab1:
    header(t["k1"], t["m1_title"], t["m1_sub"])
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        emp_rate = st.slider(t["m1_emp"], min_value=round(BASE_EMP_RATE, 1), max_value=66.0,
                             value=round(BASE_EMP_RATE, 1), step=0.1, format="%.1f", help=t["m1_emp_help"])
    with c2:
        psi = st.slider(t["m1_psi"], min_value=PSI_CURRENT, max_value=1.00, value=PSI_CURRENT,
                        step=0.01, format="%.2f", help=t["m1_psi_help"])
    with c3:
        formal_rate = st.slider(t["m1_formal"], min_value=round(BASE_FORMAL_RATE, 1), max_value=100.0,
                                value=round(BASE_FORMAL_RATE, 1), step=0.5, format="%.1f", help=t["m1_formal_help"])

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
    html += f'<div class="src">{t["m1_anchor"]}<br>{t["m1_vat_note"]}</div>'
    st.markdown(html, unsafe_allow_html=True)

# ---------------------------------------------------------------- Модул 2
with tab2:
    header(t["k2"], t["m2_title"], t["m2_sub_static"])
    c1, c2 = st.columns([1, 2], gap="large")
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
    html += f'<div class="src">{t["m2_success_help"]}<br>{t["m2_other_note"]}</div>'
    st.markdown(html, unsafe_allow_html=True)

# ---------------------------------------------------------------- Модул 3
with tab3:
    header(t["k3"], t["m3_title"], t["m3_sub"])
    c1, c2, c3 = st.columns(3, gap="large")
    shares = {}
    for col, key in zip((c1, c2, c3), ("lang", "form", "child")):
        with col:
            shares[key] = st.slider(t["pol"][key][0], 0, 100, 100, 5) / 100.0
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
        rows += f'''<tr><td style="border-left:4px solid {p['color']} !important; padding-left:12px"><b>{t['pol'][key][1]}</b>
            <div class="d">{t['pol'][key][2]}</div></td>
            <td class="n">{share * 100:.0f}%</td><td class="n" style="color:{TEAL}">{gdp_cell}</td>
            <td class="n" style="color:{BLUE}">{mln(p['tax'] * share, True)}</td></tr>'''
    rows += f'''<tr class="tot"><td>{t["total"]}</td><td></td><td class="n" style="color:{TEAL}">{mln(tot_gdp, True)}</td>
        <td class="n" style="color:{BLUE}">{mln(tot_tax, True)}</td></tr>'''
    th = t["th"]
    html += f'''<table class="rt"><thead><tr><th>{th[0]}</th><th style="text-align:right">{th[1]}</th>
        <th style="text-align:right">{th[2]}</th><th style="text-align:right">{th[3]}</th></tr></thead><tbody>{rows}</tbody></table>'''
    st.markdown(html, unsafe_allow_html=True)

st.markdown(f'<div class="foot">{t["side_about"]}<br>{t["footer"]}</div>', unsafe_allow_html=True)
