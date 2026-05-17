# Nemotron v2 Error Analysis: CAP Topic Classification

## Overview

- **Model**: Nemotron v2 (cache_nemotron_v2_sample.jsonl)
- **Dataset**: US-Media-NYTimes front page, 100-item sample (seed 42)
- **Overall accuracy**: 48/100 = 48%
- **Total errors**: 52

### Accuracy by True Topic

| Code | Topic | Correct/Total | Accuracy |
|------|-------|--------------|----------|
| 1 | Macroeconomics | 0/3 | 0% |
| 2 | Civil Rights | 3/4 | 75% |
| 3 | Health | 9/11 | 82% |
| 5 | Labor | 0/1 | 0% |
| 6 | Education | 0/1 | 0% |
| 7 | Environment | 1/3 | 33% |
| 10 | Transportation | 0/2 | 0% |
| 12 | Law/Crime | 4/10 | 40% |
| 13 | Social Welfare | 1/1 | 100% |
| 14 | Housing | 1/4 | 25% |
| 15 | Banking/Finance | 1/1 | 100% |
| 16 | Defense | 9/17 | 53% |
| 19 | International Affairs | 5/18 | 28% |
| 20 | Government Operations | 8/14 | 57% |
| 23 | Arts/Entertainment | 0/2 | 0% |
| 24 | State/Local Gov | 2/3 | 67% |
| 26 | Weather/Disasters | 2/2 | 100% |
| 29 | Sports | 2/3 | 67% |

The worst-performing categories are International Affairs (28%), Housing (25%), and several categories with 0% (Macroeconomics, Labor, Education, Transportation, Arts/Entertainment -- though these have very small sample sizes).

### Reasoning Trace vs. Error Rate

| Condition | Correct | Errors | Error Rate |
|-----------|---------|--------|------------|
| With reasoning | 41 | 32 | 44% |
| Without reasoning | 7 | 20 | 74% |

Items without reasoning traces are nearly twice as likely to be wrong (74% vs 44% error rate). Of the 52 total errors, 20 (38%) have no reasoning trace at all.

---

## Failure Mode Taxonomy

The 52 errors fall into six distinct failure modes:

### Mode 1: Defense (16) vs. International Affairs (19) Confusion (8 errors)

This is the single largest systematic confusion, with 4 errors in each direction (Defense mislabeled as International Affairs, and vice versa). The model struggles with the CAP convention that terrorism/war/military content codes as Defense (16) even when it involves foreign countries, while diplomacy/foreign-country domestic events code as International Affairs (19).

### Mode 2: Code Number Hallucination / Garbled Codebook (6+ errors)

The model sometimes hallucinates incorrect code-to-topic mappings, or outputs nonsensical codes with no reasoning trace.

### Mode 3: Domestic vs. Foreign Framing Blindness (13 errors)

Stories set in foreign countries are classified by their substantive domestic-policy topic (environment, elections, housing) rather than as International Affairs (19), because the model does not apply the CAP rule that foreign-country stories default to code 19.

### Mode 4: Adjacent Category Confusion (12 errors)

The model confuses genuinely related categories (e.g., Law/Crime vs. Civil Rights, Housing vs. Social Welfare, Macroeconomics vs. Banking/Finance).

### Mode 5: Actor-Based Rather Than Policy-Based Coding (6 errors)

The model classifies by the actors or institutions mentioned (e.g., Cheney = Government Operations, veterans = Social Welfare) rather than the substantive policy area.

### Mode 6: No-Reasoning Junk Outputs (7 errors)

The model outputs a code with no reasoning trace, and the code is completely unrelated to the content -- suggesting a generation failure or truncation.

---

## Detailed Error Catalog

### MODE 1: Defense (16) vs. International Affairs (19) Confusion

**Error 1 -- IDX 11641: TRUE=16 (Defense), PRED=19 (International Affairs)**
- **Title**: "NUCLEAR ANXIETY: IN WASHINGTON;"
- **Summary**: "clinton denounces pakistani nuclear tests"
- **Key reasoning quote**: "This is about nuclear weapons, foreign policy, international affairs. According to rules: stories about diplomacy, foreign relations, treaties, and international organizations use code 19... Could also be Defense (16) if about military operations abroad, but it's about nuclear tests, which is a weapons issue."
- **Failure**: The model correctly identifies the story involves nuclear weapons (a defense topic) but overweights the diplomatic framing (Clinton denouncing) and routes to 19. Under CAP conventions, nuclear weapons/proliferation is Defense.

**Error 2 -- IDX 11850: TRUE=16 (Defense), PRED=19 (International Affairs)**
- **Title**: "BUSH IS EXPECTED TO SAY IRAQ FAILED TO MEET U.N. TERMS"
- **Summary**: "Bush to say Iraq failed to meet UN terms"
- **Key reasoning quote**: "Likely code 19 (International Affairs and Foreign Aid) or code 18 (Foreign Trade) or code 16 (Defense) if about war. It's about diplomatic statements regarding Iraq and UN. So it's International Affairs and Foreign Aid."
- **Failure**: The model sees "diplomatic statements" and routes to 19, but the underlying policy issue (Iraq compliance with UN terms) is about defense/weapons inspections, which codes as 16 under CAP.

**Error 3 -- IDX 11954: TRUE=16 (Defense), PRED=19 (International Affairs)**
- **Title**: "Wider Korea Talks"
- **Summary**: "US and North Korea to hold talks"
- **No reasoning trace.**
- **Failure**: North Korea talks are about nuclear weapons/military posture (Defense), not general diplomacy.

**Error 4 -- IDX 14857: TRUE=16 (Defense), PRED=19 (International Affairs)**
- **Title**: "Rice Urges Egyptians and Saudis to Democratize"
- **Summary**: "U.S. pushes democratization in Middle East"
- **No reasoning trace.**
- **Failure**: U.S. democratization push in the Middle East in the post-9/11 context is part of the defense/security agenda. The model likely saw "foreign countries" and defaulted to 19.

**Error 5 -- IDX 17571: TRUE=19 (International Affairs), PRED=16 (Defense)**
- **Title**: "ROOTS OF REPRESSION: A special report.; How Afghans' Stern Rulers Took Hold"
- **Summary**: "taliban in afghanistan"
- **Key reasoning quote**: "According to coding rules: Stories about terrorism, war, and military operations abroad use code 16 (Defense). So answer should be 16."
- **Failure**: The model applies the terrorism/war rule too broadly. This is a special report about the Taliban's rise to power -- a political/sociological piece about Afghanistan's internal affairs, not about U.S. military operations or terrorism per se.

**Error 6 -- IDX 17856: TRUE=19 (International Affairs), PRED=16 (Defense)**
- **Title**: "BOMBING IN JERSUSALEM: THE OVERVIEW;"
- **Summary**: "Suicide bombings in Jerusalem"
- **Key reasoning quote**: "The instruction: 'Stories about terrorism, war, and military operations abroad use code 16 (Defense)'. So we should use code 16."
- **Failure**: The model correctly identifies the terrorism rule and applies it, but under CAP, Middle East violence that is not about U.S. military operations is coded as International Affairs. The model does not distinguish between terrorism *against* the U.S./involving U.S. military and terrorism in a foreign conflict zone.

**Error 7 -- IDX 17870: TRUE=19 (International Affairs), PRED=16 (Defense)**
- **Title**: "Terrorism, at a Fruit Stand"
- **Summary**: "Suicide bombings in Mideast"
- **No reasoning trace.**
- **Failure**: Same pattern as IDX 17856. The word "terrorism" in the title triggers the Defense code.

**Error 8 -- IDX 22174: TRUE=19 (International Affairs), PRED=16 (Defense)**
- **Title**: "U.S.-SAUDI INQUIRY INTO 1996 BOMBING IS FALLING APART"
- **Summary**: "inquiry into 1996 terror attack"
- **Key reasoning quote**: "According to coding rules: Stories about terrorism, war, and military operations abroad use code 16 (Defense). So answer is 16."
- **Failure**: The inquiry into a past terror attack and the U.S.-Saudi investigative relationship is fundamentally about international affairs/diplomacy, not active defense operations. The model's keyword-triggered application of the terrorism rule overrides the actual policy focus.

**Summary of 16-vs-19 pattern**: When the model sees keywords like "nuclear," "talks," "U.N. terms," or "democratization" in a defense/security context, it routes to 19 (International Affairs). When it sees "terrorism," "bombing," or "Taliban," it routes to 16 (Defense). Neither heuristic is reliable because CAP coding depends on whether the U.S. military/security apparatus is the policy focus versus foreign relations being the focus.

---

### MODE 2: Code Number Hallucination / Garbled Codebook

**Error 9 -- IDX 869: TRUE=1 (Macroeconomics), PRED=2 (Civil Rights)**
- **Title**: "2 Quandaries Facing Bush"
- **Summary**: "Economy and energy afflict Bush's administration"
- **Key reasoning quote**: "The topics list includes: Economy (2)... The title includes '2 Quandaries Facing Bush'. Could be a hint that the answer is topic code 2 (Economy)."
- **Failure mode**: The model invents a phantom label "Economy (2)" -- there is no code called "Economy" with value 2. Code 1 is Macroeconomics, code 2 is Civil Rights. The model then interprets the literal number "2" in the title as a code hint, reinforcing the wrong answer. This is a **double hallucination**: wrong code mapping + numerological pattern-matching from the title.

**Error 10 -- IDX 4090: TRUE=5 (Labor), PRED=6 (Education)**
- **Title**: "In Contract Deal, Pay to Rise 10%, City Union Says"
- **Summary**: "New York City administration agrees with union on deal that will raise members' pay 10%"
- **Key reasoning quote**: "That falls under Labor and Employment (topic code 6). So answer: 6."
- **Failure mode**: The model **correctly identifies the topic as Labor and Employment** but maps it to code 6 instead of code 5. Code 5 is Labor, code 6 is Education. This is a pure code-number hallucination -- the reasoning is correct but the code is wrong.

**Error 11 -- IDX 9606: Correct prediction (15), but garbled codebook in reasoning**
- This item was actually classified correctly (15 for Banking/Finance), but the reasoning contains a fully garbled code mapping: Arts/Entertainment=22, State/Local Gov=23, Weather=24, Fires=25, Sports=26, Death Notices=27, Churches=29. The model fills in gaps sequentially (22, 23, 24, 25, 26, 27...) instead of using the actual CAP codes (23, 24, 26, 27, 29, 30, 31). This garbled mapping did not cause an error here only because the relevant code (15) comes before the gap region. Had the correct answer been in codes 23+, this garbled mapping would have produced a wrong answer.

**Error 12 -- IDX 28027: TRUE=24 (State/Local Gov), PRED=17 (Science/Tech)**
- **Title**: "Mayor Seeking Quick Increase In Property Tax"
- **Summary**: "NY property tax increase"
- **No reasoning trace.**
- **Failure**: Code 17 (Science/Tech) is completely unrelated to property taxes. Given the garbled codebook pattern documented in IDX 9606 (where the model maps State/Local Gov to code 23 instead of 24), this might reflect a shifted code table, but with no reasoning trace, we can only note the output is nonsensical.

**Error 13 -- IDX 27177: TRUE=23 (Arts/Entertainment), PRED=19 (International Affairs)**
- **Title**: "Musicians Sing Out and Philharmonic Listens"
- **Summary**: "New York Philharmonic musicians speak out against conductor search process"
- **No reasoning trace.**
- **Failure**: Code 19 (International Affairs) for a story about the NY Philharmonic's conductor search is completely wrong. Possibly the model confused "Philharmonic" with a foreign entity, or the garbled codebook (where Arts=22) led to a wrong output.

---

### MODE 3: Domestic vs. Foreign Framing Blindness

These errors occur when a story is set in a foreign country and the model classifies by the substantive domestic-policy topic rather than recognizing that foreign-country stories generally code as International Affairs (19) under CAP.

**Error 14 -- IDX 18089: TRUE=19 (International Affairs), PRED=24 (State/Local Gov)**
- **Title**: "A Burst of Renewal Sweeps Old Beijing Into the Dumpsters"
- **Summary**: "Urban renewal in Beijing"
- **No reasoning trace.**
- **Failure**: The model classified urban renewal as State/Local Gov, ignoring that Beijing is in China -- this should be International Affairs.

**Error 15 -- IDX 18390: TRUE=19 (International Affairs), PRED=3 (Health)**
- **Title**: "DEATH BY ARSENIC: A special report."
- **Summary**: "poison wells in bangladesh"
- **Key reasoning quote**: "This is about health (arsenic poisoning) and environment (water contamination). Which is predominant?... So code 3 (Health)."
- **Failure**: The model correctly identifies the health/environment substance but misses that Bangladesh is a foreign country, so this should code as 19 under CAP.

**Error 16 -- IDX 18918: TRUE=19 (International Affairs), PRED=20 (Government Operations)**
- **Title**: "As Iran Counts The Vote, Some Fear Backlash"
- **Summary**: "Iranian elections"
- **Key reasoning quote**: "The user's instruction says: 'Stories about government scandals, elections, appointments, and bureaucratic operations use code 20'. The summary is about Iranian elections, which fits 'elections' in code 20."
- **Failure**: The model applies the "elections = code 20" rule without considering that Iranian elections are foreign, making this International Affairs. The model even considered code 19 but rejected it: "I need to find which one best fits 'elections'... 19. International Affairs and Foreign Aid: This could be relevant if the elections have international implications... but the summary doesn't mention any international aspect."

**Error 17 -- IDX 19309: TRUE=19 (International Affairs), PRED=7 (Environment)**
- **Title**: "Terrific News in Mexico City: Air Is Sometimes Breathable"
- **Summary**: "Mexico City's air less foul than before"
- **No reasoning trace.**
- **Failure**: Air quality in Mexico City is coded by the model as Environment, missing the foreign-country framing.

**Error 18 -- IDX 20267: TRUE=19 (International Affairs), PRED=31 (Religion)**
- **Title**: "CARNAGE REMEMBERED"
- **Summary**: "Shiites reminiscing about Hussein days"
- **Key reasoning quote**: "The story is about Shiites reminiscing about Hussein days. That likely relates to religion, possibly churches and religion. Topic code for 'Churches and Religion' is 31."
- **Failure**: The model latches onto "Shiites" as a religious group, ignoring that this is about Iraqi politics and history -- a foreign affairs story.

**Error 19 -- IDX 20952: TRUE=19 (International Affairs), PRED=2 (Civil Rights)**
- **Title**: "Survivors and Toe Tags Offer Clues to Uzbeks' Uprising"
- **Summary**: "Uzbek crackdown on protestors"
- **Key reasoning quote**: "The story about an uprising and crackdown on protestors in Uzbekistan: could be considered 'Civil Rights, Minority Issues, and Civil Liberties' (code 2) because it's about protestors and government crackdown, relating to civil liberties."
- **Failure**: The model classifies by the substantive content (civil liberties/protests) rather than recognizing Uzbekistan as a foreign country, making this International Affairs. The model even explicitly considered and rejected code 19: "Could be considered 'International Affairs and Foreign Aid' (code 19) if it's about foreign relations? But it's domestic."

**Error 20 -- IDX 21295: TRUE=19 (International Affairs), PRED=20 (Government Operations)**
- **Title**: "After People's Protest, Parliament Returns to Nepal"
- **Summary**: "Photo: Nepal: Parliament returns"
- **Key reasoning quote**: "This is about Nepal's parliament returning after protests. Likely about government operations... So code 20: Government Operations."
- **Failure**: Nepal's domestic politics is foreign news for the NYT, coded as International Affairs. The model treats it as domestic Government Operations.

**Error 21 -- IDX 21668: TRUE=19 (International Affairs), PRED=9 (Immigration)**
- **Title**: "Refugees Are Caught in Central African Crossfire"
- **Summary**: "refugees in central africa"
- **Key reasoning quote**: "The story is about refugees caught in central African crossfire. That's likely about refugees, which falls under 'Immigration' maybe? Let's see topic codes list: 9. Immigration. So answer is 9."
- **Failure**: Central African refugees are not an immigration policy story -- this is about a foreign conflict zone, coded as International Affairs.

---

### MODE 4: Adjacent Category Confusion

**Error 22 -- IDX 212: TRUE=1 (Macroeconomics), PRED=15 (Banking/Finance)**
- **Title**: "The Markets: Stocks And Bonds; Markets Plunge In Wide Sell-Off; NASDAQ Falls 6%"
- **Summary**: "stock market fell to lowest in two years"
- **Key reasoning quote**: "The CAP code list includes: 15. Banking, Finance, and Domestic Commerce. That likely covers stock markets. There's also 1. Macroeconomics (but macroeconomics is broader, about overall economy, GDP, inflation). The story is specifically about stock market plunge, which is finance."
- **Failure**: Under CAP, major market movements affecting the overall economy code as Macroeconomics (1), not Banking/Finance (15). The model reasons that stock markets are "finance" but does not understand that system-wide market crashes are macro-level events.

**Error 23 -- IDX 819: TRUE=1 (Macroeconomics), PRED=15 (Banking/Finance)**
- **Title**: "CLINTON CAUTIONS STATES ON TAX CUT"
- **Summary**: "Clinton warns states that some cutbacks may be in order after tax cuts"
- **Key reasoning quote**: "The story is about Clinton cautioning states on tax cut and cutbacks. This is about fiscal policy, tax policy, state finances. Likely Banking, Finance, and Domestic Commerce (15)."
- **Failure**: Tax policy and fiscal policy are core Macroeconomics topics (code 1), not Banking/Finance. The model confuses government fiscal policy with the finance sector.

**Error 24 -- IDX 6865: TRUE=12 (Law/Crime), PRED=2 (Civil Rights)**
- **Title**: "Anger and Protest At Rite for African Killed by the Police"
- **Summary**: "Protest over killing of Amadou Diallo at memorial service"
- **Key reasoning quote**: "This is about police killing of African American, protests. This is about civil rights, minority issues, civil liberties. So code 2."
- **Failure**: The Amadou Diallo case involves both civil rights and law/crime dimensions. CAP codes the crime/policing aspect (the killing itself, the investigation) as Law/Crime. The model privileges the racial/protest framing.

**Error 25 -- IDX 7164: TRUE=12 (Law/Crime), PRED=2 (Civil Rights)**
- **Title**: "Shot in Case of Mistaken Identity, Officer Dies After 11-Day Ordeal"
- **Summary**: "police officer shot by fellow officer who mistook him for criminal"
- **Key reasoning quote**: "This is about a police officer shot by a fellow officer who mistook him for criminal. That's a civil rights issue (police brutality, mistaken identity). So code 2."
- **Failure**: A friendly-fire police shooting is Law/Crime, not Civil Rights. The model infers racial dimensions that may not be present.

**Error 26 -- IDX 7223: TRUE=12 (Law/Crime), PRED=2 (Civil Rights)**
- **Title**: "Former Archer Daniels Executives Are Found Guilty of Price Fixing"
- **Summary**: "Former Archer Daniels Midland executives found guilty of price fixing"
- **No reasoning trace.**
- **Failure**: Price-fixing conviction is clearly Law/Crime. Code 2 (Civil Rights) is completely wrong. Without reasoning, the cause is opaque.

**Error 27 -- IDX 8024: TRUE=12 (Law/Crime), PRED=13 (Social Welfare)**
- **Title**: "New York Sued By Government On Foster Care"
- **Summary**: "NY sued over foster care"
- **Key reasoning quote**: "This is about a lawsuit concerning foster care, which falls under social welfare?... Foster care likely falls under social welfare (child welfare). So code 13."
- **Failure**: A government lawsuit over foster care conditions is Law/Crime (the legal proceeding is the focus, not the welfare program). The model codes by subject matter (foster care = welfare) rather than the story's primary framing (a lawsuit).

**Error 28 -- IDX 9105: TRUE=14 (Housing), PRED=13 (Social Welfare)**
- **Title**: "Across Nation, Housing Costs Rise as Burden"
- **Summary**: "Housing costs rise nationwide"
- **No reasoning trace.**
- **Failure**: Rising housing costs is Housing (14), not Social Welfare (13). These are adjacent categories and the model confuses the affordability/burden aspect with welfare.

**Error 29 -- IDX 9482: TRUE=14 (Housing), PRED=13 (Social Welfare)**
- **Title**: "For Homeless Families in City, Stricter Rules and Quicker Aid"
- **Summary**: "Homeless assistance reform in NYC."
- **No reasoning trace.**
- **Failure**: Homeless assistance reform is Housing policy (14). The model likely routes "assistance" and "homeless families" to Social Welfare.

**Error 30 -- IDX 5094: TRUE=7 (Environment), PRED=21 (Public Lands)**
- **Title**: "A Few Cities See a Profit In Bottling L'Eau de Tap"
- **Summary**: "Cities to market water from their municipal water supplies"
- **Key reasoning quote**: "This seems about water marketing, maybe related to 'Environment' or 'Public Lands and Water Management'... Code 21 is specifically 'Public Lands and Water Management'. So answer: 21."
- **Failure**: Municipal water supplies being marketed is about the environment/water quality, not public lands. The model is drawn to the word "water" in code 21's name.

**Error 31 -- IDX 1501: TRUE=2 (Civil Rights), PRED=6 (Education)**
- **Title**: "Gray Matter and the Sexes: Still a Scientific Gray Area"
- **Summary**: "Debate over inherent sex disparities relating to education"
- **Key reasoning quote**: "It's about sex disparities in education. That falls under Education (code 6). Could also be Civil Rights?"
- **Failure**: Sex disparities/discrimination is Civil Rights (2). The model privileges the education setting over the civil rights substance.

---

### MODE 5: Actor-Based Rather Than Policy-Based Coding

**Error 32 -- IDX 11270: TRUE=16 (Defense), PRED=20 (Government Operations)**
- **Title**: "NUCLEAR SCIENTIST SET FREE AFTER PLEA IN SECRETS CASE; JUDGE ATTACKS U.S. CONDUCT"
- **Summary**: "Wen Ho Lee case"
- **Key reasoning quote**: "In this case, the Wen Ho Lee incident is often categorized under government scandals or security breaches... The coding rules mention: 'Stories about government scandals, elections, appointments, and bureaucratic operations use code 20.' ... The case was prosecuted domestically, so it's a government operations issue."
- **Failure**: The model classifies by the institutional framing (government scandal, prosecution) rather than the substantive policy (nuclear secrets = defense/national security). The Wen Ho Lee case is fundamentally about nuclear weapons security.

**Error 33 -- IDX 12130: TRUE=16 (Defense), PRED=13 (Social Welfare)**
- **Title**: "Agent Orange Payment"
- **Summary**: "Clinton expands benefits for Vietnam veterans ill due to Agent Orange"
- **Key reasoning quote**: "This is about veterans benefits due to Agent Orange exposure... In CAP, I think veterans' benefits are under Social Welfare (13). That includes 'Social security, public assistance, welfare, unemployment compensation, veterans benefits, etc.'"
- **Failure**: The model classifies veterans' benefits as Social Welfare based on the program type. Under CAP, veterans' issues related to war exposure (Agent Orange) code as Defense (16). The model even notes "maybe Defense (16) because it's about veterans?" but rejects it.

**Error 34 -- IDX 12455: TRUE=16 (Defense), PRED=12 (Law/Crime)**
- **Title**: "Shifting Tactics, F.B.I. Puts Pressure on Montana Ranch"
- **Summary**: "Montana Ranchers"
- **Key reasoning quote**: "FBI pressure on a ranch implies law enforcement activity, crime investigation. Could be code 12: Law, Crime, and Family Issues."
- **Failure**: This appears to be about the Montana Freeman standoff (a militia/anti-government incident), which has defense/domestic security implications. The model classifies by the actor (FBI = law enforcement) rather than the substantive issue.

**Error 35 -- IDX 26523: TRUE=20 (Government Operations), PRED=99 (Other)**
- **Title**: "FELLOW HUNTER SHOT BY CHENEY SUFFERS SETBACK"
- **Summary**: "Dick Cheney shooting fellow hunter"
- **Key reasoning quote**: "'Government Operations' (20) maybe because it involves a former Vice President? But it's not about government operations, scandals, elections, appointments, bureaucratic operations... So code 20 is not appropriate."
- **Failure**: The model correctly considers code 20 but rejects it, reasoning that a personal incident is not a government scandal. Under CAP, incidents involving sitting government officials that generate political controversy code as Government Operations. The Cheney hunting incident was a major political scandal.

**Error 36 -- IDX 26405: TRUE=20 (Government Operations), PRED=1 (Macroeconomics)**
- **Title**: "Striking Strengths, Glaring Failures"
- **Summary**: "Clinton legacy"
- **Key reasoning quote**: "Clinton legacy could be about his presidency overall... Many assessments of Clinton presidency focus on economic growth, budget surpluses, etc. So likely macroeconomics."
- **Failure**: A presidential legacy assessment is Government Operations (elections, political evaluations). The model speculates about content not in the summary and routes to Macroeconomics.

**Error 37 -- IDX 26447: TRUE=20 (Government Operations), PRED=4 (Agriculture)**
- **Title**: "Cheney's Doctors Expect To Implant Device For Heart"
- **Summary**: "Cheney to have pacemaker and defibrillator implanted"
- **No reasoning trace.**
- **Failure**: A sitting Vice President's health crisis is Government Operations. Code 4 (Agriculture) is nonsensical -- this is a junk output (see Mode 6).

---

### MODE 6: No-Reasoning Junk Outputs (Spurious Code 4 and Other Nonsense)

Four items output code 4 (Agriculture) with no reasoning trace, and all four are completely wrong. An additional three items have no reasoning and produce equally nonsensical codes.

**Error 38 -- IDX 2582: TRUE=3 (Health), PRED=4 (Agriculture)**
- **Title**: "Remedy For Waiting; Harried Doctors Try to Ease Big Delays and Rushed Visits"
- **Summary**: "medical clinics trying to reduce delayed visits"
- **No reasoning. Output: "4"**
- Medical clinic delays have zero connection to Agriculture.

**Error 39 -- IDX 3309: TRUE=3 (Health), PRED=4 (Agriculture)**
- **Title**: "A 21st-Birthday Drinking Game Can Be a Deadly Rite of Passage"
- **Summary**: "Health dangers of binge and party drinking rituals for young people"
- **No reasoning. Output: "4"**
- Binge drinking health dangers have zero connection to Agriculture.

**Error 40 -- IDX 26447: TRUE=20 (Government Operations), PRED=4 (Agriculture)**
- **Title**: "Cheney's Doctors Expect To Implant Device For Heart"
- **Summary**: "Cheney to have pacemaker and defibrillator implanted"
- **No reasoning. Output: "4"**
- VP heart surgery has zero connection to Agriculture.

**Error 41 -- IDX 27332: TRUE=23 (Arts/Entertainment), PRED=4 (Agriculture)**
- **Title**: "Just Add Water, and Christmas Cheer"
- **Summary**: "poinsettas for christmas"
- **No reasoning. Output: "4"**
- Poinsettias could have a tenuous connection to agriculture (plant cultivation), but the story is about Christmas decorations / Arts-Entertainment. This is the only code-4 junk output with even a marginal thematic link.

**Error 42 -- IDX 7467: TRUE=12 (Law/Crime), PRED=1 (Macroeconomics)**
- **Title**: "Clinton Urged To Cite Mexico For Drug Flow"
- **Summary**: "clinton angry about drugs in mexico"
- **No reasoning. Output: "1"**
- Drug policy is Law/Crime; Macroeconomics is nonsensical.

**Error 43 -- IDX 7628: TRUE=12 (Law/Crime), PRED=20 (Government Operations)**
- **Title**: "Lawyers Consider Easing Restriction On Client Secrecy"
- **Summary**: "ABA considering update of ethics rules for lawyers"
- **No reasoning. Output: "20"**
- Legal ethics rules are Law/Crime, not Government Operations.

---

### Remaining Errors (Miscellaneous)

**Error 44 -- IDX 5329: TRUE=7 (Environment), PRED=2 (Civil Rights)**
- **Title**: "Legal Pioneers Seek to Raise Lowly Status of Animals"
- **Summary**: "New type of lawyers, animal lawyers"
- **Key reasoning**: The model debates between Environment (animal welfare) and Civil Rights (animal rights as civil rights). It picks Civil Rights. Under CAP, animal welfare is Environment.

**Error 45 -- IDX 6300: TRUE=10 (Transportation), PRED=16 (Defense)**
- **Title**: "EXPLOSION ABOARD T.W.A. FLIGHT 800: TERRORISM; New Questions About Security For Airports"
- **Summary**: "TWA investigation"
- **Key reasoning**: "This is about terrorism, explosion aboard a flight, security for airports... 'Stories about terrorism, war, and military operations abroad use code 16 (Defense)'."
- **Failure**: TWA Flight 800 is fundamentally a Transportation safety/investigation story. The model is triggered by the word "TERRORISM" in the title header (which was the initial suspicion, later ruled out).

**Error 46 -- IDX 6515: TRUE=10 (Transportation), PRED=16 (Defense)**
- **Title**: "A NATION AT WAR: AIRLINE SECURITY; Airline Pilots Set To Carry Firearms"
- **Summary**: "pilots given guns"
- **No reasoning. Output: "16\n16" (double output)**
- **Failure**: Airline security policy is Transportation. The "NATION AT WAR" framing and firearms angle trigger Defense coding. The double output also suggests a generation anomaly.

**Error 47 -- IDX 4572: TRUE=6 (Education), PRED=16 (Defense)**
- **Title**: "TERROR IN LITTLETON: THE DETAILS;"
- **Summary**: "planning for the columbina massacre"
- **No reasoning. Output: "16"**
- **Failure**: The Columbine massacre is a school violence / education story. The word "TERROR" triggers the Defense code.

**Error 48 -- IDX 9108: TRUE=14 (Housing), PRED=7 (Environment)**
- **Title**: "Life's Hubbub Returns to Oft-Shunned Hudson"
- **Summary**: "Revival of Hudson River and riverfront community"
- **Key reasoning**: Model notes "Could be Environment (code 7) or Community Development and Housing Issues (code 14)" but picks Environment, overweighting "river revival" vs. "riverfront community" development.

**Error 49 -- IDX 13848: TRUE=16 (Defense), PRED=2 (Civil Rights)**
- **Title**: "In Opening the Gates of Its Gulag, Iraq Unleashes Pain and Protest"
- **Summary**: "amnesty for iraqi prisoners"
- **Key reasoning**: "This likely relates to Human Rights, Civil Liberties, Minority Issues, etc. That's code 2."
- **Failure**: Iraqi prisoner amnesty in the context of Saddam's regime is a defense/foreign-policy story, not civil rights.

**Error 50 -- IDX 22876: TRUE=20 (Government Operations), PRED=19 (International Affairs)**
- **Title**: "NOMINEE BACKED BAN ON ABORTION IN 1989 CAMPAIGN"
- **Summary**: "Miers nomination"
- **No reasoning. Output: "19"**
- **Failure**: The Harriet Miers Supreme Court nomination is Government Operations (appointments). Code 19 is nonsensical.

**Error 51 -- IDX 23087: TRUE=20 (Government Operations), PRED=12 (Law/Crime)**
- **Title**: "RENO AND FREEH SPURN SUBPOENA ON COUNSEL ISSUE"
- **Summary**: "independent investigator for fundraising"
- **Key reasoning**: "This is about a subpoena (legal process) and counsel issue (attorney-client privilege?)... code 12."
- **Failure**: The investigation into campaign fundraising (likely Whitewater/Clinton era) is a Government Operations scandal, not a generic legal issue.

**Error 52 -- IDX 29014: TRUE=29 (Sports), PRED=3 (Health)**
- **Title**: "Cone's Rare Aneurysm"
- **Summary**: "Yankee Pitcher Suffering From Aneurysm in Throwing Arm"
- **Key reasoning**: "This is about a health issue: an aneurysm in a pitcher's throwing arm. So it's health topic. So code 3 (Health)."
- **Failure**: An athlete's injury is Sports (29), not Health. The model classifies by the medical condition rather than the sports context.

---

## Summary of Systemic Issues

### Issue 1: The 16/19 Boundary Is the Biggest Single Source of Confusion

8 of 52 errors (15%) are Defense-vs-International Affairs confusions. The model over-applies the "terrorism/war = Defense" rule to foreign events that CAP codes as International Affairs, and under-applies it to diplomatic/security stories that CAP codes as Defense. The model lacks understanding that the 16/19 distinction depends on whether U.S. military/security policy is the focus, not on the presence of keywords like "terrorism" or "diplomacy."

### Issue 2: Foreign-Country Stories Systematically Miscoded

13 of 52 errors (25%) involve stories set in foreign countries that the model classifies by substantive domestic-policy topic (environment, elections, health, housing) rather than as International Affairs (19). The model does not internalize the CAP rule that NYT stories about foreign-country events default to code 19 unless the story is about U.S. policy toward that country.

### Issue 3: Code-Number Hallucinations

At least 3 errors are caused by the model hallucinating wrong code-to-topic mappings:
- IDX 869: "Economy (2)" -- Economy/Macroeconomics is code 1, not 2
- IDX 4090: "Labor and Employment (topic code 6)" -- Labor is code 5, not 6
- IDX 9606 (correct output, but garbled internal mapping for codes 22+)

These hallucinations indicate the model has an unstable representation of the CAP codebook, especially for less common codes.

### Issue 4: No-Reasoning Junk Outputs at a High Rate

20 of 52 errors (38%) have no reasoning trace. Items without reasoning have a 74% error rate vs. 44% with reasoning. Four items output code 4 (Agriculture) with no reasoning, and all four are completely wrong with no thematic connection to agriculture. This pattern suggests a generation failure (possibly truncated output or degenerate sampling) rather than genuine misclassification.

### Issue 5: Keyword-Driven Misclassification

Several errors are triggered by salient keywords overriding contextual analysis:
- "TERRORISM" / "TERROR" in titles triggers code 16 even for school shootings (Columbine) and transportation incidents (TWA 800)
- "Shiites" triggers code 31 (Religion) for an Iraqi political story
- "refugees" triggers code 9 (Immigration) for an African conflict story
- Medical conditions in athletes trigger code 3 (Health) instead of 29 (Sports)
