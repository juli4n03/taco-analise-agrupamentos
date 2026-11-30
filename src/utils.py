"""Funções puras compartilhadas: leitura, transformação, somas de quadrados e exportação."""
from __future__ import annotations

import numpy as np
import polars as pl
import matplotlib.pyplot as plt

import config as cfg


# ---------------------------------------------------------------- leitura
def le_dados() -> pl.DataFrame:
    df = pl.read_excel(cfg.ARQ_DADOS, sheet_name=cfg.ABA_DADOS)
    df = df.with_columns(pl.col(c).cast(pl.Float64) for c in cfg.COLS_NUM)
    assert df.height == cfg.N_ESPERADO, f"esperava {cfg.N_ESPERADO} alimentos, li {df.height}"
    assert df["ID"].is_unique().all(), "ID duplicado"
    assert df.null_count().sum_horizontal().item() == 0, "há nulos na base"
    assert (df.select(cfg.COLS_NUM).min().row(0) >= tuple([-1e-9] * len(cfg.COLS_NUM))), "valor negativo"
    return df.with_columns(pl.col("Grupo").replace_strict(cfg.GRUPO_CURTO).alias("grupo_curto"))


# ---------------------------------------------------------------- transformações
def padroniza(x: np.ndarray) -> np.ndarray:
    """Z-score com desvio-padrão amostral (ddof=1)."""
    return (x - x.mean(axis=0)) / x.std(axis=0, ddof=1)


def matriz(df: pl.DataFrame, cols: list[str], log: bool) -> np.ndarray:
    x = df.select(cols).to_numpy().astype(float)
    return padroniza(np.log1p(x) if log else x)


# ---------------------------------------------------------------- somas de quadrados (Teorema 9.1)
def somas_quadrados(x: np.ndarray, rotulos: np.ndarray) -> dict[str, float]:
    sqt = float(((x - x.mean(axis=0)) ** 2).sum())
    sqi = 0.0
    for k in np.unique(rotulos):
        xk = x[rotulos == k]
        sqi += float(((xk - xk.mean(axis=0)) ** 2).sum())
    return {"SQT": sqt, "SQI": sqi, "SQE": sqt - sqi, "R2": 1 - sqi / sqt}


def centroides(x: np.ndarray, rotulos: np.ndarray) -> np.ndarray:
    return np.vstack([x[rotulos == k].mean(axis=0) for k in np.unique(rotulos)])


def renumera_por_tamanho(rotulos: np.ndarray) -> np.ndarray:
    """Grupos 1..K em ordem decrescente de tamanho (rótulo estável entre execuções)."""
    ks, n = np.unique(rotulos, return_counts=True)
    ordem = ks[np.argsort(-n, kind="stable")]
    mapa = {old: new + 1 for new, old in enumerate(ordem)}
    return np.array([mapa[r] for r in rotulos])


def ward_kmeans(x: np.ndarray, k: int, Z: np.ndarray | None = None) -> np.ndarray:
    """Ward define K e os centroides iniciais; o k-médias ajusta as fronteiras (Seção 9.3)."""
    from scipy.cluster.hierarchy import linkage, fcluster
    from sklearn.cluster import KMeans
    Z = linkage(x, method="ward") if Z is None else Z
    rot_w = fcluster(Z, k, criterion="maxclust")
    km = KMeans(n_clusters=k, init=centroides(x, rot_w), n_init=1, random_state=cfg.SEED).fit(x)
    return km.labels_


def vif(x: np.ndarray) -> np.ndarray:
    """VIF_j = diag(R^{-1}), R = matriz de correlação."""
    r = np.corrcoef(x, rowvar=False)
    return np.diag(np.linalg.pinv(r))


# ---------------------------------------------------------------- exportação
def salva_fig(fig: plt.Figure, nome: str) -> None:
    for ext in ("png", "pdf"):
        fig.savefig(cfg.DIR_FIG / f"{nome}.{ext}")
    plt.close(fig)


def _fmt(v, dec: int) -> str:
    if v is None:
        return "--"
    if isinstance(v, float):
        if np.isnan(v):
            return "--"
        return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(v)


def salva_tabela(df: pl.DataFrame, nome: str, dec: int = 2, legenda: str | None = None) -> None:
    """CSV (ponto decimal, para máquina) + .tex booktabs (vírgula decimal) + .md (para o relatório)."""
    df.write_csv(cfg.DIR_TAB / f"{nome}.csv")
    cols = df.columns
    linhas = [[_fmt(v, dec) for v in row] for row in df.iter_rows()]
    esc = lambda s: (str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")
                     .replace("#", r"\#"))
    alin = "".join("l" if df[c].dtype == pl.String else "r" for c in cols)
    tex = [r"\begin{tabular}{" + alin + "}", r"\toprule", " & ".join(esc(c) for c in cols) + r" \\", r"\midrule"]
    tex += [" & ".join(esc(v) for v in l) + r" \\" for l in linhas]
    tex += [r"\bottomrule", r"\end{tabular}"]
    (cfg.DIR_TAB / f"{nome}.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
    md = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" if df[c].dtype == pl.String else "---:" for c in cols) + "|"]
    md += ["| " + " | ".join(l) + " |" for l in linhas]
    if legenda:
        md = [f"*{legenda}*", ""] + md
    (cfg.DIR_TAB / f"{nome}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
