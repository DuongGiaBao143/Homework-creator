"""Đổ đề dạng Markdown (agent soạn) vào templates/de_on_thi.tex, không tốn token.

Định dạng Markdown vào: mỗi câu bắt đầu bằng "### I.1", "### II.1", "### III.1", "### IV.1"
với các trường "- Đề:", "- A. ... B. ... C. ... D. ...", "- Đáp án:", "- a) ... (Đúng|Sai) - giải thích",
"- Đáp số:", "- Lời giải:", "- Mức độ:". Công thức viết sẵn bằng LaTeX trong $...$.

Chạy:
  python scripts/md_sang_tex_on_thi.py --md de.md --out Output/De_On_Tap_Vector_8/De_On_Tap_Vector_8.tex \
      --so-de 8 --ten-ki-thi "ĐỀ ÔN TẬP CHƯƠNG IV -- VECTƠ"
Biên dịch bằng pdflatex hai lần, rồi tách bản đề và bản đáp án bằng --tach-pdf.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
TEMPLATE = BASE_DIR / "templates" / "de_on_thi.tex"

# Chiều cao khoảng trống làm bài theo mức độ (cm).
BLANK_TN = {"NB": 1.5, "TH": 2.5, "VD": 3.5, "VDC": 4.5}
BLANK_TLN = {"NB": 3.0, "TH": 3.5, "VD": 4.0, "VDC": 5.0}
BLANK_TL = {"NB": 5.0, "TH": 6.0, "VD": 6.5, "VDC": 8.0}
BLANK_DS = 5.0

FIELD_RE = re.compile(r"^- (Nguồn|Mức độ|Đề|Đáp án|Đáp số|Lời giải|A\.|[a-d]\))(?::)?\s*(.*)$")


class Question:
    def __init__(self, qid: str):
        self.qid = qid
        self.fields: dict[str, str] = {}
        self.statements: list[tuple[str, str, bool, str]] = []  # (chữ, nội dung, đúng?, giải thích)

    @property
    def part(self) -> str:
        return self.qid.split(".")[0]

    @property
    def level(self) -> str:
        return self.fields.get("Mức độ", "VD").strip().upper()


def parse_markdown(text: str) -> list[Question]:
    questions: list[Question] = []
    current: Question | None = None
    key: str | None = None
    for raw in text.splitlines():
        header = re.match(r"^###\s+([IV]+\.\d+)\s*$", raw)
        if header:
            current = Question(header.group(1))
            questions.append(current)
            key = None
            continue
        if current is None:
            continue
        # Dòng không mở trường mới (thụt lề hoặc không bắt đầu bằng "- ") là phần tiếp theo của
        # trường trước: liệt kê khẳng định, công thức nhiều dòng, lời giải nhiều đoạn.
        if raw.startswith("  ") or not raw.startswith("- "):
            if key and raw.strip():
                if key.startswith("stmt:"):
                    letter = key[5:]
                    idx = next(i for i, s in enumerate(current.statements) if s[0] == letter)
                    a, b, c, d = current.statements[idx]
                    current.statements[idx] = (a, b, c, d + "\n" + raw.strip())
                else:
                    current.fields[key] += "\n" + raw.rstrip()
            continue
        body = raw[2:]
        stmt = re.match(r"^([a-d])\)\s+(.*?)\s*\((Đúng|Sai)\)\s*-\s*(.*)$", body, re.DOTALL)
        if stmt and current.part == "II":
            current.statements.append((stmt.group(1), stmt.group(2), stmt.group(3) == "Đúng", stmt.group(4)))
            key = f"stmt:{stmt.group(1)}"
            continue
        if re.match(r"^A\.\s", body):
            current.fields["Phương án"] = body
            key = "Phương án"
            continue
        # Nhiều trường trên cùng một dòng, ví dụ "- Nguồn: x  - Mức độ: VD  - Đề: ..."
        parts = re.split(r"\s{2,}-\s+(?=(?:Nguồn|Mức độ|Đề|Đáp án|Đáp số|Lời giải):)", body)
        for part in parts:
            field = re.match(r"^(Nguồn|Mức độ|Đề|Đáp án|Đáp số|Lời giải):\s*(.*)$", part, re.DOTALL)
            if field:
                key = field.group(1)
                current.fields[key] = field.group(2).strip()
    return questions


def clean(text: str) -> str:
    """Dọn văn bản trước khi đưa vào LaTeX: bỏ dấu `, giữ nguyên công thức."""
    text = text.replace("`", "")
    text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)
    return text.strip()


def paragraphs(text: str) -> str:
    """Xuống dòng thành đoạn, nhưng không bẻ các khối $$...$$ nhiều dòng."""
    display: list[str] = []

    def stash(match: re.Match) -> str:
        display.append("$$" + re.sub(r"\s*\n\s*", " ", match.group(1)).strip() + "$$")
        return f"@@D{len(display) - 1}@@"

    text = re.sub(r"\$\$(.*?)\$\$", stash, text, flags=re.DOTALL)
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        bullet = re.match(r"^-\s+(.*)$", line)
        lines.append((r"\hspace*{1.2em}$\bullet$ " + bullet.group(1)) if bullet else line)
    out = "\\par\n".join(lines)
    for i, block in enumerate(display):
        out = out.replace(f"@@D{i}@@", block)
    return out


def option_macro(options: list[str]) -> str:
    longest = max(len(re.sub(r"\$|\\[a-z]+", "", o)) for o in options)
    macro = "four" if longest <= 14 else "two" if longest <= 36 else "one"
    return "\\" + macro + "".join("{" + clean(o) + "}" for o in options)


def split_options(line: str) -> list[str]:
    match = re.match(r"^A\.\s*(.*?)\s+B\.\s*(.*?)\s+C\.\s*(.*?)\s+D\.\s*(.*)$", line, re.DOTALL)
    if not match:
        raise ValueError(f"Không tách được 4 phương án: {line[:80]}")
    return [g.strip() for g in match.groups()]


def sub_parts(text: str) -> tuple[str, list[str]]:
    """Tách lời dẫn và các ý a), b), c) của câu tự luận."""
    pieces = re.split(r"\n\s*(?=[a-d]\)\s)", text)
    lead = pieces[0].strip()
    items = [re.sub(r"^[a-d]\)\s*", "", p.strip()) for p in pieces[1:]]
    return lead, items


def blank(cm: float) -> str:
    return f"[{cm:g}cm]"


def render_exam(questions: list[Question]) -> tuple[str, str]:
    """Trả về (phần đề, phần đáp án) dạng LaTeX."""
    exam: list[str] = []
    answers_tn: list[str] = []
    ds_rows: list[str] = []
    tln_answers: list[str] = []
    solutions: list[str] = []
    counts = {"I": 0, "II": 0, "III": 0, "IV": 0}

    headers = {
        "I": r"\phan[\ktTN]{PHẦN I. Trắc nghiệm nhiều lựa chọn}{(3,0 điểm)}{Mỗi câu hỏi chỉ có một phương án đúng.}",
        "II": r"\phan[\ktDS]{PHẦN II. Trắc nghiệm đúng/sai}{(2,0 điểm)}{Trong mỗi ý a), b), c), d) ở mỗi câu, chọn đúng hoặc sai.}",
        "III": r"\phan[\ktTLN]{PHẦN III. Trả lời ngắn}{(2,0 điểm)}{Ghi kết quả vào ô đáp số.}",
        "IV": r"\phan[\ktTL]{PHẦN IV. Tự luận}{(3,0 điểm)}{Trình bày lời giải chi tiết.}",
    }
    seen: set[str] = set()
    for q in questions:
        if q.part not in seen:
            seen.add(q.part)
            first_blank = {"I": BLANK_TN, "III": BLANK_TLN, "IV": BLANK_TL}.get(q.part, {}).get(q.level, BLANK_DS)
            # Giữ tiêu đề phần cùng trang với câu đầu tiên của phần.
            keep = "" if q.part != "IV" else f"\\needspace{{{first_blank + 4:g}cm}}\n"  # Chỉ Phần IV cần giữ: các phần trước đã tự nằm đúng chỗ
            exam.append(f"% ===================== PHẦN {q.part} =====================\n{keep}{headers[q.part]}\n")
        counts[q.part] += 1
        number = counts[q.part]
        stem = clean(q.fields["Đề"])
        if q.part == "I":
            options = split_options(q.fields["Phương án"])
            exam.append(f"\\begin{{cau}}{blank(BLANK_TN.get(q.level, 4.0))}\n{paragraphs(stem)}\n{option_macro(options)}\n\\end{{cau}}\n")
            answers_tn.append(q.fields["Đáp án"].strip()[0])
            solutions.append((q.qid, f"Đáp án \\textbf{{{answers_tn[-1]}}}. " + paragraphs(clean(q.fields["Lời giải"]))))
        elif q.part == "II":
            lines = [f"\\begin{{cau}}{blank(BLANK_DS)}\n{paragraphs(stem)}"]
            lines += [f"\\ycau{{{clean(s[1])}}}" for s in q.statements]
            lines.append("\\end{cau}\n")
            exam.append("\n".join(lines))
            ds_rows.append(" & ".join(["Đ" if s[2] else "S" for s in q.statements]))
            explain = "\\par\n".join(
                f"{s[0]}) \\textbf{{{'Đúng' if s[2] else 'Sai'}}}. {paragraphs(clean(s[3]))}" for s in q.statements)
            solutions.append((q.qid, explain))
        elif q.part == "III":
            exam.append(f"\\begin{{cau}}{blank(BLANK_TLN.get(q.level, 4.5))}\n{paragraphs(stem)}\n\\dapso\n\\end{{cau}}\n")
            value = clean(q.fields["Đáp số"]).strip()
            tln_answers.append(value if "$" in value else f"${value}$")
            solutions.append((q.qid, f"Đáp số: {tln_answers[-1]}. " + paragraphs(clean(q.fields["Lời giải"]))))
        else:
            lead, items = sub_parts(stem)
            head = f"\\textit{{(1,0 điểm)}} {paragraphs(lead)}"
            body = "\n".join(f"\\ycau{{{clean(i)}}}" for i in items)
            exam.append(f"\\begin{{cau}}{blank(BLANK_TL.get(q.level, 8.0))}\n{head}\n{body}\n\\end{{cau}}\n")
            solutions.append((q.qid, paragraphs(clean(q.fields["Lời giải"]))))
    exam_text = "\n".join(exam)

    tn_header = " & ".join(str(i) for i in range(1, len(answers_tn) + 1))
    tn_cols = "|c|" + "c|" * len(answers_tn)
    answer_tex = [
        r"\textbf{Phần I.}\par\vspace{3pt}",
        "\\begin{center}\n\\begin{tabular}{" + tn_cols + "}\\hline\n"
        f"Câu & {tn_header}\\\\\\hline\nĐáp án & " + " & ".join(answers_tn) + "\\\\\\hline\n\\end{tabular}\n\\end{center}\n",
        r"\textbf{Phần II.}\par\vspace{3pt}",
        "\\begin{center}\n\\begin{tabular}{|c|c|c|c|c|}\\hline\nCâu & a) & b) & c) & d)\\\\\\hline\n"
        + "".join(f"{i} & {row}\\\\\\hline\n" for i, row in enumerate(ds_rows, 1)) + "\\end{tabular}\n\\end{center}\n",
        r"\textbf{Phần III.}\par\vspace{3pt}",
        "\\begin{center}\n\\begin{tabular}{|c|" + "c|" * len(tln_answers) + "}\\hline\n"
        "Câu & " + " & ".join(str(i) for i in range(1, len(tln_answers) + 1)) + "\\\\\\hline\n"
        "Đáp số & " + " & ".join(tln_answers) + "\\\\\\hline\n\\end{tabular}\n\\end{center}\n",
        r"\textbf{Lời giải chi tiết.}\par\vspace{3pt}",
    ]
    for qid, text in solutions:
        answer_tex.append(f"\\textbf{{Câu {qid}.}} {text}\\par\\vspace{{4pt}}\n")
    return exam_text, "\n".join(answer_tex)


def build_tex(questions: list[Question], so_de: str, ten_ki_thi: str, nam_hoc: str, template_path: Path = TEMPLATE) -> str:
    template = template_path.read_text(encoding="utf-8")
    head = template[: template.index("% ===================== PHẦN I =====================")]
    head = re.sub(r"\\newcommand\{\\tenKiThi\}\{.*?\}", lambda m: "\\newcommand{\\tenKiThi}{" + ten_ki_thi + "}", head)
    head = re.sub(r"\\newcommand\{\\soDe\}\{.*?\}", lambda m: "\\newcommand{\\soDe}{" + so_de + "}", head)
    head = re.sub(r"\\newcommand\{\\namHoc\}\{.*?\}", lambda m: "\\newcommand{\\namHoc}{" + nam_hoc + "}", head)
    exam, answers = render_exam(questions)
    return (
        head + exam + "\n\\label{hetDe}\n\n% ===================== ĐÁP ÁN =====================\n"
        "\\providecommand{\\bangDapAnStyle}{}% template cũ không có kiểu bảng riêng\n"
        "\\ifhiendapan\n\\newpage\\pagestyle{dapan}\\setcounter{page}{1}\n"
        "\\begin{center}\\textbf{\\large ĐÁP ÁN -- ĐỀ SỐ \\soDe}\\end{center}\n\\bangDapAnStyle\n\n"
        + answers + "\n\\label{hetDapAn}\n\\fi\n\\end{document}\n"
    )


def validate(questions: list[Question]) -> list[str]:
    errors = []
    expected = [f"I.{i}" for i in range(1, 13)] + ["II.1", "II.2"] + [f"III.{i}" for i in range(1, 5)] + [f"IV.{i}" for i in range(1, 4)]
    ids = [q.qid for q in questions]
    if ids != expected:
        errors.append(f"Danh sách câu không đúng 12+2+4+3: {ids}")
    for q in questions:
        if "Đề" not in q.fields:
            errors.append(f"{q.qid}: thiếu Đề")
        if q.part == "I" and ("Phương án" not in q.fields or q.fields.get("Đáp án", "")[:1] not in "ABCD"):
            errors.append(f"{q.qid}: thiếu phương án hoặc đáp án")
        if q.part == "II" and len(q.statements) != 4:
            errors.append(f"{q.qid}: cần đúng 4 ý, có {len(q.statements)}")
        if q.part == "III" and "Đáp số" not in q.fields:
            errors.append(f"{q.qid}: thiếu Đáp số")
        if "Lời giải" not in q.fields and q.part != "II":
            errors.append(f"{q.qid}: thiếu Lời giải")
    answers = [q.fields.get("Đáp án", "")[:1] for q in questions if q.part == "I"]
    if answers and any(answers.count(c) != 3 for c in "ABCD"):
        errors.append(f"Đáp án phần I chưa cân bằng 3A-3B-3C-3D: {answers}")
    return errors


def split_pdf(pdf: Path, aux: Path) -> None:
    import pymupdf

    match = re.search(r"\\newlabel\{hetDe\}\{\{[^}]*\}\{(\d+)\}", aux.read_text(encoding="utf-8", errors="ignore"))
    if not match:
        raise SystemExit("Không thấy nhãn hetDe trong file .aux; hãy biên dịch hai lần.")
    exam_pages = int(match.group(1))
    with pymupdf.open(pdf) as doc:
        for suffix, pages in (("_Exam", range(0, exam_pages)), ("_Ans", range(exam_pages, len(doc)))):
            out = pymupdf.open()
            for p in pages:
                out.insert_pdf(doc, from_page=p, to_page=p)
            target = pdf.with_name(pdf.stem + suffix + ".pdf")
            out.save(target)
            print(f"{target.name}: {len(out)} trang")
            out.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--md", type=Path, help="file Markdown do agent soạn")
    parser.add_argument("--out", type=Path, required=True, help="file .tex đầu ra")
    parser.add_argument("--so-de", default="N")
    parser.add_argument("--ten-ki-thi", default="ĐỀ ÔN THI GIỮA KÌ I")
    parser.add_argument("--nam-hoc", default="2026 -- 2027")
    parser.add_argument("--template", type=Path, default=TEMPLATE,
                        help="mặc định templates/de_on_thi.tex; dùng templates/de_on_thi_minimal.tex cho khung lời giải có ô li")
    parser.add_argument("--tach-pdf", action="store_true", help="tách PDF đã biên dịch thành _Exam.pdf và _Ans.pdf")
    args = parser.parse_args()

    if args.tach_pdf:
        split_pdf(args.out.with_suffix(".pdf"), args.out.with_suffix(".aux"))
        return 0
    if args.md is None:
        parser.error("cần --md")
    questions = parse_markdown(args.md.read_text(encoding="utf-8"))
    errors = validate(questions)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    template = args.template if args.template.is_absolute() else BASE_DIR / args.template
    args.out.write_text(build_tex(questions, args.so_de, args.ten_ki_thi, args.nam_hoc, template), encoding="utf-8")
    print(f"Đã ghi {args.out} ({len(questions)} câu)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
