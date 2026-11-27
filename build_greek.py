# -*- coding: utf-8 -*-
"""Build the Greek version of the word game from the English reference."""
import json, re, sys

SRC = '/home/user/greek-word-game/ref/index.html'
DST = '/home/user/greek-word-game/index.html'
DATA_JSON = '/home/user/greek-word-game/ref/greek_data.json'

errors = []
def rep(html, old, new, count=1, label=''):
    n = html.count(old)
    if n != count:
        errors.append(f'[{label or old[:60]}] expected {count}, found {n}')
        return html
    return html.replace(old, new, count)

html = open(SRC, encoding='utf-8').read()
orig_len = len(html)

# ── 1. DATA line: rebuild from greek_data.json with patched meta ──────────
data = json.load(open(DATA_JSON, encoding='utf-8'))
# meta is authored by ref/build_corpus.py (computed counts) — keep it as-is
data_line = 'const DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
lines = html.split('\n')
data_idx = [i for i, l in enumerate(lines) if l.startswith('const DATA = {')]
assert len(data_idx) == 1, f'DATA line not found: {data_idx}'
lines[data_idx[0]] = data_line
html = '\n'.join(lines)

# ── 2. <head> ──────────────────────────────────────────────────────────────
html = rep(html, '<html lang="en" data-theme="light">', '<html lang="el" data-theme="light">', label='html lang')
html = rep(html,
    '<meta name="description" content="An English word guessing game. Guess 4, 5, or 6 letter words in six tries, with four difficulty levels.">',
    '<meta name="description" content="Ένα ελληνικό παιχνίδι μαντεψίματος λέξεων. Μαντέψτε λέξεις 4, 5 ή 6 γραμμάτων σε έξι προσπάθειες.">',
    label='meta desc')
html = rep(html,
    '<title>English Word Game · Wordplay</title>',
    '<title>Λεξοπαιχνίδι · Ελληνικό παιχνίδι λέξεων</title>', label='title')
html = rep(html,
    '''<!-- ── favicon ─────────────────────────────────────────────────── -->
<!-- The artwork exactly as drawn — ring, cross and the ENGLISH wordmark — traced
     to vector (favicon.svg), with .ico / PNG fallbacks for browsers without SVG
     favicon support. Note: below ~48 px the wordmark turns to texture; that is a
     property of 16- and 32-pixel grids, not of these files. -->
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48">''',
    '''<!-- ── favicon ─────────────────────────────────────────────────── -->
<!-- The same emblem as the source artwork, with the Ελληνικά wordmark. -->
<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48">''', label='favicon block')

# ── 3. <body> static chrome ────────────────────────────────────────────────
repls = [
    ('<button class="iconbtn" id="btnStory" aria-label="Notes" title="Notes">✎</button>',
     '<button class="iconbtn" id="btnStory" aria-label="Σημειώσεις" title="Σημειώσεις">✎</button>'),
    ('<button class="iconbtn" id="btnHelp" aria-label="Help" title="How to play">?</button>',
     '<button class="iconbtn" id="btnHelp" aria-label="Βοήθεια" title="Πώς παίζεται">?</button>'),
    ('<b data-i18n="title">WORDPLAY</b>', '<b data-i18n="title">ΛΕΞΟΠΑΙΧΝΙΔΙ</b>'),
    ('<small data-i18n="subtitle">ENGLISH WORD GAME</small>', '<small data-i18n="subtitle">ΕΛΛΗΝΙΚΟ ΠΑΙΧΝΙΔΙ ΛΕΞΕΩΝ</small>'),
    ('<button class="iconbtn" id="btnStats" aria-label="Statistics" title="Statistics">▤</button>',
     '<button class="iconbtn" id="btnStats" aria-label="Στατιστικά" title="Στατιστικά">▤</button>'),
    ('<button class="iconbtn" id="btnSettings" aria-label="Settings" title="Settings">⚙</button>',
     '<button class="iconbtn" id="btnSettings" aria-label="Ρυθμίσεις" title="Ρυθμίσεις">⚙</button>'),
    ('aria-label="Word length"', 'aria-label="Μήκος λέξης"'),
    ('aria-label="Difficulty"', 'aria-label="Δυσκολία"'),
    ('aria-label="Game mode"', 'aria-label="Τρόπος παιχνιδιού"'),
    ('aria-label="Word grid"', 'aria-label="Πλέγμα λέξης"'),
    ('aria-label="On-screen keyboard"', 'aria-label="Εικονικό πληκτρολόγιο"'),
    ('.seg.tiers button{font-size:10.5px; letter-spacing:.02em}',
     '.seg.tiers button{font-size:9.5px; letter-spacing:0; padding:6px 3px}'),
    ('aria-label="Close"', 'aria-label="Κλείσιμο"'),
    ('<span data-i18n="howToPlay">How to play</span>', '<span data-i18n="howToPlay">Πώς παίζεται</span>'),
    ('<p data-i18n="rulesIntro">Guess the hidden English word in six tries. Each guess must be a valid word of the selected length.</p>',
     '<p data-i18n="rulesIntro">Μαντέψτε την κρυφή ελληνική λέξη σε έξι προσπάθειες. Κάθε προσπάθεια πρέπει να είναι έγκυρη λέξη του επιλεγμένου μήκους.</p>'),
    ('<div class="ex"><i class="c">C</i><i class="p">R</i><i class="a">T</i><i class="a">E</i></div>',
     '<div class="ex"><i class="c">Σ</i><i class="p">Η</i><i class="a">Μ</i><i class="a">Α</i></div>'),
    ('<li data-i18n="ruleCorrect">Burgundy: the letter is correct and in the right place.</li>',
     '<li data-i18n="ruleCorrect">Σκοτεινό μωβ: το γράμμα είναι σωστό και στη σωστή θέση.</li>'),
    ('<li data-i18n="rulePresent">Rose: the letter is in the word, but in a different place.</li>',
     '<li data-i18n="rulePresent">Ανοιχτό μωβ: το γράμμα υπάρχει στη λέξη, αλλά σε άλλη θέση.</li>'),
    ('<li data-i18n="ruleAbsent">Gray: the letter is not in the word.</li>',
     '<li data-i18n="ruleAbsent">Γκρι: το γράμμα δεν υπάρχει στη λέξη.</li>'),
    ('<li data-i18n="ruleRepeat">Repeated letters are scored one at a time.</li>',
     '<li data-i18n="ruleRepeat">Τα επαναλαμβανόμενα γράμματα βαθμολογούνται ένα-ένα.</li>'),
    ('<button class="btn alt" id="btnStoryCopy" data-i18n="storyCopy">Copy</button>',
     '<button class="btn alt" id="btnStoryCopy" data-i18n="storyCopy">Αντιγραφή</button>'),
    ('<button class="btn ghost" id="btnStoryClear" data-i18n="storyClear">Clear</button>',
     '<button class="btn ghost" id="btnStoryClear" data-i18n="storyClear">Εκκαθάριση</button>'),
    ('<small data-i18n="played">played</small>', '<small data-i18n="played">παιχνίδια</small>'),
    ('<small data-i18n="winrate">win rate</small>', '<small data-i18n="winrate">ποσοστό νίκης</small>'),
    ('<small data-i18n="streak">streak</small>', '<small data-i18n="streak">σερί</small>'),
    ('<small data-i18n="maxstreak">best streak</small>', '<small data-i18n="maxstreak">καλύτερο σερί</small>'),
    ('<div class="muted" data-i18n="distTitle">Guess distribution</div>',
     '<div class="muted" data-i18n="distTitle">Κατανομή προσπαθειών</div>'),
    ('<button class="btn" id="btnNewGame" data-i18n="newGame">New game</button>',
     '<button class="btn" id="btnNewGame" data-i18n="newGame">Νέο παιχνίδι</button>'),
    ('<span data-i18n="setTheme">Theme</span>', '<span data-i18n="setTheme">Θέμα</span>'),
    ('<option value="dark" data-i18n="dark">Dark</option>', '<option value="dark" data-i18n="dark">Σκούρο</option>'),
    ('<option value="light" data-i18n="light">Light</option>', '<option value="light" data-i18n="light">Φωτεινό</option>'),
    ('<span data-i18n="setStrict">Check guesses against the dictionary</span>',
     '<span data-i18n="setStrict">Έλεγχος των προσπαθειών με το λεξικό</span>'),
    ('<p class="muted" data-i18n="strictNote">When enabled, guesses must be in the built-in English word list. Turn it off to allow any letter combination.</p>',
     '<p class="muted" data-i18n="strictNote">Όταν είναι ενεργό, οι προσπάθειες πρέπει να υπάρχουν στην ενσωματωμένη ελληνική λίστα λέξεων. Απενεργοποιήστε το για να επιτρέπεται οποιοσδήποτε συνδυασμός γραμμάτων.</p>'),
    ('<span data-i18n="storyTitle">Notes</span>', '<span data-i18n="storyTitle">Σημειώσεις</span>'),
    ('<span data-i18n="stats">Statistics</span>', '<span data-i18n="stats">Στατιστικά</span>'),
    ('<span data-i18n="settings">Settings</span>', '<span data-i18n="settings">Ρυθμίσεις</span>'),
    ('<button class="btn" id="btnShare" data-i18n="share">Share</button>',
     '<button class="btn" id="btnShare" data-i18n="share">Κοινή χρήση</button>'),
    ('<button class="btn alt" id="btnAgain" data-i18n="playAgain">Play again</button>',
     '<button class="btn alt" id="btnAgain" data-i18n="playAgain">Παίξε ξανά</button>'),
    ('<a class="btn ghost" id="btnDict" target="_blank" rel="noopener" data-i18n="definition" style="text-decoration:none;text-align:center">Dictionary</a>',
     '<a class="btn ghost" id="btnDict" target="_blank" rel="noopener" data-i18n="definition" style="text-decoration:none;text-align:center">Λεξικό</a>'),
]
for old, new in repls:
    cnt = 5 if old == 'aria-label="Close"' else 1
    html = rep(html, old, new, count=cnt, label=old[:60])

# ── 4. license-credits details block ───────────────────────────────────────
m = re.search(r'<details class="license-credits">.*?</details>', html, re.DOTALL)
assert m, 'license-credits block not found'
license_new = '''<details class="license-credits">
      <summary>Αναφορά πηγών και άδεια</summary>
      <p>Η λίστα λέξεων φτιάχτηκε από δεδομένα συχνοτήτων OpenSubtitles 2018 και επικυρώθηκε με το ελληνικό hunspell λεξικό el_GR του LibreOffice. Κανένα εξωτερικό αρχείο δεν φορτώνεται κατά τη διάρκεια του παιχνιδιού.</p><p>Η κατάταξη σε επίπεδα έγινε με βάση τη συχνότητα εμφάνισης: μέσα σε κάθε μήκος λέξης οι λέξεις χωρίστηκαν σε τρίτα (Εύκολο / Μέτριο / Δύσκολο). Κύρια ονόματα, τοποθεσίες, ξένα μεταγλωττισμένα ονόματα και μη τυπικές μορφές μεταφέρθηκαν στο επίπεδο Αδύνατο (οι 1.500 πιο συχνές ανά μήκος κατά συχνότητα· σπανιότερες μη τυπικές αποδόσεις δεν περιλαμβάνονται).</p><p>Οι τόνοι και τα διαλυτικά αφαιρέθηκαν κατά την ομαλοποίηση (τελικό σίγμα ς → σ), οπότε η ίδια λέξη γράφεται πάντα με έναν τρόπο κατά το παιχνίδι. Ο σύνδεσμος «Λεξικό» δείχνει την τονισμένη μορφή του λήμματος στο ελληνικό Βικιλεξικό.</p>
<pre>Πηγές:
  • Συχνότητες: OpenSubtitles 2018 (hermitdave/FrequencyWords,
    content/2018/el/el_full.txt — 1.488.237 καταχωρίσεις), χρήση με
    αναφορά της πηγής.
  • Λεξικό επικύρωσης: el_GR hunspell, έργο LibreOffice
    (https://github.com/LibreOffice/dictionaries/tree/master/el_GR),
    άδεια GPL, αρχικός συντάκτης Steve Stavropoulos και συνεισφέροντες.

Επεξεργασία:
  • αφαίρεση τόνων και διαλυτικών (NFD αποσύνθεση)
  • τελικό σίγμα ς → σ
  • διατήρηση λέξεων 4–6 γραμμάτων με συχνότητα ≥ 10 εμφανίσεις
  • επικύρωση κάθε λέξης με το λεξικό el_GR
  • μη τυπικά λήμματα (κύρια ονόματα, τοποθεσίες, μεταγλωττισμένα ξένα ονόματα,
    ορθογραφικά λάθη) μεταφέρονται στο επίπεδο Αδύνατο — έως 1.500 ανά μήκος,
    κατά συχνότητα· τα υπόλοιπα δεν περιλαμβάνονται
  • κατάταξη ανά συχνότητα σε τρίτα για κάθε μήκος λέξης</pre>
    </details>'''
html = html[:m.start()] + license_new + html[m.end():]

# ── 5. strip Cloudflare artifacts ───────────────────────────────────────────
html = rep(html, '<script data-cfasync="false" src="/cdn-cgi/scripts/5c5dd728/cloudflare-static/email-decode.min.js"></script>', '', label='cf email-decode')
html, n_cf = re.subn(r'<script>\(function\(\)\{function c\(\).*?</script>', '', html, flags=re.DOTALL)
print('cloudflare challenge scripts removed:', n_cf)
if n_cf != 3: errors.append(f'expected 3 cloudflare challenge scripts, removed {n_cf}')

# ── 6. JS: comments, keyboard, normalization ───────────────────────────────
html = rep(html, '''   Wordplay — English word game logic
   Expects DATA from corpus.js (or const DATA inlined in the standalone
   build). No dependencies, no build step.''',
    '''   Λεξοπαιχνίδι — λογική του ελληνικού παιχνιδιού λέξεων
   Η DATA είναι ενσωματωμένη σε αυτό το αρχείο. Καμία εξάρτηση, κανένα βήμα build.''', label='js header 1')
html = rep(html, '''   Wordplay — English word game
   Data: frequency-screened and curated SCOWL English words; see Help > Credits''',
    '''   Λεξοπαιχνίδι — ελληνικό παιχνίδι λέξεων
   Δεδομένα: ελληνικές λέξεις με πηγή συχνοτήτων OpenSubtitles 2018,
   επικυρωμένες με το el_GR hunspell λεξικό· βλ. Βοήθεια > Αναφορές''', label='js header 2')

html = rep(html, '/* ---------- 2. English letters and keyboard ---------- */',
    '/* ---------- 2. Ελληνικά γράμματα και πληκτρολόγιο ---------- */', label='section 2')
html = rep(html, '/* ---------- 4. English interface text ---------- */',
    '/* ---------- 4. Ελληνικά κείμενα διεπαφής ---------- */', label='section 4')

html = rep(html, '''const KB_ROWS = [
  ["q","w","e","r","t","y","u","i","o","p"],
  ["a","s","d","f","g","h","j","k","l"],
  ["z","x","c","v","b","n","m"],
];''',
    '''const KB_ROWS = [
  ["ε","ρ","τ","υ","θ","ι","ο","π"],
  ["α","σ","δ","φ","γ","η","ξ","κ","λ"],
  ["ζ","χ","ψ","ω","β","ν","μ"],
];''', label='keyboard rows')

html = rep(html, '''const norm = (s) => String(s).toLowerCase();
function toTiles(word){ return norm(word).split(""); }
const isLetter = (ch) => /^[a-z]$/.test(ch);''',
    '''const norm = (s) => String(s).toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/ς/g, "σ");
function toTiles(word){ return norm(word).split(""); }
const isLetter = (ch) => /^[\\u0370-\\u03FF]$/.test(ch);''', label='norm/isLetter')

html = rep(html, 'const EXTRA = DATA.dictionary_extra || {}; // extra guessable words per length',
    'const EXTRA = DATA.dictionary_extra || {}; // extra guessable words per length\n'
    'const DISPLAY = (() => { const m = {}; Object.values(DATA.forms || {}).forEach(o => Object.assign(m, o)); return m; })(); // τονισμένη μορφή ανά ομαλοποιημένη λέξη\n'
    'const displayForm = (w) => DISPLAY[w] || w;', label='DISPLAY map')

html = html.replace('"englishwordgame:"', '"greekwordgame:"')
html = html.replace('toLocaleString("en-US")', 'toLocaleString("el-GR")')

# ── Maximize board + keyboard size ───────────────────────────────────────────
import sys as _sys
big = [
    # keyboard panel: wider on desktop
    ('--kb-width:min(100%, 760px);', '--kb-width:min(100%, 920px);', 1),
    ('  max-width:760px;', '  max-width:920px;', 1),
    # taller keys by default
    ('  --kh:40px;', '  --kh:52px;', 1),
    ('clamp(28px, 4.6vw, 40px)', 'clamp(30px, 5.6vw, 50px)', 1),
    ('clamp(28px, 3.2vw, 36px)', 'clamp(28px, 3.6vw, 42px)', 1),
    ('clamp(26px, 5vh, 34px)', 'clamp(28px, 5.5vh, 42px)', 1),
    # letter keys scale up
    ('font-size:clamp(15px,1.7vw,18px);', 'font-size:clamp(16px,1.9vw,23px);', 1),
    ('.key{border-radius:5px; font-size:clamp(13px,2.4vh,16px)}',
     '.key{border-radius:5px; font-size:clamp(14px,2.6vh,19px)}', 1),
    # initial (pre-JS) tile clamp: don't pre-shrink
    ('--tile:clamp(48px, 6vw, 88px);', '--tile:clamp(56px, 7vw, 112px);', 1),
    # JS: no upper caps — available width/height is the only limit
    ('const kw = Math.max(12, Math.min(64, w));',
     'const kw = Math.max(12, w);', 1),
    ('const size = Math.max(floor, Math.min(96, Math.floor(Math.min(byW, byH))));',
     'const size = Math.max(floor, Math.floor(Math.min(byW, byH)));', 1),
]
for old, new, cnt in big:
    html = rep(html, old, new, count=cnt, label='big:'+old[:40])

# Tile size must not depend on the selected length — use the widest (6-letter) board as the fixed reference
html = rep(html,
    'const byW = (availW - (cfg.len - 1) * rowGap) / cfg.len;',
    'const byW = (availW - (Math.max(...LENGTHS) - 1) * rowGap) / Math.max(...LENGTHS); /* tiles keep one size for 4/5/6 letters */',
    label='fixed tile width')


# ── 7. I18N block ───────────────────────────────────────────────────────────
start = html.index('const I18N = {')
end_marker = 'const t = (key) => I18N.en[key] || key;'
end = html.index(end_marker) + len(end_marker)
i18n_new = '''const I18N = {
  el: {
    title:"ΛΕΞΟΠΑΙΧΝΙΔΙ", subtitle:"ΕΛΛΗΝΙΚΟ ΠΑΙΧΝΙΔΙ ΛΕΞΕΩΝ",
    easy:"Εύκολο", medium:"Μέτριο", hard:"Δύσκολο", lm:"LM", impossible:"Αδύνατο",
    daily:"Ημερήσιο", practice:"Εξάσκηση",
    hintDaily:"Όλοι παίρνουν την ίδια λέξη", hintPractice:"Άπειρη εξάσκηση",
    hintDone:"Η σημερινή λέξη τελείωσε — πήγαινε σε Εξάσκηση για άλλη",
    howToPlay:"Πώς παίζεται",
    rulesIntro:"Μαντέψτε την κρυφή ελληνική λέξη σε έξι προσπάθειες. Κάθε προσπάθεια πρέπει να είναι έγκυρη λέξη του επιλεγμένου μήκους.",
    ruleCorrect:"Σκοτεινό μωβ: το γράμμα είναι σωστό και στη σωστή θέση.",
    rulePresent:"Ανοιχτό μωβ: το γράμμα υπάρχει στη λέξη, αλλά σε άλλη θέση.",
    ruleAbsent:"Γκρι: το γράμμα δεν υπάρχει στη λέξη.",
    ruleRepeat:"Τα επαναλαμβανόμενα γράμματα βαθμολογούνται ένα-ένα.",
    tierExplain:"Κάθε μήκος λέξης χωρίζεται σε Εύκολο, Μέτριο, Δύσκολο και Αδύνατο επίπεδο ανάλογα με τη συχνότητα. Το LM (learner's mode, λειτουργία μαθητή) αντλεί τις λέξεις από τις κανονικές Εύκολες, Μέτριες και Δύσκολες μαζί.",
    stats:"Στατιστικά", played:"παιχνίδια", winrate:"ποσοστό νίκης", streak:"σερί", maxstreak:"καλύτερο σερί",
    distTitle:"Κατανομή προσπαθειών", newGame:"Νέο παιχνίδι", settings:"Ρυθμίσεις",
    setTheme:"Θέμα", dark:"Σκούρο", light:"Φωτεινό",
    setStrict:"Έλεγχος των προσπαθειών με το λεξικό",
    strictNote:"Όταν είναι ενεργό, οι προσπάθειες πρέπει να υπάρχουν στην ενσωματωμένη ελληνική λίστα λέξεων. Απενεργοποιήστε το για να επιτρέπεται οποιοσδήποτε συνδυασμός γραμμάτων.",
    share:"Κοινή χρήση", playAgain:"Παίξε ξανά", definition:"Λεξικό",
    won:"Το βρήκες!", lost:"Λίγη περισσότερη τύχη την επόμενη φορά", wordWas:"Η λέξη ήταν",
    short:"Δεν υπάρχουν αρκετά γράμματα", unknown:"Δεν υπάρχει στο λεξικό", copied:"Αντιγράφηκε ✓",
    notEnough:"Δεν υπάρχουν λέξεις σε αυτό το μήκος", words:"λέξεις", letters:"γράμματα",
    shareTitle:"Λεξοπαιχνίδι",
    storyTitle:"Σημειώσεις", storyIntro:"Μια προσωπική σημείωση, αποθηκευμένη μόνο σε αυτή τη συσκευή.",
    storyHeadingPh:"Τίτλος", storyBodyPh:"Γράψτε εδώ",
    storyCopy:"Αντιγραφή", storyClear:"Εκκαθάριση", storyClearSure:"Διαγραφή των σημειώσεων;",
    storySaved:"Αποθηκεύτηκαν ✓", storyWords:"λέξεις", storyChars:"χαρακτήρες",
    linksTitle:"Αναφορές και σύνδεσμοι", aboutTitle:"Σχετικά με αυτή την έκδοση"
  }
};
let LANG = "el";
const t = (key) => I18N.el[key] || key;'''
html = html[:start] + i18n_new + html[end:]

# ── 8. showResult + dictionary link ─────────────────────────────────────────
html = rep(html, '  $("#resWord").textContent = S.answer;',
    '  $("#resWord").textContent = displayForm(S.answer);', label='resWord')
html = rep(html, 'https://en.wiktionary.org/wiki/${encodeURIComponent(S.answer)}',
    'https://el.wiktionary.org/wiki/${encodeURIComponent(displayForm(S.answer))}', label='wiktionary')

# BACKSPACE title and ENTER label
html = rep(html, 'del.textContent = "⌫"; del.title = "Backspace";',
    'del.textContent = "⌫"; del.title = "Διαγραφή χαρακτήρα";', label='backspace title')
html = rep(html, 'ent.textContent = "ENTER";', 'ent.textContent = "ΕΝΤΕΡ";', label='enter label')

# ── 9. renderCorpusInfo ─────────────────────────────────────────────────────
start = html.index('/* ---------- 14. corpus credits ---------- */')
end = html.index('/* ---------- 15. wiring ---------- */')
corpus_new = '''/* ---------- 14. corpus credits ---------- */
function renderCorpusInfo(){
  const total = LENGTHS.reduce((n, L) => n + TIERS.reduce((m, tr) => m + (POOLS[L][tr] || []).length, 0), 0);
  const byH = LENGTHS.map(L => `${L} ${t("letters")}: ${TIERS.reduce((n, tr) => n + (POOLS[L][tr] || []).length, 0).toLocaleString("el-GR")}`).join(" · ");
  $("#corpusInfo").innerHTML =
    `<b>${total.toLocaleString("el-GR")} πιθανές λέξεις απάντησης</b><br>` +
    `Το ενσωματωμένο λεξικό για τον έλεγχο αποδέχεται ${META.dictionary_words.toLocaleString("el-GR")} λέξεις.<br>` +
    `${byH}<br>` +
    `Η λίστα προέρχεται από τις συχνότητες OpenSubtitles 2018 (hermitdave/FrequencyWords, el_full.txt) και επικυρώθηκε με το ελληνικό hunspell λεξικό el_GR του LibreOffice.<br>` +
    `Μέσα σε κάθε μήκος, οι λέξεις κατατάχθηκαν ανά συχνότητα σε τρίτα (Εύκολο / Μέτριο / Δύσκολο). Τα μη τυπικά λήμματα (κύρια ονόματα, τοποθεσίες, ξένα μεταγλωττισμένα ονόματα, παρετυμολογίες και συχνά ορθογραφικά λάθη) μεταφέρθηκαν στο επίπεδο Αδύνατο (οι 1.500 πιο συχνές ανά μήκος κατά συχνότητα· σπανιότερες μη τυπικές αποδόσεις δεν περιλαμβάνονται).<br>` +
    `Αφαίρεση τόνων και διαλυτικών, τελικό σίγμα ς → σ. Ο σύνδεσμος «Λεξικό» δείχνει την τονισμένη μορφή του λήμματος.<br>` +
    `Λίστα λέξεων: <a href="https://github.com/LibreOffice/dictionaries/tree/master/el_GR" target="_blank" rel="noopener">el_GR hunspell (LibreOffice)</a>, άδεια GPL. Συχνότητες: <a href="https://github.com/hermitdave/FrequencyWords" target="_blank" rel="noopener">FrequencyWords</a> (OpenSubtitles 2018).<br>` +
    `Εντοπίστηκαν ${(META.impossible_words || 0).toLocaleString("el-GR")} μη τυπικά λήμματα, μεταφερμένα στο Αδύνατο.<br>` +
    `Δημιουργήθηκε ${META.generated}`;
}

'''
html = html[:start] + corpus_new + html[end:]

# ── 10. lang / boot / debug hook ───────────────────────────────────────────
html = rep(html, 'document.documentElement.lang = "en";', 'document.documentElement.lang = "el";', label='applyLang lang')
html = rep(html, '  LANG = "en";', '  LANG = "el";', label='boot LANG')
html = rep(html, 'window.ENGLISHWORDGAME', 'window.GREEKWORDGAME', label='debug hook')
html = rep(html, '/^[a-z]$/i.test(e.key)', '/^[\\u0370-\\u03FF]$/.test(e.key)', count=1, label='keydown regex')
html = rep(html, 'englishwordgame:story', 'greekwordgame:story', label='story storage comment')

# ── 11. theme: burgundy -> dark purple / light purple ───────────────────────
# The English reference still ships the burgundy palette; the Greek build
# re-themes it to dark purple (accent/correct) + light purple (present).
html = rep(html, '<meta name="theme-color" content="#8c2f39">', '<meta name="theme-color" content="#521a70">', label='theme-color meta')
html = rep(html, '<meta name="msapplication-TileColor" content="#8c2f39">', '<meta name="msapplication-TileColor" content="#521a70">', label='TileColor meta')
html = rep(html, 'claret accent', 'dark-purple accent', label='accent comment')
html = rep(html, '--accent:#8c2f39;', '--accent:#521a70;', label='accent light')
html = rep(html, '--correct:#8e293b;', '--correct:#451661;', count=2, label='correct')
html = rep(html, '--present:#c58a83;', '--present:#c292e8;', count=2, label='present')
html = rep(html, '--accent:#c4676d;', '--accent:#b278dc;', label='accent dark')
html = rep(html, '🟥', '🟪', label='share correct emoji')
html = rep(html, '🟧', '🟣', label='share present emoji')

# ── 12. final sanity checks ────────────────────────────────────────────────
for bad in ['englishwordgame', 'ENGLISH WORD GAME', 'ENGLISHWORDGAME', 'SCOWL', 'wordfreq',
            'cdn-cgi', 'en.wiktionary', 'CF$cv', 'challenge-platform', 'Wordplay — English']:
    if bad.lower() in html.lower():
        errors.append(f'residual English/CF marker: {bad}')
print('bytes in:', orig_len, '-> out:', len(html))

if errors:
    print('\nERRORS:')
    for e in errors: print(' -', e)
    sys.exit(1)

open(DST, 'w', encoding='utf-8').write(html)
print('written', DST)
