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
