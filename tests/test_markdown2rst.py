import nbsphinx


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
