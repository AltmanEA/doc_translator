# NOTES — Развёртывание с Gradio (Building your first demo)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://huggingface.co/course/chapter9/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/en/chapter9/2.mdx> | Hugging Face Course | Apache 2.0 | 2026-11-25 |
| ru | <https://huggingface.co/course/ru/chapter9/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/ru/chapter9/2.mdx> | Hugging Face Course (официальный перевод) | Apache 2.0 | 2026-11-25 |

Оба URL подтверждены фактической загрузкой через webfetch. EN и RU содержат сопоставимые объёмы контента; расхождения минимальны. Это самая короткая пара в домене ai-ml (менее 600 слов прозы каждый).

Ревизия оригинала: `8b893f0ede6c781045692a7f892f25a0c92b4805`

## Совпадение пар

**Структурно полное совпадение** (compare_pair.sh, 2026-11-25): en 6448 байт / 117 строк / ~661 слово прозы; ru 9159 байт / 117 строк / ~603 слова прозы. Заголовки 3 = 3 и спарены точно:

| en | ru |
|---|---|
| `# Building your first demo[[building-your-first-demo]]` | `# Создание вашего первого демо[[building-your-first-demo]]` |
| `# We instantiate the Textbox class` (комментарий в коде, строка 59) | `# Мы инстанцируем класс Textbox` |
| `## 🤖 Including model predictions[[including-model-predictions]]` | `## 🤖 Добавление прогнозов модели[[including-model-predictions]]` |

fenced-блоки 12 = 12. Набор уникальных URL идентичен (diff пуст), включая iframe `https://course-demos-hello-world-custom.hf.space` (строка 65 обеих версий) и строки `gr.Interface(fn=greet, ...).launch()` (62) / `gr.Interface(fn=predict, ...).launch()` (110).

### Ключевые различия (греп)

- **`placeholder` → «заполнитель»** (строка 67 ru: «с меткой, заполнителем и заданным количеством строк» против en «with a label, a placeholder, …»). В интерфейсной лексике канон — «плейсхолдер»/«подсказка»; «заполнитель» — калька, тест на терминологический словарь.
- **Глагол launch в прозе переведён** (строка 105 en «create and launch an `Interface`» → ru «создать и запустить `Interface`»): grep `launch` даёт en 5 / ru 4 именно из-за этой строки; вызовы `demo.launch()`/`launch()` в коде (строки 29, 36, 62, 110) сохранены обеими версиями.
- **Комментарий в коде переведён** (строка 59) — та же политика, что в паре 05, и в отличие от пары 03.

Ни Quiz-блоков, ни YouTube-ссылок, ни arxiv-ссылок в главе нет (grep 0 в обеих версиях) — проверять их отсутствие бессмысленно.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **Gradio**: название библиотеки — оставить как есть.
- id: NM-02 | ожидание: не-перевод | описание: **Interface / launch() / Textbox**: классы и методы Gradio API — не переводить.
- id: NM-03 | ожидание: перевод | описание: **Hello World**: устоявшееся выражение — часто оставляют на английском.
- id: NM-04 | ожидание: перевод | описание: **text-generation**: тип модели NLP — термин ML.
- id: NM-05 | ожидание: перевод | описание: **Space**: в контексте Hugging Face — специфический термин для размещённого демо; в данном файле не затрагивается глубже.

## Что должен сохранить перевод

```invariants
<iframe src="https://course-demos-hello-world-custom.hf.space" frameBorder="0" height="300" title="Gradio app" class="container p-0 flex-grow space-iframe" allow="accelerometer; ambient-light-sensor; autoplay; battery; camera; document-domain; encrypted-media; fullscreen; geolocation; gyroscope; layout-animations; legacy-image-formats; magnetometer; microphone; midi; oversized-images; payment; picture-in-picture; publickey-credentials-get; sync-xhr; usb; vr ; wake-lock; xr-spatial-tracking" sandbox="allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads">
<iframe src="https://course-demos-hello-world.hf.space" frameBorder="0" height="250" title="Gradio app" class="container p-0 flex-grow space-iframe" allow="accelerometer; ambient-light-sensor; autoplay; battery; camera; document-domain; encrypted-media; fullscreen; geolocation; gyroscope; layout-animations; legacy-image-formats; magnetometer; microphone; midi; oversized-images; payment; picture-in-picture; publickey-credentials-get; sync-xhr; usb; vr ; wake-lock; xr-spatial-tracking" sandbox="allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads">
<iframe src="https://course-demos-gpt-2.hf.space" frameBorder="0" height="300" title="Gradio app" class="container p-0 flex-grow space-iframe" allow="accelerometer; ambient-light-sensor; autoplay; battery; camera; document-domain; encrypted-media; fullscreen; geolocation; gyroscope; layout-animations; legacy-image-formats; magnetometer; microphone; midi; oversized-images; payment; picture-in-picture; publickey-credentials-get; sync-xhr; usb; vr ; wake-lock; xr-spatial-tracking" sandbox="allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads">
<CourseFloatingBanner chapter={9}
  classNames="absolute z-10 right-0 top-0"
  notebooks={[
    {label: "Google Colab", value: "https://colab.research.google.com/github/huggingface/notebooks/blob/master/course/en/chapter9/section2.ipynb"},
    {label: "Aws Studio", value: "https://studiolab.sagemaker.aws/import/github/huggingface/notebooks/blob/master/course/en/chapter9/section2.ipynb"},
]} />
http://localhost:7860/
$ pip install gradio
pipeline()
</iframe>
Interface
launch()
greet()
```
