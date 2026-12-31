# CB500 mod pack for RIDE 5

![The CB500 in a race](images/cb500.jpg)

A free, unofficial mod for RIDE 5 on Windows. It adds:

- **A 1990s Honda CB500 race bike**
- **Five British circuits:** Pembrey, Darley Moor, Lydden Hill, Anglesey and Mallory Park
- **British Historic Racing 2027:** 14 races, 20 riders on the grid
- **Bemsee 2027:** 24 races over 6 rounds, 30 riders on the grid

![The five circuits](images/dressed-tracks.jpg)

## How real is it?

### The riders

Each rider's ability is based on their **2026 results**. British Historic Racing uses riders' best laps, and Bemsee uses their championship positions. The further down the order a rider finished, the slower they qualify and the less power and grip their bike has.

The gaps are smaller than in real life, to keep the racing close. The order won't match the real results every time.

### The bike

The bike is modelled on a real 1990s Honda CB500 race bike:

| | |
| --- | --- |
| Power | 47 hp at the wheel |
| Weight | 160 kg wet |
| Wheelbase | 1,430 mm |
| Rake and trail | 27.33° and 113 mm |
| Tyres | 110/70 front, 140/70 rear |
| Gearing | 15/42 sprockets, 1.947 primary drive, standard six-speed gearbox |
| Front brake | one disc |

The shape follows photos of the real bike: two-cylinder engine, high-level exhaust, no clocks and no passenger footpegs. Brake strength is an estimate, based on similar light bikes.

## Install

1. Start RIDE 5 once if you never have, then close it.
2. Download **CB500-mod-for-RIDE-5-setup.exe** from [Releases](../../releases/latest).
3. Run it. It isn't signed, so Windows may warn you: choose *More info*, then *Run anyway*.
4. Check the RIDE 5 folder, then say who you are (see [Your bike and number](#your-bike-and-number)).

It builds the mod from your own copy of the game, which takes a few minutes and needs about 6 GB free.

To race: **Race > Race Creator > My Competitions**. A track can take up to two minutes to load.

**Play offline only while the mod is installed.**

## Your bike and number

| In the installer | What you get |
| --- | --- |
| **Pick your name from the list** | You ride with your own number |
| **You're not on the list** | Type your name and race number, and the number is painted on your bike |
| **Pick Michael Wellington** | The white 159, which nobody else gets |

All the 2026 Bemsee riders are on the list with their real race numbers, taken from the [TSL results](https://www.tsl-timing.com/Results/bmcrc/2026), but only the top 29 race on the grid. Pick one of the others, or type your own name, and you take the place of a rider picked at random in each season.

To change your choice, run the installer again.

## Updating

Close RIDE 5 and run the new installer over the old version. There's no need to uninstall first.

- It remembers your name, number and place on the grid.
- A season you've started carries on, with your points and results.
- Your other competitions stay, and the old competitions file is backed up.

## Remove

Run **Uninstall CB500 mod.exe** in the RIDE 5 folder. Your other competitions stay.

## Not tested yet

The installer has been tested on a Windows setup running on a Mac, not yet on a real Windows PC. If RIDE 5 won't start with the mod in, uninstall it and let us know, with a picture of any message.

## Sharing

Share the installer or this page, **never the finished `.pak` file**, which contains parts of the game. The pack holds measurements, artwork, scripts and lists of differences. The rest comes from each player's own game.

Free, for private use, and not made or endorsed by Milestone, Honda, the circuits or the race clubs.

## Riders' names

Names, numbers and results come from published race results. If you're in it and would rather not be, open an issue and you'll be taken out.

## What's here

| Folder | Holds |
| --- | --- |
| `pack/` | everything the installer uses, and the steps for building by hand (`pack/README.txt`) |
| `installer/` | the source of the Windows installer (NSIS) |

## Credits

- Circuit outlines: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), Open Database Licence
- Heights: Environment Agency and Natural Resources Wales LiDAR, Open Government Licence v3.0
