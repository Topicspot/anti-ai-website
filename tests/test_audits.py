#!/usr/bin/env python3
"""Behaviour tests for the audit scripts and the skill validator.

Standard library only, so CI needs nothing but Python:

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "human-web-design", "scripts")
EXAMPLES = os.path.join(ROOT, "examples")


def load(script_name: str):
    """Import a hyphenated script file as a module."""
    path = os.path.join(SCRIPTS, script_name)
    name = script_name.replace("-", "_")[:-3]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module  # dataclasses needs the module registered
    spec.loader.exec_module(module)
    return module


PUNCTUATION = load("audit-punctuation.py")
TEXT = load("audit-text.py")
SLOP = load("audit-ai-slop.py")


def run(module, args: list[str]) -> tuple[int, str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = module.main(args)
    return code, buffer.getvalue()


def scan_source(module, source: str, suffix: str = ".tsx") -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "sample" + suffix)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(source)
        return run(module, [tmp, "--quiet"])


class ExampleFixtures(unittest.TestCase):
    """The two example directories are the end-to-end fixtures."""

    def test_generated_example_is_reported_by_every_script(self):
        for module in (PUNCTUATION, TEXT, SLOP):
            with self.subTest(tool=module.TOOL):
                code, output = run(module, [os.path.join(EXAMPLES, "generated"), "--quiet"])
                self.assertEqual(code, 1, output)

    def test_human_directed_example_is_clean(self):
        for module in (PUNCTUATION, TEXT, SLOP):
            with self.subTest(tool=module.TOOL):
                code, output = run(module, [os.path.join(EXAMPLES, "human-directed"), "--quiet"])
                self.assertEqual(code, 0, output)


class PunctuationChecks(unittest.TestCase):
    def test_em_dash_reported(self):
        code, output = scan_source(
            PUNCTUATION, "<p>Build faster \u2014 without sacrificing quality</p>\n"
        )
        self.assertEqual(code, 1)
        self.assertIn("punct.em-dash", output)

    def test_en_dash_in_range_allowed(self):
        code, _ = scan_source(PUNCTUATION, "<p>Open Mon\u2013Fri, 2019\u20132024</p>\n")
        self.assertEqual(code, 0)

    def test_ui_label_period_reported_and_sentence_left_alone(self):
        code, output = scan_source(PUNCTUATION, "<button>Save changes.</button>\n")
        self.assertIn("punct.ui-period", output)
        self.assertEqual(code, 1)

        code, output = scan_source(
            PUNCTUATION,
            "<p>We answer support requests within one hour on weekdays.</p>\n",
        )
        self.assertEqual(code, 0, output)


class TerminalPeriodGate(unittest.TestCase):
    """The zero-tolerance rule: display copy carries no terminal period."""

    def test_heading_in_any_language_reported(self):
        code, output = scan_source(
            PUNCTUATION,
            "<h1>\u041c\u0438 \u0432\u0436\u0435 \u0432\u043c\u0456\u0454\u043c\u043e AI.</h1>\n",
        )
        self.assertEqual(code, 1, output)
        self.assertIn("punct.ui-period", output)

    def test_long_heading_reported_despite_length(self):
        code, output = scan_source(
            PUNCTUATION,
            "<h2>Our process for building websites for the Ukrainian market from scratch.</h2>\n",
        )
        self.assertEqual(code, 1, output)

    def test_every_line_of_a_split_headline_reported(self):
        source = (
            "<h1>\n"
            "  \u0406\u0434\u0435\u044f.\n"
            "  <br />\n"
            "  \u0420\u0435\u0430\u043b\u0456\u0437\u0430\u0446\u0456\u044f.\n"
            "</h1>\n"
        )
        code, output = scan_source(PUNCTUATION, source)
        self.assertEqual(code, 1, output)
        self.assertEqual(output.count("punct.ui-period"), 2, output)

    def test_content_and_locale_files_scanned(self):
        source = (
            '{\n  "hero": { "heading": "\u0406\u0434\u0435\u044f." },\n  "cta": "Order now."\n}\n'
        )
        code, output = scan_source(PUNCTUATION, source, ".json")
        self.assertEqual(code, 1, output)
        self.assertEqual(output.count("punct.ui-period"), 2, output)

    def test_attributes_and_metadata_scanned(self):
        source = '<img alt="Screenshot of the dashboard." src="/a.png" />\n'
        code, output = scan_source(PUNCTUATION, source)
        self.assertEqual(code, 1, output)

    def test_body_sentences_and_abbreviations_kept(self):
        for source in (
            "<p>We answer support requests within one hour on weekdays.</p>\n",
            "<p>We build sites. We do not sell templates.</p>\n",
            "<span>.</span>\n",
            "<h2>Version 1.2 shipped in March</h2>\n",
        ):
            with self.subTest(source=source):
                code, output = scan_source(PUNCTUATION, source)
                self.assertEqual(code, 0, output)

    def test_markdown_heading_reported_but_fenced_examples_ignored(self):
        code, output = scan_source(PUNCTUATION, "# Heading.\n\nA real sentence stays.\n", ".md")
        self.assertEqual(code, 1, output)

        fenced = "# Heading\n\n```tsx\n<button>Get started.</button>\n```\n"
        code, output = scan_source(PUNCTUATION, fenced, ".md")
        self.assertEqual(code, 0, output)

    def test_code_filter_narrows_the_run(self):
        source = "<h1>Build faster \u2014 seamlessly.</h1>\n"
        code, output = run_source_with_code(source)
        self.assertEqual(code, 1, output)
        self.assertNotIn("punct.em-dash", output)
        self.assertIn("punct.ui-period", output)


def run_source_with_code(source: str) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "sample.tsx")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(source)
        return run(PUNCTUATION, [tmp, "--quiet", "--code", "punct.ui-period"])


class TypographyChecks(unittest.TestCase):
    def test_default_font_reported(self):
        code, output = scan_source(TEXT, "body { font-family: Inter, sans-serif; }\n", ".css")
        self.assertEqual(code, 1)
        self.assertIn("type.default-font", output)

    def test_custom_font_accepted(self):
        code, output = scan_source(
            TEXT, 'body { font-family: "Bitter", Georgia, serif; }\n', ".css"
        )
        self.assertEqual(code, 0, output)

    def test_missing_declaration_reported(self):
        code, output = scan_source(TEXT, "<p>No type decision anywhere in this file</p>\n")
        self.assertEqual(code, 1)
        self.assertIn("type.no-decision", output)


class SlopChecks(unittest.TestCase):
    def test_phrase_and_gradient_reported(self):
        source = (
            '<section className="bg-gradient-to-r from-violet-500 to-blue-500">\n'
            "  <h2>Elevate your workflow</h2>\n"
            "</section>\n"
        )
        code, output = scan_source(SLOP, source)
        self.assertEqual(code, 1)
        self.assertIn("slop.gradient", output)
        self.assertIn("slop.phrase", output)

    def test_metric_claim_reported(self):
        code, output = scan_source(SLOP, "<p>Trusted by 10,000+ teams</p>\n")
        self.assertEqual(code, 1)
        self.assertIn("slop.metric", output)


class MergedPatternChecks(unittest.TestCase):
    """The tells adopted from the kill-ai-slop catalogue."""

    def test_gradient_clipped_headline_reported(self):
        code, output = scan_source(
            SLOP, '<h1 className="bg-clip-text text-transparent">Ship it</h1>\n'
        )
        self.assertEqual(code, 1)
        self.assertIn("slop.gradient-text", output)

    def test_pastel_tile_and_left_border_reported(self):
        source = (
            '<div className="rounded-xl bg-violet-100 size-12" />\n'
            '<aside className="border-l-4 border-blue-500 bg-blue-50" />\n'
        )
        code, output = scan_source(SLOP, source)
        self.assertEqual(code, 1)
        self.assertIn("slop.pastel-tile", output)
        self.assertIn("slop.left-border", output)

    def test_pulsing_status_dot_reported(self):
        code, output = scan_source(
            SLOP, '<span className="h-2 w-2 animate-pulse rounded-full bg-green-500" />\n'
        )
        self.assertEqual(code, 1)
        self.assertIn("slop.status-dot", output)

    def test_section_numbers_need_three_before_reporting(self):
        two = "<p>01</p>\n<p>02</p>\n"
        three = two + "<p>03</p>\n"
        self.assertNotIn("slop.section-number", scan_source(SLOP, two)[1])
        self.assertIn("slop.section-number", scan_source(SLOP, three)[1])

    def test_serif_italic_emphasis_reported(self):
        code, output = scan_source(TEXT, '<span className="font-serif italic">craft</span>\n')
        self.assertEqual(code, 1)
        self.assertIn("type.serif-italic", output)

    def test_deliberate_radius_scale_is_not_reported(self):
        code, output = scan_source(
            SLOP, '<div className="rounded-lg border bg-white p-6">Invoice 4021</div>\n'
        )
        self.assertEqual(code, 0, output)


class HtmlReport(unittest.TestCase):
    def test_html_report_is_written_and_self_contained(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = os.path.join(tmp, "hero.tsx")
            with open(source, "w", encoding="utf-8") as handle:
                handle.write('<div className="blur-3xl" />\n')
            target = os.path.join(tmp, "reports", "slop.html")
            code, _ = run(SLOP, [tmp, "--html", target, "--quiet"])

            self.assertEqual(code, 1)
            with open(target, encoding="utf-8") as handle:
                document = handle.read()

        self.assertTrue(document.startswith("<!doctype html>"))
        self.assertIn("slop.glow", document)
        self.assertNotIn("<script", document)
        self.assertNotIn("http://", document)

    def test_html_report_written_even_when_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "ok.tsx"), "w", encoding="utf-8") as handle:
                handle.write("<p>Cover a load in four keystrokes</p>\n")
            target = os.path.join(tmp, "clean.html")
            code, _ = run(SLOP, [tmp, "--html", target, "--quiet"])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(target))


class Suppressions(unittest.TestCase):
    JUSTIFIED = (
        "{/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}\n"
        '<div className="bg-gradient-to-r from-violet-500 to-blue-500" />\n'
    )
    BARE = (
        "{/* human-web-design: allow slop.gradient */}\n"
        '<div className="bg-gradient-to-r from-violet-500 to-blue-500" />\n'
    )

    def test_justified_suppression_silences_the_finding(self):
        code, output = scan_source(SLOP, self.JUSTIFIED)
        self.assertEqual(code, 0, output)

    def test_suppression_without_a_reason_is_ignored(self):
        code, output = scan_source(SLOP, self.BARE)
        self.assertEqual(code, 1, output)


class OutputContract(unittest.TestCase):
    def test_json_output_is_machine_readable(self):
        import json

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "a.tsx")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("<p>Build faster \u2014 today</p>\n")
            code, output = run(PUNCTUATION, [tmp, "--format", "json"])

        payload = json.loads(output)
        self.assertEqual(code, 1)
        self.assertEqual(payload["tool"], "audit-punctuation")
        self.assertEqual(payload["findings"][0]["code"], "punct.em-dash")
        self.assertGreaterEqual(payload["findings"][0]["line"], 1)

    def test_missing_path_warns_without_crashing(self):
        code, _ = run(SLOP, [os.path.join(ROOT, "does-not-exist"), "--quiet"])
        self.assertEqual(code, 0)


class Documentation(unittest.TestCase):
    LANGUAGES = ("ru", "uk", "es", "zh-CN")

    def test_translations_exist_and_link_home(self):
        for code in self.LANGUAGES:
            path = os.path.join(ROOT, "docs", f"README.{code}.md")
            self.assertTrue(os.path.exists(path), path)
            with open(path, encoding="utf-8") as handle:
                head = handle.read(600)
            self.assertIn("../README.md", head)

    def test_english_readme_links_every_translation(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as handle:
            readme = handle.read()
        for code in self.LANGUAGES:
            self.assertIn(f"docs/README.{code}.md", readme)


class SkillStructure(unittest.TestCase):
    @staticmethod
    def load_validator():
        spec = importlib.util.spec_from_file_location(
            "validate_skill", os.path.join(ROOT, "tools", "validate-skill.py")
        )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module

    def test_skill_validates(self):
        module = self.load_validator()
        problems = module.validate(os.path.join(ROOT, "skills", "human-web-design"))
        self.assertEqual(problems, [])

    def test_frontmatter_is_parseable_yaml(self):
        """The installers skip a skill whose frontmatter a YAML parser rejects."""
        module = self.load_validator()
        with open(
            os.path.join(ROOT, "skills", "human-web-design", "SKILL.md"), encoding="utf-8"
        ) as handle:
            text = handle.read()
        _, problems = module.parse_frontmatter(text)
        self.assertEqual(problems, [])

        broken = "---\nname: x\ndescription: this breaks: right here\n---\n"
        _, problems = module.parse_frontmatter(broken)
        self.assertTrue(problems)

    def test_skill_owns_its_own_medicine(self):
        """Prose written in this repository follows the punctuation policy it prescribes.

        The reference files quote bad copy on purpose, so they are excluded from the
        scare quote and exclamation checks by scanning only the prose that speaks in
        the project's own voice.
        """
        code, output = run(
            PUNCTUATION,
            [
                os.path.join(ROOT, "skills", "human-web-design", "SKILL.md"),
                os.path.join(ROOT, "README.md"),
                os.path.join(ROOT, "CONTRIBUTING.md"),
                os.path.join(ROOT, "docs", "installation.md"),
                "--quiet",
            ],
        )
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    sys.exit(0 if unittest.main(exit=False).result.wasSuccessful() else 1)
