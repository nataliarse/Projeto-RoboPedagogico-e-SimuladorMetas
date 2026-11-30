import unittest

from agents import agent3_process_analysis as agent3


def _processo(*descricoes):
    return {"movimentacoes": [
        {"ordem": i, "data": f"2026-0{i}-10T10:00:00", "descricao": d}
        for i, d in enumerate(descricoes, start=1)
    ], "documentos": []}


class PerguntaSobreASentencaTestCase(unittest.TestCase):
    def test_conclusao_para_julgamento_nao_e_sentenca(self):
        # caso real da véspera da banca: a conclusão era apresentada como "movimentação de sentença"
        analise = agent3._sentence_question_analysis(_processo(
            "Distribuído por sorteio",
            "Conclusos os autos para julgamento Proferir sentença a FULANO DE TAL",
        ))
        textos = " ".join(f["value"] for f in analise["facts"])
        self.assertNotIn("Conclusos", textos)

    def test_homologacao_sem_a_palavra_sentenca_e_reconhecida(self):
        analise = agent3._sentence_question_analysis(_processo(
            "Distribuído por sorteio",
            "Homologada a transação (Valor da transação: #Oculto#)",
            "Conclusos os autos para julgamento Proferir sentença a FULANO DE TAL",
        ))
        textos = " ".join(f["value"] for f in analise["facts"])
        self.assertIn("Homologada a transação", textos)
        self.assertNotIn("Conclusos", textos)

    def test_julgado_procedente_e_reconhecido(self):
        analise = agent3._sentence_question_analysis(_processo(
            "Julgado(s) procedente(s) o(s) pedido(s) (Ação Trabalhista - Rito Sumaríssimo (1125) / )",
        ))
        self.assertEqual(len(analise["facts"]), 1)


if __name__ == "__main__":
    unittest.main()
