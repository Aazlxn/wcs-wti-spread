import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

wti = yf.download('CL=F', start='2010-01-01', end='2024-06-30')["Close"]

# since WCS prices aren't freely available on YF, I'll build a real approx for it
wti_price_WCS = 15 + np.random.normal(0, 3, len(wti))
wcs = wti.squeeze() - wti_price_WCS

# X
differential = wti.squeeze() - wcs.squeeze()
# μ
mean = differential.mean()
# σ
std = differential.std()

# to calculate the Z-scores: Z=(X-μ)/σ
z = (differential - mean) / std

plt.figure(figsize=(12, 4))
plt.plot(differential)
plt.axhline(mean, linestyle="--")
plt.title("WCS-WTI Differential Over Time")
plt.ylabel("Differential ($/barrel)")
plt.savefig("differential.png")
plt.close()

plt.figure(figsize=(8, 4))
plt.hist(differential, bins=50, density=True, alpha=0.6)
x = np.linspace(differential.min(), differential.max(), 100)
plt.plot(x, stats.norm.pdf(x, mean, std))
plt.title("Differential Distribution vs Normal Curve")
plt.xlabel("Differential ($/barrel)")
plt.savefig("distribution.png")
plt.close()

blowouts = (z > 2)
monthly_blowouts = blowouts.resample("ME").sum()
# λ
lam = monthly_blowouts.mean()
print(f"λ: {lam:.2f}")
k = np.arange(0, 15)

plt.figure(figsize=(8, 4))
plt.bar(monthly_blowouts.value_counts().sort_index().index,
        monthly_blowouts.value_counts().sort_index().values / len(monthly_blowouts),
        alpha=0.6, label="Actual")
plt.plot(k, stats.poisson.pmf(k, lam), marker="o", label=f"Poisson (λ={lam:.2f})")
plt.title("Blowout Events per Month — Actual vs Poisson")
plt.xlabel("Number of blowout days in a month")
plt.ylabel("Probability")
plt.legend()
plt.savefig("blowouts.png")
plt.close()

# backtesting the strategy
position = False
entry_price = 0
pnl = []

for i in range(len(differential)):
    if not position and z.iloc[i] > 2:
        position = True
        entry_price = differential.iloc[i]
    elif position and z.iloc[i] < 1:
        pnl.append(entry_price - differential.iloc[i])
        position = False

pnl = pd.Series(pnl)
cumulative_pnl = pnl.cumsum()

plt.figure(figsize=(12, 4))
plt.plot(cumulative_pnl)
plt.title("Cumulative PnL from Mean Reversion Strategy")
plt.ylabel("Cumulative Profit ($/barrel)")
plt.xlabel("Trade Number")
plt.savefig("pnl.png")
plt.close()

print("All charts saved!")