"""Kiểm logic tách và bốc câu của boc_cau_vector.py, không cần mở PDF."""
import random
import unittest

import boc_cau_vector as bc

MARGIN = (40, 780)
HEIGHTS = {0: 842.0, 1: 842.0}


def line(page, y, text, x=42, h=14):
    return bc.Block(page, x, y, y + h, text)


class TextHelpers(unittest.TestCase):
    def test_fold_bo_dau_va_chu_d(self):
        self.assertEqual(bc.fold("Tích vô hướng ĐỀ"), "tich vo huong de")

    def test_classify_type(self):
        tn = "Câu 1: Cho A. một B. hai C. ba D. bốn"
        ds = "Câu 2: Cho tam giác\na) đúng\nb) sai\nc) đúng\nd) sai"
        self.assertEqual(bc.classify_type(tn), "TN")
        self.assertEqual(bc.classify_type(ds), "DS")
        self.assertEqual(bc.classify_type("Bài tập 1: Tính độ dài"), "TL")

    def test_proof_detection_khong_bat_nham_chu_khac(self):
        self.assertTrue(bc.is_proof("Bài tập 3: Chứng minh rằng AB + CD = 0"))
        self.assertTrue(bc.is_proof("CMR ba điểm thẳng hàng"))
        self.assertFalse(bc.is_proof("Tính giá trị nhỏ nhất của biểu thức"))

    def test_topics_va_hard(self):
        text = "Trong mặt phẳng Oxy tìm m để tập hợp điểm M là đường tròn, giá trị lớn nhất"
        self.assertIn("toa_do", bc.detect_topics(text))
        self.assertGreaterEqual(bc.hard_score(text), 5)
        self.assertEqual(bc.hard_score("Cho hình vuông ABCD. Tính AB."), 0)
        self.assertLessEqual(bc.hard_score(text * 20), 8)


class Segmentation(unittest.TestCase):
    def test_cat_o_loi_giai_va_o_cau_ke(self):
        blocks = [
            line(0, 100, "Câu 1: Cho tam giác ABC với M là trung điểm của BC, tính độ dài."),
            line(0, 140, "A. 1 B. 2 C. 3 D. 4"),
            line(0, 200, "Lời giải"),
            line(0, 220, "Ta có MA = 1, nội dung lời giải không được lọt vào đề."),
            line(0, 400, "Câu 2: Cho hình vuông ABCD cạnh a, tính tích vô hướng AB.AC."),
        ]
        regions = bc.segment_questions(blocks, HEIGHTS, MARGIN)
        self.assertEqual([r.qnum for r in regions], [1, 2])
        self.assertEqual(regions[0].segments, [(0, 98, 198)])
        self.assertNotIn("lời giải", regions[0].text)
        self.assertEqual(regions[1].segments[0][0], 0)

    def test_nhieu_cau_trong_cung_mot_khoi_van_tach_theo_dong(self):
        blocks = [
            line(0, 100, "Câu 13. Cho tam giác ABC có trọng tâm G, khẳng định nào đúng?"),
            line(0, 160, "Câu 14. Cho hình vuông ABCD cạnh a, gọi M là trung điểm AB."),
        ]
        self.assertEqual([r.qnum for r in bc.segment_questions(blocks, HEIGHTS, MARGIN)], [13, 14])

    def test_cau_keo_sang_trang_sau(self):
        blocks = [
            line(0, 700, "Câu 5: Cho tam giác ABC có AB = 3, AC = 4, tính độ dài trung tuyến."),
            line(1, 60, "A. 1 B. 2 C. 3 D. 4"),
            line(1, 300, "Câu 6: Cho hình thoi ABCD có cạnh bằng 2a, góc 60 độ."),
        ]
        regions = bc.segment_questions(blocks, HEIGHTS, MARGIN)
        self.assertEqual([seg[0] for seg in regions[0].segments], [0, 1])
        self.assertEqual(regions[0].segments[1][1], MARGIN[0])

    def test_bo_dau_trang_chan_trang(self):
        blocks = [
            line(0, 15, "Câu 99: nằm ở đầu trang, bị coi là tiêu đề trang, phải bỏ qua hoàn toàn."),
            line(0, 100, "Câu 1: Cho tam giác ABC có M là trung điểm BC, chứng tỏ hai vectơ bằng nhau."),
            line(0, 810, "Page 9 Sưu tầm và biên soạn"),
        ]
        regions = bc.segment_questions(blocks, HEIGHTS, MARGIN)
        self.assertEqual([r.qnum for r in regions], [1])

    def test_phan_va_dang_duoc_ghi_lai(self):
        blocks = [
            line(0, 60, "Dạng 3: Điểm thoả mãn đẳng thức vectơ"),
            line(0, 90, "PHẦN II. Câu trắc nghiệm đúng sai."),
            line(0, 120, "Câu 1: Cho tam giác ABC, M là điểm thỏa mãn đẳng thức sau đây."),
            line(0, 200, "PHẦN III. Câu trắc nghiệm trả lời ngắn"),
            line(0, 230, "Câu 1: Cho hình bình hành ABCD, tìm số điểm M thỏa mãn điều kiện."),
        ]
        first, second = bc.segment_questions(blocks, HEIGHTS, MARGIN)
        self.assertEqual((first.section, second.section), ("II", "III"))
        self.assertIn("Dạng 3", first.heading)
        self.assertEqual(bc.SECTION_TYPE[second.section], "TLN")

    def test_vung_qua_cao_hoac_qua_ngan_bi_loai(self):
        blocks = [
            line(0, 100, "Câu 1: ngắn"),
            line(0, 300, "Câu 2: Cho tam giác ABC có trọng tâm G, chứng minh rằng điều cần chứng minh."),
        ]
        regions = bc.segment_questions(blocks, HEIGHTS, MARGIN)
        self.assertEqual([r.qnum for r in regions], [2])


def make_candidate(cid, qtype="TN", topics=("tich_so",), hard=0):
    return bc.Candidate(cid=cid, source="NL", page=1, qnum=1, qtype=qtype, topics=list(topics),
                        hard=hard, proof=False, snippet="")


class Picking(unittest.TestCase):
    def setUp(self):
        self.slot = {"slot": "I.1", "part": "I", "topics": ["tich_so"], "types": ["TN"], "min_hard": 3}

    def test_noi_nguong_khi_thieu_cau_kho(self):
        pool = [make_candidate(f"c{i}", hard=h) for i, h in enumerate([0, 1, 1, 2])]
        picked = bc.pick_for_slot(pool, self.slot, set(), random.Random(1), per_slot=2)
        self.assertEqual(len(picked), 2)

    def test_loc_dung_loai_va_chu_de(self):
        pool = [make_candidate("a", qtype="DS", hard=5), make_candidate("b", topics=("toa_do",), hard=5),
                make_candidate("c", hard=1)]
        picked = bc.pick_for_slot(pool, self.slot, set(), random.Random(1), per_slot=2)
        self.assertEqual([c.cid for c in picked], ["c"])

    def test_khong_dung_lai_cau_da_bốc_va_co_seed(self):
        pool = [make_candidate(f"c{i}", hard=3) for i in range(12)]
        used = set()
        first = bc.pick_for_slot(pool, self.slot, used, random.Random(7), per_slot=2)
        second = bc.pick_for_slot(pool, self.slot, used, random.Random(7), per_slot=2)
        self.assertFalse({c.cid for c in first} & {c.cid for c in second})
        again = bc.pick_for_slot(pool, self.slot, set(), random.Random(7), per_slot=2)
        self.assertEqual([c.cid for c in first], [c.cid for c in again])

    def test_ke_hoach_mac_dinh_du_21_vi_tri(self):
        counts = {part: sum(1 for s in bc.DEFAULT_PLAN if s["part"] == part) for part in ("I", "II", "III", "IV")}
        self.assertEqual(counts, {"I": 12, "II": 2, "III": 4, "IV": 3})


if __name__ == "__main__":
    unittest.main()
