"""Shared semantic HTML cleanup for rendered and raw WordPress content."""
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup, NavigableString, Comment, Tag

BLOCKS=set('address article aside blockquote div dl fieldset figure figcaption footer h1 h2 h3 h4 h5 h6 header hr main ol p pre section table ul details summary'.split())

def paragraphs(soup):
    # Only normalize loose inline runs, never descend into existing paragraphs/lists.
    for parent in [soup]+list(soup.find_all(['div','section','article','blockquote'])):
        run=[]
        def flush():
            if not run: return
            raw=''.join(str(n) for n in run)
            if raw.strip():
                fragment=BeautifulSoup('', 'html.parser')
                for chunk in re.split(r'\n[ \t]*\n+',raw.strip()):
                    if not chunk.strip(): continue
                    p=fragment.new_tag('p')
                    # Preserve inline markup; single newlines are ordinary whitespace.
                    for n in list(BeautifulSoup(chunk,'html.parser').contents): p.append(n)
                    fragment.append(p)
                for n in list(fragment.contents): run[0].insert_before(n)
            for n in run: n.extract()
            run.clear()
        for node in list(parent.contents):
            if isinstance(node,Comment) or isinstance(node,Tag) and node.name in BLOCKS:
                flush()
            else: run.append(node)
        flush()

def clean_content(html,base='',raw=False):
    soup=BeautifulSoup(html or '', 'html.parser')
    for node in soup.select('script,style,form,nav,button,iframe,.sharedaddy,.jp-relatedposts,.comments-area,.post-navigation'):
        if node.parent is not None: node.decompose()
    for node in soup.find_all(True):
        for attr in list(node.attrs):
            if attr in ('class','id','style','srcset','sizes','loading','decoding','width','height') or attr.startswith(('on','data-')): del node[attr]
        for attr in ('src','href','poster'):
            if node.get(attr):
                value=node[attr]
                if value.lower().startswith(('javascript:','data:')): del node[attr]
                else: node[attr]=urljoin(base,value)
    if raw: paragraphs(soup)
    return str(soup)
