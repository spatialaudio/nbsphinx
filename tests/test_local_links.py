"""Tests for links within a notebook (``[text](#fragment)``).

Run with ``python -m pytest tests`` (needs ``pytest`` and pandoc, e.g. via
``pypandoc-binary``).
"""
import shutil

import nbformat
import pytest
from sphinx.application import Sphinx

try:
    import pypandoc
    pypandoc.get_pandoc_path()
    have_pandoc = True
except (ImportError, OSError):
    have_pandoc = shutil.which('pandoc') is not None

pytestmark = pytest.mark.skipif(not have_pandoc, reason='pandoc is required')

MARKDOWN = """\
# Link Example

## Table of Contents <a class="anchor" id="toc"></a>

* [Manual anchor](#link)
* [Section title](#Section)

## Section <a class="anchor" id="link"></a>

([back to ToC](#toc))
"""


def build_html(tmp_path):
    nb = nbformat.v4.new_notebook()
    nb.cells.append(nbformat.v4.new_markdown_cell(MARKDOWN))
    nb.metadata['language_info'] = {'name': 'python'}
    nbformat.write(nb, tmp_path / 'link-example.ipynb')
    (tmp_path / 'conf.py').write_text(
        'extensions = ["nbsphinx"]\nnbsphinx_execute = "never"\n')
    (tmp_path / 'index.rst').write_text(
        '.. toctree::\n\n   link-example.ipynb\n')

    class Warnings:
        text = ''

        def write(self, s):
            self.text += s

        def flush(self):
            pass

    warnings = Warnings()
    app = Sphinx(
        srcdir=str(tmp_path), confdir=str(tmp_path),
        outdir=str(tmp_path / '_build'), doctreedir=str(tmp_path / '_doctrees'),
        buildername='html', warning=warnings, freshenv=True)
    app.build()
    html = (tmp_path / '_build' / 'link-example.html').read_text()
    return html, warnings.text


def test_links_to_manual_anchors_are_kept(tmp_path):
    html, warnings = build_html(tmp_path)
    assert 'undefined label' not in warnings
    assert 'href="#link"' in html
    assert 'href="#toc"' in html


def test_links_to_section_titles_still_work(tmp_path):
    html, warnings = build_html(tmp_path)
    assert '#section' not in warnings
    assert 'href="#Section"' in html
