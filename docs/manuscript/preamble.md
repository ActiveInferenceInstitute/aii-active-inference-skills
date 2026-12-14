# PDF preamble

The declarations below supply the standard Template PDF environments. The
combined renderer supplies the cover, plates, and bibliography layout. The
PDF hook suppresses the printed contents page after the plates so the written
abstract starts on physical page 5. Template still supplies PDF bookmarks and
HTML navigation.

```latex
\usepackage[left=12mm,right=12mm,top=18mm,bottom=18mm]{geometry}
% The native frontmatter writer emits the ToC command after processing this preamble.
\AtBeginDocument{\expandafter\let\csname tableofcontents\endcsname\relax}
% Keep displayed page numbers aligned with physical pages after the title page.
\AddToHook{env/titlepage/after}{\setcounter{page}{2}}
\AddToHookNext{cmd/section/before}{\thispagestyle{plain}}
% The frontmatter minipages are inside horizontal boxes with no surrounding
% paragraph to close. LaTeX restores paragraph tagging inside each minipage.
\AddToHook{env/minipage/begin}{\ifinner\ifhmode\tagpdfparaOff\fi\fi}
% The replay instructions use decimal numbers. The only unordered list in
% this edition is the bibliography, whose entries have no printed marker.
\tagpdfsetup{
  role/new-attribute={enumerate}{/O /List /ListNumbering /Decimal},
  role/new-attribute={itemize}{/O /List /ListNumbering /None}
}
\usepackage{graphicx}
\usepackage{placeins}
\usepackage{listings}
\usepackage{xcolor}
\definecolor{SkillsLink}{HTML}{{{LINK_COLOR_HEX}}}
\AtBeginDocument{\hypersetup{linkcolor=SkillsLink,citecolor=SkillsLink,urlcolor=SkillsLink}}
\AddToHook{env/Highlighting/begin}{\selectcolormodel{gray}}
\newtheorem{theorem}{Theorem}[section]
\newtheorem{remark}[theorem]{Remark}
\newtheorem{example}[theorem]{Example}
```
