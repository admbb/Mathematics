% mathexam.cls — 高质量中国数学试卷与教学讲义统一文档类 (v1.1)
% 融合 BHCexam 题型与双版设计思想 + MathGeometry 语义化几何绘图系统
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{mathexam}[2026/12/10 v1.1 Unified Chinese Math Exam & Lecture Class]

\RequirePackage{kvoptions}
\SetupKeyvalOptions{family=MATHEXAM, prefix=MATHEXAM@}

\DeclareStringOption[teacher]{edition}   % student | teacher
\DeclareStringOption[lecture]{mode}      % lecture | exam | gaokao | worksheet | competition
\DeclareStringOption[color]{theme}       % color (默认双版统一) | print (纯黑白印刷)
\DeclareStringOption[10pt]{fontsize}

\DeclareStringOption[a4]{layout}
\ProcessKeyvalOptions*

\newif\ifmgwide
\def\mgEight{8k2col}
\def\mgThree{a3two}
\ifx\MATHEXAM@layout\mgEight\mgwidetrue\fi
\ifx\MATHEXAM@layout\mgThree\mgwidetrue\fi
\ifmgwide\PassOptionsToClass{twocolumn}{article}\fi
\edef\mgload{\noexpand\LoadClass[\MATHEXAM@fontsize]{article}}\mgload

\RequirePackage{mathfonts}
\RequirePackage{mathgeometry}
\RequirePackage{mathlayout}
\RequirePackage{mathquestions}

% 统一应用版式主题（双版完全一致）与内容开关（仅控制解析/填空显隐）
\AtBeginDocument{%
  \mathsettheme{\MATHEXAM@theme}%
  \mathsetedition{\MATHEXAM@edition}%
}

\endinput
