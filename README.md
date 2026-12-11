# Consulta de CEP

API intermediária desenvolvida com Django REST Framework. Recebe um CEP, consulta a API do ViaCEP e retorna os dados de endereço selecionados e registra cada consulta bem-sucedida no SQLite.

## Executar localmente

No CMD, na pasta do projeto:

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py runserver
```

Após copiar o arquivo de exemplo e antes de executar as migrações, substitua o valor de `DJANGO_SECRET_KEY` no arquivo `.env` por uma chave local.

## Endpoint

```http
GET /api/consulta-cep/01001000/
```

A resposta contém a mensagem de sucesso, logradouro, bairro, cidade e estado.

## Histórico de pesquisas

A migração inicial cria a tabela do modelo `HistoricoPesquisa`, com CEP,
cidade, estado e data da pesquisa. Consultas repetidas geram novos registros;
CEPs inválidos, inexistentes e falhas na API externa não são registrados.

Para conferir as migrações (a inicial já está versionada):

```cmd
python manage.py makemigrations --check --dry-run
python manage.py migrate
```

## Painel administrativo

Com o ambiente virtual ativo, crie um superusuário local:

```cmd
python manage.py createsuperuser
python manage.py runserver
```

1. Consulte http://127.0.0.1:8000/api/consulta-cep/01001000/ no navegador.
2. Acesse http://127.0.0.1:8000/admin/ e entre com o superusuário.
3. Abra o histórico de pesquisas da aplicação Integração para consultar os registros.

O arquivo `db.sqlite3` e o arquivo `.env` são locais e não devem ser versionados.

## Testes

```cmd
python manage.py test integracao
```

Os testes simulam a API do ViaCEP, sem depender de acesso à internet.
