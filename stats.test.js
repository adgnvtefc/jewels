import test from 'node:test';
import assert from 'node:assert/strict';

globalThis.location ??= new URL('https://example.test/');  // account.js reads it on load
const { streaks, commonWord, workOut } = await import('./stats.js');

const noon = (day, hour = 12) => new Date(2026, 11, day, hour).getTime();
const art = (id, title) => ({ id, title, width: 2, height: 1, colors: ['#000', '#fff'], pixels: [0, 1] });

test('streaks count days in a row with a finish, and the current one must reach today or yesterday', () => {
  const days = [1, 2, 3, 7, 8].map(d => noon(d));
  assert.deepEqual(streaks(days, noon(9)), { longest: 3, current: 2 });
  assert.deepEqual(streaks(days, noon(10)), { longest: 3, current: 0 });
  assert.deepEqual(streaks([], noon(10)), { longest: 0, current: 0 });
});

test('a puzzle finished at 2 AM counts toward the day before', () => {
  assert.deepEqual(streaks([noon(1), noon(3, 2)], noon(3)), { longest: 2, current: 2 });
});

test('the most common word leaves out small common words', () => {
  assert.deepEqual(commonWord(['A frog in a raincoat', 'The frog king', 'Toast with jam']), ['frog', 2]);
  assert.equal(commonWord(['A the of']), null);
});

test('stats add up levels, Free play, moves and the longest and shortest puzzle', () => {
  const levels = [art('l1', 'One'), art('l2', 'Two'), art('l3', 'Three')];
  const free = [art('custom-1', 'A frog'), { ...art('custom-2', 'Sent frog'), from: 'bob' }];
  const saves = { l1: { moves: 30, savedAt: noon(1) }, l2: { moves: 0, savedAt: noon(2) }, l3: { moves: 9 }, 'custom-1': { moves: 6, savedAt: noon(2) } };
  const finished = new Set(['l1', 'l2', 'custom-1']);
  const s = workOut({ levels, freePlay: free, made: free.filter(a => !a.from), readSave: id => saves[id] || null,
    progress: a => (finished.has(a.id) ? 1 : saves[a.id] ? 0.5 : null), now: noon(2) });
  assert.equal(s.levelsDone, 2);
  assert.equal(s.levelsTotal, 3);
  assert.equal(s.freeDone, 1);
  assert.equal(s.totalMoves, 45, 'every move, finished or not');
  assert.equal(s.average, 12, 'per finished puzzle');
  assert.equal(s.longest.art.id, 'l1');
  assert.equal(s.shortest.art.id, 'custom-1', 'a finish with no moves recorded is left out');
  assert.deepEqual([s.longestStreak, s.currentStreak], [2, 2], 'finishes on the 1st and 2nd');
  assert.deepEqual(s.word, ['frog', 1], 'only puzzles you made');
});
