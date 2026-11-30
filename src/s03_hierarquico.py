"""03 — Agrupamento hierárquico aglomerativo (Seção 9.2): ligações, correlação cofenética e saltos.

A correlação cofenética NÃO está no Cap. 9; é um complemento clássico (Sokal & Rohlf, 1962) que mede
quão fielmente as alturas do dendrograma preservam as distâncias originais.
Saídas: tab_ligacoes, tab_alturas_ward, fig_dendrogramas_ligacoes, fig_dendrograma_ward; Z_<lig>.npy.
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, cophenet, fcluster, dendrogram
from scipy.spatial.distance import pdist
from sklearn.metrics import adjusted_rand_score, silhouette_score

import config as cfg
import utils as ut

cfg.estilo()
df = ut.le_dados()
x = np.load(cfg.DIR_INT / "X_final.npy")
d = pdist(x)  # distância euclidiana

ligs = {}
linhas = []
for m in cfg.LIGACOES:
    Z = linkage(x, method=m)
    ligs[m] = Z
    np.save(cfg.DIR_INT / f"Z_{m}.npy", Z)
    c, _ = cophenet(Z, d)
    rot = fcluster(Z, cfg.K_FINAL, criterion="maxclust")
    tam = np.sort(np.bincount(rot)[1:])[::-1]
    linhas.append({
        "Ligação": cfg.NOME_LIGACAO[m], "Corr. cofenética": float(c),
        f"R² (K={cfg.K_FINAL})": ut.somas_quadrados(x, rot)["R2"],
        f"Silhueta (K={cfg.K_FINAL})": float(silhouette_score(x, rot)),
        "Maior grupo (%)": float(tam[0] / len(rot) * 100),
        "Grupos com n ≤ 5": int((tam <= 5).sum()),
        "Tamanhos": " / ".join(map(str, tam)),
    })
tab = pl.DataFrame(linhas)

# concordância entre ligações (ARI, Seção 9.5)
part = {m: fcluster(ligs[m], cfg.K_FINAL, criterion="maxclust") for m in cfg.LIGACOES}
tab = tab.with_columns(pl.Series("ARI vs Ward", [adjusted_rand_score(part["ward"], part[m]) for m in cfg.LIGACOES]))
ut.salva_tabela(tab, "tab_ligacoes", dec=3)

# ---------------------------------------------------------------- alturas de fusão de Ward (saltos)
alt = ligs["ward"][:, 2][::-1]          # alt[j] = fusão que leva de j+2 para j+1 grupos
ks_alt = np.arange(2, 16)               # o corte em K grupos fica entre alt[K-1] e alt[K-2]
tab_alt = pl.DataFrame({
    "K": ks_alt,
    "Altura K→K−1": alt[ks_alt - 2],
    "Altura K+1→K": alt[ks_alt - 1],
    "Folga do corte": alt[ks_alt - 2] - alt[ks_alt - 1],
    "Δ SQI da fusão K→K−1 (h²/2)": alt[ks_alt - 2] ** 2 / 2,
})
ut.salva_tabela(tab_alt, "tab_alturas_ward", dec=2)

# ---------------------------------------------------------------- figura 2x2: as quatro ligações (truncadas)
fig, axs = plt.subplots(2, 2, figsize=(12, 7.5))
for ax, m in zip(axs.ravel(), cfg.LIGACOES):
    Z = ligs[m]
    dendrogram(Z, ax=ax, truncate_mode="lastp", p=30, color_threshold=0, above_threshold_color=cfg.COR_LIGACAO[m],
               no_labels=True)
    corte = (Z[-cfg.K_FINAL, 2] + Z[-cfg.K_FINAL + 1, 2]) / 2
    ax.axhline(corte, color=cfg.CINZA, linestyle="--", linewidth=1)
    r = tab.filter(pl.col("Ligação") == cfg.NOME_LIGACAO[m]).row(0, named=True)
    titulo = "Método de Ward" if m == "ward" else f"Ligação {cfg.NOME_LIGACAO[m].lower()}"
    ax.set_title(f"{titulo}  ·  cofenética = {r['Corr. cofenética']:.2f}  ·  "
                 f"maior grupo = {r['Maior grupo (%)']:.0f}%".replace(".", ","), fontsize=11)
    ax.set_ylabel("Altura da junção")
    ax.grid(axis="x", visible=False)
fig.suptitle(f"Dendrogramas (30 últimos ramos) com corte em K = {cfg.K_FINAL} (tracejado)", y=1.0)
fig.tight_layout()
ut.salva_fig(fig, "fig_dendrogramas_ligacoes")

# ---------------------------------------------------------------- figura: dendrograma de Ward completo
# Cada ramo abaixo do corte recebe a cor do grupo FINAL (após k-médias) mais frequente entre suas folhas,
# para que as cores coincidam com as das demais figuras.
from scipy.cluster.hierarchy import to_tree  # noqa: E402
Z = ligs["ward"]
corte = (Z[-cfg.K_FINAL, 2] + Z[-cfg.K_FINAL + 1, 2]) / 2
final = ut.renumera_por_tamanho(ut.ward_kmeans(x, cfg.K_FINAL, Z))
n = len(x)
folhas = {i: [i] for i in range(n)}
for j, (a_, b_, h, _) in enumerate(Z):
    folhas[n + j] = folhas[int(a_)] + folhas[int(b_)]
def cor_link(no: int) -> str:
    j = no - n
    if Z[j, 2] >= corte:
        return cfg.CINZA
    k = np.bincount(final[folhas[no]]).argmax()
    return cfg.CATEGORICA[k - 1]
fig, ax = plt.subplots(figsize=(13, 5))
dendrogram(Z, ax=ax, link_color_func=cor_link, no_labels=True)
ax.axhline(corte, color="#191919", linestyle="--", linewidth=1)
ax.text(ax.get_xlim()[1], corte, f"  corte K = {cfg.K_FINAL}", va="center", ha="left", fontsize=10)
ax.set_ylabel(r"Altura da junção ($\sqrt{2\Delta}$, scipy)")
ax.set_xlabel("573 alimentos (folhas); cor = grupo final majoritário no ramo")
ax.set_title("Dendrograma do método de Ward — log(1 + x) padronizado, 12 variáveis")
ax.grid(axis="x", visible=False)
from matplotlib.lines import Line2D  # noqa: E402
ax.legend(handles=[Line2D([], [], color=cfg.CATEGORICA[k - 1], lw=3, label=f"{k}. {cfg.NOMES_GRUPOS[k]}")
                   for k in range(1, cfg.K_FINAL + 1)], loc="upper right", fontsize=9)
ut.salva_fig(fig, "fig_dendrograma_ward")

pl.Config.set_tbl_cols(12); pl.Config.set_tbl_width_chars(220)
print(tab)
print(tab_alt)
