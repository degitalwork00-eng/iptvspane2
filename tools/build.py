"""Build the static Spanish website with Python 3.10+ and the standard library."""
from pathlib import Path
from html import escape as e
from urllib.parse import quote
from collections import defaultdict
import os, json, shutil, re

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
def read(path):
    return Path(path).read_text(encoding="utf8")
def load(path):
    return json.loads(read(path))
def write(path, value):
    path=Path(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(value,encoding="utf8")

if not Path('site-config.json').exists():
    shutil.copy('site-config.defaults.json','site-config.json')
C=load('site-config.json')
brand=C['brand']
base=C['url'].rstrip('/')
assert not base or re.fullmatch(r'https://[a-z0-9.-]+',base)
plans=C["plans"]
price='/precios/'
trial='/prueba-iptv-gratis/'
setup='/instalacion/'
apps='/aplicaciones/'
channels='/canales/'
guides='/guias/'
blog='/blog/'
helpurl='/preguntas-frecuentes/'
devices='/dispositivos/'
refund='/reembolsos/'
icons=load('tools/icons.json')
imgs=load('content/images.json')
alt=load('content/alt.json')
usage=defaultdict(set)
pages={p['path']:p for p in load('content/pages.json')}
for source in re.split('^@ ',read('content/es.txt'),flags=re.M)[1:]:
    first,desc,*lines=source.strip().splitlines()
    url,h1,img=first.split('|')
    p=pages.setdefault(url,dict(questions=[],title=h1,focus=h1))
    answers=[l[2:] for l in lines if l.startswith('? ')]
    assert len(answers)==len(p['questions']),url
    p.update(h1=h1,img=img,desc=desc,lines=[l for l in lines if l and not l.startswith('? ')],faq=list(zip(p['questions'],answers)))
assert all(p.get('h1') for p in pages.values())
legal=[k for k in pages if not pages[k]['questions'] and not k.startswith(blog)]
posts=[k for k in pages if k.startswith(blog) and k!=blog]
assert len(posts)==2 and len(legal)==4
def group(prefix):
    return [k for k in pages if k.startswith(prefix) and k!=prefix]
def ico(name,size=20):
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{icons[name]}</svg>'
wa='''<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M12 1a11 11 0 0 0-9.6 16.4L1 23l5.8-1.5A11 11 0 1 0 12 1Zm0 2a9 9 0 0 0-7.45 14L3.8 20.2l3.35-.86A9 9 0 1 0 12 3Zm-4.1 4c.35-.1.95-.1 1.12.26l1.1 2.5c.11.29-.26.76-.83 1.44-.18.21-.15.42-.03.62.67 1.15 1.86 2.23 3.35 2.87.29.12.52.16.73-.1l1.1-1.35c.16-.18.41-.2.63-.1l2.4 1.14c.39.21.24.87.16 1.25-.24 1.08-1.65 1.87-2.78 1.83-2.16-.08-5.14-1.82-6.85-3.99-1.32-1.67-2.76-4.63-.1-6.37Z"/></svg>'''
word, _, region = brand.partition(' ')
mark=read('favicon.svg').strip().replace('<svg ','<svg aria-hidden="true" ')
logo=f'<a class="logo" href="/" aria-label="{e(brand)}, inicio">{mark}<span>{e(word)} <b>{e(region)}</b></span></a>'
def wa_url(msg):
    return 'https://wa.me/'+C['whatsapp']+'?text='+quote(msg,safe='')
def contact(text='WhatsApp',cls='ghost'):
    return f'<button class="btn {cls}" data-wa>{wa}<span>{text}</span></button>'
def trial_btn(text='Probar gratis 24 h'):
    return f'<a class="btn primary trial" href="{wa_url("Hola, me gustaría probar "+brand+" gratis durante 24 horas. Mi dispositivo es ")}" rel="noopener" target="_blank">{ico("play",18)}{text}</a>'
def link(url,txt,cls='more',symbol='arrow-right'):
    return f'<a class="{cls}" href="{url}">{e(txt)}{ico(symbol,18) if symbol else ""}</a>'
def srcset(n):
    return ', '.join(f'/assets/img/{n}-{s}.webp {s}w' for s in imgs[n]['widths'])
def photo(n,label,cls='',sizes='(max-width: 720px) 100vw, 46vw',hero=False):
    usage[n].add(current)
    if hero and n=='futbol':
        sizes='100vw'
        usage['movil'].add(current)
        mobile=f'<source media="(max-width:700px)" srcset="{srcset("movil")}" sizes="100vw">'
    else: mobile=''
    mode='loading="eager" fetchpriority="high"' if hero else 'loading="lazy"'
    i=imgs[n]
    return f'<picture class="{cls}">{mobile}<img {mode} src="/assets/img/{n}-{i["w"]}.webp" srcset="{srcset(n)}" sizes="{sizes}" width="{i["w"]}" height="{i["h"]}" alt="{e(label)} · {alt[n]}"></picture>'
def header():
    nav=[('/','Inicio'),(price,'Precios'),(channels,'Canales'),(setup,'Instalación'),(guides,'Guías'),(blog,'Blog')]
    def navlink(path,name):
        sel=' aria-current="page"' if current==path or path!='/' and current.startswith(path) else ''
        return f'<a href="{path}"{sel}>{name}</a>'
    items=''.join(navlink(*i)for i in nav)
    return f'''<a href="#main" class="skip">Ir al contenido</a><header><div class="wrap top">{logo}
    <nav id="nav" aria-label="Principal">{items}<a class="onlysmall" href="{helpurl}">Ayuda</a></nav>
    <div class="navright"><span class="lang" lang="es"><i class="flag"></i>ES</span>{contact("WhatsApp","wachat")}<button id="menu" aria-expanded="false" aria-controls="nav" aria-label="Menú">{ico("menu",26)}{ico("x",26)}</button></div></div></header>'''
def money(cents):
    return f'{cents/100:.2f}'.replace('.',',')+' €'
def duration(m):
    return m+(' mes' if m=='1' else ' meses')
def monthly(m,p):
    return money(round(p/int(m)))
def card(plan,m,cost):
    tier=plan['name']
    facts=[f'Más de {C["channels"]} canales',f'Más de {C["titles"]} películas y series','Calidad '+plan['quality'],'Tecnología anticortes',f'{C["uptime"]} % de disponibilidad',f'{C["screens"]} pantalla','Soporte por WhatsApp 24/7']
    lst=''.join(f'<li>{ico("check",17)}{t}</li>' for t in facts)
    title=duration(m)
    url=wa_url(f'Hola, quiero contratar el plan {tier} de {brand} por {title} ({money(cost)} en total).')
    badge='<span class="badge">Mejor precio</span>' if tier=='Premium' and m=='12' else ''
    pay=''.join(f'<span class="pay{i}">{name}</span>'for i,name in enumerate(C["payments"]))
    return f'''<article class="plan glass {"best" if badge else ""} {"selected" if m=="12" else ""}" data-m="{m}">{badge}
    <h3><small>{tier}</small>{title}</h3><strong>{money(cost)}</strong><div class="per">{monthly(m,cost)}/mes</div>
    <ul>{lst}</ul><a class="btn order" href="{url}" target="_blank" rel="noopener" aria-label="Pedir {tier} de {title} por WhatsApp">{wa}Contratar</a>
    <div class="payments">{pay}</div></article>'''
def pricing(home):
    tables=''
    for i,plan in enumerate(plans):
        pills=''.join(f'<button style="--delay:{idx*.7}s" aria-pressed="{str(m=="12").lower()}" data-duration="{m}">{duration(m)}<small>{monthly(m,v)}/mes</small></button>'for idx,(m,v)in enumerate(reversed(plan['prices'].items())))
        cards=''.join(card(plan,m,v) for m,v in plan['prices'].items())
        heading='' if home else f'<h2>{plan["name"]} <span>· {plan["quality"]}</span></h2>'
        tables+=f'<div class="table {"inactive" if i and home else ""}" id="tier{i}">{heading}<div class="pills" aria-label="Duración">{pills}</div><div class="plans" style="--cols:{len(plan["prices"])}">{cards}</div></div>'
    tabs=f'''<h2>Elige tu plan</h2><div class="toggle"><button data-tier="0" aria-controls="tier0" aria-pressed="true">{ico("zap",18)}Premium</button><button data-tier="1" aria-controls="tier1" aria-pressed="false">{ico("gem",18)}Diamond 4K</button></div>''' if home else ''
    tail=link(price,'Comparar todos los precios') if home else link('/comprar-iptv/','Cómo hacer tu pedido')
    return f'''<section id="planes" class="wrap pricing">{tabs}<img class="home-pricing-visual" style="display:block;width:min(336px,100%);height:auto;margin:0 auto 24px" src="/assets/img/pricing-plans.svg" width="448" height="88" loading="lazy" decoding="async" alt="">{tables}<p class="paymentline">Pago por el periodo completo con {", ".join(C["payments"][:-1])} o {C["payments"][-1]}.<br>Reembolso del {C["refund"][0].lower()}. <a href="{refund}">Ver condiciones</a></p>{tail}</section>'''
def faq(p):
    if not p['faq']:return ''
    return '<section class="wrap block questions"><div><div class="eyebrow">Resolvemos tus dudas</div><h2>Preguntas frecuentes</h2>'+contact('Hablar por WhatsApp')+'</div><div>'+''.join(f'<details><summary>{q}{ico("plus")}</summary><p>{a}</p></details>'for q,a in p['faq'])+'</div></section>'
def tiles(paths):
    return '<div class="tiles">'+''.join(f'<a href="{k}">{photo(pages[k]["img"],pages[k]["title"],sizes="(max-width:650px) 90vw, 29vw")}<strong>{pages[k]["title"]}{ico("arrow-up-right")}</strong></a>'for k in paths)+'</div>'
def links(paths):
    return '<div class="links">'+''.join(link(k,pages[k]['title'],'line','chevron-right') for k in paths)+'</div>'
def categories():
    return '<div class="categories">'+''.join(f'<figure>{photo(n,"Canales de "+n,sizes="(max-width:700px) 45vw, 18vw")}<figcaption>{n.title()}</figcaption></figure>'for n in C['categories'])+'</div>'
def home(p):
    benefits=[('clock-3','Prueba gratis','24 horas de acceso',trial),('shield-check','Reembolso del 100 %','Durante el primer mes',refund),('headset','Soporte 24/7','Estamos en WhatsApp',helpurl)]
    row=''.join(f'<a href="{url}" class="benefit">{photo(n,t,sizes="(max-width:700px) 48vw, 20vw")}<div>{ico(sym,28)}<strong>{t}</strong><span>{s}</span></div></a>' for (sym,t,s,url),n in zip(benefits,C['attention']))
    quotes=''.join(f'<blockquote><span>“</span>{q}</blockquote>'for q in C['reviews'][:3])
    reviews=f'<section class="wrap block"><div class="eyebrow">Opiniones de clientes</div><h2>Lo que nos cuentan</h2><div class="reviews">{quotes}</div><p class="note">Extractos de mensajes de clientes traducidos del inglés.</p></section>' if quotes else ''
    return f'''<section class="hero">{photo(C['hero'],'IPTV España en directo','bg',hero=True)}
    <div class="wrap"><div class="heroCopy"><div class="live"><i></i>Televisión en directo</div>
    <h1>{brand}<br><em>a tu manera.</em></h1>
    <p>Más de <strong>{C["channels"]} canales</strong> y <strong>{C["titles"]} películas y series</strong> en tu pantalla favorita. Desde <strong>{monthly("12",plans[0]["prices"]["12"])}/mes</strong>.</p>
    <div class="actions">{trial_btn()}{link("#planes","Ver precios","btn ghost","arrow-down")}</div>
    <img class="home-hero-visual" style="display:block;width:min(264px,100%);height:auto;margin:16px 0 0" src="/assets/img/hero-streaming.svg" width="352" height="104" decoding="async" alt=""></div>
    <a href="/guias/iptv-futbol/" class="broadcast">{ico('radio',19)} <span>Deportes</span><i></i>Fútbol</a></div></section>
    <section class="wrap attention" aria-label="Ventajas de {brand}">{row}</section>
    {pricing(True)}
    <section class="wrap block split">{photo("pantallas","IPTV España en tus dispositivos")}<div><span class="eyebrow">Tu servicio IPTV en España</span><h2>Del salón al móvil</h2><p>Puedes ver la tele en el salón, en tu portátil o en el móvil. Detén la reproducción en una pantalla antes de pasar a otra.</p>{link(devices,"Ver dispositivos compatibles")}<br>{link("/mejor-iptv-espana/","Cómo comparar servicios IPTV")}</div></section>
    <section class="wrap block"><div class="head"><h2>Canales, cine y series</h2>{link(channels,"Explorar categorías")}</div>{categories()}</section>
    <section class="wrap block split reverse">{photo("mando","Instalación IPTV")}<div><span class="eyebrow">Primeros pasos</span><h2>Prepara tu televisor</h2><ol><li>Identifica el sistema de tu pantalla.</li><li>Elige un <a href="{apps}">reproductor compatible</a>.</li><li>Prueba la imagen y el sonido con tu conexión.</li></ol>{link(setup,"Ver la guía de instalación","btn ghost")}</div></section>
    {reviews}{faq(p)}<section class="wrap block"><div class="head"><h2>Guías y tutoriales</h2>{link(guides,"Ver todas las guías")}</div>{tiles(posts+["/guias/iptv-se-corta/"])}</section>'''
def resource(name,url):
    return f'<a class="line" target="_blank" rel="noopener" href="{url}">{name}{ico("arrow-up-right",17)}</a>'
def resources(url):
    players=C["players"]
    keys={apps:list(players),posts[0]:['IPTV Smarters Pro'],posts[1]:['Smart IPTV'],apps+'tivimate/':['TiviMate'],apps+'ibo-player/':['IBO Player'],apps+'vlc/':['VLC'],setup+'iphone-ipad/':[],setup+'samsung/':['Smart IPTV','IBO Player'],setup+'lg/':['Smart IPTV','IBO Player'],setup+'pc-mac/':['VLC'],setup+'android-tv/':['TiviMate'],setup+'android/':['IPTV Smarters Pro'],setup+'fire-tv-stick/':['IPTV Smarters Pro']}
    if url not in keys:return ''
    out=''.join(resource(k,players[k])for k in keys[url])
    if url in (apps,setup+'iphone-ipad/',posts[0]):out+=resource('Smarters Player Lite para iOS',C['ios'])
    return '<h2>Fuentes oficiales</h2><div class="links">'+out+'</div>'
def textblocks(p):
    out=''
    inside=False
    for line in p['lines']:
        if inside and not line.startswith('- '):out+='</ol>';inside=False
        if line.startswith('# '):out+=f'<h2>{e(line[2:])}</h2>'
        elif line.startswith('- '):
            if not inside:out+='<ol>';inside=True
            out+='<li>'+e(line[2:])+'</li>'
        else:
            out+='<p>'+e(line.format(publisher=C['publisher'],hosting=C['host'] if C.get('host') else 'Información de alojamiento disponible por WhatsApp.',refund='. '.join(C['refund']),payments=', '.join(C['payments'])))+'</p>'
    return out+('</ol>' if inside else '')
def extra(url):
    if url==channels:return categories()
    if url==guides:return '<h2>Instalación y aplicaciones</h2>'+links([setup,devices,apps])+'<h2>Formatos, televisión y diagnóstico</h2>'+links(group(guides))+'<h2>Lecturas del blog</h2>'+tiles(posts)
    if url==blog:return tiles(posts)
    if url in [setup,devices]:return '<h2>Elige tu dispositivo</h2>'+links(group(setup))
    if url==apps:return '<h2>Tutoriales por aplicación</h2>'+links(group(apps)+posts)
    if url==helpurl:return links([trial,'/comprar-iptv/',refund,'/guias/iptv-se-corta/','/guias/iptv-smarters-pro-no-funciona/'])
    return ''
def inside(p):
    url=current
    topic=url.split('/')[1]
    folder='/'+topic+'/'
    more=f'<a href="{folder}">{topic.capitalize()}</a>'if folder!=url else ''
    lead=f'''<section class="wrap inside"><div><div class="crumb"><a href="/">Inicio</a> / {more}{"" if folder!=url else topic.replace("-"," ").capitalize()}</div><h1>{p["h1"]}</h1><div class="answer"><b>En breve</b><p>{p['desc']}</p></div></div>{photo(p["img"],p["focus"],hero=True)}</section>'''
    if url==price:return lead+pricing(False)+'<div class="wrap body">'+textblocks(p)+'</div>'+faq(p)
    related={posts[0]:[setup+'fire-tv-stick/',setup+'android/',guides+'iptv-smarters-pro-no-funciona/'],posts[1]:[setup+'samsung/',setup+'lg/',guides+'listas-m3u/'],channels:[guides+'iptv-futbol/',guides+'tdt/'],guides+'listas-iptv/':[guides+'listas-m3u/',guides+'iptv-legal/'],guides+'listas-m3u/':[apps+'vlc/',posts[1]],guides+'iptv-smarters-pro-no-funciona/':[posts[0],guides+'iptv-se-corta/'],setup+'fire-tv-stick/':[posts[0]],setup+'android/':[posts[0]],setup+'android-tv/':[apps+'tivimate/']}
    body=extra(url) if url==channels else ''
    body+=textblocks(p)+resources(url)
    if url!=channels:body+=extra(url)
    if url in related:body+='<h2>También te puede servir</h2>'+links(related[url])
    if url in legal:
        body+=links([k for k in legal if k!=url])
    else:
        body+=f'<aside><h2>Antes de contratar</h2><p>Premium desde <strong>{monthly("12",plans[0]["prices"]["12"])}/mes</strong> con el plan de 12 meses por {money(plans[0]["prices"]["12"])}. Reembolso del 100 % durante el primer mes.</p><div class="actions">'+link(price,"Ver precios","btn primary")
        if url!=trial:body+=link(trial,'Prueba de 24 horas')
        if url!=setup:body+=link(setup,'Guía de instalación')
        body+='</div></aside>'
    return lead+f'<div class="wrap body {("wide" if url in (guides,blog,channels,setup,apps,devices) else "")}">{body}</div>'+faq(p)
def footer():
    sections=[('Servicio',[price,trial,'/comprar-iptv/',channels,'/mejor-iptv-espana/']),('Aprende',[setup,devices,apps,guides,blog,helpurl]),('Información',legal)]
    ft=''.join(f'<div><strong>{name}</strong>'+''.join(f'<a href="{k}">{pages[k]["title"]}</a>' for k in paths)+'</div>'for name,paths in sections)
    opt=[('messages-square','Información o prueba gratuita','Quisiera información sobre la prueba gratuita de 24 horas.'),('shopping-bag','Pedido o renovación','Me gustaría hacer un pedido o renovar mi acceso.'),('life-buoy','Ayuda con el acceso','Necesito ayuda con mi acceso.'),('bug','Informar de un error','Quiero informar de un error.')]
    buttons=''.join(f'<a class="line" href="{wa_url("Hola, "+brand+". "+msg)}" target="_blank" rel="noopener">{ico(ic)}{name}{ico("chevron-right",16)}</a>'for ic,name,msg in opt)
    return f'''<section class="wrap final">{photo("partido","Prueba de IPTV 24 horas")}<div><h2>Prueba la televisión en casa</h2><p>24 horas gratis en tu propia pantalla.</p>{trial_btn("Pedir prueba gratis")}</div></section></main>
    <footer><div class="wrap"><div>{logo}{contact("WhatsApp")}</div>{ft}</div><p class="wrap">© {brand}</p></footer>
    <dialog aria-labelledby="dialogtitle"><form method="dialog"><button aria-label="Cerrar">{ico("x")}</button></form><span class="eyebrow">WhatsApp · 24/7</span><h2 id="dialogtitle">¿En qué te ayudamos?</h2>{buttons}</dialog>
    <div id="sticky" hidden>{trial_btn()}</div>'''
def schema(p):
    data=[{"@type":"Organization","name":brand,"url":base+"/","logo":base+"/favicon.svg"},
          {"@type":"WebPage","name":p['h1'],"url":base+current,"inLanguage":"es-ES","description":p['desc']}]
    if current=='/': data.append({"@type":"WebSite","name":brand,"url":base+'/',"inLanguage":"es-ES"})
    if current in [price,'/']:
        offers=[{"@type":"Offer","priceCurrency":"EUR","price":f'{v/100:.2f}',"name":plan['name']+' · '+duration(m),"url":base+price+f'#tier{i}'} for i,plan in enumerate(plans)for m,v in plan['prices'].items()]
        values=[float(x['price'])for x in offers]
        data.append({"@type":"Product","name":"Suscripción "+brand,"image":base+"/assets/img/social.jpg","offers":{"@type":"AggregateOffer","offerCount":len(offers),"priceCurrency":"EUR","lowPrice":min(values),"highPrice":max(values),"offers":offers}})
    if current in posts:
        data.append({"@type":"BlogPosting","headline":p['h1'],"author":{"@type":"Organization","name":brand},"mainEntityOfPage":base+current,"image":base+f'/assets/img/{p["img"]}-{imgs[p["img"]]["w"]}.webp',"inLanguage":"es-ES"})
    if p['faq']:
        data.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}}for q,a in p['faq']]})
    return json.dumps({"@context":"https://schema.org","@graph":data},ensure_ascii=False)
def document(p,body,error=False):
    title=p['h1']
    if current=='/':
        title=f'{brand} desde {monthly("12",plans[0]["prices"]["12"])}/mes · Prueba gratis 24 h'
    elif brand.casefold() not in title.casefold():
        title+=' | '+brand
    desc=p['desc']
    if len(desc)>160:desc=desc[:156].rsplit(' ',1)[0].rstrip(',.')+'…'
    meta='<meta name="robots" content="noindex,nofollow">' if error or not base else ''
    if not error:
        kind='article' if current in posts else 'website'
        meta+=f'''<link rel="canonical" href="{base+current}"><meta property="og:url" content="{base+current}"><meta property="og:type" content="{kind}"><meta property="og:site_name" content="{e(brand)}"><meta property="og:locale" content="es_ES"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{base}/assets/img/social.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><script type="application/ld+json">{schema(p)}</script>'''
    css=re.sub(r'\s+',' ',read('tools/site.css'))
    return f'''<!doctype html><html lang="es-ES"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#080c14">
    <link rel="icon" sizes="any" href="/favicon.ico"><link rel="icon" type="image/svg+xml" href="/favicon.svg">
    <link rel="preload" as="font" type="font/woff2" href="/assets/font/manrope.woff2" crossorigin>
    <link rel="preload" as="font" type="font/woff2" href="/assets/font/inter.woff2" crossorigin>
    {meta}<style>{css}</style><script>document.documentElement.classList.add('js')</script></head>
    <body>{header()}<main id="main">{body}{footer()}<script>{read("tools/site.js")}</script></body></html>'''

out=Path('dist')
if out.is_symlink():raise ValueError('Unsafe output path')
if out.exists():shutil.rmtree(out)
shutil.copytree('assets',out/'assets')
for ext in ['svg','ico']:shutil.copy('favicon.'+ext,out)
for current,p in pages.items():
    content=home(p) if current=='/'else inside(p)
    write(out/current.strip('/')/'index.html',document(p,content))
current='/404.html'
write(out/'404.html',document(dict(h1='Página no encontrada',desc='No encontramos esta página.'),'<section class="wrap block"><h1>Página no encontrada</h1>'+link('/','Volver a Inicio')+'</section>',True))
write(out/'robots.txt','User-agent: *\n'+(f'Allow: /\nSitemap: {base}/sitemap.xml\n'if base else 'Disallow: /\n'))
write(out/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{base}{k}</loc></url>\n'for k in pages)+'</urlset>')
write('.image-usage.json',json.dumps({n:sorted(urls)for n,urls in usage.items()},indent=2))
print(len(pages),'pages,',len(posts),'articles,',len(usage),'images.',base or 'Local preview · indexing off')
