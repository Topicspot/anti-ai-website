# human-web-design

<!-- human-web-design: allow punct.separator - selector de idioma, una sola línea por convención del repositorio -->
[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [简体中文](README.zh-CN.md) · **Español**

Un Agent Skill para construir interfaces web que se lean como dirigidas por una
persona en lugar de generadas, y para limpiar las páginas que ya existen. Auditorías
deterministas, sin dependencias.

![audit-ai-slop reportando el hero generado y aprobando el dirigido](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/demo.gif)

La grabación se genera desde ejecuciones reales con `scripts/demo_gif.py`, así que no
puede alejarse de lo que las auditorías imprimen de verdad.

> Make AI-built websites feel designed, not generated.

El skill le da al agente cuatro cosas que no tiene por defecto: una dirección de arte
que debe escribir antes de programar, un sistema tipográfico con razones detrás, reglas
de texto que obligan a ser concreto, y tres scripts que encuentran las marcas
mecánicas.

## Instalación

Un comando, para cualquier agente que lea Agent Skills:

```bash
npx skills add Topicspot/anti-ai-website
```

Sin preguntas, directo a Claude Code y Codex:

```bash
npx skills add Topicspot/anti-ai-website --agent claude-code --agent codex --global --yes
```

La copia canónica queda en `~/.agents/skills/human-web-design`, que es donde Codex lee
los skills del usuario, y Claude Code recibe un enlace simbólico en
`~/.claude/skills/human-web-design`. Sin `--global` se instala en el proyecto actual.
Instalación manual, submódulos, pre-commit y CI:
[`docs/installation.md`](installation.md).

Requiere Python 3.9 o superior para las auditorías. Ningún paquete.

## Inicio rápido

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cd anti-ai-website

# el mismo hero, antes y después de la dirección de arte
python skills/human-web-design/scripts/audit-ai-slop.py examples/generated/       # exit 1
python skills/human-web-design/scripts/audit-ai-slop.py examples/human-directed/  # exit 0

# un informe que una persona puede leer
python skills/human-web-design/scripts/audit-ai-slop.py src/ --html reports/slop.html
```

## Por qué existe

Los sitios generados fallan de una forma reconocible. No están rotos, están promediados:
secciones centradas, Inter, un degradado violeta, tres tarjetas redondeadas con iconos
en cuadrados y un titular que dice `elevate your workflow`. Cada decisión por separado
se puede defender. Juntas dicen que nadie decidió nada.

La única regla del skill es **especificidad antes que los valores por defecto
estadísticos**. Un degradado violeta está bien si el violeta es de la marca. Una
tarjeta está bien si los elementos son pares. Un punto final está bien dentro de una
frase. El problema es usarlos solo porque son lo que sale por defecto.

## Dos formas de entrar

| Situación | Qué hace el skill |
| --- | --- |
| Página, sección o sitio nuevos | Exige cinco respuestas de dirección de arte antes del código y luego lleva al agente a la referencia que necesita |
| «Que esto deje de parecer hecho por IA» | Alcance, escaneo, triaje, informe y el cambio mínimo que quita la marca. Informe antes de editar, nunca una reescritura masiva |

## Qué cambia

| Antes del skill | Después |
| --- | --- |
| `font-family: Inter, system-ui` | una familia elegida para el producto, con la razón anotada |
| «Unlock your potential — seamlessly.» | «Cover a load in four keystrokes instead of nine phone calls» |
| Tres tarjetas de features idénticas | una tabla, una lista, o un elemento con énfasis real |
| Degradado violeta y resplandor ambiental | color tomado del producto, del sector o de la fotografía |
| «Trusted by 10,000+ teams» | una afirmación verificable, o un estado vacío honesto |
| `Get started` en cada botón | etiquetas de botón que nombran el resultado |

Lado a lado, como código que corre:
[`examples/generated/hero.tsx`](../examples/generated/hero.tsx) contra
[`examples/human-directed/hero.tsx`](../examples/human-directed/hero.tsx). El primero es
reportado por las tres auditorías; el segundo está limpio.

## Ejemplos

```diff
- Build faster — without sacrificing quality
+ Build faster without sacrificing quality

- Built for modern teams.
+ Built for modern teams

- Seamlessly integrates with your existing stack
+ Reads from Postgres, Stripe, and Segment. Others via webhook
```

La regla no es sustituir caracteres, es reescribir la frase. Más pares:
[`docs/examples.md`](examples.md).

## Qué revisan los scripts

Tres scripts autocontenidos, solo biblioteca estándar. Reportan archivo, línea y
columna. Nunca reescriben nada.

| Script | Qué busca |
| --- | --- |
| [`audit-punctuation.py`](../skills/human-web-design/scripts/audit-punctuation.py) | rayas largas, guiones usados como separador, separadores decorativos, comillas de desdén, signos de exclamación acumulados, puntos finales en textos cortos de interfaz |
| [`audit-text.py`](../skills/human-web-design/scripts/audit-text.py) | stacks tipográficos por defecto e importaciones, stack de sistema sin decisión, ninguna decisión tipográfica registrada, demasiadas familias, serif en cursiva como énfasis, contraste bajo |
| [`audit-ai-slop.py`](../skills/human-web-design/scripts/audit-ai-slop.py) | degradados violeta y titulares con gradient-clip, resplandores, glassmorphism, azulejos pastel para iconos, avisos con borde izquierdo de color, puntos de estado pulsantes, radios y sombras excesivos, kickers, marcadores 01/02/03, insignias y muros de tarjetas, emoji como iconografía, métricas no verificables, lenguaje de marketing genérico |

Códigos de salida: `0` limpio, `1` hallazgos, `2` error de uso. Flags: `--format json`,
`--html`, `--ext`, `--exclude`, `--max-findings`, `--quiet`.

`--html reports/slop.html` escribe un informe autocontenido, agrupado por archivo, sin
scripts y sin peticiones externas.

![el informe HTML agrupado por archivo, con códigos de regla y extractos de código](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/html-report.png)

Un hallazgo es una pregunta, no un veredicto. Si el patrón es la respuesta correcta,
consérvalo y anota la razón en la línea:

```tsx
{/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}
```

Las supresiones sin razón se ignoran y el hallazgo se sigue reportando. Índice completo
de reglas:
[`references/anti-slop-patterns.md`](../skills/human-web-design/references/anti-slop-patterns.md#code-index).

## En CI

```yaml
- uses: actions/checkout@v4
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
```

Reportar sin bloquear la build y guardar los informes HTML como artefactos:

```yaml
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
    html-report: reports
    fail-on-findings: "false"
```

## Validación

```bash
python tools/validate-skill.py skills/human-web-design
python -m unittest discover -s tests -v
```

El validador revisa el frontmatter, que el nombre en kebab-case coincida con el
directorio, que las rutas mencionadas existan y que los scripts compilen. Si el CLI
oficial `skills-ref` está en el PATH, también lo ejecuta; si no está, lo dice en lugar
de dar por hecho que la validación oficial ocurrió.

## Licencia

MIT, ver [`LICENSE`](../LICENSE).

---

[Documentación completa](../README.md): en el README en inglés.
