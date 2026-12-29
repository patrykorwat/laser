# Reprodukcja i weryfikacja arXiv:2605.00959 (Levitt, „Separation of even-even from even-odd isotopes using ultrafast lasers”)

Data: 2026-12-29. Kod: `wigner.py` (6j dokładny, zgodny z sympy do 1e-17), `sim.py` (model), `verify.py`, `optimize*.py`, `extend_scan.py` (cron). Wyniki: `results.json`, `results_opt*.json`, `results_ext.json`, wykresy `figs/`.

## Model (jak w paperze)
Baza |g,F⟩⊕|m,F′⟩ (F = |J−I|..J+I). Sprzężenie dipolowe c_{FF′} = (−1)^{F′+Jg+I+1}√((2F+1)(2F′+1)) {Jg Jm 1; F′ F I} (Eq. 1). Impuls szerokopasmowy: H_drive = (Ω/2)·C/c_rms, gdzie **c_rms² = (1/n_kanałów)Σc²** — ta normalizacja („π na sprzężeniu rms”) odtwarza Tabelę I. H_free = diag(E_g(F), E_m(F′)), E_J(F) = (A_J/2)K + B_J K(K+1), K = F(F+1)−J(J+1)−I(I+1). ρ0 = Σ w_F|g,F⟩⟨g,F|, w_F ∝ (2F+1). Sekwencja Ramseya: U1 = e^{−iH_drive π/Ω}, Uτ = e^{−iH_free τ}, U2 = U1†, Pm = Tr(P̂_m U2UτU1ρ0U1†Uτ†U2†).

## Weryfikacja tez
| Teza | Wynik |
|---|---|
| Pm(I=0) = 0 dokładnie dla każdego Ω, τ | **PRAWDA** — max \|Pm\| ~ 1e-31 (dowód: dla I=0 H_free=0, więc U2UτU1 = I). Działa też dla dowolnego pola impulsu θ |
| Tabela I (10 układów) | **ODTWORZONA** — max różnica 0.005 (zaokrąglenia): np. (4,5,7/2): 0.4443 vs 0.444; (5,6,9/2): 0.4540 vs 0.454 |
| dim = ng+nm, 21 kanałów dla (4,5,7/2) | **PRAWDA** (8+8=16, 21 kanałów ΔF=0,±1) |
| Pm(τ): rośnie, „overshoot”, zbiega do limitu ~1/A_HF | **PRAWDA** — max 0.569 przy τ≈10.8 ns, zbiega do 0.4443 (dla rozrzutu ~GHz) |
| Pm niezależy od Ω powyżej Ω/A_HF ~ 10 (2 dekady) | **PRAWDA jakościowo** w modelu pełnym (H_free też w impulsie): plateau 0.447 dla Ω/A_HF ≳ 50, spadek poniżej ~10. **Uwaga: w modelu „split” jak w równaniach paperu (U1 = e^{−iH_drive π/Ω}) Pm jest dokładnie Ω-niezależne dla KAŻDEGO Ω** — Fig. 2b wymaga H_free w impulsie; to wewnętrzna niespójność paperu |
| Pm(I>0) ∈ [0.23, 0.47], najniższe dla I=1/2, rośnie z I | **Dla wierszy Tabeli I: TAK** (0.27–0.47; wiersze I=1/2 najniższe). W pełnym gridzie (396 układów): zakres [0.06, 0.54], średnia rośnie z I (0.33→0.38), min nie monotoniczne |
| Wzbogacenie >90% jednym przejściem z 0.7% przy „kilku torach” | **FAŁSZ jako podane**: z Eq. (2) xp>0.9 ⇔ S>1277 ⇔ Pcoll<3.5e-4. Z Eq. (3) (σd = kinetyczny ~1.1e-18 m², UF6, 300 K, v=190 m/s): przy 3 torrach Pcoll≈0.17 (τ=8 ns) → S≈2.7, xp≈1.9%; >90% wymaga P ≲ 0.006 torra (τ=8 ns) lub ≲ 0.02–0.2 torra przy τ* ~ 1/rozrzut. „Kilka torów → Pcoll~1e-4” jest przeszacowane o ~2–3 rzędy (chyba że σd ≪ kinetyczny) |
| δΩ/Ω ~ 2BR/∆int < 1e-5 dla R=100, B=0.01 cm⁻¹, ∆int=1e4 cm⁻¹ | **BŁĄD ARYTMETYCZNY**: 2·0.01·100/1e4 = **2e-4**, nie <1e-5 (20×) |
| Pcoll liniowe w P i τ (Eq. 3) | **PRAWDA** (uwaga: liniowa formuła daje >1 przy dużych P — saturacja) |

## Bardziej optymalny proces (zweryfikowany numerycznie)
1. **Symulacja**: zamknięta forma limitu zdephazowanego Pm = Σ_n (Uρ0U†)_nn (UP_mU†)_nn, U = e^{−iθ/2·Cn} — jedno expm O(dim³), 0.06 ms vs 20 ms dla 300-punktowej propagacji (×340), dokładna w impulsywnym+zdephazowanym; Pm(I=0)=0 z dowodu, bez liczenia.
2. **Fizyka — pole impulsu**: π NIE jest optymalne. θ* ≈ 0.3–0.74π (zależne od układu) daje Pm do 0.51 (vs 0.44–0.47 przy π); selektywność zachowana dokładnie dla każdego θ (Pm(I=0)=0). Dla (1,2,I≥5/2) z θ≈1.08 rad: Pm ≈ 0.60–0.61.
3. **Wybór układu**: małe J (Jg=1, Jm=2) i duże I → Pm ~ 0.54–0.61 (vs 0.44 dla ²³⁵U Jg=4,Jm=5).
4. **Czas ciemny τ***: tylko do ~95% plateau (~2–3/rozrzut_HF), nie 8 ns. Ponieważ Pcoll ∝ τ, skrócenie τ* podnosi pułap ciśnienia P_max ∝ 1/τ* ∝ A_HF — wybierać cząsteczki o dużym rozrzucie nadsubtelnym. Przy rozrzucie 1 GHz: τ*≈2.6 ns, xp>90% dla P ≲ 0.02 torra (σ=kinetyczny); przy 30 GHz: τ*≈0.26 ns, P ≲ 0.19 torra.
5. **Wniosek praktyczny**: >90% w jednym przejściu jest realne tylko przy ~0.02–0.2 torra (dla σd ~ kinetycznego) — „kilka torów” z paperu wymagałoby σd ~ 10–100× poniżej kinetycznego albo kaskady; optymalizacja (θ*, τ*, wybór J, I, duże A_HF) podnosi Pm z 0.44 do ~0.6 i obniża wymagane τ ~30×.

## Crony (aktywne w tej sesji)
- co 30 min: `extend_scan.py` — rozszerza grid (Jg≤10, I≤8.5) i loguje do `progress.log` / `results_ext.json`
- co godzinę: `cron_verify.sh` — re-weryfikacja + md5 `results.json` (odtwarzalność)
