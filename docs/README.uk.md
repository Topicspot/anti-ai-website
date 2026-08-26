# human-web-design

<!-- human-web-design: allow punct.separator - перемикач мов, один рядок за конвенцією репозиторію -->
[English](../README.md) · [Русский](README.ru.md) · **Українська** · [简体中文](README.zh-CN.md) · [Español](README.es.md)

Agent Skill для вебінтерфейсів, які читаються як зроблені людиною, а не згенеровані, і
для чищення сторінок, які вже написані. Детерміновані перевірки, без залежностей.

![audit-ai-slop знаходить проблеми у згенерованому hero і пропускає переписаний](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/demo.gif)

Запис зібраний із реальних прогонів скриптом `scripts/demo_gif.py`, тому він не може
розійтися зі справжнім виводом аудитів.

> Make AI-built websites feel designed, not generated.

Скіл дає агентові чотири речі, яких у нього немає за замовчуванням: артдирекшн, який
треба зафіксувати письмово; типографічну систему з обґрунтуваннями; правила тексту, що
вимагають конкретики; і три скрипти, які знаходять механічні сліди генерації.

## Встановлення

Одна команда для будь-якого агента, що читає Agent Skills:

```bash
npx skills add Topicspot/anti-ai-website
```

Без запитань, одразу в Claude Code і Codex:

```bash
npx skills add Topicspot/anti-ai-website --agent claude-code --agent codex --global --yes
```

Канонічна копія потрапляє в `~/.agents/skills/human-web-design` (звідти її читає
Codex), Claude Code отримує симлінк у `~/.claude/skills/human-web-design`. Без
`--global` той самий набір встановлюється в поточний проєкт. Деталі, submodule,
pre-commit і CI: [`docs/installation.md`](installation.md).

Потрібен Python 3.9 або новіший для скриптів. Пакетів немає.

## Швидкий старт

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cd anti-ai-website

# той самий hero до і після артдирекшну
python skills/human-web-design/scripts/audit-ai-slop.py examples/generated/       # exit 1
python skills/human-web-design/scripts/audit-ai-slop.py examples/human-directed/  # exit 0

# звіт, який можна віддати людині
python skills/human-web-design/scripts/audit-ai-slop.py src/ --html reports/slop.html
```

## Навіщо це

Згенеровані сайти псуються впізнавано. Не зламані, а усереднені: центровані секції,
Inter, фіолетовий градієнт, три скруглені картки з іконками в квадратах і заголовок на
кшталт `elevate your workflow`. Кожне рішення окремо можна захистити. Разом вони
кажуть, що рішень не ухвалював ніхто.

Єдине правило скіла: **конкретика замість статистичних дефолтів**. Фіолетовий градієнт
доречний, якщо фіолетовий належить бренду. Картка доречна, якщо елементи рівнозначні.
Точка доречна в середині речення. Проблема в тому, щоб брати їх лише тому, що вони
виходять самі.

## Два входи

| Ситуація | Що робить скіл |
| --- | --- |
| Нова сторінка, секція, сайт | Вимагає п'ять відповідей щодо артдирекшну до коду, потім веде агента до потрібної довідки |
| «Зроби, щоб не виглядало як AI» | Scope → scan → triage → report → мінімальна правка. Спочатку звіт, ніколи масовий рерайт |

## Що змінюється

| До скіла | Після |
| --- | --- |
| `font-family: Inter, system-ui` | шрифт, обраний під продукт, з записаною причиною |
| «Unlock your potential — seamlessly.» | «Cover a load in four keystrokes instead of nine phone calls» |
| Три однакові картки фіч | таблиця, список або один блок зі справжнім акцентом |
| Фіолетовий градієнт і сяйво | колір із продукту, галузі або фотографії |
| «Trusted by 10,000+ teams» | твердження, яке можна перевірити, або чесний порожній стан |
| `Get started` на кожній кнопці | підписи кнопок, що називають результат |

Поруч, у вигляді робочого коду:
[`examples/generated/hero.tsx`](../examples/generated/hero.tsx) проти
[`examples/human-directed/hero.tsx`](../examples/human-directed/hero.tsx). Перший
знаходять усі три перевірки, другий чистий.

## Приклади

```diff
- Build faster — without sacrificing quality
+ Build faster without sacrificing quality

- Built for modern teams.
+ Built for modern teams

- Seamlessly integrates with your existing stack
+ Reads from Postgres, Stripe, and Segment. Others via webhook
```

Правило не в механічній заміні символів, а в переписуванні фрази. Більше пар:
[`docs/examples.md`](examples.md).

## Що перевіряють скрипти

Три самодостатні скрипти, лише стандартна бібліотека. Повідомляють файл, рядок і
колонку. Нічого не переписують.

| Скрипт | Що шукає |
| --- | --- |
| [`audit-punctuation.py`](../skills/human-web-design/scripts/audit-punctuation.py) | довгі тире, тире як розділювач, декоративні розділювачі, лапки-насмішки, знаки оклику, точки в кінці коротких UI-рядків |
| [`audit-text.py`](../skills/human-web-design/scripts/audit-text.py) | дефолтні шрифтові стеки та імпорти, голий системний стек, відсутність типографічного рішення, надто багато гарнітур, serif-italic як акцент, низький контраст |
| [`audit-ai-slop.py`](../skills/human-web-design/scripts/audit-ai-slop.py) | фіолетові градієнти та заголовки з gradient-clip, сяйва, гласморфізм, пастельні плитки під іконки, коллаути з кольоровою лівою межею, пульсуючі точки статусу, величезні радіуси й тіні, кікери, маркери 01/02/03, бейджі та стіни карток, емодзі в UI, неперевірювані метрики, загальні маркетингові формулювання |

Коди виходу: `0` чисто, `1` є знахідки, `2` помилка виклику. Прапорці:
`--format json`, `--html`, `--ext`, `--exclude`, `--max-findings`, `--quiet`.

`--html reports/slop.html` пише самодостатній звіт: групування за файлами, без JS і без
зовнішніх запитів.

![HTML-звіт із групуванням за файлами, кодами правил і фрагментами коду](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/html-report.png)

Знахідка це питання, а не вирок. Якщо патерн доречний, залиште його й напишіть причину
в рядку:

```tsx
{/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}
```

Пригнічення без причини ігнорується, і знахідка все одно потрапляє у звіт. Повний
індекс правил:
[`references/anti-slop-patterns.md`](../skills/human-web-design/references/anti-slop-patterns.md#code-index).

## У CI

```yaml
- uses: actions/checkout@v4
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
```

Не блокувати збірку і зберегти HTML-звіти як артефакти:

```yaml
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
    html-report: reports
    fail-on-findings: "false"
```

## Валідація

```bash
python tools/validate-skill.py skills/human-web-design
python -m unittest discover -s tests -v
```

Валідатор перевіряє frontmatter, збіг kebab-case назви з назвою каталогу, існування
згаданих шляхів і компіляцію скриптів. Якщо в PATH є офіційний `skills-ref`, він
запускається додатково; якщо його немає, валідатор прямо про це пише.

## Ліцензія

MIT, див. [`LICENSE`](../LICENSE).

---

Повна документація: [англійський README](../README.md).
