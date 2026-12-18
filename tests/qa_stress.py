"""Stress / robustness QA: tries to break every feature with bad, extreme and hostile input.

For every case it checks that the page shows no JavaScript error, never prints NaN, Infinity,
undefined or null, never runs injected HTML/script, and stays usable afterwards.

Run from the repository root:  python3 tests/qa_stress.py
"""
import os, re, json, time, zipfile, tempfile
from playwright.sync_api import sync_playwright

APP = 'file://' + os.path.abspath('index.html')
OUT = tempfile.mkdtemp(prefix='qa_stress_')
results = []
BAD = re.compile(r'\b(NaN|Infinity|undefined|null)\b')
XSS = '<img src=x onerror="window.__pwned=1">"\'<b>x</b>&amp;'


def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(accept_downloads=True)
    pg = ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: (errors.append('dialog: ' + d.message), d.dismiss()))
    pg.route('**/fonts.*/**', lambda r: r.abort())
    pg.goto(APP)
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    TABS = ['first', 'gap', 'dpf', 'bed', 'eqv', 'sum']

    def clean(where):
        txt = pg.inner_text('main') + pg.inner_text('#page')
        m = BAD.search(txt)
        return not m, (m.group(0) + ' in ' + where) if m else ''

    def fill(pairs):
        # Works on hidden tabs too: set the value and fire the same input event the page listens to.
        pg.evaluate('''pairs => { for (const [i, v] of pairs){ const e = document.getElementById(i); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); } }''', [[i, str(v)] for i, v in pairs])

    def ok_after(name):
        good, why = clean(name)
        check(name, good and not errors and not pg.evaluate('window.__pwned || 0'), why or (errors[-1] if errors else ''))
        errors.clear()

    # ===== 1. Numeric fields: every field with hostile values =====
    numeric = {
        'first': ['f-np', 'f-dp', 'f-na', 'f-da', 'f-m'], 'gap': ['g-r', 'g-d', 'g-np', 'g-na', 'g-tp', 'g-tk'],
        'dpf': ['c-np', 'c-dp', 'c-na', 'c-da'], 'bed': ['b-n', 'b-d', 'b-t', 'b-tk'], 'eqv': ['e-n', 'e-d', 'e-dn'], 'sum': ['s1-n', 's1-d', 's2-n', 's2-d', 's3-n', 's3-d', 's-lim'],
    }
    values = ['0', '-5', '', '1e308', '0.0000001', '99999999', '2.5', '-0']
    for abv in ['10', '0', '-3', '0.0001', '1e6', '']:
        for kv in ['0.9', '0', '-1', '']:
            pg.fill('#ab', abv); pg.fill('#k', kv)
            for tab in TABS:
                pg.click('#t-' + tab)
                for field in numeric[tab]:
                    keep = pg.input_value('#' + field)
                    for v in values:
                        pg.fill('#' + field, v)
                    pg.fill('#' + field, keep)
            ok_after(f'all numeric fields, α/β={abv!r}, k={kv!r}')
    pg.fill('#ab', '10'); pg.fill('#k', '0.9')

    # ===== 2. Specific edge cases =====
    pg.click('#t-first'); fill([('f-np', 30), ('f-dp', 200), ('f-na', 40), ('f-da', 200), ('f-m', '')])
    check('first: more fractions delivered than prescribed handled', 'No fractions left' in pg.inner_text('#r-first') or 'exceed' in pg.inner_text('#r-first')); ok_after('first: delivered > prescribed')
    fill([('f-np', 30), ('f-dp', 200), ('f-na', 5), ('f-da', 180), ('f-m', 0)]); ok_after('first: m = 0')
    fill([('f-m', 1)]); check('first: m = 1 gives one big fraction', re.search(r'\d+ cGy', pg.inner_text('#r-first'))); ok_after('first: m = 1')
    pg.click('#t-gap'); fill([('g-r', 0), ('g-d', 200), ('g-tp', ''), ('g-tk', '')])
    check('gap: R = 0 gives 0 fractions', pg.inner_text('#r-gap').startswith('0 fractions')); ok_after('gap: R = 0')
    pg.fill('#k', '5'); pg.check('#g-ext'); fill([('g-r', 7)])
    check('gap: extension that can never converge is reported', 'more repopulation than it recovers' in pg.inner_text('#r-gap')); ok_after('gap: divergent extension')
    pg.uncheck('#g-ext'); pg.fill('#k', '0.9'); fill([('g-tp', 100), ('g-tk', 0), ('g-r', 365)]); ok_after('gap: one-year gap')
    fill([('g-tp', 0), ('g-tk', 1000), ('g-r', 30)])
    check('gap: Tk beyond treatment end gives 0', pg.inner_text('#r-gap').startswith('0 fractions')); ok_after('gap: Tk far away')
    fill([('g-tp', ''), ('g-tk', '')])
    pg.click('#t-dpf'); fill([('c-np', 25), ('c-dp', 200), ('c-na', 25), ('c-da', 200)])
    check('dpf: everything delivered says no more fractions', 'already reaches' in pg.inner_text('#r-dpf')); ok_after('dpf: complete')
    pg.click('#t-bed'); fill([('b-n', 1), ('b-d', 2400), ('b-t', 5), ('b-tk', 28)]); ok_after('bed: single 24 Gy fraction, T < Tk')
    fill([('b-t', ''), ('b-tk', '')])
    pg.click('#t-eqv'); fill([('e-n', 25), ('e-d', 200), ('e-dn', 0.01)]); ok_after('eqv: tiny new dose per fraction')
    fill([('e-dn', 267)])
    pg.click('#t-sum'); fill([('s1-n', ''), ('s1-d', ''), ('s2-n', ''), ('s2-d', ''), ('s3-n', 3), ('s3-d', 300), ('s-lim', 0)])
    check('sum: only course 3 filled still works', 'cumulative EQD2' in pg.inner_text('#r-sum')); ok_after('sum: only third course, limit 0')
    fill([('s3-n', ''), ('s3-d', '')]); check('sum: no course asks for one', 'at least one course' in pg.inner_text('#r-sum')); ok_after('sum: empty')
    fill([('s1-n', 25), ('s1-d', 200), ('s2-n', 5), ('s2-d', 400), ('s-lim', '')])

    # ===== 3. Hostile text in every text field =====
    pg.fill('#src', XSS)
    for i in ['p-name', 'p-id', 'p-dx', 'p-appr']:
        pg.fill('#' + i, XSS)
    fill([('f-np', 30), ('f-dp', 200), ('f-na', 5), ('f-da', 180), ('f-m', ''), ('g-r', 7), ('g-d', 200), ('g-np', 25), ('g-na', 10), ('g-tp', ''), ('g-tk', ''),
          ('c-np', 25), ('c-dp', 200), ('c-na', 5), ('c-da', 300), ('b-n', 30), ('b-d', 200), ('b-t', ''), ('b-tk', ''), ('e-n', 25), ('e-d', 200), ('e-dn', 267)])
    for tab in TABS:
        pg.click('#t-' + tab)
        if pg.is_disabled('#docx'):
            check(f'Word ({tab}) available with valid input', False, pg.inner_text('#page')[:120]); continue
        with pg.expect_download() as d:
            pg.click('#docx')
        path = os.path.join(OUT, f'xss_{tab}.docx'); d.value.save_as(path)
        xml = zipfile.ZipFile(path).read('word/document.xml').decode()
        check(f'Word ({tab}) with hostile text is valid XML-escaped', '<img src=x' not in xml and '&lt;img' in xml)
    ok_after('hostile text in report fields, all tabs')
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    pg.fill('#n-name', XSS); pg.fill('#n-ab', '5'); pg.fill('#n-src', XSS); pg.click('#n-add')
    pg.select_option('#tissue', index=len(pg.eval_on_selector_all('#tissue option', 'x => x')) - 1)
    ok_after('hostile tissue name and reference')
    pg.fill('#n-name', 'X' * 5000); pg.fill('#n-ab', '5'); pg.fill('#n-src', 'long'); pg.click('#n-add'); ok_after('5000-character tissue name')
    pg.fill('#n-name', 'Pulmón ñ 肺 🫁'); pg.fill('#n-ab', '10'); pg.fill('#n-src', 'Unicode test'); pg.click('#n-add')
    check('unicode tissue name saved', any('肺' in o for o in pg.eval_on_selector_all('#tissue option', 'x => x.map(e => e.textContent)'))); ok_after('unicode tissue')

    # ===== 4. CSV import: malformed files =====
    def imp(name, text, enc='utf-8'):
        path = os.path.join(OUT, name); open(path, 'w', encoding=enc).write(text) if isinstance(text, str) else open(path, 'wb').write(text)
        pg.set_input_files('#lib-csv', path); pg.wait_for_timeout(300); return pg.inner_text('#libmsg')
    check('CSV: empty file', 'empty' in imp('e.csv', ''))
    check('CSV: wrong header refused', 'Header' in imp('h.csv', 'name,ab\nLung,10\n'))
    check('CSV: binary file refused without crash', 'Header' in imp('b.csv', bytes(range(256)) * 20) or 'empty' in pg.inner_text('#libmsg'))
    m = imp('q.csv', 'tissue,alpha_beta_gy,k_gy_per_day,tk_days,reference\n"Unclosed quote,10,0.5,,ref\nOK,5,,,r\n')
    check('CSV: unbalanced quote does not crash', 'Imported' in m or 'Skipped' in m or 'Header' in m, m)
    m = imp('n.csv', 'tissue,alpha_beta_gy,k_gy_per_day,tk_days,reference\nA,abc,0.5,,r\nB,10,-1,,r\nC,10,0.5,-3,r\nD,10,0.5,10,\n')
    check('CSV: text, negative k, negative Tk and missing reference all rejected', '0 added' in m and m.count('line') == 4, m)
    big = 'tissue,alpha_beta_gy,k_gy_per_day,tk_days,reference\n' + ''.join(f'Bulk {i},{1 + i % 20},{(i % 9) / 10},{i % 40},Ref {i}\n' for i in range(1000))
    t0 = time.time(); m = imp('big.csv', big); dt = time.time() - t0
    check('CSV: 1000 rows imported in under 5 s', '1000 added' in m and dt < 5, f'{m[:40]} {dt:.1f}s')
    m = imp('bom.csv', '\ufefftissue;alpha_beta_gy;k_gy_per_day;tk_days;reference\r\nBOM test;3,5;0,1;;r\r\n')
    check('CSV: Excel BOM and CRLF accepted', '1 added' in m, m)
    ok_after('CSV malformed files')
    t0 = time.time(); pg.select_option('#tissue', label='Bulk 999'); dt = time.time() - t0
    check('selecting a tissue with 1000+ in the library stays fast', dt < 2 and pg.input_value('#ab') == '20', f'{dt:.2f}s')

    # ===== 5. Logo and style import abuse =====
    pg.click('#rs-open')
    junk = os.path.join(OUT, 'notimage.png'); open(junk, 'wb').write(b'not an image at all')
    pg.set_input_files('#rs-logo', junk); pg.wait_for_timeout(400)
    check('non-image logo refused with message', 'could not be read' in pg.inner_text('#rsmsg'))
    from PIL import Image
    huge = os.path.join(OUT, 'huge.png'); Image.new('RGB', (6000, 3000), '#336699').save(huge)
    pg.set_input_files('#rs-logo', huge); pg.wait_for_timeout(1500)
    size = pg.evaluate("(localStorage.getItem('radiobio.reportstyle.v1') || '').length")
    check('6000 px logo is downscaled before saving', 0 < size < 400000, size)
    for name, txt in [('bad.json', '{not json'), ('other.json', json.dumps({'type': 'something'}))]:
        path = os.path.join(OUT, name); open(path, 'w').write(txt)
        pg.set_input_files('#rs-import', path); pg.wait_for_timeout(300)
        check(f'style import rejects {name}', 'not a report style' in pg.inner_text('#rsmsg'))
    pg.fill('#rs-inst', XSS); pg.select_option('#rs-style', 'custom'); pg.click('#t-gap'); fill([('ab', 10), ('k', 0.9)]); ok_after('custom style with hostile institution text')
    with pg.expect_download() as d:
        pg.click('#docx')
    path = os.path.join(OUT, 'custom_xss.docx'); d.value.save_as(path)
    check('custom Word with hostile text and huge logo is valid', zipfile.ZipFile(path).testzip() is None)
    pg.select_option('#rs-style', 'default')

    # ===== 6. Database abuse =====
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    pg.fill('#db-pass', 'stress-pass-1'); pg.fill('#db-pass2', 'stress-pass-1'); pg.click('#db-unlock'); pg.wait_for_timeout(1500)
    pg.fill('#p-id', 'S-0'); pg.fill('#ab', '10'); pg.fill('#k', '0.9'); pg.click('#t-bed'); fill([('b-n', 30), ('b-d', 200)])
    t0 = time.time()
    for i in range(150):
        pg.fill('#p-id', f'S-{i}'); pg.click('#dbsave')
    try: pg.wait_for_function("document.querySelectorAll('#dbtable tbody tr').length >= 150", timeout=30000)
    except Exception: pass
    dt = time.time() - t0
    check('150 records saved and listed', pg.locator('#dbtable tbody tr').count() == 150, f'{dt:.1f}s rows={pg.locator("#dbtable tbody tr").count()} msg={pg.inner_text("#printmsg")!r} db={pg.inner_text("#dbmsg")!r}')
    pg.fill('#db-q', XSS); ok_after('hostile search text in database')
    pg.fill('#db-q', '')
    import openpyxl
    try:
        with pg.expect_download(timeout=8000) as d:
            pg.click('#db-xlsx')
        path = os.path.join(OUT, 'many.xlsx'); d.value.save_as(path)
        check('Excel with 150 records and hostile text opens', openpyxl.load_workbook(path).active.max_row == 151)
    except Exception as ex:
        check('Excel with 150 records and hostile text opens', False, pg.inner_text('#dbmsg'))
    for name, txt in [('g.json', 'garbage'), ('w.json', json.dumps({'app': 'radiobiology-calculator', 'meta': {'salt': 'AAAA', 'check': {'iv': 'AAAA', 'ct': 'AAAA'}}, 'records': []}))]:
        path = os.path.join(OUT, name); open(path, 'w').write(txt)
        pg.set_input_files('#db-restore', path); pg.wait_for_timeout(800)
        check(f'restore rejects {name} without losing records', ('Could not restore' in pg.inner_text('#dbmsg') or 'different passphrase' in pg.inner_text('#dbmsg')) and pg.locator('#dbtable tbody tr').count() == 150, pg.inner_text('#dbmsg'))
    ok_after('database abuse')

    # ===== 7. Rapid use and interrupted edits =====
    for _ in range(40):
        for tab in TABS:
            pg.click('#t-' + tab)
    ok_after('240 rapid tab switches')
    pg.click('#libtable tr:has-text("Breast") button[data-bedit]'); pg.fill('#n-k', '9')
    pg.reload(); pg.wait_for_timeout(400); pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    check('reload in the middle of an edit leaves the tissue unchanged', 'Breast (edited)' not in pg.eval_on_selector_all('#tissue option', 'x => x.map(e => e.textContent)'))
    ok_after('reload during edit')

    # ===== 8. Storage blocked (private mode, strict browser) =====
    ctx2 = br.new_context(); pg2 = ctx2.new_page(); errs2 = []
    pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.add_init_script("Object.defineProperty(window, 'localStorage', {get(){ throw new Error('blocked'); }});")
    pg2.route('**/fonts.*/**', lambda r: r.abort()); pg2.goto(APP)
    pg2.fill('#ab', '10'); pg2.click('#t-gap'); pg2.fill('#k', '0.9')
    check('app still calculates with storage blocked', 'fractions' in pg2.inner_text('#r-gap') and not errs2, errs2[:1])
    ctx2.close()

    # ===== 9. Phone =====
    pg.set_viewport_size({'width': 320, 'height': 640}); pg.wait_for_timeout(300)
    check('no horizontal overflow at 320 px', pg.evaluate('document.documentElement.scrollWidth') <= 322, pg.evaluate('document.documentElement.scrollWidth'))
    br.close()

ok = sum(r[1] for r in results)
for name, passed, detail in results:
    print(('PASS ' if passed else 'FAIL ') + name + ('' if passed else f'   [{detail}]'))
print(f'\n{ok}/{len(results)} checks passed')
raise SystemExit(0 if ok == len(results) else 1)
