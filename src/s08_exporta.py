"""08 — Exporta artefatos para o relatório e para a apresentação, sem transcrição manual.

1. Tabelas compactas (.tex, booktabs) para os slides → apresentacao_latex/tabelas/
2. Figuras (PDF vetorial) → apresentacao_latex/figuras/
3. Relatório: relatorio/relatorio_taco_agrupamento.template.md → relatorio_taco_agrupamento.md,
   substituindo cada marcador {{tab:nome}} pelo conteúdo de outputs/tables/nome.md.
"""
import re
import shutil

import polars as pl

import config as cfg
import utils as ut

DIR_LATEX = cfg.RAIZ / "apresentacao_latex"
DIR_SL_TAB = DIR_LATEX / "tabelas"
DIR_SL_FIG = DIR_LATEX / "figuras"
DIR_REL = cfg.RAIZ / "relatorio"
for d in (DIR_SL_TAB, DIR_SL_FIG):
    d.mkdir(parents=True, exist_ok=True)


def esc(s: str) -> str:
    return (str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
            .replace("~", r"\textasciitilde{}").replace("≤", r"$\leq$").replace("→", r"$\to$").replace("²", r"$^2$").replace("Δ", r"$\Delta$"))


def tex(df: pl.DataFrame, nome: str, dec: int | dict = 2, destaque: int | None = None, alin: str | None = None) -> None:
    """tabular booktabs; `destaque` = índice da linha em negrito (ex.: solução escolhida)."""
    cols = df.columns
    alin = alin or "".join("l" if df[c].dtype == pl.String else "r" for c in cols)
    out = [r"\begin{tabular}{" + alin + "}", r"\toprule", " & ".join(r"\textbf{" + esc(c) + "}" for c in cols) + r" \\",
           r"\midrule"]
    for i, row in enumerate(df.iter_rows()):
        cel = [esc(ut._fmt(v, dec[c] if isinstance(dec, dict) else dec)) for c, v in zip(cols, row)]
        if destaque is not None and i == destaque:
            cel = [r"\textbf{" + c + "}" for c in cel]
        out.append(" & ".join(cel) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    (DIR_SL_TAB / f"{nome}.tex").write_text("\n".join(out) + "\n", encoding="utf-8")


T = lambda n: pl.read_csv(cfg.DIR_TAB / f"{n}.csv")
K = cfg.K_FINAL

# ---------------------------------------------------------------- 1. tabelas para slides
tex(T("tab_redundancias").filter(pl.col("Diagnóstico").str.contains("média|r\\(|R²")), "sl_redundancias", dec=3)

v = T("tab_vif").select("Escala", "Conjunto", "VIF máx.")
tex(v, "sl_vif", dec=1, destaque=3)

e = T("tab_escala_comparacao").filter(pl.col("K").is_in([4, 8])).select(
    "Escala", "K", "% SQT nos 1% mais extremos", "Menor grupo (n)", "Maior grupo (%)", "Silhueta")
tex(e.rename({"% SQT nos 1% mais extremos": "% SQT (1% extremos)", "Menor grupo (n)": "Menor grupo",
              "Maior grupo (%)": "Maior grupo (%)"}), "sl_escala", dec={"Escala": 0, "K": 0,
              "% SQT (1% extremos)": 1, "Menor grupo": 0, "Maior grupo (%)": 1, "Silhueta": 2})

l = T("tab_ligacoes").select("Ligação", "Corr. cofenética", f"R² (K={K})", f"Silhueta (K={K})",
                             "Maior grupo (%)", "ARI vs Ward")
tex(l.rename({"Corr. cofenética": "Cofenética", f"R² (K={K})": "R²", f"Silhueta (K={K})": "Silhueta",
              "Maior grupo (%)": "Maior grupo (%)"}), "sl_ligacoes", dec=2, destaque=0)

c = (T("tab_criterios_k").filter(pl.col("K") <= 9)
     .select("K", "R² k-médias (%)", "Ganho de R² (p.p.)", "Silhueta k-médias", "CH k-médias",
             "Salto de altura (Ward)", "ARI médio"))
tex(c.rename({"R² k-médias (%)": "R² (%)", "Ganho de R² (p.p.)": "Ganho (p.p.)", "Silhueta k-médias": "Silhueta",
              "CH k-médias": "CH", "Salto de altura (Ward)": "Folga Ward", "ARI médio": "Estab. (ARI)"}),
    "sl_criterios", dec={"K": 0, "R² (%)": 1, "Ganho (p.p.)": 1, "Silhueta": 2, "CH": 0, "Folga Ward": 1,
                         "Estab. (ARI)": 2}, destaque=K - 2)

bic = T("tab_bic").filter(pl.col("K") <= 9)
tex(bic.rename({"spherical": "Esférica", "diag": "Diagonal", "tied": "Comum", "full": "Livre"}),
    "sl_bic", dec=0, destaque=K - 1)

m = T("tab_modelo_final")
tex(m.filter(~pl.col("Medida").is_in(["K", "SQT"])), "sl_modelo_final", dec=2)

pm = T("tab_perfil_mediana").select("Grupo", "n", "Umid.", "Energia", "Prot.", "Lip.", "Colest.", "Carb.",
                                     "Fibra", "Ca", "Fe", "Na", "K")
tex(pm, "sl_perfil_mediana", dec={**{c: 1 for c in pm.columns}, "n": 0, "Grupo": 0, "Energia": 0,
                                  "Colest.": 0, "Ca": 0, "Na": 0, "K": 0})

r = (T("tab_representantes").group_by("Grupo", maintain_order=True).head(3)
     .group_by("Grupo", maintain_order=True).agg(pl.col("Alimento").str.join("; "))
     .with_columns(pl.col("Grupo").replace_strict({k: f"{k}. {n}" for k, n in cfg.NOMES_GRUPOS.items()},
                                                  return_dtype=pl.String))
     .rename({"Alimento": "Três alimentos mais próximos do centroide"}))
tex(r, "sl_representantes", alin="p{3.0cm}p{5.8cm}")

tex(T("tab_concordancia"), "sl_concordancia", dec=2, destaque=0)
tex(T("tab_permutacao").filter(pl.col("Medida").str.contains("ARI|p-valor")), "sl_permutacao", dec=3)

tg = T("tab_taco_por_grupo").select("Grupo TACO", "n", "Cluster modal", "% no cluster modal",
                                    "Nº de clusters ocupados")
tex(tg.rename({"% no cluster modal": "% no modal", "Nº de clusters ocupados": "Nº clusters"}), "sl_taco_por_grupo",
    dec={"Grupo TACO": 0, "n": 0, "Cluster modal": 0, "% no modal": 0, "Nº clusters": 0})

tex(T("tab_cluster_pureza").select("Cluster", "n", "Grupo TACO dominante", "Pureza (%)", "Nº de grupos TACO")
    .rename({"Nº de grupos TACO": "Nº grupos TACO"}), "sl_cluster_pureza",
    dec={"Cluster": 0, "n": 0, "Grupo TACO dominante": 0, "Pureza (%)": 0, "Nº grupos TACO": 0})

tex(T("tab_sensibilidade").select("Alternativa", "ARI vs final", "ARI vs TACO", "Menor grupo"),
    "sl_sensibilidade", dec=2, destaque=0)

div = T("tab_divergentes")
sel = ["Arroz, tipo 2, cozido", "Aveia, flocos, crua", "Milho, amido, cru", "Pão, de queijo, cru",
       "Coxinha de frango, frita", "Queijo, parmesão", "Coco, água de", "Salada, de legumes, cozida no vapor",
       "Leite, de vaca, desnatado, pó", "Feijão, fradinho, cozido"]
tex(div.filter(pl.col("Alimento").is_in(sel)).select("Alimento", "Grupo TACO", "Cluster"), "sl_divergentes",
    alin="p{3.4cm}p{2.0cm}p{2.7cm}")

# ---------------------------------------------------------------- 2. figuras
for f in cfg.DIR_FIG.glob("*.pdf"):
    shutil.copy2(f, DIR_SL_FIG / f.name)

# ---------------------------------------------------------------- 3. relatório
tpl = (DIR_REL / "relatorio_taco_agrupamento.template.md").read_text(encoding="utf-8")


def injeta(mt: re.Match) -> str:
    arq = cfg.DIR_TAB / f"{mt.group(1)}.md"
    assert arq.exists(), f"tabela {arq.name} não encontrada"
    return arq.read_text(encoding="utf-8").strip()


rel = re.sub(r"\{\{tab:([a-z0-9_]+)\}\}", injeta, tpl)
assert "{{" not in rel, "marcador não substituído no relatório"
(DIR_REL / "relatorio_taco_agrupamento.md").write_text(rel, encoding="utf-8")
print("tabelas de slide:", len(list(DIR_SL_TAB.glob("*.tex"))), "| figuras:", len(list(DIR_SL_FIG.glob("*.pdf"))),
      "| relatório:", len(rel.splitlines()), "linhas")
