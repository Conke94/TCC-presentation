import sys, json
from pathlib import Path
comum = Path(sys.argv[1]); ann = sys.argv[2]; outdir = Path(sys.argv[3]); mats = sys.argv[4:]
sys.path.insert(0, str(comum))
import numpy as np, pandas as pd
from scipy.signal import welch, butter, sosfiltfilt, sosfreqz
import wimans_io, frontend as fe, features as ft
a = pd.read_csv(ann).set_index('label')
cfg = ft.FeatureConfig()
res = {}
for m in sorted(mats, key=lambda p: int(Path(p).stem.split('_')[-1])):
    clip_id = Path(m).stem
    rec = wimans_io.load_wimans_mat(m)
    c = fe.process_record(rec, 5.0, fe.FrontendConfig())
    X = c.x.astype(np.complex128)
    f, t, P, ev = ft._spectro(X, c.fs, cfg)
    # PC1 para a animação da STFT
    w, V = np.linalg.eigh(X.conj().T @ X / len(X)); pc1 = X @ V[:, -1]
    f1, t1, P1, _ = ft._spectro(X, c.fs, ft.FeatureConfig(n_pc=1))
    # PSD na grade de 1 kHz antes do passa-faixa (mesmos passos do front-end)
    csi = rec.csi.astype(np.complex128)
    h = csi.transpose(0, 3, 1, 2).reshape(csi.shape[0], 30, 9)
    u, frac, p0 = fe.static_directions(h)
    d = fe.ratio_mrc(h, u, 1e-3)
    bad = fe.flag_outliers(d, 6.0)
    tt, d = rec.t[~bad], d[~bad]
    d = d.transpose(0, 2, 1).reshape(len(d), -1)
    _, xu = fe.to_uniform(tt, d, 1000.0, 3.0); xu = xu - xu.mean(0, keepdims=True)
    fw, Pw = welch(xu, fs=1000.0, nperseg=512, axis=0, return_onesided=False)
    fw, Pw = np.fft.fftshift(fw), np.fft.fftshift(Pw.mean(1))
    res[clip_id] = dict(act=a.loc[clip_id, 'user_1_activity'], f=f, t=t, P=P, ev=ev, pc1=pc1, P1=P1, f1=f1, t1=t1, fw=fw, Pw=Pw)
    print(clip_id, res[clip_id]['act'], X.shape, P.shape, 'ev1-5 %.2f' % ev[:5].sum(), 'picos', c.n_outliers)
np.save(outdir / 'espectros.npy', res, allow_pickle=True)
