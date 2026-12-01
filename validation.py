from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup, Comment, NavigableString
from content_format import BLOCKS, clean_content

VERSION = '13.0.0'
WP = '{http://wordpress.org/export/1.2/}'
BODY = '{http://purl.org/rss/1.0/modules/content/}encoded'

def posts(data):
    return [i for i in ET.fromstring(data).findall('./channel/item') if i.findtext(WP+'post_type') == 'post']

def stats(html):
    s = BeautifulSoup(html or '', 'html.parser')
    loose = sum(1 for parent in [s]+s.find_all(['div','section','article','blockquote']) for n in parent.contents if isinstance(n,NavigableString) and not isinstance(n,Comment) and n.strip())
    return dict(paragraphs=len(s.find_all('p')), headings=len(s.find_all(['h1','h2','h3','h4','h5','h6'])), styles=sum('style' in n.attrs for n in s.find_all(True)), loose=loose)

def validate_output(data, original=None, expected_count=None):
    result=posts(data)
    before=posts(original) if original is not None else None
    if expected_count is not None and len(result)!=expected_count: raise ValueError('Validation failed: post count changed.')
    if before is not None and [i.findtext(WP+'post_id') for i in before]!=[i.findtext(WP+'post_id') for i in result]: raise ValueError('Validation failed: post IDs or order changed.')
    report=dict(paragraphs=0, paragraphs_restored=0, headings=0, styles_removed=0)
    for index,item in enumerate(result):
        a=stats(item.findtext(BODY)); b=stats(before[index].findtext(BODY)) if before is not None else a
        if a['loose'] or a['styles'] or a['headings']!=b['headings'] or a['paragraphs']<b['paragraphs'] or (b['loose'] and not a['paragraphs']):
            raise ValueError('Formatting validation failed for: '+(item.findtext('title') or str(index+1)))
        report['paragraphs']+=a['paragraphs']; report['paragraphs_restored']+=a['paragraphs']-b['paragraphs']; report['headings']+=a['headings']; report['styles_removed']+=b['styles']-a['styles']
    return report

def self_test():
    s=stats(clean_content('First paragraph.\n\nSecond paragraph.<h2>Heading</h2>',raw=True))
    if s['paragraphs']!=2 or s['headings']!=1 or s['loose']: raise ValueError('Formatting engine self-test failed.')
