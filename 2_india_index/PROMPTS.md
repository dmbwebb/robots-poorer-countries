# Example prompts for the India index

These are the four questions about one job, a casual building labourer in rural India. The time and cost questions were also asked about 2026, with “Use technology available today, December 2026.” in place of the sentence about 2036. Every prompt and reply is in [data/](data).

## What tasks make up the job?

Model `claude-opus-5-5`, medium effort.

**System prompt**

```text
You are contributing estimates for an economics research pilot on work in India. Answer the question directly in the requested format.
```

**Prompt**

```text
Consider a casual wage labourer on building construction sites in rural India.
List 20 distinct, non-overlapping tasks that together account for this worker's working hours over a typical year today in India. Count work on the job, excluding commuting and looking for work. For a broad group cover its mix of work. Return only a JSON array of 20 short task descriptions, each a string.
```

**Reply**

```text
[
  "Carrying bricks, blocks and stones by head-load or hand to masons",
  "Carrying mixed mortar and concrete in head pans to the point of use",
  "Mixing cement mortar and concrete by hand with a spade",
  "Loading and running a portable concrete mixer machine",
  "Digging foundation trenches, pits and soak pits with hand tools",
  "Backfilling, levelling and compacting soil in foundations and plinths",
  "Unloading and stacking cement bags, bricks, steel and other deliveries",
  "Shovelling, sieving and moving sand and aggregate on site",
  "Fetching and storing water for construction use",
  "Curing concrete, brickwork and plaster by watering",
  "Erecting, shifting and dismantling bamboo or steel scaffolding",
  "Helping fix and strip formwork and shuttering for slabs, beams and columns",
  "Cutting, bending and tying steel reinforcement bars as a helper",
  "Pouring, spreading and compacting concrete for slabs, beams and floors",
  "Assisting masons at the wall by wetting and passing bricks, holding lines and filling joints",
  "Assisting with plastering, wall surface preparation and whitewashing or painting",
  "Assisting with floor, tile and stone laying and roof sheet or tile fixing",
  "Demolishing old structures, breaking bricks or stone and chasing walls for pipes and wiring",
  "Clearing the site, removing debris and cleaning tools and equipment",
  "Receiving daily instructions, waiting for materials or masons, and taking rest and tea breaks on site"
]
```

## How much time does each task take?

Model `claude-opus-5-5`, medium effort.

**System prompt**

```text
You are contributing estimates for an economics research pilot on work in India. Answer the question directly in the requested format.
```

**Prompt**

```text
Consider a casual wage labourer on building construction sites in rural India.
What percentage of this worker's annual working time goes to each task? Return only a JSON array of 20 percentages in task order, one number per task, summing to 100.
1. Carrying bricks, blocks and stones by head-load or hand to masons
2. Carrying mixed mortar and concrete in head pans to the point of use
3. Mixing cement mortar and concrete by hand with a spade
4. Loading and running a portable concrete mixer machine
5. Digging foundation trenches, pits and soak pits with hand tools
6. Backfilling, levelling and compacting soil in foundations and plinths
7. Unloading and stacking cement bags, bricks, steel and other deliveries
8. Shovelling, sieving and moving sand and aggregate on site
9. Fetching and storing water for construction use
10. Curing concrete, brickwork and plaster by watering
11. Erecting, shifting and dismantling bamboo or steel scaffolding
12. Helping fix and strip formwork and shuttering for slabs, beams and columns
13. Cutting, bending and tying steel reinforcement bars as a helper
14. Pouring, spreading and compacting concrete for slabs, beams and floors
15. Assisting masons at the wall by wetting and passing bricks, holding lines and filling joints
16. Assisting with plastering, wall surface preparation and whitewashing or painting
17. Assisting with floor, tile and stone laying and roof sheet or tile fixing
18. Demolishing old structures, breaking bricks or stone and chasing walls for pipes and wiring
19. Clearing the site, removing debris and cleaning tools and equipment
20. Receiving daily instructions, waiting for materials or masons, and taking rest and tea breaks on site
```

**Reply**

```text
[13, 11, 9, 2.5, 7, 4, 4.5, 6, 3, 3, 3.5, 3.5, 3, 4.5, 6, 4, 2.5, 2.5, 3.5, 4]
```

## How much time could robots save?

Model `claude-opus-5-6`, medium effort.

**System prompt**

```text
You are contributing estimates for an economics research pilot on work in India. Answer the question directly in the requested format.
```

**Prompt**

```text
Consider a casual wage labourer on building construction sites in rural India.
Use technology you predict will be available in December 2036, including existing capabilities.
Assess three options. LLM software includes multimodal tools and agents that use apps, browse, and write, test and run code or build custom software. Robotics requires a programmable robot doing physical work, including specialised machines, flexible humanoids and autonomous vehicles, with or without LLMs. Ordinary software or machinery alone does not count.
For the third option, assess the best achievable result directly if both technologies are available. Either can be used alone or they can work together. Keep output and quality equivalent. Allow reasonable changes to how the work is organised.
For every 100 human minutes currently spent on each task in India, how many could the technology save on that whole task? Count total human work, including setup spread over use, supervision, exceptions and checks. Ignore cost and adoption. Report minutes saved from 0 to 100, with zero for no saving.
For each estimate give [P5,P50,P95]: your 5th, 50th and 95th percentiles. The outer two give your central 90% uncertainty interval for the estimate, not the spread across individual workers or firms.
Return only a JSON array of 20 rows in order. Each row has seven fields [task_number, LLM_estimate, robot_estimate, combined_estimate, LLM_reason, robot_reason, combined_reason]. Each numeric estimate is one array of three ordered numbers. For each reason use a short concrete phrase.
1. Carrying bricks, blocks and stones by head-load or hand to masons
2. Carrying mixed mortar and concrete in head pans to the point of use
3. Mixing cement mortar and concrete by hand with a spade
4. Loading and running a portable concrete mixer machine
5. Digging foundation trenches, pits and soak pits with hand tools
6. Backfilling, levelling and compacting soil in foundations and plinths
7. Unloading and stacking cement bags, bricks, steel and other deliveries
8. Shovelling, sieving and moving sand and aggregate on site
9. Fetching and storing water for construction use
10. Curing concrete, brickwork and plaster by watering
11. Erecting, shifting and dismantling bamboo or steel scaffolding
12. Helping fix and strip formwork and shuttering for slabs, beams and columns
13. Cutting, bending and tying steel reinforcement bars as a helper
14. Pouring, spreading and compacting concrete for slabs, beams and floors
15. Assisting masons at the wall by wetting and passing bricks, holding lines and filling joints
16. Assisting with plastering, wall surface preparation and whitewashing or painting
17. Assisting with floor, tile and stone laying and roof sheet or tile fixing
18. Demolishing old structures, breaking bricks or stone and chasing walls for pipes and wiring
19. Clearing the site, removing debris and cleaning tools and equipment
20. Receiving daily instructions, waiting for materials or masons, and taking rest and tea breaks on site
```

**Reply**

```text
[
[1,[0,2,6],[35,65,88],[37,67,89],"Better load planning and stacking location only","Tracked carriers and hoists move bricks; humans handle awkward access","Robot haulage plus planned routes and delivery timing"],
[2,[0,1,5],[35,64,87],[36,66,88],"Batch timing advice trims few trips","Pumps, robotic dumpers and hoists replace head pans","Automated conveyance synchronised with pour demand"],
[3,[0,2,6],[50,77,93],[51,78,94],"Mix-ratio guidance avoids some remixing","Automated batching mixer replaces spade work; cleaning remains","Robotic mixing with software-set proportions and scheduling"],
[4,[0,3,8],[35,65,87],[37,67,89],"Batch calculation and fault diagnosis only","Self-loading programmable mixer feeds, mixes and discharges","Autonomous mixer with demand planning and troubleshooting"],
[5,[0,2,6],[45,73,91],[47,75,92],"Layout and depth planning reduces rework slightly","Autonomous mini-excavators dig; humans trim and check edges","Robot excavation guided by digital layout and checks"],
[6,[0,1,5],[40,68,88],[41,70,89],"Sequencing and compaction advice only","Robotic loaders and compactors work; tight corners stay manual","Autonomous compaction with planned layers and logged checks"],
[7,[0,2,7],[35,65,87],[37,67,89],"Delivery scheduling and stack layout cut rehandling","Robotic forklifts, cranes and humanoids unload mixed materials","Automated unloading with coordinated arrivals and placement"],
[8,[0,1,5],[42,70,90],[43,72,91],"Quantity planning avoids little movement","Autonomous loaders and powered screens handle bulk material","Robot loading and sieving matched to material demand"],
[9,[0,2,7],[40,72,92],[42,74,93],"Usage planning reduces some trips","Autonomous tankers and controlled pumps deliver water","Automated pumping and haulage driven by demand forecasts"],
[10,[0,4,12],[45,76,94],[48,79,95],"Weather-based reminders avoid unnecessary watering rounds","Programmable sprinklers and mobile sprayers cover most surfaces","Sensor-guided robotic watering with remote exception alerts"],
[11,[0,2,6],[10,32,64],[11,34,66],"Design and sequence planning cuts minor rework","Robots lift and pass parts; irregular joints need humans","Robotic handling plus planned assembly; safety checks remain"],
[12,[0,2,7],[12,36,67],[14,39,69],"Panel layouts and cut lists reduce errors","Robots position panels; fixing, propping and stripping remain difficult","Robot panel handling guided by digital formwork plans"],
[13,[1,4,10],[30,57,82],[33,61,84],"Bar schedules and cut optimisation reduce measuring","Automatic cutting and bending; tying robots suit open slabs","Digital schedules drive bending machines and tying robots"],
[14,[0,1,5],[25,53,80],[26,55,81],"Pour planning saves little physical effort","Robotic pumps, screeds and vibrators; congested beams need people","Automated placement with pour sequencing and quality monitoring"],
[15,[0,1,5],[20,48,78],[21,50,79],"Setting-out guidance helps lines slightly","Bricklaying and feeding robots replace much helper work","Robotic masonry support using digital wall layouts"],
[16,[0,1,5],[20,48,77],[21,50,78],"Surface inspection and paint estimates save little","Spraying, sanding and plastering robots; corners stay manual","Robotic finishing with defect detection and targeted touch-ups"],
[17,[0,2,6],[13,37,67],[15,40,69],"Tile layout and cut planning reduce errors","Tile robots handle open floors; roofs and edges remain","Robotic placement using optimised layouts and cut plans"],
[18,[0,1,5],[27,54,80],[28,56,81],"Hazard and chase planning saves few minutes","Demolition robots break and chase; hidden services need supervision","Robotic breaking guided by scans and service maps"],
[19,[0,2,6],[25,52,78],[27,54,80],"Task lists and waste planning reduce rehandling","Robots collect and haul debris; tool cleaning is varied","Coordinated robotic clearing with humans handling mixed items"],
[20,[3,12,28],[2,12,32],[7,24,48],"Better scheduling and clear instructions cut waiting; rest remains","Steadier material supply reduces waiting; breaks remain","Coordinated deliveries and robot supply cut idle time"]
]
```

## What would it cost?

Model `claude-opus-5-6`, medium effort.

**System prompt**

```text
You are contributing estimates for an economics research pilot on work in India. Answer the question directly in the requested format.
```

**Prompt**

```text
Consider a casual wage labourer on building construction sites in rural India.
Use technology you predict will be available in December 2036, including existing capabilities.
Assess three options. LLM software includes multimodal tools and agents that use apps, browse, and write, test and run code or build custom software. Robotics requires a programmable robot doing physical work, including specialised machines, flexible humanoids and autonomous vehicles, with or without LLMs. Ordinary software or machinery alone does not count.
For the third option, assess the best achievable result directly if both technologies are available. Either can be used alone or they can work together. Keep output and quality equivalent. Allow reasonable changes to how the work is organised.
Assess deployment in India.
Give the average total cost per equivalent unit of task output with the technology, relative to conventional production in India at that date = 100. Include remaining labour, capital and financing, setup, software, energy and upkeep spread over realistic use. Judge prices and scale yourself. Values can exceed 100. Where the route is technically infeasible use "X" instead of an estimate. High cost alone is not infeasibility.
Value unpaid family work and self-employed labour at the local cost of hiring someone for equivalent work.
Write X or N as a single string in an estimate field when applicable.
For each estimate give [P5,P50,P95]: your 5th, 50th and 95th percentiles. The outer two give your central 90% uncertainty interval for the estimate, not the spread across individual workers or firms.
Return only a JSON array of 20 rows in order. Each row has seven fields [task_number, LLM_estimate, robot_estimate, combined_estimate, LLM_reason, robot_reason, combined_reason]. Each numeric estimate is one array of three ordered numbers. For each reason use a short concrete phrase.
1. Carrying bricks, blocks and stones by head-load or hand to masons
2. Carrying mixed mortar and concrete in head pans to the point of use
3. Mixing cement mortar and concrete by hand with a spade
4. Loading and running a portable concrete mixer machine
5. Digging foundation trenches, pits and soak pits with hand tools
6. Backfilling, levelling and compacting soil in foundations and plinths
7. Unloading and stacking cement bags, bricks, steel and other deliveries
8. Shovelling, sieving and moving sand and aggregate on site
9. Fetching and storing water for construction use
10. Curing concrete, brickwork and plaster by watering
11. Erecting, shifting and dismantling bamboo or steel scaffolding
12. Helping fix and strip formwork and shuttering for slabs, beams and columns
13. Cutting, bending and tying steel reinforcement bars as a helper
14. Pouring, spreading and compacting concrete for slabs, beams and floors
15. Assisting masons at the wall by wetting and passing bricks, holding lines and filling joints
16. Assisting with plastering, wall surface preparation and whitewashing or painting
17. Assisting with floor, tile and stone laying and roof sheet or tile fixing
18. Demolishing old structures, breaking bricks or stone and chasing walls for pipes and wiring
19. Clearing the site, removing debris and cleaning tools and equipment
20. Receiving daily instructions, waiting for materials or masons, and taking rest and tea breaks on site
```

**Reply**

```text
[
[1,[95,100,105],[110,230,600],[92,99,104],"Only better delivery placement and sequencing; carrying stays manual","Costly mobile carrier, rough access, low use on small sites","Mostly manual carrying with planned stacking; robots rarely pay"],
[2,[95,100,105],[115,250,650],[93,99,104],"Batch timing advice saves little; hauling stays manual","Wet loads, uneven ground and ramps raise robot cost","Better pour timing with manual hauling is cheapest"],
[3,[93,99,104],[80,150,400],[76,97,103],"Mix and quantity advice trims waste and rework","Automated batching unit is feasible but underused on small jobs","Mix planning, with shared automated batching at larger sites"],
[4,[94,99,104],[95,170,420],[88,98,103],"Batch scheduling cuts idle time slightly","Self-loading programmable mixer has high capital per batch","Scheduled manual mixer operation usually beats automation"],
[5,[95,99,104],[60,135,380],[56,95,103],"Layout and depth checks reduce some over-digging","Autonomous mini-excavator is fast, but transport and idle time cost","Digital layout plus shared robotic excavator where access allows"],
[6,[95,100,104],[80,165,430],[75,97,103],"Layer and moisture guidance gives small savings","Autonomous compactor or loader is underused in small plinths","Guided manual work, robotic earthmoving on larger plots"],
[7,[93,99,104],[95,200,520],[87,98,103],"Delivery scheduling reduces waiting and double handling","Mixed loads and brief unloading give poor robot utilisation","Coordinated deliveries with manual unloading mostly cheapest"],
[8,[95,100,104],[90,185,480],[84,98,103],"Stockpile placement advice slightly cuts movement","Autonomous loader and siever costly for small volumes","Better stockpile layout, occasional shared robotic loader"],
[9,[92,99,105],[75,170,480],[72,97,104],"Water-need planning avoids some trips","Water-carrying vehicle needs access, charging and supervision","Planned storage and refilling with limited automation"],
[10,[86,97,104],[50,115,320],[46,90,102],"Curing reminders and weather-based schedules save rounds","Programmable sprinkler machine works but needs setup and water supply","Weather-aware scheduling with low-cost automated sprinklers where practical"],
[11,[95,100,105],[180,450,1200],[93,99,105],"Design and safety checks help; erection stays manual","Dexterous work at height with irregular bamboo is very costly","Manual erection with digital planning remains cheapest"],
[12,[93,99,104],[160,380,1000],[91,98,104],"Panel planning reduces cutting errors and rework","Nonstandard shuttering needs costly dexterous robots and supervision","Digital formwork plans with manual fixing"],
[13,[90,97,103],[85,180,480],[78,95,102],"Cutting lists reduce offcuts and mistakes","Programmable bending helps, but site tying remains expensive","Optimised cutting lists, some off-site robotic bending"],
[14,[94,99,104],[105,220,580],[90,98,103],"Pour sequencing cuts delays modestly","Robotic placing and screeding poorly used on small slabs","Planned pours with mostly manual placing"],
[15,[95,100,105],[140,320,850],[93,99,104],"Little software role in hands-on mason support","Bricklaying aids need setup, uniform bricks and supervision","Manual helper with minor sequencing gains"],
[16,[95,100,104],[90,190,500],[85,98,103],"Surface and material guidance saves little labour","Spray robots need masking, preparation and frequent repositioning","Manual preparation, robotic spraying only on larger walls"],
[17,[94,99,104],[140,310,850],[91,98,104],"Tile layouts reduce cuts and breakage","Irregular rooms and roof work make robots costly","Digital layout planning with manual laying and fixing"],
[18,[95,100,105],[90,200,560],[86,98,104],"Planning avoids hidden services; breaking remains physical","Remote demolition robots are capable but costly to mobilise","Planned manual work, robots only for heavy demolition"],
[19,[95,100,104],[110,240,620],[92,99,104],"Cleanup scheduling gives slight savings","Mixed debris and scattered tools need flexible costly robots","Better cleanup sequencing with manual clearing"],
[20,[70,90,102],"X",[68,89,102],"Voice instructions and material coordination cut waiting; rest remains","Robots cannot receive a worker's instructions or rest for them","Software coordination supplies nearly all savings; rest is preserved"]
]
```
