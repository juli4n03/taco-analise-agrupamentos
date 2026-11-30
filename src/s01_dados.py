"""01 — Inspeção da base, redundâncias e seleção de variáveis.

Saídas: tab_descritivas, tab_grupos_taco, tab_redundancias, tab_vif, fig_correlacao, fig_distribuicoes.
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from scipy.stats import skew, spearmanr

import config as cfg
import utils as ut

cfg.estilo()
df = ut.le_dados()
X = df.select(cfg.COLS_NUM).to_numpy()

# ---------------------------------------------------------------- 1. descritivas
desc = pl.DataFrame({
    "Variável": [cfg.ROTULO[c] for c in cfg.COLS_NUM],
    "Média": X.mean(0), "Mediana": np.median(X, 0), "DP": X.std(0, ddof=1),
    "Mín.": X.min(0), "Máx.": X.max(0),
    "% zeros": (X == 0).mean(0) * 100,
    "Assim.": skew(X), "Assim. log(1+x)": skew(np.log1p(X)),
})
ut.salva_tabela(desc, "tab_descritivas", dec=1, legenda="Estatísticas descritivas das 15 variáveis (n = 573).")

grupos = (df.group_by("Grupo").agg(pl.len().alias("n")).sort(["n", "Grupo"], descending=[True, False])
          .with_columns((pl.col("n") / pl.col("n").sum() * 100).alias("%")))
ut.salva_tabela(grupos.rename({"Grupo": "Grupo TACO"}), "tab_grupos_taco", dec=1)

# ---------------------------------------------------------------- 2. redundâncias
soma = (df["Umidade"] + df["Proteina"] + df["Lipidios"] + df["Carboidrato"] + df["Cinzas"]).to_numpy()
atwater = (4 * df["Proteina"] + 9 * df["Lipidios"] + 4 * (df["Carboidrato"] - df["Fibra"])).to_numpy()
energia = df["Energia_kcal"].to_numpy()
r_atw = np.corrcoef(atwater, energia)[0, 1]
# regressão energia ~ P + L + C sem intercepto: coeficientes ≈ fatores de Atwater
A = df.select("Proteina", "Lipidios", "Carboidrato").to_numpy()
coef, *_ = np.linalg.lstsq(A, energia, rcond=None)
r2_lin = 1 - ((energia - A @ coef) ** 2).sum() / ((energia - energia.mean()) ** 2).sum()
r_cz_na = np.corrcoef(df["Cinzas"], df["Sodio"])[0, 1]
r_cz_na_log = np.corrcoef(np.log1p(df["Cinzas"]), np.log1p(df["Sodio"]))[0, 1]
carb_menor_fibra = int((df["Carboidrato"] < df["Fibra"]).sum())

redund = pl.DataFrame({
    "Diagnóstico": [
        "U+P+L+C+Cinzas: média (g)", "U+P+L+C+Cinzas: desvio-padrão (g)",
        "U+P+L+C+Cinzas: % entre 99 e 101 g",
        "r(Energia, 4P+9L+4(C-Fibra))", "R² Energia ~ P+L+C (sem intercepto)",
        "Coef. Proteína (kcal/g)", "Coef. Lipídios (kcal/g)", "Coef. Carboidrato (kcal/g)",
        "r(Cinzas, Sódio)", "r(log Cinzas, log Sódio)", "Alimentos com Fibra > Carboidrato",
    ],
    "Valor": [soma.mean(), soma.std(ddof=1), float(((soma >= 99) & (soma <= 101)).mean() * 100),
              r_atw, r2_lin, *coef, r_cz_na, r_cz_na_log, float(carb_menor_fibra)],
})
ut.salva_tabela(redund, "tab_redundancias", dec=3)

# VIF (diag de R^{-1}) para conjuntos candidatos, na escala original (onde o fechamento é linear)
# e em log(1+x) (escala usada no agrupamento)
conjuntos = {
    "15 variáveis": cfg.COLS_NUM,
    "sem Energia": [c for c in cfg.COLS_NUM if c != "Energia_kcal"],
    "sem Energia e Cinzas": [c for c in cfg.COLS_NUM if c not in ("Energia_kcal", "Cinzas")],
    "final (sem Energia, Cinzas, Umidade)": cfg.COLS_CLUSTER,
}
linhas = []
for escala, log in (("original", False), ("log(1+x)", True)):
    for nome, cols in conjuntos.items():
        v = ut.vif(ut.matriz(df, cols, log=log))
        v_dict = dict(zip(cols, v))
        linhas.append({"Escala": escala, "Conjunto": nome,
                       **{cfg.CURTO[c]: v_dict.get(c, float("nan")) for c in cfg.COLS_NUM},
                       "VIF máx.": float(v.max())})
tab_vif = pl.DataFrame(linhas)
ut.salva_tabela(tab_vif, "tab_vif", dec=1)

# ---------------------------------------------------------------- 3. figura: correlação de Spearman
rho = spearmanr(X).statistic
fig, ax = plt.subplots(figsize=(8.2, 7))
mask = np.triu(np.ones_like(rho, bool), k=1)
im = ax.imshow(np.ma.masked_where(mask, rho), cmap=cfg.CMAP_DIV, vmin=-1, vmax=1)
lab = [cfg.CURTO[c] for c in cfg.COLS_NUM]
ax.set_xticks(range(len(lab)), lab, rotation=60, ha="right")
ax.set_yticks(range(len(lab)), lab)
for i in range(len(lab)):
    for j in range(i + 1):
        ax.text(j, i, f"{rho[i, j]:.2f}".replace(".", ","), ha="center", va="center", fontsize=6.8,
                color="white" if abs(rho[i, j]) > 0.6 else "#191919")
ax.grid(False)
for s in ax.spines.values():
    s.set_visible(False)
fig.colorbar(im, ax=ax, shrink=0.75, label="Correlação de Spearman")
ax.set_title("Correlação de Spearman entre as 15 variáveis")
ut.salva_fig(fig, "fig_correlacao")

# ---------------------------------------------------------------- 4. figura: distribuições (escala original vs log)
sel = ["Lipidios", "Colesterol", "Fibra", "Sodio", "Ferro", "Calcio"]
fig, axs = plt.subplots(2, len(sel), figsize=(13, 4.8))
for j, c in enumerate(sel):
    v = df[c].to_numpy()
    axs[0, j].hist(v, bins=40, color=cfg.CINZA, edgecolor="white", linewidth=0.4)
    axs[1, j].hist(np.log1p(v), bins=40, color=cfg.AZUL, edgecolor="white", linewidth=0.4)
    axs[0, j].set_title(cfg.ROTULO[c], fontsize=10.5)
    axs[0, j].text(0.97, 0.92, f"assim. {skew(v):.1f}".replace(".", ","), transform=axs[0, j].transAxes,
                   ha="right", fontsize=8.5, color=cfg.CINZA)
    axs[1, j].text(0.97, 0.92, f"assim. {skew(np.log1p(v)):.1f}".replace(".", ","),
                   transform=axs[1, j].transAxes, ha="right", fontsize=8.5, color=cfg.AZUL_ESCURO)
axs[0, 0].set_ylabel("Escala original\n(nº de alimentos)")
axs[1, 0].set_ylabel("log(1 + x)\n(nº de alimentos)")
fig.suptitle("Assimetria à direita e excesso de zeros: escala original (cinza) e após log(1 + x) (azul)", y=1.01)
fig.tight_layout()
ut.salva_fig(fig, "fig_distribuicoes")

print(desc)
print(redund)
print(tab_vif.select("Escala", "Conjunto", "VIF máx."))
