# Pipeline de vendas com Python e SQLite

Pipeline de engenharia de dados construído com **Python** e **SQLite**, seguindo a arquitetura medalhão (Bronze, Silver, Gold).

## Conferência da receita

[![A mesma receita nas três tabelas Gold. O ranking agora segue o faturamento.](docs/demonstracao.png)](scripts/gold.py)

O lote de exemplo tem 28 linhas. A camada Silver separa três duplicatas e quatro registros inválidos. As 21 vendas válidas somam **R$ 34.944,50**. A consulta abaixo deve devolver o mesmo total nas quatro linhas.

```sql
select 'Silver' as origem, round(sum(valor_total), 2) as receita from silver_vendas
union all select 'Cliente', round(sum(total_gasto), 2) from gold_vendas_por_cliente
union all select 'Produto', round(sum(receita_total), 2) from gold_ranking_produtos
union all select 'Estado e mês', round(sum(receita_total), 2) from gold_vendas_por_estado;
```

O [teste de integração](tests/test_pipeline.py) verifica a primeira carga, repete o processo e confere a ordem dos oito produtos por receita.

## Sobre o Projeto

Este projeto simula um pipeline ETL completo para processamento de dados de vendas e clientes de uma loja de informatica. Os dados passam por tres camadas de qualidade ate chegar em formato pronto para analise de negocio.

## Arquitetura Medalhão

```
data/raw/          -> Arquivos CSV brutos (vendas.csv, clientes.csv)
    |
    v
[BRONZE]           -> Ingestao dos dados brutos para o SQLite (sem transformacao)
    |
    v
[SILVER]           -> Limpeza: remocao de duplicados, validacao de tipos, tratamento de nulos
    |
    v
[GOLD]             -> Agregacoes de negocio: ranking de clientes, produtos e vendas por estado
```

## Fontes de Dados

- **vendas.csv** - 28 registros de vendas (com dados intencionalmente sujos: duplicados, nulos, datas invalidas)
- **clientes.csv** - 14 registros de clientes (com duplicados e campos faltantes)

## Camadas

### Bronze
- Leitura dos arquivos CSV
- Carga integral no banco SQLite sem alteracao

### Silver
- Remocao de registros duplicados
- Validacao de tipos (inteiros, floats, datas)
- Tratamento de valores nulos e invalidos
- Padronizacao de texto (lowercase, uppercase)
- Calculo de valor_total (quantidade x preco)

### Gold
- **gold_vendas_por_cliente** - Total de compras, gasto total, ticket medio e produto favorito por cliente
- **gold_ranking_produtos** - Ranking dos produtos mais vendidos por receita
- **gold_vendas_por_estado** - Vendas agregadas por estado e mes

## Como Executar

```bash
python main.py
```

O pipeline cria a pasta `database/` na primeira execução e recria o banco de demonstração a cada rodada. Use `python -m unittest discover -s tests` para testar duas execuções em uma pasta temporária e conferir a receita de todas as tabelas Gold.

## Estrutura do Projeto

```
Python_sqllite/
    data/
        raw/
            vendas.csv
            clientes.csv
    scripts/
        bronze.py
        silver.py
        gold.py
    database/
        pipeline.db      (gerado em tempo de execucao)
    main.py
    README.md
```

## Tecnologias

- Python 3 (bibliotecas nativas: csv, sqlite3, datetime)
- SQLite

## Autor

Cesar Augusto
