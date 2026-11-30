"""04 — Escolha do número de grupos K (Seção 9.5 e 9.9.5).

Critérios para K = 2..15: R² = SQE/SQT (cotovelo), silhueta média, Calinski-Harabasz, saltos nas alturas
de Ward, BIC da mistura gaussiana (Seção 9.4) e estabilidade por subamostragem (ARI, Seção 9.9.5).
Saídas: tab_criterios_k, tab_bic, fig_criterios_k, fig_estabilidade, fig_bic.
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score, calinski_harabasz_score, adjusted_rand_score
from sklearn.mixture import GaussianMixture

import config as cfg
import utils as ut

cfg.estilo()
x = np.load(cfg.DIR_INT / "X_final.npy")
n = len(x)
Zw = np.load(cfg.DIR_INT / "Z_ward.npy")
alturas = Zw[:, 2][::-1]          # alturas[0] = fusão que leva de 2 para 1 grupo
ks = np.arange(cfg.K_MIN, cfg.K_MAX + 1)


ward_kmeans = ut.ward_kmeans


linhas = []
for k in ks:
    rw = fcluster(Zw, k, criterion="maxclust")
    rk = ward_kmeans(x, k, Zw)
    sq_w, sq_k = ut.somas_quadrados(x, rw), ut.somas_quadrados(x, rk)
    linhas.append({
        "K": int(k),
        "R² Ward (%)": sq_w["R2"] * 100, "R² k-médias (%)": sq_k["R2"] * 100,
        "Silhueta Ward": float(silhouette_score(x, rw)), "Silhueta k-médias": float(silhouette_score(x, rk)),
        "CH Ward": float(calinski_harabasz_score(x, rw)), "CH k-médias": float(calinski_harabasz_score(x, rk)),
        "Salto de altura (Ward)": float(alturas[k - 2] - alturas[k - 1]),
        "Menor grupo k-médias": int(np.bincount(rk).min()),
    })
tab = pl.DataFrame(linhas).with_columns(
    (pl.col("R² k-médias (%)") - pl.col("R² k-médias (%)").shift(1)).alias("Ganho de R² (p.p.)"))

# ---------------------------------------------------------------- estabilidade por subamostragem (80%)
rng = np.random.default_rng(cfg.SEED)
ks_estab = np.arange(2, 13)
ref = {k: ward_kmeans(x, k, Zw) for k in ks_estab}
ari = {k: [] for k in ks_estab}
for b in range(cfg.N_BOOT):
    idx = np.sort(rng.choice(n, size=int(cfg.FRAC_BOOT * n), replace=False))
    Zb = linkage(x[idx], method="ward")
    for k in ks_estab:
        ari[k].append(adjusted_rand_score(ref[k][idx], ward_kmeans(x[idx], k, Zb)))
estab = pl.DataFrame({"K": ks_estab.tolist(),
                      "ARI médio": [float(np.mean(ari[k])) for k in ks_estab],
                      "ARI P5": [float(np.percentile(ari[k], 5)) for k in ks_estab],
                      "ARI P95": [float(np.percentile(ari[k], 95)) for k in ks_estab]})
tab = tab.join(estab, on="K", how="left", validate="1:1")
ut.salva_tabela(tab, "tab_criterios_k", dec=3)

# ---------------------------------------------------------------- BIC da mistura gaussiana (Seção 9.4)
bic_lin = []
for cov in ("spherical", "diag", "tied", "full"):
    for k in range(1, 16):
        g = GaussianMixture(k, covariance_type=cov, n_init=5, random_state=cfg.SEED, reg_covar=1e-4).fit(x)
        bic_lin.append({"Covariância": cov, "K": k, "BIC": float(g.bic(x))})
tab_bic = pl.DataFrame(bic_lin)
ut.salva_tabela(tab_bic.pivot(on="Covariância", index="K", values="BIC"), "tab_bic", dec=0)

# ---------------------------------------------------------------- figura 2x2: critérios
t = tab.to_dict(as_series=False)
fig, axs = plt.subplots(2, 2, figsize=(12, 7.6))
def destaque(ax):
    ax.axvline(cfg.K_FINAL, color=cfg.CINZA, linestyle=":", linewidth=1.2)
    ax.set_xticks(ks)
    ax.set_xlabel("Número de grupos (K)")

ax = axs[0, 0]
ax.plot(ks, t["R² Ward (%)"], "o-", color=cfg.CATEGORICA[0], label="Ward")
ax.plot(ks, t["R² k-médias (%)"], "s-", color=cfg.CATEGORICA[1], label="Ward → k-médias")
ax.set_ylabel("R² = SQE / SQT (%)"); ax.set_title("(a) Dispersão explicada — cotovelo"); ax.legend(); destaque(ax)
ax = axs[0, 1]
ax.plot(ks, t["Silhueta Ward"], "o-", color=cfg.CATEGORICA[0], label="Ward")
ax.plot(ks, t["Silhueta k-médias"], "s-", color=cfg.CATEGORICA[1], label="Ward → k-médias")
ax.axhspan(0.25, 0.50, color=cfg.CINZA_CLARO, alpha=0.35, linewidth=0)
ax.text(ks[0], 0.49, "faixa 0,25–0,50: estrutura fraca (Kaufman e Rousseeuw)", ha="left", va="top", fontsize=8.5, color=cfg.CINZA)
ax.set_ylabel("Silhueta média"); ax.set_title("(b) Silhueta média"); ax.legend(loc="lower left"); ax.set_ylim(0.15, 0.5); destaque(ax)
ax = axs[1, 0]
ax.plot(ks, t["CH Ward"], "o-", color=cfg.CATEGORICA[0], label="Ward")
ax.plot(ks, t["CH k-médias"], "s-", color=cfg.CATEGORICA[1], label="Ward → k-médias")
ax.set_ylabel("Calinski-Harabasz"); ax.set_title("(c) Índice de Calinski-Harabasz (pseudo-F)"); ax.legend(); destaque(ax)
ax = axs[1, 1]
ax.bar(ks, t["Salto de altura (Ward)"], color=cfg.AZUL, width=0.6)
ax.set_ylabel("Altura(K−1 grupos) − altura(K grupos)")
ax.set_title("(d) Saltos no dendrograma de Ward"); destaque(ax)
fig.tight_layout()
ut.salva_fig(fig, "fig_criterios_k")

# ---------------------------------------------------------------- figura: estabilidade
fig, ax = plt.subplots(figsize=(7.5, 4))
e = estab.to_dict(as_series=False)
ax.fill_between(e["K"], e["ARI P5"], e["ARI P95"], color=cfg.AZUL, alpha=0.18, linewidth=0, label="Faixa P5–P95")
ax.plot(e["K"], e["ARI médio"], "o-", color=cfg.AZUL, label="ARI médio")
ax.axvline(cfg.K_FINAL, color=cfg.CINZA, linestyle=":", linewidth=1.2)
ax.set_ylim(0, 1.02); ax.set_xticks(e["K"])
ax.set_xlabel("Número de grupos (K)"); ax.set_ylabel("ARI subamostra vs amostra completa")
ax.set_title(f"Estabilidade por subamostragem ({cfg.N_BOOT} réplicas com 80% dos alimentos)")
ax.legend(loc="lower left")
ut.salva_fig(fig, "fig_estabilidade")

# ---------------------------------------------------------------- figura: BIC
fig, ax = plt.subplots(figsize=(7.5, 4))
nomes_cov = {"spherical": "Esférica", "diag": "Diagonal", "tied": "Comum", "full": "Livre"}
for i, cov in enumerate(nomes_cov):
    s = tab_bic.filter(pl.col("Covariância") == cov)
    ax.plot(s["K"], s["BIC"], "o-", color=cfg.CATEGORICA[i], label=nomes_cov[cov], markersize=4)
ax.set_xlabel("Número de componentes (K)"); ax.set_ylabel("BIC (menor é melhor)")
ax.set_xticks(range(1, 16))
ax.set_title("Mistura gaussiana: BIC por estrutura de covariância")
ax.legend(ncol=2)
ut.salva_fig(fig, "fig_bic")

pl.Config.set_tbl_cols(16); pl.Config.set_tbl_width_chars(260); pl.Config.set_tbl_rows(20)
print(tab)
for cov in nomes_cov:
    s = tab_bic.filter(pl.col("Covariância") == cov).sort("BIC")
    print(cov, s.row(0))
