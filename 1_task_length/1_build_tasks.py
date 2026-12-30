"""Build the list of tasks the models see, and a separate file of remote-control times that they never see.

The 63 tasks are 36 from Figures 6 and 8 of Physical Intelligence's paper on its robot model pi-1, copied from the PDF on
28 December 2026; 22 more from the examples at https://www.pi.website/blog/pi1; and five from the GELLO study
(Wu et al., https://arxiv.org/abs/2309.13037), which also timed people doing the tasks by hand.

  python3 1_task_length/1_build_tasks.py
"""
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from ask import read_csv, write_csv

DATA = HERE / "data"
ROOMS = {
    "kitchen": "a home kitchen", "bathroom": "a home bathroom counter", "packing": "a warehouse packing station",
    "office": "a home office desk", "classroom": "an elementary school classroom", "cafe": "a café",
    "dining": "a restaurant dining table", "workbench": "a garage workbench",
}

# id, room, summary, instruction ("…" = cut off in the paper), manipulation steps, teleoperation seconds, figure
PAPER = [
    ("cinnamon", "kitchen", "Stand the cinnamon bottle up", "Put the cinnamon upright inside the open cabinet", 3, 18, 8),
    ("towel", "kitchen", "Tidy a towel on the counter", "Fold the small square checkered towel on the counter in half", 2, 32, 8),
    ("kitchen-tools", "kitchen", "Sort the kitchen tools", "Move the small tongs and the ice cream scoop out of the top drawer just left of the range into the black utensil holder, put the black can opener and the lemon squeezer into the…", 13, 2.4 * 60, 8),
    ("dish-rack-full", "kitchen", "Unload the dry dishes from the dish rack", "Put the yellow and sky blue small plates, the clear and purple diamond tumblers, the red and teal small ribbed bowls and the pink and tan baby food bowls in the upper cabinet directly above the dishwasher and close it, the dinner…", 71, 22 * 60, 8),
    ("toothpaste", "bathroom", "Put the toothpaste away", "Move the toothpaste from the counter to the organizer's top tier", 2, 14, 8),
    ("floss-toothpaste", "bathroom", "Put the floss picks and toothpaste away", "Put the Small clear container with floss picks on the open top tier of the organizer set and the Colgate toothpaste into its open bottom drawer, then close that drawer", 5, 33, 8),
    ("makeup-bag", "bathroom", "Pack the makeup bag for an overnight trip", "Put the Sky High mascara, the Vaseline rosy lips lip balm and the Full blush makeup brush from the White toothbrush holder into the open Red velvet makeup bag and zip it…", 14, 1.6 * 60, 8),
    ("makeup-away", "bathroom", "Put the makeup away after getting ready", "Pack the Neutrogena sunscreen, the Neutrogena hydro boost water cream container and the Small clear container with Neutrogena makeup toilet pads into the open Red velvet makeup bag, put the Defined crease…", 26, 3.6 * 60, 8),
    ("slide-box", "packing", "Set up an empty shipping box at the packing corner", "Slide the large box along the table to the front-left corner of the table", 1, 15, 8),
    ("box-flaps", "packing", "Prep a box for packing", "Open all four flaps of the large box", 8, 32, 8),
    ("red-tape-order", "packing", "Pack a red tape order and set the yellow caution tape aside", "Move the roll of yellow caution tape to the front-right corner of the table, put the roll of red tape into the open shallow box on the left, then close the…", 8, 1.7 * 60, 8),
    ("packing-table", "packing", "Tidy the packing table at the end of the shift", "Put the red and blue tape rolls flat side by side in the shallow box at the back right with the foam pouch laid flat on top and close it by folding its top flaps down, move the red tape dispenser, the Green Saran…", 22, 13 * 60, 8),
    ("clip-box", "office", "Close up the desk supplies", "Close the paper clip box", 2, 16, 8),
    ("sanitizer", "office", "Fix a tipped-over bottle", "Stand the hand sanitizer back up", 3, 31, 8),
    ("work-trip", "office", "Unpack after a work trip", "Take the white charging block out of the pink zipper pouch to the back right of the table, close the solid black composition notebook, move the empty small square sticky note…", 12, 1.7 * 60, 8),
    ("meeting-notes", "office", "File the meeting notes and reset the desk around them", "File the white notepad inside the open red folder and the green notepad inside the open pastel green folder and close both over them, close the black and white and stellar notebooks and move the…", 102, 21 * 60, 8),
    ("green-notebook", "classroom", "Tidy the student desk next to the TV after class", "Close the green spiral notebook on the desk", 2, 25, 8),
    ("sweater", "classroom", "Hang up a sweater", "Hang the beige sweater on the coat rack", 2, 42, 8),
    ("teacher-desk", "classroom", "Close up the teacher desk at the end of the school day", "Take the solid black whiteboard eraser off the green spiral notebook and put it into the clear storage bin, close the notebook, move the Math Art book to…", 12, 2 * 60, 8),
    ("whiteboard", "classroom", "Wipe the wall whiteboard and put the board and geometry supplies away", "Wipe the three marker lines off the lower part of the wall whiteboard with the small whiteboard eraser from the teacher desk; put the eraser, the dry…", 37, 30 * 60, 8),
    ("cake-display", "cafe", "Set the cake display back up for the pastry counter", "Stand the wooden cake display stand upright on its base on the front service counter", 3, 17, 8),
    ("front-counter", "cafe", "Reset the front counter after the morning rush", "Slide the empty black bussing bin to the left end of the front service counter and put the brown paper coffee cup, the clear plastic cup and the cream plastic…", 11, 60, 8),
    ("back-counter-closing", "cafe", "Clean up the back counter at closing", "Put the white small plastic coffee cup, the metal tongs and the Clorox scrub brush in the back-of-house sink, then slide the empty Libman cleaning bucket along the counter into…", 22, 1.1 * 60, 8),
    ("back-counter-night", "cafe", "Clear the back counter for the night", "Put the clear plastic cup in the back-of-house sink, move the Nescafé Gold Espresso jar and the vanilla coffee creamer box from the top of the white cabinet to the bottom open wall shelf, then stand the Clorox all-purpose…", 12, 5.1 * 60, 8),
    ("pepper-shaker", "dining", "Reset the table condiments", "Stand the pepper shaker back up in front of the standing menu", 3, 18, 8),
    ("dinner-for-two", "dining", "Bus the table after a dinner for two", "Put the crumpled green napkin and the crumpled white and gold napkin into the large woven basket, stack the used small white plate on the used large plate and lay the dinner fork and the…", 12, 44, 8),
    ("happy-hour", "dining", "Clear the drinks round after happy hour", "Move the used silver tongs off the small white plate and then the plate and the empty large wine glass into the bussing bin, set the standing menu from the…", 14, 1.5 * 60, 8),
    ("party-of-two", "dining", "Serve a party of two drinks and snacks and then dinner", "Bus the table once they leave, by dropping the cherry stick from the placemat in the garbage can and lay the reserved sign from it flat on the cart's top shelf, stand the small clear wine glass from the…", 103, 21 * 60, 8),
    ("pegboard", "workbench", "Restock the pegboard", "Hang the yellow painter's tape roll on the empty leftmost peg in the lowest row of the pegboard", 2, 18, 8),
    ("bench-tidy", "workbench", "Tidy the bench at the end of the day", "Put the teal crosshead screwdriver and the mini hacksaw in the gray tray, then close the open top-left drawer of the white drawer organizer", 5, 40, 8),
    ("drilling-tools", "workbench", "Put the tools away after a drilling job", "Move the green-grip adjustable wrench to the back right of the table, close the lid of the green drill bit case, take the yellow tape measure out of the gray tray to the back left…", 12, 2.3 * 60, 8),
    ("drilling-packup", "workbench", "Pack up after a drilling job", "Move the silver duct tape to the back left of the table, close the lid of the green drill bit case, take the Ryobi drill charger out of the gray tray to just right of the duct tape, stack the white masking tape roll flat on top of the…", 12, 3.8 * 60, 8),
    ("organizer-drawer", "bathroom", "Tidy the bathroom organizer", "Close the organizer's bottom drawer", 1, 12, 6),
    ("push-pins", "office", "Pack the push pins for a bulletin board job", "Put the box of push pins in the open pink extra large zipper pouch", 2, 30, 6),
    ("mixing-bowl", "kitchen", "Unload the dish rack", "Move the Priority Chef small mixing bowl from the dish rack to the open upper cabinet directly above the sink, then close the cabinet door", 3, 60, 6),
    ("student-desk", "classroom", "Clean up the student desk next to the TV after math class", "Take the calculator out of the clear storage bin and put it into the black mesh tray on the right end of the desk, slide the emptied bin along the desk to the middle of the back edge, put the green pencil…", 10, 3.3 * 60, 6),
]
# Website tasks that are also in the paper's Figure 8. I use the paper's time for these.
IN_PAPER = {"box-flap-opening": "box-flaps", "sanitizer-righting": "sanitizer", "sweater-hanging": "sweater",
            "spice-putaway": "cinnamon", "toothpaste-putaway": "toothpaste", "pegboard-restock": "pegboard"}

TABLE = "a large table with a few objects laid out on it"
# id, instruction, mean seconds by hand, mean seconds with the GELLO teleoperation rig (both read off GELLO's Figure 6)
GELLO = [
    ("gello-hat", "Pick up the baseball cap from the table and hang it on the small rack that stands on the table", 3.3, 21.4),
    ("gello-mask", "Open the small soft case on the table and take out the sleeping mask inside", 3.6, 33.5),
    ("gello-banana", "Pick up the banana at one end of the table, pass it from one hand to the other, and put it down on the small kitchen counter at the other end of the table", 4.0, 27.8),
    ("gello-towel", "Fold the small towel lying flat on the table", 3.5, 24.6),
    ("gello-usb", "Pick up the two loose cable ends lying on the table and plug the USB connector of one into the other", 3.3, 41.3),
]


def main():
    tasks, key = [], []
    for tid, room, summary, text, steps, secs, fig in PAPER:
        tasks.append(dict(id=tid, set="paper", room=ROOMS[room], summary=summary, instruction=text, steps=steps))
        key.append(dict(id=tid, set="paper", teleop_seconds=round(secs, 1), hand_seconds="", steps=steps,
                        cut_off=text.endswith("…"), source=f"pi-1 paper Figure {fig}"))
    web_time = {r["task_id"]: float(r["teleop_seconds"]) for r in read_csv(DATA / "pi_website_times.csv")}
    for r in read_csv(DATA / "pi_website_tasks.csv"):
        tid = r["task_id"]
        if tid in IN_PAPER or tid == "napkin-fold-example":
            continue
        secs = web_time[tid]
        if tid == "napkin-fold-carousel":  # same prompt listed twice, at 40 s and 15.8 s: geometric mean
            tid, secs = "napkin-fold", round(math.sqrt(secs * web_time["napkin-fold-example"]), 1)
        text = r["prompt"][0].upper() + r["prompt"][1:]
        tasks.append(dict(id=tid, set="website", room="", summary="", instruction=text, steps=None))
        key.append(dict(id=tid, set="website", teleop_seconds=secs, hand_seconds="", steps="", cut_off=False,
                        source="pi.website/blog/pi1"))
    for tid, text, hand, rig in GELLO:
        tasks.append(dict(id=tid, set="gello", room=TABLE, summary="", instruction=text, steps=None))
        key.append(dict(id=tid, set="gello", teleop_seconds=rig, hand_seconds=hand, steps="", cut_off=False,
                        source="GELLO Figure 6 (arXiv 2309.13037)"))
    ids = [t["id"] for t in tasks]
    assert len(set(ids)) == len(ids) == 36 + 22 + 5
    (DATA / "tasks_for_models.json").write_text(json.dumps(tasks, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_csv(DATA / "remote_control_times.csv", key)
    long = [k for k in key if k["set"] != "gello" and k["teleop_seconds"] > 180]
    print(len(tasks), "tasks;", sum(k["cut_off"] for k in key), "cut off;", len(long), "over 3 min, cut off:", sum(k["cut_off"] for k in long))


if __name__ == "__main__":
    main()
