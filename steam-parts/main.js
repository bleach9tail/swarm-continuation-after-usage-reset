// Sunny Family Islands for the computer and Steam: opens the game in its own full window and keeps the saved games as real files.
const { app, BrowserWindow, ipcMain, protocol, net, screen, shell, Menu } = require('electron'), path = require('path'), fs = require('fs'), { pathToFileURL } = require('url');
const GAME = path.join(__dirname, 'game'), cfg = JSON.parse(fs.readFileSync(path.join(__dirname, 'steam.json'), 'utf8'));
let steam = null, win = null; app.setName('Sunny Family Islands');
if (process.env.SFI_DATA) app.setPath('userData', process.env.SFI_DATA);
app.commandLine.appendSwitch('disable-features', 'CalculateNativeWinOcclusion'); /* Windows sometimes thinks a game on the TV is covered up, and then slows it down and silences it */ app.commandLine.appendSwitch('force_high_performance_gpu'); app.commandLine.appendSwitch('ignore-gpu-blocklist'); app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
if (cfg.appId) try { const sw = require('steamworks.js'); if (app.isPackaged && sw.restartAppIfNecessary(cfg.appId)) app.exit(0); steam = sw.init(cfg.appId); sw.electronEnableSteamOverlay(); } catch (e) { console.log('Playing without Steam:', e.message); }
if (!app.requestSingleInstanceLock()) app.quit(); app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
protocol.registerSchemesAsPrivileged([{ scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);

// ---------- saved games: one file each, and the copy before it, so a power cut never loses a family ----------
const DIR = () => path.join(app.getPath('userData'), 'saves'), okId = id => /^[\w-]{1,80}$/.test(id), file = id => path.join(DIR(), id + '.json');
const readOne = f => { for (const p of [f, f + '.bak']) try { const t = fs.readFileSync(p, 'utf8'); JSON.parse(t); return t; } catch { } return null; };
ipcMain.on('saves', e => { const o = {}; try { fs.mkdirSync(DIR(), { recursive: true }); for (const f of new Set(fs.readdirSync(DIR()).filter(f => /\.json(\.bak)?$/.test(f)).map(f => f.replace(/\.json(\.bak)?$/, '')))) { const t = okId(f) && readOne(file(f)); if (t) o[f] = t; } } catch { } e.returnValue = o; });
ipcMain.on('save', (e, id, json) => { if (!okId(id) || typeof json !== 'string' || json.length > 3e7) return; try { fs.mkdirSync(DIR(), { recursive: true }); const f = file(id); fs.writeFileSync(f + '.new', json); try { fs.copyFileSync(f, f + '.bak'); } catch { } fs.renameSync(f + '.new', f); } catch (x) { console.log('save failed', x.message); } });
ipcMain.on('unsave', (e, id) => { if (okId(id)) for (const x of ['', '.bak']) try { fs.unlinkSync(file(id) + x); } catch { } });

// ---------- the window ----------
const setF = () => path.join(app.getPath('userData'), 'window.json'); let set = { full: true, tv: true }; const keep = () => { try { fs.writeFileSync(setF(), JSON.stringify(set)); } catch { } };
const fit = () => { if (!win || win.isDestroyed()) return; const h = win.getContentBounds().height; win.webContents.setZoomFactor(Math.min(4, Math.max(.75, h / (set.tv ? 720 : 1000)))); }; // everything is as big as it should be from the couch, on every TV
ipcMain.handle('get', () => ({ ...set, steam: !!steam })); ipcMain.on('full', (e, v) => { set.full = !!v; keep(); win.setFullScreen(set.full); }); ipcMain.on('tv', (e, v) => { set.tv = !!v; keep(); fit(); }); ipcMain.on('quit', () => app.quit());
ipcMain.on('award', (e, n) => { try { if (steam && /^[A-Z_]{3,40}$/.test(n) && !steam.achievement.isActivated(n)) steam.achievement.activate(n); } catch { } });
app.whenReady().then(() => {
  try { set = { ...set, ...JSON.parse(fs.readFileSync(setF(), 'utf8')) }; } catch { } Menu.setApplicationMenu(null);
  protocol.handle('app', r => { const u = new URL(r.url), f = path.normalize(path.join(GAME, decodeURIComponent(u.pathname === '/' ? '/index.html' : u.pathname))); return f.startsWith(GAME + path.sep) ? net.fetch(pathToFileURL(f).toString()) : new Response('', { status: 403 }); });
  const a = screen.getPrimaryDisplay().workAreaSize; win = new BrowserWindow({ width: Math.min(1600, a.width), height: Math.min(900, a.height), minWidth: 640, minHeight: 400, fullscreen: set.full, backgroundColor: '#19b5c9', title: 'Sunny Family Islands', icon: path.join(__dirname, 'icon.png'), autoHideMenuBar: true, show: false, webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, backgroundThrottling: true, spellcheck: false } });
  win.once('ready-to-show', () => { fit(); win.show(); }); win.on('resize', fit); win.on('enter-full-screen', fit); win.on('leave-full-screen', fit); win.webContents.on('did-finish-load', fit);
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); win.webContents.on('will-navigate', (e, u) => { if (!u.startsWith('app://')) e.preventDefault(); }); win.webContents.session.setPermissionRequestHandler((w, p, cb) => cb(p === 'fullscreen' || p === 'speaker-selection')); // no camera, no microphone, no websites
  win.webContents.on('before-input-event', (e, k) => { if (k.type === 'keyDown' && (k.key === 'F11' || k.key === 'Enter' && k.alt)) { set.full = !win.isFullScreen(); keep(); win.setFullScreen(set.full); e.preventDefault(); } if (k.type === 'keyDown' && (k.control || k.meta) && ['r', 'w', '+', '-', '=', '0'].includes(k.key.toLowerCase())) e.preventDefault(); });
  let crash = 0; win.webContents.on('render-process-gone', () => { if (++crash < 3) win.loadURL('app://game/'); }); win.loadURL('app://game/');
}); app.on('window-all-closed', () => app.quit());
