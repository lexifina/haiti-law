# Konstitisyon Repiblik Ayiti 1987 (Haitian Creole, ht)

Official Haitian Creole text of the Constitution of the Republic of Haiti, as published in Le Moniteur No. 36-A
(extraordinary issue, 142nd year, Tuesday 28 April 1987): "Konstitisyon Repiblik Ayiti 1987". The text gives 10 March 1987
as the date it was passed by the Constituent Assembly and 29 March 1987 as the date it was ratified (Atik 298 and the
publication order printed at the end of the issue). Version dated 1987-03-29, the same date as the French text as enacted
held in `constitution/`.

Later amendments are not reflected. Current text: French, in `constitution/`.

- Source: scan of the Moniteur issue, University of Florida Digital Collections, https://ufdc.ufl.edu/AA00000626/00001 (page images 5 to 42; sha256 of each
  image in `tools/constitution/ht1987_sources.txt`). No digital text of the Creole version is published by the state.
- Method: pages rendered, split into their two columns, read by character recognition, then corrected by hand against the
  page images, every article, line by line; cross-checked against two further independent recognition runs.
  `tools/constitution/ht1987_transcription.txt` is the corrected page text, `tools/constitution/append_ht_1987.py`
  rebuilds these files from it.
- Spelling, accents, capitals, hyphens and punctuation follow the scan, including its printing irregularities (for
  example "Asamble", "asannble", "lôt", "Ui (8) jou", "is Minis" in Atik 166). Stray specks and marks of the scan are not reproduced.
- Layout: `preambule.md` (the unnumbered opening, "Premye koze"), `art-NNN.md` for "Atik N", `art-NNN-MM.md` for the numbered
  paragraphs the scan prints as "N-M:" (heading "Atik N.M", as in the French files), `siyati.md` (secretaries and members
  of the Assembly named at the end). Titles, chapters and sections (Tit, Chapit, Seksyon) are not reproduced; the
  unnumbered paragraphs that follow an article stay in that article's file.
- Numbering as printed, normalised in the file names: the scan prints "Atik 131" for the article that follows Atik 137
  (file `art-137-01.md`), "Atik 236:2", "Atik 284: 3:", "Atik 267:4:", "Atik 24:", "Atik. 207" and "200--1".
- Words that the scan prints damaged or lost, read from context (Atik 32 list item, 54, 131 item 4, 142, 150, 153, 250,
  264-3, 267-5; Atik 293 "(10)"), and the faded left margin of the page carrying Atik 129 to 131, were read from the page
  images; nothing was supplied from the French text except the number in Atik 293.
- Article set compared with the French text as enacted in 1987 held in this repository: the same, except that the French has
  art-041-01 (a numbered paragraph of Atik 41 that the Creole prints inside Atik 41) and the Creole numbers `art-003-01` to
  `art-003-03`, `art-036-07` and `art-195-01` as separate paragraphs. Against today's French text the Creole also has the
  articles the 2011 amendment removed or renumbered.
