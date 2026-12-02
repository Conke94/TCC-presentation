import sys, json, base64, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.signal import butter, sosfreqz
from pathlib import Path
res = np.load(sys.argv[1], allow_pickle=True).item(); A = Path(sys.argv[2])
cm = LinearSegmentedColormap.from_list('p', ['#FFFFFF', '#FCBC00', '#0A0A0A'])
VMIN, VMAX = 12.0, 36.0
NOMES = {'nothing':'nada','walk':'andar','rotation':'girar','jump':'pular','wave':'acenar','lie_down':'deitar','pick_up':'pegar objeto','sit_down':'sentar','stand_up':'levantar'}
meta = {}
for cid, r in res.items():
    m = np.abs(r["f"]) <= 80
    Pdb = 10*np.log10(r['P'][m] + 1e-12)
    fig = plt.figure(figsize=(3.44, 2.06), dpi=200); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.imshow(Pdb, aspect='auto', origin='lower', cmap=cm, vmin=VMIN, vmax=VMAX, interpolation='bilinear')
    fig.savefig(A / 'img/espectrogramas' / f'{cid}.png', dpi=200); plt.close(fig)
    meta[cid] = dict(atividade=NOMES[r['act']], f0=float(r['f'][m][0]), f1=float(r['f'][m][-1]), t0=float(r['t'][0]), t1=float(r['t'][-1]), max_db=round(float(Pdb.max()), 1))
# barra de cores
fig = plt.figure(figsize=(0.3, 2.06), dpi=200); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
ax.imshow(np.linspace(0, 1, 256)[:, None], aspect='auto', origin='lower', cmap=cm); fig.savefig(A / 'img/espectrogramas/barra.png', dpi=200); plt.close(fig)
(A / 'dados/espectrogramas.js').write_text('// Gerado a partir das gravações reais da sessão 91 (WiMANS, 5 GHz). Escala de cores comum: %g a %g dB.\nwindow.ESPECTROGRAMAS = %s;\n' % (VMIN, VMAX, json.dumps(dict(vmin=VMIN, vmax=VMAX, clips=meta), ensure_ascii=False)), encoding='utf-8')

# STFT da 1a componente (andar, act_91_2)
w = res['act_91_2']; m = np.abs(w['f1']) <= 100
Pdb = 10*np.log10(w['P1'][m] + 1e-12); lo, hi = Pdb.max() - 32, Pdb.max()
q = np.clip((Pdb - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)      # (nf, nt)
sig = w['pc1'] / np.abs(w['pc1']).max()
stft = dict(fs=250, janela_s=0.256, passo_s=0.016, nfft=128, f=[round(float(x), 2) for x in w['f1'][m]], t=[round(float(x), 3) for x in w['t1']],
            nf=int(q.shape[0]), nt=int(q.shape[1]), db_min=round(float(lo), 1), db_max=round(float(hi), 1),
            espectro_b64=base64.b64encode(q.T.copy().tobytes()).decode(),   # coluna por coluna (tempo), cada uma com nf valores
            re=[round(float(x), 3) for x in sig.real], im=[round(float(x), 3) for x in sig.imag])
(A / 'dados/stft_andar.js').write_text('// Gravação real act_91_2 (andar, sessão 91): 1ª componente principal dos 270 fluxos após o pré-processamento do TCC.\nwindow.STFT_ANDAR = %s;\n' % json.dumps(stft), encoding='utf-8')

# PSD na grade de 1 kHz antes do passa-faixa, dobrada em |f|, normalizada pelo ruído (150-300 Hz)
fw = res['act_91_1']['fw']
def fold(P):
    pos = fw >= 0; f = fw[pos]; Pp = P[pos].copy(); neg = P[fw < 0][::-1]; n = min(len(neg), len(Pp)-1); Pp[1:n+1] += neg[:n]; return f, Pp
fg = np.unique(np.round(np.geomspace(1.0, 500, 140), 6))
sos = butter(4, [2, 100], btype='bandpass', fs=1000, output='sos'); _, hz = sosfreqz(sos, worN=fg, fs=1000)
out = dict(f=[round(float(x), 3) for x in fg], filtro_db=[round(float(x), 2) for x in 20*np.log10(np.abs(hz)**2 + 1e-12)], curvas={})
for cid in ['act_91_2', 'act_91_13', 'act_91_1']:
    f, P = fold(res[cid]['Pw']); ref = np.median(P[(f >= 150) & (f <= 300)])
    Pi = np.interp(fg, f[1:], P[1:]); 
    # leve suavização em log-frequência
    k = np.ones(3) / 3; Pi = np.convolve(np.pad(Pi, 1, mode='edge'), k, 'valid')
    out['curvas'][NOMES[res[cid]['act']]] = [round(float(x), 2) for x in 10*np.log10(Pi / ref)]
(A / 'dados/psd.js').write_text('// Densidade espectral real (sessão 91) na grade de 1 kHz, antes do passa-faixa; 0 dB = ruído médio entre 150 e 300 Hz.\n// filtro_db: resposta do Butterworth de 4ª ordem 2-100 Hz aplicado ida e volta (filtfilt).\nwindow.PSD = %s;\n' % json.dumps(out, ensure_ascii=False), encoding='utf-8')
print({k: v['max_db'] for k, v in sorted(meta.items(), key=lambda kv: int(kv[0].split('_')[-1]))})
print('psd max', {k: max(v) for k, v in out['curvas'].items()})
