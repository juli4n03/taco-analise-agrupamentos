"""Constantes, caminhos, paleta e estilo gráfico do projeto TACO — Análise de Agrupamentos.

Notação alinhada ao Cap. 9 de *Métodos Estatísticos Multivariados*:
SQT = SQI + SQE, R² = SQE/SQT, K = número de grupos.
"""
from pathlib import Path

import matplotlib as mpl

# ---------------------------------------------------------------- caminhos
RAIZ = Path(__file__).resolve().parents[1]
ARQ_DADOS = RAIZ / "Projeto_Alimentos.xlsx"
ABA_DADOS = "Data"
DIR_FIG = RAIZ / "outputs" / "figures"
DIR_TAB = RAIZ / "outputs" / "tables"
DIR_INT = RAIZ / "outputs" / "intermediate"
for _d in (DIR_FIG, DIR_TAB, DIR_INT):
    _d.mkdir(parents=True, exist_ok=True)

SEED = 20251130
N_ESPERADO = 573

# ---------------------------------------------------------------- variáveis
COLS_ID = ["ID", "Alimento", "Grupo"]
COLS_NUM = [
    "Umidade", "Energia_kcal", "Proteina", "Lipidios", "Colesterol", "Carboidrato",
    "Fibra", "Cinzas", "Calcio", "Magnesio", "Fosforo", "Ferro", "Sodio", "Potassio", "Zinco",
]
# Excluídas após o diagnóstico de s01_dados.py (ficam como variáveis suplementares na descrição):
#  - Energia_kcal: combinação linear (fatores de Atwater) de Proteína, Lipídios e Carboidrato (R² = 0,997).
#  - Cinzas: quase o Sódio (r = 0,96) e parte do fechamento U+P+L+C+Cz = 100 g.
#  - Umidade: fecha a soma composicional (U ≈ 100 − P − L − C − Cz); VIF ≈ 1.179 na escala original.
COLS_EXCLUIDAS = ["Energia_kcal", "Cinzas", "Umidade"]
COLS_SUPLEMENTARES = ["Umidade", "Energia_kcal", "Cinzas"]
COLS_CLUSTER = [c for c in COLS_NUM if c not in COLS_EXCLUIDAS]

ROTULO = {
    "Umidade": "Umidade (g)", "Energia_kcal": "Energia (kcal)", "Proteina": "Proteína (g)",
    "Lipidios": "Lipídios (g)", "Colesterol": "Colesterol (mg)", "Carboidrato": "Carboidrato (g)",
    "Fibra": "Fibra (g)", "Cinzas": "Cinzas (g)", "Calcio": "Cálcio (mg)", "Magnesio": "Magnésio (mg)",
    "Fosforo": "Fósforo (mg)", "Ferro": "Ferro (mg)", "Sodio": "Sódio (mg)", "Potassio": "Potássio (mg)",
    "Zinco": "Zinco (mg)",
}
CURTO = {
    "Umidade": "Umid.", "Energia_kcal": "Energia", "Proteina": "Prot.", "Lipidios": "Lip.",
    "Colesterol": "Colest.", "Carboidrato": "Carb.", "Fibra": "Fibra", "Cinzas": "Cinzas",
    "Calcio": "Ca", "Magnesio": "Mg", "Fosforo": "P", "Ferro": "Fe", "Sodio": "Na",
    "Potassio": "K", "Zinco": "Zn",
}
GRUPO_CURTO = {
    "Cereais e derivados": "Cereais",
    "Verduras, hortaliças e derivados": "Verduras/hortaliças",
    "Frutas e derivados": "Frutas",
    "Gorduras e óleos": "Gorduras/óleos",
    "Pescados e frutos do mar": "Pescados",
    "Carnes e derivados": "Carnes",
    "Leite e derivados": "Leite",
    "Bebidas (alcoólicas e não alcoólicas)": "Bebidas",
    "Ovos e derivados": "Ovos",
    "Produtos açucarados": "Açucarados",
    "Miscelâneas": "Miscelâneas",
    "Outros alimentos industrializados": "Industrializados",
    "Alimentos preparados": "Preparados",
    "Leguminosas e derivados": "Leguminosas",
    "Nozes e sementes": "Nozes/sementes",
}

# ---------------------------------------------------------------- busca de K e métodos
K_MIN, K_MAX = 2, 15
LIGACOES = ["ward", "complete", "average", "single"]
NOME_LIGACAO = {"ward": "Ward", "complete": "Completa", "average": "Média", "single": "Simples"}
N_BOOT = 200          # réplicas de estabilidade (Seção 9.9.5)
FRAC_BOOT = 0.80

# K final: decidido em s04_numero_grupos.py (salto de Ward, BIC full, estabilidade) e fixado aqui.
K_FINAL = 5
K_ALT = 9            # refinamento apresentado como sensibilidade/comparação com a TACO

# ---------------------------------------------------------------- paleta
# Template UFSCar: texto preto, Computer Modern, destaque azul (hyperref). O azul é o slot 1.
AZUL = "#257de0"
AZUL_ESCURO = "#1a4f8f"
CINZA = "#666666"
CINZA_CLARO = "#d9d9d9"
LARANJA = "#f47230"
CATEGORICA = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
CMAP_SEQ = mpl.colors.LinearSegmentedColormap.from_list("azul_seq", ["#f4f8fd", "#9cc3f0", AZUL, AZUL_ESCURO])
CMAP_DIV = mpl.colors.LinearSegmentedColormap.from_list("div_az_lj", [AZUL_ESCURO, AZUL, "#f2f2f2", LARANJA, "#a8400c"])
COR_LIGACAO = {"ward": CATEGORICA[0], "complete": CATEGORICA[1], "average": CATEGORICA[2], "single": CATEGORICA[6]}


def estilo() -> None:
    """Estilo matplotlib: serifada (Computer Modern, como o template LaTeX), 300 DPI."""
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["CMU Serif", "Computer Modern Roman", "DejaVu Serif"],
        "mathtext.fontset": "cm",
        "axes.unicode_minus": False,
        "font.size": 11, "axes.titlesize": 12.5, "axes.labelsize": 11,
        "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": CINZA, "axes.labelcolor": "#191919",
        "xtick.color": CINZA, "ytick.color": CINZA,
        "axes.grid": True, "grid.color": "#ececec", "grid.linewidth": 0.6,
        "axes.axisbelow": True, "axes.prop_cycle": mpl.cycler(color=CATEGORICA),
        "lines.linewidth": 2, "lines.markersize": 6,
        "savefig.dpi": 300, "savefig.bbox": "tight", "figure.dpi": 110,
        "legend.frameon": False,
    })

# Nomes dos grupos finais (definidos após ler perfis e representantes em s05_modelo_final.py)
NOMES_GRUPOS: dict[int, str] = {
    1: "Vegetais e amiláceos",             # frutas, hortaliças, amiláceos e açúcares não refinados; sem sal, sem gordura
    2: "Proteína animal",                  # carnes e pescados; proteína ~21 g, colesterol ~84 mg, carb. 0
    3: "Preparações e panificados",        # pães, salgados, pratos prontos; sódio ~272 mg
    4: "Grãos secos e sementes",           # leguminosas, farinhas, oleaginosas; fibra e minerais altos
    5: "Gorduras, açúcares e bebidas",     # óleos, refrigerantes, doces; micronutrientes ~0
}
