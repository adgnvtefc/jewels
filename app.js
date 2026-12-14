import { builtInPuzzles, customPuzzles, addCustom, removeCustom, progress, thumbnail, readSave, snapshot, mergeSaves, storeSnapshot, packSaves, unpackSaves, useProfile, withProfile, syncMeta } from './library.js';
import { currentAccount, online, friendName, displayName, takeOldPassword, whenSignedOut, refreshAccount, accountPrefs, updatePrefs } from './account.js';
import { createMaker } from './create.js';
import { createGauntlet } from './gauntlet.js';
import { syncAccount, resendUnaccepted } from './sync.js';
import { createChat } from './chat.js';
import { createDialog, esc } from './dialog.js';
import { createSettings } from './settings.js';
import { createStats } from './stats.js';
import { createFreePlay } from './freeplay.js';
import { createGallery } from './gallery.js';
import { createMail } from './mail.js';
import { createAccountUI } from './account-ui.js';
import { createBoard } from './board.js';
const $ = id => document.getElementById(id);
const { show, ask } = createDialog($);
// Analytics (catseye, embedded in index.html); a no-op when the embed is absent, as in tests.
// Signed in, every event carries the account's id (never its name), so events can be told
// apart by account; a guest's carry none.
const track = (name, data) => {
  const id = online() ? currentAccount()?.id : null;
  globalThis.catseye?.(name, id ? { ...data, account: id } : data);
};
// The site lives on https. Browsers keep http and https saves apart, so a visit to the
// http address hands its saves to the https one in the link (never sent to a server) and leaves.
const SITE = 'momoswebsiteofthehour.com';
const MOST_UNREAD_SHOWN = 99;  // the unread badge shows 99+ above this
if (location.protocol === 'http:' && location.hostname === SITE) {
  const saved = snapshot(), carry = Object.keys(saved.saves).length || saved.custom.length ? `#carry=${await packSaves(saved)}` : '';
  location.replace(`https://${SITE}${location.pathname}${location.search}${carry}`);
  await new Promise(() => {});
}
// Levels come in sets, listed in assets/sets.json, each with its own numbers and its own next
// level: Places, the game's own (it has to load, and the start screen opens on it), then Spider-Man
// (one that doesn't load is left out). The arrows beside the title page through them on the start screen.
let sets;
try {
  const listed = await (await fetch('./assets/sets.json')).json();
  sets = (await Promise.all(listed.map(async set => {
    try { return { ...set, puzzles: await builtInPuzzles(set.list) }; }
    catch (error) { if (set.list === 'puzzles.json') throw error; return null; }
  }))).filter(set => set?.puzzles.length);
} catch { $('instruction').textContent = 'The artwork could not load. Please refresh.'; throw new Error('Artwork unavailable'); }
const builtIns = sets.flatMap(set => set.puzzles);  // every level, set by set
// The set on the start screen, kept while the page is open: the game's own levels to begin with.
let shownSet = Math.max(0, sets.findIndex(set => set.list === 'puzzles.json'));
// A level as { set, n } (its set and its place there), or null for any other puzzle.
const levelOf = puzzle => { for (const set of sets) { const n = set.puzzles.indexOf(puzzle); if (n >= 0) return { set, n }; } return null; };
const levelName = ({ set, n }) => `${set.label} ${n + 1}`;
// Bonus puzzles live in Free play, apart from the numbered levels; the game works without them.
let bonus = [];
try { bonus = await builtInPuzzles('bonus.json'); } catch {}
const shipped = () => [...builtIns, ...bonus];
// Saves carried over from the http address are a guest's; signing in offers to add them.
if ((location.hash || '').startsWith('#carry=')) {
  try { const carried = await unpackSaves(location.hash.slice(7)); withProfile(null, () => storeSnapshot(mergeSaves(snapshot(), carried, shipped()))); } catch {}
  history.replaceState(null, '', location.pathname + location.search);
}
// Before accounts, one shared password unlocked the game; its saves now live in account 1
// on the server. A browser that still has that password forgets it, along with the marker
// older versions kept of which saves were the shared copy.
takeOldPassword();
try { localStorage.removeItem('little-jewel:shared-v91'); } catch {}
useProfile(currentAccount()?.name);
const library = () => [...shipped(), ...customPuzzles()];
// The puzzle on screen (board.js).
const board = createBoard({ $, showScreen, saved: () => syncSoon(), finished: finishPuzzle, leave: leaveGame });
// Opens a puzzle, labelled as a level ({ set, n }) or a gauntlet's puzzle; `from` is where it returns to.
function openPuzzle(puzzle, level = null, from = null) {
  board.open(puzzle, { level, from, label: level ? levelName(level) : from === 'gauntlet' ? gauntlet.label(puzzle) : null });
}
// A finished puzzle: the gauntlet's next one, or the picture and the way back.
function finishPuzzle(art, moves, { level, from }) {
  track('level_complete', { puzzle: art.id, title: art.title, custom: !builtIns.some(a => a.id === art.id), moves, colors: art.colors.length, jewels: art.pixels.filter(c => c >= 0).length });
  syncSoon(0);
  if (from === 'gauntlet') return gauntlet.finished(art);
  const heading = art.id === 'love-garden-v1' ? 'Made with love.' : esc(art.title);
  const eyebrow = level ? `${levelName(level).toUpperCase()} COMPLETE` : 'EVERY JEWEL, BACK HOME';
  // However the dialog closes, a finished puzzle returns to where it was opened from.
  show(`<p class="eyebrow">${eyebrow}</p><h2>${heading}</h2><p>You restored the picture in ${moves} moves.</p><img src="${thumbnail(art, 8)}" alt="Your completed artwork"><button class="primary" id="keep">${from === 'chat' ? 'Back to chat' : from === 'freeplay' ? 'Back to Free play' : 'Back to start'}</button>`, () => leaveGame(from));
  $('keep').onclick = () => $('modal').close();
}

// Signed in, progress and puzzles also live on the server, so every browser, address and
// Home Screen copy shows the same. This browser's copy stays the fallback offline.
// A guest's progress stays in this browser only.
let syncing = null, syncTimer = null;
function syncSoon(ms = 4000) { clearTimeout(syncTimer); syncTimer = setTimeout(syncNow, ms); }
function syncNow() {
  if (!online()) return Promise.resolve(false);
  // One sync at a time: a call while one is running gets that one's result.
  if (!syncing) syncing = (async () => {
    try {
      const replaced = await syncAccount();
      // Another device got further on the puzzle on screen: pick up from there.
      const shown = board.current();
      if (!$('game').hidden && shown && replaced.includes(shown.art.id) && !board.isBusy()) {
        board.open(shown.art, shown);
        board.say('Picked up from your other device.');
      }
      if (!$('home').hidden && !$('modal').open) goHome();
      chat.refresh();
      return true;
    } catch { return false; } finally { syncing = null; }
  })();
  return syncing;
}
document.addEventListener?.('visibilitychange', () => { if (document.visibilityState === 'hidden') syncNow(); else syncSoon(0); });

// The screens: the start screen (home), the board (game), the chat, Free play, the gallery and
// settings. Reloading always starts at home.
const SCREENS = ['home', 'game', 'chat', 'freePlayScreen', 'galleryScreen', 'settings', 'statsScreen'];
function showScreen(name) {
  for (const id of SCREENS) $(id).hidden = id !== name;
  if (name !== 'home') accountUI.closeMenu();
}
function goHome() {
  showScreen('home'); chat.close();
  showLevels();
  renderAccount();
  mail.refresh();
}
// The shown set's levels, finished ones as thumbnails, and the arrows to the other sets.
function showLevels() {
  const set = sets[shownSet], next = nextLevel(set);
  $('levels').setAttribute('aria-label', set.name[0].toUpperCase() + set.name.slice(1));
  $('levels').innerHTML = set.puzzles.map((puzzle, n) => {
    const done = progress(puzzle) === 1;
    const label = `${levelName({ set, n })}${done ? ', complete' : n === next ? ', next' : ''}`;
    return `<li class="level-pip${done ? ' done' : n === next ? ' current' : ''}" aria-label="${label}">${done ? `<img alt="" src="${thumbnail(puzzle)}">` : ''}</li>`;
  }).join('');
  $('startGame').disabled = next < 0;
  $('startLevel').textContent = next < 0 ? `All ${set.name} complete` : `${levelName({ set, n: next })} of ${set.puzzles.length}`;
  $('setPrev').hidden = $('setNext').hidden = sets.length <= 1;
  $('setPrev').disabled = shownSet === 0;
  $('setNext').disabled = shownSet === sets.length - 1;
  // A set may carry a tag, slanted across the title's lower right in the set's own colour.
  $('setTag').textContent = set.tag ?? ''; $('setTag').hidden = !set.tag; $('setTag').style.color = set.tagColor ?? ''; $('setTag').style.setProperty('--tag-outline', set.tagOutline ?? '');
  // The room is sized for the set with the most rows; this set's boxes fill it as best they can.
  $('levels').style.setProperty('--rows', Math.max(...sets.map(s => Math.ceil(s.puzzles.length / 5))));
  $('levels').style.setProperty('--set-rows', Math.ceil(set.puzzles.length / 5));
}
$('setPrev').onclick = () => { shownSet = Math.max(0, shownSet - 1); showLevels(); };
$('setNext').onclick = () => { shownSet = Math.min(sets.length - 1, shownSet + 1); showLevels(); };
// The corner button says who is signed in; the Chat button shows unread messages.
function renderAccount() {
  const account = currentAccount();
  $('accountButton').textContent = !account ? 'Sign in' : account.token ? displayName(account.name) : 'Sign in again';
  $('accountButton').classList.toggle('needs-sign-in', Boolean(account && !account.token));
  $('chatButton').hidden = !online() || !friendName();
  $('chatLabel').textContent = `Chat with ${displayName(friendName())}`;
  showUnread(chat.unread());
}
function showUnread(count) {
  $('unreadBadge').hidden = !count;
  $('unreadBadge').textContent = count > MOST_UNREAD_SHOWN ? `${MOST_UNREAD_SHOWN}+` : String(count);
  document.title = count ? `(${count}) Pixel Game` : 'Pixel Game';
}
// A puzzle returns to where it was opened: the chat, or Free play (a gauntlet's to its tab).
function leaveGame(from) {
  if (from === 'chat' && online()) openChat();
  else if (from === 'freeplay' || from === 'gauntlet') freePlay.open(from === 'gauntlet' ? 'gauntlet' : undefined);
  else goHome();
}
// A set's levels are played in order; its next one is the first not yet finished.
const nextLevel = set => set.puzzles.findIndex(puzzle => progress(puzzle) !== 1);
$('startGame').onclick = () => { const set = sets[shownSet], n = nextLevel(set); if (n >= 0) openPuzzle(set.puzzles[n], { set, n }); };


// Free play and the gallery, each on its own screen (freeplay.js, gallery.js).
const freePlay = createFreePlay({
  $, showScreen, home: () => goHome(), thumbnail, progress, bonus, all: customPuzzles,
  remove: id => { removeCustom(id); syncSoon(0); },
  play: puzzle => openPuzzle(puzzle, null, 'freeplay'),
  create: () => maker.start(),
  gauntlet: () => gauntlet.start(),
  inGauntlet: puzzle => gauntlet.isMember(puzzle),
  gauntletSection: () => gauntlet.section(),
});
$('freePlay').onclick = () => freePlay.open();
$('createHome').onclick = () => maker.start();
const gallery = createGallery({ $, show, showScreen, home: () => goHome(), track, thumbnail, progress, levelName: puzzle => { const level = levelOf(puzzle); return level && levelName(level); }, library });
$('gallery').onclick = () => gallery.open();

// Signing in and out (account-ui.js).
const accountUI = createAccountUI({ $, show, ask, track, syncNow, refresh: () => refreshAccountState(), chat: { reset: () => chat.reset(), stop: () => chat.stop() }, home: () => goHome(), settings: () => settings.open(), stats: () => stats.open(), shipped });
const signInPrompt = options => accountUI.signIn(options);
$('accountButton').onclick = () => accountUI.menu();

// The chat with your friend, on its own screen.
function openChat() {
  if (!online()) return goHome();
  showScreen('chat');
  $('chatStatus').textContent = '';
  chat.open();
}
$('chatButton').onclick = openChat;
$('chatBack').onclick = goHome;

// Settings, on their own screen, from the name menu (settings.js).
const settings = createSettings({ $, track, showScreen, home: () => goHome() });
// Stats, on their own screen, from the name menu too (stats.js).
const stats = createStats({ $, esc, showScreen, home: () => goHome(), thumbnail, picture: puzzle => gallery.picture(puzzle),
  data: () => ({ levels: builtIns, freePlay: [...customPuzzles(), ...bonus], made: customPuzzles().filter(art => !art.from), readSave, progress }) });
// A puzzle tapped in the chat opens; one removed from Free play comes back first.
function openFromChat(puzzle, maker) {
  let known = library().find(a => a.id === puzzle.id);
  if (!known) {
    known = maker && maker !== currentAccount()?.name ? { ...puzzle, from: maker } : { ...puzzle };
    addCustom(known); syncSoon(0);
  }
  chat.close();
  openPuzzle(known, levelOf(known), 'chat');
}
// Only puzzles you made can be sent. The server needs the puzzle before the message.
async function sendPuzzle(puzzle, note = text => { $('chatStatus').textContent = text; }) {
  if (syncMeta().uploads.includes(puzzle.id)) await syncNow();
  if (syncMeta().uploads.includes(puzzle.id)) { note('Couldn’t reach the server. Try again in a moment.'); return false; }
  track('puzzle_sent', { puzzle: puzzle.id });
  await chat.sendPuzzle(puzzle.id);
  return true;
}
$('chatPuzzle').onclick = () => {
  const mine = customPuzzles().filter(a => !a.from && gauntlet.revealed(a));  // never a gauntlet puzzle still hidden
  show(`<p class="eyebrow">SEND A PUZZLE</p><h2>Your puzzles</h2><button class="primary" id="pickCreate">✦ Create puzzle</button>${mine.length ? '<div class="puzzle-list" id="pickList"></div>' : '<p>Nothing here yet. Create one, then send it.</p>'}`);
  for (const puzzle of mine) $('pickList').append(freePlay.card(puzzle, () => { $('modal').close(); sendPuzzle(puzzle); }));
  // A puzzle made from here can go straight to the chat (Send to chat), or wait in this list.
  $('pickCreate').onclick = () => maker.start({ send: puzzle => sendPuzzle(puzzle) });
};
const chat = createChat({
  $, thumbnail, progress,
  findArt: id => library().find(a => a.id === id),
  openArt: openFromChat,
  onUnread: showUnread,
  onPuzzleNews: () => syncSoon(0),
  say: text => { $('chatStatus').textContent = text; },
});
// The server stopped accepting this browser's sign-in: keep everything, and ask again.
whenSignedOut(() => { chat.stop(); mail.refresh(); if (!$('chat').hidden) goHome(); else renderAccount(); });
// A pinch on the board zooms the board (board.js), not the page: Safari's own pinch gesture is
// turned down there. Anywhere else, pinching zooms the page as usual.
for (const type of ['gesturestart', 'gesturechange'])
  document.addEventListener?.(type, e => { if (e.target?.closest?.('#viewport')) e.preventDefault(); }, { passive: false });

// Making a puzzle: the same pop-up from the start screen, Free play and the chat (create.js).
// Keep a newly made puzzle in Free play and send it to the server.
const keepMade = puzzle => { if (customPuzzles().some(a => a.id === puzzle.id)) return true; if (!addCustom(puzzle)) return false; syncSoon(0); return true; };
const maker = createMaker({
  $, show, esc, thumbnail, track,
  keep: keepMade,
  play: puzzle => openPuzzle(puzzle, null, !$('chat').hidden ? 'chat' : freePlay.isOpen() ? 'freeplay' : null),
  freePlay: () => { $('modal').close(); freePlay.open('yours'); },
  signIn: (note, then) => signInPrompt({ note, then }),
  mailChanged: () => mail.refresh(),
});
// Mail (mail.js): a job started from the chat sends its pick there.
const mail = createMail({ $, show, esc, open: job => maker.openMail(job, async puzzle => { openChat(); await sendPuzzle(puzzle); }) });
$('mailButton').onclick = () => mail.open();

// The gauntlet: five word-soup puzzles in a row, from Free play (gauntlet.js).
const gauntlet = createGauntlet({
  $, show, esc, thumbnail, track,
  all: customPuzzles,
  done: puzzle => progress(puzzle) === 1,
  card: (puzzle, onPick) => freePlay.card(puzzle, onPick),
  movesOf: puzzle => readSave(puzzle.id)?.moves || 0,
  keep: keepMade,
  play: puzzle => openPuzzle(puzzle, null, 'gauntlet'),
  signIn: (note, then) => signInPrompt({ note, then }),
  back: () => freePlay.open('gauntlet'),
});

// The old Add to Home Screen pop-up is gone; forget whether it was shown.
try { localStorage.removeItem('little-jewel:home-screen-hint'); } catch {}
// Gauntlets are now known from their puzzles' ids; the old per-browser record isn't needed.
try { for (let i = localStorage.length - 1; i >= 0; i--) { const key = localStorage.key(i); if (key?.endsWith(':gauntlet')) localStorage.removeItem(key); } } catch {}

// The account as the server knows it (id, friends, settings), on every load and sign-in.
async function refreshAccountState() {
  try { await refreshAccount(); await freePlay.adoptBrowserSeen(); } catch { return; }
  if (!$('home').hidden && !$('modal').open) { goHome(); showNote(); }
}

// One-time notes about changes, each shown once per account (server/prefs.py notes_seen), on the
// start screen once the account is fresh from the server. Marked seen as soon as it shows.
const NOTES = {
  mail: 'Hi!! I made some changes to puzzle generation. You can now exit the creation screen as soon as you click generate. Results show up in the mailbox. You can have up to 5 generations running at a time. Enjoy :)',
};
function showNote() {
  const seen = accountPrefs().notes_seen || [];
  const name = Object.keys(NOTES).find(key => !seen.includes(key));
  if (!online() || !name) return;
  show(`<p>${esc(NOTES[name])}</p><button class="primary" id="noteOk">OK</button>`);
  $('noteOk').onclick = () => $('modal').close();
  updatePrefs({ notes_seen: [name] }, { notes_seen: [...seen, name] }).catch(() => {});
}

if (online()) { chat.reset(); resendUnaccepted(); }
goHome();
syncNow();
refreshAccountState();
