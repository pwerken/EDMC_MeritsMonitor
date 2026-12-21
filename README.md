# PowerPlay Merits Monitor plugin for [EDMC](https://github.com/EDCD/EDMarketConnector/wiki)

PowerPlay Merits Monitor tracks the merits earned during the current EDMC
session and groups them by system.

## Installation

 1. If you are on linux, you'll need to make sure *xclip* is installed before
    using the plugin.
 2. Clone this repository *or* download and extract the
    [repository zip archive](https://github.com/pwerken/EDMC_PPMeritsMonitor/archive/main.zip)
    in your EDMC plugin directory.
 3. Then (re)start EDMC.

## Usage

The plugin listens to Elite Dangerous journal events for
`PowerplayMerits`. When merits are gained in a system, it shows the system and
the number of merits gained in the EDMC window.

The display is hidden when no gained merits are recorded. It is reset on
restart, and it does not save its values between EDMC sessions.

Right-click anywhere in the merits display to open its context menu:

- **copy to clipboard** copies the systems and merit totals. Multiple systems
  are formatted as a bullet list.
- **clear gained merits** resets the displayed totals.

### Local chat commands

Send commands in Elite Dangerous local chat:

- `!merits <number>` adjusts the merit count for the current system.
- `!merits <number> <system>` adjusts the merit count for the named system.
- `!merits reset` clears all gained-merit totals.

Use a positive number to add merits or a negative number to subtract merits.
Systems with a resulting count of zero or less are removed from the display.

## Notes

Merits can be reported late, so a delayed `PowerplayMerits` event may be
assigned to the system you are in at that time rather than the system where
the merits were earned or handed in.

Powerplay data and goods that require handing in in another system can also
appear under that hand-in system. Check the system attribution when such goods
are turned in.
