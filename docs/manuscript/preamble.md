# PDF preamble

The declarations below supply the standard Template PDF environments. The
combined renderer supplies the title page and bibliography layout.

```latex
\usepackage{graphicx}
\usepackage{listings}
\newtheorem{theorem}{Theorem}[section]
\newtheorem{remark}[theorem]{Remark}
\newtheorem{example}[theorem]{Example}
```
