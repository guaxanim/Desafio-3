# Desafio 03 — O Mistério do Festival Ilha do Som

## 1. Squad

| Integrante | Trilha |
|---|---|
| Eduarda Araujo | Ciência de Dados |
| Isaac Farias | Ciência de Dados |
| RAEDSON DOS SANTOS | Ciência de Dados |
| THIAGO PEREIRA | Ciência de Dados |
| Thassio Josué | Automação |

## 2. Ferramenta usada

**Python** (pandas, matplotlib e seaborn) para tratamento, cruzamento, análise e visualizações; **planilha modelo do squad** para consolidar a análise e entregar o contrato de saída à Automação.

O notebook executado está em [analise/analise.ipynb](analise/analise.ipynb). A versão Excel do modelo completo está em [analise/planilha_squad.xlsx](analise/planilha_squad.xlsx).

## 3. Link da planilha do squad

Cópia recebida do modelo: **Cópia de Planilha modelo do squad – Desafio 03 (Festival Ilha do Som).xlsx**. A [versão final preenchida](analise/planilha_squad.xlsx) acompanha o repositório.

[Abrir a planilha compartilhada do squad no Google Drive](https://drive.google.com/file/d/1amBi_zHPDKgBkktudicbD3KvvuPcJUBL/view?usp=sharing)

> **Pendência antes do envio:** a cópia online ainda precisa receber a aba Resumo preenchida da versão final e ter o acesso geral alterado de Editor para Leitor. O arquivo Excel final já está disponível no repositório.

Compartilhamento exigido: **Qualquer pessoa com o link — Leitor**. Testar o link em uma janela anônima antes do envio.

## 4. Como fizemos

1. **Tratamento de vendas:** partimos de `dados/vendas_original.csv` (134 registros), removemos 6 duplicatas exatas, padronizamos os 4 setores e as 4 faixas horárias, convertemos valores monetários e datas. Mantivemos os 6 valores ausentes de quantidade de vendas, sem substituí-los por zero.
2. **Preparação dos relatos:** usamos os feedbacks recebidos da Automação, normalizamos horários e categorias, removemos 1 registro duplicado e geramos identificadores técnicos para controle. A exportação da aba Relatos do modelo entregue está em `dados/relatos.csv` (49 relatos únicos). A análise confronta a exportação com os registros tratados. As categorias Fila, Estoque e Pagamento compõem os 39 relatos de problemas; Elogio e Outro não contam como reclamações.
3. **Cruzamento:** agregamos as duas bases por setor e faixa horária antes da junção, mantendo as 16 combinações. Calculamos faturamento, recusas, problemas, relatos de estoque, média de estrelas e variação em relação à faixa anterior. Sem avaliação disponível, a média fica ausente. A primeira faixa não tem comparação anterior.
4. **Mapas de calor:** construímos duas matrizes comparáveis de 4 setores × 4 horários, uma de faturamento e outra de quantidade de problemas. Identificamos a região com mais reclamações e queda de faturamento e confirmamos as condições operacionais na base de vendas.

O pipeline foi conferido com os valores de controle da planilha modelo. A pasta `auditoria/` contém as duplicatas, quantidades ausentes e validações do cruzamento.

| Controle | Resultado |
|---|---:|
| Registros originais de vendas | 134 |
| Registros tratados de vendas | 128 |
| Faturamento total | R$ 225.993,47 |
| Transações recusadas | 339 |
| Relatos únicos | 49 |
| Relatos de problemas | 39 |
| Combinações do cruzamento | 16 |

## 5. Mapas de calor

### Mapa de vendas

![Mapa de vendas](imagens/mapa_vendas.png)

### Mapa de relatos

![Mapa de relatos](imagens/mapa_relatos.png)

**Bônus:** [mapa de variação percentual](imagens/mapa_variacao.png), [evolução do faturamento](imagens/vendas_por_faixa.png) e [motivos das reclamações por setor](imagens/motivos_por_local.png).

## 6. Respostas às três perguntas

**1. Em que setor e horário as reclamações se concentram?**

Na **Praça de Alimentação, entre 20h e 22h**, com **10 relatos de problemas**, o que corresponde a 25,64% dos 39 relatos de problemas do festival.

**2. Nesse mesmo quadro, as vendas caíram em relação ao horário anterior?**

Sim. O faturamento caiu de **R$ 33.803,26** (18h–20h) para **R$ 27.538,66** (20h–22h), uma redução de **R$ 6.264,60 (18,53%)**.

**3. Qual tag aparece mais ali (Fila, Estoque ou Pagamento)?**

**Estoque**, com **4 dos 10 relatos (40%)**. Fila e Pagamento tiveram 3 relatos cada (30% cada).

### Evidências operacionais

| Indicador na Praça de Alimentação | 18h–20h | 20h–22h |
|---|---:|---:|
| Faturamento | R$ 33.803,26 | R$ 27.538,66 |
| Transações recusadas | 9 | 58 |
| Registros com estoque zerado | 0/8 | 8/8 |
| Caixas abertos (mín.–máx.) | 6–6 | 4–6 |
| Quantidade de vendas | 825 | 658 |

A combinação de maior número de problemas com variação negativa é a Praça de Alimentação das 20h às 22h. Os registros corroboram as reclamações; a associação encontrada não prova causalidade nem quantifica perdas por motivo específico.

## 7. Resumo — contrato de saída

Os cinco campos estão preenchidos na linha 2 da aba `Resumo` da planilha do squad e também em [dados/resumo.csv](dados/resumo.csv).

| Campo | Valor |
|---|---|
| `ponto_critico` | Praça de Alimentação, 20h - 22h |
| `principal_motivo` | Estoque |
| `qtd_relatos_ponto_critico` | 10 |
| `variacao_vendas` | -18,53% (fração numérica: -0,1853253206939213) |
| `recomendacoes` | 1) Estoque: na Praça de Alimentação, repor os itens de maior demanda antes das 20h e monitorar o estoque a cada 30 min entre 20h e 22h; houve estoque zerado em 8/8 registros e 4 relatos.<br>2) Fila: na Praça de Alimentação, manter ao menos 6 caixas ativos das 20h às 22h, com equipe de apoio e fila organizada; houve 3 relatos de fila e o número de caixas caiu a 4.<br>3) Pagamento: na Praça de Alimentação, testar Pix e cartões antes das 20h e ativar conexão/terminal de contingência entre 20h e 22h; recusas subiram de 9 para 58 e houve 3 relatos. |

O campo `recomendacoes` é uma única célula com três recomendações separadas por quebras de linha. A etapa de Automação deve consumir o contrato para elaborar/enviar o e-mail.

## 8. Recomendações à diretoria

1. **Estoque:** na Praça de Alimentação, repor os itens de maior demanda antes das 20h e monitorar o estoque a cada 30 min entre 20h e 22h; houve estoque zerado em 8/8 registros e 4 relatos.
2. **Fila:** na Praça de Alimentação, manter ao menos 6 caixas ativos das 20h às 22h, com equipe de apoio e fila organizada; houve 3 relatos de fila e o número de caixas caiu a 4.
3. **Pagamento:** na Praça de Alimentação, testar Pix e cartões antes das 20h e ativar conexão/terminal de contingência entre 20h e 22h; recusas subiram de 9 para 58 e houve 3 relatos.

## Estrutura do repositório

```text
desafio03-festival-ilha-do-som/
├── README.md
├── dados/
│   ├── vendas_original.csv
│   ├── relatos.csv
│   ├── vendas_tratada.csv
│   ├── relatos_original.csv
│   ├── relatos_tratados.csv
│   ├── relatos_problemas.csv
│   ├── cruzamento.csv
│   ├── evidencias_operacionais.csv
│   └── resumo.csv
├── analise/
│   ├── analise.ipynb
│   ├── requirements.txt
│   ├── planilha_squad.xlsx
│   ├── analise.py
│   └── extrair_fontes.py
├── imagens/
│   ├── mapa_vendas.png
│   ├── mapa_relatos.png
│   ├── mapa_variacao.png
│   ├── vendas_por_faixa.png
│   └── motivos_por_local.png
└── auditoria/
    ├── conferencia.csv
    ├── validacao_cruzamento.csv
    ├── vendas_duplicadas.csv
    ├── relatos_duplicados.csv
    └── vendas_qtd_ausente.csv
```

## Como executar (opcional)

O notebook já está executado, com tabelas e gráficos renderizados. Para reproduzir a análise, com Python 3, a partir da raiz do repositório:

```bash
python -m pip install -r analise/requirements.txt
python analise/analise.py
```

Ou execute `jupyter lab` e abra `analise/analise.ipynb`. As fontes em CSV estão incluídas. A extração original a partir de XLSX e PDF é opcional e requer o Poppler (`pdftotext`).

**Observações:** o arquivo Excel preserva as abas do modelo do squad; a referência do mapa de relatos em I10 foi corrigida e o ponto crítico do Dashboard agora referencia o Resumo. A planilha e as imagens retratam as bases recebidas. Após alterações nos dados, reexecute o pipeline e atualize a planilha. A versão XLSX não contém projeto VBA. Confirme com o squad a autorização para disponibilizar os nomes abreviados e os comentários presentes nas bases. O código de coleta e envio de e-mail, de responsabilidade da Automação, não foi incluído nesta entrega de Ciência de Dados.

## Checklist de publicação

- [x] Informar os integrantes e trilhas do squad.
- [ ] Confirmar eventual não participação conforme regras do desafio.
- [x] Inserir o link da planilha compartilhada.
- [ ] Atualizar a cópia online com a versão final (aba Resumo preenchida) e configurar o acesso geral como Leitor.
- [ ] Integrar ao repositório do grupo os arquivos da Automação, se houver.
- [ ] Criar o repositório público e verificar acesso em janela anônima.
- [ ] Confirmar que o README mostra os mapas, e o notebook mostra tabelas e gráficos.
- [x] Aba Resumo preenchida na versão final da planilha Excel, com os cinco campos.
