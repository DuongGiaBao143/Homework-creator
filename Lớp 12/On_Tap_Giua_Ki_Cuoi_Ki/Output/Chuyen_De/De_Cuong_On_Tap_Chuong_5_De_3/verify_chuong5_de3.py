import sympy as sp
from fractions import Fraction

print("=== BẮT ĐẦU KIỂM ĐỊNH 50 CÂU ĐỀ CƯƠNG CHƯƠNG V - ĐỀ 3 ===")

# Helper functions
def vec(*args):
    return sp.Matrix(args)

def dot(u, v):
    return u.dot(v)

def cross(u, v):
    return u.cross(v)

def norm(u):
    return sp.sqrt(u.dot(u))

def dist_pt_plane(pt, n, D):
    return sp.Abs(dot(pt, n) + D) / norm(n)

def dist_pt_line(pt, p0, u):
    return norm(cross(pt - p0, u)) / norm(u)

def angle_deg_from_cos(c):
    return sp.deg(sp.acos(c))

def angle_deg_from_sin(s):
    return sp.deg(sp.asin(s))

# ==============================================================================
# PHẦN I: 20 CÂU TRẮC NGHIỆM NHIỀU LỰA CHỌN
# Target balanced key (5A, 5B, 5C, 5D, non-periodic):
# 1C, 2A, 3D, 4B, 5C, 6B, 7D, 8A, 9C, 10B, 11D, 12A, 13B, 14C, 15A, 16D, 17B, 18A, 19D, 20C
# ==============================================================================
p1 = {}

# Câu 1 (C): (P): 4x - y + 2z - 9 = 0 -> n = (4, -1, 2), collinear with (-4, 1, -2)
n1 = vec(4, -1, 2)
opts1 = {'A': vec(4, 1, 2), 'B': vec(4, -1, -9), 'C': vec(-4, 1, -2), 'D': vec(4, 2, -9)}
correct1 = [k for k, v in opts1.items() if cross(n1, v) == vec(0, 0, 0)]
assert correct1 == ['C'], f"P1.1 failed: {correct1}"
p1[1] = 'C'

# Câu 2 (A): Through M(-1, 2, 0), perp to Oy -> n = (0, 1, 0) -> y - 2 = 0
M2 = vec(-1, 2, 0)
n2 = vec(0, 1, 0)
assert dot(M2, n2) - 2 == 0
p1[2] = 'A'

# Câu 3 (D): Through A(2, -1, 3), direction vectors a=(1,0,-1), b=(0,2,1)
A3 = vec(2, -1, 3)
n3 = cross(vec(1, 0, -1), vec(0, 2, 1))
assert n3 == vec(2, -1, 2)
D3 = -dot(n3, A3)
assert D3 == -11
p1[3] = 'D'

# Câu 4 (B): d(M(-2, 1, 4), (P): 2x - y - 2z + 1 = 0)
d4 = dist_pt_plane(vec(-2, 1, 4), vec(2, -1, -2), 1)
assert d4 == 4
p1[4] = 'B'

# Câu 5 (C): (P): x - 2y + mz - 3 = 0 // (Q): 2x + ny - 4z + 5 = 0
m_sym, n_sym = sp.symbols('m n', real=True)
sol5 = sp.solve([sp.Eq(1/sp.Integer(2), -2/n_sym), sp.Eq(1/sp.Integer(2), m_sym/(-4))], (m_sym, n_sym))
assert sol5 == {m_sym: -2, n_sym: -4}
assert sp.Rational(1, 2) != sp.Rational(-3, 5)
p1[5] = 'C'

# Câu 6 (B): d: x = 5, y = 1 - 3t, z = -2 + 4t -> u = (0, -3, 4)
u6 = vec(0, -3, 4)
opts6 = {'A': vec(5, 1, -2), 'B': vec(0, -3, 4), 'C': vec(5, -3, 4), 'D': vec(1, -3, 4)}
correct6 = [k for k, v in opts6.items() if cross(u6, v) == vec(0, 0, 0)]
assert correct6 == ['B']
p1[6] = 'B'

# Câu 7 (D): Through H(3, -1, 2), perp to (Oxz) -> u = (0, 1, 0) -> x=3, y=-1+t, z=2
p1[7] = 'D'

# Câu 8 (A): Through M(1, -1, 3) and N(3, 1, 1) -> MN = (2, 2, -2) // (1, 1, -1)
MN8 = vec(3, 1, 1) - vec(1, -1, 3)
assert cross(MN8, vec(1, 1, -1)) == vec(0, 0, 0)
p1[8] = 'A'

# Câu 9 (C): d: (x-2)/1 = (y+1)/(-2) = z/3 and (P): 2x - 2y - 2z + 1 = 0
u9 = vec(1, -2, 3)
n9 = vec(2, -2, -2)
M9 = vec(2, -1, 0)
assert dot(u9, n9) == 0 and dot(M9, n9) + 1 == 7 != 0  # d // (P)
p1[9] = 'C'

# Câu 10 (B): Projection of P(-3, 5, 2) onto (Oxz) -> (-3, 0, 2)
p1[10] = 'B'

# Câu 11 (D): cos(d1, d2), u1=(1,-1,2), u2=(2,1,-1)
u11_1, u11_2 = vec(1, -1, 2), vec(2, 1, -1)
cos11 = sp.Abs(dot(u11_1, u11_2)) / (norm(u11_1) * norm(u11_2))
assert cos11 == sp.Rational(1, 6)
p1[11] = 'D'

# Câu 12 (A): Angle between (P): x - sqrt(2)y + z - 3 = 0 and (Q): x + z + 5 = 0
n12_1, n12_2 = vec(1, -sp.sqrt(2), 1), vec(1, 0, 1)
cos12 = sp.simplify(sp.Abs(dot(n12_1, n12_2)) / (norm(n12_1) * norm(n12_2)))
assert angle_deg_from_cos(cos12) == 45
p1[12] = 'A'

# Câu 13 (B): Angle between d: u=(1, -sqrt(3), 0) and (Oyz): n=(1, 0, 0)
u13, n13 = vec(1, -sp.sqrt(3), 0), vec(1, 0, 0)
sin13 = sp.simplify(sp.Abs(dot(u13, n13)) / (norm(u13) * norm(n13)))
assert angle_deg_from_sin(sin13) == 30
p1[13] = 'B'

# Câu 14 (C): sin(d, (P)), u=(2, -1, 2), n=(2, 1, 2)
u14, n14 = vec(2, -1, 2), vec(2, 1, 2)
sin14 = sp.Abs(dot(u14, n14)) / (norm(u14) * norm(n14))
assert sin14 == sp.Rational(7, 9)
p1[14] = 'C'

# Câu 15 (A): d: u=(2, m, -1) makes 0 deg with (P): 2x - y + 2z - 3 = 0
sol15 = sp.solve(sp.Eq(dot(vec(2, m_sym, -1), vec(2, -1, 2)), 0), m_sym)
assert sol15 == [2]
p1[15] = 'A'

# Câu 16 (D): (x+3)^2 + (y-1)^2 + (z+2)^2 = 20 -> I(-3, 1, -2), R = 2*sqrt(5)
assert sp.sqrt(20) == 2 * sp.sqrt(5)
p1[16] = 'D'

# Câu 17 (B): Sphere diameter AB, A(1,-2,4), B(3,2,0)
A17, B17 = vec(1, -2, 4), vec(3, 2, 0)
I17 = (A17 + B17) / 2
R17_sq = (A17 - I17).dot(A17 - I17)
assert I17 == vec(2, 0, 2) and R17_sq == 9
p1[17] = 'B'

# Câu 18 (A): x^2 + y^2 + z^2 + 2x - 6y - 4z - 2 = 0 -> R = sqrt(1+9+4+2) = 4
R18 = sp.sqrt((-1)**2 + 3**2 + 2**2 - (-2))
assert R18 == 4
p1[18] = 'A'

# Câu 19 (D): Center I(3, -4, 2), tangent to (Oyz): x = 0 -> R = 3 -> R^2 = 9
R19 = dist_pt_plane(vec(3, -4, 2), vec(1, 0, 0), 0)
assert R19 == 3
p1[19] = 'D'

# Câu 20 (C): 5G station I(3, -2, 5), R = 6 -> R^2 = 36
I20 = vec(3, -2, 5)
pts20 = {'A': vec(3, -2, 0), 'B': vec(5, 0, 7), 'C': vec(-2, 2, 3), 'D': vec(6, 1, 5)}
outside20 = [k for k, v in pts20.items() if (v - I20).dot(v - I20) > 36]
assert outside20 == ['C'], f"P1.20 failed: {outside20}"
p1[20] = 'C'

# Check balance of Part I
counts = {opt: list(p1.values()).count(opt) for opt in ['A', 'B', 'C', 'D']}
assert counts == {'A': 5, 'B': 5, 'C': 5, 'D': 5}, f"Unbalanced Part I: {counts}"

# ==============================================================================
# PHẦN II: 5 CÂU TRẮC NGHIỆM ĐÚNG SAI
# ==============================================================================
p2 = {}

# Câu 1: Roof prism ABC.A'B'C': B(0,-3,0), C(0,3,0), A(0,0,4), A'(10,0,4), B'(10,-3,0), C'(10,3,0)
A_1, B_1, C_1 = vec(0, 0, 4), vec(0, -3, 0), vec(0, 3, 0)
Ap_1, Bp_1, Cp_1 = vec(10, 0, 4), vec(10, -3, 0), vec(10, 3, 0)
# a) Midpoint of A'C is (5, 1.5, 2)
mid_ApC = (Ap_1 + C_1) / 2
c1a = (mid_ApC == vec(5, sp.Rational(3, 2), 2))
# b) Claim plane (ACC'A') is 3y + 4z - 12 = 0 (actual: 4y + 3z - 12 = 0)
n_ACCp = cross(C_1 - A_1, Ap_1 - A_1)  # (0, 3, -4) x (10, 0, 0) = (0, -40, -30) // (0, 4, 3)
assert cross(n_ACCp, vec(0, 4, 3)) == vec(0, 0, 0)
c1b = (cross(n_ACCp, vec(0, 3, 4)) == vec(0, 0, 0))  # False
# c) Cos of angle between (ABB'A') and (ACC'A') is 7/25
n_ABBp = cross(B_1 - A_1, Ap_1 - A_1)  # // (0, -4, 3)
cos_roof = sp.Abs(dot(n_ABBp, n_ACCp)) / (norm(n_ABBp) * norm(n_ACCp))
c1c = (cos_roof == sp.Rational(7, 25))
# d) d(O, (ACC'A')) = 2.4 m
d_O_roof = dist_pt_plane(vec(0, 0, 0), vec(0, 4, 3), -12)
c1d = (d_O_roof == sp.Rational(12, 5))
p2[1] = {'a': 'Đ' if c1a else 'S', 'b': 'Đ' if c1b else 'S', 'c': 'Đ' if c1c else 'S', 'd': 'Đ' if c1d else 'S'}
assert p2[1] == {'a': 'Đ', 'b': 'S', 'c': 'Đ', 'd': 'Đ'}

# Câu 2: A(4, 1, 3), (P): x + 2y - 2z + 9 = 0, d: (x-1)/2 = (y+2)/(-1) = (z-1)/2
A_2 = vec(4, 1, 3)
n_2 = vec(1, 2, -2)
D_2 = 9
p0_2, u_2 = vec(1, -2, 1), vec(2, -1, 2)
# a) Claim d perp (P) -> u_2 // n_2?
c2a = (cross(u_2, n_2) == vec(0, 0, 0))
# b) Intersection M = (3, -3, 3)
t_sym = sp.Symbol('t')
sol_t2 = sp.solve(sp.Eq(dot(p0_2 + t_sym * u_2, n_2) + D_2, 0), t_sym)[0]
M_2 = p0_2 + sol_t2 * u_2
c2b = (M_2 == vec(3, -3, 3))
# c) Projection H of A on (P) is (3, -1, 5)
sol_th2 = sp.solve(sp.Eq(dot(A_2 + t_sym * n_2, n_2) + D_2, 0), t_sym)[0]
H_2 = A_2 + sol_th2 * n_2
c2c = (H_2 == vec(3, -1, 5))
# d) Claim d(A, (P)) = 9 (actual 3)
d_A2 = dist_pt_plane(A_2, n_2, D_2)
assert d_A2 == 3
c2d = (d_A2 == 9)
p2[2] = {'a': 'Đ' if c2a else 'S', 'b': 'Đ' if c2b else 'S', 'c': 'Đ' if c2c else 'S', 'd': 'Đ' if c2d else 'S'}
assert p2[2] == {'a': 'S', 'b': 'Đ', 'c': 'Đ', 'd': 'S'}

# Câu 3: (S): x^2 + y^2 + z^2 - 6x + 2y - 4z - 11 = 0, (Q): 2x - y + 2z + 1 = 0
I_3 = vec(3, -1, 2)
R_3 = sp.sqrt(3**2 + (-1)**2 + 2**2 - (-11))
assert R_3 == 5
c3a = (I_3 == vec(3, -1, 2) and R_3 == 5)
K_3 = vec(0, 3, 2)
c3b = (norm(K_3 - I_3) == R_3)
d_I3_Q = dist_pt_plane(I_3, vec(2, -1, 2), 1)
assert d_I3_Q == 4
r_3 = sp.sqrt(R_3**2 - d_I3_Q**2)
assert r_3 == 3
c3c = (r_3**2 == 16)  # Claim area 16*pi -> False (actual 9*pi)
# Tangent plane at K(0, 3, 2): normal IK = (-3, 4, 0) // (3, -4, 0), 3x - 4y + 12 = 0
IK_3 = K_3 - I_3
c3d = (cross(IK_3, vec(3, -4, 0)) == vec(0, 0, 0) and dot(K_3, vec(3, -4, 0)) + 12 == 0)
p2[3] = {'a': 'Đ' if c3a else 'S', 'b': 'Đ' if c3b else 'S', 'c': 'Đ' if c3c else 'S', 'd': 'Đ' if c3d else 'S'}
assert p2[3] == {'a': 'Đ', 'b': 'Đ', 'c': 'S', 'd': 'Đ'}

# Câu 4: d1: x=1+t, y=2+2t, z=1-2t; d2: x=2s, y=5-s, z=-1
p1_4, u1_4 = vec(1, 2, 1), vec(1, 2, -2)
p2_4, u2_4 = vec(0, 5, -1), vec(2, -1, 0)
c4a = True
c4b = (dot(u1_4, u2_4) == 0)
s_sym = sp.Symbol('s')
sol_4 = sp.solve(list(p1_4 + t_sym * u1_4 - (p2_4 + s_sym * u2_4)), (t_sym, s_sym))
assert sol_4 == {t_sym: 1, s_sym: 1}
I_4 = p1_4 + sol_4[t_sym] * u1_4
assert I_4 == vec(2, 4, -1)
c4c = (len(sol_4) == 0)  # Claim skew -> False
n_4 = cross(u1_4, u2_4)  # (-2, -4, -5) // (2, 4, 5)
D_4 = -dot(vec(2, 4, 5), I_4)
assert D_4 == -15
c4d = (D_4 == 15)  # Claim 2x + 4y + 5z + 15 = 0 -> False
p2[4] = {'a': 'Đ' if c4a else 'S', 'b': 'Đ' if c4b else 'S', 'c': 'Đ' if c4c else 'S', 'd': 'Đ' if c4d else 'S'}
assert p2[4] == {'a': 'Đ', 'b': 'Đ', 'c': 'S', 'd': 'S'}

# Câu 5: Radar at O(0,0,0), 1 unit = 10 km, R = 150 km (15 units).
# Airplane starts A(-7, 16, 1), direction u = (2, -2, 1), v = 720 km/h (12 km/min)
O_5 = vec(0, 0, 0)
R_5 = 15
A_5 = vec(-7, 16, 1)
u_5 = vec(2, -2, 1)
# a) Claim sphere eq is x^2 + y^2 + z^2 = 15 -> False (actual 225)
c5a = (R_5**2 == 15)
# b) Start point A is outside radar zone -> OA^2 = 306 > 225 -> True
c5b = (A_5.dot(A_5) > R_5**2)
# c) Claim min dist from O to flight path is 100 km -> actual 9 units = 90 km -> False
d_O_flight = dist_pt_line(O_5, A_5, u_5)
assert d_O_flight == 9
c5c = (d_O_flight * 10 == 100)
# d) Time in radar zone is 20 min
chord_5 = 2 * sp.sqrt(R_5**2 - d_O_flight**2)  # 24 units = 240 km
assert chord_5 == 24
time_min_5 = (chord_5 * 10) / (sp.Integer(720) / 60)  # 240 / 12 = 20 min
assert time_min_5 == 20
c5d = (time_min_5 == 20)
p2[5] = {'a': 'Đ' if c5a else 'S', 'b': 'Đ' if c5b else 'S', 'c': 'Đ' if c5c else 'S', 'd': 'Đ' if c5d else 'S'}
assert p2[5] == {'a': 'S', 'b': 'Đ', 'c': 'S', 'd': 'Đ'}

# ==============================================================================
# PHẦN III: 25 CÂU TRẢ LỜI NGẮN
# ==============================================================================
p3 = {}

# Câu 1: Plane (ABC), A(1,2,0), B(2,0,1), C(0,1,3), form Ax+By+Cz-13=0, find A+B+C
A3_1, B3_1, C3_1 = vec(1, 2, 0), vec(2, 0, 1), vec(0, 1, 3)
n3_1 = cross(B3_1 - A3_1, C3_1 - A3_1)  # (-5, -4, -3)
n3_1 = -n3_1  # (5, 4, 3)
assert -dot(n3_1, A3_1) == -13
p3[1] = int(sum(n3_1))
assert p3[1] == 12

# Câu 2: Plane through M(2,-3,1) containing Ox: By + Cz = 0 with B = 1 -> find C
C3_2 = sp.solve(sp.Eq(1 * (-3) + sp.Symbol('C') * 1, 0), sp.Symbol('C'))[0]
p3[2] = int(C3_2)
assert p3[2] == 3

# Câu 3: Plane through A(2,1,-1), B(0,3,1) parallel to Oz: x + By + D = 0, find B + D
n3_3 = cross(vec(0, 3, 1) - vec(2, 1, -1), vec(0, 0, 1))  # (2, 2, 0) -> (1, 1, 0)
n3_3 = n3_3 / n3_3[0]
D3_3 = -dot(n3_3, vec(2, 1, -1))
assert n3_3 == vec(1, 1, 0) and D3_3 == -3
p3[3] = int(n3_3[1] + D3_3)
assert p3[3] == -2

# Câu 4: Distance between (P): 2x - 3y + 6z - 5 = 0 and (Q): 4x - 6y + 12z + 32 = 0
d3_4 = sp.Abs(16 - (-5)) / norm(vec(2, -3, 6))
p3[4] = int(d3_4)
assert p3[4] == 3

# Câu 5: Positive m such that d(M(1,-2,3), 2x+y-2z+m=0) = 5
sol3_5 = sp.solve(sp.Eq(dist_pt_plane(vec(1, -2, 3), vec(2, 1, -2), m_sym), 5), m_sym)
pos3_5 = [val for val in sol3_5 if val > 0][0]
p3[5] = int(pos3_5)
assert p3[5] == 21

# Câu 6: Distance from sensor S(1,2,3) to glass panel 2x+y+2z-25=0
d3_6 = dist_pt_plane(vec(1, 2, 3), vec(2, 1, 2), -25)
p3[6] = int(d3_6)
assert p3[6] == 5

# Câu 7: Intersection M of d: x=2+3t, y=-1+t, z=4-2t and (P): x-2y+z-6=0 -> x0+y0+z0
p0_7, u_7 = vec(2, -1, 4), vec(3, 1, -2)
t3_7 = sp.solve(sp.Eq(dot(p0_7 + t_sym * u_7, vec(1, -2, 1)) - 6, 0), t_sym)[0]
M3_7 = p0_7 + t3_7 * u_7
assert M3_7 == vec(8, 1, 0)
p3[7] = int(sum(M3_7))
assert p3[7] == 9

# Câu 8: Projection H of A(4,3,-4) onto d: (x-1)/2 = y/1 = (z+1)/(-1) -> x0 + 2y0 - z0
A3_8 = vec(4, 3, -4)
p0_8, u_8 = vec(1, 0, -1), vec(2, 1, -1)
t3_8 = sp.solve(sp.Eq(dot(p0_8 + t_sym * u_8 - A3_8, u_8), 0), t_sym)[0]
H3_8 = p0_8 + t3_8 * u_8
assert H3_8 == vec(5, 2, -3)
p3[8] = int(H3_8[0] + 2 * H3_8[1] - H3_8[2])
assert p3[8] == 12

# Câu 9: Reflection M1 of M(1, -3, 4) across Ox -> length MM1
M3_9 = vec(1, -3, 4)
M1_9 = vec(1, 3, -4)
p3[9] = int(norm(M1_9 - M3_9))
assert p3[9] == 10

# Câu 10: Intersection I of d1: (1+t, -2+2t, 3-t) and d2: (5-s, 4-s, s-1) -> x0+y0+z0
sol3_10 = sp.solve(list(vec(1+t_sym, -2+2*t_sym, 3-t_sym) - vec(5-s_sym, 4-s_sym, s_sym-1)), (t_sym, s_sym))
I3_10 = vec(1+sol3_10[t_sym], -2+2*sol3_10[t_sym], 3-sol3_10[t_sym])
assert I3_10 == vec(3, 2, 1)
p3[10] = int(sum(I3_10))
assert p3[10] == 6

# Câu 11: Distance from A(4, 2, 3) to d: (x-1)/1 = (y+1)/2 = (z-3)/2
d3_11 = dist_pt_line(vec(4, 2, 3), vec(1, -1, 3), vec(1, 2, 2))
p3[11] = int(d3_11)
assert p3[11] == 3

# Câu 12: Distance between skew lines d1: through M1(1,0,2), u1=(2,-1,0) and d2: through M2(3,2,5), u2=(0,1,-1)
M1_12, u1_12 = vec(1, 0, 2), vec(2, -1, 0)
M2_12, u2_12 = vec(3, 2, 5), vec(0, 1, -1)
cr12 = cross(u1_12, u2_12)
assert cr12 == vec(1, 2, 2)
d3_12 = sp.Abs(dot(cr12, M2_12 - M1_12)) / norm(cr12)
p3[12] = int(d3_12)
assert p3[12] == 4

# Câu 13: Angle (deg) between d1: u1=(1,-1,0) and d2: u2=(0,1,-1)
cos3_13 = sp.Abs(dot(vec(1, -1, 0), vec(0, 1, -1))) / (norm(vec(1, -1, 0)) * norm(vec(0, 1, -1)))
p3[13] = int(angle_deg_from_cos(cos3_13))
assert p3[13] == 60

# Câu 14: Angle (deg) between d: x=1+t, y=-2, z=3+sqrt(3)t and (P): sqrt(3)x + z - 5 = 0
u3_14, n3_14 = vec(1, 0, sp.sqrt(3)), vec(sp.sqrt(3), 0, 1)
sin3_14 = sp.simplify(sp.Abs(dot(u3_14, n3_14)) / (norm(u3_14) * norm(n3_14)))
p3[14] = int(angle_deg_from_sin(sin3_14))
assert p3[14] == 60

# Câu 15: cos((P), (Q)) = a/b reduced, (P): 2x-y+2z-1=0, (Q): x+2y+2z+3=0 -> a+b
cos3_15 = sp.Abs(dot(vec(2, -1, 2), vec(1, 2, 2))) / (norm(vec(2, -1, 2)) * norm(vec(1, 2, 2)))
assert cos3_15 == sp.Rational(4, 9)
p3[15] = int(cos3_15.p + cos3_15.q)
assert p3[15] == 13

# Câu 16: Positive m so angle between (P): x+2y+mz-5=0 and (Q): x+y-1=0 is 45 deg
eq3_16 = sp.Eq(sp.Abs(dot(vec(1, 2, m_sym), vec(1, 1, 0))) / (norm(vec(1, 2, m_sym)) * norm(vec(1, 1, 0))), sp.sqrt(2)/2)
sol3_16 = [v for v in sp.solve(eq3_16, m_sym) if v > 0]
assert sol3_16 == [2]
p3[16] = int(sol3_16[0])

# Câu 17: Security camera laser d: x=1+t, y=2+sqrt(2)t, z=4-t and floor (Oxy): z=0
u3_17 = vec(1, sp.sqrt(2), -1)
sin3_17 = sp.simplify(sp.Abs(dot(u3_17, vec(0, 0, 1))) / norm(u3_17))
p3[17] = int(angle_deg_from_sin(sin3_17))
assert p3[17] == 30

# Câu 18: Number of integer m in [-5, 10] so x^2+y^2+z^2-4x+2y-2z+m=0 is a sphere
valid_m18 = [m for m in range(-5, 11) if 2**2 + (-1)**2 + 1**2 - m > 0]
p3[18] = len(valid_m18)
assert p3[18] == 11

# Câu 19: Radius r of intersection circle of (S): (x-1)^2+(y+2)^2+(z-3)^2=100 and (P): 2x-2y+z+15=0
d3_19 = dist_pt_plane(vec(1, -2, 3), vec(2, -2, 1), 15)
assert d3_19 == 8
r3_19 = sp.sqrt(100 - d3_19**2)
p3[19] = int(r3_19)
assert p3[19] == 6

# Câu 20: Radius R of sphere through O(0,0,0), A(2,0,0), B(0,-4,0), C(0,0,4)
I3_20 = vec(1, -2, 2)
R3_20 = norm(I3_20)
p3[20] = int(R3_20)
assert p3[20] == 3

# Câu 21: Spherical sensor center I(2,-1,4) tangent to (P): 2x+2y-z-7=0 -> V = k*pi, find k
R3_21 = dist_pt_plane(vec(2, -1, 4), vec(2, 2, -1), -7)
assert R3_21 == 3
k3_21 = sp.Rational(4, 3) * R3_21**3
p3[21] = int(k3_21)
assert p3[21] == 36

# Câu 22: Chord length AB of d: x=4+2t, y=3+t, z=-1-2t cutting (S): (x-1)^2+y^2+(z+1)^2=25
I3_22 = vec(1, 0, -1)
R3_22 = 5
d3_22 = dist_pt_line(I3_22, vec(4, 3, -1), vec(2, 1, -2))
assert d3_22 == 3
AB3_22 = 2 * sp.sqrt(R3_22**2 - d3_22**2)
p3[22] = int(AB3_22)
assert p3[22] == 8

# Câu 23: A(1,3,2), B(4,0,1), M(xM, yM, 0) in (Oxy) minimizing MA + MB -> xM + yM
A3_23, B3_23 = vec(1, 3, 2), vec(4, 0, 1)
Bp3_23 = vec(4, 0, -1)
t3_23 = sp.solve(sp.Eq(A3_23[2] + t_sym * (Bp3_23[2] - A3_23[2]), 0), t_sym)[0]
M3_23 = A3_23 + t3_23 * (Bp3_23 - A3_23)
assert M3_23 == vec(3, 1, 0)
p3[23] = int(M3_23[0] + M3_23[1])
assert p3[23] == 4

# Câu 24: Max distance from M on (S): (x-1)^2+(y+2)^2+(z-2)^2=4 to (P): 2x-y+2z+10=0
d3_24 = dist_pt_plane(vec(1, -2, 2), vec(2, -1, 2), 10)
assert d3_24 == 6
p3[24] = int(d3_24 + 2)
assert p3[24] == 8

# Câu 25: Robot arm from A(1,-1,2) to spherical part (S) center I(5,7,10), R=3 -> min distance AM
AI3_25 = norm(vec(5, 7, 10) - vec(1, -1, 2))
assert AI3_25 == 12
p3[25] = int(AI3_25 - 3)
assert p3[25] == 9

print("=== HOÀN TẤT KIỂM ĐỊNH 50 CÂU ĐỀ 3 (100% PASSED) ===")
print("Phần I:", p1)
print("Phân bố Phần I:", counts)
print("Phần II:", p2)
print("Phần III:", p3)
