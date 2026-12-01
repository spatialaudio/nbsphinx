import importlib.util
import json
import sys
import types
from unittest import mock


def _install_missing_dependency_stubs():
    """Install minimal module stubs for optional test-env dependencies."""
    class _Dummy:
        template_file = 'index.rst.j2'

        def __init__(self, *args, **kwargs):
            pass

    def _ensure_module(name, attrs=None):
        if name in sys.modules:
            return sys.modules[name]
        mod = types.ModuleType(name)
        if '.' in name:
            parent_name, child = name.rsplit('.', 1)
            parent = _ensure_module(parent_name)
            setattr(parent, child, mod)
        for key, value in (attrs or {}).items():
            setattr(mod, key, value)
        sys.modules[name] = mod
        return mod

    if importlib.util.find_spec('docutils') is None:
        _ensure_module('docutils')
        _ensure_module('docutils.nodes', {'Element': _Dummy})
        _ensure_module('docutils.transforms', {'Transform': _Dummy})
        _ensure_module('docutils.frontend')
        _ensure_module('docutils.utils')
        _ensure_module('docutils.parsers')
        _ensure_module('docutils.parsers.rst', {
            'Parser': _Dummy,
            'Directive': _Dummy,
        })
        _ensure_module('docutils.parsers.rst.directives', {
            'positive_int': int,
            'nonnegative_int': int,
            'flag': object(),
            'unchanged': str,
            'unchanged_required': str,
        })

    if importlib.util.find_spec('nbconvert') is None:
        _ensure_module('nbconvert', {'RSTExporter': _Dummy})
        _ensure_module('nbconvert.utils')
        _ensure_module('nbconvert.utils.pandoc')
        _ensure_module('nbconvert.utils.version')

    if importlib.util.find_spec('nbformat') is None:
        _ensure_module('nbformat')

    if importlib.util.find_spec('sphinx') is None:
        _ensure_module('sphinx')
        _ensure_module('sphinx.addnodes')
        _ensure_module('sphinx.directives')
        _ensure_module('sphinx.directives.code')
        _ensure_module('sphinx.directives.other', {'TocTree': _Dummy})
        _ensure_module('sphinx.environment')
        _ensure_module('sphinx.environment.adapters')
        _ensure_module('sphinx.environment.adapters.toctree', {
            'TocTree': type('TocTree', (), {'resolve': lambda *a, **k: None}),
        })
        _ensure_module('sphinx.errors', {'SphinxError': Exception})
        _ensure_module('sphinx.transforms')
        _ensure_module('sphinx.transforms.post_transforms')
        _ensure_module('sphinx.transforms.post_transforms.images', {
            'BaseImageConverter': _Dummy,
        })
        _ensure_module('sphinx.util', {'copyfile': lambda *a, **k: None})
        _ensure_module('sphinx.util.fileutil')
        _ensure_module('sphinx.util.images')
        _ensure_module('sphinx.util.logging', {
            'getLogger': lambda name: _Dummy(),
        })
        _ensure_module('sphinx.util.nodes')
        _ensure_module('sphinx.util.osutil')
        _ensure_module('sphinx.util.matching', {
            'patmatch': lambda *a, **k: False,
        })
        _ensure_module('sphinx.util.display', {
            'status_iterator': lambda it, *a, **k: it,
        })

    if importlib.util.find_spec('traitlets') is None:
        _ensure_module('traitlets')
        _ensure_module('traitlets.config')


try:
    import nbsphinx
except ModuleNotFoundError:
    _install_missing_dependency_stubs()
    import nbsphinx


def _run_markdown2rst_filter(tex_source):
    ast = {
        'pandoc-api-version': [1, 22, 2],
        'meta': {},
        'blocks': [
            {
                't': 'Para',
                'c': [{'t': 'RawInline', 'c': ['tex', tex_source]}],
            },
        ],
    }

    def fake_pandoc(source, fmt, to, filter_func=None):
        filtered = json.loads(filter_func(json.dumps(ast)))
        return filtered['blocks'][0]['c'][0]['c'][1]

    with (
        mock.patch.object(
            nbsphinx.nbconvert.utils.pandoc,
            'get_pandoc_version',
            return_value='2.17.1.1',
            create=True,
        ),
        mock.patch.object(
            nbsphinx.nbconvert.utils.version,
            'check_version',
            return_value=True,
            create=True,
        ),
        mock.patch.object(nbsphinx, 'pandoc', side_effect=fake_pandoc),
    ):
        return nbsphinx.markdown2rst('ignored').strip()


def test_multiline_tex_math_indentation_stripped():
    tex = (
        '\\begin{eqnarray*}\n'
        'a &=& b, \\\\\n'
        '\\c &=& \\cases{d \\texttt{ if } e < 0 \\\\\n'
        '              f \\texttt{ if } g \\geq 0}, \\\\\n'
        'h &>& i, \\\\\n'
        'j &\\sim& k.\n'
        '\\end{eqnarray*}'
    )
    rst = _run_markdown2rst_filter(tex)
    assert rst.startswith(':nbsphinx-math:`')
    assert rst.endswith('`')
    inner = rst[len(':nbsphinx-math:`'):-1]
    lines = inner.split('\n')
    assert all(line == line.strip() and line for line in lines)
    assert 'f \\texttt{ if } g \\geq 0}, \\\\' in lines


def test_multiline_tex_math_blank_lines_removed():
    tex = (
        '\r\n'
        '  \\begin{align}\r\n'
        '    a &= b \\\\\r\n'
        '    \r\n'
        '    c &= d  \r\n'
        '  \\end{align}\r\n'
    )
    rst = _run_markdown2rst_filter(tex)
    assert rst == (
        ':nbsphinx-math:`\\begin{align}\n'
        'a &= b \\\\\n'
        'c &= d\n'
        '\\end{align}`'
    )


def test_single_line_tex_math_preserved():
    rst = _run_markdown2rst_filter('\\eqref{golden-mean}')
    assert rst == ':nbsphinx-math:`\\eqref{golden-mean}`'
