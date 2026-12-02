import sys, json, numpy as np
from pathlib import Path
comum = Path(sys.argv[1]); out = Path(sys.argv[2]); mats = sys.argv[3:]
sys.path.insert(0, str(comum))
from scipy.signal import welch, butter, sosfreqz
import wimans_io, frontend as fe
NOMES = {'act_91_2': 'andar', 'act_91_13': 'pular', 'act_91_1': 'nada'}
fg = np.unique(np.round(np.geomspace(0.6, 500, 150), 6))
sos = butter(4, [2, 100], btype='bandpass', fs=1000, output='sos'); _, hz = sosfreqz(sos, worN=fg, fs=1000)
res = dict(f=[round(float(x), 3) for x in fg], filtro_db=[round(float(x), 2) for x in 20*np.log10(np.abs(hz)**2 + 1e-12)], curvas={})
for m in mats:
    cid = Path(m).stem
    if cid not in NOMES: continue
    rec = wimans_io.load_wimans_mat(m)
    csi = rec.csi.astype(np.complex128); h = csi.transpose(0, 3, 1, 2).reshape(csi.shape[0], 30, 9)
    u, _, _ = fe.static_directions(h); d = fe.ratio_mrc(h, u, 1e-3)
    bad = fe.flag_outliers(d, 6.0); tt, d = rec.t[~bad], d[~bad]
    d = d.transpose(0, 2, 1).reshape(len(d), -1)
    _, xu = fe.to_uniform(tt, d, 1000.0, 3.0); xu = xu - xu.mean(0, keepdims=True)
    f, P = welch(xu, fs=1000.0, nperseg=2048, noverlap=1536, axis=0, return_onesided=False)
    P = P.mean(1); f = np.fft.fftshift(f); P = np.fft.fftshift(P)
    fa = np.abs(f); pos = f > 0
    # dobra +f e -f
    Pp = np.interp(fa[pos], fa[pos], P[pos]) + np.interp(fa[pos], -f[f < 0][::-1], P[f < 0][::-1])
    fp = fa[pos]
    ref = np.median(Pp[(fp >= 150) & (fp <= 300)])
    # média em bandas logarítmicas
    edges = np.geomspace(0.45, 520, 151)
    vals = []
    for a, b in zip(edges[:-1], edges[1:]):
        m_ = (fp >= a) & (fp < b)
        vals.append(np.mean(Pp[m_]) if m_.any() else np.nan)
    vals = np.array(vals); cent = np.sqrt(edges[:-1] * edges[1:])
    ok = ~np.isnan(vals)
    curve = np.interp(np.log(fg), np.log(cent[ok]), vals[ok])
    res['curvas'][NOMES[cid]] = [round(float(x), 2) for x in 10 * np.log10(curve / ref)]
    print(cid, 'min f resolvida', fp[1], 'max dB %.1f' % max(res['curvas'][NOMES[cid]]))
order = {k: res['curvas'][k] for k in ['andar', 'pular', 'nada']}
res['curvas'] = order
out.write_text('// Densidade espectral real (sessão 91) na grade de 1 kHz, antes do passa-faixa; 0 dB = ruído médio entre 150 e 300 Hz.\n// filtro_db: resposta do Butterworth de 4ª ordem 2-100 Hz aplicado ida e volta (filtfilt).\nwindow.PSD = %s;\n' % json.dumps(res, ensure_ascii=False), encoding='utf-8')
