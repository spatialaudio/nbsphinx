from sphinx.application import Sphinx


def _build_html_app(tmp_path, extra_conf=''):
    src = tmp_path / 'src'
    out = tmp_path / 'out'
    doctree = tmp_path / 'doctree'
    src.mkdir()
    (src / 'conf.py').write_text(
        "extensions = ['nbsphinx']\n" + extra_conf,
        encoding='utf-8',
    )
    (src / 'index.rst').write_text('Title\n=====\n', encoding='utf-8')
    app = Sphinx(str(src), str(src), str(out), str(doctree), 'html')
    app.build()
    return app, (out / 'index.html').read_text(encoding='utf-8')


def test_default_requirejs_version_and_integrity(tmp_path):
    """Default RequireJS URL and SRI hash should use version 2.3.8."""
    app, html = _build_html_app(tmp_path)
    expected_url = (
        'https://cdnjs.cloudflare.com/ajax/libs/require.js/2.3.8/'
        'require.min.js'
    )
    expected_integrity = (
        'sha512-XRMzrhsH5As6QMkJhTSsj2xyYuLHJ5x751L3LjMX6tQ1CmeRWdBLGHBVpIlB'
        'ONEC5ZYwH2Oyrf6QCtS3eKBm+w=='
    )
    assert app.config.nbsphinx_requirejs_path == expected_url
    assert app.config.nbsphinx_requirejs_options == {
        'integrity': expected_integrity,
        'crossorigin': 'anonymous',
    }
    assert expected_url in html
    assert expected_integrity in html


def test_custom_requirejs_can_be_disabled(tmp_path):
    """Setting nbsphinx_requirejs_path to empty disables RequireJS loading."""
    app, html = _build_html_app(tmp_path, "nbsphinx_requirejs_path = ''\n")
    assert app.config.nbsphinx_requirejs_path == ''
    assert 'require.min.js' not in html
