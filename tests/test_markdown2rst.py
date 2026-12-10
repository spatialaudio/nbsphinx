import shutil

import pytest

import nbsphinx


@pytest.mark.skipif(shutil.which('pandoc') is None, reason='pandoc not found')
def test_multiline_math_indentation_is_stripped():
    rst = nbsphinx.markdown2rst(
        '\\begin{equation}\n'
        'a\n'
        '    = b\n'
        '\\end{equation}'
    )
    assert rst.strip() == (
        ':nbsphinx-math:`\\begin{equation}\na\n= b\n\\end{equation}`'
    )
