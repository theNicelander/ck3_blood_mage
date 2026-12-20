# Blood Mages - Release Notes (v1.20)

Net player-facing changes since v1.15 (2025 baseline), grouped by feature area. Version history is at the bottom.

---

## Blood Mage & Fury

- Unified single lifestyle path: **Blood Mage** featuring six distinct progression tracks: **Ancient**, **Wisdom**, **Radiance**, **Fortune**, **Cunning**, and **Fury** (combat advantage, knight effectiveness, sworn knight limit, and duel harvesting).
- Awaken via bloodline, occult mentorship, witch conversion, fellow Blood Mage mentorship, or by duelling the hermit **Egill Skallagrímsson** in Iceland or Tsushima.
- All Blood Mages are recognized as **Worthy Commanders** (`ignores_gender_army_rules = yes`), allowing them to lead armies into battle regardless of faith or cultural gender rules.
- **Simplified Attribute-Based Tracks**: All six lifestyle tracks across Acolyte, Mage, and Archmage share identical attribute, per-Piety, health (`+0.2`/step), and extra progression across all 5 milestones (10, 30, 50, 70, 100 XP), with tier-scaled life expectancy (`+2` Acolyte, `+3` Mage, `+4` Archmage per step: `60`/`130`/`220` max with base floors). Attribute tracks grant `+0.1` monthly Piety (`+0.5` total) and `+1` skill per step (`+5`), `+1` per Piety Level at 30/70 (`+2`), and track extras at 50/100 (`+20%` income mult, `+2` max hostile/personal schemes, or `+2.0%` knight effectiveness per Learning).
- **Ancient Track**: Grants `+0.20` monthly Piety (`+1.00` total), `+0.20` monthly Renown (`+1.00` total), `+0.01` monthly Piety per knight (`+0.05` total), and `+2%` monthly Lifestyle XP (`+10%` total) at all 5 milestones, plus `+1` max Piety Level at 100.
- **Tier Promotion Floors**: Mage and Archmage base traits preserve promotion floors (`40`/`100` life expectancy, `+3.00`/`+6.00` Piety, `+1.00`/`+2.00` Renown, `+1.0%`/`+2.0%` knight effectiveness per Learning, `+0.05`/`+0.10` Piety per knight, `+10%`/`+20%` monthly Lifestyle XP, `+3`/`+6` to all 5 main attributes, `+1`/`+2` per Piety Level, `+10%`/`+20%` income mult, and scaled track extras) alongside base health and age prowess lock.
- **Blood Mirror Ascension Duel**: In the tier elevation ritual, face an exact mirror reflection of your mortal vessel, sharing your given name, dynasty "Blood Ghost", mirrored personality, education, physical and combat traits, 20 across mental/governing attributes, and prowess matching your own. Lifeforce is no longer required or consumed to attempt tier ascension, and unspent discipline experience is extracted into Lifeforce at 1 stack per 20 XP upon victory.
- XP sources unified: victorious battles (+1 to +3 on 60-day cooldown, 500+ combatants, 0 on defeat), single combat duels (+2 win / +1 loss), Blood Sparring Ring (+1 win / 0 loss), and tournaments (+2) feed **Fury** directly.
- Track XP sources rebalanced across character interactions: **Ancient** XP is removed from Ancient Blood Blessings (now grants **Wisdom**); **Bleed Own Veins**, **Cull Champion**, and **Contest of the Red Art** now feed **Fury** (and **Wisdom** on duels); **Drain Blood Memory** feeds **Wisdom**; **Adopt into Dynasty** feeds **Fortune**; and Grant Lifeforce, Inscribe Rune, Empowered Drain, Blood Tithe, Bestow Traits, and Influence Personality payouts are equalised.
- Regiments: **Blood Berserkers** (heavy shock infantry, Devotion 2+, 250 Piety, max 1 regiment), **Blood Riders** (light cavalry harriers, Devotion 3+, 300 Piety, max 1 regiment), and **Blood-Bound Behemoths** (siege-capable monsters, Devotion 4+, 400 Piety, max 1 regiment), Piety-maintained; recruitment requirements are explicitly displayed in unit descriptions.
- Crimson Sworn-Guard court position and Crimson Warrior champions.

## Lifeforce

- Three tiers: **Minor** (health, disease resistance), **Major** (lifespan, body rituals), **Superior** (Blood Golems, capstone runes).
- **Consistent Casting Exhaustion & Critical Failure Backlash**: Every active Lifeforce-spending spell now applies exactly 1 matching temporary negative Lifeforce exhaustion modifier on cast (with internal fuel/progression utilities like Condense/Split, Transmute, Blood Distillation, and Re-Attunement exempt). Double exhaustion stacks on failed duels are removed; standard failures incur no extra magical backlash, while Critical Failures apply distinct non-Lifeforce backlash (wounds, stress, opinion, or devotion loss).
- **Bidirectional Condensation & Splitting**: Transmute between Lifeforce tiers in Cast Blood Magic decisions: condense Minor to Major (50 Piety, 6-mo cooldown), condense Major + Minor to Superior (250 Piety, 6-mo cooldown), split Superior into 2 Major (100 Piety, 6-mo cooldown), and split Major into 2 Minor (50 Piety, 6-mo cooldown).
- **Specialized Lifeforce Reservoirs (Radiant, Furious, Fortunate, Cunning, Wise, Ancient Blood)**: Dedicated permanent, stackable Lifeforce reservoirs transmutable from Minor/Major reserves (replacing the separate Blood Power trait). Each stack grants `+1` native monthly Lifestyle XP (`monthly_*_lifestyle_xp_gain_add`) and wide, small bonuses without core attribute inflation: **Radiant Blood** (reign duration, legitimacy/prestige mults, Fame impact, personal scheme speed/success/cap, vassal opinion), **Furious Blood** (+1 Prowess, army/raid speed, damage, siege speed, counter eff, knight prowess scaling, piety/knight), **Fortunate Blood** (domain tax, building cost & speed, prosperity growth, MaA upkeep), **Cunning Blood** (hostile scheme speed/secrecy/success/caps, enemy scheme cap & discovery, dread), **Wise Blood** (piety mult, Devotion impact, XP mult, stress, language speed, knight learning scaling), and **Ancient Blood** (fertility, fertile years, positive inheritance/strengthen, inbreeding, renown mult, dynasty/attraction opinion). Convert Minor (25 Piety) or Major (50 Piety -> 3 stacks) to specialized reservoirs, reclaim to Minor (25 Piety), bestow Ancient Blood upon spouses and kin, or burn Ancient Blood during childbirth to quicken newborn awakening.
- **Manifest Lifeforce**: four Piety tiers (250–1,500), no cooldown.
- **Battlefield Blood Harvest**: Winning battles (500+ total combatants) can independently harvest Minor (10% per 1k), Major (1% per 1k at 5k+), and Superior (1% at 10k to 100% at 110k) Lifeforce, each with a separate 90-day cooldown on harvest.
- Blood Mage parents yield Minor Lifeforce on childbirth, or Major Lifeforce if the newborn inherits Blood Magic.
- **Bleed Own Veins**: self-interaction (1-year cooldown) for Minor or Major Lifeforce at the cost of wounds and stress.
- **Blood Drain (Major, Major Overdrained, Minor, Empowered Minor, Stored, Blood Tithe, Drain Positive Traits, Drain Blood Memory, Cast Blood Curse)**: Prisoners auto-succeed, while non-prisoners (courtiers, vassals, liege, rival mages) resist via a contested **Intrigue + Learning** duel. **Major Life drain (Overdrained)** lets you execute a prisoner for Major Lifeforce at 0 Piety in an emergency, inflicting +20 Stress, Wounded (if uninjured), and a stackable 2-year **Overdrained** penalty (−0.3 Health, −1.0 Monthly Piety, −10% Monthly Piety). **Minor Life drain** (20 Piety) and **Minor Life drain (Empowered)** (100 Piety) resolve across 3 duel outcomes: **Secret Success** (wounded, no opinion penalty; 20% base / 40% empowered), **Success** (wounded, −30 opinion; 40% base / 40% empowered), and **Fail** (−30 opinion, +20 Stress; 40% base / 20% empowered). **Drain Positive Traits**, **Drain Blood Memory**, and **Cast Blood Curse** (50 Piety + Minor Lifeforce, requires 10+ Cunning XP, 1-year cooldown) are all integrated into the Blood Drain modal.
- **Built-in Overhaul & Modded Trait / Blood Memory Draining**: **Drain Positive Traits** supports vanilla **Strong** and **Shrewd** alongside native overhaul harvests for **AGOT** (Dragon Dreams, Greensight, inheritable Dragonblood), **LotR: Realms in Exile** (Blood of Númenor 1-10, Skinchanger, Sorcerer 1-3), and **Elder Kings 2** (Arcana 1-3, Magickal, Lifespan 1-4 accepting both natural and magical lifespan prisoners without stacking, Necromancy, Tsaesci 1-4, and mutually exclusive Hist Blessings: Ghost Scale, Amber Blessed, Sun Blessed). **Drain Blood Memory** adds vanilla **Hastiluder** and **Varangian**, plus curated native support for **AGOT** (Mariner, Night's Watch Builder/Ranger/Steward, Knight), **LotR** (Mariner, Archivist, Miner, Artifact Crafting, Trans-Haradric Merchant, Cavern Commander, Cavalry Leader, Mundburgian), **EK2** (Battlemage, Magickal Education, Pirate, Mananaut, plus Alchemist XP and Hastiluder Magic track XP), and **Commander+ 1.21**.
- **Siphon Stored Lifeforce** takes Minor/Major/Superior reserves from other characters via an Intrigue + Learning contest (or auto-succeeds on prisoners).
- **Contest of the Red Art**: Learning + Prowess duel between fellow Blood Mages.
- **House Head Blood Tithe** levies Lifeforce from adult kin with guaranteed success (no duel), wounding the target and incurring −30 opinion (2-year cooldown).
- **Seek Captive Brokers**: Spend Gold to inspect and buy 1–3 random captives into your dungeon (1-year cooldown after buying, 90-day walk-away cooldown). Captive count scales with Stewardship (up to guaranteed 3 at 50 Stewardship), and price scales from 30 Gold with Prowess and stacking surcharges for every drainable genetic, commander, lifestyle, martial fame, or Blood Mage trait. For each candidate, either pay the full price or commit to a Stewardship haggle gamble (immediately pay 70%, immediately pay 125%, or lose the candidate).

## Spellcasting & Decisions

- Cast Blood Magic (Minor, Major, Superior) are inline option-list decisions; every spell stays visible, grayed out when unavailable.
- **Minor**: Minor Blood Runes, Cleansing Impurities (applies Minor exhaustion), Condensation (Minor into Major), **Channel Blood Focus** (1 Minor Lifeforce + 50 Piety, 3-year cooldown; choose a 5-year situational buff in Radiance, Fury, Fortune, Cunning, Wisdom, or Ancient), **Lifeforce Attunement** (first attunement is free; changing attunement costs 50 Piety + 1 Minor Lifeforce, 1-year cooldown; choose your yearly lifestyle XP bonus applied January 1st), and **Blood Distillation** (convert 10 discipline XP + 1 Minor Lifeforce into +5 Ancient XP).
- **Mass Lifedrain Prisoners**: Drain all non-family prisoners, spare valuable captives (family, genetic traits, 20+ Prowess warriors, Blood Mages, and landed nobles), or non-lethally siphon Minor Lifeforce from eligible prisoners.
- **Permanent Tiered Blood Blessings (`Blessing of X`)**: Replaced temporary Bless Blood and Channel Minor Lifeforce with 6 stackable, permanent 3-tier blessings (**Radiance**, **Fortune**, **Fury**, **Cunning**, **Wisdom**, **Ancient**) castable on self (via **Cast Blood Blessing** decision or interaction) and on kin, spouses, knights, councillors, or liege (Minor: 50 Piety + Devotion 1 + Minor Lifeforce; Major: 150 Piety + Devotion 3 + Major Lifeforce; Superior: 250 Piety + Devotion 5 + Superior Lifeforce; 1-year per-target cooldown), with option labels showing the incoming `(Minor)`, `(Major)`, or `(Superior)` rank. Grants `+1/+3/+5` stat, `+5/+10/+15` matching monthly lifestyle XP, and `+5%/+10%/+20%` lifestyle XP gain (**Ancient** grants all-lifestyle XP plus `+5%/+15%/+25%` Fertility and `+2/+4/+8` Fertile Years). **Grant Lifeforce** and **Inscribe Blood Rune** are unified into **Cast Blood Blessing** for non-self targets.
- **Major**: Condense into Superior Lifeforce, Split into 2 Minor, Education Enhancement, Major Runes, Congenital Manifestation, Forge Blood Artifact, **Burn Lifeforce** (consume 1 Minor / Major / Superior Lifeforce for +50 / +150 / +300 spendable Piety at the cost of +15 / +35 / +60 Stress and standard casting exhaustion), and **Transmute Lifeforce** (convert 1:1 between Major Lifeforce and the 6 specialized reservoirs at 50 Piety with no cooldown).
- **Superior**: Blood Golem creation, 5★ Master Educations, Secondary Educations, Split Superior into 2 Major, Capstone Runes.
- **Current Situation Tips**: Added Current Situation notifications for **You Can Attune to Lifeforce**, **You Can Trait Drain a Prisoner**, **You Can Ascend Blood Magic Tier**, and **You Can Carve a Galdrastafir Stave**.
- **Empower Dynasty Bloodline**: six three-tier House Covenants (Radiance, Fury, Fortune, Cunning, Wisdom, the Ancient) with option labels showing the incoming `(Minor)`, `(Major)`, or `(Superior)` rank, granting monthly Piety (+0.1/+0.3/+0.5), Life Expectancy (+2/+4/+6; +2/+4/+8 for Ancient), monthly Lifestyle XP (+2/+4/+6 in matching tree, +1/+2/+4 all-lifestyle for Ancient), skill, and +1 attribute per Devotion at Tier 2 and Tier 3 alongside balanced house-wide bonuses (Men-at-Arms, army damage, speed, domain limit, opinion, legitimacy mult, monthly Piety per knight, and knight effectiveness per Prowess/Learning); active covenants grant 0.5/1.0/1.5 avg XP per year (Tier I: 50% +1; Tier II: 100% +1; Tier III: 100% +1 & 50% +1) in the matching Blood Mage track for living kin. Includes the one-off **Covenant of Initiation** (350 Piety + Major Lifeforce, Devotion 5+, Blood Mage/Archmage), granting +1 monthly Piety and allowing adult house members of Devotion 3+ to become Blood Mage Acolytes for 250 Piety.
- Education advancement needs Devotion Level 1+/2+/3+/4+ for 1★→2★ … 4★→5★; only Superior magic (5★, Embrace New Education) costs Devotion or needs 1000 Piety plus Superior Lifeforce.
- **Heal Ailment**: cures up to 32 ailments, purges all 11 stress vices (−50 Stress), and treats old-age traits (Minor: 1 Minor Lifeforce + 50 Piety; Major tier for deeper rejuvenation).
- **Blood Shaping**: Unified right-click interaction (0 cost to open; 3-year shared cooldown) opening a 3-option hub (**Influence Personality**, **Grant Traits**, **Back**) with unavailable options greyed out. **Influence Personality** (250 Piety + Major Lifeforce on cast, Devotion 3+) resolves a Learning contest to swap a personality trait or convert culture (1-year failure lockout and −25 opinion on failure). **Grant Traits** (250 Piety + Major Lifeforce on cast, spouse or dynasty kin) passes positive congenital (Intellect, Physique, Beauty) or physical traits (Fecund, Pure-Blooded, Giant, Strong, Shrewd) one tier per ritual (guaranteed below your rank, or Learning self-duel at matching rank).
- **Congenital Manifestation**: Transmute Intellect, Physique, and Beauty up to Rank 3 in Major Blood Magic (250/500/750 Piety, Piety Levels 2/3/4; Rank 3 costs 1 Devotion Level) and up to Ranks 4–5 in Superior Blood Magic (1000/1500 Piety, Piety Level 5; costs 1 Devotion Level); 2-year cooldown. Standard failure refunds lower-tier Lifeforce; critical failure inflicts additional exhaustion.

## Blood Hunt

- *Seek Power* became **Go on a Blood Hunt**, open to Blood Mages; grayed out while travelling, in an activity, imprisoned or incapable.
- Cooldown: 1 year (halved to 6 months with Superior Vegvísir).
- Encounters scale with Prowess (Beast's Lair, Blood in the Embers, Edge of the Woods, Blood Rite, Stag's Last Stand, Blades on the Lonely Road, Cairn of Forgotten Carnage) plus non-martial encounters for Learning, Intrigue, Diplomacy, and Stewardship builds (Sunken Blood Shrine, Plague-Touched Hermit, Rival Coven's Cache).
- **Blood Seeker Court Position**: Available to any Blood Mage (landed, Adventurer, or Merchant) with passive monthly Piety and Travel Safety plus 3 automated yearly tasks: **Harvest Ambient Lifeforce** (Minor/Major Lifeforce + Ancient XP), **Hunt Captives** (delivers captives into your dungeon + Cunning XP), and **Seek Lost Blood Lore** (Piety, Wisdom XP, and occasional Lifeforce).
- Emergent interpersonal, overdrain backlash, rival mage, golem maintenance, acolyte mentorship, midnight healing visitor, clergy confrontation, and **Whispers of Ancient Blood** travel expedition events pulse during play, alongside one-time Age 85 (+5 XP) and Age 100 (+10 XP) non-Ancient track mastery milestones.
- Roughly 60% success at skill 20, 70% at 25, 80% at 30, 95% at 40+; peaceful options exist for most encounters.
- Road encounter can include a sworn escort champion to duel (Prowess 25+).

## Blood Rites

- **Bless Blood**: consecrate knights and kin (+2 Martial, +4 Prowess, +25% Knight Effectiveness for 10 years).
- **Blood Sparring Ring** (yearly, 1 Minor Lifeforce): practice duels against sworn Blood Mage knights; winner gains 1 Major Lifeforce and +1 Fury XP, both gain Blademaster XP.
- **Blood Pit Duel**: challenge formidable (20+ Prowess) prisoners inside Blood Drain for an uncapped Prowess% chance at Superior Lifeforce (or Major); defeat wounds you, adds 20 Stress, grants Minor Lifeforce, and lets the prisoner escape.
- Overlapping blessing interactions merged into one Cast Blood Blessing modal.

## Galdrastafir & Blood Runes

- Five Icelandic staves carved into the flesh, each with an ambient Lifeforce pulse: **Vegvísir** (travel), **Ægishjálmur** (terror, knights), **Feingur** (fertility), **Nábrókarstafur** (gold), **Hulinhjálmur** (schemes, concealment).
- Superior rune depth unlocks the standalone **Carve Galdrastafir Stave** decision.
- Inscribe blood runes on sworn knights, champions and family; 3-year cooldown on rune inscriptions and upgrades.
- Custom icons for all staves, traits, tracks, interactions and faiths.

## Blood Golems & Dynasty

- Forge albino golems with Superior Lifeforce and a shaping duel (re-openable anytime via the **Enhance Blood Golem** character interaction); they join the dynasty as cadet house `bm_house_golem` with the decaying leveled **Blood Golem** trait (starts at 100 XP, `+10` base / `+20` max Prowess across 5 steps, decays `-2` XP/year; bald, no commander traits, cannot become Blood Mages; refuelable by granting Lifeforce or through golem maintenance events).
- **Blood Magic Artifacts**: **Forge Blood Artifact** (inside **Cast Major Blood Magic**: 250 Piety, 100 Gold, 1 Major Lifeforce; 5-year cooldown) runs a Learning duel to forge a Common, Masterwork, or Famed Blood Artifact in any of 5 inventory slots (Weapon, Regalia, Armor, Crown, Trinket) attuned to any of the 6 Blood Disciplines (Famed starts at 0% below 10 Learning, rises +1% per 2 Learning up to 50% at 110+ Learning; failure refunds 1 Minor Lifeforce + 15 Stress, critical failure wounds + 35 Stress). **Upgrade Blood Artifact** (inside **Cast Major Blood Magic**: 250 Piety, 1 Major Lifeforce, no cooldown) guarantees upgrading Common -> Masterwork and Masterwork -> Famed. **Temper Blood Artifact** (inside **Cast Superior Blood Magic**: 250 Piety, 1 Superior Lifeforce; 5-year cooldown) launches a travel plan to Reykjavik or Tsushima (or triggers immediately if already there) to challenge Egill in a Prowess or Learning duel, upgrading a Famed relic to Illustrious with an added Tempered discipline modifier. Slot bases and 4-tier discipline bonuses are balanced ~1.3x-1.5x vanilla with per-Devotion scaling (`+1` attribute or `+3%` stress loss per Piety Level) starting at Famed, plus slot/discipline utility (Advantage, MaA maintenance, Knight limit, Vassal limit, Short Reign, Cultural Fascination, scheme phase speed, and travel safety).
- Seven house modifiers stack realm-wide bonuses to fertility, health, prowess and administration.
- **Bless Bloodline** (children, kin, knights) with role-specific blessings.
- **Consecrate Union**: spouse/lover/consort gain +50% fertility and better genetic inheritance (Minor 3 years, Major 10 years).
- **Empower Blood Mage**: peer interaction advancing Enlightenment and Bloodline tracks.

## Blóðtrú Religion

- Three regional blood faiths: **Blóðtrú** (European), **Ketsudō** (Japanese), and **Xuédào** (Chinese), organized by default to remove Feudal/Clan vassal penalties and enable Holy Wars. Each faith cleanly nests its organized mainline rite alongside its ancestral unreformed variant rite (**Old Blóðtrú**, **Old Ketsudō**, **Old Xuédào**) in a hierarchical rite tree modeled on Catholicism, available via conversion decision for tribal raiders and manual reformation roleplay.
- Ancestor Worship tenet earns piety, renown and defence; Mendicant Preaching replaces Ritual Celebrations.
- All 58 Blóðtrú, 27 Ketsudō and 32 Xuédào holy sites are now Eminent Holy Sites (up to 80 active), granting smaller stacked global faith bonuses alongside local county holder modifiers.
- Reformation repair decision resolves holy-site locks when creating custom faiths.
- Blood Mage is no longer a religion virtue.
- **Level of Devotion Cap**: Default Piety Level cap raised to 8 globally (`DEFAULT_PIETY_LEVEL_CAP = 8`), unlocking Level 6 (Divine), Level 7 (Demigod), and Level 8 (Godlike) for all rulers and governments.

## Buildings

- **Blood Temple District**: four-tier duchy-capital district (Blood Altar → Blood Shrine → Blood Temple → Blood Acropolis) unlocking 1–4 sub-building slots and 6 specialized four-tier Blood Mage sub-buildings (**Blood Sanctuary**, **Bloodline Vault**, **Blood Academy**, **Hall of Blood Ancestors**, **Blood Basin**, **Ritual Vaults**) covering lifespan, congenital traits, Learning & cultural fascination, dynasty prestige, duchy prosperity & control, and piety/dread.
- **Blood Shrine**: five-tier line for camps and estates (up to +2.5 monthly piety, +0.10 and +5% monthly piety per knight at Tier V, plus health, lifespan and inheritance).

## Interface & Interactions

- **Blood Magic Situation panel**: discipline, track XP, Lifeforce, stave, and rosters of dynasty Blood Mages and Golems.
- All mod interactions grouped in a "Blood Magic" context-menu section; outcomes shown in interface toasts.
- Consolidated positive character interactions into unified modal window **Blood Blessing** (Empower Blood Mage, Grant Lifeforce, Bless Blood, Annoint Heir, Consecrate Union, Inscribe Blood Rune).
- Consolidated hostile lifeforce extraction into unified modal window **Blood Drain** (Major Life drain, Minor Life drain, Drain Stored Lifeforce, Demand Blood Tithe).
- **Blood Healing**: interaction is always clickable when an affliction is present to inspect requirements directly in the event and automatically highlights when you hold the Lifeforce and Piety to heal the target; Deadly afflictions (leprosy, cancer, plague) now require Superior Lifeforce and 100 Piety (+3 Benediction XP).
- Current Situation healing alert (`bm_action_can_heal`) monitors councillors, immediate and close family, court positions, and companions; styled green (`Can Heal`) when the corresponding Lifeforce is held, and gray (`Needs Lifeforce`) under unimportant actions when Lifeforce is lacking. Alerts also notify when prisoners can be lifedrained or 20+ Prowess prisoners can be challenged to a Blood Pit Duel.
- **Purge Stress Vices** burns away all 11 coping traits.
- **Adopt into Dynasty**: Blood Mages (Devotion 3+, 250 Piety, Major Lifeforce) can bind a lowborn courtier and their living lowborn descendants into their house.
- Hulinhjálmur conceals the caster from discovery penalties on failed siphons and curses.

## Narrative Events

Annual pulse (3-year cooldown) for player Blood Mages:
- **A Drop on the Lips**: bless a lover or spouse, or awaken them.
- **The Fever of Awakening**: guide or hasten a child's (6–15) awakening.
- **The Red Banquet After Battle**: feast, claim the harvest, or consecrate the field.
- **Echoes in the Clay**: shield an heir, grant Blademaster, or siphon the golem.
- **The Whispering Sanctum**: drain, bribe or disperse an intruding courtier.

## Icelandic Culture & Traditions

- Playable **Icelander** culture (`bm_icelandic`, localized as **Icelander** / **Icelanders** to distinguish from vanilla's **Icelandic**) featuring equal martial custom, North Germanic heritage, communal ethos, and 5 starting traditions.
- Custom tradition **Alþingi Commonwealth** (`bm_tradition_althingi`) replaces Ting-Meet:
  - Unlocks Scandinavian Elective and Hólmganga (Trial by Combat).
  - Grants +0.05 monthly prosperity growth to the capital, +25% cultural head fascination, +0.05 county prosperity growth, +20% county prosperity growth factor, and +0.10 monthly county control growth.
- Custom tradition **Verbúðir** (`bm_tradition_verbudir`) replaces Maritime Mercantilism:
  - Accessible to Tribal and Feudal cultures from 867; allows Port District construction 1 era earlier and enables Port Districts in Tribal holdings.
  - Integrates with Port Districts (`pb_port_01`–`04`): grants stationed Men-at-Arms bonus, extra Port building slot & MaA control, coastal district tax bonuses, and river sailing.
  - Grants -50% embarkation gold cost and reduced sea and coastal travel danger.
- Curated Icelandic saga name list with epenthetic `-ur` patronymics and 31 historical Sturlungaöld, heroic, and Tolkien-adapted houses.
- Modular game-start conversion of `d_iceland` gated by the `bm_icelandic_culture` game rule.

## Visuals & Game Rules

- Eyes progress from red to crimson, pale and white; hair bleaches to white.
- Rules: Appearance (Off / Gradual / On), Blood Mage Prevalence (applies at game start, character creation, and birth), Blood Mage Spawning: Landed Only (Off / On), Starting Landed Archmages (0 / 1 / 5 / 10 / 25 / 50 / 100), Player Starts as Blood Acolyte (Off / On), Blóðtrú Availability, Historical Starting Counties, Initiation Faith Requirements, Lore Integration (vanilla vs AGOT), and AI action toggles for Trait Drain, Memory Drain, and Grant Blood Mage (Yes / Landed Rulers Only / No).
- Fully modular (`bm_` prefix), no vanilla overwrites; compatible with total conversions.

## Bugfixes

- Fixed Blood Mage prevalence not spawning AI Blood Acolytes at game start, on character creation, or at birth (including inheritance) under default and low prevalence rules.

- Fixed Blood Mirror ascension duel tooltips, deferred tier elevation/defeat effects to the conclusion button, and scaled the reflection's stats to match the player (+5/+10 Prowess).
- Fixed Empower Dynasty House Covenants failing to grant house modifiers due to outdated modifier IDs.
- Fixed supernatural appearance game rule (white hair and white eyes) not applying to Blood Acolytes or Blood Archmages.
- Ascension duel defeat effects (exhaustion, wounds, XP penalty) display natively in toast notification.
- Reverse Lifedrain: self-targeting works for characters drained by Bleed Own Veins.
- Fixed decision dialogs not opening and "Inscribe Blood Rune" missing from menus (duplicate BOM).
- Fixed raw "(NUM)" in healing alerts and `ERROR:[Minor]` in covenant buttons.
- Fixed tooltip scoping errors in Consecrate Union and Siphon Stored Lifeforce.
- Fixed golem rite option visibility and heirless-character crashes in rune interactions.
- Empower Dynasty tooltip no longer claims a house loses an old modifier.
- Added missing toast and loc keys; removed dangling modifier references.
- Resolved startup trait errors in ascension duel mirroring, restored Blood Crucible blessing to Blood Blessing interaction, and fixed decision debug logging.

---

## Version history

- v1.21.28: Rebalance Lifeforce (`+0.05/+0.2/+0.4` Health, Minor loses lifespan/negate-health-penalty, trim Major/Superior durability), halve Transmuted Reservoirs, raise Condense Major->Superior to Major+Minor+250 Piety, and grant Minor (Major if inheriting) on childbirth.
- v1.21.27-chinese: Add full Simplified Chinese (`simp_chinese`) localization across all 51 files (3,054 keys).
- v1.21.24: Add Starting Landed Archmages game rule (0/1/5/10/25/50/100 random Count/Duke AI rulers at game start).
- v1.21.19: Spawn Blood Acolytes at game start/creation/birth per prevalence, add Landed Only and Player Start Acolyte rules, sync README.
- v1.21.17: Standardize English UI labels (decisions, interactions, event choices, game/AI rules, toasts) to concise mechanical verbs (`Grant`, `Drain`, `Heal`, `Convert to`, `Back`).
- v1.21.16: Polish Blood Golems (+10 base / +20 top Prowess across 5 steps at `10/30/50/70/90` XP, baldness via `bald_head`, strip commander traits, block becoming Blood Mages, concise `"Grant X"` shaping options, reusable **Enhance Blood Golem** interaction with **Replenish Golem** XP infusion, and missing `trait_track_bm_blood_golem` loc), move **Forge Blood Artifact** (5-yr CD, Learning challenge, Minor Lifeforce refund on fail) into Major Blood Magic and **Temper Blood Artifact** (Iceland/Tsushima travel plan, any Iceland county counts) into Superior Blood Magic, add **Drain Memory** prisoner notification and `winter_soldier` commander trait support, add missing Blood Mage decisions to the Situation panel, rebalance lethal duel Fury XP to `+3/+1` (non-lethal `+1/0`), and fix `error.log` warnings.
- v1.21.15: Add AI game rules for Trait Drain, Memory Drain, and Grant Blood Mage (Yes / Landed Rulers Only / No); AI blesses itself first, favours skilled councillors, never grants Lifeforce, prefers Trait > Memory > Life drain on prisoners, and uses self buffs less often.
- v1.21.13: Add decaying leveled Blood Golem trait with Lifeforce refueling, Blood Mage Lifeforce Shield & tier-scaled drain harvest, Forge Blood Artifact decision (5 slots x 6 disciplines) + Egill tempering duel at Reykjavik/Tsushima, and remove `witch` from Blóðtrú sins.
- v1.21.11: Rebalance battle Lifeforce (linear total-combatant chances, separate 90d CDs), battle Fury XP (60d CD, victory-only), and duel/sparring XP.
- v1.21.9: Fix Empower Dynasty house covenants, add Channel Focus, Age 85/100 milestones, 4 events, 3 hunts, alerts, and 6 heals.
- v1.21.7: Unify single combat duel victory Lifeforce rewards (+1 Major + opponent's Prowess% chance for +1 Superior) across Prisoner Blood Pit Duel, Blood Hunt duels, and lethal single combat kills (Blood Sparring Ring remains Major-only); trim 1.21 trade bloat from Blessing of Fortune, Covenant of Fortune (keeping +1 Max Trade Routes at Tier III), Fortunate Lifeforce, and Nábrókarstafur.
- v1.21.6: Replace Cull Champion with Prisoner Blood Pit Duel in Blood Drain (uncapped Prowess% Superior Lifeforce on win) and add Seek Captive Brokers decision (Stewardship-scaled 1–3 captives with Prowess and drainable-trait pricing).
- v1.21.5: Consolidate Blood Drain & Cast Blood Blessing, remove Anoint Heir, equalise interaction XP (seal Ancient leak, lift Fury & Wisdom).
- v1.21.4: Overhaul Blood Temple into 4-tier duchy district (6 sub-buildings), add Adopt into Dynasty, rebalance Fortune.
- v1.21.2: Rebalance Fury knight effectiveness per Learning to 50/100 XP (+1% each) and distribute monthly Piety across all Blood Mage tracks (+0.1/step skill, +0.2/step Ancient).
- v1.21.1: Update modifiers, duchy districts, port parameters, Monaco holy site barony (`c_savona` / `b_ventimiglia`), Icelandic innovations, and add Merchant/trade support for CK3 1.21.
- v1.20.90: Move Blood Blessings into dedicated `Cast Blood Blessing` interaction modal (6 exclusive options) and fold self-casting into Minor Blood Magic Grimoire; convert `Empower Dynasty Bloodline` decision to open a hidden interaction popup (`bm_empower_bloodline_interaction`); Minor Life drain now uses a 3-month per-victim cooldown and inflicts escalating wounds instead of `recently_lifedrained_modifier`.
- v1.20.89: Open Transmute Lifeforce channeling to Blood Acolytes and add +5% Raid Speed to Furious Blood.
- v1.20.87: Simplify Transmute Lifeforce to 1:1 Major Lifeforce conversion and reclaim across all 6 specialized reservoirs, and remove Track XP from reclaiming.
- v1.20.86: Unify and rename all 6 Blood Mage tracks (`radiance`, `cunning`, `wisdom`, `fury`, `ancient`, `fortune`), 6 specialized Lifeforce reservoirs (`Radiant Blood`, `Cunning Blood`, `Wise Blood`, `Furious Blood`, `Ancient Blood`, `Fortunate Blood`), and 6 Dynasty House Covenants (`Covenant of Radiance`, `Covenant of Cunning`, `Covenant of Wisdom`, `Covenant of Fury`, `Covenant of the Ancient`, `Covenant of Fortune`), including all internal script IDs, story variables, icons, and localization keys.
- v1.20.85: Remove `lifestyle_blood_power` trait, Channel Blood Power Major Grimoire option, and `quarterly_playable_pulse`; expand Transmute Lifeforce to 6 specialized reservoirs (`presence`, `fury`, `prosperity`, `shadows`, `focus`, `mojo`) with scaled Blood Power bonuses and `+5` native monthly Lifestyle XP per stack; move Channel Skill/Exp modifiers onto native `monthly_*_lifestyle_xp_gain_add`; add `+2%` per step (`+10%` total) monthly Lifestyle XP to Ancient track and promotion floors (`+10%`/`+20%`) to Mage/Archmage; add Current Situation actions for Attune Lifeforce and Trait Drain Prisoner.
- v1.20.83: Fix Blood Mirror ascension duel tooltips, move elevation/defeat effects to the conclusion button, and match player stats (+5/+10 Prowess).
- v1.20.81: Reorganize Blóðtrú faiths into a hierarchical Catholicism-style tree: 3 regional faiths (Blóðtrú, Ketsudō, Xuédào) each nesting their organized mainline rite and unreformed ancestral rite; Blood Sparring Ring Blood Mage knight requirement; simplified Empower Dynasty Bloodline plain-text tooltips; replace Warband covenant army movement speed with knight limit (+1/2/3); fix Blades on Lonely Road requirement tooltips; recalibrate Blood Mage XP progression toward ~100-year Archmage target; Blood Power track milestone symmetry.

- v1.20.80: Mainline blood faiths (Blóðtrú, Ketsudō, Xuédào) organized/reformed by default; introduce explicit unreformed variants (Old Blóðtrú, Old Ketsudō, Old Xuédào) with 1:1 mainline rites and conversion decision sub-options; dedicated Transmute Lifeforce decision and event tree consolidating all 9 specialized reservoir transmutations (Mojo, Fury, Focus: 25 Piety Minor, 50 Piety Major, 25 Piety reclaim) without cooldowns while keeping tier condensation and splitting in their respective main grimoires.
- v1.20.79: Comprehensive Blood Mage lifestyle trait rebalance across all 3 tiers (Acolyte, Mage, Archmage) to standardized targets at 100 XP: Army Damage (15/30/50%), Army Maintenance (-15/-30/-50%), General Opinion (+10/+20/+30), Capital Development Growth (+0.25/+0.50/+1.00), Devotion Impact (+25/+50/+100%), Flat Piety (+2/+5/+10/mo), Piety % (+30/+60/+100%), Dynasty Renown (+1/+2/+3/mo), Life Expectancy (+50/+100/+200 years), Hostile/Personal Scheme Potential (15/30/50%), and removed Knight Effectiveness per Learning; apply supernatural hair and eye appearance game rules across all tiers.
- v1.20.78: Fix error.log script issues: repair ascension duel mirror traits, restore Blood Crucible modifier to Blood Blessing, and fix decision debug logging.
- v1.20.77: Add knight effectiveness per Prowess/Learning and monthly Piety per knight across Bloodlust & Enlightenment tracks, Warband & Mastery house covenants, Duchy Blood Temples, and Domicile Blood Shrines.
- v1.20.76: Replace non-functional monthly income per devotion level on Blood Mage bloodline track and base traits with flat monthly income (+0.5 to +4.5/mo) and direct domain limit expansion (+1 to +4 holdings); restore full cumulative track milestone benefits up to 50 XP (and 100 XP for Ancient) into base traits of Blood Mage and Blood Archmage to eliminate power loss on tier elevation.
- v1.20.74: Complete Specialized Lifeforce Reservoirs triad with Blood Fury (+2 prowess, +10% knight effectiveness, +2% army movement speed, +2 travel safety) and Blood Focus (+1 learning, -10% stress gain, +5% monthly lifestyle XP gain); add Minor/Major transmutation and reclaim decision loops; decouple prowess from Superior Lifeforce so core reserves strictly govern immortality and vitality; update story panel counters; remove Lifeforce requirements and consumption from Ascend Blood Magic Tier decision; de-duplicate Bloodlust (+1 Knight Limit at 10/30/50/70/100, +3 base on Mage, +6 base on Archmage) and Warband (+10% to +50% Men-at-Arms counter efficiency, +1 to +4 regiment size, +1 to +2 regiments).
- v1.20.73: Bidirectional Lifeforce Transmutation: condense Minor into Major and Major into Superior; split Superior into Major and Major into Minor.
- v1.20.72: Trim Blood Mage trait track tooltips to 2–3 unique benefits; introduce stackable Mojo Lifeforce subsystem for active fertility and congenital inheritance; convert Minor/Major to Mojo and grant to kin or consume at childbirth; centralize Plague Resistance on Lifeforce reserves (+2 / +6 / +12); grant Domain Limit to Bloodline and Personal Tenet Slots to Ancient.
- v1.20.71: Mirror player stats and traits in ascension duel; native toast polish; universal track XP progression.
- v1.20.88: Rebalance all 6 specialized Lifeforce reservoirs to wide, small non-attribute bonuses and +3 monthly track XP.
- v1.20.70: Rebalance Bloodlust track (replace flat Martial/Prowess with Advantage, Knight Effectiveness, and Knight Limit); move Dread Baseline to Hematurgy track; add devotion prowess to Mage (+1) and Archmage (+2) base stats; remove redundant age lock from higher tier tracks; allow Blood Acolytes and Archmages to take up the Blóðtrú faith.
- v1.20.69: Sequential 3-Tier Hierarchy: Blood Acolyte (Tier I), Blood Mage (Tier II), Blood Archmage (Tier III) with standardized 6-track progression; blank-slate elevation with overflow Lifeforce extraction; anti-nerf base stat floors; Sanguine Distillation rite; Crimson Mirror non-lethal battlefield ascension duel vs self-clone.
- v1.20.68: Consolidate Blood Knight into Blood Mage trait as the new 6th track 'Bloodlust' (prowess, martial, advantage, knight limit, and dread baseline); grant all Blood Mages Worthy Commander army gender exemption; unify battlefield and single combat XP gain; clean up UI and retire separate Blood Knight trait; old saves are not supported (breaking change)
- v1.20.66: Blood Mages can initiate Blood Knights alongside Knights; add human-only Superior Magic class transmutation in Cast Superior Blood Magic (preserving Ancient, Enlightenment, and Benediction track XP); fix AI modal interaction execution and add comprehensive debug logging across all decisions and interactions
- v1.20.65: Add custom Alþingi Commonwealth and Verbúðir traditions to Icelandic culture; standardize Icelandic names and ethos; exempt Blood Knights from gender warfare restrictions to serve as knights and commanders
- v1.20.64: Add playable Icelandic culture with equal martial custom, saga name lists, and modular game start setup gated by campaign game rule (on by default)
- v1.20.63: Align House Covenants (7 to 6) and Blood Power (6 tracks); universal monthly Piety and 1:1 Devotion attribute scaling; yearly covenant pulse feeds matching Blood Power tracks
- v1.20.62: Standardize event exits to "Back"; reduce manifest/rune/hunt cooldowns; lower Blood Berserker provision cost
- v1.20.61: Restructure Manifest Congenital Traits (Ranks 1–3 in Major, Ranks 4–5 in Superior with 3/4/5/6/7/8 XP scaled by trait rank); unify positive interactions into Blood Blessing and hostile harvesting into Blood Drain; rename Heal Affliction to Heal Healing
- v1.20.60: Rebalance Ancient and Enlightenment XP; Condense Lifeforce grants Enlightenment XP; AI always selects initial Lifeforce attunement; alerts for prisoner lifedrain and culling champions; require 20+ Prowess for Cull Champion
- v1.20.59: Blood Temples become duchy-capital buildings in all duchies
- v1.20.58: Add Blood Berserkers and Blood-Bound Behemoths regiments
- v1.20.57: Merge blessing interactions into one Bless Blood; declutter menus
- v1.20.56: Blood Hunt cooldown inverted: 1 year landed, 3 wandering
- v1.20.55: Old-age traits get progressive rejuvenation interaction
- v1.20.54: Rebalance track XP sources for Blood Knights and Mages
- v1.20.53: Cast Blood Magic becomes inline option-list widgets
- v1.20.52: Remove passive yearly Enlightenment XP on Blood Knights
- v1.20.51: Blood Knights initiate kin; Blood Hunt gets tiered encounters
- v1.20.50: Add Consecrate Union, Empower Blood Mage, Siphon, Red Art duel, Sworn-Guard, events
- v1.20.49: Seek Power becomes Go on a Blood Hunt for both paths
- v1.20.48: Blood Power tracks move to 10/20/50/100 XP cadence
- v1.20.47: Blood Empowerment renamed Blood Power
- v1.20.46: Rune inscription options show only at correct tier
- v1.20.45: Blood Power tracks and milestones overhauled
- v1.20.44: Custom icons for all five Galdrastafir staves
- v1.20.43: Staves moved to standalone Carve Galdrastafir decision
- v1.20.42: Attune widget, rebalanced Manifest and Condense duels
- v1.20.41: Manifest Lifeforce Piety popup; childbirth Major Lifeforce
- v1.20.81: Blood Sparring Ring mage knight gate, simplified plain-text covenant tooltips, Covenant of Warband knight limit (+1/+2/+3); recalibrate lifestyle track XP across all subsystems to pace Blood Archmage ascension around ~100 years (scaled Minor/Major/Superior spellcraft, healing, and drains; tuned Blood Distillation to +7 Ancient XP for -10/-12 Discipline XP; rebalanced Lifeforce condensation and splitting: Minor Condense 1 XP, Major Split 1 XP, Major Condense 2 XP, Superior Split 2 XP; repaired legacy Tier II checks locking Acolytes and Archmages out of encounters, interpersonal events, and alerts).
- v1.20.40: Add Blood Runes and five Galdrastafir staves
- v1.20.39: Blood Knight becomes full peer lifestyle to Blood Mage
- v1.20.38: Healing alerts in Current Situation
- v1.20.84: Rework House Covenants to Blood Mage tracks (Benediction, Bloodlust, Bloodline, Hematurgy, Enlightenment, the Ancient) with 25/50/100% yearly XP
- v1.20.37: Situation decisions mirrored in Decisions tab
- v1.20.36: Blood Knight icon, domicile buildings, duel Lifeforce rewards
- v1.20.35: Simplify magic tiers; scale battle XP and Lifeforce
- v1.20.34: Blood Knight situation tab, prevalence rules, error fixes
- v1.20.75: Raise default Level of Devotion cap to 8 (Divine, Demigod, Godlike accessible globally)
- v1.20.74: Specialized Lifeforce Reservoirs (Blood Fury & Focus), 5-milestone core trait consolidation, and tier ascension Lifeforce requirement removal
- v1.20.73: Bidirectional Lifeforce transmutation (condense Minor/Major, split Superior/Major with 6-month cooldowns)
- v1.20.63: Align and streamline House Covenants and Blood Power across six mirrored tracks; cap Blood Power at 4 core personal modifiers per track, moving devotion and prestige scaling, domain limit, opinion, and Men-at-Arms bonuses into House Covenants
- v1.20.32: Overhaul Bloodline and Hematurgy tracks
- v1.20.31: Standalone Blood Knight trait with unified healing events
- v1.20.30: Add Egill Skallagrímsson bookmark character
- v1.20.29: Blood Knights cast minor magic and seek power
- v1.20.28: Add Superior rites and Egill duel integration
- v1.20.27: Rebalance Blood Mage tracks; cap opinion bonuses
- v1.20.26: Rebalance Blood Empowerment tracks
- v1.20.25: Major ritual manifests congenital traits
- v1.20.24: Add Superior Lifeforce; required for Blood Golems
- v1.20.23: Merge cast decisions into Minor and Major grimoires
- v1.20.22: Rename Crimson and Sanguine entities to Blood
- v1.20.21: Illness, lifedrain and duchy building fixes
- v1.20.20: Self-cast magic returns to Decisions tab
- v1.20.19: Refine Blood Knight popup interaction
- v1.20.18: Add Blood Shrine building chain
- v1.20.17: Add blood magic debug logging
- v1.20.16: Add standalone Crimson Warrior trait
- v1.20.15: Add agent token-cost check and style rules
- v1.20.14: Harvest Lifeforce from single combat
- v1.20.13: Minor lifedrain repeatable; manifest Lifeforce unrestricted
- v1.20.12: Standardize holy site modifiers; add debug interactions
- v1.20.11: Split East Asian faith into Xuédào and Ketsudō
- v1.20.10: Rename religion family and core faith to Blóðtrú
- v1.20.9: Consolidate Blóðtrú with Ancestor Worship tenet
- v1.20.7: Add Reykjavik duel decision against the hermit
- v1.20.6: Streamline docs and agent rules
- v1.20.5: Add repo format checks; fix religion script
- v1.20.4: Fix trait syntax; update descriptor
- v1.20.3: Reorganize decision and agent rules
- v1.20.2: English-only localization source
- v1.20.1: CK3 1.20 compatibility and layout modernization
- Pre-1.20: Migrate to CK3 1.19 layout; interactions replace decisions for targeted magic (15.37)
- 15.25: Cultist conversion, Ancient track, crimson warriors, more toasts
- 15.20: Track-based traits; major/minor Lifeforce; Channel Lifeforce decision
- 15.15: Unreformed religion, more holy sites, white eyes for Blood Mages
