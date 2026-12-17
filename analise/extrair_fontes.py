"""Converte os dois arquivos recebidos para CSV, sem limpar linhas."""
import argparse
import re
import subprocess
from pathlib import Path
import pandas as pd

def extrair_vendas(arquivo):
    return pd.read_excel(arquivo, dtype={'valor_vendido': str})

def extrair_relatos(arquivo):
    # O PDF foi exportado do Sheets. -layout preserva espaços e continuações.
    texto = subprocess.check_output(
        ['pdftotext', '-layout', str(arquivo), '-'], text=True, encoding='utf-8'
    )
    inicio = re.compile(
        r'(?m)^\s*(?P<autor>[^\n]+?)\s+(?P<data_hora>\d{2}/\d{2}/\d{4} às \d{2}:\d{2})'
        r'\s+(?P<estrelas>[1-5])\s+'
    )
    marcadores = list(inicio.finditer(texto))
    registros = []
    for i, m in enumerate(marcadores):
        fim = marcadores[i+1].start() if i+1 < len(marcadores) else len(texto)
        trecho = ' '.join(texto[m.end():fim].split())
        campos = re.fullmatch(r'(.+?)\s+(Fila|Estoque|Pagamento|Elogio|Outro)\s+(.+)', trecho)
        if not campos:
            raise ValueError(f'Não foi possível extrair o registro {i+1}: {trecho}')
        registros.append(dict(**m.groupdict(), local=campos[1], tag=campos[2], comentario=campos[3]))
    if not registros:
        raise ValueError('Nenhum relato reconhecido. Verifique o formato do PDF.')
    return pd.DataFrame(registros)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--vendas', type=Path, required=True)
    parser.add_argument('--relatos', type=Path, required=True)
    parser.add_argument('--destino', type=Path, default=Path(__file__).resolve().parents[1] / 'dados')
    args = parser.parse_args()
    args.destino.mkdir(parents=True, exist_ok=True)
    vendas, relatos = extrair_vendas(args.vendas), extrair_relatos(args.relatos)
    vendas.to_csv(args.destino/'vendas_original.csv', index=False, date_format='%Y-%m-%d', encoding='utf-8-sig')
    relatos.to_csv(args.destino/'relatos_original.csv', index=False, encoding='utf-8-sig')
    print(f'Exportados {len(vendas)} registros de vendas e {len(relatos)} relatos.')
