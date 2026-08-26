# human-web-design

<!-- human-web-design: allow punct.separator - переключатель языков, одна строка по конвенции репозитория -->
[English](../README.md) · **Русский** · [Українська](README.uk.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

Agent Skill для веб-интерфейсов, которые читаются как сделанные человеком, а не
сгенерированные, и для чистки страниц, которые уже написаны. Детерминированные
проверки, ноль зависимостей.

![audit-ai-slop находит проблемы в сгенерированном hero и пропускает переписанный](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/demo.gif)

Запись собрана из реальных прогонов скриптом `scripts/demo_gif.py`, поэтому она не может
разойтись с настоящим выводом аудитов.

> Make AI-built websites feel designed, not generated.

Скилл даёт агенту четыре вещи, которых у него нет по умолчанию: арт-дирекшн, который
нужно зафиксировать письменно; типографическую систему с обоснованиями; правила текста,
требующие конкретики; и три скрипта, которые находят механические следы генерации.

## Установка

Одна команда для любого агента, который читает Agent Skills:

```bash
npx skills add Topicspot/anti-ai-website
```

Без вопросов, сразу в Claude Code и Codex:

```bash
npx skills add Topicspot/anti-ai-website --agent claude-code --agent codex --global --yes
```

Канонная копия ложится в `~/.agents/skills/human-web-design` (оттуда её читает Codex),
Claude Code получает симлинк в `~/.claude/skills/human-web-design`. Без `--global` тот
же набор ставится в текущий проект. Подробности, submodule, pre-commit и CI:
[`docs/installation.md`](installation.md).

Требуется Python 3.9 или новее для скриптов. Пакетов нет.

## Быстрый старт

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cd anti-ai-website

# один и тот же hero до и после арт-дирекшна
python skills/human-web-design/scripts/audit-ai-slop.py examples/generated/       # exit 1
python skills/human-web-design/scripts/audit-ai-slop.py examples/human-directed/  # exit 0

# отчёт, который можно отдать человеку
python skills/human-web-design/scripts/audit-ai-slop.py src/ --html reports/slop.html
```

## Зачем это нужно

Сгенерированные сайты ломаются узнаваемо. Не сломаны, а усреднены: центрированные
секции, Inter, фиолетовый градиент, три скруглённые карточки с иконками в квадратах и
заголовок вида `elevate your workflow`. Каждое решение по отдельности защитимо. Вместе
они говорят, что решения не принимал никто.

Единственное правило скилла: **конкретика вместо статистических дефолтов**. Фиолетовый
градиент нормален, если фиолетовый принадлежит бренду. Карточка нормальна, если
элементы равнозначны. Точка нормальна внутри предложения. Проблема в том, чтобы брать
их только потому, что они получаются сами.

## Два входа

| Ситуация | Что делает скилл |
| --- | --- |
| Новая страница, секция, сайт | Требует пять ответов по арт-дирекшну до кода, потом ведёт агента к нужной справке |
| «Сделай, чтобы не выглядело как AI» | Scope → scan → triage → report → минимальная правка. Сначала отчёт, никогда массовый рерайт |

## Что меняется

| До скилла | После |
| --- | --- |
| `font-family: Inter, system-ui` | шрифт, выбранный под продукт, с записанной причиной |
| «Unlock your potential — seamlessly.» | «Cover a load in four keystrokes instead of nine phone calls» |
| Три одинаковые карточки фич | таблица, список или один блок с настоящим акцентом |
| Фиолетовый градиент и свечение | цвет из продукта, отрасли или фотографии |
| «Trusted by 10,000+ teams» | проверяемое утверждение или честное пустое состояние |
| `Get started` на каждой кнопке | подписи кнопок, называющие результат |

Рядом, в виде рабочего кода:
[`examples/generated/hero.tsx`](../examples/generated/hero.tsx) против
[`examples/human-directed/hero.tsx`](../examples/human-directed/hero.tsx). Первый
находят все три проверки, второй чистый.

## Примеры

```diff
- Build faster — without sacrificing quality
+ Build faster without sacrificing quality

- Built for modern teams.
+ Built for modern teams

- Seamlessly integrates with your existing stack
+ Reads from Postgres, Stripe, and Segment. Others via webhook
```

Правило не в механической замене символов, а в переписывании фразы. Больше пар:
[`docs/examples.md`](examples.md).

## Что проверяют скрипты

Три самодостаточных скрипта, только стандартная библиотека. Сообщают файл, строку и
колонку. Ничего не переписывают.

| Скрипт | Что ищет |
| --- | --- |
| [`audit-punctuation.py`](../skills/human-web-design/scripts/audit-punctuation.py) | длинные тире, тире как разделитель, декоративные разделители, кавычки-ужимки, восклицательные знаки, точки в конце коротких UI-строк |
| [`audit-text.py`](../skills/human-web-design/scripts/audit-text.py) | дефолтные шрифтовые стеки и импорты, голый системный стек, отсутствие типографического решения, слишком много семейств, serif-italic как акцент, низкий контраст |
| [`audit-ai-slop.py`](../skills/human-web-design/scripts/audit-ai-slop.py) | фиолетовые градиенты и заголовки с gradient-clip, свечения, глассморфизм, пастельные плитки под иконки, коллауты с цветной левой границей, пульсирующие точки статуса, огромные радиусы и тени, кикеры, маркеры 01/02/03, бейджи и стены карточек, эмодзи в UI, непроверяемые метрики, общие маркетинговые формулировки |

Коды выхода: `0` чисто, `1` есть находки, `2` ошибка вызова. Флаги: `--format json`,
`--html`, `--ext`, `--exclude`, `--max-findings`, `--quiet`.

`--html reports/slop.html` пишет самодостаточный отчёт: группировка по файлам, без JS и
без внешних запросов.

![HTML-отчёт с группировкой по файлам, кодами правил и фрагментами кода](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/html-report.png)

Находка это вопрос, а не приговор. Если паттерн уместен, оставьте его и объясните
причину в строке:

```tsx
{/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}
```

Подавление без причины игнорируется, и находка всё равно попадает в отчёт. Полный
индекс правил:
[`references/anti-slop-patterns.md`](../skills/human-web-design/references/anti-slop-patterns.md#code-index).

## В CI

```yaml
- uses: actions/checkout@v4
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
```

Не блокировать сборку и сохранить HTML-отчёты артефактами:

```yaml
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
    html-report: reports
    fail-on-findings: "false"
```

## Структура репозитория

```text
skills/human-web-design/
├── SKILL.md                    точка входа, оба режима, жёсткие правила
├── references/
│   ├── typography.md           выбор шрифта, шкала, иерархия, детали
│   ├── copywriting.md          голос, разбор фраз, политика пунктуации
│   ├── anti-slop-patterns.md   каталог паттернов, ремонт и индекс кодов
│   ├── visual-quality.md       вёрстка, цвет, глубина, движение, компоненты
│   └── qa-checklist.md         финальная проверка и правила подавлений
└── scripts/                    три проверки

docs/                           установка, примеры, переводы
examples/                       сгенерированная и переписанная версии одного hero
tests/                          unittest на скрипты и структуру скилла
tools/validate-skill.py         валидатор структуры и frontmatter
```

## Валидация

```bash
python tools/validate-skill.py skills/human-web-design
python -m unittest discover -s tests -v
```

Валидатор проверяет frontmatter, совпадение kebab-case имени с именем каталога,
существование упомянутых путей и компиляцию скриптов. Если в PATH есть официальный
`skills-ref`, он запускается дополнительно; если его нет, валидатор прямо об этом
пишет и не делает вид, что официальная проверка прошла.

## Лицензия

MIT, см. [`LICENSE`](../LICENSE).

---

Полная документация: [английский README](../README.md).
