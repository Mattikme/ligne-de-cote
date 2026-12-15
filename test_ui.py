from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse
from urllib.request import urlopen
import json

parser=argparse.ArgumentParser()
parser.add_argument('--pages',action='store_true')
online=parser.parse_args().pages
url='https://mattikme.github.io/ligne-de-cote/' if online else 'http://127.0.0.1:3000/'
html=Path('index.html').read_text()
D=json.loads(html.split('const D=')[1].split(', $=')[0])
if online:
    with urlopen(url,timeout=25) as resp:
        assert resp.status==200 and resp.read()==html.encode()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=b.new_page()
    p.set_default_timeout(4000)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    if online:p.route(url,lambda r:r.fulfill(body=html,content_type='text/html; charset=utf-8'))
    for width in [1400,375]:
        p.set_viewport_size(dict(width=width,height=920))
        p.goto(url)
        print(errors)
        for tag in ['foot','pause','turf','suivi','modele']:
            p.locator('a[href="#'+tag+'"]').first.click()
            p.wait_for_function('t=>location.hash==="#"+t',arg=tag)
            p.wait_for_timeout(120)
            print(width,tag,p.inner_text('h1'),errors)
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if tag=='foot':
                assert p.locator('[data-id]').count()==len(D['matches'])
                p.click('#signals')
                assert p.locator('[data-id]').count()==sum(x['signal']!=None for x in D['matches'])
                p.click('#all')
                p.locator('[data-id]').last.click()
                p.fill('#search','XXXX')
                assert p.locator('[data-id]').count()==0
                p.fill('#search','')
            if tag=='modele':
                assert p.locator('#comparison tbody').first.locator('tr').count()==5
                p.locator('#comparison summary').click()
                assert p.locator('#comparison details tbody tr').count()==len(D['matches'])
            if tag=='pause':
                p.fill('#price','2')
                assert 'Rendement' in p.inner_text('#sim')
            if tag=='turf':
                for i in range(14):
                    p.click(f'tr[data-id="{i}"] button')
                    s=D['studies'][2][i]
                    assert p.locator('#races tbody tr').count()==(s['n'] if s else 0)
                p.click('tr[data-id="7"] button')
            if tag!='modele':
                with p.expect_download() as dl:p.click('#export')
                assert dl.value.path().stat().st_size>40
    assert not errors,errors
    print('OK',url)
