#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Build pipeline for Grade 10 Review Exam: Chương IV. Vectơ — Đề số 7 (Mã đề 1048).
Uses the Minimalist Slate-Navy + Colored TikZ Figures design system (de_mau_minimal.tex).
Generates standalone student exam PDF (3 pages) and teacher answer key PDF (2 pages),
audits pagination, and exports copies to Grade 10 teaching folders.
"""

import re
import shutil
import subprocess
from pathlib import Path
import pymupdf

OUT_DIR = Path(r"d:\Tao_De\Lớp 10\Output\De_On_Tap_Vector_7")
TEX_PATH = OUT_DIR / "De_On_Tap_Vector_7.tex"
FULL_PDF = OUT_DIR / "De_On_Tap_Vector_7.pdf"
EXAM_PDF = OUT_DIR / "De_On_Tap_Vector_7_Exam.pdf"
ANS_PDF = OUT_DIR / "De_On_Tap_Vector_7_Ans.pdf"

EXPORT_TARGETS = [
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\Ôn tập\Vector\De_On_Tap_Vector_7.pdf"), "exam"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\Ôn tập\Vector\Ans\De_On_Tap_Vector_7_Ans.pdf"), "ans"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\BTVN\Chương IV\Đề ôn tập Chương 4 - Vectơ (Đề 7).pdf"), "exam"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\BTVN\Chương IV\Ans\Đề ôn tập Chương 4 - Vectơ (Đề 7 - Đáp án).pdf"), "ans"),
    (Path(r"D:\Document\Dạy học\Dạy lớp 10\BTVN\Chương IV\Ans\Đề ôn tập Chương 4 - Vectơ (Đề 7 - có đáp án).pdf"), "full"),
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
\lfoot{\footnotesize\textsf{\color{muted}Toán 10 KNTT \textbullet\ Chương IV. Vectơ}}
\rfoot{\footnotesize\textsf{\color{muted}Trang \color{ink}\textbf{\thepage/__EXAM_PAGES__}}}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{hairline}\leaders\hrule height \headrulewidth\hfill}}
\renewcommand{\footrulewidth}{0pt}

\fancypagestyle{dapan}{
  \fancyhf{}
  \lhead{\footnotesize\textsf{\textit{\color{muted}\headerQuote}}}
  \rhead{\footnotesize\textsf{\color{muted}Người biên soạn:\ \color{ink}\textbf{Dương Gia Bảo}}}
  \lfoot{\footnotesize\textsf{\textit{\color{muted}Đáp án Đề ôn tập Chương IV. Vectơ (Đề số 7) — Toán 10 KNTT}}}
  \rfoot{\footnotesize\textsf{\color{muted}Trang \color{ink}\textbf{\thepage/__ANS_PAGES__}}}
  \renewcommand{\headrulewidth}{0.4pt}
  \renewcommand{\headrule}{\hbox to\headwidth{\color{hairline}\leaders\hrule height \headrulewidth\hfill}}
  \renewcommand{\footrulewidth}{0pt}
}

\newcommand{\parttitle}[1]{%
  \par\vspace{5pt}\needspace{3\baselineskip}%
  \noindent{\color{navy}\rule[-2.5pt]{2pt}{11.5pt}}\hspace{5pt}%
  {\sffamily\normalsize\bfseries\color{ink}#1}%
  \par\vspace{1.2pt}{\color{hairline}\hrule height 0.45pt}\vspace{2.5pt}\nopagebreak%
}
\newcommand{\partnote}[1]{{\footnotesize\color{muted}\textit{#1}}\par\vspace{1.5pt}}

\newcommand{\four}[4]{\par\vspace{1pt}\noindent\begin{tabularx}{\linewidth}{@{}*{4}{>{\raggedright\arraybackslash}X}@{}}\textsf{\textbf{\color{ink}A.}} #1&\textsf{\textbf{\color{ink}B.}} #2&\textsf{\textbf{\color{ink}C.}} #3&\textsf{\textbf{\color{ink}D.}} #4\end{tabularx}}
\newcommand{\two}[4]{\par\vspace{1pt}\noindent\begin{tabularx}{\linewidth}{@{}*{2}{>{\raggedright\arraybackslash}X}@{}}\textsf{\textbf{\color{ink}A.}} #1&\textsf{\textbf{\color{ink}B.}} #2\\[3.5pt]\textsf{\textbf{\color{ink}C.}} #3&\textsf{\textbf{\color{ink}D.}} #4\end{tabularx}}
\newcommand{\one}[4]{\par\vspace{1pt}\noindent\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X@{}}\textsf{\textbf{\color{ink}A.}} #1\\[3.5pt]\textsf{\textbf{\color{ink}B.}} #2\\[3.5pt]\textsf{\textbf{\color{ink}C.}} #3\\[3.5pt]\textsf{\textbf{\color{ink}D.}} #4\end{tabularx}}

\newcommand{\answerbox}{\unskip{\nobreak\hfill\penalty50\hskip1em\hbox{}\nobreak\hfill\mbox{\textsf{\footnotesize\color{muted}Đáp số:}\ \tikz[baseline=-3pt]\node[draw=hairline!70!ink,line width=0.55pt,fill=surface,rounded corners=2pt,minimum width=1.8cm,minimum height=13pt,inner sep=0pt]{};}}}
\newcommand{\essayitem}[2]{\par\vspace{3.5pt}\needspace{3\baselineskip}\textsf{\textbf{\color{navy}#1.}}\ \textsf{\footnotesize\color{muted}(#2)}\ }

\setlist[enumerate,1]{label=\textsf{\textbf{\color{navy}Câu \arabic*.}},leftmargin=1.15cm,labelsep=.14cm,itemsep=2pt,topsep=1.5pt,parsep=0pt}
\setlist[enumerate,2]{label=\textsf{\color{slateBody}\alph*)},leftmargin=.55cm,itemsep=1.5pt,topsep=0.5pt,parsep=0pt}
\newcolumntype{C}[1]{>{\centering\arraybackslash}m{#1}}
"""

TIKZ_P2_Q1 = r"""\begin{tikzpicture}[scale=0.56, >=Stealth]
  \coordinate (A) at (0,0);
  \coordinate (B) at (2.4,0);
  \coordinate (D) at (1.2,2.078);
  \coordinate (C) at (3.6,2.078);
  \coordinate (O) at (1.8,1.039);
  \fill[figFill] (A) -- (B) -- (C) -- (D) -- cycle;
  \draw[thick, figEdge] (A) -- (B) -- (C) -- (D) -- cycle;
  \draw[dashed, thick, figPrimary] (A) -- (C);
  \draw[dashed, thick, figSecondary] (B) -- (D);
  \pic[draw=figHighlight, thick, angle radius=0.42cm] {angle = B--A--D};
  \node[font=\tiny, text=figHighlight] at (0.95, 0.22) {$60^\circ$};
  \foreach \pt in {A,B,C,D} \fill[figEdge] (\pt) circle (1.6pt);
  \fill[figHighlight] (O) circle (2pt);
  \node[below left, font=\scriptsize\sffamily, text=figEdge] at (A) {$A$};
  \node[below right, font=\scriptsize\sffamily, text=figEdge] at (B) {$B$};
  \node[above right, font=\scriptsize\sffamily, text=figEdge] at (C) {$C$};
  \node[above left, font=\scriptsize\sffamily, text=figEdge] at (D) {$D$};
  \node[above, font=\scriptsize\sffamily, text=figHighlight] at (1.8,1.15) {$O$};
\end{tikzpicture}"""

TIKZ_P3_Q6 = r"""\begin{tikzpicture}[scale=0.54, >=Stealth]
  \fill[figFill, rounded corners=2pt] (-0.38,-0.25) rectangle (0.38,0.25);
  \draw[thick, figEdge, rounded corners=2pt] (-0.38,-0.25) rectangle (0.38,0.25);
  \coordinate (O) at (0.38,0);
  \coordinate (F1) at (2.18,0);
  \coordinate (F2) at (0.38,2.2);
  \draw[->, very thick, figPrimary] (O) -- (F1) node[below, font=\scriptsize, text=figPrimary] {$\vec{F}_1$};
  \draw[->, very thick, figSecondary] (O) -- (F2) node[right, font=\scriptsize, text=figSecondary] {$\vec{F}_2$};
  \draw[figHighlight, semithick] (0.38,0.28) -- (0.66,0.28) -- (0.66,0);
\end{tikzpicture}"""

TIKZ_P4_B3 = r"""\begin{tikzpicture}[scale=0.52, >=Stealth]
  \coordinate (O) at (0,0);
  \coordinate (A) at (1.90,1.10);
  \coordinate (B) at (1.90,3.30);
  \coordinate (E) at (2.85,0);
  \coordinate (N) at (0,3.35);
  \draw[->, figAxis] (-0.2,0) -- (E) node[below, font=\tiny\sffamily, text=figAxis] {$x$ (Đông)};
  \draw[->, figAxis] (0,-0.2) -- (N) node[above, font=\tiny\sffamily, text=figAxis] {$y$ (Bắc)};
  \draw[->, very thick, figPrimary] (O) -- (A) node[pos=0.72, below right, font=\tiny, text=figPrimary] {$400\text{ m}$};
  \draw[->, very thick, figSecondary] (A) -- (B) node[midway, right, font=\tiny, text=figSecondary] {$400\text{ m}$};
  \draw[->, dashed, thick, figHighlight] (O) -- (B);
  \pic[draw=figHighlight, thick, angle radius=0.45cm, "$30^\circ$", angle eccentricity=1.55, font=\tiny, text=figHighlight] {angle = E--O--A};
  \fill[figEdge] (O) circle (1.6pt);
  \fill[figEdge] (A) circle (1.6pt);
  \fill[figHighlight] (B) circle (1.8pt);
  \node[below left, font=\tiny\sffamily, text=figEdge] at (O) {$O$};
  \node[right, font=\tiny\sffamily, text=figEdge] at (1.94,1.02) {$A$};
  \node[above, font=\tiny\sffamily, text=figHighlight] at (B) {$B$};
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
    {\normalsize\sffamily\bfseries\color{ink}ĐỀ ÔN TẬP SỐ 7}
\end{minipage}\hfill
\begin{minipage}[c]{0.52\textwidth}
    \centering
    {\normalsize\sffamily\bfseries\color{ink}ĐỀ ÔN TẬP TOÁN 10 — CHƯƠNG IV. VECTƠ}\\[2pt]
    {\small\sffamily\color{slateBody}NĂM HỌC 2026 -- 2027 \textbullet\ Môn: TOÁN -- Khối lớp 10}\\[1pt]
    {\footnotesize\textit{\color{muted}Thời gian làm bài: 90 phút (không kể thời gian phát đề)}}
\end{minipage}\hfill
\begin{minipage}[c]{0.14\textwidth}
    \raggedleft
    \tikz\node[draw=navy,line width=0.65pt,fill=surface,rounded corners=2.5pt,inner xsep=8pt,inner ysep=3.5pt,align=center]{%
        {\scriptsize\sffamily\color{muted}MÃ ĐỀ}\\[-1pt]
        {\normalsize\sffamily\bfseries\color{navy}1048}%
    };
\end{minipage}

\vspace{5pt}{\color{hairline}\hrule height 0.45pt}\vspace{4pt}
\noindent\textsf{\small\color{ink}\textbf{Họ và tên thí sinh:}}\dotfill\quad\textsf{\small\color{ink}\textbf{SBD:}}\makebox[3.2cm]{\dotfill}\quad\textsf{\small\color{ink}\textbf{Lớp:}}\makebox[1.8cm]{\dotfill}
\vspace{3.5pt}{\color{hairline}\hrule height 0.45pt}\vspace{1pt}

\parttitle{PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn}
\partnote{Thí sinh trả lời từ câu 1 đến câu 20. Mỗi câu hỏi thí sinh chỉ chọn một phương án.}
\begin{enumerate}
\item Cho lục giác đều $ABCDEF$ tâm $O$. Có bao nhiêu vectơ khác vectơ-không cùng phương với $\vec{AD}$ mà điểm đầu và điểm cuối lấy từ sáu đỉnh $A, B, C, D, E, F$?
\four{$2$.}{$3$.}{$4$.}{$6$.}

\item Cho hình vuông $ABCD$ tâm $O$. Mệnh đề nào sau đây \textbf{đúng}?
\four{$|\vec{OA}| = |\vec{OB}|$.}{$\vec{OA} = \vec{OC}$.}{$\vec{AB} = \vec{CD}$.}{$\vec{AC}$ cùng hướng $\vec{BD}$.}

\item Cho sáu điểm bất kì $A, B, C, D, E, F$. Rút gọn biểu thức vectơ $\vec{AB} - \vec{CB} + \vec{CD} - \vec{ED} + \vec{EF}$ ta được
\four{$\vec{FA}$.}{$\vec{AE}$.}{$\vec{AF}$.}{$\vec{0}$.}

\item Cho hình thoi $ABCD$ có cạnh bằng $2a$ và góc $\widehat{ABC} = 60^\circ$. Độ dài của vectơ $\vec{AB} - \vec{AD}$ bằng
\four{$2a$.}{$2a\sqrt{3}$.}{$a\sqrt{3}$.}{$4a$.}

\item Cho tam giác đều $ABC$ có cạnh bằng $a$ và $M$ là trung điểm cạnh $BC$. Độ dài của vectơ $\vec{MA} + \vec{MB}$ bằng
\four{$a$.}{$a\sqrt{3}$.}{$\dfrac{a\sqrt{3}}{2}$.}{$\dfrac{a}{2}$.}

\item Cho tam giác $ABC$ có trọng tâm $G$ và $M$ là trung điểm của cạnh $AB$. Khẳng định nào sau đây đúng?
\four{$\vec{GC} = 2\vec{GM}$.}{$\vec{GC} = \vec{GM}$.}{$\vec{GC} = -3\vec{GM}$.}{$\vec{GC} = -2\vec{GM}$.}

\item Cho tam giác $ABC$. Gọi $D$ là điểm nằm trên đường thẳng $BC$ sao cho $\vec{DB} = -3\vec{DC}$. Phân tích vectơ $\vec{AD}$ theo hai vectơ $\vec{AB}$ và $\vec{AC}$ ta được
\two{$\vec{AD} = \dfrac{3}{4}\vec{AB} + \dfrac{1}{4}\vec{AC}$.}{$\vec{AD} = \dfrac{1}{4}\vec{AB} + \dfrac{3}{4}\vec{AC}$.}{$\vec{AD} = \dfrac{1}{3}\vec{AB} + \dfrac{2}{3}\vec{AC}$.}{$\vec{AD} = \dfrac{1}{4}\vec{AB} - \dfrac{3}{4}\vec{AC}$.}

\item Cho hình bình hành $ABCD$. Gọi $M$ là trung điểm của cạnh $AB$ và $G$ là trọng tâm tam giác $BCD$. Biểu diễn vectơ $\vec{MG}$ theo hai vectơ $\vec{AB}$ và $\vec{AD}$ ta được
\two{$\vec{MG} = \dfrac{1}{3}\vec{AB} + \dfrac{2}{3}\vec{AD}$.}{$\vec{MG} = -\dfrac{1}{6}\vec{AB} + \dfrac{2}{3}\vec{AD}$.}{$\vec{MG} = \dfrac{1}{6}\vec{AB} + \dfrac{2}{3}\vec{AD}$.}{$\vec{MG} = \dfrac{1}{6}\vec{AB} + \dfrac{1}{3}\vec{AD}$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho hai vectơ $\vec{u} = (-4; 3)$ và $\vec{v} = (2; -5)$. Tọa độ của vectơ $\vec{w} = 3\vec{u} - \vec{v}$ là
\four{$(-10; 4)$.}{$(-14; 14)$.}{$(-14; 4)$.}{$(14; -14)$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho $\vec{a} = (3; -2)$, $\vec{b} = (-1; 4)$ và $\vec{c} = (5; 0)$. Biết rằng $\vec{c} = m\vec{a} + n\vec{b}$. Tổng $m + n$ bằng
\four{$1$.}{$-1$.}{$2$.}{$3$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho hai điểm $A(3; -4)$ và $B(-1; 6)$. Tọa độ điểm $C$ đối xứng với $A$ qua $B$ là
\four{$C(-5; 16)$.}{$C(1; 1)$.}{$C(7; -14)$.}{$C(-4; 10)$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho ba điểm $A(2; -1)$, $B(-1; 5)$ và $C(m + 1; 3)$. Giá trị của $m$ để ba điểm $A, B, C$ thẳng hàng là
\four{$m = 1$.}{$m = -3$.}{$m = -1$.}{$m = 3$.}
\pagebreak

\item Trong mặt phẳng tọa độ $Oxy$, cho hai vectơ $\vec{u} = (2m - 1; 4)$ và $\vec{v} = (3; -6)$. Giá trị của $m$ để $\vec{u}$ và $\vec{v}$ cùng phương là
\four{$m = \dfrac{1}{2}$.}{$m = \dfrac{3}{2}$.}{$m = -\dfrac{3}{2}$.}{$m = -\dfrac{1}{2}$.}

\item Cho tam giác $ABC$ vuông tại $A$ có $\widehat{B} = 30^\circ$. Góc giữa hai vectơ $\vec{BC}$ và $\vec{AB}$ bằng
\four{$30^\circ$.}{$150^\circ$.}{$60^\circ$.}{$120^\circ$.}

\item Cho hình vuông $ABCD$ có cạnh bằng $a$. Giá trị của tích vô hướng $\vec{AB} \cdot \vec{BD}$ bằng
\four{$a^2$.}{$a^2\sqrt{2}$.}{$-a^2$.}{$-a^2\sqrt{2}$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho hai vectơ $\vec{a} = (2; -1)$ và $\vec{b} = (-3; 4)$. Giá trị của $(\vec{a} + \vec{b}) \cdot (\vec{a} - \vec{b})$ là
\four{$-20$.}{$20$.}{$30$.}{$-10$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho tam giác $ABC$ có $A(1; -2)$, $B(4; 2)$ và $C(-2; 2)$. Chu vi của tam giác $ABC$ bằng
\four{$12$.}{$15$.}{$16$.}{$18$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho hai vectơ $\vec{u} = (m - 1; 4)$ và $\vec{v} = (m; -3)$. Giá trị dương của tham số $m$ để $\vec{u} \perp \vec{v}$ bằng
\four{$m = 3$.}{$m = 4$.}{$m = 6$.}{$m = 1$.}

\item Trong mặt phẳng tọa độ $Oxy$, cho hai vectơ $\vec{a} = (-2; 0)$ và $\vec{b} = (1; \sqrt{3})$. Góc giữa hai vectơ $\vec{a}$ và $\vec{b}$ bằng
\four{$30^\circ$.}{$60^\circ$.}{$150^\circ$.}{$120^\circ$.}

\item Một người đẩy xe hàng đi được quãng đường $30\text{ m}$ trên mặt sàn phẳng bằng một lực đẩy $\vec{F}$ không đổi có độ lớn $80\text{ N}$, hướng của lực đẩy hợp với hướng chuyển động một góc $30^\circ$. Công sinh ra bởi lực $\vec{F}$ bằng
\four{$1200\sqrt{3}\text{ J}$.}{$1200\text{ J}$.}{$2400\text{ J}$.}{$600\sqrt{3}\text{ J}$.}
\end{enumerate}

\parttitle{PHẦN II. Câu trắc nghiệm đúng sai}
\partnote{Thí sinh trả lời từ câu 1 đến câu 4. Trong mỗi ý a), b), c), d) ở mỗi câu, thí sinh chọn đúng hoặc sai.}
\begin{enumerate}
\item Cho hình thoi $ABCD$ có cạnh bằng $4$ và góc $\widehat{BAD} = 60^\circ$, gọi $O$ là giao điểm của hai đường chéo (xem hình vẽ bên).
\par\noindent\begin{minipage}[t]{0.71\linewidth}
\begin{enumerate}
    \item Độ dài đường chéo $BD = 4$.
    \item Độ dài vectơ tổng $|\vec{AB} + \vec{AD}| = 8$.
    \item Tích vô hướng $\vec{BA} \cdot \vec{BC} = 8$.
    \item Độ dài vectơ hiệu $|\vec{OA} - \vec{OB}| = 4$.
\end{enumerate}
\end{minipage}\hfill
\begin{minipage}[t]{0.27\linewidth}\raggedleft\vspace{-10pt}
""" + TIKZ_P2_Q1 + r"""
\end{minipage}

\item Cho hình bình hành $ABCD$. Gọi $E$ là trung điểm của cạnh $BC$ và điểm $F$ thuộc cạnh $CD$ sao cho $DF = \dfrac{1}{4}DC$.
\begin{enumerate}
    \item $\vec{AE} = \dfrac{1}{2}\vec{AB} + \vec{AD}$.
    \item $\vec{AF} = \dfrac{1}{4}\vec{AB} + \vec{AD}$.
    \item $\vec{EF} = -\dfrac{3}{4}\vec{AB} + \dfrac{1}{2}\vec{AD}$.
    \item Hai vectơ $\vec{EF}$ và $\vec{BD}$ cùng phương.
\end{enumerate}

\item Trong mặt phẳng tọa độ $Oxy$, cho ba điểm $A(1; 1)$, $B(5; 4)$ và $C(-2; 5)$.
\begin{enumerate}
    \item Độ dài đoạn thẳng $AB = 5$.
    \item Tam giác $ABC$ vuông cân tại $A$.
    \item Trọng tâm $G$ của tam giác $ABC$ có tọa độ là $G\!\left(\dfrac{4}{3}; 3\right)$.
    \item Tích vô hướng $\vec{BA} \cdot \vec{BC} = 50$.
\end{enumerate}

\item Cho hai vectơ $\vec{a}$ và $\vec{b}$ thỏa mãn $|\vec{a}| = 3$, $|\vec{b}| = 4$ và $\vec{a} \cdot \vec{b} = -6$.
\begin{enumerate}
    \item Góc giữa hai vectơ $\vec{a}$ và $\vec{b}$ bằng $60^\circ$.
    \item Độ dài vectơ $\vec{a} + \vec{b}$ bằng $\sqrt{13}$.
    \item Giá trị $|\vec{a} - \vec{b}| = 5$.
    \item $(2\vec{a} + \vec{b}) \cdot \vec{a} = 12$.
\end{enumerate}
\end{enumerate}
\pagebreak

\parttitle{PHẦN III. Câu trắc nghiệm trả lời ngắn}
\partnote{Thí sinh trả lời từ câu 1 đến câu 6.}
\begin{enumerate}
\item Cho tam giác $ABC$ vuông tại $A$ có $AB = 12$ và $AC = 16$. Tính độ dài của vectơ $\vec{u} = \vec{AB} + \vec{AC}$. \answerbox

\item Cho tam giác $ABC$. Gọi $E$ là điểm thuộc cạnh $BC$ sao cho $BE = 2EC$ và $F$ là trung điểm của cạnh $AC$. Biết rằng $\vec{EF} = x\vec{AB} + y\vec{AC}$. Tính giá trị biểu thức $P = -9x - 12y$. \answerbox

\item Trong mặt phẳng tọa độ $Oxy$, cho ba điểm $A(2; 3)$, $B(1; 1)$ và $C(3; 5)$. Điểm $D(x_D; y_D)$ thỏa mãn $2\vec{DA} - \vec{DB} + \vec{DC} = \vec{0}$. Tính giá trị $S = x_D + y_D$. \answerbox

\item Trong mặt phẳng tọa độ $Oxy$, cho hai vectơ $\vec{a} = (3; 1)$ và $\vec{b} = (1; 3)$. Tính $\cos(\vec{a}, \vec{b})$ (viết kết quả dưới dạng số thập phân). \answerbox

\item Trong mặt phẳng tọa độ $Oxy$, cho hai điểm $A(2; 2)$, $B(-2; 5)$ và điểm $M(0; m)$ thuộc trục tung $Oy$ với $m > 2$. Tìm giá trị của $m$ để tam giác $MAB$ vuông tại $M$. \answerbox

\item Hai bạn cùng kéo một chiếc thuyền bằng hai lực $\vec{F}_1$ và $\vec{F}_2$ vuông góc với nhau ($\vec{F}_1 \perp \vec{F}_2$), độ lớn lần lượt là $F_1 = 150\text{ N}$ và $F_2 = 200\text{ N}$ (xem hình vẽ). Tính độ lớn hợp lực $F = |\vec{F}_1 + \vec{F}_2|$ (đơn vị: Newton).
\par\noindent\begin{minipage}[c]{0.68\linewidth}
\answerbox
\end{minipage}\hfill
\begin{minipage}[c]{0.30\linewidth}\raggedleft
""" + TIKZ_P3_Q6 + r"""
\end{minipage}
\end{enumerate}

\parttitle{PHẦN IV. Câu tự luận}
\partnote{Thí sinh trình bày lời giải chi tiết từ Bài 1 đến Bài 3.}

\essayitem{Bài 1}{1,0 điểm} Cho hình bình hành $ABCD$. Gọi $M$ là điểm thuộc cạnh $AB$ sao cho $AM = \dfrac{1}{3}AB$ và điểm $N$ thuộc đường chéo $BD$ sao cho $BN = \dfrac{2}{5}BD$.
\begin{enumerate}[label=\textsf{\color{slateBody}\alph*)}, leftmargin=0.6cm, itemsep=2pt]
    \item (0,5 điểm) Hãy biểu diễn hai vectơ $\vec{CM}$ và $\vec{CN}$ theo hai vectơ $\vec{AB}$ và $\vec{AD}$.
    \item (0,5 điểm) Chứng minh rằng ba điểm $C, M, N$ thẳng hàng.
\end{enumerate}

\essayitem{Bài 2}{1,0 điểm} Trong mặt phẳng tọa độ $Oxy$, cho tam giác $ABC$ có $A(0; 6)$, $B(-3; 0)$ và $C(6; 0)$.
\begin{enumerate}[label=\textsf{\color{slateBody}\alph*)}, leftmargin=0.6cm, itemsep=2pt]
    \item (0,5 điểm) Tính tích vô hướng $\vec{AB} \cdot \vec{AC}$ và diện tích tam giác $ABC$.
    \item (0,5 điểm) Tìm tọa độ trực tâm $H$ của tam giác $ABC$.
\end{enumerate}

\essayitem{Bài 3}{1,0 điểm} Một chiếc drone bay từ trạm điều khiển $O$ theo lộ trình gồm hai đoạn: đoạn thứ nhất bay thẳng $400\text{ m}$ theo hướng chếch $30^\circ$ về phía Bắc so với hướng Đông đến vị trí $A$; đoạn thứ hai bay tiếp $400\text{ m}$ theo hướng chính Bắc đến vị trí $B$ (xem hình vẽ). Chọn hệ trục tọa độ $Oxy$ với gốc $O$, tia $Ox$ hướng về phía Đông và tia $Oy$ hướng về phía Bắc (đơn vị trên mỗi trục tính bằng mét).
\par\noindent\begin{minipage}[t]{0.68\linewidth}
\begin{enumerate}[label=\textsf{\color{slateBody}\alph*)}, leftmargin=0.6cm, itemsep=2pt]
    \item (0,5 điểm) Tìm tọa độ các vectơ $\vec{OA}$, $\vec{AB}$ và $\vec{OB}$ trong hệ trục tọa độ đã chọn.
    \item (0,5 điểm) Tính khoảng cách đường chim bay từ trạm $O$ đến vị trí $B$ và xác định góc hợp bởi hướng $\vec{OB}$ với hướng Đông (tia $Ox$).
\end{enumerate}
\end{minipage}\hfill
\begin{minipage}[t]{0.30\linewidth}\raggedleft\vspace{-10pt}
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
  {\small\sffamily\color{muted} Đề ôn tập Toán 10 — Chương IV. Vectơ — Đề số 7 (Mã đề 1048)}
\end{center}
\vspace{2pt}{\color{hairline}\hrule height 0.45pt}\vspace{5pt}

\noindent\textsf{\small\textbf{\color{ink}PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn (20 câu)}}
\vspace{2pt}

\begin{center}
\renewcommand{\arraystretch}{1.22}
\arrayrulecolor{hairline}
\begin{tabular}{|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|C{0.95cm}|}
\hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}1}} & \textsf{\textbf{\color{navy}2}} & \textsf{\textbf{\color{navy}3}} & \textsf{\textbf{\color{navy}4}} & \textsf{\textbf{\color{navy}5}} & \textsf{\textbf{\color{navy}6}} & \textsf{\textbf{\color{navy}7}} & \textsf{\textbf{\color{navy}8}} & \textsf{\textbf{\color{navy}9}} & \textsf{\textbf{\color{navy}10}} \\ \hline
\textbf{\color{ink}D} & \textbf{\color{ink}A} & \textbf{\color{ink}C} & \textbf{\color{ink}B} & \textbf{\color{ink}A} & \textbf{\color{ink}D} & \textbf{\color{ink}B} & \textbf{\color{ink}C} & \textbf{\color{ink}B} & \textbf{\color{ink}D} \\ \hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}11}} & \textsf{\textbf{\color{navy}12}} & \textsf{\textbf{\color{navy}13}} & \textsf{\textbf{\color{navy}14}} & \textsf{\textbf{\color{navy}15}} & \textsf{\textbf{\color{navy}16}} & \textsf{\textbf{\color{navy}17}} & \textsf{\textbf{\color{navy}18}} & \textsf{\textbf{\color{navy}19}} & \textsf{\textbf{\color{navy}20}} \\ \hline
\textbf{\color{ink}A} & \textbf{\color{ink}C} & \textbf{\color{ink}D} & \textbf{\color{ink}B} & \textbf{\color{ink}C} & \textbf{\color{ink}A} & \textbf{\color{ink}C} & \textbf{\color{ink}B} & \textbf{\color{ink}D} & \textbf{\color{ink}A} \\ \hline
\end{tabular}
\end{center}

\vspace{2pt}
\noindent\begin{minipage}[t]{0.54\linewidth}
\textsf{\small\textbf{\color{ink}PHẦN II. Câu trắc nghiệm đúng/sai}}\\[2pt]
\renewcommand{\arraystretch}{1.20}
\arrayrulecolor{hairline}
\begin{tabular}{|C{0.9cm}|C{0.7cm}|C{0.7cm}|C{0.7cm}|C{0.7cm}|}
\hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}Câu}} & \textsf{\textbf{\color{navy}a)}} & \textsf{\textbf{\color{navy}b)}} & \textsf{\textbf{\color{navy}c)}} & \textsf{\textbf{\color{navy}d)}} \\ \hline
\textbf{\color{ink}1} & \textbf{\color{navy}Đ} & \color{muted}S & \color{muted}S & \textbf{\color{navy}Đ} \\ \hline
\textbf{\color{ink}2} & \color{muted}S & \textbf{\color{navy}Đ} & \textbf{\color{navy}Đ} & \color{muted}S \\ \hline
\textbf{\color{ink}3} & \textbf{\color{navy}Đ} & \textbf{\color{navy}Đ} & \color{muted}S & \color{muted}S \\ \hline
\textbf{\color{ink}4} & \color{muted}S & \textbf{\color{navy}Đ} & \color{muted}S & \textbf{\color{navy}Đ} \\ \hline
\end{tabular}
\end{minipage}\hfill
\begin{minipage}[t]{0.42\linewidth}
\textsf{\small\textbf{\color{ink}PHẦN III. Trả lời ngắn}}\\[2pt]
\renewcommand{\arraystretch}{1.20}
\arrayrulecolor{hairline}
\begin{tabular}{|C{0.85cm}|C{1.35cm}|C{0.85cm}|C{1.35cm}|}
\hline
\rowcolor{surface}
\textsf{\textbf{\color{navy}Câu}} & \textsf{\textbf{\color{navy}Đáp số}} & \textsf{\textbf{\color{navy}Câu}} & \textsf{\textbf{\color{navy}Đáp số}} \\ \hline
\textbf{\color{ink}1} & $20$ & \textbf{\color{ink}4} & $0{,}6$ \\ \hline
\textbf{\color{ink}2} & $5$  & \textbf{\color{ink}5} & $6$ \\ \hline
\textbf{\color{ink}3} & $8$  & \textbf{\color{ink}6} & $250$ \\ \hline
\end{tabular}
\end{minipage}

\vspace{6pt}
\noindent{\color{navy}\rule[-2pt]{2pt}{10pt}}\hspace{5pt}\textsf{\small\textbf{\color{ink}PHẦN IV. Đáp số tự luận:}}\\[3pt]
\small
\textbullet\ \textbf{\color{ink}Bài 1:} a) $\vec{CM} = -\dfrac{2}{3}\vec{AB} - \vec{AD}$; $\vec{CN} = -\dfrac{2}{5}\vec{AB} - \dfrac{3}{5}\vec{AD}$. b) $\vec{CN} = \dfrac{3}{5}\vec{CM} \Rightarrow C, M, N$ thẳng hàng.\\
\textbullet\ \textbf{\color{ink}Bài 2:} a) $\vec{AB}\cdot\vec{AC} = 18$; $S_{\triangle ABC} = 27$. b) $H(0; 3)$.\\
\textbullet\ \textbf{\color{ink}Bài 3:} a) $\vec{OA} = (200\sqrt{3}; 200)$, $\vec{AB} = (0; 400)$, $\vec{OB} = (200\sqrt{3}; 600)$. b) $OB = 400\sqrt{3}\text{ m}$; góc $= 60^\circ$.

\parttitle{HƯỚNG DẪN GIẢI CHI TIẾT}
\vspace{1pt}

\begin{multicols}{2}
\raggedcolumns
\small
\arrayrulecolor{black}

\textsf{\textbf{\color{navy}PHẦN I. TRẮC NGHIỆM}}

\textbf{Câu 1.} Có $3$ đường thẳng song song mang các cặp đỉnh là $AD, BC, EF$. Mỗi cặp đỉnh tạo được $2$ vectơ ngược hướng. Tổng cộng $3 \times 2 = 6$ vectơ. Chọn \textbf{D}.

\textbf{Câu 2.} Hình vuông $ABCD$ tâm $O$ có $OA = OB$ nên $|\vec{OA}| = |\vec{OB}|$. Chọn \textbf{A}.

\textbf{Câu 3.} $(\vec{AB} - \vec{CB}) + (\vec{CD} - \vec{ED}) + \vec{EF} = \vec{AC} + \vec{CE} + \vec{EF} = \vec{AF}$. Chọn \textbf{C}.

\textbf{Câu 4.} $\widehat{ABC} = 60^\circ \Rightarrow \widehat{BAD} = 120^\circ$. $|\vec{AB} - \vec{AD}| = BD = 2a\sqrt{3}$. Chọn \textbf{B}.

\textbf{Câu 5.} Gọi $I$ là trung điểm $AB \Rightarrow |\vec{MA} + \vec{MB}| = 2MI = AC = a$. Chọn \textbf{A}.

\textbf{Câu 6.} Trọng tâm $G$ chia trung tuyến $CM$ theo tỉ số $GC = 2GM$ và ngược hướng nên $\vec{GC} = -2\vec{GM}$. Chọn \textbf{D}.

\textbf{Câu 7.} $\vec{AD} - \vec{AB} = -3(\vec{AD} - \vec{AC}) \Leftrightarrow 4\vec{AD} = \vec{AB} + 3\vec{AC} \Leftrightarrow \vec{AD} = \dfrac{1}{4}\vec{AB} + \dfrac{3}{4}\vec{AC}$. Chọn \textbf{B}.

\textbf{Câu 8.} $\vec{AM} = \dfrac{1}{2}\vec{AB}$; $\vec{AG} = \dfrac{\vec{AB} + \vec{AC} + \vec{AD}}{3} = \dfrac{2}{3}\vec{AB} + \dfrac{2}{3}\vec{AD} \Rightarrow \vec{MG} = \dfrac{1}{6}\vec{AB} + \dfrac{2}{3}\vec{AD}$. Chọn \textbf{C}.

\textbf{Câu 9.} $\vec{w} = 3(-4; 3) - (2; -5) = (-12 - 2; 9 + 5) = (-14; 14)$. Chọn \textbf{B}.

\textbf{Câu 10.} Giải hệ $3m - n = 5$ và $-2m + 4n = 0 \Rightarrow m = 2, n = 1 \Rightarrow m + n = 3$. Chọn \textbf{D}.

\textbf{Câu 11.} $B$ là trung điểm $AC \Rightarrow C = 2B - A = (-2 - 3; 12 + 4) = (-5; 16)$. Chọn \textbf{A}.

\textbf{Câu 12.} $\vec{AB} = (-3; 6)$, $\vec{AC} = (m - 1; 4)$. Thẳng hàng $\Leftrightarrow -12 - 6(m - 1) = 0 \Leftrightarrow m = -1$. Chọn \textbf{C}.

\textbf{Câu 13.} $\vec{u}\parallel\vec{v} \Leftrightarrow (2m - 1)(-6) = 12 \Leftrightarrow 2m - 1 = -2 \Leftrightarrow m = -\dfrac{1}{2}$. Chọn \textbf{D}.

\textbf{Câu 14.} $(\vec{BC}, \vec{AB}) = 180^\circ - \widehat{B} = 180^\circ - 30^\circ = 150^\circ$. Chọn \textbf{B}.

\textbf{Câu 15.} $\vec{AB}\cdot\vec{BD} = a\cdot a\sqrt{2}\cdot\cos 135^\circ = -a^2$. Chọn \textbf{C}.

\textbf{Câu 16.} $(\vec{a} + \vec{b})\cdot(\vec{a} - \vec{b}) = |\vec{a}|^2 - |\vec{b}|^2 = (4 + 1) - (9 + 16) = -20$. Chọn \textbf{A}.

\textbf{Câu 17.} $AB = 5$, $AC = 5$, $BC = 6 \Rightarrow P = 5 + 5 + 6 = 16$. Chọn \textbf{C}.

\textbf{Câu 18.} $\vec{u}\perp\vec{v} \Leftrightarrow m(m - 1) - 12 = 0 \Leftrightarrow m = 4$ (nhận) hoặc $m = -3$ (loại). Chọn \textbf{B}.

\textbf{Câu 19.} $\cos(\vec{a}, \vec{b}) = \dfrac{-2}{2\cdot 2} = -\dfrac{1}{2} \Rightarrow (\vec{a}, \vec{b}) = 120^\circ$. Chọn \textbf{D}.

\textbf{Câu 20.} $A = 80 \cdot 30 \cdot \cos 30^\circ = 1200\sqrt{3}\text{ J}$. Chọn \textbf{A}.

\textsf{\textbf{\color{navy}PHẦN II. ĐÚNG / SAI}}

\textbf{Câu 1.}
a) $\triangle ABD$ đều cạnh $4 \Rightarrow BD = 4$ (\textbf{Đ}).
b) $|\vec{AB} + \vec{AD}| = AC = 4\sqrt{3} \neq 8$ (\textbf{S}).
c) $\vec{BA}\cdot\vec{BC} = 4\cdot 4\cdot\cos 120^\circ = -8 \neq 8$ (\textbf{S}).
d) $|\vec{OA} - \vec{OB}| = |\vec{BA}| = 4$ (\textbf{Đ}).

\textbf{Câu 2.}
a) $\vec{AE} = \vec{AB} + \dfrac{1}{2}\vec{AD}$ (\textbf{S}).
b) $\vec{AF} = \vec{AD} + \vec{DF} = \dfrac{1}{4}\vec{AB} + \vec{AD}$ (\textbf{Đ}).
c) $\vec{EF} = \vec{AF} - \vec{AE} = -\dfrac{3}{4}\vec{AB} + \dfrac{1}{2}\vec{AD}$ (\textbf{Đ}).
d) $\vec{BD} = -\vec{AB} + \vec{AD}$, do $\dfrac{-3/4}{-1} \neq \dfrac{1/2}{1}$ nên không cùng phương (\textbf{S}).

\textbf{Câu 3.}
a) $\vec{AB} = (4; 3) \Rightarrow AB = 5$ (\textbf{Đ}).
b) $\vec{AC} = (-3; 4) \Rightarrow AB = AC = 5$ và $\vec{AB}\cdot\vec{AC} = 0$ (\textbf{Đ}).
c) $G = \left(\dfrac{1+5-2}{3}; \dfrac{1+4+5}{3}\right) = \left(\dfrac{4}{3}; \dfrac{10}{3}\right)$ (\textbf{S}).
d) $\vec{BA}\cdot\vec{BC} = (-4; -3)\cdot(-7; 1) = 28 - 3 = 25 \neq 50$ (\textbf{S}).

\textbf{Câu 4.}
a) $\cos(\vec{a}, \vec{b}) = \dfrac{-6}{12} = -\dfrac{1}{2} \Rightarrow (\vec{a}, \vec{b}) = 120^\circ$ (\textbf{S}).
b) $|\vec{a} + \vec{b}| = \sqrt{9 + 16 + 2(-6)} = \sqrt{13}$ (\textbf{Đ}).
c) $|\vec{a} - \vec{b}| = \sqrt{9 + 16 - 2(-6)} = \sqrt{37} \neq 5$ (\textbf{S}).
d) $(2\vec{a} + \vec{b})\cdot\vec{a} = 2|\vec{a}|^2 + \vec{a}\cdot\vec{b} = 18 - 6 = 12$ (\textbf{Đ}).

\textsf{\textbf{\color{navy}PHẦN III. TRẢ LỜI NGẮN}}

\textbf{Câu 1.} $|\vec{AB} + \vec{AC}| = 2AM = BC = \sqrt{12^2 + 16^2} = \mathbf{20}$.

\textbf{Câu 2.} $\vec{AE} = \dfrac{1}{3}\vec{AB} + \dfrac{2}{3}\vec{AC}$; $\vec{AF} = \dfrac{1}{2}\vec{AC} \Rightarrow \vec{EF} = -\dfrac{1}{3}\vec{AB} - \dfrac{1}{6}\vec{AC}$.\\
Suy ra $P = -9\left(-\dfrac{1}{3}\right) - 12\left(-\dfrac{1}{6}\right) = 3 + 2 = \mathbf{5}$.

\textbf{Câu 3.} $2\vec{DA} - \vec{DB} + \vec{DC} = \vec{0} \Rightarrow D = \dfrac{2A - B + C}{2} = (3; 5) \Rightarrow S = 3 + 5 = \mathbf{8}$.

\textbf{Câu 4.} $\cos(\vec{a}, \vec{b}) = \dfrac{3\cdot 1 + 1\cdot 3}{\sqrt{10}\cdot\sqrt{10}} = \dfrac{6}{10} = \mathbf{0{,}6}$.

\textbf{Câu 5.} $\vec{MA}\cdot\vec{MB} = 0 \Leftrightarrow -4 + (2 - m)(5 - m) = 0 \Leftrightarrow m^2 - 7m + 6 = 0 \Leftrightarrow m = 1$ (loại) hoặc $m = \mathbf{6}$.

\textbf{Câu 6.} $F = \sqrt{F_1^2 + F_2^2} = \sqrt{150^2 + 200^2} = \mathbf{250}\text{ N}$.

\textsf{\textbf{\color{navy}PHẦN IV. TỰ LUẬN}}

\textbf{Bài 1.}
a) $\vec{CM} = \vec{CA} + \vec{AM} = (-\vec{AB} - \vec{AD}) + \dfrac{1}{3}\vec{AB} = -\dfrac{2}{3}\vec{AB} - \vec{AD}$.\\
$\vec{CN} = \vec{CB} + \vec{BN} = -\vec{AD} + \dfrac{2}{5}(\vec{AD} - \vec{AB}) = -\dfrac{2}{5}\vec{AB} - \dfrac{3}{5}\vec{AD}$.\\
b) Ta có $\vec{CN} = \dfrac{3}{5}\left(-\dfrac{2}{3}\vec{AB} - \vec{AD}\right) = \dfrac{3}{5}\vec{CM}$. Hai vectơ $\vec{CN}, \vec{CM}$ cùng phương nên $C, M, N$ thẳng hàng.

\textbf{Bài 2.}
a) $\vec{AB} = (-3; -6)$, $\vec{AC} = (6; -6) \Rightarrow \vec{AB}\cdot\vec{AC} = -18 + 36 = 18$.\\
$BC = 9$, chiều cao ứng với $BC$ là $d(A, Ox) = 6 \Rightarrow S_{\triangle ABC} = \dfrac{1}{2}\cdot 9\cdot 6 = 27$.\\
b) Gọi $H(x_H; y_H)$. Do $\vec{BC} = (9; 0)$ nên $\vec{AH}\cdot\vec{BC} = 0 \Leftrightarrow 9x_H = 0 \Rightarrow x_H = 0$.\\
$\vec{BH}\cdot\vec{AC} = 0 \Leftrightarrow 3\cdot 6 + y_H(-6) = 0 \Rightarrow y_H = 3$. Vậy $H(0; 3)$.

\textbf{Bài 3.}
a) $\vec{OA} = (400\cos 30^\circ; 400\sin 30^\circ) = (200\sqrt{3}; 200)$.\\
$\vec{AB} = (0; 400)$; $\vec{OB} = \vec{OA} + \vec{AB} = (200\sqrt{3}; 600)$.\\
b) $OB = \sqrt{(200\sqrt{3})^2 + 600^2} = \sqrt{480\,000} = 400\sqrt{3}\text{ m}$.\\
Góc $\alpha$ hợp bởi $\vec{OB}$ và tia $Ox$: $\cos\alpha = \dfrac{200\sqrt{3}}{400\sqrt{3}} = \dfrac{1}{2} \Rightarrow \alpha = 60^\circ$.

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

    print("[3/4] Splitting into De_On_Tap_Vector_7_Exam.pdf and De_On_Tap_Vector_7_Ans.pdf...")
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

    print("\nBUILD COMPLETE FOR ĐỀ ÔN TẬP VECTƠ SỐ 7!")


if __name__ == "__main__":
    main()
