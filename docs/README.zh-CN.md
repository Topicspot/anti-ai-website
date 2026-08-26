# human-web-design

<!-- human-web-design: allow punct.separator - 语言切换器，按仓库约定写成一行 -->
[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · **简体中文** · [Español](README.es.md)

一个 Agent Skill：让网页界面看起来像人设计的，而不是生成的；也用来清理已经上线的页面。
检查是确定性的，没有任何依赖。

![audit-ai-slop 报告生成版 hero，并让人工指导版通过](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/demo.gif)

录屏由 `scripts/demo_gif.py` 基于真实运行生成，因此不会与审计的实际输出脱节。

> Make AI-built websites feel designed, not generated.

这个 skill 给 agent 四样默认没有的东西：写在代码之前的美术方向、有理由支撑的字体系统、
逼你说具体事实的文案规则，以及三个能找出机械痕迹的脚本。

## 安装

一条命令，适用于任何读取 Agent Skills 的 agent：

```bash
npx skills add Topicspot/anti-ai-website
```

不询问，直接装到 Claude Code 和 Codex：

```bash
npx skills add Topicspot/anti-ai-website --agent claude-code --agent codex --global --yes
```

主副本会放在 `~/.agents/skills/human-web-design`，也就是 Codex 读取用户级 skill 的位置；
Claude Code 得到 `~/.claude/skills/human-web-design` 的符号链接。去掉 `--global` 就装进
当前项目。手动安装、submodule、pre-commit 和 CI 见
[`docs/installation.md`](installation.md)。

脚本需要 Python 3.9 或更新版本，不需要任何包。

## 快速开始

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cd anti-ai-website

# 同一个 hero，做美术方向前后的对比
python skills/human-web-design/scripts/audit-ai-slop.py examples/generated/       # exit 1
python skills/human-web-design/scripts/audit-ai-slop.py examples/human-directed/  # exit 0

# 一份可以交给人看的报告
python skills/human-web-design/scripts/audit-ai-slop.py src/ --html reports/slop.html
```

## 为什么需要它

AI 生成的网站坏得很有辨识度：不是坏，而是平均。居中的段落堆叠、Inter、紫色渐变、三张
带方块图标的圆角卡片，标题写着 `elevate your workflow`。单看每个决定都说得通，合起来
说明没人做过决定。

这个 skill 只有一条规则：**具体胜过统计意义上的默认值**。如果紫色属于这个品牌，紫色
渐变没问题。如果几项内容确实平级，卡片没问题。句子中间的句号没问题。问题在于只因为
它是默认产出就拿来用。

## 两种用法

| 场景 | skill 做什么 |
| --- | --- |
| 新页面、新板块、新站点 | 先要五个美术方向的答案再写代码，然后把 agent 引向当前任务需要的那份参考 |
| 「让它别像 AI 做的」 | 界定范围 → 扫描 → 甄别 → 出报告 → 用最小改动去掉痕迹。先报告再动手，绝不整体重写 |

## 会变成什么样

| 用 skill 之前 | 之后 |
| --- | --- |
| `font-family: Inter, system-ui` | 为这个产品挑选的字体，并写下理由 |
| “Unlock your potential — seamlessly.” | “Cover a load in four keystrokes instead of nine phone calls” |
| 三张一模一样的功能卡 | 一张表格、一个列表，或者一处真正的重点 |
| 紫色渐变加环境光晕 | 取自产品、行业或照片的颜色 |
| “Trusted by 10,000+ teams” | 能被核实的说法，或者诚实的空状态 |
| 每个按钮都写 `Get started` | 按钮文字说明按下去会发生什么 |

可运行的对照代码：[`examples/generated/hero.tsx`](../examples/generated/hero.tsx) 与
[`examples/human-directed/hero.tsx`](../examples/human-directed/hero.tsx)。前者会被三个
检查全部报告，后者干净。

## 例子

```diff
- Build faster — without sacrificing quality
+ Build faster without sacrificing quality

- Built for modern teams.
+ Built for modern teams

- Seamlessly integrates with your existing stack
+ Reads from Postgres, Stripe, and Segment. Others via webhook
```

规则不是机械替换标点，而是重写句子。更多例子见
[`docs/examples.md`](examples.md)。

## 脚本检查什么

三个自包含脚本，只用标准库。报告文件、行号和列号，从不改写文件。

| 脚本 | 检查内容 |
| --- | --- |
| [`audit-punctuation.py`](../skills/human-web-design/scripts/audit-punctuation.py) | 破折号、当分隔符用的连接号、装饰性分隔符、嘲讽引号、堆叠的感叹号、短界面文案末尾的句号 |
| [`audit-text.py`](../skills/human-web-design/scripts/audit-text.py) | 默认字体栈与字体引入、裸系统字体栈、没有记录任何字体决定、字体家族过多、用衬线斜体做强调、正文对比度过低 |
| [`audit-ai-slop.py`](../skills/human-web-design/scripts/audit-ai-slop.py) | 紫色渐变与渐变裁切标题、光晕、毛玻璃、图标的马卡龙色块、左侧彩色边框提示条、跳动的状态点、过大的圆角与阴影、小标签 kicker、01/02/03 编号、徽章与卡片墙、把 emoji 当图标、无法核实的数字、空泛的营销措辞 |

退出码：`0` 干净，`1` 有发现，`2` 用法错误。参数：`--format json`、`--html`、`--ext`、
`--exclude`、`--max-findings`、`--quiet`。

`--html reports/slop.html` 会写出一份自包含报告，按文件分组，没有脚本，也不发外部请求。

![按文件分组的 HTML 报告，含规则代码与源码片段](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/html-report.png)

每条发现是一个问题，不是判决。如果这个模式在这里是对的，就留着它，并在该行写下理由：

```tsx
{/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}
```

没有写理由的豁免会被忽略，该发现仍然照报。完整规则索引见
[`references/anti-slop-patterns.md`](../skills/human-web-design/references/anti-slop-patterns.md#code-index)。

## 在 CI 中使用

```yaml
- uses: actions/checkout@v4
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
```

只报告不阻塞构建，并把 HTML 报告留作产物：

```yaml
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
    html-report: reports
    fail-on-findings: "false"
```

## 校验

```bash
python tools/validate-skill.py skills/human-web-design
python -m unittest discover -s tests -v
```

校验器检查 frontmatter、kebab-case 名称与目录名是否一致、引用的路径是否存在，以及脚本
能否编译。如果 PATH 上有官方的 `skills-ref`，它会额外运行；没有的话，校验器会直接说明，
而不是假装官方校验已经跑过。

## 许可

MIT，见 [`LICENSE`](../LICENSE)。

---

[完整文档](../README.md)在英文 README 中。
