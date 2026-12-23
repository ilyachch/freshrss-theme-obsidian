"""Render a fixture based on FreshRSS's entry_header.phtml and stylesheet stack.
Usage: python tests/check.py /path/to/FreshRSS
Requires Playwright Chromium. Does not connect to a server."""
from pathlib import Path
import sys
import os
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
theme = ROOT / 'obsidian'
if len(sys.argv) != 2:
    raise SystemExit("Usage: python tests/check.py /path/to/FreshRSS")
upstream = Path(sys.argv[1]) / 'p/themes'
files = [upstream/'base-theme/frss.css', upstream/'Origine/origine.css', upstream/'Dark/dark.css']
css = '\n'.join(p.read_text() for p in [*files, theme/'obsidian.css'])
def icon(symbol):
    return f'<span class="icon" aria-hidden="true">{symbol}</span>'

toolbar = """
<nav class="nav_menu">
 <div id="nav_menu_toggle_aside" class="group"><button class="btn active">▣</button></div>
 <div id="nav_menu_actions" class="group"><a id="toggle-read" class="btn" role="checkbox" aria-checked="false"><span class="icon">✓</span></a><a id="toggle-unread" class="btn active" role="checkbox" aria-checked="true"><span class="icon">●</span></a><a class="btn"><span class="icon">☆</span></a></div>
 <div class="nav_menu_read_all group stick"><form class="mark-read-menu"><button class="read_all btn" type="button">Отметить прочитанным</button><div id="nav_menu_read" class="dropdown"><div id="dropdown-read" class="dropdown-target"></div><a class="dropdown-toggle btn" href="#dropdown-read"><span class="icon">⌄</span></a><ul class="dropdown-menu"><li class="item"><a href="#close">Закрыть</a></li></ul></div></form></div>
 <div id="nav_menu_views" class="group"><a class="btn active"><span class="icon">≡</span></a><a class="btn"><span class="icon">▦</span></a></div>
 <div id="nav_menu_actualize" class="group"><a id="actualize" class="btn"><span class="icon">↻</span></a></div>
</nav>
"""
def item(title, source, summary, status="", thumb=False, actions=True):
    management = (f'<li class="item manage"><a class="item-element read" href="#read">{icon("✓")}</a></li><li class="item manage"><a class="item-element bookmark" href="#favorite">{icon("☆")}</a></li>' if actions else "")
    thumbnail = '<li class="item thumbnail landscape"><img alt="" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"></li>' if thumb else ''
    return f'''<div class="flux {status}"><ul class="horizontal-list flux_header websiteiconname has-summary has-date {'has-thumbnail' if thumb else ''}">{management}<li class="item website"><a href="#feed" class="item-element"><span class="websiteName">{source}</span></a></li>{thumbnail}
    <li class="item titleAuthorSummaryDate"><a class="item-element title" href="#open">{title}</a><div class="summary">{summary}</div><span class="item-element date"><time>10:24</time></span></li>
    <li class="item link"><a class="item-element" href="#original">{icon("↗")}</a></li></ul>
    <article class="flux_content"><div class="content content_medium"><header><h1 class="title">{title}</h1><div class="tags"><ul class="list-tags"><li class="item tag"><a class="link-tag">#Linux</a></li></ul></div></header><div class="text"><p>Тестовое содержимое статьи. Длинные строки и блоки кода не должны ломать ширину чтения.</p><pre><code>docker compose up -d</code></pre></div></div></article></div>'''
sidebar = ''.join(f'<li class="tree-folder category {"active" if i==0 else ""}"><div class="tree-folder-title"><a class="title" data-unread="{n}" href="#{i}">{name}</a></div></li>' for i,(name,n) in enumerate([('Основной поток',7),('Избранное',1),('IT',2),('System Updates',1),('Tech',2),('Estonia',2),('OpenSource',1)]))
rows = ''.join(item(*args) for args in [
('Python без лишних зависимостей: небольшие утилиты на стандартной библиотеке','Хабр','Разбираемся, когда стандартной библиотеки достаточно для решения повседневных задач.','not_read'),
('В Таллинне планируют обновить маршруты общественного транспорта','ERR','Город обсуждает изменения маршрутной сети и расписания на следующий год.','not_read'),
('Компактный ThinkPad с Linux: первые впечатления от новой модели','4PDA','Новая модель получила обновлённый экран и улучшенную автономность.','not_read',True),
('Обновление пакетов в официальных репозиториях','Arch Linux','Изменения в системных пакетах и рекомендации перед обновлением.',''),
('Как устроены индексы PostgreSQL','Хабр','Путь от SQL-запроса до плана выполнения.','favorite not_read'),
('Новые инструменты для Python-разработчиков','Python Weekly','Подборка интересных библиотек и инструментов.','not_read',False,False),
('Открытая прошивка для домашнего маршрутизатора получила обновление','4PDA','В обновлении улучшена стабильность соединения.','not_read'),
])
html = f'''<!doctype html><html lang="ru" class="controller_index theme_obsidian"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>{css}</style></head><body class="normal">
<header class="header"><div class="item title"><h1 style="font-size:1.15rem;letter-spacing:-.04em">FreshRSS</h1></div><div class="item search"><form><input type="search" placeholder="Поиск по статьям"><button class="btn" type="button">⌕</button></form></div><div class="item configure"><button class="btn">⚙</button></div></header><div id="global"><nav id="aside_feed" class="aside aside_feed visible"><div class="nav-form"><button class="btn">Управление подписками</button></div><ul id="sidebar" class="tree">{sidebar}</ul></nav>
{toolbar}<main id="stream" class="normal hide_posts"><div class="transition"><span class="transition-value">Сегодня</span><span class="name">Основной поток</span></div>{rows}</main><aside id="slider"></aside><a id="close-slider" href="#close"></a><nav id="nav_entries"></nav></div></body></html>'''
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'), args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1200,'height':820},device_scale_factor=1)
    page.set_content(html)
    assert page.locator('#global').evaluate('(e)=>getComputedStyle(e).display') == 'grid'
    page.set_viewport_size({'width':2019,'height':1000})
    for width_class, expected in [('thin',720),('medium',850),('large',1100)]:
        page.locator('#stream .content').evaluate_all('(es,c)=>es.forEach(e=>e.className="content content_"+c)',width_class)
        stream = page.locator('#stream').bounding_box()
        sidebar = page.locator('#aside_feed').bounding_box()
        toolbar = page.locator('.nav_menu').bounding_box()
        assert abs(stream['width']-expected)<1
        assert abs(toolbar['width']-stream['width'])<1
        assert abs(toolbar['x']-stream['x'])<1
        assert abs(stream['x']-(sidebar['width']+(page.evaluate("document.documentElement.clientWidth")-sidebar['width']-expected)/2))<2
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#aside_feed').evaluate('(e)=>e.classList.add("is-hidden")')
    assert not page.locator('#aside_feed').is_visible()
    assert abs(page.locator('#stream').bounding_box()['x']-(page.evaluate("document.documentElement.clientWidth")-1100)/2)<2
    page.locator('#aside_feed').evaluate('(e)=>e.classList.remove("is-hidden")')
    page.locator('#stream .content').evaluate_all('(es)=>es.forEach(e=>e.className="content content_medium")')
    page.set_viewport_size({'width':1200,'height':820})
    assert page.locator('.flux').count()==7
    active = page.locator('#toggle-unread')
    inactive = page.locator('#toggle-read')
    assert active.evaluate('(e)=>getComputedStyle(e).backgroundColor') != inactive.evaluate('(e)=>getComputedStyle(e).backgroundColor')
    assert active.bounding_box()['height'] == inactive.bounding_box()['height'] == 32
    assert page.locator('#actualize').bounding_box()['height'] == 32
    article_action = page.locator('.flux_header .manage .read').first
    assert article_action.bounding_box()['height'] == 28
    assert article_action.bounding_box()['width'] == 28
    page.locator('#nav_menu_read > .dropdown-toggle').click()
    assert page.locator('#nav_menu_read .dropdown-menu').is_visible()
    page.locator('#nav_menu_read .dropdown-menu a').click()
    assert page.locator('.flux.not_read .title').first.evaluate('(e)=>getComputedStyle(e).color')=='rgb(225, 225, 225)'
    assert page.locator('.flux_header').first.evaluate('(e)=>getComputedStyle(e).display')=='grid'
    assert page.locator('.flux_content').first.evaluate('(e)=>getComputedStyle(e).display')=='none'
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path=str(ROOT/'tests/desktop.png'))
    page.locator('.flux').first.evaluate('(e)=>e.classList.add("active","current")')
    assert page.locator('.flux_content').first.is_visible()
    page.screenshot(path=str(ROOT/'tests/reading.png'))
    for width in [390,768,1024]:
        page.set_viewport_size({'width':width,'height':820})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'horizontal overflow at {width}px'
        display = page.locator('#global').evaluate('(e)=>getComputedStyle(e).display')
        assert display == ('table' if width <= 840 else 'grid')
    browser.close()
    print('PASS: desktop colors, grid, article expand state, 390/768/1024/1200px overflow checks')
