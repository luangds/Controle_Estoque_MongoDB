from .config import NOME_SISTEMA, INTEGRANTES, PROFESSOR, DISCIPLINA, SEMESTRE


class SplashScreen:
    def exibir(self, relatorios, saida=print):
        saida('=' * 65)
        saida(NOME_SISTEMA)
        saida('Integrantes: ' + ' | '.join(INTEGRANTES))
        saida('Professor: ' + PROFESSOR)
        saida('Disciplina: ' + DISCIPLINA + ' | Semestre: ' + SEMESTRE)
        for entidade, quantidade in relatorios.contagens().items():
            situacao = 'possui documentos' if quantidade else 'sem documentos'
            saida(entidade + ': ' + str(quantidade) + ' documento(s) - ' + situacao)
        saida('=' * 65)
