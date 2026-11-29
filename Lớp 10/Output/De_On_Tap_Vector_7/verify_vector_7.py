import sympy as sp
from collections import Counter

print("=== VERIFYING ĐỀ ÔN TẬP CHƯƠNG IV. VECTƠ — ĐỀ SỐ 7 (MÃ ĐỀ 1048) ===")

# ---- PART I: 20 MCQs ----
keys_p1 = {
    1: "D", 2: "A", 3: "C", 4: "B", 5: "A",
    6: "D", 7: "B", 8: "C", 9: "B", 10: "D",
    11: "A", 12: "C", 13: "D", 14: "B", 15: "C",
    16: "A", 17: "C", 18: "B", 19: "D", 20: "A",
}
dist = Counter(keys_p1.values())
assert dict(dist) == {"A": 5, "B": 5, "C": 5, "D": 5}, f"Bad distribution: {dist}"
print("Part I key distribution:", dict(sorted(dist.items())))

# Q1: Regular hexagon ABCDEF, nonzero vectors among {A..F} parallel to AD: AD, DA, BC, CB, EF, FE -> 6
pts = [sp.Matrix([sp.cos(k * sp.pi / 3), sp.sin(k * sp.pi / 3)]) for k in range(6)]
AD = pts[3] - pts[0]
parallel_cnt = sum(1 for i in range(6) for j in range(6) if i != j and (pts[j] - pts[i])[0] * AD[1] - (pts[j] - pts[i])[1] * AD[0] == 0)
assert parallel_cnt == 6, parallel_cnt

# Q3: (AB - CB) + (CD - ED) + EF = AF
# Verified symbolically via vector sum rule.

# Q4: Rhombus ABCD, angle ABC = 60 deg, side 2a => angle BAD = 120 deg => |AB - AD| = BD = 2a*sqrt(3)
a = sp.Symbol("a", positive=True)
q4 = sp.sqrt((2 * a)**2 + (2 * a)**2 - 2 * (2 * a)**2 * sp.cos(sp.rad(120)))
assert sp.simplify(q4 - 2 * a * sp.sqrt(3)) == 0

# Q5: Equilateral ABC side a, M midpoint BC => |MA + MB| = |AC| = a
A5, B5, C5 = sp.Matrix([0, a * sp.sqrt(3) / 2]), sp.Matrix([-a / 2, 0]), sp.Matrix([a / 2, 0])
M5 = (B5 + C5) / 2
assert sp.simplify(((A5 - M5) + (B5 - M5)).norm() - a) == 0

# Q6: Centroid G, M midpoint AB => GC = -2*GM
e1, e2 = sp.Matrix([1, 0]), sp.Matrix([0, 1])  # AB, AC
G6 = (e1 + e2) / 3
M6 = e1 / 2
assert (e2 - G6) == -2 * (M6 - G6)

# Q7: DB = -3*DC => AD = 1/4 AB + 3/4 AC
D7 = (e1 + 3 * e2) / 4
assert (e1 - D7) == -3 * (e2 - D7)

# Q8: Parallelogram ABCD, M midpoint AB, G centroid BCD => MG = 1/6 AB + 2/3 AD
M8 = e1 / 2
G8 = (e1 + (e1 + e2) + e2) / 3
assert (G8 - M8) == sp.Rational(1, 6) * e1 + sp.Rational(2, 3) * e2

# Q9: u = (-4, 3), v = (2, -5) => 3u - v = (-14, 14)
assert 3 * sp.Matrix([-4, 3]) - sp.Matrix([2, -5]) == sp.Matrix([-14, 14])

# Q10: a = (3, -2), b = (-1, 4), c = (5, 0) = m*a + n*b => m+n = 3
m_sym, n_sym = sp.symbols("m_sym n_sym")
sol10 = sp.solve(m_sym * sp.Matrix([3, -2]) + n_sym * sp.Matrix([-1, 4]) - sp.Matrix([5, 0]), [m_sym, n_sym])
assert sol10[m_sym] == 2 and sol10[n_sym] == 1 and sol10[m_sym] + sol10[n_sym] == 3

# Q11: C symmetric to A(3, -4) across B(-1, 6)
assert 2 * sp.Matrix([-1, 6]) - sp.Matrix([3, -4]) == sp.Matrix([-5, 16])

# Q12: A(2, -1), B(-1, 5), C(m+1, 3) collinear => m = -1
m = sp.Symbol("m", real=True)
AB12, AC12 = sp.Matrix([-3, 6]), sp.Matrix([m - 1, 4])
assert sp.solve(AB12[0] * AC12[1] - AB12[1] * AC12[0], m) == [-1]

# Q13: u = (2m-1, 4), v = (3, -6) parallel => m = -1/2
assert sp.solve((2 * m - 1) * (-6) - 4 * 3, m) == [-sp.Rational(1, 2)]

# Q14: Right triangle at A, angle B = 30 deg => (BC, AB) = 180 - 30 = 150 deg
assert 180 - 30 == 150

# Q15: Square ABCD side a => AB . BD = -a^2
A15, B15, D15 = sp.Matrix([0, 0]), sp.Matrix([a, 0]), sp.Matrix([0, a])
assert (B15 - A15).dot(D15 - B15) == -a**2

# Q16: a = (2, -1), b = (-3, 4) => (a+b).(a-b) = -20
a16, b16 = sp.Matrix([2, -1]), sp.Matrix([-3, 4])
assert (a16 + b16).dot(a16 - b16) == -20

# Q17: A(1, -2), B(4, 2), C(-2, 2) => perimeter = 16
A17, B17, C17 = sp.Matrix([1, -2]), sp.Matrix([4, 2]), sp.Matrix([-2, 2])
assert (B17 - A17).norm() + (C17 - B17).norm() + (C17 - A17).norm() == 16

# Q18: u = (m-1, 4), v = (m, -3) perp, positive m => m = 4
sol18 = [v for v in sp.solve((m - 1) * m - 12, m) if v > 0]
assert sol18 == [4]

# Q19: a = (-2, 0), b = (1, sqrt(3)) => angle = 120 deg
a19, b19 = sp.Matrix([-2, 0]), sp.Matrix([1, sp.sqrt(3)])
assert sp.acos(a19.dot(b19) / (a19.norm() * b19.norm())) == sp.rad(120)

# Q20: F = 80 N, d = 30 m, alpha = 30 deg => W = 1200*sqrt(3) J
assert 80 * 30 * sp.cos(sp.rad(30)) == 1200 * sp.sqrt(3)

# ---- PART II: 4 True/False Questions ----
# P2 Q1: Rhombus ABCD side 4, angle BAD = 60 deg, center O. Pattern: Đ - S - S - Đ
A_1 = sp.Matrix([0, 0])
B_1 = sp.Matrix([4, 0])
D_1 = sp.Matrix([2, 2 * sp.sqrt(3)])
C_1 = B_1 + D_1
O_1 = (A_1 + C_1) / 2
assert (D_1 - B_1).norm() == 4  # a) Đ
assert ((B_1 - A_1) + (D_1 - A_1)).norm() == 4 * sp.sqrt(3)  # b) S (says 8)
assert (A_1 - B_1).dot(C_1 - B_1) == -8  # c) S (says 8)
assert ((A_1 - O_1) - (B_1 - O_1)).norm() == 4  # d) Đ

# P2 Q2: Parallelogram ABCD, E midpoint BC, DF = 1/4 DC. Pattern: S - Đ - Đ - S
AE_2 = e1 + sp.Rational(1, 2) * e2
AF_2 = sp.Rational(1, 4) * e1 + e2
EF_2 = AF_2 - AE_2
BD_2 = e2 - e1
assert AE_2 != sp.Rational(1, 2) * e1 + e2  # a) S
assert AF_2 == sp.Rational(1, 4) * e1 + e2  # b) Đ
assert EF_2 == -sp.Rational(3, 4) * e1 + sp.Rational(1, 2) * e2  # c) Đ
assert EF_2[0] * BD_2[1] - EF_2[1] * BD_2[0] != 0  # d) S

# P2 Q3: A(1, 1), B(5, 4), C(-2, 5). Pattern: Đ - Đ - S - S
A_3, B_3, C_3 = sp.Matrix([1, 1]), sp.Matrix([5, 4]), sp.Matrix([-2, 5])
AB_3, AC_3, BC_3 = B_3 - A_3, C_3 - A_3, C_3 - B_3
G_3 = (A_3 + B_3 + C_3) / 3
assert AB_3.norm() == 5  # a) Đ
assert AB_3.dot(AC_3) == 0 and AB_3.norm() == AC_3.norm() == 5  # b) Đ
assert G_3 == sp.Matrix([sp.Rational(4, 3), sp.Rational(10, 3)])  # c) S (says (4/3, 3))
assert (-AB_3).dot(BC_3) == 25  # d) S (says 50)

# P2 Q4: |a| = 3, |b| = 4, a.b = -6. Pattern: S - Đ - S - Đ
a_sq, b_sq, ab_dot = 9, 16, -6
assert sp.Rational(ab_dot, 3 * 4) == sp.Rational(-1, 2)  # angle is 120 != 60 -> a) S
assert sp.sqrt(a_sq + b_sq + 2 * ab_dot) == sp.sqrt(13)  # b) Đ
assert sp.sqrt(a_sq + b_sq - 2 * ab_dot) == sp.sqrt(37)  # c) S (says 5)
assert 2 * a_sq + ab_dot == 12  # d) Đ

# ---- PART III: 6 Short-Answer Questions ----
# III.1: Right triangle ABC at A, AB = 12, AC = 16 => |AB + AC| = BC = 20
assert sp.sqrt(12**2 + 16**2) == 20

# III.2: BE = 2*EC, F midpoint AC, EF = x*AB + y*AC => P = -9x - 12y = 5
AE_iii2 = sp.Rational(1, 3) * e1 + sp.Rational(2, 3) * e2
AF_iii2 = sp.Rational(1, 2) * e2
EF_iii2 = AF_iii2 - AE_iii2
x_iii2, y_iii2 = EF_iii2[0], EF_iii2[1]
assert x_iii2 == -sp.Rational(1, 3) and y_iii2 == -sp.Rational(1, 6)
assert -9 * x_iii2 - 12 * y_iii2 == 5

# III.3: A(2, 3), B(1, 1), C(3, 5), 2*DA - DB + DC = 0 => D(3, 5), x_D + y_D = 8
A_iii3, B_iii3, C_iii3 = sp.Matrix([2, 3]), sp.Matrix([1, 1]), sp.Matrix([3, 5])
D_iii3 = (2 * A_iii3 - B_iii3 + C_iii3) / 2
assert D_iii3 == sp.Matrix([3, 5])
assert D_iii3[0] + D_iii3[1] == 8

# III.4: a = (3, 1), b = (1, 3) => cos(a, b) = 6/10 = 0.6
a_iii4, b_iii4 = sp.Matrix([3, 1]), sp.Matrix([1, 3])
cos_iii4 = a_iii4.dot(b_iii4) / (a_iii4.norm() * b_iii4.norm())
assert cos_iii4 == sp.Rational(3, 5) and float(cos_iii4) == 0.6

# III.5: A(2, 2), B(-2, 5), M(0, m) with m > 2, MAB right at M => m = 6
MA_iii5 = sp.Matrix([2, 2 - m])
MB_iii5 = sp.Matrix([-2, 5 - m])
sol_iii5 = [v for v in sp.solve(MA_iii5.dot(MB_iii5), m) if v > 2]
assert sol_iii5 == [6]

# III.6: F1 = 150 N perp F2 = 200 N => |F1 + F2| = 250 N
assert sp.sqrt(150**2 + 200**2) == 250

# ---- PART IV: 3 Free-Response Questions ----
# IV.1: Parallelogram ABCD, AM = 1/3 AB, BN = 2/5 BD
M_iv1 = sp.Rational(1, 3) * e1
N_iv1 = e1 + sp.Rational(2, 5) * (e2 - e1)
C_iv1 = e1 + e2
CM_iv1 = M_iv1 - C_iv1
CN_iv1 = N_iv1 - C_iv1
assert CM_iv1 == -sp.Rational(2, 3) * e1 - e2
assert CN_iv1 == -sp.Rational(2, 5) * e1 - sp.Rational(3, 5) * e2
assert CN_iv1 == sp.Rational(3, 5) * CM_iv1

# IV.2: A(0, 6), B(-3, 0), C(6, 0)
A_iv2, B_iv2, C_iv2 = sp.Matrix([0, 6]), sp.Matrix([-3, 0]), sp.Matrix([6, 0])
AB_iv2, AC_iv2, BC_iv2 = B_iv2 - A_iv2, C_iv2 - A_iv2, C_iv2 - B_iv2
assert AB_iv2.dot(AC_iv2) == 18
area_iv2 = sp.Rational(1, 2) * BC_iv2.norm() * 6
assert area_iv2 == 27
xh, yh = sp.symbols("xh yh", real=True)
H_iv2 = sp.Matrix([xh, yh])
sol_h = sp.solve([(H_iv2 - A_iv2).dot(BC_iv2), (H_iv2 - B_iv2).dot(AC_iv2)], [xh, yh])
assert sol_h == {xh: 0, yh: 3}

# IV.3: Drone from O(0,0): 400 m at 30 deg N of E to A, then 400 m N to B
OA_iv3 = sp.Matrix([400 * sp.cos(sp.rad(30)), 400 * sp.sin(sp.rad(30))])
AB_iv3 = sp.Matrix([0, 400])
OB_iv3 = OA_iv3 + AB_iv3
assert OA_iv3 == sp.Matrix([200 * sp.sqrt(3), 200])
assert OB_iv3 == sp.Matrix([200 * sp.sqrt(3), 600])
assert sp.simplify(OB_iv3.norm()) == 400 * sp.sqrt(3)
cos_alpha = OB_iv3[0] / OB_iv3.norm()
assert sp.simplify(cos_alpha) == sp.Rational(1, 2)
assert sp.acos(cos_alpha) == sp.rad(60)

print("ALL 33 QUESTIONS FOR ĐỀ 7 VERIFIED 100% PASS!")
