# Word report format

All reports use the layout of `part2/Part_II_Gauss_Newton_Report.docx`
(A4, Times New Roman 11 pt, numbered sections, grey-header tables, bracketed references).

Build a report from its Markdown source (pandoc and LibreOffice needed):

```
pandoc REPORT.md -o raw.docx --reference-doc=part2/Part_II_Gauss_Newton_Report.docx
python tools/word_format/postprocess_docx.py raw.docx REPORT.docx '[[w1,w2,...], ...]'
soffice --headless --convert-to pdf REPORT.docx
```

The optional third argument gives column widths (twips) for each table in order.

Table widths used: Part I `'[[950,3700,950,3900]]'`; Part III `'[[3400,1000,1100,1500,2400],[2000,5500,2000],[1500,1300,1200,1900,1800,1800],[3400,1700,1700,1700],[2300,1700,1700,1700,2100],[2000,1600,1600,1800,2500],[3400,1700,1700,1700]]'` (run pandoc from `part3/` so `report_figures/` resolves).
