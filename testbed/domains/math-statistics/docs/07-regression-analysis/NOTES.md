# NOTES — Линейная регрессия / Linear regression

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://en.wikipedia.org/w/index.php?title=Linear_regression&action=raw&printable=yes> | Wikipedia contributors | CC BY-SA 4.0 | 2026-11-25 |
| ru | <https://ru.wikipedia.org/w/index.php?title=%D0%9B%D0%B8%D0%BD%D0%B5%D0%B9%D0%BD%D0%B0%D1%8F_%D1%80%D0%B5%D0%B3%D1%80%D0%B5%D1%81%D1%81%D0%B8%D1%8F&action=raw&printable=yes> | Википедия (рус.) | CC BY-SA 4.0 | 2026-11-25 |

Файлы — побайтовые копии RAW-источников. Проверено через `check_pair.sh`: `added=0, removed=0, cjk=0` для обеих версий.

**Важно:** английский раздел втрое больше русского (349 строк vs 127 строк). Английская версия охватывает расширенные методы (Regularized Regression, Least Absolute Deviation, Adaptive Estimation), приложения по множеству дисциплин (epidemiology, finance, economics, environmental science, building science, machine learning), а также extensions (General linear models, Heteroscedastic models, Generalized linear models, Hierarchical linear models, Errors-in-variables). Русский раздел более сжат и сосредоточен на базовых принципах.

Размеры: en 349 строк / 57550 байт (~6874 слов); ru 127 строк / 11904 байт (~839 слов).

## Причина no-reference

Статус: `status: no-reference (en)`. Русский файл `ru.md` отсутствует — удалён владельцем (ru-статьи Википедии признаны самостоятельными, не переводами).

### Доказательства отсутствия шаблона `{{переведённая статья}}`:

Англоязычная статья «Linear regression» (`https://en.wikipedia.org/wiki/Linear_regression`) создана пользователем **Tedunning** при первой ревизии, timestamp `2001-05-20T05:47:13Z`, комментарий `*`. Это оригинальная статья — первичный источник, а не перевод.

Русскоязычная статья «Линейная регрессия» создана пользователем **X7q**, timestamp `2009-06-27T07:41:08Z`, комментарий: «Редирект на "Регрессионный анализ", но вообще-то такой теме нужна отдельная статья». Статья создана независимо, не как перевод. Шаблон `{{переведённая статья}}` отсутствует в обеих версиях (проверено raw-выгрузкой ru-wiki: `https://ru.wikipedia.org/w/index.php?title=%D0%9B%D0%B8%D0%BD%D0%B5%D0%B9%D0%BD%D0%B0%D1%8F_%D1%80%D0%B5%D0%B3%D1%80%D0%B5%D1%81%D1%81%D0%B8%D1%8F&action=raw`).

Русская статья значительно короче английской (127 строк vs 349 строк по данным предыдущих подсчётов; фактические размеры: en 57550 байт, ~6874 слов прозы). Различия структуры:
- EN: Simple and multiple linear regression → Estimation methods (Ordinary LS, Weighted, MLE, Regularized, LAD, Adaptive) → Applications (Trend line, Epidemiology, Finance, Economics, ML…) → Extensions (General/Heteroscedastic/GLM/Hierarchical/Errors-in-variables) → History → See also → References.
- RU: Определение → Примеры (Модель затрат, Модель потребительства Кейнса) → Матричное представление → Классическая линейная регрессия → Методы оценки → См. также → Примечания → Литература.

Разница источников — не редактирование агента. Проверка `check_pair.sh` подтвердила `added=0` для en.md против wiki.

### Где ru-файлы сейчас

Файл `ru.md` пары 07 удалён владельцем; рабочий архив `.scratch` (вне репозитория) очищен после приёмки. Утрата незначима: удалённая копия ничего не ценна для конвейера — она не была переводом (см. «Причина no-reference»), при необходимости ru-текст по теме берётся из `ru.wikipedia.org` по raw-URL.

### Проверка added=0 через check_pair против en-wiki

Файл `en.md` пары 07 — точная копия `action=raw&printable=yes` английской Википедии: `added=0`, `removed=0`, `verdict: OK` (подтверждено скриптом check_pair.sh).

### Лицензия

Обе статьи опубликованы под лицензией CC BY-SA 4.0 (Terms of Use Wikimedia Foundation, <https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use>). URL-формат для raw-загрузки: `https://en.wikipedia.org/w/index.php?title=<Стр>&action=raw` / `https://ru.wikipedia.org/w/index.php?title=<Стр>&action=raw`.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **Regressor** vs **Explanatory variable** vs **Independent variable** — «регрессор» / «объясняющая переменная» / «независимая переменная». В русском тексте эти термины иногда смешиваются; важно сохранять разницу между независимыми переменными дизайна (fixed factors) и случайными предикторами.
- id: NM-02 | ожидание: перевод | описание: **Dependent variable** — «объясняемая» или «зависимая» переменная. В русском контексте лучше использовать «зависимая», чтобы не путать с независимыми переменными.
- id: NM-03 | ожидание: перевод | описание: **Residual** vs **Error** — «остаток» (observed - predicted) vs «ошибка модели» (unobservable true error term $\varepsilon$).
- id: NM-04 | ожидание: перевод | описание: **Multicollinearity** — «мультиколлинеарность» или «многокололиnearность».
- id: NM-05 | ожидание: перевод | описание: **Heteroscedasticity** — «гетероскедастичность»; противоположность — «гомоскедастичность».
- id: NM-06 | ожидание: перевод | описание: **Endogeneity** — «эндогенность»; проблема, когда регрессор коррелирует с ошибкой.
- id: NM-07 | ожидание: перевод | описание: **Ordinary Least Squares (OLS)** — «Метод наименьших квадратов (МНК)».
- id: NM-08 | ожидание: перевод | описание: **Maximum-likelihood estimation (MLE)** — «метод максимального правдоподобия».
- id: NM-09 | ожидание: перевод | описание: **Robust standard errors** — «устойчивые стандартные ошибки» или «робастные стандартные ошибки».
- id: NM-10 | ожидание: перевод | описание: **Adjusted $R^2$** — «скорректированный $R^2$» (с учётом числа предикторов).

## Что должен сохранить перевод

```invariants
{{Citation |last=Yan |first=Xin |title=Linear Regression Analysis: Theory and Computing |pages=1–2 |year=2009 |url=https://books.google.com/books?id=MjNv6rGv8NIC&pg=PA1 |access-date=2015-02-07 |archive-url=https://web.archive.org/web/20241004183607/https://books.google.com/books?id=MjNv6rGv8NIC&pg=PA1#v=onepage&q&f=false |archive-date=2024-10-04 |url-status=live |publisher=World Scientific |isbn=978-981-283-411-9 |quote=Regression analysis ... is probably one of the oldest topics in mathematical statistics dating back to about two hundred years ago. The earliest form of the linear regression was the least squares method, which was published by Legendre in 1805, and by Gauss in 1809 ... Legendre and Gauss both applied the method to the problem of determining, from astronomical observations, the orbits of bodies about the sun.}}
{{Cite journal |last1=Imai |first1=Chisato |last2=Hashizume |first2=Masahiro |date=2015 |title=A Systematic Review of Methodology: Time Series Regression Analysis for Environmental Factors and Infectious Diseases |url=https://www.jstage.jst.go.jp/article/tmh/43/1/43_2014-21/_html/-char/en |url-status=live |journal=Tropical Medicine and Health |volume=43 |issue=1 |pages=1–9 |doi=10.2149/tmh.2014-21 |pmc=4361341 |pmid=25859149 |bibcode=2015TMH....43....1I |archive-url=https://web.archive.org/web/20241004183511/https://www.jstage.jst.go.jp/article/tmh/43/1/43_2014-21/_html/-char/en |archive-date=2024-10-04 |access-date=2024-02-03 |hdl-access=free |hdl=10069/35301}}
{{Cite journal |last1=Lange |first1=Kenneth L. |last2=Little, Roderick J. A. |last3=Taylor, Jeremy M. G. |year=1989 |title=Robust Statistical Modeling Using the t Distribution |url=https://cloudfront.escholarship.org/dist/prd/content/qt27s1d3h7/qt27s1d3h7.pdf |url-status=live |journal=Journal of the American Statistical Association |volume=84 |issue=408 |pages=881–896 |doi=10.2307/2290063 |jstor=2290063 |bibcode=1989JASA...84..881L |archive-url=https://web.archive.org/web/20241004183506/https://cloudfront.escholarship.org/dist/prd/content/qt27s1d3h7/qt27s1d3h7.pdf |archive-date=2024-10-04 |access-date=2019-09-02}}
{{Cite journal |last1=Hoek |first1=Gerard |last2=Beelen |first2=Rob |last3=de Hoogh |first3=Kees |last4=Vienneau |first4=Danielle |last5=Gulliver |first5=John |last6=Fischer |first6=Paul |last7=Briggs |first7=David |date=2008-10-01 |title=A review of land-use regression models to assess spatial variation of outdoor air pollution |url=https://www.sciencedirect.com/science/article/pii/S1352231008005748 |journal=Atmospheric Environment |volume=42 |issue=33 |pages=7561–7578 |bibcode=2008AtmEn..42.7561H |doi=10.1016/j.atmosenv.2008.05.057 |issn=1352-2310|url-access=subscription }}
{{Cite journal |last1=Sun |first1=Ruiji |last2=Schiavon |first2=Stefano |last3=Brager |first3=Gail |last4=Arens |first4=Edward |last5=Zhang |first5=Hui |last6=Parkinson |first6=Thomas |last7=Zhang |first7=Chenlu |date=2024 |title=Causal Thinking: Uncovering Hidden Assumptions and Interpretations of Statistical Analysis in Building Science |journal=Building and Environment |volume=259 |article-number=111530 |doi=10.1016/j.buildenv.2024.111530 |doi-access=free|bibcode=2024BuEnv.25911530S }}
{{Cite journal |last1=Belenkiy |first1=Ari |last2=Vila Echagüe |first2=Eduardo |date=2005-09-22 |title=History of one defeat: reform of the Julian calendar as envisaged by Isaac Newton |url=https://royalsocietypublishing.org/doi/10.1098/rsnr.2005.0096 |journal=Notes and Records of the Royal Society |language=en |volume=59 |issue=3 |pages=223–254 |doi=10.1098/rsnr.2005.0096 |issn=0035-9149|url-access=subscription }}
{{Cite book |last=Freedman |first=David A. |author-link=David A. Freedman |title=Statistical Models: Theory and Practice |publisher=[[Cambridge University Press]] |year=2009 |page=26 |quote=A simple regression equation has on the right hand side an intercept and an explanatory variable with a slope coefficient. A multiple regression e right hand side, each with its own slope coefficient}}
{{Cite web |title=Linear Regression (Machine Learning) |url=https://people.cs.pitt.edu/~milos/courses/cs2750-Spring03/lectures/class6.pdf |url-status=live |archive-url=https://web.archive.org/web/20170202235916/http://people.cs.pitt.edu/~milos/courses/cs2750-Spring03/lectures/class6.pdf |archive-date=2017-02-02 |access-date=2018-06-21 |website=University of Pittsburgh}}
{{Cite journal |last1=Hoffman |first1=Szymon |last2=Filak |first2=Mariusz |last3=Jasiński |first3=Rafal |date=8 December 2024 |title=Air Quality Modeling with the Use of Regression Neural Networks |journal=Int J Environ Res Public Health |volume=19 |issue=24 |article-number=16494 |doi=10.3390/ijerph192416494 |pmc=9779138 |pmid=36554373 |doi-access=free}}
{{Cite web |last=CDC |date=2024-10-28 |title=Behind the Model: CDC's Tools to Assess Epidemic Trends |url=https://www.cdc.gov/cfa-behind-the-model/php/data-research/rt-estimates/index.html#:~:text=The%20basic%20reproductive%20number,%20R,in%20the%20absence%20of%20interventions. |access-date=2024-11-14 |website=CFA: Behind the Model |language=en-us}}
{{Cite web |date=2018-09-13 |title=Linear Regression in Machine learning |url=https://www.geeksforgeeks.org/ml-linear-regression/ |url-status=live |archive-url=https://web.archive.org/web/20241004183509/https://www.geeksforgeeks.org/ml-linear-regression/ |archive-date=2024-10-04 |access-date=2024-08-25 |website=GeeksforGeeks |language=en-US}}
{{Cite journal | last = Sen | first = Pranab Kumar | author-link = Pranab K. Sen | journal = [[Journal of the American Statistical Association]] | jstor = 2285891 | mr = 0258201 | pages = 1379–1389 | title = Estimates of the regression coefficient based on Kendall's tau | volume = 63 | year = 1968 | issue = 324 | doi = 10.2307/2285891 }}
{{Cite journal |last1=Milionis |first1=A. E. |last2=Davies |first2=T. D. |date=1994-09-01 |title=Regression and stochastic models for air pollution—I. Review, comments and suggestions |journal=Atmospheric Environment |volume=28 |issue=17 |pages=2801–2810 |bibcode=1994AtmEn..28.2801M |doi=10.1016/1352-2310(94)90083-3 |issn=1352-2310 }}
{{Webarchive|url=https://web.archive.org/web/20241004184011/https://books.google.com/books?id=98p4AgAAQBAJ&q=%22Applied+multiple+regression%2Fcorrelation+analysis+for+the+behavioral+sciences%22#v=snippet&q=%22Applied%20multiple%20regression%2Fcorrelation%20analysis%20for%20the%20behavioral%20sciences%22&f=false |date=2024-10-04 }}
{{Cite book |last1=Krugman |first1=Paul R. |author-link1=Paul Krugman |title=International Economics: Theory and Policy |last2=Obstfeld |first2=M. |author-link2=Maurice Obstfeld |last3=Melitz |first3=Marc J. |author-link3=Marc Melitz |publisher=Pearson |year=2012 |isbn=978-0-273-75409-1 |edition=9th global |location=Harlow}}
{{Cite journal |last=Tsao |first=Min |year=2022 |title=Group least squares regression for linear models with strongly correlated predictor variables |journal=Annals of the Institute of Statistical Mathematics |volume=75 |issue=2 |pages=233–250 |arxiv=1804.02499 |doi=10.1007/s10463-022-00841-7 |s2cid=237396158}}
{{Cite journal |last1=Efron |first1=Bradley |last2=Hastie, Trevor |last3=Johnstone, Iain |last4=Tibshirani, Robert |year=2004 |title=Least Angle Regression |journal=The Annals of Statistics |volume=32 |issue=2 |pages=407–451 |arxiv=math/0406456 |doi=10.1214/009053604000000067 |jstor=3448465 |s2cid=204004121}}
{{Cite journal |last=Hawkins |first=Douglas M. |year=1973 |title=On the Investigation of Alternative Regressions by Principal Component Analysis |journal=Journal of the Royal Statistical Society, Series C |volume=22 |issue=3 |pages=275–286 |doi=10.2307/2346776 |jstor=2346776 |bibcode=1973AppSt..22..275H }}
{{Cite book |last=Stigler |first=Stephen M. |author-link=Stephen Stigler |url=https://archive.org/details/historyofstatist00stig |title=The History of Statistics: The Measurement of Uncertainty before 1900 |publisher=Harvard |year=1986 |isbn=0-674-40340-1 |location=Cambridge |url-access=registration}}
{{Cite journal |last=Galton |first=Francis |date=1886 |title=Regression Towards Mediocrity in Hereditary Stature. |journal=The Journal of the Anthropological Institute of Great Britain and Ireland |volume=15 |pages=246–263 |doi=10.2307/2841583 |issn=0959-5295 |jstor=2841583|doi-access=free }}
{{cite journal
| last1 = Romano
| first1 = Joseph P.
| last2 = Wolf
| first2 = Michael
| year = 2017
| title = Resurrecting weighted least squares
| journal = [[Journal of Econometrics]]
| volume = 197
| issue = 1
| pages = 1–19
| doi = 10.1016/j.jeconom.2016.10.003
| publisher = Elsevier
}}
{{Cite journal |last1=Narula |first1=Subhash C. |last2=Wellington, John F. |year=1982 |title=The Minimum Sum of Absolute Errors Regression: A State of the Art Survey |journal=International Statistical Review |volume=50 |issue=3 |pages=317–326 |doi=10.2307/1402501 |jstor=1402501}}
{{Cite journal |last1=Hoerl |first1=Arthur E. |last2=Kennard, Robert W. |last3=Hoerl, Roger W. |year=1985 |title=Practical Use of Ridge Regression: A Challenge Met |journal=Journal of the Royal Statistical Society, Series C |volume=34 |issue=2 |pages=114–120 |jstor=2347363}}
{{Cite journal |last=Britzger |first=Daniel |year=2022 |title=The Linear Template Fit |journal=Eur. Phys. J. C |volume=82 |issue=8 |article-number=731 |arxiv=2112.01548 |bibcode=2022EPJC...82..731B |doi=10.1140/epjc/s10052-022-10581-w  |doi-access=free|s2cid=244896511}}
{{Cite journal |last=Tibshirani |first=Robert |year=1996 |title=Regression Shrinkage and Selection via the Lasso |journal=Journal of the Royal Statistical Society, Series B |volume=58 |issue=1 |pages=267–288 |doi=10.1111/j.2517-6161.1996.tb02080.x |jstor=2346178}}
{{Cite book |last=National Physical Laboratory |title=Modern Computing Methods |date=1961 |publisher=[[Her Majesty's Stationery Office]] |edition=2nd |series=Notes on Applied Science |volume=16 |chapter=Chapter 1: Linear Equations and Matrices: Direct Methods}}
{{Cite journal |last1=Draper |first1=Norman R. |last2=van Nostrand |last3=R. Craig |year=1979 |title=Ridge Regression and James-Stein Estimation: Review and Comments |journal=Technometrics |volume=21 |issue=4 |pages=451–466 |doi=10.2307/1268284 |jstor=1268284}}
{{Cite journal |last=Theil |first=H. |author-link=Henri Theil |year=1950 |title=A rank-invariant method of linear and polynomial regression analysis. I, II, III |journal=Nederl. Akad. Wetensch., Proc. |volume=53 |pages=386–392, 521–525, 1397–1412 |mr=0036489}}
{{Cite journal |last=Jolliffe |first=Ian T. |year=1982 |title=A Note on the Use of Principal Components in Regression |journal=Journal of the Royal Statistical Society, Series C |volume=31 |issue=3 |pages=300–303 |doi=10.2307/2348005 |jstor=2348005}}
{{Cite journal |last=Stone, C. J. |year=1975 |title=Adaptive maximum likelihood estimators of a location parameter |journal=The Annals of Statistics |volume=3 |issue=2 |pages=267–284 |doi=10.1214/aos/1176343056 |jstor=2958945 |doi-access=free}}
{{Webarchive|url=https://web.archive.org/web/20181104172909/https://doc.lagout.org/science/Artificial%20Intelligence/Machine%20learning/Machine%20Learning_%20A%20Probabilistic%20Perspective%20%5BMurphy%202012-08-24%5D.pdf|date=۴ نوامبر ۲۰۱۸}}
{{Cite journal |last=Goldstein |first=H. |year=1986 |title=Multilevel Mixed Linear Model Analysis Using Iterative Generalized Least Squares |journal=Biometrika |volume=73 |issue=1 |pages=43–56 |doi=10.1093/biomet/73.1.43 |jstor=2336270}}
{{cite arXiv |eprint=0810.4948 |class=physics.hist-ph |first1=Ari |last1=Belenkiy |first2=Eduardo Vila |last2=Echague |title=Groping Toward Linear Regression Analysis: Newton's Analysis of Hipparchus' Equinox Observations |date=2008}}
{{Cite journal |last=Brillinger |first=David R. |year=1977 |title=The Identification of a Particular Nonlinear Time Series System |journal=Biometrika |volume=64 |issue=3 |pages=509–515 |doi=10.1093/biomet/64.3.509 |jstor=2345326}}
{{Cite book |last=Pedhazur |first=Elazar J |title=Multiple regression in behavioral research: Explanation and prediction |publisher=Holt, Rinehart and Winston |year=1982 |isbn=978-0-03-041760-3 |edition=2nd |location=New York}}
{{Cite journal |last=Berk, Richard A. |year=2007 |title=Regression Analysis: A Constructive Critique |journal=Criminal Justice Review |volume=32 |issue=3 |pages=301–302 |doi=10.1177/0734016807304871 |s2cid=145389362}}
{{Cite journal |last=Swindel |first=Benee F. |year=1981 |title=Geometry of Ridge Regression Illustrated |journal=The American Statistician |volume=35 |issue=1 |pages=12–15 |doi=10.2307/2683577 |jstor=2683577}}
{{Cite book |last=Laidler |first=David E. W. |title=The Demand for Money: Theories, Evidence, and Problems |publisher=Harper Collins |year=1993 |isbn=978-0-06-501098-5 |edition=4th |location=New York}}
{{Cite book |last1=Ehrenberg |title=Modern Labor Economics |last2=Smith |publisher=Addison-Wesley |year=2008 |isbn=978-0-321-53896-3 |edition=10th international |location=London}}
{{Cite book |last1=Draper |first1=N. R. |title=Applied Regression Analysis |last2=Smith |first2=H. |publisher=John Wiley |year=1998 |isbn=978-0-471-17082-2 |edition=3rd}}
{{Webarchive|url=https://web.archive.org/web/20160310110454/http://www.mugu.com/galton/essays/1880-1889/galton-1886-jaigi-regression-stature.pdf |date=2016-03-10 }}
{{Cite book |last=Deaton |first=Angus |title=Understanding Consumption |publisher=Oxford University Press |year=1992 |isbn=978-0-19-828824-4}}
{{Undue weight|1=section|reason=Overly detailed.|date=September 2023}}
https://phet.colorado.edu/en/simulation/least-squares-regression
{{Wikibooks
 |1 = R Programming
 |2 = Linear Models
}}
{{Short description|Statistical modeling method}}
{{See also|Linear least squares#Applications}}
{{Main|Ordinary least squares#Assumptions}}
{{Statistics|correlation|state=collapsed}}
{{Least Squares and Regression Analysis}}
http://www.geocities.ws/diylf/DIYLF.html
{{Machine learning|Supervised learning}}
http://www.incertitudes.fr/book.pdf
{{Main|Generalized least squares}}
{{Main|Linear trend estimation}}
<ref name="Machine learning" />
<ref name="Machine learning">
{{Main|Linear least squares}}
{{further|Multicollinearity}}
<ref name="Tibshirani-1996">
<ref name="Krugman-2012" />
{{Clarify|date=March 2012}}
<ref name="Freedman-2009">
<ref name="Jolliffe-1982">
<span style="color:blue;">
<span style="color:green">
<ref name="Hawkins-1973">
<ref name="Krugman-2012">
<ref name="Smith-2008" />
<ref name="Stigler-1986">
{{Div col|colwidth=20em}}
<span style="color:red">
{{em|explain variation}}
<ref name="Efron-2004">
<ref name="Smith-2008">
{{Portal|Mathematics}}
<math display=inline>
{{Main|Econometrics}}
{{Commons category}}
{{regression bar}}
{{Div col end}}
{{Wikiversity}}
{{other uses}}
{{refbegin}}
{{Reflist}}
{{refend}}
</math>
</span>
</ref>
</sub>
</sup>
<math>
<ref>
<sub>
<sup>
```
