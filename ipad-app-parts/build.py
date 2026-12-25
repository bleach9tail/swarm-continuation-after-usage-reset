# Builds the iPad app from the game folder:  python3 build.py <npm folder>
import hashlib, json, os, re, shutil, sys
G, O, H, N = *(lambda h: (os.path.dirname(h) + '/island-game', h + '/build', h))(os.path.dirname(os.path.abspath(__file__))), sys.argv[1]
shutil.rmtree(O, ignore_errors=True); shutil.copytree(G, O); os.makedirs(O + '/lib')
shutil.copy(N + '/x_three-0.147.0.tgz/package/build/three.min.js', O + '/lib/'); shutil.copy(N + '/x_three-0.147.0.tgz/package/LICENSE', O + '/lib/three-LICENSE.txt')
R, M = N + '/x_fontsource-m-plus-rounded-1c-5.3.1.tgz/package/', N + '/x_fontsource-mochiy-pop-one-5.3.1.tgz/package/'
for w in (500, 700, 800): shutil.copy(f'{R}files/m-plus-rounded-1c-latin-{w}-normal.woff2', f'{O}/lib/round-{w}.woff2')
shutil.copy(M + 'files/mochiy-pop-one-latin-400-normal.woff2', O + '/lib/mochiy.woff2'); shutil.copy(R + 'LICENSE', O + '/lib/round-LICENSE.txt'); shutil.copy(M + 'LICENSE', O + '/lib/mochiy-LICENSE.txt')
for f in ('app.css', 'app.js', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'): shutil.copy(f'{H}/{f}', O)
s = open(O + '/index.html').read()
def r(p, b):
    global s; s, n = re.subn(p, lambda _: b, s); assert n == 1, (p, n)
r(r'<meta name="claude:search"[^>]*>\n', ''); r(r'<link rel="stylesheet" href="https://fonts[^>]*>\n', '')
r(r'<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="app.css">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="icon-180.png">\n<link rel="icon" href="icon-192.png">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n<meta name="apple-mobile-web-app-title" content="Sunny Islands">\n<meta name="theme-color" content="#39b9ec">\n<meta name="robots" content="noindex">')
r(r'https://cdn\.jsdelivr\.net/npm/three@0\.147\.0/build/three\.min\.js', 'lib/three.min.js'); r(r'<script src="game.js"></script>', '<script src="game.js"></script>\n<script src="app.js"></script>')
assert not re.search(r'(src|href)="https?:', s); open(O + '/index.html', 'w').write(s)
fs = sorted(os.path.relpath(os.path.join(d, f), O) for d, _, l in os.walk(O) for f in l); h = hashlib.sha1()
for f in fs: h.update(open(O + '/' + f, 'rb').read())
t = open(H + '/sw.js').read(); h.update(t.encode()); L = ['./'] + [f for f in fs if f != 'index.html' and 'LICENSE' not in f]
open(O + '/sw.js', 'w').write(t.replace('__VERSION__', h.hexdigest()[:10]).replace('__FILES__', json.dumps(L))); open(O + '/.nojekyll', 'w').close(); print(len(L), 'files', h.hexdigest()[:10])
