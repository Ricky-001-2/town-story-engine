# The Two Doors: a 5-video choice series (videos 016-020)

The user's idea (2026-12-27): a town story that stops halfway to ask "A or B?", ends with "Comment A or B! Both
videos are ready. I'll post them once the comments come in.", and "milk it" into 5 videos. Every branch is made
before anything is posted, so the spoken line is true.

```
016  Part 1 ........ asks: A gold door / B old door
 ├── 017  Door A ............ ending (trapped in the gold world with Jax)
 └── 018  Door B ............ asks: A my family / B the whole town
      ├── 019  B then A ..... ending (family back, world empty, Jax knocks on the gold door)
      └── 020  B then B ..... ending (town back, family forgotten; now I guard the doors -> loops to 016)
```

Posting idea: post 016, wait for comments, then post 017 and 018 (018 asks again), then 019 and 020.

Clips: bounce/clips/doors1 ... doors5 (make_plan.py in each). New pieces: gold_door, gold_door_open,
gold_door_nohandle, old_door, old_door_open, coin_pile props; the `void` set (empty world); `sit` on "floor" takes "h".

Voice: ElevenLabs Little Dude II, eleven_v3, chunked with [emotion] tags (scratchpad gen.py per video), pauses
tightened with silenceremove. Lengths: 39.6 / 34.8 / 34.6 / 36.5 / 34.4 s.

The growth rule "no spoken follow / CTA" is broken on purpose in 016 and 018: the user asked for the spoken
comment line. 017, 019 and 020 end on a natural question.

## Scripts

016: In this town, when you turn thirteen, you have to open one of two doors. One door gives you everything you
ever wanted. The other one takes everything away. Last year, Jax picked the gold door. He got a gold mansion and a
mountain of gold coins. But he never smiles anymore. And he never leaves his house. Today, I turned thirteen. The
gold door is shining. The old door is whispering my name. Pip begged me not to open either one. But you have to
pick. So which door do I open? A, the gold door. Or B, the old door. Comment A or B! Both videos are ready. I'll
post them once the comments come in.

017: If you picked A, the gold door, here's what happened. I stepped inside, and it was amazing. Gold everywhere, a
giant mansion, and a mountain of coins, all mine. But then the door slammed shut behind me. And there was no handle
on this side. I banged on it and screamed for help. Nobody came. That's when I saw Jax, sitting alone on his pile
of gold. "You can have everything in here," he said. "Except a way out." That's why he never smiles. He's not rich.
He's trapped. And now, so am I. Would you trade everything for a way out?

018: If you picked B, the old door, here's what happened. It creaked open, and everything went dark. When the
lights came back, the whole town was gone. No houses. No people. Just me and the old door. I screamed for Mom. I
screamed for Pip. Nobody answered. Then it whispered again. "I took everything. Now you can have one thing back.
Everything else stays gone forever." So I had to choose. A, my family. Or B, the whole town. Comment A or B! Both
videos are ready. I'll post them once the comments come in.

019: If you picked A, my family, here's what happened. The old door creaked, and Mom and Pip appeared right next to
me. We hugged so hard, and Pip wouldn't let go. But the town stayed gone. No school. No friends. No pizza shop.
Just the three of us, alone in an empty world. Mom said we'd be okay. But her voice was shaking. Then Pip pointed
into the dark. The gold door was standing there. And someone was knocking from the other side. It was Jax.
"Please," he said. "Open the door. I'll give you everything." Would you open it?

020: If you picked B, the whole town, here's what happened. The old door creaked, and every house came back. Every
street. Every person. I ran home as fast as I could. But my house was empty. I asked everyone in town about Mom and
Pip. Nobody remembered them. Their photos were gone. Pip's room was just an empty closet. Then the old door
appeared on my porch, and it whispered one last time. "Every year, someone has to choose." Now I'm the one who
guards the doors. And this year, it's your turn. Would you have saved the town?
