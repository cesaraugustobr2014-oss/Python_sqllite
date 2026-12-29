"""Teste de ponta a ponta usando somente a biblioteca padrão do Python."""
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


class PipelineTest(unittest.TestCase):
    def test_primeira_carga_e_reexecucao(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            projeto = Path(temp) / "projeto"
            shutil.copytree(raiz / "data/raw", projeto / "data/raw")
            shutil.copytree(raiz / "scripts", projeto / "scripts")
            shutil.copy(raiz / "main.py", projeto)
            banco = projeto / "database/pipeline.db"
            self.assertFalse(banco.parent.exists())
            for rodada in (1, 2):
                with self.subTest(rodada=rodada):
                    subprocess.run([sys.executable, str(projeto / "main.py")],
                                   cwd=temp, check=True, stdout=subprocess.PIPE)
                    self.assertTrue(banco.is_file())
                    with closing(sqlite3.connect(banco)) as db:
                        self.assertEqual(db.execute(
                            "SELECT count(*) FROM bronze_vendas").fetchone(), (28,))
                        self.assertEqual(db.execute(
                            "SELECT count(*), round(sum(valor_total), 2) FROM silver_vendas"
                        ).fetchone(), (21, 34944.50))
                        for tabela, coluna in [
                            ("gold_vendas_por_cliente", "total_gasto"),
                            ("gold_ranking_produtos", "receita_total"),
                            ("gold_vendas_por_estado", "receita_total"),
                        ]:
                            self.assertEqual(db.execute(
                                f"SELECT round(sum({coluna}), 2) FROM {tabela}"
                            ).fetchone(), (34944.50,))
                        ranking = db.execute(
                            "SELECT posicao, receita_total FROM gold_ranking_produtos "
                            "ORDER BY receita_total DESC, produto"
                        ).fetchall()
                        self.assertEqual([r[0] for r in ranking], list(range(1, 9)))
