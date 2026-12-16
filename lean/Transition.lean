import Lean

namespace V6

abbrev State := Fin 64

def states : List State := List.finRange 64

-- Each prior entry has common denominator 20.
def priorUnits (a b : State) : Nat :=
  if a = b then 14
  else if (List.finRange 6).any (fun i => (a.val ^^^ (1 <<< i.val)) == b.val)
    then 1
    else 0

theorem prior_normalized (a : State) :
    ((states.map (priorUnits a)).sum) = 20 := by
  have allRows : states.all (fun x => decide ((states.map (priorUnits x)).sum = 20)) =
      true := by decide
  have ha : a ∈ states := by
    apply List.mem_iff_getElem.mpr
    exact ⟨a.val, by rw [states, List.length_finRange]; exact a.isLt, by simp [states]⟩
  exact of_decide_eq_true (List.all_eq_true.mp allRows a ha)

def numerator (n w A B : Nat) : Nat := 20 * B * n + A * w

def denominator (total A B : Nat) : Nat := 20 * (B * total + A)

theorem sum_numerators (row : List State) (counts weights : State → Nat) (A B : Nat) :
    (row.map (fun j => numerator (counts j) (weights j) A B)).sum =
      20 * B * (row.map counts).sum + A * (row.map weights).sum := by
  induction row with
  | nil => simp
  | cons j rest ih =>
      simp only [List.map_cons, List.sum_cons]
      rw [ih]
      simp [numerator, Nat.mul_add, Nat.add_assoc, Nat.add_left_comm, Nat.add_comm]

theorem updated_normalized (a : State) (counts : State → Nat) (A B : Nat) :
    (states.map (fun j => numerator (counts j) (priorUnits a j) A B)).sum =
      denominator (states.map counts).sum A B := by
  rw [sum_numerators, prior_normalized]
  simp [denominator, Nat.mul_add, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]

theorem denominator_positive (total A B : Nat) (hA : 0 < A) :
    0 < denominator total A B := by
  exact Nat.mul_pos (by decide) (by omega)

-- This includes unobserved rows. All entries are nonnegative by construction
-- because their numerators are Nat and their common denominator is positive.
theorem unobserved_row (a b : State) (A B : Nat) :
    numerator 0 (priorUnits a b) A B = A * priorUnits a b := by
  simp [numerator]

def sequence : List Nat := [0, 1, 63, 63, 0, 3, 3, 1, 0]

end V6

def main : IO Unit := do
  for (A, B) in [(6, 1), (1, 2), (7, 3)] do
    for t in [:V6.sequence.length] do
      let edges := (V6.sequence.zip (V6.sequence.drop 1)).take t
      for a in V6.states do
        let fromA := edges.filter (fun edge => edge.1 == a.val)
        let d := V6.denominator fromA.length A B
        for b in V6.states do
          let n := (fromA.filter (fun edge => edge.2 == b.val)).length
          let w := V6.priorUnits a b
          IO.println s!"{A},{B},{t},{a.val},{b.val},{V6.numerator n w A B},{d}"
