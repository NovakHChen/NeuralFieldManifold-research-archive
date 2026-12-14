"""Reproducible helpers for the synthetic EEG and photometry tutorial.

The photometry generator is event driven. A geometric torus fit to it describes a
3-D point cloud; it is not a topology test. PINN predictions use observed input
windows and must not be described as autonomous forecasts.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import copy
import json

import numpy as np
import pandas as pd
from scipy import integrate, ndimage, signal, stats
import torch
from torch.utils.data import DataLoader, TensorDataset

import neuralfieldmanifold as nfm
from neuralfieldmanifold.models import AR, DeepLagField
from neuralfieldmanifold.training import LossWeights, TrainingConfig, train


@dataclass(frozen=True)
class RunConfig:
    duration_seconds: int = 600
    raw_fs: int = 200
    fs: int = 100
    seed: int = 42
    epochs: int = 80
    learning_rate: float = 1e-4
    smoothness_weight: float = 0.05
    sequence_samples: int = 200
    sequence_step: int = 100
    hidden_size: int = 32
    batch_size: int = 32
    geometry_max_points: int = 300
    analysis_seconds: int = 20
    analysis_step_seconds: int = 5
    max_order: int = 16

    @classmethod
    def smoke(cls) -> "RunConfig":
        return cls(duration_seconds=90, epochs=2, geometry_max_points=120,
                   analysis_seconds=10, analysis_step_seconds=5)


def generate_signals(cfg: RunConfig) -> dict:
    """Equal-length recordings with saved time-varying generating schedules."""
    rng_e = np.random.default_rng(cfg.seed)
    rng_p = np.random.default_rng(cfg.seed + 1)
    n = cfg.duration_seconds * cfg.raw_fs
    t = np.arange(n) / cfg.raw_fs
    progress = t / cfg.duration_seconds
    theta_hz = 5.5 + 3.0 * progress + 0.35 * np.sin(2 * np.pi * t / 90)
    beta_hz = 23.0 - 6.0 * progress + 0.8 * np.sin(2 * np.pi * t / 120)
    theta_amp = 1.0 + 0.35 * progress + 0.12 * np.sin(2 * np.pi * t / 70)
    beta_amp = 0.75 - 0.25 * progress + 0.10 * np.cos(2 * np.pi * t / 110)
    theta_phase = np.cumsum(2 * np.pi * theta_hz / cfg.raw_fs)
    beta_phase = np.cumsum(2 * np.pi * beta_hz / cfg.raw_fs)
    colored = signal.lfilter([1.0], [1.0, -0.92], rng_e.normal(size=n))
    colored /= np.std(colored)
    eeg = (theta_amp * np.sin(theta_phase) + beta_amp * np.sin(beta_phase)
           + 0.20 * colored + 0.08 * rng_e.normal(size=n)
           + 0.14 * np.sin(2 * np.pi * 60 * t))

    event_rate_hz = np.clip(0.25 + 0.45 * progress
                            + 0.12 * np.sin(2 * np.pi * 0.18 * t), 0.05, None)
    events = rng_p.random(n) < event_rate_hz / cfg.raw_fs
    event_amplitudes = events * rng_p.gamma(shape=2.0, scale=0.55, size=n)
    kt = np.arange(int(8 * cfg.raw_fs)) / cfg.raw_fs
    kernel = np.exp(-kt / 1.15) - np.exp(-kt / 0.10)
    kernel /= kernel.max()
    calcium = signal.fftconvolve(event_amplitudes, kernel, mode="full")[:n]
    bleach = 0.95 + 0.28 * np.exp(-t / 220) + 0.10 * np.exp(-t / 45)
    motion_impulses = (rng_p.random(n) < 0.012 / cfg.raw_fs) * rng_p.normal(0, 0.35, n)
    motion = signal.fftconvolve(motion_impulses, np.exp(-kt / 0.18), mode="full")[:n]
    photometry = bleach + 0.22 * calcium + motion + 0.012 * rng_p.normal(size=n)
    return dict(
        eeg_raw=eeg.astype(np.float32), photometry_raw=photometry.astype(np.float32),
        theta_hz=theta_hz.astype(np.float32), beta_hz=beta_hz.astype(np.float32),
        theta_amplitude=theta_amp.astype(np.float32),
        beta_amplitude=beta_amp.astype(np.float32),
        event_rate_hz=event_rate_hz.astype(np.float32),
        calcium_clean=(0.22 * calcium / bleach).astype(np.float32),
        event_samples=np.flatnonzero(events).astype(np.int32),
        bleach=bleach.astype(np.float32), raw_fs=np.asarray(cfg.raw_fs),
    )


def preprocess_signals(data: dict, cfg: RunConfig) -> dict:
    """Preserve EEG power and photometry event amplitude for later analyses."""
    eeg_result = nfm.preprocessing.process(
        data["eeg_raw"], sampling_rate_hz=cfg.raw_fs,
        config=nfm.preprocessing.PreprocessConfig(
            notch_hz=60, band_hz=(1.0, 45.0), output_rate_hz=cfg.fs,
            envelope_band_hz=None,
        ),
    )
    photo_result = nfm.preprocessing.process(
        data["photometry_raw"], sampling_rate_hz=cfg.raw_fs,
        config=nfm.preprocessing.PreprocessConfig(output_rate_hz=cfg.fs),
    )
    fluorescence = photo_result.signal
    # A robust lower envelope estimates fluorescence baseline without knowing
    # the generator's bleaching curve or event times.
    coarse = signal.resample_poly(fluorescence, 1, 5)
    coarse_fs = cfg.fs / 5
    q_window = max(3, int(30 * coarse_fs) | 1)
    baseline_coarse = ndimage.percentile_filter(coarse, percentile=15, size=q_window,
                                                 mode="nearest")
    baseline_coarse = ndimage.gaussian_filter1d(baseline_coarse, 2 * coarse_fs)
    baseline = np.interp(np.arange(len(fluorescence)) / cfg.fs,
                         np.arange(len(coarse)) / coarse_fs, baseline_coarse)
    dff = (fluorescence - baseline) / np.maximum(baseline, 1e-5)
    sos = signal.butter(4, 10, btype="low", fs=cfg.fs, output="sos")
    dff = signal.sosfiltfilt(sos, dff)
    eeg = np.asarray(eeg_result.signal, dtype=np.float32)
    photo = np.asarray(dff, dtype=np.float32)
    assert len(eeg) == len(photo) == cfg.duration_seconds * cfg.fs
    return dict(eeg=eeg, photometry=photo,
                photometry_baseline=baseline.astype(np.float32),
                photometry_dff=photo.copy())


def split_bounds(n: int) -> dict[str, tuple[int, int]]:
    return {"train": (0, int(0.6 * n)),
            "validation": (int(0.6 * n), int(0.8 * n)),
            "test": (int(0.8 * n), n)}


def standardize_from_train(x: np.ndarray, bounds: dict) -> tuple[np.ndarray, dict]:
    a, b = bounds["train"]
    mean, sd = float(np.mean(x[a:b])), float(np.std(x[a:b]))
    if not np.isfinite(sd) or sd <= 1e-8:
        raise ValueError("Training signal has negligible variance")
    return ((x - mean) / sd).astype(np.float32), dict(mean=mean, std=sd)


def choose_order(x: np.ndarray, max_order: int) -> tuple[int, pd.DataFrame]:
    if len(x) <= max_order + 1:
        raise ValueError("Training period is too short for the AR order sweep")
    rows = []
    n = len(x) - max_order
    for p in range(1, max_order + 1):
        fit = AR(order=p).fit(x)
        # Compare orders on the same response samples. Otherwise the changing
        # residual count biases the BIC values when prediction errors are small.
        residual = x[max_order:] - fit.predict(x)[max_order - p:]
        variance = np.mean(residual**2)
        rows.append(dict(order=p, aic=n * np.log(variance + 1e-12) + 2 * (p + 1),
                         bic=n * np.log(variance + 1e-12) + (p + 1) * np.log(n)))
    table = pd.DataFrame(rows)
    return int(table.loc[table.bic.idxmin(), "order"]), table


def mutual_information_curve(x: np.ndarray, max_tau: int, bins: int = 24) -> np.ndarray:
    # Fixed bin edges keep the scores comparable across candidate lags.
    lo, hi = np.quantile(x, [0.005, 0.995])
    edges = np.linspace(lo, hi, bins + 1)
    digitized = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, bins - 1)
    values = []
    for tau in range(1, max_tau + 1):
        counts = np.bincount(digitized[:-tau] * bins + digitized[tau:],
                             minlength=bins * bins).reshape(bins, bins)
        prob = counts / counts.sum()
        joint = prob.sum(axis=1, keepdims=True) * prob.sum(axis=0, keepdims=True)
        mask = prob > 0
        values.append(float(np.sum(prob[mask] * np.log(prob[mask] / joint[mask]))))
    return np.asarray(values)


def choose_tau(x: np.ndarray, fs: int) -> tuple[int, str, np.ndarray]:
    max_tau = min(int(1.5 * fs), len(x) // 10)
    # Subsample only for computation, never to change the lag's units.
    sample = x[:min(len(x), 30000)]
    mi = mutual_information_curve(sample, max_tau)
    minima = signal.argrelextrema(mi, np.less, order=2)[0]
    minima = minima[minima >= 1]
    if len(minima):
        return int(minima[0] + 1), "first AMI minimum", mi
    centered = sample - sample.mean()
    ac = signal.correlate(centered, centered, mode="full", method="fft")[len(sample)-1:]
    ac /= max(ac[0], 1e-12)
    crossing = np.flatnonzero(ac[1:max_tau + 1] <= np.exp(-1))
    tau = int(crossing[0] + 1) if len(crossing) else max(1, fs // 4)
    return tau, "ACF 1/e fallback", mi


def event_peaks(x: np.ndarray, fs: int, train_std: float | None = None) -> np.ndarray:
    prominence = 0.55 * (np.std(x) if train_std is None else train_std)
    return signal.find_peaks(x, prominence=prominence,
                             distance=max(1, int(0.30 * fs)))[0]


def cloud(x: np.ndarray, tau: int, max_points: int) -> np.ndarray:
    points = nfm.embedding.delay(x, dimension=3, tau_samples=tau)
    if len(points) > max_points:
        points = points[np.linspace(0, len(points) - 1, max_points, dtype=int)]
    return points


def choose_geometry_window(x: np.ndarray, modality: str, tau: int,
                           cfg: RunConfig) -> tuple[int, pd.DataFrame]:
    choices = (2, 4, 8) if modality == "eeg" else (5, 10, 20)
    choices = [sec for sec in choices if sec * cfg.fs > 2 * tau + 10
               and sec * cfg.fs <= len(x) // 3]
    if not choices:
        raise ValueError("Trace is too short for geometry window selection")
    if modality == "eeg":
        psd = nfm.spectral.welch(x, sampling_rate_hz=cfg.fs,
                                 frequency_range_hz=(4, 10))
        theta_peak = float(psd.frequencies_hz[np.argmax(psd.density)])
    else:
        peaks = event_peaks(x, cfg.fs)
    rng = np.random.default_rng(cfg.seed + (200 if modality == "eeg" else 300))
    rows = []
    for sec in choices:
        length = sec * cfg.fs
        starts = np.linspace(0, len(x) - length, 3, dtype=int)
        coverages, instabilities = [], []
        for start in starts:
            segment = x[start:start + length]
            if modality == "eeg":
                coverages.append(sec * theta_peak >= 8)
            else:
                coverages.append(np.sum((peaks >= start) & (peaks < start + length)) >= 3)
            pts = cloud(segment, tau, min(cfg.geometry_max_points, 180))
            try:
                base = nfm.geometry.fit_torus(pts)
                ref = np.r_[base.major_radii, base.tube_radius]
                boot_scores = []
                for _ in range(2):
                    idx = np.sort(rng.choice(len(pts), size=max(30, int(0.8 * len(pts))),
                                             replace=False))
                    fit = nfm.geometry.fit_torus(pts[idx])
                    radii = np.r_[fit.major_radii, fit.tube_radius]
                    boot_scores.append(np.median(np.abs(radii - ref) /
                                                 np.maximum(np.abs(ref), 0.05)))
                instabilities.append(float(np.median(boot_scores)))
            except (ValueError, FloatingPointError, RuntimeError):
                instabilities.append(np.inf)
        rows.append(dict(window_seconds=sec, coverage_fraction=np.mean(coverages),
                         instability=np.median(instabilities)))
    table = pd.DataFrame(rows)
    qualifying = table[(table.coverage_fraction >= 2 / 3) &
                       np.isfinite(table.instability)]
    if qualifying.empty:
        qualifying = table[np.isfinite(table.instability)]
    if qualifying.empty:
        return int(max(choices)), table
    best = qualifying.instability.min()
    stable = qualifying[qualifying.instability <= 1.1 * best + 0.02]
    return int(stable.window_seconds.min()), table


def geometry_by_window(x: np.ndarray, modality: str, tau: int,
                       window_seconds: int, cfg: RunConfig) -> pd.DataFrame:
    length = window_seconds * cfg.fs
    rows = []
    previous_n, previous_u = None, None
    for start in range(0, len(x) - length + 1, length):
        row = dict(modality=modality, start_sample=start,
                   start_seconds=start / cfg.fs, end_seconds=(start + length) / cfg.fs,
                   center_seconds=(start + length / 2) / cfg.fs,
                   R1=np.nan, R2=np.nan, tube_radius=np.nan,
                   nx=np.nan, ny=np.nan, nz=np.nan,
                   ux=np.nan, uy=np.nan, uz=np.nan,
                   vx=np.nan, vy=np.nan, vz=np.nan, fit_success=False)
        try:
            fit = nfm.geometry.fit_torus(cloud(x[start:start + length], tau,
                                                 cfg.geometry_max_points))
            normal = np.asarray(fit.normal).copy()
            u = np.asarray(fit.u_axis).copy()
            if previous_n is not None and normal @ previous_n < 0:
                normal *= -1
            if previous_u is not None and u @ previous_u < 0:
                u *= -1
            v = np.cross(normal, u)
            v /= np.linalg.norm(v)
            previous_n, previous_u = normal, u
            row.update(R1=fit.major_radii[0], R2=fit.major_radii[1],
                       tube_radius=fit.tube_radius,
                       **dict(zip(("nx", "ny", "nz", "ux", "uy", "uz", "vx", "vy", "vz"),
                                  np.r_[normal, u, v])), fit_success=bool(fit.success))
        except (ValueError, FloatingPointError, RuntimeError):
            pass
        rows.append(row)
    return pd.DataFrame(rows)


def model_windows(x: np.ndarray, bounds: tuple[int, int], cfg: RunConfig):
    start, end = bounds
    # Keep a full sequence-length gap at split boundaries by never crossing them.
    starts = np.arange(start, end - cfg.sequence_samples + 1,
                       cfg.sequence_step, dtype=int)
    if len(starts) == 0:
        raise ValueError("A split is shorter than one model sequence")
    last = end - cfg.sequence_samples
    if starts[-1] != last:
        starts = np.r_[starts, last]
    return np.stack([x[s:s + cfg.sequence_samples] for s in starts]), starts


def fit_pinn(x: np.ndarray, p: int, bounds: dict, cfg: RunConfig,
             checkpoint: Path) -> tuple[DeepLagField, list]:
    torch.manual_seed(cfg.seed + p)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = DeepLagField(sequence_length=cfg.sequence_samples, orders=(p,),
                         hidden_size=cfg.hidden_size)
    # Start at the training-only classical AR solution. The network then learns
    # time-varying departures; random coefficients make a high-order AR model
    # unnecessarily hard to optimize and reconstruct poorly at first.
    initial_ar = AR(order=p).fit(x[slice(*bounds["train"])])
    with torch.no_grad():
        final_layer = model.dynamics_block[-1]
        final_layer.weight.zero_()
        final_layer.bias.copy_(torch.from_numpy(
            np.tile(initial_ar.coefficients, cfg.sequence_samples).astype(np.float32)))
    def loader(name, shuffle):
        windows, _ = model_windows(x, bounds[name], cfg)
        labels = np.full(len(windows), p, dtype=np.int64)
        return DataLoader(TensorDataset(torch.from_numpy(windows),
                                        torch.from_numpy(labels)),
                          batch_size=cfg.batch_size, shuffle=shuffle)
    best = dict(loss=np.inf, state=None)
    def callback(record):
        value = record["validation"]["total"]
        if value < best["loss"]:
            best["loss"] = value
            best["state"] = copy.deepcopy({key: value.detach().cpu()
                                          for key, value in model.state_dict().items()})
    history = train(model, loader("train", True), validation_loader=loader("validation", False),
                    device=device,
                    config=TrainingConfig(epochs=cfg.epochs, learning_rate=cfg.learning_rate,
                                          weights=LossWeights(reconstruction=1.0,
                                                              smoothness=cfg.smoothness_weight,
                                                              order_classification=0.0,
                                                              energy=0.0,
                                                              order_penalty=0.0)),
                    callback=callback)
    model.load_state_dict(best["state"])
    model.eval().cpu()
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    model.save(checkpoint)
    loaded = DeepLagField.load(checkpoint)
    probe, _ = model_windows(x, bounds["validation"], cfg)
    with torch.no_grad():
        a = model(torch.from_numpy(probe[:1])).prediction
        b = loaded(torch.from_numpy(probe[:1])).prediction
    if not torch.allclose(a, b, atol=0, rtol=0):
        raise AssertionError("Checkpoint reload changed PINN predictions")
    return loaded, history


def reconstruct_all(x: np.ndarray, model: DeepLagField, bounds: dict,
                    cfg: RunConfig) -> tuple[np.ndarray, np.ndarray]:
    n, p = len(x), model.max_order
    predictions = np.zeros(n, dtype=np.float64)
    coeffs = np.zeros((n, p), dtype=np.float64)
    counts = np.zeros(n, dtype=np.int32)
    model.eval()
    with torch.no_grad():
        for limits in bounds.values():
            windows, starts = model_windows(x, limits, cfg)
            for offset in range(0, len(windows), cfg.batch_size):
                batch = torch.from_numpy(windows[offset:offset + cfg.batch_size])
                output = model(batch, sample_order=False)
                pred = output.prediction.numpy()
                ar = output.coefficients.numpy()
                for j, start in enumerate(starts[offset:offset + cfg.batch_size]):
                    sl = slice(start + p, start + cfg.sequence_samples)
                    predictions[sl] += pred[j, p:]
                    coeffs[sl] += ar[j, p:]
                    counts[sl] += 1
    valid = counts > 0
    predictions[valid] /= counts[valid]
    coeffs[valid] /= counts[valid, None]
    predictions[~valid] = np.nan
    coeffs[~valid] = np.nan
    return predictions.astype(np.float32), coeffs.astype(np.float32)


def reconstruction_metrics(truth: np.ndarray, pred: np.ndarray) -> dict:
    valid = np.isfinite(pred)
    y, z = truth[valid], pred[valid]
    mse = float(np.mean((y - z) ** 2))
    nmse = mse / float(np.var(y))
    return dict(n=len(y), mse=mse, nmse=nmse, r2=1 - nmse,
                correlation=float(np.corrcoef(y, z)[0, 1]))


def ar_baseline(x: np.ndarray, p: int, bounds: dict) -> np.ndarray:
    a, b = bounds["train"]
    fit = AR(order=p).fit(x[a:b])
    out = np.full(len(x), np.nan, dtype=np.float32)
    for start, end in bounds.values():
        out[start+p:end] = fit.predict(x[start:end])
    return out


def _band_metrics(power, band):
    f, d = power.frequencies_hz, power.density
    mask = (f >= band[0]) & (f <= band[1])
    if mask.sum() < 2:
        return np.nan, np.nan, False
    density = d[mask]
    freqs = f[mask]
    peak = int(np.argmax(density))
    distinct = density[peak] >= 2 * (np.median(density) + 1e-12)
    return float(integrate.trapezoid(density, freqs)), float(freqs[peak]), bool(distinct)


def pole_summary(coefficients: np.ndarray, fs: int) -> dict:
    if not np.isfinite(coefficients).all():
        return dict(pole_frequency_hz=np.nan, decay_seconds=np.nan,
                    oscillatory=False, stable=False, pole_radius=np.nan)
    roots = np.roots(np.r_[1.0, -coefficients])
    if not len(roots):
        return dict(pole_frequency_hz=np.nan, decay_seconds=np.nan,
                    oscillatory=False, stable=False, pole_radius=np.nan)
    stable = bool(np.all(np.abs(roots) < 1 - 1e-6))
    dominant = roots[np.argmax(np.abs(roots))]
    oscillatory = bool(abs(np.imag(dominant)) > 1e-5)
    radius = float(abs(dominant))
    decay = float(-1 / (fs * np.log(radius))) if 0 < radius < 1 else np.nan
    return dict(pole_frequency_hz=float(abs(np.angle(dominant)) * fs / (2 * np.pi))
                if oscillatory else 0.0,
                decay_seconds=decay, oscillatory=oscillatory,
                stable=stable, pole_radius=radius)


def analysis_windows(x: np.ndarray, raw: np.ndarray, coeffs: np.ndarray | None,
                     modality: str, bounds: dict, schedules: dict,
                     cfg: RunConfig) -> pd.DataFrame:
    length = cfg.analysis_seconds * cfg.fs
    step = cfg.analysis_step_seconds * cfg.fs
    rows = []
    train_sd = np.std(raw[:bounds["train"][1]])
    event_indices = event_peaks(raw, cfg.fs, train_sd) if modality == "photometry" else None
    for split, (lo, hi) in bounds.items():
        for start in range(lo, hi - length + 1, step):
            end = start + length
            row = dict(modality=modality, split=split, start_sample=start,
                       center_seconds=(start + length / 2) / cfg.fs)
            if coeffs is not None:
                # Float32 variance loses precision when high-order AR terms
                # nearly cancel; summarize paths in float64.
                c = np.asarray(coeffs[start:end], dtype=np.float64)
                if np.isfinite(c).mean() < 0.8:
                    continue
                median = np.nanmedian(c, axis=0)
                row["coefficient_variation"] = float(np.nanmedian(np.nanstd(c, axis=0)))
                for k, value in enumerate(median, 1):
                    row[f"a{k}"] = float(value)
            psd = nfm.spectral.welch(raw[start:end], sampling_rate_hz=cfg.fs,
                                     n_fft=4096, overlap_samples=1024)
            if modality == "eeg":
                for label, band in (("theta", (4, 10)), ("beta", (13, 30))):
                    power, peak, distinct = _band_metrics(psd, band)
                    row[f"{label}_log_power"] = float(np.log10(power + 1e-12))
                    row[f"{label}_peak_hz"] = peak if distinct else np.nan
                row["true_theta_hz"] = float(np.mean(schedules["theta_hz"][start:end]))
                row["true_beta_hz"] = float(np.mean(schedules["beta_hz"][start:end]))
                row["true_theta_power"] = float(np.mean(schedules["theta_amplitude"][start:end]**2))
                row["true_beta_power"] = float(np.mean(schedules["beta_amplitude"][start:end]**2))
            else:
                for label, band in (("slow", (0.05, 0.5)), ("fast", (0.5, 3))):
                    power, peak, distinct = _band_metrics(psd, band)
                    row[f"{label}_log_power"] = float(np.log10(power + 1e-12))
                    row[f"{label}_peak_hz"] = peak if distinct else np.nan
                row["event_rate_hz"] = float(np.sum((event_indices >= start) &
                                                     (event_indices < end)) /
                                              cfg.analysis_seconds)
                row["true_event_rate_hz"] = float(np.mean(schedules["event_rate_hz"][start:end]))
                clean = nfm.spectral.welch(schedules["calcium_clean"][start:end],
                                           sampling_rate_hz=cfg.fs,
                                           n_fft=4096, overlap_samples=1024)
                clean_power, _, _ = _band_metrics(clean, (0.05, 0.5))
                row["true_slow_log_power"] = float(np.log10(clean_power + 1e-12))
                # A low quantile is closer to the event-free fluorescence
                # baseline than the mean, which rises with event occupancy.
                row["baseline_residual"] = float(np.quantile(raw[start:end], 0.1))
            if coeffs is not None:
                row.update(pole_summary(median, cfg.fs))
            rows.append(row)
    return pd.DataFrame(rows)


def _spearman(x, y):
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 10 or np.std(x[mask]) < 1e-10 or np.std(y[mask]) < 1e-10:
        return np.nan, mask
    return float(stats.spearmanr(x[mask], y[mask]).statistic), mask


def _detrend(x, t):
    valid = np.isfinite(x)
    out = np.full_like(x, np.nan, dtype=float)
    if valid.sum() >= 3:
        slope, intercept = np.polyfit(t[valid], x[valid], 1)
        out[valid] = x[valid] - (slope * t[valid] + intercept)
    return out


def correlation_table(table: pd.DataFrame, modality: str,
                      features: list[str] | None = None,
                      variables: list[str] | None = None) -> pd.DataFrame:
    if features is None:
        features = (["theta_log_power", "beta_log_power", "theta_peak_hz", "beta_peak_hz"]
                    if modality == "eeg" else
                    ["slow_log_power", "fast_log_power", "event_rate_hz", "slow_peak_hz"])
    coefs = (variables if variables is not None else
             [name for name in table if name.startswith("a") and name[1:].isdigit()])
    t = table.center_seconds.to_numpy(float)
    rows = []
    for name in coefs:
        for feature in features:
            if feature not in table:
                continue
            x, y = table[name].to_numpy(float), table[feature].to_numpy(float)
            for kind in ("raw", "detrended"):
                xx, yy = (x, y) if kind == "raw" else (_detrend(x, t), _detrend(y, t))
                observed, mask = _spearman(xx, yy)
                if not np.isfinite(observed):
                    continue
                # Exact circular shifts retain each series' autocorrelation.
                n = len(xx)
                null = []
                for shift in range(8, n - 7):
                    shifted = np.roll(yy, shift)
                    score, _ = _spearman(xx, shifted)
                    if np.isfinite(score):
                        null.append(score)
                pvalue = (1 + np.sum(np.abs(null) >= abs(observed))) / (1 + len(null))
                rows.append(dict(modality=modality, coefficient=name, feature=feature,
                                 kind=kind, rho=observed, p_shift=pvalue,
                                 n_pairs=int(mask.sum())))
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    for kind in ("raw", "detrended"):
        where = result.kind == kind
        p = result.loc[where, "p_shift"].to_numpy()
        order = np.argsort(p)
        q_sorted = np.minimum.accumulate((p[order] * len(p) /
                                           np.arange(1, len(p) + 1))[::-1])[::-1]
        q = np.empty_like(q_sorted)
        q[order] = np.minimum(q_sorted, 1)
        result.loc[where, "q_fdr"] = q
    return result


def lead_lag_curve(table: pd.DataFrame, coefficient: str, feature: str,
                   max_lag: int = 4, step_seconds: int = 5) -> pd.DataFrame:
    x = table[coefficient].to_numpy(float)
    y = table[feature].to_numpy(float)
    rows = []
    for lag in range(-max_lag, max_lag + 1):
        xx, yy = (x[:lag], y[-lag:]) if lag < 0 else ((x[lag:], y[:-lag]) if lag else (x, y))
        rho, mask = _spearman(xx, yy)
        rows.append(dict(lag_seconds=lag * step_seconds, rho=rho, n_pairs=int(mask.sum())))
    return pd.DataFrame(rows)


def transfer_and_impulse(coefficients: np.ndarray, fs: int,
                         seconds: float = 2.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    f = np.linspace(0, fs / 2, 501)
    p = len(coefficients)
    phase = np.exp(-2j * np.pi * f[:, None] * np.arange(1, p + 1)[None, :] / fs)
    response = np.abs(1 - phase @ coefficients) ** -2
    response /= integrate.trapezoid(response, f)
    impulse = np.zeros(int(seconds * fs))
    impulse[0] = 1
    for i in range(1, len(impulse)):
        m = min(p, i)
        impulse[i] = np.dot(coefficients[:m], impulse[i-m:i][::-1])
    return f, response, impulse


def save_metadata(path: Path, cfg: RunConfig, parameters: dict, scales: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(config=cfg.__dict__, parameters=parameters, train_scales=scales,
                   package_version=nfm.__version__,
                   reconstruction="observed-history conditional, not autonomous forecast")
    path.write_text(json.dumps(payload, indent=2))
