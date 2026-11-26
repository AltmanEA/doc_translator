{{Short description|Statistical modeling method}}
{{other uses}}
[[File:Linear least squares example2.svg|thumb|In linear regression, the observations (<span style="color:red">'''red'''</span>) are assumed to be the result of random deviations (<span style="color:green">'''green'''</span>) from an underlying relationship (<span style="color:blue;">'''blue'''</span>) between a dependent variable (''y'') and an independent variable (''x'').]]
{{regression bar}}
{{Machine learning|Supervised learning}}

In [[statistics]], '''linear regression''' is a [[statistical model|model]] that estimates the relationship between a [[Scalar (mathematics)|scalar]] response ([[dependent variable]]) and one or more explanatory variables (''[[regressor]]'' or [[independent variable]]) related via a [[linear combination]]. A linear model with exactly one explanatory variable is a ''[[simple linear regression]]''; a model with two or more explanatory variables is a ''[[multiple linear regression]]''.<ref name="Freedman-2009">{{Cite book |last=Freedman |first=David A. |author-link=David A. Freedman |title=Statistical Models: Theory and Practice |publisher=[[Cambridge University Press]] |year=2009 |page=26 |quote=A simple regression equation has on the right hand side an intercept and an explanatory variable with a slope coefficient. A multiple regression e right hand side, each with its own slope coefficient}}</ref>

In linear regression, the relationships are modeled using [[linear predictor function]]s whose unknown model [[parameters]] are [[estimation theory|estimated]] from the [[data]]. Most commonly, the [[conditional mean]] of the response given the values of the explanatory variables (or predictors) is assumed to be an [[affine function]] of those values; less commonly, the conditional [[median]] or some other [[quantile]] is used. Like all forms of [[regression analysis]], linear regression focuses on the [[conditional probability distribution]] of the response given the values of the predictors, rather than on the [[joint probability distribution]] of all of these variables, which is the domain of [[multivariate analysis]].

A generalization of linear regression is found in [[nonlinear regression]].
Linear regression is also a type of [[machine learning]] [[algorithm]], more specifically a [[supervised learning|supervised]] algorithm, that learns from the labelled datasets and maps the data points to the most optimized linear functions that can be used for prediction on new datasets.<ref>{{Cite web |date=2018-09-13 |title=Linear Regression in Machine learning |url=https://www.geeksforgeeks.org/ml-linear-regression/ |url-status=live |archive-url=https://web.archive.org/web/20241004183509/https://www.geeksforgeeks.org/ml-linear-regression/ |archive-date=2024-10-04 |access-date=2024-08-25 |website=GeeksforGeeks |language=en-US}}</ref>

Linear regression was the first type of regression analysis to be studied rigorously, and to be used extensively in practical applications.<ref>{{Citation |last=Yan |first=Xin |title=Linear Regression Analysis: Theory and Computing |pages=1–2 |year=2009 |url=https://books.google.com/books?id=MjNv6rGv8NIC&pg=PA1 |access-date=2015-02-07 |archive-url=https://web.archive.org/web/20241004183607/https://books.google.com/books?id=MjNv6rGv8NIC&pg=PA1#v=onepage&q&f=false |archive-date=2024-10-04 |url-status=live |publisher=World Scientific |isbn=978-981-283-411-9 |quote=Regression analysis ... is probably one of the oldest topics in mathematical statistics dating back to about two hundred years ago. The earliest form of the linear regression was the least squares method, which was published by Legendre in 1805, and by Gauss in 1809 ... Legendre and Gauss both applied the method to the problem of determining, from astronomical observations, the orbits of bodies about the sun.}}</ref> This is because models which depend linearly on their unknown parameters are easier to fit than models which are non-linearly related to their parameters and because the statistical properties of the resulting estimators are easier to determine.

Linear regression has many practical uses. Most applications fall into one of the following two broad categories:
* If the goal is [[prediction]] or [[forecasting]] using the data, linear regression can be used to fit a predictive model to an observed [[data set]] of values of the response and explanatory variables with the best fit or least error, i.e. [[variance reduction|variance]]. After developing such a model, if additional values of the explanatory variables are collected without an accompanying response value, the fitted model can be used to predict the response.
* If the goal is to {{em|explain variation}} in the response variable that can be attributed to variation in the explanatory variables, linear regression analysis can be applied to quantify the strength of the relationship between the response and the explanatory variables, and in particular to determine whether some explanatory variables may have no linear relationship with the response at all, or to identify which subsets of explanatory variables may contain redundant information about the response.

Linear regression models are often fitted using the [[least squares]] approach, but they may also be fitted in other ways, such as by minimizing the "[[Goodness of fit|lack of fit]]" in some other [[norm (mathematics)|norm]] (as with [[least absolute deviations]] regression), or by minimizing a penalized version of the least squares [[Loss function|cost function]] as in [[ridge regression]] (''L''<sup>2</sup>-norm penalty) and [[Lasso (statistics)|lasso]] (''L''<sup>1</sup>-norm penalty). Use of the [[Mean Squared Error]] (MSE) as the cost on a dataset that has many large outliers, can result in a model that fits the outliers more than the true data due to the higher importance assigned by MSE to large errors. So, cost functions that are robust to outliers should be used if the dataset has many large [[Huber loss|outliers]]. Conversely, the least squares approach can be used to fit models that are not linear models. Thus, although the terms "least squares" and "linear model" are closely linked, they are not synonymous.

==Simple and multiple linear regression==
The simplest case of a single [[scalar (mathematics)|scalar]] predictor variable ''x'' and a single scalar response variable ''y'' is known as ''[[simple linear regression]]''. The extension to multiple and/or [[Euclidean vector|vector]]-valued predictor variables (denoted with a capital ''X'') is known as ''[[multiple linear regression]]''.

===Assumptions===
{{Main|Ordinary least squares#Assumptions}}
{{Main|Generalized least squares}}
When estimating the parameters of linear regression models with standard estimation techniques such as [[ordinary least squares]], it is necessary to make a number of assumptions about the predictor variables, the response variable and their relationship, to get estimators that are [[unbiased]] in [[Sample size determination|finite sample]]. Numerous extensions have been developed that allow each of these assumptions to be relaxed (reduced to a weaker form), and in some cases eliminated entirely. Generally these extensions require more data or modelling assumptions to produce an equally precise model.<ref>{{cite journal 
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
}}</ref>

===Interpretation===
[[File:Anscombe's quartet 3.svg|thumb|upright=2|The data sets in the [[Anscombe's quartet]] are designed to have approximately the same linear regression line (as well as nearly identical means, standard deviations, and correlations) but are graphically very different. This illustrates the pitfalls of relying solely on a fitted model to understand the relationship between variables.]]
A fitted linear regression model can be used to identify the relationship between a single predictor variable ''x''<sub>''j''</sub> and the response variable ''y'' when all the other predictor variables in the model are "held fixed". Specifically, the interpretation of ''β''<sub>''j''</sub> is the [[expected value|expected]] change in ''y'' for a one-unit change in ''x''<sub>''j''</sub> when the other covariates are held fixed—that is, the expected value of the [[partial derivative]] of ''y'' with respect to ''x''<sub>''j''</sub>. This is sometimes called the ''unique effect'' of ''x''<sub>''j''</sub> on ''y''. In contrast, the ''marginal effect'' of ''x''<sub>''j''</sub> on ''y'' can be assessed using a [[Pearson correlation|correlation coefficient]] or [[simple linear regression]] model relating only ''x''<sub>''j''</sub> to ''y''; this effect is the [[total derivative]] of ''y'' with respect to ''x''<sub>''j''</sub>.

Care must be taken when interpreting regression results, as some of the regressors may not allow for marginal changes (such as [[Dummy variable (statistics)|dummy variables]], or the intercept term), while others cannot be held fixed (recall the example from the introduction: it would be impossible to "hold ''t<sub>i</sub>'' fixed" and at the same time change the value of ''t<sub>i</sub>''<sup>2</sup>).

It is possible that the unique effect be nearly zero even when the marginal effect is large. This may imply that some other covariate captures all the information in ''x''<sub>''j''</sub>, so that once that variable is in the model, there is no contribution of ''x''<sub>''j''</sub> to the variation in ''y''. Conversely, the unique effect of ''x''<sub>''j''</sub> can be large while its marginal effect is nearly zero. This would happen if the other covariates explained a great deal of the variation of ''y'', but they mainly explain variation in a way that is complementary to what is captured by ''x''<sub>''j''</sub>. In this case, including the other variables in the model reduces the part of the variability of ''y'' that is unrelated to ''x''<sub>''j''</sub>, thereby strengthening the apparent relationship with ''x''<sub>''j''</sub>.

The meaning of the expression "held fixed" may depend on how the values of the predictor variables arise. If the experimenter directly sets the values of the predictor variables according to a study design, the comparisons of interest may literally correspond to comparisons among units whose predictor variables have been "held fixed" by the experimenter. Alternatively, the expression "held fixed" can refer to a selection that takes place in the context of data analysis. In this case, we "hold a variable fixed" by restricting our attention to the subsets of the data that happen to have a common value for the given predictor variable. This is the only interpretation of "held fixed" that can be used in an [[observational study]].

The notion of a "unique effect" is appealing when studying a [[complex system]] where multiple interrelated components influence the response variable. In some cases, it can literally be interpreted as the causal effect of an intervention that is linked to the value of a predictor variable. However, it has been argued that in many cases multiple regression analysis fails to clarify the relationships between the predictor variables and the response variable when the predictors are correlated with each other and are not assigned following a study design.<ref>{{Cite journal |last=Berk, Richard A. |year=2007 |title=Regression Analysis: A Constructive Critique |journal=Criminal Justice Review |volume=32 |issue=3 |pages=301–302 |doi=10.1177/0734016807304871 |s2cid=145389362}}</ref>

==Estimation methods==
A large number of procedures have been developed for [[parameter]] estimation and inference in linear regression. These methods differ in computational simplicity of algorithms, presence of a [[closed-form solution]], [[robustness]] with respect to heavy-tailed distributions, and theoretical assumptions needed to validate desirable statistical properties such as [[consistent estimator|consistency]] and asymptotic [[efficiency (statistics)|efficiency]].

Some of the more common estimation techniques for linear regression are summarized below.

===Least-squares estimation and related techniques===
{{Main|Linear least squares}}
[[File:Galton's correlation diagram 1875.jpg|thumb|upright=2.2|[[Francis Galton]]'s 1886<ref>{{Cite journal |last=Galton |first=Francis |date=1886 |title=Regression Towards Mediocrity in Hereditary Stature. |journal=The Journal of the Anthropological Institute of Great Britain and Ireland |volume=15 |pages=246–263 |doi=10.2307/2841583 |issn=0959-5295 |jstor=2841583|doi-access=free }}</ref> illustration of the correlation between the heights of adults and their parents. The observation that adult children's heights tended to deviate less from the mean height than their parents suggested the concept of "[[regression toward the mean]]", giving regression its name. The "locus of horizontal tangential points" passing through the leftmost and rightmost points on the ellipse (which is a [[level curve]] of the [[bivariate normal distribution]] estimated from the data) is the [[Ordinary least squares|OLS]] estimate of the regression of parents' heights on children's heights, while the "locus of vertical tangential points" is the OLS estimate of the regression of children's heights on parent's heights. The major axis of the ellipse is the [[total least squares|TLS]] estimate.]]
Assuming that the independent variables are <math>\vec{x_i} = \left[x_1^i, x_2^i, \ldots, x_m^i\right]</math> and the model's parameters are <math>\vec{\beta} = \left[\beta_0, \beta_1, \ldots, \beta_m\right]</math>, then the model's prediction would be
: <math>y_i \approx \beta_0 + \sum_{j=1}^m \beta_j\times x_j^i</math>.
If <math>\vec{x_i}</math> is extended to <math>\vec{x_i} = \left[1, x_1^i, x_2^i, \ldots, x_m^i\right]</math> then <math>y_i</math> would become a [[dot product]] of the parameter and the independent vectors, i.e.
: <math>y_i \approx \sum_{j=0}^ m \beta_j \times x_j^i = \vec{\beta} \cdot \vec{x_i}</math>.

In the least-squares setting, the optimum parameter vector is defined as such that minimizes the sum of mean squared loss:
: <math>\vec{\hat{\beta}} = \underset{\vec{\beta}} \mbox{arg min}\,L\left(D, \vec{\beta}\right) = \underset{\vec{\beta}}\mbox{arg min} \sum_{i=1}^{n} \left(\vec{\beta} \cdot \vec{x_i} - y_i\right)^2</math>

Now putting the independent and dependent variables in matrices <math>X</math> and <math>Y</math> respectively, the loss function can be rewritten as:

: <math>
\begin{align}
  L\left(D, \vec{\beta}\right)
    &= \|X\vec{\beta} - Y\|^2 \\
    &= \left(X\vec{\beta} - Y\right)^\textsf{T} \left(X\vec{\beta} - Y\right) \\
    &= Y^\textsf{T}Y - Y^\textsf{T}X\vec{\beta} - \vec{\beta}^\textsf{T}X^\textsf{T} Y + \vec{\beta}^\textsf{T}X^\textsf{T} X\vec{\beta}
\end{align}
</math>

As the loss function is [[Convex function|convex]], the optimum solution lies at [[gradient]] zero. The gradient of the loss function is (using [[Matrix calculus#Layout conventions|Denominator layout convention]]):

: <math>
\begin{align}
  \frac{\partial L\left(D, \vec{\beta}\right)}{\partial\vec{\beta}}
    &= \frac{\partial \left(Y^\textsf{T}Y - Y^\textsf{T}X\vec{\beta} - \vec{\beta}^\textsf{T}X^\textsf{T}Y + \vec{\beta}^\textsf{T}X^\textsf{T}X\vec{\beta}\right)}{\partial \vec{\beta}} \\
    &= -2X^\textsf{T}Y + 2X^\textsf{T}X\vec{\beta}
\end{align}
</math>

Setting the gradient to zero produces the optimum parameter:

: <math>
\begin{align}
  -2X^\textsf{T}Y + 2X^\textsf{T}X\vec{\beta} &= 0 \\
  \Rightarrow X^\textsf{T}X\vec{\beta} &= X^\textsf{T}Y \\
  \Rightarrow \vec{\hat{\beta}} &= \left(X^\textsf{T}X\right)^{-1}X^\textsf{T}Y
\end{align}
</math>

'''Note:''' The <math>\hat{\beta}</math> obtained may indeed be the local minimum, one needs to differentiate once more to obtain the [[Hessian matrix]] and show that it is positive definite. This is provided by the [[Gauss–Markov theorem]].

'''Linear least squares''' methods include mainly:
* [[Ordinary least squares]]
* [[Weighted least squares]]
* [[Generalized least squares]]
* [[Linear least squares#Alternative formulations|Linear Template Fit]]<ref>{{Cite journal |last=Britzger |first=Daniel |year=2022 |title=The Linear Template Fit |journal=Eur. Phys. J. C |volume=82 |issue=8 |article-number=731 |arxiv=2112.01548 |bibcode=2022EPJC...82..731B |doi=10.1140/epjc/s10052-022-10581-w  |doi-access=free|s2cid=244896511}}</ref>

===Maximum-likelihood estimation and related techniques===
====Maximum likelihood estimation====
[[Maximum likelihood estimation]] can be performed when the distribution of the error terms is known to belong to a certain parametric family ''ƒ<sub>θ</sub>'' of [[probability distribution]]s.<ref>{{Cite journal |last1=Lange |first1=Kenneth L. |last2=Little, Roderick J. A. |last3=Taylor, Jeremy M. G. |year=1989 |title=Robust Statistical Modeling Using the t Distribution |url=https://cloudfront.escholarship.org/dist/prd/content/qt27s1d3h7/qt27s1d3h7.pdf |url-status=live |journal=Journal of the American Statistical Association |volume=84 |issue=408 |pages=881–896 |doi=10.2307/2290063 |jstor=2290063 |bibcode=1989JASA...84..881L |archive-url=https://web.archive.org/web/20241004183506/https://cloudfront.escholarship.org/dist/prd/content/qt27s1d3h7/qt27s1d3h7.pdf |archive-date=2024-10-04 |access-date=2019-09-02}}</ref> When ''f''<sub>θ</sub> is a normal distribution with zero [[expected value|mean]] and variance θ, the resulting estimate is identical to the OLS estimate. GLS estimates are maximum likelihood estimates when ε follows a multivariate normal distribution with a known [[covariance matrix]].
Let's denote each data point by <math>
(\vec{x_i}, y_i)
</math> and the regression parameters as <math>
\vec{\beta}
</math>, and the set of all data by <math>
D
</math> and the cost function by <math>
L(D, \vec{\beta}) = \sum_i(y_i - \vec{\beta} \, \cdot \, \vec{x_i})^2

</math>.

As shown below the same optimal parameter that minimizes <math>
L(D, \vec{\beta})
</math> achieves maximum likelihood too.<ref name="Machine learning" /> Here the assumption is that the dependent variable <math>
y
</math> is a random variable that follows a [[Gaussian distribution]], where the standard deviation is fixed and the mean is a linear combination of <math>
\vec{x}
</math>:<math>
\begin{align}
H(D, \vec{\beta}) &= \prod_{i=1}^{n}Pr(y_i|\vec{x_i}\,\,;\vec{\beta}, \sigma) \\ &= \prod_{i=1}^{n}\frac{1}{\sqrt{2\pi}\sigma}\exp\left(-\frac{\left(y_i - \vec{\beta} \, \cdot \, \vec{x_i} \right)^2}{2\sigma^2}\right)
\end{align}
</math>

Now, we need to look for a parameter that maximizes this likelihood function. Since the logarithmic function is strictly increasing, instead of maximizing this function, we can also maximize its logarithm and find the optimal parameter that way.<ref name="Machine learning" />

<math>
\begin{align}
I(D, \vec{\beta}) &= \log\prod_{i=1}^{n}Pr(y_i|\vec{x_i}\,\,;\vec{\beta}, \sigma) \\ &= \log\prod_{i=1}^{n}\frac{1}{\sqrt{2\pi}\sigma}\exp\left(-\frac{\left(y_i - \vec{\beta} \, \cdot \, \vec{x_i} \right)^2}{2\sigma^2}\right) \\ &= n\log\frac{1}{\sqrt{2\pi}\sigma} - \frac{1}{2\sigma^2}\sum_{i=1}^n \left(y_i - \vec{\beta} \, \cdot \, \vec{x_i} \right)^2
\end{align}
</math>

The optimal parameter is thus equal to:<ref name="Machine learning" />

<math>
\begin{align}
\underset{\vec{\beta}}\mbox{arg max}\, I(D, \vec{\beta}) &= \underset{\vec{\beta}}\mbox{arg max} \left(n\log\frac{1}{\sqrt{2\pi}\sigma} - \frac{1}{2\sigma^2}\sum_{i=1}^n \left(y_i - \vec{\beta} \, \cdot \, \vec{x_i} \right)^2\right) \\ &= \underset{\vec{\beta}}\mbox{arg min} \sum_{i=1}^n \left(y_i - \vec{\beta} \, \cdot \, \vec{x_i} \right)^2 \\ &= \underset{\vec{\beta}}\mbox{arg min} \,L(D, \vec{\beta}) \\ &= \vec{\hat{\beta}}
\end{align}
</math>

In this way, the parameter that maximizes '''<math>
H(D, \vec{\beta})
</math>''' is the same as the one that minimizes '''<math>
L(D, \vec{\beta})
</math>'''. This means that in linear regression, the result of the least squares method is the same as the result of the maximum likelihood estimation method.<ref name="Machine learning">[https://doc.lagout.org/science/Artificial%20Intelligence/Machine%20learning/Machine%20Learning_%20A%20Probabilistic%20Perspective%20%5BMurphy%202012-08-24%5D.pdf Machine learning: a probabilistic perspective] {{Webarchive|url=https://web.archive.org/web/20181104172909/https://doc.lagout.org/science/Artificial%20Intelligence/Machine%20learning/Machine%20Learning_%20A%20Probabilistic%20Perspective%20%5BMurphy%202012-08-24%5D.pdf|date=۴ نوامبر ۲۰۱۸}}, Kevin P Murphy, 2012, p. 217, Cambridge, MA</ref>

====Regularized Regression====
[[Ridge regression]]<ref>{{Cite journal |last=Swindel |first=Benee F. |year=1981 |title=Geometry of Ridge Regression Illustrated |journal=The American Statistician |volume=35 |issue=1 |pages=12–15 |doi=10.2307/2683577 |jstor=2683577}}</ref><ref>{{Cite journal |last1=Draper |first1=Norman R. |last2=van Nostrand |last3=R. Craig |year=1979 |title=Ridge Regression and James-Stein Estimation: Review and Comments |journal=Technometrics |volume=21 |issue=4 |pages=451–466 |doi=10.2307/1268284 |jstor=1268284}}</ref><ref>{{Cite journal |last1=Hoerl |first1=Arthur E. |last2=Kennard, Robert W. |last3=Hoerl, Roger W. |year=1985 |title=Practical Use of Ridge Regression: A Challenge Met |journal=Journal of the Royal Statistical Society, Series C |volume=34 |issue=2 |pages=114–120 |jstor=2347363}}</ref> and other forms of penalized estimation, such as [[Lasso regression]],<ref name="Tibshirani-1996">{{Cite journal |last=Tibshirani |first=Robert |year=1996 |title=Regression Shrinkage and Selection via the Lasso |journal=Journal of the Royal Statistical Society, Series B |volume=58 |issue=1 |pages=267–288 |doi=10.1111/j.2517-6161.1996.tb02080.x |jstor=2346178}}</ref> deliberately introduce [[bias of an estimator|bias]] into the estimation of ''β'' in order to reduce the [[variance|variability]] of the estimate. The resulting estimates generally have lower [[mean squared error]] than the OLS estimates, particularly when [[multicollinearity]] is present or when [[overfitting]] is a problem. They are generally used when the goal is to predict the value of the response variable ''y'' for values of the predictors ''x'' that have not yet been observed. These methods are not as commonly used when the goal is inference, since it is difficult to account for the bias.

====Least Absolute Deviation====
[[Least absolute deviation]] (LAD) regression is a [[robust regression|robust estimation]] technique in that it is less sensitive to the presence of outliers than OLS (but is less [[efficiency (statistics)|efficient]] than OLS when no outliers are present). It is equivalent to maximum likelihood estimation under a [[Laplace distribution]] model for ''ε''.<ref>{{Cite journal |last1=Narula |first1=Subhash C. |last2=Wellington, John F. |year=1982 |title=The Minimum Sum of Absolute Errors Regression: A State of the Art Survey |journal=International Statistical Review |volume=50 |issue=3 |pages=317–326 |doi=10.2307/1402501 |jstor=1402501}}</ref>

====Adaptive Estimation====
If we assume that error terms are [[Independence (probability theory)|independent]] of the regressors, <math>\varepsilon_i \perp \mathbf{x}_i</math>, then the optimal estimator is the 2-step MLE, where the first step is used to non-parametrically estimate the distribution of the error term.<ref>{{Cite journal |last=Stone, C. J. |year=1975 |title=Adaptive maximum likelihood estimators of a location parameter |journal=The Annals of Statistics |volume=3 |issue=2 |pages=267–284 |doi=10.1214/aos/1176343056 |jstor=2958945 |doi-access=free}}</ref>

===Other estimation techniques===
[[File:Thiel-Sen estimator.svg|thumb|Comparison of the [[Theil–Sen estimator]] (black) and [[simple linear regression]] (blue) for a set of points with outliers]]
* '''[[Bayesian linear regression]]''' applies the framework of [[Bayesian statistics]] to linear regression. (See also [[Bayesian multivariate linear regression]].) In particular, the regression coefficients β are assumed to be [[random variable]]s with a specified [[prior distribution]]. The prior distribution can bias the solutions for the regression coefficients, in a way similar to (but more general than) [[ridge regression]] or [[lasso regression]]. In addition, the Bayesian estimation process produces not a single point estimate for the "best" values of the regression coefficients but an entire [[posterior distribution]], completely describing the uncertainty surrounding the quantity. This can be used to estimate the "best" coefficients using the mean, mode, median, any quantile (see [[quantile regression]]), or any other function of the posterior distribution.
* '''[[Quantile regression]]''' focuses on the conditional quantiles of ''y'' given ''X'' rather than the conditional mean of ''y'' given ''X''. Linear quantile regression models a particular conditional quantile, for example the conditional median, as a linear function β<sup>T</sup>''x'' of the predictors.
* '''[[Mixed model]]s''' are widely used to analyze linear regression relationships involving dependent data when the dependencies have a known structure. Common applications of mixed models include analysis of data involving repeated measurements, such as longitudinal data, or data obtained from cluster sampling. They are generally fit as [[parametric statistics|parametric]] models, using maximum likelihood or Bayesian estimation. In the case where the errors are modeled as [[normal distribution|normal]] random variables, there is a close connection between mixed models and generalized least squares.<ref>{{Cite journal |last=Goldstein |first=H. |year=1986 |title=Multilevel Mixed Linear Model Analysis Using Iterative Generalized Least Squares |journal=Biometrika |volume=73 |issue=1 |pages=43–56 |doi=10.1093/biomet/73.1.43 |jstor=2336270}}</ref> [[Fixed effects estimation]] is an alternative approach to analyzing this type of data.
* '''[[Principal component regression]]''' (PCR)<ref name="Hawkins-1973">{{Cite journal |last=Hawkins |first=Douglas M. |year=1973 |title=On the Investigation of Alternative Regressions by Principal Component Analysis |journal=Journal of the Royal Statistical Society, Series C |volume=22 |issue=3 |pages=275–286 |doi=10.2307/2346776 |jstor=2346776 |bibcode=1973AppSt..22..275H }}</ref><ref name="Jolliffe-1982">{{Cite journal |last=Jolliffe |first=Ian T. |year=1982 |title=A Note on the Use of Principal Components in Regression |journal=Journal of the Royal Statistical Society, Series C |volume=31 |issue=3 |pages=300–303 |doi=10.2307/2348005 |jstor=2348005}}</ref> is used when the number of predictor variables is large, or when strong correlations exist among the predictor variables. This two-stage procedure first reduces the predictor variables using [[principal component analysis]], and then uses the reduced variables in an OLS regression fit. While it often works well in practice, there is no general theoretical reason that the most informative linear function of the predictor variables should lie among the dominant principal components of the multivariate distribution of the predictor variables. The [[partial least squares regression]] is the extension of the PCR method which does not suffer from the mentioned deficiency.
* '''[[Least-angle regression]]'''<ref name="Efron-2004">{{Cite journal |last1=Efron |first1=Bradley |last2=Hastie, Trevor |last3=Johnstone, Iain |last4=Tibshirani, Robert |year=2004 |title=Least Angle Regression |journal=The Annals of Statistics |volume=32 |issue=2 |pages=407–451 |arxiv=math/0406456 |doi=10.1214/009053604000000067 |jstor=3448465 |s2cid=204004121}}</ref> is an estimation procedure for linear regression models that was developed to handle high-dimensional covariate vectors, potentially with more covariates than observations.
* The '''[[Theil–Sen estimator]]''' is a simple [[robust regression|robust estimation]] technique that chooses the slope of the fit line to be the median of the slopes of the lines through pairs of sample points. It has similar statistical efficiency properties to simple linear regression but is much less sensitive to [[outlier]]s.<ref>{{Cite journal |last=Theil |first=H. |author-link=Henri Theil |year=1950 |title=A rank-invariant method of linear and polynomial regression analysis. I, II, III |journal=Nederl. Akad. Wetensch., Proc. |volume=53 |pages=386–392, 521–525, 1397–1412 |mr=0036489}}; {{Cite journal | last = Sen | first = Pranab Kumar | author-link = Pranab K. Sen | journal = [[Journal of the American Statistical Association]] | jstor = 2285891 | mr = 0258201 | pages = 1379–1389 | title = Estimates of the regression coefficient based on Kendall's tau | volume = 63 | year = 1968 | issue = 324 | doi = 10.2307/2285891 }}.</ref>
* Other robust estimation techniques, including the '''α-trimmed mean''' approach, and '''L-, M-, S-, and R-estimators''' have been introduced.

==Applications==
{{See also|Linear least squares#Applications}}

Linear regression is widely used in biological, behavioral and social sciences to describe possible relationships between variables. It ranks as one of the most important tools used in these disciplines.

===Trend line===
{{Main|Linear trend estimation}}
A '''trend line''' represents a trend, the long-term movement in [[time series]] data after other components have been accounted for. It tells whether a particular data set (say GDP, oil prices or stock prices) have increased or decreased over the period of time. A trend line could simply be drawn by eye through a set of data points, but more properly their position and slope is calculated using statistical techniques like linear regression. Trend lines typically are straight lines, although some variations use higher degree polynomials depending on the degree of curvature desired in the line.

Trend lines are sometimes used in business analytics to show changes in data over time. This has the advantage of being simple. Trend lines are often used to argue that a particular action or event (such as training, or an advertising campaign) caused observed changes at a point in time. This is a simple technique, and does not require a control group, experimental design, or a sophisticated analysis technique. However, it suffers from a lack of scientific validity in cases where other potential changes can affect the data.

===Epidemiology===
Early evidence relating [[tobacco smoking]] to mortality and [[morbidity]] came from [[observational studies]] employing regression analysis. In order to reduce [[spurious correlation]]s when analyzing observational data, researchers usually include several variables in their regression models in addition to the variable of primary interest. For example, in a regression model in which cigarette smoking is the independent variable of primary interest and the dependent variable is lifespan measured in years, researchers might include education and income as additional independent variables, to ensure that any observed effect of smoking on lifespan is not due to those other [[Socioeconomic status|socio-economic factors]]. However, it is never possible to include all possible [[confounding]] variables in an empirical analysis. For example, a hypothetical gene might increase mortality and also cause people to smoke more. For this reason, [[randomized controlled trial]]s are often able to generate more compelling evidence of causal relationships than can be obtained using regression analyses of observational data. When controlled experiments are not feasible, variants of regression analysis such as [[instrumental variables]] regression may be used to attempt to estimate causal relationships from observational data.

===Finance===
The [[capital asset pricing model]] uses linear regression as well as the concept of [[Beta (finance)|beta]] for analyzing and quantifying the systematic risk of an investment. This comes directly from the beta coefficient of the linear regression model that relates the return on the investment to the return on all risky assets.

===Economics===
{{Main|Econometrics}}
Linear regression is the predominant empirical tool in [[economics]]. For example, it is used to predict [[consumption (economics)|consumption spending]],<ref>{{Cite book |last=Deaton |first=Angus |title=Understanding Consumption |publisher=Oxford University Press |year=1992 |isbn=978-0-19-828824-4}}</ref> [[fixed investment]] spending, [[inventory investment]], purchases of a country's [[exports]],<ref name="Krugman-2012" /> spending on [[imports]],<ref name="Krugman-2012">{{Cite book |last1=Krugman |first1=Paul R. |author-link1=Paul Krugman |title=International Economics: Theory and Policy |last2=Obstfeld |first2=M. |author-link2=Maurice Obstfeld |last3=Melitz |first3=Marc J. |author-link3=Marc Melitz |publisher=Pearson |year=2012 |isbn=978-0-273-75409-1 |edition=9th global |location=Harlow}}</ref> the [[money demand|demand to hold liquid assets]],<ref>{{Cite book |last=Laidler |first=David E. W. |title=The Demand for Money: Theories, Evidence, and Problems |publisher=Harper Collins |year=1993 |isbn=978-0-06-501098-5 |edition=4th |location=New York}}</ref> [[Labour economics|labor demand]],<ref name="Smith-2008" /> and [[labor supply]].<ref name="Smith-2008">{{Cite book |last1=Ehrenberg |title=Modern Labor Economics |last2=Smith |publisher=Addison-Wesley |year=2008 |isbn=978-0-321-53896-3 |edition=10th international |location=London}}</ref>

===Environmental science===
Linear regression finds application in a wide range of environmental science applications such as [[land use]],<ref>{{Cite journal |last1=Hoek |first1=Gerard |last2=Beelen |first2=Rob |last3=de Hoogh |first3=Kees |last4=Vienneau |first4=Danielle |last5=Gulliver |first5=John |last6=Fischer |first6=Paul |last7=Briggs |first7=David |date=2008-10-01 |title=A review of land-use regression models to assess spatial variation of outdoor air pollution |url=https://www.sciencedirect.com/science/article/pii/S1352231008005748 |journal=Atmospheric Environment |volume=42 |issue=33 |pages=7561–7578 |bibcode=2008AtmEn..42.7561H |doi=10.1016/j.atmosenv.2008.05.057 |issn=1352-2310|url-access=subscription }}</ref> [[infectious diseases]],<ref>{{Cite journal |last1=Imai |first1=Chisato |last2=Hashizume |first2=Masahiro |date=2015 |title=A Systematic Review of Methodology: Time Series Regression Analysis for Environmental Factors and Infectious Diseases |url=https://www.jstage.jst.go.jp/article/tmh/43/1/43_2014-21/_html/-char/en |url-status=live |journal=Tropical Medicine and Health |volume=43 |issue=1 |pages=1–9 |doi=10.2149/tmh.2014-21 |pmc=4361341 |pmid=25859149 |bibcode=2015TMH....43....1I |archive-url=https://web.archive.org/web/20241004183511/https://www.jstage.jst.go.jp/article/tmh/43/1/43_2014-21/_html/-char/en |archive-date=2024-10-04 |access-date=2024-02-03 |hdl-access=free |hdl=10069/35301}}</ref> and [[air pollution]].<ref>{{Cite journal |last1=Milionis |first1=A. E. |last2=Davies |first2=T. D. |date=1994-09-01 |title=Regression and stochastic models for air pollution—I. Review, comments and suggestions |journal=Atmospheric Environment |volume=28 |issue=17 |pages=2801–2810 |bibcode=1994AtmEn..28.2801M |doi=10.1016/1352-2310(94)90083-3 |issn=1352-2310 }}</ref> For example, linear regression can be used to predict the changing effects of car pollution.<ref>{{Cite journal |last1=Hoffman |first1=Szymon |last2=Filak |first2=Mariusz |last3=Jasiński |first3=Rafal |date=8 December 2024 |title=Air Quality Modeling with the Use of Regression Neural Networks |journal=Int J Environ Res Public Health |volume=19 |issue=24 |article-number=16494 |doi=10.3390/ijerph192416494 |pmc=9779138 |pmid=36554373 |doi-access=free}}</ref> One notable example of this application in infectious diseases is the [[flattening the curve]] strategy emphasized early in the COVID-19 pandemic, where public health officials dealt with sparse data on infected individuals and sophisticated models of disease transmission to characterize the spread of COVID-19.<ref>{{Cite web |last=CDC |date=2024-10-28 |title=Behind the Model: CDC's Tools to Assess Epidemic Trends |url=https://www.cdc.gov/cfa-behind-the-model/php/data-research/rt-estimates/index.html#:~:text=The%20basic%20reproductive%20number,%20R,in%20the%20absence%20of%20interventions. |access-date=2024-11-14 |website=CFA: Behind the Model |language=en-us}}</ref>

===Building science===
Linear regression is commonly used in [[building science]] field studies to derive characteristics of building occupants. In a [[thermal comfort]] field study, building scientists usually ask occupants' thermal sensation votes, which range from -3 (feeling cold) to 0 (neutral) to +3 (feeling hot), and measure occupants' surrounding temperature data. A neutral or comfort temperature can be calculated based on a linear regression between the thermal sensation vote and indoor temperature, and setting the thermal sensation vote as zero. However, there has been a debate on the regression direction: regressing thermal sensation votes (y-axis) against indoor temperature (x-axis) or the opposite: regressing indoor temperature (y-axis) against thermal sensation votes (x-axis).<ref>{{Cite journal |last1=Sun |first1=Ruiji |last2=Schiavon |first2=Stefano |last3=Brager |first3=Gail |last4=Arens |first4=Edward |last5=Zhang |first5=Hui |last6=Parkinson |first6=Thomas |last7=Zhang |first7=Chenlu |date=2024 |title=Causal Thinking: Uncovering Hidden Assumptions and Interpretations of Statistical Analysis in Building Science |journal=Building and Environment |volume=259 |article-number=111530 |doi=10.1016/j.buildenv.2024.111530 |doi-access=free|bibcode=2024BuEnv.25911530S }}</ref>

===Machine learning===
Linear regression plays an important role in the subfield of [[artificial intelligence]] known as [[machine learning]]. The linear regression algorithm is one of the fundamental [[supervised learning|supervised machine-learning]] algorithms due to its relative simplicity and well-known properties.<ref>{{Cite web |title=Linear Regression (Machine Learning) |url=https://people.cs.pitt.edu/~milos/courses/cs2750-Spring03/lectures/class6.pdf |url-status=live |archive-url=https://web.archive.org/web/20170202235916/http://people.cs.pitt.edu/~milos/courses/cs2750-Spring03/lectures/class6.pdf |archive-date=2017-02-02 |access-date=2018-06-21 |website=University of Pittsburgh}}</ref>

==Extensions==
Numerous extensions of linear regression have been developed, which allow some or all of the assumptions underlying the basic model to be relaxed.

===General linear models===
The [[general linear model]] considers the situation when the response variable is not a scalar (for each observation) but a vector, '''y'''<sub>''i''</sub>. Conditional linearity of <math>E(\mathbf{y}\mid\mathbf{x}_i)=\mathbf{x}_i^\mathsf{T}B</math> is still assumed, with a matrix ''B'' replacing the vector '''''β''''' of the classical linear regression model. Multivariate analogues of [[ordinary least squares]] (OLS) and [[generalized least squares]] (GLS) have been developed. "General linear models" are also called "multivariate linear models". These are not the same as multivariable linear models (also called "multiple linear models").

===Heteroscedastic models===
Various models have been created that allow for [[heteroscedasticity]], i.e. the errors for different response variables may have different [[variance]]s. For example, [[weighted least squares]] is a method for estimating linear regression models when the response variables may have different error variances, possibly with correlated errors. (See also [[Linear least squares (mathematics)#Weighted linear least squares|Weighted linear least squares]], and [[Generalized least squares]].) [[Heteroscedasticity-consistent standard errors]] is an improved method for use with uncorrelated but potentially heteroscedastic errors.

===Generalized linear models===
The [[Generalized linear model]] (GLM) is a framework for modeling response variables that are bounded or discrete. This is used, for example:
* when modeling positive quantities (e.g. prices or populations) that vary over a large scale—which are better described using a [[skewed distribution]] such as the [[log-normal distribution]] or [[Poisson distribution]] (although GLMs are not used for log-normal data, instead the response variable is simply transformed using the logarithm function);
* when modeling [[categorical data]], such as the choice of a given candidate in an election (which is better described using a [[Bernoulli distribution]]/[[binomial distribution]] for binary choices, or a [[categorical distribution]]/[[multinomial distribution]] for multi-way choices), where there are a fixed number of choices that cannot be meaningfully ordered;
* when modeling [[ordinal data]], e.g. ratings on a scale from 0 to 5, where the different outcomes can be ordered but where the quantity itself may not have any absolute meaning (e.g. a rating of 4 may not be "twice as good" in any objective sense as a rating of 2, but simply indicates that it is better than 2 or 3 but not as good as 5).
Generalized linear models allow for an arbitrary ''link function'', ''g'', that relates the [[mean]] of the response variable(s) to the predictors: <math>E(Y) = g^{-1}(XB)</math>. The link function is often related to the distribution of the response, and in particular it typically has the effect of transforming between the <math>(-\infty,\infty)</math> range of the linear predictor and the range of the response variable.

Some common examples of GLMs are:
* [[Poisson regression]] for count data.
* [[Logistic regression]] and [[probit regression]] for binary data.
* [[Multinomial logistic regression]] and [[multinomial probit]] regression for categorical data.
* [[Ordered logit]] and [[ordered probit]] regression for ordinal data.

Single index models{{Clarify|date=March 2012}} allow some degree of nonlinearity in the relationship between ''x'' and ''y'', while preserving the central role of the linear predictor ''β''′''x'' as in the classical linear regression model. Under certain conditions, simply applying OLS to data from a single-index model will consistently estimate ''β'' up to a proportionality constant.<ref>{{Cite journal |last=Brillinger |first=David R. |year=1977 |title=The Identification of a Particular Nonlinear Time Series System |journal=Biometrika |volume=64 |issue=3 |pages=509–515 |doi=10.1093/biomet/64.3.509 |jstor=2345326}}</ref>

===Hierarchical linear models===
[[Hierarchical linear models]] (or ''multilevel regression'') organizes the data into a hierarchy of regressions, for example where ''A'' is regressed on ''B'', and ''B'' is regressed on ''C''. It is often used where the variables of interest have a natural hierarchical structure such as in educational statistics, where students are nested in classrooms, classrooms are nested in schools, and schools are nested in some administrative grouping, such as a school district. The response variable might be a measure of student achievement such as a test score, and different covariates would be collected at the classroom, school, and school district levels.

===Errors-in-variables===
[[Errors-in-variables model]]s (or "measurement error models") extend the traditional linear regression model to allow the predictor variables ''X'' to be observed with error. This error causes standard estimators of ''β'' to become biased. Generally, the form of bias is an attenuation, meaning that the effects are biased toward zero.

=== Group effects ===
{{further|Multicollinearity}}
{{Undue weight|1=section|reason=Overly detailed.|date=September 2023}}

In a multiple linear regression model
:<math>
y= \beta_{0} + \beta_{1} x_{1} + \cdots + \beta_{p} x_{p} + \varepsilon,
</math>
parameter <math>\beta_j</math> of predictor variable <math>x_j</math> represents the individual effect of <math>x_j</math>. It has an interpretation as the expected change in the response variable <math>y</math> when <math>x_j</math> increases by one unit with other predictor variables held constant. When <math>x_j</math> is strongly correlated with other predictor variables, it is improbable that <math>x_j</math> can increase by one unit with other variables held constant. In this case, the interpretation of <math>\beta_j</math> becomes problematic as it is based on an improbable condition, and the effect of <math>x_j</math> cannot be evaluated in isolation.

For a group of predictor variables, say, <math>\{x_1, x_2, \dots, x_q\}</math>, a group effect <math>\xi(\mathbf{w})</math> is defined as a linear combination of their parameters
:<math>
\xi(\mathbf{w}) = w_1\beta_1+w_2\beta_2+\dots+w_q\beta_q,
</math>
where <math>\mathbf{w}=(w_1,w_2,\dots,w_q)^\intercal</math> is a weight vector satisfying <math display=inline>\sum_{j=1}^q |w_j|=1</math>. Because of the constraint on <math> {w_j}</math>, <math>\xi(\mathbf{w})</math> is also referred to as a normalized group effect. A group effect <math>\xi(\mathbf{w})</math> has an interpretation as the expected change in <math>y</math> when variables in the group <math>x_1, x_2,\dots,x_q</math> change by the amount <math>w_1, w_2, \dots, w_q</math>, respectively, at the same time with other variables (not in the group) held constant. It generalizes the individual effect of a variable to a group of variables in that (<math>i</math>) if <math>q=1</math>, then the group effect reduces to an individual effect, and (<math>ii</math>) if <math> w_i=1</math> and <math>w_j=0</math> for <math>j\neq i</math>, then the group effect also reduces to an individual effect.
A group effect <math>\xi(\mathbf{w})</math> is said to be meaningful if the underlying simultaneous changes of the <math>q</math> variables <math>(x_1,x_2,\dots, x_q)^\intercal</math> is probable.

Group effects provide a means to study the collective impact of strongly correlated predictor variables in linear regression models. Individual effects of such variables are not well-defined as their parameters do not have good interpretations. Furthermore, when the sample size is not large, none of their parameters can be accurately estimated by the [[least squares regression]] due to the [[multicollinearity]] problem. Nevertheless, there are meaningful group effects that have good interpretations and can be accurately estimated by the least squares regression. A simple way to identify these meaningful group effects is to use an all positive correlations (APC) arrangement of the strongly correlated variables under which pairwise correlations among these variables are all positive, and standardize all <math>p</math> predictor variables in the model so that they all have mean zero and length one. To illustrate this, suppose that <math>\{x_1, x_2, \dots, x_q\}</math> is a group of strongly correlated variables in an APC arrangement and that they are not strongly correlated with predictor variables outside the group. Let <math>y'</math> be the centred <math>y</math> and <math>x_j'</math> be the standardized <math>x_j</math>. Then, the standardized linear regression model is
:<math>
y'= \beta_{1}' x_{1}' + \cdots + \beta_{p}' x_{p}' + \varepsilon .
</math>
Parameters <math>\beta_j</math> in the original model, including <math>\beta_0</math>, are simple functions of <math>\beta_j'</math> in the standardized model. The standardization of variables does not change their correlations, so <math>\{x_1', x_2', \dots, x_q'\}</math> is a group of strongly correlated variables in an APC arrangement and they are not strongly correlated with other predictor variables in the standardized model. A group effect of <math>\{x_1', x_2', \dots, x_q'\}</math> is
:<math>
\xi'(\mathbf{w})=w_1\beta_1'+w_2\beta_2'+\dots+w_q\beta_q',
</math>
and its minimum-variance unbiased linear estimator is
:<math>
\hat{\xi}'(\mathbf{w})=w_1\hat{\beta}_1'+w_2\hat{\beta}_2'+\dots+w_q\hat{\beta}_q',
</math>
where <math>\hat{\beta}_j'</math> is the least squares estimator of <math>\beta_j'</math>. In particular, the average group effect of the <math>q</math> standardized variables is
:<math>
\xi_A=\frac{1}{q}(\beta_1'+\beta_2'+\dots+\beta_q'),
</math>
which has an interpretation as the expected change in <math>y'</math> when all <math>x_j'</math> in the strongly correlated group increase by <math>(1/q)</math>th of a unit at the same time with variables outside the group held constant. With strong positive correlations and in standardized units, variables in the group are approximately equal, so they are likely to increase at the same time and in similar amount. Thus, the average group effect <math>\xi_A</math> is a meaningful effect. It can be accurately estimated by its minimum-variance unbiased linear estimator <math display=inline>\hat{\xi}_A=\frac{1}{q}(\hat{\beta}_1'+\hat{\beta}_2'+\dots+\hat{\beta}_q')</math>, even when individually none of the <math>\beta_j'</math> can be accurately estimated by <math>\hat{\beta}_j'</math>.

Not all group effects are meaningful or can be accurately estimated. For example, <math>\beta_1'</math> is a special group effect with weights <math>w_1=1</math> and <math>w_j=0</math> for <math>j\neq 1</math>, but it cannot be accurately estimated by <math>\hat{\beta}'_1</math>. It is also not a meaningful effect. In general, for a group of <math>q</math> strongly correlated predictor variables in an APC arrangement in the standardized model, group effects whose weight vectors <math>\mathbf{w}</math> are at or near the centre of the simplex <math display=inline>\sum_{j=1}^q w_j=1</math> (<math>w_j\geq 0</math>) are meaningful and can be accurately estimated by their minimum-variance unbiased linear estimators. Effects with weight vectors far away from the centre are not meaningful as such weight vectors represent simultaneous changes of the variables that violate the strong positive correlations of the standardized variables in an APC arrangement. As such, they are not probable. These effects also cannot be accurately estimated.

Applications of the group effects include (1) estimation and inference for meaningful group effects on the response variable, (2) testing for "group significance" of the <math>q</math> variables via testing <math>H_0: \xi_A=0</math> versus <math>H_1: \xi_A\neq 0</math>, and (3) characterizing the region of the predictor variable space over which predictions by the least squares estimated model are accurate.

A group effect of the original variables <math>\{x_1, x_2, \dots, x_q\}</math> can be expressed as a constant times a group effect of the standardized variables <math>\{x_1', x_2',\dots, x_q'\}</math>. The former is meaningful when the latter is. Thus meaningful group effects of the original variables can be found through meaningful group effects of the standardized variables.<ref>{{Cite journal |last=Tsao |first=Min |year=2022 |title=Group least squares regression for linear models with strongly correlated predictor variables |journal=Annals of the Institute of Statistical Mathematics |volume=75 |issue=2 |pages=233–250 |arxiv=1804.02499 |doi=10.1007/s10463-022-00841-7 |s2cid=237396158}}</ref>

===Others===
In [[Dempster–Shafer theory]], or a [[linear belief function]] in particular, a linear regression model may be represented as a partially swept matrix, which can be combined with similar matrices representing observations and other assumed normal distributions and state equations. The combination of swept or unswept matrices provides an alternative method for estimating linear regression models.

==History==
[[Isaac Newton]] is credited with inventing "a certain technique known today as ''linear regression analysis''" in his work on equinoxes in 1700, and wrote down the first of the two normal equations of the [[ordinary least squares]] method.<ref>{{Cite journal |last1=Belenkiy |first1=Ari |last2=Vila Echagüe |first2=Eduardo |date=2005-09-22 |title=History of one defeat: reform of the Julian calendar as envisaged by Isaac Newton |url=https://royalsocietypublishing.org/doi/10.1098/rsnr.2005.0096 |journal=Notes and Records of the Royal Society |language=en |volume=59 |issue=3 |pages=223–254 |doi=10.1098/rsnr.2005.0096 |issn=0035-9149|url-access=subscription }}</ref><ref>{{cite arXiv |eprint=0810.4948 |class=physics.hist-ph |first1=Ari |last1=Belenkiy |first2=Eduardo Vila |last2=Echague |title=Groping Toward Linear Regression Analysis: Newton's Analysis of Hipparchus' Equinox Observations |date=2008}}</ref> The Least squares linear regression, as a means of finding a good rough linear fit to a set of points was performed by [[Adrien-Marie Legendre|Legendre]] (1805) and [[Gauss]] (1809) for the prediction of planetary movement. [[Quetelet]] was responsible for making the procedure well-known and for using it extensively in the social sciences.<ref name="Stigler-1986">{{Cite book |last=Stigler |first=Stephen M. |author-link=Stephen Stigler |url=https://archive.org/details/historyofstatist00stig |title=The History of Statistics: The Measurement of Uncertainty before 1900 |publisher=Harvard |year=1986 |isbn=0-674-40340-1 |location=Cambridge |url-access=registration}}</ref>

==See also==
{{Portal|Mathematics}}
{{Div col|colwidth=20em}}
* [[Analysis of variance]]
* [[Blinder–Oaxaca decomposition]]
* [[Censored regression model]]
* [[Cross-sectional regression]]
* [[Curve fitting]]
* [[Empirical Bayes method]]
* [[Errors and residuals]]
* [[Lack-of-fit sum of squares]]
* [[Line fitting]]
* [[Linear classifier]]
* [[Linear equation]]
* [[Logistic regression]]
* [[M-estimator]]
* [[Multivariate adaptive regression spline]]
* [[Nonlinear regression]]
* [[Nonparametric regression]]
* [[Normal equations]]
* [[Projection pursuit regression]]
* [[Response modeling methodology]]
* [[Segmented regression|Segmented linear regression]]
* [[Standard deviation line]]
* [[Stepwise regression]]
* [[Structural break]]
* [[Support vector machine]]
* [[Truncated regression model]]
* [[Deming regression]]
{{Div col end}}

==References==
===Citations===
{{Reflist}}

===Sources===
{{refbegin}}
* Cohen, J., Cohen P., West, S. G., & [[Leona S. Aiken|Aiken, L. S.]] (2003). ''[https://books.google.com/books?id=98p4AgAAQBAJ&q=%22Applied+multiple+regression%2Fcorrelation+analysis+for+the+behavioral+sciences%22 Applied multiple regression/correlation analysis for the behavioral sciences] {{Webarchive|url=https://web.archive.org/web/20241004184011/https://books.google.com/books?id=98p4AgAAQBAJ&q=%22Applied+multiple+regression%2Fcorrelation+analysis+for+the+behavioral+sciences%22#v=snippet&q=%22Applied%20multiple%20regression%2Fcorrelation%20analysis%20for%20the%20behavioral%20sciences%22&f=false |date=2024-10-04 }}.'' (2nd ed.) Hillsdale, New Jersey: Lawrence Erlbaum Associates
* [[Charles Darwin]]. ''The Variation of Animals and Plants under Domestication''. (1868) ''(Chapter XIII describes what was known about reversion in Galton's time. Darwin uses the term "reversion".)''
* {{Cite book |last1=Draper |first1=N. R. |title=Applied Regression Analysis |last2=Smith |first2=H. |publisher=John Wiley |year=1998 |isbn=978-0-471-17082-2 |edition=3rd}}
* Francis Galton. "Regression Towards Mediocrity in Hereditary Stature," ''Journal of the Anthropological Institute'', 15:246–263 (1886). ''(Facsimile at: [http://www.mugu.com/galton/essays/1880-1889/galton-1886-jaigi-regression-stature.pdf] {{Webarchive|url=https://web.archive.org/web/20160310110454/http://www.mugu.com/galton/essays/1880-1889/galton-1886-jaigi-regression-stature.pdf |date=2016-03-10 }})''
* Robert S. Pindyck and Daniel L. Rubinfeld (1998, 4th ed.). ''Econometric Models and Economic Forecasts'', ch. 1 (Intro, including appendices on Σ operators & derivation of parameter est.) & Appendix 4.3 (mult. regression in matrix form).
{{refend}}

==Further reading==
* {{Cite book |last=Pedhazur |first=Elazar J |title=Multiple regression in behavioral research: Explanation and prediction |publisher=Holt, Rinehart and Winston |year=1982 |isbn=978-0-03-041760-3 |edition=2nd |location=New York}}
* [http://www.incertitudes.fr/book.pdf Mathieu Rouaud, 2013: Probability, Statistics and Estimation] Chapter 2: Linear Regression, Linear Regression with Error Bars and Nonlinear Regression.
* {{Cite book |last=National Physical Laboratory |title=Modern Computing Methods |date=1961 |publisher=[[Her Majesty's Stationery Office]] |edition=2nd |series=Notes on Applied Science |volume=16 |chapter=Chapter 1: Linear Equations and Matrices: Direct Methods}}

==External links==
{{Wikiversity}}
{{Wikibooks
 |1 = R Programming
 |2 = Linear Models
}}
{{Commons category}}
* [https://phet.colorado.edu/en/simulation/least-squares-regression Least-Squares Regression], [[PhET]] Interactive simulations, University of Colorado at Boulder
* [http://www.geocities.ws/diylf/DIYLF.html DIY Linear Fit]

{{Least Squares and Regression Analysis}}
{{Statistics|correlation|state=collapsed}}

[[Category:Curve fitting]]
[[Category:Estimation theory]]
[[Category:Parametric statistics]]
[[Category:Single-equation methods (econometrics)]]
[[Category:Regression analysis]]