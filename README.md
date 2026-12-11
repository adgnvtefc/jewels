# Pixel Game

An iPhone-first jewel-sorting browser game, based on the board-and-shelf mechanics in the [Jewel Coloring walkthrough](https://www.youtube.com/watch?v=kdOWbqm7tuY). The first puzzle, "A little love", is imported exactly from `assets/original.pixil`: 32 × 32 pixels and 13 colors. It is the first of the levels listed in `assets/puzzles.json` (see [Start screen](#start-screen)), and signed-in players can create their own puzzles from a prompt (see [Create your own](#create-your-own)), chat, and send each other puzzles (see [Accounts and chat](#accounts-and-chat)).

## Play

Run `npm start`, then open http://localhost:4173. No installation or build is required. On an iPhone on the same Wi-Fi, open your computer's LAN IP with port 4173; localhost on the phone refers to the phone itself.

The board starts filled with scrambled jewels. The colored spaces underneath show where each color belongs. The original artwork contains 682 turquoise pixels and only 342 other pixels, so at least 340 turquoise jewels must start correctly placed when preserving the exact inventory and an empty starting shelf. The scramble achieves that minimum; those unavoidable matches are locked from the start.

1. Tap a misplaced jewel to select its connected same-color group (including diagonals). Correctly placed jewels are locked: they cannot be selected, moved to the shelf, moved to another matching tile, or used to connect movable groups.
2. Tap an empty slot on the bottom shelf to store jewels and free their board spaces. The shelf starts with 24 spaces, and transfers stop when it fills. **Add shelf space** adds a row of eight slots (up to 1,024 total). Extra space is saved with your puzzle.
3. Select a group on the board or a color on the shelf, then tap an empty matching board space. Jewels flow through connected empty matching spaces, stopping at occupied cells or other colors.
4. Restore the picture by matching all 1,024 jewels to their spaces. Every jewel is conserved; there is no infinite palette or painting action.

Occupied shelf slots always select their stored color, even if a board group was previously selected. Selecting shelf jewels never changes the board zoom or position; matching empty sockets have a light rim. If none exists yet, free a matching space first.

Target squares and the central jewel faces retain the original colors. State is conveyed by depth: empty cells have recessed sockets; loose jewels have raised faceted edges and a shadow; selected jewels lift above the board; locked jewels sit flush with a shallow bevel and no raised shadow. There are no checkmarks, numbers, or plus symbols on the artwork. The target color remains visible around the foreground jewel. The shelf begins with 24 slots in three rows; added rows scroll inside the shelf. When jewels go onto a scrolled shelf, it first scrolls to show the slots they fill; a jewel flying to or from a slot still out of view fades at the shelf's edge.

When a jewel lands in its right spot on the picture, three tiny white stars glitter around it for about half a second (not on the shelf, and not with reduced motion). When the last jewel of a color lands, that whole color ripples: starting from that jewel, each jewel of the color swells and brightens for a moment, spreading outward over about a second (also skipped with reduced motion). The ripple stamps one pre-drawn jewel, so even an 800-jewel background stays cheap on a phone. Your selected color stays active after transfers, including partial transfers and moves between board and shelf. After you place jewels on the board, the next ones picked for that color are its misplaced jewels still on the board, the group nearest the spot you just filled first; the shelf's jewels of that color come once none are left on the board. After a move to the shelf, the jewels you just stored stay selected. Remaining shelf jewels slide forward into earlier slots without changing their order. Tap a selected group again to cancel; select another jewel to change colors. **BIG FINISH:** once every jewel not yet home is on the shelf, all of one color, with nothing misplaced on the board, a green BIG FINISH button (shaped like the shelf, with a sheen and twinkling stars) takes the place of Add shelf space. Tapping it puts them all in: they fly from the shelf one after another, top of the picture to bottom, in about two seconds, sparkling and rippling as usual, and the finish pop-up follows. Each group it places counts as a move, as if tapped. The board starts fully visible. Pinch to zoom in or out and drag to pan; mouse and trackpad wheel zoom is also supported. Pinching zooms only the board, never the page. There is no zoom, Fit, Undo, or Hint toolbar. Keyboard: focus the canvas, move with arrows and use Space/Enter to select or transfer; Escape clears the selection. Shelf slots are keyboard-accessible buttons.

The game is played in portrait. Above the board, a thin line names the level and puzzle on the left and counts your moves on the right ("12 moves"); the count is saved with your progress. The board is as wide as the screen allows (four pixels from the edges, outside device safe areas), and the header, board, shelf and Menu are centred top to bottom, with any spare height split above and below. On a short screen the board shrinks so everything fits. The shelf uses compact rows and scrolls when expanded; below it are Add shelf space and ☰ Menu, which returns to the start screen.

No screen scrolls as a page: the start screen and the board always fit the window, and only the chat, Free play, the gallery, the shelf and long pop-ups scroll inside themselves. The page can't be pulled past its edges. Pinching the board zooms the board; pinching anywhere else zooms the page, for anyone who needs it to read, and a quick double tap is two taps, not a zoom. Gameplay messages remain available to screen readers without taking space on the screen.

Progress saves in localStorage in the current browser and origin. As a guest (not signed in), it stays in that one browser: it does not follow you to another device, to a Home Screen copy of the game, or from local preview to the published site, and private browsing or clearing browser data may remove it. Signed in, progress also lives on the server on the Mac (see [Saves on the server](#saves-on-the-server)). Sorting progress uses a separate save key from the previous color-by-number prototype, whose saves are left untouched.

## Start screen

The game always opens on the start screen, including after a reload. **Sign in** sits in the top left corner; signed in, it shows your name, and tapping it drops down a small menu: **Settings**, **Sign out** and **Sign out everywhere** (a tap anywhere else, or Escape, closes it). Signed in, **Mail** sits in the top right corner, with a red count of puzzles ready to pick (see Create your own). Below the title, the levels sit in a square, five across. The buttons:

- **Sets of levels.** The levels come in sets, listed in `assets/sets.json`: the game's own (`assets/puzzles.json`, numbered "Level 1", "Level 2" …) and then the Spider-Man set (`assets/spider-man.json`, "Spider-Man 1" …). The ‹ and › arrows either side of the title page through the sets. A set may have a tag (`tag` and `tagColor` in `sets.json`), shown slanted across the lower right of the title like the splash text on a game's title screen: the Spider-Man set's is "SPIDER-MAN" in Spider-Man red. It slowly swells and settles (every 2.4 seconds), and stays still when the phone is set to reduce motion. The start screen remembers the set shown until the page is reloaded. Each set has its own square of levels and its own next level. The boxes are sized so the set with the most rows fits a small phone, and every set gets that same room (a short set has bigger boxes), so paging moves nothing else on the screen. A level's name, in the game's header, when finished and in the gallery, is its set's label and number. A set that fails to load is left out; the first set has to load.
- **Start game** plays the shown set's levels in order. Levels are drawn by hand or by a frontier model, never by the Mac's picture model; that is what sets them apart from Free play, where puzzles made on the Mac go. It opens the first level of the set not yet finished, resuming any saved progress, and the square of levels above it shows finished levels as thumbnails; unfinished ones are blank, with the next one outlined. Once every level of the set is finished, the button is disabled.
- **Free play** opens its own screen (‹ Back returns) with four tabs, each a grid of puzzles with their progress: **Your puzzles** (the ones you created, with **✦ Create your own** on top), **Bonus**, **Gauntlet** (**⚔ New gauntlet** on top, then your gauntlets; see [The gauntlet](#the-gauntlet)) and **Sent to you** (puzzles your friend sent, marked "from …"). It opens on the tab you were last on, and a puzzle played from it returns there, by ☰ Menu or when finished. The bonus puzzles (listed in `assets/bonus.json`) are hand-drawn pixel art, one for each of five drawings: ghosts, dinosaurs, crabs, chicks and cats in love. They are not levels: they stay out of Start game and its square of levels, but save, sync and show in the gallery like any other puzzle. A dot on the **Bonus** tab marks them until that tab is opened, and comes back when new bonus puzzles are added. Signed in, what you've seen is kept with your account on the server, so it follows you to every browser; a guest's is remembered in the browser, and added to the account on signing in. Your puzzles and sent ones show a × to remove them along with their progress (a removed sent puzzle stays in the chat, and tapping it there brings it back). Created puzzles live in this browser's localStorage, like progress, and sync to the server when signed in.
- **✦ Create puzzle** makes a new puzzle from a description (see [Create your own](#create-your-own)).
- **Gallery** opens its own screen (‹ Back returns) with every finished picture: levels first, then the bonus puzzles, then your own. Tapping one shows it large with **Save to camera roll**: on a phone that opens the share sheet, where Save Image puts it in Photos (a website can't save to Photos directly); elsewhere it downloads. The saved picture is a PNG about 1024 pixels across, each jewel a crisp square, on white.
- **Chat with …** (signed in only) opens the chat, with the number of unread messages on the button.

**Settings** (signed in only), from the name menu, opens its own screen; ‹ Back returns. It holds **Chat notifications**: three switches for which chat events text you (see [Texts about unread messages](#texts-about-unread-messages)). Each switch saves to the server as soon as it changes.

Finishing a puzzle shows the completed picture; closing that returns to where the puzzle was opened: the start screen, Free play, or the chat. **☰ Menu** below the shelf also returns there, keeping your progress.

## Create your own

Making a puzzle works the same from all three places that offer it: **✦ Create puzzle** on the start screen, **✦ Create your own** in Free play, and **✦ Create puzzle** in the chat's 🧩 picker. It needs an account; a guest is asked to sign in first, and the pop-up opens once signed in. All of it is in `create.js`.

1. A pop-up asks you to describe a picture, or to **📷 Upload photo**. Above the text box, a switch picks **Fast** (the default: "Generated on the Mac Studio. Pick out of 4.") or **Premium** ("Generated by Claude. Usually better picture. Does not support Photos. Only one image is generated."); the chosen one sits in a white oval, its description shows under Create, and the phone remembers the choice. In Premium the photo button is greyed out; with a photo chosen, Premium is greyed out (one photo, from the library or the camera; a thumbnail with × shows it's chosen). The note under it says photos stay private, and that with a photo you add no text, or text that complements it rather than contradicts it (like "with a birthday candle" on a photo of cake): the words steer what the artist sees. While the Mac paints (about 20–25 seconds), the pop-up shows how it's going.
   You don't have to wait: close the pop-up, and the puzzle waits in **Mail** (top right of the start screen). Mail lists each puzzle being made or ready, by its words (📷 for a photo), as **Ready** or **Not ready**, with how many you have out of 5 next to the title; the red count on the button is how many are ready, and it checks again every few seconds while any is being made. Tapping a ready one opens the same Pick one screen as below. A puzzle stays in Mail until you pick from it or tap Try again, for good; one that fails just leaves Mail. You can have 5 at a time, ready or not ("Your mail is full (5/5)…" past that). If the pop-up is still open when it's done, it shows there as before. One started from the chat's 🧩 offers Send to chat when picked from Mail too, which opens the chat and sends it. The photo itself isn't kept, so a photo puzzle in Mail shows no photo on Pick one, and Try again starts without it. Server side: the `mail` table (`server/mail.py`), `GET /api/mail`, `GET`/`DELETE /api/mail/<id>`; jobs still being made when the server restarts are dropped, not resumed.
2. Pick one of the four versions, or **Try again**, which goes back to the first pop-up with your words and photo as they were, to change or keep; nothing is painted until you tap Create.
3. The picked version shows its title: made from words, the words; made from a photo, the Mac's title in a box you can rename it in (up to 60 characters; left empty, the Mac's title stays). It then offers **Play now** (saves it and opens it), **Save to Free play** (saves it and shows it there) or **Try again** (throws it away and goes back to the first pop-up, as in step 2). Until you choose, it isn't saved; closing the pop-up with × keeps it in Free play, so a picture is never lost by accident. Closing the pop-up while it's still painting drops that request. Made from the chat's 🧩, the picked version also offers **Send to chat** first: it saves the puzzle to Free play and sends it to your friend.

To send a puzzle you made, use 🧩 in the chat.

How it works:

1. The game sends the idea to the server running on the Mac (`server/`), with the sign-in token. A photo goes with it, shrunk in the browser to a JPEG at most 768 px on a side; the server re-encodes it (dropping its location and camera details), and refuses anything that isn't a picture.
2. One model call through orchestra's `chat()` (from `~/projects/harness`, used as a library) turns the idea into one concrete subject that can be drawn, such as "something cozy for autumn" → "a brown mug with orange steam and a cinnamon stick". The model, temperature and system prompt come from `server/agents/artist.md`. orchestra records each call under the app `jewels`, with the job id and account in its metadata. If the call fails or the reply is cut off, the idea is used as written.
3. Z-Image Turbo (mflux, 4-bit) paints four 512 px candidates in a flat-icon style, about 2.5 s each.
4. The server turns each picture into puzzle art with `convert.js`, the game's own converter, run in Node (`server/convert_worker.mjs`, about 60 ms a picture): it picks a palette in OKLab at 128 × 128, crops to the subject, shrinks to 32 × 32 by majority vote, and removes isolated pixels. The game gets finished puzzles, about 13 KB for four, and never converts anything itself.

**From a photo** (with or without words), steps 2–4 change, so the puzzle still looks like the photo rather than an icon of what's in it:

- **Described whole.** One call to the photo artist (`server/agents/photo-artist.md`, the same Qwen 3.8 27B, which sees images) gets the photo and any words. It replies with a short title ("Curly dog in glasses") and a description of the whole frame under 40 words: the subject and its details, the background, the colours, the light, and what is where. Words change the photo ("make it blue": "A blue bicycle… brick wall…"); where words and photo differ, the words win, and everything else stays as in the photo. If the call fails, the job fails with "Couldn't make out the photo".
- **Redrawn, not painted fresh.** Z-Image starts from the photo's centre square (image to image) and redraws it as a flat illustration of that description (`SCENE_STYLE`), so the layout and colours come from the photo and the content from the description. It needs both: from the style line and the words alone it loses the photo. Two of the four candidates keep a little of the photo (strength 0.08, following the words more), two a little more (0.15); above 0.15 the photo fights the words and the puzzles get muddy. The pipelines are **photo-0.08** and **photo-0.15**, shown shuffled, and each pick records which.
- **The whole frame.** `convert.js` keeps the whole square rather than cropping to a subject, with its detail-keeping options (`LIGHTER`), so a small figure or a thin line has a better chance of surviving.
- **Title:** the photo artist's, even when there are words (words that go with a photo, like "with a birthday candle", make a poor title). The status shows the title, not the description.
- **What works less well:** thin lines (a roller coaster's track breaks up at 32 × 32), busy landscapes (they stay mushy), words that ask for a whole new setting ("in the snow" only half works, as the photo's layout stays), and photos of only text. The painter test doesn't apply to photos. A job takes about 30–40 seconds, most of it the photo artist.
- **Privacy:** the photo is held in memory for the job only, written to a temporary file just while Z-Image reads it, and dropped when the job ends. It is never saved with the puzzle, sent to a friend, or sent to analytics (`llm_generate` only says `photo: true`), and the painter test never keeps pictures made from a photo. orchestra's call record keeps the words, the reply and the metadata, but not the photo: in its place the record says `[image/jpeg, 48 KB, not kept]` (orchestra's default since 2026-11-22). The server's log line names the title only.

**Premium** (words only) skips all of that: one call through orchestra's `chat()` to Claude (`server/agents/claude-artist.md`, `claude:opus`), which replies with the puzzle itself as text, a title, up to 16 colours and 32 rows of 32 letters, one letter per colour. The server reads it (`generator.read_drawing`): a row a letter or two off is padded with its last pixel or cut, colours no pixel uses are dropped, and anything else unreadable is asked for once more, then the job fails with "Claude couldn't draw that. Try again, or use Fast." The job runs on its own thread, so it never waits for or holds up the picture model, and works even while Z-Image is loading. With one picture there's nothing to pick: the game goes straight to "Your new puzzle". A drawing took 53 seconds to 2½ minutes in testing (Opus). The server refuses Premium with a photo.

Made-up photos for trying all this are in `fixtures/photos/`.

**One generator.** Every puzzle the Mac makes, for Create puzzle, the gauntlet and the ready gauntlets, comes from `server/generator.py`, as a pipeline of three swappable steps: the **wording** (the idea as typed, the artist's rewrite, a word soup the artist blends, or the photo artist's description), the **picture** (Z-Image with the style line, or redrawing a photo) and the **puzzle** (`convert.js`, cropped to the subject or keeping the frame, or painter v3). The pipelines have names: **current** (artist, then `convert.js`: Create puzzle from words), **photo-0.08** and **photo-0.15** (Create puzzle from a photo), **painter** (as typed, then painter v3: the painter test) and **soup** (the gauntlet). A test only decides which pipeline makes which candidate. In the game, `generator.js`'s `requestPuzzles` is the one way to ask for puzzles.

### The gauntlet

**⚔ Gauntlet** in Free play (signed in) makes five surprise puzzles and plays them one after another.

1. **Word soup.** For each puzzle the server picks 3 to 5 different words from `server/words.json`, a hand-picked list of familiar, drawable words in four groups (describers like "sleepy" or "crystal", creatures, things, and doings like "in a teacup"). Each soup has at least one describer and one creature or thing.
2. **One subject.** The artist (the same rewrite Create puzzle uses) blends the soup into one drawable subject: in a trial run, "shark, deer, fuzzy" became "a fuzzy gray deer-shark with blue fins and white teeth". Z-Image paints it once, with the usual style line; the painter test doesn't apply here.
3. **Five puzzles.** The Mac converts the five pictures as for Create puzzle, and the game saves them, titled with their words ("Frozen, teapot, in space"). The board's header says "Gauntlet 2 of 5". Finishing one offers **Next puzzle**; finishing the fifth shows all five and the total moves.
4. **Their own tab, revealed one at a time.** Free play lists gauntlets on its **Gauntlet** tab (newest first, with how many are done), not under Your puzzles. Each puzzle stays hidden, a "?" card with no picture or words, until the one before it is finished, and a hidden one can't be sent from the chat either. Tapping a revealed one plays it as part of its gauntlet.
5. **Continuing.** Tapping Gauntlet again offers **Continue** at the first unfinished puzzle of the newest gauntlet not yet done, or **New gauntlet**. A gauntlet's five puzzles share an id stem (`custom-g<stem>0` to `4`; the first ones had no "g"), so every signed-in device knows which puzzles belong together and in what order, without anything stored in the browser.

Why this recipe: in a trial, random dictionary words (`/usr/share/dict/words`) gave plain shapes that had nothing to do with the words, and a soup painted exactly as written kept only a word or two. Through the artist, the hand-picked words became one fun subject almost every time. Making a gauntlet takes about 80 seconds or more, almost all of it the artist (13 to 35 seconds per soup), so the server keeps **one ready for each account**:

- **Made ahead, in the background.** While nobody is waiting on a picture, the server makes the next account's gauntlet: the artist writes each soup's subject on a thread of its own, and the picture worker paints it, which keeps the worker busy for under 2 seconds at a time. A player's Create puzzle or gauntlet always goes first. One took about 2 minutes to make this way.
- **Handed out at once.** Tapping Gauntlet takes the account's ready one, so it starts in about a second, and the next one is started straight away. If none is ready yet, it's made while you wait, as before, and the pop-up shows which puzzle is being painted. `gauntlet_start` records whether it was ready (`ready`) and how long the player waited (`ms`).
- **Kept in the database** (`gauntlets`, schema 4, `server/gauntlets.py`), so a restart keeps them; a taken one is deleted. Each holds its five finished puzzles, about 15 KB; ones made before the server converted puzzles hold pictures instead, and are converted when taken. A failed puzzle drops the half-made gauntlet and the server tries again 5 minutes later. `GAUNTLET_READY=0` in `server/.env` turns making them ahead off.
- **The cost:** after each gauntlet someone takes, about 1 to 3 minutes of the local Qwen model (through orchestra) and 10 seconds of painting.

### The painter test

To learn whether painter v3 (better-pixels' picture-to-sprite model) makes puzzles players prefer, the server can make two of each job's four candidates its way (`PAINTER_TEST=1` in `server/.env`; off by default, and then all four are made as today):

- **"current", two candidates:** as today. The artist rewrites the idea, Z-Image paints it with the usual style line, and `convert.js` converts it.
- **"painter", two candidates:** Z-Image paints the player's words exactly as typed, with the same style line, and painter v3 turns the full 512 px picture into puzzle art (`server/painting.py`: Idylwild style, then a cleanup that merges close colors down to at most 10 and clears lone pixels).

This compares two whole pipelines, so it can say which one players prefer, not whether the rewrite or the converter made the difference.

The server shuffles the four candidates for every job, so neither pipeline always shows first. Each pick records its pipeline, its place on screen and the whole order shown (`llm_pick` carries `variant`, `option` and `shown`, e.g. `"painter,current,current,painter"`; `made_puzzle` carries `variant`). The server keeps each job in `server/data/painter-test/<job>/` (not in git): the four full pictures, and per candidate its pipeline, place shown, prompt, seed and puzzle art.

Painter v3 lives in `server/vendor/painter/` (a copy of better-pixels' saved model, kept unchanged; `vendor/` holds other projects' code, which hotel's lint skips; `PAINTER_DIR` can point elsewhere) and is loaded on the picture worker's thread at startup. Its 58 MB weights file isn't in git: `server/vendor/painter/README.md` says where to copy it from, with its checksum. If it can't load, the log says so and Create puzzle runs without the test. If it can't make a puzzle of one picture, `convert.js` makes it instead, marked `painter-failed` so it counts for neither pipeline. The cleanup is a copy of better-pixels' `puzzle.calm` (checked identical on its 30 comparison pictures), so later changes there don't change live puzzles.

An earlier test (the artist's rewrite against the words as typed, Nov 10–14) is over; its saved jobs stay in `server/data/create-test/`.

## Accounts and chat

Accounts are invite-only: they are added on the Mac, and there is no sign-up page. Each account has its own progress and puzzles. Friends (set on the Mac too) can chat and send each other puzzles.

- **Per-account settings.** Settings the game keeps for an account live on the server (`server/prefs.py`, schema 5), not in one browser: so far, which bonus puzzles you've seen (`bonus_seen`, which only ever grows, so two browsers can't undo each other). Text-notification settings are kept per account too (see below). On every load and sign-in the game asks the server who the account is (`GET /api/me`: its id, friends and settings).
- **Analytics.** Signed in, every analytics event (catseye) carries the account's id, never its name, so events can be told apart by account; a guest's carry none. Catseye's own page view, sent before the game loads, carries no account.
- **Signing in** gives the browser a random token, kept in localStorage as `little-jewel:account`; the password is never stored in the browser. The server keeps only scrypt hashes of passwords and SHA-256 hashes of tokens. A token lasts 90 days from its last use, and an account can be signed in on at most 10 browsers. After 20 wrong passwords in 10 minutes, the server refuses all sign-ins for a while; there is no per-account lock.
- **Separate progress.** A signed-in account's saves and puzzles live under `little-jewel:<name>:…` in the browser; a guest's stay under the older `little-jewel:…` keys. The first sign-in in a browser with guest progress asks whether to add it to the account; if yes, it moves over (furthest progress wins per puzzle) and the guest copy is cleared.
- **The old shared password.** Before accounts, everyone with one password shared a single copy of the saves; it was moved into account 1 on the server (see `server/migrate_v91.py`). A browser that still has the password forgets it on its next visit. Any copy of the old saves left in such a browser is treated like any other guest progress: whoever signs in there is asked whether to add it, and can say Not now.
- **Signing out** sends any unsent progress, ends the session on the server (or every session, with Sign out everywhere), and removes the account's copy from the browser. If progress couldn't be sent, it asks first. When a sign-in runs out, the game keeps everything and the corner button says **Sign in again**.
- **Chat.** The chat screen shows the conversation, a message box, and 🧩 to send a puzzle. Messages are kept forever; scrolling up loads older ones back to the first. The game checks for new messages every 3 seconds while the chat is open, every minute otherwise, and not while the page is hidden; the latest 200 are cached in the browser. Messages are always shown as text, never as HTML, and links aren't clickable. Up to 1,000 characters each, and 30 a minute.
- **The on-screen keyboard.** On a phone, tapping the message box slides the whole chat up by the keyboard's height, timed like the keyboard so the two rise together, as in a native chat app: the header goes off the top while you type, and the newest message stays just above the box. Closing the keyboard slides it back. Safari is kept from scrolling the page itself (left alone, it scrolls late and in a jerk). The keyboard's height is a guess the first time, then measured and remembered in the browser. A mouse or keyboard focusing the box does nothing special, and if no on-screen keyboard appears (a hardware keyboard), the chat settles back. All of it is in `chat.js`.
- **Sending puzzles.** Only puzzles you made can be sent. The 🧩 picker has **✦ Create puzzle** at the top, which opens the create pop-up, then lists them; its **Send to chat** sends the new puzzle straight away, and otherwise it waits in the 🧩 list. The friend gets a card in the chat and the puzzle in Free play under Sent to you; tapping the card opens it (and Menu returns to the chat). When they first finish it, the chat shows "… finished it in N moves" to both of you. Only finishing is shared, not partial progress.
- **Notifications.** New messages show as a count on the Chat button and in the tab title. Messages left unread get one text message (see below); there are no push notifications.

Accounts and friends are managed on the Mac, with passwords typed at a hidden prompt (never on a command line or in a file):

```bash
cd server
.venv/bin/python accounts.py add billy
.venv/bin/python accounts.py befriend billy bob
.venv/bin/python accounts.py set-password billy    # also signs them out everywhere
.venv/bin/python accounts.py list                    # each line starts with the account's ID
```

Every account has a permanent number, its **account ID** (billy is 1, bob is 2), which `accounts.py list` shows. textbot's `contacts.json` maps these IDs to phone numbers (see [Texts about unread messages](#texts-about-unread-messages)). **Caveat:** the ID is SQLite's row number, and SQLite can hand the highest one out again if that account is deleted and another added. There is no delete command, but if an account is ever removed by hand, fix textbot's `contacts.json` before adding the next one, or the new account would get texts meant for the old one's phone.

### Texts about unread messages

Ten minutes after the newest message to you, if you still have unread messages, the server texts you once. After that, nothing more until a newer message arrives, which starts the 10 minutes again. Reading the chat within the 10 minutes means no text. The text never includes the messages themselves.

The chat has three kinds of events, and each account chooses which ones text it, under Settings → **Chat notifications** (all on to start; saved per account in the database's `notify_settings` table):

| Switch | Chat event | Text |
| --- | --- | --- |
| New messages | a message | "Bob sent you a new message in Pixel Game" (or "3 new messages") |
| New puzzles | a sent puzzle | "Bob sent you a new puzzle in Pixel Game" |
| A puzzle you sent is finished | "finished it in N moves" | "Bob finished your puzzle in Pixel Game" |

Several kinds combine into one text: "Bob sent you a new message and a new puzzle in Pixel Game". A kind that's switched off is ignored completely: it doesn't start the 10 minutes or appear in a text. Switching one on counts only events from then on, never older unread ones.

- **Who sends it:** jewels decides when (only it knows who has read what), and textbot's notify service on the Mac (`~/projects/textbot/notify.py`, `POST http://127.0.0.1:8765/notify`) sends the iMessage. jewels sends only the **account ID** and the text; the phone numbers live only in textbot's `contacts.json`, under `jewels`, keyed by account ID (`"2"` for bob). An account with no entry there gets no texts (textbot answers 404).
- **How:** a background thread in `server.py` checks once a minute (`chat.due_notices` has the rule, and checks each account's switches every time). `chat_notices.up_to` remembers the newest message already handled, in the database, so a restart never texts twice. Each message gets one try: if textbot is down or answers 404 or 429, the server logs it and moves on, and the chat itself never waits on textbot.
- **Texting anything yourself:** `server/texts.py` sends any text (up to 300 characters) to any accounts, by ID, or to all of them. It checks everything first (unknown IDs, length, the token), so a mistake sends nothing, then texts each account and prints how each one went. One failing (say, no phone number in textbot for that ID) doesn't stop the rest. In code, it's `texts.send_text(db, text, [2])` or `texts.send_text(db, text, "all")`.

  ```bash
  cd server
  .venv/bin/python texts.py "New puzzles are up!" all
  .venv/bin/python texts.py "Dinner's ready" 2
  .venv/bin/python texts.py "Hi, both of you" 1 2
  ```

  It exits with 0 if every text went out, 1 if any didn't, and 2 if nothing was sent because of a mistake. textbot texts each person at most once every 5 minutes, counting the unread-message texts too.
- **Setup:** `TEXTBOT_NOTIFY_TOKEN` in `server/.env` is textbot's `NOTIFY_TOKEN_JEWELS`. Without it, texts are off and the server says so when it starts. Messages from before texts existed never cause one.

## The server

`server/` runs on the Mac: accounts, saves, chat and the picture generator, with all data in one SQLite file, `server/data/jewels.db` (not in git). It also needs Node (for `convert.js`); under launchd it looks in Homebrew's usual places, or `NODE` in `server/.env` can name it.

```bash
cd server && uv sync
uv run server.py                     # listens on http://127.0.0.1:8787
```

The first run downloads the 4-bit picture model (about 6 GB). The artist call needs the oMLX server running with the model named in `server/agents/artist.md`; the server reads `OMLX_API_KEY` from `~/projects/harness/.env` (change this with `HARNESS_ENV`). Set `USE_AGENT=0` to skip it, or `USE_MODEL=0` to run without the picture model (for testing accounts and chat). Set `DB_FILE` to use another database, for example a throwaway one when testing. See `server/.env.example`.

API (all but sign-in and health need `Authorization: Bearer <token>`; the full list is at the top of `server/server.py`): `POST /api/login`, `POST /api/logout`, `GET /api/me`, `PUT /api/prefs`; `GET`/`PUT /api/saves`; `POST /api/puzzles` and `DELETE /api/puzzles/<id>`; `GET`/`POST /api/messages` and `POST /api/messages/read`; `GET`/`PUT /api/notifications`; `POST /api/jobs`, `POST /api/gauntlet` and `GET /api/jobs/<id>`; `GET /health`. `/health` is for monitor-hub (its "Pixel Game generator" tile): plain text `ok` (200) when puzzles can be made, which means the picture model is loaded; otherwise 503 and why (`picture model loading`, `error` or `off`). It doesn't check oMLX, which the artists need: a text job falls back to the words as written if the artist fails, but a photo job fails. CORS allows only the origins in `ALLOWED_ORIGINS`. It runs one picture job at a time and accepts at most 5 waiting jobs. Request bodies are limited to 16 KB, except `POST /api/jobs` (3 MB, for a photo) and `PUT /api/saves` (2 MB).

A page served from localhost uses `http://localhost:8787`. The published site uses `PUBLIC_SERVER` in `account.js`: the Mac's [Tailscale Funnel](https://tailscale.com/kb/1223/funnel) address, which forwards public HTTPS to the server (the server itself listens only on 127.0.0.1). Opening the site with `?server=http://localhost:<port>` points it at a server on the same machine (for testing) and is remembered in that browser; no other address is accepted, so a link can never send a sign-in or saves elsewhere. If the Mac is asleep, offline, or not running the server, the game keeps working from the browser's own copy.

### Keeping it running on the Mac

- **Server:** the LaunchAgent `~/Library/LaunchAgents/com.little-jewel.generator.plist` starts `server.py` from `server/.venv` at login and restarts it if it exits. It runs under `caffeinate -i -s`, so the Mac stays awake while the server runs. Logs go to `server/logs/launchd.log`. Restart after changing the server with `launchctl kickstart -k gui/$(id -u)/com.little-jewel.generator`, and stop it with `launchctl bootout gui/$(id -u)/com.little-jewel.generator`.
- **Funnel:** set up once with `tailscale funnel --bg 8787` (on macOS the CLI is `/Applications/Tailscale.app/Contents/MacOS/Tailscale`). The setting persists, but it works only while the Tailscale app is running and signed in, so keep **Launch Tailscale at login** on. Check it with `tailscale funnel status`; turn it off with `tailscale funnel --https=443 off`.
- **Artist:** the oMLX server must be running for the artist call. Without it, each request falls back to the idea as written.

### Saves on the server

Each account's progress is one row per puzzle in the database, with a revision number. The game syncs when it loads, after signing in, a few seconds after each move, when a level is finished, when the page goes into the background and when it comes back. A sync sends any new puzzles and removals, downloads what changed since the last sync, then sends the saves changed in this browser:

- **Each save goes up with the revision it was based on.** If nothing else saved that puzzle since, the server takes it as it is, even if it has fewer jewels home. If another device saved in between, the copy with more jewels home wins (then the newer one), and the browser gets the winner back. If that puzzle is on screen, the board switches to it ("Picked up from your other device"). So a stale browser can no longer roll back progress made elsewhere.
- **The server counts jewels itself** (a Python copy of the game's rules in `server/saves.py`), using the shipped puzzles in this checkout's `assets/` and made puzzles from the database, and rejects saves that don't fit their puzzle.
- **Made puzzles** are checked before they are stored, since they are drawn in other people's browsers: 32 × 32, valid pixels, 2–16 `#rrggbb` colors each used at least once, and a title of up to 200 characters.
- **Backups:** each time the server starts, and once a day, it copies the whole database to `server/data/backups/jewels-YYYY-MM-DD.db` and keeps the last 30. A schema upgrade first saves `jewels-before-v<N>.db`. The backups cover saves, puzzles and chat together. They stay on the Mac; if its disk fails, they go with it.

The shared saves from before accounts were moved into Billy's account with `server/migrate_v91.py`; the original file is kept as `server/data/saves-v91.json`.

**Known weakness:** browsers allow about 5 MB of localStorage, and one `PUT` is limited to 2 MB and 300 saves (the rest go in the next sync). A browser holding hundreds of made puzzles could reach the localStorage limit.

## GitHub Pages

The production URL is [https://momoswebsiteofthehour.com](https://momoswebsiteofthehour.com). A GitHub Actions workflow tests and deploys the static game whenever `main` changes. The custom domain is configured in the repository's Pages settings.

In the repository's **Settings → Pages**, the build source must be **GitHub Actions** and the custom domain must be `momoswebsiteofthehour.com`. At the DNS provider, point the apex domain to GitHub Pages using GitHub's current documented apex-domain records. DNS propagation and HTTPS certificate issuance can take time after the first successful deployment.

**One address.** Browsers keep separate saves for `http://` and `https://`, so a player who switched between them would see their progress vanish. When the game loads on `http://momoswebsiteofthehour.com`, it packs that browser's guest saves into the link (`#carry=…`, compressed; the part after `#` is never sent to a server, and no sign-in is included) and moves to the `https://` address, which merges them into the guest saves there (signing in offers to add them to an account) and removes the `#carry` part from the address. Once players have visited the old address once, turning on **Enforce HTTPS** in the Pages settings is safe; turned on earlier, GitHub's redirect would skip that handoff.

Open the resulting HTTPS URL in iPhone Safari. The game doesn't prompt players to add it to the Home Screen (an earlier pop-up was removed). Added by hand, its Home Screen icon is `assets/apple-touch-icon.png`, the first level's art at 180 × 180. The Home Screen version keeps its own storage on iOS, so guest progress stays in Safari, and signing in brings an account's progress along. Safe-area padding and responsive layout support browser play without a native app. Add to Home Screen provides a standalone window. An initial network connection is required; offline caching is not implemented.

## Implementation and verification

`game.js` contains the puzzle state and legal transfers. The game's screens and pop-ups are each a module that builds what it shows and gets what it needs from `app.js`: `board.js` (the puzzle on screen: drawing, sparkles and ripples, pinch, pan and taps, the shelf, moves and their animations), `freeplay.js` (Free play's screen and tabs, its puzzle cards and the bonus dot; its screen's markup too), `gallery.js` (its screen and the save pop-up), `settings.js` (its screen's markup too), `account-ui.js` (the name menu, signing in and out, and moving a guest's progress), `create.js` (the create-a-puzzle pop-up), `gauntlet.js` and `chat.js`; `dialog.js` is the one pop-up they share. `app.js` (about 220 lines) loads the puzzles, keeps the account in sync, switches screens and connects the modules. `library.js` loads built-in puzzles and keeps each profile's saves and puzzles in localStorage; `account.js` signs in and makes every server call; `sync.js` syncs an account with the server; `chat.js` runs the chat screen; `generator.js` asks the Mac for puzzles; `convert.js` turns a picture into puzzle art (run by the server). On the server, `server.py` routes requests to `accounts.py`, `saves.py` and `chat.py`, which share the SQLite database in `db.py`; `generator.py` makes puzzles (its converter runs `convert.js` in Node through `convert_worker.mjs`, and `painting.py` runs painter v3); `gauntlets.py` keeps the ready gauntlets. `assets/art.json` preserves the imported image. The deterministic scramble exchanges connected patches while preserving the exact color inventory. It is a recreation of the observed mechanics with our own puzzle generation, not the original game's level data.

`npm test` also loads the actual app entry point against a small DOM to verify transfers, shelf selections without camera changes, pinch zoom, gesture cancellation, the start screen, free play, the gallery and returning to the start screen after a level. The puzzle tests check the tutorial's full board → shelf → board sequence, diagonal connectivity, disconnected destinations, shelf limits, invalid transfers, inventory conservation, deterministic scrambling and save validation. `sync.test.js` checks how saves merge, that removals stick, and that packed saves unpack unchanged; the app tests also check the `http` → `https` handoff, signing in and out, separate progress per account, moving guest progress, the chat (messages shown as text, puzzle cards that open), sending only your own puzzles and the Settings screen. `server/test_server.py` (run with `cd server && .venv/bin/python -m unittest test_server`) checks sign-in, tokens, the per-puzzle save rule, made-puzzle checks, sending, completion notices, chat paging, retries, rate limits, backups and the painter test (its plan, valid painter art, the fallback, and the shuffled order kept) against a throwaway database. `deploy.test.js` follows everything `index.html` loads, and every module those import, and fails if any of it is missing from the files the GitHub Pages workflow copies, so a forgotten module stops the deploy instead of breaking the live game. `convert.test.js` checks that the original art converts back exactly, that a noisy picture becomes a solvable puzzle with no isolated pixels, and that every built-in puzzle can be finished using hint moves. There are no frameworks, remote fonts, or external runtime dependencies; the only outside script is the catseye analytics snippet, allowed by the page's Content-Security-Policy.

### Running the tests with hotel

[hotel](../hotel) runs all of the tests with one command; `hotel.toml` lists them. Install it once
(`uv tool install --editable ~/projects/hotel`, then `npm install --prefix ~/projects/hotel/suites/js-lint`).

- `hotel test` runs the quick ones: hotel's shared rules for Python and JavaScript (`python-lint`,
  `js-lint`; `server/vendor/` is skipped), `npm test`, and the server tests.
- `hotel test --full` also runs the phone checks (`suites/phone/`). hotel serves the site on port 4180
  while they run, and Playwright opens it in the Chrome already on the Mac. At a small and a large iPhone
  size (375×667 and 430×932), as a guest and signed in, each screen must fit: the start screen with
  either set of levels, the game, Free play, the gallery, the chat and Settings. Nothing may scroll but
  the parts meant to (the chat, Free play's and the gallery's lists, the shelf), nothing may be cut off,
  text boxes use 16px text, and pinch-to-zoom stays on for the page. A crowded Free play (40 puzzles) and
  chat (60 messages) must scroll only their lists. The same tests play the main flows end to end: the chat's
  cards (who sent what, how far each got, a finished note, a missing puzzle) and retrying a message that
  failed; a puzzle a friend sent arriving through sync; a move on the board reaching the server; and
  pinching the board, which zooms the board and not the page. Any error on the page fails a test. Every call to the server gets a fake reply in the
  test and nothing else leaves the Mac, so no real account, save or catseye event is touched. What these
  can't check is the on-screen keyboard; that still needs the simulator.
- Tests under `suites/` are added and replaced only with `hotel add` and `hotel edit`, which keep a record
  in `suites/changes.txt`. The unit tests (`*.test.js`, `server/test_server.py`) stay where they are.
- No hooks are installed: nothing runs the tests automatically yet.

Test data lives in `fixtures/`, never in `assets/` (which ships with the game). So far that is `fixtures/photos/`: made-up photos for trying Create puzzle from a photo by hand, each with what it tests in its README; no automated test reads them yet.

## Exceptions and flags

- **Premium sends the player's words to Anthropic.** Everything else in Create stays on this Mac. The pop-up's Premium description doesn't say so (by choice); photos never go (Premium refuses them).
- **Premium uses the Claude plan** the `claude` command is signed in to, with no limit per player yet.
- **The always-on server needs the `claude` command and its own Claude sign-in:** a `PATH` in the LaunchAgent that includes `~/.local/bin` (orchestra looks the command up on `PATH`, and launchd's default doesn't have it), and a long-lived token from `claude setup-token`, as `CLAUDE_CODE_OAUTH_TOKEN` in the LaunchAgent's environment. Without them, Premium jobs fail with the "use Fast" message.
