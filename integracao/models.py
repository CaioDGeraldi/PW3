from django.db import models


class HistoricoPesquisa(models.Model):
    cep = models.CharField(max_length=9)
    cidade = models.CharField(max_length=100)
    estado = models.CharField(max_length=2)
    data_pesquisa = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.cep} - {self.cidade}/{self.estado}"
