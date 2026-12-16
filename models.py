class Motoboy:
    """
    Motoboy class
    Representa um motoboy e faz a coleta de todos os dados (nome, data, valor por taxa, total de entregas, km_total)
    """

    # Dados obrigatórios para iniciar a classe
    def __init__(self, nome, data, taxa, entregas, km_total):
        self.nome = nome
        self.data = data
        self.taxa = taxa
        self.entregas = entregas
        self.km_total = km_total
        self.motoboys = dict()

    # Realiza o cálulo do valor total a receber ao final do dia
    def calcular(self):
        total = self.taxa * self.entregas
        return total

    # Armazena os dados do motoboy em um dicionário
    def enviar_dicionario(self):
        return {
            'nome': self.nome,
            'data': self.data,
            'taxa': self.taxa,
            'entregas': self.entregas,
            'km_total': self.km_total,
            'diaria': 0.0,
            'total': self.calcular(),
            'tipo': 'fixo'
        }


class MotoboyExtra(Motoboy):
    """
    Motoboy extra
    Representa um motoboy e faz a coleta de todos os dados (nome, data, valor por taxa, total de entregas, km_total, valor da diária)
    """

    # Dados obrigatórios para iniciar a classe, puxando da classe mae e acrescentando seus próprios dados
    def __init__(self, nome, data, taxa, entregas, diaria):
        super().__init__(nome, data, taxa, entregas, km_total=0)
        self.diaria = diaria
        self.motoboys = dict()

    # Realiza o cálulo do valor total a receber ao final do dia
    def calcular(self):
        total = super().calcular() + self.diaria
        return total

    # Armazena os dados do motoboy extra em um dicionário
    def enviar_dicionario(self):
        return {
            'nome': self.nome,
            'data': self.data,
            'taxa': self.taxa,
            'entregas': self.entregas,
            'km_total': 0,
            'diaria': self.diaria,
            'total': self.calcular(),
            'tipo': 'extra'
        }