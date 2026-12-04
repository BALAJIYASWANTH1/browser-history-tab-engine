"""Browser History and Tab Cycle Engine

Supports: visit, back, forward, new_tab, switch_tab (and cycle_tab).
Every action is logged, and invariants are verified after every action.
"""

from dataclasses import dataclass, field

HOME = "about:blank"
MAX_PAGE_LEN = 20


class InvariantError(Exception):
    pass


@dataclass
class Tab:
    history: list = field(default_factory=lambda: [HOME])
    pos: int = 0  # index of the current page in history

    @property
    def current(self):
        return self.history[self.pos]


class BrowserEngine:
    def __init__(self):
        self.tabs = [Tab()]
        self.active = 0
        self.log = []
        self._record("init", None)

    # ---------- actions ----------
    def visit(self, url):
        if not self.tabs:
            self._record("visit", url, False)
            return False

        if not isinstance(url, str) or not url.strip():
            self._record("visit", url, False)
            return False

        url = url.strip()

        if len(url) > MAX_PAGE_LEN:
            self._record("visit", url, False)
            return False

        tab = self.tabs[self.active]

        if url == tab.current:
            self._record("visit", url, False)
            return False

        # Visiting after going back replaces forward history
        tab.history = tab.history[:tab.pos + 1]
        tab.history.append(url)
        tab.pos += 1

        self._record("visit", url)
        return True

    def back(self):
        if not self.tabs:
            self._record("back", None, False)
            return False

        tab = self.tabs[self.active]

        if tab.pos == 0:
            self._record("back", None, False)
            return False

        tab.pos -= 1
        self._record("back", None)
        return True

    def forward(self):
        if not self.tabs:
            self._record("forward", None, False)
            return False

        tab = self.tabs[self.active]

        if tab.pos >= len(tab.history) - 1:
            self._record("forward", None, False)
            return False

        tab.pos += 1
        self._record("forward", None)
        return True
    
    def new_tab(self, url=None):
        if url is not None:
            if not isinstance(url, str) or not url.strip():
                self._record("new_tab", url, False)
                return False

            url = url.strip()

            if len(url) > MAX_PAGE_LEN:
                self._record("new_tab", url, False)
                return False

        new = Tab()

        if url is not None and url != HOME:
            new.history.append(url)
            new.pos += 1

        self.tabs.append(new)
        self.active = len(self.tabs) - 1

        self._record("new_tab", url)
        return True

    def switch_tab(self, index):
        ok = 0 <= index < len(self.tabs)
        if ok:
            self.active = index
        self._record("switch_tab", index, ok)
        return ok

    def cycle_tab(self, direction=1):
        """Move to the next or previous tab, wrapping around."""
        if len(self.tabs) < 2:
            self._record("cycle_tab", direction, False)
            return False

        self.active = (self.active + direction) % len(self.tabs)

        self._record("cycle_tab", direction)
        return True
    
    def close_tab(self, index=None):
        if not self.tabs:
            self._record("close_tab", index, False)
            return False

        if index is None:
            index = self.active

        if not isinstance(index, int) or not 0 <= index < len(self.tabs):
            self._record("close_tab", index, False)
            return False

        old_active = self.active
        self.tabs.pop(index)

        if not self.tabs:
            self.active = -1

        elif index < old_active:
            self.active = old_active - 1

        elif index == old_active:
            self.active = min(index, len(self.tabs) - 1)

        self._record("close_tab", index)
        return True

    # ---------- bookkeeping ----------
    def _record(self, action, arg, ok=True):
        current_tab = None

        if self.tabs and self.active != -1:
            current_tab = self.tabs[self.active]

        self.log.append({
            "n": len(self.log) + 1,
            "action": action,
            "arg": arg,
            "ok": ok,
            "active_tab": self.active,
            "page": current_tab.current if current_tab else None,
        })

        self.check_invariants()

    def check_invariants(self):
        # Zero tabs are allowed
        if not self.tabs:
            if self.active != -1:
                raise InvariantError(
                    "active index must be -1 when no tabs exist"
                )
            return True

        if not 0 <= self.active < len(self.tabs):
            raise InvariantError(
                f"active tab {self.active} out of range"
            )

        for i, tab in enumerate(self.tabs):
            if not tab.history:
                raise InvariantError(f"tab {i} has empty history")

            if not 0 <= tab.pos < len(tab.history):
                raise InvariantError(
                    f"tab {i} position {tab.pos} out of range"
                )

            if tab.history[0] != HOME:
                raise InvariantError(
                    f"tab {i} history lost its start page"
                )

            for page in tab.history[1:]:
                if not isinstance(page, str) or not page:
                    raise InvariantError(
                        f"tab {i} has an invalid page"
                    )

                if len(page) > MAX_PAGE_LEN:
                    raise InvariantError(
                        f"tab {i} has a page longer than 20 characters"
                    )

        return True
    # ---------- display ----------
    def state(self):
        if not self.tabs:
            return "No tabs open."

        lines = []
        for i, t in enumerate(self.tabs):
            marker = "*" if i == self.active else " "
            pages = [
                f"[{u}]" if j == t.pos else u
                for j, u in enumerate(t.history)
            ]
            lines.append(f"{marker} Tab {i}: " + " > ".join(pages))
        return "\n".join(lines)

def demo():
    b = BrowserEngine()
    b.visit("a.com")
    b.visit("b.com")
    b.visit("c.com")
    b.back()
    b.back()
    assert b.tabs[0].current == "a.com"
    b.visit("d.com")  # must wipe b.com and c.com from forward history
    assert b.tabs[0].history == [HOME, "a.com", "d.com"]
    assert b.forward() is False
    b.new_tab("e.com")
    b.visit("f.com")
    b.back()
    b.switch_tab(0)
    assert b.tabs[0].current == "d.com"
    b.cycle_tab()
    assert b.active == 1 and b.tabs[1].current == "e.com"
    b.cycle_tab()  # wraps around
    assert b.active == 0
    assert b.switch_tab(9) is False  # invalid switch is rejected safely

    print(b.state())
    print("\nAction log:")
    for e in b.log:
        print(f"{e['n']:>2}. {e['action']:<10} arg={e['arg']!s:<7} "
              f"ok={e['ok']!s:<5} tab={e['active_tab']} page={e['page']}")
    print("\nAll invariants held after every action.")


def cli():
    """Simple text interface: type commands, see the state after each one."""
    b = BrowserEngine()
    help_text = ("Commands: visit <page> | back | forward | new [page] | "
                 "switch <n> | next | state | log | help | quit")
    print(help_text)
    print(b.state())
    while True:
        try:
            line = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            print("Please type a command.")
            continue
        cmd, _, arg = line.partition(" ")
        arg = arg.strip()
        cmd = cmd.lower()
        try:
            if cmd == "visit":
                if not arg:
                    print("Error: visit needs a page name.")
                    continue
                b.visit(arg)
            elif cmd == "back":
                if not b.back():
                    print("Error: no earlier page in this tab.")
            elif cmd == "forward":
                if not b.forward():
                    print("Error: no forward history.")
            elif cmd == "new":
                b.new_tab(arg or None)
            elif cmd == "switch":
                if not (arg.isdigit() and b.switch_tab(int(arg))):
                    print("Error: no such tab.")
            elif cmd == "next":
                b.cycle_tab()
            elif cmd == "log":
                for e in b.log:
                    print(f"{e['n']:>2}. {e['action']:<10} ok={e['ok']} tab={e['active_tab']} page={e['page']}")
                continue
            elif cmd == "help":
                print(help_text)
                continue
            elif cmd in ("quit", "exit"):
                break
            else:
                print("Unknown command. Type help.")
                continue
        except InvariantError as err:
            print("INCONSISTENT STATE:", err)
            break
        print(b.state())
        print("State is consistent.")


if __name__ == "__main__":
    import sys
    demo() if "--demo" in sys.argv else cli()
