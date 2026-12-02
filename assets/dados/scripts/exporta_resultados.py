"""Gera assets/dados/resultados.js a partir das tabelas do pacote tcc-wimans.
Uso: python3 exporta_resultados.py <pasta fase2_agrupamento> <arquivo de saída .js>"""
import sys, csv, json
K, saida = sys.argv[1], sys.argv[2]
ORDEM = ['nothing', 'walk', 'rotation', 'jump', 'wave', 'lie_down', 'pick_up', 'sit_down', 'stand_up']
NOMES = ['sem movimento', 'caminhar', 'girar', 'pular', 'acenar', 'deitar', 'pegar objeto', 'sentar', 'levantar']
SALAS = {'classroom': 0, 'meeting_room': 1, 'empty_room': 2}
t = list(csv.DictReader(open(K + '/tsne/tsne_coordenadas.csv')))
tsne = {'x': [round(float(r['tsne_x']), 1) for r in t], 'y': [round(float(r['tsne_y']), 1) for r in t],
        'a': [ORDEM.index(r['ativ']) for r in t], 's': [int(r['sessao']) for r in t],
        'sala': [SALAS.get(r['ambiente'], -1) for r in t], 'g': [int(r['grupo_gmm_k9']) for r in t]}
v = {r['atividade']: r for r in csv.DictReader(open(K + '/tsne/tsne_vizinhanca.csv'))}
viz = [round(float(v[a]['vizinhos_iguais_19d']), 3) for a in ORDEM]
s = list(csv.DictReader(open(K + '/silhueta/silhueta_por_k.csv')))
sil = {c: [round(float(r[c]), 4) for r in s] for c in ['k', 'sil_ward', 'ari_ward', 'sil_kmeans', 'ari_kmeans']}
se = list(csv.DictReader(open(K + '/cp5_robustez/cp5_sementes.csv')))
sem = {'ari': [round(float(r['ARI']), 4) for r in se], 'nmi': [round(float(r['NMI']), 4) for r in se],
       'll': [round(float(r['log_verossimilhanca_media']), 4) for r in se]}
dados = {'atividades': NOMES, 'tsne': tsne, 'vizinhos': viz, 'silhueta': sil, 'sementes': sem}
with open(saida, 'w') as f:
    f.write('// Gerado por scripts/exporta_resultados.py a partir dos resultados do TCC (pacote tcc-wimans).\n')
    f.write('window.RESULTADOS = ' + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('ok', len(t))
