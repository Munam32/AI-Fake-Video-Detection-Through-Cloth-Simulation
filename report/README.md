# Deliverable II report

The LaTeX source for Deliverable II (Chapters 1–6). Chapters 1–3, and the doc's sections merged into Chapter 5, are copied verbatim from `Deliverable II AI Fake Video Det.docx`.

## Build on Overleaf
1. Upload `report_overleaf.zip` with New Project → Upload Project.
2. Set the main document to `main.tex`. The default compiler (pdfLaTeX) works; BibTeX runs automatically.

## Folders
- `main.tex`: preamble (layout matching the GeoSync sample report), title page and contents.
- `chapters/`: one file per chapter.
- `figures/`: PNG exports of every diagram, used by the chapters.
- `diagrams/`: editable draw.io sources. You can open any `.drawio` file at app.diagrams.net.

## Changing a diagram
Edit `diagrams/build_diagrams.py` and run it to regenerate the `.drawio` files, then export them to PNG:
```
cd diagrams
python build_diagrams.py                 # or: python build_diagrams.py seq_demo
draw.io.exe -x -f png -s 2 -b 10 -o ../figures/NAME.png NAME.drawio
```
If you edit a `.drawio` file by hand in diagrams.net instead, export it with File → Export as → PNG, at zoom 200% and border 10. Running `build_diagrams.py` again overwrites hand edits.
