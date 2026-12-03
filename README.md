# Browser History & Tab Cycle Engine

Browser Back/Forward and multi-tab simulator with per-tab history, a full action log, and automatic consistency checks after every action.

**[Live Demo](https://balajiyaswanth1.github.io/browser-history-tab-engine/)**

## Screenshots

![Screenshot 1](Screenshot%202026-12-04%20022404.png)

![Screenshot 2](Screenshot%202026-12-04%20022456.png)

![Screenshot 3](Screenshot%202026-12-04%20022531.png)

![Screenshot 4](Screenshot%202026-12-04%20022554.png)

## About

Anyone who has used a web browser knows the Back and Forward buttons and the habit of keeping many tabs open. This project recreates that behaviour in a program. You can visit a page, step back, step forward, open a new tab and switch between tabs, while the program remembers everything in the right order and verifies itself after every action.

The key challenge it handles: **visiting a new page after going back replaces the old forward history**, exactly like a real browser.

## Features

- **Visit, Back, Forward:** navigate within a tab, with Back and Forward disabled when there is nowhere to go
- **Multiple tabs:** open a new tab, click a tab to switch, or use Next Tab / Previous Tab (wraps around)
- **Independent histories:** every tab keeps its own back list, current page and forward list
- **Close tab:** closing keeps the active tab valid, and the last tab cannot be closed
- **Action log:** every action, including rejected ones, is recorded with a sequence number, time and tab
- **Consistency check:** the state is validated after every action, and each action's own rule is asserted too (for example, forward history must be empty after a visit)
- **Error handling:** empty or over-long page names, revisiting the current page, back or forward with no history, invalid tab switches and closing the last tab all show a clear message
- **Built-in self-test:** one click runs 13 automated tests on a throwaway state, then restores your session
- **Dark UI:** simple, clean, and focused on functionality

## How it works

Each tab is a small object:

```js
{ name: "Tab 1", back: [], current: "Home", forward: [] }
```

| Action  | What happens |
|---------|--------------|
| Visit   | push `current` onto `back`, set the new page as `current`, **clear `forward`** |
| Back    | push `current` onto `forward`, pop `back` into `current` |
| Forward | push `current` onto `back`, pop `forward` into `current` |
| New tab | add a tab starting at `Home` and make it active |
| Switch  | change the active tab index (Next / Previous wrap around) |

After every action the engine checks that:

1. at least one tab exists and the active tab index is valid
2. tab names are unique
3. every tab has a current page and valid history lists with no empty entries
4. the action's own rule held (forward cleared after a visit, page count unchanged after Back or Forward, tab count changed by exactly one after open or close)

If any check fails, the status badge turns red and the problem is listed.

## Run it locally

No install or build step is needed.

1. Download or clone this repository
2. Open `index.html` in any modern browser

```bash
git clone https://github.com/BALAJIYASWANTH1/browser-history-tab-engine.git
cd browser-history-tab-engine
```

## Demo walkthrough

1. Visit `google.com`, `youtube.com` and `github.com`
2. Press **Back** twice, then visit `amazon.com`. The forward history is cleared and Forward is disabled
3. Click **Visit** with an empty box to see the error message
4. Open a **New Tab**, visit two pages, then switch tabs with **Next Tab**, **Previous Tab** or by clicking a tab
5. Watch the **Consistency Check** and **Action Log** update after each step
6. Click **Run Self-Test** to run all 13 tests

## Tech stack

- HTML, CSS and vanilla JavaScript
- Single file, no dependencies

## Project structure

```
browser-history-tab-engine/
├── index.html   # UI and engine
└── README.md
```

## Author

CH.BALAJI YASWANTH REDDY, [GitHub](https://github.com/BALAJIYASWANTH1)
