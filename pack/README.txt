CB500 MOD PACK FOR RIDE 5  (version 2)

Adds a 1994 Honda CB500 race bike, five circuits (Pembrey, Darley Moor, Lydden Hill,
Anglesey, Mallory Park) and two seasons with numbered rivals: "British Historic Racing 2027" (14 races, 20 on
the grid) and "Bemsee 2027" (24 races, 30 on the grid).

ARE YOU ONE OF THE RIDERS?
  Pick your name in the installer. You ride with your own number, and Michael Wellington (159) joins the grid.
  All the 2026 Bemsee riders are on the list, but only the top 29 are on the grid. Pick one of the others
  and you take the place of a rider picked at random.
  If you are not on the list, type your name and race number. The number is painted on your bike, and you
  take the place of a rider picked at random. Only Michael Wellington rides the white 159.
  To change it later, run the installer again.

Free, for private use. Not made or endorsed by Milestone. It contains no files from the game: it builds
the mod from your own copy. Please share this installer, never the finished .pak file.

USE IT OFFLINE ONLY.

INSTALL
  Windows: close RIDE 5, run the installer, choose the RIDE 5 folder.
  By hand (any system, needs Python 3.9+ and numpy):
    python3 build_mod.py "<RIDE 5 folder>"         then copy the finished .pak into ride5/Content/Paks
    python3 season.py add "<SaveGames folder>"     adds both seasons; your old save file is copied first
                                                   (add --rider "Name from the list" or --name "Your name")
    For your own number: write a text file with an empty first line, your name on line 2 and the number on line 3,
    and add --choice "<that file>" to both commands.

PLAY
  Race > Race Creator > My Competitions

REMOVE
  Windows: run "Uninstall CB500 mod.exe" in the RIDE 5 folder. By hand: season.py remove, then delete the .pak.

The rivals' names, numbers and pace come from published race results. Riders who would rather
not be in it: tell whoever gave you this and you will be taken out.

CREDITS
  Circuit outlines: (c) OpenStreetMap contributors, Open Database Licence, openstreetmap.org/copyright
  Heights: Environment Agency and Natural Resources Wales LiDAR, Open Government Licence v3.0
