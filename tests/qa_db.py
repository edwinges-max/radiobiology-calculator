import json, openpyxl
from playwright.sync_api import sync_playwright
R={}
with sync_playwright() as p:
  b=p.chromium.launch(); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page(); errs=[]
  pg.on('pageerror',lambda x:errs.append(str(x)))
  pg.route('**/fonts.*/**',lambda r:r.abort()); pg.goto('file://" + __import__("os").path.abspath("index.html") + "')
  # time-factor gap: RCR example (k 0.9, Tp 46, Tk 28, R 7) -> lost 6.3, n 2.625
  pg.select_option('#tissue',label='Head and neck SCC'); pg.click('#t-gap')
  pg.fill('#g-r','7'); pg.fill('#g-d','200'); pg.fill('#g-tp','46')
  R['tk_prefilled']=pg.input_value('#g-tk'); R['gap_rcr']=pg.inner_text('#r-gap').replace('\n',' | ')[:150]
  pg.fill('#g-tp','21'); pg.fill('#g-r','5'); R['gap_beforeTk']=pg.inner_text('#r-gap').replace('\n',' | ')[:170]
  pg.fill('#g-tp',''); pg.fill('#g-r','7'); pg.check('#g-ext'); R['gap_ext']=pg.inner_text('#r-gap').replace('\n',' | ')[:150]; pg.uncheck('#g-ext')
  # database
  for i,v in [('p-name','DB Patient'),('p-id','DB-001'),('p-dx','Ca H&N')]: pg.fill('#'+i,v)
  pg.click('#dbsave'); R['save_locked']=pg.inner_text('#printmsg')
  pg.fill('#db-pass','short'); pg.click('#db-unlock'); R['short']=pg.inner_text('#dbmsg')
  pg.fill('#db-pass','test-passphrase'); pg.fill('#db-pass2','test-passphrase'); pg.click('#db-unlock'); pg.wait_for_timeout(1500); R['create']=pg.inner_text('#dbmsg')
  pg.click('#dbsave'); pg.wait_for_timeout(800); R['save1']=pg.inner_text('#printmsg')
  pg.click('#t-first'); pg.check('#db-noname'); pg.fill('#p-id','DB-002'); pg.click('#dbsave'); pg.wait_for_timeout(800)
  R['table']=pg.inner_text('#dbtable').replace('\n',' | ')[:300]
  with pg.expect_download() as d: pg.click('#db-xlsx')
  d.value.save_as('out/db.xlsx')
  with pg.expect_download() as d: pg.click('#db-backup')
  d.value.save_as('out/backup.json')
  # stored data is encrypted?
  R['raw_has_name']=pg.evaluate("""new Promise(ok=>{const r=indexedDB.open('radiobio-db',1);r.onsuccess=()=>{const t=r.result.transaction('records').objectStore('records').getAll();t.onsuccess=()=>ok(JSON.stringify(t.result).includes('DB Patient'))}})""")
  # lock, wrong pass, reload persistence
  pg.click('#db-lock'); pg.reload(); pg.wait_for_timeout(500); pg.click('#dbfold summary')
  pg.fill('#db-pass','wrong-passphrase'); pg.click('#db-unlock'); pg.wait_for_timeout(1500); R['wrong']=pg.inner_text('#dbmsg')
  pg.fill('#db-pass','test-passphrase'); pg.click('#db-unlock'); pg.wait_for_timeout(1500); R['after_reload_rows']=pg.locator('#dbtable tbody tr').count()
  # delete with confirm, then restore from backup
  pg.click('#dbtable button[data-del]'); pg.click('#dbtable button[data-del]'); pg.wait_for_timeout(500); R['after_delete']=pg.locator('#dbtable tbody tr').count()
  pg.set_input_files('#db-restore','out/backup.json'); pg.wait_for_timeout(1500); R['restore']=pg.inner_text('#dbmsg'); R['after_restore']=pg.locator('#dbtable tbody tr').count()
  pg.emulate_media(media='print'); pg.pdf(path='out/print2.pdf',prefer_css_page_size=True,print_background=True)
  R['errors']=errs; b.close()
for k,v in R.items(): print(k,'=>',v)
wb=openpyxl.load_workbook('out/db.xlsx'); ws=wb.active
for row in ws.iter_rows(values_only=True): print('XLSX',[str(c)[:28] if c is not None else '' for c in row])
bk=json.load(open('out/backup.json')); print('backup plaintext?', 'DB Patient' in json.dumps(bk), len(bk['records']))
