import unittest
from types import SimpleNamespace

from services.meta_diagnosis_service import _orientation_block


def _diag(*status, situacao="PENDENTE"):
    metas = [SimpleNamespace(meta=f"Meta {i} (x)", status=s) for i, s in enumerate(status, start=1)]
    return SimpleNamespace(metas=metas, situacao_automato=situacao,
                           consta_em_alguma_meta=any(s == "PENDENTE" for s in status))


class OrientacaoDaConsultaTestCase(unittest.TestCase):
    def test_julgado_no_periodo_e_ainda_pendente_orienta_a_nao_baixar(self):
        # caso real: 0001583-78, acordo homologado em 2026 e processo em liquidação
        texto = _orientation_block(_diag("CUMPRIDA", "FORA"))
        self.assertIn("nenhuma providência é necessária", texto)
        self.assertIn("já conta como julgado na Meta 1", texto)
        self.assertIn("a baixa só deve ser registrada quando o processo for de fato encerrado", texto)
        self.assertIn("Algum desses movimentos está impactando", texto)

    def test_processo_baixado_nao_fala_em_baixa(self):
        texto = _orientation_block(_diag("CUMPRIDA", "FORA", situacao="BAIXADO"))
        self.assertNotIn("a baixa só deve", texto)

    def test_pendente_na_meta_so_ganha_as_perguntas_sugeridas(self):
        texto = _orientation_block(_diag("PENDENTE", "FORA"))
        self.assertNotIn("Orientação:", texto)  # o diagnóstico já diz o que retira da meta
        self.assertIn("Qual movimento está impactando na meta?", texto)

    def test_classe_fora_das_metas(self):
        texto = _orientation_block(_diag("NAO_SE_APLICA", "NAO_SE_APLICA"))
        self.assertIn("não se aplicam a esta classe", texto)

    def test_historico_inconclusivo_pede_conferencia_nos_autos(self):
        texto = _orientation_block(_diag("INCONCLUSIVO", "INCONCLUSIVO"))
        self.assertIn("Confira nos autos", texto)


if __name__ == "__main__":
    unittest.main()
