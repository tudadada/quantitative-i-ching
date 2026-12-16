import Lean

namespace IChing

abbrev Line := Fin 6
abbrev Hexagram := Line → Bool

def flip (q : Hexagram) (i : Line) : Hexagram :=
  fun k => if k = i then !q k else q k

theorem flip_twice (q : Hexagram) (i : Line) :
    flip (flip q i) i = q := by
  funext k
  by_cases h : k = i
  · simp [flip, h]
  · simp [flip, h]

theorem flip_commutes (q : Hexagram) (i j : Line) (distinct : i ≠ j) :
    flip (flip q i) j = flip (flip q j) i := by
  funext k
  by_cases hi : k = i <;> by_cases hj : k = j <;> simp [flip, hi, hj, distinct, Ne.symm distinct]

def decode (code : Fin 64) : Hexagram :=
  fun i => (code.val / 2 ^ i.val) % 2 == 1

def encode (q : Hexagram) : Nat :=
  (List.finRange 6).foldl
    (fun code i => code + (if q i then 2 ^ i.val else 0)) 0

end IChing

def main : IO Unit := do
  for code in List.finRange 64 do
    for i in List.finRange 6 do
      let changed := IChing.encode (IChing.flip (IChing.decode code) i)
      IO.println s!"{code.val},{i.val},{changed}"
