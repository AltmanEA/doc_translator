# NOTES — Доверительный интервал / Confidence interval

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://en.wikipedia.org/wiki/Confidence_interval> | Wikipedia contributors | CC BY-SA 4.0 | 2026-11-25 |
| ru | <https://ru.wikipedia.org/wiki/Доверительный_интервал> | Википедия (рус.) | CC BY-SA 4.0 | 2026-11-25 |

## Причина no-reference

Статус: `status: no-reference (en)`. Русский файл удалён владельцем, лежит в `.scratch/rejected_math*` (причиной удаления было расхождение с текущей версией Википедии).

### Доказательства отсутствия шаблона `{{переведённая статья}}`:

Англоязычная статья «Confidence interval» (`https://en.wikipedia.org/wiki/Confidence_interval`) создана **Michael Hardy** при первой же ревизии, timestamp `2003-07-27T22:09:45Z`, комментарий пустой. Это оригинальная статья, а не перевод — она является первичным источником, а не переводом какой-либо другой статьи.

Русскоязычная статья «Доверительный интервал» создана пользователем **ПБХ** (`https://ru.wikipedia.org/w/index.php?title=%D0%94%D0%BE%D0%B2%D0%B5%D1%80%D0%B8%D1%82%D0%B5%D0%BB%D1%8C%D0%BD%D1%8B%D0%B9_%D0%B8%D0%BD%D1%82%D0%B5%D1%80%D0%B2%D0%B0%D0%BB&action=raw&printable=yes`), timestamp `2007-04-17T19:44:16Z`, комментарий: «Новая: Доверительный интервал в математической статистике...». Статья создана независимо, не как перевод английской версии. Шаблон `{{переведённая статья}}` отсутствует в обеих версиях (проверено raw-выгрузкой ru-wiki).

Русская статья независима: она не содержит разметки перевода и имеет иную структуру разделов (определение → примеры → байесовский доверительный интервал → см. также → примечания → литература) по сравнению с английской (definition → methods of derivation → example → interpretation → common misunderstandings → comparison with credible intervals → history).

### Где ru-файлы сейчас

Файл `ru.md` пары 06 удалён владельцем полигона как недействительная пара (архив `.scratch/rejected_math*` очищен 2026-11-25 после приёмки; `.scratch` — рабочая область, не часть репозитория).

### Проверка added=0 через check_pair против en-wiki

Файл `en.md` пары 06 — точная копия `action=raw&printable=yes` английской Википедии: `added=0`, `removed=0`, `verdict: OK` (подтверждено скриптом check_pair.sh).

### Лицензия

Обе статьи опубликованы под лицензией CC BY-SA 4.0 (Terms of Use Wikimedia Foundation, <https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use>). URL-формат для raw-загрузки: `https://en.wikipedia.org/w/index.php?title=<Стр>&action=raw` / `https://ru.wikipedia.org/w/index.php?title=<Стр>&action=raw`.

## Что должен сохранить перевод

```invariants
{{Cite journal |last1=Greenland |first1=Sander |last2=Senn |first2=Stephen J. |last3=Rothman |first3=Kenneth J. |last4=Carlin |first4=John B. |last5=Poole |first5=Charles |last6=Goodman |first6=Steven N. |last7=Altman |first7=Douglas G. |date=April 2016 |title=Statistical tests, P values, confidence intervals, and power: a guide to misinterpretations |journal=European Journal of Epidemiology |volume=31 |issue=4 |pages=337–350 |doi=10.1007/s10654-016-0149-3 |issn=0393-2990 |pmc=4877414 |pmid=27209009}}
{{Reflist|30em|refs=

<ref name=CH>Cox D.R., Hinkley D.V. (1974) ''Theoretical Statistics'', Chapman & Hall, p49, p209</ref>

<ref name=Morey>{{cite journal |last1= Morey|first1=R. D. |last2=Hoekstra|first2= R.|last3=Rouder|first3=J. N. | last4=Lee|first4=M. D.|last5=Wagenmakers|first5=E.-J.|date= 2016|title= The Fallacy of Placing Confidence in Confidence Intervals |journal= Psychonomic Bulletin & Review|volume= 23|issue= 1|pages= 103–123|doi= 10.3758/s13423-015-0947-8|pmid=26450628 |pmc=4742505 }}
{{Cite journal |last1=Dekking |first1=Frederik Michel |last2=Kraaikamp |first2=Cornelis |last3=Lopuhaä |first3=Hendrik Paul |last4=Meester |first4=Ludolf Erwin |date=2005 |title=A Modern Introduction to Probability and Statistics |url=https://link.springer.com/book/10.1007/1-84628-168-7 |journal=Springer Texts in Statistics |language=en-gb |doi=10.1007/1-84628-168-7 |isbn=978-1-85233-896-1 |issn=1431-875X|url-access=subscription }}
{{Cite journal |last=Belia |first=Sarah |last2=Fidler |first2=Fiona |last3=Williams |first3=Jennifer |last4=Cumming |first4=Geoff |date=December 2005 |title=Researchers misunderstand confidence intervals and standard error bars |url=https://pubmed.ncbi.nlm.nih.gov/16392994 |journal=Psychological Methods |volume=10 |issue=4 |pages=389–396 |doi=10.1037/1082-989X.10.4.389 |issn=1082-989X |pmid=16392994}}
{{cite journal | last1 = Neyman | first1 = J. | author-link = Jerzy Neyman | year = 1937 | title = Outline of a Theory of Statistical Estimation Based on the Classical Theory of Probability | jstor = 91337 | journal = [[Philosophical Transactions of the Royal Society A]] | volume = 236 | issue = 767| pages = 333–380 | doi=10.1098/rsta.1937.0005| bibcode = 1937RSPTA.236..333N | doi-access = free }}
{{cite journal | last1 = Kiefer | first1 = J. | author-link = Jack Kiefer (mathematician) | year = 1977 | title = Conditional Confidence Statements and Confidence Estimators (with discussion) | jstor = 2286460 | journal = Journal of the American Statistical Association | volume = 72 | issue = 360a| pages = 789–827 | doi=10.1080/01621459.1977.10479956}}
{{cite journal|last1=Morey|first1=R. D.|last2=Hoekstra|first2=R.|last3=Rouder|first3=J. N.|last4=Lee|first4=M. D.|last5=Wagenmakers|first5=E.-J.|title=The fallacy of placing confidence in confidence intervals|journal=Psychonomic Bulletin & Review|volume=23|issue=1|year=2016|pages=103–123|doi=10.3758/s13423-015-0947-8|pmid=26450628|pmc=4742505}}
{{Cite journal|last=Altman|first=Douglas G.|date=1991|title=Statistics in medical journals: Developments in the 1980s|url=https://onlinelibrary.wiley.com/doi/abs/10.1002/sim.4780101206|journal=Statistics in Medicine|language=en|volume=10|issue=12|pages=1897–1913|doi=10.1002/sim.4780101206|pmid=1805317 |issn=1097-0258|url-access=subscription}}
{{cite journal
| last1=Fisher | first1=R. A. | authorlink1=Ronald Fisher
| date=1930
| title=Inverse Probability
| journal=[[Mathematical Proceedings of the Cambridge Philosophical Society]]
| volume=26
| issue=4
| pages=528–535
| doi=10.1017/S0305004100016297| bibcode=1930PCPS...26..528F | hdl=2440/15206
| hdl-access=free
}}
{{Cite journal|last1=Gardner|first1=Martin J.|last2=Altman|first2=Douglas G.|date=1988|title=Estimating with confidence|url=https://doi.org/10.1136/bmj.296.6631.1210|journal=British Medical Journal|language=en|volume=296|issue=6631|pages=1210–1211|doi=10.1136/bmj.296.6631.1210 |pmid=3133015 |pmc=2545695 }}
{{Cite journal |last1=Tan |first1=Sze Huey |last2=Tan |first2=Say Beng |date=2010-09-01 |title=The Correct Interpretation of Confidence Intervals |journal=Proceedings of Singapore Healthcare |language=EN |volume=19 |issue=3 |pages=276–278 |doi=10.1177/201010581001900316 |issn=2010-1058|doi-access=free }}
{{cite journal |last= Steiger|first=J. H. |date= 2004|title= Beyond the F test: Effect size confidence intervals and tests of close fit in the analysis of variance and contrast analysis|journal= Psychological Methods|volume= 9|issue= 2|pages= 164–182|doi= 10.1037/1082-989x.9.2.164|pmid=15137887 }}
{{cite journal |last= Welch|first=B. L. |date= 1939|title= On Confidence Limits and Sufficiency, with Particular Reference to Parameters of Location|jstor= 2235987 |journal= The Annals of Mathematical Statistics|volume= 10|issue= 1|pages= 58–69| doi= 10.1214/aoms/1177732246|doi-access= free}}
{{cite journal |last= Pratt|first=J. W. |date= 1961| title= Book Review: Testing Statistical Hypotheses. by E. L. Lehmann|jstor= 2282344 |journal= Journal of the American Statistical Association|volume= 56|issue= 293|pages= 163–167|doi= 10.1080/01621459.1961.10482103}}
{{cite journal | doi=10.21037/jtd.2017.09.14 | doi-access=free | title=Using the confidence interval confidently | date=2017 | last1=Hazra | first1=Avijit | journal=Journal of Thoracic Disease | volume=9 | issue=10 | pages=4124–4129 | pmid=29268424 | pmc=5723800 }}
{{Cite book |last=Bolstad |first=William M. |url=https://www.worldcat.org/title/122338165 |title=Introduction to Bayesian statistics |date=2007 |publisher=John Wiley |isbn=978-0-470-14115-1 |edition=2nd |location=Hoboken, N.J |pages=223–236 |oclc=122338165}}
{{cite journal | last1 = Robinson | first1 = G.K. | year = 1975 | title = Some Counterexamples to the Theory of Confidence Intervals | jstor = 2334498 | journal = Biometrika | volume = 62 | issue = 1| pages = 155–161 | doi=10.1093/biomet/62.1.155}}
{{cite journal |last= Robinson|first=G. K. |date= 1975|title= Some Counterexamples to the Theory of Confidence Intervals|jstor= 2334498 |journal= Biometrika|volume= 62| issue= 1|pages= 155–161|doi=10.2307/2334498}}
{{Cite web |title=Confidence Intervals |url=http://www.stat.yale.edu/Courses/1997-98/101/confint.htm |website=Yale Department of Statistics |access-date=2025-04-05}}
{{cite book |first=George G. |last=Roussas |year=1997 |title=A Course in Mathematical Statistics |edition=2nd |publisher=Academic Press |page=397}}
{{Annotated link|CDF-based nonparametric confidence interval|Cumulative distribution function-based nonparametric confidence interval}}
{{Webarchive|url=https://web.archive.org/web/20160809093746/http://health.utah.gov/opha/IBIShelp/ConfInts.pdf |date=2016-08-09 }}
http://www.phil.vt.edu/dmayo/PhilStatistics/In%20Defense%20of%20the%20Neyman-Pearson%20Theory%20of%20Confidence%20Intervals.pdf
http://demonstrations.wolfram.com/ConfidenceIntervalsConfidenceLevelSampleSizeAndMarginOfError/
https://web.archive.org/web/20090404113030/http://www.danielsoper.com/statcalc/calc27.aspx
https://web.archive.org/web/20090703130234/http://www.danielsoper.com/statcalc/calc28.aspx
https://web.archive.org/web/20090806085113/http://www.danielsoper.com/statcalc/calc26.aspx
https://web.archive.org/web/20111122062933/http://www.latrobe.edu.au/psy/esci/
{{MathWorld | urlname = ConfidenceInterval | title = Confidence Interval}}
{{Short description|Range to estimate an unknown parameter}}
http://www.ejwagenmakers.com/inpress/HoekstraEtAlPBR.pdf
{{Annotated link|CLs upper limits (particle physics)}}
{{springer|title=Confidence estimation|id=p/c024620}}
https://doi.org/10.1080/01621459.1927.10502953</ref
{{Annotated link|Robust confidence intervals}}
https://doi.org/10.1093/biomet/26.4.404</ref
https://doi.org/10.1214/aoms/1177732585</ref
{{Annotated link|Confidence distribution}}
https://worldcat.org/en/title/195948</ref
{{Annotated link|Credence (statistics)}}
{{Annotated link|Estimation statistics}}
http://www.usablestats.com/tutorials/CI
{{Annotated link|Confidence region}}
https://www.jstor.org/stable/91337
<ref name="using_confidently"/>
https://doi.org/10.2307/2342192
<ref name="using_confidently">
<v(X)) \approx\ \gamma</math>
{{Annotated link|Error bar}}
{{Annotated link|p-value}}
{{isbn|978-0-7619-2499-9}}
{{isbn|978-1-4992-7353-3}}
<ref name="Neyman1934" />
<ref name="Neyman1970" />
http://www.causeweb.org/
<math display="inline">
<ref name="Neyman1934">
<ref name="Neyman1970">
<math display="block">
<ref name="Dekking" />
{{isbn|0-521-05165-7}}
{{isbn|1-58488-007-4}}
<ref name="Jiang He">
<ref name="Neyman" />
{{Authority control}}
<ref name="Dekking">
<ref name="Morey" />
{{Commons category}}
<ref name=Morey />
<ref name="CH" />
<ref name="Tan"/>
<ref name=Neyman>
<ref name=":2"/>
<ref name="Tan">
{{JSTOR|187185}}
<ref name=":2">
<ref name=Mayo>
{{Statistics}}
</blockquote>
{{divcolend}}
<blockquote>
{{refbegin}}
{{\sqrt{n}}
{{divcol}}
{{refend}}
</sup>
<math>
{{cS}}
<ref>
<sup>
```

## Трудные места

- id: NM-01 | ожидание: перевод | описание: «frequentist inference» — «частотный вывод» или «частотный подход»; не путать с байесовским выводом.
- id: NM-02 | ожидание: перевод | описание: «coverage probability» — «вероятность покрытия», не «точность покрытия».
- id: NM-03 | ожидание: перевод | описание: «point estimate» — «точечная оценка» (не «точная оценка»).
- id: NM-04 | ожидание: перевод | описание: «credible interval» (байесовский) — «достоверный интервал» или «крибл-интервал»; в русском тексте выше использовано «достоверный интервал».
- id: NM-05 | ожидание: перевод | описание: «conservative» в контексте CIs — «консервативный» (работает в сторону защиты), а не «скупой» / «осторожный».
- id: NM-06 | ожидание: перевод | описание: Номера формул (1), (2), (3) — должны оставаться сквозными в обеих версиях.

## Что должен сохранить перевод

При переписывании новой пары необходимо:
1. Копировать файлы из RAW-источников (`action=raw&printable=yes`) напрямую, без редактирования.
2. Проверить `added=0` через `check_pair.sh`.
3. Сохранить нумерованные формулы, ссылки `[1]..[26]`, обозначения греческих букв $\mu,\sigma,\theta,\phi,\alpha,\gamma$ — они часть математического языка и не переводятся.
