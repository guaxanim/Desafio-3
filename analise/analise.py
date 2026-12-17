"""Pipeline reproduzível do Desafio 03. Execute na raiz do projeto."""


# %%
from pathlib import Path
import pandas as pd

RAIZ = Path.cwd()
if not (RAIZ / 'dados').is_dir():
    RAIZ = RAIZ.parent
DADOS = RAIZ / 'dados'
AUDITORIA = RAIZ / 'auditoria'
AUDITORIA.mkdir(exist_ok=True)

vendas_brutas = pd.read_csv(DADOS / 'vendas_original.csv', encoding='utf-8-sig')
relatos_brutos = pd.read_csv(DADOS / 'relatos_original.csv', encoding='utf-8-sig')

print('Dimensões iniciais:')
print('Vendas:', vendas_brutas.shape, '| Relatos:', relatos_brutos.shape)
print('\nDuplicatas exatas:')
print('Vendas:', vendas_brutas.duplicated().sum(), '| Relatos:', relatos_brutos.duplicated().sum())
print('\nCampos ausentes - vendas:')
print(vendas_brutas.isna().sum().to_string())
print('\nCampos ausentes - relatos:')
print(relatos_brutos.isna().sum().to_string())

# %%
dup_vendas = vendas_brutas[vendas_brutas.duplicated(keep='first')].copy()
vendas = vendas_brutas.drop_duplicates(keep='first').copy()

SETORES = ['Bar Central', 'Bar Lagoa', 'Bar Palco Principal', 'Praça de Alimentação']
FAIXAS = ['16h - 18h', '18h - 20h', '20h - 22h', '22h - 00h']
MAPA_SETORES = {
    'bar central': 'Bar Central',
    'Bar Principal': 'Bar Palco Principal',
    'Praca de Alimentacao': 'Praça de Alimentação',
}
MAPA_FAIXAS = {
    '16:00-18:00': '16h - 18h', '18:00-20:00': '18h - 20h',
    '20:00-22:00': '20h - 22h', '22:00-00:00': '22h - 00h',
}

vendas['setor'] = vendas['setor'].str.strip().replace(MAPA_SETORES)
vendas['faixa_horaria'] = vendas['faixa_horaria'].str.strip().replace(MAPA_FAIXAS)
vendas['estoque_zerado'] = vendas['estoque_zerado'].str.strip().str.capitalize()

print('Registros antes:', len(vendas_brutas), '| Removidos:', len(dup_vendas), '| Depois:', len(vendas))
print('\nSetores:')
print(vendas['setor'].value_counts().to_string())
print('\nFaixas:')
print(vendas['faixa_horaria'].value_counts().to_string())
print('\nEstoque zerado:')
print(vendas['estoque_zerado'].value_counts().to_string())

# %%
vendas['valor_vendido'] = (
    vendas['valor_vendido'].str.strip()
    .str.replace('R$', '', regex=False)
    .str.strip()
    .str.replace('.', '', regex=False)
    .str.replace(',', '.', regex=False)
    .pipe(pd.to_numeric, errors='raise')
)
vendas['data'] = pd.to_datetime(vendas['data'], format='%Y-%m-%d', errors='raise')
vendas['horario'] = pd.to_datetime(vendas['horario'], format='%H:%M:%S', errors='raise').dt.strftime('%H:%M')
for coluna in ['caixas_abertos', 'qtd_vendas', 'transacoes_recusadas']:
    vendas[coluna] = pd.to_numeric(vendas[coluna], errors='raise').astype('Int64')

faltantes = vendas[vendas['qtd_vendas'].isna()].copy()
print('Quantidades ausentes preservadas:', len(faltantes))
print(faltantes[['data', 'setor', 'horario', 'valor_vendido']].to_string(index=False))
print('\nTipos:')
print(vendas.dtypes.to_string())

# %%
DATAS_EVENTO = pd.to_datetime(['2026-11-14', '2026-11-15'])

def faixa_por_hora(horas):
    return pd.cut(horas, bins=[16,18,20,22,24], right=False, labels=FAIXAS).astype('string')

horas_vendas = pd.to_datetime(vendas['horario'], format='%H:%M').dt.hour
assert vendas['faixa_horaria'].eq(faixa_por_hora(horas_vendas)).all(), 'Faixas inconsistentes'
assert set(vendas['setor']) == set(SETORES), 'Setores inválidos'
assert set(vendas['faixa_horaria']) == set(FAIXAS), 'Faixas inválidas'
assert set(vendas['estoque_zerado']) == {'Sim', 'Não'}, 'Estoque zerado inválido'
assert vendas['data'].isin(DATAS_EVENTO).all(), 'Data fora do evento'
assert not vendas.duplicated(['data','setor','horario']).any(), 'Chave de venda duplicada'
assert vendas.drop(columns='qtd_vendas').notna().all().all(), 'Campo obrigatório ausente'
assert (vendas[['valor_vendido', 'caixas_abertos', 'qtd_vendas', 'transacoes_recusadas']].stack() >= 0).all()
grade = vendas.groupby(['data','setor','faixa_horaria']).size()
assert len(grade) == 32 and grade.eq(4).all(), 'Grade de vendas incompleta'
print('Chaves, categorias, valores, horário e grade do evento: OK')

# %%
dup_relatos = relatos_brutos[relatos_brutos.duplicated(keep='first')].copy()
relatos = relatos_brutos.drop_duplicates(keep='first').reset_index(drop=True).copy()
relatos.insert(0, 'id_relato', [f'REL-{i:03d}' for i in range(1, len(relatos)+1)])
for coluna in ['autor','local','tag','comentario']:
    relatos[coluna] = relatos[coluna].astype('string').str.strip()
relatos['local'] = relatos['local'].replace(MAPA_SETORES)
relatos['tag'] = relatos['tag'].str.capitalize()

print('Relatos brutos:', len(relatos_brutos))
print('Duplicatas removidas:', len(dup_relatos))
print('Relatos únicos:', len(relatos))

# %%
relatos['data_hora'] = pd.to_datetime(relatos['data_hora'], format='%d/%m/%Y às %H:%M', errors='raise')
relatos['estrelas'] = pd.to_numeric(relatos['estrelas'], errors='raise').astype('Int64')
relatos['hora'] = relatos['data_hora'].dt.hour
relatos['faixa_horaria'] = faixa_por_hora(relatos['hora'])

TAGS_PROBLEMA = ['Fila', 'Estoque', 'Pagamento']
TAGS_VALIDAS = TAGS_PROBLEMA + ['Elogio', 'Outro']
assert relatos.notna().all().all(), 'Relato com campo ausente ou horário fora da faixa'
assert relatos['id_relato'].is_unique
assert relatos['data_hora'].dt.normalize().isin(DATAS_EVENTO).all(), 'Relato fora das datas do evento'
assert relatos['estrelas'].between(1,5).all(), 'Estrelas fora da escala'
assert relatos['tag'].isin(TAGS_VALIDAS).all(), 'Tag desconhecida'

print('Relatos por categoria:')
print(relatos['tag'].value_counts().to_string())
print('\nRelatos por faixa:')
print(relatos['faixa_horaria'].value_counts().reindex(FAIXAS).to_string())

# %%
problemas_todos = relatos[relatos['tag'].isin(TAGS_PROBLEMA)].copy()
problemas = problemas_todos[problemas_todos['local'].isin(SETORES)].rename(columns={'local':'setor'}).copy()
print('Problemas nos quatro pontos de venda:', len(problemas))
print('Problemas fora dos pontos de venda:', len(problemas_todos)-len(problemas))
print('Elogios e outros preservados na base completa:', len(relatos)-len(problemas_todos))

# %%
def cents(valor):
    return int(round(valor * 100))

bar_central = vendas.loc[(vendas['setor']=='Bar Central') & (vendas['faixa_horaria']=='16h - 18h'), 'valor_vendido'].sum()
controles = [
    ('Vendas antes da limpeza', 134, len(vendas_brutas)),
    ('Duplicatas de vendas removidas', 6, len(dup_vendas)),
    ('Vendas após limpeza', 128, len(vendas)),
    ('Setores distintos', 4, vendas['setor'].nunique()),
    ('Faixas distintas', 4, vendas['faixa_horaria'].nunique()),
    ('Valor vendido (R$)', 225993.47, round(vendas['valor_vendido'].sum(),2)),
    ('Transações recusadas', 339, int(vendas['transacoes_recusadas'].sum())),
    ('Bar Central, 16h - 18h (R$)', 5665.44, round(bar_central,2)),
    ('Relatos únicos', 49, len(relatos)),
    ('Relatos de problema', 39, len(problemas_todos)),
]
conferencia = pd.DataFrame(controles, columns=['indicador','esperado','obtido'])
conferencia['status'] = conferencia['esperado'].eq(conferencia['obtido']).map({True:'OK', False:'DIVERGÊNCIA'})
print(conferencia.to_string(index=False))
assert conferencia['status'].eq('OK').all(), 'Um ou mais controles divergiram'

# %%
# Ordem de colunas do contrato do desafio.
relatos = relatos[['id_relato','autor','data_hora','estrelas','local','tag','comentario','hora','faixa_horaria']]
problemas = problemas[['id_relato','autor','data_hora','estrelas','setor','tag','comentario','hora','faixa_horaria']]
vendas.to_csv(DADOS/'vendas_tratada.csv', index=False, encoding='utf-8-sig', date_format='%Y-%m-%d', float_format='%.2f')
relatos.to_csv(DADOS/'relatos_tratados.csv', index=False, encoding='utf-8-sig', date_format='%Y-%m-%d %H:%M:%S')
# A base relatos.csv é a exportação da aba Relatos do modelo do squad.
# Preservá-la como fonte de referência, sem sobrescrevê-la.
relatos_exportados = pd.read_csv(DADOS/'relatos.csv', encoding='utf-8-sig', parse_dates=['data_hora'])
pd.testing.assert_frame_equal(relatos.reset_index(drop=True), relatos_exportados, check_dtype=False)
print('Exportação da aba Relatos reconciliada com o tratamento: 49 registros.')
problemas.to_csv(DADOS/'relatos_problemas.csv', index=False, encoding='utf-8-sig', date_format='%Y-%m-%d %H:%M:%S')
dup_vendas.to_csv(AUDITORIA/'vendas_duplicadas.csv', index=False, encoding='utf-8-sig')
dup_relatos.to_csv(AUDITORIA/'relatos_duplicados.csv', index=False, encoding='utf-8-sig')
faltantes.to_csv(AUDITORIA/'vendas_qtd_ausente.csv', index=False, encoding='utf-8-sig', date_format='%Y-%m-%d', float_format='%.2f')
conferencia.to_csv(AUDITORIA/'conferencia.csv', index=False, encoding='utf-8-sig')

# Reabrir os arquivos exportados para validar a entrega.
v_check = pd.read_csv(DADOS/'vendas_tratada.csv')
r_check = pd.read_csv(DADOS/'relatos_tratados.csv')
p_check = pd.read_csv(DADOS/'relatos_problemas.csv')
assert len(v_check) == 128 and cents(v_check['valor_vendido'].sum()) == 22599347
assert len(r_check) == 49 and r_check['id_relato'].is_unique
assert len(p_check) == 39 and p_check['setor'].isin(SETORES).all()
assert v_check['qtd_vendas'].isna().sum() == 6
print('Exportação e releitura: OK')
print('Entregues: vendas_tratada.csv, relatos_tratados.csv, relatos_problemas.csv')

# %%
CHAVES = ['setor', 'faixa_horaria']
grade_completa = pd.MultiIndex.from_product([SETORES, FAIXAS], names=CHAVES).to_frame(index=False)

vendas_agr = vendas.groupby(CHAVES, as_index=False).agg(
    valor_vendido=('valor_vendido','sum'),
    transacoes_recusadas=('transacoes_recusadas','sum'))
reclamacoes_agr = problemas.groupby(CHAVES, as_index=False).agg(
    relatos_problema=('id_relato','count'),
    relatos_estoque=('tag',lambda s: (s == 'Estoque').sum()))
estrelas_agr = (relatos[relatos['local'].isin(SETORES)]
    .rename(columns={'local':'setor'})
    .groupby(CHAVES, as_index=False)
    .agg(media_estrelas=('estrelas','mean')))

cruzamento = (grade_completa
    .merge(vendas_agr, on=CHAVES, how='left', validate='one_to_one')
    .merge(reclamacoes_agr, on=CHAVES, how='left', validate='one_to_one')
    .merge(estrelas_agr, on=CHAVES, how='left', validate='one_to_one'))
for coluna in ['relatos_problema','relatos_estoque']:
    cruzamento[coluna] = cruzamento[coluna].fillna(0).astype(int)

cruzamento['valor_vendido'] = cruzamento['valor_vendido'].round(2)
cruzamento['venda_faixa_anterior'] = cruzamento.groupby('setor', sort=False)['valor_vendido'].shift(1)
denominador = cruzamento['venda_faixa_anterior'].where(cruzamento['venda_faixa_anterior'] != 0)
cruzamento['variacao'] = (cruzamento['valor_vendido'] - denominador) / denominador

assert len(cruzamento) == 16 and not cruzamento.duplicated(CHAVES).any()
assert cents(cruzamento['valor_vendido'].sum()) == 22599347
assert cruzamento['transacoes_recusadas'].sum() == 339
assert cruzamento['relatos_problema'].sum() == 39
assert cruzamento['relatos_estoque'].sum() == 12
assert cruzamento.groupby('setor')['variacao'].apply(lambda s: pd.isna(s.iloc[0])).all()
cruzamento.to_csv(DADOS/'cruzamento.csv', index=False, encoding='utf-8-sig')
print(cruzamento.to_string(index=False, float_format=lambda f: f'{f:.4f}'))

# %%
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

IMAGENS = RAIZ / 'imagens'
IMAGENS.mkdir(exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=0.95)

def matriz(campo):
    return cruzamento.pivot(index='setor', columns='faixa_horaria', values=campo).reindex(index=SETORES, columns=FAIXAS)

def brl(valor):
    return ('R$ ' + f'{valor:,.2f}').replace(',', '_').replace('.', ',').replace('_', '.')

def salvar(fig, nome):
    fig.savefig(IMAGENS/nome, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)

# Mapa de calor de faturamento
mv = matriz('valor_vendido')
fig, ax = plt.subplots(figsize=(10.4,4.5))
rotulos = mv.map(brl).to_numpy() if hasattr(mv,'map') else mv.applymap(brl).to_numpy()
sns.heatmap(mv, annot=rotulos, fmt='', cmap='Blues', linewidths=1, cbar_kws={'label':'Faturamento (R$)'}, ax=ax)
ax.set(title='Faturamento por setor e faixa horária', xlabel='Faixa horária', ylabel='')
ax.tick_params(axis='y', rotation=0)
fig.tight_layout()
salvar(fig,'mapa_vendas.png')

# Mapa de calor de reclamações
mr = matriz('relatos_problema')
fig, ax = plt.subplots(figsize=(10.4,4.5))
sns.heatmap(mr, annot=True, fmt='d', cmap='Reds', vmin=0, linewidths=1, cbar_kws={'label':'Relatos de problemas'}, ax=ax)
ax.set(title='Relatos de problemas por setor e faixa horária', xlabel='Faixa horária', ylabel='')
ax.tick_params(axis='y', rotation=0)
fig.tight_layout()
salvar(fig,'mapa_relatos.png')

# Evolução do faturamento: quatro linhas comparáveis
fig, ax = plt.subplots(figsize=(10.4,5))
cores = ['#2563EB','#0D9488','#64748B','#DC2626']
for setor, cor in zip(SETORES,cores):
    ax.plot(FAIXAS,mv.loc[setor],marker='o',linewidth=2.5,label=setor,color=cor)
ax.set(title='Faturamento por faixa horária', xlabel='Faixa horária', ylabel='Faturamento (R$)')
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p: brl(x).split(',')[0]))
ax.set_ylim(bottom=0)
ax.legend(loc='upper center',bbox_to_anchor=(0.5,-0.18),ncol=2,frameon=False)
fig.tight_layout()
salvar(fig,'vendas_por_faixa.png')

# Motivos por local
motivos = pd.crosstab(problemas['setor'], problemas['tag']).reindex(index=SETORES, columns=TAGS_PROBLEMA, fill_value=0)
fig, ax = plt.subplots(figsize=(10.4,4.8))
motivos.plot.bar(stacked=True,color=['#D97706','#7C3AED','#0D9488'],ax=ax,width=.60)
ax.set(title='Motivos das reclamações por setor',xlabel='',ylabel='Quantidade de relatos')
ax.tick_params(axis='x',rotation=0)
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.15),ncol=3,frameon=False)
fig.tight_layout()
salvar(fig,'motivos_por_local.png')

# Variação percentual (sem primeira faixa, sem comparação)
mc = matriz('variacao') * 100
fig, ax = plt.subplots(figsize=(10.4,4.5))
sns.heatmap(mc,annot=True,fmt='.1f',center=0,cmap='RdYlGn',linewidths=1,mask=mc.isna(),cbar_kws={'label':'Variação (%)'},ax=ax)
ax.set(title='Variação do faturamento em relação à faixa anterior',xlabel='Faixa horária',ylabel='')
ax.tick_params(axis='y',rotation=0)
fig.tight_layout()
salvar(fig,'mapa_variacao.png')

print('Cinco visualizações exportadas para imagens/.')

# %%
candidatos = cruzamento.loc[(cruzamento['variacao'] < 0) & (cruzamento['relatos_problema'] > 0)]
candidatos = candidatos.sort_values(['relatos_problema','variacao'],ascending=[False,True],kind='stable')
assert not candidatos.empty, 'Não há ponto crítico segundo o critério.'
critico = candidatos.iloc[0]
setor_critico, faixa_critica = critico['setor'],critico['faixa_horaria']
relatos_criticos = problemas[(problemas['setor']==setor_critico)&(problemas['faixa_horaria']==faixa_critica)]
motivos_criticos = relatos_criticos['tag'].value_counts()
principal_motivo = motivos_criticos.index[0]
diferenca = critico['valor_vendido'] - critico['venda_faixa_anterior']
print(candidatos[['setor','faixa_horaria','relatos_problema','variacao']].to_string(index=False))
print('\nPonto crítico:',setor_critico,faixa_critica)
print('Motivos:\n'+motivos_criticos.to_string())
print('Variação:',f'{critico["variacao"]:.2%}', '| Diferença:',brl(abs(diferenca)))

# %%
indice_faixa = FAIXAS.index(faixa_critica)
faixa_anterior = FAIXAS[indice_faixa-1]
detalhe = vendas[(vendas['setor']==setor_critico)&(vendas['faixa_horaria'].isin([faixa_anterior,faixa_critica]))].copy()
operacional = detalhe.groupby('faixa_horaria').agg(
    registros=('setor','size'),
    valor_vendido=('valor_vendido','sum'),
    transacoes_recusadas=('transacoes_recusadas','sum'),
    registros_estoque_zerado=('estoque_zerado',lambda s:(s=='Sim').sum()),
    caixas_min=('caixas_abertos','min'),
    caixas_max=('caixas_abertos','max'),
    qtd_vendas=('qtd_vendas',lambda s:s.sum(min_count=len(s)))
).reindex([faixa_anterior,faixa_critica])
operacional['valor_vendido'] = operacional['valor_vendido'].round(2)
operacional.to_csv(DADOS/'evidencias_operacionais.csv',encoding='utf-8-sig')
print(operacional.to_string())
print('\nPor dia e faixa:')
por_dia = detalhe.groupby(['data','faixa_horaria']).agg(
    valor_vendido=('valor_vendido','sum'),
    transacoes_recusadas=('transacoes_recusadas','sum'),
    registros_estoque_zerado=('estoque_zerado',lambda s:(s=='Sim').sum())
)
print(por_dia.to_string())

# %%
# Recomendações propostas para a entrega do squad (uma por linha na mesma célula).
recomendacoes = [
    '1) Estoque: na Praça de Alimentação, repor os itens de maior demanda antes das 20h e monitorar o estoque a cada 30 min entre 20h e 22h; houve estoque zerado em 8/8 registros e 4 relatos.',
    '2) Fila: na Praça de Alimentação, manter ao menos 6 caixas ativos das 20h às 22h, com equipe de apoio e fila organizada; houve 3 relatos de fila e o número de caixas caiu a 4.',
    '3) Pagamento: na Praça de Alimentação, testar Pix e cartões antes das 20h e ativar conexão/terminal de contingência entre 20h e 22h; recusas subiram de 9 para 58 e houve 3 relatos.'
]
resumo = pd.DataFrame([{
    'ponto_critico': f'{setor_critico}, {faixa_critica}',
    'principal_motivo': principal_motivo,
    'qtd_relatos_ponto_critico': int(critico['relatos_problema']),
    'variacao_vendas': float(critico['variacao']),
    'recomendacoes': '\n'.join(recomendacoes)
}])
resumo.to_csv(DADOS/'resumo.csv',index=False,encoding='utf-8-sig')

assert resumo.loc[0,'ponto_critico'] == 'Praça de Alimentação, 20h - 22h'
assert resumo.loc[0,'principal_motivo'] == 'Estoque'
assert resumo.loc[0,'qtd_relatos_ponto_critico'] == 10
assert round(resumo.loc[0,'variacao_vendas']*100,2) == -18.53
print(resumo.drop(columns='recomendacoes').to_string(index=False))
print('\n'+resumo.loc[0,'recomendacoes'])
print('\nFim da etapa de Ciência de Dados. A aba Resumo da planilha pode ser lida pela Automação.')
