"""Hand-picked digital libraries and web archives for the Wall. Writes data/digital.json.

    python3 tools/digital.py [out]

Each row: id, name, kind, city, country, region, lat, lon, founded, url, about, events.
A digital library has no reading room, so each one sits at the city of the people who run it (its host library,
university or office). Coordinates are city or building level. Event months are the usual month, not this year's dates.
A url of None is filled from Wikidata (P856) by tools/photos.py; a url given here always wins.
Runs in GitHub Actions (world-digital.yml) whenever this file changes, so an edit here is all a new entry needs.
"""
import json, sys

SA, EA, EU, NA, LA, AF, OC = 'South Asia', 'East and Southeast Asia', 'Europe', 'North America', 'Latin America', 'Africa and the Middle East', 'Oceania'

def E(t, k, m=None, when=None, u=None):
    return {k2: v for k2, v in dict(t=t, k=k, m=m, when=when, u=u).items() if v is not None}

READ = E('Read online, free', 'online')
SAVE = E('Suggest a website to save', 'volunteer')

A = [
 # South Asia
 ('ndli', 'National Digital Library of India', 'national', 'Kharagpur', 'India', SA, 22.3149, 87.3105, None, 'https://ndl.iitkgp.ac.in',
  'One search for books, theses, lectures and question papers from thousands of Indian sources, built by IIT Kharagpur for the Ministry of Education.', [READ]),
 ('dli', 'Digital Library of India', 'books', 'Bengaluru', 'India', SA, 13.0219, 77.5671, None, None,
  'Scanned hundreds of thousands of books in Indian languages and English at centres across India in the 2000s, led from the Indian Institute of Science. Its scans now live on the Internet Archive.',
  [E('Its books on the Internet Archive', 'online', u='https://archive.org/details/digitallibraryindia')]),
 ('sok', 'Servants of Knowledge', 'languages', 'Bengaluru', 'India', SA, 12.9716, 77.5946, None, 'https://servantsofknowledge.in',
  'Scans books, journals and archives in Indian languages with partner libraries and puts them on the Internet Archive for anyone to read.',
  [E('Scanning drives with libraries and volunteers', 'volunteer'), E('Collections on the Internet Archive', 'online', u='https://archive.org/details/servantsofknowledge')]),
 ('rekhta', 'Rekhta', 'languages', 'Noida', 'India', SA, 28.5355, 77.3910, 2013, 'https://www.rekhta.org',
  'The largest online library of Urdu poetry and prose, with tens of thousands of scanned books and recitations.', [E('Jashn-e-Rekhta, a festival of Urdu, in Delhi', 'festival', 12), READ]),
 ('pdl', 'Panjab Digital Library', 'manuscripts', 'Chandigarh', 'India', SA, 30.7333, 76.7794, 2003, 'https://www.panjabdigilib.org',
  'Digitises Punjabi manuscripts, books, newspapers and photographs in Gurmukhi and Shahmukhi, from gurdwaras and family collections.', [READ]),
 ('storyweaver', 'StoryWeaver', 'books', 'Bengaluru', 'India', SA, 12.9350, 77.6250, 2015, 'https://storyweaver.org.in',
  'A free library of children’s picture books from Pratham Books, in hundreds of languages, which anyone can translate or remake.', [E('Translate or write a children’s story', 'volunteer')]),
 ('indianculture', 'Indian Culture portal', 'national', 'Mumbai', 'India', SA, 19.1334, 72.9133, 2020, 'https://indianculture.gov.in',
  'Rare books, manuscripts, photographs, gazetteers and recordings from India’s museums, archives and academies, put online by the Ministry of Culture with IIT Bombay.', [READ]),
 ('shodhganga', 'Shodhganga', 'research', 'Gandhinagar', 'India', SA, 23.1900, 72.6300, 2010, 'https://shodhganga.inflibnet.ac.in',
  'India’s open reservoir of PhD theses, hundreds of thousands of them from universities across the country, kept by INFLIBNET.', [READ]),
 ('abhilekh', 'Abhilekh Patal', 'national', 'New Delhi', 'India', SA, 28.6143, 77.2167, 2015, 'https://www.abhilekh-patal.in',
  'The online face of the National Archives of India: millions of pages of records, from East India Company files to private papers.', [READ]),
 ('nmm', 'National Mission for Manuscripts', 'manuscripts', 'New Delhi', 'India', SA, 28.6157, 77.2160, 2003, 'https://www.namami.gov.in',
  'Surveys and digitises India’s manuscripts, palm-leaf and paper, in temples, mathas, libraries and homes; based at the Indira Gandhi National Centre for the Arts.', [E('Manuscript survey and conservation camps', 'volunteer')]),
 ('tamilvu', 'Tamil Virtual Academy', 'languages', 'Chennai', 'India', SA, 13.0120, 80.2350, 2001, 'https://www.tamilvu.org',
  'Tamil literature from Sangam poetry to modern prose, dictionaries and courses, put online by the Government of Tamil Nadu.', [READ]),
 ('padma', 'Pad.ma', 'digital', 'Mumbai', 'India', SA, 19.0760, 72.8777, 2008, 'https://pad.ma',
  'Public Access Digital Media Archive: raw footage and unseen video from Indian filmmakers and artists, annotated by its users. Run by CAMP and partners.', [E('Watch and annotate footage', 'online')]),
 ('imp', 'Indian Memory Project', 'digital', 'Bengaluru', 'India', SA, 12.9780, 77.6400, 2010, 'https://www.indianmemoryproject.com',
  'Family photographs and letters sent in by people across the subcontinent, each with the story behind it.', [E('Send in a family photograph and its story', 'volunteer')]),
 ('noolaham', 'Noolaham Foundation', 'languages', 'Sri Lanka', 'Sri Lanka', SA, 7.87, 80.77, 2005, 'https://noolahamfoundation.org',
  'The largest digital library of Sri Lankan Tamil books, periodicals and documents, built by volunteers.', [E('Read the digital library', 'online', u='https://noolaham.org')]),

 # East and Southeast Asia
 ('ndl-dc', 'NDL Digital Collections', 'national', 'Tokyo', 'Japan', EA, 35.6785, 139.7443, None, 'https://dl.ndl.go.jp',
  'Millions of digitised books, magazines and old maps from Japan’s National Diet Library, with its WARP archive of Japanese websites.', [READ]),
 ('aozora', 'Aozora Bunko', 'books', 'Tokyo', 'Japan', EA, 35.6895, 139.6917, 1997, 'https://www.aozora.gr.jp',
  'Japanese literature whose copyright has ended, typed in and proofread by volunteers: more than 17,000 works.', [E('Type in or proofread a book', 'volunteer'), READ]),
 ('cadal', 'China Academic Digital Associative Library', 'books', 'Hangzhou', 'China', EA, 30.3080, 120.0850, 2002, None,
  'A national scanning project led by Zhejiang University that digitised over a million Chinese books and rare editions for universities.', [READ]),
 ('nlb-sg', 'NewspaperSG and BookSG', 'national', 'Singapore', 'Singapore', EA, 1.2976, 103.8545, None, 'https://eresources.nlb.gov.sg',
  'Singapore’s National Library Board puts its old newspapers and rare books online, and archives Singapore websites every year.', [READ]),

 # Europe
 ('europeana', 'Europeana', 'national', 'The Hague', 'Netherlands', EU, 52.0810, 4.3270, 2008, 'https://www.europeana.eu',
  'Tens of millions of digitised books, paintings, films and recordings from Europe’s libraries, archives and museums, searched in one place.', [E('Europeana transcription runs', 'volunteer'), READ]),
 ('delpher', 'Delpher', 'national', 'The Hague', 'Netherlands', EU, 52.0807, 4.3266, 2013, 'https://www.delpher.nl',
  'Hundreds of years of Dutch newspapers, books and magazines, full text and free, from the Koninklijke Bibliotheek and partners.', [READ]),
 ('gallica', 'Gallica', 'national', 'Paris', 'France', EU, 48.8339, 2.3756, 1997, 'https://gallica.bnf.fr',
  'The digital library of the Bibliothèque nationale de France: books, manuscripts, maps, prints, scores and newspapers, millions of them free.', [READ, E('Exhibitions of the BnF online', 'exhibition')]),
 ('swh', 'Software Heritage', 'digital', 'Paris', 'France', EU, 48.8386, 2.3767, 2016, 'https://www.softwareheritage.org',
  'An archive of all the source code it can find, from public code hosts and old projects, kept with UNESCO’s support and run from Inria.', [E('Save a code repository', 'volunteer', u='https://save.softwareheritage.org')]),
 ('persee', 'Persée', 'research', 'Lyon', 'France', EU, 45.7300, 4.8280, 2005, 'https://www.persee.fr',
  'Back issues of French scholarly journals in the humanities and social sciences, digitised and free, run from ENS de Lyon.', [READ]),
 ('hal', 'HAL open archive', 'research', 'Villeurbanne', 'France', EU, 45.7800, 4.8700, 2001, 'https://hal.science',
  'France’s national open archive where researchers deposit their papers and theses for anyone to read.', [READ]),
 ('ukwa', 'UK Web Archive', 'web', 'London', 'United Kingdom', EU, 51.5299, -0.1270, 2004, 'https://www.webarchive.org.uk',
  'The British Library and the UK’s other legal deposit libraries save every UK website they can find, at least once a year.', [SAVE]),
 ('eap', 'Endangered Archives Programme', 'manuscripts', 'London', 'United Kingdom', EU, 51.5302, -0.1275, 2004, 'https://eap.bl.uk',
  'Funds local teams to digitise archives at risk around the world, from palm-leaf manuscripts in India to photographs in Africa, and puts them online at the British Library.', [READ, E('Grants for local digitisation teams', 'volunteer')]),
 ('bodleian-digital', 'Digital Bodleian', 'manuscripts', 'Oxford', 'United Kingdom', EU, 51.7540, -1.2540, 2015, 'https://digital.bodleian.ox.ac.uk',
  'Oxford’s libraries’ manuscripts, maps and rare books in high resolution, free to view and download.', [READ]),
 ('arquivo', 'Arquivo.pt', 'web', 'Lisbon', 'Portugal', EU, 38.7369, -9.1427, 2008, 'https://arquivo.pt',
  'Portugal’s web archive, which saves and searches pages back to the 1990s and runs a yearly prize for work built on them.', [SAVE, E('Arquivo.pt Award', 'festival')]),
 ('netarkivet', 'Netarkivet', 'web', 'Aarhus', 'Denmark', EU, 56.1629, 10.2039, 2005, 'https://www.kb.dk',
  'The Danish web archive, kept by the Royal Danish Library, which saves the whole .dk domain several times a year.', [E('Open to researchers', 'open')]),
 ('polona', 'Polona', 'national', 'Warsaw', 'Poland', EU, 52.2135, 21.0047, 2006, 'https://polona.pl',
  'The National Library of Poland’s digital library: millions of books, maps, posters and manuscripts, many of them treasures lost in the war elsewhere.', [READ]),
 ('bdh', 'Biblioteca Digital Hispánica', 'national', 'Madrid', 'Spain', EU, 40.4237, -3.6894, 2008, 'https://bdh.bne.es',
  'The digital library of Spain’s Biblioteca Nacional: manuscripts, early printed books, drawings, maps and recordings.', [READ]),
 ('cervantes', 'Biblioteca Virtual Miguel de Cervantes', 'books', 'Alicante', 'Spain', EU, 38.3850, -0.5130, 1999, 'https://www.cervantesvirtual.com',
  'The largest digital library of Spanish and Latin American literature, built at the University of Alicante.', [READ]),
 ('mdz', 'Munich Digitisation Centre', 'manuscripts', 'Munich', 'Germany', EU, 48.1474, 11.5800, 1997, 'https://www.digitale-sammlungen.de',
  'The Bavarian State Library’s scanning centre, which has put over a million old books and manuscripts online, many with Google.', [READ]),
 ('e-codices', 'e-codices', 'manuscripts', 'Fribourg', 'Switzerland', EU, 46.8065, 7.1620, 2005, 'https://www.e-codices.unifr.ch',
  'The virtual manuscript library of Switzerland: medieval manuscripts from Swiss abbeys and libraries, every page in colour.', [READ]),
 ('e-rara', 'e-rara', 'books', 'Zurich', 'Switzerland', EU, 47.3763, 8.5477, None, 'https://www.e-rara.ch',
  'Early printed books from Swiss libraries, from the 15th century on, digitised and free; run from ETH Library.', [READ]),
 ('zenodo', 'Zenodo', 'research', 'Geneva', 'Switzerland', EU, 46.2340, 6.0550, 2013, 'https://zenodo.org',
  'An open repository at CERN where anyone can deposit papers, data and software and get a citable DOI, free.', [E('Deposit your research', 'volunteer')]),
 ('digivatlib', 'DigiVatLib', 'manuscripts', 'Vatican City', 'Vatican City', EU, 41.9040, 12.4544, None, 'https://digi.vatlib.it',
  'The Vatican Library’s manuscripts and incunabula, being digitised page by page and opened to all.', [READ]),
 ('runeberg', 'Project Runeberg', 'books', 'Linköping', 'Sweden', EU, 58.3978, 15.5760, 1992, 'https://runeberg.org',
  'Free e-texts and scans of Nordic literature and reference books, started by students at the Lysator computer club.', [E('Proofread a page', 'volunteer'), READ]),

 # North America
 ('ia', 'Internet Archive', 'web', 'San Francisco', 'United States', NA, 37.7822, -122.4714, 1996, 'https://archive.org',
  'A library of everything: the Wayback Machine’s saved web pages, millions of books, films, recordings and software, in a former church in the Richmond District.',
  [E('Save a web page with the Wayback Machine', 'volunteer', u='https://web.archive.org/save'), E('Lunchtime tours and community events', 'open'), READ]),
 ('openlibrary', 'Open Library', 'books', 'San Francisco', 'United States', NA, 37.7826, -122.4710, 2006, 'https://openlibrary.org',
  'A web page for every book ever published, with millions of books to borrow online; anyone can edit it.', [E('Add or fix a book record', 'volunteer'), READ]),
 ('wmf', 'Wikisource and Wikimedia Commons', 'books', 'San Francisco', 'United States', NA, 37.7897, -122.4000, 2003, 'https://wikisource.org',
  'Free texts typed and proofread by volunteers in over seventy languages, and over a hundred million free media files, run by the Wikimedia Foundation.',
  [E('Proofread a page on Wikisource', 'volunteer'), E('Indic Wikisource Proofread-a-thon', 'volunteer', 11)]),
 ('pg', 'Project Gutenberg', 'books', 'Online', 'United States', NA, 39.8, -98.6, 1971, 'https://www.gutenberg.org',
  'The first digital library: over 70,000 free e-books, typed and proofread by volunteers since Michael Hart started it in 1971.',
  [E('Proofread with Distributed Proofreaders', 'volunteer', u='https://www.pgdp.net'), READ]),
 ('hathi', 'HathiTrust', 'books', 'Ann Arbor', 'United States', NA, 42.2808, -83.7430, 2008, 'https://www.hathitrust.org',
  'Over 18 million volumes scanned from research libraries, millions of them in the public domain and free to read.', [READ]),
 ('dpla', 'Digital Public Library of America', 'national', 'Boston', 'United States', NA, 42.3601, -71.0589, 2013, 'https://dp.la',
  'Brings together tens of millions of items from American libraries, archives and museums in one search, with primary-source sets for teachers.', [READ]),
 ('perma', 'Perma.cc', 'web', 'Cambridge, MA', 'United States', NA, 42.3770, -71.1167, 2013, 'https://perma.cc',
  'Permanent links for courts and scholars, so a citation still works when the page it points to is gone; built by Harvard’s Library Innovation Lab.', [SAVE]),
 ('jstor', 'JSTOR and South Asia Open Archives', 'research', 'New York', 'United States', NA, 40.7128, -74.0060, 1995, 'https://www.jstor.org',
  'Back runs of scholarly journals and books, with free collections such as South Asia Open Archives of Indian-language periodicals and papers.',
  [E('South Asia Open Archives, free to all', 'online', u='https://www.jstor.org/site/saoa')]),
 ('arxiv', 'arXiv', 'research', 'Ithaca', 'United States', NA, 42.4534, -76.4735, 1991, 'https://arxiv.org',
  'The free preprint server where physicists, mathematicians and computer scientists post papers before (or instead of) journals; run by Cornell.', [READ]),
 ('loc-web', 'Library of Congress Web Archives', 'web', 'Washington, DC', 'United States', NA, 38.8887, -77.0047, 2000, 'https://www.loc.gov/web-archives/',
  'Saves websites on elections, events and public life, beside Chronicling America, its free archive of historic newspapers.', [READ]),
 ('pmc', 'PubMed Central', 'research', 'Bethesda', 'United States', NA, 38.9958, -77.0997, 2000, 'https://pmc.ncbi.nlm.nih.gov',
  'Millions of free full-text papers in medicine and the life sciences, kept by the US National Library of Medicine.', [READ]),
 ('bhl', 'Biodiversity Heritage Library', 'research', 'Washington, DC', 'United States', NA, 38.8913, -77.0261, 2006, 'https://www.biodiversitylibrary.org',
  'Old natural-history books and journals, with their plates of plants and animals, digitised by libraries round the world from the Smithsonian.', [READ, E('Help tag species names and illustrations', 'volunteer')]),
 ('canadiana', 'Canadiana', 'national', 'Ottawa', 'Canada', NA, 45.4215, -75.6972, 1978, 'https://www.canadiana.ca',
  'Millions of pages of Canada’s early printed heritage and archives, digitised by a non-profit of libraries.', [READ]),
 ('librivox', 'LibriVox', 'books', 'Montreal', 'Canada', NA, 45.5017, -73.5673, 2005, 'https://librivox.org',
  'Free audiobooks of public-domain books, read aloud by volunteers around the world.', [E('Record a chapter', 'volunteer'), E('Listen online', 'online')]),

 # Latin America
 ('dloc', 'Digital Library of the Caribbean', 'digital', 'Miami', 'United States', LA, 25.7562, -80.3755, 2004, 'https://dloc.com',
  'Newspapers, laws, maps and books from across the Caribbean, digitised by partner libraries and run from Florida International University.', [READ]),
 ('hemeroteca', 'Hemeroteca Digital Brasileira', 'national', 'Rio de Janeiro', 'Brazil', LA, -22.9097, -43.1751, None, 'https://bndigital.bn.gov.br/hemeroteca-digital/',
  'Two centuries of Brazilian newspapers and magazines, searchable by word, from the Biblioteca Nacional.', [READ]),
 ('scielo', 'SciELO', 'research', 'São Paulo', 'Brazil', LA, -23.5505, -46.6333, 1997, 'https://scielo.org',
  'A network of open-access journals from Latin America, Spain, Portugal and South Africa, started in Brazil.', [READ]),
 ('redalyc', 'Redalyc', 'research', 'Toluca', 'Mexico', LA, 19.2826, -99.6557, 2002, 'https://www.redalyc.org',
  'Open-access journals from Latin America, free to read and free to publish in, run by the Autonomous University of the State of Mexico.', [READ]),
 ('memoriachilena', 'Memoria Chilena', 'national', 'Santiago', 'Chile', LA, -33.4420, -70.6450, 2001, 'https://www.memoriachilena.gob.cl',
  'Chile’s history and culture in books, photographs and recordings, put online by the Biblioteca Nacional de Chile.', [READ]),

 # Africa and the Middle East
 ('ba-ia', 'Bibliotheca Alexandrina Internet Archive', 'web', 'Alexandria', 'Egypt', AF, 31.2089, 29.9092, 2002, 'https://www.bibalex.org',
  'A mirror of the Internet Archive’s Wayback Machine, kept in the new Library of Alexandria as a second home for the web.', [E('The library open to visitors', 'open')]),
 ('qdl', 'Qatar Digital Library', 'manuscripts', 'Doha', 'Qatar', AF, 25.3170, 51.4400, 2014, 'https://www.qdl.qa',
  'Arabic manuscripts and British records of the Gulf, digitised with the British Library and free in Arabic and English.', [READ]),
 ('disa', 'Digital Innovation South Africa', 'digital', 'Durban', 'South Africa', AF, -29.8670, 30.9800, 1997, 'https://disa.ukzn.ac.za',
  'Anti-apartheid newspapers, pamphlets and posters, digitised at the University of KwaZulu-Natal.', [READ]),
 ('asb-za', 'African Storybook', 'books', 'Johannesburg', 'South Africa', AF, -26.1900, 28.0300, 2013, 'https://www.africanstorybook.org',
  'Free picture books for children in over two hundred African languages, which teachers and parents can translate and print.', [E('Translate a storybook', 'volunteer')]),

 # Oceania
 ('trove', 'Trove', 'national', 'Canberra', 'Australia', OC, -35.2966, 149.1295, 2009, 'https://trove.nla.gov.au',
  'The National Library of Australia’s search of newspapers, books, pictures and the Australian Web Archive, whose PANDORA began in 1996.',
  [E('Correct newspaper text', 'volunteer'), READ]),
 ('austlii', 'AustLII', 'research', 'Sydney', 'Australia', OC, -33.8830, 151.2010, 1995, 'https://www.austlii.edu.au',
  'Free Australian law: legislation and court decisions online, a model for free-law institutes from India to Africa.', [READ]),
 ('paperspast', 'Papers Past', 'national', 'Wellington', 'New Zealand', OC, -41.2765, 174.7781, 2001, 'https://paperspast.natlib.govt.nz',
  'New Zealand newspapers, magazines, letters and parliamentary papers, including Māori-language newspapers, from the National Library.', [READ]),
]

GOV = {'ndli', 'dli', 'indianculture', 'shodhganga', 'abhilekh', 'nmm', 'tamilvu', 'ndl-dc', 'cadal', 'nlb-sg', 'gallica', 'delpher', 'swh', 'persee', 'hal', 'ukwa', 'eap',
       'arquivo', 'netarkivet', 'polona', 'bdh', 'mdz', 'zenodo', 'digivatlib', 'loc-web', 'pmc', 'hemeroteca', 'redalyc', 'memoriachilena', 'ba-ia', 'qdl', 'trove', 'paperspast'}

# Days when people read, scan and save the web together.
DAYS = [
 E('Public Domain Day (1 January): a new year of books free to all', 'day', 1),
 E('#1Lib1Ref: librarians add citations to Wikipedia', 'day', 1, None, 'https://meta.wikimedia.org/wiki/The_Wikipedia_Library/1Lib1Ref'),
 E('Open Data Day', 'day', 3, None, 'https://opendataday.org'),
 E('World Book and Copyright Day (23 April)', 'day', 4, None, 'https://www.unesco.org/en/days/world-book-and-copyright'),
 E('International Literacy Day (8 September)', 'day', 9),
 E('International Day for Universal Access to Information (28 September)', 'day', 9),
 E('International Open Access Week', 'day', 10, None, 'https://www.openaccessweek.org'),
 E('World Day for Audiovisual Heritage (27 October)', 'day', 10),
 E('World Digital Preservation Day (first Thursday of November)', 'day', 11, None, 'https://www.dpconline.org'),
]

# One thing each keeps that a visitor would not expect: shown on the Treasures deck, the place of the day and the back of each card.
TREASURE = {
    'ia': 'The Wayback Machine: hundreds of billions of web pages saved since 1996.',
    'pg': 'Its first e-book, typed in 1971: the US Declaration of Independence.',
    'arxiv': 'Grigori Perelman’s proof of the Poincaré conjecture, posted here in 2002 and never sent to a journal.',
    'ba-ia': 'A second copy of the web’s memory, kept in Alexandria, beside the sea where the ancient library stood.',
    'e-codices': 'The Plan of Saint Gall, the only surviving architectural drawing from the early Middle Ages.',
    'digivatlib': 'Codex Vaticanus, one of the oldest nearly complete Bibles, from the 4th century, every page online.',
    'trove': 'Hundreds of millions of lines of old newspaper text, corrected one line at a time by volunteers.',
    'aozora': 'Natsume Sōseki’s novels, typed in by volunteers so that anyone can read them free.',
    'swh': 'The source code of the Apollo 11 guidance computer, saved alongside billions of other files.',
}

APPROX = {'pg': 'country', 'noolaham': 'country'}

def build(out):
    keys = 'id name kind city country region lat lon founded url about events'.split()
    rows = [dict(zip(keys, r)) for r in A]
    ids = [r['id'] for r in rows]
    assert len(ids) == len(set(ids)), 'duplicate id'
    assert not (GOV - set(ids)), GOV - set(ids)
    assert not (set(TREASURE) - set(ids)), set(TREASURE) - set(ids)
    for r in rows:
        assert r['kind'] in {'web', 'national', 'books', 'research', 'manuscripts', 'languages', 'digital'}, r['id']
        if r['id'] in APPROX: r['approx'] = APPROX[r['id']]
        if r['id'] in TREASURE: r['treasure'] = TREASURE[r['id']]
        r['own'] = 'government' if r['id'] in GOV else 'private'
        assert -90 <= r['lat'] <= 90 and -180 <= r['lon'] <= 180, r['id']
        for e in r['events']:
            assert e.get('m') is None or 1 <= e['m'] <= 12, r['id']
    json.dump({'digital': [{k: v for k, v in r.items() if v is not None} for r in rows], 'days': DAYS}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(rows), 'digital libraries', len({r['country'] for r in rows}), 'countries')

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'data/digital.json')
