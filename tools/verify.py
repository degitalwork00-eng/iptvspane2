"""Validate the generated routes and optionally compare to the production site."""
import json, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse, unquote
from xml.etree import ElementTree as ET
import html

root=Path(__file__).resolve().parents[1]
dist=root/'dist'
cfg=json.loads((root/'site-config.json').read_text())
base=cfg['url'].rstrip('/')
stamp=str(time.time_ns())
def get(route):
    try:
        with urllib.request.urlopen(base+route+'?check='+stamp, timeout=25) as res:
            return res.status,res.read()
    except urllib.error.HTTPError as err:
        return err.code,b''

def check():
    urls=[n.text for n in ET.parse(dist/'sitemap.xml').findall('.//*/{*}loc')]
    paths={url.removeprefix(base)for url in urls}
    assert len(paths)==len(urls) and '/' in paths
    titles=set()
    descriptions=set()
    assets={'/favicon.svg','/favicon.ico','/robots.txt','/sitemap.xml'}
    assets.update('/'+p.relative_to(dist).as_posix() for p in (dist/'assets').rglob('*') if p.is_file())
    posts=0
    for path in paths:
        text=(dist/path.strip('/')/'index.html').read_text()
        assert '<link rel="canonical" href="'+base+path+'">' in text,path
        assert '<meta property="og:url" content="'+base+path+'">' in text,path
        assert text.count('<h1>')==1,path
        assert f'<meta property="og:site_name" content="{cfg["brand"]}">' in text,path
        assert text.count(f'aria-label="{cfg["brand"]}, inicio"')==2,path
        assert all(cfg["brand"] in unquote(url) for url in re.findall('href="(https://wa.me/[^"]+)"',text)),path
        titles.add(re.search('<title>(.*?)</title>',text)[1])
        descriptions.add(re.search('name="description" content="(.*?)"',text)[1])
        graph=json.loads(re.search('application/ld\\+json">(.*?)</script>',text)[1])['@graph']
        for link in re.findall('href="(/[^"]*)"',text):
            assert urlparse(link).path in paths|assets,(path,link)
        for pic in re.findall('<img [^>]+>',text):
            svg = re.search(r'src="/assets/img/(hero-streaming|pricing-plans)[.]svg"', pic)
            if svg:
                width, height = (352, 104) if svg[1] == 'hero-streaming' else (448, 88)
                assert 'alt=""' in pic and f'width="{width}"' in pic and f'height="{height}"' in pic
            else:
                for field in ['srcset','sizes','alt','width','height']:
                    assert field+'="' in pic
            assert all(a in assets for a in re.findall('(/assets/img/[^ "]+)',pic))
        if path.startswith('/blog/') and path!='/blog/':
            posts+=1
            assert '<details>' not in text and not any(o['@type']=='FAQPage'for o in graph)
        offers=[obj['offers'] for obj in graph if obj['@type']=='Product']
        if path in ('/','/precios/'):
            data=offers[0]
            assert data['highPrice']==59.99 and data['offerCount']==len(data['offers'])==7
            orders=re.findall('class="btn order" href="([^"]+)"',text)
            assert len(orders)==7
            for msg,offer in zip(orders,data['offers']):
                assert msg.startswith('https://wa.me/'+cfg['whatsapp']+'?text=')
                assert offer['price'].replace('.',',')+' €' in unquote(msg)
                assert all(s in unquote(msg) for s in offer['name'].split(' · '))
        else:assert not offers and 'class="btn order"' not in text
        if base:assert 'noindex' not in text
    assert len(descriptions)==len(titles)==len(paths)
    print(len(paths),'unique pages and metadata,',posts,'articles. Links, images, schema and offers OK.')
    if '--live' in sys.argv:
        assert base.startswith('https://')
        private=['/tools/build.py','/site-config.json','/site-config.defaults.json','/content/es.txt','/keywords.csv','/CLAUDE.md','/briefs/','/.git/config','/nonexistent-check/']
        def compare(k):
            target=dist/k.strip('/')
            if k in paths:target=target/'index.html'
            code,data=get(k)
            if k in private:return k,code,code==404
            return k,code,code==200 and data==target.read_bytes()
        with ThreadPoolExecutor(6)as pool:
            results=list(pool.map(compare,list(paths|assets)+private))
        bad=[r for r in results if not r[2]]
        print(len(paths|assets),'public files checked,',len(private),'404 checks. Mismatches:',bad)
        assert not bad
if __name__=='__main__':check()
