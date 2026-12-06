#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Build pipeline for Grade 10 Review Exam: Chương V. Các số đặc trưng của mẫu số liệu không ghép nhóm (Mã đề 1051).
Uses the Minimalist Slate-Navy + Colored TikZ Figures design system (de_mau_minimal.tex).
Generates standalone student exam PDF (3 pages) and teacher answer key PDF (2 pages),
audits pagination, and exports copies to Grade 10 teaching folders.
"""

import re
import shutil
import subprocess
from pathlib import Path
import pymupdf

OUT_DIR = Path(r"d:\Tao_De\Lớp 10\Output\De_On_Tap_Chuong_5")
TEX_PATH = OUT_DIR / "De_On_Tap_Chuong_5.tex"
FULL_PDF = OUT_DIR / "De_On_Tap_Chuong_5.pdf"
EXAM_PDF = OUT_DIR / "De_On_Tap_Chuong_5_Exam.pdf"
ANS_PDF = OUT_DIR / "De_On_Tap_Chuong_5_Ans.pdf"

EXPORT_TARGETS = [
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\Ôn tập\chương V\De_On_Tap_Chuong_5.pdf"), "exam"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\Ôn tập\chương V\Ans\De_On_Tap_Chuong_5_Ans.pdf"), "ans"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\BTVN\Chương V - VI - Mẫu số liệu\Đề ôn tập Chương 5.pdf"), "exam"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\BTVN\Chương V - VI - Mẫu số liệu\Ans\Đề ôn tập Chương 5 (Đáp án).pdf"), "ans"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\BTVN\Chương V - VI - Mẫu số liệu\Ans\Đề ôn tập Chương 5 (có đáp án).pdf"), "full"),
]

QUOTES = [
    "Math gives us hope that every problem has a solution",
    "Math + You = Champion",
    "Where Frustration Becomes Inspiration",
    "Turning Confusion into Clarity",
    "Don't be an X, be a Y of mathematics",
    "Don't get mad. Learn to add",
    "The only way to learn mathematics is to do mathematics",
    "Small steps every day lead to big results",
    "Every expert was once a beginner",
    "Success is the sum of small efforts repeated daily",
    "Mathematics is the music of reason",
    "Believe you can and you're halfway there",
]


def build_header_quote_macro(max_p: int = 30) -> str:
    lines = [r"\newcommand{\headerQuote}{%", r"  \ifcase\value{page}\relax"]
    for i in range(1, max_p + 1):
        q = QUOTES[(i - 1) % len(QUOTES)]
        lines.append(f"    \\or {q}% Trang {i}")
    lines.append(f"    \\else {QUOTES[0]}%")
    lines.append(r"  \fi")
    lines.append(r"}")
    return "\n".join(lines)


PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T5]{fontenc}
\usepackage[vietnamese]{babel}
\usepackage[margin=1.35cm,top=0.80cm,bottom=1.0cm,includehead,includefoot,headheight=20pt,headsep=6pt,footskip=16pt]{geometry}
\usepackage{amsmath,amssymb,array,tabularx,enumitem,fancyhdr,tikz,xcolor,needspace,multicol,colortbl,microtype}
\usepackage{tgheros}
\usetikzlibrary{calc,angles,quotes,arrows.meta,babel}

% Minimalist Slate-Navy Design Tokens + Vibrant Semantic Figure Palette
\definecolor{ink}{HTML}{0F172A}
\definecolor{navy}{HTML}{1E3A5F}
\definecolor{slateBody}{HTML}{334155}
\definecolor{muted}{HTML}{64748B}
\definecolor{hairline}{HTML}{CBD5E1}
\definecolor{surface}{HTML}{F8FAFC}

\definecolor{figEdge}{HTML}{1E3A5F}
\definecolor{figFill}{HTML}{EFF6FF}
\definecolor{figPrimary}{HTML}{0284C7}
\definecolor{figSecondary}{HTML}{D97706}
\definecolor{figHighlight}{HTML}{DC2626}
\definecolor{figAxis}{HTML}{64748B}

\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\setlength{\columnseprule}{0.4pt}
\def\columnseprulecolor{\color{hairline}}

__HEADER_QUOTE__

\pagestyle{fancy}
\fancyhf{}
\lhead{\footnotesize\textsf{\textit{\color{muted}\headerQuote}}}
\rhead{\footnotesize\textsf{\color{muted}Người biên soạn:\ \color{ink}\textbf{Dương Gia Bảo}}}
\lfoot{\footnotesize\textsf{\color{muted}Toán 10 KNTT \textbullet\ Chương V. Mẫu số liệu không ghép nhóm}}
\rfoot{\footnotesize\textsf{\color{muted}Trang \color{ink}\textbf{\thepage/__EXAM_PAGES__}}}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{hairline}\leaders\hrule height \headrulewidth\hfill}}
\renewcommand{\footrulewidth}{0pt}

\fancypagestyle{dapan}{
  \fancyhf{}
  \lhead{\footnotesize\textsf{\textit{\color{muted}\headerQuote}}}
  \rhead{\footnotesize\textsf{\color{muted}Người biên soạn:\ \color{ink}\textbf{Dương Gia Bảo}}}
  \lfoot{\footnotesize\textsf{\textit{\color{muted}Đáp án Đề ôn tập Chương V (Mã đề 1051) — Toán 10 KNTT}}}
  \rfoot{\footnotesize\textsf{\color{muted}Trang \color{ink}\textbf{\thepage/__ANS_PAGES__}}}
  \renewcommand{\headrulewidth}{0.4pt}
  \renewcommand{\headrule}{\hbox to\headwidth{\color{hairline}\leaders\hrule height \headrulewidth\hfill}}
  \renewcommand{\footrulewidth}{0pt}
}

\newcommand{\parttitle}[1]{%
  \par\vspace{4.5pt}\needspace{3\baselineskip}%
  \noindent{\color{navy}\rule[-2.5pt]{2pt}{11.5pt}}\hspace{5pt}%
  {\sffamily\normalsize\bfseries\color{ink}#1}%
  \par\vspace{1.2pt}{\color{hairline}\hrule height 0.45pt}\vspace{2pt}\nopagebreak%
}
\newcommand{\partnote}[1]{{\footnotesize\color{muted}\textit{#1}}\par\vspace{1.5pt}}

\newcommand{\four}[4]{\par\vspace{1pt}\noindent\begin{tabularx}{\linewidth}{@{}*{4}{>{\raggedright\arraybackslash}X}@{}}\textsf{\textbf{\color{ink}A.}} #1&\textsf{\textbf{\color{ink}B.}} #2&\textsf{\textbf{\color{ink}C.}} #3&\textsf{\textbf{\color{ink}D.}} #4\end{tabularx}}
\newcommand{\two}[4]{\par\vspace{1pt}\noindent\begin{tabularx}{\linewidth}{@{}*{2}{>{\raggedright\arraybackslash}X}@{}}\textsf{\textbf{\color{ink}A.}} #1&\textsf{\textbf{\color{ink}B.}} #2\\[3.5pt]\textsf{\textbf{\color{ink}C.}} #3&\textsf{\textbf{\color{ink}D.}} #4\end{tabularx}}
\newcommand{\one}[4]{\par\vspace{1pt}\noindent\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X@{}}\textsf{\textbf{\color{ink}A.}} #1\\[3.5pt]\textsf{\textbf{\color{ink}B.}} #2\\[3.5pt]\textsf{\textbf{\color{ink}C.}} #3\\[3.5pt]\textsf{\textbf{\color{ink}D.}} #4\end{tabularx}}

\newcommand{\answerbox}{\unskip{\nobreak\hfill\penalty50\hskip1em\hbox{}\nobreak\hfill\mbox{\textsf{\footnotesize\color{muted}Đáp số:}\ \tikz[baseline=-3pt]\node[draw=hairline!70!ink,line width=0.55pt,fill=surface,rounded corners=2pt,minimum width=1.8cm,minimum height=13pt,inner sep=0pt]{};}}}
\newcommand{\essayitem}[2]{\par\vspace{3.5pt}\needspace{3\baselineskip}\textsf{\textbf{\color{navy}#1.}}\ \textsf{\footnotesize\color{muted}(#2)}\ }

\setlist[enumerate,1]{label=\textsf{\textbf{\color{navy}Câu \arabic*.}},leftmargin=1.15cm,labelsep=.14cm,itemsep=1.8pt,topsep=1.4pt,parsep=0pt}
\setlist[enumerate,2]{label=\textsf{\color{slateBody}\alph*)},leftmargin=.55cm,itemsep=1.4pt,topsep=0.4pt,parsep=0pt}
\newcolumntype{C}[1]{>{\centering\arraybackslash}m{#1}}
"""

TIKZ_P2_Q2 = r"""\begin{tikzpicture}[xscale=0.58, yscale=0.42, >=Stealth]
  \fill[figFill!60] (0,0) rectangle (5.6,4.8);
  \foreach \y in {1,2,3,4} \draw[hairline!80, dashed] (0,\y) -- (5.6,\y);
  \draw[->, figAxis] (0,0) -- (5.75,0) node[right, font=\tiny\sffamily, text=figAxis] {Số sách};
  \draw[->, figAxis] (0,0) -- (0,5.15) node[above, font=\tiny\sffamily, text=figAxis] {Số HS};
  \foreach \x/\h/\lbl in {0.65/2/2, 1.65/3/3, 2.65/4/4, 3.65/2/5, 4.65/1/6} {
    \fill[figPrimary!75, rounded corners=1pt] (\x-0.30,0) rectangle (\x+0.30,\h);
    \draw[figEdge, semithick, rounded corners=1pt] (\x-0.30,0) rectangle (\x+0.30,\h);
    \node[above, font=\tiny\sffamily\bfseries, text=figEdge] at (\x,\h) {\h};
    \node[below, font=\tiny\sffamily, text=figEdge] at (\x,0) {\lbl};
  }
\end{tikzpicture}"""

TIKZ_P3_Q6 = r"""\begin{tikzpicture}[xscale=0.54, yscale=0.25, >=Stealth]
  \fill[figFill!60] (0,0) rectangle (5.6,8.2);
  \foreach \y in {2,4,6} \draw[hairline!80, dashed] (0,\y) -- (5.6,\y);
  \draw[->, figAxis] (0,0) -- (5.75,0) node[right, font=\tiny\sffamily, text=figAxis] {Giờ};
  \draw[->, figAxis] (0,0) -- (0,8.7) node[above, font=\tiny\sffamily, text=figAxis] {Số SV};
  \foreach \x/\h/\lbl in {0.65/3/4, 1.65/5/6, 2.65/7/8, 3.65/3/10, 4.65/2/12} {
    \fill[figSecondary!75, rounded corners=1pt] (\x-0.30,0) rectangle (\x+0.30,\h);
    \draw[figEdge, semithick, rounded corners=1pt] (\x-0.30,0) rectangle (\x+0.30,\h);
    \node[above, font=\tiny\sffamily\bfseries, text=figEdge] at (\x,\h) {\h};
    \node[below, font=\tiny\sffamily, text=figEdge] at (\x,0) {\lbl};
  }
\end{tikzpicture}"""

TIKZ_P4_B3 = r"""\begin{tikzpicture}[xscale=0.26, yscale=0.68, >=Stealth]
  \fill[figFill!55] (22.5,0) rectangle (37.5,2.5);
  \draw[dashed, thick, figHighlight] (30,0) -- (30,2.5) node[above, font=\tiny\sffamily, text=figHighlight] {$\bar{x}=30$};
  \draw[->, figAxis] (22.5,0) -- (37.8,0);
  \foreach \v in {24,26,28,30,32,34,36} {
    \draw[figAxis] (\v,0.08) -- (\v,-0.08);
    \node[below, font=\tiny\sffamily, text=figAxis] at (\v,-0.08) {\v};
  }
  % Giống A: 27, 29, 30, 30, 31, 33
  \draw[figPrimary, thick] (27,1.85) -- (33,1.85);
  \foreach \p in {27,29,31,33} \fill[figPrimary] (\p,1.85) circle (3.2pt and 1.2pt);
  \fill[figPrimary] (30,1.72) circle (3.2pt and 1.2pt);
  \fill[figPrimary] (30,2.04) circle (3.2pt and 1.2pt);
  \node[left, font=\tiny\sffamily\bfseries, text=figPrimary] at (22.3,1.85) {Giống A};
  % Giống B: 24, 26, 30, 30, 34, 36
  \draw[figSecondary, thick] (24,0.85) -- (36,0.85);
  \foreach \p in {24,26,34,36} \fill[figSecondary] (\p,0.85) circle (3.2pt and 1.2pt);
  \fill[figSecondary] (30,0.72) circle (3.2pt and 1.2pt);
  \fill[figSecondary] (30,1.04) circle (3.2pt and 1.2pt);
  \node[left, font=\tiny\sffamily\bfseries, text=figSecondary] at (22.3,0.85) {Giống B};
\end{tikzpicture}"""


def generate_tex(exam_pages_str: str = "XX", ans_pages_str: str = "YY") -> str:
    preamble = PREAMBLE.replace("__HEADER_QUOTE__", build_header_quote_macro(30))
    preamble = preamble.replace("__EXAM_PAGES__", exam_pages_str)
    preamble = preamble.replace("__ANS_PAGES__", ans_pages_str)

    parts = [preamble, r"\begin{document}"]

    # ==================== ĐỀ THI ====================
    parts.append(r"""{\color{navy}\hrule height 1.2pt}\vspace{5pt}
\noindent
\begin{minipage}[c]{0.31\textwidth}
    \centering
    {\footnotesize\sffamily\color{muted}LÀM TOÁN ĐỂ HẠNH PHÚC}\\[2pt]
    {\color{hairline}\rule{2.4cm}{0.5pt}}\\[2.5pt]
    {\normalsize\sffamily\bfseries\color{ink}ĐỀ ÔN TẬP CHƯƠNG V}
\end{minipage}\hfill
\begin{minipage}[c]{0.52\textwidth}
    \centering
    {\normalsize\sffamily\bfseries\color{ink}ĐỀ ÔN TẬP TOÁN 10 — CHƯƠNG V. MẪU SỐ LIỆU}\\[2pt]
    {\small\sffamily\color{slateBody}NĂM HỌC 2026 -- 2027 \textbullet\ Môn: TOÁN -- Khối lớp 10}\\[1pt]
    {\footnotesize\textit{\color{muted}Thời gian làm bài: 90 phút (không kể thời gian phát đề)}}
\end{minipage}\hfill
\begin{minipage}[c]{0.14\textwidth}
    \raggedleft
    \tikz\node[draw=navy,line width=0.65pt,fill=surface,rounded corners=2.5pt,inner xsep=8pt,inner ysep=3.5pt,align=center]{%
        {\scriptsize\sffamily\color{muted}MÃ ĐỀ}\\[-1pt]
        {\normalsize\sffamily\bfseries\color{navy}1051}%
    };
\end{minipage}

\vspace{5pt}{\color{hairline}\hrule height 0.45pt}\vspace{4pt}
\noindent\textsf{\small\color{ink}\textbf{Họ và tên thí sinh:}}\dotfill\quad\textsf{\small\color{ink}\textbf{SBD:}}\makebox[3.2cm]{\dotfill}\quad\textsf{\small\color{ink}\textbf{Lớp:}}\makebox[1.8cm]{\dotfill}
\vspace{3.5pt}{\color{hairline}\hrule height 0.45pt}\vspace{1pt}

\parttitle{PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn}
\partnote{Thí sinh trả lời từ câu 1 đến câu 20. Mỗi câu hỏi thí sinh chỉ chọn một phương án.}
\begin{enumerate}
\item Cho số gần đúng $a = 3\,684\,250$ với độ chính xác $d = 400$. Số quy tròn của $a$ là
\four{$3\,684\,300$.}{$3\,685\,000$.}{$3\,684\,000$.}{$3\,680\,000$.}

\item Cho số gần đúng $a = 5{,}8764$ với độ chính xác $d = 0{,}003$. Số quy tròn của số $a$ là
\four{$5{,}88$.}{$5{,}87$.}{$5{,}876$.}{$5{,}9$.}

\item Một phép đo chiều dài cho giá trị gần đúng $a = 12{,}5\text{ cm}$ và sai số tuyệt đối không vượt quá $0{,}25\text{ cm}$. Khi đó sai số tương đối $\delta_a$ của phép đo không vượt quá
\four{$0{,}2\%$.}{$0{,}5\%$.}{$1\%$.}{$2\%$.}

\item Dùng giá trị gần đúng $\pi \approx 3{,}14$ thay cho số đúng $\pi = 3{,}14159\ldots$ để tính chu vi hình tròn bán kính $R = 10\text{ cm}$. Sai số tuyệt đối của kết quả nằm trong khoảng nào dưới đây?
\four{$(0; 0{,}02)$.}{$(0{,}03; 0{,}04)$.}{$(0{,}04; 0{,}05)$.}{$(0{,}01; 0{,}03)$.}

\item Số giờ tự học trong một tuần của $7$ học sinh lần lượt là: $8;\ 10;\ 7;\ 12;\ 9;\ 10;\ 14$. Số trung bình cộng của mẫu số liệu trên bằng
\four{$9{,}5$.}{$10{,}5$.}{$9$.}{$10$.}

\item Điểm kiểm tra môn Tiếng Anh của $9$ học sinh được sắp xếp theo thứ tự tăng dần: $5;\ 6;\ 6;\ 7;\ 7;\ 8;\ 8;\ 9;\ 10$. Trung vị của mẫu số liệu trên là
\four{$7$.}{$7{,}5$.}{$6$.}{$8$.}

\item Một cửa hàng thống kê số áo sơ mi nam bán được theo cỡ trong tuần: cỡ $38$ bán $12$ chiếc, cỡ $39$ bán $28$ chiếc, cỡ $40$ bán $35$ chiếc, cỡ $41$ bán $20$ chiếc, cỡ $42$ bán $9$ chiếc. Mốt của mẫu số liệu cỡ áo trên là
\four{$35$.}{$39$.}{$40$.}{$42$.}

\item Điểm thi môn Toán của một nhóm $8$ học sinh lần lượt là: $6;\ 7;\ 7;\ 8;\ 9;\ 9;\ 10;\ 10$. Trung vị của mẫu số liệu này bằng
\four{$8$.}{$8{,}5$.}{$9$.}{$8{,}25$.}

\item Số tin nhắn mỗi ngày nhận được của một học sinh trong $9$ ngày là: $12;\ 15;\ 18;\ 20;\ 22;\ 24;\ 28;\ 30;\ 35$. Tứ phân vị thứ nhất $Q_1$ của mẫu số liệu trên bằng
\four{$16{,}5$.}{$15$.}{$18$.}{$29$.}

\item Cho mẫu số liệu gồm $10$ giá trị đã sắp xếp không giảm: $2;\ 4;\ 5;\ 7;\ 8;\ 10;\ 11;\ 13;\ 15;\ 18$. Tứ phân vị thứ ba $Q_3$ của mẫu số liệu trên bằng
\four{$11$.}{$14$.}{$15$.}{$13$.}

\item Sản lượng khoai thu hoạch (đơn vị: tạ) của $8$ hộ gia đình là: $14;\ 18;\ 12;\ 25;\ 19;\ 16;\ 22;\ 15$. Khoảng biến thiên $R$ của mẫu số liệu là
\four{$11$.}{$13$.}{$14$.}{$7$.}

\item Cho mẫu số liệu đã sắp xếp: $3;\ 5;\ 6;\ 8;\ 9;\ 11;\ 14;\ 16$. Khoảng tứ phân vị $\Delta_Q$ của mẫu số liệu trên bằng
\four{$6$.}{$13$.}{$7$.}{$6{,}5$.}
\pagebreak

\item Một mẫu số liệu có tứ phân vị thứ nhất $Q_1 = 20$ và khoảng tứ phân vị $\Delta_Q = 12$. Theo quy tắc $1{,}5\Delta_Q$, giá trị nào sau đây là giá trị ngoại lệ của mẫu số liệu?
\four{$52$.}{$48$.}{$3$.}{$38$.}

\item Cho mẫu số liệu: $2;\ 4;\ 6;\ 8;\ 10$. Phương sai của mẫu số liệu đã cho bằng
\four{$4$.}{$10$.}{$2\sqrt{2}$.}{$8$.}

\item Một mẫu số liệu có phương sai $s^2 = 12{,}25$. Độ lệch chuẩn $s$ của mẫu số liệu đó bằng
\four{$3{,}25$.}{$3{,}5$.}{$4{,}5$.}{$6{,}125$.}

\item Bảng tần số thống kê chiều cao (cm) của $20$ cây con trong vườn ươm: $40\text{ cm}$ ($4$ cây), $42\text{ cm}$ ($6$ cây), $45\text{ cm}$ ($8$ cây), $50\text{ cm}$ ($2$ cây). Chiều cao trung bình của $20$ cây con này là
\four{$44{,}25\text{ cm}$.}{$43{,}5\text{ cm}$.}{$43{,}6\text{ cm}$.}{$44{,}0\text{ cm}$.}

\item Bốn lớp $10\text{A}, 10\text{B}, 10\text{C}, 10\text{D}$ cùng có điểm trung bình môn Văn bằng $7{,}5$. Biết độ lệch chuẩn điểm của bốn lớp lần lượt là $s_A = 1{,}42$, $s_B = 1{,}18$, $s_C = 1{,}65$, $s_D = 0{,}94$. Lớp nào có điểm thi đồng đều nhất?
\four{Lớp $10\text{A}$.}{Lớp $10\text{B}$.}{Lớp $10\text{C}$.}{Lớp $10\text{D}$.}

\item Nếu cộng thêm cùng một hằng số $k \neq 0$ vào tất cả các giá trị của một mẫu số liệu, khẳng định nào sau đây \textbf{sai}?
\two{Số trung bình cộng tăng thêm $k$.}{Phương sai tăng thêm $k^2$.}{Khoảng tứ phân vị không thay đổi.}{Độ lệch chuẩn không thay đổi.}

\item Thời gian hoàn thành một bài toán (phút) của $10$ học sinh là: $4;\ 5;\ 5;\ 6;\ 7;\ 7;\ 8;\ 9;\ 10;\ 19$. Do xuất hiện giá trị ngoại lệ $19$, số đặc trưng nào sau đây thích hợp nhất để đại diện cho xu thế trung tâm của mẫu?
\two{Trung vị ($M_e$).}{Số trung bình cộng ($\bar{x}$).}{Khoảng biến thiên ($R$).}{Độ lệch chuẩn ($s$).}

\item Cho hai mẫu số liệu: Mẫu $X$ gồm $\{1;\ 3;\ 5;\ 7\}$ và Mẫu $Y$ gồm $\{2;\ 4;\ 4;\ 6\}$. Hiệu hai phương sai $s_X^2 - s_Y^2$ bằng
\four{$1$.}{$2$.}{$3$.}{$4$.}
\end{enumerate}

\parttitle{PHẦN II. Câu trắc nghiệm đúng sai}
\partnote{Thí sinh trả lời từ câu 1 đến câu 4. Trong mỗi ý a), b), c), d) ở mỗi câu, thí sinh chọn đúng hoặc sai.}
\begin{enumerate}
\item Đo chiều cao của một cột cờ bằng thước đo, ta ghi nhận kết quả gần đúng $h = 15{,}384\text{ m}$ với độ chính xác $d = 0{,}05\text{ m}$.
\begin{enumerate}
    \item Số quy tròn của $h = 15{,}384$ ứng với độ chính xác $d = 0{,}05$ là $15{,}4\text{ m}$.
    \item Chiều cao thực tế của cột cờ chắc chắn lớn hơn $15{,}45\text{ m}$.
    \item Sai số tương đối của phép đo thỏa mãn $\delta_h \le \dfrac{0{,}05}{15{,}384} < 0{,}4\%$.
    \item Nếu quy tròn $h$ đến hàng đơn vị thành $15\text{ m}$ thì sai số tuyệt đối chắc chắn không vượt quá $0{,}35\text{ m}$.
\end{enumerate}

\item Khảo sát số quyển sách đọc được trong học kì I của $12$ học sinh lớp 10A được biểu diễn qua biểu đồ cột tần số bên dưới.
\par\noindent\begin{minipage}[t]{0.61\linewidth}
\begin{enumerate}
    \item Mốt của mẫu số liệu là $M_o = 3$.
    \item Số trung bình cộng của mẫu số liệu bằng $3{,}75$.
    \item Trung vị của mẫu số liệu bằng $3{,}5$.
    \item Khoảng tứ phân vị của mẫu số liệu là $\Delta_Q = 1{,}5$.
\end{enumerate}
\end{minipage}\hfill
\begin{minipage}[t]{0.37\linewidth}\raggedleft\vspace{-10pt}
""" + TIKZ_P2_Q2 + r"""
\end{minipage}

\item Thời gian chạy cự li $100\text{ m}$ (giây) của một vận động viên qua $7$ lần tập luyện lần lượt là:\\
$11{,}2;\ 11{,}5;\ 11{,}6;\ 11{,}8;\ 12{,}0;\ 12{,}1;\ 13{,}8$.
\begin{enumerate}
    \item Khoảng biến thiên của mẫu số liệu bằng $2{,}6$.
    \item Khoảng tứ phân vị của mẫu số liệu bằng $\Delta_Q = 0{,}6$.
    \item Mẫu số liệu trên không có giá trị ngoại lệ.
    \item Số trung bình cộng của mẫu số liệu là $11{,}8$.
\end{enumerate}

\item Điểm kiểm tra $15$ phút môn Toán của hai nhóm học sinh (mỗi nhóm $5$ em) như sau:\\
\textit{Nhóm I:} $6;\ 7;\ 8;\ 9;\ 10$. \qquad\qquad \textit{Nhóm II:} $7;\ 8;\ 8;\ 8;\ 9$.
\begin{enumerate}
    \item Điểm trung bình của Nhóm I lớn hơn điểm trung bình của Nhóm II.
    \item Phương sai của Nhóm I bằng $2{,}5$.
    \item Khoảng biến thiên của Nhóm I gấp đôi khoảng biến thiên của Nhóm II.
    \item Xét theo độ lệch chuẩn, điểm kiểm tra của Nhóm II đồng đều hơn Nhóm I.
\end{enumerate}
\end{enumerate}
\pagebreak

\parttitle{PHẦN III. Câu trắc nghiệm trả lời ngắn}
\partnote{Thí sinh trả lời từ câu 1 đến câu 6.}
\begin{enumerate}
\item Cho số gần đúng $a = 8{,}3746$ với độ chính xác $d = 0{,}02$. Viết số quy tròn của số gần đúng $a$. \answerbox

\item Điểm kiểm tra của $7$ học sinh lần lượt là $7;\ 8;\ x;\ 9;\ 6;\ 10;\ 8$. Biết số trung bình cộng của mẫu số liệu bằng $8$, tìm giá trị của $x$. \answerbox

\item Cho mẫu số liệu gồm $9$ giá trị đã sắp xếp tăng dần: $10;\ 12;\ 15;\ 18;\ 21;\ 24;\ 27;\ 30;\ 36$. Tính khoảng tứ phân vị $\Delta_Q$ của mẫu số liệu trên. \answerbox

\item Số lỗi kỹ thuật trong $10$ ngày vận hành của một dây chuyền là: $2;\ 0;\ 1;\ 3;\ 2;\ 4;\ 1;\ 2;\ 3;\ 2$. Tính phương sai $s^2$ của mẫu số liệu (viết dưới dạng số thập phân). \answerbox

\item Nhiệt độ buổi trưa ($^\circ\text{C}$) của $10$ ngày liên tiếp tại một trạm đo là: $26;\ 28;\ 29;\ 30;\ 31;\ 31;\ 32;\ 33;\ 34;\ m$ (biết $m > 34$ là giá trị lớn nhất, $Q_1 = 29$ và $Q_3 = 33$). Tìm giá trị nguyên nhỏ nhất của $m$ để $m$ là giá trị ngoại lệ của mẫu số liệu trên. \answerbox

\item Biểu đồ bên thống kê số giờ làm thêm trong một tuần của $20$ sinh viên. Tính số giờ làm thêm trung bình cộng mỗi tuần của $20$ sinh viên này (viết kết quả dưới dạng số thập phân).
\par\noindent\begin{minipage}[c]{0.60\linewidth}
\answerbox
\end{minipage}\hfill
\begin{minipage}[c]{0.38\linewidth}\raggedleft
""" + TIKZ_P3_Q6 + r"""
\end{minipage}
\end{enumerate}

\parttitle{PHẦN IV. Câu tự luận}
\partnote{Thí sinh trình bày lời giải chi tiết từ Bài 1 đến Bài 3.}

\essayitem{Bài 1}{1,0 điểm} Một kỹ sư đo kích thước một khu đất hình chữ nhật và thu được chiều dài $a = 45{,}27 \pm 0{,}05\text{ (m)}$ và chiều rộng $b = 20{,}43 \pm 0{,}05\text{ (m)}$.
\begin{enumerate}[label=\textsf{\color{slateBody}\alph*)}, leftmargin=0.6cm, itemsep=2pt]
    \item (0,5 điểm) Hãy viết số quy tròn của hai số gần đúng $45{,}27$ và $20{,}43$ ứng với độ chính xác $d = 0{,}05$.
    \item (0,5 điểm) Tính chu vi gần đúng của khu đất từ hai kích thước quy tròn ở câu a) và chứng tỏ sai số tuyệt đối của chu vi đó so với chu vi đúng $\bar{P} = 2(\bar{a} + \bar{b})$ không vượt quá $0{,}2\text{ m}$.
\end{enumerate}

\essayitem{Bài 2}{1,0 điểm} Điểm thi môn Toán (thang điểm $10$) của một tổ gồm $10$ học sinh được xếp theo thứ tự không giảm: $5{,}0;\ 6{,}0;\ 6{,}5;\ 7{,}0;\ 7{,}5;\ 8{,}0;\ 8{,}0;\ 8{,}5;\ 9{,}0;\ 9{,}5$.
\begin{enumerate}[label=\textsf{\color{slateBody}\alph*)}, leftmargin=0.6cm, itemsep=2pt]
    \item (0,5 điểm) Tìm số trung bình cộng $\bar{x}$, trung vị $M_e$, mốt $M_o$ và các tứ phân vị $Q_1, Q_2, Q_3$ của mẫu số liệu trên.
    \item (0,5 điểm) Tính khoảng biến thiên $R$, khoảng tứ phân vị $\Delta_Q$ và kiểm tra xem mẫu số liệu trên có giá trị ngoại lệ nào hay không.
\end{enumerate}

\essayitem{Bài 3}{1,0 điểm} Một công ty nông nghiệp thử nghiệm hai giống cà phê $A$ và $B$ ở $6$ khu vườn khác nhau, thu được năng suất (đơn vị: tạ/ha) lần lượt như sau:\\
\textit{Giống A:} $27;\ 29;\ 30;\ 30;\ 31;\ 33$. \qquad\qquad \textit{Giống B:} $24;\ 26;\ 30;\ 30;\ 34;\ 36$.
\par\noindent\begin{minipage}[t]{0.60\linewidth}
\begin{enumerate}[label=\textsf{\color{slateBody}\alph*)}, leftmargin=0.6cm, itemsep=2pt]
    \item (0,5 điểm) Tính số trung bình cộng, phương sai và độ lệch chuẩn của năng suất ở mỗi giống cà phê $A$ và $B$ (làm tròn kết quả đến hàng phần trăm).
    \item (0,5 điểm) Xét về độ ổn định năng suất, công ty nên ưu tiên chọn giống nào để trồng đại trà? Giải thích dựa trên số đặc trưng đo độ phân tán và biểu đồ bên.
\end{enumerate}
\end{minipage}\hfill
\begin{minipage}[t]{0.38\linewidth}\raggedleft\vspace{-2pt}
""" + TIKZ_P4_B3 + r"""
\end{minipage}
""")

    # ==================== ĐÁP ÁN & HƯỚNG DẪN GIẢI ====================
    parts.append(r"""\newpage
\pagestyle{dapan}
\setcounter{page}{1}

{\color{navy}\hrule height 1.2pt}\vspace{5pt}
\begin{center}
  {\Large\sffamily\bfseries\color{ink} BẢNG ĐÁP ÁN TỔNG HỢP}\\[2pt]
  {\small\sffamily\color{muted} Đề ôn tập Toán 10 — Chương V. Mẫu số liệu không ghép nhóm (Mã đề 1051)}
\end{center}
\vspace{2pt}{\color{hairline}\hrule height 0.45pt}\vspace{5pt}

\noindent\textsf{\small\textbf{\color{ink}PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn (20 câu)}}
\vspace{2pt}

\begin{center}
\renewcommand{\arraystretch}{1.20}
\arrayrulecolor{hairline}
\begin{tabular}{|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|}
\hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}1}} & \textsf{\textbf{\color{navy}2}} & \textsf{\textbf{\color{navy}3}} & \textsf{\textbf{\color{navy}4}} & \textsf{\textbf{\color{navy}5}} & \textsf{\textbf{\color{navy}6}} & \textsf{\textbf{\color{navy}7}} & \textsf{\textbf{\color{navy}8}} & \textsf{\textbf{\color{navy}9}} & \textsf{\textbf{\color{navy}10}} \\ \hline
\textbf{\color{ink}C} & \textbf{\color{ink}A} & \textbf{\color{ink}D} & \textbf{\color{ink}B} & \textbf{\color{ink}D} & \textbf{\color{ink}A} & \textbf{\color{ink}C} & \textbf{\color{ink}B} & \textbf{\color{ink}A} & \textbf{\color{ink}D} \\ \hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}11}} & \textsf{\textbf{\color{navy}12}} & \textsf{\textbf{\color{navy}13}} & \textsf{\textbf{\color{navy}14}} & \textsf{\textbf{\color{navy}15}} & \textsf{\textbf{\color{navy}16}} & \textsf{\textbf{\color{navy}17}} & \textsf{\textbf{\color{navy}18}} & \textsf{\textbf{\color{navy}19}} & \textsf{\textbf{\color{navy}20}} \\ \hline
\textbf{\color{ink}B} & \textbf{\color{ink}C} & \textbf{\color{ink}A} & \textbf{\color{ink}D} & \textbf{\color{ink}B} & \textbf{\color{ink}C} & \textbf{\color{ink}D} & \textbf{\color{ink}B} & \textbf{\color{ink}A} & \textbf{\color{ink}C} \\ \hline
\end{tabular}
\end{center}

\vspace{2pt}
\noindent\begin{minipage}[t]{0.54\linewidth}
\textsf{\small\textbf{\color{ink}PHẦN II. Câu trắc nghiệm đúng/sai}}\\[2pt]
\renewcommand{\arraystretch}{1.18}
\arrayrulecolor{hairline}
\begin{tabular}{|C{0.9cm}|C{0.7cm}|C{0.7cm}|C{0.7cm}|C{0.7cm}|}
\hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}Câu}} & \textsf{\textbf{\color{navy}a)}} & \textsf{\textbf{\color{navy}b)}} & \textsf{\textbf{\color{navy}c)}} & \textsf{\textbf{\color{navy}d)}} \\ \hline
\textbf{\color{ink}1} & \textbf{\color{navy}Đ} & \color{muted}S & \textbf{\color{navy}Đ} & \color{muted}S \\ \hline
\textbf{\color{ink}2} & \color{muted}S & \textbf{\color{navy}Đ} & \color{muted}S & \textbf{\color{navy}Đ} \\ \hline
\textbf{\color{ink}3} & \textbf{\color{navy}Đ} & \textbf{\color{navy}Đ} & \color{muted}S & \color{muted}S \\ \hline
\textbf{\color{ink}4} & \color{muted}S & \color{muted}S & \textbf{\color{navy}Đ} & \textbf{\color{navy}Đ} \\ \hline
\end{tabular}
\end{minipage}\hfill
\begin{minipage}[t]{0.42\linewidth}
\textsf{\small\textbf{\color{ink}PHẦN III. Trả lời ngắn}}\\[2pt]
\renewcommand{\arraystretch}{1.18}
\arrayrulecolor{hairline}
\begin{tabular}{|C{0.85cm}|C{1.35cm}|C{0.85cm}|C{1.35cm}|}
\hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}Câu}} & \textsf{\textbf{\color{navy}Đáp số}} & \textsf{\textbf{\color{navy}Câu}} & \textsf{\textbf{\color{navy}Đáp số}} \\ \hline
\textbf{\color{ink}1} & $8{,}4$ & \textbf{\color{ink}4} & $1{,}2$ \\ \hline
\textbf{\color{ink}2} & $8$     & \textbf{\color{ink}5} & $40$ \\ \hline
\textbf{\color{ink}3} & $15$    & \textbf{\color{ink}6} & $7{,}6$ \\ \hline
\end{tabular}
\end{minipage}

\vspace{5pt}
\noindent{\color{navy}\rule[-2pt]{2pt}{10pt}}\hspace{5pt}\textsf{\small\textbf{\color{ink}PHẦN IV. Đáp số tự luận:}}\\[2pt]
\small
\textbullet\ \textbf{\color{ink}Bài 1:} a) $45{,}3\text{ m}$ và $20{,}4\text{ m}$. b) $P_0 = 131{,}4\text{ m}$; $\bar{P} \in [131{,}2; 131{,}6] \Rightarrow |\bar{P} - 131{,}4| \le 0{,}2\text{ m}$.\\
\textbullet\ \textbf{\color{ink}Bài 2:} a) $\bar{x} = 7{,}5$; $M_e = Q_2 = 7{,}75$; $M_o = 8{,}0$; $Q_1 = 6{,}5$; $Q_3 = 8{,}5$. b) $R = 4{,}5$; $\Delta_Q = 2{,}0$; không có ngoại lệ.\\
\textbullet\ \textbf{\color{ink}Bài 3:} a) Giống A: $\bar{x}_A = 30$; $s_A^2 \approx 3{,}33$; $s_A \approx 1{,}83$. Giống B: $\bar{x}_B = 30$; $s_B^2 \approx 17{,}33$; $s_B \approx 4{,}16$. b) Chọn Giống A.

\parttitle{HƯỚNG DẪN GIẢI CHI TIẾT}
\vspace{1pt}

\begin{multicols}{2}
\raggedcolumns
\small
\arrayrulecolor{black}

\textsf{\textbf{\color{navy}PHẦN I. TRẮC NGHIỆM}}

\textbf{Câu 1.} Độ chính xác $d = 400$ ở hàng trăm nên quy tròn $a$ đến hàng nghìn: $3\,684\,250 \to 3\,684\,000$. Chọn \textbf{C}.

\textbf{Câu 2.} $d = 0{,}003$ ở hàng phần nghìn nên quy tròn đến hàng phần trăm: $5{,}8764 \to 5{,}88$. Chọn \textbf{A}.

\textbf{Câu 3.} $\delta_a \le \dfrac{0{,}25}{12{,}5} = 0{,}02 = 2\%$. Chọn \textbf{D}.

\textbf{Câu 4.} $C = 20\pi \approx 62{,}83185\text{ cm}$, giá trị gần đúng $62{,}8\text{ cm} \Rightarrow \Delta \approx 0{,}03185 \in (0{,}03; 0{,}04)$. Chọn \textbf{B}.

\textbf{Câu 5.} $\bar{x} = \dfrac{8 + 10 + 7 + 12 + 9 + 10 + 14}{7} = \dfrac{70}{7} = 10$. Chọn \textbf{D}.

\textbf{Câu 6.} Mẫu có $n = 9$ số liệu đã sắp tăng dần, trung vị là số chính giữa (vị trí thứ $5$): $M_e = 7$. Chọn \textbf{A}.

\textbf{Câu 7.} Cỡ $40$ có tần số lớn nhất ($35$ chiếc) nên mốt là $M_o = 40$. Chọn \textbf{C}.

\textbf{Câu 8.} Mẫu gồm $8$ số tăng dần nên $M_e = \dfrac{8 + 9}{2} = 8{,}5$. Chọn \textbf{B}.

\textbf{Câu 9.} Nửa dưới gồm $4$ giá trị $\{12; 15; 18; 20\} \Rightarrow Q_1 = \dfrac{15 + 18}{2} = 16{,}5$. Chọn \textbf{A}.

\textbf{Câu 10.} Nửa trên gồm $5$ giá trị $\{10; 11; 13; 15; 18\} \Rightarrow Q_3 = 13$. Chọn \textbf{D}.

\textbf{Câu 11.} $R = x_{\max} - x_{\min} = 25 - 12 = 13$. Chọn \textbf{B}.

\textbf{Câu 12.} $Q_1 = \dfrac{5 + 6}{2} = 5{,}5$; $Q_3 = \dfrac{11 + 14}{2} = 12{,}5 \Rightarrow \Delta_Q = 12{,}5 - 5{,}5 = 7$. Chọn \textbf{C}.

\textbf{Câu 13.} $Q_3 = 20 + 12 = 32$. Ngưỡng ngoại lệ: $< 20 - 18 = 2$ hoặc $> 32 + 18 = 50$. Chỉ có $52 > 50$. Chọn \textbf{A}.

\textbf{Câu 14.} $\bar{x} = 6 \Rightarrow s^2 = \dfrac{4^2 + 2^2 + 0^2 + 2^2 + 4^2}{5} = \dfrac{40}{5} = 8$. Chọn \textbf{D}.

\textbf{Câu 15.} Độ lệch chuẩn $s = \sqrt{s^2} = \sqrt{12{,}25} = 3{,}5$. Chọn \textbf{B}.

\textbf{Câu 16.} $\bar{x} = \dfrac{40\cdot 4 + 42\cdot 6 + 45\cdot 8 + 50\cdot 2}{20} = \dfrac{872}{20} = 43{,}6\text{ cm}$. Chọn \textbf{C}.

\textbf{Câu 17.} Bốn lớp có cùng trung bình, lớp $10\text{D}$ có độ lệch chuẩn bé nhất ($s_D = 0{,}94$) nên đồng đều nhất. Chọn \textbf{D}.

\textbf{Câu 18.} Khi cộng thêm hằng số $k$ vào mọi giá trị thì phương sai $s^2$ không đổi (không tăng thêm $k^2$). Chọn \textbf{B}.

\textbf{Câu 19.} Khi mẫu có giá trị đột biến ($19$), trung vị $M_e$ phản ánh xu thế trung tâm ổn định nhất. Chọn \textbf{A}.

\textbf{Câu 20.} $s_X^2 = \dfrac{9+1+1+9}{4} = 5$; $s_Y^2 = \dfrac{4+0+0+4}{4} = 2 \Rightarrow s_X^2 - s_Y^2 = 3$. Chọn \textbf{C}.

\textsf{\textbf{\color{navy}PHẦN II. ĐÚNG / SAI}}

\textbf{Câu 1.}
a) $d = 0{,}05$ ở hàng phần trăm $\Rightarrow$ quy tròn đến hàng phần chục được $15{,}4\text{ m}$ (\textbf{Đ}).
b) $\bar{h} \in [15{,}334; 15{,}434]$, không thể lớn hơn $15{,}45\text{ m}$ (\textbf{S}).
c) $\delta_h \le \dfrac{0{,}05}{15{,}384} \approx 0{,}325\% < 0{,}4\%$ (\textbf{Đ}).
d) $|\bar{h} - 15|$ có thể lên tới $15{,}434 - 15 = 0{,}434 > 0{,}35$ (\textbf{S}).

\textbf{Câu 2.} Mẫu sắp xếp ($n = 12$): $2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 6$.\\
a) $M_o = 4 \neq 3$ (\textbf{S}).
b) $\bar{x} = \dfrac{4+9+16+10+6}{12} = \dfrac{45}{12} = 3{,}75$ (\textbf{Đ}).
c) $M_e = \dfrac{4+4}{2} = 4 \neq 3{,}5$ (\textbf{S}).
d) $Q_1 = 3$, $Q_3 = 4{,}5 \Rightarrow \Delta_Q = 1{,}5$ (\textbf{Đ}).

\textbf{Câu 3.}
a) $R = 13{,}8 - 11{,}2 = 2{,}6$ (\textbf{Đ}).
b) $Q_1 = 11{,}5$, $Q_3 = 12{,}1 \Rightarrow \Delta_Q = 0{,}6$ (\textbf{Đ}).
c) $Q_3 + 1{,}5\Delta_Q = 13{,}0 < 13{,}8 \Rightarrow 13{,}8$ là giá trị ngoại lệ (\textbf{S}).
d) $\bar{x} = \dfrac{84{,}0}{7} = 12{,}0 \neq 11{,}8$ (\textbf{S}).

\textbf{Câu 4.}
a) $\bar{x}_1 = \bar{x}_2 = 8$ (\textbf{S}).
b) $s_1^2 = \dfrac{4+1+0+1+4}{5} = 2 \neq 2{,}5$ (\textbf{S}).
c) $R_1 = 4$, $R_2 = 2 \Rightarrow R_1 = 2R_2$ (\textbf{Đ}).
d) $s_2^2 = 0{,}4 < s_1^2 = 2 \Rightarrow s_2 < s_1$, Nhóm II đồng đều hơn (\textbf{Đ}).

\textsf{\textbf{\color{navy}PHẦN III. TRẢ LỜI NGẮN}}

\textbf{Câu 1.} $d = 0{,}02$ ở hàng phần trăm $\Rightarrow$ quy tròn đến hàng phần chục: $\mathbf{8{,}4}$.

\textbf{Câu 2.} $48 + x = 7\cdot 8 = 56 \Rightarrow x = \mathbf{8}$.

\textbf{Câu 3.} $Q_1 = \dfrac{12+15}{2} = 13{,}5$; $Q_3 = \dfrac{27+30}{2} = 28{,}5 \Rightarrow \Delta_Q = 28{,}5 - 13{,}5 = \mathbf{15}$.

\textbf{Câu 4.} $\bar{x} = 2$; $s^2 = \dfrac{0+4+1+1+0+4+1+0+1+0}{10} = \dfrac{12}{10} = \mathbf{1{,}2}$.

\textbf{Câu 5.} $\Delta_Q = 33 - 29 = 4$. Để $m$ là ngoại lệ thì $m > 33 + 1{,}5\cdot 4 = 39 \Rightarrow m_{\min} = \mathbf{40}$.

\textbf{Câu 6.} $\bar{x} = \dfrac{4\cdot 3 + 6\cdot 5 + 8\cdot 7 + 10\cdot 3 + 12\cdot 2}{20} = \dfrac{152}{20} = \mathbf{7{,}6}$.

\textsf{\textbf{\color{navy}PHẦN IV. TỰ LUẬN}}

\textbf{Bài 1.}
a) Độ chính xác $d = 0{,}05$ (hàng phần trăm) nên quy tròn đến hàng phần chục:\\
$45{,}27 \to 45{,}3\text{ m}$ và $20{,}43 \to 20{,}4\text{ m}$.\\
b) Chu vi tính theo kích thước quy tròn: $P_0 = 2(45{,}3 + 20{,}4) = 131{,}4\text{ m}$.\\
Từ $\bar{a} \in [45{,}22; 45{,}32]$ và $\bar{b} \in [20{,}38; 20{,}48]$ suy ra $\bar{P} = 2(\bar{a} + \bar{b}) \in [131{,}2; 131{,}6]$.\\
Do đó $|\bar{P} - P_0| \le 131{,}6 - 131{,}4 = 0{,}2\text{ m}$.

\textbf{Bài 2.}
a) $\bar{x} = \dfrac{75}{10} = 7{,}5$. Trung vị $M_e = Q_2 = \dfrac{7{,}5 + 8{,}0}{2} = 7{,}75$. Mốt $M_o = 8{,}0$.\\
Nửa dưới gồm $5$ số $\Rightarrow Q_1 = 6{,}5$. Nửa trên gồm $5$ số $\Rightarrow Q_3 = 8{,}5$.\\
b) $R = 9{,}5 - 5{,}0 = 4{,}5$; $\Delta_Q = 8{,}5 - 6{,}5 = 2{,}0$.\\
Ta có $Q_1 - 1{,}5\Delta_Q = 3{,}5$ và $Q_3 + 1{,}5\Delta_Q = 11{,}5$. Mọi giá trị đều thuộc $[5{,}0; 9{,}5] \subset [3{,}5; 11{,}5]$ nên mẫu không có giá trị ngoại lệ.

\textbf{Bài 3.}
a) $\bar{x}_A = \dfrac{180}{6} = 30$; $s_A^2 = \dfrac{9+1+0+0+1+9}{6} = \dfrac{10}{3} \approx 3{,}33$; $s_A \approx 1{,}83$.\\
$\bar{x}_B = \dfrac{180}{6} = 30$; $s_B^2 = \dfrac{36+16+0+0+16+36}{6} = \dfrac{52}{3} \approx 17{,}33$; $s_B \approx 4{,}16$.\\
b) Hai giống có năng suất trung bình bằng nhau ($30\text{ tạ/ha}$), nhưng Giống A có phương sai và độ lệch chuẩn nhỏ hơn nhiều ($s_A \approx 1{,}83 < s_B \approx 4{,}16$; trên biểu đồ các điểm của Giống A tập trung sát quanh $\bar{x} = 30$). Vậy nên ưu tiên chọn \textbf{Giống A} để ổn định năng suất.

\end{multicols}
\end{document}
""")

    return "\n\n".join(parts)


def run_pdflatex():
    cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", TEX_PATH.name]
    res = subprocess.run(cmd, cwd=OUT_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if res.returncode != 0:
        log_txt = res.stdout.decode("utf-8", errors="replace")
        raise RuntimeError(f"pdflatex failed!\n{log_txt[-2500:]}")


def find_ans_start_page(pdf_path: Path) -> int:
    doc = pymupdf.open(pdf_path)
    for i, page in enumerate(doc):
        txt = page.get_text("text")
        if "BẢNG ĐÁP ÁN TỔNG HỢP" in txt:
            doc.close()
            return i
    doc.close()
    raise RuntimeError("Could not locate Answer Key start page in compiled PDF!")


def audit_pagination(exam_pdf: Path, ans_pdf: Path):
    doc_exam = pymupdf.open(exam_pdf)
    print(f"\n=== AUDIT EXAM PDF ({len(doc_exam)} pages) ===")
    for pno, page in enumerate(doc_exam, start=1):
        txt = page.get_text("text")
        qs = re.findall(r"Câu\s+(\d+)\.", txt)
        bais = re.findall(r"Bài\s+(\d+)", txt)
        rect = page.rect
        max_y = 0
        for d in page.get_drawings():
            max_y = max(max_y, d["rect"].y1)
        print(f"  Page {pno:2d}: Qs={qs} | Bais={bais} | max_y={max_y:.1f}/{rect.height:.1f}pt")
    doc_exam.close()

    doc_ans = pymupdf.open(ans_pdf)
    print(f"\n=== AUDIT ANS PDF ({len(doc_ans)} pages) ===")
    for pno, page in enumerate(doc_ans, start=1):
        rect = page.rect
        max_y = 0
        for d in page.get_drawings():
            max_y = max(max_y, d["rect"].y1)
        print(f"  Page {pno:2d}: max_y={max_y:.1f}/{rect.height:.1f}pt")
    doc_ans.close()


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TEX_PATH.write_text(generate_tex("XX", "YY"), encoding="utf-8")
    print("[1/4] Pass 1 pdflatex...")
    run_pdflatex()

    ans_start = find_ans_start_page(FULL_PDF)
    doc = pymupdf.open(FULL_PDF)
    total_pages = len(doc)
    doc.close()

    exam_pages = ans_start
    ans_pages = total_pages - exam_pages
    print(f"[2/4] Detected exam_pages={exam_pages}, ans_pages={ans_pages} (total={total_pages}). Updating footers...")

    TEX_PATH.write_text(generate_tex(str(exam_pages), str(ans_pages)), encoding="utf-8")
    run_pdflatex()
    run_pdflatex()

    ans_start2 = find_ans_start_page(FULL_PDF)
    doc = pymupdf.open(FULL_PDF)
    total2 = len(doc)
    assert ans_start2 == exam_pages and total2 == total_pages, f"Page counts shifted: {ans_start2}/{total2}"

    print("[3/4] Splitting into De_On_Tap_Chuong_5_Exam.pdf and De_On_Tap_Chuong_5_Ans.pdf...")
    exam_doc = pymupdf.open()
    exam_doc.insert_pdf(doc, from_page=0, to_page=exam_pages - 1)
    exam_doc.save(EXAM_PDF)
    exam_doc.close()

    ans_doc = pymupdf.open()
    ans_doc.insert_pdf(doc, from_page=exam_pages, to_page=total_pages - 1)
    ans_doc.save(ANS_PDF)
    ans_doc.close()
    doc.close()

    audit_pagination(EXAM_PDF, ANS_PDF)

    print("[4/4] Exporting PDFs to Grade 10 teaching folders...")
    src_map = {"exam": EXAM_PDF, "ans": ANS_PDF, "full": FULL_PDF}
    for dst, kind in EXPORT_TARGETS:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_map[kind], dst)
        print(f"  Copied -> {dst}")

    print("\nBUILD COMPLETE FOR ĐỀ ÔN TẬP CHƯƠNG V!")


if __name__ == "__main__":
    main()
