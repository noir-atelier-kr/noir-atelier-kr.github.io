# -*- coding: utf-8 -*-
"""NOIR ATELIER · MAISON IVORY — /browse/g/bag/ 가방 허브 JSON-LD 보강 (CollectionPage + ItemList).

저장소 루트에서 실행. 기존 페이지 내용은 그대로 두고 <head> 끝(stat.js 앞)에 ld+json 1블록만 추가.
"""
import os, re, json

SITE = 'noir'
ROOT = os.getcwd()
P = os.path.join(ROOT, 'browse', 'g', 'bag', 'index.html')
DOMAIN = 'https://noir-atelier-kr.github.io' if SITE == 'noir' else 'https://maison-ivory-kr.github.io'
SITENAME = 'NOIR ATELIER 느와르 아틀리에' if SITE == 'noir' else 'MAISON IVORY 메종 아이보리'
DESC = (
    '느와르 아틀리에가 고른 가방 15,242개. 샤넬·에르메스·루이비통·미우미우 등 하우스의 가방을 브랜드별·품목별로 나눠 '
    '실물 사진과 상품번호로 정리했습니다. 상품번호를 카카오톡으로 보내 주시면 재고·사이즈·가격을 안내합니다. '
    '미러급 수입 퀄리티 · 레플리카 · 하이엔드 레플리카 · 이미테이션 · 하이엔드 · 최고퀄 · 고퀄 · 1대1 · SA급 · '
    '홍콩명품 · 해외직배송 · 레플 · 이미 · 짝퉁 · 1티어 · 커스텀급 · 해외최상급 최상위 셀렉션.'
) if SITE == 'noir' else (
    '메종 아이보리 셀렉션의 가방 15,242개. 샤넬·에르메스·루이비통·미우미우 등 하우스의 가방을 브랜드별·품목별로 나눠 '
    '크림 톤 공간에서 고른 순서대로 실었습니다. 소재의 결과 촉감이 상품 사진에 남아 있고, 재고·사이즈·가격은 '
    '카카오톡 1:1 문의로 안내합니다. 데일리룩 아카이브 룩북 · 해외최상급 최상위 셀렉션.'
)
BANNED = ['정품급'] if SITE == 'noir' else ['미러급', '레플리카', '이미테이션', '홍콩명품', '짝퉁', '정품급']
ANCHOR = '<script src="/stat.js" defer></script>'


def main():
    s = open(P, encoding='utf-8').read()
    assert 'application/ld+json' not in s, 'already has ld+json'
    assert s.count(ANCHOR) == 1
    m = re.search(r'<h2>최신 가방 300개</h2>\s*<ul>(.*?)</ul>', s, re.S)
    assert m, 'bag hub list not found'
    lis = re.findall(r'<li><a href="(/p/[^"]+)/">([^<]+) <span>No\.(\d+)</span></a></li>', m.group(1))
    assert len(lis) == 300, len(lis)
    els = []
    for k, (href, name, no) in enumerate(lis[:60]):
        els.append({'@type': 'ListItem', 'position': k + 1, 'name': name, 'url': DOMAIN + href + '/'})
    ld = {
        '@context': 'https://schema.org',
        '@type': 'CollectionPage',
        'name': '가방 전체 15,242개',
        'url': DOMAIN + '/browse/g/bag/',
        'description': DESC,
        'inLanguage': 'ko',
        'isPartOf': {'@type': 'WebSite', 'name': SITENAME, 'url': DOMAIN + '/'},
        'breadcrumb': {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': DOMAIN + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': '전체 상품', 'item': DOMAIN + '/browse/'},
            {'@type': 'ListItem', 'position': 3, 'name': '가방', 'item': DOMAIN + '/browse/g/bag/'},
        ]},
        'mainEntity': {'@type': 'ItemList', 'numberOfItems': 15242,
                       'itemListOrder': 'https://schema.org/ItemListOrderDescending', 'itemListElement': els},
    }
    txt = json.dumps(ld, ensure_ascii=False, separators=(',', ':'))
    assert '"numberOfItems":15242' in txt
    back = json.loads(txt)
    assert back['mainEntity']['numberOfItems'] == 15242 and len(back['mainEntity']['itemListElement']) == 60
    for w in BANNED:
        assert w not in txt, w
    if SITE == 'ivory':
        assert '해외최상급' in txt and '최상위' in txt
    block = '<script type="application/ld+json">' + txt + '</script>\n'
    s2 = s.replace(ANCHOR, block + ANCHOR, 1)
    assert s2 != s and s2.count('application/ld+json') == 1
    assert s2.startswith(s[:s.index(ANCHOR)]) and s2.endswith(s[s.index(ANCHOR):])
    for w in BANNED:
        assert s2.count(w) == s.count(w), (w, s.count(w), s2.count(w))
    tmp = P + '.__tmp11'
    open(tmp, 'w', encoding='utf-8').write(s2)
    os.replace(tmp, P)
    print('JSONLD OK site=%s bytes %d -> %d (ld %d)' % (SITE, len(s), len(s2), len(txt)))


if __name__ == '__main__':
    main()
