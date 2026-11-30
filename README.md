# Coleta-e-Raspagem-de-Dados---Projeto-Enem
Repositório referente ao trabalho de Coleta e Raspagem de Dados. Os dados trabalhados são dados referentes ao Enem

Censo é de 2022, então é recomendado baixar os micro dados do enem de 2022 para fazer co-relação.

## Como rodar

```
pip install -r requirements.txt
```

Depois abra e rode todas as células do `main.ipynb` (ETL do ENEM, ETL do IBGE, junção e gráficos).

Os microdados vão em `dados/microdados_enem_<ano>/` (baixados do site do INEP). O resultado fica em `dados_tratados/`:

| Arquivo | Uma linha por | Conteúdo |
|---|---|---|
| `ENEM_2022.parquet` | participante válido | perfil, escola, renda familiar, 5 notas e nota média |
| `NOTAS_MUNICIPIO_2022.parquet` | município da prova | participantes, médias por área, % de escola pública |
| `MUNICIPIOS_IBGE_2022.parquet` | município | população, porte, PIB, PIB per capita, faixa de riqueza (1-20%, 21-40%, ...) e % de cada setor na economia (2021) |
| `MUNICIPIOS_ENEM_2022.parquet` | município com local de prova | junção das duas tabelas acima |

Pré-processamento dos microdados: só quem fez as 4 provas e tem nota na redação, sem treineiros e sem inscrições duplicadas; códigos do INEP trocados por rótulos; renda familiar (Q006) em salários mínimos.

