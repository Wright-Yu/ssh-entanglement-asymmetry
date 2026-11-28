/-
  Machine-checked (Lean 4) verification of the exact lemmas used in
  "Detecting topological edge modes with local entanglement asymmetry".

  Scope (honest):
  * This file verifies, with the Lean 4 kernel, the *exact rational/integer
    identities* behind the paper's analytic statements:
      - the SSH zero mode on the odd chain (H u = 0) and its exact edge weight;
      - the semi-infinite-chain edge-weight identity w0 = 1-(t1/t2)^2 = 40/49;
      - the exact Jordan-Wigner correlation formulas for a concrete rational
        product state (this is the identity whose implementation was checked in
        the self-audit, including all JW signs).
  * It does NOT formalize the continuum/thermodynamic-limit physics, the
    numerical eigenvalue computations, or the claim about dynamics; those are
    covered by the independent ED cross-check (src/qed.py) and the data audit
    (src/audit.py), and partially by the SMT checks in formal/z3/verify.py.

  Compile with (Lean 4.11 toolchain):
      lean SshVerification.lean
  No Mathlib is required.
-/

namespace SshVerification

/-! ## 1. SSH zero mode on a finite odd chain (t1 = 3, t2 = 7, L = 9)

The exact zero mode of the open chain with 9 sites is supported on the odd
sites, with amplitudes v_(2k+1) = (-t1/t2)^k.  We scale the vector by 7^4 to
obtain the integer vector u below (site 1 first). -/

def u : List Int := [2401, 0, -1029, 0, 441, 0, -189, 0, 81]

def H : List (List Int) :=
  [ [0, -3, 0, 0, 0, 0, 0, 0, 0],
    [-3, 0, -7, 0, 0, 0, 0, 0, 0],
    [0, -7, 0, -3, 0, 0, 0, 0, 0],
    [0, 0, -3, 0, -7, 0, 0, 0, 0],
    [0, 0, 0, -7, 0, -3, 0, 0, 0],
    [0, 0, 0, 0, -3, 0, -7, 0, 0],
    [0, 0, 0, 0, 0, -7, 0, -3, 0],
    [0, 0, 0, 0, 0, 0, -3, 0, -7],
    [0, 0, 0, 0, 0, 0, 0, -7, 0] ]

def mulVec (A : List (List Int)) (x : List Int) : List Int :=
  A.map (fun row => (row.zip x).foldl (fun acc (a, b) => acc + a * b) 0)

/-- The SSH Hamiltonian annihilates the zero-mode vector. -/
theorem zero_mode_annihilated : mulVec H u = List.replicate 9 0 := by
  native_decide

/-- The scaled zero-mode vector is the exact solution: H u = 0. -/
example : mulVec H u = [0, 0, 0, 0, 0, 0, 0, 0, 0] := by
  native_decide

/-! ## 2. Edge weight of the zero mode

For the finite chain the (unnormalised) weight at site 1 is u[0]^2 and the
norm is sumSq u.  The exact finite-chain weight is
      w_L = u[0]^2 / sumSq u = (1 - (t1/t2)^2) / (1 - (t1/t2)^{2N})
for N = (L+1)/2 = 5, and tends to 1 - (t1/t2)^2 = 40/49.  We check:
  * the cross-multiplied identity for 40/49 = 1 - (3/7)^2;
  * that the finite-chain weight differs from 40/49 by less than 1e-3. -/

def sumSq (x : List Int) : Int := x.foldl (fun acc z => acc + z * z) 0

/-- w0 = 1 - (3/7)^2 = 40/49, cross-multiplied. -/
theorem w0_rational_identity : (49 : Int) * (49 - 9) = 40 * 49 := by
  native_decide

/-- The finite-chain weight is within 1e-3 of the semi-infinite value.
    |u0^2/S - 40/49| < 1/1000, with S = sumSq u > 0 (cross-multiplied). -/
theorem finite_weight_close :
    (0 : Int) < sumSq u ∧
    (49000 : Int) * (u.get! 0 * u.get! 0) - 39951 * sumSq u > 0 ∧
    (49000 : Int) * (u.get! 0 * u.get! 0) < 40049 * sumSq u := by
  native_decide

/-! ## 3. Jordan-Wigner correlation formulas (concrete exact instance)

For the product state with a = 3/5, b = 4/5 (a^2 + b^2 = 1) on L = 5 sites,
we compute <c_i^+ c_j> and <c_i> by brute force over all 32 Fock states with the
full Jordan-Wigner signs, and verify the formulas
    <c_i^+ c_j> = n0 delta_ij + c0^2 (cos theta)^{|i-j|-1}   (i != j),
    <c_i> = c0 (cos theta)^i,
with n0 = b^2 = 16/25, c0 = a b = 12/25, cos theta = a^2-b^2 = -7/25.
All amplitudes are scaled by 5^L = 5^5 to become integers; the common
denominator is 25^5 = sumSq psi. -/

def bit (x i : Nat) : Bool := ((x >>> i) &&& 1) == 1

def popBelow (x i : Nat) : Nat :=
  (List.range i).foldl (fun acc k => acc + (if bit x k then 1 else 0)) 0

def applyAnn (psi : List Int) (i L : Nat) : List Int :=
  (List.range (2 ^ L)).map (fun y =>
    if bit y i then 0
    else
      let s : Int := if popBelow y i % 2 == 0 then 1 else -1
      s * psi.get! (y + 2 ^ i))

def applyCre (psi : List Int) (i L : Nat) : List Int :=
  (List.range (2 ^ L)).map (fun y =>
    if bit y i then
      let x := y - 2 ^ i
      let s : Int := if popBelow x i % 2 == 0 then 1 else -1
      s * psi.get! x
    else 0)

def amp (x L : Nat) : Int :=
  (List.range L).foldl (fun acc k => acc * (if bit x k then 4 else 3)) 1

def psi5 : List Int := (List.range 32).map (fun x => amp x 5)

/-- <c_i^+ c_j>, as an integer numerator with common denominator sumSq psi5. -/
def expectationC (psi : List Int) (i j L : Nat) : Int :=
  (List.range (2 ^ L)).foldl (fun acc x =>
    acc + psi.get! x * ((applyCre (applyAnn psi j L) i L).get! x)) 0

/-- <c_i>, as an integer numerator with common denominator sumSq psi5. -/
def expectationCvec (psi : List Int) (i L : Nat) : Int :=
  (List.range (2 ^ L)).foldl (fun acc x =>
    acc + psi.get! x * ((applyAnn psi i L).get! x)) 0

/-- Expected numerator for <c_i^+ c_j>, using c0^2 = 144/625, cos theta = -7/25. -/
def expectedC (i j : Nat) : Int :=
  if i == j then
    16 * 25 ^ 4                     -- n0 = 16/25
  else
    let d := if i > j then i - j else j - i
    144 * (-7 : Int) ^ (d - 1) * 25 ^ (4 - d)   -- c0^2 (cos theta)^{d-1}

/-- Expected numerator for <c_i>, using c0 = 12/25 and cos theta = -7/25. -/
def expectedCvec (i : Nat) : Int :=
  12 * (-7 : Int) ^ i * 25 ^ (4 - i)

/-- All 25 correlation functions and all 5 single-particle coherences match the
    Jordan-Wigner formulas exactly. -/
theorem jw_correlators_match :
    (List.range 5).all (fun i =>
      (List.range 5).all (fun j =>
        expectationC psi5 i j 5 == expectedC i j)) = true ∧
    (List.range 5).all (fun i =>
        expectationCvec psi5 i 5 == expectedCvec i) = true := by
  native_decide

/-- Normalisation: sum of squared integer amplitudes is 25^5. -/
theorem norm_is_25_pow_5 : sumSq psi5 = 25 ^ 5 := by
  native_decide

end SshVerification
