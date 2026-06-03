# Worm 2P

A two-player snake game built as a **paired-programming demo** — two humans and an AI collaborating in real time to design, write, and iterate on a working game.

## What this is

This project isn't just a game. It's a demonstration of what human-AI co-development looks like in practice: one person driving the design intent, another contributing feedback and testing, and an AI writing and refining the code alongside them — live, in conversation.

No prompts handed off and forgotten. No code dropped in from nowhere. Just a back-and-forth between people and an AI, building something together.

## The game

- **2 players**, local co-op/versus on one keyboard
- **P1** — Arrow keys
- **P2** — WASD
- Eat food to grow and score; walls and self-biting are lethal
- **Ramming mechanic** — colliding head-on doesn't kill you; worms bounce and push each other, adding a tactical layer beyond classic snake

## Requirements

- Python 3
- pygame

```bash
pip install pygame
```

## Running

```bash
./run.sh
```

Or directly:

```bash
python3 worm.py
```

To launch from your desktop, place `Worm.desktop` and `run.sh` in the same directory as `worm.py`. The launcher resolves paths relative to itself — no hardcoded paths.

## About the development

This game was written in a live paired-programming session between human collaborators and an AI. The workflow was conversational: describe what you want, see it run, push back on what doesn't feel right, iterate. The humans made the creative and design calls; the AI handled the implementation and flagged tradeoffs.

The goal was to explore what that collaboration actually feels like — and whether something genuinely playable could come out of it. It did.

## License

Copyright 2026 Cognicentrics (https://cognicentrics.ca)

This project is licensed under the **[PolyForm Noncommercial License 1.0.0](LICENSE)**. You're free to use, modify, and share it for **noncommercial purposes** — personal projects, research, education, and the like. **Commercial use requires a separate license** — contact [Cognicentrics](https://cognicentrics.ca).

Using this in academic work? Please cite it — see [`CITATION.cff`](CITATION.cff) (GitHub's "Cite this repository" button reads it automatically).

---

```
  +---------+--------+----------+--------+----------+--------+--+
  |         |        |          |   $$   |          |        |  |
  |         |        |          +--+     |          |        |  |
  |  @>===  |        |             |     |          |        |  |
  |         |        |     ===<@   |     |          |  $$    |  |
  |         |        |             +--+  |          |        |  |
  |         |        |                  |          |        |  |
  +---------+--------+------------------+----------+--------+--+
       P1 (Arrows)  score: 20      P2 (WASD)  score: 10
              >>> human + human + AI  >>>  shipped <<<
```

```
                 _ _                            _
   __ _ ___  ___(_|_)       _ __ __ _ _ __   __| |__
  / _` / __|/ __| | |_____ | '__/ _` | '_ \ / __| '_ \
 | (_| \__ \ (__| | |_____|| | | (_| | | | | (__| | | |
  \__,_|___/\___|_|_|      |_|  \__,_|_| |_|\___|_| |_|
```
