# Example prompts for the task lengths

The two models got the same prompt. Codex has no separate system prompt, so for GPT that text went at the top of the prompt. All 396 prompts and replies are in [data/replies.jsonl](data/replies.jsonl).

## A task from the paper, asked of Claude

Model `claude-opus-5-6`, high effort.

**System prompt**

```text
You estimate how long everyday physical tasks take people.
```

**Prompt**

```text
Estimate how long an everyday physical task takes a person using their own hands.

The person: an adult who already knows this room, knows where everything is and has done this kind of task before. They work at a normal, steady pace, neither rushing nor dawdling.

Timing: the clock starts when the person, standing at the main work surface, begins to move. It stops when the last part of the task is done. Count walking, reaching, moving things out of the way and small corrections. Do not count time spent reading the instruction or waiting for other people. The room has a realistic amount of everyday clutter.

Place: a garage workbench
Task: Put the tools away after a drilling job
Instruction given to the person: Move the green-grip adjustable wrench to the back right of the table, close the lid of the green drill bit case, take the yellow tape measure out of the gray tray to the back left…
Number of manipulation steps in the whole task, not counting walking: 12 (picking an object up and putting it down usually count as two steps)

The instruction is cut off where it shows “…”. Estimate the time for the whole task, including the part you cannot see.

Give the time in seconds for a typical successful attempt (the median), and the range that would cover 8 out of 10 successful attempts by people like this. Use your own judgement; do not search or use any tools.

Reply with only a JSON object: {"reasoning": "<how you got there, two or three sentences>", "typical_seconds": <number>, "low_seconds": <number>, "high_seconds": <number>}
```

**Reply**

```text
{"reasoning": "Twelve manipulation steps at a bench, mostly pick-and-place of tools within arm's reach, take about 2 to 2.5 seconds each at a steady pace, giving roughly 24 to 30 seconds. Closing and latching the drill bit case, taking the tape measure out of the tray, and small corrections around clutter add a few seconds. Little walking is expected since everything visible in the instruction is on the same table, though the hidden part could involve a drawer or shelf.", "typical_seconds": 30, "low_seconds": 19, "high_seconds": 48}
```

## The same task, asked of GPT

Model `gpt-6.3-astra`, high effort.

**System prompt**

```text
You estimate how long everyday physical tasks take people.
```

**Prompt**

```text
Estimate how long an everyday physical task takes a person using their own hands.

The person: an adult who already knows this room, knows where everything is and has done this kind of task before. They work at a normal, steady pace, neither rushing nor dawdling.

Timing: the clock starts when the person, standing at the main work surface, begins to move. It stops when the last part of the task is done. Count walking, reaching, moving things out of the way and small corrections. Do not count time spent reading the instruction or waiting for other people. The room has a realistic amount of everyday clutter.

Place: a garage workbench
Task: Put the tools away after a drilling job
Instruction given to the person: Move the green-grip adjustable wrench to the back right of the table, close the lid of the green drill bit case, take the yellow tape measure out of the gray tray to the back left…
Number of manipulation steps in the whole task, not counting walking: 12 (picking an object up and putting it down usually count as two steps)

The instruction is cut off where it shows “…”. Estimate the time for the whole task, including the part you cannot see.

Give the time in seconds for a typical successful attempt (the median), and the range that would cover 8 out of 10 successful attempts by people like this. Use your own judgement; do not search or use any tools.

Reply with only a JSON object: {"reasoning": "<how you got there, two or three sentences>", "typical_seconds": <number>, "low_seconds": <number>, "high_seconds": <number>}
```

**Reply**

```text
{"reasoning":"The 12 manipulation steps likely involve about five or six short tool transfers or similar actions, taking roughly 3–4 seconds each. Allowing for reaching across the bench, closing the case, navigating clutter and making small placement corrections brings the typical time to about 22 seconds.","typical_seconds":22,"low_seconds":15,"high_seconds":33}
```

## The same task without the number of steps

Model `claude-opus-5-6`, high effort.

**System prompt**

```text
You estimate how long everyday physical tasks take people.
```

**Prompt**

```text
Estimate how long an everyday physical task takes a person using their own hands.

The person: an adult who already knows this room, knows where everything is and has done this kind of task before. They work at a normal, steady pace, neither rushing nor dawdling.

Timing: the clock starts when the person, standing at the main work surface, begins to move. It stops when the last part of the task is done. Count walking, reaching, moving things out of the way and small corrections. Do not count time spent reading the instruction or waiting for other people. The room has a realistic amount of everyday clutter.

Place: a garage workbench
Task: Put the tools away after a drilling job
Instruction given to the person: Move the green-grip adjustable wrench to the back right of the table, close the lid of the green drill bit case, take the yellow tape measure out of the gray tray to the back left…

The instruction is cut off where it shows “…”. Estimate the time for the whole task, including the part you cannot see.

Give the time in seconds for a typical successful attempt (the median), and the range that would cover 8 out of 10 successful attempts by people like this. Use your own judgement; do not search or use any tools.

Reply with only a JSON object: {"reasoning": "<how you got there, two or three sentences>", "typical_seconds": <number>, "low_seconds": <number>, "high_seconds": <number>}
```

**Reply**

```text
{"reasoning": "The three visible steps are short tabletop actions: moving the wrench takes about 3 s, closing and latching the bit case about 4 s, and moving the tape measure out of the tray about 4 s. The cut-off part probably holds a few more similar steps, such as putting the drill, the case or loose bits away, perhaps with a short walk to a shelf or drawer, adding roughly 15-20 s. The range is wide because the number of hidden steps is unknown.", "typical_seconds": 28, "low_seconds": 15, "high_seconds": 55}
```

## A task from the website

Model `claude-opus-5-6`, high effort.

**System prompt**

```text
You estimate how long everyday physical tasks take people.
```

**Prompt**

```text
Estimate how long an everyday physical task takes a person using their own hands.

The person: an adult who already knows this room, knows where everything is and has done this kind of task before. They work at a normal, steady pace, neither rushing nor dawdling.

Timing: the clock starts when the person, standing at the main work surface, begins to move. It stops when the last part of the task is done. Count walking, reaching, moving things out of the way and small corrections. Do not count time spent reading the instruction or waiting for other people. The room has a realistic amount of everyday clutter.

Instruction given to the person: Fold the green napkin in half where it lies

Give the time in seconds for a typical successful attempt (the median), and the range that would cover 8 out of 10 successful attempts by people like this. Use your own judgement; do not search or use any tools.

Reply with only a JSON object: {"reasoning": "<how you got there, two or three sentences>", "typical_seconds": <number>, "low_seconds": <number>, "high_seconds": <number>}
```

**Reply**

```text
{"reasoning": "The napkin is probably on or near the main work surface, so the person needs about 1-2 seconds to spot it and step or reach over. Grasping two corners, folding them across, aligning the edges and smoothing the crease takes about 3-4 seconds. The upper range allows for a short walk to another surface, moving a small item off the napkin or realigning the edges.", "typical_seconds": 5.5, "low_seconds": 3, "high_seconds": 11}
```
