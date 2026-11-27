# NOTES — Корреляция / Correlation

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://en.wikipedia.org/w/index.php?title=Correlation&action=raw&printable=yes> | Wikipedia contributors | CC BY-SA 4.0 | 2026-11-25 |

## Причина no-reference

Статус: `status: no-reference (en)`. Русский файл `ru.md` отсутствует — удалён владельцем (ru-статьи Википедии признаны самостоятельными, не переводами).

### Доказательства отсутствия шаблона `{{переведённая статья}}`:

Англоязычная статья «Correlation» (`https://en.wikipedia.org/wiki/Correlation`) создана анонимным пользователем **18.87.0.115** при первой ревизии, timestamp `2002-12-11T23:43:17Z`, комментарий пустой. Это оригинальная статья — первичный источник.

Русскоязычная статья «Корреляция» создана анонимно, пользователь **217.23.67.208**, timestamp `2005-02-05T00:07:24Z`, комментарий пустой. Статья создана независимо. Шаблон `{{переведённая статья}}` отсутствует в обеих версиях (проверено raw-выгрузкой ru-wiki: `https://ru.wikipedia.org/w/index.php?title=%D0%9A%D0%BE%D1%80%D1%80%D0%B5%D0%BB%D1%8F%D1%86%D0%B8%D1%8F&action=raw`).

Различия структуры источников:
- EN: Coefficients → Common misconceptions → Properties → Correlation matrices → Bivariate normal distribution → Other measures of association → See also → References → Further reading → External links.
- RU: Корреляция и взаимосвязь величин → Показатели корреляции → Свойства коэффициента корреляции → Корреляционный анализ → См. также → Примечания → Литература → Ссылки.

Обе версии являются самостоятельными статьями одного термина, а не переводом друг друга.

### Где ru-файлы сейчас

Файл `ru.md` пары 08 удалён владельцем; рабочий архив `.scratch` (вне репозитория) очищен после приёмки. Утрата незначима: удалённая копия не была переводом (см. «Причина no-reference»), при необходимости ru-текст по теме берётся из `ru.wikipedia.org` по raw-URL.

### Проверка added=0 через check_pair против en-wiki

Файл `en.md` пары 08 — точная копия `action=raw&printable=yes` английской Википедии: `added=0`, `removed=0`, `verdict: OK` (подтверждено скриптом check_pair.sh).

### Лицензия

Статья опубликована под лицензией CC BY-SA 4.0 (Terms of Use Wikimedia Foundation, <https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use>). URL-формат для raw-загрузки: `https://en.wikipedia.org/w/index.php?title=<Стр>&action=raw` / `https://ru.wikipedia.org/w/index.php?title=<Стр>&action=raw`.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **Correlation** vs **Association** — «корреляция» (обычно линейная связь) vs «ассоциация» (общее отношение между переменными). Английский текст чётко различает эти понятия; русский чаще использует «корреляция» обобщённо.
- id: NM-02 | ожидание: перевод | описание: **Product-moment coefficient** — «моментный коэффициент», точнее «коэффициент корреляции Пирсона».
- id: NM-03 | ожидание: перевод | описание: **Rank correlation** — «ранговая корреляция» или «корреляция рангов».
- id: NM-04 | ожидание: перевод | описание: **Independence of stochastic processes** — «независимость стохастических процессов».
- id: NM-05 | ожидание: перевод | описание: **Uncorrelatedness ≠ Independence** — «отсутствие корреляции ≠ независимость». Ключевой нюанс: нулевая корреляция означает отсутствие *линейной* связи, но не исключает нелинейную зависимость.
- id: NM-06 | ожидание: перевод | описание: **Bivariate normal distribution** — «совместное нормальное распределение»; русская статья этот раздел пропускает.
- id: NM-07 | ожидание: перевод | описание: **Scatter plot** — «диаграмма рассеяния» или «размаха точек».
- id: NM-08 | ожидание: перевод | описание: **Sensitivity to the data distribution** — «чувствительность к распределению данных».

## Что должен сохранить перевод

```invariants
{{cite journal | last1 = Karch | first1 = Julian D. | last2 = Perez-Alonso | first2 = Andres F. | last3 = Bergsma | first3 = Wicher P. | title = Beyond Pearson's Correlation: Modern Nonparametric Independence Tests for Psychological Research | journal = Multivariate Behavioral Research | doi = 10.1080/00273171.2024.2347960 | date = 2024-08-04 | volume = 59 | issue = 5 | pages = 957–977 | pmid = 39097830 | hdl = 1887/4108931 | hdl-access = free }}
{{cite journal | last1 = Nikolić | first1 = D | last2 = Muresan | first2 = RC | last3 = Feng | first3 = W | last4 = Singer | first4 = W | year = 2012 | title = Scaled correlation analysis: a better way to compute a cross-correlogram | journal = European Journal of Neuroscience | volume = 35| issue = 5| pages = 1–21 | doi = 10.1111/j.1460-9568.2011.07987.x | pmid = 22324876 | s2cid = 4694570 }}
{{cite journal|title=Computing a Nearest Correlation Matrix with Factor Structure.|journal= SIAM J. Matrix Anal. Appl.|date=2010|first1=Rudiger|last1=Borsdorf|first2=Nicholas J.|last2=Higham|first3=Marcos|last3=Raydan|volume=31|issue=5|pages=2603–2622|doi=10.1137/090776718|url= https://eprints.maths.manchester.ac.uk/1523/1/SML002603.pdf}}
{{cite journal | last1 = Székely | first1 = G. J. Rizzo | last2 = Bakirov | first2 = N. K. | year = 2007 | title = Measuring and testing independence by correlation of distances | journal = [[Annals of Statistics]] | volume = 35 | issue = 6| pages = 2769–2794 | doi = 10.1214/009053607000000505 | arxiv = 0803.4101 | s2cid = 5661488 }}
{{cite journal | last1 = Reimherr | first1 = Matthew | last2 = Nicolae | first2 = Dan L. | title = On Quantifying Dependence: A Framework for Developing Interpretable Measures | journal = Statistical Science | volume = 28 | issue = 1 | pages = 116–130 | year = 2013 | doi = 10.1214/12-STS405 | arxiv = 1302.5233 }}
{{cite web|url=http://www.mathworks.com/matlabcentral/fileexchange/20846|title=A MATLAB Toolbox for computing Weighted Correlation Coefficients|archive-url=https://web.archive.org/web/20210424091029/https://www.mathworks.com/matlabcentral/fileexchange/20846-weighted-correlation-matrix|archive-date=24 April 2021}}
{{cite journal|title=A quadratically convergent Newton method for computing the nearest correlation matrix.|journal= SIAM J. Matrix Anal. Appl.|date=2006|first1=HOUDUO|last1=Qi|first2=DEFENG|last2=Sun|volume=28|issue=2|pages=360–385|doi=10.1137/050624509|url= http://scholarbank.nus.edu.sg/handle/10635/102741}}
{{cite journal | last1 = Székely | first1 = G. J. | last2 = Rizzo | first2 = M. L. | year = 2009 | title = Brownian distance covariance | journal = Annals of Applied Statistics | volume = 3 | issue = 4| pages = 1233–1303 | doi = 10.1214/09-AOAS312 | pmid = 20574547 | pmc = 2889501 | arxiv = 1010.0297 }}
{{cite journal | last1 = Rodgers | first1 = J. L. | last2 = Nicewander | first2 = W. A. | year = 1988 | title = Thirteen ways to look at the correlation coefficient | journal = The American Statistician | volume = 42 | issue = 1| pages = 59–66 | jstor=2685263 | doi=10.1080/00031305.1988.10475524}}
{{cite journal |last=Taraldsen |first=Gunnar |date=2021 |title=The confidence density for correlation |journal=Sankhya A |volume=85 |pages=600–616 |lang=en |s2cid=244594067 |issn=0976-8378 |doi=10.1007/s13171-021-00267-y |doi-access=free|hdl=11250/3133125 |hdl-access=free }}
{{cite arXiv | last1 = Simon | first1 = Noah | last2 = Tibshirani | first2 = Robert | title = Comment on "Detecting Novel Associations In Large Data Sets" by Reshef Et Al, Science Dec 16, 2011 | year = 2014 | eprint = 1401.7645 | class = stat.ME | pages = 3 }}
{{cite journal|title=Computing the nearest correlation matrix—a problem from finance|journal=IMA Journal of Numerical Analysis|date=2002|first=Nicholas J.|last=Higham|volume=22|issue=3|pages=329–343|doi=10.1093/imanum/22.3.329|citeseerx=10.1.1.661.2180}}
{{cite journal | last=Aldrich | first=John | journal=Statistical Science | volume=10 | issue=4 | year=1995 | pages=364–376 | title=Correlations Genuine and Spurious in Pearson and Yule | jstor=2246135 | doi=10.1214/ss/1177009870| doi-access=free }}
{{cite book|last1=Oestreicher|first1=J. & D. R.|title=Plague of Equals: A science thriller of international disease, politics and drug discovery|date=February 26, 2015|publisher=Omega Cat Press|location=California|isbn=978-0963175540|pages=408}}
{{cite journal|last=Francis|first=DP|author2=Coats AJ|author3=Gibson D|title=How high can a correlation coefficient be?|journal=Int J Cardiol|year=1999|volume=69|pages=185–199|doi=10.1016/S0167-5273(99)00028-5|issue=2|pmid=10549842}}
{{cite report |last=Taraldsen |first=Gunnar |date=2020 |title=Confidence in correlation |lang=en |type=preprint |doi=10.13140/RG.2.2.23673.49769 |website=researchgate.net |url=http://rgdoi.net/10.13140/RG.2.2.23673.49769}}
{{cite journal | last=Anscombe | first=Francis J. | year=1973 | title=Graphs in statistical analysis | journal=The American Statistician | volume=27 | issue=1 | pages=17–21 | jstor=2682899 | doi=10.2307/2682899}}
{{cite book |author=John Nicholas Zorich |title=The History of Correlation |year=2024 |isbn=9781003527893 |url=https://doi.org/10.1201/9781003527893 |publisher=Taylor & Francis |doi=10.1201/9781003527893 }}
{{cite book | author=Park, Kun Il| title=Fundamentals of Probability and Stochastic Processes with Applications to Communications| publisher=Springer | year=2018 | isbn=978-3-319-68074-3}}
{{cite web | title=Glossary of Statistical Terms | website=SticiGui | date=2019-09-02 | url=https://www.stat.berkeley.edu/~stark/SticiGui/Text/gloss.htm | access-date=2025-12-18}}
{{cite book|last=Thorndike|first=Robert Ladd|title=Research problems and techniques (Report No. 3)|year=1947|publisher=US Govt. print. off.|location=Washington DC}}
{{Copy edit|for=[[Wikipedia:Manual of Style/Accessibility|accessibility]] and some minor issues with grammar, style or cohesion|date=April 2026}}
https://web.archive.org/web/20150407112430/http://www.biostat.katerynakon.in.ua/en/association/correlation.html
https://www.scribd.com/doc/299546673/Proof-that-the-Sample-Bivariate-Correlation-has-limits-plus-or-minus-1
{{Further|Pearson product-moment correlation coefficient#Sensitivity to the data distribution}}
{{dfni|[[Pearson product-moment correlation coefficient|Pearson correlation coefficient]]}}
{{Main|Spearman's rank correlation coefficient|Kendall tau rank correlation coefficient}}
<span class="anchor" id="Other measures of dependence among random variables">
{{See also|Normally distributed and uncorrelated does not imply independent}}
https://papers.nips.cc/paper/5138-the-randomized-dependence-coefficient.pdf
{{See also|Pearson product-moment correlation coefficient#Variants}}
https://eprints.maths.manchester.ac.uk/1523/1/SML002603.pdf}}</ref
https://peaks.informatik.uni-erlangen.de/cgi-bin/usignificance.cgi
{{springer|title=Correlation (in statistics)|id=p/c026560}}
http://nagysandor.eu/AsimovTeka/correlation_en/index.html
https://mathworld.wolfram.com/CorrelationCoefficient.html
http://scholarbank.nus.edu.sg/handle/10635/102741}}</ref
{{Main|Pearson product-moment correlation coefficient}}
{{dfni|[[Spearman's rank correlation coefficient]]}}
http://rgdoi.net/10.13140/RG.2.2.23673.49769}}</ref
{{Short description|Statistical relationship}}
<ref name="Kendall Rank Correlation Methods">
{{Main|Correlation does not imply causation}}
{{DEFAULTSORT:Correlation And Dependence}}
https://rpsychologist.com/correlation/
{{Wiktionary|correlation|dependence}}
{{diagonal split header|{{mvar|x}}
{{About|the statistical concept}}
{{Commons category|Correlation}}
{{main|Correlation coefficient}}
<ref name="Yule and Kendall"/>
<ref name="Yule and Kendall">
{{Statistics |correlation}}
{{Wikiversity|Correlation}}
<ref name = "Nikolicetal">
<ref name="thirteenways"/>
<ref name="thirteenways">
{{Reflist|colwidth=35em}}
{{cn|date=November 2023}}
<math display="inline">
{{math|''a'' + ''bX''}}
{{mvar|''c'' + ''dY''}}
<math display="block">
{{ISBN|0-471-08602-9}}
{{ISBN|9780050013007}}
{{ISBN|9780273403159}}
{{ISBN|9780750300605}}
{{Portal|Mathematics}}
{{cols|colwidth=26em}}
{{tmath|[0, +\infty]}}
{{Authority control}}
<math display=block>
<ref name=KunIlPark>
{{Cn|date=May 2024}}
<ref name = karch/>
<ref name = karch>
<ref name="q466">
<ref name=karch/>
{{tmath|[-1, 1]}}
{{rp|p. 151}}
{{sfrac|1|3}}
{{colend}}
{{mvar|X}}
{{mvar|Y}}
{{mvar|y}}
</math>
</span>
{{snd}}
</ref>
<math>
<ref>
```
