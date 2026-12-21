import tkinter as tk
import re
import sys

from subprocess import Popen, PIPE

class PP20MeritsMonitor:

    name: str = 'PowerPlay Merits Monitor'

    def __init__(self, logger = None):
        self.logger = logger
        self.meritsGained = {}
        self.meritsTotal = None

    def load(self) -> str:
        return __class__.name

    def unload(self):
        return

    def create_ui(self, parent):
        self.parent = parent

        self.lbl_systems = tk.Label(parent)
        self.lbl_systems['justify'] = tk.LEFT
        self.lbl_systems['anchor'] = tk.W
        self.lbl_systems['wraplength'] = 200
        self.lbl_systems['text'] = ''
        self.lbl_merits = tk.Label(parent)
        self.lbl_merits['justify'] = tk.RIGHT
        self.lbl_merits['anchor'] = tk.E
        self.lbl_merits['text'] = ''

        self.popup = tk.Menu(parent, tearoff = 0);
        self.popup.add_command(label='Power Play Merits', state=tk.DISABLED)
        self.popup.add_command(label='copy to clipboard', command=self.to_clipboard)
        self.popup.add_command(label='clear gained merits', command=self.reset_merits)

        self.lbl_systems.bind('<Button-3>', self.toggle_popup)
        self.lbl_merits.bind('<Button-3>', self.toggle_popup)

        return (self.lbl_systems, self.lbl_merits)

    def update_ui(self):
        self.lbl_systems['text'] = ''
        self.lbl_merits['text'] = ''

        if False: # show merits till next level up
            self.lbl_systems['text'] += 'Next level up:\n'
            self.lbl_merits['text'] += f'{self.next_level():,d} Ms\n'

        if self.meritsGained:
            for system, merits in self.meritsGained.items():
                self.lbl_systems['text'] += f'{system}\n'
                self.lbl_merits['text'] += f'{merits:,d} Ms\n'

            self.lbl_systems['text'] = self.lbl_systems['text'].rstrip()
            self.lbl_merits['text'] = self.lbl_merits['text'].rstrip()
            self.parent.grid()
        else:
            self.parent.grid_remove()

    def toggle_popup(self, event):
        try:
            if self.popup.winfo_ismapped():
                self.popup.unpost()
            else:
                self.popup.post(event.x_root, event.y_root)
        finally:
            self.popup.grab_release()

    def add_merits(self, system, amount):
        if system is None:
            return
        if system not in self.meritsGained:
            self.meritsGained[system] = 0
        self.meritsGained[system] += amount
        if self.meritsGained[system] <= 0:
            del self.meritsGained[system]

    def reset_merits(self):
        self.logger.info('clearing gained merits')
        self.meritsGained = {}
        self.update_ui()

    def to_clipboard(self):
        self.logger.info('copy merits to clipboard')

        if len(self.meritsGained) == 0:
            return

        text = ''
        prefix = '- ' if len(self.meritsGained) > 1 else ''
        for system, merits in self.meritsGained.items():
            text += f'{prefix}{system} - {merits:,.0f}\n'
        text = text.rstrip()

        if sys.platform == "linux" or sys.platform == "linux2":
            command = Popen(["xclip", "-selection", "c"], stdin=PIPE)
            command.communicate(input=text.encode(), timeout=1)
        else:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(text)
            self.parent.update()

    def next_level(self):
        match self.meritsTotal:
            case n if n >= 15000:
                return 8000 - (self.meritsTotal - 15000) % 8000
            case n if n >= 9000:
                return 15000 - self.meritsTotal
            case n if n >= 5000:
                return 9000 - self.meritsTotal
            case n if n >= 2000:
                return 5000 - self.meritsTotal
            case _:
                return 2000 - self.meritsTotal

    def journal_StartUp(self, entry, system):
        return True # force UI update

#{ "timestamp":"2026-08-04T06:09:22Z", "event":"Powerplay", "Power":"Yuri Grom", "Rank":1237, "Merits":9875330, "TimePledged":55411503 }
    def journal_Powerplay(self, entry, system):
        self.meritsTotal = entry['Merits']
        return True

#{ "timestamp":"2026-08-04T06:19:09Z", "event":"PowerplayMerits", "Power":"Yuri Grom", "MeritsGained":780, "TotalMerits":9876110 }
    def journal_PowerplayMerits(self, entry, system):
        self.add_merits(system, entry['MeritsGained'])
        self.meritsTotal = entry['TotalMerits']
        return True

#{ "timestamp":"2026-09-20T09:59:30Z", "event":"SendText", "To":"local", "Message":"merits -2000", "Sent":true }
    def journal_SendText(self, entry, system):
        words = entry['Message'].split(' ', 2)
        if len(words) < 2:
            return False
        if words[0] != '!merits':
            return False
        if words[1] == 'reset':
            self.reset_merits()
            return True
        if len(words) == 3:
            system = words[2]
        try:
            self.add_merits(system, int(words[1]))
            return True
        except:
            return False

#{ "timestamp":"2026-08-04T06:14:34Z", "event":"PowerplayCollect", "Power":"Yuri Grom", "Type":"gromwartrophies", "Type_Localised":"Grom's Military Supplies", "Count":250 }
#{ "timestamp":"2026-08-04T06:19:09Z", "event":"PowerplayDeliver", "Power":"Yuri Grom", "Type":"gromwartrophies", "Type_Localised":"Grom's Military Supplies", "Count":250 }

# PowerPlay commodities:
#   can be collected every 30m
#   level up: resets timer
#
# Scenario's to test:
#
#   t0 0:00 collect all
#   t1 0:30 one available
#?? t2 0<60 level up = collect 2
#
#   t0 0:00 collect all
#   t1 0<30 level up = collect 1
#?? t2  +30 collect 2
#
#   t0 0:00 collect all
#?? t1 0<30 level up 2x = collect 2
