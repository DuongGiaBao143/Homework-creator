"""Bốc câu ứng viên cho đề vector lớp 10 bằng code, không tốn token.

Quy trình:
  1. Đọc trực tiếp 3 PDF vector trong Nguon_Tai_Lieu/dataset (PyMuPDF).
  2. Tách từng câu ("Câu N" / "Bài tập N") theo vị trí khối chữ; bỏ phần lời giải.
  3. Gắn loại câu (TN / Đ-S / tự luận), chủ đề (bài 7-11) và điểm khó gần đúng.
  4. Bốc ngẫu nhiên (có seed) vài câu ứng viên cho từng vị trí của kế hoạch đề,
     cắt ảnh đúng vùng câu để agent đọc, vì chữ công thức trong PDF bị vỡ.

Điểm khó chỉ là heuristic từ từ khóa và độ dài. Nguồn không có nhãn mức độ.
Mặc định bỏ câu "chứng minh"; thêm --keep-proof để giữ.

Chạy: python scripts/boc_cau_vector.py --out Output/De_On_Tap_Vector_8/_nguon --seed 8
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

DATASET = BASE_DIR / "Nguon_Tai_Lieu" / "dataset"
SOURCES = {
    "NL": {
        "file": "chuyen-de-vecto-mon-toan-10-chuong-trinh-moi-phan-nhat-linh.pdf",
        "label": "Chuyên đề vectơ - Phan Nhật Linh",
        "margin": (47, 810),
    },
    "KT": {
        "file": "de-kiem-tra-theo-bai-hoc-chu-de-vecto.pdf",
        "label": "Đề kiểm tra theo bài học - chủ đề vectơ",
        "margin": (40, 780),
    },
    "GS": {
        "file": "luyen-ky-nang-toan-10-trac-nghiem-dung-sai-vector-trong-mat-phang.pdf",
        "label": "Trắc nghiệm đúng/sai vector - Giang Sơn",
        "margin": (5, 765),
    },
    # Nguồn ngoài chương vectơ: cả file thuộc một chủ đề ("topic"), dùng cho đề tổng hợp cuối kì.
    "HT": {
        "file": "de-kiem-tra-theo-bai-hoc-chu-de-he-thuc-luong-trong-tam-giac.pdf",
        "label": "Đề kiểm tra theo bài học - hệ thức lượng",
        "margin": (40, 780),
        "topic": "he_thuc_luong",
    },
    "BP": {
        "file": "de-kiem-tra-theo-bai-hoc-chu-de-bpt-va-he-bpt-bac-nhat-hai-an.pdf",
        "label": "Đề kiểm tra theo bài học - BPT bậc nhất hai ẩn",
        "margin": (40, 780),
        "topic": "bpt",
    },
}

START_RE = re.compile(r"^\s*(Câu|Bài tập)\s*(\d+)\s*[.:]", re.IGNORECASE)
SOLUTION_RE = re.compile(
    r"^\s*(Lời giải|LỜI GIẢI|Hướng dẫn giải|HƯỚNG DẪN|Đáp án|ĐÁP ÁN|Chọn\s+[A-D]\b)", re.IGNORECASE
)
SECTION_RE = re.compile(r"^\s*PHẦN\s+(I{1,3})(?![I])")
HEADING_RE = re.compile(r"^\s*(Dạng\s*\d+\s*[:.]?.*)$")
EXAM_RE = re.compile(r"^\s*ĐỀ TEST SỐ", re.IGNORECASE)
SECTION_TYPE = {"I": "TN", "II": "DS", "III": "TLN"}
MAX_REGION_HEIGHT = 650  # pt; vùng cao hơn thường là nhận diện sai
TRAILING_PAD = 30  # pt chừa dưới dòng chữ cuối của câu để không cắt sát hình/công thức
MIN_TEXT_CHARS = 25

# Chủ đề theo SGK Toán 10 KNTT, chương IV. Thứ tự là mức ưu tiên khi chọn chủ đề chính.
TOPIC_KEYWORDS = [
    ("toa_do", ["oxy", "toa do"]),
    ("tich_vo_huong", ["tich vo huong", "goc giua", "vuong goc", "hinh chieu", "cong cua luc"]),
    ("tich_so", ["trong tam", "trung diem", "thang hang", "phan tich", "tich cua mot vecto", "ti le", "ti so",
                 "dang thuc vecto"]),
    ("tong_hieu", ["quy tac", "tong cua", "hieu cua", "tong va hieu", "vecto doi", "hinh binh hanh",
                   "do dai cua vecto", "hai luc", "luc tac dong"]),
    ("khai_niem", ["cung phuong", "cung huong", "nguoc huong", "vecto khong", "bang nhau", "doi nhau",
                   "bao nhieu vecto", "xac dinh vecto"]),
]
PLANE_FIGURE_WORDS = ["hinh vuong", "hinh chu nhat", "vuong tai", "hinh thang vuong", "tam giac deu", "hinh thoi"]
HARD_KEYWORDS = [
    ("tap hop diem", 2), ("quy tich", 2), ("di dong", 2), ("lon nhat", 2), ("nho nhat", 2),
    ("tim m", 1), ("tham so", 1), ("thang hang", 1), ("vuong goc", 1), ("duong tron", 1),
    ("phan giac", 1), ("ngoai tiep", 1), ("truc tam", 1), ("tau", 1), ("may bay", 1), ("luc", 1),
    ("can truc", 1), ("dong co", 1), ("thuc te", 1),
]
PROOF_KEYWORDS = ["chung minh", "cmr", "c/m", "chung to"]

# Kế hoạch mặc định cho đề 12 TN + 2 Đ/S + 4 TLN + 3 TL, nhắm học sinh 8-9 điểm.
# types: loại nguồn chấp nhận. min_hard: điểm khó tối thiểu (tự nới nếu thiếu câu).
DEFAULT_PLAN = [
    {"slot": "I.1", "part": "I", "topics": ["khai_niem"], "types": ["TN"], "min_hard": 0},
    {"slot": "I.2", "part": "I", "topics": ["tong_hieu", "khai_niem"], "types": ["TN"], "min_hard": 0},
    {"slot": "I.3", "part": "I", "topics": ["tong_hieu"], "types": ["TN"], "min_hard": 1},
    {"slot": "I.4", "part": "I", "topics": ["tich_so"], "types": ["TN"], "min_hard": 1},
    {"slot": "I.5", "part": "I", "topics": ["tich_so"], "types": ["TN"], "min_hard": 2},
    {"slot": "I.6", "part": "I", "topics": ["tich_so", "tong_hieu"], "types": ["TN"], "min_hard": 2},
    {"slot": "I.7", "part": "I", "topics": ["toa_do"], "types": ["TN"], "min_hard": 1},
    {"slot": "I.8", "part": "I", "topics": ["toa_do"], "types": ["TN"], "min_hard": 2},
    {"slot": "I.9", "part": "I", "topics": ["toa_do"], "types": ["TN"], "min_hard": 2},
    {"slot": "I.10", "part": "I", "topics": ["tich_vo_huong"], "types": ["TN"], "min_hard": 1},
    {"slot": "I.11", "part": "I", "topics": ["tich_vo_huong"], "types": ["TN"], "min_hard": 2},
    {"slot": "I.12", "part": "I", "topics": ["tich_vo_huong", "toa_do"], "types": ["TN"], "min_hard": 3},
    {"slot": "II.1", "part": "II", "topics": ["tich_so", "tong_hieu"], "types": ["DS"], "min_hard": 2},
    {"slot": "II.2", "part": "II", "topics": ["tich_vo_huong", "toa_do"], "types": ["DS"], "min_hard": 2},
    {"slot": "III.1", "part": "III", "topics": ["tich_so"], "types": ["TLN", "TN", "TL"], "min_hard": 2},
    {"slot": "III.2", "part": "III", "topics": ["toa_do"], "types": ["TLN", "TN", "TL"], "min_hard": 2},
    {"slot": "III.3", "part": "III", "topics": ["tich_vo_huong"], "types": ["TLN", "TN", "TL"], "min_hard": 2},
    {"slot": "III.4", "part": "III", "topics": ["tich_vo_huong", "tong_hieu"], "types": ["TLN", "TN", "TL"], "min_hard": 3},
    {"slot": "IV.1", "part": "IV", "topics": ["tich_so"], "types": ["TL", "TLN"], "min_hard": 2},
    {"slot": "IV.2", "part": "IV", "topics": ["toa_do"], "types": ["TL", "TLN"], "min_hard": 3},
    {"slot": "IV.3", "part": "IV", "topics": ["tich_vo_huong"], "types": ["TL", "TLN"], "min_hard": 3},
]


def fold(text: str) -> str:
    """Hạ chữ thường, bỏ dấu tiếng Việt để so khớp từ khóa."""
    text = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", text.lower()).strip()


def classify_type(text: str) -> str:
    """TN = có phương án A-D; DS = có ý a) b) c) d); còn lại là tự luận (TL).

    Chỉ dùng khi nguồn không có tiêu đề PHẦN I/II/III."""
    if all(re.search(rf"(?<![A-Za-z]){c}\.\s", text) for c in "ABCD"):
        return "TN"
    if all(re.search(rf"(?m)(?:^|\s){c}\)", text) for c in "abcd"):
        return "DS"
    return "TL"


def detect_topics(text: str) -> list[str]:
    folded = fold(text)
    topics = [name for name, words in TOPIC_KEYWORDS if any(w in folded for w in words)]
    # Hình phẳng chưa có tọa độ (hình vuông, chữ nhật...): nền để biến thành bài tự gắn hệ trục Oxy.
    if "toa_do" not in topics and any(w in folded for w in PLANE_FIGURE_WORDS):
        topics.append("hinh_phang")
    return topics


def is_proof(text: str) -> bool:
    folded = fold(text)
    return any(re.search(rf"(?<![a-z]){re.escape(w)}", folded) for w in PROOF_KEYWORDS)


def hard_score(text: str) -> int:
    folded = fold(text)
    score = sum(weight for word, weight in HARD_KEYWORDS if re.search(rf"(?<![a-z]){word}", folded))
    if len(text) > 300:
        score += 1
    if len(text) > 500:
        score += 1
    return min(score, 8)


@dataclass
class Block:
    page: int  # 0-based
    x0: float
    y0: float
    y1: float
    text: str


@dataclass
class Region:
    segments: list[tuple[int, float, float]]  # (trang, y đầu, y cuối)
    text: str
    qnum: int
    section: str = ""  # "I", "II", "III" theo tiêu đề PHẦN, rỗng nếu không có
    heading: str = ""  # tiêu đề "Dạng n: ..." gần nhất


def segment_questions(blocks: list[Block], page_heights: dict[int, float], margin: tuple[float, float]) -> list[Region]:
    """Tách vùng từng câu từ chuỗi khối chữ đã sắp theo (trang, y, x).

    Câu bắt đầu ở khối "Câu N"/"Bài tập N", kết thúc ở câu kế hoặc khối lời giải.
    Vùng có thể kéo sang trang sau; phần lời giải không thuộc vùng nào.
    """
    top, bottom = margin
    regions: list[Region] = []
    current: dict | None = None
    section, heading = "", ""

    def close(end_page: int, end_y: float | None) -> None:
        """Đóng câu hiện tại. end_y=None: hết tài liệu, chỉ lấy tới dòng chữ cuối."""
        nonlocal current
        if current is None:
            return
        segments = []
        for page in range(current["page"], end_page + 1):
            y_start = current["y"] - 2 if page == current["page"] else top
            if page == end_page and end_y is not None:
                y_end = end_y - 2  # tới tận khối kế tiếp, giữ cả hình vẽ nằm giữa
            elif page in current["last"]:
                # Trang chỉ có một phần câu: dừng sau dòng chữ cuối, không kéo hết trang trắng.
                y_end = min(bottom, page_heights[page] - 5, current["last"][page] + TRAILING_PAD)
            else:
                continue
            if y_end - y_start >= 8:
                segments.append((page, y_start, y_end))
        text = "\n".join(current["texts"]).strip()
        height = sum(e - s for _, s, e in segments)
        if segments and len(text) >= MIN_TEXT_CHARS and height <= MAX_REGION_HEIGHT:
            regions.append(Region(segments, text, current["qnum"], current["section"], current["heading"]))
        current = None

    for block in sorted(blocks, key=lambda b: (b.page, b.y0, b.x0)):
        if block.y0 < top or block.y0 > bottom:
            continue  # đầu trang, chân trang
        start = START_RE.match(block.text)
        if start:
            close(block.page, block.y0)
            current = {"page": block.page, "y": block.y0, "texts": [block.text], "qnum": int(start.group(2)),
                       "section": section, "heading": heading, "last": {block.page: block.y1}}
        elif SOLUTION_RE.match(block.text):
            close(block.page, block.y0)
        elif SECTION_RE.match(block.text) or HEADING_RE.match(block.text) or EXAM_RE.match(block.text):
            close(block.page, block.y0)  # tiêu đề mới kết thúc câu trước
            if EXAM_RE.match(block.text):
                section, heading = "", ""
            section_match = SECTION_RE.match(block.text)
            if section_match:
                section = section_match.group(1)
            heading_match = HEADING_RE.match(block.text)
            if heading_match:
                section, heading = "", heading_match.group(1).strip()
        elif current is not None:
            current["texts"].append(block.text)
            current["last"][block.page] = max(current["last"].get(block.page, 0), block.y1)
    if current is not None:
        close(max(current["last"]), None)
    return regions


@dataclass
class Candidate:
    cid: str
    source: str
    page: int  # 1-based, trang bắt đầu
    qnum: int
    qtype: str
    topics: list[str]
    hard: int
    proof: bool
    snippet: str
    heading: str = ""
    segments: list[tuple[int, float, float]] = field(repr=False, default_factory=list)
    image: str = ""


def extract_candidates(keep_proof: bool = False, sources: dict | None = None) -> list[Candidate]:
    import pymupdf
    from text_clean import clean_mathtype_symbols

    sources = sources or SOURCES
    pool: list[Candidate] = []
    seen: set[tuple[str, str]] = set()
    for key, info in sources.items():
        path = DATASET / info["file"]
        with pymupdf.open(path) as doc:
            blocks: list[Block] = []
            heights = {}
            for index, page in enumerate(doc):
                heights[index] = page.rect.height
                # Theo dòng, không theo khối: nhiều câu có thể nằm trong cùng một khối.
                for b in page.get_text("dict")["blocks"]:
                    if b["type"] != 0:  # chỉ khối chữ, bỏ khối ảnh
                        continue
                    for line in b["lines"]:
                        text = clean_mathtype_symbols("".join(sp["text"] for sp in line["spans"])).strip()
                        if text:
                            blocks.append(Block(index, line["bbox"][0], line["bbox"][1], line["bbox"][3], text))
            for region in segment_questions(blocks, heights, info["margin"]):
                signature = (key, fold(region.text)[:200])
                if signature in seen:
                    continue
                seen.add(signature)
                page = region.segments[0][0] + 1
                qtype = SECTION_TYPE.get(region.section) or classify_type(region.text)
                pool.append(Candidate(
                    cid=f"{key}-p{page}-c{region.qnum}",
                    source=key,
                    page=page,
                    qnum=region.qnum,
                    qtype=qtype,
                    topics=[info["topic"]] if "topic" in info else detect_topics(region.text + " " + region.heading),
                    hard=hard_score(region.text),
                    proof=is_proof(region.text),
                    snippet=re.sub(r"\s+", " ", region.text)[:160],
                    heading=region.heading,
                    segments=region.segments,
                ))
    if not keep_proof:
        pool = [c for c in pool if not c.proof]
    return pool


def pick_for_slot(pool: list[Candidate], slot: dict, used: set[str], rng: random.Random, per_slot: int) -> list[Candidate]:
    """Lấy per_slot câu cho một vị trí: lọc loại + chủ đề, nới dần ngưỡng khó nếu thiếu."""
    eligible = [c for c in pool if c.cid not in used and c.qtype in slot["types"]
                and any(t in c.topics for t in slot["topics"])]
    for min_hard in range(slot["min_hard"], -1, -1):
        matching = [c for c in eligible if c.hard >= min_hard]
        if len(matching) >= per_slot:
            break
    # Ưu tiên câu khó nhưng vẫn ngẫu nhiên trong nhóm đầu để mỗi seed ra một bộ khác.
    matching.sort(key=lambda c: -c.hard)
    head = matching[: max(per_slot * 4, per_slot)]
    chosen = rng.sample(head, min(per_slot, len(head)))
    used.update(c.cid for c in chosen)
    return chosen


def render_candidate(candidate: Candidate, out_dir: Path, slot_id: str, zoom: float = 1.8) -> str:
    import pymupdf
    from PIL import Image

    path = DATASET / SOURCES[candidate.source]["file"]
    images = []
    with pymupdf.open(path) as doc:
        for page_index, y0, y1 in candidate.segments:
            page = doc[page_index]
            clip = pymupdf.Rect(18, max(0, y0), page.rect.width - 18, min(page.rect.height, y1))
            pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip)
            images.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    width = max(i.width for i in images)
    sheet = Image.new("RGB", (width, sum(i.height for i in images)), "white")
    y = 0
    for image in images:
        sheet.paste(image, (0, y))
        y += image.height
    name = f"{slot_id.replace('.', '_')}_{candidate.cid}.png"
    sheet.save(out_dir / name, optimize=True)
    return name


def build(out_dir: Path, plan: list[dict], seed: int, per_slot: int, keep_proof: bool) -> dict:
    pool = extract_candidates(keep_proof=keep_proof)
    rng = random.Random(seed)
    img_dir = out_dir / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    for old in img_dir.glob("*.png"):
        old.unlink()
    used: set[str] = set()
    result = {"seed": seed, "per_slot": per_slot, "pool_size": len(pool), "slots": []}
    for slot in plan:
        picks = pick_for_slot(pool, slot, used, rng, per_slot)
        entries = []
        for cand in picks:
            cand.image = render_candidate(cand, img_dir, slot["slot"])
            entries.append({k: v for k, v in asdict(cand).items() if k != "segments"})
        result["slots"].append({**slot, "candidates": entries, "short": per_slot - len(entries)})
    (out_dir / "ung_vien.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"# Câu ứng viên (seed {seed})", "",
             f"Kho {len(pool)} câu. Ảnh trong `img/`. Điểm khó là heuristic, không phải mức độ thật.", ""]
    for slot in result["slots"]:
        lines.append(f"## {slot['slot']} - chủ đề {', '.join(slot['topics'])} - nguồn {'/'.join(slot['types'])} - khó >= {slot['min_hard']}")
        for c in slot["candidates"]:
            lines.append(f"- `img/{c['image']}`: {SOURCES[c['source']]['label']}, trang {c['page']}, câu {c['qnum']}, "
                         f"{c['qtype']}, khó {c['hard']}")
        if slot["short"]:
            lines.append(f"- THIẾU {slot['short']} câu so với yêu cầu")
        lines.append("")
    (out_dir / "ung_vien.md").write_text("\n".join(lines), encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, help="thư mục đầu ra, ví dụ Output/De_On_Tap_Vector_8/_nguon")
    parser.add_argument("--seed", type=int, default=None, help="mặc định ngẫu nhiên; được ghi lại trong ung_vien.json")
    parser.add_argument("--per-slot", type=int, default=2, help="số câu ứng viên cho mỗi vị trí (mặc định 2)")
    parser.add_argument("--plan", type=Path, help="file JSON thay kế hoạch vị trí mặc định")
    parser.add_argument("--keep-proof", action="store_true", help="giữ cả câu chứng minh")
    parser.add_argument("--stats", action="store_true", help="chỉ in thống kê kho câu, không bốc")
    args = parser.parse_args()

    if args.stats:
        pool = extract_candidates(keep_proof=True)
        from collections import Counter
        print("Tổng", len(pool), "câu; chứng minh:", sum(c.proof for c in pool))
        print("Theo nguồn:", dict(Counter(c.source for c in pool)))
        print("Theo loại:", dict(Counter(c.qtype for c in pool)))
        print("Theo chủ đề:", dict(Counter(t for c in pool for t in (c.topics or ["(không rõ)"]))))
        print("Theo điểm khó:", dict(sorted(Counter(c.hard for c in pool).items())))
        return 0

    if args.out is None:
        parser.error("cần --out (hoặc dùng --stats)")
    plan = json.loads(args.plan.read_text(encoding="utf-8")) if args.plan else DEFAULT_PLAN
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1, 10**6)
    out_dir = args.out if args.out.is_absolute() else BASE_DIR / args.out
    result = build(out_dir, plan, seed, args.per_slot, args.keep_proof)
    total = sum(len(s["candidates"]) for s in result["slots"])
    short = [s["slot"] for s in result["slots"] if s["short"]]
    print(f"Kho {result['pool_size']} câu; bốc {total} ứng viên cho {len(plan)} vị trí; seed {seed}.")
    if short:
        print("Vị trí thiếu câu:", ", ".join(short))
    print("Đầu ra:", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
