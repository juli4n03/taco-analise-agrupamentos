"""Executa o pipeline completo, na ordem. Uso: python src/run_all.py"""
import runpy
import sys
import time
from pathlib import Path

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR))
ETAPAS = ["s01_dados", "s02_preprocessamento", "s03_hierarquico", "s04_numero_grupos",
          "s05_modelo_final", "s06_comparacao_taco", "s07_sensibilidade", "s08_exporta"]

if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    for etapa in ETAPAS:
        t0 = time.time()
        print(f"\n{'=' * 70}\n▶ {etapa}\n{'=' * 70}")
        runpy.run_path(str(DIR / f"{etapa}.py"), run_name="__main__")
        print(f"✔ {etapa} ({time.time() - t0:.1f}s)")
    print("\nPipeline concluído sem erros.")
