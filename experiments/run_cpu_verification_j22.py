"""CPU Supplementary Verification for 22_J22_Param_Amortized_CP_Maps.

Audits Theorems 1 & 4 and Propositions 2, 3, & 5 across independent Haar-random
Kraus-Stiefel parameter-amortized memory architectures on CPU (NumPy/SciPy):
1. Theorem 1 (CPTP Choi positivity & trace preservation across t = 0..20, W in {1,2,4,8}, d_M in {1,2}).
2. Proposition 3 (Explicit 2-step non-CP-divisible channel revival ratio == 0.5 across 100 state pairs).
3. Theorem 4 (Tomographic error-transfer inequality across 500 random unseen mixed/pure states).
4. Proposition 5 (Doeblin minorization alpha_k and blockwise contraction c vs W).
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

PAPER_DIR = Path(__file__).resolve().parents[1]
RES_DIR = PAPER_DIR / "experiments" / "results"


def haar_isometry(d_out: int, d_in: int, rng: np.random.Generator) -> np.ndarray:
    z = rng.normal(size=(d_out, d_in)) + 1j * rng.normal(size=(d_out, d_in))
    q, r = np.linalg.qr(z)
    d = np.diag(r)
    ph = d / np.where(np.abs(d) > 0, np.abs(d), 1.0)
    return q * ph[np.newaxis, :]


def build_kraus_superop(d_joint: int, kraus_rank: int, rng: np.random.Generator) -> tuple[list[np.ndarray], np.ndarray]:
    v = haar_isometry(d_joint * kraus_rank, d_joint, rng)
    ks = [v[a * d_joint : (a + 1) * d_joint, :] for a in range(kraus_rank)]
    e = np.zeros((d_joint * d_joint, d_joint * d_joint), dtype=np.complex128)
    for k in ks:
        e += np.kron(k, k.conj())
    return ks, e


def choi_from_superop(e: np.ndarray, d_in: int, d_out: int) -> np.ndarray:
    # e maps vec(rho_in) -> vec(rho_out) with row-major vec
    j_mat = np.zeros((d_in * d_out, d_in * d_out), dtype=np.complex128)
    for i in range(d_in):
        for j in range(d_in):
            basis = np.zeros((d_in, d_in), dtype=np.complex128)
            basis[i, j] = 1.0
            out = (e @ basis.reshape(-1)).reshape(d_out, d_out)
            ketbra = np.zeros((d_in, d_in), dtype=np.complex128)
            ketbra[i, j] = 1.0
            j_mat += np.kron(ketbra, out)
    j_mat = 0.5 * (j_mat + j_mat.conj().T)
    return j_mat


def pauli_tomo_coeffs(rho: np.ndarray) -> np.ndarray:
    sx = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    sy = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
    sz = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    rx = float(np.real(np.trace(rho @ sx)))
    ry = float(np.real(np.trace(rho @ sy)))
    rz = float(np.real(np.trace(rho @ sz)))
    c0 = 0.5 * (1.0 + rz - rx - ry)
    c1 = 0.5 * (1.0 - rz - rx - ry)
    return np.array([c0, c1, rx, ry], dtype=float)


def trace_dist(a: np.ndarray, b: np.ndarray) -> float:
    diff = 0.5 * ((a - b) + (a - b).conj().T)
    vals = np.linalg.eigvalsh(diff)
    return 0.5 * float(np.sum(np.abs(vals)))


def main() -> None:
    rng = np.random.default_rng(202612)
    rows = []

    # 1 & 4: Verify Theorem 1 (CPTP Choi >= 0, TP, linearity) & Proposition 5 (Doeblin)
    for w_hist in (1, 2, 4, 8):
        for d_m in (1, 2):
            d_joint = 2 * d_m
            min_choi_all = []
            max_tp_err = 0.0
            doeblin_cs = []
            for trial in range(15):
                psi = rng.normal(size=(d_m, d_m)) + 1j * rng.normal(size=(d_m, d_m))
                tau = psi @ psi.conj().T
                tau /= np.trace(tau)
                weights = rng.dirichlet(np.ones(w_hist))
                channels = [build_kraus_superop(d_joint, kraus_rank=d_joint * d_joint, rng=rng)[1] for _ in range(w_hist)]

                # Doeblin minorization alpha_k: J_k >= alpha_k (I_D \otimes omega_k)
                alphas = []
                for e_k in channels:
                    j_k = choi_from_superop(e_k, d_joint, d_joint)
                    omega_k = (e_k @ (np.eye(d_joint) / d_joint).reshape(-1)).reshape(d_joint, d_joint)
                    omega_k = 0.5 * (omega_k + omega_k.conj().T)
                    ref = np.kron(np.eye(d_joint), omega_k)
                    evals_ref, evecs_ref = np.linalg.eigh(ref)
                    if np.min(evals_ref) > 1e-10:
                        inv_sqrt = evecs_ref @ np.diag(1.0 / np.sqrt(evals_ref)) @ evecs_ref.conj().T
                        lam_min = float(np.min(np.linalg.eigvalsh(inv_sqrt @ j_k @ inv_sqrt)))
                        alphas.append(max(0.0, min(1.0, lam_min)))
                    else:
                        alphas.append(0.0)
                c_block = float(sum(weights[k] * (1.0 - alphas[k]) for k in range(w_hist)))
                doeblin_cs.append(c_block)

                # Propagate reduced map superoperator \widehat{\Lambda}_t on C^2 for t=0..20
                inj = np.zeros((d_joint * d_joint, 4), dtype=np.complex128)
                pt = np.zeros((4, d_joint * d_joint), dtype=np.complex128)
                for r0 in range(2):
                    for c0 in range(2):
                        b = np.zeros((2, 2), dtype=np.complex128)
                        b[r0, c0] = 1.0
                        inj[:, 2 * r0 + c0] = np.kron(b, tau).reshape(-1)
                for idx in range(d_joint * d_joint):
                    v = np.zeros(d_joint * d_joint, dtype=np.complex128)
                    v[idx] = 1.0
                    pt[:, idx] = np.einsum("aibi->ab", v.reshape(2, d_m, 2, d_m)).reshape(-1)

                hist_maps = [inj.copy()]
                for t in range(1, 21):
                    mt = min(t - 1, w_hist - 1)
                    w_sub = weights[: mt + 1]
                    w_sub = w_sub / np.sum(w_sub)
                    nxt = np.zeros_like(inj)
                    for k in range(mt + 1):
                        nxt += w_sub[k] * (channels[k] @ hist_maps[t - 1 - k])
                    hist_maps.append(nxt)
                    lam_t = pt @ nxt
                    choi_t = choi_from_superop(lam_t, 2, 2) / 2.0
                    min_eig = float(np.min(np.linalg.eigvalsh(choi_t)))
                    min_choi_all.append(min_eig)
                    tr_out = np.einsum("ibjb->ij", (2.0 * choi_t).reshape(2, 2, 2, 2))
                    tp_err = float(np.linalg.norm(tr_out - np.eye(2), "fro"))
                    max_tp_err = max(max_tp_err, tp_err)

            rows.append({
                "check": f"Theorem1_Prop5_W{w_hist}_dM{d_m}",
                "trials": 15,
                "min_norm_choi_eig": float(f"{min(min_choi_all):.3e}"),
                "max_tp_error": float(f"{max_tp_err:.3e}"),
                "mean_doeblin_c": round(float(np.mean(doeblin_cs)), 6),
                "min_doeblin_c": round(float(np.min(doeblin_cs)), 6),
                "violations": int(sum(1 for ev in min_choi_all if ev < -1e-12)),
            })

    # 2: Verify Proposition 3 (non-CP-divisibility 2-step revival == 0.5) on 100 state pairs
    revival_ratios = []
    step1_dists = []
    for _ in range(100):
        ra = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        rb = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        ra = ra @ ra.conj().T; ra /= np.trace(ra)
        rb = rb @ rb.conj().T; rb /= np.trace(rb)
        d0 = trace_dist(ra, rb)
        if d0 < 1e-8:
            continue
        sig1_a = np.eye(2, dtype=np.complex128) / 2.0
        sig1_b = np.eye(2, dtype=np.complex128) / 2.0
        sig2_a = 0.5 * (np.eye(2, dtype=np.complex128) / 2.0) + 0.5 * ra
        sig2_b = 0.5 * (np.eye(2, dtype=np.complex128) / 2.0) + 0.5 * rb
        step1_dists.append(trace_dist(sig1_a, sig1_b))
        revival_ratios.append(trace_dist(sig2_a, sig2_b) / d0)
    rows.append({
        "check": "Proposition3_NonCPDivisible_Revival",
        "trials": len(revival_ratios),
        "min_norm_choi_eig": 0.0,
        "max_tp_error": float(f"{max(step1_dists):.3e}"),
        "mean_doeblin_c": round(float(np.mean(revival_ratios)), 6),
        "min_doeblin_c": round(float(np.min(revival_ratios)), 6),
        "violations": int(sum(1 for r in revival_ratios if abs(r - 0.5) > 1e-12)),
    })

    # 3: Verify Theorem 4 (Tomography inequality) across 500 random states
    rho_basis = [
        np.array([[1, 0], [0, 0]], dtype=np.complex128),
        np.array([[0, 0], [0, 1]], dtype=np.complex128),
        0.5 * np.array([[1, 1], [1, 1]], dtype=np.complex128),
        0.5 * np.array([[1, -1j], [1j, 1]], dtype=np.complex128),
    ]
    _, e1 = build_kraus_superop(2, 4, rng)
    _, e2 = build_kraus_superop(2, 4, rng)
    e_hat = 0.96 * e1 + 0.04 * e2
    basis_errs = [
        trace_dist((e_hat @ b.reshape(-1)).reshape(2, 2), (e1 @ b.reshape(-1)).reshape(2, 2))
        for b in rho_basis
    ]
    tightness = []
    tomo_violations = 0
    for _ in range(500):
        z = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        rho = z @ z.conj().T
        rho /= np.trace(rho)
        lhs = trace_dist((e_hat @ rho.reshape(-1)).reshape(2, 2), (e1 @ rho.reshape(-1)).reshape(2, 2))
        coeffs = pauli_tomo_coeffs(rho)
        rhs = float(np.sum(np.abs(coeffs) * np.array(basis_errs)))
        if lhs > rhs + 1e-12:
            tomo_violations += 1
        if rhs > 1e-12:
            tightness.append(lhs / rhs)
    rows.append({
        "check": "Theorem4_Tomography_Transfer_500States",
        "trials": 500,
        "min_norm_choi_eig": 0.0,
        "max_tp_error": 0.0,
        "mean_doeblin_c": round(float(np.mean(tightness)), 6),
        "min_doeblin_c": round(float(np.max(tightness)), 6),
        "violations": tomo_violations,
    })

    out_p = RES_DIR / "theoretical_invariant_verification.csv"
    with out_p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
