// Stats, on their own screen, from the name menu: four numbers, then fun facts.
// Everything but puzzles sent and received is worked out here from this account's saves;
// those two come from the server, which has the whole chat.
// The screen's markup lives here; index.html only has its empty <main id="statsScreen">.
import { api } from './account.js';

const DAY_MS = 86400000, HOUR_MS = 3600000, MINUTE_MS = 60000;
const DAY_STARTS = 4;  // a puzzle finished at 2 AM counts toward the day before
const STOPWORDS = new Set(`a an the and or but of in on at to for from by with without into onto over under up down out off
  is are was were be been being am it its it's this that these those there here my your his her their our me you he she they we
  i as so if then than too very just not no yes all any some each every both few more most other such only own same can will
  do does did has have had having about above after again against before below between during through while what which who whom
  whose why how when where photo picture`.split(/\s+/));

// The day a time falls on, counted in whole days, with each day starting at DAY_STARTS.
const dayOf = ms => Math.floor((ms - new Date(ms).getTimezoneOffset() * MINUTE_MS - DAY_STARTS * HOUR_MS) / DAY_MS);

// Longest run of days in a row, and the run that reaches today (or yesterday, still alive).
export function streaks(times, now = Date.now()) {
  const days = [...new Set(times.map(dayOf))].sort((a, b) => a - b);
  let longest = 0, run = 0;
  days.forEach((day, i) => { run = i && day === days[i - 1] + 1 ? run + 1 : 1; longest = Math.max(longest, run); });
  const today = dayOf(now), last = days.at(-1);
  return { longest, current: last === today || last === today - 1 ? run : 0 };
}

// The most used word in titles, leaving out small common words.
export function commonWord(titles) {
  const counts = new Map();
  for (const title of titles)
    for (const word of String(title).toLowerCase().match(/[a-z]+(?:'[a-z]+)?/g) || [])
      if (word.length > 1 && !STOPWORDS.has(word)) counts.set(word, (counts.get(word) || 0) + 1);
  return [...counts].sort((a, b) => b[1] - a[1])[0] || null;
}

// levels: every numbered level; freePlay: every Free play puzzle; made: puzzles you picked
// from Create (not ones sent to you).
export function workOut({ levels, freePlay, made, readSave, progress, now = Date.now() }) {
  const done = art => progress(art) === 1;
  const finished = [...levels, ...freePlay].filter(done).map(art => ({ art, save: readSave(art.id) }));
  const moves = save => (Number.isInteger(save?.moves) ? save.moves : 0);
  const played = [...levels, ...freePlay].map(art => readSave(art.id)).filter(Boolean);
  const timed = finished.filter(f => moves(f.save) > 0).sort((a, b) => moves(b.save) - moves(a.save));
  const finishedMoves = finished.reduce((sum, f) => sum + moves(f.save), 0);
  const days = streaks(finished.map(f => f.save?.savedAt).filter(Number.isInteger), now);
  return {
    levelsDone: levels.filter(done).length, levelsTotal: levels.length,
    freeDone: freePlay.filter(done).length,
    totalMoves: played.reduce((sum, save) => sum + moves(save), 0),
    average: finished.length ? Math.round(finishedMoves / finished.length) : 0,
    longest: timed[0] || null, shortest: timed.at(-1) || null,
    longestStreak: days.longest, currentStreak: days.current,
    word: commonWord(made.map(art => art.title)),
  };
}

// deps: { $, esc, showScreen(id), home(), thumbnail, picture(puzzle), data() → workOut's input }
export function createStats(deps) {
  const { $, esc } = deps;
  $('statsScreen').innerHTML = `<header class="chat-top"><button id="statsBack" class="chat-back" aria-label="Back to the start screen">‹ Back</button><h1>Stats</h1></header>
    <div class="stats-body"><div id="statsTiles" class="stat-tiles"></div><h2 class="stats-heading">Fun Facts</h2><ul id="statsFacts" class="stat-facts"></ul></div>`;
  $('statsBack').onclick = () => deps.home();
  const plural = (n, word) => `${n.toLocaleString()} ${word}${n === 1 ? '' : 's'}`;
  const tile = (value, label) => `<div class="stat-tile"><span class="stat-big">${value}</span><span class="stat-label">${label}</span></div>`;
  const fact = (label, value, picture) => `<li class="stat-fact">${picture || ''}<span class="stat-words"><span class="stat-label">${label}</span><span class="stat-value">${value}</span></span></li>`;
  const puzzleFact = (label, found, key) => found
    ? fact(label, `${esc(found.art.title)} · ${plural(found.save.moves, 'move')}`, `<button class="stat-picture" id="${key}" aria-label="Open ${esc(found.art.title)}"><img alt="" src="${deps.thumbnail(found.art)}"></button>`)
    : fact(label, 'Finish a puzzle first');

  async function open() {
    const s = workOut(deps.data());
    $('statsTiles').innerHTML = tile(`${s.levelsDone}<small>/${s.levelsTotal}</small>`, 'Levels done') + tile(s.freeDone, 'Free play done')
      + tile(s.totalMoves.toLocaleString(), 'Total moves') + tile(s.average.toLocaleString(), 'Average moves');
    $('statsFacts').innerHTML = puzzleFact('Longest puzzle', s.longest, 'statLongest') + puzzleFact('Shortest puzzle', s.shortest, 'statShortest')
      + fact('Longest streak', plural(s.longestStreak, 'day')) + fact('Current streak', plural(s.currentStreak, 'day'))
      + fact('Most common word', s.word ? `“${esc(s.word[0])}” · ${plural(s.word[1], 'time')}` : 'Create a puzzle first')
      + fact('Puzzles sent', '<span id="statSent">…</span>') + fact('Puzzles received', '<span id="statReceived">…</span>');
    if (s.longest) $('statLongest').onclick = () => deps.picture(s.longest.art);
    if (s.shortest) $('statShortest').onclick = () => deps.picture(s.shortest.art);
    deps.showScreen('statsScreen');
    try {
      const counts = await api.stats();
      $('statSent').textContent = counts.sent.toLocaleString();
      $('statReceived').textContent = counts.received.toLocaleString();
    } catch { $('statSent').textContent = $('statReceived').textContent = '–'; }
  }
  return { open };
}
