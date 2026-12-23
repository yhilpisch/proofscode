example (P Q R : Prop) : (P → Q) → (Q → R) → P → R :=
  fun f g p => g (f p)

example (P Q R : Prop) : (P → Q) → (Q → R) → P → R := by
  intro f g p
  apply g
  apply f
  exact p

example (I : Nat → Prop) (base : I 0)
    (step : ∀ n : Nat, I n → I (Nat.succ n)) : I 2 :=
  step 1 (step 0 base)

example (I : Nat → Prop) (base : I 0)
    (step : ∀ n : Nat, I n → I (Nat.succ n)) : ∀ n : Nat, I n :=
  Nat.rec (motive := I) base step
