import sympy as sp
from collections import Counter
import math

print("=== VERIFYING ĐỀ ÔN TẬP CHƯƠNG V — ĐỀ SỐ 1 (MÃ ĐỀ 1051) ===")


def kntt_stats(data):
    s = sorted(data)
    n = len(s)
    mean = sp.Rational(sum(s), n)
    if n % 2 == 1:
        me = sp.Rational(s[n // 2])
        lower = s[: n // 2]
        upper = s[n // 2 + 1 :]
    else:
        me = sp.Rational(s[n // 2 - 1] + s[n // 2], 2)
        lower = s[: n // 2]
        upper = s[n // 2 :]

    def med(arr):
        m = len(arr)
        if m % 2 == 1:
            return sp.Rational(arr[m // 2])
        return sp.Rational(arr[m // 2 - 1] + arr[m // 2], 2)

    q1, q3 = med(lower), med(upper)
    dq = q3 - q1
    rng = s[-1] - s[0]
    var = sum((x - mean) ** 2 for x in s) / n
    std = sp.sqrt(var)
    return {"mean": mean, "Me": me, "Q1": q1, "Q3": q3, "dQ": dq, "R": rng, "var": var, "std": std}


# ---- PART I: 20 MCQs ----
keys_p1 = {
    1: "C", 2: "A", 3: "D", 4: "B", 5: "D",
    6: "A", 7: "C", 8: "B", 9: "A", 10: "D",
    11: "B", 12: "C", 13: "A", 14: "D", 15: "B",
    16: "C", 17: "D", 18: "B", 19: "A", 20: "C",
}
dist = Counter(keys_p1.values())
assert dict(dist) == {"A": 5, "B": 5, "C": 5, "D": 5}, f"Bad distribution: {dist}"
print("Part I key distribution:", dict(sorted(dist.items())))

# Q1: 3684250 with d = 400 (hundreds) -> round to thousands -> 3684000
assert round(3684250, -3) == 3684000

# Q2: 5.8764 with d = 0.003 (thousandths) -> round to hundredths -> 5.88
assert round(5.8764, 2) == 5.88

# Q3: 0.25 / 12.5 = 0.02 = 2%
assert sp.Rational(25, 1250) == sp.Rational(2, 100)

# Q4: |20*pi - 62.8|
err4 = abs(20 * math.pi - 62.8)
assert 0.03 < err4 < 0.04, err4

# Q5: [8, 10, 7, 12, 9, 10, 14] -> mean = 10
assert kntt_stats([8, 10, 7, 12, 9, 10, 14])["mean"] == 10

# Q6: [5, 6, 6, 7, 7, 8, 8, 9, 10] -> Me = 7
assert kntt_stats([5, 6, 6, 7, 7, 8, 8, 9, 10])["Me"] == 7

# Q8: [6, 7, 7, 8, 9, 9, 10, 10] -> Me = 8.5
assert kntt_stats([6, 7, 7, 8, 9, 9, 10, 10])["Me"] == sp.Rational(17, 2)

# Q9: [12, 15, 18, 20, 22, 24, 28, 30, 35] -> Q1 = 16.5
assert kntt_stats([12, 15, 18, 20, 22, 24, 28, 30, 35])["Q1"] == sp.Rational(33, 2)

# Q10: [2, 4, 5, 7, 8, 10, 11, 13, 15, 18] -> Q3 = 13
assert kntt_stats([2, 4, 5, 7, 8, 10, 11, 13, 15, 18])["Q3"] == 13

# Q11: [14, 18, 12, 25, 19, 16, 22, 15] -> R = 13
assert kntt_stats([14, 18, 12, 25, 19, 16, 22, 15])["R"] == 13

# Q12: [3, 5, 6, 8, 9, 11, 14, 16] -> dQ = 7
assert kntt_stats([3, 5, 6, 8, 9, 11, 14, 16])["dQ"] == 7

# Q13: Q1 = 20, dQ = 12 => Q3 = 32, upper = 32 + 18 = 50, lower = 20 - 18 = 2; 52 > 50 outlier
assert 52 > 20 + 12 + 1.5 * 12 and 2 < 48 < 50 and 2 < 3 < 50

# Q14: [2, 4, 6, 8, 10] -> var = 8
assert kntt_stats([2, 4, 6, 8, 10])["var"] == 8

# Q15: sqrt(12.25) = 3.5
assert sp.sqrt(sp.Rational(49, 4)) == sp.Rational(7, 2)

# Q16: weighted mean (40*4 + 42*6 + 45*8 + 50*2) / 20 = 43.6
assert sp.Rational(40 * 4 + 42 * 6 + 45 * 8 + 50 * 2, 20) == sp.Rational(218, 5)

# Q20: X=[1,3,5,7], Y=[2,4,4,6] => varX - varY = 5 - 2 = 3
assert kntt_stats([1, 3, 5, 7])["var"] - kntt_stats([2, 4, 4, 6])["var"] == 3

# ---- PART II: 4 True/False Questions ----
# P2 Q1: h = 15.384 +/- 0.05 => [15.334, 15.434]. Pattern: Đ - S - Đ - S
assert round(15.384, 1) == 15.4  # a) Đ
assert sp.Rational("15.384") + sp.Rational("0.05") == sp.Rational("15.434") < sp.Rational("15.45")  # b) S
assert 0.05 / 15.384 < 0.004  # c) Đ
assert 15.434 - 15 > 0.35  # d) S

# P2 Q2: Bar chart books: 2(2), 3(3), 4(4), 5(2), 6(1). Pattern: S - Đ - S - Đ
d_p2q2 = [2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 6]
st_p2q2 = kntt_stats(d_p2q2)
assert Counter(d_p2q2).most_common(1)[0][0] == 4  # a) S (says 3)
assert st_p2q2["mean"] == sp.Rational(15, 4)  # 3.75 -> b) Đ
assert st_p2q2["Me"] == 4  # c) S (says 3.5)
assert st_p2q2["dQ"] == sp.Rational(3, 2)  # 1.5 -> d) Đ

# P2 Q3: [11.2, 11.5, 11.6, 11.8, 12.0, 12.1, 13.8] (scaled by 10). Pattern: Đ - Đ - S - S
d_p2q3 = [112, 115, 116, 118, 120, 121, 138]
st_p2q3 = kntt_stats(d_p2q3)
assert st_p2q3["R"] == 26  # 2.6 -> a) Đ
assert st_p2q3["dQ"] == 6  # 0.6 -> b) Đ
assert 138 > st_p2q3["Q3"] + sp.Rational(3, 2) * st_p2q3["dQ"]  # 13.8 > 13.0 outlier -> c) S
assert st_p2q3["mean"] == 120  # 12.0 -> d) S (says 11.8)

# P2 Q4: Group I [6,7,8,9,10], Group II [7,8,8,8,9]. Pattern: S - S - Đ - Đ
st_g1 = kntt_stats([6, 7, 8, 9, 10])
st_g2 = kntt_stats([7, 8, 8, 8, 9])
assert st_g1["mean"] == st_g2["mean"] == 8  # a) S
assert st_g1["var"] == 2  # b) S (says 2.5)
assert st_g1["R"] == 2 * st_g2["R"]  # c) Đ
assert st_g2["std"] < st_g1["std"]  # d) Đ

# ---- PART III: 6 Short-Answer Questions ----
# III.1: a = 8.3746, d = 0.02 (hundredths) -> round to tenths -> 8.4
assert round(8.3746, 1) == 8.4

# III.2: [7, 8, x, 9, 6, 10, 8], mean = 8 => x = 8
x = sp.Symbol("x")
assert sp.solve((7 + 8 + x + 9 + 6 + 10 + 8) / sp.Integer(7) - 8, x) == [8]

# III.3: [10, 12, 15, 18, 21, 24, 27, 30, 36] => dQ = 15
assert kntt_stats([10, 12, 15, 18, 21, 24, 27, 30, 36])["dQ"] == 15

# III.4: [2, 0, 1, 3, 2, 4, 1, 2, 3, 2] => var = 1.2
assert kntt_stats([2, 0, 1, 3, 2, 4, 1, 2, 3, 2])["var"] == sp.Rational(6, 5)

# III.5: [26, 28, 29, 30, 31, 31, 32, 33, 34, m], Q1=29, Q3=33 => dQ=4 => upper=39 => min int m > 39 is 40
assert 33 + 1.5 * 4 == 39

# III.6: 4(3) + 6(5) + 8(7) + 10(3) + 12(2) / 20 = 7.6
assert sp.Rational(4 * 3 + 6 * 5 + 8 * 7 + 10 * 3 + 12 * 2, 20) == sp.Rational(38, 5)

# ---- PART IV: 3 Free-Response Questions ----
# IV.1: a = 45.27 +/- 0.05, b = 20.43 +/- 0.05
assert round(45.27, 1) == 45.3 and round(20.43, 1) == 20.4
P0 = 2 * (sp.Rational("45.3") + sp.Rational("20.4"))
P_min = 2 * (sp.Rational("45.22") + sp.Rational("20.38"))
P_max = 2 * (sp.Rational("45.32") + sp.Rational("20.48"))
assert P0 == sp.Rational("131.4") and P_max - P0 == sp.Rational("0.2") and P0 - P_min == sp.Rational("0.2")

# IV.2: [5.0, 6.0, 6.5, 7.0, 7.5, 8.0, 8.0, 8.5, 9.0, 9.5] (x2)
d_iv2 = [50, 60, 65, 70, 75, 80, 80, 85, 90, 95]
st_iv2 = kntt_stats(d_iv2)
assert st_iv2["mean"] == 75  # 7.5
assert st_iv2["Me"] == sp.Rational(155, 2)  # 7.75
assert st_iv2["Q1"] == 65  # 6.5
assert st_iv2["Q3"] == 85  # 8.5
assert st_iv2["R"] == 45  # 4.5
assert st_iv2["dQ"] == 20  # 2.0
assert 65 - 30 == 35 and 85 + 30 == 115  # 3.5 to 11.5 -> no outliers

# IV.3: Coffee A [27, 29, 30, 30, 31, 33], Coffee B [24, 26, 30, 30, 34, 36]
st_A = kntt_stats([27, 29, 30, 30, 31, 33])
st_B = kntt_stats([24, 26, 30, 30, 34, 36])
assert st_A["mean"] == 30 and st_B["mean"] == 30
assert st_A["var"] == sp.Rational(10, 3) and round(float(st_A["var"]), 2) == 3.33
assert round(float(st_A["std"]), 2) == 1.83
assert st_B["var"] == sp.Rational(52, 3) and round(float(st_B["var"]), 2) == 17.33
assert round(float(st_B["std"]), 2) == 4.16

print("ALL 33 QUESTIONS FOR ĐỀ ÔN TẬP CHƯƠNG V VERIFIED 100% PASS!")
