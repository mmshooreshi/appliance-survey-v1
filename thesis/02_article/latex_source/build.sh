#!/usr/bin/env bash
set -e

echo "=== Compiling Blinded JDM Main Article (main.tex) ==="
/Library/TeX/texbin/xelatex -interaction=nonstopmode main.tex
/Library/TeX/texbin/xelatex -interaction=nonstopmode main.tex

echo "=== Compiling JDM Title Page (title_page.tex) ==="
/Library/TeX/texbin/xelatex -interaction=nonstopmode title_page.tex
/Library/TeX/texbin/xelatex -interaction=nonstopmode title_page.tex

echo "=== Compiling JDM Cover Letter (cover_letter.tex) ==="
/Library/TeX/texbin/xelatex -interaction=nonstopmode cover_letter.tex
/Library/TeX/texbin/xelatex -interaction=nonstopmode cover_letter.tex

cp main.pdf ../final/JDM_Article_Final_Ebadi.pdf
cp title_page.pdf ../final/JDM_Title_Page_Ebadi.pdf
cp cover_letter.pdf ../final/JDM_Cover_Letter_Ebadi.pdf

echo "=== Merging Complete Manuscript Package ==="
/opt/homebrew/bin/pdfunite \
  ../final/JDM_Cover_Letter_Ebadi.pdf \
  ../final/JDM_Title_Page_Ebadi.pdf \
  ../final/JDM_Article_Final_Ebadi.pdf \
  ../final/JDM_Complete_Manuscript_Package_Ebadi.pdf

echo "=== Build Successful! All 4 PDFs generated in ../final/ ==="
ls -lh ../final/*.pdf
