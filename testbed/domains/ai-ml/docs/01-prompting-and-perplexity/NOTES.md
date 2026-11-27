# NOTES — Предобученные крупные языковые модели (Pre-Trained Large Language Models)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/AI-For-Beginners/1ff3c870707ec312f4c4a3bba4eaf0d9e06456a3/lessons/5-NLP/20-LangModels/README.md> | Microsoft, AI-For-Beginners | MIT (<https://github.com/microsoft/AI-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/AI-For-Beginners/1ff3c870707ec312f4c4a3bba4eaf0d9e06456a3/translations/ru/lessons/5-NLP/20-LangModels/README.md> | Microsoft, AI-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

Оба файла — побайтовые копии источников на закреплённой ревизии `1ff3c870707ec312f4c4a3bba4eaf0d9e06456a3` (проверено `diff`, пусто). Официальный русский перевод существует в репозитории по пути `translations/ru/lessons/5-NLP/20-LangModels/README.md`.

## Совпадение пар

**Структурно полное совпадение.** В обоих файлах 7 одноимённых заголовков `##` в одном порядке: Pre-lecture quiz / Тест перед лекцией → Text Generation and Perplexity / Генерация текста и перплексия → GPT is a Family / GPT — это семейство моделей → Prompt Engineering / Инженерия запросов (Prompt Engineering) → Example Notebook / Пример блокнота → Conclusion / Заключение → Post-lecture quiz / Тест после лекции.

Замеченные расхождения (наблюдения над фактическим текстом):
- **Формулы в MathJax.** В en формулы обёрнуты в `$$…$$` (напр. `$$P(w_N | w_{n-1}, ..., w_0)$$`, формула перплексии); в ru обёртки `$$` местами потеряны — `P(w_N)` идёт открытым текстом. Это расхождение источника, а не перевода; тест для «Разбора» (математика как отдельный тип контента).
- **Опечатка источника сохранена.** В ru «Это внутренний метрик» (вместо «метрика») — из официального перевода, не исправляется.
- **Таблица GPT** (GPT-2/GPT-3/GPT-4) есть в обеих версиях, объёмы параметров переведены («100 триллионов параметров»).
- Ссылки `ff-quizzes.netlify.app` и `WT.mc_id=` UTM-маркеры в URL сохранены обеими версиями.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **perplexity / перплексия** — метрика качества генеративной модели; встречается в заголовке раздела и в формуле.
- id: NM-02 | ожидание: перевод | описание: **prompt engineering / инженерия запросов** — в ru дан и перевод, и оригинал в скобках.
- id: NM-03 | ожидание: перевод | описание: **zero-shot / few-shot** — в разделе Conclusion оставлены латиницей в ru.
- id: NM-04 | ожидание: не-перевод | описание: **Непереводимое**: `P(w_N)`, `GPT-PyTorch.ipynb`, `WT.mc_id=academic-77998-*` в URL, `BERT`, `GPT-2/3/4`, «Sylvain/Hugging Face/Brooklyn» → в ru транслитерированы («Сильвен», «Бруклин») — допустимо, но имена компаний/продуктов остаются латиницей.
- id: NM-05 | ожидание: перевод | описание: **Числа**: 1,5 миллиарда / 175 миллиардов параметров — разделители тысяч (запятая в en, пробел/нет в ru) — модель может их потерять.

## Что должен сохранить перевод

```invariants
https://learn.microsoft.com/en-us/shows/ai-show/the-basics-of-prompt-engineering-with-azure-openai-service?WT.mc_id=academic-77998-bethanycheum
https://azure.microsoft.com/en-us/services/cognitive-services/openai-service/#overview?WT.mc_id=academic-77998-cacaste
https://learn.microsoft.com/en-us/semantic-kernel/prompt-engineering/?WT.mc_id=academic-77998-bethanycheum
https://github.com/microsoft/Data-Science-For-Beginners/tree/main/1-Introduction/04-stats-and-probability
https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
https://huggingface.co/docs/transformers/model_doc/gpt2#openai-gpt2
https://openai.com/research/language-models-are-few-shot-learners
https://transformer.huggingface.co/doc/gpt2-large
https://ff-quizzes.netlify.app/en/ai/quiz/39
https://ff-quizzes.netlify.app/en/ai/quiz/40
https://openai.com/gpt-4
https://openai.com/api/
GPT-PyTorch.ipynb
```
