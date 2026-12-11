// Mail: the player's Create jobs, from Create until they pick from one (server/mail.py), so
// the Create pop-up can be closed while a puzzle is made. The corner button counts the ready
// ones; while any is still being made, it checks again every few seconds. A ready one opens
// on the same Pick one screen as Create (create.js openMail).
import { mailList, mailJob } from './generator.js';
import { online } from './account.js';

const RECHECK_MS = 5000;

// deps: { $, show, esc, open(job) }
export function createMail(deps) {
  const { $, show, esc } = deps;
  let mail = [], limit = 0, timer = 0;

  async function refresh() {
    clearTimeout(timer);
    if (!online()) { mail = []; return render(); }
    try { ({ mail, limit } = await mailList()); } catch { return; }
    render();
    if (mail.some(job => !job.ready)) timer = setTimeout(refresh, RECHECK_MS);
  }

  function render() {
    $('mailButton').hidden = !online();
    const ready = mail.filter(job => job.ready).length;
    $('mailBadge').hidden = !ready;
    $('mailBadge').textContent = String(ready);
    if ($('mailBox') && $('modal').open) list();  // Mail is open: keep it current
  }

  const label = job => `${job.photo ? '📷 ' : ''}${esc(job.prompt || 'Your photo')}`;
  function list() {
    $('mailBox').innerHTML = `<h2>Mail<span class="mail-count">${mail.length}/${limit}</span></h2>`
      + (mail.length ? '' : '<p>Nothing here.</p>')
      + mail.map(job => `<button class="home-button mail-row${job.ready ? '' : ' waiting'}" data-id="${job.id}"${job.ready ? '' : ' aria-disabled="true"'}>`
        + `<span>${label(job)}</span><span class="mail-state">${job.ready ? 'Ready' : 'Not ready'}</span></button>`).join('');
    for (const row of $('mailBox').querySelectorAll('.mail-row:not(.waiting)')) row.onclick = () => pick(row.dataset.id);
  }
  async function pick(id) {
    let job;
    try { job = await mailJob(id); } catch { return refresh(); }  // gone: picked on another phone
    if (job.ready) deps.open(job);
  }

  function open() {
    show('<div id="mailBox"></div>');
    list();
    refresh();
  }

  return { refresh, open };
}
