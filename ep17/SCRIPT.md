# EP17 — TRUST (final script)

Score all episode: 0–1 (purple's goal was off-screen); nobody scores. Voice: George (ElevenLabs). No text above players.
Offside geometry, from `python3 src/check17.py` (distance from our end; the goal line is at 26 m). Contact frame t = 21.30 s:
- Kai: body 19.40 m; yellow VAR line at his back foot 19.25 m (second-last opponent).
- Leo: body 21.67 m (sprint from 19.2 m, 0.75 s at 3.3 m/s); red VAR line at his leading foot 21.92 m.
- Ball: 16.95 m. Dante: 25.20 m (last opponent).
- Offence spot / free kick: (-2.72, 21.67).
- Last pass: Leo level with Kai (onside).

Possession chain (checked frame by frame by `python3 src/check17.py`, ball never moves more than 0.6 m in one frame):
rebound → YOU (4.55, 16.2) → pass → runs past Leo, stops in the box (-1.4, 24.6) → Dante's hands → put down on the spot → free kick → Kai's first touch (0.45, 18.2) → YOU's poke → loose ball → YOU (1.15, 16.6) → last pass → Leo → shot → Dante's catch.

| # | time | caption / voice | picture |
|---|---|---|---|
| 1 | 0–3 | (stamp) YOU CHOSE TRUST. | EP16 freeze, pixel-identical |
| 2 | 3–7 | DANTE'S DIVE… FINGERTIPS! IT COMES BACK TO YOU. | same dive continues, ball to screen-right; rebound to YOU; 90+1 0–1 |
| 3 | 7–11 | TWO AGAINST TWO. LAST CHANCE. | wide: Leo level with Kai |
| 4 | 11–16 | KAI SEES YOU LOOKING FOR LEO… SO HE DROPS BACK. THE PASS LOOKS SAFE. | Kai close-up; drop back (arrow), lane line |
| 5 | 16–21 | LAST TIME YOU WENT ALONE. THIS TIME… YOU TRUST HIM. | Leo's check run and sprint; NOT THIS TIME flash |
| 6 | 21–25 | YOU PLAY IT— KAI STEPS UP. | slow-mo trap; flag; whistle; arm up |
| 7 | 25–29 | (stamp) OFFSIDE. | VAR freeze on contact |
| 8 | 29–34 | KAI: "I DIDN'T CHASE HIM. I WAITED FOR YOU." | the over-hit pass runs 1.1 m past Leo (he pulled up at (-2.51, 23.49) as the flag went) and stops in the box at (-1.4, 24.6); Leo looks back at YOU; Dante walks out looking at the ball and picks it up; YOU's face; Kai comes toward YOU (19.4 → 18.6); behind him Dante carries the ball to the offence spot, Leo backs off to (-4.6, 23.8); the referee stays wide left |
| 9 | 34–37 | FREE KICK. DANTE TO KAI… YOU WIN IT! (the yellow ring marks where Leo stood) | Dante puts the ball on (-2.72, 21.67), it stays still; he steps back, looks at Kai, who has stopped and turned to face him; Dante steps in and plays it with the foot next to the ball; Kai tracks it in, it reaches him at (0.45, 18.2); YOU, watching the ball, presses at Kai's right shoulder and pokes it off his first touch (left foot, the ball is on his screen-left); the ball runs loose toward our half; YOU turns, runs it down, gets goal-side, turns back and controls it with the right foot at (1.15, 16.6); Kai backs off to his line facing the ball, Leo walks back down the left watching YOU then turns to the goal, Dante backs into goal = scene 10 opening; 90+3 |
| 10 | 37–42 | THIS TIME YOU WAIT. LEO IS LEVEL. PASS. DANTE HOLDS IT. FULL TIME. | yellow→green line; pass; shot; catch; whistle; YOU AND LEO LOSE · FT 0–1 |
| 11 | 42–46 | YOU DROP TO ONE HUNDRED EIGHT. LEO TO FORTY-SIX. | #99 → #108, #40 → #46 |
| 12 | 46–51 | LEO: "WE LOST. BUT YOU PASSED TO ME. FIRST TIME YOU REALLY TRUSTED ME." | Leo walks up, close-up, fist bump; TRUST — FIRST STEP |
| 13 | 51–55 | NEXT TIME… FOUR AGAINST FOUR. | silhouettes; NEW FORMAT · NEXT: 4 VS 4 |
| 14 | 55–57 | — | SEE YOU IN PART 18 · FOLLOW |

Teams (unchanged since EP1): YOU #0 and Leo #9 in GREEN; Kai #1 and Dante #11 in PURPLE; referee in black.
Sprites have front and back views only; head direction is set with `look` (front: eyes, back: head over the shoulder).

Voice: George (ElevenLabs, eleven_v4), one take `src/vo/george.mp3`, cut per line by word timings (`src/vo/lines.json`),
placed by `src/mix17.py` at tempo 1.1 (`python3 mix17.py ../out/mix17.wav 1.1`); line 9 starts 0.4 s before its cut.
Kai's and Leo's quotes are read without the "KAI:" / "LEO:" labels (the labels stay in the captions).
