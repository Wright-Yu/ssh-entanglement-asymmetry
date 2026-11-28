"""Exact single-particle toolkit for free-fermion quench dynamics.

Model
-----
H = sum_{i<j} h_ij c_i^+ c_j   (hopping only, no pairing)

The many-body initial state is a product state
    |psi0> = prod_i (cos(theta/2) |0_i> + sin(theta/2) |1_i>)
which is Gaussian with correlators
    <c_i^+ c_j> = n0 delta_ij + c0^2 (1 - delta_ij),   n0 = sin^2(theta/2), c0 = sin(theta/2)cos(theta/2)
    <c_i> = c0.

For a hopping-only Hamiltonian the single-particle propagator U(t) = exp(-i h t)
gives
    <c_i>(t)   = (U c0)_i
    <c_i^+ c_j>(t) = (U* C0 U^T)_ij .
Because the reduced state of one site is 2x2, the (von Neumann) entanglement
asymmetry of a single-site subsystem is
    Delta S = S(diag(1-n, n)) - S(rho),   rho = [[1-n, c],[c*, n]],
with n = <c_i^+ c_i>, c = <c_i>.
"""
import numpy as np


# ----------------------------- lattice / Hamiltonian -----------------------
def ssh_bonds(n_chain, t1, t2, offset=0):
    """Bonds of an open dimerized chain with chain sites offset+1..offset+n_chain.

    Bond j (1 <= j <= n_chain-1) connects sites offset+j and offset+j+1 and has
    amplitude t1 if j is odd, t2 if j is even.  t1 < t2 -> topological phase.
    """
    bonds = []
    for j in range(1, n_chain):
        bonds.append((offset + j, offset + j + 1, t1 if j % 2 == 1 else t2))
    return bonds


def hopping_matrix(n_sites, bonds):
    """Single-particle matrix h with H = sum_ij h_ij c_i^+ c_j (h Hermitian)."""
    h = np.zeros((n_sites, n_sites), dtype=float)
    for (i, j, t) in bonds:
        h[i, j] -= t
        h[j, i] -= t
    return h


def with_probe(n_chain, t1, t2, probe_at="edge", Js=0.1):
    """SSH chain (sites 1..n_chain) + probe site 0 coupled to one chain site."""
    n_sites = n_chain + 1
    bonds = ssh_bonds(n_chain, t1, t2, offset=0)
    target = 1 if probe_at == "edge" else n_chain // 2 + 1
    bonds.append((0, target, Js))
    return hopping_matrix(n_sites, bonds), target


# ----------------------------- initial state -------------------------------
def initial_correlators(n_sites, theta, n_charge=None):
    """Correlators of the tilted product state (with Jordan-Wigner strings).

    |psi0> = prod_i (cos(theta/2)|0_i> + sin(theta/2)|1_i>), sites ordered 0..L-1.
    For i != j:
        <c_i^+ c_j> = c0^2 * (cos theta)^{|i-j|-1},      c0 = sin(theta/2) cos(theta/2)
    and <c_i> = c0 * (cos theta)^i (JW string over occupied sites below i).
    """
    n0 = np.full(n_sites, np.sin(theta / 2.0) ** 2)
    if n_charge is not None:
        n0 = n0 * np.asarray(n_charge, dtype=float)
    c0 = np.sin(theta / 2.0) * np.cos(theta / 2.0)
    ct = np.cos(theta)
    C0 = np.diag(n0).astype(float)
    for i in range(n_sites):
        for j in range(i + 1, n_sites):
            val = c0 * c0 * (ct ** (j - i - 1))
            C0[i, j] = val
            C0[j, i] = val
    cvec = np.array([c0 * (ct ** i) for i in range(n_sites)], dtype=complex)
    return C0, cvec


# ----------------------------- propagation ---------------------------------
class Propagator:
    def __init__(self, h):
        self.w, self.V = np.linalg.eigh(h)

    def U(self, t):
        return (self.V * np.exp(-1j * self.w * t)) @ self.V.conj().T

    def correlators(self, t):
        U = self.U(t)
        return U

    def site_state(self, t, C0, c0, site):
        U = self.U(t)
        C = U.conj() @ C0 @ U.T
        c = (U @ c0)[site]
        n = float(np.real(C[site, site]))
        return n, complex(c)


def site_asymmetry(n, c):
    """Delta S = S(diag(1-n, n)) - S(rho) for a single site."""
    rho = np.array([[1.0 - n, c], [np.conj(c), n]], dtype=complex)
    w = np.linalg.eigvalsh(rho)
    w = np.clip(w, 1e-300, None)
    S = -float(np.sum(w * np.log(w)))
    q = np.clip(np.array([1.0 - n, n]), 1e-300, None)
    SQ = -float(np.sum(q * np.log(q)))
    return SQ - S


# ----------------------------- local spectral function ---------------------
def local_spectral_function(h, site, omega, eta=0.02):
    """A_site(omega) = sum_n |phi_n(site)|^2 * Lorentzian(omega - eps_n)."""
    w, V = np.linalg.eigh(h)
    weight = np.abs(V[site, :]) ** 2
    return np.sum(weight[None, :] * (eta / np.pi) / ((omega[:, None] - w[None, :]) ** 2 + eta**2), axis=1)


def zero_mode_weight(h, site, window=0.05):
    """Weight of single-particle states within |eps| < window on a given site."""
    w, V = np.linalg.eigh(h)
    mask = np.abs(w) < window
    return float(np.sum(np.abs(V[site, mask]) ** 2))


# ----------------------------- many-body cross-check -----------------------
def ed_crosscheck(n_chain=6, t1=0.3, t2=0.7, probe_at="edge", Js=0.3,
                  theta=np.pi / 2, times=(0.0, 1.5, 3.0), seed=0):
    """Small brute-force many-body check of the single-particle formulas."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.linalg import expm_multiply

    h, _ = with_probe(n_chain, t1, t2, probe_at=probe_at, Js=Js)
    n_sites = h.shape[0]
    dim = 1 << n_sites

    # many-body H from h (Hermitian): H = sum_ij h_ij c_i^+ c_j
    rows, cols, vals = [], [], []
    occ = ((np.arange(dim)[:, None] >> np.arange(n_sites)[None, :]) & 1).astype(np.int8)
    for i in range(n_sites):
        for j in range(n_sites):
            if abs(h[i, j]) < 1e-15:
                continue
            if i == j:
                idx = np.nonzero(occ[:, i] == 1)[0]
                rows.append(idx); cols.append(idx); vals.append(np.full(len(idx), h[i, j]))
            elif i < j:
                mask = (occ[:, i] == 0) & (occ[:, j] == 1)
                parity = (occ[:, i + 1:j].sum(axis=1) % 2)
                sign = 1 - 2 * parity
                idx = np.nonzero(mask)[0]
                new = idx ^ ((1 << i) | (1 << j))
                rows.append(new); cols.append(idx); vals.append(h[i, j] * sign[idx])
                rows.append(idx); cols.append(new); vals.append(h[j, i] * sign[idx])
    H = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(dim, dim))

    # product state
    c = np.cos(theta / 2.0)
    s = np.sin(theta / 2.0)
    bits = ((np.arange(dim)[:, None] >> np.arange(n_sites)[None, :]) & 1)
    psi0 = np.prod(np.where(bits == 1, s, c), axis=1).astype(complex)

    C0, c0 = initial_correlators(n_sites, theta)
    prop = Propagator(h)
    out = []
    for t in times:
        psi = psi0.copy() if t == 0 else expm_multiply(-1j * H * t, psi0)
        p = np.abs(psi) ** 2
        occ0 = ((np.arange(dim) >> 0) & 1).astype(bool)
        n_ed = float(p[occ0].sum())
        # <c_0> with JW sign (-1)^0 = 1
        idx = np.nonzero(occ0)[0]
        c_ed = complex(np.sum(psi[idx ^ 1] * psi[idx].conj()))
        ds_ed = site_asymmetry(n_ed, c_ed)
        n_sp, c_sp = prop.site_state(t, C0, c0, 0)
        ds_sp = site_asymmetry(n_sp, c_sp)
        out.append((t, ds_ed, ds_sp, n_ed, n_sp, abs(c_ed - c_sp)))
    return out


if __name__ == "__main__":
    print("ED cross-check (single-particle vs many-body):")
    for row in ed_crosscheck():
        t, ds_ed, ds_sp, n_ed, n_sp, dc = row
        print(f"  t={t:4.1f}  DeltaS_ED={ds_ed:.12f}  DeltaS_SP={ds_sp:.12f}  "
              f"|dn|={abs(n_ed-n_sp):.2e}  |dc|={dc:.2e}")
