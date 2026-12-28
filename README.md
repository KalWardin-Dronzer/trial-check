# Trial check

An AI answer about cancer treatment can cite the right paper and still get it wrong: the progression-free survival figure given as overall survival, the two arms swapped, or a trend reported as a proven benefit. This tool checks one sentence against the abstract it cites.

```
> python -m trialcheck 21561347 "Median overall survival was 6.4 months with FOLFIRINOX."
NOT SUPPORTED: 6.4 is the progression-free survival result, not survival
FOLFIRINOX versus gemcitabine for metastatic pancreatic cancer.
```

## How it works

1. **Code first.** Every result in the sentence must appear in the abstract, and must belong to the same outcome there. This takes no model and no time.
2. **Then a model.** It reads both texts and judges what code can't: which treatment group, and how strong the claim is.
3. **A second look.** If the model objects, it has to say what is wrong. If it can't, the objection is dropped.

It also refuses papers that PubMed marks as retracted.

## Results

The test set has 64 sentences about 16 real cancer trials. Half are right. The other half have one planted error: a changed number, the wrong outcome, the wrong group, or an overclaim, 8 of each. The sentences were labelled before anything ran. I set the rules on 32 other sentences about 8 other trials, then scored the test set once per model.

| Judge | | Wrong claims caught | Right claims passed | Total |
|---|---|---|---|---|
| Qwen3.5 4B | model alone | 32 of 32 | 30 of 32 | 62 of 64 |
| | trialcheck | 32 of 32 | 30 of 32 | 62 of 64 |
| Gemma 3 1B | model alone | **0 of 32** | 32 of 32 | 32 of 64 |
| | trialcheck | 16 of 32 | 31 of 32 | 47 of 64 |

**With the 4B model, my extra steps didn't raise the score.** A short abstract and a direct question are easy for it. The code step still settled 16 of the 32 wrong claims without calling the model.

**The 1B model approved everything.** It even said "the abstract states that the hazard ratio for death was 0.37" when that number isn't in the abstract. A judge like this looks fine until you give it answers you know are wrong, so any LLM judge needs a test like this one first.

My first version relied more on rules and asked the model narrow questions. It got 26 of the 32 development sentences right, and the plain model got 30. That is why the model now sees the whole abstract.

## Limits

- 64 sentences is a small set, and an AI assistant drafted the sentences and labels from the abstracts. A cancer specialist should review them before anyone relies on the scores.
- Planted errors are cleaner than real ones. The next step is real AI answers.
- It reads abstracts, not full papers, and one sentence at a time.
- One of the 16 claims settled by code was caught for the wrong reason, and code also rejected one right claim. Both were about SOLO1, where the abstract words progression-free survival in a way the rules don't know.
- The rules know the common survival and response outcomes only.
- This is a research prototype, not medical advice.

## Run it

It needs Python 3.10 or later and [Ollama](https://ollama.com). The 4B model tested is a community build, `hf.co/mradermacher/Qwen3.5-4B-SOMPOA-heresy-v2-GGUF:Q4_K_M`. Set `TRIALCHECK_MODEL` to use another.

```
python -m trialcheck PUBMED_ID "One sentence about the trial."
python eval/run.py test gemma3:1b
python -m pytest
```

The abstracts belong to their publishers, so they aren't in this repo. The tool fetches them from PubMed when it needs them.

Built with help from an AI assistant.
