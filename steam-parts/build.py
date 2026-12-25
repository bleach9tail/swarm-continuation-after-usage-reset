# Makes the computer version for Steam from the game folder:  (cd deps && npm install), then python3 build.py win32 [linux]
import os, re, shutil, subprocess, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); G, M = os.path.dirname(H) + '/island-game', H + '/deps'; N = M + '/node_modules'; O = H + '/app'; B = H + '/build'
shutil.rmtree(O, ignore_errors=True); os.makedirs(O); shutil.copytree(G, O + '/game'); L = O + '/game/lib'; os.makedirs(L)
shutil.copy(N + '/three/build/three.min.js', L); 
# three.js waits for every surface one by one; with these small changes it asks for all of them at once and only waits when it needs one
t = open(L + '/three.min.js').read()
for a, b, n in (("const p=h.getUniforms(),m=ss.seqWithValue(p.seq,u);return n.currentProgram=h,n.uniformsList=m,h}", "return n.currentProgram=h,n.uniformsList=null,h}", 1), ("ss.upload(xt,_.uniformsList,R,$)", "ss.upload(xt,_.uniformsList||(_.uniformsList=ss.seqWithValue(_.currentProgram.getUniforms().seq,_.uniforms)),R,$)", 2)):
    assert t.count(a) == n, (a, t.count(a)); t = t.replace(a, b)
open(L + '/three.min.js', 'w').write(t); shutil.copy(N + '/three/LICENSE', L + '/three-LICENSE.txt')
R, Q = N + '/@fontsource/m-plus-rounded-1c/', N + '/@fontsource/mochiy-pop-one/'
for w in (500, 700, 800): shutil.copy(f'{R}files/m-plus-rounded-1c-latin-{w}-normal.woff2', f'{L}/round-{w}.woff2')
shutil.copy(Q + 'files/mochiy-pop-one-latin-400-normal.woff2', L + '/mochiy.woff2'); shutil.copy(R + 'LICENSE', L + '/round-LICENSE.txt'); shutil.copy(Q + 'LICENSE', L + '/mochiy-LICENSE.txt')
for f in ('main.js', 'preload.js', 'package.json', 'steam.json'): shutil.copy(f'{H}/{f}', O)
for f in ('pc.js', 'pc.css', 'CREDITS.txt'): shutil.copy(f'{H}/{f}', O + '/game')
ic = Image.open(os.path.dirname(H) + '/ipad-app-parts/icon-512.png').convert('RGBA'); ic.resize((256, 256), Image.LANCZOS).save(H + '/icon.ico', sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)]); ic.save(O + '/icon.png')
s = open(O + '/game/index.html').read()
def r(p, b):
    global s; s, n = re.subn(p, lambda _: b, s); assert n == 1, (p, n)
r(r'<meta name="claude:search"[^>]*>\n', ''); r(r'<link rel="stylesheet" href="https://fonts[^>]*>\n', ''); r(r'<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="pc.css">')
r(r'https://cdn\.jsdelivr\.net/npm/three@0\.147\.0/build/three\.min\.js', 'lib/three.min.js'); r(r'<script src="pad.js"></script>', '<script src="pad.js"></script>\n<script src="pc.js"></script>')
assert not re.search(r'(src|href)="https?:', s); open(O + '/game/index.html', 'w').write(s)
os.makedirs(O + '/node_modules'); shutil.copytree(M + '/node_modules/steamworks.js', O + '/node_modules/steamworks.js')
for p in sys.argv[1:]: subprocess.run(['node', M + '/node_modules/@electron/packager/bin/electron-packager.mjs', O, 'Sunny Family Islands', '--platform=' + p, '--arch=x64', '--electron-version=45.8.2', '--out=' + B, '--overwrite', '--icon=' + H + '/icon.ico', '--no-prune', '--asar.unpackDir=node_modules/steamworks.js/**', '--app-copyright=Sunny Family Islands', '--win32metadata.CompanyName=Sunny Family Islands', '--win32metadata.FileDescription=Sunny Family Islands', '--win32metadata.ProductName=Sunny Family Islands'], check=True)
# languages of the window itself and Steam parts for other computers are not needed, so the draft stays small
for p in sys.argv[1:]:
    w = f'{B}/Sunny Family Islands-{p}-x64'
    for x in os.listdir(w + '/locales'):
        if not x.startswith('en-'): os.remove(f'{w}/locales/{x}')
    for d, _, fs in os.walk(w + '/resources'):
        for keep, other in (('win32', ('linux', 'osx', 'darwin')), ('linux', ('win', 'osx', 'darwin'))):
            if p == keep and d.endswith('/dist'):
                for x in os.listdir(d):
                    if x.startswith(other) and os.path.isdir(f'{d}/{x}'): shutil.rmtree(f'{d}/{x}')
if 'win32' in sys.argv[1:]: shutil.copy(H + '/start-here.txt', B + '/Sunny Family Islands-win32-x64/START HERE.txt')
