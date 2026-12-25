# RTS faction asset pack

49 Blender-built models for six factions. Each faction has 3 land, 2 naval and 2 air units plus one super weapon (the US super weapon is two models: ground uplink and satellite).

## What's here
- `models/<Faction>/glb/` game-ready GLB (Godot, Unreal, three.js, Unity with glTFast)
- `models/<Faction>/fbx/` FBX with embedded textures (Unity, Unreal)
- `models/<Faction>/<Faction>_all.blend` editable Blender 5.3 file with the whole faction
- `previews/` one sheet per faction, plus `all_factions.jpg`
- `manifest.json` size, triangle count and movable parts for every model
- `source/` the Python that builds everything, including the intro video

## Using them
- **Scale:** 1 unit = 1 metre at real-world size. Ships are therefore 10 to 30 times longer than tanks. For Red Alert style readability, start with ships at about 0.25 and aircraft at about 0.8, then tune.
- **Facing:** forward is -Y in Blender and +Z in glTF. Land units and buildings sit on the ground at 0. Ships float with the waterline at 0. Aircraft are centred on the fuselage, wheels up unless the real aircraft has fixed gear.
- **Team colour:** every unit has a separate material named `M_<Faction>_team`. Change that one colour to recolour a player.
- **Movable parts:** turrets, barrels, launchers, rotors, radars and missiles are separate objects with pivots in the right place, so you can rotate them from code. There are no baked animations.
- **Not included:** collision meshes, lower-detail versions, damaged states and base buildings.

## Accuracy
Shapes and sizes follow public sources and are simplified for a game camera. The Choe Hyon, Hero Kim Kun Ok, Chonma-20, GJ-11, Poseidon and Hurricane are known mainly from photos and outside estimates, so treat their details as approximate. Super weapon structures are invented for the game; only the technology they're based on is real.

## Super weapons
| Faction | Weapon | Effect idea | Real basis |
|---|---|---|---|
| United States | Thor | Tungsten rods dropped from orbit. A precise strike that punches through bunkers, with no fallout. | 1950s Project Thor concept |
| Russia | Poseidon | A nuclear-powered torpedo that surfaces near the coast and floods bases and fleets with a radioactive wave. | Status-6 / Poseidon, revealed 2018 |
| Israel | Iron Beam Citadel | A sustained laser that sweeps a line across the map and burns down missiles, aircraft and armour. | Iron Beam laser, delivered Dec 2025 |
| Japan | Railgun Battery | A hypersonic slug that crosses the whole map in a straight line and hits everything along it. | Railgun trials aboard JS Asuka |
| North Korea | Hwasong-17 | One huge ballistic missile. The biggest blast in the game, with the longest warning. | Hwasong-17 ICBM, 11-axle launcher |
| China | Hurricane Array | A microwave pulse that shuts down vehicles, aircraft and base power across a wide area. | Hurricane 3000 microwave weapon |

## Units
| Faction | Unit | Role | Length (m) | Triangles | Movable parts |
|---|---|---|---|---|---|
| United States | M1A2 Abrams | Main battle tank | 10.4 | 9,096 | Turret, Barrel |
| United States | M142 HIMARS | Rocket artillery | 7.0 | 3,828 | Turret, Launcher |
| United States | M-SHORAD Stryker | Mobile anti-air | 7.0 | 6,652 | Turret, Barrel, Missiles |
| United States | Arleigh Burke | Destroyer | 155.0 | 12,356 | PropL, PropR, Gun1, Barrel1, CIWS1, CIWS2 |
| United States | Gerald R. Ford | Supercarrier | 330.0 | 8,012 | PropL, PropR, CIWS1, CIWS2, CIWS3 |
| United States | F-22 Raptor | Air superiority fighter | 18.3 | 1,244 | none |
| United States | AH-64E Apache | Attack helicopter | 18.2 | 5,020 | MainRotor, TailRotor, Turret |
| United States | Thor Uplink | Super weapon | 36.9 | 7,364 | Azimuth, Dish |
| United States | Thor Satellite | Super weapon payload | 10.6 | 3,428 | SolarL, SolarR |
| Russia | T-90M Proryv | Main battle tank | 10.3 | 8,444 | Turret, Barrel |
| Russia | TOS-1A | Thermobaric rockets | 6.9 | 8,096 | Turret, Launcher |
| Russia | Pantsir-S1 | Mobile anti-air | 9.6 | 5,528 | Turret, Radar, Weapons |
| Russia | Kirov | Battlecruiser | 252.0 | 15,576 | PropL, PropR, CIWS1, Radar1, CIWS4, CIWS2, Radar2, CIWS7, CIWS5, Gun1, Barrel1 |
| Russia | Yasen-M | Attack submarine | 131.0 | 2,432 | Prop |
| Russia | Su-57 | Stealth fighter | 20.1 | 1,752 | none |
| Russia | Ka-52 Alligator | Attack helicopter | 15.6 | 3,520 | RotorLower, RotorUpper |
| Russia | Poseidon Pen | Super weapon | 43.0 | 6,824 | Radar, Gantry, Torpedo |
| Israel | Merkava Mk 4 | Main battle tank | 10.2 | 9,104 | Turret, Barrel |
| Israel | Ro'em 155 mm | Wheeled howitzer | 14.2 | 5,068 | Turret, Barrel |
| Israel | Iron Dome | Missile interceptor | 8.9 | 5,988 | Turret, Launcher |
| Israel | Sa'ar 6 | Corvette | 90.0 | 9,340 | PropL, PropR, Gun1, Barrel1, CIWS1, CIWS2 |
| Israel | Dolphin 2 | Attack submarine | 69.6 | 1,996 | Prop |
| Israel | F-35I Adir | Stealth strike fighter | 15.1 | 1,804 | none |
| Israel | Heron TP | Armed recon drone | 15.9 | 2,244 | Prop |
| Israel | Iron Beam Citadel | Super weapon | 37.8 | 6,780 | Azimuth, Director |
| Japan | Type 10 | Main battle tank | 9.9 | 7,760 | Turret, Barrel |
| Japan | Type 16 MCV | Wheeled gun carrier | 9.5 | 6,868 | Turret, Barrel |
| Japan | Type 12 SSM | Anti-ship missiles | 10.1 | 5,072 | Turret, Launcher |
| Japan | Mogami | Stealth frigate | 133.0 | 7,820 | PropL, PropR, Gun1, Barrel1, CIWS1 |
| Japan | Izumo | Light carrier | 248.0 | 10,792 | PropL, PropR, Radar1, CIWS1, CIWS2, CIWS3 |
| Japan | Mitsubishi F-2 | Strike fighter | 15.9 | 2,272 | none |
| Japan | V-22 Osprey | Tiltrotor transport | 16.8 | 2,624 | NacelleL, ProprotorL, NacelleR, ProprotorR |
| Japan | Railgun Battery | Super weapon | 46.5 | 9,480 | Turret, Barrel |
| North Korea | Chonma-20 | Main battle tank | 9.9 | 9,136 | Turret, ATGM, Barrel |
| North Korea | Koksan 170 mm | Siege artillery | 12.1 | 7,156 | Turret, Barrel |
| North Korea | KN-25 600 mm | Heavy rockets | 12.6 | 6,400 | Launcher |
| North Korea | Choe Hyon | Destroyer | 145.0 | 13,096 | PropL, PropR, Gun1, Barrel1, Radar1, CIWS1, CIWS4, CIWS2 |
| North Korea | Hero Kim Kun Ok | Missile submarine | 77.6 | 2,344 | Prop |
| North Korea | MiG-29 | Fighter | 18.1 | 2,824 | none |
| North Korea | An-2 Colt | Low-altitude raider | 14.7 | 3,724 | Prop |
| North Korea | Hwasong-17 | Super weapon | 40.9 | 11,636 | Erector, Missile |
| China | Type 99A | Main battle tank | 10.3 | 8,112 | Turret, Barrel |
| China | PHL-16 | Rocket artillery | 12.0 | 5,220 | Turret, Launcher |
| China | PGL-625 | Mobile anti-air | 8.0 | 6,452 | Turret, Radar, Weapons |
| China | Type 055 | Destroyer | 180.0 | 14,356 | PropL, PropR, Gun1, Barrel1, CIWS1, Radar1, CIWS2 |
| China | Fujian | Supercarrier | 314.0 | 8,248 | PropL, PropR, Radar1, CIWS1, CIWS2, CIWS3 |
| China | J-20 | Stealth fighter | 19.1 | 1,500 | none |
| China | GJ-11 Sharp Sword | Stealth drone | 9.8 | 832 | none |
| China | Hurricane Array | Super weapon | 36.9 | 8,088 | Azimuth, Array |

## Main public references
- https://en.wikipedia.org/wiki/Choe_Hyon-class_destroyer
- https://wikiwand.com/en/articles/Hwasong-17
- https://en.wikipedia.org/wiki/Hurricane_(weapon)
- https://hisutton.com/Poseidon_Torpedo.html
- https://en.wikipedia.org/wiki/Kinetic_bombardment
- https://www.edrmagazine.eu/rafael-delivers-1st-operational-high-power-laser-system-iron-beam-to-the-idf
- https://en.wikipedia.org/wiki/PHL-16
- https://www.globalsecurity.org/military/world/dprk/m-2020-mbt.htm
- https://www.seaforces.org/marint/Israeli-Navy/Saar-6-class-Corvette.htm
- https://www.seaforces.org/marint/Japan-Maritime-Self-Defense-Force/Frigate/Mogami-class.htm
- https://www.seaforces.org/marint/China-Navy-PLAN/Destroyers/Type-055-Renhai-class-DDG.htm

Dimensions for the other units come from general knowledge of published figures and were not looked up one by one.
