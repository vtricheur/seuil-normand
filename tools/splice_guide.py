"""Insère un guide généré par build.py dans le site en ligne (site/) sans régénérer les autres pages.
Usage : python3 tools/splice_guide.py <slug> <fichier_genere.html> <gabarit_en_ligne.html>
"""
import sys, re, html
slug, gen_p, tpl_p = sys.argv[1:4]
gen = open(gen_p, encoding="utf-8").read(); tpl = open(tpl_p, encoding="utf-8").read()
def cut(s, a, b, incl_b=True):
    i = s.index(a); j = s.index(b, i)
    return s[i:j + (len(b) if incl_b else 0)]
# head : on garde le gabarit en ligne, en remplaçant les balises propres à la page
g_head = gen[:gen.index("</head>")]; t_head = tpl[:tpl.index("</head>")]
for pat in [r"<title>.*?</title>", r'<meta name="description" content=".*?">', r'<link rel="canonical" href=".*?">',
            r'<meta property="og:title" content=".*?">', r'<meta property="og:description" content=".*?">', r'<meta property="og:url" content=".*?">']:
    new = re.search(pat, g_head).group(0); t_head = re.sub(pat, lambda m: new, t_head, count=1)
body_t = tpl[tpl.index("</head>"):]
ld_g = cut(gen, "<body>\n", "<header", False)
ld_t = cut(body_t, "<body>\n", "<header", False)
main_g = cut(gen, "<main><div class=\"wrap\">", "</aside></div>\n</div>")
main_t = cut(body_t, "<main><div class=\"wrap\">", "</aside></div>\n</div>")
main_g = main_g.replace('<a href="index.html">Accueil</a>', '<a href="/">Accueil</a>')
body = body_t.replace(ld_t, ld_g, 1).replace(main_t, main_g, 1)
# formulaire : produit présélectionné
body = re.sub(r'(id="p-[a-z-]+") checked', r'\1', body)
prod = re.search(r'<a class="btn ghost" href="([a-z-]+)\.html">Voir la page', main_g).group(1)
body = body.replace(f'id="p-{prod}"', f'id="p-{prod}" checked', 1)
out = t_head + body
assert slug in out and out.count("<main>") == 1
open(f"site/{slug}.html", "w", encoding="utf-8").write(out)
print("ok", len(out))
