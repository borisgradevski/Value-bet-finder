import streamlit as st
import math
import random

st.set_page_config(page_title="Футболна Симулационна Система - Pro Edition", layout="wide")
st.title("⚽ Професионална Футболна Симулационна Система (30 000 Симулации)")
st.write(
    "Ансамблов модел с приоритет на Overall xG (70%) + Home/Away xG (30%), клиничност (20% реални голове), "
    "Elo, умора, контузии, метеорология, Диксън-Коулс, динамична времева симулация и изчистени модули за играчи."
)

def num(label, value, step=0.05, min_value=0.10, fmt="%.2f", **kw):
    return st.number_input(label, min_value=min_value, value=value, step=step, format=fmt, **kw)

# --- СЕКЦИЯ 1: ЛИГА, ELO И ВРЕМЕ ---
st.markdown("### ⚙️ 1. Лига, Elo Рейтинги и Метеорологични Условия")
col_e1, col_e2, col_e3 = st.columns(3)
with col_e1:
    st.subheader("🏆 Лига и Домакинство")
    league_avg_xg_team = num("Среден xG на отбор за мач в лигата", 1.35, min_value=0.60, max_value=2.50)
    home_advantage_elo = st.number_input("Домакинско предимство (Elo точки)", value=65.0, step=5.0)
    k_factor = num("K-Фактор (Elo тежест)", 0.06, 0.005, 0.00, "%.3f", max_value=0.25)
with col_e2:
    st.subheader("⭐ Elo Рейтинги")
    h_elo = st.number_input("Elo рейтинг (Домакин)", value=1680.0, step=10.0)
    a_elo = st.number_input("Elo рейтинг (Гост)", value=1510.0, step=10.0)
with col_e3:
    st.subheader("🌤️ Време и Температура")
    weather_type = st.selectbox("Метеорологични условия", [
        "Нормално (Слънчево / Облачно)",
        "Лек дъжд (бърза топка)",
        "Силен дъжд / Тежък терен",
        "Силна жега / Мраз / Силен вятър"])
    temp_c = st.slider("Температура (°C)", min_value=-10, max_value=40, value=16)

# --- СЕКЦИЯ 2: xG И РЕАЛНИ ГОЛОВЕ ---
st.markdown("### 📊 2. Очаквани Голове (xG - 80%) и Реални Голове (Клиничност - 20%)")
col_s1, col_s2 = st.columns(2)
with col_s1:
    st.subheader("🏠 Домакин (Отбор 1)")
    h_xgf_overall = num("Общо xG For / мач (Домакин)", 1.65)
    h_xga_overall = num("Общо xG Against / мач (Домакин)", 1.00)
    h_xgf_home = num("xG For у дома / мач (Домакин)", 1.80)
    h_xga_home = num("xG Against у дома / мач (Домакин)", 0.90)
    h_scored_avg = num("Реално вкарани голове / мач (Домакин)", 1.70)
    h_conceded_avg = num("Реално допуснати голове / мач (Домакин)", 0.95)
with col_s2:
    st.subheader("✈️ Гост (Отбор 2)")
    a_xgf_overall = num("Общо xG For / мач (Гост)", 1.30)
    a_xga_overall = num("Общо xG Against / мач (Гост)", 1.30)
    a_xgf_away = num("xG For навън / мач (Гост)", 1.15)
    a_xga_away = num("xG Against навън / мач (Гост)", 1.35)
    a_scored_avg = num("Реално вкарани голове / мач (Гост)", 1.25)
    a_conceded_avg = num("Реално допуснати голове / мач (Гост)", 1.30)

# --- СЕКЦИЯ 3: УМОРА И КОНТУЗИИ ---
st.markdown("### 🏥 3. Умора (Дни почивка) и Контузии")
att_inj_map = {
    "Всички ключови на линия [1.00]": 1.00,
    "1 важен титуляр липсва [0.96]": 0.96,
    "Основен голмайстор / плеймейкър липсва [0.91]": 0.91,
    "2+ ключови атакуващи играчи липсват [0.84]": 0.84
}
def_inj_map = {
    "Пълна защита и титулярен вратар [1.00]": 1.00,
    "1 титулярен защитник липсва [1.05]": 1.05,
    "Основен вратар или 2+ титулярни защитници липсват [1.12]": 1.12
}
col_u1, col_u2 = st.columns(2)
with col_u1:
    st.subheader("🏠 Състояние на Домакина")
    h_rest_days = st.selectbox("Дни почивка след последния мач (Домакин)", [2, 3, 4, 5, 6, 7], index=4)
    h_att_inj = st.selectbox("Отсъстващи в атака (Домакин)", list(att_inj_map))
    h_def_inj = st.selectbox("Отсъстващи в защита / вратар (Домакин)", list(def_inj_map))
with col_u2:
    st.subheader("✈️ Състояние на Госта")
    a_rest_days = st.selectbox("Дни почивка след последния мач (Гост)", [2, 3, 4, 5, 6, 7], index=2)
    a_att_inj = st.selectbox("Отсъстващи в атака (Гост)", list(att_inj_map))
    a_def_inj = st.selectbox("Отсъстващи в защита / вратар (Гост)", list(def_inj_map))

# --- СЕКЦИЯ 4: ФОРМА ---
st.markdown("### 📈 4. Текуща Форма (Последни 5 мача и Сила на Съперника)")
form_options = ["W", "D", "L"]
opp_options = ["Силен", "Среден", "Слаб"]
opp_weights = {"Силен": 1.25, "Среден": 1.00, "Слаб": 0.75}
recency_weights = [1.45, 1.25, 1.10, 0.95, 0.85]

def calculate_weighted_form(results, opponents):
    total = 0.0
    for res, opp, rec_w in zip(results, opponents, recency_weights):
        if res == "W":
            pts = 1.0
        elif res == "D":
            pts = 0.35
        else:
            pts = {"Силен": -0.20, "Среден": -0.35, "Слаб": -0.50}[opp]
        total += pts * opp_weights[opp] * rec_w
    return total

def form_inputs(title, side, def_res, def_opp):
    st.subheader(title)
    results, opponents = [], []
    for i in range(5):
        c1, c2 = st.columns(2)
        with c1:
            results.append(st.selectbox(f"Мач {i+1} (Резултат)", form_options, index=form_options.index(def_res[i]), key=f"{side}r_{i}"))
        with c2:
            opponents.append(st.selectbox(f"Мач {i+1} (Съперник)", opp_options, index=opp_options.index(def_opp[i]), key=f"{side}o_{i}"))
    colors = {"W": "#2ecc71", "D": "#95a5a6", "L": "#e74c3c"}
    badges = "".join(f'<span style="background:{colors[r]};color:white;padding:4px 8px;margin:2px;border-radius:4px;font-weight:bold;">{r}</span>' for r in results)
    st.markdown(f"Серия: {badges}", unsafe_allow_html=True)
    return results, opponents

col_f1, col_f2 = st.columns(2)
with col_f1:
    h_res_list, h_opp_list = form_inputs("🏠 Форма на Домакина", "h",
        ["W", "W", "D", "W", "L"], ["Среден", "Слаб", "Силен", "Среден", "Среден"])
with col_f2:
    a_res_list, a_opp_list = form_inputs("✈️ Форма на Госта", "a",
        ["L", "D", "W", "L", "D"], ["Силен", "Среден", "Слаб", "Среден", "Слаб"])

# --- СЕКЦИЯ 5: ПАЗАРНИ КОЕФИЦИЕНТИ ---
st.markdown("### 💰 5. Пазарни Коефициенти за Value Проверка (По избор)")
use_market_odds = st.checkbox("Сравни с коефициенти на букмейкър (премахва маржа и изчислява EV%)", value=False)
m_col1, m_col2, m_col3 = st.columns(3)
with m_col1:
    mkt_1 = num("Коефициент 1 (Домакин)", 1.80, min_value=1.01, disabled=not use_market_odds)
with m_col2:
    mkt_x = num("Коефициент X (Равенство)", 3.70, min_value=1.01, disabled=not use_market_odds)
with m_col3:
    mkt_2 = num("Коефициент 2 (Гост)", 4.30, min_value=1.01, disabled=not use_market_odds)

# --- СЕКЦИЯ 6: МОДУЛИ ИГРАЧИ ---
st.markdown("### 🎯 6. Модули Играчи (Удари, Точни удари, Фаулове, Спасявания)")
prop_tabs = st.tabs(["🎯 Удари", "🥅 Точни удари", "🛑 Фаулове", "🧤 Спасявания"])

def render_player_base_inputs(prefix, title, defaults, line_idx):
    enabled = st.checkbox(f"Активирай модул: {title}", value=False, key=f"{prefix}_enabled")
    off = not enabled
    cfg = {"enabled": enabled, "title": title}

    def field(name, label, value, step, min_value=0.0, fmt="%.2f", **kw):
        cfg[name] = num(label, value, step, min_value, fmt, disabled=off, key=f"{prefix}_{name}", **kw)

    c1, c2, c3 = st.columns(3)
    with c1:
        cfg["league_name"] = st.text_input("Лига / Турнир", value="", disabled=off, key=f"{prefix}_league")
        field("season_val", f"{title} за сезона (Играч)", defaults["season_val"], 1.0, fmt="%.1f")
        field("season_min", "Минути за сезона (Играч)", defaults["season_min"], 10.0, 1.0, "%.0f")
        field("pos_avg", "Средно / 90 за позицията (приор)", defaults["pos_avg"], 0.05, 0.05)
        field("prior_m", "Байесово тегло на приора (m)", defaults["prior_m"], 0.5, fmt="%.1f")
    with c2:
        field("recent_val", "Последна извадка (по избор)", 0.0, 1.0, fmt="%.1f")
        field("recent_min", "Минути последна извадка (по избор)", 0.0, 10.0, fmt="%.0f")
        field("recent_w", "Тежест на последната извадка (w)", 0.5, 0.1)
        field("exp_min", "Очаквани минути в мача", defaults["exp_min"], 1.0, 1.0, "%.0f", max_value=120.0)
    with c3:
        cfg["line"] = st.selectbox("Линия за сравнение (Над/Под)", [0.5, 1.5, 2.5, 3.5, 4.5, 5.5], index=line_idx, disabled=off, key=f"{prefix}_line")
        field("odds", "Коефициент на букмейкъра (по избор)", 0.0, 0.05)
    return cfg

def add(cfg, prefix, name, label, value, step, min_value=0.0, fmt="%.2f", **kw):
    cfg[name] = num(label, value, step, min_value, fmt, disabled=not cfg["enabled"], key=f"{prefix}_{name}", **kw)

# 6.1 УДАРИ
with prop_tabs[0]:
    shots_cfg = render_player_base_inputs("shots", "Удари",
        {"season_val": 24.0, "season_min": 900.0, "pos_avg": 2.20, "prior_m": 4.0, "exp_min": 78.0}, 2)
    c1, c2, c3 = st.columns(3)
    with c1:
        add(shots_cfg, "shots", "team_avg", "Удари на отбора на играча / мач", 13.5, 0.5, 1.0)
        add(shots_cfg, "shots", "league_team_avg", "Средни удари на отбор в лигата / мач", 12.5, 0.5, 1.0)
    with c2:
        add(shots_cfg, "shots", "opp_conceded", "Допуснати удари от съперника / мач", 12.5, 0.5, 1.0)
        add(shots_cfg, "shots", "opp_league_avg", "Средни допуснати удари в лигата / мач", 12.5, 0.5, 1.0)
    with c3:
        add(shots_cfg, "shots", "opp_vs_pos", "Допуснати удари от съперника vs позиция / мач", 0.0, 0.1)
        add(shots_cfg, "shots", "league_vs_pos", "Средно в лигата vs позиция", 0.0, 0.2)
        shots_cfg["pos_matches"] = st.number_input("Мачове в извадката (позиция vs съперник)", min_value=0, value=12, step=1, disabled=not shots_cfg["enabled"], key="shots_pos_matches")
        add(shots_cfg, "shots", "set_piece_bonus", "Бонус стандарти (дузпи/преки / 90)", 0.0, 0.05)

# 6.2 ТОЧНИ УДАРИ
with prop_tabs[1]:
    sot_cfg = render_player_base_inputs("sot", "Точни удари",
        {"season_val": 8.0, "season_min": 900.0, "pos_avg": 0.85, "prior_m": 5.0, "exp_min": 78.0}, 0)
    c1, c2 = st.columns(2)
    with c1:
        add(sot_cfg, "sot", "opp_conceded", "Допуснати точни удари от съперника / мач", 4.3, 0.2, 0.5)
        add(sot_cfg, "sot", "league_avg", "Средни точни удари в лигата / мач", 4.3, 0.2, 0.5)
    with c2:
        add(sot_cfg, "sot", "ctx_mult", "Коректив стандарти/точност (множител)", 1.00, 0.05, 0.50, max_value=1.50)

# 6.3 ФАУЛОВЕ
with prop_tabs[2]:
    on = st.checkbox("Активирай модул: Фаулове", value=False, key="fouls_enabled")
    fouls_cfg = {"enabled": on}

    def f(name, label, value, step=0.1, min_value=0.0, **kw):
        add(fouls_cfg, "fouls", name, label, value, step, min_value, **kw)

    fouls_cfg["side"] = st.selectbox("Играчът е от отбора на", ["Домакин", "Гост"], disabled=not on, key="fouls_side")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Играч**")
        f("F", "Фаулове за сезона", 14.0, 1.0, 1.0)
        f("X", "1 фаул на колко минути", 64.0, 1.0, 1.0)
        f("games", "Мачове за сезона", 12.0, 1.0, 1.0)
        f("F10", "Фаулове в последните 10 мача", 15.0, 1.0)
        f("min10", "Минути в последните 10 мача", 800.0, 10.0)
        f("r_pos", "Средно за позицията / 90", 1.35, 0.05)
        f("exp_min", "Очаквани минути", 78.0, 1.0, 1.0, max_value=120.0)
    with c2:
        st.markdown("**Отбори и позиция**")
        f("L", "Средно фаулове на отбор / мач в лигата", 11.2, 0.1, 1.0)
        f("won_all", "Спечелени от съперника: общо", 12.0)
        f("won_venue", "Спечелени от съперника: дом./гост в този мач", 11.4)
        f("team_all", "Фаулове на отбора на играча: общо", 11.5, 0.1, 1.0)
        f("team_venue", "Фаулове на отбора на играча: дом./гост в този мач", 11.0)
        f("pos_vs", "Фаулове на позицията срещу съперника", 1.9)
        f("pos_league", "Средно в лигата за позицията", 1.6)
        f("pos_n", "Мачове в извадката за позицията", 12.0, 1.0)
    with c3:
        st.markdown("**Съдия и пазар**")
        f("ref_all", "Съдия: всички турнири (общо за мача)", 25.0)
        f("ref_lg", "Съдия: в лигата (общо за мача)", 24.0)
        fouls_cfg["line"] = st.selectbox("Линия", [0.5, 1.5, 2.5, 3.5], index=1, disabled=not on, key="fouls_line")
        f("hits", "В колко от последните 10 е минал линията", 5.0, 1.0, max_value=10.0)
        f("odds", "Коефициент за Над (по избор)", 0.0, 0.05)

def simulate_fouls(c, ctx):
    n = c["F"] * c["X"] / 90
    r = (c["F"] + 0.3 * c["F10"] + 5 * c["r_pos"]) / (n + 0.3 * c["min10"] / 90 + 5)
    T = ((0.65 * c["won_all"] + 0.35 * c["won_venue"]) / c["L"]) ** 0.7
    P, w = 1.0, 0.0
    if c["pos_vs"] > 0 and c["pos_league"] > 0:
        P = (c["pos_vs"] / c["pos_league"]) ** 0.7
        w = c["pos_n"] / (c["pos_n"] + 10)
    O = w * P + (1 - w) * T
    H = (0.65 * c["team_all"] + 0.35 * c["team_venue"]) / c["team_all"]
    own, other = ctx["h_lambda"], ctx["a_lambda"]
    if c["side"] == "Гост":
        own, other = other, own
    M = 1 - 0.15 * (own - other) / (own + other)
    R = (0.65 * c["ref_all"] + 0.35 * c["ref_lg"]) / (2 * c["L"])
    lam = r * c["exp_min"] / 90 * O * H * M * R

    st.markdown("---")
    st.subheader("📌 Фаулове")
    st.metric("Очаквани фаулове (λ)", f"{lam:.2f}")
    st.caption(f"r {r:.2f} | O {O:.3f} | H {H:.3f} | M {M:.3f} | R {R:.3f} | Ср. минути на мач: {c['F'] * c['X'] / c['games']:.0f}")

    for line in [0.5, 1.5, 2.5, 3.5]:
        p = 1 - sum(poisson_pmf(k, lam) for k in range(int(line + 0.5)))
        chosen = line == c["line"]
        if chosen:
            p = 0.9 * p + 0.1 * c["hits"] / 10
        p = min(max(p, 0.001), 0.999)
        note = " (с формата)" if chosen else ""
        st.write(f"**Над {line}:** {p * 100:.1f}% ({1 / p:.2f}){note} | Под: {(1 - p) * 100:.1f}% ({1 / (1 - p):.2f})")
        if chosen and c["odds"] > 1:
            st.write(f"**EV за Над {line} @ {c['odds']:.2f}:** {(p * c['odds'] - 1) * 100:+.1f}%")

# 6.4 СПАСЯВАНИЯ
with prop_tabs[3]:
    saves_cfg = render_player_base_inputs("saves", "Спасявания",
        {"season_val": 32.0, "season_min": 900.0, "pos_avg": 3.10, "prior_m": 4.0, "exp_min": 90.0}, 2)
    c1, c2, c3 = st.columns(3)
    with c1:
        saves_cfg["opp_side"] = st.selectbox("Съперник, който атакува вратаря", ["Гост", "Домакин"], disabled=not saves_cfg["enabled"], key="saves_opp_side")
        add(saves_cfg, "saves", "faced", "Точни удари срещу вратаря за сезона", 45.0, 1.0)
    with c2:
        add(saves_cfg, "saves", "opp_sot_avg", "Точни удари на съперника / мач", 4.6, 0.2, 0.5)
        add(saves_cfg, "saves", "league_sot_avg", "Средни точни удари в лигата / мач", 4.3, 0.2, 0.5)
    with c3:
        add(saves_cfg, "saves", "save_pct_prior", "Среден % спасявания в лигата", 0.70, 0.02, 0.30, max_value=0.95)
        add(saves_cfg, "saves", "ctx_mult", "Коректив точност съперник (множител)", 1.00, 0.05, 0.50, max_value=1.50)
# --- ПОМОЩНИ ФУНКЦИИ ---
def get_fatigue_mult(days):
    return {2: 0.935, 3: 0.965, 4: 0.98, 5: 0.99}.get(days, 1.00)

def get_weather_mult(w_type, temp):
    mult = {"Лек дъжд (бърза топка)": 1.01,
            "Силен дъжд / Тежък терен": 0.955,
            "Силна жега / Мраз / Силен вятър": 0.935}.get(w_type, 1.00)
    if temp >= 31: mult *= 0.96
    elif temp >= 27: mult *= 0.985
    elif temp <= -2: mult *= 0.96
    return mult

def sample_poisson(lmbd):
    if lmbd <= 0:
        return 0
    limit, k, p = math.exp(-lmbd), 0, 1.0
    while p > limit:
        k += 1
        p *= random.random()
    return k - 1

def poisson_pmf(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(k)

def simulate_prop_module(cfg, weather_mult, mode, ctx):
    league_label = cfg["league_name"].strip() or "Непосочена лига"
    st.markdown("---")
    st.subheader(f"📌 {cfg['title']} — {league_label}")

    # Байесова честота на 90 минути
    n90 = cfg["season_min"] / 90.0
    rate_raw = cfg["season_val"] / n90
    if cfg["recent_min"] > 0:
        recent_n90 = cfg["recent_min"] / 90.0
        rate_raw = (cfg["season_val"] + cfg["recent_w"] * cfg["recent_val"]) / (n90 + cfg["recent_w"] * recent_n90)
    mu_player = (rate_raw * n90 + cfg["prior_m"] * cfg["pos_avg"]) / (n90 + cfg["prior_m"])

    if mode in ("shots", "fouls"):
        power = 0.75 if mode == "shots" else 0.70
        if mode == "shots":
            general = (cfg["opp_conceded"] / cfg["opp_league_avg"]) ** power
            vs_pos, matches = cfg["opp_vs_pos"], cfg["pos_matches"]
        else:
            general = (cfg["fouls_drawn_opp"] / cfg["fouls_drawn_league"]) ** power
            vs_pos, matches = cfg["opp_pos_fouls_avg"], cfg["opp_pos_matches"]

        opp_idx = general
        if vs_pos > 0 and cfg["league_vs_pos"] > 0 and matches > 0:
            w = 0.60 if matches >= 15 else (0.40 if matches >= 8 else 0.25)
            opp_idx = w * (vs_pos / cfg["league_vs_pos"]) ** power + (1 - w) * general

        if mode == "shots":
            team_idx = (cfg["team_avg"] / cfg["league_team_avg"]) ** power
            weather_m = 1 + 0.6 * (weather_mult - 1)
            rate_90 = (mu_player + cfg["set_piece_bonus"]) * team_idx * opp_idx * weather_m
        else:
            weather_m = 1 + 0.3 * (weather_mult - 1)
            rate_90 = mu_player * opp_idx * cfg["ref_mult"] * weather_m
        info = f"Байесов /90: {mu_player:.2f} | Opp Idx: {opp_idx:.3f}"

    elif mode == "sot":
        opp_idx = (cfg["opp_conceded"] / cfg["league_avg"]) ** 0.50
        weather_m = 1 + 0.5 * (weather_mult - 1)
        rate_90 = mu_player * opp_idx * cfg["ctx_mult"] * weather_m
        info = f"Байесов SoT/90: {mu_player:.2f} | Opp Idx: {opp_idx:.3f}"

    else:  # saves
        opp_lambda = ctx["a_lambda"] if cfg["opp_side"] == "Гост" else ctx["h_lambda"]
        model_sot = cfg["league_sot_avg"] * opp_lambda / ctx["league_xg"]
        sot_exp = 0.5 * cfg["opp_sot_avg"] + 0.5 * model_sot
        faced = max(cfg["faced"], cfg["season_val"]) if cfg["faced"] > 0 else 0
        saved = cfg["season_val"] if faced > 0 else 0
        save_pct = (saved + 50 * cfg["save_pct_prior"]) / (faced + 50)
        rate_90 = sot_exp * save_pct * cfg["ctx_mult"]
        info = f"Очаквани SoT: {sot_exp:.2f} | % спасявания: {save_pct:.2f}"

    lam = max(0.0, min(rate_90 * cfg["exp_min"] / 90.0, 50.0))
    st.metric(label=f"Очаквани {cfg['title'].lower()} (λ)", value=f"{lam:.2f}")
    st.caption(f"Лига: {league_label} | {info}")

    def over_under(line):
        under = sum(poisson_pmf(k, lam) for k in range(int(line + 0.5))) * 100
        return max(0.0, 100 - under), under

    for line in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5]:
        over, under = over_under(line)
        st.write(f"**Над/Под {line}:** Над {over:.1f}% ({100 / max(over, 0.1):.2f}) | Под {under:.1f}% ({100 / max(under, 0.1):.2f})")

    if cfg["odds"] > 1.0:
        over, under = over_under(cfg["line"])
        st.write(f"**EV ({cfg['line']} @ {cfg['odds']:.2f}):** Над {over * cfg['odds'] - 100:+.1f}% | Под {under * cfg['odds'] - 100:+.1f}%")

# --- СИМУЛАЦИЯ ---
if st.button("🚀 Стартирай Пълната Симулация (30 000 мача)", type="primary"):
    avg = league_avg_xg_team

    def blend(overall, venue, goals):
        return 0.80 * (0.70 * overall / avg + 0.30 * venue / avg) + 0.20 * goals / avg

    h_att = blend(h_xgf_overall, h_xgf_home, h_scored_avg) * att_inj_map[h_att_inj]
    h_def = blend(h_xga_overall, h_xga_home, h_conceded_avg) * def_inj_map[h_def_inj]
    a_att = blend(a_xgf_overall, a_xgf_away, a_scored_avg) * att_inj_map[a_att_inj]
    a_def = blend(a_xga_overall, a_xga_away, a_conceded_avg) * def_inj_map[a_def_inj]

    elo_shift = ((h_elo + home_advantage_elo - a_elo) / 400.0) * k_factor
    h_form = calculate_weighted_form(h_res_list, h_opp_list)
    a_form = calculate_weighted_form(a_res_list, a_opp_list)
    form_diff = (h_form - a_form) * 0.006
    h_fat, a_fat = get_fatigue_mult(h_rest_days), get_fatigue_mult(a_rest_days)
    weather_mult = get_weather_mult(weather_type, temp_c)

    l1 = avg * h_att * a_def * max(0.65, 1 + elo_shift) * (1 + form_diff) * h_fat * weather_mult
    l2 = avg * a_att * h_def * max(0.65, 1 - elo_shift) * (1 - form_diff) * a_fat * weather_mult
    l1, l2 = max(0.15, min(5.50, l1)), max(0.15, min(5.50, l2))

    results = []

    # 1. Чист Поасон
    for _ in range(10000):
        results.append((sample_poisson(l1), sample_poisson(l2)))

    # 2. Диксън-Коулс
    rho = -0.10
    tau = {(0, 0): 1 - l1 * l2 * rho, (1, 0): 1 + l2 * rho,
           (0, 1): 1 + l1 * rho, (1, 1): 1 - rho}
    scores = [(i, j) for i in range(7) for j in range(7)]
    weights = [poisson_pmf(i, l1) * poisson_pmf(j, l2) * max(0.01, tau.get((i, j), 1.0)) for i, j in scores]
    results += random.choices(scores, weights=weights, k=10000)

    # 3. Динамична времева симулация
    for _ in range(10000):
        hg, ag = 0, 0
        for step in range(6):
            c1, c2 = l1 / 6, l2 / 6
            if step >= 4:
                if h_rest_days <= 3: c1 *= 0.95
                if a_rest_days <= 3: c2 *= 0.95
            if hg > ag:
                c1, c2 = c1 * 0.88, c2 * 1.12
            elif ag > hg:
                c1, c2 = c1 * 1.12, c2 * 0.88
            hg += sample_poisson(c1)
            ag += sample_poisson(c2)
        results.append((hg, ag))

    total = len(results)
    p1 = sum(h > a for h, a in results) / total
    px = sum(h == a for h, a in results) / total
    p2 = 1 - p1 - px

    st.success("✅ Всички 30 000 симулации приключиха успешно!")
    r1, r2 = st.columns(2)
    with r1:
        st.subheader("📈 Справедливи Коефициенти (1X2)")
        for name, p in [("1 (Домакин)", p1), ("X (Равенство)", px), ("2 (Гост)", p2)]:
            st.write(f"**{name}:** {1 / max(p, 0.001):.2f}  ({p * 100:.1f}%)")
    with r2:
        st.subheader("📊 Крайни Очаквани Голове (λ)")
        st.metric("Финална λ Домакин", f"{l1:.2f}")
        st.metric("Финална λ Гост", f"{l2:.2f}")
        st.caption(f"Време {weather_mult:.3f} | Умора: {h_fat:.3f} / {a_fat:.3f} | Форма: {h_form:+.2f} / {a_form:+.2f}")

    if use_market_odds:
        st.markdown("---")
        st.subheader("💎 Сравнение с Пазара (Без Марж и EV%)")
        margin = 1 / mkt_1 + 1 / mkt_x + 1 / mkt_2
        for name, p, odds in [("1", p1, mkt_1), ("X", px, mkt_x), ("2", p2, mkt_2)]:
            st.write(f"**{name}:** Модел {p * 100:.1f}% vs Пазар {100 / odds / margin:.1f}% | **EV: {(p * odds - 1) * 100:+.1f}%**")
        st.caption(f"Марж на коефициентите: {(margin - 1) * 100:.1f}%")

    st.markdown("---")
    st.subheader("⚽ Над / Под Голове")
    for col, line in zip(st.columns(3), [1.5, 2.5, 3.5]):
        over = sum(h + a > line for h, a in results) / total
        with col:
            st.write(f"Над {line}: **{over * 100:.1f}%** ({1 / max(over, 0.001):.2f})")
            st.write(f"Под {line}: **{(1 - over) * 100:.1f}%** ({1 / max(1 - over, 0.001):.2f})")

    ctx = {"h_lambda": l1, "a_lambda": l2, "league_xg": avg}
    for cfg, mode in [(shots_cfg, "shots"), (sot_cfg, "sot"), (fouls_cfg, "fouls"), (saves_cfg, "saves")]:
        if not cfg["enabled"]:
            continue
        if mode == "fouls":
            simulate_fouls(cfg, ctx)
            continue
        lam = simulate_prop_module(cfg, weather_mult, mode, ctx)
        if mode == "shots":
            ctx["shots_lambda"] = lam    
