"""06 — Os grupos coincidem com a classificação da TACO (coluna Grupo)?

Concordância (Seção 9.5): ARI, NMI, pureza dos clusters e cobertura dos grupos TACO; teste de permutação
para o ARI; curva ARI/NMI × K; casos divergentes.
Saídas: tab_contingencia, tab_concordancia, tab_taco_por_grupo, tab_cluster_pureza, tab_ari_por_k,
tab_divergentes, fig_contingencia, fig_ari_por_k.
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import fcluster
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, homogeneity_completeness_v_measure

import config as cfg
import utils as ut

cfg.estilo()
d = pl.read_parquet(cfg.DIR_INT / "rotulos_final.parquet")
x = np.load(cfg.DIR_INT / "X_final.npy")
Zw = np.load(cfg.DIR_INT / "Z_ward.npy")
K = cfg.K_FINAL
nomes = cfg.NOMES_GRUPOS
rot = d["cluster"].to_numpy()
taco = d["grupo_curto"].to_numpy()

# ---------------------------------------------------------------- tabela de contingência
ordem_taco = (d.group_by("grupo_curto").agg(pl.len(), pl.col("cluster").mode().first().alias("moda"))
              .sort(["moda", "len", "grupo_curto"], descending=[False, True, False])["grupo_curto"].to_list())
ct = np.array([[int(((taco == g) & (rot == k)).sum()) for k in range(1, K + 1)] for g in ordem_taco])
tab_ct = pl.DataFrame({"Grupo TACO": ordem_taco, **{f"C{k}": ct[:, k - 1] for k in range(1, K + 1)},
                       "Total": ct.sum(1)})
tab_ct = pl.concat([tab_ct, pl.DataFrame({"Grupo TACO": ["Total"], **{f"C{k}": [int(ct[:, k - 1].sum())]
                                                                      for k in range(1, K + 1)},
                                          "Total": [int(ct.sum())]})])
ut.salva_tabela(tab_ct, "tab_contingencia", dec=0)


# ---------------------------------------------------------------- métricas
def pureza(a, b):
    """Fração de alimentos que pertencem à categoria b majoritária do seu grupo a."""
    return sum(np.unique(b[a == k], return_counts=True)[1].max() for k in np.unique(a)) / len(a)


ari = adjusted_rand_score(taco, rot)
nmi = normalized_mutual_info_score(taco, rot)
hom, comp, _ = homogeneity_completeness_v_measure(taco, rot)
rng = np.random.default_rng(cfg.SEED)
ari_null = np.array([adjusted_rand_score(rng.permutation(taco), rot) for _ in range(2000)])

# partição de referência com 15 grupos (mesmo número da TACO) e o refinamento K_ALT
rot15 = ut.ward_kmeans(x, 15, Zw)
rot_alt = ut.ward_kmeans(x, cfg.K_ALT, Zw)
conc = pl.DataFrame({
    "Partição": [f"Final (K={K})", f"Refinamento (K={cfg.K_ALT})", "K=15 (mesmo nº da TACO)"],
    "ARI": [ari, adjusted_rand_score(taco, rot_alt), adjusted_rand_score(taco, rot15)],
    "NMI": [nmi, normalized_mutual_info_score(taco, rot_alt), normalized_mutual_info_score(taco, rot15)],
    "Pureza dos clusters": [pureza(rot, taco), pureza(rot_alt, taco), pureza(rot15, taco)],
    "Cobertura dos grupos TACO": [pureza(taco, rot), pureza(taco, rot_alt), pureza(taco, rot15)],
})
ut.salva_tabela(conc, "tab_concordancia", dec=3)
perm = pl.DataFrame({"Medida": ["ARI observado", "ARI sob permutação: média", "ARI sob permutação: máx.",
                                "p-valor (2000 permutações)", "Homogeneidade", "Completude"],
                     "Valor": [ari, float(ari_null.mean()), float(ari_null.max()),
                               float((np.sum(ari_null >= ari) + 1) / (len(ari_null) + 1)), hom, comp]})
ut.salva_tabela(perm, "tab_permutacao", dec=3)

# ---------------------------------------------------------------- por grupo TACO e por cluster
lin = []
for g in ordem_taco:
    m = taco == g
    cont = np.bincount(rot[m], minlength=K + 1)[1:]
    kmax = int(np.argmax(cont)) + 1
    lin.append({"Grupo TACO": g, "n": int(m.sum()), "Cluster modal": f"{kmax}. {nomes[kmax]}",
                "% no cluster modal": float(cont.max() / m.sum() * 100),
                "Nº de clusters ocupados": int((cont > 0).sum())})
tab_taco = pl.DataFrame(lin)
ut.salva_tabela(tab_taco, "tab_taco_por_grupo", dec=1)

lin = []
for k in range(1, K + 1):
    m = rot == k
    g, c = np.unique(taco[m], return_counts=True)
    o = np.argsort(-c)
    lin.append({"Cluster": f"{k}. {nomes[k]}", "n": int(m.sum()),
                "Grupo TACO dominante": g[o[0]], "Pureza (%)": float(c[o[0]] / m.sum() * 100),
                "2º grupo TACO": g[o[1]] if len(o) > 1 else "--",
                "% 2º": float(c[o[1]] / m.sum() * 100) if len(o) > 1 else 0.0,
                "Nº de grupos TACO": int(len(g))})
tab_cl = pl.DataFrame(lin)
ut.salva_tabela(tab_cl, "tab_cluster_pureza", dec=1)

# ---------------------------------------------------------------- ARI/NMI × K
lin = []
for k in range(2, cfg.K_MAX + 1):
    r = ut.ward_kmeans(x, k, Zw)
    lin.append({"K": k, "ARI": adjusted_rand_score(taco, r), "NMI": normalized_mutual_info_score(taco, r),
                "Pureza": pureza(r, taco)})
tab_k = pl.DataFrame(lin)
ut.salva_tabela(tab_k, "tab_ari_por_k", dec=3)

# ---------------------------------------------------------------- casos divergentes (exemplos)
# alimentos fora do cluster modal do seu grupo TACO, mais bem encaixados (maior silhueta) no cluster novo
modal = {r["Grupo TACO"]: int(r["Cluster modal"].split(".")[0]) for r in tab_taco.iter_rows(named=True)}
div = (d.with_columns(pl.col("grupo_curto").replace_strict(modal, return_dtype=pl.Int64).alias("modal"))
       .filter(pl.col("cluster") != pl.col("modal"))
       .sort("silhueta", descending=True)
       .group_by("grupo_curto", "cluster", maintain_order=True).head(2)
       .sort("grupo_curto", "cluster")
       .select(pl.col("grupo_curto").alias("Grupo TACO"), "Alimento",
               (pl.col("cluster").cast(pl.String) + ". " + pl.col("nome_cluster")).alias("Cluster"),
               pl.col("silhueta").alias("Silhueta")))
n_div = int((d["cluster"].to_numpy() != np.array([modal[g] for g in taco])).sum())
ut.salva_tabela(div, "tab_divergentes", dec=2)

# ---------------------------------------------------------------- figura: contingência (% da linha)
pct = ct / ct.sum(1, keepdims=True) * 100
fig, ax = plt.subplots(figsize=(8.8, 7.4))
im = ax.imshow(pct, cmap=cfg.CMAP_SEQ, vmin=0, vmax=100, aspect="auto")
for i in range(len(ordem_taco)):
    for j in range(K):
        if ct[i, j]:
            ax.text(j, i, f"{ct[i, j]}", ha="center", va="center", fontsize=9.5,
                    color="white" if pct[i, j] > 55 else "#191919")
ax.set_xticks(range(K), [f"{k}. {nomes[k]}" for k in range(1, K + 1)], rotation=25, ha="right")
ax.set_yticks(range(len(ordem_taco)), [f"{g} ({int(ct[i].sum())})" for i, g in enumerate(ordem_taco)])
ax.grid(False)
for s in ax.spines.values():
    s.set_visible(False)
fig.colorbar(im, ax=ax, label="% do grupo TACO no cluster", shrink=0.8)
ax.set_title(f"Grupos TACO × clusters (contagens; cor = % da linha)\nARI = {ari:.2f} · NMI = {nmi:.2f}".replace(".", ","))
ut.salva_fig(fig, "fig_contingencia")

# ---------------------------------------------------------------- figura: ARI/NMI × K
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.plot(tab_k["K"], tab_k["ARI"], "o-", color=cfg.AZUL, label="ARI")
ax.plot(tab_k["K"], tab_k["NMI"], "s-", color=cfg.LARANJA, label="NMI")
ax.axvline(K, color=cfg.CINZA, linestyle=":", linewidth=1.2)
ax.axvline(15, color=cfg.CINZA_CLARO, linestyle="--", linewidth=1)
ax.text(14.9, 0.02, "15 grupos\nna TACO", ha="right", va="bottom", fontsize=8.5, color=cfg.CINZA)
ax.set_ylim(0, 1); ax.set_xticks(tab_k["K"])
ax.set_xlabel("Número de grupos (K)"); ax.set_ylabel("Concordância com a TACO")
ax.set_title("Concordância entre clusters e grupos TACO conforme K")
ax.legend(loc="upper left")
ut.salva_fig(fig, "fig_ari_por_k")

pl.Config.set_tbl_cols(20); pl.Config.set_tbl_width_chars(250); pl.Config.set_tbl_rows(60); pl.Config.set_fmt_str_lengths(60)
print(tab_ct); print(conc); print(perm); print(tab_taco); print(tab_cl); print(tab_k); print(div)
print("alimentos fora do cluster modal do seu grupo TACO:", n_div)
