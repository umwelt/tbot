# Math concepts (first-year friendly)

This page connects **formulas you can write by hand** to the code in `tradebot/`.  
Notation is discrete (daily bars), which matches the app.

None of this is a promise of profit — only a map from math → code.

---

## 1. Returns

Daily simple return:

\[
r_t = \frac{P_t - P_{t-1}}{P_{t-1}} = \frac{P_t}{P_{t-1}} - 1
\]

Cumulative growth of $1:

\[
V_T = \prod_{t=1}^{T} (1 + r_t)
\]

**Code:** backtest uses `Close.pct_change()` then compounds strategy returns.

---

## 2. Simple Moving Average (SMA)

Average of the last \(n\) closes:

\[
\mathrm{SMA}_n(t) = \frac{1}{n}\sum_{i=0}^{n-1} P_{t-i}
\]

**Fast vs slow:** if \(\mathrm{SMA}_{20} > \mathrm{SMA}_{50}\), recent prices sit above the longer average → code labels **uptrend**.

**Code:** `tradebot/signals/technicals.py` → `sma`, `enrich`.

---

## 3. RSI (Relative Strength Index)

Idea: compare average **up** moves to average **down** moves over \(n\) days (default 14).

Roughly:

\[
RS = \frac{\text{avg gain}}{\text{avg loss}}, \quad
RSI = 100 - \frac{100}{1 + RS}
\]

- Near **100**: many recent ups  
- Near **0**: many recent downs  
- Classic bands: **30** oversold, **70** overbought  

(Our implementation uses an exponential smoother for gains/losses — same family of idea.)

**Code:** `technicals.rsi`.

---

## 4. MACD

Difference of two exponential moving averages of price, plus a signal line (EMA of that difference):

\[
\mathrm{MACD} = \mathrm{EMA}_{12}(P) - \mathrm{EMA}_{26}(P)
\]

\[
\mathrm{Signal} = \mathrm{EMA}_{9}(\mathrm{MACD})
\]

**Code:** `technicals.macd`. Momentum is “bullish” when MACD > signal.

---

## 5. ATR-style range (simplified)

We use a simple average true range proxy:

\[
\mathrm{ATR}_{14}(t) \approx \frac{1}{14}\sum_{i=0}^{13} (H_{t-i} - L_{t-i})
\]

(True ATR usually uses max of several gap-aware ranges; this version is intentionally simple.)

**Mechanical levels in the app:**

\[
\text{stop} = P - 2\cdot ATR, \quad
\text{target} = P + 3\cdot ATR
\]

**Code:** `technicals.current_read`.

---

## 6. Stance score (toy decision rule)

Not “the market truth” — a small scoring rule:

| Condition | Points |
|---|---|
| Fast SMA > slow SMA | +1 else −1 |
| MACD > signal | +1 else −1 |
| RSI oversold / overbought | +1 / −1 / 0 |

- score ≥ 2 → **LONG bias**  
- score ≤ −2 → **SHORT/avoid bias**  
- else **NEUTRAL / wait**  

**Code:** `technicals.current_read`.

---

## 7. Backtest rule

Position \(pos_t \in \{0,1\}\) (long or flat):

\[
pos_t =
\begin{cases}
1 & \text{if } SMA_{fast} > SMA_{slow} \text{ and } RSI < 70 \\
0 & \text{otherwise}
\end{cases}
\]

We **shift by one bar** so we don’t trade on the same bar’s information (no look-ahead).

Costs when position changes:

\[
\text{cost}_t = (f + s)\,|pos_t - pos_{t-1}|
\]

Strategy return:

\[
r^{strat}_t = pos_{t}\, r_t - \text{cost}_t
\]

**Code:** `tradebot/backtest/engine.py`.

---

## 8. Performance numbers

**Total return**

\[
R = \frac{V_T}{V_0} - 1
\]

**CAGR** (approximate annualized growth), \(y\) = years:

\[
\mathrm{CAGR} = (1+R)^{1/y} - 1
\]

**Max drawdown** — worst peak-to-trough:

\[
\mathrm{DD}_t = \frac{V_t}{\max_{u \le t} V_u} - 1, \quad
\mathrm{MaxDD} = \min_t \mathrm{DD}_t
\]

**Sharpe** (daily, then annualized with \(\sqrt{252}\)):

\[
\mathrm{Sharpe} \approx \frac{\overline{r^{strat}}\cdot 252}{\sigma(r^{strat})\cdot \sqrt{252}}
\]

(Assumes risk-free rate ≈ 0 for simplicity.)

**Code:** `BacktestResult` fields in `engine.py`.

---

## 9. Simple DCF (toy intrinsic value)

Let \(F_0\) = current free cash flow, \(g\) = growth for \(N\) years, \(r\) = discount rate, \(g_\infty\) = terminal growth (\(g_\infty < r\)).

\[
F_t = F_0 (1+g)^t \quad (t=1..N)
\]

\[
PV = \sum_{t=1}^{N} \frac{F_t}{(1+r)^t}
+ \frac{1}{(1+r)^N}\cdot \frac{F_N (1+g_\infty)}{r - g_\infty}
\]

\[
\text{Equity} \approx PV + \text{cash} - \text{debt}, \quad
\text{Fair share} = \frac{\text{Equity}}{\text{shares}}
\]

**Upside:** \(\frac{\text{Fair}}{P} - 1\).

This is **assumption-driven**. Change \(r\) or \(g\) and fair value moves a lot — that’s a feature for learning sensitivity.

**Code:** `tradebot/valuation/ratios.py` → `simple_dcf`.

---

## 10. Position sizing (risk as a budget)

You choose to risk a fraction \(\rho\) of equity \(E\) if the stop is hit.  
Per-share risk \(\delta = |entry - stop|\).

\[
q_{risk} = \frac{\rho E}{\delta}, \quad
q_{cap} = \frac{c E}{entry}, \quad
q = \left\lfloor \min(q_{risk}, q_{cap}) \right\rfloor
\]

where \(c\) is `max_position_pct`.

**Code:** `tradebot/risk/limits.py` → `position_size`.

---

## Exercises (optional)

1. By hand, compute 5-day SMA of closes: 10, 11, 12, 11, 13.  
2. If equity is €100 000, risk 1%, entry 50, stop 45, max position 10% — what is \(q\)?  
3. In a DCF, what happens to fair value if you raise \(r\)? If you raise \(g\)?  
4. Why does shifting the signal by one day matter?  

When stuck, open the linked source files — the code is short on purpose.
