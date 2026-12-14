from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page()
 p.on('pageerror',lambda e: print(e))
 p.goto('http://127.0.0.1:3000')
 print(p.locator('#stats').inner_text())
 assert '-15,10' in p.inner_text('#net')
 for width in [1280,375]:
  p.set_viewport_size(dict(width=width,height=820))
  for i in [0,1,2]:
   p.locator('nav button').nth(i).click()
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   if i==1:
    p.locator('#range').press('Home')
    assert '-163,00' in p.inner_text('#net')
    p.locator('#range').press('ArrowRight')
    assert '-161,57' in p.inner_text('#net')
 p.on('dialog',lambda d:d.accept('3.4') if d.type=='prompt' else d.accept())
 for k in ['Sport','Turf']:
  p.select_option('#kind',k)
  p.fill('#eventName','Paris')
  p.fill('#prob','40')
  p.fill('#odds','2.1')
  p.click('.solid')
  p.get_by_text('Gagné',exact=True).click(timeout=2500)
 p.reload()
 p.locator('nav button').nth(2).click()
 print(p.inner_text('#net'))
 assert '3,50' in p.inner_text('#net')
 with p.expect_download() as dl:p.click('#export')
 print(dl.value.suggested_filename)
 assert p.locator('#comparison tr').nth(1).locator('td').nth(1).inner_text()=='0'
 p.select_option('#scope','Turf')
 assert '2,40' in p.inner_text('#comparison')
 for price in ['2.10','2.11']:
  p.select_option('#kind','Sport')
  p.fill('#eventName','Test du seuil')
  p.fill('#prob','50')
  p.fill('#odds',price)
  p.click('.solid')
  p.get_by_text('Perdu',exact=True).click()
 p.select_option('#scope','Sport')
 assert p.locator('#comparison tr').nth(1).locator('td').nth(1).inner_text()=='1'
 assert '-1,00' in p.inner_text('#comparison')
