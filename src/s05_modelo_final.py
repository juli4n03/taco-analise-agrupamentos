"""05 — Modelo final (Ward → k-médias, K = K_FINAL) e descrição dos grupos (Seção 9.5).

Saídas: rotulos_final.parquet, tab_modelo_final, tab_perfil_{media,mediana,dp}, tab_representantes,
fig_perfil_heatmap, fig_silhueta, fig_acp, fig_boxplots_grupos.
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.cluster.hierarchy import fcluster
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_samples, adjusted_rand_score
from sklearn.decomposition import PCA

import config as cfg
import utils as ut

cfg.estilo()
df = ut.le_dados()
x = np.load(cfg.DIR_INT / "X_final.npy")
Zw = np.load(cfg.DIR_INT / "Z_ward.npy")
K = cfg.K_FINAL

# ---------------------------------------------------------------- ajuste
rot_w = ut.renumera_por_tamanho(fcluster(Zw, K, criterion="maxclust"))
rot = ut.renumera_por_tamanho(ut.ward_kmeans(x, K, Zw))
km_pp = KMeans(K, init="k-means++", n_init=100, random_state=cfg.SEED).fit(x)
sq_w, sq_f = ut.somas_quadrados(x, rot_w), ut.somas_quadrados(x, rot)
sil = silhouette_samples(x, rot)
cent = ut.centroides(x, rot)
dist_c = np.linalg.norm(x - cent[rot - 1], axis=1)

# alinhamento Ward ↔ final para contar trocas (tabela de contingência, maior diagonal)
from scipy.optimize import linear_sum_assignment
ct = np.zeros((K, K), int)
np.add.at(ct, (rot_w - 1, rot - 1), 1)
lin, col = linear_sum_assignment(-ct)
n_trocas = int(len(rot) - ct[lin, col].sum())

modelo = pl.DataFrame({
    "Medida": ["K", "SQT", "SQI Ward", "SQI Ward → k-médias", "SQI k-médias++ (100 partidas)",
               "R² Ward (%)", "R² final (%)", "Alimentos que trocaram de grupo", "ARI Ward vs final",
               "ARI final vs k-médias++", "Silhueta média", "Alimentos com silhueta < 0"],
    "Valor": [float(K), sq_f["SQT"], sq_w["SQI"], sq_f["SQI"], float(km_pp.inertia_), sq_w["R2"] * 100, sq_f["R2"] * 100,
              float(n_trocas), adjusted_rand_score(rot_w, rot),
              adjusted_rand_score(rot, km_pp.labels_), float(sil.mean()), float((sil < 0).sum())],
})
ut.salva_tabela(modelo, "tab_modelo_final", dec=3)

nomes = cfg.NOMES_GRUPOS if len(cfg.NOMES_GRUPOS) == K else {k: f"Grupo {k}" for k in range(1, K + 1)}
df_rot = df.with_columns(
    pl.Series("cluster", rot), pl.Series("cluster_ward", rot_w),
    pl.Series("silhueta", sil), pl.Series("dist_centroide", dist_c),
).with_columns(pl.col("cluster").replace_strict(nomes, return_dtype=pl.String).alias("nome_cluster"))
df_rot.write_parquet(cfg.DIR_INT / "rotulos_final.parquet")
df_rot.select("ID", "Alimento", "Grupo", "cluster", "nome_cluster", "silhueta", "dist_centroide").write_csv(
    cfg.DIR_TAB / "tab_rotulos_final.csv")

# ---------------------------------------------------------------- perfis na escala original
cols_desc = cfg.COLS_CLUSTER + cfg.COLS_SUPLEMENTARES
def perfil(fn, nome_fn):
    linhas = []
    for k in range(1, K + 1):
        sub = df_rot.filter(pl.col("cluster") == k)
        linhas.append({"Grupo": f"{k}. {nomes[k]}", "n": sub.height, **{cfg.CURTO[c]: fn(sub[c]) for c in cols_desc}})
    linhas.append({"Grupo": "Geral", "n": df_rot.height, **{cfg.CURTO[c]: fn(df_rot[c]) for c in cols_desc}})
    t = pl.DataFrame(linhas)
    ut.salva_tabela(t, f"tab_perfil_{nome_fn}", dec=1)
    return t

t_media = perfil(lambda s: float(s.mean()), "media")
t_mediana = perfil(lambda s: float(s.median()), "mediana")
t_dp = perfil(lambda s: float(s.std()), "dp")

# ---------------------------------------------------------------- representantes (mais próximos do centroide)
rep = (df_rot.sort("dist_centroide").group_by("cluster", maintain_order=True).head(5)
       .sort("cluster", "dist_centroide")
       .select(pl.col("cluster").alias("Grupo"), "Alimento", pl.col("grupo_curto").alias("Grupo TACO"),
               pl.col("dist_centroide").alias("Dist. ao centroide"), pl.col("silhueta").alias("Silhueta")))
ut.salva_tabela(rep, "tab_representantes", dec=2)

# ---------------------------------------------------------------- heatmap do perfil padronizado
# médias por grupo das variáveis em log(1+x) padronizado (as 12 ativas + 3 suplementares)
x_all = ut.matriz(df, cols_desc, log=True)
M = np.vstack([x_all[rot == k].mean(0) for k in range(1, K + 1)])
fig, ax = plt.subplots(figsize=(12, 0.62 * K + 1.6))
lim = np.ceil(np.abs(M).max() * 10) / 10
im = ax.imshow(M, cmap=cfg.CMAP_DIV, vmin=-lim, vmax=lim, aspect="auto")
ax.set_xticks(range(len(cols_desc)), [cfg.CURTO[c] for c in cols_desc])
ax.set_yticks(range(K), [f"{k}. {nomes[k]} (n={int((rot == k).sum())})" for k in range(1, K + 1)])
for i in range(K):
    for j in range(len(cols_desc)):
        ax.text(j, i, f"{M[i, j]:+.1f}".replace(".", ","), ha="center", va="center", fontsize=8.5,
                color="white" if abs(M[i, j]) > 0.6 * lim else "#191919")
ax.axvline(len(cfg.COLS_CLUSTER) - 0.5, color="#191919", linewidth=1.5)
ax.text(len(cfg.COLS_CLUSTER) + 1, K - 0.5 + 0.12, "suplementares", ha="center", va="top", fontsize=9, color=cfg.CINZA)
ax.text(len(cfg.COLS_CLUSTER) / 2 - 0.5, K - 0.5 + 0.12, "ativas no agrupamento", ha="center", va="top", fontsize=9, color=cfg.CINZA)
ax.grid(False)
for s in ax.spines.values():
    s.set_visible(False)
fig.colorbar(im, ax=ax, label="Média padronizada (z de log(1+x))", shrink=0.9, pad=0.01)
ax.set_title("Perfil padronizado dos grupos: azul = abaixo da média geral, laranja = acima", pad=10)
ax.set_xticks(range(len(cols_desc)), [cfg.CURTO[c] for c in cols_desc])
ax.tick_params(axis="x", top=True, labeltop=True, bottom=False, labelbottom=False)
ut.salva_fig(fig, "fig_perfil_heatmap")

# ---------------------------------------------------------------- gráfico de silhueta
fig, ax = plt.subplots(figsize=(7.5, 5.5))
y0 = 0
for k in range(1, K + 1):
    s = np.sort(sil[rot == k])
    ax.fill_betweenx(np.arange(y0, y0 + len(s)), 0, s, color=cfg.CATEGORICA[k - 1], linewidth=0)
    ax.text(-0.2, y0 + len(s) / 2, f"{k}", ha="right", va="center", fontsize=10.5, fontweight="bold")
    y0 += len(s) + 8
ax.axvline(sil.mean(), color="#191919", linestyle="--", linewidth=1)
ax.text(sil.mean() + 0.01, -10, f"média = {sil.mean():.2f}".replace(".", ","), fontsize=9.5, va="top")
ax.set_xlim(-0.25, max(0.65, sil.max() + 0.05)); ax.set_ylim(-30, y0)
ax.set_yticks([]); ax.set_xlabel("Silhueta s(i)"); ax.set_ylabel("Alimentos, ordenados dentro do grupo")
ax.set_title(f"Silhueta por alimento — K = {K}")
ax.grid(axis="y", visible=False)
ut.salva_fig(fig, "fig_silhueta")

# ---------------------------------------------------------------- projeção nos dois primeiros CPs
pca = PCA(2).fit(x)
sc = pca.transform(x)
ev = pca.explained_variance_ratio_ * 100
fig, ax = plt.subplots(figsize=(9.5, 7))
for k in range(1, K + 1):
    m = rot == k
    ax.scatter(sc[m, 0], sc[m, 1], s=16, color=cfg.CATEGORICA[k - 1], alpha=0.75, edgecolor="white",
               linewidth=0.3, label=f"{k}. {nomes[k]}")
esc = np.abs(sc).max() * 0.85
for j, c in enumerate(cfg.COLS_CLUSTER):
    v = pca.components_[:, j] * esc
    ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#444444", lw=0.9))
    ax.text(v[0] * 1.08, v[1] * 1.08, cfg.CURTO[c], fontsize=8.5, color="#444444", ha="center", va="center")
for k in range(1, K + 1):
    c2 = pca.transform(cent[k - 1:k])[0]
    ax.scatter(*c2, s=140, marker="X", color=cfg.CATEGORICA[k - 1], edgecolor="#191919", linewidth=1, zorder=5)
ax.set_xlabel(f"CP1 ({ev[0]:.0f}% da variância)".replace(".", ","))
ax.set_ylabel(f"CP2 ({ev[1]:.0f}% da variância)".replace(".", ","))
ax.set_title("Grupos no plano dos dois primeiros componentes principais (X = centroide)")
ax.legend(loc="upper left", fontsize=8.5, markerscale=1.6)
ut.salva_fig(fig, "fig_acp")
pl.DataFrame({"CP": ["CP1", "CP2"], "% variância": ev.tolist()}).write_csv(cfg.DIR_TAB / "tab_acp_variancia.csv")

# ---------------------------------------------------------------- boxplots por grupo (escala original, log no eixo)
sel = ["Proteina", "Lipidios", "Carboidrato", "Fibra", "Colesterol", "Sodio", "Calcio", "Umidade"]
fig, axs = plt.subplots(2, 4, figsize=(13, 6.2))
for ax, c in zip(axs.ravel(), sel):
    dados = [df_rot.filter(pl.col("cluster") == k)[c].to_numpy() for k in range(1, K + 1)]
    bp = ax.boxplot(dados, patch_artist=True, widths=0.6, showfliers=True,
                    flierprops=dict(marker="o", markersize=2.5, markeredgecolor="none", markerfacecolor=cfg.CINZA),
                    medianprops=dict(color="#191919", linewidth=1.3))
    for k, b in enumerate(bp["boxes"]):
        b.set(facecolor=cfg.CATEGORICA[k], edgecolor=cfg.CINZA, alpha=0.85)
    if c != "Umidade":
        ax.set_yscale("symlog", linthresh=1)
    ax.set_title(cfg.ROTULO[c] + (" — suplementar" if c in cfg.COLS_SUPLEMENTARES else ""), fontsize=10.5)
    ax.set_xticks(range(1, K + 1), [str(k) for k in range(1, K + 1)])
fig.legend(handles=[Line2D([], [], marker="s", linestyle="", color=cfg.CATEGORICA[k - 1], markersize=9,
                           label=f"{k}. {nomes[k]}") for k in range(1, K + 1)],
           loc="lower center", ncol=min(K, 5), bbox_to_anchor=(0.5, -0.04))
fig.suptitle("Distribuição dos nutrientes por grupo (por 100 g; eixo em escala symlog, exceto umidade)", y=1.0)
fig.tight_layout(rect=(0, 0.05, 1, 1))
ut.salva_fig(fig, "fig_boxplots_grupos")

pl.Config.set_tbl_cols(20); pl.Config.set_tbl_width_chars(260); pl.Config.set_tbl_rows(40); pl.Config.set_fmt_str_lengths(55)
print(modelo)
print(t_mediana)
print(rep)
print("Var. explicada CP:", ev)
