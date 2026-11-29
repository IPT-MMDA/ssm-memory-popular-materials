"""Produce the Markdown article from the HTML source. Requires beautifulsoup4."""
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString
import re

ROOT=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((ROOT/'index.html').read_text(),'html.parser')
article=soup.select_one('article')
for selector in ['.lab-panel','.memory-calculator','.timescale-demo']:
    for element in article.select(selector):
        p=soup.new_tag('p')
        p.string='Інтерактивний приклад доступний у вебверсії index.html. Розрахунки та параметри наведено у вихідному коді й JSON-даних.'
        element.replace_with(p)
for element in article.select('button, noscript, .footer-links'):
    element.decompose()
article.select_one('#memory-gif')['src']='assets/memory-walkthrough.gif'

def convert(node):
    if isinstance(node,NavigableString):return str(node)
    name=node.name
    content=''.join(convert(c) for c in node.children)
    if name in ['script','style']:return ''
    if name in ['h1','h2','h3','h4']:
        return '\n\n'+'#'*int(name[1])+' '+re.sub(r'\s+',' ',content).strip()+'\n\n'
    if name=='br':return ' '
    if name=='p':return '\n\n'+content.strip()+'\n\n'
    if name in ['strong','b','dt']:return '**'+content+'**'
    if name in ['em','var']:return '*'+content+'*'
    if name=='code':return '`'+content+'`'
    if name in ['sub','sup']:return f'<{name}>{content}</{name}>'
    if name=='a':return f'[{content}]({node.get("href", "#")})'
    if name=='img':return f'\n\n![{node.get("alt", "")}]({node["src"]})\n\n'
    if name=='figcaption':return '\n\n*'+content.strip()+'*\n\n'
    if name=='details':
        summary=node.find('summary')
        rest=''.join(convert(c) for c in node.children if c!=summary)
        return '\n\n<details>\n<summary>'+summary.get_text()+'</summary>\n\n'+rest.strip()+'\n\n</details>\n\n'
    if name=='li':
        anchor=f'<a id="{node["id"]}"></a> ' if node.get('id') else ''
        return '\n1. '+anchor+re.sub(r'\s+',' ',content).strip()+'\n'
    if name=='dd':return '\n\n'+content+'\n\n'
    if name=='dl':return '\n\n'+content+'\n\n'
    if name=='section':
        anchor=f'\n\n<a id="{node["id"]}"></a>\n\n' if node.get('id') else ''
        return anchor+content
    if name=='div' and 'equation' in node.get('class',[]):
        return '\n\n'+content.strip()+'\n\n'
    if name=='small':return '\n\n*'+content.strip()+'*\n\n'
    return content

title=soup.h1.get_text(' ',strip=True)
intro=soup.select_one('.dek').get_text(' ',strip=True)
result=f'# {title}\n\n'+intro+'\n\n![Потік даних і поточний стан Mamba](assets/memory-stream.svg)\n\n'+convert(article)
result=re.sub(r'\n{3,}','\n\n',result).strip()+'\n'
(ROOT/'article.md').write_text(result)
print('Exported article.md from the webpage source.')
