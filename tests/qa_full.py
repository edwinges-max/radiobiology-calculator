"""End-to-end QA of the whole tool (Playwright, Chromium).

Covers: tissue library (select, manual entry, add, edit built-in incl. Tk, edit own, rename,
cancel, restore, remove, CSV import in Spanish and English Excel formats, export, template),
the four calculators against independent hand calculations, the time factor and extension
options of the gap correction, the report (screen, Word file contents, one-page PDF),
the encrypted patient database (create, wrong passphrase, save from every tab, ID-only mode,
search, Excel export contents, backup, delete, restore, lock, reload), the dose constraint
table, persistence after reload, phone width and JavaScript errors.

Run from the repository root:  python3 tests/qa_full.py
"""
import math, os, re, json, zipfile, subprocess, tempfile
from playwright.sync_api import sync_playwright
import openpyxl

APP = 'file://' + os.path.abspath('index.html')
OUT = tempfile.mkdtemp(prefix='qa_full_')
results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))


def close(a, b, tol=0.006):
    return a is not None and b is not None and abs(a - b) <= tol


# ---------- independent hand calculations ----------
bed = lambda n, d, ab: n * d * (1 + d / ab)
def hand_first(nP, dP, nA, dA, ab, m=None):
    m = nP - nA if m is None else m
    rem = bed(nP, dP, ab) - bed(nA, dA, ab)
    return ab / 2 * (math.sqrt(1 + 4 * rem / (m * ab)) - 1)
def hand_gap(R, d, ab, k, Tp=None, Tk=None, ext=0.0):
    per = d * (1 + d / ab)
    if Tp is None or Tk is None:
        return k * R / (per - k * ext)            # closed form for the legacy method
    n = 0.0                                       # fixed point for the time factor
    for _ in range(500):
        n = k * (max(0, Tp + R + n * ext - Tk) - max(0, Tp - Tk)) / per
    return n
def hand_dpf(nP, dP, nA, dA, ab):
    return (bed(nP, dP, ab) - bed(nA, dA, ab)) / (dP * (1 + dP / ab))
def first_number(text):
    m = re.search(r'exact (-?\d+(?:\.\d+)?)', text)
    return float(m.group(1)) if m else None


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(accept_downloads=True, viewport={'width': 1100, 'height': 900})
    pg = ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and 'fonts' not in m.text and 'ERR_FAILED' not in m.text and errors.append(m.text))
    pg.route('**/fonts.*/**', lambda r: r.abort())
    pg.goto(APP)
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    opts = lambda: pg.eval_on_selector_all('#tissue option', 'x => x.map(e => e.textContent)')
    def download(sel, name):
        with pg.expect_download() as d:
            pg.click(sel)
        path = os.path.join(OUT, name); d.value.save_as(path); return path

    # ===== 1. Tissue library =====
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    check('library: 18 Albireo + 2 literature entries', len([o for o in opts() if o != 'Manual entry']) == 20, len(opts()))
    pg.select_option('#tissue', label='Lung')
    check('select built-in fills α/β, k, source', pg.input_value('#ab') == '10' and pg.input_value('#k') == '0.53' and 'Albireo' in pg.input_value('#src'))
    pg.select_option('#tissue', label='NSCLC')
    check('select literature entry fills Tk in both tabs', pg.input_value('#g-tk') == '21' and pg.input_value('#b-tk') == '21')
    pg.fill('#ab', '9')
    check('manual edit of α/β detaches the tissue and clears the source', pg.input_value('#tissue') == '' and pg.input_value('#src') == '')
    # add new
    pg.fill('#n-name', 'QA Glioma'); pg.fill('#n-ab', '8'); pg.fill('#n-k', '0.2'); pg.fill('#n-tk', '25'); pg.fill('#n-src', 'QA reference A')
    pg.click('#n-add')
    check('add new tissue', 'QA Glioma' in opts() and 'Added' in pg.inner_text('#libmsg'))
    pg.fill('#n-name', 'No ref'); pg.fill('#n-ab', '5'); pg.click('#n-add')
    check('add without reference is refused', 'required' in pg.inner_text('#libmsg') and 'No ref' not in opts())
    pg.fill('#n-name', ''); pg.fill('#n-ab', '')
    # edit built-in, cancel
    pg.click('#libtable tr:has-text("Cervix carcinoma") button[data-bedit]')
    check('edit prefills the form and shows edit mode', pg.input_value('#n-ab') == '12' and pg.inner_text('#n-add') == 'Save changes' and pg.is_visible('#n-cancel'))
    check('table buttons locked while editing', pg.is_disabled('#libtable tr:has-text("Lung") button[data-bedit]') and pg.is_disabled('#lib-csv'))
    pg.fill('#n-k', '0.99'); pg.click('#n-cancel')
    check('cancel leaves the tissue unchanged', 'Cervix carcinoma (edited)' not in opts() and pg.inner_text('#n-add') == 'Add tissue' and pg.is_enabled('#libtable tr:has-text("Lung") button[data-bedit]'))
    # edit built-in with Tk, save
    pg.click('#libtable tr:has-text("Cervix carcinoma") button[data-bedit]')
    pg.fill('#n-tk', '28'); pg.fill('#n-src', 'QA local update'); pg.click('#n-add')
    check('save edit of built-in creates "(edited)" entry', 'Cervix carcinoma (edited)' in opts() and 'Cervix carcinoma' not in opts())
    pg.select_option('#tissue', label='Cervix carcinoma (edited)')
    check('edited built-in loads new Tk and source', pg.input_value('#g-tk') == '28' and pg.input_value('#src') == 'QA local update')
    # edit own entry and rename it
    pg.click('#libtable tr:has-text("QA Glioma") button[data-edit]')
    pg.fill('#n-name', 'QA Glioma v2'); pg.fill('#n-k', '0.25'); pg.click('#n-add')
    check('rename while editing replaces, no duplicate', 'QA Glioma v2' in opts() and 'QA Glioma' not in opts())
    # restore original and remove, single click
    pg.click('#libtable tr:has-text("QA local update") button[data-del]')
    check('restore original in one click', 'Cervix carcinoma' in opts() and 'Cervix carcinoma (edited)' not in opts())
    # CSV import (Spanish Excel: ; and decimal comma) with one bad row
    es = os.path.join(OUT, 'es.csv')
    open(es, 'w', encoding='utf-8').write('tissue;alpha_beta_gy;k_gy_per_day;tk_days;reference\nLung;10;0,6;21;Partridge 2011 / Ramroth 2016\nQA Breast;4;0,5;;QA ref "B"\nBad row;;0,5;;Ref\nQA Prostate;1,5;;;"Ref ; with semicolon"\n')
    pg.set_input_files('#lib-csv', es); pg.wait_for_timeout(500)
    msg = pg.inner_text('#libmsg')
    check('CSV (es) import: 3 rows in, bad row reported with line', '3 added' in msg and 'line 4' in msg, msg)
    pg.select_option('#tissue', label='Lung (edited)')
    check('CSV update of built-in Lung incl. Tk', pg.input_value('#k') == '0.6' and pg.input_value('#g-tk') == '21')
    en = os.path.join(OUT, 'en.csv')
    open(en, 'w', encoding='utf-8').write('tissue,alpha_beta_gy,k_gy_per_day,tk_days,reference\nQA Breast,4,0.52,30,Updated ref\n')
    pg.set_input_files('#lib-csv', en); pg.wait_for_timeout(500)
    pg.select_option('#tissue', label='QA Breast')
    check('CSV (en) re-import updates k and Tk', '1 updated' in pg.inner_text('#libmsg') and pg.input_value('#k') == '0.52' and pg.input_value('#g-tk') == '30')
    exp = download('#lib-exp', 'my_tissues.csv')
    txt = open(exp, encoding='utf-8-sig').read()
    check('export my tissues CSV round-trips (semicolon in reference quoted)', 'QA Glioma v2' in txt and '"Ref ; with semicolon"' in txt and 'Lung,10,0.6,21' in txt)
    tpl = open(download('#lib-tpl', 'template.csv'), encoding='utf-8-sig').read().strip()
    check('template has the five columns', tpl == 'tissue,alpha_beta_gy,k_gy_per_day,tk_days,reference', tpl)
    pg.click('#libtable tr:has-text("QA Prostate") button[data-del]')
    check('remove own tissue in one click', 'QA Prostate' not in opts())

    # ===== 2. Calculators vs hand calculations =====
    def use(ab, k):
        pg.select_option('#tissue', value=''); pg.fill('#ab', str(ab)); pg.fill('#k', '' if k is None else str(k))
    # first fractions
    pg.click('#t-first')
    for nP, dP, nA, dA, ab, m in [(30, 200, 5, 180, 10, None), (30, 200, 17, 13, 3, None), (25, 180, 3, 250, 3, None), (28, 200, 10, 300, 10, 15)]:
        use(ab, None)
        for i, v in [('f-np', nP), ('f-dp', dP), ('f-na', nA), ('f-da', dA), ('f-m', '' if m is None else m)]:
            pg.fill('#' + i, str(v))
        app = first_number(pg.inner_text('#r-first'))
        exp_d = hand_first(nP, dP / 100, nA, dA / 100, ab, m) * 100
        check(f'first fractions {nP}x{dP}, {nA}x{dA}, a/b {ab}, m {m}', close(app, round(exp_d, 1), 0.051), f'app {app} hand {exp_d:.2f}')
    pg.fill('#f-m', '')
    use(10, None); pg.fill('#f-np', '10'); pg.fill('#f-dp', '200'); pg.fill('#f-na', '10'); pg.fill('#f-da', '300')
    check('first fractions with no fractions left gives a message', 'No fractions left' in pg.inner_text('#r-first'))
    # gap
    pg.click('#t-gap')
    cases = [(21, 200, 10, 0.53, None, None, 0), (20, 267, 10, 0.132, None, None, 0), (7, 200, 10, 0.9, 46, 28, 0),
             (10, 200, 10, 0.9, 21, 28, 0), (5, 200, 10, 0.9, 21, 28, 0), (7, 200, 10, 0.9, None, None, 1.4), (7, 200, 10, 0.9, 46, 28, 1.4), (23, 200, 3, 0.075, None, None, 0)]
    for R, d, ab, k, Tp, Tk, ext in cases:
        use(ab, k)
        for i, v in [('g-r', R), ('g-d', d), ('g-tp', '' if Tp is None else Tp), ('g-tk', '' if Tk is None else Tk)]:
            pg.fill('#' + i, str(v))
        pg.set_checked('#g-ext', bool(ext))
        txt = pg.inner_text('#r-gap'); app = first_number(txt); hand = hand_gap(R, d / 100, ab, k, Tp, Tk, ext)
        shown = int(re.match(r'(\d+) fractions', txt).group(1))
        check(f'gap R{R} d{d} a/b {ab} k{k} Tp{Tp} Tk{Tk} ext{ext}', close(app, round(hand, 2), 0.011) and shown == round(hand + 1e-9), f'app {app} ({shown}) hand {hand:.3f}')
    pg.set_checked('#g-ext', False); pg.fill('#g-tp', '46'); pg.fill('#g-tk', '')
    check('gap: half-filled time factor warns', 'Enter both planned overall time and Tk' in pg.inner_text('#r-gap'))
    pg.fill('#g-tp', ''); use(10, None)
    check('gap without k refuses', 'Enter k' in pg.inner_text('#r-gap'))
    # dose per fraction change
    pg.click('#t-dpf')
    for nP, dP, nA, dA, ab in [(25, 200, 5, 300, 10), (30, 200, 10, 250, 3), (20, 250, 4, 200, 10)]:
        use(ab, None)
        for i, v in [('c-np', nP), ('c-dp', dP), ('c-na', nA), ('c-da', dA)]:
            pg.fill('#' + i, str(v))
        app = first_number(pg.inner_text('#r-dpf')); hand = hand_dpf(nP, dP / 100, nA, dA / 100, ab)
        check(f'dose per fraction change {nP}x{dP}, {nA}x{dA}, a/b {ab}', close(app, round(hand, 2), 0.011), f'app {app} hand {hand:.3f}')
    use(6, None)
    for i, v in [('c-np', 17), ('c-dp', 300), ('c-na', 29), ('c-da', 200)]:
        pg.fill('#' + i, str(v))
    check('dose per fraction change: overdose message', 'already reaches or exceeds' in pg.inner_text('#r-dpf'))
    # BED/EQD2
    pg.click('#t-bed')
    use(10, 0.9); pg.fill('#b-n', '35'); pg.fill('#b-d', '200'); pg.fill('#b-t', '46'); pg.fill('#b-tk', '28')
    t = pg.inner_text('#r-bed')
    check('BED/EQD2 RCR example: 67.80 / 56.50', '67.80' in t and '56.50' in t, t[:80])
    pg.fill('#b-t', ''); pg.fill('#b-tk', ''); pg.fill('#b-n', '5'); pg.fill('#b-d', '700'); pg.fill('#ab', '3')
    b = bed(5, 7, 3)
    check('BED/EQD2 5x7 Gy, a/b 3', f'{b / (1 + 2 / 3):.2f}' in pg.inner_text('#r-bed') and f'{b:.2f}' in pg.inner_text('#r-bed'))
    pg.fill('#b-t', '30'); pg.fill('#b-tk', '')
    check('BED/EQD2: incomplete time factor warns', 'needs T, Tk and k' in pg.inner_text('#r-bed'))
    pg.fill('#b-t', ''); pg.fill('#b-tk', '28')
    check('BED/EQD2: Tk alone (e.g. loaded from a tissue) is ignored, no error', 'EQD2' in pg.inner_text('#r-bed') and 'needs' not in pg.inner_text('#r-bed'))
    pg.fill('#b-t', '')

    # ===== 3. Report and Word =====
    for i, v in [('p-name', 'QA Patient'), ('p-id', 'QA-001'), ('p-dx', 'QA diagnosis'), ('p-appr', 'Dr. QA Approver')]:
        pg.fill('#' + i, v)
    pg.dispatch_event('#p-appr', 'change')
    pg.select_option('#tissue', label='Breast'); pg.click('#t-gap')
    for i, v in [('g-r', 20), ('g-d', 267), ('g-np', 15), ('g-na', 3), ('g-tp', ''), ('g-tk', '')]:
        pg.fill('#' + i, str(v))
    page_txt = pg.inner_text('#page')
    check('report (reference case) on screen: 8.01 Gy, 1 fraction of 2.67, total 42.72', all(s in page_txt for s in ['8.01', '2.67', '42.72', 'QA Patient', 'QA-001', 'Dr. QA Approver']))
    words = {}
    for tab in ['first', 'gap', 'dpf', 'bed']:
        pg.click('#t-' + tab)
        if tab == 'first':
            use(10, None)
            for i, v in [('f-np', 30), ('f-dp', 200), ('f-na', 5), ('f-da', 180)]: pg.fill('#' + i, str(v))
        if tab == 'gap': pg.select_option('#tissue', label='Breast')
        if tab == 'dpf':
            use(10, None)
            for i, v in [('c-np', 25), ('c-dp', 200), ('c-na', 5), ('c-da', 300)]: pg.fill('#' + i, str(v))
        if tab == 'bed':
            use(10, None); pg.fill('#b-n', '30'); pg.fill('#b-d', '200')
        path = download('#docx', f'{tab}.docx')
        z = zipfile.ZipFile(path); xml = z.read('word/document.xml').decode()
        words[tab] = xml
        check(f'Word ({tab}): valid zip, no placeholders, patient and approver present', z.testzip() is None and '§' not in xml and 'QA Patient' in xml and 'Dr. QA Approver' in xml)
    check('Word values: first 204 cGy, gap 42.72, dpf 17 more, bed EQD2 60.00',
          '2.04' in words['first'] and '42.72' in words['gap'] and '>17<' in words['dpf'] and '60.00' in words['bed'])
    pdf_out = subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', OUT, os.path.join(OUT, 'gap.docx')], capture_output=True)
    pages = subprocess.run(['pdfinfo', os.path.join(OUT, 'gap.pdf')], capture_output=True, text=True).stdout
    check('Word opens in an office suite and is one page', 'Pages:          1' in pages or re.search(r'Pages:\s+1\b', pages), pages[-60:])
    pg.emulate_media(media='print'); pg.pdf(path=os.path.join(OUT, 'print.pdf'), prefer_css_page_size=True, print_background=True); pg.emulate_media(media='screen')
    pages = subprocess.run(['pdfinfo', os.path.join(OUT, 'print.pdf')], capture_output=True, text=True).stdout
    check('Print to PDF is one letter page', re.search(r'Pages:\s+1\b', pages) and '612 x 792' in pages, pages)
    use(10, None); pg.click('#t-gap')
    check('report blocked and Word disabled when k missing', pg.is_disabled('#docx'))

    # ===== 4. Patient database =====
    pg.select_option('#tissue', label='Breast')
    pg.click('#dbsave')
    check('save while locked asks to unlock', 'Unlock' in pg.inner_text('#printmsg'))
    pg.fill('#db-pass', 'short'); pg.click('#db-unlock')
    check('short passphrase refused', '8 characters' in pg.inner_text('#dbmsg'))
    pg.fill('#db-pass', 'qa-passphrase-1'); pg.fill('#db-pass2', 'different-pass'); pg.click('#db-unlock')
    check('mismatched passphrases refused', 'do not match' in pg.inner_text('#dbmsg'))
    pg.fill('#db-pass', 'qa-passphrase-1'); pg.fill('#db-pass2', 'qa-passphrase-1'); pg.click('#db-unlock'); pg.wait_for_timeout(1500)
    check('database created and unlocked', 'unlocked' in pg.inner_text('#dbmsg'))
    saved = 0
    for tab, pid in [('gap', 'QA-001'), ('first', 'QA-002'), ('dpf', 'QA-003'), ('bed', 'QA-004')]:
        pg.click('#t-' + tab); pg.fill('#p-id', pid)
        if tab == 'first':
            use(10, None)
            for i, v in [('f-np', 30), ('f-dp', 200), ('f-na', 5), ('f-da', 180)]: pg.fill('#' + i, str(v))
        if tab == 'dpf':
            for i, v in [('c-np', 25), ('c-dp', 200), ('c-na', 5), ('c-da', 300)]: pg.fill('#' + i, str(v))
        if tab == 'bed':
            pg.fill('#b-n', '30'); pg.fill('#b-d', '200')
        pg.set_checked('#db-noname', tab == 'bed')
        pg.click('#dbsave'); pg.wait_for_timeout(700); saved += 'Saved' in pg.inner_text('#printmsg')
    check('save from all four tabs', saved == 4 and pg.locator('#dbtable tbody tr').count() == 4)
    pg.fill('#p-id', ''); pg.click('#dbsave')
    check('save without patient ID refused', 'patient ID' in pg.inner_text('#printmsg'))
    pg.fill('#db-q', 'QA-003')
    check('search by ID', pg.locator('#dbtable tbody tr').count() == 1)
    xl = download('#db-xlsx', 'filtered.xlsx')
    check('Excel export respects the search filter', openpyxl.load_workbook(xl).active.max_row == 2)
    pg.fill('#db-q', '')
    xl = download('#db-xlsx', 'all.xlsx')
    ws = openpyxl.load_workbook(xl).active; rows = list(ws.iter_rows(values_only=True))
    head = rows[0]; recs = {r[2]: dict(zip(head, r)) for r in rows[1:]}
    check('Excel: header and 4 records', len(rows) == 5 and head[:3] == ('Date', 'Patient name', 'Patient ID'))
    check('Excel: gap record has tissue, k and result', recs['QA-001']['Tissue'] == 'Breast' and recs['QA-001']['k (Gy/day)'] == 0.132 and 'Increased fractions: 1' in recs['QA-001']['Result'])
    check('Excel: ID-only mode stored no name', recs['QA-004']['Patient name'] in (None, '') and recs['QA-001']['Patient name'] == 'QA Patient')
    raw = pg.evaluate("""new Promise(ok => { const r = indexedDB.open('radiobio-db', 1); r.onsuccess = () => { const t = r.result.transaction('records').objectStore('records').getAll(); t.onsuccess = () => ok(JSON.stringify(t.result)); }; })""")
    check('stored records are encrypted (no plain name or ID)', 'QA Patient' not in raw and 'QA-001' not in raw)
    bk = download('#db-backup', 'backup.json')
    check('backup file is encrypted', 'QA Patient' not in open(bk).read() and len(json.load(open(bk))['records']) == 4)
    row = '#dbtable tbody tr:has-text("QA-002") button[data-del]'
    pg.click(row); pg.click(row); pg.wait_for_timeout(500)
    check('delete record (with confirmation)', pg.locator('#dbtable tbody tr').count() == 3)
    pg.set_input_files('#db-restore', bk); pg.wait_for_timeout(1500)
    check('restore adds back only the missing record', 'Restored 1' in pg.inner_text('#dbmsg') and pg.locator('#dbtable tbody tr').count() == 4)
    pg.click('#db-lock')
    check('lock hides the records', pg.is_hidden('#dbopen'))

    # ===== 5. Dose constraints =====
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    counts = {}
    for blk in ['Conventional', '1 fx SRS', '3 fx SBRT', '5 fx SBRT']:
        pg.click(f'#dcbar button[data-b="{blk}"]'); counts[blk] = pg.locator('#dctable tbody tr').count()
    check('dose constraints: 62 / 50 / 50 / 49 rows', list(counts.values()) == [62, 50, 50, 49], counts)
    pg.fill('#dc-q', 'spinal'); check('constraint filter (5 fx spinal cord: 3 rows)', pg.locator('#dctable tbody tr').count() == 3)

    # ===== 6. Reload: persistence and privacy =====
    pg.reload(); pg.wait_for_timeout(500); pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    check('after reload: own tissues and edits kept', 'QA Glioma v2' in opts() and 'Lung (edited)' in opts())
    check('after reload: patient fields empty, approver kept', pg.input_value('#p-name') == '' and pg.input_value('#p-id') == '' and pg.input_value('#p-appr') == 'Dr. QA Approver')
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)"); pg.fill('#db-pass', 'wrong-passphrase'); pg.click('#db-unlock'); pg.wait_for_timeout(1500)
    check('wrong passphrase refused after reload', 'Wrong passphrase' in pg.inner_text('#dbmsg'))
    pg.fill('#db-pass', 'qa-passphrase-1'); pg.click('#db-unlock'); pg.wait_for_timeout(1500)
    check('records kept after reload', pg.locator('#dbtable tbody tr').count() == 4)

    # ===== 6b. New in 1.8: equivalent schedule, sum of courses, sensitivity, custom style, About =====
    pg.click('#t-eqv'); use(10, None)
    for i, v in [('e-n', 25), ('e-d', 200), ('e-dn', 267)]: pg.fill('#' + i, str(v))
    app = first_number(pg.inner_text('#r-eqv')); hand = bed(25, 2, 10) / (2.67 * (1 + 2.67 / 10))
    check('equivalent schedule 25x2 Gy -> 2.67 Gy', close(app, round(hand, 2), 0.011), f'app {app} hand {hand:.3f}')
    pg.click('#t-sum'); use(3, None)
    for i, v in [('s1-n', 25), ('s1-d', 200), ('s2-n', 5), ('s2-d', 400), ('s3-n', ''), ('s3-d', ''), ('s-lim', 70)]: pg.fill('#' + i, str(v))
    e2 = lambda n, d, ab: n * d * (d + ab) / (2 + ab); tot = e2(25, 2, 3) + e2(5, 4, 3)
    t = pg.inner_text('#r-sum')
    check('sum of courses, a/b 3: cumulative EQD2 and limit flag', f'{tot:.2f}' in t and ('above' in t) == (tot > 70), f'{tot:.2f} | {t[:60]}')
    pg.fill('#s3-n', '3'); pg.fill('#s3-d', '300'); tot3 = tot + e2(3, 3, 3)
    check('sum of courses with a third course', f'{tot3:.2f}' in pg.inner_text('#r-sum'))
    sen = re.search(r'Sensitivity, α/β ([\d.]+) to ([\d.]+) Gy \(±20 %\): ([\d.]+) to ([\d.]+)', pg.inner_text('#r-sum'))
    lo = min(e2(25, 2, 2.4) + e2(5, 4, 2.4) + e2(3, 3, 2.4), e2(25, 2, 3.6) + e2(5, 4, 3.6) + e2(3, 3, 3.6))
    check('sensitivity line (a/b ±20 %) is correct', sen and sen.group(1) == '2.4' and sen.group(2) == '3.6' and close(float(sen.group(3)), round(lo, 2), 0.011), sen.group(0) if sen else 'none')
    for tab in ['eqv', 'sum']:
        pg.click('#t-' + tab); path = download('#docx', f'{tab}.docx'); xml = zipfile.ZipFile(path).read('word/document.xml').decode()
        check(f'Word ({tab}) generated without placeholders', '§' not in xml and 'Analysis' in xml)
    pg.click('#rs-open')
    for i, v in [('rs-inst', 'QA Cancer Centre'), ('rs-dept', 'Medical Physics'), ('rs-addr', 'qa@example.org'), ('rs-sig3', 'Radiation Oncologist')]: pg.fill('#' + i, v)
    logo = os.path.join(OUT, 'logo.png')
    from PIL import Image
    Image.new('RGB', (300, 120), '#1d6f42').save(logo)
    pg.set_input_files('#rs-logo', logo); pg.wait_for_timeout(500); pg.select_option('#rs-style', 'custom'); pg.click('#t-gap'); pg.select_option('#tissue', label='Breast')
    for i, v in [('g-r', 20), ('g-d', 267), ('g-np', 15), ('g-na', 3), ('g-tp', ''), ('g-tk', '')]: pg.fill('#' + i, str(v))
    t = pg.inner_text('#page')
    check('custom style on screen: institution, logo, results, no department artwork', 'QA Cancer Centre' in t and '42.72' in t and pg.locator('#page img.corner').count() == 0 and pg.locator('#page img').count() == 1)
    path = download('#docx', 'custom.docx'); z = zipfile.ZipFile(path); xml = z.read('word/document.xml').decode()
    check('custom Word: valid, logo embedded, institution and results', z.testzip() is None and 'word/media/logo.png' in z.namelist() and 'QA Cancer Centre' in xml and '42.72' in xml)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', OUT, path], capture_output=True)
    check('custom Word opens and is one page', re.search(r'Pages:\s+1\b', subprocess.run(['pdfinfo', os.path.join(OUT, 'custom.pdf')], capture_output=True, text=True).stdout))
    st = download('#rs-export', 'style.json')
    pg.click('#rs-reset'); check('reset custom style clears fields', pg.input_value('#rs-inst') == '')
    pg.set_input_files('#rs-import', st); pg.wait_for_timeout(400)
    check('import style restores fields and logo', pg.input_value('#rs-inst') == 'QA Cancer Centre' and pg.locator('#rs-logoprev img').count() == 1)
    pg.select_option('#rs-style', 'default')
    check('switch back to default style restores department layout', pg.locator('#page img.corner').count() == 1)
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)"); check('About shows version and author', 'version 1.8' in pg.inner_text('#about') and 'Edwin Ges Suárez' in pg.inner_text('#about'))

    # ===== 6c. Layout and wording =====
    pg.click('#t-gap'); pg.select_option('#tissue', label='Head and neck SCC')
    for i, v in [('g-r', 5), ('g-d', 200), ('g-np', 25), ('g-na', 10), ('g-tp', 21), ('g-tk', 28)]: pg.fill('#' + i, str(v))
    t = pg.inner_text('#page')
    check('report with 0 extra fractions does not say more fractions are needed', 'add more fractions' not in t and 'no additional fractions are needed' in t, t[-300:])
    pg.fill('#g-tp', ''); pg.fill('#g-tk', '')
    pg2 = ctx.new_page(); pg2.route('**/fonts.*/**', lambda r: r.abort()); pg2.goto(APP)
    st = pg2.evaluate("[...document.querySelectorAll('details.fold')].map(d => d.id + ':' + d.open)")
    check('on load only Calculations is open; tissue parameters always visible', st[0] == 'calcfold:true' and all(x.endswith(':false') for x in st[1:]) and pg2.is_visible('#ab'), st)
    col = pg2.evaluate("getComputedStyle(document.querySelector('details.fold>summary'), '::before').color")
    check('fold arrows are green', col == 'rgb(30, 158, 74)', col)
    pg2.close()

    # ===== 7. Phone width =====
    pg.set_viewport_size({'width': 360, 'height': 800}); pg.wait_for_timeout(300)
    check('no horizontal overflow at 360 px', pg.evaluate('document.documentElement.scrollWidth') <= 362)
    check('no JavaScript errors', not errors, errors[:3])
    br.close()

ok = sum(r[1] for r in results)
for name, passed, detail in results:
    print(('PASS ' if passed else 'FAIL ') + name + ('' if passed else f'   [{detail}]'))
print(f'\n{ok}/{len(results)} checks passed')
raise SystemExit(0 if ok == len(results) else 1)
