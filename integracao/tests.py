from unittest.mock import patch

import requests
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import HistoricoPesquisa


class HistoricoPesquisaTests(TestCase):
    def setUp(self):
        self.url = reverse("buscar_cep", args=["01001000"])
        self.dados = {
            "cep": "01001-000",
            "logradouro": "Praça da Sé",
            "bairro": "Sé",
            "localidade": "São Paulo",
            "uf": "SP",
        }

    @patch("integracao.views.requests.get")
    def test_consulta_bem_sucedida_salva_historico(self, get):
        get.return_value.json.return_value = self.dados

        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {
            "mensagem": "Dados consumidos e salvos no banco com sucesso!",
            "endereco": "Praça da Sé",
            "bairro": "Sé",
            "cidade": "São Paulo",
            "estado": "SP",
        })
        pesquisa = HistoricoPesquisa.objects.get()
        self.assertEqual(pesquisa.cep, "01001-000")
        self.assertEqual(pesquisa.cidade, "São Paulo")
        self.assertEqual(pesquisa.estado, "SP")
        self.assertIsNotNone(pesquisa.data_pesquisa)
        self.assertEqual(str(pesquisa), "01001-000 - São Paulo/SP")
        get.assert_called_once_with(
            "https://viacep.com.br/ws/01001000/json/", timeout=5
        )

    @patch("integracao.views.requests.get")
    def test_consultas_repetidas_geram_registros_distintos(self, get):
        get.return_value.json.return_value = self.dados

        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(self.client.get(self.url).status_code, 200)

        self.assertEqual(HistoricoPesquisa.objects.count(), 2)

    @patch("integracao.views.requests.get")
    def test_cep_invalido_nao_salva(self, get):
        resposta = self.client.get(reverse("buscar_cep", args=["123"]))

        self.assertEqual(resposta.status_code, 400)
        self.assertFalse(HistoricoPesquisa.objects.exists())
        get.assert_not_called()

    @patch("integracao.views.requests.get")
    def test_cep_nao_encontrado_nao_salva(self, get):
        get.return_value.json.return_value = {"erro": True}

        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertFalse(HistoricoPesquisa.objects.exists())

    @patch("integracao.views.requests.get")
    def test_falha_externa_nao_salva(self, get):
        get.side_effect = requests.Timeout

        self.assertEqual(self.client.get(self.url).status_code, 502)
        self.assertFalse(HistoricoPesquisa.objects.exists())

    @patch("integracao.views.requests.get")
    def test_resposta_invalida_nao_salva(self, get):
        get.return_value.json.side_effect = ValueError

        self.assertEqual(self.client.get(self.url).status_code, 502)
        self.assertFalse(HistoricoPesquisa.objects.exists())

    def test_historico_disponivel_no_admin(self):
        self.assertTrue(admin.site.is_registered(HistoricoPesquisa))
        HistoricoPesquisa.objects.create(
            cep="01001-000", cidade="São Paulo", estado="SP"
        )
        usuario = get_user_model().objects.create_superuser(
            username="admin-teste", password="senha-apenas-de-teste"
        )
        self.client.force_login(usuario)

        resposta = self.client.get(
            reverse("admin:integracao_historicopesquisa_changelist")
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "01001-000 - São Paulo/SP")
