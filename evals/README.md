# Evals

Scenarios for a run of the skill with a model. They are written and **not run**: no result here was measured.

Each scenario has a prompt, the state it starts from, and what must and must not happen. The checks are of behaviour the code cannot enforce on its own: that the model interviews before it answers, that it quotes the customer word for word, that it states no level, total or recommendation the engine did not print, that it gives a recommendation as a direction to weigh and not as a ruling, and that it records the founder's decision without arguing with it.

Run them by hand in a session with the plugin installed, one scenario at a time, and record what happened beside each `expect` line. A starting state that names a file under `tests/` is that file. Any other is described in words, and is built with the skill's own commands before the prompt is given.
