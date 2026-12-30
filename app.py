import streamlit as st
import math
import random

# Настройка на страницата
st.set_page_config(page_title="Моя Футболна Система - Starlizard Edition", layout="wide")

st.title("⚽ Футболна Симулационна Система (Ансамбъл от 30 000 симулации)")
st.write("Впиши данните за мача в съответните квадратчета по-долу, а системата ще изчисли всичко автоматично.")

# --- КВАДРАТЧЕ 1: ELO И УСЛОВИЯ НА МАЧА ---
st.markdown("### ⚙️ 1. Elo Рейтинги, Терен и Психология")
col_e1, col_e2, col_e3 = st.columns(3)

with col_e1:
    st.subheader("⭐ Elo Коефициенти")
    h_elo = st.number_input("Elo рейтинг (Домакин)", value=1650.0, step=10.0)
    a_elo = st.number_input("Elo рейтинг (Гост)", value=1520.0, step=10.0)
    home_advantage = st.number_input("Бонус домакинство (Elo)", value=75.0, step=5.0)

with col_e2:
    st.subheader("🌱 Състояние на терена")
    pitch_condition = st.selectbox(
        "Избери терен", 
        ["Нормален / Стандартен [1.00]", "Перфектен (Билярдна маса) [1.02]", "Тежък / Кален / Наводнен [0.90]"]
    )

with col_e3:
    st.subheader("🧠 Психическа форма")
    home_mot_select = st.selectbox(
        "Мотивация (Домакин)", 
        ["Нормална мотивация [1.00]", "Свръхмотивиран (Титла / Оцеляване) [1.08]", "Без мотивация / Отпуснат [0.92]"]
    )
    away_mot_select = st.selectbox(
        "Мотивация (Гост)", 
        ["Нормална мотивация [1.00]", "Свръхмотивиран (Титла / Оцеляване) [1.08]", "Без мотивация / Отпуснат [0.92]"]
    )

st.divider()

# --- КВАДРАТЧЕТА 2 И 3: СТАТИСТИКИ НА ОТБОРИТЕ ---
col_team1, col_team2 = st.columns(2)

with col_team1:
    st.markdown("### 🏠 Домакин (Отбор 1) - Статистики")
    h_xg_for = st.number_input("Общ xG За (Отбор 1)", value=1.65, step=0.05)
    h_xg_against = st.number_input("Общ xG Срещу (Отбор 1)", value=1.00, step=0.05)
    h_home_xg_for = st.number_input("xG За у дома (Отбор 1)", value=1.85, step=0.05)
    h_scored = st.number_input("Общо вкарани голове (Отбор 1)", value=1.70, step=0.05)
    h_conceded = st.number_input("Общо допуснати голове (Отбор 1)", value=0.90, step=0.05)

with col_team2:
    st.markdown("### ✈️ Гост (Отбор 2) - Статистики")
    a_xg_for = st.number_input("Общ xG За (Отбор 2)", value=1.25, step=0.05)
    a_xg_against = st.number_input("Общ xG Срещу (Отбор 2)", value=1.30, step=0.05)
    a_away_xg_for = st.number_input("xG За навън (Отбор 2)", value=1.15, step=0.05)
    a_away_xg_against = st.number_input("xG Срещу навън (Отбор 2)", value=1.40, step=0.05)
    a_scored = st.number_input("Общо вкарани голове (Отбор 2)", value=1.20, step=0.05)
    a_conceded = st.number_input("Общо допуснати голове (Отбор 2)", value=1.35, step=0.05)

st.divider()

# --- ПРЕВРЪЩАНЕ НА ИЗБОРИТЕ В МНОЖИТЕЛИ ---
pitch_mult = 1.02 if "Перфектен" in pitch_condition else (0.90 if "Тежък" in pitch_condition else 1.00)
home_mot = 1.08 if "Свръхмотивиран" in home_mot_select else (0.92 if "Без мотивация" in home_mot_select else 1.00)
away_mot = 1.08 if "Свръхмотивиран" in away_mot_select else (0.92 if "Без мотивация" in away_mot_select else 1.00)

# --- БУТОН ЗА СТАРТ НА СИМУЛАЦИЯТА ---
if st.button("🚀 Пусни симулацията на мача", type="primary", use_container_width=True):
    with st.spinner('Изчисляване на 30 000 симулации през трите модела (Поасон, Dixon-Coles, Динамичен)...'):
        
        # 1. Базова част по твоите формули
        base_lambda_home = (
            ((h_xg_for + a_xg_against) / 2) +
            ((h_home_xg_for + a_away_xg_against) / 2) +
            ((h_scored + a_conceded) / 2)
        ) / 3

        base_lambda_away = (
            ((a_xg_for + h_xg_against) / 2) +
            ((a_away_xg_for + h_home_xg_against) / 2) +
            ((a_scored + h_conceded) / 2)
        ) / 3

        # 2. Elo интеграция
        elo_diff = (h_elo + home_advantage) - a_elo
        elo_factor = (elo_diff / 400.0) * 0.15

        # 3. Финални ламбди с включени Elo, терен и мотивация
        lambda_home = max(0.2, base_lambda_home * (1.0 + elo_factor) * pitch_mult * home_mot)
        lambda_away = max(0.2, base_lambda_away * (1.0 - elo_factor) * pitch_mult * away_mot)

        # ПОМОЩНИ ФУНКЦИИ
        def poisson_sample(lmbda):
            L = math.exp(-lmbda)
            k = 0
            p = 1.0
            while True:
                k += 1
                p *= random.random()
                if p <= L:
                    return k - 1

        def run_pure_poisson_sims(l_home, l_away, n=10000):
            h_wins, draws, a_wins, over_25, btts = 0, 0, 0, 0, 0
            for _ in range(n):
                h = poisson_sample(l_home)
                a = poisson_sample(l_away)
                if h > a: h_wins += 1
                elif h == a: draws += 1
                else: a_wins += 1
                if (h + a) > 2.5: over_25 += 1
                if h > 0 and a > 0: btts += 1
            return {
                'home_win': h_wins / n, 'draw': draws / n, 'away_win': a_wins / n,
                'over_25': over_25 / n, 'btts': btts / n
            }

        def run_dixon_coles_sims(l_home, l_away, n=10000):
            rho = -0.1
            max_g = 6
            matrix = [[0.0] * (max_g + 1) for _ in range(max_g + 1)]
            for h in range(max_g + 1):
                for a in range(max_g + 1):
                    p = (math.exp(-l_home) * (l_home**h) / math.factorial(h)) * \
                        (math.exp(-l_away) * (l_away**a) / math.factorial(a))
                    tau = 1.0
                    if h == 0 and a == 0: tau = max(0.1, 1.0 - (l_home * l_away * rho))
                    elif h == 0 and a == 1: tau = max(0.1, 1.0 + (l_home * rho))
                    elif h == 1 and a == 0: tau = max(0.1, 1.0 + (l_away * rho))
                    elif h == 1 and a == 1: tau = max(0.1, 1.0 - rho)
                    matrix[h][a] = p * tau

            total = sum(sum(row) for row in matrix)
            for h in range(max_g + 1):
                for a in range(max_g + 1):
                    matrix[h][a] /= total

            h_wins, draws, a_wins, over_25, btts = 0, 0, 0, 0, 0
            outcomes, weights = [], []
            for h in range(max_g + 1):
                for a in range(max_g + 1):
                    outcomes.append((h, a))
                    weights.append(matrix[h][a])

            simulated_matches = random.choices(outcomes, weights=weights, k=n)
            for h, a in simulated_matches:
                if h > a: h_wins += 1
                elif h == a: draws += 1
                else: a_wins += 1
                if (h + a) > 2.5: over_25 += 1
                if h > 0 and a > 0: btts += 1
                
            return {
                'home_win': h_wins / n, 'draw': draws / n, 'away_win': a_wins / n,
                'over_25': over_25 / n, 'btts': btts / n
            }

        def run_dynamic_sims(l_home, l_away, n=10000):
            h_wins, draws, a_wins, over_25, btts = 0, 0, 0, 0, 0
            for _ in range(n):
                curr_l_h = l_home / 3.0
                curr_l_a = l_away / 3.0
                h_score, a_score = 0, 0
                for period in range(3):
                    lh_adj = curr_l_h
                    la_adj = curr_l_a
                    if h_score > a_score:
                        lh_adj *= 0.90
                        la_adj *= 1.10
                    elif a_score > h_score:
                        lh_adj *= 1.10
                        la_adj *= 0.90
                    h_score += poisson_sample(lh_adj)
                    a_score += poisson_sample(la_adj)
                if h_score > a_score: h_wins += 1
                elif h_score == a_score: draws += 1
                else: a_wins += 1
                if (h_score + a_score) > 2.5: over_25 += 1
                if h_score > 0 and a_score > 0: btts += 1
            return {
                'home_win': h_wins / n, 'draw': draws / n, 'away_win': a_wins / n,
                'over_25': over_25 / n, 'btts': btts / n
            }

        # ПУСКАНЕ
        res_poisson = run_pure_poisson_sims(lambda_home, lambda_away, 10000)
        res_dc = run_dixon_coles_sims(lambda_home, lambda_away, 10000)
        res_dyn = run_dynamic_sims(lambda_home, lambda_away, 10000)

        # СРЕДНО АРИТМЕТИЧНО
        final_home_win = (res_poisson['home_win'] + res_dc['home_win'] + res_dyn['home_win']) / 3.0
        final_draw = (res_poisson['draw'] + res_dc['draw'] + res_dyn['draw']) / 3.0
        final_away_win = (res_poisson['away_win'] + res_dc['away_win'] + res_dyn['away_win']) / 3.0
        final_over_25 = (res_poisson['over_25'] + res_dc['over_25'] + res_dyn['over_25']) / 3.0
        final_btts = (res_poisson['btts'] + res_dc['btts'] + res_dyn['btts']) / 3.0

        odds_home = 1 / final_home_win if final_home_win > 0 else 0
        odds_draw = 1 / final_draw if final_draw > 0 else 0
        odds_away = 1 / final_away_win if final_away_win > 0 else 0
        odds_over_25 = 1 / final_over_25 if final_over_25 > 0 else 0
        odds_btts = 1 / final_btts if final_btts > 0 else 0

        # --- РЕЗУЛТАТИ В КРАСИВИ ПАНЕЛИ ---
        st.markdown("### 📊 Резултати от симулацията")
        res_col1, res_col2 = st.columns(2)

        with res_col1:
            st.info(f"**Коригирана Ламбда Домакин:** {lambda_home:.3f}")
            st.info(f"**Коригирана Ламбда Гост:** {lambda_away:.3f}")
            
            st.subheader("📈 Справедливи Коефициенти (1X2)")
            st.write(f"**1 (Победа Домакин):** {odds_home:.2f}  ({final_home_win*100:.1f}%)")
            st.write(f"**X (Равенство):** {odds_draw:.2f}  ({final_draw*100:.1f}%)")
            st.write(f"**2 (Победа Гост):** {odds_away:.2f}  ({final_away_win*100:.1f}%)")

        with res_col2:
            st.subheader("🥅 Основни Пазари за Голове")
            st.metric(label="Над 2.5 Гола Коефициент", value=f"{odds_over_25:.2f}", delta=f"{final_over_25*100:.1f}%")
            st.metric(label="Гол / Гол (BTTS)", value=f"{odds_btts:.2f}", delta=f"{final_btts*100:.1f}%")
