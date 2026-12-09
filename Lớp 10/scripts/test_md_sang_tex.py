"""Kiểm parser của md_sang_tex_on_thi.py không làm rơi dòng nối tiếp."""
import unittest

import md_sang_tex_on_thi as m


class DongNoiTiep(unittest.TestCase):
    def test_dong_khong_thut_le_van_thuoc_truong_truoc(self):
        text = "\n".join([
            "### I.1",
            "- Đề: Có bao nhiêu khẳng định đúng?",
            "(I) $S = pr$",
            "",
            "(II) $S = p/r$",
            "- A. $1$. B. $2$. C. $3$. D. $4$.",
            "- Đáp án: A",
            "- Lời giải: Bước một.",
            "Bước hai.",
        ])
        fields = m.parse_markdown(text)[0].fields
        self.assertIn("(I) $S = pr$", fields["Đề"])
        self.assertIn("(II)", fields["Đề"])
        self.assertIn("Bước hai.", fields["Lời giải"])
        self.assertEqual(fields["Đáp án"], "A")


if __name__ == "__main__":
    unittest.main()
