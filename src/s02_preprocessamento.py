"""02 — Escala e transformação: Z-score na escala original vs log(1+x) + Z-score.

Critérios: (i) quanto da SQT fica concentrado em poucos alimentos extremos; (ii) se o método de
Ward produz grupos unitários (outliers isolados) em vez de perfis; (iii) silhueta.
Saídas: tab_escala_comparacao, tab_outliers, fig_escala_boxplot, fig_escala_outliers; X_final.npy.
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score

import config as cfg
import utils as ut

cfg.estilo()
df = ut.le_dados()
nomes = df["Alimento"].to_list()
ESCALAS = {"Z-score (escala original)": False, "log(1+x) + Z-score": True}
K_REF = (4, 6, 8, 10)

linhas, outl = [], []
for rotulo, log in ESCALAS.items():
    x = ut.matriz(df, cfg.COLS_CLUSTER, log=log)
    d2 = (x ** 2).sum(1)                       # distância² ao centroide geral = contribuição à SQT
    ordem = np.argsort(-d2)
    share_top = d2[ordem[: int(np.ceil(0.01 * len(d2)))]].sum() / d2.sum() * 100
    Z = linkage(x, method="ward")
    for k in K_REF:
        rot = fcluster(Z, k, criterion="maxclust")
        tam = np.bincount(rot)[1:]
        linhas.append({
            "Escala": rotulo, "K": k,
            "% SQT nos 1% mais extremos": share_top,
            "Máx. |z|": float(np.abs(x).max()),
            "Menor grupo (n)": int(tam.min()),
            "Grupos com n ≤ 5": int((tam <= 5).sum()),
            "Maior grupo (%)": float(tam.max() / len(rot) * 100),
            "Silhueta": float(silhouette_score(x, rot)),
        })
    for pos, i in enumerate(ordem[:8], 1):
        var = cfg.COLS_CLUSTER[int(np.argmax(np.abs(x[i])))]
        outl.append({"Escala": rotulo, "Posição": pos, "Alimento": nomes[i],
                     "Dist. ao centro": float(np.sqrt(d2[i])), "% da SQT": float(d2[i] / d2.sum() * 100),
                     "Variável dominante": cfg.CURTO[var], "z": float(x[i, cfg.COLS_CLUSTER.index(var)])})

tab = pl.DataFrame(linhas)
ut.salva_tabela(tab, "tab_escala_comparacao", dec=2)
tab_out = pl.DataFrame(outl)
ut.salva_tabela(tab_out, "tab_outliers", dec=2)

# ---------------------------------------------------------------- figura: boxplots lado a lado
fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=False)
for ax, (rotulo, log) in zip(axs, ESCALAS.items()):
    x = ut.matriz(df, cfg.COLS_CLUSTER, log=log)
    bp = ax.boxplot(x, orientation="vertical", patch_artist=True, widths=0.6, whis=1.5,
                    flierprops=dict(marker="o", markersize=3, markerfacecolor=cfg.LARANJA,
                                    markeredgecolor="none", alpha=0.6),
                    medianprops=dict(color="#191919", linewidth=1.4))
    for b in bp["boxes"]:
        b.set(facecolor=cfg.AZUL if log else cfg.CINZA_CLARO, edgecolor=cfg.CINZA, alpha=0.85)
    ax.set_xticks(range(1, len(cfg.COLS_CLUSTER) + 1), [cfg.CURTO[c] for c in cfg.COLS_CLUSTER], rotation=45)
    ax.axhline(0, color=cfg.CINZA, linewidth=0.8)
    ax.set_title(rotulo)
    ax.set_ylabel("Valor padronizado (z)")
fig.suptitle("Variáveis padronizadas: a transformação log(1 + x) encolhe as caudas que dominariam a distância euclidiana", y=1.02)
fig.tight_layout()
ut.salva_fig(fig, "fig_escala_boxplot")

# ---------------------------------------------------------------- figura: concentração da SQT
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for (rotulo, log), cor in zip(ESCALAS.items(), (cfg.CINZA, cfg.AZUL)):
    x = ut.matriz(df, cfg.COLS_CLUSTER, log=log)
    d2 = np.sort((x ** 2).sum(1))[::-1]
    ax.plot(np.arange(1, len(d2) + 1) / len(d2) * 100, np.cumsum(d2) / d2.sum() * 100, color=cor, label=rotulo)
ax.plot([0, 100], [0, 100], color=cfg.CINZA_CLARO, linestyle="--", linewidth=1, label="Contribuição igual")
ax.set_xlabel("% de alimentos (do mais extremo para o menos extremo)")
ax.set_ylabel("% acumulado da SQT")
ax.set_title("Concentração da dispersão total (SQT) nos alimentos extremos")
ax.set_xlim(0, 100); ax.set_ylim(0, 101)
ax.legend(loc="lower right")
ut.salva_fig(fig, "fig_escala_outliers")

np.save(cfg.DIR_INT / "X_final.npy", ut.matriz(df, cfg.COLS_CLUSTER, log=True))
pl.Config.set_tbl_cols(12); pl.Config.set_tbl_width_chars(200)
print(tab)
print(tab_out)
