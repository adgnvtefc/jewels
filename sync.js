// Keeps a signed-in account's progress and puzzles in step with the server.
//
// Each save goes up with the server revision it was based on. The server takes it if
// nothing else saved that puzzle since; otherwise the copy with more jewels home wins,
// and the winner comes back here. Copies that changed here are never overwritten by
// a download; they go up, and the server decides.
import { api, STATUS } from './account.js';
import { syncMeta, setSyncMeta, readSave, writeSave, customPuzzles, storeCustom, removeCustom, snapshot } from './library.js';

const withoutFrom = ({ from, ...art }) => art;

// The server takes at most this many saves per request (MAX_SAVES_PER_PUT in server/saves.py).
const MOST_SAVES_PER_SYNC = 300;

// One sync, in four steps. Returns the ids of puzzles whose save here was replaced by the
// server's copy.
export async function syncAccount() {
  await sendUploads();
  await sendRemovals();
  const pulled = await pullChanges();
  const pushed = await pushSaves();
  return [...pulled, ...pushed];
}

// Puzzles made here (or brought back to Free play) that the server hasn't got yet.
async function sendUploads() {
  for (const id of syncMeta().uploads) {
    const art = customPuzzles().find(a => a.id === id);
    try { if (art) await api.addPuzzle(withoutFrom(art)); }
    catch (error) { if (![STATUS.BAD_REQUEST, STATUS.CONFLICT].includes(error.status)) throw error; }
    forget('uploads', id);
  }
}

// Puzzles removed here.
async function sendRemovals() {
  for (const id of syncMeta().removals) {
    try { await api.removePuzzle(id); } catch (error) { if (error.status !== STATUS.NOT_FOUND) throw error; }
    forget('removals', id);
  }
}

// Takes an id off one of the lists still to send, once the server has it.
function forget(list, id) {
  const meta = syncMeta();
  meta[list] = meta[list].filter(x => x !== id);
  setSyncMeta(meta);
}

// Everything that changed on the server since last time. Returns the puzzles whose save
// here was replaced; a save changed here is never overwritten (it goes up instead).
async function pullChanges() {
  const changes = await api.changes(syncMeta().since);
  for (const item of changes.library) {
    if (item.removed) removeCustom(item.puzzle, { tell: false });
    else storeCustom(item.from ? { ...item.art, from: item.from } : item.art);
  }
  const meta = syncMeta(), replaced = [];
  for (const save of changes.saves) {
    if (meta.revs[save.puzzle] === save.rev || meta.dirty.includes(save.puzzle)) continue;
    writeSave(save.puzzle, save.state, false);
    meta.revs[save.puzzle] = save.rev;
    replaced.push(save.puzzle);
  }
  meta.since = changes.rev;
  setSyncMeta(meta);
  return replaced;
}

// Saves changed here. Returns the puzzles where another device's copy won.
async function pushSaves() {
  const before = syncMeta(), replaced = [];
  const sent = before.dirty.slice(0, MOST_SAVES_PER_SYNC)
    .map(id => ({ puzzle: id, state: readSave(id), based_on: before.revs[id] || 0 }));
  if (!sent.length) return replaced;
  const reply = await api.putSaves(sent.filter(item => item.state));
  const meta = syncMeta();  // read again: play may have saved more while the request was out
  for (const item of sent) {
    const result = reply.results[item.puzzle];
    const untouched = readSave(item.puzzle)?.savedAt === item.state?.savedAt;
    if (result) meta.revs[item.puzzle] = result.rev;
    if (result?.state) {
      // Another device got further: its copy wins here too.
      writeSave(item.puzzle, result.state, false);
      replaced.push(item.puzzle);
    }
    if (!result || result.state || untouched) meta.dirty = meta.dirty.filter(id => id !== item.puzzle);
  }
  setSyncMeta(meta);
  return replaced;
}

// Saves here that the server never took. It turns a save down when it doesn't know the
// puzzle yet (a new level reaching the site before the server restarts), and the save is
// then no longer sent. Called once each time the game opens, so those go up again.
export function resendUnaccepted() {
  const meta = syncMeta();
  const waiting = Object.keys(snapshot().saves).filter(id => !(id in meta.revs) && !meta.dirty.includes(id));
  if (!waiting.length) return;
  meta.dirty = [...meta.dirty, ...waiting];
  setSyncMeta(meta);
}

// Anything here the server hasn't got yet?
export const unsent = () => { const meta = syncMeta(); return meta.dirty.length + meta.uploads.length + meta.removals.length; };
