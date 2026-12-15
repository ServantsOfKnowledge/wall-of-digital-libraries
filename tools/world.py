"""Build the world map layer from Wikidata: data/world-<wall>.json.

    python3 tools/world.py bookshops|radio|folklore|digital [out]

The same file is in wall-of-bookshops and wall-of-radio; WALLS below holds what differs. The root classes are
looked up by their English label (so no Q-id is hard-coded), then every item that is an instance of one of them
or any subclass is taken. Items with no coordinates of their own take the point of the place they are in or
headquartered at. Wikidata is CC0. Runs weekly in GitHub Actions (.github/workflows/world-<wall>.yml).
"""
import json, re, sys, time, urllib.parse, urllib.request
from datetime import date

WALLS = {
    'bookshops': {
        'roots': ['bookstore', 'bookshop', 'independent bookstore', 'antiquarian bookshop', 'second-hand bookshop'],
        'min': 1000,
        'kinds': [('secondhand', r'second|used|antiquar|antikvar|bouquin|libreria antiquaria|old book|rare'), ('comics', r'comic|manga|bande'),
                  ('children', r'child|kinder|enfant|infantil|ragazzi'), ('cafe', r'caf[eé]|coffee|tea'), ('street', r'market|bazaar|stall|bouquiniste'),
                  ('specialist', r'poetry|travel|map|art|music|feminist|radical|religious|christian|islamic|catholic|university|academic|law|medical'),
                  ('independent', r'independent')],
        # shortcut: chains are dropped by name and by having a parent organisation; extend CHAINS when one slips through.
        'drop': r'barnes|waterstones|borders|books-a-million|kinokuniya|thalia|hugendubel|fnac|indigo|chapters|crossword|w ?h ?smith|blackwell|dymocks|mayersche|osiander|weltbild|libraccio|feltrinelli|mondadori|el ateneo|saraiva|bertrand|tsutaya|maruzen|junkudo|eslite|kyobo|times bookstores|mr bookseller|exclusive books|cna\b',
        'chain': True,
    },
    'radio': {
        'roots': ['community radio', 'community radio station', 'campus radio', 'college radio', 'student radio', 'free radio'],
        'min': 300,
        'kinds': [('campus', r'campus|college|student|universit'), ('indigenous', r'indigenous|aboriginal|first nations|native|tribal'),
                  ('rural', r'rural|farm|village'), ('listener', r'free radio|listener|freies'), ('community', r'community')],
        'drop': r'^$',
        'chain': False,
    },
    'folklore': {
        'roots': ['folklore archive', 'oral history archive', 'sound archive', 'audiovisual archive', 'language archive', 'language documentation centre',
                  'language academy', 'language regulator', 'folk museum', 'folklore museum', 'open-air museum of folk architecture'],
        # Wikidata search phrases: an item found this way joins only if its name says folklore, folk, oral history, language or sound.
        'search': ['folklore archive', 'folklore institute', 'folklore research', 'folklore centre', 'folk culture archive', 'oral history archive', 'oral history centre',
                   'oral history project', 'sound archive', 'phonogram archive', 'ethnomusicology archive', 'folk music archive', 'endangered languages',
                   'language archive', 'language documentation', 'dialect archive', 'institute of linguistics', 'language institute', 'Janapada', 'Lok Kala', 'folk arts academy'],
        'name': r'folk|oral|language|langue|lingu|dialect|sound|phonogram|ethnomusic|janapada|lok ?kala|sprach|volkskund|kansanper|folclor|folcl|tradition|story|tales|songs?\b|music archive',
        'min': 100,
        'kinds': [('oral', r'oral|memory|memories|testimon|story|stories'), ('language', r'language|langue|lingu|dialect|sprach|lexic|dictionar|endangered|academy of .*language'),
                  ('music', r'sound|phonogram|audio|music|song|ethnomusic|record'), ('museum', r'museum|open-air|skansen|folk park|heritage village'),
                  ('folklore', r'folk|tradition|tales|janapada|lok|volkskund|kansan|folclor|ethnolog|ethnograph')],
        'drop': r'^$',
        'chain': False,
        'other': 'folklore',
        # local-history and city museums sit under the folk museum classes too: a museum joins only if its name says folk life
        'museum_name': r'folk|folclor|volkskund|ethnograph|ethnolog|open[- ]air|freilicht|skansen|minka|village museum|heritage village|janapada|lok ?kala|tribal|indigen|oral|language|dialect|sound|music|song|tradition|peasant|bauern|paysan',
    },
    'digital': {
        'roots': ['digital library', 'web archive', 'online library', 'digital archive', 'electronic library', 'digital repository', 'institutional repository',
                  'preprint server', 'online archive', 'web archiving initiative', 'online digital library', 'digital collection'],
        'search': ['digital library', 'web archive', 'digital archive', 'digital collections', 'digital repository', 'e-library', 'online library', 'virtual library',
                   'digitale Bibliothek', 'bibliothèque numérique', 'biblioteca digital', 'biblioteca virtual', 'biblioteca digitale', 'digitale bibliotheek', 'Webarchiv'],
        'name': r'digital|digitale|numérique|numerique|virtual|virtuelle|online|e-?librar|e-?bibli|web ?archiv|repositor|e-?prints?|wayback|internet archive|electronic|elektronisch',
        'min': 300,
        'kinds': [('web', r'web ?archiv|internet archive|wayback|netarkiv|arquivo\.pt|web collection'),
                  ('research', r'repositor|preprint|e-?prints?|open access|scholar|thes[ie]s|dissertation|research data|arxiv|zenodo|journals?\b'),
                  ('manuscripts', r'manuscript|handschrift|codex|codices|papyr|palm.?leaf|scroll'),
                  ('languages', r'sanskrit|tamil|kannada|telugu|urdu|hindi|bengali|bangla|punjabi|marathi|malayalam|gujarati|odia|assamese|nepali|sinhala|tibetan|indic\b'),
                  ('books', r'e-?books?|gutenberg|wikisource|texts?\b|literature|poetry'),
                  ('national', r'national|nationale|nacional|nazionale|narodow|state library|europeana|gallica|trove|polona|delpher')],
        # open-data portals and the personal fonds of one archive sit under the same Wikidata classes: not digital libraries
        'drop': r'open ?data|opendata|öppna data|offene daten|datos abiertos|dati aperti|données ouvertes|data ?portal|data catalogue|data catalog|geoportal|geodata|\bgis\b|clearinghouse|sunshine|govdata|^data[ .]|\bdata\.',
        'plain_archive': r'\barchiv(e|es|o)?$',
        'chain': False,
        'other': 'digital',
        # online-only: most have no point of their own, so also take the point (or headquarters' point) of the body that runs or owns it
        'via': 'wdt:P276|wdt:P159|wdt:P131|wdt:P137|wdt:P749|wdt:P127|wdt:P123',
    },
}
# Closed, or no longer a place you can visit, though Wikidata does not say so yet. Add a Q-id here to drop it.
CLOSED = set()

UA = {'User-Agent': 'servantsofknowledge-walls-data/1.0 (open data project)', 'Accept': 'application/sparql-results+json'}
LANGS = 'en,mul,fr,es,de,it,pt,ru,ja,zh,hi'


def sparql(query, tries=6):
    for attempt in range(tries):
        try:
            body = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql', urllib.parse.urlencode({'query': query}).encode(), UA), timeout=120).read()
            return json.loads(body)['results']['bindings']
        except Exception as error:  # 429s and timeouts: back off
            print('retry', error, file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    raise SystemExit('Wikidata did not answer')


def qid(uri):
    return uri.rsplit('/', 1)[1]


def kind_of(text, kinds, other):
    return next((k for k, pattern in kinds if re.search(pattern, text or '', re.I)), other)


def rows_for(c, borrowed, via='wdt:P276|wdt:P159|wdt:P131'):
    """Instances of class c: with their own point, or (borrowed) the point of where they are located or headquartered."""
    where = '?a wdt:P625 ?coord .' if not borrowed else f'FILTER NOT EXISTS {{ ?a wdt:P625 [] }} ?a {via} ?p . ?p wdt:P625|wdt:P159/wdt:P625 ?coord .'
    return sparql(f'''SELECT ?a ?aLabel ?coord ?countryLabel (COUNT(?parent) AS ?parents) WHERE {{ ?a wdt:P31 wd:{c} . {where}
      FILTER NOT EXISTS {{ ?a wdt:P576|wdt:P3999 [] }} OPTIONAL {{ ?a wdt:P17 ?country }} OPTIONAL {{ ?a wdt:P749|wdt:P127 ?parent }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "{LANGS}". }} }} GROUP BY ?a ?aLabel ?coord ?countryLabel LIMIT 40000''', tries=3 if borrowed else 6)


def keep(name, parents, cfg):
    if cfg.get('plain_archive') and re.search(cfg['plain_archive'], name, re.I) and not re.search(cfg['name'], name, re.I):
        return False  # "<person> Archive": a collection inside an archive, not a digital library
    return not (re.search(cfg['drop'], name, re.I) or (cfg['chain'] and parents))


def main(wall, out):
    cfg = WALLS[wall]
    labels = ' '.join(f'"{l}"@en' for l in cfg['roots'])
    roots = {qid(b['r']['value']) for b in sparql(f'SELECT DISTINCT ?r WHERE {{ VALUES ?l {{ {labels} }} ?r rdfs:label ?l ; wdt:P279 [] . }}')}
    assert roots, 'no root class found by label'
    values = ' '.join('wd:' + r for r in roots)
    classes = {qid(b['c']['value']): b.get('cLabel', {}).get('value', '') for b in sparql(
        f'SELECT DISTINCT ?c ?cLabel WHERE {{ VALUES ?r {{ {values} }} ?c wdt:P279* ?r . SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}')}
    print(len(roots), 'root classes', sorted(roots), len(classes), 'classes', file=sys.stderr)
    seen = {}
    for c, label in classes.items():
        try:
            got = rows_for(c, False) + rows_for(c, True, cfg.get('via', 'wdt:P276|wdt:P159|wdt:P131'))
        except SystemExit:  # one class timing out must not lose the rest
            continue
        for b in got:
            point = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', b['coord']['value'])
            key = qid(b['a']['value'])
            name = b.get('aLabel', {}).get('value', key)
            if not point or key in seen or key in CLOSED or re.fullmatch(r'Q\d+', name) or not keep(name, int(b.get('parents', {}).get('value', 0)), cfg):
                continue
            kind = kind_of(name + ' ' + label, cfg['kinds'], cfg.get('other', wall if wall == 'radio' else 'bookshop'))
            if kind == 'museum' and cfg.get('museum_name') and not re.search(cfg['museum_name'], name, re.I):
                continue
            seen[key] = [name, round(float(point[2]), 4), round(float(point[1]), 4), b.get('countryLabel', {}).get('value', ''), key, kind]
        time.sleep(0.3)
    for phrase in cfg.get('search', []):  # items whose class is not under a root, found by name
        try:
            got = sparql(f'''SELECT ?a ?aLabel ?coord ?countryLabel WHERE {{
              SERVICE wikibase:mwapi {{ bd:serviceParam wikibase:endpoint "www.wikidata.org"; wikibase:api "Search"; mwapi:srsearch "{phrase}"; mwapi:srlimit "max".
                ?title wikibase:apiOutputItem mwapi:title. }} BIND(IRI(CONCAT(STR(wd:), ?title)) AS ?a)
              {{ ?a wdt:P625 ?coord }} UNION {{ FILTER NOT EXISTS {{ ?a wdt:P625 [] }} ?a {cfg.get('via', 'wdt:P276|wdt:P159|wdt:P131')} ?p . ?p wdt:P625|wdt:P159/wdt:P625 ?coord }}
              FILTER NOT EXISTS {{ ?a wdt:P576|wdt:P3999 [] }} FILTER NOT EXISTS {{ ?a wdt:P31/wdt:P279* wd:Q4167410 }} OPTIONAL {{ ?a wdt:P17 ?country }}
              SERVICE wikibase:label {{ bd:serviceParam wikibase:language "{LANGS}". }} }}''', tries=3)
        except SystemExit:
            continue
        for b in got:
            point = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', b['coord']['value'])
            key, name = qid(b['a']['value']), b.get('aLabel', {}).get('value', '')
            if point and key not in seen and key not in CLOSED and re.search(cfg['name'], name, re.I) and not re.fullmatch(r'Q\d+', name):
                seen[key] = [name, round(float(point[2]), 4), round(float(point[1]), 4), b.get('countryLabel', {}).get('value', ''), key, kind_of(name, cfg['kinds'], cfg['other'])]
        time.sleep(1)
    assert len(seen) > cfg['min'], f'only {len(seen)} places: refusing to overwrite'
    json.dump({'source': 'Wikidata (CC0)', 'retrieved': date.today().isoformat(), 'count': len(seen), 'fields': ['name', 'lat', 'lon', 'country', 'wikidata', 'kind'],
               wall: sorted(seen.values())}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(seen), wall, 'from', len(classes), 'classes')


if __name__ == '__main__':
    if len(sys.argv) < 2:  # self-check of the offline parts
        b = WALLS['bookshops']
        assert kind_of('Librairie Bouquinerie', b['kinds'], 'bookshop') == 'secondhand' and kind_of('City Lights', b['kinds'], 'bookshop') == 'bookshop'
        assert not keep('Waterstones Piccadilly', 0, b) and not keep('Some Shop', 1, b) and keep('Shakespeare and Company', 0, b)
        assert kind_of('KILI aboriginal radio', WALLS['radio']['kinds'], 'radio') == 'indigenous' and keep('Anything', 3, WALLS['radio'])
        f = WALLS['folklore']
        assert [kind_of(n, f['kinds'], 'folklore') for n in ['Oral History Centre', 'Endangered Languages Archive', 'Phonogrammarchiv', 'Norsk Folkemuseum', 'Karnataka Janapada Academy']] == ['oral', 'language', 'music', 'museum', 'folklore']
        assert re.search(f['name'], 'Irish Folklore Commission', re.I) and not re.search(f['name'], 'Institute of Physics', re.I)
        assert re.search(f['museum_name'], 'Norsk Folkemuseum', re.I) and not re.search(f['museum_name'], 'Stadtmuseum Leonding', re.I)
        d = WALLS['digital']
        assert [kind_of(n, d['kinds'], 'digital') for n in ['UK Web Archive', 'arXiv preprint repository', 'Digital Scriptorium manuscripts', 'Rekhta Urdu poetry', 'Project Gutenberg e-books', 'Biblioteca Nacional Digital', 'Some Collection']] == ['web', 'research', 'manuscripts', 'languages', 'books', 'national', 'digital']
        assert not keep('Alingsås open data portal', 0, d) and not keep('Dora Gad Archive', 0, d) and not keep('data.grandlyon.com', 0, d)
        assert keep('Connecticut Digital Archive', 0, d) and keep('UK Web Archive', 0, d) and keep('HathiTrust', 0, d)
        assert re.search(d['name'], 'Biblioteca Digital Hispánica', re.I) and not re.search(d['name'], 'Bodleian Library', re.I)
        print('ok')
    else:
        main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else f'data/world-{sys.argv[1]}.json')
