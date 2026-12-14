![Ten Thousand Runs](assets/banner.jpg)

# Ten Thousand Runs

**One everyday question. One simulation. Ten thousand runs.**

This is the code and data behind every video on the [Ten Thousand Runs YouTube channel](https://www.youtube.com/@TenThousandRunsSim). Each episode takes a question you run into in everyday life, builds a small model of it, runs it ten thousand times, and shows what actually happens.

Every number on screen comes from a script in this repository. Run it yourself, change the assumptions, and check our work.

## Episodes

| # | Episode | The question | Code |
|---|---|---|---|
| 1 | We Ran 10,000 Traffic Jams. One Car Fixed Them. | Why do traffic jams appear out of nowhere, and can one car make them disappear? | [`episodes/01-phantom-jam`](episodes/01-phantom-jam) |
| 2 | *Coming next* | How fast would one rumour reach eight billion people? | |

## How it works

Each episode has its own folder with:

- the simulation itself, in plain Python and NumPy
- the experiment script that produces every number in the video
- `results.json`, the exact output we used
- a README with the results, the model, its assumptions, and the sources

All runs are seeded, so you get the same numbers we did.

```bash
cd episodes/01-phantom-jam
pip install -r requirements.txt
python experiment.py
```

## Found a mistake?

Good. That is the point of publishing it. Open an issue with what you changed and what you got.

## License

Code under the [MIT License](LICENSE). Use it, change it, teach with it.
