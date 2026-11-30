"""07 — Sensibilidade da partição final às decisões de pré-processamento e de método.

Cada alternativa muda UMA decisão; comparamos com a partição final pelo ARI (Seção 9.5) e também
reportamos o ARI contra a TACO, para mostrar que a conclusão da comparação não depende da decisão.
Saída: tab_sensibilidade.
"""
import numpy as np
import polars as pl
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.mixture import GaussianMixture
from scipy.cluster.hierarchy import linkage, fcluster

import config as cfg
import utils as ut

df = ut.le_dados()
d = pl.read_parquet(cfg.DIR_INT / "rotulos_final.parquet")
final = d["cluster"].to_numpy()
taco = d["grupo_curto"].to_numpy()
x = np.load(cfg.DIR_INT / "X_final.npy")
K = cfg.K_FINAL

macros = ["Proteina", "Lipidios", "Colesterol", "Carboidrato", "Fibra"]
minerais = ["Calcio", "Magnesio", "Fosforo", "Ferro", "Sodio", "Potassio", "Zinco"]
alternativas = {
    "Final: 12 var., log+Z, Ward → k-médias": (x, "wk"),
    "Só Ward (sem refinamento)": (x, "ward"),
    "k-médias++ (100 partidas)": (x, "km"),
    "Mistura gaussiana, cov. livre": (x, "gmm"),
    "+ Umidade (13 variáveis)": (ut.matriz(df, cfg.COLS_CLUSTER + ["Umidade"], log=True), "wk"),
    "15 variáveis (com Energia, Cinzas, Umidade)": (ut.matriz(df, cfg.COLS_NUM, log=True), "wk"),
    "Z-score sem log": (ut.matriz(df, cfg.COLS_CLUSTER, log=False), "wk"),
    "Só macronutrientes (5 var.)": (ut.matriz(df, macros, log=True), "wk"),
    "Só minerais (7 var.)": (ut.matriz(df, minerais, log=True), "wk"),
}


def ajusta(xa, metodo):
    if metodo == "wk":
        return ut.ward_kmeans(xa, K)
    if metodo == "ward":
        return fcluster(linkage(xa, "ward"), K, criterion="maxclust")
    if metodo == "km":
        return KMeans(K, n_init=100, random_state=cfg.SEED).fit(xa).labels_
    if metodo == "gmm":
        return GaussianMixture(K, covariance_type="full", n_init=5, random_state=cfg.SEED,
                               reg_covar=1e-4).fit(xa).predict(xa)


linhas = []
for nome, (xa, met) in alternativas.items():
    r = ajusta(xa, met)
    tam = np.bincount(r)[np.bincount(r) > 0]
    linhas.append({"Alternativa": nome, "ARI vs final": adjusted_rand_score(final, r),
                   "ARI vs TACO": adjusted_rand_score(taco, r), "Silhueta": float(silhouette_score(xa, r)),
                   "Menor grupo": int(tam.min()), "Maior grupo": int(tam.max())})
tab = pl.DataFrame(linhas)
ut.salva_tabela(tab, "tab_sensibilidade", dec=3)
pl.Config.set_tbl_width_chars(200); pl.Config.set_fmt_str_lengths(60)
print(tab)
